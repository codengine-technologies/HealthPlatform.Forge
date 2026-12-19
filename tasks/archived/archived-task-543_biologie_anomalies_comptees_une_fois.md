# todo-task-543.md — Biologie : les anomalies comptées une fois

**Repos**: api-mail, client-angular
**Couloir**: forge-2
**Reprises**: 1
**Synchronisations**: 1
**Dependencies**: aucune
**Epic**: E028

> **Origine.** Demande humaine du 2026-12-17, même analyse que task-542 : **« une information ne s'affiche qu'une
> fois »**. Décision du même jour : trois tâches, la biologie à part (celle-ci), à côté de la vue email du poste
> (task-542) et du mobile (task-544).
>
> **Cadre fixé par l'humain le 2026-12-17** : « On ne doit rien perdre comme fonctionnalité, ce n'est que de
> l'optimisation de l'affichage pour réduire la charge visuelle et permettre au médecin de se concentrer sur
> l'information médicale. » Et : « Pour le reste on ne change rien » — la barre d'un document PDF garde son nom de
> fichier et son téléchargement.
>
> Analyse : `Docs/audits/messagerie-ux-vue-email-une-information-une-fois-20261217.md`, § 3.4.

## Objectif

En tant que médecin qui lit un compte rendu de biologie dans weda2, je veux que le nombre d'anomalies soit écrit une
seule fois là où je regarde, pour aller droit aux valeurs.

Aujourd'hui, sur l'onglet Biologie ouvert, ce nombre est écrit sur l'onglet, dans la barre et sur chaque section, à
côté d'un bouton « Hors norme » qui porte la même icône d'alerte, alors que les lignes anormales sont déjà
surlignées.

**Aucune fonctionnalité ne disparaît** : le filtre « Hors norme », « Tout déplier », le pliage des sections et des
documents, les valeurs et leur mise en évidence ne changent pas. Aucune règle du serveur ne change.

### Ce qui est établi (code relu le 2026-12-17, branche `feature/nova-mss-weda-integration`)

- `ui/biology/biology.component.html`, barre d'outils :
  - « N analyses » (`biology-stat-total`) ;
  - le nombre de valeurs anormales suivi d'une icône d'alerte (`biology-stat-abnormal`), affiché s'il est supérieur
    à zéro ;
  - le bouton « Hors norme » (`biology-toggle-abnormal`, `aria-pressed`), toujours affiché, avec la même icône ;
  - le bouton « Tout déplier » / « Réduire » (`biology-toggle-expand-all`).
- Chaque section (`biology-section-toggle`) écrit son nom, son nombre d'analyses, et son nombre d'anomalies avec
  l'icône d'alerte, qu'elle soit pliée ou dépliée.
- `mail-body.component.html` : l'onglet Biologie (`mail-tab-biology`) porte « N anomalies »
  (`mail-tab-biology-abnormal-count`), qu'il soit actif ou non.
- Aucun parcours e2e ne lit ces compteurs ni le filtre « Hors norme », sur aucun des deux clients.

### Règles

1. **« N analyses » quitte la barre.** Chaque section donne son nombre d'analyses ; le total n'aide pas à lire.
2. **Le nombre d'anomalies et le filtre deviennent un seul bouton : « Hors norme · N ».**
   - N est le nombre affiché aujourd'hui par `biology-stat-abnormal`. Sans anomalie, le bouton s'écrit « Hors
     norme », comme aujourd'hui.
   - Le bouton garde son `data-testid` (`biology-toggle-abnormal`), son `aria-pressed` et son comportement.
   - Nom accessible : « Afficher seulement les N valeurs hors norme » ; une fois actif, « Afficher toutes les
     valeurs ».
   - La pastille `biology-stat-abnormal` disparaît.
3. **L'onglet Biologie n'écrit « N anomalies » que lorsqu'un autre onglet est affiché.** Sur l'onglet Biologie
   ouvert, le bouton de la barre le dit. Sur un autre onglet, la pastille de l'onglet est le seul repère : elle reste.
4. **Une section dépliée n'écrit plus son nombre d'anomalies** : ses lignes surlignées le montrent. Une section pliée
   le garde, c'est alors le seul repère. Le nombre d'analyses de la section reste dans les deux cas.
5. **Ne changent pas** : « Tout déplier » / « Réduire » ; l'en-tête de chaque document quand il y en a plusieurs
   (titre, patient, date) ; « Résultats partiels » ; les lignes de résultat (nom, code, « partiel », valeur, valeur
   secondaire, interprétation) ; la mise en évidence des seules valeurs signalées par le laboratoire (task-392) et
   la distinction anomalie / critique (task-467) ; la mention « Rattaché » d'un onglet de document ; la barre d'un
   document PDF (nom du fichier, bascule PDF / vue structurée, « Télécharger ») ; la vue HPRIM.
6. Le libellé du patient au-dessus des résultats est traité par task-542 (règle 17). Cette tâche n'y touche pas.

### Rien n'est perdu

| Aujourd'hui | Après |
|---|---|
| Barre : « N analyses » | retiré : chaque section donne son nombre d'analyses |
| Barre : nombre d'anomalies et icône | dans le bouton « Hors norme · N » |
| Barre : bouton « Hors norme » | gardé, il porte le nombre |
| Barre : « Tout déplier » / « Réduire » | gardé |
| Onglet Biologie : « N anomalies » | gardé quand un autre onglet est affiché ; retiré sur l'onglet ouvert |
| Section : nom, nombre d'analyses | gardé |
| Section : nombre d'anomalies | gardé pliée ; retiré dépliée |
| Documents, « Résultats partiels », lignes de résultat, « Rattaché », barre PDF, HPRIM | gardé |

Identifiants de test retirés avec leur élément : `biology-stat-total`, `biology-stat-abnormal`.

### Parcours e2e (catalogue `Api/Mail/e2e/scenarios.yml`)

- **E2E-BIO-011, v1, nouveau** — « Le filtre « Hors norme » compte les anomalies une fois ». Sur `cr-bio-hprim`
  (un potassium signalé « H » par le laboratoire, une glycémie hors de ses bornes sans indicateur, une créatinine
  partielle) : la barre de la vue Biologie porte « Hors norme · 1 », et n'écrit ce nombre nulle part ailleurs sur
  l'onglet ouvert. Le bouton ne laisse que le potassium ; un second clic rend toutes les valeurs.
- Clients : `angular: requis`, `mobile: requis`.

> **Arbitrage humain à confirmer avant `/start`** (décision de l'humain seul, catalogue e2e). Le mobile ne reçoit ce
> bouton qu'avec task-544. E2E-BIO-011 porte donc une **divergence temporaire `mobile`** : raison « le mobile adopte
> le bouton « Hors norme · N » avec task-544 », tâche `task-544`. Sans cet accord écrit ici, `/develop` n'écrit
> aucune divergence et s'arrête (`questions/task-543.md`).
>
> **Accordé par l'humain le 2026-12-17** (décision humaine, via pilote-forge) : divergence temporaire `mobile` d'E2E-BIO-011, raison « le mobile adopte le bouton « Hors norme · N » avec task-544 », tâche `task-544`.

Restent verts sans changer de version : E2E-BIO-003, E2E-BIO-008, E2E-BIO-009, E2E-BIO-010.

### Travail en parallèle de task-542

Les deux tâches peuvent tourner en même temps. Elles touchent le même gabarit `biology.component.html` à des endroits
différents (task-542 : le libellé du patient ; celle-ci : la barre et les sections), et le même catalogue e2e.

### Hors périmètre

- Le reste de la vue email : task-542. L'application mobile : task-544.
- Le contenu médical, son ordre, ses seuils, sa mise en évidence.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur) ; api-mail inchangé hors catalogue e2e.
- [ ] Tests pass : `nx test mss-lib`, `nx test weda2` (0 échec) ; `ScenarioCatalogTests` d'api-mail verts.
- [ ] Aucun fichier modifié sous `Api/Mail/src`.
- [ ] Tests de composant de la vue Biologie, chacun vu rouge :
      - plus de « N analyses » dans la barre ;
      - le bouton s'écrit « Hors norme · 3 » pour 3 anomalies, « Hors norme » sans anomalie ; plus de pastille
        `biology-stat-abnormal` ;
      - le bouton filtre comme aujourd'hui, `aria-pressed` suit, et son nom accessible change avec son état ;
      - une section pliée porte son nombre d'anomalies, la même section dépliée ne le porte plus ; son nombre
        d'analyses est présent dans les deux cas ;
      - « Tout déplier » et le pliage d'un document fonctionnent comme aujourd'hui.
- [ ] Tests de composant du corps, chacun vu rouge : sur l'onglet Biologie ouvert, pas de « N anomalies » sur
      l'onglet ; sur un autre onglet, « N anomalies » est sur l'onglet Biologie.
- [ ] **Rien n'est perdu** : un test par ligne « gardé » de la table trouve l'élément à sa place.
- [ ] Les identifiants de test retirés sont exactement `biology-stat-total` et `biology-stat-abnormal`.
- [ ] Libellés en français, écrits comme les libellés existants du module MSS (pas de ngx-translate).
- [ ] Scénario E2E-BIO-011 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il est requis
      (weda2), vu rouge puis vert ; divergence temporaire `mobile` déclarée vers `task-544`, **si l'humain l'a
      accordée**.
- [ ] E2E-BIO-003, E2E-BIO-008, E2E-BIO-009 et E2E-BIO-010 verts sur weda2.
- [ ] Mesure (règle d'or 5), dans le `## Develop log`, sur le compte rendu de référence, avant et après : nombre de
      fois où le nombre d'anomalies est écrit sur l'onglet Biologie ouvert, sections dépliées.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`.
- Données : un compte rendu de biologie de plusieurs sections, avec au moins 3 valeurs anormales dans deux sections ;
  un compte rendu sans anomalie ; un mail qui porte un compte rendu de biologie et un autre document.

1. Ouvrir le compte rendu aux 3 anomalies, onglet Biologie. La barre porte « Hors norme · 3 » et « Tout déplier » ;
   elle n'écrit plus « N analyses ». L'onglet Biologie ne porte pas « 3 anomalies ».
2. Cliquer « Hors norme · 3 » : seules les 3 valeurs anormales restent. Recliquer : toutes reviennent.
3. Plier une section qui contient des anomalies : son en-tête affiche leur nombre. La déplier : le nombre disparaît,
   les lignes surlignées restent.
4. Passer sur l'onglet de l'autre document : l'onglet Biologie porte « 3 anomalies ». Revenir : il ne le porte plus.
5. Ouvrir le compte rendu sans anomalie : le bouton s'écrit « Hors norme », sans nombre.
6. Ouvrir un document PDF : sa barre montre toujours le nom du fichier, la bascule et « Télécharger ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : biologie médicale reçue en médecine de ville, par la messagerie MSSanté du cabinet.
- **Vague Ségur** : hors Ségur — ergonomie de la lecture, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune identité affichée, ajoutée ni retirée par cette tâche.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées.
- **Interop CI-SIS** : aucune — les résultats (CDA, HPRIM) sont lus comme aujourd'hui, rien n'est transformé.
- **Tracé PGSSI-S** : aucun acte nouveau (affichage seul).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun changement — les codes d'interprétation du laboratoire et les codes LOINC sont
  lus comme aujourd'hui, et le calcul du nombre d'anomalies ne change pas.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → develop @23b8a5ce ;
> `client-mobile` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → develop @2c1bc227 ;
> `client-angular` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → feature/nova-mss-weda-integration @e5cd65be.

- `api-mail` (pushed) : feat/hpf-task-543-biologie-anomalies-comptees-une-fois — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-543-biologie-anomalies-comptees-une-fois
- `client-angular` (pushed, TFS) : feat/hpf-task-543-biologie-anomalies-comptees-une-fois — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-543 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 53 s | — | — | — | — |
| /develop | ok | 15 min 38 s | 4 (2 min 40 s) | 10 (24 min 13 s) | — | api-mail 1B/3T, client-angular 3B/7T, synchronisation 1 |
| /review-code | ok | 3 min 27 s | — | — | — | revue de la synchronisation 1 |
| /sonar | skipped | 7.7 s | — | — | — | synchronisation : la fusion est le seul code nouveau |
| /lint-angular | ok | 26 s | — | — | — | synchronisation 1 : 0 erreur |
| /lint-mobile | skipped | 1.0 s | — | — | — | client-mobile non touché |
| /e2e | ok | 4 min 25 s | — | — | — | e2e ×4 (5 min 55 s), synchronisation 1 : socle + 11, vert |
| /review | ok | 1 min 38 s | 1 (1 min 02 s) | 1 (27 min 22 s) | — | api-mail 1B/1T, validation finale après synchronisation 1 |
| /tech-writer | ok | 41 s | — | — | — | — |
| **Total cycle** | | **27 min 20 s** | **5 (3 min 43 s)** | **11 (51 min 36 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×2 (49 s), restore ×1 (47 s)

## Develop log

- Repos touched : client-angular, api-mail (catalogue e2e seul — aucun fichier sous `Api/Mail/src`)
- DTOs published : no DTO change — Interop published : no interop change
- Contrat : aucun changement d'api-mail hors catalogue, `contract_impact.py` sans objet
- Serena : non utilisé (périmètre de deux gabarits, localisés par `git grep` : `biology.component.*`, `mail-body.component.*`)
- Commits :
  - client-angular : 5bce5a29 feat(mss): biologie — le nombre d'anomalies écrit une fois, dans « Hors norme · N »
  - api-mail : a0112a1c test(e2e): E2E-BIO-011 — le filtre « Hors norme » compte les anomalies une fois
- Ce qui change (weda2) :
  - barre : « N analyses » et la pastille `biology-stat-abnormal` retirées ; le bouton `biology-toggle-abnormal`
    s'écrit « Hors norme · N » (« Hors norme » sans anomalie), garde `aria-pressed` et son comportement ; nom
    accessible « Afficher seulement les N valeurs hors norme » (singulier pour 1 : « … la valeur hors norme » ;
    « … les valeurs hors norme » sans anomalie), « Afficher toutes les valeurs » une fois actif. Le `title` suit.
  - section : le nombre d'anomalies (`biology-section-abnormal-count`, nouvel identifiant) n'est écrit que pliée ;
    le nombre d'analyses (`biology-section-count`, nouvel identifiant) reste dans les deux cas.
  - onglet Biologie : `mail-tab-biology-abnormal-count` n'est rendu que si un autre onglet est affiché.
  - SCSS : styles morts `__toolbar-stats` / `__stat-badge` retirés, barre alignée à droite (`flex-end`) comme
    l'étaient ses boutons. Calcul `totalValues()` du composant retiré (plus lu) ; celui des documents et sections reste.
  - Identifiants de test retirés : exactement `biology-stat-total` et `biology-stat-abnormal` (aucun test e2e ni spec
    ne les lisait, recherche sur les deux clients).
- Tests de composant (vus rouges sur le code d'avant, 6 rouges, puis verts) :
  - `biology.component.anomalies.spec.ts` : plus de « N analyses » ; « Hors norme · 3 » / « Hors norme » sans
    pastille ; filtre, `aria-pressed` et nom accessible (+ singulier) ; section pliée / dépliée ; « Rien n'est
    perdu » : « Tout déplier » / « Réduire », en-tête et pliage des documents (titre, date), « Résultats partiels »,
    « partiel », lignes (code, interprétation, valeur), mise en évidence des seules valeurs signalées.
  - `mail-body.component.spec.ts` : « N anomalies » absent de l'onglet Biologie ouvert, présent sur un autre onglet
    (rouge : `expected 'Biologie2 anomalies' not to contain 'anomalie'`). « Rattaché » : test existant inchangé et
    vert. Barre PDF et HPRIM : gabarit `docBody` non modifié, tests HPRIM existants verts.
- E2E-BIO-011 v1 (catalogue api-mail + `functional.e2e.ts` weda2, `@E2E-BIO-011`, version 1) :
  - rouge sur le code d'avant (5 fichiers de weda2 remis à HEAD, banc monté sur ce code, `E2E_SCOPE=socle,E2E-BIO-011`) :
    `le bouton porte le nombre d’anomalies` — attendu `/^\s*Hors norme · 1\s*$/`, reçu « Hors norme », rouge aussi
    au retry ; socle vert. Code restauré (marqueur `task-543` compté à 1 dans chaque fichier) avant le vert.
  - vert de bout en bout : `E2E_SCOPE=socle,E2E-BIO-011,E2E-BIO-003,E2E-BIO-008,E2E-BIO-009,E2E-BIO-010` — suite
    verte, parité verte, 7 verts, 0 flaky (BIO-003, 008, 009, 010 verts sans changer de version).
  - identifiant libre vérifié sur `origin/develop` et toutes les branches ouvertes d'api-mail.
  - catalogue relu (`yaml.safe_load`) et `ScenarioCatalogTests` verts (20/20).
  - `npx tsc --noEmit -p e2e/mss-e2e/tsconfig.json` vert ; ESLint 0 erreur sur les fichiers touchés.
  - **Divergence `mobile` non posée** au premier passage : l'accord humain n'était pas écrit (voir `questions/task-543.md`).
- Mesure (règle d'or 5), compte rendu HPRIM de référence (potassium « H », glycémie hors bornes sans indicateur,
  créatinine partielle), onglet Biologie ouvert, sections dépliées : le nombre d'anomalies est écrit **3 fois avant**
  (onglet, pastille de la barre, en-tête de section), **1 fois après** (le bouton « Hors norme · 1 »). Mesure faite par
  un rendu du corps du mail sur le code d'avant puis d'après (spec jetable, supprimée).
- Local build / test : `nx build weda2` vert ; `npm test` (12 projets) vert ; `nx test mss-lib`, `nx test weda2` verts ;
  api-mail : `ScenarioCatalogTests` verts (suite complète non jouée : seul le catalogue change).
- Passe qualité (/simplify) : client-angular — no simplification applied ; api-mail — catalogue seul, rien à simplifier.
- Green marked : client-angular (5bce5a29). api-mail non marqué (suite complète non jouée).
- DOD self-check : tout vérifiable fait, sauf la divergence temporaire `mobile` d'E2E-BIO-011, en attente de
  l'accord humain.
- Arrêt sur `questions/task-543.md` (arbitrage humain demandé par la task).

### Reprise de l'étape après arbitrage (2026-12-18)

- Décision humaine du 2026-12-17 (encadré du task file, `questions/task-543.md` Résolu) : divergence temporaire
  `mobile` d'E2E-BIO-011 accordée.
- api-mail : a99407a4 test(e2e): E2E-BIO-011 — divergence temporaire mobile vers task-544 — bloc `divergences:
  mobile: { raison, tache: task-544 }` ; catalogue relu (`yaml.safe_load`), `ScenarioCatalogTests` verts (20/20).
- client-angular inchangé depuis 5bce5a29 (vert marqué). `**Reprises**` inchangé : ce n'est pas une reprise de revue.
- Next step : /review task-543 --code

### Reprise 1 après /review

- client-angular : a36be0c4 fix(mss): biologie — une section pliée de l'onglet Biologie reste pliée ; E2E-BIO-011 lit le
  nombre de la section pliée ; barre PDF testée.
- **B1** (négatif de section sans précondition) : E2E-BIO-011 plie la section du potassium (`aria-expanded` lu à
  `true` d'abord), lit son `biology-section-abnormal-count` « 1 » et l'absence du potassium, la redéplie, puis affirme
  l'absence du nombre sur les sections dépliées. Preuve par mutation (`<!-- MUTATION-B1 -->`, condition
  `abnormalCount() > -1 || !isSectionExpanded(…)`, marqueur compté à 1, puis 0 après restauration) : rouge sur
  « une section dépliée n'écrit pas son nombre d'anomalies » (attendu 0, reçu 1), au retry aussi ; socle vert.
  - Deux essais de mutation invalides, consignés : (1) `String('…')` dans le gabarit ne compile pas (global absent des
    gabarits Angular) → « weda2 (nx serve) n'est pas prêt après 480 s » ; mutation réécrite avec un membre du composant,
    compilée par `nx build weda2` avant de jouer. (2) rouge sur « la section du potassium est dépliée » : défaut du
    test (`filter({ has: potassium })` avec un locator tiré de `view`, évalué relativement à la section) → réécrit en
    `filter({ hasText: 'Potassium' })` ; consigne `filtre-has-relatif` ajoutée à `conventions/e2e.md`.
  - **Trou du filet découvert par la preuve** (3e essai, rouge sur « pliée, la section cache le potassium ») : sur
    l'onglet Biologie du mail, une section pliée se redépliait aussitôt (« Réduire » sans effet non plus).
    `medicalDocumentsWithBiology` (getter de `mail-body`) rendait un nouveau tableau à chaque détection de
    changements, et les `linkedSignal` de pliage de `mss-biology` repartaient de « tout déplié ». Défaut antérieur à la
    task, mais il rendait la règle 4 invisible au médecin et le Manual Test Plan (étape 3) infaisable. Correctif : liste
    mise en cache par tableau source (`WeakMap`, comme `singleDocumentLists`). Test de composant
    « plie une section de l'onglet Biologie, qui reste pliée et garde son nombre d'anomalies » vu rouge
    (`aria-expanded` resté à `true`), vert après. Autres hôtes de `mss-biology` vérifiés stables (`computed` de la
    modale patient, `biologyOf`). Préventions : `conventions/angular.md` « liste-recreee-par-un-getter », ligne
    « Trous du filet » de `conventions/e2e.md`.
- **B2** (barre PDF sans test) : test de conservation « garde le nom du fichier, la bascule PDF / vue structurée et
  « Télécharger » » (nom du fichier, boutons PDF / CDA structuré et `aria-selected`, « Télécharger » appelle
  `downloadAttachment` avec le fichier). Vert d'emblée ; preuve par mutation (`<span>Télécharger</span>` →
  `MUTATION`) : rouge `expected 'MUTATION' to be 'Télécharger'`, restauré.
- Relecture du correctif comme correctif : `medicalDocumentsWithBiology` n'a qu'un autre lecteur, `biologyAbnormalCount`
  (même liste, même résultat) ; le cache suit la référence de `content.medicalDocuments`, donc un mail suivant (nouveau
  tableau) redéplie tout comme avant (`expandedByDefault`).
- E2E vert : `E2E_SCOPE=socle,E2E-BIO-011,E2E-BIO-003,E2E-BIO-008,E2E-BIO-009,E2E-BIO-010` — 7 verts, 0 flaky, parité verte.
- `nx build weda2` vert, `npm test` vert (12 projets) ; ESLint 0 erreur ; `tsc` e2e vert ; prettier conforme.
- Passe qualité : no simplification applied. Green marked : client-angular (a36be0c4).
- Next step : /review task-543 --code

### Synchronisation 1

`/develop task-543 --synchro`, sur le poste, le 2026-12-19 (choix de l'humain après le refus de `/merge`).

| Dépôt | tête avant fusion | base avant fusion | fusion | après fusion |
|---|---|---|---|---|
| api-mail | `a99407a4` | `23b8a5ce` | `95a65645` | — |
| client-angular | `a36be0c4` | `e5cd65be` | `556bc23c` | `8938f983` (test adapté, voir plus bas) |

- **api-mail** : fusion d'`origin/develop` sans conflit (task-470 `b093d4f9`, task-542 `46c8fcb1`).
- **client-angular** : fusion d'`origin/feature/nova-mss-weda-integration` (task-470 `53d8f055`, task-542 `f711f3a4`),
  deux fichiers en conflit, résolus en gardant les deux côtés :
  - `mail-body.component.html` : la garde de task-543 `&& !isShowingBiology` sur le badge « N anomalies » de l'onglet
    Biologie, dans la mise en forme de task-542 (mêmes libellés, même `data-testid`) ;
  - `biology.component.html`, trois blocs. Le côté intégration n'y faisait que reformater (vérifié par
    `diff -w` base / intégration). Gardé de task-543 : le bloc `biology__toolbar-stats` retiré (le nombre n'est écrit
    qu'une fois, dans le bouton « Hors norme · N »), le `title` statique du bouton retiré (le `[title]` dynamique
    reste), `data-testid="biology-section-count"` et le compte d'anomalies d'une section masqué quand elle est
    dépliée (`biology-section-abnormal-count`). Gardé de task-542 : la mise en forme et l'entrée `patientInHeader`
    (fusionnée sans conflit).
- **Conflit sémantique trouvé par la suite** : task-470 fait demander le PDF d'un document par l'identifiant de sa pièce
  (`downloadMedicalDocumentPdf(dossier, uid, pdfAttachmentGuid)`), plus par son nom. Le test de conservation de task-543
  (« garde le nom du fichier, la bascule PDF / vue structurée et « Télécharger » ») attendait encore
  `downloadAttachment('INBOX', 1, 'compte-rendu.pdf')` : rouge après fusion. Adapté au contrat de task-470
  (`pdfAttachmentGuid` dans le document du test, appel du bouton compté après `mockClear`, `downloadAttachment` jamais
  appelé), dans le commit `8938f983`. Preuve par mutation : `(click)="downloadPdf(doc)"` → `(click)="0"`, rouge
  `expected "vi.fn()" to be called with arguments: [ 'INBOX', 1, 'guid-pdf' ]`, restauré, vert (26/26).
- Le même commit retire un `import { of } from 'rxjs'` en double, né de la fusion (chaque côté avait ajouté le sien).
- Vérifications :
  - api-mail : build 0 avertissement, 0 erreur ; tests 9 108 réussis, 0 échec, 17 ignorés (intégration 11 min 35 s).
  - client-angular : `npm ci`, `npm run build` vert. `npm test` lancé depuis Git Bash : rouge en bloc (2 023 échecs,
    `ngModule`), l'artefact connu du lanceur (lecteur `d:` en minuscule). Rejoué via PowerShell : un seul vrai rouge,
    le test ci-dessus. Après correction, `nx run-many -t test` via PowerShell : 12 projets verts (mss-lib 223 fichiers).
- Vert marqué : api-mail `95a65645`, client-angular `8938f983`. Poussé sur les deux dépôts.
- Serena : non utilisé (résolution de gabarits ; appelants de `downloadPdf` lus dans le gabarit), `git grep`.
- Next step : /review task-543 --code (revue de la résolution)

## Code Review Summary

### Passage 1 (revue anticipée, 2026-12-18) — CHANGES REQUESTED

- Relecteur : sous-agent `reviewer` (indépendant). Serena : utilisé (3 recherches : `isShowingBiology`,
  `abnormalCount`, `BiologyComponent`), complété par `git grep` (gabarits, specs e2e, `totalValues()`).
- Contrats (`contract_impact.py check`, 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Règle 1b : aucun endpoint touché (catalogue seul côté api-mail). Côté frontend, E2E-BIO-011 : bouton « Hors norme · 1 »
  vu rouge sur le code d'avant ; pastille de l'onglet absente / présente selon l'onglet ; filtre affirmé ; négatif de
  section **sans précondition (B1)**.
- DoD, clause e2e : E2E-BIO-011 v1 dans le diff du catalogue, test `@E2E-BIO-011` version 1, divergence `mobile` vers
  task-544 conforme à l'accord humain.
- Règles 1 à 6 appliquées ; `totalValues()` retiré sans autre appelant ; libellés FR ; LF conservé. Prettier : 4 fichiers
  déjà non conformes sur la branche d'intégration (non imputable, `/lint-angular`).

#### À corriger par la reprise

- **B1** — `front/e2e/mss-e2e/specs/functional.e2e.ts` (E2E-BIO-011, négatif `biology-section-abnormal-count`) : absence
  affirmée sans jamais voir l'élément rendu (`precondition-du-negatif`). Plier la section du potassium, lire son nombre
  « 1 », la redéplier, puis l'absence ; preuve par mutation (retirer `!isSectionExpanded(...)` de
  `biology.component.html`) qui fait tomber l'assertion d'absence.
- **B2** — DoD « Rien n'est perdu » : la barre d'un document PDF n'a pas de test (nom du fichier, bascule PDF / vue
  structurée, « Télécharger »). Ajouter un test de composant de conservation sur un document `hasExternalPdf: true`.

#### Arbitrage humain

- (non bloquant, à signaler au HAG) Sur un résultat HPRIM, l'onglet du document affiche aussi `mss-biology` : sa barre
  change comme celle de l'onglet Biologie (« N analyses » retiré), et le nombre y est écrit deux fois (pastille de
  l'onglet Biologie, gardée par la règle 3, et bouton « Hors norme · N »). Conforme à la lettre des règles 1 et 3 ;
  recommandation de la forge : garder tel quel (composant partagé, rien de perdu).

### Passage 2 (revue anticipée, 2026-12-18) — APPROVED

- approved at : api-mail `a99407a4` ; client-angular `a36be0c4`.
- Relecteur : sous-agent `reviewer`. Serena : utilisé (1 recherche, `find_referencing_symbols` sur
  `medicalDocumentsWithBiology`), complété par `git grep` (gabarits, mutations en place, hôtes de `mss-mail-body`).
- Contrats (`contract_impact.py check`, 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Diff de la reprise relu d'abord : le cache de `medicalDocumentsWithBiology` ne fige rien (tout chemin de mise à
  jour du contenu recrée le tableau ; aucune mutation en place) ; seul autre lecteur `biologyAbnormalCount`, inchangé.
- B1 corrigé (précondition + mutation consignée, rouge sur l'assertion visée) ; B2 corrigé (barre PDF testée, mutation
  consignée). Aucune récidive.
- Règle 1b : aucun endpoint ; E2E-BIO-011 v1 couvre barre, onglet, section pliée / dépliée, pliage qui tient, filtre.
- ⚠️ Suggestions (non bloquantes) : `foldedToggle` (E2E-BIO-011) désigne « la section pliée qui porte un nombre »,
  juste tant que le seed `cr-bio-hprim` n'a qu'une anomalie ; un changement de contenu du même mail (rattachement,
  acquittement) redéplie les sections, comportement d'avant la task, cohérent avec `expandedByDefault`.
- Arbitrage humain non bloquant du passage 1 (vue HPRIM du document) : toujours à signaler au HAG.

### Passage 3 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-19) — CHANGES REQUESTED

`/merge task-543 --i-tested` a été refusé (garde 5, `questions/merge-task-543.md`) : la branche client-angular ne
fusionne plus avec sa branche d'intégration depuis le merge de task-542. L'humain a choisi le 2026-12-19 de lancer la
synchronisation sur le poste, par `/develop task-543 --synchro`.

- **client-angular** : 2 commits sont arrivés sur `origin/feature/nova-mss-weda-integration`, `53d8f055` (task-470) et
  `f711f3a4` (task-542). Fichiers en conflit :
  - `front/libs/mss/src/features/mail/components/mail-body/mail-body.component.html`. task-543 masque le badge
    « N anomalies » de l'onglet Biologie quand l'onglet est ouvert (`&& !isShowingBiology`) ; task-542 a reformaté le
    gabarit ;
  - `front/libs/mss/src/ui/biology/biology.component.html`. task-543 compte l'anomalie une fois (+9 / −15) ; task-542
    remanie la vue (+110 / −33, entrée `patientInHeader`).
- **api-mail** : 2 commits sont arrivés sur `origin/develop`, `b093d4f9` (task-470) et `46c8fcb1` (task-542). La fusion
  se fait sans conflit, mais doit être faite.

#### À corriger par la reprise

- S1 — synchroniser les deux dépôts avec leur branche d'intégration (`git merge`, règle 4). La résolution garde les
  règles de task-543 (une anomalie comptée une seule fois, badge masqué sur l'onglet Biologie ouvert) **et** la vue de
  task-542 (mise en forme, `patientInHeader`, repères de test). Build et suite complète rejoués sur les deux dépôts.

#### Arbitrage humain

- Aucun nouveau. Recommandation : refaire la recette après la synchronisation, car le code testé ne contenait pas la
  vue de task-542.

### Passage 4 (revue de la synchronisation, 2026-12-19) — APPROVED

- **approved at** : api-mail `95a65645`, client-angular `556bc23c` (les SHA de fusion). Le commit `8938f983` (test
  adapté au contrat de task-470), poussé après la fusion, a été relu ici et sera dans le diff de la validation finale.
- Relecteur : `reviewer` (indépendant), sur `git show --remerge-diff` des deux fusions et sur `8938f983`.
- **client-angular, fusion `556bc23c`** :
  - `mail-body.component.html` : la garde `&& !isShowingBiology` de task-543 est reportée dans la mise en forme de
    task-542. Libellés, `data-testid` et `[title]` inchangés. `[patientInHeader]` (task-542) et `medical-doc-pdf-frame`
    (task-470) sont présents ;
  - `biology.component.html`. Le côté intégration ne faisait que reformater les trois blocs (`git diff -w`). Les
    règles 1 et 2 de task-543 tiennent. Le `title` statique est retiré, sans doublon d'attribut. Le compte de section
    ne s'affiche que plié. Les gardes `patientInHeader()` de task-542 sont gardées ;
  - fusions automatiques sans perte. `totalValues` est retiré sans appelant restant. Le cache `WeakMap` de
    `medicalDocumentsWithBiology` reste valable avec le getter `patientInHeader` et le `downloadPdf` de task-470 ;
  - aucun test de task-542 ni de task-470 retiré. Les sélecteurs `biology-stat-*` ne restent que dans les assertions
    d'absence de task-543 (E2E-BIO-011, `biology.component.anomalies.spec.ts`).
- **client-angular, `8938f983`** : pas un « vert qui ment ». Après la bascule en vue structurée et `mockClear()`, seul
  `downloadPdf` peut produire l'appel `('INBOX', 1, 'guid-pdf')`, et la mutation `(click)="0"` le confirme. Le retrait
  de l'import `of` en double est sans effet sur le test de task-470.
- **api-mail, fusion `95a65645`** : `--remerge-diff` vide, donc ni conflit ni résolution cachée. Le catalogue porte
  E2E-BIO-011 v1, sans identifiant en double (135 entrées).
- **4c — consommateurs du contrat** (`contract_impact.py check`, code 0) :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact (avertissement de lecture tolérante, sans effet) ;
  - client-angular : aucun impact (même avertissement).
- Serena : utilisé (2 recherches, `find_referencing_symbols` sur `downloadPdf` et `patientInHeader`). Les deux sont
  vides, puisque le serveur TypeScript ne voit pas les gabarits. Complété par `git grep`.

#### Suggestions (non bloquantes)

- S1 — `mail-body.component.spec.ts:488` : ajouter `expect(downloadMedicalDocumentPdf).toHaveBeenCalledTimes(1)`. Un
  clic ferait alors un seul appel, sans dépendre de la vue structurée, ce qui protège si un `detectChanges` est ajouté
  avant le clic.

#### Arbitrage humain

- Aucun nouveau. Celui du passage 1 (vue HPRIM du document) reste à signaler au HAG. Refaire la recette avant le merge.

### Passage 5 (validation finale après la synchronisation 1, 2026-12-19) — APPROVED

- Build + tests : le vert de `/develop` est réutilisé sur les deux dépôts (`green.py check` : api-mail `95a65645`,
  client-angular `8938f983`).
- Diff postérieur à l'approbation : api-mail, aucun ; client-angular, `8938f983` seul. Le relecteur indépendant l'a
  relu au passage 4, et rien n'a changé depuis. `/sonar` a sauté (la fusion est le seul code nouveau), `/lint-angular`
  n'a rien corrigé (0 erreur).
- Étape 8 : `origin/develop` et `origin/feature/nova-mss-weda-integration` n'ont pas bougé depuis la fusion (0 commit
  en retard).
- 4b : `## E2E log` vert. Le périmètre est le socle + 11 scénarios (ceux de la task et ceux que la fusion a apportés),
  rapports exécutés sur les deux voies, parité verte. E2E-BIO-011 v1 est au catalogue.
- 4c : `contract_impact.py check` code 0 (passage 4, même code).
- PR mises à jour : api-mail #417 (`gh pr edit`) et client-angular 12645 (`pr.sh create`, idempotent), avec en tête la
  note de synchronisation, l'ajout du passage 4 à la revue et le nouveau `## E2E log`.
- Incident d'outillage : la mise à jour Azure DevOps a d'abord été refusée (« must not be longer than 4000
  characters »). `Tools/azdo/pr.py` tronque à 4 000 points de code, alors qu'Azure DevOps compte en unités UTF-16 : les
  deux émojis hors BMP du corps (🔄, 🧑‍⚖️) comptent double, d'où 4 002. Contournement pour cette PR : émojis retirés
  du corps Azure. Le correctif de l'outil est proposé à l'humain (règle d'or 7).

#### Arbitrage humain

- Inchangé : la vue HPRIM du document (passage 1), non bloquant. Recette à refaire avant le merge.

## Sonar log

**Sonar : non joué — aucun fichier analysé par Sonar.** Le seul changement d'api-mail est le catalogue e2e
(`e2e/scenarios.yml`) ; aucun fichier C# analysé n'a changé (décision humaine du 2026-11-19, task-485). Pas de table
de KPI : la PR api-mail le dit.

- **Synchronisation 1 (2026-12-19)** : non rejoué. La fusion est le seul code nouveau d'api-mail
  (`git rev-list --no-merges HEAD ^a99407a4 ^origin/develop` = 0).

## Lint log

- `/lint-angular` (Mode A) : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --head=HEAD
  --parallel=3 --projects=tag:scope:mss` — 0 erreur à la base, aucune itération nécessaire, aucun commit.
- Build / test non rejoués par cette étape : arbre inchangé depuis le vert marqué par `/develop` (a36be0c4).
- **Synchronisation 1 (2026-12-19)** : `npx eslint` sur les fichiers TypeScript de la branche (hors specs, que la
  configuration ignore) : `mail-body.component.ts`, `biology.component.ts`. 0 erreur, 1 avertissement `max-lines`
  (761 lignes dans `mail-body.component.ts`). Aucune itération, aucun commit. Le vert de `/develop` (`8938f983`) tient.

## E2E log

### Synchronisation 1 (2026-12-19, poste)

| Voie | Jouée | Mode | Durée | Résultat | HEAD |
|---|---|---|---|---|---|
| mobile | jouée | both (montage commun) | 205 s | 8 verts, 0 flaky, 0 rouge | api-mail 95a65645, client-mobile 6bae283 (develop, non touché) |
| angular | jouée | both (montage commun) | 201 s | 13 verts, 0 flaky, 0 rouge | api-mail 95a65645, client-angular 8938f983 |

Périmètre : `lane_cache.py run --since-base 23b8a5ce` (base d'api-mail avant la fusion), qui ajoute aux scénarios de
la task ceux que la fusion a apportés. `scope.txt`, identique dans les deux `*-lane.json` :
`socle,E2E-ATTACH-003,E2E-BIO-001,E2E-BIO-003,E2E-BIO-007,E2E-BIO-011,E2E-DETAIL-004,E2E-DETAIL-006,E2E-DETAIL-007,E2E-FOLDER-008,E2E-RING-002,E2E-WEDA-002`.

Socle + 11 scénarios créés : E2E-ATTACH-003, E2E-BIO-001, E2E-BIO-003, E2E-BIO-007, E2E-BIO-011, E2E-DETAIL-004,
E2E-DETAIL-006, E2E-DETAIL-007, E2E-FOLDER-008, E2E-RING-002, E2E-WEDA-002

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte (porte `gate`, code 0).

- Flaky : aucun. Quarantaines : aucune.
- Divergences temporaires ouvertes (6), toutes côté mobile et résorbées par task-544 : E2E-BIO-001, E2E-BIO-003,
  E2E-BIO-007, E2E-BIO-011 (mobile : non joué), E2E-DETAIL-006, E2E-RING-002.
- Démontage complet : ports 5052, 8100, 4200 et 47399 libres, aucun conteneur e2e résiduel.

| Scénario | v | angular | mobile |
|---|---|---|---|
| E2E-COMPOSE-001 (socle) | 1 | ✅ | ✅ |
| E2E-BIO-001 | 5 | ✅ | ✅ (v4) · divergence (task-544) |
| E2E-BIO-003 | 3 | ✅ | ✅ (v2) · divergence (task-544) |
| E2E-BIO-007 | 3 | ✅ | ✅ (v2) · divergence (task-544) |
| E2E-BIO-011 | 1 | ✅ | ⛔ non joué · divergence (task-544) |
| E2E-DETAIL-004 | 4 | ✅ | — |
| E2E-DETAIL-006 | 2 | ✅ | ✅ (v1) · divergence (task-544) |
| E2E-DETAIL-007 | 1 | ✅ | ✅ |
| E2E-ATTACH-003 | 1 | ✅ | ✅ |
| E2E-FOLDER-008 | 1 | ✅ | — |
| E2E-WEDA-001 (socle) | 2 | ✅ | — |
| E2E-WEDA-002 | 3 | ✅ | — |
| E2E-RING-002 | 2 | ✅ | ✅ (v1) · divergence (task-544) |

### Passage précédent

| Voie | Jouée | Mode | Durée | HEAD |
|---|---|---|---|---|
| mobile | jouée | both (montage commun) | 149 s | api-mail a99407a4, client-mobile 2c1bc227 (develop, non touché) |
| angular | jouée | both (montage commun) | 147 s | api-mail a99407a4, client-angular a36be0c4 |

Périmètre : `socle,E2E-BIO-011` (`scope.txt`, identique dans les deux `*-lane.json`).

Socle + 1 scénario créé : E2E-BIO-011

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-011 | 1 | headless | Le filtre « Hors norme » compte les anomalies une fois | ✅ | ⛔ non joué · divergence (task-544) |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Divergences temporaires ouvertes** (1) :

- E2E-BIO-011 [mobile] — le mobile adopte le bouton « Hors norme · N » avec task-544 — résorbée par task-544

**Parité : verte** — aucun écart entre le catalogue et les suites.

Démontage : aucun conteneur e2e résiduel ; ports 5052, 3993, 3465, 3143, 4200, 47399 libres (vérifié après la voie). Avertissement « parcours touchés sans spec e2e modifié » : sans objet (spec weda2 modifiée).

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/417 — label `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12645 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`
- Les deux PR forment la même US et se mergent ensemble (règle 11).

Validation finale (2026-12-18) : api-mail build + suite complète vertes (8 878 tests, 19 ignorés), vert marqué par /review ;
client-angular, vert de /develop réutilisé (a36be0c4) ; aucun commit depuis les SHA approuvés ; les deux branches
à jour de leur branche d'intégration ; E2E vert.

## Merged

- Date : 2026-12-19, par `/merge task-543 --i-tested` (attestation humaine, HAG).
- api-mail : squash `c3524480` — PR #417 mergée, label retiré, branche distante et locale supprimées.
- client-angular : PR 12645 complétée (squash) dans `feature/nova-mss-weda-integration` → `a3264a4e`, label retiré,
  branche source supprimée sur TFS, branche locale supprimée.
- Nuit e2e : nuit du 2026-12-19 verte (`nightly.py merge-check` 0).
- CI `develop` api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50483971929
- Staging : aucune branche staging pour ce run (`/pilote`).
