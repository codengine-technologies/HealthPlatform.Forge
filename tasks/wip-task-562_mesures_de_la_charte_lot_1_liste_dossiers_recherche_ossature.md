# todo-task-562.md — Mesures de la charte, lot 1 : liste, dossiers, recherche et ossature — et garde-fou

**Repos**: client-angular
**Couloir**: forge-2
**Dependencies**: task-549 (mergée : couleurs de ces pages)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19 : « ajoute des tâches pour finir ce travail d'alignement » avec le design
> system Weda. Les lots de couleurs (task-549 à task-551, task-557 à task-561) alignent les couleurs et les tailles de
> texte. Restent les **mesures** (cette série, task-562 à task-567) et les **composants** (task-568 à task-573).
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une valeur hors de l'échelle Weda s'arrondit à la plus proche ; à égale distance, la plus grande
>   (posée pour les tailles de texte, étendue ici aux mesures, voir la règle 2).
> - 2026-12-19 : les mesures sont alignées par une série à part, après les couleurs : des décalages de quelques
>   pixels sont acceptés, à la différence des lots de couleurs (« rien ne bouge de place »).
>
> **Ordre** : chaque lot part après le merge du lot de couleurs de ses pages (il retouche les mêmes feuilles de style),
> et après task-562, qui pose le garde-fou stylelint et sa liste d'attente. Les lots de cette série partent ensuite en
> parallèle ; seul partage, la liste d'attente du garde-fou, dont chacun retire ses fichiers (conflit mécanique après
> chaque merge : garder les retraits des deux côtés). task-567 part en dernier : elle retire la liste d'attente.

## Objectif

En tant que médecin qui utilise la messagerie dans weda2, je veux que les espacements, les arrondis, les graisses et les interlignes de ces écrans soient ceux de Weda, comme leurs couleurs depuis les lots de couleurs.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les dossiers du lot** (relatifs à `Client/Angular/front/libs/mss/src/`), décompte du 2026-12-19 :

  | Dossier | Espacements | Arrondis | Graisses | Interlignes |
  |---|---|---|---|---|
  | `features/mail/` | 8 | 4 | 1 | — |
  | `features/layout/` | — | — | 2 | — |
  | `features/mail/components/mail-list/` | 30 | 7 | 5 | 1 |
  | `features/mail/components/mail-header/` | 36 | 18 | 33 | 11 |
  | `features/mail/components/inbox-biology-ack-chip/` | 1 | 1 | — | — |
  | `features/mail/components/biology-ack-badge/` | — | — | 1 | 1 |
  | `features/mail/components/mail-folder-list/` | 16 | 6 | 2 | — |
  | `ui/mailbox-switcher/` | — | — | 4 | — |
  | `ui/mailbox-list-item/` | — | 2 | 1 | — |
  | `ui/panel-splitter/` | 2 | — | — | — |
  | `ui/mail-undo-toast/` | 3 | 2 | 1 | — |
  | `ui/contact-avatar/` | — | — | 1 | — |
  | `ui/pending-sends-banner/` | — | — | 1 | — |
  | `ui/offline-status-widget/` | — | 1 | 2 | — |
  | `ui/sync-progress-widget/` | — | 1 | 2 | — |
  | `features/mail/components/mail-search/` | 29 | 3 | 6 | — |
  | `features/mail/components/mail-search-bulk/` | 6 | 1 | — | — |
  | `features/mail/components/mail-search-history/` | 6 | — | 2 | — |
  | `features/mail/components/mail-search-results/` | 21 | 6 | 3 | — |
  | **Total** | **158** | **52** | **67** | **13** |

## Règles

1. **Une mesure de la charte, par un jeton** : dans les feuilles de style du lot, chaque valeur fixe devient le jeton Weda
   de même nature :
   - espacements (`padding`, `margin`, `gap`, `inset`, `top`/`right`/`bottom`/`left` d'un décalage) :
     `--ds-spacing-*` (0, 1 px, 2, 4, 6, 8, 12, 14, 16, 18, 20, 24, 32, 40, 44, 48, 56, 60, 64, 72, 80, 96 px ; négatifs
     `--ds-spacing-minus-*`) ;
   - arrondis : `--ds-radius-*` (2, 4, 8, 12, 16, 24, 32 px, `full` pour un cercle) ;
   - graisses : `--ds-font-weight-*` (400, 500, 600, 700) ;
   - interlignes : `--ds-line-height-*` (sans unité : 1, 1,2, 1,25, 1,5, 1,6, 2 ; en px : 16, 20, 24, 32…).
2. **Arrondi** : une valeur hors échelle prend le jeton le plus proche ; à égale distance, le plus grand (10 px → 12 px,
   28 px → 32 px). Une graisse 300 devient 400, 800 devient 700.
3. **Ce qui reste en valeur fixe** : une dimension qui n'est pas une mesure de la charte (largeur ou hauteur d'un
   panneau, d'une icône ou d'un avatar, `1px` d'une bordure, pourcentages, `calc()` sur des jetons). Une exception est
   commentée sur sa ligne (`// hors échelle : …`).
4. **Rien ne se chevauche, rien ne se coupe** : un décalage de quelques pixels est accepté ; un texte tronqué, un
   élément qui passe sous un autre ou une barre de défilement nouvelle ne le sont pas.
5. **Le garde-fou** : cette task ajoute à `Client/Angular/front` une règle stylelint pour `libs/mss` qui refuse
   une valeur fixe en px pour `padding*`, `margin*`, `gap`, `border-radius`, une graisse numérique et un interligne
   fixe (règles `declaration-property-value-disallowed-list` ou équivalent déjà installé, sans dépendance nouvelle).
   Les fichiers des autres lots sont dans une **liste d'attente nommée** (`ignoreFiles` ou surcharge par fichier),
   que chaque lot vide. Un fichier nouveau n'y entre jamais. Une entrée `mesure-hors-charte` est créée dans
   `conventions/angular.md`, qui cite la règle.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [ ] Règle stylelint ajoutée pour `libs/mss`, vue rouge sur un fichier du lot avant migration ; liste d'attente
      nommée des fichiers des autres lots ; entrée `mesure-hors-charte` créée dans `conventions/angular.md`
- [ ] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [ ] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Liste** : hauteur et espacement des lignes, pastilles, filtres.
2. **Dossiers** et **recherche** : marges, arrondis, graisses.
3. **Sélecteur de boîte** et bandeaux (synchronisation, hors ligne, envois en attente).
4. Comparer avec les captures d'avant : quelques pixels peuvent bouger ; rien ne se chevauche, rien n'est tronqué.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — présentation de l'écran, aucune exigence DSR nouvelle.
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
