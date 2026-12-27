# task-620 — [BUG] « Biologie » et « Mails du patient » n’indiquent pas ce qui reste à rattacher ou à acquitter

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-1
**Reprises**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-444f2f4ea4d72dec (P2), regroupée avec BH-a1b6aa32086b718f (P2, ancienne task-619)
**Contre-analyse**: élargie — 2026-12-26 (mineur, courant) ; décision humaine du 2026-12-26 : développer, task-619 regroupée ici

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Au cabinet, vous repérez ce qu’il reste à faire en parcourant vos listes de courriers : un document à rattacher à un
patient, un résultat de biologie à acquitter. La boîte de réception vous le montre sur chaque ligne.

### Le problème

Deux autres listes ne le montrent pas pour les mêmes courriers :

- dans la vue « Biologie » (et toute vue par étiquette), rien n’indique qu’un document reste à rattacher ;
- dans « Mails du patient », rien n’indique qu’une biologie reste à acquitter, et l’anneau de traitement est absent.

### Le risque pour vous

Vous pourriez croire le travail terminé et passer au courrier suivant. Aucun courrier ni document n’est perdu.

### Le comportement attendu

Un même courrier porte les mêmes indications, quelle que soit la liste où vous le lisez.

### Comment vérifier la correction

1. Dans la boîte de réception, repérez un courrier de biologie qui porte « à rattacher », puis ouvrez « Biologie » : la
   ligne porte la même indication.
2. Repérez un courrier rattaché à un patient avec une biologie à acquitter, puis ouvrez « Mails du patient » pour ce
   patient : la ligne porte le même badge et le même anneau.

### Niveau de preuve

Les deux écarts de décompte sont reproduits par deux essais automatisés chacun. Leur effet à l’écran est établi par
lecture du code des clients, pas encore constaté à l’écran.

## Périmètre du correctif

Une seule cause : deux listes servies par api-mail ne rendent pas les indications que la boîte de réception calcule pour
le même courrier. Le correctif est dans **api-mail** :

1. **Vue par étiquette** (`GET /api/v1/mail/tags/emails`) : le nombre de documents à rattacher
   (`PendingIntegrationsCount`) et la fiche rattachée de chaque document (`PatientId`).
2. **« Mails du patient »** (`POST /api/v1/patients/mails`) : la biologie signalée et son acquittement
   (`HasAbnormalBiology`, `PendingBiologyAcksCount`, `HasCriticalPendingBiologyAck`, `PendingBiologyAckStage`,
   `PendingBiologyAckLastAction`), le nombre de documents à rattacher, l’état de traitement (`Handling`) et
   l’attribution (`Assignment`).

`client-mobile` et `client-angular` ne sont listés que pour leurs scénarios e2e : ils affichent déjà ces champs. Le
mobile n’a pas de vue « Mails du patient ». Aucun champ n’est ajouté au contrat : tous existent dans `MailDto`.

## Contre-analyse (2026-12-26)

Code relu sur `origin/develop` d’api-mail (`9b4bb69f`, après les merges de task-612, 613 et 614) : les deux défauts y sont.

- **Q1, déclencheur** : aucune panne ni concurrence, il suffit d’ouvrir la vue. Base de dev la plus fournie, comptages
  seulement, hors envoi, brouillons et corbeille : sur 274 courriers étiquetés « Biologie » porteurs d’un document,
  **207** ont au moins un document à rattacher ; sur 322 courriers liés à une fiche patient, 21 portent une biologie
  signalée, dont **18** sans acquittement. Fréquence : **courant**.
- **Q2, écran** (code lu, écran non exécuté) :
  - vue par étiquette, weda2 : l’horloge et son nombre exigent `pendingIntegrationsCount > 0`
    (`mail-header.component.html`, `hasIntegrationIndicator && !allDocumentsIntegrated`) ; mobile : même condition pour la
    puce « À rattacher » (`mail-header.component.html:181`). L’indication n’apparaît donc jamais, sur les deux clients ;
  - vue par étiquette, weda2 : `isPatientIdentityQualified` lit `patientId` du premier document, toujours nul ici. Un
    patient déjà rattaché s’affiche comme non rattaché ;
  - « Mails du patient », weda2 : `patientPage$` (`mail-state.service.ts`) prend les lignes telles quelles. Sans compteur,
    `biology-ack-badge` reste caché ; sans `handling`, `mailRingView` rend `null`, donc aucun anneau.
- **Q3, voisins** : la fiche 619 ne citait que l’acquittement. L’état de traitement et l’attribution manquent aussi :
  `MailHandlingService.ApplyAsync` et `MailAssignmentService.ApplyAsync` sont appelés par la réception
  (`OnlineMailDataProvider`, `OfflineMailDataProvider`) et par la vue par étiquette (`ServiceImplementation`), jamais par
  la vue patient. Le dossier patient (`PatientFolderService.GetFolderPageAsync`) et la liste non paginée partagent la même
  lecture (`PatientRepository.LoadMailsWithAttachmentsAsync`).
- **Q4, chemin sensible** : deux lectures optimisées (task-233, task-322, task-429). Voir « Pistes de correction ».
- **Q5, preuves** : les deux tests utilisent EF Core en mémoire. Ce sont des preuves, pas les tests de non-régression :
  `/develop` écrit les siens en intégration, sur le vrai PostgreSQL et par la route (règle 1b).

Gravité **mineur**, fréquence **courant**, issue de la matrice : **task**. Verdict : **élargie**. Les fiches 619 et 620
sont regroupées ici, sur décision humaine du 2026-12-26.

## Titre

[BUG] « Biologie » et « Mails du patient » n’indiquent pas ce qui reste à rattacher ou à acquitter

## Sévérité

MINOR — Fréquence : courant. Il suffit d’ouvrir « Biologie » ou « Mails du patient ». Aucune panne n’est nécessaire.

L’indication de ce qui reste à faire est absente de la ligne. Le courrier et le document restent présents, et la boîte de
réception reste juste.

## Fonctionnalité concernée

Vues par étiquette (« Biologie » et les autres), sur weda2 et sur le mobile. Vue « Mails du patient », sur weda2.

## Description du problème

1. Un courrier reçu porte un document non rattaché. La réception compte 1 document à rattacher ; la vue par étiquette
   renvoie le même courrier et en compte 0.
2. Un courrier rattaché à un patient, reçu depuis le début du suivi, porte une biologie signalée sans acquittement. La
   réception compte 1 acquittement en attente ; « Mails du patient » en compte 0, et ne rend ni l’état de traitement ni
   l’attribution.

## Impact utilisateur et métier

Le médecin qui travaille depuis ces listes ne voit pas ce qui reste à rattacher ou à acquitter. Il doit revenir à la boîte
de réception, ou croit le travail terminé. Aucune perte de courrier, de document ni de rattachement.

## Prérequis de reproduction

Boîte fictive avec un début de suivi, et quatre courriers en réception :

- A : étiquette « Biologie », un document non rattaché ; B : étiquette « Biologie », un document rattaché à patient-test ;
- C : rattaché à patient-test, biologie signalée sans acquittement, arrivé **après** le début du suivi ;
- D : comme C, arrivé **avant** le début du suivi.

## Étapes de reproduction manuelle

Procédure proposée. Seules les preuves automatisées ont été exécutées.

1. Dans la boîte de réception, relever les indications des quatre courriers, sans les ouvrir.
2. Ouvrir « Biologie », filtre « Tous », et comparer les lignes A et B.
3. Sur weda2, au tableau de bord, « Patients avec mails non lus », « Actions », « Filtrer mails sur ce patient » pour
   patient-test, et comparer les lignes C et D.

## Résultat observé

A n’indique aucun document à rattacher dans « Biologie ». C n’a ni badge ni anneau dans « Mails du patient ».

## Résultat attendu

Chaque courrier porte dans ces deux listes les mêmes indications que dans la boîte de réception.

## Critères d'acceptation

1. Vue par étiquette : A compte 1 document à rattacher, B en compte 0. Un courrier de deux documents dont un seul est
   rattaché en compte 1. Le document de B porte sa fiche patient.
2. « Mails du patient » : C compte 1 acquittement en attente, D en compte 0. C et D portent le même état de traitement et
   la même attribution qu’en réception.
3. Après « Marquer comme résolu » sur C, puis rechargement, les deux listes comptent 0. Après rattachement du document
   de A, les deux listes comptent 0.
4. Les courriers rendus, leur ordre et le total de chaque page ne changent pas.

## Preuve automatisée

### Preuve 1 — vue par étiquette (BH-444f2f4ea4d72dec)

Test mss.mail.infrastructure.tests.BugHunterRattachementVueBiologieTests.BiologieCompteLeDocumentEncoreARattacherCommeLaReception dans tests/mss.mail.infrastructure.tests/BugHunterRattachementVueBiologieTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterRattachementVueBiologieTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterRattachementVueBiologieTests.cs
new file mode 100644
index 00000000..32571a2a
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterRattachementVueBiologieTests.cs
@@ -0,0 +1,66 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterRattachementVueBiologieTests
+{
+    [Fact]
+    public async Task BiologieCompteLeDocumentEncoreARattacherCommeLaReception()
+    {
+        static MailDto Courrier(uint uid) => new()
+        {
+            FolderPath = "INBOX",
+            Uid = uid,
+            MessageId = $"message-{uid}@exemple.test",
+            From = new MailAddressDto { Address = "dr.exemple@exemple.test" },
+            HasMedicalDocuments = true,
+            Content = new MailContentDto
+            {
+                MedicalDocuments =
+                [
+                    new MailMedicalDocumentDto
+                    {
+                        DocumentId = $"document-test-{uid}",
+                        Category = new DocumentCategoryDto { Type = "Bio" }
+                    }
+                ]
+            }
+        };
+
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        using var repository = new MailRepository(db, NullLogger<MailRepository>.Instance);
+        var enAttente = await repository.AddNewMail(Courrier(1));
+        var temoin = await repository.AddNewMail(Courrier(2));
+        var documentTemoin = await db.MailMedicalDocuments.SingleAsync(d => d.MailId == temoin, ct);
+        documentTemoin.Patient = new MailPatient { LastName = "patient-test" };
+        await db.SaveChangesAsync(ct);
+        db.ChangeTracker.Clear();
+
+        var documents = await db.MailMedicalDocuments.AsNoTracking().ToDictionaryAsync(d => d.MailId, ct);
+        Assert.Null(documents[enAttente].PatientId);
+        Assert.NotNull(documents[temoin].PatientId);
+        var reception = await repository.GetMailsByUidsAsync("INBOX", [1u, 2u], MailBuildType.Header, includeThreadCounts: false);
+        Assert.Equal(1, reception[1u].PendingIntegrationsCount);
+        Assert.Equal(0, reception[2u].PendingIntegrationsCount);
+
+        var page = await repository.GetTagViewPageAsync(["BIOLOGIE"], TagViewFilterType.All, 1, 25);
+        Assert.NotNull(page);
+        Assert.Equal(2, page.TotalCount);
+        var rattache = Assert.Single(page.Items, m => m.MailId == temoin);
+        Assert.True(rattache.HasMedicalDocuments);
+        Assert.Equal(0, rattache.PendingIntegrationsCount);
+        var courrier = Assert.Single(page.Items, m => m.MailId == enAttente);
+        Assert.True(courrier.HasMedicalDocuments);
+        Assert.NotNull(courrier.Content);
+        var document = Assert.Single(courrier.Content.MedicalDocuments);
+        Assert.Equal(documents[enAttente].Id, document.Id);
+        Assert.Equal(1, courrier.PendingIntegrationsCount);
+    }
+}

```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterRattachementVueBiologieTests.BiologieCompteLeDocumentEncoreARattacherCommeLaReception`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: 1
Actual:   0 ».

### Preuve 2 — « Mails du patient » (BH-a1b6aa32086b718f, ancienne task-619)

Test mss.mail.infrastructure.tests.BugHunterSuiviMailsPatientTests.FiltrerLesMailsDuPatientConserveLeNombreAAcquitter dans tests/mss.mail.infrastructure.tests/BugHunterSuiviMailsPatientTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterSuiviMailsPatientTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterSuiviMailsPatientTests.cs
new file mode 100644
index 00000000..b15ee423
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterSuiviMailsPatientTests.cs
@@ -0,0 +1,75 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterSuiviMailsPatientTests
+{
+    [Fact]
+    public async Task FiltrerLesMailsDuPatientConserveLeNombreAAcquitter()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        var boite = new UserContextInfo { Email = "dr.exemple@exemple.test" };
+        using var mails = new MailRepository(db, boite, NullLogger<MailRepository>.Instance);
+        using var fiches = new PatientRepository(db, boite, NullLogger<PatientRepository>.Instance);
+        var patients = new PatientService(fiches, Substitute.For<IAuditService>());
+        var patient = new MailPatient { LastName = "patient-test" };
+        var debut = new DateTime(2026, 12, 10, 0, 0, 0, DateTimeKind.Unspecified);
+        var signalement = BiologyInterpretation.ReadReceived("A");
+
+        MailMedicalDocument Document(int uid, DateTime arrivee) => new()
+        {
+            Patient = patient, DocumentId = $"document-test-{uid}", Date = arrivee, CreatedAt = arrivee,
+            Mail = new Mail
+            {
+                FolderPath = "INBOX", Uid = uid, UidValidity = 7, MessageId = $"message-test-{uid}",
+                FromAddress = boite.Email, SentDate = arrivee, ArrivalDate = arrivee, IsRead = false,
+                HasMedicalDocuments = true, HasBiologyResults = true,
+                MailContents = [new MailContent { ContentType = "text/plain", Body = string.Empty }]
+            },
+            MailMedicalDocumentBiologies =
+            [
+                new MailMedicalDocumentBiology
+                {
+                    Name = "test", PrimaryValue = "test",
+                    InterpretationCode = signalement.Code, IsFlagged = signalement.IsFlagged
+                }
+            ]
+        };
+
+        db.MailboxTrackingStarts.Add(new MailboxTrackingStart
+        {
+            Id = MailboxTrackingStart.SingleRowId, TrackingStart = debut
+        });
+        db.MailFolders.Add(new MailFolder { Path = "INBOX", Name = "INBOX", UidValidity = 7 });
+        db.MailMedicalDocuments.AddRange(Document(11, debut.AddDays(-1)), Document(12, debut.AddDays(1)));
+        await db.SaveChangesAsync(ct);
+        db.ChangeTracker.Clear();
+
+        var nonLus = await patients.GetWithUnreadMailsAsync(5, ct);
+        var ligne = Assert.Single(nonLus);
+        Assert.Equal(patient.Id, ligne.PatientId);
+        Assert.Equal(2, ligne.UnreadCount);
+        var reception = await mails.GetMailsByUidsAsync("INBOX", [11u, 12u], MailBuildType.Header);
+        Assert.True(reception[11].HasAbnormalBiology);
+        Assert.Equal(0, reception[11].PendingBiologyAcksCount);
+        Assert.Equal(1, reception[12].PendingBiologyAcksCount);
+
+        var page = await patients.GetMailsByPatientIdAsync(patient.Id, 0, 20, ct);
+        Assert.Equal(2, page.TotalCount);
+        var historique = Assert.Single(page.Items, m => m.Uid == 11 && m.FolderPath == "INBOX");
+        Assert.Equal(0, historique.PendingBiologyAcksCount);
+        var suivi = Assert.Single(page.Items, m => m.Uid == 12 && m.FolderPath == "INBOX");
+        Assert.Equal(reception[12].MessageId, suivi.MessageId);
+        Assert.Equal(reception[12].PendingBiologyAcksCount, suivi.PendingBiologyAcksCount);
+    }
+}

```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterSuiviMailsPatientTests.FiltrerLesMailsDuPatientConserveLeNombreAAcquitter`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: 1
Actual:   0 ».

## Analyse technique

> Analyses d’origine de BugHunter. Les numéros de ligne sont ceux de sa version (`229d86c6`) et ont bougé depuis.

### Vue par étiquette

Dans api-mail, MailController.GetTagViewPageAsync (GET /api/v1/mail/tags/emails?tag=BIOLOGIE&filter=all&page=1&pageSize=25) appelle ServiceImplementation puis ImapService. MailRepository.cs:3749-3797 appelle HydrateTagListAsync. La projection des lignes 1803-1819 omet PatientId. BuildTagMailDto (3896-3956) copie HasMedicalDocuments sans calculer le compteur, contrairement à ApplyBulkContent (2867). Les compléments de traitement et d’attribution ne recalculent pas ce champ (MailHandlingService.cs:32-51 et MailAssignmentService.cs:122-148). Le test exécute AddNewMail et les deux lectures réelles avec EF Core InMemory. Il prépare directement le lien du témoin. Les documents synthétiques sont fournis après l’étape d’analyse. L’analyse HPRIM, la pile HTTP, PostgreSQL et les clients n’ont pas été exécutés. Le préremplissage d’expéditeur et de signature n’intervient pas dans ce calcul.

Contrat vérifié dans dtos-mss/MailDto.cs:55-62, MailDto.PendingIntegrationsCount. api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.cs:384-390,1353-1354,2864-2867, AddMailContentAndMedicalDocumentsAsync, PopulateMailContentAsync et ApplyBulkContent. Invariant — Chaque liste doit compter, pour un même courrier, les documents sans rattachement à un patient. Avec des documents présents, zéro signifie que tous sont rattachés.

### « Mails du patient »

Le point de départ est la date de boîte de MailboxTrackingService. Le test fixe sa valeur en mémoire. MailRepository.GetMailsByUidsAsync enrichit la page en une opération groupée (MailRepository.cs:1775). PatientsController.GetMailsPageAsync (src/Api/Controllers/V1/PatientsController.cs:249-272) renvoie la page de PatientService.GetMailsByPatientIdAsync (src/Application/Services/Implementation/PatientService.cs:163-166). PatientRepository.cs:496-505,585,665-694,728-735 conserve les indicateurs de présence et charge les pièces jointes sans calculer le nombre en attente. Les données en mémoire appartiennent à une seule boîte et à la même génération du dossier. L’essai passe par les dépôts réels et le service patient, avec un substitut pour l’audit. Le contrôleur et le client ont été lus seulement. En Angular, MailStateService.patientPage$ fournit les lignes telles quelles à loadServerPage$. L’absence du badge est une conséquence attendue à vérifier. Aucun lien causal établi avec une bascule, un délai ou un défaut de cache.

Contrat vérifié dans dtos-mss/MailDto.cs:130-133, PendingBiologyAcksCount commande le badge de la ligne. dtos-mss/MailboxDto.cs:346-355 et api-mail/src/Domain/Rules/MessageTracking.cs:42-50 définissent le début du suivi. api-mail/src/Domain/Rules/BiologyAckProgressRule.cs:44-57,63-75 compte le document suivi sans action et exclut le témoin historique. api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.cs:5721-5728,5787-5794 applique cette règle aux en-têtes. Invariant — À boîte, courrier et état inchangés, filtrer sur la fiche ne doit pas faire disparaître du décompte un document signalé, suivi et sans acquittement.

## Pistes de correction

- **Vue par étiquette** (`MailRepository`) : `MedicalDocumentTagListProjection` ne lit pas `PatientId`, et
  `MapTagMedicalDocument` ne le rend pas. L’ajouter aux deux, puis calculer le compteur dans `BuildTagMailDto` par la règle
  de la réception (`ApplyBulkContent` : documents dont `PatientId` est nul). Ne pas ajouter d’autre colonne : la projection
  est volontairement étroite (task-322).
- **« Mails du patient »** : réutiliser la règle d’acquittement de la réception (`EnrichManyWithBiologyAcksAsync`,
  `BiologyAckProgressRule`, début du suivi compris), jamais une seconde copie de la règle. Elle est privée à
  `MailRepository`, la vue patient est servie par `PatientRepository`. L’état de traitement et l’attribution se
  complètent par `ApplyAsync`, comme pour la vue par étiquette.
- **Performance** : un nombre fixe de lectures par page, jamais une par courrier. Pas de contenu de document ni de pièce
  jointe lu (task-429), pagination par la base conservée (task-233).
- **Courrier de deux patients** : la vue patient n’apporte que les documents de la fiche demandée (ANG-20). Les compteurs
  de la ligne sont ceux du courrier, comme en réception. Ne pas exposer pour autant les documents de l’autre patient.
- **Prévention** (règle d’or) : un test qui compare, pour un même courrier, les champs d’état rendus par la réception, la
  vue par étiquette et la vue patient. Un champ ajouté à une seule liste doit le faire rougir.

## Recette après correction

1. Relever les indications de A, B, C et D en réception, puis dans « Biologie » (A et B, weda2 et mobile) et dans « Mails du
   patient » (C et D, weda2) : elles sont identiques.
2. Rattacher le document de A, rouvrir « Biologie » : l’indication a disparu et le nom du patient s’affiche comme rattaché.
3. « Marquer comme résolu » sur C, recharger : ni la réception ni « Mails du patient » n’indiquent d’acquittement en attente.

## Traçabilité

Finding BH-444f2f4ea4d72dec, investigation 8f24ab0dfa5c48c18691fbcf3ad05be4, unité 1050a5bdb3dfcfc2cf4258f9479c93d1fbe15801203939841ae7a0dad4fbb609, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/8f24ab0dfa5c48c18691fbcf3ad05be4.json.

Ancienne task-619, regroupée ici le 2026-12-26 :

Finding BH-a1b6aa32086b718f, investigation 24b7498928f84089bf4eb4823fadc521, unité 1010d15b8b7fb97683784c21b6a30c223198b64ae87b044b20183d55cd15c995, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/24b7498928f84089bf4eb4823fadc521.json, state/proofs/e3bcf0de0d67468cbe38ab52ee1997d8.json.

Empreinte BugHunter a1b6aa32086b718f69ae6f626bfc8946d341ee50e3f89f6c6cf2cc243d6ad5cd

## Objectif

La vue par étiquette et « Mails du patient » rendent, pour chaque courrier, les mêmes indications que la boîte de
réception : documents à rattacher, biologie à acquitter, état de traitement et attribution.

## Definition of Done

- [x] Les deux preuves BugHunter jouées : rouge avant, vert après.
- [x] Test d’intégration de bout en bout de `GET /api/v1/mail/tags/emails` : `pendingIntegrationsCount` (1, 0, et 1 sur 2) et
      `patientId` du document lus dans la réponse réelle, vu rouge (règle 1b).
- [x] Test d’intégration de bout en bout de `POST /api/v1/patients/mails` : acquittement en attente (1 après le début du suivi,
      0 avant, 0 après « Résolu »), état de traitement et attribution lus dans la réponse réelle, vu rouge (règle 1b).
- [x] Test de parité : même courrier, mêmes champs d’état en réception, en vue par étiquette et en vue patient, vu rouge
      par mutation.
- [x] Nombre de lectures SQL par page constant, vérifié sur 1 et sur 25 courriers pour chacune des deux vues.
- [x] Courriers, ordre et total des pages inchangés ; un courrier de deux patients n’expose pas les documents de l’autre.
- [x] Scénario e2e de la vue par étiquette « Biologie » (créé ou monté de version dans `Api/Mail/e2e/scenarios.yml`) :
      l’indication « à rattacher » est lue sur la ligne, `mobile: requis`, `angular: requis`.
- [x] Scénario e2e de « Mails du patient » (E2E-PATIENT-004 monté de version, ou nouveau) : badge d’acquittement et anneau lus
      sur la ligne, `angular: requis`, `mobile: non-applicable` (vue absente).
- [x] Build et suite complète d’api-mail verts ; build et tests verts des clients touchés.
- [x] Prévention consignée (règle d’or).

## Manual Test Plan

Monter la task sur le poste : `/recette task-620`. Se connecter à weda2 et au mobile avec la boîte de test.

1. **Biologie, weda2 puis mobile** : en réception, repérer un courrier de biologie qui indique un document à rattacher.
   Ouvrir la vue « Biologie », filtre « Tous » : la même ligne porte la même indication, avec le même nombre.
2. Rattacher ce document à un patient, rouvrir « Biologie » : l’indication a disparu.
3. **Mails du patient, weda2** : en réception, repérer un courrier rattaché à un patient avec une biologie à acquitter.
   Au tableau de bord, « Patients avec mails non lus », « Actions », « Filtrer mails sur ce patient » : la ligne porte le
   même badge et le même anneau.
4. « Marquer comme résolu », recharger les deux listes : plus aucun acquittement en attente.

Données : deux courriers de biologie récents, l’un non rattaché, l’autre rattaché, signalé, non lu et non acquitté.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-620.md.

Empreinte BugHunter 444f2f4ea4d72dec6dc8faee5a785b511cfaac567a57478b1c2fd66c96ad940c

## Branches

> **Pré-flight** : bascule de `api-mail`, `client-mobile` et `client-angular`, restés sur
> `fix/hpf-task-615-bug-compteur-non-lus-ancien-apres` (task-615 en done-) → develop @26ee39a2, develop @afb3e044 et
> feature/nova-mss-weda-integration @794dc62d.

- `api-mail` (pushed) : fix/hpf-task-620-bug-biologie-et-mails-du-patient-sans
- `client-mobile` (pushed) : fix/hpf-task-620-bug-biologie-et-mails-du-patient-sans
- `client-angular` (pushed, TFS) : fix/hpf-task-620-bug-biologie-et-mails-du-patient-sans — depuis feature/nova-mss-weda-integration

## Develop log

**Correctif** (api-mail) : une seule cause, deux listes servaient des lignes sans leurs indications. Le calcul de la biologie
à acquitter est déplacé tel quel de `MailRepository` vers la base commune `MailRowRepository`, partagée avec
`PatientRepository`. La vue par étiquette compte les documents à rattacher et rend `patientId`. « Mails du patient » compte
documents à rattacher et acquittements sur **tous** les documents du message (identifiants seulement, ceux d'un autre
patient ne sont jamais rendus), et `PatientService` applique traitement et attribution. La frise du dossier ne paie pas ces lectures.
Aucun champ de contrat ajouté : pas de branche `dtos-mss`.

- Preuve déplacée : task file (Preuve 1) → `tests/mss.mail.infrastructure.tests/Repository/TagViewPendingIntegrationsTests.cs` (`mss.mail.infrastructure.tests.TagViewPendingIntegrationsTests.BiologieCompteLeDocumentEncoreARattacherCommeLaReception`)
- Preuve déplacée : task file (Preuve 2) → `tests/mss.mail.infrastructure.tests/Repository/PatientMailsPendingWorkTests.cs` (`mss.mail.infrastructure.tests.PatientMailsPendingWorkTests.FiltrerLesMailsDuPatientConserveLeNombreAAcquitter`)
- Serena : utilisé (4 recherches)
- frontend-design : sans objet (aucun gabarit, style ni libellé changé ; les clients ne changent que leurs tests e2e)

**Preuves rouges** (mutations dans une copie `git worktree` jetable ; pour l'e2e, les trois fichiers d'avant remis en place puis restaurés)

| Défaut remis | Tests rouges, valeur lue |
|---|---|
| Comportement d'avant (compteur, `patientId`, indications du patient, traitement et attribution retirés) | les 2 preuves BugHunter (1 attendu, 0) ; `TheTagView_CountsTheDocumentsLeftToAttach…` ([1,0,1] → [0,0,0]) ; `ThePatientMails_CarryTheBiologyToAcknowledge…` ; `AMailOfTwoPatients…` ((3,1) → (0,0)) ; parité ; page de 25 (patient) ; théorie `GetMailsByPatientIdAsync_Applies…` |
| `patientId` seul non lu en vue par étiquette | `TheTagView…` ([1,1,2]) et parité (2 au lieu de 1) |
| Attribution seule non appliquée | `ThePatientMails…` (attribution nulle) et théorie du service |
| Traitement seul non appliqué | `ThePatientMails…`, parité (`Handling = null`) et théorie du service |
| Une lecture par ligne | `APageOfTwentyFiveMails…` : 25 → 49 commandes (étiquette), 22 → 46 (patient) |
| api-mail d'avant, e2e | E2E-TAG-002 v3 : mobile (servi 0, attendu 1) et weda2 (« à rattacher » absent) ; E2E-PATIENT-004 v2 : weda2 (badge absent) |

E2E-TAG-002 v3 sur mobile était d'abord **vert à tort** sur l'ancien code (un enrichissement en direct complétait la ligne) :
durci par la réponse de la vue relue, puis vu rouge et vert.

**Validation**
- api-mail : build 0 erreur ; application 5 189, api 1 556, domain 432, infrastructure 773, intégration 1 789 réussis et 18 ignorés
  (4 parts parallèles). `AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted…`, instable connu et hors périmètre, rouge une fois puis
  vert 3 fois sur 3.
- client-mobile : build, 2 612 tests. client-angular : build et `npm test` verts.
- e2e (socle + E2E-TAG-002 + E2E-PATIENT-004) : verts sur les deux clients, parité verte.
- `contract_impact.py check` : api-mcp, client-mobile et client-angular « aucun impact » (avertissements de lecture tolérante
  préexistants pour les deux clients : 14 et 13 champs déjà absents de `origin/develop`).

**Passe qualité /simplify** (api-mail) : `using` rangés, méthode partagée documentée. Écartés : rien d'autre.

**Préventions** : `conventions/csharp.md` (`indication-de-ligne-dans-chaque-liste`, avec le test de parité qui rougit sur un champ non
classé), `conventions/e2e.md` (trou du filet et `ligne-completee-par-le-temps-reel`).

**À savoir** : la réception porte d'autres états que ces deux listes ne rendent pas (`Reply`, `IsCancelled`, `IsReport`…). Hors
périmètre, listés dans `OtherMailFields` du test de parité.

### Reprise 1 après /review

- **B1** (weda2, E2E-TAG-002 v3) : le corps d'une réponse interceptée était relu après coup. La valeur est lue par `OtherDevice.tagView`,
  qui type désormais `pendingIntegrationsCount` ; `openTagView` redevient `Promise<void>`. Commit `fdb23589`.
- **S1** (mobile, E2E-TAG-002 v3) : même correctif, la réponse interceptée ne sert plus qu'au statut. Commit `f74d3c3`.
- **Preuve rouge** (les trois fichiers d'api-mail d'`origin/develop` remis en place, puis restaurés) : les deux clients tombent aux deux essais
  sur « la vue « Biologie » sert un document à rattacher », servi 0, attendu 1. Vert sur le code final : voir `## E2E log`.
  Le coût de ce tir rouge n'est pas au journal de mesure (lancé hors `measure.sh`).
- Validation : client-mobile build et 2 612 tests, client-angular build et `npm test` verts ; ESLint (erreurs) et `tsc` e2e propres. api-mail inchangé.
- Prévention : `conventions/e2e.md`, `corps-de-reponse-libere` (5e occurrence, consigne précisée).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

`approved at` : api-mail 187ac65f, client-mobile 7e0d92c4, client-angular a1e29574. Relecteur : agent `reviewer`. Serena : utilisé (6 recherches).
Aucun bloquant, aucun arbitrage humain. `contract_impact.py check` : api-mcp, client-mobile, client-angular « aucun impact ».

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Vue par étiquette : documents à rattacher (1, 0, 1 sur 2), 0 après rattachement | `TheTagView_CountsTheDocumentsLeftToAttach…` | [1,0,1] → [0,0,0] |
| Vue par étiquette : `patientId` du document | même test | [1,1,2] |
| « Mails du patient » : acquittement (1 suivi, 0 antérieur, 0 après « Résolu ») | `ThePatientMails_CarryTheBiologyToAcknowledge…` | rouge sur le code d'avant |
| « Mails du patient » : traitement, attribution | même test | rouge, chacun retiré seul |
| Message de deux patients compté, jamais exposé | `AMailOfTwoPatients…` | (3,1) → (0,0) |
| Parité des trois listes | `TheSameMail_CarriesTheSameState…` | rouge par mutation |
| Lectures SQL constantes (1 et 25 messages) | `APageOfTwentyFiveMails…` | 25 → 49, 22 → 46 |

Suggestions :
1. weda2, E2E-TAG-002 v3 n'affirmait que la ligne : **appliquée** (réponse de la vue lue), commit d1c57dab.
2. weda2, démontage d'E2E-PATIENT-004 : **appliquée** (même commit).
3. « Mails du patient » ne filtre pas la génération courante du dossier : après un changement d'UIDVALIDITY et avant la purge, une
   ligne périmée peut porter l'état d'un autre message de même UID. Présence de ces lignes antérieure à la task ; le filtre changerait
   les messages rendus, exclu par la DoD. **Non appliquée**, à ouvrir en task séparée si l'humain le souhaite.

### Passage 2 (validation finale, diff `a1e29574..d1c57dab` de client-angular) — CHANGES REQUESTED, corrigeable

Relecteur : agent `reviewer`. Serena : utilisé (1 recherche). Le bloquant est né de l'application de la suggestion 1 du passage 1.

#### À corriger par la reprise

- **B1** — weda2, E2E-TAG-002 v3 : `bioView.json()` relit après coup le corps d'une réponse interceptée, ce que la consigne
  `corps-de-reponse-libere` interdit (test instable ou rouge sans défaut applicatif). Lire la valeur par `OtherDevice.tagView`, rendre
  `openTagView` à `Promise<void>`, voir l'assertion rouge sur l'ancien api-mail.
- **S1** — mobile, E2E-TAG-002 v3 : même motif, à aligner dans la même reprise.

Non retenue : S2 (`detachDocument` de weda2 ne contrôle pas le statut HTTP), antérieure à la task.

### Passage 3 (revue de la reprise 1) — APPROVED

`approved at` : api-mail 187ac65f, client-mobile f74d3c3d, client-angular fdb23589. Relecteur : agent `reviewer`. Serena : utilisé (1 recherche),
`git grep` pour client-mobile. B1 et S1 corrigés, preuve rouge relue dans les rapports Playwright, aucun bloquant, aucun arbitrage.
`contract_impact.py check` : api-mcp, client-mobile, client-angular « aucun impact ».

`/sonar` et `/mutation` ne sont pas rejoués : api-mail est resté sur `187ac65f`, le SHA qu'ils ont analysé. Lint : seuls des fichiers e2e
changent ; ESLint rejoué sur ceux de weda2 (0 erreur), ceux du mobile sont hors du périmètre de `ng lint`.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,2 % (cible 95 %), 0 issue, 0 hotspot, aucune correction nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests : ✓ verts en Release avec couverture (9 739 réussis, 19 ignorés). `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed`
  (budget de temps, code non touché) a rougi deux fois avec la couverture et toute la suite en parallèle ; la classe jouée à part est
  verte 5 fois sur 5, couverture comprise. Elle a donc été jouée séparément.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 98,2 % | −1,8 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 7,7 %** — indicateur, non bloquant.

> **Lecture du score** : à ne pas prendre tel quel. Les deux mutants exacts de `MailRepository.cs:4046` (« NoCoverage ») et
> `PatientRepository.cs:499` (« Survived »), rejoués à la main dans une copie jetable après le run, font rougir
> `TagViewPendingIntegrationsTests` et `PatientMailsPendingWorkTests` de `mss.mail.infrastructure.tests` : Stryker ne les a pas vus,
> cause non recherchée. Les autres survivants n'ont pas été rejoués un à un ; les tests d'intégration, non joués ici, exercent ces
> méthodes. `MailRowRepository.cs` est du code déplacé à l'identique.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `187ac65f` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 3 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 511 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/PatientService.cs` | 6 | 2 | 0 | 75,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs` | 0 | 0 | 37 | 0,0 % | 1 |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs` | 0 | 0 | 10 | 0,0 % | 10 |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs` | 0 | 7 | 16 | 0,0 % | 7 |

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/MailRepository.cs` (3), `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs` (32), `src/Infrastructure/Repositories/MailDb/PatientRepository.cs` (1).

Mutants statiques, hors score (verdict instable) : `src/Infrastructure/Repositories/MailDb/MailRepository.cs` (1).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:4046` | NoCoverage | Equality mutation | `d.PatientId == null` → `d.PatientId != null` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:56` | NoCoverage | Null coalescing mutation (remove left) | `ack.MedicalDocumentId ?? Guid.Empty` → `Guid.Empty` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:163` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!untrackedDocIds.Contains(doc.Id)` → `untrackedDocIds.Contains(doc.Id)` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:164` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!byDoc.TryGetValue(doc.Id, out var last…` → `byDoc.TryGetValue(doc.Id, out var lastA…` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:168` | NoCoverage | Negate expression | `untrackedDocIds.Contains(doc.Id)` → `!(untrackedDocIds.Contains(doc.Id))` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:169` | NoCoverage | Block removal mutation | `{ doc.BiologyAckState = BiologyAckResol…` → `{}` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:172` | NoCoverage | Statement mutation | `continue;` → `;` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:175` | NoCoverage | Conditional (true) mutation | `lastAck.Action == BiologyAckActionType.…` → `(true?BiologyAckResolutionState.Resolve…` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:175` | NoCoverage | Conditional (false) mutation | `lastAck.Action == BiologyAckActionType.…` → `(false?BiologyAckResolutionState.Resolv…` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:175` | NoCoverage | Equality mutation | `….Action == BiologyAckActionType.MarkRe…` → `….Action != BiologyAckActionType.MarkRe…` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:185` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!untrackedDocIds.Contains(f.Id)` → `untrackedDocIds.Contains(f.Id)` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:499` | Survived | Boolean mutation | `true` → `false` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:536` | NoCoverage | Boolean mutation | `false` → `true` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:591` | NoCoverage | Negate expression | `withPendingWork` → `!(withPendingWork)` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:593` | NoCoverage | Statement mutation | `await ApplyPendingWorkAsync(db, ordered…` → `;` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:685` | NoCoverage | Equality mutation | `d.PatientId == null` → `d.PatientId != null` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:688` | NoCoverage | Statement mutation | `await EnrichManyWithBiologyAcksAsync(ma…` → `;` |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:689` | NoCoverage | Object initializer mutation | `new MailMedicalDocumentDto { Id = d.Id }` → `new MailMedicalDocumentDto {}` |

Autres survivants (reste des méthodes touchées) : 54.

## Lint log

**client-angular** : lint `affected` (`tag:scope:mss`, base `origin/feature/nova-mss-weda-integration`) vert, mais la task n'y a que des
fichiers e2e ; ESLint joué en plus sur ces 2 fichiers : 0 erreur, 23 avertissements (longueur de fichier, `@example` JSDoc, une complexité), laissés.
Aucune correction, aucun commit. Build et `npm test` verts sur `d1c57dab` (en partie depuis le cache Nx).

## Lint mobile log

`ng lint` : « All files pass linting », aucune correction, aucun commit. Les 2 fichiers e2e modifiés sont hors du périmètre de
`ng lint` (`src/` seulement) et n'ont donc pas été lintés. Marqueur vert de `/develop` conservé (`7e0d92c4`).

## E2E log

Socle + 2 scénarios créés — E2E-PATIENT-004 (v2), E2E-TAG-002 (v3), tous deux montés de version.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 52 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 49 s |

- Code joué : api-mail 187ac65f, client-mobile f74d3c3d, client-angular fdb23589 (après la reprise 1 ; un premier passage, avant elle, était vert aussi)
- Phases : montage commun 102 s, suite 114 s (mobile) et 124 s (angular), démontage 2 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune — Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-004 | 2 | headless | La vue « Mails du patient » reste ouverte, ses pages viennent du serveur et disent ce qui reste à acquitter | ✅ | — |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-TAG-002 | 3 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

Label `awaiting-human-merge`. Ordre de merge : api-mail, puis les clients.

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/454
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/167
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12899 (cible `feature/nova-mss-weda-integration`)

**Validation finale** : build et tests verts réutilisés (marqueurs api-mail 187ac65f, client-mobile f74d3c3d, client-angular fdb23589), aucun code
postérieur au passage 3, branches à jour, DOD complète, `## E2E log` vert.

**Amélioration continue** : `conventions/csharp.md` (`indication-de-ligne-dans-chaque-liste`) ; `conventions/e2e.md`
(`ligne-completee-par-le-temps-reel`, trou du filet, `corps-de-reponse-libere` 5e occurrence). Outillage à examiner : Stryker a donné pour non vus
deux mutants que `mss.mail.infrastructure.tests` tue.

## Timings

*(généré par `tools/timing/report.sh --task task-620 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | — |
| /contre-analyse | ok | 5 min 50 s | — | — | — | élargie, mineur, courant |
| /develop | ok | 7 min 37 s | 9 (4 min 59 s) | 19 (51 min 58 s) | — | api-mail 4B/13T, client-mobile 3B/4T, client-angular 2B/2T, reprise 1 |
| /review-code | ok | 52 s | — | — | — | — |
| /sonar | ok | 27 min 50 s | 1 (1 min 10 s) | 11 (52 min 31 s) | 1 (1 min 20 s) | 1 itération(s), api-mail 1B/11T |
| /mutation | ok | 8 min 58 s | — | — | — | mutation ×1 (8 min 31 s), infrastructure sous-couverte par stryker |
| /lint-angular | ok | 2 min 57 s | 1 (3.5 s) | 1 (5.7 s) | — | client-angular 1B/1T, 0 erreur |
| /lint-mobile | ok | 33 s | — | — | — | 0 erreur |
| /e2e | ok | 4 min 08 s | — | — | — | e2e ×3 (8 min 00 s), socle + 2 scénarios, vert |
| /review | ok | 52 s | — | — | — | — |
| /merge | ok | 6 min 29 s | — | — | — | — |
| **Total cycle** | | **1 h 07 min** | **11 (6 min 13 s)** | **31 (1 h 44 min)** | **1 (1 min 20 s)** | |

Autres commandes mesurées : lint ×2 (54 s)

## Merged

Mergée le 2026-12-27 01:10 par `/merge task-620 --i-tested`.

- `api-mail` : `5251ebb8` (PR #454)
- `client-mobile` : `25fc8c7b` (PR #167)
- `client-angular` : `4d5f549f` (PR 12899, squash dans feature/nova-mss-weda-integration)

Branches à jour avec leur branche d'intégration au moment du merge : le code mergé est celui validé par `/review` et `/e2e`.
Nuit e2e du 2026-12-26 : verte.

CI de `develop` : verte sur api-mail (https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52028990753)
et client-mobile (https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52029009650) ; client-angular non vérifiée.
