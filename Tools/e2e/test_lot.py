"""Tests de Tools/e2e/lot.py — sur des dépôts git temporaires avec leur « origin ».

    python -m unittest Tools/e2e/test_lot.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lot  # noqa: E402

STAGING = 'forge/staging-task-10-12-20261212-forge-1'


def sh(cwd: Path, *args: str) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class LotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.saved = (lot.ROOT, lot.STATE)
        lot.ROOT = self.root
        lot.STATE = self.root / 'state.json'
        self.heads = {}
        for _, path, integration in lot.REPOS:
            self.make_repo(path, integration)

    def tearDown(self) -> None:
        lot.ROOT, lot.STATE = self.saved
        self.tmp.cleanup()

    def make_repo(self, path: str, integration: str) -> None:
        """Un clone sur sa branche d'intégration, avec, sur origin, la staging du run et la branche de task-11."""
        origin = self.root / 'origins' / path
        origin.mkdir(parents=True)
        sh(origin, 'git', 'init', '-q', '--bare')
        clone = self.root / path
        clone.mkdir(parents=True)
        sh(clone, 'git', 'init', '-q', '-b', integration)
        sh(clone, 'git', 'config', 'user.email', 't@t')
        sh(clone, 'git', 'config', 'user.name', 't')
        sh(clone, 'git', 'remote', 'add', 'origin', str(origin))
        (clone / 'f.txt').write_text('base', encoding='utf-8')
        sh(clone, 'git', 'add', '.')
        sh(clone, 'git', 'commit', '-q', '-m', 'base')
        sh(clone, 'git', 'push', '-q', 'origin', integration)
        for branch in (STAGING, 'feat/task-11-quelque-chose'):
            sh(clone, 'git', 'checkout', '-q', '-b', branch)
            (clone / 'f.txt').write_text(branch, encoding='utf-8')
            sh(clone, 'git', 'commit', '-q', '-am', branch)
            sh(clone, 'git', 'push', '-q', 'origin', branch)
            self.heads[(path, branch)] = sh(clone, 'git', 'rev-parse', 'HEAD')
            sh(clone, 'git', 'checkout', '-q', integration)
            sh(clone, 'git', 'branch', '-q', '-D', branch)
        self.heads[(path, integration)] = sh(clone, 'git', 'rev-parse', 'HEAD')

    def head(self, path: str) -> str:
        return sh(self.root / path, 'git', 'rev-parse', 'HEAD')

    def branch(self, path: str) -> str:
        return sh(self.root / path, 'git', 'rev-parse', '--abbrev-ref', 'HEAD')

    # --- placer les clones, puis les remettre ---------------------------------------------------

    def test_the_run_places_every_clone_on_the_staging_then_restore_brings_each_back(self) -> None:
        placed = lot.checkout_run(STAGING)

        for _, path, integration in lot.REPOS:
            self.assertEqual(self.heads[(path, STAGING)], self.head(path))
            self.assertEqual(f'origin/{STAGING}', placed[path])
        lot.restore()
        for _, path, integration in lot.REPOS:
            self.assertEqual(integration, self.branch(path))
        self.assertFalse(lot.STATE.exists())

    def test_a_repo_without_staging_stays_on_its_integration_branch(self) -> None:
        angular = self.root / 'Client/Angular'
        sh(angular, 'git', 'push', '-q', 'origin', '--delete', STAGING)

        placed = lot.checkout_run(STAGING)

        self.assertEqual('origin/feature/nova-mss-weda-integration', placed['Client/Angular'])
        self.assertEqual(self.heads[('Client/Angular', 'feature/nova-mss-weda-integration')], self.head('Client/Angular'))

    def test_a_task_places_each_clone_on_its_feature_branch(self) -> None:
        lot.checkout_task('task-11')

        for _, path, _ in lot.REPOS:
            self.assertEqual(self.heads[(path, 'feat/task-11-quelque-chose')], self.head(path))

    def test_task_branches_before_and_after_hpf(self) -> None:
        cases = [('529', 'feat/hpf-'), ('530', 'fix/hpf-'), ('531', 'chore/hpf-'),
                 ('532', 'chore/'), ('533', 'fix/')]
        source = 'feat/task-11-quelque-chose'
        for _, path, _ in lot.REPOS:
            refs = [f'{self.heads[(path, source)]}:refs/heads/{prefix}task-{number}-x' for number, prefix in cases]
            sh(self.root / path, 'git', 'push', '-q', 'origin', *refs)
        for number, prefix in cases:
            task = f'task-{number}'
            with self.subTest(task=task):
                placed = lot.checkout_task(task)
                for _, path, _ in lot.REPOS:
                    self.assertEqual(f'origin/{prefix}{task}-x', placed[path])
                    self.assertEqual(self.heads[(path, source)], self.head(path))
        self.assertEqual('origin/develop', lot.checkout_task('task-52')['Api/Mail'])

    def test_ambiguous_or_invalid_task_refuses_before_checkout(self) -> None:
        path = 'Client/Angular'
        sh(self.root / path, 'git', 'push', '-q', 'origin', 'HEAD:refs/heads/fix/hpf-task-11-x')
        for task in ('task-11', 'task-*'):
            with self.subTest(task=task), self.assertRaises(lot.LotError):
                lot.checkout_task(task)
        self.assertFalse(lot.STATE.exists())

    def test_the_id_of_a_task_never_catches_a_longer_one(self) -> None:
        placed = lot.checkout_task('task-1')

        self.assertEqual('origin/develop', placed['Api/Mail'])

    def test_a_dirty_clone_refuses_before_any_checkout(self) -> None:
        (self.root / 'Client/Mobile/f.txt').write_text('travail en cours', encoding='utf-8')

        with self.assertRaises(lot.LotError):
            lot.checkout_run(STAGING)

        self.assertEqual(self.heads[('Api/Mail', 'develop')], self.head('Api/Mail'))
        self.assertFalse(lot.STATE.exists())

    def test_next_and_master_are_never_a_target(self) -> None:
        for forbidden in ('next', 'master', 'origin/master'):
            with self.assertRaises(lot.LotError):
                lot.ensure_allowed(forbidden)

    def test_a_second_placement_keeps_the_first_saved_branches(self) -> None:
        lot.checkout_run(STAGING)
        lot.checkout_task('task-11')
        lot.restore()

        self.assertEqual('develop', self.branch('Api/Mail'))

    # --- les tasks du lot, et leurs PR ----------------------------------------------------------

    def test_the_tasks_of_a_run_are_the_done_tasks_carrying_its_lot_field(self) -> None:
        tasks = self.root / 'tasks'
        tasks.mkdir()
        (tasks / 'done-task-10_a.md').write_text(f'# t\n**Repos**: api-mail\n**E2E**: lot — {STAGING}\n', encoding='utf-8')
        (tasks / 'done-task-12_b.md').write_text(f'# t\n**E2E**: lot — {STAGING}\n', encoding='utf-8')
        (tasks / 'done-task-13_c.md').write_text('# t\n**E2E**: lot — forge/staging-autre\n', encoding='utf-8')
        (tasks / 'wip-task-11_d.md').write_text(f'# t\n**E2E**: lot — {STAGING}\n', encoding='utf-8')

        self.assertEqual(['task-10', 'task-12'], [t for t, _ in lot.tasks_of(STAGING)])

    def test_release_swaps_the_label_on_every_pr_of_the_task(self) -> None:
        task = self.root / 'done-task-10_a.md'
        task.write_text('''## PRs

- `api-mail` : https://github.com/org/HealthPlatform.Api.Mail/pull/401 — label `awaiting-e2e-lot`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12400 — label `awaiting-e2e-lot`

## Timings
''', encoding='utf-8')
        calls = []

        lot.release(task, runner=lambda args: calls.append(args) or 0)

        self.assertEqual([
            ['gh', 'pr', 'edit', 'https://github.com/org/HealthPlatform.Api.Mail/pull/401',
             '--remove-label', 'awaiting-e2e-lot', '--add-label', 'awaiting-human-merge'],
            ['bash', 'Tools/azdo/pr.sh', 'label', '12400', 'awaiting-human-merge'],
            ['bash', 'Tools/azdo/pr.sh', 'unlabel', '12400', 'awaiting-e2e-lot'],
        ], calls)


if __name__ == '__main__':
    unittest.main()
