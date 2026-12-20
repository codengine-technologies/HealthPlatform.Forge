#!/usr/bin/env python
"""Campagnes d'audit de code par Codex (task-577) : clones dédiés, cage, contrôle et registre des findings.

Une campagne confie à Codex la recherche de défauts dans un périmètre du code, sur une VM libre. Codex ne lit que des
clones dédiés, sans secret ni jeu de données, et il ne peut rien pousser. Il tourne dans une cage bubblewrap : le home
de l'utilisateur est masqué, l'environnement est vidé, Docker est absent, seul le réseau reste. La cage est la garantie,
pas la consigne : Orca lance ses agents en accès total (constaté sur forge-6 le 2026-12-20), d'où cet exécuteur à part.
Le poste récupère le rapport, le contrôle, le fait contre-vérifier par Claude, puis le publie.

    python3 Tools/audit/audit.py prepare --root ~/HealthPlatform --workdir ~/audit/ws --perimetre envoi-brouillons
    python3 Tools/audit/audit.py verify  --workdir ~/audit/ws --codex-home ~/audit/codex-home   # isolement prouvé
    python3 Tools/audit/audit.py cage    --workdir ~/audit/ws --codex-home ~/audit/codex-home -- {commande}
    python3 Tools/audit/audit.py brief   --perimetre envoi-brouillons --registry Docs/audits/code/registre.md --campagne …
    python3 Tools/audit/audit.py check   --report rapport.md --clone api-mail=Api/Mail [--final] [--registry …]
    python3 Tools/audit/audit.py finalize --report rapport.md --registry Docs/audits/code/registre.md --clone …

Codes de sortie : 0 ok ; 1 refus (rapport fautif, isolement non prouvé) ; 2 erreur d'outil ; 64 usage.
Tests : python -m unittest Tools/audit/test_audit.py
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PERIMETRES = HERE / 'perimetres'
BRIEF = HERE / 'brief-codex.md'
REGISTRY = 'Docs/audits/code/registre.md'
AUDIT_DIR = 'Docs/audits/code'

# Les dépôts qu'une campagne peut auditer, et la seule branche d'où partent leurs clones. Jamais `next` ni `master`
# (client-angular, décision humaine du 2026-12-10).
REPOS = {
    'api-mail': {'path': 'Api/Mail', 'branch': 'develop',
                 'restore': ['dotnet', 'restore', 'HealthPlatform.Api.Mail.sln']},
    'api-mcp': {'path': 'Api/Mcp', 'branch': 'develop', 'restore': ['dotnet', 'restore', 'HealthPlatform.Api.Mcp.sln']},
    'client-mobile': {'path': 'Client/Mobile', 'branch': 'develop', 'restore': ['npm', 'ci']},
    'client-angular': {'path': 'Client/Angular', 'branch': 'feature/nova-mss-weda-integration',
                       'restore': ['npm', 'ci'], 'restore_cwd': 'front'},
    'dtos-mss': {'path': 'Dtos', 'branch': 'develop', 'restore': ['dotnet', 'restore']},
}
FORBIDDEN = {'next', 'master'}

# Le push est coupé à la source : l'adresse de push de chaque clone ne désigne aucun dépôt.
NO_PUSH = 'audit-interdit:/aucun-push'
# Ce qu'un clone d'audit peut porter hors des fichiers versionnés : des artefacts de restauration et de build.
ALLOWED_IGNORED = {'bin', 'obj', 'node_modules', '.angular', '.nx', 'dist', 'TestResults', 'out-tsc', 'coverage'}
CAGE_ENV = {'HOME', 'PATH', 'PWD', 'CODEX_HOME', 'DOTNET_CLI_HOME', 'DOTNET_NOLOGO', 'DOTNET_SKIP_FIRST_TIME_EXPERIENCE',
            'NUGET_PACKAGES', 'DOTNET_CLI_TELEMETRY_OPTOUT', 'SHLVL', '_', 'OLDPWD', 'LANG', 'TERM'}

META = re.compile(r'^<!-- audit-code (\{.*\}) -->\s*$', re.M)
FINDING = re.compile(r'^### (CODE-\d{3}) — (.+)$', re.M)
FIELD = re.compile(r'^- \*\*(?P<k>[^*]+)\*\* : (?P<v>.*)$', re.M)
SITE = re.compile(r'^`?(?P<path>[^`:\s]+):(?P<line>\d+)`?$')
FENCE = re.compile(r'^```(?P<lang>[\w+-]*)\n(?P<body>.*?)^```\s*$', re.M | re.S)
GAP = {'...', '…', '// ...', '// …', '# ...'}
GRAVITES = ('critique', 'majeur', 'mineur')
VERDICTS = ('confirmé', 'plausible', 'écarté')
CONTRE = ('maintenu', 'requalifié', 'réfuté')
ROUGE = re.compile(r'(?i)\b(failed|fail|échec|échoué|assert|expected|attendu|error)\b|✗|×')
WINDOW = 3  # tolérance, en lignes, entre la ligne citée et le début de l'extrait

# Motifs refusés dans un rapport : une donnée de santé ou un secret n'a rien à faire chez OpenAI ni sur develop.
SENSITIVE = [
    ('NIR ou INS', re.compile(r'(?<![\w.-])[12][ ]?\d{2}[ ]?\d{2}[ ]?(?:\d{2}|2[AB])[ ]?\d{3}[ ]?\d{3}(?:[ ]?\d{2})?(?![\w.-])')),
    ('adresse MSSanté', re.compile(r'(?i)[\w.+-]+@[\w.-]*mssante\.fr\b')),
    ('jeton JWT', re.compile(r'\beyJ[\w-]{10,}\.[\w-]{10,}\.')),
    ('jeton GitHub', re.compile(r'\b(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}')),
    ('clé d\'API', re.compile(r'\bsk-[A-Za-z0-9_-]{20,}')),
    ('clé privée', re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')),
    ('secret littéral', re.compile(r'(?i)\b(?:password|passwd|secret|api[_-]?key|token|pat)\b["\']?\s*[:=]\s*["\']'
                                   r'(?=[A-Za-z0-9+/_.-]*\d)[A-Za-z0-9+/_.-]{12,}["\']')),
]


class AuditError(Exception):
    """Erreur d'outil : le contrôle n'a pas pu se faire (code 2)."""


def run(cmd: list[str], cwd: Path | None = None, env: dict | None = None, check: bool = True,
        capture: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(cmd, cwd=cwd, env=env, capture_output=capture, text=True, encoding='utf-8',
                          errors='replace')
    if check and done.returncode != 0:
        raise AuditError(f'{" ".join(cmd[:4])} : {(done.stderr or done.stdout or "").strip()[:300]}')
    return done


def git(path: Path, *args: str, check: bool = True) -> str:
    return run(['git', '-C', str(path), *args], check=check).stdout.strip()


# ----------------------------------------------------------------------------------------------------- périmètre

def read_perimetre(name: str, base: Path = PERIMETRES) -> dict:
    """Le fichier du périmètre : son texte et ses dépôts (ligne `**Dépôts**: a, b`)."""
    if not re.fullmatch(r'[a-z0-9-]+', name or ''):
        raise AuditError(f'nom de périmètre invalide : {name!r}')
    path = base / f'{name}.md'
    if not path.is_file():
        raise AuditError(f'périmètre introuvable : {path}')
    text = path.read_text(encoding='utf-8')
    found = re.search(r'^\*\*Dépôts\*\*\s*:\s*(.+)$', text, re.M)
    if not found:
        raise AuditError(f'{path.name} : ligne **Dépôts**: absente')
    repos = [r.strip() for r in found.group(1).split(',') if r.strip()]
    unknown = [r for r in repos if r not in REPOS]
    if unknown or not repos:
        raise AuditError(f'{path.name} : dépôt(s) inconnu(s) : {", ".join(unknown) or "aucun"}')
    return {'name': name, 'text': text, 'repos': repos}


# ----------------------------------------------------------------------------------------------------- clones

def prepare(root: Path, workdir: Path, repos: list[str]) -> dict[str, dict]:
    """Un clone dédié par dépôt, en HEAD détachée sur sa branche d'intégration, nettoyé jusqu'aux fichiers ignorés, sans
    adresse de push. Les objets sont repris du clone du couloir (lecture seule), puis le clone devient autonome."""
    shas = {}
    for repo in repos:
        spec = REPOS[repo]
        if spec['branch'] in FORBIDDEN:
            raise AuditError(f'{repo} : branche interdite {spec["branch"]}')
        work, dest = root / spec['path'], workdir / spec['path']
        if not (dest / '.git').exists():
            url = git(work, 'remote', 'get-url', 'origin')
            dest.parent.mkdir(parents=True, exist_ok=True)
            run(['git', 'clone', '-q', '--no-checkout', '--reference-if-able', str(work), '--dissociate', url, str(dest)])
        branch = spec['branch']
        git(dest, 'remote', 'set-url', '--push', 'origin', NO_PUSH)
        git(dest, 'fetch', '-q', '--prune', 'origin', f'+refs/heads/{branch}:refs/remotes/origin/{branch}')
        git(dest, 'checkout', '-q', '--force', '--detach', f'origin/{branch}')
        git(dest, 'clean', '-q', '-ffdx')
        shas[repo] = {'branch': branch, 'sha': git(dest, 'rev-parse', 'HEAD'), 'path': spec['path']}
    return shas


def restore(workdir: Path, repos: list[str], env: dict | None = None) -> None:
    """Restaure les dépendances HORS de la cage (paquets privés : il faut un jeton, que la cage n'a pas)."""
    for repo in repos:
        spec = REPOS[repo]
        cwd = workdir / spec['path'] / spec.get('restore_cwd', '')
        run(spec['restore'], cwd=cwd, env={**os.environ, **(env or {})}, capture=False)


def ignored_offenders(status: str) -> list[str]:
    """Les entrées de `git status --porcelain --ignored` qui ne sont pas des artefacts permis : non suivis, et ignorés
    hors de bin/, obj/, node_modules/… Un `.env`, un jeu de test ou une base copiée y apparaîtrait."""
    bad = []
    for line in status.splitlines():
        if not line.strip():
            continue
        code, path = line[:2], line[3:].strip().strip('"')
        if code != '!!':
            bad.append(f'{code.strip()} {path}')
            continue
        parts = [p for p in path.rstrip('/').split('/') if p]
        if not any(p in ALLOWED_IGNORED for p in parts):
            bad.append(f'ignoré {path}')
    return bad


def verify_clones(workdir: Path, repos: list[str]) -> list[str]:
    """Contrôles hors cage : push coupé, aucun fichier non versionné hors artefacts, aucun jeu de données."""
    problems = []
    for repo in repos:
        dest = workdir / REPOS[repo]['path']
        if not (dest / '.git').exists():
            problems.append(f'{repo} : clone absent ({dest})')
            continue
        push = git(dest, 'remote', 'get-url', '--push', 'origin', check=False)
        if push != NO_PUSH:
            problems.append(f'{repo} : adresse de push active ({push})')
        dry = run(['git', '-C', str(dest), 'push', '--dry-run', 'origin', 'HEAD:refs/heads/audit-sonde'], check=False)
        if dry.returncode == 0:
            problems.append(f'{repo} : un push à blanc a réussi')
        for bad in ignored_offenders(git(dest, 'status', '--porcelain', '--ignored', '--untracked-files=all')):
            problems.append(f'{repo} : {bad}')
    for hit in workdir.rglob('JEUX_TESTS_FULL'):
        problems.append(f'jeu de données présent : {hit}')
    return problems


# ----------------------------------------------------------------------------------------------------- cage

def codex_dir(home: Path | None = None) -> Path:
    """Le paquet npm de Codex (installé dans ~/.local, task-553), monté en lecture seule dans la cage."""
    exe = Path(shutil.which('codex') or (home or Path.home()) / '.local/bin/codex').resolve()
    return exe.parent.parent


def cage_argv(workdir: Path, codex_home: Path, command: list[str], *, home: Path | None = None,
              codex_pkg: Path | None = None, nuget: Path | None = None) -> list[str]:
    """La cage bubblewrap. Le home réel est remplacé par un tmpfs : ni ~/.forge-vm.env, ni le workspace du couloir, ni
    ~/.ssh, ni ~/.gitconfig, ni les identifiants de gh. /run est vide (pas de socket Docker), sauf le résolveur DNS.
    L'environnement est vidé. Le réseau reste : Codex parle à OpenAI. N'y entrent, à leur chemin réel (les chemins
    absolus écrits par la restauration restent justes), que le dossier d'audit, une copie des identifiants de Codex et,
    en lecture seule, le cache des paquets NuGet."""
    home = Path(home or Path.home())
    px = lambda path: Path(path).as_posix()  # noqa: E731 — la cage est Linux, les tests tournent aussi sous Windows
    argv = ['bwrap', '--ro-bind', '/usr', '/usr', '--ro-bind', '/etc', '/etc',
            '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
            '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/sbin', '/sbin',
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--tmpfs', '/home', '--tmpfs', '/root',
            '--tmpfs', '/run', '--tmpfs', '/var', '--tmpfs', '/mnt', '--tmpfs', '/media', '--tmpfs', '/srv',
            '--tmpfs', '/opt', '--ro-bind-try', '/run/systemd/resolve', '/run/systemd/resolve',
            '--dir', px(home),
            '--bind', px(workdir), px(workdir),
            '--bind', px(codex_home), px(home / '.codex'),
            '--ro-bind', px(codex_pkg or codex_dir(home)), '/opt/codex']
    env = {'HOME': px(home), 'PATH': '/usr/local/bin:/usr/bin:/bin', 'CODEX_HOME': px(home / '.codex'),
           'DOTNET_CLI_HOME': '/tmp', 'DOTNET_NOLOGO': '1', 'DOTNET_SKIP_FIRST_TIME_EXPERIENCE': '1',
           'DOTNET_CLI_TELEMETRY_OPTOUT': '1', 'LANG': 'C.UTF-8'}
    if nuget is not None:
        argv += ['--ro-bind', px(nuget), px(nuget)]
        env['NUGET_PACKAGES'] = px(nuget)
    argv += ['--unshare-all', '--share-net', '--die-with-parent', '--new-session', '--clearenv']
    for key, value in env.items():
        argv += ['--setenv', key, value]
    return argv + ['--chdir', px(workdir), *command]


# Ce que la sonde vérifie DANS la cage : la preuve d'isolement, rejouée avant chaque campagne. $1 = home réel,
# $2 = dossier d'audit, $3 = variables permises.
PROBE = r'''
home=$1; ws=$2; allowed=$3; fail=0
for p in "$home/.forge-vm.env" "$home/HealthPlatform" "$home/.ssh" "$home/.gitconfig" "$home/.git-credentials" \
         "$home/.config/gh" "$home/.claude" "$home/.orca" "$home/e2e-nuit" /var/run/docker.sock /run/docker.sock; do
  if [ -e "$p" ]; then echo "VISIBLE $p"; fail=1; fi
done
for k in $(env | cut -d= -f1); do
  case " $allowed " in *" $k "*) ;; *) echo "ENV $k"; fail=1;; esac
done
for g in $(find "$ws" -maxdepth 4 -name .git -type d 2>/dev/null); do
  d=${g%/.git}
  if git -C "$d" push --dry-run origin HEAD:refs/heads/audit-sonde >/dev/null 2>&1; then echo "PUSH $d"; fail=1; fi
done
[ -e /opt/codex/bin/codex.js ] || { echo "CODEX absent"; fail=1; }
exit $fail
'''


def probe_command(home: Path, workdir: Path) -> list[str]:
    return ['sh', '-c', PROBE, 'sonde', Path(home).as_posix(), Path(workdir).as_posix(), ' '.join(sorted(CAGE_ENV))]


def verify(workdir: Path, codex_home: Path, repos: list[str], nuget: Path | None = None) -> list[str]:
    problems = verify_clones(workdir, repos)
    if shutil.which('bwrap') is None:
        return problems + ['bwrap absent : la cage ne peut pas être prouvée']
    home = Path.home()
    done = run(cage_argv(workdir, codex_home, probe_command(home, workdir), home=home, nuget=nuget), check=False)
    lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()]
    problems += [f'cage : {line}' for line in lines]
    if done.returncode != 0 and not lines:
        problems.append(f'cage : sonde en échec (code {done.returncode})')
    return problems


# ----------------------------------------------------------------------------------------------------- rapport

def parse_meta(text: str) -> dict | None:
    found = META.search(text)
    if not found:
        return None
    try:
        return json.loads(found.group(1))
    except json.JSONDecodeError:
        return None


def parse_findings(text: str) -> list[dict]:
    """Chaque bloc `### CODE-NNN — titre` jusqu'au suivant (ou au prochain titre de niveau 2)."""
    heads = list(FINDING.finditer(text))
    out = []
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        nxt = re.search(r'^## ', text[head.end():end], re.M)
        body = text[head.end(): head.end() + nxt.start()] if nxt else text[head.end():end]
        fields = {m.group('k').strip().lower(): m.group('v').strip() for m in FIELD.finditer(body)}
        out.append({'id': head.group(1), 'title': head.group(2).strip(), 'body': body, 'fields': fields,
                    'blocks': [(m.group('lang'), m.group('body')) for m in FENCE.finditer(body)]})
    return out


def section(body: str, label: str) -> str:
    """Le texte qui suit `**{label}** :` dans un finding, jusqu'au prochain libellé en gras en début de ligne."""
    found = re.search(rf'^\*\*{re.escape(label)}\*\*\s*:\s*(.*?)(?=^\*\*[^*\n]+\*\*\s*:|\Z)', body, re.M | re.S)
    return found.group(1).strip() if found else ''


def norm(line: str) -> str:
    return ' '.join(line.split())


def extract_matches(file_lines: list[str], line: int, extract: str) -> bool:
    """L'extrait se retrouve dans le fichier, à partir de la ligne citée (± WINDOW), lignes vides ignorées. Une ligne
    `...` ou `…` de l'extrait saute un nombre quelconque de lignes du fichier."""
    wanted = [norm(x) for x in extract.splitlines() if norm(x)]
    if not wanted or norm(wanted[0]) in GAP:
        return False
    for start in range(max(0, line - 1 - WINDOW), min(len(file_lines), line + WINDOW)):
        if norm(file_lines[start]) == wanted[0] and _match_from(file_lines, start, wanted):
            return True
    return False


def _match_from(lines: list[str], start: int, wanted: list[str]) -> bool:
    i, gap = start, False
    for want in wanted:
        if want in GAP:
            gap = True
            continue
        while i < len(lines) and not norm(lines[i]):
            i += 1
        if gap:
            while i < len(lines) and norm(lines[i]) != want:
                i += 1
            gap = False
        if i >= len(lines) or norm(lines[i]) != want:
            return False
        i += 1
    return True


def file_at(clone: Path, sha: str, path: str) -> list[str] | None:
    done = run(['git', '-C', str(clone), 'show', f'{sha}:{path}'], check=False)
    return done.stdout.splitlines() if done.returncode == 0 else None


def registry_ids(registry_text: str | None) -> dict[str, str]:
    """{CODE-NNN: source} des lignes du registre."""
    ids = {}
    for line in (registry_text or '').splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.lstrip().startswith('|') and cells and re.fullmatch(r'CODE-\d{3}', cells[0]):
            ids[cells[0]] = cells[-1] if len(cells) > 1 else ''
    return ids


def check(text: str, clones: dict[str, Path], *, final: bool = False, registry_text: str | None = None,
          report_name: str = '') -> list[str]:
    """Contrôle de non-confabulation. Rend la liste des refus ; vide = rapport publiable."""
    errors = []
    meta = parse_meta(text)
    if meta is None:
        return ['en-tête <!-- audit-code {…} --> absent ou illisible']
    shas = meta.get('shas') or {}
    for key in ('perimetre', 'date', 'shas'):
        if not meta.get(key):
            errors.append(f'en-tête : champ {key} absent')
    for name, pattern in SENSITIVE:
        for hit in pattern.finditer(text):
            errors.append(f'donnée sensible ({name}) : « {hit.group(0)[:24]}… » ligne {text[:hit.start()].count(chr(10)) + 1}')
    known = registry_ids(registry_text)
    seen = set()
    findings = parse_findings(text)
    for f in findings:
        fid, fields, where = f['id'], f['fields'], f['id']
        if fid in seen:
            errors.append(f'{where} : identifiant en double')
        seen.add(fid)
        if fid in known and report_name and report_name not in known[fid]:
            errors.append(f'{where} : identifiant déjà attribué dans le registre ({known[fid]})')
        repo = fields.get('dépôt', '')
        gravite, verdict = fields.get('gravité', '').lower(), fields.get('verdict', '').lower()
        if repo not in shas:
            errors.append(f'{where} : dépôt « {repo} » absent de l\'en-tête (shas)')
        if gravite not in GRAVITES:
            errors.append(f'{where} : gravité « {gravite} » hors de {"/".join(GRAVITES)}')
        if verdict not in VERDICTS:
            errors.append(f'{where} : verdict « {verdict} » hors de {"/".join(VERDICTS)}')
        if not section(f['body'], 'Cause'):
            errors.append(f'{where} : cause absente')
        if verdict in ('confirmé', 'plausible'):
            for label in ('Effet pour le médecin', 'Prévention'):
                if not section(f['body'], label):
                    errors.append(f'{where} : « {label} » absent')
        site = SITE.match(fields.get('site', ''))
        extract = next((b for lang, b in f['blocks'] if lang not in ('diff', 'text')), None)
        if not site:
            errors.append(f'{where} : site « {fields.get("site", "")} » hors du format `chemin:ligne`')
        elif extract is None:
            errors.append(f'{where} : extrait de code absent')
        elif repo in shas and repo in clones:
            lines = file_at(clones[repo], shas[repo], site.group('path'))
            if lines is None:
                errors.append(f'{where} : {site.group("path")} introuvable à {shas[repo][:8]}')
            elif not extract_matches(lines, int(site.group('line')), extract):
                errors.append(f'{where} : l\'extrait ne se trouve pas à {site.group("path")}:{site.group("line")} '
                              f'({shas[repo][:8]})')
        elif repo in shas:
            errors.append(f'{where} : aucun clone fourni pour {repo} (--clone {repo}=…)')
        if verdict == 'confirmé':
            proof = section(f['body'], 'Preuve')
            diff = next((b for lang, b in f['blocks'] if lang == 'diff'), '')
            red = next((b for lang, b in f['blocks'] if lang == 'text'), '')
            if not diff.strip():
                errors.append(f'{where} : confirmé sans diff du test (bloc ```diff)')
            if not re.search(r'Commande\s*:\s*`[^`]+`', proof):
                errors.append(f'{where} : confirmé sans « Commande : `…` »')
            if not red.strip() or not ROUGE.search(red):
                errors.append(f'{where} : confirmé sans sortie rouge (bloc ```text)')
        if final:
            contre = section(f['body'], 'Contre-vérification')
            head = contre.split('—')[0].split(' ')[0].strip().lower() if contre else ''
            if head not in CONTRE or '—' not in contre or not contre.split('—', 1)[1].strip():
                errors.append(f'{where} : contre-vérification absente ou hors de {"/".join(CONTRE)} — raison')
    if final and meta.get('statut') != 'final':
        errors.append('en-tête : statut « final » attendu')
    if not findings and not re.search(r'(?im)^aucun finding', text):
        errors.append('aucun finding et aucune ligne « Aucun finding » : rapport vide ou mal formé')
    return errors


# ----------------------------------------------------------------------------------------------------- bilan, registre

def contre_verdict(f: dict) -> str:
    contre = section(f['body'], 'Contre-vérification')
    return contre.split('—')[0].split(' ')[0].strip().lower() if contre else ''


def bilan(findings: list[dict], durée: str = '') -> str:
    count = lambda pred: sum(1 for f in findings if pred(f))  # noqa: E731
    rows = ['| | ' + ' | '.join(VERDICTS) + ' | total |', '|---|' + '---|' * (len(VERDICTS) + 1)]
    for g in GRAVITES:
        cells = [count(lambda f, g=g, v=v: f['fields'].get('gravité', '').lower() == g
                       and f['fields'].get('verdict', '').lower() == v) for v in VERDICTS]
        rows.append(f'| {g} | ' + ' | '.join(map(str, cells)) + f' | {sum(cells)} |')
    kept = count(lambda f: contre_verdict(f) == 'maintenu')
    changed = count(lambda f: contre_verdict(f) == 'requalifié')
    refuted = count(lambda f: contre_verdict(f) == 'réfuté')
    known = count(lambda f: f['fields'].get('déjà connu', 'non').lower() not in ('', 'non'))
    lines = ['## Bilan', '', *rows, '',
             f'- **Contre-vérification** : {kept} maintenu(s), {changed} requalifié(s), {refuted} réfuté(s) '
             f'sur {len(findings)}.',
             f'- **Déjà connus** : {known}.']
    if durée:
        lines.append(f'- **Durée** : {durée}.')
    return '\n'.join(lines) + '\n'


def with_bilan(text: str, block: str) -> str:
    start = re.search(r'^## Bilan\s*$', text, re.M)
    if start:
        nxt = re.search(r'^## ', text[start.end():], re.M)
        end = start.end() + nxt.start() if nxt else len(text)
        return text[:start.start()] + block + ('\n' if nxt else '') + text[end:]
    return text.rstrip('\n') + '\n\n' + block


def set_status(text: str, statut: str) -> str:
    meta = parse_meta(text) or {}
    meta['statut'] = statut
    return META.sub(lambda _: f'<!-- audit-code {json.dumps(meta, ensure_ascii=False)} -->', text, count=1)


def registry_rows(findings: list[dict], meta: dict, report_rel: str) -> list[str]:
    rows = []
    for f in findings:
        verdict = f['fields'].get('verdict', '').lower()
        contre = contre_verdict(f)
        statut = 'écarté' if verdict == 'écarté' or contre == 'réfuté' else 'ouvert'
        known = f['fields'].get('déjà connu', 'non')
        if known.lower() not in ('', 'non'):
            # Un déjà connu ne compte pas comme nouveau défaut, mais son identifiant reste réservé : jamais réattribué.
            statut = f'doublon de {known}'
        site = f['fields'].get('site', '').strip('`')
        rows.append(f'| {f["id"]} | {meta.get("date", "")} | {meta.get("perimetre", "")} | '
                    f'{f["fields"].get("dépôt", "")} | `{site}` | {f["title"]} | '
                    f'{f["fields"].get("gravité", "").lower()} | {verdict} / {contre or "—"} | {statut} | {report_rel} |')
    return rows


def add_to_registry(registry_text: str, rows: list[str]) -> str:
    present = registry_ids(registry_text)
    fresh = [r for r in rows if r.split('|')[1].strip() not in present]
    if not fresh:
        return registry_text
    marker = re.search(r'^<!-- campagnes:fin -->\s*$', registry_text, re.M)
    if not marker:
        raise AuditError('registre : marqueur <!-- campagnes:fin --> absent')
    insert = ''.join(r + '\n' for r in fresh)
    return registry_text[:marker.start()] + insert + registry_text[marker.start():]


def next_id(registry_text: str) -> str:
    nums = [int(i.split('-')[1]) for i in registry_ids(registry_text)]
    return f'CODE-{(max(nums) + 1 if nums else 1):03d}'


def render_brief(perimetre: dict, registry_text: str, campagne: str, shas: dict, template: Path = BRIEF) -> str:
    text = template.read_text(encoding='utf-8')
    values = {'{campagne}': campagne, '{perimetre}': perimetre['name'], '{premier-id}': next_id(registry_text),
              '{depots}': ', '.join(perimetre['repos']),
              '{shas}': '\n'.join(f'- `{r}` : `{v["sha"]}` (`{v["path"]}`, {v["branch"]})' for r, v in shas.items()),
              '{meta}': json.dumps({'perimetre': perimetre['name'], 'date': campagne.split('-', 1)[1][:10]
                                    if campagne.startswith('audit-') else datetime.date.today().isoformat(),
                                    'campagne': campagne, 'shas': {r: v['sha'] for r, v in shas.items()},
                                    'statut': 'à contre-vérifier'}, ensure_ascii=False),
              '{perimetre-texte}': perimetre['text'].strip()}
    for key, value in values.items():
        text = text.replace(key, value)
    return text


# ----------------------------------------------------------------------------------------------------- CLI

def parse_clones(values: list[str]) -> dict[str, Path]:
    clones = {}
    for value in values or []:
        repo, _, path = value.partition('=')
        if repo not in REPOS or not path:
            raise AuditError(f'--clone {value!r} : attendu dépôt=chemin')
        clones[repo] = Path(path)
    return clones


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='audit.py', description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--workdir', type=Path, required=True)
    p.add_argument('--perimetre', required=True)
    p.add_argument('--out', type=Path)
    p.add_argument('--restore', action='store_true')
    v = sub.add_parser('verify')
    v.add_argument('--workdir', type=Path, required=True)
    v.add_argument('--codex-home', type=Path, required=True)
    v.add_argument('--perimetre', required=True)
    v.add_argument('--nuget', type=Path)
    c = sub.add_parser('cage')
    c.add_argument('--workdir', type=Path, required=True)
    c.add_argument('--codex-home', type=Path, required=True)
    c.add_argument('--nuget', type=Path)
    c.add_argument('command', nargs=argparse.REMAINDER)
    b = sub.add_parser('brief')
    b.add_argument('--perimetre', required=True)
    b.add_argument('--registry', type=Path, required=True)
    b.add_argument('--campagne', required=True)
    b.add_argument('--shas', type=Path, required=True)
    k = sub.add_parser('check')
    k.add_argument('--report', type=Path, required=True)
    k.add_argument('--clone', action='append', default=[])
    k.add_argument('--final', action='store_true')
    k.add_argument('--registry', type=Path)
    f = sub.add_parser('finalize')
    f.add_argument('--report', type=Path, required=True)
    f.add_argument('--registry', type=Path, required=True)
    f.add_argument('--clone', action='append', default=[])
    f.add_argument('--report-rel', required=True)
    f.add_argument('--duree', default='')
    n = sub.add_parser('next-id')
    n.add_argument('--registry', type=Path, required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 64 if exc.code else 0
    try:
        if args.cmd == 'prepare':
            per = read_perimetre(args.perimetre)
            shas = prepare(args.root.expanduser(), args.workdir.expanduser(), per['repos'])
            if args.restore:
                restore(args.workdir.expanduser(), per['repos'])
            payload = json.dumps(shas, ensure_ascii=False, indent=2)
            if args.out:
                args.out.parent.mkdir(parents=True, exist_ok=True)
                args.out.write_text(payload + '\n', encoding='utf-8')
            print(payload)
            return 0
        if args.cmd == 'verify':
            per = read_perimetre(args.perimetre)
            problems = verify(args.workdir.expanduser(), args.codex_home.expanduser(), per['repos'], args.nuget)
            for line in problems:
                print(f'REFUS {line}')
            print('isolement prouvé' if not problems else f'{len(problems)} refus')
            return 1 if problems else 0
        if args.cmd == 'cage':
            command = args.command[1:] if args.command[:1] == ['--'] else args.command
            if not command:
                raise AuditError('cage : commande absente après --')
            argv_ = cage_argv(args.workdir.expanduser(), args.codex_home.expanduser(), command, nuget=args.nuget)
            return subprocess.run(argv_).returncode
        if args.cmd == 'brief':
            shas = json.loads(args.shas.read_text(encoding='utf-8'))
            reg = args.registry.read_text(encoding='utf-8') if args.registry.is_file() else ''
            sys.stdout.write(render_brief(read_perimetre(args.perimetre), reg, args.campagne, shas))
            return 0
        if args.cmd == 'next-id':
            print(next_id(args.registry.read_text(encoding='utf-8') if args.registry.is_file() else ''))
            return 0
        text = args.report.read_text(encoding='utf-8')
        clones = parse_clones(args.clone)
        if args.cmd == 'check':
            reg = args.registry.read_text(encoding='utf-8') if args.registry and args.registry.is_file() else None
            errors = check(text, clones, final=args.final, registry_text=reg, report_name=args.report.parent.name)
            for line in errors:
                print(f'REFUS {line}')
            print('rapport conforme' if not errors else f'{len(errors)} refus')
            return 1 if errors else 0
        if args.cmd == 'finalize':
            reg = args.registry.read_text(encoding='utf-8')
            final_text = set_status(text, 'final')
            findings = parse_findings(final_text)
            final_text = with_bilan(final_text, bilan(findings, args.duree))
            errors = check(final_text, clones, final=True, registry_text=reg, report_name=Path(args.report_rel).parent.name)
            if errors:
                for line in errors:
                    print(f'REFUS {line}')
                print(f'{len(errors)} refus : rien n\'est écrit')
                return 1
            args.report.write_text(final_text, encoding='utf-8')
            args.registry.write_text(add_to_registry(reg, registry_rows(findings, parse_meta(final_text), args.report_rel)),
                                     encoding='utf-8')
            print(f'rapport final : {len(findings)} finding(s) ; registre à jour')
            return 0
    except AuditError as exc:
        print(f'audit.py : {exc}', file=sys.stderr)
        return 2
    return 64


if __name__ == '__main__':
    sys.exit(main())
