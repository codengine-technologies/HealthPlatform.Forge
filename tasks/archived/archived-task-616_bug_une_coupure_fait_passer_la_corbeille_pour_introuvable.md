# task-616 — [BUG] Une coupure fait passer la Corbeille pour introuvable

**Repos**: api-mail, client-angular
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-9f2d1aa393836d3a (P2)
**Contre-analyse**: registre — 2026-12-26 (mineur, rare) ; décision humaine du 2026-12-26 : développer, élargie au constat voisin weda2

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous souhaitez déplacer un seul message de votre Boîte de réception vers la Corbeille. Elle figure dans la liste des dossiers, mais son enregistrement local reste à faire.

### Le problème

Dans la simulation, une coupure interrompt la vérification de la Corbeille. La messagerie la déclare introuvable avant de commencer le déplacement.

### Le risque pour vous

Vous pourriez perdre du temps à chercher la Corbeille et reporter le classement.

### Le comportement attendu

La messagerie devrait signaler une panne temporaire et vous permettre de réessayer.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer cette situation dans une boîte fictive.
2. Faites-lui simuler le déplacement individuel du message 7 de la Boîte de réception vers la Corbeille, sans utiliser la suppression.
3. Faites interrompre la vérification du dossier et relever le motif du refus.
4. Une fois la liaison rétablie, faites répéter la demande sans recréer la Corbeille.

### Niveau de preuve

Lors de l’essai simulé, la coupure a donné la même réponse qu’un dossier absent. La nouvelle demande a été acceptée. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-9f2d1aa393836d3a).

## Contre-analyse (2026-12-26)

Relecture du code sur `origin/develop` d'api-mail (229d86c6, le SHA de la preuve) : le défaut de code est réel. `ImapFolderService.IsPersonalFolderAsync` (`ImapFolderService.cs:213-217`) change une coupure en `Error`, et `FolderPathGuard.EnsureKnownAsync` (`FolderPathGuard.cs:61-75`) lit tout échec autre que `Unavailable` comme un dossier absent.

- **Q1 — Déclencheur.** Il faut deux conditions à la fois. (1) Le dossier visé est affiché mais absent de la table des dossiers. La liste est mise en cache puis enregistrée dans la même requête (`ImapService.cs:289,304`), donc la fenêtre va d'une écriture à l'autre ; elle ne dure (cache de 5 min, `RedisKeys.cs:292`) que si l'enregistrement en base a échoué. Un dossier créé dans l'application est enregistré aussitôt (`ImapFolderService.cs:408`). INBOX n'est jamais vérifiée. (2) La messagerie coupe pendant la seule lecture de contrôle, après une connexion réussie ou réutilisée ; si la connexion elle-même échoue, le 503 est déjà rendu. Comptage sur les 4 bases de boîte de la VM de ce couloir (41 messages) : 0 message dont le dossier manque dans la table. Échantillon petit, indicatif seulement. Fréquence : **rare** (la coupure seule est occasionnelle, sa rencontre avec une ligne absente est une double condition).
- **Q2 — Effet à l'écran** (code lu, écran non joué). Aucun client n'annonce « Corbeille introuvable » pour le geste décrit, le déplacement d'un seul message :
  - mobile : le message revient dans la liste avec « Le déplacement n'a pas pu aboutir. », quel que soit le statut (`mail-list.component.ts:285-287`, `mail-detail.component.ts:855-858`) ;
  - weda2, menu « Déplacer » : rien ne s'affiche, ni en 404 ni en 503 `MAIL_SERVER_UNAVAILABLE` (`mail-detail.component.ts:2639` sans gestion d'erreur ; `error.interceptor.ts:102-168` ; `global-error.handler.ts`, `getUserMessage`). Le message reste à sa place ;
  - weda2, glisser-déposer : « Le déplacement a échoué. Veuillez réessayer. » dans les deux cas (`mail-list.component.ts:1690`) ;
  - Blazor : message d'échec fixe (`MailDetailComponent.razor:895`).

  Seul le déplacement **groupé** du mobile affiche le détail rendu par le serveur (`inbox.page.ts:1412`), donc « Folder not found. ». Le correctif d'api-mail seul ne changerait rien à l'écran pour le geste de la fiche.
- **Q3 — Voisins de même cause.** Le contrôle est commun : déplacement groupé, création d'un sous-dossier (`MailController.cs:2081,2214`) et toutes les routes `[KnownFolder]` (`KnownFolderAttribute.cs:27`). Dans le même `if`, une session PSC expirée (`Unauthorized`) devient aussi un 404, sous la même condition de ligne absente ; l'annulation de la requête également, au lieu de 499. `ImapFolderService.GetFoldersAsync` et `ExecuteFolderSearchAsync` ont le même `catch` qui perd la panne.
- **Q4 — Chemin sensible.** Cette garde protège l'accès aux dossiers hors de la boîte (task-474) : un correctif doit rester fermé, donc refuser aussi en cas de panne. Rendre le 401 au lieu du 404 touche le rafraîchissement de session des clients.
- **Q5 — Test fourni.** Contrôleur et gestionnaire d'erreurs appelés en mémoire, dépôt de dossiers simulé, sans HTTP ni PostgreSQL : c'est une preuve, pas le test de non-régression (règle 1b).

**Gravité** : mineur (aucune perte, le geste se refait). **Fréquence** : rare. **Issue de la matrice** : registre. **Verdict** : registre. Aucun doublon trouvé (tasks et registre).

**Si le défaut est repris** : dans `IsPersonalFolderAsync`, laisser remonter l'annulation et classer la coupure par `MailServerOutage.IsUnreachable` en `MailServerOutage.Unreachable<bool>()` ; dans la garde, ne répondre 404 que sur une lecture aboutie. Preuve par `ScriptedImapClientWrapperFactory.CutSession`, ligne de dossier absente de la vraie base.

**Constat voisin, entré dans cette fiche (décision humaine du 2026-12-26)** : dans weda2, l'échec d'un déplacement par le menu (un message ou plusieurs, `mail-detail.component.ts:2639`, `mail-list.component.ts:1398-1403`) n'affiche rien, quelle que soit la cause codée par api-mail. Il ne dépend pas de la ligne absente, donc un médecin a plus de chances de le rencontrer.

**À corriger avec cette task** : dans weda2, un déplacement par le menu qui échoue (un message ou plusieurs) dit au médecin que le déplacement n'a pas abouti, avec le message adapté à la cause renvoyée par api-mail (serveur injoignable, dossier introuvable, autre échec), comme le glisser-déposer. Preuve par spec de composant, vue rouge sur le code d'avant.

## Titre
[BUG] Une coupure fait passer la Corbeille pour introuvable

## Sévérité
MINOR — Fréquence : rare. Lors d’une première mise à jour des dossiers, la liste peut être disponible en cache avant son enregistrement local. Il faut qu’un déplacement vise alors la Corbeille encore absente de la table et que la lecture de contrôle soit interrompue.
Écran : non vérifié.
Démontré en mémoire : le service indique un dossier introuvable et ne commence pas le déplacement. Une fois la lecture rétablie, il accepte le même chemin. Risque : le médecin pourrait chercher à retrouver la Corbeille et différer le classement. Aucune perte de message démontrée.

## Fonctionnalité concernée
Déplacer un message de la Boîte de réception vers la Corbeille. (api-mail)

## Description du problème
La liste en cache contient la Corbeille, sa ligne locale manque et la messagerie cesse de répondre pendant la relecture des dossiers qui précède le déplacement.

La réponse indique 404 NOT_FOUND avec « Folder not found. ». La même destination est acceptée à la reprise simulée.

## Impact utilisateur et métier
Fréquence : rare. Lors d’une première mise à jour des dossiers, la liste peut être disponible en cache avant son enregistrement local. Il faut qu’un déplacement vise alors la Corbeille encore absente de la table et que la lecture de contrôle soit interrompue.
Écran : non vérifié.
Démontré en mémoire : le service indique un dossier introuvable et ne commence pas le déplacement. Une fois la lecture rétablie, il accepte le même chemin. Risque : le médecin pourrait chercher à retrouver la Corbeille et différer le classement. Aucune perte de message démontrée.

## Prérequis de reproduction
Boîte fictive en ligne. Faire préparer par l’équipe de test une liste en cache contenant INBOX et Trash, une Corbeille présente sur le serveur simulé mais sans ligne locale, et un message fictif de numéro 7 en réception.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans le test en mémoire, vérifier le mode en ligne et la validité du modèle. Contrôler explicitement la source INBOX. Lire la liste sans forcer son actualisation et vérifier que l’unique Corbeille a pour chemin Trash et que sa ligne locale manque.
2. Pour chaque demande, vérifier dans le montage que l’équipe appelle directement MailController.MoveEmailAsync avec la source INBOX, le numéro 7 et la destination dans TargetFolderPath. Écarter la suppression et le déplacement groupé. Aucun geste à l’écran n’est requis.
3. Comme témoin, viser le dossier fictif Absent avec une lecture complète des dossiers personnels. Relever le statut et le détail du refus.
4. Viser Trash et simuler, après connexion réussie, une coupure pendant la relecture des dossiers personnels. Vérifier que cette lecture a été interrompue, puis relever le statut et le code produits par GlobalExceptionHandler. Contrôler les appels d’accès aux dossiers et la libération du verrou avant la reprise.
5. Rétablir la lecture et renouveler le déplacement unitaire de INBOX, message 7, vers Trash sans recréer le dossier. Relever le résultat et le numéro renvoyé.

## Résultat observé
La réponse indique 404 NOT_FOUND avec « Folder not found. ». La même destination est acceptée à la reprise simulée.

## Résultat attendu
Le service signale l’indisponibilité temporaire de la messagerie (503 MAIL_SERVER_UNAVAILABLE). Le déplacement reste à faire et peut être demandé de nouveau.

## Critères d'acceptation
Coupure pendant la vérification : statut 503 et code MAIL_SERVER_UNAVAILABLE, aucun déplacement lancé. Dossier véritablement absent sur une liste complète : statut 404. Après rétablissement : le déplacement de 7 vers Trash réussit avec le numéro 17 fourni par le serveur simulé.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterVerificationCorbeilleTests.UneCoupurePendantLaVerificationNeSignalePasLaCorbeilleAbsente dans tests/mss.mail.api.tests/BugHunterVerificationCorbeilleTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterVerificationCorbeilleTests.cs b/tests/mss.mail.api.tests/BugHunterVerificationCorbeilleTests.cs
new file mode 100644
index 00000000..119248ce
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterVerificationCorbeilleTests.cs
@@ -0,0 +1,150 @@
+using System.Text.Json;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Net.Imap;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.Application;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterVerificationCorbeilleTests
+{
+    [Fact]
+    public async Task UneCoupurePendantLaVerificationNeSignalePasLaCorbeilleAbsente()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", IsOnlineMode = true };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var dossiers = Substitute.For<IFolderRepository>();
+        dossiers.GetFolderByPathAsync(Arg.Any<string>()).Returns((mss.mail.Domain.Entities.MailDb.MailFolder?)null);
+        var messages = Substitute.For<IMailRepository>();
+        messages.GetTagFoldersAsync().Returns(new List<FolderDto>());
+        messages.GetMailAsync("INBOX", 7u, MailBuildType.Header).Returns(new MailDto { FolderPath = "INBOX", Uid = 7 });
+        var cache = Substitute.For<IResilientCacheService>();
+        cache.GetAsync<List<FolderDto>>(Arg.Any<string>(), Arg.Any<CancellationToken>()).Returns(new List<FolderDto>
+        {
+            new() { Path = "INBOX", Type = FolderType.Inbox, Count = 2 },
+            new() { Path = "Trash", Type = FolderType.Trash }
+        });
+
+        var reception = Substitute.For<IMailFolder>();
+        reception.FullName.Returns("INBOX");
+        var corbeille = Substitute.For<IMailFolder>();
+        corbeille.FullName.Returns("Trash");
+        corbeille.Attributes.Returns(FolderAttributes.Trash);
+        var espace = new FolderNamespace('/', string.Empty);
+        using var client = Substitute.For<IImapClientWrapper>();
+        client.PersonalNamespaces.Returns(new FolderNamespaceCollection { espace });
+        client.Capabilities.Returns(ImapCapabilities.Move | ImapCapabilities.UidPlus);
+        client.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(reception);
+        client.GetFolderAsync("Trash", Arg.Any<CancellationToken>()).Returns(corbeille);
+        reception.MoveToAsync(new UniqueId(7), corbeille, Arg.Any<CancellationToken>())
+            .Returns(Task.FromResult<UniqueId?>(new UniqueId(17)));
+        reception.CopyToAsync(new UniqueId(7), corbeille, Arg.Any<CancellationToken>())
+            .Returns(Task.FromResult<UniqueId?>(new UniqueId(17)));
+        var incident = new IOException("Coupure simulée");
+        var panne = false;
+        var interruptions = 0;
+        client.GetFoldersAsync(espace, StatusItems.None, false, Arg.Any<CancellationToken>()).Returns(_ =>
+        {
+            if (!panne) return Task.FromResult<IList<IMailFolder>>([reception, corbeille]);
+            interruptions++;
+            return Task.FromException<IList<IMailFolder>>(incident);
+        });
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        var journal = Substitute.For<IAuditService>();
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, messages,
+            Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), dossiers, connexion, Substitute.For<IIheXdmProcessingService>(),
+            Substitute.For<IEmailBuildingService>(), journal, Substitute.For<IHtmlBodySanitizer>());
+        var classement = new ImapFolderService(NullLogger<ImapFolderService>.Instance, connexion,
+            new ImapFolderStores(cache, dossiers, messages), contexte, journal, sessions);
+        var garde = new FolderPathGuard(dossiers, classement, contexte, NullLogger<FolderPathGuard>.Instance);
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, messages, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, messages, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var marques = Substitute.For<IEmailFlagService>();
+        var controleur = new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), marques),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), marques, classement, Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), journal, messages, contexte);
+        await using var services = new ServiceCollection().AddLogging().AddProblemDetails().BuildServiceProvider();
+        var erreurs = new GlobalExceptionHandler(services.GetRequiredService<IProblemDetailsService>(),
+            NullLogger<GlobalExceptionHandler>.Instance);
+
+        async Task<(int Statut, string? Code, string? Detail)> Refus(string cible)
+        {
+            var http = new DefaultHttpContext { RequestServices = services };
+            http.Request.Method = "PUT";
+            http.Request.Path = "/api/v1/Mail/folders/INBOX/emails/7/move";
+            controleur.ControllerContext = new ControllerContext { HttpContext = http };
+            using var corps = new MemoryStream();
+            http.Response.Body = corps;
+            var erreur = await Record.ExceptionAsync(() => controleur.MoveEmailAsync(
+                "INBOX", 7, new MoveEmailDto { TargetFolderPath = cible }, garde, ct));
+            Assert.NotNull(erreur);
+            var traite = await erreurs.TryHandleAsync(http, erreur, ct);
+            Assert.True(traite);
+            using var json = JsonDocument.Parse(corps.ToArray());
+            var racine = json.RootElement;
+            return (http.Response.StatusCode, racine.GetProperty("code").GetString(), racine.GetProperty("detail").GetString());
+        }
+
+        Assert.True(mode.IsOnlineMode);
+        Assert.True(controleur.ModelState.IsValid);
+        await garde.EnsureKnownAsync("INBOX", ct);
+        var liste = await controleur.GetFoldersAsync(false, ct);
+        var succes = Assert.IsType<OkObjectResult>(liste);
+        var chemins = Assert.IsType<List<FolderDto>>(succes.Value);
+        var cible = Assert.Single(chemins, d => d.Type == FolderType.Trash);
+        Assert.Equal("Trash", cible.Path);
+        var ligne = await dossiers.GetFolderByPathAsync(cible.Path);
+        Assert.Null(ligne);
+        Assert.True(MailServerOutage.IsUnreachable(incident));
+
+        // Témoin négatif : le serveur répond et le dossier demandé est réellement absent.
+        var absent = await Refus("Absent");
+        Assert.Equal(404, absent.Statut);
+        Assert.Equal(NotFoundMessages.Folder, absent.Detail);
+        Assert.Equal(0, interruptions);
+        await client.Received().GetFoldersAsync(espace, StatusItems.None, false, Arg.Any<CancellationToken>());
+
+        panne = true;
+        var refus = await Refus(cible.Path);
+        Assert.True(interruptions > 0);
+        await client.DidNotReceive().GetFolderAsync(Arg.Any<string>(), Arg.Any<CancellationToken>());
+        Assert.Null(sessions.GetCurrentLockHolder(contexte));
+
+        // Le même chemin redevient utilisable sans recréer de dossier.
+        panne = false;
+        var reprise = await controleur.MoveEmailAsync("INBOX", 7, new MoveEmailDto { TargetFolderPath = cible.Path }, garde, ct);
+        var deplacement = Assert.IsType<OkObjectResult>(reprise);
+        Assert.Equal(17, deplacement.Value);
+        Assert.True(refus.Statut == 503 && refus.Code == MailUnavailabilityCodes.MailServerUnavailable,
+            $"Vérification de la Corbeille interrompue : attendu 503 MAIL_SERVER_UNAVAILABLE, obtenu {refus.Statut} {refus.Code}. {refus.Detail}");
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterVerificationCorbeilleTests.UneCoupurePendantLaVerificationNeSignalePasLaCorbeilleAbsente`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Vérification de la Corbeille interrompue : attendu 503 MAIL_SERVER_UNAVAILABLE, obtenu 404 NOT_FOUND. Folder not found. ».

## Analyse technique
Dans api-mail, MailController.GetFoldersAsync et ImapService.HandleFolderCacheHitAsync rendent la liste simulée. La coexistence d’une liste et d’une table incomplète est une précondition injectée. ImapService.cs:289,304,354-371,487 montre l’écriture du cache avant la persistance et la lecture du cache sans insertion. La survenue de ce décalage en production n’est pas mesurée. Sur PUT /api/v1/Mail/folders/INBOX/emails/7/move, MailController.cs:2177 vérifie la destination de dtos-mss/MoveEmailDto.cs:13. Après connexion réussie, l’appel de lecture d’ImapFolderService.cs:205 reçoit une IOException simulée, convertie en Error aux lignes 213-217. FolderPathGuard.cs:61-75 lève alors NotFoundException. GlobalExceptionHandler.cs:149-154,222-225 produit la réponse. Contrôleur et gestionnaire appelés en mémoire, vérification de la source explicite, sans routage HTTP ni client graphique. La reprise atteint ImapFolderService.MoveEmailAsync et renvoie le numéro simulé. Le geste exact du client et le contenu final de la boîte ne sont pas établis.

Contrat vérifié dans api-mail, src/Application/Services/Interfaces/IImapFolderService.cs:19-23 (lecture), src/Application/Session/MailServerOutage.cs:32-46 et DeadSessionPolicy.cs:28-32 (coupure de lecture), src/Application/Services/Folders/FolderPathGuard.cs:59-75 et tests/mss.mail.application.tests/Services/Folders/FolderPathGuardTests.cs:80-86, AnUnreachableServer_IsUnavailable_NotNotFound. Le statut 503 est fixé dans src/Api/ErrorHandling/GlobalExceptionHandler.cs:153-154. Invariant — Si la vérification du dossier est interrompue par une panne de messagerie, le service doit signaler une indisponibilité. Seule une vérification aboutie peut établir l’absence du dossier dans ce parcours en ligne.

## Pistes de correction
Conserver la distinction entre coupure de lecture et absence de la cible lors de la vérification du dossier. Vérifier séparément le comportement lorsque le serveur répond avec une liste complète.

## Recette après correction
Sur le service simulé, comparer les trois réponses pour le message 7 de INBOX. Avec la liste complète, la destination Absent doit donner 404 avec le détail « Folder not found. » et aucune interruption. Pour Trash, après au moins une interruption de lecture, exiger 503 et le code MAIL_SERVER_UNAVAILABLE. Avant la reprise, vérifier qu’aucun appel à GetFolderAsync par chemin n’a eu lieu et que le verrou est libre. Une fois la lecture rétablie, la même demande vers Trash doit renvoyer un résultat OK avec le numéro simulé 17. Ce contrôle porte sur la réponse du service et ne vérifie pas le contenu final des dossiers.

## Traçabilité
Finding BH-9f2d1aa393836d3a, investigation cfb5de3fbbd24b3d8209e18c2e1a4947, unité 090d15a67f0fb458635230122378c7c7d120c279fbee84c914575f8c06a8a946, détection 2026-12-25.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/cfb5de3fbbd24b3d8209e18c2e1a4947.json, state/proofs/54677f25bbe240a5a26c43330d8eaf96.json.

## Objectif
Le service signale l’indisponibilité temporaire de la messagerie (503 MAIL_SERVER_UNAVAILABLE). Le déplacement reste à faire et peut être demandé de nouveau.

## Definition of Done
- [x] Reprendre mss.mail.api.tests.BugHunterVerificationCorbeilleTests.UneCoupurePendantLaVerificationNeSignalePasLaCorbeilleAbsente, prouver le rouge initial et le vert après correction.
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterVerificationCorbeilleTests.UneCoupurePendantLaVerificationNeSignalePasLaCorbeilleAbsente

Boîte fictive en ligne. Faire préparer par l’équipe de test une liste en cache contenant INBOX et Trash, une Corbeille présente sur le serveur simulé mais sans ligne locale, et un message fictif de numéro 7 en réception.

1. Dans le test en mémoire, vérifier le mode en ligne et la validité du modèle. Contrôler explicitement la source INBOX. Lire la liste sans forcer son actualisation et vérifier que l’unique Corbeille a pour chemin Trash et que sa ligne locale manque.
2. Pour chaque demande, vérifier dans le montage que l’équipe appelle directement MailController.MoveEmailAsync avec la source INBOX, le numéro 7 et la destination dans TargetFolderPath. Écarter la suppression et le déplacement groupé. Aucun geste à l’écran n’est requis.
3. Comme témoin, viser le dossier fictif Absent avec une lecture complète des dossiers personnels. Relever le statut et le détail du refus.
4. Viser Trash et simuler, après connexion réussie, une coupure pendant la relecture des dossiers personnels. Vérifier que cette lecture a été interrompue, puis relever le statut et le code produits par GlobalExceptionHandler. Contrôler les appels d’accès aux dossiers et la libération du verrou avant la reprise.
5. Rétablir la lecture et renouveler le déplacement unitaire de INBOX, message 7, vers Trash sans recréer le dossier. Relever le résultat et le numéro renvoyé.

Sur le service simulé, comparer les trois réponses pour le message 7 de INBOX. Avec la liste complète, la destination Absent doit donner 404 avec le détail « Folder not found. » et aucune interruption. Pour Trash, après au moins une interruption de lecture, exiger 503 et le code MAIL_SERVER_UNAVAILABLE. Avant la reprise, vérifier qu’aucun appel à GetFolderAsync par chemin n’a eu lieu et que le verrou est libre. Une fois la lecture rétablie, la même demande vers Trash doit renvoyer un résultat OK avec le numéro simulé 17. Ce contrôle porte sur la réponse du service et ne vérifie pas le contenu final des dossiers.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-616.md.

Empreinte BugHunter 9f2d1aa393836d3a7a8a327f606d4de322bb925c16628d92e0b8c0438a0e15b4

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Services/Folders/FolderPathGuard.cs`, `src/Application/Services/Implementation/ImapFolderService.cs`.

## Timings

*(généré par `tools/timing/report.sh --task task-616 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /correctif | skipped | 40 s | — | — | — | bascule /develop : deux défauts |
| /contre-analyse | ok | 1 min 37 s | — | — | — | registre, mineur, rare |
| /develop | ok | 46 min 33 s | 11 (6 min 06 s) | 18 (1 h 31 min) | — | api-mail 9B/15T, client-angular 2B/3T |
| /review-code | ok | 1 min 04 s | — | — | — | — |
| /sonar | ok | 46 min 57 s | 1 (1 min 57 s) | 5 (42 min 39 s) | 2 (1 min 21 s) | api-mail 1B/5T |
| /mutation | skipped | 20 min 08 s | — | — | — | mutation ×1 (20 min 01 s), outillage en échec |
| /lint-angular | ok | 51 s | — | — | — | — |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 05 s | — | — | — | e2e ×2 (2 min 50 s) |
| /review | ok | 47 s | — | — | — | — |
| **Total cycle** | | **2 h 01 min** | **12 (8 min 04 s)** | **23 (2 h 14 min)** | **2 (1 min 21 s)** | |

Autres commandes mesurées : lint ×1 (46 s)

## Branches
- `api-mail` (pushed) : fix/hpf-task-616-bug-une-coupure-fait-passer-la-corbeille
- `client-angular` (pushed, TFS) : fix/hpf-task-616-bug-une-coupure-fait-passer-la-corbeille — depuis feature/nova-mss-weda-integration

## Develop log

- **Mode** : demandé en `/correctif` (décision humaine du 2026-12-26), basculé en `/develop` avant tout code. Condition non tenue : « un seul défaut ». La fiche élargie en porte deux, de causes distinctes, dans deux dépôts (statut perdu dans api-mail, échec sans message dans weda2). Le champ `**Correctif léger**` n'a pas été posé.
- **Lectures avant le code** : `conventions/csharp.md` (« Panne de messagerie »), `conventions/angular.md`, `conventions/e2e.md` ; écrans qui consomment les routes touchées : mobile (échec déjà annoncé, texte fixe ou explication du serveur), Blazor (texte d'échec fixe), weda2 (menus muets, glisser-déposer au texte fixe) ; api-mcp n'appelle aucune route de déplacement.
- Serena : indisponible (serveur intermittent), repli git grep
- frontend-design : appliqué (libellés : une phrase dit ce qui n'a pas abouti, la cause et quoi faire ; aucun écran, style ni couleur nouveaux)
- **api-mail** : la garde des dossiers ne répond 404 que sur une lecture aboutie. Coupure → 503 `MAIL_SERVER_UNAVAILABLE`, avec le texte fixe des lectures ; session PSC expirée → 401 ; annulation → 499 ; autre échec → 500. L'accès reste refusé dans tous les cas (task-474).
- **client-angular** : les deux menus et le glisser-déposer partagent `core/utils/move-error.util.ts` (messagerie injoignable, message ou dossier introuvable, autre échec). Le 404 de l'API ne dit pas toujours lequel manque : le texte cite les deux.
- **Contrats** (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact
  - client-angular : aucun impact
- **Preuves rouges puis vertes** :
  - Preuve déplacée : `BugHunterVerificationCorbeilleTests` → `Controllers/V1/FolderVerificationOutageTests.cs`, même méthode. Rouge : « attendu 503 MAIL_SERVER_UNAVAILABLE, obtenu 404 NOT_FOUND ».
  - Unitaires api-mail : 6 rouges avant correctif (`FolderPathGuardTests`, `ImapFolderServiceTask474Tests`). Le test qui figeait l'annulation en `Error` affirme désormais qu'elle remonte (règle 12).
  - Intégration (`FolderOperationsEndToEndTests.FolderGuardOutage.cs`, vraie pile HTTP, Dovecot, PostgreSQL) : déplacement seul, groupé, création de sous-dossier et lecture d'un dossier reçoivent 503 (rouge : 404), puis aboutissent une fois la session rendue ; annulation 499 (rouge : 404) ; session PSC expirée 401 (rouge : 404 ; seule la connexion à l'opérateur y est simulée, le Dovecot du banc n'ayant pas de session PSC).
  - Composants weda2 : 3 causes × 3 entrées, 8 rouges avant correctif.
  - E2E-MAIL-007 v1 : vert ; rouge avec l'ancien composant de lecture, puis avec l'ancien composant de liste.
- **Passe qualité** : `bulkMoveToFolder` et le glisser-déposer fusionnés en `moveMails` ; attente 499 partagée entre deux tests ; commentaires allégés. Écartés, hors périmètre : partager `ReadFailure` entre `ImapService`, `MailExportService` et `ImapFolderService` ; une fabrique commune des notifications d'échec ; ne pas relire la liste après un 503.
- **Vu, non corrigé** : une coupure **pendant** le déplacement lui-même (dossier déjà connu) rend toujours 500, donc « Le déplacement a échoué. Veuillez réessayer. ». `ImapFolderService.GetFoldersAsync` et `ExecuteFolderSearchAsync` perdent aussi la panne ; aucune route ne les appelle (recherche `git grep`).
- **Suites** : client-angular vert (suite complète, build de production). api-mail : 4 projets sur 5 verts au premier passage (intégration : 1 755 verts, 18 ignorés). Un rouge dans `mss.mail.application.tests` : `Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime`, test de durée sans lien avec la task, mesuré à 13,8 s pendant que la suite Angular tournait en parallèle. Projet rejoué en entier, seul, mêmes binaires : 5 103 verts, 1 ignoré.

### Reprise 1 après /review

- **B1** : trois tests d'intégration ajoutés dans `FolderOperationsEndToEndTests.FolderGuardOutage.cs`, sur la vraie pile, seule la connexion à l'opérateur étant simulée. **Changements de statut de la task, jusque-là non cités** : autre échec de lecture → 500 `UNEXPECTED_ERROR` sans détail technique ; jeton refusé par l'opérateur → 503 `MAIL_SERVER_AUTH_REFUSED` ; session PSC d'une autre personne → 403 `PSC_IDENTITY_CONFLICT`. Les trois rendaient 404. Vus rouges sur `FolderPathGuard` et `ImapFolderService` d'`origin/develop` (statut inattendu), verts ensuite.
- **S1** : `moveEmail` et `bulkMoveEmails` portent `MSS_SILENT_READ`, que `errorInterceptor` lit déjà (sa spec prouve qu'il ne notifie rien). Deux specs vues rouges sans la marque. Les deux seuls appelants affichent l'échec eux-mêmes ; le 401 reste traité par `authInterceptor`.
- **S3** : le sous-dossier créé après la coupure est ouvert par un autre client IMAP.
- **Suites complètes après la reprise** : client-angular vert, build compris ; api-mail 9 614 tests verts, 19 ignorés, 0 rouge.
- Serena : non utilisé dans cette reprise (appelants déjà listés par la revue), `git grep`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (6 recherches), complété par `git grep` pour les harnais d'intégration.
Contrats : api-mcp, client-mobile, client-angular, aucun impact. Code de production jugé correct des deux côtés.
Prouvés par test d'intégration vu rouge : 503 sur déplacement seul, groupé, création de sous-dossier et lecture ; 499 ; 401. weda2 : E2E-MAIL-007 v1.

#### À corriger par la reprise

- **B1 (bloquant, règle 1b)** : deux autres statuts changés par la task n'ont qu'un test unitaire : échec de lecture autre qu'une coupure → 500 au détail fixe, et refus typé de la connexion (`MAIL_SERVER_AUTH_REFUSED` → 503, identité PSC → 403). Avant : 404. Tests d'intégration à ajouter, vus rouges, et changement à citer au Develop log.
- **S1 (non bloquant)** : sur un 500, `errorInterceptor` affiche déjà un message ; le menu de weda2 en ajoute un second.
- **S3 (non bloquant)** : la création de sous-dossier rejouée n'affirme que le 200, pas l'existence du dossier.

#### Notés, non corrigés

- **S2** : sélection sur plusieurs dossiers, « n'a pas abouti » peut être inexact si un dossier est passé avant l'échec d'un autre. Préexistant au glisser-déposer.

#### Arbitrage humain

- Une coupure **pendant** le déplacement lui-même (dossier déjà connu) rend toujours 500 : le médecin lit « Le déplacement a échoué », sans la cause. Hors périmètre de la fiche. Recommandation : une task de suite.

### Passage 2 (revue anticipée) — APPROVED

`approved at` : api-mail `5a8912c1`, client-angular `df51ce50`.
Relecteur : `reviewer`. Serena : utilisé (3 recherches), complété par `git grep`. Contrats : aucun impact sur api-mcp, client-mobile, client-angular.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Déplacement seul, groupé, création de sous-dossier, lecture : coupure → 503, puis réussite | `SingleMove_…`, `BulkMove_…`, `CreatingASubfolder_…`, `ReadingAFolder_WhenItsCheckIsCut_…` | oui |
| Annulation → 499 | `AFolderCheckCancelledByTheClient_…` | oui |
| Session PSC expirée → 401 | `ReadingAFolder_WhenItsCheckFindsNoPscSession_…` | oui |
| Autre échec → 500 sans détail | `ReadingAFolder_WhenItsCheckFailsForAnotherReason_…` | oui |
| Jeton refusé → 503 typé ; identité PSC → 403 | `…WhenTheOperatorRefusesTheToken_…`, `…WhenThePscSessionBelongsToSomeoneElse_…` | oui |
| weda2 : l'échec par le menu dit sa cause | E2E-MAIL-007 v1 | oui |

B1, S1 et S3 corrigés, aucune récidive.
- **S4 (suggestion, non appliquée)** : un refus durable (jeton refusé, session d'une autre personne) dit « Veuillez réessayer ». Hors des trois causes demandées par la fiche.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 99,1 %, 0 issue nouvelle, 0 hotspot, 0 correctif nécessaire. Sur les deux fichiers de la task, le code neuf est couvert à 100 % ; les deux conditions non couvertes viennent d'autres tasks (`ConversationQuoteSplitter`, `HprimReader`).
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Suite complète avec couverture : verte sur `5a8912c1`, 5 rapports (9 614 verts, 0 échec, 19 ignorés).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 100,0 % | 99,1 % | -0,9 (autres tasks, voir plus haut) |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Lint log

- `/lint-angular` : `nx affected -t lint` sur `tag:scope:mss`, 0 erreur dès la première passe, aucune correction. Vert de `/develop` (`df51ce50`) toujours valable.
- `/lint-mobile` : sans objet, client-mobile non touché.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 49 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 47 s |

- Phases : mobile — montage 97 s, suite 44 s, parité 1 s, démontage 2 s ; angular — montage partagé, suite 68 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune. Divergences ouvertes : aucune.
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 1 scénario créé : E2E-MAIL-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-MAIL-007 | 1 | headless | Un déplacement refusé par une messagerie injoignable le dit, puis aboutit | ✅ | — |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 3 (validation finale) — APPROVED

Build et suites : vert de /develop réutilisé (api-mail `5a8912c1`, client-angular `df51ce50`). Aucun commit depuis l'approbation, donc aucun diff à relire. Branches d'intégration déjà contenues, aucune fusion. E2E vert, périmètre socle + E2E-MAIL-007. Contrats : aucun impact sur les trois consommateurs. Fiche sans EPIC : tech-writer sans objet.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/452 (awaiting-human-merge)
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12894 (awaiting-human-merge), à merger après api-mail

## Merged

- 2026-12-27, par `/merge 616 --i-tested`.
- **api-mail** #452 : squash `ae372b36dcfdb27907bf04cf75587b5e033c39ab`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52146319672
- **client-angular** 12894 : squash `72f48c74f000e5b805190ec6259ef93cdc530452` sur `feature/nova-mss-weda-integration`.
- **Nuit e2e** : la dernière nuit complète (2026-12-27) est rouge et refusait le merge (`nightly.py merge-check`, code 1).
  Garde levée par **décision humaine explicite du 2026-12-27** (« force /merge »), pour task-616 et task-621 seulement.
  Cause connue : plafond IMAP du banc, api-mail #456 encore ouverte. La nuit reste rouge jusqu'à une nuit complète verte.
- **Contrôle après merge**, 616 et 621 réunies sur `develop` (`1caffbf1`) : build sans erreur, tests ciblés verts (application
  350, api 206, intégration 223, 1 ignoré). La suite complète et `/e2e` n'ont pas été rejoués sur cet assemblage.
- Branches de la task supprimées. Aucune branche staging.
