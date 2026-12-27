# task-624 — [BUG] Après une coupure, « Lu » sur toute la sélection peut manquer au journal

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-87d3d899f468b902 (P1)
**Contre-analyse**: à trancher — 2026-12-27 (majeur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Dans la boîte partagée du cabinet, vous marquez comme lus les deux courriers sélectionnés dans la réception.

### Le problème

Une coupure survient après le marquage local, pendant la préparation de la ligne du journal.

### Le risque pour vous

Vous pourriez ne pas retrouver qui a marqué ces courriers comme lus.

### Le comportement attendu

Une seule ligne à votre nom devrait signaler les deux demandes en attente de transmission.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer deux courriers fictifs synchronisés et non lus, de retenir les demandes et de simuler la coupure après leur enregistrement.
2. Sélectionnez les deux courriers et marquez-les comme lus ensemble.
3. Après rétablissement, vérifiez que le journal de la boîte contient une seule ligne de lecture à votre nom pour ce geste.
4. Faites reprendre la transmission et vérifier les deux lectures sur le serveur.

### Niveau de preuve

Dans l’essai simulé, les deux courriers étaient lus localement et les deux demandes en attente. Aucune trace n’a été émise. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-87d3d899f468b902).

## Contre-analyse (2026-12-27)

Code relu sur `origin/develop` d'api-mail (`ae372b36`) et des clients. Le défaut est réel et toujours présent. Établi par lecture, sans
rejouer la preuve de BugHunter ni ouvrir d'écran.

- **Q1, déclencheur** : `EmailFlagService.MarkAndTraceBatchAsync` (l. 257-260) relit les identifiants locaux après la mise en
  file, puis trace. Il faut une panne de PostgreSQL qui tombe sur cette lecture, juste après des écritures réussies. Une
  panne commencée pendant la mise en file mène au même résultat, car `FlagPropagationService.EnqueueFlagChangeAsync` avale
  l'erreur de la file. La fenêtre dure donc le temps du traitement du lot, et grandit avec lui. L'abandon de la requête par
  le client ne suffit pas : ni la relecture, ni la mise en file dans `PendingActions` ne reçoivent le jeton d'annulation.
  Aucune mesure en production. Fréquence : **rare**, et non « occasionnel ».
- **Q2, écran** : la requête échoue, donc les clients n'affichent pas le lot comme lu. weda2 ne change la liste et ne vide la
  sélection qu'en cas de succès (`mail-list.component.ts:1089-1103`) ; mobile revient à l'état non lu
  (`mail-actions.service.ts:253-269`). Si le médecin refait le geste, cette seconde demande est tracée. Sans nouvel essai, les
  courriers sont lus en base et l'acte manque au journal. La fiche ne le disait pas.
- **Q3, voisins de même cause** :
  - les trois autres gestes groupés (non lu, suivi, suivi retiré) passent par la même méthode ;
  - une panne pendant les écritures locales du lot (`MarkBatchAsync`) laisse les premiers messages modifiés, sans file ni trace ;
  - les quatre gestes unitaires lisent l'objet et les adresses (`GetMailAuditSnapshotAsync`, l. 80, 137, 147, 157) entre
    l'écriture et la mise en file : si cette lecture échoue, il n'y a **ni trace, ni envoi au serveur**.
  - Même défaut que BH-7b20e70671ff2145 (task-618, acquittement de biologie), classé au registre par l'humain le 2026-12-26.
- **Q4, chemin sensible** : trace d'audit (règle 14). La trace doit rester unique et ne nommer aucun message non identifié. Le
  tampon du journal est en mémoire puis dans Redis : il peut accepter la trace pendant la panne de base. task-625, en cours
  sur forge-1, touche les quatre routes unitaires : risque de conflit si les gestes unitaires entrent dans le périmètre.
- **Q5, preuve** : dépôts et journal simulés, contrôleur appelé sans HTTP. C'est une preuve, pas le test de non-régression,
  qui doit passer par la route et le vrai PostgreSQL (règle 1b).

Gravité **majeur** (acte sans trace, règle 14 ; aucun courrier perdu). Issue de la matrice : **humain**. Verdict : **à trancher**.

## Titre
[BUG] Après une coupure, « Lu » sur toute la sélection peut manquer au journal

## Sévérité
MAJOR — Fréquence : occasionnel — le marquage groupé de la réception entraîne une relecture des identifiants après mise en file. Une coupure passagère de la base peut interrompre cette relecture. Fréquence non mesurée.
Écran : non vérifié.
Dans l’essai initial, les deux courriers sont passés à lu dans le dépôt simulé et deux ordres de lecture sont restés en attente. Aucun appel de trace n’a été émis pour le lot. Le médecin pourrait ne pas retrouver l’auteur du geste dans le journal. Gravité majeure selon la règle 14. La persistance du journal et la transmission au serveur n’ont pas été observées.

## Fonctionnalité concernée
Messages de la boîte de réception, sélection de tous les messages visibles et marquage comme lus. (api-mail)

## Description du problème
Dans la réception en ligne, sélectionner les deux messages non lus et choisir « Lu ». La connexion à la base se coupe lors de GetMailIdsAsync, après acceptation des deux ordres de lecture.

Aucun appel à IAuditService.Trace pour le lot, malgré deux passages à lu et deux ordres en attente dans les dépôts simulés. L’exception remonte au-delà du contrôleur.

## Impact utilisateur et métier
Fréquence : occasionnel — le marquage groupé de la réception entraîne une relecture des identifiants après mise en file. Une coupure passagère de la base peut interrompre cette relecture. Fréquence non mesurée.
Écran : non vérifié.
Dans l’essai initial, les deux courriers sont passés à lu dans le dépôt simulé et deux ordres de lecture sont restés en attente. Aucun appel de trace n’a été émis pour le lot. Le médecin pourrait ne pas retrouver l’auteur du geste dans le journal. Gravité majeure selon la règle 14. La persistance du journal et la transmission au serveur n’ont pas été observées.

## Prérequis de reproduction
Sur un banc isolé, utiliser une boîte partagée fictive ouverte en ligne par un membre identifié. Pour chaque lot, limiter la réception INBOX à deux courriers fictifs distincts, synchronisés et non lus localement et sur le serveur, sans ordre antérieur. Rester hors recherche. Prévoir un accès au journal de cette boîte. Avant chaque geste, faire retenir par l’équipe de test tous les traitements qui transmettent les ordres, sans bloquer leur enregistrement ni le journal.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la réception, vérifier les deux non-lus et noter l’heure. Faire confirmer que la file est vide et la transmission suspendue.
2. Pour le lot en panne, faire simuler une seule coupure lors de la relecture des identifiants locaux après les deux ajouts. Sélectionner les deux courriers et les marquer comme lus en un seul geste. Ne pas renouveler le geste.
3. Avant de libérer la transmission, faire relever l’état local de chaque courrier, les ordres en attente et les appels au journal. Confirmer le point de coupure et relever séparément l’état des deux courriers sur le serveur.
4. Après rétablissement de la base et traitement des traces émises, consulter le journal de la boîte sur la période du geste. Compter les lignes de lecture du lot et vérifier l’auteur. Faire contrôler dans le détail de la trace le dossier, le nombre de demandes et la mention de mise en file.
5. Faire reprendre la transmission. Après synchronisation, vérifier séparément sur le serveur l’état des deux courriers, puis recompter les lignes du lot.
6. Refaire ces contrôles sur deux autres courriers préparés à l’identique, sans coupure, sur une période distincte. Faire vérifier séparément par l’équipe de test une sélection vide sur la même action du contrôleur.

## Résultat observé
Aucun appel à IAuditService.Trace pour le lot, malgré deux passages à lu et deux ordres en attente dans les dépôts simulés. L’exception remonte au-delà du contrôleur.

## Résultat attendu
Le journal reçoit exactement une trace de lecture pour le geste déjà pris en charge. La trace distingue la mise en file de la lecture effective sur le serveur de messagerie.

## Critères d'acceptation
Avec ou sans coupure, avant transmission, les deux courriers sont lus localement et restent non lus sur le serveur. Il y a exactement deux ordres MarkRead en attente dans INBOX, un par courrier, et un seul appel MailRead par lot. La trace porte FolderPath égal à INBOX, RequestedCount égal à 2 et ServerResponse avec la mention « queued for background propagation », sans confirmer une lecture sur le serveur. Le journal de la boîte contient une seule ligne du lot au nom du membre. Après synchronisation, les deux courriers sont lus sur le serveur et le nombre de lignes reste égal à un. Une sélection vide ne change aucun état et ne crée ni ordre ni trace.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterJournalLectureGroupeeTests.LaLectureGroupeeResteTraceeSiLaRelectureDesIdentifiantsEchoue dans tests/mss.mail.api.tests/BugHunterJournalLectureGroupeeTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterJournalLectureGroupeeTests.cs b/tests/mss.mail.api.tests/BugHunterJournalLectureGroupeeTests.cs
new file mode 100644
index 00000000..ceec9514
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterJournalLectureGroupeeTests.cs
@@ -0,0 +1,221 @@
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.application.Services.Background;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.Application;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using Npgsql;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterJournalLectureGroupeeTests
+{
+    private sealed class Journal : IAuditService
+    {
+        public List<AuditActionType> Actes { get; } = [];
+
+        public List<MssAuditTrace> Details { get; } = [];
+
+        public void Trace(AuditActionType actionType, Action<MssAuditTrace> configure)
+        {
+            var trace = new MssAuditTrace();
+            configure(trace);
+            Details.Add(trace);
+            Actes.Add(actionType);
+        }
+    }
+
+    private sealed class PropagationSuspendue : IBackgroundTaskQueue
+    {
+        public List<Func<IServiceProvider, CancellationToken, Task>> Travaux { get; } = [];
+
+        public void Enqueue(string label, Func<IServiceProvider, CancellationToken, Task> workItem)
+        {
+            Travaux.Add(workItem);
+        }
+    }
+
+    private sealed class Relecture(
+        IReadOnlyDictionary<uint, Guid> synchronises,
+        List<PendingAction> enAttente,
+        PostgresException coupure)
+    {
+        public List<uint[]> LotsApresAjout { get; } = [];
+
+        public Task<IReadOnlyDictionary<uint, Guid>> Lire(IReadOnlyCollection<uint> uids, ref bool panneInjectee)
+        {
+            if (!panneInjectee && enAttente.Count == 2 && enAttente.Any(a => a.MailUid == 7))
+            {
+                LotsApresAjout.Add(uids.Order().ToArray());
+                panneInjectee = true;
+                return Task.FromException<IReadOnlyDictionary<uint, Guid>>(coupure);
+            }
+
+            var ids = uids.Distinct().Where(synchronises.ContainsKey).ToDictionary(u => u, u => synchronises[u]);
+            return Task.FromResult<IReadOnlyDictionary<uint, Guid>>(ids);
+        }
+    }
+
+    private static void VerifierSelection(uint[] lot)
+    {
+        Assert.Equal(new uint[] { 7, 8 }, lot);
+    }
+
+    private static void VerifierOrdre(PendingAction action)
+    {
+        Assert.Equal("INBOX", action.FolderPath);
+        Assert.Equal(PendingActionTypes.MarkRead, action.ActionType);
+        Assert.Equal(PendingActionStatus.Pending, action.Status);
+    }
+
+    private static void VerifierTraceDuLot(MssAuditTrace trace)
+    {
+        Assert.Equal("INBOX", trace.FolderPath);
+        Assert.Equal(2, trace.RequestedCount);
+        Assert.Equal("queued for background propagation", trace.ServerResponse);
+    }
+
+    [Fact]
+    public async Task LaLectureGroupeeResteTraceeSiLaRelectureDesIdentifiantsEchoue()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        mode.CanModifyFlags.Returns(true);
+        var user = new UserContextInfo { IsOnlineMode = true, MailboxRole = MailboxRole.Member };
+        var journal = new Journal();
+        var nonLus = new HashSet<uint> { 6, 7, 8 };
+        nonLus.UnionWith([4, 5]);
+        var synchronises = nonLus.ToDictionary(u => u, u => new Guid((int)u, 1, 0, new byte[8]));
+        var enAttente = new List<PendingAction>();
+        var depot = Substitute.For<IPendingActionRepository>();
+        depot.FindPendingActionAsync("INBOX", Arg.Any<int?>(), Arg.Any<string>()).Returns((PendingAction?)null);
+        depot.AddAsync(Arg.Any<PendingAction>()).Returns(call =>
+        {
+            var ordre = call.Arg<PendingAction>();
+            ordre.Id = new Guid(ordre.MailUid!.Value, 0, 0, new byte[8]);
+            enAttente.Add(ordre);
+            return ordre.Id;
+        });
+
+        var mails = Substitute.For<IMailRepository>();
+        mails.UpdateEmailReadStatus("INBOX", Arg.Any<uint>()).Returns(call =>
+        {
+            nonLus.Remove(call.Arg<uint>());
+            return Task.CompletedTask;
+        });
+        var coupure = new PostgresException("coupure simulée", "FATAL", "FATAL", "08006");
+        var panneInjectee = false;
+        var relecture = new Relecture(synchronises, enAttente, coupure);
+        mails.GetMailIdsAsync("INBOX", Arg.Any<IReadOnlyCollection<uint>>()).Returns(call =>
+            relecture.Lire(call.Arg<IReadOnlyCollection<uint>>(), ref panneInjectee));
+
+        var imap = Substitute.For<IImapService>();
+        var cache = Substitute.For<IResilientCacheService>();
+        var fond = new PropagationSuspendue();
+        var actions = new PendingActionService(depot, imap, mode, Substitute.For<IServiceProvider>(),
+            NullLogger<PendingActionService>.Instance);
+        var propagation = new FlagPropagationService(actions, Substitute.For<IImapConnectionService>(),
+            Substitute.For<IMailClientSessionManager>(), cache, user, NullLogger<FlagPropagationService>.Instance,
+            fond);
+        var flags = new EmailFlagService(mails, journal, propagation);
+        var providers = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, mails, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(Substitute.For<IFolderRepository>(), mails, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var controller = new MailController(
+            NullLogger<MailController>.Instance, new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, actions, providers, Substitute.For<IMdnService>(), flags,
+            Substitute.For<IImapFolderService>(), Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), journal, mails, user)
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() }
+        };
+
+        Assert.True(mode.IsOnlineMode);
+        Assert.True(mode.CanModifyFlags);
+        Assert.True(user.IsOnlineMode);
+        Assert.Equal(MailboxRole.Member, user.MailboxRole);
+        Assert.True(controller.ModelState.IsValid);
+        Assert.True(nonLus.SetEquals([4, 5, 6, 7, 8]));
+        Assert.Empty(enAttente);
+        Assert.Empty(fond.Travaux);
+        await controller.UpdateEmailsReadStatusAsync("INBOX", [], ct);
+        Assert.Empty(journal.Actes);
+        Assert.Empty(enAttente);
+
+        Assert.Empty(fond.Travaux);
+        Assert.True(nonLus.SetEquals([4, 5, 6, 7, 8]));
+
+        var lotTemoin = await controller.UpdateEmailsReadStatusAsync("INBOX", [4, 5], ct);
+        var resultatLot = Assert.IsType<OkObjectResult>(lotTemoin);
+        Assert.Equal(200, resultatLot.StatusCode);
+        Assert.Equal(2, resultatLot.Value);
+        Assert.False(panneInjectee);
+        Assert.True(nonLus.SetEquals([6, 7, 8]));
+        Assert.Equal(new int?[] { 4, 5 }, enAttente.Select(a => a.MailUid).Order());
+        Assert.All(enAttente, VerifierOrdre);
+        Assert.NotEmpty(fond.Travaux);
+        Assert.Equal(new[] { AuditActionType.MailRead }, journal.Actes);
+        var traceTemoin = Assert.Single(journal.Details);
+        VerifierTraceDuLot(traceTemoin);
+        journal.Actes.Clear();
+        journal.Details.Clear();
+        enAttente.Clear();
+        fond.Travaux.Clear();
+
+        var temoin = await controller.UpdateEmailsReadStatusAsync("INBOX", [6], ct);
+        var succes = Assert.IsType<OkObjectResult>(temoin);
+        Assert.Equal(200, succes.StatusCode);
+        var ordreTemoin = Assert.Single(enAttente);
+        Assert.Equal(6, ordreTemoin.MailUid);
+        VerifierOrdre(ordreTemoin);
+        Assert.NotEmpty(fond.Travaux);
+        Assert.Equal(new[] { AuditActionType.MailRead }, journal.Actes);
+        Assert.False(panneInjectee);
+        journal.Actes.Clear();
+        enAttente.Clear();
+        Assert.True(nonLus.SetEquals([7, 8]));
+
+        journal.Details.Clear();
+        fond.Travaux.Clear();
+        Assert.Empty(journal.Actes);
+        Assert.Empty(journal.Details);
+        Assert.Empty(enAttente);
+        Assert.Empty(fond.Travaux);
+        Assert.True(synchronises.ContainsKey(7));
+        Assert.True(synchronises.ContainsKey(8));
+        Assert.NotEqual(synchronises[7], synchronises[8]);
+        Assert.False(panneInjectee);
+
+        var erreur = await Record.ExceptionAsync(() =>
+            controller.UpdateEmailsReadStatusAsync("INBOX", [7, 8], ct));
+        Assert.True(erreur is null || ReferenceEquals(erreur, coupure));
+        int? statutException = erreur is null ? null : GlobalExceptionHandler.Map(erreur).StatusCode;
+
+        Assert.NotEmpty(fond.Travaux);
+        Assert.Equal(new int?[] { 7, 8 }, enAttente.Select(a => a.MailUid).Order());
+        Assert.All(enAttente, VerifierOrdre);
+        Assert.All(relecture.LotsApresAjout, VerifierSelection);
+        Assert.Empty(nonLus);
+        var lectures = enAttente.Where(a => a.FolderPath == "INBOX" && a.ActionType == PendingActionTypes.MarkRead
+            && a.Status == PendingActionStatus.Pending).Select(a => a.MailUid).Order().ToArray();
+        Assert.Equal(new int?[] { 7, 8 }, lectures);
+        Assert.All(journal.Details, VerifierTraceDuLot);
+        TestContext.Current.TestOutputHelper?.WriteLine(
+            $"Panne injectée = {panneInjectee}, statut de l’exception = {statutException}, non lus = {nonLus.Count}, ordres de lecture = {lectures.Length}, traces = {journal.Actes.Count}");
+        Assert.Equal(new[] { AuditActionType.MailRead }, journal.Actes);
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterJournalLectureGroupeeTests.LaLectureGroupeeResteTraceeSiLaRelectureDesIdentifiantsEchoue`

Avant correction, deux échecs attendus et observés sur 5251ebb872f1b9c05099dd1b8da30d0d8ca8b7e7. Assertion relevée « Assert.Equal() Failure: Collections differ
                                 ↓ (pos 0)
Expected: AuditActionType[]     [MailRead]
Actual:   List<AuditActionType> [] ».

## Analyse technique
MailController.UpdateEmailsReadStatusAsync transmet la sélection de la réception à EmailFlagService.MarkAndTraceBatchAsync. MarkBatchAsync écrit localement puis passe par FlagPropagationService et PendingActionService. MailRepository.cs:3091-3102 et PendingActionRepository.cs:38-47 sauvegardent séparément les changements. En ligne, les travaux de fond peuvent déjà retirer les ordres avant le contrôle. Dans le test, la file de travaux les retient. La coupure simulée de GetMailIdsAsync (MailRepository.cs:1300-1317) intervient après les deux ajouts et interrompt le chemin avant TraceBatch. Les deux rejeux fournis du test initial indiquent zéro non-lu, deux ordres, zéro trace et un classement en 503 par GlobalExceptionHandler.Map. Le contrôleur est appelé directement, sans requête HTTP. Le témoin initial à un message émet une trace. La version renforcée vérifie aussi un lot témoin de deux courriers, les ordres et le contenu de toute trace du lot avant le contrôle final de son unicité. Les dépôts et le journal sont simulés. L’imputation par AuditService, la persistance, la propagation et le client restent à contrôler séparément.

Contrat vérifié dans Dans api-mail, src/Api/Controllers/V1/MailController.cs:1408-1439 et src/Application/Services/Folders/FolderPathGuard.cs:40-45 établissent l’action groupée et le dossier INBOX. Sous src/Application/Services, Interfaces/IEmailFlagService.cs:36-41 et Implementation/EmailFlagService.cs:240-261,285-327 définissent la trace par geste explicite, le lot vide et le contenu de la trace. Implementation/FlagPropagationService.cs:143-159,219-247 explique la consommation en arrière-plan. Implementation/AuditService.cs:99-110,121-145 précise l’imputation à l’auteur selon la règle 14. Dans src/Infrastructure/Repositories/TenantDb/PostgresAuditReader.cs:284-334, le détail expose l’auteur, le nombre, le dossier et la réponse. Les scénarios E2E-MAIL-002 et E2E-AUDIT-001/002 de e2e/scenarios.yml:337-346,1663-1690 documentent la sélection groupée et la consultation du journal, sans préciser les boutons ni l’affichage après coupure. Invariant — Le marquage explicite d’une sélection pris en charge doit émettre une seule trace de lecture du lot, même si la relecture destinée à compléter cette trace échoue.

## Pistes de correction
Dissocier l’émission de la trace du succès de la relecture facultative des identifiants. Conserver le nombre d’ordres acceptés et signaler tout contexte indisponible sans inventer d’identifiant. Précaution (contre-analyse) : la lecture de contexte ne doit jamais empêcher la trace, dans les gestes groupés comme unitaires ; une seule trace par geste. Se coordonner avec task-625 sur `EmailFlagService`.

## Recette après correction
Comparer les deux lots dans leurs périodes respectives. Pour chacun, rapprocher les deux ordres des deux courriers avant transmission. Vérifier dans le journal une unique lecture attribuée au membre et faire contrôler sur la trace de cette même ligne le dossier INBOX, les deux demandes et la mise en file. Libérer ensuite la transmission et faire relire les deux états sur le serveur sans ouvrir les messages. Vérifier que la synchronisation ne double pas la ligne. Pour la sélection vide, comparer les états, la file et le journal avant et après l’appel. Tout écart à ces critères fait échouer la recette.

## Traçabilité
Finding BH-87d3d899f468b902, investigation bf8ebbf807d446c4929c8ea0504352df, unité 05d84dc2cb33e6be9fcd8c58f108432c7785e4a753c20d54330885ee241bd3e4, détection 2026-12-27.
Versions {"api-mail": "5251ebb872f1b9c05099dd1b8da30d0d8ca8b7e7", "client-angular": "4d5f549f407a511b85007b8a57eb43fbba33347c", "client-mobile": "25fc8c7bc4a59670cadac9a0abcafbf4a9fce265", "dtos-mss": "5d39b2ab5db264f957822782ae2b628eb2f077c8"}. Diff et sorties des deux essais dans state/proofs/bf8ebbf807d446c4929c8ea0504352df.json, state/proofs/cc322c9bafa44c2b9d62577172bbbb7c.json, state/proofs/941d5904a04846ca83ca542093df7925.json.

## Objectif
Le journal reçoit exactement une trace de lecture pour le geste déjà pris en charge. La trace distingue la mise en file de la lecture effective sur le serveur de messagerie.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterJournalLectureGroupeeTests.LaLectureGroupeeResteTraceeSiLaRelectureDesIdentifiantsEchoue, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build --no-restore tests/mss.mail.api.tests/mss.mail.api.tests.csproj && dotnet test --no-restore --no-build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --filter FullyQualifiedName=mss.mail.api.tests.BugHunterJournalLectureGroupeeTests.LaLectureGroupeeResteTraceeSiLaRelectureDesIdentifiantsEchoue

Sur un banc isolé, utiliser une boîte partagée fictive ouverte en ligne par un membre identifié. Pour chaque lot, limiter la réception INBOX à deux courriers fictifs distincts, synchronisés et non lus localement et sur le serveur, sans ordre antérieur. Rester hors recherche. Prévoir un accès au journal de cette boîte. Avant chaque geste, faire retenir par l’équipe de test tous les traitements qui transmettent les ordres, sans bloquer leur enregistrement ni le journal.

1. Dans la réception, vérifier les deux non-lus et noter l’heure. Faire confirmer que la file est vide et la transmission suspendue.
2. Pour le lot en panne, faire simuler une seule coupure lors de la relecture des identifiants locaux après les deux ajouts. Sélectionner les deux courriers et les marquer comme lus en un seul geste. Ne pas renouveler le geste.
3. Avant de libérer la transmission, faire relever l’état local de chaque courrier, les ordres en attente et les appels au journal. Confirmer le point de coupure et relever séparément l’état des deux courriers sur le serveur.
4. Après rétablissement de la base et traitement des traces émises, consulter le journal de la boîte sur la période du geste. Compter les lignes de lecture du lot et vérifier l’auteur. Faire contrôler dans le détail de la trace le dossier, le nombre de demandes et la mention de mise en file.
5. Faire reprendre la transmission. Après synchronisation, vérifier séparément sur le serveur l’état des deux courriers, puis recompter les lignes du lot.
6. Refaire ces contrôles sur deux autres courriers préparés à l’identique, sans coupure, sur une période distincte. Faire vérifier séparément par l’équipe de test une sélection vide sur la même action du contrôleur.

Comparer les deux lots dans leurs périodes respectives. Pour chacun, rapprocher les deux ordres des deux courriers avant transmission. Vérifier dans le journal une unique lecture attribuée au membre et faire contrôler sur la trace de cette même ligne le dossier INBOX, les deux demandes et la mise en file. Libérer ensuite la transmission et faire relire les deux états sur le serveur sans ouvrir les messages. Vérifier que la synchronisation ne double pas la ligne. Pour la sélection vide, comparer les états, la file et le journal avant et après l’appel. Tout écart à ces critères fait échouer la recette.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-624.md.

Empreinte BugHunter 87d3d899f468b90262228ea45e893ed07182bb542d9c02e1fee3b092a3a6cb5b

## Timings

*(généré par `tools/timing/report.sh --task task-624 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 1 min 26 s | — | — | — | contre-analyse : à trancher, décision humaine requise |
| /contre-analyse | ok | 1 min 03 s | — | — | — | à trancher, majeur, rare |
| **Total cycle** | | **2 min 30 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
