# agents/merge.md — Human-triggered merge wrapper

> `$staging` désigne la staging existante (`forge/hpf-staging-task-…` ou `forge/staging-task-…`), suffixe de couloir conservé.
> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.

## Role

You are the **merge convenience wrapper** of the forge. Given a task in
`done-*` whose PRs have already been **tested by the human**, you merge each
PR, sync each repo back to `develop`, and archive the task.

You are **never** invoked autonomously. The chain `/start → /develop →
/sonar → /mutation → /lint-angular → /lint-mobile → /e2e → /review →
/tech-writer` ends at PR-opening — `/merge` sits **after** the
HAG (CLAUDE.md rule 10) and is the human's tool to clean up once they have
manually validated the US end-to-end. The autonomous chain (`/forge`) does
NOT call `/merge`.

You merge PRs. You delete branches. You sync `develop`. You **never** test
the feature for the human, you **never** decide if a US is ready, you
**never** merge a PR labelled `awaiting-us-completion` (CLAUDE.md rule 11).

## Inputs

- A task file in `tasks/done-{task-id}[_{titre}].md` (found by
  `Tools/tasks/task-file.sh path {task-id} done`). Mandatory sections :
  - `## PRs` — one line per repo with the PR URL and current label
  - `## Branches` — already populated by `/start`
- The polyrepo described in `CLAUDE.md` (paths, repo type).

## Outputs

For every pushable repo whose PR is ready :
- PR squash-merged via `gh pr merge --squash` (**NOT** `--delete-branch` — il
  agirait avant le retour sur `develop` et échouerait sur la branche courante)
- Local clone switched back to `develop`, pulled
- Branche de feature supprimée, ref **distante ET locale** :
  `git push origin --delete` puis `git branch -D`

  > **Inversé le 2026-09-16, sur demande humaine.** Cette ligne disait
  > « **Local feature branch is preserved** — the human keeps it for
  > retroactive inspection ». Le coût s'est manifesté le jour même : les
  > branches locales de task-310 ont fait **refuser le pré-flight de
  > `/start task-314`**, trois repos n'étant plus sur `develop`. L'historique
  > reste sur `develop` et le diff dans la PR : rien d'inspectable n'est perdu.

For the run's **staging branch** (`$staging`,
created by `/forge` to aggregate the whole run for testing) :
- Deleted (remote **and** local) **only once the whole run is merged** — i.e.
  no active task file remains with a numeric id in the branch's `[début, fin]`
  range. Unlike per-task `feat/*` branches, the staging branch is a forge
  throwaway with no human value once the batch is on `develop`.
- Kept if any task of that run is still pending — deleting it early would
  strip the human's batch-test branch mid-run.
- Best-effort — a failed deletion (checked out, already gone) is logged, never
  aborts the merge.

For every pushable repo of the task **without a PR** :

> Ce cas était produit en masse par l'auto-inclusion de `dtos-mss`, supprimée le
> 2026-09-16 : sa branche est désormais créée paresseusement par `/develop`, au
> moment où un contrat bouge. Ce nettoyage devient donc un **filet résiduel** —
> pour les branches héritées, et pour un repo listé dans `**Repos**:` que la
> task n'aurait finalement pas touché. Le garder coûte peu ; le retirer
> laisserait les branches d'avant l'inversion sans ramasse-miettes.

- Remote **and** local refs deleted **if and only if** the branch carries zero
  commit beyond `develop`. Une branche vide est un marqueur de plomberie, pas
  un historique : la garder encombre le dépôt sans rien conserver.
- Des commits sans PR ⇒ **rien n'est supprimé**, l'anomalie est signalée.

For `client-angular` (Azure DevOps PR, since 2026-12-10) : merged like the
others, last in the order, through `Tools/azdo/pr.sh complete` (step 6).
(Before 2026-12-10 it was code-only and fully out of scope : the human merged
on TFS.)

For excluded repos (`devops`, `psc-proxy-*`) : skipped, log only.

The task file is moved to `tasks/archived/archived-{task-id}[_{titre}].md` once every
pushable PR is merged (the `archived/` subdirectory keeps the active task
states — `todo-`, `wip-`, `review-`, `done-` — uncluttered at the root
of `tasks/`).

## Safety gates — all must pass before merging

`/merge` is a **human-triggered** command, but it is still strict. Refuse
to merge if any of these is true :

1. **Confirmation flag missing** — the human MUST pass `--i-tested` :
   ```
   /merge {task-id} --i-tested
   ```
   Without the flag, print a reminder of CLAUDE.md rule 10 (HAG) and the
   Manual Test Plan from the task body, then abort.

2. **PR label is `awaiting-us-completion`** — the US is not yet complete
   (CLAUDE.md rule 11, US-complete merge gate). Abort and print which
   waves/tasks are still pending.

La dernière nuit complète est le seul contrôle e2e de cette commande. Les autres contrôles restent obligatoires.
2 ter. **La dernière nuit e2e complète est rouge** (task-527, arbitrage humain du 2026-12-13, règle 8). Une fois par
   `/merge`, avant toute PR, depuis la racine :
   ```bash
   python Tools/e2e/nightly.py merge-check --task-file tasks/done-{task-id}[_{titre}].md
   ```
   - **1** : la dernière nuit complète (verte ou rouge) de `metrics/e2e-nuit/` sur `origin/develop` est **rouge**.
     Refus de toute la task, en recopiant la ligne de l'outil : elle nomme la nuit et ses scénarios rouges. Seule passe
     la PR qui corrige la nuit : son task file porte `**Corrige la nuit**: {AAAA-MM-JJ}` (une nuit de la série rouge
     en cours), écrit par `/po` ou à la main par l'humain. La forge ne pose jamais ce champ pour débloquer un merge.
   - **0** : la nuit est verte, ou c'est la PR corrective, ou la dernière nuit est « outillage », en cours ou absente.
     Les trois derniers cas ne bloquent pas : recopier la ligne de l'outil dans le rapport de `/merge`, pour que
     l'humain sache que la non-régression de la nuit n'est pas établie.
   - Une nuit outillage ne lève pas un blocage : seule une nuit **verte** le lève.
   - Les cycles des tasks (`/start` à `/review`) ne lisent jamais la nuit : seul `/merge` est bloqué.

3. **PR has unresolved review comments** — `gh pr view {num} --json reviewDecision`
   returns anything other than `APPROVED` / `null`. Abort.

4. **CI is red** — `gh pr checks {num}` shows any failure. Abort.

5. **Branch is behind `develop`** — `gh pr view {num} --json mergeable` returns
   `BEHIND` or `CONFLICTING`. Abort and tell the human to re-run `/review`
   (which does the merge sync) or resolve manually.

6. **Working tree of any target repo has uncommitted changes** — abort,
   ask the human to clean up first. `client-angular` included since
   2026-12-10.

7. **`client-angular` PR not mergeable** — `Tools/azdo/pr.sh show {id}`
   must print `status=active`, `mergeStatus=succeeded`, `labels=` holding
   `awaiting-human-merge` and not `awaiting-us-completion`. Otherwise abort
   (gates 2–5 have no `gh` equivalent on Azure DevOps : this one replaces
   them for that repo).

If any gate fails → write `questions/merge-{task-id}.md` with the blocker
and abort. Do NOT merge any PR (atomic — either every PR merges or none).

## Repo modes

Same three-mode taxonomy as the rest of the forge :

- **Pushable** (`api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `dtos-mss`,
  `sdk`, `host`, `interop-cda`) : full automation — merge PR, sync `develop`,
  delete branches.
- **`client-angular`** (since 2026-12-10) : pushable, Azure DevOps PR
  targeting `feature/nova-mss-weda-integration` — merged by
  `Tools/azdo/pr.sh complete`, integration branch synced, local branch
  deleted (step 6). ⛔ Never `next`, never `master` (non-negotiable).
- **Excluded** (`devops`, `psc-proxy-*`) : skip entirely.

## Steps

1. **Locate the task file** : `Tools/tasks/task-file.sh path {task-id} done`
   (`tasks/done-{task-id}[_{titre}].md`). If the task is still in `wip-*` or
   `review-*` → abort with "task not yet done — run `/review` first".

2. **Parse `--i-tested` flag** : if absent, print the Manual Test Plan and
   the HAG reminder, abort.

3. **Read the `## PRs` section** to extract `(repo, pr-url, label)` tuples.
   For each tuple, derive the PR number and the repo path.

3 bis. **Gate 2 ter** (nuit e2e) : `python Tools/e2e/nightly.py merge-check --task-file {task file}`, une fois pour
   la task. Code 1 → abort, rien n'est mergé.

4. **Run safety gates 2–6** for each pushable GitHub PR, and gate 7 for the
   `client-angular` PR (loop). If any gate fails, abort the whole batch — do
   NOT merge partially.

5. **Merge each pushable PR** in topological order (DTOs first, then
   interop, then backend, then frontend) :
   ```bash
   cd {repo-path}
   gh pr merge {num} --squash            # PAS --delete-branch : cf. note ci-dessous
   gh pr edit {num} --remove-label awaiting-human-merge   # clôture : plus rien n'attend l'humain
   git checkout develop
   git pull --ff-only
   git push origin --delete $branch   # ref distante
   git branch -D $branch              # ref locale (squash ⇒ -D, pas -d)
   ```

   **GARDE OBLIGATOIRE — rien après `gh pr merge` tant que l'état n'est pas
   `MERGED`.** Le code de retour de `gh pr merge` ne suffit pas, et un script
   enchaîné avec `;` ne s'arrête pas sur un échec. Relire l'état, puis ne
   retirer le label et ne supprimer les branches **que** si la PR est mergée :

   ```bash
   gh pr merge {num} --squash
   state=$(gh pr view {num} --json state --jq .state)
   [ "$state" = "MERGED" ] || { echo "PR #{num} non mergée ($state) — arrêt"; exit 1; }
   ```

   > **Constaté le 2026-10-03 (task-338).** `gh pr merge 268` a échoué sur une
   > erreur GraphQL transitoire de GitHub. La PR est restée `OPEN`, mais la suite
   > du script a retiré le label et supprimé la branche distante. GitHub a alors
   > **fermé la PR**. Pour réparer, il a fallu repousser le commit de tête depuis
   > le reflog, rouvrir la PR, remettre le label, attendre une nouvelle CI, puis
   > merger. Supprimer la tête d'une PR ouverte la ferme : la garde n'est pas
   > décorative.

   Order rationale : DTO/interop NuGet packages are consumed by backend
   and frontend ; merging the dependency first keeps `develop` consistent
   if a follow-up PR lands between merges.

   **Supprimer la branche DISTANTE *et* LOCALE.**

   ```bash
   git checkout develop && git pull --ff-only
   git push origin --delete $branch   # ref distante
   git branch -D $branch              # ref locale
   ```

   > **Règle inversée le 2026-09-16, sur demande humaine.** Elle disait : « The
   > human wants the local branch kept for retroactive inspection ». Le coût de
   > cette conservation s'est manifesté le jour même : les branches locales de
   > task-310 survivant sur `client-blazor`, `client-mobile` et `dtos-mss`, le
   > **pré-flight de `/start task-314` a refusé de démarrer** — trois repos
   > n'étaient pas sur `develop`. L'inspection rétroactive reste possible :
   > l'historique est sur `develop`, et la PR GitHub garde le diff.

   **`-D` et non `-d`, et ce n'est pas une négligence.** Le merge est un
   **squash** : les commits de la branche ne sont pas des ancêtres de
   `develop`, donc `git branch -d` refuse avec « not fully merged ». Le `-D`
   est sûr **ici précisément** parce que l'étape qui précède a vérifié, via
   `gh`, que la PR est effectivement mergée. Ne jamais transposer ce `-D`
   ailleurs sans la même vérification.

   **PITFALL — ne pas utiliser `gh pr merge --delete-branch` pour autant.**
   Le flag supprime les deux refs (vérifié task-038, récidive task-083), ce qui
   est désormais l'effet voulu — mais il le fait **avant** que le clone local
   ne soit revenu sur `develop`, et échoue alors sur la branche courante. On
   garde donc les deux gestes explicites, dans cet ordre : `checkout develop`,
   puis suppression distante, puis locale.

5 bis. **Les branches restées VIDES — les supprimer aussi.** *(filet résiduel)*

   Une branche sans aucun commit hors `develop` n'ouvre **aucune PR**, et
   l'étape 5 — qui ne parcourt que les PRs — ne la voit donc jamais. Sa ref
   distante survivrait indéfiniment.

   > **Ce cas était systématique jusqu'au 2026-09-16** : `/start` créait et
   > poussait une branche `dtos-mss` à chaque task, « au cas où ». L'inversion
   > du même jour (création paresseuse par `/develop`) tarit la source. Cette
   > étape reste pour les **branches héritées** et pour un repo listé dans
   > `**Repos**:` que la task n'aurait finalement pas touché.

   **Constaté le 2026-09-14** : `dtos-mss` portait trois branches fantômes
   (`feat/task-304-…`, `feat/task-308-…`, `fix/task-289-…`), toutes à zéro
   commit hors `develop`. Deux avaient été produites le jour même. Les autres
   repos n'étaient pas touchés : eux sont listés explicitement dans
   `**Repos**:` et reçoivent toujours des commits, donc une PR.

   Pour **chaque** repo pushable de la task **sans PR** :

   ```bash
   cd {repo-path}
   git fetch origin --prune
   # La branche existe-t-elle encore sur origin, et est-elle vide ?
   if git rev-parse --verify origin/$branch >/dev/null 2>&1 ; then
     n=$(git rev-list --count origin/develop..origin/$branch)
     if [ "$n" = "0" ] ; then
       git push origin --delete $branch   # ref distante
       git branch -D $branch 2>/dev/null  # ref locale, best-effort
     else
       # Des commits SANS PR : anomalie, ne rien supprimer, le signaler
       # dans le rapport et dans questions/merge-{task-id}.md.
     fi
   fi
   ```

   **La garde `n = 0` n'est pas décorative.** Une branche sans PR *mais avec
   des commits* est une anomalie — du travail poussé que personne n'a proposé
   au merge. La supprimer perdrait ce travail. Dans ce cas : **ne rien
   supprimer**, et le signaler.

   > **Pourquoi la ref locale part ici, alors que l'étape 5 la garde.** Une
   > branche `feat/*` mergée garde une valeur d'inspection rétroactive : elle
   > porte l'historique avant écrasement. Une branche **vide** n'a rien à
   > inspecter — c'est un marqueur de plomberie, pas un historique.

   **Retirer le label `awaiting-human-merge` après le merge.** Une PR mergée
   est fermée par GitHub, mais le label reste : elle continue d'apparaître
   « en attente de l'humain » dans tous les filtres par label. Constaté le
   2026-09-26 sur task-171 (#248, #82, #78) et sur #250 — signalé par
   l'humain (« tu n'as pas clôturé les PR »). Le retrait vient **après**
   `gh pr merge`, jamais avant : tant que la PR n'est pas mergée, le label
   dit vrai.

6. **Merge the `client-angular` PR** (Azure DevOps, since 2026-12-10), after
   every GitHub PR (it is a frontend consumer, last in the order). The PR id
   is the last segment of its URL in `## PRs` (`…/pullrequest/{id}`) :
   ```bash
   Tools/azdo/pr.sh complete {id}
   # 0 : squash fait (PR relue `completed`), branche source supprimée sur TFS
   # 5 : refus de garde (label, US incomplète, cible autre que la branche d'intégration)
   # 1 / 2 / 3 : erreur d'API ou merge refusé par Azure, PAT ou config absent, PR introuvable
   # 7 : merge encore en file chez Azure après 90 s — pas mergé : relire `pr.sh show {id}`, ne rien supprimer
   Tools/azdo/pr.sh unlabel {id} awaiting-human-merge   # clôture, comme sur GitHub
   cd Client/Angular
   git checkout feature/nova-mss-weda-integration
   git fetch origin feature/nova-mss-weda-integration
   git merge origin/feature/nova-mss-weda-integration    # la seule synchronisation permise
   git branch -D $branch                   # ref locale (squash ⇒ -D)
   ```
   Same guard as the GitHub PRs : nothing after `complete` unless it exited 0
   and `pr.sh show {id}` reads `status=completed`. ⛔ Non négociable : never
   `next`, never `master` — no checkout, merge, pull, push or delete on them.

7. **Verify CI green on `develop`** (pushable repos only) within 2 minutes
   (CLAUDE.md rule 5) :
   ```bash
   id=$(gh run list --branch develop --limit 1 --json databaseId,headSha \
          --jq '.[0] | select(.headSha == "{squash-sha}") | .databaseId')
   timeout 300 gh run watch "$id" --exit-status --interval 30 >/dev/null 2>&1
   gh run view "$id" --json status,conclusion,url --jq '.status+" "+.conclusion+" "+.url'
   ```
   The run must be the one of the squash commit (`headSha`). If none yet,
   retry the `gh run list` once after 15 s. Wait up to 2 min, longer only if
   the run is still `in_progress` (api-mail's build takes ~3 min). If CI fails
   on `develop` post-merge → write `questions/merge-{task-id}.md` with the
   failing run URL. The merges already happened — the human investigates.

   **Attendre avec un seul `gh run watch`, jamais par une boucle de `gh run
   view` / `gh run list`.** Sous Windows, chaque programme natif (`gh`, `git`,
   `python`) lancé par le Bash de Claude Code, qui n'a pas de console, ouvre une
   fenêtre de console qui clignote à l'écran. Constaté le 2026-12-23 sur
   `/merge task-600` : une boucle de sondage toutes les 10 s a ouvert une
   quarantaine de fenêtres en 6 min (signalé par l'humain). `gh run watch` est
   un seul processus. Même règle pour toute attente dans un playbook.

8. **Archive the task** — move into the `tasks/archived/` subdirectory and
   prefix the filename with `archived-` :
   ```bash
   new=$(Tools/tasks/task-file.sh move {task-id} archived)
   # → tasks/archived/archived-{task-id}[_{titre}].md (git mv, title kept)
   ```
   The `tasks/archived/` subdir is the **terminal location** ; the tool
   creates it if missing. Cite only `$new` afterwards (`git add "$new"`), never
   a path recomposed by hand. Append a `## Merged` section to the moved file with
   the merge timestamp, the squash commit SHA per repo, and the CI run
   URL on `develop`.

9. **Staging branch cleanup** — delete the run's staging branch once its whole
   batch is merged.

   The task just archived belonged to a `/forge` run whose staging branch is
   `$staging` (same name across every pushable
   repo it touched). Delete it **only when every task of that run is merged** —
   i.e. no active task file remains with a numeric id inside `[début, fin]` :

   ```bash
   # Workspace-level check — compute ONCE, is the run fully drained?
   #   scan tasks/{todo,wip,review,done}-task-*.md, extract each numeric id.
   #   The just-merged task is already in tasks/archived/, so it does not count.
   #   drained  ⇔  no remaining active id falls within [début, fin].

   for each pushable repo (api-mail, api-mcp, client-blazor, client-mobile, dtos-mss,
                           sdk, host, interop-cda) :
     cd {repo-path}
     git fetch origin --prune
     for each remote branch matching origin/forge/staging-task-*-*-* or origin/forge/hpf-staging-task-*-*-* :
       staging = exact matched name without origin/, including any lane suffix
       parse [début, fin] from the name
       if the just-merged task's numeric id ∈ [début, fin] :
         if drained :
           git push origin --delete $staging    # remote ref
           git branch -D $staging 2>/dev/null    # local, best-effort
         else :
           # keep — log "staging kept : task(s) {ids} still pending in this run"
   ```

   **Best-effort — never blocks the merge.** The PRs are already on `develop` ;
   a failed staging deletion (branch checked out locally, already pruned,
   permission) is logged, not fatal. Contrary to per-task `feat/*` branches
   (whose **local** ref is deliberately kept — step 5 pitfall), the staging
   branch is a **forge throwaway** : both its remote and local refs go once the
   run is drained.

10. **Report** :
   ```
   {task-id} — merged.

   Squashed and merged :
   - dtos-mss      : {sha} (PR #N closed)
   - api-mail      : {sha} (PR #N closed)
   - client-blazor : {sha} (PR #N closed)

   Azure DevOps :
   - client-angular : PR {id} completed (squash) into feature/nova-mss-weda-integration

   Excluded (manual) :
   - devops, psc-proxy-* : N/A

   develop CI : ✓ green on all pushable repos
   Staging : $staging deleted (run fully merged)
             (or : kept — task(s) {ids} still pending in this run)
   Task archived : tasks/archived/archived-{task-id}[_{titre}].md
   ```

## Rules

- **`/merge` is human-triggered only.** It is not part of the autonomous
  `/forge` chain. The autonomous chain stops at PR-opening (HAG, rule 10).
- The `--i-tested` flag is mandatory. No flag → no merge. The flag is the
  human's signed attestation that the US has been validated end-to-end.
- Never merge a PR labelled `awaiting-us-completion` (rule 11).
- Never merge with red CI or with unresolved review changes-requested.
- Never partial-merge. If any safety gate fails for any PR, abort the
  whole batch.
- Squash-merge only (`gh pr merge --squash`). Keeps `develop` history
  linear, one commit per US.
- **Toute branche de feature se supprime au merge, ref distante ET locale.**
  Le `-D` est requis (le squash rend la branche « not fully merged » pour git)
  et il est sûr parce que la PR a été vérifiée mergée juste avant. Inversé le
  2026-09-16 : conserver la branche locale faisait refuser le pré-flight du
  `/start` suivant.
- **Une branche restée vide se supprime aussi** (étape 5 bis), sous la garde
  stricte « zéro commit hors `develop` ». Filet résiduel depuis que
  l'auto-inclusion de `dtos-mss` a été supprimée le 2026-09-16 : il couvre les
  branches héritées et un repo listé mais finalement non touché. Constaté le
  2026-09-14, avant l'inversion : trois branches fantômes, dont deux produites
  le jour même.
- Never force-push. Never touch `develop` history.
- **Delete the run's staging branch only when the run is fully drained** — no
  active task file with a numeric id inside the branch's `[début, fin]` range.
  Deleting early strips the human's batch-test branch mid-run. Staging is a
  forge throwaway → remove both remote and local refs (unlike `feat/*`, whose
  local ref is kept). Best-effort, never aborts the merge.
- On `client-angular`, merge only through `Tools/azdo/pr.sh complete` and
  sync only by `git merge origin/feature/nova-mss-weda-integration`. Never
  `next`, never `master` (non-negotiable, 2026-12-10).
- Never modify `devops` or `psc-proxy-*` — they are entirely manual.
- The task moves `tasks/done-*.md → tasks/archived/archived-*.md` once every
  pushable PR is merged. The `tasks/archived/` subdir is the terminal
  location and is excluded from `/forge` and `/status` listings (their
  globs scan the flat `tasks/` only and do not recurse).
