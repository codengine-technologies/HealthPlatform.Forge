# task-589 — [BUG] Après une panne, les nouveaux messages de la boîte de réception ne se chargent plus

**Repos**: api-mail
**Couloir**: forge-4
**Synchronisations**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-70a53e98b2ef8e64 (P1)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous ouvrez un courrier au moment où la messagerie rencontre une panne brève. Le service revient et un autre courrier arrive.

### Le problème

Vous pouvez relire le premier courrier, mais le chargement du suivant peut rester bloqué.

### Le risque pour vous

Vous pourriez croire que rien de nouveau n’est arrivé ou devoir revenir plusieurs fois dans votre boîte.

### Le comportement attendu

Une fois le service rétabli, vous devez pouvoir consulter les nouveaux courriers sans redémarrage.

### Comment vérifier la correction

1. Demandez à l’équipe de test de simuler la panne pendant le chargement d’un courrier fictif.
2. Après la reprise, rouvrez ce courrier et faites-en envoyer un autre.
3. Actualisez la même boîte de réception. Vérifiez que vous pouvez lire les deux courriers.

### Niveau de preuve

Le chargement suivant restait bloqué en test. Défaut reproduit lors de deux essais automatisés. Le test a ensuite réussi après correction. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-70a53e98b2ef8e64).

## Titre
[BUG] Après une panne, les nouveaux messages de la boîte de réception ne se chargent plus

## Sévérité
MAJOR — Démontré en mémoire — le chargement d’un nouvel en-tête est bloqué malgré la reprise du service simulé. Risque à l’écran — une page contenant un nouveau message pourrait rester en chargement puis afficher une erreur à chaque tentative sur cette instance. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Messages — chargement de la boîte de réception en ligne (api-mail)

## Description du problème
La lecture en ligne récupère un en-tête absent du dépôt. La libération Redis échoue une fois. Sur la même instance, une autre requête demande un nouvel en-tête du même dossier.

Le contrôleur relit le message 2 déjà enregistré. La lecture du message 3 reste en attente jusqu’à l’annulation à 2 s, avant toute nouvelle prise Redis.

## Impact utilisateur et métier
Démontré en mémoire — le chargement d’un nouvel en-tête est bloqué malgré la reprise du service simulé. Risque à l’écran — une page contenant un nouveau message pourrait rester en chargement puis afficher une erreur à chaque tentative sur cette instance. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Banc isolé, même instance d’API, boîte fictive dr.exemple@exemple.test en ligne, INBOX sans regroupement par conversation, dépôt vide et trois en-têtes synthétiques disponibles successivement. Pouvoir simuler une unique erreur de restitution Redis.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Depuis Messagerie, ouvrir la boîte de réception après le retour du service. Si le 503 d’entrée est simulé, cliquer sur Réessayer puis ouvrir INBOX.
2. Charger le message 1 normalement.
3. Faire arriver le 2 et actualiser en simulant un délai dépassé uniquement au rendu Redis de cette lecture.
4. Rétablir Redis puis relire le 2 déjà enregistré.
5. Faire arriver le 3, encore absent du dépôt, et actualiser le même dossier sur la même instance. Cette recette écran reste à exécuter. Le Fact appelle directement le contrôleur pour les étapes 2 à 5.

## Résultat observé
Le contrôleur relit le message 2 déjà enregistré. La lecture du message 3 reste en attente jusqu’à l’annulation à 2 s, avant toute nouvelle prise Redis.

## Résultat attendu
Le message 2 reste consultable et la demande suivante renvoie le message 3 sans redémarrage de l’instance.

## Critères d'acceptation
1. La première lecture renvoie uniquement l’UID 1. 2. L’incident est injecté au deuxième rendu, après enregistrement du 2. 3. La relecture du 2 renvoie cet UID sans nouvelle prise Redis. 4. La lecture du 3 renvoie un OkObjectResult contenant uniquement cet UID avant l’annulation de garde.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..89042731
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,139 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+using StackExchange.Redis;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task LaReceptionResteLisibleApresUnePanneDeLiberationRedis()
+    {
+        const string dossier = "INBOX";
+        var ct = TestContext.Current.CancellationToken;
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        var redis = Substitute.For<IConnectionMultiplexer>();
+        var db = Substitute.For<IDatabase>();
+        redis.GetDatabase().Returns(db);
+        var prises = 0;
+        var rendus = 0;
+        var panne = new TimeoutException("Libération Redis simulée");
+        db.StringSetAsync(Arg.Any<RedisKey>(), Arg.Any<RedisValue>(), Arg.Any<TimeSpan?>(), When.NotExists)
+            .Returns(_ => { prises++; return true; });
+        db.ScriptEvaluateAsync(Arg.Any<string>(), Arg.Any<RedisKey[]>(), Arg.Any<RedisValue[]>(), Arg.Any<CommandFlags>())
+            .Returns(_ => ++rendus == 2
+                ? Task.FromException<RedisResult>(panne)
+                : Task.FromResult(RedisResult.Create((RedisValue)1)));
+        var verrous = new RedisDistributedLockService(redis, NullLogger<RedisDistributedLockService>.Instance);
+
+        var stock = new Dictionary<uint, MailDto>();
+        var depot = Substitute.For<IMailRepository>();
+        depot.GetMailsByUidsAsync(dossier, Arg.Any<IEnumerable<uint>>(), MailBuildType.Header, Arg.Any<bool>())
+            .Returns(c => c.ArgAt<IEnumerable<uint>>(1).Where(stock.ContainsKey).ToDictionary(id => id, id => stock[id]));
+        depot.AddNewMail(Arg.Any<MailDto>()).Returns(c =>
+        {
+            var mail = c.Arg<MailDto>();
+            stock[mail.Uid] = mail;
+            return Guid.Empty;
+        });
+
+        var connexion = Substitute.For<IImapConnectionService>();
+        var client = Substitute.For<IImapClientWrapper>();
+        var boite = Substitute.For<IMailFolder>();
+        var constructeur = Substitute.For<IEmailBuildingService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        client.GetFolderAsync(dossier, Arg.Any<CancellationToken>()).Returns(boite);
+        boite.IsOpen.Returns(true);
+        var resumes = new Dictionary<uint, IMessageSummary>();
+        foreach (var id in new uint[] { 1, 2, 3 })
+        {
+            var resume = Substitute.For<IMessageSummary>();
+            resume.UniqueId.Returns(new UniqueId(id));
+            resumes[id] = resume;
+            constructeur.BuildHeaderOnlyMailDto(dossier, new UniqueId(id), resume)
+                .Returns(new MailDto { FolderPath = dossier, Uid = id });
+        }
+        boite.FetchAsync(Arg.Any<IList<UniqueId>>(), Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>())
+            .Returns(c => Task.FromResult<IList<IMessageSummary>>(c.Arg<IList<UniqueId>>().Select(u => resumes[u.Id]).ToList()));
+
+        Task<IActionResult> Lire(string ids, CancellationToken token)
+        {
+            var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test" };
+            var mode = Substitute.For<IConnectionModeService>();
+            mode.IsOnlineMode.Returns(true);
+            var cache = Substitute.For<IResilientCacheService>();
+            var audit = Substitute.For<IAuditService>();
+            var dossiers = Substitute.For<IFolderRepository>();
+            var flags = Substitute.For<IEmailFlagService>();
+            var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+                Substitute.For<IMailMessagePublisher>(), cache, verrous, Substitute.For<IMailEnrichmentNotifier>(),
+                dossiers, connexion, Substitute.For<IIheXdmProcessingService>(), constructeur, audit,
+                Substitute.For<IHtmlBodySanitizer>());
+            var fournisseurs = new MailDataProviderFactory(mode,
+                new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+                new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+                NullLogger<MailDataProviderFactory>.Instance);
+            var controleur = new MailController(NullLogger<MailController>.Instance,
+                new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+                Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+                cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+                fournisseurs, Substitute.For<IMdnService>(), flags, Substitute.For<IImapFolderService>(),
+                Substitute.For<IDraftCacheRepository>(), Substitute.For<IMailCancellationService>(), audit, depot, contexte);
+            return controleur.GetEmailsByIdsAsync(dossier, ids, token, includeThreadCounts: false);
+        }
+
+        Assert.Empty(stock);
+        var premiere = await Lire("1", ct);
+        var ok = Assert.IsType<OkObjectResult>(premiere);
+        var liste = Assert.IsType<List<MailDto>>(ok.Value);
+        var premier = Assert.Single(liste);
+        Assert.Equal(1u, premier.Uid);
+        Assert.Equal(1, rendus);
+
+        // Le contrat laisse libre de transmettre ou d'absorber la panne de restitution.
+        try
+        {
+            await Lire("2", ct);
+        }
+        catch (TimeoutException ex) when (ReferenceEquals(ex, panne)) { }
+        Assert.Equal(2, rendus);
+        Assert.True(stock.ContainsKey(2));
+
+        // Contrôle négatif après la panne : un en-tête enregistré se relit sans verrou de récupération.
+        var relecture = await Lire("2", ct);
+        var reponse = Assert.IsType<OkObjectResult>(relecture);
+        var enTetes = Assert.IsType<List<MailDto>>(reponse.Value);
+        var relu = Assert.Single(enTetes);
+        Assert.Equal(2u, relu.Uid);
+        Assert.Equal(2, prises);
+        Assert.False(stock.ContainsKey(3));
+        Assert.True(resumes.ContainsKey(3));
+
+        // Toutes les dépendances répondent immédiatement. Borner seulement l'attente de la nouvelle lecture.
+        using var limite = CancellationTokenSource.CreateLinkedTokenSource(ct);
+        limite.CancelAfter(TimeSpan.FromSeconds(2));
+        IActionResult? suite = null;
+        try
+        {
+            suite = await Lire("3", limite.Token);
+        }
+        catch (OperationCanceledException) when (limite.IsCancellationRequested && !ct.IsCancellationRequested) { }
+        var etat = suite?.GetType().Name ?? "annulation après 2 s";
+        Assert.True(suite is OkObjectResult { Value: List<MailDto> mails } && mails is [{ Uid: 3 }],
+            $"INBOX devait livrer le nouvel en-tête 3. Résultat : {etat}. Prises Redis avant et après la lecture : 2 et {prises}.");
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « INBOX devait livrer le nouvel en-tête 3. Résultat : annulation après 2 s. Prises Redis avant et après la lecture : 2 et 2. ».

## Analyse technique
MailController.GetEmailsByIdsAsync (ligne 488) appelle OnlineMailDataProvider.GetEmailHeadersAsync (ligne 77). ImapService.FetchEmailsInternalAsync consulte IMailRepository.GetMailsByUidsAsync (ligne 2755). Seuls les absents passent par FetchMissingUidsWithLocksAsync. Son finally (2868-2871) appelle ReleaseFetchLocksAsync. RedisDistributedLockService.cs:89-94 laisse remonter l’erreur du script avant le rendu local (ImapService.cs:2995-3005). MailClientSessionManager est partagé par instance (src/Application/Extensions/ServiceCollectionExtensions.cs:273). MailboxLockHandle.cs:50-73 et 161-179 expliquent pourquoi la référence persiste. Le Fact utilise le contrôleur, les services de lecture et les deux gestionnaires de verrous réels, avec dépôt, transport Redis et IMAP simulés. Il ne traverse ni HTTP ni les écrans. Les deux secondes bornent le test. Le délai interne de trois minutes par attente est lu dans MailClientSessionManager.cs:626. Le 503 initial de CODE-025 ne déclenche pas ce défaut.

Contrat vérifié dans api-mail/src/Application/Services/Implementation/ImapService.cs:2980-2986, contrat de ReleaseFetchLocksAsync, restitution inconditionnelle du verrou local. Portée par boîte et dossier dans api-mail/src/Application/Session/MailClientSessionManager.cs:560-577. Invariant — Une fois la lecture terminée, son verrou local doit être disponible pour les en-têtes suivants du même dossier, même si la restitution du verrou distribué échoue.

## Pistes de correction
Garantir le rendu du verrou local sur chaque sortie de la lecture, y compris si Redis lève une exception. Vérifier séparément le traitement de l’erreur distribuée.

## Recette après correction
Rejouer le Fact inchangé. Vérifier la restitution du verrou local après succès et après incident Redis. Sur le banc, vérifier que le 3 apparaît une seule fois après actualisation, que le 2 reste lisible et qu’une ouverture normale sans panne affiche toujours les messages. Vérifier séparément que Réessayer après le seul 503 initial permet toujours d’ouvrir la boîte.

## Traçabilité
Finding BH-70a53e98b2ef8e64, investigation 1c03d636394b45ed9e3ba8a1c789dc51, unité 0152fa515c47f12fafaff37a1f1cb5eadf0811b72f2438e44a8c958fe71d81cf, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/1c03d636394b45ed9e3ba8a1c789dc51.json.

## Objectif
Le message 2 reste consultable et la demande suivante renvoie le message 3 sans redémarrage de l’instance.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests --no-restore && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis

Banc isolé, même instance d’API, boîte fictive dr.exemple@exemple.test en ligne, INBOX sans regroupement par conversation, dépôt vide et trois en-têtes synthétiques disponibles successivement. Pouvoir simuler une unique erreur de restitution Redis.

1. Depuis Messagerie, ouvrir la boîte de réception après le retour du service. Si le 503 d’entrée est simulé, cliquer sur Réessayer puis ouvrir INBOX.
2. Charger le message 1 normalement.
3. Faire arriver le 2 et actualiser en simulant un délai dépassé uniquement au rendu Redis de cette lecture.
4. Rétablir Redis puis relire le 2 déjà enregistré.
5. Faire arriver le 3, encore absent du dépôt, et actualiser le même dossier sur la même instance. Cette recette écran reste à exécuter. Le Fact appelle directement le contrôleur pour les étapes 2 à 5.

Rejouer le Fact inchangé. Vérifier la restitution du verrou local après succès et après incident Redis. Sur le banc, vérifier que le 3 apparaît une seule fois après actualisation, que le 2 reste lisible et qu’une ouverture normale sans panne affiche toujours les messages. Vérifier séparément que Réessayer après le seul 503 initial permet toujours d’ouvrir la boîte.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-589.md.

Empreinte BugHunter 70a53e98b2ef8e6494589ce8ed0aa89c7c69331213b06241be524ba480492818

## Branches
- `api-mail` (pushed) : fix/hpf-task-589-bug-apres-une-panne-les-nouveaux — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-589-bug-apres-une-panne-les-nouveaux

## Timings

*(généré par `tools/timing/report.sh --task task-589 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 45 s | — | — | — | — |
| /develop | ok | 33 min 44 s | 3 (3 min 20 s) | 3 (1 h 37 min) | — | api-mail 3B/3T |
| /review-code | ok | 17 s | — | — | — | — |
| /sonar | skipped | 0.1 s | 1 (1 min 41 s) | 5 (33 min 41 s) | 2 (1 min 09 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 16 s | — | — | — | e2e ×4 (6 min 31 s) |
| /review | ok | 29 s | 1 (35 s) | 1 (30 min 16 s) | — | api-mail 1B/1T |
| /mutation | skipped | 0.1 s | — | — | — | synchronisation, mutation non rejouée |
| **Total cycle** | | **38 min 34 s** | **5 (5 min 37 s)** | **9 (2 h 41 min)** | **2 (1 min 09 s)** | |

## Develop log
- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Commits :
  - api-mail : 43120e19 fix(imap): rendre le verrou de lecture local même si la libération Redis échoue — task-589
  - api-mail : 404fa9c1 refactor(imap): simplify pass (/simplify) — task-589
- Correctif : `ImapService.ReleaseFetchLocksAsync` rend le verrou de lecture en processus dans un `finally` qui enveloppe la libération Redis. La panne Redis attendue (`RedisException`, `TimeoutException`) est absorbée et journalisée en avertissement par la nouvelle extension `IDistributedLockService.TryReleaseAsync` (`DistributedLockReleaseExtensions`) : le bail expire seul, les en-têtes sont déjà lus et enregistrés. Toute autre exception remonte, après le rendu local.
- Tests et preuves rouges (correctif retiré, `ImapService.cs` remis à `origin/develop`, recompilé, puis restauré) :
  - `mss.mail.api.tests.BugHunterTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis` (repris tel quel de la fiche) : rouge « INBOX devait livrer le nouvel en-tête 3. Résultat : annulation après 2 s. Prises Redis avant et après la lecture : 2 et 2. », vert après correctif.
  - Unitaires `ReadListLockContentionTests.ADistributedReleaseFailure_StillReleasesTheInProcessLock_AndTheReadSucceeds` (timeout, redis) et `AnUnexpectedReleaseFailure_StillReleasesTheInProcessLock_ButIsNotHidden` : 3 rouges (verrou local jamais rendu, exception sortie), verts après correctif.
  - **Intégration règle 1b**, `FetchLockReleaseFailureEndToEndTests` (vraie pile HTTP `GET /api/v1/mail/folders/INBOX/emails/{ids}`, vrais `MailController` / `OnlineMailDataProvider` / `ImapService` / `MailClientSessionManager` de l'instance, Dovecot, base PostgreSQL du praticien ; seul Redis, fournisseur externe, simulé, qui refuse une fois la restitution pour la seule boîte du test) :
    - `TheReadWhoseRedisReleaseFails_StillServesTheHeaderItStored` (cas d'échec) : rouge « Attendu 200, reçu 500 » sur la lecture en panne ; vert : 200, l'UID lu dans le JSON, la ligne d'en-têtes en base.
    - `AfterARedisReleaseFailure_TheNextNewHeaderOfTheFolder_IsStillServed` (cas nominal après panne) : rouge « la page d'en-têtes de l'UID 3 est restée en attente plus de 20 s (verrou de lecture resté fermé) » ; vert : relecture du 2, puis le 3 servi (UID dans le JSON) et enregistré en base.
- Endpoints dont la réponse change (lus dans le diff) : toutes les lectures d'en-têtes manquants passent par `FetchEmailsInternalAsync` → `ReleaseFetchLocksAsync` ; la route prouvée est `GET …/folders/{folder}/emails/{ids}`. `MailPromotionClaim` : même comportement qu'avant (absorption Redis/Timeout), seul le libellé de l'avertissement change (clé pseudonymisée ajoutée).
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14 champs lus absents d'origin/develop, lecture tolérante) ; client-angular aucun impact (avertissement : 13 champs, lecture tolérante).
- Local build / test : ✓ api-mail — domain 389, infrastructure 761, api 1 534, application 4 988 (1 skip), integration 1 700 (18 skips), 0 échec, après la passe qualité.
- Passe qualité (/simplify) :
  - Applied & committed : api-mail : 6 fichiers (404fa9c1) — l'absorption de la panne de libération, dupliquée avec `MailPromotionClaim.ReleaseAsync`, factorisée dans `TryReleaseAsync` ; commentaire en double retiré ; `HasHeaderRowAsync` ajouté à `ArchiveMailboxServer` ; `GivenADistributedLease` partagé dans les tests unitaires.
  - Écartées : fusion des deux tests d'intégration (chacun prouve rouge un effet distinct sur sa propre assertion) ; `MemberData` d'exceptions (xUnit1045, consigne : clé chaîne).
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Serena : indisponible (non sollicité, serveur MCP en connexion au démarrage), repli git grep
- E2E : aucun parcours médecin modifié, aucun client touché ; pas de scénario ajouté ni versionné.
- Prévention : `conventions/csharp.md`, entrée `verrou-local-rendu-quoi-qu-il-arrive`. Chemins jumeaux vérifiés : `UnlockEnrichPersist` (ImapService, BackgroundEnrichmentProcessor) est déjà dans un `finally` sans appel distant avant ; `BackgroundSyncService` libère en dernier dans son `finally`, rien ne reste fermé.
- Anomalie d'outillage : la suite d'intégration (≈ 33 min) dépasse la limite de 30 min des commandes en arrière-plan de la session ; le premier passage a été coupé et la suite rejouée avec une limite de 2 h.
- DOD self-check : 5/5 — Fact BugHunter rouge puis vert ; unitaires des branches ; intégration succès + échec rouge puis vert ; e2e sans objet ; prévention consignée.
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-589 --code

### Synchronisation 1
- `api-mail` :
  - tête avant fusion : 298825f74cabbd84eb345a2f1661bdc024b2c595
  - base avant fusion : eb43f660b5353bb3bd09f2720a6bb7a9f57df09a
  - fusion : 684ca42e (`git merge --no-ff origin/develop`, apporte task-585 #431, task-591 #433, task-587 #434, task-588 #435)
  - Conflit (add/add) `tests/mss.mail.api.tests/BugHunterTests.cs` : le fichier de develop (task-587, test `MarquageLuGroupeEnLigneEmetUneTraceDeLecture`) est gardé tel quel, identique à `origin/develop`.
  - Preuve déplacée : `tests/mss.mail.api.tests/BugHunterTests.cs` → `tests/mss.mail.api.tests/ReceptionApresPanneLiberationRedisTests.cs` (`mss.mail.api.tests.ReceptionApresPanneLiberationRedisTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis`). Seul changement : le nom de la classe. Corps du test inchangé. Fichier et classe absents d'`origin/develop` et de la branche avant la fusion.
  - Modifications de code au-delà de la combinaison : aucune.
  - Build : vert (0 erreur, 1 min 08 s). Suite complète : verte, sans échec. domain 389, infrastructure 765, api 1 537, application 5 009 (1 skip), integration 1 709 (18 skips), soit 31 min 31 s pour la suite d'intégration. Les deux tests BugHunter, celui de la task et celui de task-587, sont rejoués ensemble et sont verts.
  - Vert marqué : api-mail 684ca42e (develop). Branche poussée.
- `**Reprises**` inchangé.
- Next step : /review task-589 --code (revue de la résolution)

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED
- approved at : api-mail 404fa9c1
- Relecteur : `reviewer` (sous-agent indépendant). Serena : utilisé (4 recherches)
- Règle 1b (comportement → test → preuve rouge) :
  - Lecture d'en-têtes `GET /api/v1/mail/folders/{folder}/emails/{ids}` dont la libération Redis échoue : 200, en-tête dans le JSON, ligne en base → `FetchLockReleaseFailureEndToEndTests.TheReadWhoseRedisReleaseFails_StillServesTheHeaderItStored` → rouge « Attendu 200, reçu 500 ».
  - Après la panne, relecture du 2 puis nouvel en-tête 3 servi et enregistré sur la même instance → `AfterARedisReleaseFailure_TheNextNewHeaderOfTheFolder_IsStillServed` → rouge « restée en attente plus de 20 s ».
  - `MailPromotionClaim` : sans objet, seul le texte de l'avertissement change (comportement couvert par `MailPromotionClaimTests.DisposeAsync_WhenTheReleaseFails_DoesNotThrow_TheClaimExpiresOnItsOwn`).
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante, sans effet).
- E2E (clause DOD) : aucun parcours médecin modifié, aucun scénario à versionner.
- Bloquants : aucun.
- Suggestions (non bloquantes) :
  - `DistributedLockReleaseExtensions.cs:34` : `MailboxPseudonym.OfKey` ne pseudonymise que l'adresse ; le nom du dossier (et l'UID pour la revendication de promotion) reste dans l'avertissement. Préexistant (même schéma depuis task-471, `TakeAsync` journalise déjà le dossier) : à traiter dans une task séparée.
  - `FetchLockReleaseFailureEndToEndTests` simule tout `IDistributedLockService` ; acceptable (le service Redis n'est pas modifié, la couche changée tourne pour de vrai ; le Fact BugHunter couvre le vrai `RedisDistributedLockService` sur un multiplexeur simulé).

## Sonar log
- Serveur 26.12.0 (`sonar.token`), analyse complète sur api-mail `404fa9c1` (build Release + 5 passes OpenCover, toutes vertes : 9 352 passés, 19 ignorés, 0 échec).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,9 %, 0 issue new-code, 0 hotspot à revoir.
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0 (rien à corriger)
- Phase 2 (legacy) : non jouée (best-effort, optionnelle : dette préexistante hors du périmètre de ce correctif)
- Build / tests : ✓ green. Aucun code modifié par cette étape : le vert marqué par `/develop` sur `404fa9c1` tient.
- Aucune règle corrigée à la main : rien à reporter dans `conventions/csharp.md`.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,9 % | 96,9 % | 0 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

> La baseline lue avant l'analyse est celle du dernier scan du serveur (une autre task, sur le même projet) : la ligne « New coverage » finale est celle de cette task.

### Synchronisation 1
- Analyse non rejouée. Depuis la tête d'avant la fusion (298825f7), la fusion 684ca42e est le seul code nouveau d'api-mail : `git rev-list --no-merges` ne trouve aucun commit hors fusion. Chaque côté a été analysé dans sa propre task, et la résolution a été relue par `/review --code` (passage 4). Le tableau des KPI ci-dessus reste celui de l'analyse d'origine.

## Mutation log
- Mutation non rejouée (synchronisation) : la fusion 684ca42e est le seul code nouveau d'api-mail depuis la tête d'avant la fusion. Le premier passage de task-589 a précédé l'étape /mutation (task-592), donc aucun score n'existe pour cette task.

## E2E log

### Synchronisation 1 (2026-12-23)

Socle + 0 scénario créé + 1 apporté par la synchronisation : E2E-AI-003 (task-591, `--since-base eb43f660`).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 45 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 42 s |

- Phases :
  - mobile : montage 80 s (build 17, reset 1, apphost 24, seed 37), suite 42 s, parité 0,4 s, attente de la voie Angular 40 s, démontage 2 s.
  - angular : backend 80 s, suite 81 s, parité 0,6 s.
- Périmètre (`scope.txt`) : `socle,E2E-AI-003`, identique dans les deux `*-lane.json`.
- Repos joués : api-mail 684ca42e, client-mobile cf4ec4d8 (develop), client-angular 9c4a59cf (feature/nova-mss-weda-integration).
- Porte `gate` : code 0. Quarantaines : aucune. Divergences ouvertes : aucune.
- Démontage : complet. Aucun conteneur e2e résiduel, ports libres une fois le démontage terminé.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-AI-003 | 1 | headless | L'assistant ouvert depuis une sélection remplace la vue chat, et la vue chat ouverte ensuite le remplace | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage d'origine (avant la synchronisation)

> ⚠️ **Flaky récurrent → task de stabilisation à ouvrir** : [angular] E2E-COMPOSE-001, 14ᵉ occurrence au registre (`conventions/e2e.md`), même signature (délai de 15 s au clic sur `delete-mail-btn`).

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 44 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 1 vert, 1 flaky, 0 rouge, 0 quarantaine | 3 min 42 s |

- Phases (voies jouées, `{voie}-lane.json`) : mobile — montage 124 s (build 50 + reset 1 + apphost 33 + seed 40), suite 36 s, parité 1 s, attente de la voie Angular 61 s, démontage 2 s ; angular — backend 124 s, suite 97 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par rapport à origin/develop)
- Repos joués : api-mail 404fa9c1, client-mobile cf4ec4d8 (develop), client-angular bf95153e (feature/nova-mss-weda-integration)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « rédaction — envoyer, recevoir, lire, supprimer » (E2E-COMPOSE-001)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 2 (validation finale) — APPROVED
- Build + tests : vert de /develop réutilisé (404fa9c1) avant fusion ; après fusion d'origin/develop (298825f7, sans conflit) : build + suite complète rejoués, verts (domain 389, infrastructure 763, api 1 534, application 4 993, integration 1 709 ; 0 échec), vert marqué par /review.
- Diff depuis l'approbation (404fa9c1) : aucun commit de la task (Sonar et lint n'ont rien modifié) ; seule la fusion de develop.
- DOD : 5/5 (Fact BugHunter rouge puis vert ; unitaires des branches ; intégration succès + échec rouge puis vert ; e2e sans objet, aucun parcours modifié ; prévention consignée dans `conventions/csharp.md`).
- E2E : **vert** (socle, deux voies jouées, parité verte, 1 flaky Angular récurrent).
- contract_impact (après fusion) : api-mcp, client-mobile, client-angular — aucun impact.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/436 — label `awaiting-human-merge`

### Passage 3 (synchronisation avec develop, demandée par l'humain le 2026-12-23) — CHANGES REQUESTED
La PR api-mail #436 est `CONFLICTING` depuis le merge de task-587 (#434). Sa CI était verte et la nuit e2e du
2026-12-23 est verte : seule la fusion manque.
- Dépôt : `api-mail`, branche `fix/hpf-task-589-bug-apres-une-panne-les-nouveaux`, partie de `eb43f660`.
- Commits arrivés sur `origin/develop` depuis : `15442217` (task-585, #431), `ef4419c7` (task-591, #433),
  `6a6ab174` (task-587, #434) et `e6b50c37` (task-588, #435).
- Fichier en conflit (add/add), le seul selon `git merge-tree` : `tests/mss.mail.api.tests/BugHunterTests.cs`. Les deux
  côtés y déclarent la **même** classe `mss.mail.api.tests.BugHunterTests` :
  - develop (task-587) : test `MarquageLuGroupeEnLigneEmetUneTraceDeLecture` ;
  - la task : test `LaReceptionResteLisibleApresUnePanneDeLiberationRedis`.

  **Garder les deux tests** (`agents/develop.md` Step 4, point 2b, depuis le 2026-12-23) :
  - le fichier de develop reste tel quel ;
  - le test de la task passe dans un fichier neuf dont le nom et la classe disent son comportement (par exemple
    `ReceptionApresPanneLiberationRedisTests`), nom du test inchangé, classe absente de `origin/develop` ;
  - le `## Develop log` cite le nouveau nom complet du test.

#### À corriger par la reprise
- S1 — synchroniser `api-mail` avec `origin/develop` (`/develop task-589 --synchro`), garder les deux tests comme
  décrit ci-dessus, puis rejouer le build et la suite complète. Ensuite `/review --code` sur la seule résolution, puis
  la validation finale, qui remet la PR #436 à jour. La CI de la PR doit repasser au vert.

#### Arbitrage humain
Aucun nouveau. Synchronisation demandée par l'humain le 2026-12-23 (`/pilote --reprendre task-589`).

### Passage 4 (revue de la synchronisation) — APPROVED
- approved at : api-mail 684ca42e (fusion de la Synchronisation 1)
- Résolution relue (`git show --remerge-diff 684ca42e`) : un seul conflit, `tests/mss.mail.api.tests/BugHunterTests.cs`.
  - Côté develop (task-587) : le fichier est conservé, octet pour octet identique à `origin/develop`. Le test `MarquageLuGroupeEnLigneEmetUneTraceDeLecture` est intact.
  - Côté task : le test `LaReceptionResteLisibleApresUnePanneDeLiberationRedis` passe dans `ReceptionApresPanneLiberationRedisTests.cs`. Seul le nom de classe change (diff d'une ligne avec 298825f7). Le test n'est ni affaibli ni supprimé.
  - Les deux tests ont été rejoués verts ensemble.
  - Aucune autre modification de code dans la fusion.
- 4a bis : le diff de la task n'ajoute plus aucun `BugHunterTests`. Les trois fichiers `BugHunterTests.cs` présents viennent tous d'`origin/develop`.
- contract_impact (après fusion) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact. Les avertissements de lecture tolérante sont sans effet.
- Relecteur : revue de la résolution seule (diff d'une ligne), sans sous-agent. Serena : non sollicité, `git grep` utilisé.
- Bloquants : aucun.

### Passage 5 (validation finale après la synchronisation 1) — APPROVED
- Build + tests : vert de /develop réutilisé (api-mail 684ca42e, `green.py check`). `origin/develop` n'a pas avancé depuis la fusion.
- Diff depuis l'approbation (684ca42e) : aucun commit.
- DOD : 5/5, inchangé. Le Fact BugHunter s'appelle désormais `mss.mail.api.tests.ReceptionApresPanneLiberationRedisTests.LaReceptionResteLisibleApresUnePanneDeLiberationRedis`, toujours vert.
- E2E : **vert** après synchronisation (socle + E2E-AI-003 apporté par develop, deux voies, parité verte, 0 flaky).
- contract_impact : api-mcp, client-mobile, client-angular, aucun impact.
- PR api-mail #436 : de nouveau MERGEABLE. CI `build` verte sur 684ca42e. Corps mis à jour (en-tête de synchronisation, nouveau nom du test, e2e). Label `awaiting-human-merge` conservé.


## Merged

- Fusion le 23 décembre 2026 à 08 h 33 min 39 s UTC par `/merge 589 --i-tested`.
- `api-mail` — PR #436 fusionnée par squash dans `develop` au commit `a0d42a624818b2c0685aa8b66c601f37de7c63ed`.
- Label `awaiting-human-merge` retiré. Branche distante supprimée, aucune copie locale ni staging associée.
- Nuit E2E du 23 décembre 2026 verte.
- CI sur `develop` encore en cours après deux minutes, résultat à vérifier — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51287754608
