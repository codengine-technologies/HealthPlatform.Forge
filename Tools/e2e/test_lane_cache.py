"""Tests de Tools/e2e/lane_cache.py — sur des dépôts git temporaires, voie simulée.

    python -m unittest Tools/e2e/test_lane_cache.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lane_cache  # noqa: E402


def sh(cwd: Path, *args: str) -> None:
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def init_repo(path: Path, files: dict[str, str]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    sh(path, 'git', 'init', '-q')
    sh(path, 'git', 'config', 'user.email', 't@t')
    sh(path, 'git', 'config', 'user.name', 't')
    for name, content in files.items():
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_text(content, encoding='utf-8')
    sh(path, 'git', 'add', '.')
    sh(path, 'git', 'commit', '-q', '-m', 'init')


class LaneCacheTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        init_repo(self.root / 'Api' / 'Mail', {'e2e/scenarios.yml': 'scenarios: [{id: E2E-A-001, version: 1, socle: true}]'})
        sh(self.root / 'Api/Mail', 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')
        # Les sorties des voies sont ignorées par git, comme dans les vrais dépôts : sans cela, le
        # rapport écrit par la voie changerait l'empreinte, et aucune voie ne serait mémorisée.
        init_repo(self.root / 'Client' / 'Mobile',
                  {'src/app.ts': 'a', 'e2e/run.mjs': 'r', 'e2e/.gitignore': 'headless/out/\n'})
        init_repo(self.root / 'Client' / 'Angular',
                  {'front/app.ts': 'a', 'other/x.txt': 'x', 'front/e2e/mss-e2e/.gitignore': 'out/\n'})
        self.saved = (lane_cache.ROOT, lane_cache.CACHE, lane_cache.measure)
        lane_cache.ROOT = self.root
        lane_cache.CACHE = self.root / 'cache'
        self.out = self.root / 'out'
        self.calls: list[str] = []
        self.envs: list[dict] = []
        self.codes: list = []
        lane_cache.measure = self.fake_measure

    def tearDown(self) -> None:
        lane_cache.ROOT, lane_cache.CACHE, lane_cache.measure = self.saved
        self.tmp.cleanup()

    def fake_measure(self, task, lane, label, command, cwd, env) -> int:
        """Une voie simulée : écrit son rapport et rend le prochain code programmé.

        `both` (task-519, les deux voies sur un seul montage) prend un couple (mobile, angular) : chaque voie écrit
        son rapport et son summary.json, et le summary mobile porte le verdict Angular, comme run.mjs.
        """
        self.calls.append(label)
        self.envs.append(env)
        if label.endswith('-reused'):
            return 0
        code = self.codes.pop(0) if self.codes else (0, 0) if lane == 'both' else 0
        if lane != 'both':
            if code != 2:
                self.write_lane(lane, code)
            return code
        mobile, angular = code if isinstance(code, tuple) else (code, code)
        if mobile != 2:
            self.write_lane('mobile', mobile, angular={'exitCode': angular})
        if angular != 2:
            self.write_lane('angular', angular)
        return max(mobile, angular)

    def write_lane(self, lane: str, code: int, **extra) -> None:
        for kind, body in (('report', {'code': code, 'run': len(self.calls)}),
                           ('summary', {'exitCode': code, 'phases': {'suite': 1000}, 'durationMs': 1200, **extra})):
            path = self.root / lane_cache.LANES[lane][kind]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(body), encoding='utf-8')

    def test_scope_from_catalog_diff(self) -> None:
        api = self.root / 'Api/Mail'
        for change, expected in [('E2E-B-001, version: 1', 'socle,E2E-B-001'),
                                 ('E2E-A-001, version: 2', 'socle,E2E-A-001'),
                                 ('E2E-A-001, version: 1', 'socle')]:
            with self.subTest(change=change):
                (api / 'e2e/scenarios.yml').write_text('scenarios: [{id: ' + change + ', socle: true}]', encoding='utf-8')
                self.assertEqual(expected, lane_cache.task_scope(api))

    def test_removed_scenario_changes_scope_even_with_same_head_and_tree(self) -> None:
        api = self.root / 'Api/Mail'
        (api / 'e2e/scenarios.yml').write_text('scenarios: [{id: E2E-B-001, version: 1, socle: true}]', encoding='utf-8')
        sh(api, 'git', 'commit', '-am', 'replace A with B')
        before = self.key('mobile')
        sh(api, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')
        self.assertNotEqual(before, self.key('mobile'))
        self.assertEqual('socle', lane_cache.task_scope(api))

    def test_removed_scenario_is_not_requested(self) -> None:
        api = self.root / 'Api/Mail'
        catalog = api / 'e2e/scenarios.yml'
        catalog.write_text('scenarios: [{id: E2E-A-001, version: 1, socle: true}, {id: E2E-B-002, version: 1}]',
                           encoding='utf-8')
        sh(api, 'git', 'commit', '-am', 'old catalog')
        sh(api, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')
        sh(api, 'git', 'restore', '--source=HEAD~1', 'e2e/scenarios.yml')
        self.assertEqual('socle', lane_cache.task_scope(api))

    def test_new_and_versioned_ids_reach_both_lanes_and_the_gate(self) -> None:
        api = self.root / 'Api/Mail'
        (api / 'e2e/scenarios.yml').write_text(
            'scenarios: [{id: E2E-B-002, version: 1}, {id: E2E-A-001, version: 2, socle: true}]', encoding='utf-8')
        expected = 'socle,E2E-A-001,E2E-B-002'
        lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out)
        self.assertEqual(expected, self.envs[0]['E2E_SCOPE'])
        self.assertEqual(expected, (self.out / 'scope.txt').read_text())
        for lane in ('mobile', 'angular'):
            self.assertEqual(expected, json.loads((self.out / f'{lane}-lane.json').read_text())['scope'])

    def synchronised_catalog(self) -> str:
        """task-539 : une task fusionne develop, qui a reçu le scénario d'une autre task depuis sa base."""
        api = self.root / 'Api/Mail'
        base = lane_cache.git(api, 'rev-parse', 'HEAD').decode().strip()
        (api / 'e2e/scenarios.yml').write_text(
            'scenarios: [{id: E2E-A-001, version: 1, socle: true}, {id: E2E-B-002, version: 1}]', encoding='utf-8')
        sh(api, 'git', 'commit', '-am', 'develop : scenario of another task')
        sh(api, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')
        (api / 'e2e/scenarios.yml').write_text(
            'scenarios: [{id: E2E-A-001, version: 1, socle: true}, {id: E2E-B-002, version: 1},'
            ' {id: E2E-C-003, version: 1}]', encoding='utf-8')
        return base

    def test_since_base_adds_the_scenarios_the_merge_brought(self) -> None:
        base = self.synchronised_catalog()
        api = self.root / 'Api/Mail'
        self.assertEqual('socle,E2E-C-003', lane_cache.task_scope(api))
        self.assertEqual('socle,E2E-B-002,E2E-C-003', lane_cache.task_scope(api, since=base))

    def test_since_base_reaches_both_lanes_and_a_green_lane_is_remembered(self) -> None:
        base = self.synchronised_catalog()
        lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out, since=base)
        self.assertEqual('socle,E2E-B-002,E2E-C-003', (self.out / 'scope.txt').read_text())
        self.assertEqual('socle,E2E-B-002,E2E-C-003', self.envs[0]['E2E_SCOPE'])
        for lane in ('mobile', 'angular'):
            self.assertTrue(lane_cache.record_path(lane).is_file(), lane)

    def test_an_unknown_base_is_a_tooling_error(self) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            lane_cache.task_scope(self.root / 'Api/Mail', since='0' * 40)

    def key(self, lane: str) -> str:
        return lane_cache.fingerprint(lane)['key']

    # --- empreinte -----------------------------------------------------------------------------

    def test_fingerprint_changes_with_a_commit_a_diff_or_an_untracked_file(self) -> None:
        mobile = self.root / 'Client' / 'Mobile'
        k0 = self.key('mobile')
        (mobile / 'src/app.ts').write_text('b', encoding='utf-8')
        k1 = self.key('mobile')
        sh(mobile, 'git', 'commit', '-q', '-am', 'b')
        k2 = self.key('mobile')
        (mobile / 'src/new.ts').write_text('n', encoding='utf-8')
        k3 = self.key('mobile')
        self.assertEqual(4, len({k0, k1, k2, k3}))

    def test_angular_lane_ignores_the_mobile_app_but_not_the_mobile_e2e_orchestrator(self) -> None:
        mobile = self.root / 'Client' / 'Mobile'
        k0 = self.key('angular')
        (mobile / 'src/app.ts').write_text('changed', encoding='utf-8')
        self.assertEqual(k0, self.key('angular'))
        (mobile / 'e2e/run.mjs').write_text('changed', encoding='utf-8')
        self.assertNotEqual(k0, self.key('angular'))

    def test_angular_lane_covers_the_uncommitted_weda2_tree_only(self) -> None:
        angular = self.root / 'Client' / 'Angular'
        k0 = self.key('angular')
        (angular / 'other/x.txt').write_text('y', encoding='utf-8')
        self.assertEqual(k0, self.key('angular'))
        (angular / 'front/app.ts').write_text('b', encoding='utf-8')
        self.assertNotEqual(k0, self.key('angular'))

    # --- jouer ou réutiliser -------------------------------------------------------------------

    def test_a_green_lane_is_reused_while_its_code_is_unchanged(self) -> None:
        self.assertEqual(0, lane_cache.run('task-1', 'mobile', self.out))
        self.assertEqual(['mobile'], self.calls)

        self.assertEqual(0, lane_cache.run('task-1', 'mobile', self.out))
        self.assertEqual(['mobile', 'mobile-reused'], self.calls)
        self.assertTrue((self.out / 'mobile-report.json').is_file())
        state = json.loads((self.out / 'mobile-lane.json').read_text(encoding='utf-8'))
        self.assertEqual('reused', state['how'])

    def test_a_change_in_a_covered_repo_replays_the_lane(self) -> None:
        lane_cache.run('task-1', 'mobile', self.out)
        (self.root / 'Api' / 'Mail' / 'e2e/scenarios.yml').write_text('scenarios: [{id: E2E-A-001, version: 2, socle: true}]', encoding='utf-8')
        lane_cache.run('task-1', 'mobile', self.out)
        self.assertEqual(['mobile', 'mobile'], self.calls)

    def test_a_red_lane_is_never_remembered(self) -> None:
        self.codes = [1, 0]
        self.assertEqual(1, lane_cache.run('task-1', 'mobile', self.out))
        self.assertEqual(0, lane_cache.run('task-1', 'mobile', self.out))
        self.assertEqual(['mobile', 'mobile'], self.calls)

    def test_a_tooling_failure_is_replayed_once(self) -> None:
        self.codes = [2, 0]
        self.assertEqual(0, lane_cache.run('task-1', 'mobile', self.out))
        self.assertEqual(['mobile', 'mobile'], self.calls)

    def test_the_real_measure_reports_any_unknown_exit_code_as_tooling(self) -> None:
        lane_cache.measure = self.saved[2]
        conf = lane_cache.LANES['mobile']
        saved_cwd, saved_cmd = conf['cwd'], conf['command']
        try:
            conf['cwd'] = '.'
            code = lane_cache.measure('task-1', 'mobile', 'mobile', ['sh', '-c', 'exit 127'], '.', {})
        finally:
            conf['cwd'], conf['command'] = saved_cwd, saved_cmd
        self.assertEqual(2, code)

    def test_two_tooling_failures_block(self) -> None:
        self.codes = [2, 2]
        self.assertEqual(2, lane_cache.run('task-1', 'mobile', self.out))
        self.assertFalse((self.out / 'mobile-report.json').exists())
        self.assertIsNone(lane_cache.lookup('mobile', lane_cache.fingerprint('mobile')))

    def test_a_lane_whose_code_changed_while_it_ran_is_not_remembered(self) -> None:
        def changing_measure(task, lane, label, command, cwd, env) -> int:
            code = self.fake_measure(task, lane, label, command, cwd, env)
            (self.root / 'Client' / 'Mobile' / 'src/app.ts').write_text('edited meanwhile', encoding='utf-8')
            return code

        lane_cache.measure = changing_measure
        self.assertEqual(0, lane_cache.run('task-1', 'mobile', self.out))
        self.assertIsNone(lane_cache.lookup('mobile', lane_cache.fingerprint('mobile')))

    def test_the_report_of_a_previous_run_never_stands_for_this_one(self) -> None:
        self.out.mkdir()
        (self.out / 'mobile-report.json').write_text('stale', encoding='utf-8')
        self.codes = [2, 2]
        lane_cache.run('task-1', 'mobile', self.out)
        self.assertFalse((self.out / 'mobile-report.json').exists())

    # --- GH_TOKEN pour la restauration NuGet du montage (2026-12-12) ---------------------------

    def test_a_missing_gh_token_is_taken_from_gh(self) -> None:
        self.assertEqual({'GH_TOKEN': 'jeton'}, lane_cache.nuget_env({}, token=lambda: 'jeton'))

    def test_a_present_gh_token_is_kept(self) -> None:
        self.assertEqual({}, lane_cache.nuget_env({'GH_TOKEN': 'deja'}, token=lambda: 'autre'))

    def test_no_gh_means_no_token_and_no_failure(self) -> None:
        def missing():
            raise OSError('gh absent')
        self.assertEqual({}, lane_cache.nuget_env({}, token=missing))

    # --- les deux voies sur un seul montage (task-519, bascule du 2026-12-12) ------------------

    def test_both_lanes_to_play_run_together_on_one_mount_and_are_each_remembered(self) -> None:
        self.assertEqual(0, lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out))

        self.assertEqual(['both'], self.calls)
        for lane in ('mobile', 'angular'):
            self.assertTrue((self.out / f'{lane}-report.json').is_file())
            state = json.loads((self.out / f'{lane}-lane.json').read_text(encoding='utf-8'))
            self.assertEqual(('played', 0, 'both'), (state['how'], state['code'], state['mode']))
            self.assertIsNotNone(lane_cache.lookup(lane, lane_cache.fingerprint(lane)))

    def test_the_together_run_bounds_the_angular_lane_and_keeps_nx_quiet(self) -> None:
        lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out)

        self.assertEqual({'NX_PLUGIN_NO_TIMEOUTS': 'true', 'E2E_ANGULAR_TIMEOUT_MIN': '100', 'E2E_SCOPE': 'socle'}, self.envs[0])

    def test_a_reused_lane_leaves_the_other_to_play_alone(self) -> None:
        lane_cache.run('task-1', 'mobile', self.out)
        self.calls.clear()

        self.assertEqual(0, lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out))

        self.assertEqual(['mobile-reused', 'angular'], self.calls)

    def test_each_lane_keeps_its_own_verdict_when_they_run_together(self) -> None:
        self.codes = [(0, 1)]

        self.assertEqual(1, lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out))

        self.assertIsNotNone(lane_cache.lookup('mobile', lane_cache.fingerprint('mobile')))
        self.assertIsNone(lane_cache.lookup('angular', lane_cache.fingerprint('angular')))
        state = json.loads((self.out / 'angular-lane.json').read_text(encoding='utf-8'))
        self.assertEqual(1, state['code'])

    def test_a_tooling_failure_of_the_together_run_is_replayed_once(self) -> None:
        self.codes = [(2, 2), (0, 0)]

        self.assertEqual(0, lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out))

        self.assertEqual(['both', 'both'], self.calls)

    def test_the_phases_of_each_lane_are_kept_for_the_e2e_log(self) -> None:
        lane_cache.run_lanes('task-1', ['mobile', 'angular'], self.out)

        state = json.loads((self.out / 'angular-lane.json').read_text(encoding='utf-8'))
        self.assertEqual(({'suite': 1000}, 1200), (state['phases'], state['durationMs']))

    def test_a_single_lane_asked_alone_is_played_alone(self) -> None:
        self.assertEqual(0, lane_cache.run_lanes('task-1', ['angular'], self.out))

        self.assertEqual(['angular'], self.calls)


if __name__ == '__main__':
    unittest.main()
