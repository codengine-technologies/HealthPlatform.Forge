# task-600 — [BUG] L’export EML signale une erreur inattendue quand la messagerie est injoignable

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-d27d0e5abf078099 (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-d27d0e5abf078099).

## Titre
[BUG] L’export EML signale une erreur inattendue quand la messagerie est injoignable

## Sévérité
MINOR — Le client de l’API perd l’indication précise d’une panne temporaire lors de l’export. L’écran pourrait présenter une erreur inattendue au médecin. Aucun écran ni serveur distant n’a été testé.

## Fonctionnalité concernée
Messages de la boîte de réception, export de l’original au format EML (api-mail)

## Description du problème
La boîte du titulaire est ouverte en ligne. L’en-tête est disponible, puis la connexion nécessaire pour récupérer l’original renvoie Unavailable.

L’API renvoie HTTP 500 et UNEXPECTED_ERROR pour cette panne temporaire.

## Impact utilisateur et métier
Le client de l’API perd l’indication précise d’une panne temporaire lors de l’export. L’écran pourrait présenter une erreur inattendue au médecin. Aucun écran ni serveur distant n’a été testé.

## Prérequis de reproduction
En recette, prévoir un titulaire en ligne autorisé, un message synthétique 42 dans INBOX avec son en-tête déjà disponible et un simulateur IMAP capable de distinguer message absent et connexion indisponible.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Depuis l’écran Boîte de réception, sélectionner le message 42 et observer les réponses HTTP.
2. Simuler un serveur joignable qui signale le message absent, puis demander l’export EML et relever le 404 témoin.
3. Conserver l’en-tête, simuler un délai de connexion dépassé et relancer l’export depuis la même sélection.
4. Relever le statut et le champ code, puis rétablir le simulateur avec le message présent et répéter l’export.

## Résultat observé
L’API renvoie HTTP 500 et UNEXPECTED_ERROR pour cette panne temporaire.

## Résultat attendu
Lors de la panne, l’API renvoie un problème HTTP 503 portant MAIL_SERVER_UNAVAILABLE. Le client peut ainsi indiquer au médecin que la messagerie est momentanément injoignable.

## Critères d'acceptation
La panne donne HTTP 503, un corps application/problem+json, status égal à 503 et code égal à MAIL_SERVER_UNAVAILABLE. Un message absent donne HTTP 404 sans ce code.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterPanneExportEmlTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent dans tests/mss.mail.api.tests/BugHunterPanneExportEmlTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterPanneExportEmlTests.cs b/tests/mss.mail.api.tests/BugHunterPanneExportEmlTests.cs
new file mode 100644
index 00000000..01dfa0e8
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterPanneExportEmlTests.cs
@@ -0,0 +1,99 @@
+using System.Net;
+using System.Text.Json;
+using Ardalis.Result;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using MailKit;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Hosting;
+using MimeKit;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterPanneExportEmlTests
+{
+    [Fact]
+    public async Task ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent()
+    {
+        const string route = "/api/v1/mail-export/folders/INBOX/emails/42/export/eml";
+        var ct = TestContext.Current.CancellationToken;
+        var contexte = new UserContextInfo { IsOnlineMode = true, MailboxRole = MailboxRole.Holder };
+        var entete = new MailDto { FolderPath = "INBOX", Uid = 42 };
+        var lecture = Substitute.For<IImapService>();
+        lecture.GetEmailAsync("INBOX", 42, MailBuildType.Header, Arg.Any<CancellationToken>())
+            .Returns(Result<MailDto>.Success(entete));
+
+        var connexion = Substitute.For<IImapConnectionService>();
+        using var serveur = Substitute.For<IImapClientWrapper>();
+        var dossier = Substitute.For<IMailFolder>();
+        serveur.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(dossier);
+        dossier.GetMessageAsync(new UniqueId(42), Arg.Any<CancellationToken>())
+            .Returns(Task.FromException<MimeMessage>(new MessageNotFoundException("Absent")));
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>())
+            .Returns(Result<IImapClientWrapper>.Success(serveur));
+
+        using var hote = new HostBuilder().ConfigureWebHost(web => web
+            .UseTestServer()
+            .ConfigureServices(services =>
+            {
+                services.AddLogging();
+                services.AddRouting();
+                services.AddMssProblemDetails();
+                services.AddExceptionHandler<GlobalExceptionHandler>();
+                services.AddControllers().AddApplicationPart(typeof(MailExportController).Assembly);
+                services.AddApiVersioning(o => o.ApiVersionReader = new UrlSegmentApiVersionReader()).AddMvc();
+                services.AddSingleton(contexte);
+                services.AddSingleton(lecture);
+                services.AddSingleton(connexion);
+                services.AddSingleton(Substitute.For<IMailClientSessionManager>());
+                services.AddSingleton(Substitute.For<IFolderPathGuard>());
+                services.AddSingleton(Substitute.For<IAuditService>());
+                services.AddSingleton<IMailExportService, MailExportService>();
+            })
+            .Configure(app =>
+            {
+                app.UseRouting();
+                app.UseExceptionHandler();
+                app.UseEndpoints(routes => routes.MapControllers());
+            })).Build();
+        await hote.StartAsync(ct);
+        using var client = hote.GetTestClient();
+
+        // Témoin : le serveur répond, mais le message a disparu depuis la lecture de l’en-tête.
+        using var absent = await client.GetAsync(route, ct);
+        Assert.Equal(HttpStatusCode.NotFound, absent.StatusCode);
+        Assert.Equal("application/problem+json", absent.Content.Headers.ContentType?.MediaType);
+        using var erreur = JsonDocument.Parse(await absent.Content.ReadAsStringAsync(ct));
+        Assert.NotEqual(MailUnavailabilityCodes.MailServerUnavailable, erreur.RootElement.GetProperty("code").GetString());
+
+        // Même en-tête disponible, cette fois le serveur ne répond plus.
+        var panne = Result<IImapClientWrapper>.Unavailable("Délai dépassé");
+        Assert.Equal(ResultStatus.Unavailable, panne.Status);
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(panne);
+        connexion.ClearReceivedCalls();
+        lecture.ClearReceivedCalls();
+        using var reponse = await client.GetAsync(route, ct);
+        await lecture.Received().GetEmailAsync("INBOX", 42, MailBuildType.Header, Arg.Any<CancellationToken>());
+        await connexion.Received().ConnectInternalAsync(Arg.Any<CancellationToken>());
+        Assert.Equal("application/problem+json", reponse.Content.Headers.ContentType?.MediaType);
+        using var probleme = JsonDocument.Parse(await reponse.Content.ReadAsStringAsync(ct));
+        var statut = (int)reponse.StatusCode;
+        Assert.Equal(statut, probleme.RootElement.GetProperty("status").GetInt32());
+        var code = probleme.RootElement.GetProperty("code").GetString();
+        Assert.Equal((503, MailUnavailabilityCodes.MailServerUnavailable), (statut, code));
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterPanneExportEmlTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent`

Avant correction, deux échecs attendus et observés sur ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (503, "MAIL_SERVER_UNAVAILABLE")
Actual:   Tuple (500, "UNEXPECTED_ERROR") ».

## Analyse technique
Le Fact traverse TestServer, le routage MVC, MailExportController.ExportEmlAsync, MailExportService.BuildEmlAsync et GlobalExceptionHandler. La lecture de l’en-tête, la connexion IMAP, le verrou, la vérification du dossier et l’audit sont simulés. L’en-tête peut provenir de la base selon src/Application/Services/Implementation/ImapService.cs:4730-4736. Le service d’export propage le statut à la ligne 341 de MailExportService.cs via ConnectionResultPropagation.cs:63. MailExportController.cs:90-94 le remplace par une exception générique, traitée par GlobalExceptionHandler.cs:205-206,222-225. Le test suppose la boîte déjà sélectionnée. Il ne reproduit ni un refus de délégation ni un parcours client.

Contrat vérifié dans api-mail/src/Application/Services/Implementation/ImapConnectionService.cs:214-220 (délai dépassé), src/Api/Helpers/ResultModelExtensions.cs:76-86,174-182 (statut et code), tests/mss.mail.api.tests/Helpers/ResultExtensionsTests.cs:41-50, ToActionResult_Unavailable_CarriesTheMailServerUnavailableCode. Invariant — Si le service d’export signale que le serveur de messagerie est injoignable, la réponse doit permettre au client de reconnaître cette panne par HTTP 503 et le code MAIL_SERVER_UNAVAILABLE.

## Pistes de correction
Vérifier la traduction de ResultStatus.Unavailable avant le traitement générique des erreurs d’export, en conservant un détail public fixe et le code commun de panne.

## Recette après correction
Le Fact fourni passe sans modification. En recette, vérifier aussi qu’un export après rétablissement renvoie HTTP 200 et le message synthétique en message/rfc822, et qu’un message toujours absent reste en 404.

## Traçabilité
Finding BH-d27d0e5abf078099, investigation d8f719c5b09c46489455cfba6f9f9327, unité 0c8b9c286f8a901da0bda000d9cc84269996301aa1658ec1de4cf15142f9b8d7, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/d8f719c5b09c46489455cfba6f9f9327.json.

## Objectif
Lors de la panne, l’API renvoie un problème HTTP 503 portant MAIL_SERVER_UNAVAILABLE. Le client peut ainsi indiquer au médecin que la messagerie est momentanément injoignable.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterPanneExportEmlTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterPanneExportEmlTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent

En recette, prévoir un titulaire en ligne autorisé, un message synthétique 42 dans INBOX avec son en-tête déjà disponible et un simulateur IMAP capable de distinguer message absent et connexion indisponible.

1. Depuis l’écran Boîte de réception, sélectionner le message 42 et observer les réponses HTTP.
2. Simuler un serveur joignable qui signale le message absent, puis demander l’export EML et relever le 404 témoin.
3. Conserver l’en-tête, simuler un délai de connexion dépassé et relancer l’export depuis la même sélection.
4. Relever le statut et le champ code, puis rétablir le simulateur avec le message présent et répéter l’export.

Le Fact fourni passe sans modification. En recette, vérifier aussi qu’un export après rétablissement renvoie HTTP 200 et le message synthétique en message/rfc822, et qu’un message toujours absent reste en 404.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-600.md.

Empreinte BugHunter d27d0e5abf07809947213257a22dfd1a4ca63b67151bd1f53e8663aba33beee9
