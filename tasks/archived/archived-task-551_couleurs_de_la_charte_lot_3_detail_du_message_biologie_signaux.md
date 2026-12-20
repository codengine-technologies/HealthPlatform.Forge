# todo-task-551.md — Couleurs de la charte, lot 3 : détail du message, biologie et signaux

**Repos**: client-angular
**Reprises**: 1
**Synchronisations**: 1
**Couloir**: forge-3
**Dependencies**: task-549 (mergée : elle pose le test « jetons définis », sa liste d'attente et les fonds de ligne Weda)
**Epic**: E029

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot A, partie 3),
> validée par l'humain le même jour. Partie 1 : task-549 (liste, dossiers, ossature). Partie 2 : task-550 (rédaction,
> conversation, assistant, fenêtres). Rédigée le 2026-12-19 à la demande de l'humain, pendant la recette de task-549.
> task-542, qui corrigeait `mail-tag` et `mail-folder-item`, est mergée : plus rien ne retient ces deux fichiers.
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une taille de texte hors de l'échelle Weda s'arrondit vers le haut (13 px → 14 px, 11 px → 12 px).
> - 2026-12-19 (recette de task-549) : la barre de gauche d'une ligne sélectionnée est verte
>   (`--ds-color-background-success-strong`), non lue comprise ; le non-lu reste bleu Weda.
> - **2026-12-19 (rédaction de cette task) : l'anneau de signaux prend les primitifs Weda lisibles** (règle 6).
>
> **Ordre** (décision humaine du 2026-12-19) : task-550, task-551, task-557, task-558, task-559 et task-560 partent
> **en parallèle** ; aucun fichier de code n'est partagé entre elles. Seul partage : la liste `pendingMigration` de
> `libs/mss/src/design-tokens.spec.ts`, dont chacune retire ses lignes. Après chaque merge, les branches restantes y
> sont en conflit : la résolution garde les retraits des deux côtés (synchronisation, `**Synchronisations**`).
> task-561 part seule, après le merge des six autres : elle retire la liste d'attente.

## Objectif

En tant que médecin qui lit un message, ses pièces jointes et sa biologie dans weda2, je veux retrouver les couleurs,
les tailles de texte et les contours du reste de Weda, **sans perdre aucun signal** : une anomalie biologique, une
valeur critique, une étiquette ou un dossier doivent rester aussi visibles qu'aujourd'hui.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `a4225678`)

- **Les 15 fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes |
  |---|---|---|---|---|---|
  | `features/mail/components/mail-detail/mail-detail.component.scss` | 38 | 27 | 54 | 14 | 29 |
  | `features/mail/components/mail-body/mail-body.component.scss` | 17 | 3 | 19 | 6 | 12 |
  | `features/mail/components/mail-attachment/mail-attachment.component.scss` | 22 | 4 | — | — | 4 |
  | `features/mail/components/mail-read-only-view/mail-read-only-view.component.scss` | 1 | 5 | 1 | 3 | 4 |
  | `features/mail/components/medical-html-frame/medical-html-frame.component.ts` | 2 | 1 | 16 | — | 3 |
  | `features/mail/components/mail-summary/mail-summary.component.scss` | 10 | 3 | — | — | 9 |
  | `ui/mail-summary/mail-summary.component.scss` | 19 | 4 | 1 | 1 | 13 |
  | `features/mail/components/mail-side-panel/mail-side-panel.component.scss` | 7 | 9 | 9 | 1 | 2 |
  | `features/mail/components/weda-patient-panel/weda-patient-panel.component.scss` | — | 16 | 15 | — | — |
  | `features/mail/components/biology-ack-panel/biology-ack-panel.component.scss` | 2 | 11 | 21 | — | 1 |
  | `features/mail/components/biology-ack-confirm-dialog/biology-ack-confirm-dialog.component.scss` | 21 | 10 | — | 1 | — |
  | `features/mail/components/mail-tag/mail-tag.component.scss` | 10 | 3 | 2 | 1 | 4 |
  | `features/mail/components/mail-folder-item/mail-folder-item.component.scss` | 18 | 5 | — | 1 | 4 |
  | `features/mail/components/mail-ring-panel/mail-ring-panel.component.scss` | 3 | 4 | 9 | — | 5 |
  | `ui/mail-ring/mail-ring.component.scss` | — | 1 | 26 | — | 2 |
  | **Total** | **170** | **106** | **173** | **28** | **92** |

- **Le document médical est dans une iframe isolée** (`medical-html-frame`, task-368) : bac à sable sans script et
  d'origine opaque. Elle ne voit pas les variables CSS de weda2. Le composant lui injecte donc sa propre palette
  (`--mss-text-color: #1f2937`, `--mss-primary-color: #1d4ed8`…) en valeurs littérales, et c'est voulu.
- **L'anneau de signaux** (`ui/mail-ring`, aussi affiché dans la légende des Réglages) a sa palette locale
  `--mss-ring-*`, en dur, avec une table de contraste calculée sur les **anciens** fonds de ligne (`#f3f4f6`,
  `#e3f2f8`, `#f0f8fb`). task-549 a changé ces fonds : blanc, survol `--ds-color-background-hover` (`#e4e4e6`),
  sélection `--ds-color-background-brand-subtle` (`#cdd1fd`), non lu `--ds-color-background-brand-surface`
  (`#f7f7ff`). La table ne dit plus vrai.
- **Contraste des jetons Weda sur ces quatre fonds** (calculé le 2026-12-19 ; seuil 3:1 pour un trait de l'anneau,
  4,5:1 pour un texte) :

  | Signal | Nuance Weda | Blanc / survol / sélection / non lu |
  |---|---|---|
  | Anomalie (ambre) | `--ds-color-icon-warning` (warning-600 `#f5a92e`) | 1,98 / 1,56 / 1,33 / 1,86 — invisible |
  | | warning-700 `#b07921` | 3,75 / 2,95 / 2,52 / 3,52 |
  | | warning-800 `#6c4a14` | 7,99 / 6,30 / 5,38 / 7,50 |
  | Critique (rouge) | `--ds-color-icon-error` (error-600 `#f5372e`) | 3,84 / 3,02 / 2,58 / 3,60 |
  | | error-700 `#d52119` | 5,17 / 4,07 / 3,48 / 4,85 |
  | Neutre, étapes restantes | `--ds-color-icon-subtle` (neutral-400 `#8e8f97`) | 3,22 / 2,53 / 2,17 / 3,02 |
  | | neutral-500 `#424242` | 10,05 / 7,91 / 6,76 / 9,43 |

  Les jetons sémantiques d'état de Weda, appliqués tels quels, rendraient l'anomalie biologique invisible.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle. La table « ancien → nouveau » est
   écrite dans le `## Develop log`, en reprenant celle de task-549 quand le même jeton y a déjà été remplacé.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`. **Deux exceptions nommées**, et elles seules :
   - **l'iframe du document médical** garde des valeurs littérales, puisqu'elle ne voit pas les variables de weda2.
     Ces valeurs deviennent celles de Weda (texte, surface, bordure, lien en bleu Weda `#303ef5`), chacune suivie en
     commentaire du jeton qu'elle recopie. Les deux jetons inexistants hors de l'iframe deviennent des jetons
     existants ;
   - **l'anneau de signaux** suit la règle 6.
4. **Tailles de texte sur l'échelle Weda** : chaque taille fixe (px ou `rem`, à 16 px le `rem`) devient un jeton
   `--ds-font-size-*`. Une taille hors échelle prend la valeur la plus proche ; à égale distance, la plus grande
   (décision humaine du 2026-12-18) : **13 px → 14 px, 11 px → 12 px, 15 px → 16 px**. La taille du texte du document
   médical dans l'iframe ne change pas.
5. **Aucun signal ne s'affaiblit** : un texte sur fond coloré (étiquette, compteur de dossier, pastille de biologie,
   bandeau d'acquittement) garde un contraste d'au moins 4,5:1. Une valeur anormale et une valeur critique restent
   distinctes l'une de l'autre et de la valeur normale, dans le panneau de biologie comme dans la fenêtre de
   confirmation. Les étiquettes gardent chacune leur couleur choisie par le médecin.
6. **L'anneau prend les primitifs Weda lisibles** (décision humaine du 2026-12-19) :
   - chaque signal prend, dans sa famille Weda, la nuance **la plus claire qui tient 3:1** sur les quatre fonds de
     ligne (4,5:1 pour les initiales). Calcul du 2026-12-19 : valeur critique `--ds-color-error-700`, anomalie
     `--ds-color-warning-800` (l'ambre devient un brun foncé), neutre et étapes restantes `--ds-color-neutral-500`,
     initiales `--ds-color-neutral-500` ou plus foncé ; le repère « à moi » passe au bleu Weda ;
   - quand deux signaux tombent sur la même nuance (neutre et étapes restantes), leur forme les distingue déjà
     (cercle fermé, pointillé) et doit rester ;
   - la palette reste déclarée une seule fois, en tête de `mail-ring.component.scss` (`--mss-ring-*: var(--ds-…)`),
     et la table de contraste en commentaire est **recalculée** sur les fonds de task-549 ;
   - `mail-ring-panel` et la légende des Réglages lisent cette même palette.
7. **La liste d'attente se vide** : les lignes des 15 fichiers sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
8. **Hors périmètre** :
   - la mise en page (rien ne bouge de place), les libellés et le clavier ;
   - la liste, les dossiers, la recherche, l'ossature (task-549) ; la rédaction, la conversation, l'assistant et les
     fenêtres (task-550) ;
   - les pages hors `/mail` encore dans la liste d'attente (audit, contacts, tableau de bord, patient, réglages,
     signatures, modèles, envois en attente, gestion des boîtes), `ui/biology` et `ui/biology-value` (fiche patient,
     tableau de bord) : aucune task à ce jour.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 15 lignes du lot retirées de `pendingMigration` ; vu rouge sur un fichier
      du lot avant migration
- [ ] Dans les 15 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 taille de police fixe, 0 hexadécimale ni `rgba()` en dur hors des deux exceptions de la règle 3
- [ ] Test de l'anneau : chaque couleur de `--mss-ring-*` est un `var(--ds-…)` défini, et un test vérifie le contraste
      de chaque signal sur les quatre fonds de ligne (3:1, initiales 4,5:1), vu rouge avec la nuance sémantique
      `--ds-color-icon-warning`
- [ ] Table « ancien jeton → nouveau jeton » et table de contraste recalculée de l'anneau dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est
      trouvé ; ligne nouvelle sur le contraste des jetons d'état Weda (warning-600 et error-600 sous 3:1 sur les fonds
      de ligne)
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Données : un message avec une biologie qui porte une anomalie et une valeur critique, un compte rendu CDA, une pièce
  jointe, une étiquette de couleur et un dossier personnel.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Détail du message** : en-tête, corps, pièces jointes, résumé et panneau patient sont aux couleurs Weda. Les
   textes de 13 px passent à 14 px.
2. **Document médical** : le compte rendu CDA s'affiche dans ses couleurs, liens en bleu Weda, taille de texte
   inchangée.
3. **Biologie** : l'anomalie et la valeur critique restent nettement distinctes, dans le panneau et dans la fenêtre
   d'acquittement.
4. **Anneau** : sur une ligne blanche, survolée, sélectionnée et non lue, chaque trait de l'anneau reste visible.
   L'anomalie est désormais brun foncé, la valeur critique rouge Weda. La légende des Réglages montre les mêmes
   couleurs.
5. **Étiquettes et dossiers** : chaque étiquette garde sa couleur, son texte reste lisible ; les compteurs des dossiers
   aussi.
6. Comparer avec les captures d'avant : rien n'a bougé de place.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — couleurs de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau.
- **Interop CI-SIS** : le rendu du CDA (`interop-cda`, XSLT) n'est pas touché ; seule la palette injectée dans l'iframe
  change. Aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun. La signalisation des anomalies biologiques (HPRIM, CDA) reste portée par les mêmes
  données ; seule sa couleur change, à visibilité au moins égale (règles 5 et 6).
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> **Pré-flight** client-angular  basculé : feat/hpf-task-549-couleurs-de-la-charte-liste-dossiers (task-549 en done-) → feature/nova-mss-weda-integration @58f71ae3

- `client-angular` (pushed, TFS) : feat/hpf-task-551-couleurs-de-la-charte-lot-3-detail-du — depuis feature/nova-mss-weda-integration
- forge NON MIS À JOUR au premier pull (journal de démarrage local). Synchronisation effectuée par lane.sh sync avant réservation. Dépendance task-549 archivée et intégrée.

## Timings

*(généré par `tools/timing/report.sh --task task-551 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 56 s | — | — | — | — |
| /develop | ok | 3 min 29 s | 5 (3 min 05 s) | 18 (11 min 46 s) | — | client-angular 5B/18T |
| /review-code | ok | 2 min 42 s | — | — | — | — |
| /sonar | skipped | 0.5 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 52 s | 1 (28 s) | 1 (2 min 37 s) | — | client-angular 1B/1T |
| /lint-mobile | skipped | 0.9 s | — | — | — | synchronisation 1 — client-mobile non touché |
| /e2e | ok | 2 min 35 s | — | — | — | e2e ×4 (4 min 59 s) |
| /review | ok | 34 s | — | — | — | — |
| /tech-writer | ok | 24 s | — | — | — | E029 : task-550 livrée, synchronisation 1 de task-551 |
| **Total cycle** | | **12 min 38 s** | **6 (3 min 33 s)** | **19 (14 min 24 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×15 (3 min 05 s)

## Develop log

- frontend-design : appliqué (détail, document isolé, biologie, étiquettes, dossiers et anneau).
- Reprendre les surfaces, contours, ombres et corps Weda sans déplacer les contrôles ni changer les libellés.
- Distinguer les niveaux biologiques par les familles alerte et erreur. Vérifier les traits et initiales sur les quatre fonds.
- Conserver les couleurs personnalisées et le bac à sable du document, dont la palette reste autonome.
- Serena : indisponible (MCP absent), repli git grep.
- Seul client-angular change, sans DTO, interop, endpoint ni parcours nouveau. Le test design-tokens a rendu 170 usages inconnus de 28 noms avant migration. Sur 15 fichiers, 13 lignes existaient dans pendingMigration. Les deux autres (weda-patient-panel et ui/mail-ring) étaient déjà contrôlés sans tolérance. Les 13 lignes sont retirées sans ajout ni hausse de plafond.
- Test mail-ring-contrast rouge sur les anciennes valeurs littérales puis sur la mutation --ds-color-icon-warning (1,9817 sur blanc, minimum 3). Les rapports utilisent les valeurs Sass compilées. Les segments sont opaques pour garantir le seuil et les formes restent inchangées. Le panneau prend le même neutre que l’anneau, la légende affiche directement le composant.
- Le test de mail-tag a reçu deux couleurs vides avant le nouveau lien de style. Une ligne de gabarit fournit la couleur choisie à la feuille pour adapter l’encre sur les tons clairs et foncés. Même fond personnalisé et mêmes commandes. Le document isolé garde son corps de 14 px.
- Vitest ciblé après migration, 38 tests verts dans quatre fichiers, avant ajout du contrôle de la couleur du panneau.

### Correspondances par rôle

| Ancien jeton | Remplacement selon le rôle |
|---|---|
| `--ds-color-background` | `--ds-color-background-surface` |
| `--ds-color-background-info-strong` | `--ds-color-background-info-subtle` |
| `--ds-color-background-warning-strong` | `--ds-color-background-error-subtle` |
| `--ds-color-bg` | `--ds-color-background-surface` |
| `--ds-color-bg-hover` | `--ds-color-background-hover` |
| `--ds-color-bg-hover-strong` | `--ds-color-background-hover` |
| `--ds-color-bg-info` | `--ds-color-background-info-surface` |
| `--ds-color-bg-muted` | `--ds-color-background-muted` |
| `--ds-color-bg-secondary` | `--ds-color-background-subtle` |
| `--ds-color-bg-subtle` | `--ds-color-background-subtle` |
| `--ds-color-bg-tertiary` | `--ds-color-background-hover` |
| `--ds-color-border` | `--ds-color-border-default`, `--ds-color-border-subtle`, `--ds-color-text-tertiary` |
| `--ds-color-brand` | `--ds-color-background-brand-strong`, `--ds-color-border-brand-strong`, `--ds-color-border-focus`, `--ds-color-text-brand` |
| `--ds-color-danger` | `--ds-color-text-error` |
| `--ds-color-danger-light` | `--ds-color-background-error-subtle` |
| `--ds-color-error` | `--ds-color-text-error` |
| `--ds-color-on-primary` | `--ds-color-text-inverse` |
| `--ds-color-primary` | `--ds-color-background-brand-strong`, `--ds-color-border-brand-strong`, `--ds-color-border-focus`, `--ds-color-icon-brand`, `--ds-color-text-brand` |
| `--ds-color-primary-contrast` | `--ds-color-text-link-hover` |
| `--ds-color-primary-light` | `--ds-color-background-brand-surface` |
| `--ds-color-primary-soft` | `--ds-color-background-brand-subtle` |
| `--ds-color-purple-500` | `--ds-color-text-info` |
| `--ds-color-surface` | `--ds-color-background-surface` |
| `--ds-color-text` | `--ds-color-text-primary` |
| `--ds-color-warning` | `--ds-color-border-warning-strong`, `--ds-color-text-warning` |
| `--ds-color-warning-soft` | `--ds-color-background-warning-subtle` |
| `--ds-space-md` | `--ds-gap-regular`, `--ds-padding-medium`, `--ds-padding-regular` |
| `--ds-space-sm` | `--ds-gap-small`, `--ds-padding-small` |
| `--ds-space-xs` | `--ds-gap-tiny`, `--ds-margin-tiny` |
| `--ds-text-body-sm-size` | `--ds-font-size-sm` |

### Contrastes de l’anneau

| Signal | Jeton Weda | Blanc | Survol | Sélection | Non lu |
|---|---|---:|---:|---:|---:|
| Neutre, étapes restantes, initiales | neutral-500 | 10,05 | 7,91 | 6,76 | 9,43 |
| Anomalie | warning-800 | 7,99 | 6,30 | 5,38 | 7,50 |
| Critique | error-700 | 5,17 | 4,07 | 3,48 | 4,85 |
| À moi, texte blanc à 4,93 | primary-400 | 4,93 | 3,88 | 3,32 | 4,63 |
| Neutre et étapes renforcés | neutral-700 | 14,74 | 11,61 | 9,92 | 13,83 |
| Anomalie renforcée | warning-900 | 14,05 | 11,07 | 9,46 | 13,19 |
| Critique renforcée | error-800 | 7,46 | 5,87 | 5,02 | 7,00 |
| Initiales renforcées | neutral-900 | 19,30 | 15,20 | 12,99 | 18,11 |

### Validation locale

- Commits poussés sur client-angular, 054ed307 feat(mss) charte et contrastes, cf8022f5 refactor(mss) passe qualité.
- Passe qualité §Q effectuée directement (outil Claude /simplify absent). Retrait de --duplicate-accent sans lecteur et de trois caractères de remplacement qui empêchaient Sass de lire mail-detail directement. Build weda2 et suite complète verts avant et après. 13 386 tests réussis, dont 2 798 mss-lib et 2 686 weda2 rejoués, 9 cibles Nx sur 12 en cache. Vert marqué sur cf8022f5.
- Chromium 149 avec feuilles Sass compilées sur éléments isolés, 35 paires dont 8 étiquettes, compteurs, états biologiques et bandeaux. Minimum 4,61:1. Rejoué après nettoyage en lecture directe Sass. Recette des écrans entiers réservée au HAG.
- Contrôle des 15 fichiers hors document isolé, zéro jeton absent, repli, taille fixe et couleur littérale. ESLint ciblé sans erreur (18 fichiers ignorés, deux avertissements JSDoc existants). Stylelint sans erreur, 13 avertissements historiques. Fins de ligne et contrôles mécaniques TS sans anomalie.
- Prévention dans conventions/angular.md, jeton-ds-inexistant, +1 et seuils des traits sur la sélection. 8 critères sur 9 vérifiés, socle à jouer après approbation.

### Reprise 1 après /review

- B1. Titre de confirmation en alerte ou erreur selon hasCriticalValues(). Test du composant depuis le clic dans le panneau, accent du titre vide avant correction pour les deux gravités. Le libellé reste inchangé.
- B2. Le sélecteur de suivi écrasait la gravité avec text-tertiary dans les deux cas. Test rouge sur cette valeur avec BeforeTrackingStart puis vert en conservant la mention neutre. Prévention ajoutée dans drapeaux-serveur-combinables.
- S1. Les puces ne suivaient pas le contraste renforcé. Tests rouges sur la palette absente du panneau et la classe absente après activation. Les deux modes partagent désormais les déclarations Sass de la couleur des étapes. La légende réutilise toujours le composant d’anneau.
- 41 tests ciblés verts. Vérification Chromium sur 39 variantes, minimum 4,61:1, dont la concordance du titre et des puces des comptes rendus antérieurs au suivi. Aucun nouveau parcours ni libellé. Serena : indisponible (MCP absent), repli git grep.
- Commits poussés 629a7494 (corrections de gravité et contraste) et 91bdb0c0 (passe qualité §Q sur deux feuilles pour regrouper les déclarations, Stylelint propre sur la reprise). ESLint ciblé sans erreur, 10 fichiers hors configuration. Contrôles TS et fins de ligne propres. Build weda2 et suite complète verts avant et après §Q. 13 389 tests verts dont 2 801 mss-lib et 2 686 weda2, 9 cibles Nx sur 12 en cache. Vert marqué sur 91bdb0c0.
- Relecture des appels et des états cumulés, aucune modification de logique, de commande, de parcours ni de contrat. La préférence existante pilote la couleur des puces. Les contrôles statiques des quinze fichiers restent verts.

### Synchronisation 1 (2026-12-20, poste)

Demandée par l'humain après l'arrêt de `/merge task-551` (PR 12701 en conflit depuis le merge de task-550).

- **client-angular**
  - tête avant fusion : `91bdb0c0d3649534f4a4362619b0868e50473dc3` (`origin/feat/hpf-task-551-…`, branche locale
    alignée, 0 commit non poussé) ;
  - base avant fusion : `58f71ae373f5d4550f2b2bb7658834c27ff24bf6` ;
  - arrivé sur `origin/feature/nova-mss-weda-integration` : `0a787292` (task-550) ;
  - fusion : `402e0e48` (`git merge --no-ff origin/feature/nova-mss-weda-integration`), poussée.
  - Fichier en conflit : `front/libs/mss/src/design-tokens.spec.ts`, deux blocs de la liste d'attente du test
    « Jetons définis du design system ». Vue diff3 : la base portait l'union des deux lots ; task-551 avait retiré les
    entrées de son lot (biology-ack-*, mail-attachment, mail-body, mail-detail, mail-folder-item, mail-read-only-view,
    mail-ring-panel, mail-side-panel, mail-summary, mail-tag, medical-html-frame, ui/mail-summary), task-550 celles du
    sien (ai-chat-panel, duplicate-cleanup-dialog, mail-assignee-picker, mail-compose ×2, mail-list,
    manual-attachment-panel, patient-attachment-dialog, mail-pending-delete, mail-state, ui/html-editor). Aucune entrée
    commune aux deux côtés : résolution = les deux retraits gardés, les deux blocs vidés. Contre la branche
    d'intégration, le fichier ne diffère plus que des retraits de task-551.
  - Aucune autre modification de code.
  - Build weda2 vert (28 s). Suite complète verte : 13 389 tests (12 cibles Nx, 9 en cache sur entrées inchangées,
    `mss-lib` rejouée : 2 801 tests, 227 fichiers, dont le test « jetons définis »), 1 min 13 s.
  - Vert marqué sur `402e0e48`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (type Claude absent), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- client-angular cf8022f5. Règle 1b sans endpoint. Aucun parcours modifié. Contrats ci-dessous avec lectures tolérantes préexistantes sur les clients.
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact
- Anneau, légende, étiquettes, dossier, détail, résumé, corps, volet patient, pièces jointes et document isolé relus. Preuves rouges des jetons, du contraste et des étiquettes confirmées.

#### À corriger par la reprise

- B1. biology-ack-confirm-dialog.component.scss:34, anomalie simple affichée en rouge. Distinguer le titre selon la présence de valeurs critiques.
- B2. biology-ack-panel.component.scss:34, le suivi écrase la gravité. Garder la mention neutre et distinguer les puces avant le suivi.
- S1. mail-ring-panel.component.scss:62,74, aligner les puces sur la même palette en contraste renforcé et contrôler les sélecteurs.

#### Arbitrage humain

- Aucun bloquant. Le titre préexistant mentionne une valeur critique même en cas d’anomalie simple. Libellés hors périmètre, prévoir une correction séparée.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at 91bdb0c0d3649534f4a4362619b0868e50473dc3. Relecteur : reviewer indisponible (type Claude absent), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Diff de reprise relu en premier, dix fichiers, aucune régression ni récidive. B1 et B2 corrigés et prouvés rouges sur le titre sans accent et la gravité grise avant suivi (biology-ack-panel.component.spec.ts). S1 corrigé et prouvé rouge sur la palette et la classe absentes (mail-ring-contrast.spec.ts et mail-ring-panel.aging.spec.ts).
- Règle 1b sans endpoint. Aucun parcours modifié, socle à jouer. Mention existante du titre à signaler au HAG.
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact

### Passage 3 (validation finale) — APPROVED

- client-angular approved at 91bdb0c0d3649534f4a4362619b0868e50473dc3. Relecteur : reviewer indisponible (type Claude absent), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Aucun changement depuis le passage 2, branche à jour sur la base 58f71ae3. Aucun bloquant. Build + tests : vert de /develop réutilisé (91bdb0c0), 13 389 tests. Les 5 488 tests affectés ont aussi réussi sans cache lors du lint. Deux erreurs existantes de l’ossature hors lot.
- 9 critères sur 9 validés. Audit rejoué sur les 15 fichiers sans exception résiduelle, preuves rouges des jetons et de l’anneau, tables de correspondances et contrastes, prévention et frontend-design vérifiés. Règle 1b sans endpoint. Catalogue inchangé, rapports mobile et Angular exécutés vérifiés, parité verte et aucun nouveau parcours.
- Recette visuelle et libellé de confirmation réservés au HAG. La quarantaine de 72 jours hors socle est signalée dans la PR. Leçon consignée dans conventions/angular.md sur les contrastes réels et sur les états combinés.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 4 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-20) — CHANGES REQUESTED

`/merge task-551 --i-tested` s'est arrêté (`questions/merge-task-551.md`) : Azure DevOps a refusé la complétion de la
PR 12701 (`mergeStatus=conflicts`) depuis le merge de task-550 (`0a787292`). L'humain a choisi le 2026-12-20 de lancer
la synchronisation sur le poste, par `/develop task-551 --synchro`.

- **client-angular** : fichier en conflit, `front/libs/mss/src/design-tokens.spec.ts` (deux blocs de la liste
  d'attente du test « Jetons définis du design system »). task-550 a retiré de la liste les fichiers de son lot
  (rédaction, conversation, assistant, fenêtres, `ui/html-editor`) ; task-551 a retiré ceux du sien (détail du message,
  biologie, signaux, `ui/mail-summary`).

#### À corriger par la reprise

- S1 — synchroniser client-angular avec `origin/feature/nova-mss-weda-integration` (`git merge`, règle 4). La
  résolution garde les retraits des deux tasks : aucune des entrées retirées par l'une ou l'autre ne revient dans la
  liste d'attente. Build et suite complète rejoués.

#### Arbitrage humain

- Aucun nouveau.

### Passage 5 (revue de la synchronisation, 2026-12-20) — APPROVED

- **client-angular approved at** : `402e0e48` (la fusion). Relecteur : agent `reviewer`. Serena : non utilisé (la
  résolution ne change aucun symbole TS : variables CSS et chemins d'un spec), repli git grep et recomptage par script
  en lecture seule.
- `git show --remerge-diff 402e0e48` : seul `design-tokens.spec.ts`, les deux blocs vidés. Base 55 entrées, task-551
  en retire 13, task-550 en retire 11, aucune en commun ; fusion 31 = 55 − 24, aucune entrée retirée revenue. Recompte
  du test sur l'arbre fusionné (633 jetons `--ds-*` définis) : 0 jeton inconnu dans les 24 fichiers retirés, aucun
  fichier non listé en défaut, aucune entrée dépassée. Corps du test identique à la base et aux deux parents.
- Fichiers fusionnés automatiquement : aucun commun aux deux lots hors ce spec ; aucune variable CSS retirée par
  task-551 lue par un fichier de task-550, aucun `@use` croisé. task-550 résorbe au passage les deux
  `import/no-duplicates` de `mss-mail.component.ts` notés au `## Lint log`.
- S1 du passage 4 : corrigé.
- 4c : `contract_impact.py check` code 0 — api-mcp, client-mobile, client-angular : aucun impact (avertissements de
  lecture tolérante habituels).
- ⚠️ Non bloquant, antérieur aux deux tasks : `'ui/biology/biology.component.scss': 31` alors que le fichier n'a plus
  que 29 jetons inconnus ; la comparaison `<=` laisserait passer deux usages de plus. À ramener à 29 par le lot qui
  migrera `ui/biology`, ou faire échouer le test sur une entrée qui surestime la dette (prévention proposée à l'humain).

#### Arbitrage humain

- Aucun nouveau.

### Passage 6 (validation finale après la synchronisation 1, 2026-12-20) — APPROVED

- Build + tests : vert de `/develop` réutilisé (`green.py check` 0, client-angular `402e0e48`).
- Diff postérieur à l'approbation : aucun (HEAD = `402e0e48` = `approved at` du passage 5). `/sonar` sans objet
  (api-mail non touché), `/lint-angular` 0 erreur, sans commit.
- Étape 8 : `origin/feature/nova-mss-weda-integration` n'a pas bougé depuis la fusion (0 commit en retard).
- 4b : `## E2E log` vert, socle sur les deux voies, rapports exécutés, parité verte ; aucun scénario créé ni apporté.
- 4c : `contract_impact.py check` code 0, aucun impact sur les trois consommateurs.
- DOD : inchangée depuis le passage 3 (9 critères sur 9) ; la fusion n'ajoute que le code de task-550, validé dans
  son propre cycle.
- PR client-angular 12701 mise à jour (`pr.sh create`, idempotent), note de synchronisation en tête ;
  `mergeStatus=succeeded`, label `awaiting-human-merge`.

#### Arbitrage humain

- Aucun nouveau. Recette visuelle et libellé de confirmation toujours réservés au HAG (passage 3).

## Sonar log

- skipped — api-mail non touché. Aucun scan requis.

## Lint log

- Mode affected, base origin/feature/nova-mss-weda-integration, filtre tag:scope:mss. Repli task-367 avec nx run-many sur l’intersection mss-lib, mss-e2e et mss car nx affected ignore le filtre de projets. Compilation et tests sans filtre de module, couverture JUnit sans cache Nx.
- Baseline et résultat final du module, 2 erreurs et 109 avertissements. Une itération sur cinq, arrêt sans progression.
- Pour préserver src/core gelé et les écrans hors lot, ESLint --fix limité aux 24 fichiers de la branche après contrôle des chemins. Aucun changement. Zéro erreur sur le lot, deux avertissements jsdoc/require-example existants dans medical-html-frame et 23 avis de fichiers hors configuration. Stylelint séparé dans le journal de développement.

| Itération | Erreurs avant | Erreurs après | Δ | Avertissements avant | Avertissements après | Build | Tests |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | 109 | 109 | ✓ | 5 488 verts |

- Dette résiduelle transmise à /review, deux import/no-duplicates aux lignes 84 et 86 de mss-mail.component.ts, fichier de l’ossature identique à la base, hors lot.
- **Synchronisation 1 (2026-12-20, poste)** : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration
  --head=HEAD --parallel=3 --projects=tag:scope:mss` sur la fusion `402e0e48` : 4 cibles, 0 erreur (les deux
  `import/no-duplicates` de `mss-mail.component.ts` sont résorbés par task-550, arrivée par la fusion). Aucune
  itération, aucun commit. Arbre inchangé : le vert de `/develop` sur `402e0e48` tient (`green.py check` 0), build et
  tests non rejoués.

## Lint mobile log

- skipped — no mobile change

## E2E log

### Synchronisation 1 (2026-12-20, poste)

| Voie | Jouée | Mode | Durée | Résultat | HEAD |
|---|---|---|---|---|---|
| mobile | jouée | both (montage commun) | 117 s | 1 vert, 0 flaky, 0 rouge | api-mail 0b49c09f (develop), client-mobile develop (non touché) |
| angular | jouée | both (montage commun) | 105 s | socle vert, 0 flaky, 0 rouge | api-mail 0b49c09f, client-angular 402e0e48 |

- Périmètre : `lane_cache.py run --since-base 0b49c09f` (catalogue d'api-mail du dernier vert, identique à
  `origin/develop` : la synchronisation n'apporte aucun scénario). `scope.txt` = `socle`, identique dans les deux
  `*-lane.json`. Porte `gate` : code 0. Démontage complet, aucun conteneur e2e résiduel, ports libres.

Socle + 0 scénarios créés + 0 apportés par la synchronisation

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage initial (forge-3)

Hors socle, E2E-COMPOSE-002 en quarantaine depuis 72 jours, task-350 archivée. Retrait à décider par l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | Angular modifié | jouée avec Angular | 1 vert | 181 s |
| angular | client-angular modifié | jouée avec mobile | 2 verts | 178 s |

- Montage partagé 114 s. Suites mobile 37 s et Angular 63 s. Parité 0,6 s et 0,7 s. Démontage 1,9 s, ports libres et aucun conteneur résiduel.
- Catalogue api-mail origin/develop 0b49c09f. Aucun flaky, rouge, écart, quarantaine ou divergence sur le socle.
- Sans nouvelle spec, trois gabarits de style (biology-ack-confirm-dialog, mail-ring-panel et mail-tag). Aucun parcours modifié.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12701 (awaiting-human-merge)

## Merged

- Date : 2026-12-20, par `/merge task-551 --i-tested` (attestation humaine, HAG), après la synchronisation 1.
- client-angular : PR 12701 complétée (squash) dans `feature/nova-mss-weda-integration` → `f15554ef`, label retiré,
  branche source supprimée sur TFS, branche locale supprimée.
- Nuit e2e : nuit du 2026-12-20 verte (`nightly.py merge-check` 0).
- CI `develop` : sans objet, aucun dépôt GitHub dans la task.
- Staging : aucune branche staging (task partie par `/pilote`).
