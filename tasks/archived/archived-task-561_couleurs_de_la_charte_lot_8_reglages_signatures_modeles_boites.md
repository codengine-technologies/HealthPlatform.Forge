# todo-task-561.md — Couleurs de la charte, lot 8 : réglages, signatures, modèles, boîtes — et fin de la liste d'attente

**Repos**: client-angular
**Couloir**: forge-1
**Dependencies**: task-550, task-551, task-557, task-558, task-559, task-560 (toutes mergées : cette task retire la liste d'attente, et sa légende de l'anneau suit la palette de task-551)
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

En tant que médecin qui règle sa messagerie dans weda2 (réglages, signatures, modèles, boîtes rattachées, envois en attente), je veux que ces pages aient les couleurs, les tailles de texte et les contours du reste de Weda. Et je veux qu'aucun écran futur ne puisse retomber dans la palette Tailwind.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/settings/mss-settings.component.scss` | 20 | 7 | 24 | 2 | 12 | oui |
  | `features/settings/ring-legend/ring-legend.component.scss` | 2 | 2 | 6 | — | 4 | oui |
  | `ui/mailbox-quota-widget/mailbox-quota-widget.component.scss` | 2 | 2 | 4 | — | 3 | oui |
  | `features/signatures/mss-signatures.component.scss` | 14 | 12 | — | — | 8 | oui |
  | `features/templates/mss-templates.component.scss` | 23 | 35 | — | — | 18 | oui |
  | `features/mailbox-management/mss-mailbox-management.component.scss` | 3 | — | — | — | 5 | oui |
  | `features/mailbox-select/mss-mailbox-select.component.scss` | — | — | — | — | 1 | non |
  | `ui/attach-confirmation/attach-confirmation.component.scss` | — | — | — | — | 1 | non |
  | `ui/attach-mailbox-form/attach-mailbox-form.component.scss` | — | — | — | — | 3 | non |
  | `features/pending-sends/mss-pending-sends.component.scss` | 3 | 5 | — | — | 7 | oui |
  | `ui/error-reference/error-reference.component.scss` | — | — | — | — | 2 | non |
  | **Total (11 fichiers)** | **67** | **63** | **34** | **2** | **64** | |

- `ring-legend` (Réglages) affiche l'anneau de signaux : il lit la palette `--mss-ring-*` posée par task-551, et ses propres couleurs en dur suivent cette même palette.
- Quatre fichiers n'ont que des tailles fixes et ne sont pas dans la liste d'attente : `mss-mailbox-select`, `attach-confirmation`, `attach-mailbox-form` et `error-reference`.
- Après cette task, la liste d'attente doit être vide : toutes les autres tasks de la série l'ont vidée.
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
   Après cette task, la liste est **vide** : `pendingMigration` et la tolérance du test sont retirés. Le test refuse
   alors tout `var(--ds-…)` non défini, sans exception, et l'entrée `jeton-ds-inexistant` de `conventions/angular.md`
   le dit. Si une ligne reste (fichier oublié par la série), elle est migrée ici, pas laissée.
   Une hexadécimale ou un `rgba()` en dur dans les `.scss` de `libs/mss/src` n'est plus tolérée : un second test le
   vérifie. L'iframe du document médical, seule exception de task-551, vit dans un `.ts` et reste hors de ce test.
7. **Hors périmètre** : la mise en page (rien ne bouge de place), les libellés, le clavier, et les fichiers des autres
   tasks de la série.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] `design-tokens.spec.ts` vert, avec les 7 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [x] Dans les 11 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [x] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [x] `pendingMigration` retiré de `design-tokens.spec.ts` ; le test refuse tout jeton inexistant de `libs/mss/src`
- [x] Second test : aucune hexadécimale ni `rgba()` en dur dans les `.scss` de `libs/mss/src` ; vu rouge avec une
      couleur ajoutée à un fichier
- [x] `conventions/angular.md`, entrée `jeton-ds-inexistant` : la liste d'attente n'existe plus, le test est strict
- [x] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis les pages Réglages, Signatures, Modèles, Gestion des boîtes et Envois en attente.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Réglages** : sections, interrupteurs, jauge de quota, légende de l'anneau (mêmes couleurs que l'anneau de la liste).
2. **Signatures et Modèles** : listes, éditeur, boutons : couleurs Weda.
3. **Boîtes** : sélection d'une boîte, rattachement (formulaire et confirmation), gestion des boîtes rattachées.
4. **Envois en attente** et référence d'erreur : mêmes couleurs que le reste de la page.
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
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> Pré-flight
> api-mail        basculé : fix/hpf-task-556-conversation-la-copie-recue-d-un-message (task-556 en done-) → develop @1f414286
> client-mobile   basculé : fix/hpf-task-556-conversation-la-copie-recue-d-un-message (task-556 en done-) → develop @6369af5b
> client-angular  basculé : fix/hpf-task-556-conversation-la-copie-recue-d-un-message (task-556 en done-) → feature/nova-mss-weda-integration @c36ec06e

- `client-angular` (pushed, TFS) : feat/hpf-task-561-couleurs-de-la-charte-lot-8-reglages — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-561 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 04 s | — | — | — | — |
| /develop | ok | 6 min 07 s | 1 (40 s) | 4 (3 min 07 s) | — | client-angular 1B/4T |
| /review-code | ok | 2 min 23 s | — | — | — | — |
| /lint-angular | ok | 5 min 01 s | 1 (30 s) | 1 (2 min 49 s) | — | 1 itération(s), client-angular 1B/1T |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile inchangé |
| /e2e | ok | 3 min 23 s | — | — | — | e2e ×2 (2 min 46 s), socle, deux voies jouées, parité verte |
| /review | ok | 44 s | — | — | — | — |
| /tech-writer | ok | 46 s | — | — | — | — |
| **Total cycle** | | **19 min 33 s** | **2 (1 min 10 s)** | **5 (5 min 57 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×8 (1 min 29 s)

## Develop log

- Serena : indisponible (MCP absent), repli git grep.
- frontend-design : appliqué (réglages et légende, signatures, modèles, boîtes, quota, envois et référence d’erreur).
- Conserver les gabarits et l’ordre visuel. Aligner les corps sur l’échelle Weda.
- Distinguer les états par les jetons sémantiques et reprendre les signaux de l’anneau.
- Contrôler les contrastes sur fonds clair, sélectionné et survolé.

### Preuves et choix de couleurs

- `npx vitest run --root libs/mss design-tokens.spec.ts` sur c36ec06e avec les tests stricts, 2 échecs. Les 7 exceptions masquaient 67 usages de 16 jetons absents (dont Réglages ligne 51). Le contrôle des SCSS a relevé 136 valeurs, replis inclus. Mutation dans error-reference ligne 36, `#aBcD` et `rgba(` tous deux signalés. Mutation retirée, puis 2 tests verts sur les styles migrés.
- Les 11 feuilles passent à l’échelle Weda (64 tailles fixes et 2 replis de 12 px). Les 13 px deviennent 14 px et les 11 px deviennent 12 px. Les pastilles reprennent les couleurs de mail-header et la légende utilise toujours mss-mail-ring.
- Contrastes calculés dans Chromium avec les couleurs Supernova compilées. Texte inversé de l’expéditeur 6,70:1, pastille de retard 19,39:1, badges 10,06:1, avertissement 13,73:1, erreur 10,53:1. Liseré sur vert de sélection 8,72:1, sur fond survolé 9,98:1. Piste de quota, normal 5,28:1, alerte 6,30:1, critique 4,07:1. Contour de pastille 3,22:1. Recette des pages complètes au HAG.

| Ancien jeton (préfixe --ds-color-) | Nouveau jeton selon le rôle (même préfixe sauf ombre) |
|---|---|
| accent-primary | text-link-hover, background-success-strong avec liseré text-success |
| accent-subtle | background-brand-subtle |
| background-selected | background-brand-surface |
| bg-secondary | background-muted, background-hover, background-brand-surface |
| bg-tertiary | background-muted |
| border-primary | border-subtle, border-hover |
| brand | border-brand-strong, border-focus, background-brand-strong, background-success-strong avec liseré text-success, --ds-shadow-focus-primary |
| brand-subtle | background-brand-surface, background-brand-subtle, --ds-shadow-focus-primary |
| danger, danger-700, text-danger | text-error |
| danger-50 | background-error-surface |
| success | text-success |
| success-light | background-success-subtle |
| surface-secondary | background-subtle |
| text | text-primary |

- client-angular, `9132da94 feat(mss): appliquer la charte Weda aux réglages et aux boîtes et contrôler les couleurs — task-561`, poussé. Aucun contrat, endpoint ni parcours modifié.
- Build weda2 vert sans cache. npm test vert sur 13 cibles, dont 9 en cache. ESLint ciblé sans diagnostic, les 12 fichiers sont ignorés (voir Lint log). Contrôles de fin de ligne LF sur les 12 fichiers, aucun TS de production modifié. Marqueur vert posé.
- Passe qualité /simplify réalisée par lecture du diff (outil natif absent). Aucun nettoyage supplémentaire, diagnostic commun aux deux tests et réutilisation des jetons Weda.
- 10 critères sur 11 vérifiés, socle e2e à jouer après la revue anticipée. Prévention dans conventions/angular.md, jeton-ds-inexistant.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **client-angular approved at** : `9132da94`. Relecteur indépendant `reviewer`. Serena : indisponible (session vide), repli git grep.
- ✅ Onze SCSS et design-tokens.spec.ts. Aucun bloquant sur les critères 5.1 à 5.6. Aucune modification de contrat, de parcours ni d’accès aux données. Règle 1b sans endpoint. Preuves rouges des deux contrôles statiques dans le Develop log.
- ⚠️ Le test de couleurs cible hex et rgba comme demandé. Les couleurs nommées, rgb et hsl restent hors contrôle. Vérifier en recette l’ombre intérieure de la jauge. Les primitifs de remplissage et text-link-hover pour les badges préservent les contrastes mesurés.
- Comparaisons de couleurs hors socle vérifiées dans les specs, la puce de retard de la liste attend déjà background-inverse.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- 11/11 critères vérifiés. Vert de /develop réutilisé (9132da94). Aucun changement depuis la revue indépendante sur les 12 fichiers. Arbre propre, branche à jour. 0 reprise.
- Contrôle des 381 références à 57 jetons définis dans les onze feuilles. Aucun repli, taille fixe, hexadécimal ou rgba. Sur fragments Chromium, les deux listes conservent le liseré et la barre verte au survol. Badges à 12 px.
- Tests avec couverture sans cache verts. Stylelint propre. Sonar sans objet, api-mail inchangé. Deux rapports socle exécutés, parité verte et catalogue inchangé. Recette des écrans complets réservée à l’humain.

api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

#### Amélioration continue

Les tests de design-tokens.spec.ts bloquent désormais tout nom de jeton absent et toute couleur hexadécimale ou rgba dans les SCSS. La convention jeton-ds-inexistant rappelle de mesurer séparément la piste et le texte du quota.

## Lint log

- Mode A. Base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss` par le repli task-367 (nx show projects puis run-many sur mss, mss-lib et mss-e2e). Build et test affected sans filtre.
- ESLint ignore la spec et les 11 SCSS, --fix borné au diff, aucun changement. Stylelint propre. 57 avertissements mss-lib et 52 mss-e2e hors diff. Aucun correctif manuel.
- Les deux builds passent, dont un en cache. Couverture sans cache, rapports JUnit sans échec, mss 1, mss-lib 2 806, weda2 2 686.

| Itération | Erreurs avant | Après | Avertissements avant / après | Build | Tests |
|---|---|---|---|---|---|
| 1/5 | 0 | 0 | 109 / 109 | 2 verts | 5 493 sans échec |

## Lint mobile log

- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | ✅ jouée en commun | 1 vert | 164,52 s |
| angular | client-angular | ✅ jouée en commun | 2 verts | 162,00 s |

- Montage commun 112,07 s, suites mobile 42,01 s et Angular 49,07 s, parité 0,52 s et 0,63 s. Démontage 2,00 s, ports libres et aucun conteneur de test résiduel.
- Catalogue api-mail 1f414286, mobile 6369af5b, Angular 9132da94. Aucun flaky, aucune quarantaine, aucune divergence ouverte sur ce périmètre. Aucun parcours modifié sans scénario.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12706 — `awaiting-human-merge`

## Merged

- **Date** : 2026-12-20, par `/merge task-561 --i-tested` (HAG : recette attestée par l'humain)
- **client-angular** : PR 12706 complétée (squash) dans `feature/nova-mss-weda-integration` → `5166a174` ; branche source `feat/hpf-task-561-couleurs-de-la-charte-lot-8-reglages` supprimée sur TFS par `pr.sh complete` (aucune branche locale sur le poste : task codée sur forge-1)
- **Nuit e2e** : nuit du 2026-12-20 verte (`nightly.py merge-check`)
- **CI develop** : sans objet (aucun dépôt GitHub dans la task)
- **Staging** : aucune (task lancée par `/pilote`, pas de run `/forge`)
