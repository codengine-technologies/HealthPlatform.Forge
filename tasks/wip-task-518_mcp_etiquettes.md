# todo-task-518 — Serveur MCP messagerie : étiquettes

**Repos**: api-mcp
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
