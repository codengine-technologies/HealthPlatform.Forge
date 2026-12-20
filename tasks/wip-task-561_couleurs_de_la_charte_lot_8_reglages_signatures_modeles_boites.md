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

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 7 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [ ] Dans les 11 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] `pendingMigration` retiré de `design-tokens.spec.ts` ; le test refuse tout jeton inexistant de `libs/mss/src`
- [ ] Second test : aucune hexadécimale ni `rgba()` en dur dans les `.scss` de `libs/mss/src` ; vu rouge avec une
      couleur ajoutée à un fichier
- [ ] `conventions/angular.md`, entrée `jeton-ds-inexistant` : la liste d'attente n'existe plus, le test est strict
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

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
