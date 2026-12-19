# todo-task-549.md — Couleurs de la charte, lot 1 : liste, dossiers et ossature de la page

**Repos**: client-angular
**Reprises**: 1
**Synchronisations**: 2
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: E029

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot A, partie 1),
> validée par l'humain le même jour. Les deux autres parties sont task-550 (rédaction, conversation, assistant,
> fenêtres, widgets) et task-551 (détail du message, biologie, plus `mail-tag`, `mail-folder-item` et `ui/mail-ring`,
> après task-542).
>
> **Décision humaine du 2026-12-18** : une taille de texte hors de l'échelle Weda s'arrondit vers le haut, pour la
> lisibilité (13 px → 14 px, 11 px → 12 px), même si la ligne de message grandit un peu.

## Objectif

En tant que médecin qui ouvre la messagerie dans weda2, je veux qu'elle ait les couleurs, les tailles de texte et les
contours du reste de Weda. Aujourd'hui, une grande partie de la page affiche la palette Tailwind (bleu `#3b82f6` au
lieu du bleu Weda `#303ef5`, gris Tailwind au lieu des neutres Weda), parce que les jetons qu'elle appelle n'existent
pas dans `@weda/design-system`.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-18, branche `feature/nova-mss-weda-integration`)

- **Les 21 feuilles de style du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :
  - ossature et mise en page : `features/mail/mss-mail.component.scss`, `features/layout/mss-layout.component.scss` ;
  - liste et ligne de message : `features/mail/components/mail-list/`, `mail-header/`, `inbox-biology-ack-chip/`,
    `biology-ack-badge/` ;
  - dossiers : `features/mail/components/mail-folder-list/` ;
  - recherche : `features/mail/components/mail-search/` (dont `mail-search-picker.scss` et
    `_mail-search-combobox.scss`), `mail-search-results/`, `mail-search-history/`, `mail-search-bulk/` ;
  - widgets de la page : `ui/mailbox-switcher/`, `ui/mailbox-list-item/`, `ui/panel-splitter/`, `ui/mail-undo-toast/`,
    `ui/contact-avatar/`, `ui/pending-sends-banner/`, `ui/offline-status-widget/`, `ui/sync-progress-widget/`.
- **108 usages de 32 jetons qui n'existent pas** dans `libs/design-system/src/tokens` (comparaison des `var(--ds-…)`
  du lot aux jetons définis) : `--ds-color-border` (20), `--ds-color-primary` (18), `--ds-color-bg-hover` (11),
  `--ds-color-text` (10), `--ds-color-bg-secondary` (5), `--ds-color-warning`, `--ds-color-danger`,
  `--ds-color-bg-tertiary` (4 chacun), et 24 autres. Le navigateur affiche leur repli, pris dans la palette Tailwind
  (`#3b82f6`, `#6b7280`, `#e5e7eb`, `#f3f4f6`…). La marque Weda est `--ds-color-background-brand-strong`
  (`#303ef5`).
- **61 couleurs hexadécimales en dur** hors repli, **41 `rgba()`** et **99 tailles de police en valeur fixe**. L'échelle
  Weda : `--ds-font-size-xs` 10 px, `-sm` 12 px, `-md` 14 px, `-base` 16 px, `-lg` 18 px. Le module utilise aussi
  13 px et 11 px, hors échelle.
- Le piège est décrit dans `conventions/angular.md` (`jeton-ds-inexistant`, 1 occurrence), mais aucun outil ne le
  bloque : ni ESLint, ni le build, ni les tests.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`. Un repli masquerait la
   prochaine faute de frappe.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** : chaque taille fixe devient un jeton `--ds-font-size-*`. Une taille hors
   échelle prend la valeur la plus proche ; à égale distance, la plus grande (décision humaine du 2026-12-18) :
   **13 px → 14 px, 11 px → 12 px**.
5. **Rien ne devient invisible** : un texte sur fond coloré (initiales d'avatar, pastilles, compteurs) garde un
   contraste d'au moins 4,5:1. La ligne ouverte et la boîte active gardent leur repère coloré (le défaut d'origine
   de `jeton-ds-inexistant` : un avatar d'initiales blanc sur blanc).
6. **La prévention** : un test du module refuse tout `var(--ds-…)` non défini dans le design system.
   - Les fichiers que task-550 et task-551 n'ont pas encore migrés sont dans une **liste d'attente nommée**, fichier par
     fichier. Ces tasks la vident.
   - Un fichier nouveau n'y entre jamais.
   - L'entrée `jeton-ds-inexistant` de `conventions/angular.md` cite ce test.
7. **Hors périmètre** :
   - la mise en page (rien ne bouge de place), les libellés (task-548) et le clavier (task-546) ;
   - `mail-tag` et `mail-folder-item`, en cours de correction par la reprise de task-542 (R2, R4), et `ui/mail-ring`,
     dont les couleurs portent des signaux : task-551 ;
   - la rédaction, la conversation, l'assistant, les fenêtres et les autres widgets : task-550.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Test « jetons définis » ajouté dans `libs/mss`, vu rouge sur le code d'avant (108 usages listés), vert après,
      avec sa liste d'attente nommée des fichiers de task-550 et task-551
- [x] Dans les 21 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` complétée : occurrence +1, renvoi au test
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de `/mail` sur `feature/nova-mss-weda-integration`, avec un message
  ouvert.

1. Le bouton « Nouveau message », la ligne ouverte et le filtre actif sont dans le bleu Weda, comme les boutons du
   reste de Weda.
2. Initiales des avatars, compteurs des dossiers et pastilles de la ligne : tous lisibles.
3. Survol d'une ligne, d'un dossier, d'un filtre : le fond de survol est le gris Weda.
4. Comparer avec la capture d'avant : rien n'a bougé de place. Les textes de 13 px passent à 14 px.
5. Sélecteur de boîte, bandeau de synchronisation, bandeau hors ligne : mêmes couleurs que le reste de la page.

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
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> api-mail        basculé : fix/hpf-task-470-pieces-jointes-et-contenus-distants (task-470 en archived-) → develop @46c8fcb1
> client-mobile   basculé : fix/hpf-task-470-pieces-jointes-et-contenus-distants (task-470 en archived-) → develop @6bae283b
> client-angular  basculé : fix/hpf-task-470-pieces-jointes-et-contenus-distants (task-470 en archived-) → feature/nova-mss-weda-integration @f711f3a4

- `client-angular` (pushed, TFS) : feat/hpf-task-549-couleurs-de-la-charte-liste-dossiers — depuis feature/nova-mss-weda-integration

## Retours de recette

### Recette du 2026-12-19 — **ok** (humain, poste)

- Premier montage refusé (code 4) : branche en retard de 3 commits sur `feature/nova-mss-weda-integration`, conflit dans `mail-folder-list.component.scss`. Synchronisation 2 faite sur le poste à la demande de l'humain (voir `## Develop log`).
- Commits montés : client-angular `e43ae970` (branche de la task synchronisée), api-mail `0b49c09f` et client-mobile `ad2d91c` (`develop`, non touchés).
- Décision humaine du 2026-12-19 : la barre de sélection d'une ligne reste verte (`--ds-color-background-success-strong`), non lue comprise ; écart voulu à l'étape 1 du Manual Test Plan.
- Validée par l'humain (`/merge task-549 --i-tested`), sans écart signalé.
- Suite donnée : task-550 et task-551 rédigées le même jour (lots 2 et 3), avec la règle de l'anneau de signaux (primitifs Weda lisibles).

## Timings

*(généré par `tools/timing/report.sh --task task-549 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 34 s | 1 (38 s) | — | — | client-angular 1B/0T |
| /develop | ok | 3 min 24 s | 11 (3 min 20 s) | 12 (9 min 00 s) | — | client-angular 10B/12T, client-mobile 1B/0T, e2e ×1 (8 min 38 s), synchronisation 1, résolution de l'ancien en-tête |
| /review-code | ok | 58 s | — | — | — | synchronisation 1 approuvée |
| /sonar | skipped | 0.2 s | — | — | — | synchronisation, api-mail non touché |
| /lint-angular | ok | 4 min 31 s | 5 (3 min 53 s) | 2 (5 min 07 s) | — | 1 itération(s), client-angular 5B/2T, weda2, lint et tests verts, dérogation sur la taille MSS |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 37 s | — | — | — | e2e ×4 (6 min 18 s), socle et E2E-MAILBOX-008, mobile 1/1, angular 3/3, parité verte |
| /review | ok | 50 s | 4 (2 min 54 s) | 1 (1 min 53 s) | — | client-angular 4B/1T, APPROVED, PR Azure DevOps 12694 |
| /tech-writer | ok | 1 min 05 s | — | — | — | E029, 3 tâches, 0 règle clôturée, modèle task-driven |
| /recette | ok | 20 min 43 s | — | — | — | — |
| **Total cycle** | | **36 min 46 s** | **21 (10 min 47 s)** | **15 (16 min 01 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×16 (4 min 42 s)

## Develop log

- frontend-design : appliqué (liste, dossiers, recherche, ossature et widgets de /mail).
- Garder les emplacements et les contrôles. Identifier les actions et sélections par la marque Weda, les survols par un neutre.
- Réserver les paires de fond et texte d’état aux alertes et confirmations. Vérifier leurs contrastes et ceux des initiales.
- Utiliser l’échelle typographique Weda et ses ombres. Aucun changement de parcours.
- Serena : indisponible (MCP absent), repli git grep.
- Périmètre client-angular uniquement. Aucun DTO, contrat, endpoint ni parcours modifié.
- Preuve rouge avant migration sur la branche d’intégration f711f3a4, test `libs/mss/src/design-tokens.spec.ts` avec `npx vitest run --root libs/mss design-tokens.spec.ts`. Un échec, 108 références inconnues listées avec fichier et ligne pour 32 noms. Le lancement avec `--config` seul depuis front ne trouvait aucun test et ne compte pas comme preuve.
- Le test parcourt les sources du module, y compris les styles intégrés en TypeScript. Les 55 fichiers hors lot avec dette existante ont chacun un plafond explicite. Aucun fichier nouveau n’est admis. Les autres écrans MSS hors /mail ont eux aussi des usages historiques.
- Contrôle dans Chromium sur éléments isolés avec les feuilles Sass et les jetons CSS de weda2 compilés. Sur 34 variantes (initiales, compteurs, pastilles, filtres, boutons et bandeaux), le minimum mesuré est de 6,29:1. L’apparence de la page entière reste à vérifier en recette.
- Contrôle statique sur 21 feuilles dont 20 modifiées (`panel-splitter` déjà conforme). Aucun repli DS, hexadécimal, rgb/rgba ou corps fixe. Les 13 et 11 px deviennent respectivement md et sm, le calcul du centrage suit le titre md. La sélection conserve son repère même sur un message envoyé ou non lu.

### Correspondances par rôle

| Ancien jeton | Nouveau jeton selon la propriété |
|---|---|
| `--ds-color-background-brand` | `--ds-color-background-brand-strong` |
| `--ds-color-background-brand-subtle-hover` | `--ds-color-background-hover` |
| `--ds-color-background-danger-subtle` | `--ds-color-background-error-subtle` |
| `--ds-color-bg` | `--ds-color-background-surface` |
| `--ds-color-bg-hover` | `--ds-color-background-hover` |
| `--ds-color-bg-secondary` | `--ds-color-background-subtle` |
| `--ds-color-bg-subtle` | `--ds-color-background-subtle` |
| `--ds-color-bg-tertiary` | `--ds-color-background-emphasis`, `--ds-color-background-hover` |
| `--ds-color-border` | `--ds-color-background-neutral-strong`, `--ds-color-border-default`, `--ds-color-border-subtle` |
| `--ds-color-border-primary` | `--ds-color-border-default` |
| `--ds-color-brand` | `--ds-color-icon-brand`, `--ds-color-text-brand` |
| `--ds-color-brand-subtle` | `--ds-color-background-brand-surface`, `--ds-color-background-hover` |
| `--ds-color-danger` | `--ds-color-border-error-strong`, `--ds-color-text-error` |
| `--ds-color-danger-light` | `--ds-color-background-error-subtle` |
| `--ds-color-primary` | `--ds-color-action-primary-default`, `--ds-color-background-brand-strong`, `--ds-color-border-brand-strong`, `--ds-color-border-focus`, `--ds-color-icon-brand`, `--ds-color-text-brand` |
| `--ds-color-primary-hover` | `--ds-color-action-primary-hover` |
| `--ds-color-primary-light` | `--ds-color-background-brand-surface` |
| `--ds-color-purple-500` | `--ds-color-border-info-strong`, `--ds-color-text-info` |
| `--ds-color-success` | `--ds-color-background-brand-strong`, `--ds-color-text-success` |
| `--ds-color-success-light` | `--ds-color-background-success-subtle` |
| `--ds-color-surface-danger` | `--ds-color-background-error-surface` |
| `--ds-color-surface-hover` | `--ds-color-background-hover` |
| `--ds-color-surface-info` | `--ds-color-background-info-surface` |
| `--ds-color-text` | `--ds-color-text-primary` |
| `--ds-color-text-danger` | `--ds-color-text-error` |
| `--ds-color-text-default` | `--ds-color-text-primary` |
| `--ds-color-text-muted` | `--ds-color-text-secondary` |
| `--ds-color-text-on-brand` | `--ds-color-text-inverse` |
| `--ds-color-text-subtle` | `--ds-color-text-secondary` |
| `--ds-color-warning` | `--ds-color-border-warning-strong`, `--ds-color-text-warning` |
| `--ds-color-warning-light` | `--ds-color-background-warning-subtle` |
| `--ds-space-xs` | `--ds-gap-tiny` |
| `--mss-muted-text` | `--ds-color-text-secondary` |
| `--mss-primary-color` | `--ds-color-text-link-hover` |
| `--mss-warning-color` | `--ds-color-background-warning-strong` |

- client-angular, commit poussé `070744da feat(mss): appliquer les jetons Weda à la liste, aux dossiers et à la recherche — task-549`.
- Build weda2 vert. Suite complète npm test verte, 13 350 tests réussis, dont mss-lib 2 763 (223 fichiers, contrôle des jetons inclus) et weda2 2 686 rejoués, 9 cibles sur 12 en cache Nx.
- Passe qualité §Q sur le diff, sans simplification supplémentaire (outil natif /simplify non exposé, passe effectuée directement). ESLint ciblé sans erreur, les specs et le SCSS sont hors configuration. Fins de ligne homogènes et aucun changement TypeScript de production.
- 473 références DS définies sur les 21 feuilles. Convention jeton-ds-inexistant portée à 2. Autocontrôle 7/8, socle à jouer. Marqueur vert client-angular posé.

### Reprise 1 après /review

- B1. E2E-RING-004 v1 sur le montage Angular --serve-only, sans nouvel essai. Rouge avant correction, ancien RGB (30, 41, 59) attendu contre (8, 10, 39) reçu. L’attendu métier du catalogue reste le fond plein au dernier seuil. Version inchangée.
- La spec relève le fond ordinaire avant le changement de seuil, résout indépendamment le jeton inverse Weda dans le navigateur, exige un fond opaque et distinct et compare le style calculé de J+8. Classe et libellés conservés.
- Preuve par mutation. Une occurrence MUTATION-B1 remplace le fond inverse du compteur en retard par la surface ordinaire. Rouge sur « fond plein au dernier seuil », RGB (255, 255, 255) reçu contre (8, 10, 39) attendu. Feuille restaurée à l’identique, scénario vert de bout en bout en 39,4 s. Prévention dans conventions/e2e.md, couleur-de-charte.
- Unique changement de la reprise, `c359bef8 test(mss): vérifier le fond inverse du compteur en retard avec le jeton Weda — task-549`. Aucun autre appelant de cet attendu. Passe qualité manuelle sans changement. LF homogènes. ESLint ciblé 0 erreur, 6 avertissements préexistants hors lignes modifiées. Type-check des deux suites e2e vert. Build et npm test verts via cache Nx (12/12 pour les tests), marqueur vert renouvelé.

### Synchronisation 1

- client-angular — tête avant fusion : c359bef8a5edfdb29912ea9e69295f108e32f790, base avant fusion : f711f3a4af51d400634b9c07a8242c41c78f6546, fusion : 1a0c418ab8a8b8bf6ff1f06932ad7d8efb3745f8. La fusion locale 49ff4b24 de la seule a3264a4e a été retirée par `git reset --keep HEAD^1` après vérification des parents et de l’arbre propre. La nouvelle fusion inclut a3264a4e et a5445194.
- Conflit dans `front/libs/mss/src/features/mail/mss-mail.component.scss`. Le sélecteur passe dans la colonne des dossiers avec task-552. Son ancien en-tête disparaît ainsi que sa bordure. Les styles encore rendus conservent leurs jetons Weda. Aucun autre changement manuel. Les 21 feuilles emploient 481 références définies, sans repli, taille fixe, hexadécimal ou rgba. Minimum de contraste sur 34 variantes isolées dans Chromium, 6,29:1.
- Build weda2 vert (40,3 s), TypeScript E2E vert et 13 364 tests réussis en 102,1 s sur 12 cibles, dont neuf en cache. 2 777 tests mss-lib et 2 686 tests weda2 rejoués. Marqueur vert et branche poussée.
- api-mail hors périmètre, sur develop — base avant fusion : c3524480136e168af02ad3b7f4e60b603e46683f. Avance rapide à e5dba884, ajout de E2E-MAILBOX-008 v1 au périmètre du prochain passage.

### Synchronisation 2 (sur le poste, pendant la recette du 2026-12-19, à la demande de l'humain)

- Cause : `/recette` en code 4, branche en retard de 3 commits sur `feature/nova-mss-weda-integration` (task-545 `65e4cc57`, task-555 `9adbb0a0`, task-546 `a4225678`).
- Fusion `e43ae970` (avant fusion : `1a0c418a`), poussée sur `feat/hpf-task-549-couleurs-de-la-charte-liste-dossiers`.
- Conflit `mail-folder-list.component.scss` (`.folder-name-input`) : gardé `font-size: var(--ds-font-size-md)` (task-549) et le bloc `&:focus-visible` (task-546) ; `outline: none` retiré.
- Fusion automatique de `mail-header.component.scss` : le correctif de task-545 (`var(--ds-color-success, #10b981)`, jeton inexistant) devient `var(--ds-color-background-success-strong)`.
- **Décision humaine du 2026-12-19** : la barre de gauche d'une ligne sélectionnée reste **verte** (vert Weda `--ds-color-background-success-strong`), non lue comprise ; le non-lu reste bleu Weda. Remplace, pour la barre de sélection, le « bleu Weda » du Manual Test Plan (étape 1).
- Vérifié : `design-tokens.spec.ts` + specs mail-header / mail-folder-list (123/123), suite mss-lib complète 226 fichiers / 2 794 tests verts, stylelint 0 erreur. Pas de build de production ni de `/review --code` indépendant : la résolution est relue par la recette humaine.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (type non exposé dans Codex), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- client-angular 070744da. Styles et prévention conformes, aucun changement de code applicatif TypeScript. Règle 1b sans objet, aucun endpoint ni parcours modifié. E2E-RING-004 v1 reste au catalogue avec le même attendu fonctionnel.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- B1. E2E-RING-004 v1, hors socle, attend encore le fond littéral antérieur dans functional.e2e.ts:11412. Comparer au jeton Weda résolu, contrôler un fond opaque distinct du compteur ordinaire et conserver les assertions de classe et de libellé. Prouver le rouge et le vert.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at c359bef8a5edfdb29912ea9e69295f108e32f790.
- Relecteur : reviewer indisponible (type non exposé), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Diff 070744da..c359bef8 relu en premier. B1 corrigé sans récidive. La seule assertion concernée lit le jeton résolu indépendamment et garde les preuves de classe, d’opacité, de distinction et de libellés. Rouge, mutation et vert documentés. Aucun code partagé, parcours ou endpoint modifié (1b sans objet). Aucun arbitrage.
- Banc ciblé démonté. Le lanceur a attendu 3 min et signalé un arrêt forcé alors que les enfants étaient déjà en état zombie. Ports et conteneurs vérifiés libres après arrêt.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 3 (synchronisation, conflit à l'étape 8) — CHANGES REQUESTED

- Revue finale sur c359bef8. Marqueur vert de /develop réutilisé, aucun diff après approbation. 21 feuilles, 473 références, zéro écart. Critères automatisés et socle verts. Aucun impact api-mcp, client-mobile ou client-angular.
- Première synchronisation locale avec a3264a4e (task-543) sans conflit, correctif identique. Commit de synchronisation 49ff4b24 non poussé. Weda2, TypeScript E2E, lint et 13 363 tests verts. Le build MSS dépasse toujours le budget sur les deux versions (2,36 Mo chacune).
- À l’étape 8, la branche d’intégration a avancé à nouveau. Conflit de client-angular dans `front/libs/mss/src/features/mail/mss-mail.component.scss` avec a5445194 (task-552). Fusion annulée par `git merge --abort`. L’unique commit local sur la ligne des premiers parents est 49ff4b24, fusion de a3264a4e, sans autre modification locale. Repartir de c359bef8 selon le point 2 de la synchronisation.
- Conserver le déplacement du sélecteur et les couleurs Weda. La règle de l’ancien en-tête disparaît avec son élément. Aucun changement de comportement supplémentaire.

### Passage 4 (revue de la synchronisation) — APPROVED

- client-angular approved at 1a0c418ab8a8b8bf6ff1f06932ad7d8efb3745f8.
- Relecteur : reviewer indisponible (type non exposé), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- `git show --remerge-diff` ne révèle que le retrait de la règle de l’ancien en-tête de page. Le sélecteur reste dans la colonne des dossiers, les jetons Weda sont conservés et la classe homonyme des lignes a sa propre feuille. Aucun test affaibli. Aucun bloquant ou arbitrage.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 5 (validation finale) — APPROVED

- client-angular approved at 1a0c418ab8a8b8bf6ff1f06932ad7d8efb3745f8. Relecteur : reviewer indisponible (type non exposé), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep sans objet. Aucun diff depuis le passage 4, aucun constat ni arbitrage.
- Build weda2 et suite complète de /develop réutilisés pour 1a0c418a. 13 364 tests réussis, dont neuf cibles sur douze en cache. Huit critères automatisés satisfaits. Les contrôles visuels de la page entière restent à la recette humaine. Dérogation de taille MSS tracée dans le Lint log et la PR.
- Aucun changement de comportement exposé par une route. Les deux rapports E2E exécutés couvrent le socle et le scénario apporté par la synchronisation selon le catalogue. La tâche ne modifie aucun parcours.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Sonar log

- skipped — api-mail non touché.

### Synchronisation 1

- skipped — api-mail non touché, analyse non rejouée.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss`. Sélection Nx des projets affectés puis `nx run-many` sur `mss-e2e,mss-lib,mss` (repli task-367). Build sans filtre.
- État initial des trois projets — 0 erreur, 109 avertissements dont 17 corrigibles hors diff. Sur le seul fichier modifié éligible à ESLint, `functional.e2e.ts`, les six avertissements sont hors des lignes changées. Aucun fichier modifié par `--fix`. Patch initial vide, arbre propre.
- Itération 1/5 sur ce fichier. Arrêt avant la relance globale du lint et les tests Nx de cette étape.

| Itération | Erreurs avant | Erreurs après | Avertissements avant | Avertissements après | Build | Tests |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 6 | 6 | weda2 vert (cache), mss en échec | non joués |

Le paquet initial de `mss:build:production` dépasse la limite de 1 Mo sur la branche (2,37 Mo à `c359bef8`) et sur la base isolée (2,36 Mo à `f711f3a4`). Arrêt à l’étape 2, voir [la demande d’arbitrage](../questions/task-549.md). Aucun changement du budget. Aucune PR ouverte.

### Reprise du 19 décembre 2026 après décision humaine

- [Dérogation du 19 décembre](../questions/task-549.md) limitée au dépassement de taille sur `mss:build:production`. Le build Nx affecté a bien exécuté la cible. Échec reproduit, « bundle initial exceeded maximum budget », 2,37 Mo sur `c359bef8` contre 2,36 Mo sur la base de départ `f711f3a4` (écart affiché de +0,01 Mo). Budget inchangé de 1 Mo, aucun changement de `front/apps/mss/project.json`. La correction sur la branche d’intégration relève d’une tâche séparée.
- Itération 1/5 reprise sur le même code. Lint initial et final des trois projets concernés vert via cache Nx, 0 erreur et 109 avertissements. Aucun changement de source. Build de production `weda2` vert via cache Nx.
- Tests des projets affectés avec couverture et rapports JUnit, sans cache. Les trois cibles passent, 2 686 tests dans weda2, 2 763 dans mss-lib et 0 dans l’application mss, soit 5 449 réussis, aucun échec. La suite complète de `/develop` reste la preuve pour ce commit.

### Synchronisation 1

- Dérogation humaine du 19 décembre 2026 à la seule erreur « bundle initial exceeded maximum budget » de `mss:build:production`. Nouvelle mesure sur la base isolée `a5445194` à 2,36 Mo et la branche `1a0c418a` à 2,37 Mo. Écart affiché de +0,01 Mo, sans évolution notable par rapport au premier passage. Budget inchangé de 1 Mo, aucun changement de `front/apps/mss/project.json`. Correction prévue par task-555.
- Lint des trois projets affectés par le filtre MSS, 0 erreur et 109 avertissements avant et après. Les six avertissements du fichier éligible sont hors diff. Aucune modification par ESLint. Build weda2 vert via cache Nx après le build de /develop. Tests affectés sans cache avec couverture et rapports JUnit, 2 777 dans mss-lib et 2 686 dans weda2, aucun dans mss.

| Itération | Erreurs avant | Erreurs après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 0 | 0 | weda2 vert, échec MSS sous dérogation | 5 463 réussis |

## Lint mobile log

- skipped — no mobile change
- Synchronisation 1, même constat.

## E2E avant synchronisation

Hors socle, la quarantaine Angular E2E-COMPOSE-002 a 71 jours. La tâche de correction task-350 est archivée. Retrait à décider par l’humain, scénario non rejoué ici.

Socle + 0 scénarios créés — aucune version modifiée. Les deux rapports exécutés correspondent à `scope.txt`.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular touché | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 184,9 s |
| angular | client-angular touché | ✅ jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 182,3 s |

- Mobile 6bae283b — montage partagé 123,4 s, suite 44,2 s, parité 0,5 s, attente Angular 14,3 s et démontage 2,1 s.
- Angular c359bef8 — attente du backend 124,1 s, suite 57,3 s, parité 0,8 s et démontage commun.
- Catalogue `Api/Mail/e2e/scenarios.yml` sur develop c3524480. Aucune quarantaine ni divergence sur le périmètre joué. Aucun parcours modifié sans spec.
- Démontage complet. Alerte transitoire sur le port 4200 à l’arrêt d’Angular. Deux contrôles après la fin des deux voies ont confirmé les ports libres et l’absence de conteneur E2E.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## E2E log

Hors périmètre, E2E-COMPOSE-002 reste en quarantaine depuis 71 jours. Task-350 archivée, retrait réservé à l’humain.

Socle + 0 scénarios créés par task-549 + 1 apporté par la synchronisation — E2E-MAILBOX-008 v1.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 190,7 s |
| angular | client-angular | ✅ jouée avec mobile | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 188,8 s |

- Mobile 6bae283b — montage partagé 123,8 s, suite 42,5 s, parité 0,5 s, attente 21,9 s et démontage 1,4 s.
- Angular 1a0c418a — backend partagé 124,1 s, suite 64,1 s, parité 0,4 s.
- Catalogue `Api/Mail/e2e/scenarios.yml` sur develop e5dba884 depuis c3524480. Aucun écart, divergence ou quarantaine sur le périmètre. Aucun parcours modifié sans spec.
- Démontage complet. Alertes transitoires sur les ports, deux contrôles confirment les ports libres et aucun conteneur résiduel.

Socle + 1 scénario créé : E2E-MAILBOX-008

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-MAILBOX-008 | 1 | headless | L'adresse de la boîte ouverte remplace le titre des dossiers | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12694

Cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`. Recette et fusion réservées à l’humain.

## Merged

Mergée le 2026-12-19 par l'humain (`/merge task-549 --i-tested`, après recette humaine du même jour).

- `client-angular` : PR 12694 complétée, squash `58f71ae3` sur `feature/nova-mss-weda-integration` ; branche `feat/hpf-task-549-couleurs-de-la-charte-liste-dossiers` supprimée (distante ; aucune branche locale).
