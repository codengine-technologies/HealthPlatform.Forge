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
| **Total cycle** | | **1 min 05 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
