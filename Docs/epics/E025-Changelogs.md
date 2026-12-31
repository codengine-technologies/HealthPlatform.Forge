# E025 — Audit 2026-11 : sécurité et fiabilité — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E025-audit-2026-11-securite-et-fiabilite.md](E025-audit-2026-11-securite-et-fiabilite.md)
> **Dernière mise à jour** : 2026-12-30

---

## Historique détaillé des changelogs

### v0.15 — task-638 : résultats anormaux sans patient rattaché (api-mail, dtos-mss, client-mobile, client-angular)

- **État** : `archived`. PR ouvertes le 2026-12-30, mergées le 2026-12-31 après une synchronisation avec task-639. Deux reprises, APPROVED au passage 3, validation finale au
  passage 4.
- **PR** : dtos-mss [#88](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/88), api-mail
  [#470](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/470), client-mobile
  [#177](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/177), client-angular
  [!13155](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13155). À merger ensemble, dtos-mss puis api-mail en premier.
- **Diagnostic** : `BiologyRepository` filtrait `PatientId != null` ; cinq critiques non lus de la boîte de test étaient invisibles. Sur weda2,
  « Voir les détails » n'avait pas de gestionnaire de clic.
- **dtos-mss** (683.0.0) : ajouts seuls sur `PatientAbnormalBiologyDto` (`DocumentId`, `IsUnattached`, `DocumentPatientFirstName`,
  `DocumentPatientLastName`, `IsPotentialDuplicate`).
- **api-mail** (`dcbe42e3`) : `ActiveMedicalDocuments.OfAlerts` (une copie ne sort que confirmée ; `Of` inchangé),
  `WithActiveDuplicateSignal`, entrée par message puis par fiche ou par identité écrite complète (`EntryKey`), ordre total avant la coupe à 10.
  Ni INS, ni téléphone, ni adresse sur une entrée sans patient.
- **client-angular** (`31567c2a`) : mentions du bloc, ouverture du vrai message par `/messagerie/mail?folder=…&uid=…`, demande retirée de
  l'adresse dès qu'elle est prise. **client-mobile** (`f8017aa3`) : mêmes mentions.
- **Tests** : api-mail 8 098 unitaires et 1 951 d'intégration (18 ignorés), mobile 2 677, web 3 113, sur le code fusionné avec task-637.
  `UnattachedAbnormalResultsEndToEndTests` vu rouge par mutation. Un échec de connexion au conteneur de messagerie pendant la suite
  découpée en lots parallèles (`TheHprimText_IsServedWithoutItsTechnicalLines`), lot rejoué vert.
- **E2E** : E2E-BIO-012 v1, vu rouge sur les deux clients avec le filtre remis, puis vert. Socle vert, parité verte.
- **Sonar** : Quality Gate OK, new coverage 97,0 %, aucune issue de la task. **Mutation** : 60,0 %, 28 survivants sur lignes modifiées, tests
  d'intégration non joués par l'outil. **Contrats** : aucun impact.
- **Arbitrages ouverts** : A1, copie confirmée quand original et copie sont sans patient (masquée aujourd'hui) ; A2, client-blazor ne compile
  plus depuis task-530.
- **Au merge** : conflit prévu avec task-639 dans `e2e/scenarios.yml` ; la seconde mergée demandera une synchronisation.
- **Conventions apprises** : `csharp.md` (`liste-qui-alerte-montre-l-incertain`), `angular.md` (`entree-par-l-adresse-jamais-jouee`,
  `alerte-qui-disparait-en-s-ouvrant`), `e2e.md` (trou du filet), `aide.md`.

### v0.14 — task-541 : nuit e2e du 17, clé de session du harnais weda2 alignée sur task-471 (client-angular)

- **État** : `done`. PR ouverte le 2026-12-17, en attente du merge humain (HAG). Couloir `forge-1`, aucune reprise.
  Elle porte `**Corrige la nuit**: 2026-12-17`, et `/merge` refuse les autres PR tant que la nuit reste rouge.
- **PR** : client-angular [!12616](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12616), label
  `awaiting-human-merge`. `contract_impact.py` : aucun impact.
- **Diagnostic** : `E2E-SESSION-001`, `002` et `003` rouges sur weda2 seulement (« Expected: 1, Received: 0 »). task-471
  a ajouté la personne à `ProxySessionPoolKey.Derive` ; le harnais weda2 (`poolKeyOf`) recopiait l'ancienne forme et
  cherchait les traces `MailboxSessionOpened` sous une clé que le serveur n'écrit plus. Le `/e2e` de task-471 ne
  jouait pas ces scénarios (hors socle, client-angular non listé).
- **Changement** (harnais seul, aucun code de production) : `poolKeyOf` hache `mss-mail:pool-key:v1:` + personne +
  `\n` + cookie `proxy_session_id`. La personne est le `client-psc-sub` de l'identité installée par `installBypass`.
- **Tests** : sur api-mail `develop` @23b8a5ce, trois rouges avec l'ancien harnais, 4/4 verts avec le nouveau ; diff
  des assertions vide. Les compteurs reviennent aux valeurs attendues : aucune régression produit de task-471.
- **Qualité** : Sonar sauté (api-mail non touché) ; lint 0 erreur ; e2e socle vert sur les deux clients, parité
  verte.
- **Nuit d'essai** : ✅ verte (88 min, porte 0), jouée sur `forge-1` après le passage en `done-` : pendant le cycle,
  la règle 2 de la nuit refuse le couloir qui porte la task (même limite que task-537). Compte rendu
  `metrics/e2e-nuit/essai/2026-12-17-forge-1.md`.
- **Suggestion de la revue** : `E2E-SESSION-003` embarqué n'affirme que des absences et restait vert sous l'ancienne
  clé (convention `precondition-du-negatif`) ; durcissement à confier à une task `/po`.
- **Prévention** : `conventions/e2e.md`, ligne de trou du filet task-471 / task-541 (un harnais qui recopie un calcul
  du serveur y est couplé : chercher ses recopies dans les deux harnais et jouer leurs scénarios).

### v0.13 — task-537 : nuit e2e du 16, INS de fixture à clé juste, puce Bio comptée au serveur (api-mail, client-mobile, client-angular)

- **État** : `done`. PR ouvertes le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-1`, aucune reprise.
  Elle porte `**Corrige la nuit**: 2026-12-16`, et `/merge` refuse les autres PR tant que la nuit reste rouge.
- **PR** :
  - api-mail [#415](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/415) ;
  - client-mobile [#159](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/159) ;
  - client-angular [!12576](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12576).
  Label `awaiting-human-merge`. `contract_impact.py` : aucun impact.
- **Diagnostic** : l'INS de la fixture n'était pas en cause. Le domaine de test échappe au contrôle de clé de task-468.
  - Dans la suite complète, `E2E-MAIL-002` (« tout sélectionner + marquer lu ») passe avant `E2E-BIO-008`. Il marque
    lu le compte rendu, et le widget des anormaux non lus se vide.
  - Sur weda2, `E2E-BIO-002` comptait deux seeds écrits en dur, alors que le serveur en annonce 3 depuis
    `cr-bio-hors-echelle`.
  - Décision humaine du 2026-12-16 : option A, point 5 inclus.
- **Changements** (aucun code de production) :
  - `E2E-BIO-008` v2, sur les deux clients : `OtherDevice.markUnread(uid)` remet le compte rendu en non lu, puis le
    test relit au serveur `abnormal-unread` avant de lire l'accueil ;
  - `E2E-BIO-002` v2 : sur weda2, la liste attendue vient de `pendingBiologyUids()` ;
  - INS à clé juste dans `CrBioHorsEchelle`, `E2eTwoPatientsXdm` et `E2eWedaImportMessage`. Le faux hôte weda2 suit ;
  - garde `E2eFixtureInsKeyTests` : toute INS des données e2e a une clé valide.
- **Tests** :
  - intégration `abnormal-unread` sous le domaine NIR de production : clé juste → rendu, clé fausse → file à intégrer.
    Les deux cas sont vus rouges par mutation ;
  - le garde est rouge sur les anciennes données ;
  - `--grep "E2E-MAIL-002|E2E-BIO-008"` : rouge en v1 et vert en v2, sur les deux clients.
- **Qualité** :
  - Sonar : Quality Gate OK, `new_coverage` 100 %. CA1860 et CA1859 corrigés dans le garde ;
  - e2e : socle + `E2E-BIO-002` + `E2E-BIO-008`, parité verte. 1 flaky : `E2E-BIO-002` sur weda2, coupure du proxy de
    dev, 3ᵉ occurrence.
- **Arbitrage ouvert (au merge)** : la nuit d'essai de la DoD n'est pas jouée. `nightly.py run --ref` refuse de tourner
  sur le couloir qui porte la task. Elle est à faire jouer par une VM libre avant `/merge`.
- **Préventions** :
  - `conventions/e2e.md` : récidive de `scenario-neuf-vu-vert-seul` (un scénario qui lit un « non lu » le pose
    lui-même), nouvelle entrée `attendu-sur-seeds-en-dur`, ligne de trou du filet task-467 × task-468, registre des
    flaky ;
  - `conventions/csharp.md` : CA1859 (22 occurrences), nouvelle entrée CA1860.

### v0.12 — task-472 : reprise 3, synchronisation avec develop après la recette (api-mail)

- **État** : `done`. La PR api-mail [#412](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/412)
  est mise à jour, avec le label `awaiting-human-merge`. Couloir `forge-5`, 3 reprises.
- **Cause** : la recette humaine du 2026-12-16 n'a pas pu monter la branche, qui était en conflit avec `develop`
  après task-471 (#408) et task-535 (#410). Aucun défaut du code de la task n'était en cause.
- **Correctif** : fusion d'`origin/develop`, commit `47ea20c7` (merge, pas de rebase). Cinq conflits ont été résolus
  en gardant les règles des deux tasks :
  - de task-472 : préférences par abonné, arrêt sans réinitialiser le contexte, clé (boîte, personne) ;
  - de task-471 : surveillance de l'échéance du jeton, `MailboxPseudonym` dans tous les journaux, y compris les sept
    lignes ajoutées par task-472.
- **Contrôles** :
  - clés « par personne » : elles dérivent toutes du même `sub` ;
  - revue anticipée, passage 5 : APPROVED ;
  - suite complète : 8 886 tests, 0 échec ;
  - Sonar : Quality Gate OK, couverture du nouveau code 96,7 %, 0 nouvelle issue ;
  - e2e : socle vert sur les deux clients, parité verte.
- **Merge** : task-472 et task-538 se mergent ensemble (règle 11). task-538 corrige l'onglet Patients de client-mobile.
- **Prévention** : la mémoire de session note le piège d'outillage (scans `git ls-files` faussés par une fusion non
  indexée).

### v0.11 — task-538 : recherche de patients, deux lettres au moins, une erreur ne l'arrête jamais (api-mail, client-mobile, client-angular)

- **État** : `done`. PR ouvertes le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-2`, aucune reprise.
- **PR** : api-mail [#414](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/414), client-mobile
  [#158](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/158), client-angular
  [!12571](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12571), label `awaiting-human-merge`.
  `contract_impact.py` : aucun impact.
- **client-mobile** et **client-angular** : `MIN_SEARCH_LENGTH = 2`, seuil appliqué par un `map` avant
  `distinctUntilChanged` (une saisie sous le seuil relit la liste du jour, aucune requête `patients/search`), signal
  `tooShort` et indication `patient-search-hint` ; `catchError` dans le `switchMap` (mobile : « Indisponible —
  Réessayer », design de task-476 repris).
- **api-mail** : catalogue seul, `E2E-PATIENT-006` v1 (mobile et angular requis).
- **Tests** : 5 tests mobile, 2 tests Angular, chacun vu rouge par mutation ; `E2E-PATIENT-006` rouge sur le code
  muté (`MUTATION-538`), puis vert sur les deux clients.
- **E2E** : socle + `E2E-PATIENT-006`, mobile et angular verts, parité verte. Sonar : skipped (YAML seul). Lint : 0 erreur.
- **Arbitrage ouvert (au merge)** : recouvrement avec task-476 (client-mobile #156) sur le même composant ; la seconde
  PR mergée résout le conflit en gardant le seuil. task-472 (api-mail #412) ne se merge pas avant celle-ci.
- **Préventions** : `conventions/e2e.md` — trou du filet (seuil serveur prouvé par une saisie sous le seuil) ;
  `conventions/angular.md` — récidive `catcherror-dans-le-switchmap`.

### v0.10 — task-470 : pièces jointes et contenus distants, rien ne s'exécute, rien ne se charge à l'insu du médecin (api-mail, client-angular, client-mobile)

- **État** : `done`. PR ouvertes le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-3`, neuf reprises.
  Les reprises 6 à 9 ont été autorisées par décisions humaines du 2026-12-16 : B9 seul, la synchronisation, le test
  E2E-ATTACH-003, puis la synchronisation demandée par la recette.
  - Les passages 1 à 6 de la revue anticipée ont porté sur la liste blanche de l'assainisseur, l'estimation de
    profondeur, la taille déclarée et les preuves d'intégration (détail au task file).
  - Le passage 7 approuve la reprise 6 (B9 : prétraitement CSS avant décodage des échappements).
  - Le passage 8, validation finale, s'arrête sur deux conflits de synchronisation et sur `E2E-ATTACH-002`, pris deux
    fois entre couloirs.
  - Reprise 7, synchronisation : les deux comportements sont gardés (aperçu HPRIM de task-534, blob typé de task-470),
    et le scénario est renommé `E2E-ATTACH-003`. Le passage 9 l'approuve.
  - `/e2e` rouge sur le mobile : la CSP de task-469 (`connect-src` sans `blob:`) bloquait le `fetch` de contrôle du
    test.
  - Reprise 8 : le test lit le blob par un script d'amorce Playwright, et la CSP reste inchangée. Le passage 10
    l'approuve.
  - Recette humaine du 2026-12-16 : la branche api-mail ne fusionne plus avec `develop` après le merge de task-535
    (conflit de catalogue, les deux tasks ajoutant une entrée au même endroit).
  - Reprise 9 : les trois dépôts sont synchronisés, et `E2E-ATTACH-002` (task-535) comme `E2E-ATTACH-003` sont gardés.
    L'interaction des deux tasks est prouvée sur les deux clients (lecture HPRIM verte, pièce HTML déguisée inerte),
    puis le passage 13 l'approuve. Sonar : Quality Gate OK, `new_coverage` 96,9 %. Les PR sont mises à jour.
- **PR** : api-mail [#413](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/413), client-mobile
  [#157](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/157), client-angular
  [!12564](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12564), label `awaiting-human-merge`.
  `contract_impact.py` : aucun impact.
- **Ce qui change** :
  - **Pièces jointes** : tout type hors liste blanche est servi en `application/octet-stream`, avec
    `Content-Security-Policy: sandbox` sur les téléchargements. Les aperçus sont typés `application/pdf` côté clients.
    Le PDF d'un document médical est désigné par l'identifiant de la pièce, jamais par son nom.
  - **Taille** : aucun tampon n'est dimensionné sur une taille déclarée. La copie est plafonnée au maximum de pièce
    jointe, avec un 400 `ProblemDetails` au-delà.
  - **Assainisseur serveur par liste blanche** :
    - schémas, propriétés CSS sans `url()` ni `position`, `srcdoc` retiré ;
    - prétraitement CSS du navigateur avant le décodage des échappements ;
    - profondeur (512, estimée sans construire l'arbre) et taille de corps (`MaxBodyLength`) bornées ; au-delà, le
      corps est rendu en texte.
  - **Clients** :
    - le blocage des contenus distants décide sur l'URL analysée, et une URL relative est traitée comme distante ;
    - sur mobile, liens `https:` et `mailto:` hors WebView, numéro validé avant ouverture ;
    - liens de l'assistant IA isolés ;
    - export CSV neutralisé.
- **Tests** : sur le code synchronisé, toutes les suites sont vertes. api-mail : domain 389, infrastructure 757,
  api 1 485, application 4 864 dont 1 ignoré, integration 1 572 dont 18 ignorés. client-mobile : 2 467. client-angular :
  12 tâches nx. Chaque comportement atteignable par un endpoint a son test d'intégration vu rouge.
- **E2E** : `E2E-DETAIL-007` v1 et `E2E-ATTACH-003` v1 ajoutés. Socle et scénarios verts sur le web et le mobile,
  parité verte.
- **Sonar** : Quality Gate OK, `new_coverage` 97,3 %, aucune issue nouvelle.
- **Arbitrages ouverts (au merge)** :
  - `MaxBodyLength` (4 Mi caractères), qui vaut aussi pour le contenu rédigé depuis task-469 ;
  - la liste blanche retire `tel:`, URL relative et `background` des signatures et modèles ;
  - le mode document médical n'a pas de borne de taille propre.
- **Préventions** :
  - `conventions/e2e.md` : `identifiant-de-scenario-entre-couloirs`, `controle-sous-la-csp-de-l-application` ; flaky
    proxy weda2 au registre, 5ᵉ scénario touché ;
  - `conventions/csharp.md` : CA1859 (20), S6966 (2).
- **Anomalie d'outil** : `Tools/azdo/pr.py` tronque la description à 4 000 caractères Python, alors qu'Azure DevOps
  compte en UTF-16 ; un emoji hors BMP la fait refuser. Correctif à décider par l'humain.

### v0.9 — task-472 : règle 14, chaque personne son accès, chaque acte sa trace exacte (api-mail)

- **État** : `done`. PR ouverte le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-5`, deux reprises
  automatiques (trois passages de revue anticipée).
  - Passage 1 (B1–B3 + course) : préférences par abonné absentes de `events/stream` (filtre sorti dans
    `SseSubscriberPreferences`, partagé avec `notifications/stream`) ; `/sync/logout` n'arrêtait pas la synchro de la
    délégataire quand le titulaire restait connecté ; preuves d'intégration manquantes (révocation et déconnexion
    assemblées, `IsSystemAct` à l'ingestion, jokers des contacts, recherche avancée et `ApplyTraitCoarseFilter`) ;
    `CloseOnRelease` jamais lu par la passe de maintenance (`CloseIfRequested`).
  - Passage 2 (R1, né du correctif de B2) : `/sync/logout` sert aussi à la bascule de boîte (weda2, mobile) ;
    `StopSyncOnLogoutAsync` n'arrête la synchro et ne ferme les connexions que si la personne n'a plus de session sur
    la boîte (`IMailClientSessionManager.HasActiveSessionsOf`, par `OwnerSubject`). S1 : arrêt avant fermeture dans
    `StopSyncStartedByAsync`. S2 : `CloseOnRelease` posé avant la tentative de verrou.
  - Passage 3 : APPROVED à `3427f698`.
- **PR** : api-mail [#412](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/412), label
  `awaiting-human-merge`. `contract_impact.py` : aucun impact (api-mcp, client-mobile, client-angular). Aucun
  changement de contrat dtos-mss (la recherche de patients réutilise `MailSearch`).
- **Correctifs api-mail** (`b94d7c35`, passe qualité `3bee1e78`, `1778c7f7`, reprises `2c6f682d` et `3427f698`,
  Sonar `5ffb53af` et `fc8e4941`) :
  - **Journal** : drain trié par classe SQL — 22/23 cherchées par dichotomie, trace fautive en `audit_quarantine`
    (migration TenantDb `20261216095000_AddAuditQuarantine`, compteur `mss_audit_traces_quarantined_total`) ;
    42, réseau et délais passagers, sans plafond (`MaxPersistAttempts` retiré) ; NUL retirés.
  - **Objet de la trace** : `[Audited]` résout le patient (valeur rendue, `patientId` de la route ou du corps) ;
    `FolderFromRoute` ne décode plus deux fois. Ingestion (réception, traitement) en `IsSystemAct`.
  - **Recherches** : `ILike` échappé (`SearchQueryHelper`), 2 caractères minimum, 50 au plus, trace `MailSearch`
    « PATIENT SEARCH by {critères} » ; contacts échappés ; `ApplyTraitCoarseFilter` échappé.
  - **Journal en lecture** : fenêtre de 92 jours sans `DateTo`, `Search` journalisé par sa longueur ; plancher de
    rétention `HealthDataAccess` à 3 653 jours.
  - **Personne** : `GetCurrentPersonIdAsync` pour réglages et signatures (403 sans personne) ; registre des
    connexions de fond indexé par (adresse, `sub`), commande `CloseBackgroundConnections` diffusée ; plafond de
    sessions par (adresse, personne) ; `NotificationPreferencesFilter` à la livraison, par abonné.
- **Tests** : suite complète verte (domain 388, infrastructure 757, api 1 468, application 4 664 dont 1 ignoré,
  integration 1 540 dont 18 ignorés). Chaque comportement atteignable par un endpoint a son test d'intégration sur
  la vraie pile, vu rouge (rouge avant correctif ou mutation, consignés au Develop log) ; harnais
  `MailboxAccessLockIntegrationTests` sur le vrai `BackgroundSyncManager`, le vrai registre et le vrai
  `MailClientSessionManager`.
- **E2E** : socle, mobile et angular verts, parité verte, aucun flaky ; aucun scénario ajouté.
- **Sonar** : Quality Gate OK, `new_coverage` 97,2 % (94,0 % à la 1re analyse) ; S6966 et CA1859 corrigés, 7 tests
  ajoutés ; Phase 2 (legacy) non jouée.
- **Arbitrages ouverts (au merge)** : onglet Patients de client-mobile (une lettre → 400, `catchError` après
  `switchMap`) — task mobile à merger avec celle-ci ; `search/advanced` sans critère (50 fiches) ; une synchro par
  boîte (le scénario DoD « A puis B, deux connexions » ne se produit pas tel quel).
- **Suggestions ouvertes** : `CloseOnRelease` résiduel borné par la maintenance ; `HasActiveSessionsOf` limité à
  l'instance qui répond (même limite que `HasActiveSessionsForEmail`) ; gestionnaire de sessions du harnais non
  libéré.
- **Préventions** : `conventions/csharp.md` — `cle-de-ressource-par-personne` (Occurrences 5),
  `echec-de-lot-non-impute-a-tout-le-lot`, `acte-de-fond-trace-acte-systeme` (nouvelles) ; S125, S4457, CA1859
  (21), S6966 (3, variante `SemaphoreSlim.Wait(0)`).

---

### v0.8 — task-476 : mobile, une liste montre ce qui existe, une panne se voit (client-mobile, api-mail)

- **État** : `done`. PR ouvertes le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-4`, deux reprises
  automatiques.
  - Reprise 1 (B1–B3) : relecture après coupure sans recharger le dossier (filtre, portée, pages, fenêtre d'annulation
    gardés), demande « Bio à acquitter » consommée une fois, « non parti » réservé à une requête partie hors ligne
    (`sendWhenOnline`, `NOT_SENT_OFFLINE`) au lieu de `navigator.onLine` lu après l'erreur.
  - Reprise 2 (N1–N3) : `planFolderMerge` / `applyFolderMerge` (disparus retirés dans tous les cas, curseur avancé
    après succès seulement, lots de `PAGE_SIZE`), `replyToConversation` enveloppé par `sendWhenOnline`.
- **PR** : client-mobile [#156](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/156), api-mail
  [#411](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/411), label `awaiting-human-merge`, à
  merger ensemble. `contract_impact.py` : aucun impact (api-mcp, client-mobile, client-angular).
- **Correctifs client-mobile** (`583ff0d`, passe qualité `44e0457`, reprises `a6e6a98` et `4512099`) :
  - **Recherche** : liste `searchResults` propre, l'état de la boîte n'est plus écrit ; retour d'une page poussée par
    `tabReturns$`, jamais `ionViewWillEnter`.
  - **Réponses périmées** : génération de boîte + `pagingSeq` + dossier vérifiés avant application ; conversation IA,
    saisie de recherche (`switchMap`, `catchError` à l'intérieur) ; listes suivies par (dossier, UID).
  - **Pannes** : fiche patient et recherche de patients « Indisponible — Réessayer », page avancée sur succès seul.
  - **Temps réel** : flux rouverts par `AppResumeService` (`visibilitychange`, `online`), dossier fusionné.
  - **Écritures** : marquage lu, accusé de lecture et étiquettes par `runDetached` (service racine), retour arrière
    et message sur échec ; suppression différée par `Set` (`removeListed` / `reinsertListed`), soldée au changement
    de dossier.
  - **Divers** : puce bio à source unique (`filterActive`), `calendarDays` (`core/utils/local-date.util.ts`) pour
    « Aujourd'hui » depuis minuit, rafraîchissement toujours terminé.
- **api-mail** (`8a810759`) : catalogue seul, `E2E-SEARCH-016` v1 (mobile requis, angular non applicable).
  L'identifiant 015 prévu par la DoD était déjà pris par task-485.
- **Tests** : client-mobile 2 441 / 2 441, chaque comportement vu rouge par mutation (M1–M22, R, S, Q, consignés au
  Develop log) ; `E2E-SEARCH-016` rouge sur le code d'avant (19 lignes attendues, 1 reçue), puis vert.
- **E2E** : socle + `E2E-SEARCH-016`, mobile et angular verts, parité verte, aucun flaky.
- **Sonar** : skipped (api-mail : YAML seul). Lint mobile : 0 erreur.
- **Arbitrage ouvert (au merge)** : l'étape 7 du Manual Test Plan (« Annuler » après un changement de dossier)
  contredit la DoD (« lot soldé au changement de dossier ») ; la forge applique la DoD.
- **Suggestions ouvertes** : `E2E-SEARCH-016` sans pagination (19 messages, pages de 30) ; arriéré rechargé par lots
  successifs après une longue veille ; compteur de la puce non relu au rafraîchissement du même dossier (task-467) ;
  49 fichiers (cible ~30).
- **Préventions** : `conventions/angular.md` — `onglet-ionic-au-retour-d-une-page-poussee`,
  `catcherror-dans-le-switchmap` (nouvelles), récidives `reponse-verifiee-contre-l-objet-affiche`,
  `panne-jamais-rendue-comme-vide`, `desabonnement-annule-un-envoi` ; `conventions/e2e.md` — trou du filet
  `E2E-SEARCH-016`.

### v0.7 — task-474 : entrées bornées, erreurs propres, assistant IA borné (api-mail)

- **État** : `done`. PR ouverte le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-4`, deux reprises
  automatiques, aucun arbitrage humain.
  - Reprise 1 (B1–B3) : refus des règles d'envoi en 400 `MAIL_SEND_INVALID` (au lieu d'un 502), garde des dossiers
    sur toutes les routes `{foldername}` et les chemins du corps, 404 de pièce jointe prouvés en ligne et hors ligne.
  - Reprise 2 (B4–B6) : routes d'export gardées (`{folderId}`), 404 fixe d'annule-et-remplace, 502 de `sendmail`
    prouvé de bout en bout.
- **PR** : api-mail [#409](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/409), label
  `awaiting-human-merge`. `contract_impact.py` : aucun impact (api-mcp, client-mobile, client-angular) ;
  `CreateConversationRequestDto` inchangé.
- **Correctifs api-mail** (`ac34ba4a` à `1dff7a36`, fusion `2f199733`) :
  - **Envoi** : adresses par `MailboxAddress.TryParse` strict, caractères de contrôle refusés, `Content-Type`,
    `Message-ID`, `In-Reply-To`, `References` validés avant le MIME ; un seul `From`, nommé par le serveur ;
    `MailSendInvalidException` (400) et `MailSendRefusedException` (502, refus avant DATA).
  - **Contacts** : saisie stockée telle quelle (seuls les caractères de contrôle retirés), encodage à l'affichage ;
    migration FluentMigrator `20261215223000_DecodeContactEntities` (UPDATE seuls, 9 colonnes) ; import vCard plafonné
    (5 Mo, nombre de cartes).
  - **Bornes** : `PageQuery.EnsureValid` sur les routes paginées, taille maximale ; listes d'UID plafonnées à 2 000 ;
    pagination sans débordement (400 sur `PagedResultDto`, page vide sur le fil de conversation, comme task-487).
  - **Erreurs** : exceptions typées traitées par le `GlobalExceptionHandler` (503 `MAIL_SERVER_UNAVAILABLE`, 409 sur un
    dossier système, 404 fixes `NotFoundMessages`) ; `LastError` d'un brouillon = code catalogué ; `ModelState` refusé
    en `problem+json`, champs nommés sans leur valeur (`ModelStateRefusal`).
  - **Dossiers** : `[KnownFolder]` (`KnownFolderFilter`, clés `foldername` et `folderId`) sur les 42 routes à dossier,
    `IFolderPathGuard` sur les chemins portés par le corps (cible de déplacement, parent de création) : un chemin
    absent de la table des dossiers de l'espace personnel rend 404.
  - **Assistant IA** : contenu des mails dans un message utilisateur délimité et déclaré non fiable, jamais dans le
    message système ; 50 mails au plus par conversation (`MaxConversationMails`) ; résumé initial borné en jetons ;
    phrase fixe ajoutée quand des mails sortent du contexte.
- **Tests** :
  - Intégration (règle 1b), tous vus rouges (code d'avant ou mutation) : `SendInputValidationEndToEndTests`,
    `ContactInputStoredAsTypedEndpointIntegrationTests`, `DecodeContactEntitiesMigrationTests`,
    `MailListSourcesEndToEndTests.Bounds`, `UidListBoundsEndToEndTests`, `MailServerTokenRefusalEndpointIntegrationTests`,
    `ErrorResponsesEndToEndTests`, `FolderPathGuardEndToEndTests`, `AssistantContextEndToEndTests`,
    `SendPathsEndToEndTests`, `PendingSendConfirmationIntegrationTests`, `AuditImputationIntegrationTests.Contacts`
    (règle 14 : délégataire et titulaire, trace au nom du délégataire).
  - Unitaires : `ImapFolderServiceTask474Tests`, `MailSendRulesHeaderValuesTests`, `DraftSendFailureCodeTests`,
    `ModelStateRefusalTests`, entre autres.
  - Suite après fusion de develop : domain 388, infrastructure 757, api 1 473, application 4 687, intégration 1 593,
    0 échec.
- **E2E** : socle seul (catalogue inchangé), mobile et angular verts, parité verte, aucun flaky.
- **Sonar** : Quality Gate OK après 2 analyses (la première : CA1861 et S6966 sur le nouveau code, couverture 90,4 %).
  Nouveau code 98,2 %, 0 constat, 0 hotspot ; projet 97,4 % ; bugs 11, vulnérabilités 4, smells 9 (inchangés).
- **Suggestions ouvertes (au merge)** :
  - `PatientRepository` tronque en silence à 1 000 mails (antérieur) ;
  - entrées Redis `Contact.*` encore encodées jusqu'à leur expiration ;
  - garde des chemins du corps prouvée rouge seulement en unitaire (pas d'espace partagé dans la fixture Dovecot) ;
  - `tag:` décodé différemment par la garde d'export et l'action ;
  - logs d'export et `IsPersonalFolderAsync` qui écrivent un chemin de dossier ou une exception entière ;
  - réponse dans une conversation passée de 500 à 502 sans test d'intégration propre.
- **Préventions** : `conventions/csharp.md` — `saisie-stockee-encodee-a-l-affichage`, `liste-ou-page-du-client-bornee`,
  `detail-d-erreur-sans-message-ni-chemin`, `contenu-de-mail-hors-message-systeme`, garde des dossiers sur toutes les
  routes (grep de chaque nom de paramètre de dossier), S6966 ; CA1861 → 11.

### v0.6 — task-471 : accès à l'API — jeton, flux temps réel, journaux (api-mail, client-mobile)

- **État** : `done`. PR ouvertes le 2026-12-16, en attente du merge humain (HAG). Couloir `forge-2`, deux reprises.
  - Arrêt à la revue anticipée du passage 1 sur un arbitrage : le temps réel de client-mobile s'arrêtait à
    l'échéance du jeton. L'humain a tranché le 2026-12-15 (décision A) : client-mobile entre dans la task, et
    client-angular est vérifié non concerné (ses flux suivent le jeton, rafraîchi 30 s avant l'échéance).
  - Reprise 1 : volet mobile, attente plafonnée de `Task.Delay`, `sid` ou `jti` vides.
  - Reprise 2 : clé de cache et messages de délai de verrou en clair, trouvés en validation finale.
- **PR** :
  - api-mail [#408](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/408) ;
  - client-mobile [#154](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/154).

  Les deux portent le label `awaiting-human-merge` et se mergent ensemble, api-mail d'abord. `contract_impact.py` :
  api-mcp IMPACT est un faux positif (en-têtes toujours lus, fichiers morts supprimés) ; client-mobile et
  client-angular : aucun impact.
- **Correctifs api-mail** (`2a643b33`, `ba7e2557`, `fd0b35eb`, `63c7dd95`, `05d9226c`, `d789638a`, fusion
  `5193e03e`) :
  - **Règle 1 — jeton** : audience exigée hors Development (`EnsureAudienceConfigured`), `typ` = `Bearer` et `azp`
    dans `Keycloak:AllowedClients` (`CheckIssuedForTheApi`), 401 `problem+json`.
  - **Règle 3** : `?token=` lu sur les seules actions `[QueryTokenAllowed]` (les deux flux SSE).
  - **Règle 4** : la revérification échoue fermée (`MAILBOX_ACCESS_UNVERIFIED`), et le flux se ferme à l'`exp` du
    jeton. `SseHelper` découpe l'attente en tranches de 24 jours au plus, pour passer sous le plafond de `Task.Delay`.
  - **Règle 5 — journaux** :
    - nombre et domaines des destinataires (`RecipientDomains`) ;
    - `{Mailbox}` = `MailboxPseudonym.Of` dans 28 fichiers ;
    - `MailboxPseudonym.OfKey` pour toute clé composée qui porte l'adresse (session, verrou, cache), dans les
      journaux comme dans les messages d'exception ;
    - le filtre MassTransit et les spans OTLP portent le pseudonyme.
  - **Règle 6** : clés de session attachées à la personne, `px-…` refusé en 400, plus de repli `"default"`, `sid` ou
    `jti` vide sauté.
  - **Règle 7** : `ForwardedHeadersSetup` (proxys déclarés seulement), une seule source d'IP, HSTS derrière le proxy.
  - **Règle 8** : repli `Client-Email` sans sélection retiré, `AuthorizeApiKeyAttribute` et `RequestHelper`
    supprimés, `gmail.com` retiré, `Reset()` complet, route inconnue → 404 sans sélection.
- **Correctifs client-mobile** (`bd182ae`, fusion `a4d559b`) : `SessionRefreshService` mutualise le rafraîchissement
  pour l'intercepteur et les deux flux SSE (`notification-stream`, `mail-events-stream`). Ces flux se rouvrent avec
  le jeton courant à chaque rafraîchissement, et après chaque fermeture du serveur qui suit une ouverture réussie.
- **Tests** :
  - Intégration (règle 1b) :
    - `TokenIssuedForTheApiIntegrationTests` ;
    - `ForwardedHeadersIntegrationTests` ;
    - `MailboxAccessLockIntegrationTests` (échec fermé, échéance du jeton, échéance lointaine sur horloge simulée,
      deux personnes, `px-` → 400, `sid` vide servi, route inconnue → 404) ;
    - `SendPathsEndToEndTests.ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs` (avec envoi de chauffe).
  - Gardes par balayage : `SensitiveLogTemplateScanTests` (adresses, tout `{…Key}`, messages d'exception).
  - Unitaires : `LockTimeoutMessageTests`, `MailboxPseudonymOfKeyTests`, `SseHelperTokenExpiryTests`, entre autres.
  - Mutations M1 à M12 vues rouges.
  - Suites après fusion de develop :
    - api-mail : domain 389, application 4 644, infrastructure 757, api 1 485, intégration 1 545, 0 échec ;
    - client-mobile : 2 400 SUCCESS.
- **E2E** : socle seul (catalogue inchangé), mobile et angular verts, parité verte, aucun flaky.
- **Sonar** : Quality Gate OK, 0 constat et 0 hotspot sur le nouveau code. La première analyse a révélé la fuite de la
  clé de pool SMTP. Couverture projet 97,5 %, nouveau code 97,7 % ; bugs 11, vulnérabilités 4, smells 9 (inchangés).
- **Suggestions ouvertes (au merge)** :
  - le garde des messages d'exception ne voit pas `{sessionId}` en minuscule ni la concaténation ;
  - `[LoggerMessage]` n'est pas balayé ;
  - `OfKey` est évalué sans `IsEnabled` sur les lignes Trace chaudes ;
  - le nom de dossier reste en clair dans le message de délai du verrou de dossier (défaut antérieur).
- **Actions humaines au déploiement** : `Keycloak__Audience`, `Keycloak__AllowedClients__*` et
  `ForwardedHeaders__KnownProxies__*` (ou `KnownNetworks`) dans `DevOps/`. Sans `Keycloak__Audience`, l'API ne démarre
  pas hors Development.
- **Préventions** :
  - `conventions/csharp.md` : `gabarit-de-journal-sans-adresse` (3 occurrences), `surveillance-d-acces-echoue-fermee`,
    `attente-plafonnee-de-task-delay` ;
  - `conventions/angular.md` : `flux-sse-suit-le-jeton`.

### v0.5 — task-530 : supprimer les routes de diagnostic IA (api-mail, dtos-mss)

- **État** : `done`. PR ouvertes le 2026-12-15, en attente du merge humain (HAG). Couloir `forge-1`. Aucune reprise de revue.
  Arrêt de `/develop` sur une question (client-blazor rouge : `UserSettingsDto.SenderIdentity` retiré par task-404),
  tranchée par l'humain (décision B du 2026-12-15) : client-blazor sorti du périmètre, task séparée à ouvrir pour sa
  mise à niveau (DTO, identité d'expéditeur par boîte, retrait de la page de gestion).
- **Origine** : décision humaine du 2026-12-14. task-471 relevait que les routes `api/v1/diagnostics` étaient servies en
  production, sans rôle et sans trace (`[TraceExempt]`), et que `test-similarity` rendait jusqu'à 200 documents
  médicaux. Remplace la règle 2 de task-471.
- **PR** :
  - api-mail [#404](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/404) ;
  - dtos-mss [#83](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/83).

  Les deux portent le label `awaiting-human-merge`. Paquet `HealthPlatform.Dtos.Mss` 665.0.0 déjà publié (run 665).
  `contract_impact.py` : aucun impact pour api-mcp, client-mobile ni client-angular.
- **Correctifs** :
  - **dtos-mss** : `f1463d2`, `ManagementDtos.cs` retiré (15 classes).
  - **api-mail** : `23d4a5b` (suppression), `5bcfb53` (DTO 662 → 665), `888144d` (passe qualité), fusion d'`origin/develop`.
    `AiDiagnosticsController` et ses tests retirés ; `GetEmailContentsWithEmbeddingsAsync`,
    `GetMedicalDocumentsWithEmbeddingsAsync` et le helper `Bound` retirés de `SemanticSearchRepository`.
    `EmailContentWithEmbedding`, `MedicalDocumentWithEmbedding` et `VectorSearchResult` gardés (autres appelants).
- **Tests** :
  - Intégration (règle 1b) : `DiagnosticsRoutesRemovedIntegrationTests`. Les 4 routes rendent 404 avec un jeton valide,
    aucun gabarit `api/v1/diagnostics` n'est routé. Vu rouge sur le code d'avant : 200, 500, 500, 500, gabarits présents.
  - Suite api-mail après fusion de develop : domain 388, infrastructure 752, api 1 452, application 4 619,
    integration 1 518 ; 0 échec.
- **E2E** : socle seul (catalogue inchangé), mobile et angular verts, parité verte, aucun flaky.
- **Sonar** : Quality Gate OK ; 0 constat sur le nouveau code ; KPI inchangés (couverture 97,4 %, bugs 11,
  vulnérabilités 4, smells 9), 449 lignes de code en moins. Flaky de timing hors task sous Release + couverture :
  `MailClientSessionManagerCoverageTests.LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`.
- **Suggestions ouvertes (au merge)** : trois méthodes de repository sans appelant de production
  (`GetEmailContentsByMailIdsAsync`, `GetMedicalDocumentsByPatientWithEmbeddingsAsync`,
  `GetMedicalDocumentsByMailIdsAsync`), task de retrait à ouvrir ; commentaire de
  `SemanticSearchEmbeddingModelTests.cs:23` citant un test supprimé.
- **Limites** : client-blazor n'est pas mis à niveau ; sa page `/Management` appelle des routes qui rendent 404.
- **Préventions** : `conventions/csharp.md` (preuve de `collection-postgresql-partagee` réécrite).

### v0.1 — task-473 : envoi et synchronisation, jamais deux fois, jamais perdu (api-mail)

- **État** : `done` — PR ouverte le 2026-12-11, en attente du merge humain (HAG). 1 reprise ; revue anticipée
  CHANGES REQUESTED au passage 1 (B1 à B4), APPROVED au passage 2 (`815ebd4e`) ; validation finale APPROVED sur le
  diff `/sonar` (`da172976`).
- **Origine** : audit du 2026-11-12/13 (agents « concurrence et sessions », « entrées et injections ») ; double envoi
  et purge sans borne `UidNext` relus dans le code le 2026-11-13.
- **Décision humaine du 2026-12-11** : règle 2 retirée (archivage « Envoyés » persisté et rejoué au démarrage).
  Rejouer exige d'ouvrir la boîte avec le jeton PSC, obtenu du proxy par le cookie `proxy_session_id`, qui donne aussi
  le jeton Keycloak : le persister revenait à stocker les identifiants. Archivage en mémoire ; perte à l'arrêt d'un pod
  acceptée.
- **PR** : api-mail [#394](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/394), label
  `awaiting-human-merge`. `dtos-mss` non touché ; `contract_impact.py` : aucun impact (api-mcp, client-mobile,
  client-angular).
- **Correctifs** (commits `06984d80` à `12c94690`, simplify `67917afc`, reprise `815ebd4e`, Sonar `da172976`) :
  - envoi : dans `SmtpService`, seule la transmission dans le `try` ; `RecordAcceptedSend` /
    `TraceWithoutRequalifying` ne relancent pas ; `DraftService.TraceSentDraft` gardé ;
    `MailCancellationService.TryMarkCancelledAsync` (`CancellationToken.None`, échec absorbé,
    `OriginalMarkedCancelled = false` + avertissement) ;
  - SMTP : `SmtpConnectionFactory` libère le client sur toute sortie sans succès (`handedOver` + `finally`) ;
  - file des gestes : `DeletePendingActionAsync` limité aux états en attente, `DeleteClaimedAsync`,
    `CancelInFlightAsync`, `ReturnClaimAsync` pour la course opportuniste, `ReleaseClaimAsync` en deux `ExecuteUpdate`
    conditionnés sur `Processing` ;
  - synchronisation : `VanishedMails.Among` (borne `UidNext`) au premier plan et en fond, éviction des caches ;
    `FolderRepository.ConfrontBeforeAdoptingAsync`, purge limitée aux générations autres que celle du serveur ;
    `ISyncStateStore.ClearRunAsync` conditionnel et transactionnel ; `DistributedLease` (jeton par acquisition,
    renouvellement refusé → synchro annulée) ; `HeldImapSessions` (client de la session qui tient le verrou) ;
  - contacts : migration `20261210233700_UniqueCdaContactIdentities` (dédoublonnage qui reporte favori, étiquettes,
    groupes, documents, adresses MSSanté, téléphone, profession, spécialité, notes ; index uniques partiels
    `IX_Contacts_Cda_Patient_Ins`, `IX_Contacts_Cda_Professional_Rpps`, `IX_ContactGroups_System_Name`) ;
    `ConflictException` sur violation nommée ; `TransientFailure.Is` : les consommateurs relancent une panne passagère ;
  - heures : `PractitionerDay.InParis` / `ReadableWithOffset` (accusé, export, « aujourd'hui » exact par INTERNALDATE),
    échéances en UTC (`TimeProvider`), `PendingEmailDto.CreatedAt` en `Kind=Utc`.
- **Tests et preuves** (règle 1b) : `SendPathsEndToEndTests` (journal saturé ×3, annule-et-remplace sur panne réelle par
  déclencheur Postgres, date UTC), `SmtpConnectionLeakTests`, `PendingActionClaimEndToEndTests` (dépôt et services
  réels sur Postgres et Dovecot), `BackgroundSyncIngestionTests`, `UidValidityForegroundEndToEndTests`,
  `UidValidityCollisionIntegrationTests`, `SyncStateOwnershipEndToEndTests`, `HeldImapSessionTests`,
  `CdaContactUniquenessRaceTests`, `CdaContactTransientFailureReplayTests` (MassTransit en mémoire, `UseMessageRetry`),
  `UniqueCdaContactIdentitiesMigrationTests`, `ParisTimeTests`, `ReadReceiptEndToEndTests`,
  `OnBehalfSendEndToEndTests`. Chaque correctif vu rouge (code d'avant ou mutation ; 7 mutations de la reprise, toutes
  rouges).
- **Suite** : domain 388, application 4 495, infrastructure 750, api 1 436, intégration 1 471 passés / 17 ignorés /
  0 échec.
- **Sonar** : Quality Gate OK ; new_coverage 95,7 % ; 2 S3604 corrigés (`MdnService.Clock`,
  `SmtpConnectionFactory.NewClient`) ; 0 bug, 0 vulnérabilité, 0 code smell, 0 hotspot.
- **E2E** : mobile 91/91, angular 115/115, parité verte, 1 quarantaine (E2E-COMPOSE-002, angular, verte), 9 divergences
  ouvertes (recherche mobile, task-450 / task-451).
- **Arbitrages au merge** : A1 (champs différents entre doublons), A2 (génération hors des clés de cache : un lecteur
  concurrent peut remettre l'ancien contenu 15 min), A3 (démarrage ignoré pendant que le run arrêté rend son verrou).
- **Limites** : copie « Envoyés » perdue si le pod s'arrête pendant l'archivage (décision humaine) ; lignes de la file
  écrites avant le déploiement en heure de Paris, affichées avec « Z » (décalage transitoire) ;
  `GetFolderTodayAsync` / `GetFolderNotSeenTodayAsync` sans appelant de production.
- **Préventions** : `conventions/csharp.md` — `apres-envoi-reussi-rien-d-annulable` (occurrence 4),
  `unicite-garantie-par-la-base` (3), `purge-bornee-a-uidnext`, `verrou-distribue-jeton-par-acquisition`,
  `jamais-datetime-now`, `preuve-au-niveau-du-correctif`, `dedoublonnage-reporte-tout`,
  `transition-d-etat-conditionnelle`, S3604 (occurrence 7).


### v0.4 — task-469 : rédaction sans script — citations, brouillons, modèles, signatures (api-mail, client-mobile, client-angular)

- **État** : `done`. PR ouvertes le 2026-12-15, en attente du merge humain (HAG). Couloir `forge-3`. Une reprise :
  - passage 1 de la revue anticipée : CHANGES REQUESTED (B1 envoi d'un brouillon, B2 saisie des modèles, B3 mutation
    d'écriture des modèles, B4 mises à jour PUT, et signature à contenu vide refusée à tort) ;
  - passage 2 : APPROVED (api-mail `296d72d3`, client-mobile `3a110f5`, client-angular `9cdc6429`) ;
  - validation finale : APPROVED sur le diff `/sonar` (`73b45e5b`) et `/lint-angular` (`ac3ee34c`).
- **Origine** : audit du 2026-11-12/13. Citation mobile non échappée (nom d'expéditeur, corps texte), éditeur mobile
  écrivant `innerHTML` sans assainissement, analyse du corps dans une `div` du document, brouillons / modèles /
  signatures stockés bruts côté serveur, aucune CSP mobile, courses `loadDraft` / `loadSignatures` et favoris non
  remis à zéro à la bascule.
- **PR** :
  - api-mail [#403](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/403) ;
  - client-mobile [#150](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/150) ;
  - client-angular [!12454](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12454), cible `feature/nova-mss-weda-integration`.

  Les trois portent le label `awaiting-human-merge`. Merger api-mail d'abord (règle 11). `dtos-mss` n'est pas touché.
  `contract_impact.py` : aucun impact pour api-mcp, client-mobile ni client-angular.
- **Correctifs** :
  - **api-mail**
    - Commits : `c5f41dc6`, e2e `a3669bb8`, reprise `296d72d3`, Sonar `73b45e5b`.
    - `DraftService` : `IHtmlBodySanitizer` à l'enregistrement, à la mise à jour, à l'envoi (contenu courant),
      dans `BuildMailDto` et `MapToDraftDto`. `MailTemplateController` / `SignatureController` : assainissement à
      l'écriture et à la lecture, `EnsureValid` (nom requis ≤ 200 ; modèle : catégorie ≤ 100, objet ≤ 500, corps
      ≤ 1 Mio ; signature : contenu vide permis, borné en taille) → `ValidationException` (400 `ProblemDetails`).
    - Seed e2e `mail-html-actif` (`E2eSeedPlan`).
  - **client-mobile**
    - Commits : `f63249d`, CSP `c85fb17`, e2e `3a110f5`.
    - `safe-html.util.ts` (`inertBody` par `DOMParser`, `sanitizeHtml`, `escapeHtml`, `textToHtml`) ; citation
      échappée ; éditeur assaini (valeur, signature, correction) ; CSP par `index` d'environnement ; `composeSession`
      garde brouillon et signatures ; favoris vidés au changement de génération de boîte.
  - **client-angular**
    - Commits : `9cdc6429` (spec e2e), lint `ac3ee34c`. Aucun code produit : weda2 échappait déjà la citation.
- **Tests** :
  - Intégration (règle 1b) : `AuditImputationIntegrationTests.Redaction.cs`, 7 tests (POST et PUT assainis, lecture
    de données piégées déjà stockées, 400 signature et modèle, délégataire et imputation, envoi et échec d'envoi).
    Tous vus rouges par mutation (M1 à M6b, R1 à R8). Harnais aligné sur le comportement d'API de `Program.cs`.
  - Suite api-mail (`73b45e5b`, Release + couverture) : 8 664 tests, 0 échec.
  - Mobile : 2 352 tests, mutations MM1 à MM11. Web : `nx build weda2` et `npm test` (12 projets) verts.
- **E2E** : E2E-COMPOSE-007 v1 ajouté, mobile et angular requis, seed `mail-html-actif`. Vu rouge sur le mobile
  d'`origin/develop`. `/e2e` : vert, socle + 1 scénario. Mobile : 2 verts. Angular : 3 verts. Parité verte, aucun flaky.
- **Sonar** : serveur du couloir forge-3, première analyse (aucune baseline). Quality Gate OK, 0 constat dans le diff ;
  3 tests ajoutés pour les branches « champ nul ». Projet : couverture 97,4 %, bugs 11, vulnérabilités 4, smells 9,
  duplication 0,3 %, notes C/D/A. Phase 2 non jouée.
- **Suggestions ouvertes (au merge)** : `[Required]` sur `HtmlContent` des DTO de signature alors que le contenu vide
  est permis (task dtos-mss) ; une vingtaine de harnais d'intégration sans le comportement d'API de la production ;
  `GET /mail/drafts` assainit chaque corps à chaque appel (à surveiller au banc).
- **Limites** : la CSP sous `CapacitorHttp` n'est pas éprouvée sur appareil par la forge (Manual Test Plan, étape 7).
- **Préventions** :
  - `conventions/csharp.md` : `html-stocke-assaini`, `harnais-sans-comportement-api-de-production` ;
  - `conventions/angular.md` : `html-non-assaini-et-analyse-inerte`, `jsdoc/require-jsdoc` (18 occurrences) ;
  - `conventions/e2e.md` : trou du filet E2E-COMPOSE-007.

### v0.3 — task-468 : HPRIM et INS, chaque document au bon patient (api-mail, client-angular, client-mobile)

- **État** : `done`. PR ouvertes le 2026-12-14, en attente du merge humain (HAG). Couloir `forge-2`. Une reprise :
  - passage 1 de la revue anticipée : CHANGES REQUESTED (B1 : `attach-patient` / `detach-patient` prouvés seulement en InMemory) ;
  - passage 2 : APPROVED (api-mail `37edd38b`, client-angular `4dfc2997`, client-mobile `d4165e3`) ;
  - validation finale : APPROVED sur le diff `/sonar` (`24afa3c4`) et `/lint-angular` (`5feaf9e8`).
- **Origine** : audit du 2026-11-12/13. Trois défauts : un mail HPRIM à plusieurs patients donnait le premier PDF à
  tous les documents ; la date `AAAAMMJJ` était lue `JJMMAAAA` (année 0314) ; l'ingestion rattachait un document sur
  une INS à clé fausse ou à traits contradictoires. S'y ajoutaient une date de naissance déduite du NIR et la fenêtre
  de rattachement mobile, qui appliquait la réponse d'un autre document.
- **PR** :
  - api-mail [#402](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/402) ;
  - client-mobile [#149](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/149) ;
  - client-angular [!12453](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12453), cible `feature/nova-mss-weda-integration`.

  Les trois portent le label `awaiting-human-merge`. Merger api-mail d'abord (règle 11). `dtos-mss` n'est pas touché.
  `contract_impact.py` : aucun impact pour api-mcp, client-mobile ni client-angular.
- **Correctifs** :
  - **api-mail**
    - Commits : `9176facf`, reprise `37edd38b`, Sonar `24afa3c4`.
    - `HprimReader` : découpe sur `***FIN***` ; `yyyyMMdd` avant `ddMMyyyy` ; année bornée de 1880 à l'année courante.
    - `HprimMedicalDocuments.PairPdfs` / `Designates` : un PDF ne va à un résultat que si l'appariement est univoque
      (nom du fichier HPRIM à un seul résultat, ou nom du patient parmi les mots du nom du PDF). `IheXdmScratchFile`
      porte `SourceName` ; `MedicalSourceParts.MaxHprimPdfs = 100`.
    - `PatientIdentityCheck` (nouveau) et `InsValidationService` : clé de contrôle (2A/2B comprises), plus aucune date
      de naissance déduite. `MailRepository` : rattachement automatique seulement sur identité sûre, sinon file « à
      intégrer », avertissement `LogUnsafeIdentity` sans INS ni nom.
    - `PatientRepository.ManualAttachmentRefusal` : `CarriesIns` ne vaut que si l'INS du document est celle de la fiche courante.
  - **client-angular**
    - Commits : `b8e53c50`, reprise `4dfc2997`, lint `5feaf9e8`.
    - `formatCalendarDate` (date sans heure, sans `new Date(chaîne)`) ; confirmation d'identité de `mail-compose` : nom
      et date lus dans la fiche (`resolvePatientRecordByIns`), contacts en repli seulement sans fiche.
  - **client-mobile**
    - Commit : `d4165e3`.
    - Fenêtre de rattachement : requêtes annulées et réponse vérifiée contre le document encore affiché ;
      `formatCalendarDate` ; `mail-compose` lit la date de naissance dans la fiche.
- **Tests** :
  - Intégration (règle 1b) : `IdentityVigilanceEndToEndTests` (HPRIM deux patients, PDF non appariable, validate-ins,
    ingestion clé fausse / date contradictoire / nominale, rattachement manuel refusé et détachement depuis la file),
    `AuditImputationIntegrationTests` (délégataire). Tous vus rouges par mutation (M1 à M6).
  - Suite api-mail (`24afa3c4`) : domaine 388, application 4 577, infra 752, api 1 459, intégration 1 508, 0 échec.
  - Mobile : 2 336 tests. Web : `npm run build` et `nx run-many -t test` (12 tâches) verts.
- **E2E** : E2E-PATIENT-005 v1 ajouté, mobile et angular requis, seed `hprim-deux-patients`. Vu rouge sur mobile sous
  M1. `/e2e` : vert, socle + 1 scénario. Mobile : 2 verts. Angular : 3 verts. Parité verte, aucun flaky.
- **Sonar** : Quality Gate OK. new_coverage 92,4 % puis 100 % après 3 tests ajoutés (`24afa3c4`). Projet : couverture
  97,4 %, bugs 11, vulnérabilités 4, smells 9, duplication 0,3 %, notes C/D/A. Phase 2 non jouée (dette hors module).
- **Arbitrage ouvert (au merge)** : `PatientContactPublisher` crée ou enrichit encore un contact à partir d'une
  identité refusée. La forge recommande le même contrôle d'identité sûre, dans une task de suivi.
- **Limites** :
  - les deux clients cachent « changer / détacher » pour un document porteur d'INS intégré à la main ;
  - un document de la file intégré à la main dans la fiche de sa propre INS ne peut plus en être détaché ;
  - `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` est instable
    (rouge une fois, aussi sur `origin/develop`, puis vert), hors périmètre.
- **Préventions** :
  - `conventions/csharp.md` : `piece-associee-par-appariement-univoque`, `jamais-de-date-deduite-du-nir`,
    `rattachement-automatique-identite-sure` ;
  - `conventions/angular.md` : `reponse-verifiee-contre-l-objet-affiche`, `date-sans-heure-sans-new-date`,
    `jsdoc/require-jsdoc` (17 occurrences, `nx lint mss-e2e` après tout code du support e2e) ;
  - `conventions/e2e.md` : trou du filet E2E-PATIENT-005.
- **Outillage** : récidive du défaut de task-467. `Tools/azdo/pr.sh` (`pr.py truncate`) compte en points de code, et
  Azure DevOps a refusé le corps en 400. La PR Angular porte un corps compact (2 750 unités UTF-16). Le correctif
  reste à faire par une task du plan de contrôle.

### v0.2 — task-467 : biologie, l'anomalie du laboratoire n'est jamais perdue (api-mail, client-angular, client-mobile)

- **État** : `done`. PR ouvertes le 2026-12-14, en attente du merge humain (HAG). Couloir `forge-1`. Deux reprises :
  - passage 1 de la revue anticipée : CHANGES REQUESTED (B1, S1 à S4) ;
  - passage 2 : CHANGES REQUESTED (N1, N2, S5) ;
  - passage 3 : APPROVED (api-mail `8b520bd4`, client-angular `4ab8e315`, client-mobile `e80b1406`) ;
  - validation finale : APPROVED sur le diff `/sonar` (`ded483ab`) et `/lint-angular` (`61c64503`).
  - recette humaine du 2026-12-15 : **ko**, deux retours.
    - R1 : un `AA` hors bornes s'affichait orange sur weda2.
    - R2 : retirer l'escalade par l'écart aux bornes (décision humaine).
  - reprise 3 : `biology-value` (weda2) lit la gravité du seul code (`flagSeverity`) ; un verrou unitaire est posé côté mobile ; nouveau scénario E2E-BIO-009 v1 sur les deux clients, avec le seed `cr-bio-critique-hors-bornes` ;
  - passage 6 : CHANGES REQUESTED (B1 : le compte fixe d'E2E-SEARCH-008 weda2 était cassé par le nouveau seed) ;
  - reprise 4 : E2E-SEARCH-008 v2 compte 5 lignes, nouveau compte rendu visible ;
  - passage 7 : APPROVED (api-mail `b7be4f44`, client-angular `500079e2`, client-mobile `ed78a81`) ;
  - validation finale : APPROVED. PR mises à jour le 2026-12-15, sans nouvelle PR. Quatre reprises au total.
- **Origine** : audit du 2026-11-12/13. Trois agents (« données, audit, IA », « bugs Angular », « bugs mobile ») ont relevé le même trou : un code hors de la liste fermée `L/A/H/LL/AA/HH`, ou d'une autre casse, rendait `IsFlagged = false`.
- **Décision humaine du 2026-11-13** : un code inconnu n'est pas signalé. Il est compté par la métrique `mssante_biology_unknown_interpretation_codes_total` : étiquette bornée `[A-Z<>]{1,16}`, sinon `other`, et aucune donnée de santé.
- **PR** :
  - api-mail [#401](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/401) ;
  - client-mobile [#148](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/148) ;
  - client-angular [!12452](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12452), cible `feature/nova-mss-weda-integration`.

  Les trois portent le label `awaiting-human-merge`. Merger api-mail d'abord (règle 11). `dtos-mss` n'est pas touché. `contract_impact.py` : aucun impact pour api-mcp, client-mobile ni client-angular.
- **Correctifs** :
  - **api-mail**
    - Commits : `082db894`, `15fe06f4`, `7abae5df`, simplify `6e45e37d`, reprise `8b520bd4`, Sonar `ded483ab`.
    - `BiologyInterpretation` porte la règle unique : codes de la table HL7 0078 (`L H LL HH LU HU A AA < >`), après trim et majuscules ; critiques `LL HH AA` ; `ReadReceived` à l'ingestion CDA et HPRIM.
    - Le prédicat « document actif » (`ActiveMedicalDocuments`) s'applique à la biologie d'une fiche, au widget, à `pending-summary`, à `PendingReportsAsync` (compteurs de travail, messages en retard) et aux documents signalés d'un dossier.
    - Le widget des anormaux non lus donne une entrée par (message, patient), triée critique d'abord puis par date avant la coupe.
    - Un acquittement hors énumération est refusé en 400 `ProblemDetails`, sans ligne ni trace.
  - **client-angular**
    - Commits : `51042e24`, simplify `26205c97`, reprises `ab882544` et `4ab8e315`, lint `61c64503`.
    - `BiologyValueComponent` (entrée `flagged`), la frise, `mail-header` (`isAbnormalBio` / `getBioLevel` sur `isFlagged`) lisent le signalement du serveur. Le code ne sert plus qu'au sens et à la gravité (`flagSeverity`).
    - Le widget, la tuile et la puce ont un état « Indisponible » / « Réessayer ». L'échec d'un acquittement est affiché et la note conservée.
  - **client-mobile**
    - Commits : `3b521d8`, simplify `6d32dfc`, reprises `c8845d3` et `e80b140`.
    - Même lecture d'`isFlagged` dans la frise, `biology.component` `level()` et `mail-header`. Norme à une borne. Échec d'acquittement rétabli et affiché.
- **Tests** :
  - Intégration (règle 1b) : `LaboratoryFlagsEndToEndTests` (7) et `FolderOperationsEndToEndTests.LaboratoryFlags` (2, dont la file en attente lue par les compteurs de travail, la liste en retard et `lastAction=none`). Tous ont été vus rouges, sur le code d'avant ou par mutation.
  - Suite api-mail (`8b520bd4`) : domaine 388, infra 750, api 1460, application 4568, intégration 1504, 0 échec.
  - Mobile : 2341/2341. Web : `nx test weda2` et `nx test mss-lib` verts.
- **E2E** :
  - E2E-BIO-008 v1 a été ajouté, mobile et angular requis. Il a été vu rouge sur les deux clients avec « > » retiré des codes signalés.
  - E2E-BIO-001 passe en v4 (compte de la puce relu du serveur) et E2E-SEARCH-008 en v2.
  - `/e2e` : vert. Socle + 3 scénarios. Mobile : 3 verts. Angular : 5 verts dont 2 flaky (`socket hang up` du proxy weda2 en montage commun). Parité verte. Divergence ouverte : E2E-SEARCH-008 [mobile], task-451.
- **Sonar** : Quality Gate OK, `new_violations` 0, 100 % des lignes et conditions modifiées couvertes. Projet : couverture 97,4 %, bugs 11, vulnérabilités 4, smells 9, duplication 0,3 %, notes C/D/A.
- **Arbitrages ouverts (au merge)** :
  - les lignes stockées avant le correctif gardent `IsFlagged=false` (task de reprise des données recommandée) ;
  - les badges de ligne de liste (`EnrichWithBiologyAcksAsync`, `GetMailProgressAsync`) restent hors du prédicat ;
  - un doublon dont l'original est à la Corbeille sort de la file « à acquitter ».
- **Limites** :
  - mobile : la flèche du tableau et l'icône d'en-tête ne connaissent que `L/LL/H/HH` ;
  - `isCriticalBio` (`mail-header`, web et mobile) compare le code sans le normaliser. Cet écart existait avant la task.
- **Préventions** :
  - `conventions/csharp.md` : `anomalie-biologie-lue-par-biologyinterpretation`, cardinalité bornée des métriques, files internes sous le prédicat ;
  - `conventions/angular.md` : `panne-jamais-rendue-comme-vide`, `signalement-lu-du-serveur` (2 occurrences) ;
  - `conventions/e2e.md` : trou du filet E2E-BIO-008, récidives `precondition-du-negatif` et `preuve-par-mutation`, registre des flaky (E2E-BIO-001 v4, E2E-SEARCH-008 v2 sur Angular).
- **Outillage** : `Tools/azdo/pr.sh` a refusé le corps complet, parce que `truncate` compte en caractères Python alors qu'Azure DevOps compte en unités UTF-16 (4 001 > 4 000). La PR Angular porte donc un corps abrégé. Le correctif est à faire par une task du plan de contrôle.

---

## Annexe A — Cartographie des briques applicatives

*À compléter au fil des tasks.*

---

## Annexe B — Inventaire fonctionnel daté

*À compléter.*

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | État | Repos | Apport |
|---|---|---|---|
| task-467 | archived (PR api-mail #401, mobile #148, angular !12452) | api-mail, client-angular, client-mobile | Biologie : l'anomalie du laboratoire n'est jamais perdue — règle unique HL7 0078, gravité du seul code du laboratoire, documents actifs seulement, panne visible |
| task-468 | archived (PR api-mail #402, mobile #149, angular !12453) | api-mail, client-angular, client-mobile | HPRIM et INS : chaque document au bon patient — PDF par appariement univoque, dates bornées, rattachement automatique sur identité sûre, aucune date déduite de l'INS |
| task-469 | archived (PR api-mail #403, mobile #150, angular !12454) | api-mail, client-mobile, client-angular | Rédaction sans script : citations, brouillons, modèles, signatures — assainissement serveur à l'écriture et à la lecture, saisie contrôlée, citation échappée, éditeur assaini, CSP mobile |
| task-470 | archived (PR api-mail #413, mobile #157, angular !12564) | api-mail, client-angular, client-mobile | Pièces jointes et contenus distants : types en liste blanche et aperçus typés, PDF par identifiant de pièce, copies plafonnées, assainisseur par liste blanche (profondeur et taille bornées), contenus distants décidés sur l'URL analysée, liens mobiles et de l'assistant isolés, export CSV neutralisé ; scénarios E2E-DETAIL-007 et E2E-ATTACH-003 |
| task-471 | archived (PR api-mail #408, mobile #154) | api-mail, client-mobile | Accès à l'API : audience, `azp` et type du jeton exigés, `?token=` limité aux flux SSE, flux fermés à l'échéance et en échec fermé, journaux sans adresse (pseudonymes, `OfKey` sur les clés composées), clés de session attachées à la personne, en-têtes transférés des seuls proxys déclarés ; flux mobiles rouverts avec le jeton frais |
| task-472 | archived (reprise 3 après la recette du 2026-12-16 : synchronisation avec develop ; PR api-mail #412) | api-mail | Règle 14 : chaque personne son accès, chaque acte sa trace exacte — connexions de fond, plafond de sessions, préférences, réglages et signatures par personne ; journal sans perte (quarantaine), patient et acte système dans la trace ; recherches échappées, bornées et tracées ; lecture du journal bornée, rétention garantie |
| task-473 | archived (PR #394 mergée) | api-mail | Envoi et synchronisation : jamais deux fois, jamais perdu |
| task-474 | archived (PR api-mail #409) | api-mail | Entrées bornées, erreurs propres, assistant IA borné : envoi validé avant le MIME, contacts stockés tels que saisis (migration de décodage), pages et listes bornées, erreurs typées sans fuite, chemins de dossier limités à l'espace personnel, contenu des mails hors du message système de l'IA |
| task-476 | archived (PR mobile #156, api-mail #411) | client-mobile, api-mail | Mobile : une liste montre ce qui existe, une panne se voit — recherche à liste propre, réponses vérifiées contre l'affiché, pannes « Indisponible », flux rouverts à la reprise, écritures détachées de la page, envoi hors ligne « non parti » ; scénario E2E-SEARCH-016 |
| task-537 | archived (PR api-mail #415, mobile #159, angular !12576) | api-mail, client-mobile, client-angular | Nuit e2e du 2026-12-16 : E2E-BIO-008 v2 pose lui-même le « non lu » qu'il lit, E2E-BIO-002 v2 compte au serveur, INS de fixture à clé juste gardées par un test, intégration `abnormal-unread` sous NIR de production |
| task-541 | archived (PR angular !12616) | client-angular | Nuit e2e du 2026-12-17 : clé de session du harnais weda2 alignée sur `ProxySessionPoolKey.Derive` (personne + session, task-471) ; E2E-SESSION-001/002/003 vus rouges puis verts |
| task-538 | archived (PR api-mail #414, mobile #158, angular !12571) | api-mail, client-mobile, client-angular | Recherche de patients : deux lettres au moins sur les deux clients, indication sans erreur, panne qui n'arrête jamais la recherche suivante ; scénario E2E-PATIENT-006 |
| task-530 | archived (PR api-mail #404, dtos-mss #83) | api-mail, dtos-mss | Routes de diagnostic IA supprimées avec le code rattaché et `ManagementDtos` ; client-blazor sorti du périmètre (décision B), task séparée à ouvrir |
| task-638 | archived (PR dtos-mss #88, api-mail #470, mobile #177, angular !13155) | api-mail, dtos-mss, client-mobile, client-angular | Résultats anormaux : documents sans patient rattaché et doublons non confirmés visibles, message ouvert depuis le bloc web ; scénario E2E-BIO-012 |
| task-477 | abandonnée (2026-12-13) | client-mobile, client-angular, api-mail | Mobile : session, stockage et écran protégés |
