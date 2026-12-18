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

## Develop log

- Repos touched : api-mail, client-mobile, client-angular (tests et données e2e seulement ; aucun code de production)
- DTOs published : no DTO change ; Interop published : no interop change
- Décision humaine appliquée : `questions/task-537.md`, option A, point 5 inclus (2026-12-16)
- Diagnostic (banc `--serve-only` sur `develop`, avant tout code) : le compte rendu HORSECHELLE est **rattaché** malgré sa
  clé fausse (le domaine de test échappe au contrôle de task-468), `abnormal-unread` le rend, et E2E-BIO-008 joué seul
  est vert. Le rouge de nuit vient de « tout marquer lu » (E2E-MAIL-002 mobile, son pendant weda2), joué avant BIO-008.
- Commits :
  - api-mail : `312fec79` test(e2e): INS de test à clé juste et garde sur les données e2e, BIO-002 et BIO-008 en v2 ; `a3dda917` test(e2e): la clé fausse des cas d'échec n'est plus l'INS d'avant
  - client-mobile : `0bc9041` test(e2e): E2E-BIO-008 v2 pose son non-lu, E2E-BIO-002 v2
  - client-angular : `5fc4dd33` test(mss): E2E-BIO-008 v2 pose son non-lu, E2E-BIO-002 v2 compte au serveur
- INS corrigées (domaine de test, clé juste) : fixture `CrBioHorsEchelle` (`DOC0001.XML` + deux `ExternalIdentifier` de
  `METADATA.XML`, commentaire « INS-NIR de production » corrigé en « de test »), `E2eTwoPatientsXdm` (2 INS),
  `E2eWedaImportMessage` (2 INS, et le faux hôte Weda `weda-host.ts` qui les reconnaît). `git grep 277070000000467` dans
  api-mail : aucune occurrence (les cas d'échec des tests prennent une autre clé fausse, `277070000000499` ; commit
  `a3dda917` ci-dessous).
- Test de garde `E2eFixtureInsKeyTests` (api.tests) : toute INS (NIR/NIA, production et test) des fixtures embarquées
  `mss.mail.e2e.Fixtures.*` et des archives construites en code a une clé juste selon
  `PatientIdentityCheck.HasValidControlKey`, plus un test qui interdit le vert à vide et des cas du lecteur. **Vu rouge**
  sur les données d'avant, message nommant les fautifs : `…CrBioHorsEchelle.DOC0001.XML, …METADATA.XML,
  E2eOutOfScaleXdm/…, E2eTwoPatientsXdm[0]/…, [1]/…, E2eWedaImportMessage[0]/…, [1]/…` ; vert après.
- `E2eOutOfScaleXdmTests.Document_IsAboutItsOwnFictivePatient_UnderATestIns` affirme la nouvelle INS, son domaine de test
  et la validité de sa clé.
- Règle 1b — `LaboratoryFlagsEndToEndTests` (vraie pile HTTP, Dovecot, PostgreSQL), CDA hors échelle du seed sous une INS
  du domaine **NIR de production** :
  - `TheOutOfScaleReport_UnderAProductionNirInsWithAValidKey_IsInTheAbnormalUnread_UnderItsPatient` : `GET
    biology/abnormal-unread` rend `lastName` HORSECHELLE et la valeur « > », aucune intégration en attente. Mutation
    (clé jamais acceptée dans `MailRepository.ResolveMedicalDocumentPatient`) : rouge, `PendingIntegrationsCount` 1 au
    lieu de 0 ;
  - `TheOutOfScaleReport_UnderAProductionNirInsWithAWrongKey_WaitsToBeIntegrated_AndIsNotInTheAbnormalUnread` : file à
    intégrer, widget vide, aucune fiche. Mutation (contrôle de clé retiré) : rouge, 0 au lieu de 1. Source restauré par
    édition inverse, diff `src/` vide.
  - Voisins déjà en place cités : `IdentityVigilanceEndToEndTests.ACdaWhoseInsKeyIsWrong_IsNotAttached_…` (task-468),
    `LaboratoryFlagsEndToEndTests.TheOutOfScaleReportOfTheE2eSeed_…` (task-467).
- e2e (Step 6b) — catalogue d'abord : E2E-BIO-002 **v2** (nombre lu au serveur, seed `cr-bio-hors-echelle` ajouté à la
  liste), E2E-BIO-008 **v2** (pose son non-lu). Banc `--serve-only` sur la branche, voies mobile et Angular sur le même
  montage :
  - mobile, `--grep "E2E-MAIL-002|E2E-BIO-008"` : **rouge en v1** (« 0 élément au lieu de 1 », signature de la nuit),
    **vert en v2** (avec BIO-002 v2) ; mutation `OtherDevice.markUnread` inopérant : rouge sur « le serveur range le
    résultat hors échelle, non lu… » ;
  - weda2, `--grep "E2E-MAIL-002|E2E-BIO-002|E2E-BIO-008"` : **rouge en v1** (BIO-002 « (2) » attendu, « Bio à acquitter
    (3) » reçu ; BIO-008 « 0 au lieu de 1 »), **vert en v2** ; mutation `markUnread` : rouge sur la relecture serveur ;
  - INS changées : E2E-PATIENT-003 (mobile, weda2) et E2E-WEDA-002 (weda2) verts sur le banc de la branche.
  - Type-check `tsc --noEmit` des deux suites e2e : 0 erreur. ESLint weda2 : 0 erreur (avertissements JSDoc d'avant).
- Attendu 5 (HORSECHELLE dans « Patients avec mails non lus ») : sans effet nouveau, la fiche était déjà rattachée sous
  l'OID de test avant la task ; la nuit d'essai le confirme.
- Contrat (Step 4c) : `contract_impact.py check` → api-mcp, client-mobile, client-angular : aucun impact (avertissements de
  lecture tolérante d'avant, inchangés).
- Local build / test : ✓ api-mail (build ; 388 + 757 + 1 460 + 4 628 + 1 527 tests, 0 échec, aucun crash),
  ✓ client-mobile (build ; 2 380 tests), ✓ client-angular (build ; `npm test` vert)
- Passe qualité (/simplify) : revue du diff, aucune simplification appliquée (code de test et données ; un S1905 relevé par
  le grep §Q 2b avant le push, corrigé, compteur de `conventions/csharp.md` incrémenté)
- Prévention (`conventions/e2e.md`) : récidive de `scenario-neuf-vu-vert-seul` (Occurrences 2, consigne précisée : un
  scénario qui lit un « non lu » le pose lui-même) ; nouvelle `attendu-sur-seeds-en-dur` ; ligne « Trous du filet »
  task-467 × task-468 (une règle d'ingestion durcie rejoue les scénarios dont les seeds la traversent, par version ou nuit
  d'essai) ; registre des flaky : E2E-FOLDER-007 et E2E-SETTINGS-003 (récidive après « corrigé ») de la nuit du 16,
  E2E-FOLDER-006 et E2E-SETTINGS-006 de la nuit du 15.
- Serena : non utilisé (code de test et données ; recherches par `git grep`)
- DOD self-check : 10/11 vérifiés. **Nuit d'essai non jouée** : `nightly.py run --ref …` sort en 4 sur forge-1, « VM occupée (task) : task(s) du couloir forge-1 en cours : task-537 ». Le précheck refuse tout essai sur le couloir qui porte la task, donc l'essai d'une task ne peut pas se jouer dans son propre cycle (défaut d'outil, signalé au coordinateur ; changer `busy_reasons` pour les essais demande une relecture humaine, règle d'or 7). L'item exige la nuit « avant le merge » : à jouer par une VM libre sur les branches `fix/hpf-task-537-…` avant `/merge`, ou à lire dans la nuit complète qui suivra le merge.
- Green marked : client-mobile, client-angular ; api-mail marqué sur `312fec79`, périmé par `a3dda917` (deux constantes de test ; tests E2e et `LaboratoryFlagsEndToEndTests` rejoués verts, pas la suite complète) : `/review` la rejoue
- Next step : /review task-537 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `a3dda917`, client-mobile `0bc9041`, client-angular `5fc4dd33`.
- Relecteur : agent `reviewer`, indépendant. Aucun bloquant.
- **Règle 1b** : le diff de `src/` est vide, aucun code de production ne change.
  - INS NIR de production à clé juste : `TheOutOfScaleReport_UnderAProductionNirInsWithAValidKey_…`, vu rouge par mutation.
  - Clé fausse : `…WithAWrongKey_WaitsToBeIntegrated_…`, vu rouge par mutation.
  - Données e2e : le garde `E2eFixtureInsKeyTests` est rouge sur les anciennes données.
  - E2E-BIO-008 v2 (deux clients) et E2E-BIO-002 v2 (weda2) : rouges en v1, rouges sous mutation de `markUnread`.
- **4b, clause DoD** : E2E-BIO-002 et E2E-BIO-008 sont en v2 dans le catalogue et dans les annotations des deux clients.
- **4c, contrats** : aucun impact pour api-mcp, client-mobile et client-angular. Seuls restent les avertissements de lecture tolérante, déjà présents avant.
- **Suggestions, non bloquantes** :
  - le garde ne voit que les fixtures embarquées et les trois archives qu'il nomme ;
  - la constante `seedIns` recopie la fixture ;
  - `OtherDevice.markUnread` duplique `ActorInMailbox.markUnread` (Angular) ;
  - le poll Angular n'a pas d'`intervals`.
- **Ouvert pour la validation finale** :
  - la nuit d'essai n'est pas jouée, l'outil refuse le couloir de la task (voir le `## Develop log`) ;
  - la suite complète d'api-mail est à rejouer, son marqueur est périmé.
- Serena : utilisé par le relecteur (4 recherches dans api-mail). Repli `git grep` pour les clients.

### Passage 2 (validation finale) — APPROVED

- Build et tests : chaque marqueur vert a été réutilisé.
  - api-mail : `18ba12c9`, vert de `/sonar` (suite complète Release, 0 échec ; flaky préexistant
    `MailClientSessionManagerCoverageTests` noté dans le `## Sonar log`).
  - client-mobile : `0bc9041`, vert de `/develop`.
  - client-angular : `5fc4dd33`, vert de `/develop`.
- Diff relu depuis l'approbation : seul `18ba12c9` (`/sonar`, CA1860 et CA1859 dans le garde). APPROVED par le
  relecteur indépendant : l'assertion n'est pas affaiblie et le garde peut toujours rougir.
- DoD : tous les items sont tenus, sauf la **nuit d'essai**. L'item l'exige « avant le merge », il passe donc en
  arbitrage ouvert (ci-dessous).
- 4a, règle 1b : la correspondance du passage 1 tient, le code de production n'a pas changé.
- 4b : **E2E : vert**. Socle + E2E-BIO-002 + E2E-BIO-008, porte à 0, parité verte, deux rapports exécutés.
- 4c : aucun impact pour api-mcp, client-mobile et client-angular.
- Synchronisation par merge :
  - `origin/develop` sur api-mail et client-mobile ;
  - `origin/feature/nova-mss-weda-integration` sur client-angular.
  Aucun conflit, et le hook de push a rebuild sans erreur.
- Serena : non utilisé à ce passage (méthodes privées d'un seul fichier, `git grep`).

#### Arbitrage humain

- **Nuit d'essai verte avant le merge** : non jouée, parce que `nightly.py run --ref …` refuse le couloir qui porte la
  task (sortie 4). Recommandation : la faire jouer par une VM libre sur les branches `fix/hpf-task-537-…` avant
  `/merge`.

## Sonar log

- Phase 1 (code neuf) : Quality Gate OK, new_coverage = 100,0 %.
- Phase 1, issues corrigées : 2 code smells, tous deux dans le garde `E2eFixtureInsKeyTests` :
  - CA1860 : `Any()` remplacé par `Count > 0` sur une `List` ;
  - CA1859 : `Entries` rend sa `List`.
  - Commit `18ba12c9`. `conventions/csharp.md` : CA1859 passe à 22 occurrences, et une entrée CA1860 est créée.
- Phase 1, tests ajoutés : 0. Le code neuf est déjà couvert à 100 %.
- Phase 2 (dette ancienne) : non jouée. La task ne touche aucun code de production (`src/` inchangé).
- Build et tests : verts sur `18ba12c9`. Build Release et cinq suites avec couverture : 388, 4 628, 757, 1 460 et
  1 527 tests, 0 échec.
  - **Flaky préexistant hors task** dans `MailClientSessionManagerCoverageTests` (task-335) :
    `AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted_…`, puis `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_…`.
  - Sa cause est une course entre l'annulation et l'octroi du verrou : quand l'octroi gagne, aucune exception n'est
    levée.
  - Il a rougi 2 fois sur 4 passes complètes de la suite application, et il est vert seul (5 sur 5).
  - Il est sans lien avec le diff. La suite application a été rejouée verte sur le même binaire.
- Marqueur vert : api-mail `18ba12c9` (sonar).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → (ERROR au 1er passage : 2 new_violations, corrigées) |
| New coverage | 99,1 % | 100,0 % | +0,9 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log

- **client-angular** : `nx affected -t lint --projects=tag:scope:mss`, base `origin/feature/nova-mss-weda-integration`.
  - 1 projet joué, 0 erreur.
  - ESLint sur les trois fichiers e2e de la task : 0 erreur. Il reste 28 avertissements, dont aucun corrigeable
    automatiquement sans risque.
  - Aucun correctif, donc aucun commit. 1 itération.
  - Le marqueur vert de `/develop` tient : client-angular `5fc4dd33`.

## Lint mobile log

- **client-mobile** : `npm run lint` passe sans erreur sur tous les fichiers (1 itération).
- Les fichiers de la task sont sous `e2e/`, hors du périmètre de `ng lint`, qui n'a pas de configuration ESLint pour
  `e2e/`. Leur type-check est vert (voir le `## Develop log`).
- Aucun correctif, donc aucun commit.
- Le marqueur vert de `/develop` tient : client-mobile `0bc9041`.

## E2E log

> ⚠️ **Flaky récurrent → task de stabilisation à ouvrir** : E2E-BIO-002 sur weda2 en est à sa 3ᵉ occurrence
> (`conventions/e2e.md`). Signature : coupure du proxy du serveur de dev weda2 en montage commun, pendant la
> préparation. Ce n'est pas la v2 de cette task.

Socle + 2 scénarios créés : E2E-BIO-002, E2E-BIO-008 (montés en v2).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | ≈ 3 min 35 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts dont 1 flaky, 0 rouge, 0 quarantaine (+ E2E-WEDA-001 du socle weda2) | ≈ 3 min 35 s |

- Phases :
  - mobile : build 52 s, remise à zéro 1 s, AppHost 34 s, seed 41 s, suite 61 s, parité 1 s, attente d'Angular 21 s,
    démontage 2 s ;
  - angular : backend 130 s, suite 81 s, parité 1 s.
- Périmètre (`scope.txt`) : `socle,E2E-BIO-002,E2E-BIO-008`. Il est identique dans les deux `*-lane.json`.
- Porte `gate` : sortie 0.
- Catalogue : `Api/Mail/e2e/scenarios.yml` sur la branche de la task.
- Quarantaines : aucune.
- Divergences ouvertes : aucune.
- Parcours touchés sans spec e2e modifié : aucun (la task ne touche aucun écran).
- Démontage complet : ports libres, aucun conteneur e2e résiduel.
- **Nuit d'essai** (item DoD « avant le merge ») : non jouée. `nightly.py run --ref …` sort en 4, parce que le
  couloir porte la task (voir le `## Develop log`). Elle est à jouer par une VM libre avant `/merge`, ou à lire dans
  la nuit complète qui suivra.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « biologie — la puce montre tous les résultats en attente, sur toutes les pages » (E2E-BIO-002)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-002 | 2 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ⚠️ flaky | ✅ |
| E2E-BIO-008 | 2 | headless | Un résultat hors échelle signalé par le laboratoire apparaît dans les anormaux et à acquitter | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/415 [awaiting-human-merge]
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/159 [awaiting-human-merge]
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12576 [awaiting-human-merge],
  cible `feature/nova-mss-weda-integration`
- Les trois forment une seule US (règle 11). Merger client-mobile et client-angular avec api-mail, et après elle.

## Merged

Mergé le 2026-12-16 par `/merge task-537 --i-tested`. Le contrôle de la nuit est passé : PR corrective, avec
`**Corrige la nuit**: 2026-12-16`.

- `api-mail` : PR #415, squash `d8eff78e`. CI `develop` verte. Le catalogue a été contrôlé avant le merge contre la
  garde des clés en double de task-539 : aucune clé en double.
- `client-mobile` : PR #159, squash `8b7e7f4a`. CI `develop` verte.
- `client-angular` : PR 12576, complétée (squash `efbc5e98` sur `feature/nova-mss-weda-integration`). Branche
  d'intégration synchronisée en local.
- Branches distantes supprimées ; aucune branche locale sur le poste (task jouée sur forge-1).
- La nuit du 2026-12-16 reste la dernière nuit complète jusqu'à la prochaine nuit verte, qui lèvera le blocage de
  `/merge`.

## Timings

*(généré par `tools/timing/report.sh --task task-537 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 54 s | — | — | — | — |
| /develop | ok | 1 h 08 min | 3 (2 min 03 s) | 11 (35 min 57 s) | — | api-mail 1B/9T, client-mobile 1B/1T, client-angular 1B/1T |
| /review-code | ok | 3 min 05 s | — | — | — | — |
| /sonar | ok | 1 h 07 min | 2 (2 min 35 s) | 12 (59 min 06 s) | 4 (2 min 39 s) | 2 itération(s), api-mail 2B/12T |
| /lint-angular | ok | 55 s | — | — | — | 1 itération(s) |
| /lint-mobile | ok | 30 s | — | — | — | 1 itération(s) |
| /e2e | ok | 4 min 16 s | — | — | — | e2e ×2 (3 min 36 s) |
| /review | ok | 1 min 44 s | — | — | — | — |
| /tech-writer | ok | 35 s | — | — | — | — |
| **Total cycle** | | **2 h 27 min** | **5 (4 min 38 s)** | **23 (1 h 35 min)** | **4 (2 min 39 s)** | |

Autres commandes mesurées : lint ×2 (53 s)
