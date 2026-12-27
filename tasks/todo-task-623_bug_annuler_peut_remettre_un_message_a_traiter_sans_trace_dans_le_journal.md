# task-623 — [BUG] « Annuler » peut remettre un message à traiter sans trace dans le journal

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-317da16481dbc416 (P1)
**Contre-analyse**: à trancher — 2026-12-27 (majeur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous aviez remis un courrier à traiter. Une réponse arrive. Vous traitez le fil, puis vous annulez.

### Le problème

Une panne pendant l’annulation peut rouvrir la réponse sans laisser de trace dans le journal.

### Le risque pour vous

Vous pourriez ne pas retrouver qui a rouvert la réponse.

### Le comportement attendu

Le journal doit indiquer une seule fois chaque réouverture effective et son auteur.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer cet échange fictif et la panne.
2. Sur le web, relevez les actions déjà inscrites pour chaque courrier dans le journal de votre boîte.
3. Dans « À traiter », choisissez « Traité » sur la réponse, puis « Annuler » une fois.
4. Actualisez et rouvrez chaque courrier.
5. Quand l’équipe confirme que le journal est à jour, recherchez chaque objet dans la même boîte et vérifiez les nouvelles lignes et leur auteur.

### Niveau de preuve

Pendant l’essai avec panne simulée, la réponse est revenue à traiter sans qu’une trace de réouverture soit transmise au journal. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-317da16481dbc416).

## Contre-analyse (2026-12-27)

Relecture par Claude sur `origin/develop` d'api-mail (`ae372b36`), code inchangé depuis la preuve.

- **Q1, déclencheur : réel mais rare.** `UndoHandledAsync` (`MailHandlingService.cs:244-261`) enchaîne deux écritures sans transaction, `ClearHandledAsync` puis `SetStateAsync`, et trace après les deux. Trois conditions réunies : le geste annulé porte à la fois un message sans état explicite et un message déjà remis à traiter à la main ; « Annuler » est choisi pendant les 6 secondes de l'avis (`HANDLING_UNDO_WINDOW_MS`, weda2) ; la base échoue, ou la requête est abandonnée, entre deux commandes SQL consécutives. Une panne plus large fait échouer la première écriture : rien ne change, rien à tracer. La fiche disait « occasionnel » : corrigé en **rare**. Seules les bases e2e existent sur cette VM : elles ne mesurent pas la fréquence réelle.
- **Q2, écran.** Les deux clients affichent « Le traitement n'a pas pu être annulé. » et ne relisent pas la liste (weda2 `mail-handling.service.ts:203-210`, mobile `mail-handling.service.ts:245-251`). Le message rouvert n'est pas publié non plus : il reparaît dans « À traiter » à la relecture suivante, contre ce que dit l'avis. Aucun courrier perdu. L'ancien reste traité et se remet à traiter à la main.
- **Q3, voisins.** Même méthode pour l'annulation unitaire, avec le fil, d'un lot et d'une vue par étiquette, sur les deux clients. `RestoreFolderHandlingAsync` (dossier entier) est déjà en transaction. `MarkToHandleAsync` et `WriteHandledAsync` tracent aussitôt après leur unique écriture. Une cause voisine, distincte, est au registre : BH-2c9eabbc7767c211 / BH-831edfc28ad8c443 (« Annuler » écrase le geste d'un collègue), même méthode.
- **Q4, chemin sensible : trace d'audit (règle 14).** Précaution : une seule transaction pour les deux écritures, traces après la validation. Tracer chaque écriture séparément suffirait au journal, mais laisserait le fil à moitié annulé. Conserver la reprise de `SetStateAsync` sur violation d'unicité : dans une transaction PostgreSQL, elle exige un point de reprise.
- **Q5, test fourni : fragile comme non-régression.** Il double `IMailHandlingRepository`, donc ne verrait pas une transaction ajoutée au dépôt, et un nouveau membre du dépôt ne serait pas configuré. C'est une preuve. Il faut un test d'intégration sur le vrai PostgreSQL, par la route `emails/status/handled/undo` (règle 1b).

**Gravité** : majeur (une réouverture sans auteur au journal, règle 14). **Fréquence** : rare. **Matrice** : humain. **Verdict** : à trancher.

Précédent comparable : BH-7b20e70671ff2145 (task-618), trace perdue dans une fenêtre de quelques millisecondes, majeur et rare, mis au registre par l'humain le 2026-12-26.

## Titre
[BUG] « Annuler » peut remettre un message à traiter sans trace dans le journal

## Sévérité
MAJOR — Fréquence : occasionnel — un médecin peut remettre un premier courrier à traiter, recevoir une réponse puis annuler le traitement du fil. Le cas nécessite en plus une panne passagère lors du rétablissement du premier courrier.
Écran : non vérifié.
Gravité majeure selon la règle 14. Dans les deux essais fournis sur la version initiale, le service a relu la réponse à traiter sans avoir transmis de trace de remise à traiter réussie pour elle. L’équipe pourrait ne pas retrouver qui a rouvert la réponse. Aucune perte de courrier n’est démontrée.

## Fonctionnalité concernée
Messages — annulation de « Marquer traité » dans la carte « Traitement » (api-mail)

## Description du problème
Deux courriers suivis du même fil sont dans la réception. Le plus ancien avait été remis à traiter à la main. Le récent est à traiter par défaut. Après « Marquer traité » sur le récent, « Annuler » retire son état traité, puis l’écriture pour l’ancien échoue.

Dans l’essai, la relecture retrouve le message récent à traiter. Le service n’a transmis aucune trace de remise à traiter réussie pour lui.

## Impact utilisateur et métier
Fréquence : occasionnel — un médecin peut remettre un premier courrier à traiter, recevoir une réponse puis annuler le traitement du fil. Le cas nécessite en plus une panne passagère lors du rétablissement du premier courrier.
Écran : non vérifié.
Gravité majeure selon la règle 14. Dans les deux essais fournis sur la version initiale, le service a relu la réponse à traiter sans avoir transmis de trace de remise à traiter réussie pour elle. L’équipe pourrait ne pas retrouver qui a rouvert la réponse. Aucune perte de courrier n’est démontrée.

## Prérequis de reproduction
Avec l’équipe de test, préparer sur le web une boîte fictive dont vous êtes titulaire. Dans la Boîte de réception (INBOX), créer un fil de deux courriers suivis, aux objets et identifiants distincts, sans « Pour info », attribution ni acquittement en attente. Traiter le premier, puis le remettre explicitement à traiter avant de recevoir le second en réponse. Le récent est à traiter par défaut. Prévoir une panne ponctuelle à la restauration de l’état explicite de l’ancien, sans autre intervention dans la boîte.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Après confirmation par l’équipe de test de l’enregistrement des actions de préparation, relever dans le journal d’audit web de cette boîte les lignes existantes pour chaque objet, notamment la remise à traiter de l’ancien. Noter le début de l’essai.
2. Dans « À traiter », marquer la réponse récente « Traité ». Faire relever par l’équipe de test les deux messages traités et le seul ancien à rétablir explicitement dans le résultat du geste.
3. Choisir « Annuler » une seule fois dans l’avis du traitement. Faire confirmer que la panne prévue est survenue. Noter le retour sans en déduire l’état des courriers.
4. Actualiser la boîte et rouvrir chaque courrier sans répéter le geste. Faire relire séparément les deux états et leurs dates côté serveur.
5. Une fois les écritures du journal prises en compte, actualiser le journal d’audit sur le web dans la même boîte. Rechercher chaque objet séparément. Écarter les lignes de préparation, retrouver les deux traitements de l’essai et compter les remises à traiter réussies depuis le début de l’essai pour chaque courrier. Vérifier leur auteur. Si la fin des écritures est incertaine, laisser le contrôle en attente.

## Résultat observé
Dans l’essai, la relecture retrouve le message récent à traiter. Le service n’a transmis aucune trace de remise à traiter réussie pour lui.

## Résultat attendu
Si le message récent revient à traiter, une seule trace « Message remis à traiter » doit identifier ce message et la personne qui a annulé. Un message resté traité ne doit avoir aucune trace de remise à traiter réussie.

## Critères d'acceptation
Après l’unique annulation, comparer séparément chaque identifiant de message à son état relu. Pour chacun, une remise à traiter effective exige exactement une trace de succès au nom de la personne ayant annulé. Un courrier resté traité exige zéro succès de remise à traiter. Si les deux restent traités, aucun des deux ne doit avoir de succès. Une trace de préparation, d’échec ou d’un autre message ne satisfait jamais le contrôle.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterAnnulationTraitementPartielTests.AnnulerLeTraitementDuFilTraceChaqueMessageEffectivementRouvert dans tests/mss.mail.api.tests/BugHunterAnnulationTraitementPartielTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterAnnulationTraitementPartielTests.cs b/tests/mss.mail.api.tests/BugHunterAnnulationTraitementPartielTests.cs
new file mode 100644
index 00000000..b6b23f2e
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterAnnulationTraitementPartielTests.cs
@@ -0,0 +1,238 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Time.Testing;
+using mss.mail.api.Controllers.V1;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Rules;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterAnnulationTraitementPartielTests
+{
+    [Fact]
+    public async Task AnnulerLeTraitementDuFilTraceChaqueMessageEffectivementRouvert()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const string dossier = "INBOX";
+        var ancien = new HandlingTarget(dossier, 1, "message-ancien", null, false);
+        var recent = new HandlingTarget(dossier, 2, "message-recent", null, false);
+        var date = new DateTimeOffset(2026, 12, 21, 10, 0, 0, TimeSpan.Zero);
+        var fil = new MailThread(date.UtcDateTime,
+            [new ThreadMember(ancien, date.AddDays(-1).UtcDateTime, false, false)]);
+        var etats = new Dictionary<string, MailHandlingState>
+        {
+            [ancien.MessageId!] = new MailHandlingState
+            {
+                MessageId = ancien.MessageId!, State = MailHandlingStateKind.ToHandle,
+                At = date.AddHours(-1).UtcDateTime, ByLastName = "Exemple"
+            }
+        };
+        MailKeyDto Cle(HandlingTarget m) => new() { FolderPath = dossier, Uid = m.Uid };
+
+        var depot = Substitute.For<IMailHandlingRepository>();
+        var panne = new TimeoutException("Rétablissement du message ancien interrompu");
+        var panneDeclenchee = false;
+        var lireEtat = ConfigurerDepot(
+            depot, dossier, ancien, recent, fil, etats, ct, panne,
+            signalerPanne:
+                () =>
+                {
+                    panneDeclenchee = true;
+                });
+        MailHandlingView Vue(MailKeyDto cle) => lireEtat(cle);
+
+        var traces = new List<(AuditActionType Action, MssAuditTrace Trace)>();
+        var audit = Substitute.For<IAuditService>();
+        RecueillirTraces(audit, traces);
+        var attributions = Substitute.For<IMailAssignmentRepository>();
+        attributions.GetViewsAsync(Arg.Any<IReadOnlyCollection<MailKeyDto>>(), ct)
+            .Returns(new Dictionary<MailKeyDto, MailAssignmentView>());
+        var lecture = Substitute.For<IEmailFlagService>();
+        lecture.UpdateEmailsReadStatusWithoutReadTraceAsync(dossier, Arg.Any<List<uint>>(), ct)
+            .Returns(Result<int>.Success(2));
+        var service = new MailHandlingService(depot, attributions, lecture, audit,
+            new UserContextInfo { PersonLastName = "Exemple" }, new FakeTimeProvider(date.AddMinutes(1)),
+            NullLogger<MailHandlingService>.Instance);
+        var controleur = new MailHandlingController(service, depot, NullLogger<MailHandlingController>.Instance,
+            Substitute.For<IOverdueCutoffsProvider>());
+
+        // Même fil sans interruption, avec ses propres écritures et son propre journal.
+        var depotTemoin = Substitute.For<IMailHandlingRepository>();
+        var etatsTemoin = new Dictionary<string, MailHandlingState>(etats);
+        var vueTemoin = ConfigurerDepot(depotTemoin, dossier, ancien, recent, fil, etatsTemoin, ct);
+        var auditTemoin = Substitute.For<IAuditService>();
+        var tracesTemoin = new List<(AuditActionType Action, MssAuditTrace Trace)>();
+        RecueillirTraces(auditTemoin, tracesTemoin);
+        var serviceTemoin = new MailHandlingService(depotTemoin, attributions, lecture, auditTemoin,
+            new UserContextInfo { PersonLastName = "Exemple" }, new FakeTimeProvider(date.AddMinutes(1)),
+            NullLogger<MailHandlingService>.Instance);
+        var controleurTemoin = new MailHandlingController(serviceTemoin, depotTemoin,
+            NullLogger<MailHandlingController>.Instance, Substitute.For<IOverdueCutoffsProvider>());
+        Assert.Equal(MailHandlingStateKind.ToHandle, vueTemoin(Cle(ancien)).State?.State);
+        Assert.Null(vueTemoin(Cle(recent)).State);
+        var retourTemoin = await controleurTemoin.MarkHandledAsync(dossier, recent.Uid, null, ct);
+        var succesTemoin = Assert.IsType<OkObjectResult>(retourTemoin.Result);
+        var resultatTemoin = Assert.IsType<MailHandlingResultDto>(succesTemoin.Value);
+        Assert.Equal(2, resultatTemoin.Thread.Handled.Count);
+        var aRetablirTemoin = Assert.Single(resultatTemoin.Thread.PutBack);
+        Assert.Equal(Cle(ancien), aRetablirTemoin);
+        Assert.Equal(MailHandlingStateKind.Handled, vueTemoin(Cle(ancien)).State?.State);
+        Assert.Equal(MailHandlingStateKind.Handled, vueTemoin(Cle(recent)).State?.State);
+        Assert.DoesNotContain(tracesTemoin, t => t.Action == AuditActionType.MailMarkedToHandle);
+        var annulationTemoin = await controleurTemoin.UndoHandledAsync(resultatTemoin.Thread, ct);
+        Assert.IsType<OkResult>(annulationTemoin);
+        var precedentTemoin = new MailDto { FolderPath = dossier, Uid = ancien.Uid };
+        var dernierTemoin = new MailDto { FolderPath = dossier, Uid = recent.Uid };
+        await serviceTemoin.ApplyAsync([precedentTemoin, dernierTemoin], ct);
+        var ancienTemoin = Assert.IsType<MailHandlingDto>(precedentTemoin.Handling);
+        var recentTemoin = Assert.IsType<MailHandlingDto>(dernierTemoin.Handling);
+        Assert.True(ancienTemoin.IsToHandle);
+        Assert.False(ancienTemoin.IsHandled);
+        Assert.NotNull(ancienTemoin.At);
+        Assert.Equal(MailHandlingStateKind.ToHandle, vueTemoin(Cle(ancien)).State?.State);
+        Assert.True(recentTemoin.IsToHandle);
+        Assert.False(recentTemoin.IsHandled);
+        Assert.Null(recentTemoin.At);
+        Assert.Null(vueTemoin(Cle(recent)).State);
+        var succesAnnulation = tracesTemoin.Where(t => t.Action == AuditActionType.MailMarkedToHandle && t.Trace.Success)
+            .Select(t => t.Trace.MailMessageId).ToList();
+        Assert.Equal(2, succesAnnulation.Count);
+        Assert.Contains(ancien.MessageId, succesAnnulation);
+        Assert.Contains(recent.MessageId, succesAnnulation);
+
+        Assert.Equal(MailHandlingStateKind.ToHandle, Vue(Cle(ancien)).State?.State);
+        Assert.True(Vue(Cle(ancien)).IsToHandle);
+        Assert.True(Vue(Cle(recent)).IsToHandle);
+        Assert.Null(Vue(Cle(recent)).State);
+        var retour = await controleur.MarkHandledAsync(dossier, recent.Uid, null, ct);
+        var succes = Assert.IsType<OkObjectResult>(retour.Result);
+        var resultat = Assert.IsType<MailHandlingResultDto>(succes.Value);
+        Assert.True(resultat.IsHandled);
+        Assert.Equal(2, resultat.Thread.Handled.Count);
+        Assert.Contains(Cle(ancien), resultat.Thread.Handled);
+        Assert.Contains(Cle(recent), resultat.Thread.Handled);
+        var aRetablir = Assert.Single(resultat.Thread.PutBack);
+        Assert.Equal(Cle(ancien), aRetablir);
+        Assert.False(Vue(Cle(ancien)).IsToHandle);
+        Assert.False(Vue(Cle(recent)).IsToHandle);
+        Assert.Contains(traces, t => t.Action == AuditActionType.MailMarkedHandled && t.Trace.MailMessageId == recent.MessageId);
+        Assert.DoesNotContain(traces, t => t.Action == AuditActionType.MailMarkedToHandle);
+        Assert.Equal(MailHandlingStateKind.Handled, Vue(Cle(ancien)).State?.State);
+        Assert.Equal(MailHandlingStateKind.Handled, Vue(Cle(recent)).State?.State);
+        Assert.False(panneDeclenchee);
+
+        var erreur = await Record.ExceptionAsync(async () =>
+        {
+            await RelayerPanneAsync(() => controleur.UndoHandledAsync(resultat.Thread, ct), panne);
+        });
+        Assert.True(erreur is null || erreur == panne);
+        Assert.True(panneDeclenchee);
+        var precedent = new MailDto { FolderPath = dossier, Uid = ancien.Uid };
+        var dernier = new MailDto { FolderPath = dossier, Uid = recent.Uid };
+        await service.ApplyAsync([precedent, dernier], ct);
+        var etatAncien = Assert.IsType<MailHandlingDto>(precedent.Handling);
+        var etatRecent = Assert.IsType<MailHandlingDto>(dernier.Handling);
+        var reouvertures = traces.Where(t => t.Action == AuditActionType.MailMarkedToHandle && t.Trace.Success)
+            .Select(t => t.Trace.MailMessageId).ToList();
+        Assert.NotEqual(etatAncien.IsHandled, etatAncien.IsToHandle);
+        Assert.NotEqual(etatRecent.IsHandled, etatRecent.IsToHandle);
+        Assert.DoesNotContain(reouvertures, id => id != ancien.MessageId && id != recent.MessageId);
+        if (etatAncien.IsHandled)
+            Assert.DoesNotContain(ancien.MessageId, reouvertures);
+        var nombreAncien = reouvertures.Count(id => id == ancien.MessageId);
+        Assert.Equal(etatAncien.IsToHandle ? 1 : 0, nombreAncien);
+        var nombre = reouvertures.Count(id => id == recent.MessageId);
+        Assert.True(!etatRecent.IsHandled || nombre == 0);
+        Assert.True(!etatRecent.IsToHandle || nombre == 1,
+            $"Après « Annuler », le message récent est à nouveau à traiter. Traces de remise à traiter pour ce message : {nombre} (attendu : 1).");
+    }
+
+    private static async Task RelayerPanneAsync(Func<Task> annuler, TimeoutException panneInjectee)
+    {
+        var signalement = await Record.ExceptionAsync(annuler);
+        var cause = signalement is mss.mail.application.Exceptions.UnavailableException indisponibilite
+            && ReferenceEquals(indisponibilite.InnerException, panneInjectee)
+            ? panneInjectee
+            : signalement;
+        if (cause is not null)
+        {
+            System.Runtime.ExceptionServices.ExceptionDispatchInfo.Throw(cause);
+        }
+    }
+
+    private static Func<MailKeyDto, MailHandlingView> ConfigurerDepot(
+        IMailHandlingRepository depot, string dossier, HandlingTarget ancien, HandlingTarget recent, MailThread fil,
+        Dictionary<string, MailHandlingState> etats, CancellationToken ct,
+        TimeoutException? panne = null, Action? signalerPanne = null)
+    {
+        var messages = new[] { ancien, recent };
+        MailKeyDto Cle(HandlingTarget m) => new() { FolderPath = dossier, Uid = m.Uid };
+        MailHandlingView Vue(MailKeyDto cle)
+        {
+            var message = messages.Single(m => Cle(m) == cle);
+            var etat = etats.GetValueOrDefault(message.MessageId!);
+            var faits = new MailHandlingFacts(false, false, etat?.State, true, false);
+            return new MailHandlingView(MailHandlingRule.IsToHandle(faits), etat);
+        }
+        depot.GetTargetsAsync(dossier, Arg.Any<IReadOnlyCollection<uint>>(), ct)
+            .Returns(c => (IReadOnlyList<HandlingTarget>)messages
+                .Where(m => c.Arg<IReadOnlyCollection<uint>>().Contains(m.Uid)).ToList());
+        depot.GetThreadsAsync(dossier, Arg.Any<IReadOnlyCollection<uint>>(), ct)
+            .Returns(new Dictionary<uint, MailThread> { [recent.Uid] = fil });
+        depot.GetViewsAsync(Arg.Any<IReadOnlyCollection<MailKeyDto>>(), ct)
+            .Returns(c => (IReadOnlyDictionary<MailKeyDto, MailHandlingView>)c.Arg<IReadOnlyCollection<MailKeyDto>>()
+                .ToDictionary(k => k, Vue));
+        depot.GetKeysByMessageIdsAsync(Arg.Any<IReadOnlyCollection<string>>(), ct)
+            .Returns(c => (IReadOnlyList<MailKeyDto>)messages
+                .Where(m => c.Arg<IReadOnlyCollection<string>>().Contains(m.MessageId!)).Select(Cle).ToList());
+        depot.ClearHandledAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                foreach (var id in c.Arg<IReadOnlyCollection<string>>())
+                    if (etats.GetValueOrDefault(id)?.State == MailHandlingStateKind.Handled)
+                        etats.Remove(id);
+                return Task.CompletedTask;
+            });
+        var interruption = panne;
+        depot.SetStateAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<MailHandlingStateKind>(),
+            Arg.Any<MailHandlingGesture?>(), Arg.Any<HandlingActor>(), Arg.Any<DateTime>(), Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                var ids = c.Arg<IReadOnlyCollection<string>>();
+                var etat = c.Arg<MailHandlingStateKind>();
+                if (interruption is { } incident && etat == MailHandlingStateKind.ToHandle && ids.Contains(ancien.MessageId!))
+                {
+                    interruption = null;
+                    signalerPanne?.Invoke();
+                    return Task.FromException(incident);
+                }
+                foreach (var id in ids)
+                    etats[id] = new MailHandlingState
+                    {
+                        MessageId = id, State = etat, At = c.Arg<DateTime>(),
+                        Gesture = c.ArgAt<MailHandlingGesture?>(2), ByLastName = c.Arg<HandlingActor>().LastName
+                    };
+                return Task.CompletedTask;
+            });
+        return Vue;
+    }
+
+    private static void RecueillirTraces(IAuditService audit,
+        List<(AuditActionType Action, MssAuditTrace Trace)> traces)
+    {
+        audit.When(a => a.Trace(Arg.Any<AuditActionType>(), Arg.Any<Action<MssAuditTrace>>()))
+            .Do(c =>
+            {
+                var trace = new MssAuditTrace();
+                c.Arg<Action<MssAuditTrace>>()(trace);
+                traces.Add((c.Arg<AuditActionType>(), trace));
+            });
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterAnnulationTraitementPartielTests.AnnulerLeTraitementDuFilTraceChaqueMessageEffectivementRouvert`

Avant correction, deux échecs attendus et observés sur 5251ebb872f1b9c05099dd1b8da30d0d8ca8b7e7. Assertion relevée « Après « Annuler », le message récent est à nouveau à traiter. Traces de remise à traiter pour ce message : 0 (attendu : 1). ».

## Analyse technique
Dans api-mail, src/Api/Controllers/V1/MailHandlingController.cs:29-31,41-69,87-106, le test appelle directement MarkHandledAsync sur INBOX pour le message récent, sans option. Le geste Button produit Thread, transmis tel quel à UndoHandledAsync sur la route api/v1/Mail/emails/status/handled/undo. Les deux messages suivis sont à traiter, sans attribution, « Pour info » ni acquittement en attente. Seul l’ancien a un état explicite ToHandle. Dans src/Application/Services/Implementation/MailHandlingService.cs:98-102,244-259,288-297,385-392, Handled contient les deux clés et PutBack seulement l’ancien. Le service retire l’état traité du récent puis rétablit l’ancien avant d’émettre les traces. Dans src/Infrastructure/Repositories/MailDb/MailHandlingRepository.cs:162-204,445-475, le retrait et la sauvegarde sont distincts. La transaction de RestoreFolderHandlingAsync aux lignes 422-443 concerne un autre parcours. Le double du dépôt simule une panne unique sur l’écriture ToHandle de l’ancien. ApplyAsync relit les états après l’appel. Le témoin sans panne utilise un dépôt et un relevé de traces distincts. Sur 26ee39a2, les deux exécutions initiales de forge-2 et forge-3 échouent à la ligne 145. Sur 5251ebb8, les deux rejeux du test renforcé de forge-1 et forge-3 échouent à la ligne 153, après le témoin et les contrôles par message. Dans les quatre sorties, le récent est relu à traiter et le service a transmis zéro trace de succès MailMarkedToHandle pour lui à IAuditService.Trace, au lieu d’une. Ces sorties précèdent la présente adaptation. Dans BugHunterAnnulationTraitementPartielTests.cs, RelayerPanneAsync transmet à l’assertion la panne injectée si elle est la cause directe d’une UnavailableException. Toute autre exception est propagée telle quelle. Le montage adapté a compilé sans rejeu local. L’attribution par AuditService, la persistance du journal, PostgreSQL, le transport HTTP et les écrans restent à contrôler séparément.

Contrat vérifié dans Dans api-mail, src/Application/Services/Interfaces/IMailHandlingService.cs:32-34,47-53,77-82 définit la trace de chaque changement, son auteur et les deux états à rétablir. src/Domain/Entities/MailDb/MailHandlingState.cs:7-15 distingue l’état courant de l’historique. src/Domain/Rules/MailHandlingRule.cs:54-59 et src/Application/Services/Implementation/MailHandlingService.cs:544-555 expliquent la différence de date à la relecture. src/Application/Services/Implementation/AuditService.cs:99-110,121-145 décrit l’imputation et la mise en file. src/Api/Controllers/V1/AuditController.cs:72-79 limite la lecture à la boîte active. Dans e2e/scenarios.yml, E2E-TRIAGE-001 et E2E-TRIAGE-008 (1987-2004,2053-2067) documentent le geste et l’annulation réussie. E2E-AUDIT-001 et E2E-AUDIT-002 (1663-1690) documentent le journal web, l’auteur et la recherche par objet. Ces scénarios ne décrivent pas la panne. Invariant — Chaque message effectivement remis à traiter par « Annuler » doit avoir une trace de remise à traiter attribuée à la personne qui a agi, même si la suite de l’annulation échoue.

## Pistes de correction
Comparer, pour chaque message du fil, les changements réellement conservés et les traces émises, y compris si l’écriture suivante échoue.

## Recette après correction
Avec panne, appliquer le décompte à chacun des deux courriers après stabilisation, y compris si aucun changement ne subsiste. Sans panne, recommencer sur un fil fictif équivalent avec un nouveau relevé initial. Les deux messages doivent revenir à traiter avec une trace de succès chacun au nom de la personne qui a annulé. À la relecture par l’équipe de test, les deux ont IsToHandle vrai et IsHandled faux. L’ancien a un état explicite ToHandle et une date Handling.At renseignée. Le récent n’a aucun état explicite et Handling.At est nul. Refaire sans panne sur un seul message initialement à traiter par défaut. Vérifier son retour à traiter sans date et une seule remise à traiter réussie au nom de la même personne.

## Traçabilité
Finding BH-317da16481dbc416, investigation 9f0a5873a75c460db048eca04487a4fe, unité 0133f73fe2fe3f64618a186e5a53e7f36c354c37831746fd6563a27852d0d63b, détection 2026-12-27.
Versions {"api-mail": "5251ebb872f1b9c05099dd1b8da30d0d8ca8b7e7", "client-angular": "794dc62d15fcdb00c650ed8ce5d7f537de4adbb7", "client-mobile": "afb3e044566f7252336b16c28755b732f3ba8e28", "dtos-mss": "5d39b2ab5db264f957822782ae2b628eb2f077c8"}. Diff et sorties des deux essais dans state/proofs/9f0a5873a75c460db048eca04487a4fe.json, state/proofs/fd659bac14f142c1bea9575515eecfac.json, state/proofs/698257b44d034afca9d29471335a4b82.json, state/proofs/91441db695f84aa9824cb109b59e2382.json.

## Objectif
Si le message récent revient à traiter, une seule trace « Message remis à traiter » doit identifier ce message et la personne qui a annulé. Un message resté traité ne doit avoir aucune trace de remise à traiter réussie.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterAnnulationTraitementPartielTests.AnnulerLeTraitementDuFilTraceChaqueMessageEffectivementRouvert, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterAnnulationTraitementPartielTests.AnnulerLeTraitementDuFilTraceChaqueMessageEffectivementRouvert

Avec l’équipe de test, préparer sur le web une boîte fictive dont vous êtes titulaire. Dans la Boîte de réception (INBOX), créer un fil de deux courriers suivis, aux objets et identifiants distincts, sans « Pour info », attribution ni acquittement en attente. Traiter le premier, puis le remettre explicitement à traiter avant de recevoir le second en réponse. Le récent est à traiter par défaut. Prévoir une panne ponctuelle à la restauration de l’état explicite de l’ancien, sans autre intervention dans la boîte.

1. Après confirmation par l’équipe de test de l’enregistrement des actions de préparation, relever dans le journal d’audit web de cette boîte les lignes existantes pour chaque objet, notamment la remise à traiter de l’ancien. Noter le début de l’essai.
2. Dans « À traiter », marquer la réponse récente « Traité ». Faire relever par l’équipe de test les deux messages traités et le seul ancien à rétablir explicitement dans le résultat du geste.
3. Choisir « Annuler » une seule fois dans l’avis du traitement. Faire confirmer que la panne prévue est survenue. Noter le retour sans en déduire l’état des courriers.
4. Actualiser la boîte et rouvrir chaque courrier sans répéter le geste. Faire relire séparément les deux états et leurs dates côté serveur.
5. Une fois les écritures du journal prises en compte, actualiser le journal d’audit sur le web dans la même boîte. Rechercher chaque objet séparément. Écarter les lignes de préparation, retrouver les deux traitements de l’essai et compter les remises à traiter réussies depuis le début de l’essai pour chaque courrier. Vérifier leur auteur. Si la fin des écritures est incertaine, laisser le contrôle en attente.

Avec panne, appliquer le décompte à chacun des deux courriers après stabilisation, y compris si aucun changement ne subsiste. Sans panne, recommencer sur un fil fictif équivalent avec un nouveau relevé initial. Les deux messages doivent revenir à traiter avec une trace de succès chacun au nom de la personne qui a annulé. À la relecture par l’équipe de test, les deux ont IsToHandle vrai et IsHandled faux. L’ancien a un état explicite ToHandle et une date Handling.At renseignée. Le récent n’a aucun état explicite et Handling.At est nul. Refaire sans panne sur un seul message initialement à traiter par défaut. Vérifier son retour à traiter sans date et une seule remise à traiter réussie au nom de la même personne.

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
- **MSSanté** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-623.md.

Empreinte BugHunter 317da16481dbc41655683e015ba7ca07492503c58026edfc299f2759f4e052be

## Timings

*(généré par `tools/timing/report.sh --task task-623 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 1 min 10 s | — | — | — | retenue par la contre-analyse : décision humaine requise |
| /contre-analyse | ok | 43 s | — | — | — | à trancher, majeur, rare |
| **Total cycle** | | **1 min 53 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
