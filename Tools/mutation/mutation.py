#!/usr/bin/env python
"""Mutation du code nouveau d'api-mail : ce que les tests vérifient vraiment (task-592, task-602).

Stryker.NET introduit de petites erreurs (une condition inversée, une instruction retirée, une
constante changée) dans les méthodes de production que la task a modifiées, puis rejoue les tests
unitaires. Un mutant tué a fait échouer au moins un test ; un mutant survivant montre un
comportement que les tests joués ne vérifient pas. L'étape `/mutation` (après `/sonar`) est une mesure, jamais
un blocage.

    python Tools/mutation/mutation.py scope --task task-592
    python Tools/mutation/mutation.py run --task task-592 --task-file tasks/wip-task-592_….md

Rien n'est modifié dans le clone d'api-mail : la mutation tourne dans une copie `git worktree`
jetable, détachée sur la révision voulue, où le seul projet de tests muté passe de
`xunit.v3.mtp-off` (moteur VSTest, sous lequel Stryker rend un faux 0 %) à `xunit.v3` (moteur
Microsoft Testing Platform, runner `mtp` de Stryker). La copie est toujours supprimée.

Codes de sortie de `run` (aucun ne bloque la chaîne) :
  0  mesuré (complet, partiel à la borne de durée, ou incomplet : un projet sans score) ;
  3  rien à muter (aucun fichier de production modifié, aucun mutant jouable, aucune classe de tests liée) ;
  4  outillage absent (Stryker introuvable ou d'une autre version) ;
  5  outillage en échec, aucun score (faux zéro, capture ratée ou Stryker en erreur sur chaque projet,
     ou borne atteinte avant tout résultat).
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
# L'ordre est celui de la mutation (task-602) : le code métier d'abord, le moins cher en tête ;
# les contrôleurs, que la règle 1b fait prouver par l'intégration, attendent quand la borne tombe.
PROJECTS = {
    'src/Domain/': ('mss.mail.domain.csproj',
                    'tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj'),
    'src/Application/': ('mss.mail.application.csproj',
                         'tests/mss.mail.application.tests/mss.mail.application.tests.csproj'),
    'src/Infrastructure/': ('mss.mail.infrastructure.csproj',
                            'tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj'),
    'src/Api/': ('mss.mail.api.csproj',
                 'tests/mss.mail.api.tests/mss.mail.api.tests.csproj'),
}

# Projets dont la suite entière vide la borne : Stryker y capture la couverture en jouant chaque test
# un par un. Pour eux, seules les classes de tests liées aux fichiers mutés sont jouées (mesures : README).
RELATED_TESTS_ONLY = ('src/Application/',)

# Bruit : appels de journalisation (LogInformation, LogDebug…, et les aides Log* d'api-mail).
# Supprimer un message de journal ne change aucun comportement vérifiable.
IGNORE_METHODS = ['Log*', 'BeginScope']

DETECTED = ('Killed', 'Timeout')
UNDETECTED = ('Survived', 'NoCoverage')
# Un seul moteur en panne laisse survivre tous les mutants ; un ou deux survivants sont un résultat.
FALSE_ZERO_MIN = 5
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
    return {line for start, count in hunks(diff) for line in range(start, start + count)}


def hunks(diff: str) -> list[tuple[int, int]]:
    """(première ligne, nombre de lignes) de chaque bloc du nouveau fichier."""
    return [(int(h.group(1)), int(h.group(2) or 1)) for h in HUNK.finditer(diff)]


# Le début d'un membre C#, pour `git diff -W`. Le découpage `csharp` intégré à git change d'une version à
# l'autre : le 2.43 des VM rendait un fichier entier là où le 2.55 du poste rendait la méthode.
# Vraies tabulations, pas la séquence « barre oblique inverse, t » : git la lirait comme ces deux caractères.
MEMBER = '^[ \t]*((public|private|protected|internal)[ \t].*)$'


def renames(repo: Path, base: str, ref: str) -> dict[str, str]:
    """Nouveau chemin → ancien chemin, pour les fichiers renommés par le correctif."""
    out = git(repo, 'diff', '-M', '--name-status', '--diff-filter=R', f'{base}...{ref}', '--', 'src')
    return {new: old for _, old, new in (line.split('\t') for line in out.splitlines() if line.strip())}


def file_diff(repo: Path, base: str, ref: str, path: str, old: str | None, *options: str) -> str:
    """Le diff d'un fichier. Un fichier renommé se compare à son ancien chemin, sinon il passerait pour nouveau."""
    config, flags = [o for o in options if o.startswith('core.') or o.startswith('diff.')], \
        [o for o in options if o.startswith('-')]
    return git(repo, *(part for c in config for part in ('-c', c)), 'diff', '-M', '-U0', *flags,
               f'{base}...{ref}', '--', *([old] if old else []), path)


def touched_members(repo: Path, base: str, ref: str, path: str, attributes: Path,
                    old: str | None = None) -> list[tuple[int, int]] | None:
    """Lignes (première, dernière) des méthodes que le correctif touche (`git diff -W`). Liste vide : le
    correctif n'a fait que retirer des membres, rien à muter. None : fichier hors du diff, muté en entier."""
    attributes.write_text('*.cs diff=forgecs\n', encoding='utf-8')
    diff = file_diff(repo, base, ref, path, old, f'core.attributesFile={attributes}',
                     f'diff.forgecs.xfuncname={MEMBER}', '-W')
    if not diff.strip():
        return None
    return [(start, start + count - 1) for start, count in hunks(diff) if count]


def target(path: str, source: str, members: list[tuple[int, int]] | None) -> str:
    """La cible `--mutate` : `fichier.cs{120..480}{900..960}`, en positions de caractères (UTF-16, comme .NET)."""
    lines = re.findall(r'[^\n]*\n|[^\n]+', source)  # les lignes de git : « \n » seul, pas celles de splitlines
    at = [0]
    for line in lines:
        at.append(at[-1] + len(line.encode('utf-16-le')) // 2)
    return path + ''.join(f'{{{at[first - 1]}..{at[min(last, len(lines))]}}}' for first, last in members or [])


def group(files: list[str]) -> dict[str, list[str]]:
    """Fichiers par projet, dans l'ordre de `PROJECTS`."""
    groups: dict[str, list[str]] = {prefix: [] for prefix in PROJECTS}
    for path in files:
        groups[project_of(path)].append(path)
    return {prefix: paths for prefix, paths in groups.items() if paths}


TYPE = re.compile(r'\b(?:class|record|struct|interface|enum)\s+(?:class\s+|struct\s+)?([A-Z]\w*)')
CLASS = re.compile(r'\bclass\s+(\w+)')


def read_all(folder: Path) -> dict[Path, str]:
    return {p: p.read_text(encoding='utf-8-sig', errors='replace') for p in sorted(folder.rglob('*.cs'))
            if not {'obj', 'bin'} & set(p.relative_to(folder).parts)}


def types_of(path: str, text: str) -> set[str]:
    """Les types qu'un fichier déclare, et celui que son nom annonce, interface `I…` comprise."""
    names = set(TYPE.findall(text)) | {Path(path).name.split('.')[0]}
    return names | {'I' + n for n in names}


def citing(texts: dict[Path, str], names: set[str]) -> list[Path]:
    word = re.compile(r'\b(?:' + '|'.join(map(re.escape, sorted(names))) + r')\b')
    return [path for path, text in texts.items() if word.search(text)]


def related_tests(root: Path, prefix: str, test_csproj: str, files: list[str]) -> tuple[list[str], list[str]]:
    """Classes de tests qui citent un type des fichiers mutés ; à défaut, un type du code de production
    qui l'appelle directement. Rend (classes, fichiers qu'aucune classe n'atteint)."""
    tests, production = read_all((root / test_csproj).parent), read_all(root / prefix)
    classes: set[str] = set()
    unreached = []
    for path in files:
        names = types_of(path, production.get(root / path, ''))
        found = citing(tests, names)
        if not found:
            callers = [p for p in citing(production, names) if p != root / path]
            names = set().union(*(types_of(p.name, production[p]) for p in callers)) if callers else set()
            found = citing(tests, names) if names else []
        played = {c for p in found for c in CLASS.findall(tests[p])}
        classes |= played
        if not played:
            unreached.append(path)
    return sorted(classes), unreached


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


# Un champ statique qui porte une expression LINQ (projection d'entité). Stryker réécrit l'expression en conditionnelle,
# même hors du correctif : un code qui la relit et la convertit (`(MemberInitExpression)projection.Body`) lève alors
# dans l'initialiseur, et toute la classe devient inutilisable (task-620 : 44 tests de `MailRepository` cassés).
EXPRESSION_FIELD = re.compile(
    r'^([ \t]*)((?:(?:private|internal|public|protected)[ \t]+)*(?:static[ \t]+readonly|readonly[ \t]+static)[ \t]+'
    r'(?:System\.Linq\.Expressions\.)?Expression<)', re.M)
UNTOUCHED = '/* Stryker disable once all */ '


def protect_expressions(worktree: Path, prefix: str) -> int:
    """Dans la copie seulement, dit à Stryker de laisser intacts les champs statiques d'expression du projet. Le marquage
    tient sur la ligne du champ : aucun numéro de ligne ne bouge. Rend le nombre de champs marqués."""
    marked = 0
    for path in sorted((worktree / prefix).rglob('*.cs')):
        source = path.read_bytes().decode('utf-8')  # octets : fins de ligne et BOM gardés
        text, n = EXPRESSION_FIELD.subn(lambda found: found[1] + UNTOUCHED + found[2], source)
        if n:
            path.write_bytes(text.encode('utf-8'))
            marked += n
    return marked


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


def parse_report(report: dict, root: Path,
                 members: dict[str, list[tuple[int, int]] | None] | None = None) -> dict[str, dict]:
    """Par fichier (chemin relatif au dépôt) : comptes par statut, survivants, mutants statiques et
    non compilables.

    Un mutant statique (champ `static` de Stryker : valeur ou champ initialisé une seule fois) ne
    s'active plus après l'initialisation : son verdict change d'un run à l'autre. Il sort des comptes
    et des survivants, et se compte à part. `members` limite chaque fichier à ses lignes mutées : Stryker
    marque « non compilable » avant d'appliquer ce filtre."""
    results: dict[str, dict] = {}
    for name, entry in report.get('files', {}).items():
        path = relative(name, root)
        spans = (members or {}).get(path)
        mutants = [mu for mu in entry.get('mutants', [])
                   if not spans or any(first <= ((mu.get('location') or {}).get('start') or {}).get('line', 0) <= last
                                       for first, last in spans)]
        if not any(m.get('status') != 'Ignored' for m in mutants):
            continue
        source = entry.get('source', '')
        counts: dict[str, int] = {}
        survivors = []
        static = 0
        for mutant in mutants:
            status = mutant.get('status', '?')
            if mutant.get('static') and status in DETECTED + UNDETECTED:
                static += 1
                continue
            counts[status] = counts.get(status, 0) + 1
            if status in UNDETECTED:
                location = mutant.get('location') or {}
                survivors.append({'line': (location.get('start') or {}).get('line', 0), 'status': status,
                                  'mutator': mutant.get('mutatorName', '?'),
                                  'original': snippet(source, location),
                                  'replacement': mutant.get('replacement', '')})
        results[path] = {'counts': counts, 'static': static,
                         'uncompiled': counts.get('CompileError', 0),
                         'unjudged': counts.get('Pending', 0),
                         'survivors': sorted(survivors, key=lambda s: s['line'])}
    return results


def false_zero(log: str, results: dict[str, dict]) -> str | None:
    """Raison pour laquelle le score n'est pas crédible, ou None."""
    if COVERAGE_FAILED in log.lower():
        return 'Stryker signale l\'échec de la capture de couverture (« test coverage capture failed »)'
    # Un mutant statique tué ne prouve rien : il l'est aussi quand l'instrumentation casse les tests (task-620).
    killed = sum(r['counts'].get(s, 0) for r in results.values() for s in DETECTED)
    survived = sum(r['counts'].get('Survived', 0) for r in results.values())
    if results and killed == 0 and survived >= FALSE_ZERO_MIN:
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


def launch(args: list[str], cwd: Path, log_path: Path, timeout: float, env: dict | None = None,
           running: set | None = None) -> int | None:
    """Lance une commande bornée ; rend son code, ou None si la borne est atteinte. Quoi qu'il arrive
    (borne, exception, signal), la commande et ses descendants sont arrêtés avant de rendre la main.
    `running` : les processus en cours, pour qu'un autre fil puisse les arrêter."""
    with open(log_path, 'w', encoding='utf-8', errors='replace') as log:
        kwargs = {'start_new_session': True} if os.name != 'nt' else \
            {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP}
        process = subprocess.Popen(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, env=env, **kwargs)
        if running is not None:
            running.add(process)
        try:
            return process.wait(timeout=max(timeout, 1))
        except subprocess.TimeoutExpired:
            return None
        finally:
            kill_tree(process)
            if running is not None:
                running.discard(process)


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


def per_file(results: dict[str, dict], key: str) -> str:
    """« `fichier` (n), … » pour les fichiers dont le compte `key` n'est pas nul."""
    return ', '.join(f'`{path}` ({results[path][key]})' for path in sorted(results) if results[path].get(key))


def unreached_note(meta: dict) -> list[str]:
    if not meta.get('unreached'):
        return []
    return ['Non mutés, faute de classe de tests liée dans le projet de tests de leur couche : '
            + ', '.join(f'`{f}`' for f in meta['unreached']) + '.', '']


def target_note(meta: dict) -> list[str]:
    """Fichiers visés et SHA, pour un log sans table de scores."""
    out = []
    if meta.get('files'):
        out += ['Fichiers visés : ' + ', '.join(f'`{f}`' for f in meta['files']) + '.', '']
        if meta.get('sha'):
            out += [f'SHA muté : `{meta["sha"][:8]}` (base `{meta["base"]}`).', '']
    return out


def unjudged_note(results: dict[str, dict]) -> list[str]:
    """`Pending` : Stryker a échoué à jouer ces mutants (« not fully tested »). Les taire ferait lire un 100 % pour complet
    (task-645 : 66 mutants sur 390)."""
    unjudged = per_file(results, 'unjudged')
    return [f'Mutants non jugés, échec de Stryker : {unjudged}. Le score ne porte que sur les autres.', ''] if unjudged else []


def static_note(results: dict[str, dict]) -> list[str]:
    static = per_file(results, 'static')
    return [f'Mutants statiques, hors score (verdict instable) : {static}.', ''] if static else []


def render(meta: dict, results: dict[str, dict], lines: dict[str, set[int]]) -> str:
    """Le `## Mutation log` du task file."""
    out = ['## Mutation log', '']
    verdict = meta['verdict']
    if verdict == 'skipped':
        out += [f'**Mutation : sautée** — {meta["reason"]}.', '', *target_note(meta), *unreached_note(meta),
                *static_note(results)]
        if per_file(results, 'uncompiled'):
            out += [f'Mutants non compilables, donc jamais joués : {per_file(results, "uncompiled")}.', '']
        return '\n'.join(out)
    if verdict in ('absent', 'outillage'):
        label = 'outillage absent' if verdict == 'absent' else 'outillage en échec, aucun score'
        out += [f'**Mutation : {label}** — {meta["reason"]}. Non bloquant : la chaîne continue.', '']
        out += target_note(meta)
        if meta.get('not_mutated'):
            out += ['Non mutés (borne de durée) : ' + ', '.join(f'`{f}`' for f in meta['not_mutated']) + '.', '']
        if per_file(results, 'uncompiled'):
            out += [f'Mutants non compilables, déjà connus : {per_file(results, "uncompiled")}.', '']
        return '\n'.join(out)
    totals: dict[str, int] = {}
    for result in results.values():
        for status, n in result['counts'].items():
            totals[status] = totals.get(status, 0) + n
    head = f'**Mutation : {fmt(score(totals))}**'
    gaps = (['partiel : borne de durée atteinte'] if meta.get('partial') else []) \
        + (['incomplet : un projet au moins est sans score'] if meta.get('failures') else [])
    if gaps:
        head += f' ({" ; ".join(gaps)})'
    classes = meta.get('classes', {})
    played = [f'`{p}` ' + (f'(en partie : {classes[p]} classe{"s" if classes[p] > 1 else ""} de tests liées aux '
                           'fichiers mutés ; un test d\'une autre classe peut voir un survivant)'
                           if p in classes else '(entier)')
              for p in meta['test_projects']]
    out += [head + ' — indicateur, non bloquant.', '',
            f'- Stryker.NET {meta["version"]}, runner `mtp`, SHA muté `{meta["sha"][:8]}` (base `{meta["base"]}`)',
            f'- Projets de tests : {", ".join(played) or "aucun"}. Tests d\'intégration non joués',
            '- Code muté : les méthodes que le correctif touche, pas le reste des fichiers'
            + (f' ; en entier, car hors du diff : {", ".join(f"`{f}`" for f in meta["whole"])}' if meta.get('whole') else ''),
            f'- Filtre du bruit : {meta["ignore"]}',
            f'- Durée : {meta["seconds"]:.0f} s'
            + (f' ; copies jetables d\'un run tué retirées : {len(meta["stale"])}' if meta.get('stale') else ''), '',
            '| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |',
            '|---|---|---|---|---|---|']
    on_changed: list[tuple[str, dict]] = []
    others = 0
    scored = [path for path in sorted(results) if score(results[path]['counts']) is not None]
    for path in scored:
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
    for tests, (reason, paths) in meta.get('failures', {}).items():
        out += [f'Sans score, `{tests}` : {reason}. Fichiers : ' + ', '.join(f'`{f}`' for f in paths) + '.', '']
    out += unreached_note(meta)
    weak = [f for f in scored if score(results[f]['counts']) == 0
            and sum(results[f]['counts'].get(s, 0) for s in UNDETECTED) < FALSE_ZERO_MIN]
    if weak:
        out += ['Score nul sur peu de mutants, à lire avec prudence : ' + ', '.join(f'`{f}`' for f in weak) + '.', '']
    told = {*scored, *meta.get('not_mutated', []), *meta.get('unreached', []),
            *(f for _, paths in meta.get('failures', {}).values() for f in paths)}
    silent = [f for f in meta.get('files', []) if f not in told]
    if silent:
        out += ['Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : '
                + ', '.join(f'`{f}`' for f in silent) + '.', '']
    if per_file(results, 'uncompiled'):
        out += ['Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : '
                + per_file(results, 'uncompiled') + '.', '']
    out += unjudged_note(results)
    out += static_note(results)
    if on_changed:
        seen_by = ', '.join(f'`{p}`' for p in meta['test_projects'])
        out += ['### Survivants sur les lignes modifiées', '',
                f'Changements non vus par {seen_by}, chacun joué contre le seul projet de tests de sa couche. '
                'Un test d\'intégration peut les voir : il n\'est pas joué ici.',
                '',
                '| Site | Statut | Mutateur | Avant → après |', '|---|---|---|---|']
        for path, s in on_changed[:MAX_SURVIVORS]:
            out.append(f'| `{path}:{s["line"]}` | {s["status"]} | {s["mutator"]} '
                       f'| `{change(s.get("original", ""), s["replacement"])}` |')
        if len(on_changed) > MAX_SURVIVORS:
            out.append(f'| … | {len(on_changed) - MAX_SURVIVORS} de plus | | |')
        out.append('')
    else:
        out += ['Aucun survivant sur les lignes modifiées.', '']
    out += [f'Autres survivants (reste des méthodes touchées) : {others}.', '']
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


def mutate_project(args: argparse.Namespace, meta: dict, stryker: str, worktree: Path, out: Path, prefix: str,
                   paths: list[str], members: dict, deadline: float) -> tuple[str | None, dict[str, dict] | None]:
    """Mute les fichiers d'un projet. Rend (raison de l'absence de score ou None, résultats) ; résultats None :
    borne atteinte. Le projet de tests n'est inscrit comme joué qu'une fois son rapport lu."""
    project, test_csproj = PROJECTS[prefix]
    tests = Path(test_csproj).stem
    if switch_to_mtp(worktree, test_csproj) is None:
        return 'projet de tests non basculé, ni xunit.v3.mtp-off ni xunit.v3', {}
    protect_expressions(worktree, prefix)
    options: dict = {'ignore-methods': [] if args.no_ignore else IGNORE_METHODS}
    classes: list[str] = []
    if prefix in RELATED_TESTS_ONLY:
        classes, unreached = related_tests(worktree, prefix, test_csproj, paths)
        meta['unreached'] += unreached
        paths = [path for path in paths if path not in unreached]
        if not paths:
            return None, {}
        options['test-case-filter'] = '|'.join(f'FullyQualifiedName~{c}' for c in classes)
    config = out / f'{tests}.config.json'
    config.write_text(json.dumps({'stryker-config': options}, indent=2), encoding='utf-8')
    targets = [target(path, (worktree / path).read_bytes().decode('utf-8-sig'), members[path]) for path in paths]
    run_out = out / tests
    code, log = run_stryker(stryker, (worktree / test_csproj).parent, project, targets, prefix, run_out, config,
                            deadline - time.monotonic())
    if code is None:
        return None, None
    report = find_report(run_out)
    if code != 0 or report is None:
        return f'Stryker en erreur (code {code})', {}
    parsed = parse_report(json.loads(report.read_text(encoding='utf-8')), worktree, members)
    found = {path: result for path, result in parsed.items() if path in paths}  # Stryker en rend d'autres
    reason = false_zero(log, found)  # par projet de tests : le piège vient du runner
    if reason is None and any(score(r['counts']) is not None for r in found.values()):
        meta['test_projects'].append(tests)
        if classes:
            meta['classes'][tests] = len(classes)
    return reason, found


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
    out = Path(args.out or tempfile.mkdtemp(prefix='forge-mutation-')).resolve()
    out.mkdir(parents=True, exist_ok=True)
    worktree = Path(tempfile.mkdtemp(prefix='forge-mutation-wt-')) / 'api-mail'
    deadline = time.monotonic() + args.budget_min * 60
    started = time.monotonic()
    results: dict[str, dict] = {}
    lines: dict[str, set[int]] = {}
    not_mutated: list[str] = []
    failure = None
    meta.update(classes={}, unreached=[], failures={}, whole=[])
    try:
        old = renames(repo, args.base, sha)
        lines = {f: changed_lines(file_diff(repo, args.base, sha, f, old.get(f))) for f in files}
        members = {f: touched_members(repo, args.base, sha, f, out / 'attributes', old.get(f)) for f in files}
        meta['whole'] = [f for f in files if members[f] is None]
        git(repo, 'worktree', 'add', '--detach', str(worktree), sha)
        for prefix, paths in group([f for f in files if members[f] != []]).items():
            tests = Path(PROJECTS[prefix][1]).stem
            if deadline - time.monotonic() <= 0:
                not_mutated += paths
                continue
            try:
                reason, found = mutate_project(args, meta, stryker, worktree, out, prefix, paths, members, deadline)
            except (OSError, RuntimeError, ValueError, KeyError) as error:
                reason, found = f'préparation ou lecture en échec : {describe(error)}', {}
            if found is None:
                not_mutated += [f for f in paths if f not in meta['unreached']]
                continue
            if reason:  # le projet n'a pas de score ; les autres gardent le leur
                meta['failures'][tests] = (reason, [f for f in paths if f not in meta['unreached']])
                found = {f: dict(e, counts={}, survivors=[], static=0) for f, e in found.items()}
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
    if all(score(r['counts']) is None for r in results.values()):
        if meta['failures']:
            reason = ' ; '.join(f'`{tests}` : {why}' for tests, (why, _) in meta['failures'].items())
            return 5, dict(meta, verdict='outillage', reason=reason), results, lines
        if not_mutated:
            return 5, dict(meta, verdict='outillage', reason='borne de durée atteinte avant tout résultat'), \
                results, lines
        reason = ('aucune classe de tests unitaires liée aux fichiers modifiés'
                  if meta['unreached'] and set(meta['unreached']) >= {f for f in files if members[f] != []}
                  else 'aucun mutant jouable dans les méthodes modifiées')
        return 3, dict(meta, verdict='skipped', reason=reason), results, lines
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
