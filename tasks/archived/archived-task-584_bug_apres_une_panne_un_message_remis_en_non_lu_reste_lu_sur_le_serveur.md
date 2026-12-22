# task-584 — [BUG] Après une panne, un message remis en non lu reste lu sur le serveur

**Repos**: api-mail
**Reprises**: 1
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-f77d3aa91b3f40ee (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-f77d3aa91b3f40ee).

## Titre
[BUG] Après une panne, un message remis en non lu reste lu sur le serveur

## Sévérité
MINOR — Écart démontré entre le dépôt local simulé et le dossier IMAP simulé. Le médecin pourrait ne plus retrouver ce message dans les non-lus du tableau de bord. Aucun écran ni serveur réel n’a été testé. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Messages — marquer un message lu puis non lu en ligne (E2E-MAIL-001) (api-mail)

## Description du problème
La commande qui marque le message lu réussit. La fermeture du dossier échoue ensuite. Le médecin le remet en non lu avant le prochain passage de synchronisation.

Malgré le succès des deux gestes, le message reste lu dans le dossier simulé après le rejeu de la file.

## Impact utilisateur et métier
Écart démontré entre le dépôt local simulé et le dossier IMAP simulé. Le médecin pourrait ne plus retrouver ce message dans les non-lus du tableau de bord. Aucun écran ni serveur réel n’a été testé. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Banc de test en ligne, propagation en arrière-plan, file vide. Dans la boîte de réception INBOX, un seul message synthétique du jour, UID 42, déjà répondu et non lu. Pouvoir simuler une erreur de fermeture et différer la synchronisation périodique.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la liste de réception, marquer le message lu et laisser la propagation poser Seen.
2. Faire échouer uniquement la fermeture du dossier qui suit cette écriture, puis laisser finir ce traitement.
3. Avant la prochaine synchronisation, choisir « Marquer comme non lu » sur la même ligne, sans nouvelle panne.
4. Laisser finir la propagation et lancer une passe de synchronisation. Comparer les états local et IMAP sans rouvrir le message.
5. Après expiration du cache, vérifier les non-lus du tableau de bord.

## Résultat observé
Malgré le succès des deux gestes, le message reste lu dans le dossier simulé après le rejeu de la file.

## Résultat attendu
Le message est non lu des deux côtés et reste marqué répondu. Il doit figurer parmi les non-lus du jour dans ces conditions.

## Critères d'acceptation
Après la passe, IsRead est faux, Seen est absent et Answered reste présent sur le même UID. Sur le banc avec écran, la liste actualisée des non-lus du jour contient cet UID.

## Preuve automatisée
Test mss.mail.application.tests.BugHunterTests.NonLuApresEchecDeFermetureDuDossier dans tests/mss.mail.application.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.application.tests/BugHunterTests.cs b/tests/mss.mail.application.tests/BugHunterTests.cs
new file mode 100644
index 00000000..6b531c83
--- /dev/null
+++ b/tests/mss.mail.application.tests/BugHunterTests.cs
@@ -0,0 +1,156 @@
+using Ardalis.Result;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Services.Background;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.Domain.Entities.MailDb;
+
+namespace mss.mail.application.tests;
+
+public class BugHunterTests
+{
+    [Fact]
+    public async Task NonLuApresEchecDeFermetureDuDossier()
+    {
+        const string dossier = "INBOX";
+        const uint uid = 42;
+        var ct = TestContext.Current.CancellationToken;
+        var localLu = false;
+        using var mails = Substitute.For<IMailRepository>();
+        mails.When(m => m.UpdateEmailReadStatus(dossier, uid)).Do(_ => localLu = true);
+        mails.When(m => m.UpdateEmailUnReadStatus(dossier, uid)).Do(_ => localLu = false);
+
+        var serveur = MessageFlags.Answered;
+        var panneDemandee = false;
+        var panneObservee = false;
+        var folder = Substitute.For<IMailFolder>();
+        folder.When(f => f.StoreAsync(Arg.Any<IList<UniqueId>>(), Arg.Any<IStoreFlagsRequest>(), ct))
+            .Do(call =>
+            {
+                if (!call.Arg<IList<UniqueId>>().Any(id => id.Id == uid)) return;
+                var ordre = call.Arg<IStoreFlagsRequest>();
+                serveur = ordre.Action switch
+                {
+                    StoreAction.Add => serveur | ordre.Flags,
+                    StoreAction.Remove => serveur & ~ordre.Flags,
+                    _ => ordre.Flags
+                };
+            });
+        folder.CloseAsync(false, ct).Returns(_ =>
+        {
+            if (!panneDemandee) return Task.CompletedTask;
+            panneDemandee = false;
+            panneObservee = true;
+            return Task.FromException(new IOException("Fermeture interrompue"));
+        });
+
+        using var client = Substitute.For<IImapClientWrapper>();
+        client.GetFolderAsync(dossier, ct).Returns(folder);
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(ct).Returns(Result<IImapClientWrapper>.Success(client));
+        var sessions = Substitute.For<IMailClientSessionManager>();
+        sessions.AcquireLockAsync(Arg.Any<UserContextInfo>(), Arg.Any<string>(), Arg.Any<ILogger>(),
+                ct, Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(c => ImapLockScope.AcquireAsync(sessions, c.ArgAt<UserContextInfo>(0),
+                c.ArgAt<string>(1), c.ArgAt<ILogger>(2), ct));
+        var cache = Substitute.For<IResilientCacheService>();
+        cache.RemoveAsync(Arg.Any<string>(), ct).Returns(true);
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        using var depot = DepotEnMemoire();
+        var services = Substitute.For<IServiceProvider>();
+        var log = NullLogger<FlagPropagationService>.Instance;
+        services.GetService(typeof(UserContextInfo)).Returns(new UserContextInfo());
+        services.GetService(typeof(IPendingActionRepository)).Returns(depot);
+        services.GetService(typeof(IImapConnectionService)).Returns(connexion);
+        services.GetService(typeof(IMailClientSessionManager)).Returns(sessions);
+        services.GetService(typeof(IResilientCacheService)).Returns(cache);
+        services.GetService(typeof(ILogger<FlagPropagationService>)).Returns(log);
+
+        var travaux = new Queue<Func<IServiceProvider, CancellationToken, Task>>();
+        var file = Substitute.For<IBackgroundTaskQueue>();
+        file.When(q => q.Enqueue(Arg.Any<string>(), Arg.Any<Func<IServiceProvider, CancellationToken, Task>>()))
+            .Do(c => travaux.Enqueue(c.Arg<Func<IServiceProvider, CancellationToken, Task>>()));
+        var actions = new PendingActionService(depot, Substitute.For<IImapService>(), mode, services,
+            NullLogger<PendingActionService>.Instance);
+        var propagation = new FlagPropagationService(actions, connexion, sessions, cache, new UserContextInfo(), log, file);
+        services.GetService(typeof(IFlagPropagationService)).Returns(propagation);
+        var etat = new EmailFlagService(mails, Substitute.For<IAuditService>(), propagation);
+
+        async Task<bool> Marquer(bool lu)
+        {
+            var resultat = lu
+                ? await etat.UpdateEmailReadStatusAsync(dossier, uid, ct)
+                : await etat.UpdateEmailUnReadStatusAsync(dossier, uid, ct);
+            while (travaux.TryDequeue(out var travail)) await travail(services, ct);
+            return resultat.IsSuccess;
+        }
+
+        // Témoin sans panne, même dossier, même message déjà répondu.
+        Assert.False(localLu);
+        Assert.Equal(MessageFlags.Answered, serveur);
+        Assert.True(await Marquer(true));
+        Assert.True(serveur.HasFlag(MessageFlags.Seen));
+        Assert.True(await Marquer(false));
+        Assert.False(localLu);
+        Assert.Equal(MessageFlags.Answered, serveur);
+        Assert.Empty(await depot.GetPendingActionsAsync());
+
+        // Seule la fermeture qui suit le premier STORE échoue.
+        panneDemandee = true;
+        Assert.True(await Marquer(true));
+        Assert.True(localLu);
+        Assert.True(serveur.HasFlag(MessageFlags.Seen));
+        Assert.True(panneObservee);
+        Assert.True(await Marquer(false));
+        await actions.ProcessPendingActionsAsync(ct);
+        Assert.False(localLu);
+        Assert.True(serveur.HasFlag(MessageFlags.Answered));
+        Assert.False(serveur.HasFlag(MessageFlags.Seen));
+    }
+
+    private static IPendingActionRepository DepotEnMemoire()
+    {
+        var depot = Substitute.For<IPendingActionRepository>();
+        var lignes = new List<PendingAction>();
+        var numero = 0;
+        IEnumerable<PendingAction> Attentes() => lignes.Where(a => a.Status == PendingActionStatus.Pending);
+        depot.AddAsync(Arg.Any<PendingAction>()).Returns(c =>
+        {
+            var action = c.Arg<PendingAction>();
+            action.Id = new Guid(++numero, 0, 0, new byte[8]);
+            lignes.Add(action);
+            return action.Id;
+        });
+        depot.GetPendingActionsAsync().Returns(_ => Attentes().ToList());
+        depot.FindPendingActionAsync(Arg.Any<string>(), Arg.Any<int?>(), Arg.Any<string>())
+            .Returns(c => Attentes().FirstOrDefault(a => a.FolderPath == c.ArgAt<string>(0)
+                && a.MailUid == c.ArgAt<int?>(1) && a.ActionType == c.ArgAt<string>(2)));
+        depot.GetPendingFlagActionsAsync(Arg.Any<string>(), Arg.Any<string>())
+            .Returns(c => Attentes().Where(a => a.ActionType == c.ArgAt<string>(0)
+                && a.FolderPath == c.ArgAt<string>(1) && a.MailUid.HasValue)
+                .Select(a => (a.Id, (uint)a.MailUid!.Value)).ToList());
+        depot.TryClaimForProcessingAsync(Arg.Any<Guid>()).Returns(c =>
+        {
+            var action = Attentes().FirstOrDefault(a => a.Id == c.Arg<Guid>());
+            if (action is null) return false;
+            action.Status = PendingActionStatus.Processing;
+            return true;
+        });
+        depot.When(d => d.ReturnClaimAsync(Arg.Any<Guid>())).Do(c =>
+        {
+            foreach (var a in lignes.Where(a => a.Id == c.Arg<Guid>() && a.Status == PendingActionStatus.Processing))
+                a.Status = PendingActionStatus.Pending;
+        });
+        depot.DeleteClaimedAsync(Arg.Any<Guid>()).Returns(c =>
+            lignes.RemoveAll(a => a.Id == c.Arg<Guid>() && a.Status == PendingActionStatus.Processing) == 1);
+        depot.DeletePendingActionAsync(Arg.Any<Guid>()).Returns(c =>
+            lignes.RemoveAll(a => a.Id == c.Arg<Guid>() && a.Status == PendingActionStatus.Pending) == 1);
+        return depot;
+    }
+}
```

`dotnet test tests/mss.mail.application.tests --filter FullyQualifiedName=mss.mail.application.tests.BugHunterTests.NonLuApresEchecDeFermetureDuDossier`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.False() Failure
Expected: False
Actual:   True ».

## Analyse technique
Dans api-mail, MailController.cs:1120-1127,1251-1258 délègue à EmailFlagService. Le Fact commence au service. FlagPropagationService.cs:305-316 applique le drapeau avant CloseAsync. Son bloc de gestion des erreurs (334-343) entraîne ReturnClaimAsync (256). PendingActionRepository.cs:261-272 rétablit Pending. PendingActionService.cs:81-88 supprime alors le geste lu et quitte avant l’ajout. Le traitement suivant peut sortir sans commande (FlagPropagationService.cs:231-237). Services applicatifs réels, dépendances de stockage, file de fond et IMAP simulées en mémoire, travaux exécutés en ordre. La panne touche la seule fermeture après écriture. L’échec final porte sur Seen. L’effet éventuel à l’écran se déduit des filtres de ImapService.cs:1115-1121,1423-1426, sous réserve d’une nouvelle lecture serveur. Le contrôle sans panne passe. La requête HTTP, PostgreSQL, les clients et MailReplyRepository ne sont pas exécutés.

Contrat vérifié dans api-mail/src/Application/Services/Interfaces/IFlagPropagationService.cs:10-24,28-32,55-61 (FlagChangeKind.MarkUnread et prise en charge du rejeu) et api-mail/src/Application/Services/Implementation/EmailFlagService.cs:122-140 (UpdateEmailUnReadStatusAsync, concordance de la base et du serveur).. Invariant — Après traitement de la file, le dernier geste « non lu » doit retirer le drapeau de lecture du message sur le serveur et préserver son état « répondu ».

## Pistes de correction
Distinguer une action jamais tentée d’une action dont l’effet est possible, ou garantir la propagation du dernier état demandé en cas d’incertitude.

## Recette après correction
Refaire la recette avec puis sans panne. Dans les deux cas, vérifier que les deux gestes réussissent, que l’état final concorde, que la réponse reste indiquée et qu’une seconde synchronisation ne rétablit pas « lu ». Contrôler aussi le cas où la panne précède l’écriture.

## Traçabilité
Finding BH-f77d3aa91b3f40ee, investigation 4b53494eea324bd796644fc3e869e393, unité 01773b8fda0487554a566bf426e4caddd3dfaa11c0175b901622a275fd927208, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/4b53494eea324bd796644fc3e869e393.json.

## Objectif
Le message est non lu des deux côtés et reste marqué répondu. Il doit figurer parmi les non-lus du jour dans ces conditions.

## Definition of Done
- [ ] Reprendre mss.mail.application.tests.BugHunterTests.NonLuApresEchecDeFermetureDuDossier, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.application.tests --no-restore && dotnet test tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName=mss.mail.application.tests.BugHunterTests.NonLuApresEchecDeFermetureDuDossier

Banc de test en ligne, propagation en arrière-plan, file vide. Dans la boîte de réception INBOX, un seul message synthétique du jour, UID 42, déjà répondu et non lu. Pouvoir simuler une erreur de fermeture et différer la synchronisation périodique.

1. Dans la liste de réception, marquer le message lu et laisser la propagation poser Seen.
2. Faire échouer uniquement la fermeture du dossier qui suit cette écriture, puis laisser finir ce traitement.
3. Avant la prochaine synchronisation, choisir « Marquer comme non lu » sur la même ligne, sans nouvelle panne.
4. Laisser finir la propagation et lancer une passe de synchronisation. Comparer les états local et IMAP sans rouvrir le message.
5. Après expiration du cache, vérifier les non-lus du tableau de bord.

Refaire la recette avec puis sans panne. Dans les deux cas, vérifier que les deux gestes réussissent, que l’état final concorde, que la réponse reste indiquée et qu’une seconde synchronisation ne rétablit pas « lu ». Contrôler aussi le cas où la panne précède l’écriture.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-584.md.

Empreinte BugHunter f77d3aa91b3f40ee42def13c181126034fe0d0b908a9586f1a0e51d6d7570606

## Branches
> **Pré-flight** : bascule de `client-angular` feat/hpf-task-573-composants-de-la-charte-lot-6-audit (task-573 en archived-) → feature/nova-mss-weda-integration @bf95153e.

- `api-mail` (pushed) : fix/hpf-task-584-bug-apres-une-panne-un-message-remis-en — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-584-bug-apres-une-panne-un-message-remis-en


## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - api-mail : 21719b0a fix(mail): un message remis en non lu après une panne n'y reste plus lu sur le serveur — task-584
- Cause : le `STORE` de « lu » est accepté, puis `CloseAsync` échoue. `PropagateFlagsAsync` comptait l'ensemble comme un échec, `ReturnClaimAsync` rendait l'action `Pending` en effaçant `ClaimedAt`, et `QueueActionAsync` (geste « non lu ») supprimait cet opposé « jamais parti » sans rien enfiler.
- Correctif (deux étages) :
  - `FlagPropagationService.CloseAfterStoreAsync` : une panne de la fermeture qui suit un `STORE` accepté est journalisée, la propagation réussit (la ligne réclamée est retirée).
  - `PendingActionService.CancelOppositeNeverSentAsync` + `MayHaveReachedTheServer` : un opposé déjà réclamé (`ClaimedAt` non nul) ou déjà en échec (`RetryCount > 0`) est supprimé, et le geste est enfilé pour rétablir l'état. `PendingActionRepository.ReturnClaimAsync` et `ReleaseStaleClaimsAsync` (gestes) gardent `ClaimedAt`. Aucune migration.
- Tests :
  - `BugHunterTests.NonLuApresEchecDeFermetureDuDossier` repris tel quel : rouge avant correctif (`Assert.False() Failure`, ligne 114, `Seen` encore posé), vert après.
  - Intégration de bout en bout (règle 1b), `FlagPropagationOutageEndToEndTests` : vraies routes `PUT …/status/read` et `…/status/unread`, file de fond drainée, rejeu, PostgreSQL de la boîte, vrai Dovecot. Seul le serveur IMAP est rendu défaillant (`ScriptedImapClientWrapperFactory.FailNextCloseAfterStore` / `LoseNextStoreResponse`, une fois, pour la boîte inscrite) :
    - `UnreadAfterACloseFailure_…` (cas de la fiche) : drapeaux serveur sans `\Seen` et avec `\Answered`, `IsRead` faux en base, UID présent dans `GET …/emails/unread/today`. Vu rouge sur le code d'avant (« drapeaux : Seen, Answered »).
    - `UnreadAfterALostStoreResponse_…` (incertitude complète) : même lecture. Vu rouge sur le code d'avant.
    - `UnreadAfterAnOutageBeforeTheWrite_…` (échec, panne avant l'écriture, deux rejeux) : témoin, vert avant et après.
  - `PendingActionClaimEndToEndTests.AnActionGivenBackOrReleasedAsOrphan_KeepsTheInstantOfItsClaim` (Postgres réel).
  - Unitaires : `FlagPropagationServiceTests` ×2 (fermeture en échec → succès, ligne retirée et non rendue), `PendingActionServiceTests` théorie ×2 (opposé réclamé / déjà en échec → supprimé et geste enfilé). Le test existant « opposé jamais tenté → annulé, rien d'enfilé » reste vert.
- Preuves par mutation (rouge vu, puis restauré par édition inverse) :
  - M1, fermeture rendue fatale : rouges `BugHunterTests` et les 2 unitaires de fermeture. L'intégration « fermeture » reste verte grâce au second étage, c'est attendu.
  - M2, `MayHaveReachedTheServer` toujours faux : rouges la théorie ×2 et l'intégration « réponse de STORE perdue ».
  - M3, `ReturnClaimAsync` efface à nouveau `ClaimedAt` : rouges l'intégration « réponse de STORE perdue » et le test Postgres du marqueur.
- Endpoints dont la réponse ou l'effet change : `PUT /api/v1/mail/folders/{f}/emails/{id}/status/read` et `…/status/unread` (effet serveur après panne), couverts ci-dessus. Aucun contrat modifié.
- Local build / test : build 0 erreur. Suites domain 389, infrastructure 761, api 1 533, application 4 989/4 990, integration 1 684 (18 ignorés préexistants), 0 échec.
  - Instable préexistant, hors diff : `MailClientSessionManagerCoverageTests.AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted_ReleasesItAndThrows`, rouge une fois dans la suite complète, vert 3/3 rejoué seul. Le code du gestionnaire de session n'est pas touché.
  - La première suite complète a été coupée à 30 min par la limite de l'outil pendant la partie intégration, qui a été rejouée seule en entier (33 min 15 s).
- contract_impact.py check : api-mcp aucun impact, client-mobile aucun impact (avertissements de lecture tolérante préexistants), client-angular aucun impact.
- Serena : non utilisé, recherche par git grep.
- Passe qualité (/simplify) : relue sur les quatre axes par l'agent lui-même (la consigne de worker Orca interdit les sous-agents). No change : api-mail. Deux retouches cosmétiques de harnais ont été écartées, faute de valoir une revalidation complète : `AppendMessageAsync` pourrait réutiliser `OpenInboxAsync`, et le motif try/finally des trois tests pourrait être factorisé.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Parcours e2e : aucun parcours médecin modifié, aucun scénario au catalogue (le défaut exige une panne IMAP injectée, couverte par l'intégration).
- Prévention : `conventions/csharp.md`, entrée `effet-possible-apres-panne`.
- DOD self-check : 5/5 (test BugHunter rouge puis vert, unitaires et suite verts, intégration succès/échec rouge puis vert, aucun parcours e2e modifié, prévention consignée)
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-584 --code

### Reprise 1 après /review

- Commit : api-mail 25d916b6 (poussé). Suite complète verte : domain 389, infrastructure 761, api 1 533, application 4 989/4 990, integration 1 686 (18 ignorés préexistants), 0 échec.
- **B1** : l'étage 1 n'avait pas de preuve d'intégration propre. Correctif : `UnreadAfterACloseFailure_…` affirme, juste après `PUT …/status/read` et la fermeture en échec, qu'aucune ligne `pending_actions` ne reste pour l'UID dans la base de la boîte. Preuve : mutation R1 (fermeture rendue fatale), ce test rougit sur `Assert.Equal() Failure` (file non vide), et les 2 unitaires de fermeture aussi.
- **D1** : la décision « jamais tentée » était prise sur la copie lue, pas au moment du `DELETE`. Correctif : nouvelle méthode `IPendingActionRepository.DeleteNeverAttemptedAsync`, un `DELETE` conditionnel (`Pending`, `ClaimedAt IS NULL`, `RetryCount = 0`) arbitré par la base. `CancelOppositeNeverSentAsync` l'essaie d'abord, puis passe à la suppression ordinaire (geste enfilé), puis à `CancelInFlightAsync`. `MayHaveReachedTheServer` est retiré. Test Postgres : `PendingActionClaimEndToEndTests.DeletingANeverAttemptedAction_SparesOneClaimedOnceOrAlreadyFailed`. Preuve : mutation R2 (condition retirée), rougissent le test Postgres (`Assert.False() Failure`) et les deux cas de la théorie d'intégration.
- **D2** : le `catch` de fermeture avalait l'annulation. Correctif : `when (ex is not OperationCanceledException)`. Test : `FlagPropagationServiceTests.PropagateFlagChangeAsync_WhenCancelledDuringTheClose_DoesNotReportSuccessAsync`. Preuve : mutation R3 (filtre retiré), ce test rougit.
- **D3** : la paire suivi / non suivi n'avait pas de test d'intégration. Correctif : `TheOppositeGestureAfterALostStoreResponse_RestoresTheStateOnBothSides_AndKeepsAnswered` devient une théorie : (lu, non lu, `\Seen`, `IsRead`) et (suivi, non suivi, `\Flagged`, `IsImportant`), par les vraies routes `…/status/flagged` et `…/status/unflagged`. Preuve : mutation R2, le cas suivi rougit sur « Le drapeau Flagged doit être retiré sur le serveur (drapeaux : Answered, Flagged) ».
- **D4** : le rouge du test Postgres de l'orpheline n'était pas consigné. Preuve : mutation R4 (`ReleaseStaleClaimsAsync` efface à nouveau `ClaimedAt` des gestes), `AnActionGivenBackOrReleasedAsOrphan_KeepsTheInstantOfItsClaim` rougit sur `Assert.NotNull() Failure`.
- Les mutations sont restaurées par édition inverse à marqueur unique (aucun marqueur restant), et le code est recompilé avant la suite complète et le marqueur vert.
- Auto-relecture du correctif : `DeleteNeverAttemptedAsync` n'a pas d'autre implémentation (seul le dépôt de production, plus les substituts). Les annulations d'envoi (`CancelPendingEmailAsync`) gardent `DeletePendingActionAsync`, inchangé. Le test BugHunter reste vert, son dépôt en mémoire ne configurant pas la nouvelle méthode (repli sur la suppression ordinaire). Deux tests unitaires existants (« opposé jamais tenté ») sont recâblés sur `DeleteNeverAttemptedAsync`.
- contract_impact.py check : aucun impact pour les trois consommateurs.
- Prévention : entrée `effet-possible-apres-panne` de `conventions/csharp.md` complétée : la décision « jamais parti » se prend dans l'ordre SQL.
- Passe qualité : aucun nettoyage appliqué.
- Green marked : api-mail 25d916b6.
- Next step : /review task-584 --code

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/432 — label `awaiting-human-merge`

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer` (indépendant). Revu : api-mail `origin/develop...21719b0a`.
Serena : utilisé (4 recherches, recoupées par git grep) — appelants de `ReturnClaimAsync` (`FlagPropagationService.PropagatePendingBatchAsync`, `PendingActionService.TryProcessActionAsync`) et de `QueueActionAsync` (`MailController` lu / non lu / suivi / non suivi / suppression / envoi, `ConversationService`, `DraftService`, `FlagPropagationService`), sans régression trouvée.

contract_impact.py check : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.

Règle 1b (comportement → test → preuve rouge) :
- Non lu après échec de fermeture → `FlagPropagationOutageEndToEndTests.UnreadAfterACloseFailure_…` → rouge sur le code d'avant.
- Non lu après réponse de STORE perdue → `UnreadAfterALostStoreResponse_…` → rouge sur le code d'avant, puis M2 et M3.
- Panne avant l'écriture → `UnreadAfterAnOutageBeforeTheWrite_…` → témoin.
- `ClaimedAt` gardé → `PendingActionClaimEndToEndTests.AnActionGivenBackOrReleasedAsOrphan_…` → M3 (ReturnClaim) ; orpheline : rouge non consigné.
- Étage 1 (ligne retirée de la file après échec de fermeture) → **aucun** test d'intégration discriminant (M1 laisse l'intégration verte).
- Paire suivi / non suivi (même mécanisme d'annulation) → aucun test d'intégration.

#### À corriger par la reprise
- **B1 (bloquant, règle 1b)** — `FlagPropagationOutageEndToEndTests.cs:36-54` : l'étage 1 n'est prouvé par aucun test d'intégration. Après `PUT …/status/read` et la fermeture en échec, affirmer qu'aucune ligne `pending_actions` ne reste pour ce UID dans la base de la boîte. Rejouer M1 (fermeture fatale), voir cette assertion rouge, consigner.
- **D1** — `PendingActionService.cs:121-124` : `MayHaveReachedTheServer` lit la copie de `FindPendingActionAsync`, pas la ligne au moment du `DELETE`. Une réclamation suivie d'un retour entre les deux annule encore le geste sans rien envoyer. Rendre la suppression « jamais tentée » conditionnelle dans l'ordre SQL (`ClaimedAt IS NULL AND RetryCount = 0`), test d'abord.
- **D2** — `FlagPropagationService.cs:359` : le `catch (Exception)` de la fermeture attrape aussi `OperationCanceledException` (faux avertissement, puis cache sur jeton annulé). Exclure l'annulation.
- **D3** — la paire `MarkFlagged` / `MarkUnflagged` change aussi (routes `…/status/flagged` et `…/status/unflagged`) sans test d'intégration : étendre le scénario « réponse de STORE perdue » à cette paire.
- **D4** — `ReleaseStaleClaimsAsync` : consigner la preuve rouge du test Postgres de l'orpheline (mutation : effacer à nouveau `ClaimedAt` pour les gestes orphelins).

#### Arbitrage humain
- aucun

### Passage 2 (revue anticipée, après reprise 1) — APPROVED

- approved at : api-mail `25d916b6`
- Relecteur : agent `reviewer`. Le diff de la reprise (`21719b0a..25d916b6`) a été lu d'abord : rien de cassé. Seul le dépôt de production implémente `DeleteNeverAttemptedAsync`. L'annulation d'envoi est inchangée. Les courses « réclamée entre la lecture et la suppression », « réclamée puis rendue » et « traitée entre-temps » enfilent toutes le geste. Aucun test existant n'est affaibli.
- Constats du passage 1 : B1, D1, D2, D3 et D4 sont corrigés, chacun avec sa preuve (R1 à R4). Aucune récidive.
- Règle 1b : tous les comportements ont leur test d'intégration vu rouge, sans manque.
- contract_impact.py check : aucun impact pour api-mcp, client-mobile et client-angular.
- Serena : utilisé (3 recherches, recoupées par git grep).
- Suggestions (non bloquantes) :
  - ajouter un cas « autre utilisateur de la base » à `DeletingANeverAttemptedAction_…`, comme en a déjà `DeletePendingActionAsync` ;
  - le dépôt en mémoire de `BugHunterTests`, repris tel quel conformément à la DoD, ne configure pas `DeleteNeverAttemptedAsync` et passe donc toujours par la suppression ordinaire. Le résultat final reste juste.

### Passage 3 (validation finale) — APPROVED

- Build + tests : vert de /develop réutilisé (api-mail `25d916b6`, `green.py check` = 0). Suite complète rejouée aussi par la passe de couverture /sonar : verte, sauf un flaky d'annulation pré-existant (fichier non touché), vert rejoué seul 3 fois.
- Diff depuis l'approbation (`25d916b6..HEAD`) : vide (ni /sonar ni lint n'ont modifié de code) : pas de nouvelle relecture.
- Synchronisation avec `origin/develop` : déjà à jour, sans conflit.
- DoD : BugHunter rouge → vert (Develop log) ; branches couvertes, suites vertes ; intégration rouge → vert pour chaque comportement (règle 1b, passage 2) ; aucun parcours médecin modifié, donc aucun scénario E2E à versionner (socle rejoué vert) ; prévention `effet-possible-apres-panne` dans `conventions/csharp.md`.
- E2E : vert (socle, deux voies, parité verte).
- contract_impact.py check : aucun impact pour api-mcp, client-mobile et client-angular.

## Sonar log

**Itérations** : 1 (analyse du code approuvé `25d916b6`, aucune issue sur le code neuf — rien à corriger).
SonarQube 26.12, projet `healthplatform-api-mail`.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 98.2 % | 100.0 % | +1.8 |
| New bugs / vulnérabilités / smells | 0 / 0 / 0 | 0 / 0 / 0 | = |
| New duplication | — | 0.0 % | — |
| Bugs / Vulnérabilités / Smells (projet) | 11 / 4 / 9 | 11 / 4 / 9 | = |
| Security hotspots | 0 | 0 | = |
| Coverage projet | 97.5 % | 97.4 % | −0.1 |
| Duplication | 0.2 % | 0.2 % | = |
| Ratings fiabilité / sécurité / maintenabilité | C / D / A | C / D / A | = |

- La baisse de 0,1 point de couverture projet vient du flaky ci-dessous (un test échoué pendant la passe
  de couverture), pas du code de la task : couverture du code neuf à 100 %.
- **Flaky pré-existant** pendant la passe de couverture :
  `MailClientSessionManagerCoverageTests.LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`
  (course annulation / libération, même famille que le flaky SMTP vu au `/develop`). Fichier non touché par la
  task ; rejoué seul 3 fois : vert. Le vert marqué par `/develop` sur `25d916b6` tient (aucun code modifié ici),
  pas de nouveau marquage.
- Aucune règle corrigée à la main : rien à reporter dans `conventions/csharp.md`.

## E2E log

**Périmètre** : socle + 0 scénario créé (la task ne touche aucun parcours ni le catalogue ; api-mail touché → les deux voies).

| Voie | Jouée / réutilisée | Mode | HEAD | Tests | Durée |
|---|---|---|---|---|---|
| mobile | jouée | commun (both) | api-mail `25d916b6`, client-mobile `cf4ec4d8` | 1 vert, 0 rouge, 0 flaky | 197 s (build 56 s, apphost 35 s, seed 41 s, suite 42 s) |
| angular | jouée | commun (both) | api-mail `25d916b6`, client-angular `bf95153e` | 2 verts, 0 rouge, 0 flaky | 194 s (backend 134 s, suite 59 s) |

Porte : code 0. Démontage vérifié : ports e2e libres, aucun conteneur e2e résiduel.
Flaky : aucun. Quarantaines : aucune. Divergences ouvertes : aucune. Écrans modifiés sans spec : sans objet (aucun client touché).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Timings

*(généré par `tools/timing/report.sh --task task-584 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| /develop | ok | 43 min 25 s | 9 (3 min 24 s) | 12 (1 h 10 min) | — | api-mail 9B/12T |
| /review-code | ok | 2 min 24 s | — | — | — | — |
| /sonar | ok | 38 min 42 s | 1 (1 min 47 s) | 5 (33 min 22 s) | 2 (1 min 21 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 0.2 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 46 s | — | — | — | e2e ×2 (3 min 18 s) |
| /review | ok | 1 min 00 s | — | — | — | — |
| /tech-writer | skipped | 0.1 s | — | — | — | no EPIC linked |
| **Total cycle** | | **1 h 29 min** | **10 (5 min 12 s)** | **17 (1 h 43 min)** | **2 (1 min 21 s)** | |

## Merged

- 2026-12-22 — `/merge task-584 --i-tested`
- api-mail : squash `eb43f660` (PR #432), branche `fix/hpf-task-584-bug-apres-une-panne-un-message-remis-en` supprimée (distante et locale)
- Avant le merge : branche synchronisée avec develop (`5aecde1f`, sans conflit) pour récupérer YamlDotNet 18.1.2 (NU1903 GHSA-r5w3-c3gf-w53h qui rougissait la CI), décision humaine du 2026-12-22 (`questions/merge-task-584.md`)
- CI develop : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51053878398
