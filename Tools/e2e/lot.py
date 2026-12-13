#!/usr/bin/env python
"""E2E au lot : les voies se jouent une fois en fin de run /forge, sur la staging du run (décision humaine du 2026-12-12).

Dans un run /forge, chaque task porte `**E2E**: lot — {staging}` : son /e2e ne joue aucune voie, et /review ouvre ses PR
avec le label `awaiting-e2e-lot`, que /merge refuse. En fin de run, `/e2e --lot {staging}` joue les voies une fois sur
la staging (api-mail, client-mobile et client-angular agrégés) :
- vert : le label de chaque PR du lot passe à `awaiting-human-merge` ;
- rouge : les voies sont rejouées sur les branches de chaque task, pour trouver la ou les tasks fautives.

Cet outil ne fait que la mécanique, sans jamais rien écrire dans un dépôt :

    python Tools/e2e/lot.py tasks --run {staging}         # les tasks du lot (done-*, champ E2E lot)
    python Tools/e2e/lot.py checkout --run {staging}      # chaque clone sur la staging (détaché), sinon son intégration
    python Tools/e2e/lot.py checkout --task {task-id}     # chaque clone sur la branche de la task, sinon son intégration
    python Tools/e2e/lot.py restore                       # chaque clone remis sur la branche d'avant
    python Tools/e2e/lot.py release --task {task-id}      # labels des PR : awaiting-e2e-lot → awaiting-human-merge

Les clones sont placés en HEAD détachée sur la ref d'origin : aucune branche locale n'est créée, déplacée ni supprimée.
Un clone dont l'arbre est sale refuse tout (code 3), avant le moindre checkout. `next` et `master` ne sont jamais une
cible (client-angular, non négociable). Tests : python -m unittest Tools/e2e/test_lot.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / 'metrics' / '.state' / 'e2e-lot.json'

# Les dépôts que couvrent les voies e2e, et leur branche d'intégration.
REPOS = [
    ('api-mail', 'Api/Mail', 'develop'),
    ('client-mobile', 'Client/Mobile', 'develop'),
    ('client-angular', 'Client/Angular', 'feature/nova-mss-weda-integration'),
]

LOT_LABEL = 'awaiting-e2e-lot'
HUMAN_LABEL = 'awaiting-human-merge'
FORBIDDEN = {'next', 'master'}


class LotError(Exception):
    """Un refus : clone sale, cible interdite, aucun état à restaurer."""


def git(path: Path, *args: str) -> str:
    done = subprocess.run(['git', '-C', str(path), *args], capture_output=True, text=True, encoding='utf-8')
    if done.returncode != 0:
        raise LotError(f'git {" ".join(args)} ({path.name}) : {done.stderr.strip()}')
    return done.stdout.strip()


def ensure_allowed(ref: str) -> None:
    """Jamais `next` ni `master`, sous quelque forme que ce soit (client-angular, décision humaine du 2026-12-10)."""
    if ref.removeprefix('origin/') in FORBIDDEN:
        raise LotError(f'cible interdite : {ref}')


def remote_branch(path: Path, pattern: str) -> str | None:
    """La première branche d'origin dont le nom suit le motif (glob git), ou None."""
    found = git(path, 'branch', '-r', '--list', f'origin/{pattern}').split()
    return found[0] if found else None


def place(targets: dict[str, str | None]) -> dict[str, str]:
    """Chaque clone sur sa cible (ref d'origin, détachée), sinon sur origin/{intégration}. Rien ne bouge si un clone est sale."""
    for _, path, _ in REPOS:
        if git(ROOT / path, 'status', '--porcelain'):
            raise LotError(f'{path} : arbre de travail modifié, rien n\'est placé')
    if not STATE.exists():
        saved = {path: git(ROOT / path, 'rev-parse', '--abbrev-ref', 'HEAD') for _, path, _ in REPOS}
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(saved, indent=2), encoding='utf-8')
    placed = {}
    for _, path, integration in REPOS:
        ref = targets.get(path) or f'origin/{integration}'
        ensure_allowed(ref)
        git(ROOT / path, 'checkout', '-q', '--detach', ref)
        placed[path] = ref
    return placed


def fetch_all() -> None:
    for _, path, _ in REPOS:
        git(ROOT / path, 'fetch', '-q', '--prune', 'origin')


def checkout_run(staging: str) -> dict[str, str]:
    """Le lot : la staging du run dans chaque dépôt qui en a une, la branche d'intégration ailleurs."""
    ensure_allowed(staging)
    fetch_all()
    return place({path: remote_branch(ROOT / path, staging) for _, path, _ in REPOS})


def checkout_task(task: str) -> dict[str, str]:
    """Une task du lot : sa branche actuelle ou historique dans chaque dépôt qui en a une, la branche d'intégration ailleurs."""
    if not re.fullmatch(r'task-[0-9]+', task):
        raise LotError(f'identifiant invalide : {task}')
    fetch_all()
    targets = {}
    for _, path, _ in REPOS:
        # Le « - » qui suit l'identifiant empêche task-1 d'attraper task-11.
        patterns = [f'origin/{kind}/{prefix}{task}-*'
                    for kind in ('feat', 'fix', 'chore') for prefix in ('hpf-', '')]
        refs = git(ROOT / path, 'branch', '-r', '--list', *patterns).split()
        if len(refs) > 1:
            raise LotError(f'{path} : plusieurs branches pour {task} : {refs}')
        targets[path] = refs[0] if refs else None
    return place(targets)


def restore() -> dict[str, str]:
    """Chaque clone remis sur la branche notée avant le premier placement ; l'état est effacé."""
    if not STATE.exists():
        raise LotError('aucun placement à défaire')
    saved = json.loads(STATE.read_text(encoding='utf-8'))
    for path, branch in saved.items():
        git(ROOT / path, 'checkout', '-q', branch)
    STATE.unlink()
    return saved


def tasks_of(staging: str) -> list[tuple[str, Path]]:
    """Les tasks done-* qui portent le champ `**E2E**: lot — {staging}`, par numéro croissant."""
    field = re.compile(r'^\*\*E2E\*\*: lot — ' + re.escape(staging) + r'(\s|$)', re.M)
    found = []
    for path in (ROOT / 'tasks').glob('done-task-*.md'):
        if field.search(path.read_text(encoding='utf-8')):
            task = re.match(r'done-(task-\d+)', path.name).group(1)
            found.append((task, path))
    return sorted(found, key=lambda t: int(t[0].split('-')[1]))


def release(task_file: Path, runner=None) -> list[list[str]]:
    """Le lot est vert pour cette task : chaque PR de sa section ## PRs passe de awaiting-e2e-lot à awaiting-human-merge."""
    runner = runner or (lambda args: subprocess.run(args, cwd=ROOT).returncode)
    text = task_file.read_text(encoding='utf-8')
    section = text.split('## PRs', 1)[1].split('\n## ', 1)[0] if '## PRs' in text else ''
    calls = []
    for url in re.findall(r'https://\S+', section):
        url = url.rstrip('`).,;')
        azure = re.search(r'dev\.azure\.com/.*/pullrequest/(\d+)', url)
        if azure:
            calls.append(['bash', 'Tools/azdo/pr.sh', 'label', azure.group(1), HUMAN_LABEL])
            calls.append(['bash', 'Tools/azdo/pr.sh', 'unlabel', azure.group(1), LOT_LABEL])
        elif re.search(r'github\.com/.+/pull/\d+', url):
            calls.append(['gh', 'pr', 'edit', url, '--remove-label', LOT_LABEL, '--add-label', HUMAN_LABEL])
    failed = [args for args in calls if runner(args) != 0]
    if failed:
        raise LotError(f'label non basculé : {failed}')
    return calls


def task_file(task: str) -> Path:
    found = sorted((ROOT / 'tasks').glob(f'done-{task}_*.md')) + sorted((ROOT / 'tasks').glob(f'done-{task}.md'))
    if len(found) != 1:
        raise LotError(f'{task} : {len(found)} task file(s) done-*')
    return found[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    p_tasks = sub.add_parser('tasks')
    p_tasks.add_argument('--run', required=True)
    p_co = sub.add_parser('checkout')
    group = p_co.add_mutually_exclusive_group(required=True)
    group.add_argument('--run')
    group.add_argument('--task')
    sub.add_parser('restore')
    p_rel = sub.add_parser('release')
    p_rel.add_argument('--task', required=True)
    args = parser.parse_args()
    try:
        if args.cmd == 'tasks':
            for task, path in tasks_of(args.run):
                print(f'{task} {path.relative_to(ROOT).as_posix()}')
        elif args.cmd == 'checkout':
            placed = checkout_run(args.run) if args.run else checkout_task(args.task)
            for path, ref in placed.items():
                print(f'{path} → {ref}')
        elif args.cmd == 'restore':
            for path, branch in restore().items():
                print(f'{path} ← {branch}')
        else:
            for call in release(task_file(args.task)):
                print(' '.join(call))
    except LotError as error:
        print(f'lot : refus — {error}', file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
