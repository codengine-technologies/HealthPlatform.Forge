# todo-task-472.md — Règle 14 : chaque personne son accès, chaque acte sa trace exacte

**Repos**: api-mail
**Couloir**: forge-5
**Reprises**: 3
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13 (après ajustement).

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « concurrence et sessions », « données, audit, IA »,
> « entrées et injections »). La connexion IMAP de fond partagée et la perte d'un lot d'audit ont été relues dans le
> code par l'orchestrateur le 2026-11-13.

## Ce qui est établi

Lecture du code au 2026-11-13 (`Api/Mail/src`) :

- **Connexion IMAP de fond partagée entre personnes.** La synchro de fond s'authentifie en XOAUTH2 avec le jeton PSC
  de la personne qui l'a lancée (`BackgroundImapService.cs:605-616`), puis confie la connexion au registre
  (`:520`). Le registre l'indexe par **adresse seule** (`Session/BackgroundImapConnectionRegistry.cs:56`), l'entrée
  ne dit pas à qui elle appartient (`:182-187`). Le cycle suivant, quel que soit celui qui le lance, la reprend en ne
  testant que son état (`BackgroundImapService.cs:377-378`, `:401-419`). Le NOOP de maintenance (`:120-123`) et chaque
  cycle la gardent vivante ; elle ne se ferme qu'après 60 min sans usage. Une révocation arrête la synchro lancée par la
  personne (`BackgroundSyncManager.StopSyncStartedByAsync`) mais ne ferme pas sa connexion. Effets : les lectures de la
  synchro de B passent par une session que l'opérateur attribue à A ; après la révocation de A, une session ouverte
  avec ses droits continue de lire la boîte. Le comportement de l'opérateur sur une session déjà ouverte n'est pas
  qualifié ; l'imputation fausse chez l'opérateur, elle, est certaine.
- **Préférences de notification d'une personne pour toute la boîte.** `NewMailNotifier.cs:84` lit les réglages de la
  personne du contexte (celle qui a lancé la synchro), puis `:110` diffuse à tous les flux de la boîte.
- **Plafond de sessions par adresse.** `Session/MailClientSessionManager.cs:407-439` compte les sessions par
  `OwnerEmail` et retire la plus ancienne d'une **autre** personne : sur une boîte d'organisation à quatre membres actifs
  (plafond 3), chacun évince l'autre à chaque requête.
- **Arrêt de synchro qui vide un contexte vivant.** `BackgroundSyncManager.cs:770-776` (`StopLocallyAsync`) appelle
  `runtime.UserContextInfo.Reset()` pendant que le travail annulé tourne encore : la trace qui suit (par exemple
  `MailDelete` d'un rejeu hors ligne) part sans personne ni boîte. `cts.Token` (`:137`) est lu hors `try` sur un jeton
  qui peut être disposé.
- **Repli de la personne sur la boîte.** `Infrastructure/Repositories/MailDb/BaseRepository.cs:162-165` replie
  l'identifiant de personne sur celui de la boîte quand `AuthenticationSubject` est vide ; dans ce cas
  `UserSettingsRepository.SaveSettingsAsync` (`:214-249`) écrit l'identité d'expéditeur de la boîte. Plausible : le
  chemin sans personne reste à démontrer par un test.
- **Lot d'audit perdu par une seule trace.** `AuditBackgroundService.cs:292-302` applique l'échec d'un lot à chacune de
  ses traces ; `:183-185` classe « poison » les SqlState 22, 23 **et 42** (`42501` droit manquant, `42703` colonne
  absente : des pannes d'environnement). Le tampon étant FIFO, le lot revient groupé ; à la 5ᵉ tentative toutes les
  traces qui voyagent avec la fautive sont perdues, de toutes les boîtes. Vecteur : `Api/Audit/AuditAttributes.cs:55`
  décode une seconde fois le dossier de la route (`INBOX%2500` → `INBOX\0`), et aucun champ texte n'est nettoyé du
  caractère NUL, que PostgreSQL refuse (`22021`).
- **Ingestion de fond imputée à une personne.** `UserContextInfo.cs:235` recopie `AuthenticationSubject` vers les
  portées de fond ; `AuditService.cs:124-125` n'en fait un acte système que si le sujet est vide ou si l'appelant pose
  `IsSystemAct`. `EnrichedMailPersistence.cs:114` (`MailReceive`) et `EmailBuildingService.cs:109`
  (`MedicalDocumentProcess`, avec INS et nom du patient) ne le posent pas : la synchro lancée par un délégataire
  produit des centaines de lignes « Cyril — MedicalDocumentProcess » pour des documents qu'il n'a jamais ouverts.
- **Traces sans objet.** `AuditAttributes.cs:51-58` ne renseigne que le dossier et l'UID de la route : `POST
  patients/resolve`, `POST patients/mails`, `POST search/patient` et `GET patients/{guid}/…` tracent « une fiche
  consultée » sans dire laquelle.
- **Recherche de patients.** `PatientRepository.cs:187-195`, `:213-215`, `:894-903` : `ILike(p.LastName, "%" + l +
  "%")` sans échappement ni `Take` ; `PatientsController.cs:110-112` et `:140-142` sont `[TraceExempt]`.
  `search?lastName=%` rend toutes les fiches (nom, naissance, INS, téléphones, adresse), sans trace. Même défaut
  d'échappement dans `ContactRepository.cs:312-316`.
- **Lecture et rétention du journal.** `AuditController.cs:44-56` ne borne la fenêtre (92 jours) que si `DateTo` est
  fourni, et journalise le filtre `Search` (souvent un nom de patient ou un RPPS).
  `AuditRetentionPolicy.cs:119-139` accepte toute valeur positive pour `HealthDataAccessDays`.

## Objective

Sur une boîte partagée, ce qui appartient à une personne ne sert qu'à elle ; le journal d'audit est complet, exact et
conservé, et chaque acte y est imputé à son auteur réel ou, sans personne, à un acte système.

Règles :

1. **Par personne.** La connexion IMAP de fond, l'application des préférences de notification (filtrées à la
   livraison, par abonné) et le plafond de sessions sont indexés par (boîte, personne). À la suspension, à la
   révocation ou à la déconnexion d'une personne, ses connexions de fond sont fermées et ses synchros arrêtées.
2. **Pas de repli de la personne sur la boîte.** Un acte sans personne est un acte système explicite ; la lecture ou
   l'écriture d'une donnée personnelle (réglages, signatures) sans personne est refusée. L'arrêt d'une synchro ne
   modifie jamais le contexte d'un travail encore vivant.
3. **Journal sans perte.**
   - Un lot refusé est rejoué par moitiés, jusqu'à isoler la trace fautive, rangée en **quarantaine** (conservée,
     comptée), jamais jetée.
   - Une erreur de classe 42 est transitoire (rejouée sans limite).
   - Le caractère NUL est retiré des champs texte d'une trace ; le dossier de la route n'est plus décodé deux fois.
4. **Imputation de l'ingestion.** `MailReceive` et `MedicalDocumentProcess` émis par une tâche de fond sont des actes
   système. Le rejeu d'une action de la personne et l'archivage de son propre envoi restent à son nom.
5. **Objet de la trace.** La consultation d'une fiche (`PatientRecordViewed`) porte le patient (INS et nom). La
   recherche de patients échappe ses jokers (`%`, `_`, `\`), exige 2 caractères au moins, plafonne ses résultats et
   est tracée (critères réduits à leur nature, jamais en clair dans les journaux d'exploitation). Même échappement pour
   la recherche de contacts.
6. **Lecture et rétention du journal.** Fenêtre bornée à 92 jours, `DateTo` fourni ou non ; le filtre `Search` n'est
   journalisé que par sa longueur ; une rétention `HealthDataAccess` inférieure à 3 653 jours est refusée (repli sur
   3 653, erreur journalisée).

### Hors périmètre (décisions humaines du 2026-11-13)

- **Historique de recherche et conversations IA** : ils restent rangés **par boîte**, partagés entre les personnes de
  la boîte. Décision de l'humain, en connaissance du constat de l'audit (un délégataire lit et efface ceux du
  titulaire).
- **Lecture du contenu d'un message** : elle reste tracée au passage à « lu » (`MailRead`), pas à chaque ouverture.
  Décision de l'humain, en connaissance du constat (un délégataire qui ouvre un message déjà lu ne laisse pas de
  trace).
- L'exemption du titulaire, hors ligne et en ligne, décidée par task-403.

## Definition of Done

- [ ] Tests unitaires : clé du registre de fond (boîte, personne) ; règle de quarantaine (dichotomie d'un lot,
      classes SQL) ; nettoyage du NUL ; acte système des traces d'ingestion ; échappement des jokers ; bornes de la
      lecture du journal ; plancher de rétention.
- [ ] **Deux personnes sur la même boîte** (règle 14), test d'intégration de bout en bout : A (délégataire) puis B
      (titulaire) lancent la synchro ; deux connexions de fond distinctes sont ouvertes, chacune authentifiée avec le
      jeton de sa personne ; la délégation de A est révoquée, sa connexion est fermée et celle de B continue ; A coupe
      ses notifications « nouveau message », B reçoit toujours les siennes ; les traces portent chacune leur auteur
      réel, l'ingestion est en acte système. Vu rouge.
- [ ] **Test d'intégration du journal** : un lot de dix traces dont une porte un NUL ; neuf sont relues par
      `GET audit`, la dixième est en quarantaine (compteur). Une erreur de classe 42 simulée est rejouée sans perte.
      Vu rouge.
- [ ] **Test d'intégration de l'objet** : `GET patients/{id}` produit `PatientRecordViewed` portant l'INS et le nom du
      patient, relus par `GET audit`. Vu rouge.
- [ ] **Test d'intégration de la recherche** : `GET patients/search?lastName=%` est traité littéralement (aucune fiche
      dont le nom ne contient pas `%`) ; une recherche d'un caractère rend 400 ; le nombre de résultats est plafonné ;
      la recherche produit une trace. Vu rouge.
- [ ] **Test d'intégration de la lecture du journal** : `GET audit?DateFrom=2016-01-01` sans `DateTo` couvre au plus
      92 jours. Test de configuration : `HealthDataAccessDays = 365` retombe à 3 653, avec une erreur journalisée.
- [ ] **Test du repli** : une lecture de réglages sans personne est refusée ; aucune écriture n'atteint l'identité
      d'expéditeur de la boîte.
- [ ] Prévention (règle d'or) : `conventions/csharp.md` — « toute clé de pool, de cache ou de plafond d'une ressource
      ouverte par une personne contient la personne » ; « une tâche de fond trace en acte système » ; « l'échec d'un
      lot ne s'impute jamais à toutes ses traces ».
- [ ] Aucune donnée de santé dans les journaux d'exploitation (le critère de recherche n'y figure pas).
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`. Parcours e2e existants rejoués verts par `/e2e`.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et weda2 (`cd Client/Angular/front && npm start`).
2. Deux comptes rattachés à la même boîte de formation : le titulaire et un délégataire. Lancer la synchro avec le
   délégataire, puis avec le titulaire ; dans Seq, deux connexions de fond distinctes.
3. Retirer la délégation : la connexion de fond du délégataire se ferme (Seq), la synchro du titulaire continue.
4. Délégataire : couper les notifications « nouveau message ». Injecter un message : le titulaire est notifié.
5. Journal d'audit (web) : l'ingestion du message apparaît en acte système ; ouvrir une fiche patient produit une
   ligne qui nomme le patient.
6. Rechercher un patient avec `%` : aucun résultat inattendu ; la recherche apparaît au journal.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — socle de traçabilité et de boîte partagée (règle 14)
- **Vague Ségur** : hors Ségur — conformité PGSSI-S
- **Exigences DSR honorées** : non applicable — exigences PGSSI-S (imputabilité, intégrité et exhaustivité des traces,
  durée de conservation)
- **INS** : portée par la trace de consultation d'une fiche, comme pour le rattachement aujourd'hui ; jamais dans les
  journaux d'exploitation ; la recherche par traits ne rend plus la base entière
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel ; chaque connexion de fond porte le jeton de sa
  personne
- **Habilitations** : verdict de l'opérateur par personne (règle 14) ; fermeture des connexions de la personne révoquée
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : ingestion en acte système ; consultation de fiche avec patient ; recherche de patients tracée ;
  aucune trace perdue (quarantaine) ; `HealthDataAccess`, 3 653 jours garantis
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base de la boîte et journal commun
- **AIPD / impact RGPD** : inchangée — renforcement de la traçabilité existante

## Branches

> **Pré-flight** : bascule de `api-mail` feat/hpf-task-474-entrees-bornees-erreurs-propres (task-474 en done-) → develop @6c69f5c6.

- `api-mail` (pushed) : feat/hpf-task-472-regle-14-chaque-personne-son-acces — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-472-regle-14-chaque-personne-son-acces

## Develop log

**Repo** : `api-mail` seul (`feat/hpf-task-472-regle-14-chaque-personne-son-acces`). Aucun contrat dtos-mss modifié.
`contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular).

Serena : non utilisé, repli git grep.

### Ce qui a été fait

- **Journal sans perte** : le drain trie l'échec d'un lot par classe SQL. Les classes 22 et 23 (contenu) sont cherchées
  par dichotomie, et seule la trace fautive part dans la table `audit_quarantine` (migration TenantDb
  `20261216095000_AddAuditQuarantine`, compteur `mss_audit_traces_quarantined_total`). Les classes 42, le réseau et les
  délais sont passagers : le lot repart au tampon, sans plafond qui le jette (`MaxPersistAttempts` retiré). Une trace
  n'est perdue que si le tampon échoue aussi (`Critical`). Les NUL sont retirés de tous les champs texte.
- **Objet de la trace** : `[Audited]` porte l'INS et le nom du patient (fiche rendue, `patientId` de la route ou du
  corps). Le dossier de la route n'est plus décodé deux fois (`FolderFromRoute`).
- **Ingestion** : réception et traitement des documents tracés en acte système.
- **Recherche de patients et de contacts** : jokers échappés, 2 caractères au moins, 50 résultats au plus, trace
  `MailSearch` (« PATIENT SEARCH by {critères} », nombre de résultats, jamais les lettres tapées).
- **Lecture du journal** : fenêtre de 92 jours même sans `DateTo`, critère `Search` journalisé par sa seule longueur.
  Rétention `HealthDataAccess` : plancher de 3 653 jours, erreur journalisée en dessous.
- **Réglages et signatures** : `GetCurrentPersonIdAsync`, sans repli sur la boîte (403 sans personne).
- **Connexions de fond par personne** : registre indexé par (adresse, personne). Une suspension, une révocation ou une
  déconnexion ferment les connexions de la personne seule, sur toutes les instances (commande
  `CloseBackgroundConnections`). L'arrêt de synchro ne vide plus le contexte d'une autre personne.
- **Plafond de sessions** : compté par (adresse, personne).
- **Notifications** : préférences appliquées à la livraison, par abonné (`NotificationPreferencesFilter`), plus à la
  diffusion.

### Preuves rouges (règle 1b)
#### Unitaires
- AuditQuarantineTests (8) : rouges avant implémentation (8/8 FAIL), verts après.
- AuditedFolderTests : rouge avec Uri.UnescapeDataString (3 FAIL : INBOX%00, %252F, NUL), vert avec FolderFromRoute.
- Ingestion acte système : EmailBuildingServiceTests.BuildMailDtoAsync_WithMedicalDocuments… + BackgroundEnrichmentProcessorTests.PersistEnrichedBatchAsync_TracesTheReceptionLikeTheForeground rouges (2 FAIL) avant `t.IsSystemAct = true`.
- AuditRetentionPolicyTests plancher (3 FAIL) et AuditControllerTests fenêtre + SearchLength (2 FAIL) rouges avant correctif.
- Registre de fond : mutation clé sans personne → 3 FAIL (TwoPersons… ×2, CloseAsync_ClosesTheConnectionOfThatPersonOnly), restauré.
- BackgroundSyncManager : mutation (Reset() réinjecté dans StopLocallyAsync + fermeture retirée de StopSyncStartedByAsync) → 3 FAIL (Cleanup/RemoteCleanup NeverEmptiesTheContext…, StopSyncStartedByAsync_ClosesTheBackgroundConnections…), restauré.
- Plafond de sessions : SessionCapPerMailboxTests (2 nouveaux) rouges avant le filtre par personne (2 FAIL), verts après.
#### Intégration (mutation : défaut réinjecté, test rouge, code restauré)
- escape (motif non échappé) → SearchingPatients_… rouge : Assert.Single, 50 fiches rendues
- patient (trace sans patient) → ViewingAPatientRecord_… rouge : Strings differ (INS/nom absents)
- window (DateTo sans défaut) → ReadingTheJournal_WithoutDateTo_… rouge : trace hors fenêtre lue
- split (pas de dichotomie) → ABatchOfTenTraces_… rouge : Values differ
- person (GetCurrentPersonIdAsync sans garde) → WithoutAPerson_… rouge : No exception was thrown
- class42 traité en poison → AClass42Failure_… rouge : Values differ
- prefs (avis livré sans filtre par abonné) → TwoPeopleOnOneMailbox_… rouge : Sub-string found (le titulaire reçoit l'avis coupé)
- registry (clé sans la personne) → TwoPeopleOnOneMailbox_EachHasItsOwnConnection_… (TLS réel) rouge

#### Harnais mis à jour (le refus sans personne, voulu par la DoD)
Les harnais d'intégration et les tests d'infrastructure n'avaient pas de personne (`AuthenticationSubject` vide), contrairement à toute requête
authentifiée en production : envois (signature par défaut), signatures et réglages rendaient 403. Ils portent
désormais un `sub` (`UseCaseFixture`, `ImapServicesFixture`, `RequestScopeIdentity.Fill`, signatures, réglages,
provisionnement). `PatientUseCaseTests` liste les fiches par le dépôt, puisque le service refuse une recherche vide ou
d'un caractère, et vérifie ce refus.

### Passe qualité §Q (`/simplify`, 4 relecteurs)
Appliqué (`refactor(audit): simplify pass`) :
- propriété morte `LocalSyncRuntime.UserContextInfo` retirée ;
- double nettoyage du NUL dans le puits retiré (`ToRecord` le fait déjà) ;
- `SqlStateOf` typé sur `DbException` au lieu de la réflexion, doublures de test ajustées ;
- `NotificationPreferencesFilter.IsGoverned`, règle unique ;
- préférences lues une fois par réveil du flux SSE, pas une fois par avis ;
- `PropertyInfo` de `PatientId` mis en cache par type ;
- conditions répétées simplifiées (`ApplyTraitCoarseFilter`, `AdvancedSearchAsync`).

Écarté :
- un seul `try` autour du drain : il re-tamponnerait des traces déjà écrites ;
- le NUL nettoyé dans le puits plutôt que dans `ToRecord` : réécrit toute la liaison des colonnes ;
- les gardes S4457 laissées en enveloppe + cœur, conformément à la convention ;
- le cache des réglages par défaut dans `UserSettingsRepository` : comportement antérieur, hors diff.

Pistes pour plus tard (changent le comportement, à décider) :
- marquer une fois le contexte de la synchro de fond comme acte système, au lieu de chaque site ;
- rendre la résolution du patient de `[Audited]` déclarative (opt-in par action), au lieu de la déduire.

### Contrôle mécanique §Q 2b
19 « … ; » dans des commentaires (S125) et 2 gardes S4457 (`CloseAsync`, `CloseBackgroundConnectionsOfAsync`) attrapés
avant le commit, corrigés, compteurs incrémentés dans `conventions/csharp.md`.

### Arbitrages
- **Trace de la recherche de patients** : le contrat `AuditActionType` (dtos-mss) n'a pas d'acte « recherche de
  patients ». `MailSearch` est réutilisé, `ServerRequest` = « PATIENT SEARCH by {critères} ». Pas de changement de
  contrat (pas de branche dtos-mss, pas de publication NuGet).
- **« Deux personnes sur la même boîte »** : prouvé par plusieurs tests d'intégration sur la vraie pile, un par
  maillon, plutôt qu'un seul scénario de bout en bout (une vraie synchro IMAP avec deux jetons PSC n'a pas de harnais) :
  connexions distinctes par jeton et fermeture de la seule personne révoquée (TLS réel, `BackgroundImapConnectionPerPersonTlsIntegrationTests`) ;
  arrêt de la synchro de la seule personne refusée par le verrou réel (`MailboxAccessLockIntegrationTests`) ;
  préférences par flux (`TwoPeopleOnOneMailbox_EachStreamFollowsThePreferencesOfItsOwnPerson`) ; auteur réel et acte
  système (tests d'imputation existants et unitaires d'ingestion).
- **Préférences absentes** : une personne qui n'a jamais enregistré de préférences de notification ne reçoit pas les
  avis « nouveau message », comme avant (`prefs=null`, comportement inchangé de `NewMailNotifier`).
- ⚠️ **À trancher au merge (HAG) — onglet Patients de client-mobile** : `patient-search.component.ts` envoie toute
  saisie non vide, une lettre comprise. La recherche d'un caractère rend désormais 400 (DoD). Son `catchError` est sur
  le flux extérieur, après `switchMap` : un seul 400 termine la recherche jusqu'au rechargement de l'écran.
  `client-mobile` n'est pas dans les `**Repos**` de la task, et `contract_impact.py` ne le voit pas (aucun champ
  retiré). Adaptation proposée, dans une task mobile à merger avec celle-ci : 2 caractères au moins avant l'appel, et
  `catchError` dans le `switchMap`. weda2 (`MIN_SEARCH_LENGTH = 2`) et la boîte de dialogue de rattachement mobile
  appliquent déjà le minimum.

### Validation
- Build `HealthPlatform.Api.Mail.sln` : 0 erreur (mesuré).
- Suite complète (mesurée) : domain 388, application 4 657 (1 ignoré), api 1 462, integration 1 533 (18 ignorés), 0 échec.
  infrastructure : 22 tests de réglages et signatures sans personne, corrigés (personne posée), puis 757/757 (mesuré).
- Commits : `b94d7c35` (feat), `3bee1e78` (passe qualité), `1778c7f7` (tests d'infrastructure).
- Reprise 1 : `2c6f682d` ; build 0 erreur, suite complète mesurée : domain 388, infrastructure 757, api 1 462, application 4 658 (1 ignoré), integration 1 539 (18 ignorés), 0 échec.

### Reprise 1 après /review --code (passage 1)
Serena : utilisé (appelants de `ForwardNotificationsAsync`, `LogoutCleanupAsync`, `CloseOnRelease`).
- **B1** : le filtre par abonné est sorti dans `SseSubscriberPreferences` (`src/Api/Helpers`), partagé par
  `NotificationsController` et `MailEventsController` (préférences lues une fois par flux). Preuve :
  `TwoPeopleOnOneMailbox_EachStreamFollowsThePreferencesOfItsOwnPerson` devient une théorie sur les deux flux. Le cas
  `events/stream` est **vu rouge** avant le correctif (le flux de la personne qui coupe le son reçoit `PlaySound`),
  puis vert.
- **B2** : `LogoutCleanupAsync` appelle `StopSyncStartedByAsync(email, sub)`, qui arrête la synchro lancée par la
  personne et ferme ses seules connexions, même si le titulaire reste connecté. Preuve :
  `MailboxAccessLockIntegrationTests.ADelegateWhoLogsOut_WhileTheHolderStaysConnected_…` **vu rouge** avant le
  correctif (la synchro n'est pas arrêtée : délai dépassé), puis vert. Test unitaire `SyncControllerTests` mis à jour.
- **B3** :
  - chaîne assemblée de révocation et de déconnexion. `MailboxAccessLockIntegrationTests` monte maintenant le vrai
    `BackgroundSyncManager`, le vrai registre, la vraie file et le vrai Redis d'état de synchro, avec deux connexions
    préchargées (titulaire, délégataire).
    - `ADelegateRefusedByTheOperator_HasItsSyncStopped_AndOnlyItsBackgroundConnectionClosed` vu rouge par mutation
      (fermeture retirée de `StopSyncStartedByAsync` ; mauvais `sub` à la porte) ;
  - ingestion en acte système : `BackgroundSyncIngestionTests` affirme `IsSystemAct` sur les deux traces. Vu rouge
    par mutation (retrait dans `EnrichedMailPersistence`, puis dans `EmailBuildingService`) ;
  - `GET contact/search?q=%25%25` : `SearchingContacts_TakesWildcardsLiterally`, vu rouge par mutation (échappement
    retiré : 3 contacts au lieu d'1) ;
  - `POST patients/search/advanced` : `AdvancedPatientSearch_TakesWildcardsLiterally_RefusesOneCharacter_IsCapped_AndIsTraced`.
    Vu rouge par mutation : échappement retiré (50 fiches), minimum retiré (200 au lieu de 400) ;
  - `ApplyTraitCoarseFilter` : `MatchingByTraits_TakesWildcardsLiterally_SoTheRightRecordIsNotCrowdedOut` (220 fiches de
    remplissage puis `%%`). Vu rouge par mutation : l'échappement retiré, la fiche `%%` est évincée du préfiltre
    (collection vide).
- **Course `CloseOnRelease`** : la passe de maintenance honore le drapeau avant de rendre le verrou (helper
  `CloseIfRequested`, partagé avec la libération du bail). Le test unitaire
  `CloseAsync_DuringAMaintenancePass_ClosesTheConnectionWhenThePassReleasesIt` est vu rouge avant le correctif, puis
  vert.
- Convention renforcée : `cle-de-ressource-par-personne` (Occurrences 4 : filtre dans chaque relais, fermeture
  différée honorée par tout détenteur du verrou).

### Reprise 2 après /review --code (passage 2)
- **R1** : `/sync/logout` passe par `IBackgroundSyncManager.StopSyncOnLogoutAsync`. Il n'arrête la synchro de la
  personne et ne ferme ses connexions que si elle ne garde aucune autre session sur la boîte
  (`IMailClientSessionManager.HasActiveSessionsOf`, par `OwnerSubject`, évalué après la fermeture locale de la session
  quittée). Limite d'instance identique à `HasActiveSessionsForEmail`.
  - Preuve d'intégration :
    `MailboxAccessLockIntegrationTests.ADelegateWhoLeavesOneSession_WhileKeepingAnotherOnTheMailbox_KeepsItsSyncAndItsConnection`,
    **vu rouge** sur `2c6f682d` (synchro arrêtée), puis vert ;
  - le harnais monte maintenant le **vrai** `MailClientSessionManager`, avec des sessions de premier plan ouvertes
    comme une requête. Le test du passage 1 (titulaire resté connecté) ne simule donc plus le décideur ;
  - tests unitaires : `StopSyncOnLogoutAsync_*` (deux branches et la garde),
    `SessionCapPerMailboxTests.HasActiveSessionsOf_CountsOnlyTheSessionsOfThatPersonOnThatMailbox`.
- **S1** : `StopSyncStartedByAsync` arrête d'abord la synchro, puis ferme les connexions. Test
  `StopSyncStartedByAsync_StopsTheWorkerBeforeClosingTheConnections` (`Received.InOrder`), **vu rouge** avant le
  correctif, puis vert.
- **S2** : `CloseEntryAsync` pose `CloseOnRelease` avant de tenter le verrou, et le retire s'il l'obtient. Ce correctif
  n'a pas de test rouge déterministe : la fenêtre se situe entre deux instructions, sans point d'injection.
  `CloseAsync_OnALeasedConnection_…` et `CloseAsync_DuringAMaintenancePass_…` restent verts.
- `SessionLockAcquisitionSurfaceTests.TheSessionManagerSurfaceIsPinned` : `HasActiveSessionsOf` est ajouté à la
  surface épinglée, avec sa justification (lecture de l'index des sessions, sans verrou).
- Validation : `3427f698`. Build 0 erreur. Suite complète mesurée : domain 388, infrastructure 757, api 1 462,
  integration 1 540 (18 ignorés), application 4 663 (1 ignoré ; le seul échec était le test épinglé, rejoué vert
  après la mise à jour), 0 échec.

### Reprise 3 après la recette du 2026-12-16 (passage 4 : synchronisation avec develop)
- **S1** : `git merge origin/develop` (`e2fad5d2`, task-471 #408 et task-535 #410), jamais de rebase (règle 4). Commit
  de fusion `47ea20c7`. Cinq conflits résolus en gardant les règles des deux tasks :
  - `NotificationsController` : préférences appliquées par abonné (`SseSubscriberPreferences`, task-472), avec le
    journal pseudonymisé (`MailboxPseudonym.Of`) et `SseHelper.TokenExpiryWatchAsync` (task-471, fusion automatique) ;
  - `BackgroundSyncManager` : l'arrêt ne réinitialise toujours pas le contexte du travail (task-472). Le paramètre
    `resetUserContext` existait déjà avant task-471, qui n'en a changé que le journal. Journaux pseudonymisés,
    y compris trois lignes ajoutées par task-472 qui portaient encore l'adresse en clair ;
  - `NewMailNotifier` : les préférences restent dans `SseSubscriberPreferences` (task-472), et les journaux sont
    pseudonymisés (task-471) ;
  - `BackgroundImapConnectionRegistry` : clé (boîte, personne) et fermeture (task-472). Ses quatre journaux
    `{Email}` passent en `{Mailbox}` / `MailboxPseudonym.Of` ;
  - `MailboxAccessLockIntegrationTests` : la vraie synchro de fond (task-472) et l'horloge injectable
    (`clock ?? TimeProvider.System`, task-471). Les tests des deux tasks sont présents et verts ;
  - `ContactRepository` : `using` en double (fusion automatique), retiré.
- **Clés par personne, relues** : la clé de session de task-471 (`ClientSessionKey.ForPerson`,
  `ProxySessionPoolKey.Derive`), la clé `(boîte, personne)` des connexions de fond et `OwnerSubject` de task-472
  lisent toutes `ReadAuthenticationSubject` (le `sub` du jeton) dans `UserContextEnricherMiddleware`. Elles désignent
  la même personne.
- **Aucun comportement nouveau** : rien à prouver rouge. La preuve de la reprise, c'est la suite complète verte sur
  la fusion, avec les tests nommés par la revue :
  - task-471 : `AStream_IsClosedWhenItsTokenExpires`, `AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires`,
    `ATokenWithAnEmptySid_IsServed_NotA500` ;
  - gardes de balayage : `NoLogStatementWritesASessionOrLockKeyInClear`,
    `NoExceptionMessageCarriesASessionOrLockKeyInClear`, `SensitiveLogTemplateScanTests` ;
  - les tests de task-472 (deux personnes, révocation, déconnexion du délégataire).
- **Piège d'outillage** : lancée avant le `git add` des fichiers résolus,
  `ControllerOperationScopeScanTests.OperationScopeNamesAreUnique` échoue. `git ls-files` liste trois fois un
  fichier encore en conflit (étages 1/2/3), et le balayage voit donc trois fois `Notifications.Stream`. Verte
  après l'indexation. Ce piège est noté dans la mémoire de session : faire `git add` avant de lancer les
  balayages.
- Validation : build 0 erreur. Suite complète : domain 389, infrastructure 757, application 4 680 (1 ignoré),
  integration 1 560 (18 ignorés, 25 min 56 s), api 1 500 (rejouée après l'indexation), 0 échec.

## Sonar log

Mode A (chaîné), serveur 26.12, période de nouveau code `PREVIOUS_VERSION`. Deux analyses complètes : build Release
et 5 passes de couverture OpenCover, toutes vertes (8 817 tests).
- Phase 1 (nouveau code) : ✓ Quality Gate OK, `new_coverage` = 97,2 %.
  - 1re analyse : Quality Gate ERROR. Deux violations nouvelles, et une couverture du nouveau code de 94,0 %, sous la
    cible de 95 %.
  - Corrigés : S6966 (`await WaitAsync(0, ct)` dans `CloseEntryAsync`) et CA1859 (`OpenSessionAsync` rend
    `Task<IImapClientWrapper>`). Commit `fix(sonar/new)`.
  - 7 tests ajoutés (`test(sonar/new)`) :
    - `SseSubscriberPreferencesTests` ×3 : sans dépôt, lecture en échec (une seule lecture), avis coupé ;
    - `AuditedPatientTests` ×3 : patient porté, sans service, lecture en échec ;
    - `CloseBackgroundConnectionsOfAsync_WhenTheBroadcastFails_StillClosesHere`.
  - Security hotspots du nouveau code : 0.
- Phase 2 (dette existante) : non jouée. Elle est facultative et best-effort, et la sortir du chemin critique de la
  task évite une troisième analyse complète (≈ 30 min). La dette existante est inchangée.
- Build / tests : ✓ verts. Marqueur vert `api-mail fc8e4941 (sonar)`.
- Conventions : CA1859 (21), S6966 (3, variante `SemaphoreSlim.Wait(0)`).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK (avant l'analyse de cette branche) ; ERROR à la 1re analyse (2 violations) | OK | → |
| New coverage | 98,2 % (analyse précédente) ; 94,0 % à la 1re analyse | 97,2 % | +3,2 pt sur la branche |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,4 % | 0 |
| Duplication | 0,3 % | 0,2 % | −0,1 pt |
| Reliability / Security / Maintainability | C / D / A | C / D / A | → |

### Analyse après la reprise 3 (synchronisation avec develop, `47ea20c7`)

Troisième analyse complète, sur le commit de fusion : build Release et 5 passes de couverture OpenCover, toutes vertes
(8 886 tests, 19 ignorés). ✓ Quality Gate OK.

| Métrique | Avant la reprise 3 (`fc8e4941`) | Après la reprise 3 (`47ea20c7`) | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,2 % | 96,7 % | −0,5 pt (dans la cible de 95 %) |
| New violations / bugs / vulnérabilités / hotspots | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 |
| Bugs / Vulnerabilities / Code smells | 11 / 4 / 9 | 11 / 4 / 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C / D / A | C / D / A | → |

Aucune correction nécessaire, et la phase 2 n'a pas été jouée. Marqueur vert : `api-mail 47ea20c7 (sonar)`.

## Lint log
- `/lint-angular` : skipped — client-angular non touché (ni dans `**Repos**`, ni branche de task).
- `/lint-mobile` : skipped — client-mobile non touché (ni dans `**Repos**`, ni branche de task).

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/412 — label `awaiting-human-merge`
  (cible `develop`).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer` (Opus 5.5), plage `origin/develop...1778c7f7`. Serena : utilisé (22 recherches).
`contract_impact.py check` : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.

#### À corriger par la reprise
- **B1 — préférences non appliquées sur `GET /api/v1/mail/events/stream`** (`MailEventsController.ForwardNotificationsAsync`) :
  le filtre par abonné n'est que dans `NotificationsController`. Avant la task, `NewMailNotifier` filtrait à la
  diffusion, donc ce flux (client-blazor) reçoit désormais tous les avis, sans `PlaySound` ni `ShowDesktop`. Sortir le
  filtre par abonné dans un composant partagé par les deux contrôleurs, test d'intégration sur `events/stream`, vu rouge.
- **B2 — déconnexion** (`SyncController.LogoutCleanupAsync`) : `CleanupUserAsync` ne s'arrête que si la boîte n'a plus
  de session. Si le titulaire reste connecté, la synchro lancée par la délégataire continue avec son jeton et rouvre sa
  connexion au cycle suivant. Appeler `StopSyncStartedByAsync(email, sub)` à la déconnexion, prouvé par intégration.
- **B3 — règle 1b, comportements sans test d'intégration** :
  - révocation et déconnexion : chaîne assemblée (vrai `BackgroundSyncManager` + vrai registre, deux connexions
    préchargées), seule la connexion de la personne refusée ou déconnectée est fermée ;
  - ingestion en acte système : affirmer `IsSystemAct` dans `BackgroundSyncIngestionTests` (identité de synchro avec
    une personne), vu rouge ;
  - `GET /api/v1/contact/search` : jokers pris littéralement ;
  - `POST /api/v1/patients/search/advanced` : jokers, minimum 2, plafond 50, trace (y compris `ApplyTraitCoarseFilter`).
- **Même passe (suggestion du relecteur, défaut réel)** : `BackgroundImapConnectionRegistry.CloseAsync` pendant la
  passe de maintenance pose `CloseOnRelease`, que la maintenance ne lit jamais (elle relâche par `UsageLock.Release()`).
  La connexion d'une personne révoquée resterait vivante jusqu'au délai d'inactivité. Lire le drapeau en fin de
  maintenance, test unitaire vu rouge.

#### Arbitrage humain
- `POST search/advanced` sans critère rend encore 50 fiches complètes (liste voulue par weda2 et Blazor ?). La trace
  nommera le cas (`none`). Recommandation : la garder, tracée, tant que les clients s'en servent.
- Le minimum de 2 caractères casse l'onglet Patients de client-mobile (voir le Develop log). Recommandation : task
  mobile à merger avec celle-ci.
- La synchro reste une par boîte : le scénario de la DoD « A puis B lancent la synchro, deux connexions » ne se produit
  pas tel quel (le démarrage de B est ignoré tant que celle de A tourne). Le registre par personne reste nécessaire pour
  la reprise de la synchro par une autre personne.

### Passage 2 (revue anticipée, après reprise 1) — CHANGES REQUESTED

Relecteur : `reviewer` (Opus 5.5), diff de la reprise `1778c7f7..2c6f682d` lu en premier. Serena : utilisé (4 recherches).
`contract_impact.py check` : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.

| Comportement | Test | Preuve rouge |
|---|---|---|
| B1 préférences par abonné sur `events/stream` | `TwoPeopleOnOneMailbox_EachStreamFollowsThePreferencesOfItsOwnPerson` (théorie, deux flux) | vu rouge avant correctif |
| B2 déconnexion de la délégataire, titulaire connecté | `ADelegateWhoLogsOut_WhileTheHolderStaysConnected_…` | vu rouge |
| B3 révocation | `ADelegateRefusedByTheOperator_…` | mutation |
| B3 ingestion acte système | `BackgroundSyncIngestionTests.ASyncedMailWithAnArchive_…` | mutation (deux sites) |
| B3 contacts, recherche avancée, traits | `SearchingContacts_…`, `AdvancedPatientSearch_…`, `MatchingByTraits_…` | mutations |
| Course `CloseOnRelease` | `CloseAsync_DuringAMaintenancePass_…` (unitaire) | vu rouge |

B1, B3 et la course : corrigés. B2 : corrigé, mais son correctif introduit R1 (nouveau bloquant, pas une récidive).

#### À corriger par la reprise
- **R1 — `POST /sync/logout` arrête la synchro de la personne alors qu'elle garde une autre session sur la boîte**
  (`SyncController.LogoutCleanupAsync`) : weda2 et le mobile appellent `/sync/logout` aussi à la bascule de boîte. Un
  médecin avec A ouverte dans deux sessions qui bascule l'une vers B perd la synchro de A, qui ne repart pas seule.
  N'appeler `StopSyncStartedByAsync` que si la personne n'a plus de session sur l'adresse (`OwnerSubject` des sessions,
  évalué après la fermeture locale). Test d'intégration : deux sessions de la même personne, l'une se déconnecte, la
  synchro continue ; vu rouge sur `2c6f682d`.
- **Même passe (défauts réels, suggestions du relecteur)** :
  - S1 : `StopSyncStartedByAsync` ferme les connexions avant d'annuler la synchro ; un cycle entre les deux rouvre
    une connexion avec le jeton révoqué. Annuler d'abord, fermer ensuite.
  - S2 : `CloseEntryAsync` pose `CloseOnRelease` après l'échec de `Wait(0)` ; le détenteur peut rendre le verrou entre
    les deux sans lire le drapeau. Poser le drapeau, puis retenter `Wait(0)`.

#### Arbitrage humain
- Inchangés depuis le passage 1 (recherche avancée sans critère, onglet Patients de client-mobile, synchro unique par
  boîte).

### Passage 3 (revue anticipée, après reprise 2) — APPROVED

**approved at** : api-mail `3427f698`.
Relecteur : `reviewer` (Opus 5.5), diff de la reprise `2c6f682d..3427f698` lu en premier. Serena : utilisé (3 recherches),
complété par `git grep` (`OwnerSubject`, `SyncCommandKind`, `RegisterImapSessionGauges`).
`contract_impact.py check` : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.

| Constat | Test | Preuve rouge |
|---|---|---|
| R1 : une autre session de la personne garde sa synchro | intégration `ADelegateWhoLeavesOneSession_WhileKeepingAnotherOnTheMailbox_…` (vrai gestionnaire de sessions) | vu rouge sur `2c6f682d` |
| R1 (inverse) : dernière session, synchro arrêtée | intégration `ADelegateWhoLogsOut_WhileTheHolderStaysConnected_…` (vraie session du titulaire) | vu rouge au passage 2 |
| S1 : arrêt avant fermeture | unitaire `StopSyncStartedByAsync_StopsTheWorkerBeforeClosingTheConnections` | vu rouge |
| S2 : drapeau avant le verrou | aucun test déterministe ; filet de la passe de maintenance | — |

Pas de récidive. Aucun bloquant.

#### Suggestions (non bloquantes)
- S-a : une fenêtre résiduelle peut laisser `CloseOnRelease` posé. Elle est bornée par la passe de maintenance
  (≤ 60 s) ; au pire, une reconnexion.
- S-b : le `MailClientSessionManager` du harnais `MailboxAccessLockIntegrationTests` n'est pas libéré. Fuite de test,
  sans effet sur le résultat.
- S-c : `HasActiveSessionsOf` ne voit que l'instance qui répond, comme `HasActiveSessionsForEmail`. Limite à noter pour
  un déploiement à plusieurs instances.

#### Arbitrage humain
- Inchangés : recherche avancée sans critère, onglet Patients de client-mobile (minimum de 2 caractères), synchro
  unique par boîte.

### Validation finale — APPROVED

- Build + tests : vert de /sonar réutilisé (`fc8e4941`, `green.py check`) ; `origin/develop` n'a pas avancé.
- Relecteur : `reviewer` (Opus 5.5), diff postérieur à l'approbation `3427f698..fc8e4941` (corrections /sonar). Aucun
  bloquant. Serena : non utilisé (un seul symbole de production modifié), repli `git grep` (2 recherches).
- Règle 1b : table du passage 3 inchangée ; le diff ne change aucun comportement atteignable par un endpoint.
- E2E : `**E2E : vert**` (socle, deux voies, parité verte).
- Suggestion : `CloseBackgroundConnectionsOfAsync_WhenTheBroadcastFails_StillClosesHere` pourrait affirmer l'ordre
  (fermeture locale avant diffusion) par `Received.InOrder`.

### Passage 4 (synchronisation avec develop, constatée par la recette du 2026-12-16) — CHANGES REQUESTED

`/recette task-472` a refusé le montage (code 4) : la branche api-mail ne fusionne pas avec `origin/develop`, qui a
reçu task-471 (`10365112`, PR #408) et task-535 (`e2fad5d2`, PR #410) depuis la validation finale. Constat fait par
`git merge-tree` sur `origin/develop` et la branche, sans rien modifier. Aucun défaut du code de la task n'est en
cause : la recette n'a pas eu lieu. Décision humaine du 2026-12-16 : préparer une reprise de synchronisation.

#### À corriger par la reprise

- **S1 — synchroniser avec `origin/develop`** (merge, jamais rebase : règle 4) et résoudre les 5 conflits **en gardant
  les règles des deux tasks**. Ce que task-471 a posé dans chaque fichier, et qui doit survivre :
  - `src/Api/Controllers/V1/NotificationsController.cs` : fermeture du flux à l'échéance du jeton
    (`SseHelper.TokenExpiryWatchAsync`), revérification qui échoue fermée, `MailboxPseudonym.Of` dans les journaux ;
  - `src/Application/Services/Implementation/BackgroundSyncManager.cs` : `MailboxPseudonym.Of` / `OfKey` dans les
    journaux (clé de session ou de verrou jamais en clair) ;
  - `src/Application/Services/Implementation/NewMailNotifier.cs` et
    `src/Application/Session/BackgroundImapConnectionRegistry.cs` : `MailboxPseudonym.Of` dans les journaux ;
  - `tests/mss.mail.integration.tests/Api/MailboxAccessLockIntegrationTests.cs` : les tests de task-471
    (`AStream_IsClosedWhenItsTokenExpires`, `AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires`,
    `ATokenWithAnEmptySid_IsServed_NotA500`, clé `ClientSessionKey.ForPerson`) **et** ceux de task-472 (deux
    personnes, révocation, déconnexion du délégataire) restent tous présents et verts.

  Ensuite : relire les clés « par personne » des deux tasks, qui se croisent (clé de session de task-471, clé
  (boîte, personne) de la connexion de fond de task-472) et doivent désigner la même personne. Vérifier que les gardes
  de balayage de task-471 (`NoLogStatementWritesASessionOrLockKeyInClear`,
  `NoExceptionMessageCarriesASessionOrLockKeyInClear`, `SensitiveLogTemplateScanTests`) passent sur le code ajouté par
  task-472. Build et suite complète `HealthPlatform.Api.Mail.sln` verts ; `/e2e` rejoue le socle.

#### Arbitrage humain

- Aucun nouveau. Restent ceux du passage 3 (recherche avancée sans critère, synchro unique par boîte). L'onglet
  Patients de client-mobile est traité par **task-538**, à merger avec celle-ci (règle 11).

### Passage 5 (revue anticipée, après reprise 3) — APPROVED

Approved at : `api-mail` **47ea20c7**, commit de fusion d'`origin/develop` (`e2fad5d2`) dans `fc8e4941`. Relecteur :
sous-agent `reviewer`, sur la résolution de la fusion (`git show 47ea20c7 --cc`) et sur les fusions automatiques.

- **S1 du passage 4 corrigé.**
  - Règles de task-471 conservées : `TokenExpiryWatchAsync`, revérification fermée, `MailboxPseudonym.Of` / `OfKey`
    dans tous les journaux (y compris ceux ajoutés par task-472) et `ClientSessionKey.ForPerson`.
  - Règles de task-472 conservées : préférences par abonné, arrêt sans réinitialiser le contexte, clé (boîte,
    personne), fermeture à la révocation et à la déconnexion.
- **Abandon de `resetUserContext`.** Le paramètre existait déjà sur la base commune (`6c69f5c6`), et task-471 n'en
  avait changé que le journal. La fusion ne contourne donc aucune logique de task-471.
- **Clés par personne.** `AuthenticationSubject`, `ClientSessionKey.ForPerson` / `ProxySessionPoolKey.Derive`,
  `OwnerSubject`, la clé `EntryKey` du registre et `StartedBy` dérivent du même `sub`
  (`ReadAuthenticationSubject`).
- **Règle 1b.** La fusion n'ajoute aucun comportement atteignable par un endpoint. Les deux comportements combinés
  sont prouvés séparément :
  - préférences par abonné : tests « deux personnes » de task-472 ;
  - fermeture du flux à l'échéance du jeton : `AStream_IsClosedWhenItsTokenExpires` et
    `AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires` (task-471).
- **Consommateurs** (`contract_impact.py check`, code 0) : api-mcp aucun impact ; client-mobile aucun impact ;
  client-angular aucun impact. Les seuls avertissements portent sur une lecture tolérante, sans effet.
- Serena : utilisé (4 recherches : `StopLocallyAsync`, `OwnerSubject`, `BackgroundImapConnectionRegistry.CloseAsync`,
  références), complété par `git grep` et `git show`.

#### Suggestions (non bloquantes)
- ⚠️ Les tests de flux de task-471 tournent désormais sur le harnais à synchro de fond réelle, avec une horloge simulée
  pour deux d'entre eux. Ils sont verts, mais le harnais est plus lourd que leur besoin : en cas d'instabilité,
  regarder d'abord ici (`MailboxAccessLockIntegrationTests.cs:641`).
- Rappel de S-b (passage 3) : le `MailClientSessionManager` du harnais n'est pas libéré.

#### Arbitrage humain
- Aucun nouveau. Restent ceux du passage 3 : recherche avancée sans critère, synchro unique par boîte.

### Validation finale (après reprise 3) — APPROVED

- Build + tests : vert de /sonar réutilisé (`api-mail 47ea20c7`, `green.py check` code 0). Suite complète : 8 886 tests,
  0 échec.
- Diff depuis l'approbation (`47ea20c7`) : vide. `/sonar` n'a rien corrigé, et les deux lint ont sauté (dépôts non
  touchés).
- `origin/develop` : aucun commit nouveau depuis la fusion. PR #412 `MERGEABLE` / `CLEAN`.
- DoD, règle 1b et contrats : inchangés depuis la validation finale précédente (passage 5 et `contract_impact.py`,
  aucun impact).
- E2E : `## E2E log` vert, socle sur les deux clients, porte code 0.
- PR #412 : corps mis à jour, avec en tête « Reprise après la recette humaine du 2026-12-16 ». Label
  `awaiting-human-merge`.

## Retours de recette

### Recette du 2026-12-19 — **ok** (humain, poste)

Commits montés : api-mail `d1bf13cd` (branche de la task fusionnée localement avec `develop`), client-angular
`a5445194` (branche d'intégration, task-552 comprise), client-mobile `6bae283`. Boîte de formation de Virginie
(titulaire), ouverte par Cyril (délégataire, Edge) et Virginie (Chrome).

**Vérifié conforme** (Seq, registre, base de la boîte) :
- Synchro de fond **par personne** : Cyril puis Virginie lancent chacun la synchro sur la même boîte et la même base
  (13:47 et 13:50, `Outcome=Ran`).
- **Fin d'accès** : un refus de l'opérateur au renouvellement du verdict de Cyril (13:54, refus Mailiz passager, hors
  task) suspend son rattachement (`AuthFailing`, audit `MailboxAccessSuspended`). Sa connexion de fond se ferme
  (`ConnectionsClosed=1`), et Virginie continue sans interruption. « Ré-essayer l'authentification » rétablit Cyril
  en délégataire (l'Annuaire ne publie aucune BAL pour lui), audit `MailServerAuthRetry`.
- **Notifications filtrées par abonné** : pour UID 16350 et 16353, Cyril est filtré par ses propres réglages
  (`[Sse] skip (EnableNewMail=false)`). Virginie l'est d'abord par les siens (« urgents seulement »), puis la
  notification lui parvient une fois l'option coupée (UID 16353).

**Écarts notés, non bloquants** :
- Plan de test, étape 2 : les « deux connexions de fond distinctes » ne se voient pas dans Seq. Le log de bail est
  en Debug et ne nomme pas la personne. C'est un point d'observabilité.
- Hors task, pour un `/po` : dans weda2, le toast de nouveau message ne s'affiche que sur le tableau de bord, pas sur
  l'écran messagerie. Le serveur envoie bien l'événement au flux de Virginie, donc la perte est à l'affichage, côté
  weda2.

**Non vérifié par la forge** : le journal d'audit (ingestion en acte système, ouverture de fiche patient) et la
recherche de patient avec `%`. L'humain a prononcé `ok` sans que ces deux étapes soient relues dans Seq.

## Timings

*(généré par `tools/timing/report.sh --task task-472 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 38 s | — | — | — | — |
| /develop | ok | 40 min 35 s | 6 (3 min 28 s) | 7 (1 h 47 min) | — | api-mail 6B/7T, reprise 3 (sync develop) |
| /review-code | ok | 4 min 05 s | — | — | — | passage 5 APPROVED (sync develop) |
| /sonar | ok | 34 min 02 s | 4 (5 min 11 s) | 15 (1 h 28 min) | 6 (3 min 49 s) | 1 itération(s), api-mail 4B/15T, reprise 3 : QG OK, 0 new issue |
| /lint-angular | skipped | 0.3 s | — | — | — | client-angular non touché (reprise 3) |
| /lint-mobile | skipped | 3.4 s | — | — | — | client-mobile non touché (reprise 3) |
| /e2e | ok | 3 min 34 s | — | — | — | e2e ×4 (6 min 20 s), reprise 3 : socle vert, parité verte |
| /review | ok | 34 s | — | — | — | reprise 3 : PR #412 mise à jour |
| /tech-writer | ok | 16 s | — | — | — | — |
| /recette | ok | 37 min 07 s | — | — | — | — |
| **Total cycle** | | **2 h 00 min** | **10 (8 min 39 s)** | **22 (3 h 16 min)** | **6 (3 min 49 s)** | |

## E2E log

Rejoué après la reprise 3 (synchronisation avec develop). Périmètre : socle + 0 scénario créé. Aucun identifiant n'est
ajouté ni monté de version : la task ne change pas le catalogue.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 13 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 10 s |

- Phases (montage commun) :
  - mobile : build 54 s, apphost 36 s, seed 43 s, suite 45 s, parité 0,7 s, démontage 2 s ;
  - angular : backend 136 s, suite 53 s, parité 0,7 s.
- Code joué :
  - api-mail `47ea20c7` (commit de fusion d'`origin/develop`) ;
  - client-mobile `7a61e395` (develop) ;
  - client-angular `ef8de3a6` (feature/nova-mss-weda-integration).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task, inchangé par rapport à origin/develop.
- Porte `gate` : code 0.
- Quarantaines : aucune. Divergences ouvertes : aucune.
- Parcours touchés sans spec e2e modifié : aucun (aucun écran client modifié).
- Démontage : complet (aucun conteneur e2e résiduel).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Merged

- 2026-12-19T14:23Z — `/merge task-472 --i-tested` (humain, après la recette ok du 2026-12-19).
- `api-mail` : PR #412 squash-mergée, commit `5d64506c` sur `develop`. Branche distante supprimée, label
  `awaiting-human-merge` retiré.
- CI `develop` : verte, https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50497967242
- Nuit e2e : nuit du 2026-12-19 verte.
