# todo-task-468.md — HPRIM et INS : chaque document au bon patient

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-2
**Reprises**: 1
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13. Deuxième du lot :
un document ou une identité au mauvais patient est un risque d'identitovigilance.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « données, audit, IA » et « bugs mobile »). Le défaut
> du PDF HPRIM et celui des dates ont été relus dans le code par l'orchestrateur ; ceux de l'INS et de la fenêtre de
> rattachement mobile aussi, le 2026-11-13.

## Ce qui est établi

Lecture du code au 2026-11-13 :

- **PDF HPRIM attaché à tous les documents.** `IheXdmProcessingService.cs:317` appelle
  `HprimMedicalDocuments.FromFiles(contents, pdfFiles.FirstOrDefault()?.Content)` ; `HprimMedicalDocuments.cs:68` et
  `:107-110` attachent ce **premier** PDF à chaque résultat (le commentaire le dit : « le PDF du message est associé à
  chaque document »). Un mail de laboratoire avec `A.hpm`, `B.hpm`, `A.pdf`, `B.pdf`, ou un seul `.hpm` à plusieurs
  résultats (jusqu'à 100), range le PDF de A dans le dossier de B une fois les documents rattachés.
- **Dates HPRIM.** `HprimReader.cs:93-94` essaie `ddMMyyyy` avant `yyyyMMdd` : `20050314` est lu le 20/05/0314. Tout
  patient né entre 2001 et 2012 (ou 1901-1912) dont le laboratoire écrit `AAAAMMJJ` a une date de naissance fausse ;
  la suggestion de rattachement par traits (task-391) échoue ou propose un autre patient.
  `ParseBirthDate` (`:209-213`) ne corrige que les dates futures.
- **Séparateur à trois étoiles.** Un fichier est reconnu HPRIM sur `***FIN***` (`HprimReader.cs:79-80`), mais un
  résultat n'est clos que par `****FIN****` exact (`:74`). Un fichier à séparateurs trois étoiles est lu comme un seul
  résultat : les lignes `RES|` de tous les patients vont sous l'en-tête du premier.
- **INS corse refusée.** `InsValidationService.cs:31` lit le NIR par `long.TryParse` : un NIR portant `2A` ou `2B`
  (nés en Corse depuis 1976) échoue, `IsQualified = false`. Les deux clients bloquent alors l'envoi vers Mon Espace
  Santé (`mail-compose.component.ts:1122` mobile, `:1323` web).
- **Date de naissance déduite du NIR.** `InsValidationService.cs:64-91` fabrique une date au 1er du mois, avec un
  siècle deviné (`year <= année courante → 20xx`) : un patient né en 1925 est présenté né en 2025. Les deux clients
  l'affichent dans la confirmation d'identité avant envoi (`mail-compose.component.ts:1133-1134` mobile, `:1339-1340`
  web), par `new Date(chaîne)` qui recule d'un jour dans les fuseaux négatifs.
- **INS à l'ingestion.** `CdaParsingService.cs:331-332` reprend `INSCode.Extension` et `.Key` du CDA reçu ;
  `MailRepository.cs:463-501` s'en sert comme clé de rattachement automatique, sans contrôle de clé, sans rognage, sans
  comparer les traits à la fiche trouvée. Une INS fautive ou de remplissage d'un émetteur range le document dans la
  fiche d'un autre patient, sans alerte.
- **Fenêtre de rattachement mobile.** `patient-attachment-dialog.component.ts:219-239` (`loadCandidates`) souscrit
  sans annuler la requête précédente ; l'instance est unique dans le détail du mail. Fermer la fenêtre de DUPONT puis
  ouvrir celle de MARTIN : la réponse tardive de DUPONT remplace les candidats de MARTIN, et un toucher rattache le
  document de MARTIN à la fiche de DUPONT (`expectedCurrentPatientId` ne protège pas un document sans patient).

## Objective

Un compte rendu, son PDF et l'identité affichée du patient correspondent toujours au bon patient. Le rattachement
automatique n'a lieu que sur une identité sûre ; le doute va à l'intégration manuelle.

Règles :

1. **PDF HPRIM.**
   - Un mail portant **un seul** résultat HPRIM et **un seul** PDF : le PDF est associé à ce document.
   - Plusieurs résultats : un PDF n'est associé à un document que s'il s'apparie **sans ambiguïté** par son nom de
     fichier à ce résultat.
   - Sinon le PDF reste une pièce jointe du message, associée à aucun document.
2. **Dates HPRIM** : `AAAAMMJJ` est essayé avant `JJMMAAAA` ; une année hors de 1880 à l'année courante est rejetée
   (date absente plutôt que fausse).
3. **Séparateur HPRIM** : `***FIN***` et `****FIN****` closent un résultat de la même façon.
4. **Validation de l'INS** (`POST patients/validate-ins`) :
   - `2A` vaut 19 et `2B` vaut 18 pour le calcul de la clé (règle NIR) ;
   - **aucune date de naissance n'est déduite du NIR** : il ne porte ni le jour ni le siècle. Le champ est rendu vide ;
   - la confirmation d'identité avant envoi affiche la date de naissance de la fiche patient quand elle est connue,
     sinon aucune date ;
   - une date de naissance s'affiche sans conversion de fuseau, sur les deux clients.
5. **INS à l'ingestion** (identitovigilance, validée par l'humain le 2026-11-13) : le rattachement automatique par INS
   exige, pour les OID NIR (`1.2.250.1.213.1.4.8`) et NIA (`1.2.250.1.213.1.4.9`) :
   - une clé de contrôle valide ;
   - des traits du document (nom de naissance, date de naissance) qui **ne contredisent pas** la fiche trouvée. Un
     trait absent ne contredit pas.

   Sinon le document va dans la file « à intégrer », sans rattachement automatique **ni création de fiche**. Le
   médecin l'intègre à la main.
6. **Fenêtre de rattachement (mobile)** : une réponse qui ne concerne plus le document affiché est ignorée.

### Hors périmètre

- Les règles de signalement de la biologie (task-467).
- Le téléservice INSi et le statut « qualifié » au sens du RNIV : le champ `IsQualified` garde son nom et son sens
  actuel (clé valide) ; le renommer demanderait une publication de `dtos-mss` sans gain pour le médecin.

## Definition of Done

- [ ] Tests unitaires : association du PDF (1 résultat / 1 PDF ; plusieurs résultats appariés par nom ; ambiguïté →
      aucune association) ; dates HPRIM (`20050314`, `14032005`, `14/03/2005`, année 0314 rejetée) ; séparateur à
      trois étoiles (deux résultats lus) ; clé INS `2A` / `2B` ; aucune date de naissance déduite du NIR ; règle de
      concordance des traits (contradiction, trait absent, concordance).
- [ ] **Test d'intégration de bout en bout (règle 1b)** : un mail HPRIM à deux patients et deux PDF nommés est ingéré ;
      `GET patients/{id}/medical-documents` de chaque patient lit **son** document et **son** PDF, jamais celui de
      l'autre. Cas d'échec : deux résultats et un seul PDF non appariable → aucun document ne porte de PDF, la pièce
      reste au message. Vu rouge.
- [ ] **Test d'intégration** `POST patients/validate-ins` : un INS corse valide rend `IsControlKeyValid = true` et
      `BirthDate` vide ; un INS à clé fausse rend `IsControlKeyValid = false`. Vu rouge.
- [ ] **Test d'intégration de l'ingestion** : un CDA dont la clé INS est fausse, et un CDA dont la date de naissance
      contredit la fiche existante, ne sont pas rattachés et figurent dans la file « à intégrer » ; aucune fiche n'est
      créée. Cas nominal : clé valide et traits concordants → rattaché. Vu rouge.
- [ ] **Deux personnes sur la même boîte** (règle 14) : le délégataire intègre un document de la file ; le titulaire
      le relit dans la fiche ; la trace d'audit porte le délégataire (RPPS, nom, rôle) et le patient choisi.
- [ ] Tests de composant, vus rouges par mutation : fenêtre de rattachement mobile (réponse d'un autre document
      ignorée) ; confirmation d'identité avant envoi sans date déduite du NIR (web et mobile) ; date de naissance
      affichée sans décalage de fuseau (web et mobile).
- [ ] **Scénario e2e** `E2E-PATIENT-005` v1 ajouté à `Api/Mail/e2e/scenarios.yml`, mobile et angular requis : « un
      mail de laboratoire à deux patients range chaque compte rendu et son PDF dans la bonne fiche ». Le seed du banc
      porte un HPRIM à deux patients et deux PDF.
- [ ] Trou du filet : scénario `E2E-PATIENT-005` prouvé rouge sur le code non corrigé, ligne ajoutée dans
      `conventions/e2e.md`.
- [ ] Prévention (règle d'or) :
      - `conventions/csharp.md` : « une pièce jointe n'est associée à un document que si l'appariement est univoque » ;
        « jamais de date de naissance déduite du NIR » ; « un rattachement automatique exige une identité sûre, le
        doute va à la file à intégrer » ;
      - `conventions/angular.md` : « une réponse asynchrone se vérifie contre l'objet encore affiché avant d'être
        appliquée » ; « une date sans heure ne passe jamais par `new Date(chaîne)` ».
- [ ] Aucune INS, aucun nom de patient dans les logs ; `data-testid` sur chaque élément interactif ajouté.
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`, weda2 (`nx build weda2`, `nx test weda2`,
      `nx test mss-lib`), client-mobile (`npm run build`, `npm test -- --watch=false --browsers=ChromeHeadless`).
- [ ] ~~client-angular : code-only, aucun commit.~~ Périmé : client-angular est pushable depuis le 2026-12-10 (CLAUDE.md) ; commits et push TFS sur la branche de la task.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), weda2 (`cd Client/Angular/front && npm start`) et le
   mobile (`cd Client/Mobile && npm start`).
2. Injecter un mail de laboratoire HPRIM à deux patients, avec deux PDF nommés d'après chaque patient
   (`Tools/EmlFactory`, `--verify` avant injection ; `.hpm` seulement). Ouvrir chaque fiche (web, mobile) : chacune a
   son compte rendu et son PDF.
3. Injecter un HPRIM dont la date de naissance est écrite `AAAAMMJJ` (patient né en 2005) : la date affichée est
   juste.
4. Rédiger un message à un patient né en Corse (INS valide portant `2A`) : l'envoi n'est pas bloqué ; la confirmation
   d'identité ne montre pas de date inventée.
5. Injecter un CDA dont la clé INS est fausse : le document n'est rattaché à aucune fiche et figure dans « à
   intégrer ». L'intégrer à la main.
6. Mobile : ouvrir le rattachement d'un document, fermer aussitôt, ouvrir celui d'un autre document du même mail : les
   candidats affichés sont toujours ceux du document ouvert.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville / biologie médicale (réception des comptes rendus)
- **Vague Ségur** : V2 — intégration des comptes rendus au dossier patient
- **Exigences DSR honorées** : renforce l'identitovigilance (référentiel national d'identitovigilance, RNIV : INS et
  traits stricts) ; prolonge LGC.MDV.08 et 09 ; à confirmer dans le DSR du couloir médecin de ville
- **INS** : rattachement automatique seulement sur une INS NIR / NIA à clé valide et des traits concordants ; sinon
  intégration manuelle. Aucune date déduite du NIR. Aucune création de fiche depuis un rattachement
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel ; envoi vers Mon Espace Santé sous PSC
- **Habilitations** : personnes de la boîte sous verdict de l'opérateur (règle 14)
- **Interop CI-SIS** : CDA R2 (en-tête `recordTarget`, INS et OID) ; HPRIM (en-tête et `RES|`), lecture corrigée
- **Tracé PGSSI-S** : intégration manuelle imputée à la personne réelle, patient choisi ; `HealthDataAccess`,
  3 653 jours
- **Consentement patient** : non applicable (envoi vers Mon Espace Santé inchangé)
- **Référentiels métier** : OID INS (NIR `1.2.250.1.213.1.4.8`, NIA `1.2.250.1.213.1.4.9`), LOINC inchangé
- **Hébergement HDS** : oui — base de la boîte
- **AIPD / impact RGPD** : inchangée — aucune donnée nouvelle ; moins de rattachements erronés

## Branches
- `api-mail` (pushed) : fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon
- `client-mobile` (pushed) : fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon
- `client-angular` (pushed, TFS) : fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon — depuis feature/nova-mss-weda-integration

## Develop log

- **Serena** : non utilisé (0 recherche) — repli `git grep` / lecture ciblée.
- **api-mail** (`fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon`) :
  - HPRIM : toutes les pièces PDF lues (`MaxHprimPdfs = 100` au lieu de `Take(1)`), chaque pièce garde son nom
    source (`IheXdmScratchFile.SourceName`). `HprimMedicalDocuments.PairPdfs` : un PDF va au résultat qu'il désigne
    seul, et qui n'est désigné que par lui (1 résultat / 1 PDF ; même nom que le `.hpm` mono-résultat ; nom du patient
    parmi les mots du nom du PDF). Sinon le PDF reste une pièce du message.
  - `HprimReader` : `***FIN***` clôt un résultat comme `****FIN****` ; `yyyyMMdd` essayé avant `ddMMyyyy`, années hors
    1880..aujourd'hui rejetées, recul d'un siècle réservé aux années à deux chiffres.
  - `InsValidationService` : clé de contrôle NIR (2A → 19, 2B → 18), **aucune date de naissance** rendue. Changement de
    comportement : un INS à clé fausse ne rend plus ni adresse ni sexe (aucun client ne les lit dans ce cas).
  - Ingestion (`MailRepository.ResolveMedicalDocumentPatient`) : pour les OID NIR / NIA, clé invalide ou traits
    contradictoires (nom de naissance, date de naissance) → aucun rattachement, document dans la file à intégrer, log
    `LogUnsafeIdentity` (motif, domaine, DocumentId — aucune INS, aucun nom). Le domaine n'est adopté qu'après le
    contrôle des traits.
  - Rattachement manuel (`PatientRepository.ManualAttachmentRefusal`) : `CarriesIns` seulement si l'INS du document est
    celle de la fiche courante. Un document de la file porteur d'INS s'intègre à la main ; un document rattaché à la
    main ailleurs se détache.
  - Fixtures existantes passées à des INS à clé valide (`MailRepositoryPatientOidIdentityTests`,
    `MailRepositoryPatientIdentityIntegrityTests`, `PatientIdentityConcurrencyTests.NewIns`). Corpus ANS : l'archive
    d'imagerie porte l'OID NIR avec un matricule de 14 caractères ; elle ne crée plus de fiche
    (`CdaSampleCorpus.SafePatientIns`, test renommé `…_EtUneFicheParIdentiteSureAsync`).
- **client-mobile** : dialog de rattachement (requêtes annulées au changement de document, réponse tardive ignorée par
  `isStillShown`) ; confirmation d'identité avant envoi = date de la fiche (`getPatientByIns`), aucune ligne sans date ;
  `formatCalendarDate` (dialog et confirmation, plus de pipe `date` sur une chaîne).
- **client-angular** : confirmation d'identité = date de la fiche (`patient.birthday` ou `getPatientByIns`), aucune
  ligne sans date ; `formatCalendarDate` (aussi pour `{PatientBirthDate}` des modèles). Commit + push TFS (le point DOD
  « code-only, aucun commit » date d'avant le 2026-12-10 : client-angular est pushable).
- **Contrat** : `contract_impact.py check` → aucun impact (api-mcp, client-mobile, client-angular). Le champ
  `InsValidationResultDto.BirthDate` reste au contrat, toujours vide.

### Preuves rouges (règle 1b)

| Test | Preuve |
|---|---|
| Application (lecteur HPRIM, appariement, validate-ins, `PatientIdentityCheck`) | 45 rouges sur le code d'avant, verts après |
| `PatientRepositoryTests` (2 nouveaux) | rouges sur le code d'avant |
| `IdentityVigilanceEndToEndTests` HPRIM ×2 + `HprimReceptionEndToEndTests` 3898 | M1 « premier PDF à chaque document » → 3 rouges |
| `IdentityVigilanceEndToEndTests` validate-ins ×3, clé fausse, date contradictoire | M2 (clé = 15 chiffres), M3 (contrôle de clé neutralisé), M4 (contradiction neutralisée) → 5 rouges |
| `AuditImputationIntegrationTests.ADocumentOfTheQueue_IntegratedByTheDelegate_…` | M5 (refus dès qu'une INS est portée) → rouge |
| Mobile dialog (3 tests « ignores a late … ») | rouges sur l'ancien composant |
| Mobile + web confirmation d'identité (2 + 2) | rouges sur l'ancien `mail-compose` |
| Mobile + web `formatCalendarDate` | rouges en `TZ=America/New_York` sur `new Date(...)` |
| E2E-PATIENT-005 (mobile, banc `--serve-only`) | M1 → rouge sur « la fiche affiche le PDF du premier patient » ; `E2E-PATIENT-002` et `E2E-MAIL-002` verts dans la même commande |

Mutations appliquées sur copie, fichiers restaurés depuis le scratchpad, `grep MUTATION` vide, recompilé avant les
suites finales.

### Suites

- api-mail : build vert ; suite complète : domain 388, api 1 459, application 4 574 (+1 ignoré) verts ; infrastructure
  (11 rouges) et intégration (5 rouges) : fixtures à INS invalide et corpus corrigés, classes concernées rejouées vertes
  (21 + 26 tests). **Un rouge préexistant, hors périmètre** :
  `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` (8 tenants pour une
  adresse). Il rougit à l'identique sur `origin/develop` (worktree jetable, 2026-12-14) : à traiter par une task dédiée.
  Pour cette raison, le vert d'api-mail n'est **pas** marqué (`green.py`) : `/review` rejouera la suite.
- client-mobile : `npm run build` vert ; `npm test` 2 336 verts ; `tsc -p e2e/tsconfig.json` vert.
- client-angular : `nx build weda2` vert ; `nx test weda2` 107 fichiers verts ; `nx test mss-lib` 212 fichiers verts ;
  `tsc -p e2e/mss-e2e/tsconfig.json` vert. Vert non marqué (la suite `npm test` complète, toutes librairies, n'a pas
  été jouée).
- Vert marqué : client-mobile `d4165e3c`.
- E2E-PATIENT-005 sur le code corrigé, banc `--serve-only` commun : Angular `E2E-PATIENT-002|E2E-PATIENT-005` 2 verts ;
  mobile `E2E-MAIL-002|E2E-PATIENT-002|E2E-PATIENT-005` 3 verts, puis E2E-PATIENT-005 rejoué seul sur le banc consommé,
  vert. Démontage : arrêt forcé du backend au bout de 3 min, aucun conteneur e2e résiduel.

### Commits

- api-mail `9176facf`, client-mobile `d4165e3c`, client-angular `b8e53c50` (TFS) — poussés.

### Seed e2e

`hprim-deux-patients` : HPRIM à deux résultats (patients fictifs propres `DEUXLABO-UN` / `DEUXLABO-DEUX`, **sans ligne
RES** : aucun résultat structuré, aucun acquittement), deux PDF nommés d'après eux, celui du premier résultat en seconde
pièce. Message lu, âgé de 59 min 30 s (entre `cr-bio-hprim` et `mail-lu`, qui reste le plus ancien des messages suivis).
Vérification `seed-partage-des-deux-clients` : les compteurs de biologie et de non-lus ne bougent pas, aucun document
n'a d'INS (pas de nouvelle fiche, aucun parcours patient ni tableau de bord touché). Les vues par tag comptent depuis le
serveur.

### Limites

- Les deux clients cachent encore « changer / détacher » pour un document porteur d'INS rattaché à la main
  (`isAttachedByHand`), alors que le backend l'autorise désormais. Hors DOD, à reprendre si l'humain le souhaite.
- E2E-PATIENT-005 juge le PDF sur la pièce servie par la route de l'écran (`download/attachment/{pdfFileName}`), pas
  sur le rendu de la modale.

### Reprise 1 (après /review --code passage 1)

- **B1** — deux tests d'intégration HTTP sur PostgreSQL (`IdentityVigilanceEndToEndTests`) :
  - `ADocumentFiledByItsIns_CannotBeMovedOrDetachedByHand` : document classé par son INS, `attach-patient` vers une autre
    fiche et `detach-patient` → 409, il reste dans sa fiche. **M6** (INS de la fiche courante toujours nulle) → rouge.
  - `ADocumentOfTheQueueCarryingARefusedIns_IsIntegratedByHand_ThenDetached_BackToTheQueue` : document de la file à clé
    fausse, intégré à la main (204, dans la fiche, file à 0), puis détaché (204, fiche vide, file à 1). **M5** (refus dès
    qu'une INS est portée) → rouge.
  - Mutations restaurées depuis le scratchpad, `grep MUTATION` vide, solution recompilée ; classes
    `IdentityVigilanceEndToEndTests` + `AuditImputationIntegrationTests` rejouées : 19 verts.
- Log d'ingestion sans patient : « no INS, or unsafe identity » (motif dans l'avertissement `LogUnsafeIdentity`).
- client-angular : nom et date de la confirmation d'identité lus dans la même source, la fiche (`getPatientByIns`) ; les
  contacts ne servent plus qu'en l'absence de fiche. Spec « reads the name in the patient record… » rouge sur
  `b8e53c50`, verte après ; `nx test mss-lib` 212 fichiers verts, `nx build weda2` vert.
- Preuve rouge Angular d'E2E-PATIENT-005 : **non rejouée** sous mutation. La mutation M1 est côté serveur, et
  l'assertion qui rougit (PDF servi par la route de l'écran) est la même dans les deux specs ; la voie Angular a été
  vue verte sur le code corrigé.
- DOD : la case « client-angular : code-only » est annotée périmée.
- Commits : api-mail `37edd38b`, client-angular `4dfc2997` (poussés).

## Sonar log

SonarQube 26.12 du couloir forge-2 (`sonar.token`). Deux analyses complètes, cinq rapports OpenCover, suites vertes à
chaque fois (domain 388, application 4 574 puis 4 577 + 1 ignoré, infrastructure 752, api 1 459, integration 1 508
+ 18 ignorés).

- Phase 1 (new code), analyse 1 sur `37edd38b` : Quality Gate OK, 0 issue, 0 hotspot, mais new_coverage 92,4 % (< 95 %).
  Trous du diff de la task : 4 conditions, aucune ligne. Les autres trous (FolderAction*, MailHandlingRepository,
  ImapService.FolderActions) viennent d'une autre task fusionnée dans la fenêtre, hors périmètre.
  - `HprimReader.TextLines` : borne « avant-dernière ligne » d'un premier résultat sans fin de résultat →
    `Read_FirstResultWithoutEndOfResult_ReadsTheTextUpToTheEndOfFile` (rouge sous mutation « borne retirée »).
  - `HprimReader.ParseAnyYear` : texte nul → `ParseDate_Null_IsNull`.
  - `HprimMedicalDocuments.Designates` : nom sans mot → `FromFiles_AResultWithoutANameWord_DesignatesNoPdf` (rouge sous
    mutation « garde `Count > 0` retirée » : le PDF serait donné au document sans nom).
  - `MedicalSourceParts.HprimSourceParts` : `ContentType?.` inaccessible (MimeKit ne rend jamais de ContentType nul) → `.`.
  - Commit `24afa3c4`, poussé.
- Phase 1, analyse 2 sur `24afa3c4` : Quality Gate OK, new_coverage 100 %, 0 issue, 0 hotspot. La période de nouveau
  code du serveur est « depuis l'analyse précédente » : elle ne porte plus que ce dernier commit.
- Phase 2 (legacy) : **0 itération, non jouée**. Les 24 issues restantes sont hors du module de la task : concurrence
  et keepalive de la session IMAP (S8949 / S6966, correctifs comportementaux), scripts de banc Python/k6, une règle de
  contrôleur. Les toucher sortirait du périmètre (règle 6), à 30 min d'analyse par itération.
- Tests ajoutés : 3. Aucune règle corrigée à la main, donc rien à ajouter dans `conventions/csharp.md`.
- Marqueur vert api-mail posé (`24afa3c4`, par sonar).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % (fenêtre précédente) → 92,4 % sur la task | 100 % | +7,6 pt sur la task |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,4 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log

### client-angular (/lint-angular)

Base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss` (mss, mss-lib, mss-e2e).

| Itération | Erreurs | Avertissements | Action |
|---|---|---|---|
| Baseline | 7 (4 prettier, 3 jsdoc) | préexistants (max-lines, require-example, complexity) | — |
| 1 (`--fix`) | 2 (`require-returns` sur squelettes vides) | inchangés | prettier appliqué ; 3 squelettes JSDoc posés |
| 2 (manuel) | 0 | inchangés | 3 blocs JSDoc complétés (`attachmentText` de la task ; `chooseFolderAction`, `depositForFolder` d'une autre task, même fichier) |

- Build affecté : `weda2:build:production` vert. `mss:build:production` rouge sur le budget du bundle initial
  (2,34 MB > 1 MB). **Préexistant** : identique sur `origin/feature/nova-mss-weda-integration` (`4e7eac61`, vérifié dans
  un worktree jetable, retiré). La commande de build du dépôt (`npm run build` = `nx build weda2`) est verte.
- Tests affectés : 3 tâches vertes (`--skipNxCache`). `tsc` des specs e2e : vert.
- Commit `5feaf9e8`, poussé. Marqueur vert non posé (build affecté non entièrement vert, suite `npm test` complète non
  jouée) : `/review` rejouera.
- `conventions/angular.md` : `jsdoc/require-jsdoc` → 17 occurrences (task-468), consigne « jouer `nx lint mss-e2e`
  après tout code du support e2e Angular ».

## Lint mobile log

- `npm run lint` (`ng lint`) sur `d4165e3` : **All files pass linting** (0 erreur, 0 avertissement signalé). Aucune
  itération, aucun commit. Vert de /develop (`d4165e3`) toujours valable.

## E2E log

| Voie | Mode | Jouée / réutilisée | Périmètre | Résultat | Durée | HEAD couverts |
|---|---|---|---|---|---|---|
| mobile | montage commun (`both`) | jouée | socle + E2E-PATIENT-005 | 2 verts, 0 flaky, 0 rouge | 3 min 23 s | api-mail `24afa3c4`, client-mobile `d4165e3c` |
| angular | montage commun (`both`) | jouée | socle + E2E-PATIENT-005 | 3 verts, 0 flaky, 0 rouge | 3 min 20 s | api-mail `24afa3c4`, client-angular `5feaf9e8`, client-mobile/e2e `d4165e3c` |

Phases (mobile) : build 53 s, apphost 32 s, seed 39 s, suite 64 s, parité 1 s, démontage 2 s. Angular : backend 126 s,
suite 73 s.

Socle + 1 scénario créé : E2E-PATIENT-005

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte (porte `gate`, code 0, `scope.txt` =
`socle,E2E-PATIENT-005`, identique dans les deux `*-lane.json`).

- Flaky : aucun. Quarantaines : aucune. Divergences ouvertes : aucune.
- Démontage : ports 5052, 8100, 4200, 3993, 3465, 3143 libres ; aucun conteneur `e2e-dovecot-*` / `e2e-greenmail-*`.
- Écrans touchés sans spec e2e modifié : aucun (specs mobile et Angular modifiés pour E2E-PATIENT-005).

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-005 | 1 | headless | Un mail de laboratoire à deux patients range chaque compte rendu et son PDF dans la bonne fiche | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/402 — label `awaiting-human-merge` (à merger d'abord)
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/149 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12453 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`. Corps compact : `Tools/azdo/pr.py` tronque en points de code, Azure DevOps compte en unités UTF-16 (émojis) → 400 au premier essai.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : utilisé (15 recherches `serena-apimail`, 9 avec résultat ; `serena-angular`
non utilisé, grep ciblé sur 6 fichiers).
Revu à : api-mail `9176facf`, client-mobile `d4165e3`, client-angular `b8e53c50`.

Contrat (`contract_impact.py check`, 4c) :
- api-mcp : aucun impact
- client-mobile : aucun impact (avertissements de lecture tolérante préexistants)
- client-angular : aucun impact (avertissements de lecture tolérante préexistants)

Scénario (4b, clause DOD) : E2E-PATIENT-005 v1 au catalogue, mobile et angular requis, implémenté dans les deux specs
(`scenario('E2E-PATIENT-005', 1)`).

Règle 1b :

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| HPRIM deux patients, deux PDF nommés : chaque fiche lit son PDF | `IdentityVigilanceEndToEndTests.AnHprimForTwoPatients_WithTwoNamedPdfs…` | M1 |
| Un seul PDF non appariable : aucun document n'a de PDF | `…WithOneUnpairablePdf…`, `HprimReceptionEndToEndTests` 3898 | M1 |
| validate-ins : Corse, clé fausse, `BirthDate` vide | `ValidateIns_…` | M2 |
| Ingestion : clé fausse, date contradictoire, nominal | `ACdaWhoseInsKeyIsWrong…`, `ACdaWhoseBirthDateContradicts…`, `ACdaWithAValidKey…` | M3, M4 |
| Délégataire intègre un document de la file (règle 14) | `AuditImputationIntegrationTests.ADocumentOfTheQueue…` | M5 |
| Détacher un document porteur d'INS rattaché ailleurs ; refus maintenu pour la fiche de sa propre INS | **aucun (InMemory seulement)** | **❌ B1** |
| Parcours médecin | E2E-PATIENT-005 | M1 (mobile) |

#### À corriger par la reprise

- **B1 (règle 1b)** — `PatientRepository.ManualAttachmentRefusal` / `LoadForManualAttachmentAsync`
  (`PatientRepository.cs:1128-1156`) : les comportements exposés par `POST medical-documents/{id}/attach-patient` et
  `detach-patient` ne sont prouvés que par `PatientRepositoryTests` (InMemory). Ajouter des tests HTTP sur PostgreSQL
  qui lisent statut et fiche dans la réponse réelle : (a) un document ingéré et classé par son INS, `attach-patient`
  vers une autre fiche → refusé (`CarriesIns`) ; (b) un document de la file porteur d'INS, intégré à la main à une autre
  fiche, puis `detach-patient` → 200 et retour dans la file. Chacun vu rouge par mutation (« refus dès qu'une INS est
  portée », « INS de la fiche courante toujours nulle »).
- Dans la même passe (suggestions réelles, non bloquantes) :
  - `MailRepository.cs:390-396` : le log « without patient link (no INS) » est trompeur après un refus d'identité ; le
    dire ou le sauter quand `LogUnsafeIdentity` a écrit.
  - client-angular `mail-compose` : lire nom et date dans la même source (la fiche, `getPatientByIns`), comme le mobile.
  - Develop log : consigner la preuve rouge M1 de la voie Angular.
  - DOD : la case « client-angular : code-only, aucun commit » est périmée (client-angular pushable depuis le
    2026-12-10).

#### Arbitrage humain

- `PatientContactPublisher` (hors diff) crée ou enrichit encore un contact patient à partir de l'INS et des traits d'un
  document dont l'identité a été refusée (INS valide A, traits de B → contact au nom de B, adresse `A@patient.mssante.fr`).
  La règle 5 de l'US ne vise que la fiche. Recommandation de la forge : appliquer le même contrôle d'identité sûre avant
  de publier le contact (task de suivi si l'humain le confirme).

#### Suggestions (non bloquantes)

- `MedicalSourceParts.cs:72` : jusqu'à 100 PDF téléchargés par message HPRIM ; pré-filtrer sur les noms du `summary`.
- `HprimMedicalDocuments.FromFiles(IReadOnlyList<byte[]>)` n'a plus d'appelant de production (tests seulement).
- Document sans OID : rattachement sans contrôle de clé ni de traits (conforme à la règle 5, limitée à NIR/NIA).
- Les deux clients cachent « changer / détacher » pour un document porteur d'INS intégré à la main (limite déjà notée).

### Passage 2 (revue anticipée) — APPROVED

Relecteur : sous-agent `reviewer`. Serena : utilisé (7 recherches : 4 `serena-apimail`, 3 `serena-angular`).
**Approved at** : api-mail `37edd38b`, client-mobile `d4165e3`, client-angular `4dfc2997`.

Contrat (4c) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.

Diff de la reprise relu en premier : rien de cassé. `resolvePatientRecordByIns` a un seul appelant, l'ancien nom n'a
plus de référence ; `LoadForManualAttachmentAsync` (appelé par attach et detach) inchangé ; seul le texte d'un log
change côté api-mail.

Constats du passage 1 : B1 fermé (tests HTTP PostgreSQL, M6 et M5) ; log, source nom/date Angular, case DOD corrigés ;
preuve M1 Angular consignée (justification, non rejouée).

Règle 1b, lignes ajoutées :

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Document classé par son INS : déplacement et détachement refusés (409), reste dans sa fiche | `ADocumentFiledByItsIns_CannotBeMovedOrDetachedByHand` | M6 |
| Document de la file à INS refusée : intégré à la main, puis détaché, retour dans la file | `ADocumentOfTheQueueCarryingARefusedIns_IsIntegratedByHand_ThenDetached_BackToTheQueue` | M5 |

#### Arbitrage humain (reporté)

- `PatientContactPublisher` : contact créé ou enrichi à partir d'une identité refusée (voir passage 1).

#### Suggestions (non bloquantes)

- E2E-PATIENT-005 voie Angular : preuve rouge seulement sur la voie mobile ; une mutation M1 rejouée sur Angular fermerait le point.
- Test (a) : lire le `detail` du ProblemDetails pour distinguer `CarriesIns` de `CurrentPatientChanged` (tous deux 409).
- `getPatientFullName` rend « undefined undefined » sans noms, donc le repli `|| ins` ne sert jamais (sans effet en production).
- Cas limite : un document de la file intégré à la main dans la fiche de sa propre INS (traits contradictoires) ne peut plus en être détaché.

### Passage 3 (validation finale) — APPROVED

Relecteur : sous-agent `reviewer`, sur le diff postérieur à l'approbation : api-mail `37edd38b..24afa3c4` (tests de
couverture Sonar, `ContentType?.` → `.`), client-angular `4dfc2997..5feaf9e8` (prettier, JSDoc), client-mobile inchangé.
Serena : non utilisé (diff petit, lecture directe et `git grep`).

- Build + tests : api-mail — vert de /sonar réutilisé (`24afa3c4` : domain 388, application 4 577, infrastructure 752,
  api 1 459, integration 1 508, 0 échec) ; client-mobile — vert de /develop réutilisé (`d4165e3c`) ; client-angular —
  `npm run build` vert, `npm test` (`nx run-many -t test`, 12 tâches) vert, vert marqué (`5feaf9e8`).
- `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` : rouge à la première
  suite de /develop (et sur `origin/develop`), **vert** aux deux suites complètes de /sonar. Test instable préexistant,
  hors du périmètre de la task ; signalé dans la PR api-mail.
- Contrat (4c) : api-mcp, client-mobile, client-angular — aucun impact.
- E2E (4b) : `## E2E log` vert, socle + E2E-PATIENT-005 (seul identifiant ajouté au catalogue, v1), deux rapports
  exécutés.
- Règle 1b : aucun comportement nouveau depuis le passage 2 ; table du passage 2 valable.
- Synchronisation : les trois branches sont à jour avec `origin/develop` / `origin/feature/nova-mss-weda-integration`.

Suggestion : `ParseDate_Null_IsNull` passe `null!` à un paramètre `string` ; déclarer `ParseDate(string? text)`, ou
retirer le test.

## Retours de recette

### Recette du 2026-12-15 — **ok** (humain, poste)

Montée par `/recette` à 15:14 : api-mail `b9bc5d4a`, client-mobile `a4f89d2`, client-angular `1b046db6`. Les branches
d'api-mail et de client-angular avaient d'abord été fusionnées avec leur intégration (conflits avec task-467 résolus,
poussés). Boîte de test de Virginie (`virginie.medecinrpps0062267@medecin.formation.mssante.fr`), patients fictifs.
Données générées dans `C:\temp\recette-468\` (poste seulement), un dossier par scénario.

**Vérifié conforme** (constaté par l'humain, relu en base) :
- **HPRIM à deux patients** (mails UID 16329 et 16330) : deux documents, chacun avec son PDF nommé d'après lui
  (GIRAUD Eric, ROUX Arthur), ses résultats (hémoglobine, leucocytes, plaquettes) et sa fiche une fois intégré à la main.
  Rattachement manuel tracé au nom de la personne (`ManualPatientAttachments`).
- **PDF ambigu** (mail 16328, THOMAS / DURAND, `resultats_laboratoire.pdf`) : le PDF n'est associé à aucun des deux.
- **Date HPRIM `AAAAMMJJ`** (mail 16331) : `20070113` lu au 13/01/2007 ; MARCHAND Rémi proposé et rattaché.
- **INS corse** (mail 16332, `284052A00412355`) : fiche ANTONIETTI Marie-Ange créée, née le 12/05/1984, INS conservé
  avec « 2A », document rattaché ; message vers Mon Espace Santé non bloqué par le contrôle de l'INS.
- **Clé INS fausse** (mail 16333) : document dans « à intégrer », aucune fiche créée.
- **Traits contradictoires** (mail 16334, nom de naissance MARTIN) : aucun rattachement automatique, aucune fiche
  créée ; intégré ensuite à la main chez NESSI Isabelle, tracé au nom de l'humain (rôle titulaire).
- **Mobile, fenêtre de rattachement** (mail 16330) : couvert par le `ok` de l'humain, sans constat.

**Hors task-468** (antérieurs, notés pour des `/po`) :
- affichage HPRIM de weda2 et du mobile (patient absent des onglets et des blocs Biologie, bouton « CDA structuré »,
  vue HPRIM sans résultats, ordre des documents) → **task-534**, rédigée le 2026-12-15 sur décision humaine ;
- deux fiches de la boîte de test portent la même INS (NESSI ISABELLE et NESSI Ruth), données préexistantes ;
- `PSC_PROXY_UNAVAILABLE` affiché quand la session Pro Santé Connect a expiré (`PROXY-PSC-3021`) : le message devrait
  inviter à se reconnecter.

## Timings

*(généré par `tools/timing/report.sh --task task-468 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 42 s | — | — | — | — |
| /develop | ok | 8 min 16 s | 21 (9 min 03 s) | 26 (45 min 22 s) | — | api-mail 18B/20T, client-mobile 1B/2T, client-angular 2B/4T, reprise 1 |
| /review-code | ok | 4 min 05 s | — | — | — | passage 2 APPROVED |
| /sonar | ok | 1 h 04 min | 2 (2 min 28 s) | 11 (56 min 13 s) | 4 (2 min 24 s) | 2 itération(s), api-mail 2B/11T, phase 1 : +3 tests ; phase 2 non jouée |
| /lint-angular | ok | 8 min 40 s | 1 (1 min 09 s) | 1 (1 min 41 s) | — | 2 itération(s), client-angular 1B/1T |
| /lint-mobile | ok | 31 s | — | — | — | 0 erreur |
| /e2e | ok | 3 min 59 s | — | — | — | e2e ×2 (3 min 24 s), socle + E2E-PATIENT-005, deux voies vertes |
| /review | ok | 4 min 32 s | 1 (3.3 s) | 1 (1 min 39 s) | — | client-angular 1B/1T, 3 PRs ouvertes |
| /tech-writer | ok | 56 s | — | — | — | — |
| /recette | ok | 2 h 21 min | — | — | — | recette humaine ok : 6 scénarios |
| /sync | en cours | — | 2 (55 s) | 2 (10 min 35 s) | — | api-mail 1B/1T, client-angular 1B/1T |
| **Total cycle** | | **3 h 57 min** | **27 (13 min 39 s)** | **41 (1 h 55 min)** | **4 (2 min 24 s)** | |

Autres commandes mesurées : lint ×3 (1 min 35 s), restore ×1 (30 s)

## Merged

2026-12-15, `/merge task-468 --i-tested`, après la recette humaine du même jour (**ok**). Garde 2 ter (nuit e2e)
**forcée sur décision humaine du 2026-12-15** : nuit du 2026-12-15 rouge sur E2E-FOLDER-005, défaut de task-524 hors
périmètre de task-468, correctif en task-532. Toutes les autres gardes ont passé.

- `api-mail` : `d3feac5c` (PR #402, squash), CI `develop` verte —
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49591535404
- `client-mobile` : `25cc859` (PR #149, squash), CI `develop` verte —
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49591588658
- `client-angular` : `9c02a9d2` (PR 12453 Azure DevOps, squash dans `feature/nova-mss-weda-integration`)
- Branches `fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon` supprimées sur les trois remotes.
