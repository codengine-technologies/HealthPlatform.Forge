# task-591 — [BUG] L'assistant IA ouvert depuis une sélection reste caché derrière la vue chat

**Repos**: client-angular, api-mail
**Couloir**: forge-5
**Dependencies**: aucune
**Epic**: E024
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: constat humain du 2026-12-22

Correctif de l'application web (`client-angular`). `api-mail` n'est listé que pour le catalogue des scénarios e2e
(`Api/Mail/e2e/scenarios.yml`) : aucun code serveur ne change. `client-mobile` n'est pas concerné (voir « Ce qui est
établi »).

## Objectif

Sur l'application web, en mode Conversation, le dernier geste du médecin décide de ce que montre le volet de lecture :

- **Assistant après vue chat** : un fil est affiché en vue chat, le médecin sélectionne des messages dans la liste puis
  choisit l'action « IA ». L'assistant **remplace** la vue chat et travaille sur les messages sélectionnés. Le fil n'est
  plus ouvert : à la fermeture de l'assistant, le volet revient à l'affichage habituel (message sélectionné ou volet
  vide), comme quand on ferme l'assistant hors conversation. Le médecin rouvre le fil en cliquant dessus.
- **Vue chat après assistant** : l'assistant est ouvert, le médecin ouvre un fil en vue chat. La vue chat **remplace**
  l'assistant, qui se ferme et oublie les messages qui lui étaient confiés. Fermer ensuite le fil ne fait pas
  réapparaître l'assistant.

Décisions humaines du 2026-12-22 : retour au volet habituel à la fermeture de l'assistant (pas de retour à la vue
chat) ; la vue chat ouverte ensuite ferme l'assistant.

## Description du problème

Constat humain du 2026-12-22 : « Je suis sur un mail avec conversation, la vue conversation est affichée. Je
sélectionne deux mails dans la liste et je choisis l'action chat IA. La vue reste sur la conversation. »

Le médecin croit que son action n'a rien fait. L'assistant est pourtant actif, invisible : il apparaît plus tard, quand
le médecin ferme le fil, sans qu'il l'ait redemandé.

## Ce qui est établi (lecture du code, `feature/nova-mss-weda-integration`)

- **L'affichage donne la priorité à la vue chat.** Dans
  `Client/Angular/front/libs/mss/src/features/mail/mss-mail.component.html`, les deux dispositions du volet (lignes
  88-96 et 105-113) testent `mailState.openedConversation()` **avant** `mailState.isAiChatActive()`. Tant qu'un fil est
  ouvert, l'assistant ne peut pas s'afficher.
- **Ouvrir l'assistant ne ferme pas le fil.** Le bouton « IA » de la barre de sélection
  (`mail-list.component.html:503-513`, `data-testid="mail-list-ai-btn"`) appelle `openAiChat()`
  (`mail-list.component.ts:1099`), qui émet `aiChatRequested$`. L'abonné (`mss-mail.component.ts:608-615`) pose les
  messages, le dossier et `isAiChatActive = true`, sans toucher `openedConversation`.
- **Ouvrir un fil ne ferme pas l'assistant.** `MailStateService.openConversation()` (`mail-state.service.ts:2289`) ne
  touche pas `isAiChatActive` ; `closeConversation()` (`:2304`) remet seulement `openedConversation` à `null`, et
  l'assistant resté actif réapparaît alors.
- **Le mobile n'a pas ce défaut, ni ce geste.** Sur `client-mobile`, la vue chat d'un fil est une page plein écran à part
  (route `conversation/:messageId`, `app-routing.module.ts:151-156`), et l'assistant s'ouvre dans une fenêtre modale
  (`ai-chat.component.html:1`). On ne peut pas sélectionner des messages de la liste pendant qu'un fil est ouvert en vue
  chat.
- **Le filet ne l'a pas vu.** `E2E-AI-001` ouvre l'assistant depuis une sélection sans fil ouvert, et les scénarios
  `E2E-CONV-*` n'ouvrent jamais l'assistant. Aucun scénario n'enchaîne les deux.

## Résultat observé

L'action « IA » sur une sélection laisse la vue chat affichée. L'assistant apparaît plus tard, à la fermeture du fil.

## Résultat attendu

Voir l'Objectif : le dernier geste gagne, dans les deux sens.

## Critères d'acceptation

1. Mode Conversation, fil ouvert en vue chat ; deux messages sélectionnés dans la liste ; action « IA » → le volet
   affiche l'assistant, qui travaille sur ces deux messages ; la vue chat n'est plus affichée.
2. Puis fermeture de l'assistant → le volet montre l'affichage habituel, pas la vue chat du fil.
3. Assistant ouvert ; ouverture d'un fil en vue chat → la vue chat s'affiche ; puis fermeture du fil → l'assistant ne
   réapparaît pas.
4. Non-régression : hors vue chat, l'action « IA » sur une sélection ouvre l'assistant comme aujourd'hui
   (`E2E-AI-001`) ; ouvrir un fil sans assistant ouvert l'affiche en vue chat comme aujourd'hui (`E2E-CONV-003`) ;
   la rédaction d'un message garde sa priorité sur les deux.

## Pistes de correction

Un seul état « ce que montre le volet » à la place de deux drapeaux indépendants, ou, au plus simple, chaque ouverture
ferme l'autre : l'ouverture de l'assistant ferme le fil, l'ouverture d'un fil ferme l'assistant (même nettoyage que
`closeAiChat()` : messages et dossier oubliés). Le choix revient à `/develop`, dans le respect de `front/CLAUDE.md`
(signals, store).

## Definition of Done

- [ ] Tests unitaires (Vitest) des deux transitions : ouvrir l'assistant ferme le fil ; ouvrir un fil ferme l'assistant
      et oublie ses messages. Chaque test vu rouge sur le code actuel.
- [ ] Test de composant de `mss-mail` : fil ouvert, puis assistant demandé → `mss-ai-chat-panel` rendu,
      `mss-mail-conversation` absent ; et le sens inverse.
- [ ] Scénario **E2E-AI-003** v1 ajouté dans `Api/Mail/e2e/scenarios.yml` (« L'assistant ouvert depuis une sélection
      remplace la vue chat, et la vue chat ouverte ensuite le remplace »), `clients` : `angular: requis`,
      `mobile: non-applicable — sur l'application mobile, la vue chat est une page plein écran à part : on ne sélectionne
      pas de messages de la liste pendant qu'un fil y est ouvert`. Implémenté dans la suite Angular (`e2e/mss-e2e`).
- [ ] Trou du filet : scénario E2E-AI-003 prouvé rouge sur le bug non corrigé (la vue chat reste affichée après l'action
      « IA »), ligne ajoutée dans `conventions/e2e.md` (deux panneaux du volet de lecture ouverts l'un après l'autre :
      chaque scénario d'un panneau vérifie qu'il prend la place de l'autre).
- [ ] `E2E-AI-001` et `E2E-CONV-003` toujours verts (socle et scénarios créés joués par `/e2e`).
- [ ] Build et suite complète de `client-angular` verts (`cd Client/Angular/front && npm ci && npm run build && npm test`).
- [ ] `data-testid` conservés sur les éléments interactifs touchés ; aucun libellé en dur ajouté.
- [ ] Aucun code serveur modifié (`api-mail` : seul `e2e/scenarios.yml` change).

## Manual Test Plan

1. Lancer la plateforme comme d'habitude (AppHost de l'API) et l'application web :
   `cd Client/Angular/front && npm run start:weda2`, puis ouvrir la messagerie.
2. Dans les Paramètres, choisir le **mode Conversation**.
3. Dans la Boîte de réception, cliquer sur une ligne de fil (au moins deux messages) : la vue chat du fil s'ouvre.
4. Cocher deux messages dans la liste, puis cliquer sur **IA** dans la barre de sélection.
   **Attendu** : l'assistant s'affiche à la place de la vue chat et propose son résumé des deux messages.
5. Fermer l'assistant. **Attendu** : le volet montre l'affichage habituel, pas la vue chat.
6. Rouvrir l'assistant sur une sélection, puis cliquer sur une ligne de fil. **Attendu** : la vue chat s'affiche.
   Fermer le fil. **Attendu** : l'assistant ne réapparaît pas.
7. Non-régression : en mode Liste, sélectionner deux messages et cliquer sur **IA** : l'assistant s'ouvre comme avant.

Données : une boîte de test avec au moins un fil de deux messages et deux autres messages (seed `boite-praticien` de la
recette ou de l'e2e). Aucune donnée réelle de patient.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif d'affichage de l'application web, sans exigence nouvelle
- **Vague Ségur** : hors Ségur — comportement d'interface rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR concernée
- **INS** : non applicable — aucune donnée patient manipulée ni affichée en plus
- **Authentification PS** : inchangé — session PSC existante, aucun nouveau flux
- **Habilitations** : inchangé — l'assistant lit les messages de la boîte ouverte, comme aujourd'hui
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : inchangé — aucun acte nouveau ni modifié sur la boîte ; seul l'affichage du volet change
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement : l'assistant reçoit les messages que le médecin a
  sélectionnés, comme aujourd'hui
- **MSSanté** : non applicable — aucun envoi ni réception modifiés
- **Sécurité / confidentialité** : inchangé — aucune donnée nouvelle exposée ; l'assistant fermé par l'ouverture d'un fil
  oublie les messages qui lui étaient confiés
- **Boîte partagée (règle 14)** : non applicable — aucune action nouvelle sur la boîte, aucune donnée écrite

## Branches
> **Pré-flight** : bascule de `client-angular` fix/hpf-task-576-prescription-budget-de-production (task-576 en archived-) → feature/nova-mss-weda-integration @bf95153e.

- `api-mail` (pushed) : fix/hpf-task-591-assistant-ia-depuis-une-selection — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-591-assistant-ia-depuis-une-selection
- `client-angular` (pushed, TFS) : fix/hpf-task-591-assistant-ia-depuis-une-selection — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-591 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 52 s | — | — | — | — |
| **Total cycle** | | **52 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
