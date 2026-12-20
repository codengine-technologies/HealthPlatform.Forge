# todo-task-557.md — Couleurs de la charte, lot 4 : fiche patient et biologie

**Repos**: client-angular
**Synchronisations**: 1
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

En tant que médecin qui ouvre la fiche d'un patient dans weda2 (synthèse, antécédents, chronologie des documents, biologie), je veux qu'elle ait les couleurs, les tailles de texte et les contours du reste de Weda, **sans qu'aucune valeur anormale ou critique ne devienne moins visible**.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/patient/components/biology-timeline/biology-timeline.component.scss` | 35 | — | 15 | — | 17 | oui |
  | `features/patient/components/clinical-synthesis/clinical-synthesis.component.scss` | 11 | — | 18 | 1 | 7 | oui |
  | `features/patient/components/medical-document-modal/medical-document-modal.component.scss` | 25 | — | 3 | 2 | 9 | oui |
  | `features/patient/components/medical-history/medical-history.component.scss` | 17 | — | 13 | — | 8 | oui |
  | `features/patient/components/patient-card/patient-card.component.scss` | 14 | 1 | 2 | 4 | 8 | oui |
  | `features/patient/components/patient-search/patient-search.component.scss` | 18 | 1 | — | 2 | 8 | oui |
  | `features/patient/components/patient-timeline/patient-timeline.component.scss` | 23 | — | 1 | 3 | 6 | oui |
  | `features/patient/components/timeline-document-group/timeline-document-group.component.scss` | 24 | — | 9 | 2 | 13 | oui |
  | `features/patient/components/timeline-period-separator/timeline-period-separator.component.scss` | 2 | — | — | — | 1 | oui |
  | `features/patient/mss-patient.component.scss` | 3 | 5 | — | — | 2 | oui |
  | `ui/biology/biology.component.scss` | 29 | — | 6 | — | 13 | oui |
  | `ui/biology-value/biology-value.component.scss` | 3 | 1 | 11 | 18 | 5 | oui |
  | **Total (12 fichiers)** | **204** | **8** | **78** | **32** | **97** | |

- `ui/biology-value` porte les trois états d'une valeur de biologie en couleurs Tailwind en dur : vert `#22c55e` / `#16a34a`, ambre `#f59e0b` / `#d97706`, rouge `#ef4444` / `#dc2626`, et une barre de normalité en dégradé. Il est aussi affiché par le widget de biologie anormale du tableau de bord (task-558).
- `ui/biology` sert la fenêtre du document médical de la fiche patient.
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
- [x] `design-tokens.spec.ts` vert, avec les 12 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [x] Dans les 12 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la fiche d'un patient (recherche patient, puis ouverture).
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Recherche** : la liste des patients et la carte patient sont aux couleurs Weda.
2. **Chronologie** : groupes de documents, séparateurs de période et document médical ouvert en fenêtre : couleurs Weda.
3. **Biologie** : sur un patient qui a une valeur anormale et une valeur critique, les trois états (normal, anormal, critique) restent nettement distincts dans la chronologie de biologie, la synthèse et la fenêtre du document.
4. **Synthèse clinique et antécédents** : lisibles, mêmes couleurs que le reste de la page.
5. Comparer avec les captures d'avant : rien n'a bougé de place ; les textes de 13 px passent à 14 px.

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
- **Référentiels métier** : aucun. La signalisation des anomalies biologiques (HPRIM, CDA) reste portée par les mêmes données ; seule sa couleur change, à visibilité au moins égale (règles 5 et 6).
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> client-angular  basculé : fix/hpf-task-555-budget-de-production-mss-autonome (task-555 en done-) → feature/nova-mss-weda-integration @58f71ae3

- `client-angular` (pushed, TFS) : feat/hpf-task-557-couleurs-de-la-charte-lot-4-fiche — depuis feature/nova-mss-weda-integration
- forge NON MIS À JOUR au premier pull (journal modifié par /start). Plan de contrôle synchronisé par lane.sh sync avant réservation. Dépendance task-549 archivée, squash 58f71ae3.

## Timings

*(généré par `tools/timing/report.sh --task task-557 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 07 s | — | — | — | — |
| /develop | ok | 2 min 16 s | 2 (52 s) | 6 (4 min 35 s) | — | client-angular 2B/6T |
| /review-code | ok | 2 min 11 s | — | — | — | — |
| /sonar | skipped | 0.4 s | — | — | — | api-mail inchangé |
| /lint-angular | ok | 30 s | 1 (27 s) | 1 (2 min 30 s) | — | client-angular 1B/1T |
| /lint-mobile | skipped | 0.9 s | — | — | — | synchronisation 1 — client-mobile non touché |
| /e2e | ok | 1 min 45 s | — | — | — | e2e ×5 (4 min 24 s) |
| /review | ok | 26 s | — | — | — | — |
| /tech-writer | ok | 1.0 s | — | — | — | E029 : task-551 et task-557 livrées |
| **Total cycle** | | **9 min 20 s** | **3 (1 min 20 s)** | **7 (7 min 06 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×1 (2.5 s), lint ×8 (2 min 17 s)

## Develop log

- frontend-design : appliqué (fiche patient, recherche, synthèse, chronologie et biologie).
- Conserver les composants, les positions et les libellés. Remplacer les couleurs selon leur rôle et les tailles selon l’échelle Weda.
- Distinguer normal, anomalie et criticité par les familles success, warning et error, en vérifiant séparément textes et marques.
- Garder le contraste des commandes actives et des compteurs.
- Serena : indisponible (aucun outil Serena exposé à cette session Codex), repli git grep. Usages de biology-value dans la fenêtre, la chronologie et le widget vérifiés. Les scénarios existants vérifient les classes de gravité conservées.
- Aucun DTO, contrat, endpoint ni parcours modifié. Les classes et les informations de gravité viennent toujours des mêmes composants. Les tracés SVG n’exposent qu’un indicateur binaire, les cellules conservent les trois degrés.
- Preuve rouge sur 58f71ae3 après retrait des seules 12 lignes de pendingMigration. `npx vitest run --root libs/mss design-tokens.spec.ts` échoue sur 204 références inconnues puis passe (1/1). Les tentatives avec un mauvais chemin puis --config seul ne comptent pas (aucun test).
- Audit des 12 feuilles. 429 références définies, 97 tailles sur l’échelle. Aucun repli, hexadécimal, rgba ou taille fixe. Aucun inconnu supplémentaire par rapport à la liste existante, compteur jeton-ds-inexistant inchangé.
- Chromium, styles Sass et jetons Weda compilés, 38 cas isolés, sans données. Boutons actifs 6,70:1, initiales 6,29:1. Marqueur sans jauge 3,62:1, pulsation vers la nuance plus sombre. Le survol du tableau utilise le fond de marque clair (ambre 700 à 3,52:1 au lieu de 2,95 sur le gris).

| Signal | Texte sur fond subtil de son état | Point sur blanc et dégradé |
|---|---|---|
| Normal | success-800, 5,80:1 | success-800, 6,51:1 |
| Anormal | warning-800, 6,79:1 | warning-700, 3,75:1 |
| Critique | error-800, 5,91:1 | error-600, 3,84:1 |

Les nuances plus claires échouent pour les textes (success-700 à 2,52, warning-700 à 3,18 et error-700 à 4,10). Sur blanc, success-700 reste à 2,83. Sur le fond teinté de leur état, les flèches ambre et rouge restent à 3,18 et 3,04.

### Correspondances des jetons absents

| Ancien jeton | Nouveau jeton selon le rôle |
|---|---|
| --ds-background | --ds-color-background-default |
| --ds-bg-hover | --ds-color-background-hover, --ds-color-background-brand-surface dans la grille |
| --ds-bg-muted, --ds-color-bg-secondary | --ds-color-background-subtle |
| --ds-surface, --ds-color-bg-primary | --ds-color-background-surface |
| --ds-border-color | --ds-color-border-default, --ds-color-background-neutral-strong pour le rail |
| --ds-primary | --ds-color-action-primary-default, --ds-color-border-brand-strong, --ds-color-border-focus, --ds-color-text-brand, --ds-color-icon-brand |
| --ds-primary-light | --ds-color-background-brand-surface |
| --ds-text | --ds-color-text-primary |
| --ds-text-secondary | --ds-color-text-secondary |
| --ds-text-tertiary | --ds-color-text-tertiary |

- client-angular poussé, `d0fa9887 feat(mss): appliquer la charte Weda à la fiche patient et aux signaux biologiques — task-557`.
- Build weda2 vert, npm test 12/12 cibles vertes dont 9 en cache. Marqueur vert posé sur d0fa9887.
- Passe qualité manuelle selon §Q (/simplify natif absent). Réutilisation des jetons et regroupement des états haut et bas, pas de simplification supplémentaire. Fins de ligne homogènes, diff --check propre. ESLint ciblé ignore les 12 SCSS et la spec. Le diagnostic supplémentaire --no-ignore exclut la spec du projet TypeScript ESLint. Vitest l’exécute.
- Autocontrôle 7/8, socle à jouer. Recette visuelle réservée au HAG.

### Synchronisation 1 (2026-12-20, poste)

Demandée par l'humain après l'arrêt de `/merge task-557` (fusion simulée en conflit depuis les merges de task-550 et
task-551).

- **client-angular**
  - tête avant fusion : `d0fa988790621424fe1513dfddd0bef78045a964` (branche locale alignée, 0 commit non poussé) ;
  - base avant fusion : `58f71ae373f5d4550f2b2bb7658834c27ff24bf6` ;
  - arrivés sur `origin/feature/nova-mss-weda-integration` : `0a787292` (task-550), `f15554ef` (task-551) ;
  - fusion : `a78ed9d1` (`git merge --no-ff origin/feature/nova-mss-weda-integration`), poussée.
  - Fichier en conflit : `front/libs/mss/src/design-tokens.spec.ts`, un bloc de la liste d'attente. Vue diff3 :
    task-557 retirait `ui/biology` et `ui/biology-value`, l'intégration retirait `ui/html-editor` (task-550) et
    `ui/mail-summary` (task-551). Aucune entrée commune : bloc vidé, les retraits de tous les lots gardés. Contre la
    branche d'intégration, le fichier ne diffère plus que des 12 retraits de task-557.
  - Aucune autre modification de code.
  - Build weda2 vert (13 s). Suite complète verte : 13 389 tests (12 cibles Nx, 9 en cache sur entrées inchangées,
    `mss-lib` rejouée : 2 801 tests), 1 min 10 s.
  - Vert marqué sur `a78ed9d1`.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at d0fa9887. Relecteur indépendant reviewer via Claude CLI. Les douze feuilles respectent la charte et les contrastes. Les douze retraits du test sont les seules modifications TypeScript. Aucun bloquant.
- Règle 1b sans objet, aucun changement de parcours ou d’endpoint. Test de jetons rouge puis vert. Aucun attendu des scénarios existants ne fixe les anciennes couleurs.
- Serena : indisponible (MCP en connexion), repli git grep.
- Suggestions de recette. Vérifier la lisibilité du fond clair des lignes signalées (S2). L’ordre des déclarations Sass de la courbe (S4) n’a pas bloqué la compilation.
- Contrats, code 0. Avertissements de lecture tolérante préexistants.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### Arbitrage humain

- S1. La courbe reçoit uniquement un indicateur binaire. Les points signalés sont ambre, y compris si la cellule est rouge. Garder la gravité sur la cellule et envisager de transmettre la gravité à la courbe dans une évolution dédiée.
- S3. Garder la couleur pour la gravité, conformément à la règle 6. L’infobulle donne les bornes et l’interprétation si elle est fournie. La flèche indique la tendance.

### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant reviewer. Diff vide depuis d0fa9887. Build + tests : vert de /develop réutilisé (d0fa9887). DoD 8/8, socle et parité verts sur les deux clients. Aucun endpoint, règle 1b sans objet. Aucun conflit avec la branche d’intégration.
- Serena : non utilisé (diff vide). Le repli du développement concerne les outils de la session Codex. Aucun arbitrage supplémentaire.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### Amélioration continue

Les douze retraits de pendingMigration rendent bloquante toute réintroduction d’un jeton inconnu dans les fichiers migrés. Le contrôle de contraste distingue textes et marqueurs sur leurs fonds.

### Passage 3 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-20) — CHANGES REQUESTED

`/merge task-557 --i-tested` s'est arrêté avant toute complétion (`questions/merge-task-557.md`) : la fusion simulée
(`git merge-tree`) de la branche dans `origin/feature/nova-mss-weda-integration` est en conflit depuis les merges de
task-550 (`0a787292`) et task-551 (`f15554ef`). L'humain a choisi le 2026-12-20 la synchronisation sur le poste, par
`/develop task-557 --synchro`.

- **client-angular** : fichier en conflit, `front/libs/mss/src/design-tokens.spec.ts` (liste d'attente du test
  « Jetons définis du design system ») : chaque lot y retire ses propres fichiers.

#### À corriger par la reprise

- S1 — synchroniser client-angular avec `origin/feature/nova-mss-weda-integration` (`git merge`, règle 4). La
  résolution garde les retraits de tous les lots : aucune entrée retirée par task-550, task-551 ou task-557 ne revient
  dans la liste d'attente. Build et suite complète rejoués.

#### Arbitrage humain

- Aucun nouveau.

### Passage 4 (revue de la synchronisation, 2026-12-20) — APPROVED

- **client-angular approved at** : `a78ed9d1` (la fusion). Relecteur : agent `reviewer`. Serena : non sollicité
  (table de chaînes et feuilles SCSS), repli git grep et recomptage par script.
- `git show --remerge-diff a78ed9d1` : seul `design-tokens.spec.ts`, bloc vidé (`ui/biology`, `ui/biology-value`
  retirés par task-557 ; `ui/html-editor`, `ui/mail-summary` retirés par l'intégration). Recompte sur l'arbre
  fusionné : les 19 entrées restantes ont un plafond égal au compte réel, aucun fichier hors table en défaut, les
  fichiers retirés à 0. Corps du test inchangé. Aucun fichier supprimé ni renommé ; `patch-id` de la fusion égal au
  côté intégration (spec exclu).
- Assemblage : fichiers disjoints entre les lots hors le spec ; aucune variable CSS locale retirée d'un côté et lue de
  l'autre, aucun `@use` croisé, `libs/design-system` non touché.
- S1 du passage 3 : corrigé.
- 4c : `contract_impact.py check` code 0, aucun impact sur les trois consommateurs.
- ⚠️ Non bloquant : le commentaire de `design-tokens.spec.ts:5` cite task-550 et task-551 pour /mail, pas task-557
  pour /patient et la biologie (documentaire).

#### Arbitrage humain

- Aucun nouveau.

### Passage 5 (validation finale après la synchronisation 1, 2026-12-20) — APPROVED

- Build + tests : vert de `/develop` réutilisé (`green.py check` 0, client-angular `a78ed9d1`).
- Diff postérieur à l'approbation : aucun (HEAD = `a78ed9d1` = `approved at` du passage 4). `/sonar` sans objet,
  `/lint-angular` 0 erreur sans commit.
- Étape 8 : `origin/feature/nova-mss-weda-integration` n'a pas bougé depuis la fusion (0 commit en retard).
- 4b : `## E2E log` vert (voie mobile réutilisée, voie Angular rejouée), parité verte, aucun scénario créé ni apporté.
- 4c : `contract_impact.py check` code 0.
- DOD inchangée depuis le passage 2 ; la fusion n'ajoute que le code de task-550 et task-551, validé dans leurs cycles.
- PR client-angular 12698 mise à jour (`pr.sh create`, idempotent), note de synchronisation en tête.

#### Arbitrage humain

- Aucun nouveau.

## Sonar log

- /sonar skipped — aucun changement api-mail.

## Lint log

- Mode A. Base origin/feature/nova-mss-weda-integration. Repli task-367 avec nx show projects --affected puis run-many sur mss, mss-lib et mss-e2e (tag:scope:mss). Build et tests affected sans filtre.
- ESLint --fix limité aux fichiers de la tâche pour préserver le reste et les fichiers gelés. Aucun changement. La configuration ignore les styles et la spec. Arrêt sans progression. Aucun correctif manuel.
- Résidu préexistant vérifié par diff vide du fichier contre la base. Deux erreurs import/no-duplicates dans features/mail/mss-mail.component.ts, lignes 84 et 86 (mail-key.util), hors périmètre. 57 avertissements mss-lib et 52 mss-e2e.
- Build 2/2 dont un en cache. Couverture sans cache, rapports JUnit mss-lib 2 794, weda2 2 686, mss 1, aucun échec.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 2 → 2 | 109 → 109 | vert | verts |

- **Synchronisation 1 (2026-12-20, poste)** : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration
  --head=HEAD --parallel=3 --projects=tag:scope:mss` sur la fusion `a78ed9d1` : 4 cibles, 0 erreur (les deux
  `import/no-duplicates` résorbés par task-550). Aucune itération, aucun commit. Le vert de `/develop` sur `a78ed9d1`
  tient (`green.py check` 0).

## Lint mobile log

- skipped — no mobile change

## E2E log

### Synchronisation 1 (2026-12-20, poste)

| Voie | Jouée | Mode | Durée | Résultat | HEAD |
|---|---|---|---|---|---|
| mobile | réutilisée (même empreinte, vert de task-551 du jour) | — | — | socle vert | api-mail 0b49c09f, client-mobile develop (non touché) |
| angular | jouée | seule | 71 s | 2 verts, 0 flaky, 0 rouge | api-mail 0b49c09f, client-angular a78ed9d1 |

- Périmètre : `lane_cache.py run --since-base 0b49c09f` (catalogue d'api-mail identique à `origin/develop` : aucun
  scénario apporté par la synchronisation). `scope.txt` = `socle`, identique dans les deux `*-lane.json`. Porte
  `gate` : code 0. Démontage complet, aucun conteneur e2e résiduel, ports libres.

Socle + 0 scénarios créés + 0 apportés par la synchronisation

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage initial (forge-4)

Socle + 0 scénarios créés. Les deux rapports et scope.txt concordent.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, jouée avec Angular | 1 vert | 186,650 s |
| angular | client-angular | verte, jouée avec mobile | 2 verts | 184,251 s |

- Montage commun 121,960 s, suites mobile 42,487 s et Angular 61,373 s, parité 0,610 s et 0,579 s, démontage 2,006 s.
- Catalogue Api/Mail/e2e/scenarios.yml @ 0b49c09f. Aucun flaky, aucune quarantaine, aucune divergence sur le périmètre. Aucun parcours modifié.
- Démontage complet, six ports libres et aucun conteneur résiduel. Durée commune 187,197 s, médiane des dix précédentes 188,372 s.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12698 (awaiting-human-merge)

## Merged

- Date : 2026-12-20, par `/merge task-557 --i-tested` (attestation humaine, HAG), après la synchronisation 1.
- client-angular : PR 12698 complétée (squash) dans `feature/nova-mss-weda-integration` → `253f6f42`, label retiré,
  branche source supprimée sur TFS, branche locale supprimée.
- Nuit e2e : nuit du 2026-12-20 verte (`nightly.py merge-check` 0).
- CI `develop` : sans objet, aucun dépôt GitHub dans la task.
- Staging : aucune branche staging (task partie par `/pilote`).
