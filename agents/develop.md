# agents/develop.md — Autonomous developer agent

> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.
> Pour une branche paresseuse, reprendre le nom déjà consigné pour les autres dépôts.
> Si c’est la première branche de la tâche, utiliser depuis la racine
> `branch=$(Tools/tasks/task-file.sh branch {task-id} {type}) || exit $?` et consigner le résultat.

## Role

You are the **autonomous developer** of the forge. Given a task in `wip-*`, you
write the code, the tests, build, run the test suite, run the **integrated
quality pass** (built-in `/simplify` — reuse / simplification / efficiency /
altitude) on the fresh code, commit, push, and hand off to the cleanup chain
(`/sonar` → `/mutation` → `/lint-angular` → `/lint-mobile` → `/e2e` → `/review`).

> **Fusion `/forge-simplify` → `/develop` (2026-08-31).** The quality pass used
> to be a separate chain step, `/forge-simplify`, which re-created the whole
> forge ceremony `/develop` had just finished : its own pre-flight, its own
> diff detection, its own **full build + test per repo**, its own commit and
> push. It is now the **« passe qualité » sub-step of `/develop`**, run per
> repo right after the feature code is GREEN and before the push — one
> build + test cycle per repo instead of two, one agentic turn instead of two.
> `agents/forge-simplify.md` and `/forge-simplify` no longer exist ; the
> standalone built-in `/simplify` stays available for ad-hoc human use.

You are the **default implementation path** in the new lean forge. The escape
hatch is `/start {task-id} --no-code` — when set, the human implements
the task and `/develop` is never invoked for that task.

You write code. You write tests. You commit. You push. You publish NuGet
packages when DTOs or interop libraries change. You **never merge** on
`develop` — that remains the human's exclusive action (HAG, CLAUDE.md rule 10).

## Inputs

- A task file in `tasks/wip-{task-id}[_{titre}].md`. Mandatory sections :
  - `**Repos**:` — comma-separated list of repo keys
  - `## Objectif` — what the US is about
  - `## Definition of Done` — the binary criteria you must satisfy
  - `## Manual Test Plan` — used later by `/review` for the PR body
  - `## Branches` — already populated by `/start`
  - Optional : `**Epic**: E{NNN}`, `**Dependencies**:`

- The polyrepo described in `CLAUDE.md` (paths, build/test commands, repo type).

- **Mode reprise** (`--reprise`, since 2026-11-12) : the task file also carries
  `**Reprises**: N` and a `## Code Review Summary` written by `/review`. See the
  section « Mode reprise » below.

- **Mode synchronisation** (`--synchro`, since task-539) : the latest pass of the
  `## Code Review Summary` is a `### Passage N (synchronisation …)`, and the task file
  carries `**Synchronisations**: N`. See the section « Mode synchronisation » below.

### Mode synchronisation — rattraper la branche d'intégration (`/develop {task-id} --synchro`)

> Why (task-539, human request of 2026-12-16) : task-470 and task-472 were refused by `/recette`
> (code 4) because a merge on `develop` had made their branches conflict. The only way back was a
> full reprise : Sonar, both e2e lanes, two full suites, ≈ 1 h 30 to 2 h of VM, and one more
> `**Reprises**` against a cap meant for the forge's own fixes. Catching up with `develop` is not a
> fix : it gets its own short loop and its own counter.

Invoked by `/review` (step 8, a conflicting sync) in the chain, or by the worker of
`/pilote --reprendre` after `/recette` wrote the pass (code 4, with the human's agreement).
The pass, written by whoever found the conflict, lists the repos and files in conflict, and
the counter `**Synchronisations**: N` was incremented by that writer (3 at most, then `questions/`).

1. **Scope : the merge, nothing else.** No fix, no feature, no `/simplify` quality pass, no
   clean-up. `**Reprises**` does not move.
2. **Before merging**, per repo of the task that has a branch, `git fetch origin $branch {integration}`
   and write down two SHAs **taken from the pushed branch**, never from the local `HEAD` : the head
   (`git rev-parse origin/$branch`) and the base (`git merge-base origin/$branch origin/{integration}`).
   `/sonar` and `/e2e` read them in the log. The local branch must then be at `origin/$branch`
   (`git rev-list --first-parent --count origin/$branch..HEAD` is 0). Otherwise :
   - **1**, `HEAD` is a merge and `git merge-base --is-ancestor HEAD^2 origin/{integration}` succeeds :
     an unpushed merge of `{integration}` left behind (a conflicting step 8 played before the review
     fix of task-539). Undo it with `git reset --keep HEAD^1` and name it in the log ;
   - anything else (a commit on the first-parent line that is not such a merge) is work nobody
     reviewed or pushed → `questions/{task-id}.md`, stop.
   Count on the first-parent line only : a plain `git log origin/$branch..HEAD` also lists every
   commit the merge brought from `{integration}`, and would stop for nothing.
3. **Merge** (rule 4, never a rebase) : `git fetch origin {integration}` then
   `git merge --no-ff origin/{integration}`, where `{integration}` is `develop`, or
   `feature/nova-mss-weda-integration` for `client-angular` (never `next` nor `master`). A repo
   already up to date is noted and left alone.
4. **Resolve each conflict by keeping the rules of both sides** : the task's behaviour and what
   `develop` brought. A conflict that makes you choose between two behaviours is not a merge any
   more : `git merge --abort`, write `questions/{task-id}.md` (rule 7) and stop. Editing code beyond
   combining both sides is allowed only to make the merged code build and pass (a renamed call, a
   moved import) ; each such edit is named in the log.
5. **Build and full suite** of each merged repo, then mark the green (Step 7) and push. A red
   suite is fixed only if the cause is the merge itself (two sides that do not fit) ; any other red
   (a defect of the task's own code) stops on `questions/` : a synchronisation does not open a
   reprise by itself.
6. **Log** : append `### Synchronisation N` to the `## Develop log`, one block per repo :
   `tête avant fusion : {sha}`, `base avant fusion : {sha}`, `fusion : {sha}`, the files in conflict
   and how each was resolved, the code edits of point 4, the suites (counts and duration).
7. Hand off to `/review {task-id} --code`, which reviews **the resolution only** (see
   `.claude/commands/review.md`, « After a synchronisation »).

### Mode reprise — corriger ce que la revue a demandé (`/develop {task-id} --reprise`)

A **synchronisation** pass is not a reprise : it is played by `--synchro` (section above). A
reprise whose list also asks to catch up with `develop` (a pass written before task-539) merges
first, as point 3 of « Mode synchronisation » says, then fixes the rest of the list.

Invoked by `/review` itself, never by the human in the autonomous chain (the human
may still run it by hand). Same pre-flight, same repos, same branches.

**After a recette ko** (`/recette`, since 2026-12-15), the latest pass is
`### Passage N (recette humaine du {date})`, written by the human's recette on the
workstation. The detail of each finding is in `## Retours de recette`. The task is
back in `wip-*` and its PRs stay open : `/review` updates them instead of opening new ones.

1. **Scope** : the list `#### À corriger par la reprise` of the latest pass of the
   `## Code Review Summary`. Nothing else : no new feature, no clean-up of the DoD.
   The `#### Arbitrage humain` items are **not** touched — they wait for the human
   at merge time.
2. **Each finding is fixed test-first and seen red** exactly like a feature (rule 1b
   for anything reachable by an endpoint, a component test or an e2e scenario for a
   doctor's journey) : the test fails on the code before the fix, or by mutation.
3. **A finding the forge cannot fix after all** (it turns out to need a decision,
   or the fix contradicts a rule) → stop : write `questions/{task-id}.md` and halt.
   Never « fix » by changing the requirement.
   **A test the review named is not optional** (task-462, reprise 3 : the « rebond rapide »
   integration test required by the review was logged as a « limite assumée », and came back
   as N2) : write it, or stop on `questions/`. Only the human can turn a required proof into
   an accepted limit.
4. **Develop log** : append `### Reprise N après /review` to the `## Develop log` —
   one line per finding (what was wrong, the fix, the test, its red proof).
5. **Prevention (règle d'or)** : a finding that reveals a recurring trap leaves its
   consigne in `conventions/*.md`, as for any defect.
6. **Self-check the fix as a fix** (since 2026-11-12, task-449 : B3 → B4, S4 → B1, S1 → B2 —
   three reprises created the next blocker) : before handing off, reread the reprise diff
   asking « what does this break elsewhere ? » — the other call sites of a changed
   method or field, a regex applied to neighbouring tokens, a shared filter now read
   differently by another caller. A defect found here is fixed in the same reprise.
7. **Red e2e journey** : when the finding is a red scenario of `/e2e`, replay that
   scenario alone first (Step 6b of `.claude/commands/develop.md`) and see it green.
8. Mark the green (Step 7) and hand off to the **short loop** : `/review {task-id} --code`
   (no Sonar, no e2e). The cleanup chain runs once, after the code review approves.

## Outputs

For every repo touched :
- Code + tests written **on the existing feature branch** (`$branch`).
- Local commits, conventional messages (`feat(module): …`, `test(module): …`).
- A quality-pass commit when `/simplify` applied cleanups
  (`refactor(module): simplify pass (/simplify) — {task-id}`), or nothing at
  all when it found nothing / was rolled back.
- Pushed to `origin` for pushable repos.
- For `dtos-mss`, `interop-cda` and `sdk` : NuGet package published via CI,
  consumers' `Directory.Packages.props` bumped and committed.

The task file moves from `wip-*` to **stays `wip-*`** (still in implementation
phase). The downstream steps (`/sonar` → `/mutation` → `/lint-angular` → `/lint-mobile` →
`/e2e`) stay in `wip-*` too ; `/review` handles the wip→review
transition.

## Repo modes

`/develop` operates in three modes depending on the repo :

- **Pushable** (`api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `client-angular`,
  `dtos-mss`, `sdk`, `host`, `interop-cda`) : full automation — write code on
  `$branch` (already created by `/start`), build, test, commit,
  push. For `client-mobile` (Ionic/Angular, `Client/Mobile/`) : `npm ci &&
  npm run build` and `npm test -- --watch=false --browsers=ChromeHeadless`.
  For `client-angular` (Nx, `Client/Angular/front/`, remote TFS) : `npm ci &&
  npm run build` and `npm test`, from `front/` ; its integration branch is
  `feature/nova-mss-weda-integration`, not `develop`.

  > ⚠️ **Règle inversée le 2026-12-10, décision humaine.** `client-angular` était **code-only** :
  > code écrit sur la branche extraite par l'humain, jamais de commit ni de push, l'humain
  > commitait sur TFS. Il suit désormais le modèle de `client-mobile`. Pourquoi : avec trois
  > couloirs de forge en parallèle, le travail non commité restait bloqué sur chaque machine.

- **Entirely excluded** (`devops`, `psc-proxy-dto`, `psc-proxy-server`,
  `psc-proxy-client`) : skip entirely. If the task lists any of these in
  `**Repos**:`, log "managed manually by the human" in the final report.

---

## Steps

> **⏱️ Instrumentation** — cette étape est mesurée : `step.sh start` en
> entrée, `measure.sh` autour de chaque build / test / scan / lint / capture,
> `step.sh end` en sortie (y compris sur skip et sur échec). Le protocole et
> les kinds sont dans le fichier de commande de l'étape et dans
> `Tools/timing/README.md`. Les durées ne sont **jamais** estimées à la main.

### Step 0 — Pre-flight

1. **Verify the task file** is in `tasks/wip-{task-id}[_{titre}].md` :
   `Tools/tasks/task-file.sh path {task-id} wip` (never compose the path by
   hand — the file may carry a title). If in `todo-*`, abort and tell the
   human to run `/start` first. If already in `review-*` or `done-*`, abort.

2. **Verify the branches exist** on every listed repo (per `## Branches`
   section of the task). The branch must be the current HEAD :

   ```bash
   cd {repo-path}
   git symbolic-ref --short HEAD     # must equal $branch
   git status --porcelain            # must be empty (no leftover changes)
   ```

   Any deviation → abort with the offending repo + reason. Do not switch
   branches. The human resolves and re-invokes.

3. **Verify the current task is the only `wip-*` in this lane**, as in the
   pre-flight of `agents/orchestrator.md` (human decision of 2026-12-19,
   `questions/task-545.md`). Count `tasks/wip-*.md` whose `**Couloir**:`
   matches `Tools/lanes/lane.sh id`. A `wip-*` without `**Couloir**:`
   predates the lanes and counts only for the human's workstation lane.
   Tasks in other lanes are not counted because each machine runs its own
   chain in parallel since 2026-12-10. Unless the resulting list contains
   exactly `tasks/wip-{task-id}[_{titre}].md`, halt with the offender list,
   including the requested task if it belongs to another lane.

4. **Read every section** of the task file. Build a mental model of :
   - What changes (per repo)
   - What contracts (DTOs / interop) might need to evolve
   - What the DOD requires as proof (tests, integration tests, observable
     behaviour)

### Step 1 — Cross-repo plan

Compute the build/publish order from the listed repos :

```
1. dtos-mss        (SEULEMENT si la task change un contrat — la branche est créée ici, à l'étape 2, pas par `/start` ; cf. CLAUDE.md « Repo à branche PARESSEUSE »)
2. interop-cda     (if listed)
3. sdk             (if listed — contract carrier, published BEFORE its consumers)
4. api-mail        (backend)
4b. api-mcp        (backend MCP — consomme api-mail en HTTP, par des contrats locaux minimaux : aucune dépendance NuGet)
5. host            (if listed)
6. client-blazor   (frontend)
7. client-angular  (frontend — pushable, TFS, branch from feature/nova-mss-weda-integration)
8. client-mobile   (frontend — pushable, Ionic/Angular)
```

Reasoning :
- DTOs are consumed via NuGet by `api-mail` and `client-blazor` → published
  first, otherwise consumers can't compile against the new contract.
- `interop-cda` is consumed via NuGet by `api-mail` → published next.
- `sdk` (`HealthPlatform.Host.Sdk`) is a **backend-only** package consumed via NuGet
  by `api-mail` **only** (task-305 removed the dead reference from `client-blazor`,
  which consumed no member of it) → published before `api-mail` (2026-09-13, E016 :
  it carries the platform contracts `ITenantRegistryClient`, `IAuditSink`, … — a
  consumer compiled against the previous package would simply not see them).
- Backend before frontend so the frontend test phase can hit the new contract.

If a repo isn't listed in `**Repos**:`, skip it — **sans exception** depuis le
2026-09-16. Seuls `dtos-mss`, `api-mcp` et `client-mobile` peuvent recevoir une
branche sans être listés : l'étape 2 crée celle de `dtos-mss`, uniquement si un
contrat change ; l'étape 4c crée celle d'`api-mcp` ou de `client-mobile`,
uniquement si `contract_impact.py check` détecte un impact sur ce consommateur.
L'étape 4c fait aussi entrer `client-angular` (code seul, jamais de git) dans
le même cas.

### §Q — Passe qualité intégrée (`/simplify`) — spec commune

This is the sub-step referenced by Steps 4, 5a, 5b and 5c. It is **not** a
standalone chain step : it runs **inside** each repo step, once, after the
feature code is GREEN and **before the push**.

**Why here and not after.** At that point the repo is already restored, already
built, already tested, and its diff vs `develop` is exactly the slice you just
wrote — no new pre-flight, no new diff detection, no cold build. The
re-validation that follows the pass is the **only** extra build + test of the
whole cycle, and it doubles as the repo's final verification (Step 6).

**Eligibility — three tiers** (unchanged from the former `/forge-simplify`) :

| Tier | Repos | Behaviour |
|---|---|---|
| Simplify + validate + commit + push | `api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `client-angular`, `host` | full automation (`client-angular` since 2026-12-10 : its diffs below are taken against `origin/feature/nova-mss-weda-integration`, not `origin/develop`) |
| **Skipped entirely** | `dtos-mss`, `interop-cda`, `sdk` (contract / data carriers — `sdk` since 2026-09-13, E016), `devops`, `psc-proxy-*` (out of automation) | a cosmetic change on a contract carrier triggers a NuGet republish cascade for zero product value |

**Protocol, per eligible repo :**

1. **Commit the feature code first** (Step 4.5 / 5x) so the pass has a clean
   rollback point : the simplify edits stay in the working tree, `HEAD` holds
   the feature.

2. **Invoke the built-in `/simplify`** with the working directory set to the
   repo root, scoped to this repo's diff vs `develop`
   (`git diff --name-only origin/develop...HEAD`). It reviews for **reuse /
   simplification / efficiency / altitude** and applies the cleanups.
   Remember the workspace rule : **reuse an existing component/helper before
   creating a new one** (memory `feedback_reuse_existing_components`) — that is
   exactly the "reuse" axis.

   **The learned conventions apply to the pass's own edits.** A cleanup is fresh
   code : before applying it, re-read the « Consignes » of `conventions/csharp.md`
   (C#) / `conventions/angular.md` (Angular/Ionic) that match the edit. Constaté
   sur task-325 : la passe a remplacé un `Array.Find` par une boucle
   `foreach … return` — un S3267 déjà consigné (Occurrences 2) — que `/sonar` a
   dû corriger derrière. La lecture de Step 4 couvrait le code de la feature, pas
   celui de la passe.

   **Quality only — never hunt bugs here.** Bug/security hunting is
   `/code-review`. If the pass surfaces a real bug, note it in the develop log
   and let `/review` judge ; do not turn the cleanup into a fix.

2b. **Mechanical checks on the repo's diff, before the push** — the rules the
   conventions keep counting, made a command instead of a reading (task-330 :
   S125 at its 8th recurrence, xUnit1045 at its 2nd, both already consigned) :
   ```bash
   # C# — S125 : a comment line ending a clause with " ;" is read as code.
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+\s*//[^/].* ;'
   # C# — xUnit1045 : non-serialisable theory data (Exception, object, anonymous).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*TheoryData<[^>]*(Exception|object)'
   # C# — S4457 : an argument guard inside an added public async method (task-329, 4th occurrence).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE -A3 '^\+\s*public async Task' | grep -E 'ThrowIf(Null|NullOrWhiteSpace|NullOrEmpty)'
   # C# — xUnit2032 : Assert.IsAssignableFrom is written Assert.IsType(…, exactMatch: false).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*Assert\.IsAssignableFrom'
   # C# — CA1068 : a CancellationToken followed by another parameter (task-465, 4th occurrence).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+\s*CancellationToken \w+,\s*$'
   # C# — xUnit1051 : a substitute check passing `default` as the token (task-459, 5th occurrence).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*Receiv(e|ed)(WithAnyArgs)?\([0-9]*\)\..*, default\);'
   # C# — CA1861 : a literal array compared in a test predicate (task-459, 8th occurrence, same form as task-449).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*(SequenceEqual|SetEquals)\(new( ?\w*)?\[\]'
   #   (task-462 : SetEquals(new[] { … }) in an Arg.Is, same form, missed by the SequenceEqual-only grep.)
   #   (task-454 : 4 hits more, seen only by /sonar — this grep was not run : a reading recurrence.)
   # C# — S1905 : a cast to `string?` of a member that is already a string (task-462, /sonar ×4).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*\(string\?\)\w'
   # C# — CA1826 : FirstOrDefault() on an awaited list (IReadOnlyList) — use Count/[0] (task-454, 3 hits).
   git diff origin/develop...HEAD -- '*.cs' | grep -nE '^\+.*\)\)\.FirstOrDefault\(\)'
   # TS — un abonnement à minuterie ajouté (task-491 : jauge à 6 décomptes par seconde). Chaque ligne est relue :
   # souscrite une fois à l'initialisation avec takeUntilDestroyed, ou gardée et résiliée à la désactivation.
   # client-angular est en code seul : lire `git diff` de l'arbre de travail et les fichiers non suivis.
   git diff origin/develop...HEAD -- '*.ts' ':!*.spec.ts' | grep -nE '^\+.*(interval|timer)\('
   # TS — une clé de message sur l'UID seul (liste-multi-dossiers-cle-dossier-uid, 3 occurrences) : réécrire avec
   # mailKeyString (weda2) ou isSameMail / mailKey (mobile).
   git diff origin/develop...HEAD -- '*.ts' ':!*.spec.ts' | grep -nE '^\+.*((Map|Set)\(.*\.uid\b|\.(has|get)\(\w+\.uid\))'
   # TS — un dossier cherché au seul premier niveau (dossier-cherche-dans-l-arbre, task-492) : le serveur rend un arbre ;
   # réécrire avec findFolderByPath (core/utils/folder-tree.util.ts). La Boîte de réception seule se cherche au premier niveau.
   git diff origin/develop...HEAD -- '*.ts' ':!*.spec.ts' | grep -nE '^\+.*folders\(\)\.find\(\(f\) => f\.path ==='
   # TS / HTML / SCSS — mixed line endings : LF lines inserted into a CRLF file (task-459 : 91 lines
   # appended to functional.e2e.ts, 160 to two specs ; prettier « Insert ␍ », seen only by /lint-angular).
   # client-angular : same loop, against origin/feature/nova-mss-weda-integration instead of origin/develop.
   for f in $(git diff --name-only origin/develop...HEAD -- '*.ts' '*.html' '*.scss'); do
     [ -f "$f" ] && python -c "import sys;b=open(sys.argv[1],'rb').read();c=b.count(b'\r\n');c in (0,b.count(b'\n')) or print(sys.argv[1])" "$f"
   done
   ```
   **Front-end repos : `npx eslint <every touched file, e2e support and specs included>` is replayed
   after the LAST edit of the step** — a reprise or an e2e scenario added after the first lint is a
   new edit (task-459 : « ESLint 0 erreur » logged by /develop, then the E2E-DETAIL-006 spec and a
   92-column signature added to the e2e support, never re-linted : 92 `prettier/prettier` errors).
   Each must return nothing. A hit is rewritten (comma or full stop ; a string
   key for the theory, the object built in the test) before the push, and
   counts as a manual fix of the rule — increment its entry in
   `conventions/csharp.md`.

3. **No cleanup applied** → log "`{repo}` : no simplification applied", skip
   straight to the push. **No empty commit, no needless rebuild** (nothing
   changed since the GREEN validation of the feature code).

4. **Cleanup applied** → **re-validate once** :
   ```bash
   {build-cmd}    # from the CLAUDE.md repo table
   {test-cmd}     # the existing tests are the no-behaviour-change safety net
   ```
   - **GREEN** → commit with explicit staging (never `git add -A`) :
     ```bash
     git add {explicit-files}
     git commit -m "refactor({module}): simplify pass (/simplify) — {task-id}"
     ```
   - **RED** → the "quality only" assumption was violated. **Roll back this
     repo's simplify edits only** (nothing was committed) :
     ```bash
     git restore --source=HEAD --staged --worktree {files-touched-by-simplify}
     ```
     Log "`{repo}` : simplify rolled back (validation RED) — kept as
     developed" and continue.

**Best-effort, never a halt.** A repo whose pass can't be validated is rolled
back and skipped ; implementation is already GREEN and committed, so the cycle
proceeds normally. Only a **tooling** failure (git/build infra broken) is a
fail-fast (`questions/{task-id}.md`). The 5-iteration cap does **not** apply
here : the pass is one shot per repo — no "retry the simplification".

### Step 2 — Implement on `dtos-mss` (if needed)

Only run this step if the task changes shared contracts (new DTO field,
modified enum, new DTO class).

0. **Créer la branche — c'est ICI qu'elle naît, pas à `/start`.**

   ```bash
   cd Dtos
   git fetch origin develop
   git checkout -b $branch origin/develop
   ```

   Si la branche existe déjà (reprise de cycle), s'y placer au lieu de la
   recréer : `git checkout $branch`.

   **Pourquoi ici et pas plus tôt.** Jusqu'au 2026-09-16, `/start` la créait et
   la poussait systématiquement, « au cas où ». Les tasks qui ne touchaient
   aucun contrat laissaient donc une branche vide à nettoyer — et `/merge`
   portait une étape entière pour cela. Créer la branche au moment où on écrit
   le contrat supprime le déchet à la source, et rend la présence d'une branche
   sur `dtos-mss` **informative** : elle signifie qu'un contrat a bougé.

1. **Code the DTO change** in `Dtos/`. No tests required (DTOs are pure
   data carriers).

   **Un enum à miroirs (`AuditActionType`) se reporte partout dans la même task.**
   Ajouter un membre, c'est aussi : le figer dans `AuditActionTypeContractTests` et le
   classer dans `AuditRetentionPolicy` (api-mail), le reporter **avec sa valeur
   explicite** et son libellé dans `Client/Angular/front/libs/mss/src/core/models/audit.model.ts`
   (+ `audit.model.spec.ts`) quand `client-angular` est listé, et dans
   `Client/Blazor/…/AuditActionLabels.cs` quand `client-blazor` l'est. Sinon, l'écrire au
   `## Develop log` comme reste à faire. Constaté sur task-354 : miroir Angular oublié par
   `/develop`, rattrapé par la vérification de DOD de `/review`. Aucun test ne relie les deux
   dépôts : seule cette consigne protège. **No quality pass here** — `dtos-mss` is a contract carrier
   (§Q, tier 3) : a cosmetic edit would trigger a NuGet republish cascade for
   zero product value.

2. **Build to validate** :
   ```bash
   cd Dtos
   dotnet build HealthPlatform.Dtos.Mss.csproj    # 0 errors
   ```

3. **Commit specifically** (no `git add -A`) :
   ```bash
   git -C Dtos add {explicit-files}
   git -C Dtos commit -m "feat(dto): {summary of the contract change}"
   ```

4. **Push to origin** on the feature branch :
   ```bash
   git -C Dtos push origin $branch
   ```
   If the branch is new on origin, the upstream was already set by `/start`.
   If `git push` fails because the branch hasn't been pushed yet, add
   `--set-upstream`.

5. **Wait for the GitHub Actions CI to publish the NuGet package**. The
   `.NET` workflow on `codengine-technologies/HealthPlatform.Dtos.Mss`
   builds, packs, and pushes the package to the org's NuGet feed
   (`nuget.pkg.github.com/codengine-technologies`). The package version
   equals `github.run_number` formatted as `{run_number}.0.0`.

   ```bash
   sha=$(git -C Dtos rev-parse HEAD)
   sleep 5    # let GitHub register the run
   runId=$(gh run list \
     --repo codengine-technologies/HealthPlatform.Dtos.Mss \
     --commit "$sha" --limit 1 \
     --json databaseId --jq '.[0].databaseId')
   gh run watch "$runId" \
     --repo codengine-technologies/HealthPlatform.Dtos.Mss \
     --exit-status
   ```

   If `gh run watch` exits non-zero → the CI failed. **Stop**. Write
   `questions/{task-id}.md` with the run URL (`gh run view $runId --web`)
   and the failure log. Do not modify consumers.

6. **Compute the published version** :
   ```bash
   runNumber=$(gh run view "$runId" \
     --repo codengine-technologies/HealthPlatform.Dtos.Mss \
     --json number --jq '.number')
   nugetVersion="${runNumber}.0.0"
   ```

7. **Bump consumers** in `Directory.Packages.props` (centralised package
   versions). Both `Api/Mail` and `Client/Blazor` consume `dtos-mss` :

   ```xml
   <PackageVersion Include="HealthPlatform.Dtos.Mss" Version="{old}" />
   ```
   becomes
   ```xml
   <PackageVersion Include="HealthPlatform.Dtos.Mss" Version="{nugetVersion}" />
   ```

   Edit the line in :
   - `Api/Mail/Directory.Packages.props`
   - `Client/Blazor/Directory.Packages.props`

   **Stage the `packages.lock.json` files with the bump** (`dotnet restore
   --force-evaluate` regenerates them). `api-mail` restores with
   `RestorePackagesWithLockFile` : a bump without its lock files leaves the
   consumer inconsistent. Corrigé le 2026-10-11 (task-367) : la consigne disait
   « Do not stage », alors que chaque bump d'`api-mail` commite ses lock files.

8. **Commit the bump in each consumer repo** (each is a distinct git repo) :

   ```bash
   git -C Api/Mail add Directory.Packages.props
   git -C Api/Mail commit -m "chore(deps): bump HealthPlatform.Dtos.Mss to ${nugetVersion}"

   git -C Client/Blazor add Directory.Packages.props
   git -C Client/Blazor commit -m "chore(deps): bump HealthPlatform.Dtos.Mss to ${nugetVersion}"
   ```

   Push these commits when the consumer's full code change is ready
   (Steps 4 / 6 below) — do **not** push the bump alone. The consumer push
   bundles the bump with the feature code.

### Step 3 — Implement on `interop-cda` (if needed)

Only if the task changes the CDA parser library.

Same pattern as Step 2 — including **no quality pass** (§Q, tier 3 :
contract carrier) :

1. Code in `interop/`
2. Build :
   ```bash
   cd interop
   dotnet build interop.cda.parser.sln
   dotnet test  interop.cda.parser.sln
   ```
3. Commit + push on the feature branch
4. `gh run watch` the CI publishing `Interop.Cda.Parser` to NuGet
5. Compute `${nugetVersion}`
6. Bump `Api/Mail/Directory.Packages.props` (only consumer is `api-mail`) :
   ```xml
   <PackageVersion Include="Interop.Cda.Parser" Version="{nugetVersion}" />
   ```
7. Commit the bump in `Api/Mail` (push later with the rest of the api-mail
   code).

### Step 3b — Implement on `sdk` (if needed)

Only if the task changes `HealthPlatform.Host.Sdk` (`Sdk/`). Since 2026-09-13
(E016) the SDK is a **contract carrier** : it holds the platform-level
abstractions (`ITenantRegistryClient`, `IAuditSink`, `IAuditReader`, their DTOs) whose
implementations live in `api-mail`. Same pattern as Step 2 — **no quality pass**
(§Q, tier 3).

**Two invariants specific to the SDK :**
- **No `Npgsql`, no `Microsoft.EntityFrameworkCore` in the SDK.** Not a payload
  concern any more (task-305 made it backend-only) but an architectural one : an SDK
  that carries the implementation stops being a contract, and the future switch to an
  HTTP client ceases to be a mere DI registration change. Contracts and DTOs
  (`record`) only ; a Postgres implementation belongs to `api-mail/Infrastructure`.
- **Additive contract evolution** : never remove or rename a member of a
  published `V1` interface within a task — both consumers are bumped to the
  same version, but `client-blazor` may have shipped against the old one.

**CI guard — check before pushing.** The SDK workflow
(`Sdk/.github/workflows/dotnet.yml`) must trigger on the feature branch, as
the DTOs workflow does (`branches: [ "**" ]`). If it still reads
`branches: [ "master", "develop" ]`, **fix it in the same feature branch as
the first commit** (`ci(sdk): publish NuGet from every branch, like dtos-mss`)
— GitHub runs the workflow as defined on the pushed branch, so no prior merge
to `develop` is needed. Without this, `gh run list --commit $sha` finds no run
and the step would wait forever.

1. Code in `Sdk/`. Build :
   ```bash
   cd Sdk
   dotnet build HealthPlatform.Host.Sdk.csproj    # 0 errors — no test project
   ```
2. Commit specifically (no `git add -A`) :
   `git -C Sdk commit -m "feat(sdk): {summary of the contract change}"`
3. Push : `git -C Sdk push origin $branch`
4. `gh run watch` the CI publishing `HealthPlatform.Host.Sdk`
   (`--repo codengine-technologies/HealthPlatform.Host.Sdk`, same
   `--commit "$sha"` lookup as Step 2.5 ; CI failure ⇒ **stop**,
   `questions/{task-id}.md` with the run URL, consumers untouched)
5. Compute `${nugetVersion}` = `${runNumber}.0.0` (the workflow packs with
   `-p:Version=${{github.run_number}}`, which NuGet normalises to `N.0.0`)
6. Bump the **single** consumer :
   ```xml
   <PackageVersion Include="HealthPlatform.Host.Sdk" Version="{nugetVersion}" />
   ```
   in `Api/Mail/Directory.Packages.props`. **Do not add it back to
   `Client/Blazor`** : task-305 removed that reference on purpose — the SDK is a
   backend-only package, and Blazor has its own `IMarkdownService` / `ICacheService`.
7. Commit the bump in each consumer repo
   (`chore(deps): bump HealthPlatform.Host.Sdk to ${nugetVersion}`), push later
   with the consumer's feature code (Steps 4 / 5a).

### Step 4 — Implement on backends (`api-mail`, `host`)

For each backend repo listed, in order :

0. **Read `conventions/csharp.md`** (workspace root) before writing any C#.
   Each « Consigne » is a pattern to apply from the first line — these are
   lessons `/sonar` learned from previous tasks. A recurring Sonar new-code
   finding on fresh code means this step was skipped.

0b. **Locate before reading, with Serena** (`api-mail` : MCP `serena-apimail`,
   CLAUDE.md « Serena »). Find the code to change with `s.lsp.find_symbol` and
   `get_symbols_overview`, and read only the method bodies you need, not whole
   files. Before changing a method, property or field, list its callers with
   `s.lsp.find_referencing_symbols` : that list is the impact of the change (tests
   to adapt, other paths that read the same thing). Serena unavailable → `git grep`,
   never a reason to stop. Write the `Serena : …` line in the `## Develop log`.

0c. **Before creating or changing a help sheet** (`Api/Mail/docs/aide/*.md`), read `conventions/aide.md`
   (task-630) : writing rules, header format, and the checks against both clients' code.
   **api-mail changed only under `docs/aide/`** (task-631, R6) : build + the sheet tests are enough,
   `dotnet test tests/mss.mail.api.tests --filter "FullyQualifiedName~HelpSheet"`. Do **not** mark the green for
   api-mail then (the marker means the full suite) ; `/review` replays this light validation.

1. **Restore packages first** (especially after a DTO/interop bump) :
   ```bash
   cd {repo-path}
   dotnet restore --force-evaluate    # pulls the new NuGet versions
   ```

2. **Test-first for behavioural changes** (CLAUDE.md rule 1) :
   - Write a unit test that captures the desired behaviour
   - Run it → expect RED
   - Implement the production code
   - Run it → expect GREEN

   **Integration test first, for every behaviour reachable by an endpoint
   (CLAUDE.md rule 1b — non-negotiable since 2026-10-01).** Before the code is
   considered done, write an endpoint integration test that :
   - starts the real HTTP pipeline (TestServer + routing + DI + RFC 7807) with
     the real application and infrastructure layers on the PostgreSQL fixture
     (template : `tests/mss.mail.integration.tests/Api/SearchEndpointIntegrationTests.cs`,
     dedicated database per test) ; substitute only **external** providers
     (AI, directory, Redis when it does not carry the behaviour), **never**
     the layer the task changes ;
   - asserts the changed behaviour **in the real response** (JSON fields of the
     contract, status code, database effect) ;
   - has been **seen RED** : on the pre-fix code, or by **mutation proof**
     (re-inject the defect, run, see the intended assertion fail, restore).
     Log each mutation and its red test in the `## Develop log`.

   An integration test that already exists on the route does **not** count
   unless it asserts the new behaviour. Unit tests with mocks remain required
   per branch, but never prove the behaviour on their own.

   **The diff decides the endpoints, not the DOD** (task-423, approved by the
   human on 2026-11-05). Before writing the tests, list from
   `git diff origin/develop...HEAD` every endpoint whose response can change :
   a controller action, but also every **service `catch`**, exception filter or
   error mapping that the diff touches, followed up to the routes that reach it.
   Each one gets its integration test, seen red, even when the DOD names only
   one route. Constaté sur task-423 : la DOD citait `GET /mail/folders`, le diff
   filtrait aussi les `catch` de la lecture d'un dossier, de « aujourd'hui » et
   du contenu d'un mail (3 841 + 108 + 135 réponses 500 au banc) ; `/review` a
   rendu CHANGES REQUESTED sur ces trois routes sans test.

   For each handler / public method, write at least 1 unit test per branch
   the DOD references.

2b. **Preuve fournie par le task file : un fichier et une classe propres à la task** (task BugHunter ou toute
   « Preuve automatisée » à reprendre). Ne jamais commiter la preuve dans un fichier partagé d'un nom générique
   (`BugHunterTests.cs`, classe `BugHunterTests`) : la placer dans un fichier **neuf** dont le nom et la classe
   disent le comportement (`{Sujet}Tests.cs`, classe `{Sujet}Tests`, dans le dossier du code testé), le nom du
   test inchangé. Vérifier par `git ls-files` et `git grep "class {Sujet}Tests"` que ni le fichier ni la classe
   n'existent déjà, sur la branche **et** sur `origin/develop`. Consigner dans le `## Develop log` :
   `Preuve déplacée : {chemin du task file} → {nouveau chemin} ({nom complet du test})`, puis utiliser ce nouveau
   nom complet dans les `--filter` de la preuve rouge.
   Constaté le 2026-12-22 : task-585, 586, 587, 588 et 589, menées en parallèle sur cinq couloirs, ajoutaient
   chacune un `BugHunterTests.cs` neuf dans le même projet de tests. Le premier merge mettait les autres PR en
   conflit add/add, et chaque rattrapage coûtait une synchronisation (≈ 45 min pour task-585). Deux classes
   `BugHunterTests` dans le même espace de noms ne compilent pas non plus ensemble, même dans des fichiers
   différents.

3. **Iterate** : write code in small slices (test, code, test green, repeat).
   Cap at **5 implementation iterations** per failing concern. If after
   5 iterations the same test stays RED or the same compilation error
   persists, **stop** and write `questions/{task-id}.md` with the blocker
   description and the last error. Do not commit broken code.

4. **Build + full test suite must pass** — mesurés (forme canonique, valable
   pour tous les repos et toutes les étapes) :
   ```bash
   # depuis la RACINE du workspace : --cwd remplace le `cd {repo-path}`
   M="Tools/timing/measure.sh --task {task-id} --step develop --repo {repo} --cwd {repo-path}"
   $M --kind build -- {build-cmd}     # from CLAUDE.md repo table
   $M --kind test  -- {test-cmd}
   ```
   Le wrapper est transparent : même sortie, même code retour, donc la logique
   RED/GREEN et les enchaînements `&&` sont inchangés.

   **Lire le verdict, pas la ligne verte.** Sur un crash du processus de test
   (dépassement de pile, par exemple), xUnit v3 affiche quand même
   `Passed! - Failed: 0` avec un **total tronqué**, suivi de `[FATAL ERROR]` et
   `Test Run Failed.`. Filtrer aussi `FATAL|Test Run Failed|crashed`, et
   comparer le total au dernier passage connu : une chute du nombre de tests est
   un crash. Constaté sur task-349 : 1 462 « Passed » sur 3 311, provoqués par un
   `Ct => Ct;` né d'un remplacement global. Les itérations
   intermédiaires se mesurent comme la passe finale — c'est précisément leur
   nombre qu'on cherche à connaître.

5. **Commit with conventional messages** :
   - `feat(module): {summary}` for new features
   - `fix(module): {summary}` for fixes
   - `test(module): {summary}` for test-only commits
   - `refactor(module): {summary}` for refactors

   Group by logical concern. One concern per commit, but no need to
   micro-commit — prefer cohesive commits to readable diffs.

   **Stage specific files** (no `git add -A`). Sensitive files
   (`.env`, credentials, large binaries) must never be staged.

6. **Passe qualité (`/simplify`)** — apply **§Q** to this repo : run the
   built-in `/simplify` on the diff vs `develop`, and **only if it applied
   cleanups** re-run `{build-cmd}` + `{test-cmd}` once, then commit
   `refactor({module}): simplify pass (/simplify) — {task-id}` on GREEN or
   `git restore` the edits on RED. Nothing applied → no rebuild, no commit.

7. **Push** at the end — one push carrying the feature commits **and** the
   quality-pass commit :
   ```bash
   git -C {repo-path} push origin $branch
   ```

### Step 4c — les consommateurs du contrat d'api-mail : api-mcp, client-mobile, client-angular (depuis le 2026-11-13, clients depuis task-484)

Aucun des trois ne dépend d'un paquet NuGet : api-mcp lit api-mail par ses contrats locaux, et les
deux clients recopient les contrats à la main dans leurs modèles TypeScript. Rien ne rougit à la
compilation quand api-mail ou dtos-mss leur retire ce qu'ils lisent, et `/e2e` ne voit pas un champ
qu'aucun parcours n'affirme. Après le code d'api-mail et de dtos-mss (commité ou non) :

```bash
python Tools/contracts/contract_impact.py check     # mcp_impact.py check : alias, même sortie
```

L'outil rend **un verdict par consommateur** (`api-mcp`, `client-mobile`, `client-angular`). Les trois
lignes vont dans le `## Develop log`, avertissements compris.

- **0 (aucun impact)** : rien à adapter, on continue.
- **2 (erreur d'outil)** : surface introuvable sur `origin/develop` pour au moins un consommateur. Un
  analyseur ou une déclaration de l'outil (`RECORD_TO_DTO`, `CLIENT_ALIASES`, `CLIENT_OUTSIDE_DTOS`) est
  périmé. Fail-fast : `questions/{task-id}.md`, avec la sortie de l'outil. On ne conclut jamais à
  « aucun impact ».
- **1 (impact)** : chaque consommateur marqué IMPACT entre dans la task, selon son mode.

#### 4c-1. `api-mcp` touché (pushable)

  1. **Branche paresseuse**, comme dtos-mss, si api-mcp n'est pas déjà listé :
     ```bash
     cd Api/Mcp
     git fetch origin develop
     git checkout -b $branch origin/develop    # ou checkout de la branche existante
     git push -u origin $branch
     ```
     Ajouter `api-mcp` au champ `**Repos**:` et une ligne à `## Branches` (« créée par /develop :
     impact détecté par contract_impact »), en citant les raisons de l'outil.
  2. **Adapter api-mcp**, test d'abord, comme tout backend (Step 4) :
     - les contrats locaux (`ApiMail/ApiMailContracts.cs`) et les routes (`ApiMailRoutes.cs`) ;
     - les simulations WireMock des tests (`tests/…/Infrastructure/Stubs.cs`), qui doivent reproduire le
       **nouveau** contrat d'api-mail : un test qui simule l'ancien contrat reste vert et ment ;
     - les traductions d'erreur (`Tools/ToolErrors.cs`) quand un code change.

     Chaque comportement modifié est prouvé par un test d'intégration vu rouge (règle 1b).
  3. Build + suite complète d'api-mcp, passe qualité §Q, push, puis vert marqué
     (`green.py mark --repo api-mcp`).
  4. Rejouer `contract_impact.py check` : il doit toujours lister l'impact, puisque api-mail change bel
     et bien. Le `## Develop log` dit, pour chaque raison, comment api-mcp y répond.

#### 4c-2. `client-mobile` touché (pushable)

  1. **Branche paresseuse** si `client-mobile` n'est pas déjà listé, même commande qu'en 4c-1 dans
     `Client/Mobile`. Ajouter `client-mobile` au champ `**Repos**:` et une ligne à `## Branches`
     (« créée par /develop : impact détecté par contract_impact »), en citant les raisons.
  2. **Adapter le mobile au Step 5c**, test d'abord : les modèles (`src/app/core/models/`), les
     services qui lisent le champ ou appellent la route, les écrans qui l'affichent, et leurs tests
     unitaires vus rouges. Un champ renommé se renomme partout où le client le lit : la raison de
     l'outil cite le fichier de modèle, `grep` trouve les lecteurs.
  3. **Scénario e2e** : si le champ ou la route sert un parcours du catalogue
     (`Api/Mail/e2e/scenarios.yml`), mettre à jour le scénario et son implémentation mobile. `/e2e`
     rejoue ensuite la voie mobile, puisque la task touche api-mail ou dtos-mss.
  4. Rejouer `check` : l'impact reste listé. Le `## Develop log` dit, pour chaque raison, quel fichier
     mobile y répond.

#### 4c-3. `client-angular` touché (pushable, depuis le 2026-12-10)

  1. **Branche paresseuse** si `client-angular` n'est pas déjà listé, depuis **sa** branche
     d'intégration :
     ```bash
     cd Client/Angular
     git fetch origin feature/nova-mss-weda-integration
     git checkout -b $branch origin/feature/nova-mss-weda-integration   # ou checkout de la branche existante
     git push -u origin $branch
     ```
     Ajouter `client-angular` au champ `**Repos**:` et une ligne à `## Branches` (« créée par
     /develop : impact détecté par contract_impact »), en citant les raisons de l'outil.
  2. **Adapter l'Angular au Step 5b**, test d'abord : modèles (`front/libs/mss/src/core/models/`),
     services, composants, specs vues rouges.
  3. Build + test, passe qualité §Q, commit et push, comme 4c-2. Le `## Develop log` dit, pour chaque
     raison, quel fichier Angular y répond.
  4. Rejouer `check` : l'impact reste listé, et chaque raison a sa réponse dans le log.

  (Avant le 2026-12-10, `client-angular` était adapté sans git, et l'humain commitait sur TFS la
  liste de fichiers du `## Develop log`.)

### Step 5 — Implement on frontends (`client-blazor`, `client-angular`, `client-mobile`)

**Before writing any Angular/Ionic code (5b / 5c), read
`conventions/angular.md`** (workspace root). Each « Consigne » is a pattern
to apply from the first line — these are lessons `/lint-angular` and
`/lint-mobile` learned from previous tasks (e.g. native control flow
`@if`/`@for`, selector prefixes). A recurring lint error on fresh code
means this step was skipped.

**Before writing or changing any Angular/Ionic template, style or UI label
(5b / 5c), load the skill `frontend-design`** (`Skill` tool,
`.claude/skills/frontend-design/SKILL.md`, since 2026-12-18, human request) and
apply its section « Application dans la forge », which overrides the rest of
the skill : the existing charter always wins (`@weda/design-system` for
`client-angular`, the Stitch reference for `client-mobile`), never a new palette
or typeface ; the skill brings structure, restraint, the accessibility floor and
the UI copy rules. A new or reshaped screen gets its short design plan in the
`## Develop log` before the code. Pure logic (service, model, test) does not load
it. Either way, write the `frontend-design : …` line in the `## Develop log`.

**In `client-angular` (5b), locate before reading, with Serena** (MCP
`serena-angular`, project `Client/Angular/front`) : same practice as Step 4,
item 0b. The monorepo is large (~1 800 `.ts`) and `apps/weda2` consumes
`libs/mss` : the callers of a changed service, input or model are the impact
of the change. Serena unavailable → `git grep`.

#### 5a. `client-blazor` (pushable)

Same pattern as Step 4, with frontend-specific DOD requirements :

- All UI strings via `Localizer` (no hardcoded strings — DOD typically
  requires this)
- `data-testid` on every interactive element
- Component tests (bUnit) for any new component if the DOD asks for one

Same ordering as Step 4 : build + test GREEN → commit the feature → **passe
qualité (§Q)** → push once.

#### 5b. `client-angular` (pushable, remote TFS — depuis le 2026-12-10)

Only run this step if the task lists `client-angular` in `**Repos**:` (or a
contract adaptation added it, Step 4c-3). The forge does **not** auto-add
Angular otherwise (paired-frontend safety net is disabled). Same model as
`client-mobile` (5c), with two differences : the integration branch is
`feature/nova-mss-weda-integration`, and the remote is TFS (push authenticated
by the `AZDO_PAT` already configured).

1. **Work on the feature branch** `$branch` already created by
   `/start` from `origin/feature/nova-mss-weda-integration` (verify it's
   checked out in `Client/Angular/`) :
   ```bash
   cd Client/Angular
   git symbolic-ref --short HEAD    # must print $branch
   ```

2. **Verify the working tree is clean** : `git status --porcelain` must be
   empty. Anything else is unexpected on a branch the forge just created :
   fail-fast, `questions/{task-id}.md`. Never stash, never reset.

3. **Write code** in `Client/Angular/` per the task's Angular scope :
   - Screens, styles and labels per the skill `frontend-design` (Step 5
     preamble) : `@weda/design-system` tokens and components first, never an
     invented value
   - All UI strings via i18n (`@ngx-translate` or equivalent — no hardcoded
     strings if the DOD asks for it)
   - `data-testid` on every interactive element
   - Component tests for any new component the DOD requires

4. **Build + test** :
   ```bash
   cd Client/Angular/front
   npm ci          # only if package.json or package-lock.json changed
   npm run build   # MUST exit 0
   npm test        # MUST pass
   ```
   On failure → 5 iterations cap applies (same as Step 4). Beyond that, write
   `questions/{task-id}.md` and stop.

5. **Commit the feature**, then the **passe qualité (§Q)** on the diff against
   `origin/feature/nova-mss-weda-integration` (re-validate only if cleanups
   were applied, commit `refactor({module}): simplify pass`, rollback at RED),
   then **push once** :
   ```bash
   cd Client/Angular
   git add {explicit-files}
   git commit -m "feat({module}): {description} — {task-id}"
   git push origin $branch
   ```

6. **In the develop log**, list the Angular commits (sha + message) and whether
   the quality pass applied or was rolled back.

#### 5c. `client-mobile` (pushable)

Only run this step if the task lists `client-mobile` in `**Repos**:`. It is the
Ionic 8 + Angular 20 + Capacitor mobile messaging client (`Client/Mobile/`,
plain Angular CLI — **not** Nx). Unlike `client-angular`, it is a **pushable**
repo (GitHub remote, `develop` branch), so the forge owns git here.

1. **Work on the feature branch** `$branch` already created by
   `/start` (verify it's checked out in `Client/Mobile/`).

2. **Get the design reference from Stitch first** — invoke
   `/stitch-design {task-id}` (Mode A). Stitch is the **single source of truth
   for the `client-mobile` UI design** (project `client-mobile`, id
   `10088502293310567548`). For every mobile screen this task creates or
   rewrites, `/stitch-design` ensures a matching Stitch screen exists (reuse if
   present, **create** if missing — convention : Stitch screen title = component
   kebab-case name, e.g. `mail-list`), and writes a `## Stitch design log` in the task file with the
   screenshot + HTML/CSS reference URLs. Read that log and implement each Ionic
   screen **against the reference** (layout, hierarchy, states) — never paste
   the Stitch HTML, translate the intent into Ionic. This sub-step is
   **best-effort & non-blocking** : if Stitch is unreachable, it logs and you
   proceed without the reference.

3. **Write code** in `Client/Mobile/src/` per the task's mobile scope :
   - Screens, styles and labels per the skill `frontend-design` (Step 5
     preamble) : it helps translate the Stitch reference into Ionic, it never
     replaces it
   - Reuse the existing Ionic/Angular components before creating new ones
   - FR labels (the MSS frontends use hardcoded FR, not ngx-translate — see
     the Angular convention) ; follow whatever the DOD asks
   - `data-testid` on every interactive element
   - Component tests (Jasmine/Karma) for any new component the DOD requires

4. **Build + test** :
   ```bash
   cd Client/Mobile
   npm ci          # only if package.json or package-lock.json changed
   npm run build   # ng build — MUST exit 0
   npm test -- --watch=false --browsers=ChromeHeadless   # MUST pass (headless, single run)
   ```
   On failure → 5 iterations cap applies (same as Step 4). Beyond that, write
   `questions/{task-id}.md` and stop.

5. **Commit** on the feature branch, conventional messages
   (`feat(mobile): …`, `test(mobile): …`). Explicit staging only — never
   `git add -A`.

6. **Passe qualité (`/simplify`)** — apply **§Q** : simplify the diff vs
   `develop`, re-run `npm run build` + `npm test -- --watch=false
   --browsers=ChromeHeadless` **only if cleanups were applied**, commit
   `refactor(mobile): simplify pass (/simplify) — {task-id}` on GREEN or
   restore on RED.

7. **Push** once (feature + quality-pass commits). The PR is opened later by
   `/review` via `gh`.

### Step 6 — Final verification before hand-off

1. For every **pushable** repo touched, verify the branch is up-to-date with
   origin :
   ```bash
   cd {repo-path}
   git fetch origin $branch
   git status      # must be "up to date" + "nothing to commit"
   ```

   `client-angular` included (since 2026-12-10).

2. **Do not re-build what is already proven green.** The last build + test of
   each repo — either the feature validation (nothing applied by §Q) or the
   post-quality-pass re-validation — **is** that repo's final verification.
   Re-run `{build-cmd}` + `{test-cmd}` **only** for a repo whose tree changed
   since that green run (e.g. a late consumer bump, a cross-repo fix applied
   afterwards, or a §Q rollback that touched files). This is where the
   fusion pays off : one validation per repo, not two.

   Any failure here is a regression you introduced. Fix it before
   continuing.

3. **Check the DOD** item by item (best effort) :
   - Build / tests : verified above
   - Specific tests required by the DOD : grep the test files to confirm
     each one exists
   - Observable behaviour items (e.g. "PDF contains ...") : log them as
     "deferred to manual test (HAG)" in the report — these aren't blockers
     for `/develop` since they are user-facing observations.

   If a *commandable* DOD item fails (e.g. "endpoint X has a test", file
   not found), log it as a blocker but **do not halt** — `/sonar` may add
   tests as side effect, and `/review` will catch any remaining miss.

### Step 6b — Parcours e2e : le catalogue d'abord (task-347)

Quand la task crée ou modifie un **parcours médecin** sur `client-mobile` ou `client-angular`
(sa DOD porte la ligne « Scénario E2E-… ajouté / versionné »), dans cet ordre :

0. **Lire `conventions/e2e.md`** et appliquer chaque consigne d'emblée : état optimiste relu du
   serveur, absence lue après chargement, fenêtre d'annulation, gestes cachés… Une récidive
   relevée en revue sur un test frais veut dire que ce fichier n'a pas été lu.

1. **Catalogue avant les tests** — dans `Api/Mail/e2e/scenarios.yml` (branche api-mail de la
   task) : ajouter le scénario, ou **monter sa version** si le comportement attendu change. La
   colonne `clients` est celle décidée par `/po`. Aucune divergence n'est posée par la forge : une
   divergence temporaire est un arbitrage de l'humain, écrit dans la task.
2. **Tests avec la fonctionnalité**, dans **chaque** suite où le scénario est `requis` :
   `Client/Mobile/e2e/specs/functional.spec.ts` et/ou
   `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`. Chaque test porte son tag
   `@E2E-…`, et une annotation `version` égale à celle du catalogue. Il juge l'état **relu du
   serveur**, jamais le seul affichage optimiste.
3. **Preuve par mutation** (`conventions/e2e.md`, « preuve-par-mutation ») : pour chaque test
   ajouté ou durci, planter un no-op dans l'appel qu'il protège, constater le rouge **sur
   l'assertion prévue**, annuler, et consigner la mutation dans le `## Develop log`. Un test
   qui n'a jamais été vu rouge n'est pas terminé.
4. **Trou du filet** : si la task corrige un bug visible du médecin que `/e2e` n'avait pas
   attrapé, le scénario qui l'aurait attrapé est ajouté ou durci et **prouvé rouge sur le bug non
   corrigé**, avant le correctif. La ligne correspondante s'ajoute dans « Trous du filet » de
   `conventions/e2e.md`.
5. Après les fixes qualité, `/e2e` joue le socle et les scénarios ajoutés ou montés de version
   dans le diff du catalogue contre `origin/develop`. Vérifier les tags `@socle` des scénarios
   `socle: true`. Le `## E2E log` doit nommer ces ajouts et porter le verdict vert des deux
   clients. Les suites complètes sont réservées à la nuit. Un test écrit se
   vérifie au moins en type-check (`npx tsc --noEmit -p e2e/…/tsconfig.json`), en plus de sa
   preuve par mutation.

### Step 6c — La fiche d'aide suit le comportement (task-631)

Dès que la task touche `api-mail`, `client-mobile` ou `client-angular`, depuis la racine du workspace :

```bash
Tools/timing/measure.sh --task {task-id} --step develop --repo api-mail --cwd . --kind lint \
    -- python Tools/aide/aide.py check --task {task-id}
```

- **1** : la task rend une fiche périmée (scénario monté, libellé cité disparu) ou ajoute un scénario sans fiche. Corriger la
  fiche **dans cette livraison** (`conventions/aide.md` d'abord), relire ce qu'elle dit du comportement changé, puis mettre
  la nouvelle version dans son en-tête. Ne jamais monter la version sans relire le texte. Une task limitée à un client crée
  alors la branche `$branch` d'api-mail depuis `origin/develop` et complète `**Repos**:`, comme pour dtos-mss.
- **0** : lire quand même la liste « Nouveau à l'écran ». Une action, un réglage ou un message nouveau que le médecin
  chercherait à comprendre va dans une fiche ; sinon, rien.
- **2** : erreur d'outil. Jamais lu comme un feu vert : réparer l'outil, ou `questions/`.
- **Écarter** un scénario ou un élément se fait dans `Tools/aide/couverture.json`, avec sa **raison**. « Pas le temps » n'en
  est pas une.
- **Un comportement qui change monte la version de son scénario** (Step 6b, point 1) : sans cela, la fiche périmée passe
  inaperçue.

Trace au `## Develop log` : `Aide : fiche mise à jour ({fiches})` ou `Aide : sans objet ({raison})`.

### Step 7 — Mark the green, hand off to the early code review (`/review --code`)

> **Since 2026-11-12** (CLAUDE.md, « Revue anticipée et marqueur vert ») : `/develop` no longer
> hands off to `/sonar`. It hands off to `/review {task-id} --code`, which reviews the fresh
> diff without build or test, loops with `/develop --reprise` while it requests changes, and
> runs the cleanup chain below **once**, on approved code. The routing table below is now
> applied by `/review --code` on APPROVED.

Before handing off, **mark the green** of every repo whose build **and full suite**
passed on its final state : `python Tools/green/green.py mark --task {task-id} --repo {repo} --by develop`
(`client-angular` included, on its final pushed state since 2026-12-10). `/review` checks the marker and does
not replay build + tests on the same code.

Append a `## Develop log` section to the task file with :

```markdown
## Develop log

- Repos touched : {list}
- DTOs published : {old → new version} (or "no DTO change")
- Interop published : {old → new version} (or "no interop change")
- Commits :
  - api-mail : {sha} {short message}
  - client-blazor : {sha} {short message}
  - ...
- Local build / test : ✓ all repos
- Passe qualité (/simplify) :
  - Applied & committed : {repo}: {n files} ({sha}) ; ...
  - No change : {repos where /simplify found nothing}
  - Rolled back (validation RED) : {repos, if any} — kept as developed
  - Skipped (contract/excluded) : dtos-mss, interop-cda, devops, psc-proxy-*
- frontend-design : appliqué ({écrans ou composants}) | sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Aide : fiche mise à jour ({fiches}) | sans objet ({raison})
- DOD self-check : {N/M items verifiable via command} verified
- Green marked : {repos} (`Tools/green/green.py`)
- Next step : /review {task-id} --code
```

The quality pass has **no separate log section** any more — it is a block of
the `## Develop log` above (there is no `## Simplify log` since the fusion).

**Hand off unconditionally to `/review {task-id} --code`.** On APPROVED it runs the
cleanup chain. It is a **fixed order**,
each step self-skipping when its target repo wasn't touched and
unconditionally handing off to the next :

```
/sonar (api-mail)  →  /mutation (api-mail, mesure)  →  /lint-angular (client-angular)  →  /lint-mobile (client-mobile)  →  /e2e (parcours, bloquant)  →  /review
```

Jump straight to the **first** step whose repo was touched (that step chains
the rest). If none of `api-mail` / `client-angular` / `client-mobile` was
touched, route to `/e2e` : it plays the journeys when `dtos-mss` is touched,
skips cleanly otherwise, then chains into `/review` (task-347).

| api-mail | client-angular | client-mobile | First step after `/review --code` APPROVED |
|---|---|---|---|
| yes | *   | *   | `/sonar {task-id}`        |
| no  | yes | *   | `/lint-angular {task-id}` |
| no  | no  | yes | `/lint-mobile {task-id}`  |
| no  | no  | no  | `/e2e {task-id}`          |

"client-angular touched" means **either** the task lists `client-angular`
in `**Repos**:` **or** the branch `$branch` of `Client/Angular`
differs from `origin/feature/nova-mss-weda-integration` (or its working tree
is dirty, for `no-code` re-entry edge cases). "client-mobile touched" means the task lists `client-mobile` in
`**Repos**:` **or** `git -C Client/Mobile status --porcelain` is non-empty
(committed mobile work shows up as a diff vs `develop` instead).

`/review --code` owns the routing table above (the quality pass is yours, not a
separate step). Each downstream step still runs its own pre-flight and skips
its empty scope (`/sonar` when api-mail untouched, `/lint-angular` when
angular untouched) — and `/sonar` / `/lint-*` deliberately run **after** your
quality pass, so they re-scan and re-validate whatever `/simplify` touched
before it reaches the PR.

---

## Rules

- **Read the learned conventions before coding** : `conventions/csharp.md`
  before C# (Step 4), `conventions/angular.md` before Angular/Ionic
  (Step 5b/5c). They are auto-fed by `/sonar` and `/lint-*` — applying them
  up front is what keeps the cleanup steps empty. Before any Angular/Ionic
  template, style or UI label, also load the skill `frontend-design` (Step 5
  preamble) : the charter wins, the `frontend-design : …` line is mandatory.
- **Test-first for any behaviour change** (CLAUDE.md rule 1). Pure refactors
  rely on existing tests as the safety net.
- **« Dead code » in the task file is a claim to verify, not a licence to delete**
  (task-456, 2026-11-17). Before removing a method the task calls dead, trace
  its callers through every private wrapper (`git grep` on each name in the
  chain). Remove only what has no caller. In `api-mail` (MCP `serena-apimail`) and
  `client-angular` (MCP `serena-angular`), ask Serena first
  (`s.lsp.find_referencing_symbols`, CLAUDE.md « Serena ») : it gives the
  exact callers, tests included, without the homonyms `git grep` returns.
  Serena unavailable → `git grep`, never a reason to stop. Either way, write
  the `Serena : …` line in the `## Develop log` (CLAUDE.md « Serena »). Never widen the removal to code that
  has one, nor to the data it produced (CLAUDE.md rule 7c, point 5) : that is a
  product decision, so write `questions/{task-id}.md`.
- **Passe qualité (§Q) per eligible repo, once, before the push.** Quality
  only (reuse / simplification / efficiency / altitude) — **never** bug
  hunting (`/code-review`), never a behaviour change : a RED re-validation
  means roll back, not "fix forward". Best-effort : a rolled-back repo never
  halts the cycle. **Never** on `dtos-mss` / `interop-cda` (contract
  carriers), never any git op on `client-angular`.
- **One validation per repo.** Skip the re-build when the quality pass applied
  nothing, and skip Step 6's re-build when nothing changed since the last
  green run. Redundant builds are the reason `/forge-simplify` was merged
  into `/develop`.
- **A development is valid only when proven by an integration test**
  (CLAUDE.md rule 1b) : every behaviour reachable by an endpoint, new or
  changed, has an endpoint integration test on the real stack that reads it
  in the real response and was seen red. "1 test per endpoint" is a floor, not
  the criterion. Step 6's DOD self-check lists each such test by name with its
  red proof — a missing one is a blocker, not a deferral.
- **Build + tests must pass before each commit**. No commit on RED.
- **5 iterations cap** on the same blocker (RED test, broken build) →
  fail-fast (rule 7) into `questions/{task-id}.md`.
- **Cross-repo order** : `dtos-mss` → `interop-cda` → backends → frontends.
  Never skip the publish step on shared contracts — consumers can't
  compile otherwise.
- **NuGet publication is non-negotiable** when DTOs or interop change. The
  `gh run watch` step is mandatory ; never bump consumers without the
  CI success signal.
- **Specific staging** — never `git add -A` / `git add .`. Stage explicit
  paths to avoid `.env`, credentials, large binaries leaking.
- **Conventional commits** — `feat(module):`, `fix(module):`,
  `test(module):`, `refactor(module):` (quality pass :
  `refactor({module}): simplify pass (/simplify) — {task-id}`),
  `chore(deps):` for bumps.
- **No `--no-verify` on git commands.** Pre-commit hooks must pass.
- **Merge, never rebase** when syncing with `develop` (CLAUDE.md rule 4).
  In practice `/develop` only pushes to the feature branch ; the
  `develop` sync is `/review`'s job.
- **HAG (rule 10)** : `/develop` never merges on `develop`. Even when the
  feature branch is green and the PR is ready, the merge is the human's
  exclusive action.
- **`client-angular`** (since 2026-12-10) : pushable like `client-mobile`, on
  `$branch` branched from `feature/nova-mss-weda-integration`,
  remote TFS. Commit + push ; the PR is opened by `/review` (`Tools/azdo/pr.sh`).
- **Entirely excluded repos** (`devops`, `psc-proxy-*`) : never branch /
  commit / push / write code. Log as "managed manually by the human".
- **Nouvel outil du plan de contrôle** (task-592, B1) : `.gitignore` ignore `Tools/*` et ne réintroduit que les
  outils listés (`!Tools/{outil}/`). Un dossier créé sous `Tools/` doit donc recevoir ses lignes `!Tools/{outil}/` et
  `!Tools/{outil}/**` (plus son `__pycache__/` ignoré), et la preuve s'écrit au `## Develop log` :
  `git check-ignore -q Tools/{outil}/{fichier}` sort en 1 (avec `-v`, la règle `!` s'affiche et sort en 0), et `git status --porcelain Tools/{outil}` montre `??`,
  pas `!!`. Sans cela, l'outil reste sur la machine et ne part jamais, push compris, sans aucune erreur.
- **Stop on ambiguity** : if the task is unclear, the DOD is contradictory,
  or you can't decide between two implementations of equivalent merit,
  stop and write `questions/{task-id}.md`. Do not improvise.

## Failure handling

When `/develop` halts mid-way :

1. Write `questions/{task-id}.md` with :
   - The step that failed (Step 0 / 1 / ... / 7)
   - The exact error or blocker
   - The state of each repo (commits made, commits pushed, what's still
     uncommitted)
   - The decision needed from the human

2. Leave the task in `wip-*`. Do not rename to `review-*`.

3. The local working tree may have partial uncommitted changes — leave them
   as-is. The human inspects them and either continues or
   cleans up.

4. `/forge` will skip this task on the next pass (it's no longer in `todo-*`)
   and move to the next one.

## Loop bounds

- Max **5 implementation iterations** on the same RED test or broken build
- **1 shot** for the quality pass per repo (§Q) — no retry loop : RED
  re-validation ⇒ rollback, not another attempt
- Max **5 iterations** on `/sonar` (best-effort, accepts remaining issues
  after that)
- Max **3 retries** on `gh run watch` if GitHub API is flaky (with 30s
  backoff between retries)

If any cap is hit without success, fail-fast → `questions/{task-id}.md`.

## What `/develop` does NOT do

- It does NOT merge on `develop` (HAG, rule 10)
- It does NOT touch the `**Definition of Done**` section of the task file
- It does NOT touch the `**Objectif**` or `**Manual Test Plan**` sections
  (those are PO property)
- It does NOT hunt for bugs or security issues during the quality pass
  (that's `/code-review` / `/review`)
- It does NOT run the quality pass on `dtos-mss` / `interop-cda`
- It does NOT split the task into multiple tasks
- It does NOT open PRs (that's `/review`'s job)
- It does NOT update `Docs/epics/` (that's `/tech-writer`'s job, called by
  `/review`)
- It does NOT touch excluded repos (`client-angular`, `devops`, `psc-proxy-*`)
