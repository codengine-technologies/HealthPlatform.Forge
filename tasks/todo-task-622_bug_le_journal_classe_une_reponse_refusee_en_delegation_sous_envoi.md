# task-622 — [BUG] Le journal classe une réponse refusée en délégation sous « Envoi »

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-6316b46038680654 (P2)
**Contre-analyse**: registre — 2026-12-27 (mineur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous répondez à un confrère dans une boîte que vous venez d’ajouter par délégation. Votre prénom et votre nom sont momentanément indisponibles.

### Le problème

L’envoi est refusé. Le journal reçoit cette tentative comme un nouveau message.

### Le risque pour vous

Vous pourriez croire que la tentative manque si vous recherchez uniquement les réponses.

### Le comportement attendu

Le refus doit rester effectif et la tentative doit être signalée une seule fois comme une réponse en échec.

### Comment vérifier la correction

1. Demandez à l’équipe de test de préparer une boîte déléguée fictive en ligne, sans nom ni prénom disponibles, avec deux messages d’un même fil.
2. En mode Conversation, sélectionnez la ligne de ce fil.
3. Décochez « Inclure le message d'origine », écrivez « Test » et tentez l’envoi.
4. Demandez à l’équipe de test de vérifier le refus et la catégorie transmise au journal.

### Niveau de preuve

Lors de l’essai initial, le journal a reçu un seul échec, classé comme un nouvel envoi. Aucun courrier n’est parti. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-6316b46038680654).

## Contre-analyse (2026-12-27)

Relecture par Claude de la fiche BugHunter (`agents/contre-analyse.md`), sur `origin/develop` d'api-mail `5251ebb8` (le défaut est toujours
présent ; la preuve date de `26ee39a2`).

- **Q1 — Déclencheur.** Il faut réunir trois conditions : un délégataire, une boîte qu'il vient de rattacher (dès que son nom a été lu une
  fois, il est enregistré sur le rattachement et sert de secours, `PersonNameResolver.cs:71-91`), et le service du nom en panne à chaque requête
  depuis l'ouverture jusqu'à la réponse. Comptage sur la base de dev : 0 rattachement sans nom sur 8, dont 3 délégataires ; 1 seul refus de ce
  type au journal, le 30 octobre, jour où task-416 a corrigé l'adresse de ce service, et aucun depuis. L'autre refus tracé au même
  endroit (expéditeur différent de la boîte ouverte) : 0. La fiche disait « occasionnel » : **fréquence corrigée, rare**.
- **Q2 — Effet à l'écran.** Vérifié dans le code de weda2, non exécuté. Le médecin est bien averti que sa réponse n'est pas partie (bulle en erreur,
  `mail-conversation.component.ts:654-657`). Dans le journal, la tentative est présente, en erreur, au bon nom, avec son objet et son motif ; seul son
  type dit « Envoi » au lieu de « Réponse » (`audit.model.ts:140,155`). Elle manque seulement si l'on filtre sur « Réponse ». Le mobile n'a pas de journal.
- **Q3 — Voisins de même cause.** Un : `PatientOppositionGuard.cs:128` écrit aussi le type « Envoi » en dur quand une réponse part vers un patient opposé
  après acquittement. 0 cas dans le journal de dev. Les autres issues d'un envoi passent par `AuditTypeOf`.
- **Q4 — Chemin sensible.** Trace d'audit (règle 14) : l'auteur est juste et rien ne manque ; seul le type change. Pas de contrat ni de migration.
- **Q5 — Test fourni.** Il assemble les services sur des doubles : c'est une preuve, pas le test de non-régression. Un correctif compléterait
  `OnBehalfSendEndToEndTests.ADelegateWithoutAPscName_Is400ProblemJson_AndNothingLeaves` par le cas d'une réponse.

**Gravité** : mineur. **Fréquence** : rare. **Issue de la matrice** : registre. **Verdict** : registre. Correctif conseillé s'il est repris :
`AuditTypeOf(mailDto)` à la place de `AuditActionType.MailSend` dans `SmtpService.cs:89`, et la même règle dans `PatientOppositionGuard.cs:128`.

## Titre
[BUG] Le journal classe une réponse refusée en délégation sous « Envoi »

## Sévérité
MINOR — Fréquence : occasionnel — lors d’un premier rattachement par délégation, une indisponibilité passagère du service qui fournit le nom peut persister jusqu’à la réponse. Le rattachement ne dispose alors d’aucun nom mémorisé pour prendre le relais.
Écran : non vérifié.
Les essais fournis montrent une seule trace de réponse refusée transmise au journal en mémoire, avec le bon motif mais le type MailSend. Aucune connexion SMTP n’a été demandée. Si cette trace est conservée telle quelle, une recherche limitée aux réponses pourrait l’omettre. Aucune perte de trace ni erreur d’auteur démontrée. Gravité mineure.

## Fonctionnalité concernée
Répondre en conversation depuis une boîte ajoutée par délégation et retrouver la tentative dans le journal d’audit. (api-mail)

## Description du problème
Dans une boîte déléguée ouverte en ligne, répondre depuis la conversation alors que le prénom et le nom du délégataire sont indisponibles et qu’aucun nom mémorisé ne prend le relais.

La tentative de réponse est transmise au journal avec le type MailSend et le statut d’échec, comme le nouveau message témoin.

## Impact utilisateur et métier
Fréquence : occasionnel — lors d’un premier rattachement par délégation, une indisponibilité passagère du service qui fournit le nom peut persister jusqu’à la réponse. Le rattachement ne dispose alors d’aucun nom mémorisé pour prendre le relais.
Écran : non vérifié.
Les essais fournis montrent une seule trace de réponse refusée transmise au journal en mémoire, avec le bon motif mais le type MailSend. Aucune connexion SMTP n’a été demandée. Si cette trace est conservée telle quelle, une recherche limitée aux réponses pourrait l’omettre. Aucune perte de trace ni erreur d’auteur démontrée. Gravité mineure.

## Prérequis de reproduction
L’équipe de test prépare une boîte fictive nouvellement rattachée par saisie, avec accès accepté, rôle de délégataire et mode en ligne. Elle maintient le prénom et le nom indisponibles dès la première ouverture, sans valeurs mémorisées. Dans la boîte de réception (INBOX), préparer deux messages déjà lus du même correspondant fictif, le second répondant au premier, d’objet « Essai » puis « RE: Essai ». Prévoir une signature par défaut, un transport simulé et une collecte en mémoire distincte par tentative. L’équipe contrôle les traces à leur émission.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la boîte déléguée, passer en mode Conversation et sélectionner la ligne du fil « Essai » de deux messages.
2. Dans la vue chat, garder le correspondant du fil, décocher « Inclure le message d'origine », saisir « Test » et tenter l’envoi.
3. Demander à l’équipe de test de relever le motif du refus, le nombre de traces transmises et, pour chacune, l’objet, la boîte, le destinataire, le statut et le type.
4. Dans les mêmes conditions, tenter un nouveau message sans fil, d’objet « Essai » et de texte « Test », au même correspondant. Faire comparer les deux tentatives séparément.

## Résultat observé
La tentative de réponse est transmise au journal avec le type MailSend et le statut d’échec, comme le nouveau message témoin.

## Résultat attendu
Le refus reste effectif. La tentative doit apparaître une seule fois parmi les réponses en erreur et être absente des nouveaux envois en erreur.

## Critères d'acceptation
Pour chaque refus, une seule trace en échec avec DELEGATE_IDENTITY_UNAVAILABLE, la boîte déléguée et le correspondant prévu. Pour « RE: Essai », le message préparé répond au dernier message sans le citer, avec une trace MailReply et zéro MailSend. Pour « Essai » sans référence au fil, une trace MailSend et zéro MailReply. Sur les deux refus, aucune demande de connexion SMTP, de mise en attente, d’archivage ou d’enregistrement de réponse envoyée.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTraceReponseDelegueeTests.LaReponseRefuseeFauteDeNomDuDelegataireGardeSonTypeDansLeJournal dans tests/mss.mail.api.tests/BugHunterTraceReponseDelegueeTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTraceReponseDelegueeTests.cs b/tests/mss.mail.api.tests/BugHunterTraceReponseDelegueeTests.cs
new file mode 100644
index 00000000..8a30b140
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTraceReponseDelegueeTests.cs
@@ -0,0 +1,224 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.AspNetCore.Mvc;
+using MimeKit;
+using mss.mail.application.Session;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Options;
+using mss.mail.api.Controllers.V1;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Options;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public class BugHunterTraceReponseDelegueeTests
+{
+    [Fact]
+    public async Task LaReponseRefuseeFauteDeNomDuDelegataireGardeSonTypeDansLeJournal()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const string boite = "delegation@exemple.test";
+        const string origine = "fil@exemple.test";
+        var correspondant = new MailAddressDto { Address = "dr.exemple@exemple.test" };
+        var contexte = new UserContextInfo
+        {
+            Email = boite,
+            MailboxRole = MailboxRole.Delegate,
+            IsOnlineMode = true
+        };
+        var mode = Substitute.For<IConnectionModeService>();
+        mode.IsOnlineMode.Returns(contexte.IsOnlineMode);
+        var signatures = Substitute.For<IMailSignatureRepository>();
+        signatures.GetDefaultAsync(ct).Returns(new MailSignature
+        {
+            Name = MailboxPrefillService.SignatureName,
+            HtmlContent = $"<p>Exemple TEST<br>{boite}</p>",
+            IsDefault = true
+        });
+        var fil = Substitute.For<IConversationRepository>();
+        var recu = new ConversationMail(origine, "INBOX", 1, "Essai", correspondant, null, null,
+            DateTime.UnixEpoch, true, null, null, false, false, true, "Test", null,
+            [new MailAddressDto { Address = boite }], [], []);
+        var premier = recu with { MessageId = "debut@exemple.test", Body = "Début" };
+        var dernier = recu with
+        {
+            Uid = 2, SentDate = DateTime.UnixEpoch.AddMinutes(1), Subject = "RE: Essai",
+            InReplyTo = $"<{premier.MessageId}>", References = $"<{premier.MessageId}>", Body = "Suite"
+        };
+        fil.GetThreadAsync(origine, ct).Returns(new[] { premier, dernier });
+        fil.GetUnreadReportsAsync(Arg.Any<int>(), ct).Returns([]);
+        fil.GetRepliesAsync(Arg.Any<IReadOnlyCollection<string>>(), ct).Returns([]);
+        fil.GetReportsAsync(Arg.Any<IReadOnlyCollection<string>>(), ct).Returns([]);
+        fil.GetUnsyncedReplyCopiesAsync(Arg.Any<IReadOnlyCollection<string>>(), ct)
+            .Returns(Array.Empty<MailLocation>());
+
+        var journal = new Journal();
+        var connexions = Substitute.For<ISmtpConnectionFactory>();
+        var controle = Substitute.For<IPatientOppositionGuard>();
+        MailDto? prepare = null;
+        controle.EnsureSendAllowedAsync(Arg.Do<MailDto>(m => prepare = m), ct).Returns(Task.CompletedTask);
+        var auteur = new OnBehalfSenderResolver(contexte, Substitute.For<IAnnuaireSanteService>(),
+            NullLogger<OnBehalfSenderResolver>.Instance);
+        var smtp = new SmtpService(NullLogger<SmtpService>.Instance, connexions, Options.Create(new MailOptions()),
+            signatures, Substitute.For<IUserSettingsRepository>(), contexte, journal,
+            Substitute.For<IMssanteHeaderService>(), controle, auteur);
+        var imap = Substitute.For<IImapService>();
+        var archives = Substitute.For<ISentArchiveDispatcher>();
+        var suivi = Substitute.For<IMailReplyRecorder>();
+        var attente = Substitute.For<IPendingActionService>();
+        var envoi = new OutgoingMailService(smtp, imap, Substitute.For<IMailCancellationService>(),
+            archives, contexte, Substitute.For<IIheXdmEnvelopeService>(),
+            NullLogger<OutgoingMailService>.Instance, suivi);
+        var conversation = new ConversationService(fil, imap, Substitute.For<IMailExportService>(),
+            Substitute.For<IEmailFlagService>(), signatures, envoi, attente,
+            mode, contexte, NullLogger<ConversationService>.Instance);
+        var api = new ConversationController(conversation, NullLogger<ConversationController>.Instance);
+
+        Assert.True(mode.IsOnlineMode);
+        Assert.Equal(MailboxRole.Delegate, contexte.MailboxRole);
+        Assert.Null(contexte.PersonFirstName);
+        Assert.Null(contexte.PersonLastName);
+
+        var lecture = await api.GetAsync(origine, ct);
+        var page = Assert.IsType<OkObjectResult>(lecture.Result);
+        var echange = Assert.IsType<MailConversationDto>(page.Value);
+        Assert.Equal(2, echange.TotalCount);
+        Assert.Equal(origine, echange.LastMessageId);
+        var destinataire = Assert.Single(echange.ReplyRecipients);
+        Assert.Equal(correspondant.Address, destinataire.Address);
+        Assert.Empty(journal.Actes);
+
+        // Même fil avec une identité disponible et un transport en mémoire.
+        var nominal = await RepondreAvecNomAsync(boite, origine, destinataire, fil, signatures, mode, ct);
+        var succes = Assert.IsType<OkObjectResult>(nominal.Resultat);
+        var bilan = Assert.IsType<ConversationReplyResultDto>(succes.Value);
+        Assert.False(bilan.Queued);
+        var transmis = Assert.Single(nominal.Messages);
+        Assert.Equal(origine, transmis.InReplyTo);
+        Assert.Equal("Exemple Test", transmis.Sender?.Name);
+        var acte = Assert.Single(nominal.Traces.Actes);
+        Assert.True(acte.Trace.Success);
+        Assert.Equal(AuditActionType.MailReply, acte.Type);
+
+        // Témoin sans fil, même boîte et même refus.
+        var nouveau = new MailDto
+        {
+            From = new MailAddressDto { Address = boite }, To = [correspondant],
+            Subject = "Essai", Content = new MailContentDto { Body = "Test" }
+        };
+        Assert.True(string.IsNullOrWhiteSpace(nouveau.InReplyTo));
+        var refus = await Assert.ThrowsAsync<OnBehalfSendRefusedException>(() => envoi.SendAsync(nouveau, ct));
+        Assert.Equal(OnBehalfSendRefusedException.IdentityUnavailableCode, refus.ErrorCode);
+        var temoin = Assert.Single(journal.Actes);
+        Assert.False(temoin.Trace.Success);
+        Assert.Equal(AuditActionType.MailSend, temoin.Type);
+        Assert.Equal(refus.ErrorCode, temoin.Trace.ErrorMessage);
+        Assert.Equal(nouveau.Subject, temoin.Trace.Subject);
+        Assert.Equal(boite, temoin.Trace.FromAddress);
+        Assert.Equal(correspondant.Address, temoin.Trace.ToAddresses);
+        journal.Actes.Clear();
+        prepare = null;
+
+        var demande = new ConversationReplyRequestDto
+        {
+            Text = "Test", Recipients = [correspondant], IncludeOriginal = false
+        };
+        Assert.Empty(journal.Actes);
+        Assert.False(demande.IncludeOriginal);
+        var rejet = await Assert.ThrowsAsync<OnBehalfSendRefusedException>(() => api.ReplyAsync(origine, demande, ct));
+        Assert.Equal(OnBehalfSendRefusedException.IdentityUnavailableCode, rejet.ErrorCode);
+        Assert.NotNull(prepare);
+        Assert.Equal(boite, prepare.From.Address);
+        Assert.Equal($"<{origine}>", prepare.InReplyTo);
+        await connexions.DidNotReceiveWithAnyArgs().AcquireSessionClientAsync(default!, ct);
+        Assert.Equal($"<{premier.MessageId}> <{origine}>", prepare.References);
+        Assert.Equal("RE: Essai", prepare.Subject);
+        var cible = Assert.Single(prepare.To);
+        Assert.Equal(destinataire.Address, cible.Address);
+        Assert.NotNull(prepare.Content);
+        Assert.DoesNotContain("Suite", prepare.Content.Body);
+        Assert.Contains("Exemple TEST", prepare.Content.BodyHtml);
+        Assert.Empty(archives.ReceivedCalls());
+        Assert.Empty(suivi.ReceivedCalls());
+        await attente.DidNotReceiveWithAnyArgs().QueueActionAsync(default!, default!, null, null);
+        var reponse = Assert.Single(journal.Actes);
+        Assert.False(reponse.Trace.Success);
+        Assert.Equal(rejet.ErrorCode, reponse.Trace.ErrorMessage);
+        Assert.Equal(prepare.Subject, reponse.Trace.Subject);
+        Assert.Equal(boite, reponse.Trace.FromAddress);
+        Assert.Equal(cible.Address, reponse.Trace.ToAddresses);
+        Assert.Equal(AuditActionType.MailReply, reponse.Type);
+    }
+
+    private static async Task<(IActionResult Resultat, List<MimeMessage> Messages, Journal Traces)> RepondreAvecNomAsync(
+        string adresse, string id, MailAddressDto contact, IConversationRepository depot,
+        IMailSignatureRepository modeles, IConnectionModeService ligne, CancellationToken annulation)
+    {
+        var identite = new UserContextInfo
+        {
+            Email = adresse, MailboxRole = MailboxRole.Delegate, IsOnlineMode = true,
+            PersonFirstName = "Exemple", PersonLastName = "Test"
+        };
+        var transport = new TransportEnMemoire();
+        using var sessions = new MailClientSessionManager(NullLogger<MailClientSessionManager>.Instance);
+        using var emprunt = await sessions.AcquireSmtpSlotAsync(identite, annulation);
+        emprunt.Adopt(transport);
+        var fabrique = Substitute.For<ISmtpConnectionFactory>();
+        fabrique.AcquireSessionClientAsync(identite, annulation)
+            .Returns(Ardalis.Result.Result<SmtpSessionSlot>.Success(emprunt));
+        var traces = new Journal();
+        var signataire = new OnBehalfSenderResolver(identite, Substitute.For<IAnnuaireSanteService>(),
+            NullLogger<OnBehalfSenderResolver>.Instance);
+        var service = new SmtpService(NullLogger<SmtpService>.Instance, fabrique,
+            Options.Create(new MailOptions { MessageIdDomain = "exemple.test" }),
+            modeles, Substitute.For<IUserSettingsRepository>(), identite, traces,
+            Substitute.For<IMssanteHeaderService>(), Substitute.For<IPatientOppositionGuard>(), signataire);
+        var lectureBoite = Substitute.For<IImapService>();
+        var archivage = Substitute.For<ISentArchiveDispatcher>();
+        archivage.Dispatch(Arg.Any<MimeMessage>(), identite).Returns(true);
+        var sortie = new OutgoingMailService(service, lectureBoite, Substitute.For<IMailCancellationService>(),
+            archivage, identite, Substitute.For<IIheXdmEnvelopeService>(), NullLogger<OutgoingMailService>.Instance);
+        var discussion = new ConversationService(depot, lectureBoite, Substitute.For<IMailExportService>(),
+            Substitute.For<IEmailFlagService>(), modeles, sortie, Substitute.For<IPendingActionService>(),
+            ligne, identite, NullLogger<ConversationService>.Instance);
+        var route = new ConversationController(discussion, NullLogger<ConversationController>.Instance);
+        var resultat = await route.ReplyAsync(id, new ConversationReplyRequestDto
+        {
+            Text = "Test", Recipients = [contact], IncludeOriginal = false
+        }, annulation);
+
+        return (resultat, transport.Messages, traces);
+    }
+
+    private sealed class TransportEnMemoire : MailKit.Net.Smtp.SmtpClient
+    {
+        public List<MimeMessage> Messages { get; } = [];
+
+        public override Task<string> SendAsync(
+            FormatOptions options, MimeMessage message, MailboxAddress sender,
+            IEnumerable<MailboxAddress> recipients, CancellationToken cancellationToken = default,
+            MailKit.ITransferProgress? progress = null)
+        {
+            Messages.Add(message);
+            return Task.FromResult("2.0.0 OK");
+        }
+    }
+
+    private sealed class Journal : IAuditService
+    {
+        public List<(AuditActionType Type, MssAuditTrace Trace)> Actes { get; } = [];
+
+        public void Trace(AuditActionType actionType, Action<MssAuditTrace> configure)
+        {
+            var trace = new MssAuditTrace();
+            configure(trace);
+            Actes.Add((actionType, trace));
+        }
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTraceReponseDelegueeTests.LaReponseRefuseeFauteDeNomDuDelegataireGardeSonTypeDansLeJournal`

Avant correction, deux échecs attendus et observés sur 26ee39a265e5c231afb58163e9e0ce629115050e. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: MailReply
Actual:   MailSend ».

## Analyse technique
MailboxQualification.cs:54 associe la saisie au rôle Delegate. UserContextEnricherMiddleware.cs:489-501 résout le nom avant le préremplissage. PersonNameResolver.cs:71-84 se replie sur le rattachement. MailboxPrefillService.cs:87-91,216-220 peut fournir une signature sans renseigner les noms du contexte. La panne est une hypothèse. Le test part du contexte sans nom et fournit directement une signature fictive équivalente. ConversationController.ReplyAsync transmet la demande à ConversationService.ReplyCheckedAsync (ConversationService.cs:141-174). ConversationReplyComposer.cs:71-84 conserve InReplyTo même sans citation. OutgoingMailService.cs:71-90 appelle SmtpService. OnBehalfSender.cs:127-150 refuse l’envoi. SmtpService.cs:84-99 transmet MailSend avant toute connexion. Le double de IAuditService.Trace recueille le type et les données de l’appel. Les deux sorties fournies au commit 229d86c661bf50fcd59490f50f394a4045422a98 concernent le montage initial à un message. La version renforcée vérifie la lecture de deux messages par GetAsync, la réponse au dernier et un témoin avec identité connue et transport en mémoire. Seule sa compilation a été vérifiée ici. Le rattachement, HTTP, les écrans, la persistance et la recherche restent hors essai. AuditService.cs:93 reprend le type et PostgresAuditReader.cs:243-253 filtre par égalité, ce qui fonde le risque de recherche incomplète.

Contrat vérifié dans Dans api-mail, src/Api/Controllers/V1/ConversationController.cs:25,56-70 déclare MailReply pour la réponse. src/Api/Audit/AuditAttributes.cs:154-162 confie la trace au service. src/Application/Services/Implementation/SmtpService.cs:141-148,241-246 distingue les réponses par InReplyTo, y compris en échec de transmission. tests/mss.mail.application.tests/Services/Smtp/SmtpServiceBranchCoverageTests.cs:123-135 vérifie ce cas. Dans e2e/scenarios.yml, E2E-CONV-003 (2171-2178) et E2E-QUOTE-003 (2266-2273) décrivent la sélection du fil et la réponse sans citation. E2E-AUDIT-001 (1661-1668) décrit la consultation par le titulaire et le filtre par personne. Invariant — Une réponse à un message reste une réponse dans le journal, même si le nom du délégataire manque et que l’envoi est refusé. Un nouveau message refusé reste un envoi.

## Pistes de correction
Appliquer au refus en délégation la même distinction entre réponse et nouveau message que dans les autres issues de l’envoi. Préserver le motif et l’arrêt avant transmission.

## Recette après correction
Faire contrôler les deux refus séparément au point de transmission au journal selon les critères ci-dessus. Sur une copie indépendante du même fil, fournir le nom et le prénom du délégataire et faire accepter la réponse par le transport simulé. Vérifier une seule transmission liée au dernier message, aucune attente et une seule trace MailReply en succès. Vérifier aussi avec le cas existant de SmtpServiceBranchCoverageTests qu’un échec de transmission d’une réponse conserve une unique trace MailReply en échec.

## Traçabilité
Finding BH-6316b46038680654, investigation e4b7699a11c74aeba34f83df0a2a43ac, unité 1a91b57770fe0a1e215433ee753b54f1506b1959e95d72b150847506fdf47c69, détection 2026-12-26.
Versions {"api-mail": "26ee39a265e5c231afb58163e9e0ce629115050e", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/e4b7699a11c74aeba34f83df0a2a43ac.json, state/proofs/72e1286d53a04dc482bbe6c88dc421e7.json.

## Objectif
Le refus reste effectif. La tentative doit apparaître une seule fois parmi les réponses en erreur et être absente des nouveaux envois en erreur.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTraceReponseDelegueeTests.LaReponseRefuseeFauteDeNomDuDelegataireGardeSonTypeDansLeJournal, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.BugHunterTraceReponseDelegueeTests.LaReponseRefuseeFauteDeNomDuDelegataireGardeSonTypeDansLeJournal"

L’équipe de test prépare une boîte fictive nouvellement rattachée par saisie, avec accès accepté, rôle de délégataire et mode en ligne. Elle maintient le prénom et le nom indisponibles dès la première ouverture, sans valeurs mémorisées. Dans la boîte de réception (INBOX), préparer deux messages déjà lus du même correspondant fictif, le second répondant au premier, d’objet « Essai » puis « RE: Essai ». Prévoir une signature par défaut, un transport simulé et une collecte en mémoire distincte par tentative. L’équipe contrôle les traces à leur émission.

1. Dans la boîte déléguée, passer en mode Conversation et sélectionner la ligne du fil « Essai » de deux messages.
2. Dans la vue chat, garder le correspondant du fil, décocher « Inclure le message d'origine », saisir « Test » et tenter l’envoi.
3. Demander à l’équipe de test de relever le motif du refus, le nombre de traces transmises et, pour chacune, l’objet, la boîte, le destinataire, le statut et le type.
4. Dans les mêmes conditions, tenter un nouveau message sans fil, d’objet « Essai » et de texte « Test », au même correspondant. Faire comparer les deux tentatives séparément.

Faire contrôler les deux refus séparément au point de transmission au journal selon les critères ci-dessus. Sur une copie indépendante du même fil, fournir le nom et le prénom du délégataire et faire accepter la réponse par le transport simulé. Vérifier une seule transmission liée au dernier message, aucune attente et une seule trace MailReply en succès. Vérifier aussi avec le cas existant de SmtpServiceBranchCoverageTests qu’un échec de transmission d’une réponse conserve une unique trace MailReply en échec.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-622.md.

Empreinte BugHunter 6316b460386806543de18bf1c8f6a8a305894c5ffbb9ded871dea9404ef1cb2a

## Timings

*(généré par `tools/timing/report.sh --task task-622 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /contre-analyse | ok | 2 min 41 s | — | — | — | registre, mineur, rare |
| **Total cycle** | | **2 min 41 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
