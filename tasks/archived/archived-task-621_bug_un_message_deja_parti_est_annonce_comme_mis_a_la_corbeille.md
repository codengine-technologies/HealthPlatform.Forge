# task-621 — [BUG] Un message déjà parti est annoncé comme mis à la Corbeille

**Repos**: api-mail
**Correctif léger**: décision humaine du 2026-12-27 (`/correctif`)
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-482dbfd0981eca3b (P2)
**Contre-analyse**: développer — 2026-12-27 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous sélectionnez un message en recherche dans votre boîte partagée. Un collègue le range depuis une autre messagerie avant l’actualisation.

### Le problème

Quand vous demandez la suppression, le bilan peut compter une mise à la Corbeille sans que votre action ait déplacé le message.

### Le risque pour vous

Vous pourriez chercher en vain ce message dans la Corbeille pour le restaurer.

### Le comportement attendu

Le bilan devrait signaler le message absent et compter zéro mise à la Corbeille.

### Comment vérifier la correction

1. Avec l’équipe de test, différez l’actualisation et sélectionnez en recherche un message fictif de la réception.
2. Demandez à l’équipe de le ranger dans « Classement » depuis un autre logiciel de messagerie de la même boîte.
3. Faites vérifier que l’application le croit encore en réception jusqu’à votre action.
4. Si la suppression est proposée pour ce seul résultat, demandez-la.
5. Comparez le bilan avec le contenu de « Classement » et de la Corbeille.

### Niveau de preuve

Sur une boîte simulée, l’essai initial a compté un succès sans déplacement ni copie. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-482dbfd0981eca3b).

## Contre-analyse (2026-12-27)

Relecture par Claude de la fiche BugHunter (`agents/contre-analyse.md`), sur `origin/develop` d'api-mail `5251ebb8` (le défaut est toujours
présent ; la preuve date de `26ee39a2`).

- **Q1 — Déclencheur.** Le message est encore dans la base de la boîte, mais plus dans son dossier sur le serveur. Le contrôle de présence
  (`BulkMailActionService.cs:91`) lit la base ; `ImapService.MoveEmailsToTrashAsync` cherche ensuite les messages sur le serveur, met de côté
  les absents, puis rend `uids.Count`, absents compris. Un collègue qui range par l'application met la base à jour aussitôt : il faut un
  **autre logiciel de messagerie** sur la même boîte. La réception est relue toutes les 30 s (`mss-sync-interval.token.ts:13`), donc la fenêtre
  y est courte ; un autre dossier n'est corrigé qu'à sa relecture (`PurgeVanishedMailsAsync`), et la recherche porte sur tous les dossiers.
  Comptage sur le journal de dev (29 octobre au 23 décembre) : 0 suppression d'un message déjà parti sur 86. Échantillon faible, sans vraie boîte
  partagée avec un logiciel tiers. **Fréquence : occasionnel**, comme task-597 (même déclencheur).
- **Q2 — Effet à l'écran.** Vérifié dans le code de weda2, non exécuté. En mode recherche, « Supprimer » passe toujours par cette route, même pour
  un seul message coché (`mail-list.component.ts:1134`, `mail-search-bulk.service.ts:267-290`). Le compte rendu affiche « 1 message mis à la
  Corbeille » (`mail-search-bulk-labels.ts:87`), la recherche est relancée et le message n'y est plus. Le médecin le cherche en Corbeille, où il
  n'est pas ; il est dans le dossier où le collègue l'a rangé. Aucune perte. Après correction, weda2 affichera « 0 message mis à la Corbeille, 1 en
  échec » sans changement de code, et ne proposera pas de réessayer (réservé au motif `failed`). Le mobile n'appelle pas cette route.
- **Q3 — Voisins de même cause.** C'est le site oublié par task-597, qui a corrigé les déplacements. Sa contre-analyse avait écarté la Corbeille
  parce que la présence y est contrôlée sur le serveur : exact, mais le résultat de ce contrôle n'arrive pas jusqu'au bilan. Les deux autres
  routes de suppression (`DELETE …/emails/{uid}` et `…/emails/bulk`) partagent la méthode mais n'annoncent aucun compte au médecin : les
  deux clients ignorent le nombre rendu. Hors périmètre, comme « Lu » et « Étoile », enregistrés dans la base puis propagés.
- **Q4 — Chemin sensible.** Oui, voir la précaution dans « Pistes de correction ». Trace d'audit : inchangée. Un absent est déjà décrit comme tel
  dans le détail de sa trace (« already absent », « already deleted »), et des tests l'affirment. Pas de migration.
- **Q5 — Test fourni.** Il assemble contrôleur et services sur des doubles d'IMAP et de base : c'est une preuve, pas le test de
  non-régression. `/develop` écrit un test d'intégration sur `POST api/v1/mail/bulk-actions` (règle 1b), sur le modèle de
  `FolderOperationsEndToEndTests.PartialMove.cs` : un second client IMAP retire le message avant l'appel.

**Gravité** : mineur (bilan faux, aucune perte). **Fréquence** : occasionnel. **Issue de la matrice** : task. **Verdict** : développer.

## Titre
[BUG] Un message déjà parti est annoncé comme mis à la Corbeille

## Sévérité
MINOR — Fréquence : occasionnel — sur une boîte partagée, un collègue peut classer un message avec un autre logiciel de messagerie entre la sélection et la prochaine synchronisation de la réception. La référence locale peut alors subsister jusqu’à la suppression.
Écran : non vérifié. Le recours à l’action groupée pour un seul résultat de recherche et le texte du bilan restent à vérifier dans le client.
Les deux rejeux fournis du test initial ont relevé un succès et aucun échec pour INBOX/7, sans demande de déplacement ni de copie sur la source simulée. Si ce bilan était repris par l’application, le médecin pourrait chercher en Corbeille un message classé ailleurs. Aucune perte de message démontrée.

## Fonctionnalité concernée
Suppression depuis les résultats de recherche et identification des messages à restaurer (api-mail)

## Description du problème
Un second poste déplace un courrier hors de la réception. La sélection de recherche et le dépôt local le référencent encore lorsque le médecin clique sur « Supprimer ». Le serveur de messagerie ne le trouve déjà plus dans ce dossier.

Pour le seul message demandé, la réponse du contrôleur contient un succès et aucun échec alors qu’aucun déplacement ni aucune copie n’a été demandé au dossier source.

## Impact utilisateur et métier
Fréquence : occasionnel — sur une boîte partagée, un collègue peut classer un message avec un autre logiciel de messagerie entre la sélection et la prochaine synchronisation de la réception. La référence locale peut alors subsister jusqu’à la suppression.
Écran : non vérifié. Le recours à l’action groupée pour un seul résultat de recherche et le texte du bilan restent à vérifier dans le client.
Les deux rejeux fournis du test initial ont relevé un succès et aucun échec pour INBOX/7, sans demande de déplacement ni de copie sur la source simulée. Si ce bilan était repris par l’application, le médecin pourrait chercher en Corbeille un message classé ailleurs. Aucune perte de message démontrée.

## Prérequis de reproduction
Boîte partagée fictive rattachée, en ligne, avec INBOX reconnue comme réception, une Corbeille reconnue et un dossier distinct « Classement ». Prévoir un message fictif identifiable, présent en réception sur le serveur et dans la base de la boîte, absent des deux autres dossiers. L’équipe de test dispose d’un logiciel de messagerie indépendant sur la même boîte et peut différer la synchronisation, vérifier la référence locale et identifier l’action envoyée.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Relever la clé du message fictif dans INBOX et ne retenir que ce résultat de recherche. Le numéro 7 désigne cette clé dans l’essai en mémoire.
2. Faire différer par l’équipe la relecture de la réception. Dans l’autre logiciel de messagerie, déplacer le message vers « Classement ». Vérifier sur le serveur qu’il s’y trouve en un seul exemplaire et qu’il est absent de la réception et de la Corbeille.
3. Faire vérifier par l’équipe que la base de la boîte référence encore la clé d’origine dans INBOX jusqu’au déclenchement. Si elle a disparu, il s’agit du témoin après synchronisation.
4. Demander la mise à la Corbeille de cette seule clé par l’action Trash de la route /api/v1/mail/bulk-actions. Pour un essai depuis la recherche, vérifier que le client utilise bien cette route en POST avec cette action et cette seule clé. Sinon, laisser le parcours écran non vérifié et contrôler séparément la réponse du service.
5. Relever le nombre de succès, la liste des échecs et leur motif. Comparer les trois dossiers sur le serveur en identifiant le message par son repère fictif, puis rétablir la synchronisation.

## Résultat observé
Pour le seul message demandé, la réponse du contrôleur contient un succès et aucun échec alors qu’aucun déplacement ni aucune copie n’a été demandé au dossier source.

## Résultat attendu
Le bilan compte zéro succès et un échec not_found pour le message sélectionné. Aucune restauration depuis la Corbeille ne devrait être proposée pour ce message sur la base de cette action.

## Critères d'acceptation
Pour la seule clé INBOX/7 encore connue localement et absente du serveur en réception, le bilan contient zéro succès et un seul échec de dossier INBOX, numéro 7 et motif not_found. La source ne reçoit aucune demande de déplacement ni de copie. Pour la recette avec classement externe, le message reste en un exemplaire dans « Classement » et absent de la réception et de la Corbeille. Si la référence locale a déjà disparu, la même clé donne le même bilan.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterCorbeilleRechercheTests.UnMessageAbsentDuServeurNeComptePasCommeMisEnCorbeille dans tests/mss.mail.api.tests/BugHunterCorbeilleRechercheTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterCorbeilleRechercheTests.cs b/tests/mss.mail.api.tests/BugHunterCorbeilleRechercheTests.cs
new file mode 100644
index 00000000..2910d99e
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterCorbeilleRechercheTests.cs
@@ -0,0 +1,140 @@
+using Ardalis.Result;
+using System.ComponentModel.DataAnnotations;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Net.Imap;
+using MailKit.Search;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+using NSubstitute.Extensions;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterCorbeilleRechercheTests
+{
+    [Fact]
+    public async Task UnMessageAbsentDuServeurNeComptePasCommeMisEnCorbeille()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const string dossier = "INBOX";
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", IsOnlineMode = true };
+        var depot = Substitute.For<IMailRepository>();
+        var dossiers = Substitute.For<IFolderRepository>();
+        dossiers.GetFolderByPathAsync(dossier).Returns(new mss.mail.Domain.Entities.MailDb.MailFolder
+        {
+            Path = dossier, FolderType = (int)FolderType.Inbox
+        });
+        // Les deux messages ont quitté la réception. Seul le 7 y figure encore localement.
+        var local = new MailDto { FolderPath = dossier, Uid = 7 };
+        depot.GetMailsByUidsAsync(dossier, Arg.Any<IEnumerable<uint>>(), MailBuildType.Header, Arg.Any<bool>())
+            .Returns(c => c.ArgAt<IEnumerable<uint>>(1).Where(uid => uid == local.Uid).ToDictionary(uid => uid, _ => local));
+
+        var source = Substitute.For<IMailFolder>();
+        source.FullName.Returns(dossier);
+        source.Attributes.Returns(FolderAttributes.Inbox);
+        source.SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>()).Returns(new List<UniqueId>());
+        var corbeille = Substitute.For<IMailFolder>();
+        corbeille.FullName.Returns("Trash");
+        corbeille.Attributes.Returns(FolderAttributes.Trash);
+        using var client = Substitute.For<IImapClientWrapper>();
+        client.GetFolderAsync(dossier, Arg.Any<CancellationToken>()).Returns(source);
+        client.GetFolderAsync(SpecialFolder.Trash, Arg.Any<CancellationToken>()).Returns(corbeille);
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), Substitute.For<IResilientCacheService>(),
+            Substitute.For<IDistributedLockService>(), Substitute.For<IMailEnrichmentNotifier>(), dossiers,
+            connexion, Substitute.For<IIheXdmProcessingService>(), Substitute.For<IEmailBuildingService>(),
+            Substitute.For<IAuditService>(), Substitute.For<IHtmlBodySanitizer>());
+        var actions = new BulkMailActionService(Substitute.For<IEmailFlagService>(), Substitute.For<IImapFolderService>(),
+            imap, depot, dossiers, NullLogger<BulkMailActionService>.Instance);
+        var controleur = new BulkMailActionsController(actions, new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            NullLogger<BulkMailActionsController>.Instance);
+
+        async Task<BulkMailActionResultDto> Supprimer(uint uid)
+        {
+            var requete = new BulkMailActionRequestDto
+            {
+                Action = BulkMailActionType.Trash,
+                Items = [new MailKeyDto { FolderPath = dossier, Uid = uid }]
+            };
+            var cle = Assert.Single(requete.Items);
+            Assert.Equal((BulkMailActionType.Trash, dossier, uid), (requete.Action, cle.FolderPath, cle.Uid));
+            var valide = Validator.TryValidateObject(requete, new ValidationContext(requete), null, true);
+            Assert.True(valide);
+            var reponse = await controleur.ExecuteAsync(requete, ct);
+            var ok = Assert.IsType<OkObjectResult>(reponse);
+            var bilan = Assert.IsType<BulkMailActionResultDto>(ok.Value);
+            return bilan;
+        }
+
+        // Le 8 reste en réception dans le dépôt et sur le serveur sans MOVE.
+        var present = new MailDto { FolderPath = dossier, Uid = 8 };
+        depot.Configure().GetMailsByUidsAsync(dossier, Arg.Is<IEnumerable<uint>>(ids => ids.SequenceEqual(new uint[] { 8u })),
+                MailBuildType.Header, Arg.Any<bool>())
+            .Returns(new Dictionary<uint, MailDto> { [8u] = present });
+        client.Capabilities.Returns(ImapCapabilities.UidPlus);
+        var reception = new HashSet<UniqueId> { new(8) };
+        source.SearchAsync(Arg.Is<SearchQuery>(q => q is UidSearchQuery), Arg.Any<CancellationToken>())
+            .Returns(c => ((UidSearchQuery)c.ArgAt<SearchQuery>(0)).Uids.Where(reception.Contains).ToList());
+        source.CopyToAsync(Arg.Is<IList<UniqueId>>(ids => ids.Count == 1 && ids[0].Id == 8), corbeille, Arg.Any<CancellationToken>())
+            .Returns(Task.FromResult(new UniqueIdMap([new UniqueId(8)], [new UniqueId(80)])));
+        source.When(s => s.ExpungeAsync(Arg.Any<IList<UniqueId>>(), Arg.Any<CancellationToken>()))
+            .Do(c => reception.ExceptWith(c.ArgAt<IList<UniqueId>>(0)));
+
+        var references = await depot.GetMailsByUidsAsync(dossier, [6u, 7u], MailBuildType.Header, false);
+        var connue = Assert.Single(references);
+        Assert.Equal((7u, dossier, 7u), (connue.Key, connue.Value.FolderPath, connue.Value.Uid));
+        Assert.Equal((dossier, FolderAttributes.Inbox), (source.FullName, source.Attributes));
+        Assert.Equal(("Trash", FolderAttributes.Trash), (corbeille.FullName, corbeille.Attributes));
+        Assert.True(controleur.ModelState.IsValid);
+        var temoin = await Supprimer(6);
+        Assert.Equal(0, temoin.Succeeded);
+        var absent = Assert.Single(temoin.Failed);
+        Assert.Equal((dossier, 6u, "not_found"), (absent.FolderPath, absent.Uid, absent.Reason));
+        await source.DidNotReceive().SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>());
+
+        // La sélection reste connue localement jusqu'au geste, malgré le départ du 7 côté serveur.
+        Assert.Same(local, connue.Value);
+        Assert.DoesNotContain(new UniqueId(7), reception);
+        await depot.DidNotReceive().DeleteMailAsync(dossier, 7u);
+        var bilan = await Supprimer(7);
+        await source.Received().SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>());
+        Assert.DoesNotContain(source.ReceivedCalls(), c => c.GetMethodInfo().Name is "MoveToAsync" or "CopyToAsync");
+        await depot.Received().GetMailsByUidsAsync(dossier, Arg.Is<IEnumerable<uint>>(ids => ids.SequenceEqual(new uint[] { 7u })),
+            MailBuildType.Header, Arg.Any<bool>());
+        await client.Received().GetFolderAsync(dossier, Arg.Any<CancellationToken>());
+        var premiereRecherche = source.ReceivedCalls().First(c => c.GetMethodInfo().Name == "SearchAsync");
+        var recherche = Assert.IsType<UidSearchQuery>(premiereRecherche.GetArguments()[0]);
+        var numero = Assert.Single(recherche.Uids);
+        Assert.Equal(7u, numero.Id);
+        Assert.DoesNotContain(source.ReceivedCalls(), c => c.GetMethodInfo().Name is "StoreAsync" or "ExpungeAsync");
+        await source.DidNotReceive().CloseAsync(true, Arg.Any<CancellationToken>());
+        Assert.DoesNotContain(corbeille.ReceivedCalls(), c => c.GetMethodInfo().Name is "AppendAsync" or "ExpungeAsync");
+
+        Assert.Contains(new UniqueId(8), reception);
+        await depot.DidNotReceive().DeleteMailAsync(dossier, 8u);
+        var normal = await Supprimer(8);
+        Assert.Equal(1, normal.Succeeded);
+        Assert.Empty(normal.Failed);
+        await source.Received(1).CopyToAsync(Arg.Is<IList<UniqueId>>(ids => ids.Count == 1 && ids[0].Id == 8),
+            corbeille, Arg.Any<CancellationToken>());
+        await source.Received(1).StoreAsync(Arg.Is<IList<UniqueId>>(ids => ids.Count == 1 && ids[0].Id == 8),
+            Arg.Is<IStoreFlagsRequest>(r => r.Flags.HasFlag(MessageFlags.Deleted)), Arg.Any<CancellationToken>());
+        Assert.Empty(reception);
+
+        var signale = bilan.Failed is [{ FolderPath: dossier, Uid: 7, Reason: "not_found" }];
+        Assert.True(bilan.Succeeded == 0 && signale, $"Aucun déplacement vers la Corbeille. Bilan pour le message 7 : {bilan.Succeeded} succès, {bilan.Failed.Count} échec(s). Attendu : 0 succès et un échec not_found.");
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterCorbeilleRechercheTests.UnMessageAbsentDuServeurNeComptePasCommeMisEnCorbeille`

Avant correction, deux échecs attendus et observés sur 26ee39a265e5c231afb58163e9e0ce629115050e. Assertion relevée « Aucun déplacement vers la Corbeille. Bilan pour le message 7 : 1 succès, 0 échec(s). Attendu : 0 succès et un échec not_found. ».

## Analyse technique
Dans api-mail, BulkMailActionsController.ExecuteAsync transmet la sélection au service. Le test appelle directement cette méthode avec Trash et une seule clé. Il ne traverse ni le client ni la pile HTTP. Les deux sorties du commit 229d86c6 concernent le test initial. Dans les sources fournies, MailRepository.cs:1851-1864 lit la base de la boîte. ImapFolderService.cs:665-675 peut y actualiser la clé dès un déplacement par la même application. FolderOperationsEndToEndTests.PartialMove.cs:87-101 montre comment obtenir le décalage avec un logiciel externe et vérifier la présence en base. Le test associé porte sur Move. ImapService.cs:605-610 retire les références disparues lors d’une relecture. BulkMailActionService.cs:91-121,206-211 identifie les absents locaux, puis utilise le succès global de TrashAsync pour les cibles restantes. ImapService.cs:4141-4161,4243-4282 distingue les absents avant toute copie, ne déplace que les présents et renvoie le nombre demandé après nettoyage local. Le test renforcé est conçu pour vérifier la sélection unique, l’absence locale du 6, la présence locale du 7 et la recherche de ce seul numéro sans modification du dossier. Le 8 sert de témoin présent, avec copie en Corbeille puis retrait de la réception simulée. Ces contrôles restent à rejouer. E2E-SEARCH-012 concerne « Lu » sur tous les résultats. Le chemin de suppression d’un résultat unique et son affichage restent hypothétiques.

Contrat vérifié dans Dans api-mail, src/Api/Controllers/V1/BulkMailActionsController.cs:12-20,26-35,39-56 décrit la sélection explicite et son bilan. src/Application/Services/Interfaces/IBulkMailActionService.cs:12-18 impose le décompte des messages touchés et le motif de chaque échec. src/Application/Services/Implementation/BulkMailActionService.cs:19-36,82-97,202-211 définit not_found pour un message ayant quitté son dossier et précise le résultat attendu de TrashAsync. Invariant — Seuls les messages effectivement mis à la Corbeille par la sélection comptent comme réussis. Chaque message déjà parti du dossier source doit figurer dans les échecs avec son dossier, son numéro et le motif not_found.

## Pistes de correction
Conserver la liste des absents détectés avant le déplacement et la transmettre au bilan de recherche. Distinguer le nettoyage des références locales de la confirmation d’une mise à la Corbeille.

**Précaution (contre-analyse du 2026-12-27)** : `ImapService.DeleteEmailsAsync` sert aussi la route `DELETE …/emails/bulk`, volontairement
idempotente : un message déjà absent y reste un succès, et sa réponse ne change pas. Rendre les absents à `BulkMailActionService.TrashAsync` sans
modifier ce contrat, puis les nommer `not_found`, comme `MoveAsync` depuis task-597. Le nettoyage de la base locale reste fait pour les absents.

## Recette après correction
1. Avant synchronisation, vérifier le bilan et les trois dossiers décrits dans les critères. Si un client exploite cette réponse, vérifier séparément qu’il ne compte aucune mise à la Corbeille pour cette clé.
2. Après disparition vérifiée de la référence locale, soumettre la clé d’origine et vérifier zéro succès, un seul échec not_found pour cette clé et aucun changement des dossiers.
3. Sur une préparation indépendante, sélectionner un message encore présent et un autre déjà classé mais connu en réception. Vérifier un succès, un seul échec not_found pour le second, un exemplaire du premier en Corbeille et un exemplaire du second dans « Classement », tous deux absents de la réception.
4. Avec un seul message présent, vérifier un succès, aucun échec, un exemplaire en Corbeille et aucun en réception. Une fois la Corbeille synchronisée, soumettre sa clé dans ce dossier à la même action et vérifier zéro succès, un échec already_in_trash et le maintien du message en Corbeille.

## Traçabilité
Finding BH-482dbfd0981eca3b, investigation 34bf4bc7d4b947c8aa4ff12c188295e2, unité 171909be7f276031e0b593680608b3f799eafc6791c1c7ad2b1347be1d4dfeeb, détection 2026-12-26.
Versions {"api-mail": "26ee39a265e5c231afb58163e9e0ce629115050e", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/34bf4bc7d4b947c8aa4ff12c188295e2.json, state/proofs/a7b0bc8da983460cb429d2b2a5c55cb6.json.

## Objectif
Le bilan compte zéro succès et un échec not_found pour le message sélectionné. Aucune restauration depuis la Corbeille ne devrait être proposée pour ce message sur la base de cette action.

## Definition of Done
- [x] Reprendre mss.mail.api.tests.BugHunterCorbeilleRechercheTests.UnMessageAbsentDuServeurNeComptePasCommeMisEnCorbeille, prouver le rouge initial et le vert après correction. — rouge par mutation du correctif, verte après.
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis. — sans objet : aucun geste ne change, seul le compte d'un cas de décalage est corrigé.
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.BugHunterCorbeilleRechercheTests.UnMessageAbsentDuServeurNeComptePasCommeMisEnCorbeille"

Boîte partagée fictive rattachée, en ligne, avec INBOX reconnue comme réception, une Corbeille reconnue et un dossier distinct « Classement ». Prévoir un message fictif identifiable, présent en réception sur le serveur et dans la base de la boîte, absent des deux autres dossiers. L’équipe de test dispose d’un logiciel de messagerie indépendant sur la même boîte et peut différer la synchronisation, vérifier la référence locale et identifier l’action envoyée.

1. Relever la clé du message fictif dans INBOX et ne retenir que ce résultat de recherche. Le numéro 7 désigne cette clé dans l’essai en mémoire.
2. Faire différer par l’équipe la relecture de la réception. Dans l’autre logiciel de messagerie, déplacer le message vers « Classement ». Vérifier sur le serveur qu’il s’y trouve en un seul exemplaire et qu’il est absent de la réception et de la Corbeille.
3. Faire vérifier par l’équipe que la base de la boîte référence encore la clé d’origine dans INBOX jusqu’au déclenchement. Si elle a disparu, il s’agit du témoin après synchronisation.
4. Demander la mise à la Corbeille de cette seule clé par l’action Trash de la route /api/v1/mail/bulk-actions. Pour un essai depuis la recherche, vérifier que le client utilise bien cette route en POST avec cette action et cette seule clé. Sinon, laisser le parcours écran non vérifié et contrôler séparément la réponse du service.
5. Relever le nombre de succès, la liste des échecs et leur motif. Comparer les trois dossiers sur le serveur en identifiant le message par son repère fictif, puis rétablir la synchronisation.

1. Avant synchronisation, vérifier le bilan et les trois dossiers décrits dans les critères. Si un client exploite cette réponse, vérifier séparément qu’il ne compte aucune mise à la Corbeille pour cette clé.
2. Après disparition vérifiée de la référence locale, soumettre la clé d’origine et vérifier zéro succès, un seul échec not_found pour cette clé et aucun changement des dossiers.
3. Sur une préparation indépendante, sélectionner un message encore présent et un autre déjà classé mais connu en réception. Vérifier un succès, un seul échec not_found pour le second, un exemplaire du premier en Corbeille et un exemplaire du second dans « Classement », tous deux absents de la réception.
4. Avec un seul message présent, vérifier un succès, aucun échec, un exemplaire en Corbeille et aucun en réception. Une fois la Corbeille synchronisée, soumettre sa clé dans ce dossier à la même action et vérifier zéro succès, un échec already_in_trash et le maintien du message en Corbeille.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-621.md.

Empreinte BugHunter 482dbfd0981eca3bd809a967e6f75f1808ec3bcce2b268535349f75d8aac7d2f

## Branches

- api-mail : `fix/hpf-task-621-bug-un-message-deja-parti-est-annonce` (depuis `origin/develop` 5251ebb8)

## Develop log

Conventions lues : `conventions/csharp.md`, `Api/Mail/CLAUDE.md` — entrées appliquées : verdict-du-serveur-imap, propagation du statut par `PropagateFailure`, premisse-de-test-integration, mutation-restauree-sans-date.

**Cause** — `ImapService.DeleteEmailsAsync` mettait de côté les UID que le serveur ne trouvait plus, mais rendait `Result<int>` = nombre demandé. `BulkMailActionService.TrashAsync` ne pouvait donc pas les nommer.

**Correctif** — la méthode rend `DeleteOutcome` (nombre demandé, UID déjà absents). Le bilan nomme les absents `not_found` et les retire des succès. `DELETE …/emails/bulk` rend toujours le nombre demandé.

**Consommateurs** :
- client-angular, recherche (`mail-search-bulk.service.ts`, `mail-search-bulk-labels.ts`) : « 1 message mis à la Corbeille » → « 0 message mis à la Corbeille, 1 en échec », sans « Réessayer » — inchangé. Lu dans le code, non exécuté.
- api-mcp, `delete_messages` (`Tools/TrashTools.cs`) : absent annoncé fait, avec une annulation impossible → en échec, `not_found` — inchangé. **Oublié par la contre-analyse**, qui ne citait que weda2.
- client-mobile : n'appelle pas `bulk-actions`. client-blazor, client-mobile et client-angular appellent `DELETE …/emails/bulk` : réponse inchangée.
- `contract_impact.py check` : aucun impact pour les trois consommateurs suivis.

**Tests** :
- Intégration (règle 1b), `FolderOperationsEndToEndTests.PartialMove.cs`, vrai Dovecot et second client IMAP : `BulkTrash_AMessageMovedElsewhereByAnotherClient_…` rouge sur le code d'avant (succès attendu 1, reçu 2) et par mutation, verte après. `BulkDelete_…_StaysIdempotent` : garde-fou, vert avant et après.
- Unitaires : `BulkMailActionServiceTests.AMessageTheServerNoLongerFinds_…` (rouge par mutation), `ImapServiceCoverageTests.DeleteEmailsAsync_ToTheTrash_…`, `ServiceImplementationTests.DeleteEmailsAsync_WhenTheMailServerIsDown_KeepsTheUnavailableStatus`. Pas de rouge vu pour les deux derniers : le premier ne compile pas sur l'ancien type, le second garde un statut déjà juste.
- Preuve BugHunter reprise telle quelle : rouge par mutation, verte après.
- Mutation : `AlreadyGoneUids.Take(0)` → un rouge sur chacune des trois suites ; retirée.

**Suite complète** (db635ebf) — domain 432, infrastructure 773, application 5 193, api 1 556, integration 1 792 (+17 ignorés), 0 échec. Build : 0 erreur, 0 avertissement.

**Reste connu** — la trace d'audit d'un message déjà absent reste « Succès » (détail « already absent »), alors que le déplacement la met en échec depuis task-597 : règle 14, hors du correctif léger. Un message rangé ailleurs entre la recherche sur le serveur et le MOVE reste compté en succès.

Serena : non utilisé (correctif localisé par lecture directe), repli git grep.

**Prévention (règle d'or)** — `conventions/csharp.md`, entrée `verdict-du-serveur-imap`, occurrence 2.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/455 (`awaiting-human-merge`)

## Timings

*(généré par `tools/timing/report.sh --task task-621 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /contre-analyse | ok | 2 min 41 s | — | — | — | développer, mineur, occasionnel |
| /correctif | ok | 21 min 09 s | 2 (16 s) | 6 (14 min 57 s) | — | api-mail 2B/6T |
| /merge | failed | 1 min 26 s | — | — | — | nuit e2e 2026-12-27 rouge |
| **Total cycle** | | **25 min 17 s** | **2 (16 s)** | **6 (14 min 57 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-27, par `/merge 621 --i-tested`.
- **api-mail** #455 : squash `1caffbf1f77a3d007d58c9fa0569a6596ea1228f`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52147089228
- **Nuit e2e** : la dernière nuit complète (2026-12-27) est rouge et refusait le merge (`nightly.py merge-check`, code 1).
  Garde levée par **décision humaine explicite du 2026-12-27** (« force /merge »), pour task-616 et task-621 seulement.
  Cause connue : plafond IMAP du banc, api-mail #456 encore ouverte. La nuit reste rouge jusqu'à une nuit complète verte.
- **Contrôle après merge**, 616 et 621 réunies sur `develop` (`1caffbf1`) : build sans erreur, tests ciblés verts (application
  350, api 206, intégration 223, 1 ignoré). La suite complète et `/e2e` n'ont pas été rejoués sur cet assemblage.
- Branche de la task supprimée, distante et locale. Aucune branche staging.
