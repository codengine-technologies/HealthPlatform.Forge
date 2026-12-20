# todo-task-560.md — Couleurs de la charte, lot 7 : carnet de contacts et annuaire

**Repos**: client-angular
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

En tant que médecin qui gère son carnet de contacts et cherche un confrère dans l'Annuaire Santé depuis weda2, je veux que la page ait les couleurs, les tailles de texte et les contours du reste de Weda.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/contacts/mss-contacts.component.scss` | 72 | 58 | 20 | 10 | 55 | oui |
  | **Total (1 fichiers)** | **72** | **58** | **20** | **10** | **55** | |

- Un seul fichier, mais le plus endetté du module : 72 jetons inexistants, 58 replis, 55 tailles fixes, dix tailles en `rem` différentes (`0.625rem` à `1.375rem`).
- La page réutilise `ui/contact-avatar`, déjà migré par task-549.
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
- [x] `design-tokens.spec.ts` vert, avec les 1 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [x] Dans les 1 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page Contacts.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Carnet** : liste, avatars d'initiales, fiche d'un contact et formulaire : couleurs Weda, initiales lisibles.
2. **Annuaire Santé** : critères de recherche, résultats, badge d'adresse MSSanté : couleurs Weda.
3. **Import vCard** et messages d'erreur : mêmes couleurs que le reste de la page.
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
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> client-angular  basculé : feat/hpf-task-558-couleurs-de-la-charte-lot-5-tableau-de (task-558 en done-) → feature/nova-mss-weda-integration @58f71ae3
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Journal de mesure synchronisé par lane.sh sync avant réservation.

- `client-angular` (pushed, TFS) : feat/hpf-task-560-couleurs-de-la-charte-lot-7-contacts — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-560 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 08 s | — | — | — | — |
| /develop | ok | 2 min 03 s | 3 (1 min 49 s) | 7 (5 min 50 s) | — | client-angular 3B/7T |
| /review-code | ok | 3.8 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 17 s | 1 (28 s) | 1 (2 min 45 s) | — | client-angular 1B/1T |
| /lint-mobile | skipped | 0.9 s | — | — | — | synchronisation 1 — client-mobile non touché |
| /e2e | ok | 1 min 36 s | — | — | — | e2e ×7 (6 min 39 s) |
| /review | ok | 0.9 s | — | — | — | — |
| /tech-writer | ok | 45 s | — | — | — | E029, 22 tâches, 0 RG, task-driven |
| **Total cycle** | | **5 min 58 s** | **4 (2 min 17 s)** | **8 (8 min 36 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×9 (1 min 57 s)

## Develop log

- frontend-design : appliqué (carnet de contacts, annuaire et import vCard).
- Conserver la disposition et les composants existants, dont contact-avatar.
- Réserver les tons de marque aux actions et distinguer la sélection par le vert Weda.
- Conserver la hiérarchie des titres et légendes sur l'échelle Weda, vérifier les contrastes sur chaque fond.
- Serena : indisponible (MCP absent), repli git grep. Seuls le style du composant et le retrait d’une ligne de pendingMigration changent. Aucun DTO, contrat interop, endpoint, gabarit ni parcours modifié.
- Sur 58f71ae3, après retrait de la dérogation Contacts, `npx vitest run --root libs/mss design-tokens.spec.ts` échoue ligne 92 avec 72 usages inconnus au lieu de 0. Même test vert après migration. Contrôle final de la feuille contre les définitions SCSS Weda, 218 références définies, aucun repli, hexadécimal, rgba ou taille fixe. Les 55 corps de texte suivent l’échelle Weda, égalités arrondies vers le haut.
- Mesure locale dans Chromium sur éléments isolés, SCSS compilé et styles weda2. Minimum des textes mesurés 6,29:1 (initiales et badge de certification), contour actif 4,51:1 et étoile 7,99:1 sur blanc. Le filet sombre de la sélection contraste à 8,72:1 avec la barre verte et à 11,89:1 avec le fond. Le fond désactivé distingue les commandes vCard sur blanc, contraste du texte 7,91:1. Vérification des pages complètes en recette humaine.
- Prévention dans conventions/angular.md, jeton-ds-inexistant, avec les noms absents et la mesure du repère de sélection.

### Ancien jeton → nouveau jeton

| Ancien | Nouveau selon le rôle |
|---|---|
| `--ds-color-bg-primary` | `--ds-color-background-surface` |
| `--ds-color-bg-secondary` | `--ds-color-background-subtle` |
| `--ds-color-bg-tertiary` | `--ds-color-background-hover`, `--ds-color-background-emphasis` |
| `--ds-color-border-primary` | `--ds-color-border-default`, `--ds-color-border-subtle`, `--ds-color-border-hover` (contrôles) |
| `--ds-color-brand` | `--ds-color-text-brand`, `--ds-color-text-link-hover`, `--ds-color-background-brand-strong`, `--ds-color-border-brand-strong`, `--ds-color-border-focus`, `--ds-color-action-primary-default`. Sélection en `--ds-color-background-success-strong` bordée de `--ds-color-text-success` |
| `--ds-color-primary` | `--ds-color-text-brand`, `--ds-color-text-link-hover`, `--ds-color-icon-brand`, `--ds-color-border-focus` |
| `--ds-color-primary-border` | `--ds-color-border-brand-subtle`, `--ds-color-border-brand-strong` |
| `--ds-color-primary-light` | `--ds-color-background-brand-surface` |
| `--ds-color-primary-light-hover` | `--ds-color-background-hover` |
| `--ds-color-text-secondary` (icône vide) | `--ds-color-icon-default` |
| Ombres du menu, du type et de la boîte de dialogue | `--ds-shadow-lg`, `--ds-shadow-xs`, `--ds-shadow-xl` |

- client-angular, `7ad1b840 feat(mss): appliquer la charte Weda au carnet et à l’annuaire — task-560`, poussé. Build weda2 et suite complète npm test verts après ajustement des états désactivés (12 cibles, dont 9 en cache Nx). Marqueur vert posé.
- Passe qualité §Q directe sur les deux fichiers (outil natif /simplify absent), aucune simplification supplémentaire. LF homogènes, aucun TypeScript de production. ESLint ciblé ignore les deux fichiers, Stylelint propre.
- DOD vérifiable à cette étape satisfaite, socle à jouer après revue anticipée. Étape suivante /review task-560 --code.

### Synchronisation 1 (2026-12-20, poste)

Demandée par l'humain (« finis le merge » du lot E029, avec synchronisation du lot restant) : la fusion simulée de la
branche dans l'intégration était en conflit après le merge de task-559.

- **client-angular**
  - tête avant fusion : `7ad1b840b35cb72a8f090b61e7be1f7ba0f37a1c` (branche locale alignée, 0 commit non poussé) ;
  - base avant fusion : `58f71ae373f5d4550f2b2bb7658834c27ff24bf6` ;
  - arrivés sur `origin/feature/nova-mss-weda-integration` : `0a787292` (task-550), `f15554ef` (task-551),
    `253f6f42` (task-557), `cf085f15` (task-559) ;
  - fusion : `2c554cef`, poussée.
  - Fichier en conflit : `front/libs/mss/src/design-tokens.spec.ts`, un bloc de la liste d'attente. Résolution
    mécanique (script de la forge, refus si un côté ajoute ou modifie une entrée) : intersection des deux côtés, soit
    les retraits de tous les lots gardés. Contre l'intégration, le fichier ne diffère que du retrait
    `features/contacts` de task-560.
  - Aucune autre modification de code.
  - Build weda2 vert (13 s). Suite complète verte : 13 389 tests (12 cibles Nx, 9 en cache), 1 min 11 s.
  - Vert marqué sur `2c554cef`.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `7ad1b840b35cb72a8f090b61e7be1f7ba0f37a1c`.
- Relecteur : reviewer indisponible (type Claude non exposé), repli indépendant general-purpose en lecture seule. Serena : indisponible (MCP absent), repli git grep.
- ✅ Contacts, 218 références définies et 55 tailles conformes. Sélection visible au survol, contrastes cohérents avec les mesures. Page entière à vérifier en recette.
- ✅ design-tokens.spec.ts, seule la tolérance de 72 usages disparaît. Contrôle vu rouge sur 58f71ae3 puis vert. Aucun blocage ni suggestion.
- Règles 1b et 1c sans objet, aucun endpoint ni parcours modifié. Socle à jouer. Contrats, avertissements préexistants de lecture tolérante (14 champs mobile, 13 Angular).

api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecteur : reviewer indisponible (type Claude non exposé), repli indépendant general-purpose. Serena : indisponible (MCP absent), repli git grep au premier passage. Aucun changement depuis 7ad1b840, arbre propre.
- Build + tests : vert de /develop réutilisé (7ad1b840). 8/8 critères vérifiés. Aucune reprise. Sonar sans objet. Règle 1b sans endpoint, aucun nouveau parcours. Périmètres et rapports des deux clients contrôlés, parité verte. Recette visuelle de la page entière au HAG.
- Avertissement de taille et dette lint hors diff consignés dans la PR. Aucun blocage.

api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

#### Amélioration continue

Le contrôle des jetons couvre désormais Contacts sans tolérance. Contraste du liseré de sélection consigné dans conventions/angular.md. Hors socle, quarantaine ancienne et divergences à revoir après intégration.

### Passage 3 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-20) — CHANGES REQUESTED

Fusion simulée en conflit après le merge de task-559 (`cf085f15`) ; l'humain a demandé la synchronisation du lot
restant sur le poste.

- **client-angular** : `front/libs/mss/src/design-tokens.spec.ts` (liste d'attente des jetons).

#### À corriger par la reprise

- S1 — synchroniser client-angular avec `origin/feature/nova-mss-weda-integration` en gardant les retraits de tous
  les lots ; build et suite complète rejoués.

#### Arbitrage humain

- Aucun nouveau.

### Passage 4 (revue de la synchronisation, 2026-12-20) — APPROVED

- **client-angular approved at** : `2c554cef` (la fusion). Relecteur : agent `reviewer`. Serena : non sollicité
  (table de chaînes et SCSS), repli git grep et recomptage par script.
- Seul conflit dans `design-tokens.spec.ts` : retraits des deux côtés gardés, aucune entrée revenue. Recompte sur
  l'arbre fusionné (633 jetons définis) : les 13 entrées restantes ont exactement leur plafond, contacts et audit à 0.
  Corps du test intact, aucun test supprimé. Seul fichier commun aux deux côtés : la spec ;
  `mss-contacts.component.scss` identique à la tête de task-560, sans `@use`, `::ng-deep` ni variable locale.
- S1 du passage 3 : corrigé. 4c : `contract_impact.py check` code 0.

#### Arbitrage humain

- Aucun nouveau.

### Passage 5 (validation finale après la synchronisation 1, 2026-12-20) — APPROVED

- Build + tests : vert de `/develop` réutilisé (`green.py check`, client-angular `2c554cef`). Diff postérieur à
  l'approbation : aucun. Intégration non bougée depuis la fusion. `## E2E log` vert, 4c code 0, DOD inchangée.
- PR client-angular 12702 mise à jour (`pr.sh create`, idempotent), note de synchronisation en tête.

#### Arbitrage humain

- Aucun nouveau.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, intersection des projets affectés et de `tag:scope:mss` (mss-lib, mss, mss-e2e). Repli task-367 avec nx run-many et ESLint JSON ciblé.
- Avant et après, deux erreurs import/no-duplicates préexistantes sur mss-mail.component.ts:84,86, vérifiées sur 58f71ae3, et 109 avertissements. Une erreur et 17 avertissements potentiellement corrigibles hors périmètre. Aucun changement après ESLint --fix sur le diff (deux fichiers ignorés). Stylelint propre.
- Builds affectés verts, weda2 en cache et mss rejoué. Avertissement de taille Contacts 22,86 ko pour 20 ko, seuil d’erreur inchangé de 40 ko. Tests avec couverture sans cache.

| Itération | Erreurs avant | Après | Avertissements avant / après | Build | Tests |
|---|---|---|---|---|---|
| 1/5 | 2 | 2 | 109 / 109 | 2 verts | 5 481 réussis (2 794 mss-lib, 2 686 weda2, 1 mss) |

- **Synchronisation 1 (2026-12-20, poste)** : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration
  --head=HEAD --parallel=3 --projects=tag:scope:mss` sur `2c554cef` : 4 cibles, 0 erreur (les deux
  `import/no-duplicates` résorbés par task-550). Aucune itération, aucun commit ; le vert de `/develop` tient.

## Lint mobile log

- skipped — aucun changement mobile.

## E2E log

### Synchronisation 1 (2026-12-20, poste)

| Voie | Jouée | Mode | Durée | Résultat | HEAD |
|---|---|---|---|---|---|
| mobile | réutilisée (même empreinte, vert de task-551 du jour) | — | — | socle vert | api-mail 0b49c09f, client-mobile develop (non touché) |
| angular | jouée | seule | 62 s | 2 verts, 0 flaky, 0 rouge | api-mail 0b49c09f, client-angular 2c554cef |

- Périmètre : `lane_cache.py run --since-base 0b49c09f` (aucun scénario apporté). `scope.txt` = `socle`, identique
  dans les deux `*-lane.json`. Porte `gate` : code 0. Démontage complet, aucun conteneur e2e résiduel.
- Journal de mesure : une ligne `gate` à 07:53:51 en code 1 vient d'un appel erroné de l'agent (`--catalog
  Api/Mail/e2e/scopes.yml`, fichier inexistant), sans rapport ; la porte réelle est la ligne suivante, code 0.

Socle + 0 scénarios créés + 0 apportés par la synchronisation

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Passage initial (forge-5)


Hors socle, E2E-COMPOSE-002 en quarantaine depuis 72 jours (task-350 archivée). Retrait réservé à l’humain. Six divergences mobiles de task-544 en done à retirer du catalogue après intégration (BIO-001, 003, 007, 011, DETAIL-006 et RING-002). Neuf autres hors socle, recherche, task-450 et task-451.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | Empreinte identique | Verte réutilisée de task-558, 19/12/2026 23 h 49 | 1 vert | 0 s |
| angular | client-angular 7ad1b840 | Verte, jouée seule | 2 verts | 151,57 s avant démontage |

- Angular, montage 94,12 s, application 0,13 s, suite 56,68 s, parité 0,62 s. Démontage backend 2,28 s selon son rapport. Avertissement d’arrêt forcé du lanceur après 3 min, processus déjà terminés (état Zs durant l’attente). Six ports libres, aucun conteneur e2e résiduel.
- Catalogue api-mail origin/develop 0b49c09f, mobile ad2d91ca. Périmètres socle concordants. Aucun flaky, rouge, saut, écart, quarantaine ou divergence dans le socle. Aucun parcours modifié sans scénario.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12702 (awaiting-human-merge)

## Merged

- Date : 2026-12-20, sur demande de l'humain (« finis le merge » du lot E029, attestation HAG), après la
  synchronisation 1.
- client-angular : PR 12702 complétée (squash) dans `feature/nova-mss-weda-integration` → `e1199e09`, label retiré,
  branche source supprimée sur TFS, branche locale supprimée. Fusion simulée sans conflit avant la complétion.
- Nuit e2e : nuit du 2026-12-20 verte. CI `develop` : sans objet. Staging : aucune.
