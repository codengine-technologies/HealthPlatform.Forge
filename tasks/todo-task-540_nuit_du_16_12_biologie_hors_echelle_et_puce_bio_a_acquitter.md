# todo-task-540 — Nuit du 16/12 : biologie hors échelle et puce Bio à acquitter

**Repos**: api-mail, client-angular, client-mobile *(client-mobile : E2E-BIO-008 y est rouge aussi. La cause
est probablement dans api-mail, que les deux clients partagent. Si le correctif ne touche pas le mobile, sa
branche reste vide et n'ouvre aucune PR.)*
**Corrige la nuit**: 2026-12-16
**Dependencies**: aucune (task-467, task-468 et task-534 sont mergées)
**Epic**: E025

## Objectif

La nuit e2e du 2026-12-16 est **rouge** (`metrics/e2e-nuit/2026-12-16.md`, VM forge-1, api-mail `6c69f5c6`,
client-mobile `d27c66d6`, client-angular `2294a849`) sur deux scénarios :

- **E2E-BIO-008** (« Un résultat hors échelle signalé par le laboratoire apparaît dans les anormaux et à
  acquitter »), rouge sur **les deux clients** ;
- **E2E-BIO-002** (« La puce Bio à acquitter montre tous les résultats en attente, sur toutes les pages »), rouge
  sur **Angular seulement**.

Tant que cette nuit est la dernière nuit complète, `/merge` refuse toute PR sauf celle-ci (task-527, règle 8).
task-535 et task-539 ont déjà été mergées en forçant ce refus : la nuit rouge doit être levée par un correctif,
pas par d'autres passe-droits.

Le médecin doit retrouver, dans le tableau de bord des résultats anormaux non lus, le compte rendu dont le seul
résultat est signalé « > » (au-dessus de l'échelle de mesure) par le laboratoire, sous le nom de son patient.
C'est la promesse de task-467 : un code anormal du laboratoire n'est jamais perdu.

## Ce qui est établi (lecture du 2026-12-16)

Rapports de la nuit relus sur forge-1 (`~/e2e-nuit/out/2026-12-16/`, lecture seule).

### E2E-BIO-002, Angular : le test compte les seeds au lieu de lire le serveur

- Constat : la puce affiche « Bio à acquitter (3) », et le test attend « (2) »
  (`front/e2e/mss-e2e/specs/functional.e2e.ts`, test `scenario('E2E-BIO-002', 1)`, vers la ligne 3411).
- Cause : la spec Angular construit la liste des résultats en attente à partir de **deux seeds nommés**
  (`cr-bio-a-acquitter`, `cr-bio-hprim`). task-467 a ajouté un troisième seed en attente, `cr-bio-hors-echelle`.
  Le serveur en annonce donc trois, ce qui est juste.
- La spec mobile du même scénario lit la liste du serveur (`other.pendingBiologyUids()`) et reste verte. Le
  produit n'est pas en cause : c'est le test Angular qui a vieilli.
- Pourquoi la tâche ne l'a pas vu : task-467 a joué le socle et ses propres scénarios (BIO-001, 008, 009,
  SEARCH-008), pas BIO-002 (option A de task-527). Le seed ajouté a changé le compte d'un scénario voisin, que seule
  la nuit rejoue.

### E2E-BIO-008, deux clients : le patient hors échelle n'est plus dans les anormaux non lus

- Constat : la ligne du patient `HORSECHELLE` est absente des anormaux non lus. Mobile :
  `[data-testid^="abnormal-row-"]` filtré sur `HORSECHELLE`, 0 élément au lieu de 1. Angular :
  `abnormal-biology-patient` filtré sur `HORSECHELLE`, 0 élément. Le scénario est rouge aux deux essais
  (`retries: 1`) : ce n'est pas un test instable.
- Le compte rendu est pourtant compté en attente (la puce Angular annonce 3, et il en fait partie selon la
  lecture du seed). Il est donc reçu et classé biologie. C'est sa présence **dans les anormaux, sous le nom de son
  patient**, qui manque.
- Encadrement : BIO-008 était **vert** dans le cycle de task-467 (api-mail `b7be4f44`, les deux voies, le
  2026-12-15). Merges suivants sur api-mail, dans l'ordre :
  - `d3feac5c` task-468, « HPRIM et INS — chaque document au bon patient » ;
  - `be44d483` task-469 ;
  - `eb3dec03` task-530 ;
  - `f7b7f2b2` task-532 ;
  - `6c69f5c6` task-534, « HPRIM : afficher le patient et le contenu ».

  task-468 et task-534 touchent le rattachement et l'affichage du patient : ce sont les suspects. **La cause
  reste à établir.**

## Règles

1. **E2E-BIO-002, Angular** : la spec lit les résultats en attente **sur le serveur**, comme la spec mobile. Elle
   ne les compte plus à partir d'une liste de seeds nommés. Les deux prémisses restent : une page plus petite que la
   liste, et un résultat en attente hors de la page 1. Le scénario passe en **version 2** au catalogue et dans les
   deux clients : la tâche le rejoue ainsi elle-même (périmètre « socle + scénarios montés de version »).
2. **E2E-BIO-008** : trouver le merge qui l'a cassé.
   - Méthode : rejouer le seul scénario (`--serve-only` + `npx playwright test --grep E2E-BIO-008`) sur api-mail à
     `014335e6` (merge de task-467), `d3feac5c`, puis `6c69f5c6`. On peut aussi passer par
     `python Tools/e2e/nightly.py run --ref api-mail={branche jetable}`.
   - Corriger la cause, là où elle est. Le correctif **garde les règles de task-468** : chaque document reste
     rattaché au bon patient, et un document sans patient identifié ne reçoit pas un patient par défaut.
   - Si corriger BIO-008 oblige à choisir entre la promesse de task-467 et une règle de task-468 ou task-534 :
     `questions/task-540.md`, **arbitrage humain** (identito-vigilance).
3. **Pas de quarantaine, pas de divergence** : la forge n'en pose pas (task-347). Les deux scénarios sont
   corrigés, pas mis de côté.
4. **Trou du filet (règle d'or)** : la leçon de BIO-002 va dans `conventions/e2e.md`, « un compte affirmé par un
   test e2e se lit sur le serveur, jamais sur une liste de seeds nommés, puisqu'un seed ajouté par une autre task le
   change ». Si BIO-008 révèle un autre piège (régression qu'aucune task n'a rejouée), elle y est notée aussi.

## Definition of Done

- [ ] Cause de E2E-BIO-008 établie et écrite dans le `## Develop log` : le merge fautif, le code en cause, et
      pourquoi le cycle de ce merge ne l'a pas vu
- [ ] Correctif de E2E-BIO-008 avec un test d'intégration api-mail (règle 1b), si la cause est dans api-mail : le
      compte rendu dont le seul résultat est « > » ressort parmi les anormaux non lus, avec le nom de son patient,
      lu dans la réponse réelle de la route du tableau de bord. Vu rouge sur `develop`, vert après
- [ ] Tests unitaires de la branche corrigée (≥ 1 par branche modifiée), dans le dépôt de la cause
- [ ] Scénario E2E-BIO-002 versionné (v2) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans les deux clients :
      Angular lit les résultats en attente sur le serveur ; mobile monte la version de sa spec
- [ ] E2E-BIO-008 et E2E-BIO-002 vus **rouges** puis **verts** sur les deux clients, sorties consignées dans le
      `## Develop log` :
      - BIO-002 : rouge sur `develop` (Angular), vert après ;
      - BIO-008 : rouge à `6c69f5c6`, vert après le correctif.
      Si BIO-008 n'est pas monté de version, il est rejoué par `--serve-only` + `--grep`, sortie consignée
- [ ] Règles de task-468 intactes : ses tests (E2E-PATIENT-005 et les tests d'intégration du rattachement) restent
      verts
- [ ] `conventions/e2e.md` : ligne « compte lu sur le serveur, jamais sur des seeds nommés » (et toute autre leçon
      de BIO-008)
- [ ] Build et tests verts : api-mail (`dotnet build` / `dotnet test HealthPlatform.Api.Mail.sln`), client-angular
      (`npm run build`, `npm test`), client-mobile si touché
- [ ] `## E2E log` vert : socle + scénarios montés de version (BIO-002 v2, et BIO-008 s'il est monté), sur les deux
      clients
- [ ] Aucune donnée de santé en clair dans les logs : les données de test restent fictives (patient `HORSECHELLE`)

## Manual Test Plan

1. **Avant** (`develop`), sur le poste, par `/recette task-540` ou le lancement habituel (AppHost profil `https`,
   weda2 https://localhost:4200, mobile http://localhost:8100) :
   - dans une boîte qui reçoit un compte rendu de biologie dont le seul résultat est signalé « > » par le
     laboratoire, ouvrir le tableau de bord des résultats anormaux non lus ;
   - attendu sur `develop` : le patient de ce compte rendu manque (le défaut).
2. **Après** (branches de la task) :
   - le patient apparaît dans les anormaux non lus, sous son nom, sur weda2 et sur le mobile ;
   - ouvert, le résultat est marqué anormal, jamais affiché comme normal ;
   - il figure parmi les messages de la puce « Bio à acquitter ».
3. **Puce « Bio à acquitter »** : le nombre annoncé égale le nombre de messages listés une fois la puce activée,
   y compris ceux d'une autre page, sur les deux clients.
4. **Rattachement (task-468)** : un compte rendu HPRIM et un CDA avec INS restent rattachés à leur patient, et un
   document sans patient identifié n'en reçoit pas un d'office.
5. **Nuit suivante** : la première nuit complète après le merge est verte sur E2E-BIO-002 et E2E-BIO-008, ce qui
   lève le blocage de `/merge`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : biologie (comptes rendus de laboratoire reçus par MSSanté) et médecine de ville (lecture par
  le médecin)
- **Vague Ségur** : hors Ségur — correction d'une régression d'affichage, sans exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence nouvelle ; la task rétablit un comportement de
  task-467
- **INS** : inchangé. La task ne modifie ni la qualification ni la source de l'INS. Si la cause touche le
  rattachement patient de task-468, les règles d'identito-vigilance de task-468 sont gardées, et tout conflit
  passe par l'arbitrage humain (règle 2)
- **Authentification PS** : inchangée (PSC / e-CPS, eIDAS substantiel, comme le reste de la messagerie)
- **Habilitations** : inchangées (règle 14 : accès à la base de la boîte par le verdict de l'opérateur)
- **Interop CI-SIS** : CDA r2 (compte rendu d'examens de biologie) et HPRIM, lus sans changement de format ;
  interprétation des codes d'anomalie du laboratoire (« > », hors échelle) inchangée depuis task-467
- **Tracé PGSSI-S** : inchangé. Aucun évènement nouveau ; la lecture et l'acquittement restent tracés au nom de
  leur auteur (règle 14)
- **Consentement patient** : non applicable — aucun partage nouveau
- **Référentiels métier** : LOINC et codes d'anomalie HPRIM / CDA (interprétation du laboratoire), lus sans
  changement
- **Hébergement HDS** : oui — environnement de la messagerie inchangé. Données de test fictives uniquement
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Notes pour la chaîne

- **Corrige la nuit** : ce champ laisse passer la PR à `/merge` malgré la nuit rouge du 2026-12-16. Il ne vaut que
  pour cette task.
- **Périmètre e2e** : le montage de version de BIO-002 (et de BIO-008 si son test change) fait entrer ces scénarios
  dans la voie de la task. Sans montage de version, la tâche ne les rejouerait pas, et seule la nuit les verrait.
- **Piste d'amélioration de la chaîne, hors périmètre** : un seed ajouté par une task peut changer le résultat d'un
  scénario voisin qui partage la boîte (cas BIO-002). Faire entrer dans le périmètre de la tâche les scénarios
  dont les seeds voisinent avec un seed ajouté est une task du plan de contrôle à part, à proposer après celle-ci.
- **Pilotage** : task produit (api-mail, client-angular, client-mobile), jouable par `/pilote` sur une VM. Elle ne
  touche aucun porteur de contrat.
