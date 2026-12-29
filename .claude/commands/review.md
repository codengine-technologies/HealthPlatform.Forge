# /review — Validate the implementation and open the PR(s)

> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.

Usage :
- `/review {task-id} --code` — **revue anticipée** (since 2026-11-12), invoked by
  `/develop` right after its green : code review only, see « Mode `--code` » below.
- `/review {task-id}` — **validation finale** (e.g. `/review back-clinical-notifications-046`),
  invoked by `/e2e` once the cleanup chain has run on approved code.

## Mode `--code` — revue anticipée (since 2026-11-12)

> Why (CLAUDE.md, « Revue anticipée et marqueur vert ») : on task-449 each CHANGES
> REQUESTED relaunched Sonar, both e2e lanes and two full suites — ≈ 45 min per reprise,
> 8 h 34 of measured cycle. The review now comes **before** them, when it costs least.

Run **only** these steps of the playbook below, on the diff of every touched repo
(`git diff origin/develop...HEAD`, and `git diff` + untracked files for `client-angular`) :

- **4a** — integration-test lock (rule 1b) : behaviour → test → red proof, read in the
  `## Develop log` ;
- **4a bis** — no test file or test class with a generic shared name : a file added by the diff named
  `BugHunterTests.cs`, or a class `BugHunterTests`, is a **corrigeable** finding (`agents/develop.md` Step 4,
  point 2b : file and class named after the behaviour). Task-585 to 589 each added one to the same test
  project, and every merge after the first was an add/add conflict ;
- **4c** — impact on the contract consumers api-mcp, client-mobile, client-angular
  (`contract_impact.py check`), as written in step 4c below ;
- **4d** — the doctor's help sheets (`aide.py check --task`), as written in step 4d below ;
- **4b, DOD clause only** — the journey scenario is in the catalog diff, at the version the
  tests declare (the `## E2E log` does not exist yet : it is checked by the final mode) ;
- **5** — the code review (5.1 to 5.6), by an **independent reviewer** (a sub-agent handed
  the code, not the forge's conclusions), launched as `Agent(subagent_type: "reviewer")` — see
  step 5 ;
- **6** — verdict, triage and automatic reprise, as written below.

**Never** in this mode : build, tests, Sonar, e2e, commit of code, PR (steps 3, 7-12).

**After a reprise** (`**Reprises**: N` ≥ 1), read the **reprise diff first** — the commits and
working-tree changes since the previous pass — and look for what the fix **broke** : the other
callers of a changed method or field, a parser change applied to neighbouring tokens, a shared
filter now read differently. Three of task-449's five passes found a blocker born from the
previous fix (B3 → B4, S4 → B1, S1 → B2). Then check that each listed finding is fixed.
In `api-mail` (MCP `serena-apimail`) and `client-angular` (MCP `serena-angular`), list those other callers with Serena (`s.lsp.find_referencing_symbols` on each
changed method, property or field, CLAUDE.md « Serena ») rather than by `git grep` : exact
references, tests included. Serena unavailable → `git grep`, never a reason to stop. Either way,
write the `Serena : …` line in the `## Code Review Summary` (CLAUDE.md « Serena »).

**After a synchronisation** (since task-539 : the latest pass is `### Passage N (synchronisation …)`
and the `## Develop log` ends with `### Synchronisation N`) : the code of both sides was approved
in its own task. Review **the resolution only**, per merged repo :
`git show --remerge-diff {fusion}` (the merge SHA of the log) shows what the resolution changed
compared to git's automatic merge, conflict by conflict. Look for what it **lost or broke** on each
side : a rule of the task dropped, a rule of `develop` dropped, two guards that no longer fit, a
test of one side deleted or weakened. Also run **4c** (`contract_impact.py check`) : a merge can
change what the consumers read. **Not** in this pass : 4a and 4b (no new behaviour), the review of
code that is not in a resolution. Write `### Passage N (revue de la synchronisation) — APPROVED`
with, for each repo, `approved at` = **the `fusion` SHA of the log** (the head before the merge for
a repo already up to date), never a later head : a commit pushed after the merge (a build fix of
point 4 of `--synchro`, a reprise) is then in the final mode's diff. The final mode reviews the diff since the latest
`approved at`, so the code `{integration}` brought — another task's code, approved in its own
cycle — is never reviewed again here. Or CHANGES REQUESTED : then the findings go through step 6 as an ordinary reprise (`**Reprises**`
+1, `/develop --reprise`, the full chain, Sonar included).

**Outcome** :
- **APPROVED** → write `### Passage N (revue anticipée) — APPROVED` in the `## Code Review
  Summary` with the commit SHA of each repo approved (`approved at`), end the step
  (`step.sh end --step review-code --status ok`), commit the control plane, and invoke the
  first touched cleanup step (routing table below) in the same turn.
- **CHANGES REQUESTED** → step 6 (« Automatic reprise » / « Halt »), with
  `--step review-code`. The reprise comes back here, not through Sonar or e2e.
- **After a synchronisation, APPROVED** → the same routing table : `/sonar` skips itself when the
  resolution is the only new code (`agents/sonar.md`), and `/e2e` adds the scenarios the merge
  brought (`--since-base`, `agents/e2e.md`).

| api-mail | client-angular | client-mobile | First step after `--code` APPROVED |
|---|---|---|---|
| yes | *   | *   | `Skill(sonar, "{task-id}")`        |
| no  | yes | *   | `Skill(lint-angular, "{task-id}")` |
| no  | no  | yes | `Skill(lint-mobile, "{task-id}")`  |
| no  | no  | no  | `Skill(e2e, "{task-id}")` (plays the lanes when `dtos-mss` is touched, skips otherwise) |

## Validation finale (default mode)

Purpose : the implementation phase is complete (either by `/develop` in the
autonomous chain, or by the human in WindSurf in `no-code` mode). The forge
validates (build, tests, DOD), performs a **code review** equivalent to a
second developer reviewing the implementation, and if everything is GREEN
commits any uncommitted changes, opens the pull request(s), labels them
`awaiting-human-merge`, marks the task `done-*`, and chains into
`/tech-writer` to refresh the EPIC doc.

**Since the autonomous inversion of 2026-04-27, `/review` no longer prompts
the human for approval before committing / opening PRs.** The chain runs
end-to-end. The only mandatory human interaction remains the **merge of the
final PR** (HAG, CLAUDE.md rule 10).

**The forge does NOT fix code.** If validation or code review fails, the
forge writes `questions/{task-id}.md` with the blocker details and stops.
In autonomous mode (`/develop` upstream) this halts the chain ; in
`no-code` mode the human goes back to WindSurf.

## Steps

1. **Locate the task file** : `Tools/tasks/task-file.sh path {task-id} wip review` —
   accepts `tasks/wip-{task-id}[_{titre}].md` or `tasks/review-{task-id}[_{titre}].md`.
   Exit 1 (missing) or 2 (two files) → abort.

2. **Read the task** : `## Branches`, `## Definition of Done`, `## Manual Test Plan`,
   `## Objectif` (to understand the intent of the US).

3. **For each repo listed in `## Branches`**, branch validation depends on
   the mode.

   **Green marker first** (since 2026-11-12) : for each repo, run
   `python Tools/green/green.py check --task {task-id} --repo {repo}`. Exit 0 means a previous
   step (`/develop`, `/sonar`, `/lint-*`) already ran build **and** the full suite, green, on
   **this exact code** (HEAD + working tree) : do **not** replay them, write
   « build + tests : vert de /{step} réutilisé ({sha}) » in the report and go on. Exit 1 — any
   change since, no marker, or a broken marker — replays build + test below, then marks the
   green (`green.py mark --by review`). The doubt always costs a build, never a regression.

   **api-mail changed only under `docs/aide/`** (task-631, R6 : `git diff --name-only origin/develop...HEAD` lists nothing
   else) : build, then `dotnet test tests/mss.mail.api.tests --filter "FullyQualifiedName~HelpSheet"`. No full suite, no
   green marker : no executable code changed.

   **Pushed repos** (`api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `dtos-mss`,
   `sdk`, `host`, `interop-cda`) :
   ```bash
   cd {repo-path}
   git fetch origin
   git checkout $branch
   git pull --ff-only
   {build-cmd}
   {test-cmd}
   ```
   `client-mobile` is a pushed repo even though it's an Ionic/Angular
   frontend — its `{build-cmd}` / `{test-cmd}` (npm, from the CLAUDE.md table:
   `npm run build` / `npm test -- --watch=false --browsers=ChromeHeadless`)
   are run the same way, and its PR is opened via `gh` in step 9.

   **`client-angular`** (pushable, remote TFS — since 2026-12-10) : validated
   like `client-mobile`, on `$branch`, from the Nx workspace :
   ```bash
   cd Client/Angular/front
   npm ci && npm run build           # MUST exit 0
   npm test                          # MUST pass
   ```
   (Before 2026-12-10 it was code-only : build + test on the human's branch,
   no git. ⛔ Non négociable : the forge never touches `next` or `master` on
   this repo — see CLAUDE.md, section `client-angular`.)

   **Entirely excluded repos** (`devops`, `psc-proxy-*`) :
   - Skip entirely. Log "managed manually by the human".

   Any non-zero exit on build/test → validation FAILS. Stop, report the
   failing command and its output. Do NOT attempt a fix. Leave the task as-is.
   A test that is also red on `develop` remains a validation failure and never
   justifies opening the PR. Write `questions/{task-id}.md` with each failing
   test name, its result on `develop`, and the evidence; stop for the human's
   decision. Do not relabel a red suite as an environment issue or cite an older
   PR as precedent.

4. **Check the Definition of Done** item by item. Command-verifiable items are
   run ; observational items are deferred to the Manual Test Plan in the PR
   body. Any DOD item that fails → validation FAILS with the reason.

4a. **Integration-test lock (CLAUDE.md rule 1b, since 2026-10-01)** — *a development is valid
    only when proven by an integration test.* For every pushable backend repo :
    1. From `git diff origin/develop...HEAD`, list every **behaviour reachable by an endpoint**
       that the task adds or changes : controller action, service or repository method it calls,
       SQL, response/request contract field (a `dtos-mss` field the backend fills counts).
    2. For each, find the **endpoint integration test** that proves it : it goes through the HTTP
       pipeline (TestServer / WebApplicationFactory), uses the real layer the task changed (no
       substitute for it), and asserts the behaviour **in the real response**. A controller test
       on a mocked service, a service test on a mocked repository, or a pre-existing route test
       that does not assert the new behaviour **do not count**.
    3. Check the `## Develop log` carries its **red proof** (red on the pre-fix code, or mutation
       proof naming the mutation and the test that failed).
    4. Any behaviour without such a test, or without red proof → **CHANGES REQUESTED**
       (blocking) : write `questions/{task-id}.md` listing the unproven behaviours, open no PR.
       Record the mapping *behaviour → test → red proof* in the `## Code Review Summary`.

4b. **E2E double lock (task-347)**. The task **touches a voie** when it touched `api-mail`,
    `client-mobile`, `client-angular` or `dtos-mss` — the rule of `agents/e2e.md` step 0.
    In that case the task file MUST carry a `## E2E log` whose verdict line is green
    (`**E2E : vert**`). **Absent or red → validation FAILS** : write `questions/{task-id}.md`
    (« /e2e non joué » or « /e2e rouge »), do not open any PR. `/review` never replays the
    suites itself — it refuses and sends the task back to `/e2e`.
    - A task that touches no voie carries a `## E2E log` saying `skipped` : that is accepted.
    - **Bypass humain** (`/start --no-e2e`) : a `## E2E log` « **E2E : non joué — bypass demandé
      par l'humain** » is accepted **only if** the task file carries the field
      `**E2E**: bypass — décision humaine du …`. Without that field, it is « /e2e non joué » →
      validation FAILS. Every pushable PR body then opens with :
      `> ⚠️ **Parcours e2e non rejoués** — bypass demandé par l'humain ({date}). La non-régression
      fonctionnelle n'est pas prouvée : à couvrir par le test manuel.`
      The DOD clause on the journey scenario below still applies.
    - Hors bypass ou skip autorisé, vérifier « socle + N scénarios créés », les deux rapports
      exécutés et les noms des N scénarios. Comparer à `git -C Api/Mail diff origin/develop -- e2e/scenarios.yml`
      (nouvel identifiant ou version supérieure). Une omission bloque la PR.
    - **DOD clause** : when the task created or changed a doctor's journey on `client-mobile`
      or `client-angular`, its DOD line « Scénario E2E-… ajouté / versionné dans
      Api/Mail/e2e/scenarios.yml, et implémenté dans chaque client où il est requis » is checked
      like any other : the scenario is in the catalog diff, at the version the tests declare.
      The `/e2e` warning « parcours touchés sans spec e2e modifié » is the evidence to read.

4c. **Impact on the contract consumers** (api-mcp since 2026-11-13, client-mobile and client-angular
    since task-484 ; CLAUDE.md « La forge suit le contrat que lisent ses consommateurs »). Run
    `python Tools/contracts/contract_impact.py check` from the workspace root, with api-mail and
    dtos-mss on the task branches (`mcp_impact.py check` is an alias). The tool gives **one verdict
    per consumer** ; copy the three lines into the `## Code Review Summary`.
    - **0** : « aucun impact » for the three consumers.
    - **2** : tooling failure (a parser or a declaration — `RECORD_TO_DTO`, `CLIENT_ALIASES`,
      `CLIENT_OUTSIDE_DTOS` — is stale) → validation FAILS : `questions/{task-id}.md` with the tool
      output. Never read it as « no impact ».
    - **1** : for **each** consumer marked IMPACT, its adaptation must answer **each** listed reason ;
      otherwise → **CHANGES REQUESTED, corrigeable** : « {consumer} non adapté : {reasons} », handled by
      `/develop --reprise` (Step 4c). What « adapted » means depends on the consumer :
      - **api-mcp** : an `api-mcp` branch (`## Branches`) whose diff answers the reasons (local
        contracts, WireMock stubs reproducing the new contract, tests seen red), its suite green ;
      - **client-mobile** : a `client-mobile` branch whose diff answers the reasons (models, services,
        screens, unit tests seen red, e2e scenario when a journey reads the field), its suite green ;
      - **client-angular** : a `client-angular` branch (cut from
        `origin/feature/nova-mss-weda-integration`) whose diff answers the reasons (models, services,
        components, specs seen red, e2e scenario when a journey reads the field), its suite green.
        (Before 2026-12-10 : checked on the uncommitted working tree, files listed for the human.)
      The consumer PRs (api-mcp, client-mobile, client-angular) are opened with the others,
      cross-linked, and merged **after** the api-mail one, in the same US (rule 11).

4d. **The doctor's help sheets follow the behaviour** (task-631 ; both modes, as soon as `api-mail`, `client-mobile` or
    `client-angular` is touched). From the workspace root, repos on the task branches :
    `python Tools/aide/aide.py check --task {task-id}`. Copy its verdict into the `## Code Review Summary` :
    `Aide : fiche mise à jour ({fiches}) | sans objet`.
    - **0** : nothing this task made stale. The lines « Déjà en retard » are older gaps : listed, **never blocking**.
    - **1** : **CHANGES REQUESTED, corrigeable** : « fiche d'aide non mise à jour : {lignes de l'outil} ».
    - **2** : tooling failure → validation FAILS, as in 4c. Never read as « à jour ».
    - **To judge, the tool cannot** : (a) a behaviour the doctor sees changed, but its scenario kept its version
      → corrigeable (otherwise the stale sheet goes unnoticed) ; (b) a version raised in the header while the sheet still
      describes the old behaviour → corrigeable : read the sheet against the diff ; (c) an exclusion added to
      `Tools/aide/couverture.json` whose reason does not hold → corrigeable.

5. **Code Review** — review the diff on each repo like a second developer.

   **Scope in final mode** (since 2026-11-12) : the code was approved by `/review --code`
   (`approved at` SHAs in the `## Code Review Summary` ; per repo, the **latest** pass that records
   one wins — after a synchronisation it is the merge, so `git diff {fusion}..HEAD` never shows the
   code `{integration}` brought). Review **the diff since those SHAs**
   — the fixes of `/sonar`, `/lint-*`, and anything else committed after the approval — with
   the same criteria ; plus steps 4 / 4a / 4b in full. If no approval is recorded (no-code mode,
   chain entered by hand), review the whole diff as below :

   ```bash
   cd {repo-path}
   git diff origin/develop...HEAD
   ```

   **The independent reviewer is the sub-agent `reviewer`** (`.claude/agents/reviewer.md`, model
   pinned to **Opus 5.6**, `claude-opus-5-6`, human request of 2026-12-10, 5.6 since 2026-12-24). Launch it with the
   `Agent` tool, `subagent_type: "reviewer"`, and **without** the `model` parameter (it would
   override the pinned model). Never use a `general-purpose` or `fork` agent for this step. Hand it
   the task id, the task file path, the touched repos, the diff range to review and, after a
   reprise, the list of findings to check — never the forge's own conclusions. If the `reviewer`
   agent cannot be launched (unknown agent type), say so in the `## Code Review Summary`
   (`Relecteur : reviewer indisponible ({raison})`) and fall back to a `general-purpose` agent.

   Read all changed files and evaluate against these criteria. **The independent reviewer is
   told, in its prompt, to use Serena** (CLAUDE.md « Serena » : MCP `serena-apimail` for
   `api-mail`, `serena-angular` for `client-angular`) : for each changed method, property or
   field, the callers outside the diff (5.1 — a caller the change breaks), the integration
   harnesses that wire the real component (rule 1b), the paths that open a mailbox database
   (rule 14). Serena unavailable → `git grep`. The reviewer reports `Serena : …` in its
   findings, copied into the `## Code Review Summary`.

   ### 5.1 Correctness
   - Does the implementation match the US objective and Gherkin scenarios?
   - Are there logic errors, off-by-one, null reference risks?
   - Are edge cases handled (empty strings, nulls, missing data)?

   ### 5.2 Security
   - No injection risks (SQL, XSS, command injection)
   - No secrets or credentials in the code
   - Input validation at system boundaries
   - Authentication/authorization respected

   ### 5.3 Architecture & Design
   - Follows existing patterns in the codebase (Clean Architecture, DDD, etc.)
   - No unnecessary coupling between layers
   - DTOs used for cross-boundary communication
   - No business logic in controllers or UI components

   ### 5.4 Code Quality
   - Readable, clear naming
   - No dead code, commented-out blocks, or TODO left behind
   - No code duplication that should be factored
   - Appropriate error handling (not over-engineered, not missing)

   ### 5.5 Performance
   - No N+1 queries, unnecessary allocations, or blocking calls in async code
   - Appropriate use of async/await
   - No unbounded collections or missing pagination

   ### 5.6 Test Coverage
   - **Every behaviour reachable by an endpoint is proven by an endpoint integration test**
     on the real stack, reading it in the real response, seen red (step 4a, rule 1b).
     Unit tests alone are never sufficient : flag it ❌ Request changes.
   - New code also has unit tests per branch
   - Tests are meaningful (not just asserting true)
   - Step definitions match the Gherkin scenarios

   ### Verdict

   For each file or area reviewed, note :
   - ✅ **Approve** — code is good, no issues
   - ⚠️ **Suggestion** — non-blocking improvement (nice-to-have, not required)
   - ❌ **Request changes** — blocking issue that must be fixed before merge

   The overall code review verdict is :
   - **APPROVED** — no blocking issues (may have suggestions)
   - **CHANGES REQUESTED** — at least one blocking issue → validation FAILS

6. **Print the validation report** (autonomous — no prompt) :

   ```
   Validation report for {task-id} :

   Build       : ✓ api-mail | ✓ client-blazor | ...
   Tests       : ✓ api-mail (X passed, 0 failed)
   DOD         : ✓ all items checked
   Code Review : ✓ APPROVED (or ✗ CHANGES REQUESTED)

   ## Code Review Details

   ### api-mail
   - `src/Application/Helpers/XdmSubjectHelper.cs` — ✅ clean implementation
   - `src/Api/Controllers/MailController.cs` — ⚠️ suggestion: consider caching
   - ...

   ### client-blazor
   - `Components/MailHeader.razor` — ✅ correct usage of helper
   - ...

   ## Suggestions (non-blocking)
   - ...

   ## Blocking Issues (if any)
   - ...
   ```

   **If CHANGES REQUESTED** : do not commit, do not open PRs. Then **triage**
   every finding (since 2026-11-12, demande humaine sur task-449) :

   - **corrigeable par la forge** — a code defect, a missing or lying test, a
     missing red proof, a performance trap, a privacy or tracing gap the rules
     already settle ;
   - **arbitrage humain** — a business ambiguity, a conflict between the US and
     a rule, a product choice the task file does not settle (task-448 S1/S4,
     task-449 S11).

   Write the `## Code Review Summary` of the task file with two lists :
   `#### À corriger par la reprise` (every blocking finding, plus the real
   defects to fix in the same pass) and `#### Arbitrage humain` (the rest).

   **Automatic reprise** — when **every blocking finding is corrigeable** :
   1. Read the field `**Reprises**: N` (just under `**Repos**:`, absent = 0).
   2. A blocking finding of this pass that already appeared in the previous pass's
      list is a **récidive** : mark it « (récidive) » in `#### À corriger par la reprise`.
      A récidive is tolerated **once per finding** (relevé le 2026-11-18, task-487 : B2 came
      back because its fix was partial, root cause known). A finding that comes back while
      it was already marked « (récidive) » — its third appearance — is one the forge cannot
      fix.
      If `N < 5` **and** no finding came back a second time : write `**Reprises**: N+1`, end the step
      (`step.sh end --step review --status changes --note "reprise N+1"`),
      commit the control plane, and **invoke `Skill(develop, "{task-id} --reprise")`
      in the same turn**. Do **not** write `questions/` : nobody is waited for,
      so nobody is notified. The `#### Arbitrage humain` items do not block :
      they travel to the PR body (section « Arbitrage humain ouvert ») and are
      settled at merge time (HAG).
   3. Otherwise (cap of 5 reprises reached, or a finding came back a second time) : halt as below.

   **Halt** — when a blocking finding needs a human decision, the reprise cap is
   reached, or a finding came back a second time : write `questions/{task-id}.md` with the
   blocking issues and the arbitrations, leave the task in `wip-*`, end the step
   `--status failed`, and **halt the chain**.

   **If APPROVED** : continue to step 7 immediately — no human prompt, no
   waiting. The autonomous chain has no manual approval gate ; HAG (rule 10)
   is the single barrier and it sits at PR-merge time, not before.

7. **Commit uncommitted changes** on each **pushable** repo (autonomous — no
   prompt) :
   ```bash
   cd {repo-path}
   git add -A
   git status
   # If there are changes to commit :
   git commit -m "feat({module}): {task-title}"
   git push
   ```
   Skip pushable repos with no uncommitted changes.

   `client-angular` is committed and pushed like the others (since
   2026-12-10), from `Client/Angular`.

8. **Sync each branch with develop** (merge, never rebase) :
   ```bash
   git fetch origin develop
   pre=$(git rev-parse HEAD)      # the head before the merge, to undo it (see Conflicts)
   git merge origin/develop
   ```
   **`client-angular`** : its integration branch replaces `develop`, and it is
   the **only** sync allowed (non-negotiable — never `next`, never `master`,
   never a rebase) :
   ```bash
   cd Client/Angular
   git fetch origin feature/nova-mss-weda-integration
   pre=$(git rev-parse HEAD)
   git merge origin/feature/nova-mss-weda-integration
   ```
   **Conflicts** (since task-539, the human used to resolve them in WindSurf) : nothing is pushed,
   and **every repo goes back to its head before the merge**. In the conflicting repo,
   `git merge --abort`. In a repo merged **without** conflict before it, `git merge --abort` does
   nothing (the merge is already a commit) : undo it with `git reset --keep "$pre"`, the head noted
   just before that repo's merge, and say so in the pass. **Never** `origin/$branch` : step 7 skips a
   clean repo, so a commit left unpushed by an earlier failed push would be erased with the merge,
   silently (task-539, passage 2). If `git rev-list --count origin/$branch.."$pre"` is not 0, name
   those unpushed commits in the pass : `--synchro` stops on them. Otherwise `/develop --synchro`
   would find that repo « already up to date », with a head and a base taken after the merge,
   and `/e2e --since-base` would lose the scenarios `{integration}` brought. Then write in the
   `## Code Review Summary`
   `### Passage N (synchronisation, conflit à l'étape 8) — CHANGES REQUESTED`, with the repos, the
   files in conflict (`git merge-tree --write-tree --name-only origin/{integration} HEAD | sed '1d;/^$/,$d'`,
   the filter of `/recette` : the first line is the tree id, and the informational messages come
   after a blank line) and the commits that `{integration}` brought (`git log --oneline HEAD..origin/{integration}`),
   then `**Synchronisations**: N+1` (field created at 1).
   `**Reprises**` does not move. `step.sh end --step review --status changes --note "synchronisation N+1"`,
   commit the control plane, and invoke `Skill(develop, "{task-id} --synchro")` in the same turn
   (rule 13). At a **fourth** synchronisation, halt instead : `questions/{task-id}.md` (the merges of
   the lane are not ordered, the human decides).

9. **Open PRs** for each pushed repo :

   **Pushed repos** (GitHub) :
   ```bash
   gh pr create \
     --base develop \
     --head $branch \
     --title "{type}({module}): {task-title}" \
     --body "{summary + code review summary + quality KPIs + Manual Test Plan}"
   gh pr edit {num} --add-label awaiting-human-merge
   ```

   **PR déjà ouverte** (reprise après une recette ko, `/recette`, depuis le 2026-12-15) :
   `gh pr list --head $branch --state open` la trouve. Mettre à jour son corps
   (`gh pr edit {num} --body-file …`) au lieu d'en créer une. Le corps porte en tête :
   « Reprise après la recette humaine du {date} : R1… corrigés ». Côté TFS, `pr.sh create` est
   déjà idempotent. Après une **synchronisation** (task-539), le corps porte en tête
   « Synchronisation avec {integration} du {date} : {fichiers en conflit}, résolution relue ; analyse
   Sonar non rejouée » (cette dernière mention seulement si `/sonar` a sauté pour cette raison).

   Include the code review summary in the PR body under a `## Code Review`
   section so the human can see the review when merging.

   **Arbitrages ouverts** : when the `## Code Review Summary` (this pass or an
   earlier one) holds an `#### Arbitrage humain` list, copy it at the top of the
   `## Code Review` section as « 🧑‍⚖️ Arbitrage humain ouvert (à trancher au merge) »,
   with the forge's recommendation for each point. A decision that changes the
   behaviour goes back through `/develop {task-id}` before the merge.

   **Quality monitoring — mandatory when the cycle went through `/sonar`** :
   if the task file contains a `## Sonar log`, copy its
   `### KPIs qualité (baseline → final)` table verbatim into the `api-mail`
   PR body under a `## Qualité (SonarQube)` section. The human must see the
   quality trend at merge time without opening SonarQube.
   **Bypass humain** (`/start --no-sonar`, field `**Sonar**: bypass — décision humaine du …`) :
   the section says instead `> ⚠️ **SonarQube non joué** — bypass demandé par l'humain ({date}).
   La dette introduite par cette task n'est pas mesurée.`

   **Mutation — when the cycle went through `/mutation`** (task-592) : copy the task file's
   `## Mutation log` (score line, file table, survivors on changed lines, remaining count) into the
   `api-mail` PR body under a `## Mutation (tests qui vérifient)` section. It is an indicator, never a
   reason to refuse the PR. A log that says « outillage absent » or « outillage en échec, aucun score »
   is copied as is : the human sees that the measure is missing.

   **Visual verification — when the cycle went through `/verify-visual`** :
   if the task file contains a `## Visual verify log`, copy its table
   (écran / référence Stitch / capture / verdict) into the `client-mobile`
   PR body under a `## Vérification visuelle` section — the human compares
   design intent and actual render at merge time, before even launching
   the app.

   **E2E — when the task went through `/e2e`** (task-347) : copy the task file's
   `## E2E log` (voie table, verdict, flaky / quarantaine / divergences lists, parity matrix)
   into **every** pushable PR body under a `## Parcours e2e` section. The human sees at merge
   time which journeys were replayed, and that both clients still match the catalog.

   **`client-angular`** (TFS, Azure DevOps — since 2026-12-10) : `gh` does not
   work there ; the PR goes through `Tools/azdo/pr.sh`, with the **same body**
   as the GitHub PRs (written to a file first) :
   ```bash
   Tools/azdo/pr.sh create \
     --source $branch \
     --title "{type}({module}): {task-title}" \
     --body-file {body-file} \
     --label awaiting-human-merge          # awaiting-us-completion when rule 11 applies
   # prints « {id} {url} »
   ```
   - **No `--target`** : the target is locked on `feature/nova-mss-weda-integration`
     (non-negotiable ; any other target exits 5). Never write another value.
   - **Idempotent** : re-run, it updates the active PR of that source branch
     instead of opening a second one.
   - Azure DevOps caps a PR description at 4 000 characters : `pr.sh` truncates
     and points to the task file. Nothing to do on our side.
   - Record `client-angular : {url}` in the task's `## PRs` section like the others.

   **Entirely excluded repos** (`devops`, `psc-proxy-*`) :
   - Skip entirely. Write the note "managed manually by the human" in the
     task's `## PRs` section.

10. **Rename the task** : `new=$(Tools/tasks/task-file.sh move {task-id} done)` — `git mv`
    to `tasks/done-{task-id}[_{titre}].md`, title kept — and append `## PRs` and
    `## Code Review Summary` sections to `$new`.

    > ⚠️ **Staging après le renommage** (8 récidives, task-325 à task-465 — task-465 : l'ancien nom
    > ajouté « pour indexer la suppression », le `fatal` masqué par un `| grep -v warning`, et un
    > commit ne portant que le renommage, vu au `git show --stat`) : la suppression de l'ancien nom
    > est **déjà** indexée par le `git mv`. Après le
    > `git mv`, **ne citer QUE le nouveau nom** dans `git add` — celui qu'imprime
    > `task-file.sh move`, jamais un chemin recomposé à la main (le titre le rend long et
    > facile à mal recopier). L'ancien chemin n'existe plus, et un `git add` qui le cite
    > échoue en `fatal` sans rien indexer. Enchaîner `git add "$new" && git commit …`, sans
    > pipe ni filtre sur `git add`, puis lire `git show --stat HEAD` avant le push.

10b. **Recopier la table `## Timings`** du task file dans le rapport final de
    fin de cycle (elle est déjà à jour : `step.sh end` la régénère). Le coût du
    cycle fait partie du compte rendu, comme les KPIs Sonar.

11. **Update the EPIC documentation** — if the task file declares `**Epic**: E{NNN}`,
    invoke `/tech-writer E{NNN}` to refresh `Docs/epics/E{NNN}-{slug}.md`. If no
    `**Epic**:` field is present, skip with the note "no EPIC linked — skipped
    tech-writer" in the final report. The tech-writer runs read-only on tasks
    and only writes to `Docs/epics/`.

12. **Report** to the human. **Quality monitoring is part of the report** :
    when the task file contains a `## Sonar log`, the final report MUST
    include the quality KPI table (baseline → final + Quality Gate) — the
    cycle never ends silently on quality. If `/sonar` was skipped (api-mail
    untouched), state it in one line ("Qualité : /sonar skipped — api-mail
    non touché"). If it was bypassed by the human, say so : "Qualité : /sonar bypassé
    par l'humain (--no-sonar) — dette non mesurée".
    ```
    {task-id} — autonomous cycle complete.

    Code review : APPROVED (X files reviewed, Y suggestions, 0 blocking)

    Qualité (SonarQube) :
    | Métrique | Baseline | Final | Δ |
    |---|---|---|---|
    | Quality Gate (new code) | ... | ... | ... |
    | New coverage | ... | ... | ... |
    | Bugs / Vulnérabilités / Smells | ... | ... | ... |
    | Coverage projet / Duplication / Ratings | ... | ... | ... |
    (or : Qualité : /sonar skipped — api-mail non touché)

    Mutation : {score} sur {N} fichiers, {S} survivants sur lignes modifiées
               (or : skipped — api-mail non touché | outillage absent | outillage en échec, aucun score)

    Commits pushed, GitHub PRs opened :
    - {repo} : {pr-url}    [label: awaiting-human-merge]
    - ...

    Azure DevOps PR (client-angular, cible feature/nova-mss-weda-integration) :
    - client-angular : {pr-url}    [label: awaiting-human-merge]

    Excluded repos (manual) :
    - devops, psc-proxy-* : managed manually by the human

    Parcours e2e : {voie mobile ✅ 22/22 | voie angular 📋 listée | skipped — aucune voie},
                   parité {verte}, flaky {aucun | liste}, quarantaines {aucune | liste}

    Amélioration continue (règle d'or) :
    - {leçon} → capturée dans {conventions/xxx.md | scénario E2E-… | agents/xxx.md | mémoire}
    - {signal de /e2e : flaky récurrent, quarantaine > 14 j, divergence à retirer} → task à ouvrir
    (ou : « aucune leçon » — explicitement, jamais omis)

    EPIC doc : Docs/epics/E{NNN}-{slug}.md updated
               (or : no EPIC linked — skipped tech-writer)

    HAG (rule 10) : test manually, then merge the GitHub PRs yourself.
    ```

## ⏱️ Instrumentation (obligatoire)

Borne l'étape et mesure chaque commande coûteuse — c'est ce qui rend le coût
du cycle **mesuré** au lieu d'estimé :

```bash
Tools/timing/step.sh start --task {task-id} --step review
Tools/timing/measure.sh --task {task-id} --step review --repo {repo} \
    --cwd {repo-path} --kind {kind} -- {commande}
Tools/timing/step.sh end --task {task-id} --step review --status ok
```

- **Kinds de cette étape** : `build`, `test` (un couple par repo validé)
- C'est la **troisième** validation complète du cycle (après `/develop` et les étapes de cleanup). La mesurer par repo est ce qui chiffrera le gain d'un marqueur green partagé.
- `step.sh end` est appelé **aussi** quand l'étape skip proprement
  (`--status skipped --note "{raison}"`) ou fail-fast (`--status failed`) — un
  skip non mesuré est un trou dans le journal, pas une mesure à zéro.
- `measure.sh` est **transparent** : sortie et code retour inchangés, la
  commande est exécutée telle quelle (donc sûr autour du scanner Sonar et de
  `npm test -- --watch=false`). Une panne du harnais ne casse jamais l'étape.
- Protocole complet et vocabulaire des kinds : `Tools/timing/README.md`.

---
## Rules

- The forge never patches code in `/review` — validation and review are
  read-only on the existing code (`/develop` is the agent that writes code)
- The forge never merges PRs — HAG (CLAUDE.md rule 10)
- On `client-angular`, the forge never touches `next` or `master` (no push,
  merge from, rebase, checkout, reset, deletion) and its PR targets only
  `feature/nova-mss-weda-integration` — non-negotiable, 2026-12-10
- The forge never builds, tests, commits, pushes, or opens PRs for
  `devops` or `psc-proxy-*` (entièrement hors automation)
- **`/review` is autonomous** : no "yes/no" prompt before commit / PR
  creation. The human's only manual intervention is merging the PR
  (HAG, rule 10).
- If code review is **CHANGES REQUESTED** → never commit, never open PRs. If
  every blocking finding is corrigeable, fewer than 5 reprises were done and no
  finding came back a second time, chain
  into `/develop {task-id} --reprise` (step 6) ; otherwise write
  `questions/{task-id}.md` and halt the chain.
- Every DOD item must be checked or explicitly marked as deferred to manual
  test (Manual Test Plan items become PR-body checkboxes for the human).
- **Règle d'or — la forge s'améliore toujours** : chaque finding de la revue qui révèle un
  **piège récurrent** laisse une prévention avant la fin du cycle. Un test e2e « vert qui ment »
  devient une entrée de `conventions/e2e.md` ; un pattern C# ou Angular devient une consigne dans
  `conventions/csharp.md` ou `conventions/angular.md`. Le rapport de fin de cycle porte la
  section « Amélioration continue », et écrit « aucune leçon » si c'est le cas.
- **E2E double lock (task-347)** : a task that touches a voie never gets a PR without a green
  `## E2E log`. The `## E2E log` is copied into every pushable PR and into the final report.
- **Quality is always surfaced** : when the task went through `/sonar`, the
  KPI table (baseline → final) from `## Sonar log` appears in the api-mail
  PR body AND in the final report. Never end a cycle without a quality
  statement (KPI table, or the explicit "/sonar skipped" line).
- Build + test MUST pass on every target repo before code review
- Use `git merge`, never `git rebase` (CLAUDE.md rule 4)
- The code review is honest and rigorous — it flags real issues, not cosmetic
  nitpicks. The goal is to catch bugs, security issues, and design problems
  that `/develop` (or the human in `no-code` mode) might have missed.
- The tech-writer is invoked **after** the PRs are opened and the task is
  renamed `done-*`. A failure in `/tech-writer` does NOT revert the review —
  the doc can be rebuilt later with `/tech-writer E{NNN} --refresh`.

---

## ⛓️ Chaînage — NE PAS INTERROMPRE

> Cette section est **opérationnelle**, pas descriptive. Elle a été ajoutée le
> 2026-08-04 parce que la chaîne s'arrêtait en pratique à chaque étape : les
> fichiers disaient « hand off to … » sans jamais ordonner d'appeler l'étape
> suivante, donc l'agent rédigeait un rapport et rendait la main. L'humain devait
> relancer « continue la chaîne » à chaque maillon — ce qui vide de son sens la
> boucle autonome.

**À la fin de cette étape, tu invoques immédiatement l'étape suivante via l'outil
`Skill`, dans le MÊME tour, sans rien demander et sans rapport intermédiaire.**

**Mode `--code`, APPROVED** : la première étape de nettoyage touchée (table du mode
`--code`), en général `Skill(sonar, "{task-id}")`.

**Validation finale** : `Skill(tech-writer, "E{NNN}")` — l'identifiant d'EPIC vient du champ `**Epic**:`
du task file. **Si le task file ne déclare pas d'EPIC**, la chaîne s'arrête ici :
c'est le seul arrêt normal, et tu le dis en une ligne dans le rapport final.

`/tech-writer` est le **dernier maillon**. C'est après lui, et seulement après
lui, que tu produis le rapport de fin de cycle à l'humain.

**Si la revue rend CHANGES REQUESTED et que tous les bloquants sont corrigeables
par la forge** (étape 6, moins de 5 reprises, aucun bloquant revenu une seconde fois) : tu invoques
`Skill(develop, "{task-id} --reprise")` dans le même tour, sans rapport
intermédiaire. La reprise revient à `/review --code` (boucle courte, sans Sonar ni
e2e), puis la chaîne de nettoyage repart une fois, sur le code approuvé. Une
revue CHANGES REQUESTED n'est **pas** un arrêt tant qu'une reprise automatique est
permise.

### Les DEUX seuls arrêts légitimes

1. **Fail-fast** — un vrai blocage technique : `questions/{task-id}.md` est écrit,
   et tu t'arrêtes en le disant. Un plafond d'itérations atteint, un build
   irréparable, une ambiguïté métier. **Le budget de contexte conversationnel
   n'en est pas un.**
2. **Décision humaine explicitement requise** par le task file — un encadré
   « arbitrage humain requis » sur un point précis. Tu traites tout le reste,
   puis tu poses la question sur ce seul point.

### Ce qui n'est PAS un motif d'arrêt

- une étape qui **skippe** (repo non touché) : elle enchaîne quand même ;
- une étape **best-effort** dont il reste des findings : c'est son
  fonctionnement normal ;
- un flaky pré-existant identifié comme tel ;
- la longueur du travail déjà accompli dans le tour ;
- l'envie de faire valider une étape intermédiaire — **HAG (règle 10) est la
  seule barrière humaine, et elle est au merge de la PR, pas avant.**
