# task-588 — [BUG] La boîte détachée est signalée comme incompatible avec l’identité du médecin

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-90428534f10bad5e (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-90428534f10bad5e).

## Titre
[BUG] La boîte détachée est signalée comme incompatible avec l’identité du médecin

## Sévérité
MINOR — Le code de suspension calculé pour A donne une cause erronée. B reste ouvrable. Un client qui reprend ce motif pourrait orienter le médecin vers une vérification d’identité inutile. Aucun affichage ni perte de courrier démontrés.

## Fonctionnalité concernée
Changement de messagerie depuis l’écran mail et suivi de la boîte précédemment ouverte (api-mail)

## Description du problème
Un flux de A existe encore lorsque B devient la boîte par défaut puis que A est détachée du même compte, sans changement d’identité.

La surveillance retourne MAILBOX_PSC_MISMATCH pour A au lieu de MAILBOX_NOT_ATTACHED.

## Impact utilisateur et métier
Le code de suspension calculé pour A donne une cause erronée. B reste ouvrable. Un client qui reprend ce motif pourrait orienter le médecin vers une vérification d’identité inutile. Aucun affichage ni perte de courrier démontrés.

## Prérequis de reproduction
Recette proposée en environnement de test avec deux boîtes personnelles fictives A et B du même titulaire, A par défaut. Garder le flux de A ouvert dans un premier onglet et disposer de la gestion des messageries dans un second.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Sur l’écran mail, ouvrir A et observer son flux de notifications.
2. Dans le second onglet, choisir B par défaut et ouvrir B avec la même identité.
3. Laisser passer un contrôle de A, puis détacher A depuis la gestion des messageries.
4. Au prochain contrôle, relever le code de MailboxAccessSuspended sur le flux de A et vérifier que B reste utilisable.

## Résultat observé
La surveillance retourne MAILBOX_PSC_MISMATCH pour A au lieu de MAILBOX_NOT_ATTACHED.

## Résultat attendu
Le flux de A reste ouvert au changement de boîte par défaut. Après détachement, il doit annoncer MAILBOX_NOT_ATTACHED puis se fermer. B reste accessible.

## Critères d'acceptation
Avant le détachement, les deux contrôles de A renvoient null. Après le détachement, la sélection par défaut autorise B et le contrôle de A renvoie exactement MAILBOX_NOT_ATTACHED.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement dans tests/mss.mail.infrastructure.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
new file mode 100644
index 00000000..be04bd04
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
@@ -0,0 +1,79 @@
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.EntityFrameworkCore.Storage;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Options;
+using mss.mail.Application.Configuration;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using mss.mail.Infrastructure.Persistance.TenantDb;
+using mss.mail.Infrastructure.Repositories.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var options = new DbContextOptionsBuilder<TenantRegistryDbContext>()
+            .UseInMemoryDatabase(nameof(BugHunterTests), new InMemoryDatabaseRoot()).Options;
+        var factory = Substitute.For<IDbContextFactory<TenantRegistryDbContext>>();
+        factory.CreateDbContextAsync(Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromResult(new TenantRegistryDbContext(options)));
+        var registry = new PostgresTenantRegistryClient(
+            factory, Substitute.For<IResilientCacheService>(),
+            Options.Create(new TenantRegistryOptions { ConnectionString = nameof(InMemoryDatabaseRoot) }),
+            NullLogger<PostgresTenantRegistryClient>.Instance);
+
+        // Seuls des noms de types et de propriétés servent de marqueurs dans le registre en mémoire.
+        var account = await registry.EnsureAccountAsync(nameof(RegistryAccount), cancellationToken: ct);
+        var identity = new PscIdentity(nameof(PscIdentity), nameof(PscIdentity.Rpps));
+        var holder = MailboxQualification.FromDirectory(MailboxAddressType.Personal);
+        var a = await registry.AttachMailboxAsync(account.Id, "dr.exemple@exemple.test", "boite_a",
+            identity, holder, cancellationToken: ct);
+        var b = await registry.AttachMailboxAsync(account.Id, "boite-b@exemple.test", "boite_b",
+            identity, holder, cancellationToken: ct);
+        var context = new UserContextInfo
+        {
+            Email = a.MailboxAddress,
+            TenantId = a.Id,
+            AuthenticationSubject = account.AuthenticationSubject,
+            IsOnlineMode = true,
+            SessionPscIdentity = identity,
+        };
+        var gate = new MailboxAccessGate(
+            Substitute.For<IOperatorVerdictStore>(), Substitute.For<IOperatorAccessProbe>(), registry,
+            Substitute.For<IAuditService>(), Substitute.For<IBackgroundSyncManager>(), context,
+            TimeProvider.System, NullLogger<MailboxAccessGate>.Instance);
+        var selection = new MailboxSelectionService(registry, gate);
+        var watch = new MailboxStreamAccessWatch(selection, context, Options.Create(new MailboxAccessOptions()));
+
+        Assert.True(a.IsDefault);
+        var initial = await watch.RecheckAsync(ct);
+        Assert.Null(initial);
+
+        // Changer le défaut ne détache pas A.
+        var promoted = await registry.SetDefaultMailboxAsync(account.Id, b.Id, cancellationToken: ct);
+        Assert.NotNull(promoted);
+        Assert.True(promoted.IsDefault);
+        var afterSwitch = await watch.RecheckAsync(ct);
+        Assert.Null(afterSwitch);
+
+        var detached = await registry.DetachMailboxAsync(account.Id, a.Id, cancellationToken: ct);
+        Assert.NotNull(detached);
+        Assert.Equal(TenantState.Detached, detached.State);
+        var current = await selection.SelectAsync(account.AuthenticationSubject, null, identity, cancellationToken: ct);
+        Assert.True(current.Allowed);
+        Assert.Equal(b.MailboxAddress, current.MailboxAddress);
+        Assert.Equal(a.MailboxAddress, context.Email);
+
+        var code = await watch.RecheckAsync(ct);
+        Assert.Equal(MailboxErrorCodes.NotAttached, code);
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Equal() Failure: Strings differ
                   ↓ (pos 8)
Expected: "MAILBOX_NOT_ATTACHED"
Actual:   "MAILBOX_PSC_MISMATCH"
                   ↑ (pos 8) ».

## Analyse technique
Dans api-mail, src/Infrastructure/Repositories/TenantDb/PostgresTenantRegistryClient.cs:670-712 et 390-428 conserve puis relit la ligne de A. src/Domain/Entities/TenantDb/MailboxCompatibility.cs:82-88 produit Detached. src/Application/Services/Mailboxes/MailboxSelectionService.cs:59-72 perd ce motif. MailboxStreamAccessWatch.cs:51-72 traduit NotCompatible en PscMismatch. Essai isolé avec EF Core InMemory, registre, sélection, MailboxAccessGate et surveillance réels. Cache, stockage des verdicts, sonde, audit et synchronisation sont simulés. Le projet de test du registre ne référence pas l’API. Par lecture, src/Api/Controllers/V1/MailEventsController.cs:142 et NotificationsController.cs:122 utilisent src/Api/Helpers/SseHelper.cs:74-81 et 161-177. Le maintien du flux dans un onglet est une condition de recette. Aucun essai HTTP, PostgreSQL ou client.

Contrat vérifié dans dtos-mss/MailboxDto.cs:194-204 et 253-260 distingue détachement, absence de rattachement et incompatibilité PSC. api-mail/src/Application/Services/Mailboxes/MailboxStreamAccessWatch.cs:31-35 impose le code du refus. api-mail/tests/mss.mail.integration.tests/Api/StaleClientEmailMailboxManagementIntegrationTests.cs:88-101 attend NotAttached pour une boîte détachée, mais simule la sélection aux lignes 178-184. Invariant — Après détachement de A, la surveillance de son flux doit signaler que A n’est plus rattachée. Le choix de B par défaut ne suffit pas à suspendre A.

## Pistes de correction
Pour la contre-vérification, comparer le motif du flux de A au motif d’une nouvelle sélection explicite de A et à l’état présenté dans la liste des boîtes.

## Recette après correction
Sur chacun des deux flux, le changement de boîte par défaut seul ne suspend pas A. Une fois A détachée, une seule suspension porte MAILBOX_NOT_ATTACHED et termine le flux de A. B reste ouvrable. En non-régression, une véritable incompatibilité PSC du rattachement conserve MAILBOX_PSC_MISMATCH et une panne du registre conserve MAILBOX_ACCESS_UNVERIFIED.

## Traçabilité
Finding BH-90428534f10bad5e, investigation f9e73b1e2632467599592754fa619199, unité 02331d4e6d86915270a6f83bfa160be75390c0a6dc6ddc38d77ba78f2cce5734, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/f9e73b1e2632467599592754fa619199.json.

## Objectif
Le flux de A reste ouvert au changement de boîte par défaut. Après détachement, il doit annoncer MAILBOX_NOT_ATTACHED puis se fermer. B reste accessible.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore && dotnet test tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement'

Recette proposée en environnement de test avec deux boîtes personnelles fictives A et B du même titulaire, A par défaut. Garder le flux de A ouvert dans un premier onglet et disposer de la gestion des messageries dans un second.

1. Sur l’écran mail, ouvrir A et observer son flux de notifications.
2. Dans le second onglet, choisir B par défaut et ouvrir B avec la même identité.
3. Laisser passer un contrôle de A, puis détacher A depuis la gestion des messageries.
4. Au prochain contrôle, relever le code de MailboxAccessSuspended sur le flux de A et vérifier que B reste utilisable.

Sur chacun des deux flux, le changement de boîte par défaut seul ne suspend pas A. Une fois A détachée, une seule suspension porte MAILBOX_NOT_ATTACHED et termine le flux de A. B reste ouvrable. En non-régression, une véritable incompatibilité PSC du rattachement conserve MAILBOX_PSC_MISMATCH et une panne du registre conserve MAILBOX_ACCESS_UNVERIFIED.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-588.md.

Empreinte BugHunter 90428534f10bad5e1be2e4652b3882c3aa3e2c7fe13ae4810c3a1c65c479a092
