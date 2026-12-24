# todo-task-603 — Tests d'intégration : connexions de la collection PostgreSql et UID aléatoires en double

**Repos**: api-mail *(tests d'intégration et `conventions/csharp.md` seulement ; aucun code de production)*
**Correctif léger**: décision humaine du 2026-12-24 (`/correctif`)
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-24. L'humain a lancé toute la suite d'api-mail (unitaires et intégration) depuis Visual
> Studio 2026 sur `develop` (`70476868`, task-601 incluse) : 9 échecs, 8 dans `MailboxPrefillIntegrationTests` et 1 dans
> `ThreadCountsScopedLoadTests`. Les 23 tests des deux classes passent quand on les lance seuls. L'humain a validé une task
> qui corrige les deux causes à la racine. **La CI n'est pas touchée** (décision humaine du même jour).
>
> Une US limitée à api-mail, sans client : seuls des tests changent, aucun comportement du produit.

## Ce qui est établi

- **`MailboxPrefillIntegrationTests` (8 rouges) : 6ᵉ récidive du `53300: sorry, too many clients already`.**
  - Message vu par l'humain : `53300` à l'ouverture d'une connexion, puis `3D000: database "mss_registry_t409_prefill" does
    not exist` dans `CleanAsync()` appelé par `DisposeAsync()`. Le second message est une conséquence du premier.
  - `PostgreSqlFixture` (`tests/mss.mail.integration.tests/Fixtures/PostgreSqlFixture.cs:12-17`) démarre
    `pgvector/pgvector:pg16` **sans** `-c max_connections=…`, donc avec la limite par défaut de PostgreSQL (100).
  - `UseCaseFixture` (`UseCases/UseCaseFixture.cs:45`) a reçu `-c max_connections=400` le 2026-11-07 (task-432) après la
    4ᵉ récidive. La collection `PostgreSql` ne l'a jamais reçu.
  - Les récidives précédentes : task-331 (2026-10-03), task-391 (2026-10-26), task-400 (2026-10-27), task-432
    (2026-11-07), task-486 (2026-11-16, déjà `MailboxPrefillIntegrationTests`). Chacune a été traitée en retirant le pool
    d'une nouvelle source de connexions. La consigne écrite à la 5ᵉ (`conventions/csharp.md`, vers la ligne 3036) compte
    sur chaque nouveau test pour ne pas l'oublier.
  - 105 fichiers de tests appartiennent à la collection `PostgreSql`, et la collection grossit à chaque task.
  - Quels tests tombent dépend de l'ordre d'exécution et du parallélisme : Visual Studio ne lance pas la suite comme
    `dotnet test` sur une VM. Les suites complètes jouées par la forge sur les VM étaient vertes (par exemple task-595 :
    9 424 réussis, 0 échec).
- **`ThreadCountsScopedLoadTests.AddingForeignMailsDoesNotReadMoreRows` (1 rouge) : collision aléatoire.**
  - Message : `23505: duplicate key value violates unique constraint "IX_Mails_FolderPath_UidValidity_Uid_Unique"` dans
    `InsertAsync`, appelé par `SeedForeignMailsAsync(40)` (ligne 515).
  - `SeedForeignMailsAsync` crée 40 messages **dans le même dossier**, et le constructeur `Mail(...)` tire chaque UID au
    hasard entre 400 000 et 699 999 (ligne 475). Deux tirages égaux violent l'index unique.
  - Probabilité d'une collision par exécution : environ 1 - exp(-40 × 39 / (2 × 300 000)), soit **0,26 %, une fois sur
    400**. Le code testé n'y est pour rien.
  - **Voisins de même forme**, à examiner : d'autres tests de la collection tirent `Uid = Random.Shared.Next(...)`
    (`MailRepositoryIntegrationTests`, `PatientRepositoryIntegrationTests`, `MailIngestionWriteOrderTests`,
    `PgBouncerTransactionPoolingTests`, `SelfActionFolderRuleTests`, `SemanticSearchEmbeddingModelTests`). Le risque
    n'existe que là où **plusieurs** UID aléatoires partagent un même dossier (et une même `UidValidity`).
- **Pourquoi personne ne l'a vu** : la CI GitHub d'api-mail ne joue aucun test sur `develop` (tests réservés à `master`),
  et la suite complète de la forge était verte sur les VM. Hors périmètre de cette task (décision humaine).

## Objectif

La suite d'intégration d'api-mail ne tombe plus en `53300` quand on ajoute une classe à la collection `PostgreSql`, et
aucun test ne viole un index unique par hasard. Un développeur qui lance toute la suite, depuis Visual Studio ou en ligne
de commande, ne voit plus de rouge sans rapport avec son changement.

## Règles

1. **La fixture porte la marge, plus chaque test.** `PostgreSqlFixture` démarre son conteneur avec
   `-c max_connections=400`, comme `UseCaseFixture`. La consigne « `Pooling = false` sur toute base créée par un test »
   reste en vigueur : la marge n'excuse pas un pool orphelin.
2. **Un identifiant soumis à une contrainte d'unicité ne se tire pas au hasard.** Quand un test crée plusieurs lignes qui
   partagent une clé unique (dossier, `UidValidity`, UID), il les numérote de façon déterministe (`base + i`). Le hasard
   reste permis pour isoler un décor (un suffixe de dossier ou de `MessageId`), pas pour des valeurs qui doivent être
   distinctes entre elles.
3. **Les voisins sont traités dans la task.** Chaque test de la liste « voisins » est relu. Ceux qui tirent plusieurs UID
   au hasard dans un même dossier passent à la règle 2. Ceux qui n'en tirent qu'un par dossier restent tels quels, et le
   `## Develop log` dit pourquoi, test par test.
4. **Aucun code de production**, aucune assertion affaiblie. Les tests gardent ce qu'ils prouvent.

## Definition of Done

- [x] Build passes (0 errors)
- [x] Tests pass (0 failures), suite complète d'api-mail
- [x] `PostgreSqlFixture` démarre avec `-c max_connections=400` *(règle 1)*
- [x] Un test d'intégration de la collection `PostgreSql` lit `SHOW max_connections` sur le conteneur et attend au moins
      400. **Vu rouge** sur la fixture d'avant (100), consigné au `## Develop log` *(règle 1)*
- [x] `ThreadCountsScopedLoadTests` numérote les UID de `SeedForeignMailsAsync` de façon déterministe ; les 40 UID sont
      distincts par construction *(règle 2)*
- [x] Chaque voisin listé est relu et classé (corrigé ou laissé, avec la raison) au `## Develop log` *(règle 3)*
- [x] Le projet d'intégration complet passe **deux fois de suite**, en ligne de commande sur le poste
      (`dotnet test tests/mss.mail.integration.tests/mss.mail.integration.tests.csproj`), sans aucun `53300` ni `23505`.
      Totaux comparés à la ligne `Total tests` (piège du crash affiché « réussi »)
- [x] `conventions/csharp.md` (règle d'or 1) :
  - l'entrée « bases jetables et `53300` » porte la 6ᵉ récidive et dit que la marge vit désormais dans les deux fixtures ;
  - une nouvelle entrée « pas de hasard sous une contrainte d'unicité » (règle 2), avec le cas de task-603
- [x] Aucun fichier de `src/` modifié *(règle 4)*

## Manual Test Plan

- Sur le poste, ouvrir `Api/Mail/HealthPlatform.Api.Mail.sln` dans Visual Studio 2026, sur la branche de la task.
- Lancer **tous les tests** depuis l'Explorateur de tests (unitaires et intégration), comme le 2026-12-24. Docker Desktop
  doit tourner.
- Vérifier : 0 échec, et en particulier `MailboxPrefillIntegrationTests` (8 tests) et `ThreadCountsScopedLoadTests`
  (15 tests) verts.
- Relancer une seconde fois toute la suite : toujours 0 échec.
- En ligne de commande, depuis `Api/Mail` :
  `dotnet test tests/mss.mail.integration.tests/mss.mail.integration.tests.csproj --filter "FullyQualifiedName~MaxConnections"`
  (ou le nom choisi pour le test de la règle 1) : vert.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Fiabilité des tests d'intégration, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable. Aucun comportement du produit ne change.
- **INS** : non applicable. Les tests n'utilisent que des données fictives, sans INS.
- **Authentification PS** : non applicable.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : non applicable. Aucune trace d'audit n'est ajoutée ni modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Conteneurs PostgreSQL jetables de Testcontainers, données fictives.
- **AIPD / impact RGPD** : inchangé. Aucune donnée personnelle traitée.

## Notes pour la chaîne

- **Pas de `.feature`** (CLAUDE.md, règle 1).
- **Règle 1b** : aucun comportement atteignable par un endpoint ne change. La preuve rouge porte sur la marge de
  connexions (test `SHOW max_connections`) ; la collision d'UID se prouve par construction (UID distincts), une
  reproduction à 0,26 % n'étant pas un rouge exploitable.
- **Pas de scénario e2e** : aucun parcours médecin, aucun scénario ajouté ni monté de version. `/e2e` applique son
  périmètre habituel (api-mail touché → socle sur les deux clients).
- **`/mutation`** : saute, aucun fichier de production d'api-mail modifié.
- **CI** : hors périmètre, ne pas modifier `.github/workflows/dotnet.yml` (décision humaine du 2026-12-24).

## Branches

- `api-mail` (pushed) : fix/hpf-task-603-tests-d-integration-connexions-de-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-603-tests-d-integration-connexions-de-la

## Develop log

**Mode** : `/correctif` (demande humaine du 2026-12-24). La fiche porte deux causes au lieu d'une, mais aucun fichier de production : les autres conditions tiennent.

**Conventions lues** : `conventions/csharp.md`, `Api/Mail/CLAUDE.md`, `dotnet-coding-rules.instructions.md` — entrées appliquées : `base-neuve-de-test-sans-pool`, `identifiant-aleatoire-sous-index-unique`, `collection-postgresql-partagee`. La « nouvelle entrée » demandée par la DoD existait déjà sous le deuxième nom : complétée, pas doublée.

**Consommateurs** : aucun. Ni route, ni réponse, ni contrat modifié.

**Mesure ajoutée à la cause** — le 2026-12-24, en ligne de commande sur le poste pendant `/correctif 607` : mêmes 8 rouges de `MailboxPrefillIntegrationTests`, puis conteneur de `PostgreSqlFixture` relevé à 99 connexions sur 100 pendant un rejeu vert. La panne n'est donc pas propre à Visual Studio.

**Correctif**

- `PostgreSqlFixture` démarre avec `-c max_connections=400`, comme `UseCaseFixture`.
- `Fixtures/TestUid.cs` (nouveau) : compteur d'UID pour tout le processus, au-dessus de 10 millions. Les UID sont distincts par construction, dans un lot comme entre deux tests.
- **Écart à la fiche** : elle limitait le risque à plusieurs UID aléatoires d'un même test. Deux tests qui écrivent dans le même `INBOX` ou `Sent` de la base partagée courent le même risque, avec un seul UID chacun. Six classes hors de la liste sont donc traitées aussi.

**Voisins de la liste**

| Classe | Verdict | Raison |
|---|---|---|
| `ThreadCountsScopedLoadTests` | corrigé | 40 UID dans un même dossier ; `sharedUid` laissé : un seul tirage, plage à part |
| `MailRepositoryIntegrationTests` | corrigé (11 tests) | plusieurs UID par dossier, ou `INBOX` partagé ; les autres tests n'ont qu'un UID dans un dossier à eux : laissés |
| `PatientRepositoryIntegrationTests` | corrigé (7 sites) | UID tirés de `DateTime.Ticks` dans `INBOX` partagé ; les deux `Random` laissés : un message par dossier unique |
| `MailIngestionWriteOrderTests` | laissé | un seul UID aléatoire par dossier unique (Guid) |
| `PgBouncerTransactionPoolingTests` | corrigé | deux tests écrivent dans `INBOX` de la même base |
| `SelfActionFolderRuleTests` | corrigé | trois tests écrivent dans `INBOX`, `Sent`, `Trash` partagés |
| `SemanticSearchEmbeddingModelTests` | corrigé | deux messages par dossier |

**Hors de la liste, même forme**

| Classe | Verdict | Raison |
|---|---|---|
| `SemanticSearchRepositoryIntegrationTests` | corrigé (15 sites) | `INBOX` partagé ; `23505` déjà consigné le 2026-10-14 ; les dossiers uniques laissés |
| `ThreadCountConvergenceTests` | corrigé | plusieurs UID par dossier, et `Sent` commun à tous ses tests |
| `UnidentifiedDocumentVisibilityIntegrationTests` | corrigé | `INBOX` partagé, jusqu'à quatre messages par test |
| `MailRepositoryTagDraftCoverageTests` | corrigé (1 site) | `INBOX` partagé |
| `PatientFolderEndToEndTests`, `PatientsWithUnreadMailsEndToEndTests` | corrigé | plusieurs messages semés dans `INBOX` d'une même base |
| `SpecialUseFolderTypeTests`, `PatientFileHydrationTests`, `PatientFilePageTests`, `HeaderListingProjectionTests`, `MailListSourcesEndToEndTests` | laissé | un UID par dossier unique, plages disjointes, ou base + rang |

**Preuve rouge** : `PostgreSqlFixtureMaxConnectionsTests` sur la fixture d'avant, `Range: (400 - 2147483647), Actual: 100`. Vert après.

**Suite complète** : domain 389, infrastructure 766, application 5 043, api 1 553, 0 échec. Intégration deux fois de suite : 1 737 réussis, 17 ignorés, 0 échec (total 1 754), aucun `53300` ni `23505`. Conteneur `mail_test` relevé à 101 puis 102 connexions sur 400 : l'ancienne limite aurait été dépassée aux deux passages. `mail_usecase_test` : 210 sur 400. `mail_imap_test` (`ImapServicesFixture`, 100 par défaut) : 6.

Après la suite, seules les fins de ligne et la ligne finale de deux fichiers neufs ont changé : recompilé, 16 tests rejoués verts. Le marqueur vert n'est pas posé, l'empreinte n'étant plus exactement celle de la suite.

**Prévention (règle d'or)** : `conventions/csharp.md`, entrées `base-neuve-de-test-sans-pool` et `identifiant-aleatoire-sous-index-unique` ; test de la marge.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/445 (→ `develop`, label `awaiting-human-merge`, commit 4b3388e7)

## Timings

*(généré par `tools/timing/report.sh --task task-603 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /correctif | ok | 31 min 43 s | 3 (41 s) | 9 (27 min 11 s) | — | api-mail 3B/9T |
| **Total cycle** | | **31 min 43 s** | **3 (41 s)** | **9 (27 min 11 s)** | **0 (0.0 s)** | |

## Merged

Mergée le 2026-12-24 14:31 (`/merge task-603 --i-tested`).

- `api-mail` : PR #445, squash 1a364ad79596928411ea50115e5f7f76a2b24f54 sur `develop` ; CI verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51594406980
- Nuit e2e du 2026-12-24 : verte. Branche de la task supprimée (distante et locale). Aucune branche staging.
