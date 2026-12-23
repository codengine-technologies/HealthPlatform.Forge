# /start — Create the working branch(es) for a task

Usage :
- `/start {task-id}` — create the branches and **chain into `/develop`**
  (default — autonomous implementation by the forge).
- `/start {task-id} --no-e2e` — default chaining, but **`/e2e` is bypassed** on the human's
  request (see step 8b). Combinable with `--no-code` and `--no-sonar`.
- `/start {task-id} --no-sonar` — default chaining, but **`/sonar` is bypassed** on the human's
  request (see step 8c). Combinable with `--no-code` and `--no-e2e`.
- `/start {task-id} --no-code` — create the branches and **stop**. The task
  stays in `wip-*` and the human implements in WindSurf manually. No
  `/develop` invocation.

Purpose : create the working branch(es) in the repo(s) declared by the task
file. By default the forge then writes the code itself (`/develop`) ; the
`--no-code` flag is the escape hatch when the human wants to handle the
implementation in WindSurf (e.g. exploratory work, design-heavy changes,
or anything Sonar / `/develop` would mishandle).

**The forge writes code by default.** The lean "forge does not write code"
philosophy was inverted on 2026-04-27 — see CLAUDE.md "Forge philosophy".

## Steps

`/start` s’exécute dans la session courante. Seul `/pilote` répartit les tâches sur les VM.
Si le poste interdit une étape, signaler le blocage sans changer de couloir.

0. **Pre-flight : forge-automated repos on `develop`**

   Iterate **only over the forge-automated repos** in CLAUDE.md and verify
   each is on its `develop` branch. The set is :

   - `api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `dtos-mss`, `sdk`, `host`, `interop-cda`
   - `client-angular`, contrôlé contre **sa** branche d'intégration
     `feature/nova-mss-weda-integration` (son `develop`), depuis le 2026-12-10 — voir
     ci-dessous, contrôle inconditionnel

   **Exception humaine** : si le task file porte `**Pré-flight**: limité aux Repos — décision
   humaine du {date}`, ne contrôler que les repos de son `**Repos**:` (CLAUDE.md, « Pre-flight
   for `/start` »). Seul l'humain écrit ce champ ; la forge ne le pose jamais d'elle-même.

   **`Client/Angular` — non négociable (décision humaine du 2026-12-10)** : contrôlé à **chaque**
   `/start`, que la task touche `client-angular` ou non, et **même** sous l'exception ci-dessus.
   ```bash
   Tools/azdo/pr.sh preflight   # 0 : sur feature/nova-mss-weda-integration ; 6 : autre branche (sur stderr)
   ```
   Code 6 → `Client/Angular` entre dans la liste des fautifs, et `/start` refuse comme pour les
   autres. Seul `Tools/repos/preflight.sh` (ci-dessous) peut ramener ce dépôt sur
   `feature/nova-mss-weda-integration`, dans ses seules conditions. La forge ne touche jamais `next`
   ni `master` sur ce dépôt (le hook `verify-before-push.sh` bloque toute commande git qui les vise).

   **Explicitly skipped** (do NOT check their branch) :

   - `devops`, `psc-proxy-server`, `psc-proxy-client`, `psc-proxy-dto` —
     entièrement hors automation

   **Le contrôle passe par un seul outil, jamais par une comparaison composée à la main** (task-533,
   décision humaine du 2026-12-15) :

   ```bash
   Tools/repos/preflight.sh                        # depuis la racine ; une ligne par dépôt
   Tools/repos/preflight.sh --repos {clés de **Repos**}   # sous l'exception « limité aux Repos »
   Tools/azdo/pr.sh preflight                      # puis le verrou de Client/Angular, inchangé
   ```

   `preflight.sh` contrôle chaque dépôt ci-dessus (`client-angular` toujours, même avec `--repos`).
   `host` n'a pas de `.git` : noté, jamais bloquant. Un dépôt resté sur la branche d'une task
   **finie** est **ramené** sur sa branche d'intégration (`develop`, ou
   `feature/nova-mss-weda-integration` pour `client-angular`, jamais `next` ni `master`), puis avancé
   comme le fait `pull.sh`. Il faut que **tout** tienne :
   - arbre propre : ni modification suivie, ni fichier indexé, ni fichier non suivi (les ignorés,
     `.serena/` compris, ne comptent pas) ;
   - branche d'une task reconnue : `{feat|fix|chore}/task-NNN-…` ou `{feat|fix|chore}/hpf-task-NNN-…` ;
   - task en `done-` ou `archived-`, dans le plan de contrôle local **et** sur `origin/develop` : un
     état vivant d'un côté l'emporte ;
   - aucun commit non poussé, sauf pour une task archivée (squash et branche distante supprimés par
     `/merge`).

   Une task en `todo-`, `wip-` ou `review-`, ou sans task file, une branche manuelle ou staging, un
   arbre sale ou un commit non poussé : **refus**, avec la raison. La branche quittée n'est jamais
   supprimée, et rien n'est forcé : ni `checkout -f`, ni `reset`, ni `stash`, ni `clean`.
   - **0** → chaque dépôt est sur sa branche d'intégration. **Garder les lignes `basculé : …`** :
     elles vont dans la sortie de `/start` et dans la note de tête de `## Branches` (step 7).
   - **1** → **abort**, en recopiant les lignes `REFUS` de l'outil, par exemple :

   ```
   /start refusé — les repos suivants ne sont pas sur leur branche d'intégration :
   api-mail        REFUS : sur fix/hpf-task-468-… — task-468 en review- : cycle en cours
   client-mobile   REFUS : sur fix/hpf-task-467-… — arbre sale : ?? notes.txt

   Finis, stash ou checkout develop dans ces repos (feature/nova-mss-weda-integration
   pour client-angular), puis relance /start.
   ```

   `pr.sh preflight` reste le verrou de `Client/Angular` (code 6 → refus) : après une bascule, il rend 0.
   Hors de ces conditions, la forge ne bascule aucune branche : elle signale, et l'humain range.

0b. **Récupérer la dernière version de tous les dépôts** (demande humaine du 2026-12-10) :

   ```bash
   Tools/repos/pull.sh   # depuis la racine ; une ligne par dépôt
   ```

   Après le pré-flight, avant de lire le task file. L'outil fait `git fetch origin {branche}` puis
   `git merge --ff-only origin/{branche}` sur le plan de contrôle et sur chaque dépôt automatisé :
   `develop`, ou `feature/nova-mss-weda-integration` pour `client-angular` (jamais `next` ni `master`).
   Il ne change jamais de branche, ne crée aucun commit de fusion et ne touche pas au travail local.
   Tests : `bash Tools/repos/test_pull.sh`.
   - **0** → tout est à jour.
   - **1** → au moins un dépôt n'a pas pu avancer : sur une autre branche, `develop` local divergé
     d'origin, modification locale que la mise à jour écraserait, ou fetch en échec. **Non bloquant** :
     les branches de la task partent d'`origin` de toute façon (step 5). Recopier les lignes
     `NON MIS À JOUR` dans la sortie de `/start` : un client resté en retard serait rejoué tel quel
     par `/e2e` sans que la task le touche.
   - Lignes **`ATTENTION`** (le code de sortie n'en dépend pas) :
     - `CLAUDE.md a changé` → **relire `CLAUDE.md`** (Read) avant l'étape 1 : la session l'a chargé à
       son démarrage et en garde sinon l'ancienne version.
     - `.claude/settings.json a changé` → les hooks de cette session restent les anciens jusqu'à une
       nouvelle session. Le dire dans la sortie de `/start` ; ne pas s'arrêter.
     - `… n'est pas exécutable dans git` → appeler ce script par `bash {script}`, et corriger par la
       commande `lane.sh sync` que la ligne donne.

1. **Locate the task file** : `Tools/tasks/task-file.sh path {task-id} todo` — it finds
   `tasks/todo-{task-id}.md` as well as the titled `tasks/todo-{task-id}_{titre}.md`. Exit 1
   (missing) or 2 (two files for the id) → abort and print its message.

1b. **Contre-analyse des fiches BugHunter** (décision humaine du 2026-12-23) :

   ```bash
   python Tools/contre-analyse/gate.py check {task file}
   ```

   - **0** → task hors BugHunter, ou contre-analyse qui permet de la développer : continuer.
   - **3** → task `**Origine**: BugHunter BH-…` sans contre-analyse : invoquer `Skill(contre-analyse, "{task-id}")`
     dans le même tour, puis relancer la porte. 0 → continuer à l'étape 2.
   - **4** → verdict qui retient la task (`à trancher`, `registre`, `doublon`, `écarter`) sans décision humaine
     « développer » : écrire `questions/{task-id}.md` (si la contre-analyse ne l'a pas déjà fait), **arrêt propre**,
     sans branche ni réservation. `/forge` passe à la task suivante.
   - **2** → erreur d'outil : fail-fast, `questions/{task-id}.md`.

2. **Read the task** and extract :
   - `**Repos**:` → comma-separated list of repo keys (plural, mandatory).
     A full-stack US lists at minimum `api-mail, client-blazor, client-angular`.
   - `**Single frontend**:` (optional, default `false`) → if `true`, skip the
     paired-frontend safety net below
   - `**Dependencies**:` → if any dep is not in `done-*`, abort and name it
   - Choisir le type (`feat` par défaut, `fix` ou `chore`). En cas de doute, demander à l’humain.
     Depuis la racine, calculer une seule fois le nom complet avant tout changement de dossier.
     `branch=$(Tools/tasks/task-file.sh branch {task-id} {type}) || exit $?`
     Le titre du fichier, ou le H1 des anciens fichiers, fournit le slug de 40 caractères au plus.
     Conserver ce nom dans `## Branches` pour tous les dépôts, y compris les branches paresseuses.


3. **Resolve the target repos** :
   - Start with the list from `**Repos**:`
   - **Paired frontends safety net** : **disabled**. `/start` never
     auto-adds `client-angular` when `client-blazor` is listed (or
     vice-versa). The PO opts into Angular code generation by listing
     `client-angular` explicitly. Without an explicit listing, Angular
     stays a manual implementation by the human.
   - **N'auto-inclure `dtos-mss` sous AUCUN prétexte.** Règle inversée le
     2026-09-16 : sa branche est désormais créée **paresseusement** par
     `/develop`, au moment où il touche un contrat (voir CLAUDE.md, « Repo à
     branche PARESSEUSE »). Une task qui ne change aucun DTO ne doit laisser
     aucune trace sur ce repo.
   - Deduplicate
   - Abort if any entry is unknown (not in the CLAUDE.md repo table)

4. **For each target repo**, look up its mode :
   - `devops`, `psc-proxy-*` → **entirely excluded**. Skip with the note
     "managed manually by the human".
   - `client-angular` → **pushable, remote TFS**, branche d'intégration
     `feature/nova-mss-weda-integration` (depuis le 2026-12-10 ; avant, mode code-only
     sans branche).
   - All other repos → **pushable** (origin is GitHub, integration branch `develop`).

4b. **Réserver la task pour ce couloir** (couloirs parallèles, depuis le 2026-12-10) :

   ```bash
   Tools/lanes/lane.sh claim {task-id}   # imprime tasks/wip-{task-id}[_{titre}].md
   ```

   Avant la fusion, `claim` commite à part les mesures en attente dans `metrics/timings.jsonl`.
   La fusion `union` conserve ainsi les ajouts des autres couloirs et la mesure de début de `/start`.
   Aucun stash manuel n’est nécessaire. Si la réservation échoue, le commit de mesure reste local.

   La réservation se fait **avant** toute branche : deux couloirs ne doivent jamais créer ni
   pousser la même `$branch`. `claim` fusionne `origin/develop` dans le plan de
   contrôle, passe la task en `wip-*`, écrit `**Couloir**: {couloir}` sous `**Repos**:`,
   commite et pousse. Le push sur `origin/develop` fait foi : si un autre couloir a poussé
   entre-temps, la réservation est défaite et retentée.
   - **0** → task réservée ; le chemin imprimé est le seul à citer ensuite.
   - **3** → un autre couloir l'a prise : **arrêt propre**, sans `questions/` ni branche.
     `/forge` passe à la task suivante.
   - **4** → la task touche un porteur de contrat (`dtos-mss`, `sdk`, `interop-cda`) déjà
     touché par une task en cours : **arrêt propre**, la task reste en `todo-*` pour un
     prochain passage. `/forge` passe à la suivante.
   - **1 ou 2** → conflit de fusion ou push refusé : fail-fast, `questions/{task-id}.md`.

5. **Create the branch** in each target repo from the latest `develop` :

   **Pushable repos** (default — origin is GitHub) :
   ```bash
   cd {repo-path}
   # Garde (task-366) : le chemin doit être la RACINE d'un dépôt. Sinon git
   # remonte jusqu'au plan de contrôle et la branche y est créée et poussée.
   # --show-prefix est vide à la racine d'un dépôt. Ne pas comparer --show-toplevel
   # à pwd : sous Git Bash, l'un rend « D:/… », l'autre « /d/… » (constaté task-367).
   [ -z "$(git rev-parse --show-prefix)" ] || abort "{repo-path} n'est pas un dépôt git"
   git fetch origin develop
   git checkout -b $branch origin/develop
   git push -u origin $branch
   ```

   **`client-angular`** (remote TFS, depuis le 2026-12-10) : même commande, depuis sa branche
   d'intégration. Le dépôt est `Client/Angular` (la garde s'y applique) ; le workspace Nx
   `Client/Angular/front` n'est qu'un sous-dossier. Le push s'authentifie par le PAT
   `AZDO_PAT`, déjà configuré.
   ```bash
   cd Client/Angular
   [ -z "$(git rev-parse --show-prefix)" ] || abort "Client/Angular n'est pas un dépôt git"
   git fetch origin feature/nova-mss-weda-integration
   git checkout -b $branch origin/feature/nova-mss-weda-integration
   git push -u origin $branch
   ```

   **Excluded repos** (`devops`, `psc-proxy-*`) :
   - Skip entirely. Add the note "managed manually by the human" to the
     `## Branches` section.

6. **Rename the task** : déjà fait par la réservation (step 4b), qui a déplacé la task en
   `tasks/wip-{task-id}[_{titre}].md`, titre conservé. Ne **pas** rappeler
   `Tools/tasks/task-file.sh move` : la task n'est plus en `todo-*`.

7. **Append a `## Branches` section** to the wip task file, listing every repo
   with its mode (`pushed` or `manual`) and the relevant info :

   ```markdown
   ## Branches
   - `api-mail` (pushed) : feat/hpf-task-001-signalr — https://github.com/.../tree/feat/hpf-task-001-signalr
   - `client-blazor` (pushed) : feat/hpf-task-001-signalr — https://...
   - `client-angular` (pushed, TFS) : feat/hpf-task-001-signalr — depuis feature/nova-mss-weda-integration
   - `devops` (manual) : managed manually by the human
   ```

   Si le pré-flight (step 0) a basculé des dépôts, la section commence par une note qui recopie ses
   lignes `basculé : …` (règle 8 de task-533) :

   ```markdown
   > **Pré-flight** : bascule de `api-mail` fix/hpf-task-467-… (task-467 en done-) → develop @1a2b3c4d ;
   > `client-angular` fix/hpf-task-467-… (task-467 en done-) → feature/nova-mss-weda-integration @5e6f7a8b.
   ```

8. **Parse the optional `--no-code` argument** :

   - If an argument is `--no-code` (legacy forms `no-code` / `nocode` still
     accepted) → **skip step 9**. Annotate the
     `## Branches` section with a leading note :

     ```markdown
     > **Mode** : no-code — l'humain implémente dans WindSurf, pas de chaînage automatique vers /develop.
     ```

   - Otherwise → continue to step 9.

8b. **Parse the optional `--no-e2e` argument** (also `no-e2e`, in any position after the
   task id) — **human request only** :

   - Write, just under the `**Repos**:` line of the wip task file, the field :

     ```markdown
     **E2E**: bypass — décision humaine du {YYYY-MM-DD} (`/start --no-e2e`)
     ```

   - Annotate the `## Branches` section with a leading note :

     ```markdown
     > **E2E** : bypass demandé par l'humain au /start — /e2e ne jouera aucune voie ; la PR le dira.
     ```

   - Nothing else changes : the chain still runs `/e2e`, which reads the field, skips the lanes
     (measured skip) and hands over to `/review`. The DOD stays the contract : a journey scenario
     the DOD requires is still written in the catalog and in each client.
   - The field may also be written by hand in a `todo-*.md` before `/start` or `/forge` (which
     takes no argument) : same effect. **The forge never writes it on its own initiative.**

8c. **Parse the optional `--no-sonar` argument** (also `no-sonar`, in any position after the
   task id) — **human request only**. Same mechanism as 8b :

   - Write, just under the `**Repos**:` line of the wip task file, the field :

     ```markdown
     **Sonar**: bypass — décision humaine du {YYYY-MM-DD} (`/start --no-sonar`)
     ```

   - Annotate the `## Branches` section with a leading note :

     ```markdown
     > **Sonar** : bypass demandé par l'humain au /start — /sonar n'analysera pas api-mail ; la PR le dira.
     ```

   - The chain still runs `/sonar`, which reads the field, skips (measured) and hands over to
     `/lint-angular`. Build, tests, rule 1b and the code review are unchanged.
   - The field may also be written by hand in a `todo-*.md` (for `/forge`). **The forge never
     writes it on its own initiative.**

9. **Chain into `/develop`** (default behaviour) :

   Invoke `/develop {task-id}` immediately. The task stays in `wip-*` and
   `/develop` takes over the implementation **including the `/simplify`
   quality pass** (integrated sub-step since the 2026-08-31 fusion of
   `/forge-simplify`), then chains into `/sonar` (api-mail), then
   `/lint-angular` (client-angular), then `/lint-mobile` (client-mobile), then
   `/e2e`, then `/review`, then `/tech-writer`. `/sonar`,
   `/lint-angular` and `/lint-mobile` skip cleanly when there's nothing to
   do. The full autonomous loop runs
   end-to-end without human prompt — the only mandatory human action is
   **merging the resulting PR** (HAG, CLAUDE.md rule 10).

10. **Report** to the human :

    **Default mode** (chained into `/develop`) :
    ```
    Branch(es) created for {task-id} :
    - {repo} (pushed / local-only)
    - ...

    Chaining into /develop now (code + tests + passe qualité /simplify) → /sonar → /mutation → /lint-angular → /lint-mobile → /e2e → /review → /tech-writer.
    (/sonar, /mutation, /lint-angular et /lint-mobile skip clean si leur repo n'a pas été touché.)
    The PR(s) will land with label awaiting-human-merge — you merge
    when ready (HAG rule 10).
    ```

    **`no-code` mode** :
    ```
    Branch(es) created for {task-id} (no-code mode) :
    - {repo} (pushed / local-only)
    - ...

    The task is now WIP. Go implement in WindSurf on those branches.
    When you are done, run /review {task-id}.
    ```

## ⏱️ Instrumentation (obligatoire)

Borne l'étape et mesure chaque commande coûteuse — c'est ce qui rend le coût
du cycle **mesuré** au lieu d'estimé :

```bash
Tools/timing/step.sh start --task {task-id} --step start
Tools/timing/measure.sh --task {task-id} --step start --repo {repo} \
    --cwd {repo-path} --kind {kind} -- {commande}
Tools/timing/step.sh end --task {task-id} --step start --status ok
```

- **Kinds de cette étape** : aucune commande coûteuse (git seulement) — seules les bornes d'étape sont mesurées
- Le pré-flight balaie 7 repos : la borne d'étape suffit à savoir ce que coûte l'entrée dans le cycle.
- `step.sh end` est appelé **aussi** quand l'étape skip proprement
  (`--status skipped --note "{raison}"`) ou fail-fast (`--status failed`) — un
  skip non mesuré est un trou dans le journal, pas une mesure à zéro.
- `measure.sh` est **transparent** : sortie et code retour inchangés, la
  commande est exécutée telle quelle (donc sûr autour du scanner Sonar et de
  `npm test -- --watch=false`). Une panne du harnais ne casse jamais l'étape.
- Protocole complet et vocabulaire des kinds : `Tools/timing/README.md`.

---
## Rules

- **1 US = 1 task file = 1 branch name** on every pushable repo the US touches,
  `client-angular` included since 2026-12-10 (branched from
  `feature/nova-mss-weda-integration`). No split `todo-back-*` / `todo-front-*` — one unified task.
- Never create a branch on a repo not declared in `**Repos**:` — **sans
  exception** depuis le 2026-09-16. `dtos-mss` n'est plus auto-inclus : sa
  branche est créée paresseusement par `/develop`.
- Never create a branch on `devops` or `psc-proxy-*` — entirely manual
- Never skip dependencies
- Never branch from a stale local ref — always `git fetch origin develop` first
  (`git fetch origin feature/nova-mss-weda-integration` for `client-angular`)
- `/start` itself never writes code — it only creates branches. The
  `/develop` chaining (step 9) is what writes code, and only when the
  `--no-code` flag is absent.
- The `--no-code` flag is the **only** way to opt out of autonomous
  implementation. Once chosen, the task is the human's responsibility
  until they manually trigger `/review`.
