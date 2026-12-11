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
| /develop | ok | 24 min 26 s | 2 (30 s) | 2 (2 min 13 s) | — | api-mcp 2B/2T |
| /review-code | ok | 2 min 23 s | — | — | — | — |
| /e2e | skipped | 0.1 s | — | — | — | aucune voie touchée (api-mcp) |
| /review | ok | 28 s | — | — | — | — |
| /tech-writer | ok | 1 min 48 s | — | — | — | — |
| **Total cycle** | | **29 min 40 s** | **2 (30 s)** | **2 (2 min 13 s)** | **0 (0.0 s)** | |

## Develop log

**Repo** : api-mcp — `feat/task-514-mcp-repondre-et-transferer`, commits `a1abd31` (feature) et `ad2c097` (passe qualité), poussés.

### Ce qui est livré
- `Tools/ReplyTools.cs` : `reply_to_message` (reply / replyAll, Reply-To lu, boîte exclue, « RE: » jamais doublé,
  `InReplyTo` et `References`, citation « Le {date}, {expéditeur} a écrit : » + lignes « > », `includeQuote`) et
  `forward_message` (« TR: », bloc d'en-tête, texte d'origine, pièces jointes par référence avec rang par nom,
  1 à 20 destinataires). Les deux n'écrivent qu'un brouillon (`POST api/v1/mail/drafts`) et rendent `draftId`, le
  récapitulatif, `sent: false` et `undo` (`delete_draft`). Annotations : ni ReadOnly, ni Destructive, ni OpenWorld.
- Refus `patient_recipient` (nouveau code, `ToolErrors`) : réponse à un message de patient, destinataire patient, avant
  toute lecture du contenu et tout brouillon. Règle partagée `Tools/PatientAddress.cs` (aussi lue par `DirectoryTools`).
- Contrats : `ApiSaveDraft`, `ApiDraftAttachment`, `ApiDraftResult`, `ApiMailHeader.ReplyTo` / `References` ;
  `ApiMailClient.SaveDraftAsync` et `GetHeaderAsync` (en-tête d'un message ou 404, repris par `read_message` et
  `get_thread`).
- README (deux outils « livré », précisions), `ServerInstructions`.
- Plan de contrôle : `contract_impact.py` (RECORD_TO_DTO des trois contrats, `MCP_POST_CONSTANTS = ('Drafts',)`), banc
  `test_mcp_impact.py` (SaveDraftDto, DraftResultDto, DraftController ; test de surface gardé par `skipTest`).

### Décision humaine (2026-12-11)
Citation entière en v1 ; « texte propre seulement » reporté à task-488 (api-mcp ajouté à ses Repos). Voir l'encadré.

### Vérification du contrat d'api-mail (Notes techniques)
`AttachmentDto.SourceFolderPath / SourceUid / SourceOccurrence` existent, et `OutgoingMailService` résout ces références à
l'envoi (400 si une référence est introuvable : aucune pièce perdue). Pas de `questions/`. **Écart assumé** :
`SaveDraftDto` ne porte pas `ForwardedMessageId`, l'original n'est pas marqué « transféré » à l'envoi du brouillon
(à proposer en task).

### Tests et preuves rouges (règle 1b)
- `Integration/ReplyToolsTests.cs` (11 cas, vraie pile HTTP MCP, api-mail simulé par WireMock, corps du brouillon lu dans
  la requête reçue) et `Unit/ReplyDraftTests.cs` (préfixes, destinataires, références, citation, HTML, adresse patient).
- Rouges avant le code : ne compilaient pas (outils, `ReplyDraft`, `PatientRecipient` absents).
- Mutations, chacune rouge sur le test visé, puis restaurée :
  M1 « RE: » doublé → `ReplyAll…NeverDoublesRe` ; M2 Message-ID absent des References → `Reply_SavesADraftToTheSender…` ;
  M3 boîte gardée → `ReplyAll…` ; M4 Reply-To ignoré → `GoesToTheReplyToAddress…` ; M5 PJ non reprises → `ForwardMessage_SavesADraft…` ;
  M6 expéditeur patient accepté → `ToAMessageFromAPatient…` ; M7 transfert patient accepté → `ToAPatientAddress…` ;
  M8 citation toujours lue → `WithoutQuote_DoesNotRead…` ; M9 outil ReadOnly → `OnAReadOnlyMailbox…` et `AreWriteTools…` ;
  M10 « TR: » absent et M12 rang toujours 0 → `ForwardMessage_SavesADraft…` ; M11 `InReplyTo` absent → `Reply_SavesADraftToTheSender…`.
- Outil de contrat : `test_surface_covers_the_reply_and_forward_draft` rouge sans `MCP_POST_CONSTANTS` (route absente) et
  en erreur sans `ApiDraftAttachment` dans RECORD_TO_DTO.
- Journaux : aucun texte d'origine dans les journaux d'api-mcp ni dans la réponse à l'assistant (assertions des tests).

### Suites
- api-mcp : build vert, **604/604** après la passe qualité ; vert marqué `ad2c0978`.
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular). Tests de l'outil : OK.

### Passe qualité (/simplify)
Appliqué : règle « adresse patient » partagée (`PatientAddress`), `ToolViews.Format` réutilisé, `ReplyDraft.Quote` utilisé en
production, `ApiMailClient.GetHeaderAsync` (trois copies retirées), local `forwarded`, `Distinct` en boucle (convention :
pas d'effet de bord dans un prédicat LINQ). Écartés : échappement HTML maison gardé (`WebUtility` encode les accents) ;
`TooComplexNotice` comparé comme valeur (changer `MessageText` sort du périmètre) ; garde « patient » centrale et
`DraftRecipients` partagés laissés à task-513 (création de brouillon) ; copies de chaînes non critiques ; stubs de tests.

Serena : non utilisé (api-mcp hors périmètre Serena, grep).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mcp `ad2c097` ; plan de contrôle `Tools/contracts` (commit `ac3f632`).
- Relecteur : agent `reviewer` (Opus 5.5), indépendant.
- Contrats (4c) : `contract_impact.py check` → api-mcp : aucun impact ; client-mobile : aucun impact ; client-angular : aucun impact.
- E2E (4b) : aucun parcours médecin d'un client touché, pas de scénario au catalogue requis.
- Règle 1b : chaque comportement a son test d'intégration (corps du brouillon lu dans la requête reçue par api-mail
  simulé) et sa preuve rouge (M1 à M12, voir le Develop log).
- Serena : non utilisé (api-mcp hors périmètre de Serena), repli git grep (5 recherches).

#### Suggestions (non bloquantes, portées dans la PR)
1. `undo` désigne `delete_draft`, livré par task-513 (en cours) : avant lui, l'annulation répond « outil inconnu ».
   **Arbitrage humain au merge** : merger après task-513 (recommandé), ou accepter l'écart.
2. Un texte d'origine de plus de 100 000 caractères est coupé (« […] ») sans que la vue le dise (`quoteIncluded` reste
   vrai) : ajouter `quoteTruncated` et une phrase dans `notice`.
3. `reply` à son propre message envoyé (ou Reply-To = la boîte seule) échoue avec « pas d'expéditeur » ; les
   applications répondent alors aux destinataires d'origine.
4. Une pièce jointe sans nom serait reprise avec un nom vide, que l'envoi refuse : l'écarter ou refuser le transfert.
5. Variante non testée de bout en bout : patient en Reply-To ou en Cc d'un « répondre à tous » (même code de refus).
6. Conflits probables au merge avec task-513 (ApiMailClient, ApiMailContracts, RECORD_TO_DTO).

## E2E log

**E2E : skipped** — aucune voie touchée : la task ne touche qu'api-mcp (ni api-mail, ni dtos-mss, ni client-mobile, ni
client-angular). Aucun parcours médecin d'un client n'est modifié ; le filet de la règle 1b est celui des tests
d'intégration d'api-mcp (vraie pile HTTP MCP).

### Validation finale — APPROVED

- build + tests : vert de /develop réutilisé (api-mcp `ad2c0978`, 604/604).
- Aucun commit depuis l'approbation (`ad2c097`) : rien de neuf à relire. `develop` déjà inclus dans la branche.
- DoD : 10/10 (la ligne « texte propre seulement » reportée à task-488 par décision humaine du 2026-12-11).
- E2E : skipped, aucune voie touchée. Sonar : skipped, api-mail non touché.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/11 — label `awaiting-human-merge`.
  Arbitrage au merge : merger **après** task-513 (`delete_draft`).

## Merged

- **Date** : 2026-12-11 (`/merge` déclenché par l'humain, après task-513)
- Synchronisation avant merge : `origin/develop` (task-513, #13) fusionné dans la branche (`de68047`). Contrat
  `ApiSaveDraft` et refus d'un patient repris de task-513 (`DraftRules.IsPatientAddress`, code unifié
  `patient_recipient_refused` ; `PatientAddress` et `patient_recipient` retirés) ; pièces jointes par référence
  sérialisées dans `ApiSaveDraft.Attachments`. Build vert, 668/668 tests ; `contract_impact.py check` : aucun impact.
- `api-mcp` : PR [#11](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/11) squash-mergée → `c115e9d` sur `develop` ; label `awaiting-human-merge` retiré ; branche `feat/task-514-…` supprimée (distante et locale)
- CI `develop` : aucun workflow GitHub Actions sur api-mcp (aucun run à vérifier)
- Staging : aucune branche `forge/staging-*`
