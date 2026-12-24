# task-607 — [BUG] « Synthèse IA » reste vide pour un courrier de Mon espace santé

**Repos**: api-mail
**Correctif léger**: décision humaine du 2026-12-24 (`/correctif`)
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-b627dccc705e5383 (P2)
**Contre-analyse**: développer — 2026-12-24 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous demandez la synthèse d’un message de Mon espace santé sur les horaires du cabinet. Ce courrier sans pièce jointe a été classé automatiquement.

### Le problème

Le courrier contient du texte. La synthèse reste vide après deux demandes.

### Le risque pour vous

Vous pourriez devoir relire tout le courrier.

### Le comportement attendu

Vous devriez obtenir le résumé dès la première demande et le retrouver à la seconde.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer deux messages fictifs de même texte, l’un ordinaire et l’autre classé comme ce courrier.
2. Avec son aide, demandez la synthèse du message ordinaire.
3. Demandez deux fois celle du courrier classé et comparez les réponses au résumé du message ordinaire.

### Niveau de preuve

Lors de l’essai initial, le message ordinaire a donné un résumé. Les deux réponses pour le courrier classé étaient vides. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-b627dccc705e5383).

## Contre-analyse (2026-12-24)

- **Déclencheur réaliste** : oui. Un courrier de patient (`…@patient.mssante.fr`) inséré en une seule fois, contenu compris, ce que fait la synchronisation de fond. `AddPatientMessageDocument` (`MailRepository.cs:645-693`) lui ajoute une fiche COURRIER sans code LOINC ni texte, et pose `HasMedicalDocuments`. Le chemin « en-têtes, puis contenu » (`UpdateExistingMailWithContentAsync`) remet le drapeau à faux : la synthèse y marche déjà. Comptages : 0 courrier de patient dans les bases de dev du poste et des VM, et dans 40 bases du banc ; la part réelle reste inconnue. Fréquence : occasionnel (la fiche disait « courant »).
- **Effet à l'écran** : client-angular ouvre une synthèse sans texte, qui remplace le corps jusqu'à « Revenir au message » (`mail-summary.component.html`). client-mobile affiche la carte de synthèse sans texte, le corps restant lisible dessous. Aucun message d'erreur : le médecin croit que la synthèse n'a rien trouvé.
- **Voisins de même cause** : tout message dont aucun document n'a de texte à résumer perd de même son corps (document CDA sans code LOINC). Corrigé par la même ligne. Noté sans élargir : `HasMedicalDocuments` vaut vrai ou faux selon l'ordre d'arrivée d'un même courrier de patient.
- **Chemin sensible** : aucun. Ni donnée, ni droit, ni trace, ni statut HTTP modifié ; le texte du médecin part déjà au même modèle pour un message ordinaire.
- **Test fragile** : la preuve BugHunter appelle le service sur une base en mémoire. La règle 1b demande en plus un test d'intégration par la vraie route, avec un courrier déposé dans Dovecot.
- **Gravité × fréquence** : mineur × occasionnel → task. Verdict : développer.

## Titre
[BUG] « Synthèse IA » reste vide pour un courrier de Mon espace santé

## Sévérité
MINOR — Fréquence : courant — la lecture d’un courrier texte de Mon espace santé relève du parcours habituel. Lors d’une première insertion complète, la messagerie crée automatiquement sa fiche de classement. La proportion de ces insertions reste inconnue.
Écran : non vérifié.
Dans les deux rejeux du test initial, le service a renvoyé deux succès sans résumé pour le courrier classé. Le message ordinaire de même texte a donné le résumé attendu. Le médecin pourrait devoir relire le courrier entier. Ces essais ne montrent aucune perte du message.

## Fonctionnalité concernée
Messages reçus · Synthèse IA (api-mail)

## Description du problème
La synchronisation enregistre directement un nouveau message texte de Mon espace santé, sans pièce jointe. Son seul document est la fiche COURRIER créée automatiquement. Demander la synthèse, puis la redemander.

Le service renvoie deux succès avec un texte de synthèse vide, malgré un corps lisible que le témoin permet de résumer.

## Impact utilisateur et métier
Fréquence : courant — la lecture d’un courrier texte de Mon espace santé relève du parcours habituel. Lors d’une première insertion complète, la messagerie crée automatiquement sa fiche de classement. La proportion de ces insertions reste inconnue.
Écran : non vérifié.
Dans les deux rejeux du test initial, le service a renvoyé deux succès sans résumé pour le courrier classé. Le message ordinaire de même texte a donné le résumé attendu. Le médecin pourrait devoir relire le courrier entier. Ces essais ne montrent aucune perte du message.

## Prérequis de reproduction
Avec l’équipe de test, préparer cinq messages fictifs « Horaires » dans la boîte de réception INBOX en mémoire, sans en-tête préexistant ni résumé enregistré. Utiliser le service de synthèse sans cache. Le fournisseur simulé enregistre chaque demande et répond « Bureau ouvert le jeudi. » si elle contient « Ouverture du bureau le jeudi. », sinon il renvoie un texte vide. Le message 1 est vide et sans document. Le 2 contient « Ouverture du bureau le jeudi. » sans document. Le 3 contient la même phrase sans pièce jointe. Son origine Mon espace santé est déjà reconnue et son insertion crée la seule fiche COURRIER de format EMAIL, sans code ni texte propre. Préparer au dépôt deux témoins avec chacun un seul document CDA contenant cette phrase uniquement en HTML. Le 4 a un corps vide et son document ne porte aucun code LOINC. Le 5 a pour corps « Livraison des chaises le mardi. » et son document porte le code LOINC 11502-2.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Faire relire les cinq messages avec leur contenu par l’équipe de test. Vérifier les textes, les documents et l’absence de résumé avant chaque première demande.
2. Demander la synthèse du message 1, puis celle du 4. Après chacune, relever le résultat et le nombre total de demandes reçues par le fournisseur.
3. Demander la synthèse du 2 et relever le résumé et le texte soumis au fournisseur.
4. Demander celle du 5. Isoler la nouvelle demande et rechercher séparément la phrase sur les horaires et celle sur les chaises.
5. Demander la synthèse du 3. Faire vider le suivi des objets en mémoire par l’équipe de test, puis demander de nouveau la synthèse du 3 pour provoquer une relecture depuis le dépôt. Comparer les deux réponses à celle du 2.
6. Faire relire le 3 après la seconde demande et comparer le corps, la fiche et le résumé enregistré aux valeurs attendues.

## Résultat observé
Le service renvoie deux succès avec un texte de synthèse vide, malgré un corps lisible que le témoin permet de résumer.

## Résultat attendu
Le même texte donne le résumé du fournisseur simulé dès la première demande et à la réouverture, y compris pour le courrier classé.

## Critères d'acceptation
Les six demandes de synthèse réussissent. Les messages 1 et 4 donnent chacun un résumé vide et le compteur reste à zéro après chacun. Le 2 provoque un appel contenant « Ouverture du bureau le jeudi. ». Le 5 provoque un seul appel supplémentaire contenant cette phrase et excluant « Livraison des chaises le mardi. ». Les messages 2 et 5 et les deux demandes du 3 donnent chacun « Bureau ouvert le jeudi. ». À la relecture finale du 3, le résumé enregistré correspond à la seconde réponse, le texte initial est intact et la fiche unique garde le même identifiant.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterSyntheseCourrierPatientTests.LaSyntheseDuCourrierPatientResteDisponibleALaReouverture dans tests/mss.mail.infrastructure.tests/BugHunterSyntheseCourrierPatientTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterSyntheseCourrierPatientTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterSyntheseCourrierPatientTests.cs
new file mode 100644
index 00000000..014d9da2
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterSyntheseCourrierPatientTests.cs
@@ -0,0 +1,186 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.SemanticKernel;
+using Microsoft.SemanticKernel.ChatCompletion;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+
+namespace mss.mail.infrastructure.tests;
+
+public class BugHunterSyntheseCourrierPatientTests
+{
+    [Fact]
+    public async Task LaSyntheseDuCourrierPatientResteDisponibleALaReouverture()
+    {
+        const string texte = "Ouverture du bureau le jeudi.";
+        const string reponse = "Bureau ouvert le jeudi.";
+        const string accompagnement = "Livraison des chaises le mardi.";
+        const string codeDocument = "11502-2";
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test" };
+        using var depot = new MailRepository(db, contexte, NullLogger<MailRepository>.Instance);
+        var cache = NoOpResilientCacheService.Instance;
+        var imap = new ImapService(NullLogger<ImapService>.Instance,
+            Substitute.For<IMailClientSessionManager>(), contexte, depot,
+            Substitute.For<IMailMessagePublisher>(), cache, Substitute.For<IDistributedLockService>(),
+            Substitute.For<IMailEnrichmentNotifier>(), Substitute.For<IFolderRepository>(),
+            Substitute.For<IImapConnectionService>(), Substitute.For<IIheXdmProcessingService>(),
+            Substitute.For<IEmailBuildingService>(), Substitute.For<IAuditService>(),
+            Substitute.For<IHtmlBodySanitizer>());
+
+        var demandes = new List<string>();
+        var modele = Substitute.For<IChatCompletionService>();
+        modele.GetChatMessageContentsAsync(
+                Arg.Any<ChatHistory>(), Arg.Any<PromptExecutionSettings?>(),
+                Arg.Any<Kernel?>(), Arg.Any<CancellationToken>())
+            .Returns(appel =>
+            {
+                var contenu = appel.Arg<ChatHistory>().Last().Content ?? string.Empty;
+                demandes.Add(contenu);
+                var resultat = contenu.Contains(texte, StringComparison.Ordinal) ? reponse : string.Empty;
+                return Task.FromResult<IReadOnlyList<ChatMessageContent>>(
+                    [new ChatMessageContent(AuthorRole.Assistant, resultat)]);
+            });
+        var constructeur = Kernel.CreateBuilder();
+        constructeur.Services.AddSingleton(modele);
+        var service = new EmailSummaryService(NullLogger<EmailSummaryService>.Instance,
+            imap, constructeur.Build(), cache, contexte);
+
+        await depot.AddNewMail(Message(1, string.Empty, false));
+        await depot.AddNewMail(Message(2, texte, false));
+        await depot.AddNewMail(Message(3, texte, true));
+        await depot.AddNewMail(AvecDocument(4, string.Empty, null, texte));
+        await depot.AddNewMail(AvecDocument(5, accompagnement, codeDocument, texte));
+        db.ChangeTracker.Clear();
+
+        var courrier = await depot.GetMailAsync("INBOX", 3, MailBuildType.WithContent);
+        Assert.NotNull(courrier);
+        Assert.NotNull(courrier.Content);
+        Assert.Equal(texte, courrier.Content.Body);
+        Assert.Empty(courrier.Content.Summary);
+        var fiche = Assert.Single(courrier.Content.MedicalDocuments);
+        Assert.Equal("EMAIL", fiche.Format);
+        Assert.Null(fiche.Loinc);
+
+        Assert.True(courrier.HasMedicalDocuments);
+        Assert.Empty(courrier.Attachments);
+        Assert.Empty(fiche.Body ?? string.Empty);
+        Assert.Empty(fiche.BodyHtml ?? string.Empty);
+
+        var initialVide = await depot.GetMailAsync("INBOX", 1, MailBuildType.WithContent);
+        Assert.NotNull(initialVide);
+        Assert.NotNull(initialVide.Content);
+        Assert.Empty(initialVide.Content.Body);
+        Assert.Empty(initialVide.Content.BodyHtml);
+        Assert.Empty(initialVide.Content.MedicalDocuments);
+        Assert.Empty(initialVide.Content.Summary);
+
+        var vide = await service.ProcessEmailSummariesAsync("INBOX", 1, ct);
+        Assert.True(vide.IsSuccess);
+        Assert.Empty(vide.Value.MarkdownSummary);
+        Assert.Empty(demandes);
+
+        var sansCode = await depot.GetMailAsync("INBOX", 4, MailBuildType.WithContent);
+        Assert.NotNull(sansCode);
+        Assert.NotNull(sansCode.Content);
+        Assert.True(sansCode.HasMedicalDocuments);
+        Assert.Empty(sansCode.Content.Body);
+        Assert.Empty(sansCode.Content.BodyHtml);
+        Assert.Empty(sansCode.Content.Summary);
+        var documentSansCode = Assert.Single(sansCode.Content.MedicalDocuments);
+        Assert.Null(documentSansCode.Loinc);
+        Assert.Equal($"<p>{texte}</p>", documentSansCode.BodyHtml);
+
+        var ignore = await service.ProcessEmailSummariesAsync("INBOX", 4, ct);
+        Assert.True(ignore.IsSuccess);
+        Assert.Empty(ignore.Value.MarkdownSummary);
+        Assert.Empty(demandes);
+
+        var ordinaire = await depot.GetMailAsync("INBOX", 2, MailBuildType.WithContent);
+        Assert.NotNull(ordinaire);
+        Assert.NotNull(ordinaire.Content);
+        Assert.Equal(texte, ordinaire.Content.Body);
+        Assert.Empty(ordinaire.Content.MedicalDocuments);
+        Assert.Empty(ordinaire.Content.Summary);
+
+        var temoin = await service.ProcessEmailSummariesAsync("INBOX", 2, ct);
+        Assert.True(temoin.IsSuccess);
+        Assert.Equal(reponse, temoin.Value.MarkdownSummary);
+        var demande = Assert.Single(demandes);
+        Assert.Contains(texte, demande, StringComparison.Ordinal);
+
+        var avecCode = await depot.GetMailAsync("INBOX", 5, MailBuildType.WithContent);
+        Assert.NotNull(avecCode);
+        Assert.NotNull(avecCode.Content);
+        Assert.True(avecCode.HasMedicalDocuments);
+        Assert.Equal(accompagnement, avecCode.Content.Body);
+        Assert.Empty(avecCode.Content.Summary);
+        var documentCode = Assert.Single(avecCode.Content.MedicalDocuments);
+        Assert.Equal(codeDocument, documentCode.Loinc);
+        Assert.Equal($"<p>{texte}</p>", documentCode.BodyHtml);
+
+        var priorite = await service.ProcessEmailSummariesAsync("INBOX", 5, ct);
+        Assert.True(priorite.IsSuccess);
+        var envoiDocument = Assert.Single(demandes.GetRange(1, demandes.Count - 1));
+        Assert.Contains(texte, envoiDocument, StringComparison.Ordinal);
+        Assert.DoesNotContain(accompagnement, envoiDocument, StringComparison.Ordinal);
+        Assert.Equal(reponse, priorite.Value.MarkdownSummary);
+
+        var premiere = await service.ProcessEmailSummariesAsync("INBOX", 3, ct);
+        Assert.True(premiere.IsSuccess);
+        db.ChangeTracker.Clear();
+        var reprise = await service.ProcessEmailSummariesAsync("INBOX", 3, ct);
+        Assert.True(reprise.IsSuccess);
+        Assert.Equal(premiere.Value.MarkdownSummary, reprise.Value.MarkdownSummary);
+
+        db.ChangeTracker.Clear();
+        var apres = await depot.GetMailAsync("INBOX", 3, MailBuildType.WithContent);
+        Assert.NotNull(apres);
+        Assert.NotNull(apres.Content);
+        Assert.Equal(texte, apres.Content.Body);
+        Assert.Equal(reprise.Value.MarkdownSummary, apres.Content.Summary);
+        var ficheApres = Assert.Single(apres.Content.MedicalDocuments);
+        Assert.Equal(fiche.Id, ficheApres.Id);
+        Assert.Equal(reponse, reprise.Value.MarkdownSummary);
+    }
+
+    private static MailDto AvecDocument(uint uid, string corps, string? code, string contenu)
+    {
+        var message = Message(uid, corps, false);
+        message.HasMedicalDocuments = true;
+        message.Content!.MedicalDocuments.Add(new MailMedicalDocumentDto
+        {
+            DocumentId = $"document-test-{uid}",
+            Format = "CDA",
+            Category = new DocumentCategoryDto { Type = "Document" },
+            Loinc = code,
+            Body = string.Empty,
+            BodyHtml = $"<p>{contenu}</p>",
+            Attachments = []
+        });
+        return message;
+    }
+
+    private static MailDto Message(uint uid, string corps, bool patient) => new()
+    {
+        Uid = uid,
+        FolderPath = "INBOX",
+        MessageId = $"message-test-{uid}",
+        Subject = "Horaires",
+        SentDate = new DateTime(2026, 12, 1, 10, 0, 0, DateTimeKind.Utc),
+        From = new MailAddressDto { Name = "patient-test", Address = "dr.exemple@exemple.test" },
+        IsFromPatient = patient,
+        PatientInsMatricule = patient ? "patient-test" : null,
+        Content = new MailContentDto { Uid = uid, FolderPath = "INBOX", Body = corps }
+    };
+}

```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterSyntheseCourrierPatientTests.LaSyntheseDuCourrierPatientResteDisponibleALaReouverture`

Avant correction, deux échecs attendus et observés sur 7047686868f29136097d94c79ce1f6eed249e89e. Assertion relevée « Assert.Equal() Failure: Strings differ
           ↓ (pos 0)
Expected: "Bureau ouvert le jeudi."
Actual:   "" ».

## Analyse technique
La route de synthèse par dossier et identifiant est définie dans src/Api/Controllers/V1/MailController.cs, lignes 43 et 704 à 747. GetEmailSummaryAsync vérifie AiPipeline et peut servir une réponse en cache. FolderPathGuard.EnsureKnownAsync accepte INBOX. Le test appelle directement EmailSummaryService.ProcessEmailSummariesAsync, sans contrôleur ni cache actif. Le catalogue e2e/scenarios.yml décrit l’assistant dans les scénarios E2E-AI-001 à E2E-AI-003. Il ne valide pas les gestes de la synthèse individuelle. Le client web est absent.
Le chemin lu passe par EmailBuildingService.MapHeaderFields, BackgroundEnrichmentProcessor et EnrichedMailPersistence.WriteAsync. Le test commence après reconnaissance de l’origine. MailRepository.AddNewMail enregistre le corps et AddPatientMessageDocument crée la fiche EMAIL lors de l’insertion complète (src/Infrastructure/Repositories/MailDb/MailRepository.cs, lignes 213 à 225, 364 à 369 et 645 à 693). ImapService.FetchSingleEmailAsync relit le contenu en base. Dans src/Application/Services/Implementation/EmailSummaryService.cs, lignes 195 à 208, ExtractContent ignore la fiche sans code et renvoie le résultat vide de la boucle avant la lecture du corps. Les lignes 117 à 127 traduisent ce résultat en succès vide.
Les deux rejeux fournis portent sur le test initial. Les témoins 4 et 5 s’appuient sur les cas de EmailSummaryServiceCoverageTests.cs, lignes 65 à 105. Ils utilisent le texte HTML du document et laissent sa partie texte vide pour séparer les sources, car EmailBuildingService.cs, lignes 94 à 108, peut concaténer le texte du document au corps. Le test renforcé vérifie les entrées du fournisseur simulé et relit le 3 après les deux demandes. Il reste à rejouer par le coordinateur. Ni la synchronisation complète ni l’affichage ne sont exercés.

Contrat vérifié dans api-mail/src/Application/Constants/FeatureFlags.Descriptions.cs:32-35 et src/Application/Services/Interfaces/IEmailSummaryService.cs:7-16 décrivent le résumé du message reçu. tests/mss.mail.application.tests/Services/Mail/EmailSummaryServiceTests.cs:213-227 vérifie la génération à partir du corps. src/Domain/Rules/DocumentAnchor.cs:37-38 identifie EMAIL comme le format du message patient. src/Infrastructure/Repositories/MailDb/MailRepository.cs:364-369,676-693 conserve le texte sur le message. Invariant — Un message texte sans pièce jointe reste résumable quand son classement automatique ajoute une fiche de courrier sans texte propre.

## Pistes de correction
Distinguer la fiche de classement EMAIL d’une pièce jointe analysable lors du choix du texte à résumer. Conserver la priorité des documents exploitables.

## Recette après correction
Reprendre les six étapes avec une base en mémoire neuve et un relevé des appels initialement vide. Pour 1 et 4, vérifier le compteur même si la réponse est vide. Pour 2 et 5, contrôler chaque entrée du fournisseur, car la même réponse pourrait masquer un mélange des deux textes. Pour 3, vérifier séparément chaque réponse puis le contenu enregistré après relecture. Valider uniquement si tous les critères sont satisfaits.

## Traçabilité
Finding BH-b627dccc705e5383, investigation 7a361d9dbcc74578be7c6c9c1bf2cb5e, unité 0cb1f98b60e44a4667933005a869e0e7986c222755bf7d901176a5ef4b27b53a, détection 2026-12-24.
Versions {"api-mail": "7047686868f29136097d94c79ce1f6eed249e89e", "client-angular": "170fa89ac6169db87b39152b59bf0032d2b48c39", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/7a361d9dbcc74578be7c6c9c1bf2cb5e.json, state/proofs/98367783b882429fa25e66453461ac20.json, state/proofs/cf3db92466204713b26518354b6c5eb5.json, state/proofs/f3ea53cd95104c9688e55e041067a032.json.

## Objectif
Le même texte donne le résumé du fournisseur simulé dès la première demande et à la réouverture, y compris pour le courrier classé.

## Definition of Done
- [x] Reprendre mss.mail.infrastructure.tests.BugHunterSyntheseCourrierPatientTests.LaSyntheseDuCourrierPatientResteDisponibleALaReouverture, prouver le rouge initial et le vert après correction.
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis. (sans objet : aucun parcours modifié)
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore && dotnet test tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterSyntheseCourrierPatientTests.LaSyntheseDuCourrierPatientResteDisponibleALaReouverture"

Avec l’équipe de test, préparer cinq messages fictifs « Horaires » dans la boîte de réception INBOX en mémoire, sans en-tête préexistant ni résumé enregistré. Utiliser le service de synthèse sans cache. Le fournisseur simulé enregistre chaque demande et répond « Bureau ouvert le jeudi. » si elle contient « Ouverture du bureau le jeudi. », sinon il renvoie un texte vide. Le message 1 est vide et sans document. Le 2 contient « Ouverture du bureau le jeudi. » sans document. Le 3 contient la même phrase sans pièce jointe. Son origine Mon espace santé est déjà reconnue et son insertion crée la seule fiche COURRIER de format EMAIL, sans code ni texte propre. Préparer au dépôt deux témoins avec chacun un seul document CDA contenant cette phrase uniquement en HTML. Le 4 a un corps vide et son document ne porte aucun code LOINC. Le 5 a pour corps « Livraison des chaises le mardi. » et son document porte le code LOINC 11502-2.

1. Faire relire les cinq messages avec leur contenu par l’équipe de test. Vérifier les textes, les documents et l’absence de résumé avant chaque première demande.
2. Demander la synthèse du message 1, puis celle du 4. Après chacune, relever le résultat et le nombre total de demandes reçues par le fournisseur.
3. Demander la synthèse du 2 et relever le résumé et le texte soumis au fournisseur.
4. Demander celle du 5. Isoler la nouvelle demande et rechercher séparément la phrase sur les horaires et celle sur les chaises.
5. Demander la synthèse du 3. Faire vider le suivi des objets en mémoire par l’équipe de test, puis demander de nouveau la synthèse du 3 pour provoquer une relecture depuis le dépôt. Comparer les deux réponses à celle du 2.
6. Faire relire le 3 après la seconde demande et comparer le corps, la fiche et le résumé enregistré aux valeurs attendues.

Reprendre les six étapes avec une base en mémoire neuve et un relevé des appels initialement vide. Pour 1 et 4, vérifier le compteur même si la réponse est vide. Pour 2 et 5, contrôler chaque entrée du fournisseur, car la même réponse pourrait masquer un mélange des deux textes. Pour 3, vérifier séparément chaque réponse puis le contenu enregistré après relecture. Valider uniquement si tous les critères sont satisfaits.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-607.md.

Empreinte BugHunter b627dccc705e538380a469d1f3d5e142ad052347715171ea93a98fcf8745eb64

## Branches
> **Correctif léger** (décision humaine du 2026-12-24, `/correctif`) : ni Sonar, ni mutation, ni e2e, ni revue par agent.

- `api-mail` (pushed) : fix/hpf-task-607-bug-synthese-ia-reste-vide-pour-un — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-607-bug-synthese-ia-reste-vide-pour-un

## Develop log

Conventions lues : `conventions/csharp.md` (titres, puis entrées citées), `Api/Mail/CLAUDE.md` — entrées appliquées : premisse-de-test-integration, integration-simule-la-couche-affirmee, boite-de-test-partagee (boîtes 6071 et 6072), mutation-restauree-sans-date, S138.

**Cause** — `EmailSummaryService.ExtractContent` : dès que `HasMedicalDocuments` était vrai, seul le texte des documents codés était rendu, même vide. La fiche COURRIER d'un courrier de patient, sans code LOINC ni texte, masquait donc le corps du message : succès vide, sans demande au modèle.

**Correctif** — le texte des documents ne l'emporte que s'il existe ; sinon, le corps du message est résumé, avec la même demande au modèle que pour un message ordinaire (type « document »). La priorité d'un document qui a du texte est inchangée. Aucun champ, statut ni code modifié.

**Consommateurs** de `GET …/emails/summary/{uid}` (réponse de même forme ; `markdownSummary` n'est plus vide à tort) :
- client-angular, détail du message (`features/mail/components/mail-summary`) : zone vide à la place du corps → résumé — inchangé
- client-angular, encart des nouveaux messages (`ui/mail-summary`) : carte sans texte → résumé — inchangé
- client-mobile, `mail-summary` (détail du message, résumé des non-lus du jour) : carte sans texte → résumé — inchangé
- client-blazor, `MailSummaryComponent.razor`, `TimelineDocumentGroup.razor` : synthèse sans texte → résumé — inchangé
- api-mcp : n'appelle pas la route
- `contract_impact.py check` : aucun impact pour les trois consommateurs suivis.

**Tests**, vus rouges sur le code d'avant, verts après :
- Intégration (règle 1b), `MailSummaryPatientLetterEndToEndTests` : courrier déposé dans Dovecot, analysé en une fois par `enrich/sync`, synthèse lue par la vraie route. `…_SummarizesItsText_AndKeepsTheSummary` : rouge (attendu le résumé, reçu ""). `…WithoutText_ReturnsNoSummary_AndNeverAsksTheModel` (cas limite) : vert avant, rouge par mutation M1. L'échec de la route (503, 404) reste prouvé par `MailSummaryOutageEndToEndTests` (task-605).
- Unitaires, `EmailSummaryServiceCoverageTests` : 4 cas sans texte de document, rouges avant ; priorité du document conservée.
- Preuve BugHunter reprise telle quelle (`BugHunterSyntheseCourrierPatientTests`) : rouge avant, verte après.
- Mutations : M1, garde « rien à résumer » retirée → 5 rouges sur les trois suites ; M2, type du document gardé quand c'est le corps qui est résumé → 2 rouges unitaires.
- `MailSummaryHost` : montage de la synthèse sorti de `MailSummaryOutageEndToEndTests`, partagé par les deux suites.

**Parcours e2e** : aucun à créer ni à monter de version. Le geste du médecin ne change pas.

**Reste connu** : une synthèse vide déjà en cache reste servie jusqu'à son expiration. `HasMedicalDocuments` vaut vrai ou faux selon l'ordre d'arrivée d'un même courrier de patient ; non corrigé ici.

**Suite complète** (a6e8d62e) — domain 389, infrastructure 766, application 5 043, api 1 553, integration 1 736 (+17 ignorés), 0 échec. Premier passage d'intégration : 8 rouges dans `MailboxPrefillIntegrationTests`, `53300: too many clients already`, sans lien avec le correctif ; verts seuls, puis au rejeu complet. Mesuré pendant le rejeu : le PostgreSQL de `PostgreSqlFixture` monte à 99 connexions sur 100 ; celui de `UseCaseFixture`, qui sert les tests de cette task, à 205 sur 400. Non corrigé ici.

Serena : non utilisé (correctif localisé par lecture directe), repli git grep.

**Prévention (règle d'or)** — `conventions/csharp.md`, entrée `source-prioritaire-vide-ne-masque-pas-la-suivante`.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/443 (→ `develop`, label `awaiting-human-merge`, commit a6e8d62e)

## Timings

*(généré par `tools/timing/report.sh --task task-607 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /correctif | ok | 38 min 51 s | 11 (55 s) | 2 (24 min 39 s) | — | api-mail 11B/2T |
| /contre-analyse | ok | 2 min 51 s | — | — | — | développer, mineur, occasionnel |
| **Total cycle** | | **41 min 43 s** | **11 (55 s)** | **2 (24 min 39 s)** | **0 (0.0 s)** | |

## Merged

Mergée le 2026-12-24 13:27 (`/merge task-607 --i-tested`).

- `api-mail` : PR #443, squash 67267b037ba956eeb95ff009a06d1eee19dd71d7 sur `develop` ; CI verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51583929234
- Nuit e2e du 2026-12-24 : verte. Branche de la task supprimée (distante et locale). Aucune branche staging.
