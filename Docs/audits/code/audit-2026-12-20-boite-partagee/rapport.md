<!-- audit-code {"perimetre": "boite-partagee", "date": "2026-12-20", "campagne": "audit-2026-12-20-boite-partagee", "shas": {"api-mail": "e31d4d17a0d45969d6ae549c53856b6ba12bfaf5"}, "statut": "final"} -->
# Campagne audit-2026-12-20-boite-partagee — boite-partagee

## Synthèse

La revue a suivi le rattachement, la sélection, la réauthentification, les réglages et la fermeture d’une boîte jusqu’au journal d’audit. Le registre partage une base par adresse normalisée et la saisie libre reste limitée à la délégation. Les écarts les plus graves concernent le maintien du rôle de titulaire sur une adresse devenue organisationnelle et la perte d’une trace après une double panne. Les commandes lancées depuis `Api/Mail` font apparaître 12 échecs sur les 12 tests ajoutés, tandis que les 679 tests existants sélectionnés passent. Un treizième constat reste plausible, faute de pouvoir observer une synchronisation IMAP réelle après un refus manuel.

## Findings

### CODE-057 — Une adresse devenue organisationnelle conserve son titulaire

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:459`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            if (tenant.Role is not (MailboxRole.Holder or MailboxRole.Member)
                || profile.Mailboxes.Any(m => m.Address == tenant.MailboxAddress))
            {
                return tenant.Role;
            }
```

**Cause** : Après une sonde réussie, la réauthentification vérifie seulement que l’adresse figure encore dans le profil. Le type publié n’entre pas dans la décision. Au rattachement initial, `MailboxQualification.cs:60` réserve pourtant le rôle de titulaire aux adresses personnelles. La liste de l’Annuaire traite aussi le titulaire comme déjà rattaché.

**Effet pour le médecin** : Si l’Annuaire corrige le type d’une adresse, l’ancien titulaire garde les prérogatives d’une boîte personnelle. Le rôle conservé suffit à ouvrir la lecture hors ligne selon `MailboxAccessPolicy.cs:43-49`, sans nouveau verdict.

**Preuve** : Le test simule la correction de type pour la même adresse et répercute toute requalification demandée au registre. Il constate le rôle renvoyé par le service. La conséquence hors ligne découle de la politique du domaine.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceRoleTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceRoleTests.cs
index 48018387..b7251a1e 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceRoleTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceRoleTests.cs
@@ -403,0 +404,18 @@ public class MailboxManagementServiceRoleTests
+
+    [Fact]
+    public async Task CampagneBoite_ChangementDeType_RetireLeRoleTitulaire()
+    {
+        var compte = GivenAccount();
+        var boite = GivenAttachedMailbox(compte, MailboxRole.Holder);
+        GivenPublished(new DirectoryMailbox(Address, MailboxAddressType.Organizational));
+        var role = boite.Role;
+        _registry.RequalifyMailboxAsync(compte.Id, Address, Arg.Any<MailboxQualification>(), null, Ct)
+            .Returns(appel => boite with { Role = role = appel.Arg<MailboxQualification>().Role });
+        _registry.GetMailboxAsync(compte.Id, Address, Session, null, Ct)
+            .Returns(_ => new MailboxAttachment(boite with { Role = role }, default));
+
+        var resultat = await Sut.ReauthenticateAsync(Subject, boite.Id, Session, PscToken, Ct);
+
+        Assert.Equal(ReauthenticateMailboxStatus.Reauthenticated, resultat.Status);
+        Assert.NotEqual(MailboxRoles.Holder, resultat.Mailbox!.Role);
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceRoleTests.CampagneBoite_ChangementDeType_RetireLeRoleTitulaire [694 ms]
  Error Message:
   Assert.NotEqual() Failure: Strings are equal
Expected: Not "Holder"
Actual:       "Holder"
```

**Prévention** : Vérifier après chaque réauthentification la cohérence du rôle avec le type publié, y compris quand seule la nature de l’adresse change.

**Contre-vérification** : maintenu — Au SHA, `RequalifyOnReauthenticationAsync` ne regarde que la présence de l'adresse dans le profil, jamais son type publié. Une adresse devenue organisationnelle garde le rôle de titulaire, qui ouvre l'accès sans verdict de l'opérateur (`MailboxAccessPolicy.Evaluate`, Holder → Open), et aucune voie ne corrige ce rôle, contrairement à la règle 14 qui le veut requalifié à chaque réauthentification.

### CODE-058 — Une double panne fait perdre la trace d’un réglage déjà accepté

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/AuditBackgroundService.cs:223`
- **Gravité** : critique
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        if (parked)
        {
            AuditMetrics.TracesSpilled.Add(1);
            backlog.RecordSpilled();
            return;
        }

        AuditMetrics.TracesDropped.Add(1);
        logger.LogCritical(
            "[Audit] Trace {ActionType} could not be persisted after "
            + "{Attempts} attempt(s) and could not be parked — it is LOST. The audit "
            + "trail is no longer exhaustive (PGSSI-S).",
            trace.ActionType, trace.TransportAttempts);
```

**Cause** : Une écriture dans le canal suffit à faire revenir `AuditService.Enqueue` avec succès (lignes 171 à 174). Si le journal commun échoue ensuite, le consommateur tente le tampon Redis. Quand ce dernier répond faux, il incrémente le compteur de pertes et termine sans garder la trace. La quarantaine de task-472 traite les rejets de contenu, pas cette panne de stockage.

**Effet pour le médecin** : Le médecin reçoit ses seuils modifiés. Le journal perd définitivement la preuve de ce changement et de son auteur. Seule une alerte technique signale la perte.

**Preuve** : Le service de réglage rend le succès avant le démarrage du consommateur réel. Le dépôt des seuils est simulé, le puits d’audit expire et le tampon refuse la trace. Le test détecte la déclaration de perte. CODE-007 concernait le renvoi d’un courrier en cas de saturation.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Audit/AuditBackgroundServiceFallbackTests.cs b/tests/mss.mail.application.tests/Services/Audit/AuditBackgroundServiceFallbackTests.cs
index 0870a6cc..54762dc7 100644
--- a/tests/mss.mail.application.tests/Services/Audit/AuditBackgroundServiceFallbackTests.cs
+++ b/tests/mss.mail.application.tests/Services/Audit/AuditBackgroundServiceFallbackTests.cs
@@ -257,0 +258,24 @@ public class AuditBackgroundServiceFallbackTests
+
+    [Fact]
+    public async Task CampagneBoite_ActeAccepte_DoublePanne_NePerdPasLaTrace()
+    {
+        var (h, service) = Create(channelCapacity: 2);
+        SinkThrows(h, new TimeoutException());
+        h.Spill.ForceSpillAsync(Arg.Any<MssAuditTrace>(), Arg.Any<CancellationToken>()).Returns(false);
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", MailboxId = Guid.NewGuid() };
+        var audit = new AuditService(contexte, new Microsoft.AspNetCore.Http.HttpContextAccessor(),
+            h.Channel, h.Spill, Substitute.For<ILogger<AuditService>>());
+        var depot = Substitute.For<IMailboxAgingThresholdsRepository>();
+        depot.ReplaceAsync(Arg.Any<HealthPlatform.Dtos.Mss.MailboxAgingThresholdsDto>(), Arg.Any<CancellationToken>())
+            .Returns(new HealthPlatform.Dtos.Mss.MailboxAgingThresholdsDto());
+        var seuils = new mss.mail.application.Services.Mailboxes.MailboxAgingThresholdsService(
+            depot, audit, contexte);
+        var demande = new HealthPlatform.Dtos.Mss.MailboxAgingThresholdsDto();
+        Assert.Same(demande, await seuils.SetAsync(demande, TestContext.Current.CancellationToken));
+
+        await RunAsync(h, service);
+
+        await h.Spill.Received().ForceSpillAsync(Arg.Any<MssAuditTrace>(), Arg.Any<CancellationToken>());
+        Assert.False(h.Logger.Records.Any(r => r.Level == LogLevel.Critical && r.Message.Contains("LOST")),
+            "La modification a réussi mais le journal déclare sa trace perdue.");
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Audit.AuditBackgroundServiceFallbackTests.CampagneBoite_ActeAccepte_DoublePanne_NePerdPasLaTrace [949 ms]
  Error Message:
   La modification a réussi mais le journal déclare sa trace perdue.
```

**Prévention** : Vérifier qu’après une double panne chaque acte accepté reste récupérable et apparaît une seule fois après reprise.

**Contre-vérification** : maintenu — Côté consommateur, un échec transitoire du puits renvoie le lot à `ForceSpillAsync` sans nouvel essai en mémoire : si Redis est injoignable, la trace d'un acte déjà accepté est perdue, alors que `AuditService.Park` garde en mémoire la trace que Redis refuse. Le test est réaliste (délai dépassé du puits, retour faux de `ForceSpillAsync`, comme le vrai magasin quand Redis est injoignable).

### CODE-059 — Un refus de réauthentification risque de laisser la synchronisation en cours

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:431`
- **Gravité** : critique
- **Verdict** : plausible
- **Déjà connu** : non

**Extrait** :

```csharp
        if (!probe.IsSuccess)
        {
            _logger.LogInformation("[Mailboxes] Ré-authentification refusée par l'opérateur. Code={Code}", code);
            return new ReauthenticateMailboxResult(ReauthenticateMailboxStatus.ProbeFailed, mailbox, code);
        }
```

**Cause** : La nouvelle sonde enregistre l’échec puis trace le résultat et revient (lignes 417 à 435). Le chemin de suspension de `MailboxAccessGate.cs:201-204` retire aussi le verdict et arrête la synchronisation de la personne. La réauthentification manuelle ne l’appelle pas. `BackgroundSyncService.cs:513-537` traite les lots avec le jeton d’annulation de la tâche. `BackgroundImapService.cs:371-421` peut réutiliser une connexion déjà authentifiée.

**Effet pour le médecin** : Après un refus explicite, les nouvelles sélections échouent, mais une synchronisation déjà lancée pourrait encore alimenter la boîte sous l’identité de cette personne. Il manque un essai avec un opérateur qui refuse la nouvelle sonde tout en maintenant la connexion précédente pour établir si un lot aboutit.

**Prévention** : Contrôler la fin des travaux et des connexions de la personne à chaque refus explicite, en préservant la synchronisation d’un autre membre.

**Contre-vérification** : requalifié (gravité critique → majeur) — La déduction tient : un refus en réauthentification passe la boîte en `AuthFailing` sans retirer le verdict ni appeler `StopSyncStartedByAsync`, et la connexion de fond réutilisée ne revérifie ni l'état ni le verdict. L'exposition reste limitée : la sélection refuse déjà la boîte à cette personne, et la synchronisation n'écrit que dans la base commune de la boîte, comme acte système.

### CODE-060 — Le changement de boîte par défaut apparaît dans le journal d’une autre boîte

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:496`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        _audit.Trace(AuditActionType.MailboxDefaultChanged, t =>
        {
            // task-312 — le tenant dont le defaut change, pas celui qui est ouvert.
            t.TenantId = updated.Id;
            t.Success = true;
            t.FromAddress = updated.MailboxAddress;
        });
```

**Cause** : Le service fixe le rattachement et le champ `FromAddress` de la cible. `AuditService.cs:121-140` complète l’identifiant de boîte, l’adresse de boîte et le rôle depuis la boîte ouverte. Ces champs passent tels quels au journal commun (`AuditBackgroundService.cs:437-443`). La politique de lecture filtre sur l’identifiant de boîte (`20261029130000_AddAuditActor.cs:74`). Le même écart existe au rattachement, au détachement et à la réauthentification. C’est un chemin résiduel de CODE-006 après task-472.

**Effet pour le médecin** : Une personne titulaire de A et délégataire de B choisit B par défaut depuis A. La trace désigne A et indique « titulaire ». Les lecteurs du journal de A peuvent ainsi voir une opération visant B, dont le journal ne la retrouve pas.

**Preuve** : Le test exécute la gestion du défaut et le service d’audit réel. Le rattachement est correct. Les deux comparaisons de boîte échouent et le rôle est celui de A. La lecture SQL est déduite du filtre, sans exécution PostgreSQL.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceCoverageTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceCoverageTests.cs
index 700410d6..c1356c33 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceCoverageTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceCoverageTests.cs
@@ -234,0 +235,26 @@ public class MailboxManagementServiceCoverageTests
+
+    [Fact]
+    public async Task CampagneBoite_Defaut_TraceLaBoiteViseeEtSonRole()
+    {
+        var compte = GivenAccount();
+        var cible = Tenant(compte.Id) with { MailboxId = Guid.NewGuid(), Role = MailboxRole.Delegate };
+        _registry.SetDefaultMailboxAsync(compte.Id, cible.Id, null, Ct).Returns(cible);
+        var contexte = new UserContextInfo
+        {
+            Email = "dr.exemple@exemple.test", MailboxId = Guid.NewGuid(),
+            TenantId = Guid.NewGuid(), MailboxRole = MailboxRole.Holder,
+            AuthenticationSubject = Subject, SessionPscIdentity = Session
+        };
+        var flux = System.Threading.Channels.Channel.CreateUnbounded<MssAuditTrace>();
+        var audit = new mss.mail.application.Services.Implementation.AuditService(
+            contexte, new Microsoft.AspNetCore.Http.HttpContextAccessor(), flux,
+            Substitute.For<IAuditSpillStore>(), NullLogger<mss.mail.application.Services.Implementation.AuditService>.Instance);
+        var service = new MailboxManagementService(_registry, _onboarding, _directory,
+            audit, TimeProvider.System, NullLogger<MailboxManagementService>.Instance);
+
+        Assert.True(await service.SetDefaultAsync(Subject, cible.Id, Ct));
+        Assert.True(flux.Reader.TryRead(out var trace));
+        Assert.Equal(cible.Id, trace.TenantId);
+        Assert.Equal((true, true, "Delegate"),
+            (trace.MailboxId == cible.MailboxId, trace.MailboxAddress == cible.MailboxAddress, trace.ActorRole));
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceCoverageTests.CampagneBoite_Defaut_TraceLaBoiteViseeEtSonRole [719 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (True, True, "Delegate")
Actual:   Tuple (False, False, "Holder")
```

**Prévention** : Comparer sur la trace finale le rattachement, la boîte, l’adresse et le rôle à la cible de l’acte, avec deux rôles distincts et aussi sans boîte ouverte.

**Contre-vérification** : maintenu — `SetDefaultAsync` ne pose que `TenantId` et `FromAddress` ; `Impute` complète `MailboxId` et `MailboxAddress` depuis la boîte ouverte, et `ActorRole` vient du contexte posé par le middleware même sur les routes `[MailboxNotRequired]`. La politique de lecture filtrant sur `mailbox_id`, la trace part dans le journal de la boîte ouverte, avec son rôle.

### CODE-061 — La lecture hors ligne du titulaire disparaît du journal

- **Dépôt** : api-mail
- **Site** : `src/Api/Controllers/V1/MailController.cs:1129`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            else
            {
                await pendingActionService.QueueActionAsync(PendingActionTypes.MarkRead, decodedFolderName, emailid);
                logger.LogInformation("[UpdateReadStatus] 📥 Queued MarkRead action for offline sync");
            }
            return Ok(new { queued = !connectionModeService.IsOnlineMode });
```

**Cause** : Le GET de contenu est exempté au motif que le passage à « lu » porte la trace (`MailController.cs:754-775`). Hors ligne, le PUT correspondant met seulement l’ordre en file. Le rejeu propage directement le drapeau (`PendingActionService.cs:249-259`) sans passer par `EmailFlagService.cs:85`, qui écrit la trace. La marque `TracedInCode` ne déclenche aucun filtre d’audit. Ce parcours subsiste après task-472, au-delà de la correction de CODE-006.

**Effet pour le médecin** : Même quand le titulaire consulte le contenu puis le marque comme lu, le journal ne permet pas de retrouver cette consultation, son auteur et son instant.

**Preuve** : Deux requêtes HTTP traversent MVC sur les routes de production, avec contexte de titulaire hors ligne, contenu vide en cache et dépôt de file simulés. Les deux réponses sont 200 et le service réel met le message en file. Le collecteur ne reçoit aucune lecture.

```diff
diff --git a/tests/mss.mail.api.tests/EndToEnd/LectureBoiteTests.cs b/tests/mss.mail.api.tests/EndToEnd/LectureBoiteTests.cs
new file mode 100644
index 00000000..de6ebdfb
--- /dev/null
+++ b/tests/mss.mail.api.tests/EndToEnd/LectureBoiteTests.cs
@@ -0,0 +1,79 @@
+using System.Net;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Hosting;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests.EndToEnd;
+
+public class LectureBoiteTests
+{
+    [Fact]
+    public async Task CampagneBoite_LectureHorsLigne_TraceLeTitulaire()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var audit = Substitute.For<IAuditService>();
+        var file = Substitute.For<IPendingActionRepository>();
+        var cache = Substitute.For<IResilientCacheService>();
+        cache.GetAsync<MailContentDto>(Arg.Any<string>(), Arg.Any<CancellationToken>()).Returns(new MailContentDto());
+        using var hote = new HostBuilder().ConfigureWebHost(web => web.UseTestServer()
+            .ConfigureServices(s =>
+            {
+                s.AddControllers().AddApplicationPart(typeof(Marker).Assembly);
+                s.AddApiVersioning(o => o.ApiVersionReader = new UrlSegmentApiVersionReader()).AddMvc();
+                s.AddMssProblemDetails();
+                s.AddExceptionHandler<GlobalExceptionHandler>();
+                s.AddSingleton(new UserContextInfo
+                {
+                    Email = "dr.exemple@exemple.test", MailboxRole = MailboxRole.Holder,
+                    AuthenticationSubject = Guid.NewGuid().ToString(), MailboxId = Guid.NewGuid(), IsOnlineMode = false
+                });
+                s.AddSingleton(audit).AddSingleton(file).AddSingleton(cache);
+                s.AddSingleton<IPendingActionService, PendingActionService>();
+                s.AddSingleton<ModelStateLogger>().AddSingleton<ServiceImplementation>();
+                s.AddSingleton<OnlineMailDataProvider>().AddSingleton<OfflineMailDataProvider>();
+                s.AddSingleton<MailDataProviderFactory>();
+                s.AddSingleton(Substitute.For<IFolderPathGuard>());
+                s.AddSingleton(Substitute.For<IFolderRepository>());
+                s.AddSingleton(Substitute.For<IMailRepository>());
+                s.AddSingleton(Substitute.For<ISmtpService>());
+                s.AddSingleton(Substitute.For<IImapService>());
+                s.AddSingleton(Substitute.For<IEmailFlagService>());
+                s.AddSingleton(Substitute.For<IEmailSummaryService>());
+                s.AddSingleton(Substitute.For<IFeatureFlagService>());
+                s.AddSingleton(Substitute.For<IConnectionModeService>());
+                s.AddSingleton(Substitute.For<IMdnService>());
+                s.AddSingleton(Substitute.For<IImapFolderService>());
+                s.AddSingleton(Substitute.For<IDraftCacheRepository>());
+                s.AddSingleton(Substitute.For<IMailCancellationService>());
+            })
+            .Configure(app =>
+            {
+                app.UseRouting();
+                app.UseExceptionHandler();
+                app.UseEndpoints(e => e.MapControllers());
+            })).Start();
+        using var client = hote.GetTestClient();
+        const string chemin = "/api/v1/mail/folders/INBOX/emails/";
+        using var lecture = await client.GetAsync(chemin + "content/7", ct);
+        Assert.Equal(HttpStatusCode.OK, lecture.StatusCode);
+        using var statut = await client.PutAsync(chemin + "7/status/read", null, ct);
+        Assert.Equal(HttpStatusCode.OK, statut.StatusCode);
+        await file.Received().AddAsync(Arg.Is<PendingAction>(a => a.MailUid == 7));
+        audit.Received().Trace(AuditActionType.MailRead, Arg.Any<Action<MssAuditTrace>>());
+    }
+}
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.api.tests.EndToEnd.LectureBoiteTests.CampagneBoite_LectureHorsLigne_TraceLeTitulaire [1 s]
  Error Message:
   NSubstitute.Exceptions.ReceivedCallsException : Expected to receive a call matching:
	Trace(MailRead, any Action<MssAuditTrace>)
Actually received no matching calls.
```

**Prévention** : Tester la consultation avec et sans cache, en ligne et hors ligne. Contrôler la présence d’une trace au moment de la lecture, indépendamment du rejeu.

**Contre-vérification** : maintenu — Hors ligne, `UpdateReadStatusAsync` met seulement l'action en file ; le rejeu passe par `FlagPropagationService`, qui ne trace rien, et la seule trace `MailRead` est dans `EmailFlagService`, appelé uniquement en ligne. Le GET de contenu est exempté au motif de cette trace : la lecture hors ligne du titulaire n'apparaît jamais au journal.

### CODE-062 — Après détachement, la déconnexion perd l’adresse à fermer

- **Dépôt** : api-mail
- **Site** : `src/Api/Middleware/UserContextEnricherMiddleware.cs:621`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        if (!mailboxRequired && selection.Outcome is MailboxSelectionOutcome.MailboxRequired
                or MailboxSelectionOutcome.NotAttached
                or MailboxSelectionOutcome.NotCompatible
                or MailboxSelectionOutcome.AccessRefusedByOperator
                or MailboxSelectionOutcome.PscSessionRequired
                or MailboxSelectionOutcome.AccessUnverified)
        {
            return false;
        }
```

**Cause** : `MailboxManagementService.cs:341-356` détache et trace, sans envoyer d’ordre de fermeture. Si la déconnexion suit avec la même boîte, la sélection la trouve détachée et incompatible. La route facultative continue avec l’adresse vide initialisée ligne 431. `SyncController.cs:161-191` transmet cette valeur au nettoyage, à l’arrêt ciblé, à la trace de fermeture et à la libération de session. `SessionMailboxGuard.cs:161-166` ignore une adresse vide.

**Effet pour le médecin** : Le médecin reçoit une confirmation de fermeture alors que l’ordre ne cible plus l’ancienne boîte. Une liaison par boîte peut subsister et empêcher la trace d’une nouvelle ouverture lors du rattachement suivant.

**Preuve** : Le registre simulé rend la ligne détachée. Le test enchaîne le service de détachement, la sélection réelle, le middleware et le contrôleur de déconnexion. Il observe l’adresse vide de l’ordre envoyé au gestionnaire. Il ne mesure pas la durée de vie d’une connexion IMAP ni celle d’une clé Redis.

```diff
diff --git a/tests/mss.mail.api.tests/Middleware/UserContextEnricherMiddlewareTests.cs b/tests/mss.mail.api.tests/Middleware/UserContextEnricherMiddlewareTests.cs
index 35991fb8..6fda7f42 100644
--- a/tests/mss.mail.api.tests/Middleware/UserContextEnricherMiddlewareTests.cs
+++ b/tests/mss.mail.api.tests/Middleware/UserContextEnricherMiddlewareTests.cs
@@ -619,0 +620,39 @@ public class UserContextEnricherMiddlewareTests
+
+    [Fact]
+    public async Task CampagneBoite_ApresDetachement_LaFermetureCibleEncoreLaBoite()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const string adresse = "dr.exemple@exemple.test";
+        var http = BuildAuthenticatedContext(null, new Endpoint(_ => Task.CompletedTask,
+            new EndpointMetadataCollection(new MailboxNotRequiredAttribute()), "logout"));
+        http.Request.Headers["Client-Email"] = adresse;
+        var sujet = UserContextEnricherMiddleware.ReadAuthenticationSubject(http.User)!;
+        var compte = new RegistryAccount(Guid.NewGuid(), sujet, null, null, null, null, DateTimeOffset.UtcNow);
+        var boite = new RegistryTenant(Guid.NewGuid(), compte.Id, adresse, UserContextInfo.ProposeDatabaseName(adresse),
+            false, TenantState.Detached, null, null, DateTimeOffset.UtcNow, DateTimeOffset.UtcNow, null);
+        var registre = Substitute.For<mss.mail.application.Services.Repository.TenantDb.ITenantRegistryClient>();
+        registre.GetAccountAsync(sujet, Arg.Any<string?>(), Arg.Any<CancellationToken>()).Returns(compte);
+        registre.DetachMailboxAsync(compte.Id, boite.Id, null, ct).Returns(boite);
+        registre.GetMailboxAsync(compte.Id, adresse, null, Arg.Any<string?>(), Arg.Any<CancellationToken>())
+            .Returns(new MailboxAttachment(boite, MailboxCompatibility.Evaluate(compte, boite, null)));
+        var audit = Substitute.For<IAuditService>();
+        var gestion = new MailboxManagementService(registre, Substitute.For<IMssAccountOnboardingService>(),
+            Substitute.For<IAnnuaireSanteService>(), audit, TimeProvider.System, NullLogger<MailboxManagementService>.Instance);
+        Assert.True(await gestion.DetachAsync(sujet, boite.Id, ct));
+
+        var contexte = new UserContextInfo();
+        var synchro = Substitute.For<IBackgroundSyncManager>();
+        var garde = Substitute.For<ISessionMailboxGuard>();
+        var controleur = new mss.mail.api.Controllers.V1.SyncController(
+            NullLogger<mss.mail.api.Controllers.V1.SyncController>.Instance, synchro,
+            new mss.mail.api.Helpers.ModelStateLogger(NullLogger<mss.mail.api.Helpers.ModelStateLogger>.Instance),
+            contexte, audit);
+        var middleware = new UserContextEnricherMiddleware(async _ =>
+            Assert.IsType<Microsoft.AspNetCore.Mvc.OkObjectResult>(await controleur.LogoutCleanupAsync(garde, ct)),
+            TestServerCnx);
+        var selection = new MailboxSelectionService(registre, Substitute.For<IMailboxAccessGate>());
+        await InvokeAsync(middleware, http, selection, contexte);
+
+        var ordre = Assert.Single(synchro.ReceivedCalls(), c => c.GetMethodInfo().Name == nameof(synchro.StopSyncOnLogoutAsync));
+        Assert.Equal(adresse, ordre.GetArguments()[0]);
+    }
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.api.tests.Middleware.UserContextEnricherMiddlewareTests.CampagneBoite_ApresDetachement_LaFermetureCibleEncoreLaBoite [456 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: dr.exemple@exemple.test
Actual:
```

**Prévention** : Vérifier la fermeture ciblée au moment du détachement, y compris pour la dernière boîte, puis la nouvelle ouverture dans la même session. Tirer la cible du rattachement validé par le registre.

**Contre-vérification** : maintenu — En production, `GetMailboxAsync` rend aussi la ligne détachée : la sélection donne `NotCompatible` et la route facultative continue avec l'adresse vide (ligne 431), que `LogoutCleanupAsync` transmet au nettoyage, à l'arrêt ciblé, à la trace de fermeture et à `ReleaseAsync`. Le front garde l'en-tête de la dernière boîte et `DetachAsync` ne lance aucune fermeture : le mock du test est fidèle.

### CODE-063 — Une date de suivi refusée est enregistrée et laisse le cache inchangé

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxTrackingService.cs:61`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var previous = await repository.GetTrackingStartAsync(cancellationToken);
        await repository.SetTrackingStartAsync(requested, cancellationToken);

        audit.Trace(AuditActionType.MailboxTrackingStartChanged, t =>
        {
            t.Success = true;
            t.FromAddress = userContext.Email;
            t.ServerRequest = $"PUT tracking-start {Format(previous)} -> {Format(requested)}";
            t.ServerResponse = "OK tracking start changed";
        });

        await EvictReclassifiedContentAsync(previous, requested, cancellationToken);
        return ToDto(requested);
```

**Cause** : Le dépôt écrit la date immédiatement (`MailboxTrackingRepository.cs:24-39`). Quand le canal et le tampon saturent, `AuditService.cs:203-212` met la trace en attente puis lève une exception. La suppression des contenus reclassés est placée après cet appel. Une répétition avec la même date ne la rattrape pas, car les dates égales interrompent le traitement ligne 82.

**Effet pour le médecin** : Le médecin reçoit une erreur alors que le réglage de la boîte a changé pour toute l’équipe. Un contenu déjà en cache peut encore indiquer l’ancien état de suivi.

**Preuve** : Le dépôt annonce un contenu à reclasser. Le test injecte l’exception de saturation à l’appel d’audit, vérifie que l’écriture a eu lieu et constate l’absence de suppression dans le cache simulé.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxTrackingServiceTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxTrackingServiceTests.cs
index a77376d1..7131dd5d 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxTrackingServiceTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxTrackingServiceTests.cs
@@ -182,0 +183,17 @@ public class MailboxTrackingServiceTests
+
+    [Fact]
+    public async Task CampagneBoite_SaturationApresEcriture_NeLaissePasLeCachePerime()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var date = Now.AddDays(-1);
+        _repository.GetReclassifiedBiologyMailLocationsAsync(Previous, date, ct).Returns([("INBOX", 12u)]);
+        _audit.When(a => a.Trace(Arg.Any<AuditActionType>(), Arg.Any<Action<MssAuditTrace>>()))
+            .Do(_ => throw new UnavailableException("Journal saturé"));
+
+        var erreur = await Record.ExceptionAsync(() => _service.SetAsync(date, ct));
+
+        await _repository.Received().SetTrackingStartAsync(date, ct);
+        if (erreur != null) Assert.IsType<UnavailableException>(erreur);
+        Assert.True(_cache.ReceivedCalls().Any(c => c.GetMethodInfo().Name == nameof(_cache.RemoveAsync)),
+            "La date est écrite et le contenu reclassé reste en cache.");
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxTrackingServiceTests.CampagneBoite_SaturationApresEcriture_NeLaissePasLeCachePerime [692 ms]
  Error Message:
   La date est écrite et le contenu reclassé reste en cache.
```

**Prévention** : Tester ensemble l’état enregistré, la réponse et la relecture depuis le cache après saturation puis répétition de la même demande.

**Contre-vérification** : requalifié (gravité majeur → mineur) — Le mécanisme est exact : la date est écrite, puis `Trace` lève une `UnavailableException` après avoir mis la trace de côté, et l'éviction du cache ne s'exécute pas. Les conséquences restent limitées : il faut une saturation complète du journal, la trace n'est pas perdue, et le contenu périmé expire au plus tard en 15 minutes (`CacheDurations.Default`), délai sur lequel le service compte déjà.

### CODE-064 — Une panne de l’opérateur suspend une boîte jusque-là active

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:407`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var probe = await _onboarding.TestImapConnectionAsync(tenant.MailboxAddress, pscToken, cancellationToken);
        var code = probe.IsSuccess ? null : probe.Errors.FirstOrDefault() ?? MssImapTestErrorCodes.AuthFailed;

        await _registry.MarkAuthenticationOutcomeAsync(
            account.Id, tenant.MailboxAddress, probe.IsSuccess, _clock.GetUtcNow(), cancellationToken: cancellationToken);
```

**Cause** : La réauthentification manuelle accepte toute boîte encore rattachée. Elle transforme tout échec en résultat d’authentification négatif, y compris `HostUnreachable`. Le registre écrit alors `AuthFailing` (`PostgresTenantRegistryClient.cs:767-776`). La sonde de renouvellement distingue pourtant un opérateur injoignable d’un refus (`OperatorAccessProbe.cs:71-73`).

**Effet pour le médecin** : Une panne réseau suffit à bloquer la boîte personnelle du titulaire, même pour la lecture locale. Le retour du réseau ne réactive pas à lui seul une boîte que la sélection rejette avant toute sonde.

**Preuve** : Le test part d’une boîte personnelle active et simule une indisponibilité. Il utilise le vrai client du registre avec le fournisseur EF en mémoire, puis relit la ligne. L’état persistant a changé malgré l’absence de refus explicite.

```diff
diff --git a/tests/mss.mail.infrastructure.tests/TenantRegistry/PostgresTenantRegistryClientTests.cs b/tests/mss.mail.infrastructure.tests/TenantRegistry/PostgresTenantRegistryClientTests.cs
index b9a28e4f..23491a65 100644
--- a/tests/mss.mail.infrastructure.tests/TenantRegistry/PostgresTenantRegistryClientTests.cs
+++ b/tests/mss.mail.infrastructure.tests/TenantRegistry/PostgresTenantRegistryClientTests.cs
@@ -0,0 +1,3 @@
+using NSubstitute;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
@@ -706,0 +710,22 @@ public sealed class PostgresTenantRegistryClientTests
+
+    [Fact]
+    public async Task CampagneBoite_OperateurInjoignable_NeSuspendPasLaBoiteActive()
+    {
+        await using var h = Harness.Create();
+        const string adresse = "dr.exemple@exemple.test";
+        var compte = await h.Client.EnsureAccountAsync(SubjectA, cancellationToken: Ct);
+        var personne = new PscIdentity(Guid.NewGuid().ToString(), Guid.NewGuid().ToString("N")[..10]);
+        var boite = await h.Client.AttachMailboxAsync(compte.Id, adresse, UserContextInfo.ProposeDatabaseName(adresse),
+            personne, MailboxQualification.FromDirectory(MailboxAddressType.Personal), cancellationToken: Ct);
+        var sonde = Substitute.For<IMssAccountOnboardingService>();
+        sonde.TestImapConnectionAsync(adresse, Arg.Any<string?>(), Ct)
+            .Returns(Ardalis.Result.Result.Error(HealthPlatform.Dtos.Mss.MssImapTestErrorCodes.HostUnreachable));
+        var service = new MailboxManagementService(h.Client, sonde, Substitute.For<IAnnuaireSanteService>(),
+            Substitute.For<IAuditService>(), TimeProvider.System, NullLogger<MailboxManagementService>.Instance);
+
+        var resultat = await service.ReauthenticateAsync(SubjectA, boite.Id, personne, string.Empty, Ct);
+
+        Assert.Equal(ReauthenticateMailboxStatus.ProbeFailed, resultat.Status);
+        var apres = await h.Client.GetMailboxAsync(compte.Id, adresse, null, cancellationToken: Ct);
+        Assert.Equal(TenantState.Active, apres!.Tenant.State);
+    }
```

Commande : `dotnet build tests/mss.mail.infrastructure.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.infrastructure.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.infrastructure.tests.TenantRegistry.PostgresTenantRegistryClientTests.CampagneBoite_OperateurInjoignable_NeSuspendPasLaBoiteActive [1 s]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Active
Actual:   AuthFailing
```

**Prévention** : Distinguer refus explicite et absence de réponse dans les deux parcours de sonde. Tester séparément la boîte déjà suspendue et la boîte active, sans accorder de nouveau verdict en cas de panne.

**Contre-vérification** : requalifié (gravité majeur → mineur) — Le défaut est réel : à la réauthentification, `HostUnreachable` fait passer la boîte en `AuthFailing` alors que la garde ne suspend pas sur `Unreachable`, et le test le prouve avec le vrai registre. Mais les clients ne proposent la réauthentification que sur une boîte déjà `AuthFailing` ; atteindre une boîte active suppose un appel direct à l'API, et une nouvelle réauthentification, réseau revenu, rétablit la boîte.

### CODE-065 — Le refus de rattachement par l’opérateur manque dans le journal

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:141`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
            _logger.LogInformation(
                "[Mailboxes] Sonde refusée par l'opérateur — aucun rattachement. Code={Code}", code);

            return new AttachMailboxResult(AttachMailboxStatus.ProbeFailed, null, code);
        }
```

**Cause** : Au rattachement, la branche d’échec de la sonde écrit un message technique puis retourne directement. Elle omet le passage par `Refused` (lignes 323 à 328), qui émet la trace réglementaire d’une tentative refusée. Le contrôleur porte seulement la marque `TracedInCode` (`AccountController.cs:126`).

**Effet pour le médecin** : La tentative refusée par l’opérateur est absente de l’historique des actes. Le médecin ne retrouve ni l’auteur ni le motif de cette tentative dans le journal.

**Preuve** : Le test vérifie d’abord le retour de la sonde refusée, puis l’absence d’appel à l’audit dans ce parcours. Les refus d’identité ou de rôle suivent une autre branche.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
index 7184b484..946a64a8 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
@@ -84,0 +85,11 @@ public class MailboxManagementServiceTests
+    [Fact]
+    public async Task CampagneBoite_RefusOperateur_TraceLeRattachementRefuse()
+    {
+        GivenAccount(anchored: true);
+        GivenProbe(false, MssImapTestErrorCodes.AuthFailed);
+        var resultat = await Sut.AttachAsync(Subject, Address, Session, PscToken, Ct);
+
+        Assert.Equal(AttachMailboxStatus.ProbeFailed, resultat.Status);
+        _audit.Received().Trace(AuditActionType.MailboxAttached, Arg.Any<Action<MssAuditTrace>>());
+    }
+
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceTests.CampagneBoite_RefusOperateur_TraceLeRattachementRefuse [36 ms]
  Error Message:
   NSubstitute.Exceptions.ReceivedCallsException : Expected to receive a call matching:
	Trace(MailboxAttached, any Action<MssAuditTrace>)
Actually received no matching calls.
```

**Prévention** : Pour chaque type de refus, compter exactement une trace d’échec avec la personne et le code du refus, sans créer de rattachement.

**Contre-vérification** : requalifié (gravité majeur → mineur) — L'absence de trace sur un refus de la sonde au rattachement est exacte et le test la constate sans artefact. Le contrat de task-171 ne vise toutefois que les refus d'identité et de session, bien tracés ; la tentative refusée ne crée aucun rattachement et n'ouvre aucune base : c'est une lacune de traçabilité secondaire.

### CODE-066 — Une panne du tampon d’audit inscrit l’adresse de la boîte dans les journaux techniques

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Implementation/RedisAuditSpillStore.cs:105`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        catch (Exception ex)
        {
            logger.LogWarning(ex, "[Audit] Spill buffer unreachable for a forced spill " +
                "of trace {ActionType} for {UserId}.", trace.ActionType, trace.UserId);
            return false;
        }
```

**Cause** : `AuditService.cs:90` affecte l’adresse courante à `UserId`. Le tampon transmet ce champ en clair au journal technique avec le type d’acte. Le même champ figure dans les avertissements de saturation et de mise en tampon forcée. CODE-005 a donné lieu au masquage des clés de messagerie par task-471. Le champ transmis ici par le tampon reste en clair.

**Effet pour le médecin** : L’adresse professionnelle et le type d’acte deviennent lisibles dans les journaux d’exploitation. Le test établit la présence de l’adresse, sans mettre en évidence de contenu clinique.

**Preuve** : Le test fait échouer le client Redis simulé et examine le message effectivement formaté par le composant de production. Il utilise uniquement l’adresse réservée à l’exemple.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Audit/RedisAuditSpillStoreCoverageTests.cs b/tests/mss.mail.application.tests/Services/Audit/RedisAuditSpillStoreCoverageTests.cs
index db962298..b075f006 100644
--- a/tests/mss.mail.application.tests/Services/Audit/RedisAuditSpillStoreCoverageTests.cs
+++ b/tests/mss.mail.application.tests/Services/Audit/RedisAuditSpillStoreCoverageTests.cs
@@ -120,0 +121,9 @@ public class RedisAuditSpillStoreCoverageTests
+
+    [Fact]
+    public async Task CampagneBoite_TamponEnPanne_MasqueLaBoiteDansLesLogs()
+    {
+        RedisDown();
+        const string adresse = "dr.exemple@exemple.test";
+        Assert.False(await Store().ForceSpillAsync(Trace(adresse), TestContext.Current.CancellationToken));
+        Assert.DoesNotContain(adresse, Assert.Single(_logger.Lines).Message, StringComparison.Ordinal);
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Audit.RedisAuditSpillStoreCoverageTests.CampagneBoite_TamponEnPanne_MasqueLaBoiteDansLesLogs [730 ms]
  Error Message:
   Assert.DoesNotContain() Failure: Sub-string found
                                     ↓ (pos 74)
String: ···"ll of trace MailRead for dr.exemple@exemple.test. "···
Found:  "dr.exemple@exemple.test"
```

**Prévention** : Tester le texte et les propriétés structurées des avertissements de débordement avec la même exigence de pseudonymisation que les journaux de synchronisation.

**Contre-vérification** : maintenu — `AuditService.cs:90` remplit `UserId` avec l'adresse de l'utilisateur, et les trois avertissements de `RedisAuditSpillStore` l'écrivent en clair, alors que le reste du code passe par `MailboxPseudonym` (task-175). Le test examine le message réellement formaté par le composant de production ; le chemin est dégradé et rare mais expose un identifiant professionnel direct, comme CODE-047.

### CODE-067 — La réauthentification confirme à tort la réactivation d’une boîte détachée entre-temps

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:427`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        var reread = await _registry.GetMailboxAsync(
            account.Id, tenant.MailboxAddress, sessionIdentity, cancellationToken: cancellationToken);
        var mailbox = reread is null ? null : ToDto(reread);

        if (!probe.IsSuccess)
        {
            _logger.LogInformation("[Mailboxes] Ré-authentification refusée par l'opérateur. Code={Code}", code);
            return new ReauthenticateMailboxResult(ReauthenticateMailboxStatus.ProbeFailed, mailbox, code);
        }

        return new ReauthenticateMailboxResult(ReauthenticateMailboxStatus.Reauthenticated, mailbox, null);
```

**Cause** : La liste initiale exclut les détachements. Pendant la sonde, un second écran peut détacher la boîte. Le registre préserve alors le détachement (`PostgresTenantRegistryClient.cs:761-765`) et sa relecture par adresse inclut la ligne détachée (lignes 410 à 425). Le service décide du succès d’après la sonde seule. Le contrôleur renvoie alors 200.

**Effet pour le médecin** : Un écran annonce une réactivation alors que l’autre a bien détaché la boîte. La sélection suivante échoue. Le test ne constate aucune réouverture de la boîte.

**Preuve** : Le double du registre présente une boîte en échec avant la sonde et une ligne détachée à la relecture. Le test impose cet ordre sans dépendre de la vitesse de deux requêtes réelles.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceReauthenticateTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceReauthenticateTests.cs
index 14495979..4cc2f107 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceReauthenticateTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceReauthenticateTests.cs
@@ -152,0 +153,15 @@ public class MailboxManagementServiceReauthenticateTests
+
+    [Fact]
+    public async Task CampagneBoite_DetachementPendantLaSonde_NeConfirmePasLaReactivation()
+    {
+        var compte = GivenAccount(Session);
+        var initiale = GivenAuthFailingMailbox(compte);
+        GivenProbe(true);
+        var retiree = initiale with { State = TenantState.Detached, DetachedAt = DateTimeOffset.UtcNow };
+        _registry.GetMailboxAsync(compte.Id, Address, Session, null, Ct)
+            .Returns(new MailboxAttachment(retiree, MailboxCompatibility.Evaluate(compte, retiree, Session)));
+
+        var resultat = await Sut.ReauthenticateAsync(Subject, initiale.Id, Session, PscToken, Ct);
+
+        Assert.Equal(ReauthenticateMailboxStatus.NotFound, resultat.Status);
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceReauthenticateTests.CampagneBoite_DetachementPendantLaSonde_NeConfirmePasLaReactivation [694 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: NotFound
Actual:   Reauthenticated
```

**Prévention** : Vérifier que la confirmation de réactivation correspond à une ligne toujours rattachée et active lors de la relecture finale.

**Contre-vérification** : requalifié (gravité majeur → mineur) — La séquence est exacte : le registre conserve le détachement, la relecture par adresse ne filtre pas l'état, et le service rend `Reauthenticated` d'après la seule sonde. L'effet se limite à un 200 dont le corps porte l'état détachée, dans une fenêtre de quelques secondes déclenchée par la même personne ; aucune boîte n'est rouverte et aucun accès n'est accordé.

### CODE-068 — Le refus de rattachement ne respecte pas le format d’erreur commun

- **Dépôt** : api-mail
- **Site** : `src/Api/Controllers/V1/AccountController.cs:188`
- **Gravité** : majeur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
                _ => BadRequest(new MssImapTestErrorResponse
                {
                    Code = result.ErrorCode ?? MssImapTestErrorCodes.AuthFailed,
                    Error = MapCodeToMessage(result.ErrorCode ?? MssImapTestErrorCodes.AuthFailed),
                }),
```

**Cause** : Après échec de la sonde, le POST de rattachement construit un objet spécifique et le renvoie par `BadRequest`. Aucune exception ne parvient au gestionnaire global. Les tests de contrôleur existants vérifient cet ancien objet sans vérifier le type de contenu HTTP. CODE-056 vise d’autres routes et un autre mécanisme de réponse.

**Effet pour le médecin** : Le logiciel du médecin reçoit un 400 en JSON ordinaire. Le traitement commun des erreurs ne retrouve ni le détail ni l’identifiant de trace attendus dans le corps du problème.

**Preuve** : Le serveur en mémoire exécute le routage versionné, la liaison du corps, le contrôleur, la configuration des problèmes et le gestionnaire global. Le contexte est fourni et la gestion du rattachement simule le refus. Le statut 400 est vérifié avant le type de contenu.

```diff
diff --git a/tests/mss.mail.api.tests/EndToEnd/RefusBoiteTests.cs b/tests/mss.mail.api.tests/EndToEnd/RefusBoiteTests.cs
new file mode 100644
index 00000000..5b8d5f42
--- /dev/null
+++ b/tests/mss.mail.api.tests/EndToEnd/RefusBoiteTests.cs
@@ -0,0 +1,63 @@
+using System.Net;
+using System.Net.Http.Json;
+using System.Security.Claims;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Hosting;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Filters;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Psc;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests.EndToEnd;
+
+public class RefusBoiteTests
+{
+    [Fact]
+    public async Task CampagneBoite_RefusSonde_RendUnProbleme()
+    {
+        var gestion = Substitute.For<IMailboxManagementService>();
+        gestion.AttachAsync(default!, default!, default!, default, default!, TestContext.Current.CancellationToken)
+            .ReturnsForAnyArgs(new AttachMailboxResult(AttachMailboxStatus.ProbeFailed, null,
+                MssImapTestErrorCodes.AuthFailed));
+        using var hote = new HostBuilder().ConfigureWebHost(web => web.UseTestServer()
+            .ConfigureServices(s =>
+            {
+                s.AddControllers(RequiredBodyFilter.Register).AddApplicationPart(typeof(Marker).Assembly)
+                    .ConfigureApiBehaviorOptions(o => o.SuppressModelStateInvalidFilter = true);
+                s.AddApiVersioning(o => o.ApiVersionReader = new UrlSegmentApiVersionReader()).AddMvc();
+                s.AddMssProblemDetails();
+                s.AddExceptionHandler<GlobalExceptionHandler>();
+                s.AddSingleton(new UserContextInfo { AuthenticationSubject = Guid.NewGuid().ToString() });
+                s.AddSingleton(Substitute.For<IMailboxQuotaService>());
+                s.AddSingleton(Substitute.For<IPscTokenProvider>());
+                s.AddSingleton(gestion);
+            })
+            .Configure(app =>
+            {
+                app.UseRouting();
+                app.UseExceptionHandler();
+                app.Use(async (ctx, suite) =>
+                {
+                    ctx.User = new ClaimsPrincipal(new ClaimsIdentity(authenticationType: "test"));
+                    await suite();
+                });
+                app.UseAuthorization();
+                app.UseEndpoints(e => e.MapControllers());
+            })).Start();
+        using var client = hote.GetTestClient();
+        using var reponse = await client.PostAsJsonAsync("/api/v1/account/mailboxes",
+            new { email = "dr.exemple@exemple.test" }, TestContext.Current.CancellationToken);
+
+        Assert.Single(gestion.ReceivedCalls());
+        Assert.Equal(HttpStatusCode.BadRequest, reponse.StatusCode);
+        Assert.Equal("application/problem+json", reponse.Content.Headers.ContentType?.MediaType);
+    }
+}
```

Commande : `dotnet build tests/mss.mail.api.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.api.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.api.tests.EndToEnd.RefusBoiteTests.CampagneBoite_RefusSonde_RendUnProbleme [1 s]
  Error Message:
   Assert.Equal() Failure: Strings differ
                       ↓ (pos 12)
Expected: "application/problem+json"
Actual:   "application/json"
                       ↑ (pos 12)
```

**Prévention** : Tester le statut, le type de contenu, le code métier et l’identifiant de trace sur la réponse HTTP de chaque branche du rattachement.

**Contre-vérification** : requalifié (gravité majeur → mineur) — La violation de la règle 12 est avérée : `BadRequest(new MssImapTestErrorResponse …)` rend du `application/json` alors que les autres branches rendent du `problem+json`. Le champ `code` reste à la racine et le client Angular le lit dans les deux formes ; seuls `detail` et l'identifiant de trace manquent : écart de format sans perte du code métier, comme CODE-056.

### CODE-069 — Hors ligne, la liste propose au délégataire une lecture qui sera refusée

- **Dépôt** : api-mail
- **Site** : `src/Application/Services/Mailboxes/MailboxManagementService.cs:537`
- **Gravité** : mineur
- **Verdict** : confirmé
- **Déjà connu** : non

**Extrait** :

```csharp
        List<string> capabilities = [MailboxCapabilities.Read];
        if (verdict.CanUseImap)
        {
            capabilities.Add(MailboxCapabilities.Imap);
            capabilities.Add(MailboxCapabilities.Send);
            capabilities.Add(MailboxCapabilities.Flags);
        }
```

**Cause** : La conversion ajoute systématiquement la capacité de lecture et reprend la sélection du verdict de compatibilité ligne 559. Sans identité en ligne, ce verdict laisse toute boîte active sélectionnable (`MailboxCompatibility.cs:115-118`). Il ignore l’exigence de session que la politique applique aux délégataires, membres et rôles à requalifier.

**Effet pour le médecin** : Le sélecteur peut proposer une boîte dont l’ouverture exigera une connexion PSC. L’incohérence est dans la liste. La sélection effective applique bien le refus.

**Preuve** : Le test compare le résultat de la liste à la politique du domaine pour une délégation active. Les deux indicateurs sont vrais. Un test antérieur de la même classe attend explicitement ce comportement avec le rôle par défaut.

```diff
diff --git a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
index 7184b484..946a64a8 100644
--- a/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
+++ b/tests/mss.mail.application.tests/Services/Mailboxes/MailboxManagementServiceTests.cs
@@ -400,0 +412,14 @@ public class MailboxManagementServiceTests
+
+    [Fact]
+    public async Task CampagneBoite_HorsLigne_ListeConformeAuDroitDeLecture()
+    {
+        var compte = GivenAccount(anchored: true);
+        var boite = Tenant(compte.Id) with { Role = MailboxRole.Delegate };
+        _registry.ListMailboxesAsync(compte.Id, null, false, null, Ct)
+            .Returns([new MailboxAttachment(boite, MailboxCompatibility.Evaluate(compte, boite, null))]);
+
+        var dto = Assert.Single(await Sut.ListAsync(Subject, null, false, Ct));
+
+        Assert.Equal(MailboxAccessRequirement.PscSessionRequired, MailboxAccessPolicy.Evaluate(boite.Role, false));
+        Assert.Equal((false, false), (dto.Selectable, dto.Capabilities.Contains(MailboxCapabilities.Read)));
+    }
```

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceTests.CampagneBoite_HorsLigne_ListeConformeAuDroitDeLecture [717 ms]
  Error Message:
   Assert.Equal() Failure: Values differ
Expected: Tuple (False, False)
Actual:   Tuple (True, True)
```

**Prévention** : Comparer les capacités annoncées au résultat de la sélection pour chaque rôle hors ligne, ainsi que pour les lignes suspendues ou détachées.

**Contre-vérification** : maintenu — `ToDto` reprend `verdict.Selectable` et ajoute toujours `Read`, alors que `MailboxCompatibility` laisse sélectionnable hors ligne toute boîte active quel que soit le rôle, et que `MailboxAccessPolicy` exige une session PSC pour tout rôle autre que titulaire. Le test existant fige ce comportement avec le rôle `Delegate`, antérieur à la réécriture de la règle 14 ; la garde refuse l'accès effectif, d'où la gravité mineure.

## Zones examinées et jugées saines

- **Base de la boîte** — `UserContextInfo.cs:453-465` et `PostgresTenantRegistryClient.cs:459-484` normalisent la casse et les espaces extérieurs. Le registre reprend la base enregistrée pour la même adresse, quel que soit le compte. Aucune équivalence entre alias distincts n’a pu être établie sans opérateur.
- **Registre et sélection** — `TenantRegistrySynchronizer` actualise le compte. Le middleware reprend le nom de base de la sélection. Les lectures de rattachement pour la sélection explicite relisent l’état en base.
- **Premier rattachement** — La saisie libre et les modes inconnus donnent le rôle de délégataire. La voie Annuaire vérifie la publication côté serveur et donne le rôle de membre pour une adresse organisationnelle. Une sonde refusée ne crée aucun rattachement.
- **Sélection effective** — Le choix explicite et le choix par défaut passent par la garde. Une ligne détachée ou en échec ne s’ouvre pas. Sans identité en ligne, la garde refuse les rôles autres que titulaire.
- **Verdict et flux** — La clé de verdict associe le compte à l’adresse normalisée pour cinq minutes. Les deux flux SSE de messagerie rejouent la sélection et leur boucle de réponse s’arrête après l’événement de suspension.
- **Session par boîte** — La première liaison par boîte utilise une écriture Redis conditionnelle. Les doubles permissifs de l’API ne prouvent pas cette propriété, couverte séparément par les tests de la garde.
- **Défaut** — Le registre vérifie que la cible est active et appartient au compte. Le changement de défaut est transactionnel sur le stockage relationnel. Le détachement du défaut privilégie la plus ancienne boîte encore active.
- **Préférences et signatures** — Les dépôts utilisent l’identité de la personne dans la base de la boîte. La recherche d’une signature par identifiant vérifie aussi son propriétaire. L’identité d’expéditeur commune utilise une ligne distincte.
- **Réglages** — La date future et les seuils absents, hors bornes ou non croissants sont refusés avant écriture. La modification de l’identité d’expéditeur est réservée au titulaire lorsqu’il en existe un.
- **Auteur** — Le filtre des étiquettes et les traces explicites de déplacement, de suppression et de rattachement patient passent par l’imputation commune. Les actes déclarés système conservent leurs champs d’auteur vides même pendant une requête humaine.
- **Envoi pour autrui** — La résolution du nom d’expéditeur exige le nom de la personne en délégation et contrôle la concordance avec la boîte courante. Le transport et les brouillons sont hors périmètre.
- **Assistant** — La règle distingue les lectures et les écritures, y compris les trois routes POST de lecture prévues. Le changement de niveau consigne les valeurs précédente et nouvelle.
- **Refus de sélection** — Le middleware renvoie des messages fixes, un code métier et le type de contenu `application/problem+json`, sans reprendre l’adresse demandée.
- **Journal commun** — Le puits transmet les champs de boîte et d’auteur en transaction. Les tests de consommation couvrent le découpage des lots rejetés pour leur contenu et la quarantaine. Les essais locaux utilisent des doubles ou EF en mémoire, sans PostgreSQL, Redis ni opérateur réels.

## Bilan

| | confirmé | plausible | écarté | total |
|---|---|---|---|---|
| critique | 2 | 1 | 0 | 3 |
| majeur | 9 | 0 | 0 | 9 |
| mineur | 1 | 0 | 0 | 1 |

- **Contre-vérification** : 7 maintenu(s), 6 requalifié(s), 0 réfuté(s) sur 13.
- **Après contre-vérification** : 2 critique, 5 majeur, 6 mineur (écartés et réfutés hors compte).
- **Déjà connus** : 0.
- **Durée** : 11 min 55 s.
