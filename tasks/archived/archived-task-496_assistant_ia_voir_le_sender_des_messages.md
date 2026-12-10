# todo-task-496 — Assistant IA : voir qui a écrit pour le compte de la boîte

**Repos**: api-mcp
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: E026

> **Cadre** : *MSSanté – Guide d'implémentation de la délégation de BAL via API LPS*, ANS, **v1.0 du
> 26/11/2026** (`Docs/Referentiel/MSSANTE/MSSanté - Guide d'implémentation de la délégation de BAL v1.0.pdf`),
> §3.3, exigence **ECO.1.2.10** : un message reçu porteur d'un `Sender` doit être présenté comme envoyé par le
> délégataire pour le compte du délégant.
>
> **Origine** : audit de conformité du 2026-11-26 contre ce guide (écart 4). Le médecin lit sa messagerie depuis
> un assistant IA par le serveur MCP (E026). L'assistant ne reçoit que le `From`, présenté comme « expéditeur ».
> Il attribue donc au titulaire un message écrit par son délégataire.
>
> **Single repo justifié** : api-mail rend déjà le `Sender` sur la route que lit api-mcp ; aucun client graphique
> n'est concerné (l'écran de lecture, la conversation et l'aperçu relèvent de task-407 et task-495).

## Ce qui est établi

- **Outils concernés** : `list_messages` et `search_messages` (`Tools/MailTools.cs:43-72`). Leur description dit
  « expéditeur » et leur vue `MessageHeaderView` (`Tools/ToolViews.cs:17-28`) ne porte que `FromName`,
  `FromAddress`.
- **Contrat local** : `ApiMailHeader` (`ApiMail/ApiMailContracts.cs:30-41`) ne déclare que `From`.
- **api-mail rend déjà le `Sender`** sur `GET api/v1/Mail/folders/{dossier}/emails/{uids}` : la route rend des
  `MailDto`, dont le `Sender` (nom, adresse) est renseigné à la lecture depuis la base
  (`MailRepository.cs:2634, 3753, 5391`) et à l'ingestion IMAP (`EmailBuildingService.cs:161`). Il est vide quand
  l'en-tête est absent ou égal au `From` (`EmailAddressHelper.ExtractSenderAddress`). **À confirmer par
  `/develop` sur la route exacte** ; s'il manquait, c'est une question (`questions/task-496.md`), pas un
  élargissement silencieux à api-mail.
- **task-479** (au backlog) ajoute la lecture d'un message par l'assistant. Elle ne parle pas du `Sender`.

## Objective

Quand l'assistant IA liste ou retrouve un message écrit par un délégataire pour le compte d'une boîte, il sait
qui l'a écrit et pour quelle boîte, et peut le dire au médecin.

## Règles

1. **Chaque en-tête de message rendu à l'assistant** porte, en plus du `From` (la boîte), le **nom et l'adresse
   du `Sender`** quand il existe ; sinon ces champs sont vides.
2. **La description des outils le dit** : « From = la boîte qui envoie ; Sender = la personne qui a écrit pour
   son compte (délégataire), absent quand la boîte a écrit elle-même ».
3. **Toute vue d'en-tête de l'assistant suit la règle**. Si task-479 est livrée avant celle-ci, son outil de
   lecture y entre aussi ; sinon, task-479 la reprend.
4. **Garde-fous inchangés** : jamais de RPPS (le `Sender` n'en porte pas), jamais de contenu de message dans
   `list_messages` ni `search_messages`.
5. **Règle 14** : aucun acte nouveau. La lecture d'en-têtes et la recherche sont déjà tracées au nom du médecin.

## Definition of Done

- [ ] Build passes (0 errors) sur `api-mcp`
- [ ] Tests pass (0 failures) sur `api-mcp`
- [ ] Unit tests de la vue d'en-tête : avec `Sender` → nom et adresse rendus ; sans `Sender` → champs vides
- [ ] Test d'intégration de bout en bout pour l'outil `list_messages` (vraie pile HTTP MCP, api-mail simulé comme
      fournisseur externe) : un en-tête dont api-mail rend un `Sender` le rend à l'assistant (nom et adresse lus
      dans la réponse réelle de l'outil) ; un en-tête sans `Sender` rend les champs vides — vu rouge (règle 1b)
- [ ] Test d'intégration de bout en bout pour l'outil `search_messages` : même comportement sur un résultat de
      recherche — vu rouge (règle 1b)
- [ ] Description des outils `list_messages` et `search_messages` mise à jour (règle 2), lue dans la liste des
      outils exposée par le serveur
- [ ] `python Tools/contracts/contract_impact.py surface --consumer api-mcp` montre le `Sender` dans la surface
      lue ; `check` sans erreur d'outil
- [ ] Aucune donnée de santé en clair dans les logs ; aucun RPPS rendu à l'assistant
- [ ] Pas de scénario e2e : api-mcp n'a pas de voie e2e, son filet est le test d'intégration (CLAUDE.md, section
      api-mcp)

## Manual Test Plan

- Lancer api-mail (profil `e2e`, `cd Api/Mail && dotnet run --project src/AppHost`) puis api-mcp
  (`cd Api/Mcp && dotnet run --project src/HealthPlatform.Api.Mcp`), et brancher un client MCP (Claude Desktop ou
  MCP Inspector) sur api-mcp ; se connecter en e-CPS.
- Prérequis : dans `boite-praticien`, un message écrit par le délégataire pour le compte de la boîte (parcours
  E2E-SHARED-002).
- Demander à l'assistant « liste les derniers messages de ma boîte » : pour ce message, il indique l'expéditeur
  (la boîte) et la personne qui l'a écrit pour son compte.
- Demander « cherche le message envoyé par {nom du délégataire} » : le résultat porte la même information.
- Un message ordinaire n'a aucune mention de délégataire.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — exigence du guide ANS de délégation de BAL, non encore intégré aux référentiels
- **Exigences DSR honorées** : guide ANS de délégation de BAL v1.0 (26/11/2026), **ECO.1.2.10**
- **INS** : non applicable — en-têtes de messages seulement, aucune donnée patient ajoutée
- **Authentification PS** : PSC / e-CPS via psc-auth-proxy, inchangée ; le jeton remis au client IA ne vaut que
  pour api-mcp
- **Habilitations** : inchangées ; l'accès aux en-têtes d'une boîte reste soumis au verdict de l'opérateur
  (task-403), appliqué par api-mail
- **Interop CI-SIS** : non applicable ; en-têtes MSSanté RFC 5322 (`From`, `Sender`) déjà lus par api-mail
- **MSSanté** : BAL personnelle ou organisationnelle déléguée ; `Sender` posé par le logiciel du délégataire
- **Tracé PGSSI-S** : aucun évènement nouveau ; liste et recherche déjà tracées au nom du médecin (E026).
  Conservation inchangée
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé
- **AIPD / impact RGPD** : à vérifier — le nom et l'adresse du délégataire, déjà visibles dans la messagerie,
  sont désormais transmis au client IA du médecin, comme le `From` l'est déjà ; à mentionner dans la section
  « assistant IA » de l'AIPD si elle énumère les champs transmis

## Timings

*(généré par `tools/timing/report.sh --task task-496 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| / | en cours | — | — | — | — | — |
| /start | ok | 19 s | — | — | — | — |
| /develop | ok | 5 min 09 s | 3 (29 s) | 3 (2 min 48 s) | — | api-mcp 3B/3T |
| /review-code | ok | 32 s | — | — | — | — |
| /e2e | skipped | 0.4 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 22 s | — | — | — | — |
| /tech-writer | ok | 25 s | — | — | — | — |
| **Total cycle** | | **6 min 50 s** | **3 (29 s)** | **3 (2 min 48 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : restore ×1 (11 s)

## Branches
- `api-mcp` (pushed) : feat/task-496-assistant-ia-voir-le-sender-des-messages — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-496-assistant-ia-voir-le-sender-des-messages

## Develop log

- Repos touched : api-mcp
- DTOs published : no DTO change (api-mail rend déjà `MailDto.Sender`, lu par la route `GET api/v1/Mail/folders/{dossier}/emails/{uids}` : `BuildBulkMailDto`, `MailRepository.cs`)
- Interop published : no interop change
- Commits :
  - api-mcp : f310d5c feat(mcp): render the Sender of a message written on behalf of the mailbox — task-496
- Contrat : `ApiMailHeader.Sender` ajouté (nom + adresse seulement, aucun RPPS) ; `MessageHeaderView` et `MessageView` (read_message, task-479, règle 3) portent `senderName` / `senderAddress` ; les descriptions de `list_messages`, `search_messages` et `read_message` disent ce que sont From et Sender (règle 2).
- Tests (règle 1b) : 3 unit (`SenderViewTests`), 4 intégration (`ListMessages_…Sender…`, `SearchMessages_…Sender…`, `ReadMessage_RendersTheSender…`, `TheToolDescription_ExplainsFromAndSender…` ×3 outils), via la vraie pile HTTP MCP, api-mail simulé (WireMock).
- Preuve rouge : sur le code d'avant (UnitTests.cs remis à HEAD pour compiler), les 6 tests d'intégration échouent (`KeyNotFoundException` sur `senderName` ; descriptions sans « senderName ») ; les 3 unit étaient rouges à la compilation (membres absents). Vert ensuite : 284 tests, 0 échec.
- contract_impact : `surface --consumer api-mcp` montre `sender` dans `MailDto` ; `check` rc 0 : api-mcp, client-mobile, client-angular « aucun impact » (avertissements de champs lus absents de develop : sans effet, préexistants).
- Serena : indisponible (non appelé : le changement tient en 3 fichiers de api-mcp, que Serena ne couvre pas), repli lecture directe.
- Passe qualité (/simplify) : api-mcp : no simplification applied (diff d'une trentaine de lignes de production, rien à réutiliser ni à simplifier). Vérifications mécaniques §Q 2b : un S125 relevé et réécrit avant le commit (virgule au lieu de « ; » dans un commentaire).
- Skipped (contract/excluded) : dtos-mss, interop-cda, sdk
- DOD self-check : toutes les lignes commandables vérifiées. Reste au HAG : manual test plan (assistant réel).
- Aucun RPPS rendu (test : la réponse de list_messages ne contient pas « rpps »), aucun journal ajouté.
- Green marked : api-mcp (`Tools/green/green.py`)
- Next step : /review task-496 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mcp f310d5ca0b555f87cbe0ad6cf6e55b03dbfee129
- Règle 1b : comportement (Sender rendu par list_messages, search_messages, read_message) → 4 tests d'intégration sur la vraie pile MCP, lus dans le JSON réel (`senderName`/`senderAddress`, `Null` pour un message ordinaire) → preuve rouge au `## Develop log` (6 échecs sur l'ancien code).
- Contrats (4c) : api-mcp, client-mobile, client-angular « aucun impact » (`contract_impact.py check`, rc 0).
- Revue indépendante (sous-agent) : aucun bloquant. Sécurité : seuls nom et adresse déclarés, aucun RPPS ; appelants de `MessageHeaderView` tous à jour.
- Serena : indisponible (non chargé), repli git grep.

#### Suggestions (non bloquantes)
- ⚠️ La description dit « vides » alors que les champs sont `null` : sans effet, le test affirme `null`.
- ⚠️ Un `Sender` présent mais à chaînes vides sortirait en `""` et non `null` : api-mail ne le rend que présent et différent du From, aucun test ne couvre ce cas.

#### À corriger par la reprise
Aucun.

#### Arbitrage humain
Aucun.

## E2E log

| Voie | Statut | Détail |
|---|---|---|
| mobile | skipped | api-mail, client-mobile et dtos-mss non touchés |
| angular | skipped | api-mail, client-angular et dtos-mss non touchés |

**E2E : skipped — aucune voie touchée** (la task ne touche qu'`api-mcp`, qui n'a pas de voie e2e : son filet est le test d'intégration de la règle 1b, au `## Develop log`).

## PRs
- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/5 [label: awaiting-human-merge]

### Passage 2 (validation finale) — APPROVED
- Vert de /develop réutilisé (api-mcp f310d5ca), aucun diff depuis l'approbation ; `contract_impact.py check` : aucun impact ; `## E2E log` skipped (aucune voie).
- DOD : toutes les lignes commandables vérifiées ; Manual Test Plan recopié dans la PR (HAG).

## Merged
- 2026-12-10T20:31Z — api-mcp : 26676ea (PR #5, squash). Branche supprimée (distante et locale).
- CI develop : aucune exécution rapportée sur api-mcp (aucun check configuré).
