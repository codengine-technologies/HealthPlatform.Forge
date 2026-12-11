# todo-task-515 — Serveur MCP messagerie : mettre à la corbeille, restaurer

**Repos**: api-mcp
**Couloir**: forge-3
**Reprises**: 1
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Demande humaine du 2026-12-10 (« le supprimer »). Analyse
> `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§§ 3.2, 4, C5, A4). Besoin B8.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/TrashTools.cs`,
> `Tools/Views/TrashViews.cs`, `Integration/TrashToolsTests.cs`, `Infrastructure/Stubs.Trash.cs`.

## Objectif

« Supprime ces publicités » : l'assistant met les messages désignés à la Corbeille, dit lesquels, et sait les
restaurer. Rien n'est jamais effacé définitivement par l'assistant.

## Décision prise par défaut (analyse § 9, à confirmer avant `/start`)

- **A4** : la Corbeille seulement. Pas d'effacement définitif, pas de vidage de la Corbeille.

## Règles métier

1. **`delete_messages(mailbox, folder, uids[])`** met à la Corbeille de 1 à 50 messages d'un dossier
   (`DELETE api/v1/Mail/folders/{f}/emails/bulk`).
2. **Refus dans la Corbeille** : api-mail **efface définitivement** un message supprimé depuis la Corbeille. Un
   `folder` qui est la Corbeille de la boîte est donc refusé (`already_in_trash`), sans appel à api-mail. La
   Corbeille se reconnaît à son **rôle** rendu par api-mail (`\Trash`), jamais à son nom.
3. **`restore_messages(mailbox, uids[], targetFolder = INBOX)`** ramène de 1 à 50 messages de la Corbeille vers un
   dossier existant (déplacement).
4. **Le résultat dit ce qui a été fait et comment le défaire** :
   - `done` (les uids traités), `failed` (uid + raison) ;
   - `undo` : l'appel exact de `restore_messages` quand api-mail rend les nouveaux `uid` dans la Corbeille. Sinon,
     la marche à suivre (lister la Corbeille, puis restaurer), avec les objets des messages pour les retrouver.
5. **Annotations** :
   - `delete_messages` : `Destructive`, `Idempotent`, non `OpenWorld` ;
   - `restore_messages` : non `Destructive`, `Idempotent`.

   Niveau « lecture et écriture » exigé.
6. **Description** : annoncer au médecin la liste exacte (objet, expéditeur, date) et attendre son accord ; rappeler
   le plafond de 50 et l'absence d'effacement définitif.
7. **Boîte partagée** : la suppression vaut pour toutes les personnes de la boîte, et elle est tracée au nom de
   l'auteur réel (règle 14). La description le dit.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `delete_messages` depuis la boîte de réception : api-mail simulé reçoit
      `DELETE …/emails/bulk` avec les uids ; `done` et `undo` sont lus dans la sortie. Vu rouge (règle 1b) *(règles 1, 4)*
- [ ] Test d'intégration : `folder` = Corbeille (rôle `\Trash`, nom quelconque) → `already_in_trash`, **aucune**
      requête de suppression dans les journaux du WireMock. Vu rouge *(règle 2)*
- [ ] Test d'intégration : 51 uids → `too_many_messages`, aucun appel *(règle 1)*
- [ ] Test d'intégration de bout en bout de `restore_messages` : déplacement de la Corbeille vers la boîte de
      réception, `done` lu. Vu rouge *(règle 3)*
- [ ] Test d'intégration : api-mail rend un échec partiel → `failed` porte les uids et leur raison *(règle 4)*
- [ ] Test d'intégration : en niveau `read`, `delete_messages` rend `write_not_granted` *(règle 5)*
- [ ] Tests unitaires : reconnaissance de la Corbeille par son rôle, construction de `undo`
- [ ] README d'api-mcp : les deux outils marqués « livré », avec l'absence d'effacement définitif

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Supprime les deux derniers messages de test » : l'assistant annonce lesquels, le client demande l'accord, puis
   ils sont dans la Corbeille de l'application.
2. « Restaure-les » : ils reviennent dans la boîte de réception.
3. Ouvrir la Corbeille dans l'assistant et demander de supprimer un message qui s'y trouve : refus, le message est
   toujours là.
4. Journal de la boîte : suppression et restauration à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `MailDelete` et `MailMove` au nom de l'auteur réel, via l'assistant IA (task-508),
  `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508. Aucune donnée n'est effacée définitivement par l'assistant
  (règle 7c point 5 : pas de suppression sans décision humaine)

## Notes techniques (orientations pour /develop, non contractuelles)

- Le rôle de la Corbeille : vérifier ce que `ApiFolder` porte (attribut spécial IMAP, type). Si api-mail ne le rend
  pas, écrire `questions/task-515.md` plutôt que de se fier au nom (« Trash », « Corbeille », « Éléments
  supprimés » varient selon l'opérateur).
- Un déplacement IMAP donne de nouveaux `uid` dans le dossier d'arrivée. Lire ce que rend la route de suppression
  groupée avant de construire `undo`.

## Branches

> **Décision A4** : la Corbeille seulement (pas d'effacement définitif, pas de vidage). C'est la décision par défaut, « à
> confirmer avant `/start` ». Le `/start` de l'humain du 2026-12-11 la confirme.

- `api-mcp` (pushed) : feat/task-515-mcp-supprimer-et-restaurer — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-515-mcp-supprimer-et-restaurer

## Develop log

**/develop task-515** — couloir forge-3, 2026-12-11. Repo : `api-mcp` (branche `feat/task-515-mcp-supprimer-et-restaurer`).
Serena : non utilisé (api-mcp hors périmètre de Serena), `git grep`.

### Ce qui est livré

- `delete_messages(mailbox, folder, uids[])` et `restore_messages(mailbox, uids[], targetFolder = INBOX)`
  (`Tools/TrashTools.cs`, vues `Tools/Views/TrashViews.cs`), sur le socle d'écriture de task-507 (`MessageBatch`,
  `WriteFailure`, garde centrale `mail.write` + niveau `readWrite`).
- La Corbeille se reconnaît à son **rôle** (`FolderType.Trash`, rang 3, issu de l'attribut IMAP `\Trash`), jamais à son
  nom (`ToolViews.IsTrash`). Un dossier nommé « Trash » sans ce rôle est un dossier ordinaire (testé).
- `delete_messages` depuis la Corbeille → `already_in_trash`, **aucune** requête d'écriture (règle 2). Boîte sans
  Corbeille connue, ou dossier inconnu → `not_found`, aucune écriture.
- `restore_messages` vers la Corbeille elle-même → `invalid_argument`, aucune écriture ; destination inconnue →
  `not_found`.
- Résultat : `done`, `failed` (uid + raison d'api-mail), `undo` (outil inverse, dossiers, marche à suivre, et
  objet / expéditeur / date de chaque message traité, lus **avant** l'action). `undo` est nul si rien n'a été fait.
- Annotations : `delete_messages` Destructive, Idempotent, non OpenWorld ; `restore_messages` non Destructive,
  Idempotent, non OpenWorld. Descriptions : accord du médecin sur la liste exacte, 1 à 50, aucun effacement définitif,
  boîte partagée tracée au nom du médecin connecté.
- README : les deux outils dans la table, catalogue « livré (task-515) ».

### ⚠️ Écart à la DoD, à lire au HAG — route `POST api/v1/mail/bulk-actions` au lieu de `DELETE …/emails/bulk`

La DoD nomme `DELETE api/v1/Mail/folders/{f}/emails/bulk`. Lu dans api-mail, cette route :
- ne rend qu'un **compte** (`Result<int>`) : impossible de nommer l'uid et la raison de chaque échec, ce qu'exige la
  règle 4 et la ligne de DoD « échec partiel → `failed` porte les uids et leur raison » ;
- **efface définitivement** quand le dossier source est la Corbeille : le seul garde serait celui d'api-mcp.

`POST api/v1/mail/bulk-actions` (BulkMailActionsController, task-448) fait le même déplacement vers la Corbeille
(`Action = Trash`) et la restauration (`Action = Move`, `TargetFolderPath`), rend chaque échec avec sa raison
(`not_found`, `already_in_trash`, `folder_type_unknown`, `failed`), **refuse lui-même** une source qui est la
Corbeille (défense en profondeur contre l'effacement définitif), et trace chaque message au nom de la personne
(règle 14). Les tests de la DoD sont écrits contre cette route (même intention : api-mail simulé reçoit l'action avec
les uids).

Aucune des deux routes ne rend les **nouveaux uid** dans le dossier d'arrivée : `undo` est donc toujours la marche à
suivre (règle 4, second cas), jamais l'appel exact.

### Contrat suivi (`Tools/contracts/contract_impact.py`)

- Surface d'api-mcp étendue : `ApiBulkMailActionRequest`, `ApiMailKey`, `ApiBulkMailActionResult`,
  `ApiBulkMailActionFailure` (RECORD_TO_DTO), `BulkMailActionType` décodé par rang, route `POST` `BulkActions`
  (`MCP_POST_CONSTANTS`).
- **Trou de l'outil corrigé** : une énumération décodée par rang n'était comparée que par l'**ordre** de ses membres ;
  un membre à valeur explicite (`Trash = 6`) qui changeait de valeur passait inaperçu. `enum_members` résout désormais
  la valeur de chaque membre. Test `test_changing_the_explicit_value_of_a_member_decoded_by_rank_is_an_impact` vu
  **rouge** avant le correctif (« api-mcp : aucun impact »), vert après. Deux autres tests : raison d'échec retirée,
  route passée en `PUT`. 45 tests OK ; `check` : aucun impact pour api-mcp, client-mobile, client-angular.

### Preuves rouges (règle 1b) — mutations sur le code final, après la passe qualité

Script de mutation (fichier restauré et recompilé après chaque mutation) ; chaque ligne : la mutation, le test qui
échoue.

| # | Mutation | Test rouge |
|---|---|---|
| T1 | refus de la Corbeille retiré | `DeleteMessages_FromTheTrash_WhateverItsName_IsRefused_AndNothingIsDeleted` |
| T2 | Corbeille reconnue par son nom (« Trash ») | `…FromTheTrash_WhateverItsName…` + `DeleteMessages_FromAFolderNamedTrash_ThatIsNotTheTrash_MovesItsMessagesToTheTrash` |
| T3 | plafond de lot retiré | `DeleteMessages_OutsideOneToFifty_IsRefused_WithoutCallingApiMail` (51 et 0) |
| T4 | échecs d'api-mail ignorés | `DeleteMessages_WhenApiMailFailsSomeMessages_NamesEachFailure_WithItsReason` |
| T5 | action `Trash` envoyée comme `Move` | `DeleteMessages_FromTheInbox_SendsOneTrashAction_AndSaysWhatWasDone_AndHowToUndo` |
| T6 | destination de restauration non envoyée | `RestoreMessages_MovesFromTheTrashToTheInbox_ByDefault_AndSaysWhatWasDone` |
| T7 | restauration vers la Corbeille admise | `RestoreMessages_ToAFolderThatIsNotAnExistingDestination_IsRefused_WithoutMoving(Poubelle)` |
| T8 | `undo` rendu quand rien n'est fait | `Undo_IsNull_WhenNothingWasDone` + `DeleteMessages_WhenNothingWasDone_OffersNoUndo` |
| T9 | `delete_messages` non Destructive | `TheTrashTools_AreAnnotated_…` |
| T10 | dossier inconnu accepté | `DeleteMessages_FromAnUnknownFolder_IsRefused_WithoutDeleting` |
| T11 | `delete_messages` déclaré en lecture | `TheTrashTools_OnAReadOnlyMailbox_AnswerWriteNotGranted(delete_messages)` |
| T12 | `undo` cite aussi les échecs | `DeleteMessages_WhenApiMailFailsSomeMessages_…` |

12 / 12 rouges ; binaire recompilé sur le code restauré avant le marquage du vert.

Correctif de test en cours de route : T7 et T10 restaient **verts** au premier tir (tests de rejet « qui mentent ») :
les en-têtes n'étaient pas simulés, et le 404 de WireMock produisait l'erreur avant la règle testée. Les tests de
refus simulent désormais tout ce que l'outil lit, et affirment le code précis. Consigne
`test-de-rejet-attribuable` de `conventions/csharp.md` : occurrence 2 (récidive task-515, cas WireMock ajouté).

### Passe qualité (/simplify, §Q)

Appliqué (sans changement de comportement) :
- un seul aplatissement des dossiers et une Corbeille cherchée une fois (`PrepareAsync`, commun aux deux outils) ;
- `ToolViews.IsTrash` partagé au lieu d'un test local sur le nom de rôle ;
- énumération `ApiBulkMailAction { Move = 5, Trash = 6 }` au lieu de constantes entières ;
- `RunAsync` construit la requête à partir de (action, destination) ; l'appelant passe la cible de `undo`
  (`UndoTarget` : outil, argument, dossiers) au lieu d'un branchement sur le nom de l'outil ;
- `done` = lot moins les échecs par `Except` ; le lot passé sans copie ; `DistinctBy` pour les en-têtes ;
- `ApiBulkMailActionFailure` réduit aux champs lus (`Uid`, `Reason`) ;
- tests : `ApiMailStub.Calls(…, BulkActionsPath)` existant au lieu d'un helper dédié, constantes de type privées.

Écarté, noté :
- réutiliser `WriteResult` / `UndoAction` du socle pour `TrashResultView` : changerait le socle de task-507 et ses
  consommateurs à venir (task-516+) — suggestion pour la revue ;
- helpers de test partagés `SignedInAsync` / `Code` : hors du diff ;
- routes de `contract_impact` déduites du catalogue : refonte plus large que la task ;
- en-têtes et dossiers lus en parallèle : changerait l'ordre des refus ;
- retirer les simulations du test 0 / 51 : elles sont la preuve que seul le plafond refuse (consigne
  `test-de-rejet-attribuable`).

### Vérification

- Commit `eceab8b` poussé sur `feat/task-515-mcp-supprimer-et-restaurer` ; vert marqué (`green.py mark --by develop`).

- `dotnet build HealthPlatform.Api.Mcp.sln` : 0 erreur, 0 avertissement.
- `dotnet test HealthPlatform.Api.Mcp.sln` : **576 / 576** (dont 20 tests Corbeille), après la passe qualité.

### Auto-contrôle DoD

- [x] Build et tests d'api-mcp verts
- [x] Bout en bout `delete_messages` depuis INBOX : une action `Trash` (6) avec les uids dédoublonnés, `done` et `undo`
      lus — route `bulk-actions` (voir l'écart ci-dessus). Vu rouge (T5, T12)
- [x] Corbeille par rôle, nom quelconque (`Poubelle`) → `already_in_trash`, aucune écriture. Vu rouge (T1, T2)
- [x] 51 uids (et 0) → `too_many_messages`, seul le chemin d'accès appelé. Vu rouge (T3)
- [x] Bout en bout `restore_messages` : `Move` (5) de la Corbeille vers INBOX, `done` lu. Vu rouge (T6)
- [x] Échec partiel → `failed` avec uids et raisons. Vu rouge (T4)
- [x] Niveau `read` → `write_not_granted` (les deux outils). Vu rouge (T11)
- [x] Tests unitaires : Corbeille par rôle (même imbriquée, rôle en chaîne), `undo` (ordre, nul, en-tête manquant)
- [x] README : les deux outils « livré », sans effacement définitif

### Reprise 1 — corrections du passage 1 de la revue anticipée

Commit `3e539bb` (api-mcp). Serena : non utilisé (api-mcp hors périmètre), git grep.

- **B1** — nouveau test d'intégration `RestoreMessages_ToAChosenFolder_SendsItAsTheTarget_AndSaysHowToUndoFromThatFolder` :
  `targetFolderPath == "Archives"` dans le corps envoyé ; `undo.tool == delete_messages`, `fromFolder == "Archives"`,
  `toFolder == "Poubelle"`, `steps` contient `folder « Archives »`, objet du message restauré.
- **D1** — `PrepareAsync` cherche la Corbeille par `TrashOf` : les tests unitaires « Corbeille imbriquée / par rôle » couvrent
  désormais le code de production.
- **D2** — nouveau test d'intégration `TheTrashTools_OnAMailboxWithoutATrash_AreRefused_WithoutWriting` (les deux outils) : boîte
  sans dossier de rôle \Trash (un dossier nommé « Trash » présent) → `not_found`, aucune écriture.

Preuves rouges (mutation, fichier restauré et binaire recompilé avant le marquage) :

| # | Mutation | Test rouge |
|---|---|---|
| M1 | `targetFolder` remplacé par `"INBOX"` dans la requête de restauration | `RestoreMessages_ToAChosenFolder_…` |
| M2 | `FromFolder` / `ToFolder` inversés dans l'`UndoTarget` de la restauration | `RestoreMessages_ToAChosenFolder_…` |
| M3 | boîte sans Corbeille admise (dernier dossier pris à sa place) | `TheTrashTools_OnAMailboxWithoutATrash_…` (2 cas) |

Vérification : build 0 erreur ; `dotnet test` **579 / 579** ; vert marqué (`3e539bb`).

## E2E log

**E2E : skipped** — aucune voie touchée (task limitée à `api-mcp`, sans voie e2e ; ni api-mail, ni client-mobile, ni client-angular,
ni dtos-mss). Filet de la règle 1b : tests d'intégration d'api-mcp (pile HTTP MCP réelle, api-mail simulé).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer` (Opus 5.5), diff `origin/develop...eceab8b` d'api-mcp + `contract_impact.py` (a4f431a).
Serena : indisponible (api-mcp hors périmètre ; contrat d'api-mail vérifié par lecture directe), repli git grep.

Contrats (4c) — `contract_impact.py check` :
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact

Contrat local vérifié contre api-mail : `BulkMailActionType` Move 5 / Trash 6 sérialisé en nombre, champs et codes de raison
identiques, refus serveur d'une mise à la Corbeille depuis la Corbeille. Règle 14 : `bulk-actions` classé écriture par la garde du
canal assistant d'api-mail, chaque message tracé au nom de la personne. Règle 7c.5 : aucun effacement définitif possible.
Écart de route (`bulk-actions` au lieu de `DELETE …/emails/bulk`) : justifié, à signaler au HAG.

Règle 1b : 11 comportements prouvés (T1–T12, voir Develop log) ; manquants ci-dessous.

#### À corriger par la reprise

- **B1** — `TrashTools.cs:73-74` : `restore_messages` vers un dossier choisi (`targetFolder` ≠ INBOX) et le `undo` de la
  restauration (`fromFolder`, `toFolder`, argument `folder`) ne sont affirmés par aucun test d'intégration. Deux mutations restent
  vertes : `targetFolder` remplacé par `"INBOX"` dans l'appel à `RunAsync` ; `FromFolder` / `ToFolder` inversés dans l'`UndoTarget`.
  Attendu : test d'intégration `restore_messages(targetFolder = "Archives")` affirmant `targetFolderPath == "Archives"` dans le
  corps envoyé, `undo.fromFolder == "Archives"`, `undo.toFolder == "Poubelle"`, `steps` contenant `folder « Archives »` ; vu rouge
  par les deux mutations, preuve au Develop log.
- **D1** (même passe) — `TrashTools.cs:113` : `TrashOf` n'est appelée que par les tests ; `PrepareAsync` cherche la Corbeille
  autrement. La faire appeler par `PrepareAsync`, pour que ses tests unitaires couvrent le code de production.
- **D2** (même passe) — boîte sans Corbeille connue → `not_found` sans écriture : comportement affirmé au seul Develop log. Test
  d'intégration, vu rouge.

#### Arbitrage humain

- Aucun bloquant. À signaler dans la PR : l'écart de route de la DoD (`POST api/v1/mail/bulk-actions` au lieu de
  `DELETE …/emails/bulk`), recommandé par la forge et par la revue.

#### Suggestions (non bloquantes)

- Message dédié quand la boîte n'a pas de Corbeille (aujourd'hui le `not_found` générique).
- `enum_members` : un membre implicite qui suit une sentinelle négative au milieu d'une énumération reçoit une valeur fausse (aucune
  énumération suivie n'a cette forme).

### Passage 2 (revue anticipée) — APPROVED

**approved at** : api-mcp `3e539bb`. Relecteur : sous-agent `reviewer` (Opus 5.5), diff de la reprise `eceab8b..3e539bb` lu en premier,
puis `origin/develop...HEAD`. Serena : indisponible (api-mcp hors périmètre), repli git grep.

- La reprise n'a rien cassé : `TrashOf` sur une liste déjà aplatie rend le même dossier (doublons sans effet, ordre et filtre inchangés),
  aucun autre appelant ; stub `FoldersWithoutTrash` nouveau, aucun stub existant modifié.
- B1, D1, D2 corrigés et prouvés (M1, M2, M3). Règle 1b : 13 comportements, chacun son test d'intégration et sa preuve rouge.
- Contrats (4c) : api-mcp, client-mobile, client-angular — aucun impact.
- ⚠️ Suggestion : `TrashOf` réaplatit une liste déjà plate (coût négligeable) ; documenter ou chercher sur l'arbre brut.
- Arbitrage à signaler dans la PR : écart de route de la DoD (`POST api/v1/mail/bulk-actions` au lieu de `DELETE …/emails/bulk`).

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/12 — label `awaiting-human-merge`

### Validation finale — APPROVED

- Build + tests : vert de /develop réutilisé (`3e539bb`, 579 / 579) ; branche à jour avec `origin/develop`.
- Diff depuis l'approbation (`3e539bb`) : vide (ni Sonar ni lint sur api-mcp) — rien à relire.
- DoD : tous les points cochés (Develop log) ; écart de route signalé dans la PR (arbitrage au merge).
- E2E : skipped, aucune voie. Qualité : /sonar skipped — api-mail non touché.

## Timings

*(généré par `tools/timing/report.sh --task task-515 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 7.8 s | — | — | — | branche api-mcp |
| /develop | ok | 5 min 11 s | 5 (54 s) | 2 (3 min 20 s) | — | api-mcp 5B/2T, reprise 1 |
| /review-code | ok | 1 min 05 s | — | — | — | — |
| /e2e | skipped | 0.2 s | — | — | — | aucune voie (api-mcp seul) |
| /review | ok | 34 s | — | — | — | PR api-mcp #12 |
| /tech-writer | ok | 41 s | — | — | — | E026 v0.13 F010 |
| **Total cycle** | | **7 min 40 s** | **5 (54 s)** | **2 (3 min 20 s)** | **0 (0.0 s)** | |

## Merged

- **Date** : 2026-12-11, par `/merge task-515 --i-tested` (test manuel attesté par l'humain).
- `api-mcp` : PR #12 squash-mergée → `0136a0b` sur `develop`. Label `awaiting-human-merge` retiré, branche
  `feat/task-515-mcp-supprimer-et-restaurer` supprimée (distante et locale).
- **Avant le merge** : la PR était en conflit après les merges de task-513 (#13) puis task-514 (#11). Deux fusions
  d'`origin/develop` dans la branche (`0a47598`, `a97f00f`), conflits `README.md` et `ApiMail/ApiMailClient.cs`
  résolus en gardant les deux côtés ; build vert, suite complète 691/691 sur le code fusionné.
- CI `develop` : aucun workflow sur api-mcp, rien à attendre.
- Staging : aucune branche staging (task lancée par `/start`, pas par `/forge`).
