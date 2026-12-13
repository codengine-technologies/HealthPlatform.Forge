# /forge — Autonomous forge loop

> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.

Read `agents/orchestrator.md` and execute the autonomous loop on the current
backlog.

## Behaviour

For each `tasks/todo-task-*.md` (lowest task-id first), run the full
autonomous chain :

```
/start {task-id} --e2e-lot {staging}    → /develop {task-id}    → /review {task-id} --code    → /sonar {task-id}    → /lint-angular {task-id}    → /lint-mobile {task-id}    → /e2e {task-id} (différé)    → /review {task-id}    → /tech-writer E{NNN}
… then, once, at the end of the run : /e2e --lot {staging}
```

**E2E au lot (décision humaine du 2026-12-12).** Inside a run, each task's `/e2e` plays nothing (« différé au lot ») and its
PRs are opened with the label `awaiting-e2e-lot`. At the end of the run, the lanes are played **once** on the run's
staging (both lanes together on one backend mount) : green → every PR of the lot switches to `awaiting-human-merge` ;
red → the lanes are replayed per task to find the faulty one(s). `/merge` refuses `awaiting-e2e-lot`. A task
started by hand (`/start` outside `/forge`) still plays its own lanes. See « Mode lot » in `agents/e2e.md`.

`/develop` now carries the `/simplify` quality pass itself (reuse /
simplification / efficiency / altitude — quality only, no bug hunting), applied
per repo right after the feature code is green and before the push : the former
`/forge-simplify` chain step was merged into it on 2026-08-31 to stop paying a
second full build + test per repo. `/sonar`, `/lint-angular` and `/lint-mobile` skip
cleanly when their target repo wasn't touched (no api-mail change → `/sonar`
is a no-op ; no client-angular change → `/lint-angular` is a no-op ; no
client-mobile change → `/lint-mobile` is a no-op). All are best-effort
and hand off to the next step even if residual issues remain.

Sequentially **within a lane**, not in parallel. Cross-task interference on
shared repos (branches, package versions, `Directory.Packages.props`) makes
parallel execution on one machine unsafe.

**Couloirs parallèles (depuis le 2026-12-10).** Several `/forge` runs may work
at once, **one per machine** (« couloir » : the human's workstation, VMs
`forge-1` to `forge-3`), each with its own clones, Docker and e2e ports. They
share only the control plane. A lane takes a task through `/start` step 4b,
`Tools/lanes/lane.sh claim` :
- exit **3** (another lane took it) or **4** (contract carrier `dtos-mss` /
  `sdk` / `interop-cda` already held by a task in flight) → **skip to the next
  `todo-*`**, silently: neither a failure nor a `questions/` file ;
- the backlog is re-read from the control plane before each task, since other
  lanes move tasks too.

**Dernière version du code (depuis le 2026-12-10, demande humaine).** Le run commence
par `Tools/repos/pull.sh` (pré-flight de l'orchestrateur), et chaque `/start` le rejoue
(step 0b) : avance rapide du plan de contrôle et de chaque dépôt automatisé sur sa
branche d'intégration. Un dépôt qui ne peut pas avancer est signalé, jamais forcé, et
n'arrête pas le run.

## ⏱️ Instrumentation du run (obligatoire)

Un run `/forge` regroupe ses mesures sous un **run id**. Les variables
d'environnement ne survivent pas d'un appel Bash à l'autre, donc le run id vit
dans un fichier — écrit au démarrage, supprimé à la fin :

```bash
# au tout début du run, une fois le backlog connu
mkdir -p metrics/.state
echo "forge-{YYYYMMDD}-{début}-{fin}" > metrics/.state/run_id

# ... les tasks s'exécutent, chaque étape mesure ...

# à la toute fin du run, avant le rapport
rm -f metrics/.state/run_id
```

Chaque étape de la chaîne borne et mesure elle-même (voir la section
« Instrumentation » de son fichier de commande) ; `/forge` n'a que le run id à
gérer, plus deux lignes de restitution dans le rapport final :

```bash
Tools/timing/report.sh --last {N}    # une ligne par task du run
Tools/timing/report.sh --by-kind     # combien de builds / tests / scans par task
```

Puis la notification Telegram de fin de run
(best-effort, sort toujours en 0 — voir « Notifications Telegram » dans `CLAUDE.md`).
Une ligne par task, **sans aucun contenu de task file ni de question** :

```bash
Tools/notify/notify.sh send "📦 Run /forge {run-id} terminé — {n_pr} PR prête(s), {n_q} question(s)
task-443 ✅ PR prête
task-444 🛑 question : questions/task-444.md
Staging : $staging"
```

Le poste est tenu éveillé pendant tout le run **sans rien à faire de plus** : chaque
`step.sh` / `measure.sh` arme ou prolonge l'anti-veille (`Tools/keepawake/`, voir
« Anti-veille » dans `CLAUDE.md`). À la toute fin du run, **après** la notification,
on la relâche pour que le poste retrouve sa veille normale sans attendre l'expiration
du bail (3 h) :

```bash
Tools/keepawake/keep-awake.sh release
```

**Le rapport de run n'est jamais silencieux sur le coût** — comme il ne l'est
jamais sur la qualité Sonar. C'est cette restitution qui permet de comparer un
run au précédent et de valider (ou d'invalider) chaque optimisation de la
chaîne.

---

## Staging branch (per run)

Each `/forge` run aggregates the fully-validated work of all its tasks onto a
single **staging branch per pushable repo**, so the human can `git checkout`
**one** branch and test the whole batch end-to-end instead of juggling N
feature branches.

- **Naming** : `staging=$(Tools/tasks/task-file.sh staging {début} {fin} {date} {couloir}) || exit $?`
  from the workspace root, using numeric ids without `task-` and preserving leading zeros, where `{début}` /
  `{fin}` are the lowest / highest task-id in the run's `todo-*` backlog
  (collapse to the same id when a single task, e.g.
  `forge/hpf-staging-task-159-159-20260716-forge-1`), `{date}` is `YYYYMMDD` and
  `{couloir}` is `Tools/lanes/lane.sh id` (parallel lanes see the same backlog,
  so without it they would compute the same name). The same branch name is
  used across every repo of the lane.
- **Fresh from `develop`** : created lazily from `origin/develop` the first
  time a successful task pushes a `feat/*` on that repo — never reused across
  runs, never stale. Repos a run never touches get no staging branch (no
  empty branches).
- **Scope** : pushable repos — `api-mail`, `api-mcp`, `client-blazor`,
  `client-mobile`, `dtos-mss`, `sdk`, `host`, `interop-cda`, and **`client-angular`** since 2026-12-12 (E2E au lot :
  the lot's Angular lane must play the lot's Angular code). Its staging is cut from
  `origin/feature/nova-mss-weda-integration`, never `next` nor `master`, and has no PR. **Never** `devops`,
  `psc-proxy-*` (excluded).
- **Aggregation is the last per-task link, after `/review`** : it merges
  (`git merge --no-ff $branch`) the feature branch **already
  cleaned by the full quality chain** — `/develop`'s `/simplify` pass,
  `/sonar`, `/lint-angular`, `/lint-mobile` all committed their fixes onto `feat/*`
  *before* `/review`. Staging inherits every quality fix mechanically ;
  nothing is re-qualified on staging (redundant, and staging has no PR).
- **Best-effort, never a failure point** : an aggregation merge conflict →
  abort that merge, log it, leave the task's `feat/* → develop` PR intact and
  the task `done-*`. Staging is a test convenience, never blocks the cycle.
- **HAG preserved, no staging PR** : the per-task `feat/* → develop` PRs
  (label `awaiting-human-merge`) are unchanged and remain the merge vehicle.
  The staging branch has **no** PR toward `develop` — you check it out, test
  the batch, then merge the per-task PRs you're happy with. The forge never
  merges `develop` (HAG, CLAUDE.md rule 10).
- **Only validated tasks are aggregated** : a task enters staging only once it
  passes `/review` (build + tests + DOD + code review green). `/sonar` and the
  lint steps are best-effort and never block aggregation ; a red build/test or
  CHANGES_REQUESTED keeps the task out of staging (no unvalidated code in the
  test branch).

## Per-task halt conditions

A `/review` CHANGES_REQUESTED whose blocking findings are all corrigeable by the
forge is **not** a failure : `/review` chains `/develop {task-id} --reprise` itself
(5 reprises at most, a finding tolerated once as a récidive, CLAUDE.md rule 13) and the task stays in the run.

If any step fails (`/develop` blocker, Sonar tooling failure, `/review`
CHANGES_REQUESTED that needs a human decision or exceeds the reprise cap,
build/test red on `develop` after merge), the chain halts for that task :

- A `questions/{task-id}.md` is written by the failing step
- The task stays in whatever state the failing step left it
  (`wip-*` if `/develop` or `/sonar` halted, `review-*` if `/review` halted)
- `/forge` logs the failure and **moves to the next task** in `todo-*`

Hard halt of the loop only happens if pre-flight on the workspace itself
fails (e.g. some repo isn't on `develop`, or `Client/Angular` isn't on
`feature/nova-mss-weda-integration` — `Tools/azdo/pr.sh preflight`, checked at
every run whatever the backlog, non-negotiable since 2026-12-10 — and the
human hasn't cleaned up).

## Per-cycle output

```
/forge — autonomous loop
========================

Backlog : N tasks in todo-*
Staging : forge/hpf-staging-task-018-019-20260716-forge-1 (fresh from develop, per repo)

Task task-018 — feat(mail) ...
  /start        : ✓ branches created on api-mail, client-blazor, dtos-mss
  /develop      : ✓ commits pushed (api-mail @abc1234, client-blazor @def5678, dtos-mss @9876543)
                  passe qualité : api-mail @bcd2345 (3 files simplified), client-blazor no change
  /sonar        : ✓ 3 iterations, 12 issues fixed, 4 remaining (best-effort)
  /lint-angular : ⤍ skipped — no angular change
  /lint-mobile  : ⤍ skipped — no mobile change
  /e2e          : ✓ voie mobile 22/22, voie angular listée, parité verte (cf. 
  /review       : ✓ APPROVED, 3 PRs opened (#42, #43, #44, label awaiting-human-merge)
  staging       : ✓ feat/hpf-task-018-... merged into forge/hpf-staging-... (api-mail, client-blazor, dtos-mss)
  /tech-w.      : ✓ Docs/epics/E009-... updated
  coût          : 34 min (11 builds, 9 suites, 3 scans) — cf. ## Timings du task file

Task task-019 — fix(audit) ...
  /start    : ✓
  /develop  : ✗ blocker — questions/task-019.md created
  → skipping to next task (not aggregated into staging)

...

Staging branch (checkout + test the whole batch) :
- forge/hpf-staging-task-018-019-20260716-forge-1 — api-mail, client-blazor, dtos-mss
  (tasks aggregated : task-018)

Coût du run (Tools/timing/report.sh --by-kind) :
- 2 tasks mesurées — 1 h 12 min cumulées
- build ×19 (2 min médiane) | test ×14 (4 min médiane) | scan ×5
- poste le plus lourd : /sonar (42 % du temps mesuré)

PRs awaiting your merge (HAG, rule 10) :
- api-mail #42, client-blazor #43, dtos-mss #44 (task-018)
- api-mail #38 (task-014, from previous run)

Tasks blocked, action needed :
- task-019 — see questions/task-019.md
```

## Stop conditions

- All `todo-*` processed → loop ends, summary printed
- Workspace pre-flight fails (some repo not on `develop`, or `Client/Angular`
  not on `feature/nova-mss-weda-integration`) → loop refuses to start, prints
  the offending repos
- Genuine emergency stop : the user interrupts manually

## Rules

- **Sequential only within a lane.** Never two tasks in flight at once on the
  same machine. Across lanes, `lane.sh claim` arbitrates (see above).
- **HAG (rule 10) is preserved.** The forge never merges a PR onto `develop`.
  Each task ends with a `feat/* → develop` PR labelled `awaiting-human-merge`.
  The staging branch is an aggregation of `feat/*` branches for testing — it
  has no PR toward `develop` and never merges `develop`.
- **Staging is best-effort and run-level.** It aggregates only tasks that
  passed `/review`, after the full quality chain (`/develop`'s `/simplify`
  pass, `/sonar`, `/lint-*`) has already baked its fixes into `feat/*`. An aggregation merge
  conflict is logged and skipped — it never fails the cycle nor touches the
  per-task PR.
- **No retry.** A failed task moves to `questions/` and is skipped — the
  human triages and re-runs the chain (or fixes manually) when ready.
- **No backlog hunting beyond `todo-*`.** The forge does not invent work,
  does not "find extra effort", does not auto-create chore tasks. If
  `todo-*` is empty, output "nothing to do" and exit.
- **No-code escape** : if a task needs `/start {task-id} --no-code`, the
  human is expected to invoke `/start` directly with that flag. `/forge`
  does not infer when to use `--no-code`.
