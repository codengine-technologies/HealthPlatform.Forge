# todo-task-511 — Serveur MCP messagerie : lire un fil, vue d'ensemble de la boîte

**Repos**: api-mcp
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
