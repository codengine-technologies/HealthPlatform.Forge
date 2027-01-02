"""Tests de Tools/mutation/mutation.py (task-592).

    python -m unittest Tools/mutation/test_mutation.py
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mutation as m  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / 'fixtures'


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding='utf-8'))


def sh(repo: Path, *args: str) -> str:
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, text=True).stdout


def remove(path: Path) -> None:
    """Supprime un dossier de test, objets git en lecture seule compris (Windows), sans rien laisser dans %TEMP%."""
    def writable(func, target, _exc):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    for _ in range(5):
        shutil.rmtree(path, onexc=writable) if path.exists() else None
        if not path.exists():
            return
        time.sleep(0.5)  # un processus tout juste tué peut tenir un fichier une fraction de seconde
    raise AssertionError(f'dossier de test non supprimé : {path}')


class TempRepo(unittest.TestCase):
    """Un dépôt git jetable qui imite la forme d'api-mail."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='test-mutation-'))
        self.repo = self.dir / 'repo'
        self.repo.mkdir()
        sh(self.repo, 'init', '-q', '-b', 'develop')
        sh(self.repo, 'config', 'user.email', 't@example.invalid')
        sh(self.repo, 'config', 'user.name', 'test')
        self.write('Directory.Packages.props', '<Project>\n  <ItemGroup>\n'
                   '    <PackageVersion Include="xunit.v3.mtp-off" Version="4.0.2" />\n  </ItemGroup>\n</Project>\n')
        self.write('tests/mss.mail.application.tests/mss.mail.application.tests.csproj',
                   '<Project>\n  <ItemGroup>\n    <PackageReference Include="xunit.v3.mtp-off" />\n'
                   '  </ItemGroup>\n</Project>\n')
        self.write('src/Application/Services/A.cs', 'line1\nline2\nline3\nline4\n')
        self.write('src/Application/Services/Unchanged.cs', 'x\n')
        self.write('tests/mss.mail.application.tests/ATests.cs', 'class ATests { A a; }\n')
        self.commit('base')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()

    def tearDown(self):
        remove(self.dir)

    def write(self, rel: str, text: str) -> None:
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def commit(self, message: str) -> None:
        sh(self.repo, 'add', '-A')
        sh(self.repo, 'commit', '-q', '-m', message)


class ScopeTests(TempRepo):
    def test_scope_keeps_modified_production_files_only(self):
        self.write('src/Application/Services/A.cs', 'line1\nCHANGED\nline3\nline4\nadded\n')
        self.write('src/Application/Services/New.cs', 'new\n')
        self.write('src/Infrastructure/Migrations/M1.cs', 'm\n')
        self.write('src/Api/Program.cs', 'p\n')
        self.write('src/Api/Thing.Designer.cs', 'd\n')
        self.write('src/AppHost/Host.cs', 'h\n')
        self.write('src/Domain/Model.g.cs', 'g\n')
        self.write('tests/mss.mail.application.tests/ATests.cs', 't\n')
        self.write('src/Application/readme.md', 'r\n')
        self.commit('task')
        self.assertEqual(sorted(m.scope(self.repo, self.base, 'HEAD')),
                         ['src/Application/Services/A.cs', 'src/Application/Services/New.cs'])

    def test_deleted_file_is_not_in_scope(self):
        (self.repo / 'src/Application/Services/Unchanged.cs').unlink()
        self.commit('delete')
        self.assertEqual(m.scope(self.repo, self.base, 'HEAD'), [])

    def test_changed_lines_come_from_the_hunks(self):
        self.write('src/Application/Services/A.cs', 'line1\nCHANGED\nline3\nline4\nadded\nadded2\n')
        self.commit('task')
        diff = sh(self.repo, 'diff', '-U0', f'{self.base}...HEAD', '--', 'src/Application/Services/A.cs')
        self.assertEqual(m.changed_lines(diff), {2, 5, 6})

    def test_pure_deletion_hunk_adds_no_line(self):
        self.assertEqual(m.changed_lines('@@ -3,2 +2,0 @@\n-a\n-b\n'), set())


class ProjectTests(unittest.TestCase):
    def test_each_mutated_project_has_its_unit_test_project(self):
        self.assertEqual(m.PROJECTS['src/Application/'][1],
                         'tests/mss.mail.application.tests/mss.mail.application.tests.csproj')
        self.assertEqual(m.PROJECTS['src/Domain/'][1], 'tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj')
        self.assertEqual(m.PROJECTS['src/Infrastructure/'][1],
                         'tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj')
        self.assertEqual(m.PROJECTS['src/Api/'][1], 'tests/mss.mail.api.tests/mss.mail.api.tests.csproj')
        self.assertNotIn('integration', ' '.join(t for _, t in m.PROJECTS.values()))

    def test_group_by_project(self):
        groups = m.group(['src/Api/C.cs', 'src/Application/A.cs', 'src/Application/B.cs'])
        self.assertEqual(groups, {'src/Api/': ['src/Api/C.cs'],
                                  'src/Application/': ['src/Application/A.cs', 'src/Application/B.cs']})


class SwitchTests(TempRepo):
    def test_switch_moves_only_the_test_project_to_xunit_v3(self):
        csproj = 'tests/mss.mail.application.tests/mss.mail.application.tests.csproj'
        self.assertEqual(m.switch_to_mtp(self.repo, csproj), 'switched')
        self.assertIn('Include="xunit.v3" />', (self.repo / csproj).read_text(encoding='utf-8'))
        props = (self.repo / 'Directory.Packages.props').read_text(encoding='utf-8')
        self.assertIn('<PackageVersion Include="xunit.v3" Version="4.0.2" />', props)
        self.assertIn('xunit.v3.mtp-off', props)
        self.assertEqual(m.switch_to_mtp(self.repo, csproj), 'already')
        self.assertEqual(props, (self.repo / 'Directory.Packages.props').read_text(encoding='utf-8'))

    def test_project_without_xunit_is_not_switched(self):
        self.write('tests/x/x.csproj', '<Project />\n')
        self.assertIsNone(m.switch_to_mtp(self.repo, 'tests/x/x.csproj'))


class ReportTests(unittest.TestCase):
    def test_pilot_report_gives_the_pilot_scores(self):
        results = m.parse_report(load('mtp-essai-2026-12-22.json'), Path('.'))
        scores = {Path(p).name: round(m.score(r['counts']), 1) for p, r in results.items()}
        self.assertEqual(scores, {'ImapMoveHelper.cs': 61.9, 'EmailFlagService.cs': 71.7,
                                  'PendingActionService.cs': 68.2})
        totals: dict = {}
        for r in results.values():
            for k, v in r['counts'].items():
                totals[k] = totals.get(k, 0) + v
        self.assertEqual(round(m.score(totals), 2), 68.47)
        self.assertIsNone(m.false_zero('All mutants have been tested', results))

    def test_vstest_false_zero_is_not_a_score(self):
        """Vu rouge : sortie réelle du premier essai (VSTest, 0 tué sur 203)."""
        results = m.parse_report(load('vstest-faux-zero.json'), Path('.'))
        log = (FIXTURES / 'vstest-faux-zero.log').read_text(encoding='utf-8')
        self.assertIn('capture', m.false_zero(log, results))
        self.assertIn('faux zéro', m.false_zero('', results))

    def test_a_few_survivors_alone_are_a_result_not_a_false_zero(self):
        """Une méthode de deux lignes peut n'avoir qu'un mutant, et il peut survivre pour de bon."""
        self.assertIsNone(m.false_zero('', {'src/A.cs': {'counts': {'Survived': 2}}}))
        self.assertIsNotNone(m.false_zero('', {'src/A.cs': {'counts': {'Survived': 5}}}))

    def test_no_coverage_counts_as_undetected(self):
        self.assertEqual(m.score({'Killed': 1, 'NoCoverage': 1, 'CompileError': 5, 'Ignored': 9}), 50.0)
        self.assertIsNone(m.score({'Ignored': 3}))


class SnippetTests(unittest.TestCase):
    def test_original_text_comes_from_the_source(self):
        source = 'class A {\n  bool B() => x == y;\n}\n'
        loc = {'start': {'line': 2, 'column': 15}, 'end': {'line': 2, 'column': 21}}
        self.assertEqual(m.snippet(source, loc), 'x == y')
        multi = {'start': {'line': 1, 'column': 9}, 'end': {'line': 3, 'column': 2}}
        self.assertEqual(m.snippet(source, multi), '{ bool B() => x == y; }')
        self.assertEqual(m.snippet('', loc), '')

    @unittest.skipUnless(os.name == 'nt', 'lecteurs distincts : Windows seulement')
    def test_path_on_another_drive_is_kept_as_is(self):
        self.assertEqual(m.relative('C:\\x\\A.cs', Path('D:/repo')), 'C:/x/A.cs')
        self.assertEqual(m.relative('D:\\repo\\src\\A.cs', Path('D:/repo')), 'src/A.cs')

    def test_long_change_keeps_the_difference_visible(self):
        start = 'await pendingActionRepository.CancelInFlightAsync(id, token) '
        text = m.change(start + '> 0', start + '>= 0')
        self.assertIn('> 0', text)
        self.assertIn('>= 0', text)
        self.assertEqual(m.change('true', 'false'), 'true` → `false')

    def test_survivor_without_location_does_not_break_the_report(self):
        report = {'files': {'src/A.cs': {'mutants': [{'status': 'Survived', 'mutatorName': 'x'}]}}}
        self.assertEqual(m.parse_report(report, Path('.'))['src/A.cs']['survivors'][0]['line'], 0)


def alive(pid: int) -> bool:
    if os.name == 'nt':
        out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout
        return str(pid) in out
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def survives(pid: int) -> bool:
    """Encore là après 2 s ? Sous Linux, un orphelin tué reste « zombie » environ 1 ms, et `alive` le compte.
    Le descendant de SLEEPER dort 120 s : un oublié est bien vu."""
    end = time.monotonic() + 2
    while alive(pid):
        if time.monotonic() > end:
            return True
        time.sleep(0.05)
    return False


# Un « Stryker » qui lance un descendant et dort : le descendant écrit son pid.
SLEEPER = '''import subprocess, sys, time
child = subprocess.Popen([sys.executable, "-c", "import os, sys, time; open(sys.argv[1], 'w').write(str(os.getpid())); time.sleep(120)", sys.argv[1]])
time.sleep(120)
'''


class LaunchTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='test-mutation-launch-'))
        self.pidfile = self.dir / 'child.pid'
        self.args = [sys.executable, '-c', SLEEPER, str(self.pidfile)]

    def tearDown(self):
        remove(self.dir)

    def child(self) -> int:
        for _ in range(100):
            if self.pidfile.exists() and self.pidfile.read_text().strip():
                return int(self.pidfile.read_text())
            time.sleep(0.1)
        self.fail('le descendant n\'a pas démarré')

    def test_budget_stops_the_command_and_its_descendants(self):
        started = time.monotonic()
        self.assertIsNone(m.launch(self.args, self.dir, self.dir / 'log', 3))
        self.assertLess(time.monotonic() - started, 60)
        self.assertFalse(survives(self.child()))

    def test_interrupted_wait_still_stops_the_descendants(self):
        real_wait = subprocess.Popen.wait
        calls = []

        def wait(process, timeout=None):
            if not calls:
                calls.append(1)
                self.child()
                raise SystemExit(143)  # ce que lève le gestionnaire de SIGTERM pendant l'attente
            return real_wait(process, timeout)

        with mock.patch.object(subprocess.Popen, 'wait', wait):
            with self.assertRaises(SystemExit):
                m.launch(self.args, self.dir, self.dir / 'log', 60)
        self.assertFalse(survives(self.child()))

    @unittest.skipIf(os.name == 'nt', 'SIGTERM sous Windows termine le processus sans gestionnaire')
    def test_sigterm_becomes_systemexit(self):
        previous = signal.getsignal(signal.SIGTERM)
        try:
            m.stop_on_signal()
            with self.assertRaises(SystemExit):
                os.kill(os.getpid(), signal.SIGTERM)
                time.sleep(1)
        finally:
            signal.signal(signal.SIGTERM, previous)


class RenderTests(unittest.TestCase):
    def results(self):
        survivors = [{'line': n, 'status': 'Survived', 'mutator': 'Boolean mutation', 'replacement': 'false',
                      'original': 'isRead'}
                     for n in (10, 11, 50)]
        return {'src/Application/A.cs': {'counts': {'Killed': 7, 'Survived': 3}, 'survivors': survivors}}

    def meta(self, **extra):
        return dict({'verdict': 'measured', 'version': '5.2.0', 'sha': 'abcdef1234', 'base': 'origin/develop',
                     'test_projects': ['mss.mail.application.tests'], 'ignore': '`Log*`', 'seconds': 12.0},
                    **extra)

    def test_survivors_are_split_by_the_hunks(self):
        text = m.render(self.meta(), self.results(), {'src/Application/A.cs': {10, 11}})
        self.assertIn('**Mutation : 70,0 %**', text)
        self.assertIn('`src/Application/A.cs:10`', text)
        self.assertIn('`src/Application/A.cs:11`', text)
        self.assertNotIn('A.cs:50', text)
        self.assertIn('Autres survivants (reste des méthodes touchées) : 1.', text)
        self.assertIn('Avant → après', text)
        self.assertIn('`isRead` → `false`', text)

    def test_files_without_mutant_are_named(self):
        text = m.render(self.meta(files=['src/Application/A.cs', 'src/Application/Empty.cs']), self.results(), {})
        self.assertIn('Sans mutant', text)
        self.assertIn('`src/Application/Empty.cs`', text)

    def test_survivor_list_is_capped(self):
        survivors = [{'line': n, 'status': 'Survived', 'mutator': 'x', 'replacement': 'y'} for n in range(1, 41)]
        text = m.render(self.meta(), {'src/A.cs': {'counts': {'Survived': 40}, 'survivors': survivors}},
                        {'src/A.cs': set(range(1, 41))})
        self.assertEqual(text.count('`src/A.cs:'), m.MAX_SURVIVORS)
        self.assertIn('10 de plus', text)

    def test_partial_run_names_the_files_not_mutated(self):
        text = m.render(self.meta(partial=True, not_mutated=['src/Api/B.cs']), self.results(), {})
        self.assertIn('partiel', text)
        self.assertIn('`src/Api/B.cs`', text)

    def test_outillage_has_no_score(self):
        text = m.render({'verdict': 'outillage', 'reason': 'faux zéro', 'files': ['src/A.cs']}, {}, {})
        self.assertIn('outillage en échec, aucun score', text)
        self.assertNotIn('%', text)


class TaskFileTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='test-mutation-tf-'))
        self.file = self.dir / 'wip-task-1.md'

    def tearDown(self):
        remove(self.dir)

    def test_section_inserted_before_timings_then_replaced_keeping_crlf(self):
        self.file.write_bytes(b'# t\r\n\r\n## Sonar log\r\nx\r\n\r\n## Timings\r\n| a |\r\n')
        m.update_task_file(self.file, '## Mutation log\n\nfirst\n')
        m.update_task_file(self.file, '## Mutation log\n\nsecond\n')
        raw = self.file.read_bytes().decode('utf-8')
        self.assertEqual(raw.count('## Mutation log'), 1)
        self.assertIn('second', raw)
        self.assertNotIn('first', raw)
        self.assertLess(raw.index('## Mutation log'), raw.index('## Timings'))
        self.assertNotIn('\n', raw.replace('\r\n', ''))


class RunTests(TempRepo):
    def args(self, **extra):
        values = dict(repo_path=str(self.repo), base=self.base, ref='HEAD', files=None, stryker=None,
                      no_ignore=False, out=str(self.dir / 'out'), budget_min=5)
        values.update(extra)
        return SimpleNamespace(**values)

    def change(self):
        self.write('src/Application/Services/A.cs', 'line1\nCHANGED\nline3\nline4\n')
        self.commit('task')

    def worktrees(self) -> int:
        return sh(self.repo, 'worktree', 'list').count('\n')

    def test_copy_left_by_a_killed_run_is_removed_first(self):
        stale = Path(tempfile.mkdtemp(prefix=m.WORKTREE_MARK)) / 'api-mail'
        sh(self.repo, 'worktree', 'add', '--detach', str(stale), 'HEAD')
        self.assertEqual(self.worktrees(), 2)
        code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 3)
        self.assertEqual(meta['stale'], [str(stale)])
        self.assertEqual(self.worktrees(), 1)
        self.assertFalse(stale.parent.exists())

    def test_signal_during_stryker_still_removes_the_copy(self):
        self.change()
        seen = []

        def killed(stryker, cwd, *rest):
            seen.append(cwd.parents[1])  # racine de la copie jetable
            raise SystemExit(143)  # ce que lève le gestionnaire de SIGTERM pendant la mesure

        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', side_effect=killed):
            with self.assertRaises(SystemExit):
                m.mutate(self.args())
        self.assertEqual(len(seen), 1)
        self.assertFalse(seen[0].parent.exists())
        self.assertEqual(self.worktrees(), 1)

    def test_unexpected_error_is_tooling_failure_with_a_log(self):
        not_a_repo = self.dir / 'vide'
        not_a_repo.mkdir()
        task_file = self.dir / 'wip-task-1.md'
        task_file.write_text('# t\n\n## Timings\n', encoding='utf-8')
        code = m.main(['run', '--repo-path', str(not_a_repo), '--task-file', str(task_file)])
        self.assertEqual(code, 5)
        log = task_file.read_text(encoding='utf-8')
        self.assertIn('erreur inattendue', log)
        self.assertIn('git worktree list a échoué', log)
        self.assertNotIn(tempfile.gettempdir(), log)

    def test_unswitched_test_project_is_tooling_failure(self):
        self.write('tests/mss.mail.application.tests/mss.mail.application.tests.csproj', '<Project />\n')
        self.change()
        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker') as run:
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 5)
        self.assertIn('non basculé', meta['reason'])
        run.assert_not_called()

    def test_false_zero_is_judged_per_test_project(self):
        self.write('tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj',
                   '<Project>\n  <ItemGroup>\n    <PackageReference Include="xunit.v3.mtp-off" />\n'
                   '  </ItemGroup>\n</Project>\n')
        self.write('src/Domain/D.cs', 'd\n')
        self.commit('domain')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        self.write('src/Application/Services/A.cs', 'line1\nCHANGED\nline3\nline4\n')
        self.write('src/Domain/D.cs', 'D\n')
        self.commit('task')

        def fake(stryker, cwd, project, files, prefix, out, config, timeout):
            out.mkdir(parents=True, exist_ok=True)
            status = 'Killed' if 'application' in project else 'Survived'
            target = str(cwd.parents[1] / files[0].partition('{')[0])
            mutants = [{'mutatorName': 'x', 'status': status,
                        'location': {'start': {'line': 1, 'column': 1}, 'end': {'line': 1, 'column': 2}}}] * 5
            (out / 'mutation-report.json').write_text(json.dumps({'files': {target: {'mutants': mutants}}}),
                                                      encoding='utf-8')
            return 0, 'All mutants have been tested'

        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', side_effect=fake):
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 0, meta)
        self.assertEqual(list(meta['failures']), ['mss.mail.domain.tests'])
        self.assertIn('faux zéro', meta['failures']['mss.mail.domain.tests'][0])

    def test_nothing_to_mutate_is_a_skip(self):
        self.assertEqual(m.mutate(self.args())[0], 3)

    def test_missing_or_wrong_stryker_is_tooling_absent(self):
        self.change()
        with mock.patch.object(m, 'find_stryker', return_value=None):
            self.assertEqual(m.mutate(self.args())[0], 4)
        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value='4.0.0'):
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 4)
        self.assertIn('4.0.0', meta['reason'])

    def test_worktree_removed_when_stryker_fails(self):
        self.change()
        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', return_value=(1, 'boom')):
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 5)
        self.assertIn('erreur', meta['reason'])
        self.assertEqual(self.worktrees(), 1)
        self.assertEqual(sh(self.repo, 'status', '--porcelain'), '')

    def test_budget_reached_is_partial_and_never_a_score_without_results(self):
        self.change()
        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', return_value=(None, '')):
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 5)
        self.assertEqual(meta['not_mutated'], ['src/Application/Services/A.cs'])
        self.assertEqual(self.worktrees(), 1)

    def test_measured_run_reads_the_report_and_switches_the_copy_only(self):
        self.change()
        seen = {}

        def fake(stryker, cwd, project, files, prefix, out, config, timeout):
            seen['csproj'] = (cwd / 'mss.mail.application.tests.csproj').read_text(encoding='utf-8')
            seen['config'] = json.loads(config.read_text(encoding='utf-8'))
            out.mkdir(parents=True, exist_ok=True)
            target = str(cwd.parents[1] / 'src' / 'Application' / 'Services' / 'A.cs')
            report = {'files': {target: {'mutants': [
                {'mutatorName': 'Equality mutation', 'replacement': '!=', 'status': 'Survived',
                 'location': {'start': {'line': 2, 'column': 1}, 'end': {'line': 2, 'column': 3}}},
                {'mutatorName': 'Equality mutation', 'replacement': '==', 'status': 'Killed',
                 'location': {'start': {'line': 3, 'column': 1}, 'end': {'line': 3, 'column': 3}}}]}}}
            (out / 'mutation-report.json').write_text(json.dumps(report), encoding='utf-8')
            return 0, 'All mutants have been tested'

        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', side_effect=fake):
            code, meta, results, lines = m.mutate(self.args())
        self.assertEqual(code, 0, meta)
        self.assertIn('Include="xunit.v3" />', seen['csproj'])
        self.assertEqual(seen['config']['stryker-config']['ignore-methods'], m.IGNORE_METHODS)
        self.assertEqual(list(results), ['src/Application/Services/A.cs'])
        self.assertEqual(lines['src/Application/Services/A.cs'], {2})
        self.assertIn('xunit.v3.mtp-off', (self.repo / 'tests/mss.mail.application.tests/'
                                           'mss.mail.application.tests.csproj').read_text(encoding='utf-8'))
        self.assertEqual(self.worktrees(), 1)
        self.assertIn('`src/Application/Services/A.cs:2`', m.render(meta, results, lines))


XUNIT = ('<Project>\n  <ItemGroup>\n    <PackageReference Include="xunit.v3.mtp-off" />\n'
         '  </ItemGroup>\n</Project>\n')


def mutant(status: str, line: int = 1, **extra) -> dict:
    return dict({'mutatorName': 'x', 'replacement': 'y', 'status': status,
                 'location': {'start': {'line': line, 'column': 1}, 'end': {'line': line, 'column': 2}}}, **extra)


class CorrectionScopeTests(TempRepo):
    """task-602 : le code métier d'abord, et un score qui ne porte que sur le correctif."""

    def setUp(self):
        super().setUp()
        for name in ('api', 'domain', 'infrastructure'):
            self.write(f'tests/mss.mail.{name}.tests/mss.mail.{name}.tests.csproj', XUNIT)
        for path in ('src/Api/C.cs', 'src/Domain/D.cs', 'src/Infrastructure/I.cs'):
            self.write(path, 'a\n')
        self.commit('projets')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        for path in ('src/Api/C.cs', 'src/Domain/D.cs', 'src/Infrastructure/I.cs', 'src/Application/Services/A.cs'):
            self.write(path, 'CHANGED\n')
        self.commit('task')

    def run_with(self, mutants_of, code=0, raw=False):
        """`mutate` avec un faux Stryker : `mutants_of(projet, fichiers)` rend {chemin: mutants}."""
        self.calls = []

        def fake(stryker, cwd, project, targets, prefix, out, config, timeout):
            files = [t.partition('{')[0] for t in targets]
            self.calls.append((project, json.loads(config.read_text(encoding='utf-8'))['stryker-config']))
            out.mkdir(parents=True, exist_ok=True)
            report = {'files': {str(cwd.parents[1] / path): {'mutants': mutants}
                                for path, mutants in mutants_of(project, targets if raw else files).items()}}
            (out / 'mutation-report.json').write_text(json.dumps(report), encoding='utf-8')
            return (code(project) if callable(code) else code), 'All mutants have been tested'

        args = SimpleNamespace(repo_path=str(self.repo), base=self.base, ref='HEAD', files=None, stryker=None,
                               no_ignore=False, out=str(self.dir / 'out'), budget_min=5)
        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', side_effect=fake):
            return m.mutate(args)

    def test_business_code_is_mutated_before_the_controllers(self):
        self.run_with(lambda project, files: {f: [mutant('Killed')] for f in files})
        self.assertEqual([project for project, _ in self.calls],
                         ['mss.mail.domain.csproj', 'mss.mail.application.csproj',
                          'mss.mail.infrastructure.csproj', 'mss.mail.api.csproj'])

    def test_only_application_plays_its_related_tests_and_the_log_says_so(self):
        self.write('tests/mss.mail.application.tests/BTests.cs', 'class BTests { }\n')
        self.commit('tests')
        code, meta, results, lines = self.run_with(lambda project, files: {f: [mutant('Killed')] for f in files})
        filters = {project: config.get('test-case-filter') for project, config in self.calls}
        self.assertEqual(filters, {'mss.mail.domain.csproj': None, 'mss.mail.infrastructure.csproj': None,
                                   'mss.mail.api.csproj': None,
                                   'mss.mail.application.csproj': 'FullyQualifiedName~ATests'})
        text = m.render(meta, results, lines)
        self.assertIn('`mss.mail.application.tests` (en partie : 1 classe', text)
        self.assertIn('`mss.mail.domain.tests` (entier)', text)

    def test_a_file_no_test_class_reaches_is_not_mutated_and_is_named(self):
        self.write('src/Application/Helpers/Alone.cs', 'internal static class Alone { }\n')
        self.commit('sans test')
        code, meta, results, lines = self.run_with(
            lambda project, files: {f: [mutant('Survived' if 'Alone' in f else 'Killed')] for f in files})
        self.assertNotIn('src/Application/Helpers/Alone.cs', results)
        self.assertRegex(m.render(meta, results, lines), r'faute de classe de tests liée.*Alone\.cs')

    def test_application_is_not_run_when_no_test_class_is_related(self):
        self.write('tests/mss.mail.application.tests/ATests.cs', 'class ATests { }\n')
        self.commit('sans lien')
        self.run_with(lambda project, files: {f: [mutant('Killed')] for f in files})
        self.assertNotIn('mss.mail.application.csproj', dict(self.calls))

    def members(self, path='src/Domain/D.cs'):
        old = m.renames(self.repo, self.base, 'HEAD').get(path)
        return m.touched_members(self.repo, self.base, 'HEAD', path, self.dir / 'attributes', old)

    def test_members_of_a_deleted_method_an_unchanged_file_and_a_renamed_one(self):
        body = ''.join(f'    public int M{n}()\n    {{\n        return {n};\n    }}\n\n' for n in range(6))
        self.write('src/Domain/D.cs', 'class D\n{\n' + body + '}\n')
        self.commit('avant')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        self.assertIsNone(self.members())  # hors du diff : muté en entier, et dit
        self.write('src/Domain/D.cs', 'class D\n{\n' + body.replace(
            '    public int M3()\n    {\n        return 3;\n    }\n\n', '') + '}\n')
        self.commit('membre supprimé')
        self.assertLess(sum(b - a + 1 for a, b in self.members()), 15)
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        sh(self.repo, 'mv', 'src/Domain/D.cs', 'src/Domain/E.cs')
        path = self.repo / 'src/Domain/E.cs'
        path.write_text(path.read_text(encoding='utf-8').replace('return 1;', 'return 11;'), encoding='utf-8')
        self.commit('renommé')
        self.assertLess(sum(b - a + 1 for a, b in self.members('src/Domain/E.cs')), 10)

    def test_a_tab_indented_member_is_found(self):
        body = 'class D\n{\n\tpublic int A()\n\t{\n\t\treturn 1;\n\t}\n\n\tpublic int B()\n\t{\n\t\treturn 2;\n\t}\n}\n'
        self.write('src/Domain/D.cs', body)
        self.commit('avant')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        self.write('src/Domain/D.cs', body.replace('return 1', 'return 3'))
        self.commit('tab')
        self.assertLess(self.members()[0][1], 8)

    def test_only_the_touched_methods_are_mutated(self):
        """`ImapService.cs` (task-600) : 4 913 lignes, 1 303 mutants pour trois méthodes touchées."""
        body = ('namespace X;\n\npublic class A\n{\n    public int First()\n    {\n        return 1;\n    }\n\n'
                '    public int Second()\n    {\n        var é = "é";\n        return 2;\n    }\n}\n')
        self.write('src/Domain/D.cs', body)
        self.commit('avant')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        self.write('src/Domain/D.cs', body.replace('return 2', 'return 3'))
        self.commit('correctif')
        targets = []

        def mutants_of(project, files):
            targets.extend(files)
            return {'src/Domain/D.cs': [mutant('Killed', 13)]}
        code, meta, results, _ = self.run_with(mutants_of, raw=True)
        self.assertEqual(code, 0, meta)
        self.assertEqual(list(results), ['src/Domain/D.cs'])
        path, _, bounds = targets[0].partition('{')
        first, last = map(int, bounds.rstrip('}').split('..'))
        source = body.replace('return 2', 'return 3')
        self.assertEqual(path, 'src/Domain/D.cs')
        self.assertIn('return 3', source[first:last])
        self.assertIn('int Second()', source[first:last])
        self.assertNotIn('First', source[first:last])

    def test_file_out_of_the_diff_is_not_in_the_table(self):
        """Vu sur task-595, 597, 600 et 612 : src/Api/DependencyInjection.cs, jamais modifié, dans la table."""
        code, meta, results, lines = self.run_with(
            lambda project, files: {**{f: [mutant('Killed')] for f in files},
                                    'src/Api/DependencyInjection.cs': [mutant('CompileError'), mutant('Survived')]})
        self.assertEqual(code, 0, meta)
        self.assertNotIn('src/Api/DependencyInjection.cs', results)
        self.assertNotIn('DependencyInjection', m.render(meta, results, lines))

    def test_failed_run_still_names_the_mutated_sha(self):
        code, meta, results, lines = self.run_with(lambda project, files: {}, code=1)
        self.assertEqual(code, 5)
        self.assertIn(meta['sha'][:8], m.render(meta, results, lines))

    def test_a_project_without_score_does_not_erase_the_others(self):
        """Une action de contrôleur prouvée par l'intégration : 0 tué, 5 survivants. Le code métier garde son score."""
        def mutants_of(project, files):
            status = 'Survived' if 'api' in project else 'Killed'
            return {f: [mutant(status)] * 5 + [mutant('CompileError')] for f in files}
        code, meta, results, lines = self.run_with(mutants_of)
        self.assertEqual(code, 0, meta)
        text = m.render(meta, results, lines)
        self.assertIn('**Mutation : 100,0 %** (incomplet', text)
        self.assertIn('| `src/Domain/D.cs` | 5 |', text)
        self.assertNotIn('| `src/Api/C.cs` |', text)
        self.assertRegex(text, r'Sans score.*`mss\.mail\.api\.tests` : aucun mutant tué.*`src/Api/C\.cs`')
        self.assertIn('`src/Api/C.cs` (1)', text)

    def test_stryker_error_on_a_project_does_not_stop_the_next_ones(self):
        code, meta, results, _ = self.run_with(lambda project, files: {f: [mutant('Killed')] for f in files},
                                               code=lambda project: 1 if 'domain' in project else 0)
        self.assertEqual(code, 0, meta)
        self.assertEqual(len(self.calls), 4)
        self.assertNotIn('src/Domain/D.cs', results)
        self.assertIn('mss.mail.domain.tests', meta['failures'])

    def test_every_project_in_false_zero_is_a_failure_without_score(self):
        code, meta, results, lines = self.run_with(
            lambda project, files: {f: [mutant('Survived')] * 5 + [mutant('CompileError')] for f in files})
        self.assertEqual(code, 5)
        text = m.render(meta, results, lines)
        self.assertNotIn('%', text)
        self.assertIn('faux zéro', text)
        self.assertIn('`src/Domain/D.cs` (1)', text)

    def test_a_killed_static_mutant_does_not_hide_a_false_zero(self):
        """Rapport réel de task-620 (forge-1, 2026-12-26) : publié à 0 % sur trois fichiers que des tests couvrent."""
        results = m.parse_report(load('task-620-expression-statique.json'), Path('.'))
        self.assertEqual(sum(r['static'] for r in results.values()), 1)
        self.assertIn('faux zéro', m.false_zero('', results))

    def test_static_expression_fields_are_left_alone_in_the_copy_only(self):
        """task-620 : une projection réécrite par Stryker cassait l'initialiseur de `MailRepository`, et 44 tests."""
        body = ('\ufeffclass I\r\n{\r\n    /// <summary>x</summary>\r\n'
                '    private static readonly Expression<Func<A, A>> P =\r\n        a => new A { B = a.B };\r\n'
                '    private static readonly string[] Names = ["x"];\r\n'
                '    int Get() => 1;\r\n}\r\n')
        path = self.repo / 'src/Infrastructure/I.cs'
        path.write_bytes(body.encode('utf-8'))
        self.commit('projection')
        self.base = sh(self.repo, 'rev-parse', 'HEAD').strip()
        changed = body.replace('=> 1', '=> 2')
        path.write_bytes(changed.encode('utf-8'))
        self.commit('task')
        seen = {}

        def mutants_of(project, targets):
            copy = next((self.dir / 'copies').glob('*/api-mail/src/Infrastructure/I.cs'))
            seen['source'], seen['target'] = copy.read_bytes().decode('utf-8'), targets[0]
            return {'src/Infrastructure/I.cs': [mutant('Killed', 7)]}

        (self.dir / 'copies').mkdir()
        with mock.patch.object(m.tempfile, 'tempdir', str(self.dir / 'copies')):
            code, meta, *_ = self.run_with(mutants_of, raw=True)
        self.assertEqual(code, 0, meta)
        self.assertEqual(seen['source'].replace(m.UNTOUCHED, ''), changed)
        self.assertIn('\r\n    /* Stryker disable once all */ private static readonly Expression<', seen['source'])
        self.assertEqual(seen['source'].count(m.UNTOUCHED), 1)
        first, last = map(int, seen['target'].partition('{')[2].rstrip('}').split('..'))
        self.assertIn('Get() => 2', seen['source'].lstrip('\ufeff')[first:last])
        self.assertEqual(path.read_bytes().decode('utf-8'), changed)

    def test_project_stopped_by_the_budget_is_not_said_played(self):
        code, meta, results, lines = self.run_with(lambda project, files: {f: [mutant('Killed')] for f in files},
                                                   code=lambda project: 0 if 'domain' in project else None)
        self.assertEqual(code, 0, meta)
        self.assertEqual(meta['test_projects'], ['mss.mail.domain.tests'])
        self.assertNotIn('mss.mail.application.tests', m.render(meta, results, lines))

    def test_zero_score_is_called_weak_only_on_few_mutants(self):
        survivors = {'src/Domain/Few.cs': 2, 'src/Domain/Many.cs': 40}
        results = {f: {'counts': {'Survived': n}, 'survivors': []} for f, n in survivors.items()}
        text = m.render({'verdict': 'measured', 'version': '5.2.0', 'sha': 'a' * 40, 'base': 'b', 'ignore': '',
                         'test_projects': ['mss.mail.domain.tests'], 'seconds': 1}, results, {})
        weak = next(line for line in text.split('\n') if 'avec prudence' in line)
        self.assertIn('Few.cs', weak)
        self.assertNotIn('Many.cs', weak)

    def test_skip_names_the_sha_the_files_and_the_static_mutants(self):
        code, meta, results, lines = self.run_with(
            lambda project, files: {f: [mutant('Survived', static=True)] * 4 for f in files})
        self.assertEqual(code, 3, meta)
        text = m.render(meta, results, lines)
        self.assertIn(meta['sha'][:8], text)
        self.assertIn('`src/Domain/D.cs` (4)', text)
        self.assertIn('Fichiers visés', text)

    def test_unlinked_file_is_not_the_reason_given_for_the_others(self):
        self.write('tests/mss.mail.application.tests/ATests.cs', 'class ATests { }\n')
        self.commit('sans lien')
        code, meta, results, lines = self.run_with(lambda project, files: {f: [mutant('Ignored')] for f in files})
        self.assertEqual(code, 3, meta)
        text = m.render(meta, results, lines)
        self.assertIn('aucun mutant jouable', text)
        self.assertRegex(text, r'faute de classe de tests liée.*A\.cs')

    def test_budget_is_told_beside_the_failure_of_another_project(self):
        code, meta, results, lines = self.run_with(
            lambda project, files: {f: [mutant('Survived')] * 5 for f in files},
            code=lambda project: 0 if 'domain' in project else None)
        self.assertEqual(code, 5, meta)
        text = m.render(meta, results, lines)
        self.assertIn('faux zéro', text)
        self.assertRegex(text, r'borne de durée.*src/Api/C\.cs')

    def test_nothing_playable_is_a_skip_not_a_tool_failure(self):
        code, meta, results, lines = self.run_with(lambda project, files: {f: [mutant('Ignored')] for f in files})
        self.assertEqual(code, 3, meta)
        self.assertIn('sautée', m.render(meta, results, lines))


class StaticAndUncompiledTests(unittest.TestCase):
    META = {'verdict': 'measured', 'version': '5.2.0', 'sha': 'abcdef1234', 'base': 'origin/develop',
            'test_projects': ['mss.mail.domain.tests'], 'ignore': '`Log*`', 'seconds': 12.0}

    def parse(self, *mutants):
        return m.parse_report({'files': {'src/Domain/D.cs': {'mutants': list(mutants)}}}, Path('.'))

    def test_static_mutant_is_out_of_the_score_and_counted_apart(self):
        results = self.parse(mutant('Killed', 1), mutant('Survived', 2, static=True), mutant('Killed', 3, static=True))
        entry = results['src/Domain/D.cs']
        self.assertEqual(m.score(entry['counts']), 100.0)
        self.assertEqual(entry['survivors'], [])
        self.assertEqual(entry['static'], 2)
        text = m.render(self.META, results, {'src/Domain/D.cs': {1, 2, 3}})
        self.assertNotIn('D.cs:2', text)
        self.assertRegex(text, r'[Ss]tatiques.*`src/Domain/D\.cs` \(2\)')

    def test_real_reports_of_the_replays(self):
        """Rapports réels du 2026-12-26 (VM) : « brouillons » et « corbeille » sont dans des listes statiques."""
        results = m.parse_report(load('task-602-rejeux-2026-12-26.json'), Path('.'))
        naming = results['src/Domain/Rules/MailFolderNamingRule.cs']
        self.assertEqual((naming['counts'], naming['survivors'], naming['static']), ({'Killed': 8}, [], 22))
        anchor = results['src/Domain/Rules/DocumentAnchor.cs']
        self.assertEqual((round(m.score(anchor['counts']), 1), anchor['uncompiled']), (93.8, 4))
        text = m.render(self.META, results, {})
        self.assertNotIn('| `src/Api/DependencyInjection.cs` |', text)  # son seul mutant ne compile pas

    def test_uncompiled_mutants_are_given_per_file(self):
        results = self.parse(mutant('Killed'), mutant('CompileError'), mutant('CompileError'))
        self.assertEqual(results['src/Domain/D.cs']['uncompiled'], 2)
        self.assertRegex(m.render(self.META, results, {}), r'[Nn]on compilables.*`src/Domain/D\.cs` \(2\)')

    def test_mutants_stryker_failed_to_test_are_told(self):
        """task-645 : 66 mutants « not fully tested » sur 390, derrière un score de 100 %."""
        results = self.parse(mutant('Killed'), mutant('Pending'), mutant('Pending', static=True))
        self.assertEqual(m.score(results['src/Domain/D.cs']['counts']), 100.0)
        self.assertRegex(m.render(self.META, results, {}), r'non jugés.*`src/Domain/D\.cs` \(2\)')

    def test_uncompiled_mutants_of_untouched_methods_are_not_counted(self):
        """Stryker marque « non compilable » avant de filtrer les méthodes : 56 pour tout `ImapService.cs`."""
        report = {'files': {'src/Domain/D.cs': {'mutants': [mutant('CompileError', 5), mutant('CompileError', 90),
                                                            mutant('Killed', 6)]}}}
        results = m.parse_report(report, Path('.'), {'src/Domain/D.cs': [(4, 10)]})
        self.assertEqual(results['src/Domain/D.cs']['uncompiled'], 1)

    def test_file_without_a_testable_mutant_has_no_score_row(self):
        results = self.parse(mutant('CompileError'), mutant('Ignored'))
        text = m.render(dict(self.META, files=['src/Domain/D.cs']), results, {})
        self.assertNotIn('| `src/Domain/D.cs` |', text)
        self.assertIn('`src/Domain/D.cs` (1)', text)

    def test_log_never_claims_more_than_the_tests_played(self):
        results = self.parse(mutant('Survived', 4), mutant('Killed'))
        text = m.render(self.META, results, {'src/Domain/D.cs': {4}})
        self.assertIn('non vus par `mss.mail.domain.tests`', text)
        self.assertNotIn('aucun test', text.lower())
        self.assertIn('intégration', text)


class TestSelectionTests(TempRepo):
    """task-602 : la capture de couverture joue chaque test un par un ; sur les ~5 000 tests
    d'`Application`, elle vide la borne. Seules les classes de tests liées aux fichiers mutés sont jouées."""

    TESTS = 'tests/mss.mail.application.tests/mss.mail.application.tests.csproj'

    def tests_of(self, *files):
        return m.related_tests(self.repo, 'src/Application/', self.TESTS, list(files))

    def write_test(self, name: str, body: str) -> None:
        self.write(f'tests/mss.mail.application.tests/{name}.cs', f'public class {name}\n{{\n  {body}\n}}\n')

    def test_classes_citing_the_type_or_its_interface_are_played(self):
        self.write('src/Application/Services/Export.cs', 'public class Export : IExport { }\n')
        self.write_test('ExportTests', 'new Export();')
        self.write_test('OtherNameTests', 'Substitute.For<IExport>();')
        self.write_test('UnrelatedTests', 'new ExportOptions();')
        self.assertEqual(self.tests_of('src/Application/Services/Export.cs'),
                         (['ExportTests', 'OtherNameTests'], []))

    def test_every_type_declared_in_the_file_counts(self):
        self.write('src/Application/Models/Outcome.cs', 'public sealed record MoveResult(int A);\npublic enum MoveKind { A }\n')
        self.write_test('ATests', 'MoveKind.A')
        self.assertEqual(self.tests_of('src/Application/Models/Outcome.cs')[0], ['ATests'])

    def test_a_partial_file_is_known_by_its_type(self):
        self.write('src/Application/Services/Imap.Folders.cs', 'public partial class Imap { }\n')
        self.write_test('ImapTests', 'new Imap();')
        self.assertEqual(self.tests_of('src/Application/Services/Imap.Folders.cs')[0], ['ImapTests'])

    def test_a_type_no_test_cites_is_reached_through_its_callers(self):
        self.write('src/Application/Helpers/Hidden.cs', 'internal static class Hidden { }\n')
        self.write('src/Application/Services/Caller.cs', 'public class Caller { void A() => Hidden.Go(); }\n')
        self.write_test('CallerTests', 'new Caller();')
        self.assertEqual(self.tests_of('src/Application/Helpers/Hidden.cs'), (['CallerTests'], []))

    def test_a_file_no_test_reaches_is_named(self):
        self.write('src/Application/Helpers/Alone.cs', 'internal static class Alone { }\n')
        self.assertEqual(self.tests_of('src/Application/Helpers/Alone.cs'), ([], ['src/Application/Helpers/Alone.cs']))


if __name__ == '__main__':
    unittest.main()
