# task-590 — [BUG] « Marquer lu » sur une sélection ne laisse aucune trace dans le journal

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-92e70f95495dc775 (P1)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-92e70f95495dc775).

## Titre
[BUG] « Marquer lu » sur une sélection ne laisse aucune trace dans le journal

## Sévérité
MAJOR — Démontré en mémoire — le marquage accepté pour deux messages n’émet aucune trace. Gravité majeure selon la règle 14. Risque à l’écran — le médecin pourrait voir les messages lus sans pouvoir retrouver qui a effectué le marquage dans le journal de la boîte.

## Fonctionnalité concernée
Messages — Tout sélectionner et marquer lu en masse dans un dossier (E2E-MAIL-002) (api-mail)

## Description du problème
Dans la boîte de réception en ligne, hors recherche, sélectionner les deux messages non lus du dossier puis choisir « Marquer lu ».

Le contrôleur renvoie 200 avec la valeur 2. Le canal du service d’audit reste vide.

## Impact utilisateur et métier
Démontré en mémoire — le marquage accepté pour deux messages n’émet aucune trace. Gravité majeure selon la règle 14. Risque à l’écran — le médecin pourrait voir les messages lus sans pouvoir retrouver qui a effectué le marquage dans le journal de la boîte.

## Prérequis de reproduction
Recette manuelle proposée sur une boîte de test en ligne, audit actif, accessible sur mobile et dans le journal web. Deux messages fictifs non lus visibles dans INBOX, UID 11 et 12, hors recherche et sans autre activité.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Sur mobile, ouvrir la boîte de réception en vue liste et faire un appui long sur la première ligne sans ouvrir le message.
2. Toucher « Tout sélectionner » et vérifier que deux messages sont sélectionnés.
3. Toucher « Marquer lu » et vérifier le succès du PUT du dossier avec la valeur 2.
4. Après traitement des traces, ouvrir « Journal d’audit » sur le web pour la même boîte et la période de l’essai. Rechercher la lecture et vérifier son auteur.

## Résultat observé
Le contrôleur renvoie 200 avec la valeur 2. Le canal du service d’audit reste vide.

## Résultat attendu
Le marquage accepté est identifiable dans le journal de la boîte, avec son auteur et les messages concernés. La sélection vide n’ajoute aucune lecture.

## Critères d'acceptation
1. Le lot des UID 11 et 12 rend 200 et 2, les deux états passent à lu et la propagation est demandée pour chacun. 2. Le canal reçoit au moins une trace MailRead pour ce lot. 3. Le contrôle unitaire produit MailRead. 4. Le lot vide rend 0 sans trace.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.MarquerLaSelectionLueEmetUneTraceDeLecture dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..5648982f
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,95 @@
+using System.Threading.Channels;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.Application;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public class BugHunterTests
+{
+    [Fact]
+    public async Task MarquerLaSelectionLueEmetUneTraceDeLecture()
+    {
+        const string dossier = "INBOX";
+        var ct = TestContext.Current.CancellationToken;
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test" };
+        var http = new DefaultHttpContext();
+        var acces = Substitute.For<IHttpContextAccessor>();
+        acces.HttpContext.Returns(http);
+        var journal = Channel.CreateUnbounded<MssAuditTrace>();
+        var audit = new AuditService(contexte, acces, journal,
+            Substitute.For<IAuditSpillStore>(), NullLogger<AuditService>.Instance);
+        var depot = Substitute.For<IMailRepository>();
+        var nonLus = new HashSet<uint> { 7, 11, 12 };
+        depot.UpdateEmailReadStatus(dossier, Arg.Any<uint>()).Returns(appel =>
+        {
+            nonLus.Remove(appel.Arg<uint>());
+            return Task.CompletedTask;
+        });
+        depot.GetMailAuditSnapshotAsync(dossier, Arg.Any<uint>())
+            .Returns(new MailAuditSnapshot(null, null, null, null));
+        var propagation = Substitute.For<IFlagPropagationService>();
+        propagation.EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, dossier, Arg.Any<uint>(), Arg.Any<CancellationToken>())
+            .Returns(Result.Success());
+        var flags = new EmailFlagService(depot, audit, propagation);
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var imap = Substitute.For<IImapService>();
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(Substitute.For<IFolderRepository>(), depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var controleur = new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            Substitute.For<IResilientCacheService>(), Substitute.For<IFeatureFlagService>(), mode,
+            Substitute.For<IPendingActionService>(), fournisseurs, Substitute.For<IMdnService>(), flags,
+            Substitute.For<IImapFolderService>(), Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), audit, depot, contexte)
+        {
+            ControllerContext = new ControllerContext { HttpContext = http }
+        };
+
+        List<string> LireEtViderLeJournal()
+        {
+            var actions = new List<string>();
+            while (journal.Reader.TryRead(out var trace))
+                actions.Add(trace.ActionType);
+            return actions;
+        }
+
+        var unitaire = await controleur.UpdateReadStatusAsync(dossier, 7, ct);
+        var temoin = Assert.IsType<OkObjectResult>(unitaire);
+        Assert.Equal(200, temoin.StatusCode);
+        Assert.DoesNotContain(7u, nonLus);
+        Assert.Contains(nameof(AuditActionType.MailRead), LireEtViderLeJournal());
+
+        var vide = await controleur.UpdateEmailsReadStatusAsync(dossier, [], ct);
+        var sansSelection = Assert.IsType<OkObjectResult>(vide);
+        Assert.Equal(0, sansSelection.Value);
+        Assert.Empty(LireEtViderLeJournal());
+        Assert.Contains(11u, nonLus);
+        Assert.Contains(12u, nonLus);
+
+        var lot = await controleur.UpdateEmailsReadStatusAsync(dossier, [11, 12], ct);
+        var reponse = Assert.IsType<OkObjectResult>(lot);
+        Assert.Equal(200, reponse.StatusCode);
+        Assert.Equal(2, reponse.Value);
+        Assert.Empty(nonLus);
+        await propagation.Received().EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, dossier, 11, Arg.Any<CancellationToken>());
+        await propagation.Received().EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, dossier, 12, Arg.Any<CancellationToken>());
+        var actionsDuLot = LireEtViderLeJournal();
+        Assert.Contains(nameof(AuditActionType.MailRead), actionsDuLot);
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.MarquerLaSelectionLueEmetUneTraceDeLecture`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Contains() Failure: Item not found in collection
Collection: []
Not found:  "MailRead" ».

## Analyse technique
Le Fact appelle directement MailController.UpdateReadStatusAsync puis UpdateEmailsReadStatusAsync, avec EmailFlagService et AuditService réels. Le dépôt et la propagation sont simulés. Le canal sans consommateur est vidé entre les cas. Le témoin unitaire passe par EmailFlagService.cs:85. Le lot suit les lignes 194-208 puis 276-290. La collection vide exclut aussi une trace agrégée. La branche ne dépend pas de l’identité de l’auteur. Sans identifiant de connexion, le test n’exerce pas l’imputation personnelle, les filtres HTTP, la persistance, IMAP ou les écrans. Leur effet est déduit du code. CODE-061 concerne uniquement MailController.cs:1129-1132, lecture unitaire hors ligne.

Contrat vérifié dans api-mail/src/Api/Controllers/V1/MailController.cs:1407-1413 déclare MailRead sur le PUT du lot. api-mail/src/Api/Audit/AuditAttributes.cs:12-18,153-163 confie l’émission à l’action ou à ses services. api-mail/src/Application/Services/Implementation/AuditService.cs:113-121 décrit l’imputation. Règle 14 du brief. Invariant — Un marquage explicite comme lus de messages sélectionnés, accepté en ligne, doit émettre une trace MailRead imputable à la personne qui agit. Le test vérifie le minimum commun aux traces groupées et individuelles, la présence de MailRead.

## Pistes de correction
Distinguer le geste explicite sur une sélection du passage à lu induit par « Traité ». Préserver la trace MailMarkedHandled de ce dernier sans lui ajouter une lecture. Vérifier la trace à la sortie du service d’audit.

## Recette après correction
1. En ligne, les deux messages sont lus et la ou les traces de lecture couvrent la sélection et désignent la personne qui a agi. 2. Refaire une lecture unitaire sur un autre message fictif et vérifier qu’elle reste tracée une seule fois. 3. Un lot vide ne crée aucune trace. 4. Sur une autre sélection éligible, « Traité » reste tracé comme traitement sans MailRead supplémentaire.

## Traçabilité
Finding BH-92e70f95495dc775, investigation 78e27e6392cc44e5a8837d3e23f24dba, unité 01ad62bbf951ff303fdca65b7a11e22740d51535e820aed8153db447e2884f4e, détection 2026-12-22.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/78e27e6392cc44e5a8837d3e23f24dba.json.

## Objectif
Le marquage accepté est identifiable dans le journal de la boîte, avec son auteur et les messages concernés. La sélection vide n’ajoute aucune lecture.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.MarquerLaSelectionLueEmetUneTraceDeLecture, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.api.tests.BugHunterTests.MarquerLaSelectionLueEmetUneTraceDeLecture'

Recette manuelle proposée sur une boîte de test en ligne, audit actif, accessible sur mobile et dans le journal web. Deux messages fictifs non lus visibles dans INBOX, UID 11 et 12, hors recherche et sans autre activité.

1. Sur mobile, ouvrir la boîte de réception en vue liste et faire un appui long sur la première ligne sans ouvrir le message.
2. Toucher « Tout sélectionner » et vérifier que deux messages sont sélectionnés.
3. Toucher « Marquer lu » et vérifier le succès du PUT du dossier avec la valeur 2.
4. Après traitement des traces, ouvrir « Journal d’audit » sur le web pour la même boîte et la période de l’essai. Rechercher la lecture et vérifier son auteur.

1. En ligne, les deux messages sont lus et la ou les traces de lecture couvrent la sélection et désignent la personne qui a agi. 2. Refaire une lecture unitaire sur un autre message fictif et vérifier qu’elle reste tracée une seule fois. 3. Un lot vide ne crée aucune trace. 4. Sur une autre sélection éligible, « Traité » reste tracé comme traitement sans MailRead supplémentaire.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-590.md.

Empreinte BugHunter 92e70f95495dc775e86b86fad4b64b68ada11b4361fea523239efa72480d5c66
