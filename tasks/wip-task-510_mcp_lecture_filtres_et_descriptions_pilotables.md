# todo-task-510 — Serveur MCP messagerie : lecture filtrée et descriptions qu'un modèle sait piloter

**Repos**: api-mcp
**Couloir**: forge-1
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
