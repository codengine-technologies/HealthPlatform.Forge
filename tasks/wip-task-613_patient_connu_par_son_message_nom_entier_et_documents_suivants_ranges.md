# task-613 — Patient connu par son message : nom entier et documents suivants rangés

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-3
**Dependencies**: task-612
**Epic**: E009
**Type**: fix

> Demande humaine du 2026-12-25. Constat E3 de l'épreuve « rattachement d'un document au bon patient » :
> `Docs/audits/epreuves/2026-12-24-rattachement-patient/rapport.md`. Après task-612 : même contrôle d'identité.

## Constat

Joué sur api-mail `c878088b`. Quand un patient inconnu écrit depuis Mon Espace Santé, sa fiche est créée avec le nom
affiché de l'expéditeur. `PatientMessageHelper.ParseDisplayName` ne garde que le **premier** et le **dernier** mot :

| Nom affiché | Fiche créée | Compte rendu suivant | Effet |
|---|---|---|---|
| Marie LE GALL | GALL, Marie | LE GALL, Marie | jugé contraire, reste « à intégrer » |

La fiche porte un nom tronqué, et **chaque** compte rendu suivant de ce patient reste « à intégrer ». Rien n'est perdu.

**Couper autrement ne suffit pas** : « Marie LE GALL » et « Jean Pierre MARTIN » ont la même forme, et rien ne dit où
commence le nom. De plus, une personne mariée peut écrire sous son nom d'usage, alors que le compte rendu porte son nom
de naissance.

**Fréquence** : occasionnelle ; il faut que le patient écrive avant l'arrivée de son premier compte rendu. **Forme réelle
du nom affiché par Mon Espace Santé : inconnue** (plus aucun message de patient dans les bases de dev). Les règles
ci-dessous n'en dépendent pas : elles ne regardent pas l'ordre des mots.

## Objectif

Un patient connu d'abord par son message garde son nom entier, et ses comptes rendus suivants se rangent dans sa fiche.

## Règles

1. **Aucun mot perdu.** La fiche créée depuis un message garde tous les mots du nom affiché : le premier comme prénom,
   les autres comme nom. Un seul mot : c'est le nom, comme aujourd'hui.
2. **Identité à confirmer.** Tant qu'aucun document n'a donné l'identité officielle, le nom de cette fiche est
   déclaratif. Il se compare au document **mot à mot, sans ordre** : pas de contradiction si le nom de naissance **ou** le
   nom d'usage du document, et l'un de ses prénoms, se retrouvent parmi les mots de la fiche.
3. **Le premier document accordé fixe l'identité** : nom de naissance, prénom, date de naissance et type de numéro
   viennent du document. Ensuite, la comparaison stricte de task-468 et task-612 s'applique.
4. **Fiches déjà tronquées** (« GALL, Marie ») : elles se rattrapent au prochain document si tous les mots de la fiche
   se retrouvent dans ceux du document. Aucune reprise de masse.
5. **Au doute, à intégrer** : aucun nom commun, ou aucun prénom commun, laisse le document « à intégrer », comme
   aujourd'hui.
6. La clé de l'INS reste contrôlée. Un document au nom d'un autre patient n'entre jamais dans la fiche.
7. Une fiche corrigée ou créée autrement que par un message n'est pas concernée.

**Hors périmètre** : les documents déjà « à intégrer », que le médecin range à la main ; le nom d'usage mis par erreur
dans la case du nom de naissance (E4) ; l'affichage du nom de l'expéditeur dans les messages.

## Definition of Done

- [ ] Tests unitaires du nom affiché, vus rouges : « Marie LE GALL », « Jean Pierre MARTIN », « LE GALL Marie », un seul
      mot, vide, espaces multiples. `ParseDisplayNameWithThreePartsKeepsFirstAndLast` fige le défaut : il est corrigé
- [ ] Tests unitaires de la comparaison, vus rouges : nom en deux mots, prénom composé, nom avant prénom, nom d'usage,
      fiche déjà tronquée, nom contraire, prénom contraire
- [ ] **Tests de propriété permanents** dans les tests unitaires d'api-mail : au moins 10 000 noms générés par propriété,
      graine fixe affichée en cas d'échec, moins de 5 s en tout, sans nouveau paquet. Chacun vu rouge par un défaut
      volontaire :
      - aucun mot du nom affiché n'est perdu ;
      - avant l'identité officielle, l'ordre des mots du nom affiché ne change jamais le résultat ;
      - aucun nom commun, ou aucun prénom commun → toujours « à intégrer »
- [ ] Test d'intégration de bout en bout (règle 1b), vu rouge : le message de « Marie LE GALL » puis son compte rendu
      arrivent ; la fiche lue par la route patient porte « LE GALL », sa date de naissance, et contient le compte rendu ; la
      file « à intégrer » ne le compte pas. Même preuve pour une fiche déjà tronquée et pour un nom d'usage
- [ ] Cas d'échec, même test : un compte rendu à un tout autre nom, même INS → « à intégrer », fiche inchangée
- [ ] Test d'intégration : une fois l'identité fixée, un second document au nom contraire est « à intégrer »
- [ ] Scénario **E2E-PATIENT-008** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, mobile et Angular requis : « Le compte
      rendu d'un patient au nom en deux mots, connu par son message, est dans sa fiche ». Le seed porte le message puis le
      compte rendu, données fictives
- [ ] Trou du filet : E2E-PATIENT-008 prouvé rouge sur le code non corrigé, ligne ajoutée dans `conventions/e2e.md`
- [ ] Règle R4 de l'épreuve rejouée avec le générateur archivé : plus aucun écart de cause E3 ; R1 et R8 toujours à 0.
      Avant → après au `## Develop log`
- [ ] Prévention : `conventions/csharp.md` — « un nom affiché ne se découpe pas de façon sûre : garder tous les mots,
      attendre l'identité d'un document »
- [ ] Migration éventuelle relue (règle 7c) ; aucune suppression de données
- [ ] Aucune INS, aucun nom ni prénom dans les journaux
- [ ] `contract_impact.py check` sans impact, ou consommateurs adaptés
- [ ] Build et suite complète verts sur chaque dépôt touché

## Manual Test Plan

1. Lancer le backend, weda2 et le mobile comme d'habitude, avec une boîte de test qui ne connaît pas le patient.
2. Injecter un message fictif venant d'une adresse patient de Mon Espace Santé, nom affiché « Marie LE GALL » : la fiche
   porte « LE GALL », « Marie ».
3. Injecter un compte rendu de test avec la même INS, au nom de « LE GALL », « Marie », avec une date de naissance : il est
   dans la fiche, qui affiche maintenant la date de naissance, et n'apparaît pas « à intégrer ».
4. Injecter un compte rendu avec la même INS au nom de « DURAND » : il reste « à intégrer ».
5. Si vous avez un vrai message de patient, regarder la forme du nom affiché (« Prénom NOM » ou « NOM Prénom ») et noter ici
   **la forme seulement**, jamais le nom.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (réception des documents et messages de patients)
- **Vague Ségur** : V2 — intégration des documents au dossier patient
- **Exigences DSR honorées** : renforce l'identitovigilance (RNIV) ; numéro d'exigence à confirmer dans le DSR du couloir
- **INS** : le matricule vient de l'adresse patient. L'identité tirée du nom affiché est déclarative, non qualifiée ; elle
  est remplacée par les traits du premier document accordé, à clé valide
- **Authentification PS** : inchangée — PSC (e-CPS)
- **Habilitations** : inchangées (règle 14). La fiche appartient à la boîte
- **Interop CI-SIS** : CDA R2, en-tête patient (nom de naissance `BR`, noms d'usage `SP` et `CL`), en lecture
- **Tracé PGSSI-S** : rangement et mise à jour de la fiche faits à la réception, donc **acte système**, jamais attribués à
  une personne ; 3 653 jours
- **Consentement patient** : non applicable — aucun envoi vers Mon Espace Santé
- **Référentiels métier** : aucun changement
- **Hébergement HDS** : oui — base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — données déjà reçues, exactitude renforcée

## Notes pour la chaîne

- `interop-cda` lit déjà les noms d'usage (`LastnameSP`, `LastnameCL`), mais api-mail ne les reprend nulle part (`git grep`,
  2026-12-25). Il faudra les porter jusqu'au rangement ; si c'est par un contrat, `dtos-mss` reçoit sa branche paresseuse.

## Branches

> **Pré-flight** : bascule de `api-mail`, `client-mobile`, `dtos-mss`, `interop-cda` fix/hpf-task-612-prenom-contraire-et-retour-en-arriere (task-612 en done-) → develop
> (@451113a3, @647253e7, @db403b16, @fd5c7725) ; `client-angular` fix/hpf-task-612-prenom-contraire-et-retour-en-arriere (task-612 en done-) →
> feature/nova-mss-weda-integration @f9d14b31.
>
> **Empilée sur task-612** (dépendance non encore mergée) : les branches partent de la branche d'intégration et
> fusionnent `fix/hpf-task-612-prenom-contraire-et-retour-en-arriere`. À merger **après** les PR de task-612.
>
> **Repos complétés** : la DOD exige E2E-PATIENT-008 sur mobile et Angular ; `client-mobile` et `client-angular` ajoutés.

- `api-mail` (pushed) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-613-patient-connu-par-son-message-nom-entier
- `client-mobile` (pushed) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-613-patient-connu-par-son-message-nom-entier
- `client-angular` (pushed, TFS) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-613 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 07 s | — | — | — | — |
| **Total cycle** | | **1 min 07 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
