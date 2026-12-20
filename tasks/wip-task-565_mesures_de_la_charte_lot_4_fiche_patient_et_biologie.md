# todo-task-565.md — Mesures de la charte, lot 4 : fiche patient et biologie

**Repos**: client-angular
**Couloir**: forge-3
**Dependencies**: task-557 (mergée : couleurs de ces écrans), task-562 (mergée : garde-fou stylelint)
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
  | `features/patient/` | 5 | — | 1 | — |
  | `features/patient/components/biology-timeline/` | 20 | 6 | 15 | — |
  | `features/patient/components/clinical-synthesis/` | 16 | 4 | 4 | — |
  | `features/patient/components/medical-document-modal/` | 16 | 7 | 2 | 1 |
  | `features/patient/components/medical-history/` | 18 | 5 | 4 | — |
  | `features/patient/components/patient-card/` | 12 | 5 | 4 | — |
  | `features/patient/components/patient-search/` | 12 | 4 | 2 | — |
  | `features/patient/components/patient-timeline/` | 21 | 7 | 3 | — |
  | `features/patient/components/timeline-document-group/` | 21 | 9 | 8 | 2 |
  | `features/patient/components/timeline-period-separator/` | 2 | — | 1 | — |
  | `ui/biology/` | 24 | 8 | 6 | — |
  | `ui/biology-value/` | — | 4 | 4 | — |
  | **Total** | **167** | **59** | **54** | **3** |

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
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente de la règle stylelint posée par task-562. Aucun
   fichier n'y entre.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [ ] Fichiers du lot retirés de la liste d'attente stylelint ; la règle passe sur eux
- [ ] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [ ] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la fiche d'un patient.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Recherche** et **carte** patient.
2. **Chronologie**, **synthèse**, **antécédents** et fenêtre du document médical.
3. **Biologie** : chronologie et valeurs.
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
