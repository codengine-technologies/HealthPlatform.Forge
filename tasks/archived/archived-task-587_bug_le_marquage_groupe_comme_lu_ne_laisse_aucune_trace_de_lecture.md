# task-587 — [BUG] Les marquages groupés (lu, non lu, suivi, non suivi) ne laissent aucune trace

**Repos**: api-mail
**Couloir**: forge-6
**Reprises**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-a9efa88a2fae9735 (P1)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-a9efa88a2fae9735).

> **Périmètre élargi — décision humaine du 2026-12-22.** La vérification du finding sur `develop` (`a6e3e82c`) a montré
> que le défaut touche les **quatre** marquages groupés, pas seulement « lu » : `UpdateEmailsReadStatusAsync`,
> `UpdateEmailsUnReadStatusAsync`, `UpdateEmailsFlaggedStatusAsync` et `UpdateEmailsUnFlaggedStatusAsync`
> (`EmailFlagService.cs:194-262`) n'émettent aucune trace, et les quatre routes `PUT …/emails/bulk/status/{read|unread|flagged|unflagged}`
> de `MailController.cs` (1407, 1446, 1485, 1524) déclarent pourtant `[TracedInCode]`. Le déplacement groupé
> (`bulk/move`) est tracé (`ImapFolderService.cs:774-811`) et reste hors périmètre. Le garde d'architecture
> `EveryActionDeclaredTracedInCode_IsTracedInProductionSources` ne l'a pas vu : il vérifie seulement que l'acte est émis
> quelque part dans le code, et le geste individuel suffit à le satisfaire. Son renforcement fait partie de la task
> (règle d'or 1).

## Titre
[BUG] Les marquages groupés (lu, non lu, suivi, non suivi) ne laissent aucune trace

## Sévérité
MAJOR — Démontré en mémoire — toute la trace du lot manque à la frontière du service d’audit. Risque en boîte partagée — le médecin pourrait voir les deux messages lus sans pouvoir retrouver dans le journal qui les a marqués. Aucun courrier perdu démontré.

## Fonctionnalité concernée
Messages — Tout sélectionner, puis marquer lu, non lu, suivi ou non suivi en masse hors recherche (E2E-MAIL-002) (api-mail)

## Description du problème
En ligne, hors recherche, appliquer « Lu » aux deux messages non lus sélectionnés dans le même dossier.

Le contrôleur annonce deux messages marqués lus. Le journal de test n’a reçu aucun événement pour cette opération.

Les trois autres gestes groupés (non lu, suivi, non suivi) passent par le même chemin sans trace : leur geste individuel émet
`MailFlagChange` (`EmailFlagService.cs:180`), leur lot n’émet rien.

## Impact utilisateur et métier
Démontré en mémoire — toute la trace du lot manque à la frontière du service d’audit. Risque en boîte partagée — le médecin pourrait voir les deux messages lus sans pouvoir retrouver dans le journal qui les a marqués. Aucun courrier perdu démontré.

## Prérequis de reproduction
Recette manuelle non exécutée. Boîte partagée de démonstration en ligne, journal actif et consultable, deux messages synthétiques non lus visibles dans INBOX et un troisième pour la lecture témoin.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la liste web hors recherche, ouvrir le troisième message et vérifier sa lecture dans le Journal d’audit.
2. Afficher uniquement les deux non-lus et activer « Mode sélection ».
3. Cliquer sur « Tout », vérifier que deux messages sont sélectionnés puis cliquer sur « Lu ».
4. Après le succès du PUT et la vidange de la file d’audit, actualiser le Journal d’audit de la même boîte et rechercher les lectures à l’heure du geste.

## Résultat observé
Le contrôleur annonce deux messages marqués lus. Le journal de test n’a reçu aucun événement pour cette opération.

## Résultat attendu
Le journal permet de rattacher le passage à lu des deux messages à la personne qui a effectué la sélection, sans nouvelle lecture du témoin.

## Critères d'acceptation
- Le lot « lu » réussi renvoie 2 et produit une trace `MailRead`. Les lots « non lu », « suivi » et « non suivi » produisent une trace `MailFlagChange`.
- Chaque trace de lot est imputée à la personne qui a agi (RPPS, nom PSC, rôle, boîte) et permet de retrouver chaque message du lot.
- Un lot de N messages ne produit pas N lignes de journal : une trace par lot, sur le modèle de `FolderActionService.Trace` (`FolderActionService.cs`, champs `MailIds`, `RequestedCount`, `IgnoredCount`, `FailedCount`).
- Les gestes individuels restent tracés comme avant. Un appel vide au service renvoie 0 sans événement.
- Le garde d'architecture échoue pour une action marquée `[TracedInCode]` dont ni l'action ni les services qu'elle appelle n'émettent l'acte déclaré.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.MarquageLuGroupeEnLigneEmetUneTraceDeLecture dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..367a9e1e
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,96 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.Application;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterTests
+{
+    private sealed class Journal : IAuditService
+    {
+        public List<AuditActionType> Actions { get; } = [];
+
+        public void Trace(AuditActionType actionType, Action<MssAuditTrace> configure)
+        {
+            configure(new MssAuditTrace());
+            Actions.Add(actionType);
+        }
+    }
+
+    [Fact]
+    public async Task MarquageLuGroupeEnLigneEmetUneTraceDeLecture()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        mode.CanModifyFlags.Returns(true);
+        var user = new UserContextInfo { IsOnlineMode = true, MailboxRole = MailboxRole.Member };
+        var journal = new Journal();
+        var mails = Substitute.For<IMailRepository>();
+        var nonLus = new HashSet<uint> { 7, 8, 9 };
+        mails.UpdateEmailReadStatus("INBOX", Arg.Any<uint>()).Returns(call =>
+        {
+            nonLus.Remove(call.Arg<uint>());
+            return Task.CompletedTask;
+        });
+        mails.GetMailAuditSnapshotAsync("INBOX", Arg.Any<uint>())
+            .Returns(call => new MailAuditSnapshot(null, $"message-test-{call.Arg<uint>()}", null, null));
+        var propagation = Substitute.For<IFlagPropagationService>();
+        propagation.EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", Arg.Any<uint>(), Arg.Any<CancellationToken>())
+            .Returns(Result.Success());
+        var flags = new EmailFlagService(mails, journal, propagation);
+        var imap = Substitute.For<IImapService>();
+        var providers = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, mails, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(Substitute.For<IFolderRepository>(), mails, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var controller = new MailController(
+            NullLogger<MailController>.Instance, new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            Substitute.For<IResilientCacheService>(), Substitute.For<IFeatureFlagService>(), mode,
+            Substitute.For<IPendingActionService>(), providers, Substitute.For<IMdnService>(), flags,
+            Substitute.For<IImapFolderService>(), Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), journal, mails, user)
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() }
+        };
+
+        Assert.True(mode.IsOnlineMode);
+        Assert.True(controller.ModelState.IsValid);
+        var individuel = await controller.UpdateReadStatusAsync("INBOX", 9, ct);
+        var succes = Assert.IsType<OkObjectResult>(individuel);
+        Assert.Equal(200, succes.StatusCode);
+        Assert.Contains(AuditActionType.MailRead, journal.Actions);
+        journal.Actions.Clear();
+
+        var vide = await flags.UpdateEmailsReadStatusAsync("INBOX", [], ct);
+        Assert.True(vide.IsSuccess);
+        Assert.Equal(0, vide.Value);
+        Assert.Empty(journal.Actions);
+        Assert.Contains(7u, nonLus);
+        Assert.Contains(8u, nonLus);
+        Assert.DoesNotContain(9u, nonLus);
+
+        var lot = await controller.UpdateEmailsReadStatusAsync("INBOX", [7, 8], ct);
+        var resultat = Assert.IsType<OkObjectResult>(lot);
+        Assert.Equal(200, resultat.StatusCode);
+        var nombre = Assert.IsType<int>(resultat.Value);
+        Assert.Equal(2, nombre);
+        Assert.Empty(nonLus);
+        await propagation.Received().EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", 7, Arg.Any<CancellationToken>());
+        await propagation.Received().EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", 8, Arg.Any<CancellationToken>());
+        Assert.Contains(AuditActionType.MailRead, journal.Actions);
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.MarquageLuGroupeEnLigneEmetUneTraceDeLecture`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Contains() Failure: Item not found in collection
Collection: []
Not found:  MailRead ».

## Analyse technique
Dans api-mail, src/Api/Controllers/V1/MailController.cs:1430 appelle src/Application/Services/Implementation/EmailFlagService.cs:194-208 puis 276-290. Le chemin individuel émet MailRead à la ligne 85. Le Fact appelle directement le contrôleur et le service réels, avec IMailRepository et IFlagPropagationService simulés et un IAuditService collecteur. Le contrôle individuel vérifie ce collecteur avant sa remise à zéro. L’échec final établit l’absence d’appel pour le lot. Aucun transport HTTP, écran, serveur de courrier, auteur réel ou stockage persistant exercé. Les branches Angular et mobile ont été reliées par lecture du code. CODE-061 concerne un autre chemin, individuel et hors ligne.

Contrat vérifié dans Règle 14 du brief. api-mail/src/Api/Controllers/V1/MailController.cs:1407-1413 déclare MailRead pour ce PUT. api-mail/src/Api/Audit/AuditAttributes.cs:153-163 impose l’émission à l’action ou à un service appelé. api-mail/src/Application/Services/Implementation/AuditService.cs:103-140 décrit l’imputation.. Invariant — Une sélection effectivement passée à lu doit donner lieu à une trace MailRead imputable à la personne qui a agi. Le test vérifie le minimum, la présence d’au moins une telle émission pour le lot.

## Pistes de correction
Émettre une trace par lot dans `EmailFlagService` (ou dans `EnqueueBulkFlagChangeAsync`), sur le modèle de
`FolderActionService.Trace` : acte, dossier, identifiants des messages, nombre demandé et nombre en échec. Le succès de la
trace dit ce qui s’est réellement passé (ordres enregistrés pour propagation, comme le geste individuel depuis task-230).
Pour le garde, relier chaque action `[TracedInCode]` aux méthodes de service qu’elle appelle et vérifier que l’acte déclaré
est émis sur ce chemin, au lieu de chercher le mot dans tout le code.

## Recette après correction
1. Sur la recette web, le journal permet d’identifier la personne et les deux messages du lot réussi, pour chacun des quatre gestes (lu, non lu, suivi, non suivi). 2. Le témoin reste associé à sa seule lecture individuelle. 3. Le contrôle de lot vide ne crée aucune lecture. 4. La sélection en recherche conserve ses traces sans doublon.

## Traçabilité
Finding BH-a9efa88a2fae9735, investigation b57c861fb3834970bb496ab6d3b35e9f, unité 0118f63f99c1c39775ce508072ed0c02f7298b8ba52418a787711a8961823328, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/b57c861fb3834970bb496ab6d3b35e9f.json.

## Objectif
Le journal permet de rattacher chaque marquage groupé (lu, non lu, suivi, non suivi) de chaque message du lot à la personne qui a effectué la sélection, sans nouvelle lecture du témoin. Le garde d'architecture refuse désormais une action déclarée tracée qui ne l'est pas.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.MarquageLuGroupeEnLigneEmetUneTraceDeLecture, prouver le rouge initial et le vert après correction.
- [ ] Tests unitaires d'`EmailFlagService` pour les quatre lots : une trace par lot, acte attendu (`MailRead` ou `MailFlagChange`), messages du lot, lot vide sans trace, échec de mise en file reflété dans la trace.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Test d'intégration de bout en bout pour chacune des quatre routes `PUT /api/v1/mail/folders/{folder}/emails/bulk/status/{read|unread|flagged|unflagged}` : après le lot, `GET api/v1/audit/traces` rend la trace du lot au nom de la personne réelle avec les messages du lot (happy path + 1 cas d'échec), vue rouge (règle 1b).
- [ ] Garde d'architecture renforcé : vu rouge sur `develop` (il doit nommer au moins les quatre routes groupées), vert après correction, et il ne signale aucune autre action à tort.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.api.tests.BugHunterTests.MarquageLuGroupeEnLigneEmetUneTraceDeLecture'

Recette manuelle non exécutée. Boîte partagée de démonstration en ligne, journal actif et consultable, deux messages synthétiques non lus visibles dans INBOX et un troisième pour la lecture témoin.

1. Dans la liste web hors recherche, ouvrir le troisième message et vérifier sa lecture dans le Journal d’audit.
2. Afficher uniquement les deux non-lus et activer « Mode sélection ».
3. Cliquer sur « Tout », vérifier que deux messages sont sélectionnés puis cliquer sur « Lu ».
4. Après le succès du PUT et la vidange de la file d’audit, actualiser le Journal d’audit de la même boîte et rechercher les lectures à l’heure du geste.

1. Sur la recette web, le journal permet d’identifier la personne et les deux messages du lot réussi. 2. Le témoin reste associé à sa seule lecture individuelle. 3. Le contrôle de lot vide ne crée aucune lecture. 4. La sélection en recherche conserve ses traces sans doublon.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-587.md.

Empreinte BugHunter a9efa88a2fae9735ebde5da5c1abde914cc5cde43a3d15609227a4927d89bff8

## Branches
- `api-mail` (pushed) : fix/hpf-task-587-bug-le-marquage-groupe-comme-lu-ne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-587-bug-le-marquage-groupe-comme-lu-ne

## Timings

*(généré par `tools/timing/report.sh --task task-587 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 37 s | — | — | — | — |
| /develop | ok | 59 min 03 s | 17 (6 min 35 s) | 19 (1 h 44 min) | — | api-mail 17B/19T, reprise 1 |
| /review-code | ok | 6 min 04 s | — | — | — | — |
| /sonar | ok | 40 min 06 s | 1 (1 min 04 s) | 5 (36 min 04 s) | 2 (1 min 34 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 32 s | — | — | — | e2e ×2 (3 min 09 s) |
| /review | ok | 37 min 11 s | 1 (1 min 14 s) | 1 (33 min 16 s) | — | api-mail 1B/1T |
| **Total cycle** | | **2 h 26 min** | **19 (8 min 53 s)** | **25 (2 h 54 min)** | **2 (1 min 34 s)** | |

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change — Interop published : no interop change
- Serena : non utilisé (serveur encore en connexion au démarrage), repli git grep (appelants de `UpdateEmailsReadStatusAsync` et de `GetMailAuditSnapshotAsync`, implémentations de `IMailRepository`)
- Commits :
  - api-mail : 5e683e39 fix(mail): le marquage groupé comme lu trace une lecture par message (task-587)
  - api-mail : 1c45e2e6 refactor(mail): simplify pass (/simplify) — task-587
- Correctif : `EmailFlagService.UpdateEmailsReadStatusAsync` (route `PUT …/emails/bulk/status/read`) trace un `MailRead` par message, par le même `TraceMailRead` que le geste unitaire (imputé par `AuditService` à la personne de la requête). Un échec de mise en file trace l'échec du message concerné, puis s'arrête comme avant. « Traité ⇒ lu » (`MailHandlingService.MarkReadAsync`, task-454), qui trace déjà `MailMarkedHandled`, passe par la nouvelle `UpdateEmailsReadStatusWithoutReadTraceAsync` : son journal ne change pas (pas de seconde trace par message).
- Endpoints dont la réponse ou l'effet change (lus sur le diff) : `PUT /api/v1/mail/folders/{dossier}/emails/bulk/status/read` seul (effet : le journal). `POST /mail/bulk-actions` (recherche) passe par le geste unitaire : inchangé. Les gestes « traité » : inchangés (variante sans trace).
- Tests (règle 1b) :
  - Intégration, pile réelle (TestServer, Postgres, Dovecot, vrai `AuditService` jusqu'au journal relu par le titulaire) : `FolderOperationsEndToEndTests.TheDelegateMarksTwoMessagesRead_EachIsReadInBase_AndTheJournalHoldsOneReadPerMessageInTheDelegatesName` (200, corps `2`, base, deux `MailRead` au nom du délégataire avec dossier et objet, aucun pour le message hors sélection) ; **vu rouge sur le code d'avant** (`Expected: [1, 2] / Actual: []`, BulkRead.cs:46).
  - Intégration, échecs : `AnEmptySelectionIsZeroWithoutTrace_AndAnOversizedOneIs400ProblemJson_NothingReadNorTraced` ; **vu rouge par mutation M2** (une trace posée sur le lot vide → `Assert.DoesNotContain` rouge, BulkRead.cs:81).
  - BugHunter : `BugHunterTests.MarquageLuGroupeEnLigneEmetUneTraceDeLecture` repris tel quel ; **vu rouge** sur a6e3e82c (`Not found: MailRead`), vert après.
  - Unitaires `EmailFlagServiceCoverageTests` : lot tracé par message (champs du cliché), échec en cours de lot (trace de l'échec, rien après), lot vide sans trace, variante sans trace (base + file, aucune trace). Mutations : M1 trace du lot retirée → 2 rouges ; M2 trace sur lot vide → rouge ; M3 « traité » rebasculé sur la variante tracée → 2 rouges `MailHandlingServiceTests`. Toutes restaurées, recompilées.
- `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact (avertissement de lecture tolérante préexistant) ; client-angular aucun impact (idem).
- Contrôles mécaniques §Q 2b : aucun hit après réécriture de deux commentaires (« ; » → « . », S125).
- Local build / test : ✓ api-mail — build 0 erreur 0 avertissement ; suite complète 9 373 réussis, 19 ignorés, 0 échec (intégration 1 682/1 700, 32 min), rejouée après la passe qualité.
- Passe qualité (/simplify, 4 relectures) :
  - Applied & committed : api-mail, 6 fichiers (1c45e2e6) — une seule boucle de mise en file (`EnqueueBulkFlagChangeAsync` reçoit un rappel par message, `CancellationToken` gardé en dernier, CA1068), clichés d'audit du lot lus en une requête (`IMailRepository.GetMailAuditSnapshotsAsync`, 2 requêtes au lieu de 2 par UID ; la lecture unitaire la réutilise, doublon d'UID sans génération toléré comme l'ancien `FirstOrDefault`), `Trace` = `Assert.Single(Traces)`, `ReadUidsAsync` réutilisé, objet du message affirmé dans le journal.
  - Écarté : paramètre booléen `traceRead` au lieu d'une méthode nommée (moins lisible au site d'appel) ; factorisation des cinq méthodes de lot (hors du défaut).
- Constaté hors périmètre (un seul défaut par task) : `bulk/status/unread|flagged|unflagged` ne tracent toujours rien en ligne. Consigné dans `conventions/csharp.md` (`action-groupee-tracee-par-objet`, Occurrences 2) pour `/po`.
- Prévention (règle d'or) : `conventions/csharp.md`, entrée `action-groupee-tracee-par-objet` mise à jour (le défaut y était décrit depuis task-448 sans task : « un défaut connu se corrige ou devient une task »).
- Parcours e2e : aucun parcours médecin modifié (aucun écran, aucune réponse visible changée) : pas de scénario versionné.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- DOD self-check : 5/5 — rouge/vert BugHunter ✓, branches unitaires + suite ✓, intégration succès + échec rouge puis vert ✓, e2e sans objet ✓, prévention ✓
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-587 --code

### Reprise 1 après /review

- Cause de la reprise : le premier passage avait lu le task file d'avant l'élargissement humain (015292af). Les quatre routes groupées sont désormais traitées.
- Commit : api-mail fa1ab9f3 fix(mail): les quatre marquages groupés laissent une trace par lot (task-587)
- Serena : indisponible (non chargé dans la session), repli git grep (appelants de `UpdateEmails*StatusAsync`, implémentations de `IMailRepository`, actions `[TracedInCode]`).
- B1 + B2 — `EmailFlagService` : read, unread, flagged et unflagged passent par `MarkAndTraceBatchAsync`. Une seule trace par lot (`MailRead` pour read, `MailFlagChange` pour les trois autres), sur le modèle de `FolderActionService.Trace` : `MailIds` (identifiants locaux, lus en une requête par `IMailRepository.GetMailIdsAsync`), `RequestedCount`, `IgnoredCount` (message inconnu en base), `FailedCount` (non mis en file), `Success`, `FolderPath`, requête `STORE n UID ±FLAGS`. Lot vide : 0, sans écriture ni trace. Échec de mise en file : arrêt comme avant, trace en échec avec ce qui a été mis en file. Les gestes unitaires reprennent le code de `develop` (inchangés). « Traité ⇒ lu » garde la variante sans trace. `GetMailAuditSnapshotsAsync` du premier passage est retiré.
  - Unitaires `EmailFlagServiceCoverageTests` (théories sur les quatre gestes) : une trace nommant chaque message, lot vide sans trace ni écriture, refus en cours de lot, message inconnu compté ignoré. Mutations, toutes rouges puis restaurées (`cmp` avec la sauvegarde) : M1 trace du lot retirée → 9 rouges ; M2 `FailedCount = 0` → 5 rouges ; M3 trace sur lot vide → 4 rouges ; M4 `IgnoredCount = 0` → 1 rouge.
  - Intégration, pile réelle (TestServer, Postgres, Dovecot, vrai `AuditService`, journal relu) : `TheDelegateMarksTwoMessages_TheBaseHoldsIt_AndTheJournalHoldsOneBatchTraceNamingThemInTheDelegatesName` × 4 routes (base, une trace de l'acte, `MailIds` = identifiants en base, comptes 2/0/0, auteur délégataire, pas un acte système) ; **vu rouge sur les sources de `develop`** ×4 (`Assert.Single`, aucune trace de lot). `AnEmptySelectionIsZeroWithoutTrace_AndAnOversizedOneIs400ProblemJson_NothingChangedNorTraced` × 4 ; **vu rouge par mutation M3** ×4.
- B3 — garde `EveryControllerActionIsTracedTests.Paths.cs` : `EveryActionDeclaredTracedInCode_EmitsTheActOnItsOwnCallPath` suit le chemin d'appel de chaque action `[TracedInCode]` (syntaxe Roslyn : receveurs résolus par type, implémentations d'interface, initialiseurs de champs, homonymes non résolus suivis jusqu'à 3 définitions). **Vue rouge sur les sources de `develop`** : elle nomme exactement les quatre routes `MailController` bulk/status. Verte après, sans faux positif. Exception connue nommée, avec sa raison : `ConnectionController.ProcessPendingActionsAsync` (rejeu hors ligne, `MailMove` et `MailFlagChange` non tracés, CODE-061) ; une exception périmée fait aussi rougir la garde. Test synthétique `ThePathScan_FlagsAnActionWhoseServiceDoesNotTrace_AndAcceptsOneWhoseServiceDoes`.
- Prévention : `conventions/csharp.md`, entrée `action-groupee-tracee-par-objet` mise à jour (les quatre routes corrigées, une trace par lot, la garde suit le chemin de l'action).
- `contract_impact.py check` : 0, aucun impact pour api-mcp, client-mobile et client-angular (aucun champ ni route changés).
- Local build / test : ✓ api-mail — build 0 erreur 0 avertissement ; suite complète 9 373 réussis, 19 ignorés, 0 échec (intégration 1 688/1 706, 32 min 39 s). Seul un commentaire XML de `IEmailFlagService` a changé après la suite : rebuild vert avant le commit.
- Passe qualité §Q : non rejouée (mode reprise).
- Green marked : api-mail fa1ab9f3 (`Tools/green/green.py`)
- Next step : /review task-587 --code

## Sonar log

- Analyse : SonarQube 26.12 (`sonar.token`), api-mail fa1ab9f3, build Release + cinq suites avec couverture OpenCover (9 373 réussis, 19 ignorés, 0 échec).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,9 %. 0 issue sur le nouveau code, et 0 issue ouverte sur les 11 fichiers C# de la task. `EmailFlagService.cs` couvert à 100 %, `GetMailIdsAsync` (MailRepository) entièrement couvert.
- Phase 1 — Issues fixées : 0. Tests ajoutés : 0 (rien à couvrir).
- Phase 2 (legacy) : non jouée (best-effort). La dette historique n'est pas touchée par la task.
- Hotspots à revoir : 0.
- Build / tests : ✓ green (vert marqué par /sonar)
- `conventions/csharp.md` : rien à consigner (aucune correction manuelle).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,7 % | 96,9 % | +0,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer` (indépendant). Serena : indisponible (non chargé dans ce passage), repli git grep.
- `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- 4b : aucun parcours médecin modifié, catalogue e2e inchangé.
- Cause : `/develop` a codé sur la version du task file d'avant l'élargissement humain du 2026-12-22 (commit 015292af). `pull.sh` n'avait pas avancé le plan de contrôle (`metrics/timings.jsonl` modifié en local), et `/start` a lu le task file avant que `lane.sh claim` ne fusionne `origin/develop`.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| bulk/status/read tracé au nom du délégataire | `FolderOperationsEndToEndTests.TheDelegateMarksTwoMessagesRead…` | rouge sur le code d'avant (une trace par message : à repasser en trace par lot) |
| read, lot vide / trop grand | `AnEmptySelection…` | mutation M2 |
| bulk/status/unread, flagged, unflagged | aucun | ❌ |
| garde d'architecture | aucun | ❌ |

#### À corriger par la reprise
- B1 — `EmailFlagService.UpdateEmailsUnReadStatusAsync`, `UpdateEmailsFlaggedStatusAsync`, `UpdateEmailsUnFlaggedStatusAsync` : aucune trace. Une trace `MailFlagChange` par lot, imputée à la personne, avec les messages du lot ; tests d'intégration des trois routes (succès + échec), vus rouges.
- B2 — le lot « lu » trace un `MailRead` par message : le critère d'acceptation exige une trace par lot, sur le modèle de `FolderActionService.Trace` (`MailIds`, `RequestedCount`, `IgnoredCount`, `FailedCount`), échec de mise en file reflété dans la trace. Reprendre tests unitaires et d'intégration.
- B3 — garde d'architecture `EveryActionDeclaredTracedInCode_IsTracedInProductionSources` à renforcer : relier chaque action `[TracedInCode]` aux méthodes de service qu'elle appelle ; vu rouge sur `develop` (nomme au moins les quatre routes groupées), vert après, sans faux positif.
- Prévention à reprendre : l'entrée `action-groupee-tracee-par-objet` de `conventions/csharp.md` renvoie les trois routes à `/po` ; elles sont corrigées ici.

#### Arbitrage humain
- aucun

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

- Relecteur : `reviewer` (indépendant). Serena : utilisé (6 recherches), complété par git grep (`GetMailIdsAsync`, lecteurs de `MailRead` / `MailIds`).
- approved at : api-mail fa1ab9f3
- Diff de la reprise lu en premier : rien de cassé. Appelants des quatre `UpdateEmails*StatusAsync` (seulement `MailController` et un relais), « traité ⇒ lu » sans double trace, gestes unitaires revenus au code de `develop`, méthodes du passage 1 retirées sans référence restante, simulateur cohérent, accès à la base inchangé (règle 14).
- `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- 4b : aucun parcours médecin modifié, catalogue e2e inchangé.
- B1, B2, B3 et la prévention : corrigés.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| bulk/status/read : une trace `MailRead` du lot, au nom du délégataire, `MailIds` = identifiants en base, comptes 2/0/0 | `TheDelegateMarksTwoMessages_…` (read) | rouge sur `develop` |
| bulk/status/unread, flagged, unflagged : idem, avec `MailFlagChange` | idem × 3 | rouge sur `develop` × 3 |
| Lot vide → 0 sans trace ; lot trop grand → 400 problem+json, rien changé ni tracé | `AnEmptySelectionIsZeroWithoutTrace_…` × 4 | mutation M3 × 4 |
| Refus de mise en file reflété dans la trace | unitaire `ABatch_QueueRefusedMidway_…` × 4 (non provocable par HTTP sans simuler la couche) | mutation M2 |
| Garde d'architecture | `EveryActionDeclaredTracedInCode_EmitsTheActOnItsOwnCallPath` | rouge sur `develop`, nomme les quatre routes |

#### Suggestions (non bloquantes)
- `EmailFlagService.cs:312` : un lot qui répète un UID le nomme deux fois dans `MailIds` et compte `RequestedCount = 2` (le contrôleur ne dédoublonne pas).
- `EmailFlagService.cs:259` : si `GetMailIdsAsync` lève une exception après la mise en file, le lot part sans trace (500). Le cas est peu probable.
- Consigne `action-groupee-tracee-par-objet` : elle disait encore « jamais une trace agrégée ». **Corrigée dans ce passage** : exception nommée pour les routes par UID, et le compteur nomme les quatre routes.
- Le rejeu hors ligne `ConnectionController.ProcessPendingActionsAsync` (`MailMove` et `MailFlagChange` non tracés) est l'exception connue de la garde, rattachée à CODE-061. Ce rattachement est inexact : il lui faut sa propre ligne au registre ou une task, à décider par l'humain.

#### Arbitrage humain
- aucun

## E2E log

Socle + 0 scénarios créés (aucun scénario ajouté ni monté de version : la task ne change aucun parcours médecin).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 7 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | socle vert | 184 s |

- Phases : mobile — montage build 27 s + reset 1 s + apphost 53 s + seed 44 s, suite 46 s, parité 0,4 s, démontage 2 s ; angular — backend partagé 126 s, suite 57 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par rapport à origin/develop)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun écran touché)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)



**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 3 (validation finale) — APPROVED

- Build + tests : vert de /sonar à fa1ab9f3, puis fusion d'`origin/develop` sans conflit (task-584, task-586, aucun fichier en commun). Rejoués sur la fusion 82040ce1 : build 0 erreur 0 avertissement, suite complète 9 389 réussis, 19 ignorés, 0 échec.
- Diff postérieur à l'approbation (fa1ab9f3) : aucun commit de /sonar ni de lint, rien à relire.
- DOD : 8/8. Règle 1b : la table du passage 2 tient. E2E : vert, socle + 0 scénario créé. `contract_impact.py check` : 0.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/434 [label: awaiting-human-merge]

## Merged

- **Date** : 2026-12-23, par `/merge task-587 --i-tested` (HAG, geste humain).
- `api-mail` : PR #434 squash `6a6ab174` (6a6ab174513623065c3a9acaba327592f8e7a62f), label `awaiting-human-merge` retiré, branche `fix/hpf-task-587-bug-le-marquage-groupe-comme-lu-ne` supprimée (distante ; pas de copie locale sur le poste).
- CI `develop` api-mail : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51269120732
- e2e de nuit : nuit du 2026-12-23 verte.
- Staging : aucune branche de staging (task lancée par `/pilote`).
