# todo-task-566.md — Mesures de la charte, lot 5 : tableau de bord et journal d'audit

**Repos**: client-angular
**Couloir**: forge-4
**Synchronisations**: 2
**Dependencies**: task-558 et task-559 (mergées : couleurs de ces pages), task-562 (mergée : garde-fou stylelint)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19 : « ajoute des tâches pour finir ce travail d'alignement » avec le design
> system Weda. Les lots de couleurs (task-549 à task-551, task-557 à task-561) alignent les couleurs et les tailles de
> texte. Restent les **mesures** (cette série, task-562 à task-567) et les **composants** (task-568 à task-573).
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une valeur hors de l'échelle Weda s'arrondit à la plus proche ; à égale distance, la plus grande
>   (posée pour les tailles de texte, étendue ici aux mesures, voir la règle 2).
> - 2026-12-19 : les mesures sont alignées par une série à part, après les couleurs : des décalages de quelques
>   pixels sont acceptés, à la différence des lots de couleurs (« rien ne bouge de place »).
>
> **Ordre** : chaque lot part après le merge du lot de couleurs de ses pages (il retouche les mêmes feuilles de style),
> et après task-562, qui pose le garde-fou stylelint et sa liste d'attente. Les lots de cette série partent ensuite en
> parallèle ; seul partage, la liste d'attente du garde-fou, dont chacun retire ses fichiers (conflit mécanique après
> chaque merge : garder les retraits des deux côtés). task-567 part en dernier : elle retire la liste d'attente.

## Objectif

En tant que médecin qui utilise la messagerie dans weda2, je veux que les espacements, les arrondis, les graisses et les interlignes de ces écrans soient ceux de Weda, comme leurs couleurs depuis les lots de couleurs.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les dossiers du lot** (relatifs à `Client/Angular/front/libs/mss/src/`), décompte du 2026-12-19 :

  | Dossier | Espacements | Arrondis | Graisses | Interlignes |
  |---|---|---|---|---|
  | `features/dashboard/` | — | 2 | 1 | — |
  | `features/dashboard/components/biology-ack-pending-kpi-tile/` | — | 4 | 5 | — |
  | `features/dashboard/components/to-handle-kpi-tile/` | 8 | 1 | 4 | — |
  | `ui/abnormal-biology-widget/` | — | 3 | 4 | — |
  | `ui/patient-widget/` | — | 9 | 6 | 3 |
  | `ui/mail-widget/` | 1 | 3 | 4 | 1 |
  | `features/audit/` | 8 | 4 | 1 | — |
  | `features/audit/components/audit-detail/` | 6 | 2 | 3 | — |
  | `features/audit/components/audit-filter/` | 8 | 3 | 2 | — |
  | `features/audit/components/audit-list/` | 17 | 6 | 8 | 1 |
  | `features/audit/components/audit-timeline/` | 20 | 5 | 6 | 1 |
  | **Total** | **68** | **42** | **44** | **6** |

## Règles

1. **Une mesure de la charte, par un jeton** : dans les feuilles de style du lot, chaque valeur fixe devient le jeton Weda
   de même nature :
   - espacements (`padding`, `margin`, `gap`, `inset`, `top`/`right`/`bottom`/`left` d'un décalage) :
     `--ds-spacing-*` (0, 1 px, 2, 4, 6, 8, 12, 14, 16, 18, 20, 24, 32, 40, 44, 48, 56, 60, 64, 72, 80, 96 px ; négatifs
     `--ds-spacing-minus-*`) ;
   - arrondis : `--ds-radius-*` (2, 4, 8, 12, 16, 24, 32 px, `full` pour un cercle) ;
   - graisses : `--ds-font-weight-*` (400, 500, 600, 700) ;
   - interlignes : `--ds-line-height-*` (sans unité : 1, 1,2, 1,25, 1,5, 1,6, 2 ; en px : 16, 20, 24, 32…).
2. **Arrondi** : une valeur hors échelle prend le jeton le plus proche ; à égale distance, le plus grand (10 px → 12 px,
   28 px → 32 px). Une graisse 300 devient 400, 800 devient 700.
3. **Ce qui reste en valeur fixe** : une dimension qui n'est pas une mesure de la charte (largeur ou hauteur d'un
   panneau, d'une icône ou d'un avatar, `1px` d'une bordure, pourcentages, `calc()` sur des jetons). Une exception est
   commentée sur sa ligne (`// hors échelle : …`).
4. **Rien ne se chevauche, rien ne se coupe** : un décalage de quelques pixels est accepté ; un texte tronqué, un
   élément qui passe sous un autre ou une barre de défilement nouvelle ne le sont pas.
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente de la règle stylelint posée par task-562. Aucun
   fichier n'y entre.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [ ] Fichiers du lot retirés de la liste d'attente stylelint ; la règle passe sur eux
- [ ] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [ ] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis le tableau de bord, puis le journal d'audit.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Tableau de bord** : tuiles et widgets.
2. **Journal d'audit** : filtres, liste, chronologie, détail d'un acte.
3. Comparer avec les captures d'avant : quelques pixels peuvent bouger ; rien ne se chevauche, rien n'est tronqué.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — présentation de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> **Pré-flight** — client-angular basculé : fix/hpf-task-559-couleurs-de-la-charte-lot-6-journal-d (task-559 en archived-) → feature/nova-mss-weda-integration @f8779f84

- `client-angular` (pushed, TFS) : fix/hpf-task-566-mesures-de-la-charte-lot-5-tableau-de — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-566 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 54 s | 1 (41 s) | — | — | client-angular 1B/0T |
| /develop | ok | 2 min 18 s | 4 (1 min 04 s) | 3 (3 min 50 s) | — | client-angular 4B/3T, synchronisation 2 |
| /review-code | ok | 50 s | — | — | — | revue de la synchronisation 2 |
| /sonar | skipped | 0.2 s | — | — | — | api-mail inchangé |
| /lint-angular | ok | 20 s | 2 (1 min 15 s) | 1 (5 min 14 s) | — | 1 itération(s), client-angular 2B/1T, après synchronisation 2, 0 erreur |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | ok | 1 min 31 s | — | — | — | e2e ×8 (5 min 21 s), après synchronisation 2, mobile réutilisée, angular jouée |
| /review | ok | 18 s | 2 (23 s) | 1 (19 s) | — | client-angular 2B/1T, après synchronisation 2 |
| /tech-writer | ok | 0.9 s | — | — | — | E029, task-566 intégrée |
| **Total cycle** | | **7 min 16 s** | **9 (3 min 24 s)** | **5 (9 min 24 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×8 (10 min 27 s), lint ×15 (2 min 32 s)

## Develop log

- frontend-design : appliqué (tableau de bord, widgets et journal d’audit).
- Conserver les tuiles et la grille Weda. Remplacer les mesures fixes, y compris les espacements en rem, par les jetons définis dans le design system.
- Préserver le repérage des actes dans la chronologie et les alignements du filtre. Comparer les vues peuplées à taille identique.
- Serena : indisponible (serveur MCP absent de la session Codex), repli git grep.
- Périmètre limité à client-angular. Aucun contrat, parcours, écran ou composant créé. Les trois dépendances sont archivées après fusion.
- Preuve rouge avant migration sur f8779f84 avec les onze entrées retirées de `mssPendingMeasures` — `npx stylelint 'libs/mss/**/*.scss' --quiet` sort en 2 avec 215 erreurs réparties sur les onze feuilles. Après migration, `npx nx run mss-lib:stylelint --skip-nx-cache` passe. Stylelint direct compte 0 erreur et 30 avertissements dont trois préexistants dans le lot (deux word-break et une notation :not). La liste passe de 60 à 49 sans ajout.
- Contrôle complémentaire par grep des marges, espacements, positions, arrondis, graisses et interlignes, zéro valeur fixe résiduelle. Les dimensions et traits restent inchangés. Le trait de chronologie part au centre de la pastille et se décale de la moitié de sa propre largeur. Écart des axes mesuré dans Chromium après migration, 0 px.
- ESLint ciblé sur les douze fichiers, aucune erreur. Les onze feuilles sont ignorées par ESLint et contrôlées par Stylelint.

### Comparaison visuelle

Chromium 1920 × 1080, racine 16 px. Même pile de test weda2 et mêmes données synthétiques, avant sur les feuilles de f8779f84, après sur la branche. Les traces d’audit sont simulées dans le navigateur pour reproduire trois actes identiques. La page affiche le détail dans la chronologie. Le composant AuditDetailComponent, référencé uniquement dans sa spec, est aussi rendu isolément avec son gabarit, ses styles et une entrée synthétique. Aucun nouveau défilement, chevauchement ou texte coupé observé à cette taille.

| Vue | Avant | Après | Mesures observées |
|---|---|---|---|
| Tableau de bord | [Avant](../Docs/audits/task-566/avant-dashboard.png) | [Après](../Docs/audits/task-566/apres-dashboard.png) | Pastilles de 4 à 5 px plus larges et 2 px moins hautes. Tuile d’acquittement et cartes patient plus hautes de 2 px. Défilement interne de la liste des anomalies déjà présent. |
| Journal, filtres, liste et chronologie | [Avant](../Docs/audits/task-566/avant-audit.png) | [Après](../Docs/audits/task-566/apres-audit.png) | Champs de filtre plus hauts de 2 px, lignes de 44 à 48 px, boutons du tableau plus larges de 4 px. Bouton de copie plus haut de 2 px. |
| Détail isolé | [Avant](../Docs/audits/task-566/avant-detail.png) | [Après](../Docs/audits/task-566/apres-detail.png) | Dimensions inchangées. Rayon du bloc de réponse de 6 à 8 px. |

- Commit poussé sur TFS, `b538a1a4 fix(mss): aligner les mesures du tableau de bord et du journal sur Weda — task-566`. Arbre propre et HEAD identique au distant après fetch.
- Build weda2 vert, npm test vert (13 cibles dont 9 en cache Nx). Empreinte marquée par green.py. Le hook de push rejoue le build depuis le cache.
- Passe qualité §Q sur les douze fichiers (lecture directe, commande native /simplify absente de Codex). Réemploi des jetons, aucune abstraction nécessaire, aucun changement TS/HTML, fins de ligne LF uniformes et diff --check propre. Aucune simplification supplémentaire.
- Sept critères vérifiés sur huit. Le socle des deux clients reste à jouer après approbation.
- Capture --serve-only terminée en code 0. Le lanceur a attendu 3 min sur le processus backend déjà terminé (état Zs) avant son avertissement. Journal de démontage du backend positif, ports libres et aucun conteneur e2e résiduel vérifiés.

### Synchronisation 1

Demandée par l'humain le 2026-12-20, après la synchronisation de task-564 : la PR !12709 était prédite en conflit
avec la branche d'intégration depuis la fusion de task-563 (!12712, squash `37816018`).

- client-angular
  - tête avant fusion : `65402f4d2a66fb1a41b492caba39970f6a3711d3`
  - base avant fusion : `1cf14369f79761432abce4e14d52cbd5e5191a44`
  - fusion : `7cb76bd7435eeefe6eee6732e27f8ff3106ee961` (`origin/feature/nova-mss-weda-integration` @ `37816018`, task-563)
  - conflit : `front/stylelint.config.mjs`, liste `mssPendingMeasures`. task-563 ne fait que retirer 11 entrées. task-566
    en retire 11 et réécrit `mailbox-quota-widget` sans virgule finale, devenu dernier élément après le retrait de
    `patient-widget`. Résolution : la version de task-566, moins les 11 retraits de task-563 (499 → 488 lignes), tous
    présents tels quels côté task-566. Diff contre la branche d'intégration : les seuls changements de task-566.
    Une première résolution qui exigeait des retraits purs des deux côtés a été refusée par son propre contrôle, puis
    défaite (`git reset --keep` sur `65402f4d`, rien de poussé).
  - aucune retouche de code au-delà de la résolution ; `node --check` du fichier résolu : OK.
  - `npx nx run mss-lib:stylelint` : 0 erreur ; `npm run build` (`nx build weda2`) : vert ; `npm test` : 13 cibles
    vertes (9 en cache Nx, mss-lib rejoué en 52 s). Marqueur vert posé sur `7cb76bd7` après le push.
  - PR !12709 : `mergeStatus=succeeded`.

### Synchronisation 2

Demandée par l'humain le 2026-12-20 : après les fusions de task-564 (!12710, squash `1f9d490e`) et de task-565 (!12711,
squash `f85f7193`), la PR !12709 était de nouveau en conflit.

- client-angular
  - tête avant fusion : `7cb76bd7435eeefe6eee6732e27f8ff3106ee961`
  - base avant fusion : `37816018ef89222383f7aa5d52b8a2c813fa7d91`
  - fusion : `d6323a7aeb3e55057d53321959f7e738c98863f0` (`origin/feature/nova-mss-weda-integration` @ `f85f7193`, task-564 et task-565)
  - conflit : `front/stylelint.config.mjs`, liste `mssPendingMeasures`. L'intégration ne fait que retirer 27 entrées
    (task-564 et task-565), toutes présentes telles quelles côté task-566. Résolution : la version de task-566 moins ces
    27 retraits (488 → 461 lignes) ; `mailbox-quota-widget` reste la dernière entrée, sans virgule. Diff contre la
    branche d'intégration : les seuls changements de task-566.
  - aucune retouche de code au-delà de la résolution ; `node --check` du fichier résolu : OK.
  - `npx nx run mss-lib:stylelint` : 0 erreur ; `npm run build` (`nx build weda2`) : vert ; `npm test` : 13 cibles
    vertes (9 en cache Nx). Marqueur vert posé sur `d6323a7a` après le push.
  - PR !12709 : `mergeStatus=succeeded`.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `b538a1a4d6e7a5e579644d9b47fd9a9330dbeeab`. Relecteur indépendant `reviewer` via Claude CLI. Aucun bloquant ni arbitrage.
- ✅ Tableau de bord et widgets, conversion des rem sur 16 px et arrondis vérifiés. ✅ Journal, filtre, liste et chronologie conformes, trait centré. ✅ Retrait des onze entrées Stylelint sans ajout, tous les jetons existent.
- Règles 1b et 1c sans objet pour les endpoints et parcours, présentation seule. Garde-fou vu rouge puis vert. Socle attendu à la validation finale.
- Suggestions traitées dans le plan de contrôle, six PNG inclus dans la synchronisation et précision de la session concernée par le repli.
- Serena : 0 recherche chez le relecteur (aucun symbole TS modifié, SCSS vérifié par grep). Serveur absent dans Codex, disponible dans Claude.
- Contrats vérifiés, avertissements préexistants de lecture tolérante sur 14 champs mobiles et 13 Angular.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecture indépendante par reviewer, aucun diff de `b538a1a4` à HEAD avant synchronisation, aucun bloquant, aucun arbitrage. Serena, 0 recherche de symboles, contrôles SCSS par grep.
- Build + tests : vert de /develop réutilisé (b538a1a4). 8/8 critères vérifiés. Weda2, npm test et Stylelint verts. Onze retraits sans ajout et aucun littéral sur les propriétés visées. Six captures, écarts et application de frontend-design vérifiés. Contrôle visuel manuel à la recette.
- Aucun endpoint ni parcours modifié, catalogue inchangé. Socle + 0 scénarios créés, rapports exécutés sur les deux clients, parité verte et un flaky consigné. Suggestion non bloquante, le déplacement de 2 px au survol dans `abnormal-biology-widget.component.scss:97` est une animation hors périmètre.
- Lecture tolérante, mêmes avertissements sur 14 champs mobiles et 13 Angular.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact
- À l’étape 8, intégration `1cf14369` synchronisée sans conflit dans `65402f4d`. Seuls les deux fichiers de routage de prescription apportés par task-576 diffèrent de l’approbation. Aucune résolution manuelle, diff MSS et configuration inchangés. Cinq builds verts dont quatre en cache, npm test vert sur 13 cibles dont douze en cache. Empreinte de /review vérifiée et branche poussée. Le socle a été joué sur b538a1a4 avant cette synchronisation normale.

### Passage 3 (synchronisation, demandée par l'humain) — CHANGES REQUESTED

- client-angular : `front/stylelint.config.mjs` en conflit avec `origin/feature/nova-mss-weda-integration` @ `37816018`
  (task-563, `mssPendingMeasures`). Synchronisation lancée par `/develop task-566 --synchro` à la demande de l'humain
  du 2026-12-20, sans passer par `/merge`. `**Reprises**` inchangé.

### Passage 4 (revue de la synchronisation) — APPROVED

- client-angular approved at `7cb76bd7435eeefe6eee6732e27f8ff3106ee961` (fusion de la synchronisation 1). Relecteur
  indépendant `reviewer`, sur la seule résolution (`git show --remerge-diff 7cb76bd7`).
- ✅ Seul `front/stylelint.config.mjs` est retouché par la résolution ; les 11 autres fichiers viennent de la fusion
  automatique.
- ✅ Rien de la task perdu : `git diff 37816018 7cb76bd7` = le diff de task-566 depuis la base `1cf14369` (11 retraits,
  virgule finale de `mailbox-quota-widget`). ✅ Rien de l'intégration perdu : `git diff 65402f4d 7cb76bd7` = le diff de
  task-563 (11 retraits).
- ✅ Les 22 feuilles retirées existent et ne reviennent pas dans la liste ; liste finale de 38 entrées, sans doublon,
  ordre gardé, `node --check` OK.
- Règles 1b et 4b sans objet (aucun comportement nouveau). Serena : non utilisé, sans objet pour un fichier de
  configuration (vérifications par `git show`, `git diff`, `git cat-file`).
- api-mcp        : aucun impact
- client-mobile  : aucun impact (avertissement de lecture tolérante, 14 champs, inchangé)
- client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, inchangé)

### Passage 5 (validation finale après synchronisation 1) — APPROVED

- Build + tests : vert de /develop réutilisé (`7cb76bd7`, `green.py check`). Aucun diff depuis l'approbation du
  passage 4 (`7cb76bd7`) : rien à relire. Branche poussée, à jour de `origin/feature/nova-mss-weda-integration`
  (`37816018`), étape 8 sans fusion.
- DoD inchangée depuis le passage 2 (8/8). Règle 1b et clause DoD e2e sans objet. `## E2E log` vert après la
  synchronisation (socle + 0 scénarios créés, parité verte).
- PR !12709 : corps mis à jour (note de synchronisation en tête), `mergeStatus=succeeded`, label `awaiting-human-merge`.
  Le titre, abîmé par la console Windows lors de la mise à jour, a été rétabli en UTF-8.

### Passage 6 (synchronisation, demandée par l'humain) — CHANGES REQUESTED

- client-angular : `front/stylelint.config.mjs` en conflit avec `origin/feature/nova-mss-weda-integration` @ `f85f7193`
  (task-564 et task-565 fusionnées, `mssPendingMeasures`). Synchronisation 2 lancée par `/develop task-566 --synchro` à
  la demande de l'humain du 2026-12-20. `**Reprises**` inchangé.

### Passage 7 (revue de la synchronisation 2) — APPROVED

- client-angular approved at `d6323a7aeb3e55057d53321959f7e738c98863f0` (fusion de la synchronisation 2). Relecteur
  indépendant `reviewer`, sur la seule résolution (`git show --remerge-diff d6323a7a`).
- ✅ Seul `front/stylelint.config.mjs` est retouché par la résolution ; les autres fichiers (dont les feuilles de
  task-565) viennent de la fusion automatique.
- ✅ `git diff f85f7193 d6323a7a` = le diff de task-566 ; `git diff 7cb76bd7 d6323a7a` = le diff de l'intégration
  (task-564 et task-565). Aucune feuille retirée n'est réintroduite ; 11 entrées restantes, toutes existantes, dernière
  `mailbox-quota-widget` sans virgule ; `node --check` OK.
- Règles 1b et 4b sans objet. Serena : non utilisé, sans objet pour un fichier de configuration.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 8 (validation finale après synchronisation 2) — APPROVED

- Build + tests : vert de /develop réutilisé (`d6323a7a`, `green.py check`). Aucun diff depuis l'approbation du
  passage 7 (`d6323a7a`) : rien à relire. Branche poussée, à jour de `origin/feature/nova-mss-weda-integration`
  (`f85f7193`), étape 8 sans fusion.
- DoD inchangée (8/8). Règle 1b et clause DoD e2e sans objet. `## E2E log` vert après la synchronisation 2.
- PR !12709 : note de synchronisation en tête remplacée par celle des deux synchronisations (description seule, titre
  intact), `mergeStatus=succeeded`, label `awaiting-human-merge`.

### Amélioration continue

- Le contrôle Stylelint protège les onze feuilles migrées. Le registre de `conventions/e2e.md` porte la dixième occurrence de E2E-COMPOSE-001. Une tâche de stabilisation reste à ouvrir.

## Sonar log

- skipped — api-mail inchangé.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss`. Repli documenté task-367, car Nx liste douze projets affectés. `run-many` sur mss et mss-lib, puis ESLint JSON et autocorrection sur les seuls fichiers du lot. Aucun fichier modifié, aucun correctif manuel. Build et tests sur tout le périmètre affecté.
- **Dérogation humaine du 20/12/2026** transmise par pilote-forge pour le lot task-563 à task-566 ([décision](../questions/task-564.md)). Seul `prescription:build:production` échoue. Sur forge-4, build de production en clone isolé de l’intégration f8779f84 et build affecté de task-566 b538a1a4 donnent chacun **1,40 Mo, soit 395,79 ko au-dessus de 1 Mo**. Mêmes trois fichiers initiaux. Budget `apps/prescription/project.json:40` intact, aucune exclusion. Correction en cours, task-576 [weda2-frontend !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708), encore ouverte lors de la comparaison.
- weda2 (cache), mss, dmp et ins verts. Tests avec couverture sans cache sur 12 projets, 11 474 tests JUnit sans échec ni erreur. Relance ESLint Nx depuis le cache et contrôle ciblé inchangé, aucun avertissement dans le diff. Empreinte de /develop conservée.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1 / 5 | 0 → 0 | 57 → 57 hors diff, 15 autocorrigeables | 4 verts, prescription en dérogation | 12 cibles vertes |

**Mise à jour à la validation finale** — !12708 a été fusionnée entre-temps. Après synchronisation normale, `prescription:build:production` passe à 445,64 ko sur `65402f4d`. Les cinq builds affectés passent avec le budget inchangé. La dérogation ne s’applique plus.

### Après la synchronisation 1

- `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3 --projects=tag:scope:mss -- --fix`
  sur `7cb76bd7` : 12 projets, **0 erreur**, 57 avertissements (inchangés, hors diff). Aucun fichier modifié, aucun
  commit. Build + suite : vert de /develop sur ce code exact (`green.py check`), non rejoués. 1 itération / 5.

### Après la synchronisation 2

- Même commande sur `d6323a7a` : 12 projets, **0 erreur**, 57 avertissements (inchangés, hors diff). Aucun fichier
  modifié, aucun commit. Build + suite : vert de /develop sur ce code exact (`green.py check`), non rejoués. 1 itération / 5.

## Lint mobile log

- skipped — client-mobile inchangé.

## E2E log

> Flaky récurrent Angular E2E-COMPOSE-001, 10ᵉ occurrence, task de stabilisation à ouvrir. Clic de suppression en délai dépassé à 15 s, vert au second essai.
> Hors socle, E2E-COMPOSE-002 en quarantaine depuis 72 jours, task-350 archivée, retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, jouée avec Angular | 1 vert | 181,62 s |
| angular | client-angular | verte, jouée avec mobile | 1 vert et 1 flaky | 179,20 s |

- Montage partagé 83,69 s. Mobile, suite 46,99 s et parité 0,42 s. Angular, attente backend 84,10 s, suite 94,31 s et parité 0,62 s. Démontage 1,48 s. Alerte de quatre ports encore occupés, tous libres au contrôle suivant, aucun conteneur résiduel.
- Catalogue api-mail `e31d4d17`, mobile `cf4ec4d8`, Angular `b538a1a4`. Aucun parcours modifié, aucun saut, rouge, écart ou quarantaine sur le socle.
- Hors socle, divergences mobiles SEARCH-001/004/005/006/007/009 pour task-450, SEARCH-008/010/012 pour task-451. Fiches absentes.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « rédaction — envoyer, recevoir, lire, supprimer » (E2E-COMPOSE-001)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Après la synchronisation 1

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, **réutilisée** (même empreinte `e0535891`, jouée par task-564 le 2026-12-20 ; api-mail `e31d4d17` et client-mobile `cf4ec4d8` inchangés) | socle vert | — |
| angular | client-angular | verte, jouée seule sur `7cb76bd7` | 2 verts, 0 flaky | backend 40,2 s, suite 21,4 s, parité 0,2 s |

- api-mail non fusionné par la synchronisation : `--since-base` sans objet, aucun scénario apporté. Porte `gate` : 0.
- Démontage vérifié : ports e2e libres, aucun conteneur e2e résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Après la synchronisation 2

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, **réutilisée** (même empreinte `e0535891`, jouée par task-564 ; api-mail et client-mobile inchangés) | socle vert | — |
| angular | client-angular | verte, jouée seule sur `d6323a7a` | 2 verts, 0 flaky | backend 36,1 s, suite 30,4 s, parité 0,2 s |

- api-mail non fusionné par la synchronisation : aucun scénario apporté. Porte `gate` : 0. Démontage vérifié : ports
  e2e libres, aucun conteneur e2e résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12709 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`. Recette et fusion humaines.

## Merged

- 2026-12-20, par l'humain (`/merge task-566 --i-tested`), après les synchronisations 1 et 2.
- `client-angular` : [!12709](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12709) complétée en squash
  `55cefc86` sur `feature/nova-mss-weda-integration`. Branche source supprimée (distante et locale) ; clone du poste
  revenu sur `feature/nova-mss-weda-integration`.
- Nuit e2e du 2026-12-20 verte.
