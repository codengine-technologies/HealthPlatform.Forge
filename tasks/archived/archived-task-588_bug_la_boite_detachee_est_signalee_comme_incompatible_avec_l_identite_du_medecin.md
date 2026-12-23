# task-588 — [BUG] Une boîte détachée répond « incompatible avec la session » au lieu de « non rattachée » (requêtes et flux)

**Repos**: api-mail
**Couloir**: forge-3
**Synchronisations**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-90428534f10bad5e (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-90428534f10bad5e).

> **Périmètre élargi — décision humaine du 2026-12-22.** La vérification du finding sur `develop` (`a6e3e82c`) a montré
> que la cause n'est pas dans la surveillance du flux mais dans la **sélection de boîte**, partagée par le flux et par
> les requêtes de l'API. `MailboxSelectionService` (`src/Application/Services/Mailboxes/MailboxSelectionService.cs:66-72`)
> range tout motif d'incompatibilité autre que `AuthFailing` dans `NotCompatible`, y compris `Detached`. Conséquences :
>
> - le flux SSE de la boîte détachée annonce `MAILBOX_PSC_MISMATCH` (`MailboxStreamAccessWatch.cs:51-72`) ;
> - **toute requête de l'API qui exige une boîte** et porte encore l'adresse d'une boîte détachée (`Client-Email` resté
>   dans un autre onglet ou sur un autre appareil) reçoit 403 `MAILBOX_PSC_MISMATCH` au lieu de 403
>   `MAILBOX_NOT_ATTACHED` (`src/Api/Middleware/UserContextEnricherMiddleware.cs:637`).
>
> Le changement de boîte par défaut du scénario initial ne joue aucun rôle : détacher A suffit. Le filet ne l'a pas vu
> parce que `StaleClientEmailMailboxManagementIntegrationTests` (`tests/mss.mail.integration.tests/Api/…:88-101`)
> **simule le service de sélection** (lignes 178-184) et lui fait rendre la réponse attendue. Le même test affirme aussi
> qu'une boîte en échec d'authentification donne `MAILBOX_PSC_MISMATCH`, alors que le vrai code donne
> `MAILBOX_ACCESS_REFUSED` depuis task-403. Le remplacer par un test sur la vraie sélection fait partie de la task
> (règle d'or 1, règle 1b).

## Titre
[BUG] Une boîte détachée répond « incompatible avec la session » au lieu de « non rattachée » (requêtes et flux)

## Sévérité
MINOR — Rien n'est exposé : l'accès à A reste refusé. Seuls le motif et la sortie proposée au médecin sont faux. Côté mobile, seul `MAILBOX_NOT_ATTACHED` renvoie au choix des boîtes (`Client/Mobile/src/app/core/http/mss-headers.interceptor.ts:122`) : avec `MAILBOX_PSC_MISMATCH`, le médecin reste sur la boîte détachée avec des erreurs « Cette messagerie n'est pas utilisable avec la session en cours », jusqu'à changer de boîte à la main (déduit du code, non joué).

## Fonctionnalité concernée
Sélection de la boîte après le détachement d'une messagerie encore ouverte ailleurs : requêtes de l'API qui exigent une boîte et flux de notifications (api-mail)

## Description du problème
Le médecin détache A depuis un onglet ou un appareil, pendant qu'un autre onglet ou appareil a encore A ouverte, sans changement d'identité.

La sélection relit la ligne détachée de A (motif `Detached`) et la classe « incompatible ». Les requêtes de l'API qui portent encore l'adresse de A répondent 403 `MAILBOX_PSC_MISMATCH`, et la surveillance du flux de A annonce `MAILBOX_PSC_MISMATCH`, au lieu de `MAILBOX_NOT_ATTACHED` dans les deux cas.

## Impact utilisateur et métier
Le motif annoncé fait penser à un problème d'identité ou de session, alors que la boîte n'est simplement plus rattachée. Le client mobile, qui sait renvoyer au choix des boîtes sur `MAILBOX_NOT_ATTACHED`, ne le fait pas : le médecin reste coincé sur une boîte qu'il a lui-même détachée. B reste ouvrable. Aucune donnée exposée ni courrier perdu.

## Prérequis de reproduction
Recette proposée en environnement de test avec deux boîtes personnelles fictives A et B du même titulaire, A par défaut. Garder le flux de A ouvert dans un premier onglet et disposer de la gestion des messageries dans un second.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Sur l’écran mail, ouvrir A et observer son flux de notifications.
2. Dans le second onglet, choisir B par défaut et ouvrir B avec la même identité.
3. Laisser passer un contrôle de A, puis détacher A depuis la gestion des messageries.
4. Au prochain contrôle, relever le code de MailboxAccessSuspended sur le flux de A et vérifier que B reste utilisable.

## Résultat observé
Requêtes de l'API sur A et surveillance du flux de A : `MAILBOX_PSC_MISMATCH` au lieu de `MAILBOX_NOT_ATTACHED`.

## Résultat attendu
Après détachement de A, toute requête de l'API qui porte l'adresse de A répond 403 `MAILBOX_NOT_ATTACHED`, et le flux de A annonce `MAILBOX_NOT_ATTACHED` puis se ferme. Le changement de boîte par défaut seul ne suspend pas A. B reste accessible.

## Critères d'acceptation
- Avant le détachement, les deux contrôles du flux de A renvoient null. Après le détachement, la sélection par défaut autorise B et le contrôle de A renvoie exactement `MAILBOX_NOT_ATTACHED`.
- Une requête HTTP qui exige une boîte, avec l'adresse d'une boîte détachée, répond 403 `MAILBOX_NOT_ATTACHED` (ProblemDetails).
- Non-régression, sur la vraie sélection : une véritable incompatibilité PSC du rattachement répond 403 `MAILBOX_PSC_MISMATCH` ; une boîte en échec d'authentification répond `MAILBOX_ACCESS_REFUSED` ; une panne du registre conserve `MAILBOX_ACCESS_UNVERIFIED`.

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

Contre-vérification du 2026-12-22 sur `a6e3e82c` : test BugHunter vu rouge (`MAILBOX_PSC_MISMATCH`), puis vert avec la seule traduction `Detached` → `NotAttached` dans la sélection. Le middleware (`UserContextEnricherMiddleware.cs:637`) traduit `NotCompatible` en 403 `MAILBOX_PSC_MISMATCH` pour toutes les routes qui exigent une boîte : le défaut touche donc les requêtes, pas seulement le flux. Clients, par lecture : le mobile renvoie au choix des boîtes sur 403 `MAILBOX_NOT_ATTACHED` seulement (`mss-headers.interceptor.ts:122`), et `MAILBOX_PSC_MISMATCH` n'est pas un code de suspension. Côté Angular, `MailboxAccessSuspensionService` ne traite pas `MAILBOX_NOT_ATTACHED` (spec : « un autre refus (boîte non rattachée) ne purge rien et ne navigue pas ») : ce que l'écran Angular fait de ce code n'est pas vérifié, et un écart éventuel côté Angular sort du périmètre de cette task (règle 6 : `questions/task-588.md`).

## Pistes de correction
Dans `MailboxSelectionService`, traduire le motif `MailboxIncompatibility.Detached` par `MailboxSelectionOutcome.NotAttached`, comme `AuthFailing` l'est déjà par `AccessRefusedByOperator`. Contre-épreuve faite le 2026-12-22 sur `a6e3e82c` : cette seule ligne fait passer le test BugHunter au vert. Le flux et le middleware héritent du bon code sans autre changement.

Pour la contre-vérification, comparer le motif du flux de A au motif d’une nouvelle sélection explicite de A et à l’état présenté dans la liste des boîtes.

## Recette après correction
Sur chacun des deux flux, le changement de boîte par défaut seul ne suspend pas A. Une fois A détachée, une seule suspension porte MAILBOX_NOT_ATTACHED et termine le flux de A, et la première requête de l'onglet resté sur A répond 403 `MAILBOX_NOT_ATTACHED` (sur mobile : retour au choix des boîtes). B reste ouvrable. En non-régression, une véritable incompatibilité PSC du rattachement conserve MAILBOX_PSC_MISMATCH et une panne du registre conserve MAILBOX_ACCESS_UNVERIFIED.

## Traçabilité
Finding BH-90428534f10bad5e, investigation f9e73b1e2632467599592754fa619199, unité 02331d4e6d86915270a6f83bfa160be75390c0a6dc6ddc38d77ba78f2cce5734, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/f9e73b1e2632467599592754fa619199.json.

## Objectif
Une boîte détachée est annoncée comme non rattachée, partout où la sélection la refuse : les requêtes de l'API qui portent son adresse répondent 403 `MAILBOX_NOT_ATTACHED`, et son flux annonce `MAILBOX_NOT_ATTACHED` puis se ferme. Le changement de boîte par défaut seul ne suspend pas A. B reste accessible.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Test d'intégration de bout en bout sur la **vraie** sélection (registre PostgreSQL du fixture, aucun substitut de `IMailboxSelectionService`) : une route qui exige une boîte, appelée avec l'adresse d'une boîte détachée, répond 403 `MAILBOX_NOT_ATTACHED` lu dans le ProblemDetails, vu rouge sur `develop` (règle 1b). Non-régression dans le même test ou à côté : incompatibilité PSC réelle → 403 `MAILBOX_PSC_MISMATCH` ; boîte en échec d'authentification → `MAILBOX_ACCESS_REFUSED`.
- [ ] `StaleClientEmailMailboxManagementIntegrationTests` ne simule plus la sélection (lignes 178-184) ; ses cas « boîte détachée » et « échec d'authentification » affirment les codes que rend le vrai code. Prévention consignée dans `conventions/csharp.md` (test d'intégration qui simule la couche dont il affirme le résultat).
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

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non (task-586 en done-) → develop @a6e3e82c.

- `api-mail` (pushed) : fix/hpf-task-588-bug-la-boite-detachee-est-signalee-comme — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-588-bug-la-boite-detachee-est-signalee-comme

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Services/Mailboxes/MailboxSelectionService.cs`.

## Timings

*(généré par `tools/timing/report.sh --task task-588 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| /develop | ok | 33 min 15 s | 3 (1 min 51 s) | 2 (1 h 04 min) | — | api-mail 3B/2T, synchronisation 1 |
| /review-code | ok | 36 s | — | — | — | synchronisation 1 |
| /sonar | skipped | 0.2 s | 1 (1 min 33 s) | 5 (36 min 20 s) | 2 (1 min 08 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | skipped | 0.3 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 4.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 50 s | — | — | — | e2e ×4 (6 min 06 s), synchronisation 1 |
| /review | ok | 41 s | — | — | — | — |
| /mutation | skipped | 20 min 08 s | — | — | — | mutation ×1 (20 min 02 s), outillage en échec (borne de durée atteinte avant tout résultat) |
| **Total cycle** | | **58 min 16 s** | **4 (3 min 25 s)** | **7 (1 h 40 min)** | **2 (1 min 08 s)** | |

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - api-mail : 522f44f7 fix(mailboxes): une boîte détachée est refusée en MAILBOX_NOT_ATTACHED, requêtes et flux — task-588
- Correctif : `MailboxSelectionService` traduit le motif `Detached` en `MailboxSelectionOutcome.NotAttached` (le middleware et
  la surveillance du flux en héritent sans autre changement : 403 `MAILBOX_NOT_ATTACHED`, `MailboxAccessSuspended`
  `MAILBOX_NOT_ATTACHED`). Appelants de `SelectAsync` relus : `UserContextEnricherMiddleware` (rattachement appliqué
  seulement sur `Allowed`), `MailboxStreamAccessWatch`.
- Tests et preuves rouges (vus rouges sur le code d'avant, `develop` a6e3e82c, avant le correctif) :
  - `BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement` (repris tel quel) : rouge `MAILBOX_PSC_MISMATCH` → vert.
  - `MailboxSelectionServiceTests.ADetachedMailbox_IsRefusedAsNotAttached_WithoutConsultingTheGate` : rouge (`NotCompatible`) → vert ;
    `AMailboxValidatedByAnotherProfessional_IsRefusedAsNotCompatible` (non-régression).
  - Intégration (règle 1b, vraie pile HTTP, vraie sélection, vrai verrou, registre PostgreSQL, Redis réel) :
    - `MailboxAccessLockIntegrationTests.ARequestCarryingADetachedMailbox_Gets403NotAttached` (`GET /api/v1/contact`) :
      rouge `MAILBOX_PSC_MISMATCH` → vert ; prémisse 200 avant détachement.
    - `MailboxAccessLockIntegrationTests.TheStreamOfADetachedMailbox_IsClosedAsNotAttached_AndAChangeOfDefaultAloneDoesNotSuspendIt`
      (flux `mail/events/stream` et `mail/notifications/stream`) : rouge (code `NOT_ATTACHED` absent) → vert ; le changement de
      boîte par défaut seul ne suspend pas A (une seule suspension), B reste ouvrable.
    - `StaleClientEmailMailboxManagementIntegrationTests` ne simule plus la sélection : vraie sélection et vrai verrou, boîtes
      rattachées / détachées / en échec par le registre, prémisse affirmée. `MailboxRequiringRoute_WithStaleClientEmail_KeepsItsRefusal` :
      détachée → `MAILBOX_NOT_ATTACHED` (rouge `MAILBOX_PSC_MISMATCH` → vert), échec d'authentification → `MAILBOX_ACCESS_REFUSED`,
      autre professionnel → `MAILBOX_PSC_MISMATCH` ; routes de gestion servies pour les trois.
  - Mutation (2026-12-22, restaurée depuis une copie) : `AuthFailing → NotCompatible` et cas par défaut `→ NotAttached` :
    rouges `AnAuthFailingMailbox…`, `AMailboxValidatedByAnotherProfessional…` et les cas `authfailing` / `autre-psc` du test
    d'intégration, sur leurs assertions.
  - Panne du registre / opérateur injoignable → `MAILBOX_ACCESS_UNVERIFIED` : couvert par l'existant
    (`AStreamWhoseRecheckFails_IsClosedFailClosed_WithAccessUnverified`), vert.
- Local build / test : ✓ api-mail — 9 368 tests (domain 389, infrastructure 762, api 1 533, application 4 987, integration 1 706 dont 18 ignorés), 0 échec.
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissements de lecture tolérante) ; client-angular aucun impact.
- Passe qualité (/simplify) : api-mail — aucune simplification appliquée. Constats mineurs écartés : fallback du switch rendu
  explicite / levant (changerait le comportement), constante de route et helper d'attache dupliqués dans
  `MailboxAccessLockIntegrationTests` (hors diff, cosmétique), seed par classe du test `StaleClient…` (perdrait l'isolation par
  test), délai fixe de 1 s du test de flux (2 s par run).
- Vérifications mécaniques (S125, xUnit1045, S4457, xUnit2032, CA1068, xUnit1051, CA1861, S1905, CA1826, S103) : aucune occurrence.
- E2E : aucun parcours client modifié par le code (api-mail seul, aucun client dans les Repos) ; seul le code de refus d'une boîte
  détachée change, prouvé en intégration HTTP et flux. `/e2e` joue le socle (api-mail touché).
- Prévention : `conventions/csharp.md` — `integration-simule-la-couche-affirmee`.
- Serena : non utilisé — repli git grep (correctif d'une méthode, deux appelants de `SelectAsync`).
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- DOD self-check : 7/7 items vérifiables couverts (recette manuelle différée au HAG)
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-588 --code

### Synchronisation 1

- api-mail :
  - tête avant fusion : `522f44f77c81c5125758ac6b4504672e2d8d009e`
  - base avant fusion : `a6e3e82c74939b4822984adbcb0310669bbfd113`
  - fusion : `e43d5614` (`git merge --no-ff origin/develop`, apporte task-584 et task-586)
  - conflit : `tests/mss.mail.infrastructure.tests/BugHunterTests.cs` (add/add, deux classes `BugHunterTests` dans le même espace de noms). Résolution : une seule classe portant les deux tests (`UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus` de develop, `LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement` de la task), usings réunis. Aucun test retiré ni modifié.
  - éditions de code hors combinaison : aucune.
  - suites : build vert ; 9 393 tests (domain 389, infrastructure 764, api 1 533, application 4 992, integration 1 715 dont 18 ignorés), 0 échec, ≈ 33 min.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `522f44f77c81c5125758ac6b4504672e2d8d009e`
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (3 recherches : appelants de `SelectAsync`, de `MailboxSelectionOutcome.NotAttached`, symbole `MailboxSelection`).
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Règle 1b (comportement → test → preuve rouge) :
  - requête avec une boîte détachée → 403 `MAILBOX_NOT_ATTACHED` : `ARequestCarryingADetachedMailbox_Gets403NotAttached`, `StaleClient…KeepsItsRefusal` (détachée) — rouge `MAILBOX_PSC_MISMATCH` sur develop ;
  - flux `events/stream` et `notifications/stream` → suspension `MAILBOX_NOT_ATTACHED`, défaut seul sans suspension, B ouvrable : `TheStreamOfADetachedMailbox_…` — rouge sur develop ;
  - non-régression PSC → `MAILBOX_PSC_MISMATCH`, échec d'authentification → `MAILBOX_ACCESS_REFUSED` : `StaleClient…KeepsItsRefusal` — rouges par mutation ;
  - panne → `MAILBOX_ACCESS_UNVERIFIED` : existant, comportement inchangé.
- Règles 12, 14, 7c : sans écart.
- Bloquants : aucun.
- Suggestions (non bloquantes) :
  - ⚠️ `StaleClientEmailMailboxManagementIntegrationTests.SeedAsync` : le cas « autre professionnel » dépend de l'ordre du seed (ancrage sur le rattachement le plus ancien) ; les prémisses le révéleraient.
  - Hors périmètre (règle 6, déjà noté dans la task) : le traitement de `MAILBOX_NOT_ATTACHED` par l'écran Angular n'est pas vérifié — à porter à l'humain au HAG.

### Passage 2 (synchronisation, conflit à l'étape 8) — CHANGES REQUESTED

- Repo : api-mail — tête avant fusion `522f44f7` (rien de non poussé), fusion annulée (`git merge --abort`).
- Fichier en conflit : `tests/mss.mail.infrastructure.tests/BugHunterTests.cs` (add/add : task-584 ajoute aussi une classe `BugHunterTests` dans ce fichier).
- Commits apportés par `develop` :
  - eb43f660 fix(mail): un geste inverse après une panne post-écriture n'est plus annulé en silence (task-584) (#432)
  - 5fbf340b fix(patients): un patient ne réapparaît plus parmi les non-lus pour un courrier d'une autre génération — task-586 (#430)
- Validation avant fusion : build + tests, vert de /sonar réutilisé (522f44f7) ; E2E vert ; contract_impact : aucun impact (3 consommateurs).

### Passage 3 (revue de la synchronisation) — APPROVED

- approved at : api-mail `e43d5614` (fusion de la synchronisation 1)
- Relecteur : agent `reviewer`. Résolution relue par `git show --remerge-diff e43d5614` : les deux tests BugHunter (task-584 et task-588) repris mot pour mot dans une seule classe, `using` réunis sans doublon, aucune collision ; rien d'autre retouché.
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Serena : non utilisé (résolution d'un seul fichier de tests, comparaison par `git show` et `diff`).
- Bloquants : aucun.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,3 %, 0 issue new-code, 0 hotspot à revoir (SonarQube 26.12 : requête hotspots par `project`).
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0 (aucun finding).
- Phase 2 (legacy) : non jouée (best-effort, optionnelle : dette préexistante hors du périmètre de ce correctif ; une itération coûte ≈ 40 min de suite instrumentée). Itérations 0 / 5.
- Build / tests (Release, couverture) : ✓ green — 9 368 tests, 0 échec.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,2 % | 97,3 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |


### Synchronisation 1

Sonar : analyse non rejouée — la fusion `e43d5614` (synchronisation 1) est le seul code nouveau d'api-mail depuis `522f44f7` (`git rev-list --no-merges` : 0). Les deux côtés ont été analysés dans leur propre task, la résolution a été relue par `/review --code` (passage 3). La table KPI ci-dessus reste celle de l'analyse d'origine.

## Lint log

- /lint-angular : skipped — client-angular non touché.
- /lint-mobile : skipped — client-mobile non touché.

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version.

> ⚠️ **Flaky récurrent → task de stabilisation à ouvrir** : E2E-COMPOSE-001 (angular), 13ᵉ occurrence (`delete-mail-btn`, 15 s).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 42 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts dont 1 flaky, 0 rouge, 0 quarantaine | 3 min 40 s |

- Phases : mobile — montage 114 s (build 49, reset 1, apphost 29, seed 36), suite 41 s, parité 1 s, attente Angular 64 s, démontage 2 s ; angular — backend 116 s, suite 103 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ fix/hpf-task-588-bug-la-boite-detachee-est-signalee-comme (522f44f7)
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

### Synchronisation 1

Rejoué après la fusion `e43d5614` (`--since-base a6e3e82c`), voies mobile et angular sur un montage commun (≈ 139 s pour la voie angular).
Socle + 0 scénarios créés + 0 apportés par la synchronisation (le catalogue n'a pas bougé sur `develop` depuis la base).

**E2E : vert** — porte `gate` = 0, aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) : [angular] E2E-COMPOSE-001, même délai de 15 s au clic sur `delete-mail-btn` (registre de `conventions/e2e.md`). Le rapport de `lane_cache.py` le liste ; la porte rejouée seule ne le reprend pas.

Démontage : aucun conteneur e2e résiduel (seul le Postgres persistant du poste écoute sur 5432).

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/435 — label `awaiting-human-merge`

### Validation finale (2026-12-22) — APPROVED

- Build + tests : vert de /develop réutilisé (`e43d5614`, `green.py check` = 0).
- Diff depuis la dernière approbation (`e43d5614`) : vide — rien à relire.
- DOD : items vérifiés au passage 1 et au `## Develop log` ; recette manuelle dans la PR.
- E2E : vert (après synchronisation). contract_impact : aucun impact (3 consommateurs).
- Synchronisation avec develop : déjà à jour (0 commit apporté depuis la fusion).
- Pas d'EPIC : /tech-writer sauté.

## Merged

- **Date** : 2026-12-23, par `/merge task-588 --i-tested` (HAG, geste humain).
- `api-mail` : PR #435 squash `e6b50c37` (e6b50c37197b4d91fe275a0fde4bc37ce08cbd5a), label `awaiting-human-merge` retiré, branche `fix/hpf-task-588-bug-la-boite-detachee-est-signalee-comme` supprimée (distante ; pas de copie locale sur le poste).
- CI `develop` api-mail : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51273376654
- e2e de nuit : nuit du 2026-12-23 verte.
- Staging : aucune branche de staging (task lancée par `/pilote`).
