# task-604 — [BUG] Une panne de lecture fait passer la boîte de réception pour vide

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-8930b566e6730f5b (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous passez de votre messagerie personnelle à celle du cabinet, où un nouveau courrier est annoncé.

### Le problème

Si la messagerie tarde à répondre pendant le chargement de ce courrier, elle peut renvoyer une liste vide sans signaler la panne.

### Le risque pour vous

Vous pourriez croire que vous n’avez rien reçu et reporter la consultation de ce courrier.

### Le comportement attendu

Vous devriez être averti et pouvoir retrouver votre courrier dès le retour du service.

### Comment vérifier la correction

1. Avec l’équipe de test, préparez deux boîtes fictives et une panne limitée au chargement du seul courrier de la seconde, encore en attente de synchronisation.
2. Passez à la seconde boîte et ouvrez sa réception.
3. Faites confirmer que la panne a bien touché ce courrier et vérifiez si un avertissement et un moyen de réessayer apparaissent.
4. Après rétablissement, relancez le chargement et vérifiez que le courrier annoncé apparaît une seule fois.

### Niveau de preuve

L’essai a renvoyé une liste vide pendant la panne, puis le courrier annoncé après rétablissement. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-8930b566e6730f5b).

## Titre
[BUG] Une panne de lecture fait passer la boîte de réception pour vide

## Sévérité
MINOR — Fréquence : occasionnel — en changeant de boîte, le praticien peut demander la liste avant la synchronisation d’un nouveau courrier. Une interruption passagère peut alors survenir pendant la lecture de son en-tête.
Écran : non vérifié.
Dans l’essai initial, le contrôleur a répondu 200 avec une liste vide et sans code d’erreur. Le même numéro a été restitué après reprise. Si le client présentait cette réponse comme une réception vide, le praticien pourrait différer sa consultation. Aucune perte de message n’est établie.

## Fonctionnalité concernée
Messages · Chargement de la boîte de réception après un changement de messagerie (E2E-MAILBOX-001). (api-mail)

## Description du problème
La boîte choisie est en ligne. INBOX annonce un message dont l’en-tête manque encore en local. Le serveur dépasse le délai pendant la lecture de cet en-tête.

Le contrôleur renvoie 200 avec une liste vide et sans code d’erreur. Quand le délai simulé est levé, la lecture du même numéro renvoie bien un message.

## Impact utilisateur et métier
Fréquence : occasionnel — en changeant de boîte, le praticien peut demander la liste avant la synchronisation d’un nouveau courrier. Une interruption passagère peut alors survenir pendant la lecture de son en-tête.
Écran : non vérifié.
Dans l’essai initial, le contrôleur a répondu 200 avec une liste vide et sans code d’erreur. Le même numéro a été restitué après reprise. Si le client présentait cette réponse comme une réception vide, le praticien pourrait différer sa consultation. Aucune perte de message n’est établie.

## Prérequis de reproduction
Variante distincte d’E2E-MAILBOX-001, sans suppression. Sur un banc isolé, préparer deux boîtes fictives accessibles en ligne au même praticien, dont une seconde boîte de cabinet organisationnelle. Ouvrir la première. Pour la seconde, préparer INBOX sans filtre, avec un seul message sur le serveur, numéro 7. Mettre en cache le statut et les numéros du dossier, avec un message et 8 comme prochain numéro. Laisser l’en-tête 7 absent du dépôt local et empêcher tout préchargement concurrent. L’équipe de test doit pouvoir simuler et observer un dépassement de délai limité à la lecture de cet en-tête. Le test automatisé commence dans la seconde boîte déjà sélectionnée.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Avant de changer de boîte, demander à l’équipe de test d’armer la panne pour la seule lecture IMAP de l’en-tête 7 dans INBOX de la seconde boîte. Laisser le dossier, la connexion et les verrous disponibles.
2. Depuis la messagerie de test, sélectionner la boîte du cabinet et ouvrir sa réception sans filtre. Vérifier que le dossier annonce uniquement le numéro 7 et que son en-tête reste absent localement.
3. Observer la demande de liste pour ce seul numéro, sans comptage des conversations. Avant de lever la panne, faire confirmer que cette demande a déclenché la lecture de l’en-tête 7 et que le délai a expiré. Sans cette confirmation, reprendre la préparation. Relever le statut, le code, le contenu de la réponse et, séparément, ce que montre l’écran.
4. Rétablir la lecture et renouveler la même demande depuis la même boîte, par le réessai proposé ou en rouvrant la réception. Contrôler que la réponse contient uniquement le message 7. Vérifier séparément qu’il apparaît une seule fois à l’écran.

## Résultat observé
Le contrôleur renvoie 200 avec une liste vide et sans code d’erreur. Quand le délai simulé est levé, la lecture du même numéro renvoie bien un message.

## Résultat attendu
Le contrôleur signale 503 MAIL_SERVER_UNAVAILABLE. Le client devrait alors afficher « La liste des messages est momentanément indisponible. » avec « Réessayer ». Une fois la lecture rétablie, le seul message annoncé doit être disponible.

## Critères d'acceptation
1. INBOX annonce le seul numéro 7. Le délai expire pendant la lecture de son en-tête absent localement. La liste répond 503 avec le code MAIL_SERVER_UNAVAILABLE et aucun en-tête n’est enregistré.
2. Après rétablissement, la même demande répond 200 avec un seul message, numéro 7 dans INBOX. Le dépôt de test contient cet unique en-tête.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterListeApresPanneMessagerieTests.LaLectureEnPanneSignaleUneIndisponibilitePourLeMessageAnnonce dans tests/mss.mail.api.tests/BugHunterListeApresPanneMessagerieTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterListeApresPanneMessagerieTests.cs b/tests/mss.mail.api.tests/BugHunterListeApresPanneMessagerieTests.cs
new file mode 100644
index 00000000..3df7eff0
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterListeApresPanneMessagerieTests.cs
@@ -0,0 +1,169 @@
+using System.Globalization;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.Application.Constants;
+using mss.mail.application.Exceptions;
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
+public sealed class BugHunterListeApresPanneMessagerieTests
+{
+    [Fact]
+    public async Task LaLectureEnPanneSignaleUneIndisponibilitePourLeMessageAnnonce()
+    {
+        const string dossier = "INBOX";
+        const uint uid = 7;
+        var ct = TestContext.Current.CancellationToken;
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test" };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var cache = Substitute.For<IResilientCacheService>();
+        cache.GetAsync<FolderUidsCache>(RedisKeys.Folder.Uids(contexte.Email, dossier), Arg.Any<CancellationToken>())
+            .Returns(new FolderUidsCache([uid], 8));
+        cache.GetAsync<FolderStatusCache>(RedisKeys.Folder.Status(contexte.Email, dossier), Arg.Any<CancellationToken>())
+            .Returns(new FolderStatusCache(1, 1, 8, new DateTime(2026, 12, 23, 9, 0, 0, DateTimeKind.Utc)));
+        var stock = new Dictionary<uint, MailDto>();
+        using var depot = Substitute.For<IMailRepository>();
+        depot.GetMailsByUidsAsync(dossier, Arg.Any<IEnumerable<uint>>(), MailBuildType.Header, Arg.Any<bool>())
+            .Returns(c => c.ArgAt<IEnumerable<uint>>(1).Where(stock.ContainsKey).ToDictionary(id => id, id => stock[id]));
+        depot.AddNewMail(Arg.Any<MailDto>()).Returns(c => Enregistrer(stock, c.Arg<MailDto>()));
+        var verrous = Substitute.For<IDistributedLockService>();
+        verrous.TryAcquireLeaseAsync(Arg.Any<string>(), Arg.Any<TimeSpan>(), Arg.Any<CancellationToken>())
+            .Returns(c => new DistributedLease(c.Arg<string>(), "lot-test"));
+
+        var connexion = Substitute.For<IImapConnectionService>();
+        using var client = Substitute.For<IImapClientWrapper>();
+        var boite = Substitute.For<IMailFolder>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        client.GetFolderAsync(dossier, Arg.Any<CancellationToken>()).Returns(boite);
+        boite.IsOpen.Returns(true);
+        var resume = Substitute.For<IMessageSummary>();
+        resume.UniqueId.Returns(new UniqueId(uid));
+        var constructeur = Substitute.For<IEmailBuildingService>();
+        constructeur.BuildHeaderOnlyMailDto(dossier, new UniqueId(uid), resume)
+            .Returns(new MailDto { FolderPath = dossier, Uid = uid });
+        var panne = new TimeoutException("Délai de lecture dépassé");
+        var enPanne = true;
+        var echecs = 0;
+        boite.FetchAsync(Arg.Is<IList<UniqueId>>(ids => ids.Count == 1 && ids[0].Id == uid),
+                Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>())
+            .Returns(_ => LireResumeAsync(enPanne, panne, resume, ref echecs));
+
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        var dossiers = Substitute.For<IFolderRepository>();
+        var audit = Substitute.For<IAuditService>();
+        var flags = Substitute.For<IEmailFlagService>();
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), cache, verrous, Substitute.For<IMailEnrichmentNotifier>(),
+            dossiers, connexion, null!, constructeur, audit, // Aucun traitement XDM pour une liste d’en-têtes.
+            Substitute.For<IHtmlBodySanitizer>());
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var controleur = new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), flags, Substitute.For<IImapFolderService>(),
+            Substitute.For<IDraftCacheRepository>(), Substitute.For<IMailCancellationService>(), audit, depot, contexte);
+
+        Assert.True(MailServerOutage.IsUnreachable(panne));
+        Assert.True(mode.IsOnlineMode);
+        Assert.Empty(stock);
+        var ouverture = await controleur.GetFolderAsync(dossier, ct);
+        var ok = Assert.IsType<OkObjectResult>(ouverture);
+        var reception = Assert.IsType<FolderDto>(ok.Value);
+        Assert.Equal(1, reception.Count);
+        var annonce = Assert.Single(reception.Uids);
+        Assert.Equal(uid, annonce);
+        Assert.Equal(dossier, reception.Path);
+        Assert.Equal(0, echecs);
+        await boite.DidNotReceive().FetchAsync(Arg.Any<IList<UniqueId>>(),
+            Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>());
+        Task<IActionResult> Lire() => controleur.GetEmailsByIdsAsync(
+            reception.Path, annonce.ToString(CultureInfo.InvariantCulture), ct, includeThreadCounts: false);
+
+        int? statut;
+        string? code;
+        int? nombre = null;
+        var lecture = Lire();
+        var incident = await Record.ExceptionAsync(() => lecture);
+        switch (incident)
+        {
+        default:
+        {
+            // Une exception inattendue se propage en relisant la même tâche.
+            var resultat = await lecture;
+            var objet = resultat as ObjectResult;
+            statut = objet?.StatusCode;
+            code = objet?.Value is ProblemDetails erreur && erreur.Extensions.TryGetValue("code", out var valeur)
+                ? valeur?.ToString() : null;
+            nombre = (objet?.Value as List<MailDto>)?.Count;
+            break;
+        }
+        case UnavailableException erreur:
+        {
+            var correspondance = GlobalExceptionHandler.Map(erreur);
+            statut = correspondance.StatusCode;
+            code = GlobalExceptionHandler.CodeOf(erreur, correspondance);
+            break;
+        }
+        }
+        Assert.True(echecs > 0);
+        await depot.Received().GetMailsByUidsAsync(dossier,
+            Arg.Is<IEnumerable<uint>>(ids => ids.SequenceEqual(new[] { annonce })), MailBuildType.Header, Arg.Any<bool>());
+        await boite.Received().FetchAsync(Arg.Is<IList<UniqueId>>(ids => ids.Count == 1 && ids[0].Id == annonce),
+            Arg.Is<IFetchRequest>(demande => demande.Items.HasFlag(MessageSummaryItems.Headers)), Arg.Any<CancellationToken>());
+        await depot.DidNotReceive().AddNewMail(Arg.Any<MailDto>());
+        await depot.DidNotReceive().DeleteMailAsync(dossier, annonce);
+        await depot.DidNotReceive().DeleteMailsByUidsAsync(dossier, Arg.Any<IEnumerable<uint>>());
+        Assert.Empty(stock);
+
+        // Contrôle sans panne pour le même message, toujours absent du stockage local.
+        enPanne = false;
+        var reprise = await Lire();
+        var succes = Assert.IsType<OkObjectResult>(reprise);
+        var liste = Assert.IsType<List<MailDto>>(succes.Value);
+        var message = Assert.Single(liste);
+        Assert.Equal(annonce, message.Uid);
+        Assert.Equal(200, succes.StatusCode);
+        Assert.Equal(dossier, message.FolderPath);
+        var conserve = Assert.Single(stock.Values);
+        Assert.Equal(annonce, conserve.Uid);
+        Assert.Equal(dossier, conserve.FolderPath);
+        await depot.Received(1).AddNewMail(Arg.Is<MailDto>(m => m.Uid == annonce && m.FolderPath == dossier));
+
+        Assert.True(statut == 503 && code == MailUnavailabilityCodes.MailServerUnavailable,
+            $"Lecture interrompue du seul message annoncé : 503 MAIL_SERVER_UNAVAILABLE attendu, reçu {statut}, code {code ?? "absent"}, messages renvoyés : {nombre}.");
+    }
+
+    private static Task<IList<IMessageSummary>> LireResumeAsync(
+        bool enPanne, TimeoutException panne, IMessageSummary resume, ref int echecs)
+    {
+        if (!enPanne) return Task.FromResult<IList<IMessageSummary>>([resume]);
+        echecs++;
+        return Task.FromException<IList<IMessageSummary>>(panne);
+    }
+
+    private static Guid Enregistrer(Dictionary<uint, MailDto> stock, MailDto mail)
+    {
+        stock[mail.Uid] = mail;
+        return Guid.Empty;
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterListeApresPanneMessagerieTests.LaLectureEnPanneSignaleUneIndisponibilitePourLeMessageAnnonce`

Avant correction, deux échecs attendus et observés sur 7047686868f29136097d94c79ce1f6eed249e89e. Assertion relevée « Lecture interrompue du seul message annoncé : 503 MAIL_SERVER_UNAVAILABLE attendu, reçu 200, code absent, messages renvoyés : 0. ».

## Analyse technique
E2E-MAILBOX-001 vérifie qu’une suppression reste dans la première boîte malgré une bascule immédiate. La seconde boîte organisationnelle est préchargée, en-têtes compris. La variante prépare séparément un en-tête manquant. Dans src/Api/Controllers/V1/MailController.cs:43,316-349,487-526, les actions correspondent à /api/v1/mail/folders/INBOX puis /api/v1/mail/folders/INBOX/emails/7?includeThreadCounts=false. Le test les appelle directement pour une seule boîte. Dans src/Application/Services/Implementation, MailDataProviderFactory.cs:15-23 sélectionne le fournisseur en ligne. ImapService.cs:546-574,599-619 distingue le cache du dossier des en-têtes. GetEmailFromUidsAsync traite même un numéro unique par lots (1617-1632). Le numéro manque en base au premier contrôle puis sous verrou (2753-2797,2823-2836,2904-2914). Le verrou distribué est acquis et la lecture démarre (2838-2865). FetchAndSaveHeaderBlockAsync appelle TryFetchEmailSummariesAsync sans activer la propagation (3222-3226,3271-3303). Le délai intercepté produit une valeur nulle. ProcessEmailUidAsync ignore ce lot (3190-3194). OnlineMailDataProvider.cs:81-90,123 renvoie la liste vide comme succès. La lecture individuelle de FetchSingleEmailAsync active la propagation et classe la panne (ImapService.cs:4787-4813). Les deux rejeux fournis du test initial ont relevé 200, zéro message et aucun code, puis la restitution du numéro 7. La version renforcée vérifie la demande d’en-tête avant la levée de la panne, l’absence d’écriture indue et l’unique ajout à la reprise. Le dépôt, le cache, le verrou distribué et la messagerie sont simulés. Le changement de boîte, le transport HTTP et l’écran restent à vérifier séparément.

Contrat vérifié dans Dans api-mail, src/Application/Session/MailServerOutage.cs:32-46 classe TimeoutException comme une indisponibilité de lecture. tests/mss.mail.application.tests/Session/MailServerOutageTests.cs:28-30 vérifie ce classement. src/Application/Services/Implementation/ImapService.cs:1000-1013 applique ce contrat dans ReadFailure. src/Api/Helpers/ResultModelExtensions.cs:76-87,112-116,174-182 et tests/mss.mail.api.tests/Helpers/ResultExtensionsTests.cs:35-49 établissent la réponse 503 MAIL_SERVER_UNAVAILABLE en application/problem+json. e2e/scenarios.yml:1486-1496 et tests/mss.mail.e2e/E2eSeed.cs:131-138,446-463 décrivent le parcours officiel et son préchargement, distincts de cette simulation. Invariant — Si la lecture du seul en-tête annoncé échoue parce que la messagerie ne répond plus, la liste doit signaler l’indisponibilité et permettre un nouvel essai.

## Pistes de correction
Conserver l’information de panne jusqu’à la réponse de liste. Distinguer une lecture interrompue d’une recherche réussie qui ne retrouve plus le message demandé.

## Recette après correction
1. Sur le banc, vérifier que la réponse HTTP de liste pendant la panne porte le statut 503, le type application/problem+json et le code MAIL_SERVER_UNAVAILABLE. Contrôler l’absence d’ajout ou de suppression dans le dépôt.
2. Lever la panne et redemander le même numéro. Vérifier le statut 200 et une seule occurrence du message 7 dans INBOX, dans la réponse et dans le dépôt.
3. Sur le client web, contrôler séparément que la liste signale l’indisponibilité et propose un nouvel essai. Après reprise, vérifier que l’avertissement disparaît et que le seul message annoncé apparaît une fois.
4. Sans panne, vérifier que le même message est accessible dès la première demande. Avec une réception réellement vide, vérifier que le dossier annonce zéro message et que l’écran ne signale aucune panne.

## Traçabilité
Finding BH-8930b566e6730f5b, investigation 747edd2faa20409f959e7f73dea93464, unité 05103ec1b3b62d3dac72990a9e9cbd65d976b0f34e12d523ee22474de474f510, détection 2026-12-23.
Versions {"api-mail": "7047686868f29136097d94c79ce1f6eed249e89e", "client-angular": "e0909e7bcd0db0db95f97427fe08cd05f19c9512", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/747edd2faa20409f959e7f73dea93464.json, state/proofs/4e0681f1274b4ee48620ca2f629ae53f.json, state/proofs/4a0af288d9944f8d8e04149dd5933675.json.

## Objectif
Le contrôleur signale 503 MAIL_SERVER_UNAVAILABLE. Le client devrait alors afficher « La liste des messages est momentanément indisponible. » avec « Réessayer ». Une fois la lecture rétablie, le seul message annoncé doit être disponible.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterListeApresPanneMessagerieTests.LaLectureEnPanneSignaleUneIndisponibilitePourLeMessageAnnonce, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.BugHunterListeApresPanneMessagerieTests.LaLectureEnPanneSignaleUneIndisponibilitePourLeMessageAnnonce"

Variante distincte d’E2E-MAILBOX-001, sans suppression. Sur un banc isolé, préparer deux boîtes fictives accessibles en ligne au même praticien, dont une seconde boîte de cabinet organisationnelle. Ouvrir la première. Pour la seconde, préparer INBOX sans filtre, avec un seul message sur le serveur, numéro 7. Mettre en cache le statut et les numéros du dossier, avec un message et 8 comme prochain numéro. Laisser l’en-tête 7 absent du dépôt local et empêcher tout préchargement concurrent. L’équipe de test doit pouvoir simuler et observer un dépassement de délai limité à la lecture de cet en-tête. Le test automatisé commence dans la seconde boîte déjà sélectionnée.

1. Avant de changer de boîte, demander à l’équipe de test d’armer la panne pour la seule lecture IMAP de l’en-tête 7 dans INBOX de la seconde boîte. Laisser le dossier, la connexion et les verrous disponibles.
2. Depuis la messagerie de test, sélectionner la boîte du cabinet et ouvrir sa réception sans filtre. Vérifier que le dossier annonce uniquement le numéro 7 et que son en-tête reste absent localement.
3. Observer la demande de liste pour ce seul numéro, sans comptage des conversations. Avant de lever la panne, faire confirmer que cette demande a déclenché la lecture de l’en-tête 7 et que le délai a expiré. Sans cette confirmation, reprendre la préparation. Relever le statut, le code, le contenu de la réponse et, séparément, ce que montre l’écran.
4. Rétablir la lecture et renouveler la même demande depuis la même boîte, par le réessai proposé ou en rouvrant la réception. Contrôler que la réponse contient uniquement le message 7. Vérifier séparément qu’il apparaît une seule fois à l’écran.

1. Sur le banc, vérifier que la réponse HTTP de liste pendant la panne porte le statut 503, le type application/problem+json et le code MAIL_SERVER_UNAVAILABLE. Contrôler l’absence d’ajout ou de suppression dans le dépôt.
2. Lever la panne et redemander le même numéro. Vérifier le statut 200 et une seule occurrence du message 7 dans INBOX, dans la réponse et dans le dépôt.
3. Sur le client web, contrôler séparément que la liste signale l’indisponibilité et propose un nouvel essai. Après reprise, vérifier que l’avertissement disparaît et que le seul message annoncé apparaît une fois.
4. Sans panne, vérifier que le même message est accessible dès la première demande. Avec une réception réellement vide, vérifier que le dossier annonce zéro message et que l’écran ne signale aucune panne.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-604.md.

Empreinte BugHunter 8930b566e6730f5b91151996c3c389e18e5c5cee530bf650dfd6367b15ca35b7
