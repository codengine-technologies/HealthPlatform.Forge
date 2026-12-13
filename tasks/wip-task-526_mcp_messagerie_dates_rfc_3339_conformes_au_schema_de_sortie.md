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

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `list_messages` : api-mail simulé rend une date sans fuseau (sa forme
      réelle), et la réponse MCP lue par le test porte `date` en RFC 3339 avec `Z`, au même instant. Vu rouge sur le
      code d'avant (règle 1b) *(règles 1, 3)*
- [ ] Test d'intégration de bout en bout de `read_message` et d'un outil de brouillon (`UpdatedAt`), même affirmation
      *(règle 2)*
- [ ] Contrôle de conformité au schéma **strict sur `date-time`**. Il est prouvé rouge sur une heure sans fuseau
      (preuve par mutation, consignée dans le `## Develop log`), puis appliqué au résultat réussi de **chaque** outil
      qui rend une date, sans se limiter au chemin d'erreur *(règles 2, 4)*
- [ ] Tests unitaires de la normalisation : `Unspecified` lu comme UTC, `Utc` inchangé, `Local` et offset convertis
      au même instant, `null` conservé *(règles 1, 3)*
- [ ] Le schéma publié de chaque outil est identique avant et après (comparaison dans un test, ou constat consigné)
      *(règle 5)*
- [ ] `conventions/csharp.md` : une consigne, « une date qui sort d'api-mcp porte son fuseau ; un `DateTime` lu
      d'api-mail est `Unspecified` et vaut UTC » (règle d'or 1)
- [ ] Les tests existants des outils restent verts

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

## Timings

*(généré par `tools/timing/report.sh --task task-526 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | failed | 37 s | — | — | — | Poste Orca Windows : développement interdit, arrêt avant réservation |
| **Total cycle** | | **37 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
