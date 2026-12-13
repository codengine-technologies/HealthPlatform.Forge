# todo-task-526.md — MCP messagerie : des dates RFC 3339, conformes au schéma de sortie

**Repos**: api-mcp
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: E026

> Constat humain du 2026-12-12, depuis Claude Code branché sur le serveur MCP de la messagerie (boîte de formation,
> accès de l'assistant ouvert en lecture et écriture). `list_messages` avec `filter: unread`, `limit: 10` échoue
> côté client :
>
> « Structured content does not match the tool's output schema: data/messages/N/date must match format
> "date-time" ».
>
> Le client rejette **tout** le résultat : le médecin n'obtient aucun message. Un client IA qui valide le contenu
> structuré, comme Claude Code, ne peut donc pas lire la boîte.

## Objectif

Chaque date que rend un outil MCP respecte le schéma de sortie que l'outil publie : une chaîne RFC 3339 avec son
fuseau (`2026-12-12T08:30:00Z` ou `2026-12-12T09:30:00+01:00`), jamais une heure sans fuseau
(`2026-12-12T08:30:00`). Un client qui valide le contenu structuré reçoit alors les messages, et l'heure qu'il
affiche au médecin est la bonne.

### Ce qui est établi

- **Le schéma publié annonce `format: date-time`**, d'après le message d'erreur du client : `data/messages/N/date`.
  JSON Schema renvoie ce format à RFC 3339, qui exige le fuseau (`Z` ou `±hh:mm`).
- **Les vues portent des `DateTime`, et le fuseau se perd en chemin.**
  - Champs concernés :
    - `MessageHeaderView.Date` (`Tools/ToolViews.cs:26`) ;
    - `MessageView.Date` (`ToolViews.cs:70`) ;
    - `UpdatedAt` des brouillons (`Tools/Views/DraftViews.cs:27` et `:48`) ;
    - `UndoMessageView.Date` (`Tools/Views/TrashViews.cs`).
  - Ce qui se passe : api-mail stocke ses dates en UTC, en `DateTimeKind.Unspecified` (`MailRepository.NormalizeUtc`,
    `DateTime.SpecifyKind(DateTime.UtcNow, Unspecified)`). Son JSON les rend donc sans fuseau. api-mcp les relit en
    `Unspecified` (`ApiMailContracts.cs` : `SentDate`, `ArrivalDate`, `UpdatedAt`), puis `ToolRunner` (ligne 25,
    `JsonSerializerOptions.Web`) les réécrit telles quelles, toujours sans fuseau.
- **api-mcp suppose déjà qu'une date sans fuseau est en UTC** : `ReplyTools.Local` (ligne 315) la traite comme UTC
  puis la convertit en heure de Paris pour la citation d'une réponse. La task applique la même convention aux vues.
- **Le filet de task-510 n'a rien vu**, alors qu'il existe pour ce cas : `ReadFiltersTests.SchemaErrorsAsync`
  valide le résultat de `list_messages` contre son `outputSchema` avec NJsonSchema, et le test est vert.
  - Deux causes probables :
    - le validateur de format `date-time` de NJsonSchema accepte une heure sans fuseau ;
    - les stubs WireMock posent des `new DateTime(2026, …)` sans fuseau, et le client C# du test ne valide pas
      les formats.
  - `/develop` établit laquelle. Un filet qui laisse passer le défaut qu'il doit attraper est à resserrer, pas
    seulement à compléter (règle d'or 3).
- **Hors périmètre** : api-mail. Il rend des dates sans fuseau à ses propres clients, qui les lisent comme UTC
  depuis toujours. Le changer toucherait client-mobile et client-angular sans nécessité : api-mcp est la frontière
  qui publie un schéma, c'est donc lui qui normalise.

## Règles

1. **Toute date d'un résultat d'outil sort en RFC 3339 avec fuseau.** Une date `Unspecified` venue d'api-mail est
   lue comme UTC et sort avec `Z`. Une date qui porte déjà un fuseau garde l'instant. Une date absente reste `null`
   quand le schéma l'admet.
2. **La règle vaut pour tous les outils**, pas seulement `list_messages` : `search_messages`, `read_message`,
   `get_thread`, `list_messages_by_tag`, les brouillons (`list_drafts`, `get_draft`, `create_draft`, `update_draft`),
   l'annulation de suppression (`restore_messages`, `delete_messages`). Le mécanisme est commun (sérialisation des
   vues), pas un correctif champ par champ.
3. **L'instant est conservé.** Normaliser ne décale jamais une heure. Un message reçu à 08 h 30 UTC reste
   `08:30:00Z`, jamais `07:30:00Z` ni `09:30:00Z`.
4. **Le contrôle de conformité au schéma devient strict sur les formats** : une heure sans fuseau, contre un champ
   `format: date-time`, est une erreur pour le test, comme pour le client qui l'a refusée.
5. **Aucune autre forme ne change** : mêmes champs, mêmes noms, même schéma publié.

## Definition of Done

- [x] Build et tests d'api-mcp verts
- [x] Test d'intégration de bout en bout de `list_messages` : api-mail simulé rend une date sans fuseau (sa forme
      réelle), et la réponse MCP lue par le test porte `date` en RFC 3339 avec `Z`, au même instant. Vu rouge sur le
      code d'avant (règle 1b) *(règles 1, 3)*
- [x] Test d'intégration de bout en bout de `read_message` et d'un outil de brouillon (`UpdatedAt`), même affirmation
      *(règle 2)*
- [x] Contrôle de conformité au schéma **strict sur `date-time`**. Il est prouvé rouge sur une heure sans fuseau
      (preuve par mutation, consignée dans le `## Develop log`), puis appliqué au résultat réussi de **chaque** outil
      qui rend une date, sans se limiter au chemin d'erreur *(règles 2, 4)*
- [x] Tests unitaires de la normalisation : `Unspecified` lu comme UTC, `Utc` inchangé, `Local` et offset convertis
      au même instant, `null` conservé *(règles 1, 3)*
- [x] Le schéma publié de chaque outil est identique avant et après (comparaison dans un test, ou constat consigné)
      *(règle 5)*
- [x] `conventions/csharp.md` : une consigne, « une date qui sort d'api-mcp porte son fuseau ; un `DateTime` lu
      d'api-mail est `Unspecified` et vaut UTC » (règle d'or 1)
- [x] Les tests existants des outils restent verts

## Manual Test Plan

1. Lancer la pile de dev : AppHost d'api-mail, puis api-mcp (`dotnet run` dans `Api/Mcp/src/HealthPlatform.Api.Mcp`),
   avec Keycloak et psc-auth-proxy démarrés.
2. Dans Claude Code, avec le serveur MCP `messagerie` branché sur cette instance, et l'accès de l'assistant ouvert
   dans les réglages de la messagerie : demander « les 10 derniers mails non lus ».
3. Attendu : la liste s'affiche, sans l'erreur « does not match the tool's output schema ».
4. Comparer l'heure d'un message dans Claude Code et dans l'application (weda2 ou mobile) : même heure, une fois
   ramenée en heure de Paris.
5. Ouvrir un message (`read_message`), puis lister les brouillons : aucune erreur de schéma.

Données : la boîte de formation habituelle, avec au moins un message non lu et un brouillon.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS, via psc-auth-proxy)
- **Habilitations** : inchangées (niveau d'accès de l'assistant, task-507 et task-508)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : inchangé — les lectures restent tracées par api-mail au nom de la personne, via l'assistant
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé
- **AIPD / impact RGPD** : inchangée. Seule la forme d'une date change, aucune donnée nouvelle ne sort

## Notes techniques (orientations pour /develop, non contractuelles)

- Deux formes possibles :
  - un `JsonConverter<DateTime>` (et `DateTime?`) posé sur les options de `ToolRunner`, qui écrit `Unspecified`
    comme UTC ;
  - passer les vues en `DateTimeOffset`.
- Le convertisseur garde le schéma publié intact (règle 5) et couvre d'un coup tous les outils (règle 2).
  `DateTimeOffset` change le type déclaré : vérifier alors que le schéma généré reste `format: date-time`.
- Si NJsonSchema reste laxiste sur `date-time`, le contrôle strict peut s'ajouter à côté, sans changer de
  bibliothèque. Par exemple : parcourir les champs `format: date-time` du schéma, et exiger un fuseau par
  `DateTimeOffset.TryParseExact` sur les formats RFC 3339.

## Branches

- api-mcp (pushed) — fix/hpf-task-526-mcp-messagerie-dates-rfc-3339-conformes — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/fix/hpf-task-526-mcp-messagerie-dates-rfc-3339-conformes

## Develop log

- Dérogation humaine du 2026-12-13 pour cette session Orca Windows. Garde des chemins et vérification avant push appelées explicitement.
- api-mcp seul, aucun changement DTO, interop ou SDK. Serena : indisponible (hors périmètre api-mcp), repli git grep.
- Référence à 37cfe79, 785 tests verts. WireMock fournissait des dates UTC déjà suffixées. Le client C# a accepté la réponse sans fuseau et NJsonSchema sans personnalisation a rendu zéro erreur.
- Avant correctif, trois échecs sur la pile HTTP MCP et PostgreSQL réels avec api-mail simulé sans fuseau.
  - StructuredContent_ConformsToThePublishedOutputSchema_OnSuccessAndOnError (list_messages filtré) a reçu 08:04:00 sans Z.
  - ReadMessage_ReturnsTheBodyHeadersAndAttachmentList_ThroughTheAssistantChannel a reçu 08:00:00 sans Z.
  - ListDrafts_ReturnsSummariesWithoutText_AndGetDraftReturnsTheDraft a reçu updatedAt sans Z (get_draft). Contrôle des six décimales également sur list_drafts.
- ToolDateTests, quatre rouges avant correction (Unspecified, Local, +01:00 et -05:00), UTC et null déjà verts.
- Mutation du convertisseur après correction (Utc remplacé par Unspecified), 8 tests sur 8 rouges sur le contrôle de schéma. Outre les trois ci-dessus, SearchMessages_ReturnsTheHeadersOfTheHits, ListMessagesByTag_WithFilterUnread, GetThread_ReturnsEveryMessageOfTheThread, RestoreMessages_MovesFromTheTrashToTheInbox et DeleteMessages_FromTheInbox refusent le résultat. Mutation retirée et recompilation. Un test permanent retire le Z de messages[0].date et exige DateTimeExpected.
- Comparaison temporaire de tools/list avec accès lecture et écriture avant et après correction, 23 schémas identiques (SHA-256 3785D7FFCA78E5CC4746808503B55AC0D150412A50F370A82E0473673477D7BE). Validation stricte des succès pour les neuf outils avec date et pour create_draft et update_draft dont le récapitulatif ne publie aucune date.

- Commit api-mcp 4600f34 poussé, build sans avertissement, 791/791 tests verts après restauration. Marqueur vert posé par /develop.
- Passe qualité §Q effectuée manuellement (outil Claude /simplify absent), contrôles mécaniques sans constat, aucun nettoyage supplémentaire. DoD 8/8. Étape suivante /review task-526 --code.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mcp approved at 4600f3484a9cbfbf92badbcafdd9dc0647271bb8. 11 fichiers, 0 suggestion, 0 bloquant, aucun arbitrage.
- Relecteur : reviewer indisponible (type Claude non exposé dans Codex), repli sur un agent généraliste indépendant en lecture seule.
- Serena : indisponible (api-mcp hors périmètre), repli git grep.
- Règle 1b vérifiée sur HTTP MCP et PostgreSQL réels. Liste filtrée → StructuredContent_Conforms, lecture → ReadMessage_ReturnsTheBody, brouillons → ListDrafts_Returns, trois rouges avant correction. Recherche, étiquettes, fil et corbeille → cinq tests supplémentaires rouges par mutation (noms et preuves dans Develop log).
- Texte et résultat structuré issus de la même sérialisation. Aucun changement de schéma, de droits ou de traçabilité.
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact
- Avertissements de lecture tolérante sur la référence (14 champs mobile, 13 Angular).

### Validation finale — APPROVED

- Build et tests réutilisés via green.py à 4600f34. Aucun diff depuis la revue, branche à jour. 8/8 critères vérifiés, contrat sans impact confirmé sur les trois consommateurs.
- Sonar et lint hors périmètre. Recette sur boîte de formation et merge réservés à l’humain.

## PRs

- api-mcp — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/16 — awaiting-human-merge

## E2E log

**E2E : skipped** — seule api-mcp change. Aucune voie mobile ou Angular touchée, parité sans objet.

## Timings

*(généré par `tools/timing/report.sh --task task-526 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 36 s | 1 (2.1 s) | 1 (1 min 15 s) | — | api-mcp 1B/1T |
| /develop | ok | 5 min 51 s | 3 (6.1 s) | 7 (2 min 53 s) | — | api-mcp 3B/7T |
| /review-code | ok | 1 min 17 s | — | — | — | — |
| /e2e | skipped | 9.7 s | — | — | — | aucune voie touchée |
| /review | ok | 38 s | — | — | — | — |
| /tech-writer | ok | 45 s | — | — | — | — |
| /merge | ok | 1 min 27 s | 1 (12 s) | — | — | api-mcp 1B/0T |
| **Total cycle** | | **12 min 46 s** | **5 (20 s)** | **8 (4 min 09 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-13T20:24:06Z — validation humaine `--i-tested`. [PR api-mcp #16](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/16) fusionnée par squash dans `develop` à `99bec704d5a69113b4557db9d3316395fae47917`.
- Aucun workflow CI GitHub configuré, aucun lien de run. Build local vert après fusion. Arbre identique au commit validé par les 791 tests de /develop.
- Nuit du 13 décembre 2026 en panne d’outillage, aucune nuit complète publiée. Contrôle non bloquant.
- Branche locale et distante supprimée. Aucune staging concernée.
