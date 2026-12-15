"""Tests de Tools/recette/recette.py : python -m unittest Tools/recette/test_recette.py"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path, PureWindowsPath
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recette  # noqa: E402

TASK_FILE = """# todo-task-467.md — Biologie

**Repos**: api-mail, client-angular, client-mobile

## Branches
- `api-mail` (pushed) : fix/hpf-task-467-biologie — https://github.com/x/HealthPlatform.Api.Mail/tree/fix/hpf-task-467-biologie
- `client-mobile` (pushed) : fix/hpf-task-467-biologie — https://github.com/x/HealthPlatform.Mobile/tree/fix/hpf-task-467-biologie
- `client-angular` (pushed, TFS) : fix/hpf-task-467-biologie — depuis feature/nova-mss-weda-integration
- `dtos-mss` (pushed) : fix/hpf-task-467-biologie — https://github.com/x/Dtos

## Develop log
- `api-mail` (pushed) : ne-doit-pas-etre-lu
"""


class PureFunctions(unittest.TestCase):
    def test_parse_branches_reads_only_the_branches_section(self):
        branches = recette.parse_branches(TASK_FILE)
        self.assertEqual(branches['api-mail'], 'fix/hpf-task-467-biologie')
        self.assertEqual(branches['client-angular'], 'fix/hpf-task-467-biologie')
        self.assertEqual(len(branches), 4)
        self.assertNotIn('ne-doit-pas-etre-lu', branches.values())

    def test_plan_mounts_integration_branch_for_repos_the_task_does_not_touch(self):
        mounted = recette.plan({'api-mail': 'fix/hpf-task-9-x'})
        self.assertEqual(mounted['api-mail']['ref'], 'origin/fix/hpf-task-9-x')
        self.assertEqual(mounted['client-mobile']['ref'], 'origin/develop')
        self.assertIsNone(mounted['client-mobile']['branch'])
        self.assertEqual(mounted['client-angular']['ref'], 'origin/feature/nova-mss-weda-integration')

    def test_plan_never_targets_next_or_master_on_angular(self):
        refs = [item['ref'] for item in recette.plan({}).values()]
        self.assertFalse(any(r.endswith(('/next', '/master')) for r in refs))

    def test_not_mounted_lists_repos_the_recette_does_not_launch(self):
        self.assertEqual(recette.not_mounted(recette.parse_branches(TASK_FILE)), ['dtos-mss'])

    def test_dev_databases_keep_registry_and_mailboxes_never_bench(self):
        names = ['postgres', 'mss_registry', 'mss_registry_loadtest', 'mss_registry_e2e', 'u_vmm_c9e6',
                 'u_l9l_b27c', 'u_l12l_aa', 'srch_lab', 'mcp']
        self.assertEqual(recette.dev_databases(names), ['mss_registry', 'u_vmm_c9e6'])

    def test_aspire_suffix_matches_the_dev_clone_measured_on_2026_12_15(self):
        csproj = PureWindowsPath(r'D:\TechWatch\HealthPlatform\Api\Mail\src\AppHost\mss.mail.AppHost.csproj')
        self.assertEqual(recette.aspire_suffix(csproj), 'b6152948')

    def test_persistent_of_keeps_only_the_given_suffix(self):
        names = ['mss-mail-seq-b6152948', 'mss-mail-redis-hawmrzsx', 'mss-mail-seq-16fd5064', 'postgres-pgvector']
        self.assertEqual(recette.persistent_of(names, 'b6152948'), ['mss-mail-seq-b6152948'])

    def test_created_since_never_returns_what_existed_before(self):
        before = ['mss-mail-seq-b6152948', 'postgres-pgvector']
        now = ['mss-mail-seq-16fd5064', 'mss-mail-redis-hawmrzsx', 'postgres-pgvector', 'weda-redis']
        self.assertEqual(recette.created_since(before, now, 'mss-mail-'),
                         ['mss-mail-seq-16fd5064', 'mss-mail-redis-hawmrzsx'])


class TaskFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'tasks').mkdir()

    def test_find_task_file_ignores_a_longer_id(self):
        (self.tmp / 'tasks' / 'done-task-4670_autre.md').write_text('x')
        self.assertIsNone(recette.find_task_file('task-467', ('done',), self.tmp))
        (self.tmp / 'tasks' / 'done-task-467_biologie.md').write_text('x')
        self.assertEqual(recette.find_task_file('task-467', ('done',), self.tmp).name, 'done-task-467_biologie.md')

    def test_find_task_file_refuses_a_task_still_in_wip(self):
        (self.tmp / 'tasks' / 'wip-task-467_biologie.md').write_text('x')
        self.assertIsNone(recette.find_task_file('task-467', ('done', 'review'), self.tmp))


class StateGuards(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        patcher = mock.patch.object(recette, 'RECETTE_ROOT', self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write_state(self, status: str, task: str = 'task-467'):
        (self.root / task).mkdir(parents=True, exist_ok=True)
        (self.root / task / 'etat.json').write_text(json.dumps({'task': task, 'status': status, 'databases': []}))

    def test_restore_refuses_while_the_stack_runs(self):
        self.write_state('montée')
        with self.assertRaises(recette.Abort) as raised:
            recette.restore('task-467')
        self.assertEqual(raised.exception.code, recette.PRECOND)

    def test_discard_refuses_while_the_stack_runs(self):
        self.write_state('montée')
        with self.assertRaises(recette.Abort) as raised:
            recette.discard('task-467')
        self.assertEqual(raised.exception.code, recette.PRECOND)

    def test_discard_after_stop_removes_the_folder(self):
        self.write_state('arrêtée')
        (self.root / 'task-467' / 'sauvegarde').mkdir()
        recette.discard('task-467')
        self.assertFalse((self.root / 'task-467').exists())
        self.assertEqual(recette.active_recettes(self.root), [])

    def test_failed_mount_keeps_logs_but_frees_the_slot(self):
        self.write_state('arrêtée')
        (self.root / 'task-467' / 'logs').mkdir()
        recette.discard('task-467', keep_logs=True)
        self.assertTrue((self.root / 'task-467' / 'logs').is_dir())
        self.assertEqual(recette.active_recettes(self.root), [])

    @mock.patch.object(recette.os, 'name', 'nt')
    def test_start_refuses_a_second_recette(self):
        self.write_state('montée', 'task-468')
        with self.assertRaises(recette.Abort) as raised:
            recette.start('task-467')
        self.assertEqual(raised.exception.code, recette.PRECOND)
        self.assertIn('task-468', str(raised.exception))

    @mock.patch.object(recette.os, 'name', 'posix')
    def test_start_refuses_outside_the_windows_workstation(self):
        with self.assertRaises(recette.Abort) as raised:
            recette.start('task-467')
        self.assertEqual(raised.exception.code, recette.PRECOND)

    def test_published_ports_reads_only_the_named_containers(self):
        listing = ('mss-mail-seq-b6152948\t127.0.0.1:5341->80/tcp\n'
                   'seq\t80/tcp, 5341/tcp\n'
                   'mss-mail-flagsmith-app-b6152948\t127.0.0.1:8400->8000/tcp, [::1]:8400->8000/tcp\n'
                   'mss-mail-redis-16fd5064\t127.0.0.1:6379->6379/tcp')
        names = ['mss-mail-seq-b6152948', 'mss-mail-flagsmith-app-b6152948']
        self.assertEqual(recette.published_ports(listing, names), {5341, 8400})

    # 2026-12-15, recette de task-468 : l'AppHost de dev arrêté, ses conteneurs persistants Seq (5341) et
    # Flagsmith (8400) encore allumés. launch() les retire, mais le contrôle des ports refusait avant.
    @mock.patch.object(recette.os, 'name', 'nt')
    @mock.patch.object(recette, 'find_task_file', return_value=Path('done-task-468_x.md'))
    @mock.patch.object(recette, 'port_open', side_effect=lambda p: p in (5341, 8400))
    @mock.patch.object(recette, 'dev_ports', return_value={5341, 8400})
    @mock.patch.object(recette, 'run', side_effect=RuntimeError('après le contrôle des ports'))
    def test_start_accepts_ports_held_by_the_dev_persistent_containers(self, run, *_):
        with self.assertRaises(RuntimeError):
            recette.start('task-468')
        self.assertIn('pg_isready', run.call_args.args[0])

    @mock.patch.object(recette.os, 'name', 'nt')
    @mock.patch.object(recette, 'find_task_file', return_value=Path('done-task-468_x.md'))
    @mock.patch.object(recette, 'port_open', side_effect=lambda p: p in (5052, 5341))
    @mock.patch.object(recette, 'dev_ports', return_value={5341})
    @mock.patch.object(recette, 'run')
    def test_start_still_refuses_a_port_the_dev_containers_do_not_hold(self, run, *_):
        with self.assertRaises(recette.Abort) as raised:
            recette.start('task-468')
        self.assertEqual(raised.exception.code, recette.PRECOND)
        self.assertIn('5052', str(raised.exception))
        self.assertNotIn('5341', str(raised.exception))
        run.assert_not_called()

    @mock.patch.object(recette.os, 'name', 'nt')
    @mock.patch.object(recette, 'find_task_file', return_value=Path('done-task-467_x.md'))
    @mock.patch.object(recette, 'port_open', side_effect=lambda p: p == 5052)
    @mock.patch.object(recette, 'dev_ports', return_value=set())
    @mock.patch.object(recette, 'run')
    def test_start_touches_nothing_when_a_usual_port_is_taken(self, run, *_):
        with self.assertRaises(recette.Abort) as raised:
            recette.start('task-467')
        self.assertEqual(raised.exception.code, recette.PRECOND)
        self.assertIn('5052', str(raised.exception))
        run.assert_not_called()
        self.assertFalse((self.root / 'task-467').exists())

    def test_main_rejects_a_malformed_id(self):
        with self.assertRaises(SystemExit):
            recette.main(['start', '467'])


if __name__ == '__main__':
    unittest.main()
