# todo-task-559.md — Couleurs de la charte, lot 6 : journal d'audit

**Repos**: client-angular
**Couloir**: forge-4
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

En tant que médecin qui consulte le journal des actes faits sur sa boîte (règle 14 : chaque acte imputé à son auteur), je veux qu'il ait les couleurs, les tailles de texte et les contours du reste de Weda.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/audit/components/audit-detail/audit-detail.component.scss` | 8 | — | 1 | 1 | 5 | oui |
  | `features/audit/components/audit-filter/audit-filter.component.scss` | 11 | — | 2 | 2 | 4 | oui |
  | `features/audit/components/audit-list/audit-list.component.scss` | 37 | — | 12 | 1 | 11 | oui |
  | `features/audit/components/audit-timeline/audit-timeline.component.scss` | 28 | — | 9 | 1 | 17 | oui |
  | `features/audit/mss-audit.component.scss` | 5 | — | 4 | 4 | 4 | oui |
  | **Total (5 fichiers)** | **89** | **0** | **28** | **9** | **41** | |

- Le journal distingue par la couleur la famille des actes (lecture, envoi, suppression…) et l'auteur. Ces distinctions restent lisibles (règle 5).
- Le journal réutilise `mss-mail-header` pour l'objet d'un acte : sa ligne est déjà migrée par task-549.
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
6. **La liste d'attente se vide** : les lignes des fichiers marqués « oui » sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
7. **Hors périmètre** : la mise en page (rien ne bouge de place), les libellés, le clavier, et les fichiers des autres
   tasks de la série.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] `design-tokens.spec.ts` vert, avec les 5 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [x] Dans les 5 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page Journal d'audit.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Filtres** : champs, boutons et filtres actifs aux couleurs Weda.
2. **Liste et chronologie** : chaque famille d'actes garde une couleur distincte, lisible ; l'auteur et la boîte se lisent.
3. **Détail d'un acte** : mêmes couleurs que le reste de la page.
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
- **Référentiels métier** : aucun. Le contenu du journal (auteur, rôle, boîte, action, objet) ne change pas ; seule sa couleur change.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Timings

*(généré par `tools/timing/report.sh --task task-559 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 00 s | 1 (3.4 s) | — | — | client-angular 1B/0T |
| /develop | ok | 7 min 40 s | 3 (1 min 14 s) | 8 (4 min 30 s) | — | client-angular 3B/8T |
| /review-code | ok | 1 min 51 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 5 min 14 s | 1 (23 s) | 1 (2 min 33 s) | — | 1 itération(s), client-angular 1B/1T, 2 erreurs et 109 avertissements préexistants, hors diff |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 5 min 52 s | — | — | — | e2e ×3 (5 min 22 s), socle + 0, mobile réutilisé, Angular joué, parité verte |
| /review | ok | 1 min 15 s | — | — | — | — |
| /tech-writer | ok | 1.8 s | — | — | — | E029 : lot 558-560 livré |
| **Total cycle** | | **22 min 57 s** | **5 (1 min 41 s)** | **9 (7 min 03 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×7 (1 min 31 s)

## Branches

- `client-angular` (pushed, TFS) : fix/hpf-task-559-couleurs-de-la-charte-lot-6-journal-d — depuis feature/nova-mss-weda-integration @58f71ae3

## Develop log

- Serena : indisponible (serveur absent dans Codex), repli git grep.
- frontend-design : appliqué (journal, filtres, liste, chronologie et détail).
- Conserver la disposition et la hiérarchie des cinq composants. Utiliser les fonds, textes, contours et ombres Weda.
- Distinguer les familles et les auteurs sur les fonds normaux et interactifs. Vérifier les contrastes des états et du focus.
- Arrondir les corps de texte sur l’échelle de la charte, vers le haut en cas d’égalité.

### Vérifications et périmètre

- Seul `client-angular` change. Aucun contrat, endpoint, paquet ou parcours modifié. Les gabarits distinguent les actes par leur libellé et le succès de l’erreur par le statut. Aucune classe par type de lecture, d’envoi ou de suppression dans la liste ou la chronologie de référence. La migration conserve ce codage et distingue les mentions système et assistant. La comparaison visuelle reste à faire en recette.
- Test `npx vitest run --root libs/mss design-tokens.spec.ts` sur 58f71ae3 après retrait des cinq entrées du journal de `pendingMigration` uniquement. Rouge sur 89 usages de 10 noms (8, 11, 37, 28, 5), puis vert (1/1). Les 41 corps de texte suivent l’échelle Weda, dont 11 → 12, 13 → 14, 15 → 16 et 22 → 24 px.
- Contrôles Chromium sur fragments synthétiques avec le SCSS des composants et les jetons compilés. Sur la feuille de référence, « Erreurs » actif survolé donne 1:1, puis 7,46:1. Prévention dans `conventions/angular.md`, entrée `jeton-ds-inexistant` (+1, noms absents des tables précédentes dont `--ds-primary-hover`).

### Correspondance des jetons

| Ancien jeton | Nouveau jeton selon le rôle |
|---|---|
| `--ds-background` | `--ds-color-background-default` (page), `--ds-color-background-subtle` (champs, détails et en-têtes) |
| `--ds-background-hover` | `--ds-color-background-hover` |
| `--ds-border` | `--ds-color-border-default`, `--ds-color-action-outline-hover` (commandes), `--ds-color-background-neutral-strong` (chronologie) |
| `--ds-danger` | `--ds-color-text-error`, `--ds-color-border-error-strong`, `--ds-color-background-error-strong` (point), `--ds-color-action-destructive-hover` (fond du bouton actif) |
| `--ds-primary` | `--ds-color-text-brand`, `--ds-color-action-primary-default`, `--ds-color-border-brand-strong`, `--ds-color-border-focus` |
| `--ds-primary-hover` | `--ds-color-action-primary-hover` |
| `--ds-primary-light` | `--ds-color-background-brand-surface`, `--ds-color-background-brand-subtle` (sélection) |
| `--ds-success` | `--ds-color-text-success`, `--ds-color-action-success-hover` (point) |
| `--ds-text` | `--ds-color-text-primary` |
| `--ds-text-secondary` | `--ds-color-text-secondary` |

Les surfaces blanches et textes inversés prennent les jetons de surface et de texte inverse. Les ombres emploient `--ds-shadow-sm` et `--ds-shadow-focus-primary`. La barre de sélection verte est encadrée de vert foncé pour rester lisible sur le fond sélectionné.

### Validation de client-angular

- a9303d45 fix(mss) appliquer les jetons Weda au journal d’audit.
- 4eb1d121 refactor(mss) simplify pass (/simplify). Passe locale selon §Q, regroupement des fonds et ombres des panneaux, des boutons et des textes de réponse. Vert foncé sémantique comme dans les composants MSS existants.
- Build weda2 et npm test verts avant et après simplification (12 cibles, 9 en cache à chaque passage). Deux commits poussés ensemble. Marqueur vert posé sur 4eb1d121.
- Cinq feuilles, 169 références à 41 jetons définis. Aucun repli, hexadécimal, rgba ou corps fixe. Les 41 déclarations initiales sont regroupées en 40, les 44 sélecteurs compilés ont la taille attendue. 66 vérifications Chromium réussies après simplification, texte ≥ 6,29:1 et repères testés ≥ 3,84:1.
- ESLint ciblé ignore les cinq feuilles et le spec selon la configuration. Stylelint sans erreur, deux avertissements existants sur word-break dans audit-detail, lignes 41 et 67. Fins de ligne homogènes. E2E-AUDIT-001 et 002 ne dépendent pas de couleurs fixes.
- Auto-contrôle de la DoD 7/8. Socle des deux voies à jouer après approbation.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at 4eb1d121. Relecteur indépendant `reviewer` via Claude CLI. Six fichiers relus, cinq retraits stricts, 41 jetons définis, échelle et dimensions vérifiées. Aucun bloquant.
- Trois suggestions pour la recette visuelle. Vérifier le poids du trait vertical de la chronologie, la visibilité de la loupe et la couleur des mentions système et assistant sur les lignes en erreur.
- Règle 1b sans objet pour les endpoints. Test des jetons vu rouge sur 89 références puis vert. Aucun parcours modifié, aucun scénario nouveau ou versionné.
- Serena : indisponible (connexion du serveur, SCSS hors symboles TypeScript), repli git grep.
- Contrats vérifiés. Avertissements de lecture tolérante sur 14 champs mobiles et 13 Angular, sans impact.

- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant `reviewer`. Diff vide depuis 4eb1d121. Build + tests : vert de /develop réutilisé (4eb1d121). DoD 8/8. Aucun endpoint ni parcours modifié, règle 1b sans objet. Socle vert et parité vérifiée. Aucune reprise. Intégration déjà à jour.
- Serena : utilisé (0 recherches), aucun symbole modifié depuis l’approbation. Vérifications par Grep.
- Les trois suggestions de recette du passage 1 figurent dans la PR. Aucun blocage ni arbitrage.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Lint log

- Mode A. Base `origin/feature/nova-mss-weda-integration`, périmètre `tag:scope:mss`. Repli task-367 avec `nx show projects --affected` puis `nx run-many` sur mss, mss-lib et mss-e2e. Build et tests affected sans filtre.
- ESLint ciblé et --fix limités aux six fichiers de la tâche. Tous ignorés par la configuration, aucune modification. Aucun correctif manuel. Arrêt sans progression.
- Deux erreurs import/no-duplicates préexistantes, `features/mail/mss-mail.component.ts` lignes 84 et 86, fichier identique à la base. 57 avertissements mss-lib et 52 mss-e2e.
- Deux builds verts dont un en cache. Tests de couverture sans cache, 5 481 tests JUnit sans échec (mss 1, weda2 2 686, mss-lib 2 794).

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 2 → 2 | 109 → 109 | vert | verts |

## Lint mobile log

- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile | Même code et même socle | Vert réutilisé de task-557 du 19/12/2026, empreinte 47ed579c8898dda13b34 | 1/1 | 0 s |
| Angular | client-angular 4eb1d121 | Vert rejoué | 2/2 | 321,944 s |

- Angular, montage 90,109 s, application 0,120 s, suite 50,425 s, parité 0,625 s. Le lanceur a attendu 3 min et signalé un arrêt forcé au démontage. Les processus enfants étaient déjà terminés (état Z). Ports 5052, 8100, 4200, 3993, 3465 et 3143 libres, aucun conteneur de test résiduel.
- Catalogue api-mail 0b49c09f sur develop. Aucun flaky, rouge, saut, quarantaine ou divergence sur le périmètre. Aucun parcours modifié sans scénario.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12703 — `awaiting-human-merge` vers `feature/nova-mss-weda-integration`

## Merged

- Date : 2026-12-20, sur demande de l'humain (« finis le merge » du lot E029, attestation HAG).
- client-angular : PR 12703 complétée (squash) dans `feature/nova-mss-weda-integration` → `cf085f15`, label retiré,
  branche source supprimée sur TFS. Fusion simulée sans conflit avant la complétion.
- Nuit e2e : nuit du 2026-12-20 verte (`nightly.py merge-check` 0).
- CI `develop` : sans objet, aucun dépôt GitHub dans la task.
- Staging : aucune branche staging (task partie par `/pilote`).
