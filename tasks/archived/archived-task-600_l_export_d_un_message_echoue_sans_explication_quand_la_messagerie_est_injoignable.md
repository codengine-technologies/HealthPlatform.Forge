# task-600 — [BUG] L’export d’un message échoue sans explication quand la messagerie est injoignable

**Repos**: api-mail, client-angular
**Couloir**: forge-5
**Reprises**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-d27d0e5abf078099 (P2)
**Contre-analyse**: élargie — 2026-12-23 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous retrouvez un courrier dans votre boîte de réception. Vous voulez en conserver une copie, au format EML ou PDF, ou l’imprimer. La messagerie devient momentanément inaccessible.

### Le problème

L’export échoue sans aucun message : le bouton cesse de tourner et rien ne se télécharge. Vous ne savez ni pourquoi, ni s’il faut réessayer.

### Le risque pour vous

Vous pourriez croire la copie faite, ou vérifier inutilement le courrier au lieu de réessayer plus tard.

### Le comportement attendu

Un message vous dit pourquoi l’export a échoué. Il distingue une panne passagère (« réessayez dans un instant ») d’un courrier introuvable ou d’un autre échec.

### Comment vérifier la correction

1. Sélectionnez un courrier fictif dans « Boîte de réception ».
2. Demandez à l’équipe de test de simuler une coupure au moment de l’export EML.
3. Vérifiez qu’un message s’affiche et indique une indisponibilité temporaire. Faites de même avec l’export PDF.
4. Après rétablissement, relancez l’export du même courrier et vérifiez que vous obtenez la copie.

### Niveau de preuve

En cas de panne simulée, le test a reçu une erreur générale. Aucune panne réelle n’a été provoquée. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Un seul défaut (BugHunter BH-d27d0e5abf078099), élargi par décision humaine du 2026-12-23 après contre-analyse : les trois exports d’api-mail (EML, PDF, impression) et le retour visible de l’export dans client-angular.

## Contre-analyse (2026-12-23)

Relecture par Claude de la fiche BugHunter (`agents/contre-analyse.md`). Détail dans « Contre-analyse du 2026-12-23 » plus bas.

1. **Déclencheur** : messagerie injoignable (erreur réseau, délai, IO : `ImapConnectionService` rend `Unavailable`), session MSSanté expirée ou refusée (401, 403) au moment d'un export. Conditions réelles d'exploitation, sans donnée fabriquée. **Fréquence : occasionnel.**
2. **Écran** : `mail-detail.component.ts`, `exportAsEml` et `exportAsPdf`, `error: () => isExporting.set(false)` : aucun message. Le médecin clique, rien ne se passe. C'est un défaut qu'il remonte au support.
3. **Voisins** : même conversion en `InvalidOperationException` dans `BuildPdfResponseAsync` (export PDF et impression) ; même perte pour 401 et 403. Intégrés au périmètre.
4. **Chemin sensible** : contrat d'erreur. Passer de 500 à 401 peut déclencher un rafraîchissement de session ou une déconnexion côté client : à vérifier avant de changer le code renvoyé.
5. **Test** : traverse la pile HTTP, seuls IMAP et les services externes sont simulés. Pas de réflexion. Il reste une preuve : `/develop` écrit les tests d'intégration des trois routes (règle 1b).

Gravité **mineur**, fréquence **occasionnel** → matrice : **task**. Verdict : **élargie** (fiche étendue à l'export PDF, à l'impression, aux 401 et 403 et au message côté Angular).

## Titre
[BUG] L’export d’un message échoue sans explication quand la messagerie est injoignable

## Sévérité
MINOR — Le client de l’API perd l’indication précise d’une panne temporaire lors de l’export. Dans client-angular, l’export échoue sans aucun message (contre-analyse du 2026-12-23). Aucun écran ni serveur distant n’a été testé.

## Fonctionnalité concernée
Export d’un message : original EML, PDF, impression (api-mail) ; boutons d’export de la vue détail (client-angular)

## Description du problème
La boîte du titulaire est ouverte en ligne. L’en-tête est disponible, puis la connexion nécessaire pour récupérer l’original renvoie Unavailable.

L’API renvoie HTTP 500 et UNEXPECTED_ERROR pour cette panne temporaire.

### Contre-analyse du 2026-12-23 (élargissement décidé par l’humain)

- **Serveur, les trois exports** : `MailExportController.ExportEmlAsync` (lignes 90-94) et `BuildPdfResponseAsync` (lignes 124-128, partagé par `export/pdf` et `print`) remplacent tout échec autre que « introuvable » par `InvalidOperationException`, traduite en 500 `UNEXPECTED_ERROR`. Sont touchés `Unavailable` (messagerie injoignable, attendu 503 `MAIL_SERVER_UNAVAILABLE`), mais aussi `Unauthorized` (jeton expiré, attendu 401) et `Forbidden` (attendu 403). `ConnectionResultPropagation.PropagateFailure` garde pourtant le message de `Unauthorized` tel quel, parce que les clients le lisent pour rafraîchir la session.
- **Écran Angular** : `mail-detail.component.ts`, `exportAsEml` et `exportAsPdf`, se contentent de `error: () => this.isExporting…set(false)`. Le bouton cesse de tourner sans aucun message, que la réponse soit 500 ou 503. Corriger seulement le serveur ne changerait donc rien pour le médecin.
- **Hors périmètre** : `weda-import.component.ts` lit aussi l’export PDF, avec sa propre gestion d’erreur. client-mobile n’a pas d’export EML.

## Impact utilisateur et métier
Le client de l’API perd l’indication précise d’une panne temporaire lors de l’export. Dans client-angular, l’export échoue sans aucun message (contre-analyse du 2026-12-23). Aucun écran ni serveur distant n’a été testé.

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
Lors de la panne, l’API renvoie un problème HTTP 503 portant MAIL_SERVER_UNAVAILABLE, pour l’export EML comme pour l’export PDF et l’impression. Un jeton refusé donne 401 et un accès refusé 403, jamais 500. La vue détail d’Angular affiche un message lisible à chaque échec d’export : « messagerie momentanément injoignable, réessayez » pour un 503, un message générique sinon.

## Critères d'acceptation
La panne donne HTTP 503, un corps application/problem+json, status égal à 503 et code égal à MAIL_SERVER_UNAVAILABLE. Un message absent donne HTTP 404 sans ce code. Même contrat sur `export/pdf` et `print`. `Unauthorized` donne 401 et `Forbidden` 403 sur les trois routes. Le détail public reste fixe, sans donnée de santé (règle 12). Dans Angular, un échec d’export EML ou PDF affiche un message ; le libellé « injoignable » apparaît seulement pour un 503.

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
**api-mail** : traduire le statut du `Result` de façon typée dans les trois exports, avec le mécanisme déjà en place (`ResultModelExtensions`, ou une exception métier typée comme `UnavailableException`). Supprimer l’`InvalidOperationException` générique. Garder un détail public fixe et le code commun de panne. L’audit `MailExportEml` / `MailExportPdf` / `MailPrint` ne trace toujours que les exports réussis.

**client-angular** : dans `mail-detail.component.ts`, le gestionnaire d’erreur de `exportAsEml` et `exportAsPdf` lit le `ProblemDetails` (le corps est un Blob : le décoder) et affiche un message lisible avec la charte existante. Une action garde son nom, et l’erreur dit quoi faire (skill frontend-design). L’impression suit le même chemin si l’écran l’appelle. Écrire les specs avant (rouge), avec `data-testid` sur le message.

## Recette après correction
Le Fact fourni passe sans modification. En recette, vérifier aussi qu’un export après rétablissement renvoie HTTP 200 et le message synthétique en message/rfc822, et qu’un message toujours absent reste en 404. Rejouer la panne sur l’export PDF et l’impression (503). Dans la vue détail, vérifier qu’un message s’affiche à l’échec, puis qu’un nouvel essai réussit après rétablissement.

## Traçabilité
Finding BH-d27d0e5abf078099, investigation d8f719c5b09c46489455cfba6f9f9327, unité 0c8b9c286f8a901da0bda000d9cc84269996301aa1658ec1de4cf15142f9b8d7, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/d8f719c5b09c46489455cfba6f9f9327.json.

## Objectif
Lors de la panne, l’API renvoie un problème HTTP 503 portant MAIL_SERVER_UNAVAILABLE, pour l’export EML comme pour l’export PDF et l’impression. Un jeton refusé donne 401 et un accès refusé 403, jamais 500. La vue détail d’Angular affiche un message lisible à chaque échec d’export : « messagerie momentanément injoignable, réessayez » pour un 503, un message générique sinon.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterPanneExportEmlTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Tests d’intégration de bout en bout (règle 1b) pour `export/eml`, `export/pdf` et `print` : panne IMAP → 503 `MAIL_SERVER_UNAVAILABLE` lu dans la vraie réponse, jeton refusé → 401, message absent → 404, chacun vu rouge.
- [ ] client-angular : specs de `mail-detail.component` pour l’échec de l’export EML et de l’export PDF (503 → message « injoignable », autre erreur → message générique), vues rouges avant le correctif ; `data-testid` sur le message.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.Controllers.MailExportServerOutageTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent

En recette, prévoir un titulaire en ligne autorisé, un message synthétique 42 dans INBOX avec son en-tête déjà disponible et un simulateur IMAP capable de distinguer message absent et connexion indisponible.

1. Depuis l’écran Boîte de réception, sélectionner le message 42 et observer les réponses HTTP.
2. Simuler un serveur joignable qui signale le message absent, puis demander l’export EML et relever le 404 témoin.
3. Conserver l’en-tête, simuler un délai de connexion dépassé et relancer l’export depuis la même sélection.
4. Relever le statut et le champ code, puis rétablir le simulateur avec le message présent et répéter l’export.

Le Fact fourni passe sans modification. En recette, vérifier aussi qu’un export après rétablissement renvoie HTTP 200 et le message synthétique en message/rfc822, et qu’un message toujours absent reste en 404. Rejouer la panne sur l’export PDF et l’impression (503). Dans la vue détail, vérifier qu’un message s’affiche à l’échec, puis qu’un nouvel essai réussit après rétablissement.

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

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-591-assistant-ia-depuis-une-selection (task-591 en archived-) → develop @a0d42a62 ;
> `client-angular` fix/hpf-task-591-assistant-ia-depuis-une-selection (task-591 en archived-) → feature/nova-mss-weda-integration @9c4a59cf.

- `api-mail` (pushed) : fix/hpf-task-600-l-export-d-un-message-echoue-sans — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-600-l-export-d-un-message-echoue-sans
- `client-angular` (pushed, TFS) : fix/hpf-task-600-l-export-d-un-message-echoue-sans — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touched : api-mail, client-angular
- DTOs published : no DTO change ; Interop published : no interop change
- Commits :
  - api-mail : 24ea5237 fix(export): une panne de messagerie rend 503 à l'export et à l'impression ; 63e7f814 test(e2e): E2E-DETAIL-009 au catalogue
  - client-angular : 0b95b3ba fix(mss): dire au médecin qu'un export ou une impression a échoué ; dbae0383 test(e2e): E2E-DETAIL-009 (weda2)
- Preuve déplacée : tests/mss.mail.api.tests/BugHunterPanneExportEmlTests.cs → tests/mss.mail.api.tests/Controllers/MailExportServerOutageTests.cs (mss.mail.api.tests.Controllers.MailExportServerOutageTests.ExportEmlDistingueLaPanneDeMessagerieDuMessageAbsent). Le Manual Test Plan cite le nouveau nom.
- Endpoints dont le comportement change :
  - `GET api/v1/mail-export/folders/{f}/emails/{uid}/export/eml`, `…/export/pdf`, `…/print` : panne IMAP → 503 `MAIL_SERVER_UNAVAILABLE` (détail fixe), jeton refusé → 401, accès refusé → 403, message absent → 404 ; seule une erreur inattendue reste un 500 générique.
  - `GET api/v1/mail/folders/{f}/emails/{uid}/attachments/download/zip` (effet de `ImapService.FetchSingleEmailAsync`) : 404 « Folder not found. » → 503 pendant une panne. Toute autre lecture qui passe par `FetchSingleEmailAsync` suit la même règle : une panne n'est plus jamais « introuvable ».
- Cause : le contrôleur d'export levait `InvalidOperationException` sur tout échec ; `FetchSingleEmailAsync` passait par `TryResolveFolderAsync`/`TryOpenFolderAsync`/`TryFetchEmailSummariesAsync`, qui avalent la panne en `null` (404) ; `MailExportService.BuildEmlAsync` rendait `Error(ex.Message)`. Correctif : `ExportFailure` (contrôleur), `propagateOutage: true` et classement `MailServerOutage.IsUnreachable` (lecture d'un message), `EmlReadFailure` et fermeture tolérante d'une session morte (export EML), fabrique unique `MailServerOutage.Unreachable<T>()` (ajoutée à la garde `ResultUnavailableIsAMailServerOutageScanTests`).
- Tests vus rouges avant le correctif : api.tests 10 (dont la preuve BugHunter : attendu (503, MAIL_SERVER_UNAVAILABLE), obtenu (500, UNEXPECTED_ERROR)) ; application.tests 6 ; intégration 10 (refus 401/403 rendus 500, panne rendue 404 ou 500). Test modifié volontairement : `ImapServiceCoverageTests.GetEmailAsync_WhenTheSessionDesyncsOnOpen_ReturnsTheOutageAsync` (une désynchronisation est une session morte selon `DeadSessionPolicy` : 503, et non plus « Failed to open folder »).
- Règle 1b, tests d'intégration (vraie pile HTTP, vrais contrôleurs et services, Dovecot et Postgres du fixture) :
  - `MailExportOutageEndToEndTests` : session coupée → 503 `MAIL_SERVER_UNAVAILABLE` lu dans la réponse, puis 200 une fois la session rendue, sur EML, PDF, impression et archive zip ; poignée de main TLS interrompue → 503 ; message absent → 404 témoin.
  - `MailExportRefusalIntegrationTests` : 401 et 403 conservés (statut et détail) sur les trois routes, 200 en succès. Connexion IMAP simulée (fournisseur externe : proxy PSC et opérateur) ; contrôleur, service d'export et gestionnaire global réels.
  - Preuves par mutation (restaurées depuis une copie) : M1 `ImapService` d'avant → 4 unitaires et 4 intégration rouges (zip « Folder not found. » 404, eml/pdf/print 404) ; M2 `MailExportService` d'avant → 6 unitaires et EML session coupée rouges (500) ; M3 contrôleur d'avant → api.tests 10 rouges, intégration 10 rouges (503 attendu, 500 obtenu ; 401/403 rendus 500).
- client-angular : `withReadableProblem` décode le ProblemDetails d'une requête en `blob`, `isMailServerUnavailable` le reconnaît ; `mail-detail` pose une alerte `role="alert"` `data-testid="mail-export-error"` avec `mss-error-reference`, pour le seul mail visé, effacée à chaque nouvelle tentative. Specs rouges avant le code (fonctions et signal absents), puis mutation « décodage retiré » → 4 specs rouges (3 × 503 du composant, rendu de l'alerte).
- E2E : **E2E-DETAIL-009 v1** créé (angular requis ; mobile non-applicable : ni export ni impression). Banc `--serve-only` : vert de bout en bout (15 s), rouge sur l'assertion « le praticien lit que la messagerie est injoignable » avec le silence d'origine réinjecté dans `exportAsEml`, vert après restauration (9 s). Le journal du serveur de dev est vide sur ce poste : la recompilation est prouvée par le rouge lui-même (l'ancien code affiche l'alerte). `tsc -p e2e/mss-e2e/tsconfig.json` vert, catalogue relu (`yaml.safe_load`, `ScenarioCatalogTests` 20/20). Scénario en lecture seule sur `mail-lu` : rien à nettoyer.
- contract_impact.py check : rc 0 — api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante préexistants).
- Serena : non utilisé, repli git grep.
- Local build / test : api-mail build vert, suite complète verte (domain 389, infrastructure 765, api 1550, intégration 1723 ; application 5018/5019 rejouée seule, voir ci-dessous) ; client-angular `npm run build` et `npm test` verts (13 tâches nx), eslint sans erreur (avertissements préexistants), stylelint sans erreur.
- Flaky hors périmètre : `HtmlBodySanitizerAllowlistTests.Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime` rouge une fois pendant que la suite Angular chargeait le CPU (test de durée), vert au rejeu seul du projet (5018 passés). Code non touché par la task.
- Passe qualité (/simplify) :
  - Appliquée avant le commit, sans commit séparé : api-mail — fabrique unique `MailServerOutage.Unreachable<T>()` au lieu de trois `Result.Unavailable(UnreachableDetail)` ; ouverture directe du dossier dans `FetchSingleEmailAsync`, qui retire une branche « Failed to open folder » devenue morte et le paramètre ajouté à `TryOpenFolderAsync` ; jeton du contexte de test dans les nouveaux tests (xUnit1051).
  - No change : client-angular.
  - Skipped (contract/excluded) : dtos-mss, interop-cda, sdk (non touchés).
- frontend-design : appliqué (mail-detail : alerte d'échec d'export et d'impression, mêmes jetons que l'alerte « original illisible », libellés « exporté » / « imprimé » repris de l'action)
- Prévention (règle d'or 1) : `conventions/csharp.md` « Panne de messagerie » (occurrence 2, deux consignes) ; `conventions/angular.md` nouvelle entrée `problemdetails-d-une-requete-blob`, et occurrence 3 de `panne-jamais-rendue-comme-vide` ; `conventions/e2e.md` ligne « Trous du filet » (E2E-DETAIL-009).
- DOD self-check : 7/7 vérifiés (preuve BugHunter rouge puis verte ; unitaires et suites complètes ; intégration des 4 endpoints touchés, succès et échec, vue rouge ; scénario E2E-DETAIL-009 vu vert et rouge ; 503/401/404 en intégration ; specs Angular rouges puis vertes avec `data-testid` ; prévention consignée).
- Vert marqué : api-mail 63e7f814, client-angular dbae0383 (`green.py mark --by develop`).

### Reprise 1 après /review

- **B1** — `ImapService.ReadEmailWithoutPersistingAsync` changeait en `null` une coupure de session pendant la lecture du corps (500 sur `export/pdf` et `print`), et une annulation de la requête aussi (500 au lieu de 499). Correctif : ses `catch` laissent passer `MailServerOutage.IsUnreachable` et `IsRequestCancellation` ; `FetchSingleEmailAsync` classe la panne de cette étape par `ReadFailure` (503 au détail fixe). Harnais : `ScriptedImapClientWrapperFactory.CutBodyReads` coupe la session à `GetBodyPartAsync`, après l'en-tête servi par le vrai Dovecot. Tests :
  - unitaires : cas `body` ajouté à `GetEmailAsync_WhenTheMailServerStopsAnswering_ReturnsUnavailableWithTheFixedDetailAsync`, et `GetEmailAsync_WhenTheRequestIsCancelledWhileTheBodyIsRead_LetsTheCancellationThroughAsync` ; rouges avant le correctif (`Error` au lieu de `Unavailable` ; aucune exception levée) ;
  - intégration (règle 1b) : `MailExportOutageEndToEndTests.ExportingThePdf_WhenTheSessionIsCutWhileTheBodyIsRead_Returns503_ThenServesItOnceItIsBack` (`export/pdf`, `print`) ; rouges avant le correctif sur l'assertion du statut (« Attendu 503, reçu 500 », `UNEXPECTED_ERROR`, « Failed to process email »), verts après, puis 200 une fois la session rendue.
  - Autres appelants (relu) : `ReadEmailWithoutPersistingAsync` n'a qu'un appelant, `FetchSingleEmailAsync`, lui-même lu par l'export, l'archive des pièces jointes (déjà 503) et le résumé IA (500 avant comme après pour le client). Limite connue : la classification reste celle de `DeadSessionPolicy` (toute `IOException`), partagée par toutes les lectures depuis task-425.
- **S1** — `mail-detail` : l'échec d'une tentative dépassée posait son alerte après la nouvelle tentative (décodage asynchrone du Blob). Correctif : `startExportAttempt()` numérote chaque tentative, et `applyExportFailure` ne pose l'alerte que pour la dernière. Spec « un échec décodé après une nouvelle tentative ne pose pas son alerte (revue S1) », rouge avant (alerte posée), verte après.
- Commits : api-mail 87b4302e ; client-angular 42898899.
- Suites : client-angular `npm run build` et `npm test` verts ; api-mail build vert, suite complète verte (domain 389, infrastructure 765, api 1550, application 5020, intégration 1725).
- Passe qualité : aucun nettoyage de plus (diff de reprise court).
- Prévention : `conventions/csharp.md`, « Panne de messagerie » : chaque étape de la lecture, corps compris, et la coupure prouvée à la dernière étape (`CutBodyReads`).
- Vert marqué : api-mail 87b4302e, client-angular 42898899.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relu : api-mail `origin/develop...63e7f814`, client-angular `origin/feature/nova-mss-weda-integration...dbae0383`. Relecteur : agent `reviewer` (indépendant).

- 4a bis : aucun fichier ni classe de test au nom générique (`MailExportServerOutageTests`, `MailExportOutageEndToEndTests`, `MailExportRefusalIntegrationTests`).
- 4b (clause DOD) : E2E-DETAIL-009 v1 au diff du catalogue, déclaré v1 par le test weda2 ; mobile non-applicable, raison écrite.
- 4c, contract_impact.py check (rc 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissements de lecture tolérante préexistants)
  - client-angular : aucun impact (avertissements de lecture tolérante préexistants)

Règle 1b — comportement → test → preuve rouge :

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| EML, session coupée → 503 `MAIL_SERVER_UNAVAILABLE`, puis 200 | `MailExportOutageEndToEndTests` (EML) | M2, M3 ✅ |
| EML, poignée TLS interrompue → 503 | `MailExportOutageEndToEndTests` (TLS) | M3 ✅ |
| PDF / impression, coupure à la résolution du dossier → 503, puis 200 | `MailExportOutageEndToEndTests` (PDF, print) | M1, M3 ✅ |
| **PDF / impression, coupure pendant la lecture du corps → 503** | **aucun** | **❌ comportement faux (500)** |
| Archive zip, panne → 503 | `MailExportOutageEndToEndTests` (zip) | M1 ✅ |
| Message absent → 404 sans code de panne | témoins | inchangé ✅ |
| 401 / 403 sur les trois routes | `MailExportRefusalIntegrationTests` | M3 ✅ (⚠️ `IImapService` simulé pour PDF et impression ; 403 sans producteur en production) |
| Alerte Angular d'échec | E2E-DETAIL-009 | silence réinjecté ✅ |

Constats :
- ✅ `MailExportController.ExportFailure`, `MailExportService` (ouverture dans le `try`, fermeture tolérante, `EmlReadFailed`), `MailServerOutage.Unreachable<T>()`, `TryFetchEmailSummariesAsync(propagateOutage)` : autres appelants inchangés (`propagateOutage` à `false`). Règle 12 et zéro fuite respectées. Règle 14 sans objet.
- ✅ client-angular : `withReadableProblem`, `isMailServerUnavailable`, alerte rattachée au mail visé, specs et E2E-DETAIL-009 sans « vert qui ment ».
- Endpoints hors diff (Serena, appelants de `GetEmailAsync`) : archive zip (déclarée, prouvée) ; résumé IA inchangé pour le client (500 avant comme après).

#### À corriger par la reprise
- **B1** — `ImapService.ReadEmailWithoutPersistingAsync` (`ImapService.cs:3325-3364`, seul appelant `FetchSingleEmailAsync:4824`) avale une coupure de session pendant la lecture du corps et des pièces jointes (`catch (Exception ex) when (ex is not UnavailableException)` → `null`), puis `FetchSingleEmailAsync` rend `Error`, et `ExportFailure` lève : **500** sur `export/pdf` et `print` (et sur toute lecture `WithContent` par ce chemin) au lieu du 503 exigé. Même chemin : une annulation par le client à cette étape devient `null` (500 au lieu de 499, règle 12). Correctif : laisser passer `MailServerOutage.IsUnreachable` et l'annulation de la requête (`IsRequestCancellation`), et faire couvrir cette étape par le classement `ReadFailure` de `FetchSingleEmailAsync`. Preuves : cas « corps » dans la théorie unitaire, et test d'intégration d'une coupure **après** la récupération de l'en-tête sur `export/pdf` et `print`, 503 lu dans la réponse, vu rouge sur le code actuel.
- **S1** (défaut réel, mineur) — `mail-detail.component.ts` `applyExportFailure` est asynchrone : relancé pendant le décodage du Blob, l'ancien échec peut poser son alerte après le `set(null)` de la nouvelle tentative. Ne poser l'alerte que si aucune tentative n'est en cours (ou si elle est la dernière), spec vue rouge.

#### Arbitrage humain
- Aucun.

Suggestions (non bloquantes, à dire dans la PR) : `Forbidden` dans `ExportFailure` est défensif (aucun producteur en production) ; le 401 de PDF et impression n'est prouvé qu'avec `IImapService` simulé (le code changé pour ce statut est le contrôleur, réel).

Serena : utilisé par le relecteur (3 recherches, dont 2 abouties ; repli git grep pour les producteurs de `Forbidden`, `DeadSessionPolicy` et client-angular, `serena-angular` non démarré).

### Passage 2 (revue anticipée) — APPROVED

- approved at : api-mail `87b4302e`, client-angular `42898899`.
- Diff de la reprise relu d'abord (api-mail `63e7f814..87b4302e`, client-angular `dbae0383..42898899`) : rien de cassé. `ReadEmailWithoutPersistingAsync` n'a qu'un appelant (`FetchSingleEmailAsync`) ; autres appelants de `GetEmailAsync` inchangés pour le client ; extraction IHE_XDM classée à part (`DocumentProcessingUnavailable`) ; le harnais `CutBodyReads` ne coupe que la boîte inscrite, les autres suites ne changent pas.
- B1 corrigé (intégration `ExportingThePdf_WhenTheSessionIsCutWhileTheBodyIsRead…`, rouge « Attendu 503, reçu 500 », puis vert) ; S1 corrigé (spec rouge puis verte). Aucune récidive.
- 4c, contract_impact.py check (rc 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Suggestions pour la PR (non bloquantes) : un export EML et un export PDF lancés en même temps partagent le compteur de tentatives, l'échec du premier peut ne pas s'afficher (fenêtre étroite) ; `Forbidden` défensif dans `ExportFailure` ; 401 de PDF et impression prouvé avec `IImapService` simulé.
- Serena : utilisé par le relecteur (5 recherches), repli git grep pour le harnais et client-angular.

### Passage 3 (validation finale) — ÉCHEC DE VALIDATION (suite client-angular rouge, préexistante sur l'intégration)

- Marqueur vert réutilisé avant fusion : api-mail `87b4302e` (/sonar), client-angular `42898899` (/develop). Aucun code depuis l'approbation (Sonar, lint : aucun correctif) : rien à relire.
- 4b : `## E2E log` vert (socle + E2E-DETAIL-009). DOD : critères tenus (preuves au `## Develop log`).
- Étape 8 : api-mail fusionné avec `origin/develop` (`ecb60457`, poussé), build + suite complète verts, vert marqué `--by review`. client-angular fusionné avec `origin/feature/nova-mss-weda-integration` sans conflit, mais `mss-lib:test` **rouge** : `design-tokens.spec.ts` (`chat-bubble.component.scss:63`, commit d'intégration `4bcf114a`) et `mail-button-names.spec.ts` (`mail-list showPendingBiology()`, commit d'intégration `9ebb7631`). Les deux specs sont aussi rouges sur `origin/feature/nova-mss-weda-integration` seule (copie jetable, 2 rouges sur 15).
- Fusion Angular non poussée, branche remise sur `42898899` (`git reset --keep`). Aucune PR ouverte. Décision humaine : `questions/task-600.md`.

### Passage 4 (validation finale, reprise après décision humaine du 2026-12-23) — APPROVED

- Décision humaine (option 1 de `questions/task-600.md`) : les deux tests de garde `mss-lib` corrigés sur l'intégration (`e0909e7b`).
- api-mail : vert de /review réutilisé (`ecb60457`, fusion d'`origin/develop`, suite complète verte), `origin/develop` inchangé depuis.
- client-angular : `origin/feature/nova-mss-weda-integration` (jusqu'à `e0909e7b`) fusionné sans conflit (`df52ab7e`, poussé), build + `nx run-many -t test` verts (13 tâches), vert marqué `--by review`.
- Diff depuis l'approbation (passage 2) : seulement les fusions des branches d'intégration, code relu dans ses propres cycles — rien à relire.
- DOD, 4a (règle 1b), 4b (`## E2E log` vert, socle + E2E-DETAIL-009), 4c (aucun impact) : tenus.

## Sonar log
- Serveur 26.12.0 (`sonar.token`). Analyse complète sur api-mail `87b4302e` : build Release, cinq suites avec couverture OpenCover (domain 389, application 5 020, infrastructure 765, api 1 550, integration 1 725, toutes vertes).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,0 %. Aucune issue sur la période de code nouveau, aucun hotspot. Les quatre fichiers de production de la task (`MailExportController.cs`, `ImapService.cs`, `MailExportService.cs`, `MailServerOutage.cs`) : 100 % de couverture du code nouveau, 0 ligne ni condition non couverte.
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0
- Phase 2 (legacy) : non jouée. Best-effort, et la dette restante est antérieure à la task et inchangée.
- Build / tests : ✓ green (vert marqué `--by sonar`, 87b4302e)

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,7 % | 97,0 % | +0,3 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 82,8 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `87b4302e` (base `origin/develop`)
- Projets de tests : `mss.mail.api.tests`, `mss.mail.application.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1202 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailExportController.cs` | 53 | 10 | 1 | 82,8 % | 0 |
| `src/Api/DependencyInjection.cs` | 0 | 0 | 0 | — | 0 |

Non mutés (borne de durée) : `src/Application/Services/Implementation/ImapService.cs`, `src/Application/Services/Implementation/MailExportService.cs`, `src/Application/Session/MailServerOutage.cs`.

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des fichiers modifiés) : 11.

## Lint log

- Mode : `npx nx run-many -t lint --projects=mss-lib` (seul projet MSS touché), puis `npx eslint --format json` sur les fichiers de la task (contournement task-367 : `--projects=tag:scope:mss` ne restreint pas `nx affected` sur ce workspace).
- Base : `origin/feature/nova-mss-weda-integration` (fixe). Scope : `tag:scope:mss`.
- Baseline : 0 erreur / 13 warnings sur les fichiers de la task, **aucun sur une ligne ajoutée par la task** (attribution par `git diff -U0` : `max-lines`, `jsdoc/require-example`, `complexity` tous antérieurs).
- Final : 0 erreur / 13 warnings (inchangé), `nx lint mss-lib` code 0.
- Itérations : 0 / 5 — aucun fix, aucun commit. Build / tests : vert de /develop inchangé (42898899).

## Lint mobile log
- skipped — client-mobile non touché par la task

## E2E log

Socle + 1 scénario créé — E2E-DETAIL-009.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 20 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 18 s |

- Phases (voies jouées, `{voie}-lane.json`) : mobile — montage 136 s (build 54 + reset 1 + apphost 37 + seed 44), suite 41 s, parité 1 s, démontage 2 s ; angular — attente du backend 136 s, suite 61 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`fix/hpf-task-600-l-export-d-un-message-echoue-sans`)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (`mail-detail.component.html` modifié, `functional.e2e.ts` modifié)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-009 | 1 | headless | Un export refusé par une messagerie injoignable le dit, et l'export repart ensuite | ✅ | — |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/440 — label `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12856 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`
- Ordre de merge : api-mail d'abord (règle 11, même US).

## Timings

*(généré par `tools/timing/report.sh --task task-600 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 53 s | — | — | — | — |
| /develop | ok | 45 min 33 s | 15 (7 min 55 s) | 5 (1 h 15 min) | — | api-mail 13B/3T, client-angular 2B/2T, reprise 1 |
| /review-code | ok | 2 min 25 s | — | — | — | — |
| /sonar | ok | 42 min 06 s | 1 (1 min 45 s) | 5 (35 min 26 s) | 2 (1 min 29 s) | 1 itération(s), api-mail 1B/5T |
| /mutation | ok | 24 min 06 s | — | — | — | mutation ×1 (20 min 02 s), partiel (borne de durée) |
| /lint-angular | ok | 2 min 16 s | — | — | — | lint clean (0 erreur) |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 10 min 07 s | — | — | — | e2e ×2 (3 min 21 s), socle + E2E-DETAIL-009, vert |
| /review | ok | 3 min 43 s | 3 (2 min 14 s) | 3 (38 min 55 s) | — | api-mail 1B/1T, client-angular 2B/2T |
| **Total cycle** | | **2 h 11 min** | **19 (11 min 55 s)** | **13 (2 h 29 min)** | **2 (1 min 29 s)** | |

Autres commandes mesurées : lint ×1 (41 s)

## Merged
- 2026-12-23 — `/merge task-600 --i-tested` (HAG)
- api-mail : PR #440 squash `fb39092d` sur `develop` — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51452701536
- client-angular : PR 12856 complétée (squash) `99ce2129` sur `feature/nova-mss-weda-integration`
- Nuit e2e : nuit du 2026-12-23 verte
