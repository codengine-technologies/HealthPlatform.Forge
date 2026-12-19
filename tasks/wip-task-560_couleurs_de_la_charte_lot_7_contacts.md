# todo-task-560.md — Couleurs de la charte, lot 7 : carnet de contacts et annuaire

**Repos**: client-angular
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

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 1 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [ ] Dans les 1 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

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
| /develop | ok | 6 min 34 s | 2 (1 min 33 s) | 6 (4 min 37 s) | — | client-angular 2B/6T |
| /review-code | ok | 1 min 31 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 5 min 13 s | 1 (28 s) | 1 (2 min 45 s) | — | 1 itération(s), client-angular 1B/1T, 2 erreurs et 109 avertissements hors diff, 5481 tests verts |
| /lint-mobile | skipped | 0.2 s | — | — | — | aucun changement mobile |
| **Total cycle** | | **14 min 29 s** | **3 (2 min 01 s)** | **7 (7 min 22 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×8 (1 min 43 s)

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

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, intersection des projets affectés et de `tag:scope:mss` (mss-lib, mss, mss-e2e). Repli task-367 avec nx run-many et ESLint JSON ciblé.
- Avant et après, deux erreurs import/no-duplicates préexistantes sur mss-mail.component.ts:84,86, vérifiées sur 58f71ae3, et 109 avertissements. Une erreur et 17 avertissements potentiellement corrigibles hors périmètre. Aucun changement après ESLint --fix sur le diff (deux fichiers ignorés). Stylelint propre.
- Builds affectés verts, weda2 en cache et mss rejoué. Avertissement de taille Contacts 22,86 ko pour 20 ko, seuil d’erreur inchangé de 40 ko. Tests avec couverture sans cache.

| Itération | Erreurs avant | Après | Avertissements avant / après | Build | Tests |
|---|---|---|---|---|---|
| 1/5 | 2 | 2 | 109 / 109 | 2 verts | 5 481 réussis (2 794 mss-lib, 2 686 weda2, 1 mss) |

## Lint mobile log

- skipped — aucun changement mobile.
