# task-606 — [BUG] « Annuler et remplacer » conseille de retirer une pièce jointe lors d’une coupure

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-eb32522085bd0490 (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous souhaitez remplacer le message fictif « Essai » dans « Envoyés » en gardant la pièce exemple.txt.

### Le problème

Le brouillon ne contient aucune pièce. L’équipe de test prépare la reprise du fichier. Quand la lecture s’interrompt, la réponse conseille de le retirer ou de rouvrir l’original.

### Le risque pour vous

Vous pourriez retirer inutilement la pièce si ce conseil vous était affiché.

### Le comportement attendu

Vous devriez pouvoir reconnaître une panne passagère et réessayer sans retirer la pièce.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer « Annuler et remplacer » et de simuler la coupure sans envoi réel.
2. Demandez-lui de lire la réponse, puis de réessayer sans changer la pièce.
3. Si ce parcours existe dans votre application de test, relevez avec elle le texte affiché.

### Niveau de preuve

Dans l’essai simulé, la réponse à la coupure conseillait le retrait. Au réessai, le service d’envoi fictif a reçu la pièce intacte. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-eb32522085bd0490).

## Titre
[BUG] « Annuler et remplacer » conseille de retirer une pièce jointe lors d’une coupure

## Sévérité
MINOR — Fréquence : théorique — le brouillon de remplacement est créé sans pièce. Seul le test fournit ici la référence à la pièce d’origine. Aucun parcours médecin identifié dans les sources disponibles ne montre une application qui la transmet lors du remplacement.
Écran : non vérifié
Lors de la coupure simulée, la réponse 400 VALIDATION_FAILED conseille de retirer la pièce ou de rouvrir l’original. Le témoin sans pièce correspondante donne aussi 400 VALIDATION_FAILED. L’identité des conseils se déduit du code. Les essais fournis ne montrent que le détail de la coupure. Aucun appel d’envoi ni de marquage avant la reprise. Au réessai, le service d’envoi fictif reçoit la pièce intacte. Si une application relayait ce conseil, le médecin pourrait retirer inutilement le fichier.

## Fonctionnalité concernée
Messages envoyés — Annuler et remplacer avec une pièce reprise du courrier original (api-mail)

## Description du problème
Dans « Envoyés », le médecin reprend une pièce du message à remplacer. La pièce est annoncée par la messagerie, ses octets sont absents du cache et la liaison se coupe pendant leur lecture.

La réponse 400 VALIDATION_FAILED conseille de retirer la pièce ou de rouvrir l’original. Le réessai réussit dans le montage sans aucune modification de la pièce.

## Impact utilisateur et métier
Fréquence : théorique — le brouillon de remplacement est créé sans pièce. Seul le test fournit ici la référence à la pièce d’origine. Aucun parcours médecin identifié dans les sources disponibles ne montre une application qui la transmet lors du remplacement.
Écran : non vérifié
Lors de la coupure simulée, la réponse 400 VALIDATION_FAILED conseille de retirer la pièce ou de rouvrir l’original. Le témoin sans pièce correspondante donne aussi 400 VALIDATION_FAILED. L’identité des conseils se déduit du code. Les essais fournis ne montrent que le détail de la coupure. Aucun appel d’envoi ni de marquage avant la reprise. Au réessai, le service d’envoi fictif reçoit la pièce intacte. Si une application relayait ce conseil, le médecin pourrait retirer inutilement le fichier.

## Prérequis de reproduction
L’équipe de test utilise uniquement des données fictives en mémoire, en mode en ligne. Le dossier connu « Envoyés » (Sent) contient le message « Essai » de numéro 7. La messagerie simulée annonce exemple.txt, dont les trois octets sont absents du cache. Le nom absent.txt ne figure pas dans le message. L’équipe prépare la coupure pendant la lecture et simule l’envoi, l’archivage et le marquage. Aucun geste dans une application n’est requis.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. L’équipe de test prépare le brouillon de remplacement de « Essai » et vérifie qu’il est lié à l’original et ne contient aucune pièce.
2. Elle ajoute au brouillon la référence à absent.txt dans Sent, numéro 7, sans contenu. Elle appelle directement l’action de remplacement et relève le statut, le code et le détail produits par le gestionnaire d’erreurs.
3. Elle remplace cette référence par celle d’exemple.txt, sans octets. Elle interrompt la lecture après l’annonce de la pièce et relève les mêmes informations. Pour les deux refus, elle contrôle le verrou et les appels d’envoi et de marquage.
4. Elle rétablit la lecture et présente le même brouillon sans modifier la pièce. Elle contrôle le résultat, les octets transmis et le nombre total d’appels.
5. Seulement si l’équipe établit qu’une application de test transmet cette référence lors du remplacement, le médecin peut relever avec elle le texte affiché et le comparer séparément à la réponse du serveur.

## Résultat observé
La réponse 400 VALIDATION_FAILED conseille de retirer la pièce ou de rouvrir l’original. Le réessai réussit dans le montage sans aucune modification de la pièce.

## Résultat attendu
Lors de la coupure, la réponse 503 MAIL_SERVER_UNAVAILABLE doit indiquer que la messagerie est temporairement indisponible, sans conseiller le retrait. Une référence réellement absente doit rester refusée en 400.

## Critères d'acceptation
Pour absent.txt, la réponse est 400 VALIDATION_FAILED et la lecture du contenu ne démarre pas. Pour exemple.txt annoncé mais interrompu en cours de lecture, la réponse est 503 MAIL_SERVER_UNAVAILABLE et son détail indique une indisponibilité temporaire sans inviter à retirer la pièce. Chaque refus libère le verrou et laisse à zéro les appels d’envoi et de marquage. Après rétablissement, le même brouillon donne un succès, avec un seul appel d’envoi contenant les trois octets initiaux et un seul appel de marquage de l’original.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterRemplacementPieceJointeTests.LaCoupurePendantLaRelectureSignaleUneIndisponibilite dans tests/mss.mail.api.tests/BugHunterRemplacementPieceJointeTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterRemplacementPieceJointeTests.cs b/tests/mss.mail.api.tests/BugHunterRemplacementPieceJointeTests.cs
new file mode 100644
index 00000000..9c1f8601
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterRemplacementPieceJointeTests.cs
@@ -0,0 +1,167 @@
+using System.Text.Json;
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using MailKit;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Logging.Abstractions;
+using MimeKit;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.tests.Controllers;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Folders;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Session;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterRemplacementPieceJointeTests
+{
+    private static Task<MimeEntity> LirePiece(bool indisponible, MimePart contenu, IOException incident, ref int compteur)
+    {
+        if (!indisponible) return Task.FromResult<MimeEntity>(contenu);
+        compteur++;
+        return Task.FromException<MimeEntity>(incident);
+    }
+
+    [Fact]
+    public async Task LaCoupurePendantLaRelectureSignaleUneIndisponibilite()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var h = new MailControllerHarness();
+        var contexte = new UserContextInfo { Email = "dr.exemple@exemple.test", IsOnlineMode = true };
+        var id = Guid.Parse("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee");
+        const string nom = "exemple.txt";
+        byte[] octets = [65, 66, 67];
+        var original = new MailDto
+        {
+            MailId = id, FolderPath = "Sent", Uid = 7, Subject = "Essai",
+            MessageId = "original@exemple.test", From = new() { Address = contexte.Email },
+            To = [new() { Address = "destinataire@exemple.test" }],
+            Attachments = [new() { FileName = nom, Size = octets.Length, ContentType = "text/plain" }]
+        };
+        h.FolderRepository.GetFolderByPathAsync("Sent").Returns(new mss.mail.Domain.Entities.MailDb.MailFolder { Path = "Sent" });
+        var garde = new FolderPathGuard(h.FolderRepository, Substitute.For<IImapFolderService>(), contexte,
+            NullLogger<FolderPathGuard>.Instance);
+        await garde.EnsureKnownAsync("Sent", ct);
+        h.MailRepository.ResolveMailIdAsync("Sent", 7, Arg.Any<CancellationToken>()).Returns(id);
+        h.MailRepository.GetMailByIdAsync(id, Arg.Any<MailBuildType>(), Arg.Any<CancellationToken>()).Returns(original);
+        h.MailRepository.GetAttachmentAsync("Sent", 7, Arg.Any<string>()).Returns((AttachmentDto?)null);
+        h.MailRepository.MarkAsCancelledAsync(id, Arg.Any<CancellationToken>()).Returns(true);
+        var annulation = new MailCancellationService(NullLogger<MailCancellationService>.Instance, h.MailRepository);
+        var brouillon = await annulation.PrepareCancelAndReplaceDraftAsync("Sent", 7, ct);
+        Assert.NotNull(brouillon);
+        Assert.Empty(brouillon.Attachments);
+        Assert.Equal(original.MessageId, brouillon.InReplyTo);
+        Assert.True(h.ConnectionMode.IsOnlineMode);
+        Assert.True(h.Controller.ModelState.IsValid);
+
+        var dossier = Substitute.For<IMailFolder>();
+        var partie = new BodyPartBasic(new ContentType("text", "plain"), "2")
+        {
+            ContentDisposition = new ContentDisposition(ContentDisposition.Attachment) { FileName = nom }
+        };
+        var resume = Substitute.For<IMessageSummary>();
+        resume.UniqueId.Returns(new UniqueId(7));
+        resume.Attachments.Returns([partie]);
+        resume.BodyParts.Returns([partie]);
+        dossier.FetchAsync(Arg.Any<IList<UniqueId>>(), Arg.Any<IFetchRequest>(), Arg.Any<CancellationToken>())
+            .Returns(Task.FromResult<IList<IMessageSummary>>([resume]));
+        using var piece = new MimePart("text", "plain")
+        {
+            FileName = nom, Content = new MimeContent(new MemoryStream(octets))
+        };
+        var coupure = new IOException("Coupure simulée");
+        var enPanne = true;
+        var interruptions = 0;
+        dossier.GetBodyPartAsync(new UniqueId(7), partie, Arg.Any<CancellationToken>())
+            .Returns(_ => LirePiece(enPanne, piece, coupure, ref interruptions));
+        using var client = Substitute.For<IImapClientWrapper>();
+        client.GetFolderAsync("Sent", Arg.Any<CancellationToken>()).Returns(dossier);
+        var connexion = Substitute.For<IImapConnectionService>();
+        connexion.ConnectInternalAsync(Arg.Any<CancellationToken>()).Returns(Result<IImapClientWrapper>.Success(client));
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        var imap = new ImapService(NullLogger<ImapService>.Instance, sessions, contexte, h.MailRepository,
+            Substitute.For<IMailMessagePublisher>(), Substitute.For<IResilientCacheService>(),
+            Substitute.For<IDistributedLockService>(), Substitute.For<IMailEnrichmentNotifier>(), h.FolderRepository,
+            connexion, Substitute.For<IIheXdmProcessingService>(), Substitute.For<IEmailBuildingService>(),
+            h.Audit, Substitute.For<IHtmlBodySanitizer>());
+        using var message = new MimeMessage();
+        h.Smtp.SendMailAsync(Arg.Any<MailDto>(), Arg.Any<CancellationToken>()).Returns(Result<MimeMessage>.Success(message));
+        var envoi = new OutgoingMailService(h.Smtp, imap, annulation, Substitute.For<ISentArchiveDispatcher>(),
+            contexte, Substitute.For<IIheXdmEnvelopeService>(), NullLogger<OutgoingMailService>.Instance);
+
+        await using var services = new ServiceCollection().AddLogging().AddProblemDetails().BuildServiceProvider();
+        var gestionnaire = new GlobalExceptionHandler(services.GetRequiredService<IProblemDetailsService>(),
+            NullLogger<GlobalExceptionHandler>.Instance);
+        async Task<(int Statut, string? Code, string? Detail)> Refus(string fichier)
+        {
+            brouillon.Attachments = [new() { FileName = fichier, SourceFolderPath = "Sent", SourceUid = 7 }];
+            var reference = Assert.Single(brouillon.Attachments);
+            Assert.Null(reference.Content);
+            Assert.Equal("Sent", reference.SourceFolderPath);
+            Assert.Equal(7u, reference.SourceUid);
+            Assert.Null(MailSendRules.CheckEnvelope(brouillon));
+            var erreur = await Record.ExceptionAsync(() =>
+                h.Controller.SendCancelAndReplaceAsync("Sent", 7, brouillon, envoi, ct));
+            Assert.NotNull(erreur);
+            var http = new DefaultHttpContext { RequestServices = services };
+            http.Request.Method = "POST";
+            http.Request.Path = "/api/v1/Mail/folders/Sent/emails/7/cancel-and-replace";
+            using var corps = new MemoryStream();
+            http.Response.Body = corps;
+            var traite = await gestionnaire.TryHandleAsync(http, erreur, ct);
+            Assert.True(traite);
+            using var json = JsonDocument.Parse(corps.ToArray());
+            var racine = json.RootElement;
+            return (http.Response.StatusCode, racine.GetProperty("code").GetString(), racine.GetProperty("detail").GetString());
+        }
+
+        // Témoin : ce nom ne figure pas dans le message.
+        var absent = await Refus("absent.txt");
+        Assert.Equal(400, absent.Statut);
+        Assert.Equal("VALIDATION_FAILED", absent.Code);
+        Assert.Equal(0, interruptions);
+        Assert.False(string.IsNullOrWhiteSpace(absent.Detail));
+        await h.MailRepository.Received().GetAttachmentAsync("Sent", 7, "absent.txt");
+        await dossier.DidNotReceive().GetBodyPartAsync(Arg.Any<UniqueId>(), Arg.Any<BodyPart>(), Arg.Any<CancellationToken>());
+        Assert.Null(sessions.GetCurrentLockHolder(contexte));
+        Assert.True(MailServerOutage.IsUnreachable(coupure));
+
+        var panne = await Refus(nom);
+        Assert.True(interruptions > 0);
+        await h.MailRepository.Received().GetAttachmentAsync("Sent", 7, nom);
+        await dossier.Received().GetBodyPartAsync(new UniqueId(7), partie, Arg.Any<CancellationToken>());
+        Assert.False(string.IsNullOrWhiteSpace(panne.Detail));
+        var memeDetail = string.Equals(absent.Detail, panne.Detail, StringComparison.Ordinal);
+        TestContext.Current.TestOutputHelper?.WriteLine($"Détails identiques pour l’absence et la coupure : {memeDetail}");
+        var aRelire = Assert.Single(brouillon.Attachments);
+        Assert.Null(aRelire.Content);
+        Assert.Equal("Sent", aRelire.SourceFolderPath);
+        Assert.Equal(7u, aRelire.SourceUid);
+        Assert.Null(sessions.GetCurrentLockHolder(contexte));
+        await h.Smtp.DidNotReceive().SendMailAsync(Arg.Any<MailDto>(), Arg.Any<CancellationToken>());
+        await h.MailRepository.DidNotReceive().MarkAsCancelledAsync(Arg.Any<Guid>(), Arg.Any<CancellationToken>());
+
+        // La même référence suffit dès le retour de la messagerie.
+        enPanne = false;
+        var reprise = await h.Controller.SendCancelAndReplaceAsync("Sent", 7, brouillon, envoi, ct);
+        Assert.IsType<OkObjectResult>(reprise);
+        await h.Smtp.Received(1).SendMailAsync(Arg.Is<MailDto>(m =>
+            m.Attachments.Count == 1 && m.Attachments[0].Content!.SequenceEqual(octets)), Arg.Any<CancellationToken>());
+        await h.MailRepository.Received(1).MarkAsCancelledAsync(id, Arg.Any<CancellationToken>());
+        await h.Smtp.Received(1).SendMailAsync(Arg.Any<MailDto>(), Arg.Any<CancellationToken>());
+        await h.MailRepository.Received(1).MarkAsCancelledAsync(Arg.Any<Guid>(), Arg.Any<CancellationToken>());
+        Assert.Null(sessions.GetCurrentLockHolder(contexte));
+
+        Assert.True(panne.Statut == 503 && panne.Code == MailUnavailabilityCodes.MailServerUnavailable,
+            $"Coupure pendant la relecture : attendu 503 MAIL_SERVER_UNAVAILABLE, obtenu {panne.Statut} {panne.Code}. {panne.Detail}");
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterRemplacementPieceJointeTests.LaCoupurePendantLaRelectureSignaleUneIndisponibilite`

Avant correction, deux échecs attendus et observés sur 7047686868f29136097d94c79ce1f6eed249e89e. Assertion relevée « Coupure pendant la relecture : attendu 503 MAIL_SERVER_UNAVAILABLE, obtenu 400 VALIDATION_FAILED. Une pièce jointe reprise d'un message n'a pas pu être relue : rien n'est parti. Retirez-la, ou rouvrez le message d'origine, puis renvoyez. ».

## Analyse technique
MailCancellationService.cs:77-104 et 141-146 prépare le brouillon sans pièce. L’équipe fournit la référence dans Refus. Le chemin correspondant à l’action de MailController.cs:1686-1725 est /api/v1/Mail/folders/Sent/emails/7/cancel-and-replace en mode en ligne. Le test appelle directement SendCancelAndReplaceAsync et fait écrire la réponse en mémoire par GlobalExceptionHandler. Il vérifie séparément le dossier avec FolderPathGuard, sans routage ni filtre HTTP. OutgoingMailService.cs:51-63 et 149-192 relit la pièce avant l’envoi. Sans contenu en cache, ImapService.cs:3677-3681 et 3734-3744 distingue le nom absent de la partie annoncée. L’exception de lecture de GetBodyPartAsync est convertie en Error aux lignes 3774-3778. Comme NotFound, ce résultat aboutit à UnreadablePart dans OutgoingMailService.cs:39-41 et 179-192. Cette branche commune explique l’identité des conseils. Les deux sorties fournies ne donnent pas le détail du témoin. Le test renforcé compare les détails à titre informatif, sans imposer leur égalité après correction. Après rétablissement, l’appel au service d’envoi précède le marquage dans MailCancellationService.cs:214-239. Le test exerce les services de lecture et de remplacement avec un dépôt, un serveur IMAP, un envoi SMTP et un archivage simulés. Le scénario de transfert dans e2e/scenarios.yml:311-317 et le remplacement sans pièce dans ReplyBannerEndToEndTests.cs:513-521 ne documentent pas ce geste dans un client.

Contrat vérifié dans Dans api-mail, src/Application/Services/Implementation/MailCancellationService.cs:141-146 et src/Application/Services/Implementation/OutgoingMailService.cs:149-192 décrivent le brouillon vide et la résolution des références fournies. src/Application/Session/DeadSessionPolicy.cs:28-38 et src/Application/Session/MailServerOutage.cs:32-46 qualifient la lecture interrompue. src/Api/ErrorHandling/GlobalExceptionHandler.cs:144-154 et docs/codes-erreur.md:173-176 et 519-522 distinguent les deux réponses. tests/mss.mail.application.tests/Services/Smtp/OutgoingMailServiceTests.cs:212-234 spécifie le refus sans envoi dans les deux cas. Invariant — Si la messagerie cesse de répondre pendant la relecture d’une pièce, l’API doit signaler une indisponibilité temporaire. Une référence introuvable relève d’une erreur de validation. Dans les deux cas, aucun envoi ni marquage de l’original.

## Pistes de correction
Conserver la distinction entre coupure de transport et pièce absente au retour de la lecture IMAP. Vérifier séparément le conseil présenté par le client pour chaque réponse.

## Recette après correction
L’équipe vérifie d’abord le refus pour le nom absent. Elle compare ensuite les deux réponses et contrôle que seule la coupure donne une indisponibilité. Elle lit le détail de la coupure pour exclure le conseil de retrait. Avant la reprise, elle vérifie que la référence est conservée sans contenu, que le verrou est libre et qu’aucun envoi ni marquage n’a été demandé. Après la reprise, elle contrôle le succès, la pièce intacte, les deux compteurs à un et le verrou libre. Un éventuel contrôle visuel est consigné séparément si le parcours est disponible.

## Traçabilité
Finding BH-eb32522085bd0490, investigation fc3f57bf2bc349bdacd848f94073cfc4, unité 0bc98d88a48983bc30de72e93d2aa0b0d8dbb8df758006186dca280de8122c85, détection 2026-12-24.
Versions {"api-mail": "7047686868f29136097d94c79ce1f6eed249e89e", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/fc3f57bf2bc349bdacd848f94073cfc4.json, state/proofs/4d8d75dea1fe4109bb7605d2ab2fe054.json.

## Objectif
Lors de la coupure, la réponse 503 MAIL_SERVER_UNAVAILABLE doit indiquer que la messagerie est temporairement indisponible, sans conseiller le retrait. Une référence réellement absente doit rester refusée en 400.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterRemplacementPieceJointeTests.LaCoupurePendantLaRelectureSignaleUneIndisponibilite, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterRemplacementPieceJointeTests.LaCoupurePendantLaRelectureSignaleUneIndisponibilite

L’équipe de test utilise uniquement des données fictives en mémoire, en mode en ligne. Le dossier connu « Envoyés » (Sent) contient le message « Essai » de numéro 7. La messagerie simulée annonce exemple.txt, dont les trois octets sont absents du cache. Le nom absent.txt ne figure pas dans le message. L’équipe prépare la coupure pendant la lecture et simule l’envoi, l’archivage et le marquage. Aucun geste dans une application n’est requis.

1. L’équipe de test prépare le brouillon de remplacement de « Essai » et vérifie qu’il est lié à l’original et ne contient aucune pièce.
2. Elle ajoute au brouillon la référence à absent.txt dans Sent, numéro 7, sans contenu. Elle appelle directement l’action de remplacement et relève le statut, le code et le détail produits par le gestionnaire d’erreurs.
3. Elle remplace cette référence par celle d’exemple.txt, sans octets. Elle interrompt la lecture après l’annonce de la pièce et relève les mêmes informations. Pour les deux refus, elle contrôle le verrou et les appels d’envoi et de marquage.
4. Elle rétablit la lecture et présente le même brouillon sans modifier la pièce. Elle contrôle le résultat, les octets transmis et le nombre total d’appels.
5. Seulement si l’équipe établit qu’une application de test transmet cette référence lors du remplacement, le médecin peut relever avec elle le texte affiché et le comparer séparément à la réponse du serveur.

L’équipe vérifie d’abord le refus pour le nom absent. Elle compare ensuite les deux réponses et contrôle que seule la coupure donne une indisponibilité. Elle lit le détail de la coupure pour exclure le conseil de retrait. Avant la reprise, elle vérifie que la référence est conservée sans contenu, que le verrou est libre et qu’aucun envoi ni marquage n’a été demandé. Après la reprise, elle contrôle le succès, la pièce intacte, les deux compteurs à un et le verrou libre. Un éventuel contrôle visuel est consigné séparément si le parcours est disponible.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-606.md.

Empreinte BugHunter eb32522085bd04907eaee54a681745d12a6caff24fbb7f7fc698b79c7f80b74a
