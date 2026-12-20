# E018 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, backlog, dette.
> Vue produit : [E018-filet-de-non-regression-fonctionnel.md](E018-filet-de-non-regression-fonctionnel.md).
> **Dernière mise à jour** : 2026-12-20 (v1.6)

---

## Historique détaillé des changelogs

### v1.0 — Filet e2e headless client-mobile, backend e2e et catalogue de scénarios — task-345

- **Task** : task-345, statut `archived` (mergée le 2026-09-29).
- **PRs** : `api-mail` #259 et `client-mobile` #81, label `awaiting-human-merge`, branche
  `feat/task-345-filet-e2e-headless-mobile`.
- **Backend e2e (api-mail)** :
  - Profil AppHost `https-e2e` (`MSS_E2E=true`), résolu par `src/AppHost/E2eProfile.cs`.
  - La clé `MSS_E2E_BYPASS_KEY` est obligatoire et n'a aucune valeur par défaut.
  - Le profil est exclusif du profil `MSS_LOADTEST` et utilise le registre dédié `mss_registry_e2e`.
  - Dovecot et GreenMail sont factorisés avec le banc de charge (`AddBenchDovecot` / `AddBenchGreenMail`), sans volume.
  - Relais SMTP→IMAP `e2e-relay`, déclaré par chemin : les autres profils ne compilent pas l'outillage.
  - `MSS_E2E_PASSWORD` retiré, car la passdb statique de Dovecot ne suivait pas une surcharge.
- **Outillage `tests/mss.mail.e2e`** : sous-commandes `reset`, `seed`, `relay` et `parity`.
  - Codes retour : 0 succès, 1 échec vérifié, 2 outillage ou interruption.
  - Seed déterministe (`E2eSeedPlan`) : 7 messages, dont le CR de biologie TSH du corpus ANS, un dossier Archive et un contact.
  - Le seed relit tout ce qu'il écrit : boîte sélectionnable, CR servi par la base avec son document CDA.
  - Le seed liste les dossiers avant l'enrichissement, pour contourner la génération UIDVALIDITY 0 d'`AddNewMail` (même remède que la chauffe du banc, `f209ce8`).
- **Catalogue** : `Api/Mail/e2e/scenarios.yml` contient 25 scénarios `E2E-{DOMAINE}-{NNN}`, requis pour `mobile` et `angular`.
  - 3 scénarios sont en `mode: humain` : CONTACT-001, AUTH-001 et AUTH-002.
  - Le chargement est strict. Depuis la 2e review, il refuse aussi un scénario muet sur un client du catalogue.
  - Le contrôle de parité confronte ce catalogue au rapport Playwright **exécuté** et produit une matrice Markdown.
- **Client-mobile** : la commande `npm run e2e:headless` lance l'orchestrateur `e2e/headless/run.mjs`, qui enchaîne :
  pré-vol → build → `ng serve` (proxy e2e) → reset → AppHost → seed → Playwright → parité → démontage.
  - Le projet Playwright `headless` utilise le canal `chrome`, sans vidéo, avec 1 retry (un flaky reste visible).
  - La session est simulée dans le stockage du navigateur. Les en-têtes du bypass ne visent que l'origine de l'app.
  - Aucune occurrence du bypass sous `src/`.
- **Défauts produit corrigés** (test rouge d'abord) :
  - `EmailBuildingService.MapHeaderFields` pose maintenant `AttachmentCount`, ce qui rétablit le badge trombone sur la liste servie par IMAP.
  - La page inbox ferme le menu des dossiers après un choix.
- **Reviews** : 2 CHANGES REQUESTED, puis APPROVED au 3e passage.
  - Démontage : il ne retire que les conteneurs apparus pendant le run, et échoue fermé si `docker ps -a` échoue.
  - Signaux gérés : SIGTERM, SIGHUP et SIGBREAK.
  - 15 parcours durcis. Lu, flag et acquittement bio sont désormais relus du serveur, car l'UI est optimiste.
- **Preuve par mutation** : 12 no-ops plantés dans `MssApiService` font échouer exactement les 10 parcours visés.
  - Les no-ops portent sur les suppressions (contact, signature, groupe, dossier, mail, brouillon), l'acquittement et les statuts lu/non-lu/flag.
  - Ensuite, **22/22 verts deux fois de suite**, 0 flaky, parité verte, environ 3 min par run.
  - `docker ps -a` est identique avant et après chacun des 7 runs.
- **Tests** : api-mail 5 849 verts (16 ignorés préexistants), client-mobile 947/947.
- **Sonar** : Quality Gate OK, new_coverage 98,3 %, 0 finding sur les lignes de la branche (1 CA1859 corrigé).
- **Limites et constats routés au PO** :
  - `MailPendingDeleteService` ne vide pas sa file au déchargement de la page : une suppression est perdue si l'app est rechargée dans les 6 s.
  - `AddNewMail` estampille la génération 0 sans le signaler.
  - `AttachmentCount` n'est pas posé par `BackgroundEnrichmentProcessor.cs:314` ni `MailRepository.cs:3295`.
  - `SentDate` utilise `LocalDateTime` (famille AUD-28).
  - « Aucun contenu disponible » s'affiche pendant le chargement du détail.
  - DOD « run vert réseau Internet coupé » reportée au test humain.

### v1.1 — Filet e2e headless client-angular (module messagerie de weda2) — task-346

- **Task** : task-346, statut `archived` (mergée le 2026-09-29 ; code Angular à pousser sur TFS par l'humain).
- **PRs** :
  - `api-mail` #260, label `awaiting-human-merge` : documentation seulement, `e2e/README.md` et commentaires dans `scenarios.yml`.
  - `client-angular` : **code-only**. L'humain commite et pousse vers TFS sur `feature/nova-rewriting-mss` ; liste des fichiers dans le task file.
- **Projet Nx `mss-e2e`** : `Client/Angular/front/e2e/mss-e2e/`, tags `scope:mss` et `type:e2e`, cibles `e2e` et `lint`.
  - Placé **hors d'`apps/` et `libs/`** : aucune occurrence du bypass dans le code applicatif.
  - `@playwright/test` 1.61.1 en devDependency ; `tsconfig.json` racine avec `include` étendu à `e2e/**/*.ts`.
  - Commande `npm run e2e:mss`.
- **`run.mjs`** : délègue le backend e2e au mode `--serve-only` de `Client/Mobile/e2e/headless/run.mjs` (task-345), sans duplication.
  - Sert weda2 en HTTPS `:4200`, avec le proxy `/api` → `:5052` qui évite le contenu mixte.
  - Contrôle la parité sur la colonne `angular`.
  - Démonte par `STOP` : attente synchrone par `process.kill(pid, 0)`, car la boucle d'événements est bloquée.
  - Purge les `session.env` et `STOP` périmés ; sort en code 2 si Playwright ne produit aucun rapport.
- **Auth simulée** (`support/session.ts`) :
  - faux psc-auth-proxy : `/auth/login` en 302 vers `/authentication?code&state`, puis `POST /auth/token` rend un JWT `alg: none` qui recopie le `nonce` ;
  - en-têtes CORS sur les réponses simulées, car le proxy est appelé en cross-origin avec `withCredentials` ;
  - `assets/config.json` surchargé (`mssApiUrl` = origine) ;
  - back weda `:7249` en 204 ; hôtes extérieurs coupés ; en-têtes du bypass sur `origine/api/**` seulement.
- **Navigation** (`support/weda.ts`) : `pushState` + `popstate`, car weda2 ne persiste pas ses jetons.
  - `openFolder` attend la fin du chargement (`.mail-list-loading` à zéro) ;
  - états optimistes relus du serveur : réponse de l'appel, puis rechargement.
- **Couverture** : 22 scénarios `angular: requis` en `mode: headless`, aucun reclassement.
  - Réalisations weda2 notées en commentaire dans le catalogue, sans montée de version : INBOX-001 (filtres Tous / Non lus / Lus) et SETTINGS-002 (vue conversation dans les Paramètres).
- **Preuves** — 10 no-ops dans `libs/mss`, en deux lots, font échouer exactement les 10 parcours visés :
  - lot 1 : `updateReadStatus`, `updateFlagStatus`, `recordBiologyAck`, `deleteSignature`, `deleteContact`, `deleteFolder` ;
  - lot 2 : `deleteDraft`, `deleteSignature`, `semanticSearch`, `togglePlainText`.
- **Résultats** : **22/22 verts deux fois de suite**, 0 flaky, environ 2 min 30 par run ; `docker ps -a` identique avant et après chaque run.
  - Matrice de parité mobile × Angular **verte sur les deux colonnes**.
- **Tests** : api-mail 5 849 verts (16 ignorés préexistants) ; Angular `npm ci`, build et tests verts (11 projets, 131 fichiers) ; lint `scope:mss` 0 erreur.
- **Revue** : 1 CHANGES REQUESTED, 5 bloquants corrigés, puis APPROVED.
  - Bloquants : verts lus pendant un chargement, `session.env` périmé, recherche non ouverte, corps non vérifié, écarts absents du catalogue.
  - Suggestions restantes : protéger le `finally` de SETTINGS-001/002 ; attendre `.mail-list-empty` dans Brouillons.
- **Constat PO** : weda2 ne conserve pas sa session d'un rechargement à l'autre, chaque rechargement repasse par le login PSC. Suppression de mail différée de 6 s, comme sur le mobile.

### v1.2 — Étape `/e2e` bloquante dans la chaîne autonome, porte `gate` — task-347

- **Task** : task-347, statut `archived` (mergée le 2026-09-29, `f8e3bef0`).
- **PRs** : `api-mail` #262, label `awaiting-human-merge`, branche `feat/task-347-etape-e2e-bloquante`. Plan de contrôle poussé sur `develop` sans PR (règle 5), `bad1a7a` puis `b44830c`.
- **Chaîne** : `/start → /develop → /sonar → /lint-angular → /lint-mobile → /e2e → /review → /tech-writer`.
  - `/verify-visual` **sort de la chaîne** (décision humaine) : 66 logs, jamais bloquant, outillage absent depuis environ task-274. Il reste disponible à la demande.
- **Étape `/e2e`** (`agents/e2e.md`, `.claude/commands/e2e.md`) :
  - voie mobile si `api-mail`, `client-mobile` ou `dtos-mss` est touché ; voie Angular si `api-mail`, `client-angular` ou `dtos-mss` est touché ;
  - un client non touché est **listé** (`playwright test --list`), sans être rejoué ;
  - bloquante sans exemption ; seul l'humain pose une quarantaine (tag `@quarantaine` + annotation citant la task) ;
  - la porte qui sort en 2 (outillage) bloque aussi ; démontage vérifié ; mesure `--kind e2e`.
- **Double verrou** : `/review` refuse d'ouvrir une PR sans `## E2E log` vert quand une voie est touchée, et recopie le log dans chaque PR (`## Parcours e2e`).
- **Porte `gate`** (`tests/mss.mail.e2e/Parity/E2eGate.cs`) : codes 0 vert, 1 rouge, 2 outillage.
  - Bloque sur un écart de parité, un test rouge hors quarantaine, ou une quarantaine sans `task-NNN`.
  - Liste sans bloquer les flaky, les quarantaines et les divergences (y compris « à retirer »).
  - Valide ses entrées : au moins un rapport exécuté, et un listing qui ne contient aucun test joué.
- **Parité** : état `Listed` (📋) ; divergences temporaires au catalogue (`divergences: { client: { raison, tache } }`), limitées à un client requis, qui tolèrent une version périmée ou un test absent pour ce client seul.
- **Règle d'or** « la forge s'améliore toujours », gravée en tête de CLAUDE.md :
  - `conventions/e2e.md` : 10 conventions, registres des flaky, des quarantaines et des trous du filet ;
  - `/develop` Step 6b : lecture des conventions, catalogue avant les tests, preuve par mutation ;
  - `/review` : section « Amélioration continue » au rapport ; `/po` : clause de DOD e2e et ligne « trou du filet ».
- **Preuves** (tasks jetables 990 à 992, supprimées ensuite) :
  - skip mesuré ;
  - régression (filtre « Non lus » cassé) : E2E-INBOX-001 rouge, chaîne arrêtée, aucune PR ;
  - parité (catalogue v2, seul le mobile suit) : `[angular] StaleVersion`, chaîne arrêtée.
- **Tests** : api-mail 5 872 verts (16 ignorés préexistants), dont 17 tests de porte.
- **Sonar** : Quality Gate OK, new_coverage 98,3 %, 0 finding sur la branche.
- **Revue** : 1 CHANGES REQUESTED (porte verte sans rapport, listing masquant des rouges, tolérance non testée), corrigé dans `040862b6`, puis APPROVED.
- **`/e2e` du cycle** : mobile 22/22 ; Angular 21 + **1 flaky** (E2E-FOLDER-001, 1re occurrence, inscrite au registre) ; parité verte ; aucune quarantaine ni divergence.

#### Matrice de parité — source task-347, 2026-09-29

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ⚠️ flaky | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-CONTACT-001 | 1 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 1 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-BIO-001 | 1 | headless | Acquitter un compte rendu de biologie | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SEARCH-001 | 1 | headless | Rechercher un message et ouvrir la recherche avancée | ✅ | ✅ |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 1 | headless | Créer puis supprimer un contact | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- **Reporté** : la répétition sur une task mobile réelle (DOD), jouée après le merge de #262.

---

### v1.3 — Les deux voies e2e sur un seul montage, jouées en même temps — task-519

- **Task** : task-519, statut `done` (PR ouvertes le 2026-12-11, en attente du merge humain).
- **PRs** (une seule US, à merger ensemble, règle 11) : `api-mail` https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/396 ; `client-mobile` https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/145 ; `client-angular` (Azure
  DevOps, cible `feature/nova-mss-weda-integration`) https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12386. Label `awaiting-human-merge`. Branche
  `feat/task-519-e2e-voies-mobile-et-angular-en-parallele`.
- **Conception** : un backend e2e, deux voies isolées par les données.
  - `E2eSeedPlan.E2eLane` : `MobileLane` (identités historiques, index 9001-9003) et `AngularLane` (`praticien.weda@`,
    `cabinet.weda@`, `nouvelle.weda@`, `delegataire.weda@`, index 9011-9013), même contenu, aucune adresse, aucun RPPS
    ni sub PSC en commun.
  - Seed par voie (`E2eLaneSeed`), un manifeste par voie (`seed-manifest.json`, `seed-manifest-angular.json`, champ
    `lane`). Le reset couvre les bases des deux voies, et elles seules.
  - L'outillage lancé par les suites (`deliver`, `folder`, `message`) exige `E2E_LANE`. Chaque suite a une garde
    `SUITE_LANE`, et son « autre appareil » un `Client-Session-Id` suffixé par la voie.
  - `npm run e2e:headless:all` (`Client/Mobile/e2e/headless/run.mjs --with-angular`) monte une fois et lance
    l'orchestrateur Angular (`run.mjs --backend-session`). Deux verdicts, deux `summary.json` (avec `phases`), sortie
    sur le pire des deux. Montage en échec : `session-angular.env.failed`. Suites jouées par `spawn` asynchrone : un
    signal démonte tout pendant la suite. Délai de la voie Angular : 120 min (`E2E_ANGULAR_TIMEOUT_MIN`). Ports 4200
    et 47399 contrôlés au pré-vol et après le démontage.
- **Mesures** : poste, 3 runs concurrents à 1 043, 1 055 et 1 096 s contre 1 945 et 1 956 s en séquentiel (−46 %),
  0 rouge, 2 flaky au total. forge-1 (Linux) : environ 54 min contre 82 min sur `develop` en séquentiel (−33 %), avec
  le couloir chargé.
- **Défauts trouvés en route, et leur prévention** (`conventions/e2e.md`) :
  - `identifiant-fige-partage-entre-voies` : 32 rouges mobiles en 409 au premier run concurrent ;
  - `attendre-le-rendu-apres-la-reponse`, occurrence 3 : helper « Pour moi » de weda2, rouge 4/4 sur la VM ;
  - `orchestrateur-sourd-aux-signaux` : B1 de la revue, weda2 survivant sous Linux.
- **Preuves** : mutations M1 à M6, gardes de voie vues rouges, `AToolProcessWithoutLane_IsRefused` vu rouge. Pour B1,
  SIGTERM sur forge-1 : l'ancien code laisse 4200 tenu ; le nouveau sort en 65 s, sans reste.
- **Tests** : api-mail domain 388, application 4 495, infrastructure 750, api 1 446, intégration 1 471 (17 ignorés) ;
  client-mobile Karma 2 323 ; client-angular build et `npm test` verts.
- **Sonar** : Quality Gate OK, new_coverage 95,7 %, 0 constat (code de tests et d'outillage).
- **Revue** : passage 1 CHANGES REQUESTED (B1, S1 à S4) ; reprise 1 ; passage 2 APPROVED. Suggestions S5 à S8 portées
  dans les PR.
- **`/e2e` du cycle** : voies jouées une à une selon le playbook en vigueur : mobile 91/91, angular 115/115, 0 flaky,
  parité verte. La quarantaine d'E2E-COMPOSE-002 (task-350 archivée, 63 jours) est à retirer.
- **Reporté après le merge** (« Mode d'exécution » de la task, règle d'or 7) : `lane_cache.py` par voie (dont le rejeu
  d'un code 2), bascule d'`agents/e2e.md`, de `.claude/commands/e2e.md` et de `CLAUDE.md`, mesure après sur les
  5 premières tasks à deux voies.

#### Matrice de parité — source task-519, 2026-12-11

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 2 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-CONV-004 | 1 | headless | En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 2 | headless | La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| E2E-SETTINGS-007 | 1 | headless | Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
| E2E-WEDA-004 | 1 | headless | Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | ✅ | — |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

- **Quarantaines** : E2E-COMPOSE-002 (angular, task-350 archivée) — verte, à retirer.
- **Divergences ouvertes** (9, mobile) : E2E-SEARCH-001, 004, 005, 006, 007, 009 (task-450) ; E2E-SEARCH-008, 010, 012
  (task-451). Ni task-450 ni task-451 n'existent au plan de contrôle : à rédiger par `/po`.
- **Flaky** : aucun.

---

### v1.4 — Suites complètes nocturnes — task-527

Le plan de contrôle exécute les voies mobile puis Angular sur les branches de référence.
La dernière nuit complète rouge bloque la fusion. La tâche est archivée, avec première nuit verte à confirmer.

### v1.5 — Socle et ajouts par tâche — task-528

La branche `feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique` associe le catalogue et la porte
de 1326dcfd aux lanceurs mobile fc51f976 et Angular 1678d7c6. Le plan de contrôle f23a5e37 retire
le lot. L’empreinte inclut le socle et les identifiants ajoutés ou de version supérieure à origin/develop.
Le scénario temporaire E2E-PROBE-528 a fait échouer la porte puis l’a franchie après correction.
La qualification simultanée a duré 69 s. Après correction JSDoc, seule la voie Angular a été rejouée.
La comparaison sur cinq tâches reste à effectuer.

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/399
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/146
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12393

Label `awaiting-human-merge`. Fusion humaine coordonnée des trois PR avant la prochaine tâche E2E.

#### Matrice de parité — source task-528, 2026-12-13

Aucun flaky, aucune quarantaine et aucune divergence dans le périmètre joué.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

---

### v1.6 — Numérotation des questions dans le faux fournisseur IA — task-581

[PR api-mail #424](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424), mergée le 20 décembre 2026 sur `develop` par le squash `56088339`, après la validation humaine.

- `tests/mss.mail.e2e/FakeAi/FakeAiScript.cs` reconnaît les délimiteurs de `UntrustedMailContext` après le message système. Le contexte ne déclenche ni une classification ni un résumé et ne compte plus comme une question. Aucun changement de production, de contrat ou de catalogue.
- `tests/mss.mail.api.tests/E2e/FakeAiTests.cs` reproduit le décalage sur deux tours et la confusion avec une consigne. Les deux tests ont échoué avant correction. Les 13 tests du double passent ensuite.
- Suite complète et Release avec couverture, 9 332 réussites et 19 tests ignorés par passage vert. Collision aléatoire d’UID hors diff au premier passage Debug, absente aux rejeux. Sonar OK, aucune anomalie nouvelle, couverture du nouveau code de 97,6 à 98,0 % sur la période Sonar.
- Complément ciblé hors socle, E2E-AI-001 et E2E-AI-002 v1 rouges avant correction, puis verts sur mobile et Angular sans nouvel essai. La convention e2e prescrit leur rejeu lors de tout changement de forme des demandes au fournisseur IA.

#### Matrice de parité — source task-581, 2026-12-20

Aucun flaky, aucune quarantaine et aucune divergence sur le périmètre joué.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Emplacement | Rôle |
|---|---|---|
| Profil AppHost e2e | `Api/Mail/src/AppHost/E2eProfile.cs`, `AppHost.cs` | Backend du filet (Dovecot, GreenMail, relais, registre dédié, clé de bypass) |
| Outillage e2e | `Api/Mail/tests/mss.mail.e2e/` | Reset, seed, relais, contrôle de parité |
| Plan de seed | `Api/Mail/tests/mss.mail.testing.shared/E2eSeedPlan.cs` | Jeu de données déterministe, partagé seed et tests |
| Catalogue | `Api/Mail/e2e/scenarios.yml`, `Api/Mail/e2e/README.md` | Référence commune des scénarios, divergences temporaires |
| Porte `gate` | `Api/Mail/tests/mss.mail.e2e/Parity/E2eGate.cs`, `ParityCheck.cs`, `Program.cs` | Verdict unique de `/e2e` et corps du `## E2E log` |
| Étape `/e2e` | `agents/e2e.md`, `.claude/commands/e2e.md`, `conventions/e2e.md` | Filet bloquant de la chaîne, registres flaky / quarantaines / trous du filet |
| Orchestrateur | `Client/Mobile/e2e/headless/run.mjs` | Run headless de bout en bout, démontage |
| Voies e2e | `Api/Mail/tests/mss.mail.testing.shared/E2eSeedPlan.cs` (`E2eLane`), `tests/mss.mail.e2e/E2eSeed.cs` (`E2eLaneSeed`) | Un jeu d'identités, un seed et un manifeste par voie ; `E2E_LANE` exigée par l'outillage des suites |
| Montage partagé | `Client/Mobile/e2e/headless/run.mjs --with-angular`, `Client/Angular/front/e2e/mss-e2e/run.mjs --backend-session` | Deux suites en même temps sur un montage, deux verdicts, démontage commun |
| Suite mobile | `Client/Mobile/e2e/specs/functional.spec.ts`, `e2e/support/*` | Parcours taggés `@E2E-…` + annotation `version` |
| Suite web (weda2) | `Client/Angular/front/e2e/mss-e2e/` (`specs/functional.e2e.ts`, `support/{session,weda,fixtures}.ts`, `run.mjs`) | Mêmes parcours ; auth simulée dans Playwright ; backend via l'orchestrateur mobile |

---

## Annexe B — Inventaire fonctionnel (2026-12-20)

- 141 scénarios au catalogue, dont trois manuels. Neuf divergences de recherche restent déclarées sur mobile. Les suites complètes sont réservées à la nuit.
- Socle exécuté sur les deux clients, un test mobile et deux tests Angular. Deux scénarios IA supplémentaires joués sur chaque voie.
- Les deux voies partagent le montage par tâche et utilisent des montages successifs la nuit.

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | Statut | Contribution | RGs |
|---|---|---|---|
| task-345 | archived (mergée) | Backend e2e, outillage, catalogue, filet mobile headless | RG-E018-01, 02, 03 (mobile), 04 |
| task-346 | archived (mergée ; Angular à pousser sur TFS) | Filet web weda2 sur le même backend et le même catalogue | RG-E018-03 (web) |
| task-347 | archived (mergée) | Étape `/e2e` bloquante, porte `gate`, clause de DOD, règle d'or | RG-E018-03 (contrôle continu), 05 |
| task-519 | archived (mergée) | Deux voies e2e sur un seul montage, jouées en même temps ; une identité par voie | — |
| task-527 | archived | Contrôle nocturne complet et refus de fusion après une nuit rouge | — |
| task-528 | archived | Socle et scénarios ajoutés ou versionnés par tâche, retrait du lot | RG-E018-03, 05 |
| task-581 | archived (mergée) | Numérotation des questions du dialogue IA et contrôle ciblé sur les deux clients | — |
