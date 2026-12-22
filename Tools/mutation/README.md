# Tools/mutation — ce que les tests vérifient vraiment (task-592)

L'étape `/mutation` mesure, après `/sonar`, la part des **mutants** tués par les tests unitaires dans les fichiers
de production d'api-mail que la task a modifiés. Stryker.NET introduit une petite erreur (condition inversée,
instruction retirée, constante changée) puis rejoue les tests. Un mutant **survivant** montre un comportement
qu'aucun test ne vérifie. C'est un **indicateur, jamais un blocage**. Playbook : `agents/mutation.md`.

```bash
python Tools/mutation/mutation.py scope --task task-NNN          # fichiers et projets de tests visés
python Tools/mutation/mutation.py run --task task-NNN --task-file tasks/wip-task-NNN_….md
python -m unittest Tools/mutation/test_mutation.py               # tests de l'outil
```

| Code | Sens |
|---|---|
| 0 | mesuré (complet, ou partiel si la borne de durée est atteinte) |
| 3 | rien à muter : aucun fichier de production d'api-mail modifié |
| 4 | outillage absent : `dotnet-stryker` introuvable, ou d'une autre version que celle épinglée |
| 5 | outillage en échec : faux zéro, capture de couverture ratée, Stryker en erreur. **Aucun score** |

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
- **Survivants séparés** : ceux des lignes modifiées (hunks du diff) sont listés, 30 au plus. Ceux du reste du fichier
  sont comptés.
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

## Mesures de référence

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
