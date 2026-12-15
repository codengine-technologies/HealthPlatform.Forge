#!/usr/bin/env python
"""Recette humaine sur le poste : monter le code d'une task dans l'environnement réel, puis tout défaire.

Le code est jetable, l'environnement est le vrai. Les dépôts de la task sont des copies légères
(`git worktree --detach`) dans `{racine}/{task}/` ; l'AppHost, le mobile et weda2 y sont lancés sur
les ports habituels. On se connecte normalement par PSC, et la base de la boîte est choisie par
l'adresse rendue par Keycloak, comme d'habitude. Les bases de dev sont sauvegardées avant le
montage : une recette « ko » les rend telles qu'elles étaient.

    python Tools/recette/recette.py start   task-467   # sauvegarde, copies, lancement, attente des ports
    python Tools/recette/recette.py status             # la recette en cours
    python Tools/recette/recette.py stop    task-467   # arrêt : processus, conteneurs, réseaux, copies
    python Tools/recette/recette.py restore task-467   # rend les bases sauvegardées (recette ko)
    python Tools/recette/recette.py discard task-467   # efface la sauvegarde et le dossier de la recette

ok = stop + discard ; ko = stop + restore + discard. Le playbook est `.claude/commands/recette.md`.

Codes : 0 fait ; 2 erreur d'outil ; 3 précondition non remplie (rien n'est touché) ; 4 conflit de
fusion avec la branche d'intégration (tout est défait) ; 5 montage lancé mais pas prêt (tout est
défait, bases rendues).

Pièges levés par la preuve du 2026-12-15 (task-467) :
- les processus node/ng/nx survivent à l'arrêt de leur parent : on les cherche par leur ligne de
  commande, qui contient le dossier de la recette, et on les arrête par PID ;
- un AppHost arrêté de force laisse ses conteneurs et son réseau : on retire ce que la recette a
  créé (différence avec l'état d'avant), et jamais rien d'autre ;
- les conteneurs persistants d'Aspire sont suffixés par le sha256 du chemin du .csproj : ceux du
  clone de dev prennent les mêmes ports, ils sont retirés (`rm -f`, volumes nommés gardés, jamais
  `stop` : DCP supprimerait leur réseau) et se recréent au prochain lancement normal ;
- `nx serve` n'écrit rien sans terminal : on attend les ports, pas les journaux.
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
import stat
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECETTE_ROOT = Path(os.environ.get('RECETTE_ROOT', 'D:/recette'))
PG_CONTAINER = os.environ.get('RECETTE_PG_CONTAINER', 'postgres-pgvector')
APPHOST = Path('src/AppHost/mss.mail.AppHost.csproj')

# Les trois dépôts lancés en recette : chemin, branche d'intégration. Une task qui ne touche pas
# l'un d'eux le monte quand même, sur sa branche d'intégration, pour que l'humain puisse tester.
REPOS = {
    'api-mail': ('Api/Mail', 'develop'),
    'client-mobile': ('Client/Mobile', 'develop'),
    'client-angular': ('Client/Angular', 'feature/nova-mss-weda-integration'),
}

# Fichiers non versionnés sans lesquels la copie ne démarre pas comme le clone (relevés le 2026-12-15).
LOCAL_FILES = {
    'api-mail': [
        '.env',
        'src/Api/mss.mail.api.csproj.user',
        'src/AppHost/mss.mail.AppHost.csproj.user',
        'src/Application/Resources/IssuerCertificates/local-contournement-ACI-EL-ORG-TEST.cer',
    ],
}

# Ports habituels : API http/https, tableau de bord Aspire, mobile, weda2, Seq, Flagsmith.
PORTS = [5052, 7012, 17254, 8100, 4200, 5341, 8400]
READY_PORTS = {'api': 5052, 'mobile': 8100, 'weda2': 4200}
READY_TIMEOUT = int(os.environ.get('RECETTE_READY_TIMEOUT', '900'))

PERSISTENT = re.compile(r'^mss-mail-.+-([0-9a-f]{8})$')
BRANCH_LINE = re.compile(r'^- `([a-z0-9-]+)`[^:]*:\s*([A-Za-z0-9._/-]+)')
BENCH_DB = re.compile(r'^u_l\d+l_')

OK, TOOL, PRECOND, CONFLICT, NOT_READY = 0, 2, 3, 4, 5


class Abort(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------- fonctions pures (testées)

def parse_branches(text: str) -> dict[str, str]:
    """Branches de la task, lues dans sa section `## Branches` : {dépôt: branche}."""
    branches, inside = {}, False
    for line in text.splitlines():
        if line.startswith('## '):
            inside = line.strip() == '## Branches'
            continue
        if inside and (m := BRANCH_LINE.match(line)):
            branches[m.group(1)] = m.group(2)
    return branches


def plan(branches: dict[str, str]) -> dict[str, dict]:
    """Ce qui est monté par dépôt : la branche de la task si elle en a une, sinon l'intégration."""
    return {repo: {'path': path, 'integration': integ, 'branch': branches.get(repo),
                   'ref': f'origin/{branches.get(repo) or integ}'}
            for repo, (path, integ) in REPOS.items()}


def not_mounted(branches: dict[str, str]) -> list[str]:
    """Dépôts de la task que la recette ne lance pas (api-mcp, dtos-mss…) : à dire à l'humain."""
    return sorted(set(branches) - set(REPOS))


def dev_databases(names: list[str]) -> list[str]:
    """Bases sauvegardées : le registre de dev et les bases de boîtes, jamais celles du banc."""
    return [n for n in names if n == 'mss_registry' or (n.startswith('u_') and not BENCH_DB.match(n))]


def aspire_suffix(csproj: Path) -> str:
    """Suffixe des conteneurs persistants d'un AppHost : sha256 du chemin du .csproj, en minuscules."""
    return hashlib.sha256(str(csproj).lower().encode()).hexdigest()[:8]


def persistent_of(names: list[str], suffix: str) -> list[str]:
    return [n for n in names if (m := PERSISTENT.match(n)) and m.group(1) == suffix]


def published_ports(listing: str, names: list[str]) -> set[int]:
    """Ports de l'hôte publiés par les conteneurs nommés, dans `docker ps --format '{{.Names}}\t{{.Ports}}'`."""
    wanted, ports = set(names), set()
    for row in listing.splitlines():
        name, _, published = row.partition('\t')
        if name in wanted:
            ports |= {int(p) for p in re.findall(r':(\d+)->', published)}
    return ports


def created_since(before: list[str], now: list[str], prefix: str) -> list[str]:
    """Ce que la recette a créé : présent maintenant, absent avant, et du bon préfixe."""
    known = set(before)
    return [n for n in now if n.startswith(prefix) and n not in known]


def task_dir(task: str, root: Path | None = None) -> Path:
    return (root or RECETTE_ROOT) / task


def find_task_file(task: str, states: tuple[str, ...], root: Path = ROOT) -> Path | None:
    found = [p for s in states for p in (root / 'tasks').glob(f'{s}-{task}*.md')
             if p.name in (f'{s}-{task}.md',) or p.name.startswith(f'{s}-{task}_')]
    return found[0] if len(found) == 1 else None


def active_recettes(root: Path | None = None) -> list[str]:
    root = root or RECETTE_ROOT
    if not root.is_dir():
        return []
    return sorted(p.parent.name for p in root.glob('*/etat.json'))


# ---------------------------------------------------------------- effets de bord

def run(args: list[str], cwd: Path | None = None, timeout: int = 600, env: dict | None = None,
        check: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env,
                          encoding='utf-8', errors='replace')
    if check and done.returncode != 0:
        raise Abort(TOOL, f"{' '.join(args[:4])} … : {(done.stderr or done.stdout).strip()[-400:]}")
    return done


def say(message: str) -> None:
    print(message, flush=True)


def port_open(port: int) -> bool:
    for host in ('127.0.0.1', '::1'):
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            continue
    return False


def http_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return response.status == 200
    except Exception:
        return False


def docker_lines(*args: str) -> list[str]:
    return run(['docker', *args], timeout=60).stdout.split()


def dev_ports() -> set[int]:
    """Ports tenus par les conteneurs persistants du clone de dev, ceux que launch() retire."""
    listing = run(['docker', 'ps', '--format', '{{.Names}}\t{{.Ports}}'], timeout=60).stdout
    names = [row.partition('\t')[0] for row in listing.splitlines()]
    return published_ports(listing, persistent_of(names, aspire_suffix(ROOT / 'Api/Mail' / APPHOST)))


def load(task: str) -> dict:
    path = task_dir(task) / 'etat.json'
    if not path.is_file():
        raise Abort(PRECOND, f'aucune recette de {task} en cours ({path} absent)')
    return json.loads(path.read_text(encoding='utf-8'))


def save(state: dict) -> None:
    path = task_dir(state['task']) / 'etat.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding='utf-8')


def backup(state: dict) -> None:
    names = run(['docker', 'exec', PG_CONTAINER, 'psql', '-U', 'postgres', '-At', '-c',
                 'select datname from pg_database where not datistemplate']).stdout.split()
    dbs = dev_databases(names)
    target = task_dir(state['task']) / 'sauvegarde'
    target.mkdir(parents=True, exist_ok=True)
    inner = f"/tmp/recette-{state['task']}"
    run(['docker', 'exec', PG_CONTAINER, 'sh', '-c', f'rm -rf {inner} && mkdir -p {inner}'])
    for db in dbs:
        run(['docker', 'exec', PG_CONTAINER, 'pg_dump', '-U', 'postgres', '-Fc', '-f', f'{inner}/{db}.dump', db])
    run(['docker', 'cp', f'{PG_CONTAINER}:{inner}/.', '.'], cwd=target)
    run(['docker', 'exec', PG_CONTAINER, 'rm', '-rf', inner])
    missing = [db for db in dbs if not (target / f'{db}.dump').is_file()]
    if missing:
        raise Abort(TOOL, f'sauvegarde incomplète : {", ".join(missing)}')
    state['databases'] = dbs
    size = sum(p.stat().st_size for p in target.glob('*.dump'))
    say(f'  sauvegarde : {len(dbs)} bases, {size // 1_000_000} Mo')


def make_copies(state: dict) -> None:
    base = task_dir(state['task'])
    for repo, item in state['plan'].items():
        clone, copy = ROOT / item['path'], base / item['path']
        fetch = [item['integration']] + ([item['branch']] if item['branch'] else [])
        run(['git', '-C', str(clone), 'fetch', '-q', 'origin', *fetch], timeout=300)
        run(['git', '-C', str(clone), 'worktree', 'add', '-q', '--detach', str(copy), item['ref']])
        state['copies'].append(repo)
        save(state)
        behind = run(['git', '-C', str(copy), 'rev-list', '--count', f"HEAD..origin/{item['integration']}"]).stdout.strip()
        if item['branch'] and behind != '0':
            merged = run(['git', '-C', str(copy), 'merge', '--no-edit', '-q', f"origin/{item['integration']}"], check=False)
            if merged.returncode != 0:
                run(['git', '-C', str(copy), 'merge', '--abort'], check=False)
                raise Abort(CONFLICT, f"{repo} : la branche ne fusionne pas avec origin/{item['integration']} "
                                      f'({behind} commits de retard) ; la task doit d’abord se synchroniser')
        item['head'] = run(['git', '-C', str(copy), 'rev-parse', '--short', 'HEAD']).stdout.strip()
        item['behind_merged'] = int(behind) if item['branch'] else 0
        for rel in LOCAL_FILES.get(repo, []):
            if (clone / rel).is_file():
                (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(clone / rel, copy / rel)
        say(f"  {repo:15} {item['head']}  {item['branch'] or item['integration'] + ' (non touché par la task)'}"
            + (f" + fusion de {item['integration']} ({behind} commits)" if item['behind_merged'] else ''))
    save(state)


def prepare(state: dict) -> None:
    base, logs = task_dir(state['task']), task_dir(state['task']) / 'logs'
    env = dict(os.environ)
    if not env.get('GH_TOKEN'):
        token = run(['gh', 'auth', 'token'], check=False).stdout.strip()
        if token:
            env['GH_TOKEN'] = token  # flux NuGet GitHub (mémoire loadtest-bench-prerequis-manquants)
    jobs = {
        'build-apphost': (['dotnet', 'build', str(APPHOST), '-v', 'q', '-nologo'], base / 'Api/Mail'),
        'npm-mobile': (['npm.cmd', 'ci', '--no-audit', '--no-fund'], base / 'Client/Mobile'),
        'npm-angular': (['npm.cmd', 'ci', '--no-audit', '--no-fund'], base / 'Client/Angular/front'),
    }
    started = {name: subprocess.Popen(cmd, cwd=cwd, env=env, stdout=open(logs / f'{name}.log', 'w'),
                                      stderr=subprocess.STDOUT) for name, (cmd, cwd) in jobs.items()}
    failed = [name for name, proc in started.items() if proc.wait(timeout=1800) != 0]
    if failed:
        raise Abort(TOOL, f'préparation en échec : {", ".join(failed)} (journaux dans {logs})')


# CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW : le serveur survit à la fin de l'outil, sans fenêtre.
# Jamais DETACHED_PROCESS : sans console, `ng serve` du mobile reste figé sans rien écrire (essai du
# 2026-12-15 sur task-468), alors que `nx serve` démarre.
DETACHED = 0x00000200 | 0x08000000 if os.name == 'nt' else 0


def launch(state: dict) -> None:
    base, logs = task_dir(state['task']), task_dir(state['task']) / 'logs'
    names = docker_lines('ps', '-a', '--format', '{{.Names}}')
    dev = persistent_of(names, aspire_suffix(ROOT / 'Api/Mail' / APPHOST))
    if dev:
        run(['docker', 'rm', '-f', *dev])  # jamais -v : les volumes nommés (Seq, Flagsmith, Grafana) restent
        state['dev_containers_removed'] = dev
        say(f'  conteneurs persistants du clone de dev retirés (volumes gardés) : {len(dev)}')
    servers = {
        'apphost': (['dotnet', 'run', '--no-build', '--launch-profile', 'https'], base / 'Api/Mail/src/AppHost'),
        'mobile': (['npm.cmd', 'start'], base / 'Client/Mobile'),
        'weda2': (['npm.cmd', 'start'], base / 'Client/Angular/front'),
    }
    for name, (cmd, cwd) in servers.items():
        proc = subprocess.Popen(cmd, cwd=cwd, stdout=open(logs / f'{name}.log', 'w'), stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, creationflags=DETACHED)
        state['pids'][name] = proc.pid
    state['status'] = 'lancée'
    save(state)


def wait_ready(state: dict) -> None:
    start = time.time()
    checks = {'api': lambda: http_ok(f"http://127.0.0.1:{READY_PORTS['api']}/health"),
              'mobile': lambda: port_open(READY_PORTS['mobile']),
              'weda2': lambda: port_open(READY_PORTS['weda2'])}
    ready: dict[str, int] = {}
    while len(ready) < len(checks):
        for name, check in checks.items():
            if name not in ready and check():
                ready[name] = int(time.time() - start)
                say(f'  {name} prêt en {ready[name]} s')
        if time.time() - start > READY_TIMEOUT:
            raise Abort(NOT_READY, f'pas prêt en {READY_TIMEOUT} s : {", ".join(set(checks) - set(ready))} '
                                   f"(journaux dans {task_dir(state['task']) / 'logs'})")
        time.sleep(3)
    state['ready_seconds'] = ready


def recette_processes(base: Path) -> list[int]:
    """PID des processus lancés depuis le dossier de la recette (node, ng, nx, esbuild, dotnet…)."""
    needle = str(base).replace('/', '\\').lower()
    script = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and "
              f"$_.CommandLine.ToLower().Contains('{needle}') -and "
              "$_.Name -notin @('powershell.exe','bash.exe','python.exe','claude.exe') } | "
              "ForEach-Object { $_.ProcessId }")
    out = run(['powershell', '-NoProfile', '-Command', script], check=False).stdout
    return [int(x) for x in out.split() if x.isdigit()]


def kill(pids: list[int]) -> None:
    for pid in pids:
        run(['taskkill', '/F', '/T', '/PID', str(pid)], check=False)


def remove_tree(path: Path) -> None:
    def unlock(func, target, _):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    if path.exists():
        shutil.rmtree(path, onerror=unlock)


# ---------------------------------------------------------------- commandes

def start(task: str) -> int:
    if os.name != 'nt':
        raise Abort(PRECOND, 'la recette se joue sur le poste Windows de l’humain, pas sur une VM')
    if others := active_recettes():
        raise Abort(PRECOND, f'recette déjà en cours : {", ".join(others)} (une à la fois, mêmes ports)')
    task_file = find_task_file(task, ('done', 'review'))
    if not task_file:
        raise Abort(PRECOND, f'{task} : aucun task file done-/review- unique (la recette suit l’ouverture des PR)')
    busy = [p for p in PORTS if port_open(p)]
    if busy:
        # Les conteneurs persistants du clone de dev, restés allumés AppHost arrêté, tiennent Seq et Flagsmith :
        # launch() les retire (`rm -f`, volumes gardés). Seuls les autres ports occupés arrêtent la recette.
        held = dev_ports()
        busy = [p for p in busy if p not in held]
    if busy:
        raise Abort(PRECOND, f'ports occupés : {busy}. Arrête ton AppHost / tes fronts de dev, la recette '
                             'prend les ports habituels (elle n’arrête rien d’elle-même)')
    run(['docker', 'exec', PG_CONTAINER, 'pg_isready', '-U', 'postgres'], timeout=30)
    branches = parse_branches(task_file.read_text(encoding='utf-8'))
    state = {'task': task, 'task_file': task_file.name, 'status': 'montage', 'plan': plan(branches),
             'not_mounted': not_mounted(branches), 'copies': [], 'pids': {}, 'databases': [],
             'started_at': datetime.datetime.now().isoformat(timespec='seconds'),
             'containers_before': docker_lines('ps', '-a', '--format', '{{.Names}}'),
             'networks_before': docker_lines('network', 'ls', '--format', '{{.Name}}')}
    (task_dir(task) / 'logs').mkdir(parents=True, exist_ok=True)
    save(state)
    say(f'Recette de {task} ({task_file.name})')
    timer = time.time()
    try:
        say('1. Sauvegarde des bases de dev')
        backup(state)
        save(state)
        say('2. Copies du code')
        make_copies(state)
        say('3. Build de l’AppHost et npm ci des deux fronts (en parallèle)')
        prepare(state)
        say('4. Lancement sur les ports habituels')
        launch(state)
        wait_ready(state)
    except Abort as failure:
        say(f'ÉCHEC : {failure}. Je défais tout.')
        launched = state['status'] == 'lancée'
        stop(task)
        if launched:
            restore(task)  # l'API a pu écrire en base
        discard(task, keep_logs=True)
        raise
    state['status'] = 'montée'
    state['mount_seconds'] = int(time.time() - timer)
    save(state)
    say(f"Montée en {state['mount_seconds']} s.")
    say('  weda2   https://localhost:4200\n  mobile  http://localhost:8100\n'
        '  API     https://localhost:7012 (http 5052)\n  Seq     http://localhost:5341')
    if state['not_mounted']:
        say(f"  non lancés par la recette : {', '.join(state['not_mounted'])}")
    return OK


def stop(task: str) -> int:
    state = load(task)
    base = task_dir(task)
    kill([pid for pid in state.get('pids', {}).values()])
    for _ in range(3):  # les enfants (ng, nx, esbuild, dart-sass) survivent à leur parent
        left = recette_processes(base)
        if not left:
            break
        kill(left)
        time.sleep(2)
    containers = docker_lines('ps', '-a', '--format', '{{.Names}}')
    mine = sorted(set(created_since(state['containers_before'], containers, 'mss-mail-'))
                  | set(persistent_of(containers, aspire_suffix(base / 'Api/Mail' / APPHOST))))
    if mine:
        run(['docker', 'rm', '-f', *mine])  # sans -v : volumes nommés gardés
    networks = created_since(state['networks_before'], docker_lines('network', 'ls', '--format', '{{.Name}}'), 'aspire')
    for network in networks:
        run(['docker', 'network', 'rm', network], check=False)
    for repo in state.get('copies', []):
        item = state['plan'][repo]
        run(['git', '-C', str(ROOT / item['path']), 'worktree', 'remove', '--force', str(base / item['path'])], check=False)
        run(['git', '-C', str(ROOT / item['path']), 'worktree', 'prune'], check=False)
    for folder in ('Api', 'Client'):
        remove_tree(base / folder)
    state.update(status='arrêtée', copies=[], pids={})
    save(state)
    busy = [p for p in PORTS if port_open(p)]
    say(f"Arrêtée : {len(mine)} conteneurs et {len(networks)} réseaux retirés, copies effacées."
        + (f' Ports encore pris : {busy}.' if busy else ''))
    if state.get('dev_containers_removed'):
        say('  Tes conteneurs persistants de dev se recréeront à ton prochain lancement normal de l’AppHost.')
    return OK


def restore(task: str) -> int:
    state = load(task)
    if state['status'] != 'arrêtée':
        raise Abort(PRECOND, f"restauration impossible à l'état « {state['status']} » : "
                             'arrête d’abord la recette (stop), l’API tient des connexions')
    source = task_dir(task) / 'sauvegarde'
    inner = f'/tmp/recette-{task}'
    run(['docker', 'exec', PG_CONTAINER, 'sh', '-c', f'rm -rf {inner} && mkdir -p {inner}'])
    run(['docker', 'cp', '.', f'{PG_CONTAINER}:{inner}/'], cwd=source)
    for db in state['databases']:
        run(['docker', 'exec', PG_CONTAINER, 'psql', '-U', 'postgres', '-At', '-c',
             f"select count(pg_terminate_backend(pid)) from pg_stat_activity where datname='{db}'"])
        run(['docker', 'exec', PG_CONTAINER, 'pg_restore', '-U', 'postgres', '--clean', '--if-exists',
             '--create', '-d', 'postgres', f'{inner}/{db}.dump'], check=False)  # avertissements tolérés
        exists = run(['docker', 'exec', PG_CONTAINER, 'psql', '-U', 'postgres', '-At', '-c',
                      f"select 1 from pg_database where datname='{db}'"]).stdout.strip()
        if exists != '1':
            raise Abort(TOOL, f'{db} absente après restauration : la sauvegarde est gardée dans {source}')
    run(['docker', 'exec', PG_CONTAINER, 'rm', '-rf', inner])
    state['status'] = 'restaurée'
    save(state)
    say(f"Bases rendues à leur état d'avant la recette : {len(state['databases'])}.")
    return OK


def discard(task: str, keep_logs: bool = False) -> int:
    state = load(task)
    if state['status'] not in ('arrêtée', 'restaurée'):
        raise Abort(PRECOND, f"effacement impossible à l'état « {state['status']} » : arrête d'abord la recette")
    base = task_dir(task)
    remove_tree(base / 'sauvegarde')
    if keep_logs:
        (base / 'etat.json').rename(base / 'etat-echec.json')
        say(f'Journaux gardés dans {base / "logs"}.')
    else:
        remove_tree(base)
        say('Sauvegarde et dossier de la recette effacés.')
    return OK


def status(_: str | None = None) -> int:
    active = active_recettes()
    if not active:
        say('Aucune recette en cours.')
    for task in active:
        state = load(task)
        heads = ', '.join(f"{r} {i.get('head', '?')}" for r, i in state['plan'].items())
        say(f"{task} : {state['status']} depuis {state['started_at']} — {heads}")
    return OK


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows en cp1252 : les accents arrivaient en « � »
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('command', choices=['start', 'stop', 'restore', 'discard', 'status'])
    parser.add_argument('task', nargs='?')
    args = parser.parse_args(argv)
    if args.command != 'status' and not (args.task and re.fullmatch(r'task-\d+', args.task)):
        parser.error('identifiant attendu : task-NNN')
    try:
        return globals()[args.command](args.task)
    except Abort as failure:
        print(f'recette : {failure}', file=sys.stderr)
        return failure.code
    except (OSError, subprocess.SubprocessError) as failure:
        print(f'recette : erreur d’outil : {failure}', file=sys.stderr)
        return TOOL


if __name__ == '__main__':
    sys.exit(main())
