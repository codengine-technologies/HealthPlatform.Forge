# task-612 — Prénom contraire et retour en arrière sur un document porteur d'une INS

**Repos**: api-mail, interop-cda, client-angular, client-mobile, dtos-mss
**Reprises**: 1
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

- [x] interop-cda : tous les prénoms du patient sont lus, avec le prénom gardé aujourd'hui inchangé ; tests sur les deux
      formes du constat 4, vus rouges
- [x] Tests unitaires de la règle du prénom, vus rouges : chaque ligne du tableau, prénom absent de chaque côté, accents
- [x] **Tests de propriété permanents** dans les tests unitaires d'api-mail : au moins 10 000 identités générées par
      propriété, graine fixe affichée en cas d'échec, moins de 5 s en tout, sans nouveau paquet. Chacun vu rouge par un
      défaut volontaire :
      - aucun prénom commun → toujours contraire ; un prénom commun, même nom et même date → jamais contraire ;
      - casse, accents, tirets, espaces et ordre des prénoms du document ne changent jamais le résultat ;
      - un prénom absent ne rend jamais une identité contraire
- [x] **Corpus de test** : les documents d'un même patient s'accordent tous entre eux. Nombre de documents « à intégrer »
      avant → après au `## Develop log` ; toute hausse est expliquée
- [x] Test d'intégration de bout en bout (règle 1b), vu rouge : même INS, même nom, même date, prénom contraire → le
      document est dans la file « à intégrer », absent de la fiche, aucune fiche créée. Cas nominal : prénom utilisé
      différent mais prénom de naissance commun → rangé
- [x] Test d'intégration de bout en bout, vu rouge, pour le détachement et le changement de patient d'un document rangé
      dans la fiche de sa propre INS : 200, puis relu dans la file ou dans la fiche choisie. Cas d'échec : patient attendu
      périmé → 409
- [x] Test d'intégration, vu rouge : après chacun des deux gestes, le message est réanalysé puis déplacé ; le document
      est toujours où la personne l'a mis
- [x] Deux personnes sur la même boîte (règle 14) : le délégataire détache un document porteur d'une INS ; le titulaire
      le relit « à intégrer » ; la trace porte le RPPS, le nom et le rôle du délégataire, et la fiche quittée
- [x] Tests de composant web et mobile, vus rouges : gestes présents pour un document porteur d'une INS (rangé à la main,
      rangé automatiquement), confirmation de la règle 8, aucune carte ni pastille ajoutée pour un document bien rangé
- [x] Scénario **E2E-PATIENT-007** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, mobile et Angular requis : « Retirer de la
      fiche un document porteur d'une INS, puis l'y remettre ». Relu du serveur à chaque geste ; le parcours rend l'état
      d'origine
- [x] Trou du filet : E2E-PATIENT-007 prouvé rouge sur le code non corrigé, ligne ajoutée dans `conventions/e2e.md`
- [x] Règle R8 de l'épreuve rejouée avec le générateur archivé (`RattachementPatient.cs.txt`) : 0 écart, nombre de
      vérifications noté ; R1, R3, R5 et R6 toujours à 0
- [x] Prévention : `conventions/csharp.md` — « un trait d'identité se compare avec toutes les valeurs du document, jamais
      avec la dernière lue »
- [x] Migration éventuelle relue (règle 7c) ; aucune suppression de données
- [x] Aucune INS, aucun nom ni prénom dans les journaux ; `data-testid` sur chaque élément interactif ajouté
- [x] `contract_impact.py check` joué, consommateurs adaptés si besoin
- [x] Build et tests verts sur chaque dépôt touché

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
- `dtos-mss` (pushed, branche paresseuse) : fix/hpf-task-612-prenom-contraire-et-retour-en-arriere — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/fix/hpf-task-612-prenom-contraire-et-retour-en-arriere

## Develop log

**Contrats** : `interop-cda` 117 → **122.0.0** (`Patient.Firstnames`, tous les prénoms lus, prénom gardé inchangé) ;
`dtos-mss` 667 → **672.0.0** (`MailMedicalDocumentDto.PatientFirstNames`, branche paresseuse, paquet construit à la CI).

**Commits** : interop-cda `6ec3975` ; dtos-mss `9583c41` ; api-mail `56824697`, `149c9e13`, `713f5834` (passe qualité),
`d92d8124` ; client-mobile `05206b2` ; client-angular `d509e2b8`.

**Outils** : Serena : non utilisé, repli git grep (petit nombre de symboles). `frontend-design : appliqué (entrée de menu
« Corriger le patient », panneau de correction, question sur l'INS)`. Stitch : aucun écran nouveau, le détail du mail est
réutilisé.

### Ce qui change
- **Prénom** : `IdentityTraits` porte tous les prénoms du document ; `PatientIdentityCheck.TraitsContradict` compare nom,
  date et prénoms, par une fonction pure (casse, accents, tirets, mots entiers). Même contrôle pour l'INS et l'identité
  provisoire. Motif de journal sans donnée de santé.
- **Gestes** : le serveur accepte « Changer de patient » et « Détacher » pour tout document rattaché ; l'écran périmé reste
  refusé (409).
- **La correction tient** : une décision « retiré de toute fiche » est gardée dans `ManualPatientAttachments`
  (`PatientId` vide), ancrée au document, avec son auteur réel. `DocumentWorkStateRelinker` la rejoue après un déplacement,
  une réanalyse ou un retour de corbeille.
- **Clients** : un document rangé seul s'affiche comme avant. « Corriger le patient », dans « Plus d'actions », montre sa
  fiche et les deux gestes. Quand il porte l'INS de la fiche quittée, la question de la règle 8 précède **les deux** gestes.
- Bandeau « à rattacher » : il ne dit plus « ne porte aucun INS qualifié », ce qui serait faux pour un document retiré.
- weda2 : le résumé de la carte « Patient » repliée nomme la **fiche** et non le nom écrit sur le document.

### Portes d'entrée des deux gestes
Route `attach-patient`, route `detach-patient` et rattachement rejoué par `DocumentWorkStateRelinker` : les trois passent par
la même décision ancrée. Aucune autre écriture de `PatientId` ne contourne le contrôle d'identité.

### Preuves rouges
| Preuve | Rouge |
|---|---|
| interop-cda, deux formes de prénoms | 3 rouges avant le code, puis 521 verts |
| Défauts A (prénom non comparé, refus des documents avec INS, colonne non vide) | 6 application, 4 infrastructure, 7 intégration |
| Défauts B (seul prénom affiché, détachement oublié, écran périmé accepté, absent = contraire) | 11 application, 4 infrastructure, 5 intégration |
| Défauts C (aucune normalisation, clé d'ancrage non reprise) | 5 + 1 |
| Défaut D (seul le dernier prénom comparé) | 3 |
| Mobile (document avec INS jamais « à la main », toujours affiché, sans question, sans entrée de menu) | 7 rouges sur 149 |
| weda2 (mêmes défauts) | chaque test nouveau rouge joué seul |

Document d'un message de patient (détachement oublié) et accord des documents d'un même patient du corpus (« tous les
prénoms » au lieu d'« un seul ») : vus rouges dans une copie jetable.
« Change de patient aussitôt quand la fiche porte une autre INS » (clients) garde un
comportement existant.

Propriétés permanentes : `PatientFirstNamePropertyTests`, 4 propriétés, 10 000 tirages chacune, graine 612, chacune vue
rouge.

`PatientFolderEndToEndTests.ADocumentCarryingAnIns_CannotBeDetached_…` fixait l'ancienne règle : inversé.

### Corpus de test (167 documents, données synthétiques)
« À intégrer » : 31 avant (7 sans INS, 24 à clé fausse) → **34** après. Les 3 de plus portent un autre prénom sur une INS
d'essai partagée par deux identités fictives : c'est exactement le cas visé. Nombre de fiches inchangé (7).

### Épreuve rejouée (générateur archivé, 3 graines × 60 s)
Rejeu brut : des écarts R8 sur des numéros sans type connu (E1) et 5 écarts R5 après des gestes simultanés (E6), tous deux
hors périmètre. Ces deux cas isolés : R8 **0 sur 57**, R1 0 sur 187, R3 0 sur 159, R5 0 sur 214, R6 0 sur 3 021.

### Migration (règle 7c)
`20261225200000_KeepManualDetachments` relue : la montée ne touche que le schéma, sans suppression. Le retour arrière
supprime les seules décisions de détachement, que l'ancien schéma ne sait pas porter.

### Limites
- Un document sans identité stable (message sans Message-ID, CDA sans `id` ni `setId`) ne peut pas garder la décision une
  fois sa ligne supprimée.
- « Marie » et « Marie-Anne » s'accordent (accepté au task file).

### Impact sur les consommateurs
`contract_impact.py check` : `api-mcp`, `client-mobile` et `client-angular` **sans impact**.

### Passe qualité
api-mail : 4 relecteurs, commit `713f5834`. Écartés : lecture groupée des décisions par message (gain marginal), ancrage
d'anciens acquittements (hors périmètre), allocations de la comparaison (négligeables). Clients : relecture directe du diff,
sans les quatre agents ; reformatage étranger à la task retiré.

### Parcours e2e
**E2E-PATIENT-007 v1** sur les deux clients, sur la donnée existante `cda-deux-patients` (aucun ajout au seed). Joué avec
E2E-PATIENT-003 et E2E-MAIL-002, puis rejoué sur le même banc : vert. **Rouge** sur les deux clients avec les composants
d'avant (« Corriger le patient » absent du menu). Écran relu sur capture des deux côtés.

### Suites
| Dépôt | Résultat |
|---|---|
| api-mail | intégration 1 754 verts, 18 ignorés ; application 5 066 ; infrastructure 769 ; domaine 432 ; api 1 554 ; 0 rouge |
| client-mobile | 2 609 verts, build vert, ESLint 0 erreur |
| client-angular | 13 projets verts, build vert, ESLint 0 erreur |
| interop-cda | 521 verts, 7 ignorés |

Un premier passage api-mail avait montré `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_…` rouge sous forte charge :
flaky déjà noté par task-537, vert seul et au second passage complet.

### Préventions
`conventions/csharp.md` : « trait-d-identite-toutes-les-valeurs ». `conventions/e2e.md` : ligne « Trous du filet ».

### Vérification de la DOD
Tous les points sont faits. Aucune INS, aucun nom ni prénom dans les journaux ajoutés ; `data-testid` posé sur chaque bouton
ajouté.

### Reprise 1 après /review
| Constat | Correctif | Test | Rouge |
|---|---|---|---|
| **B1** doublon ou ancienne version masqués après un changement de fiche | `ActiveMedicalDocuments.NotHiddenInItsRecord()` : un lien ne masque que si l'autre document est dans la même fiche. Employé par la requête « document actif » (dossier, documents, biologie, acquittements, compteurs), par le widget « patients avec des non-lus » et par « messages sans rien de nouveau » (non-lus du jour hors ligne) | `PatientFolderEndToEndTests.ACopyMovedToAnotherRecord_IsReadInItsFolder_ItsDocumentsAndItsBiology`, `ANewVersionDetached_LetsThePreviousOneBeReadAgain_UntilItIsPutBack`, `FolderOperationsEndToEndTests.ACopyMovedToAnotherRecordByHand_IsReadThere_AlsoWhenReanalysedThenMoved` (vraie réception, réanalyse, trois déplacements) | les 3 rouges avant le code (dossier vide) ; puis rouges à nouveau, le filtre commun corrigé et les deux autres lecteurs laissés d'avant |
| **S1** weda2 : demande de correction gardée au changement de message | `correctingMail` remis à zéro par `resetForMailChange` | side-panel « ne vaut que le temps de la lecture » | oui |
| **S2** clients : rattaché à la main lu « rangé seul » jusqu'à la relecture | auteur sans nom posé localement, remplacé à la relecture | weda2 side-panel « aussitôt rattaché à la main » ; mobile « reads a well-filed document as attached by hand… » | oui |
| **S3** clients : fiche non lue | question de la règle 8 pour tout document porteur d'une INS | panneau : weda2 (2 cas), mobile (1 cas) | oui |
| **S4** commentaires périmés sur le 409 | réécrits (services, utilitaires d'erreur) | sans objet | sans objet |
| **S5** noms des tests rouges | ci-dessous | | |

**Lecteurs des liens laissés tels quels** : le signal « doublon » et la chaîne de versions servis avec le document. Les
clients ne s'en servent que pour un bandeau d'information, jamais pour masquer.
`BiologyRepositoryIntegrationTests.GetPatientsWithAbnormalUnreadResultsAsync_ExcludesDuplicatesAndSupersededVersionsAsync`
liait des documents de trois patients différents : la donnée d'essai est passée dans une seule fiche, et le compte est affirmé.
**Limite** : trois versions dont celle du milieu change de fiche → la première redevient visible à côté de la troisième,
avec son bandeau « remplacé ». Choix : ne pas masquer dans le doute (task-193).

**Tests rouges par défaut (S5)** :
- **A** (prénom non comparé, INS refusée, colonne non vide) : `IdentityVigilanceEndToEndTests.ADocumentWithAContraryFirstName_WaitsInTheQueue_AndOpensNoRecord`,
  `ADocumentFiledByItsIns_IsMovedThenDetachedThenPutBackByHand`, `ADocumentOfTheQueueCarryingARefusedIns_IsIntegratedByHand_ThenDetached_BackToTheQueue` ;
  `FolderOperationsEndToEndTests.ADocumentWithAnInsDetachedByHand_StaysToIntegrate_…`, `ADocumentWithAnInsMovedToAnotherRecordByHand_StaysThere_…`,
  `ADocumentWithAnInsDetachedByTheDelegate_IsReadToIntegrateByTheHolder_…` ; `KeepManualDetachmentsMigrationTests` ;
  `PatientRepositoryTests.AttachDocumentToPatientAsync_DocumentFiledByItsOwnIns_…`, `DetachDocumentFromPatientAsync_DocumentFiledByItsOwnIns_…`,
  `…_ADocumentWithoutAnchor_…`, `…_ADocumentWithoutStableIdentity_…` ; `PatientIdentityCheckTests` (4 cas contraires),
  `PatientFirstNamePropertyTests.WithoutACommonFirstName_TheIdentityIsAlwaysContradicted`.
- **B** (seul prénom affiché, détachement oublié, écran périmé, absent = contraire) :
  `IdentityVigilanceEndToEndTests.ADocumentWithAnotherUsedFirstName_ButACommonBirthFirstName_IsFiled`,
  `ADocumentFiledByItsIns_TouchedFromAStaleScreen_IsRefused_AndDoesNotMove`, `ACdaWithAValidKeyAndConcordantTraits_IsAttachedToTheExistingRecord`,
  `FolderOperationsEndToEndTests.ADocumentWithAnInsDetachedByHand_StaysToIntegrate_…` ; `PatientFirstNamePropertyTests.AnAbsentFirstName_NeverContradicts` ;
  `PatientRepositoryTests.DetachDocumentFromPatientAsync_WithAStaleExpectedPatient_IsRefusedAsync`.
- **C** (aucune normalisation, ancre non reprise) : `PatientFirstNamePropertyTests.CaseAccentsHyphensSpacesAndOrder_NeverChangeTheResult`,
  `PatientIdentityCheckTests` (4 cas d'accord), `PatientRepositoryTests.…_ADocumentWithoutAnchor_GetsItsAnchor_…`.
- **D** (seul le dernier prénom) : `PatientFirstNamePropertyTests.WithACommonFirstName_…`, `PatientIdentityCheckTests` (Jean-Pierre / Jean).
- **Message de patient** (copie jetable) : `FolderOperationsEndToEndTests.APatientMessageWithAnInsDetachedByHand_StaysToIntegrate_…`.

**Suggestions du passage 2, corrigées après l'approbation** (api-mail `1b3ed3a5`, client-mobile `c236d33`,
client-angular `e6cb6346`), chacune vue rouge :
- **R1** : `GetUidsWithOnlyDuplicateOrSupersededDocumentsAsync` ne lit que la génération courante du dossier. Le test par la
  vraie réception ajoute un message d'une génération passée au même UID (rouge par mutation).
- **R2** : le widget n'annonce plus « doublon » pour une copie seule dans sa fiche (`ACopyMovedToAnotherRecord_…`).
- **R3** : clients, la question de « Changer de patient » ne change plus quand la fiche arrive après le clic.
- **R4** : le compteur « à acquitter » passe de 1 à 2 quand la copie a sa propre fiche (rouge par mutation).

**Prévention** : `conventions/csharp.md`, « lien-qui-masque-borne-a-la-fiche ».
**Suites** : api-mail 1 757 intégration (18 ignorés), 5 066 application, 769 infrastructure, 432 domaine, 1 554 api, 0 rouge ;
client-mobile 2 611 verts ; client-angular tous projets verts ; builds verts, ESLint 0 erreur. `contract_impact.py` : aucun impact.
Serena : non sollicité dans cette reprise, lecteurs des liens listés par git grep.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
Relecteur : `reviewer`. Serena : utilisé (6 recherches), complété par git grep. `contract_impact.py check` : api-mcp,
client-mobile, client-angular sans impact. Relu à : api-mail `d92d8124`, dtos-mss `9583c41`, interop-cda `6ec3975`,
client-mobile `05206b2`, client-angular `d509e2b8`.

#### À corriger par la reprise
- **B1 (bloquant)** — api-mail : un CDA signalé doublon (`DuplicateOfId`), ou remplacé (`SupersededByDocumentId`), reste
  masqué quand il change de fiche. Un renvoi déplacé vers la fiche X n'y apparaît pas ; une v2 détachée laisse la v1
  masquée dans Y. Le lien ne doit masquer que si l'autre document est actuellement dans la même fiche. Vérifier tous les
  lecteurs de ces liens (dossier, biologie, acquittements, message redondant). Tests d'intégration vus rouges.
- **S1** — weda2 : `correctingMail` n'est pas remis à zéro au changement de message (règle 7).
- **S2** — clients : après un rattachement à la main, le document porteur d'une INS se lit « rangé seul » jusqu'à la relecture.
- **S3** — clients : fiche non lue → poser la question de la règle 8 pour tout document porteur d'une INS.
- **S4** — clients : commentaires périmés sur le 409.
- **S5** — nommer les tests rouges de chaque défaut au `## Develop log`.

#### Arbitrage humain
- **H1** — la fiche ne garde qu'un prénom. Ouverte sur le prénom utilisé, elle envoie « à intégrer » tous les documents d'un
  émetteur qui n'écrit que le premier prénom de naissance. Conforme à la règle 2. Recommandation : l'accepter, et traiter
  « garder tous les prénoms sur la fiche » dans une autre task si le cas se voit.

### Passage 2 (revue anticipée, reprise 1) — APPROVED
Relecteur : `reviewer`. Serena : utilisé (3 recherches sur api-mail), `git grep` sur client-angular. `contract_impact.py
check` : api-mcp, client-mobile, client-angular sans impact.

**approved at** : api-mail `c175c481`, client-mobile `657377da`, client-angular `2ef00c6f`, dtos-mss `9583c41`, interop-cda `6ec3975`.

B1 et S1 à S5 corrigés, aucune récidive. Règle 1b : les trois tests de B1 traversent la vraie pile, vus rouges.

Suggestions non bloquantes, corrigées après l'approbation (diff relu par la validation finale) :
- **R1** — messages sans rien de nouveau : se limiter à la génération courante du dossier.
- **R2** — widget « patients avec des non-lus » : « doublon » affiché pour une copie rangée dans une autre fiche.
- **R3** — clients : la question posée change quand la fiche arrive après le clic.
- **R4** — compteur « à acquitter » non lu par un test après un changement de fiche.

### Passage 3 (validation finale) — APPROVED
Relecteur : `reviewer`. Serena : utilisé (3 recherches), complété par `git grep` pour les gabarits. `contract_impact.py check` :
api-mcp, client-mobile, client-angular sans impact.

**approved at** : api-mail `1b3ed3a5`, client-mobile `c236d33`, client-angular `e6cb6346`, dtos-mss `9583c41`, interop-cda `6ec3975`.

- Build + tests : vert de /sonar réutilisé (api-mail), de /lint-angular et de /lint-mobile (clients) ; rejoués pour
  interop-cda (521 verts, 7 ignorés) et dtos-mss (build).
- R1 à R4 corrigés, aucune régression trouvée, aucune récidive. DOD tenue ; branches à jour de leur branche d'intégration.
- Règle 1b, comportement → test (preuves rouges au `## Develop log`) :
  - prénom contraire ; prénom de naissance commun → `IdentityVigilanceEndToEndTests.ADocumentWithAContraryFirstName_…`,
    `ADocumentWithAnotherUsedFirstName_…` ;
  - changer, détacher, remettre ; écran périmé → `ADocumentFiledByItsIns_IsMovedThenDetachedThenPutBackByHand`,
    `ADocumentFiledByItsIns_TouchedFromAStaleScreen_…` ;
  - la correction tient, délégataire tracé → `FolderOperationsEndToEndTests.ADocumentWithAnInsDetachedByHand_…`,
    `ADocumentWithAnInsMovedToAnotherRecordByHand_…`, `ADocumentWithAnInsDetachedByTheDelegate_…` ;
  - copie ou ancienne version lisible dans sa fiche → `PatientFolderEndToEndTests.ACopyMovedToAnotherRecord_…`,
    `ANewVersionDetached_…`.

Suggestions non bloquantes, laissées ouvertes :
- **V1** — `HasDuplicate` du widget « patients avec des non-lus » est toujours faux (il l'était déjà) : champ et badge Blazor à
  retirer dans une task de nettoyage (changement de contrat).
- **V2** — clients : si le médecin clique « Changer de patient » avant que la fiche soit lue, et que la fiche porte une autre
  INS, la question affirme à tort que le document porte l'INS de cette fiche. Le geste reste correct.
- Épreuve R8 : 0 écart une fois isolés E1 et E6 (hors périmètre) ; le rejeu brut garde ces écarts.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,5 %, 0 issue nouvelle, 0 hotspot, 0 correctif nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Build / suite complète avec couverture : ✓ verts sur 1b3ed3a5 (1 757 tests d'intégration en trois lots simultanés,
  7 821 tests unitaires, 7 rapports fusionnés).
- Deux lancements perdus avant celui-ci, sans rapport avec le code : trois lots avec couverture partageaient le même
  dossier `bin`, et le premier fini restaurait les DLL sous les autres (`BadImageFormatException`, 16 faux rouges) ;
  puis le collecteur, absent d'un lancement direct de la DLL. Corrigé par un `bin` par lot et `--test-adapter-path`.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 97,5 % | 97,5 % | 0 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : 66,7 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `1b3ed3a5` (base `origin/develop`)
- Projets de tests : `mss.mail.api.tests`, `mss.mail.application.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1202 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MedicalDocumentsController.cs` | 36 | 17 | 1 | 66,7 % | 0 |
| `src/Api/DependencyInjection.cs` | 0 | 0 | 0 | — | 0 |

Non mutés (borne de durée) : `src/Application/Helpers/IdentityTraits.cs`, `src/Application/Helpers/PatientIdentityCheck.cs`, `src/Application/Models/PatientAttachment.cs`, `src/Application/Services/Implementation/CdaParsingService.cs`, `src/Application/Services/Implementation/PatientService.cs`, `src/Application/Services/Interfaces/IPatientService.cs`, `src/Application/Services/Repository/IPatientRepository.cs`, `src/Domain/Entities/MailDb/ManualPatientAttachment.cs`, `src/Domain/Rules/DocumentAnchor.cs`, `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs`, `src/Infrastructure/Repositories/MailDb/DocumentWorkStateRelinker.cs`, `src/Infrastructure/Repositories/MailDb/MailRepository.WorkStates.cs`, `src/Infrastructure/Repositories/MailDb/MailRepository.cs`, `src/Infrastructure/Repositories/MailDb/PatientRepository.cs`.

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des fichiers modifiés) : 18.

## Lint log

- `/lint-angular` (e6cb6346) : `mss` et `mss-lib`, **0 erreur**, aucun avertissement sur les lignes de la task, 0 itération
  de correctif. Build et suite complète verts, marqueur vert posé.

## Lint mobile log

- `/lint-mobile` (c236d33) : **0 erreur, 0 avertissement**, 0 itération de correctif. Build et suite complète verts,
  marqueur vert posé.

## E2E log

Socle + 1 scénario créé — E2E-PATIENT-007.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 15 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 scénarios verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 12 s |

- Phases : mobile — montage 111 s, suite 64 s, parité 1 s, démontage 2 s ; angular — montage 112 s, suite 79 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (1b3ed3a5)
- Quarantaines : aucune
- Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-007 | 1 | headless | Retirer de la fiche un document porteur d'une INS, puis l'y remettre | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- interop-cda : https://github.com/codengine-technologies/interop.cda.parser/pull/14 — `awaiting-human-merge`
- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/85 — `awaiting-human-merge`
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/449 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/164 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12890 — `awaiting-human-merge`

Ordre de merge : interop-cda et dtos-mss, puis api-mail, puis les deux clients.

## Timings

*(généré par `tools/timing/report.sh --task task-612 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 46 s | — | — | — | — |
| /develop | ok | 31 min 47 s | 15 (6 min 48 s) | 43 (2 h 07 min) | — | interop-cda 0B/2T, api-mail 10B/35T, client-mobile 2B/3T, client-angular 3B/3T |
| /review-code | ok | 1 min 54 s | — | — | — | — |
| /sonar | ok | 42 min 37 s | 2 (2 min 19 s) | 12 (50 min 16 s) | 3 (1 min 14 s) | 1 itération(s), api-mail 2B/12T |
| /mutation | ok | 20 min 17 s | — | — | — | mutation ×1 (20 min 03 s), partiel |
| /lint-angular | ok | 3 min 35 s | 1 (35 s) | 1 (1 min 41 s) | — | client-angular 1B/1T |
| /lint-mobile | ok | 2 min 12 s | 1 (24 s) | 1 (1 min 21 s) | — | client-mobile 1B/1T |
| /e2e | ok | 9 min 46 s | — | — | — | e2e ×2 (3 min 16 s), socle + E2E-PATIENT-007 |
| /review | ok | 6 min 08 s | 2 (14 s) | 1 (23 s) | — | dtos-mss 1B/0T, interop-cda 1B/1T |
| /tech-writer | ok | 24 s | — | — | — | — |
| **Total cycle** | | **1 h 59 min** | **21 (10 min 21 s)** | **58 (3 h 00 min)** | **3 (1 min 14 s)** | |

Autres commandes mesurées : lint ×2 (56 s), nuget-wait ×2 (2 min 01 s), restore ×1 (9.3 s)

## Merged

2026-12-26 15:41, `/merge 612 --i-tested`.

| Repo | PR | Squash | CI |
|---|---|---|---|
| interop-cda | #14 | `836f4ccf` | https://github.com/codengine-technologies/interop.cda.parser/actions/runs/51962039090 |
| dtos-mss | #85 | `91c8d3f6` | https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/51962060368 |
| api-mail | #449 | `98a37cbb` | https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51962084281 |
| client-mobile | #164 | `672db2bd` | https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/51962107540 |
| client-angular | 12890 | `35faf514` | Azure DevOps |
