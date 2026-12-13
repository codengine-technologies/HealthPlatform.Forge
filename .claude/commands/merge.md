# /merge — Merge the PRs of a done task and sync `develop`

> `$staging` désigne la staging existante (`forge/hpf-staging-task-…` ou `forge/staging-task-…`), suffixe de couloir conservé.
> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.

Usage : `/merge {task-id} --i-tested` (e.g. `/merge task-017 --i-tested`)

Purpose : once the human has manually validated the US end-to-end (HAG,
CLAUDE.md rule 10) on the PRs opened by `/review`, `/merge` automates the
clean-up : squash-merge each PR, delete the feature branches, sync each
local clone back to `develop`, verify CI is green, and archive the task
file. This shaves the per-task ceremony when a US touches 3+ repos.

**`/merge` is human-triggered only.** It is **not** invoked by the
autonomous chain (`/forge` stops at PR-opening). The forge never merges
on its own — HAG (rule 10) is non-negotiable.

The `--i-tested` flag is mandatory : it is the human's explicit
attestation that they have run the Manual Test Plan and validated the
US. Without it, `/merge` refuses and prints the test plan as a reminder.

See `agents/merge.md` for the agent specification.

## Quick reference

```
/merge task-017 --i-tested
```

Steps (high-level — see the agent file for the full spec) :

1. Read the task file (`Tools/tasks/task-file.sh path {task-id} done` →
   `tasks/done-{task-id}[_{titre}].md`) and parse `## PRs`.
2. Verify safety gates : `--i-tested` present, no `awaiting-us-completion`
   label, no `awaiting-e2e-lot` label (E2E au lot : the run's lanes are not green yet), CI green, no `CHANGES_REQUESTED` review, branch up-to-date with
   `develop`, no uncommitted changes.
   **Nuit e2e** (task-527, gate 2 ter) : `python Tools/e2e/nightly.py merge-check --task-file {task file}` — code 1
   (la dernière nuit complète est rouge) refuse la task, sauf la PR corrective dont le task file porte
   `**Corrige la nuit**: {AAAA-MM-JJ}`. Une nuit outillage, en cours ou absente est signalée sans refus.
3. Squash-merge each pushable PR in topological order
   (`dtos-mss → interop-cda → api-mail → api-mcp → client-blazor → client-mobile`) with
   `gh pr merge --squash` (never `--delete-branch`), revenir sur `develop`,
   puis supprimer la branche **distante ET locale** (`git push origin --delete`
   puis `git branch -D`). Inversé le 2026-09-16 : conserver la branche locale
   faisait refuser le pré-flight du `/start` suivant. `client-mobile` is a normal GitHub PR (merged like the others).
4. **`client-angular`** (Azure DevOps, since 2026-12-10), last in the order :
   `Tools/azdo/pr.sh complete {id}` (squash, deletes the source branch ; refuses
   with code 5 a PR without `awaiting-human-merge`, with `awaiting-us-completion`,
   or whose target is not `feature/nova-mss-weda-integration`), then back on
   `feature/nova-mss-weda-integration` in `Client/Angular`, synced by
   `git merge origin/feature/nova-mss-weda-integration`, and the local
   `feat/*` deleted. ⛔ Never `next`, never `master` (non-negotiable).
5. Wait up to 2 min for CI green on `develop` (rule 5).
6. Move the task with `Tools/tasks/task-file.sh move {task-id} archived` →
   `tasks/archived/archived-{task-id}[_{titre}].md`, title kept
   (creates the `tasks/archived/` subdir if missing) and append a
   `## Merged` section with the squash commit SHAs.
7. **Staging cleanup** : delete the run's staging branch
   `$staging` (remote **and** local) **only if
   the whole run is merged** — no active task file with a numeric id in
   `[début, fin]`. Otherwise keep it. Best-effort, never aborts the merge.
8. Report.

## When NOT to use `/merge`

- If the US is not yet end-to-end testable (rule 11 — wait for all waves
  to be in PR-ready state, then test the assembled US, then `/merge`).
- If you want to merge only some repos and leave others open. `/merge` is
  all-or-nothing per task — partial merges create inconsistent `develop`.
  Merge by hand via `gh pr merge` for that case.
- If the task is still in `wip-*` or `review-*`. Run `/review` first.

## Safety

- `/merge` aborts on the first failing gate and writes
  `questions/merge-{task-id}.md`. No PR is merged unless **all** gates
  pass for **all** pushable PRs.
- Squash-merge only (linear history on `develop`).
- Never force-push, never touch `develop` history.
