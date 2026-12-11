# todo-task-511 — Serveur MCP messagerie : lire un fil, vue d'ensemble de la boîte

**Repos**: api-mcp
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4). Besoins B1 (tri du
> matin) et B7 (comprendre un échange).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/ThreadTools.cs`,
> `Tools/Views/ThreadViews.cs`, `Integration/ThreadToolsTests.cs`, `Infrastructure/Stubs.Thread.cs`.

## Objectif

Le médecin demande « résume l'échange avec l'hôpital sur ce patient » ou « où en est ma boîte ce matin ? ». Le
modèle obtient en un appel tous les messages d'un fil, ou les compteurs de toute la boîte, au lieu de les
reconstituer dossier par dossier.

## Règles métier

1. **`get_thread(mailbox, folder, uid)`** rend les en-têtes de **tous les messages du fil**, du plus ancien au plus
   récent. Chaque message porte son dossier et son `uid`, utilisables par `read_message` : un fil traverse en
   général la boîte de réception et « Envoyés ». Les champs sont ceux de `list_messages`, délégataire compris
   (task-496).
2. **Le fil ne marque rien comme lu.** Il passe par `GET api/v1/Mail/thread/{messageId}`, jamais par
   `GET conversation/{id}`, dont la page 1 marque les messages comme lus (RG-E026-06). Aucun contenu n'est rendu :
   le modèle lit chaque message par `read_message`, qui le trace.
3. **Fil borné** : 50 messages au plus, les plus récents. Le résultat dit si des messages plus anciens existent.
4. **`get_mailbox_overview(mailbox)`** rend :
   - par dossier : le nombre de messages, de non lus et d'« à traiter » ;
   - les compteurs de travail de la boîte : à traiter, pour moi, biologies en attente d'acquittement, non assignés.

   Les dossiers virtuels (brouillons, étiquettes) en sont exclus, comme dans `list_folders`.
5. Descriptions : la mise en garde `UntrustedData` sur les objets et les expéditeurs, les plafonds en chiffres, la
   provenance des arguments.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `get_thread` : api-mail simulé rend un fil de 3 messages sur deux
      dossiers ; l'outil les rend dans l'ordre chronologique, avec dossier et `uid` ; aucune route
      `conversation/` n'est appelée (journaux du WireMock). Vu rouge (règle 1b) *(règles 1, 2)*
- [ ] Test d'intégration : un fil de 60 messages est rendu sur les 50 plus récents, avec l'indication qu'il en
      reste *(règle 3)*
- [ ] Test d'intégration : message introuvable (404 d'api-mail) → erreur claire *(règle 1)*
- [ ] Test d'intégration de bout en bout de `get_mailbox_overview` : les compteurs d'api-mail simulé sont lus dans
      la sortie structurée, dossiers virtuels exclus. Vu rouge *(règle 4)*
- [ ] Annotations : `ReadOnly`, `Idempotent`, non `Destructive`, non `OpenWorld` ; schéma de sortie publié
- [ ] Test : les deux outils sont refusés (`access_not_granted`) sur une boîte au niveau `none` (garde de task-507)
- [ ] README d'api-mcp : les deux outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture seule » ou plus, boîte de test.

1. Choisir un message qui a reçu une réponse. Demander « montre-moi tout l'échange » : la liste couvre les messages
   reçus et envoyés, dans l'ordre.
2. « Résume cet échange » : l'assistant lit les messages un par un, et chaque lecture apparaît dans le journal de la
   boîte, à votre nom, via l'assistant IA.
3. Dans l'application, ces messages sont toujours non lus.
4. « Où en est ma boîte ? » : non lus et « à traiter » par dossier, et compteurs de travail.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — les en-têtes ne portent pas l'INS
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture » au moins (tasks 507 et 508) ; règle 14 inchangée
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : le fil et les compteurs sont des lectures d'en-têtes, sans trace, comme dans l'application. Le
  contenu n'est rendu que par `read_message`, tracé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : inchangée — mêmes données que `list_messages`

## Notes techniques (orientations pour /develop, non contractuelles)

- Vérifier ce que rend `MailThreadInfoDto`. S'il ne donne que des Message-ID, résoudre dossier et `uid` par les
  en-têtes. Si ce n'est pas possible sans nouvelle route d'api-mail, écrire `questions/task-511.md` : une route
  d'api-mail sortirait la task du seul dépôt api-mcp.
- Le `messageId` du fil se lit dans les en-têtes du message de départ (`GetHeadersAsync`).
- Compteurs : `GET api/v1/Mail/folders` et `GET api/v1/dashboard/work-counters`, routes posées par task-507 (C6).

## Branches
- `api-mcp` (pushed) : feat/task-511-mcp-lire-un-fil-et-vue-d-ensemble-de-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-511-mcp-lire-un-fil-et-vue-d-ensemble-de-la

## Develop log

- Repos touched : api-mcp (seul dépôt listé). Aucune route d'api-mail ajoutée : `MailThreadItemDto` porte déjà `Uid` et
  `FolderPath`, le Message-ID se lit dans l'en-tête (`MailDto.MessageId`).
- DTOs published : no DTO change — Interop published : no interop change
- Commits api-mcp :
  - `d31c062` feat(mcp): get_thread et get_mailbox_overview — lire un fil, vue d'ensemble de la boîte (task-511)
  - `329fa8e` refactor(mcp): simplify pass (/simplify) — task-511
- Ce qui change :
  - `Tools/ThreadTools.cs` : `get_thread(mailbox, folder, uid)` lit l'en-tête du message (404 → `not_found`), puis
    `GET api/v1/Mail/thread/{messageId}` (jamais `conversation/`), trie du plus ancien au plus récent, garde les 50 plus
    récents (`total`, `hasOlder`, `olderCount`), lit les en-têtes par la route de `list_messages`.
    `get_mailbox_overview(mailbox)` : `GET api/v1/Mail/folders` (dossiers virtuels exclus, `toHandle` par dossier) et
    `GET api/v1/dashboard/work-counters`. Annotations `ReadOnly`, `Idempotent`, non `Destructive`, non `OpenWorld` ;
    `UseStructuredContent` + `OutputSchemaType` publient le schéma de sortie.
  - `Tools/Views/ThreadViews.cs`, contrats locaux (`ApiMailThread`, `ApiThreadItem`, `ApiWorkCounters`…,
    `ApiMailHeader.MessageId`, `ApiFolder.ToHandleCount`), `ApiMailRoutes.Thread`, `ApiMailClient`, instructions du
    serveur, README (deux outils « livré »).
- Tests (règle 1b, vraie pile HTTP MCP, api-mail simulé par WireMock) — `Integration/ThreadToolsTests.cs` :
  - `GetThread_ReturnsEveryMessageOfTheThread_OldestFirst_WithFolderAndUid_WithoutTheConversationRoute` (règles 1, 2)
  - `GetThread_OfSixtyMessages_ReturnsTheFiftyMostRecent_AndSaysOlderOnesExist` (règle 3)
  - `GetThread_OfAMessageThatNoLongerExists_IsAClearNotFoundError` (règle 1)
  - `GetMailboxOverview_ReadsTheFolderAndWorkCounters_WithoutVirtualFolders`, `GetMailboxOverview_WithoutAssignment_LeavesUnassignedNull` (règle 4)
  - `BothTools_OnAMailboxAtLevelNone_AreRefused` (×2, garde de task-507)
  - `BothTools_AreReadOnlyIdempotentClosed_AndPublishTheirOutputSchema` (×2, annotations, schéma, descriptions)
  - `MailToolsTests.EveryTool_Succeeds_AndCallsExactlyTheExpectedReadRoutesOfApiMail` étendu aux deux outils et à leurs routes.
- Preuves rouges : les 9 tests rouges avant le code (`Unknown tool`). Mutations, chacune vue rouge sur l'assertion visée
  puis restaurée :
  - M1 tri chronologique retiré → test règles 1-2 rouge (ordre) ;
  - M2 plafond retiré → test des 60 messages rouge ;
  - M3 404 avalé (en-tête de départ fabriqué) → test 404 rouge (route du fil appelée) ;
  - M4 route `conversation/` au lieu de `thread/` → refusée par la garde du catalogue, deux tests du fil rouges ;
  - M5 `toHandle` à nul → test de la vue d'ensemble rouge ;
  - M6 dossiers virtuels gardés → test de la vue d'ensemble rouge (liste des chemins) ;
  - M7 « non assignés » lu sur « à traiter » → deux tests de la vue d'ensemble rouges.
- contract_impact (Step 4c) : `api-mcp : aucun impact`, `client-mobile : aucun impact`, `client-angular : aucun impact`
  (avertissements de lecture tolérante préexistants, sans effet). La surface d'api-mcp couvre désormais le fil
  (`MailThreadInfoDto`, `MailThreadItemDto`, route `GET api/v1/mail/thread/{}`), `MailDto.messageid`,
  `FolderDto.tohandlecount` et les compteurs de travail (`DashboardWorkCountersDto`…, route `work-counters`) :
  `RECORD_TO_DTO`, `BUILT_ROUTES` et banc de test complétés, test de surface ajouté (35 tests OK).
- Local build / test : ✓ api-mcp — build 0 erreur, 442/442 (après la passe qualité)
- Passe qualité (/simplify) :
  - Applied & committed : api-mcp: 4 fichiers (`329fa8e`) — mises en garde des descriptions partagées avec `MailTools`,
    lecture des en-têtes par dossier mise en commun (`ApiMailClient.GetHeadersByFolderAsync`, utilisée aussi par
    `search_messages`), en-tête de départ non relu, `TakeLast`, conversion des compteurs homogène.
  - Écarté : appels parallèles (session du médecin non sûre en concurrence), route de fil enrichie (hors dépôt),
    factorisation des helpers de test (hors diff).
- Contrôle mécanique §Q 2b : 1 S125 dans un commentaire, réécrit avant le commit (`conventions/csharp.md` : 46).
- Serena : non utilisé (api-mcp hors périmètre de Serena), recherche par grep.
- DOD self-check : 7/7 — build et tests verts ; tests d'intégration fil, plafond, 404, vue d'ensemble, refus `none`,
  annotations et schéma présents ; README à jour.
- Green marked : api-mcp (`Tools/green/green.py`, `329fa8eb`)
- Next step : /review task-511 --code

### Reprise 1 après /review

- **B1** — `test_surface_covers_the_thread_and_the_work_counters` lisait l'api-mcp extrait sans garde : rouge
  (`KeyError: 'MailThreadItemDto'`) sur tout couloir sans task-511. Correctif : `skipTest` quand `ApiMailRoutes.cs` n'a pas
  `static string Thread(`, sur le modèle de task-512. Preuve : fichiers d'api-mcp d'`origin/develop` posés à la place →
  `FAILED (errors=1)` avant, `OK (skipped=1)` après ; branche task-511 → `ok`. Fichiers restaurés.
- **B1, même mécanisme trouvé en corrigeant** — task-510 (autre couloir) avait déclaré `ToHandlePage` dans `BUILT_ROUTES`
  (méthode obligatoire) : depuis sa fusion sur develop, `contract_impact.py check` sortait en **2** sur tout couloir dont
  api-mcp n'a pas la méthode, donc ici aussi (« ApiMailRoutes.ToHandlePage() introuvable »). Correctif : `ToHandlePage`
  passe dans `BUILT_ROUTES_IF_PRESENT`, et son test de surface reçoit la même garde. Vu : `check` exit 2 avant, 0 après.
  Suite de l'outil : 38 tests OK (2 sautés : task-510, task-512, attendus sur ce couloir).
- **B2** — branche du message de départ prouvée par deux tests d'intégration :
  - `GetThread_OfAMessageWithoutMessageId_ReturnsItAlone_WithoutCallingTheThreadRoute` — mutation M8 (garde
    `IsNullOrWhiteSpace(start.MessageId)` retirée) : rouge (`IsError` : `MessageId` nul,
    `Uri.EscapeDataString(null)` lève dans `ApiMailRoutes.Thread` — explication corrigée au passage 2 de la revue) ;
  - `GetThread_WhenApiMailThreadLacksTheStartMessage_StillReturnsIt_InChronologicalOrder` — mutation M9 (`.Append(start)`
    retiré) : rouge (collections différentes), et le test précédent aussi (collection vide). Restauré.
- Suggestions appliquées : date du départ = `SentDate` (comme les messages du fil) ; description de `get_thread` : un message
  supprimé entre-temps est omis ; doc de `GetHeadersByFolderAsync` corrigée ; le test du fil de 3 messages affirme les
  chemins d'en-têtes exacts (`INBOX/emails/10`, `INBOX/emails/12`, `Sent/emails/4`).
- Auto-contrôle du correctif : seul `contract_impact.py` lit `BUILT_ROUTES` (`mcp_impact.py` le réexporte) ; sur la branche
  de task-510 la méthode existe et la route reste lue.
- Prévention (règle d'or) : la règle « une route d'une task en cours va dans `BUILT_ROUTES_IF_PRESENT`, et son test de
  surface porte une garde » est écrite en tête de `BUILT_ROUTES` (`contract_impact.py`), là où la prochaine task l'écrira.
- Commit api-mcp : `3237dfa` test(mcp): get_thread — message sans Message-ID et départ absent du fil prouvés. Build vert,
  suite 444/444. Passe qualité : non rejouée (reprise de tests et de doc, aucun code nouveau à simplifier).
- Green marked : api-mcp (`3237dfa7`). Next step : /review task-511 --code

## E2E log

**E2E : skipped** — aucune voie touchée (repos touchés : api-mcp ; ni api-mail, ni dtos-mss, ni client-mobile, ni
client-angular). `/e2e` n'a pas de voie api-mcp : le filet de la règle 1b passe par les tests d'intégration d'api-mcp.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : sub-agent `reviewer` (indépendant), diff api-mcp `origin/develop...329fa8e` + `Tools/contracts/*` (9b7cdfc, 624eaf2).
- contract_impact (4c) : `api-mcp : aucun impact` — `client-mobile : aucun impact` — `client-angular : aucun impact`.
- E2E (4b) : aucune voie touchée (api-mcp seul), pas de parcours médecin dans la DOD.
- Serena : non utilisé (api-mcp hors périmètre de Serena), repli git grep (5 recherches).
- Règle 1b — comportement → test → preuve rouge :
  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | fil complet, chronologique, dossier + uid, délégataire, sans `conversation/` (règles 1, 2) | `GetThread_ReturnsEveryMessageOfTheThread_OldestFirst_…` | rouge avant le code, M1, M4 |
  | plafond 50, `hasOlder`/`olderCount` (règle 3) | `GetThread_OfSixtyMessages_…` | M2 |
  | 404 → `not_found`, fil non demandé | `GetThread_OfAMessageThatNoLongerExists_…` | M3 |
  | vue d'ensemble, virtuels exclus, `toHandle` (règle 4) | `GetMailboxOverview_ReadsTheFolderAndWorkCounters_…` | M5, M6, M7 |
  | `unassigned` nul | `GetMailboxOverview_WithoutAssignment_LeavesUnassignedNull` | M7 |
  | refus niveau `none` | `BothTools_OnAMailboxAtLevelNone_AreRefused` | rouge avant le code |
  | annotations + schéma | `BothTools_AreReadOnlyIdempotentClosed_…` | rouge avant le code |
  | **message sans Message-ID → fil réduit au départ, route du fil non appelée** | **aucun** | **manque (B2)** |
  | **départ absent du fil d'api-mail → rendu quand même** | **aucun** | **manque (B2)** |

#### À corriger par la reprise
- **B1** `Tools/contracts/test_mcp_impact.py` — `test_surface_covers_the_thread_and_the_work_counters` lit l'api-mcp extrait : rouge
  (`KeyError: 'MailThreadItemDto'`) sur tout couloir dont `Api/Mcp` n'est pas sur la branche de task-511. Ajouter la garde
  `skipTest` sur le modèle de task-512 (absence de `static string Thread(` dans `ApiMailRoutes.cs`) ; vu sauté sans task-511,
  vert avec.
- **B2** `ThreadTools.cs` (garde `IsNullOrWhiteSpace(start.MessageId)`, `.Append(start)`) — deux comportements sans test
  d'intégration (règle 1b) : (a) en-tête sans `messageId` → un seul message rendu, route du fil non appelée ; (b) fil d'api-mail
  sans le message de départ → départ rendu à sa place chronologique. Chacun vu rouge par mutation.
- Dans la même passe (suggestions retenues) :
  - aligner la date du départ sur celle des messages du fil (`SentDate` seule), cohérente avec B2 ;
  - message dont l'en-tête manque : l'omission est silencieuse alors que `total` le compte. Le dire dans la description
    de `get_thread` ;
  - doc de `ApiMailClient.GetHeadersByFolderAsync` : retirer « chaque dossier dans l'ordre reçu » (rend un dictionnaire) ;
  - test du fil de 3 messages : affirmer les chemins d'en-têtes exacts (`/Sent/emails/4`, `/INBOX/emails/10`).

#### Arbitrage humain
- aucun

### Passage 2 (revue anticipée) — APPROVED

- approved at : **api-mcp `3237dfa`** ; plan de contrôle : `Tools/contracts/*` du commit de la reprise 1.
- Relecteur : sub-agent `reviewer`, diff de la reprise lu en premier (`329fa8e..3237dfa` + `Tools/contracts`).
- contract_impact (4c) : `api-mcp : aucun impact` — `client-mobile : aucun impact` — `client-angular : aucun impact` (exit 0).
- B1 corrigé (gardes `skipTest`, et `ToHandlePage` de task-510 passé en route facultative) ; B2 corrigé (M8, M9). Aucune récidive.
- Serena : indisponible (api-mcp hors périmètre), repli git grep (7 recherches).
- Suggestions non bloquantes (vers la PR) :
  1. `ThreadTools.cs:39` — un message de départ **sans `SentDate`** se trie en tête (`DateTime.MinValue`) : dans un fil de plus
     de 50 messages, `TakeLast(50)` l'écarte, et `get_thread` ne rend pas le message demandé. Introduit par la reprise 1
     (alignement sur `SentDate` ; le repli sur `ArrivalDate` le plaçait parmi les récents). Rare, et déjà vrai pour les
     messages d'api-mail sans date. Correctif possible : toujours garder le départ dans `kept`, ou trier les dates nulles en fin.
  2. `contract_impact.py` — rien n'impose qu'une entrée de `BUILT_ROUTES_IF_PRESENT` remonte dans `BUILT_ROUTES` au merge : la
     garde « déclaration périmée » ne protège plus `Thread` ni `ToHandlePage` tant qu'elles y restent. Piste : un test qui
     échoue quand une méthode de `BUILT_ROUTES_IF_PRESENT` existe déjà sur `origin/develop` d'api-mcp, ou une étape de `/merge`.
  3. Explication de M8 dans le Develop log inexacte — corrigée.

#### Arbitrage humain
- aucun

### Validation finale — APPROVED

- Build + tests : vert de /develop réutilisé (api-mcp `3237dfa7`, `Tools/green/green.py check`) — 444/444.
- Diff depuis l'approbation : aucun (`3237dfa..HEAD` vide) ; `origin/develop` n'a pas avancé, pas de fusion.
- DOD : 7/7 — build et tests verts ; tests d'intégration fil (règles 1, 2), plafond (règle 3), 404, vue d'ensemble
  (règle 4), annotations + schéma de sortie, refus au niveau `none` ; README « livré ».
- 4a (règle 1b) : table du passage 1, complétée au passage 2 (M8, M9) — aucun comportement sans test vu rouge.
- 4b : aucune voie touchée, `## E2E log` skipped.
- 4c : `api-mcp : aucun impact` — `client-mobile : aucun impact` — `client-angular : aucun impact` (exit 0).
- Sonar : skipped — api-mail non touché.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/8 [awaiting-human-merge]

## Timings

*(généré par `tools/timing/report.sh --task task-511 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 54 s | — | — | — | — |
| /develop | ok | 6 min 17 s | 3 (26 s) | 7 (8 min 42 s) | — | api-mcp 3B/7T |
| /review-code | ok | 1 min 53 s | — | — | — | — |
| /e2e | skipped | 5.8 s | — | — | — | aucune voie touchée (api-mcp) |
| /review | ok | 43 s | — | — | — | — |
| /tech-writer | ok | 1 min 19 s | — | — | — | — |
| **Total cycle** | | **11 min 14 s** | **3 (26 s)** | **7 (8 min 42 s)** | **0 (0.0 s)** | |

## Merged

- **Date** : 2026-12-11 (`/merge task-511 --i-tested`, déclenché par l'humain)
- `api-mcp` : PR [#8](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/8) squash-mergée → `c2e54ec5` sur `develop` ; label `awaiting-human-merge` retiré ; branche `feat/task-511-…` supprimée (distante et locale)
- CI `develop` : aucun workflow GitHub Actions sur api-mcp (aucun run à vérifier)
- Staging : aucune branche `forge/staging-*` (task lancée par `/start`, hors run `/forge`)
