<!-- audit-code {"perimetre": "envoi-brouillons", "date": "2026-12-20", "campagne": "audit-2026-12-20-envoi-brouillons", "shas": {"api-mail": "e31d4d17a0d45969d6ae549c53856b6ba12bfaf5"}, "statut": "final"} -->
# Campagne audit-2026-12-20-envoi-brouillons — envoi-brouillons

## Synthèse

La revue couvre la rédaction, l’envoi direct et différé, le remplacement, les accusés de lecture et l’archivage. Les 704 tests existants sélectionnés passent, tandis que 18 tests HTTP ajoutés pour la revue reproduisent 15 constats, dont 13 nouveaux et deux rattachés par prudence à CODE-005 et CODE-023. Les risques les plus graves sont l’envoi d’une ancienne version ou des pièces d’un autre brouillon, la perte d’une modification acceptée et la disparition silencieuse de contenu. Deux requêtes peuvent aussi transmettre deux fois le même brouillon malgré le verrou. Les tests observent les messages remis à un transport simulé, sans serveur externe, Redis ni PostgreSQL.

## Findings

### CODE-042 — Un envoi illisible fait partir l’ancienne version du brouillon

- **Dépôt** : api-mail
- **Site** : `src/Api/Controllers/V1/DraftController.cs:146`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
    public async Task<ActionResult> SendDraftAsync(Guid draftId, [FromBody] SaveDraftDto? currentContent, CancellationToken cancellationToken)
    {
        using (logger.BeginOperationScope("SendDraft"))
        {
            logger.LogInformation("[Draft] Sending draft {DraftId}, HasCurrentContent={HasContent}", draftId, currentContent != null);
            var result = await draftService.SendDraftAsync(draftId, currentContent, cancellationToken);
            return result.Outcome switch
```

**Cause** : Un corps absent autorise l’envoi depuis le cache. Une erreur de désérialisation fournit aussi un paramètre nul. Le filtre automatique est désactivé (`Program.cs:71`), `RequiredBodyFilter` exclut ce paramètre facultatif et l’action ignore les erreurs de liaison. `DraftService.cs:265` conserve donc la version précédente.

**Effet pour le médecin** : Une dernière correction des destinataires ou des pièces peut disparaître. Le médecin obtient un succès et perd le brouillon alors que le courrier transmis est l’ancienne version.

**Preuve** : `CorpsIllisible` présente la version B avec des octets impossibles à décoder. Le transport reçoit A, puis la réponse vaut 200 et le cache est vide. Le premier diff installe le serveur HTTP commun. Depuis `Api/Mail`, appliquer les diffs dans l’ordre avant de lancer la commande commune. Les tests utilisent les contrôleurs, les filtres de liaison, le gestionnaire d’exceptions et les services métier du dépôt. La boîte est présélectionnée, les contrôles d’accès, les dépôts, la trace, l’archivage et les transports sont simulés. Le compteur SMTP mesure les appels avec leur message MIME.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
new file mode 100644
--- /dev/null
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -0,0 +1,156 @@
+using Ardalis.Result;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit.Net.Smtp;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using MimeKit;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Filters;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Options;
+using mss.mail.application.Services.Psc;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+using Microsoft.Extensions.Hosting;
+using System.Net.Http.Json;
+using System.Text.Json;
+
+namespace mss.mail.api.tests;
+
+public sealed class AuditEnvoi : IDisposable
+{
+    const string Adresse = "dr.exemple@exemple.test";
+    readonly Guid id = Guid.NewGuid();
+    string Url => $"/api/v1/mail/drafts/{id}";
+    string Envoi => Url + "/send";
+    const string Direct = "/api/v1/Mail/sendmail";
+    const string Accuse = "/api/v1/Mail/folders/INBOX/emails/7/sendreadreceipt";
+    static CancellationToken Ct => TestContext.Current.CancellationToken;
+    readonly UserContextInfo contexte = new() { Email = Adresse, IsOnlineMode = true };
+    readonly IDraftCacheRepository cache = Substitute.For<IDraftCacheRepository>();
+    readonly IPendingActionRepository file = Substitute.For<IPendingActionRepository>();
+    readonly IMailRepository depot = Substitute.For<IMailRepository>();
+    readonly IAuditService audit = Substitute.For<IAuditService>();
+    readonly Transport smtp = new();
+    readonly MailClientSessionManager sessions = new(NullLogger<MailClientSessionManager>.Instance);
+    readonly IHost serveur;
+    readonly HttpClient http;
+    string? donnees;
+    int verrou;
+    DraftEntry? Lire() => donnees == null ? null : JsonSerializer.Deserialize<DraftEntry>(donnees);
+    static SaveDraftDto Version(Guid cle) => new()
+    {
+        DraftId = cle, Subject = "A", Body = "test",
+        To = [new MailAddressDto { Address = Adresse }]
+    };
+
+    sealed class Transport : SmtpClient
+    {
+        public readonly List<MimeMessage> Messages = [];
+        public Func<Task<string>> Reponse = () => Task.FromResult("250 OK");
+        public override Task<string> SendAsync(FormatOptions options, MimeMessage message,
+            CancellationToken cancellationToken = default, MailKit.ITransferProgress? progress = null)
+        {
+            lock (Messages) Messages.Add(message);
+            return Reponse();
+        }
+    }
+
+    static async IAsyncEnumerable<List<MailDto>> Entetes()
+    {
+        await Task.Yield();
+        yield return [new MailDto { FolderPath = "INBOX", Uid = 7, ReadReceiptTo = Adresse }];
+    }
+
+    public AuditEnvoi()
+    {
+        donnees = JsonSerializer.Serialize(new DraftEntry { DraftId = id, UserEmail = Adresse, Payload = Version(id) });
+        cache.GetAsync(Adresse, id, Arg.Any<CancellationToken>()).Returns(_ => Lire());
+        cache.SetAsync(Arg.Any<DraftEntry>(), Arg.Any<TimeSpan>(), Arg.Any<CancellationToken>())
+            .Returns(c => { donnees = JsonSerializer.Serialize(c.Arg<DraftEntry>()); return Task.CompletedTask; });
+        cache.DeleteAsync(Adresse, id, Arg.Any<CancellationToken>())
+            .Returns(_ => Interlocked.Exchange(ref donnees, null) != null);
+        cache.AcquireSendLockAsync(Adresse, id, Arg.Any<TimeSpan>(), Arg.Any<CancellationToken>())
+            .Returns(_ => Interlocked.Exchange(ref verrou, 1) == 0 ? "pris" : null);
+        cache.ReleaseSendLockAsync(Adresse, id, "pris")
+            .Returns(_ => { Interlocked.Exchange(ref verrou, 0); return Task.CompletedTask; });
+        IConnectionModeService mode = new ConnectionModeService(contexte);
+        var imap = Substitute.For<IImapService>();
+        imap.GetEmailFromUidsAsync("INBOX", Arg.Any<List<uint>>(), MailBuildType.Header, Arg.Any<CancellationToken>())
+            .Returns(_ => Entetes());
+        var usine = Substitute.For<ISmtpConnectionFactory>();
+        usine.AcquireSessionClientAsync(contexte, Arg.Any<CancellationToken>()).Returns(async c =>
+        {
+            var slot = await sessions.AcquireSmtpSlotAsync(contexte, c.Arg<CancellationToken>());
+            if (slot.Client == null) slot.Adopt(smtp);
+            return Result<SmtpSessionSlot>.Success(slot);
+        });
+        usine.CreateConnectedClientAsync(contexte, Arg.Any<CancellationToken>()).Returns(Result<SmtpClient>.Success(smtp));
+        serveur = new HostBuilder().ConfigureWebHost(w => w.UseTestServer().ConfigureServices(s =>
+        {
+            s.AddLogging();
+            s.AddSingleton(Substitute.For<ILogger<SmtpService>>());
+            s.AddSingleton(Substitute.For<ISendConfirmationGate>());
+            s.AddControllers(o => { o.Filters.Add<ModelStateDiagnosticsFilter>(); RequiredBodyFilter.Register(o); })
+                .AddApplicationPart(typeof(MailController).Assembly)
+                .AddJsonOptions(o => {
+                    o.JsonSerializerOptions.DefaultIgnoreCondition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull;
+                    o.JsonSerializerOptions.ReferenceHandler = System.Text.Json.Serialization.ReferenceHandler.IgnoreCycles;
+                })
+                .ConfigureApiBehaviorOptions(o => o.SuppressModelStateInvalidFilter = true);
+            s.AddApiVersioning(o => { o.AssumeDefaultVersionWhenUnspecified = true;
+                o.ApiVersionReader = new UrlSegmentApiVersionReader(); }).AddMvc();
+            s.AddMssProblemDetails();
+            s.AddExceptionHandler<GlobalExceptionHandler>();
+            s.AddSingleton(contexte).AddSingleton(cache).AddSingleton(file).AddSingleton(depot)
+                .AddSingleton(audit).AddSingleton(mode).AddSingleton(imap).AddSingleton(usine);
+            s.Configure<MailOptions>(o => o.MessageIdDomain = "exemple.test");
+            s.AddSingleton<IDraftService, DraftService>().AddSingleton<IHtmlBodySanitizer, HtmlBodySanitizer>()
+                .AddSingleton<IOutgoingMailService, OutgoingMailService>().AddSingleton<ISmtpService, SmtpService>()
+                .AddSingleton<IPendingActionService, PendingActionService>().AddSingleton<IMdnService, MdnService>()
+                .AddSingleton<IMailCancellationService, MailCancellationService>().AddSingleton<ServiceImplementation>()
+                .AddSingleton<ModelStateLogger>().AddSingleton<OnlineMailDataProvider>()
+                .AddSingleton<OfflineMailDataProvider>().AddSingleton<MailDataProviderFactory>();
+            foreach (var t in new[] { typeof(IEmailSummaryService), typeof(IResilientCacheService),
+                typeof(IFeatureFlagService), typeof(IEmailFlagService), typeof(IImapFolderService),
+                typeof(IFolderRepository), typeof(IUserSettingsRepository), typeof(IMailSignatureRepository),
+                typeof(IMssanteHeaderService), typeof(IPatientOppositionGuard), typeof(IOnBehalfSenderResolver),
+                typeof(ISentArchiveDispatcher), typeof(IIheXdmEnvelopeService), typeof(IFolderPathGuard) })
+                s.AddSingleton(t, Substitute.For([t], []));
+        }).Configure(a => { a.UseRouting(); a.UseExceptionHandler(); a.UseEndpoints(e => e.MapControllers()); })).Build();
+        serveur.Start();
+        http = serveur.GetTestClient();
+    }
+
+    public void Dispose()
+    {
+        http.Dispose();
+        serveur.Dispose();
+        sessions.Dispose();
+        smtp.Dispose();
+    }
+
+    [Fact]
+    public async Task CorpsIllisible()
+    {
+        var json = """{"subject":"B","attachments":[{"content":"!"}]}""";
+        var r = await http.PostAsync(Envoi, new StringContent(json, System.Text.Encoding.UTF8, "application/json"), Ct);
+        if (r.IsSuccessStatusCode) Assert.Equal("A", Assert.Single(smtp.Messages).Subject);
+        Assert.Equal((400, 0, true), ((int)r.StatusCode, smtp.Messages.Count, Lire() != null));
+    }
+}
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.CorpsIllisible [1 s]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (400, 0, True)
Actual:   Tuple (200, 1, False)
```

**Prévention** : Tester séparément un corps absent et un corps présent illisible. Exiger dans le second cas un 400 typé, zéro transmission et la conservation du brouillon.

**Contre-vérification** : maintenu — Au SHA, `SendDraftAsync` prend `SaveDraftDto?` : `RequiredBodyFilter` ignore ce paramètre et l'action ne lit jamais `ModelState` (choix confirmé par `InvalidModelStateWithABody_IsLeftToTheAction`). Un corps illisible arrive donc à `null` et la version en cache part ; le cas est atteignable depuis le client Angular, dont `executeSendDraft` ignore l'échec du PUT (`catchError(() => of(null))`) puis envoie le même DTO.

### CODE-043 — Le contenu d’un autre brouillon peut partir et effacer celui qui était ouvert

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:265`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            if (currentContent != null)
            {
                currentContent.DraftId = draftId;
                SanitizeBody(currentContent);
                entry.Payload = currentContent;
                entry.UpdatedAt = DateTime.UtcNow;
            }
```

**Cause** : À la différence de la mise à jour (`DraftService.cs:114`), l’envoi écrase l’identifiant fourni dans le corps avec celui de la route. Il remplace ensuite tout le contenu et supprime la clé de la route après le succès.

**Effet pour le médecin** : Si la requête cible A avec les données de B, les pièces et les destinataires sont ceux du corps B. A disparaît sans avoir été envoyé.

**Preuve** : `DeuxBrouillons` fournit deux identifiants distincts. Avant l’assertion rouge, le test vérifie l’objet B et le nom de sa pièce dans le MIME. Seul A existait dans le cache, il n’y est plus.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -153,4 +153,20 @@
         if (r.IsSuccessStatusCode) Assert.Equal("A", Assert.Single(smtp.Messages).Subject);
         Assert.Equal((400, 0, true), ((int)r.StatusCode, smtp.Messages.Count, Lire() != null));
     }
+
+    [Fact]
+    public async Task DeuxBrouillons()
+    {
+        var b = Version(Guid.NewGuid());
+        b.Subject = "B";
+        b.Attachments = [new AttachmentDto { FileName = "b.txt", Content = [1] }];
+        var r = await http.PostAsJsonAsync(Envoi, b, Ct);
+        if (r.IsSuccessStatusCode)
+        {
+            var m = Assert.Single(smtp.Messages);
+            Assert.Equal("B", m.Subject);
+            Assert.Equal("b.txt", Assert.IsType<MimePart>(Assert.Single(m.Attachments)).FileName);
+        }
+        Assert.Equal((400, 0, "A"), ((int)r.StatusCode, smtp.Messages.Count, Lire()?.Payload.Subject));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.DeuxBrouillons [792 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (400, 0, "A")
Actual:   Tuple (200, 1, null)
```

**Prévention** : Appliquer à l’envoi le contrôle de concordance du PUT avant toute mutation. Tester aussi le cas admis où l’identifiant du corps est omis.

**Contre-vérification** : requalifié (gravité critique → mineur) — L'écrasement de l'identifiant sans contrôle de concordance existe, contrairement au PUT. Mais les deux clients construisent le corps avec l'identifiant de la route (`buildSaveDraftDto(draftId)`) : le contenu parti est celui que l'appelant a soumis, aucun autre brouillon en cache n'est lu. Il reste un manque de contrôle défensif, qui ne se déclenche que sur un défaut client.

### CODE-044 — Une modification enregistrée pendant l’envoi disparaît

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:137`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        existing.Payload = dto;
        existing.Status = DraftStatus.Editing;
        existing.UpdatedAt = DateTime.UtcNow;
        existing.LastError = null;

        await draftCacheRepository.SetAsync(existing, DraftSlidingTtl, cancellationToken);
```

**Cause** : Le PUT remplace le contenu et remet l’état à `Editing` même si l’entrée lue est en cours d’envoi. Le verrou ne concerne que les envois. Au retour de SMTP, `DraftService.cs:325` supprime par identifiant sans vérifier quelle version se trouve en cache.

**Effet pour le médecin** : Un deuxième rédacteur obtient la confirmation d’enregistrement de B. Seule A part et B devient introuvable.

**Preuve** : `EditionPendantEnvoi` suspend l’acceptation de A, termine le PUT de B et libère SMTP. Le MIME porte A. Le couple observé indique l’objet restant en cache et le statut du PUT.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -169,4 +169,21 @@
         }
         Assert.Equal((400, 0, "A"), ((int)r.StatusCode, smtp.Messages.Count, Lire()?.Payload.Subject));
     }
+
+    [Fact]
+    public async Task EditionPendantEnvoi()
+    {
+        var entre = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
+        var fin = new TaskCompletionSource<string>(TaskCreationOptions.RunContinuationsAsynchronously);
+        smtp.Reponse = () => { entre.SetResult(); return fin.Task; };
+        var premier = http.PostAsync(Envoi, null, Ct);
+        await entre.Task.WaitAsync(TimeSpan.FromSeconds(5), Ct);
+        var b = Version(id);
+        b.Subject = "B";
+        var modification = await http.PutAsJsonAsync(Url, b, Ct);
+        fin.SetResult("250 OK");
+        (await premier).EnsureSuccessStatusCode();
+        Assert.Equal("A", Assert.Single(smtp.Messages).Subject);
+        if (modification.IsSuccessStatusCode) Assert.Equal(("B", 200), (Lire()?.Payload.Subject, (int)modification.StatusCode));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.EditionPendantEnvoi [616 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple ("B", 200)
Actual:   Tuple (null, 200)
```

**Prévention** : Vérifier sous concurrence qu’une écriture acceptée survit à la fin de l’envoi précédent. Une suppression conditionnelle sur la version envoyée permet de préserver la suivante.

**Contre-vérification** : requalifié (gravité critique → majeur) — Le défaut est réel : le PUT n'examine pas `DraftStatus.Sending`, et la suppression en cas de succès comme la réécriture en cas d'échec (ligne 300) ignorent la version présente en cache ; le test le prouve sans artifice. Il faut toutefois qu'un second rédacteur modifie le même brouillon d'une boîte partagée pendant la seule transmission SMTP, et le courrier parti est bien celui que l'expéditeur a validé.

### CODE-045 — Une pièce sans nom disparaît du courrier envoyé

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:450`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : CODE-023

**Extrait** :

```csharp
        if (mailDto.Attachments != null)
        {
            foreach (var att in mailDto.Attachments.Where(a => a?.Content != null && !string.IsNullOrEmpty(a.FileName)))
            {
                // task-474 — le type a été validé par MailSendRules, absent ou vide, le type générique.
                var type = string.IsNullOrWhiteSpace(att.ContentType) ? "application/octet-stream" : att.ContentType;
                builder.Attachments.Add(att.FileName, att.Content!, ContentType.Parse(type));
            }
```

**Cause** : `OutgoingMailService.cs:166` considère la pièce comme disponible dès que ses octets existent. `MailSendRules.cs:150` les compte dans le plafond. La construction MIME écarte ensuite la pièce si son nom est vide, sans signaler de refus.

**Effet pour le médecin** : Le destinataire reçoit le courrier sans le fichier. Le succès de l’envoi entraîne la suppression du brouillon qui contenait les octets.

**Preuve** : `PieceSansNom` transmet deux octets avec un nom vide. Le test atteint la branche de succès, vérifie la suppression et trouve zéro pièce dans l’unique MIME. Par prudence, la perte silencieuse de pièce est rattachée au groupe CODE-023. Le cas reproduit ici porte sur une pièce dont les octets sont fournis dans la requête.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -186,4 +186,18 @@
         Assert.Equal("A", Assert.Single(smtp.Messages).Subject);
         if (modification.IsSuccessStatusCode) Assert.Equal(("B", 200), (Lire()?.Payload.Subject, (int)modification.StatusCode));
     }
+
+    [Fact]
+    public async Task PieceSansNom()
+    {
+        var b = Version(id);
+        b.Attachments = [new AttachmentDto { FileName = "", Content = [1, 2] }];
+        var r = await http.PostAsJsonAsync(Envoi, b, Ct);
+        if (r.IsSuccessStatusCode)
+        {
+            Assert.Null(Lire());
+            Assert.Single(Assert.Single(smtp.Messages).Attachments);
+        }
+        else Assert.Empty(smtp.Messages);
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.PieceSansNom [541 ms]
  Error Message:
   Assert.Single() Failure: The collection was empty
```

**Prévention** : Exiger que chaque pièce acceptée figure dans le MIME ou provoque un refus avant le départ. Inclure les noms absents et vides dans ce contrôle.

**Contre-vérification** : maintenu — `ResolvePartsByReferenceAsync` laisse passer toute pièce qui a des octets, `MailSendRules` ne contrôle pas le nom, puis `SmtpService.cs:452` écarte sans rien signaler une pièce au nom vide. Le test suit ce chemin réel jusqu'au MIME : succès, brouillon supprimé et zéro pièce, une perte silencieuse du même ordre que CODE-023.

### CODE-046 — L’enregistrement d’un long brouillon coupe sa fin sans avertissement

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/HtmlBodySanitizer.cs:464`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            else if (text.Length < MaxBodyLength)
            {
                text.Append(character);
            }
        }

        return "<pre>" + System.Net.WebUtility.HtmlEncode(System.Net.WebUtility.HtmlDecode(text.ToString())) + "</pre>";
```

**Cause** : Au-delà de 4 194 304 caractères, `HtmlBodySanitizer.cs:180` bascule vers une conversion en texte. Celle-ci cesse d’ajouter des caractères à la limite. `DraftService.cs:127` remplace le HTML avant le stockage, sans signaler la troncature. Le test existant `Sanitize_ABodyBeyondTheSizeBound_IsRenderedAsText` contrôle la forme du résultat.

**Effet pour le médecin** : Pour un brouillon rédigé uniquement en HTML, la fin peut être définitivement perdue après un enregistrement annoncé comme réussi.

**Preuve** : `FinDeBrouillon` place le marqueur FIN après la limite. La réponse est 200, mais le marqueur manque déjà dans la copie sérialisée en cache.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -200,4 +200,16 @@
         }
         else Assert.Empty(smtp.Messages);
     }
+
+    [Fact]
+    public async Task FinDeBrouillon()
+    {
+        var b = Version(id);
+        b.Body = "";
+        b.BodyHtml = new string('x', 4 * 1024 * 1024) + "FIN";
+        var r = await http.PutAsJsonAsync(Url, b, Ct);
+        if (r.IsSuccessStatusCode)
+            Assert.Equal((200, true), ((int)r.StatusCode, Lire()!.Payload.BodyHtml!.Contains("FIN")));
+        else Assert.Equal("A", Lire()?.Payload.Subject);
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.FinDeBrouillon [1 s]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (200, True)
Actual:   Tuple (200, False)
```

**Prévention** : Tester la conservation du dernier caractère à la limite et au-delà. Si le texte complet ne peut pas être conservé, refuser la modification avant d’écraser la version précédente.

**Contre-vérification** : requalifié (gravité critique → mineur) — La troncature est réelle, mais elle ne compte que le texte hors balises : il faut plus de 4 194 304 caractères de texte visible, ce que le test n'obtient qu'avec 4 Mio de `x` sans balise. Pour un brouillon rédigé par un humain, ce chemin est pratiquement inatteignable.

### CODE-047 — Un refus SMTP peut inscrire l’adresse refusée dans les journaux techniques

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:143`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : CODE-005

**Extrait** :

```csharp
            var auditType = AuditTypeOf(mailDto);
            logger.LogError(ex, "[SendMailAsync] Failed to send email");
```

**Cause** : Le service transmet l’exception complète au journal. Un refus de destinataire peut reprendre son adresse dans le texte du serveur, comme le relève `SmtpService.cs:178`. Le masquage du détail HTTP intervient ensuite. Le test existant de confidentialité `ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs` mesure le chemin de succès.

**Effet pour le médecin** : Si l’adresse refusée contient un identifiant de santé et que le serveur la répète, cette information se retrouve dans les journaux techniques alors que la réponse visible reste générique.

**Preuve** : `RefusJournalise` simule une réponse de refus avec le seul marqueur patient-test. Le 502 ne le contient pas. L’exception reçue par le journal le contient. La preuve s’arrête à l’appel du journal, sans collecteur externe. Ce cas est rattaché à CODE-005 pour la journalisation de données sensibles.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -212,4 +212,17 @@
             Assert.Equal((200, true), ((int)r.StatusCode, Lire()!.Payload.BodyHtml!.Contains("FIN")));
         else Assert.Equal("A", Lire()?.Payload.Subject);
     }
+
+    [Fact]
+    public async Task RefusJournalise()
+    {
+        smtp.Reponse = () => Task.FromException<string>(new SmtpCommandException(
+            SmtpErrorCode.RecipientNotAccepted, SmtpStatusCode.MailboxUnavailable, "refus patient-test"));
+        var r = await http.PostAsync(Envoi, null, Ct);
+        Assert.Equal(502, (int)r.StatusCode);
+        Assert.DoesNotContain("patient-test", await r.Content.ReadAsStringAsync(Ct));
+        var journal = serveur.Services.GetRequiredService<ILogger<SmtpService>>();
+        var erreurs = journal.ReceivedCalls().SelectMany(c => c.GetArguments()).OfType<Exception>();
+        Assert.DoesNotContain("patient-test", string.Join(" ", erreurs.Select(e => e.Message)));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.RefusJournalise [600 ms]
  Error Message:
   Assert.DoesNotContain() Failure: Sub-string found
               ↓ (pos 6)
String: "refus patient-test"
Found:  "patient-test"
```

**Prévention** : Sur les refus SMTP, contrôler le texte et les exceptions transmis au journal avec un marqueur fictif. Limiter les informations techniques au stade, au code et au type de l’erreur.

**Contre-vérification** : maintenu — `logger.LogError(ex, …)` transmet la `SmtpCommandException`, dont le message reprend la réponse du serveur, vers Seq et OTLP sans filtre de masquage des exceptions (`ConfigureLogging`) ; le commentaire de la ligne 178 admet que l'adresse refusée reste dans le journal. Une adresse de messagerie patient porte l'identifiant national de santé, ce qui contredit la règle 5 visée par `ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs`.

### CODE-048 — Deux clics peuvent envoyer deux fois le même brouillon malgré le verrou

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:246`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var userEmail = RequireUserEmail();
        var entry = await draftCacheRepository.GetAsync(userEmail, draftId, cancellationToken);
        if (entry == null)
        {
            logger.LogWarning("[Draft] Send rejected, draft {DraftId} not found for {User}", draftId, userEmail);
            return new SendDraftResult(SendDraftOutcome.NotFound);
        }

        // Acquire the send lock so two concurrent clicks cannot both reach SMTP.
        var lockToken = await draftCacheRepository.AcquireSendLockAsync(userEmail, draftId, SendLockTtl, cancellationToken);
```

**Cause** : La lecture précède la prise du verrou. Une requête suspendue après cette lecture peut reprendre après qu’une autre a envoyé, supprimé le brouillon et libéré le verrou. Elle obtient alors le verrou et réécrit sa copie à la ligne 284. `TwoConcurrentSendsOfOneDraft_DeliverOneMessage` lance deux appels sans imposer cette chronologie.

**Effet pour le médecin** : Deux courriers peuvent partir du même brouillon. Le verrou fonctionne pendant chaque transmission, mais la seconde repose sur une copie périmée.

**Preuve** : `LectureRetardee` retient la réponse de la première lecture, laisse l’autre envoi réussir et vérifie que le cache est vide. En reprenant, la requête retardée obtient aussi un succès et le compteur SMTP atteint deux.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -225,4 +225,29 @@
         var erreurs = journal.ReceivedCalls().SelectMany(c => c.GetArguments()).OfType<Exception>();
         Assert.DoesNotContain("patient-test", string.Join(" ", erreurs.Select(e => e.Message)));
     }
+
+    [Fact]
+    public async Task LectureRetardee()
+    {
+        var lu = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
+        var reprise = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
+        int lectures = 0;
+        cache.GetAsync(Adresse, id, Arg.Any<CancellationToken>()).Returns(async _ =>
+        {
+            var copie = Lire();
+            if (Interlocked.Increment(ref lectures) == 1)
+            {
+                lu.SetResult();
+                await reprise.Task.WaitAsync(Ct);
+            }
+            return copie;
+        });
+        var lent = http.PostAsync(Envoi, null, Ct);
+        await lu.Task.WaitAsync(TimeSpan.FromSeconds(5), Ct);
+        (await http.PostAsync(Envoi, null, Ct)).EnsureSuccessStatusCode();
+        Assert.Null(Lire());
+        reprise.SetResult();
+        var r = await lent;
+        Assert.Equal((false, 1), (r.IsSuccessStatusCode, smtp.Messages.Count));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.LectureRetardee [585 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (False, 1)
Actual:   Tuple (True, 2)
```

**Prévention** : Lire la version à envoyer sous le verrou et vérifier qu’elle existe encore. Conserver un test qui impose cette suspension précise sans attendre l’expiration du verrou.

**Contre-vérification** : requalifié (gravité majeur → mineur) — La lecture qui précède le verrou permet bien de recréer l'entrée (ligne 284) et d'envoyer deux fois, comme le montre le test. Mais il faut que la première requête reste suspendue entre la lecture Redis et le SET NX pendant tout l'envoi SMTP de l'autre, ce que deux clics rapprochés ne produisent pas ; le client mobile empêche déjà un second envoi (`sendRequestIssued`).

### CODE-049 — Une panne de suppression du brouillon permet de répéter un envoi déjà pris en charge

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:325`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            await draftCacheRepository.DeleteAsync(userEmail, draftId, CancellationToken.None);
            TraceSentDraft(entry, userEmail, draftId);

            logger.LogInformation("[Draft] Draft {DraftId} sent and removed from cache", draftId);
            return new SendDraftResult(SendDraftOutcome.Sent);
        }
        finally
        {
            // Jamais avec le jeton d'annulation de la requête : une requête abandonnée rend son verrou.
            await draftCacheRepository.ReleaseSendLockAsync(userEmail, draftId, lockToken);
        }
```

**Cause** : La suppression Redis peut lever après l’acceptation SMTP. Le verrou est alors rendu et le prochain appel ne rejette pas l’état `Sending`. Hors ligne, la même suppression suit une insertion déjà effectuée (`DraftService.cs:412–416`). La file ne dédoublonne pas les envois (`PendingActionService.cs:64–70`).

**Effet pour le médecin** : Après une erreur affichée, réessayer peut transmettre deux fois le courrier. Hors ligne, deux lignes distinctes deviennent confirmables pour le même brouillon.

**Preuve** : `PanneApresAcceptation` simule une expiration du délai avant la suppression. Le premier appel rend 500 malgré le 250, le cache reste en cours d’envoi et le second appel retransmet. `CoupureEntreFileEtCache` obtient 500 puis 202 et observe deux insertions, sans transmission hors ligne.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -250,4 +250,30 @@
         var r = await lent;
         Assert.Equal((false, 1), (r.IsSuccessStatusCode, smtp.Messages.Count));
     }
+
+    [Fact]
+    public async Task PanneApresAcceptation()
+    {
+        cache.DeleteAsync(Adresse, id, Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromException<bool>(new TimeoutException()), _ => Task.FromResult(Interlocked.Exchange(ref donnees, null) != null));
+        var premier = await http.PostAsync(Envoi, null, Ct);
+        Assert.Single(smtp.Messages);
+        Assert.Equal(DraftStatus.Sending, Lire()?.Status);
+        await http.PostAsync(Envoi, null, Ct);
+        Assert.Equal((200, 1), ((int)premier.StatusCode, smtp.Messages.Count));
+    }
+
+    [Fact]
+    public async Task CoupureEntreFileEtCache()
+    {
+        contexte.IsOnlineMode = false;
+        int ajouts = 0;
+        file.AddAsync(Arg.Any<PendingAction>()).Returns(_ => { ajouts++; return Guid.NewGuid(); });
+        cache.DeleteAsync(Adresse, id, Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromException<bool>(new TimeoutException()), _ => Task.FromResult(Interlocked.Exchange(ref donnees, null) != null));
+        var premier = await http.PostAsync(Envoi, null, Ct);
+        Assert.NotNull(Lire());
+        var second = await http.PostAsync(Envoi, null, Ct);
+        Assert.Equal((202, 202, 1), ((int)premier.StatusCode, (int)second.StatusCode, ajouts));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.PanneApresAcceptation [658 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (200, 1)
Actual:   Tuple (500, 2)
  Failed mss.mail.api.tests.AuditEnvoi.CoupureEntreFileEtCache [545 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (202, 202, 1)
Actual:   Tuple (500, 202, 2)
```

**Prévention** : Conserver une preuve durable de prise en charge par version avant le nettoyage. Vérifier qu’un échec de nettoyage ne change pas l’issue et qu’une reprise retrouve la même opération, en ligne et hors ligne.

**Contre-vérification** : maintenu — Au SHA, `SendDraftAsync` ne vérifie jamais le statut `Sending`. Une exception de `DraftCacheRepository.DeleteAsync` après le 250 sort en 500, le `finally` rend le verrou, et l'appel suivant retransmet ; hors ligne, `QueueActionAsync` ne dédoublonne pas les `SendMail`. Les deux tests rejouent fidèlement ce chemin.

### CODE-050 — Un envoi direct rejoué à l’identique repart une seconde fois

- **Dépôt** : api-mail
- **Site** : `src/Api/Controllers/V1/MailController.cs:1634`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            var outcome = await outgoingMailService.SendAsync(mailDto, cancellationToken);
            if (!outcome.IsSuccess)
            {
                logger.LogError("[SendMail] Error sending mail: {ErrorMessage}", outcome.Send.Errors.FirstOrDefault());
                return outcome.Send.ToActionResult(this);
            }

            return Ok(new
            {
                queued = false,
                archivePending = outcome.ArchivePending
            });
```

**Cause** : Chaque POST en ligne appelle le service d’envoi. Le `MessageId` fourni est repris dans le MIME (`SmtpService.cs:475–478`). Aucune décision de rejeu ne précède l’appel SMTP. La sérialisation des emprunts de connexion n’empêche pas deux transmissions successives.

**Effet pour le médecin** : Si la première réponse est perdue, répéter exactement la demande soumet deux exemplaires au serveur. La distribution finale dépend de ce serveur.

**Preuve** : `RejeuDirect` répète le même POST avec le même identifiant de message après un premier succès. Le transport reçoit deux fois cet identifiant.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -276,4 +276,14 @@
         var second = await http.PostAsync(Envoi, null, Ct);
         Assert.Equal((202, 202, 1), ((int)premier.StatusCode, (int)second.StatusCode, ajouts));
     }
+
+    [Fact]
+    public async Task RejeuDirect()
+    {
+        var m = new MailDto { From = new() { Address = Adresse }, To = Version(id).To,
+            FolderPath = "Sent", Subject = "test", MessageId = "a@exemple.test", Content = new() { FolderPath = "Sent", Body = "test" } };
+        (await http.PostAsJsonAsync(Direct, m, Ct)).EnsureSuccessStatusCode();
+        await http.PostAsJsonAsync(Direct, m, Ct);
+        Assert.Single(smtp.Messages.Select(x => x.MessageId));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.RejeuDirect [564 ms]
  Error Message:
   Assert.Single() Failure: The collection contained 2 items
Collection: ["a@exemple.test", "a@exemple.test"]
```

**Prévention** : Tester le rejeu d’une opération identifiée au sein d’une boîte, y compris si sa première réponse se perd. Distinguer ce rejeu d’un nouvel envoi volontaire au contenu identique.

**Contre-vérification** : requalifié (verdict confirmé → limite de conception sans contrat d'idempotence ; gravité majeur → mineur) — Le code envoie bien deux fois, mais aucun contrat ne fait du `MessageId` une clé de rejeu. Les clients Angular et mobile envoient `messageId: ''` sans relance automatique : le test rejoue un scénario qu'aucun client de la plateforme ne produit.

### CODE-051 — La confirmation annonce un échec après le départ du courrier

- **Dépôt** : api-mail
- **Site** : `src/Api/Controllers/V1/MailController.cs:1845`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            await pendingActionService.CompletePendingEmailAsync(id);

            logger.LogInformation("[ConfirmPendingEmail] Pending email {Id} confirmed and sent", id);
            return Ok(new { sent = true, archivePending = outcome.ArchivePending });
```

**Cause** : La confirmation attend l’écriture finale de l’état en base avant de répondre. À ce stade SMTP a déjà accepté le message. Une exception de `MarkAsCompletedAsync` remonte hors du bloc de traitement de l’envoi. Si l’écriture échoue avant validation, la ligne reste en traitement et la récupération des réservations expirées classe ensuite sa remise comme incertaine.

**Effet pour le médecin** : Le praticien voit un échec pour un message déjà parti. Il peut rédiger un second courrier en pensant que le premier n’a pas été transmis.

**Preuve** : `PanneApresConfirmation` autorise la confirmation, simule une ligne réservée puis fait échouer uniquement sa clôture. Le test vérifie l’unique transmission et l’appel d’écriture avant de constater le 500. La récupération ultérieure est déduite de `PendingActionRepository.ReleaseStaleClaimsAsync`.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -286,4 +286,18 @@
         await http.PostAsJsonAsync(Direct, m, Ct);
         Assert.Single(smtp.Messages.Select(x => x.MessageId));
     }
+
+    [Fact]
+    public async Task PanneApresConfirmation()
+    {
+        var m = new MailDto { From = new() { Address = Adresse }, To = Version(id).To };
+        file.GetByIdAsync(id).Returns(new PendingAction { Id = id, ActionType = PendingActionTypes.SendMail,
+            Status = PendingActionStatus.AwaitingConfirmation, Payload = JsonSerializer.Serialize(m) });
+        file.TryClaimAwaitingSendAsync(id).Returns(true);
+        file.MarkAsCompletedAsync(id).Returns(Task.FromException(new TimeoutException()));
+        var r = await http.PostAsync($"/api/v1/Mail/pending-emails/{id}/send", null, Ct);
+        Assert.Single(smtp.Messages);
+        await file.Received().MarkAsCompletedAsync(id);
+        Assert.Equal(200, (int)r.StatusCode);
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.PanneApresConfirmation [465 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: 200
Actual:   500
```

**Prévention** : Tester une panne de clôture juste après le 250. Préserver l’information de remise et permettre la reprise de l’écriture locale sans nouvel appel SMTP.

**Contre-vérification** : requalifié (gravité majeur → mineur) — Le défaut est réel : `CompletePendingEmailAsync` n'est pas protégé après l'acceptation SMTP, d'où un 500 pour un message parti. L'effet reste borné : la ligne reste `Processing`, une nouvelle confirmation rend 404 sans renvoi, puis `ReleaseStaleClaimsAsync` la passe en remise incertaine, visible et non confirmable.

### CODE-052 — Un remplacement envoyé masque le maintien de l’original

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:351`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        try
        {
            return ((await outgoingMailService.SendAsync(mail, cancellationToken)).Send, false, null);
        }
```

**Cause** : `MailCancellationService.cs:221–233` distingue l’envoi réussi du marquage manqué. `OutgoingMailService.cs:128–134` transmet l’avertissement. Le brouillon ne retient que le résultat SMTP. La confirmation et l’envoi direct omettent aussi ce champ (`MailController.cs:1848` et `1641–1645`), alors que la route dédiée le restitue à la ligne 1730.

**Effet pour le médecin** : Le médecin reçoit une confirmation sans savoir que l’original reste marqué comme valide dans sa boîte. Renvoyer le remplacement créerait un doublon.

**Preuve** : `RemplacementPartiel` exerce le parcours du brouillon. Après un seul départ, le dépôt refuse le marquage. La réponse de succès est vide. Le test existant `ACancelAndReplace_WhoseOriginalCannotBeMarkedAfterTheSend_IsAnsweredSent_AndLeavesOnce` vérifie l’avertissement sur la route dédiée.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -300,4 +300,21 @@
         await file.Received().MarkAsCompletedAsync(id);
         Assert.Equal(200, (int)r.StatusCode);
     }
+
+    [Fact]
+    public async Task RemplacementPartiel()
+    {
+        depot.ResolveMailIdAsync("Sent", 7, Arg.Any<CancellationToken>()).Returns(id);
+        depot.GetMailByIdAsync(id, MailBuildType.Header, Arg.Any<CancellationToken>())
+            .Returns(new MailDto { MessageId = "a@exemple.test" });
+        depot.MarkAsCancelledAsync(id, Arg.Any<CancellationToken>()).Returns(false);
+        var b = Version(id);
+        b.CancelAndReplaceFolderPath = "Sent";
+        b.CancelAndReplaceUid = 7;
+        var r = await http.PostAsJsonAsync(Envoi, b, Ct);
+        r.EnsureSuccessStatusCode();
+        Assert.Single(smtp.Messages);
+        await depot.Received().MarkAsCancelledAsync(id, Arg.Any<CancellationToken>());
+        Assert.Contains("warning", await r.Content.ReadAsStringAsync(Ct));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.RemplacementPartiel [398 ms]
  Error Message:
   Assert.Contains() Failure: Sub-string not found
String:    ""
Not found: "warning"
```

**Prévention** : Vérifier sur chaque parcours qu’un remplacement remis avec marquage manqué reste un succès accompagné de l’état de l’original et de l’avertissement.

**Contre-vérification** : maintenu — `SendThroughOutgoingAsync` ne garde que `.Send` et `DraftController` répond `Ok()` sans corps ; la confirmation hors ligne et `sendmail` omettent aussi `OriginalMarkedCancelled` et `Warning`. Un annule-et-remplace écrit hors ligne passe obligatoirement par la confirmation : le correctif task-473 n'a couvert qu'un parcours sur trois.

### CODE-053 — Le destinataire peut ne voir que la signature en mode HTML

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:439`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
                htmlBody = string.IsNullOrWhiteSpace(htmlBody)
                    ? $"{SignatureMarkers.Start}{defaultSignature.HtmlContent}{SignatureMarkers.End}"
                    : $"{htmlBody}<br/>{SignatureMarkers.Start}{defaultSignature.HtmlContent}{SignatureMarkers.End}";
            }

            if (!string.IsNullOrWhiteSpace(htmlBody))
                builder.HtmlBody = htmlBody;
            if (!string.IsNullOrWhiteSpace(textBody))
                builder.TextBody = textBody;
```

**Cause** : Quand le texte est renseigné et le HTML vide, le service crée une partie HTML avec la seule signature par défaut. Il place le texte saisi dans l’autre partie. Les deux présentations du même courrier ne portent donc pas le même contenu.

**Effet pour le médecin** : Un destinataire dont la messagerie privilégie la partie HTML peut croire le courrier vide. Le texte est encore présent dans la partie texte brut.

**Preuve** : `TexteAvecSignature` vérifie que le texte brut est complet, puis cherche le même marqueur dans la partie HTML du MIME accepté. Celle-ci contient seulement la signature.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -317,4 +317,15 @@
         await depot.Received().MarkAsCancelledAsync(id, Arg.Any<CancellationToken>());
         Assert.Contains("warning", await r.Content.ReadAsStringAsync(Ct));
     }
+
+    [Fact]
+    public async Task TexteAvecSignature()
+    {
+        serveur.Services.GetRequiredService<IMailSignatureRepository>().GetDefaultAsync(Arg.Any<CancellationToken>())
+            .Returns(new MailSignature { HtmlContent = "<p>signature</p>" });
+        (await http.PostAsync(Envoi, null, Ct)).EnsureSuccessStatusCode();
+        var m = Assert.Single(smtp.Messages);
+        Assert.Equal("test", m.TextBody);
+        if (m.HtmlBody != null) Assert.Contains("test", m.HtmlBody);
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.TexteAvecSignature [476 ms]
  Error Message:
   Assert.Contains() Failure: Sub-string not found
String:    "<!-- signature --><p>signature</p><!-- /signature "···
Not found: "test"
```

**Prévention** : Tester le rendu des deux parties MIME avec et sans signature, notamment pour un message saisi en texte seul.

**Contre-vérification** : requalifié (gravité majeur → mineur) — Le défaut existe dans `BuildMessageBodyAsync` : un texte seul plus une signature donne une partie HTML qui ne contient que la signature. Mais les trois clients (Angular, mobile, Blazor) envoient toujours `bodyHtml` avec le texte : le chemin n'est atteint que par un appelant d'API qui n'envoie que du texte.

### CODE-054 — Deux demandes simultanées produisent deux accusés de lecture

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/MdnService.cs:107`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        sw.Stop();
        logger.LogInformation("[SendReadReceiptAsync] MDN sent for UID={Uid}", originalMail.Uid);

        // Traced as soon as the server accepted it : the receipt has left, whatever happens to the
        // record below (AUD-32 turned a sent receipt into a failure trace).
        auditService.Trace(AuditActionType.ReadReceiptSend, t =>
        {
            t.Success = true;
            FillReceiptTrace(t, originalMail, recipient.Address);
            t.DurationMs = sw.ElapsedMilliseconds;
            t.ServerResponse = "OK MDN sent";
        });

        await RecordSentAsync(originalMail);
        return Result<bool>.Success(true);
```

**Cause** : `MailController.cs:1191–1219` vérifie les dates sur une copie des en-têtes. `MdnService.cs:87–94` transmet sans réserver la décision. L’écriture de la date intervient après le transfert et la trace. `MailRepository.cs:3027–3041` ne peut plus empêcher un second départ à ce stade.

**Effet pour le médecin** : Deux personnes qui répondent en même temps à la demande peuvent chacune voir un succès. L’expéditeur peut recevoir deux accusés pour le même courrier.

**Preuve** : `AccusesSimultanes` suspend la première transmission avant son acceptation et soumet la seconde demande pour le même dossier et le même numéro. La seconde obtient 200 et le compteur atteint deux pour ces deux appels.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -328,4 +328,18 @@
         Assert.Equal("test", m.TextBody);
         if (m.HtmlBody != null) Assert.Contains("test", m.HtmlBody);
     }
+
+    [Fact]
+    public async Task AccusesSimultanes()
+    {
+        var entre = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
+        var fin = new TaskCompletionSource<string>(TaskCreationOptions.RunContinuationsAsynchronously);
+        smtp.Reponse = () => entre.TrySetResult() ? fin.Task : Task.FromResult("250 OK");
+        var premier = http.PostAsync(Accuse, null, Ct);
+        await entre.Task.WaitAsync(TimeSpan.FromSeconds(5), Ct);
+        var second = await http.PostAsync(Accuse, null, Ct);
+        fin.SetResult("250 OK");
+        (await premier).EnsureSuccessStatusCode();
+        Assert.Equal((409, 1), ((int)second.StatusCode, smtp.Messages.Count));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.AccusesSimultanes [708 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (409, 1)
Actual:   Tuple (200, 2)
```

**Prévention** : Éprouver la réservation atomique de la décision avant SMTP, y compris pour un envoi et un refus concurrents. Vérifier qu’une seule décision autorise le départ.

**Contre-vérification** : requalifié (gravité majeur → mineur) — La course existe à la lecture du code (vérification sur une copie des en-têtes, aucune réservation, `RecordSentAsync` après SMTP), mais le test ne l'isole pas : le faux IMAP renvoie toujours un en-tête sans `ReadReceiptSentAt`, et un second appel successif réussirait aussi. En production, un second appel successif est refusé ; l'effet se limite à un accusé en double.

### CODE-055 — Hors ligne, un brouillon peut quitter la rédaction sans destinataire et sans trace de suppression

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/DraftService.cs:411`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var mail = BuildMailDto(entry.Payload, userEmail);
        await pendingActionService.QueueActionAsync(
            PendingActionTypes.SendMail, "Sent", null, JsonSerializer.Serialize(mail));

        // The draft is consumed : the message now lives in the list of messages ready to send.
        await draftCacheRepository.DeleteAsync(userEmail, entry.DraftId, cancellationToken);

        logger.LogInformation("[Draft] Draft {DraftId} set aside, awaiting confirmation with the card", entry.DraftId);
        return new SendDraftResult(SendDraftOutcome.AwaitingConfirmation);
```

**Cause** : Ce chemin consomme le brouillon directement après la mise en file. Il omet la validation d’enveloppe appliquée à l’envoi direct hors ligne (`MailController.cs:1864`) et la trace émise par la suppression ordinaire (`DraftService.cs:216`). `TracedInCodeAttribute` est un marqueur. L’ajout de la ligne personnelle en base ne produit aucune trace métier de la disparition du brouillon.

**Effet pour le médecin** : Un message annoncé prêt à partir peut rester impossible à confirmer faute de destinataire. Même pour un message valide, le journal ne permet pas d’attribuer ce retrait du brouillon à son auteur.

**Preuve** : `AttenteSansDestinataire` vérifie l’ajout en attente puis observe 202 et l’absence du brouillon. `TraceMiseEnAttente` répète la transition avec un destinataire valide et ne trouve aucun appel au service d’audit. Le scénario est celui du titulaire hors ligne, sans supposer un accès délégué hors ligne.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -342,4 +342,26 @@
         (await premier).EnsureSuccessStatusCode();
         Assert.Equal((409, 1), ((int)second.StatusCode, smtp.Messages.Count));
     }
+
+    [Fact]
+    public async Task AttenteSansDestinataire()
+    {
+        contexte.IsOnlineMode = false;
+        var b = Version(id);
+        b.To = [];
+        var r = await http.PostAsJsonAsync(Envoi, b, Ct);
+        if (r.IsSuccessStatusCode)
+            await file.Received().AddAsync(Arg.Is<PendingAction>(p => p.Status == PendingActionStatus.AwaitingConfirmation));
+        Assert.Equal((400, true), ((int)r.StatusCode, Lire() != null));
+    }
+
+    [Fact]
+    public async Task TraceMiseEnAttente()
+    {
+        contexte.IsOnlineMode = false;
+        Assert.Equal(202, (int)(await http.PostAsync(Envoi, null, Ct)).StatusCode);
+        await file.Received().AddAsync(Arg.Any<PendingAction>());
+        Assert.Null(Lire());
+        Assert.NotEmpty(audit.ReceivedCalls());
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.AttenteSansDestinataire [531 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (400, True)
Actual:   Tuple (202, False)
  Failed mss.mail.api.tests.AuditEnvoi.TraceMiseEnAttente [510 ms]
  Error Message:
   Assert.NotEmpty() Failure: Collection was empty
```

**Prévention** : Valider l’enveloppe avant de consommer le brouillon et tester la conservation de la version modifiable en cas de refus. Vérifier sur la transition réussie la présence d’une trace imputable à son auteur.

**Contre-vérification** : requalifié (gravité majeur → mineur ; volet trace affaibli) — Le volet validation est fondé : `SetAsideAsync` saute `MailSendRules.CheckEnvelope`, que `QueueReadyToSendAsync` applique (task-330). Le volet trace est contestable : la mise en file hors ligne de `sendmail` n'est pas tracée non plus, la trace métier est émise à la confirmation, et le brouillon devient un message en attente visible dont l'annulation est auditée.

### CODE-056 — Le refus d’un accusé et l’adresse invalide en envoi direct perdent leur code d’erreur

- **Dépôt** : api-mail
- **Site** : `src/Api/Helpers/ResultModelExtensions.cs:83`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var code = resultStatus == ResultStatus.Unavailable ? MailUnavailabilityCodes.MailServerUnavailable : null;
        if (code is not null)
        {
            problemDetails.Extensions["code"] = code;
        }
```

**Cause** : `MdnService.cs:96–100` transforme le refus de destinataire en erreur générique. `MailController.cs:1159` la convertit en 500. L’envoi direct d’une adresse invalide passe aussi par `ToActionResult` (`MailController.cs:1638`). Ce chemin fabrique un ProblemDetails sans passer par le gestionnaire global et ne code que les indisponibilités.

**Effet pour le médecin** : Un refus SMTP de l’accusé apparaît comme une panne interne. L’adresse invalide produit bien un 400 en envoi direct, mais le client ne reçoit pas le code métier disponible pour le brouillon.

**Preuve** : `RefusAccuse` observe un 500 sans code après un refus explicite avant transmission du corps. `AdresseInvalide` vérifie le 400 et sa raison avant de constater l’absence de code. Les deux réponses sont bien en `application/problem+json`.

```diff
diff --git a/tests/mss.mail.api.tests/AuditEnvoi.cs b/tests/mss.mail.api.tests/AuditEnvoi.cs
--- a/tests/mss.mail.api.tests/AuditEnvoi.cs
+++ b/tests/mss.mail.api.tests/AuditEnvoi.cs
@@ -364,4 +364,29 @@
         Assert.Null(Lire());
         Assert.NotEmpty(audit.ReceivedCalls());
     }
+
+    [Fact]
+    public async Task RefusAccuse()
+    {
+        smtp.Reponse = () => Task.FromException<string>(new SmtpCommandException(
+            SmtpErrorCode.RecipientNotAccepted, SmtpStatusCode.MailboxUnavailable, "refus"));
+        var r = await http.PostAsync(Accuse, null, Ct);
+        Assert.Single(smtp.Messages);
+        Assert.Equal("application/problem+json", r.Content.Headers.ContentType?.MediaType);
+        var json = await r.Content.ReadFromJsonAsync<JsonElement>(Ct);
+        Assert.Equal((502, true), ((int)r.StatusCode, json.TryGetProperty("code", out _)));
+    }
+
+    [Fact]
+    public async Task AdresseInvalide()
+    {
+        var m = new MailDto { From = new() { Address = Adresse },
+            To = [new MailAddressDto { Address = "a b" }], FolderPath = "Sent", Subject = "test", Content = new() { FolderPath = "Sent", Body = "test" } };
+        var r = await http.PostAsJsonAsync(Direct, m, Ct);
+        Assert.Equal(400, (int)r.StatusCode);
+        Assert.Equal("application/problem+json", r.Content.Headers.ContentType?.MediaType);
+        var json = await r.Content.ReadFromJsonAsync<JsonElement>(Ct);
+        Assert.Contains("adresse", json.GetProperty("detail").GetString());
+        Assert.True(json.TryGetProperty("code", out _));
+    }
 }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~AuditEnvoi`

```text
  Failed mss.mail.api.tests.AuditEnvoi.RefusAccuse [500 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (502, True)
Actual:   Tuple (500, False)
  Failed mss.mail.api.tests.AuditEnvoi.AdresseInvalide [878 ms]
  Error Message:
   Assert.True() Failure
Expected: True
Actual:   False
```

**Prévention** : Tester la même matrice de statuts et de codes sur les routes exposées. Pour chaque erreur, contrôler le type de réponse, le code stable et l’absence de reprise du texte SMTP dans le détail.

**Contre-vérification** : requalifié (gravité majeur → mineur) — Le constat est exact : `MdnService` convertit toute exception SMTP en `Result.Error` (500), et `Result.Invalid` donne un 400 sans `code`, alors que le parcours brouillon émet `MAIL_SEND_INVALID`. Aucun client ne lit ces codes et le 400 garde un `detail` explicite : c'est une incohérence du contrat d'erreur, pas une perte fonctionnelle.

## Zones examinées et jugées saines

- La sélection explicite et la sélection par défaut passent par `MailboxSelectionService.GuardAsync`. Pour une boîte déléguée, `MailboxAccessGate` exige un verdict récent ou une nouvelle vérification favorable.
- `OnBehalfSenderResolver` vérifie la concordance du champ From avec la boîte ouverte. L’enveloppe SMTP reste celle de la boîte quand le délégataire figure dans Sender.
- `AuditService.Impute` distingue l’auteur de la boîte sur les traces émises. Les enregistrements et les suppressions ordinaires de brouillons appellent le service d’audit.
- `DraftCacheRepository` utilise l’adresse de la boîte et l’identifiant du brouillon pour la clé et le verrou. La libération Redis vérifie le jeton du détenteur.
- `SendConfirmationGate` vérifie la présence de la carte et la compatibilité de la boîte avant la réservation. La réservation conditionnelle exclut deux confirmations concurrentes de la même ligne.
- La reprise automatique ignore les envois en attente. Une confirmation classée en remise incertaine ne peut pas être confirmée à nouveau.
- `DeadSessionPolicy` limite le rejeu SMTP automatique au 421 sur l’expéditeur ou le destinataire avant DATA. Une coupure de transport ne déclenche pas ce rejeu.
- Un refus de connexion SMTP avant émission remonte comme indisponibilité. Le détail HTTP d’un refus SMTP de brouillon reste fixe dans le test de CODE-047.
- `MailSendRules` borne l’objet à 512 caractères, refuse les caractères de contrôle dans les adresses, noms affichés et identifiants de fil, et contrôle le poids total sur les octets disponibles.
- `OutgoingMailService` relit les pièces par dossier, numéro, nom et occurrence. Une référence introuvable bloque l’envoi et la lecture d’une pièce est plafonnée.
- La préparation du remplacement reprend les destinataires directs et en copie, exclut les copies cachées et reconstruit les références au courrier initial.
- `SentArchiveDispatcher` copie l’identité de l’auteur. Les reprises de `SentArchiveService` portent sur l’archivage IMAP et ne rappellent pas SMTP. Une fermeture de dossier manquée après ajout réussi ne relance pas cet ajout.

## Bilan

| | confirmé | plausible | écarté | total |
|---|---|---|---|---|
| critique | 6 | 0 | 0 | 6 |
| majeur | 9 | 0 | 0 | 9 |
| mineur | 0 | 0 | 0 | 0 |

- **Contre-vérification** : 5 maintenu(s), 10 requalifié(s), 0 réfuté(s) sur 15.
- **Après contre-vérification** : 3 critique, 3 majeur, 9 mineur (écartés et réfutés hors compte).
- **Déjà connus** : 2.
- **Durée** : 12 min 26 s.
