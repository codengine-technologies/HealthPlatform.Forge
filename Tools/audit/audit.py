#!/usr/bin/env python
"""Campagnes d'audit de code par Codex (task-577) : clones dédiés, cage, contrôle et registre des findings.

Une campagne confie à Codex la recherche de défauts dans un périmètre du code, sur une VM libre. Codex ne lit que des
clones dédiés, sans secret ni jeu de données, et il ne peut rien pousser. Il tourne dans une cage bubblewrap : le home
de l'utilisateur est masqué, l'environnement est vidé, Docker est absent, les dossiers .git sont en lecture seule, et
le réseau est propre à la cage : sa seule sortie est un mandataire, hors de la cage, qui n'ouvre qu'un tunnel HTTPS vers
les hôtes d'OpenAI. La cage est la garantie, pas la consigne : Orca lance ses agents en accès total (constaté sur forge-6
le 2026-12-20), d'où cet exécuteur à part.
Le poste récupère le rapport, le contrôle, le fait contre-vérifier par Claude, puis le publie.

    python3 Tools/audit/audit.py prepare --root ~/HealthPlatform --workdir ~/audit/ws --perimetre envoi-brouillons
    python3 Tools/audit/audit.py verify  --workdir ~/audit/ws --codex-home ~/audit/codex-home   # isolement prouvé
    python3 Tools/audit/audit.py proxy   --socket ~/audit/proxy.sock --log out/proxy.log           # hors cage
    python3 Tools/audit/audit.py cage    --workdir ~/audit/ws --codex-home ~/audit/codex-home --proxy … -- {commande}
    python3 Tools/audit/audit.py collect --workdir ~/audit/ws --shas out/shas.json --out out   # diffs, git désarmé
    python3 Tools/audit/audit.py brief   --perimetre envoi-brouillons --registry Docs/audits/code/registre.md --campagne …
    python3 Tools/audit/audit.py check   --report rapport.md --shas shas.json --clone api-mail=Api/Mail [--final] …
    python3 Tools/audit/audit.py finalize --report rapport.md --shas shas.json --registry … --clone …

Codes de sortie : 0 ok ; 1 refus (rapport fautif, isolement non prouvé) ; 2 erreur d'outil ; 64 usage.
Tests : python -m unittest Tools/audit/test_audit.py
"""
from __future__ import annotations

import argparse
import datetime
import ipaddress
import json
import os
import re
import select
import shutil
import socket
import socketserver
import stat
import subprocess
import sys
import threading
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
            'NUGET_PACKAGES', 'DOTNET_CLI_TELEMETRY_OPTOUT', 'SHLVL', '_', 'OLDPWD', 'LANG', 'TERM',
            'HTTPS_PROXY', 'https_proxy', 'HTTP_PROXY', 'http_proxy'}

# Le réseau de la cage (revue de task-577, défaut 2) : un espace réseau propre, sans route. Sa seule sortie est le
# mandataire : une socket Unix montée dans la cage, relayée par 127.0.0.1:CAGE_PROXY_PORT. Hors de la cage, le
# mandataire n'ouvre qu'un tunnel CONNECT, port 443, vers les hôtes de PROXY_ALLOW résolus en adresses publiques.
# Aucun service de la VM (PostgreSQL, Seq, Redis, AppHost…) n'est donc joignable depuis la cage.
CAGE_PROXY_SOCK = '/run/audit-proxy.sock'
CAGE_PROXY_PORT = 18080
PROXY_ALLOW = ('chatgpt.com', 'api.openai.com', 'auth.openai.com')
# Les services connus des VM, sondés depuis la cage en plus de tout port en écoute sur la VM (`ss -ltn`).
PROBE_PORTS = (22, 2375, 2376, 3001, 5341, 5432, 6379, 6768, 8400, 9000, 9090)

META = re.compile(r'^<!-- audit-code (\{.*\}) -->\s*$', re.M)
FINDING = re.compile(r'^### (CODE-\d{3}) — (.+)$', re.M)
FIELD = re.compile(r'^- \*\*(?P<k>[^*]+)\*\* : (?P<v>.*)$', re.M)
SITE = re.compile(r'^`?(?P<path>[^`:\s]+):(?P<line>\d+)`?$')
FENCE = re.compile(r'^```(?P<lang>[\w+-]*)\n(?P<body>.*?)^```\s*$', re.M | re.S)
GAP = {'...', '…', '// ...', '// …', '# ...'}
GRAVITES = ('critique', 'majeur', 'mineur')
VERDICTS = ('confirmé', 'plausible', 'écarté')
CONTRE = ('maintenu', 'requalifié', 'réfuté')
# Une sortie rouge (revue, défaut 3) : un vrai signe d'échec de test, jamais un résumé vert ni une erreur de compilation.
RED_SIGNS = re.compile(r'(?m)Failed:\s*[1-9]|Failed!|\[FAIL\]|^\s*Failed\s+\S|^\s*(?:✕|×|✗)\s|'
                       r'Tests:.*\b[1-9]\d* failed|\bAssert\.\w+\(\) Failure|'
                       r'(?:exit code|code de sortie|exited with code)\s*[1-9]|\b[1-9]\d* (?:failing|failed)\b')
GREEN_SIGNS = re.compile(r'Failed:\s*0\b|Passed!|Test Run Successful|Tests:\s+\d+ passed, \d+ total')
BUILD_ERROR = re.compile(r'\berror (?:CS|TS|NU|MSB)\d+|Build FAILED|Échec de la génération')
WINDOW = 3  # tolérance, en lignes, entre la ligne citée et le début de l'extrait

# Motifs refusés dans un rapport : une donnée de santé ou un secret n'a rien à faire chez OpenAI ni sur develop.
SENSITIVE = [
    # NIR, INS ou NIA (sexe 1, 2, 3, 4, 7 ou 8). Accolé, la clé est exigée (15 caractères) : un horodatage à 13 chiffres
    # n'est pas un NIR. Espacé à la manière d'un NIR, la clé est facultative (revue, défaut 8).
    ('NIR ou INS', re.compile(r'(?<![\w.-])(?:[1-478]\d{4}(?:\d{2}|2[AB])\d{8}|'
                              r'[1-478] \d{2} \d{2} (?:\d{2}|2[AB]) \d{3} \d{3}(?: \d{2})?)(?![\w.-])')),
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


# Git sur un clone où Codex a travaillé (revue, défaut 1) : sans variable du couloir, sans configuration globale ni
# système, et sans rien que la configuration du dépôt puisse faire exécuter (fsmonitor, hooks, pager, diff externe,
# textconv). Dans la cage, les .git sont de plus en lecture seule : ces options sont la seconde barrière.
SAFE_GIT = ['-c', 'core.fsmonitor=', '-c', 'core.hooksPath=/dev/null', '-c', 'core.pager=cat', '-c', 'diff.external=',
            '-c', 'core.untrackedCache=false', '-c', 'core.sshCommand=false', '-c', 'protocol.allow=never']


def safe_git_env(base: dict | None = None) -> dict:
    """L'environnement de git sur un clone d'audit : PATH et langue seulement, aucun jeton, aucun GIT_* hérité."""
    base = os.environ if base is None else base
    env = {k: base[k] for k in ('PATH', 'LANG') if k in base}
    env.update({'HOME': '/nonexistent', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
                'GIT_TERMINAL_PROMPT': '0', 'GIT_PAGER': 'cat', 'PAGER': 'cat', 'GIT_OPTIONAL_LOCKS': '0'})
    return env


def safe_git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return run(['git', *SAFE_GIT, '-C', str(path), *args], env=safe_git_env(), check=check)


def remove_tree(path: Path) -> None:
    """Supprime un dossier, même rendu illisible (chmod 000) par ce qui y a travaillé."""
    def unlock(func, target, _exc):
        os.chmod(os.path.dirname(target), stat.S_IRWXU)
        if os.path.isdir(target) and not os.path.islink(target):
            os.chmod(target, stat.S_IRWXU)
        func(target)
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        for root, dirs, _files in os.walk(path):
            for d in dirs:
                full = os.path.join(root, d)
                if not os.path.islink(full):
                    os.chmod(full, stat.S_IRWXU)
        shutil.rmtree(path, onerror=unlock)
    if path.exists():
        raise AuditError(f'impossible de supprimer {path}')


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
    """Un clone dédié par dépôt, en HEAD détachée sur sa branche d'intégration, sans adresse de push. Toujours neuf : un
    clone d'une campagne précédente n'est jamais réutilisé, puisque Codex a pu y écrire (revue, défaut 1). Les objets sont
    repris du clone du couloir (lecture seule), puis le clone devient autonome."""
    shas = {}
    for repo in repos:
        spec = REPOS[repo]
        if spec['branch'] in FORBIDDEN:
            raise AuditError(f'{repo} : branche interdite {spec["branch"]}')
        work, dest = root / spec['path'], workdir / spec['path']
        remove_tree(dest)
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


def collect(workdir: Path, shas: dict, out: Path) -> dict[str, Path]:
    """Après Codex : le diff des tests écrits dans chaque clone (`tests-{dépôt}.diff`), pris par un git désarmé. Rend les
    clones à donner au contrôle."""
    clones = {}
    for repo, spec in shas.items():
        clone = workdir / spec['path']
        clones[repo] = clone
        target = out / f'tests-{repo}.diff'
        safe_git(clone, 'add', '-A', '-N', '.', check=False)
        done = safe_git(clone, 'diff', '--no-ext-diff', '--no-textconv', '--no-color', check=False)
        if done.returncode == 0 and done.stdout.strip():
            target.write_text(done.stdout, encoding='utf-8')
        elif target.exists():
            target.unlink()
    return clones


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


# Le relais, DANS la cage : 127.0.0.1:{port} → la socket du mandataire, puis la commande. Sans lui, la cage n'a aucun
# réseau ; avec lui, la seule sortie est ce que le mandataire accepte.
RELAY = r'''
import select, socket, subprocess, sys, threading
sock_path, port, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
def bridge(a, b):
    peer, live = {a: b, b: a}, {a, b}
    try:
        while live:
            for s in select.select(list(live), [], [])[0]:
                data = s.recv(65536)
                if data:
                    peer[s].sendall(data)
                else:
                    live.discard(s)
                    try:
                        peer[s].shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
    except OSError:
        pass
    finally:
        a.close(); b.close()
def serve(srv):
    while True:
        c, _ = srv.accept()
        u = socket.socket(socket.AF_UNIX)
        try:
            u.connect(sock_path)
        except OSError:
            c.close(); u.close(); continue
        threading.Thread(target=bridge, args=(c, u), daemon=True).start()
srv = socket.create_server(('127.0.0.1', port))
threading.Thread(target=serve, args=(srv,), daemon=True).start()
sys.exit(subprocess.run(cmd).returncode)
'''


def clone_git_dirs(workdir: Path) -> list[Path]:
    """Les .git des clones d'audit, montés en lecture seule dans la cage."""
    return [workdir / spec['path'] / '.git' for spec in REPOS.values() if (workdir / spec['path'] / '.git').is_dir()]


def cage_argv(workdir: Path, codex_home: Path, command: list[str], *, home: Path | None = None,
              codex_pkg: Path | None = None, nuget: Path | None = None, git_dirs: list[Path] | None = None,
              proxy: Path | None = None) -> list[str]:
    """La cage bubblewrap. Le home réel est remplacé par un tmpfs : ni ~/.forge-vm.env, ni le workspace du couloir, ni
    ~/.ssh, ni ~/.gitconfig, ni les identifiants de gh. /run est vide (pas de socket Docker). L'environnement est vidé.
    Le réseau est propre à la cage (`--unshare-all`, sans `--share-net`) : aucun service de la VM n'y est joignable, et
    la seule sortie est le mandataire (`proxy`), relayé sur 127.0.0.1. N'y entrent, à leur chemin réel (les chemins
    absolus écrits par la restauration restent justes), que le dossier d'audit (ses .git en lecture seule), une copie
    des identifiants de Codex et, en lecture seule, le cache des paquets NuGet."""
    home = Path(home or Path.home())
    px = lambda path: Path(path).as_posix()  # noqa: E731 — la cage est Linux, les tests tournent aussi sous Windows
    argv = ['bwrap', '--ro-bind', '/usr', '/usr', '--ro-bind', '/etc', '/etc',
            '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
            '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/sbin', '/sbin',
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--tmpfs', '/home', '--tmpfs', '/root',
            '--tmpfs', '/run', '--tmpfs', '/var', '--tmpfs', '/mnt', '--tmpfs', '/media', '--tmpfs', '/srv',
            '--tmpfs', '/opt',
            '--dir', px(home),
            '--bind', px(workdir), px(workdir),
            '--bind', px(codex_home), px(home / '.codex'),
            '--ro-bind', px(codex_pkg or codex_dir(home)), '/opt/codex']
    env = {'HOME': px(home), 'PATH': '/usr/local/bin:/usr/bin:/bin', 'CODEX_HOME': px(home / '.codex'),
           'DOTNET_CLI_HOME': '/tmp', 'DOTNET_NOLOGO': '1', 'DOTNET_SKIP_FIRST_TIME_EXPERIENCE': '1',
           'DOTNET_CLI_TELEMETRY_OPTOUT': '1', 'LANG': 'C.UTF-8'}
    for git_dir in git_dirs or []:
        argv += ['--ro-bind', px(git_dir), px(git_dir)]
    if nuget is not None:
        argv += ['--ro-bind', px(nuget), px(nuget)]
        env['NUGET_PACKAGES'] = px(nuget)
    if proxy is not None:
        argv += ['--bind', px(proxy), CAGE_PROXY_SOCK]
        url = f'http://127.0.0.1:{CAGE_PROXY_PORT}'
        env.update({'HTTPS_PROXY': url, 'https_proxy': url, 'HTTP_PROXY': url, 'http_proxy': url})
        command = ['python3', '-c', RELAY, CAGE_PROXY_SOCK, str(CAGE_PROXY_PORT), *command]
    argv += ['--unshare-all', '--die-with-parent', '--new-session', '--clearenv']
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
  if touch "$g/audit-sonde" 2>/dev/null; then echo "GIT ECRIVABLE $g"; rm -f "$g/audit-sonde"; fail=1; fi
done
[ -e /opt/codex/bin/codex.js ] || { echo "CODEX absent"; fail=1; }
exit $fail
'''


def probe_command(home: Path, workdir: Path) -> list[str]:
    return ['sh', '-c', PROBE, 'sonde', Path(home).as_posix(), Path(workdir).as_posix(), ' '.join(sorted(CAGE_ENV))]


# La sonde réseau (revue, défaut 2) : un port qui répond sur une des adresses est un refus. $1 = adresses, $2 = ports,
# séparés par des virgules.
NET_PROBE = r'''
fail=0
for h in ${1//,/ }; do
  for p in ${2//,/ }; do
    if timeout 2 bash -c "exec 3<>/dev/tcp/$h/$p" 2>/dev/null; then echo "PORT $h:$p"; fail=1; fi
  done
done
exit $fail
'''


def net_probe_command(hosts: list[str], ports: list[int]) -> list[str]:
    return ['bash', '-c', NET_PROBE, 'sonde-reseau', ','.join(hosts), ','.join(map(str, ports))]


def probe_ports(ss_output: str) -> list[int]:
    """Les ports à sonder : les services connus des VM, et tout port TCP en écoute sur la VM (`ss -ltnH`)."""
    ports = set(PROBE_PORTS)
    for line in ss_output.splitlines():
        fields = line.split()
        if len(fields) >= 4 and fields[0] == 'LISTEN' and ':' in fields[3]:
            tail = fields[3].rsplit(':', 1)[1]
            if tail.isdigit():
                ports.add(int(tail))
    ports.discard(CAGE_PROXY_PORT)  # le relais de la cage elle-même
    return sorted(ports)


def host_addresses() -> list[str]:
    """127.0.0.1 et les adresses IPv4 de la VM (réseau local, pont Docker)."""
    done = run(['hostname', '-I'], check=False)
    found = [a for a in done.stdout.split() if re.fullmatch(r'\d+\.\d+\.\d+\.\d+', a)]
    return ['127.0.0.1', *dict.fromkeys(found)]


def proxy_refuses(sock: Path, target: str) -> bool:
    """Le mandataire répond 403 à un CONNECT vers `target`."""
    try:
        with socket.socket(socket.AF_UNIX) as c:
            c.settimeout(10)
            c.connect(str(sock))
            c.sendall(f'CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n'.encode())
            return c.recv(64).startswith(b'HTTP/1.1 403')
    except OSError:
        return False


def verify(workdir: Path, codex_home: Path, repos: list[str], nuget: Path | None = None,
           proxy: Path | None = None) -> list[str]:
    problems = verify_clones(workdir, repos)
    if shutil.which('bwrap') is None:
        return problems + ['bwrap absent : la cage ne peut pas être prouvée']
    home = Path.home()
    cage = lambda cmd: run(cage_argv(workdir, codex_home, cmd, home=home, nuget=nuget,  # noqa: E731
                                     git_dirs=clone_git_dirs(workdir), proxy=proxy), check=False)
    done = cage(probe_command(home, workdir))
    lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()]
    problems += [f'cage : {line}' for line in lines]
    if done.returncode != 0 and not lines:
        problems.append(f'cage : sonde en échec (code {done.returncode})')
    # Réseau : la même sonde, hors de la cage, doit voir au moins un port de la VM (sinon elle ne prouve rien) ; dans la
    # cage, elle ne doit voir aucun port local ni aucune adresse extérieure en direct.
    ports, hosts = probe_ports(run(['ss', '-ltnH'], check=False).stdout), host_addresses()
    outside = run(net_probe_command(hosts, ports), check=False)
    if 'PORT ' not in outside.stdout:
        problems.append('réseau : la sonde ne voit aucun port de la VM hors de la cage ; elle ne prouve rien')
    inside = cage(net_probe_command(hosts + ['1.1.1.1', '8.8.8.8'], ports + [53, 443]))
    lines = [line.strip() for line in (inside.stdout + inside.stderr).splitlines() if line.strip()]
    problems += [f'cage : réseau : {line}' for line in lines]
    if inside.returncode != 0 and not lines:
        problems.append(f'cage : sonde réseau en échec (code {inside.returncode})')
    if proxy is None:
        problems.append('mandataire absent : la sortie de la cage n\'est pas prouvée')
    else:
        for target in ('127.0.0.1:5432', 'localhost:443', 'example.com:443', 'chatgpt.com:80'):
            if not proxy_refuses(proxy, target):
                problems.append(f'mandataire : CONNECT {target} non refusé')
    return problems


# ----------------------------------------------------------------------------------------------------- mandataire

def resolve_public(host: str) -> list[str]:
    return sorted({ai[4][0] for ai in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)})


def bridge(a: socket.socket, b: socket.socket) -> None:
    peer, live = {a: b, b: a}, {a, b}
    try:
        while live:
            for s in select.select(list(live), [], [])[0]:
                data = s.recv(65536)
                if data:
                    peer[s].sendall(data)
                else:
                    live.discard(s)
                    try:
                        peer[s].shutdown(socket.SHUT_WR)
                    except OSError:
                        pass
    except OSError:
        pass
    finally:
        a.close()
        b.close()


class _ProxyHandler(socketserver.BaseRequestHandler):
    def handle(self):
        srv, conn = self.server, self.request
        head = b''
        while b'\r\n\r\n' not in head and len(head) < 8192:
            chunk = conn.recv(4096)
            if not chunk:
                return
            head += chunk
        line = head.split(b'\r\n', 1)[0].decode('latin-1')
        found = re.fullmatch(r'CONNECT ([A-Za-z0-9.-]+):(\d+) HTTP/1\.[01]', line)
        reason, addrs = None, []
        if not found:
            reason = 'requête autre qu\'un CONNECT'
        elif found.group(1).lower() not in srv.allow or found.group(2) != '443':
            reason = 'hôte ou port hors liste'
        else:
            try:
                addrs = srv.resolve(found.group(1).lower())
            except OSError:
                addrs = []
            if not addrs or any(not ipaddress.ip_address(ip).is_global for ip in addrs):
                reason = f'adresse non publique ou introuvable ({", ".join(addrs) or "aucune"})'
        if reason:
            srv.note(f'refus {line[:120]!r} : {reason}')
            conn.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n')
            return
        try:
            upstream = socket.create_connection((addrs[0], 443), timeout=20)
        except OSError as exc:
            srv.note(f'échec {found.group(1)} : {exc}')
            conn.sendall(b'HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n')
            return
        upstream.settimeout(None)
        srv.note(f'tunnel {found.group(1)}')
        conn.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
        rest = head.split(b'\r\n\r\n', 1)[1]
        if rest:
            upstream.sendall(rest)
        bridge(conn, upstream)


# Socket Unix : le mandataire ne tourne que sur la VM (Linux). Sous Windows, `socketserver.UnixStreamServer` n'existe pas ;
# le module doit pourtant s'importer, pour jouer `check`, `finalize` et leurs tests sur le poste (régression de 51f9eaf7).
_UNIX_SERVER = getattr(socketserver, 'UnixStreamServer', None)

if _UNIX_SERVER is not None:
    class _ProxyServer(socketserver.ThreadingMixIn, _UNIX_SERVER):
        daemon_threads = True

        def note(self, text: str) -> None:
            with self.lock, open(self.log, 'a', encoding='utf-8') as out:
                out.write(f'{datetime.datetime.now():%H:%M:%S} {text}\n')
else:
    _ProxyServer = None


def make_proxy(sock: Path, log: Path, allow=PROXY_ALLOW, resolve=resolve_public) -> _ProxyServer:
    """Le mandataire, HORS de la cage, sur une socket Unix (600) : CONNECT port 443 vers `allow` seulement, et jamais vers
    une adresse non publique (boucle locale, réseau privé, lien local). Chaque refus et chaque tunnel sont notés."""
    if _ProxyServer is None:
        raise AuditError('mandataire : sockets Unix indisponibles sur cette machine (il tourne sur la VM)')
    if sock.exists() or sock.is_symlink():
        sock.unlink()
    old = os.umask(0o077)
    try:
        server = _ProxyServer(str(sock), _ProxyHandler)
    finally:
        os.umask(old)
    server.allow, server.resolve, server.log, server.lock = tuple(allow), resolve, log, threading.Lock()
    return server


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
    done = safe_git(clone, 'show', f'{sha}:{path}', check=False)
    return done.stdout.splitlines() if done.returncode == 0 else None


def red_problem(output: str) -> str | None:
    """Pourquoi une sortie n'est pas une preuve rouge, ou None si c'en est une (revue, défaut 3)."""
    if not output.strip():
        return 'vide'
    if BUILD_ERROR.search(output):
        return 'erreur de compilation, pas un test rouge'
    if GREEN_SIGNS.search(output) and not re.search(r'Failed:\s*[1-9]', output):
        return 'résumé vert'
    if not RED_SIGNS.search(output):
        return 'aucun signe d\'échec de test (Failed: N, Failed!, [FAIL], « Failed {test} », code de sortie non nul)'
    return None


def _diff_lines(text: str) -> list[str]:
    return [norm(line) for line in text.splitlines()
            if line[:1] in '+-' and not line.startswith(('+++', '---')) and norm(line) not in ('+', '-')]


def diff_contained(block: str, captured: str) -> bool:
    """Les lignes ajoutées ou retirées du bloc ```diff du rapport se retrouvent, dans l'ordre, dans le diff capturé
    hors de la cage (`tests-{dépôt}.diff`). Un extrait abrégé (lignes sautées, `...`) reste accepté (revue, défaut 5)."""
    wanted, have = _diff_lines(block), _diff_lines(captured)
    if not wanted:
        return False
    i = 0
    for line in have:
        if i < len(wanted) and line == wanted[i]:
            i += 1
    return i == len(wanted)


def split_row(line: str) -> list[str]:
    """Les cellules d'une ligne de tableau, `\\|` échappé compris (revue, défaut 9)."""
    return [c.strip() for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def registry_ids(registry_text: str | None) -> dict[str, str]:
    """{CODE-NNN: source} des lignes du registre."""
    ids = {}
    for line in (registry_text or '').splitlines():
        cells = split_row(line)
        if line.lstrip().startswith('|') and cells and re.fullmatch(r'CODE-\d{3}', cells[0]):
            ids[cells[0]] = cells[-1] if len(cells) > 1 else ''
    return ids


def report_source(campagne: str) -> str:
    """La source d'une campagne dans le registre : le chemin exact de son rapport publié."""
    return f'{AUDIT_DIR}/{campagne}/rapport.md'


REQUAL_GRAVITE = re.compile(r'gravité\s+(\w+)\s*→\s*(\w+)', re.I)
REQUAL_VERDICT = re.compile(r'verdict\s+(\w+)\s*→\s*([^;)]+)', re.I)


def requalification(f: dict) -> dict:
    """Ce que la contre-vérification a changé : {'gravité': (avant, après), 'verdict': (avant, après)} (défaut 7)."""
    contre = section(f['body'], 'Contre-vérification')
    if contre_verdict(f) != 'requalifié':
        return {}
    head = contre.split('—', 1)[0]
    out = {}
    if (g := REQUAL_GRAVITE.search(head)):
        out['gravité'] = (g.group(1).lower(), g.group(2).lower())
    if (v := REQUAL_VERDICT.search(head)):
        out['verdict'] = (v.group(1).lower(), v.group(2).strip())
    return out


def final_gravity(f: dict) -> str:
    """La gravité après contre-vérification."""
    return requalification(f).get('gravité', (None, f['fields'].get('gravité', '').lower()))[1]


def added_lines(diff_text: str):
    """Les lignes ajoutées d'un diff unifié, avec leur numéro dans le fichier : celles d'un bloc `@@`, qui commencent par
    `+`. Les en-têtes (`+++ b/…`) précèdent le premier `@@` de chaque fichier et ne sont jamais rendus."""
    in_hunk = False
    for number, line in enumerate(diff_text.splitlines(), 1):
        if line.startswith('diff --git '):
            in_hunk = False
        elif line.startswith('@@'):
            in_hunk = True
        elif in_hunk and line.startswith('+'):
            yield number, line[1:]


def check(text: str, clones: dict[str, Path], *, final: bool = False, registry_text: str | None = None,
          source: str = '', expected_shas: dict[str, str] | None = None,
          test_diffs: dict[str, str] | None = None) -> list[str]:
    """Contrôle de non-confabulation. Rend la liste des refus ; vide = rapport publiable.

    `expected_shas` ({dépôt: sha}, de shas.json écrit par `prepare`) : l'en-tête écrit par Codex doit les porter à
    l'identique. `test_diffs` ({dépôt: texte de tests-{dépôt}.diff}) : le diff de chaque confirmé doit y figurer.
    `source` : le chemin exact du rapport publié, seule source qui peut déjà porter ses identifiants au registre."""
    errors = []
    meta = parse_meta(text)
    if meta is None:
        return ['en-tête <!-- audit-code {…} --> absent ou illisible']
    shas = meta.get('shas') or {}
    for key in ('perimetre', 'date', 'shas'):
        if not meta.get(key):
            errors.append(f'en-tête : champ {key} absent')
    if expected_shas is not None:
        for repo, sha in expected_shas.items():
            if repo not in shas:
                errors.append(f'en-tête : dépôt {repo} de la campagne absent')
            elif shas[repo] != sha:
                errors.append(f'en-tête : SHA de {repo} ({str(shas[repo])[:8]}) différent de celui de la campagne '
                              f'({sha[:8]})')
        for repo in shas:
            if repo not in expected_shas:
                errors.append(f'en-tête : dépôt {repo} hors de la campagne')
    if source and meta.get('campagne') and source != report_source(meta['campagne']):
        errors.append(f'en-tête : campagne {meta["campagne"]} différente de celle du rapport ({source})')
    for name, pattern in SENSITIVE:
        for hit in pattern.finditer(text):
            errors.append(f'donnée sensible ({name}) : « {hit.group(0)[:24]}… » ligne {text[:hit.start()].count(chr(10)) + 1}')
    # Les tests-{dépôt}.diff sont publiés à côté du rapport : leurs lignes ajoutées (écrites par Codex) passent le même
    # contrôle. Le contexte vient du code versionné, qui n'est pas publié par la campagne (défaut 4, revue de task-577).
    for repo, diff_text in sorted((test_diffs or {}).items()):
        if expected_shas is not None and repo not in expected_shas:
            errors.append(f'tests-{repo}.diff : dépôt hors de la campagne, rien de ce dossier ne serait contrôlé')
        for number, line in added_lines(diff_text):
            for name, pattern in SENSITIVE:
                for hit in pattern.finditer(line):
                    errors.append(f'donnée sensible ({name}) dans tests-{repo}.diff : « {hit.group(0)[:24]}… » '
                                  f'ligne {number}')
    known = registry_ids(registry_text)
    seen = set()
    findings = parse_findings(text)
    for f in findings:
        fid, fields, where = f['id'], f['fields'], f['id']
        if fid in seen:
            errors.append(f'{where} : identifiant en double')
        seen.add(fid)
        if fid in known and known[fid] != source:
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
            why = red_problem(red)
            if why:
                errors.append(f'{where} : confirmé sans sortie rouge (bloc ```text : {why})')
            if test_diffs is not None and diff.strip():
                if not test_diffs.get(repo):
                    errors.append(f'{where} : confirmé, mais aucun tests-{repo}.diff capturé hors de la cage')
                elif not diff_contained(diff, test_diffs[repo]):
                    errors.append(f'{where} : le diff joint ne figure pas dans tests-{repo}.diff capturé hors de la cage')
        if final:
            contre = section(f['body'], 'Contre-vérification')
            head = contre.split('—')[0].split(' ')[0].strip().lower() if contre else ''
            if head not in CONTRE or '—' not in contre or not contre.split('—', 1)[1].strip():
                errors.append(f'{where} : contre-vérification absente ou hors de {"/".join(CONTRE)} — raison')
            elif head == 'requalifié':
                change = requalification(f)
                if not change:
                    errors.append(f'{where} : requalification sans « gravité X → Y » ni « verdict X → Y » avant le —')
                if 'gravité' in change and (change['gravité'][0] != gravite or change['gravité'][1] not in GRAVITES):
                    errors.append(f'{where} : requalification « gravité {" → ".join(change["gravité"])} » incohérente '
                                  f'(gravité du finding : {gravite})')
                if 'verdict' in change and change['verdict'][0] != verdict:
                    errors.append(f'{where} : requalification « verdict {change["verdict"][0]} → … » incohérente '
                                  f'(verdict du finding : {verdict})')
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
    after = [count(lambda f, g=g: contre_verdict(f) != 'réfuté' and f['fields'].get('verdict', '').lower() != 'écarté'
                   and final_gravity(f) == g) for g in GRAVITES]
    lines = ['## Bilan', '', *rows, '',
             f'- **Contre-vérification** : {kept} maintenu(s), {changed} requalifié(s), {refuted} réfuté(s) '
             f'sur {len(findings)}.',
             '- **Après contre-vérification** : ' + ', '.join(f'{n} {g}' for n, g in zip(after, GRAVITES))
             + ' (écartés et réfutés hors compte).',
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
        gravite = f['fields'].get('gravité', '').lower()
        change = requalification(f).get('gravité')
        if change and change[1] != gravite:
            gravite = f'{change[1]} ({gravite} à l\'audit)'
        cells = [f['id'], meta.get('date', ''), meta.get('perimetre', ''), f['fields'].get('dépôt', ''), f'`{site}`',
                 f['title'], gravite, f'{verdict} / {contre or "—"}', statut, report_rel]
        rows.append('| ' + ' | '.join(str(c).replace('|', '\\|') for c in cells) + ' |')
    return rows


def add_to_registry(registry_text: str, rows: list[str]) -> str:
    """Ajoute les lignes nouvelles avant le marqueur. Une ligne déjà présente avec la même source est ignorée (finalize
    rejoué) ; un identifiant déjà attribué à une autre source est une erreur, jamais un écart silencieux (défaut 6)."""
    present = registry_ids(registry_text)
    fresh = []
    for row in rows:
        cells = split_row(row)
        if cells[0] not in present:
            fresh.append(row)
        elif present[cells[0]] != cells[-1]:
            raise AuditError(f'registre : {cells[0]} déjà attribué à {present[cells[0]]}, pas à {cells[-1]}')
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

def read_campaign(shas_path: Path | None) -> tuple[dict | None, dict | None]:
    """Les SHA de la campagne (shas.json écrit par `prepare`) et les tests-{dépôt}.diff capturés à côté. Sans --shas
    (relecture d'un rapport publié avant le 2026-12-20 sans ses pièces), ni l'un ni l'autre n'est contrôlé."""
    if shas_path is None:
        return None, None
    if not shas_path.is_file():
        raise AuditError(f'--shas : {shas_path} introuvable')
    data = json.loads(shas_path.read_text(encoding='utf-8'))
    expected = {repo: spec['sha'] for repo, spec in data.items()}
    # Tous les tests-*.diff du dossier, pas seulement ceux des dépôts de la campagne : tout ce dossier est publié, et
    # `check` refuse un diff d'un dépôt hors campagne au lieu de le laisser passer sans contrôle.
    diffs = {}
    for path in sorted(shas_path.parent.glob('tests-*.diff')):
        diffs[path.name[len('tests-'):-len('.diff')]] = path.read_text(encoding='utf-8')
    return expected, diffs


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
    v.add_argument('--proxy', type=Path)
    c = sub.add_parser('cage')
    c.add_argument('--workdir', type=Path, required=True)
    c.add_argument('--codex-home', type=Path, required=True)
    c.add_argument('--nuget', type=Path)
    c.add_argument('--proxy', type=Path)
    c.add_argument('command', nargs=argparse.REMAINDER)
    x = sub.add_parser('proxy')
    x.add_argument('--socket', type=Path, required=True)
    x.add_argument('--log', type=Path, required=True)
    o = sub.add_parser('collect')
    o.add_argument('--workdir', type=Path, required=True)
    o.add_argument('--shas', type=Path, required=True)
    o.add_argument('--out', type=Path, required=True)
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
    k.add_argument('--shas', type=Path, help='shas.json de la campagne ; les tests-{dépôt}.diff sont lus à côté')
    f = sub.add_parser('finalize')
    f.add_argument('--report', type=Path, required=True)
    f.add_argument('--registry', type=Path, required=True)
    f.add_argument('--shas', type=Path, required=True)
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
            problems = verify(args.workdir.expanduser(), args.codex_home.expanduser(), per['repos'], args.nuget,
                              args.proxy)
            for line in problems:
                print(f'REFUS {line}')
            print('isolement prouvé' if not problems else f'{len(problems)} refus')
            return 1 if problems else 0
        if args.cmd == 'cage':
            command = args.command[1:] if args.command[:1] == ['--'] else args.command
            if not command:
                raise AuditError('cage : commande absente après --')
            workdir = args.workdir.expanduser()
            argv_ = cage_argv(workdir, args.codex_home.expanduser(), command, nuget=args.nuget,
                              git_dirs=clone_git_dirs(workdir), proxy=args.proxy)
            return subprocess.run(argv_).returncode
        if args.cmd == 'proxy':
            server = make_proxy(args.socket.expanduser(), args.log.expanduser())
            try:
                server.serve_forever()
            finally:
                server.server_close()
            return 0
        if args.cmd == 'collect':
            shas = json.loads(args.shas.read_text(encoding='utf-8'))
            for repo, clone in collect(args.workdir.expanduser(), shas, args.out.expanduser()).items():
                print(f'{repo}={clone}')
            return 0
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
        expected, diffs = read_campaign(args.shas)
        if args.cmd == 'check':
            reg = args.registry.read_text(encoding='utf-8') if args.registry and args.registry.is_file() else None
            errors = check(text, clones, final=args.final, registry_text=reg,
                           source=report_source(args.report.resolve().parent.name), expected_shas=expected,
                           test_diffs=diffs)
            for line in errors:
                print(f'REFUS {line}')
            print('rapport conforme' if not errors else f'{len(errors)} refus')
            return 1 if errors else 0
        if args.cmd == 'finalize':
            reg = args.registry.read_text(encoding='utf-8')
            final_text = set_status(text, 'final')
            findings = parse_findings(final_text)
            final_text = with_bilan(final_text, bilan(findings, args.duree))
            errors = check(final_text, clones, final=True, registry_text=reg, source=args.report_rel,
                           expected_shas=expected, test_diffs=diffs)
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
