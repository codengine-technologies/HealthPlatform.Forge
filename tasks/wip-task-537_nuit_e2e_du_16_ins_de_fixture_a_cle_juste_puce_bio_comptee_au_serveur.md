# todo-task-537.md — Nuit e2e du 16 : INS de fixture à clé juste, puce Bio comptée au serveur

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-1
**Corrige la nuit**: 2026-12-16
**Dependencies**: task-467 (archivée), task-468 (archivée)
**Epic**: E025

> Décision humaine du 2026-12-16 : corriger la nuit e2e rouge du 2026-12-16 par une task dédiée, selon le plan
> validé en session (analyse des rapports Playwright de forge-1). Tant que cette task n'est pas mergée, `/merge`
> refuse toute autre PR (task-527, règle 8).

## Objectif

Rendre la nuit e2e de nouveau verte sur **E2E-BIO-008** (mobile et weda2) et **E2E-BIO-002** (weda2). Il faut aussi
empêcher qu'une donnée de test qui viole une règle de production ne soit découverte que la nuit suivante.

Le produit n'est pas en cause. Les deux rouges viennent des **données et du code de test** :
- une fixture e2e porte une INS invalide ;
- un parcours compte en dur ce que le serveur doit dire.

### Ce que la nuit a vu

Nuit e2e du 2026-12-16 (`metrics/e2e-nuit/2026-12-16.md`), forge-1, rouge aux deux essais :

| Scénario | Mobile | weda2 | Échec lu dans le rapport |
|---|---|---|---|
| E2E-BIO-008 v1 | ❌ | ❌ | `abnormal-row-` / `abnormal-biology-patient` filtré sur « HORSECHELLE » : 0 élément au lieu de 1 |
| E2E-BIO-002 v1 | ✅ | ❌ | puce `inbox-filter-pending-bio-ack` : « Bio à acquitter (3) » au lieu de « (2) » |

Au moment de l'échec de BIO-008, les deux accueils affichent « Aucun résultat anormal non lu » et aucun patient avec
des mails non lus. Le serveur compte pourtant bien le résultat hors échelle parmi les 3 à acquitter. E2E-SEARCH-008, qui
le cherche comme biologie anormale, est vert sur weda2.

### Ce qui est établi

- **BIO-008, conflit entre deux tasks vertes chacune de leur côté** :
  - task-467 a ajouté la fixture `tests/mss.mail.e2e/Fixtures/CrBioHorsEchelle` (seed `cr-bio-hors-echelle`). Son
    INS de test `277070000000467` (OID `1.2.250.1.213.1.4.10`) porte la clé **67**. La clé juste est
    `97 - (2770700000004 mod 97)` = **18**.
  - task-468, mergée juste après, ne rattache plus automatiquement un document que si la clé NIR est valide
    (`PatientIdentityCheck.HasValidControlKey`). Sinon le document va à la file « à intégrer », sans patient.
  - Le widget « Résultats anormaux » ne garde que les documents rattachés à un patient
    (`BiologyRepository.UnreadInboxDocumentsOfAPatient` : `d.PatientId != null`). Le compte rendu HORSECHELLE en
    est donc absent.
  - task-468 a corrigé les fixtures qu'elle connaissait, pas celle de task-467, développée en même temps sur une
    autre VM.
  - Le `/e2e` de task-468 ne rejouait que le socle et ses propres scénarios (task-528) : il n'a pas joué BIO-008.
- **Seule fixture touchée** : un balayage des INS de `tests/mss.mail.e2e/Fixtures` (domaines NIR/NIA de production et
  de test) ne trouve que celle-ci en défaut. Elle figure à trois endroits :
  - `DOC0001.XML`, ligne 57 ;
  - `METADATA.XML`, lignes 75 et 324 (`ExternalIdentifier`).

  `E2eOutOfScaleXdmTests.Document_IsAboutItsOwnFictivePatient_UnderATestIns` affirme la valeur actuelle.
- **BIO-002 sur weda2** : `functional.e2e.ts` construit la liste attendue à partir de deux seeds écrits en dur
  (`cr-bio-a-acquitter`, `cr-bio-hprim`). Or `cr-bio-hors-echelle`, posé dans la même boîte partagée, est lui aussi
  en attente. Le mobile lit la liste au serveur (`OtherDevice.pendingBiologyUids()`), c'est pourquoi il reste vert.
  Le helper existe aussi côté weda2 (`e2e-backend.ts`, `pendingBiologyUids()`). Ce rouge ne dépend pas du
  rattachement au patient : corriger la fixture ne le règle pas.

### Attendu

1. **La fixture porte une INS de test valide** : `277070000000418`, aux trois endroits. Le compte rendu se rattache
   automatiquement à sa fiche HORSECHELLE, comme tout CDA à INS valide dont les traits ne contredisent aucune fiche.
   Il apparaît alors parmi les anormaux non lus, sous ce nom.
2. **Aucune fixture e2e ne viole la clé de contrôle d'INS** : un test parcourt toutes les fixtures e2e et vérifie la
   clé de chaque INS (NIR et NIA, domaines de production et de test) avec la règle de production. Le test doit d'abord
   être vu rouge sur la fixture actuelle.
3. **BIO-002 sur weda2 compte au serveur** : la liste attendue est celle que rend le serveur, quels que soient les
   seeds de la boîte, comme sur le mobile. La prémisse du parcours ne change pas : un résultat en attente hors de la
   page 1, la puce, la page servie par le serveur, tous les résultats listés.
4. **BIO-002 et BIO-008 passent en version 2**, dans le catalogue et dans les deux clients. Sans cela, le `/e2e` de la
   task ne les rejoue pas et ne prouve rien (précédent : E2E-FOLDER-005 v2, task-532).
   - BIO-002 v2 : le nombre listé est celui que rend le serveur. Côté mobile, seule l'annotation de version change.
   - BIO-008 v2 : le compte rendu porte une INS de test à clé valide et se rattache à sa fiche.
5. **Effet de bord à vérifier** : une fois rattaché, HORSECHELLE apparaît aussi dans « Patients avec mails non lus ».
   Tout scénario qui comptait sur un widget vide ou sur un nombre fixe de patients est repéré par la nuit d'essai
   (DoD), puis corrigé dans cette task.

## Definition of Done

> **Adaptée par décision humaine du 2026-12-16** (`questions/task-537.md`, option A, point 5 inclus). La cause du rouge
> de BIO-008 n'est pas l'INS de la fixture (le domaine de test échappe au contrôle de clé de task-468) mais l'ordre de la
> suite complète : « tout sélectionner et marquer lu » (E2E-MAIL-002) passe avant et marque son message lu. Ce qui change :
> - BIO-008 v2 remet lui-même son message non lu côté serveur avant de lire l'accueil, sur les deux clients. Il est vu
>   **rouge joué après E2E-MAIL-002** (`--grep "E2E-MAIL-002|E2E-BIO-008"`) sur le code d'avant, vert après, et non
>   « rouge sur la fixture d'avant » ;
> - le test de garde couvre aussi les INS de `E2eTwoPatientsXdm` et `E2eWedaImportMessage`, corrigées dans la task ;
> - le test d'intégration porte sur un CDA du domaine **NIR de production** (clé juste → rendu ; clé fausse → file à
>   intégrer), cité s'il existe déjà ;
> - une consigne `conventions/e2e.md` : un scénario qui lit un état « non lu » le pose lui-même.

- [ ] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] Fixture `CrBioHorsEchelle` : INS `277070000000418` dans `DOC0001.XML` et aux deux `ExternalIdentifier` de
      `METADATA.XML`. Plus aucune occurrence de `277070000000467` dans le dépôt api-mail (`git grep` cité dans le
      `## Develop log`)
- [ ] `E2eOutOfScaleXdmTests` affirme la nouvelle INS, son domaine de test et la validité de sa clé
- [ ] Test unitaire de garde : toute INS des fixtures e2e (`tests/mss.mail.e2e/Fixtures`) a une clé valide selon
      `PatientIdentityCheck.HasValidControlKey`. Il est vu rouge sur la fixture d'avant, avec le message qui nomme le
      fichier fautif, puis vert. Preuve dans le `## Develop log`
- [ ] Test d'intégration de bout en bout pour `GET /api/v1/biology/abnormal-unread` : un CDA hors échelle à INS de
      test valide, non lu en Réception, est rendu avec `lastName` = HORSECHELLE et sa valeur signalée « > ». Cas
      d'échec : le même CDA avec une clé d'INS fausse n'est pas rendu, car il est dans la file à intégrer. Vu rouge
      (règle 1b). Si un test existant d'api-mail l'affirme déjà, le `## Develop log` le cite au lieu d'en créer un
- [ ] E2E-BIO-008 versionné (v2) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il est requis
      (mobile requis, angular requis). Vu rouge sur la fixture d'avant, vert sur la nouvelle, sur les deux clients
- [ ] E2E-BIO-002 versionné (v2) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il est requis
      (mobile requis, angular requis) :
  - weda2 : la liste attendue vient de `pendingBiologyUids()` du serveur ;
  - mobile : seule l'annotation de version monte ;
  - vu rouge sur weda2 avec le code d'avant (la puce annonce 3), vert après.
- [ ] `/e2e` vert sur les deux clients : socle et scénarios montés de version
- [ ] **Nuit d'essai verte avant le merge**. Elle joue les deux suites complètes et la porte de parité sur les branches
      de la task :
  - commande : `python Tools/e2e/nightly.py run --ref api-mail={branche} --ref client-mobile={branche} --ref
    client-angular={branche}` ;
  - compte rendu publié sous `metrics/e2e-nuit/essai/` et cité dans le `## E2E log` et dans les PR ;
  - tout rouge né du rattachement de HORSECHELLE (Attendu 5) est corrigé dans la task.
- [ ] Trou du filet, dans `conventions/e2e.md` :
  - une ligne au tableau des trous du filet : une task qui durcit une règle d'ingestion ou de validation (INS,
    rattachement, interprétation) rejoue les scénarios dont les seeds passent par cette règle. Elle le fait par
    montée de version ou par une nuit d'essai, sans se limiter au socle. Origine : task-467 × task-468, nuit du
    2026-12-16 ;
  - une consigne : pas d'attendu calculé sur une liste de seeds écrite en dur. La boîte e2e est partagée et les seeds
    s'y ajoutent. Le nombre attendu se lit au serveur ;
  - registre des flaky mis à jour : E2E-FOLDER-007 et E2E-SETTINGS-003 (weda2, nuit du 2026-12-16), E2E-FOLDER-006 et
    E2E-SETTINGS-006 (weda2, nuit du 2026-12-15). SETTINGS-003 avait été marqué « corrigé » par task-407 et revient :
    la récidive est notée, sans durcissement dans cette task.
- [ ] Aucune INS, aucun NIR ni contenu CDA dans les logs ajoutés (les INS de fixture sont fictives, domaine de test)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- Banc e2e, voie par voie, depuis `Client/Mobile` : `node e2e/headless/run.mjs --serve-only`. Puis
  `npx playwright test --grep "E2E-BIO-00(2|8)"` dans chaque client (mobile : `Client/Mobile/e2e`, weda2 :
  `Client/Angular/front/e2e/mss-e2e`).
- Données : seeds e2e `cr-bio-a-acquitter`, `cr-bio-hprim`, `cr-bio-hors-echelle`.

1. Accueil du mobile, puis de weda2 : le widget « Résultats anormaux » liste **HORSECHELLE Ruth**, avec sa valeur
   signalée « > ».
2. Puce « Bio à acquitter » : le nombre annoncé est celui que rend le serveur (3 avec ces seeds), et chaque compte rendu
   annoncé est listé, y compris celui hors de la page 1.
3. Ouvrir le compte rendu HORSECHELLE : la valeur est marquée anormale, jamais normale. Le document est dans la fiche
   HORSECHELLE, pas dans la file « à intégrer ».
4. Lire le compte rendu de la nuit d'essai sous `metrics/e2e-nuit/essai/` : verdict vert, deux voies, porte à 0.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : biologie médicale et médecine de ville (réception des comptes rendus de biologie par la
  messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur. Correctif de données et de code de test, sans exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable. Le comportement du produit est inchangé. La règle d'identito-vigilance
  de task-468 (rattachement automatique seulement sur INS à clé valide) est confirmée, pas assouplie.
- **INS** : manipulée **uniquement dans des données de test fictives**, domaine INS de test (OID
  `1.2.250.1.213.1.4.10`, jamais le domaine de production `1.2.250.1.213.1.4.8`). La fixture est mise en conformité
  avec la clé de contrôle NIR. Aucune INS réelle, aucun appel INSi.
- **Authentification PS** : inchangée (session PSC / e-CPS de la messagerie ; banc e2e par le test-bypass).
- **Habilitations** : inchangées.
- **Interop CI-SIS** : CDA r2 CR-BIO (fixture de microbiologie du corpus ANS réécrite par task-467). Seul l'identifiant
  patient change. Le document passe toujours par `interop-cda`.
- **Tracé PGSSI-S** : inchangé. Le rattachement automatique reste un acte système tracé comme tel (règle 14).
- **Suppression de données vues par le médecin (règle 7c, point 5)** : aucune.
- **Consentement patient** : non applicable.
- **Référentiels métier** : interprétation HL7 0078 (« > ») inchangée ; aucun autre.
- **Hébergement HDS** : non concerné. Données fictives de banc e2e uniquement.
- **AIPD / impact RGPD** : inchangée.

## Branches
- `api-mail` (pushed) : fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle
- `client-mobile` (pushed) : fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle
- `client-angular` (pushed, TFS) : fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-537 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 54 s | — | — | — | — |
| /develop | failed | 7 min 46 s | — | — | — | questions/task-537.md : cause du rouge BIO-008 differente du plan (ordre de suite), DoD a arbitrer |
| **Total cycle** | | **8 min 41 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
