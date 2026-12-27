# Tools/mutation — ce que les tests vérifient vraiment (task-592, task-602)

L'étape `/mutation` mesure, après `/sonar`, la part des **mutants** tués par les tests unitaires dans les méthodes
de production d'api-mail que la task a modifiées. Stryker.NET introduit une petite erreur (condition inversée,
instruction retirée, constante changée) puis rejoue les tests. Un mutant **survivant** montre un comportement
que les tests joués ne vérifient pas. C'est un **indicateur, jamais un blocage**. Playbook : `agents/mutation.md`.

```bash
python Tools/mutation/mutation.py scope --task task-NNN          # fichiers et projets de tests visés
python Tools/mutation/mutation.py run --task task-NNN --task-file tasks/wip-task-NNN_….md
python -m unittest Tools/mutation/test_mutation.py               # tests de l'outil
```

| Code | Sens |
|---|---|
| 0 | mesuré : complet, partiel (borne de durée atteinte) ou incomplet (un projet sans score, nommé avec sa raison) |
| 3 | rien à muter : aucun fichier de production modifié, aucun mutant jouable, ou aucune classe de tests liée |
| 4 | outillage absent : `dotnet-stryker` introuvable, ou d'une autre version que celle épinglée |
| 5 | outillage en échec, **aucun score** : faux zéro, capture ratée ou Stryker en erreur sur chaque projet, ou borne atteinte avant tout résultat |

## Comment ça tourne

- **Aucune modification d'api-mail.** Une copie `git worktree` jetable, détachée sur la révision voulue, dans le
  dossier temporaire. Elle est toujours supprimée, puis `git worktree prune`. Le marqueur vert (`Tools/green/`) et
  l'empreinte des voies e2e ne bougent pas : ils ne lisent que le clone de travail.
- **Le piège du faux 0 %.** Les projets de tests d'api-mail utilisent `xunit.v3.mtp-off`, avec le moteur VSTest. Les
  tests y tournent dans un processus séparé, où Stryker n'active jamais ses mutants. Résultat constaté le
  2026-12-22 : « test coverage capture failed », 0 mutant tué sur 203, en 25 min. Dans la copie seulement, le projet
  de tests muté passe à `xunit.v3` (même version), et Stryker tourne avec `--test-runner mtp`. L'outil refuse de
  rendre un score quand il voit ce piège (code 5).
- **Pourquoi ne pas basculer api-mail.** La couverture OpenCover de Sonar, la syntaxe `--filter FullyQualifiedName=…`
  des preuves rouges et de BugHunter, la lecture des sorties de `Tools/audit/` et la CI GitHub reposent sur VSTest.
- **Périmètre** : les `.cs` de `src/Application`, `src/Domain`, `src/Infrastructure` et `src/Api` modifiés ou ajoutés
  depuis la base de fusion avec `origin/develop`, hors migrations, `Program.cs`, `*.Designer.cs`, `*.g.cs`. Chaque
  projet est muté contre son projet de tests unitaires (table `PROJECTS`). Les tests d'intégration (Testcontainers)
  sont **hors périmètre** : limite assumée, à remesurer.
- **Ordre** : `Domain`, `Application`, `Infrastructure`, `Api`. Le code métier d'abord, le moins cher en tête. Quand la
  borne tombe, il manque les contrôleurs, que la règle 1b fait prouver par les tests d'intégration.
- **Les méthodes touchées, pas les fichiers.** `ImapService.cs` fait 4 913 lignes : la muter en entier créait un millier
  de mutants pour trois méthodes corrigées. L'outil prend les méthodes que le diff touche (`git diff -W`) et les donne à
  Stryker en positions de caractères. Le découpage (`MEMBER`) est écrit dans l'outil : celui de git change d'une version à
  l'autre (2.43 sur les VM, 2.55 sur le poste). Limite : un membre sans modificateur d'accès est rattaché au précédent.
  Un fichier renommé se compare à son ancien chemin. Un fichier donné par `--files` hors du diff est muté en entier, et
  le log le dit.
- **Tests joués.** `Domain`, `Infrastructure` et `Api` : le projet de tests entier. `Application` : les seules classes
  de tests qui citent un type du fichier muté ou, à défaut, un type qui l'appelle directement (`RELATED_TESTS_ONLY`).
  Limite : un test d'une autre classe peut voir un survivant. Mesure ci-dessous : aucun écart dépassant le bruit.
  Un fichier sans classe liée n'est pas muté, et le log le nomme : ses survivants ne diraient rien.
- **Survivants séparés** : ceux des lignes modifiées (hunks du diff) sont listés, 30 au plus. Ceux du reste des méthodes
  touchées sont comptés. Le log dit « non vus par {projets joués} », jamais « aucun test ».
- **Mutants statiques hors score.** Une liste ou un champ statique est initialisé une fois : le mutant ne s'active plus
  ensuite, et son verdict change d'un run à l'autre. Stryker les marque (`"static": true`) ; ils sont comptés à part.
- **Mutants non compilables** : comptés par fichier. Quand une mutation ne compile pas, Stryker retire toutes celles de la
  méthode (« Safe Mode ») : une méthode peut donc n'avoir pas été mesurée du tout.
- **Projections laissées intactes.** Stryker réécrit tout le projet, pas seulement les méthodes visées. Un champ
  `static readonly Expression<…>` réécrit, puis relu et converti par le code, fait échouer l'initialiseur de sa classe :
  sur task-620, `MailRepository` était inutilisable et 44 tests sur 773 échouaient avant tout mutant, d'où un faux 0 %.
  L'outil marque ces champs `/* Stryker disable once all */`, dans la copie seulement (44 échecs → 0). Conséquence : une
  projection changée par le correctif n'est pas mutée. Limite : une expression convertie ailleurs que dans un champ
  statique n'est pas couverte.
- **Faux zéro** : aucun mutant non statique tué, pour 5 survivants ou plus. Un statique tué ne prouve rien : les 44 tests
  cassés de task-620 en « tuaient » un, ce qui avait désarmé la garde. En dessous de 5, le 0 % est donné, avec la
  mention « à lire avec prudence ».
- **Un projet sans score n'efface pas les autres.** Une action de contrôleur prouvée par les seuls tests d'intégration rend
  un vrai 0 % sur `Api` : l'outil le traite comme un faux zéro, le dit, et garde les scores du code métier.
- **Bruit filtré** : les appels `Log*` et `BeginScope` (`ignore-methods` de Stryker). Option `--no-ignore` pour
  comparer. Limite : le filtre porte sur le **nom** de la méthode appelée. Une méthode `[LoggerMessage]` dont le nom
  ne commence pas par `Log` (par exemple `MailMoved(...)`) n'est pas filtrée, et ses mutants restent comptés.
- **Borne de durée** : `--budget-min`, 20 min par défaut. Au-delà, Stryker est arrêté et le rapport dit « partiel ».
- **Arrêt propre** : Stryker tourne dans son propre groupe de processus, arrêté avec tous ses descendants (MSBuild,
  testhost) à la borne, sur `SIGTERM`/`SIGHUP` (`SIGBREAK` sous Windows) ou sur toute erreur. Une copie jetable
  laissée par un run tué malgré tout (`forge-mutation-wt-*`) est retirée au début du run suivant. Toute erreur
  imprévue rend le code 5, avec sa raison dans le `## Mutation log` : jamais de trace brute ni de mesure muette.

## Installation (épinglée)

```bash
dotnet tool install -g dotnet-stryker --version 5.2.0     # ou : dotnet tool update -g … --version 5.2.0
```

Les VM l'installent par `Tools/devvm/provision.sh`. Pour monter de version : changer `STRYKER_VERSION` dans
`mutation.py` et la version de `provision.sh`, rejouer l'essai ci-dessous, noter les chiffres ici.

## Pourquoi la suite entière d'`Application` n'est pas jouée (mesures sur VM, 2026-12-26)

**Leçon : une borne se calibre sur la machine où tourne l'étape.** Celle de 20 min avait été fixée sur le poste ; les runs
tournent sur les VM, où une suite d'api-mail est environ 3,4 fois plus lente. Résultat du 2026-12-22 au 2026-12-25 : 8 runs
sur 9 arrêtés à la borne, aucun score pour `Application`. Toute mesure de durée ci-dessous vient d'une VM (8 vCPU).

Le coût fixe est la **capture de couverture** : Stryker joue chaque test un par un avant le premier mutant. Essais sur
task-600 (`87b4302e`), les trois fichiers d'`Application` mutés en entier (1 303 mutants) :

| Mode | Tests | Capture | Total | Verdict |
|---|---|---|---|---|
| `perTest`, 4 processus (défaut), avant task-602 | 5 010 | pas finie en 16 min | — | aucun score |
| `perTest`, 8 processus | 5 010 | 7 min 03 | 18 min 57 | écarté : ne laisse rien aux autres projets |
| `all` (un seul passage) | 5 010 | 12 min 36 | arrêté | écarté : capture sur un seul processus, puis chaque mutant rejoue toute la suite |
| `perTest`, 4 processus, **classes liées** | 743 | 2 min 44 | 16 min 15 | **retenu**, avec les seules méthodes touchées |
| `perTest`, 8 processus, classes liées | 743 | 1 min 26 | 10 min 10 | en réserve : inutile tant que la borne tient |

**Le filtre ne fausse pas le résultat.** Mutant par mutant, sur les 1 329 non statiques : 835 détectés avec les classes
liées, 835 avec la suite entière, 4 verdicts différents (2 dans chaque sens). Deux runs filtrés diffèrent entre eux d'autant.

**Le marquage statique couvre les faux survivants connus.** `MailFolderNamingRule.cs` (« brouillons », « corbeille »,
essais du 2026-12-24) : 5 survivants, tous statiques.

**Écarté : rejouer `Domain` contre `application.tests`.** Il faudrait un passage de plus sur `Application` (4 min 25 pour 300
tests), que task-612 ne pourrait pas absorber dans la borne. Conséquence : une règle de `Domain` testée seulement depuis
`application.tests` sort trop bas (`MailThreadHandlingRule`, 0 %).

Rejeux de l'outil, borne de 20 min :

| Task (SHA) | Avant task-602 | Après | Durée |
|---|---|---|---|
| task-594 (`0ccdf5c2`) | aucun score | 82,1 %, complet : `AuditService` 63,6 %, `MailboxManagementService` 86,7 % | 8 min 39 |
| task-600 (`87b4302e`) | 82,8 %, contrôleur seul | 78,3 %, complet : `ImapService` 77,2 %, `MailExportService` 78,6 % | 13 min 32 |
| task-612 (`1b3ed3a5`, 4 projets) | 66,7 %, contrôleur seul | 71,0 %, complet : 10 fichiers, dont `DocumentAnchor` (`Domain`) 93,8 % | 15 min 38 |
| task-620 (`187ac65f`), projections laissées intactes (2026-12-27) | 7,7 %, `Infrastructure` à 0 % | 53,8 %, complet : `MailRepository` 48,6 %, `MailRowRepository` 70,0 %, `PatientRepository` 47,8 % | 8 min 33 |

**Les scores d'`Infrastructure` d'avant le 2026-12-27 ne sont pas fiables**, celui de task-612 ci-dessus compris : les tests
cassés par l'instrumentation pouvaient cacher un mutant ou en « tuer » un à tort.

Mêmes scores sur deux passages ; la durée, elle, varie de 3 à 24 % selon la VM et sa charge. La borne reste donc à 20 min. Si un diff large la dépasse, passer d'abord Stryker à 8 processus (`concurrency`).

## Mesures de référence (poste, 2026-12-22)

Rejeu de l'essai du 2026-12-22 (api-mail `a6e3e82c`, `mss.mail.application.tests`, 4 974 tests) :

| Fichier | Sans filtre | Avec le filtre `Log*` |
|---|---|---|
| `ImapMoveHelper.cs` | 61,9 % (13 / 8) | 76,5 % (13 / 4) |
| `EmailFlagService.cs` | 71,7 % (38 / 15) | 71,7 % (38 / 15) |
| `PendingActionService.cs` | 68,2 % (88 / 40 / 1 sans couverture) | 90,6 % (87 / 8 / 1) |
| **Global** | **68,5 %**, 256 s | **83,1 %**, 238 s |

Les survivants utiles de l'essai restent avec le filtre : `ImapMoveHelper` lignes 90 et 129 (marquage « supprimé »),
`EmailFlagService` lignes 203, 219, 235 et 251 (mise à jour en base des marquages groupés), `PendingActionService`
ligne 92 (annulation d'une action opposée en cours).

Jeux de test : `fixtures/` porte les sorties réelles de l'essai, sans code applicatif ni chemin du poste.
