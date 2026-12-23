# task-597 — [BUG] Un déplacement groupé compte comme réussi un message déjà parti ailleurs

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-7f5ac197bd80231b (P2)
**Contre-analyse**: élargie — 2026-12-23 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous déplacez vers le dossier « Archive » deux courriers trouvés par une recherche. Au même moment, votre collègue range le premier ailleurs.

### Le problème

Le bilan peut annoncer deux déplacements réussis alors que votre action n’a déplacé que le second courrier.

### Le risque pour vous

Vous pourriez chercher en vain le premier dans « Archive » ou le croire traité.

### Le comportement attendu

Le bilan doit expliquer l’échec du premier déplacement. Seul le second courrier doit être marqué comme traité par votre action.

### Comment vérifier la correction

1. Sur deux postes, ouvrez la même boîte de test.
2. Sélectionnez deux courriers dans la recherche et choisissez « Déplacer » vers « Archive ».
3. Faites suspendre l’opération par l’équipe de test. Demandez à votre collègue de ranger le premier ailleurs.
4. À la reprise, comparez le bilan aux deux dossiers. Un seul courrier doit avoir rejoint « Archive ».

### Niveau de preuve

Le test a compté deux réussites pour un seul déplacement. Le statut final des courriers reste à contrôler. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, une seule cause (BugHunter BH-7f5ac197bd80231b) : un déplacement IMAP dont la correspondance UIDPLUS est partielle compte, trace et range tous les UID demandés. Périmètre élargi par la contre-analyse du 2026-12-23 aux trois routes qui partagent la cause : `POST api/v1/mail/bulk-actions` (bilan, geste, trace), `PUT …/emails/bulk/move` (geste et trace ; forme JSON inchangée) et `PUT …/emails/{uid}/move` (geste et trace ; 404 problem+json quand le message n'était plus dans le dossier).

## Contre-analyse (2026-12-23)

Relecture par Claude de la fiche BugHunter (`agents/contre-analyse.md`), sur `origin/develop` d'api-mail `a0d42a62`
(le défaut est toujours présent ; la preuve date de `ef4419c7`).

- **Q1 — Déclencheur.** Il faut qu'un message soit encore présent dans la base locale de la boîte, mais plus dans le
  dossier IMAP au moment du MOVE. Le contrôle de présence d'`ExecuteInFolderAsync`
  (`src/Application/Services/Implementation/BulkMailActionService.cs:91`) lit la base locale, pas le serveur.
  Quand le collègue déplace par l'application sur la même base (règle 14), la ligne locale est réindexée aussitôt
  (`TryRekeyMovedMailsAsync`) : il ne reste qu'une course de quelques millisecondes. Le cas réaliste est un
  **autre client IMAP** (webmail de l'opérateur, client lourd, autre poste hors application) qui range le message
  avant la synchronisation locale : la base garde alors `INBOX/7` jusqu'au prochain passage de synchronisation, et
  le MOVE groupé part avec un UID absent. Aucune base de dev interrogée : raisonnement sur le code et sur le
  contrat UIDPLUS (RFC 4315 : `COPYUID` ne liste que les messages réellement copiés ou déplacés).
  **Fréquence : occasionnel** (boîte partagée ou client IMAP tiers utilisé en parallèle).
- **Q2 — Effet à l'écran.** Recherche Angular (`libs/mss/src/features/mail/services/mail-search-bulk.service.ts:383-430`) :
  le bilan annonce « 2 messages déplacés » sans échec, puis la recherche est relancée. Le message absent reste
  affiché dans les résultats (sa ligne locale n'est pas réindexée) jusqu'à la synchronisation : le médecin voit un
  bilan contredit par la liste. Côté serveur, le geste « rangé » est posé sur le Message-ID du message absent
  (il sort de « À traiter » sans action réelle de la personne), et le journal d'audit porte un déplacement réussi
  qui n'a pas eu lieu, au nom du médecin (règle 14, imputation d'un acte non fait).
- **Q3 — Voisins de même cause.** La cause est dans `ImapFolderService.BulkMoveEmailsAsync`
  (`src/Application/Services/Implementation/ImapFolderService.cs:722-787`), qui trace en succès **tous** les UID
  demandés sans lire la `UniqueIdMap` rendue par le serveur, et dans les appelants qui posent le geste « rangé » sur
  tous les UID demandés (`PrepareMoveGestureAsync`). Trois routes partagent la cause :
  - `POST api/v1/mail/bulk-actions` (recherche Angular, la route de la fiche) ;
  - `PUT api/v1/mail/folders/{dossier}/emails/bulk/move` (`MailController.cs:2195-2228`), utilisée par la sélection
    multiple et le glisser-déposer de la liste Angular (`mail-list.component.ts:1303`, `:1526`) et par la sélection
    multiple mobile (`Client/Mobile/src/app/features/mail/services/mail-actions.service.ts:323`) : **plus fréquente
    que la recherche** ;
  - `PUT …/emails/{uid}/move` (`MailController.cs:2178`, `ImapFolderService.MoveEmailAsync:640-674`) : un message
    déjà parti donne un succès avec un UID 0, le geste et une trace de succès.
  La corbeille groupée (`ImapService.MoveEmailsToTrashAsync`) contrôle la présence sur le serveur avant le MOVE
  (`alreadyGone`) : hors périmètre, seule une course de quelques millisecondes y reste.
- **Q4 — Chemin sensible.** Trace d'audit (règle 14) : un UID non déplacé ne doit plus produire de trace de succès ;
  le dire par une trace `Success = false` avec motif, au nom de la personne. Concurrence IMAP : distinguer un
  serveur **sans UIDPLUS** (aucune correspondance : on ne sait pas, comportement actuel conservé, tout est compté
  déplacé) d'une correspondance UIDPLUS **explicite** (seuls ses UID sources sont déplacés). Contrat : la route
  `bulk/move` garde sa forme JSON (tableau des nouveaux UID) ; `{uid}/move` répond 404 problem+json « message
  introuvable » quand le serveur UIDPLUS n'a pas déplacé le message (le contrat existant d'un message absent ; les deux
  clients traitent déjà l'erreur de cette route). Aucun champ retiré, `contract_impact.py check` doit rester sans impact. Pas de migration.
- **Q5 — Test fourni.** Le Fact BugHunter assemble contrôleur et services sur des substituts (transport IMAP,
  dépôts, audit) : c'est une preuve, pas le test de non-régression. `/develop` le reprend comme preuve rouge, et
  écrit en plus un test d'intégration par route touchée (règle 1b), sur la vraie pile avec le serveur IMAP de test
  du fixture et un message retiré du dossier par un second client avant l'appel.

**Gravité** : mineur (bilan faux, geste et trace d'audit d'un acte non fait ; aucun courrier perdu).
**Fréquence** : occasionnel. **Issue de la matrice** : task. **Verdict** : élargie — périmètre étendu aux trois
routes de déplacement qui partagent la cause.

## Titre
[BUG] Un déplacement groupé compte comme réussi un message déjà parti ailleurs

## Sévérité
MINOR — L’essai démontre un bilan erroné et une demande de traitement et de trace de succès pour un message absent du résultat IMAP. Dans la recherche Angular, le médecin pourrait croire les deux messages rangés. Si cet état persistait, le premier message pourrait rester hors de « À traiter » au retour en Réception. Aucune perte de courrier ni attribution entre deux personnes n’a été observée.

## Fonctionnalité concernée
Déplacer les résultats d’une recherche de la Boîte de réception vers Archive et retrouver leur état au retour. (api-mail)

## Description du problème
La Réception contient localement les UID 7 et 8. Le 7 quitte le dossier sur un autre poste avant le MOVE. Le serveur simulé renvoie une correspondance UIDPLUS non vide limitée à 8 → 80.

Le contrôleur renvoie deux succès et aucun échec. Le service demande le traitement de m7 et m8 et transmet deux succès de déplacement à l’audit.

## Impact utilisateur et métier
L’essai démontre un bilan erroné et une demande de traitement et de trace de succès pour un message absent du résultat IMAP. Dans la recherche Angular, le médecin pourrait croire les deux messages rangés. Si cet état persistait, le premier message pourrait rester hors de « À traiter » au retour en Réception. Aucune perte de courrier ni attribution entre deux personnes n’a été observée.

## Prérequis de reproduction
Boîte de test avec Réception, Archive et Classement. Deux messages synthétiques suivis m7 et m8, sans état explicite, visibles dans « À traiter ». Pour la recette, prévoir un second poste et un serveur de test avec MOVE et UIDPLUS permettant de suspendre la commande. Le Fact utilise des substituts en mémoire.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la recherche de la messagerie web, sélectionner les deux résultats de la Réception, UID 7 et 8.
2. Choisir « Déplacer » vers Archive et suspendre le MOVE après la lecture locale des deux UID.
3. Depuis le second poste IMAP, déplacer le 7 dans Classement sans actualiser la liste du premier poste.
4. Reprendre le MOVE avec pour seule correspondance 8 → 80. Lire le bilan, les demandes de traitement et les traces.
5. Pour la recette complémentaire, ramener les messages en Réception depuis leurs dossiers respectifs et vérifier « À traiter ».

## Résultat observé
Le contrôleur renvoie deux succès et aucun échec. Le service demande le traitement de m7 et m8 et transmet deux succès de déplacement à l’audit.

## Résultat attendu
Le bilan compte un succès et mentionne INBOX/7 en échec avec un motif. Seul m8 reçoit le geste « rangé » et seul le déplacement de l’UID 8 est tracé comme réussi.

## Critères d'acceptation
Pour le lot partiel, Succeeded vaut 1, Failed contient uniquement INBOX/7 avec un motif, la liste des messages traités par rangement vaut [m8] et la liste des UID sources tracés en succès vaut [8]. Le témoin INBOX/9 déjà absent donne zéro succès et un échec not_found sans MOVE, traitement ni succès tracé. Sur `PUT …/emails/bulk/move` et `PUT …/emails/{uid}/move`, un UID absent de la correspondance UIDPLUS ne reçoit ni le geste « rangé » ni une trace de succès (une trace d'échec au nom de la personne à la place). `bulk/move` garde la forme JSON de sa réponse ; `{uid}/move` répond 404 problem+json. Sans UIDPLUS (aucune correspondance), le comportement actuel est conservé.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterArchivagePartielTests.SeulLeMessageDeplaceVersArchiveCompteCommeRange dans tests/mss.mail.api.tests/BugHunterArchivagePartielTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterArchivagePartielTests.cs b/tests/mss.mail.api.tests/BugHunterArchivagePartielTests.cs
new file mode 100644
index 00000000..2c597a20
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterArchivagePartielTests.cs
@@ -0,0 +1,144 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Net.Imap;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Time.Testing;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.application.Models;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterArchivagePartielTests
+{
+    [Fact]
+    public async Task SeulLeMessageDeplaceVersArchiveCompteCommeRange()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var personne = new UserContextInfo { Email = "dr.exemple@exemple.test", PersonFirstName = "Test" };
+        var depot = Substitute.For<IMailRepository>();
+        var suivi = Substitute.For<IMailHandlingRepository>();
+        var dossiers = Substitute.For<IFolderRepository>();
+        var indicateurs = Substitute.For<IEmailFlagService>();
+        var audit = Substitute.For<IAuditService>();
+        var locaux = new List<MailDto>
+        {
+            new() { FolderPath = "INBOX", Uid = 7, MessageId = "m7" },
+            new() { FolderPath = "INBOX", Uid = 8, MessageId = "m8" }
+        };
+        depot.GetMailsByUidsAsync("INBOX", Arg.Any<IEnumerable<uint>>(), MailBuildType.Header, Arg.Any<bool>())
+            .Returns(c => locaux.Where(m => m.FolderPath == "INBOX" && c.ArgAt<IEnumerable<uint>>(1).Contains(m.Uid))
+                .ToDictionary(m => m.Uid));
+        depot.RekeyMovedMailsAsync("INBOX", "Archive", Arg.Any<IReadOnlyList<MailUidRemap>>(), Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                var couples = c.ArgAt<IReadOnlyList<MailUidRemap>>(2);
+                foreach (var couple in couples)
+                {
+                    var mail = locaux.Single(m => m.FolderPath == "INBOX" && m.Uid == couple.OldUid);
+                    mail.FolderPath = "Archive";
+                    mail.Uid = (uint)couple.NewUid;
+                }
+                return couples.Count;
+            });
+
+        static HandlingTarget Cible(MailDto m) => new(m.FolderPath, m.Uid, m.MessageId, null, false);
+        suivi.GetTargetsAsync("INBOX", Arg.Any<IReadOnlyCollection<uint>>(), Arg.Any<CancellationToken>())
+            .Returns(c => (IReadOnlyList<HandlingTarget>)locaux
+                .Where(m => m.FolderPath == "INBOX" && c.ArgAt<IReadOnlyCollection<uint>>(1).Contains(m.Uid))
+                .Select(Cible).ToList());
+        suivi.GetTargetsByMessageIdsAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<CancellationToken>())
+            .Returns(c => (IReadOnlyList<HandlingTarget>)locaux
+                .Where(m => c.ArgAt<IReadOnlyCollection<string>>(0).Contains(m.MessageId)).Select(Cible).ToList());
+        suivi.GetKeysByMessageIdsAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<CancellationToken>())
+            .Returns(c => (IReadOnlyList<MailKeyDto>)locaux
+                .Where(m => c.ArgAt<IReadOnlyCollection<string>>(0).Contains(m.MessageId))
+                .Select(m => new MailKeyDto { FolderPath = m.FolderPath, Uid = m.Uid }).ToList());
+        suivi.GetViewsAsync(Arg.Any<IReadOnlyCollection<MailKeyDto>>(), Arg.Any<CancellationToken>())
+            .Returns(new Dictionary<MailKeyDto, MailHandlingView>());
+        var traites = new List<string>();
+        suivi.When(s => s.SetStateAsync(Arg.Any<IReadOnlyCollection<string>>(), MailHandlingStateKind.Handled,
+                MailHandlingGesture.Move, Arg.Any<HandlingActor>(), Arg.Any<DateTime>(), Arg.Any<CancellationToken>()))
+            .Do(c => traites.AddRange(c.ArgAt<IReadOnlyCollection<string>>(0)));
+        var succesTraces = new List<int>();
+        audit.When(a => a.Trace(AuditActionType.MailMove, Arg.Any<Action<MssAuditTrace>>()))
+            .Do(c =>
+            {
+                var trace = new MssAuditTrace();
+                c.Arg<Action<MssAuditTrace>>()(trace);
+                if (trace.Success && trace.MailUid is int uid)
+                    succesTraces.Add(uid);
+            });
+
+        var session = Substitute.For<IMailClientSessionManager>();
+        session.AcquireLockAsync(personne, Arg.Any<string>(), Arg.Any<ILogger>(), Arg.Any<CancellationToken>(),
+                Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(c => ImapLockScope.AcquireAsync(session, personne, c.ArgAt<string>(1), c.Arg<ILogger>(), ct));
+        var connexion = Substitute.For<IImapConnectionService>();
+        var client = Substitute.For<IImapClientWrapper>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        client.Capabilities.Returns(ImapCapabilities.Move | ImapCapabilities.UidPlus);
+        var source = Substitute.For<IMailFolder>();
+        var archive = Substitute.For<IMailFolder>();
+        client.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(source);
+        client.GetFolderAsync("Archive", Arg.Any<CancellationToken>()).Returns(archive);
+        var demandes = new List<uint>();
+        source.MoveToAsync(Arg.Any<IList<UniqueId>>(), archive, Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                demandes.AddRange(c.ArgAt<IList<UniqueId>>(0).Select(u => u.Id));
+                // Entre la lecture locale et MOVE, le 7 a quitté INBOX sur un autre poste.
+                return Task.FromResult(new UniqueIdMap([new UniqueId(8)], [new UniqueId(80)]));
+            });
+
+        var imap = new ImapFolderService(NullLogger<ImapFolderService>.Instance, connexion,
+            new ImapFolderStores(Substitute.For<IResilientCacheService>(), dossiers, depot), personne, audit, session);
+        var traitement = new MailHandlingService(suivi, Substitute.For<IMailAssignmentRepository>(), indicateurs,
+            audit, personne, new FakeTimeProvider(), NullLogger<MailHandlingService>.Instance);
+        var actions = new BulkMailActionService(indicateurs, imap, Substitute.For<IImapService>(), depot,
+            dossiers, NullLogger<BulkMailActionService>.Instance, traitement);
+        var controleur = new BulkMailActionsController(actions, new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            NullLogger<BulkMailActionsController>.Instance);
+
+        async Task<BulkMailActionResultDto> Ranger(params uint[] uids)
+        {
+            var reponse = await controleur.ExecuteAsync(new BulkMailActionRequestDto
+            {
+                Action = BulkMailActionType.Move,
+                TargetFolderPath = "Archive",
+                Items = [.. uids.Select(uid => new MailKeyDto { FolderPath = "INBOX", Uid = uid })]
+            }, ct);
+            var ok = Assert.IsType<OkObjectResult>(reponse);
+            var bilan = Assert.IsType<BulkMailActionResultDto>(ok.Value);
+            return bilan;
+        }
+
+        // Témoin négatif : le 9 manque déjà lors du contrôle local.
+        var temoin = await Ranger(9);
+        Assert.Equal(0, temoin.Succeeded);
+        var absent = Assert.Single(temoin.Failed);
+        Assert.Equal(("INBOX", 9u, "not_found"), (absent.FolderPath, absent.Uid, absent.Reason));
+        Assert.Empty(demandes);
+        Assert.Empty(traites);
+        Assert.Empty(succesTraces);
+
+        var resultat = await Ranger(7, 8);
+        Assert.Equal(new uint[] { 7, 8 }, demandes.Order());
+        var range = Assert.Single(locaux, m => m.FolderPath == "Archive");
+        Assert.Equal(("m8", 80u), (range.MessageId, range.Uid));
+        var echecs = string.Join(",", resultat.Failed.Select(f => $"{f.FolderPath}/{f.Uid}"));
+        var observe = (resultat.Succeeded, echecs, string.Join(",", traites.Order()), string.Join(",", succesTraces.Order()));
+        Assert.Equal((1, "INBOX/7", "m8", "8"), observe);
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterArchivagePartielTests.SeulLeMessageDeplaceVersArchiveCompteCommeRange`

Avant correction, deux échecs attendus et observés sur ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (1, "INBOX/7", "m8", "8")
Actual:   Tuple (2, "", "m7,m8", "7,8") ».

## Analyse technique
Dans api-mail, BulkMailActionsController.ExecuteAsync (src/Api/Controllers/V1/BulkMailActionsController.cs:39-56) appelle BulkMailActionService.ExecuteInFolderAsync puis MoveAsync (src/Application/Services/Implementation/BulkMailActionService.cs:91-119 et 170-181). ImapFolderService.BulkMoveEmailsAsync (même répertoire, ImapFolderService.cs:750-787) reçoit une UniqueIdMap partielle via ImapMoveHelper, réindexe seulement 8 → 80, puis parcourt la demande pour les traces. MailHandlingService.PrepareMoveGestureAsync conserve les deux Message-ID et RecordGestureAsync les transmet à WriteHandledAsync (MailHandlingService.cs:190-194, 166-168 et 423-430). Le Fact appelle ces composants, avec transport, cache, dépôts et collecte de traces simulés. Le départ concurrent est représenté par la réponse IMAP. Aucun second poste, serveur, stockage durable ou écran n’a été exécuté. L’hypothèse au retour repose sur api-mail/src/Domain/Entities/MailDb/MailHandlingState.cs:11-13 et src/Domain/Rules/MailHandlingRule.cs:42-59. Le bilan Angular dépend de client-angular/front/libs/mss/src/features/mail/services/mail-search-bulk.service.ts:383-392 et 423-430.

Contrat vérifié dans dtos-mss/BulkMailActionResultDto.cs:5-16 et 23-36, api-mail/src/Api/Controllers/V1/BulkMailActionsController.cs:26-32, api-mail/src/Application/Services/Implementation/BulkMailActionService.cs:16-21 et 153-156, api-mail/src/Application/Services/Interfaces/IMailHandlingService.cs:91-101. Invariant — Seuls les messages effectivement déplacés comptent comme réussis, portent le geste de rangement et donnent lieu à une trace de déplacement réussi. Le bilan identifie chaque échec par dossier et UID, avec son motif.

## Pistes de correction
Conserver les UID sources confirmés jusqu’au calcul du bilan et les utiliser pour le traitement et les traces. Distinguer une correspondance partielle explicite du cas où le serveur ne fournit aucune correspondance.

Précautions (contre-analyse du 2026-12-23) : corriger à la source, dans `ImapFolderService.BulkMoveEmailsAsync` et `MoveEmailAsync`, pour que les trois routes en profitent ; le geste « rangé » (`PrepareMoveGestureAsync`) ne s'applique qu'aux UID confirmés. Une trace d'échec pour l'UID non déplacé, au nom de la personne (règle 14). Forme JSON de `bulk/move` inchangée, `{uid}/move` en 404 problem+json pour un message absent, vérifié par `contract_impact.py check`.

## Recette après correction
1. Rejouer le lot partiel et le témoin selon les critères ci-dessus. 2. Inverser les UID concernés et vérifier que l’échec suit l’UID absent. 3. Avec deux correspondances, obtenir deux succès, deux traitements et deux traces de succès, sans échec. 4. Au retour en Réception, m7 reste à traiter et m8 conserve son traitement, sans autre geste. 5. Vérifier séparément qu’un déplacement complet sans UIDPLUS reste possible.

## Traçabilité
Finding BH-7f5ac197bd80231b, investigation d81450d061a24b5b990960888da66199, unité 02bc71d5a18637a75dae38c70ec4ae550186e8da438de373396ce7fc4ec0378f, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "9c4a59cf3737bee26edcfc3a4a60f841a3842c78", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/d81450d061a24b5b990960888da66199.json.

## Objectif
Le bilan compte un succès et mentionne INBOX/7 en échec avec un motif. Seul m8 reçoit le geste « rangé » et seul le déplacement de l’UID 8 est tracé comme réussi.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterArchivagePartielTests.SeulLeMessageDeplaceVersArchiveCompteCommeRange, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Test d'intégration de bout en bout pour `POST api/v1/mail/bulk-actions`, `PUT …/emails/bulk/move` et `PUT …/emails/{uid}/move` : un message retiré du dossier IMAP avant l'appel n'est ni compté, ni rangé, ni tracé en succès (lu dans la réponse réelle, l'état de traitement et la trace d'audit), vu rouge (règle 1b).
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterArchivagePartielTests.SeulLeMessageDeplaceVersArchiveCompteCommeRange

Boîte de test avec Réception, Archive et Classement. Deux messages synthétiques suivis m7 et m8, sans état explicite, visibles dans « À traiter ». Pour la recette, prévoir un second poste et un serveur de test avec MOVE et UIDPLUS permettant de suspendre la commande. Le Fact utilise des substituts en mémoire.

1. Dans la recherche de la messagerie web, sélectionner les deux résultats de la Réception, UID 7 et 8.
2. Choisir « Déplacer » vers Archive et suspendre le MOVE après la lecture locale des deux UID.
3. Depuis le second poste IMAP, déplacer le 7 dans Classement sans actualiser la liste du premier poste.
4. Reprendre le MOVE avec pour seule correspondance 8 → 80. Lire le bilan, les demandes de traitement et les traces.
5. Pour la recette complémentaire, ramener les messages en Réception depuis leurs dossiers respectifs et vérifier « À traiter ».

1. Rejouer le lot partiel et le témoin selon les critères ci-dessus. 2. Inverser les UID concernés et vérifier que l’échec suit l’UID absent. 3. Avec deux correspondances, obtenir deux succès, deux traitements et deux traces de succès, sans échec. 4. Au retour en Réception, m7 reste à traiter et m8 conserve son traitement, sans autre geste. 5. Vérifier séparément qu’un déplacement complet sans UIDPLUS reste possible.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-597.md.

Empreinte BugHunter 7f5ac197bd80231b74008b5ddec7642ac50d32322b5cec4f6707f08ddba10033

## Mutation log

**Mutation : 63,0 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `f1f5d35e` (base `origin/develop`)
- Projets de tests : `mss.mail.api.tests`, `mss.mail.application.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1201 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailController.cs` | 276 | 144 | 18 | 63,0 % | 2 |
| `src/Api/DependencyInjection.cs` | 0 | 0 | 0 | — | 0 |

Non mutés (borne de durée) : `src/Application/Models/MoveOutcome.cs`, `src/Application/Services/Implementation/BulkMailActionService.cs`, `src/Application/Services/Implementation/ImapFolderService.cs`, `src/Application/Services/Implementation/MailHandlingService.cs`, `src/Application/Services/Interfaces/IImapFolderService.cs`, `src/Application/Services/Interfaces/IMailHandlingService.cs`.

### Survivants sur les lignes modifiées

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Api/Controllers/V1/MailController.cs:2185` | Survived | Statement mutation | `await onTidied([(uint)emailid]);` → `;` |
| `src/Api/Controllers/V1/MailController.cs:2231` | Survived | Statement mutation | `await onTidied(result.Value.MovedUids);` → `;` |

Autres survivants (reste des fichiers modifiés) : 160.

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version (`scenarios.yml` inchangé).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 56 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 54 s |

- Phases (mobile) : montage 116 s (build 46 + reset 1 + apphost 34 + seed 35), suite 44 s, parité 1 s, démontage 1 s

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ fix/hpf-task-597-un-deplacement-groupe-compte-comme (identique à origin/develop)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun client touché)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)


**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Timings

*(généré par `tools/timing/report.sh --task task-597 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 12 s | — | — | — | — |
| /contre-analyse | ok | 1 min 34 s | — | — | — | élargie, mineur, occasionnel |
| /develop | ok | 1 h 32 min | 9 (4 min 17 s) | 5 (1 h 10 min) | — | api-mail 9B/5T |
| /review-code | ok | 2 min 47 s | — | — | — | — |
| /sonar | ok | 41 min 31 s | 1 (1 min 39 s) | 5 (36 min 27 s) | 2 (1 min 20 s) | 1 itération(s), api-mail 1B/5T |
| /mutation | ok | 20 min 07 s | — | — | — | mutation ×1 (20 min 02 s), partiel, 63,0 % sur 1 fichier |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 22 s | — | — | — | e2e ×2 (2 min 57 s) |
| /review | ok | 54 s | — | — | — | — |
| **Total cycle** | | **2 h 45 min** | **10 (5 min 57 s)** | **10 (1 h 46 min)** | **2 (1 min 20 s)** | |

## Branches
- `api-mail` (pushed) : fix/hpf-task-597-un-deplacement-groupe-compte-comme — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-597-un-deplacement-groupe-compte-comme

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Serena : non utilisé (localisation et appelants par `git grep` : `PrepareMoveGestureAsync`, `BulkMoveEmailsAsync`, `MoveEmailAsync`, `MoveOrCopyFallbackAsync`)
- Cause, corrigée à la source (`ImapFolderService`) : le déplacement traçait en succès, et ses appelants rangeaient, chaque UID **demandé**, sans lire la correspondance `COPYUID` du serveur. Désormais `BulkMoveEmailsAsync` rend un `MoveOutcome` (UID déplacés, non déplacés, nouveaux UID) calculé sur cette correspondance quand le serveur a UIDPLUS ou en rend une non vide ; sans UIDPLUS ni correspondance, tout reste compté déplacé (comportement d'avant). `MoveEmailAsync` rend 404 « Email not found » quand un serveur UIDPLUS ne nomme aucun nouvel UID. Un UID non déplacé reçoit une trace `MailMove` en échec au nom de la personne (règle 14). `PrepareMoveGestureAsync` rend une action qui reçoit les UID réellement déplacés.
- Trois routes, une cause : `POST api/v1/mail/bulk-actions` (bilan : le message parti est en échec `not_found`, non retentable), `PUT …/emails/bulk/move` (réponse : tableau des nouveaux UID, forme inchangée), `PUT …/emails/{uid}/move` (404 problem+json).
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular), avertissements de lecture tolérante préexistants.
- Preuve déplacée : `tests/mss.mail.api.tests/BugHunterArchivagePartielTests.cs` (task file) → `tests/mss.mail.api.tests/Controllers/V1/BulkMovePartialMapTests.cs` (`mss.mail.api.tests.Controllers.V1.BulkMovePartialMapTests.SeulLeMessageDeplaceVersArchiveCompteCommeRange`). Vue rouge sur le code d'avant : `Expected (1, "INBOX/7", "m8", "8") / Actual (2, "", "m7,m8", "7,8")`, verte après.
- Tests d'intégration (règle 1b), vrai Dovecot + PostgreSQL de la boîte, un autre client IMAP range le message du confrère dans « Classement » sans relecture de la Boîte de réception par l'API (prémisse affirmée : la base le porte encore) :
  - `FolderOperationsEndToEndTests.BulkActions_AMessageMovedElsewhereByAnotherClient_IsNamedNotFound_NeitherTidiedNorTracedAsMoved`
  - `FolderOperationsEndToEndTests.BulkMove_AMessageMovedElsewhereByAnotherClient_IsNeitherTidiedNorTracedAsMoved`
  - `FolderOperationsEndToEndTests.SingleMove_AMessageMovedElsewhereByAnotherClient_Is404ProblemJson_NeitherTidiedNorTracedAsMoved`
  Chacun lit la réponse réelle, les messages sur Dovecot, l'état de traitement servi par la page d'en-têtes et les traces du vrai `AuditService`. Le chemin nominal (succès) reste couvert par `MovingThe120ConfirmedResults_…`, `BulkMovesOutOfTheInbox_HandleTheMessages_AsTidied` et `TheDelegateMovesThreeResults_…`.
- Preuves rouges par mutation (restaurées depuis une copie, 2026-12-23) :
  1. `ImapFolderService.ConfirmedMove` : `if (!answered)` → `if (answered || !answered)`, et garde UIDPLUS du déplacement unitaire neutralisée (`&& uid < 0`) → les 3 tests d'intégration rouges sur leur assertion prévue (bulk-actions : `Succeeded` 2 au lieu de 1 ; bulk/move : deux traces de succès ; move unitaire : 200 au lieu de 404), 3 tests de `ImapFolderServiceConfirmedMoveTests` rouges, preuve BugHunter rouge.
  2. `MailHandlingService.PrepareMoveGestureAsync` : filtre `moved.Contains(t.Uid)` → `… || moved.Count > 0` → bulk-actions et bulk/move rouges (« Expected: Not Move / Actual: Move » sur le message du confrère), `PrepareMoveGestureAsync_OnlyTheMessagesTheServerMoved_AreTidiedByThePerson` rouge.
- Tests unitaires : `ImapFolderServiceConfirmedMoveTests` (correspondance partielle, vide avec UIDPLUS, absente sans UIDPLUS ; déplacement unitaire avec et sans UIDPLUS), `MailHandlingServiceTests.PrepareMoveGestureAsync_OnlyTheMessagesTheServerMoved_…` et `…_NothingMoved_TidiesNothing`, `BulkMailActionServiceTests.AMessageThatLeftBeforeTheMove_IsNamedNotFound_AndOnlyTheMovedOnesAreTidied`. Tests existants adaptés au nouveau type de retour.
- Scénario e2e : sans objet. Le parcours nominal du médecin ne change pas ; le cas corrigé est une course entre deux clients IMAP, qu'un scénario de navigateur ne sait pas provoquer. La preuve est l'intégration ci-dessus.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Prévention (règle d'or) : `conventions/csharp.md`, entrée « verdict-du-serveur-imap ».
- Contrôles mécaniques §Q 2b : un S125 (« ; » dans un commentaire) et une ligne de plus de 150 caractères corrigés avant le commit.
- Commits (api-mail, poussés) :
  - `763ef418` fix(imap): un déplacement ne compte, ne range et ne trace comme réussi que ce que le serveur a déplacé — task-597
  - `f1f5d35e` refactor(mail-handling): simplify pass (/simplify) — task-597
- Local build / test : ✓ api-mail — build 0 erreur ; suite complète 0 échec (domain 389, infrastructure 765, api 1 538, application 5 017 + 1 ignoré, intégration 1 712 + 18 ignorés, 35 min), jouée après la passe qualité.
- Passe qualité (/simplify), relecture faite dans cette session (pas de sous-agents : consigne du worker) :
  - Applied & committed : api-mail, 1 fichier (`f1f5d35e`) — constante `NoGesture` sortie d'entre le commentaire de `IsTidying` et sa méthode ; filtre du geste sur un `HashSet` (lot jusqu'à 2 000 UID).
  - Écartés : rien d'autre à réutiliser (`TraceMoved` factorise les deux traces de succès qui étaient dupliquées).
  - Skipped (contract/excluded) : aucun dépôt de contrat touché.
- DOD self-check : preuve BugHunter rouge puis verte ✓ ; branches couvertes par tests unitaires ✓ ; build et suite verts ✓ ; intégration succès et échec, rouge puis vert, pour les trois routes ✓ ; scénario e2e sans objet (voir plus haut) ; critères vérifiés par les tests ✓ ; prévention consignée ✓.
- Green marked : api-mail (`Tools/green/green.py`, f1f5d35e)
- Next step : /review task-597 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `f1f5d35e`
- Relecteur : sous-agent `reviewer` (indépendant). Serena : utilisé (6 recherches).
- 4a (règle 1b) — comportement → test → preuve rouge :
  - `POST bulk-actions` (bilan, geste, traces) → `BulkActions_AMessageMovedElsewhereByAnotherClient_…` → mutations 1 et 2 du `## Develop log`
  - `PUT bulk/move` (geste, traces, forme `int[]`) → `BulkMove_AMessageMovedElsewhereByAnotherClient_…` → mutations 1 et 2
  - `PUT {uid}/move` (404 problem+json, trace d'échec, aucun geste) → `SingleMove_AMessageMovedElsewhereByAnotherClient_…` → mutation 1
- 4a bis : aucun fichier ni classe `BugHunterTests` ajouté (preuve placée dans `Controllers/V1/BulkMovePartialMapTests.cs`).
- 4c (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- 4b (clause DoD) : aucun parcours médecin créé ni modifié, catalogue e2e inchangé.
- Suggestions (non bloquantes) :
  - S1 — `ImapFolderService.MoveEmailAsync` : le retour 404 saute `InvalidateMoveCachesAsync` ; la liste peut garder le message jusqu'à la prochaine synchronisation.
  - S2 — `ConfirmedMove` : une correspondance `null` avec UIDPLUS compte tout déplacé, alors que la voie unitaire rend 404. Cas que MailKit ne produit pas sur la surcharge liste.
  - S3 — trace d'échec : l'acteur (RPPS) n'est pas affirmé par le test d'intégration.

#### Arbitrage humain

- A1 — `PUT …/emails/bulk/move` répond 200 `[]` quand aucun message n'a été déplacé (forme de la réponse gardée, contre-analyse du 2026-12-23). Recommandation de la forge : garder ; le geste et la trace sont justes, et la liste se relit à la synchronisation. Un statut d'échec changerait le contrat lu par les deux clients.

### Validation finale — APPROVED

- Build + tests : vert de /sonar réutilisé (api-mail `f1f5d35e`, `green.py check` 0).
- DoD : preuve BugHunter rouge puis verte ✓ ; tests unitaires ✓ ; intégration des trois routes, rouge puis vert ✓ ; scénario e2e sans objet (catalogue inchangé, socle vert sur les deux clients) ✓ ; prévention `conventions/csharp.md` ✓.
- 4b : `## E2E log` vert, socle + 0 scénario créé, catalogue identique à `origin/develop`.
- 4c : api-mcp, client-mobile, client-angular — aucun impact.
- Diff depuis l'approbation : fusion d'`origin/develop` seulement (`588b4b28`, task-594, sans conflit), aucun code de la task modifié : pas de relecture supplémentaire.
- Manual Test Plan : filtre corrigé dans le corps de la PR (`mss.mail.api.tests.Controllers.V1.BulkMovePartialMapTests…`).

## Sonar log
- Serveur 26.12.0 (`sonar.token`). Analyse complète sur api-mail `f1f5d35e` : build Release, cinq suites avec couverture OpenCover (domain 389, application 5 017, infrastructure 765, api 1 538, integration 1 712, toutes vertes).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 99,0 %. Aucune issue sur la période de code nouveau, aucun hotspot à revoir. Trois issues ouvertes sur les fichiers de la task (S8949 × 2 `ImapFolderService.cs` 236-237, S6966 `MailController.cs` 1081) sont antérieures (2026-06 et 2026-08), hors lignes modifiées.
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0
- Phase 2 (legacy) : non jouée. Best-effort, et la dette restante est antérieure à la task et inchangée.
- Build / tests : ✓ green (vert marqué `--by sonar`, f1f5d35e)

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 99,0 % | −1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/438 — label `awaiting-human-merge`

## Merged
- Date : 2026-12-23 (`/merge task-597 --i-tested`, humain)
- `api-mail` : PR #438 squash-mergée → `9e62f515da9671b267682699427b0ec2d23837c2` ; branche `fix/hpf-task-597-un-deplacement-groupe-compte-comme` supprimée (distante). Branche en retard d'un commit (task-595, a4014aa3) au merge, fusion sans conflit ; CI de `develop` verte sur l'ensemble.
- CI `develop` : ✓ https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51452144787
- Nuit e2e : nuit du 2026-12-23 verte
