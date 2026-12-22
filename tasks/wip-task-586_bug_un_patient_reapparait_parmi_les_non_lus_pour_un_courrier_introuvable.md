# task-586 — [BUG] Un patient réapparaît parmi les non-lus pour un courrier introuvable

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-a6deeabd1920aec0 (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-a6deeabd1920aec0).

## Titre
[BUG] Un patient réapparaît parmi les non-lus pour un courrier introuvable

## Sévérité
MINOR — Le service indique à tort qu’il reste un courrier à lire. Le médecin pourrait chercher en vain ce courrier dans le tableau de bord. Aucun affichage client, mélange de boîtes ou perte de courrier n’a été démontré.

## Fonctionnalité concernée
Tableau de bord des patients ayant du courrier non lu (api-mail)

## Description du problème
Après lecture du seul courrier courant, une écriture tardive ajoute un ancien courrier non lu rattaché à la même fiche avant la prochaine synchronisation.

Le service renvoie de nouveau une ligne de patient avec l’UID 7 comme dernier non-lu. La lecture locale de cet UID ne trouve aucun courrier.

## Impact utilisateur et métier
Le service indique à tort qu’il reste un courrier à lire. Le médecin pourrait chercher en vain ce courrier dans le tableau de bord. Aucun affichage client, mélange de boîtes ou perte de courrier n’a été démontré.

## Prérequis de reproduction
Jeu synthétique en mémoire, une boîte, INBOX de génération 20, une fiche patient-test et un seul courrier courant non lu lié à cette fiche, UID 8. Propagation simulée avec succès. Recette écran à vérifier séparément.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans le tableau de bord de test, consulter les patients avec courriers non lus et vérifier que patient-test a un seul non-lu, UID 8.
2. Dans la réception, marquer ce courrier comme lu et vérifier que la liste du tableau de bord se vide.
3. Dans le jeu de test, simuler l’arrivée tardive d’une ligne non lue de génération 10, UID 7, reliée à la même fiche. Conserver INBOX en génération 20.
4. Avant la synchronisation suivante, vérifier que la lecture locale de 7 ne trouve rien et actualiser la liste des patients avec courriers non lus.

## Résultat observé
Le service renvoie de nouveau une ligne de patient avec l’UID 7 comme dernier non-lu. La lecture locale de cet UID ne trouve aucun courrier.

## Résultat attendu
La liste reste vide tant qu’aucun courrier courant n’est non lu.

## Critères d'acceptation
La lecture locale de 7 ne trouve aucun message. Après l’insertion tardive, la liste contient zéro ligne. Un non-lu courant reste éligible.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus dans tests/mss.mail.infrastructure.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
new file mode 100644
index 00000000..aff7569d
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
@@ -0,0 +1,71 @@
+using Ardalis.Result;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+using Xunit;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        using var mails = new MailRepository(db, NullLogger<MailRepository>.Instance);
+        using var fiches = new PatientRepository(db, NullLogger<PatientRepository>.Instance);
+        var audit = Substitute.For<IAuditService>();
+        var propagation = Substitute.For<IFlagPropagationService>();
+        propagation.EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", 8u, ct)
+            .Returns(Result.Success());
+        var flags = new EmailFlagService(mails, audit, propagation);
+        var patients = new PatientService(fiches, audit);
+        var patient = new MailPatient { LastName = "patient-test" };
+
+        MailMedicalDocument Document(int uid, long generation) => new()
+        {
+            Patient = patient,
+            Mail = new Mail
+            {
+                FolderPath = "INBOX", Uid = uid, UidValidity = generation,
+                FromAddress = "dr.exemple@exemple.test", IsRead = false,
+                SentDate = new DateTime(2026, 1, 1, 12, 0, 0, DateTimeKind.Utc)
+            }
+        };
+
+        db.MailFolders.Add(new MailFolder { Path = "INBOX", Name = "INBOX", UidValidity = 20 });
+        db.MailMedicalDocuments.Add(Document(8, 20));
+        await db.SaveChangesAsync(ct);
+        var avant = await patients.GetWithUnreadMailsAsync(5, ct);
+        var ligne = Assert.Single(avant);
+        Assert.Equal(patient.Id, ligne.PatientId);
+        Assert.Equal(8u, ligne.LastUnreadMailUid);
+        Assert.Equal(1, ligne.UnreadCount);
+
+        var lecture = await flags.UpdateEmailsReadStatusAsync("INBOX", [8u], ct);
+        Assert.True(lecture.IsSuccess);
+        var courant = await db.Mails.AsNoTracking().SingleAsync(m => m.Uid == 8, ct);
+        Assert.True(courant.IsRead);
+        var temoin = await patients.GetWithUnreadMailsAsync(5, ct);
+        Assert.Empty(temoin);
+
+        // Écriture tardive d'un courrier de la génération précédente.
+        db.MailMedicalDocuments.Add(Document(7, 10));
+        await db.SaveChangesAsync(ct);
+        var ancien = await db.Mails.AsNoTracking().SingleAsync(m => m.Uid == 7, ct);
+        Assert.Equal(10L, ancien.UidValidity);
+        Assert.False(ancien.IsRead);
+        var introuvable = await mails.GetMailAsync("INBOX", 7u, MailBuildType.Header);
+        Assert.Null(introuvable);
+
+        var apres = await patients.GetWithUnreadMailsAsync(5, ct);
+        Assert.Empty(apres.Select(p => p.LastUnreadMailUid));
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Empty() Failure: Collection was not empty
Collection: [7] ».

## Analyse technique
Le Fact appelle EmailFlagService.UpdateEmailsReadStatusAsync puis PatientService.GetWithUnreadMailsAsync avec les vrais MailRepository et PatientRepository sous EF Core InMemory. Audit et propagation sont simulés. Le contrôleur MailController.cs:1430 délègue le marquage et PatientsController.cs:507-508 restitue la liste sans la filtrer. PatientRepository.cs:1372-1380 admet la ligne ancienne avant le regroupement et la limite en 1434-1441. BuildUnreadPatientDto en reprend l’UID en 1513. MailRepository.cs:171-179,225 et 1147-1153 documente la possibilité d’une insertion concurrente avec une purge. Seul l’état résultant est simulé. FolderRepository.cs:424-450 peut éliminer cette ligne à la synchronisation suivante. Aucune durée mesurée. Ni HTTP, ni PostgreSQL, ni concurrence réelle, ni changement de boîte exécutés.

Contrat vérifié dans api-mail/src/Api/Controllers/V1/PatientsController.cs:485-495 et src/Application/Services/Repository/IPatientRepository.cs:194-202 définissent la liste des patients ayant au moins un courrier non lu dans INBOX. src/Infrastructure/Repositories/MailDb/MailRepository.cs:1143-1153,1222-1239 exclut les autres générations de la lecture. src/Infrastructure/Repositories/MailDb/FolderRepository.cs:413-417 précise qu’une ancienne génération non nulle est inaccessible.. Invariant — Quand la génération d’INBOX est connue, un courrier d’une ancienne génération non nulle ne doit pas faire apparaître un patient parmi les non-lus.

## Pistes de correction
Comparer le périmètre des courriers agrégés à celui de GetMailAsync avant le calcul des compteurs, du dernier UID et de la limite.

## Recette après correction
Reprendre la recette avec les générations 20 et 10. Vérifier que la liste reste vide après l’étape 4. En non-régression, remettre le courrier courant 8 en non lu et vérifier une seule ligne, un seul non-lu et le dernier UID 8. Le marquer lu à nouveau doit vider la liste.

## Traçabilité
Finding BH-a6deeabd1920aec0, investigation 1fd492f18ec44b7a8489afd5e898f8dc, unité 02aeca96f5cb64858d8824064043909455e35786f470a42824a7cf8171589156, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/1fd492f18ec44b7a8489afd5e898f8dc.json.

## Objectif
La liste reste vide tant qu’aucun courrier courant n’est non lu.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests --no-restore && dotnet test tests/mss.mail.infrastructure.tests --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus"

Jeu synthétique en mémoire, une boîte, INBOX de génération 20, une fiche patient-test et un seul courrier courant non lu lié à cette fiche, UID 8. Propagation simulée avec succès. Recette écran à vérifier séparément.

1. Dans le tableau de bord de test, consulter les patients avec courriers non lus et vérifier que patient-test a un seul non-lu, UID 8.
2. Dans la réception, marquer ce courrier comme lu et vérifier que la liste du tableau de bord se vide.
3. Dans le jeu de test, simuler l’arrivée tardive d’une ligne non lue de génération 10, UID 7, reliée à la même fiche. Conserver INBOX en génération 20.
4. Avant la synchronisation suivante, vérifier que la lecture locale de 7 ne trouve rien et actualiser la liste des patients avec courriers non lus.

Reprendre la recette avec les générations 20 et 10. Vérifier que la liste reste vide après l’étape 4. En non-régression, remettre le courrier courant 8 en non lu et vérifier une seule ligne, un seul non-lu et le dernier UID 8. Le marquer lu à nouveau doit vider la liste.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-586.md.

Empreinte BugHunter a6deeabd1920aec01afdd21ab54620a365f11da1e80d0cfd949078ed937ab42a

## Branches
> **Pré-flight** : bascule de `client-angular` feat/hpf-task-571-composants-de-la-charte-lot-4-redaction (task-571 en archived-) → feature/nova-mss-weda-integration @bf95153e.

- `api-mail` (pushed) : fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non

## Timings

*(généré par `tools/timing/report.sh --task task-586 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| **Total cycle** | | **39 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
