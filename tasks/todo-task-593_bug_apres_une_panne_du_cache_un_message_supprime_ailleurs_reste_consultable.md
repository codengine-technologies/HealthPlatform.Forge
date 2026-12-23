# task-593 — [BUG] Après une panne du cache, un message supprimé ailleurs reste consultable

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-2a4ba7fae620edc7 (P2)
**Contre-analyse**: registre — 2026-12-23 (mineur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous gardez votre boîte ouverte sur deux postes. Sur le second, vous supprimez deux courriers déjà consultés. Une panne brève survient pendant la mise à jour.

### Le problème

Les deux courriers quittent la liste actualisée. Pourtant, depuis l’ancienne liste, vous pourriez encore lire le texte de l’un d’eux.

### Le risque pour vous

Vous pourriez croire que la suppression a échoué et tenter de la refaire.

### Le comportement attendu

Une ancienne liste ne doit plus permettre de consulter les courriers supprimés.

### Comment vérifier la correction

1. Ouvrez deux courriers fictifs et gardez la liste ouverte sur un poste.
2. Supprimez-les ailleurs. Demandez à l’équipe de test de simuler la panne pendant la mise à jour.
3. Après la reprise, vérifiez que les deux courriers ont quitté la liste actualisée.
4. Depuis l’ancienne liste, essayez de les ouvrir. Aucun des deux textes ne doit réapparaître.

### Niveau de preuve

Le test a encore obtenu le texte d’un seul des deux courriers. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-2a4ba7fae620edc7).

## Contre-analyse (2026-12-23)

Relue sur `origin/develop` d'api-mail (a0d42a62) : le code cité n'a pas changé depuis le SHA de la preuve.

- **Q1 — Déclencheur.** Il faut que `RemoveAsync` de la seule clé de contenu rende `false` (délai dépassé ou circuit
  ouvert, `Sdk/Services/ResilientCacheService.cs:124-150`) au moment exact où la relecture du dossier purge un message
  supprimé ailleurs (`ImapService.cs:515-525`, `MailCacheEviction.cs:17`), puis que Redis réponde de nouveau aux
  lectures, et que le médecin rouvre ce message depuis une liste restée ancienne avant l'expiration de la copie
  (15 min absolues, 5 min glissantes : `RedisKeys.cs:255-261`). Circuit ouvert, `GetAsync` ne sert pas non plus la
  copie : seul un échec ponctuel du retrait, entouré de lectures réussies, déclenche. Trois conditions indépendantes
  et simultanées (panne passagère, suppression depuis un autre logiciel, réouverture depuis une vue périmée) :
  **rare**. Aucune donnée comptée (aucune trace de panne Redis consultable depuis la VM).
- **Q2 — Écran.** Le client Angular sait afficher l'avis de disparition sur un 404 `MESSAGE_NOT_FOUND`
  (`mail-detail.component.ts:1121`, `problem-details.utils.ts:113`) ; ici il reçoit un 200 et affiche l'ancien
  contenu du message, celui de la boîte du médecin lui-même. Pas de fuite vers une autre boîte (clé par adresse), pas
  de perte de courrier. À la prochaine relecture après expiration, l'ouverture rend 404.
- **Q3 — Voisins.** Même cause sur les 7 appels de `RemoveMailEntriesAsync` / `RemoveMailContentEntryAsync`
  (`git grep`) : aucun ne regarde le retour. Le résumé IA (`RedisKeys.Mail.Summary`) reste lui aussi en cache après un
  retrait manqué. Une task devrait traiter la cause (un retrait manqué n'est jamais retenté), pas le seul contenu.
- **Q4 — Chemin sensible.** Route de lecture du contenu, sans trace (`TraceExempt`). Le correctif ne doit pas rendre
  la lecture dépendante de Redis (le cache reste optionnel) ni ajouter un aller-retour à la base sur chaque
  succès de cache de la route la plus fréquente (ouverture d'un message).
- **Q5 — Test.** Le Fact double le dépôt, la connexion IMAP et le cache : c'est une preuve, pas le test de
  non-régression. Un cycle écrirait le sien en intégration (règle 1b).

**Gravité** : mineur (ancienne copie de son propre message, aucune perte). **Fréquence** : rare. **Matrice** :
registre. **Verdict** : registre — décision humaine attendue (`questions/task-593.md`).

## Titre
[BUG] Après une panne du cache, un message supprimé ailleurs reste consultable

## Sévérité
MINOR — Démontré en mémoire sur le contrôleur en ligne, le contenu de test reste disponible pour un message absent du dossier. Depuis une liste ancienne, le médecin pourrait donc relire ce message sans avis de suppression. Aucun écran exécuté et aucune perte de courrier démontrée.

## Fonctionnalité concernée
Messages · Ouverture après suppression depuis un autre logiciel (E2E-MAIL-005) (api-mail)

## Description du problème
Deux messages déjà ouverts sont supprimés ailleurs. Lors de la relecture du dossier, le premier retrait du contenu 7 en cache échoue. Le cache fonctionne de nouveau et le dossier est intégralement relu.

Malgré deux listes vides, l’ouverture du message 7 rend encore son ancien texte avec le statut 200. Celle du message 8 signale sa disparition.

## Impact utilisateur et métier
Démontré en mémoire sur le contrôleur en ligne, le contenu de test reste disponible pour un message absent du dossier. Depuis une liste ancienne, le médecin pourrait donc relire ce message sans avis de suppression. Aucun écran exécuté et aucune perte de courrier démontrée.

## Prérequis de reproduction
Boîte de test en ligne, dossier INBOX, messages fictifs 7 et 8 déjà enrichis, UIDNEXT égal à 9. Deux vues de la même boîte pour la recette à l’écran. Double de cache capable de refuser une fois le retrait de la seule clé de contenu 7.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans Réception, ouvrir les messages test-7 et test-8 et vérifier que les deux contenus sont en cache. Conserver une liste ancienne dans une autre vue.
2. Simuler leur suppression dans l’autre logiciel en retirant les deux UID du serveur de test.
3. Relire Réception en faisant échouer uniquement le premier retrait du contenu 7.
4. Après rétablissement, invalider seulement la liste et le statut du dossier puis relire Réception. Vérifier deux recherches complètes et un dépôt local vide.
5. Depuis la liste ancienne, demander successivement les contenus 8 et 7 avant expiration des copies. Le Fact appelle directement les actions correspondant à ces opérations.

## Résultat observé
Malgré deux listes vides, l’ouverture du message 7 rend encore son ancien texte avec le statut 200. Celle du message 8 signale sa disparition.

## Résultat attendu
Les deux ouvertures signalent 404 MESSAGE_NOT_FOUND. Aucun ancien contenu ne doit être rendu.

## Critères d'acceptation
Le dossier relu est vide. Le témoin 8 et le message 7 ont chacun le statut 404 et le code MESSAGE_NOT_FOUND. Aucun des deux ne rend de corps de courrier.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.ApresRelectureUnMessageSupprimeResteIntrouvableMalgreUnePanneDuCache dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..dc7c5677
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,173 @@
+using System.Text.Json;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Search;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.Application;
+using mss.mail.Application.Constants;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public class BugHunterTests
+{
+    private const string Dossier = "INBOX";
+    private const string Boite = "dr.exemple@exemple.test";
+
+    private sealed class Cache(string cleEnPanne) : IResilientCacheService
+    {
+        private readonly Dictionary<string, string> valeurs = [];
+        public bool PanneInjectee { get; private set; }
+        public bool IsAvailable => true;
+        public CacheHealthStatus GetHealthStatus() => new(true, 0, null, null, null, 0, 0, 0);
+
+        public Task<T?> GetAsync<T>(string key, CancellationToken cancellationToken = default) =>
+            Task.FromResult(valeurs.TryGetValue(key, out var json) ? JsonSerializer.Deserialize<T>(json) : default);
+
+        public Task<bool> SetAsync<T>(string key, T item, TimeSpan? absoluteExpireTime = null,
+            TimeSpan? slidingExpireTime = null, CancellationToken cancellationToken = default)
+        {
+            valeurs[key] = JsonSerializer.Serialize(item);
+            return Task.FromResult(true);
+        }
+
+        public Task<bool> RemoveAsync(string key, CancellationToken cancellationToken = default)
+        {
+            if (key == cleEnPanne && !PanneInjectee)
+            {
+                PanneInjectee = true;
+                return Task.FromResult(false);
+            }
+            valeurs.Remove(key);
+            return Task.FromResult(true);
+        }
+    }
+
+    private static MailController Controleur(IMailRepository depot, Cache cache, IMailFolder dossier)
+    {
+        var contexte = new UserContextInfo { Email = Boite };
+        var client = Substitute.For<IImapClientWrapper>();
+        client.GetFolderAsync(Dossier, Arg.Any<CancellationToken>()).Returns(dossier);
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        var dossiers = Substitute.For<IFolderRepository>();
+        var audit = Substitute.For<IAuditService>();
+        var imap = new ImapService(NullLogger<ImapService>.Instance, Substitute.For<IMailClientSessionManager>(),
+            contexte, depot, Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), dossiers, connexion, Substitute.For<IIheXdmProcessingService>(),
+            Substitute.For<IEmailBuildingService>(), audit, new HtmlBodySanitizer());
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var drapeaux = Substitute.For<IEmailFlagService>();
+        return new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), drapeaux),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), drapeaux, Substitute.For<IImapFolderService>(),
+            Substitute.For<IDraftCacheRepository>(), Substitute.For<IMailCancellationService>(), audit, depot, contexte)
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() }
+        };
+    }
+
+    [Fact]
+    public async Task ApresRelectureUnMessageSupprimeResteIntrouvableMalgreUnePanneDuCache()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var cle = RedisKeys.Mail.Email(Boite, Dossier, "7");
+        var cache = new Cache(cle);
+        var depot = Substitute.For<IMailRepository>();
+        var locaux = new HashSet<uint> { 7, 8 };
+        depot.GetExistingUidsAsync(Dossier).Returns(_ => locaux.ToHashSet());
+        depot.DeleteMailsByUidsAsync(Dossier, Arg.Any<IEnumerable<uint>>())
+            .Returns(appel => appel.Arg<IEnumerable<uint>>().Count(locaux.Remove));
+        depot.GetMailAsync(Dossier, Arg.Any<uint>(), MailBuildType.WithContent).Returns(appel =>
+        {
+            var uid = appel.Arg<uint>();
+            return Task.FromResult<MailDto?>(locaux.Contains(uid) ? new MailDto
+            {
+                Uid = uid, FolderPath = Dossier,
+                Content = new MailContentDto { Uid = uid, FolderPath = Dossier, Body = $"test-{uid}" }
+            } : null);
+        });
+
+        var dossier = Substitute.For<IMailFolder>();
+        dossier.CanOpen.Returns(true);
+        dossier.FullName.Returns(Dossier);
+        dossier.Name.Returns(Dossier);
+        dossier.UidNext.Returns(new UniqueId(9));
+        var serveur = new List<UniqueId> { new(7), new(8) };
+        dossier.Count.Returns(_ => serveur.Count);
+        dossier.SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromResult<IList<UniqueId>>(serveur.ToList()));
+        dossier.FetchAsync(Arg.Any<IList<UniqueId>>(), Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>())
+            .Returns(new List<IMessageSummary>());
+
+        async Task<(int Statut, string Valeur)> Ouvrir(uint uid)
+        {
+            try
+            {
+                var action = await Controleur(depot, cache, dossier).GetEmailAsync(Dossier, uid, ct);
+                var ok = Assert.IsType<OkObjectResult>(action);
+                var contenu = Assert.IsType<MailContentDto>(ok.Value);
+                Assert.Equal(uid, contenu.Uid);
+                return (ok.StatusCode.GetValueOrDefault(), contenu.Body);
+            }
+            catch (NotFoundException erreur)
+            {
+                var resultat = GlobalExceptionHandler.Map(erreur);
+                return (resultat.StatusCode, GlobalExceptionHandler.CodeOf(erreur, resultat));
+            }
+        }
+
+        async Task RelireDossierVide()
+        {
+            var action = await Controleur(depot, cache, dossier).GetFolderAsync(Dossier, ct);
+            var ok = Assert.IsType<OkObjectResult>(action);
+            var liste = Assert.IsType<FolderDto>(ok.Value);
+            Assert.Empty(liste.Uids);
+            Assert.Equal(9u, liste.UidNext);
+        }
+
+        var premier = await Ouvrir(7);
+        Assert.Equal((200, "test-7"), premier);
+        var second = await Ouvrir(8);
+        Assert.Equal((200, "test-8"), second);
+        var copie = await cache.GetAsync<MailContentDto>(cle, ct);
+        Assert.Equal("test-7", copie?.Body);
+        var copieTemoin = await cache.GetAsync<MailContentDto>(RedisKeys.Mail.Email(Boite, Dossier, "8"), ct);
+        Assert.Equal("test-8", copieTemoin?.Body);
+        serveur.Clear();
+        await RelireDossierVide();
+        Assert.True(cache.PanneInjectee);
+
+        // Nouvelle lecture IMAP après rétablissement, sans vider les contenus.
+        await cache.RemoveFolderListingEntriesAsync(Boite, Dossier, ct);
+        await RelireDossierVide();
+        await dossier.Received(2).SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>());
+        Assert.Empty(locaux);
+        var temoin = await Ouvrir(8);
+        Assert.Equal((404, "MESSAGE_NOT_FOUND"), temoin);
+        var reouverture = await Ouvrir(7);
+        Assert.Equal((404, "MESSAGE_NOT_FOUND"), reouverture);
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.ApresRelectureUnMessageSupprimeResteIntrouvableMalgreUnePanneDuCache`

Avant correction, deux échecs attendus et observés sur 1544221797a4f1dab4c92f4785e7c77ae0ec4a4f. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (404, "MESSAGE_NOT_FOUND")
Actual:   Tuple (200, "test-7") ».

## Analyse technique
Le Fact traverse MailController.GetFolderAsync, OnlineMailDataProvider et ImapService.GetFolderWithCacheAsync. Dans api-mail/src/Application/Services/Implementation/ImapService.cs:609-610 puis 524-525, seuls les UID locaux disparus déclenchent le retrait après suppression en base. Le retour false est prévu en cas de panne (BackgroundSyncService.cs:320-321) et ignoré dans api-mail/src/Application/Helpers/MailCacheEviction.cs:17. À la seconde recherche, VanishedMails.cs:21-26 reçoit un ensemble local vide. MailController.cs:769-778 renvoie directement la copie restante. Aucun enrichissement en reprise ni échec de lecture d’une partie du message. Le dépôt, la connexion IMAP, le dossier et le cache sont simulés. Le test utilise Map et CodeOf du gestionnaire global pour le témoin. Le transport HTTP et Angular restent à vérifier. Hypothèse pour l’écran, une autre vue possède toujours la ligne et demande son contenu.

Contrat vérifié dans api-mail/tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.cs:489-509, OpeningAMessageDeletedByAnotherClient_Is404ProblemJsonMessageNotFound_NeverAnEmptyContent. api-mail/src/Application/Services/Implementation/ImapService.cs:515-525 et api-mail/src/Api/Controllers/V1/MailController.cs:791-809. Invariant — Après relecture complète du dossier et retrait local, une ancienne ligne de liste ne doit plus donner accès au contenu du message disparu, y compris après une panne passagère du cache.

## Pistes de correction
Vérifier qu’un retrait manqué ne permet plus de servir la copie après reprise, même quand la liste des UID locaux est déjà vide.

## Recette après correction
1. Refaire la recette avec une panne unique et vérifier les deux absences, puis répéter les ouvertures et obtenir les mêmes réponses. 2. Sans panne, vérifier le même résultat après suppression. 3. Refaire la recette en conservant le message 8 sur le serveur et vérifier que lui seul reste listé et lisible avec son texte initial. 4. Sur une ancienne liste, vérifier que l’ouverture du message disparu ferme le détail et affiche l’avis de disparition.

## Traçabilité
Finding BH-2a4ba7fae620edc7, investigation 4157ebb5f8b64bb3b8fe7bd61f659a7a, unité 02a5a09b28c1354e30311c14153e62c7e9f17ebe433c599d44452585f71abb9a, détection 2026-12-22.
Versions {"api-mail": "1544221797a4f1dab4c92f4785e7c77ae0ec4a4f", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/4157ebb5f8b64bb3b8fe7bd61f659a7a.json.

## Objectif
Les deux ouvertures signalent 404 MESSAGE_NOT_FOUND. Aucun ancien contenu ne doit être rendu.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.ApresRelectureUnMessageSupprimeResteIntrouvableMalgreUnePanneDuCache, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.ApresRelectureUnMessageSupprimeResteIntrouvableMalgreUnePanneDuCache

Boîte de test en ligne, dossier INBOX, messages fictifs 7 et 8 déjà enrichis, UIDNEXT égal à 9. Deux vues de la même boîte pour la recette à l’écran. Double de cache capable de refuser une fois le retrait de la seule clé de contenu 7.

1. Dans Réception, ouvrir les messages test-7 et test-8 et vérifier que les deux contenus sont en cache. Conserver une liste ancienne dans une autre vue.
2. Simuler leur suppression dans l’autre logiciel en retirant les deux UID du serveur de test.
3. Relire Réception en faisant échouer uniquement le premier retrait du contenu 7.
4. Après rétablissement, invalider seulement la liste et le statut du dossier puis relire Réception. Vérifier deux recherches complètes et un dépôt local vide.
5. Depuis la liste ancienne, demander successivement les contenus 8 et 7 avant expiration des copies. Le Fact appelle directement les actions correspondant à ces opérations.

1. Refaire la recette avec une panne unique et vérifier les deux absences, puis répéter les ouvertures et obtenir les mêmes réponses. 2. Sans panne, vérifier le même résultat après suppression. 3. Refaire la recette en conservant le message 8 sur le serveur et vérifier que lui seul reste listé et lisible avec son texte initial. 4. Sur une ancienne liste, vérifier que l’ouverture du message disparu ferme le détail et affiche l’avis de disparition.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-593.md.

Empreinte BugHunter 2a4ba7fae620edc71b1e9117b180763745e39f2f1d0ed6012e91c83a73355000

## Timings

*(généré par `tools/timing/report.sh --task task-593 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 1 min 55 s | — | — | — | contre-analyse : registre, décision humaine requise |
| /contre-analyse | ok | 1 min 07 s | — | — | — | registre, mineur, rare |
| **Total cycle** | | **3 min 03 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
