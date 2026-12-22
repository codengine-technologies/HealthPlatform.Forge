#!/usr/bin/env python
"""Mutation du code nouveau d'api-mail : ce que les tests vérifient vraiment (task-592).

Stryker.NET introduit de petites erreurs (une condition inversée, une instruction retirée, une
constante changée) dans les fichiers de production que la task a modifiés, puis rejoue les tests
unitaires. Un mutant tué a fait échouer au moins un test ; un mutant survivant montre un
comportement qu'aucun test ne vérifie. L'étape `/mutation` (après `/sonar`) est une mesure, jamais
un blocage.

    python Tools/mutation/mutation.py scope --task task-592
    python Tools/mutation/mutation.py run --task task-592 --task-file tasks/wip-task-592_….md

Rien n'est modifié dans le clone d'api-mail : la mutation tourne dans une copie `git worktree`
jetable, détachée sur la révision voulue, où le seul projet de tests muté passe de
`xunit.v3.mtp-off` (moteur VSTest, sous lequel Stryker rend un faux 0 %) à `xunit.v3` (moteur
Microsoft Testing Platform, runner `mtp` de Stryker). La copie est toujours supprimée.

Codes de sortie de `run` (aucun ne bloque la chaîne) :
  0  mesuré (complet ou partiel) ;
  3  rien à muter (aucun fichier de production modifié) ;
  4  outillage absent (Stryker introuvable ou d'une autre version) ;
  5  outillage en échec (faux zéro, capture de couverture ratée, Stryker en erreur) : aucun score.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / 'Api' / 'Mail'
STRYKER_VERSION = '5.2.0'
DEFAULT_BUDGET_MIN = 20
MAX_SURVIVORS = 30

# Projet de production → (csproj muté, projet de tests unitaires qui le prouve). Les autres
# projets de src/ (AppHost, Infrastructure.Mock) ne sont pas mutés. Les tests d'intégration
# (Testcontainers) sont hors périmètre : limite écrite dans le rapport.
PROJECTS = {
    'src/Application/': ('mss.mail.application.csproj',
                         'tests/mss.mail.application.tests/mss.mail.application.tests.csproj'),
    'src/Domain/': ('mss.mail.domain.csproj',
                    'tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj'),
    'src/Infrastructure/': ('mss.mail.infrastructure.csproj',
                            'tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj'),
    'src/Api/': ('mss.mail.api.csproj',
                 'tests/mss.mail.api.tests/mss.mail.api.tests.csproj'),
}

# Bruit : appels de journalisation (LogInformation, LogDebug…, et les aides Log* d'api-mail).
# Supprimer un message de journal ne change aucun comportement vérifiable.
IGNORE_METHODS = ['Log*', 'BeginScope']

DETECTED = ('Killed', 'Timeout')
UNDETECTED = ('Survived', 'NoCoverage')
COVERAGE_FAILED = 'test coverage capture failed'
HUNK = re.compile(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', re.M)


def describe(error: BaseException) -> str:
    """Une raison d'échec lisible, sans chemin du dossier temporaire ni du poste."""
    if isinstance(error, subprocess.CalledProcessError):
        cmd = error.cmd if isinstance(error.cmd, list) else [str(error.cmd)]
        verb = ' '.join(a for a in cmd[3:5] if not a.startswith('-')) if cmd[:2] == ['git', '-C'] else cmd[0]
        detail = (error.stderr or '').strip().splitlines()[:1]
        text = f'git {verb} a échoué (code {error.returncode})' + (f' : {detail[0]}' if detail else '')
    else:
        text = f'{type(error).__name__}: {error}'
    for base in (tempfile.gettempdir(), str(Path.home())):
        text = text.replace(base, '…').replace(base.replace('\\', '/'), '…')
    return text


def git(repo: Path, *args: str) -> str:
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True,
                          text=True, encoding='utf-8').stdout


def excluded(path: str) -> bool:
    name = path.rsplit('/', 1)[-1]
    return (not path.endswith('.cs') or '/Migrations/' in path or '/obj/' in path or '/bin/' in path
            or name == 'Program.cs' or name.endswith('.Designer.cs') or name.endswith('.g.cs'))


def project_of(path: str) -> str | None:
    return next((prefix for prefix in PROJECTS if path.startswith(prefix)), None)


def select(paths: list[str]) -> list[str]:
    """Les fichiers de production mutables, dans l'ordre reçu."""
    return [p for p in paths if p.startswith('src/') and not excluded(p) and project_of(p)]


def scope(repo: Path, base: str, ref: str) -> list[str]:
    out = git(repo, 'diff', '--name-only', '--diff-filter=AMR', f'{base}...{ref}', '--', 'src')
    return select([line.strip() for line in out.splitlines() if line.strip()])


def changed_lines(diff: str) -> set[int]:
    """Lignes du nouveau fichier touchées par le diff (hunks `-U0`)."""
    lines: set[int] = set()
    for match in HUNK.finditer(diff):
        start, count = int(match.group(1)), int(match.group(2) or 1)
        lines.update(range(start, start + count))
    return lines


def group(files: list[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for path in files:
        groups.setdefault(project_of(path), []).append(path)
    return groups


def switch_to_mtp(worktree: Path, test_csproj: str) -> str | None:
    """Passe le projet de tests sur xunit.v3 (MTP), dans la copie seulement.

    Rend 'switched' (basculé), 'already' (déjà sur xunit.v3) ou None (ni l'un ni l'autre : Stryker
    tournerait sous un moteur inconnu, et son score ne voudrait rien dire)."""
    props = worktree / 'Directory.Packages.props'
    project = worktree / test_csproj
    text = project.read_text(encoding='utf-8')
    if 'Include="xunit.v3.mtp-off"' not in text:
        return 'already' if 'Include="xunit.v3"' in text else None
    project.write_text(text.replace('Include="xunit.v3.mtp-off"', 'Include="xunit.v3"'), encoding='utf-8')
    packages = props.read_text(encoding='utf-8')
    if 'Include="xunit.v3"' not in packages:
        match = re.search(r'([ \t]*)<PackageVersion Include="xunit\.v3\.mtp-off" Version="([^"]+)" />', packages)
        if not match:
            raise RuntimeError('version de xunit.v3.mtp-off introuvable dans Directory.Packages.props')
        indent, version = match.group(1), match.group(2)
        line = f'{indent}<PackageVersion Include="xunit.v3" Version="{version}" />'
        packages = packages.replace(match.group(0), match.group(0) + '\n' + line, 1)
        props.write_text(packages, encoding='utf-8')
    return 'switched'


def score(counts: dict) -> float | None:
    detected = sum(counts.get(s, 0) for s in DETECTED)
    total = detected + sum(counts.get(s, 0) for s in UNDETECTED)
    return None if total == 0 else 100.0 * detected / total


def snippet(source: str, location: dict) -> str:
    """Le texte d'origine du mutant (lignes et colonnes 1-based du rapport Stryker), sur une ligne."""
    try:
        lines = source.split('\n')
        start, end = location['start'], location['end']
        if start['line'] == end['line']:
            text = lines[start['line'] - 1][start['column'] - 1:end['column'] - 1]
        else:
            text = '\n'.join([lines[start['line'] - 1][start['column'] - 1:],
                              *lines[start['line']:end['line'] - 1],
                              lines[end['line'] - 1][:end['column'] - 1]])
    except (KeyError, IndexError, TypeError):
        return ''
    return ' '.join(text.split())


def relative(name: str, root: Path) -> str:
    path = Path(name)
    if path.is_absolute():
        try:
            return os.path.relpath(path, root).replace('\\', '/')
        except ValueError:  # autre lecteur que la racine (Windows) : le chemin tel quel, jamais un arrêt
            pass
    return name.replace('\\', '/')


def parse_report(report: dict, root: Path) -> dict[str, dict]:
    """Par fichier (chemin relatif au dépôt) : comptes par statut et survivants."""
    results: dict[str, dict] = {}
    for name, entry in report.get('files', {}).items():
        mutants = entry.get('mutants', [])
        if not any(m.get('status') != 'Ignored' for m in mutants):
            continue
        source = entry.get('source', '')
        counts: dict[str, int] = {}
        survivors = []
        for mutant in mutants:
            status = mutant.get('status', '?')
            counts[status] = counts.get(status, 0) + 1
            if status in UNDETECTED:
                location = mutant.get('location') or {}
                survivors.append({'line': (location.get('start') or {}).get('line', 0), 'status': status,
                                  'mutator': mutant.get('mutatorName', '?'),
                                  'original': snippet(source, location),
                                  'replacement': mutant.get('replacement', '')})
        results[relative(name, root)] = {'counts': counts,
                                         'survivors': sorted(survivors, key=lambda s: s['line'])}
    return results


def false_zero(log: str, results: dict[str, dict]) -> str | None:
    """Raison pour laquelle le score n'est pas crédible, ou None."""
    if COVERAGE_FAILED in log.lower():
        return 'Stryker signale l\'échec de la capture de couverture (« test coverage capture failed »)'
    killed = sum(sum(r['counts'].get(s, 0) for s in DETECTED) for r in results.values())
    survived = sum(r['counts'].get('Survived', 0) for r in results.values())
    if results and killed == 0 and survived > 0:
        return f'aucun mutant tué sur {survived} survivants couverts par des tests : faux zéro'
    return None


def installed_version(stryker: str) -> str | None:
    tool_dir = Path(stryker).parent
    for args in (['--tool-path', str(tool_dir)], ['-g']):
        try:
            out = subprocess.run(['dotnet', 'tool', 'list', *args], capture_output=True, text=True,
                                 timeout=60).stdout
        except (OSError, subprocess.TimeoutExpired):
            continue
        match = re.search(r'^dotnet-stryker\s+(\S+)', out, re.M)
        if match:
            return match.group(1)
    return None


def find_stryker(explicit: str | None) -> str | None:
    if explicit:
        return explicit if Path(explicit).exists() else None
    found = shutil.which('dotnet-stryker')
    if found:
        return found
    home = Path.home() / '.dotnet' / 'tools'
    for name in ('dotnet-stryker', 'dotnet-stryker.exe'):
        if (home / name).exists():
            return str(home / name)
    return None


def kill_tree(process: subprocess.Popen) -> None:
    """Arrête le processus et ses descendants (Stryker lance dotnet build, MSBuild, les tests)."""
    if process.poll() is None:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/T', '/F', '/PID', str(process.pid)], capture_output=True)
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    else:
        if os.name != 'nt':
            try:  # le parent est fini, mais des descendants de sa session peuvent survivre
                os.killpg(process.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
    process.wait()


def stop_on_signal() -> None:
    """Un arrêt demandé (SIGTERM, SIGHUP, Ctrl-Break) devient SystemExit : les `finally` tournent,
    Stryker est arrêté et la copie jetable supprimée. Un arrêt brutal (SIGKILL, TerminateProcess)
    ne le permet pas : les restes sont alors retirés au début du run suivant (`remove_stale`)."""
    def handler(signum, _frame):
        raise SystemExit(128 + signum)
    for name in ('SIGTERM', 'SIGHUP', 'SIGBREAK'):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), handler)


def launch(args: list[str], cwd: Path, log_path: Path, timeout: float, env: dict | None = None) -> int | None:
    """Lance une commande bornée ; rend son code, ou None si la borne est atteinte. Quoi qu'il arrive
    (borne, exception, signal), la commande et ses descendants sont arrêtés avant de rendre la main."""
    with open(log_path, 'w', encoding='utf-8', errors='replace') as log:
        kwargs = {'start_new_session': True} if os.name != 'nt' else \
            {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP}
        process = subprocess.Popen(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, env=env, **kwargs)
        try:
            return process.wait(timeout=max(timeout, 1))
        except subprocess.TimeoutExpired:
            return None
        finally:
            kill_tree(process)


def stryker_env() -> dict:
    """Ni nœud MSBuild réutilisable ni serveur de compilation : rien ne survit à Stryker pour
    verrouiller la copie jetable (Windows)."""
    return dict(os.environ, MSBUILDDISABLENODEREUSE='1', UseSharedCompilation='false',
                DOTNET_CLI_TELEMETRY_OPTOUT='1')


def run_stryker(stryker: str, cwd: Path, project: str, files: list[str], prefix: str, out: Path,
                config: Path, timeout: float) -> tuple[int | None, str]:
    """Lance Stryker ; rend (code, journal). Code None : borne de durée atteinte."""
    args = [stryker, '--project', project, '--test-runner', 'mtp', '--output', str(out),
            '--reporter', 'json', '--reporter', 'html', '--config-file', str(config)]
    for path in files:
        args += ['--mutate', '**/' + path[len(prefix):]]
    log_path = out.with_suffix('.log')
    code = launch(args, cwd, log_path, timeout, stryker_env())
    return code, log_path.read_text(encoding='utf-8', errors='replace')


WORKTREE_MARK = 'forge-mutation-wt-'


def remove_stale(repo: Path) -> list[str]:
    """Retire les copies jetables laissées par un run tué brutalement ; rend leurs chemins."""
    removed = []
    for line in git(repo, 'worktree', 'list', '--porcelain').splitlines():
        if line.startswith('worktree ') and WORKTREE_MARK in line:
            path = Path(line[len('worktree '):])
            try:
                git(repo, 'worktree', 'remove', '--force', str(path))
            except subprocess.CalledProcessError:
                shutil.rmtree(path, ignore_errors=True)
            shutil.rmtree(path.parent, ignore_errors=True)
            removed.append(str(path))
    git(repo, 'worktree', 'prune')
    return removed


def find_report(out: Path) -> Path | None:
    reports = sorted(out.rglob('mutation-report.json'), key=lambda p: p.stat().st_mtime)
    return reports[-1] if reports else None


def fmt(value: float | None) -> str:
    return '—' if value is None else f'{value:.1f} %'.replace('.', ',')


def cell(text: str, width: int = 40) -> str:
    text = ' '.join(text.split()).replace('|', '\\|').replace('`', "'")
    return text if len(text) <= width else text[:width - 1] + '…'


def change(original: str, replacement: str, width: int = 40) -> str:
    """« avant` → `après » : le préfixe commun aux deux est remplacé par « … », pour que la différence reste visible."""
    before, after = ' '.join(original.split()), ' '.join(replacement.split())
    common = len(os.path.commonprefix([before, after]))
    if common > 12 and max(len(before), len(after)) > width:
        before, after = '…' + before[common - 8:], '…' + after[common - 8:]
    return f'{cell(before, width)}` → `{cell(after, width)}'


def render(meta: dict, results: dict[str, dict], lines: dict[str, set[int]]) -> str:
    """Le `## Mutation log` du task file."""
    out = ['## Mutation log', '']
    verdict = meta['verdict']
    if verdict == 'skipped':
        out += [f'**Mutation : sautée** — {meta["reason"]}.', '']
        return '\n'.join(out)
    if verdict in ('absent', 'outillage'):
        label = 'outillage absent' if verdict == 'absent' else 'outillage en échec, aucun score'
        out += [f'**Mutation : {label}** — {meta["reason"]}. Non bloquant : la chaîne continue.', '']
        if meta.get('files'):
            out.append('Fichiers visés : ' + ', '.join(f'`{f}`' for f in meta['files']) + '.')
            out.append('')
        return '\n'.join(out)
    totals: dict[str, int] = {}
    for result in results.values():
        for status, n in result['counts'].items():
            totals[status] = totals.get(status, 0) + n
    head = f'**Mutation : {fmt(score(totals))}**'
    if meta.get('partial'):
        head += ' (partiel : borne de durée atteinte)'
    out += [head + ' — indicateur, non bloquant.', '',
            f'- Stryker.NET {meta["version"]}, runner `mtp`, SHA muté `{meta["sha"][:8]}` (base `{meta["base"]}`)',
            f'- Projets de tests : {", ".join(f"`{p}`" for p in meta["test_projects"]) or "aucun"} '
            '(tests d\'intégration hors périmètre)',
            f'- Filtre du bruit : {meta["ignore"]}',
            f'- Durée : {meta["seconds"]:.0f} s'
            + (f' ; copies jetables d\'un run tué retirées : {len(meta["stale"])}' if meta.get('stale') else ''), '',
            '| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |',
            '|---|---|---|---|---|---|']
    on_changed: list[tuple[str, dict]] = []
    others = 0
    for path in sorted(results):
        result, changed = results[path], lines.get(path, set())
        c = result['counts']
        mine = [s for s in result['survivors'] if s['line'] in changed]
        on_changed += [(path, s) for s in mine]
        others += len(result['survivors']) - len(mine)
        out.append(f'| `{path}` | {c.get("Killed", 0) + c.get("Timeout", 0)} | {c.get("Survived", 0)} '
                   f'| {c.get("NoCoverage", 0)} | {fmt(score(c))} | {len(mine)} |')
    out.append('')
    if meta.get('not_mutated'):
        out += ['Non mutés (borne de durée) : ' + ', '.join(f'`{f}`' for f in meta['not_mutated']) + '.', '']
    silent = [f for f in meta.get('files', []) if f not in results and f not in meta.get('not_mutated', [])]
    if silent:
        out += ['Sans mutant (rien que Stryker sache muter, ou tout filtré) : '
                + ', '.join(f'`{f}`' for f in silent) + '.', '']
    if on_changed:
        out += ['### Survivants sur les lignes modifiées', '',
                '| Site | Statut | Mutateur | Avant → après |', '|---|---|---|---|']
        for path, s in on_changed[:MAX_SURVIVORS]:
            out.append(f'| `{path}:{s["line"]}` | {s["status"]} | {s["mutator"]} '
                       f'| `{change(s.get("original", ""), s["replacement"])}` |')
        if len(on_changed) > MAX_SURVIVORS:
            out.append(f'| … | {len(on_changed) - MAX_SURVIVORS} de plus | | |')
        out.append('')
    else:
        out += ['Aucun survivant sur les lignes modifiées.', '']
    out += [f'Autres survivants (reste des fichiers modifiés) : {others}.', '']
    return '\n'.join(out)


def update_task_file(task_file: Path, section: str) -> None:
    """Remplace ou insère le `## Mutation log` (avant `## Timings`), fins de ligne conservées."""
    raw = task_file.read_bytes().decode('utf-8')
    eol = '\r\n' if '\r\n' in raw else '\n'
    text = raw.replace('\r\n', '\n')
    block = section.rstrip('\n') + '\n\n'
    existing = re.search(r'^## Mutation log\n.*?(?=^## |\Z)', text, re.M | re.S)
    if existing:
        text = text[:existing.start()] + block + text[existing.end():]
    else:
        timings = re.search(r'^## Timings\n', text, re.M)
        if timings:
            text = text[:timings.start()] + block + text[timings.start():]
        else:
            text = text.rstrip('\n') + '\n\n' + block
    task_file.write_bytes(text.replace('\n', eol).encode('utf-8'))


def mutate(args: argparse.Namespace) -> tuple[int, dict, dict, dict]:
    repo = Path(args.repo_path).resolve()
    stale = remove_stale(repo)
    sha = git(repo, 'rev-parse', args.ref).strip()
    files = select(args.files) if args.files else scope(repo, args.base, sha)
    meta = {'base': args.base, 'sha': sha, 'files': files, 'ignore': 'aucun' if args.no_ignore
            else ', '.join(f'`{m}`' for m in IGNORE_METHODS), 'test_projects': [], 'stale': stale}
    if not files:
        return 3, dict(meta, verdict='skipped', reason='aucun fichier de production d\'api-mail modifié'), {}, {}
    stryker = find_stryker(args.stryker)
    version = installed_version(stryker) if stryker else None
    if not stryker or version != STRYKER_VERSION:
        reason = (f'dotnet-stryker {STRYKER_VERSION} introuvable' if not stryker
                  else f'dotnet-stryker {version or "?"} installé, {STRYKER_VERSION} attendu')
        return 4, dict(meta, verdict='absent', reason=reason), {}, {}
    meta['version'] = version
    lines = {f: changed_lines(git(repo, 'diff', '-U0', f'{args.base}...{sha}', '--', f)) for f in files}
    out = Path(args.out or tempfile.mkdtemp(prefix='forge-mutation-'))
    out.mkdir(parents=True, exist_ok=True)
    worktree = Path(tempfile.mkdtemp(prefix='forge-mutation-wt-')) / 'api-mail'
    deadline = time.monotonic() + args.budget_min * 60
    started = time.monotonic()
    results: dict[str, dict] = {}
    not_mutated: list[str] = []
    failure = None
    try:
        git(repo, 'worktree', 'add', '--detach', str(worktree), sha)
        config = out / 'stryker-config.json'
        config.write_text(json.dumps({'stryker-config': {
            'ignore-methods': [] if args.no_ignore else IGNORE_METHODS}}, indent=2), encoding='utf-8')
        for prefix, paths in group(files).items():
            project, test_csproj = PROJECTS[prefix]
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                not_mutated += paths
                continue
            tests = Path(test_csproj).stem
            if switch_to_mtp(worktree, test_csproj) is None:
                failure = f'projet de tests `{tests}` non basculé : ni xunit.v3.mtp-off ni xunit.v3'
                break
            meta['test_projects'].append(tests)
            run_out = out / tests
            code, log = run_stryker(stryker, (worktree / test_csproj).parent, project, paths, prefix,
                                    run_out, config, remaining)
            report = find_report(run_out)
            if code is None:
                not_mutated += paths
                continue
            if code != 0 or report is None:
                failure = f'Stryker en erreur sur `{tests}` (code {code})'
                break
            found = parse_report(json.loads(report.read_text(encoding='utf-8')), worktree)
            failure = false_zero(log, found)  # par projet de tests : le piège vient du runner
            if failure:
                failure = f'`{tests}` : {failure}'
                break
            results.update(found)
    except (subprocess.CalledProcessError, OSError, RuntimeError, ValueError, KeyError) as error:
        failure = f'préparation ou lecture en échec : {describe(error)}'
    finally:
        try:
            git(repo, 'worktree', 'remove', '--force', str(worktree))
        except (subprocess.CalledProcessError, OSError):
            shutil.rmtree(worktree, ignore_errors=True)
        try:
            git(repo, 'worktree', 'prune')
        except (subprocess.CalledProcessError, OSError):
            pass
        shutil.rmtree(worktree.parent, ignore_errors=True)
    meta['seconds'] = time.monotonic() - started
    meta['partial'] = bool(not_mutated)
    meta['not_mutated'] = not_mutated
    meta['out'] = str(out)
    if failure:
        return 5, dict(meta, verdict='outillage', reason=failure), results, lines
    if not results:
        if not_mutated:
            return 5, dict(meta, verdict='outillage', reason='borne de durée atteinte avant tout résultat'), {}, {}
        return 5, dict(meta, verdict='outillage', reason='aucun mutant produit sur les fichiers visés'), {}, {}
    return 0, dict(meta, verdict='measured'), results, lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    for name in ('scope', 'run'):
        p = sub.add_parser(name)
        p.add_argument('--task', default='-')
        p.add_argument('--repo-path', default=str(REPO))
        p.add_argument('--base', default='origin/develop')
        p.add_argument('--ref', default='HEAD')
        p.add_argument('--files', nargs='*', help='fichiers imposés (chemins relatifs au dépôt), au lieu du diff')
    run = sub.choices['run']
    run.add_argument('--task-file', help='task file où écrire le ## Mutation log')
    run.add_argument('--budget-min', type=float, default=DEFAULT_BUDGET_MIN)
    run.add_argument('--stryker', help='chemin de dotnet-stryker (sinon PATH, puis ~/.dotnet/tools)')
    run.add_argument('--no-ignore', action='store_true', help='ne pas filtrer les appels de journalisation')
    run.add_argument('--out', help='dossier des rapports Stryker (sinon un dossier temporaire)')
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='replace')  # console cp1252 sous Windows : jamais d'arrêt sur un caractère
    if args.cmd == 'scope':
        repo = Path(args.repo_path).resolve()
        files = select(args.files) if args.files else scope(repo, args.base, args.ref)
        for prefix, paths in group(files).items():
            print(f'{Path(PROJECTS[prefix][1]).stem}: ' + ' '.join(paths))
        return 0 if files else 3
    stop_on_signal()
    try:
        code, meta, results, lines = mutate(args)
    except Exception as error:  # noqa: BLE001 — tout échec imprévu reste une mesure manquante, jamais un blocage
        code, results, lines = 5, {}, {}
        meta = {'verdict': 'outillage', 'reason': f'erreur inattendue de l\'outil : {describe(error)}'}
    section = render(meta, results, lines)
    print(section)
    if meta.get('out'):
        print(f'Rapports Stryker : {meta["out"]}')
    if args.task_file:
        update_task_file(Path(args.task_file), section)
    return code


if __name__ == '__main__':
    sys.exit(main())
