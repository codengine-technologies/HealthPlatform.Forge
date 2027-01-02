#!/usr/bin/env python
"""e2e de nuit : les deux suites complètes sur les branches de référence, par une automation Orca (task-527, E018).

Chaque nuit, une VM libre rejoue les deux voies e2e (mobile puis Angular, deux montages) et la porte `gate`, sur l'état
de référence du produit : `origin/develop` pour api-mail et client-mobile, `origin/feature/nova-mss-weda-integration`
pour client-angular. Le bot constate : il ne modifie aucun code, ne pose ni quarantaine ni divergence, n'ouvre ni task
ni PR, ne merge rien.

Une fois le compte rendu e2e publié, la nuit rejoue aussi les épreuves gardées dans api-mail (task-645, Tools/epreuve/rejeu.py), sur les clones de
nuit et dans une durée bornée, puis republie avec leur section. C'est un constat : il ne change ni le verdict e2e, ni `/merge`.

    python3 Tools/e2e/nightly.py precheck                 # automation Orca : 0 = la nuit est à cette VM (verrou posé)
    python3 Tools/e2e/nightly.py run                      # clones dédiés, deux voies, porte, compte rendu, Telegram
    python3 Tools/e2e/nightly.py run --ref api-mail=origin/essai/x   # ESSAI : compte rendu sous essai/, ni verrou ni blocage
    python3 Tools/e2e/nightly.py status                   # la dernière nuit (origin/develop) : 1 si elle bloque /merge
    python3 Tools/e2e/nightly.py merge-check --task-file tasks/done-task-NNN_x.md   # règle 8, lu par /merge
    python3 Tools/e2e/nightly.py busy                     # la VM est-elle occupée ? (règle 2, sans verrou ni nuit)

Codes de sortie :
- precheck : 0 la nuit est prise par cette VM ; 10 une task du couloir est en cours ; 11 un port e2e est pris ;
  12 le Docker du couloir porte un montage ; 13 la nuit est déjà prise par une autre VM ; 2 erreur d'outil.
- run : 0 vert ; 1 rouge ; 2 outillage ; 3 nuit déjà prise ailleurs ; 4 VM occupée (mêmes cas que precheck).
- busy : 0 la VM est libre ; 1 elle est occupée (task du couloir, port e2e, montage) ; lu par
  Tools/devvm/agents-update.sh, qui ne met pas à jour les agents d'une VM au travail.
- status, merge-check : 0 le merge passe (nuit verte, outillage, absente, ou PR corrective) ; 1 le merge est refusé.

Les clones de travail du couloir ne sont jamais touchés : la nuit joue dans ses propres clones (`--workdir`, par défaut
~/e2e-nuit/ws), à la disposition du workspace (Api/Mail, Client/Mobile, Client/Angular côte à côte). Le plan de contrôle
n'est touché que par `git fetch` : le verrou et le compte rendu sont des commits construits hors de l'arbre de travail
(index temporaire) et poussés directement sur origin/develop. Un push refusé (un autre couloir a poussé) est retenté sur
la nouvelle tête ; le premier push du verrou gagne, comme `lane.sh claim`.

Tests : python -m unittest Tools/e2e/test_nightly.py
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path, PurePath

# FORGE_ROOT : le plan de contrôle du couloir, quand le script tourne depuis une copie (essai sur VM avant le push).
ROOT = Path(os.environ.get('FORGE_ROOT') or Path(__file__).resolve().parents[2])
TOOLS = Path(__file__).resolve().parents[1]
NIGHT_DIR = 'metrics/e2e-nuit'
BRANCH = 'develop'  # branche du plan de contrôle où vivent verrou et comptes rendus

# Les dépôts que joue la nuit, et leur branche de référence. Jamais d'autre branche que celles-ci, sauf surcharge
# d'essai (--ref), et jamais `next` ni `master` (client-angular, décision humaine du 2026-12-10).
REFERENCE = {
    'api-mail': ('Api/Mail', 'develop'),
    'client-mobile': ('Client/Mobile', 'develop'),
    'client-angular': ('Client/Angular', 'feature/nova-mss-weda-integration'),
}
FORBIDDEN = {'next', 'master'}

# Ce qu'un clone n'apporte pas et que le montage lit dans le workspace (Tools/devvm/e2e-prereqs.sh) : lié depuis le
# workspace du couloir, jamais copié dans un dépôt.
SHARED = ['.env', 'Tools/EmailSender.Console/JEUX_TESTS_FULL']

# Règle 2 — une VM occupée ne joue pas.
PORTS = [5052, 8100, 3993, 3465, 3143, 4200, 47399]  # backend, app mobile, IMAP/SMTP e2e, weda2, faux hôte Weda
MOUNT_CONTAINERS = ('e2e-dovecot-', 'e2e-greenmail-')  # conteneurs propres au montage e2e (run.mjs)
# Conteneurs persistants d'Aspire : mss-mail-{ressource}-{suffixe}, suffixe = sha256 du chemin du .csproj de l'AppHost
# en minuscules, figé au build. Le clone de nuit en crée donc un second jeu, sur les mêmes ports fixes que celui du
# couloir : il reste « Created » tant que le jeu du couloir tourne (constaté sur forge-1 le 2026-12-13).
# La nuit RETIRE donc les conteneurs du couloir, sans les arrêter puis les relancer : leur état vit dans des volumes
# nommés (partagés par les deux jeux), et le prochain montage du couloir les recrée. Arrêtés, ils ne repartaient plus :
# DCP supprime au démarrage de la nuit le réseau persistant du couloir resté vide, et docker garde l'identifiant de
# l'ancien réseau dans leur NetworkMode (« network … not found », forge-1, 2026-12-13).
APPHOST = 'Api/Mail/src/AppHost/mss.mail.AppHost.csproj'
PERSISTENT = re.compile(r'^mss-mail-.+-([0-9a-f]{8})$')
MOUNT_PROCESSES = ('e2e/headless/run.mjs', 'mss-e2e/run.mjs')

# Les deux voies, l'une après l'autre, chacune sur son montage (décision humaine du 2026-12-13). Le montage commun
# de task-519 (`e2e:headless:all`) faisait couper par le proxy du serveur de dev weda2 des appels d'API de la voie
# Angular (« socket hang up »), jamais les mêmes d'une VM à l'autre sur le même code : de faux rouges. La nuit a le temps.
LANES = {'mobile': {'repo': 'client-mobile', 'cwd': 'Client/Mobile', 'command': ['npm', 'run', 'e2e:headless'],
                    'summary': 'Client/Mobile/e2e/headless/out/summary.json', 'env': {}},
         'angular': {'repo': 'client-angular', 'cwd': 'Client/Angular/front', 'command': ['npm', 'run', 'e2e:mss'],
                     'summary': 'Client/Angular/front/e2e/mss-e2e/out/summary.json',
                     'env': {'NX_PLUGIN_NO_TIMEOUTS': 'true'}}}
REPORTS = {'mobile': 'Client/Mobile/e2e/headless/out/report.json',
           'angular': 'Client/Angular/front/e2e/mss-e2e/out/report.json'}
# Ce que chaque passage laisse pour le diagnostic : le rejeu d'un code 2 repart de dossiers vides.
KEEP = ['Client/Mobile/e2e/headless/out/summary.json', 'Client/Mobile/e2e/headless/out/logs',
        'Client/Angular/front/e2e/mss-e2e/out/summary.json', 'Client/Angular/front/e2e/mss-e2e/out/logs']
GATE_TOOL = 'Api/Mail/tests/mss.mail.e2e/bin/Debug/net10.0/mss.mail.e2e.dll'
CLIENTS = [('client-mobile', 'Client/Mobile'), ('client-angular', 'Client/Angular/front')]

KEEP_NIGHTS = 14
EPREUVES_MINUTES = 30  # au-delà, le compte rendu dit ce qui n'a pas été joué
PRECHECK = {'task': 10, 'port': 11, 'docker': 12, 'taken': 13}
VERDICT_CODE = {'vert': 0, 'rouge': 1, 'outillage': 2}
META = re.compile(r'^<!-- e2e-nuit (\{.*\}) -->')


class NightError(Exception):
    """Une panne d'outil (git, réseau) : jamais confondue avec un verdict."""


# ------------------------------------------------------------------------------------------------ outils de base

def git(path: Path, *args: str, input: str | None = None, env: dict | None = None, check: bool = True) -> str:
    done = subprocess.run(['git', '-C', str(path), *args], capture_output=True, text=True, encoding='utf-8',
                          input=input, env={**os.environ, **(env or {})})
    if check and done.returncode != 0:
        raise NightError(f'git {" ".join(args[:3])} ({path.name}) : {done.stderr.strip()}')
    return done.stdout.strip()


def lane_id() -> str:
    """Le couloir : $FORGE_LANE, sinon le nom de la machine (comme `lane.sh id`)."""
    return os.environ.get('FORGE_LANE') or socket.gethostname().lower()


def night_date(now: datetime.datetime | None = None) -> str:
    """La date de la nuit, à l'heure de Paris : une VM réglée en UTC jouerait sinon la nuit sous la date de la veille."""
    if now is None:
        try:
            from zoneinfo import ZoneInfo
            now = datetime.datetime.now(ZoneInfo('Europe/Paris'))
        except Exception:  # noqa: BLE001 — base des fuseaux absente (Windows sans tzdata) : heure locale
            now = datetime.datetime.now().astimezone()
    return now.strftime('%Y-%m-%d')


def ensure_allowed(ref: str) -> None:
    name = ref.removeprefix('origin/').removeprefix('refs/heads/')
    if name in FORBIDDEN:
        raise NightError(f'cible interdite : {ref}')


# ------------------------------------------------------------------------------------------- règle 2 : occupation

def lane_tasks(root: Path, lane: str, ref: str | None = f'origin/{BRANCH}') -> list[str]:
    """Les tasks wip-/review- qui portent ce couloir, sur origin (après fetch) et dans l'arbre local."""
    field = re.compile(r'^\*\*Couloir\*\*:\s*' + re.escape(lane) + r'\s*$', re.M)
    texts: dict[str, str] = {}
    for path in (root / 'tasks').glob('*.md'):
        if path.name.startswith(('wip-', 'review-')):
            texts[path.name] = path.read_text(encoding='utf-8', errors='replace')
    if ref:
        names = git(root, 'ls-tree', '--name-only', ref, 'tasks/', check=False).splitlines()
        for name in names:
            base = name.split('/')[-1]
            if base.startswith(('wip-', 'review-')) and base not in texts:
                texts[base] = git(root, 'show', f'{ref}:{name}', check=False)
    found = [re.match(r'(?:wip|review)-(task-\d+)', name) for name, text in texts.items() if field.search(text)]
    return sorted({m.group(1) for m in found if m})


def port_taken(port: int) -> bool:
    """Un port est pris si l'on s'y connecte, ou si on ne peut pas l'écouter."""
    with socket.socket() as probe:
        probe.settimeout(0.5)
        if probe.connect_ex(('127.0.0.1', port)) == 0:
            return True
    with socket.socket() as listener:
        try:
            listener.bind(('0.0.0.0', port))
        except OSError:
            return True
    return False


def docker_names() -> list[str]:
    try:
        done = subprocess.run(['docker', 'ps', '--format', '{{.Names}}'], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return []  # Docker absent ou figé : pas un montage ; le run le dira en « outillage »
    return done.stdout.split() if done.returncode == 0 else []


def mount_processes() -> list[str]:
    """Les orchestrateurs e2e vivants (run.mjs), lus dans /proc ; vide hors Linux."""
    found = []
    proc = Path('/proc')
    if not proc.is_dir():
        return found
    for entry in proc.iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            cmdline = (entry / 'cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace')
        except OSError:
            continue
        if 'node' in cmdline and any(marker in cmdline for marker in MOUNT_PROCESSES):
            found.append(f'{entry.name} {cmdline.strip()[:80]}')
    return found


def aspire_suffix(csproj: Path | PurePath) -> str:
    """Suffixe des conteneurs persistants d'un AppHost (Aspire 13.6) : sha256 du chemin du .csproj, en minuscules."""
    return hashlib.sha256(str(csproj).lower().encode()).hexdigest()[:8]


def persistent(names: list[str], suffix: str, mine: bool) -> list[str]:
    """Conteneurs persistants de l'AppHost au suffixe donné (mine) ou des autres, les bases d'abord."""
    found = [n for n in names if (m := PERSISTENT.match(n)) and (m.group(1) == suffix) == mine]
    return sorted(found, key=lambda n: ('-db-' not in n, n))


def docker(*args: str) -> str | None:
    """Sortie d'une commande docker, None si docker est absent ou en échec."""
    try:
        done = subprocess.run(['docker', *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def busy_reasons(root: Path, lane: str, *, tasks=None, ports=None, containers=None, processes=None) -> list[tuple[str, str]]:
    """Ce qui occupe la VM (règle 2, hors verrou) : [(cas, détail)]. Vide : la VM est libre."""
    reasons = []
    taken_by = lane_tasks(root, lane) if tasks is None else tasks
    if taken_by:
        reasons.append(('task', f'task(s) du couloir {lane} en cours : {", ".join(taken_by)}'))
    used = [p for p in PORTS if port_taken(p)] if ports is None else ports
    if used:
        reasons.append(('port', f'port(s) e2e pris : {", ".join(map(str, used))}'))
    names = docker_names() if containers is None else containers
    mounts = [n for n in names if n.startswith(MOUNT_CONTAINERS)]
    live = mount_processes() if processes is None else processes
    if mounts or live:
        reasons.append(('docker', f'montage e2e en cours : {", ".join(mounts + live)[:200]}'))
    return reasons


# ----------------------------------------------------------------------------- commits hors de l'arbre de travail

def commit_files(root: Path, files: dict, message: str, *, absent: str | None = None, tries: int = 5) -> str:
    """Pose des fichiers sur origin/develop par un commit construit sur un index temporaire, sans toucher l'arbre de
    travail ni l'index ni la branche locale. `files` : chemin → texte, ou fonction(tête d'origin) → texte (un ajout au
    journal se recalcule sur chaque nouvelle tête). Rend 'pushed', ou 'exists' si le chemin `absent` existe déjà."""
    for _ in range(tries):
        git(root, 'fetch', '-q', 'origin', BRANCH)
        tip = git(root, 'rev-parse', f'origin/{BRANCH}')
        if absent and exists(root, f'{tip}:{absent}'):
            return 'exists'
        with tempfile.TemporaryDirectory() as tmp:
            env = {'GIT_INDEX_FILE': str(Path(tmp) / 'index')}
            git(root, 'read-tree', tip, env=env)
            for path, content in files.items():
                text = content(tip) if callable(content) else content
                blob = subprocess.run(['git', '-C', str(root), 'hash-object', '-w', '--stdin'], check=True,
                                      input=text.encode('utf-8'), capture_output=True).stdout.decode().strip()
                git(root, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{path}', env=env)
            tree = git(root, 'write-tree', env=env)
        commit = git(root, 'commit-tree', tree, '-p', tip, '-m', message)
        pushed = subprocess.run(['git', '-C', str(root), 'push', '-q', 'origin', f'{commit}:refs/heads/{BRANCH}'],
                                capture_output=True, text=True)
        if pushed.returncode == 0:
            return 'pushed'
    raise NightError(f'push refusé {tries} fois : {", ".join(files)} non publié(s)')


def commit_file(root: Path, path: str, content: str, message: str, *, expect_absent: bool = False,
                tries: int = 5) -> str:
    return commit_files(root, {path: content}, message, absent=path if expect_absent else None, tries=tries)


def appended(root: Path, path: str, lines: str):
    """Le fichier `path` de la tête d'origin, augmenté de `lines` (journal append-only)."""
    def content(tip: str) -> str:
        done = subprocess.run(['git', '-C', str(root), 'cat-file', 'blob', f'{tip}:{path}'], capture_output=True)
        text = done.stdout.decode('utf-8', errors='replace') if done.returncode == 0 else ''
        return text + ('' if not text or text.endswith('\n') else '\n') + lines
    return content


def exists(path: Path, obj: str) -> bool:
    return subprocess.run(['git', '-C', str(path), 'cat-file', '-e', obj], capture_output=True).returncode == 0


def read_origin(root: Path, path: str) -> str | None:
    done = subprocess.run(['git', '-C', str(root), 'show', f'origin/{BRANCH}:{path}'], capture_output=True)
    return done.stdout.decode('utf-8', errors='replace') if done.returncode == 0 else None


def meta_of(text: str | None) -> dict | None:
    """Le bloc machine en tête d'un compte rendu de nuit (ou d'un verrou)."""
    if not text:
        return None
    match = META.match(text.lstrip('﻿'))
    if not match:
        return None
    try:
        return json.loads(match.group(1))
    except ValueError:
        return None


def claim_night(root: Path, date: str, lane: str) -> tuple[bool, str]:
    """Le verrou de nuit : le compte rendu `{date}.md` à l'état « en-cours ». (True, lane) si la nuit est à ce couloir
    (posée maintenant ou déjà à lui), (False, autre couloir) sinon. Le premier push gagne."""
    path = f'{NIGHT_DIR}/{date}.md'
    at = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    meta = {'date': date, 'lane': lane, 'state': 'en-cours', 'at': at}
    body = f'<!-- e2e-nuit {json.dumps(meta)} -->\n# e2e de nuit — {date}\n\n**Verdict** : en cours ({lane})\n'
    outcome = commit_file(root, path, body, f'chore(e2e-nuit): nuit du {date} prise par {lane}', expect_absent=True)
    if outcome == 'pushed':
        return True, lane
    holder = (meta_of(read_origin(root, path)) or {}).get('lane', 'inconnu')
    return holder == lane, holder


# ------------------------------------------------------------------------------------------ comptes rendus, règle 8

def night_reports(root: Path, ref: str | None = f'origin/{BRANCH}') -> list[dict]:
    """Les nuits publiées (hors essais), de la plus ancienne à la plus récente : {date, verdict, state, red, shas…}."""
    texts: dict[str, str] = {}
    folder = root / NIGHT_DIR
    if folder.is_dir():
        for path in folder.glob('*.md'):
            texts[path.name] = path.read_text(encoding='utf-8', errors='replace')
    if ref:
        for name in git(root, 'ls-tree', '--name-only', ref, f'{NIGHT_DIR}/', check=False).splitlines():
            base = name.split('/')[-1]
            if base.endswith('.md'):
                texts[base] = git(root, 'show', f'{ref}:{name}', check=False)  # origin fait foi sur le local
    nights = []
    for name, text in texts.items():
        meta = meta_of(text)
        if meta and re.fullmatch(r'\d{4}-\d{2}-\d{2}\.md', name):
            nights.append({**meta, 'date': name[:-3]})
    return sorted(nights, key=lambda n: n['date'])


def reports_from(paths: list[Path]) -> list[dict]:
    """Essai de la règle 8 : les nuits lues dans des comptes rendus donnés (d'essai compris), non publiés."""
    nights = [meta for path in paths if (meta := meta_of(path.read_text(encoding='utf-8', errors='replace')))]
    return sorted(nights, key=lambda n: n['date'])


def blocking_state(nights: list[dict]) -> dict:
    """Règle 8. La dernière nuit COMPLÈTE (verte ou rouge) décide : rouge, elle bloque. Une nuit outillage, en cours
    ou absente ne bloque pas et ne lève pas un blocage. Rend {blocking, night, red_nights, last, note}."""
    complete = [n for n in nights if n.get('verdict') in ('vert', 'rouge')]
    last = nights[-1] if nights else None
    state = {'blocking': False, 'night': None, 'red_nights': [], 'last': last, 'note': ''}
    if not complete:
        state['note'] = 'aucune nuit complète publiée'
        return state
    decisive = complete[-1]
    if decisive['verdict'] == 'rouge':
        streak = []
        for night in reversed(complete):
            if night['verdict'] != 'rouge':
                break
            streak.append(night['date'])
        state.update(blocking=True, night=decisive, red_nights=sorted(streak))
    if last is not None and last is not decisive:
        state['note'] = f'nuit du {last["date"]} : {last.get("verdict") or last.get("state")} (non bloquante)'
    return state


def fixes_night(task_text: str, red_nights: list[str]) -> str | None:
    """La date de `**Corrige la nuit**: AAAA-MM-JJ` si elle appartient à la série rouge en cours, sinon None."""
    for match in re.finditer(r'^\*\*Corrige la nuit\*\*:\s*(\d{4}-\d{2}-\d{2})', task_text, re.M):
        if match.group(1) in red_nights:
            return match.group(1)
    return None


def merge_verdict(nights: list[dict], task_text: str | None) -> tuple[int, str]:
    """(0 le merge passe | 1 refusé, message pour /merge)."""
    state = blocking_state(nights)
    note = f' ; {state["note"]}' if state['note'] else ''
    if not state['blocking']:
        night = state['last']
        if night is None:
            return 0, 'e2e de nuit : aucune nuit publiée — non bloquant (signalé)'
        verdict = night.get('verdict') or night.get('state')
        if verdict == 'vert':
            return 0, f'e2e de nuit : nuit du {night["date"]} verte'
        return 0, f'e2e de nuit : dernière nuit du {night["date"]} « {verdict} » — non bloquant (signalé){note}'
    night = state['night']
    red = ', '.join(night.get('red') or []) or 'parité (voir le compte rendu)'
    fixed = fixes_night(task_text or '', state['red_nights'])
    if fixed:
        return 0, f'e2e de nuit : nuit du {night["date"]} ROUGE ({red}) — PR corrective (Corrige la nuit {fixed}) : passe'
    return 1, (f'e2e de nuit : nuit du {night["date"]} ROUGE ({red}) — merge refusé (règle 8). Seule la PR qui la '
               f'corrige passe : son task file porte « **Corrige la nuit**: {night["date"]} ». '
               f'Compte rendu : {NIGHT_DIR}/{night["date"]}.md{note}')


# ------------------------------------------------------------------------------------------ verdict d'une nuit

def walk_specs(suite: dict):
    for spec in suite.get('specs', []):
        yield spec
    for child in suite.get('suites', []):
        yield from walk_specs(child)


def scenario_of(spec: dict, test: dict) -> str:
    tags = list(spec.get('tags') or []) + list(test.get('tags') or [])
    ids = [t.lstrip('@') for t in tags if t.lstrip('@').startswith('E2E-')]
    return ids[0] if ids else (spec.get('title') or '?')[:60]


def read_report(path: Path) -> dict[str, list[str]]:
    """Rouges (hors quarantaine), flaky et quarantaines d'un rapport Playwright JSON, par identifiant de scénario."""
    data = json.loads(path.read_text(encoding='utf-8'))
    out = {'red': [], 'flaky': [], 'quarantine': []}
    for suite in data.get('suites', []):
        for spec in walk_specs(suite):
            for test in spec.get('tests', []):
                tags = [t.lstrip('@') for t in list(spec.get('tags') or []) + list(test.get('tags') or [])]
                status = test.get('status')
                sid = scenario_of(spec, test)
                if 'quarantaine' in tags:
                    out['quarantine'].append(sid)
                elif status == 'unexpected':
                    out['red'].append(sid)
                elif status == 'flaky':
                    out['flaky'].append(sid)
    return {key: sorted(set(values)) for key, values in out.items()}


def classify(lane_codes: dict[str, int], gate_code: int | None, red: list[str]) -> str:
    """Règle 7. Un test rouge rapporté est une régression ; sinon une voie en 2 ou une porte muette est « outillage » ;
    sinon la porte décide (1 : écart de parité, donc rouge)."""
    if red:
        return 'rouge'
    if any(code not in (0, 1) for code in lane_codes.values()) or gate_code not in (0, 1):
        return 'outillage'
    return 'vert' if gate_code == 0 else 'rouge'


def lane_verdict(summary: dict) -> int:
    """Le code d'une voie : l'exitCode de son summary.json, sinon 2 (outillage). Un summary absent ne vaut jamais vert."""
    value = summary.get('exitCode')
    return value if value in (0, 1, 2) else 2


def render(meta: dict, why: str, commits: dict[str, list[str]], phases: dict) -> str:
    """Le compte rendu : court, sans donnée de santé (règle 6) — verdict, SHA, durées, identifiants, commits."""
    icon = {'vert': '✅', 'rouge': '🛑', 'outillage': '🔧'}[meta['verdict']]
    lines = [f'<!-- e2e-nuit {json.dumps(meta, ensure_ascii=False)} -->',
             f'# e2e de nuit — {meta["date"]}{" (ESSAI)" if meta.get("essai") else ""}', '',
             f'**Verdict** : {icon} {meta["verdict"]}{" — " + why if why else ""}', '',
             f'- VM : `{meta["lane"]}` ; durée totale : {meta["duration_min"]} min ; '
             f'voies : mobile {meta["lanes"].get("mobile")}, angular {meta["lanes"].get("angular")} ; '
             f'porte : {meta["gate"]}', '', '| Dépôt | Ref jouée | SHA |', '|---|---|---|']
    for repo, info in meta['shas'].items():
        lines.append(f'| {repo} | `{info["ref"]}` | `{info["sha"][:12]}` |')
    if phases:
        lines += ['', 'Phases (s) : ' + ', '.join(f'{k} {round(v / 1000)}' for k, v in phases.items())]
    for key, title in (('red', 'Rouges (hors quarantaine)'), ('flaky', 'Flaky (verts au second essai)'),
                       ('quarantine', 'En quarantaine (posée par l\'humain)')):
        if meta.get(key):
            lines += ['', f'**{title}** : ' + ', '.join(meta[key])]
    if 'help' in meta:
        found = meta['help']
        lines += ['', '**Documentation du médecin** (constat, ne bloque rien) : '
                  + (f'{found["perimees"]} contenu(s) périmé(s), {found["manquants"]} manque(s), {found["couverts"]} couvert(s), '
                     f'{found["ecartes"]} écarté(s)' if found else 'non mesurée (outil en erreur)')]
    if meta['verdict'] == 'rouge':
        since = meta.get('since') or 'aucune nuit verte connue'
        lines += ['', '**Commits en cause** (branche d\'essai, absents de la branche de référence) :' if meta.get('essai')
                  else f'**Merges depuis la dernière nuit verte** ({since}) :']
        for repo, entries in commits.items():
            lines.append(f'- {repo} : ' + ('aucun' if not entries else ''))
            lines += [f'  - `{entry}`' for entry in entries]
        lines += ['', f'`/merge` refuse toute PR tant que cette nuit est la dernière nuit complète, sauf la PR qui la '
                      f'corrige (`**Corrige la nuit**: {meta["date"]}`).']
    if meta['verdict'] == 'outillage':
        lines += ['', 'Panne d\'outillage, pas une régression : aucun merge n\'est en cause, et `/merge` n\'est pas bloqué.']
    return '\n'.join(lines) + '\n'


def help_state(root: Path, ws: Path, shas: dict[str, dict]) -> dict | None:
    """L'état de la documentation du médecin aux SHA joués (task-631, R7). Un constat : une panne rend None, sans effet."""
    names = {'api-mail': 'api-mail', 'client-mobile': 'mobile', 'client-angular': 'web'}
    args = [sys.executable, str(root / 'Tools/aide/aide.py'), '--workspace', str(ws)]
    for repo, info in shas.items():
        args += ['--ref', f'{names[repo]}={info["sha"]}']
    try:
        done = subprocess.run([*args, 'couverture', '--json'], capture_output=True, text=True, encoding='utf-8', timeout=120)
        return json.loads(done.stdout) if done.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def message(meta: dict, why: str, url: str, commits: dict[str, list[str]]) -> str:
    """La notification Telegram : identifiants et SHA seulement, jamais de contenu (règle 6)."""
    head = f'e2e de nuit {meta["date"]}{" [essai]" if meta.get("essai") else ""} ({meta["lane"]}, {meta["duration_min"]} min)'
    if meta['verdict'] == 'vert':
        return f'✅ {head} : vert — {url}'
    if meta['verdict'] == 'outillage':
        return f'🔧 {head} : outillage ({why}) — non bloquant — {url}'
    count = ', '.join(f'{repo} {len(entries)}' for repo, entries in commits.items())
    red = ', '.join(meta.get('red') or []) or 'écart de parité'
    if meta.get('essai'):
        named = '; '.join(entry for entries in commits.values() for entry in entries[:3]) or 'aucun'
        return f'🛑 {head} : ROUGE — {red} — commits en cause : {named} — sans effet sur /merge — {url}'
    return f'🛑 {head} : ROUGE — {red} — merges depuis la dernière nuit verte : {count} — /merge bloqué — {url}'


# ---------------------------------------------------------------------------------------------------- run

class Night:
    def __init__(self, root: Path, workdir: Path, date: str, lane: str, refs: dict[str, str], push: bool):
        self.root, self.ws, self.date, self.lane, self.push = root, workdir, date, lane, push
        self.essai = bool(refs)
        self.refs = {repo: refs.get(repo) or f'origin/{branch}' for repo, (_, branch) in REFERENCE.items()}
        self.out = workdir.parent / 'out' / date
        # Journal de mesure propre à la nuit : le plan de contrôle du couloir n'est jamais sali (son timings.jsonl
        # modifié bloquerait son prochain pull) ; les lignes rejoignent metrics/timings.jsonl d'origin avec le compte
        # rendu, dans le même commit.
        self.ledger = workdir.parent / 'journal'
        self.docker = docker
        self.task = f'e2e-nuit-{date}{"-essai" if self.essai else ""}'

    def persistent(self, mine: bool) -> list[str]:
        names = (self.docker('ps', '-a', '--format', '{{.Names}}') or '').split()
        return persistent(names, aspire_suffix(self.ws / APPHOST), mine=mine)

    def set_aside(self) -> list[str]:
        """Retire les conteneurs persistants du couloir, volumes gardés (la VM est libre : precheck). Rend leurs noms."""
        lane = self.persistent(mine=False)
        if lane and self.docker('rm', '-f', *lane) is None:
            raise NightError(f'conteneurs du couloir non retirés : {", ".join(lane)}')
        return lane

    def restore(self) -> None:
        """Retire les conteneurs persistants de la nuit : le prochain montage du couloir recrée les siens."""
        mine = self.persistent(mine=True)
        if mine:
            self.docker('rm', '-f', *mine)

    def measure(self, repo: str, kind: str, label: str, cwd: Path, command: list[str], env: dict | None = None) -> int:
        args = ['bash', 'Tools/timing/measure.sh', '--task', self.task, '--step', 'e2e-nuit', '--repo', repo,
                '--cwd', str(cwd), '--kind', kind, '--label', label, '--', *command]
        env = {**os.environ, 'FORGE_ROOT': str(self.ledger), **(env or {})}
        env.pop('E2E_SCOPE', None)  # La nuit doit toujours jouer les suites complètes.
        return subprocess.run(args, cwd=self.root, env=env).returncode

    def step(self, action: str, status: str = 'ok', note: str = '') -> None:
        args = ['bash', 'Tools/timing/step.sh', action, '--task', self.task, '--step', 'e2e-nuit']
        if action == 'end':
            args += ['--status', status, '--note', note]
        # FORGE_NOTIFY=off : la nuit envoie son propre message, sans l'alerte générique « étape en échec ».
        subprocess.run(args, cwd=self.root, env={**os.environ, 'FORGE_ROOT': str(self.ledger), 'FORGE_NOTIFY': 'off'})

    def prepare(self) -> dict[str, dict]:
        """Chaque dépôt dans son clone de nuit, en HEAD détachée sur sa ref. Rend {repo: {ref, sha}}."""
        shas = {}
        for repo, (path, _) in REFERENCE.items():
            ref = self.refs[repo]
            ensure_allowed(ref)
            work, dest = self.root / path, self.ws / path
            if not (dest / '.git').exists():
                url = git(work, 'remote', 'get-url', 'origin')
                dest.parent.mkdir(parents=True, exist_ok=True)
                # Objets repris du clone de travail (lecture seule), puis clone autonome (--dissociate).
                subprocess.run(['git', 'clone', '-q', '--no-checkout', '--reference-if-able', str(work),
                                '--dissociate', url, str(dest)], check=True)
            name = ref.removeprefix('origin/')
            git(dest, 'fetch', '-q', '--prune', 'origin', f'+refs/heads/{name}:refs/remotes/origin/{name}')
            git(dest, 'checkout', '-q', '--force', '--detach', f'origin/{name}')
            git(dest, 'clean', '-q', '-fd')
            shas[repo] = {'ref': ref, 'sha': git(dest, 'rev-parse', 'HEAD')}
        for shared in SHARED:
            source, target = self.root / shared, self.ws / shared
            if target.exists() or target.is_symlink():
                continue
            if not source.exists():
                raise NightError(f'{shared} absent du workspace du couloir (Tools/devvm/e2e-prereqs.sh)')
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.symlink_to(source, target_is_directory=source.is_dir())
            except OSError:  # Windows sans le privilège des liens (poste) : copie ; les VM Linux lient
                (shutil.copytree if source.is_dir() else shutil.copyfile)(source, target)
        return shas

    def play(self) -> tuple[dict[str, int], dict]:
        """Les deux voies l'une après l'autre ; une voie en code 2 est rejouée une fois (règle 7). Rend codes et phases."""
        codes, phases = {}, {}
        for lane, spec in LANES.items():
            for attempt in (1, 2):
                for rel in (REPORTS[lane], spec['summary']):
                    (self.ws / rel).unlink(missing_ok=True)
                self.measure(spec['repo'], 'e2e', lane, self.ws / spec['cwd'], spec['command'], spec['env'])
                summary = read_json(self.ws / spec['summary'])
                codes[lane] = lane_verdict(summary)
                phases.update({f'{lane}.{k}': v for k, v in (summary.get('phases') or {}).items()})
                if (self.ws / REPORTS[lane]).is_file():
                    shutil.copyfile(self.ws / REPORTS[lane], self.out / f'{lane}-report.json')
                self.keep(f'{lane}-{attempt}')
                if codes[lane] != 2:
                    break
                if attempt == 1:
                    print(f'[e2e-nuit] voie {lane} en code 2 (outillage) : rejouée une fois', flush=True)
        return codes, phases

    def keep(self, attempt: str) -> None:
        """Journaux et summary du passage, copiés hors des dossiers que le rejeu vide (local, jamais publiés)."""
        dest = self.out / f'passage-{attempt}'
        shutil.rmtree(dest, ignore_errors=True)
        for rel in KEEP:
            source = self.ws / rel
            target = dest / rel.replace('/', '_')
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target)
            elif source.is_file():
                shutil.copyfile(source, target)

    def gate(self) -> int | None:
        present = [lane for lane in REPORTS if (self.out / f'{lane}-report.json').is_file()]
        if len(present) < len(REPORTS) or not (self.ws / GATE_TOOL).is_file():
            return None
        (self.out / 'e2e-log.md').unlink(missing_ok=True)
        args = ['dotnet', str(self.ws / GATE_TOOL), 'gate', '--catalog', str(self.ws / 'Api/Mail/e2e/scenarios.yml')]
        for lane in REPORTS:
            args += ['--report', f'{lane}={self.out / f"{lane}-report.json"}']
        args += ['--out', str(self.out / 'e2e-log.md')]
        code = self.measure('api-mail', 'e2e', 'gate', self.ws / 'Api/Mail', args)
        return code if code in (0, 1) and (self.out / 'e2e-log.md').is_file() else None

    def commits_vs_reference(self, shas: dict[str, dict]) -> dict[str, list[str]]:
        """Essai : les commits de la branche jouée qui manquent à la branche de référence, par dépôt surchargé."""
        commits = {}
        for repo, info in shas.items():
            path, branch = REFERENCE[repo]
            if info['ref'] == f'origin/{branch}':
                continue
            dest = self.ws / path
            git(dest, 'fetch', '-q', 'origin', f'+refs/heads/{branch}:refs/remotes/origin/{branch}', check=False)
            log = git(dest, 'log', '--format=%h %s', '-n', '30', f'origin/{branch}..{info["sha"]}', check=False)
            commits[repo] = [line[:100] for line in log.splitlines() if line]
        return commits

    def epreuves(self, shas: dict[str, dict]) -> tuple[dict, list[str]]:
        """Les épreuves, sur les clones de nuit (task-645). Un constat : rien de ce qui casse ici ne touche le verdict e2e.
        Rend ({etat, compteurs}, section du compte rendu)."""
        if 'api-mail' not in shas:  # préparation en échec : le clone est celui d'une autre nuit
            return {'etat': 'outillage', 'compteurs': 'épreuves : non jouées'}, \
                ['', '## Épreuves', '', '**🔧 outillage** — non jouées, la préparation de la nuit a échoué.']
        try:
            # Importés ici : un module d'épreuves cassé ne doit empêcher ni la nuit, ni le contrôle de `/merge`.
            sys.path[:0] = [str(TOOLS / name) for name in ('epreuve', 'mutation')]
            import rejeu
            from mutation import stop_on_signal
            stop_on_signal()  # un arrêt demandé arrête aussi les tests en cours
            result = rejeu.replay(self.ws / REFERENCE['api-mail'][0], self.root, self.out / 'epreuves', self.date, EPREUVES_MINUTES)
            since, commits = None, None
            if result.get('nouveaux'):
                since, commits = (None, self.commits_vs_reference(shas)) if self.essai else \
                    self.commits_since(shas, lambda n: (n.get('epreuves') or {}).get('etat') == 'ok')
            section, counters, state = rejeu.render(result, since, commits), rejeu.counters(result), result['etat']
        except Exception as error:  # noqa: BLE001 — toute panne des épreuves reste dans leur section
            reason = ' '.join(f'{type(error).__name__} : {error}'.split())[:300]
            reason = getattr(sys.modules.get('rejeu'), 'safe', str)(reason)  # un extrait de build n'est pas relu : même filtre qu'un exemple
            result, counters, state = {}, 'épreuves : outillage', 'outillage'
            section = ['', '## Épreuves', '', f'**🔧 outillage** — constat, sans effet sur le verdict e2e ni sur `/merge`. Raison : {reason}']
        return {'etat': state, 'compteurs': counters, 'minutes': result.get('minutes')}, section

    def commits_since_green(self, shas: dict[str, dict]) -> tuple[str | None, dict[str, list[str]]]:
        return self.commits_since(shas, lambda n: n.get('verdict') == 'vert')

    def commits_since(self, shas: dict[str, dict], clean) -> tuple[str | None, dict[str, list[str]]]:
        """Les merges depuis la dernière nuit que `clean` accepte."""
        greens = [n for n in night_reports(self.root) if clean(n) and n['date'] <= self.date]
        if not greens:
            return None, {repo: [] for repo in shas}
        last = greens[-1]
        commits = {}
        for repo, info in shas.items():
            before = ((last.get('shas') or {}).get(repo) or {}).get('sha')
            dest = self.ws / REFERENCE[repo][0]
            if not before or not exists(dest, before):
                commits[repo] = []
                continue
            log = git(dest, 'log', '--first-parent', '--format=%h %s', '-n', '30', f'{before}..{info["sha"]}', check=False)
            commits[repo] = [line[:100] for line in log.splitlines() if line]
        return last['date'], commits

    def journal(self) -> Path:
        return self.ledger / 'metrics' / 'timings.jsonl'

    def publish(self, text: str) -> str:
        """Le compte rendu et les lignes de mesure de la nuit, en un commit sur origin/develop."""
        rel = f'{NIGHT_DIR}/{"essai/" if self.essai else ""}{self.date}{"-" + self.lane if self.essai else ""}.md'
        (self.out / Path(rel).name).write_text(text, encoding='utf-8')
        if self.push:
            files = {rel: text}
            lines = self.journal().read_text(encoding='utf-8') if self.journal().is_file() else ''
            if lines.strip():
                files['metrics/timings.jsonl'] = appended(self.root, 'metrics/timings.jsonl', lines)
            commit_files(self.root, files, f'chore(e2e-nuit): compte rendu de la nuit du {self.date} ({self.lane})')
            self.journal().unlink(missing_ok=True)
        return rel

    def url(self, rel: str) -> str:
        remote = git(self.root, 'remote', 'get-url', 'origin', check=False)
        match = re.search(r'github\.com[:/](.+?)(?:\.git)?$', remote)
        return f'https://github.com/{match.group(1)}/blob/{BRANCH}/{rel}' if match else rel

    def run(self) -> int:
        started = datetime.datetime.now()
        self.out.mkdir(parents=True, exist_ok=True)
        for old in sorted(p for p in self.out.parent.iterdir() if p.is_dir())[:-KEEP_NIGHTS]:
            shutil.rmtree(old, ignore_errors=True)  # rapports et journaux locaux : les 14 dernières nuits
        (self.ledger / 'tasks').mkdir(parents=True, exist_ok=True)  # measure.sh reconnaît une racine à tasks/
        (self.ledger / 'metrics').mkdir(parents=True, exist_ok=True)
        self.journal().unlink(missing_ok=True)  # jamais les lignes d'une nuit précédente
        self.step('start')
        why, shas, codes, phases, gate_code, found = '', {}, {'mobile': 2, 'angular': 2}, {}, None, {}
        try:
            shas = self.prepare()
            for repo, path in CLIENTS:
                if self.measure(repo, 'restore', 'npm-ci', self.ws / path,
                                ['npm', 'ci', '--no-audit', '--no-fund']) != 0:
                    raise NightError(f'npm ci en échec ({path})')
            self.set_aside()
            try:
                codes, phases = self.play()
            finally:
                self.restore()
            gate_code = self.gate()
            for lane in REPORTS:
                report = self.out / f'{lane}-report.json'
                if report.is_file():
                    for key, values in read_report(report).items():
                        found.setdefault(key, set()).update(values)
        except (NightError, subprocess.CalledProcessError, OSError, ValueError) as error:
            why = f'préparation : {str(error)[:160]}'
        lists = {key: sorted(found.get(key, set())) for key in ('red', 'flaky', 'quarantine')}
        verdict = classify(codes, gate_code, lists['red'])
        if verdict == 'outillage' and not why:
            broken = [lane for lane, code in codes.items() if code not in (0, 1)]
            why = (f'voie(s) {", ".join(broken)} en code 2 après un rejeu' if broken
                   else 'porte non jouée ou muette : rapport ou outil absent')
        since, commits = (None, {})
        if verdict == 'rouge':
            since, commits = (None, self.commits_vs_reference(shas)) if self.essai else self.commits_since_green(shas)
        meta = {'date': self.date, 'lane': self.lane, 'state': 'fini', 'verdict': verdict, 'essai': self.essai,
                'duration_min': round((datetime.datetime.now() - started).total_seconds() / 60),
                'lanes': codes, 'gate': gate_code, 'shas': shas, 'since': since, **lists,
                'help': help_state(self.root, self.ws, shas)}
        meta['epreuves'] = {'etat': 'en cours'}
        self.step('end', 'ok' if verdict == 'vert' else 'failed', f'verdict {verdict}')
        # Le verdict e2e d'abord, publié et annoncé : `/merge` en dépend, et rien de ce qui suit ne peut plus le perdre.
        rel = self.publish(render(meta, why, commits, phases) + '\n## Épreuves\n\nEn cours au moment de la publication.\n')
        text = message(meta, why, self.url(rel), commits)
        subprocess.run(['bash', 'Tools/notify/notify.sh', 'send', text], cwd=self.root)
        print(text, flush=True)
        meta['epreuves'], section = self.epreuves(shas)
        try:
            self.publish(render(meta, why, commits, phases) + '\n'.join(section) + '\n')
        except (NightError, subprocess.CalledProcessError, OSError, ValueError) as error:
            print(f'[e2e-nuit] section des épreuves non publiée : {str(error)[:160]}', flush=True)
        if meta['epreuves']['etat'] not in ('ok', 'absente'):
            text = f'🔎 nuit {self.date}{" [essai]" if self.essai else ""} ({self.lane}), {meta["epreuves"]["compteurs"]} — {self.url(rel)}'
            subprocess.run(['bash', 'Tools/notify/notify.sh', 'send', text], cwd=self.root)
            print(text, flush=True)
        return VERDICT_CODE[verdict]


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------------------------------------------- CLI

def cmd_precheck(root: Path, date: str, lane: str) -> int:
    git(root, 'fetch', '-q', 'origin', BRANCH, check=False)
    reasons = busy_reasons(root, lane)
    if reasons:
        for case, detail in reasons:
            print(f'[e2e-nuit] VM occupée ({case}) : {detail}')
        return PRECHECK[reasons[0][0]]
    mine, holder = claim_night(root, date, lane)
    if not mine:
        print(f'[e2e-nuit] la nuit du {date} est déjà prise par {holder}')
        return PRECHECK['taken']
    print(f'[e2e-nuit] nuit du {date} prise par {lane}')
    return 0


def cmd_busy(root: Path, lane: str) -> int:
    git(root, 'fetch', '-q', 'origin', BRANCH, check=False)
    reasons = busy_reasons(root, lane)
    for case, detail in reasons:
        print(f'VM occupée ({case}) : {detail}')
    if not reasons:
        print(f'VM {lane} libre')
    return 1 if reasons else 0


def parse_refs(values: list[str]) -> dict[str, str]:
    refs = {}
    for value in values or []:
        repo, _, ref = value.partition('=')
        if repo not in REFERENCE or not ref:
            raise NightError(f'--ref attend dépôt=ref avec dépôt parmi {", ".join(REFERENCE)} : « {value} »')
        ensure_allowed(ref)
        refs[repo] = ref if ref.startswith('origin/') else f'origin/{ref}'
    return refs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    p_pre = sub.add_parser('precheck')
    p_pre.add_argument('--date')
    p_run = sub.add_parser('run')
    p_run.add_argument('--date')
    p_run.add_argument('--workdir', type=Path, default=Path.home() / 'e2e-nuit' / 'ws')
    p_run.add_argument('--ref', action='append', default=[],
                       help='ESSAI seulement : dépôt=branche (compte rendu sous essai/, ni verrou ni blocage de /merge)')
    p_run.add_argument('--no-push', action='store_true', help='compte rendu écrit localement, ni verrou ni push')
    sub.add_parser('status')
    sub.add_parser('busy')
    p_merge = sub.add_parser('merge-check')
    p_merge.add_argument('--task-file', type=Path)
    p_merge.add_argument('--reports', type=Path, nargs='*',
                         help='essai : nuits lues dans ces comptes rendus au lieu des nuits publiées (aucun = aucune nuit)')
    args = parser.parse_args(argv)
    root, lane = ROOT, lane_id()
    try:
        if args.cmd == 'precheck':
            return cmd_precheck(root, args.date or night_date(), lane)
        if args.cmd == 'busy':
            return cmd_busy(root, lane)
        if args.cmd in ('status', 'merge-check'):
            git(root, 'fetch', '-q', 'origin', BRANCH, check=False)
            text = args.task_file.read_text(encoding='utf-8') if getattr(args, 'task_file', None) else None
            reports = getattr(args, 'reports', None)
            code, msg = merge_verdict(night_reports(root) if reports is None else reports_from(reports), text)
            print(msg)
            return code
        date = args.date or night_date()
        refs = parse_refs(args.ref)
        git(root, 'fetch', '-q', 'origin', BRANCH, check=False)
        reasons = busy_reasons(root, lane)
        if reasons:
            for case, detail in reasons:
                print(f'[e2e-nuit] VM occupée ({case}) : {detail} — la nuit ne joue pas')
            return 4
        if not refs and not args.no_push:
            mine, holder = claim_night(root, date, lane)
            if not mine:
                print(f'[e2e-nuit] la nuit du {date} est déjà prise par {holder}')
                return 3
        return Night(root, args.workdir, date, lane, refs, push=not args.no_push).run()
    except NightError as error:
        print(f'[e2e-nuit] erreur d\'outil : {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
