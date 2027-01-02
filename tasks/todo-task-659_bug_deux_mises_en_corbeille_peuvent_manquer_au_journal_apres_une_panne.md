# task-659 — [BUG] Deux mises en Corbeille peuvent manquer au journal après une panne

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-3503be64690cbbbd (P1)
**Contre-analyse**: à trancher — 2027-01-02 (majeur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Sur le web, vous supprimez ensemble deux messages de votre boîte partagée.

### Le problème

Une panne du nettoyage local après déplacement peut empêcher de signaler chaque suppression.

### Le risque pour vous

Vous pourriez ignorer qui a supprimé chaque message.

### Le comportement attendu

Chaque suppression réussie doit figurer au journal à votre nom.

### Comment vérifier la correction

1. Faites préparer par l’équipe de test deux messages fictifs d’objets distincts et une panne au retrait de la seconde copie locale.
2. En réception, hors recherche, désactivez « Mode conversation ».
3. Activez « Mode sélection », cochez les deux messages et cliquez une fois sur « Supprimer ».
4. Après rétablissement, actualisez et vérifiez les deux objets en Corbeille.
5. Dans « Journal d’audit », choisissez la période du geste et « Tous » pour « Statut ».
6. Sans autre filtre, cliquez sur « Rechercher ».
7. Vérifiez chaque suppression réussie par objet et votre nom dans « Qui ». Relevez toute erreur collective.

### Niveau de preuve

Dans l’essai simulé, les deux messages ont rejoint la Corbeille. Seul un échec collectif a été signalé. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-3503be64690cbbbd).

## Contre-analyse (2027-01-02)

Code relu sur api-mail `0b3ce618` (`origin/develop`). Le défaut est réel et toujours présent. La fréquence et l'effet à l'écran sont corrigés.

- **Q1, déclencheur : rare.** Dans `ImapService.MoveEmailsToTrashAsync` (`ImapService.cs:4248-4294`), la trace par message n'est écrite qu'après la fermeture du dossier, le contrôle et le retrait local. Il faut un échec dans cette fenêtre, alors que la même base vient de répondre (`GetMailsByUidsAsync`, même appel). Trois entrées possibles, lues dans le code et non rejouées :
  - panne ou délai de PostgreSQL pendant `PurgeLocalMailsAsync` (cas de la fiche) ;
  - retrait simultané de la même ligne par une synchronisation ou une autre personne de la boîte (`DeleteMailsByUidsAsync`), entre la lecture et l'effacement de `MailRepository.DeleteMailAsync` (l. 3407) ;
  - requête abandonnée pendant la seule fermeture du dossier : sur le web, quitter la liste annule l'appel (`mail-list.component.ts`, `perFolder`, `takeUntilDestroyed`).
  Chaque fenêtre est courte ; elle s'allonge avec la taille de la sélection (une lecture et un effacement par message). Aucun comptage : pas de table d'audit dans les bases e2e de cette VM, et les journaux Seq demandent une connexion. La fiche disait « occasionnel » sans donnée. Même nature que BH-7b20e70671ff2145, BH-317da16481dbc416 et BH-87d3d899f468b902, classés rares.
- **Q2, écran.** La trace d'échec existe : une ligne en erreur, avec le dossier et le nom de la personne, sans sujet (« - », `audit-list.component.html`). Le nombre de messages n'est que dans le détail technique. « Qui a agi » n'est donc pas perdu ; **quels messages**, et le fait qu'ils sont bien partis, le sont. Suppression différée (web et mobile) : « La suppression a échoué : les messages ont été remis en place », alors qu'ils sont en Corbeille (`mail-pending-delete.service.ts`). Sélection du web : la liste ne retire pas les messages (`mail-list.component.ts`, `bulkDelete`) ; message d'erreur éventuel non vérifié. Aucun courrier perdu.
- **Q3, voisins de même cause : quatre sites dans `ImapService.cs`.** `MoveEmailsToTrashAsync` (4248), `DeleteEmailsFromTrashAsync` (4216, suppression **définitive**), `MoveToTrashAsync` (3999) et `DeletePermanentlyAsync` (3944) tracent après le retrait local. Les déplacements (`ImapFolderService`) tolèrent déjà l'échec local (`TryRekeyMovedMailsAsync`).
- **Q4, chemin sensible : trace d'audit (règle 14).** La PR api-mail #481 (task-649, ouverte) réécrit ces mêmes méthodes et leur trace : conflit certain si les deux avancent en parallèle.
- **Q5, test fourni.** Dépôt et messagerie simulés, appel direct du contrôleur : c'est une preuve, pas le test de non-régression. Il en faut un par la route HTTP, sur vrai PostgreSQL (règle 1b).

**Gravité** : majeur (règle 14, acte réussi non tracé comme tel). **Fréquence** : rare. **Issue de la matrice** : humain. **Verdict** : à trancher.

## Titre
[BUG] Deux mises en Corbeille peuvent manquer au journal après une panne

## Sévérité
MAJOR — Fréquence : occasionnel — la suppression groupée depuis la réception est prévue sur le web. Après le déplacement, le service retire chaque copie locale en base. Un dépassement de délai passager au second retrait suffit dans ce scénario. Le refus initial du témoin est indépendant.
Écran : non vérifié.
Les deux rejeux fournis du test initial donnent deux arrivées en Corbeille simulée, un retour 500, aucun succès individuel émis et un échec collectif sans UID. La gravité majeure tient à la traçabilité du geste selon la règle 14. Le médecin pourrait ne pas retrouver qui a supprimé chaque message. L’enregistrement et l’affichage restent à contrôler. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Suppression groupée de messages et journal d’audit de la boîte (api-mail)

## Description du problème
Sélectionner deux messages d’un même dossier. Après confirmation des deux déplacements par le serveur de messagerie, l’accès à la base de la boîte dépasse le délai lors du retrait de la seconde copie locale.

Dans l’essai, deux messages arrivent en Corbeille simulée. Le contrôleur renvoie 500 et le service émet un seul échec de suppression sans UID. Aucune réussite ne désigne les deux messages.

## Impact utilisateur et métier
Fréquence : occasionnel — la suppression groupée depuis la réception est prévue sur le web. Après le déplacement, le service retire chaque copie locale en base. Un dépassement de délai passager au second retrait suffit dans ce scénario. Le refus initial du témoin est indépendant.
Écran : non vérifié.
Les deux rejeux fournis du test initial donnent deux arrivées en Corbeille simulée, un retour 500, aucun succès individuel émis et un échec collectif sans UID. La gravité majeure tient à la traçabilité du geste selon la règle 14. Le médecin pourrait ne pas retrouver qui a supprimé chaque message. L’enregistrement et l’affichage restent à contrôler. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Sur le web, utiliser une boîte fictive en ligne avec accès au journal, une Corbeille vide et trois messages sur la même page de réception. Deux messages du même fil, d’objets distincts « Essai A » et « Essai B », ont une copie locale. Le troisième, « Témoin », reste hors sélection. L’équipe de test relève les identifiants des messages et l’auteur attendu. Elle prépare un dépassement de délai unique au retrait de la seconde copie locale après confirmation des deux déplacements.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans « Paramètres », désactiver « Mode conversation ». Revenir en réception et choisir « Fermer la recherche » si nécessaire. Repérer les trois lignes.
2. Choisir « Mode sélection ». Cocher seulement « Essai A » et « Essai B » sans changer de page ni de filtre. Faire activer la panne préparée, noter l’heure et cliquer une seule fois sur « Supprimer ».
3. Faire vérifier par l’équipe de test que la suppression groupée vise la réception, que les deux déplacements ont abouti et que le délai a expiré sur le second retrait local. Après rétablissement, actualiser la réception et consulter la Corbeille sans répéter la suppression. Compter les exemplaires des trois objets dans chacun des dossiers.
4. Dans « Journal d’audit » de la même boîte, régler « Période » pour inclure le geste, « Action » sur « Toutes » et « Statut » sur « Tous ». Laisser « Recherche », « Personne (RPPS) » et « Message-ID » vides. Cliquer sur « Rechercher ».
5. Parcourir les résultats à l’heure du geste, y compris les erreurs sans objet. Pour chaque objet, relever les suppressions, le dossier d’origine, le statut et le nom dans « Qui ». Distinguer une éventuelle erreur collective des deux réussites. Faire comparer par l’équipe les traces émises, les enregistrements et les lignes affichées.

## Résultat observé
Dans l’essai, deux messages arrivent en Corbeille simulée. Le contrôleur renvoie 500 et le service émet un seul échec de suppression sans UID. Aucune réussite ne désigne les deux messages.

## Résultat attendu
Le journal rend compte de chacun des deux déplacements confirmés avec l’auteur du geste. L’incident de nettoyage peut être signalé séparément.

## Critères d'acceptation
Après le déplacement, la réception contient uniquement « Témoin » et la Corbeille exactement un « Essai A » et un « Essai B ». Le service émet exactement deux succès MailDelete, un pour chaque UID source dans INBOX, aucun pour le témoin. Une erreur collective seule ne satisfait pas ce contrôle. Vérifier séparément que chaque réussite est enregistrée une seule fois pour son message et que la recherche restitue les deux réussites avec l’auteur du geste dans « Qui ».

## Preuve automatisée
Test mss.mail.api.tests.BugHunterJournalSuppressionGroupeeTests.LaMiseEnCorbeilleDuFilResteTraceeSiLeNettoyageLocalEchoue dans tests/mss.mail.api.tests/BugHunterJournalSuppressionGroupeeTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterJournalSuppressionGroupeeTests.cs b/tests/mss.mail.api.tests/BugHunterJournalSuppressionGroupeeTests.cs
new file mode 100644
index 00000000..7228dd81
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterJournalSuppressionGroupeeTests.cs
@@ -0,0 +1,213 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using MailKit.Net.Imap;
+using MailKit.Search;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.Application;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterJournalSuppressionGroupeeTests
+{
+    [Fact]
+    public async Task LaMiseEnCorbeilleDuFilResteTraceeSiLeNettoyageLocalEchoue()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var sansCoupure = await SupprimerFilAsync(panneLocale: false, ct, refusInitial: false);
+        Assert.Equal(new[] { 7, 8 }, sansCoupure);
+
+        var temoin = await SupprimerFilAsync(panneLocale: false, ct);
+        Assert.Equal(new[] { 7, 8 }, temoin);
+
+        var traces = await SupprimerFilAsync(panneLocale: true, ct);
+        Assert.Equal(new[] { 7, 8 }, traces);
+    }
+
+    private static async Task<int[]> SupprimerFilAsync(bool panneLocale, CancellationToken ct, bool refusInitial = true)
+    {
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", IsOnlineMode = true };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(true);
+        var sessions = Substitute.For<IMailClientSessionManager>();
+        sessions.AcquireLockAsync(contexte, Arg.Any<string>(), Arg.Any<ILogger>(), Arg.Any<CancellationToken>(),
+                Arg.Any<string>(), Arg.Any<string>(), Arg.Any<int>())
+            .Returns(c => ImapLockScope.AcquireAsync(sessions, contexte, c.ArgAt<string>(1), c.Arg<ILogger>(), ct));
+
+        var locaux = new Dictionary<uint, MailDto>
+        {
+            [7] = new() { FolderPath = "INBOX", Uid = 7, MessageId = "fil-test" },
+            [8] = new() { FolderPath = "INBOX", Uid = 8, MessageId = "suite-test", InReplyTo = "fil-test" }
+        };
+        var depot = Substitute.For<IMailRepository>();
+        depot.GetMailsByUidsAsync("INBOX", Arg.Any<IEnumerable<uint>>(), MailBuildType.Header)
+            .Returns(c => c.ArgAt<IEnumerable<uint>>(1).Where(locaux.ContainsKey).ToDictionary(u => u, u => locaux[u]));
+        var incidents = 0;
+        var ordre = new List<string>();
+        depot.DeleteMailAsync("INBOX", Arg.Any<uint>()).Returns(c =>
+        {
+            if (panneLocale && c.Arg<uint>() == 8 && incidents == 0)
+            {
+                ordre.Add("délai sur 8");
+                incidents++;
+                return Task.FromException(new TimeoutException("Miroir indisponible"));
+            }
+            ordre.Add($"retrait {c.Arg<uint>()}");
+            locaux.Remove(c.Arg<uint>());
+            return Task.CompletedTask;
+        });
+
+        var presents = locaux.Keys.ToHashSet();
+        // Les deux messages du fil sont sélectionnés. Le troisième reste hors sélection.
+        var autres = new HashSet<uint> { 9 };
+        var arrives = new List<uint>();
+        var reception = Substitute.For<IMailFolder>();
+        reception.Name.Returns("INBOX");
+        reception.FullName.Returns("INBOX");
+        reception.Attributes.Returns(FolderAttributes.Inbox);
+        reception.SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>())
+            .Returns(c => ChercherAsync(presents.Concat(autres), c.Arg<SearchQuery>()));
+        var corbeille = Substitute.For<IMailFolder>();
+        corbeille.FullName.Returns("Trash");
+        corbeille.Attributes.Returns(FolderAttributes.Trash);
+        corbeille.SearchAsync(Arg.Any<SearchQuery>(), Arg.Any<CancellationToken>())
+            .Returns(c => ChercherAsync(arrives, c.Arg<SearchQuery>()));
+        reception.MoveToAsync(Arg.Any<IList<UniqueId>>(), corbeille, Arg.Any<CancellationToken>())
+            .Returns(c =>
+            {
+                var sources = c.ArgAt<IList<UniqueId>>(0)
+                    .Where(u => presents.Remove(u.Id) || autres.Remove(u.Id)).ToList();
+                var cibles = sources.Select(u => new UniqueId(u.Id + 70u)).ToList();
+                arrives.AddRange(cibles.Select(u => u.Id));
+                ordre.Add("déplacement");
+                return Task.FromResult(new UniqueIdMap(sources, cibles));
+            });
+        using var client = Substitute.For<IImapClientWrapper>();
+        client.Capabilities.Returns(ImapCapabilities.Move | ImapCapabilities.UidPlus);
+        client.GetFolderAsync("INBOX", Arg.Any<CancellationToken>()).Returns(reception);
+        client.GetFolderAsync(SpecialFolder.Trash, Arg.Any<CancellationToken>()).Returns(corbeille);
+        var connexion = Substitute.For<IImapConnectionService>();
+        var joignable = panneLocale || !refusInitial;
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(_ => joignable
+            ? Result<IImapClientWrapper>.Success(client)
+            : Result<IImapClientWrapper>.Unavailable("Coupure simulée"));
+
+        var journal = new List<MssAuditTrace>();
+        var audit = Substitute.For<IAuditService>();
+        audit.When(a => a.Trace(AuditActionType.MailDelete, Arg.Any<Action<MssAuditTrace>>())).Do(c =>
+        {
+            var trace = new MssAuditTrace();
+            c.Arg<Action<MssAuditTrace>>()(trace);
+            journal.Add(trace);
+        });
+        var cache = Substitute.For<IResilientCacheService>();
+        var dossiers = Substitute.For<IFolderRepository>();
+        var serviceDossiers = Substitute.For<IImapFolderService>();
+        var garde = new FolderPathGuard(dossiers, serviceDossiers, contexte, NullLogger<FolderPathGuard>.Instance);
+        await garde.EnsureKnownAsync("INBOX", ct);
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), dossiers, connexion, null!, // XDM inutilisé pour la suppression
+            Substitute.For<IEmailBuildingService>(), audit, Substitute.For<IHtmlBodySanitizer>());
+        var fournisseurs = new MailDataProviderFactory(mode,
+            new OnlineMailDataProvider(imap, depot, NullLogger<OnlineMailDataProvider>.Instance),
+            new OfflineMailDataProvider(dossiers, depot, NullLogger<OfflineMailDataProvider>.Instance),
+            NullLogger<MailDataProviderFactory>.Instance);
+        var flags = Substitute.For<IEmailFlagService>();
+        var controleur = new MailController(NullLogger<MailController>.Instance,
+            new ServiceImplementation(imap, Substitute.For<ISmtpService>(), flags),
+            Substitute.For<IEmailSummaryService>(), new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            cache, Substitute.For<IFeatureFlagService>(), mode, Substitute.For<IPendingActionService>(),
+            fournisseurs, Substitute.For<IMdnService>(), flags, serviceDossiers, Substitute.For<IDraftCacheRepository>(),
+            Substitute.For<IMailCancellationService>(), audit, depot, contexte);
+
+        Assert.True(controleur.ModelState.IsValid);
+        Assert.Equal(locaux[7].MessageId, locaux[8].InReplyTo);
+        Assert.Equal(new uint[] { 7, 8 }, presents.Order());
+        Assert.True(mode.IsOnlineMode);
+        Assert.NotEqual(locaux[7].MessageId, locaux[8].MessageId);
+        Assert.Empty(journal);
+        var receptionAvant = await RelireAsync(reception, ct);
+        var corbeilleAvant = await RelireAsync(corbeille, ct);
+        Assert.Equal(new uint[] { 7, 8, 9 }, receptionAvant);
+        Assert.Empty(corbeilleAvant);
+        if (!joignable)
+        {
+            // Témoin négatif avant tout déplacement, puis reprise sans incident local.
+            var refus = await controleur.DeleteEmailsAsync("INBOX", [7, 8], ct);
+            var erreur = Assert.IsType<ObjectResult>(refus);
+            Assert.Equal(503, erreur.StatusCode);
+            Assert.Empty(arrives);
+            Assert.Equal(new uint[] { 7, 8 }, presents.Order());
+            Assert.DoesNotContain(journal, t => t.Success);
+            Assert.Empty(ordre);
+            Assert.Equal(new uint[] { 7, 8 }, locaux.Keys.Order());
+            var receptionApresRefus = await RelireAsync(reception, ct);
+            var corbeilleApresRefus = await RelireAsync(corbeille, ct);
+            Assert.Equal(receptionAvant, receptionApresRefus);
+            Assert.Empty(corbeilleApresRefus);
+            joignable = true;
+        }
+
+        var reponse = await controleur.DeleteEmailsAsync("INBOX", [7, 8], ct);
+        Assert.Empty(presents);
+        Assert.Equal(new uint[] { 77, 78 }, arrives.Order());
+        Assert.Equal(panneLocale ? 1 : 0, incidents);
+        var receptionApres = await RelireAsync(reception, ct);
+        var corbeilleApres = await RelireAsync(corbeille, ct);
+        Assert.Equal(new uint[] { 9 }, receptionApres);
+        Assert.Equal(new uint[] { 77, 78 }, corbeilleApres);
+        await reception.Received(1).MoveToAsync(Arg.Any<IList<UniqueId>>(), corbeille, Arg.Any<CancellationToken>());
+        await depot.DidNotReceive().DeleteMailAsync("INBOX", 9);
+        if (panneLocale)
+        {
+            Assert.Equal(new[] { "déplacement", "retrait 7", "délai sur 8" }, ordre.Take(3));
+        }
+        else
+        {
+            var ok = Assert.IsType<OkObjectResult>(reponse);
+            Assert.Equal(200, ok.StatusCode);
+            Assert.Equal(2, ok.Value);
+            Assert.Empty(locaux);
+        }
+        Assert.DoesNotContain(journal, t => t.Success && (t.FolderPath != "INBOX" || t.MailUid is not (7 or 8)));
+        var succes = journal.Where(t => t.Success && t.FolderPath == "INBOX")
+            .Select(t => t.MailUid).OfType<int>().Order().ToArray();
+        TestContext.Current.TestOutputHelper?.WriteLine(
+            $"Incidents locaux = {incidents}, statut = {(reponse as ObjectResult)?.StatusCode}, " +
+            $"UID en Corbeille = {string.Join(",", arrives)}, succès par message = {succes.Length}, " +
+            $"échecs sans UID = {journal.Count(t => !t.Success && t.MailUid is null)}");
+        return succes;
+    }
+
+    private static Task<IList<UniqueId>> ChercherAsync(IEnumerable<uint> contenu, SearchQuery requete)
+    {
+        var ids = contenu.Order().Select(u => new UniqueId(u));
+        if (requete is UidSearchQuery selection)
+        {
+            ids = ids.Where(u => selection.Uids.Contains(u));
+        }
+        return Task.FromResult<IList<UniqueId>>(ids.ToList());
+    }
+
+    private static async Task<uint[]> RelireAsync(IMailFolder dossier, CancellationToken ct)
+    {
+        await dossier.OpenAsync(FolderAccess.ReadOnly, ct);
+        var ids = await dossier.SearchAsync(SearchQuery.All, ct);
+        await dossier.CloseAsync(false, ct);
+        return ids.Select(u => u.Id).Order().ToArray();
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterJournalSuppressionGroupeeTests.LaMiseEnCorbeilleDuFilResteTraceeSiLeNettoyageLocalEchoue`

Avant correction, deux échecs attendus et observés sur 643dc4dfa185b58c2282d1854649a989f1653a1f. Assertion relevée « Assert.Equal() Failure: Collections differ
           ↓ (pos 0)
Expected: [7, 8]
Actual:   [] ».

## Analyse technique
Le test appelle directement MailController.DeleteEmailsAsync pour INBOX et les UID 7 et 8, après vérification séparée par FolderPathGuard. La route déclarée pour ce dossier est /api/v1/Mail/folders/INBOX/emails/bulk avec la méthode DELETE. Le routage HTTP et le client ne sont pas exécutés. ServiceImplementation.cs:144-150 appelle ImapService.DeleteEmailsAsync. Dans ImapService.cs:4246-4299, MoveEmailsToTrashAsync déplace les messages, vérifie la source puis attend PurgeLocalMailsAsync avant TraceBulkDeleteAudits. MailRepository.cs:3407-3422 lit puis retire chaque copie existante. Le délai simulé sur 8 conduit au traitement collectif d’ImapService.cs:4187-4199. Le double d’IAuditService capte les appels MailDelete en mémoire. L’attribution et la mise en file de AuditService.cs:99-110, la persistance et le rendu restent hors essai. Les deux rejeux initiaux donnent 77 et 78 en Corbeille dans les deux cas, deux succès après reprise du 503 et zéro avec la panne locale seule. Le test renforcé ajoute un passage sans aucune coupure, la relecture des deux dossiers et le témoin 9 hors sélection. Les objets distincts servent au contrôle manuel. Le test distingue les messages par leurs identifiants.

Contrat vérifié dans Règle 14 du brief. Dans api-mail, src/Api/Controllers/V1/MailController.cs:41-44 et 1564-1592, src/Api/Audit/AuditAttributes.cs:154-163 et src/Application/Services/Implementation/ImapService.cs:4302-4326 situent la trace de suppression par message. BulkMailActionService.cs:203-215 et tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.BulkActions.cs:145-170 documentent le même attendu par une autre entrée. e2e/scenarios.yml:1804-1831 décrit l’auteur et les actions distinctes au journal. Pour les gestes web, voir docs/aide/conversation.md:11-16, liste-des-messages.md:56-58, messages-selectionner-deplacer.md:11-23, messages-supprimer-restaurer.md:11-22 et journal-d-audit.md:21-46 dans ce même dossier. Invariant — Chaque message effectivement déplacé en Corbeille doit avoir une trace de suppression réussie permettant de retrouver le message et l’auteur du geste, même si le nettoyage de la copie locale échoue.

## Pistes de correction
> Contre-analyse du 2027-01-02 : tracer dès que le serveur de messagerie a confirmé, avant la fermeture et le retrait local, puis rendre le nettoyage local non bloquant (la synchronisation le rattrape), sur les quatre sites. Ne jamais tracer deux fois le même message (succès puis échec collectif). Partir de `develop` après le merge de task-649.

Distinguer le résultat du déplacement confirmé de celui du nettoyage local lors du contrôle des traces. Comparer les UID d’origine, les confirmations du serveur et les événements de suppression.

## Recette après correction
Sur des jeux fictifs indépendants, appliquer la même recette sans incident puis avec le délai local. Dans chaque cas, contrôler les deux dossiers, les deux émissions, puis l’enregistrement et le résultat de la recherche tous statuts inclus. Une erreur distincte de nettoyage est admise. Pour la non-régression, simuler une indisponibilité avant déplacement. Au retour 503, vérifier les trois messages en réception, la Corbeille vide et zéro succès de suppression. Rétablir la connexion, refaire la sélection et la suppression une fois, puis répéter les contrôles du cas sans incident.

## Traçabilité
Finding BH-3503be64690cbbbd, investigation fa44b2731da24d1aa4098a5ec471a78b, unité 09a739b5b0ade1cb9d529e2eaa69d46296d39668836949a9332b5003d3d9852a, détection 2027-01-02.
Versions {"api-mail": "643dc4dfa185b58c2282d1854649a989f1653a1f", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "8691cb8e70d4194306d12123668d04bcb2edfdc6", "client-mobile": "3e83a07698b2807f7ba00dff07f0d183ea8edf09", "dtos-mss": "ec92661a4907d21e9f24ca3d9c73043ba55f9ef1"}. Diff et sorties des deux essais dans state/proofs/fa44b2731da24d1aa4098a5ec471a78b.json, state/proofs/cfc9441be6554596affe9fd44e0c4027.json.

## Objectif
Le journal rend compte de chacun des deux déplacements confirmés avec l’auteur du geste. L’incident de nettoyage peut être signalé séparément.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterJournalSuppressionGroupeeTests.LaMiseEnCorbeilleDuFilResteTraceeSiLeNettoyageLocalEchoue, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.BugHunterJournalSuppressionGroupeeTests.LaMiseEnCorbeilleDuFilResteTraceeSiLeNettoyageLocalEchoue"

Sur le web, utiliser une boîte fictive en ligne avec accès au journal, une Corbeille vide et trois messages sur la même page de réception. Deux messages du même fil, d’objets distincts « Essai A » et « Essai B », ont une copie locale. Le troisième, « Témoin », reste hors sélection. L’équipe de test relève les identifiants des messages et l’auteur attendu. Elle prépare un dépassement de délai unique au retrait de la seconde copie locale après confirmation des deux déplacements.

1. Dans « Paramètres », désactiver « Mode conversation ». Revenir en réception et choisir « Fermer la recherche » si nécessaire. Repérer les trois lignes.
2. Choisir « Mode sélection ». Cocher seulement « Essai A » et « Essai B » sans changer de page ni de filtre. Faire activer la panne préparée, noter l’heure et cliquer une seule fois sur « Supprimer ».
3. Faire vérifier par l’équipe de test que la suppression groupée vise la réception, que les deux déplacements ont abouti et que le délai a expiré sur le second retrait local. Après rétablissement, actualiser la réception et consulter la Corbeille sans répéter la suppression. Compter les exemplaires des trois objets dans chacun des dossiers.
4. Dans « Journal d’audit » de la même boîte, régler « Période » pour inclure le geste, « Action » sur « Toutes » et « Statut » sur « Tous ». Laisser « Recherche », « Personne (RPPS) » et « Message-ID » vides. Cliquer sur « Rechercher ».
5. Parcourir les résultats à l’heure du geste, y compris les erreurs sans objet. Pour chaque objet, relever les suppressions, le dossier d’origine, le statut et le nom dans « Qui ». Distinguer une éventuelle erreur collective des deux réussites. Faire comparer par l’équipe les traces émises, les enregistrements et les lignes affichées.

Sur des jeux fictifs indépendants, appliquer la même recette sans incident puis avec le délai local. Dans chaque cas, contrôler les deux dossiers, les deux émissions, puis l’enregistrement et le résultat de la recherche tous statuts inclus. Une erreur distincte de nettoyage est admise. Pour la non-régression, simuler une indisponibilité avant déplacement. Au retour 503, vérifier les trois messages en réception, la Corbeille vide et zéro succès de suppression. Rétablir la connexion, refaire la sélection et la suppression une fois, puis répéter les contrôles du cas sans incident.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-659.md.

Empreinte BugHunter 3503be64690cbbbde73ab23b73ee3140c66419e1bc7cbaacca825a069f6794cd

## Timings

*(généré par `tools/timing/report.sh --task task-659 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 20 s | — | — | — | contre-analyse d'abord |
| /contre-analyse | ok | 2 min 10 s | — | — | — | à trancher, majeur, rare |
| **Total cycle** | | **2 min 31 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
