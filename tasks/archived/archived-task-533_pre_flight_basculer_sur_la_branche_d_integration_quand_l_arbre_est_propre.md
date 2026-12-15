# todo-task-533 — Pré-flight : basculer sur la branche d'intégration quand l'arbre est propre

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : un outil de `Tools/repos/` et ses tests, `Tools/azdo/pr.py` si
le contrôle de `Client/Angular` doit le connaître, `.claude/commands/start.md` (step 0), `agents/orchestrator.md`
(pré-flight de `/forge`), `Tools/pilot/brief-start.md`, `CLAUDE.md` (« Pre-flight for `/start` »))*
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-15 : « Changer de branche au départ quand l'arbre est propre. »
>
> **Constat du 2026-12-15** : `/pilote 530 532 470` a lancé un `/start` sur forge-1, forge-2 et forge-3. Les trois se
> sont arrêtés au pré-flight, avant toute réservation (`pr.sh preflight` code 6 pour `Client/Angular`) : api-mail,
> client-mobile et client-angular étaient restés sur la branche de la task précédente de la VM
> (`fix/hpf-task-467-…`, `fix/hpf-task-468-…`, `fix/hpf-task-469-…`), trois tasks déjà en `done-*`, arbres propres.
> Les workers ont rendu « geste humain, la forge ne bascule pas de branche ».
>
> **Pourquoi la VM reste sur l'ancienne branche** : `/review` finit sur la branche `feat/*` de la task, et c'est
> `/merge` qui ramène les clones sur `develop` (`agents/merge.md`, inversion du 2026-09-16). Or `/merge` se joue sur le
> poste de l'humain, jamais sur la VM qui a codé. Chaque fin de cycle laisse donc la VM inutilisable pour le cycle
> suivant, jusqu'à un geste à la main.

## Objectif

Au départ d'un cycle, la forge ramène elle-même sur sa branche d'intégration un dépôt resté sur la branche d'une task
**finie**, quand rien ne peut s'y perdre. Une VM qui a fini une task peut en prendre une autre sans geste humain. Le
refus actuel reste entier dès qu'un travail local ou une task vivante est en jeu.

Cette task **inverse** la règle « The forge never switches branches on the human's behalf » de `CLAUDE.md` (« Pre-flight
for `/start` »), sur décision humaine du 2026-12-15, et dans les seules conditions ci-dessous.

## Règles

1. **Où** : au pré-flight de `/start` (step 0) et au pré-flight de `/forge` (`agents/orchestrator.md`, §1), **sur
   chaque dépôt que le pré-flight contrôle**. C'est la liste actuelle des dépôts automatisés, `Client/Angular` compris.
   Avec `**Pré-flight**: limité aux Repos`, c'est la liste du task file, et `Client/Angular` reste contrôlé dans tous
   les cas. Bornée aux seuls repos de la task, la bascule laisserait refuser le pré-flight sur les autres.
2. **Branche cible** : la branche d'intégration du dépôt, et rien d'autre. C'est `develop`, ou
   `feature/nova-mss-weda-integration` pour `client-angular`. **Jamais `next` ni `master`** (verrou du hook
   `verify-before-push.sh` inchangé). `dtos-mss` suit la règle commune (`develop`). `host` n'a pas de `.git` : il est
   noté, jamais basculé ni bloquant, comme aujourd'hui.
3. **Bascule permise** seulement si **toutes** les conditions suivantes tiennent. Sinon, refus comme aujourd'hui, avec la
   raison :
   - **arbre propre** : aucune modification suivie, indexée ou non, et aucun fichier non suivi. Les fichiers ignorés
     par git ne comptent pas, `.serena/` compris (exclu par `.git/info/exclude`) ;
   - **branche d'une task reconnue** : nom `{type}/task-{NNN}-…` ou `{type}/hpf-task-{NNN}-…`, avec `type` = `feat`,
     `fix` ou `chore`. La reconnaissance ne prend pas `task-52` pour `task-529`, comme pour la règle 5 de task-529 ;
   - **task finie** : son task file est en `done-*` ou dans `tasks/archived/` (`Tools/tasks/task-file.sh path`) ;
   - **rien de non poussé** : chaque commit de la branche est présent sur une branche distante. Seule exception, une
     task `archived` : sa PR a été mergée en squash, la branche distante a été supprimée par `/merge`, et le contenu
     est sur la branche d'intégration.
4. **Task vivante → refus** : une branche dont la task est en `todo-*`, `wip-*` ou `review-*`, ou sans task file
   trouvé, n'est **jamais** basculée, même avec un arbre propre. La raison nomme la task et son état, par exemple
   « task-468 en review- : cycle en cours ». Un cycle en cours sur un autre couloir, ou une reprise en attente, ne
   perd ainsi jamais sa branche.
5. **Autres branches → refus, comme aujourd'hui** : une branche que l'humain a créée à la main, une branche staging
   `forge/hpf-staging-…`, ou tout nom non reconnu par la règle 3. La forge ne décide pas pour une branche qu'elle ne
   sait pas rattacher à une task finie.
6. **Après la bascule** : la branche d'intégration est mise à jour comme le fait déjà `Tools/repos/pull.sh` (fetch,
   avance rapide seulement). La branche quittée **n'est pas supprimée** : la suppression reste le travail de `/merge`.
   Puis le pré-flight continue.
7. **Tout ou rien par dépôt, jamais de perte** : la bascule ne force rien. Pas de `checkout -f`, de `reset`, de
   `stash` ni de `clean`. Si git refuse, le dépôt entre dans la liste des fautifs avec le message de git.
8. **Traçabilité** : chaque bascule sort une ligne, avec le dépôt, la branche quittée, la task et son état, et la branche
   d'arrivée avec son SHA. Ces lignes figurent :
   - dans la sortie de `/start` et dans le rapport de `/forge` ;
   - dans le task file réservé, en note de tête de `## Branches` : « Pré-flight : bascule de … ».

   Un refus garde le message actuel, complété de la raison par dépôt : arbre sale (et quoi), task vivante, commits non
   poussés, branche non reconnue.
9. **Hors champ** : `/merge`, `/review` et `/recette` ne changent pas. La suppression des branches locales restées sur
   une VM, et le nettoyage des branches staging, ne sont pas traités ici.

## Definition of Done

- [ ] Un outil de `Tools/repos/` décide et fait la bascule d'un dépôt selon les règles 2 à 7. Il est appelé par le
      step 0 de `/start` et par le pré-flight de `/forge`, sans contrôle composé à la main dans les playbooks
      *(règles 1 à 7)*
- [ ] Tests de l'outil sur de vrais dépôts git jetables, chaque cas vu rouge avant le code et consigné dans le
      `## Develop log` :
  - [ ] **propre → bascule** : branche d'une task `done-*`, arbre propre, commits poussés → le dépôt est sur sa
        branche d'intégration, mise à jour, et la branche quittée existe encore *(règles 3, 6)*
  - [ ] **sale → refus** : un cas par motif (modification suivie, fichier indexé, fichier non suivi, commit non
        poussé), sans aucun changement de branche ni de fichier. Un fichier ignoré ne fait pas refuser *(règles 3, 7)*
  - [ ] **task vivante → refus** : branche d'une task `wip-*`, puis `review-*`, arbre propre → refus qui nomme la
        task et son état *(règle 4)*
  - [ ] task `archived` dont la branche distante a été supprimée → bascule *(règle 3, exception)*
  - [ ] branche non reconnue (manuelle, staging) → refus, et `task-52` n'est pas pris pour `task-529` *(règles 3, 5)*
  - [ ] `client-angular` : la cible est `feature/nova-mss-weda-integration`, jamais `next` ni `master` *(règle 2)*
- [ ] `bash Tools/repos/test_pull.sh` et `bash Tools/tasks/test_task_file.sh` restent verts, ainsi que
      `python -m unittest Tools/azdo/test_pr.py` si `pr.py` est touché
- [ ] `.claude/commands/start.md` (step 0), `agents/orchestrator.md` (§1 Pre-flight) et `Tools/pilot/brief-start.md`
      décrivent la bascule et ses refus. La phrase « The forge does NOT switch branches itself » est remplacée, pas
      contredite *(règles 1, 8)*
- [ ] `CLAUDE.md`, « Pre-flight for `/start` » : la règle inversée porte un encadré daté (décision humaine du
      2026-12-15, constat de `/pilote 530 532 470`) et le nouveau comportement. Les règles `Client/Angular` (règles
      1 et 2 du 2026-12-10) restent intactes
- [ ] La trace de la règle 8 est écrite dans la sortie de `/start` et dans la note de `## Branches` du task file réservé
- [ ] Règle d'or 7 : le diff du plan de contrôle est relu par l'humain avant le push, et poussé quand aucun couloir n'a
      de task en `wip-` ni `review-` (`/status`)
- [ ] Mesure (règle d'or 5) : le nombre de `/start` refusés au pré-flight sur une branche de task finie est relevé
      avant (constat du 2026-12-15 : 3 sur 3), puis sur les `/pilote` suivants

## Manual Test Plan

- Depuis la racine, jouer les tests : `bash Tools/repos/test_pull.sh`, puis les tests du nouvel outil, puis
  `bash Tools/tasks/test_task_file.sh`.
- Sur une VM restée sur la branche d'une task `done-*`, arbre propre (cas du 2026-12-15 sur forge-1 à forge-3) :
  lancer `/start {task-id}` sur une task `todo-*`. Le pré-flight annonce une ligne de bascule par dépôt, et le cycle
  démarre. La note de `## Branches` du task file réservé porte les mêmes lignes.
- Même VM, avec un fichier non suivi créé dans `Api/Mail` : `/start` refuse, et cite « arbre sale » et le fichier
  pour `api-mail`. Aucun dépôt n'a changé de branche.
- Avec un dépôt sur la branche d'une task en `review-*` : `/start` refuse et nomme la task et son état.
- Vérifier par `git -C Client/Angular branch --show-current` qu'après une bascule, `Client/Angular` est sur
  `feature/nova-mss-weda-integration`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de la forge, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — outillage de développement
- **Exigences DSR honorées** : non applicable — aucun comportement produit
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — aucun accès PS ; les accès git passent par les identifiants déjà posés sur
  chaque machine
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — la trace de la bascule est un journal de la forge (noms de branches, SHA), sans
  donnée de santé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé ; la trace ne porte que dépôt, branche, task et SHA
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles

## Branches

- `forge` (plan de contrôle `HealthPlatform.Forge`) : pas de branche, commit sur `develop`, **non poussé** avant la
  relecture humaine (règle d'or 7). Task traitée sur le poste, dans la session de l'humain (comme task-527 à 529).

## Develop log

**Outil** : `Tools/repos/preflight.sh [--repos clé,…]`, tests `bash Tools/repos/test_preflight.sh` (49 contrôles sur
de vrais dépôts jetables, origines nues locales, sans réseau).

- Une ligne par dépôt : `sur {branche}`, `basculé : {quittée} ({task} en {état}-) → {cible} @{sha}`, ou
  `REFUS : sur {branche} — {raison}`. Sorties : 0, 1 (au moins un refus), 64 (usage).
- **Écart par rapport à la lettre de la règle 3, à relire** : l'état de la task est lu dans le plan local **et** sur
  `origin/develop` (`git ls-tree`, après un `fetch` du plan). Un état vivant d'un côté l'emporte. Le pré-flight
  (step 0) tourne avant `pull.sh` (step 0b) : sur une VM, le plan local peut encore dire `done-` alors qu'une
  recette ko poussée depuis le poste a rendu la task à `wip-` (task-467, 2026-12-15). Sans cette lecture, la VM
  quitterait la branche d'une reprise en attente. Hors ligne, seul l'état local compte.
- Cible de `client-angular` en dur (`feature/nova-mss-weda-integration`), avec un refus défensif si la cible était
  `next` ou `master`. Aucune commande git de l'outil ne nomme `next` ni `master`.
- `pr.sh preflight` reste appelé après l'outil, comme verrou de `Client/Angular` : `pr.py` n'est pas touché.

**Preuves rouges** :
- Avant le code : les tests joués sans l'outil, tous rouges (code 127 sur chaque cas).
- Par mutation, une garde retirée à la fois, l'outil restauré ensuite (49/49 verts à nouveau) :

  | Garde retirée | Contrôles rouges |
  |---|---|
  | arbre propre | 8 (modification suivie, indexé, non suivi) |
  | task vivante (`wip-`, `review-`) | 6 |
  | état lu sur `origin/develop` | 2 (local `done-`, origin `wip-`) |
  | commit non poussé | 3 |
  | exception de la task archivée | 2 |
  | reconnaissance `task-NNN-` (mutée en `task-NN`) | 22, dont l'ancien nom `feat/task-529-…` |
  | portée de `--repos` | 1 |
  | `client-angular` toujours contrôlé sous `--repos` | 1 |
  | avance rapide après la bascule | 2 (api-mail, client-angular) |

**Suites voisines** : `bash Tools/repos/test_pull.sh` vert (36 ok), `bash Tools/tasks/test_task_file.sh` vert.
`shellcheck` absent du poste.

**Essai réel, poste, 2026-12-15** : `bash Tools/repos/preflight.sh` en 1,2 s, code 0, tous les dépôts déjà sur
leur branche d'intégration, `host` ignoré (pas de `.git`). Aucune bascule.

**Playbooks** : `.claude/commands/start.md` (step 0 : appel de l'outil, refus, step 7 : note `Pré-flight` de
`## Branches`), `agents/orchestrator.md` (§1), `Tools/pilot/brief-start.md` (une bascule n'est pas un arrêt),
`CLAUDE.md` (« Pre-flight for `/start` » : encadré daté et nouveau comportement ; règle 2 de `Client/Angular` :
l'exception y est nommée, le verrou `pr.sh preflight` inchangé), commentaire de `Tools/repos/pull.sh`.

**Mesure (règle d'or 5)** : avant, 3 `/start` sur 3 refusés au pré-flight sur une branche de task finie
(`/pilote 530 532 470`, 2026-12-15). Après : à relever sur les prochains `/pilote`.

**Relecture humaine du 2026-12-15 : ok** (« oui fais le »). Poussé le même jour, aucun autre couloir n'ayant de task
en `wip-` ni `review-`.

## Timings

*(généré par `tools/timing/report.sh --task task-533 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /develop | ok | 18 min 09 s | — | — | — | plan de contrôle, commit local non poussé (relecture humaine) |
| **Total cycle** | | **18 min 09 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Merged

2026-12-15 : plan de contrôle, sans PR. Poussé sur `develop` après relecture humaine (`6e21d3df`, `d53f2274`), puis
archivé à la demande de l'humain.
