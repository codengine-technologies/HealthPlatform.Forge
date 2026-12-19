# todo-task-546.md — Liste des messages au clavier

**Repos**: client-angular, api-mail
**Couloir**: forge-5
**Dependencies**: aucune (task-545 touche aussi le regroupement par fil de la liste : conflit possible, réglé par la PR)
**Epic**: E029
**EpicTitle**: Vue messagerie de weda2 : charte, clavier et vocabulaire

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot B), demandée
> par l'humain. Découpage en sept US (task-546 à task-552) validé par l'humain le même jour.

## Objectif

En tant que médecin qui trie sa messagerie dans weda2, je veux parcourir, ouvrir et sélectionner mes messages au
clavier, et atteindre chaque commande de la page avec un nom lisible.

`api-mail` n'est touché que par le catalogue e2e. Le seul client est `client-angular` : l'application mobile est
tactile et n'a pas de parcours au clavier.

**Aucune règle du serveur, aucune route, aucun contrat ne change.** Les gestes faits au clavier appellent les mêmes
actions que la souris.

### Ce qui est établi (code relu le 2026-12-18, branche `feature/nova-mss-weda-integration`)

- Une ligne de message (`mss-mail-header`, `mail-header.component.html`) est un `<div (click)>` : ni `tabindex`, ni
  gestion des touches. `mail-list.component.ts` et `mail-header.component.ts` n'ont aucun `HostListener` ni
  `keydown`. La liste n'est pas atteignable au clavier.
- Les actions d'une ligne (`.mail-line-actions`) ont `opacity: 0; pointer-events: none` et n'apparaissent qu'à
  `.mail-header:hover` (`mail-header.component.scss`, vers la ligne 337). Aucun `:focus-within`.
- 25 boutons faits d'une seule icône n'ont ni `aria-label`, ni `title`, ni texte, dans 13 fichiers hors du
  périmètre de task-542 et task-543 : `mail-search` (4), `mail-tag` (4), `mail-folder-list` (3), `mail-list` (3),
  `ai-chat-panel` (2), `mail-search-results` (2), `duplicate-cleanup-dialog`, `mail-conversation`,
  `mail-folder-item`, `mail-search-patient-picker`, `mail-search-sender-picker`, `mail-search-history`,
  `ui/error-reference` (1 chacun). Exemple : le bouton du mode sélection (`mail-list.component.html`, vers la
  ligne 106), qui n'a pas non plus de `data-testid`.
- 6 feuilles de style suppriment le contour de focus (`outline: none` ou `0`) sans `:focus-visible` :
  `ai-chat-panel`, `mail-compose`, `chat-composer`, `mail-folder-list`, `mail-tag`, `ui/html-editor`.

## Règles

1. **Entrer dans la liste** : la touche Tab arrive sur une seule ligne : le message ouvert, sinon le premier de la
   liste. Un second Tab sort de la liste. Une ligne qui a le focus a un contour visible.

   > **Précisé par l'humain le 2026-12-19** (`questions/task-546.md`, option A) : sur une ligne qui a des actions,
   > Tab parcourt les actions de cette seule ligne (règle 5), puis sort de la liste sans traverser les autres
   > lignes ; ↑ et ↓ changent de ligne. Le « second Tab sort de la liste » vaut pour une ligne sans action.
2. **Se déplacer** : ↑ et ↓ passent à la ligne précédente ou suivante, Début et Fin à la première ou la dernière
   ligne affichée. Sur la dernière ligne, ↓ ne fait rien : la page suivante reste un geste explicite, avec les
   boutons de pagination.
3. **Ouvrir** : Entrée ouvre le message de la ligne, comme un clic. Avec le volet de lecture, le focus reste sur la
   ligne, pour continuer à parcourir. Sans volet de lecture, « Retour » rend le focus à la ligne du message qu'on
   vient de quitter.
4. **Sélectionner** : en mode sélection, Espace coche ou décoche la ligne, et le compteur « N sélectionné(s) » se met
   à jour comme au clic. Hors mode sélection, Espace ouvre le message, comme Entrée.
5. **Actions d'une ligne** : elles apparaissent quand la ligne, ou l'une de ses actions, a le focus, exactement comme
   au survol. Elles s'atteignent par Tab depuis la ligne. **Aucun raccourci clavier de suppression** n'est ajouté.
6. **Noms des commandes** : chaque bouton fait d'une seule icône porte un nom accessible, qui est le texte de son
   infobulle ou, à défaut, son action en clair. C'est le cas notamment de :
   - « Mode sélection » (avec un `data-testid` `mail-list-selection-toggle`) ;
   - « Nouveau dossier », « Créer le dossier », « Annuler la création » ;
   - les boutons de la recherche, des étiquettes, de l'assistant et de la conversation.

   La liste complète est relevée dans « Ce qui est établi » : 25 boutons dans 13 fichiers.
7. **Contour de focus** : les 6 feuilles de style qui suppriment le contour affichent à la place un contour
   `:focus-visible`, pris dans les jetons du design system (`--ds-color-border-focus`, voir `conventions/angular.md`,
   `jeton-ds-inexistant`).
8. **Hors périmètre** :
   - les fichiers que réécrivent task-542 et task-543 (détail du message, panneau latéral, biologie, acquittement,
     pièces jointes), repris par task-551 ;
   - l'application mobile, qui est tactile et n'a pas de parcours au clavier ;
   - les raccourcis de commande (répondre, supprimer…) ;
   - le vocabulaire des libellés (task-548) et les couleurs (task-549).

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Tests de composant de `mss-mail-list` / `mss-mail-header` : ↑ / ↓ / Début / Fin déplacent le focus ; Entrée
      ouvre le message ; Espace coche en mode sélection et met à jour le compteur ; une seule ligne atteignable par
      Tab ; actions visibles au focus. Chaque test vu rouge sur le code d'avant.
- [ ] Test de composant qui vérifie qu'aucun bouton fait d'une seule icône n'est sans nom accessible, dans les
      composants du périmètre. Vu rouge sur le code d'avant (25 boutons). C'est la prévention de ce défaut.
- [ ] `:focus-visible` présent dans les 6 feuilles de style qui suppriment le contour (vérifiable par `grep`)
- [ ] `data-testid` sur chaque élément interactif ajouté ou modifié, dont `mail-list-selection-toggle`
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] Scénario E2E-INBOX-002 v1 « Parcourir, ouvrir et sélectionner les messages au clavier » ajouté dans
      `Api/Mail/e2e/scenarios.yml` (`clients` : `mobile: non-applicable` — application tactile, aucun parcours au
      clavier ; `angular: requis`), implémenté dans `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`, vu
      rouge puis vert
- [ ] `/e2e` vert : socle plus E2E-INBOX-002

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Données : une boîte avec au moins 5 messages, dont un non lu.

1. Tab jusqu'à la liste : la première ligne a un contour visible. ↓ deux fois, puis Entrée : le troisième message
   s'ouvre dans le volet, et le focus reste sur sa ligne.
2. Fin, puis Début : le focus va à la dernière ligne, puis à la première.
3. Tab depuis une ligne : ses actions apparaissent (« Marquer lu », « Marquer important », « Supprimer »…) et
   s'atteignent une à une.
4. Activer le mode sélection au clavier (le lecteur d'écran annonce « Mode sélection »). Espace sur deux lignes :
   « 2 sélectionnés ».
5. Avec un lecteur d'écran (NVDA) ou l'inspecteur d'accessibilité du navigateur, parcourir les dossiers, la recherche
   et les étiquettes : aucun bouton n'est annoncé « bouton » sans nom.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — accessibilité de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée nouvelle. Les noms accessibles ne portent jamais d'identité patient en plus
  de ce que l'écran affiche déjà.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau, seulement un autre moyen de faire les mêmes.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau. Ouvrir, sélectionner ou marquer au clavier appelle les mêmes routes, tracées
  au nom de leur auteur réel (règle 14 de `CLAUDE.md`).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> **Pré-flight** — api-mail basculé : feat/hpf-task-472-regle-14-chaque-personne-son-acces (task-472 en done-) → develop @46c8fcb1
> forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé). Journal synchronisé par `lane.sh sync` avant réservation.

- `client-angular` (pushed, TFS) : feat/hpf-task-546-liste-des-messages-au-clavier — depuis feature/nova-mss-weda-integration @f711f3a4
- `api-mail` (pushed) : feat/hpf-task-546-liste-des-messages-au-clavier — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-546-liste-des-messages-au-clavier

## Retours de recette

### Recette du 2026-12-19 — **ok** (humain, poste)

- Commits montés : api-mail `dd927186` (feat/hpf-task-546-liste-des-messages-au-clavier + fusion locale de `develop`, 3 commits), client-angular `79d9a440` (feat/hpf-task-546-liste-des-messages-au-clavier + fusion locale de `feature/nova-mss-weda-integration`, 3 commits), client-mobile `ad2d91c` (`develop`, non touché par la task).
- Vérifié par l'humain dans weda2, page `/mail` : le Manual Test Plan (entrée dans la liste par Tab et contour de focus, ↑/↓/Début/Fin, Entrée qui ouvre en gardant le focus sur la ligne, actions de ligne au focus et parcours par Tab, mode sélection et Espace, noms accessibles des boutons faits d'une seule icône).
- Aucun écart relevé.

## Timings

*(généré par `tools/timing/report.sh --task task-546 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | failed | 8.2 s | 2 (2 min 06 s) | — | — | client-angular 1B/0T, api-mail 1B/0T, Pré-flight refusé, task-543 en wip- sur api-mail et client-angular |
| /develop | ok | 31 min 04 s | 7 (2 min 28 s) | 6 (35 min 24 s) | — | api-mail 2B/2T, client-angular 4B/4T, client-mobile 1B/0T, e2e ×8 (15 min 16 s) |
| /review-code | ok | 5 min 16 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | ok | 39 s | 2 (2 min 14 s) | 1 (2 min 56 s) | — | 1 itération(s), client-angular 2B/1T, Dérogation humaine budget MSS, lint, weda2 et tests verts |
| /lint-mobile | skipped | 0.1 s | — | — | — | aucun changement mobile |
| /e2e | ok | 3 min 24 s | — | — | — | e2e ×2 (2 min 54 s), Socle + E2E-INBOX-002, mobile 1/1, angular 3/3, parité verte |
| /review | ok | 5 min 22 s | 3 (2 min 50 s) | 3 (2 min 07 s) | — | client-angular 2B/2T, api-mail 1B/1T, APPROVED, deux PR ouvertes en attente de recette humaine |
| /tech-writer | ok | 50 s | — | — | — | E029, 3 tâches liées, 0 RG modifiée, modèle task-driven |
| /recette | ok | 7 min 51 s | — | — | — | — |
| **Total cycle** | | **54 min 37 s** | **14 (9 min 40 s)** | **10 (40 min 28 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×8 (2 min 55 s), restore ×1 (8.0 s)

## Develop log

Reprise de /develop après décision A. Seule task wip de forge-5.
- frontend-design : appliqué (liste et en-tête des messages, commandes et champs de la messagerie).
- Conserver la disposition et les boutons de la charte weda2. Le contour utilise `--ds-color-border-focus`.
- Une seule ligne active expose ses actions au clavier, dans leur ordre visuel. Les flèches changent de ligne.
- Reprendre les noms des infobulles sans ajouter de données personnelles.
- Serena : indisponible (connecteur absent), repli git grep.

### Preuves de développement

- api-mail limité à `e2e/scenarios.yml`. Aucun changement DTO, interop, route, stockage ni endpoint. E2E-INBOX-002 v1 libre sur les branches distantes, catalogue relu par PyYAML, ScenarioCatalogTests 20/20.
- Vitest ciblé depuis `front/libs/mss` (option `--root libs/mss`). Le premier lancement depuis front sans cette racine n'a trouvé aucun test et ne compte pas. Sur le code précédent, 7 tests rouges, 51 verts. Après modification, 58/58. Les six cas de liste passent par le parent réel et ses lignes. Le parcours de Tab suit les arrêts du DOM sous jsdom, avec contrôle de document.activeElement. Le navigateur vérifie la vraie tabulation et les styles absents sous jsdom.
- Le contrôle des 13 gabarits a relevé 25 commandes sans nom explicite ni texte fixe garanti, dont 8 icônes seules et des libellés interpolés. Sur cette base, 3 cas dans mail-tag et 2 dans mail-conversation. Les noms reprennent uniquement les informations déjà affichées.
- E2E-INBOX-002 avant correction, échec sur le focus de la première ligne. Sur le premier correctif, échec sur Retour sans volet (zéro ligne au premier rendu). Attendre la fin du chargement, puis restituer le focus une seule fois si l'utilisateur n'a pas choisi une autre cible. Vert avec et sans volet. Mutation des tabindex des actions, toutes les lignes exposées, échec sur le focus de la pagination après les actions de la première ligne (ligne 189). Restauration vérifiée puis 1/1 vert en 16,8 s sans reprise Playwright.
- Les deux suites e2e compilent (tsc). ESLint des fichiers touchés après correction automatique du formatage, 0 erreur, 36 avertissements dont fichiers ignorés.
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

- client-angular, build de production réussi, npm test 12/12 cibles Nx sans cache (4 min 11 s). Les six feuilles de style rétablissent le contour. Manuel HAG à faire sur le lecteur d'écran.
- Démontage serve-only signalé forcé après 3 min. Le backend avait fini, deux processus enfants zombies, aucun conteneur e2e restant. Fichiers STOP retirés.
- api-mail 30cea5fa (catalogue seul), build vert, suite complète 9 106 réussites, 19 ignorés, zéro échec. client-angular ed0c2a20 (28 fichiers), build et suite complets verts. Branches poussées et empreintes marquées par green.py.
- Passe qualité §Q sur les deux diffs, effectuée directement selon le playbook (outil natif /simplify absent). Réemploi des actions de clic, de isSameMail et du harnais de liste, aucun nettoyage supplémentaire. Contrôles mécaniques sans anomalie.
- DOD vérifiable à ce stade 8/9. Reste la porte /e2e après la revue anticipée.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Relecteur indépendant `reviewer` de la forge, lancé en lecture seule par Claude CLI. Aucun bloquant, aucun arbitrage.
- api-mail approved at `30cea5fae8b447f24b8bf5905753c7286827ca42`. Catalogue seul, E2E-INBOX-002 v1, aucun endpoint modifié (1b).
- client-angular approved at `ed0c2a20ba7b4a8b3b15ada9b85c016297801e5a`. Navigation, ouverture, retour et sélection → tests de composant et E2E-INBOX-002 v1 rouges avant correction, puis verts. Sortie de liste → mutation des tabindex rouge, restauration verte. Noms → mail-button-names.spec.ts rouge puis vert.
- Suggestions sans blocage en recette : vérifier le rôle annoncé et l'état coché sur la ligne, le parcours fléché des résultats de recherche, et surveiller la concordance entre noms explicites et textes dynamiques.
- Serena : indisponible (permission refusée au relecteur), repli git grep.
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Au contrôle des empreintes, aucun diff sur les deux dépôts depuis la revue indépendante. Aucun nouveau symbole à relire. Aucun bloquant. Les trois suggestions du passage 1 sont reprises en recette.
- api-mail, build + tests de /develop réutilisés (30cea5fa). Catalogue seul, aucun comportement d’endpoint ni contrat modifié. Verrou 1b sans objet.
- client-angular, build + tests de /develop réutilisés (ed0c2a20). Tests de focus sur les vraies cibles et mutation rouge de la sortie de liste, voir les preuves de développement.
- 9 critères de fin vérifiés. Six feuilles avec focus visible, identifiants de test, noms accessibles, scénario E2E-INBOX-002 v1 requis sur Angular, deux rapports exécutés et parité verte. Lecture effective avec NVDA et recette visuelle à réaliser par l’humain.
- Contrôle des consommateurs
  - api-mcp        : aucun impact
  - client-mobile  : aucun impact
  - client-angular : aucun impact
- Étape 8, intégration de c3524480 et a3264a4e sans conflit sur les branches de travail. Empreintes git patch-id identiques avant et après. Sur 9eb1985a et bb038fb2, builds API et weda2, tests de catalogue 20/20, compilation TypeScript E2E et suite Angular 12/12 (9 en cache) réussis. Suite API complète et deux voies E2E jouées avant la synchronisation, sans rejeu après.
- Prévention dans E2E-INBOX-002, contrôler la cible réelle de Tab après la dernière action pour détecter les arrêts sur les lignes inactives.

## Sonar log

- skipped — aucun fichier analysé par Sonar, seul le catalogue e2e change.

## Lint log

- Mode affected, base `origin/feature/nova-mss-weda-integration`. Lint restreint à mss-lib et mss-e2e par nx run-many, puis ESLint JSON et --fix sur les fichiers touchés (repli task-367). Build et tests sans restriction de projet.
- Lint des projets réussi. Sur les fichiers touchés, 0 erreur, 36 avertissements, aucune correction proposée. 23 fichiers ignorés, 5 max-lines, 7 jsdoc/require-example et 1 complexity hors lignes ajoutées.
- Itération 1/5. Aucun fichier changé, patch initial vide et arbre propre. Pas de restauration nécessaire. Pas de nouveau lint après échec du build.

| Itération | Erreurs avant | Erreurs après | Build | Tests |
|---|---|---|---|---|
| 1 | 0 | 0 (arbre identique) | weda2 vert, mss rouge | 3/3 cibles vertes sans cache |

`mss:build:production` dépasse la limite de 1 Mo (2,37 Mo sur ed0c2a20, 2,36 Mo en extraction isolée de f711f3a4). Arrêt au contrôle de build, voir `questions/task-546.md`. Le parcours clavier a été joué isolément en développement. La porte /e2e reste à jouer.

### Reprise du 19/12/2026 après décision humaine

- Dérogation limitée à l’échec de `mss:build:production` sur le budget initial de **1 Mo**. La base f711f3a4 produit **2,36 Mo** et la branche ed0c2a20 **2,37 Mo**, soit environ +0,01 Mo (+0,4 %). Le dépassement sera traité séparément. Budget et project.json inchangés.
- Même code, arbre propre et empreinte de /develop confirmée. Réutilisation du build weda2 vert et des 3/3 tests Nx affectés sans cache de l’itération 1. Lint final réussi sur les deux projets (cache Nx), ESLint relancé sur 28 fichiers, 0 erreur, 36 avertissements inchangés et 0 correction possible. Aucune autre dérogation.

- Mesure de contrôle après synchronisation, même échec isolé sur bb038fb2 à 2,37 Mo. Build weda2 vert.

## Lint mobile log

- skipped — aucun changement mobile.

## E2E log

Socle + 1 scénario créé — E2E-INBOX-002 v1.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | catalogue modifié | ✅ jouée avec Angular | 1/1 vert | 173 s |
| angular | weda2 et catalogue modifiés | ✅ jouée avec mobile | 3/3 verts | 170 s |

- Montage commun 93 s, suites mobile 42 s et Angular 75 s, parité 0,6 s et 0,7 s, démontage 2 s.
- Catalogue `Api/Mail/e2e/scenarios.yml` sur la branche task-546. Aucun flaky, aucune quarantaine, aucune divergence ni parcours modifié sans scénario.
- Démontage complet. Alerte transitoire sur quatre ports, six ports libres au contrôle, aucun conteneur résiduel.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-002 | 1 | headless | Parcourir, ouvrir et sélectionner les messages au clavier | ✅ | — |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/420
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12693

Descriptions, liens croisés et label `awaiting-human-merge` vérifiés. Après recette humaine de la fonctionnalité complète, intégrer le catalogue avant le client.

## Merged

Mergée le 2026-12-19 par l'humain (`/merge task-546 --i-tested`, après recette humaine ok du même jour).

- `api-mail` : PR #420, squash `0b49c09f` sur `develop` ; CI develop verte (run 50543502840).
- `client-angular` : PR 12693 complétée, squash `a4225678` sur `feature/nova-mss-weda-integration`.
- Branches `feat/hpf-task-546-liste-des-messages-au-clavier` supprimées (distantes ; aucune branche locale restante).
