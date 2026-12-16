# todo-task-538.md — Recherche de patients : deux lettres au moins, une erreur ne l'arrête jamais

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-2
**Dependencies**: task-472 (done, PR api-mail #412 ouverte : se merge **avec** celle-ci, jamais avant)
**Epic**: E025

> Décision humaine du 2026-12-16 : corriger côté clients, par une task dédiée, l'effet de task-472 sur la recherche de
> patients, relevé « à trancher au merge » par sa revue (`## Code Review Summary`, passage 1, Arbitrages). Règle 11 :
> task-472 ne se merge pas sans celle-ci. Celle-ci peut se merger seule (le seuil de deux lettres est sans effet sur
> l'API d'avant task-472).

## Objective

Le praticien cherche un patient par son nom sur le mobile ou sur weda2 : une saisie trop courte ne part pas au
serveur, et une erreur du serveur n'empêche jamais la recherche suivante.

### Ce qui est établi (lu dans le code le 2026-12-16)

- **Serveur, task-472** (branche `feat/hpf-task-472-regle-14-chaque-personne-son-acces`) : `GET api/v1/patients/search`
  rend **400** (`ValidationException`, RFC 7807) quand le nom, espaces retirés, a moins de
  `SearchLimits.PatientSearchMinLength` = **2** caractères, et plafonne la réponse à `PatientSearchMax` = **50** fiches.
- **Mobile, onglet Patients** (`Client/Mobile/src/app/features/patient/components/patient-search/patient-search.component.ts`,
  lignes 53-64) :
  - toute saisie non vide part au serveur après 300 ms (`debounceTime(300)`), une seule lettre comprise ;
  - le `catchError` est placé **après** le `switchMap`, sur le flux extérieur : le premier échec termine le flux, et la
    recherche ne répond plus jusqu'au rechargement de l'écran ;
  - en cas d'échec, l'écran affiche « Aucun patient », comme si la recherche n'avait rien trouvé.
  Avec task-472 mergée seule : le praticien tape une lettre, marque une pause, et la recherche est morte.
- **weda2, vue Patients** (`Client/Angular/front/libs/mss/src/features/patient/components/patient-search/patient-search.component.ts`,
  lignes 63-84) : le `catchError` est déjà dans le `switchMap` (ANG-56), la recherche survit à l'échec. Mais toute
  saisie non vide part au serveur : avec task-472, **une seule lettre affiche le message d'échec**
  (`SEARCH_FAILED_MESSAGE`) au lieu d'attendre la suite de la saisie.
- **Déjà conformes, hors de cette task** : la boîte de dialogue de rattachement (mobile et weda2,
  `MIN_SEARCH_LENGTH = 2`) et le sélecteur de patient de la recherche de mails de weda2 (`query.length < 2`).
- **Trou du filet** : aucun scénario e2e ne tape une seule lettre dans la recherche de patients. Le `/e2e` de task-472
  était vert.

### Attendu

1. **Deux caractères au moins, comptés sans les espaces**, avant tout appel à `patients/search`, sur le mobile et sur
   weda2. Sous ce seuil, la liste reste celle d'une saisie vide (patients ayant des documents du jour), et une
   indication discrète demande au moins deux lettres. Aucun message d'erreur.
2. **Une erreur ne termine jamais la recherche** (mobile) : le `catchError` est placé dans le `switchMap`. La saisie
   suivante relance une recherche normale.
3. **Une erreur se dit** (mobile) : un échec du serveur affiche un message d'échec distinct de « Aucun patient », comme
   weda2. Le message ne cite ni le nom saisi ni le détail de l'erreur.
4. Le seuil est **une constante nommée** par client (`MIN_SEARCH_LENGTH`, comme la boîte de dialogue de rattachement),
   jamais un littéral répété.
5. **Scénario `E2E-PATIENT-006`** (nouveau, catalogue d'api-mail, `clients: mobile requis, angular requis`) : dans la
   vue Patients, saisir une lettre puis attendre au-delà du délai de frappe : aucune requête `patients/search` ne part
   (trafic réseau du navigateur observé, jamais simulé), l'indication des deux lettres est visible, aucun message
   d'erreur. Compléter le nom (`PAT-TROIS`) : la fiche « PAT-TROIS Dominique » (seed `fiche-patient-bio`) apparaît,
   relue du serveur.

## Definition of Done

- [ ] Build et tests verts : `client-mobile` (`npm run build`, `npm test -- --watch=false --browsers=ChromeHeadless`),
      `client-angular` (`cd front && npm run build && npm test`), `api-mail` (`HealthPlatform.Api.Mail.sln`, catalogue
      seulement).
- [ ] **Tests unitaires mobile** (`patient-search.component.spec.ts`), chacun vu rouge sur le code d'avant :
      une saisie d'un caractère (et « a » entouré d'espaces) n'appelle pas `searchPatients` ;
      deux caractères l'appellent ; après une réponse en erreur, la saisie suivante appelle de nouveau `searchPatients`
      et affiche ses résultats ; l'erreur affiche le message d'échec, pas « Aucun patient ».
- [ ] **Tests unitaires weda2** (`patient-search.component.spec.ts`), vus rouges sur le code d'avant : une saisie d'un
      caractère n'appelle pas `searchPatients` et n'affiche pas `SEARCH_FAILED_MESSAGE` ; deux caractères l'appellent.
- [ ] **Scénario `E2E-PATIENT-006`** ajouté à `Api/Mail/e2e/scenarios.yml` (`version: 1`, `origine: task-538`,
      seed `fiche-patient-bio`, `mobile: requis`, `angular: requis`) **avant** les tests, implémenté sur les deux
      clients, **vu rouge sur le code d'avant** (une requête part dès la première lettre) puis vert. Règle 1b côté
      frontend : c'est le test d'intégration du parcours.
- [ ] `data-testid` sur l'indication des deux lettres et sur le message d'échec (mobile).
- [ ] Textes à l'écran selon les conventions de chaque dépôt (aucune chaîne en dur là où le dépôt passe par i18n).
- [ ] Trou du filet (règle d'or) : une ligne dans `conventions/e2e.md` — un seuil de saisie imposé par le serveur se
      prouve par un scénario qui tape **sous** le seuil, pas seulement au-dessus.
- [ ] Prévention (règle d'or) : `conventions/angular.md` — dans un flux de recherche, l'erreur se traite **dans** le
      `switchMap` ; placée après, le premier échec termine la recherche.
- [ ] `/e2e` vert : socle + `E2E-PATIENT-006` sur les deux clients.

## Manual Test Plan

Sur le poste, avec l'API **de task-472** (ses règles de recherche) : `/recette task-538` après le merge de task-472
dans une branche d'essai, ou en montant les deux tasks ensemble.

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), le mobile (`cd Client/Mobile && npm start`,
   http://localhost:8100) et weda2 (`cd Client/Angular/front && npm run start:weda2`, https://localhost:4200).
2. **Mobile, onglet Patients** : taper une lettre, attendre deux secondes. Attendu : la liste du jour reste, une
   indication demande deux lettres, aucune erreur. Compléter le nom d'un patient connu de la boîte : sa fiche apparaît.
3. **Mobile** : effacer, retaper un nom, puis couper l'API le temps d'une recherche (ressource `mss-mail-api`) :
   message d'échec, pas « Aucun patient ». Relancer l'API, retaper : la recherche répond, sans recharger l'écran.
4. **weda2, vue Patients** : taper une lettre, attendre. Attendu : aucun message d'échec, l'indication des deux
   lettres. Compléter le nom : la fiche apparaît.
5. Dans Seq : aucune requête `patients/search` pour la saisie d'une lettre ; le nom saisi n'apparaît pas en clair.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — ergonomie et robustesse de la recherche de patients
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non manipulée ; la recherche porte sur le nom
- **Authentification PS** : inchangée (PSC, e-CPS)
- **Habilitations** : inchangées ; la recherche reste bornée à la boîte ouverte (règle 14, task-472)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : inchangé ; la recherche est tracée côté serveur depuis task-472. Moins de requêtes d'une lettre,
  donc moins d'identités exposées par une recherche trop large (minimisation)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable (aucune donnée nouvelle stockée)
- **AIPD / impact RGPD** : aucun changement ; le message d'échec ne cite ni le nom saisi ni l'erreur

## Branches

> **Pré-flight** : bascule de `api-mail` feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint (task-535 en done-) → develop @10365112 ;
> `client-mobile` feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint (task-535 en done-) → develop @e8222571 ;
> `client-angular` feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint (task-535 en done-) → feature/nova-mss-weda-integration @2294a849.

- `api-mail` (pushed) : fix/hpf-task-538-recherche-de-patients-deux-lettres-au — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-538-recherche-de-patients-deux-lettres-au
- `client-mobile` (pushed) : fix/hpf-task-538-recherche-de-patients-deux-lettres-au — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-538-recherche-de-patients-deux-lettres-au
- `client-angular` (pushed, TFS) : fix/hpf-task-538-recherche-de-patients-deux-lettres-au — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-538 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 05 s | — | — | — | — |
| /develop | ok | 47 min 15 s | 5 (3 min 38 s) | 7 (36 min 10 s) | — | client-mobile 2B/3T, api-mail 1B/2T, client-angular 2B/2T |
| /review-code | ok | 1 min 30 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | ok | 45 s | — | — | — | — |
| /lint-mobile | ok | 27 s | — | — | — | — |
| /e2e | ok | 2 min 55 s | — | — | — | e2e ×2 (2 min 28 s) |
| /review | ok | 29 min 37 s | 3 (2 min 50 s) | 3 (31 min 15 s) | — | client-mobile 1B/1T, api-mail 1B/1T, client-angular 1B/1T |
| /tech-writer | ok | 1 min 19 s | — | — | — | — |
| **Total cycle** | | **1 h 24 min** | **8 (6 min 28 s)** | **10 (1 h 07 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×2 (1 min 05 s)

## Develop log

- Repos touched : api-mail (catalogue e2e seulement), client-mobile, client-angular
- DTOs published : no DTO change — Interop : no interop change
- contract_impact : non joué utilement — api-mail ne change que `e2e/scenarios.yml` (aucun contrat, aucune route)
- Serena : non utilisé — le code touché est deux composants nommés par la task, localisés par chemin ; appelants vérifiés par `grep` (`mss-patient-search` : `mss-patient.component.html` côté mobile)
- Stitch : non sollicité — aucun écran créé ni réécrit (une indication d'une ligne ajoutée sous la barre de recherche existante)
- **Recouvrement avec task-476** (PR client-mobile #156, ouverte, non mergée) : elle corrige déjà, sur le même composant
  mobile, les points 2 et 3 de cette task (erreur dans le `switchMap`, « Indisponible — Réessayer »). Pour que la fusion
  reste mécanique, le mobile reprend **sa conception à l'identique** (flux `load$`, `unavailable`, `retry`, mêmes
  `data-testid` `patient-search-unavailable` / `patient-search-retry`) et y ajoute le seuil. Le message d'échec retenu
  est donc « Indisponible » (distinct de « Aucun patient », sans nom saisi ni détail d'erreur). La seconde PR mergée
  aura un conflit à résoudre par `git merge origin/develop` (règle 4) — voir « Arbitrage » pour la PR.
- Commits :
  - api-mail : 18812485 test(e2e): E2E-PATIENT-006 — une seule lettre ne lance pas la recherche de patients
  - client-mobile : 9305eb3 fix(patient): recherche de patients — deux lettres au moins, une erreur ne l'arrête jamais ; addaf9e refactor(patient): simplify pass
  - client-angular : 09cf5729 fix(mss): recherche de patients — deux lettres au moins avant d'interroger le serveur ; 48c9d8e7 refactor(mss): simplify pass
- Tests unitaires et preuves par mutation (le code d'avant réinjecté) :
  - mobile `patient-search.component.spec.ts` (5 tests ajoutés) — M1 seuil retiré (`text.trim() ? text : ''`) :
    rouges « does not call searchPatients for a single character… » et « keeps the docs-today list under the threshold… » ;
    M2 `catchError` replacé après le `switchMap` : rouge « keeps searching after a failed search… » ; M3 panne rendue
    comme vide (`catchError(() => of([]))`) : rouges « keeps searching… » et « renders the failure message, never
    « Aucun patient »… ». « calls searchPatients from two characters on » est un garde de non-régression (vert avant).
  - weda2 `patient-search.component.spec.ts` (2 tests ajoutés) — M1 seuil retiré : rouge « une lettre, même entourée
    d'espaces : aucune recherche, aucun message d'échec ». « deux lettres : la recherche part » : garde (vert avant).
- E2E-PATIENT-006 v1 (catalogue api-mail avant les tests, `ScenarioCatalogTests` 19/19, `yaml.safe_load` ok) :
  `Client/Mobile/e2e/specs/functional.spec.ts` et `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`,
  `tsc` vert sur les deux suites. Signal positif avant l'absence (relecture des patients du jour par le flux de saisie,
  `negatif-a-delai-fixe`), journal des requêtes prouvé capable de voir `patients/search` (`precondition-du-negatif`).
- Local build / test : client-mobile build ✓, 2405 tests ✓ ; client-angular build ✓, `nx run-many -t test` 12/12 ✓ ;
  api-mail : voir ci-dessous
- Passe qualité (/simplify, 4 relectures) :
  - Applied & committed : client-mobile (`distinctUntilChanged` après le seuil : la liste du jour n'est plus redemandée
    tant que la saisie reste sous le seuil) ; client-angular (commentaire SCSS ANG-56 remis au-dessus de sa règle)
  - Écartés : constante de seuil partagée avec la boîte de rattachement (hors diff ; la DoD demande la constante locale
    comme dans la boîte de dialogue) ; fusion des deux sujets mobile et `tap` d'erreur (s'écarter de la forme de task-476
    rendrait la fusion plus coûteuse) ; « hors périmètre » des points 2-3 mobile (exigés par la DoD)
  - Skipped (contract/excluded) : aucun
- Conventions : `conventions/e2e.md` (trou du filet, seuil de saisie prouvé sous le seuil), `conventions/angular.md`
  (`catcherror-dans-le-switchmap`, occurrence 2)
- Preuve e2e de E2E-PATIENT-006 (banc `node e2e/mss-e2e/run.mjs --serve-only`, monté **avec** la mutation en place,
  marqueur `MUTATION-538` compté à 1 dans chaque client et lu dans les chunks servis de weda2) : mutation « seuil retiré »
  → **rouge sur les deux clients**, sur l'assertion visée (« une lettre redemande les patients du jour, pas une
  recherche » : reçu `…/api/v1/Patients/search?lastName=P`). Restauré (marqueur 0, absent des chunks servis) → **vert
  sur les deux clients** (`--grep E2E-PATIENT-006`). Deux ajustements avant le vert, sans toucher la partie prouvée
  rouge : attente que le serveur connaisse la fiche PAT-TROIS (créée par l'analyse, comme E2E-PATIENT-003), et nom relu
  sans espaces de fin (`"PAT-TROIS "`, `"DOMINIQUE "` servis tels quels par le seed).
- Commits e2e ajoutés : client-mobile 0fbc8142, client-angular bebb5630 — test(e2e): E2E-PATIENT-006 — attendre la fiche
  PAT-TROIS, nom relu sans espaces de fin
- Local build / test : api-mail build ✓, suite complète ✓ (domain 389, infrastructure 757, api 1485, application 4644,
  integration 1545 — 0 échec) ; client-mobile build ✓ + 2405 ✓ ; client-angular build ✓ + 12/12 ✓ (après la passe
  qualité). Les derniers commits ne touchent que les specs e2e (hors build et hors tests unitaires) : `tsc` des deux
  suites ✓, ESLint 0 erreur.
- DOD self-check : 7/9 vérifiables faits (build/tests, tests unitaires mobile et weda2 vus rouges, scénario catalogué
  et prouvé rouge puis vert, `data-testid` indication et échec, conventions e2e et angular) ; textes en dur en français
  (convention `fr-hardcode`) ; `/e2e` vert : à l'étape `/e2e`.
- Arbitrage pour la PR : la PR client-mobile #156 (task-476) et celle-ci modifient le même composant de la même façon ;
  la seconde mergée se synchronise par `git merge origin/develop` (conflit attendu, contenu identique sur les lignes
  communes).
- Green marked : api-mail, client-mobile, client-angular (`Tools/green/green.py`)
- Next step : /review task-538 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `18812485`, client-mobile `0fbc814`, client-angular `bebb5630`
- Relecteur : sous-agent `reviewer` (indépendant). Serena : non sollicité (deux composants localisés par leur chemin), repli git grep (4 recherches).
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14 champs lus absents de origin/develop, lecture tolérante) ; client-angular aucun impact (avertissement : 13 champs, lecture tolérante).
- Règle 1b (côté frontend, le scénario e2e est le test d'intégration du parcours) :

  | Comportement | Test | Preuve rouge |
  |---|---|---|
  | Une lettre : aucune requête `patients/search`, indication visible, aucun message d'échec (mobile, weda2) | E2E-PATIENT-006 | mutation « seuil retiré », rouge sur les deux clients |
  | Nom complet : fiche servie et affichée | E2E-PATIENT-006 | garde |
  | Après une panne, la recherche suivante repart (mobile) | test unitaire | mutation M2 |
- DoD, clause scénario : E2E-PATIENT-006 v1 au diff du catalogue, `scenario('E2E-PATIENT-006', 1)` dans les deux suites.

#### Suggestions (non bloquantes, pour la PR)
- Mobile `patient-search.component.ts:82` : `distinctUntilChanged` conservé, que la PR de task-476 (#156) retire. À la fusion des deux PR, garder le `map` du seuil et trancher le sort de `distinctUntilChanged` (le contenu n'est pas identique sur cette ligne, contrairement à ce que disait le Develop log).
- weda2 `clearSearch()` / `selectPatient()` remettent `searchText` à vide sans passer par `searchSubject` : retaper le même nom est filtré par `distinctUntilChanged`. Défaut antérieur à ce diff, à traiter par une task à part.

#### Arbitrage humain (pour la PR)
- Ordre de merge avec task-476 (PR client-mobile #156, même composant) : la seconde PR mergée se synchronise par `git merge origin/develop` et résout le conflit sur le flux de saisie.

## Sonar log

Sonar : skipped — aucun fichier analysé par Sonar (api-mail ne change que `e2e/scenarios.yml`, règle du 2026-11-19). Pas de KPI : la PR api-mail le dit.

## Lint log

- `/lint-angular` : `nx affected -t lint --base=origin/feature/nova-mss-weda-integration --projects=tag:scope:mss` → 0 erreur au premier passage (4 tâches vertes). Aucune correction, aucun commit ; build + tests inchangés depuis `/develop` (vert marqué).

## Lint mobile log

- `/lint-mobile` : `npm run lint` → « All files pass linting » au premier passage. Aucune correction, aucun commit ; build + tests inchangés depuis `/develop` (vert marqué).

## E2E log

Socle + 1 scénario créé — E2E-PATIENT-006.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 27 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 24 s |

- Phases : mobile — montage 86 s (build 15, reset 1, apphost 30, seed 40), suite 52 s, parité 1 s, démontage 2 s ;
  angular — backend 86 s, suite 57 s, parité 1 s
- Périmètre : `socle,E2E-PATIENT-006` (scope.txt, identique dans les deux `*-lane.json`)
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (les deux specs fonctionnelles sont modifiées)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)


**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-006 | 1 | headless | Une seule lettre ne lance pas la recherche de patients, deux lettres la lancent | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Validation finale — APPROVED

- Aucun commit depuis l'approbation (HEAD = SHA approuvés) : pas de diff à relire.
- Fusion des branches d'intégration (task-535 mergée entre-temps, fichier HPRIM, sans recouvrement) : build + suites
  rejoués après fusion, tous verts — api-mail (domain 389, infrastructure 757, api 1485, application 4644,
  integration 1545), client-mobile build + 2415, client-angular build + 12/12. Vert marqué par /review.
- DoD : vérifiée (build/tests, tests unitaires vus rouges, scénario E2E-PATIENT-006 v1 au catalogue et dans les deux
  suites, prouvé rouge puis vert, `data-testid`, conventions e2e et angular, `/e2e` vert). Observations du médecin :
  Manual Test Plan, à la recette.
- E2E : `**E2E : vert**`, socle + E2E-PATIENT-006, deux rapports exécutés, périmètre `socle,E2E-PATIENT-006`.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/414 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/158 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12571 — label `awaiting-human-merge` (cible feature/nova-mss-weda-integration)

## Merged

Merge du 2026-12-16, **forcé par l'humain** malgré la nuit e2e rouge du 2026-12-16 (E2E-BIO-002, E2E-BIO-008 —
`nightly.py merge-check` code 1). Cette task ne porte pas `**Corrige la nuit**` (elle ne corrige pas la nuit).
Mergée seule, comme le permet la décision humaine du 2026-12-16 (seuil de deux lettres sans effet sur l'API d'avant
task-472) ; task-472 reste ouverte et sa recette se fera sur `develop`, qui porte désormais task-538.

- `api-mail` #414 → squash `8c1c064f` (catalogue fusionné vérifié sans clé en double)
- `client-mobile` #158 → squash `2bad1321`
- `client-angular` PR 12571 → squash `f5c3ba82` sur `feature/nova-mss-weda-integration`
- Branches distantes supprimées sur les trois dépôts ; pas de branche locale sur le poste (task codée sur forge-2).
