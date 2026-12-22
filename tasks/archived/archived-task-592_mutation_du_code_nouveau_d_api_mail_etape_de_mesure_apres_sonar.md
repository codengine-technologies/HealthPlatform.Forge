# todo-task-592 — Mutation du code nouveau d'api-mail : étape de mesure après Sonar

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : un outil `Tools/mutation/` et ses tests, une commande
`.claude/commands/mutation.md` et son playbook `agents/mutation.md`, les playbooks `agents/sonar.md`,
`agents/review.md` et `.claude/commands/sonar.md` / `review.md` pour le chaînage, `Tools/timing/README.md`,
`Tools/devvm/provision.sh`, `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
**Reprises**: 1
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-22. BugHunter a confirmé 13 défauts sur 16 unités explorées, alors que la couverture de
> lignes d'api-mail est de 97,5 %. L'humain a demandé une analyse, puis un essai de *mutation testing* sur le poste, puis
> la rédaction de cette task. Il a retenu les points suivants : pas de couverture exhaustive, mutation du **code nouveau
> de chaque task**, d'abord comme **indicateur non bloquant** (comme Sonar), et **aucune modification d'api-mail**.
>
> **Exécution** : task du plan de contrôle, **faite à la main sur le poste**, jamais par `/pilote`. L'humain relit le
> diff avant le push sur `develop` (règle d'or 7).

## Ce qui est établi (essai du 2026-12-22, sur le poste)

- **Outil** : Stryker.NET 5.2.0 (`dotnet tool install dotnet-stryker`). Il introduit de petites erreurs dans le code
  (une condition inversée, une instruction supprimée, une constante changée) et rejoue les tests. Un mutant **tué** a
  fait échouer au moins un test. Un mutant **survivant** montre un comportement qu'aucun test ne vérifie.
- **Piège d'outillage, constaté** : les projets de tests d'api-mail (et d'api-mcp) utilisent `xunit.v3.mtp-off` avec le
  moteur VSTest. Dans cette configuration, Stryker annonce « test coverage capture failed », puis rend **0 mutant tué
  sur 203** en 25 min 46 s. C'est un **faux résultat** : les tests xUnit v3 tournent dans un processus séparé, où les
  mutants ne sont jamais activés.
- **Ce qui marche** :
  - une copie `git worktree` jetable, détachée au `HEAD` d'api-mail ;
  - dans cette copie seulement, le projet de tests passe à `xunit.v3` (même version, ajoutée à
    `Directory.Packages.props`) ;
  - puis `dotnet-stryker --project mss.mail.application.csproj --test-runner mtp -m "**/{Fichier}.cs"`, depuis le
    dossier du projet de tests.

  Le runner `mtp` est annoncé « preview » par Stryker.
- **Résultat** : projet `mss.mail.application.tests` seul (4 974 tests), 3 fichiers, **3 min 53 s**, 202 mutants,
  score global **68,47 %**.

  | Fichier | Tués | Survivants | Sans couverture | Score |
  |---|---|---|---|---|
  | `EmailFlagService.cs` | 38 | 15 | 0 | 71,7 % |
  | `ImapMoveHelper.cs` | 13 | 8 | 0 | 61,9 % |
  | `PendingActionService.cs` | 88 | 40 | 1 | 68,2 % |

- **Les survivants utiles tombent là où BugHunter a trouvé des défauts** :
  - mise à jour en base des marquages groupés (`EmailFlagService`, zone de task-587) ;
  - marquage « supprimé » de la solution de secours du déplacement (`ImapMoveHelper`, zone des doublons en Corbeille) ;
  - annulation d'une action opposée en cours (`PendingActionService:92`, zone de task-584).
- **Le bruit** : 36 des 40 survivants de `PendingActionService` sont des appels de journalisation. Sans eux, son score
  passe à environ 94 %.
- **Pourquoi ne pas basculer api-mail sur le nouveau moteur de test.** Le choix de `mtp-off` date de la migration
  xUnit v3 du 2026-09-11 (commit `cf685ac0`), sans raison écrite. Plusieurs outils dépendent de VSTest :
  - la couverture OpenCover envoyée à Sonar (`--collect:"XPlat Code Coverage;Format=opencover"`) ;
  - la syntaxe `--filter FullyQualifiedName=…` des preuves rouges, de BugHunter et de `e2e-prereqs.sh` ;
  - la lecture des sorties par `Tools/audit/audit.py` ;
  - le `dotnet test` de la CI GitHub.

  La bascule n'est donc faite que dans la copie jetable.

## Objectif

Après `/sonar`, une étape **`/mutation`** mesure, pour chaque task qui touche le code de production d'`api-mail`, ce que
les tests **vérifient** réellement dans les fichiers modifiés. Elle n'est pas bloquante. Elle écrit un
`## Mutation log` (score par fichier, survivants sur les lignes modifiées) que `/review` recopie dans la PR api-mail
et dans le rapport de fin de cycle. L'humain voit ainsi, au merge, quels comportements nouveaux aucun test ne
vérifie.

## Règles

1. **Aucune modification d'api-mail.** Ni paquet, ni projet, ni configuration de test. La mutation tourne dans une
   **copie `git worktree` jetable**, créée hors des clones de travail (dossier temporaire du couloir), détachée au
   `HEAD` de la branche de la task. La copie est **toujours supprimée**, succès ou échec, puis `git worktree prune`.
   Le marqueur vert et le cache des voies e2e ne doivent pas changer : le `## Develop log` le démontre (empreinte
   `green.py` et `lane_cache.py` identique avant et après).
2. **Périmètre : le code nouveau.**
   - Les fichiers `.cs` de `src/` d'api-mail modifiés ou ajoutés par rapport à `origin/develop` (fusion de base
     comprise), hors fichiers générés, migrations et `Program.cs`.
   - Stryker mute le fichier entier. Le rapport sépare les survivants **sur les lignes modifiées** (tirés des hunks du
     diff) de ceux du reste du fichier.
   - Après une synchronisation, quand la fusion est le seul code nouveau, l'étape saute, comme `/sonar`.
3. **Projets de tests.** Chaque projet de `src/` touché est muté contre son projet de tests unitaires :
   - `Application` contre `mss.mail.application.tests` ;
   - `Domain` contre `mss.mail.domain.tests` ;
   - `Infrastructure` contre `mss.mail.infrastructure.tests` ;
   - `Api` contre `mss.mail.api.tests`.

   La table vit dans l'outil, avec un test. `mss.mail.integration.tests` (Testcontainers) est **hors périmètre** de
   cette task : c'est une limite écrite dans le rapport, à remesurer ensuite. Seul le projet de tests muté passe à
   `xunit.v3` dans la copie.
4. **Bruit filtré, filtre écrit.** Les appels de journalisation (`Log*` d'`ILogger`, `LoggerMessage`) sont exclus par
   la configuration de Stryker (`ignore-methods`). Le filtre est versionné dans `Tools/mutation/` et cité dans le
   `## Mutation log`. Les autres mutants, chaînes comprises, restent comptés.
5. **Un faux zéro n'est pas un score (leçon de l'essai).** L'outil rend « outillage » et aucun score dans trois cas :
   - Stryker signale l'échec de la capture de couverture ;
   - aucun mutant n'est tué alors que des tests couvrent le fichier ;
   - le run sort en erreur.

   Le `## Mutation log` l'écrit en tête, et la chaîne continue.
6. **Durée bornée.** Une borne de durée par task (fixée par `/develop` sur la mesure de la première task, consignée
   dans l'outil). La borne atteinte arrête Stryker : le rapport dit « partiel » et liste les fichiers non mutés.
7. **Non bloquante, jamais.** Score bas, survivants, outillage absent, borne atteinte : la chaîne passe à
   `/lint-angular` (règle 13). L'étape ne corrige rien, n'ajoute aucun test, n'écrit pas `questions/`.
8. **Chaînage.**
   - Ordre : `/sonar` → `/mutation` → `/lint-angular`.
   - `/mutation` saute proprement, et se mesure, quand api-mail n'est pas touché, quand aucun fichier de `src/` ne
     change, ou après une synchronisation sans code nouveau.
   - Un bypass humain de Sonar (`--no-sonar`) ne saute pas la mutation.
   - Elle tourne une fois, sur le code approuvé par `/review --code`, jamais dans la boucle courte des reprises.
9. **Restitution.**
   - Le `## Mutation log` du task file contient : version de Stryker, SHA muté, fichiers, projets de tests, durée,
     score par fichier et global, puis au plus 30 survivants sur lignes modifiées (`fichier:ligne`, mutateur, avant →
     après), puis le nombre des autres survivants.
   - `/review` le recopie dans la PR api-mail, sous `## Mutation (tests qui vérifient)`, et dans le rapport de fin de
     cycle, comme les KPIs Sonar.
   - Le rapport HTML de Stryker reste dans le dossier temporaire et n'est pas commité.
10. **Outil installé sur chaque couloir.**
    - `dotnet-stryker` est épinglé (5.2.0) et installé par `Tools/devvm/provision.sh` sur les VM. Sur le poste, la
      commande d'installation est donnée dans le README de l'outil.
    - Un Stryker absent ou d'une autre version donne « outillage absent » : l'étape saute en le disant, jamais en
      silence.
11. **Mesure (règle d'or 5).**
    - Mesure par `step.sh --step mutation`, et `measure.sh --kind mutation` autour de Stryker (nouveau kind, ajouté au
      vocabulaire de `Tools/timing/README.md`).
    - `/forge` publie la durée par `report.sh --by-kind`, comme les autres.
12. **Retrait ou durcissement, chiffres à l'appui (règle d'or 6).** Après **10 tasks** api-mail mesurées, la forge
    propose à l'humain l'une de ces suites, avec les chiffres :
    - **garder** l'étape comme indicateur ;
    - la **durcir** : les survivants sur lignes modifiées deviennent des constats corrigeables de `/review` ;
    - la **retirer**.

    Les chiffres comparés : durée médiane de l'étape, nombre de survivants sur lignes modifiées, et part de ces
    survivants qui ont conduit à un test ajouté ou à un défaut vu en recette ou au HAG.

## Definition of Done

- [x] `Tools/mutation/` prépare la copie jetable, bascule le seul projet de tests muté sur `xunit.v3`, lance Stryker
      sur les fichiers du périmètre, lit le rapport JSON et écrit le `## Mutation log` *(règles 1 à 4, 9)*
- [x] Tests unitaires de l'outil, qui passent :
  - périmètre tiré du diff (fichiers exclus compris) ;
  - table projet → projet de tests ;
  - survivants séparés par les hunks ;
  - détection du faux zéro et de l'échec de capture ;
  - borne de durée ;
  - copie supprimée sur échec.

  *(règles 2, 3, 5, 6)*
- [x] Le test du faux zéro est **vu rouge** sur la sortie réelle du premier essai (VSTest, 0 tué sur 203), conservée
      comme jeu de test sans code applicatif *(règle 5)*
- [x] Rejeu de l'essai sur les 3 fichiers, au même SHA d'api-mail :
  - sans le filtre des journaux : 68,47 % (± l'écart dû à la version), consigné ;
  - avec le filtre : score de `PendingActionService` remonté, consigné.

  *(règle 4)*
- [x] Le `## Develop log` démontre que le clone d'api-mail, le marqueur vert et l'empreinte des voies e2e sont
      identiques avant et après un run *(règle 1)*
- [x] `.claude/commands/mutation.md` et `agents/mutation.md` décrivent l'étape. `/sonar` l'enchaîne, `/mutation`
      enchaîne `/lint-angular`, et `/review` recopie le `## Mutation log` dans la PR api-mail et le rapport *(règles 7
      à 9)*
- [x] `measure.sh --kind mutation` documenté dans `Tools/timing/README.md` *(règle 11)*
- [ ] `Tools/devvm/provision.sh` installe `dotnet-stryker` 5.2.0, idempotent *(règle 10)* — **différé** : code écrit,
      `bash -n` vert ; à rejouer sur une VM après le push
- [x] `CLAUDE.md` est à jour :
  - schéma du cycle, règle 13 et table « Étapes du cycle — ownership » ;
  - une section courte (copie jetable, non bloquante, faux zéro, mesure, retrait après 10 tasks) ;
  - la table des commandes.

  *(règles 7, 8, 12)*
- [ ] **Différé (après le push)** — Une task api-mail réelle passe par l'étape, sur une VM. Son `## Mutation log` et sa PR portent le score, et le
      journal porte la durée *(objectif)*
- [x] Mémoire de session : le piège `xunit.v3.mtp-off` / faux 0 % est dans le README de l'outil *(règle d'or 1)*
- [x] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop` — relu, push demandé par l'humain le 2026-12-22

## Manual Test Plan

- Depuis la racine du plan de contrôle : lancer les tests de `Tools/mutation/`. Tous passent.
- Sur le poste, lancer l'outil sur une branche jetable d'api-mail qui modifie `EmailFlagService.cs`,
  `ImapMoveHelper.cs` et `PendingActionService.cs` (ou sur le SHA de l'essai). Vérifier :
  - le score par fichier et les survivants sur lignes modifiées apparaissent ;
  - `git -C Api/Mail worktree list` ne montre plus la copie, et `git -C Api/Mail status` est inchangé ;
  - le journal porte une ligne `--step mutation`.
- Forcer le faux zéro (lancer avec `--test-runner vstest` sur la copie non basculée) : l'outil rend « outillage »,
  sans score.
- Désinstaller Stryker (ou changer la version attendue) : l'étape saute en écrivant « outillage absent », et la chaîne
  continue.
- Sur une VM, jouer le cycle d'une task api-mail. Vérifier :
  - l'ordre `/sonar` → `/mutation` → `/lint-angular` ;
  - le `## Mutation log` du task file ;
  - la section « Mutation » de la PR api-mail ;
  - aucun blocage, quel que soit le score.
- Jouer le cycle d'une task sans api-mail : `/mutation` saute proprement, mesuré.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit ; l'étape mesure des tests, elle ne change
  aucun code applicatif.
- **INS** : non applicable. Aucune donnée patient lue ni produite.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Le journal de mesure ne porte que l'identifiant de la task, l'étape et des
  durées ; le `## Mutation log` ne porte que des chemins de code, des numéros de ligne et des mutateurs.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. La copie jetable ne contient que du code versionné et les tests unitaires, sans base ni
  jeux de données. Rien ne sort du couloir : Stryker tourne en local.
- **AIPD / impact RGPD** : inchangé. Aucune donnée personnelle traitée.

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. Les preuves sont
  les tests de l'outil, le rejeu de l'essai et une task réelle passée par l'étape.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent pour cette task.
- **Changement de la chaîne** (règle d'or 7, et « mise à jour de la forge elle-même ») : il ajoute une étape, donc il se
  pousse quand aucun couloir n'a de task en `wip-` ni `review-` (`/status`). Une session de chat neuve par VM ensuite.
- **Pilotage** : `**Repos**: forge`. Task faite à la main sur le poste ; diff relu par l'humain avant le push.

## Branches

> **Pré-flight** : tous les dépôts automatisés sur leur branche d'intégration, aucune bascule ; `pull.sh` : tout à jour.

- `forge` (plan de contrôle) : sur `develop` (règle 5), sans branche de task. Le diff reste **local, non poussé**, pour la
  relecture humaine (règle d'or 7) ; poussé quand aucun couloir n'a de task en `wip-` ni `review-`. Aucun dépôt applicatif :
  api-mail n'est ni modifié ni branché.

## Develop log

- Repos touched : forge (plan de contrôle) seulement. **api-mail n'est ni modifié ni branché.** Le diff reste local, non
  poussé (règle d'or 7 ; un changement de chaîne se pousse quand aucun couloir n'a de task en `wip-` ni `review-`).
- Fichiers :
  - nouveaux : `Tools/mutation/mutation.py` (`scope`, `run`), `Tools/mutation/test_mutation.py` (20 tests),
    `Tools/mutation/README.md`, `Tools/mutation/fixtures/` (sorties réelles de l'essai : rapports JSON sans `source` ni
    `replacement`, chemins rendus relatifs, extrait du journal VSTest sans chemin du poste), `agents/mutation.md`,
    `.claude/commands/mutation.md` ;
  - chaînage : `.claude/commands/sonar.md` et `agents/sonar.md` (tous les chemins de sortie de `/sonar` mènent à
    `/mutation` ; le routage obsolète de l'étape 5, qui envoyait à `/review` sans `/e2e`, est remplacé),
    `.claude/commands/lint-angular.md` (appelé par `/mutation`), schémas de chaîne de `forge.md`, `start.md`,
    `develop.md`, `agents/develop.md`, `agents/e2e.md`, `agents/merge.md`, `agents/verify-visual.md` ;
  - `.claude/commands/review.md` : recopie du `## Mutation log` dans la PR api-mail et ligne du rapport final ;
  - `Tools/pilot/point.py` : `sonar → mutation → lint-angular` (et `sonar → lint-angular` gardé pour les couloirs
    encore sur l'ancienne chaîne) ;
  - `Tools/timing/README.md` : kind `mutation` ; `Tools/devvm/provision.sh` : Stryker.NET 5.2.0 épinglé, idempotent ;
  - `CLAUDE.md` : schéma du cycle, section « Mutation du code nouveau », lignes des tables « ownership » et
    « Commands », règle 13 et note de chaînage.
- Local build / test : `python -m unittest Tools/mutation/test_mutation.py Tools/pilot/test_point.py` : 34 tests, OK.
  `bash -n Tools/devvm/provision.sh` : OK.
- **Preuves rouges** (mutation de l'outil : garde neutralisée, suite rejouée, puis restaurée ; suite verte après) :

  | Garde neutralisée | Test vu rouge |
  |---|---|
  | détection « test coverage capture failed » | `test_vstest_false_zero_is_not_a_score` (sortie réelle de l'essai VSTest) |
  | faux zéro « aucun tué, survivants couverts » | `test_vstest_false_zero_is_not_a_score` |
  | suppression de la copie jetable | `test_worktree_removed_when_stryker_fails`, `test_budget_reached_…`, `test_measured_run_…` |
  | exclusions du périmètre (`Program.cs`, `*.Designer.cs`, `*.g.cs`) | `test_scope_keeps_modified_production_files_only` |
  | séparation des survivants par les hunks | `test_survivors_are_split_by_the_hunks` |
  | bascule du projet de tests sur `xunit.v3` | `test_measured_run_reads_the_report_and_switches_the_copy_only` |
  | borne de durée | `test_budget_reached_is_partial_and_never_a_score_without_results` |

- **Rejeu réel de l'essai** (poste, api-mail `a6e3e82c`, les 3 fichiers, Stryker 5.2.0), mesuré `--kind mutation` :

  | Fichier | Sans filtre (`--no-ignore`) | Avec le filtre `Log*`, `BeginScope` |
  |---|---|---|
  | `ImapMoveHelper.cs` | 61,9 % (13 tués / 8 survivants) | 76,5 % (13 / 4) |
  | `EmailFlagService.cs` | 71,7 % (38 / 15) | 71,7 % (38 / 15) |
  | `PendingActionService.cs` | 68,2 % (88 / 40 / 1 sans couverture) | 90,6 % (87 / 8 / 1) |
  | **Global, durée** | **68,5 %**, 256 s : identique à l'essai | **83,1 %**, 238 s |

  Les survivants utiles restent avec le filtre : `ImapMoveHelper` 90 et 129, `EmailFlagService` 203, 219, 235, 251,
  `PendingActionService` 92.
- **api-mail intact** (règle 1) : empreinte du marqueur vert (`green.state_of('api-mail')`, la même fonction que celle
  des voies e2e) `6e1e984bbb3ee9fd` avant et après les deux runs ; `git worktree list` ne montre que le clone ;
  `git status` propre, sur `develop` (`eb43f660`).
- Passe qualité §Q : non jouée, le plan de contrôle n'est pas un dépôt de code éligible.
- **Non fait, à faire après le push** :
  - `provision.sh` n'a pas été rejoué sur une VM (vérifié par `bash -n` seulement) ;
  - aucune task api-mail réelle n'est encore passée par l'étape sur une VM : impossible avant le push.
- Limite constatée : le filtre `Log*` n'attrape pas une méthode `LoggerMessage` dont le nom ne commence pas par `Log`.
- Serena : non utilisé (aucun code d'api-mail modifié).

### Reprise 1 (passage 1 : B1, B2, B3, S1 à S8)

- **B1** — `.gitignore` : `!Tools/mutation/`, `!Tools/mutation/**`, `Tools/mutation/__pycache__/` (et
  `Tools/pilot/__pycache__/`). Rouge → vert : `git status --porcelain Tools/mutation` rendait `!!` (ignoré), rend `??` ;
  `git check-ignore -q Tools/mutation/mutation.py` sort en 1. Prévention : règle « Nouvel outil du plan de contrôle »
  dans les Rules de `agents/develop.md` (preuve `check-ignore` au `## Develop log`).
- **B2** — arrêt propre :
  - `launch()` : Stryker dans son propre groupe de processus (`start_new_session` / `CREATE_NEW_PROCESS_GROUP`),
    `kill_tree` dans un `finally` (borne, signal, erreur) ;
  - `stop_on_signal()` : `SIGTERM`, `SIGHUP`, `SIGBREAK` → `SystemExit(128+n)`, donc les `finally` tournent ;
  - `remove_stale()` au début de chaque run : retire les copies `forge-mutation-wt-*` d'un run tué, comptées au log ;
  - `agents/mutation.md` étape 2 : lancement en arrière-plan (`run_in_background`), jamais au premier plan.
- **B3** — `CLAUDE.md` : ligne `--no-sonar` de la table des commandes et paragraphe du bypass : la main passe à
  `/mutation`, qui mesure quand même.
- **S1** — `main` : toute erreur imprévue → code 5, raison au `## Mutation log` (sans chemin temporaire ni personnel,
  `describe()`) ; `worktree prune` du `finally` protégé ; playbook : « tout autre code = outillage en échec ».
- **S2** — `switch_to_mtp` rend `switched` / `already` / `None` ; `None` → code 5 « projet de tests non basculé »,
  Stryker non lancé.
- **S3** — faux zéro jugé **par projet de tests**, sur son log et ses résultats.
- **S4** — colonne « Avant → après » (texte d'origine tiré du `source` du rapport, `snippet()`) ; ligne « Sans mutant »
  pour les fichiers du périmètre qui n'en ont produit aucun.
- **S5** — couvert par les tests de `launch` avec de vrais processus (ci-dessous).
- **S6** — chaînes mises à jour : `agents/lint-angular.md` (schéma, Mode A), `agents/lint-mobile.md` (schéma, Mode A),
  `.claude/commands/lint-mobile.md`, `agents/develop.md` (schéma), `agents/sonar.md` (renvoi à `/lint-angular`,
  hand-off), `.claude/commands/start.md`, `Tools/timing/measure.sh` (kind `mutation`), `Tools/pilot/brief-start.md`.
  Contrôle : plus aucune chaîne `/sonar → /lint-angular` sans `/mutation` dans `CLAUDE.md`, `agents/`,
  `.claude/commands/`, `Tools/pilot/`, `Tools/timing/`.
- **S7** — README : limite du filtre `Log*` (méthode `[LoggerMessage]` d'un autre nom), et section « Arrêt propre ».
- **S8** — `stryker_env()` : `MSBUILDDISABLENODEREUSE=1`, `UseSharedCompilation=false`,
  `DOTNET_CLI_TELEMETRY_OPTOUT=1`.
- **Défaut trouvé en route** : les tests laissaient leurs dépôts git temporaires dans `%TEMP%` (228 dossiers
  `test-mutation-*`) : `rmtree(ignore_errors=True)` saute en silence les objets git en lecture seule sous Windows.
  Corrigé par `remove()` (chmod + nouvel essai, échec explicite) ; 228 avant et après une suite complète ; dossiers
  supprimés.
- **Tests** : `python -m unittest Tools/mutation/test_mutation.py Tools/pilot/test_point.py` : 34 tests d'outil (1 sauté
  sous Windows : `SIGTERM` → `SystemExit`, test Linux ; ce WSL n'a ni `python3` ni `git`). Nouveaux : `launch` arrêté par la
  borne puis par une attente interrompue, descendant réel disparu ; signal pendant Stryker → copie supprimée ; copie
  d'un run tué retirée au run suivant ; erreur imprévue → 5 et log ; projet non basculé ; faux zéro par projet ;
  « Avant → après » ; fichiers sans mutant ; `snippet`.
- **Preuves rouges par mutation** (garde neutralisée, test rouge, restauré) : `launch` sans `kill_tree` (2 rouges),
  `mutate` sans `remove_stale`, bascule non vérifiée, faux zéro non jugé par projet, `main` sans filet, avant non rendu
  (d'abord **vert** : le test ne lisait que l'en-tête, durci pour lire `` `isRead` → `false` ``), `finally` sans
  nettoyage (test du signal). Toutes rouges ; suite verte après restauration.
- **Défauts trouvés au rejeu réel** :
  - `relative()` levait `ValueError` pour un fichier sur un autre lecteur que la racine (Windows) : chemin gardé tel
    quel. Test Windows, vu rouge sans la garde ;
  - sur une longue expression, la coupe à 40 caractères rendait « avant » et « après » identiques
    (`PendingActionService:92`) : `change()` retire le préfixe commun. Test vu rouge sans ce retrait.
- **Rejeu réel après la reprise** (poste, api-mail `a6e3e82c`, les 3 fichiers, Stryker 5.2.0, filtre actif, lancé en
  arrière-plan comme le prescrit le playbook), mesuré `--kind mutation --label rejeu-reprise` : **83,1 %** en 253 s,
  scores par fichier identiques au rejeu d'avant la reprise (76,5 / 71,7 / 90,6 %). Le « avant » est lu sur le vrai
  rapport (`true` → `false`, `"Imap__PreferCopyOverMove"` → `""`). Après le run : empreinte d'api-mail
  `6e1e984bbb3ee9fd` inchangée, `git worktree list` réduit au clone, aucune copie `forge-mutation-wt-*`, aucun
  processus Stryker, testhost ni VBCSCompiler restant.
- **Tests finaux** : `python -m unittest Tools/mutation/test_mutation.py Tools/pilot/test_point.py` : 48, OK
  (2 sautés selon la plateforme : `SIGTERM` sous Linux, lecteurs distincts sous Windows ; ici 1 sauté).
- Serena : non utilisé (aucun code d'api-mail modifié).

## E2E log

**E2E : skipped** — aucune voie touchée (Repos : forge ; ni api-mail, ni dtos-mss, ni client-mobile, ni
client-angular). Aucun parcours médecin créé ni modifié.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : agent `reviewer` (indépendant). Serena : non utilisé (aucun code d'api-mail ni d'Angular ; Grep et git).
- Règle 1b : sans objet (aucun endpoint ni parcours médecin ; seul le plan de contrôle change).
- Contrats (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- api-mail intact : `git status` propre sur `develop` `eb43f660`, `git worktree list` ne montre que le clone.
- Tests : `python -m unittest Tools/mutation/test_mutation.py Tools/pilot/test_point.py` : 34, OK.

#### À corriger par la reprise

- **B1** (bloquant) — `.gitignore:86` (`Tools/*`) : `Tools/mutation/` est ignoré, faute de ligne `!Tools/mutation/`. Il ne
  serait jamais commité, et `/mutation` sortirait en 2 sur chaque VM (outil introuvable). Ajouter
  `!Tools/mutation/`, `!Tools/mutation/**` et `Tools/mutation/__pycache__/` ; vérifier par `git check-ignore`.
  Prévention : consigne dans `agents/develop.md` pour une task `forge`, un nouvel outil sous `Tools/` exige sa ligne
  `.gitignore`, contrôlée par `git check-ignore`.
- **B2** (bloquant) — `mutation.py` (`run_stryker`, `mutate`), `agents/mutation.md` étape 2 : si la commande est tuée
  (appel Bash coupé à 2 min par défaut, 10 min au plus ; borne de l'outil 20 min), le `finally` ne tourne pas et
  Stryker survit (session propre sous Linux, enfants non tués sous Windows) : copie jetable laissée, Stryker sans
  borne pendant la suite de la chaîne. Corriger : gestionnaire SIGTERM (et SIGBREAK sous Windows) qui lève
  `SystemExit`, `Popen` courant tué par `kill_tree` dans le `finally` avant `worktree remove` ; playbook : lancer en
  arrière-plan (`run_in_background`), jamais au premier plan avec la borne par défaut ; test avec un vrai processus
  qui dort, arrêté par la borne et par SIGTERM, qui prouve le processus disparu et la copie supprimée.
- **B3** (bloquant) — `CLAUDE.md`, ligne `/start {task-id} --no-sonar` de la table des commandes : dit encore « hands
  over to `/lint-angular` », contraire à la règle 8 (le bypass de Sonar ne saute pas la mutation). Remplacer par
  `/mutation`.
- Défauts réels à corriger dans la même passe :
  - **S1** — les échecs hors du `try` (`rev-parse`, `scope`, `changed_lines`, `KeyError` de `parse_report`, `worktree
    prune`) sortent en code 1, sans `## Mutation log`. Tout échec imprévu → code 5 « outillage en échec », log écrit ;
    le playbook dit « tout autre code = outillage en échec, non bloquant ».
  - **S2** — le retour de `switch_to_mtp()` est ignoré : un projet de tests non basculé doit donner un échec
    « projet de tests non basculé », pas un run sous `mtp` à la raison trompeuse.
  - **S3** — le faux zéro est jugé sur le total : un projet de tests à 0 tué est masqué par les tués d'un autre. Le
    juger par projet de tests.
  - **S4** — règle 9 « avant → après » : le log ne montre que le remplacement ; tirer « avant » du `source` du rapport.
    Lister les fichiers du périmètre qui n'ont produit aucun mutant.
  - **S5** — `test_budget_reached_…` stube `run_stryker` : `kill_tree` et le timeout de `Popen.wait` ne sont jamais
    exécutés (couvert par le test de B2).
  - **S6** — descriptions de chaîne qui oublient `/mutation` : `agents/lint-angular.md:71`, `:92-95` ;
    `agents/lint-mobile.md:26`, `:39` ; `.claude/commands/lint-mobile.md:9` ; `agents/develop.md:1040` ;
    `agents/sonar.md:78-81`, `:110` ; `.claude/commands/start.md:315` ; `Tools/timing/measure.sh:27` ;
    `Tools/pilot/brief-start.md:10`.
  - **S7** — README : écrire la limite du filtre (méthode `LoggerMessage` dont le nom ne commence pas par `Log`).
  - **S8** — Windows : `MSBUILDDISABLENODEREUSE=1` et `UseSharedCompilation=false` dans l'environnement de Stryker,
    pour qu'aucun nœud MSBuild ni VBCSCompiler ne verrouille la copie.

#### Arbitrage humain

Aucun.

- Non retenu dans cette passe : **S9** (purge des dossiers de rapports `forge-mutation-*`) — la règle 9 garde les
  rapports ; à revoir avec la mesure des 10 premières tasks.

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

- Relecteur : agent `reviewer` (indépendant), diff de la reprise lu en premier. Serena : non utilisé (aucun code
  d'api-mail ni d'Angular ; Grep et git).
- Approved at : `forge` = arbre de travail du plan de contrôle sur `8791bbca` (code de la task non commité, relecture
  humaine avant push, règle d'or 7).
- Règle 1b : sans objet (aucun endpoint ni parcours médecin).
- Contrats (`contract_impact.py check`, code 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular
  aucun impact.
- Tests : 48, OK (1 sauté sous Windows). Le relecteur a rejoué quatre preuves rouges sur une copie de l'outil :
  toutes tiennent.
- Passage 1 : B1, B2, B3 et S1 à S8 corrigés ; aucun bloquant revenu. S9 toujours non retenu.

#### Suggestions (non bloquantes, corrigeables)

- **S1** — `mutation.py`, `mutate` : une portée sans aucun mutant (interface, record, énumération) donne « outillage
  en échec » (`aucun mutant produit`, ou `Stryker en erreur (code 0)` sans rapport) au lieu d'un saut. Corriger :
  code 0 suivi d'un rapport vide ou absent → code 3 « aucun mutant », avec un test. À traiter avant la mesure des
  10 tasks (règle 12).
- **S2** — `mutation.py`, `mutate` : le faux zéro par projet fait `break` : les résultats valides des autres projets
  sont jetés, et les projets suivants ne sont pas mutés (un petit projet dont tous les mutants survivent fait perdre
  tout le score). Corriger : verdict partiel qui garde les autres projets, ou faux zéro par projet réservé au signal
  « capture failed » ou à un nombre minimal de survivants. À trancher avec la mesure.
- **S3** — `test_mutation.py`, `alive()` : sous Linux, un zombie compte comme vivant ; les tests de `launch` peuvent
  rougir par course sur les VM. Corriger : interroger en boucle (~5 s), état `Z` de `/proc/{pid}/stat` = mort.
- **S4** — descriptions de chaîne encore partielles : `CLAUDE.md`, ligne `/review {task-id} --code` (« puis lint »
  sans `/mutation`) ; titre « Mode A — chained from `/sonar` » de `agents/lint-angular.md` ; hors diff,
  `agents/lint-mobile.md:26` (« hands off to `/review` » au lieu de `/e2e`).
- **S5** — `mutation.py`, `kill_tree` (Windows) : `process.wait()` sans délai après `taskkill` peut bloquer si
  `taskkill` échoue. Corriger : `wait(timeout=30)`, délai noté au log.
- **S6** — `test_mutation.py`, test de l'erreur imprévue : `m.main()` laisse ses gestionnaires de signaux et la
  reconfiguration de `sys.stdout` à tout le processus de test. Corriger : patcher ou restaurer dans un `tearDown`.

#### Arbitrage humain

Aucun.

### Passage 3 (validation finale) — APPROVED

- Tests de l'outil : `python -m unittest Tools/mutation/test_mutation.py Tools/pilot/test_point.py` : 48, OK
  (1 sauté sous Windows) ; `bash -n Tools/devvm/provision.sh` vert ; `git check-ignore -q Tools/mutation/mutation.py`
  sort en 1 (l'outil partira au push).
- Diff depuis l'approbation du passage 2 : aucun (ni Sonar, ni lint, ni e2e n'ont touché le code : tous sautés).
- DoD : tout coché sauf trois points postérieurs au push, différés : `provision.sh` rejoué sur une VM, une task
  api-mail réelle passée par l'étape sur une VM, relecture humaine (règle d'or 7).
- Règle 1b : sans objet. E2E : skipped (aucune voie). Contrats : aucun impact.
- Suggestions S1 à S6 du passage 2 : non bloquantes, laissées à la relecture humaine (S1 et S2 avant la mesure des
  10 tasks, règle 12).

## PRs

Aucune PR : plan de contrôle (règle 5, `develop` sans PR). **Le code de la task n'est pas poussé** : il reste dans
l'arbre de travail du poste pour la relecture humaine (règle d'or 7). Après relecture, push par `Tools/lanes/lane.sh
sync`, en nommant les fichiers de la task (liste au `## Develop log`), **quand aucun couloir n'a de task en `wip-`
ni `review-`** : la chaîne change d'ordre (`/sonar` → `/mutation`), et `Tools/pilot/point.py` accepte déjà les deux.

## Merged

- 2026-12-22, `/merge task-592 --i-tested` (humain). Pas de PR : plan de contrôle poussé directement sur `develop`
  (règle 5), commit `1a0c36fd` (`feat(forge): /mutation …`, 29 fichiers), par `lane.sh sync`.
- Push demandé par l'humain alors que task-588 et task-589 étaient en `wip-` : changement compatible. Un couloir en
  cours prend les nouveaux playbooks à son prochain `sync`. Son `/sonar` enchaîne alors `/mutation`, qui saute en
  code 4 (« outillage absent ») tant que `provision.sh` n'a pas installé Stryker sur la VM, puis passe la main à
  `/lint-angular`. `Tools/pilot/point.py` accepte les deux chaînes.
- Gate nuit e2e : nuit du 2026-12-22 verte (`nightly.py merge-check`, code 0). Aucune branche ni staging à supprimer.
- Reste après le merge : relancer `provision.sh` sur les VM, et faire passer une task api-mail réelle par l'étape.

## Timings

*(généré par `tools/timing/report.sh --task task-592 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 32 s | — | — | — | — |
| /develop | ok | 12 min 07 s | — | 3 (20 s) | — | forge 0B/3T, mutation ×3 (12 min 27 s), reprise 1 |
| /review-code | ok | 6 min 21 s | — | — | — | passage 2 APPROVED |
| /e2e | skipped | 0.9 s | — | — | — | aucune voie touchée (forge seulement) |
| /review | ok | 44 s | — | 1 (9.3 s) | — | forge 0B/1T, forge : pas de PR, code local pour relecture humaine |
| **Total cycle** | | **19 min 47 s** | **0 (0.0 s)** | **4 (29 s)** | **0 (0.0 s)** | |
