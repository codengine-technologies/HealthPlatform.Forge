# task-617 — [BUG] Hors ligne, « Aujourd’hui » omet un courrier envoyé la veille

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-9c9e37c7aa567bf1 (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Au cabinet, vous consultez votre boîte hors ligne après synchronisation. Un courrier envoyé hier est arrivé après minuit.

### Le problème

Il manque dans la liste du jour.

### Le risque pour vous

Vous pourriez croire qu’un seul courrier est arrivé ce matin.

### Le comportement attendu

La liste du jour devrait réunir les courriers reçus à 00 h 05 et à 08 h 01.

### Comment vérifier la correction

1. Demandez à l’équipe de test de simuler une boîte synchronisée avec trois courriers fictifs, en heure de Paris.
2. Prévoyez deux envois hier à 23 h 55, reçus à 23 h 56 et à 00 h 05, puis un envoi ce matin à 08 h 00, reçu à 08 h 01.
3. Avec l’équipe, vérifiez hors ligne que la réception contient les trois courriers et que seuls ceux du matin figurent parmi les arrivées du jour.

### Niveau de preuve

L’essai a retrouvé le courrier de 00 h 05 dans la réception. Seul celui de 08 h 01 figurait dans la liste du jour. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-9c9e37c7aa567bf1).

## Titre
[BUG] Hors ligne, « Aujourd’hui » omet un courrier envoyé la veille

## Sévérité
MINOR — Fréquence : rare. Il faut qu’un délai de livraison reporte au lendemain, à Paris, l’arrivée d’un courrier envoyé avant minuit et que le titulaire consulte sa boîte hors ligne le jour de l’arrivée, après synchronisation.
Écran : non vérifié.
Dans l’essai hors ligne, le contrôleur renvoie le courrier de 00 h 05 dans la réception complète. Seul celui de 08 h 01 figure dans la liste du jour. Le titulaire pourrait sous-estimer les arrivées du matin. Aucune perte de courrier n’est établie.

## Fonctionnalité concernée
Tableau de bord du titulaire, compteur « Aujourd’hui » de la rubrique « Messagerie » hors ligne. (api-mail)

## Description du problème
Un délai de livraison fait passer minuit à Paris entre l’envoi et l’arrivée. Le titulaire consulte les courriers synchronisés hors ligne le lendemain de l’envoi.

La réception contient le courrier de 00 h 05. La liste du jour ne renvoie que celui de 08 h 01, soit un courrier sur les deux reçus.

## Impact utilisateur et métier
Fréquence : rare. Il faut qu’un délai de livraison reporte au lendemain, à Paris, l’arrivée d’un courrier envoyé avant minuit et que le titulaire consulte sa boîte hors ligne le jour de l’arrivée, après synchronisation.
Écran : non vérifié.
Dans l’essai hors ligne, le contrôleur renvoie le courrier de 00 h 05 dans la réception complète. Seul celui de 08 h 01 figure dans la liste du jour. Le titulaire pourrait sous-estimer les arrivées du matin. Aucune perte de courrier n’est établie.

## Prérequis de reproduction
Avec l’équipe de test, utiliser une boîte fictive de titulaire autorisée en lecture hors ligne. Simuler le dossier de réception INBOX déjà synchronisé, avec trois courriers seulement, leurs dates d’envoi et d’arrivée renseignées et l’horloge fixée au 16 décembre 2026 à 09 h 00, heure de Paris. L’équipe doit pouvoir relever les identifiants des courriers dans les deux réponses du contrôleur.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. En heure de Paris, préparer les courriers 1 et 2 envoyés le 15 décembre à 23 h 55. Fixer l’arrivée du premier au 15 à 23 h 56 et celle du deuxième au 16 à 00 h 05. Préparer le courrier 3 envoyé le 16 à 08 h 00 et reçu à 08 h 01.
2. En mode hors ligne, faire relever par l’équipe de test les identifiants de la réception complète renvoyés par GetFolderAsync pour INBOX. Vérifier la présence du courrier 2.
3. Sans changer le dossier, le mode ni l’heure, faire relever les identifiants renvoyés par GetFolderTodayAsync. Comparer cette liste aux arrivées du 16 décembre, indépendamment de l’heure d’envoi.

## Résultat observé
La réception contient le courrier de 00 h 05. La liste du jour ne renvoie que celui de 08 h 01, soit un courrier sur les deux reçus.

## Résultat attendu
La liste du jour contient les courriers 2 et 3 uniquement. « Aujourd’hui » devrait indiquer 2 et « Total » 3.

## Critères d'acceptation
Le courrier reçu à 00 h 05 est inclus. Celui de 23 h 56 est exclu. Celui de 08 h 01 reste inclus. La réception complète conserve les trois courriers.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterCompteurReceptionDuJourTests.HorsLigneLeCompteurInclutLeCourrierEnvoyeHierEtRecuCeMatin dans tests/mss.mail.api.tests/BugHunterCompteurReceptionDuJourTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterCompteurReceptionDuJourTests.cs b/tests/mss.mail.api.tests/BugHunterCompteurReceptionDuJourTests.cs
new file mode 100644
index 00000000..c599100e
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterCompteurReceptionDuJourTests.cs
@@ -0,0 +1,88 @@
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterCompteurReceptionDuJourTests
+{
+    private sealed class Horloge : TimeProvider
+    {
+        public override DateTimeOffset GetUtcNow() => new(2026, 12, 16, 8, 0, 0, TimeSpan.Zero);
+    }
+
+    [Fact]
+    public async Task HorsLigneLeCompteurInclutLeCourrierEnvoyeHierEtRecuCeMatin()
+    {
+        const string dossier = "INBOX";
+        var ct = TestContext.Current.CancellationToken;
+        var horloge = new Horloge();
+        // Comme en base, dates UTC sans indication de fuseau. À Paris, le second passe de 23 h 55 à 00 h 05.
+        var envoi = new DateTime(2026, 12, 15, 22, 55, 0, DateTimeKind.Unspecified);
+        var matin = new DateTime(2026, 12, 16, 7, 0, 0, DateTimeKind.Unspecified);
+        var messages = new Dictionary<uint, MailDto>
+        {
+            [1] = new() { FolderPath = dossier, Uid = 1, SentDate = envoi, ArrivalDate = envoi.AddMinutes(1) },
+            [2] = new() { FolderPath = dossier, Uid = 2, SentDate = envoi, ArrivalDate = envoi.AddMinutes(10) },
+            [3] = new() { FolderPath = dossier, Uid = 3, SentDate = matin, ArrivalDate = matin.AddMinutes(1) }
+        };
+        var dossiers = Substitute.For<IFolderRepository>();
+        dossiers.GetFolderByPathAsync(dossier).Returns(new MailFolder
+        {
+            Path = dossier, Name = dossier, TotalCount = 3, UnreadCount = 3, UidNext = 4
+        });
+        var courriers = Substitute.For<IMailRepository>();
+        courriers.GetExistingUidsAsync(dossier).Returns(messages.Keys.ToHashSet());
+        courriers.GetMailsByUidsAsync(dossier, Arg.Any<IEnumerable<uint>>(), MailBuildType.Header, Arg.Any<bool>())
+            .Returns(appel => appel.Arg<IEnumerable<uint>>().ToDictionary(uid => uid, uid => messages[uid]));
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(false);
+        mode.IsOfflineMode.Returns(true);
+        mode.CurrentMode.Returns(ConnectionMode.Offline);
+        var imap = Substitute.For<IImapService>();
+        var indicateurs = Substitute.For<IEmailFlagService>();
+        var fabrique = new MailDataProviderFactory(
+            mode,
+            new OnlineMailDataProvider(imap, courriers, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, courriers, NullLogger<OfflineMailDataProvider>.Instance, horloge),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var controleur = new MailController(
+            NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), indicateurs),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            Substitute.For<IResilientCacheService>(), Substitute.For<IFeatureFlagService>(), mode,
+            Substitute.For<IPendingActionService>(), fabrique, Substitute.For<IMdnService>(), indicateurs,
+            Substitute.For<IImapFolderService>(), Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), Substitute.For<IAuditService>(), courriers, new UserContextInfo())
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() }
+        };
+
+        var jour = PractitionerDay.DateOf(horloge.GetUtcNow());
+        Assert.Equal(jour.AddDays(-1), PractitionerDay.DateOfStored(messages[2].SentDate!.Value));
+        Assert.Equal(jour, PractitionerDay.DateOfStored(messages[2].ArrivalDate!.Value));
+        var reception = await controleur.GetFolderAsync(dossier, ct);
+        var okReception = Assert.IsType<OkObjectResult>(reception);
+        var boite = Assert.IsType<FolderDto>(okReception.Value);
+        Assert.Contains(2u, boite.Uids);
+
+        var reponse = await controleur.GetFolderTodayAsync(dossier, ct);
+        var ok = Assert.IsType<OkObjectResult>(reponse);
+        var duJour = Assert.IsType<FolderDto>(ok.Value);
+        Assert.DoesNotContain(1u, duJour.Uids);
+        Assert.Contains(3u, duJour.Uids);
+        Assert.Contains(2u, duJour.Uids);
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterCompteurReceptionDuJourTests.HorsLigneLeCompteurInclutLeCourrierEnvoyeHierEtRecuCeMatin`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Assert.Contains() Failure: Item not found in collection
Collection: [3]
Not found:  2 ».

## Analyse technique
GET /api/v1/mail/folders/INBOX/emails/today aboutit à MailController.GetFolderTodayAsync (src/Api/Controllers/V1/MailController.cs:388-405). MailDataProviderFactory.Provider choisit la lecture hors ligne. EmailBuildingService.MapHeaderFields (src/Application/Services/Implementation/EmailBuildingService.cs:168-171) distingue la date annoncée de l’arrivée IMAP. MailRepository (src/Infrastructure/Repositories/MailDb/MailRepository.cs:247-249,1732-1776,2777-2778) enregistre et restitue les deux. OfflineMailDataProvider.cs:232-241,253-254 filtre sur l’envoi seul. La conversion en jour de Paris réussit pour les deux dates. Le test appelle les actions du contrôleur avec fabrique et fournisseur réels, horloge fixe, mode et dépôts simulés. L’accès du titulaire est un prérequis. Ni le filtrage HTTP, ni la persistance, ni la lecture en ligne, ni les écrans ne sont exercés. Le même prédicat intervient pour les non-lus du jour à la ligne 277, effet non testé.

Contrat vérifié dans api-mail, src/Application/Services/Interfaces/IMailDataProvider.cs:51-53, GetFolderTodayAsync (messages reçus aujourd’hui). src/Application/Services/Implementation/OnlineMailDataProvider.cs:282-285 et ImapService.cs:1370-1381,1416-1425, ScanTodayIntoAsync (jour de réception). dtos-mss, MailDto.cs:35-43 distingue envoi et arrivée. Invariant — Si la date de réception est connue, tout courrier synchronisé arrivé dans la journée de Paris doit compter dans « Aujourd’hui », même si l’envoi date de la veille.

## Pistes de correction
Comparer les résultats des deux modes sur les mêmes arrivées. Conserver comme témoin un ancien courrier sans date de réception connue.

## Recette après correction
Après correction, vérifier hors ligne que la réception complète contient exactement les courriers 1, 2 et 3 et que la liste du jour contient exactement les courriers 2 et 3, chacun une fois, quel que soit l’ordre. Pour la comparaison en ligne, contrôler séparément les mêmes listes sur les mêmes arrivées fictives. Pour les anciens courriers sans date d’arrivée, reprendre hors ligne le cas de OfflineMailDataProviderTests.cs, lignes 266 à 302. Le 15 juillet 2026 à 00 h 35 à Paris, seul le courrier envoyé à 00 h 30 doit figurer dans la liste du jour. Celui envoyé la veille à 23 h 30 doit en être absent. Aucun contrôle ne dépend de l’affichage.

## Traçabilité
Finding BH-9c9e37c7aa567bf1, investigation 8f8a508d2dd64aaeb20297f694af9a43, unité 0a3b2dae7673f13b5e189c6a0b53128c576cf56d707741371a7d560de3e5c125, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/8f8a508d2dd64aaeb20297f694af9a43.json, state/proofs/3dc62adc9ebc4960bc38c163df7cf6bb.json.

## Objectif
La liste du jour contient les courriers 2 et 3 uniquement. « Aujourd’hui » devrait indiquer 2 et « Total » 3.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterCompteurReceptionDuJourTests.HorsLigneLeCompteurInclutLeCourrierEnvoyeHierEtRecuCeMatin, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterCompteurReceptionDuJourTests.HorsLigneLeCompteurInclutLeCourrierEnvoyeHierEtRecuCeMatin

Avec l’équipe de test, utiliser une boîte fictive de titulaire autorisée en lecture hors ligne. Simuler le dossier de réception INBOX déjà synchronisé, avec trois courriers seulement, leurs dates d’envoi et d’arrivée renseignées et l’horloge fixée au 16 décembre 2026 à 09 h 00, heure de Paris. L’équipe doit pouvoir relever les identifiants des courriers dans les deux réponses du contrôleur.

1. En heure de Paris, préparer les courriers 1 et 2 envoyés le 15 décembre à 23 h 55. Fixer l’arrivée du premier au 15 à 23 h 56 et celle du deuxième au 16 à 00 h 05. Préparer le courrier 3 envoyé le 16 à 08 h 00 et reçu à 08 h 01.
2. En mode hors ligne, faire relever par l’équipe de test les identifiants de la réception complète renvoyés par GetFolderAsync pour INBOX. Vérifier la présence du courrier 2.
3. Sans changer le dossier, le mode ni l’heure, faire relever les identifiants renvoyés par GetFolderTodayAsync. Comparer cette liste aux arrivées du 16 décembre, indépendamment de l’heure d’envoi.

Après correction, vérifier hors ligne que la réception complète contient exactement les courriers 1, 2 et 3 et que la liste du jour contient exactement les courriers 2 et 3, chacun une fois, quel que soit l’ordre. Pour la comparaison en ligne, contrôler séparément les mêmes listes sur les mêmes arrivées fictives. Pour les anciens courriers sans date d’arrivée, reprendre hors ligne le cas de OfflineMailDataProviderTests.cs, lignes 266 à 302. Le 15 juillet 2026 à 00 h 35 à Paris, seul le courrier envoyé à 00 h 30 doit figurer dans la liste du jour. Celui envoyé la veille à 23 h 30 doit en être absent. Aucun contrôle ne dépend de l’affichage.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-617.md.

Empreinte BugHunter 9c9e37c7aa567bf1810beca8da8a6487897ef1b8016cee35c9322fa11482ff45
