# task-612 — Prénom contraire et retour en arrière sur un document porteur d'une INS

**Repos**: api-mail, interop-cda, client-angular, client-mobile
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: E009
**Type**: fix

> Demande humaine du 2026-12-25. Constats E2 et O1 de l'épreuve « rattachement d'un document au bon patient » :
> `Docs/audits/epreuves/2026-12-24-rattachement-patient/rapport.md`.

## Constat

Lu ou joué sur api-mail `c878088b`.

1. **Le prénom n'est jamais comparé** (joué : 147 documents mal rangés sur 231 cas générés). `PatientIdentityCheck.TraitsContradict`
   compare le nom de naissance et la date de naissance. Si un émetteur met l'INS d'un jumeau sur le document de l'autre,
   le document entre dans le mauvais dossier, sans alerte.
2. **L'erreur ne se corrige pas à l'écran** (lu dans le code, non joué). Les deux clients ne montrent « Changer de
   patient » et « Détacher » que pour un document **sans** INS (`isAttachedByHand`, `manual-attachment-panel.component.ts`).
   Un document porteur d'une INS refusée, puis rangé à la main dans la mauvaise fiche, n'a donc aucun bouton, alors que
   le serveur accepterait la correction (task-468).
3. **Le serveur verrouille le reste** (joué : 409). Un document rangé dans la fiche de sa propre INS ne peut être ni
   détaché ni déplacé (`ManualAttachmentRefusal`, `CarriesIns`), même quand l'INS est celle d'un autre.
4. **Le prénom gardé n'est pas toujours celui de naissance.** `CDAParser.SetPatientRecord` écrase le prénom à chaque
   balise et garde le dernier. Compté le 2026-12-25 sur les 310 CDA de test du poste (données synthétiques) : **285**
   portent un dernier prénom différent du premier. Formes rencontrées : liste complète, puis prénom de naissance (`BR`),
   puis prénom utilisé (`CL`) ; ou prénom de naissance, puis un second prénom sans qualificatif. Comparer le seul prénom
   gardé enverrait des documents justes dans « à intégrer ».

**Fréquence** : rare. Il faut une erreur de l'émetteur entre deux personnes de même nom et de même date de naissance (ou
sans date). **Gravité** : critique, le document d'un patient se lit dans le dossier d'un autre.

## Objectif

Un document dont le prénom contredit la fiche n'est plus rangé seul. Quand un document est quand même dans la mauvaise
fiche, le médecin le corrige à l'écran, qu'il porte une INS ou non, et sa correction tient.

## Règles

**Prénom**

1. Le rangement automatique compare aussi le prénom, là où il compare déjà le nom et la date de naissance (INS et
   identité provisoire). Prénom contraire → document « à intégrer », ni rangé, ni fiche créée, comme pour un nom contraire.
2. Le document est comparé avec **tous** ses prénoms : liste de naissance, premier prénom, prénom utilisé. **Un seul qui
   s'accorde avec celui de la fiche suffit.**
3. Deux prénoms s'accordent s'ils sont égaux, ou si l'un est contenu **en mots entiers** dans l'autre. Casse, accents,
   tirets et espaces ne comptent pas.

   | Fiche | Document | Résultat |
   |---|---|---|
   | Ruth | « Ruth Isabelle », Ruth | rangé |
   | Isabelle | Ruth, Isabelle | rangé |
   | Jean-Pierre | Jean | rangé |
   | Jean-Pierre | Jean-Paul | à intégrer |
   | Paul | Pierre | à intégrer |

4. Un prénom absent, sur la fiche ou sur le document, ne contredit pas.
5. Le prénom **affiché** ne change pas. Les documents déjà rangés ne sont pas réexaminés.

**Correction à l'écran** (web et mobile)

6. « Changer de patient » et « Détacher » sont possibles pour **tout** document rattaché à une fiche, porteur ou non d'une
   INS, rangé à la main ou automatiquement. **Cette règle remplace** celle de task-331 et task-468 (« un document rangé
   dans la fiche de sa propre INS suit l'identité de référence »).
7. Pour un document rangé **automatiquement**, le geste est discret : il n'ouvre aucune carte et ne signale aucune action
   attendue. Un compte rendu bien rangé s'affiche comme aujourd'hui.
8. Quand le document porte l'INS de la fiche qu'il quitte, une confirmation le dit avant le geste : « Ce document porte
   l'INS de cette fiche. Le retirer quand même ? ». L'INS elle-même n'est pas affichée.
9. **La correction tient.** Relu, réanalysé, déplacé ou revenu de la corbeille, le document reste là où la personne l'a
   mis. Détaché, il reste « à intégrer » : son INS ne le range plus toute seule. Le médecin peut le remettre dans la
   fiche d'origine.
10. L'auteur réel du geste est gardé et tracé (règle 14), y compris pour un détachement.
11. Un écran périmé reste refusé (409), comme aujourd'hui.

**Hors périmètre** : la création d'une fiche depuis le rattachement ; les numéros sans type connu (E1) ; les gestes
simultanés (E6, E7) ; le nom d'usage mis à la place du nom de naissance (E4) ; client-blazor. **Limite acceptée** : deux
jumeaux prénommés « Marie » et « Marie-Anne » s'accordent.

## Definition of Done

- [ ] interop-cda : tous les prénoms du patient sont lus, avec le prénom gardé aujourd'hui inchangé ; tests sur les deux
      formes du constat 4, vus rouges
- [ ] Tests unitaires de la règle du prénom, vus rouges : chaque ligne du tableau, prénom absent de chaque côté, accents
- [ ] **Tests de propriété permanents** dans les tests unitaires d'api-mail : au moins 10 000 identités générées par
      propriété, graine fixe affichée en cas d'échec, moins de 5 s en tout, sans nouveau paquet. Chacun vu rouge par un
      défaut volontaire :
      - aucun prénom commun → toujours contraire ; un prénom commun, même nom et même date → jamais contraire ;
      - casse, accents, tirets, espaces et ordre des prénoms du document ne changent jamais le résultat ;
      - un prénom absent ne rend jamais une identité contraire
- [ ] **Corpus de test** : les documents d'un même patient s'accordent tous entre eux. Nombre de documents « à intégrer »
      avant → après au `## Develop log` ; toute hausse est expliquée
- [ ] Test d'intégration de bout en bout (règle 1b), vu rouge : même INS, même nom, même date, prénom contraire → le
      document est dans la file « à intégrer », absent de la fiche, aucune fiche créée. Cas nominal : prénom utilisé
      différent mais prénom de naissance commun → rangé
- [ ] Test d'intégration de bout en bout, vu rouge, pour le détachement et le changement de patient d'un document rangé
      dans la fiche de sa propre INS : 200, puis relu dans la file ou dans la fiche choisie. Cas d'échec : patient attendu
      périmé → 409
- [ ] Test d'intégration, vu rouge : après chacun des deux gestes, le message est réanalysé puis déplacé ; le document
      est toujours où la personne l'a mis
- [ ] Deux personnes sur la même boîte (règle 14) : le délégataire détache un document porteur d'une INS ; le titulaire
      le relit « à intégrer » ; la trace porte le RPPS, le nom et le rôle du délégataire, et la fiche quittée
- [ ] Tests de composant web et mobile, vus rouges : gestes présents pour un document porteur d'une INS (rangé à la main,
      rangé automatiquement), confirmation de la règle 8, aucune carte ni pastille ajoutée pour un document bien rangé
- [ ] Scénario **E2E-PATIENT-007** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, mobile et Angular requis : « Retirer de la
      fiche un document porteur d'une INS, puis l'y remettre ». Relu du serveur à chaque geste ; le parcours rend l'état
      d'origine
- [ ] Trou du filet : E2E-PATIENT-007 prouvé rouge sur le code non corrigé, ligne ajoutée dans `conventions/e2e.md`
- [ ] Règle R8 de l'épreuve rejouée avec le générateur archivé (`RattachementPatient.cs.txt`) : 0 écart, nombre de
      vérifications noté ; R1, R3, R5 et R6 toujours à 0
- [ ] Prévention : `conventions/csharp.md` — « un trait d'identité se compare avec toutes les valeurs du document, jamais
      avec la dernière lue »
- [ ] Migration éventuelle relue (règle 7c) ; aucune suppression de données
- [ ] Aucune INS, aucun nom ni prénom dans les journaux ; `data-testid` sur chaque élément interactif ajouté
- [ ] `contract_impact.py check` joué, consommateurs adaptés si besoin
- [ ] Build et tests verts sur chaque dépôt touché

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), weda2 (`cd Client/Angular/front && npm start`) et le mobile
   (`cd Client/Mobile && npm start`), avec une boîte de test.
2. Envoyer un compte rendu de test à la boîte : il se range seul dans la fiche du patient.
3. Envoyer le même compte rendu avec un autre prénom (même INS, nom et date) : il apparaît « à intégrer » et **n'est pas**
   dans la fiche.
4. Rouvrir le premier message et détacher son document : la confirmation dit qu'il porte l'INS de cette fiche. Confirmer :
   il quitte la fiche et apparaît « à intégrer ».
5. Déplacer ce message dans un autre dossier, puis l'ouvrir : le document est toujours « à intégrer ».
6. Le remettre dans sa fiche : il y revient, « rattaché par » porte votre nom.
7. Ouvrir un compte rendu bien rangé : l'écran n'affiche ni nouvelle carte ni nouvelle alerte.
8. Refaire les étapes 4 et 6 sur l'autre client.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (réception des documents)
- **Vague Ségur** : V2 — intégration des documents au dossier patient
- **Exigences DSR honorées** : renforce l'identitovigilance (RNIV) ; numéro d'exigence à confirmer dans le DSR du couloir
- **INS** : aucun changement de statut. Rangement automatique seulement si la clé est valide et si nom, prénom et date ne
  se contredisent pas ; sinon intégration manuelle
- **Authentification PS** : inchangée — PSC (e-CPS)
- **Habilitations** : personnes de la boîte sous verdict de l'opérateur (règle 14)
- **Interop CI-SIS** : CDA R2, en-tête patient (`given` sans qualificatif, `BR`, `CL`), en lecture
- **Tracé PGSSI-S** : rattachement, changement et détachement imputés à la personne réelle ; `HealthDataAccess`, 3 653 jours
- **Consentement patient** : non applicable — aucun envoi
- **Référentiels métier** : aucun changement
- **Hébergement HDS** : oui — base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — donnée déjà reçue, exactitude renforcée

## Notes pour la chaîne

- Pièges lus dans le code : le détachement **efface** aujourd'hui le rattachement ancré (`ForgetManualAttachmentAsync`).
  Pour la règle 9, il faut garder la trace qu'une personne a retiré le document, sinon la réanalyse le range à nouveau.
- `interop-cda` publie un paquet : tâche à ne pas lancer en même temps qu'une autre qui touche un porteur de contrat.
  `dtos-mss` reçoit une branche si la liste des prénoms doit passer par un contrat.

## Branches
- `api-mail` (pushed) : fix/hpf-task-612-prenom-contraire-et-retour-en-arriere — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-612-prenom-contraire-et-retour-en-arriere
- `interop-cda` (pushed) : fix/hpf-task-612-prenom-contraire-et-retour-en-arriere — https://github.com/codengine-technologies/interop.cda.parser/tree/fix/hpf-task-612-prenom-contraire-et-retour-en-arriere
- `client-mobile` (pushed) : fix/hpf-task-612-prenom-contraire-et-retour-en-arriere — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-612-prenom-contraire-et-retour-en-arriere
- `client-angular` (pushed, TFS) : fix/hpf-task-612-prenom-contraire-et-retour-en-arriere — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-612 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 46 s | — | — | — | — |
| **Total cycle** | | **46 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
