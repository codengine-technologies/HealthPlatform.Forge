# todo-task-550.md — Couleurs de la charte, lot 2 : rédaction, conversation, assistant et fenêtres

**Repos**: client-angular
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: task-549 (mergée : elle pose le test « jetons définis » et sa liste d'attente)
**Epic**: E029

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot A, partie 2),
> validée par l'humain le même jour. Partie 1 : task-549 (liste, dossiers, ossature). Partie 3 : task-551 (détail du
> message, biologie, signaux). Rédigée le 2026-12-19 à la demande de l'humain, pendant la recette de task-549 : les
> numéros 550 et 551 étaient cités par task-549 et par `libs/mss/src/design-tokens.spec.ts`, sans task file.
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une taille de texte hors de l'échelle Weda s'arrondit vers le haut (13 px → 14 px, 11 px → 12 px).
> - 2026-12-19 (recette de task-549) : la barre de gauche d'une ligne sélectionnée est verte
>   (`--ds-color-background-success-strong`), non lue comprise ; le non-lu reste bleu Weda. Ce lot ne touche pas la
>   ligne de message, mais ne doit pas réintroduire de vert ou de bleu Tailwind pour ces deux états.
>
> **Ordre** (décision humaine du 2026-12-19) : task-550, task-551, task-557, task-558, task-559 et task-560 partent
> **en parallèle** ; aucun fichier de code n'est partagé entre elles. Seul partage : la liste `pendingMigration` de
> `libs/mss/src/design-tokens.spec.ts`, dont chacune retire ses lignes. Après chaque merge, les branches restantes y
> sont en conflit : la résolution garde les retraits des deux côtés (synchronisation, `**Synchronisations**`).
> task-561 part seule, après le merge des six autres : elle retire la liste d'attente.

## Objectif

En tant que médecin qui rédige, converse avec un confrère ou interroge l'assistant dans la messagerie de weda2, je
veux retrouver les couleurs, les tailles de texte et les contours du reste de Weda. Aujourd'hui, la fenêtre de
rédaction, l'assistant et les fenêtres de la page affichent encore la palette Tailwind (bleu `#3b82f6`, gris
`#6b7280` / `#e5e7eb`…), parce que les jetons qu'ils appellent n'existent pas dans `@weda/design-system`.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `a4225678`)

- **Les 13 fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`), avec leur compte dans
  `pendingMigration` :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes |
  |---|---|---|---|---|---|
  | `features/mail/components/mail-compose/mail-compose.component.scss` | 46 | 89 | 11 | 11 | 2 |
  | `features/mail/components/mail-compose/mail-compose.component.ts` | 1 | — | — | — | — |
  | `ui/html-editor/html-editor.component.scss` | 9 | 15 | 1 | — | 4 |
  | `features/mail/components/ai-chat-panel/ai-chat-panel.component.scss` | 26 | 3 | 4 | — | 11 |
  | `features/mail/components/mail-conversation/chat-bubble.component.scss` | — | 1 | — | — | — |
  | `features/mail/components/duplicate-cleanup-dialog/duplicate-cleanup-dialog.component.scss` | 3 | 6 | 7 | 15 | 8 |
  | `features/mail/components/patient-attachment-dialog/patient-attachment-dialog.component.scss` | 15 | 6 | — | 2 | 8 |
  | `features/mail/components/manual-attachment-panel/manual-attachment-panel.component.scss` | 8 | — | — | — | 1 |
  | `features/mail/components/mail-assignee-picker/mail-assignee-picker.component.scss` | 1 | 2 | — | — | — |
  | `features/mail/components/weda-import/weda-import.component.scss` | — | 57 | 4 | 1 | — |
  | `features/mail/components/mail-list/mail-list.component.ts` | 1 | — | — | — | — |
  | `features/mail/services/mail-pending-delete.service.ts` | 1 | — | — | — | — |
  | `features/mail/services/mail-state.service.ts` | 2 | — | — | — | — |
  | **Total** | **113** | **179** | **27** | **29** | **34** |

- **Les fichiers `.ts`** portent les couleurs des messages d'erreur (toasts) : `backgroundColor:
  'var(--ds-color-background-danger-strong)'`. Ce jeton n'existe pas : la famille Weda s'appelle `error`
  (`--ds-color-background-error-strong`).
- **Tailles en `rem`** dans `duplicate-cleanup-dialog`, `patient-attachment-dialog`, `manual-attachment-panel` et
  `html-editor` (`0.78rem`, `0.85rem`, `1.05rem`…) : elles relèvent de la règle 4, à 16 px le `rem`.
- **`ui/html-editor` est partagé** : il sert aussi aux pages Signatures et Modèles. Son changement s'y verra.
- `mail-conversation.component.scss` et `chat-composer.component.scss` n'ont plus de dette depuis task-546.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`, en reprenant celle de task-549 quand le
   même jeton y a déjà été remplacé.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** : chaque taille fixe (px ou `rem`, à 16 px le `rem`) devient un jeton
   `--ds-font-size-*`. Une taille hors échelle prend la valeur la plus proche ; à égale distance, la plus grande
   (décision humaine du 2026-12-18) : **13 px → 14 px, 11 px → 12 px, 15 px → 16 px**.
5. **Rien ne devient invisible** : un texte sur fond coloré (bouton « Envoyer », bulles de la conversation, pastilles,
   message d'erreur) garde un contraste d'au moins 4,5:1. Le message de l'assistant et celui du médecin restent
   distincts, comme les bulles envoyées et reçues de la conversation.
6. **La liste d'attente se vide** : les 13 lignes du tableau sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
7. **Hors périmètre** :
   - la mise en page (rien ne bouge de place), les libellés et le clavier ;
   - la liste, les dossiers, la recherche et l'ossature (task-549) ;
   - le détail du message, la biologie, les étiquettes, les dossiers et l'anneau de signaux (task-551) ;
   - les pages hors `/mail` encore dans la liste d'attente (audit, contacts, tableau de bord, patient, réglages,
     signatures, modèles, envois en attente, gestion des boîtes) : aucune task à ce jour.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 13 lignes du lot retirées de `pendingMigration` ; vu rouge sur un fichier
      du lot avant migration (la ligne retirée, l'ancien code)
- [ ] Dans les 13 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est
      trouvé (par exemple `--ds-color-background-danger-strong` au lieu de `error`)
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Rédaction** : « Nouveau message ». Le bouton « Envoyer », les champs, les destinataires et la barre de mise en
   forme sont aux couleurs Weda. Les textes de 13 px passent à 14 px.
2. **Signatures et Modèles** : l'éditeur de texte a les mêmes couleurs que dans la rédaction.
3. **Conversation** : ouvrir un fil en mode conversation. Les bulles envoyées et reçues restent distinctes et lisibles.
4. **Assistant** : ouvrir le panneau de l'assistant, poser une question. La question et la réponse restent distinctes.
5. **Fenêtres** : nettoyage des doublons, rattachement d'une pièce jointe à un patient, pièce jointe manuelle,
   choix d'un destinataire interne : mêmes couleurs que le reste de la page.
6. **Message d'erreur** : couper le réseau, supprimer un message. Le toast d'erreur est rouge Weda, texte blanc
   lisible.
7. Comparer avec les captures d'avant : rien n'a bougé de place.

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

> api-mail        basculé : feat/hpf-task-544-vue-email-mobile-une-information-un (task-544 en done-) → develop @0b49c09f  
> client-mobile   basculé : feat/hpf-task-544-vue-email-mobile-une-information-un (task-544 en done-) → develop @ad2d91ca

- `client-angular` (pushed, TFS) : feat/hpf-task-550-couleurs-de-la-charte-lot-2-redaction — depuis feature/nova-mss-weda-integration @58f71ae3

## Timings

*(généré par `tools/timing/report.sh --task task-550 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 45 s | — | — | — | — |
| /develop | ok | 3 min 28 s | 3 (1 min 56 s) | 5 (6 min 34 s) | — | client-angular 3B/5T, reprise 1, build et tests verts |
| /review-code | ok | 1 min 37 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | api-mail inchangé |
| /lint-angular | ok | 8 min 50 s | 1 (1 min 05 s) | 2 (4 min 57 s) | — | 1 itération(s), client-angular 1B/2T, 0 erreur, 109 avertissements, 5481 tests sans cache |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile inchangé |
| /e2e | ok | 3 min 54 s | — | — | — | e2e ×2 (3 min 02 s), socle + 0 scénario créé, 3 verts, parité verte |
| /review | ok | 1 min 00 s | — | — | — | PR 12700 awaiting-human-merge |
| /tech-writer | ok | 46 s | — | — | — | E029, 22 tâches, 0 RG |
| **Total cycle** | | **21 min 24 s** | **4 (3 min 01 s)** | **7 (11 min 31 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×11 (3 min 13 s)

## Develop log

- client-angular seul, sans modification de contrat, publication, interaction ou parcours. Serena : indisponible (MCP absent), repli git grep.
- frontend-design : appliqué (rédaction, éditeur partagé, conversation, assistant, import et fenêtres). Conservation de la structure et des libellés, fonds distincts pour les interlocuteurs, teintes Weda de statut, tailles fixes converties sur la grille au plus proche avec égalités vers le haut.
- Sur la base 58f71ae3, `npx vitest run --root libs/mss design-tokens.spec.ts` échoue avec 113 références inconnues au lieu de 0 après retrait des dérogations. Même test vert après migration. Les 13 fichiers du lot sont contrôlés, 11 lignes retirées sur 11 présentes. `chat-bubble` et `weda-import` étaient déjà absents de la liste. Aucun plafond relevé.
- Vérification des 13 fichiers par recherche et test du catalogue des jetons. Aucun repli, jeton absent, hexadécimal, rgba ou taille fixe. L’entrée jeton-ds-inexistant passe de 2 à 3.
- Chromium, styles Sass compilés et feuille de production weda2 sur éléments isolés, 38 variantes contrôlées, minimum 6,29:1. Le rouge background-error-strong donne 3,84:1 avec du blanc. Les cinq toasts utilisent le rouge Weda action-destructive-hover à 7,46:1 pour respecter le seuil de 4,5:1 et conserver le blanc. Le contrôle visuel des écrans assemblés reste à la recette humaine.

| Ancien jeton (absent ou réaffecté) | Jetons Weda selon le rôle |
|---|---|
| `--ds-color-background-danger-strong` | `--ds-color-action-destructive-hover` |
| `--ds-color-bg-hover` | `--ds-color-background-hover` |
| `--ds-color-bg-secondary` | `--ds-color-background-subtle` |
| `--ds-color-border` | `--ds-color-background-emphasis`, `--ds-color-border-default`, `--ds-color-border-subtle` |
| `--ds-color-border-primary` | `--ds-color-background-emphasis`, `--ds-color-border-default`, `--ds-color-border-subtle` |
| `--ds-color-brand` | `--ds-color-action-primary-default`, `--ds-color-border-brand-strong` |
| `--ds-color-brand-subtle` | `--ds-color-background-brand-subtle` |
| `--ds-color-danger` | `--ds-color-background-error-strong`, `--ds-color-text-error` |
| `--ds-color-danger-light` | `--ds-color-background-error-subtle` |
| `--ds-color-danger-soft` | `--ds-color-background-error-subtle` |
| `--ds-color-error` | `--ds-color-text-error` |
| `--ds-color-error-bg` | `--ds-color-background-error-subtle` |
| `--ds-color-on-primary` | `--ds-color-text-inverse` |
| `--ds-color-primary` | `--ds-color-action-primary-default`, `--ds-color-background-brand-strong`, `--ds-color-border-brand-strong`, `--ds-color-border-focus`, `--ds-color-text-brand`, `--ds-color-text-link-hover` |
| `--ds-color-primary-300` | `--ds-color-border-brand-subtle` |
| `--ds-color-primary-800` | `--ds-color-text-link-hover` |
| `--ds-color-primary-hover` | `--ds-color-action-primary-hover` |
| `--ds-color-primary-light` | `--ds-color-background-brand-surface` |
| `--ds-color-success` | `--ds-color-border-success-strong`, `--ds-color-text-success` |
| `--ds-color-success-light` | `--ds-color-background-success-subtle` |
| `--ds-color-surface` | `--ds-color-background-surface` |
| `--ds-color-surface-info` | `--ds-color-background-info-surface` |
| `--ds-color-surface-muted` | `--ds-color-background-subtle` |
| `--ds-color-text` | `--ds-color-text-primary` |
| `--ds-color-text-brand` | `--ds-color-background-brand-strong`, `--ds-color-text-link-hover` |
| `--ds-color-text-default` | `--ds-color-text-primary` |
| `--ds-color-text-secondary` | `--ds-color-background-neutral-strong`, `--ds-color-border-hover` |
| `--ds-color-warning` | `--ds-color-background-warning-strong`, `--ds-color-text-warning` |
| `--ds-color-warning-light` | `--ds-color-background-warning-subtle` |

- Commits poussés sur client-angular, 9bdf35ae (migration) et 6b986d52 (passe qualité). Build weda2 et npm test verts avant et après nettoyage, 12 cibles réussies dont 9 en cache à chaque passage. Marqueur vert posé sur 6b986d52.
- Passe qualité manuelle selon §Q (/simplify natif absent). Réutilisation des jetons, aucune nouvelle abstraction. Retrait d’une déclaration color en double signalée par Stylelint. Fins de ligne LF, contrôles mécaniques TS sans constat. ESLint ciblé sans erreur, 9 avertissements hors lignes modifiées et 10 fichiers ignorés dont les 9 feuilles contrôlées par Stylelint (0 erreur, 7 avertissements préexistants).
- 447 références à 72 jetons définis. Autocontrôle 7/8 avant socle E2E, recette visuelle à réaliser par l’humain.


### Reprise 1 après /review

- B1. Chromium sur feuilles compilées et boutons isolés. Avant, fond identique à la barre et texte identique à la commande active. Après, contour discontinu à largeur constante et texte tertiaire distinct. Prévention ajoutée à conventions/angular.md.
- S3 à S5. Même sonde rouge puis verte pour le texte tertiaire de l’éditeur et de l’import et pour les fonds de la mise en forme active et de la suppression groupée (écart maximal par canal supérieur à 25 avec leur conteneur). Les 38 contrastes restent au-dessus de 4,5:1. L’éditeur partagé affecte aussi les signatures et modèles. Aucun autre sélecteur concurrent trouvé par git grep.
- Commit 94cbca9f poussé, quatre feuilles, build weda2 et suite complète verts. Marqueur renouvelé. Passe qualité manuelle sans autre changement, LF, ESLint et Stylelint ciblés sans erreur. frontend-design : appliqué (états des commandes). Serena : indisponible (MCP absent), repli git grep.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur indépendant reviewer (Opus 5.5), 58f71ae3..6b986d52. Serena : indisponible (permission refusée), repli git grep.
- Règle 1b sans objet, aucun endpoint ni parcours modifié. Contrôle statique design-tokens.spec.ts rouge (113) puis vert. Aucun changement de catalogue.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- B1. Modèle et Signature désactivés se confondent avec l'état disponible dans la barre de rédaction. Vérifier les couleurs réellement composées.
- S3 à S5. Restaurer le texte tertiaire défini de l'éditeur et de l'import. Distinguer davantage le bouton de mise en forme actif et la suppression groupée de leurs fonds.

#### Arbitrage humain

Aucun bloquant. À vérifier en recette, le rouge foncé des toasts et l’intensité du voile des fenêtres.


### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at `94cbca9f`. Relecteur indépendant reviewer (Opus 5.5). Diff de reprise relu en premier puis diff complet. B1 et S3 à S5 corrigés, sans récidive. Serena : non utilisé (0 recherche, styles non indexés), repli git grep.
- Aucun endpoint ni parcours modifié (1b sans objet). Preuves rouges puis vertes du test des jetons et de la sonde Chromium. Suggestion non bloquante, le survol d’un bouton de mise en forme actif masque déjà son état dans l’éditeur partagé. À observer en recette avec les pointillés, les toasts et le voile.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact


### Passage 3 (validation finale) — APPROVED

- Relecteur indépendant reviewer (Opus 5.5) sur 94cbca9f..061b4d2f. Seul changement, regroupement des imports. Serena : indisponible (connexion MCP), repli git grep. Aucun bloquant.
- Build et tests verts de /lint-angular réutilisés (061b4d2f). DoD 8/8, les 13 fichiers sont sortis du périmètre dérogatoire (11 dérogations présentes, toutes retirées). Aucun nouveau parcours ou endpoint, règle 1b sans objet. Socle vert et parité verte sur les deux clients. Intégration déjà à jour.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Sonar log

- skipped — api-mail inchangé, aucun indicateur Sonar applicable.

## Lint log

- Mode A, base origin/feature/nova-mss-weda-integration. Sélection des projets affectés tag:scope:mss puis run-many (repli task-367), mss-lib, mss-e2e, mss. Builds et tests sans filtre de module.
- Correction automatique ESLint limitée au fichier en erreur pour préserver src/core et les autres travaux. Deux imports du même module déjà présents sur la base dans mss-mail.component.ts, regroupés par 061b4d2f. Aucun changement de comportement.
- Build weda2 et mss vert. Rapports JUnit avec couverture sans cache, 2 794 tests mss-lib, 2 686 weda2, 1 mss, aucun échec. Suite complète npm test verte, 12 cibles dont 9 en cache. Marqueur vert renouvelé.

| Itération | Erreurs avant | Après | Avertissements avant | Après | Build | Tests |
|---|---|---|---|---|---|---|
| 1/5 | 2 | 0 | 109 | 109 | vert | verts |


## Lint mobile log

- skipped — client-mobile inchangé.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | Angular | verte, jouée avec Angular | 1 vert | 181 s |
| angular | Angular | verte, jouée avec mobile | 2 verts | 179 s |

- Montage commun 127 s, suites mobile 38 s et Angular 50 s, parité 0,37 s et 0,49 s, démontage 1,43 s.
- Catalogue Api/Mail/e2e/scenarios.yml @0b49c09f, mobile ad2d91ca, Angular 061b4d2f.
- Aucun flaky, test ignoré, rouge, écart, quarantaine ou divergence sur ce périmètre. Aucun parcours modifié. Démontage complet, ports libres et aucun conteneur E2E résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12700 — awaiting-human-merge

## Amélioration continue

Les couleurs de deux états peuvent se confondre même si les jetons existent. Vérifier les états sur le fond réel de la barre et mesurer le contraste du texte blanc sur rouge. Prévention dans conventions/angular.md, jeton-ds-inexistant.

## Merged

- Date : 2026-12-20, par `/merge task-550 --i-tested` (attestation humaine, HAG).
- client-angular : PR 12700 complétée (squash) dans `feature/nova-mss-weda-integration` → `0a787292`, label retiré,
  branche source supprimée sur TFS (aucune branche locale sur le poste : task codée sur forge-2).
- Nuit e2e : nuit du 2026-12-20 verte (`nightly.py merge-check` 0).
- CI `develop` : sans objet, aucun dépôt GitHub dans la task.
- Staging : aucune branche staging (task partie par `/pilote`).
