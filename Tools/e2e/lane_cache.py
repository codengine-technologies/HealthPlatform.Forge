#!/usr/bin/env python
"""Voie e2e incrémentale : ne rejouer une voie que si le code qu'elle couvre a changé.

Une voie (mobile, angular) est **réutilisée** quand son empreinte — l'état exact des dépôts
qu'elle couvre et le périmètre joué — est celle d'un passage vert déjà enregistré : la preuve existe pour ce code,
la rejouer n'apprend rien. Sinon elle est jouée, son rapport copié aussitôt (la voie Angular
vide le dossier de sortie mobile), et un code 2 (outillage) est rejoué **une fois**.

Empreinte d'un dépôt : son HEAD, le diff de l'arbre de travail et le contenu des fichiers non
suivis (hors .gitignore). Ce qui couvre aussi un arbre modifié non encore commité (du temps où
`client-angular` était en code-only, jusqu'au 2026-12-10, c'était son cas permanent).

    python Tools/e2e/lane_cache.py run --task task-373 --lane mobile --out "$TEMP/forge-e2e/task-373"
    python Tools/e2e/lane_cache.py fingerprint --lane angular
    python Tools/e2e/lane_cache.py status
    python Tools/e2e/lane_cache.py forget [--lane mobile]

Codes de sortie de `run` : ceux de la voie (0 vert, 1 rouge, 2 outillage). Une voie réutilisée
sort en 0. Voir agents/e2e.md, Step 1.

Depuis le 2026-12-12 (bascule de task-519), `/e2e` passe toutes ses voies d'un coup :

    python Tools/e2e/lane_cache.py run --task task-373 --lane mobile --lane angular --out "$TEMP/forge-e2e/task-373"

Une voie verte inchangée est réutilisée ; s'il reste les deux voies à jouer, elles sont jouées ENSEMBLE, sur un seul
montage du backend (`npm run e2e:headless:all`, socle + scénarios ajoutés ou montés de version) ; s'il n'en reste qu'une, elle est
jouée seule. Chaque voie garde son verdict, son rapport et sa mémoire de passage vert. Sortie : le pire des codes.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

CATALOG = 'e2e/scenarios.yml'
ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'metrics' / '.state' / 'e2e-green'

# Une voie, les dépôts qu'elle couvre, et comment la jouer. `scope` borne l'empreinte à un
# sous-dossier : la voie Angular monte son backend par l'orchestrateur mobile (e2e/), pas par
# l'application mobile.
LANES = {
    'mobile': {
        'repos': [('api-mail', 'Api/Mail', None), ('client-mobile', 'Client/Mobile', None)],
        'repo': 'client-mobile',
        'cwd': 'Client/Mobile',
        'command': ['npm', 'run', 'e2e:headless'],
        'report': 'Client/Mobile/e2e/headless/out/report.json',
        'summary': 'Client/Mobile/e2e/headless/out/summary.json',
        'env': {},
    },
    'angular': {
        'repos': [
            ('api-mail', 'Api/Mail', None),
            ('client-angular', 'Client/Angular', 'front'),
            ('client-mobile-e2e', 'Client/Mobile', 'e2e'),
        ],
        'repo': 'client-angular',
        'cwd': 'Client/Angular/front',
        'command': ['npm', 'run', 'e2e:mss'],
        'report': 'Client/Angular/front/e2e/mss-e2e/out/report.json',
        'summary': 'Client/Angular/front/e2e/mss-e2e/out/summary.json',
        'env': {'NX_PLUGIN_NO_TIMEOUTS': 'true'},
    },
}

# task-519 — les deux voies sur UN montage du backend, jouées en même temps par l'orchestrateur mobile
# (`run.mjs --with-angular`). La voie Angular y est bornée à 100 min (au-delà : code 2), sous la limite de 2 h d'une
# commande en arrière-plan (mémoire e2e-run-arriere-plan-limite-de-temps). Ce n'est pas une voie : pas d'empreinte, pas
# de mémoire ; chaque voie couverte garde les siennes.
BOTH = {
    'lanes': ('mobile', 'angular'),
    'repo': 'client-mobile',
    'cwd': 'Client/Mobile',
    'command': ['npm', 'run', 'e2e:headless:all'],
    'env': {'NX_PLUGIN_NO_TIMEOUTS': 'true', 'E2E_ANGULAR_TIMEOUT_MIN': '100'},
}


def git(path: Path, *args: str) -> bytes:
    return subprocess.run(['git', '-C', str(path), *args], check=True, capture_output=True).stdout


def repo_state(path: Path, scope: str | None) -> dict:
    """HEAD, et l'empreinte de ce qui n'est pas commité, bornée à `scope`."""
    spec = ['--', scope] if scope else []
    head = git(path, 'rev-parse', 'HEAD').decode().strip()
    digest = hashlib.sha256()
    digest.update(git(path, 'diff', 'HEAD', '--binary', *spec))
    untracked = git(path, 'ls-files', '--others', '--exclude-standard', '-z', *spec).split(b'\0')
    for name in sorted(n for n in untracked if n):
        digest.update(name + b'\0')
        file = path / name.decode('utf-8', 'surrogateescape')
        if file.is_file():
            digest.update(hashlib.sha256(file.read_bytes()).digest())
    dirty = digest.hexdigest()
    clean = hashlib.sha256().hexdigest()
    return {'head': head, 'dirty': None if dirty == clean else dirty[:16]}


def versions_at(api: Path, ref: str) -> dict:
    return {row['id']: row['version'] for row in yaml.safe_load(git(api, 'show', f'{ref}:{CATALOG}'))['scenarios']}


def task_scope(api: Path, since: str | None = None) -> str:
    """Comparer le catalogue de travail (y compris les fichiers non commités) à origin/develop.

    `since` (task-539, synchronisation) : la base de la branche AVANT sa fusion avec develop. Les scénarios que
    develop a créés ou montés de version depuis cette base sont joués aussi : la fusion les a croisés avec le
    code de la task, et c'est cette rencontre que la synchronisation doit prouver.
    """
    references = [versions_at(api, 'origin/develop')]
    if since:
        references.append(versions_at(api, since))
    current = yaml.safe_load((api / CATALOG).read_bytes())['scenarios']
    if not any(row.get('socle') is True for row in current):
        raise ValueError('Socle vide')
    changed = sorted(row['id'] for row in current
                     if any(row['id'] not in ref or row['version'] > ref[row['id']] for ref in references))
    if not all(re.fullmatch(r'E2E-[A-Z]+-[0-9]{3}', name) for name in changed):
        raise ValueError('Identifiant de scénario invalide')
    return ','.join(['socle', *changed])


def fingerprint(lane: str, root: Path | None = None, selection: str | None = None) -> dict:
    """L'état des dépôts couverts par la voie, et son condensé."""
    root = root or ROOT
    repos = {name: repo_state(root / path, scope) for name, path, scope in LANES[lane]['repos']}
    scope = selection or task_scope(root / 'Api/Mail')
    key = hashlib.sha256(json.dumps([repos, scope], sort_keys=True).encode()).hexdigest()[:20]
    return {'lane': lane, 'key': key, 'repos': repos, 'scope': scope}


def record_path(lane: str, cache: Path | None = None) -> Path:
    return (cache or CACHE) / f'{lane}.json'


def lookup(lane: str, fp: dict, cache: Path | None = None) -> dict | None:
    """Le dernier passage vert de la voie, s'il a la même empreinte et que son rapport existe."""
    cache = cache or CACHE
    path = record_path(lane, cache)
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding='utf-8'))
    report = cache / record.get('report', '')
    if record.get('key') != fp['key'] or not report.is_file():
        return None
    return record


def remember(lane: str, fp: dict, report: Path, task: str, cache: Path | None = None) -> None:
    """Enregistre un passage vert : son empreinte et une copie de son rapport."""
    cache = cache or CACHE
    cache.mkdir(parents=True, exist_ok=True)
    kept = f'{lane}-{fp["key"]}.json'
    shutil.copyfile(report, cache / kept)
    for old in cache.glob(f'{lane}-*.json'):
        if old.name != kept:
            old.unlink()
    record = {**fp, 'task': task, 'report': kept,
              'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds')}
    record_path(lane, cache).write_text(json.dumps(record, indent=2), encoding='utf-8')


def git_bash() -> str:
    """Le bash de Git, jamais celui de WSL.

    Sous Windows, un processus lancé sans chemin cherche dans System32 AVANT le PATH : `bash` y est
    le bash de WSL, qui lit les scripts du poste avec leurs fins de ligne CRLF et des chemins
    /mnt/d/… (constaté au premier essai réel : « $'\\r': command not found », code 2).
    """
    candidates = [shutil.which('bash'), r'C:\Program Files\Git\bin\bash.exe',
                  r'C:\Program Files\Git\usr\bin\bash.exe']
    for candidate in candidates:
        lowered = (candidate or '').lower()
        if candidate and os.path.isfile(candidate) and 'system32' not in lowered and 'windowsapps' not in lowered:
            return candidate
    return 'bash'


def nuget_env(environ: dict | None = None, token=None) -> dict:
    """GH_TOKEN pour la source NuGet GitHub Packages, s'il manque : le jeton de `gh` (best-effort).

    Le montage e2e restaure api-mail ; le nuget.config lit %GH_TOKEN%, défini nulle part sur le poste. Sans lui, une
    restauration qui doit interroger la source sort en NU1301 / 401, et la voie en code 2 sans rien prouver (constaté au
    premier passage de la bascule, 2026-12-12 ; mémoire loadtest-bench-prerequis-manquants).
    """
    environ = os.environ if environ is None else environ
    if environ.get('GH_TOKEN'):
        return {}
    try:
        value = token() if token else subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True,
                                                     timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return {}
    return {'GH_TOKEN': value} if value else {}


def measure(task: str, lane: str, label: str, command: list[str], cwd: str, env: dict) -> int:
    """Une commande enveloppée par Tools/timing/measure.sh (sortie et code inchangés)."""
    conf = BOTH if lane == 'both' else LANES[lane]
    # Chemin RELATIF, résolu depuis ROOT : bash (Git Bash) mutile un chemin Windows absolu à
    # antislashs (« D:TechWatch… », code 127, voie jamais lancée — constaté au premier essai réel).
    args = [git_bash(), 'Tools/timing/measure.sh', '--task', task, '--step', 'e2e',
            '--repo', conf['repo'], '--cwd', cwd, '--kind', 'e2e', '--label', label, '--', *command]
    code = subprocess.run(args, cwd=ROOT, env={**os.environ, **nuget_env(), **env}).returncode
    # Toute sortie autre que 0 (vert) ou 1 (rouge) est une panne d'outillage : la porte ne connaît que
    # 0, 1 et 2, et un 127 (commande introuvable) ne prouve rien.
    return code if code in (0, 1) else 2


def play(task: str, lane: str, out: Path, scope: str, command: list[str] | None = None) -> int:
    """Joue la voie (au plus deux fois sur un code 2) et copie son rapport dans `out`."""
    conf = LANES[lane]
    report = ROOT / conf['report']
    code = 2
    for attempt in (1, 2):
        report.unlink(missing_ok=True)
        code = measure(task, lane, lane, command or conf['command'], conf['cwd'], {**conf['env'], 'E2E_SCOPE': scope})
        if report.is_file():
            shutil.copyfile(report, out / f'{lane}-report.json')
        if code != 2:
            break
        if attempt == 1:
            print(f'[lane-cache] voie {lane} : code 2 (outillage), rejouée une fois', flush=True)
    return code


def reuse(task: str, lane: str, out: Path, scope: str | None = None) -> dict | None:
    """La voie, si un passage vert de la même empreinte existe : son rapport recopié, son état écrit. Sinon None."""
    (out / f'{lane}-report.json').unlink(missing_ok=True)
    before = fingerprint(lane, selection=scope)
    known = lookup(lane, before)
    if known is None:
        return before
    shutil.copyfile(CACHE / known['report'], out / f'{lane}-report.json')
    measure(task, lane, f'{lane}-reused', ['true'], '.', {})
    print(f'[lane-cache] voie {lane} RÉUTILISÉE : verte sur la même empreinte {before["key"]} '
          f'({known["task"]}, {known["at"]})', flush=True)
    write_state(out, lane, before, 'reused', known)
    return None


def settle(task: str, lane: str, out: Path, before: dict, code: int, mode: str) -> None:
    """Après une voie jouée : mémoriser un vert dont l'empreinte n'a pas bougé, et écrire son état."""
    after = fingerprint(lane, selection=before['scope'])
    if code == 0 and after['key'] == before['key'] and (out / f'{lane}-report.json').is_file():
        remember(lane, before, out / f'{lane}-report.json', task)
    elif code == 0:
        print(f'[lane-cache] voie {lane} verte, NON mémorisée : le code a changé pendant la voie', flush=True)
    write_state(out, lane, before, 'played', {'code': code, 'mode': mode, **phases_of(lane)})


def run(task: str, lane: str, out: Path, command: list[str] | None = None) -> int:
    out.mkdir(parents=True, exist_ok=True)
    before = reuse(task, lane, out)
    if before is None:
        return 0
    code = play(task, lane, out, before['scope'], command)
    settle(task, lane, out, before, code, 'alone')
    return code


def run_lanes(task: str, lanes: list[str], out: Path, since: str | None = None) -> int:
    """Toutes les voies demandées : réutilisées si possible, jouées ENSEMBLE s'il en reste deux, seule sinon."""
    out.mkdir(parents=True, exist_ok=True)
    (out / 'scope.txt').unlink(missing_ok=True)
    scope = task_scope(ROOT / 'Api/Mail', since)
    (out / 'scope.txt').write_text(scope, encoding='utf-8')
    print(f'[lane-cache] socle + {scope.count(",")} scénarios créés : {scope}', flush=True)
    pending = {}
    for lane in dict.fromkeys(lanes):
        before = reuse(task, lane, out, scope)
        if before is not None:
            pending[lane] = before
    if len(pending) < 2:
        codes = [play(task, lane, out, scope) for lane in pending]
        for (lane, before), code in zip(pending.items(), codes):
            settle(task, lane, out, before, code, 'alone')
        return max(codes, default=0)
    codes = play_both(task, out, scope)
    for lane, before in pending.items():
        settle(task, lane, out, before, codes[lane], 'both')
    return max(codes.values())


def play_both(task: str, out: Path, scope: str) -> dict[str, int]:
    """Les deux voies sur un montage (au plus deux fois sur un code 2) ; le verdict de chacune, lu dans son summary."""
    codes = {lane: 2 for lane in BOTH['lanes']}
    for attempt in (1, 2):
        for lane in BOTH['lanes']:
            (ROOT / LANES[lane]['report']).unlink(missing_ok=True)
            (ROOT / LANES[lane]['summary']).unlink(missing_ok=True)
        code = measure(task, 'both', 'both', BOTH['command'], BOTH['cwd'], {**BOTH['env'], 'E2E_SCOPE': scope})
        codes = verdicts(code)
        for lane in BOTH['lanes']:
            report = ROOT / LANES[lane]['report']
            if report.is_file():
                shutil.copyfile(report, out / f'{lane}-report.json')
        if 2 not in codes.values():
            break
        if attempt == 1:
            print('[lane-cache] voies mobile + angular : code 2 (outillage), rejouées une fois', flush=True)
    return codes


def verdicts(code: int) -> dict[str, int]:
    """Le code de chaque voie d'un passage commun : summary mobile (son exitCode, et angular.exitCode), sinon 2."""
    summary = read_json(ROOT / LANES['mobile']['summary'])
    mobile = summary.get('exitCode')
    angular = (summary.get('angular') or {}).get('exitCode')
    as_code = lambda value: value if value in (0, 1, 2) else 2  # noqa: E731 — un verdict absent ne prouve rien
    if code == 2 and mobile is None:
        return {'mobile': 2, 'angular': 2}
    return {'mobile': as_code(mobile), 'angular': as_code(angular)}


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def phases_of(lane: str) -> dict:
    """Durée et phases de la voie (summary.json de task-519), pour le ## E2E log : montage, suite, parité, démontage."""
    summary = read_json(ROOT / LANES[lane]['summary'])
    return {key: summary[key] for key in ('phases', 'durationMs') if key in summary}


def write_state(out: Path, lane: str, fp: dict, how: str, detail: dict) -> None:
    """Ce que le ## E2E log cite : la voie, jouée ou réutilisée, et les HEAD des dépôts couverts."""
    state = {'lane': lane, 'how': how, 'key': fp['key'], 'repos': fp['repos'], 'scope': fp['scope'], **detail}
    (out / f'{lane}-lane.json').write_text(json.dumps(state, indent=2), encoding='utf-8')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    p_run = sub.add_parser('run')
    p_run.add_argument('--task', required=True)
    p_run.add_argument('--lane', required=True, choices=LANES, action='append',
                       help='une voie, ou les deux (--lane mobile --lane angular) : jouées ensemble s\'il faut les jouer')
    p_run.add_argument('--out', required=True, type=Path)
    p_run.add_argument('--since-base', metavar='SHA',
                       help='synchronisation (task-539) : base de la branche avant sa fusion avec develop ; '
                            'les scénarios créés ou montés de version par develop depuis sont joués aussi')
    p_fp = sub.add_parser('fingerprint')
    p_fp.add_argument('--lane', required=True, choices=LANES)
    sub.add_parser('status')
    p_forget = sub.add_parser('forget')
    p_forget.add_argument('--lane', choices=LANES)
    args = parser.parse_args()

    if args.cmd == 'run':
        try:
            return run_lanes(args.task, args.lane, args.out, args.since_base)
        except (OSError, subprocess.CalledProcessError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
            print(f'[lane-cache] périmètre ou outillage indisponible : {exc}', file=sys.stderr)
            return 2
    if args.cmd == 'fingerprint':
        print(json.dumps(fingerprint(args.lane), indent=2))
        return 0
    if args.cmd == 'status':
        for lane in LANES:
            path = record_path(lane)
            known = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None
            current = fingerprint(lane)['key']
            if known is None:
                print(f'{lane}: aucun passage vert mémorisé (empreinte actuelle {current})')
            else:
                same = 'IDENTIQUE — sera réutilisée' if known['key'] == current else 'différente — sera rejouée'
                print(f'{lane}: vert {known["task"]} {known["at"]} ; empreinte {same}')
        return 0
    for lane in [args.lane] if args.lane else LANES:
        record_path(lane).unlink(missing_ok=True)
        for old in CACHE.glob(f'{lane}-*.json'):
            old.unlink()
    return 0


if __name__ == '__main__':
    sys.exit(main())
