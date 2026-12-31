# task-640 — [BUG] Après une restauration, « Aujourd’hui » omet le courrier du matin

**Repos**: api-mail
**Correctif léger**: décision humaine du 2026-12-31 (`/correctif`)
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-849a97861f0f3fd4 (P2)
**Contre-analyse**: élargie — 2026-12-31 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous avez reçu un courrier ce matin. Vous récupérez celui d’hier, mis par erreur dans la Corbeille depuis un autre poste.

### Le problème

S’il revient en dernier avec sa date d’hier, la sélection du jour peut être vide malgré les deux courriers en réception.

### Le risque pour vous

Vous pourriez croire que rien n’est arrivé ce matin.

### Le comportement attendu

« Aujourd’hui » devrait toujours compter le seul courrier du matin.

### Comment vérifier la correction

1. Demandez à l’équipe de test deux courriers fictifs lus, un d’hier et un de ce matin.
2. Vérifiez ensemble que seul celui du matin compte aujourd’hui.
3. Depuis l’autre poste, placez celui d’hier dans la Corbeille.
4. Remettez-le en réception et faites confirmer qu’il revient en dernier, toujours daté d’hier.
5. Vérifiez les deux courriers en réception.
6. Faites relire la sélection du jour et vérifiez qu’elle contient, comme au départ, le seul courrier du matin.

### Niveau de preuve

Dans l’essai simulé, la réception contenait les deux courriers et la sélection du jour était vide. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-849a97861f0f3fd4).

## Contre-analyse (2026-12-31)

- **Q1, déclencheur** : un message ancien remis en réception après l'arrivée du courrier du jour. Aucun autre logiciel n'est
  nécessaire : un déplacement vers la réception depuis notre application passe par MOVE ou COPY (`ImapMoveHelper.cs`), qui donne
  un nouvel UID en tête et garde la date de réception (RFC 3501 § 6.4.7, déjà constaté : `conventions/csharp.md`,
  `repere-imap-par-uidnext`). Bases de développement : sur 6 réceptions datées, 2 portent 3 messages rangés après un message
  d'un jour plus récent (21 messages chacune ; ces deux bases peuvent être des boîtes de test). Fréquence : **occasionnel**.
- **Q2, écran** : le nombre « aujourd'hui » est faux sur le web (`mail-widget.component.ts:91-99`), le mobile
  (`messaging-counters-widget.component.ts:77-85`) et Blazor : chacun affiche `uids.length`. Les résumés des non-lus du jour
  (`mail-notification-widget.component.ts:87`, `today-unread-summary-widget.component.ts:66`) lisent la route jumelle, touchée
  aussi. Aucun message perdu, la liste de réception est juste. Gravité **mineur**.
- **Q3, voisins** : « non lus du jour » partage la même lecture (`ScanTodayIntoAsync`) et entre dans la task.
  `ImapFolderService.GetFolderTodayAsync` cherche par date, donc sans ce défaut, et aucune route ne l'appelle. Le calcul hors
  ligne ne dépend pas de l'ordre.
- **Q4, chemin sensible** : ne pas revenir à `SEARCH SINCE` (282 s sur 6 563 messages, tableau de bord bloqué, 2026-09-22).
  La lecture reste bornée.
- **Q5, preuve** : test sur serveur simulé. Le test de non-régression passe par la route et un vrai serveur IMAP.

Issue de la matrice : **task**. Verdict : **élargie** (non-lus du jour, déplacement depuis notre application).

**Règle d'arrêt retenue** : la lecture s'arrête sur un paquet entier (64 messages, puis 128…) sans message du jour.
**Limite assumée** : si 64 messages anciens ou plus sont remis d'un coup au-dessus du courrier du jour, celui-ci peut encore
manquer au compteur. L'écarter imposerait de lire toute la boîte.

## Titre
[BUG] Après une restauration, « Aujourd’hui » omet le courrier du matin

## Sévérité
MINOR — Fréquence : occasionnel — un courrier mis par erreur dans la Corbeille depuis un autre poste peut être remis en réception après l’arrivée de nouveaux messages. Le cas suppose que le serveur le place en dernier en conservant sa date d’arrivée.
Écran : non vérifié. Le geste et le calcul du compteur sur mobile restent à vérifier.
Dans l’essai initial, la sélection en ligne passe d’un courrier à aucun alors que la réception contient toujours le courrier du matin et celui de la veille. Aucune perte de courrier observée. Le médecin pourrait croire qu’il n’a rien reçu ce matin s’il se fie à cette sélection.

## Fonctionnalité concernée
Tableau de bord, compteur « Aujourd’hui » de la boîte de réception en ligne (api-mail)

## Description du problème
Un message de la veille est déplacé dans la Corbeille depuis un autre logiciel, puis restauré après la réception du courrier du matin. Le serveur lui donne le dernier numéro de la réception en conservant sa date de la veille. Le tableau de bord relit alors la sélection du jour.

Dans l’essai, la réception contient les numéros 9 et 8. La sélection du jour est vide alors que le numéro 8, reçu ce matin, y figurait avant la restauration simulée.

## Impact utilisateur et métier
Fréquence : occasionnel — un courrier mis par erreur dans la Corbeille depuis un autre poste peut être remis en réception après l’arrivée de nouveaux messages. Le cas suppose que le serveur le place en dernier en conservant sa date d’arrivée.
Écran : non vérifié. Le geste et le calcul du compteur sur mobile restent à vérifier.
Dans l’essai initial, la sélection en ligne passe d’un courrier à aucun alors que la réception contient toujours le courrier du matin et celui de la veille. Aucune perte de courrier observée. Le médecin pourrait croire qu’il n’a rien reçu ce matin s’il se fie à cette sélection.

## Prérequis de reproduction
Avec l’équipe de test, préparer une boîte fictive en ligne. Utiliser uniquement la racine INBOX, sans autre arrivée et sans réutiliser de réponse en cache. Fixer l’horloge au 27 décembre 2026 à midi, heure de Paris. Préparer deux courriers lus, le 7 reçu le 26 à midi et le 8 reçu le 27 à 9 h. Prévoir un retour simulé en dernière position avec conservation de la date de réception.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Avec l’équipe de test, relever séparément les identifiants de la réception complète et ceux de la sélection « Aujourd’hui » en ligne. Vérifier la présence de 8 et 7 en réception et noter le résultat initial du jour, 8 seul.
2. Simuler le retrait du 7 vers la Corbeille depuis un autre poste. Relire les deux listes et vérifier que chacune contient seulement 8.
3. Simuler le retour du courrier de la veille dans INBOX sous le numéro 9. Vérifier qu’il vient après 8 dans l’ordre du dossier et garde sa date du 26. Le 8 conserve sa date du 27.
4. Vérifier que la réception complète renvoie 9 et 8. Demander une nouvelle lecture du jour, puis relire la réception complète et y retrouver 9 et 8.
5. Comparer la nouvelle sélection du jour à celle de l’étape 1. Elle doit contenir exactement le même courrier, le 8, une seule fois.

## Résultat observé
Dans l’essai, la réception contient les numéros 9 et 8. La sélection du jour est vide alors que le numéro 8, reçu ce matin, y figurait avant la restauration simulée.

## Résultat attendu
« Aujourd’hui » doit rester à 1. La sélection du jour contient uniquement le courrier de ce matin, la réception complète contient les deux courriers.

## Critères d'acceptation
La réception complète renvoie successivement [8, 7], [8], puis [9, 8] avant et après la dernière lecture du jour. La sélection du jour renvoie [8] aux trois étapes. Après le retour, le total du dossier vaut 2 et la sélection contient un seul élément, le 8. Les numéros 7 et 9 en sont absents. « Non lus du jour » suit la même règle. Une grande boîte sans courrier du jour se lit toujours en un seul paquet, sans recherche par date.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterReceptionApresRestaurationTests.AujourdhuiConserveLeCourrierDuMatinApresRestaurationDeCeluiDHier dans tests/mss.mail.api.tests/BugHunterReceptionApresRestaurationTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterReceptionApresRestaurationTests.cs b/tests/mss.mail.api.tests/BugHunterReceptionApresRestaurationTests.cs
new file mode 100644
index 00000000..27a59095
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterReceptionApresRestaurationTests.cs
@@ -0,0 +1,148 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Search;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterReceptionApresRestaurationTests
+{
+    [Fact]
+    public async Task AujourdhuiConserveLeCourrierDuMatinApresRestaurationDeCeluiDHier()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var midi = new DateTimeOffset(2026, 12, 27, 11, 0, 0, TimeSpan.Zero);
+        var matin = midi.AddHours(-3);
+        var hier = midi.AddDays(-1);
+        var dossier = Substitute.For<IMailFolder>();
+        dossier.CanOpen.Returns(true);
+        dossier.Name.Returns("INBOX");
+        dossier.FullName.Returns("INBOX");
+        IList<IMessageSummary> messages = [Resume(0, 7, hier), Resume(1, 8, matin)];
+        dossier.Count.Returns(_ => messages.Count);
+        dossier.UidNext.Returns(_ => new UniqueId(messages.Last().UniqueId.Id + 1));
+        dossier.SearchAsync(SearchQuery.All, Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromResult<IList<UniqueId>>(messages.Select(m => m.UniqueId).ToList()));
+        dossier.FetchAsync(Arg.Any<int>(), Arg.Any<int>(), Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                var debut = c.ArgAt<int>(0);
+                var fin = c.ArgAt<int>(1);
+                return Task.FromResult<IList<IMessageSummary>>(messages
+                    .Where(m => m.Index >= debut && (fin < 0 || m.Index <= fin)).ToList());
+            });
+        var api = Controleur(dossier, new Horloge(midi));
+
+        var initial = Dossier(await api.GetFolderAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 8, 7 }, initial.Uids.ToArray());
+        var dateAncienne = messages[0].InternalDate;
+        Assert.Equal<DateTimeOffset?>(hier, dateAncienne);
+        Assert.Equal<DateTimeOffset?>(matin, messages[1].InternalDate);
+        var avant = Dossier(await api.GetFolderTodayAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 8 }, avant.Uids.ToArray());
+
+        // Un autre logiciel retire le courrier d'hier. Celui du matin reste seul.
+        messages = [Resume(0, 8, matin)];
+        var apresRetrait = Dossier(await api.GetFolderAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 8 }, apresRetrait.Uids.ToArray());
+
+        var jourSansRetour = Dossier(await api.GetFolderTodayAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 8 }, jourSansRetour.Uids.ToArray());
+
+        // Le serveur attribue un nouveau numéro au courrier restauré et conserve sa date.
+        messages = [Resume(0, 8, matin), Resume(1, 9, hier)];
+        Assert.Equal(0, messages[0].Index);
+        Assert.Equal(8u, messages[0].UniqueId.Id);
+        Assert.Equal<DateTimeOffset?>(matin, messages[0].InternalDate);
+        Assert.Equal(1, messages[1].Index);
+        Assert.Equal(9u, messages[1].UniqueId.Id);
+        Assert.Equal(dateAncienne, messages[1].InternalDate);
+        var reception = Dossier(await api.GetFolderAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 9, 8 }, reception.Uids.ToArray());
+
+        dossier.ClearReceivedCalls();
+        var duJour = Dossier(await api.GetFolderTodayAsync("INBOX", ct));
+        await dossier.Received().FetchAsync(
+            Arg.Any<int>(), Arg.Any<int>(), Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>());
+        Assert.Equal(2, duJour.Count);
+        Assert.Equal(reception.UidNext, duJour.UidNext);
+        var receptionRelue = Dossier(await api.GetFolderAsync("INBOX", ct));
+        Assert.Equal(new uint[] { 9, 8 }, receptionRelue.Uids.ToArray());
+        Assert.DoesNotContain(7u, duJour.Uids);
+        Assert.DoesNotContain(9u, duJour.Uids);
+        Assert.Equal(new uint[] { 8 }, duJour.Uids.ToArray());
+    }
+
+    private static FolderDto Dossier(IActionResult resultat)
+    {
+        var ok = Assert.IsType<OkObjectResult>(resultat);
+        var dossier = Assert.IsType<FolderDto>(ok.Value);
+        Assert.Equal("INBOX", dossier.Path);
+        return dossier;
+    }
+
+    private static IMessageSummary Resume(int index, uint uid, DateTimeOffset arrivee)
+    {
+        var resume = Substitute.For<IMessageSummary>();
+        resume.Index.Returns(index);
+        resume.UniqueId.Returns(new UniqueId(uid));
+        resume.InternalDate.Returns(arrivee);
+        resume.Flags.Returns(MessageFlags.Seen);
+        return resume;
+    }
+
+    private sealed class Horloge(DateTimeOffset instant) : TimeProvider
+    {
+        public override DateTimeOffset GetUtcNow() => instant;
+    }
+
+    private static MailController Controleur(IMailFolder dossier, TimeProvider horloge)
+    {
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", IsOnlineMode = true };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var sessions = Substitute.For<IMailClientSessionManager>();
+        sessions.AcquireLockAsync(contexte, Arg.Any<string>(), Arg.Any<ILogger>(), Arg.Any<CancellationToken>(),
+                Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(c => ImapLockScope.AcquireAsync(sessions, contexte, c.ArgAt<string>(1),
+                c.Arg<ILogger>(), c.Arg<CancellationToken>()));
+        var connexion = Substitute.For<IImapConnectionService>();
+        var client = Substitute.For<IImapClientWrapper>();
+        client.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(dossier);
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        // Lectures à froid pour isoler le filtrage des résumés fournis par le serveur.
+        var cache = Substitute.For<IResilientCacheService>();
+        var depot = Substitute.For<IMailRepository>();
+        depot.GetExistingUidsAsync("INBOX").Returns(new HashSet<uint>());
+        var dossiers = Substitute.For<IFolderRepository>();
+        var audit = Substitute.For<IAuditService>();
+        var flags = Substitute.For<IEmailFlagService>();
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), dossiers, connexion, Substitute.For<IIheXdmProcessingService>(),
+            Substitute.For<IEmailBuildingService>(), audit, Substitute.For<IHtmlBodySanitizer>(), timeProvider: horloge);
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        return new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), flags, Substitute.For<IImapFolderService>(),
+            Substitute.For<IDraftCacheRepository>(), Substitute.For<IMailCancellationService>(), audit, depot, contexte);
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterReceptionApresRestaurationTests.AujourdhuiConserveLeCourrierDuMatinApresRestaurationDeCeluiDHier`

Avant correction, deux échecs attendus et observés sur 5569b90d3bbbef8f5dba5bb025b5b556c33ac2d4. Assertion relevée « Assert.Equal() Failure: Collections differ
           ↓ (pos 0)
Expected: [8]
Actual:   [] ».

## Analyse technique
Dans src/Api/Controllers/V1/MailController.cs:41-44,315-349,387-406, GetFolderAsync et GetFolderTodayAsync correspondent à /api/v1/mail/folders/INBOX et à /api/v1/mail/folders/INBOX/emails/today. Le test appelle directement les deux actions, sans transport HTTP ni filtres. Dans src/Application/Services/Implementation, MailDataProviderFactory.cs:15-23 choisit OnlineMailDataProvider.cs:37-40,282-285. ImapService.cs:590,871-878 lit la réception entière. Pour le jour, ReadTodayAsync et ReadTodayOnceAsync appellent ScanTodayIntoAsync à cache froid (1101-1107,1265-1280,1330-1350). Le parcours par position décroissante s’arrête au 9 daté de la veille avant d’examiner le 8 du même lot (1400-1426). L’horloge est fixe. Le serveur, le dépôt et le cache sont simulés. Le test renforcé vérifie aussi le jour sans retour, les dates et positions, la demande de résumés et la réception après filtrage. ImapFolderService.cs:641-676 prévoit un nouveau numéro lors d’un déplacement. Le test fournit les états successifs du dossier sans effectuer de déplacement. La conservation de la date est une hypothèse. Dans e2e/scenarios.yml:494-510,774-783, E2E-MAIL-006 traite une suppression depuis Envoyés et E2E-DASH-001 la présence des cartes. Les sources mobiles sont absentes. Le geste de restauration et l’affichage restent non vérifiés.

Contrat vérifié dans Dans api-mail, src/Application/Services/Interfaces/IImapService.cs:34-37 définit les courriers reçus aujourd’hui. Dans src/Application/Services/Implementation/ImapService.cs:905-914,1101-1107,1381-1426, Count porte le total du dossier et Uids la sélection par date de réception, courriers lus compris. src/Application/Helpers/PractitionerDay.cs:81-82,97-98 fixe la journée de Paris. tests/mss.mail.application.tests/Services/Imap/ImapServiceTests.cs:1671-1695 vérifie les identifiants retenus sur des dates ordonnées. docs/aide/tableau-de-bord.md:18-25 distingue les messages du jour, les non-lus et le total. docs/aide/messages-supprimer-restaurer.md:29-32 décrit le retour en réception. Ces aides ne prouvent aucun calcul côté mobile. Invariant — Tout courrier encore dans la réception et reçu dans la journée de Paris doit figurer une fois dans la sélection du jour, même si un courrier plus ancien occupe la dernière position.

## Pistes de correction
Vérifier la date de chaque courrier pertinent sans supposer que les dates suivent les positions du dossier. Conserver le calcul à l’heure de Paris et contrôler aussi le cas où le courrier restauré se trouve à la limite d’un lot.

## Recette après correction
Sur la boîte fictive, comparer les identifiants du jour avant le retrait, après le retrait et après le retour. Le résultat doit rester [8], y compris lors d’une nouvelle lecture sans cache. La réception conserve les deux courriers distincts après le retour. En non-régression, vérifier une sélection vide avec seulement des courriers de la veille, puis exactement les deux courriers du jour, chacun une fois, lorsqu’un ancien les sépare.

## Traçabilité
Finding BH-849a97861f0f3fd4, investigation 1d0185bacc224d2c996d666b1085137c, unité 0c64c22e76b6514c5a3d41393658da2e829874a672896d4905627515186cdbfd, détection 2026-12-27.
Versions {"api-mail": "5569b90d3bbbef8f5dba5bb025b5b556c33ac2d4", "client-angular": "4d5f549f407a511b85007b8a57eb43fbba33347c", "client-mobile": "25fc8c7bc4a59670cadac9a0abcafbf4a9fce265", "dtos-mss": "5d39b2ab5db264f957822782ae2b628eb2f077c8"}. Diff et sorties des deux essais dans state/proofs/1d0185bacc224d2c996d666b1085137c.json, state/proofs/b754c55bd6d642bc910c1604c019d899.json.

## Objectif
« Aujourd’hui » doit rester à 1. La sélection du jour contient uniquement le courrier de ce matin, la réception complète contient les deux courriers.

## Definition of Done
- [x] Preuve BugHunter jouée : rouge avant (`Expected: [8]`, `Actual: []`), verte après. Non versée au dépôt : le test d'intégration couvre le cas, sous un nom qui dit le comportement.
- [x] Branches modifiées couvertes par tests unitaires. Build et suite complète verts.
- [x] Intégration sur les deux routes (`emails/today`, `emails/unread/today`), vues rouges puis vertes. Échec : `ReadingTodaysMails_WhenTheMailServerCutsTheSession_Returns503MailServerUnavailable`, existant, vert.
- [x] Aucun parcours médecin créé ni modifié : scénario E2E sans objet.
- [x] Critères vérifiés et prévention consignée (`conventions/csharp.md`, `repere-imap-par-uidnext`).

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.api.tests.BugHunterReceptionApresRestaurationTests.AujourdhuiConserveLeCourrierDuMatinApresRestaurationDeCeluiDHier'

Avec l’équipe de test, préparer une boîte fictive en ligne. Utiliser uniquement la racine INBOX, sans autre arrivée et sans réutiliser de réponse en cache. Fixer l’horloge au 27 décembre 2026 à midi, heure de Paris. Préparer deux courriers lus, le 7 reçu le 26 à midi et le 8 reçu le 27 à 9 h. Prévoir un retour simulé en dernière position avec conservation de la date de réception.

1. Avec l’équipe de test, relever séparément les identifiants de la réception complète et ceux de la sélection « Aujourd’hui » en ligne. Vérifier la présence de 8 et 7 en réception et noter le résultat initial du jour, 8 seul.
2. Simuler le retrait du 7 vers la Corbeille depuis un autre poste. Relire les deux listes et vérifier que chacune contient seulement 8.
3. Simuler le retour du courrier de la veille dans INBOX sous le numéro 9. Vérifier qu’il vient après 8 dans l’ordre du dossier et garde sa date du 26. Le 8 conserve sa date du 27.
4. Vérifier que la réception complète renvoie 9 et 8. Demander une nouvelle lecture du jour, puis relire la réception complète et y retrouver 9 et 8.
5. Comparer la nouvelle sélection du jour à celle de l’étape 1. Elle doit contenir exactement le même courrier, le 8, une seule fois.

Sur la boîte fictive, comparer les identifiants du jour avant le retrait, après le retrait et après le retour. Le résultat doit rester [8], y compris lors d’une nouvelle lecture sans cache. La réception conserve les deux courriers distincts après le retour. En non-régression, vérifier une sélection vide avec seulement des courriers de la veille, puis exactement les deux courriers du jour, chacun une fois, lorsqu’un ancien les sépare.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-640.md.

Empreinte BugHunter 849a97861f0f3fd41c87199122a48f0e1c22b2a403066f2e7cb20be6b6de41f6

## Branches
> **Pré-flight** : bascule de `api-mail`, `client-mobile`, `dtos-mss` et `client-angular`, restés sur la branche de task-638 (done-), vers leur branche d'intégration.
- `api-mail` (pushed) : fix/hpf-task-640-bug-apres-une-restauration-aujourd-hui

## Develop log

- **Conventions lues** : `conventions/csharp.md`, règles d'api-mail — entrées appliquées : `repere-imap-par-uidnext`, `premisse-de-test-integration`, `boite-de-test-partagee`, `S138`, `xUnit1051`, `mutation-restauree-sans-date`.
- **Consommateurs** (même contrat, `contract_impact.py check` : aucun impact) :
  - client-angular tuile Messages : « aujourd'hui » à 0 → nombre juste — inchangé
  - client-angular résumés des non-lus du jour : messages manquants → présents — inchangé
  - client-mobile compteurs de messagerie : « aujourd'hui » à 0 → nombre juste — inchangé
  - client-mobile résumés des non-lus du jour : messages manquants → présents — inchangé
  - client-blazor tuile Messages : « aujourd'hui » à 0 → nombre juste — inchangé
  - api-mcp : n'appelle pas ces routes
- **Aide** : sans objet (`aide.py check` : 0).
- **Correctif** : `ImapService.ScanTodayIntoAsync`, arrêt sur un paquet entier sans message du jour (`AddTodaysUids`).
- **Preuves rouges** (code d'avant) : `AnOldMessageMovedBackToTheInbox_DoesNotHideTheMailOfTheDay` ×2 (assertion finale, `Expected: [1]`, `Actual: []`) ; `GetFolderTodayAsync_OldMessagesPutBackAboveAndBetweenTodaysMail…`, `GetFolderNotSeenTodayAsync_AnOldMessagePutBackLast…`, `GetFolderTodayAsync_AnOldMessageAtTheEdgeOfAChunk…`.
- **Preuves par mutation** : arrêt décidé sur les non-lus → `…AChunkOfTodaysMailAlreadyRead…` seul rouge ; boucle sans arrêt → `…ALargeFolderWithoutMailToday…` seul rouge. Code restauré, tous verts.
- **Suite complète** : 8 093 unitaires, 1 942 d'intégration (18 ignorés, connus), jouée en lots parallèles.
- **Non joués** (correctif léger) : Sonar, étape mutation, e2e, revue par agent.

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/471 (awaiting-human-merge)

## Timings

*(généré par `tools/timing/report.sh --task task-640 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /correctif | ok | 14 min 14 s | 8 (56 s) | 20 (21 min 19 s) | — | api-mail 8B/20T |
| /contre-analyse | ok | 1 min 01 s | — | — | — | élargie, mineur, occasionnel |
| /merge | ok | 4 min 51 s | — | — | — | — |
| **Total cycle** | | **20 min 07 s** | **8 (56 s)** | **20 (21 min 19 s)** | **0 (0.0 s)** | |

## Merged

Mergée le 2026-12-31 par l'humain (`/merge task-640 --i-tested`). Nuit e2e du 2026-12-31 : verte.

- api-mail : `e81b534d075d25a7adf23b84285e27d676699497` (PR #471) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52954498766
