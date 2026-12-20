# todo-task-558.md — Couleurs de la charte, lot 5 : tableau de bord et ses widgets

**Repos**: client-angular
**Reprises**: 1
**Synchronisations**: 1
**Couloir**: forge-5
**Dependencies**: task-549 (mergée : test « jetons définis »)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19, pendant la recette de task-549 : « crée toutes les tâches manquantes pour
> un alignement avec le design system ». Après les trois lots de `/mail` (task-549 mergée, task-550, task-551), la
> liste d'attente du test `libs/mss/src/design-tokens.spec.ts` gardait les pages hors `/mail`. Cinq tasks la vident :
> task-557 (fiche patient et biologie), task-558 (tableau de bord), task-559 (journal d'audit), task-560 (contacts),
> task-561 (réglages, signatures, modèles, gestion des boîtes, puis retrait de la liste d'attente).
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une taille de texte hors de l'échelle Weda s'arrondit vers le haut, pour la lisibilité.
> - 2026-12-19 : la barre de gauche d'une ligne sélectionnée est verte (`--ds-color-background-success-strong`), le
>   non-lu bleu Weda ; l'anneau de signaux prend les primitifs Weda lisibles (task-551, règle 6).
>
> **Ordre** (décision humaine du 2026-12-19) : task-550, task-551, task-557, task-558, task-559 et task-560 partent
> **en parallèle** ; aucun fichier de code n'est partagé entre elles. Seul partage : la liste `pendingMigration` de
> `libs/mss/src/design-tokens.spec.ts`, dont chacune retire ses lignes. Après chaque merge, les branches restantes y
> sont en conflit : la résolution garde les retraits des deux côtés (synchronisation, `**Synchronisations**`).
> task-561 part seule, après le merge des six autres : elle retire la liste d'attente.

## Objectif

En tant que médecin qui arrive sur le tableau de bord de la messagerie dans weda2, je veux que ses tuiles et ses widgets aient les couleurs, les tailles de texte et les contours du reste de Weda.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/dashboard/mss-dashboard.component.scss` | 5 | — | 3 | — | 1 | oui |
  | `features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.scss` | 9 | 3 | 3 | 1 | 3 | oui |
  | `features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.scss` | 1 | 2 | 1 | 2 | 3 | oui |
  | `ui/abnormal-biology-widget/abnormal-biology-widget.component.scss` | 6 | — | 7 | 7 | 7 | oui |
  | `ui/patient-widget/patient-widget.component.scss` | 9 | — | 15 | 9 | 13 | oui |
  | `ui/mail-widget/mail-widget.component.scss` | 1 | — | 10 | 1 | 4 | oui |
  | `ui/mail-notification-widget/mail-notification-widget.component.scss` | — | — | — | — | 1 | non |
  | **Total (7 fichiers)** | **31** | **5** | **39** | **20** | **32** | |

- `ui/abnormal-biology-widget` affiche des valeurs anormales : il reprend les nuances de signaux retenues par task-557.
- `ui/mail-notification-widget` n'a qu'une taille fixe (`0.9rem`) ; il n'est pas dans la liste d'attente.
- Les jetons inexistants s'affichent avec leur repli Tailwind (`#3b82f6`, `#6b7280`, `#e5e7eb`…) ou sans couleur du
  tout. Le piège est `jeton-ds-inexistant` de `conventions/angular.md`, bloqué depuis task-549 par le test
  « jetons définis », qui tolère encore les fichiers de la liste d'attente.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`, en reprenant celles de task-549 à task-551
   quand le même jeton y a déjà été remplacé. La famille d'état Weda s'appelle `error`, pas `danger`.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** (8, 10, 12, 14, 16, 18, 20, 24, 32, 40 px : `--ds-font-size-2xs` à `-4xl`) :
   chaque taille fixe, en px ou en `rem` (16 px le `rem`), devient un jeton `--ds-font-size-*`. Une taille hors
   échelle prend la valeur la plus proche ; à égale distance, la plus grande (décision humaine du 2026-12-18) :
   9 → 10, 11 → 12, 13 → 14, 15 → 16, 17 → 18, 22 → 24 px.
5. **Rien ne devient invisible** : un texte sur fond coloré (pastilles, compteurs, boutons, badges) garde un contraste
   d'au moins 4,5:1, un trait ou une icône porteuse de sens au moins 3:1. Un élément actif ou sélectionné garde son
   repère coloré.
6. **Signaux de biologie** (extension de la décision humaine du 2026-12-19 sur l'anneau, task-551 règle 6) : une valeur
   normale, anormale et critique restent trois états distincts. Chacun prend, dans sa famille Weda (`success`,
   `warning`, `error`), la nuance **la plus claire qui tient le contraste** sur le fond où elle est affichée (4,5:1 pour
   un texte, 3:1 pour un trait, un point ou une barre). Les jetons sémantiques d'état (`--ds-color-icon-warning`,
   `--ds-color-icon-error`) ne tiennent pas 3:1 sur blanc pour l'ambre : calcul de task-551. Les nuances retenues et
   leur contraste sont écrits dans le `## Develop log`. Un dégradé décoratif (barre de normalité) prend les mêmes
   nuances.
7. **La liste d'attente se vide** : les lignes des fichiers marqués « oui » sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
8. **Hors périmètre** : la mise en page (rien ne bouge de place), les libellés, le clavier, et les fichiers des autres
   tasks de la série.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] `design-tokens.spec.ts` vert, avec les 6 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [x] Dans les 7 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page d'accueil de la messagerie (tableau de bord).
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Tuiles** « À traiter » et « Biologie à acquitter » : chiffres et libellés lisibles, couleurs Weda.
2. **Widgets** des derniers messages, des patients et des notifications : couleurs Weda.
3. **Biologie anormale** : les valeurs anormales et critiques restent distinctes, avec les mêmes nuances que la fiche patient.
4. Comparer avec les captures d'avant : rien n'a bougé de place ; les textes de 13 px passent à 14 px.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — couleurs de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun. Les valeurs anormales affichées par le widget gardent une visibilité au moins égale (règles 5 et 6).
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches
- `client-angular` (pushed, TFS) : feat/hpf-task-558-couleurs-de-la-charte-lot-5-tableau-de — depuis feature/nova-mss-weda-integration @58f71ae3

## Timings

*(généré par `tools/timing/report.sh --task task-558 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 25 s | — | — | — | — |
| /develop | ok | 2 min 21 s | 5 (1 min 36 s) | 8 (5 min 38 s) | — | client-angular 5B/8T |
| /review-code | ok | 3.9 s | — | — | — | — |
| /lint-angular | ok | 18 s | 1 (23 s) | 1 (2 min 44 s) | — | client-angular 1B/1T |
| /lint-mobile | skipped | 1.1 s | — | — | — | synchronisation 1 — client-mobile non touché |
| /e2e | ok | 1 min 32 s | — | — | — | e2e ×5 (4 min 10 s) |
| /review | ok | 1.0 s | — | — | — | — |
| /tech-writer | ok | 0.9 s | — | — | — | E029 : lot 558-560 livré |
| **Total cycle** | | **6 min 45 s** | **6 (2 min 00 s)** | **9 (8 min 23 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×12 (2 min 28 s)

## Develop log

- frontend-design : appliqué (tableau de bord, deux tuiles et quatre widgets).
- Garder les colonnes, l’ordre de lecture et les espacements existants avec les jetons Weda.
- Conserver la hiérarchie des titres, compteurs et métadonnées sur l’échelle typographique Weda.
- Distinguer signaux, actions et survol avec des teintes vérifiées sur les fonds réellement rendus.
- Serena : indisponible (MCP absent), repli git grep.
- client-angular seul, sans changement de contrat, de parcours, de composant partagé ni de libellé. Les styles internes de biology-value relèvent du lot 557.
- Test « Jetons définis » vu rouge sur 58f71ae3 après retrait des six entrées, 31 usages inconnus au lieu de 0. Même commande verte après migration (`npx vitest run --root libs/mss design-tokens.spec.ts`). Aucun plafond relevé. Les assertions CSS hors socle ne visent pas ces couleurs.
- Les sept feuilles ne contiennent plus de taille de police fixe, de repli, d’hexadécimal ni de rgba. Échelle au plus proche, 11 → 12 et 13 → 14 px, 0,8 rem → 12 px. Espacements de 8, 12, 16 et 24 px conservés.

### Table de migration

| Ancien jeton | Jeton Weda selon le rôle |
|---|---|
| `--ds-color-bg-page` | `--ds-color-background-default` |
| `--ds-color-bg-primary` | `--ds-color-background-surface` |
| `--ds-color-bg-secondary` | `--ds-color-background-subtle` |
| `--ds-color-bg-tertiary` | `--ds-color-background-hover`, `--ds-color-background-brand-surface` pour garder la barre lisible, `--ds-color-background-neutral-strong` pour le défilement |
| `--ds-color-border-primary` | `--ds-color-border-default` |
| `--ds-color-brand` | `--ds-color-text-brand`, `--ds-color-icon-brand`, `--ds-color-background-brand-strong` |
| `--ds-color-primary` | `--ds-color-text-brand` |
| `--ds-color-danger-light`, `--ds-color-warning-light` | `--ds-color-background-error-subtle`, `--ds-color-background-warning-subtle` |
| `--ds-color-danger` | `--ds-color-error-600` (trait), `--ds-color-error-700` (total), `--ds-color-error-800` (texte) |
| `--ds-color-warning` | `--ds-color-warning-700` (trait), `--ds-color-warning-800` (total et texte) |
| `--ds-space-sm`, `--ds-space-md` | `--ds-margin-small`, `--ds-gap-small`, `--ds-padding-medium` |
| `--ds-spacing-md`, `--ds-spacing-lg` | `--ds-gap-regular`, `--ds-padding-large` |

### Contrastes

Ratios de luminance calculés sur les jetons Sass compilés. Contrôle Chromium sur exemplaires isolés des tuiles, cartes et badges avec leurs feuilles compilées, sans données réelles. Comparaison des écrans complets en recette.

| Signal | Jeton | Contraste |
|---|---|---|
| Normal, icône sur blanc | success-800 | 6,51:1 (700 à 2,83) |
| Anormal, barre sur carte puis survol et tuile | warning-700 | 3,62 / 3,52 / 3,18:1 (600 à 1,98 sur blanc) |
| Critique, mêmes fonds selon l’état | error-600 | 3,70 / 3,60 / 3,04:1 (400 sous 3 sur blanc, 500 identique à 600) |
| Anormal, texte sur fond warning-subtle et total inversé | warning-800 | 6,79 / 7,99:1 (700 à 3,18 / 3,75) |
| Critique, texte sur fond error-subtle | error-800 | 5,91:1 (700 à 4,10) |
| Critique, total inversé | error-700 | 5,17:1 (600 à 3,84) |
| Catégorie, doublon, compteur d’étiquette | text-brand, text-primary, text-inverse | 6,29 / 9,74 / 6,70:1 |

La pulsation réduisait l’opacité du trait critique à 60 %. Le trait reste désormais opaque. Le survol gris aurait ramené le trait ambre à 2,95:1.

- client-angular, `0e9a33e4 feat(mss): appliquer les couleurs et tailles Weda au tableau de bord — task-558`. Build weda2 vert, npm test 12/12 cibles dont 9 en cache. Marqueur vert posé.
- Passe qualité §Q sur les huit fichiers (outil natif /simplify absent, revue directe), aucune simplification supplémentaire. LF homogènes, aucun TypeScript de production. ESLint ciblé 8 fichiers ignorés, Stylelint 0 erreur et un avertissement préexistant selector-not-notation (patient-widget ligne 255).
- Autocontrôle 7/8, entrée jeton-ds-inexistant enrichie (occurrence 4), socle à jouer. Étape suivante /review --code.

### Reprise 1 après /review
- client-angular, fe1305e5 fix(mss) repère Non lus en bleu. Build weda2 et suite complète verts (12 cibles, 9 en cache), marqueur vert renouvelé. Passe qualité manuelle sans changement, ESLint ciblé sans erreur (8 fichiers ignorés), Stylelint vert sur le correctif.

- B1. Un test local Chromium sur la feuille Sass compilée compare la bordure du widget vide et renseigné au jeton Weda résolu indépendamment. Rouge sur 0e9a33e4, ambre rgb(176, 121, 33) au lieu du bleu rgb(48, 62, 245). Vert avec `--ds-color-background-brand-strong`, trait de 3 px à 6,47:1 sur fond subtil et 6,70:1 sur blanc. Le sélecteur n’apparaît que dans le gabarit du widget. Prévention dans `conventions/angular.md`, repere-non-lu.
- Serena : indisponible (MCP absent), repli git grep. frontend-design : appliqué (repère Non lus).

### Synchronisation 1 (2026-12-20, poste)

Demandée par l'humain (« finis le merge » du lot E029, avec synchronisation du lot restant) : la fusion simulée de la
branche dans l'intégration était en conflit.

- **client-angular**
  - tête avant fusion : `fe1305e522cc22b991f79e9dd74124ab9428bf75` (branche locale alignée, 0 commit non poussé) ;
  - base avant fusion : `58f71ae373f5d4550f2b2bb7658834c27ff24bf6` ;
  - arrivés sur `origin/feature/nova-mss-weda-integration` : `0a787292` (task-550), `f15554ef` (task-551),
    `253f6f42` (task-557), `cf085f15` (task-559), `e1199e09` (task-560) ;
  - fusion : `252f56bb`, poussée.
  - Fichier en conflit : `front/libs/mss/src/design-tokens.spec.ts`, deux blocs de la liste d'attente. Résolution
    mécanique (script de la forge, refus si un côté ajoute ou modifie une entrée) : intersection des deux côtés. Second
    bloc : task-558 a retiré la dernière entrée, `ui/mailbox-quota-widget` (2) devient la dernière et perd sa virgule ;
    le script a d'abord refusé ce cas, puis a été ajusté pour comparer les entrées sans virgule finale. Contre
    l'intégration, le fichier ne diffère que des 6 retraits de task-558.
  - Aucune autre modification de code.
  - Build weda2 vert (14 s). Suite complète verte : 13 389 tests (12 cibles Nx, 9 en cache), 1 min 12 s.
  - Vert marqué sur `252f56bb`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (type Claude non exposé), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Huit fichiers relus. Règle 1b sans objet, aucun endpoint ni parcours modifié. Contrôle des jetons vu rouge sur 31 usages puis vert.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

#### À corriger par la reprise

- B1. ui/mail-widget/mail-widget.component.scss:51, le trait « Non lus » reste ambre. Appliquer le bleu Weda et vérifier les deux fonds à 3:1 au moins.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at fe1305e522cc22b991f79e9dd74124ab9428bf75. Relecteur : reviewer indisponible (type Claude non exposé), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Diff de reprise relu en premier puis huit fichiers. B1 corrigé sans régression, six exceptions retirées, preuves rouge et verte reprises du journal. Règle 1b sans objet, aucun changement de parcours ou d’endpoint. Aucun bloquant ni arbitrage.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

### Passage 3 (validation finale) — APPROVED

- client-angular approved at fe1305e522cc22b991f79e9dd74124ab9428bf75. Aucun diff depuis la revue indépendante (repli généraliste, reviewer non exposé). Serena : indisponible (MCP absent), repli git grep.
- Build et tests verts de /develop réutilisés pour fe1305e5. DOD 8/8, 175 références Weda définies dans les sept feuilles, six entrées supprimées. Socle vert, parité verte et aucun scénario nouveau. Aucun endpoint ni parcours modifié (1b sans objet).
- Sonar hors périmètre, api-mail inchangée. Aucun arbitrage ouvert. Comparaison des écrans entiers en recette. Branche à jour sur 58f71ae3, aucun conflit.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### Amélioration continue

Le contrôle des jetons couvre les six feuilles retirées de la liste d’attente. Contraste au survol et sémantique du non-lu consignés dans conventions/angular.md.

### Passage 4 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-20) — CHANGES REQUESTED

Fusion simulée en conflit après les merges de task-550, 551, 557, 559 et 560 ; l'humain a demandé la synchronisation
du lot restant sur le poste.

- **client-angular** : `front/libs/mss/src/design-tokens.spec.ts` (liste d'attente des jetons).

#### À corriger par la reprise

- S1 — synchroniser client-angular avec `origin/feature/nova-mss-weda-integration` en gardant les retraits de tous
  les lots ; build et suite complète rejoués.

#### Arbitrage humain

- Aucun nouveau.

### Passage 5 (revue de la synchronisation, 2026-12-20) — APPROVED

- **client-angular approved at** : `252f56bb` (la fusion). Relecteur : agent `reviewer`. Serena : non utilisé (objet
  littéral de spec et SCSS), repli git grep et recomptage par script.
- Seul fichier commun aux deux côtés : la spec. Résolution = entrées gardées par les deux côtés, 7 restantes ; recompte
  sur l'arbre fusionné : les 7 fichiers encore en défaut sont exactement les 7 entrées, au même compte, aucun autre
  fichier MSS en défaut. Dernière entrée sans virgule, objet bien formé. Corps du test identique.
- Assemblage : variables `--bio-ack-kpi-*` locales à leur fichier, aucun `@use` dans les SCSS de task-558,
  `::ng-deep` préexistant et imbriqué ; `mail-notification-widget` ne surcharge pas le résumé migré par l'intégration.
- ⚠️ Non bloquant, antérieur : le commentaire de `design-tokens.spec.ts:6` cite encore task-550 et task-551 pour /mail.
- S1 du passage 4 : corrigé. 4c : `contract_impact.py check` code 0.

#### Arbitrage humain

- Aucun nouveau.

### Passage 6 (validation finale après la synchronisation 1, 2026-12-20) — APPROVED

- Build + tests : vert de `/develop` réutilisé (`green.py check`, client-angular `252f56bb`). Diff postérieur à
  l'approbation : aucun. Intégration non bougée depuis la fusion. `## E2E log` vert, 4c code 0, DOD inchangée.
- PR client-angular 12699 mise à jour (`pr.sh create`, idempotent), note de synchronisation en tête.

#### Arbitrage humain

- Aucun nouveau.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, intersection des projets affectés et de `tag:scope:mss` (mss, mss-lib et mss-e2e, repli task-367 avec nx run-many). Build et tests sans filtre de module.
- Avant et après, 2 erreurs import/no-duplicates préexistantes sur mss-mail.component.ts:84,86, vérifiées sur 58f71ae3, et 109 avertissements. 1 erreur et 17 avertissements potentiellement corrigibles hors lot. Aucune modification hors périmètre ni dans src/core.
- ESLint --fix limité au diff. Les 8 fichiers sont ignorés (spec et SCSS). Aucune correction applicable. Arbre propre. Stylelint sans erreur, un avertissement antérieur. Dette résiduelle hors tâche.

| Itération | Erreurs MSS avant | Après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 2 | 2 | weda2 en cache, MSS vert | 5 481 sans cache, dont mss-lib 2 794, weda2 2 686, mss 1 |

- **Synchronisation 1 (2026-12-20, poste)** : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration
  --head=HEAD --parallel=3 --projects=tag:scope:mss` sur `252f56bb` : 4 cibles, 0 erreur. Aucune itération, aucun
  commit ; le vert de `/develop` tient.

## Lint mobile log
- skipped — aucun changement mobile.

## E2E log

### Synchronisation 1 (2026-12-20, poste)

| Voie | Jouée | Mode | Durée | Résultat | HEAD |
|---|---|---|---|---|---|
| mobile | réutilisée (même empreinte, vert de task-551 du jour) | — | — | socle vert | api-mail 0b49c09f, client-mobile develop (non touché) |
| angular | jouée | seule | 62 s | 2 verts, 0 flaky, 0 rouge | api-mail 0b49c09f, client-angular 252f56bb |

- Périmètre : `lane_cache.py run --since-base 0b49c09f` (aucun scénario apporté). `scope.txt` = `socle`, identique
  dans les deux `*-lane.json`. Porte `gate` : code 0. Démontage complet, aucun conteneur e2e résiduel.

Socle + 0 scénarios créés + 0 apportés par la synchronisation

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Passage initial (forge-5)


Socle + 0 scénarios créés ou montés de version. Les deux voies ont joué sur le montage commun.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile ad2d91ca | Angular modifié | verte, jouée | 1 vert | 182,4 s |
| angular fe1305e5 | Angular modifié | verte, jouée | 2 verts | 179,8 s |

- Montage commun 127,5 s, suites mobile et Angular 41,4 et 50,8 s, parité 0,7 s par voie, démontage 2,0 s. Total commun 183 s, médiane précédente sur 10 passages 188,4 s.
- Catalogue api-mail origin/develop 0b49c09f. Aucun flaky, rouge, écart, quarantaine ou divergence sur le périmètre joué. Aucun parcours modifié sans scénario.
- Démontage complet, six ports libres, aucun conteneur de test résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12699

Cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`. Recette et fusion humaines.

## Merged

- Date : 2026-12-20, sur demande de l'humain (« finis le merge » du lot E029, attestation HAG), après la
  synchronisation 1.
- client-angular : PR 12699 complétée (squash) dans `feature/nova-mss-weda-integration` → `54f54a75`, label retiré,
  branche source supprimée sur TFS, branche locale supprimée. Fusion simulée sans conflit avant la complétion.
- Nuit e2e : nuit du 2026-12-20 verte. CI `develop` : sans objet. Staging : aucune.
