# todo-task-517 — Serveur MCP messagerie : marquer (lu, important, à traiter)

**Repos**: api-mcp
**Couloir**: forge-2
**Reprises**: 1
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4, A9). Besoins B5 et B9.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/MarkTools.cs`,
> `Tools/Views/MarkViews.cs`, `Integration/MarkToolsTests.cs`, `Infrastructure/Stubs.Mark.cs`.

## Objectif

« Marque ces trois comptes rendus comme lus », « mets celui-ci en important », « celui-là est traité » : l'assistant
fait le geste du tri sur les messages désignés, et sait le défaire.

## Décision prise par défaut (analyse § 9, à confirmer avant `/start`)

- **A9** : marquer « lu » est permis comme **acte explicite** demandé par le médecin. La lecture par `read_message`
  ne marque toujours rien (RG-E026-06 inchangée).

## Règles métier

1. **`mark_messages(mailbox, folder, uids[], state)`**, de 1 à 50 messages d'un dossier. Les états :
   - `read`, `unread` ;
   - `important`, `notImportant` (drapeau IMAP `\Flagged`) ;
   - `toHandle`, `handled` (« à traiter », « traité »).
2. **Un état par appel**, pour que la demande d'accord du client soit lisible.
3. **Résultat** : `done`, `failed` (uid + raison), et `undo` = le même appel avec l'état opposé.
4. **Boîte partagée** : « à traiter » et « traité » sont visibles de toutes les personnes de la boîte, et imputés à
   l'auteur réel (règle 14). La description le dit.
5. **Description** : rappeler que marquer « lu » un message que le médecin n'a pas lu peut lui faire manquer une
   information (biologie anormale). Le modèle ne propose `read` que sur demande explicite.
6. **Annotations** : non `ReadOnly`, non `Destructive`, `Idempotent`. Niveau « lecture et écriture » exigé.
7. **Hors périmètre** : accusés de lecture (envoi ou refus), assignation à une personne de la boîte.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout pour **chaque** état : la route d'api-mail attendue est appelée avec les
      uids (versions groupées pour lu, non lu, important, non important et traité ; un appel par uid pour « à
      traiter » si aucune route groupée n'existe), et `done` et `undo` sont lus dans la sortie. Vu rouge (règle 1b)
      *(règles 1, 3)*
- [ ] Test d'intégration : `undo` rejoué rend l'état d'origine (l'appel inverse est celui attendu) *(règle 3)*
- [ ] Test d'intégration : état inconnu ou 51 uids → erreur claire sans appel ; niveau `read` →
      `write_not_granted` *(règles 1, 6)*
- [ ] Test d'intégration : échec partiel d'api-mail → `failed` porte les uids et leur raison *(règle 3)*
- [ ] Tests unitaires : table état → route, état opposé de chaque état
- [ ] README d'api-mcp : l'outil marqué « livré », avec la mise en garde sur « lu »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Marque les deux derniers messages comme importants » : accord demandé, puis le drapeau apparaît dans
   l'application.
2. « Annule » : l'assistant rejoue l'état opposé, et le drapeau disparaît.
3. « Ce message est traité » : il sort de la vue « À traiter » de l'application.
4. « Marque-le comme lu » : il est lu dans toutes les applications.
5. Journal de la boîte : chaque changement à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `MailRead`, `MailFlagChange`, `MailMarkedHandled`, `MailMarkedToHandle` au nom de l'auteur
  réel, via l'assistant IA (task-508), `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508

## Notes techniques (orientations pour /develop, non contractuelles)

- Routes : `PUT folders/{f}/emails/bulk/status/read|unread|flagged|unflagged` (corps : liste d'uids),
  `PUT folders/{f}/emails/bulk/status/handled`, `PUT folders/{f}/emails/{uid}/status/to-handle`. Vérifier le
  paramètre `thread` de la version groupée de « traité » : par défaut, ne marquer que les messages désignés, pas
  leur fil.

## Branches
- `api-mcp` (pushed) : feat/task-517-mcp-marquer-lu-important-a-traiter — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-517-mcp-marquer-lu-important-a-traiter

## Timings

*(généré par `tools/timing/report.sh --task task-517 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 33 s | — | — | — | — |
| /develop | ok | 13 min 42 s | 5 (1 min 07 s) | 7 (10 min 25 s) | — | api-mcp 5B/7T |
| /review-code | ok | 2 min 40 s | — | — | — | — |
| /e2e | skipped | 0.2 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 39 s | — | — | — | — |
| /tech-writer | ok | 34 s | — | — | — | — |
| **Total cycle** | | **18 min 11 s** | **5 (1 min 07 s)** | **7 (10 min 25 s)** | **0 (0.0 s)** | |

## Develop log

- Repos touched : api-mcp (seul dépôt de la task). Aucun contrat d'api-mail ni de dtos-mss changé : les routes existent déjà.
- DTOs published : no DTO change — Interop published : no interop change
- Serena : non utilisé (api-mcp hors périmètre Serena) ; routes et contrats d'api-mail lus par `git grep`
  (`MailController` bulk read/unread/flagged/unflagged → `Result<int>` ; `MailHandlingController` bulk handled →
  `MailHandlingBulkResultDto`, `thread` par défaut faux ; to-handle unitaire → 404 / 409).
- Commits :
  - api-mcp : c8065d5 feat(mcp): mark_messages — marquer lu, important, à traiter, et défaire (task-517)
  - plan de contrôle : `Tools/contracts/contract_impact.py` (RECORD_TO_DTO : `ApiMailHandlingBulkResult`,
    `ApiHandledMessage` ; routes `BulkStatus` ×5 et `MessageStatus` to-handle dans `DRAFT_ROUTES_IF_PRESENT`, à remonter
    dans `BUILT_ROUTES` au merge) et `test_mcp_impact.py` (DTO `MailHandlingBulkResultDto.cs` au banc, test de surface 517).
- Conception :
  - `mark_messages(mailbox, folder, uids[], state)` : `MarkState.All` est la table état → route (read, unread, flagged,
    unflagged, handled groupés ; to-handle un appel par uid, faute de route groupée). État inconnu et lot hors 1-50 refusés
    avant tout appel (`invalid_argument` qui liste les états, `too_many_messages`).
  - Les en-têtes sont lus d'abord : un uid absent du dossier est `failed: not_found` sans être envoyé, et l'état d'avant
    (IsRead / IsFlagged) décide de ce que `undo` défait. `undo` = `mark_messages`, même boîte, même dossier, état opposé,
    **sur les seuls messages dont l'état a changé** (un message déjà lu reste lu après « annuler »). Pour « traité »,
    les messages réellement traités sont ceux qu'api-mail rend dans `Handled`.
  - « Traité » : `?thread=false` explicite (les seuls messages désignés, jamais leur fil). Les exclus pour biologie à
    acquitter → `failed: pending_biology`. « À traiter » : 404 → `not_found`, 409 (sans Message-ID) → `cannot_track` ;
    tout autre échec arrête l'outil (état idempotent, l'appel se rejoue).
  - Annotations : non ReadOnly, non Destructive, Idempotent, OpenWorld faux → garde centrale `write_not_granted` en lecture.
  - Fichiers propres (C7) : `Tools/MarkTools.cs`, `Tools/Views/MarkViews.cs`, `Integration/MarkToolsTests.cs`,
    `Infrastructure/Stubs.Mark.cs`, `Unit/MarkUnitTests.cs`. Partagés, en bout de fichier pour limiter les conflits avec
    task-515 (PR #12 en conflit) : deux méthodes + deux gabarits dans `ApiMailRoutes.cs`, deux records à la fin
    d'`ApiMailContracts.cs` (`ApiHandledMessage` a la forme de `MailKeyDto`, comme l'`ApiMailKey` de task-515 :
    à fusionner quand les deux seront sur develop).
- Contrat (Step 4c) : `contract_impact.py check` → api-mcp aucun impact ; client-mobile aucun impact (avertissement :
  14 champs lus absents d'origin/develop, lecture tolérante) ; client-angular aucun impact (avertissement : 13 champs).
- Preuves rouges (règle 1b), par mutation de `MarkTools.cs`, chacune vue rouge sur l'assertion prévue puis restaurée :
  - M1 `important` → `unflagged` : `MarkMessages_SendsTheExpectedApiMailRoute…(important)` et `…ReplayingUndo…(notImportant)`
  - M2 sans `?thread=false` : `MarkMessages_Handled_MarksTheDesignatedMessagesOnly_NotTheirThread`
  - M3 `undo` avec le même état : `…ReplayingUndo…` (6 états) et `…SendsTheExpectedApiMailRoute…`
  - M4 404/409 non attrapés : `MarkMessages_ToHandle_WhenApiMailRefusesSomeMessages_NamesEachFailure_WithItsReason`
  - M5 exclus biologie comptés faits : `MarkMessages_Handled_WhenSomeMessagesAreExcludedOrMissing…`
  - M6 uids absents envoyés : `…ExcludedOrMissing…`, `MarkMessages_WhenNoMessageIsInTheFolder_WritesNothing_AndNamesEachOne`
  - M7 `undo` sur tous les messages : `…AlreadyInThatState_IsDone_ButUndoesOnlyThoseThatChanged`, `…WhenNothingChanged_OffersNoUndo`
  - M8 `undo` de « traité » sur tous : `…ExcludedOrMissing…`
  - M9 `ReadOnly = true` : `…OnAReadOnlyMailbox_AnswersWriteNotGranted…`, `…IsAnnotatedWriteIdempotentNotDestructive…`
  - M10 état inconnu accepté : `…WithAnUnknownStateOrOutsideOneToFifty…(archived, "")`
- Local build / test : ✓ api-mcp — build 0 erreur, 713/713. Un premier passage complet a rendu 1 rouge hors diff :
  `MessageTextTests.Of_AnInputCutRightAfterATagOpening_LeavesNoBracket` (budget de temps d'analyse HTML sous charge),
  vert 3/3 seul puis 713/713 au passage suivant : flaky pré-existant, non touché par la task.
- Piège de test : la connexion e-CPS est bridée par RPPS. Un même RPPS pour toutes les lignes d'une théorie fait échouer
  la connexion (`login.Code` nul). `MarkToolsTests` tire un RPPS par cas (`Interlocked.Increment`).
- Passe qualité (/simplify) : relue à la main sur le diff (réutilisation de `MessageBatch`, `WriteFailure`, `UndoAction`,
  `ToolRunner`, `GetHeadersAsync`, `PutAsync`) — no simplification applied. Contrôles mécaniques §Q 2b : 0 occurrence.
- DOD self-check : 6/6 vérifiables par commande
  - build et tests verts : ✓
  - intégration par état, `done` et `undo` lus, vus rouges : `MarkMessages_SendsTheExpectedApiMailRoute_WithTheUids_AndSaysDoneAndUndo` (6 états)
  - `undo` rejoué → appel inverse attendu : `MarkMessages_ReplayingUndo_SendsTheOppositeRoute_WithTheSameUids` (6 états)
  - état inconnu, 51 uids, niveau `read` : `…WithAnUnknownStateOrOutsideOneToFifty…`, `…OnAReadOnlyMailbox_AnswersWriteNotGranted…`
  - échec partiel → `failed` avec raisons : `…ToHandle_WhenApiMailRefusesSomeMessages…`, `…Handled_WhenSomeMessagesAreExcludedOrMissing…`
  - unitaires table état → route et état opposé : `MarkUnitTests`
  - README : `mark_messages` livré, avec la mise en garde sur « lu »
- Hors DOD, au test manuel (HAG) : affichage dans l'application, journal de la boîte au nom du médecin (tracé par api-mail).
- Green marked : api-mcp c8065d5 (`Tools/green/green.py`)
- Next step : /review task-517 --code

### Reprise 1 après /review

- Fusion d'`origin/develop` (task-515 mergée, `0136a0b`) : 6cff1e3, conflit README résolu (lignes de 515 et de 517
  gardées). Commits : 3274dcb (correctifs), 6524b55 (README). Serena : non utilisé (api-mcp hors périmètre), grep.
- **B1** (drapeaux non tracés) : vérifié dans api-mail, `EmailFlagService.UpdateEmails*StatusAsync` n'appelle pas
  `auditService.Trace`, alors que `BulkMailActionService.ChangeFlagsAsync` passe par les versions unitaires tracées et
  rend un échec par uid. Correctif : lu, non lu, important, non important passent par `POST api/v1/mail/bulk-actions`
  (`ApiBulkMailAction` MarkRead 1, MarkUnread 2, Flag 3, Unflag 4 ; `ApiMailClient.BulkActionAsync` de task-515), raisons
  d'api-mail reprises dans `failed`. Test : `MarkMessages_Flags_WhenApiMailFailsSomeMessages_NamesEachFailure_WithItsReason`,
  et les théories par état réécrites (rang de l'action + messages du corps). Rouge : MB1a (retour à la route d'état non
  tracée) → 11 tests rouges dont les 8 lignes « drapeaux » des deux théories ; MB1b (échecs ignorés) → le test d'échec
  partiel. `contract_impact.py` : les quatre routes d'état retirées de la surface, `handled` seul gardé.
- **B2** (`undo` de « à traiter » sur des messages déjà à traiter) : `ApiMailHeader.Handling` (`ApiMailHandling`,
  `MailHandlingDto` : IsToHandle, IsHandled) déclaré, lu par la route d'en-têtes (`MailHandlingService.ApplyAsync`, en
  ligne et hors ligne) ; `Changes` de `toHandle` = pas déjà à traiter, de `handled` = était à traiter. Test :
  `MarkMessages_ToHandle_OnMessagesAlreadyToHandle_IsDone_ButUndoesOnlyTheOneThatChanged`. Rouge : MB2 (`_ => true`).
- **S1** : « traité » sur un message à traiter qu'api-mail n'a ni traité ni exclu → `failed: cannot_track`. Test :
  `MarkMessages_Handled_OnAMessageApiMailCannotTrack_NamesIt_AndDoesNotUndoTheOneNotToHandle`. Rouge : MS1.
- **S3** : description et README disent que « traité » marque aussi lu et que défaire ne le remet pas non lu.
- **S4** : `ApiHandledMessage` supprimé, `ApiMailKey` (task-515) réutilisé ; `ApiMailHandling` → `MailHandlingDto` dans
  `RECORD_TO_DTO`, `MailHandlingDto.cs` au banc de `test_mcp_impact.py`, test de surface 517 réécrit (50 tests OK).
- Autocontrôle du correctif : `ApiMailHeader` n'est construit nulle part positionnellement (désérialisé seulement), le
  nouveau champ a une valeur par défaut ; aucune vue ne sérialise l'en-tête brut.
- Piège d'outillage : après les mutations, un `dotnet test --no-build` a rejoué le binaire du dernier mutant (1 rouge
  trompeur) ; recompilé, 739/739. C'est la consigne « recompiler avant de marquer » du playbook.
- Contrat (Step 4c) : api-mcp, client-mobile, client-angular : aucun impact.
- Build / tests : ✓ api-mcp, 739/739. Contrôles mécaniques §Q 2b : 0 occurrence. Passe qualité : relue, rien appliqué.
- Prévention (règle d'or) : le README d'api-mcp porte « Précisions sur les marques » : les routes d'état groupées
  d'api-mail ne tracent pas, tout outil qui change un drapeau passe par `bulk-actions` (lu par les tasks 516 et 518).
- Green marked : api-mcp 6524b55. Next step : /review task-517 --code

## E2E log

**E2E : skipped** — aucune voie touchée (task limitée à `api-mcp` : ni `api-mail`, ni `client-mobile`, ni
`client-angular`, ni `dtos-mss`). `/e2e` n'a pas de voie `api-mcp` ; le filet de la règle 1b est la suite
d'intégration d'api-mcp (`MarkToolsTests`, vraie pile HTTP MCP, api-mail simulé). Aucun écran modifié.


## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relu : api-mcp `origin/develop...c8065d5`, plan de contrôle `Tools/contracts/` (entrées task-517).
- Relecteur : sous-agent `reviewer` (indépendant).
- Serena : non utilisé (api-mcp hors périmètre ; api-mail lu par grep), repli git grep.
- Contrat (4c) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- E2E (4b) : aucune voie touchée (api-mcp seul), aucun scénario au catalogue requis par la DOD.
- Règle 1b : 8 comportements prouvés par `MarkToolsTests`, mutations M1 à M10 (voir `## Develop log`). Manquent l'échec
  partiel des quatre drapeaux (B1) et l'`undo` de `toHandle` limité aux messages changés (B2).

#### À corriger par la reprise

- **B1 — lu, non lu, important, non important ne sont pas tracés (règle 14).** Les routes
  `PUT …/emails/bulk/status/{read,unread,flagged,unflagged}` d'api-mail (`EmailFlagService.UpdateEmails*StatusAsync`)
  n'appellent jamais `auditService.Trace` : `[TracedInCode]` n'est qu'un marqueur. La description de l'outil promet une
  trace qui n'existe pas. Correctif : fusionner `origin/develop` (task-515 mergée, `0136a0b`), puis passer par
  `POST api/v1/mail/bulk-actions` (`MarkRead` 1, `MarkUnread` 2, `Flag` 3, `Unflag` 4), qui trace chaque message au nom de
  la personne et rend un échec par uid. Test d'intégration de l'échec partiel des drapeaux, vu rouge. Mettre à jour
  `contract_impact.py` (routes `BulkStatus` retirées pour les drapeaux).
- **B2 — défaire « à traiter » traite (et marque lus) des messages qui étaient déjà à traiter.** `OneByOneAsync` compte
  tous les messages faits comme changés. Correctif : déclarer `Handling` (`IsToHandle`, `IsHandled`) sur `ApiMailHeader`
  (`MailDto.Handling`, contrat à déclarer dans `contract_impact.py`), `Changes = h => h.Handling?.IsToHandle != true`
  pour `toHandle`, test d'intégration (en-tête `isToHandle: true` exclu de `undo`), vu rouge.
- S1 (avec B2, même donnée) : `handled` dit `done` pour un message à traiter que api-mail n'a ni traité ni exclu (sans
  Message-ID) : le rendre `failed: cannot_track`, comme `toHandle`.
- S3 : la description dit que « traité » marque aussi le message lu, et que `undo` ne le remet pas non lu.
- S4 : `ApiHandledMessage` double `ApiMailKey` (task-515) : réutiliser `ApiMailKey` après la fusion.

#### Arbitrage humain

- Aucun bloquant. Signalé pour la PR (S2) : défaire « traité » rejoue `toHandle` (règle 3 du task file), qui pose un état
  explicite « remis à traiter », alors que l'« Annuler » de l'application (`PUT …/emails/status/handled/undo`) rend l'état
  d'avant (aucun état pour un message à traiter par la règle). La règle 3 tranche ; l'humain peut préférer la route
  d'annulation d'api-mail (hors catalogue aujourd'hui).

### Passage 2 (revue anticipée) — APPROVED

- **approved at** : api-mcp `6524b55`.
- Relecteur : sous-agent `reviewer` (indépendant). Diff de la reprise lu d'abord (`6cff1e3..6524b55`) : aucune
  régression (`ApiMailHeader.Handling` nullable à défaut, aucun appelant positionnel ; rangs `BulkMailActionType` 1-4
  conformes ; `TrashTools` et `BulkActionAsync` inchangés ; `bulk-actions` n'exige `TargetFolderPath` que pour Move).
- Constats du passage 1 : B1, B2, S1, S3, S4 corrigés, aucune récidive.
- Serena : non utilisé (api-mcp hors périmètre), repli git grep.
- Contrat (4c) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Règle 1b : 10 comportements → `MarkToolsTests`, preuves M1-M10, MB1a, MB1b, MB2, MS1 (`## Develop log`).

#### Suggestions (non bloquantes, pour la PR)

- ⚠️ Le catalogue (`ApiMailRoutes.cs`, ligne de task-507) autorise encore `PUT …/emails/bulk/status/(read|unread|flagged|unflagged)`,
  les routes d'état qui ne tracent pas. Prévention par test proposée : restreindre le motif à `bulk/status/handled` et aux
  routes unitaires, et un test `IsAllowed(Put, BulkStatus("INBOX","read")) == false`. Aujourd'hui seul le README
  d'api-mcp le dit (tasks 516, 518).
- ⚠️ Aucun cas d'intégration ne couvre `handling: null` (message jamais suivi, rendu tel quel par api-mail).

#### Arbitrage humain (ouvert, à trancher au merge)

- S2 : défaire « traité » rejoue `toHandle` (règle 3), qui pose un état explicite « remis à traiter », alors que
  l'« Annuler » de l'application (`PUT …/emails/status/handled/undo`) rend l'état d'avant. Recommandation de la forge :
  garder la règle 3 pour cette task ; si l'humain préfère l'annulation exacte, une task ajoute la route au catalogue.

### Validation finale — APPROVED

- Build + tests : vert de /develop réutilisé (api-mcp `6524b55`, 739/739) ; aucun commit depuis l'approbation.
- DOD : 6/6 vérifiés (tests nommés au `## Develop log`) ; observations du Manual Test Plan reportées au test humain.
- 4b : `## E2E log` skipped, accepté (aucune voie touchée). 4c : aucun impact pour les trois consommateurs.
- Sync : branche déjà à jour avec `origin/develop` (`0136a0b`).

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/14 — label `awaiting-human-merge`

## Merged

- 2026-12-11 — merge humain (`/merge task-517 --i-tested`)
- `api-mcp` : squash `e51cadf` (PR #14 mergée, label `awaiting-human-merge` retiré, branche distante et locale supprimées)
- CI `develop` : aucun workflow sur api-mcp (`gh run list` vide)
