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
        self.assertFalse(alive(self.child()))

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
        self.assertFalse(alive(self.child()))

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
        self.assertIn('Autres survivants (reste des fichiers modifiés) : 1.', text)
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
            target = str(cwd.parents[1] / files[0])
            mutants = [{'mutatorName': 'x', 'status': status,
                        'location': {'start': {'line': 1, 'column': 1}, 'end': {'line': 1, 'column': 2}}}] * 5
            (out / 'mutation-report.json').write_text(json.dumps({'files': {target: {'mutants': mutants}}}),
                                                      encoding='utf-8')
            return 0, 'All mutants have been tested'

        with mock.patch.object(m, 'find_stryker', return_value='x'), \
                mock.patch.object(m, 'installed_version', return_value=m.STRYKER_VERSION), \
                mock.patch.object(m, 'run_stryker', side_effect=fake):
            code, meta, _, _ = m.mutate(self.args())
        self.assertEqual(code, 5, meta)
        self.assertIn('mss.mail.domain.tests', meta['reason'])
        self.assertIn('faux zéro', meta['reason'])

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


if __name__ == '__main__':
    unittest.main()
