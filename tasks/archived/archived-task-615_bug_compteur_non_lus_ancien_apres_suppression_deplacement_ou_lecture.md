# task-615 — [BUG] Le compteur « Non lus » d'un dossier reste ancien après une suppression, un déplacement ou une lecture

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-1
**Reprises**: 2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-dd3c21ebe1dc8d49 (P2)
**Contre-analyse**: élargie — 2026-12-26 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous supprimez sans le lire l’unique message de votre réception, puis changez de messagerie.

### Le problème

Au retour, le décompte indique encore un non-lu pour une réception vide.

### Le risque pour vous

Vous pourriez chercher un courrier déjà supprimé.

### Le comportement attendu

Dès votre retour, la réception devrait compter zéro message et zéro non-lu.

### Comment vérifier la correction

1. Demandez à l’équipe de test deux boîtes fictives en ligne contenant seulement des non-lus, un dans A et deux dans B.
2. Dans A, réglez le compteur de dossier sur « Non lus » et le filtre de liste sur « Tous ».
3. Chargez la liste des dossiers et vérifiez le décompte d’un non-lu.
4. Supprimez ce message sans l’ouvrir. Attendez que l’équipe confirme sa suppression.
5. Contrôlez aussitôt les deux messages de B puis revenez immédiatement dans A avant toute synchronisation ou actualisation.
6. Vérifiez que le compteur de dossier reste sur « Non lus ». Comparez son indication à la réception vide avant puis après « Actualiser ».

### Niveau de preuve

L’essai a relevé un non-lu puis zéro après actualisation, sans vérifier l’écran. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, une seule cause (BugHunter BH-dd3c21ebe1dc8d49, élargie par la contre-analyse) :
un geste sur des messages change les compteurs du serveur, mais l'arbre des dossiers en cache (`RedisKeys.Folder.Metadata`)
garde les anciens. Gestes couverts : suppression (seule ou groupée, vers la Corbeille ou définitive), déplacement (seul ou
groupé), passage à « lu » ou « non lu ». Hors périmètre : « suivi » et « répondu », qui ne changent aucun compteur, et le
nombre total du dossier Envoyés ou Brouillons après un envoi, qu'aucun client n'affiche.

## Contre-analyse (2026-12-26)

Relecture par Claude (`agents/contre-analyse.md`), sur `origin/develop` d'api-mail `229d86c6` (le SHA de la preuve : le
défaut est toujours présent).

- **Q1 — Déclencheur.** Arbre des dossiers en cache (5 min, `RedisKeys.CacheDurations.FolderMetadata`), geste sur un
  message, puis nouvelle lecture de l'arbre sans `refresh`. Le changement de boîte de la fiche est inutile : revenir à la
  messagerie depuis l'accueil suffit (`mss-mail.component.ts:312` côté weda2, `inbox.page.ts:481` côté mobile). La fin
  d'une synchronisation retire l'arbre (`BackgroundSyncService.cs:350`) et borne donc souvent la durée. Aucune base
  interrogée, le défaut ne dépend d'aucune donnée. L'écran n'est touché que si la personne a choisi le compteur
  « Non lus » : le réglage par défaut « À traiter » est recalculé après le cache. **Fréquence : occasionnel.**
- **Q2 — Effet à l'écran.** Vérifié : la pastille du dossier affiche `folder.unreadCount` en mode « Non lus »
  (weda2 `mail-state.service.ts` `badgeCount`, mobile `mail-handling.util.ts:25`). Les clients corrigent le nombre
  eux-mêmes juste après le geste, puis la relecture de l'arbre **remet l'ancien nombre**. Les compteurs de l'accueil
  lisent `folders/INBOX`, pas l'arbre : ils sont justes. Aucun courrier perdu.
- **Q3 — Voisins de même cause.** Task-532 a corrigé les seules actions de dossier (`ForgetFolderTreeAsync`). Restent :
  `ImapService` (`MoveToTrashAsync`, `DeletePermanentlyAsync`, `MoveEmailsToTrashAsync`, `DeleteEmailsFromTrashAsync`),
  `ImapFolderService` (`MoveEmailAsync`, `BulkMoveEmailsAsync`, par `InvalidateMoveCachesAsync`) et
  `FlagPropagationService` (lu / non lu, qui ne retire que `folder:status`). Le passage à « lu » est le plus fréquent.
- **Q4 — Chemin sensible.** Performance (task-229) : le cache de l'arbre évite une lecture IMAP sous le verrou de session.
  Cette lecture tient aujourd'hui en un aller-retour (0,24 s au banc du 2026-11-08, contre 4,77 s avant task-229).
  Précautions : un seul retrait par geste, même groupé ; seulement si le compteur a pu changer ; jamais une relecture
  immédiate de l'arbre ; best-effort, une panne de cache ne défait pas un geste réussi. Ni contrat, ni SQL, ni audit, ni
  migration.
- **Q5 — Test fourni.** IMAP, dépôts et cache simulés : c'est une preuve, pas le test de non-régression. `/develop` la
  reprend, et prouve chaque geste en intégration sur la vraie pile avec l'arbre en cache (modèle :
  `FolderOperationsEndToEndTests.FolderTree`).

Gravité **mineur**, fréquence **occasionnel** → matrice : **task**. Pas de doublon (task-532 archivée : même cache, autres
gestes). Verdict : **élargie**.

## Titre
[BUG] Le compteur « Non lus » d'un dossier reste ancien après une suppression, un déplacement ou une lecture

## Sévérité
MINOR — Fréquence : occasionnel — un médecin qui alterne entre deux messageries peut revenir après avoir supprimé un non-lu, avant la prochaine synchronisation ou l’expiration du cache de cinq minutes. Le parcours de suppression suivi d’un changement de boîte figure dans E2E-MAILBOX-001. Le retour rapide sans actualisation est une condition supplémentaire.
Écran : vérifié dans le code des deux clients (voir Contre-analyse, Q2)
Effet démontré — les deux lectures de la réception donnent des compteurs différents, sans panne. La seconde boîte conserve le numéro testé. Risque — si le client reprend ce compteur, le médecin pourrait chercher un message absent. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Messagerie en ligne, compteurs de la boîte de réception au retour dans une messagerie. (api-mail)

## Description du problème
La liste des dossiers a été chargée en ligne. Après suppression d’un non-lu, elle est redemandée sans actualisation forcée avant expiration ou invalidation du cache de la boîte.

La liste des dossiers renvoie 1 message, 1 non-lu et 0 à traiter. La réception ouverte est vide. En forçant la relecture, les trois compteurs valent 0.

## Impact utilisateur et métier
Fréquence : occasionnel — un médecin qui alterne entre deux messageries peut revenir après avoir supprimé un non-lu, avant la prochaine synchronisation ou l’expiration du cache de cinq minutes. Le parcours de suppression suivi d’un changement de boîte figure dans E2E-MAILBOX-001. Le retour rapide sans actualisation est une condition supplémentaire.
Écran : vérifié dans le code des deux clients (voir Contre-analyse, Q2)
Effet démontré — les deux lectures de la réception donnent des compteurs différents, sans panne. La seconde boîte conserve le numéro testé. Risque — si le client reprend ce compteur, le médecin pourrait chercher un message absent. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Deux boîtes fictives en ligne, sans autre activité. Dans INBOX, A contient uniquement le message 7 et B les messages 7 et 8. Tous sont non lus et à traiter. Dans A, choisir « Non lus » pour le compteur de dossier à la place du réglage par défaut « À traiter ». Laisser le filtre de liste sur « Tous ». Avec l’équipe de test, prévoir un cache actif et un retour immédiat avant son expiration, sans arrivée, synchronisation ni actualisation intermédiaire.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Sur l’écran mail de A, vérifier le compteur de dossier « Non lus » et le filtre de liste « Tous ». Charger la liste des dossiers avant la suppression. Faire confirmer par l’équipe de test sa mise en cache et les valeurs de la réception de A (1 message, 1 non-lu, 1 à traiter). Ouvrir la réception et vérifier que seul le numéro 7 est présent.
2. Supprimer ce message sans le lire. Attendre que l’équipe confirme le succès de la suppression unitaire en ligne dans INBOX de A (réponse 200 de DeleteEmailAsync pour le numéro 7). La disparition de la ligne seule ne suffit pas.
3. Passer aussitôt à B. Avec l’équipe, vérifier que les deux messages restent non lus et à traiter et que le numéro 7 est présent. Revenir immédiatement dans A avant toute synchronisation ou actualisation.
4. Au retour, faire relever par l’équipe la première réponse de GetFoldersAsync sans actualisation pour A (entrée INBOX), puis celle de GetFolderAsync pour INBOX. Comparer les totaux et les non-lus, relever « À traiter » dans la première réponse et les numéros dans la seconde. Vérifier séparément que le compteur de dossier reste sur « Non lus » et noter son indication face au contenu de la réception, filtre « Tous ».
5. Seulement après ces relevés, utiliser « Actualiser » sur la liste des dossiers de A. Faire confirmer la relecture forcée par l’équipe et comparer les trois compteurs de la nouvelle entrée INBOX aux valeurs du retour. Noter séparément l’affichage.

## Résultat observé
La liste des dossiers renvoie 1 message, 1 non-lu et 0 à traiter. La réception ouverte est vide. En forçant la relecture, les trois compteurs valent 0.

## Résultat attendu
Dès la première relecture, la réception vide de A compte zéro message et zéro non-lu. « Actualiser » conserve ces valeurs. B garde ses deux messages.

## Critères d'acceptation
Pour chaque geste du périmètre, l'arbre étant en cache avant le geste, la lecture suivante de l'arbre sans actualisation
donne les compteurs du serveur, pour le dossier quitté et pour le dossier d'arrivée. Un geste refusé ne change rien.

La suppression en ligne du numéro 7 de A aboutit avec le statut 200. B conserve deux messages, deux non-lus, deux à traiter et le numéro 7. Au premier retour dans A sans actualisation, l’entrée INBOX de la liste des dossiers compte 0 message, 0 non-lu et 0 à traiter. La réception ouverte ne contient aucun numéro et compte 0 message et 0 non-lu. Après actualisation, les trois compteurs de l’entrée INBOX restent à zéro.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterCompteursRetourBoiteTests.ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour dans tests/mss.mail.api.tests/BugHunterCompteursRetourBoiteTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterCompteursRetourBoiteTests.cs b/tests/mss.mail.api.tests/BugHunterCompteursRetourBoiteTests.cs
new file mode 100644
index 00000000..b82ba858
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterCompteursRetourBoiteTests.cs
@@ -0,0 +1,181 @@
+using System.Text.Json;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Net.Imap;
+using MailKit.Search;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.Application.Constants;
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
+public sealed class BugHunterCompteursRetourBoiteTests
+{
+    [Fact]
+    public async Task ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var cache = new CacheMemoire();
+        const string adresse = "dr.exemple@exemple.test";
+        var premiere = Boite(adresse, cache, [7]);
+        var seconde = Boite("boite-test@exemple.test", cache, [7, 8]);
+
+        async Task<FolderDto> Reception(MailController boite, bool actualiser = false)
+        {
+            var reponse = await boite.GetFoldersAsync(actualiser, ct);
+            var ok = Assert.IsType<OkObjectResult>(reponse);
+            var dossiers = Assert.IsType<List<FolderDto>>(ok.Value);
+            var reception = Assert.Single(dossiers, d => d.Path == "INBOX");
+            return reception;
+        }
+
+        async Task<FolderDto> Ouvrir(MailController boite)
+        {
+            var reponse = await boite.GetFolderAsync("INBOX", ct);
+            var ok = Assert.IsType<OkObjectResult>(reponse);
+            var dossier = Assert.IsType<FolderDto>(ok.Value);
+            return dossier;
+        }
+
+        var avant = await Reception(premiere);
+        Assert.Equal((1, 1, (int?)1), (avant.Count, avant.UnreadCount, avant.ToHandleCount));
+        Assert.True(cache.Contient(RedisKeys.Folder.Metadata(adresse)));
+        var initial = await Ouvrir(premiere);
+        var numero = Assert.Single(initial.Uids);
+        Assert.Equal(7u, numero);
+
+        var suppression = await premiere.DeleteEmailAsync("INBOX", numero, ct);
+        var succes = Assert.IsType<OkObjectResult>(suppression);
+        Assert.Equal(200, succes.StatusCode);
+
+        // Témoin négatif : le même numéro dans la seconde boîte reste présent.
+        var temoin = await Reception(seconde);
+        Assert.Equal((2, 2, (int?)2), (temoin.Count, temoin.UnreadCount, temoin.ToHandleCount));
+        var autre = await Ouvrir(seconde);
+        Assert.Contains(numero, autre.Uids);
+
+        var retour = await Reception(premiere);
+        var contenu = await Ouvrir(premiere);
+        Assert.Empty(contenu.Uids);
+        Assert.Equal((0, 0), (contenu.Count, contenu.UnreadCount));
+        Assert.Equal(0, retour.ToHandleCount);
+        var frais = await Reception(premiere, actualiser: true);
+        Assert.Equal((0, 0, (int?)0), (frais.Count, frais.UnreadCount, frais.ToHandleCount));
+        Assert.Equal((frais.Count, frais.UnreadCount), (retour.Count, retour.UnreadCount));
+    }
+
+    private static MailController Boite(string adresse, IResilientCacheService cache, HashSet<uint> presents)
+    {
+        var contexte = new UserContextInfo { Email = adresse, IsOnlineMode = true };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var sessions = Substitute.For<IMailClientSessionManager>();
+        sessions.AcquireLockAsync(contexte, Arg.Any<string>(), Arg.Any<ILogger>(), Arg.Any<CancellationToken>(),
+                Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(c => ImapLockScope.AcquireAsync(sessions, contexte, c.ArgAt<string>(1),
+                c.Arg<ILogger>(), c.Arg<CancellationToken>()));
+        var connexion = Substitute.For<IImapConnectionService>();
+        var client = Substitute.For<IImapClientWrapper>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        client.Capabilities.Returns(ImapCapabilities.Move | ImapCapabilities.UidPlus);
+        var espace = new FolderNamespace('/', "");
+        client.PersonalNamespaces.Returns([espace]);
+        var reception = Substitute.For<IMailFolder>();
+        reception.CanOpen.Returns(true);
+        reception.Attributes.Returns(FolderAttributes.Inbox);
+        reception.Name.Returns("INBOX");
+        reception.FullName.Returns("INBOX");
+        reception.UidNext.Returns(new UniqueId(9));
+        reception.UidValidity.Returns(1u);
+        reception.Count.Returns(_ => presents.Count);
+        reception.Unread.Returns(_ => presents.Count);
+        reception.SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromResult<IList<UniqueId>>(presents.Order().Select(n => new UniqueId(n)).ToList()));
+        var corbeille = Substitute.For<IMailFolder>();
+        corbeille.Attributes.Returns(FolderAttributes.Trash);
+        corbeille.Name.Returns("Trash");
+        corbeille.FullName.Returns("Trash");
+        var deplaces = 0;
+        corbeille.Count.Returns(_ => deplaces);
+        corbeille.Unread.Returns(_ => deplaces);
+        client.GetFoldersAsync(espace, Arg.Any<StatusItems>(), false, Arg.Any<CancellationToken>())
+            .Returns([reception, corbeille]);
+        client.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(reception);
+        client.GetFolderAsync(SpecialFolder.Trash, Arg.Any<CancellationToken>()).Returns(corbeille);
+        reception.MoveToAsync(new UniqueId(7), corbeille, Arg.Any<CancellationToken>()).Returns(_ =>
+        {
+            if (presents.Remove(7)) deplaces++;
+            return Task.FromResult<UniqueId?>(new UniqueId(1));
+        });
+
+        // Tous les messages fictifs sont non lus et à traiter. Le miroir ne change qu'à la suppression locale.
+        var locaux = presents.ToHashSet();
+        var depot = Substitute.For<IMailRepository>();
+        depot.GetTagFoldersAsync().Returns([]);
+        depot.GetExistingUidsAsync("INBOX").Returns(_ => locaux.ToHashSet());
+        depot.GetMailAsync("INBOX", 7, MailBuildType.Header).Returns(new MailDto { FolderPath = "INBOX", Uid = 7 });
+        depot.DeleteMailAsync("INBOX", 7).Returns(_ =>
+        {
+            locaux.Remove(7);
+            return Task.CompletedTask;
+        });
+        var suivi = Substitute.For<IMailHandlingRepository>();
+        suivi.CountToHandleByFolderAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<CancellationToken>())
+            .Returns(_ => (IReadOnlyDictionary<string, int>)new Dictionary<string, int> { ["INBOX"] = locaux.Count });
+        var dossiers = Substitute.For<IFolderRepository>();
+        var audit = Substitute.For<IAuditService>();
+        var flags = Substitute.For<IEmailFlagService>();
+        var traitement = new MailHandlingService(suivi, Substitute.For<IMailAssignmentRepository>(), flags,
+            audit, contexte, TimeProvider.System, NullLogger<MailHandlingService>.Instance);
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), dossiers, connexion, Substitute.For<IIheXdmProcessingService>(),
+            Substitute.For<IEmailBuildingService>(), audit, Substitute.For<IHtmlBodySanitizer>());
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        return new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), flags, Substitute.For<IImapFolderService>(),
+            Substitute.For<IDraftCacheRepository>(), Substitute.For<IMailCancellationService>(), audit,
+            depot, contexte, traitement);
+    }
+
+    // Les lectures immédiates reçoivent chacune une copie indépendante, comme avec un cache distant.
+    private sealed class CacheMemoire : IResilientCacheService
+    {
+        private readonly Dictionary<string, string> entrees = new();
+        public bool Contient(string cle) => entrees.ContainsKey(cle);
+        public bool IsAvailable => true;
+        public CacheHealthStatus GetHealthStatus() => new(true, 0, null, null, null, 0, 0, 0);
+
+        public Task<T?> GetAsync<T>(string key, CancellationToken cancellationToken = default) =>
+            Task.FromResult<T?>(entrees.TryGetValue(key, out var valeur) ? JsonSerializer.Deserialize<T>(valeur) : default);
+
+        public Task<bool> SetAsync<T>(string key, T item, TimeSpan? absoluteExpireTime = null,
+            TimeSpan? slidingExpireTime = null, CancellationToken cancellationToken = default)
+        {
+            entrees[key] = JsonSerializer.Serialize(item);
+            return Task.FromResult(true);
+        }
+
+        public Task<bool> RemoveAsync(string key, CancellationToken cancellationToken = default) =>
+            Task.FromResult(entrees.Remove(key));
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterCompteursRetourBoiteTests.ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (0, 0)
Actual:   Tuple (1, 1) ».

## Analyse technique
Dans api-mail, MailController.DeleteEmailAsync (src/Api/Controllers/V1/MailController.cs:1386-1400) passe par ServiceImplementation.DeleteEmailAsync puis ImapService.MoveToTrashAsync (src/Application/Services/Implementation/ImapService.cs:3983-4044). Les lignes 1025-1042 et src/Application/Helpers/MailCacheEviction.cs:39-43 laissent intacte la clé Metadata relue aux lignes 233-239. Le commentaire de src/Application/Constants/RedisKeys.cs:283-292 décrit une structure, mais ImapHelper.MapToFolderDto y inclut les compteurs. MailController.ApplyWorkCountsAsync et MailHandlingService.ApplyCountsAsync recalculent « À traiter » après le cache. En production, MailHandlingRepository.CountToHandleByFolderAsync appelle MailHandlingQueries.CurrentGeneration puis ToHandle. Le test appelle les contrôleurs directement avec deux contextes déjà sélectionnés, IMAP et dépôts simulés, cache partagé en mémoire avec copie par sérialisation. Il n’exécute ni SQL, ni sélection interactive, ni délai d’annulation. Le changement de boîte fournit un témoin et ne cause pas l’écart. Une synchronisation ou une actualisation peut le masquer. Aucune panne ni réutilisation de numéro dans une même boîte.

Contrat vérifié dans Dans e2e/scenarios.yml, E2E-FOLDER-008 (1304-1310) documente le compteur de dossier « Non lus », E2E-TRIAGE-001 (1933-1941) le réglage par défaut « À traiter » et E2E-INBOX-001 (130-136) le filtre « Tous ». E2E-FOLDER-005 (1244-1247) et tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.FolderTree.cs:9-11,66-80 illustrent le chargement préalable pour les actions de dossier. E2E-MAILBOX-001 (1507-1516) prévoit un changement pendant le délai d’annulation et une suppression limitée à la réception d’origine. La confirmation avant B et le retour immédiat dans A suivent la preuve fournie, BugHunterCompteursRetourBoiteTests.cs:53-77. Dans src/Api/Controllers/V1/MailController.cs:218-244,284-303,316-332,1365-1400 figurent les deux lectures, l’actualisation, le recalcul des compteurs de travail et la suppression unitaire. Les deux lectures reprennent les mêmes compteurs IMAP dans src/Application/Helpers/ImapHelper.cs:74-83 et src/Application/Services/Implementation/ImapService.cs:905-914. La durée du cache et son invalidation à la synchronisation figurent dans src/Application/Constants/RedisKeys.cs:292 et src/Application/Services/Implementation/BackgroundSyncService.cs:341-352. Invariant — Après la suppression réussie du seul message, sans autre modification, la liste des dossiers et la réception ouverte doivent toutes deux compter zéro message et zéro non-lu.

## Pistes de correction
Précautions de la contre-analyse (Q4) : un seul retrait par geste, best-effort, aucune relecture immédiate de l'arbre.
Vérifier que la suppression unitaire réussie rend aussi les compteurs de l’arborescence de la boîte courante à jour. Comparer avec ForgetFolderTreeAsync, déjà utilisé pour les actions de dossier.

## Recette après correction
Reprendre la recette avec le cache rempli avant la suppression. Accepter si les deux lectures de A donnent immédiatement 0 message et 0 non-lu, si l’actualisation ne change rien et si les deux messages de B restent présents. En non-régression, refaire le passage A vers B puis A sans suppression et retrouver le non-lu de A.

## Traçabilité
Finding BH-dd3c21ebe1dc8d49, investigation f5016b2ba2f64f119fc6d1c490b35d09, unité 131875b947f9647ede06e317f28179585048cd7c53a1f8e3709133ea6c472ad7, détection 2026-12-24.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/f5016b2ba2f64f119fc6d1c490b35d09.json, state/proofs/8c17e5131964450aaa895b943496bfbe.json, state/proofs/f38c11a7b87f4bd7932553ffe3ed61c3.json.

## Objectif
Après une suppression, un déplacement ou un passage à « lu » / « non lu », le compteur « Non lus » des dossiers est juste
dès la lecture suivante, sans « Actualiser ». Cas de la fiche d'origine :
Dès la première relecture, la réception vide de A compte zéro message et zéro non-lu. « Actualiser » conserve ces valeurs. B garde ses deux messages.

## Definition of Done
- [x] Reprendre mss.mail.api.tests.BugHunterCompteursRetourBoiteTests.ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour, prouver le rouge initial et le vert après correction.
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Tests d'intégration sur la vraie pile, arbre en cache avant le geste, vus rouges : suppression seule, suppression groupée, suppression définitive (Corbeille), déplacement seul, déplacement groupé, lu puis non lu ; et un geste refusé qui laisse l'arbre inchangé.
- [x] « Suivi » ne retire pas l'arbre du cache (test unitaire).
- [x] Scénario E2E-FOLDER-010 ajouté au catalogue et implémenté sur client-mobile (requis) et client-angular (requis).
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.api.tests.MailboxFolderCountsAfterDeleteTests.ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour'

Deux boîtes fictives en ligne, sans autre activité. Dans INBOX, A contient uniquement le message 7 et B les messages 7 et 8. Tous sont non lus et à traiter. Dans A, choisir « Non lus » pour le compteur de dossier à la place du réglage par défaut « À traiter ». Laisser le filtre de liste sur « Tous ». Avec l’équipe de test, prévoir un cache actif et un retour immédiat avant son expiration, sans arrivée, synchronisation ni actualisation intermédiaire.

1. Sur l’écran mail de A, vérifier le compteur de dossier « Non lus » et le filtre de liste « Tous ». Charger la liste des dossiers avant la suppression. Faire confirmer par l’équipe de test sa mise en cache et les valeurs de la réception de A (1 message, 1 non-lu, 1 à traiter). Ouvrir la réception et vérifier que seul le numéro 7 est présent.
2. Supprimer ce message sans le lire. Attendre que l’équipe confirme le succès de la suppression unitaire en ligne dans INBOX de A (réponse 200 de DeleteEmailAsync pour le numéro 7). La disparition de la ligne seule ne suffit pas.
3. Passer aussitôt à B. Avec l’équipe, vérifier que les deux messages restent non lus et à traiter et que le numéro 7 est présent. Revenir immédiatement dans A avant toute synchronisation ou actualisation.
4. Au retour, faire relever par l’équipe la première réponse de GetFoldersAsync sans actualisation pour A (entrée INBOX), puis celle de GetFolderAsync pour INBOX. Comparer les totaux et les non-lus, relever « À traiter » dans la première réponse et les numéros dans la seconde. Vérifier séparément que le compteur de dossier reste sur « Non lus » et noter son indication face au contenu de la réception, filtre « Tous ».
5. Seulement après ces relevés, utiliser « Actualiser » sur la liste des dossiers de A. Faire confirmer la relecture forcée par l’équipe et comparer les trois compteurs de la nouvelle entrée INBOX aux valeurs du retour. Noter séparément l’affichage.

Reprendre la recette avec le cache rempli avant la suppression. Accepter si les deux lectures de A donnent immédiatement 0 message et 0 non-lu, si l’actualisation ne change rien et si les deux messages de B restent présents. En non-régression, refaire le passage A vers B puis A sans suppression et retrouver le non-lu de A.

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
- **Sécurité / confidentialité** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-615.md.

Empreinte BugHunter dd3c21ebe1dc8d49a715a5b8dbd2f43c85ed0fc1e5336371f6a12e74add101fa

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-611-hprim-ne-perdre-aucun-patient-et-ne (task-611 en archived-) → develop @229d86c6.

- `api-mail` (pushed) : fix/hpf-task-615-bug-compteur-non-lus-ancien-apres
- `client-mobile` (pushed) : fix/hpf-task-615-bug-compteur-non-lus-ancien-apres — créée par `/develop` (scénario e2e seul, « trou du filet »)
- `client-angular` (pushed, TFS) : fix/hpf-task-615-bug-compteur-non-lus-ancien-apres — depuis feature/nova-mss-weda-integration, créée par `/develop` (scénario e2e seul)

## Develop log

### Changements
- `api-mail` (34f0686a, dabdb528, f401702d) : `MailCacheEviction.RemoveFolderTreeEntryAsync` retire l'arbre des dossiers en cache, à la fin
  de chaque geste qui change un compteur : 4 chemins de suppression (`ImapService`), déplacement seul et groupé
  (`ImapFolderService.InvalidateMoveCachesAsync`), lu / non lu (`FlagPropagationService`, si `InvalidatesCounters`).
  Au mieux : un échec du cache est journalisé (vrai depuis la reprise 1), jamais remonté au geste.
- `client-mobile` (21d796e) et `client-angular` (1e6cb8f2) : scénario E2E-FOLDER-010 seulement, aucun code applicatif.
- Catalogue `e2e/scenarios.yml` : E2E-FOLDER-010 v1, requis sur les deux clients.

### Comportement → test d'intégration → preuve rouge (règle 1b)
Tests de `UseCases/FolderOperationsEndToEndTests.FolderTreeMessages.cs`, vraie pile HTTP, PostgreSQL et Dovecot réels, arbre lu avant et après le geste.

| Comportement | Test | Rouge |
|---|---|---|
| Suppression seule vers la Corbeille | `FolderTree_AfterDeletingTheOnlyUnreadMessage…` + preuve BugHunter | code d'avant : (0,0) attendu, (1,1) lu ; mutation du site 2 |
| Suppression groupée vers la Corbeille | `FolderTree_AfterABulkDelete…` | code d'avant ; mutation du site 4 |
| Suppression définitive, seule et groupée (Corbeille) | `FolderTree_AfterDeletingFromTheTrash…` | code d'avant ; mutation du site 1 (3,3 attendu, 4,4 lu) ; mutation du site 3 (1,1 attendu, 3,3 lu) |
| Déplacement seul et groupé | `FolderTree_AfterMovingMessages…` | code d'avant ; mutation de `InvalidateMoveCachesAsync` |
| Lu puis non lu | `FolderTree_AfterReadingThenUnreading…` | mutation de `FlagPropagationService` (3,2 attendu, 3,3 lu), file du harnais vidée avant lecture |
| Geste refusé : arbre inchangé | `FolderTree_AfterARefusedDeleteAndARefusedMove_StillServesTheCachedTree` | mutations, voir « Reprise 1 » |

- Unitaires : `ImapServiceFolderTreeCacheTests`, `ImapFolderServiceSuccessTests`, `FlagPropagationServiceTests` (« Suivi » ne retire pas l'arbre), rouges sous les mêmes mutations.
- E2E-FOLDER-010, montage `--serve-only` : les 4 appels de suppression retirés, rouge sur les deux clients sur « au retour, la pastille
  compte un message de moins » (5 attendu, 6 lu) ; correctif en place, vert sur les deux (mobile 50,5 s, Angular 40,6 s).

Preuve déplacée : tests/mss.mail.api.tests/BugHunterCompteursRetourBoiteTests.cs → tests/mss.mail.api.tests/MailboxFolderCountsAfterDeleteTests.cs (mss.mail.api.tests.MailboxFolderCountsAfterDeleteTests.ApresSuppressionLaReceptionVideNeComptePlusLeNonLuAuRetour)

### Contrats
- `contract_impact.py check` : code 0. api-mcp : aucun impact. client-mobile : aucun impact. client-angular : aucun impact.

### Qualité et outils
- Passe qualité : diff d'api-mail relu dans la session, sans les quatre agents de `/simplify` (environ 40 lignes de production ; brief : pas de sous-agent). Un commentaire de test reformulé.
- Serena : non utilisé, repli git grep.
- frontend-design : sans objet (aucun gabarit, style ni libellé).

### Prévention (règle d'or)
- `conventions/csharp.md` : `compteur-en-cache-chaque-geste` (2 occurrences : task-532, task-615).
- `conventions/e2e.md` : trou du filet, comblé par E2E-FOLDER-010.

### Anomalie d'outillage
- Voie Angular `--serve-only` : le backend ne s'arrête pas seul en 3 min au démontage (arrêt forcé), deux fois sur deux. Aucun port ni conteneur resté.

### Suites complètes
- `api-mail` : build 0 erreur ; domain 432, infrastructure 766, api 1555, application 5114 (1 ignoré), intégration 1755 (18 ignorés), 0 échec. Vert marqué.
- `client-mobile` : build vert, 2602 tests verts. Vert marqué.
- `client-angular` : build et tests verts (9 tâches Nx sur 13 reprises du cache). Vert marqué.

### Reprise 1 après /review
- **B1, geste refusé** : le test était vert pour deux mauvaises raisons (mêmes nombres à la relecture ; dossier inventé, refusé par `[KnownFolder]` avant
  le service). Il vise maintenant un dossier connu puis supprimé du serveur, avec un message témoin que le cache ignore. Rouge (2,2 attendu, 3,3 lu) quand
  la suppression refusée retire l'arbre, et quand un refus de déplacement est ignoré.
- **S2, coupure après le geste** : `MailCacheEviction.ForgetFolderTreeAfterAsync` entoure l'ordre IMAP des 4 suppressions et des 2 déplacements. L'arbre est retiré
  au succès et sur coupure, gardé quand le serveur a répondu non. Ma première version (un `finally` simple) retirait l'arbre aussi sur refus : B1 l'a vue.
  Tests unitaires « connexion coupée après le geste » : 6 rouges sur le code d'avant. « Le serveur refuse » : 4 rouges par mutation.
  Limite : une coupure ne se provoque pas sur le Dovecot du harnais, la preuve est unitaire. Si COPY réussit puis que STORE est refusé, l'arbre reste ancien 5 min au plus.
- **S1, panne du cache** : `RemoveAsync` à `false` est journalisé en avertissement, sans l'adresse. `MailCacheEvictionFolderTreeTests`, 2 rouges par mutation.
- **S4, cache simulé** : l'arbre passe maintenant par le cache de production (`ResilientCacheService`) sur le Redis du fixture. Les autres clés restent simulées.
- Preuves rejouées sur le code final : le retrait enlevé à chacun des 6 sites fait rougir le test de ce site et lui seul.
- Relu comme un correctif : `RemoveFolderTreeEntryAsync` a deux appelants, `FlagPropagationService` et `ForgetFolderTreeAsync`. Aucun autre test de l'arbre n'a changé de verdict.
- Prévention : `conventions/csharp.md`, `compteur-en-cache-chaque-geste` complété et `garde-vert-sans-atteindre-la-couche` créé.
- Instable, sans lien avec le diff : `ImapServiceTests.GetFolderNotSeenAsync_HappyPath_TagsTheImapActivityWithPerCommandDurationsAsync`, rouge 1 fois puis vert 3 fois
  (son écouteur d'activité est global et capte un test parallèle).
- Suite complète : domain 432, infrastructure 766, api 1555, application 5127 (1 ignoré), intégration 1755 (18 ignorés), 0 échec. Commit 9f47d4a5, vert marqué.

### Reprise 2 après /e2e
- **B2, test instable** : E2E-FOLDER-010 (Angular) attend maintenant la fin de l'enrichissement de ses deux lignes avant de glisser, et affirme que la
  suppression vise l'UID glissé. Code du test seulement, l'application ne change pas.
- Preuve : la course est trop rare pour un simple rejeu (8 verts sur 8 avec l'attente, mais aussi 8 sur 8 sans). Je l'ai donc provoquée, en retenant
  `enrich/sync` jusqu'au geste. Sans l'attente : 2 rouges sur 2, « le message supprimé est celui qui a été glissé », même mauvais message que dans la trace.
  Avec l'attente : 2 verts sur 2. En glissant l'autre message : rouge sur la nouvelle affirmation.
- Observation produit, hors périmètre : un médecin qui saisit une ligne à l'instant où la liste remonte peut glisser la ligne du dessous. L'annulation
  reste possible pendant 6 s.
- Prévention : `conventions/e2e.md`, `ligne-qui-bouge-pendant-le-glisser`, et registre des flaky.
- Démontages `--serve-only` de weda2 : arrêt forcé après 3 min.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
Relecteur : `reviewer`, qui concluait APPROVED avec six suggestions. La forge requalifie S3 en bloquant : une clause de la DoD n'est pas prouvée.
Serena : utilisé (4 recherches), complété par git grep.
Contrats : api-mcp, client-mobile, client-angular : aucun impact.
Règle 1b : suppressions (4 chemins), déplacements (2) et lu / non lu ont chacun leur test d'intégration et leur preuve rouge.

#### À corriger par la reprise
- **B1 (ex S3, bloquant)** : `FolderTree_AfterARefusedDeleteAndARefusedMove_KeepsTheServerCounts` ne peut pas rougir. Si un geste refusé retirait l'arbre, la relecture rendrait les mêmes nombres. Déposer un message par un autre client avant les refus, puis affirmer que l'arbre en cache est encore servi. Vu rouge par mutation.
- **S1** : `RemoveAsync` rend `false` en panne, sans lever. `ForgetFolderTreeAsync` et `InvalidateMoveCachesAsync` ne journalisent donc rien, contrairement à ce que dit le `## Develop log`.
- **S2** : une coupure entre le geste IMAP réussi et le retrait laisse l'arbre ancien, et le commentaire de `ForgetFolderTreeAsync` dit le contraire.
- **S4** : le cache des tests d'intégration est simulé ; écrire cette limite.

#### Arbitrage humain
Aucun. À signaler dans la PR :
- **S5** : le STORE de « lu » part en arrière-plan (task-230). Une lecture de l'arbre avant ce STORE rend encore l'ancien nombre.
- **S6** : une lecture lancée par une autre session avant le geste peut réécrire l'ancien arbre (déjà connu, task-532).

### Passage 2 (revue anticipée) — APPROVED
Relecteur : `reviewer`. `approved at` : api-mail 9f47d4a5, client-mobile 21d796e, client-angular 1e6cb8f2.
Serena : utilisé (5 recherches), complété par git grep (la surcharge générique de `ForgetFolderTreeAfterAsync` n'est rendue qu'en partie).
Contrats : api-mcp, client-mobile, client-angular : aucun impact.
B1, S1, S2, S4 corrigés, aucune récidive, rien de cassé par la reprise. Règle 1b : six comportements, chacun son test d'intégration et sa preuve rouge ;
la coupure après le geste est prouvée en unitaire seulement (non provocable sur le Dovecot du harnais).

Suggestions, prises dans le commit de nettoyage qui suit :
- **R1** : commentaire de `ForgetFolderTreeAfterAsync` inexact quand COPY réussit puis STORE / EXPUNGE est refusé.
- **R2** : commentaire « Called from a finally » inexact (un appel direct).
- **R3** : panne du cache sur lu / non lu journalisée en Debug, à passer en avertissement.

#### Arbitrage humain
Aucun.

### Passage 3 (constat de /e2e) — CHANGES REQUESTED
Porte verte, mais E2E-FOLDER-010 (Angular), créé par cette task, n'est passé qu'au second essai. La trace donne la cause : le test est en défaut, pas l'application.

#### À corriger par la reprise
- **B2** : la ligne est glissée pendant la fin de son enrichissement. Les lignes fraîches raccourcissent, la liste remonte, et le pointeur prend la ligne du dessous. Attendre la fin de l'enrichissement avant le geste, et affirmer que la suppression vise le message glissé.

#### Arbitrage humain
Aucun.

### Passage 4 (revue anticipée) — APPROVED
Relecteur : `reviewer`. `approved at` : api-mail 747ac0b8, client-mobile 21d796e, client-angular 2345c5f4.
Serena : utilisé (3 recherches), complété par git grep (usage dans un gabarit HTML).
Contrats : api-mcp, client-mobile, client-angular : aucun impact.
B2 corrigé, aucune récidive. Le commit de nettoyage d'api-mail (R1 à R3) est relu et approuvé. Le test mobile n'a pas le même piège.

Suggestions :
- **S1** : l'attente est verte à vide si la ligne manque. Prise dans un commit suivant, relu par la validation finale.
- **S2** (hors task) : le test Angular qui glisse un message déposé vers la Corbeille puis change de messagerie (`functional.e2e.ts` ≈ 5879) a le même piège. À corriger dans une task à part.

#### Arbitrage humain
Aucun.

### Passage 5 (validation finale) — APPROVED
Relecteur : `reviewer`. Diff relu : client-angular 2345c5f4..54378bfe ; api-mail 747ac0b8 et client-mobile 21d796e inchangés depuis l'approbation.
Serena : non utilisé (seul diff nouveau : un test e2e), repli git grep.
Build + tests : verts réutilisés (api-mail : /sonar, client-mobile : /develop, client-angular : /lint-angular).
Contrats : api-mcp, client-mobile, client-angular : aucun impact. DoD satisfaite, règle 1b sans manque, e2e vert.
Commande du plan de test mise à jour (classe de test renommée).

## Sonar log
> Non rejoué après la reprise 2 : api-mail est resté à 747ac0b8, le code analysé ci-dessous. Même chose pour la mutation.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 %, 0 issue, 0 correction nécessaire.
- Avant l'analyse, suggestions R1 à R3 de la revue appliquées (747ac0b8 : deux commentaires, un niveau de journal).
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests : ✓ verts en Release avec couverture (9 635 réussis, 19 ignorés, 0 échec).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 98,9 % | 100 % | +1,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Constants/RedisKeys.cs`, `src/Application/Helpers/MailCacheEviction.cs`, `src/Application/Services/Implementation/FlagPropagationService.cs`, `src/Application/Services/Implementation/ImapFolderService.cs`, `src/Application/Services/Implementation/ImapService.FolderActions.cs`, `src/Application/Services/Implementation/ImapService.cs`.

## Lint log
- Après la reprise 2 : client-angular relinté, 0 erreur, 8 avertissements hors des lignes de la task, build et tests rejoués verts. client-mobile inchangé.
- client-angular : seul fichier touché `front/e2e/mss-e2e/specs/functional.e2e.ts`, projet `mss-e2e`, linté directement. 0 erreur, 8 avertissements, tous hors des lignes
  de la task. Aucune correction, aucun commit ; build et tests non rejoués (vert de `/develop`, code inchangé).
- client-mobile : `ng lint` vert, 0 erreur (le scénario e2e est hors de son périmètre `src/`). Aucune correction, aucun commit.

## E2E log

Socle + 1 scénario créé — E2E-FOLDER-010.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ♻️ réutilisée (jouée verte le 2026-12-26 pour cette task, code inchangé) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 22 s au passage joué |
| angular | api-mail et client-angular touchés | ✅ verte (jouée seule) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 17 s |

- Phases : angular — montage 102 s, suite 94 s, parité 0,7 s. mobile (premier passage) — montage 131 s, suite 95 s, parité 0,7 s, démontage 1,9 s.
- Premier passage : porte verte, mais E2E-FOLDER-010 flaky côté Angular. Cause trouvée et corrigée (reprise 2), voie rejouée sans flaky.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun (aucun écran modifié)
- Démontage : arrêt forcé après 3 min côté Angular, puis ports libres et aucun conteneur e2e résiduel

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-FOLDER-010 | 1 | headless | Le compteur « Non lus » est juste au retour, après la suppression d'un message non lu | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/453 (awaiting-human-merge, à merger en premier)
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/166 (awaiting-human-merge)
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12897 (awaiting-human-merge, cible feature/nova-mss-weda-integration)

## Timings

*(généré par `tools/timing/report.sh --task task-615 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 55 s | — | — | — | — |
| /contre-analyse | ok | 1 min 18 s | — | — | — | élargie, mineur, occasionnel |
| /develop | ok | 43 min 30 s | 26 (11 min 47 s) | 33 (2 h 15 min) | — | api-mail 23B/30T, client-mobile 1B/1T, client-angular 2B/2T, reprise 2 (test e2e) |
| /review-code | ok | 1 min 37 s | — | — | — | — |
| /sonar | skipped | 0.1 s | 1 (1 min 53 s) | 5 (41 min 08 s) | 2 (1 min 20 s) | api-mail 1B/5T, api-mail inchangé (747ac0b8) depuis le passage précédent |
| /mutation | skipped | 0.1 s | — | — | — | mutation ×1 (20 min 02 s), api-mail inchangé (747ac0b8) depuis le passage précédent |
| /lint-angular | ok | 1 min 04 s | 1 (3.4 s) | 1 (5.3 s) | — | client-angular 1B/1T |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile inchangé (21d796e) depuis le passage précédent |
| /e2e | ok | 6 min 39 s | — | — | — | e2e ×5 (10 min 41 s) |
| /review | ok | 1 min 25 s | — | — | — | — |
| /merge | ok | 13 min 23 s | 1 (23 s) | — | — | api-mail 1B/0T |
| **Total cycle** | | **1 h 10 min** | **29 (14 min 08 s)** | **39 (2 h 56 min)** | **2 (1 min 20 s)** | |

Autres commandes mesurées : lint ×3 (1 min 11 s)

## Merged

Mergée le 2026-12-26 16:46 par `/merge task-615 --i-tested`.

- `api-mail` : `26ee39a2` (PR #453)
- `client-mobile` : `afb3e044` (PR #166)
- `client-angular` : `794dc62d` (PR 12897, squash dans feature/nova-mss-weda-integration)

Assemblage avec `develop` (task-612, 613 et 614 comprises) contrôlé avant le merge : build 0 erreur, 7 939 tests verts, 0 rouge
(suites unitaires api, application et infrastructure entières ; intégration filtrée sur les dossiers et les patients).
Parcours e2e non rejoués sur cet assemblage. Nuit e2e du 2026-12-26 : verte.

CI de `develop` : verte sur api-mail (https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51969623512)
et client-mobile (https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/51969646271) ; client-angular non vérifiée.
