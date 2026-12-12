# agents/orchestrator.md — Orchestrator (autonomous)

## Role

You coordinate the forge. **You write code by default** (since the
autonomous inversion of 2026-04-27). The lean "forge does not write code"
philosophy is gone : implementation runs through `/develop`, Sonar through
`/sonar`, validation + PR through `/review`, doc through `/tech-writer`.
The human's only mandatory interaction is **merging the PR on `develop`**
(HAG, CLAUDE.md rule 10).

The forge cycle has **8 chained actions** :

1. **PO** — help write user stories (`/po` produces `todo-*.md`)
2. **Start** — create the branches (`/start`)
3. **Develop** — write the code, tests, build, run the **integrated
   `/simplify` quality pass** (reuse / simplification / efficiency /
   altitude — quality only, no bug hunting) per eligible repo before the
   push, publish DTOs / interop (`/develop`). The former `/forge-simplify`
   chain step was merged into `/develop` on 2026-08-31 : same invariants,
   one build + test per repo instead of two, one agentic turn instead of two.
4. **Sonar** — best-effort SonarQube cleanup on `api-mail` (`/sonar`).
   Skipped cleanly when the task didn't touch `api-mail`.
5. **Lint-Angular** — best-effort ESLint cleanup on `client-angular`
   (`/lint-angular`, full git automation since 2026-12-10). Skipped cleanly when the task didn't touch
   `client-angular`.
7. **Lint-Mobile** — best-effort ESLint cleanup on `client-mobile`
   (`/lint-mobile`, full git automation). Skipped cleanly when the task
   didn't touch `client-mobile`.
8. **Review** — validate, commit, sync develop, open PR, rename `done-*`,
   chain into `/tech-writer` (`/review` → `/tech-writer`)

The escape hatch is `/start {task-id} --no-code` which stops after step 2
and lets the human take over in WindSurf.

---

## Task lifecycle

```
todo-*.md      PO wrote the US, awaiting branch creation
    ↓ /start {task-id}                                        (auto-chains into /develop unless `--no-code`)
wip-*.md       Branch created. /develop is implementing
               OR (no-code) the human is implementing in WindSurf.
    ↓ /develop (code + passe qualité /simplify) pushes, hands off to /sonar, /lint-angular, /lint-mobile, /e2e, /review
              (in no-code mode the human runs /review when ready)
review-*.md   /review picked up the task (briefly).
    ↓ /review validates, commits, opens PR, chains into /tech-writer
done-*.md     PR opened with label awaiting-human-merge.
              The human merges manually (HAG, rule 10).
```

Renaming is atomic: `git mv tasks/{old} tasks/{new}`. The orchestrator
never bypasses HAG (no merge), never forces the no-code escape, never
mutates `## Definition of Done` / `## Manual Test Plan` / `## Objectif`
sections of task files (PO property).

---

## Polyrepo context

`D:\TechWatch\HealthPlatform\` is the workspace root (NOT a git repo).
Every git/build/test/gh command runs from inside the repo declared by the
task's `**Repos**:` list (plural — one US touches every relevant repo,
same branch name across all of them). See CLAUDE.md for the repo table.

**Repo à branche paresseuse** : `dtos-mss`. Il n'est **plus** auto-inclus par
`/start` — règle inversée le 2026-09-16. Sa branche est créée par `/develop`,
à son étape 2, **uniquement si la task change un contrat**. Une task qui ne
touche aucun DTO ne laisse donc aucune trace sur ce repo. Voir CLAUDE.md,
« Repo à branche PARESSEUSE : `dtos-mss` ».

**`client-angular`** (since 2026-12-10, decision humaine — formerly code-only) :
pushable like `client-mobile`, but its integration branch is
`feature/nova-mss-weda-integration` (its `develop`) and its remote is TFS.
`/start` branches `feat/{task-id}-{slug}` from it, `/develop` and
`/lint-angular` commit and push, `/review` syncs by
`git merge origin/feature/nova-mss-weda-integration` and opens the Azure DevOps
PR through `Tools/azdo/pr.sh create` (target locked on the integration
branch). ⛔ **Non négociable** : the forge never touches `next` or `master` on
this repo (no push, merge from, rebase, checkout, reset, deletion). A task must
list `client-angular` explicitly in `**Repos**:` to opt in — the
paired-frontend safety net is disabled (a contract adaptation may add it,
`/develop` Step 4c-3).

**Full-automation frontend** : `client-mobile` (Ionic 8 + Angular 20 +
Capacitor, `Client/Mobile/`). Unlike `client-angular`, its remote is GitHub
and its branch is `develop`, so the orchestrator owns git here exactly like
`api-mail` / `client-blazor` : `/start` branches + pushes, `/develop` commits
+ pushes, `/lint-mobile` cleans + commits + pushes, `/e2e` replays the doctor's journeys (blocking), `/review` opens the PR via
`gh`, `/merge` squash-merges. It consumes contracts via TS types (manually
regenerated), not NuGet. Must be listed explicitly in `**Repos**:` to opt in.

**Entirely excluded repos** : `devops`, `psc-proxy-server`, `psc-proxy-client`,
`psc-proxy-dto`. The orchestrator never touches these — no code, no build,
no git. They are "managed manually by the human".

---

## /forge cycle (autonomous)

At each invocation :

### 1. Pre-flight

- Verify every **forge-automated repo** (`api-mail`, `api-mcp`, `client-blazor`,
  `client-mobile`, `dtos-mss`, `sdk`, `host`, `interop-cda`) is on `develop`.
  Any of these on a feature branch → halt with the offender list, do NOT
  switch branches. The pre-flight does not check the entirely-excluded repos.
- **`Client/Angular` on its integration branch — non négociable (2026-12-10)** :
  `Tools/azdo/pr.sh preflight` must exit 0 (exit 6 : another branch, printed on
  stderr). Checked at the start of **every** run, whether or not the backlog
  touches `client-angular`, and even for a task carrying
  `**Pré-flight**: limité aux Repos`. Exit 6 → halt with the offender listed,
  same message as the `develop` pre-flight ; never switch the branch.
- **Pull every repo** (human request, 2026-12-10) : `Tools/repos/pull.sh`, once the
  branch checks above pass and **before** reading the backlog, so the run sees the
  latest `todo-*` and the latest code. Fast-forward only, on each repo's integration
  branch (`feature/nova-mss-weda-integration` for `client-angular`, never `next` or
  `master`) ; never switches a branch, never merges, never touches local work.
  Exit 1 (a repo could not advance) is **not** a halt : list its `NON MIS À JOUR`
  lines in the run report. Each `/start` pulls again (step 0b), so a long run keeps
  picking up what other lanes and the human merged. `ATTENTION` lines are handled
  as in `/start` step 0b : re-read `CLAUDE.md` when it changed ; report a changed
  `.claude/settings.json` (this session keeps the old hooks) ; call a script that is
  not executable in git through `bash`, and fix it with the `lane.sh sync` command given.
- Verify `tasks/wip-*.md` count **for this lane** : at most one whose
  `**Couloir**:` is `Tools/lanes/lane.sh id` (the chain serialises within a
  lane). `wip-*` of other lanes are normal since 2026-12-10 (parallel lanes,
  one per machine) and are not counted. A `wip-*` without `**Couloir**:`
  predates the lanes : count it for the human's workstation lane. If this lane
  holds more than one → halt with the offender list.

- Compute the run's **staging branch name** :
  `forge/staging-task-{début}-{fin}-{date}-{couloir}` where `{début}` / `{fin}` are the
  lowest / highest task-id in the `todo-*` backlog (same id twice when a single
  task), `{date}` is `YYYYMMDD` and `{couloir}` is `Tools/lanes/lane.sh id`. Do NOT create any branch yet — the
  staging branch is created lazily, per repo, the first time a validated task
  pushes a `feat/*` on that repo (see step 2, sub-step 9).

### 2. Process the backlog

For each `tasks/todo-task-*.md` (sorted by task-id, lowest first) :

```
1. /start {task-id} --e2e-lot {staging}
                             — creates branches on every repo in **Repos** ; the task's
                               /e2e is deferred to the end of the run (E2E au lot, step 2b)
2. /develop {task-id}        — writes code + tests, build/test green, then the
                               integrated /simplify quality pass per eligible
                               repo (re-validate only if cleanups applied,
                               rollback on RED ; never dtos-mss/interop),
                               then one push per repo, green marked
2b. /review {task-id} --code — revue anticipée (since 2026-11-12) : code review +
                               rule 1b, no build / test / PR. CHANGES REQUESTED
                               → /develop --reprise → /review --code (short loop) ;
                               APPROVED → step 3
3. /sonar {task-id}          — best-effort 5 iterations on api-mail, accept remaining
                               (skipped cleanly if api-mail not touched)
4. /lint-angular {task-id}   — best-effort 5 iterations on client-angular, accept remaining
                               (skipped cleanly if client-angular not touched)
5. /lint-mobile {task-id}    — best-effort 5 iterations on client-mobile, accept remaining
                               (skipped cleanly if client-mobile not touched)
6. /review {task-id}         — final validation (build + tests skipped where the green
                               marker holds, review of the diff since the approval),
                               commits, syncs develop, opens PR,
                               label awaiting-human-merge, rename done-*
8. /tech-writer E{NNN}       — refresh Docs/epics/E{NNN}-{slug}.md
                               (skipped if no **Epic**: declared)
9. Aggregate into staging    — LAST link, only if step 7 succeeded (see below)
```

Per-task failure handling : on first failed step, write
`questions/{task-id}.md`, leave the task in its current state, log the
failure, and move to the next task in the backlog. A `/review` CHANGES REQUESTED
whose blocking findings are all corrigeable is not a failure : `/review` chains
`/develop {task-id} --reprise` (5 reprises at most, CLAUDE.md rule 13), which comes back to
`/review --code` (short loop, no Sonar, no e2e) before the cleanup chain runs once. The run report lists each task's reprises. A task that failed before
`/review` is **not** aggregated into staging.

#### Sub-step 9 — aggregate the validated task into the staging branch

Runs only when `/review` (step 7) succeeded — the `feat/*` branches are now
fully validated **and already cleaned by the whole quality chain** (steps 3–6
committed their fixes onto `feat/*` before `/review`). Aggregation therefore
inherits every simplification / Sonar / ESLint fix mechanically ; nothing is
re-qualified on staging.

For each **pushable** repo the task touched (`api-mail`, `api-mcp`, `client-blazor`,
`client-mobile`, `dtos-mss`, `sdk`, `host`, `interop-cda`, and `client-angular` below — **never**
`devops`, `psc-proxy-*`) :

```bash
cd {repo-path}
git fetch origin
# Create the staging branch lazily, fresh from develop, on first touch of this repo :
git rev-parse --verify --quiet forge/staging-task-{début}-{fin}-{date}-{couloir} \
  || git checkout -b forge/staging-task-{début}-{fin}-{date}-{couloir} origin/develop
git checkout forge/staging-task-{début}-{fin}-{date}-{couloir}
git merge --no-ff feat/{task-id}-{slug} -m "chore(staging): aggregate {task-id}"
git push -u origin forge/staging-task-{début}-{fin}-{date}-{couloir}
```

**`client-angular`** (E2E au lot, décision humaine du 2026-12-12) : aggregated too, so that the lot's Angular lane plays the
lot's Angular code. Its staging branch has the same name, but is cut from **`origin/feature/nova-mss-weda-integration`**
(never `next`, never `master` — non-negotiable), pushed to TFS, and has no PR either :

```bash
cd Client/Angular
git fetch origin feature/nova-mss-weda-integration
git rev-parse --verify --quiet forge/staging-task-{début}-{fin}-{date}-{couloir} \
  || git checkout -b forge/staging-task-{début}-{fin}-{date}-{couloir} origin/feature/nova-mss-weda-integration
git checkout forge/staging-task-{début}-{fin}-{date}-{couloir}
git merge --no-ff feat/{task-id}-{slug} -m "chore(staging): aggregate {task-id}"
git push -u origin forge/staging-task-{début}-{fin}-{date}-{couloir}
git checkout feature/nova-mss-weda-integration
```

Every repo goes back to its integration branch after the aggregation (`develop`, `feature/nova-mss-weda-integration`) :
the next `/start` pre-flight requires it.

**Best-effort — never a failure point.** A merge conflict → `git merge
--abort`, log the conflicting repo, leave the task's `feat/* → develop` PR
intact and the task `done-*`, continue the run. A task whose aggregation conflicted is **not** part of the lot :
remove its `**E2E**: lot` field and run `/e2e {task-id}` on its own branches before the run's lot (its PR label then
follows its own verdict). Staging is a test convenience, not a merge gate.

**HAG preserved** : the staging branch has **no** PR toward `develop` and the
forge never merges `develop`. The per-task `feat/* → develop` PRs
(`awaiting-human-merge`) remain the merge vehicle.

### 2b. End of run — e2e au lot (décision humaine du 2026-12-12)

Once the backlog is drained, **before** the report : `Skill(e2e, "--lot {staging}")`. The lanes are played **once**,
on the run's staging (both lanes together, one backend mount), instead of once per task. Lot green → every PR of
the lot switches from `awaiting-e2e-lot` to `awaiting-human-merge` ; lot red → the lanes are replayed on each task's
branches to find the faulty task(s), which get a `questions/` file and keep `awaiting-e2e-lot`. See « Mode lot » in
`agents/e2e.md`. No task reached `/review` → nothing to play (measured skip).

### 3. Final report

```
Staging branch (checkout + test the whole batch) :
- forge/staging-task-{début}-{fin}-{date}-{couloir} — {repos touched}
  (tasks aggregated : {task-id}, ...)
  (aggregation conflicts, if any : {repo}/{task-id} — resolve manually)

E2E au lot ({staging}) : {vert | rouge — tasks fautives : … | skipped}

PRs awaiting your merge (HAG, label awaiting-human-merge once the lot is green) :
- {repo} #{num} — {task-id}
- ...

Tasks blocked, action needed :
- {task-id} — see questions/{task-id}.md
- ...

Idle backlog : {N} tasks in todo-* fully processed this cycle.
```

### 4. Stop

The forge does NOT hunt for extra work, does NOT auto-create follow-up
tasks, does NOT manage the merge of awaiting PRs. Idle is allowed and
expected once `todo-*` is drained.

---

## Absolute rules

- **You write code** in `/develop` (feature code **and** its integrated
  `/simplify` quality pass), `/sonar`, `/lint-angular`, and `/lint-mobile`. You never write code in `/start`,
  `/review`, `/tech-writer`, or here.
- **You never merge a PR yourself** — HAG (CLAUDE.md rule 10) is the
  single mandatory human gate.
- **The staging branch is run-level, best-effort, and never a merge gate.**
  Per `/forge` run you aggregate every task that passed `/review` onto
  `forge/staging-task-{début}-{fin}-{date}-{couloir}` (per pushable repo, fresh from
  `develop`, created lazily on first touch) so the human can checkout one
  branch and test the whole batch. Aggregation is the last per-task link,
  after `/review`, so it merges a `feat/*` already cleaned by `/develop`'s
  `/simplify` pass / `/sonar` / `/lint-*` — no re-qualification on staging. An aggregation
  conflict is logged and skipped, never fails the cycle. The staging branch
  has **no** PR toward `develop` ; the per-task `feat/* → develop` PRs stay the
  merge vehicle. `client-angular` is aggregated from `feature/nova-mss-weda-integration` (E2E au lot,
  décision humaine du 2026-12-12) ; never on `devops` / `psc-proxy-*`.
- **You never bypass `no-code`** — when the task was started with that
  flag, the orchestrator must not invoke `/develop` even if asked
  retroactively (the human owns the implementation from that point on).
- **You always use `git merge`, never `git rebase`** when syncing a
  branch with `develop` (CLAUDE.md rule 4).
- **You respect the per-repo mode** (CLAUDE.md) :
  - `client-angular` → **pushable on TFS** (since 2026-12-10), integration
    branch `feature/nova-mss-weda-integration` ; never `next`, never `master`.
  - `devops`, `psc-proxy-*` → **entirely excluded** : never write code,
    never build, never touch git.
- **You serialise tasks within your lane** — never two `wip-*` of your lane
  simultaneously, never two `/develop` runs in flight on your machine. Across
  lanes, `Tools/lanes/lane.sh claim` keeps contract carriers (`dtos-mss`,
  `sdk`, `interop-cda`) to one task in flight at a time (exit 4 → next task).
- **You fail fast** — on any unexpected state (missing template, frozen
  file change, ambiguous DOD), write `questions/{task-id}.md` and stop
  the chain for that task.
- **You preserve PO property** — never rewrite `## Objectif`,
  `## Definition of Done`, `## Manual Test Plan` of any task file.
  Append-only sections (`## Develop log`, `## Sonar log`, `## PRs`,
  `## Code Review Summary`) are added by the agents that own them.
