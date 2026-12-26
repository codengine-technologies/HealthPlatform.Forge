# task-619 — [BUG] « Mails du patient » omet un acquittement en attente

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-a1b6aa32086b718f (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Au cabinet, vous filtrez les courriers non lus d’un patient. L’un est arrivé avant le début du suivi de votre boîte, l’autre après.

### Le problème

Pour le courrier récent, le nombre d’acquittements en attente change selon la liste.

### Le risque pour vous

Vous pourriez manquer l’indication en parcourant les courriers du patient. Le courrier reste présent.

### Le comportement attendu

Les deux listes devraient signaler uniquement le courrier récent.

### Comment vérifier la correction

1. Demandez à l’équipe de test deux courriers fictifs signalés, non lus et non acquittés pour patient-test, de part et d’autre du début du suivi.
2. Comparez leurs indications en réception sans les ouvrir.
3. Dans « Patients avec mails non lus », choisissez « Actions » puis « Filtrer mails sur ce patient ».
4. Comparez les lignes dans « Mails du patient ».

### Niveau de preuve

L’essai compte un acquittement en réception et zéro dans la liste du patient pour le courrier récent. Les deux lectures donnent zéro pour l’ancien. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-a1b6aa32086b718f).

## Titre
[BUG] « Mails du patient » omet un acquittement en attente

## Sévérité
MINOR — Fréquence : courant — le tableau de bord propose de filtrer les courriers d’un patient dès qu’il a un non-lu. Le cas se présente lors de la consultation habituelle d’un courrier signalé avant son premier acquittement, sans panne ni concurrence.
Écran : dans « Mails du patient », la ligne pourrait rester sans badge. Sous client-angular/front/libs/mss/src/features/mail/components, mail-header/mail-header.component.html:153 passe le message à biology-ack-badge/biology-ack-badge.component.ts:31-33, où BiologyAckBadgeComponent.isVisible exige un nombre positif. Écran non exécuté.
Démontré : le compteur du courrier suivi passe de 1 à 0 selon la lecture. Les deux courriers restent présents. Risque : le médecin pourrait devoir revenir à la réception pour repérer ce qui reste à acquitter. Gravité mineure, aucune perte ni opération bloquée établie.

## Fonctionnalité concernée
Suivi des courriers dans la vue « Mails du patient » (api-mail)

## Description du problème
Depuis « Patients avec mails non lus », choisir « Filtrer mails sur ce patient » pour une fiche dont un courrier reçu depuis le début du suivi porte un document signalé sans acquittement.

La page du patient renvoie le bon courrier avec zéro acquittement en attente. L’en-tête de réception en compte un.

## Impact utilisateur et métier
Fréquence : courant — le tableau de bord propose de filtrer les courriers d’un patient dès qu’il a un non-lu. Le cas se présente lors de la consultation habituelle d’un courrier signalé avant son premier acquittement, sans panne ni concurrence.
Écran : dans « Mails du patient », la ligne pourrait rester sans badge. Sous client-angular/front/libs/mss/src/features/mail/components, mail-header/mail-header.component.html:153 passe le message à biology-ack-badge/biology-ack-badge.component.ts:31-33, où BiologyAckBadgeComponent.isVisible exige un nombre positif. Écran non exécuté.
Démontré : le compteur du courrier suivi passe de 1 à 0 selon la lecture. Les deux courriers restent présents. Risque : le médecin pourrait devoir revenir à la réception pour repérer ce qui reste à acquitter. Gravité mineure, aucune perte ni opération bloquée établie.

## Prérequis de reproduction
Sur une boîte fictive, afficher « Patients avec mails non lus » au tableau de bord. Faire préparer deux courriers non lus et déjà analysés pour patient-test, avec chacun un seul document actif signalé sans action. L’un est arrivé la veille du début du suivi et l’autre le lendemain. Choisir le mode Liste.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la boîte de réception, comparer les deux lignes sans ouvrir les messages.
2. Revenir au tableau de bord, puis ouvrir « Actions » pour patient-test dans « Patients avec mails non lus ».
3. Choisir « Filtrer mails sur ce patient » et repérer les deux mêmes courriers dans « Mails du patient ».
4. Comparer les badges des deux lignes avec ceux de la réception.

## Résultat observé
La page du patient renvoie le bon courrier avec zéro acquittement en attente. L’en-tête de réception en compte un.

## Résultat attendu
Le courrier suivi garde un acquittement en attente dans les deux listes. Le courrier antérieur au suivi reste visible sans acquittement réclamé.

## Critères d'acceptation
La page contient les deux mêmes courriers. Pour le récent, le compteur vaut 1 dans les deux lectures. Pour l’ancien, il vaut 0 dans les deux lectures.

## Preuve automatisée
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
Le point de départ est la date de boîte de MailboxTrackingService. Le test fixe sa valeur en mémoire. MailRepository.GetMailsByUidsAsync enrichit la page en une opération groupée (MailRepository.cs:1775). PatientsController.GetMailsPageAsync (src/Api/Controllers/V1/PatientsController.cs:249-272) renvoie la page de PatientService.GetMailsByPatientIdAsync (src/Application/Services/Implementation/PatientService.cs:163-166). PatientRepository.cs:496-505,585,665-694,728-735 conserve les indicateurs de présence et charge les pièces jointes sans calculer le nombre en attente. Les données en mémoire appartiennent à une seule boîte et à la même génération du dossier. L’essai passe par les dépôts réels et le service patient, avec un substitut pour l’audit. Le contrôleur et le client ont été lus seulement. En Angular, MailStateService.patientPage$ fournit les lignes telles quelles à loadServerPage$. L’absence du badge est une conséquence attendue à vérifier. Aucun lien causal établi avec une bascule, un délai ou un défaut de cache.

Contrat vérifié dans dtos-mss/MailDto.cs:130-133, PendingBiologyAcksCount commande le badge de la ligne. dtos-mss/MailboxDto.cs:346-355 et api-mail/src/Domain/Rules/MessageTracking.cs:42-50 définissent le début du suivi. api-mail/src/Domain/Rules/BiologyAckProgressRule.cs:44-57,63-75 compte le document suivi sans action et exclut le témoin historique. api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.cs:5721-5728,5787-5794 applique cette règle aux en-têtes. Invariant — À boîte, courrier et état inchangés, filtrer sur la fiche ne doit pas faire disparaître du décompte un document signalé, suivi et sans acquittement.

## Pistes de correction
Comparer les en-têtes des deux listes dans un test de contrat, en gardant la pagination et le calcul par lot. Vérifier séparément la visibilité du badge en mode Liste.

## Recette après correction
Avant toute ouverture, vérifier les données renvoyées en réception et dans « Mails du patient ». Dans chaque lecture, le compteur PendingBiologyAcksCount vaut 1 pour le courrier récent et 0 pour le courrier antérieur au suivi. Vérifier séparément à l’écran, en mode Liste, que seule la ligne du courrier récent indique un acquittement en attente dans les deux vues. Ouvrir ce courrier, choisir « Marquer comme résolu » pour son unique document, puis recharger les deux vues après enregistrement de la résolution. Les deux lectures doivent alors renvoyer 0 pour chaque courrier. À l’écran, aucune des deux lignes ne doit encore indiquer un acquittement en attente dans l’une ou l’autre vue. Un symbole d’alerte atténué est compatible avec la résolution. Avant et après résolution, les deux mêmes courriers restent consultables et le total de la page du patient reste égal à 2.

## Traçabilité
Finding BH-a1b6aa32086b718f, investigation 24b7498928f84089bf4eb4823fadc521, unité 1010d15b8b7fb97683784c21b6a30c223198b64ae87b044b20183d55cd15c995, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/24b7498928f84089bf4eb4823fadc521.json, state/proofs/e3bcf0de0d67468cbe38ab52ee1997d8.json.

## Objectif
Le courrier suivi garde un acquittement en attente dans les deux listes. Le courrier antérieur au suivi reste visible sans acquittement réclamé.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterSuiviMailsPatientTests.FiltrerLesMailsDuPatientConserveLeNombreAAcquitter, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore && dotnet test tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterSuiviMailsPatientTests.FiltrerLesMailsDuPatientConserveLeNombreAAcquitter'

Sur une boîte fictive, afficher « Patients avec mails non lus » au tableau de bord. Faire préparer deux courriers non lus et déjà analysés pour patient-test, avec chacun un seul document actif signalé sans action. L’un est arrivé la veille du début du suivi et l’autre le lendemain. Choisir le mode Liste.

1. Dans la boîte de réception, comparer les deux lignes sans ouvrir les messages.
2. Revenir au tableau de bord, puis ouvrir « Actions » pour patient-test dans « Patients avec mails non lus ».
3. Choisir « Filtrer mails sur ce patient » et repérer les deux mêmes courriers dans « Mails du patient ».
4. Comparer les badges des deux lignes avec ceux de la réception.

Avant toute ouverture, vérifier les données renvoyées en réception et dans « Mails du patient ». Dans chaque lecture, le compteur PendingBiologyAcksCount vaut 1 pour le courrier récent et 0 pour le courrier antérieur au suivi. Vérifier séparément à l’écran, en mode Liste, que seule la ligne du courrier récent indique un acquittement en attente dans les deux vues. Ouvrir ce courrier, choisir « Marquer comme résolu » pour son unique document, puis recharger les deux vues après enregistrement de la résolution. Les deux lectures doivent alors renvoyer 0 pour chaque courrier. À l’écran, aucune des deux lignes ne doit encore indiquer un acquittement en attente dans l’une ou l’autre vue. Un symbole d’alerte atténué est compatible avec la résolution. Avant et après résolution, les deux mêmes courriers restent consultables et le total de la page du patient reste égal à 2.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-619.md.

Empreinte BugHunter a1b6aa32086b718f69ae6f626bfc8946d341ee50e3f89f6c6cf2cc243d6ad5cd
