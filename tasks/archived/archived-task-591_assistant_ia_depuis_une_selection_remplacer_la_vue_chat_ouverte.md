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
| /develop | ok | 1 h 40 min | 3 (2 min 51 s) | 4 (39 min 11 s) | — | api-mail 1B/2T, client-angular 2B/2T |
| /review-code | ok | 1 min 25 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | ok | 1 min 27 s | — | — | — | — |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 6 min 01 s | — | — | — | e2e ×2 (3 min 49 s) |
| /review | ok | 3 min 08 s | 1 (1 min 18 s) | — | — | api-mail 1B/0T |
| /tech-writer | ok | 43 s | — | — | — | — |
| **Total cycle** | | **1 h 54 min** | **4 (4 min 09 s)** | **4 (39 min 11 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×1 (45 s)

## Develop log

- Repos touched : client-angular, api-mail (catalogue e2e seul, aucun code serveur)
- DTOs published : no DTO change — Interop published : no interop change
- `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14 champs lus absents d'origin/develop, lecture tolérante) ; client-angular aucun impact (avertissement : 13 champs, idem)
- Serena : non sollicité, recensement des appelants par `grep -rn` sur `libs` et `apps` (deux méthodes du service d'état)
- frontend-design : sans objet (aucun gabarit, style ni libellé touché : logique du service d'état seulement)
- **Points d'entrée recensés** (`action-a-deux-entrees`) :
  - ouverture de l'assistant : un seul, la barre de sélection de la liste (`mail-list.component.ts` `openAiChat()` → `aiChatRequested$`) ;
  - ouverture de la vue chat : la ligne d'un fil (`mail-list` `selectThreadRow` / `openConversation`) et « Voir en conversation » du détail (`mail-detail` `openConversation`), tous deux par `MailStateService.openConversation` ;
  - mobile : assistant en fenêtre modale (`openAiChat$`), vue chat sur une route plein écran à part : geste impossible, non concerné (colonne `mobile: non-applicable` du catalogue).
- **Correctif** : `MailStateService.openAiChat(request)` ferme la vue chat puis ouvre l'assistant ; `MailStateService.openConversation` ferme l'assistant (`closeAiChat()`, messages et dossier oubliés). `closeAiChat()` passe du composant `mss-mail` (privé) au service d'état ; `mss-mail` n'écrit plus les drapeaux de l'assistant lui-même. Le gabarit est inchangé : les deux panneaux ne sont plus jamais actifs ensemble.
- **Tests unitaires** (`mail-state.service.spec.ts`, 4 tests task-591) : vus rouges sur `openAiChat` / `closeAiChat` ajoutés sans fermeture croisée (« expected { messageId: '<fil@x>' … } to be null », « expected true to be false »), verts après.
- **Test de composant** (`mss-mail.component.ai-conversation.spec.ts`, 4 cas : deux sens × avec / sans volet de lecture, enfants non rendus) : rouge avant le correctif (`{ aiChat: false, conversation: true }` au lieu de `{ aiChat: true, conversation: false }` ; assistant réapparu à la fermeture du fil), vert après.
- **E2E-AI-003 v1** : entrée ajoutée à `Api/Mail/e2e/scenarios.yml` (angular requis, mobile non-applicable), test dans `front/e2e/mss-e2e/specs/functional.e2e.ts` (après E2E-CONV-003). Catalogue relu (`yaml.safe_load`) et `ScenarioCatalogTests` 20/20 verts ; `tsc -p e2e/mss-e2e/tsconfig.json` vert ; identifiant libre sur les branches d'api-mail.
- **Preuve par mutation e2e** (banc `--serve-only`, marqueur compté à 1 dans le source puis lu dans les chunks servis) :
  - M1 `openAiChat` sans `closeConversation()` (bug d'origine, banc monté muté) → rouge sur « l'assistant s'affiche » (attendu 1, reçu 0) : trou du filet prouvé rouge sur le bug non corrigé ;
  - M2 `openConversation` sans `closeAiChat()` → rouge sur « l'assistant ne réapparaît pas » (attendu 0, reçu 1), après réordonnancement de l'étape 5 (premier essai rouge sur l'assertion voisine « le volet montre le message ») ;
  - restauré (marqueur absent des chunks) : `--grep "E2E-MAIL-002|E2E-CONV-003|E2E-AI-003"` 3 verts (scénario neuf rejoué après « tout marquer lu »), puis E2E-AI-001 vert.
- **Trou du filet** : ligne ajoutée dans `conventions/e2e.md` (« Trous du filet », task-591).
- Commits :
  - client-angular : 65c23f01 fix(mss): l'assistant IA ouvert depuis une sélection remplace la vue chat, et la vue chat le remplace ; 907fe52f refactor(mss): simplify pass (/simplify)
  - api-mail : 5f393298 test(e2e): E2E-AI-003 v1 — l'assistant ouvert depuis une sélection remplace la vue chat
- Local build / test : client-angular `npm run build` vert, `npm test` vert (13 tâches ; mss-lib 232 fichiers, 2 940 tests) avant et après la passe qualité
- Passe qualité (/simplify), faite sans sous-agent (le brief du worker les exclut), quatre angles relus sur le diff :
  - Applied & committed : client-angular : 2 fichiers (907fe52f) : table des deux dispositions partagée dans le spec de composant, deux commentaires en ligne qui répétaient la JSDoc retirés
  - No change : api-mail (catalogue YAML seul)
  - Écarté : remplacer les deux drapeaux par un seul état « panneau du volet » (plus profond, mais touche tous les lecteurs de `isAiChatActive` et le gabarit : hors du diff ; la fermeture croisée dans le service d'état suffit, piste autorisée par la task)
- ESLint des fichiers touchés : 0 erreur (avertissements existants : `max-lines`, `require-example` sur des lignes non touchées) ; fins de ligne homogènes
- api-mail : build vert ; suite complète verte (domain 389, infrastructure 761, api 1 533, application 4 984, integration 1 680 + 18 ignorés, 33 min). Un premier passage a été coupé à 30 min par la limite d'une commande de fond (4 projets verts, intégration en cours), puis rejoué en entier.
- DOD self-check : 8/8 vérifiables — tests unitaires des deux transitions vus rouges ; test de composant `mss-mail` deux sens ; E2E-AI-003 v1 au catalogue et dans la suite Angular ; trou du filet prouvé rouge et consigné dans `conventions/e2e.md` ; E2E-AI-001 et E2E-CONV-003 verts sur le banc ; build et suite client-angular verts ; aucun `data-testid` ni libellé touché ; api-mail : seul `e2e/scenarios.yml` change.
- Green marked : client-angular (907fe52f), api-mail (5f393298) (`Tools/green/green.py`)
- Next step : /review task-591 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : client-angular 907fe52f ; api-mail 5f393298
- Relecteur : agent `reviewer` (indépendant). Serena : non sollicité, repli `git grep` sur `front/libs` et `front/apps`.
- 4a (règle 1b) : aucun endpoint serveur modifié (api-mail : seul `e2e/scenarios.yml`). Le test d'intégration du parcours est son scénario e2e (règle 1c) :
  - assistant sur une sélection remplace la vue chat → E2E-AI-003 étape 2 + test de composant → M1 (bug d'origine) + test de composant vu rouge ;
  - fermer l'assistant ne rouvre pas la vue chat → E2E-AI-003 étape 3 + test de composant → test de composant vu rouge ;
  - la vue chat remplace l'assistant, qui ne revient pas → E2E-AI-003 étapes 4-5 + test de composant → M2.
- 4b (clause DOD) : E2E-AI-003 v1 au diff du catalogue, déclaré `scenario('E2E-AI-003', 1)` dans la suite Angular ; mobile non-applicable avec sa raison.
- 4c : api-mcp aucun impact ; client-mobile aucun impact (avertissement lecture tolérante) ; client-angular aucun impact (avertissement lecture tolérante).
- Appelants hors diff : `openConversation` n'est appelé que sur un geste du médecin (`mail-list` ligne de fil, `mail-detail` « Voir en conversation ») ; aucune écriture des drapeaux de l'assistant hors du service.
- Bloquants : aucun. Arbitrages : aucun.
- ⚠️ Suggestions (non bloquantes) :
  - un message simple cliqué pendant que l'assistant est ouvert laisse l'assistant devant le détail (comportement antérieur, hors périmètre) : à soumettre au PO si le médecin s'en plaint ;
  - à terme, un seul état « panneau du volet » à la place des deux drapeaux.

## Sonar log

Sonar : non joué — aucun fichier analysé par Sonar dans le diff d'api-mail (seul `e2e/scenarios.yml` change). Skip mesuré (décision humaine du 2026-11-19, task-485). Pas de table de KPIs.

## Lint log

- Base : origin/feature/nova-mss-weda-integration ; périmètre tag:scope:mss (`nx affected -t lint`, 4 tâches vertes, 0 erreur).
- Fichiers touchés relus par `eslint --format json` et attribués par `git diff -U0` : 10 avertissements, tous sur des lignes existantes (`max-lines`, `jsdoc/require-example`), 0 sur les lignes de la task.
- lint clean → aucune correction, aucun commit ; vert de /develop toujours valide (907fe52f).

## Lint mobile log

- skipped — client-mobile non touché (absent des Repos, arbre propre)

## E2E log

Socle + 1 scénario créé — E2E-AI-003 (v1).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché (catalogue) | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 49 s |
| angular | client-angular et api-mail touchés | ✅ verte (jouée, avec mobile) | 2 verts dont 1 flaky, 0 rouge, 0 quarantaine | 3 min 46 s |

- Phases (voies jouées, `{voie}-lane.json`) : mobile — montage 96 s (build 19 + reset 1 + apphost 34 + seed 42), suite 44 s, parité 1 s, démontage 2 s ; angular — montage partagé 96 s, suite 129 s, parité 1 s
- Périmètre : `socle,E2E-AI-003` (identique dans `scope.txt` et les deux `*-lane.json`)
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ fix/hpf-task-591-assistant-ia-depuis-une-selection (5f393298)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun gabarit modifié ; spec Angular modifié)
- Démontage : complet (aucun conteneur e2e résiduel ; ports 5052, 3993, 3465, 3143 signalés encore occupés par l'orchestrateur à l'instant du démontage, libres 10 s plus tard)
- Registre des flaky : E2E-COMPOSE-001 (angular) passé à 12 occurrences dans `conventions/e2e.md`, stabilisation déjà demandée

Socle + 1 scénario créé : E2E-AI-003

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « rédaction — envoyer, recevoir, lire, supprimer » (E2E-COMPOSE-001)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-AI-003 | 1 | headless | L'assistant ouvert depuis une sélection remplace la vue chat, et la vue chat ouverte ensuite le remplace | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/433 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12789 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`
- À merger ensemble (règle 11), api-mail d'abord.

## Merged

- **Date** : 2026-12-23, par `/merge task-591 --i-tested` (HAG, geste humain).
- `api-mail` : PR #433 squash `ef4419c7` (ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f), label `awaiting-human-merge` retiré, branche `fix/hpf-task-591-assistant-ia-depuis-une-selection` supprimée (distante ; pas de copie locale sur le poste).
- `client-angular` : PR Azure DevOps 12789 complétée (squash) dans `feature/nova-mss-weda-integration` (`9c4a59cf`), branche source supprimée sur TFS ; clone local synchronisé par `git merge origin/feature/nova-mss-weda-integration`.
- CI `develop` api-mail : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51203904602
- e2e de nuit : nuit du 2026-12-22 verte.
- Staging : aucune branche de staging (task lancée par `/pilote`).
