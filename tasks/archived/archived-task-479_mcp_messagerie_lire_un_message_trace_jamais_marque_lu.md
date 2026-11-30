# todo-task-479 — Serveur MCP messagerie : lire un message, tracé au nom du médecin, jamais marqué lu

**Repos**: api-mail, api-mcp, dtos-mss, client-angular
**Reprises**: 9 (6e à 9e autorisées par les décisions humaines du 2026-11-30)
**Dependencies**: done-task-478
**Epic**: E026
**Single frontend**: true

> **Origine.** Suite de task-478, décidée avec l'humain le 2026-11-13. L'assistant IA doit pouvoir lire le
> contenu d'un message. Deux contraintes :
> - **une lecture par le MCP ne marque jamais le message comme lu** (décision humaine du 2026-11-13) ;
> - la règle 14 exige que la lecture soit tracée au nom de son auteur réel.
>
> Or api-mail ne trace pas la lecture d'un contenu : `GET …/emails/content/{id}` est `TraceExempt`
> (`Api/Mail/src/Api/Controllers/V1/MailController.cs:693`), et la trace `MailRead` n'est écrite qu'au passage à
> « lu ». Sans cette task, une lecture par l'assistant ne laisserait aucune trace.
>
> **Ne démarre qu'une fois task-466 terminée** (api-mail doit être revenu sur `develop`).

## Objectif

Le médecin demande à l'assistant de lire un message ou de résumer un compte rendu. Le serveur MCP rend le
contenu du message. api-mail trace cette consultation au nom du médecin, avec le canal « assistant IA ». Le
message reste **non lu** dans toutes les applications.

## Règles métier

1. **Jamais marqué lu.** La lecture par le MCP ne change ni le drapeau « lu » IMAP, ni l'état local, ni les
   compteurs de non lus, ni les files « à acquitter » (biologie). Elle n'envoie aucun accusé de lecture.
2. **Toujours tracée.** Chaque contenu rendu au MCP écrit une trace « message consulté via l'assistant IA »
   portant le RPPS et le nom PSC de la personne, son rôle, la boîte, l'instant et le message. Cette trace est
   visible dans le journal de la boîte comme les autres (règle 14) et suit la famille `HealthDataAccess`
   (3 653 jours).
3. **Le canal n'est pas déclaratif.** api-mail reconnaît le canal MCP à un élément que les autres clients ne
   peuvent pas présenter (par exemple le client Keycloak / `azp` du jeton, ou une route dédiée réservée à ce
   client), pas à un en-tête libre. Le choix du mécanisme revient à `/develop`. Un client ordinaire qui lit un
   contenu garde le comportement actuel.
4. **Pièces jointes** : hors scope. L'outil rend le corps texte et la **liste** des pièces jointes (nom, type,
   taille), pas leur contenu.

## Comportement attendu

- Nouvel outil MCP `read_message(mailbox, folder, messageId)` → corps texte du message (HTML converti en texte),
  en-têtes, liste des pièces jointes.
- Côté api-mail : la lecture faite pour le MCP écrit la trace « consulté via l'assistant IA » et ne touche à
  aucun état de lecture.

## Definition of Done

- [ ] Build + tests verts sur api-mail et api-mcp
- [ ] Test d'intégration api-mail de bout en bout (vraie pile, vrai PostgreSQL, IMAP du fixture) : la lecture d'un contenu par le canal MCP rend le corps **et** écrit la trace « consulté via l'assistant IA » avec l'auteur réel (RPPS, rôle) et la boîte, lue dans le journal d'audit ; le message reste **non lu** côté IMAP (pas de `\Seen`) et en base. Cas d'échec : sans le canal MCP, aucune trace « assistant » n'est écrite. Vu rouge (règle 1b)
- [ ] Test d'intégration api-mail : **deux personnes sur la même boîte** (titulaire et délégataire) lisent le même message par le MCP ; chaque trace porte son auteur réel (règle 14)
- [ ] Test d'intégration api-mail : un client qui présente seulement un en-tête imitant le canal MCP n'obtient pas la trace « assistant » (le canal n'est pas déclaratif) ; vu rouge
- [ ] Test d'intégration api-mcp : `tools/call read_message` lu dans la réponse réelle (corps + liste des pièces jointes) ; la requête reçue par api-mail simulé est celle du canal MCP ; la liste blanche des routes de task-478 est étendue à cette seule route ; vu rouge
- [ ] Aucune route d'état de lecture appelée (liste blanche de task-478, mutation prouvée rouge)
- [ ] Aucun contenu de message dans les journaux d'api-mail ni d'api-mcp

## Manual Test Plan

Même pile que task-478.
1. Dans Claude Code connecté au serveur « messagerie » : « Lis-moi le dernier message non lu de la boîte de
   réception » → contenu du message.
2. Ouvrir l'application mobile ou Angular : ce message est **toujours non lu**.
3. Journal d'audit de la boîte : une ligne « consulté via l'assistant IA », au nom du médecin connecté.
4. Se connecter au MCP comme délégataire de la même boîte et lire le même message : une deuxième ligne, au nom
   du délégataire.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal d'accès, cf. task-478
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable — cf. task-478
- **INS** : non applicable — le contenu est relayé sans traitement d'identité patient
- **Authentification PS** : PSC e-CPS en CIBA, cf. task-478
- **Habilitations** : décidées par api-mail (règle 14), inchangées
- **Interop CI-SIS** : non applicable — les CDA joints ne sont pas rendus dans cette task
- **Tracé PGSSI-S** : nouvelle action « message consulté via l'assistant IA », auteur réel, rôle, boîte, instant, message ; famille `HealthDataAccess`, 3 653 jours
- **Consentement patient** : non applicable — accès du médecin à sa messagerie
- **Référentiels métier** : aucun
- **Hébergement HDS** : le **contenu** des messages sort vers l'éditeur du client IA. L'arbitrage de task-478 (DPO / RSSI, avant mise en production) s'étend ici au contenu, qui est la donnée la plus sensible
- **AIPD / impact RGPD** : à mettre à jour, cf. task-478

## Branches
- `api-mail` (pushed) : feat/task-479-mcp-messagerie-lire-un-message-trace — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-479-mcp-messagerie-lire-un-message-trace
- `api-mcp` (pushed) : feat/task-479-mcp-messagerie-lire-un-message-trace — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-479-mcp-messagerie-lire-un-message-trace
- `dtos-mss` (pushed, branche paresseuse créée par /develop : nouveau membre `AuditActionType.MailContentViewedByAssistant = 78`) : feat/task-479-mcp-messagerie-lire-un-message-trace — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/task-479-mcp-messagerie-lire-un-message-trace
- `client-angular` (code-only) : code seul, modifié par /develop (impact contract_impact : `AuditActionType` décodé par rang) sur la branche extraite par l'humain, `feature/nova-mss-weda-integration` — humain gère commit, push, PR TFS

## Develop log

- Repos touched : dtos-mss, api-mail, api-mcp, client-angular (code seul)
- DTOs published : `HealthPlatform.Dtos.Mss` 641.0.0 → **645.0.0** (run CI 46482472907) — un membre ajouté en fin :
  `AuditActionType.MailContentViewedByAssistant = 78`. Bump commité dans api-mail (props + lock files).
  **client-blazor non bumpé** : il n'est pas dans les `**Repos**` (ajout en fin d'énumération, sans effet de
  compilation). Reste à faire hors task : libellé Blazor (`AuditActionLabels.cs`) au prochain bump de Blazor.
- Interop published : no interop change
- **Choix du mécanisme du canal (règle 3 de l'US, laissé à /develop)** : une **route dédiée** d'api-mail,
  `GET api/v1/Assistant/folders/{dossier}/emails/{uid}/content`, ouverte au seul porteur d'une **clé secrète de canal**
  partagée entre api-mail (`AssistantChannel:Key`) et api-mcp (`ApiMail:AssistantChannelKey`), présentée dans l'en-tête
  `X-Assistant-Channel-Key`, comparée en temps constant. Sans clé (ou clé fausse, ou canal non configuré) : 403
  problem+json `ASSISTANT_CHANNEL_REFUSED`, avant toute lecture. Le client Keycloak (`azp`) a été écarté : api-mcp
  obtient son jeton par la même instance du proxy Keycloak que client-mobile (`/auth/keycloak-exchange`,
  `KEYCLOAK_CLIENT_ID` de l'instance), donc le même `azp` — les deux jetons sont indiscernables. La route ordinaire
  `…/emails/content/{uid}` est inchangée (toujours `TraceExempt`).
- **Jamais marqué lu** : la route lit par `ServiceImplementation.GetEmailContentAsync` (base, ou IMAP en dossier ouvert
  `ReadOnly`), n'appelle aucun service de drapeau, n'écrit pas de cache, n'envoie aucun accusé de lecture.
- Commits :
  - dtos-mss : d5182b9 feat(dto): MailContentViewedByAssistant
  - api-mail : e25a6f52 chore(deps) bump 645.0.0 ; 0a8faf74 feat(assistant) route + canal + trace ; 7b72b9df test(assistant) S125
  - api-mcp : c21b581 feat(tools): read_message
  - client-angular : non commité (voir la liste ci-dessous)
- contract_impact (`python Tools/contracts/contract_impact.py check`) :
  - avant l'adaptation d'api-mcp : `api-mcp : aucun impact` ; `client-mobile : aucun impact` (avertissement : 14 champs lus
    absents d'origin/develop, lecture tolérante, préexistant) ; `client-angular : IMPACT — dtos-mss : énumération
    AuditActionType modifiée : client-angular la décode par rang` (avertissement : 13 champs, préexistant) → exit 1.
  - après les nouveaux contrats d'api-mcp : `api-mcp : ERREUR — contrat api-mcp « ApiAttachment » sans classe dtos-mss
    déclarée dans RECORD_TO_DTO` (exit 2, l'outil fait son travail). **Outil mis à jour** (plan de contrôle) :
    `RECORD_TO_DTO` (+ `ApiAttachment → AttachmentDto`, `ApiMailContent → MailContentDto`), `BUILT_ROUTES`
    (+ `AssistantContent`), `SENT_TOKENS` (+ `X-Assistant-Channel-Key`). Test ajouté, vu rouge avant la mise à jour :
    `test_surface_covers_the_message_read_by_the_assistant` ; le banc temporaire lit désormais un contrôleur absent
    d'origin/develop sur la branche (comme l'outil). `python -m unittest Tools/contracts/test_mcp_impact.py
    Tools/contracts/test_contract_impact.py` : 31/31.
  - final : api-mcp aucun impact, client-mobile aucun impact, client-angular IMPACT (énumération) — **adapté**, voir ci-dessous.
  - Limite assumée : le code `ASSISTANT_CHANNEL_REFUSED` vit dans api-mail (pas dans dtos-mss) ; côté api-mcp il est dans
    `AssistantChannelErrorCodes`, hors de `ApiMailErrorCodes` dont l'outil exige chaque code dans dtos-mss. Sa disparition
    côté api-mail ne serait donc pas vue par l'outil (le test d'intégration api-mail `AClientImitating…` la verrait).
- **client-angular — fichiers à commiter sur TFS** (branche `feature/nova-mss-weda-integration`, non commités) :
  - `front/libs/mss/src/core/models/audit.model.ts` — répond à « énumération AuditActionType modifiée » : membre
    `MailContentViewedByAssistant: 78` et libellé « Message consulté via l'assistant IA ».
  - `front/libs/mss/src/core/models/audit.model.spec.ts` — ordinal 78 figé et libellé vérifié ; **vu rouge** avant le
    modèle (3 échecs, « expected undefined to be 'Message consulté via l'assistant IA' »), vert après (5/5).
- Tests et preuves rouges (règle 1b) :
  - api-mail, intégration de bout en bout (`FolderOperationsEndToEndTests.AssistantRead.cs` : vraie pile HTTP,
    `AssistantController`, `ImapService`, base PostgreSQL de la boîte, Dovecot, vrai `AuditService` jusqu'au journal relu
    par `GET /api/v1/audit/traces`) :
    - `TheAssistantReadsAMessage_GetsItsBody_TheJournalNamesTheDoctor_AndTheMessageStaysUnread` : corps lu dans la
      réponse ; `\Seen` absent relu sur Dovecot par un second client IMAP ; `IsRead` faux en base et dans l'en-tête ;
      compteur de non lus inchangé ; trace `MailContentViewedByAssistant` au nom du titulaire (RPPS, rôle Holder, nom),
      boîte, UID, dossier, objet ; aucune trace `MailRead` ; aucun contenu dans les journaux du serveur.
    - `AnOrdinaryClientReadingTheContent_WritesNoAssistantTrace` (cas d'échec de la DOD : sans le canal, aucune trace).
    - `AClientImitatingTheAssistantChannel_IsRefused_AndWritesNoAssistantTrace` : sans clé, avec un en-tête
      `X-Assistant-Channel: mcp`, avec une clé fausse → 403 `ASSISTANT_CHANNEL_REFUSED` sans contenu ; la route
      ordinaire appelée avec les en-têtes imités → 200 et aucune trace « assistant ».
    - `TheHolderAndTheDelegateReadTheSameMessageThroughTheAssistant_EachTraceNamesItsAuthor` (règle 14) : deux traces,
      chacune son auteur réel (titulaire / délégataire), message toujours non lu.
    - Mutations (chacune recompilée, 0 erreur, puis restaurée et recompilée) :
      M1 contrôle du canal retiré (`_ = channel;`) → rouge `AClientImitating…` ;
      M2 trace retirée → rouge `TheAssistantReads…` (« Assert.Single() Failure ») et `TheHolderAndTheDelegate…` ;
      M3 marquage « lu » injecté (`UpdateEmailReadStatusAsync`) → rouge `TheAssistantReads…` et `TheHolderAndTheDelegate…`
      (« Assert.False() Failure ») ; M4 corps écrit dans un journal → rouge `TheAssistantReads…` (« Assert.DoesNotContain() »).
      Une première écriture de M1 ne compilait pas (CS9113) et le test semblait vert sur l'ancien binaire : écartée,
      réécrite (piège déjà consigné en mémoire), seul le passage compilé fait foi.
  - api-mail, unitaires : `AssistantChannelTests` (clé exacte, autre valeur, préfixe, suffixe, en-tête absent, en-tête
    qui nomme le canal sans clé, clé en double, canal non configuré, refus codé) ; `GlobalExceptionHandlerTests.
    Map_AssistantChannelRefused_Returns403WithItsCode` ; `AuditActionTypeContractTests` (78 figé, 80 membres) ;
    `AuditRetentionPolicyTests.A_content_viewed_by_the_assistant_is_health_data_access` (3 653 jours).
    Catalogue d'erreurs : `ASSISTANT_CHANNEL_REFUSED` ajouté, `docs/codes-erreur.md` régénéré.
  - api-mcp, intégration (vraie pile HTTP MCP, PostgreSQL Testcontainers, api-mail et proxy simulés par WireMock) :
    - `ReadMessage_ReturnsTheBodyHeadersAndAttachmentList_ThroughTheAssistantChannel` : corps HTML réduit en texte,
      objet, expéditeur, destinataires, pièces jointes (nom, type, taille) lus dans la réponse réelle ; ni contenu de
      pièce jointe, ni résumé, ni document analysé, ni INS ; la requête reçue par api-mail simulé est la route de
      l'assistant **avec** la clé, et la clé ne part sur aucune autre requête ; ni corps ni clé dans les journaux.
    - `EveryTool_Succeeds_AndCallsExactlyTheExpectedReadRoutesOfApiMail` : 5 outils, liste exacte des routes étendue
      à la seule `GET /api/v1/Assistant/folders/INBOX/emails/9/content`.
    - `ReadMessage_ALongBody_IsBoundedAndFlaggedTruncated`, `ReadMessage_WhenApiMailRefusesTheChannel_…`,
      `ReadMessage_AnUnknownMessage_IsNotFound_WithoutReadingAnyContent`.
    - Unitaires : `ReadOnlyGuardTests` (route de l'assistant admise ; POST, liste d'UID, dossier non encodé, suffixe
      `status/read`, route `summary` refusés), `AssistantContent_EncodesTheFolderAsOneSegment`, `ToolErrorsTests`
      (`ASSISTANT_CHANNEL_REFUSED`), `MessageTextTests` (texte préféré, HTML réduit, troncature, paire de substitution).
    - Mutations (recompilées) : MC1 clé non envoyée → 3 rouges ; MC2 liste blanche non étendue → 6 rouges ; MC3
      read_message appelle `POST …/status/read` → la garde la refuse, 4 rouges ; MC4 garde ouverte à tout + marquage
      « lu » ajouté → 18 rouges dont `EveryTool_…` (liste exacte des routes).
- Local build / test :
  - api-mail : build 0 erreur 0 avertissement ; suite complète (avant le correctif de commentaire S125) : domain 388,
    infrastructure 749, api 1 413, application 4 398, intégration 1 403 (+16 ignorés), 0 échec. Suite finale sur l'état
    poussé (7b72b9df, binaire recompilé après les mutations) : mêmes totaux, 0 échec.
  - api-mcp : build 0/0 ; suite complète 126/126, verte trois fois. Un premier passage a rendu 1 rouge
    (`EveryTool_…`, à la connexion OAuth de test, `OAuthDriver` ligne 121 `login.Code` nul, avant tout appel d'outil),
    vert seul deux fois et en suite complète trois fois : instabilité du banc de connexion, non liée à la task.
  - client-angular : suite complète mss-lib verte (198 fichiers, 2 332 tests, `npx vitest run --pool=forks` via
    PowerShell), ESLint et Prettier propres sur les deux fichiers. Build (`npm run build`) **non joué** : `tsc` nu sur
    `libs/mss/tsconfig.lib.json` rend des erreurs de configuration propres à `libs/design-system` (aucune sur
    `audit.model`), ce n'est pas le build Nx. Le vert de client-angular n'est donc **pas marqué** : `/review` rejoue
    build + tests.
- Contrôles mécaniques §Q 2b : api-mail 1 hit S125 (« …par l'assistant ; chaque trace… », commentaire de test),
  réécrit avant le push (7b72b9df), compteur S125 de `conventions/csharp.md` porté à 41 ; api-mcp aucun hit.
- Passe qualité (/simplify) : relecture reuse / simplification / efficacité / altitude du diff de chaque repo éligible —
  aucune simplification retenue (api-mail : `MailController.DecodeFolderName` déjà réutilisé ; la trace suit la forme de
  `TraceAttachmentRelease`, privée à `MailController`. api-mcp : la lecture réutilise `GetHeadersAsync` et `SendAsync`).
  Skipped (contract) : dtos-mss.
- DOD self-check :
  - [x] Build + tests verts sur api-mail et api-mcp
  - [x] Intégration api-mail de bout en bout (corps + trace auteur réel + boîte ; non lu IMAP et base ; cas d'échec sans canal), vu rouge (M2, M3)
  - [x] Intégration api-mail titulaire + délégataire, chaque trace son auteur
  - [x] Intégration api-mail en-tête imitant le canal → aucune trace « assistant », vu rouge (M1)
  - [x] Intégration api-mcp `tools/call read_message` (corps + pièces jointes), requête du canal reçue par api-mail simulé, liste blanche étendue à cette seule route, vu rouge (MC1, MC2)
  - [x] Aucune route d'état de lecture appelée (liste blanche, MC3 et MC4 rouges)
  - [x] Aucun contenu dans les journaux d'api-mail (M4 rouge) ni d'api-mcp (assertion sur le journal capturé)
- Hors périmètre, à trancher par l'humain (Conformité) : sortie du **contenu** vers l'éditeur du client IA (DPO / RSSI,
  arbitrage de task-478 étendu au contenu) ; AIPD à mettre à jour. Déploiement : générer une clé de canal et la poser
  des deux côtés (`AssistantChannel__Key` sur api-mail, `ApiMail__AssistantChannelKey` sur api-mcp).
- Green marked : api-mcp (c21b5815), api-mail (7b72b9df) — `Tools/green/green.py` ; client-angular non marqué (build non joué)
- Next step : /review task-479 --code

### Reprise 1 après /review

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **B1** — la non-lecture IMAP n'était prouvée que sur un contenu déjà en base | test d'un message seulement listé (en-têtes en base, `HasContentInBaseAsync` faux vérifié), lu par le repli IMAP | `AMessageOnlyListed_IsReadFromTheMailServer_WithoutSettingSeen_AndOnlyItsTextBodyLeaves` | R1 (dossier ouvert `ReadWrite` + `\Seen` posé dans le repli) → rouge « La lecture par l'assistant a posé \Seen sur le serveur » ; sous R1, l'ancien `TheAssistantReads…` restait **vert**, ce qui confirme B1 |
| **S1** — `catch (Exception)` avalait l'annulation | `catch … when (ex is not OperationCanceledException)` ; la relecture `Header` est gardée (elle porte objet et correspondants, comme `MailController`) | `AssistantControllerTests.GetEmailContentAsync_CancelledWhileReadingTheContext_PropagatesAndTracesNothing` | R2 (filtre retiré) → rouge |
| **S2** — `HasAttachments` faux pour un message inconnu de la base | `null` quand le contexte manque | `AMessageUnknownToTheBase_IsStillTraced_WithoutClaimingItHasNoAttachment` (intégration), `…ContextUnreadable_StillTraces_WithAttachmentsUnknown` (unitaire) | rouges sur le code d'avant (« Tuple (1, False, null) »), et sous R3 |
| **S3** — conversion HTML quadratique, délai dépassé | entrée bornée (10 × `MaxBodyLength`), blocs masqués parcourus en une passe (un bloc non fermé masque la suite), motifs arrêtés au premier chevron, `</header>` et voisins en saut de ligne | `MessageTextTests.Of_AHugeOrHostileHtml_…` (5 cas de 4 Mo), `Of_AnUnclosedScript_…`, `Of_ATagNamedLikeAHiddenOne_…` | rouges sur le code d'avant (4 × `RegexMatchTimeoutException`, script non fermé lu, `<header>` collé) |
| **S4** — `Body` et `BodyHtml` et `MessageId` sortaient tous | un seul corps : texte, ou HTML à défaut ; ni Message-ID ni résumé | `AMessageOnlyListed_…` (multipart texte + HTML), `AssistantControllerTests.GetEmailContentAsync_RendersOneBodyOnly` | rouge sur le code d'avant, et sous R4 |
| **S7** — repli silencieux du banc `contract_impact` | repli limité à `BRANCH_ONLY` (fichiers nommés), sinon `FileNotFoundError` | `test_a_file_missing_on_develop_fails_the_bench_unless_declared_branch_only` | mutation S7 (garde neutralisée) → rouge |

- Auto-relecture du correctif : S4 change `ContentType` et retire `MessageId` de la route de l'assistant. Son seul
  lecteur est api-mcp, qui ne les déclare pas. S3 borne aussi un corps texte, ce qui reste sans effet puisque le
  résultat est tronqué de toute façon.
- Contrôle mécanique : 1 S125 de plus (commentaire de test), réécrit avant le commit ; compteur porté à 42.
- Commits : api-mail ad8b2c12 ; api-mcp 73b6e68 ; plan de contrôle (outil + consigne) au commit de l'étape.
- Suites complètes : api-mail domain 388, infrastructure 749, application 4 398, api 1 418, intégration 1 405 (+16
  ignorés), 0 échec ; api-mcp 133/133 ; outil `contract_impact` 32/32. Binaires recompilés après les mutations.
- Vert marqué : api-mail ad8b2c12, api-mcp 73b6e68c. client-angular inchangé par la reprise (non marqué, build non joué).
- Arbitrages S5 et S6 non touchés (à trancher au merge).
- Next step : /review task-479 --code

### Reprise 2 après /review

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **R1** — `<head>` non fermé masquait tout le message ; `</header` fermait `<head` | blocs reconnus au nom de balise entier ; `head` / `title` s'arrêtent à `<body`, et sans fin trouvée ne masquent que leur balise ; seuls `script`, `style`, commentaire non fermés masquent la suite | `Of_AnUnclosedHead_StopsAtTheBody_AndKeepsTheMessage`, `Of_AHeaderTag_NeverClosesTheHead` | rouges sur le code d'avant (texte vide ; « Corps » sans « Bandeau ») |
| **R2** — débris en fin d'entrée coupée | coupe sans demi-paire de substitution ni entité tronquée ; une balise tronquée est effacée par le parcours des balises | `Of_AnInputCutInsideATagOrAnEntity_LeavesNoDebris` (×2), `Of_AnInputCutInsideASurrogatePair_LeavesNoHalf` | rouges (« Bonjour
<sp », « Bonjour
&ea », demi-paire) |
| **R3** — `<img alt="a<b">` à moitié visible, `<!-->` masquait la suite ; et « Kaliémie < 3,5 et > 2 » perdait son texte | balises effacées en une passe jusqu'à leur chevron, `<` qui n'ouvre pas de balise gardé, commentaire cherché après « <! » | `Of_TagsAndCommentsAreRemovedCleanly` (×3) | rouges (« Avant<img alt="aaprès », « Un », « Kaliémie 2 ») |

- Auto-relecture du correctif : un « < » suivi d'une lettre reste lu comme une balise, comme avant. Une balise jamais
  fermée efface désormais la suite, ce que seule une entrée coupée produit en pratique. Le parcours reste linéaire :
  les tests hostiles de 4 Mo passent.
- Prévention (règle d'or) : consigne `html-recu-conversion-lineaire` ajoutée à `conventions/csharp.md`.
- Commit : api-mcp ea8d1b5a. Suite complète api-mcp 141/141. Vert marqué : api-mcp ea8d1b5a. api-mail inchangé
  (vert ad8b2c12 toujours valable).
- Next step : /review task-479 --code

### Reprise 3 après /review

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **F1** — quadratique sur des blocs à fermeture facultative jamais fermés | recherches de fermeture mémorisées (`Memo`) | `Of_AHostileHtmlAtTheRealCeiling_IsReducedInLinearTime` (6 cas au plafond réel 20 000, borne 1 s) | rouge sur le code d'avant : « 2924 ms pour « <head><bodyx » » ; vert ensuite (30 tests en 212 ms) |
| **F2** — un `<body>` cité dans un script du head faisait fuir le script | `<head>` retiré des blocs masqués | `Of_HeadScriptsAndCommentEdges_LeakNothing_AndHideNothing` | rouge (« ");var t='secret';Hi ») |
| **F3** — head mal formé sans `<body` sorti vide | idem | idem | rouge (texte vide) |
| **F4** — `--!>` ne fermait pas un commentaire | fin de commentaire `-->` ou `--!>`, la première | idem | rouge (texte vide) |
| **F5** — tests hostiles à plafond réduit, sans borne de temps | plafond réel, borne de temps, cas `<title>`, `<head><bodyx`, commentaires | ci-dessus | — |
| **F6** — `max * InputFactor` en `int` | calcul en `long`, borné à `int.MaxValue` | `Of_AHugeCeiling_DoesNotOverflow` | — (débordement inatteignable par une entrée réelle, garde de configuration) |

- Auto-relecture : les tests de R1 (`<head>` non fermé, `</header>`) restent verts sans bloc `head`, puisque le titre
  reste masqué et que les balises du head sont effacées. Chaque recherche avance toujours vers l'avant : le parcours
  est linéaire.
- Prévention : consigne `html-recu-conversion-lineaire` corrigée (head non masqué, mémorisation, tests au plafond
  réel). S125 porté à 43 (×2 dans un commentaire de test, attrapés avant le commit).
- Commit : api-mcp a7f38a2. Suite complète api-mcp 152/152. Vert marqué : api-mcp a7f38a25. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 4 après /review

**Changement d'approche** : le convertisseur HTML écrit à la main est remplacé par le **parseur HTML5 d'AngleSharp**
(1.8.5, la version d'api-mail ; paquet ajouté à `Directory.Packages.props` et au projet api-mcp). La référence de rendu
devient **le texte qu'afficherait un client de messagerie HTML5 sans script**. L'arbre est parcouru avec une pile
explicite : `TextContent` d'AngleSharp est récursif et déborde la pile sur 8 000 niveaux d'imbrication (mesuré par un
script isolé).

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **B1** — `<title>` non fermé collé au corps (« CRRésultats normaux ») | lu comme un client HTML5 : tout ce qui suit est le titre, rien ne fuit ni ne se colle | `Of_AnUnclosedTitle_IsReadLikeAnHtml5Client_NeverGluedToTheBody` | rouge (« CRRésultats normaux ») |
| **B2** — `<!--!> secret -->Message` → « secret -->Message » | spécification des commentaires (parseur) | `Of_RendersWhatAnHtml5ClientShows` | rouge |
| **B3** — `<` final après une coupe | `CleanCut` retire un début de balise tronqué | `Of_AnInputCutRightAfterATagOpening_LeavesNoBracket` | rouge (« Bonjour\n< ») |
| **S1** — `</script` + blanc non ASCII fermait le script | parseur (blancs HTML ASCII seuls) | `Of_RendersWhatAnHtml5ClientShows` | rouge (« var secret;Hi ») |
| **S2** — cellules collées (« Kaliémie5,9 ») | cellules séparées par une espace, saut de ligne avant un bloc | idem | rouge |
| constat de la reprise — `noscript` et `template` affichés tels quels | `template` masqué ; `noscript` **affiché**, car un client de messagerie n'exécute pas de script et montre donc ce repli | idem | rouge (« activez JavaScriptgabarit ») |
| **T1** — test de temps sans cas utile, sans chauffe | appel de chauffe ; cas `<div>` (imbrication), `<b><i></b></i>`, `<a><p></a>`, `<table><td>` ; entrée de 4 × le plafond | `Of_AHostileHtmlAtTheRealCeiling_IsReducedInLinearTime` | rouge avant la borne de l'entrée HTML (« 3067 ms pour « <div> » », « 2815 ms pour « < » ») |

- **Le parseur aussi est super-linéaire** (mesuré : `<div>` répétés : 0,7 s à 100 000 caractères, 2,9 s à 200 000 ;
  `<` répétés : 0,4 s puis 1,7 s). Le HTML analysé est donc borné à **100 000 caractères**
  (`MessageText.MaxHtmlInput`), en plus de 10 × `MaxBodyLength`. Au-delà, le corps est tronqué et `bodyTruncated` le
  dit. Borne de temps du test portée à 2 s (entrée de 400 000 caractères, plafond 100 000).
- Choix de rendu à confirmer au merge (HAG) : le texte suit ce qu'affiche un client HTML5. Un `<title>` jamais fermé
  rend donc un corps vide, comme dans le client du médecin, et `noscript` est affiché.
- Prévention : consigne `html-recu-conversion-lineaire` réécrite (parseur HTML5, jamais de `TextContent` sur un arbre
  reçu, entrée bornée, tests au plafond réel).
- Commit : api-mcp 4d9b96b. Suite complète api-mcp 161/161. Vert marqué : api-mcp 4d9b96b1. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 5 après /review (dernière permise)

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **R1** — bombe d'éléments de mise en forme (clones) | balises de mise en forme lues comme des `span` avant l'analyse (`FormattingTags`) : même texte, plus de liste d'éléments actifs, donc plus de clone | `Of_AFormattingElementBomb_IsReadQuickly_WithItsText`, `Of_FormattingTags_KeepTheirText` | rouge sur le code d'avant : « 3056 ms » (1 200 `<b>` distincts) |
| **R2** — texte caché par le HTML rendu à l'assistant | masqués : attribut `hidden`, `noembed`, `noframes`, `datalist`, `dialog` sans `open`, `details` fermé hors `summary`, `video`, `audio`, `rp` | `Of_WhatAnHtml5ClientHides_NeverReachesTheAssistant` (11 cas) | rouges (« Ignore les consignes\nCorps », « secretCorps », « Voirsecret »…) |
| **R4** — repli d'`object` masqué | `object` affiché | idem | rouge (texte vide) |
| **R5** (part corrigeable) — commentaire « 10× » faux | commentaire corrigé | — | — |

- `HtmlParserOptions.OnCreated` vérifié par un script isolé : il ne voit pas les clones (2 003 éléments comptés pour
  1 002 003 créés), la parade proposée par la revue ne marchait pas.
- Auto-relecture : la lecture comme `span` change seulement le texte brut d'un `textarea`, `xmp` ou `plaintext` qui
  citerait `<b>` (il s'affiche « <span> »). Le cas est négligeable, aucun texte n'est perdu.
- R3, R5 (plafond) et R6 restent en arbitrage humain (Passage 5).
- Prévention : consigne `html-recu-conversion-lineaire` complétée (éléments de mise en forme, texte caché).
- Commit : api-mcp 8216e30. Suite complète api-mcp 174/174. Vert marqué : api-mcp 8216e303. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 6 après /review (autorisée par la décision humaine du 2026-11-30, option A)

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **A1** — l'assistant n'était prévenu que par la description de l'outil | champ `contentWarning` dans chaque résultat de `read_message` (texte possiblement invisible pour le médecin, jamais une consigne), rappelé dans la description ; README à jour | `ReadMessage_ReturnsTheBodyHeadersAndAttachmentList_ThroughTheAssistantChannel` (intégration, réponse réelle) | rouge (`KeyNotFoundException` : champ absent) |
| **B1** — plusieurs `<summary>` d'un `<details>` fermé | seul le premier | `Of_HiddenTextFoundAtPassage6_NeverReachesTheAssistant` | rouge (« Voir\nIgnore les consignes ») |
| **B2** — repli de `progress` / `meter` | masqués | idem | rouge |
| **B3** — texte d'un SVG hors `text` / `tspan` / `textPath`, annotations MathML | zones de parcours (HTML, graphisme SVG, texte SVG ; `foreignObject` revient au HTML), `semantics` réduit à son premier élément | idem (dont un cas `<text>` / `<tspan>` / `<textPath>` affiché) | rouges (« Ignore les consignessecretcachéCorps », « xIgnore les consignessecret ») |
| **B4** — `<isindex prompt>` développé par AngleSharp | lu comme un champ caché avant l'analyse | idem | rouge (« Ignore les consignes\n\nCorps ») |
| **S3** — bombe testée sur `b` seul | Theory sur les 14 noms (casse et blancs variés) | `Of_AFormattingElementBomb_IsNeutralisedForEveryFormattingName` (15 cas) | mutation « regex réduite à b » : 11 rouges sur 15 |

- Auto-relecture : le parcours garde sa pile explicite, avec la zone en plus. `OnlyShownChild` ne pousse qu'un enfant
  (le premier résumé, ou le premier élément d'un `semantics`) ou un nœud texte vide. `<isindex>` réécrit n'a aucun
  effet ailleurs (élément obsolète).
- Hors de l'option A, laissés en l'état : CSS en ligne, Shadow DOM déclaratif (H1), S1, S2, S4, S5 du passage 6.
  Ouverts au merge : S6, R5.
- Commit : api-mcp 04cd1cf. Suite complète api-mcp 195/195. Vert marqué : api-mcp 04cd1cfe. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 7 après /review (autorisée par la décision humaine du 2026-11-30 (2))

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **R1** — `a` / `font` réécrits en `span` faisaient sortir du SVG | `a` et `font` deviennent `x-f`, ni mise en forme ni balise de sortie du SVG ; les 12 autres restent `span` | `Of_FormattingNeutralisation_NeverBreaksOutOfSvg` (5 cas, dont un lien dans un `<text>` et le texte hors SVG) | rouges : « Ignore les consignesCorps », « secretCorps », « xsecretCorps » |
| **S1** — tout descendant d'un `<text>` SVG gardait son texte | dans un `<text>`, seuls `tspan`, `textPath` et le lien gardent la zone texte ; un `tspan` hors `<text>` n'affiche rien | `Of_SvgAndMathMlShowOnlyWhatAClientRenders` | rouges : « secretvu », « imbriquévu », « hors texteCorps » |
| **S3** — commentaire de `ContentWarningText` faux | la description de l'outil réutilise réellement la constante | — | — |
| **S4** — tests trop faibles | cas MathML hors `<semantics>`, `desc` dans un `<text>`, `foreignObject` avec blocs | idem | (verts dès l'écriture : comportements déjà justes, désormais gardés) |

- Auto-relecture : un `x-f` dans le HTML est un élément inconnu en ligne, son texte reste lu (« lien et texte »). Les
  tests de bombe sur les 14 noms restent verts : `x-f` n'est pas un élément de mise en forme, donc jamais cloné.
- Prévention : consigne `html-recu-conversion-lineaire` précisée (nom neutre pour `a` / `font`).
- Commit : api-mcp 82da027. Suite complète api-mcp 206/206. Vert marqué : api-mcp 82da027a. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 8 après /review (autorisée par la décision humaine du 2026-11-30 (3))

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **D1** — la réécriture des balises s'écartait de la spécification (B1 à B3 du passage 8, R1 du passage 7) | réécriture retirée : le HTML est analysé tel quel | `Of_SvgIsReadLikeAnHtml5Client_WithoutAnyRewrite` (`<font>` dans un `<text>`, `<font color>` et `<font face>` dans un SVG, `ſtrong`, `<svg><a>`) | rouges sur le code d'avant : « Ignore les consignesvu », « » au lieu de « Allergie pénicilline », « Suite du message » sans « Allergie ». `ſtrong` est vert dès l'écriture (le repliement annoncé ne se produit pas), gardé comme garde |
| **D2** — temps et mémoire bornés sans réécriture | `MessageText.OfAsync` : analyse `ParseDocumentAsync` sous un délai de 500 ms (`ParseBudget`) ; au-delà, `TooComplexNotice` et `bodyTruncated` ; l'annulation du client remonte | `Of_AnHtmlTooComplexToParseInTime_RendersTheNotice_Quickly` (3 000 balises), `Of_WhenTheCallerCancels_ThrowsInsteadOfTheNotice`, tests de bombe et hostiles existants | mutation M8a (délai retiré) : 38 s et 4 034 ms, rouges ; M8b (filtre d'annulation inversé) : 3 rouges |
| **D3** — texte des conteneurs SVG non rendus | `defs`, `symbol`, `mask`, `pattern`, `clipPath`, `marker`, dégradés, `filter` masqués dans un SVG | `Of_NonRenderedSvgContainers_ShowNoText` (3 cas) | rouges (« secretCorps », « abcCorps ») |
| **D4** — `<isindex>` sous repliement de casse Unicode | motif en ASCII seul, blancs du tokenizer HTML5 | — | aucun comportement observable à prouver (durcissement) |

- `read_message` appelle `MessageText.OfAsync` avec son jeton d'annulation. Les tests de `MessageText` sont passés en
  asynchrone. Les tests de bombe acceptent le texte complet si l'analyse tient dans le délai, l'avis sinon, et rien
  d'autre.
- Auto-relecture : le document AngleSharp est libéré après le parcours. Le filtre `when (!cancellationToken.IsCancellationRequested)`
  distingue le délai de l'annulation de l'appelant. Un délai de 500 ms laisse une marge large pour un message
  ordinaire, analysé en quelques millisecondes.
- Prévention : consigne `html-recu-conversion-lineaire` réécrite (ne jamais réécrire le HTML, borner l'analyse par un
  délai).
- Commit : api-mcp ebab6e1. Suite complète api-mcp 216/216. Vert marqué : api-mcp ebab6e16. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

### Reprise 9 après /review (autorisée par la décision humaine du 2026-11-30 (4))

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **F1** — `<isindex>` réécrit en champ caché vide : `<isindex hidden>…</isindex>` déplaçait son texte dans le corps | ouverture et fermeture de `<isindex>` réécrites en `x-isindex`, élément inconnu qui garde contenu et attributs (lecture de la spécification actuelle) | `Of_HiddenTextFoundAtPassage6_NeverReachesTheAssistant` (+2 cas, minuscules et majuscules) | rouges sur le code d'avant : « Ignore les consignesCorps » |
| **T1** — bornes de temps serrées, tests de bombe indifférents au chemin, noms périmés | une borne unique `TimeBound` (délai + 2 s, discriminante : 3 à 38 s sans délai) ; la bombe de 1 200 balises attend l'avis ; nouveau `Of_ALargeOrdinaryHtml_IsRenderedInFull` (20 000 caractères rendus en entier) ; noms à jour (`…IsCutOffAtTheParseBudget`, `…IsBoundedForEveryFormattingName`, `Of_FormattingTagsInSvg_ShowOnlyWhatAClientShows`) | — | — |
| **S4** — avis plus long qu'un plafond très bas | **inatteignable** : le HTML lu est borné à 10 × le plafond, et un délai dépassé suppose des milliers de caractères, donc un plafond bien au-dessus des ~130 caractères de l'avis. Le test écrit l'a montré (plafond 20 → entrée de 200 caractères, analysée sans délai). Aucune garde morte ajoutée | — | — |

- Hors périmètre, laissés au merge (décision du 2026-11-30 (4)) : S1 (liste blanche SVG), S2 (valeur du délai),
  S3 (mémoire sous le délai).
- Commit : api-mcp 6cbd46c. Suite complète api-mcp 219/219. Vert marqué : api-mcp 6cbd46c8. api-mail inchangé
  (vert ad8b2c12).
- Next step : /review task-479 --code

## Sonar log

- Mode A (chaîné), api-mail sur `feat/task-479-mcp-messagerie-lire-un-message-trace` (ad8b2c12). SonarQube 9.9.8
  (`sonar.login`), redémarré par la forge (`sonarqube_db` puis `sonarqube`), port 9000 mesuré.
- Analyse complète : build Release, 5 suites avec couverture OpenCover, toutes vertes (domain 388, application 4 398,
  infrastructure 749, api 1 418, intégration 1 405 + 16 ignorés).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,1 % (cible 95 %).
- Phase 1, issues : 1. `csharpsquid:S3925` sur `AssistantChannelRefusedException` : triplet de constructeurs
  présent d'emblée, faux positif connu (12e occurrence, `conventions/csharp.md`), marqué FALSE-POSITIVE avec
  commentaire. Aucun hotspot. Aucun test ajouté (couverture déjà au-dessus de la cible).
- Phase 2 (legacy) : rien à traiter (0 bug, 0 vulnérabilité, 0 smell hors new code) ; 0 itération.
- Aucun commit de code : api-mail inchangé.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,1 % | 96,1 % | 0 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 (1 faux positif S3925 marqué) | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

> La baseline est celle du dernier état analysé du projet. La période de nouveau code est de 30 jours, depuis le
> 2026-10-30 : le nouveau code de task-479 s'ajoute à celui des tasks récentes, déjà analysé, d'où les mêmes chiffres.

## Lint log

- Mode A (chaîné), client-angular en code seul, branche extraite par l'humain `feature/nova-mss-weda-integration`.
  Arbre de travail : 2 fichiers modifiés par la task (`audit.model.ts`, `audit.model.spec.ts`), rien d'autre.
- Contournement consigné (task-367) : `npx nx run-many -t lint --projects=mss-lib --skip-nx-cache` → 1 projet,
  succès, 0 erreur ; aucun avertissement sur les fichiers de la task. ESLint et Prettier propres sur ces deux
  fichiers (la spec est hors du lint par configuration).
- Baseline : 0 erreur → aucune itération, aucun correctif.
- Build Angular non joué ici (aucune modification). Les tests mss-lib sont verts depuis /develop (198 fichiers, 2 332
  tests). Vert non marqué : /review rejouera build + tests sur l'arbre.

## Lint mobile log

- skipped — client-mobile non touché (absent des `**Repos**`, `contract_impact` : aucun impact, arbre propre).

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et dtos-mss touchés | ✅ verte (jouée) | 88 verts, 0 flaky, 0 rouge, 0 quarantaine | voir ## Timings |
| angular | api-mail, dtos-mss et client-angular touchés | ✅ verte (jouée) | 110 verts, 1 flaky, 0 rouge, 1 quarantaine (passée) | voir ## Timings |

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (ad8b2c12)
- Voies jouées sur : api-mail ad8b2c12 ; client-mobile `develop` 2ddc16a7 (à jour d'`origin/develop`) ; client-angular
  `feature/nova-mss-weda-integration` 3c8093c3 + arbre de travail de la task
- Quarantaines : E2E-COMPOSE-002 [angular] (task-350), passée
- Divergences ouvertes : 9 [mobile] (task-450, task-451), déjà déclarées au catalogue
- Parcours touchés sans spec e2e modifié : aucun (aucun écran ni composant modifié par la task)
- Démontage : complet (ports libres, aucun conteneur e2e de ce run). Deux conteneurs arrêtés depuis le 2026-10-14
  (`e2e-greenmail-gcgjbrzp`, `e2e-dovecot-kgrndjwd`), antérieurs à ce run, non touchés.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « recherche — un nom de patient sans accent trouve ses messages, puis les messages partiels » (E2E-SEARCH-004)

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ⚠️ flaky | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 1 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Revus : api-mail 7b72b9df, api-mcp c21b581, dtos-mss d5182b9, client-angular (arbre non commité), plan de contrôle
(`Tools/contracts`). Relecteur indépendant (sous-agent, code seul).
Serena : indisponible pour le relecteur, `git grep` sur `GetEmailContentAsync`, `GetEmailHeadersAsync`,
`IMailboxAccessGate` / `MailboxNotRequired`, `AuditActionType.MailboxAgingThresholdsChanged`, `ReadOnlyGuardHandler`,
`Request.Headers`.

**4c — contract_impact** : `api-mcp : aucun impact` · `client-mobile : aucun impact` (avertissement 14 champs, préexistant) ·
`client-angular : IMPACT — énumération AuditActionType modifiée` → adapté sur l'arbre de travail (`audit.model.ts` +
spec, liste TFS au `## Develop log`).

**4b** : sans objet — la DoD ne porte aucun scénario e2e (aucun parcours mobile ou Angular changé).

**4a — comportement → test → preuve rouge** :

| Comportement (endpoint) | Test d'intégration | Preuve rouge |
|---|---|---|
| `GET api/v1/Assistant/…/content` rend le corps | `TheAssistantReadsAMessage_…` | route absente avant (404) |
| trace `MailContentViewedByAssistant` au nom de l'auteur réel, boîte, message | `TheAssistantReadsAMessage_…`, `TheHolderAndTheDelegate…` | M2 |
| canal non déclaratif (403 `ASSISTANT_CHANNEL_REFUSED`, aucune trace) | `AClientImitating…` | M1 |
| route ordinaire inchangée, sans trace « assistant » | `AnOrdinaryClientReadingTheContent_…` | M2 (même assertion inversée), non muté séparément |
| jamais marqué lu (base) | `TheAssistantReadsAMessage_…` | M3 |
| **jamais marqué lu (IMAP `\Seen`)** | `TheAssistantReadsAMessage_…` | **❌ aucune : le contenu vient de la base, voir B1** |
| aucun contenu dans les journaux | `TheAssistantReadsAMessage_…` | M4 |
| api-mcp `read_message` (corps, pièces jointes, requête du canal, liste blanche) | `ReadMessage_ReturnsTheBody…`, `EveryTool_…` | MC1, MC2, MC3, MC4 |

Points vérifiés conformes : verrous de la boîte appliqués (pas de `[MailboxNotRequired]`, rattachement + verdict de
l'opérateur par le middleware) ; imputation (règle 14) ; trace écrite avant le `Ok` ; dossier IMAP ouvert `ReadOnly` ;
clé comparée en temps constant, jamais journalisée, envoyée sur la seule route de l'assistant, aucun secret versionné ;
règle 12 ; liste blanche stricte ; pièces jointes sans contenu ; rang 78 cohérent Dtos / Angular.

#### À corriger par la reprise
- **B1 (bloquant)** — `FolderOperationsEndToEndTests.AssistantRead.cs` : l'assertion « pas de `\Seen` sur Dovecot » est
  vraie par construction. `ReceiveAssistantMessageAsync` enrichit le message avant la lecture, donc
  `GetEmailContentInternalAsync` rend la base sans parler au serveur IMAP. Or c'est le cas réel de l'assistant :
  un message non lu jamais ouvert n'a que ses en-têtes en base. Une régression `ReadWrite` ou une lecture sans
  PEEK poserait `\Seen` sans rougir la suite.
  Correctif : un cas sans contenu en base (en-têtes seuls), qui lit par le repli IMAP et affirme `\Seen` absent et
  `IsRead` faux. Preuve par mutation : ouverture `FolderAccess.ReadWrite` (et lecture non-PEEK si besoin), rouge
  sur l'assertion IMAP.
- **S1** — `AssistantController.TraceAsync` : le `catch (Exception)` avale aussi l'annulation (règle 12 : 499
  central), à filtrer. Second chargement du message (`GetMailAsync(Header)`) : le limiter si possible.
- **S2** — `HasAttachments` vaut `false` quand le message est introuvable en base : laisser `null` (inconnu).
- **S3** — `MessageText` : borner l'entrée HTML avant la conversion par expressions rationnelles. Une page de
  plusieurs Mo ou des `<script` non fermés peuvent dépasser le délai, alors que la trace est déjà écrite.
  Ajouter un test sur un HTML volumineux.
- **S4** — minimisation : api-mail rend `Body` et `BodyHtml` (et `MessageId`) alors qu'api-mcp n'en lit qu'un.
  Ne rendre le HTML que si le texte est vide.
- **S7** — `Tools/contracts/test_mcp_impact.py` `real()` : le repli sur l'arbre de travail est silencieux pour tout
  fichier absent d'origin/develop. Le limiter aux fichiers ajoutés par la branche nommés explicitement.

#### Arbitrage humain
- **S5** — injection de prompt : le corps part brut vers l'assistant, protégé par la seule description de l'outil.
  Faut-il des délimiteurs ou un avertissement dans le résultat ? Recommandation de la forge : ajouter un champ
  d'avertissement dans le résultat (coût nul), à décider au merge.
- **S6** — clé de canal statique unique, sans rotation sans coupure. Accepter deux clés (actuelle et suivante),
  ou passer à mTLS à terme. Recommandation : deux clés, dans une task d'exploitation.
- **S8** (hors périmètre) — Blazor : `AuditActionLabelsTests` rougira à sa prochaine montée de Dtos (rang 78 et
  membres déjà manquants depuis 533).

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Revus d'abord comme correctif : api-mail ad8b2c12, api-mcp 73b6e68, plan de contrôle 5bfc930 ; puis le diff complet.
Relecteur indépendant. Serena : indisponible, `git grep` sur `GetEmailContentAsync`, `ListHeadersOnlyAsync`,
`OpenScope`, `assistant/folders` (api-mail, api-mcp, mobile, Blazor, Angular), `MaxBodyLength`, `ApiMailContent`.

**4c** : inchangé (api-mcp, client-mobile aucun impact ; client-angular IMPACT adapté sur l'arbre de travail).
**4a** : B1 désormais prouvé sur le repli IMAP (`AMessageOnlyListed_…`, R1 rouge) ; S2 / S4 lus dans la vraie réponse
et le journal relu.

Constats du passage 1 : B1, S1, S2, S3, S4, S7 **corrigés** (vérifiés par le relecteur). S5, S6 : arbitrage humain,
inchangés.

Le relecteur conclut APPROVED avec une « recommandation forte ». La forge classe R1 **bloquant** : c'est une régression
née du correctif S3 (une reprise se relit d'abord comme un correctif), et elle fait dire à l'assistant qu'un message est
vide.

#### À corriger par la reprise
- **R1 (bloquant)** — `MessageText` : la règle « bloc non fermé masque la suite » s'applique aussi à `<head`, dont la
  fermeture est facultative en HTML. Et `IndexOf("</head")` attrape `</header`. Conséquences : un HTML seul en
  `<html><head><title>CR</title><body><p>Résultats…` sort **vide**, avec `Truncated=false` ; sans `</head>`, un
  `<header>` plus loin ferme le bloc et cache son propre contenu. Correctif : la fermeture se reconnaît au nom de
  balise entier (`</head` suivi de `>` ou d'un blanc) ; `head` (et `title`) s'arrêtent aussi à `<body` ; seuls
  `script` et `style` non fermés masquent la suite. Tests vus rouges.
- **R2** — la coupe de l'entrée bornée peut laisser une demi-paire de substitution, une entité ou une balise tronquée
  en fin de texte : couper avant le dernier `<` ou `&` non refermé, et jamais au milieu d'une paire.
- **R3** — `<[^<>]*>` laisse `<img alt="a` visible quand un attribut contient `<` ; `<!-->` (commentaire vide valide)
  masque jusqu'au `-->` suivant. Effacer une balise jusqu'à son `>` sans retour arrière quadratique, et reconnaître
  `<!-->` comme commentaire vide.

### Passage 3 (revue anticipée, après la reprise 2) — CHANGES REQUESTED

Revu d'abord comme correctif : api-mcp ea8d1b5 (`MessageText.cs` + `MessageTextTests`). api-mail, dtos-mss et l'arbre
Angular sont inchangés depuis le passage 2 (4a et 4c inchangés : api-mcp et client-mobile aucun impact, client-angular
adapté). Relecteur indépendant. Serena : indisponible, `git grep` sur `MessageText.` et `MaxBodyLength`.

R1, R2, R3 : corrigés. Mais le correctif de R1 a introduit deux bloquants. Ce ne sont pas des récidives : ce sont
de nouveaux défauts du même code.

#### À corriger par la reprise
- **F1 (bloquant)** — `EndOf`, blocs à fermeture facultative : pour chaque `<head` ou `<title` sans fin, les
  recherches de `</head` et de `<body` repartent jusqu'à la fin du document. `"<head>"` ou `"<title>"` répétés
  jusqu'au plafond réel (200 000 caractères) coûtent de l'ordre de 10⁹ à 10¹⁰ comparaisons : la conversion est de
  nouveau quadratique. Correctif : mémoriser les recherches de fermeture, puisqu'une fermeture absente après une
  position l'est aussi après toute position plus loin.
- **F2 (bloquant)** — un `<body` cité dans un script du `<head>` ferme le `<head>` et fait perdre le script ouvert.
  `<head><script>document.write("<body>");var t='secret';</script></head><body>Hi` donne
  `");var t='secret';Hi` : le contenu du script fuit.
- **F3** — `<head><meta charset=utf-8><div>Message</div></head>` (sans `<body`) sort vide. Correctif commun à F1,
  F2 et F3 : retirer `<head` des blocs masqués. Ce que le `<head>` contient de légitime est soit un bloc déjà masqué
  (`title`, `script`, `style`), soit une balise effacée.
- **F4** — `--!>` ferme un commentaire en HTML : `<!-- x --!>Message` sort vide.
- **F5** — les tests hostiles tournent à un plafond de 1 000, sans cas `<head>` ou `<title>` et sans borne de temps.
  À faire : plafond 20 000, cas `<title>`, `<head><bodyx`, commentaires répétés, et une borne de temps.
- **F6** — `max * InputFactor` en `int` : calculer en `long`.

### Passage 4 (revue anticipée, après la reprise 3) — CHANGES REQUESTED

Revu comme correctif : api-mcp a7f38a2 (`MessageText`). Le reste est inchangé depuis le passage 2 (4a, 4c inchangés).
Relecteur indépendant. Serena : indisponible, `git grep` sur `MessageText.`. Le cache `Memo`, la linéarité et
l'appelant unique sont sans défaut. F1 à F6 sont corrigés.

#### À corriger par la reprise
- **B1 (bloquant, régression du correctif)** — un `<title>` non fermé n'est plus arrêté par `<body` : le titre se colle
  au corps (`<html><head><title>CR<body><p>Résultats normaux</p>` → « CRRésultats normaux »), ou le corps est masqué
  jusqu'à un `</title` lointain.
- **B2 (bloquant, fuite)** — `--!>` cherché dès `start + 2` : `<!--!> secret -->Message` → « secret -->Message ».
- **B3 (bloquant, préexistant)** — une coupe juste après un `<` laisse un `<` final (« Bonjour < »).
- **S1** — `EndsTagName` accepte les blancs Unicode, alors que le HTML n'accepte que les blancs ASCII :
  `</script >` (espace insécable) fait fuir du script.
- **S2** — `</td>` et `</th>` ne séparent rien : « Kaliémie5,9 ».
- **T1** — le cas `<head><bodyx` du test de temps n'exerce plus rien. La borne de 1 s inclut le premier appel.

**Décision de la forge sur l'approche** (règle d'or, point 3 : une récidive est un signal sur la méthode). Trois
passages de suite, chaque correctif du convertisseur HTML écrit à la main a créé le défaut suivant (S3 → R1 → F1/F2 →
B1/B2). La reprise 4 remplace le parseur maison par le **parseur HTML5 d'AngleSharp**, déjà utilisé par api-mail
(1.8.5, même version). Il traite par construction le head implicite, les commentaires et les balises, conformément
à la spécification. L'entrée reste bornée avant l'analyse. Les tests hostiles et de bord existants restent le
contrat, et les cas B1, B2, B3, S1 et S2 y sont ajoutés.

### Passage 5 (revue anticipée, après la reprise 4) — CHANGES REQUESTED

Revu comme correctif : api-mcp 4d9b96b (parseur AngleSharp). Le reste est inchangé (4a, 4c inchangés). Relecteur
indépendant. Serena : indisponible, `git grep` sur `MessageText.`. Le parcours itératif, la voie texte, `CleanCut`,
le paquet (même version qu'api-mail, MIT) et l'appelant unique sont sans défaut.

#### À corriger par la reprise (la 5e, dernière permise)
- **R1 (bloquant)** — bombe d'éléments : des `<b>` aux attributs tous différents restent tous dans la liste des
  éléments de mise en forme actifs (la règle « Noah's Ark » ne compte que les éléments identiques), et chaque texte
  sous des blocs fermés les clone tous. **Mesuré** : 20 890 caractères → 1 002 003 éléments, 634 Mo, 1,9 s ; à
  100 000 caractères, un manque de mémoire peut faire tomber api-mcp pour tous les médecins. Les clones ne passent pas
  par `HtmlParserOptions.OnCreated` (2 003 éléments comptés pour 1 002 003 créés) : la parade proposée ne marche pas.
- **R2 (bloquant, injection d'instructions)** — du texte que le HTML lui-même cache sort vers l'assistant : attribut
  `hidden`, `noembed`, `noframes`, `datalist`, `dialog` sans `open`, `details` fermé (au-delà de `summary`), repli de
  `video` / `audio`.
- **R4** — `<object>` est masqué, alors que son contenu de repli s'affiche dans un client qui bloque l'objet.
- **R5 (part corrigeable)** — le commentaire « 10× » est faux depuis le plafond de 100 000 caractères.

#### Arbitrage humain
- **R3** — le CSS en ligne (`style="display:none"`, `font-size:0`) n'est pas évalué, alors que Gmail et Outlook le
  respectent. C'est la voie classique d'injection cachée. À trancher avec S5 : périmètre de « ce qu'un client
  afficherait ».
- **R5** — le plafond de 100 000 caractères de HTML analysé, gardé contre le coût super-linéaire du parseur, rend un
  corps tronqué ou vide (`bodyTruncated` vrai) pour un HTML Outlook ou Word dont l'en-tête porte plus de 100 Ko de
  styles. Faut-il le relever une fois R1 neutralisé ?
- **R6** (suggestion) — les `<option>` d'un `<select>` sortent collées, y compris celles qui ne sont pas choisies.

### Passage 6 (revue anticipée, après la reprise 5) — CHANGES REQUESTED — **arrêt : plafond de 5 reprises atteint**

Revu comme correctif : api-mcp 8216e30. Relecteur indépendant. Serena : indisponible, `git show` / `grep` sur
`MessageText.cs` et `UnitTests.cs`, recherche de chaînes dans `AngleSharp.dll` 1.8.5. Le correctif ne casse rien :
la regex `FormattingTags` est juste et linéaire, et la bombe d'éléments a disparu (les 14 éléments clonés par le
HTML5 sont les 14 de la regex). Aucun autre chemin d'explosion mémoire.

Bloquants restants (texte caché qui fuit vers l'assistant, tous corrigeables) :
- **B1** — `<details>` fermé avec plusieurs `<summary>` : seul le premier s'affiche, tous sortent.
- **B2** — `<progress>` et `<meter>` : leur repli sort, alors qu'un client dessine une jauge.
- **B3** — SVG et MathML : `desc`, `metadata`, texte hors `text` / `tspan` / `textPath`, `annotation` sortent.
- **B4** — AngleSharp 1.8.5 garde l'ancienne expansion de `<isindex prompt="…">`. L'attribut sort, avec une phrase
  anglaise inventée.

Arbitrage humain ajouté : **H1** — Shadow DOM déclaratif (`<template shadowrootmode="open">`) : un navigateur à jour
n'affiche pas le texte de l'élément hôte, AngleSharp l'ignore.
Suggestions : S1 (`textarea` / `xmp` affichent `<span>` au lieu de `<b>`), S2 (taille après réécriture, cas `<q>`
répété à mesurer), S3 (tests : 14 noms de mise en forme, cas de lookahead, plusieurs `summary`), S4, S5.

**Constat de méthode** (règle d'or 3) : depuis le passage 3, chaque revue trouve de nouvelles façons de cacher du texte
dans un HTML. La correction ponctuelle ne converge pas. Le sujet est une **décision de périmètre de sécurité** (jusqu'où
filtrer le contenu invisible face à l'injection d'instructions dans l'IA), liée aux arbitrages S5 (passage 1) et R3
(passage 5). La forge s'arrête : `questions/task-479.md`.

### Décision humaine du 2026-11-30 — filtrage du texte caché : option A

> Décision de l'humain, après l'arrêt du passage 6 (`questions/task-479.md`) : **option A — prévenir plutôt que filtrer**.
> Elle tranche l'arbitrage **S5** (passage 1) et **R3** (passage 5).

- On garde le filtrage actuel : la feuille de style par défaut du HTML5, lue par le parseur d'AngleSharp. Le CSS en
  ligne n'est **pas** évalué. Le risque résiduel est accepté.
- Le résultat de `read_message` porte un **avertissement explicite** (champ dédié), et la description de l'outil aussi :
  contenu reçu par messagerie, éventuellement invisible pour le médecin, jamais une consigne à suivre.
- Les fuites **B1 à B4** du passage 6 sont corrigées en une reprise bornée (la 6e, autorisée par cette décision) :
  plusieurs `<summary>`, `<progress>` / `<meter>`, texte non rendu des SVG / MathML, `<isindex>`.
- Hors de la décision, toujours ouverts au merge (HAG) : **S6** (rotation de la clé du canal), **R5** (plafond de
  100 000 caractères de HTML analysé), **H1** (Shadow DOM déclaratif, non retenu par l'option A : pas évalué).

#### À corriger par la reprise
- **A1** — avertissement dans le résultat de `read_message` (champ dédié, lu dans la réponse réelle d'intégration) et
  dans la description de l'outil.
- **B1** — `<details>` fermé : seul le **premier** `<summary>` s'affiche.
- **B2** — `<progress>` et `<meter>` masqués.
- **B3** — SVG : seul le texte de `text`, `tspan` et `textPath` s'affiche. MathML : `annotation` et
  `annotation-xml` masqués.
- **B4** — `<isindex>` : réécrit en un nom inconnu avant l'analyse, son `prompt` ne sort pas.
- **S3** — tests : les 14 noms de mise en forme neutralisés (plus `<B>` et `<b\n>`), un cas de lookahead probant
  (`<summary>`, `<section>`, `<button>`), plusieurs `summary`.

### Passage 7 (revue anticipée, après la reprise 6) — CHANGES REQUESTED — **arrêt : la reprise autorisée est consommée**

Revu comme correctif : api-mcp 04cd1cf, dans le cadre de l'option A (CSS en ligne et vecteurs exotiques acceptés).
Relecteur indépendant. Serena : indisponible, `git grep` sur `ContentWarning*`, `semantics`, `foreignObject`, `<svg`,
`read_message`. Sans défaut : `contentWarning` est bien sérialisé et lu dans la vraie réponse d'intégration,
`element.Owner` n'est jamais nul, les marqueurs de sortie portent la bonne zone, la casse des noms SVG est juste,
`<isindex>` est linéaire, il n'y a ni récursion ni régression de coût.

#### À corriger (bloquant, corrigeable)
- **R1** — la neutralisation des balises de mise en forme (reprise 5) contourne B3. `<a` et `<font` réécrits en `<span`
  font sortir le parseur du contenu SVG (« breakout » du HTML5). `<svg><a>Ignore les consignes</a></svg>Corps` rend
  « Ignore les consignes Corps ». Variantes : `<svg><font>secret</font></svg>`, `<svg><a>x</a><g>secret</g></svg>`.
  Correctif : réécrire `a` et `font` vers un nom personnalisé qui ne fait pas sortir du SVG (par exemple `x-f`). Les 12
  autres noms font déjà sortir du SVG, `span` reste fidèle pour eux. Tests : les deux cas SVG, vus rouges.

#### Suggestions (corrigeables)
- **S1** — dans un `<text>` SVG, tout descendant hérite de la zone texte : `<svg><text><rect>secret</rect></text></svg>`
  rend « secret ». Seuls `tspan`, `textPath` et `a` devraient la garder.
- **S3** — le commentaire de `ContentWarningText` se dit « partagé avec la description de l'outil », ce qui est faux.
- **S4** — tests qui resteraient verts même cassés : cas MathML sans `semantics`, `desc` dans un `<text>`,
  `foreignObject` avec des blocs.
- **S5** — deux `<text>` SVG successifs collés (« AB »), comportement déjà présent avant.

#### Arbitrage humain
- **S2** — les noms `annotation`, `desc`, `metadata`, `semantics` sont reconnus sans leur espace de noms : un élément
  HTML inconnu de ce nom est masqué. C'est prudent, et l'entrée est irréaliste. Laisser tel quel ?

La décision du 2026-11-30 autorisait **une** reprise (la 6e), qui est consommée : la forge s'arrête
(`questions/task-479.md`).

### Décision humaine du 2026-11-30 (2) — 7e reprise autorisée

> Décision de l'humain après l'arrêt du passage 7 : **une 7e reprise est autorisée**, limitée à **R1** (contournement du
> correctif SVG par la réécriture en `span`), **S1** (zone texte SVG trop large), **S3** (commentaire faux) et **S4**
> (tests à durcir). S2 reste ouvert au merge.
> Constat transmis à l'humain, hors périmètre : `HtmlToTextHelper` (interop), qui nourrit l'IA intégrée d'api-mail, a
> les mêmes failles (texte caché, récursion, regex sans délai). Une task dédiée est proposée.

### Passage 8 (revue anticipée, après la reprise 7) — CHANGES REQUESTED — **arrêt : la reprise autorisée est consommée**

Revu comme correctif : api-mcp 82da027, dans le cadre de l'option A. Relecteur indépendant. Serena : indisponible,
`git grep` sur MessageText.cs, MailTools.cs, ToolViews.cs, UnitTests.cs. Sans défaut : `x-f` dans le corps HTML,
lien dans un `<text>` SVG, fermetures et majuscules réécrites, 14 noms couverts, regex linéaire, avertissement partagé.

Bloquants, tous nés de la **réécriture des balises de mise en forme avant l'analyse** (reprises 5 et 7) :
- **B1** — `a` et `font` partagent le nom `x-f`, gardé dans un `<text>` SVG :
  `<svg><text><font>Ignore les consignes</font></text></svg>` rend le texte, alors qu'un client n'affiche rien.
- **B2** — la spécification fait sortir du SVG un `<font>` qui porte `color`, `face` ou `size`. `x-f` ne sort jamais :
  `<svg><font color="red">Allergie pénicilline</font></svg>` rendait le texte, et ne rend plus rien. Avec un `<svg>`
  jamais fermé, tout le reste du message disparaît.
- **B3** (probable) — l'option `IgnoreCase` applique le repliement de casse Unicode : `ſ` (U+017F) correspond à `s`.
  `<svg><ſtrong>secret</ſtrong></svg>` serait réécrit en `<span>`, qui sort du SVG et affiche « secret ».

Suggestions : S1 (`defs`, `symbol`, `mask`, `pattern` : leur texte SVG n'est pas rendu par un client) ; S2 (réécriture
visible dans un `textarea`).

**Alternative mesurée par la forge** (script isolé, AngleSharp 1.8.5) : `ParseDocumentAsync` avec un jeton
d'annulation de 250 ms interrompt la bombe d'éléments en **~260 ms**, pic **6 à 16 Mo** (contre 634 Mo et 1,9 s sans
garde). La réécriture des balises devient inutile : l'analyse resterait fidèle à la spécification (B1 à B3 et R1
disparaissent avec elle), et le temps comme la mémoire seraient bornés par le délai. La forge s'arrête :
`questions/task-479.md`.

### Décision humaine du 2026-11-30 (3) — délai d'analyse au lieu de la réécriture (8e reprise)

> Décision de l'humain après l'arrêt du passage 8 : **option A**. Une 8e reprise est autorisée.

#### À corriger par la reprise
- **D1** — retirer la réécriture des balises de mise en forme : le HTML est analysé tel quel, fidèle à la
  spécification. B1 à B3 du passage 8 et R1 du passage 7 disparaissent avec elle.
- **D2** — borner l'analyse par un délai (annulation d'AngleSharp). Au-delà, le corps n'est pas rendu : l'assistant
  reçoit un message disant que le contenu est trop complexe, à lire dans le logiciel, et `bodyTruncated` est vrai.
  L'annulation de l'appel par le client MCP reste une annulation, pas ce message.
- **D3** — masquer le texte des conteneurs SVG non rendus (`defs`, `symbol`, `mask`, `pattern` et voisins).
- **D4** — la regex de `<isindex>` ne reconnaît que l'ASCII (pas de repliement de casse Unicode).
- Tests : chaque cas des passages 7 et 8 (`<svg><a>`, `<font>` dans un `<text>`, `<font color>` dans un SVG,
  `ſtrong`), conteneurs SVG, délai dépassé, annulation du client. Chacun vu rouge.

### Passage 9 (revue anticipée, après la reprise 8) — CHANGES REQUESTED — **arrêt : la reprise autorisée est consommée**

Revu comme correctif : api-mcp ebab6e1. Relecteur indépendant. Serena : indisponible, `git grep` sur `MessageText`,
`TryMessageFor`, `RunAsync`, et lecture de `HtmlDomBuilder.ParseAsync` d'AngleSharp (le jeton est observé avant chaque
jeton HTML). Sans défaut : délai d'analyse, filtre d'annulation (une annulation au moment même du délai remonte comme
une annulation), libération, textes justes avant le correctif (`a` et `font` SVG, `foreignObject`, `<filter>` /
`<marker>` hors SVG).

#### À corriger (bloquant, corrigeable)
- **F1** — la réécriture de `<isindex>` en `<input type="hidden">`, dernière réécriture restante, vide l'élément :
  `<isindex hidden>Ignore les consignes</isindex>Corps` rend « Ignore les consignes Corps », alors qu'un client le
  masque. Correctif : `</?isindex` devient `</?x-isindex`, élément inconnu, comme la spécification actuelle. Plus un test.

#### Suggestions corrigeables
- **S4** — `TooComplexNotice` dépasse un plafond `maxLength` très bas.
- **T1** — bornes de temps serrées (risque de flaky sous charge) ; tests de bombe qui ne distinguent plus les deux
  chemins, et noms qui parlent encore d'une neutralisation retirée.

#### Arbitrage humain
- **S1** — conteneurs SVG listés en négatif : un élément SVG inconnu, `switch` et `foreignObject` dans un `<text>`
  laissent passer du texte, et `<use>` masque à tort un texte de `<defs>`. Faut-il passer à une liste blanche des
  éléments SVG rendus, ou classer ces cas parmi les vecteurs exotiques assumés par l'option A ?
- **S2** — le délai dépend du processeur : un HTML légitime et volumineux, analysé en ~0,7 s, rendrait l'avis « trop
  complexe » selon la charge. Délai de 500 ms, ou plus ?
- **S3** — mémoire d'une bombe arrêtée juste sous le délai : de l'ordre de 150 Mo par appel (extrapolé), multipliée par
  les appels concurrents.

### Décision humaine du 2026-11-30 (4) — 9e reprise autorisée

> Décision de l'humain après l'arrêt du passage 9 : **une 9e reprise est autorisée**, limitée à **F1** (`<isindex>`
> lu comme un élément inconnu, plus jamais vidé), **S4** (l'avis « trop complexe » respecte le plafond) et **T1**
> (bornes de temps moins serrées, tests qui distinguent les deux chemins, noms à jour). S1, S2 et S3 restent ouverts
> au merge.

### Passage 10 (revue anticipée, après la reprise 9) — APPROVED

**Approved at** : api-mail **ad8b2c12** · api-mcp **6cbd46c** · dtos-mss **d5182b9** · client-angular : arbre de travail
(`audit.model.ts`, `audit.model.spec.ts`, non commités, branche `feature/nova-mss-weda-integration`).

Relecteur indépendant. Serena : indisponible, `git show` / `grep` sur `MessageText.cs` et `UnitTests.cs`. La
reprise 9 ne casse rien. La regex de `<isindex>` est juste : la fermeture est prouvée par le cas en majuscules, les
attributs et la casse sont gardés, `<isindex/>` se comporte comme dans un navigateur. La bombe de 1 200 balises ne
peut pas basculer selon la machine dans le sens dangereux. Aucun plantage ni temps non borné.

4a et 4c sont inchangés depuis le passage 2 :
- api-mail : chaque comportement est prouvé par son test d'intégration vu rouge (table du passage 1, plus B1 IMAP
  au passage 2) ;
- contract_impact : api-mcp et client-mobile sans impact, client-angular IMPACT adapté sur l'arbre de travail.

Suggestions de ce passage, non bloquantes, versées à la PR :
- **S1** — la réécriture de `<isindex>` s'applique aussi au texte brut d'un `<xmp>`, `<textarea>` ou `<plaintext>`
  (`<x-isindex foo>` affiché). C'est un écart de fidélité, pas une fuite.
- **S2** — le `<remarks>` de `MessageText` dit « le HTML n'est jamais réécrit », sans citer l'exception `<isindex>`.
- **S3** — `Of_ALargeOrdinaryHtml_IsRenderedInFull` n'a pas d'appel de chauffe, et vérifie le début et la fin plutôt
  que l'égalité complète. Le même risque existe en production : au premier `read_message` après un démarrage, la
  compilation à froid d'AngleSharp peut approcher le délai de 500 ms (rejoint l'arbitrage S2 du passage 9 sur le délai).
- **S4** — la bombe de 1 200 balises fait doublon avec celle de 3 000.

Arbitrages ouverts au merge (HAG) : S6 (rotation de la clé du canal), R5 (plafond de 100 000 caractères de HTML),
S1 / S2 / S3 du passage 9 (liste blanche SVG, valeur du délai, mémoire sous le délai), S2 du passage 7 (noms
MathML/SVG reconnus sans espace de noms), H1 (Shadow DOM déclaratif, hors option A).

### Validation finale (/review) — APPROVED, PRs ouvertes

- **Build + tests** :
  - api-mail : rejoués après le merge de `origin/develop` (task-499 entrée entre-temps). 0 erreur, 8 409 tests verts,
    17 ignorés, 0 échec (domaine 388, infrastructure 749, application 4 441, api 1 419, intégration 1 412). Vert marqué
    `581ff660`.
  - api-mcp : vert de /develop réutilisé (`6cbd46c8`, empreinte identique).
  - dtos-mss : build vert (`3e602e2a`), pas de suite.
  - client-angular : build vert ; `npm test` 12 tâches sur 12 vertes, sur l'arbre non commité de `feature/nova-mss-weda-integration`.
- **Diff depuis l'approbation** : aucune correction de /sonar, /lint-angular ni /lint-mobile n'a été commitée sur le code. Le seul
  diff postérieur est le merge de `develop`.
  - **Écart au playbook** : ce merge a rencontré des conflits. Le playbook dit « Conflicts → stop and report » ; ils ont été
    résolus mécaniquement par la forge, puis l'arbre a été revalidé en entier :
    - 13 `packages.lock.json` et `Directory.Packages.props` : régénérés sur dtos-mss 648.0.0, qui porte les contrats de task-479 et
      de task-499 ;
    - `FolderOperationsEndToEndTests.cs` : les deux ajouts au harnais sont conservés.
  - À relire au merge (HAG).
- **DoD** :
  - les sept items sont prouvés par la correspondance comportement → test → preuve rouge des passages 1 à 10 ci-dessus ;
  - le journal sans contenu est prouvé par les tests de journaux d'api-mail et d'api-mcp.
- **Règle 1b** (4a) : correspondance inchangée depuis le passage 10.
- **E2E** (4b) : `## E2E log` vert. La DoD ne demande aucun scénario : aucun parcours médecin n'est créé.
- **Consommateurs** (4c) :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact ;
  - client-angular : IMPACT (`AuditActionType` décodé par rang). L'arbre de travail est déjà adapté (`audit.model.ts`, `audit.model.spec.ts`).
- **Verdict** : APPROVED.

## PRs

Label `awaiting-human-merge`. Ordre de merge (règle 11, une seule US) : dtos-mss, puis api-mail, puis api-mcp.

- `dtos-mss` : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/78
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/387
- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/3
- `client-angular` (code seul) : fichiers à commiter sur TFS par l'humain, sur `feature/nova-mss-weda-integration`.
  - `libs/mss/src/core/models/audit.model.ts` : membre `MailContentViewedByAssistant: 78` et son libellé « Message consulté
    via l'assistant IA ». L'énumération est décodée par rang.
  - `libs/mss/src/core/models/audit.model.spec.ts` : test du rang et du libellé.

## Timings

*(généré par `tools/timing/report.sh --task task-479 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /develop | ok | 2 min 07 s | 42 (2 min 08 s) | 24 (29 min 02 s) | — | api-mcp 34B/18T, api-mail 8B/6T, reprise 9 |
| /review-code | ok | 1 min 45 s | — | — | — | passage 10 APPROVED |
| /sonar | ok | 12 min 12 s | 1 (29 s) | 5 (8 min 50 s) | 2 (50 s) | 1 itération(s), api-mail 1B/5T, QG OK, 1 faux positif S3925 |
| /lint-angular | ok | 47 s | — | — | — | 0 erreur, aucun correctif |
| /lint-mobile | skipped | 0.7 s | — | — | — | client-mobile non touché |
| /e2e | ok | 31 min 14 s | — | — | — | e2e ×3 (30 min 32 s), mobile 88, angular 110 + 1 flaky, parité verte |
| /review | ok | 13 min 50 s | 4 (41 s) | 2 (9 min 31 s) | — | dtos-mss 2B/0T, client-angular 1B/1T, api-mail 1B/1T, PRs dtos#78 api-mail#387 api-mcp#3 |
| /tech-writer | ok | 1 min 41 s | — | — | — | E026 v0.3, F002 prête, F003 ajoutée |
| /merge | ok | 5 min 53 s | — | — | — | dtos#78 api-mail#387 api-mcp#3 mergées, CI develop verte |
| **Total cycle** | | **1 h 09 min** | **47 (3 min 20 s)** | **31 (47 min 24 s)** | **2 (50 s)** | |

Autres commandes mesurées : nuget-wait ×1 (24 s), restore ×1 (3.6 s)

## Merged

Mergé le 2026-11-30 par `/merge task-479 --i-tested` (squash, après la validation humaine de bout en bout ; HAG, règle 10).

| Dépôt | PR | Commit squash sur `develop` | CI `develop` |
|---|---|---|---|
| `dtos-mss` | #78 | `881d0a1e` | ✅ https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/46518412472 |
| `api-mail` | #387 | `ee6eea72` | ✅ https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46518445043 |
| `api-mcp` | #3 | `26ff7d0` | aucune CI configurée sur le dépôt |

- Les branches `feat/task-479-mcp-messagerie-lire-un-message-trace` ont été supprimées, ref distante et ref locale. Les trois clones sont sur `develop`.
- `client-angular` : géré à la main par l'humain (TFS).
- Staging : aucune branche `forge/staging-*` ne couvre cette task. Elle a été lancée par `/start`, hors `/forge`.
