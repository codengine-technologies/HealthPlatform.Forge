# task-620 — [BUG] « Biologie » annonce zéro document à rattacher alors qu’il en reste un

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-444f2f4ea4d72dec (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Au cabinet, vous consultez « Biologie » pour repérer les courriers dont un document reste à rattacher à un dossier patient.

### Le problème

Pour le même courrier, la Boîte de réception compte un document en attente et « Biologie » en compte zéro. Le document est toujours présent.

### Le risque pour vous

Vous pourriez croire le rattachement terminé et passer au courrier suivant.

### Le comportement attendu

Les deux listes devraient compter un document en attente jusqu’à son rattachement.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer deux courriers fictifs dans « Biologie », chacun avec un document, dont un seul déjà rattaché.
2. Repérez les deux courriers dans la Boîte de réception.
3. Ouvrez « Biologie », choisissez « Tous » et comparez les indications de rattachement avec l’équipe de test.

### Niveau de preuve

Lors de l’essai, le courrier en attente comptait un document à rattacher en réception et zéro dans « Biologie ». Le courrier déjà rattaché donnait zéro dans les deux listes. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-444f2f4ea4d72dec).

## Titre
[BUG] « Biologie » annonce zéro document à rattacher alors qu’il en reste un

## Sévérité
MINOR — Fréquence : courant dans les cabinets qui consultent « Biologie » à réception des courriers HPRIM. Le traitement normal de ce format produit des documents de biologie en attente de rattachement manuel (HprimMedicalDocuments.cs:9-15,150-175). Aucune panne n’est nécessaire.
Écran : non vérifié.
L’essai établit un décompte erroné dans la liste renvoyée par le dépôt. Si un client reprend ce compteur, le médecin pourrait croire le rattachement terminé. Le document reste présent. Aucune perte ni modification du rattachement n’est démontrée.

## Fonctionnalité concernée
Suivi des documents à rattacher dans la Boîte de réception et sous l’étiquette « Biologie ». (api-mail)

## Description du problème
Consulter « Biologie » avec le filtre « Tous » alors qu’un courrier reçu comporte un document sans rattachement automatique et encore en attente de rattachement manuel.

Pour le même courrier, la vue par étiquette renvoie le document attendu et compte 0 document à rattacher. La réception en compte 1.

## Impact utilisateur et métier
Fréquence : courant dans les cabinets qui consultent « Biologie » à réception des courriers HPRIM. Le traitement normal de ce format produit des documents de biologie en attente de rattachement manuel (HprimMedicalDocuments.cs:9-15,150-175). Aucune panne n’est nécessaire.
Écran : non vérifié.
L’essai établit un décompte erroné dans la liste renvoyée par le dépôt. Si un client reprend ce compteur, le médecin pourrait croire le rattachement terminé. Le document reste présent. Aucune perte ni modification du rattachement n’est démontrée.

## Prérequis de reproduction
Boîte fictive active, deux courriers distincts en réception, chacun avec un document de catégorie Bio. L’équipe de test laisse le premier sans rattachement et associe le second à patient-test. Les deux portent l’étiquette système « Biologie ».

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la Boîte de réception de test, relever avec l’équipe de test les compteurs des deux courriers fictifs.
2. Sans modifier les courriers, ouvrir « Biologie » avec le filtre « Tous » et retrouver les mêmes courriers.
3. Comparer les compteurs renvoyés pour chaque courrier et relever séparément ce que présente le client. Cette recette visuelle reste à exécuter.

## Résultat observé
Pour le même courrier, la vue par étiquette renvoie le document attendu et compte 0 document à rattacher. La réception en compte 1.

## Résultat attendu
Le premier courrier compte un document à rattacher dans les deux listes. Le second en compte zéro dans chacune.

## Critères d'acceptation
Pour les deux mêmes identifiants de courrier, chaque liste renvoie 1 pour le document en attente et 0 pour le témoin rattaché. Les deux courriers restent présents.

## Preuve automatisée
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

## Analyse technique
Dans api-mail, MailController.GetTagViewPageAsync (GET /api/v1/mail/tags/emails?tag=BIOLOGIE&filter=all&page=1&pageSize=25) appelle ServiceImplementation puis ImapService. MailRepository.cs:3749-3797 appelle HydrateTagListAsync. La projection des lignes 1803-1819 omet PatientId. BuildTagMailDto (3896-3956) copie HasMedicalDocuments sans calculer le compteur, contrairement à ApplyBulkContent (2867). Les compléments de traitement et d’attribution ne recalculent pas ce champ (MailHandlingService.cs:32-51 et MailAssignmentService.cs:122-148). Le test exécute AddNewMail et les deux lectures réelles avec EF Core InMemory. Il prépare directement le lien du témoin. Les documents synthétiques sont fournis après l’étape d’analyse. L’analyse HPRIM, la pile HTTP, PostgreSQL et les clients n’ont pas été exécutés. Le préremplissage d’expéditeur et de signature n’intervient pas dans ce calcul.

Contrat vérifié dans dtos-mss/MailDto.cs:55-62, MailDto.PendingIntegrationsCount. api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.cs:384-390,1353-1354,2864-2867, AddMailContentAndMedicalDocumentsAsync, PopulateMailContentAsync et ApplyBulkContent. Invariant — Chaque liste doit compter, pour un même courrier, les documents sans rattachement à un patient. Avec des documents présents, zéro signifie que tous sont rattachés.

## Pistes de correction
Vérifier que le calcul par courrier dans la vue par étiquette dispose de l’état de rattachement conservé en base et applique la même règle que la réception.

## Recette après correction
Sur données fictives, relever 1 et 0 dans les deux listes. Après rattachement du premier document, rouvrir les listes et relever 0 et 0. En non-régression, vérifier qu’un courrier avec deux documents dont un seul rattaché compte exactement 1 dans les deux listes.

## Traçabilité
Finding BH-444f2f4ea4d72dec, investigation 8f24ab0dfa5c48c18691fbcf3ad05be4, unité 1050a5bdb3dfcfc2cf4258f9479c93d1fbe15801203939841ae7a0dad4fbb609, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/8f24ab0dfa5c48c18691fbcf3ad05be4.json.

## Objectif
Le premier courrier compte un document à rattacher dans les deux listes. Le second en compte zéro dans chacune.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterRattachementVueBiologieTests.BiologieCompteLeDocumentEncoreARattacherCommeLaReception, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore && dotnet test tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterRattachementVueBiologieTests.BiologieCompteLeDocumentEncoreARattacherCommeLaReception"

Boîte fictive active, deux courriers distincts en réception, chacun avec un document de catégorie Bio. L’équipe de test laisse le premier sans rattachement et associe le second à patient-test. Les deux portent l’étiquette système « Biologie ».

1. Dans la Boîte de réception de test, relever avec l’équipe de test les compteurs des deux courriers fictifs.
2. Sans modifier les courriers, ouvrir « Biologie » avec le filtre « Tous » et retrouver les mêmes courriers.
3. Comparer les compteurs renvoyés pour chaque courrier et relever séparément ce que présente le client. Cette recette visuelle reste à exécuter.

Sur données fictives, relever 1 et 0 dans les deux listes. Après rattachement du premier document, rouvrir les listes et relever 0 et 0. En non-régression, vérifier qu’un courrier avec deux documents dont un seul rattaché compte exactement 1 dans les deux listes.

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
