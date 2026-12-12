# todo-task-518 — Serveur MCP messagerie : étiquettes

**Repos**: api-mcp
**Reprises**: 1
**Couloir**: desktop-dev-x2c
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4). Besoin B10.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/TagTools.cs`,
> `Tools/Views/TagViews.cs`, `Integration/TagToolsTests.cs`, `Infrastructure/Stubs.Tags.cs`.

## Objectif

« Étiquette ces messages "Dossier MDPH" », « montre-moi ce qui porte l'étiquette Imagerie » : l'assistant pose,
retire et parcourt les étiquettes de la boîte, celles du médecin comme celles que pose la classification
automatique.

## Règles métier

1. **`list_tags(mailbox)`** rend les étiquettes de la boîte (code, nom), en lecture.
2. **`list_messages_by_tag(mailbox, tag, filter = all, page)`** rend les en-têtes des messages d'une étiquette
   (`GET api/v1/Mail/tags/emails`), `filter` = `all`, `unread` ou `toHandle`, en lecture. Mêmes champs et mêmes
   mises en garde que `list_messages`, délégataire compris (task-496).
3. **`tag_messages(mailbox, folder, uids[], tag, action)`**, `action` = `add` ou `remove`, de 1 à 50 messages d'un
   dossier.
   - `add` d'un nom inconnu **crée** l'étiquette. Le résultat le dit (`created: true`), et la description demande de
     n'en créer qu'avec le nom exact donné par le médecin.
   - `remove` se fait par le code de l'étiquette, lu par `list_tags`.
4. **Les étiquettes de classification** (Consultation, Imagerie, Biologie…) peuvent être retirées d'un message à la
   demande du médecin, comme dans l'application. L'outil ne supprime jamais une étiquette de la boîte : il la
   retire d'un message (task-456 : les étiquettes de catégorie sont des données que voit le médecin).
5. **Résultat** : `done`, `failed` (uid + raison), `undo` = l'action inverse.
6. **Annotations** :
   - `list_tags`, `list_messages_by_tag` : `ReadOnly` ;
   - `tag_messages` : non `ReadOnly`, non `Destructive`, `Idempotent`, avec le niveau « lecture et écriture ».

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `list_tags` et de `list_messages_by_tag` (avec `filter: unread`) :
      étiquettes et en-têtes lus dans la sortie structurée. Vu rouge (règle 1b) *(règles 1, 2)*
- [ ] Test d'intégration de bout en bout de `tag_messages add` sur deux messages : un `POST …/tags` par message avec
      le nom ; une étiquette inconnue rend `created: true`. Vu rouge *(règle 3)*
- [ ] Test d'intégration de `tag_messages remove` : `DELETE …/tags/{code}` par message ; **aucune** route de
      suppression d'étiquette de la boîte n'est appelée. Vu rouge *(règles 3, 4)*
- [ ] Test d'intégration : `undo` est l'action inverse ; 51 uids → `too_many_messages` ; niveau `read` →
      `write_not_granted` sur `tag_messages`, alors que `list_tags` répond *(règles 5, 6)*
- [ ] Tests unitaires : choix de la route par action, construction de `undo`
- [ ] README d'api-mcp : les trois outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Quelles étiquettes ai-je ? » : liste, étiquettes de classification comprises.
2. « Étiquette les deux derniers messages "Essai assistant" » : accord demandé ; l'étiquette est créée et posée,
   visible dans l'application.
3. « Montre-moi les messages Essai assistant » : les deux messages.
4. « Retire l'étiquette » : elle disparaît des messages et reste dans la liste des étiquettes.
5. Journal de la boîte : `TagAdded` / `TagRemoved` à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — la description demande de ne jamais mettre d'INS ni de NIR dans un nom d'étiquette
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture » pour lister, « lecture et écriture » pour étiqueter, scope `mail.write`,
  règle 14 (les étiquettes sont à la boîte)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `TagAdded`, `TagRemoved` au nom de l'auteur réel, via l'assistant IA (task-508),
  `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508

## Notes techniques (orientations pour /develop, non contractuelles)

- Routes : `GET api/v1/Mail/tags`, `GET api/v1/Mail/tags/emails?tag=&filter=&page=&pageSize=`,
  `POST folders/{f}/emails/{uid}/tags` (`AddTagRequest { TagName }`), `DELETE folders/{f}/emails/{uid}/tags/{tagcode}`.
  Pas de route groupée : un appel par message, 50 au plus.

## Branches
- `api-mcp` (pushed) : feat/task-518-mcp-etiquettes — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-518-mcp-etiquettes

## Develop log

- Repos touched : api-mcp
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - api-mcp : `aaa3994` feat(mcp): list_tags, list_messages_by_tag et tag_messages — étiquettes de la boîte (task-518)
  - api-mcp : `b03c547` refactor(mcp): simplify pass (/simplify) — task-518
- Contrat d'api-mail lu (aucune modification d'api-mail) : `GET api/v1/Mail/tags` (`TagDto[]`), `GET api/v1/Mail/tags/emails`
  (`PagedResultDto<MailDto>`, filtre `all` / `unread` / `to-handle`, page à partir de 1, 404 si l'étiquette est inconnue),
  `POST …/emails/{uid}/tags` (`AddTagRequest { TagName }` → `TagDto` ; api-mail calcule le code du nom et crée l'étiquette
  si besoin ; message absent → 500), `DELETE …/emails/{uid}/tags/{code}` (étiquette non posée → 500). Les en-têtes
  (`GET …/emails/{ids}`) rendent `Tags` (chemin groupé `LoadBulkMailLookupsAsync`).
- Choix d'implémentation :
  - `created` se déduit de la liste des étiquettes lue avant l'ajout : le code rendu par api-mail n'y était pas. `TagDto`
    ne dit pas s'il a créé l'étiquette.
  - Retrait : un message dont l'en-tête dit qu'il ne porte pas l'étiquette est fait sans appel (api-mail rendrait 500) ;
    `undo` ne vise que les messages qui ont changé (ajout : ceux qui ne la portaient pas ; retrait : ceux qui la portaient).
  - `remove` accepte le code, ou à défaut le nom (à la casse près) ; une étiquette inconnue de la boîte est refusée
    (`invalid_argument`) sans rien écrire. Aucune route de suppression d'une étiquette de la boîte n'est au catalogue.
  - Nouveaux codes d'erreur : `tag_not_found` (404 de la page d'une étiquette), `tag_name_refused` (400 de l'ajout, règle de
    nommage d'api-mail : 40 caractères, sans caractère de contrôle).
- Tests (règle 1b, pile MCP réelle, api-mail et proxy simulés) : `Integration/TagToolsTests.cs` (18 cas), `Unit/TagUnitTests.cs`
  (21 cas), `MailToolsTests.EveryTool_Succeeds_AndCallsExactlyTheExpectedReadRoutesOfApiMail` étendu aux deux outils de lecture.
  - Vus rouges : les 18 cas d'intégration avant le code (`Unknown tool`), puis par mutation, chacun sur son assertion :
    M1 `to-handle` envoyé `toHandle` → `ListMessagesByTag_WithFilterToHandle…` ; M2 `created` toujours faux →
    `TagMessagesAdd_OnTwoMessages…` ; M3 DELETE sur tous les messages → `TagMessagesRemove_Deletes…` (43 supprimé) ; M4 undo du
    retrait par le code → idem (`IMAGERIE` au lieu d'`Imagerie`) ; M5 undo de l'ajout sur tous les faits →
    `TagMessagesAdd_WithAKnownTag…` ([33, 34] au lieu de [34]) ; M6 `tag_messages` annoté `ReadOnly` →
    `OnAReadOnlyMailbox_TagMessagesAnswersWriteNotGranted…` ; M7 un 500 arrête l'outil → `TagMessagesAdd_WhenAMessageIsMissing…` ;
    M8 un uid absent envoyé quand même → idem. Code restauré et recompilé avant le vert.
- Step 4c — `contract_impact.py check` : api-mcp `aucun impact`, client-mobile `aucun impact`, client-angular `aucun impact`
  (avertissements de lecture tolérante préexistants). Surface d'api-mcp déclarée : `ApiTag` → `TagDto`, `ApiMailPage` →
  `PagedResultDto`, `ApiAddTagRequest` → `AddTagRequest` ; routes `GET api/v1/mail/tags`, `GET api/v1/mail/tags/emails`,
  `POST …/emails/{}/tags`, `DELETE …/emails/{}/tags/{}`. `AddTagRequest` est déclarée dans `MailController`, pas dans dtos-mss :
  `missing_from_base` cherche désormais aussi les champs dans les contrôleurs (dtos-mss prioritaire). Tests
  `Tools/contracts/test_mcp_impact.py` : 4 ajoutés, vus rouges sur l'outil d'avant (3 FAIL, 1 ERROR) et par deux mutations
  (route `MessageTag` retirée : `1 != 0` ; recherche dans les contrôleurs retirée : `classe AddTagRequest`). 54/54 verts.
  > **Plan de contrôle non poussé (règle d'or 7)** : `Tools/contracts/contract_impact.py` et `test_mcp_impact.py` modifient
  > l'outillage de la chaîne ; relus par l'humain avant le push. **À pousser avant le merge de la PR api-mcp** : sans eux,
  > un api-mcp qui contient `ApiTag` fait sortir `contract_impact.py check` en 2 sur tous les couloirs.
- Serena : non utilisé (api-mcp n'est pas dans son périmètre ; contrat d'api-mail lu par Grep, 6 recherches)
- Local build / test : ✓ api-mcp (build 0 avertissement, 778/778)
- Passe qualité (/simplify) :
  - Applied & committed : api-mcp, 7 fichiers (`b03c547`) — `RemoveAsync` en une passe, en-têtes indexés par uid
    (`ApiMailClient.GetBatchHeadersAsync`, partagé avec `mark_messages`), raisons `not_found` / `failed` et descriptions des
    arguments `folder` / `uids` partagées (`WriteFailure`, `MessageBatch`), stubs réutilisés (`MarkHeader` porte `tags`).
    Re-validé : 778/778.
  - Écartés : dédoublonner les helpers de test (`SignedInAsync`, `Uids`, `Code`…) entre classes de test d'outils (hors du
    diff) ; lire en parallèle les étiquettes et les en-têtes (gain négligeable) ; analyser le filtre par `ListFilter`
    (ajouterait un cas « important » à refuser) ; retirer `TagAction.CallFor` (c'est le point testé de la DOD « choix de
    la route par action »).
- DOD self-check : 7/7 vérifiables par commande — build et tests verts ; intégration `list_tags` et `list_messages_by_tag`
  (`filter: unread`) ; `tag_messages add` sur deux messages (un POST par message, `created: true`) ; `remove` (DELETE par
  message, aucune route de suppression de la boîte) ; `undo` inverse, 51 uids → `too_many_messages`, `read` →
  `write_not_granted` alors que `list_tags` répond ; unitaires route par action et `undo` ; README : trois outils « livré ».
  Manual Test Plan (étiquette visible dans l'application, `TagAdded` / `TagRemoved` au journal) : différé au test humain (HAG).
- Green marked : api-mcp (`Tools/green/green.py`, `b03c5479`)
- Next step : /review task-518 --code

### Reprise 1 après /review

- Commit : api-mcp `99d5ed5` fix(mcp): tag_messages — nom refusé prouvé, aucun POST vers un message déjà étiqueté, codes réels.
- **B1** — `tag_name_refused` sans test : `TagMessagesAdd_WhenApiMailRefusesTheName_AnswersTagNameRefused_AndStopsBeforeAnyOtherWrite`
  (400 problem+json au premier POST d'un lot de 2 : code `tag_name_refused`, un seul POST parti). Rouge par mutation : R1 traduction
  du 400 retirée → `Expected "tag_name_refused"` ; R2 le 400 nommé par message (`catch 400 or 500`) → l'outil ne s'arrête plus.
- **S1** — POST vers un message déjà étiqueté (trace `TagAdded` fictive) : `TagTools.CodeOf` calcule le code comme api-mail
  (`TagNameRule.Code` : espaces réduits, majuscules, sans accents ; unitaire `CodeOf_IsTheNameCleanedUppercasedWithoutAccents`), et
  `AddAsync` saute le POST quand l'en-tête porte déjà l'étiquette de la boîte de ce code. `TagMessagesAdd_WithAKnownTag…` affirme un
  seul POST (34) : vu rouge **avant** le correctif (POST 33 parti), puis par mutation R3 (garde neutralisée) → même rouge.
- **S2** — type `CATEGORY` dans les descriptions de `list_tags`, `tag_messages`, `TagView` et du contrat `ApiTag`.
- **S3** — retrait par le nom : `TagMessagesRemove_ByTheNameTheDoctorSees_DeletesTheTagByItsCode` (« compte rendu écho » →
  `DELETE …/tags/COMPTE RENDU ECHO`, undo par le nom). Rouge par mutation R4 (repli par le nom retiré). Premier essai avec
  « dossier mdph » resté vert sous mutation : le code le trouvait déjà à la casse près ; un nom accentué l'exerce vraiment.
- **S4** — `SendOneAsync` ne nomme plus que le 500 d'api-mail (`failed`) ; la branche 404, que ces routes ne rendent jamais, est
  retirée, et le commentaire du stub corrigé.
- **S5** — codes réels dans les simulations (`DOSSIER MDPH`, `ESSAI ASSISTANT`, Imagerie `CATEGORY`) ; l'échappement du code se
  prouve sur un code à barre : `TagMessagesRemove_OfACodeCarryingASlash_StaysOneSegment_AndIsRemoved`, rouge par mutation R5
  (code non échappé : la garde du catalogue refuse la requête). WireMock journalise le chemin décodé : un espace ne prouve rien.
- Autocontrôle du correctif : `SendOneAsync`, `Known`, `CodeOf` n'ont d'appelant que `TagTools` ; rien d'autre ne change.
- Build + suite api-mcp : 785/785, recompilé après les mutations. Passe qualité : déjà jouée au premier passage, rien de neuf à
  simplifier dans ce correctif borné.
- Prévention : aucune consigne nouvelle — « les simulations reproduisent le contrat réel » est déjà la règle de 4c-1
  (`agents/develop.md`) ; le piège « l'échappement ne se lit pas dans le journal WireMock » reste propre à ce test.
- Green marked : api-mcp (`99d5ed57`).

## E2E log

**E2E : skipped** — aucune voie touchée (task limitée à `api-mcp` : ni `api-mail`, ni `client-mobile`, ni
`client-angular`, ni `dtos-mss`). `/e2e` n'a pas de voie `api-mcp` ; le filet de la règle 1b est la suite
d'intégration d'api-mcp (`TagToolsTests`, vraie pile HTTP MCP, api-mail simulé). Aucun écran modifié.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : sous-agent `reviewer` (Opus 5.5), sur `origin/develop...b03c547` (api-mcp) et le diff non commité de
  `Tools/contracts/`.
- contract_impact (4c) : api-mcp `aucun impact`, client-mobile `aucun impact`, client-angular `aucun impact`.
- 4b : sans objet (aucun parcours médecin, aucune voie e2e touchée).
- Règle 1b : chaque comportement a son test d'intégration vu rouge (table du relecteur), sauf `tag_name_refused` (B1) et le
  retrait par le nom (S3).
- Contrat d'api-mail vérifié fidèle : `to-handle`, page à partir de 1, 404 d'une étiquette inconnue, 500 pour un message
  absent ou une étiquette non posée, DELETE 200 sans corps, `TagDto` rendu par le POST, `created` et `undo` justes.
- Serena : indisponible (api-mcp hors périmètre ; api-mail lu sans symbole modifié), repli grep (~20 recherches).

#### À corriger par la reprise
- **B1** — `ToolErrors.cs:228` : `(400, _) when route == MessageTagsRoute → tag_name_refused` n'a aucun test. Écrire un test
  d'intégration : le premier `POST …/tags` répond 400 problem+json, l'outil rend `tag_name_refused`, un seul POST part sur un
  lot de 2, aucune autre écriture. Vu rouge par mutation (ligne 228 retirée → `bad_request`).
- **S1** — `TagTools.AddAsync` : un message qui porte déjà l'étiquette reçoit un POST, et api-mail trace un `TagAdded` pour un
  acte qui n'a pas eu lieu. Sauter le POST quand l'en-tête porte déjà l'étiquette du nom demandé (par symétrie avec le
  retrait), test vu rouge.
- **S2** — descriptions de `list_tags` et `TagView` : citer le type `CATEGORY` (catégorie de document : Consultation,
  Imagerie…), absent de la liste des types.
- **S3** — `remove` par le nom (repli de `Resolve`) : un test d'intégration `remove "Imagerie"` → `DELETE …/tags/{code}`.
- **S4** — `SendOneAsync` : api-mail ne rend jamais 404 sur ces deux routes (`Result.Error` → 500) ; retirer la branche 404
  et corriger le commentaire de `Stubs.Tags.cs`.
- **S5** — stubs : prendre des codes réels (`TagNameRule.Code("Dossier MDPH")` = `DOSSIER MDPH`, avec espace ; Imagerie de
  type `CATEGORY`) et faire échapper le code par `MessageTagPath`, pour exercer `%20` de bout en bout (DELETE, rejeu d'`undo`).

#### Arbitrage humain
- aucun.

### Passage 2 (revue anticipée) — APPROVED

- **approved at** : api-mcp `99d5ed5`.
- Relecteur : sous-agent `reviewer` (Opus 5.5) ; diff de la reprise (`b03c547..99d5ed5`) lu d'abord, puis l'ensemble.
- Reprise relue comme un correctif : `SendOneAsync`, `Known`, `CodeOf` n'ont d'appelant que `TagTools` ; le saut du POST garde
  `done`, `changed`, `undo` et `created` justes ; `CodeOf` reproduit `TagNameRule.Code` (même découpage, même ordre, comparaison
  `Ordinal` comme `MailRepository`) ; la branche 404 retirée ne correspond à aucun 404 réel d'api-mail.
- Constats du passage 1 : B1, S1, S2, S3, S4, S5 corrigés, preuves rouges R1 à R5 vérifiées. Aucune récidive.
- contract_impact (4c) : api-mcp `aucun impact`, client-mobile `aucun impact`, client-angular `aucun impact`.
- Serena : indisponible (api-mcp hors périmètre ; aucun symbole d'api-mail modifié), repli grep (~12 recherches).

#### Suggestions (non bloquantes, pour la PR)
- **S-a** — `Known` (code calculé) n'est prouvé qu'en unitaire : un `add "IMAGERIE"` ou `"imagerie "` sur un message qui porte
  `IMAGERIE` devrait aussi être sauté en intégration.
- **S-b** — `README.md` : citer `CATEGORY` pour `list_tags`, et dire que le POST ne vise plus que les messages qui ne portent
  pas déjà l'étiquette.
- **S-c** — `TagMessagesRemove_ByTheNameTheDoctorSees_DeletesTheTagByItsEscapedCode` : le nom promet l'échappement, que le
  test `CR/BIO` prouve seul ; renommer.

#### Séquencement (hors code)
- **S6** — `Tools/contracts/contract_impact.py` et `test_mcp_impact.py` (plan de contrôle, non poussés, règle d'or 7) : à
  pousser **avant** le merge de la PR api-mcp, par `lane.sh sync` en citant leurs seuls chemins ; les routes
  `MessageTags` / `MessageTag` remontent dans `BUILT_ROUTES` au merge.

### Validation finale — APPROVED

- Build + tests : vert de /develop réutilisé (api-mcp `99d5ed5`, 785/785) — `green.py check` 0.
- Diff depuis l'approbation (`99d5ed5`) : vide (ni /sonar ni /lint sur api-mcp) ; `origin/develop` déjà intégré.
- DOD : 7/7 vérifiés ; observations du Manual Test Plan reportées dans la PR (HAG).
- 4a : table comportement → test → preuve rouge du passage 2 ; 4b : `## E2E log` skipped, accepté (aucune voie touchée) ;
  4c : aucun impact pour les trois consommateurs.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/15 — label `awaiting-human-merge`
- Prérequis du merge : pousser `Tools/contracts/contract_impact.py` et `test_mcp_impact.py` (plan de contrôle, relecture
  humaine, règle d'or 7) **avant** de merger la PR.

## Merged

- 2026-12-12 — `/merge task-518 --i-tested` (décision humaine, Manual Test Plan attesté).
- api-mcp : PR #15 squash-mergée, `37cfe79` sur `develop` ; branche `feat/task-518-mcp-etiquettes` supprimée (distante et
  locale), label `awaiting-human-merge` retiré.
- CI `develop` : api-mcp n'a pas de workflow GitHub ; suite complète verte en local (785/785, `99d5ed5`).
- Prérequis tenu : `Tools/contracts/contract_impact.py` et `test_mcp_impact.py` poussés avant le merge (`4797e0b1`,
  accord humain du 2026-12-12, règle d'or 7) ; `contract_impact.py check` après merge : aucun impact pour les trois
  consommateurs.
- Suite à donner : remonter `MessageTags` / `MessageTag` de `DRAFT_ROUTES_IF_PRESENT` vers `BUILT_ROUTES` et retirer le
  `skip_unless_mcp_has(…, 'task-518')` des tests, maintenant que le code est sur `develop`.
- Staging : aucune (task lancée par `/start`, hors run `/forge`).

## Timings

*(généré par `tools/timing/report.sh --task task-518 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 38 s | — | — | — | — |
| /develop | ok | 5 min 52 s | 8 (17 s) | 13 (8 min 01 s) | — | api-mcp 8B/13T, reprise 1 |
| /review-code | ok | 3 min 05 s | — | — | — | — |
| /e2e | skipped | 0.9 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 52 s | — | — | — | — |
| /tech-writer | ok | 45 s | — | — | — | — |
| /merge | ok | 3 min 28 s | — | — | — | — |
| **Total cycle** | | **14 min 43 s** | **8 (17 s)** | **13 (8 min 01 s)** | **0 (0.0 s)** | |
