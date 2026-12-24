# task-605 — [BUG] « Synthèse IA » signale une erreur inattendue quand la messagerie ne répond plus

**Repos**: api-mail, client-angular
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-d4da9a43430e6cf0 (P2)
**Contre-analyse**: registre — 2026-12-24 (mineur, rare) ; décision humaine du 2026-12-24 : développer (chemin léger sur le poste : correctif de quelques lignes, sans cycle complet)
**Sonar**: bypass — décision humaine du 2026-12-24 (chemin léger : un appel à `PropagateFailure` à la place d'une réécriture en `Error`)
**E2E**: bypass — décision humaine du 2026-12-24 (chemin léger : aucun parcours e2e ne coupe la messagerie pendant une synthèse ; l'encart de weda2 est prouvé par sa spec)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous demandez une synthèse dans une boîte déléguée. La messagerie cesse de répondre.

### Le problème

Une erreur inattendue est signalée avec une référence, sans explication.

### Le risque pour vous

Vous pourriez attribuer la panne à la synthèse en contactant le support.

### Le comportement attendu

La réponse devrait vous indiquer que la messagerie ne répond pas et vous inviter à réessayer.

### Comment vérifier la correction

1. Demandez à l’équipe de test une boîte déléguée fictive en ligne avec la synthèse activée et deux messages.
2. Vérifiez que la synthèse du premier message restitue son résumé enregistré.
3. Faites garder uniquement l’en-tête du second message, sans résumé en mémoire, jusqu’à votre demande.
4. Faites simuler un délai dépassé uniquement quand cette demande interrogera le dossier de réception à distance.
5. Demandez sa synthèse et vérifiez avec l’équipe le motif et la référence dans la réponse.
6. Après rétablissement, faites enregistrer le résumé « Reprise » pour ce message et vérifiez qu’une nouvelle demande le restitue.

### Niveau de preuve

L’essai a rendu le résumé témoin puis une erreur générique avec une référence. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Un seul défaut (BugHunter BH-d4da9a43430e6cf0), corrigé dans api-mail, et son écran dans client-angular (ajouté le 2026-12-24, décision humaine : sans lui, le 503 fait taire l'intercepteur de weda2 et l'encart garde le message technique d'Angular).

## Contre-analyse (2026-12-24)

- **Déclencheur réaliste** : trois conditions ensemble — synthèse absente du cache, message non encore analysé (seul l’en-tête est en base), serveur IMAP en délai dépassé à cet instant. Fréquence : rare.
- **Effet à l’écran** : client-mobile affiche le détail du ProblemDetails (`mail-summary.component.ts:160-168`) : message générique aujourd’hui, « Le serveur de messagerie ne répond pas… » après correction. client-angular n’y gagne rien : la vue du message affiche le message technique d’Angular (`features/mail/components/mail-summary.component.ts:110-115`), la carte de synthèse ignore l’erreur (`ui/mail-summary/mail-summary.component.ts:258-260`).
- **Voisins de même cause** : `EmailSummaryService.ProcessEmailSummariesAsync` aplatit tout échec de lecture en `Error` ; un message supprimé ailleurs (`NotFound`) donne aussi 500. Le correctif rend les deux statuts.
- **Chemin sensible** : aucun ; aucune donnée, aucun droit, aucune trace modifiés.
- **Test fragile** : la preuve de BugHunter est unitaire (contrôleur et IMAP simulés) ; la règle 1b demande en plus un test d’intégration sur la vraie route.
- **Gravité × fréquence** : mineur × rare → registre. Décision humaine du 2026-12-24 : développer, par un chemin léger (correctif sûr, sans effet de bord, quelques lignes) plutôt qu’un cycle complet.

## Titre
[BUG] « Synthèse IA » signale une erreur inattendue quand la messagerie ne répond plus

## Sévérité
MINOR — Fréquence : occasionnel — un message récent peut figurer dans la liste avant son analyse. Si seul son en-tête est enregistré et que la synthèse manque en cache, la demande nécessite une lecture distante qui peut expirer lors d’une panne passagère.
Écran : non vérifié.
Les deux essais fournis montrent une réponse 500 avec une référence et un détail générique, sans code de panne de messagerie. Le médecin pourrait attribuer l’incident au service de synthèse en contactant le support. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Synthèse IA d’un message dans une boîte déléguée et identification d’une panne pour le support. (api-mail)

## Description du problème
La synthèse est activée, le résumé est absent du cache et seul l’en-tête du message est enregistré. Le serveur de messagerie ne répond plus à la demande du dossier de réception.

La demande de synthèse reçoit HTTP 500 avec un message générique en anglais et une référence de suivi, sans code de panne de messagerie.

## Impact utilisateur et métier
Fréquence : occasionnel — un message récent peut figurer dans la liste avant son analyse. Si seul son en-tête est enregistré et que la synthèse manque en cache, la demande nécessite une lecture distante qui peut expirer lors d’une panne passagère.
Écran : non vérifié.
Les deux essais fournis montrent une réponse 500 avec une référence et un détail générique, sans code de panne de messagerie. Le médecin pourrait attribuer l’incident au service de synthèse en contactant le support. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Sur un banc en mémoire, préparer une boîte fictive déjà rattachée en délégation, en ligne, avec la synthèse activée. Dans INBOX, enregistrer le contenu et le résumé « Témoin » du message 41. Pour le 42, conserver uniquement l’en-tête jusqu’à la demande, sans contenu local ni résumé en cache. Prévoir une connexion simulée réussie et pouvoir interrompre uniquement la lecture du dossier.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Demander la synthèse du message 41 sur la route /api/v1/mail/folders/INBOX/emails/summary/41. Relever le résumé et les appels distants.
2. Pour le message 42, vérifier à nouveau l’absence de contenu et de résumé en cache. Faire dépasser le délai de réponse à la résolution distante de INBOX lors de la demande sur /api/v1/mail/folders/INBOX/emails/summary/42.
3. Conserver la réponse de panne et relever les appels au dépôt et à la messagerie.
4. Lever la panne, fournir au dépôt le contenu du 42 avec le résumé « Reprise » puis redemander sa synthèse.
5. Désactiver la synthèse et répéter la demande pour le 42.

## Résultat observé
La demande de synthèse reçoit HTTP 500 avec un message générique en anglais et une référence de suivi, sans code de panne de messagerie.

## Résultat attendu
Le serveur indique que la messagerie ne répond pas et invite à réessayer dans quelques instants. Le code MAIL_SERVER_UNAVAILABLE accompagne la référence de suivi.

## Critères d'acceptation
Le témoin donne 200 et markdownSummary vaut « Témoin » sans connexion distante. Pour le 42, la lecture distante de INBOX a lieu. La réponse de panne est en application/problem+json, avec statut HTTP et status égaux à 503, code MAIL_SERVER_UNAVAILABLE, detail égal à « Le serveur de messagerie ne répond pas. Réessayez dans quelques instants. », traceId non vide et aucun champ markdownSummary. La reprise donne 200 avec « Reprise ». La même demande avec la synthèse désactivée donne 404.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterSyntheseIndisponibiliteTests.SyntheseDistingueLaPanneDeMessagerie dans tests/mss.mail.api.tests/BugHunterSyntheseIndisponibiliteTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterSyntheseIndisponibiliteTests.cs b/tests/mss.mail.api.tests/BugHunterSyntheseIndisponibiliteTests.cs
new file mode 100644
index 00000000..ba289252
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterSyntheseIndisponibiliteTests.cs
@@ -0,0 +1,184 @@
+using System.Net;
+using System.Text.Json;
+using Ardalis.Result;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Hosting;
+using Microsoft.Extensions.Logging;
+using Microsoft.SemanticKernel;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.Application.Constants;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+using NSubstitute.Extensions;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterSyntheseIndisponibiliteTests
+{
+    [Fact]
+    public async Task SyntheseDistingueLaPanneDeMessagerie()
+    {
+        const string route = "/api/v1/mail/folders/INBOX/emails/summary/";
+        var ct = TestContext.Current.CancellationToken;
+        var contexte = new UserContextInfo
+        {
+            Email = "dr.exemple@exemple.test", IsOnlineMode = true, MailboxRole = MailboxRole.Delegate
+        };
+        var options = Substitute.For<IFeatureFlagService>();
+        options.IsEnabledAsync(FeatureFlags.AiPipeline, Arg.Any<CancellationToken>()).Returns(true);
+        using var messages = Substitute.For<IMailRepository>();
+        messages.GetMailAsync("INBOX", 41, MailBuildType.WithContent).Returns(new MailDto
+        {
+            FolderPath = "INBOX", Uid = 41,
+            Content = new MailContentDto { FolderPath = "INBOX", Uid = 41, Summary = "Témoin" }
+        });
+        var entete = new MailDto { FolderPath = "INBOX", Uid = 42 };
+        messages.GetMailAsync("INBOX", 42, MailBuildType.WithContent).Returns(entete);
+        var sessions = Substitute.For<IMailClientSessionManager>();
+        sessions.AcquireLockAsync(Arg.Any<UserContextInfo>(), Arg.Any<string>(), Arg.Any<ILogger>(),
+                Arg.Any<CancellationToken>(), Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(a => ImapLockScope.AcquireAsync(sessions, contexte, (string)a[1], (ILogger)a[2], (CancellationToken)a[3]));
+        using var serveur = Substitute.For<IImapClientWrapper>();
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(serveur));
+        var panne = new TimeoutException();
+
+        using var hote = new HostBuilder().ConfigureWebHost(web => web
+            .UseTestServer()
+            .ConfigureServices(s =>
+            {
+                s.AddLogging();
+                s.AddRouting();
+                s.AddMssProblemDetails();
+                s.AddExceptionHandler<GlobalExceptionHandler>();
+                s.AddControllers().AddApplicationPart(typeof(MailController).Assembly);
+                s.AddApiVersioning(o => o.ApiVersionReader = new UrlSegmentApiVersionReader()).AddMvc();
+                s.AddSingleton(contexte);
+                s.AddSingleton(options);
+                s.AddSingleton(messages);
+                s.AddSingleton(sessions);
+                s.AddSingleton(connexion);
+                s.AddSingleton<IResilientCacheService>(NoOpResilientCacheService.Instance);
+                s.AddSingleton(Kernel.CreateBuilder().Build());
+                s.AddSingleton<IImapService, ImapService>();
+                s.AddSingleton<IEmailSummaryService, EmailSummaryService>();
+                s.AddSingleton<IFolderPathGuard, FolderPathGuard>();
+                s.AddSingleton<IConnectionModeService, ConnectionModeService>();
+                s.AddSingleton<ModelStateLogger>();
+                s.AddSingleton<ServiceImplementation>();
+                s.AddSingleton<MailDataProviderFactory>();
+                s.AddSingleton<OnlineMailDataProvider>();
+                s.AddSingleton<OfflineMailDataProvider>();
+                s.AddSingleton(Substitute.For<IFolderRepository>());
+                s.AddSingleton(Substitute.For<IMailMessagePublisher>());
+                s.AddSingleton(Substitute.For<IDistributedLockService>());
+                s.AddSingleton(Substitute.For<IMailEnrichmentNotifier>());
+                s.AddSingleton(Substitute.For<IIheXdmProcessingService>());
+                s.AddSingleton(Substitute.For<IEmailBuildingService>());
+                s.AddSingleton(Substitute.For<IHtmlBodySanitizer>());
+                s.AddSingleton(Substitute.For<ISmtpService>());
+                s.AddSingleton(Substitute.For<IEmailFlagService>());
+                s.AddSingleton(Substitute.For<IPendingActionService>());
+                s.AddSingleton(Substitute.For<IMdnService>());
+                s.AddSingleton(Substitute.For<IImapFolderService>());
+                s.AddSingleton(Substitute.For<IDraftCacheRepository>());
+                s.AddSingleton(Substitute.For<IMailCancellationService>());
+                s.AddSingleton(Substitute.For<IAuditService>());
+            })
+            .Configure(app =>
+            {
+                app.UseRouting();
+                app.UseExceptionHandler();
+                app.UseEndpoints(routes => routes.MapControllers());
+            })).Build();
+        await hote.StartAsync(ct);
+        using var client = hote.GetTestClient();
+        Assert.True(contexte.IsOnlineMode);
+        Assert.Equal(MailboxRole.Delegate, contexte.MailboxRole);
+        Assert.Null(entete.Content);
+        Assert.True(MailServerOutage.IsUnreachable(panne));
+
+        // Témoin négatif : une synthèse déjà enregistrée reste lisible sans interroger le serveur.
+        using var temoin = await client.GetAsync(route + "41", ct);
+        Assert.Equal(HttpStatusCode.OK, temoin.StatusCode);
+        using var synthese = JsonDocument.Parse(await temoin.Content.ReadAsStringAsync(ct));
+        Assert.Equal("Témoin", synthese.RootElement.GetProperty("markdownSummary").GetString());
+        await serveur.DidNotReceive().GetFolderAsync("INBOX", Arg.Any<CancellationToken>());
+
+        await messages.Received().GetMailAsync("INBOX", 41, MailBuildType.WithContent);
+        await messages.DidNotReceive().GetMailAsync("INBOX", 42, MailBuildType.WithContent);
+        await connexion.DidNotReceive().ConnectInternalAsync(Arg.Any<CancellationToken>());
+
+        // Avec le seul en-tête, la lecture distante est nécessaire.
+        var cache = hote.Services.GetRequiredService<IResilientCacheService>();
+        var cle = RedisKeys.Mail.Summary(contexte.Email, "INBOX", "42");
+        var resumeEnCache = await cache.GetAsync<MailSummaryDto>(cle, ct);
+        Assert.Null(resumeEnCache);
+        Assert.Equal("INBOX", entete.FolderPath);
+        Assert.Equal(42u, entete.Uid);
+        Assert.Null(entete.Content);
+        SimulerDelaiDepasse(serveur, panne);
+        using var reponse = await client.GetAsync(route + "42", ct);
+        await messages.Received().GetMailAsync("INBOX", 42, MailBuildType.WithContent);
+        await serveur.Received().GetFolderAsync("INBOX", Arg.Any<CancellationToken>());
+        await connexion.Received().ConnectInternalAsync(Arg.Any<CancellationToken>());
+        await messages.DidNotReceive().UpdateEmailSummaryAsync("INBOX", 42, Arg.Any<string>(), Arg.Any<CancellationToken>());
+        await messages.DidNotReceive().DeleteMailAsync("INBOX", 42);
+        Assert.Null(entete.Content);
+        Assert.Equal("application/problem+json", reponse.Content.Headers.ContentType?.MediaType);
+        using var probleme = JsonDocument.Parse(await reponse.Content.ReadAsStringAsync(ct));
+        var corps = probleme.RootElement;
+        var statut = (int)reponse.StatusCode;
+        Assert.Equal(statut, corps.GetProperty("status").GetInt32());
+        Assert.False(string.IsNullOrWhiteSpace(corps.GetProperty("traceId").GetString()));
+        var code = corps.TryGetProperty("code", out var valeur) ? valeur.GetString() : null;
+        var detail = corps.GetProperty("detail").GetString();
+        Assert.False(corps.TryGetProperty("markdownSummary", out _));
+
+        // Après la panne, l’équipe fournit un résumé enregistré pour le même message.
+        var dossierRetabli = Substitute.For<IMailFolder>();
+        serveur.Configure().GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(dossierRetabli);
+        messages.GetMailAsync("INBOX", 42, MailBuildType.WithContent).Returns(new MailDto
+        {
+            FolderPath = "INBOX", Uid = 42,
+            Content = new MailContentDto { FolderPath = "INBOX", Uid = 42, Summary = "Reprise" }
+        });
+        using var reprise = await client.GetAsync(route + "42", ct);
+        Assert.Equal(HttpStatusCode.OK, reprise.StatusCode);
+        using var resultat = JsonDocument.Parse(await reprise.Content.ReadAsStringAsync(ct));
+        Assert.Equal("Reprise", resultat.RootElement.GetProperty("markdownSummary").GetString());
+
+        // Sans synthèse, la même demande doit être refusée avant la lecture du message.
+        options.IsEnabledAsync(FeatureFlags.AiPipeline, Arg.Any<CancellationToken>()).Returns(false);
+        messages.ClearReceivedCalls();
+        using var desactivee = await client.GetAsync(route + "42", ct);
+        Assert.Equal(HttpStatusCode.NotFound, desactivee.StatusCode);
+        await messages.DidNotReceive().GetMailAsync("INBOX", 42, MailBuildType.WithContent);
+
+        Assert.Equal((503, MailUnavailabilityCodes.MailServerUnavailable, MailServerOutage.UnreachableDetail), (statut, code, detail));
+    }
+
+    private static void SimulerDelaiDepasse(IImapClientWrapper serveur, TimeoutException panne)
+    {
+        serveur.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns<IMailFolder>(_ => throw panne);
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterSyntheseIndisponibiliteTests.SyntheseDistingueLaPanneDeMessagerie`

Avant correction, deux échecs attendus et observés sur 7047686868f29136097d94c79ce1f6eed249e89e. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (503, "MAIL_SERVER_UNAVAILABLE", "Le serveur de messagerie ne répond pas. Réessayez "···)
Actual:   Tuple (500, null, "An unexpected error occurred. Please try again lat"···) ».

## Analyse technique
E2E-MAILBOX-004 établit le rôle de délégataire après rattachement. E2E-ERROR-001 porte sur l’envoi et E2E-DETAIL-009 sur l’export. Les sources mobiles sont absentes. Le test utilise le routage MVC en mémoire, un dépôt et un client IMAP simulés. FolderPathGuard.cs:40-45 accepte INBOX sans consultation distante. MailController.cs:705-747 vérifie la fonctionnalité puis le cache, ici toujours vide. EmailSummaryService.cs:55-75 demande le contenu. ImapService.cs:4761-4767 permet une lecture locale si le contenu existe, même sans résumé. Avec le seul en-tête, la résolution de INBOX expire après connexion. ImapService.cs:4795-4812 et 1007-1017 classent la panne en Unavailable. EmailSummaryService.cs:72 renvoie Error avant toute génération. ResultModelExtensions.cs:76-97, 126-138 et 174-183 expliquent le 500 générique avec référence. Les deux sorties concernent le test initial. Le test renforcé conserve la réponse de panne pour la dernière assertion. Le résumé de reprise est fourni par le dépôt simulé. Cette étape vérifie la restitution d’un résumé enregistré. Le 404 attendu en cas de désactivation découle de MailController.cs:720-724 et GlobalExceptionHandler.cs:149-150. Les nouveaux contrôles restent à rejouer.

Contrat vérifié dans api-mail, src/Application/Session/MailServerOutage.cs:29-46, UnreachableDetail, Unreachable<T> et IsUnreachable. Le contrat HTTP figure dans src/Api/Helpers/ResultModelExtensions.cs:76-87 et 174-183, ToProblemResult et MapStatusCode, ainsi que dans src/Application/Errors/ErrorCatalog.cs:101-104. Invariant — Si la messagerie cesse de répondre pendant la lecture nécessaire à la synthèse, la réponse doit conserver le statut 503, le code MAIL_SERVER_UNAVAILABLE et le message fixe de lecture interrompue.

## Pistes de correction
Conserver la qualification de la lecture interrompue jusqu’à la réponse de synthèse et limiter le détail au libellé public prévu. Garder les autres échecs distincts.

## Recette après correction
1. Vérifier le 200 et le texte du témoin sans accès distant.
2. Vérifier sur la réponse conservée le format, les deux statuts 503, le code, le détail exact, la référence et l’absence de résumé. Vérifier que le contenu du 42 reste absent et que le dépôt ne reçoit aucune demande de mise à jour du résumé ni de suppression du message.
3. Après mise à disposition du résumé du 42, vérifier que la réponse 200 contient « Reprise » dans markdownSummary.
4. Synthèse désactivée, vérifier le 404 sans nouvelle lecture du message dans le dépôt.

## Traçabilité
Finding BH-d4da9a43430e6cf0, investigation 0a5b97a116a24aebac7f92e89c54d1c7, unité 0aa280305dfcb1b44a098beb234e327a9a66f714f4b83fe886a02f4fc9d95253, détection 2026-12-24.
Versions {"api-mail": "7047686868f29136097d94c79ce1f6eed249e89e", "client-angular": "170fa89ac6169db87b39152b59bf0032d2b48c39", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/0a5b97a116a24aebac7f92e89c54d1c7.json, state/proofs/521d0ff10402496592ea7fdda8dc51af.json, state/proofs/b6ef3443eee84771969dc88e2849b1d4.json.

## Objectif
Le serveur indique que la messagerie ne répond pas et invite à réessayer dans quelques instants. Le code MAIL_SERVER_UNAVAILABLE accompagne la référence de suivi.

## Definition of Done
- [x] Reprendre mss.mail.api.tests.BugHunterSyntheseIndisponibiliteTests.SyntheseDistingueLaPanneDeMessagerie, prouver le rouge initial et le vert après correction. — Remplacé par le test d'intégration ci-dessous, qui prouve le même comportement sur la vraie pile (la preuve de BugHunter simule le contrôleur et l'IMAP ; règle 1b).
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis. — Sans objet : aucun parcours modifié, aucun client modifié.
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests --no-restore && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterSyntheseIndisponibiliteTests.SyntheseDistingueLaPanneDeMessagerie

Sur un banc en mémoire, préparer une boîte fictive déjà rattachée en délégation, en ligne, avec la synthèse activée. Dans INBOX, enregistrer le contenu et le résumé « Témoin » du message 41. Pour le 42, conserver uniquement l’en-tête jusqu’à la demande, sans contenu local ni résumé en cache. Prévoir une connexion simulée réussie et pouvoir interrompre uniquement la lecture du dossier.

1. Demander la synthèse du message 41 sur la route /api/v1/mail/folders/INBOX/emails/summary/41. Relever le résumé et les appels distants.
2. Pour le message 42, vérifier à nouveau l’absence de contenu et de résumé en cache. Faire dépasser le délai de réponse à la résolution distante de INBOX lors de la demande sur /api/v1/mail/folders/INBOX/emails/summary/42.
3. Conserver la réponse de panne et relever les appels au dépôt et à la messagerie.
4. Lever la panne, fournir au dépôt le contenu du 42 avec le résumé « Reprise » puis redemander sa synthèse.
5. Désactiver la synthèse et répéter la demande pour le 42.

1. Vérifier le 200 et le texte du témoin sans accès distant.
2. Vérifier sur la réponse conservée le format, les deux statuts 503, le code, le détail exact, la référence et l’absence de résumé. Vérifier que le contenu du 42 reste absent et que le dépôt ne reçoit aucune demande de mise à jour du résumé ni de suppression du message.
3. Après mise à disposition du résumé du 42, vérifier que la réponse 200 contient « Reprise » dans markdownSummary.
4. Synthèse désactivée, vérifier le 404 sans nouvelle lecture du message dans le dépôt.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-605.md.

Empreinte BugHunter d4da9a43430e6cf005b23ff8bb03bf13cc4e03b5f9882b2ce98f6bbdd6343ee2

## Branches
> **Chemin léger** (décision humaine du 2026-12-24) : correctif fait sur le poste, hors chaîne autonome. Ni `/review --code`, ni `/sonar`, ni `/mutation`, ni `/e2e` (champs `**Sonar**` et `**E2E**` en bypass). La relecture est celle de l'humain au merge (HAG).

- `api-mail` (pushed) : fix/hpf-task-605-bug-synthese-ia-signale-une-erreur — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-605-bug-synthese-ia-signale-une-erreur
- `client-angular` (pushed, TFS) : fix/hpf-task-605-bug-synthese-ia-signale-une-erreur, tirée d'`origin/feature/nova-mss-weda-integration` @170fa89a

## Develop log

**Correctif** — `src/Application/Services/Implementation/EmailSummaryService.cs`, `ProcessEmailSummariesAsync` : la lecture du message qualifie déjà son échec (task-600) ; la synthèse le réécrivait toujours en `Error` (500). Elle le propage désormais par `PropagateFailure` (`Helpers/ConnectionResultPropagation.cs`, le point de conversion unique que prescrit `conventions/csharp.md`) : `Unavailable` → 503 `MAIL_SERVER_UNAVAILABLE` avec le détail fixe, `NotFound` → 404. Une erreur générique garde son message de contexte, comme avant. Rien d'autre ne change : le contrôleur rendait déjà le résultat par `ToActionResult`.

**Voisin de même cause** — un message absent du serveur (supprimé depuis un autre logiciel) donnait aussi un 500 ; il donne 404.

**Test d'intégration (règle 1b)** — `tests/mss.mail.integration.tests/UseCases/MailSummaryOutageEndToEndTests.cs` : vrais `MailController`, `EmailSummaryService`, `ImapService`, gestion RFC 7807, Dovecot et base de la boîte. Simulés : le serveur de messagerie défaillant (`ScriptedImapClientWrapperFactory.CutSession`) et le modèle d'IA (résumé fixe), fournisseurs externes.
- `Summarizing_WhenTheMailServerCutsTheSession_Returns503_ThenSummarizesOnceItIsBack` : 503, `application/problem+json`, `code` = `MAIL_SERVER_UNAVAILABLE`, `detail` fixe, pas de `markdownSummary` ; puis 200 avec le résumé une fois la session rétablie.
- `Summarizing_AMessageThatIsNotOnTheServer_Returns404_NotAnUnexpectedError`.
- **Vu rouge** sur le code d'avant (`origin/develop` @70476868) : « Attendu 503, reçu 500 » et « Attendu 404, reçu 500 », détail « An unexpected error occurred. » ; **vert** après correctif.

**Tests unitaires** — `EmailSummaryServiceCoverageTests` : `…_MailServerStoppedAnswering_ReturnsUnavailableWithTheFixedDetail` et `…_MessageNoLongerOnTheServer_ReturnsNotFound`, **vus rouges** sur l'ancien code (2 échecs), verts après. `…_UpstreamFailureWithoutDetail_ReportsAnEmptyCause` passe de `NotFound()` à `Error()` : il figeait l'aplatissement corrigé ici.

**Contrats** — `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular).

**Effet à l'écran** — client-mobile affiche le détail du ProblemDetails : « Le serveur de messagerie ne répond pas. Réessayez dans quelques instants. » au lieu du message générique ; un message absent tombe dans l'état neutre (404). client-angular : voir ci-dessous.

Serena : non utilisé (correctif localisé par lecture directe), repli git grep.
frontend-design : appliqué (mail-summary : encart d'erreur — constat, « Réessayer », référence d'erreur ; retouche, sans plan).

**client-angular (ajouté le 2026-12-24, décision humaine)** — constat de l'humain, vérifié : l'encart de la synthèse affichait `error.message` brut (« Http failure response for … ») dans tous les cas. Tant qu'api-mail rendait un 500, le toast de l'intercepteur de weda2 (« Erreur serveur ») s'y ajoutait ; avec le 503 `MAIL_SERVER_UNAVAILABLE`, code non technique pour lui, l'intercepteur se tait. Sans correctif de l'écran, la task aurait donc retiré le seul message lisible.
- `libs/mss/src/features/mail/components/mail-summary/` : `isMailServerUnavailable(error)` → « La messagerie ne répond pas : la synthèse n’a pas pu être produite. » ; autre échec → « La synthèse n’a pas pu être produite. ». Bouton « Réessayer » (`data-testid="mail-summary-retry"`), encart `role="alert"`, `mss-error-reference` pour la référence. Jetons `--ds-*` seulement.
- Spec : trois tests task-605 (503 : message, alerte, référence ; 500 : message générique sans « Http failure » ; « Réessayer » relance la synthèse et l'affiche). **Vus rouges** sur l'ancien composant (3 échecs, 6 verts), **verts** après (9/9).
- Suite `mss-lib` complète : 2 984 tests verts (233 fichiers). ESLint, stylelint et Prettier propres sur les fichiers touchés. Build `weda2` vert (avertissement de budget préexistant sur `mss-contacts.component.scss`). Commit 9281883c.

**Prévention (règle d'or)** — récidive de l'entrée « Panne de messagerie » de `conventions/csharp.md`, compteur porté à 3. Le premier jet du correctif réécrivait lui-même un `switch` sur le statut au lieu de `PropagateFailure` : la consigne n'avait pas été lue, parce que le chemin léger contourne `/develop`, qui l'impose (règle d'or 3). Corrigé avant le push. Leçon pour un futur mode « correctif léger » : il doit garder la lecture des conventions du langage. Le même motif reste dans `ImapService.FetchAndSaveHeaderBlockAsync` (lecture de la liste, BH-8930b566e6730f5b, mis au registre le 2026-12-24 : le correctif y dégraderait l'affichage).

## PRs

> À merger **ensemble** (règle 11) : la PR api-mail seule fait taire l'intercepteur de weda2 sans que l'encart dise rien de lisible.

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/442 (→ `develop`, label `awaiting-human-merge`, commit 8ef94051)
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12869 (→ `feature/nova-mss-weda-integration`, label `awaiting-human-merge`, commit 9281883c)

Suite api-mail complète verte sur 8ef94051 : domain 389, infrastructure 765, application 5 038, api 1 553, integration 1 734 (+17 ignorés), 0 échec. Vert marqué pour les deux dépôts (`Tools/green/green.py`).

## Timings

*(généré par `tools/timing/report.sh --task task-605 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | en cours | — | — | — | — | — |
| /develop | ok | 30 min 01 s | 5 (1 min 01 s) | 6 (13 min 52 s) | — | api-mail 4B/6T, client-angular 1B/0T |
| **Total cycle** | | **30 min 01 s** | **5 (1 min 01 s)** | **6 (13 min 52 s)** | **0 (0.0 s)** | |

## Merged

Mergée le 2026-12-24 10:48 (`/merge task-605 --i-tested`).

- `api-mail` : PR #442, squash 69147b084d44da124d60f7dc21314c0db7a668d1 sur `develop` ; CI verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51558001204
- `client-angular` : PR 12869, squash 41989aa5a372564efc898456c29032d65a318412 sur `feature/nova-mss-weda-integration`
- Nuit e2e du 2026-12-24 : verte. Branches de la task supprimées (distantes et locales).
