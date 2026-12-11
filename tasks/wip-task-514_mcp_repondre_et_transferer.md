# todo-task-514 — Serveur MCP messagerie : préparer une réponse, préparer un transfert

**Repos**: api-mcp
**Couloir**: forge-2
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§§ 3.2, 4). Besoins B2
> (répondre à un confrère) et B4 (transférer).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/ReplyTools.cs`,
> `Tools/Views/ReplyViews.cs`, `Integration/ReplyToolsTests.cs`, `Infrastructure/Stubs.Reply.cs`.
>
> **Indépendante de task-513** : ces outils ne font que **créer un brouillon**. L'envoi est celui de `send_draft`
> (task-513), ou celui du médecin dans l'application. Tant que task-513 n'est pas livrée, le brouillon s'envoie
> depuis l'application.

## Objectif

« Réponds au Dr X que je le vois mardi » ou « transfère ce compte rendu au secrétariat » : l'assistant prépare un
brouillon de réponse ou de transfert correctement construit (destinataires, « RE: » / « TR: », références du fil,
citation, pièces jointes d'origine pour un transfert). Le médecin n'a plus qu'à relire et envoyer.

## Décision humaine (2026-12-11, au `/develop`)

> **Citation : tout le texte du message en v1.** task-488 (texte propre seulement) n'est pas livrée, et son découpage
> (`ConversationQuoteSplitter`) n'a aucune route accessible à api-mcp. Décision de l'humain : la citation reprend tout le
> texte du message d'origine, comme les applications aujourd'hui ; aucune seconde règle de découpage dans api-mcp. La
> ligne de DoD « la citation … ne reprend que son propre texte » est **reportée à task-488**, qui liste désormais
> api-mcp et branchera l'outil sur sa route `reply-quote`.

## Règles métier

1. **`reply_to_message(mailbox, folder, uid, mode, body, includeQuote = true)`**, `mode` = `reply` ou `replyAll` :
   - **destinataires** : `reply` → l'expéditeur (ou son `Reply-To`) ; `replyAll` → en plus les destinataires et les
     copies du message, **sans** la boîte elle-même ;
   - **objet** : « RE: » + l'objet d'origine, sans doubler un « RE: » existant ;
   - **fil** : `InReplyTo` = Message-ID d'origine, `References` = références d'origine + son Message-ID ;
   - **citation** : seul le texte **du message d'origine**, jamais l'historique qu'il cite lui-même (règle de
     task-488), précédé de « Le {date}, {expéditeur} a écrit : ».
2. **`forward_message(mailbox, folder, uid, to[], body)`** :
   - **objet** : « TR: » + l'objet d'origine ;
   - un bloc d'en-tête du message transféré (de, date, objet, à) suivi de son texte ;
   - **les pièces jointes d'origine** sont jointes **par référence** (dossier, `uid`, occurrence), sans passer par
     l'assistant ;
   - 20 destinataires au plus.
3. **Les deux outils ne font que créer un brouillon** : ils rendent `draftId`, le récapitulatif (destinataires,
   objet, pièces jointes) et `undo` (`delete_draft`). Rien ne part.
4. **Pas de patient** : une réponse ou un transfert vers une adresse patient MSSanté est refusé (A6). La réponse à un
   message venu d'un patient est refusée, avec un message qui renvoie à l'application.
5. **Lire l'original** pour construire la citation passe par la route de contenu de l'assistant : la lecture est
   tracée `MailContentViewedByAssistant`, et le message reste non lu (RG-E026-06).
6. **Le contenu cité reste une donnée** : rien de ce qu'il contient n'est interprété. La description de l'outil
   rappelle `UntrustedContent`.
7. **Annotations** : non `ReadOnly`, non `Destructive`, non `OpenWorld`. Niveau « lecture et écriture » exigé.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `reply_to_message` en `reply` : le brouillon envoyé à api-mail simulé
      porte l'expéditeur d'origine, « RE: objet », `InReplyTo`, `References` et la citation. Vu rouge (règle 1b)
      *(règle 1)*
- [ ] Test d'intégration en `replyAll` : destinataires et copies d'origine, **sans** l'adresse de la boîte ;
      « RE: RE: » jamais produit *(règle 1)*
- [x] ~~Test d'intégration : la citation d'un message qui cite lui-même un historique ne reprend que son propre texte
      *(règle 1, task-488)*~~ — **reportée à task-488** (décision humaine du 2026-12-11)
- [ ] Test d'intégration de bout en bout de `forward_message` : « TR: objet », bloc d'en-tête, et chaque pièce
      jointe d'origine référencée (dossier, `uid`, occurrence) dans le brouillon, sans son contenu. Vu rouge *(règle 2)*
- [ ] Test d'intégration : aucun appel d'envoi n'est fait par l'un ou l'autre outil (journaux du WireMock)
      *(règle 3)*
- [ ] Test d'intégration : réponse à un message de patient, ou transfert vers une adresse patient → refusé, aucun
      brouillon créé *(règle 4)*
- [ ] Test d'intégration : en niveau `read`, les deux outils rendent `write_not_granted` *(règle 7)*
- [ ] Tests unitaires : préfixes d'objet (RE/TR, casse, doublons), calcul des destinataires de `replyAll`,
      construction des références, format de la citation
- [ ] Aucun contenu de message dans les journaux d'api-mcp
- [ ] README d'api-mcp : les deux outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test avec
un message reçu d'une adresse de test, si possible avec une pièce jointe.

1. « Réponds à ce message : je le vois mardi » : un brouillon « RE: … » apparaît dans « Brouillons » de
   l'application, adressé à l'expéditeur, avec la citation. Il n'est pas parti.
2. « Réponds à tous » sur un message à plusieurs destinataires : tous y sont, sauf votre propre boîte.
3. « Transfère ce message à {adresse de test} » : brouillon « TR: … » avec la pièce jointe d'origine.
4. Envoyer depuis l'application (ou par `send_draft` si task-513 est livrée) : le destinataire reçoit le fil
   correctement rattaché.
5. Dans l'application, le message d'origine est resté non lu.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville — échanges MSSanté entre professionnels
- **Vague Ségur** : hors Ségur — canal d'accès ; l'envoi reste celui d'api-mail
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — réponse et transfert vers un patient exclus (A6)
- **Authentification PS** : PSC / e-CPS ; l'envoi éventuel garde l'exigence d'api-mail
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14
- **Interop CI-SIS** : MSSanté. Les pièces jointes transférées (CDA, IHE_XDM) sont reprises telles quelles, par
  référence, sans être relues ni modifiées par l'assistant
- **Tracé PGSSI-S** : lecture de l'original `MailContentViewedByAssistant`, brouillon `DraftSave`, au nom de la
  personne, via l'assistant IA (task-508) ; `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS ; le texte cité transite par l'éditeur du client IA, comme
  toute lecture (arbitrage DPO / RSSI de l'EPIC)
- **AIPD / impact RGPD** : à mettre à jour avec task-508

## Notes techniques (orientations pour /develop, non contractuelles)

- Vérifier que `SaveDraftDto.Attachments` accepte des pièces **par référence** (`SourceFolderPath`, `SourceUid`,
  `SourceOccurrence`), et que l'envoi d'un brouillon les résout. Sinon, écrire `questions/task-514.md` : il faudrait
  une évolution d'api-mail, hors du dépôt de la task.
- `SaveDraftDto` ne porte pas `ForwardedMessageId` : l'original ne sera pas marqué « transféré » à l'envoi d'un
  brouillon. C'est acceptable en v1. Le noter dans le Develop log comme écart avec l'application, à proposer en task.
- Le Message-ID et les références d'origine se lisent dans les en-têtes (`GetHeadersAsync`) ; le texte par la route
  de contenu de l'assistant.

## Branches
- `api-mcp` (pushed) : feat/task-514-mcp-repondre-et-transferer — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-514-mcp-repondre-et-transferer

## Timings

*(généré par `tools/timing/report.sh --task task-514 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 33 s | — | — | — | — |
| **Total cycle** | | **33 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
