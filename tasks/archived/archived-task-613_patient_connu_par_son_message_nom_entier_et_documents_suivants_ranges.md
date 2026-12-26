# task-613 — Patient connu par son message : nom entier et documents suivants rangés

**Repos**: api-mail, dtos-mss, client-mobile, client-angular
**Reprises**: 1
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

- [x] Tests unitaires du nom affiché, vus rouges : « Marie LE GALL », « Jean Pierre MARTIN », « LE GALL Marie », un seul
      mot, vide, espaces multiples. `ParseDisplayNameWithThreePartsKeepsFirstAndLast` fige le défaut : il est corrigé
- [x] Tests unitaires de la comparaison, vus rouges : nom en deux mots, prénom composé, nom avant prénom, nom d'usage,
      fiche déjà tronquée, nom contraire, prénom contraire
- [x] **Tests de propriété permanents** dans les tests unitaires d'api-mail : au moins 10 000 noms générés par propriété,
      graine fixe affichée en cas d'échec, moins de 5 s en tout, sans nouveau paquet. Chacun vu rouge par un défaut
      volontaire :
      - aucun mot du nom affiché n'est perdu ;
      - avant l'identité officielle, l'ordre des mots du nom affiché ne change jamais le résultat ;
      - aucun nom commun, ou aucun prénom commun → toujours « à intégrer »
- [x] Test d'intégration de bout en bout (règle 1b), vu rouge : le message de « Marie LE GALL » puis son compte rendu
      arrivent ; la fiche lue par la route patient porte « LE GALL », sa date de naissance, et contient le compte rendu ; la
      file « à intégrer » ne le compte pas. Même preuve pour une fiche déjà tronquée et pour un nom d'usage
- [x] Cas d'échec, même test : un compte rendu à un tout autre nom, même INS → « à intégrer », fiche inchangée
- [x] Test d'intégration : une fois l'identité fixée, un second document au nom contraire est « à intégrer »
- [x] Scénario **E2E-PATIENT-008** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, mobile et Angular requis : « Le compte
      rendu d'un patient au nom en deux mots, connu par son message, est dans sa fiche ». Le seed porte le message puis le
      compte rendu, données fictives
- [x] Trou du filet : E2E-PATIENT-008 prouvé rouge sur le code non corrigé, ligne ajoutée dans `conventions/e2e.md`
- [x] Règle R4 de l'épreuve rejouée avec le générateur archivé : plus aucun écart de cause E3 ; R1 et R8 toujours à 0.
      Avant → après au `## Develop log`
- [x] Prévention : `conventions/csharp.md` — « un nom affiché ne se découpe pas de façon sûre : garder tous les mots,
      attendre l'identité d'un document »
- [x] Migration éventuelle relue (règle 7c) ; aucune suppression de données
- [x] Aucune INS, aucun nom ni prénom dans les journaux
- [x] `contract_impact.py check` sans impact, ou consommateurs adaptés
- [x] Build et suite complète verts sur chaque dépôt touché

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
- `dtos-mss` (pushed, branche paresseuse, contrat `PatientUsageNames`) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/fix/hpf-task-613-patient-connu-par-son-message-nom-entier
- `client-mobile` (pushed) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-613-patient-connu-par-son-message-nom-entier
- `client-angular` (pushed, TFS) : fix/hpf-task-613-patient-connu-par-son-message-nom-entier — depuis feature/nova-mss-weda-integration

## Develop log

**Contrat** : `dtos-mss` 672 → **674.0.0** (`MailMedicalDocumentDto.PatientUsageNames`), puis **675.0.0** (acte d'audit) ; branche paresseuse, paquets
construits à la CI. `interop-cda` inchangé : il lisait déjà les noms d'usage.

**Commits** : api-mail `d8c19dd5` (paquet), `f786b070` (correctif et tests), `fc68cf72` (seed et catalogue e2e), `098aa4b0`
(passe qualité), `fbbab538` (propriété durcie) ; client-mobile `bb3ee59` ; client-angular `75a8a8fe`.

**Outils** : Serena : non utilisé, repli git grep (petit nombre de symboles). `frontend-design : sans objet` (aucun écran
modifié, seuls les tests e2e des clients changent). Stitch : aucun écran.

### Ce qui change
- **Nom affiché** : `PatientMessageHelper.ParseDisplayName` garde tous les mots, le premier comme prénom et les autres comme
  nom ; un seul mot est le nom. Borné à la taille de la colonne.
- **Identité déclarée** : `MailPatient.HasDeclaredIdentity` marque une fiche ouverte par un message. Tant qu'elle est posée,
  `PatientIdentityCheck.TraitsContradict` passe par `DeclaredIdentity`, fonction pure : mot à mot, sans ordre, sur le nom de
  naissance **ou** un nom d'usage, et un prénom. Un même mot ne sert jamais à la fois de nom et de prénom.
- **Premier document accordé** : `MailRepository` écrit nom de naissance, prénom, date de naissance et type de numéro, puis
  retire la marque. La comparaison stricte de task-468 et task-612 s'applique ensuite.
- **Fiches tronquées** : accord quand tous les mots de la fiche se retrouvent dans ceux du document. Aucune reprise de masse.

### Preuves rouges (sources restaurées à chaque fois)
| Défaut réinjecté | Rouge |
|---|---|
| Comportement d'avant | 10 unitaires (`DeclaredIdentityTests`, `ParseDisplayName_KeepsEveryWord`…), 7 d'intégration (`DeclaredPatientIdentityEndToEndTests`, `DeclaredPatientIdentityMigrationTests`) |
| Identité jamais fixée, noms d'usage ignorés, premier mot imposé comme prénom | `TheOrderOfTheWords_NeverChangesTheResult` et 4 d'intégration |
| Un seul mot commun suffit | 12 unitaires, dont `WithoutACommonLastName_…`, et 2 d'intégration (`AReportOfAnotherPerson_…`) |
| Marque jamais retirée | `OnceTheIdentityIsOfficial_AReportWithAContraryBirthName_WaitsToBeIntegrated` |
| Nom non borné ; noms d'usage perdus à la lecture du CDA | `ParseDisplayName_NeverExceedsTheColumn` ; `BuildCdaDocumentDto_PopulatedDocument_MapsAllFields` |
| Nom et prénom communs non reconnus | `ALastNameAndAFirstNameOfTheDocument_AreAlwaysRecognised`, `AnAbsentTrait_DoesNotContradict`, 2 cas d'`AgreesWithTheDocument` |

Propriétés permanentes : `DeclaredIdentityPropertyTests`, 4 propriétés, 10 000 tirages chacune, graine affichée en cas
d'échec. La quatrième était restée verte sous son défaut volontaire : durcie (un mot étranger une fois sur deux), puis vue rouge.

### Épreuve rejouée (générateur archivé, 3 graines × 60 s ; avant = `d3d0a707`)
| Règle | Avant, brut | Après, brut | Avant, isolé | Après, isolé |
|---|---|---|---|---|
| R1 | 0/182 | 7/185 | 0/175 | **0/177** |
| R4 | 61/192 | 55/195 | 58/184 | 57/199 |
| R8 | 22/88 | 26/95 | 0/53 | **0/59** |
| R5 | 0/230 | 2/233 | 1/220 | 2/235 |
| R3 | — | — | 0/143 | 0/160 |
| R6 | — | — | 0/2850 | 0/3048 |

- **Cause E3 : 8 écarts avant, 0 après.** R4 garde ses autres causes : sur les noms en deux mots, 9 écarts restent, 6 de cause
  E4 (nom d'usage dans la case du nom de naissance) et 3 de cause E5 (un numéro sous deux types), hors périmètre.
- **« Isolé » = juge corrigé dans la copie jetable.** Les 7 écarts R1 bruts sont de faux positifs du juge archivé : il comparait
  « NGUYEN » à « Pierre NGUYEN », la fiche déclarée de la même personne. Il accepte désormais un nom complet identique. R8 ne
  compte que les numéros de type comparé (E1 isolé, comme en task-612).
- R5 : gestes simultanés (E6), cause déjà connue, hors périmètre.

### Migration (règle 7c)
`20261225223800_DeclaredPatientIdentity` relue : ajoute la colonne et marque les fiches déjà ouvertes par un message. Aucun nom
réécrit, aucune suppression ; montée, descente et remontée testées.

### Limites
- Seul un document portant une INS de type NIR ou NIA fixe l'identité : les INS de **test** (OID `.10` et `.11`) ne sont jamais
  comparées. **Pour le Manual Test Plan, le compte rendu injecté doit donc porter un numéro de type NIR.**
- Un trait absent du document ne contredit pas.
- Le contact du carnet d'adresses créé avec la fiche garde le nom affiché, maintenant entier : il n'est pas réécrit par le
  document. Comportement antérieur, hors périmètre.

### Impact sur les consommateurs
`contract_impact.py check` : `api-mcp`, `client-mobile` et `client-angular` **sans impact**.

### Passe qualité
api-mail : 4 relecteurs, commit `098aa4b0`. Écartés : copies plus anciennes des aides de test de migration et de réécriture de
CDA (hors diff), réglages mineurs du seed, unification de la création et de la promotion (changerait le comportement).

### Parcours e2e
**E2E-PATIENT-008 v1** sur les deux clients. **Rouge** sur les deux avec les sources d'avant (aucune fiche au nom entier), vert
avec le correctif. Voisins PATIENT, SEARCH, DASH, INBOX et BIO sur le même banc : 23 mobile et 33 Angular verts.
L'attente du test a été corrigée une fois : le message du patient est lui aussi un document de sa fiche.

### Suites
| Dépôt | Résultat |
|---|---|
| api-mail | intégration 1 764 verts, 18 ignorés ; application 5 105 ; api 1 555 ; infrastructure 769 ; domaine 432 ; 0 rouge |
| client-mobile | 2 612 verts, build vert, ESLint 0 erreur |
| client-angular | 13 projets verts, build vert, ESLint 0 erreur sur le fichier touché |

L'intégration a tourné sur `098aa4b0` ; `fbbab538` ne change qu'un test unitaire, sa suite a été rejouée.
Un premier passage mobile avait 6 rouges dans `MailboxSwitcherComponent` (`onAriaChanged`) : flaky connu, verts aux deux
passages suivants.

### Préventions
`conventions/csharp.md` : « nom-affiche-non-decoupable ». `conventions/e2e.md` : ligne « Trous du filet ». `conventions/angular.md` :
8e occurrence de « page-ionic-non-demontee », la task de stabilisation reste due.

### Reprise 1 après /review
| Constat | Correctif | Test | Rouge |
|---|---|---|---|
| **B1** document accordé sans nom de naissance ou sans prénom, non prouvé | aucun : la garde existait | `DeclaredPatientIdentityEndToEndTests.AReportWithoutABirthNameOrAFirstName_IsFiled_AndLeavesTheIdentityToTheNextReport` (2 cas) : rangé, fiche inchangée, puis identité fixée par le compte rendu suivant | les 2 cas, garde retirée (nom ou prénom vidé) |
| **S3** fiche lue par son INS en cache, ancien nom servi jusqu'à 5 minutes | `MailRepository` évince la fiche après la validation, pour toute fiche réécrite à la réception | `…TheOfficialIdentity_IsReadAtOnce_ByTheResolutionOfTheIns` (`POST /patients/resolve`, vrai cache Redis) | oui, éviction retirée (ancien nom rendu) |
| **S5** valeurs des champs au journal d'un conflit | noms des champs seuls | `MailRepositoryCoverageTests.AddNewMail_PromotionConcurrencyConflictOnAPatient_LogsTheFieldNamesOnly` | oui |
| **S6** coupe au milieu d'un caractère | recul d'un rang | `PatientMessageHelperTests.ParseDisplayName_NeverCutsACharacterInTwo` | oui |

**S2 non corrigée, portée à l'arbitrage humain (H2)** : aucun type d'acte existant ne dit « identité de la fiche fixée ». Une trace
propre demande une nouvelle valeur du contrat d'audit, donc un choix de produit, et non un simple correctif.

**Prévention** : `conventions/csharp.md`, « cache-evince-par-tous-les-ecrivains ».
**Suites** : api-mail 1 767 intégration (18 ignorés), 5 106 application, 1 555 api, 770 infrastructure, 432 domaine, 0 rouge. Commits
`3e5e37c2` et `5352dfac` (un commentaire, build rejoué). Clients inchangés.
Serena : non sollicité dans cette reprise, écrivains de la fiche listés par git grep.

### Après l'approbation (suggestions N1 et N2 du passage 2)
- **N2** : `dtos-mss` 674 → **675.0.0** (`AuditActionType.PatientIdentityConfirmed = 80`, commit `1e4523c`, CI verte). `MailRepository`
  trace un acte **système** après la validation : fiche, document et message, ni INS ni nom, famille `HealthDataAccess` (3 653 jours).
  client-angular : libellé de l'acte dans le journal, valeur figée par test.
- **N1** : `TheOfficialIdentity_IsReadAtOnce_…_AndTracedAsASystemAct` joue les deux chemins, en-tête lu d'abord et message
  enregistré d'un bloc.
- **Rouges** : éviction retirée du chemin « d'un bloc » → ancien nom rendu ; trace retirée de chaque chemin → aucune trace.
- `AReportWithoutABirthName…` et la prévention de la reprise 1 sont inchangés. Le paragraphe « S2 non corrigée » ci-dessus est
  donc dépassé.
- **Suites** : api-mail 1 768 intégration (18 ignorés), 5 107 application, 1 555 api, 770 infrastructure, 432 domaine ;
  client-angular verte, build vert ; 0 rouge. Commits : api-mail `41e9885a`, client-angular `843ea2b9`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
Relecteur : `reviewer`. Serena : utilisé (3 recherches), complété par git grep. `contract_impact.py check` : api-mcp,
client-mobile, client-angular sans impact. Relu à : api-mail `fbbab538`, dtos-mss `edf13eb8`, client-mobile `bb3ee59`,
client-angular `75a8a8fe` (diff au-dessus de task-612).

#### À corriger par la reprise
- **B1 (bloquant)** — `MailRepository.SetOfficialIdentity` : un document accordé, mais sans nom de naissance ou sans prénom, est
  rangé et la fiche reste déclarée. Aucun test ne le prouve (règle 1b). Test d'intégration : message, compte rendu sans nom de
  naissance (rangé, fiche inchangée), puis compte rendu complet qui fixe l'identité. Rouge en retirant la garde.
- **S2** — l'identité fixée par un document ne laisse pas de trace propre : acte système après le commit, sans nom ni INS.
- **S3** — `POST /patients/resolve` lit une fiche en cache 5 minutes, que l'ingestion n'évince pas : l'ancien nom resterait lu.
- **S5** — le journal de conflit de concurrence écrit les valeurs des champs, donc désormais un nom possible : noms de champs seuls.
- **S6** — la coupe à 256 caractères peut couper une paire de substitution.

#### Laissé tel quel
- **S4** — deux comptes rendus analysés en parallèle s'accordent chacun avec la fiche déclarée : le dernier écrit gagne. Rare,
  même cause que l'écart E6 (gestes simultanés), hors périmètre.

#### Arbitrage humain
- **H1** — une fiche déjà tronquée au nom écrit en premier (« LE GALL Marie » devenue « LE », « Marie ») s'accorde avec
  « LE GOFF, Marie » à la même INS, sur la seule particule. La règle 4, lue à la lettre, l'autorise. Recommandation : l'accepter,
  l'INS à clé juste et le prénom concordent déjà, et seules les fiches déjà tronquées sont exposées.

- ~~**H2**~~ **retiré au passage 2, corrigé** (constat S2, ajouté par la reprise) — le passage de l'identité déclarée à l'identité officielle n'a pas d'acte à lui au
  journal. La réception et le traitement du document sont, eux, déjà tracés en acte système. Recommandation : l'accepter ici ; si
  vous voulez un acte propre, une petite task ajoutera un type d'acte au contrat d'audit.

#### Règle 1b
| Comportement | Test d'intégration | Rouge |
|---|---|---|
| Nom entier gardé, compte rendu rangé, identité fixée | `AReportOfAPatientKnownByAMessage_…` | comportement d'avant |
| Fiche tronquée rattrapée | `AReport_IsFiledInARecordTruncated…` | oui |
| Nom d'usage, passage au nom de naissance | `AReport_IsFiledForAPatientWritingUnderTheUsageName…` | oui |
| Autre personne, même INS : à intégrer | `AReportOfAnotherPerson_…` (2 cas) | oui |
| Comparaison stricte ensuite | `OnceTheIdentityIsOfficial_…` | oui |
| Fiches existantes marquées | `DeclaredPatientIdentityMigrationTests` | oui |
| Document sans nom de naissance ou sans prénom | aucun | **manque (B1)** |
| Parcours médecin | E2E-PATIENT-008 v1, deux clients | oui |

### Passage 2 (revue anticipée) — APPROVED
Relecteur : `reviewer`. Serena : utilisé (4 recherches), complété par git grep. Relu : la reprise 1. `contract_impact.py check` : trois
consommateurs sans impact. B1, S3, S5 et S6 corrigés, aucune récidive, aucun bloquant.
`approved at` : api-mail `5352dfac`, dtos-mss `edf13eb8`, client-mobile `bb3ee59`, client-angular `75a8a8fe`.

Suggestions corrigées après l'approbation, donc relues par la validation finale :
- **N1** — l'éviction du cache pour un message neuf enregistré d'un bloc n'a pas de test.
- **N2** — H2 n'est pas un arbitrage : la règle 14 demande un acte système explicite. Acte ajouté au contrat d'audit ; **H2 est retiré**.

### Passage 3 (validation finale) — APPROVED
Relecteur : `reviewer`. Serena : utilisé (3 recherches), complété par git grep. Relu : le diff depuis l'approbation (api-mail
`5352dfac..41e9885a`, dtos-mss `edf13eb8..1e4523c`, client-angular `75a8a8fe..843ea2b9`). N1 et N2 corrigés, aucun bloquant.
`contract_impact.py check` : api-mcp, client-mobile, client-angular sans impact. DOD complète.

- **V1 (non bloquant, laissé ouvert)** — `MailRepository.cs:657` : si un message porte deux comptes rendus de la même INS, l'un sans
  type de numéro et l'autre de type NIR, l'acte tracé peut citer le premier alors que c'est le second qui a fixé l'identité.
- **Synchronisation** : `develop` (task-611, HPRIM) fusionné sans conflit dans api-mail. Build et suite complète rejoués sur le
  résultat : 1 772 intégration (18 ignorés), 0 rouge. `/e2e` avait tourné sur `41e9885a`, avant cette fusion.
- Les autres dépôts étaient à jour : verts de `/develop` réutilisés, build de dtos-mss rejoué.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,4 %, 0 issue nouvelle, 0 hotspot, 0 correctif nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Build / suite complète avec couverture : verts sur `41e9885a`, 8 rapports fusionnés. Un rouge au premier passage,
  `HtmlBodySanitizerAllowlistTests.Sanitize_AnElementOfManyAttributes_IsReadInLinearTime` : borne de 5 s au chronomètre, 5,14 s
  sous couverture et quatre lots en parallèle. Projet rejoué seul : 5 107 verts. Sans rapport avec la task.
- Baseline : l'analyse de task-612, sur laquelle cette branche est empilée.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 97,5 % | 97,4 % | -0,1 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : 66,7 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `41e9885a` (base `origin/develop`)
- Projets de tests : `mss.mail.api.tests`, `mss.mail.application.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1201 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MedicalDocumentsController.cs` | 36 | 17 | 1 | 66,7 % | 0 |
| `src/Api/DependencyInjection.cs` | 0 | 0 | 0 | — | 0 |

Non mutés (borne de durée) : `src/Application/Helpers/DeclaredIdentity.cs`, `src/Application/Helpers/IdentityTraits.cs`, `src/Application/Helpers/PatientIdentityCheck.cs`, `src/Application/Helpers/PatientMessageHelper.cs`, `src/Application/Models/PatientAttachment.cs`, `src/Application/Services/Implementation/CdaParsingService.cs`, `src/Application/Services/Implementation/PatientService.cs`, `src/Application/Services/Interfaces/IPatientService.cs`, `src/Application/Services/Repository/IPatientRepository.cs`, `src/Domain/Entities/MailDb/MailPatient.cs`, `src/Domain/Entities/MailDb/ManualPatientAttachment.cs`, `src/Domain/Rules/DocumentAnchor.cs`, `src/Infrastructure/Persistance/MailDataContext.cs`, `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs`, `src/Infrastructure/Repositories/MailDb/DocumentWorkStateRelinker.cs`, `src/Infrastructure/Repositories/MailDb/MailRepository.WorkStates.cs`, `src/Infrastructure/Repositories/MailDb/MailRepository.cs`, `src/Infrastructure/Repositories/MailDb/PatientRepository.cs`.

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des fichiers modifiés) : 18.

**Ce que ce score ne dit pas** : la branche est empilée sur task-612, dont les fichiers passent en premier. Les deux fichiers mutés
sont les siens, et **aucun fichier propre à task-613 n'a été mesuré**. Un second essai limité à ses quatre fichiers, borné à 10 min,
n'a rendu aucun score. Ce qui prouve ces fichiers, ce sont les défauts réinjectés à la main du `## Develop log`.

## Lint log

- `/lint-angular` (`843ea2b9`) : `mss` et `mss-lib`, **0 erreur**, aucun avertissement sur les lignes de la task, 0 itération de
  correctif. Build et suite verts, marqueur vert de `/develop` valide.

## Lint mobile log

- `/lint-mobile` (`bb3ee59`) : **0 erreur**, 0 itération de correctif. Build et suite complète verts, marqueur vert de `/develop`
  valide.

## E2E log

Socle + 2 scénarios créés — E2E-PATIENT-007 (task-612, pas encore mergée) et E2E-PATIENT-008.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 13 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 4 scénarios verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 11 s |

- Phases : mobile — montage 116 s, suite 66 s, parité < 1 s, démontage 2 s ; angular — montage 116 s, suite 74 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (41e9885a)
- Quarantaines : aucune
- Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet. L'orchestrateur a signalé quatre ports encore pris juste après l'arrêt ; relus ensuite, tous sont libres et aucun conteneur e2e ne reste.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-007 | 1 | headless | Retirer de la fiche un document porteur d'une INS, puis l'y remettre | ✅ | ✅ |
| E2E-PATIENT-008 | 1 | headless | Le compte rendu d'un patient au nom en deux mots, connu par son message, est dans sa fiche | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/86 — `awaiting-human-merge`
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/450 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/165 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12892 — `awaiting-human-merge`

**Empilées sur task-612** : à merger après ses PR. Ordre ensuite : dtos-mss, puis api-mail, puis les deux clients.

## Timings

*(généré par `tools/timing/report.sh --task task-613 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 07 s | — | — | — | — |
| /develop | ok | 19 min 26 s | 22 (7 min 16 s) | 25 (1 h 01 min) | — | dtos-mss 2B/0T, api-mail 17B/20T, client-mobile 1B/3T, client-angular 2B/2T, suggestions N1 N2 après approbation |
| /review-code | ok | 2 min 07 s | — | — | — | — |
| /sonar | ok | 17 min 50 s | 1 (1 min 39 s) | 9 (42 min 11 s) | 2 (1 min 12 s) | 1 itération(s), api-mail 1B/9T |
| /mutation | ok | 20 min 06 s | — | — | — | mutation ×2 (30 min 04 s), partiel |
| /lint-angular | ok | 1 min 05 s | — | — | — | — |
| /lint-mobile | ok | 28 s | — | — | — | — |
| /e2e | ok | 3 min 35 s | — | — | — | e2e ×2 (3 min 14 s) |
| /review | ok | 40 min 26 s | 2 (38 s) | 5 (37 min 46 s) | — | dtos-mss 1B/0T, api-mail 1B/5T |
| /tech-writer | ok | 21 s | — | — | — | — |
| **Total cycle** | | **1 h 46 min** | **25 (9 min 34 s)** | **39 (2 h 21 min)** | **2 (1 min 12 s)** | |

Autres commandes mesurées : lint ×3 (1 min 31 s), nuget-wait ×2 (32 s), restore ×2 (16 s)

## Merged

2026-12-26 15:58, `/merge 613 --i-tested`.

| Repo | PR | Squash | CI |
|---|---|---|---|
| dtos-mss | #86 | `5d39b2ab` | https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/51963960673 |
| api-mail | #450 | `9b4bb69f` | https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51963981187 |
| client-mobile | #165 | `95b2d3d1` | https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/51964001990 |
| client-angular | 12892 | `7170ab1b` | Azure DevOps |

Branches resynchronisées juste avant (task-612 et task-614 mergées) : contenu de task-613 inchangé. Suite complète d'api-mail
rejouée sur l'assemblage `97506ab5` : 9 696 verts, 17 ignorés, 0 rouge. Parcours e2e non rejoués.
