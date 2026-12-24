# task-606 — [BUG] Transférer une pièce jointe pendant une coupure conseille de la retirer

**Repos**: api-mail, client-angular
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-eb32522085bd0490 (P2)
**Contre-analyse**: élargie — 2026-12-24 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin
### Imaginez la situation

Vous transférez à un confrère un message reçu avec un compte rendu en pièce jointe. La messagerie se coupe juste au moment de l'envoi.

### Le problème

L'écran vous dit : « Une pièce jointe reprise d'un message n'a pas pu être relue : rien n'est parti. Retirez-la, ou rouvrez le message d'origine, puis renvoyez. » La pièce est pourtant intacte, il suffit de réessayer.

### Le risque pour vous

Vous pourriez retirer le compte rendu et envoyer le message sans lui.

### Le comportement attendu

L'écran dit que la messagerie ne répond pas, que rien n'est parti et que votre pièce est gardée. Vous réessayez.

## Périmètre du correctif
api-mail : la lecture d'une pièce par référence garde le statut de son échec. client-angular : l'envoi en échec dit que la messagerie ne répond pas (aujourd'hui, tout 503 y donne « Erreur lors de l'envoi du message »). client-mobile affiche déjà le détail du serveur : aucun changement.

## Contre-analyse (2026-12-24)

- **Q1, déclencheur : occasionnel** (la fiche disait « théorique »). La pièce par référence n'est pas propre à « Annuler et remplacer » : weda2 (`mail-compose.component.ts:2160`) et client-mobile (`mail-compose.component.ts:1926`, `patient-document-picker.component.ts:64`) l'envoient à **chaque transfert** avec pièce jointe et à chaque document patient joint. Il faut en plus que ses octets ne soient pas en base et que la session se coupe pendant la lecture. Une messagerie déjà injoignable à la connexion rend bien `Unavailable`.
- **Q2, écran** : weda2 affiche le détail d'un 400 (`problem-details.utils.ts`, `sendErrorMessage`), donc « Retirez-la, ou rouvrez le message d'origine ». client-mobile affiche lui aussi le détail du serveur. **Avec le seul correctif d'api-mail**, weda2 passerait à « Erreur lors de l'envoi du message » : `sendErrorMessage` ne lit le détail que d'un 400 ou d'un 409. Même oubli que task-605, d'où client-angular dans les dépôts.
- **Q3, voisins de même cause** : le `catch (Exception)` de `ImapService.GetAttachmentStreamAsync` rend toute coupure en `Error`. Il sert les cinq envois (`sendmail`, `cancel-and-replace`, brouillon, conversation, envoi mis de côté) et le téléchargement d'une pièce, qui rend un 500 au lieu d'un 503. Autre statut perdu au même endroit : une session PSC expirée (`Unauthorized`) devient aussi « Retirez-la ».
- **Q4, chemin sensible** : l'envoi. Le refus a lieu **avant** tout appel SMTP : `MAIL_SERVER_UNAVAILABLE` reste distinct de `MAIL_DELIVERY_UNCERTAIN`, et réessayer ne peut pas envoyer deux fois. Une annulation (`OperationCanceledException`) doit remonter telle quelle (règle 12). Rendre un 401 pour la session expirée demande de vérifier la réaction des clients à l'envoi.
- **Q5, test fourni** : il appelle le contrôleur directement, avec dépôt, IMAP et SMTP simulés. C'est une preuve, pas le test de non-régression : écrire un test d'intégration (règle 1b) sur un transfert.
- **Issue** : mineur × occasionnel → task. **Verdict : élargie.**

## Titre
[BUG] Transférer une pièce jointe pendant une coupure conseille de la retirer

## Sévérité
MINOR — Fréquence : occasionnel (contre-analyse du 2026-12-24).
Écran : vérifié dans le code de weda2 et de client-mobile, le conseil de retirer la pièce s'affiche.

## Fonctionnalité concernée
Envoi d'un message avec une pièce reprise d'un autre message : transfert, document patient joint, brouillon, annuler et remplacer (api-mail, client-angular)

## Description du problème
Dans « Envoyés », le médecin reprend une pièce du message à remplacer. La pièce est annoncée par la messagerie, ses octets sont absents du cache et la liaison se coupe pendant leur lecture.

La réponse 400 VALIDATION_FAILED conseille de retirer la pièce ou de rouvrir l’original. Le réessai réussit dans le montage sans aucune modification de la pièce.

## Impact utilisateur et métier
Rien n'est parti et la pièce est intacte, mais l'écran conseille de la retirer. Un médecin qui suit ce conseil transfère le message sans son document.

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
- Coupure pendant la relecture d'une pièce : 503 `MAIL_SERVER_UNAVAILABLE`, détail sans conseil de retrait, aucun appel SMTP. Après rétablissement, le même envoi réussit avec la pièce intacte.
- Pièce réellement absente du message d'origine : 400 `VALIDATION_FAILED`, texte inchangé.
- Coupure pendant le téléchargement d'une pièce : 503 `MAIL_SERVER_UNAVAILABLE`.
- weda2, envoi en échec sur ce 503 : l'écran dit que la messagerie ne répond pas et que rien n'est parti ; la rédaction et ses pièces sont gardées.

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
- `ImapService.GetAttachmentStreamAsync` : laisser remonter l'annulation, puis rendre `MailServerOutage.Unreachable` quand `MailServerOutage.IsUnreachable(ex)`, avant le `catch` générique. `OutgoingMailService` traite déjà `Unavailable` en 503.
- weda2, `sendErrorMessage` : traiter `isMailServerUnavailable`.
- Session expirée (`Unauthorized`) : hors périmètre, à trancher à part après lecture de la réaction des clients à un 401 sur l'envoi.

## Recette après correction
L’équipe vérifie d’abord le refus pour le nom absent. Elle compare ensuite les deux réponses et contrôle que seule la coupure donne une indisponibilité. Elle lit le détail de la coupure pour exclure le conseil de retrait. Avant la reprise, elle vérifie que la référence est conservée sans contenu, que le verrou est libre et qu’aucun envoi ni marquage n’a été demandé. Après la reprise, elle contrôle le succès, la pièce intacte, les deux compteurs à un et le verrou libre. Un éventuel contrôle visuel est consigné séparément si le parcours est disponible.

## Traçabilité
Finding BH-eb32522085bd0490, investigation fc3f57bf2bc349bdacd848f94073cfc4, unité 0bc98d88a48983bc30de72e93d2aa0b0d8dbb8df758006186dca280de8122c85, détection 2026-12-24.
Versions {"api-mail": "7047686868f29136097d94c79ce1f6eed249e89e", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/fc3f57bf2bc349bdacd848f94073cfc4.json, state/proofs/4d8d75dea1fe4109bb7605d2ab2fe054.json.

## Objectif
Une coupure de la messagerie pendant la relecture d'une pièce jointe se dit comme une panne passagère, dans la réponse d'api-mail (503 `MAIL_SERVER_UNAVAILABLE`) et à l'écran de weda2. Une pièce réellement absente reste refusée en 400.

## Definition of Done
- [x] Test d'intégration d'un transfert avec pièce par référence : session coupée pendant la lecture → 503 `MAIL_SERVER_UNAVAILABLE`, rien n'est envoyé, puis succès avec la pièce une fois la session rétablie ; vu rouge (règle 1b)
- [x] Test d'intégration : pièce absente du message d'origine → 400, texte inchangé
- [x] Test d'intégration : téléchargement d'une pièce pendant la coupure → 503, vu rouge
- [x] Tests unitaires de `ImapService.GetAttachmentStreamAsync` : coupure → `Unavailable`, annulation propagée, autre erreur → `Error`
- [x] weda2 : specs de `sendErrorMessage` et de la rédaction sur le 503, vues rouges ; rédaction et pièces gardées
- [x] Builds et suites complètes verts (api-mail, mss-lib)
- [x] Prévention consignée dans `conventions/`

## Manual Test Plan
**Sur l'application (contre-analyse)** :
1. Dans weda2, transférer un message reçu avec une pièce jointe jamais ouverte.
2. Arrêter le serveur de messagerie de dev, puis envoyer : l'écran dit que la messagerie ne répond pas et que rien n'est parti. Il ne conseille pas de retirer la pièce, qui reste dans la rédaction.
3. Redémarrer le serveur, renvoyer : le message part avec sa pièce.

**Preuve d'origine de BugHunter** :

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

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-597-un-deplacement-groupe-compte-comme (task-597 en archived-) → develop @69147b08.

- `api-mail` (pushed) : fix/hpf-task-606-bug-transferer-une-piece-jointe-pendant — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-606-bug-transferer-une-piece-jointe-pendant
- `client-angular` (pushed, TFS) : fix/hpf-task-606-bug-transferer-une-piece-jointe-pendant — depuis feature/nova-mss-weda-integration

## Develop log

**Commits** (branche `fix/hpf-task-606-bug-transferer-une-piece-jointe-pendant`)
- `api-mail` : `617c39c1` correctif et tests, `d890c4a5` scénario e2e, puis ajustement du texte du scénario.
- `client-angular` : `18f3c79e` correctif et specs, `ca348ca7` et `aaa56649` scénario e2e.

**Cause** : le `catch (Exception)` de `ImapService.GetAttachmentStreamAsync` rendait `Error` sur une session coupée ;
`OutgoingMailService` en faisait le 400 « Retirez-la ». Il rend maintenant `Unavailable` (`ReadFailure`), donc le 503
`MAIL_SERVER_UNAVAILABLE`, avec un détail qui dit que rien n'est parti. L'annulation n'est plus rattrapée. Le jumeau
`GetAttachmentAsync` (atteint par aucune route) est corrigé de même. weda2 : `sendErrorMessage` dit que rien n'est
parti et que le message est conservé (rédaction et bulle du mode Conversation).

**Preuves rouges (règle 1b)**, sur le code d'avant
- Preuve BugHunter (`BugHunterRemplacementPieceJointeTests`) : 503 attendu, 400 reçu.
- Intégration, 5 rouges sur 11 : téléchargement 500 au lieu de 503 ; transfert 400 au lieu de 503 sur les quatre voies
  (direct, brouillon, confirmation, remplacement). Le témoin « pièce absente » (400) était vert, et le reste.
- Unitaires application : 6 rouges. Specs weda2 : 5 rouges sur 163.
- E2E-DETAIL-010 : rouge avec la branche retirée de `sendErrorMessage` (« Erreur lors de l'envoi du message »), vert
  4 fois sur 4 ensuite.

**Suites complètes**
- api-mail : 9 488 réussis, 0 échec, 19 ignorés. Le premier lancement a été tué par la limite de 30 min de l'outil ;
  l'intégration a été rejouée en trois lots complémentaires (1 168 + 318 + 271 tests, 15 min au lieu de 32). Les 3 tests listés mais non
  joués sont `Explicit`. **Vert non marqué** : le texte de `e2e/scenarios.yml` a changé après la suite.
- client-angular : build et tests verts sur `aaa56649`, vert marqué.

**Contrat** (`contract_impact.py check`) : `api-mcp` aucun impact ; `client-mobile` aucun impact ; `client-angular` aucun impact.

**Écrans des routes modifiées** : les téléchargements passent de 500 à 503. Ce sont des requêtes en `blob` : l'intercepteur
de weda2 n'y lit pas le code et notifie toujours. Le mobile affiche le détail du serveur à l'envoi, inchangé.

**Passe qualité** : relue sur les quatre angles de `/simplify` par l'agent lui-même, sans les quatre sous-agents (environ
30 lignes de production) ; aucun nettoyage à appliquer.

Serena : indisponible (une recherche, résultat inexploitable), repli git grep
frontend-design : appliqué (message d'erreur d'envoi de la rédaction et de la bulle du mode Conversation)

**À savoir au merge**
- E2E-DETAIL-010 est `non-applicable` sur le mobile, qui affiche déjà l'explication du serveur : choix de la forge.
- Le ZIP des pièces saute encore, sans le dire, une pièce illisible une fois l'envoi commencé (défaut antérieur, hors périmètre).
- D'autres `catch` rendent encore `Error(… ex.Message)` dans `ImapFolderService`, `ImapService` (brouillons, Envoyés) et
  `MdnService` : même famille, hors périmètre.

**Prévention** : `conventions/csharp.md` (Panne de messagerie, 4e occurrence), `conventions/angular.md`
(`panne-jamais-rendue-comme-vide`, 5e), `conventions/e2e.md` (trou du filet, et `taille-annoncee-estimee`).

### Reprise 1

- **B1** corrigé : « Messages prêts à partir » lit le code `MAIL_SERVER_UNAVAILABLE` avant sa table par statut et dit que la
  messagerie ne répond pas, que le message n'est pas parti et reste prêt. « Tout envoyer » s'arrête toujours sur ce 503.
  Specs vues rouges (2 sur 36, envoi unitaire et « Tout envoyer ») ; `PSC_PROXY_UNAVAILABLE` garde son texte.
- **S1** corrigé : la lecture d'une pièce laisse passer les refus que la connexion ne convertit pas
  (`ImapConnectionService.IsPropagated`, réutilisé). Vus rouges : 2 tests unitaires et 2 tests d'intégration
  (`AForwardWhosePartReadIsRefusedByTheOperator_…`, `DownloadingTheArchive_WhenTheOperatorRefusesTheSession_…`). Effet
  associé : l'archive ZIP rend 503 sur un refus de la session, au lieu d'une archive sans ses pièces.
- **S2** : écrans qui lisent l'échec d'un envoi sur weda2 : rédaction, bulle du mode Conversation, « Messages prêts à partir ».
  Prévention complétée dans `conventions/angular.md` (chercher aussi les tables de messages par statut).
- **Suites complètes** : api-mail 9 492 réussis, 0 échec, 19 ignorés (intégration en trois lots complémentaires) sur `850470d7` ; client-angular vert sur `20a6a340`. Verts marqués pour les deux.

Serena : non utilisé pour la reprise (appelants listés par le relecteur), git grep
frontend-design : appliqué (message d'échec de « Messages prêts à partir »)

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer`. Serena : utilisé (3 recherches de références sur api-mail), `git grep` pour les clients.
Contrat : `api-mcp`, `client-mobile` et `client-angular` sans impact.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Relecture coupée → 503, rien ne part, puis le même envoi réussit (4 voies) | `SendPathsEndToEndTests.AForwardWhosePartReadIsCut_Is503_…` | oui, 400 reçu |
| Pièce absente → 400, texte inchangé | `AForwardOfAPartTheOriginalDoesNotCarry_Is400_…` | témoin, vert avant et après |
| Téléchargement coupé → 503, puis pièce servie | `MailExportOutageEndToEndTests.DownloadingOneAttachment_…` | oui, 500 reçu |
| Message de la rédaction weda2 | E2E-DETAIL-010 | oui, par mutation |
| Message de « Messages prêts à partir » weda2 | aucun | manquante (B1) |

#### À corriger par la reprise
- **B1 (bloquant)** : `mss-pending-sends.component.ts` (`CONFIRM_ERROR_BY_STATUS`, `confirmErrorText`) affiche « Le service
  d'authentification est momentanément indisponible » sur tout 503. La confirmation d'un envoi mis de côté rend désormais
  503 `MAIL_SERVER_UNAVAILABLE` quand la relecture d'une pièce est coupée. Lire le code avant le statut, garder l'arrêt de
  « Tout envoyer », spec vue rouge pour l'envoi unitaire et « Tout envoyer » ; `PSC_PROXY_UNAVAILABLE` garde son texte.
- **S1** : `ImapService.GetAttachment(Stream)Async` rattrape encore `UnavailableException` (jeton refusé, proxy PSC muet) et
  en fait un `Error`, donc le même conseil de retirer une pièce intacte. La laisser remonter, test vu rouge.
- **S2** : compléter les écrans de la route de confirmation au `## Develop log`, et la prévention : chercher aussi les tables
  de messages par statut.

#### Arbitrage humain
- **A1** : `client-mobile` a le même défaut que B1 dans `pending-emails.page.ts` (`describeSendRefusal`). Le dépôt n'est pas
  dans les `**Repos**` de la task. Recommandation : une task séparée, courte.

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

Relecteur : agent `reviewer`. Serena : utilisé (3 recherches de références sur api-mail), `git grep` pour les clients.
`approved at` : api-mail `850470d7`, client-angular `20a6a340`. B1, S1 et S2 corrigés, aucune récidive, aucun bloquant.
Contrat : `api-mcp`, `client-mobile` et `client-angular` sans impact.

| Comportement ajouté par la reprise | Test | Preuve rouge |
|---|---|---|
| Refus typé pendant la relecture → 503 `MAIL_SERVER_AUTH_REFUSED`, rien ne part | `SendPathsEndToEndTests.AForwardWhosePartReadIsRefusedByTheOperator_…` | oui |
| Archive ZIP, session refusée → 503 | `MailExportOutageEndToEndTests.DownloadingTheArchive_WhenTheOperatorRefusesTheSession_…` | oui |
| Texte de « Messages prêts à partir » | specs du composant | oui, 2 sur 36 |

Suggestions non bloquantes, non traitées :
- **S3** : « Messages prêts à partir » affiche encore le texte de l'authentification sur `MAIL_SERVER_AUTH_REFUSED`. Le conseil
  (réessayer, le message reste prêt) est juste.
- **S4** : la trace de l'archive ZIP est émise avant la lecture des pièces (`MailController.cs:1028`), défaut antérieur.
- **S5** : une coupure réseau pendant l'archive ZIP saute la pièce et rend un 200 incomplet (défaut antérieur). S4 et S5
  tiennent dans une task courte.

#### Arbitrage humain
- **A1** (maintenu) : `client-mobile` a le même défaut que B1 dans `pending-emails.page.ts`. Recommandation : task séparée.

### Passage 3 (validation finale) — APPROVED

- Aucun commit de code depuis l'approbation du passage 2. Build + tests : vert de `/sonar` réutilisé (api-mail `850470d7`),
  vert de `/develop` réutilisé (client-angular `20a6a340`). DOD complète, E2E vert, contrat sans impact.
- `develop` fusionné dans api-mail sans conflit (`48083209`, apporte la PR 443). Rejoué sur la fusion : build, suites unitaires
  (7 757 verts) et 66 tests d'intégration (envoi, export, synthèse). La suite d'intégration complète n'y a pas été rejouée.
- Arbitrage humain ouvert : A1, reporté dans les PR.

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Services/Implementation/ImapConnectionService.cs`, `src/Application/Services/Implementation/ImapService.cs`, `src/Application/Services/Implementation/OutgoingMailService.cs`.

## Timings

*(généré par `tools/timing/report.sh --task task-606 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 56 s | — | — | — | — |
| /correctif | skipped | 1 min 18 s | — | — | — | hors conditions : envoi de messages |
| /contre-analyse | ok | 53 s | — | — | — | élargie, mineur, occasionnel |
| /develop | ok | 22 min 56 s | 7 (5 min 43 s) | 29 (1 h 38 min) | — | api-mail 4B/24T, client-angular 3B/5T, reprise 1 |
| /review-code | ok | 1 min 33 s | — | — | — | — |
| /sonar | ok | 37 min 37 s | 2 (3 min 30 s) | 14 (1 h 20 min) | 4 (2 min 31 s) | 1 itération(s), api-mail 2B/14T, gate OK ; analyse rejouée, couverture d'intégration absente du premier passage |
| /lint-angular | ok | 1 min 39 s | — | — | — | 0 erreur, aucune correction |
| /mutation | skipped | 20 min 12 s | — | — | — | mutation ×1 (20 min 02 s), outillage en échec (borne de durée, aucun résultat) |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 4 min 12 s | — | — | — | e2e ×2 (3 min 49 s), socle + E2E-DETAIL-010, parité verte |
| /review | ok | 6 min 26 s | 1 (38 s) | 5 (4 min 54 s) | — | api-mail 1B/5T |
| /merge | ok | 4 min 48 s | — | — | — | — |
| **Total cycle** | | **1 h 42 min** | **10 (9 min 52 s)** | **48 (3 h 04 min)** | **4 (2 min 31 s)** | |

Autres commandes mesurées : lint ×1 (1 min 03 s)

## Sonar log

Analyse d'`api-mail` @ `850470d7` (branche de la task), code nouveau seulement. 0 correction, 0 commit.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 99,0 % (218 lignes) | 100 % (73 lignes) | +1,0 pt |
| Nouvelles issues (bugs / vulnérabilités / smells) | 0 / 0 / 0 | 0 / 0 / 0 | = |
| Bugs (projet) | 11 | 11 | = |
| Vulnérabilités (projet) | 4 | 4 | = |
| Security hotspots à revoir | 0 | 0 | = |
| Code smells (projet) | 9 | 9 | = |
| Coverage projet | 97,5 % | 97,5 % | = |
| Duplication | 0,2 % | 0,2 % | = |
| Ratings (fiabilité / sécurité / maintenabilité) | C / D / A | C / D / A | = |

- Suite complète en Release avec couverture : 9 492 verts, 0 rouge, 19 ignorés.
- **Analyse jouée deux fois** : la première a publié une couverture projet fausse (85,6 %). Les tests d'intégration,
  lancés par lots sur la DLL, ne trouvaient pas le collecteur de couverture. La seconde contient les 7 rapports attendus
  et remplace la première sur le serveur.
- Phase 2 (dette existante : 11 bugs, 4 vulnérabilités, 9 smells) non traitée : aucune n'est sur le code de la task.

## Lint log

- `client-angular` : lint du module MSS (`tag:scope:mss`, sans cache) vert, **0 erreur**, contre la base
  `origin/feature/nova-mss-weda-integration`. Aucune correction, donc aucun commit : le marqueur vert de `20a6a340` tient.
- Fichiers de la task : 26 avertissements, tous sur des lignes antérieures à la task, laissés (dette existante) ;
  0 sur les lignes ajoutées. Les quatre fichiers `.spec.ts` sont ignorés par la configuration ESLint du dépôt.
- Joué pendant l'analyse Sonar d'`api-mail` (dépôts indépendants), pas après elle.
- `client-mobile` : skipped — non touché par la task.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 49 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 46 s |

- Code joué : api-mail `850470d7`, client-angular `20a6a340`, client-mobile `647253e7` (`develop`).
- Phases : mobile — montage 130 s, suite 40 s, parité 0,4 s, démontage 2 s ; angular — suite 93 s, parité 0,7 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes dans le périmètre : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres vérifiés après coup, aucun conteneur e2e résiduel)

Socle + 1 scénario créé : E2E-DETAIL-010

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-010 | 1 | headless | Un transfert refusé par une messagerie injoignable ne fait pas retirer la pièce jointe, et repart | ✅ | — |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/444 [awaiting-human-merge]
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12880 [awaiting-human-merge], à merger après api-mail

## Merged

Mergée le 2026-12-24 par `/merge 606 --i-tested`.

- `api-mail` : PR #444, squash `973be106`. CI `develop` verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51616052771
- `client-angular` : PR 12880, squash `f9d14b31` dans `feature/nova-mss-weda-integration`.
- Nuit e2e du 2026-12-24 verte (antérieure à ce merge).
- PR api-mail mergée avec un commit de retard sur `develop` (`1a364ad7`, task-603, tests seuls, aucun fichier commun).
- Branches supprimées à distance et en local. Aucune branche staging.
- Reste ouvert : A1 (`client-mobile`, `pending-emails.page.ts`), et les suggestions S3 à S5 de la revue.
