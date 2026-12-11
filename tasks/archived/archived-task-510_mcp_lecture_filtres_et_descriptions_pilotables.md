# todo-task-510 — Serveur MCP messagerie : lecture filtrée et descriptions qu'un modèle sait piloter

**Repos**: api-mcp
**Couloir**: forge-1
**Reprises**: 2
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§§ 3.1, 4). Besoins B1
> (tri du matin), B5 (suivi de ce qui est à traiter) et B6 (retrouver).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Seule task du lot qui modifie `Tools/MailTools.cs` et
> `Tools/ToolViews.cs` (C7). Aucune autre task de la vague 2 ne touche ces fichiers.

## Objectif

Le modèle trouve en un appel ce que le médecin demande (« les non lus depuis hier », « les biologies anormales de
la semaine », « ce qui reste à traiter »), au lieu de tout lister puis de trier lui-même. Les cinq outils existants
disent en chiffres leurs plafonds, et décrivent la forme de leur résultat.

## Règles métier

1. **`list_messages` gagne des filtres** :
   - `filter` : `all` (défaut), `unread`, `important` ou `toHandle` ;
   - `since` et `until` : dates ISO 8601, facultatives.

   Le résultat reste paginé, du plus récent au plus ancien.
2. **`search_messages` gagne des filtres**, tous facultatifs et combinables :
   - `from` (adresse ou nom de l'expéditeur), `patientName`, `since`, `until` ;
   - `unreadOnly`, `importantOnly`, `hasAttachments`, `hasMedicalDocuments`, `hasBiology`, `abnormalBiology`.

   Les filtres sont ceux de `POST api/v1/Search/semantic`. `query` devient facultatif quand au moins un filtre est
   donné.
3. **`abnormalBiology` ne rend que ce que le laboratoire a marqué anormal** : c'est le filtre d'api-mail
   `HasAbnormalBiology`. L'outil ne déduit jamais une anomalie (garde-fou du 2026-10-26, task-392). La description
   le dit.
4. **Descriptions pilotables** : chaque description des cinq outils dit :
   - ses plafonds en chiffres (taille de page, nombre de résultats) ;
   - qu'un `uid` n'est unique que dans son dossier ;
   - d'où vient chaque argument ;
   - la forme du résultat.
5. **Sortie décrite** : les cinq outils publient un schéma de sortie (`UseStructuredContent`, `OutputSchemaType`).
6. **Rien ne change au comportement de lecture** : aucune lecture ne marque un message comme lu (RG-E026-06), et les
   listes ne rendent jamais de contenu (RG-E026-05). Les mises en garde `UntrustedData` / `UntrustedContent` sont
   conservées.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `list_messages` avec `filter: unread` et `since` : api-mail simulé
      reçoit la requête filtrée attendue (corps lu dans les journaux du WireMock) et l'outil rend les seuls messages
      rendus par api-mail. Vu rouge (règle 1b) *(règle 1)*
- [ ] Test d'intégration de `list_messages` avec `filter: toHandle` : la route d'api-mail utilisée par la vue
      « À traiter » de l'application est appelée, et son résultat rendu *(règle 1)*
- [ ] Test d'intégration de `search_messages` sans `query`, avec `abnormalBiology: true` et `since` : le corps
      envoyé porte `HasAbnormalBiology = true` et la date, et l'ordre de pertinence est conservé. Vu rouge *(règles 2, 3)*
- [ ] Test d'intégration : `search_messages` sans `query` ni filtre rend une erreur claire, sans appel à api-mail
      *(règle 2)*
- [ ] Test d'intégration de `tools/list` : chaque outil de lecture publie un `outputSchema`, et sa description
      contient ses plafonds en chiffres *(règles 4, 5)*
- [ ] Tests unitaires : traduction de chaque filtre vers la requête d'api-mail, et dates invalides refusées
- [ ] Les tests existants des cinq outils restent verts *(règle 6)*
- [ ] README d'api-mcp : `list_messages` et `search_messages` marqués avec leurs filtres

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture seule » ou plus, et une boîte de test garnie (la
boîte du bac à sable, aucune donnée réelle).

1. « Quels messages non lus depuis hier ? » : l'assistant appelle `list_messages` (filtre `unread`, `since`) et
   rend la liste, sans contenu.
2. « Y a-t-il des biologies anormales cette semaine ? » : un seul appel `search_messages` avec `abnormalBiology`.
   Seuls les messages que le laboratoire a marqués anormaux apparaissent.
3. « Qu'est-ce qui reste à traiter ? » : `list_messages` avec `toHandle`.
4. Vérifier dans l'application que ces messages sont toujours non lus.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — le filtre patient passe par le nom, jamais par l'INS
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : inchangées. Niveau « lecture » au moins, garde de task-507 et task-508
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : recherches tracées `MailSearch` par api-mail, au nom de la personne, via l'assistant
  (task-508), `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun — l'anomalie biologique est l'indicateur du laboratoire, jamais une déduction
- **Hébergement HDS** : api-mcp dans l'environnement HDS ; flux vers l'éditeur du client IA inchangé (en-têtes)
- **AIPD / impact RGPD** : inchangée

## Notes techniques (orientations pour /develop, non contractuelles)

- Les champs de filtre de la requête de recherche sont posés par task-507 (C6). Sinon, les ajouter dans
  `ApiMailContracts.cs` : c'est le seul ajout toléré hors des fichiers de la task.
- Le filtre `unread` / `important` de `list_messages` peut passer par la recherche restreinte au dossier
  (`FolderPath`, `StatusFilters`), en gardant l'ordre chronologique.
- `toHandle` : trouver la route que sert la vue « À traiter » de l'application. Si api-mail n'en expose aucune
  réutilisable, retirer ce filtre et le dire dans le Develop log. Ce n'est pas un motif d'arrêt : le prompt
  `suivi_a_traiter` (task-509) dégrade alors vers la proposition.

## Branches
- `api-mcp` (pushed) : feat/task-510-mcp-lecture-filtres-et-descriptions — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-510-mcp-lecture-filtres-et-descriptions

## Develop log

- Repos touched : api-mcp
- DTOs published : no DTO change · Interop published : no interop change
- Serena : non utilisé (api-mcp hors périmètre de Serena), repli git grep
- Commits :
  - api-mcp : e4a2a83 feat(mcp): lecture filtrée et descriptions pilotables (task-510)
  - api-mcp : df9b8f4 refactor(mcp): simplify pass (/simplify) — task-510
- **Règle 1 — `list_messages`** : `filter` (`all`, `unread`, `important`, `toHandle`), `since`, `until`, `offset`.
  - `unread` / `important` / période : `POST api/v1/Search/semantic` restreint au dossier, sans termes, `StatusFilters`
    (`IsRead=false` / `IsImportant=true`, ce dernier = `IsFlagged` côté api-mail) et `DateFilters`. Pagination par
    `offset` / `nextOffset` (la réponse tronquée dit qu'il y a une suite). Le dossier n'est plus listé en entier.
  - `toHandle` : **la route existe**, `GET api/v1/Mail/folders/{dossier}/emails/to-handle/page` (`MailHandlingController`,
    task-454), celle de la tuile et de la vue « À traiter » du mobile (`getToHandlePage`). Ajoutée au catalogue de
    `ApiMailRoutes` (GET, lecture). Page = `offset / limit + 1`, donc `offset` multiple de `limit` ; pas de période
    (la route n'en a pas) : refus clair.
- **Règle 2 — `search_messages`** : `from` → `FieldFilters.FromAddress` (api-mail le cherche dans l'adresse **et** le
  nom), `patientName` → `FieldFilters.PatientLastName` (jamais l'INS), `since` / `until` → `DateFilters`,
  `unreadOnly` / `importantOnly` → `StatusFilters`, `hasAttachments` / `hasMedicalDocuments` / `hasBiology` →
  `ContentFilters`. `query` facultatif dès qu'un filtre est donné ; sans les deux : `invalid_argument`, sans appel.
- **Règle 3** : `abnormalBiology` → `ContentFilters.HasAbnormalBiology = true`, l'indicateur du laboratoire (task-443).
  Les critères « seulement » (`unreadOnly`, `importantOnly`, `abnormalBiology`) ne filtrent qu'à vrai : faux ne demande
  jamais l'inverse. La description dit que l'absence d'un message ne prouve pas un résultat normal.
- **Règle 4** : chaque description dit ses plafonds **configurés** en chiffres. Un attribut ne porte qu'une constante :
  repères `{maxPageSize}` / `{maxSearchResults}` / `{maxBodyLength}` remplacés au démarrage
  (`ToolDescriptions`, `IPostConfigureOptions<McpServerOptions>`), par la valeur que `MailTools.Clamp` applique. Le test
  d'intégration lit `3` et `5`, les plafonds du banc, pas les valeurs par défaut. Plus : portée d'un `uid` (unique dans
  son dossier), origine de chaque argument, forme du résultat.
- **Règle 5** : `UseStructuredContent = true` + `OutputSchemaType` sur les cinq outils ; `tools/list` publie un
  `outputSchema` pour chacun.
- **Règle 6** : aucune route d'état de lecture ajoutée ; les listes ne rendent que des en-têtes ; `UntrustedData` /
  `UntrustedContent` conservés. Les tests existants des cinq outils restent verts.
- **Arguments invalides** : `ToolArgumentException` → code `invalid_argument` (`ToolErrors`), message utile, levé dans
  le gabarit de l'outil après le contrôle de session et **avant** tout appel à api-mail.
- **Hors des fichiers de la task** (C7) : `ApiMailContracts.cs` (filtres et page d'UID, toléré par la task),
  `ApiMailRoutes.cs` (route « À traiter », nécessaire au filtre `toHandle`), `ApiMailClient.cs`
  (`GetToHandlePageAsync`), `ToolErrors.cs` (`invalid_argument`), `ServiceRegistration.cs` (une ligne).
- **Contrat (Step 4c)** : `contract_impact.py check` → api-mcp : aucun impact ; client-mobile : aucun impact ;
  client-angular : aucun impact (avertissements de lecture tolérante préexistants, sans effet). La surface d'api-mcp
  grandit : `RECORD_TO_DTO` (+6 : `SearchFilter*Dto`, `PagedResultDto`) et `BUILT_ROUTES` (`ToHandlePage`) déclarés
  dans le plan de contrôle, banc `test_mcp_impact.py` étendu (fichiers DTO et `MailHandlingController.cs`) et test
  `test_surface_covers_the_filtered_reads`. 36 tests verts.
- **Fusions du plan de contrôle** : task-512 puis task-511 (autres couloirs) ont étendu `contract_impact.py`,
  `test_mcp_impact.py` et le compteur S125 en même temps ; conflits résolus par addition (48 occurrences). Sur ce poste,
  `test_surface_covers_the_thread_and_the_work_counters` (task-511) rougit : il lit `messageid` dans l'api-mcp
  extrait, qui est la branche de task-510, sans le code de task-511. Ce n'est pas un défaut de task-510 ; il passe dès
  que task-511 est mergée. Les 37 autres tests sont verts (1 sauté).
- **Tests d'intégration (règle 1b)** — `Integration/ReadFiltersTests.cs`, vraie pile MCP, api-mail simulé (WireMock) :
  - `ListMessages_UnreadSince_SendsTheFilteredRequest_AndReturnsOnlyWhatApiMailReturned` — corps lu dans les journaux
    du WireMock (`isRead=false`, `sentDateFrom`, `folderPath`, `offset`), seuls les messages d'api-mail rendus, aucun
    listage du dossier ;
  - `ListMessages_ToHandle_ReadsTheToHandleRouteOfTheApplication_AndRendersItsResult` — `page=2&pageSize=2`, total 7,
    `nextOffset` 4 ;
  - `SearchMessages_WithoutQuery_AbnormalBiologySince_SendsTheFilters_AndKeepsTheRelevanceOrder` ;
  - `SearchMessages_FromAndPatientName_AreSentAsApiMailFieldFilters` ;
  - `SearchMessages_WithoutQueryNorFilter_IsAClearError_WithoutCallingApiMail` ;
  - `ListMessages_AnInvalidDate_IsAClearError_WithoutCallingApiMail` ;
  - `ToolsList_EveryReadTool_PublishesAnOutputSchema_AndItsCapsInFigures` (×5) et
    `ToolsList_SaysAUidIsUniqueOnlyInItsFolder` (×3).
- **Vu rouge** : les 14 tests sur le code d'avant (14/14 rouges), puis par mutation, chacun sur l'assertion prévue :
  - M1 `unread` → `IsRead: true` : `ListMessages_UnreadSince…` rouge (`Assert.False`, Actual True) ;
  - M2 `abnormal` neutralisé : `SearchMessages_WithoutQuery_AbnormalBiologySince…` rouge (lecture de
    `contentFilters.hasAbnormalBiology`) ;
  - M3 page `offset / size` au lieu de `+ 1` : `ListMessages_ToHandle…` rouge (`page` "1" au lieu de "2") ;
  - M4 garde « ni termes ni filtre » neutralisée (`&& mailbox.Length < 0`) : `SearchMessages_WithoutQueryNorFilter…`
    rouge (`not_found` au lieu de `invalid_argument`). Restauré, recompilé.
- **Tests unitaires** — `Unit/MessageFiltersTests.cs` (39) : chaque filtre traduit, critères vides non envoyés, dates
  ISO 8601 (journée entière, fuseau → UTC), dates invalides et période inversée refusées, offset, ordre des UID,
  repères des descriptions, traduction de `ToolArgumentException`.
- Local build / test : ✓ api-mcp — 486 tests, 0 échec (après la passe qualité)
- Passe qualité (/simplify) :
  - Applied & committed : api-mcp, 6 fichiers (df9b8f4) — `invalid_argument` remonté dans `ToolErrors`
    (`ToolArgumentException`), lecture « À traiter » typée (`ApiMailClient.GetToHandlePageAsync`), `FolderPageAsync`
    par `HeadersInOrderAsync`, `NullIfEmpty` au lieu de trois tests de vide, descriptions `since` / `until` et liste
    des filtres partagées, plafond des descriptions calculé par `MailTools.Clamp`
  - Écartés : fusion `InUidOrder` / `InHitOrder` (clés différentes), curseur propre à `toHandle` (choix documenté),
    micro-allocations
- Contrôle mécanique §Q 2b : 1 S125 (« … ; … » dans un commentaire de `MessageFilters`) attrapé avant le commit,
  réécrit ; compteur de `conventions/csharp.md` porté à 46
- DOD self-check : 9/9 vérifiables par commande (build + tests verts, 5 tests d'intégration nommés, tests unitaires,
  tests existants verts, README `list_messages` / `search_messages` avec leurs filtres)
- Green marked : api-mcp df9b8f4 (`Tools/green/green.py`)
- Next step : /review task-510 --code

### Reprise 1 après /review (passage 1, revue anticipée)

- **B1** (contenu structuré d'échec non conforme au `outputSchema`) : nouveau `Tools/ToolOutputSchemas.cs`
  (`IPostConfigureOptions<McpServerOptions>`) — chaque schéma publié déclare `code` / `message` et ses champs requis
  deviennent un `anyOf` (ceux du résultat, ou ceux de l'échec). Test
  `StructuredContent_ConformsToThePublishedOutputSchema_OnSuccessAndOnError` (validation NJsonSchema 10.9.0, paquet
  de test seulement) : **vu rouge avant le correctif** (`PropertyRequired` sur le résultat d'erreur seulement, le
  succès conforme), vert après. Aucune vue n'a de propriété `code` ni `message` : rien n'est écrasé.
- **B2** (`Enum.TryParse` acceptait « unread,important » = toHandle et les rangs « 1 », « 3 ») :
  `TryParseListFilter` compare au nom exact (insensible à la casse). Cas `"unread,important"`, `"1"`, `"3"` ajoutés à
  `TryParseListFilter_UnknownName_IsRefused` : **vus rouges avant le correctif** (3 échecs), verts après.
- **B3** (preuves de fil manquantes) : 3 tests d'intégration, prouvés par mutation (chaque mutation réinjectée,
  test rouge constaté, fichier restauré) :
  - `ListMessages_ImportantBetweenTwoDays_SendsIsImportantAndBothBounds` — M6 (important → `IsImportant` false) rouge,
    M7 (`until` sans fin de journée) rouge ;
  - `ListMessages_AllWithAPeriod_SendsOnlyTheDates` — all + période : seules les dates partent ;
  - `SearchMessages_ContentFlagsAndImportantOnly_AreSentUnderApiMailNames` — M8 (`importantOnly` abandonné) rouge,
    M5 (nom de fil `hasBiologyResults` → `hasBiology` par `JsonPropertyName`) rouge.
- Contrôle mécanique §Q 2b sur le diff de la reprise : 0 constat.
- Local build / test : ✓ api-mcp — 493 tests, 0 échec (486 → 493).
- Green marked : api-mcp 0d97e74 (commit `fix(mcp): … (task-510, reprise 1)`, poussé).
- Next step : /review task-510 --code (passage 2)

### Reprise 2 après /review (passage 2, revue anticipée)

- **B4 (récidive partielle de B3)** : la preuve rouge de `ListMessages_AllWithAPeriod_SendsOnlyTheDates` est maintenant
  consignée. Mutation M9 : `ForList` rend `null` pour `all`, donc la période passe par le listage du dossier. Ce test
  est rouge, les 19 autres restent verts. Fichier restauré. Le code n'a pas changé.
- **S7 (synchronisation avec develop)** : `origin/develop` (task-511) a été fusionné dans la branche (règle 4).
  - Trois conflits, chacun résolu en gardant les deux côtés : `ApiMailClient.cs`, `ApiMailContracts.cs` (l'ancien
    `ApiSearchRequest` de develop est remplacé par celui de task-510) et `ApiMailRoutes.cs`.
  - `MailTools.cs` a fusionné seul : `search_messages` passe par `GetHeadersByFolderAsync` (task-511).
  - `HeadersInOrderAsync` reste, parce qu'il lit un seul dossier et ne fait pas doublon.
- **Échec conforme pour les outils de task-511** : nouvelle théorie
  `StructuredContent_OfAFailure_ConformsToTheOutputSchema_OfEveryToolThatPublishesOne`, pour `get_thread` et
  `get_mailbox_overview` (refus d'accès au niveau `none`). Mutation M10 : sans l'enregistrement de
  `ToolOutputSchemas`, les deux cas et le test B1 sont rouges. Fichier restauré.
- Contrôle mécanique §Q 2b : 0 constat.
- Local build / test : ✓ api-mcp, 506 tests, 0 échec. Les tests de `contract_impact` passent (38, le test de
  task-511 compris).
- Contrat : `api-mcp`, `client-mobile` et `client-angular` sans impact.
- Green marked : api-mcp d0c5a46 (merge poussé).
- Next step : /review task-510 --code (passage 3)

## E2E log

| Voie | Jouée ? | Raison |
|---|---|---|
| mobile | non | ni `api-mail`, ni `client-mobile`, ni `dtos-mss` touchés |
| angular | non | ni `api-mail`, ni `client-angular`, ni `dtos-mss` touchés |

**E2E : skipped** (aucune voie touchée : la task ne touche que `api-mcp`, qui n'a pas de voie e2e). La règle 1b est
couverte par les tests d'intégration d'api-mcp, qui passent par la vraie pile MCP avec api-mail simulé.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : sous-agent `reviewer` (indépendant), sur `api-mcp` `origin/develop...df9b8f4` et le plan de contrôle
  (`contract_impact.py`, `test_mcp_impact.py`)
- Serena : indisponible (api-mcp hors index Serena), repli git grep
- Contrat (4c) : `api-mcp : aucun impact` · `client-mobile : aucun impact` · `client-angular : aucun impact`
- E2E (4b, clause DoD) : sans objet — aucune voie touchée (api-mcp seul), aucun parcours médecin dans la DoD
- Règle 1b — comportement → test → preuve rouge :
  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | `list_messages` `unread` + `since` | `ListMessages_UnreadSince_…` | 14/14 avant, M1 |
  | `list_messages` `toHandle` | `ListMessages_ToHandle_…` | M3 |
  | `search_messages` sans `query`, `abnormalBiology` + `since`, ordre | `SearchMessages_WithoutQuery_AbnormalBiologySince_…` | M2 |
  | `from`, `patientName`, `unreadOnly` | `SearchMessages_FromAndPatientName_…` | 14/14 avant |
  | ni `query` ni filtre → `invalid_argument` | `SearchMessages_WithoutQueryNorFilter_…` | M4 |
  | date invalide → `invalid_argument` | `ListMessages_AnInvalidDate_…` | 14/14 avant |
  | `outputSchema`, plafonds, portée de l'uid | `ToolsList_…` (×2 théories) | 14/14 avant |
  | `filter: important`, `all` + période, `until`, `importantOnly`, `hasAttachments`, `hasMedicalDocuments`, `hasBiology` | **absent** | — (B3) |
  | erreur conforme au schéma de sortie | **absent** | — (B1) |

#### À corriger par la reprise

- **B1** — `Tools/ToolErrors.cs` (`Result`) / `ToolRunner` / `MailTools.cs` : les cinq outils publient désormais un
  `outputSchema` (champs `required` du record), mais tout échec pose `StructuredContent = { code, message }`, non
  conforme. Le SDK TypeScript officiel valide `structuredContent` même sur `isError` : un `invalid_argument`, une
  session expirée ou un refus d'accès deviennent côté client « Structured content does not match the tool's output
  schema », et le modèle ne lit jamais le message. Corriger pour que le résultat d'erreur d'un outil à schéma de sortie
  soit conforme (code ailleurs que dans `structuredContent`, ou schéma qui l'admet), sans perdre le code stable lu par
  les tests existants. Test d'intégration qui valide `structuredContent` contre l'`outputSchema` publié, sur un succès
  et sur une erreur `invalid_argument`, vu rouge.
- **B2** — `Tools/MessageFilters.cs` `TryParseListFilter` : `Enum.TryParse` accepte `"unread,important"` (1|2 = 3 =
  `toHandle`) et les rangs `"1"`, `"3"` : un filtre composé rend la liste « À traiter » sans erreur. Comparer au nom
  exact (casse ignorée) ; `"unread,important"` et `"1"` ajoutés au test de refus, vus rouges.
- **B3** — règle 1b : aucun test d'intégration ne lit sur le fil `filter: important` (`statusFilters.isImportant`),
  `filter: all` + période, `until` (fin de journée), ni `importantOnly`, `hasAttachments`, `hasMedicalDocuments`,
  `hasBiology` (→ `hasBiologyResults`, un nom JSON faux serait ignoré par api-mail et rendrait toute la boîte). Étendre
  les tests d'intégration pour lire chaque champ dans le corps journalisé par WireMock ; preuve rouge par mutation
  (renommer `HasBiologyResults`, inverser `IsImportant`).

#### Arbitrage humain

- **S1** — une date seule est lue à minuit **UTC** : « depuis hier » perd les messages reçus entre 00 h et 01 h (02 h
  l'été) heure de Paris, et `until` déborde d'une heure sur le lendemain. La description le dit (« Sans fuseau :
  UTC »). Recommandation de la forge : lire une date seule en Europe/Paris (le médecin est en France), à décider.
- **S2** — `list_messages` filtré passe par `POST Search/semantic` : api-mail enregistre alors la liste « non lus » de
  l'assistant dans l'historique de recherche du médecin (Redis, 7 jours), visible dans l'application. C'était déjà le
  cas de `search_messages`. Recommandation : accepter, ou demander à api-mail un drapeau « ne pas historiser » pour le
  canal de l'assistant (task api-mail séparée).

#### Suggestions (non bloquantes)

- S3 `offset` ignoré en silence sur `filter: all` sans période (et `beforeUid` sur une liste filtrée).
- S4 `ApiMail:MaxPageSize` > 50 ou `offset` > 100 000 seraient refusés par api-mail (`[Range]`) : borner ou contrôler
  au démarrage.
- S5 `unreadOnly: false` seul = « aucun filtre », alors que le message d'erreur cite `unreadOnly`.
- S6 le remplacement des repères dans le schéma d'entrée n'est prouvé qu'en unitaire.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

- Relecteur : sous-agent `reviewer` (indépendant) ; diff de la reprise `df9b8f4..0d97e74` lu en premier, puis
  `origin/develop...0d97e74`
- Serena : indisponible (api-mcp hors index Serena), repli git grep
- Contrat (4c) : `api-mcp : aucun impact` · `client-mobile : aucun impact` · `client-angular : aucun impact`
- E2E (4b, clause DoD) : sans objet — aucune voie touchée
- Diff de la reprise : rien de cassé. `TryParseListFilter` n'a qu'un appelant. `ToolOutputSchemas` n'écrase aucune
  propriété, il est idempotent et sans conflit d'ordre avec `ToolDescriptions`, et son `anyOf` est accepté par Ajv.
  Une fois develop fusionné, il corrige aussi les outils de task-511 (`get_thread`, `get_mailbox_overview`).
- B1 corrigé, B2 corrigé, B3 partiellement revenu (B4).
- Règle 1b : la table du passage 1 est complétée. Seul `all` + période reste sans preuve rouge (B4).

#### À corriger par la reprise

- **B4 (récidive de B3, partielle)** : `ListMessages_AllWithAPeriod_SendsOnlyTheDates` n'a aucune preuve rouge
  consignée. Réinjecter une mutation (`ForList` qui rend `null` pour `All` avec une période, ou `Dates` qui ignore
  `To`), constater le rouge sur l'assertion prévue, restaurer, puis le consigner. Aucun changement de code n'est
  attendu.
- **Dans la même passe (S7, défaut réel à prévenir)** : la branche n'a pas fusionné task-511 (`origin/develop`).
  Fusionner `origin/develop` dans la branche (règle 4). Les conflits attendus se trouvent dans `MailTools.cs`,
  `ApiMailContracts.cs` et `ToolViews.cs`. Rejouer ensuite la suite complète, et étendre la conformité du contenu
  structuré d'échec à `get_thread` et `get_mailbox_overview`, avec un test vu rouge, par mutation ou sans
  `ToolOutputSchemas`.

#### Arbitrage humain

- Aucun nouveau point. S1 (une date seule est lue à minuit UTC) et S2 (la liste filtrée entre dans l'historique de
  recherche) restent ouverts depuis le passage 1.

#### Suggestions (non bloquantes)

- `hasAttachments: false` et `hasMedicalDocuments` n'ont pas de mutation propre : seul le test entier a été vu rouge.
- `AdmitFailure` remplacerait un `anyOf` déjà présent à la racine. Prévoir un garde ou un `allOf` pour une vue future.

### Passage 3 (revue anticipée) — APPROVED

- approved at : `api-mcp` d0c5a46
- Relecteur : sous-agent `reviewer` (indépendant). Il a lu d'abord la fusion de la reprise 2 (`d0c5a46`), puis le
  diff complet `origin/develop...d0c5a46`.
- Serena : indisponible (api-mcp hors de l'index Serena), repli sur git grep.
- Contrat (4c) : `api-mcp : aucun impact` · `client-mobile : aucun impact` · `client-angular : aucun impact`
- E2E (4b, clause DoD) : sans objet, aucune voie touchée.
- La fusion ne casse rien :
  - un seul `ApiSearchRequest`, dont les paramètres ajoutés ont une valeur par défaut ;
  - les routes et le catalogue de task-511 sont conservés ;
  - `search_messages` garde l'ordre de pertinence ;
  - les vues de task-511 n'ont pas de propriété `code` ni `message`.
- B4 et S7 sont corrigés, avec les preuves M9 et M10. B1, B2 et B3 ne sont pas revenus.
- Règle 1b, comportement → test → preuve rouge :

  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | `list_messages` `unread` + `since` | `ListMessages_UnreadSince_…` | 14/14 avant, M1 |
  | `toHandle` (page, `nextOffset`) | `ListMessages_ToHandle_…` | M3 |
  | `important` + `since` / `until` (fin de journée) | `ListMessages_ImportantBetweenTwoDays_…` | M6, M7 |
  | `all` + période | `ListMessages_AllWithAPeriod_SendsOnlyTheDates` | M9 |
  | recherche sans `query`, `abnormalBiology` + `since`, ordre | `SearchMessages_WithoutQuery_AbnormalBiologySince_…` | M2 |
  | `from`, `patientName`, `unreadOnly` | `SearchMessages_FromAndPatientName_…` | 14/14 avant |
  | `importantOnly`, drapeaux de contenu, `hasBiologyResults` | `SearchMessages_ContentFlagsAndImportantOnly_…` | M5, M8 |
  | ni terme ni filtre, date invalide → `invalid_argument` | `SearchMessages_WithoutQueryNorFilter_…`, `ListMessages_AnInvalidDate_…` | M4, 14/14 avant |
  | échec conforme au schéma de sortie (5 outils de lecture + 2 de task-511) | `StructuredContent_…` (×2) | rouge avant B1, M10 |
  | `outputSchema`, plafonds en chiffres, portée de l'uid | `ToolsList_…` (×2) | 14/14 avant |

#### Arbitrage humain (ouvert depuis le passage 1, à trancher au merge)

- S1 : une date seule est lue à minuit UTC, pas à minuit heure de Paris.
- S2 : une liste filtrée entre dans l'historique de recherche du médecin dans api-mail.

#### Suggestions (non bloquantes)

- `AdmitFailure` remplacerait un `anyOf` déjà présent à la racine : prévoir un garde ou un `allOf`.
- `hasAttachments: false` et `hasMedicalDocuments` n'ont pas de mutation propre.
- S3 à S6 du passage 1.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/9 — label `awaiting-human-merge`

### Validation finale — APPROVED

- Build + tests : vert de /develop réutilisé (`api-mcp` d0c5a46, 506 tests, 0 échec)
- Diff depuis l'approbation (`d0c5a46`) : vide. /sonar et les lints sont non joués (aucun dépôt concerné).
- DoD : 9/9 (tests nommés dans la table de la règle 1b, README à jour)
- E2E : skipped, aucune voie touchée
- Contrat : aucun impact (api-mcp, client-mobile, client-angular)
- Synchronisation avec develop : déjà fusionné (`c2e54ec` ancêtre de HEAD)

## Timings

*(généré par `tools/timing/report.sh --task task-510 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 33 s | — | — | — | — |
| /develop | ok | 7 min 25 s | 4 (36 s) | 12 (10 min 25 s) | — | api-mcp 4B/12T, reprise 2 |
| /review-code | ok | 1 min 31 s | — | — | — | — |
| /e2e | skipped | 0.2 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 42 s | — | — | — | — |
| /tech-writer | ok | 44 s | — | — | — | — |
| /merge | ok | 28 s | — | — | — | — |
| **Total cycle** | | **11 min 26 s** | **4 (36 s)** | **12 (10 min 25 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-11, sur attestation humaine (`/merge task-510 --i-tested`)
- `api-mcp` : PR #9 mergée en squash, commit `5223e39` sur `develop`
  - label `awaiting-human-merge` retiré
  - branche `feat/task-510-mcp-lecture-filtres-et-descriptions` supprimée, sur le dépôt distant comme en local
- CI `develop` : api-mcp n'a aucun workflow, donc aucun run à vérifier
- Arbitrages S1 et S2 : la PR a été mergée telle quelle, sans retour par `/develop`
