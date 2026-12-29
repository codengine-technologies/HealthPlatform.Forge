# task-636 — « Traiter les résultats sans anomalie » laisse à traiter les résultats que l'application n'a pas lus

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: desktop-dev-x2c
**Reprises**: 2
**Synchronisations**: 1
**Dependencies**: task-630
**Type**: fix
**Catégorie**: BUG
**Priorité**: haute
**Epic**: E009

## 🩺 Explication métier — Point de vue du médecin

Dans la vue « Biologie », « Traiter les résultats sans anomalie » vous débarrasse en un geste des résultats normaux. Mais un
résultat reçu **seulement en PDF ou en texte** est traité lui aussi. L'application n'a pas su en lire les valeurs : elle ne sait
pas s'il est normal. Un résultat anormal peut donc quitter « À traiter » sans avoir été lu.

Après cette task, ce geste ne touche que les résultats que l'application a pu lire. Les autres restent à traiter.

## Objectif

L'absence de signalement ne vaut plus « sans anomalie » : il faut des résultats lus, et aucun signalé.

## Ce qui est établi (lu dans le code, api-mail `a816cb3e`, non reproduit)

- `MailHandlingQueries.WithoutAnomaly` garde tout message dont **aucun résultat n'est signalé**. Un message sans aucun résultat
  lu remplit cette condition.
- Le scénario `E2E-TRIAGE-006` (v1) décrit le message traité comme « sans résultat signalé », sans exiger qu'il ait été lu. Le
  test d'intégration `HandlingTheBiologyViewWithoutAnomaly_…` ne couvre que des résultats lus : le défaut lui échappe.
- Web et mobile demandent une confirmation dont le texte ne dit rien des résultats non lus.

## Règles métier

- **R1** — Un message est « sans anomalie » si **chacun** de ses documents médicaux porte au moins un résultat lu, et si aucun
  résultat du message n'est signalé par le laboratoire.
- **R2** — Au moindre doute, le message reste à traiter : aucun document médical reconnu, un document sans résultat lu, ou un
  document lu à côté d'un autre qui ne l'est pas.
- **R3** — Le signalement du laboratoire reste le seul critère d'anomalie. Jamais une comparaison aux bornes (garde de task-392).
- **R4** — La confirmation le dit, avec le même texte sur le web et le mobile : « Traiter les résultats sans anomalie ? Les
  messages dont les résultats n'ont pas pu être lus (PDF, texte) restent à traiter. »
- **R5** — Inchangé : ce geste n'acquitte rien, et « Annuler » rend l'état d'avant.
- **R6** — Les messages déjà traités par erreur ne sont pas rouverts : l'état enregistré ne dit pas si le médecin les a lus.

**Hors de la task** : lire les valeurs dans un PDF ; les autres traitements groupés, comme « Tout marquer comme traité », où le
médecin choisit de tout traiter.

**Limite connue** : une valeur hors des bornes que le laboratoire ne signale pas compte comme « sans anomalie » (R3).

## Definition of Done

- [x] Build et suites complètes verts dans les trois dépôts.
- [x] Test d'intégration de bout en bout pour `PUT /api/v1/mail/tags/emails/status/handled` avec `withoutAnomaly=true` : le
      résultat lu et normal est dans `Handled` ; un compte rendu PDF seul, un message sans document reconnu et un message mixte
      n'y sont pas, et restent à traiter à la relecture. Vu rouge (règle 1b).
- [x] Cas d'échec : une vue où aucun résultat n'est lu ne traite rien et répond sans erreur.
- [x] La requête reste bornée : plan relu sur une base de plus de 10 000 messages, sans parcours complet par message.
- [x] Texte de confirmation (R4) testé sur les deux clients.
- [x] Scénario `E2E-TRIAGE-006` en **v2**, sur `mobile` et `angular` : un résultat PDF seul, ajouté au jeu de test, reste à
      traiter ; le résultat lu et normal est traité ; le résultat signalé reste à acquitter. Socle et scénario verts.
- [x] Trou du filet : v2 prouvée rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Fiche `Api/Mail/docs/aide/biologie-acquitter-un-resultat.md` corrigée : elle prévient aujourd'hui que ce geste traite aussi
      les PDF. Version du scénario mise à jour dans son en-tête. `conventions/aide.md` lu avant.

## Manual Test Plan

1. Prendre une boîte de test avec, à traiter dans la vue « Biologie » : un résultat normal lu par l'application, un résultat
   signalé (⚠), et un résultat reçu seulement en PDF.
2. Choisir « Traiter les résultats sans anomalie » et lire la confirmation, puis confirmer.
3. **Attendu** : seul le résultat normal lu est traité. Le PDF et le résultat signalé restent « À traiter ».
4. « Annuler » : le résultat normal revient à traiter.
5. Refaire sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville — réception de biologie par MSSanté
- **Vague Ségur** : hors Ségur — correction d'un traitement groupé
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : lecture inchangée des comptes rendus CDA et HPRIM
- **Tracé PGSSI-S** : inchangé — chaque traitement est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : code d'interprétation posé par le laboratoire (règle existante)
- **Hébergement HDS** : inchangé
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-627-bug-un-refus-de-rattachement-de-boite (task-627 en archived-) → develop @2f2d5168.

- `api-mail` (pushed) : fix/hpf-task-636-traiter-les-resultats-sans-anomalie — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-636-traiter-les-resultats-sans-anomalie
- `client-mobile` (pushed) : fix/hpf-task-636-traiter-les-resultats-sans-anomalie — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-636-traiter-les-resultats-sans-anomalie
- `client-angular` (pushed, TFS) : fix/hpf-task-636-traiter-les-resultats-sans-anomalie — depuis feature/nova-mss-weda-integration

## Develop log

Commits (poussés) : api-mail `0d08fe1e` (correctif), `39aa5ea4` (passe qualité) ; client-mobile `5045e3d` ; client-angular `67cf10dc`.

**Le correctif** : `MailHandlingQueries.WithoutAnomaly` ne garde un message que si trois conditions tiennent. Il porte au moins un
document médical, chacun de ses documents a au moins une valeur lue (non vide), et aucun résultat n'est signalé par le
laboratoire. Aucune comparaison aux bornes (R3). Un seul appelant : `GetTagViewUidsAsync`.

**Preuves rouges**
- Intégration, sur le code d'avant : `HandlingTheBiologyViewWithoutAnomaly_LeavesEveryReportItCouldNotRead_AndUndoRestoresTheReadOne`
  et `…_WhenNoResultWasRead_HandlesNothing_WithoutError` rouges (les 5 messages non lus étaient traités), verts après.
- Composants, avant le nouveau texte : mobile 1 rouge sur 9, Angular 1 rouge sur 20, sur le texte de confirmation. Verts après.
- `E2E-TRIAGE-006` v2, défaut d'origine réinjecté puis api-mail recompilé : rouge sur les deux clients, sur l'assertion « le
  résultat non lu (PDF) reste à traiter ». Correctif restauré et recompilé : vert sur les deux.

**Suites complètes** (état final)
- api-mail : api 1 585, application 5 222 (1 ignoré), domaine 432, infrastructure 779, intégration 1 869 cas (3 ignorés), 0 échec.
  L'intégration en un seul processus a été coupée à 30 min, sans verdict. Elle a été rejouée en quatre lots parallèles
  (1 866 cas). Les 3 cas à GUID aléatoire que le filtre ne joue pas ont été joués à part, avec leur classe (9 sur 9).
- client-mobile : build vert, 2 612 tests. client-angular : build et tests de tous les projets verts.

**Plan de la requête** (12 000 messages) : les conditions ajoutées passent par index (`IX_MailMedicalDocuments_MailId`,
`IX_MailMedicalDocumentBiology_MedicalDocumentId`). 83 090 → 87 935 pages lues ; 309 → 477 ms, une seule mesure de chaque : la cause
de cet écart de durée n'est pas établie. Les pages lues (+6 %) et l'usage des index, eux, le sont.

- Passe qualité (`/simplify`) : les quatre angles relus dans la session, **sans** les quatre agents (consigne du worker : pas de
  sous-agent). Une simplification appliquée : `FlaggedDocuments()` partagé avec `PendingDocuments()`.
- Serena : utilisé (1 recherche)
- frontend-design : appliqué (texte de confirmation, web et mobile)
- Stitch : sans objet (libellé seul)
- Aide : fiche mise à jour (biologie-acquitter-un-resultat)
- Contrats : api-mcp, client-mobile, client-angular : aucun impact ; aucune branche sur `dtos-mss`
- Prévention : `conventions/e2e.md`, « Trous du filet »

**DOD** : tous les critères sont tenus, sauf « socle vert », joué par `/e2e` plus loin dans la chaîne.

### Reprise 1 après /review
- **S1** : la fiche dit maintenant que les résultats signalés restent à traiter même après « Pris connaissance », et qu'on les marque
  comme résolus un par un. Pas de test automatique possible sur le sens d'une phrase : relecture contre `WithoutAnomaly`.
  Prévention dans `conventions/aide.md` (`mot-de-la-fiche-contredit-ailleurs`).
- **S5** : `origine` de E2E-TRIAGE-006 cite la v2.
- **S4** : cause de l'écart de durée écrite « non établie ».
- api-mail `HEAD` : fiche et catalogue seulement, aucun code. Build vert, 73 tests des fiches et du catalogue verts. Vert complet non
  marqué : la suite entière sera rejouée par la suite de la chaîne.

### Synchronisation 1

- **api-mail** — tête avant fusion : 5810c089301f47830c7640bff74fe308e5605e4e ; base avant fusion : 2f2d51687cb60ace1eac6c392c838a4659f1b98e ; fusion : e384c8590b55b7d690fb63abdcc72c4e936d0124
  - Conflit `docs/aide/biologie-acquitter-un-resultat.md`, ligne `scenarios` : les deux côtés gardés (`E2E-TRIAGE-006: 2` de la task,
    `E2E-LIVE-002: 1` de task-635).
  - Point 4, dans le commit de fusion : `docs/aide/message-traiter.md` (task-632) disait que le geste traite aussi un PDF ou un texte
    non lu. La fiche décrit maintenant la règle de la task et cite `E2E-TRIAGE-006` v2, pour que `aide.py check` la suive.
- **client-mobile** — tête avant fusion : 5045e3d1b1e634b6fb9a87bdca3c8f58cf95f491 ; base avant fusion : 8c9bcecfcd3669f5940acbeacf1a9cfff342f523 ; fusion : 45ae331f205fece1486ce772720938addbd4001a. Aucun conflit.
- **client-angular** — tête avant fusion : 67cf10dc4c77d180e6daf62c4576d619b4cc7363 ; base avant fusion : b0b19c53590e5cb99f6c85139f50de065a9716d3 ; fusion : fd9c5dfc4a3cb197c0b750e721d03e4b3a8fe29b. Aucun conflit.
- **Suites** : builds verts dans les trois dépôts.
  - api-mail : application 5 240, infrastructure 780, api 1 588, domaine 432 ; intégration en trois lots parallèles, 1 889 cas dont 18 ignorés
    (8 min), plus la classe des 3 cas à GUID aléatoire que le filtre ne joue pas.
  - Un rouge au premier passage : `AnnuaireQuotaSharedRedisIntegrationTests.TwoInstances_SimultaneousSearches_…` (49 pour 48), instable
    déjà consigné par task-377, 397 et 404, fichier non touché ; vert 3 fois sur 3 rejoué seul.
  - client-mobile 2 617 ; client-angular 13 projets, sans cache.
- Aide : fiche mise à jour (biologie-acquitter-un-resultat, message-traiter). Contrats : aucun impact.
- Green marked : api-mail, client-mobile, client-angular.

### Reprise 2 après /review

Deux fiches d'aide seulement (`docs/aide/`), aucun code ni test modifié ; chaque phrase vérifiée dans le code.

- **B1** : les deux fiches disent maintenant qu'un message peut être traité avec une valeur anormale : valeur hors bornes non signalée,
  compte rendu lu en partie (`WithoutAnomaly` : une valeur lue suffit), PDF joint à côté de résultats lus.
- **S1** : le geste est dans « Plus d'actions sur la liste » et suit le filtre « Non lus » (`GetTagViewUidsAsync`).
- **S2** : la limite de 2 000 messages ne vaut pas pour la vue d'une seule étiquette (`FolderActionService`, sans limite de nombre).
- **S3** : sur le web, « Importer dans le dossier patient » traite aussi le message (`weda-import.component.ts`).
- Prévention : `conventions/aide.md`, entrée `avertissement-retire-trop-tot`.
- Validation : build vert, 26 tests des fiches verts, `aide.py check` à 0. Marqueur vert d'api-mail non posé : suite complète à rejouer
  par l'étape suivante. Aide : fiche mise à jour (biologie-acquitter-un-resultat, message-traiter). Serena : sans objet, aucun code modifié.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer`, verdict APPROVED sans bloquant (5 suggestions). La forge relève S1 en bloquant : la fiche que la task
  corrige décrit un comportement faux (étape 4d, point b).
- Relu : api-mail `39aa5ea4`, client-mobile `5045e3d`, client-angular `67cf10dc`.
- Serena : utilisé (4 recherches : 3 api-mail, 1 client-angular, complétées par git grep)
- Contrats : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
- Aide : fiche mise à jour (biologie-acquitter-un-resultat), une phrase inexacte (S1)
- 4a bis : aucun nom de test générique. 4b : `E2E-TRIAGE-006` v2 au catalogue et dans les deux clients.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Résultat lu et normal : traité, seul dans `Handled` | `HandlingTheBiologyViewWithoutAnomaly_LeavesEveryReportItCouldNotRead_AndUndoRestoresTheReadOne` | code d'avant |
| PDF seul, texte, sans document, mixte, valeur vide : restent à traiter | même test, relus « à traiter » | code d'avant (les 5 traités) |
| Aucun résultat lu : rien de traité, 200 | `…_WhenNoResultWasRead_HandlesNothing_WithoutError` | code d'avant |
| Annuler, aucun acquittement (R5) | premier test | inchangé |

#### À corriger par la reprise
- **S1** `Api/Mail/docs/aide/biologie-acquitter-un-resultat.md` : « les résultats signalés, tant qu'ils ne sont pas acquittés » est
  faux. Le geste écarte tout résultat signalé, même après « Pris connaissance ».
- **S5** `Api/Mail/e2e/scenarios.yml`, E2E-TRIAGE-006 : `origine` ne cite pas la v2 (task-636).
- **S4** `## Develop log` : l'écart de durée est attribué au bruit sans preuve ; l'écrire « cause non établie ».

#### Arbitrage humain
- **S2** (préexistant, hors diff, `CdaParsingService.cs:367`) : une ligne CDA sans valeur exploitable est écartée avant la lecture de
  son code d'interprétation. Un compte rendu avec un résultat normal lu et une ligne texte signalée par le laboratoire passerait donc
  pour « sans anomalie ». Aucun cas dans les jeux de test ; fréquence réelle inconnue. Recommandation : une task de suite sur la lecture.
- **S3** : un message avec un compte rendu lu et normal, plus un PDF joint non reconnu comme document médical, est traité. Conforme à
  R1 et R2. Recommandation : garder ainsi.

### Passage 2 (revue anticipée) — APPROVED

- approved at : api-mail `5810c089`, client-mobile `5045e3d`, client-angular `67cf10dc`.
- Relecteur : `reviewer`. Reprise relue en premier : rien de cassé. S1, S4 et S5 corrigés, aucune récidive.
- Suggestion ouverte, préexistante : la fiche (l. 99) dit « tant qu'un compte rendu reste à acquitter » pour « n'est pas résolu ».
- Contrats : aucun impact pour les trois consommateurs. Aide : fiche mise à jour (biologie-acquitter-un-resultat).
- Serena : indisponible pour ce passage (réponse vide), repli git grep. S2 et S3 restent à porter dans la PR.

### Passage 3 (validation finale) — APPROVED

- Build et tests : verts réutilisés (api-mail `5810c089` par /sonar ; client-mobile `5045e3d` et client-angular `67cf10dc` par /develop).
- Aucun commit depuis l'approbation du passage 2 : pas de nouveau diff à relire, le relecteur n'est pas relancé.
- Verrou 1b : tenu (table du passage 1). E2E : vert, E2E-TRIAGE-006 v2 joué sur les deux clients. DOD : tous les critères tenus.
- Contrats : aucun impact. Aide : fiche mise à jour (biologie-acquitter-un-resultat). Aucun retard sur les branches d'intégration.

### Passage 4 (synchronisation, conflit constaté avant le merge) — CHANGES REQUESTED

- Demande humaine du 2026-12-29 : rattraper `develop` après les merges de task-632 et task-635. Jouée sur le poste (couloir d'origine : forge-3).
- Conflit : api-mail, `docs/aide/biologie-acquitter-un-resultat.md`. client-mobile et client-angular : en retard d'un commit, sans conflit.
- Apporté par l'intégration : api-mail `e3ef746c` (task-632), `05af298b` (task-635) ; client-mobile `277f16a` ; client-angular `7e905474`.
- À joindre, demandé par l'humain : `docs/aide/message-traiter.md` (task-632) décrit le comportement d'avant task-636.

### Passage 5 (revue de la synchronisation) — CHANGES REQUESTED

- La fusion du code est correcte dans les trois dépôts : un seul conflit, les deux côtés gardés ; client-mobile et client-angular
  identiques à la fusion automatique rejouée ; aucun test perdu.
- Contrats : aucun impact pour api-mcp, client-mobile et client-angular.
- Aide : fiche mise à jour (biologie-acquitter-un-resultat, message-traiter) ; `liste-des-messages.md` déjà en retard, non bloquant.
- Serena : utilisé (3 recherches), complété par git grep. Relecteur : `reviewer`.

#### À corriger par la reprise

- **B1** : `message-traiter.md` et `biologie-acquitter-un-resultat.md` ne disent pas qu'une seule valeur lue par compte rendu suffit
  (`MailHandlingQueries.WithoutAnomaly`). Un compte rendu lu en partie, ou un PDF joint à côté de résultats lus, est traité même
  s'il contient une anomalie. L'ancienne fiche disait « Lisez ces documents avant » ; la résolution a retiré cet avertissement.
- **S1, S2, S3** (`message-traiter.md`, à vérifier dans le code) : le geste suit le filtre de la vue ; la limite de 2 000 messages ne
  vaut pas pour la vue d'une seule étiquette ; l'import dans le dossier Weda traite aussi le message.

#### Arbitrage humain

- Aucun nouveau. S2 et S3 du passage 1 restent ouverts, à porter dans la PR.

### Passage 6 (revue anticipée, après la reprise 2) — APPROVED

- B1, S1, S2 et S3 corrigés, aucune récidive. Règle 1b : sans objet, aucun comportement modifié.
- **approved at** : api-mail `cacb4232fbb011ea2446a1887ff47186c85a9728`, client-mobile `45ae331f205fece1486ce772720938addbd4001a`,
  client-angular `fd9c5dfc4a3cb197c0b750e721d03e4b3a8fe29b`.
- Contrats : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour (biologie-acquitter-un-resultat, message-traiter).
- Deux précisions non bloquantes, corrigées juste après l'approbation et à relire par la validation finale : **N1**, seul « Traiter les
  messages de la vue » échappe à la limite de 2 000 messages ; **N2**, l'import n'existe que dans Weda.
- Arbitrage humain : S2 et S3 du passage 1, à porter dans la PR.
- Serena : utilisé (3 recherches au passage 5, aucune nouvelle), complété par git grep. Relecteur : `reviewer`.

### Passage 7 (validation finale) — APPROVED

- Build et tests : vert de /sonar réutilisé pour api-mail (`6a5e32c1`), vert de /develop pour client-mobile (`45ae331f`) et client-angular
  (`fd9c5dfc`). Aucun retard sur les branches d'intégration.
- Diff relu depuis l'approbation : deux phrases de `message-traiter.md` (N1, N2), exactes. Rien d'autre.
- DOD : tous les critères tenus. Règle 1b : preuves du passage 2 inchangées, présentes dans le code fusionné.
- E2E : vert, socle + E2E-TRIAGE-006 v2 + E2E-LIVE-001 v2 et E2E-LIVE-002 v1 apportés par la synchronisation, sur les deux clients.
- Contrats : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour (biologie-acquitter-un-resultat, message-traiter).
- Arbitrage humain, dans les PR : S2 et S3 du passage 1.
- Serena : utilisé (3 recherches au passage 5), complété par git grep. Relecteur : `reviewer`.

## Sonar log
- Phase 1 (code nouveau) : Quality Gate OK, new_coverage 97,7 %, aucune issue à corriger, aucun test à ajouter
- `MailHandlingQueries.cs` : aucune ligne non couverte
- Phase 2 (dette ancienne) : **non jouée**. 24 issues restantes, toutes préexistantes et hors du périmètre de ce correctif (session
  IMAP, banc de charge, outils Python). L'étape est optionnelle.
- Build et suite complète (Release, avec couverture) : verts sur `5810c089`, intégration en quatre lots parallèles

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,6 % | 97,7 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

### Synchronisation 1 et reprise 2

- Analyse complète rejouée sur `6a5e32c1` : Quality Gate OK, new_coverage 96,8 %, coverage 97,5 %, 0 bug, 0 vulnérabilité, 0 hotspot.
- 25 code smells, **aucun dans un fichier de la task** : ils viennent d'autres tasks. SonarQube du poste, dernière analyse du 2026-12-16 :
  sa référence n'est pas celle de la VM, donc ces nombres ne se comparent pas au tableau ci-dessus.
- Build et suite complète en Release, avec couverture : verts. Unitaires 8 040 ; intégration 1 871 verts et 18 ignorés en trois lots
  parallèles, plus la classe à GUID aléatoire (9 sur 9). Vert marqué.

## Mutation log

**Mutation : 0,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `5810c089` (base `origin/develop`)
- Projets de tests : `mss.mail.infrastructure.tests` (entier), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 775 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailHandlingController.cs` | 0 | 0 | 7 | 0,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs` | 0 | 0 | 20 | 0,0 % | 5 |

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Services/Interfaces/IMailHandlingService.cs`, `src/Application/Services/Repository/IMailHandlingRepository.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs` (6).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.infrastructure.tests`, `mss.mail.api.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:122` | NoCoverage | Equality mutation | `b.PrimaryValue.Trim() != string.Empty` → `b.PrimaryValue.Trim() == string.Empty` |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:122` | NoCoverage | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:123` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!readResults.Any(b => b.MedicalDocument…` → `readResults.Any(b => b.MedicalDocumentI…` |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:123` | NoCoverage | Linq method mutation (Any() to All()) | `readResults.Any` → `readResults.All` |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:123` | NoCoverage | Equality mutation | `b.MedicalDocumentId == d.Id` → `b.MedicalDocumentId != d.Id` |

Autres survivants (reste des méthodes touchées) : 22.

### Synchronisation 1 et reprise 2

Mutation non rejouée : outillage absent sur ce poste (dotnet-stryker 5.2.0 introuvable). La mesure ci-dessus, faite sur la VM, reste valable :
les quatre fichiers visés sont identiques entre `5810c089` et `6a5e32c1`.

## Lint log
- client-angular (`mss-lib` et fichiers de la task) : 0 erreur, aucun avertissement sur une ligne ajoutée. Rien à corriger, aucun commit.
- client-mobile : 0 erreur, 0 avertissement. Rien à corriger, aucun commit.
- Les deux lints ont été joués en même temps ; chacun est mesuré sous son étape.
- Après la synchronisation 1 et la reprise 2 : les deux lints rejoués en même temps, 0 erreur dans les deux clients. Aucun commit.

## E2E log

Socle + 1 scénario créé + 2 apportés par la synchronisation — E2E-TRIAGE-006 (v2) ; E2E-LIVE-001 (v2), E2E-LIVE-002 (v1).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 4 verts, 0 flaky, 0 rouge, 0 sauté | 2 min 20 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 5 verts, 0 flaky, 0 rouge, 0 sauté | 2 min 05 s |

- Phases : mobile — montage 40 s, suite 97 s, démontage 3 s ; angular — attente du montage 40 s, suite 84 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`6a5e32c1`)
- Quarantaines : aucune. Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-LIVE-001 | 2 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-LIVE-002 | 1 | headless | Être prévenu d'un résultat biologique signalé par le laboratoire | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-TRIAGE-006 | 2 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse à traiter le résultat anormal et le résultat non lu | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Timings

*(généré par `tools/timing/report.sh --task task-636 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 46 s | — | — | — | — |
| /develop | ok | 1 min 24 s | 13 (6 min 20 s) | 31 (1 h 21 min) | — | api-mail 9B/24T, client-mobile 2B/3T, client-angular 2B/4T, reprise 2, fiches d'aide |
| /review-code | ok | 58 s | — | — | — | — |
| /sonar | ok | 9 min 43 s | 2 (1 min 19 s) | 16 (1 h 05 min) | 3 (58 s) | 1 itération(s), api-mail 2B/16T |
| /mutation | skipped | 0.8 s | — | — | — | mutation ×2 (12 min 56 s), outillage absent |
| /lint-angular | ok | 42 s | — | — | — | — |
| /lint-mobile | ok | 1.0 s | — | — | — | — |
| /e2e | ok | 2 min 43 s | — | — | — | e2e ×4 (5 min 43 s) |
| /review | ok | 1 min 02 s | — | — | — | — |
| /tech-writer | ok | 10 s | — | — | — | — |
| /merge | ok | 6 min 06 s | — | — | — | — |
| **Total cycle** | | **23 min 41 s** | **15 (7 min 39 s)** | **47 (2 h 27 min)** | **3 (58 s)** | |

Autres commandes mesurées : lint ×4 (1 min 42 s)

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/463 — `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/172 — `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12997 — `awaiting-human-merge`

## Merged

- **2026-12-29**, sur `/merge 636 --i-tested` de l'humain.
- `api-mail` : `b4496f210733059efde964cc52a7f37be72388ef` (PR #463, squash).
- `client-mobile` : `94e9bbf98e0d6b46f147f4b7574b05435d156acf` (PR #172, squash).
- `client-angular` : `af6a02ec61e83b46ba651d7d75c5602fb9bd9db4` (PR 12997, squash) sur `feature/nova-mss-weda-integration`.
- Branches distantes et locales supprimées. Aucune branche staging.
- CI de `develop` verte : api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52580089990 (compilation, sans les tests),
  mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52580118073. CI d'Azure DevOps non vérifiée.
- Nuit e2e du 2026-12-29 verte (avant ce merge).
- **Reste ouvert** : ligne CDA signalée mais sans valeur exploitable, écartée à la lecture (`CdaParsingService`). Task de suite recommandée.
