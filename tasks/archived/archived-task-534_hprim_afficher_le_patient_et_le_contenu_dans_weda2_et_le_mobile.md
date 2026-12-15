# todo-task-534.md — HPRIM : afficher le patient et le contenu dans weda2 et le mobile

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-4
**Dependencies**: task-468 (mergée d'abord : elle apporte le seed e2e `hprim-deux-patients`)
**Epic**: E009

> Décision humaine du 2026-12-15, prise pendant la recette de task-468 sur le poste : les écarts d'affichage HPRIM
> constatés ne bloquent pas task-468 (ils lui sont antérieurs, commit `20363c73` de l'intégration weda2) et font
> l'objet de cette US. Arbitrages du même jour :
> - la vue du document HPRIM montre **le texte du laboratoire et les résultats décodés** (libellé, valeur, unité,
>   bornes, indicateur du biologiste), pas le fichier brut ;
> - l'US couvre **weda2 et le mobile**.

## Objectif

Un mail de laboratoire peut porter plusieurs comptes rendus, un par patient. Le médecin doit savoir, sans ouvrir
chaque document, **de quel patient il s'agit**. Et quand il ouvre un compte rendu HPRIM, il doit le voir **comme un
HPRIM** : son texte et ses résultats, sans libellé « CDA ».

### Ce que la recette de task-468 a vu (mail UID 16330 de la boîte de test de Virginie, weda2)

Le mail portait un fichier HPRIM à deux résultats, GIRAUD Eric puis ROUX Arthur, et un PDF par patient. Le serveur
est juste : chaque document a son patient, ses résultats et son PDF (vérifié en base).

1. **Onglets du mail** : les deux onglets s'intitulent « Résultats de biologie », sans nom de patient
   (`mail-body.component.ts`, `tabs` : `label = doc.documentTitle`). En plus, l'onglet de ROUX (résultat 2 sur 2) est
   **avant** celui de GIRAUD (résultat 1). L'ordre suit `medicalDocuments` tel que le serveur le rend. La cause n'est
   pas établie.
2. **Vue Biologie** : chaque bloc n'affiche que le titre du document et sa date, jamais le patient
   (`libs/mss/src/ui/biology/biology.component.html:58`). Deux blocs « Résultats de biologie » du même jour ne se
   distinguent pas.
3. **Bouton « CDA structuré »** : il est écrit en dur pour tout document médical, HPRIM compris
   (`mail-body.component.html:97`, titre « Voir le document structuré (CDA) » ; idem
   `features/patient/components/medical-document-modal/medical-document-modal.component.html:54`). Pourtant, le
   serveur envoie `format = HPRIM`.
4. **Contenu de la vue HPRIM** : elle n'affiche que le texte lisible. Les lignes `****LAB****`, `RES|` et `TEX|` sont
   retirées à l'arrivée (`HprimStructuredResults.WithoutTechnicalLines`, task-392), et les valeurs ne se voient que
   dans l'onglet Biologie. Le médecin qui ouvre le document ne voit donc pas le résultat.

### Ce qui est déjà juste sur le mobile

Le mobile affiche déjà un document HPRIM comme l'humain l'a choisi : son tableau de résultats, puis son texte
(`Client/Mobile/.../mail-body.component.html`, bloc `isHprimDocument`, task-392). Il n'a pas de bouton « CDA ». En
revanche, il ne nomme pas non plus le patient : ni l'en-tête du document (`doc-pane-title`), ni l'en-tête des blocs
de la vue Biologie (`biology.component.html:27`).

### Attendu

- **Patient nommé**, pour tout document médical (HPRIM et CDA) d'un mail qui en porte plusieurs, et aussi quand il
  n'y en a qu'un :
  - weda2 : l'onglet du document porte le patient (« Résultats de biologie — GIRAUD Eric ») ;
  - mobile : l'en-tête du document porte le patient (les onglets du mobile restent courts) ;
  - les deux clients : chaque bloc de la vue Biologie porte le patient et sa date de naissance, à côté du titre et
    de la date du document.

  Le patient affiché est **celui qu'écrit le document** (nom, prénom, date de naissance lus dans le HPRIM ou le CDA),
  pas la fiche rattachée : le médecin compare ce qu'a écrit le laboratoire à sa fiche. Un document sans nom de
  patient garde l'affichage actuel.
- **Ordre des documents** : celui du fichier reçu (résultat 1, puis résultat 2), sur les deux clients.
- **Libellé selon le format** (weda2, message et fiche patient) : « HPRIM » pour un document HPRIM, avec le titre
  « Voir le compte rendu HPRIM » ; « CDA structuré » reste pour un CDA.
- **Contenu de la vue HPRIM** (weda2, message et fiche patient) : le tableau des résultats du document, avec le
  même rendu que la vue Biologie (indicateur du biologiste mis en évidence, bornes à côté de la valeur, jamais
  d'anomalie déduite des bornes : garde-fou de task-392), puis le texte du laboratoire. C'est le comportement du
  mobile. Aucune ligne technique (`RES|`, `TEX|`, `****LAB****`) n'est affichée.
- L'onglet Biologie et l'acquittement ne changent pas.

## Definition of Done

- [ ] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] Ordre des documents : cause établie et consignée dans le `## Develop log`. Si elle est côté serveur, test
      d'intégration de bout en bout pour le contenu d'un mail HPRIM à deux résultats : `medicalDocuments` est dans
      l'ordre du fichier (résultat 1 puis 2), lu dans la réponse réelle (cas nominal + un mail à un seul document),
      vu rouge (règle 1b). Si elle est côté client, test de composant vu rouge sur les deux clients.
- [ ] weda2, tests de composant : libellé de l'onglet avec patient ; libellé « HPRIM » / « CDA structuré » selon le
      format (message et fiche patient) ; vue HPRIM = tableau des résultats puis texte ; en-tête de bloc Biologie avec
      patient et date de naissance ; document sans nom de patient inchangé
- [ ] Mobile, tests de composant : en-tête du document avec patient ; en-tête de bloc Biologie avec patient et date de
      naissance
- [ ] Scénario **E2E-BIO-010** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client requis :
  - titre : « Un mail de laboratoire à deux patients se lit patient par patient » ;
  - attendu : deux comptes rendus HPRIM d'un même mail se distinguent par leur patient (onglet ou en-tête du document,
    blocs de la vue Biologie), dans l'ordre du fichier ; sur weda2, le bouton du document s'intitule « HPRIM » et sa
    vue montre les résultats du patient, sans ligne technique ;
  - seed : `hprim-deux-patients` enrichi de résultats structurés différents par patient, ou un seed dédié (choix de
    `/develop`, sans casser E2E-PATIENT-005) ;
  - clients : mobile requis, angular requis.
- [ ] Trou du filet : E2E-BIO-010 prouvé rouge sur le code d'avant (au moins le patient absent des blocs Biologie,
      voie Angular), puis vert. Une ligne est ajoutée dans `conventions/e2e.md` : un mail à plusieurs patients doit
      affirmer quel patient chaque document affiche, pas seulement le nombre de documents.
- [ ] `/e2e` vert sur les deux clients : socle et scénario ajouté
- [ ] Aucune donnée de santé dans les logs ajoutés ; aucun NIR, INS ou NIA affiché dans les libellés ajoutés
- [ ] Textes de l'interface en français, sans texte en dur hors du mécanisme de libellés de chaque client ;
      `data-testid` sur tout élément ajouté

## Manual Test Plan

- Montage : `/recette task-534` sur le poste (weda2 https://localhost:4200, mobile http://localhost:8100).
- Données : le dossier `C:\temp\recette-468\1-hprim-deux-patients\` (généré pour la recette de task-468, patients
  de test existants de la boîte de Virginie). S'envoyer un mail avec `resultat.hpm`, `GIRAUD_Eric.pdf` et
  `ROUX_Arthur.pdf` en pièces jointes. Si le dossier a disparu, prendre deux patients de test existants et deux
  résultats différents (dont un signalé `H` ou `L`).

1. weda2, ouvrir le mail. Les onglets s'intitulent « Résultats de biologie — GIRAUD Eric » puis
   « Résultats de biologie — ROUX Arthur », dans cet ordre.
2. Onglet Biologie : deux blocs, chacun avec son patient et sa date de naissance ; l'hémoglobine basse de GIRAUD
   est sous GIRAUD, les plaquettes de ROUX sous ROUX.
3. Onglet de GIRAUD : le bouton s'intitule « HPRIM ». Cliqué, il montre le tableau des résultats de GIRAUD
   (hémoglobine signalée `L` mise en évidence), puis le texte du laboratoire. Aucune ligne `RES|`.
4. Rattacher le document de GIRAUD, ouvrir sa fiche patient, puis le document : même libellé « HPRIM », même
   contenu.
5. Un mail avec un CDA (par exemple `C:\temp\recette-468\3-ins-corse\IHE_XDM.ZIP`) : le bouton s'intitule toujours
   « CDA structuré ».
6. Mobile, même mail : l'en-tête de chaque document et les blocs de la vue Biologie nomment le patient, dans l'ordre
   GIRAUD puis ROUX.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet), réception de comptes rendus de biologie.
- **Vague Ségur** : hors Ségur. Amélioration de l'affichage, sans exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable. L'US sert l'identito-vigilance à l'affichage (le médecin voit à quel
  patient appartient chaque compte rendu avant de le rattacher), sans changer le rattachement.
- **INS** : non applicable. L'INS n'est ni lu ni affiché par cette US ; les traits affichés sont ceux qu'écrit le
  document (nom, prénom, date de naissance), déjà présents dans le contrat (`patientLastName`, `patientFirstName`,
  `patientBirthDate`).
- **Authentification PS** : inchangée (session PSC / e-CPS de la messagerie).
- **Habilitations** : inchangées. Lire un document de la boîte suppose le verdict de l'opérateur (règle 14).
- **Interop CI-SIS** : HPRIM Santé (lignes `RES|`, déjà décodées par task-392) et CDA r2 ; aucun format nouveau.
- **Tracé PGSSI-S** : inchangé. L'ouverture d'un document est déjà tracée au nom de son auteur réel ; un changement
  d'affichage n'ajoute aucun acte.
- **Suppression de données vues par le médecin (règle 7c, point 5)** : aucune.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun nouveau (codes d'analyse HPRIM du laboratoire, inchangés).
- **Hébergement HDS** : oui, environnement existant. Aucune donnée de santé nouvelle.
- **AIPD / impact RGPD** : inchangée.

## Branches
> Pré-flight : aucun dépôt basculé (tous sur leur branche d'intégration).

- `api-mail` (pushed) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu
- `client-angular` (pushed, TFS) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu

## Develop log

Serena : non utilisé (localisation par git grep, symboles connus), repli git grep.

### Ordre des documents — cause (côté serveur)

- Les clés des documents médicaux sont des UUID v7 (`UuidV7ValueGenerator` → `Guid.CreateVersion7()`), ordonnés
  à la milliseconde seulement : les 74 bits suivants sont aléatoires. Deux documents extraits dans la même
  milliseconde reçoivent des clés dans un ordre quelconque.
- EF Core insère les entités d'un même type triées par clé, et les lectures des documents d'un message
  (`PopulateMailContentAsync`, `LoadBulkContentLookupsAsync`) n'avaient pas d'`ORDER BY` : l'ordre d'affichage
  suivait l'ordre physique, donc l'ordre aléatoire des clés.
- Correctif : `MonotonicUuidV7` (RFC 9562 § 6.2, clé précédente + 1 quand le tirage n'est pas au-dessus, ordre
  comparé = ordre PostgreSQL des 16 octets big-endian) et `OrderBy(Id)` dans les trois requêtes. Les deux clients
  affichent l'ordre reçu : aucun correctif client.

### Preuves rouges

- **Règle 1b, api-mail** — `HprimDocumentOrderEndToEndTests` (vraie pile HTTP + PostgreSQL du fixture, HPRIM reçu
  par le serveur IMAP du harnais) : contenu d'un mail à deux résultats dans l'ordre du fichier (`/content` et
  `/mail`), mail à douze résultats (rend le hasard visible), mail à un seul document.
  - Rouge sur le code d'avant : douze résultats, ordre différent à l'index 4.
  - Mutation (`MonotonicUuidV7.Next` → `Guid.CreateVersion7()`) : rouge à l'index 3 ; restauré, vert.
  - Unitaires : `MonotonicUuidV7Tests` (5 tests : clé au-dessus gardée, en dessous → +1, égalité avec retenue,
    ordre des octets RFC, 10 000 tirages strictement croissants en version 7).
- **weda2** (vitest) : `mail-body.component.patient.spec.ts` (5), `biology.component.patient.spec.ts` (3),
  `medical-document-modal.component.hprim.spec.ts` (2), `document-display.util.spec.ts`. Fichiers de production
  ramenés à `origin/feature/nova-mss-weda-integration` : 8 rouges / 2 verts (les deux verts : document sans
  patient inchangé). Restaurés : 85 verts sur les trois dossiers.
- **Mobile** (karma) : mail-body (3), biology (1), `document-patient.util.spec.ts`. Mutation
  (`documentPatientLabel` → `undefined`) : 3 rouges ; restaurée, verte.
- **E2E-BIO-010 v1** (seed dédié `hprim-deux-patients-resultats` : deux patients, une analyse chacun, un PDF
  chacun ; `hprim-deux-patients` et E2E-PATIENT-005 inchangés).
  - Voie Angular (`--serve-only`) : mutation servie dans `biology.component.ts` (`patientLabel` → `undefined`,
    vérifiée dans le chunk servi) → **rouge** sur l'assertion visée (0 en-tête patient dans la vue Biologie ;
    l'étape des onglets passait). Restaurée (chunk sans marqueur) → **vert** (13 s).
  - Voie mobile, même montage : **vert** (10 s).
  - Trou du filet consigné dans `conventions/e2e.md`.

### Contrats (Step 4c)

`contract_impact.py check` : api-mcp, client-mobile, client-angular — aucun impact (avertissements de lecture
tolérante préexistants). Aucun DTO modifié, pas de branche `dtos-mss`.

### Passe qualité (§Q)

- api-mail, client-angular, client-mobile : relu, aucun nettoyage appliqué (code déjà factorisé : utilitaires
  partagés par composant). Pas de re-validation.
- client-angular : le helper est dans `libs/mss/src/ui/biology/` (le hook protège `src/core/`).

### Commits

Suites complètes vertes sur l'état poussé : api-mail (build + 5 projets, intégration 1 520 verts), client-angular (build + `npm test`, 12 tâches), client-mobile (build + 2 357 verts). Vert marqué sur les trois dépôts.


- client-mobile `1c6f875` — feat(mail) patient de chaque document (biologie, volet document) + E2E-BIO-010.
- api-mail `4ed4c481` — fix(mail) ordre des documents ; `d16db96e` — test(e2e) E2E-BIO-010 et seed.
- client-angular `5dfad202` — feat(mss) patient de chaque document et vue HPRIM + E2E-BIO-010.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `d16db96e`, client-angular `5dfad202`, client-mobile `1c6f875`.
- Relecteur : `reviewer` (indépendant). Serena : utilisé (6 recherches, api-mail) ; git grep pour client-angular et client-mobile.
- Contrats (4c) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante préexistants).
- Scénario (4b, clause DoD) : E2E-BIO-010 v1 dans le diff du catalogue, déclaré `scenario('E2E-BIO-010', 1)` dans les deux clients.

#### Règle 1b

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Ordre du fichier dans `GET …/emails/content/{uid}` | `HprimDocumentOrderEndToEndTests` (2, 12 et 1 résultat) | rouge sur le code d'avant (index 4) ; mutation `Next` → `CreateVersion7` rouge (index 3) |
| Ordre du fichier dans la lecture groupée d'en-têtes (`GET …/emails/{ids}`) | mêmes tests, via `MailAsync` | même mutation |
| Patient, libellé HPRIM, vue HPRIM (clients) | E2E-BIO-010 v1, deux voies | Angular : rouge par mutation servie, puis vert ; mobile vert |

#### Suggestions (non bloquantes, pour la PR)

- `MailRepository.cs` (liste par étiquette, ~l. 3833) : documents lus sans `ORDER BY` ; un `OrderBy(Id)` alignerait ce chemin.
- Les messages déjà analysés gardent l'ordre de leurs clés d'origine : seuls les messages reçus (ou ré-analysés) après la livraison sont dans l'ordre du fichier. À dire dans la PR pour la recette.
- La branche `WithContent` de la lecture groupée n'a pas de test d'intégration qui affirme l'ordre (pas d'affichage client direct) ; couverte de fait par la clé monotone prouvée par mutation.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /develop réutilisé avant synchronisation ; après la fusion des branches d'intégration
  (un commit de task-469 sur chaque dépôt, fichiers disjoints), rejoués et verts : api-mail (388 / 4 621 / 757 /
  1 484 / 1 527), client-mobile (build + 2 380), client-angular (build + `npm test`, 12 tâches). Vert marqué par /review.
- Diff propre à la task depuis l'approbation : aucun (/sonar, /lint-angular, /lint-mobile sans correctif) — rien à relire.
- DoD : vérifiée point par point ; points observables renvoyés au Manual Test Plan de la PR.
- 4a (règle 1b) : voir la table du passage 1. 4b : `## E2E log` vert, « Socle + 1 scénario créé : E2E-BIO-010 »,
  conforme au diff du catalogue. 4c : aucun impact pour les trois consommateurs.

## Sonar log
- Serveur SonarQube 26.12 (`sonar.token`) du couloir forge-4, analyse sur `feat/hpf-task-534-…` d'api-mail (`d16db96e`).
- **Première analyse du projet sur ce serveur** : pas d'analyse antérieure, donc ni baseline ni période de code neuf
  côté Sonar. Le code neuf est contrôlé sur les 9 fichiers du diff (`origin/develop...HEAD`).
- Phase 1 (new code) : ✓ aucune issue ouverte dans les fichiers du diff, 0 hotspot ; couverture :
  `UuidV7ValueGenerator.cs` (dont `MonotonicUuidV7`) 100 %, `MailRepository.cs` 98,4 % (lignes non couvertes hors diff).
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0
- Phase 2 (legacy) : itérations 0 / 5 — non jouée (best-effort) : les 24 issues ouvertes (11 bugs, 4 vulnérabilités,
  9 smells) sont antérieures à la task et hors de ses fichiers.
- Build / tests : ✓ green — build Release + 5 passes OpenCover vertes (388 / 4617 / 757 / 1464 / 1520).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate | — (aucune analyse) | OK | — |
| New coverage (fichiers du diff) | — | 100 % / 98,4 % | — |
| Bugs | — | 11 | — |
| Vulnerabilities | — | 4 | — |
| Security hotspots | — | 0 | — |
| Code smells | — | 9 | — |
| Coverage (projet) | — | 97.4 % | — |
| Duplication | — | 0.3 % | — |
| Reliability / Security / Maintainability | — | C/D/A | — |

Mêmes valeurs projet que la dernière analyse de develop relevée par task-532 (forge-2) : 11 / 4 / 0 / 9, 0,3 %, C/D/A.

## Lint log

### client-angular (/lint-angular)
- `nx affected -t lint --base=origin/feature/nova-mss-weda-integration --projects=tag:scope:mss` : 4 tâches vertes,
  **0 erreur** (avertissements préexistants seulement : `max-lines` sur `mail-body.component.ts` et sur le spec e2e,
  `jsdoc/require-example` sur des fonctions antérieures du spec e2e).
- Itérations : 0 / 5 — aucun correctif, aucun commit. Build + suite complète déjà verts sur `5dfad202` (/develop).

## Lint mobile log
- `npm run lint` (ng lint) : **All files pass linting** — 0 erreur, 0 avertissement.
- Itérations : 0 / 5 — aucun correctif, aucun commit. Build + suite complète déjà verts sur `1c6f875` (/develop).

## E2E log

Socle + 1 scénario créé : E2E-BIO-010.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 06 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 03 s |

- Phases : mobile — montage 120 s (build 50 + reset 1 + apphost 30 + seed 39), suite 51 s, parité 1 s, démontage 2 s ;
  angular — montage partagé 120 s, suite 62 s, parité 0,5 s
- Périmètre : `socle,E2E-BIO-010` (deux rapports exécutés, `scope.txt` cohérent)
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`d16db96e`)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (les deux specs e2e sont modifiés)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-010 | 1 | headless | Un mail de laboratoire à deux patients se lit patient par patient | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/406 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/152 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12520 (cible
  `feature/nova-mss-weda-integration`) — `awaiting-human-merge`
- Ordre de merge : api-mail, puis client-mobile et client-angular (même US, règle 11).

## Timings

*(généré par `tools/timing/report.sh --task task-534 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 49 s | — | — | — | — |
| /develop | ok | 52 min 13 s | 8 (3 min 48 s) | 9 (33 min 24 s) | — | client-mobile 1B/2T, api-mail 6B/6T, client-angular 1B/1T |
| /review-code | ok | 4 min 48 s | — | — | — | — |
| /sonar | ok | 30 min 23 s | 1 (1 min 37 s) | 5 (25 min 36 s) | 2 (1 min 36 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 52 s | — | — | — | — |
| /lint-mobile | ok | 33 s | — | — | — | — |
| /e2e | ok | 3 min 31 s | — | — | — | e2e ×2 (3 min 07 s) |
| /review | ok | 27 min 11 s | 3 (1 min 07 s) | 3 (26 min 57 s) | — | client-mobile 1B/1T, api-mail 1B/1T, client-angular 1B/1T |
| /tech-writer | ok | 42 s | — | — | — | — |
| **Total cycle** | | **2 h 01 min** | **12 (6 min 32 s)** | **17 (1 h 25 min)** | **2 (1 min 36 s)** | |

Autres commandes mesurées : lint ×2 (1 min 04 s)

## Merged

- **Date** : 2026-12-15, `/merge task-534 --i-tested`.
- **Gate 2 ter forcée — décision humaine du 2026-12-15** (« force /merge 534 --i-tested ») : la dernière nuit e2e
  complète (2026-12-15) était rouge (`E2E-FOLDER-005`). task-534 ne la corrige pas : `**Corrige la nuit**` n'est pas
  posé. Le correctif, task-532, a été mergé juste avant.
- **Gate 6 forcée, même décision** : `Client/Angular` portait `front/.claude/compact-log.txt` modifié (une ligne du hook
  de compactage, pas du code). Laissé tel quel.
- Dépendance : task-468 déjà archivée (mergée).
- `api-mail` : `6c69f5c6` (PR #406 mergée, squash)
- `client-mobile` : `d27c66d6` (PR #152 mergée, squash)
- `client-angular` : PR 12520 complétée (squash) dans `feature/nova-mss-weda-integration`, `2294a849`
- CI `develop` : verte — api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49650968341 ; client-mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49651002048
