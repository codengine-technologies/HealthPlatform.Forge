# /recette — Recette humaine d'une task sur le poste

Usage :
- `/recette task-467` : monte le code de la task dans l'environnement réel du poste, puis guide la recette.
- `/recette task-467 ok` : la recette est bonne. Tout est défait, puis `/merge` est proposé.
- `/recette task-467 ko` : la recette a trouvé des écarts. Tout est défait, les bases sont restaurées, les constats
  sont écrits dans la task, et la reprise est préparée.
- `/recette --etat` : la recette en cours, s'il y en a une.

Purpose : les VM codent, et l'humain teste sur son poste (décision humaine du 2026-12-15, preuve sur task-467). La
recette tourne dans l'**environnement réel** : connexion PSC, proxy local, ports habituels, et base de la boîte
choisie par l'adresse que rend Keycloak. Seul le **code** est jetable : les dépôts de la task sont des copies légères
(`git worktree`) dans `D:\recette\{task-id}\`. Les clones de l'humain ne changent pas. `/e2e` a déjà joué les
parcours synthétiques ; la recette montre ce qu'il ne voit pas : la vraie connexion, la vraie boîte, les vraies
données.

> **HAG inchangé** (règle 10). `/recette` ne merge jamais. `ok` propose `/merge {task-id} --i-tested`, que l'humain
> tape lui-même.

Outil : `python Tools/recette/recette.py {start|stop|restore|discard|status} {task-id}` (tests :
`python -m unittest Tools/recette/test_recette.py`). Ses codes : 0 fait ; 2 erreur d'outil ; 3 précondition non
remplie, rien n'est touché ; 4 conflit de fusion avec la branche d'intégration, tout est défait ; 5 montage lancé
mais pas prêt, tout est défait et les bases sont rendues.

## Conditions

- **Le poste Windows de l'humain**, depuis VS Code ou la CLI. Jamais sur une VM : l'outil refuse (code 3).
- **La task est en `done-*` ou `review-*`** : la recette suit l'ouverture des PR.
- **Une recette à la fois.** Les ports habituels doivent être libres (5052, 7012, 17254, 8100, 4200, 5341, 8400).
  L'outil n'arrête **rien** de lui-même : il liste les ports pris, et l'humain arrête son AppHost ou ses fronts de dev.

## `/recette {task-id}` — monter

1. `Tools/repos/pull.sh` (plan de contrôle à jour), puis `Tools/timing/step.sh start --task {task-id} --step recette`.
2. `python Tools/recette/recette.py start {task-id}`. L'outil :
   - sauvegarde le registre `mss_registry` et les bases de boîtes de dev de `postgres-pgvector`, jamais celles du
     banc ;
   - crée une copie détachée de chaque dépôt lancé (api-mail, client-mobile, client-angular). Il prend la branche
     de la task si elle en a une, sinon la branche d'intégration (`feature/nova-mss-weda-integration` pour
     client-angular, jamais `next` ni `master`). Une branche en retard est **fusionnée localement** avec son
     intégration ; un conflit arrête la recette (code 4) ;
   - recopie les fichiers locaux non versionnés (`.env`, certificat de contournement, `.csproj.user`) ;
   - lance en parallèle le build de l'AppHost et un `npm ci` dans chaque front ;
   - retire les conteneurs persistants du clone de dev avec `docker rm -f`. Les volumes nommés restent, et ces
     conteneurs se recréent au prochain lancement normal ;
   - lance l'AppHost (profil `https`), le mobile et weda2, puis attend les ports.

   Mesuré le 2026-12-15 sur task-468 : 114 s, sans geste humain. L'arrêt prend 24 s, la restauration 37 s.
3. Code 3 : dire la raison telle quelle, sans contourner. Codes 4 et 5 : l'outil a déjà tout défait. Le dire, avec
   le journal à lire, et terminer avec `step.sh end --task {task-id} --step recette --status failed`.

   **Code 4, proposer la synchronisation** (task-539). La branche a pris du retard sur sa branche d'intégration
   pendant que d'autres tasks étaient mergées, et la fusion est en conflit. Pour chaque dépôt lancé, lister en lecture
   seule les fichiers en conflit et les commits arrivés depuis :
   ```bash
   git -C {dépôt} fetch -q origin
   git -C {dépôt} merge-tree --write-tree --name-only origin/{intégration} origin/{branche} | sed '1d;/^$/,$d'
   git -C {dépôt} log --oneline origin/{branche}..origin/{intégration}
   ```
   Dire si le conflit touche du code ou seulement un registre (le catalogue `e2e/scenarios.yml`), puis **proposer**
   la synchronisation sans l'écrire. Sur l'accord de l'humain :
   - à la fin du `## Code Review Summary`, `### Passage N (synchronisation avec {intégration}, constatée par la
     recette du {date}) — CHANGES REQUESTED`, avec les dépôts, les fichiers en conflit, les commits arrivés et
     ce que la fusion doit garder de chaque côté. Ses rubriques `#### À corriger par la reprise` (« S1 —
     synchroniser… ») et `#### Arbitrage humain` (en général « Aucun nouveau ») ;
   - `**Synchronisations**: N+1`, champ créé à 1 sous `**Reprises**`. **`**Reprises**` ne bouge pas.** À la
     quatrième synchronisation, ne rien relancer : `questions/{task-id}.md`, les merges ne sont pas ordonnés ;
   - `Tools/tasks/task-file.sh move {task-id} wip`, `git add {nouveau chemin}`, puis `lane.sh sync` **sans chemin**,
     comme au `ko` (étape 5) ;
   - la relance reste le geste de l'humain : `/pilote --reprendre {task-id}` (le worker joue
     `/develop {task-id} --synchro`), ou `/develop {task-id} --synchro` pour une task du poste.
   Conseil à donner : recetter puis merger une task avant de lancer la recette de la suivante sur les mêmes fichiers,
   sans quoi chaque merge en rend une autre périmée.
4. Monté : présenter à l'humain :
   - les adresses : weda2 https://localhost:4200, mobile http://localhost:8100, API https://localhost:7012, Seq
     http://localhost:5341 ;
   - les commits montés, et les dépôts de la task que la recette ne lance pas (api-mcp, dtos-mss…), le cas échéant ;
   - le `## Manual Test Plan` de la task, étape par étape ;
   - **des données qui exercent le changement**. Les chercher en lecture seule dans les bases locales de dev, avec le
     MailId, le dossier, l'UID, l'objet et le patient. Exemple de task-467 : un ASAT `H` dans les bornes, un INR
     `AA`. Le mail doit être dans la boîte où l'humain est connecté : dire de quelle boîte il s'agit. Ces données sont
     fictives, mais elles ne sortent jamais du poste : ni Telegram, ni service externe.
5. Pendant la recette, **noter chaque écart au fil de l'eau**, avec ce qui était attendu, ce qui a été vu, l'endroit
   (client, mail, écran) et la cause lue dans le code de la copie. Cette liste servira au `ko`. Un point qui
   supprime ou change un comportement existant de `develop` est un **arbitrage** : poser la question à l'humain
   dans la conversation. Une demande sans lien avec la task (« il faudrait pouvoir… ») n'est pas un écart : la noter
   pour un `/po` ultérieur.
6. Couper l'API pour un cas de panne : arrêter seulement le processus de l'API de la recette (ressource `mss-mail-api`
   de l'AppHost), jamais autre chose.

## `/recette {task-id} ok`

1. `python Tools/recette/recette.py stop {task-id}`, puis `discard {task-id}`. Les bases ne sont **pas** restaurées :
   après le merge, `develop` porte le même code, et ce que la recette a écrit (migration comprise) est au bon niveau.
2. Dans le task file, ajouter `## Retours de recette` (ou y ajouter une sous-section) :
   `### Recette du {date} — **ok** (humain, poste)`, avec les commits montés et ce qui a été vérifié.
3. `Tools/timing/step.sh end --task {task-id} --step recette --status ok`, **avant** le push : il régénère
   `## Timings` et ajoute sa ligne au journal. Puis
   `Tools/lanes/lane.sh sync "chore({task-id}): recette humaine ok" {chemin du task file}` (le journal part avec,
   task-539), et lire `git status -sb` (mémoire `lane-sync-pieges-renommage-et-reseau`).
4. Proposer `/merge {task-id} --i-tested`, sans le lancer : c'est le geste de l'humain (règle 10).

## `/recette {task-id} ko`

1. `python Tools/recette/recette.py stop {task-id}`, puis `restore {task-id}`, puis `discard {task-id}`. Les bases de
   dev reviennent à leur état d'avant la recette. Le Redis de l'AppHost est parti avec ses conteneurs. Ce que
   l'humain a fait sur la messagerie de test (envois, suppressions) reste fait : c'est le vrai serveur.
2. **Arbitrages d'abord** : chaque écart noté comme arbitrage (étape 5 du montage) doit être tranché par l'humain
   avant d'écrire. Un arbitrage resté ouvert part en `#### Arbitrage humain`, et la reprise ne le touche pas.
3. Écrire dans le task file, avec l'outil Edit, en ancrant chaque insertion sur un titre en début de ligne :
   - `## Retours de recette`, placée juste avant `## Timings`, avec :
     - `### Recette du {date} — **ko** (humain, poste)` et les commits montés ;
     - **Vérifié conforme** ;
     - **À corriger par la reprise**, avec `R1`, `R2`… : constat, endroit, cause lue dans le code, attendu, preuve
       demandée. Toujours un test vu rouge. Si le parcours est visible du médecin et que `/e2e` ne l'a pas vu : le
       trou du filet (scénario e2e et ligne dans `conventions/e2e.md`, règle d'or) ;
     - **Arbitrage humain** : les décisions prises, avec leur date, ou celles qui restent ouvertes ;
     - **Non vérifié** : ce que la recette n'a pas atteint ;
   - à la fin du `## Code Review Summary`, un passage `### Passage N (recette humaine du {date}) — CHANGES REQUESTED`.
     Ses rubriques `#### À corriger par la reprise` (R1, R2… en une ligne chacun, avec renvoi aux Retours de
     recette) et `#### Arbitrage humain` sont celles que lit `/develop --reprise` ;
   - `**Reprises**: N+1`. À 5, ne rien relancer : écrire `questions/{task-id}.md`, c'est la règle 13.
4. `Tools/timing/step.sh end --task {task-id} --step recette --status changes`, **avant** le push (même raison qu'au
   `ok`).
5. `new=$(Tools/tasks/task-file.sh move {task-id} wip)`, puis `git add "$new"` : `git mv` ne déplace que le
   fichier, et le contenu modifié (passage, compteur) resterait hors de l'index, donc hors d'un sync sans chemin
   (relevé par la revue de task-539). Puis `Tools/lanes/lane.sh sync "chore({task-id}): recette humaine
   ko — {R1…}"` **sans chemin**, pour que la suppression de l'ancien nom parte aussi, et le journal avec (indexé
   par `lane.sh` lui-même). Vérifier d'abord `git diff --cached --name-status` : seul le renommage du task file
   (`R`, contenu compris) doit y figurer.
   Ensuite, contrôler `git status -sb`.
6. **Relance**. Elle n'est jamais automatique : seul l'humain la demande.
   - Si la task a un `**Couloir**: forge-N`, l'humain tape `/pilote --reprendre {task-id}` depuis le chat du bot
     `pilote-forge` ou une session Orca. Le worker de la VM joue `/develop {task-id} --reprise`, puis la chaîne va
     jusqu'à `/review`, qui met à jour les PR existantes.
   - Sans couloir (task faite sur le poste), l'humain lance `/develop {task-id} --reprise` lui-même.
   - Les PR restent ouvertes pendant la reprise. `/merge` refuse une task qui n'est pas en `done-*`.

## Règles

- **Ne merge jamais**, ne pousse aucun code. Seul le plan de contrôle est poussé, par `lane.sh sync`.
- **N'arrête rien que la recette n'a pas lancé.** L'outil ne retire que ce qu'il a créé (différence avec l'état
  d'avant), plus les conteneurs persistants du clone de dev, qu'il recrée au prochain lancement.
- **Aucune donnée de santé hors du poste.** Les données de test se citent dans la conversation et dans le task file
  (MailId, UID, nom du patient fictif), jamais dans un message Telegram.
- **Le `ko` restaure toujours les bases.** La sauvegarde n'est effacée qu'après la restauration, ou après un `ok`.
