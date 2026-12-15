# todo-task-467.md — Biologie : l'anomalie du laboratoire n'est jamais perdue

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-1
**Reprises**: 4
**Dependencies**: aucune
**Epic**: E025
**EpicTitle**: Audit 2026-11 : sécurité et fiabilité
**Priorité**: EPIC E025, issue de l'audit de sécurité et de bugs du 2026-11-12/13, validée par l'humain le
2026-11-13. **Première du lot** : c'est le risque patient le plus direct. Elle touche le dépôt d'acquittements
(`BiologyAckRepository`) comme task-466 : si task-466 passe d'abord, partir de son `develop`.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « données, audit, IA », « bugs Angular », « bugs
> mobile »). Trois audits indépendants ont relevé le même trou : un code de laboratoire hors de la liste fermée du
> serveur n'est signalé nulle part. Constats relus dans le code par l'orchestrateur le 2026-11-13.

## Ce qui est établi

Lecture du code au 2026-11-13 :

- **Liste fermée, sensible à la casse.** `Application/Helpers/BiologyInterpretation.cs:10-14` ne reconnaît que
  `L`, `A`, `H`, `LL`, `AA`, `HH`, comparés tels quels. Un code HL7 `<` ou `>` (hors échelle de mesure), `LU`, `HU`,
  ou un `h` / `H ` venu d'un CDA (`CdaParsingService`, code brut ni rogné ni mis en majuscules) rend
  `IsFlagged = false` : ni widget des anormaux, ni « à acquitter », ni `HasAbnormalBiology`.
- **Deux règles divergentes.** L'assistant IA juge « anormal » tout code non vide différent de `N`
  (`AiConversationService.cs:511-512` et `:527`) : il dit « anormal » pour un résultat que l'écran montre normal.
- **Web : le vert passe avant le signalement.** `libs/mss/src/ui/biology-value/biology-value.component.ts:102` rend
  `normal` dès que la valeur est dans les bornes, avant de lire `isFlagged`. Le parseur (`:144`) retire `<` et `>` et
  colle tous les chiffres : « < 0,10 » avec bornes 0,10–0,50 et code `L` s'affiche en vert.
- **Frises : `A` et `AA` non marqués.** `getInterpretationClass` traite `N`, `L`, `H`, `LL`, `HH` et rend `''`
  sinon, sur mobile (`features/patient/components/biology-timeline/biology-timeline.component.ts:276`) comme sur web
  (`libs/mss/src/features/patient/components/biology-timeline/biology-timeline.component.ts:358`). Une sérologie
  positive codée `A` paraît neutre.
- **Mobile : norme à une borne masquée.** `features/mail/components/biology/biology.component.ts:142` n'affiche la
  norme que si les deux bornes existent (`if (min && max)`).
- **Biologie d'une fiche : documents inactifs inclus.** `Infrastructure/Repositories/MailDb/BiologyRepository.cs:57`
  ne filtre que `PatientId`. Le prédicat « document actif » de la frise (`PatientRepository.ActiveDocumentsForPatient`,
  `:642-658` : retrait accepté, version remplacée, doublon, dossiers Envoyés / Brouillons / Corbeille) n'y est pas
  appliqué. `BiologyAckRepository` (`GetPendingSummaryAsync`, `GetPendingMailUidsAsync`,
  `GetPendingMailUidsByActionAsync`) n'en applique aucun non plus : ses compteurs divergent du widget.
- **Widget « anormaux non lus ».** `BiologyRepository.cs:189-240` groupe par message seul, prend l'identité du
  **premier** document (un mail HPRIM à deux patients montre les valeurs des deux sous un seul nom), et applique
  `Take(maxPatients)` **avant** le tri « critique d'abord » : un `HH` peut manquer quand des `H` sont présents.
- **Pannes muettes.** Web : `ui/abnormal-biology-widget/abnormal-biology-widget.component.ts:67-69` éteint le
  chargement sur erreur et le gabarit affiche « Aucun résultat anormal non lu ». Mobile :
  `biology-ack-pending-tile.component.ts:111` pose un résumé vide (« Aucune biologie en attente d'acquittement ») ;
  `inbox-biology-ack-chip.component.ts:119` applique un ensemble vide et vide la liste.
- **Acquittement.** Web : `mail-detail.component.ts:2057` ignore `ackFailed`, le panneau n'a pas de zone d'erreur.
  Mobile : `biology-ack-panel.component.ts:208-216` bascule l'état avant la réponse et lie la requête à la vie de la
  page (`takeUntilDestroyed`) : quitter l'écran annule l'acte sans retour arrière. Serveur :
  `BiologyAckService.cs:185-215` écrit la ligne puis lève sur une action hors énumération (400 sans trace, ligne
  orpheline).

## Objective

Un résultat que le laboratoire a signalé anormal est **toujours** vu par le médecin, sur le serveur, le web et le
mobile ; une valeur corrigée ou retirée par le laboratoire ne reste pas affichée ; une panne ne se fait jamais passer
pour « rien à signaler ».

Règles :

1. **Une seule règle « signalé par le laboratoire »**, portée par `BiologyInterpretation`, partagée par le CDA, le
   HPRIM, l'assistant IA et rendue aux clients par `IsFlagged` (les clients ne recalculent pas).
   - Codes d'anomalie HL7 (table 0078) : `L`, `H`, `LL`, `HH`, `LU`, `HU`, `A`, `AA`, `<`, `>`. Comparaison après
     retrait des espaces et mise en majuscules.
   - Critiques : `LL`, `HH`, `AA` (inchangé).
   - **Un code inconnu n'est pas signalé** (décision humaine du 2026-11-13). Il est compté dans une métrique (code
     seul, aucune donnée de santé) pour qu'un code nouveau d'un émetteur se voie.
   - Rappel (task-392) : seule l'indication du laboratoire fait une anomalie ; les bornes ne sont qu'un affichage.
2. **L'affichage suit le signalement.**
   - Une valeur signalée n'est jamais affichée « normale », même comprise dans les bornes.
   - Une valeur à comparateur (`< 0,10`, `> 500`) est non numérique : affichée telle quelle, sans position sur la
     jauge.
   - Les deux frises marquent toute valeur signalée (`A`, `AA` compris), critique pour `LL`, `HH`, `AA`.
   - Mobile : une norme à une seule borne s'affiche (« < 5 »).
   - Une valeur hors bornes non signalée reste neutre (inchangé).
3. **Documents actifs seulement** : la biologie d'une fiche patient (`GET biology/patients/{id}`), les compteurs et la
   file « à acquitter » appliquent le **même** prédicat que la frise des documents, écrit une seule fois.
4. **Widget « anormaux non lus »** : une entrée par couple (message, patient), sous l'identité de ce patient ; tri
   critique d'abord puis date, **avant** la coupe.
5. **Une panne n'est pas « rien »** : widget des anormaux (web), tuile et puce « Bio à acquitter » (mobile) affichent
   « Indisponible » avec « Réessayer ». La puce ne s'active pas sur un ensemble qu'elle n'a pas pu lire.
6. **Acquittement** :
   - web : un échec s'affiche dans le panneau (message tiré du `ProblemDetails`), avec « Réessayer », et la note
     saisie est conservée ;
   - mobile : l'écriture ne dépend plus de la vie de l'écran ; un échec rétablit l'état et s'affiche ;
   - serveur : une action hors énumération est refusée en 400 **avant** toute écriture.

### Hors périmètre

- La date de début du suivi (task-466) et le suivi daté jusqu'au résultat communiqué (task-463).
- Le PDF HPRIM associé à chaque document et les dates HPRIM (task-468).
- Les codes de sensibilité d'un antibiogramme (`S`, `I`, `R`) et les qualitatifs (`POS`, `NEG`) : ils ne sont pas des
  anomalies au sens de la table 0078 et restent non signalés.

## Definition of Done

- [x] `BiologyInterpretation` porte la règle unique (codes, normalisation, critiques) ; `CdaParsingService`,
      `HprimStructuredResults` et `AiConversationService` l'appellent, aucune liste locale ne subsiste.
- [x] Tests unitaires de la règle : chaque code de la liste, minuscules, espaces autour, `N`, `S`, `R`, `POS` non
      signalés, code inconnu non signalé et compté par la métrique.
- [x] **Test d'intégration de bout en bout (règle 1b)** : un CDA de biologie porteur d'un résultat `>` et d'un
      résultat ` h` est ingéré ; `GET biology/patients/{id}` lit `IsFlagged = true` sur les deux, ils sont comptés par
      `GET biology-acks/pending-summary` et présents dans le widget des anormaux non lus. Cas d'échec : un résultat `N`
      reste `IsFlagged = false`. Vu rouge.
- [x] **Test d'intégration des documents actifs** : une v2 d'un CR-BIO remplace la v1 ; la v1 est absente de
      `GET biology/patients/{id}`, de `pending-summary` et de `pending-mail-uids`. Un doublon confirmé compte une fois ;
      un document au retrait accepté est absent. Vu rouge.
- [x] **Test d'intégration du widget** : onze mails non lus porteurs d'anomalies, dont un `HH` le plus ancien ; le
      `HH` est dans la réponse. Un mail portant les documents de deux patients donne deux entrées, chacune sous
      l'identité de son patient. Vu rouge.
- [x] **Test d'intégration de l'acquittement** : une action hors énumération rend 400 en `ProblemDetails`, sans ligne
      `BiologyAcks` ni trace. Vu rouge.
- [x] **Deux personnes sur la même boîte** (règle 14) : le délégataire acquitte un résultat ; le titulaire relit
      l'état ; la trace d'audit porte le délégataire (RPPS, nom, rôle).
- [x] Tests de composant web et mobile, vus rouges par mutation : valeur signalée dans les bornes jamais « normale » ;
      comparateur non placé sur la jauge ; `A` et `AA` marqués dans les deux frises ; norme à une borne (mobile) ;
      états « Indisponible » du widget, de la tuile et de la puce ; échec d'acquittement affiché, note conservée (web) ;
      échec d'acquittement rétabli et affiché (mobile).
- [x] **Scénario e2e** `E2E-BIO-008` v1 ajouté à `Api/Mail/e2e/scenarios.yml`, mobile et angular requis : « un résultat
      hors échelle signalé par le laboratoire apparaît dans les anormaux et à acquitter ». Le seed du banc porte un
      résultat `>`.
- [x] Trou du filet : scénario `E2E-BIO-008` prouvé rouge sur le code non corrigé, ligne ajoutée dans
      `conventions/e2e.md`.
- [x] Prévention (règle d'or) :
      - `conventions/csharp.md` : « l'anomalie d'un résultat se lit par `BiologyInterpretation`, jamais par une liste
        locale ; un compteur de biologie applique le prédicat « document actif » » ;
      - `conventions/angular.md` : « une panne n'est jamais rendue comme un état vide : état « indisponible » et
        « Réessayer » ».
- [x] Aucune donnée de santé dans les logs (la métrique des codes inconnus ne porte que le code) ; `data-testid` sur
      chaque élément interactif ajouté.
- [x] Build et tests verts : `HealthPlatform.Api.Mail.sln`, weda2 (`nx build weda2`, `nx test weda2`,
      `nx test mss-lib`), client-mobile (`npm run build`, `npm test -- --watch=false --browsers=ChromeHeadless`).
- [x] ~~client-angular : code-only, aucun commit.~~ Ligne obsolète depuis le 2026-12-10 (CLAUDE.md) : branche commitée et poussée sur TFS.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), weda2 (`cd Client/Angular/front && npm start`) et le
   mobile (`cd Client/Mobile && npm start`).
2. Injecter dans la boîte de test un CR-BIO CDA avec un potassium codé `>` et une glycémie codée `L` dont la valeur est
   comprise dans les bornes (`Tools/EmlFactory`, `--verify` avant injection).
3. Ouvrir le mail (web, mobile) : les deux valeurs sont marquées anormales, aucune n'est verte. Le potassium « > … »
   n'est pas placé sur la jauge.
4. Tableau de bord : le patient apparaît dans « Résultats anormaux non lus » ; la puce et la tuile « Bio à acquitter »
   le comptent.
5. Fiche patient, onglet biologie et frise : les deux valeurs sont marquées.
6. Injecter une v2 du même compte rendu (valeurs corrigées) : la v1 disparaît de la fiche et des compteurs.
7. Arrêter l'API puis recharger le tableau de bord (web) et l'accueil (mobile) : widget, tuile et puce affichent
   « Indisponible » et « Réessayer », jamais « aucun ».
8. API arrêtée, acquitter un résultat (web) : le panneau affiche l'échec et garde la note.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville / biologie médicale (réception des comptes rendus)
- **Vague Ségur** : V2 — exploitation des comptes rendus de biologie structurés
- **Exigences DSR honorées** : prolonge LGC.MDV.08 et 09 (comptes rendus de biologie intégrés) ; à confirmer dans le
  DSR du couloir médecin de ville
- **INS** : inchangé — le widget sépare les patients d'un même mail sous leur propre identité ; aucune INS n'est
  ajoutée à l'affichage
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel
- **Habilitations** : personnes de la boîte sous verdict de l'opérateur (règle 14) ; le signalement reste le jugement
  du biologiste
- **Interop CI-SIS** : CR de biologie CDA R2 N3 (`interpretationCode`, table HL7 0078) et HPRIM (champ 8 de `RES|`),
  lecture élargie aux codes `<`, `>`, `LU`, `HU`
- **Tracé PGSSI-S** : acquittement imputé à la personne réelle ; action refusée sans trace d'acte ; `HealthDataAccess`,
  3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : HL7 table 0078 (indicateurs d'anomalie), LOINC inchangé
- **Hébergement HDS** : oui — base de la boîte
- **AIPD / impact RGPD** : inchangée — aucune donnée nouvelle, correction de l'affichage et des compteurs

## Branches
- `api-mail` (pushed) : fix/hpf-task-467-biologie-l-anomalie-du-laboratoire — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-467-biologie-l-anomalie-du-laboratoire
- `client-mobile` (pushed) : fix/hpf-task-467-biologie-l-anomalie-du-laboratoire — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-467-biologie-l-anomalie-du-laboratoire
- `client-angular` (pushed, TFS) : fix/hpf-task-467-biologie-l-anomalie-du-laboratoire — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touched : api-mail, client-angular, client-mobile
- DTOs published : no DTO change (`contract_impact.py check` : aucun impact pour api-mcp, client-mobile, client-angular)
- Interop published : no interop change
- Serena : non utilisé, repli git grep (recherches d'appelants faites par `git grep`)
- Commits :
  - api-mail : 082db894 fix(biology) règle unique, documents actifs, widget par (message, patient) ; 15fe06f4 test(e2e) E2E-BIO-008 + seed `cr-bio-hors-echelle` ; 7abae5df fix(biology) régressions révélées par la suite complète ; 6e45e37d refactor simplify pass
  - client-angular : 51042e24 fix(mss) ; 26205c97 refactor simplify pass
  - client-mobile : 3b521d8 fix(biology) ; 6d32dfc refactor simplify pass
- Serveur :
  - `BiologyInterpretation` porte la règle unique : codes de la table 0078 (`L`, `H`, `LL`, `HH`, `LU`, `HU`, `A`, `AA`, `<`, `>`), normalisation (espaces, casse), critiques `LL`/`HH`/`AA`, `ReadReceived` à l'ingestion (CDA et HPRIM), code inconnu non signalé et compté par `mssante_biology_unknown_interpretation_codes_total` (code seul). `AiConversationService`, `MailRepository`, `PatientRepository`, `BiologyAckRepository` l'appellent ; plus aucune liste locale côté serveur.
  - Prédicat « document actif » écrit une fois (`ActiveMedicalDocuments.Of` / `ForPatient`), appliqué à la biologie d'une fiche, au widget, au résumé « à acquitter », à la file des comptes rendus en attente et aux documents signalés d'un dossier.
  - Widget « anormaux non lus » : une entrée par (message, patient) sous l'identité du patient, tri critique d'abord puis date **avant** la coupe ; seules les valeurs de la table 0078 sont listées, toutes les valeurs signalées sont comptées (comportement d'avant conservé).
  - Acquittement : une action hors énumération est refusée en 400 avant toute écriture ni trace.
- Preuves rouges (règle 1b) :
  - `LaboratoryFlagsEndToEndTests` (7 tests, vraie pile HTTP + PostgreSQL + Dovecot) et `FolderOperationsEndToEndTests.LaboratoryFlags` (2 tests) : tous rouges sur le `src` d'avant, chacun sur son assertion (« > » et « h » non signalés, v2 qui garde v1, doublon confirmé compté deux fois, retrait accepté compté, HH coupé par `Take` avant le tri, mail à deux patients sous un seul nom, action 99 qui écrit une ligne, acquittement du délégataire non vu par le titulaire). Archive du seed relue par l'ingestion réelle : test vert.
  - Unitaires `BiologyInterpretationTests`, `HprimStructuredResultsTests`, `BiologyAckServiceTests` : 11 rouges par mutation (normalisation retirée, métrique coupée, garde d'énumération retirée), restaurés.
  - Web (vitest) : `biology-value` 11 rouges sur le code d'avant ; frise 8 rouges ; widget 4 rouges (les cas « réponse vide » et « deux cartes » tombent sur les `data-testid` absents, le cas « Indisponible » sur le comportement) ; panneau d'acquittement 3 rouges.
  - Mobile (karma) : 9 rouges — tuile, norme à une borne et panneau sur le code d'avant ; puce et frise par mutation (signatures nouvelles) : lecture en échec rendue comme ensemble vide, frise réduite à L/H/LL/HH.
- Suite complète api-mail : elle a révélé 8 régressions de tests existants, corrigées dans 7abae5df :
  - widget : les valeurs signalées hors table 0078 (« POS ») sont de nouveau comptées sans être listées ;
  - message d'action inconnue « Unknown action type » conservé ;
  - `BiologyRepositoryIntegrationTests` semaient des documents sans message, que le prédicat « document actif » (celui de la frise) exclut : documents rattachés à un message de la boîte de réception ;
  - `TheDashboardCounters…` envoyait deux fois le même document (même id) : le second est un doublon, que le prédicat compte une fois. Le banc rend chaque compte rendu distinct (`documentKey`).
- E2E : E2E-BIO-008 v1 (mobile et angular requis) ajouté. Le seed porte un compte rendu de plus, en attente et anormal, donc **E2E-BIO-001 v4** (puce : compte relu du serveur au lieu de « (2) » écrit en dur, weda2 ; version seule côté mobile, qui lisait déjà le serveur) et **E2E-SEARCH-008 v2** (quatre biologies anormales, hors échelle comprise ; weda2 seul, divergence mobile inchangée).
- Limites assumées :
  - Restent hors du prédicat « document actif », pour garder la cohérence des lignes de liste et le chemin chaud : l'enrichissement de la liste des messages (`MailRepository`), `GetMailProgressAsync` et `MailHandlingQueries`.
  - Les lignes stockées avant ce correctif gardent leur `IsFlagged` d'origine (pas de migration de données) ; les écrans lisent le code par la règle, le serveur compte par `IsFlagged`.
  - Mobile : la flèche du tableau (`biology.component.ts` `arrow()`) et l'icône d'en-tête ne connaissent toujours que L/LL/H/HH. La ligne est bien marquée anormale, mais `<`, `>`, `LU` et `HU` n'ont pas de flèche.
  - La DoD dit « client-angular : code-only, aucun commit ». Cette ligne est obsolète depuis l'inversion du 2026-12-10 (CLAUDE.md) : la branche est commitée et poussée sur TFS, comme les autres dépôts.
  - `/stitch-design` : aucun écran nouveau, seulement des états d'erreur sur des écrans existants. Rien n'a été créé dans Stitch.
- Passe qualité (/simplify) :
  - Applied & committed : api-mail, 5 fichiers (6e45e37d) ; client-angular, 6 fichiers (26205c97) ; client-mobile, 4 fichiers (6d32dfc)
  - Skipped (constats écartés) : `AiConversationService` lit `IsFlagged` stocké (la DoD veut qu'il appelle la règle) ; migration des lignes anciennes (hors périmètre) ; troisième copie `IsCritical` dans `Dtos` (porteur de contrat) ; composant partagé « indisponible » (hors du diff)
  - Skipped (contract/excluded) : dtos-mss, interop-cda, devops, psc-proxy-*
- Préventions : `conventions/csharp.md` (anomalie-biologie-lue-par-biologyinterpretation), `conventions/angular.md` (panne-jamais-rendue-comme-vide), `conventions/e2e.md` (trou du filet E2E-BIO-008)

- Vérification locale finale, sur l'état poussé :
  - api-mail 6e45e37d : build 0 erreur. Tests : domaine 388, infrastructure 750, api 1460, application 4567 (1 sauté), intégration 1503 (18 sautés), 0 échec.
  - client-angular 26205c97 : `nx build weda2` vert, `nx test weda2` vert, `nx test mss-lib` vert. `tsc` des e2e propre.
  - client-mobile 6d32dfc : `npm run build` vert, karma 2338/2338. `MailboxSwitcherComponent` est flaky (préexistant) : rouge une fois, vert aux rejeux.
  - `contract_impact.py check` : 0, aucun impact.
- Preuve rouge e2e (trou du filet) : défaut réinjecté côté serveur (« > » retiré des codes signalés de `BiologyInterpretation`), puis `E2E_SCOPE=socle,E2E-BIO-008` joué sur les deux clients.
  - mobile : E2E-BIO-008 rouge à la première étape (uid absent de `pending-mail-uids`) ; socle vert.
  - weda2 : E2E-BIO-008 rouge sur « le serveur compte le résultat hors échelle à acquitter » ; socle vert. La première tentative est tombée sur le `socket hang up` connu du proxy, la seconde sur l'assertion attendue.
  - Fichier restauré, arbre propre.
- Vert marqué (`green.py mark --by develop`) : api-mail 6e45e37d, client-angular 26205c97, client-mobile 6d32dfcd. Les marqueurs ont été revérifiés après la preuve de mutation.
- DoD : tous les points sont cochés. La ligne « code-only » de client-angular est barrée comme obsolète.
- Serena : non utilisé, recherches par `git grep`.
- Next step : /review task-467 --code

### Reprise 1 après /review

- **B1 (règle 1b)** :
  - *Défaut* : aucun test d'intégration ne lisait les compteurs de travail ni la liste « en retard », alimentés par `PendingReportsAsync`, qui est désormais filtrée sur les documents actifs.
  - *Test ajouté* : `FolderOperationsEndToEndTests.ACriticalReportReceivedTwice_CountsOnce_InTheWorkCounters_TheOverdueListAndTheLastActionFilter`. Le même compte rendu critique est reçu deux fois, il y a quatre jours. Le test lit :
    - `GET dashboard/work-counters`, où `biologyPending` vaut (1, 1, 1, 1) ;
    - `pending-mail-uids/page?overdue=true`, qui ne rend que l'original ;
    - `pending-mail-uids/page?lastAction=none`, qui ne rend que l'original.
  - *Preuve rouge par mutation* :
    - prédicat retiré de `PendingReportsAsync` : (2, 2, 2, 2) au lieu de (1, 1, 1, 1) ;
    - prédicat retiré de `GetFlaggedDocsInFolderAsync` : `[2, 1]` au lieu de `[1]` sur `lastAction=none`.

    Fichier restauré dans les deux cas.
- **S1 (métrique)** :
  - *Défaut* : l'étiquette `code` avait une cardinalité ouverte.
  - *Correctif* : `BiologyInterpretation.MetricLabelOf`. Un code `[A-Z<>]` de 16 caractères au plus garde son nom, tout le reste est rangé sous `other`.
  - *Test* : `ReadReceived_AFreeTextCode_IsCountedUnderOther_NeverUnderItsText`, rouge avant le correctif (`other` attendu 2, compté 0).
- **S4 (le client recalculait)** :
  - *Web* : `BiologyValueComponent` reçoit l'entrée `flagged`, et `isFlagged` vaut `flagged || isCritical`. Le widget des anormaux passe `[flagged]="true"`, puisque le serveur n'y liste que des valeurs signalées. Dans la frise, `getInterpretationClass` ne lit plus que `isFlagged`.
  - *Mobile* : même correctif sur `getInterpretationClass`.
  - *Code mort retiré* : `isLaboratoryFlagCode`, `LABORATORY_FLAG_CODES` et `isLowFlagCode` (web), `isLaboratoryFlagCode` et `LABORATORY_FLAG_CODES` (mobile).
  - *Tests* :
    - « un code d'anomalie non signalé par le serveur reste normal » (`biology-value`) ;
    - « … n'est pas marqué » (`biology-timeline`, web et mobile) ;

    Ces tests sont rouges sur le code d'avant la reprise. S'y ajoute « chaque valeur listée est marquée » (`abnormal-biology-widget`), rouge par mutation (`[flagged]` retiré du gabarit).
- **S2 (vert qui ment, e2e weda2)** :
  - *Défaut* : E2E-BIO-008 étape 4 affirmait `.bv-value-label.normal` à 0, une assertion qui passait à vide.
  - *Correctif* : le test affirme maintenant `.bv-value-only.bv-flagged` (1 élément) et `.bv-flag` visible. Ces sélecteurs sont ceux que les specs `biology-value` et `abnormal-biology-widget` prouvent rendus pour une valeur « > » signalée.
  - *Preuve rouge du scénario* : celle par mutation serveur reste valable (étape 3, voir plus haut). La nouvelle assertion sera rejouée par `/e2e`.
- **S3 (e2e weda2)** :
  - *Défaut* : dans E2E-BIO-001 v4, le compte de la puce était lu une seule fois.
  - *Correctif* : un `expect.poll` relit le texte de la puce et le compte du serveur à chaque essai. `tsc` des e2e est propre.
- **Contrôle du correctif (ce qu'il casse ailleurs)** :
  - Web : les autres appelants de `mss-biology-value` (`biology`, `timeline-document-group`) passent déjà `isCritical: isFlagged`.
  - Mobile : tous les appels de `getInterpretationClass` passent `entry.isFlagged`.
  - Plus aucune référence aux fonctions retirées (`grep`).
- **Préventions** :
  - `conventions/e2e.md` : `precondition-du-negatif`, récidive, 5 occurrences ;
  - `conventions/csharp.md` : consigne sur la métrique, et file interne sous le prédicat ;
  - `conventions/angular.md` : `signalement-lu-du-serveur`.
- Vérification (reprise 1), toutes les suites complètes :
  - api-mail 8b520bd4 : build vert. Tests : domaine 388, infrastructure 750, api 1460, application 4568 (1 sauté), intégration 1504 (18 sautés), 0 échec.
  - client-angular ab882544 : `nx build weda2` vert, `nx test mss-lib weda2` vert.
  - client-mobile c8845d3 : build vert, karma 2339/2339.
- Vert marqué pour les trois dépôts (`--by develop`).
- Passe qualité : déjà jouée au premier passage. La reprise est un correctif borné, sans nouvelle passe.
- Serena : non utilisé, recherches par `git grep`.
- Next step : /review task-467 --code

### Reprise 2 après /review

- **N1 (mobile, tableau des résultats)** :
  - *Défaut* : `biology.component.ts` `level()` rendait « normal » une ligne `isFlagged` au code `<`, `>`, `LU`, `HU` ou inconnu.
  - *Correctif* : une ligne signalée vaut `critical` pour `LL`, `HH` ou `AA` (lu par `flagSeverity`), `abnormal` sinon. Les listes locales `CRITICAL_CODES` et `ABNORMAL_CODES` sont retirées.
  - *Test* : « never shows a row the server flagged as normal », rouge sur le code d'avant (7 attentes).
- **N1, même défaut trouvé au contrôle du correctif** :
  - *Défaut* : la ligne de liste (`mail-header`, web et mobile) ne marquait « anormal » que L, H et A, selon le code.
  - *Correctif* : `isAbnormalBio` et `getBioLevel` prennent le résultat, et « anormal » veut dire signalé par le serveur et non critique.
  - *Tests* :
    - web : spec `mail-header.component.spec.ts`, rouge sur le code d'avant ;
    - mobile : rouge par mutation (liste `L/H/A` réinjectée : `>`, `<`, `LU`, `HU` attendus vrais, rendus faux), puis restauré.
- **N2 (e2e, E2E-BIO-008 étape 4, web et mobile)** :
  - *Défaut* : la ligne était désignée par son seul libellé, or le seed porte deux lignes « Amoxicilline ».
  - *Correctif* : la ligne est filtrée en plus par sa valeur `0.512`.
  - *Vu vert* : `E2E_SCOPE=socle,E2E-BIO-008 node e2e/headless/run.mjs --with-angular` donne mobile 2/2 vert, voie Angular rc 0, parité verte. Ce vert complète la preuve rouge par mutation serveur de la première passe.
- **S5** : dans E2E-BIO-001 v4, le poll lit `chip.textContent({ timeout: 2000 })`.
- **Contrôle du correctif** :
  - `grep` des décisions de niveau par code dans les deux clients. Restent : flèches et icônes (le sens), `CRITICAL_CODES` (la gravité), anneau et retard (critiques seulement).
  - Plus aucune décision « anormal » faite d'après le code.
- **Préventions** :
  - `conventions/e2e.md` : `preuve-par-mutation`, récidive (un scénario neuf doit aussi être vu vert de bout en bout) ;
  - `conventions/angular.md` : `signalement-lu-du-serveur`, récidive, 2 occurrences.
- Vérification (reprise 2) :
  - client-angular 4ab8e315 : `nx build weda2` vert, `nx test mss-lib weda2` vert.
  - client-mobile e80b140 : build vert, karma 2341/2341.
  - api-mail : inchangé, le vert 8b520bd4 tient.
  - Vert marqué sur les deux clients.
- Serena : non utilisé, recherches par `git grep`.
- Next step : /review task-467 --code

### Reprise 3 après recette humaine (2026-12-15)

Liste traitée : passage 5 du `## Code Review Summary` (R1, R2). Serena : non utilisé ; les recherches d'appelants et
d'écarts (`deviation`, `/ range`, `valueClass`) ont été faites par `git grep` dans les deux clients.

- **R1 — une valeur `AA` hors bornes n'était pas critique (weda2).**
  - *Défaut* : `biology-value.component.ts` `valueClass` lisait la gravité du code dans les bornes seulement. Hors
    bornes, il ne reconnaissait que `HH`/`LL`, puis déduisait la gravité de l'écart.
  - *Correctif* : une valeur signalée prend `flagSeverity(code)`, dans les bornes comme hors bornes.
  - *Test unitaire* : `biology-value.component.spec.ts` « reprise 3 (R1) », INR 5,5 sur 2,0–5,0 `AA` → `very-high`. Vu
    rouge sur le code d'avant (`expected 'high' to be 'very-high'`).
  - *Mobile* : déjà conforme. `biology.component.ts` `level()` et la frise lisent le seul code. Un verrou est ajouté
    (`biology.component.spec.ts`, « takes the severity from the laboratory code alone… »). Il est vu rouge par
    mutation : l'escalade par l'écart réinjectée dans `level()` donne `Expected 'abnormal' to be 'critical'`. Code
    restauré.
  - *Trou du filet* : nouveau scénario **E2E-BIO-009 v1**, mobile et angular requis.
    - Seed `cr-bio-critique-hors-bornes` : HPRIM lu, patient fictif `GRAVITEE2E`, INR `AA` hors bornes et potassium
      `H` 9,0 sur 3,5–5,0, arrivé deux jours avant la date de début du suivi. Il ne change donc aucun compteur, et
      aucun parcours ne l'acquitte.
    - Le seed est déclaré dans `donnees`. `E2eSeedPlanTests` est adapté : deux comptes rendus antérieurs au suivi.
      Le contenu est vérifié.
    - **Vu rouge** avec `E2E_SCOPE=socle,E2E-BIO-009 --with-angular`. weda2, sans le correctif : rouge sur « l'INR signalé
      « AA » porte la couleur critique », aux deux essais. Mobile, avec l'escalade réinjectée : rouge sur « l'INR
      signalé « AA » est critique ». Socle vert.
    - **Vu vert** après restauration, sur les deux clients (socle + E2E-BIO-009). La porte `gate` est verte sur ces
      rapports, une fois le seed déclaré dans `donnees`. Le premier contrôle de parité avait relevé la donnée non
      déclarée.
- **R2 — escalade au critique par l'écart aux bornes retirée (décision humaine du 2026-12-15).**
  - *Correctif* : weda2 ne calcule plus `deviation > 0.5` dans `biology-value`, seul composant qui le faisait. La frise
    web (`getInterpretationClass`) et le widget (qui passe par `biology-value`) lisaient déjà `flagSeverity`. Côté
    mobile, aucune escalade : `level()` et la frise lisent le code, et l'écart aux bornes ne sert qu'aux flèches de
    tendance et à l'échelle du graphique.
  - *Tests* : « reprise 3 (R2) » (weda2) : `H` 9,0 sur 3,5–5,0 → `high`, et `L` 1,0 → `low`. Vus rouges sur le code d'avant
    (`very-high`, `very-low`). Le verrou mobile ci-dessus couvre aussi `H` et `L` très hors bornes.
  - *E2E* : E2E-BIO-009 affirme que le potassium `H` très hors bornes n'est jamais critique, sur les deux clients.
- **Relecture du correctif** : `valueClass` n'a pour appelant que le gabarit de `biology-value`, et `flagSeverity` est
  inchangé. Les autres usages de l'écart aux bornes (flèches de tendance de la frise, échelle du graphique) ne
  colorent pas une valeur.
- **Prévention** :
  - `conventions/angular.md`, `signalement-lu-du-serveur` : récidive de la reprise 3 (3 occurrences), avec la consigne
    « gravité du seul code, dans les bornes comme hors bornes ; chercher les calculs d'écart » ;
  - `conventions/e2e.md`, Trous du filet : ligne E2E-BIO-009.
- **Commits** :
  - api-mail : `b935b69b` (catalogue, seed et tests du plan) ;
  - client-angular : `a54f9151` (`biology-value` et spec, E2E-BIO-009 weda2) ;
  - client-mobile : `ed78a81` (verrou `level()`, E2E-BIO-009 mobile).
- **Vérification locale finale** :
  - api-mail : build vert, avec 0 échec sur les 5 projets de test (domaine 388, infra 750, api 1461, application 4568 dont 1 sauté, intégration 1504 dont 18 sautés). Vert marqué à `b935b69b`.
  - client-mobile : build vert, karma 2342/2342. Vert marqué à `ed78a81`.
  - client-angular :
    - `nx build weda2` vert ; `nx test weda2` et `nx test mss-lib` verts ; ESLint sans erreur ; `tsc` des e2e propre.
    - Prettier a été appliqué à la spec après la suite, donc le vert n'est pas marqué. `/lint-angular` rejouera la suite.
  - `contract_impact.py check` : aucun impact pour api-mcp, client-mobile ni client-angular.
- Next step : /review task-467 --code

### Reprise 4 après /review

- **B1** (E2E-SEARCH-008 v2 sur weda2, né de la reprise 3) :
  - *Défaut* : le nouveau seed `cr-bio-critique-hors-bornes` porte deux résultats signalés. Le filtre « Biologie anormale » rendait donc 5 lignes, alors que le test en attendait exactement 4.
  - *Correctif* : `functional.e2e.ts` (weda2) attend que l'analyse du nouveau compte rendu soit terminée (prémisse `hasAbnormalBiology`). Il compte ensuite 5 lignes et affirme que la ligne du nouveau seed est visible.
  - *Catalogue et seed* : le seed est ajouté à `seed:` d'E2E-SEARCH-008, qui reste en v2 (parcours inchangé, seule la donnée change). Le commentaire périmé de `E2eSeedPlan.cs` est corrigé (suggestion du passage 6).
  - *Preuve rouge* : l'ancien test (compte 4) joué avec le nouveau seed donne `Expected: 4 Received: 5`, aux deux essais.
  - *Preuve verte* :
    - Le jeu combiné `socle,E2E-SEARCH-008,E2E-BIO-009` est vert sur mobile. Sur weda2, il échoue en `socket hang up` (proxy de dev, avant toute assertion, outillage connu).
    - La voie Angular jouée seule est verte : 4/4, parité verte, rc 0.
- **Prévention** : `conventions/e2e.md`, `seed-partage-des-deux-clients` : récidive (3 occurrences). Un seed nouveau porteur de biologie signalée oblige à relire les comptes fixes des filtres médicaux.
- **Commits** : api-mail `b7be4f44` (catalogue, commentaire du plan) ; client-angular `500079e2` (E2E-SEARCH-008 weda2).
- **Vérification** :
  - Le changement ne touche que des tests et le catalogue : aucun code de production d'api-mail ni de weda2.
  - Vert d'api-mail non marqué à `b7be4f44` : `/sonar` rejoue build et suite.
  - Démontage : arrêt forcé du backend e2e au bout de 3 min ; `docker ps -a` ne montre aucun conteneur e2e résiduel.
- Next step : /review task-467 --code

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer` (Opus 5.5), indépendant. Serena : utilisé (6 recherches).
- Impact contrat (`contract_impact.py check`, rc 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact
  - client-angular : aucun impact
- Scénarios du catalogue : E2E-BIO-008 v1 ajouté, E2E-BIO-001 v4, E2E-SEARCH-008 v2 (diff de `scenarios.yml`), aux versions que déclarent les tests.
- Règle 1b : chaque comportement a son test d'intégration vu rouge, sauf la file des comptes rendus en attente (`PendingReportsAsync`), voir B1.
- Relu sans constat : `BiologyInterpretation` et ses appelants, `ActiveMedicalDocuments`, widget, refus en 400 (ProblemDetails), règle 14 (trace du délégataire), aucune migration, composants web et mobile.

#### À corriger par la reprise
- **B1 (bloquant, règle 1b)** : `BiologyAckRepository.PendingReportsAsync` filtre désormais sur les documents actifs. Elle alimente le compteur `BiologyPending` des compteurs de travail et la liste des messages en retard, et aucun test d'intégration ne lit ces deux réponses. Correctif : avec une v1 puis une v2 dans `LaboratoryFlagsEndToEndTests`, lire les compteurs de travail (`biologyPending` compte 1) et les messages en retard (v1 absente), vu rouge par mutation (prédicat retiré de `PendingReportsAsync`). Ajouter aussi une assertion sur `pending-mail-uids?lastAction=`.
- **S2 (vert qui ment, e2e)** : `functional.e2e.ts` E2E-BIO-008 étape 4. `.bv-value-label.normal` à 0 passe à vide : une valeur « > » prend la branche `bv-norange`. Affirmer à la place la présence du marquage signalé de la valeur (`.bv-flagged` ou `.bv-flag`).
- **S3 (e2e)** : E2E-BIO-001 v4 lit `pendingBiologyUids()` une seule fois, avant l'ouverture de la boîte. Lire le serveur dans un `expect.poll`.
- **S4 (Objectif, règle 1)** : les frises web et mobile recalculent l'anomalie (`isFlagged || isLaboratoryFlagCode(code)`), alors que les clients doivent lire `IsFlagged`. Le marquage de la cellule et le filtre « signalés seulement » divergent sur une ligne ancienne. Lire `isFlagged` seul, et ne garder côté client que le sens et la gravité.
- **S1 (métrique)** : l'étiquette `code` de `mssante_biology_unknown_interpretation_codes_total` a une cardinalité ouverte. N'accepter que `[A-Z<>]`, et ranger le reste sous `other`.

#### Arbitrage humain
1. **Lignes déjà stockées** : les résultats ingérés avant le correctif (`<`, `>`, `LU`, `HU`, minuscules) gardent `IsFlagged=false`. Faut-il les remettre à jour par un UPDATE ? La DoD ne le demande pas. Recommandation de la forge : une task dédiée de reprise des données.
2. **Badges des lignes de liste** (`EnrichWithBiologyAcksAsync`, `GetMailProgressAsync`) : ils restent hors du prédicat « document actif ». La ligne du message de la v1 garde donc son badge « à acquitter ». Font-ils partie des « compteurs » de la règle 3 ? Recommandation : à traiter dans une task dédiée, chemin chaud.
3. **Doublon dont l'original est à la Corbeille** : il sort désormais de la file « à acquitter », comme il sortait déjà de la frise et du widget. Recommandation : garder ce comportement, qui suit le prédicat unique.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer` (Opus 5.5). Serena : utilisé (3 recherches, serena-angular), repli `git grep` pour mobile et api-mail.
- Impact contrat : rc 0, aucun impact (api-mcp, client-mobile, client-angular).
- Diff de la reprise relu en premier : il ne casse rien. Les appelants de `BiologyValueComponent` et de `getInterpretationClass`, les fonctions retirées et `ReadReceived` sont vérifiés.
- Passage 1 : B1, S1, S2, S3 et S4 sont corrigés, chacun prouvé rouge. Aucun constat n'est revenu.

#### À corriger par la reprise
- **N1 (bloquant, nouveau)** — mobile `biology.component.ts` `level()` (`ABNORMAL_CODES`) :
  - *Défaut* : une ligne `isFlagged` au code `<`, `>`, `LU`, `HU` ou inconnu rend `'normal'`. Le résultat hors échelle n'est donc pas mis en évidence (règle 2 de l'Objectif), et E2E-BIO-008 mobile tombe.
  - *Correctif attendu* : si `isFlagged`, `critical` pour `LL`, `HH` ou `AA`, `abnormal` sinon. Spec à prouver rouge.
- **N2 (bloquant, nouveau)** — E2E-BIO-008, étape 4, web et mobile :
  - *Défaut* : le CDA du seed porte deux lignes « Amoxicilline » (isolat 1 `>`, isolat 2 `N`), donc `toHaveCount(1)` est rouge.
  - *Correctif attendu* : désigner la ligne de façon univoque, sans s'appuyer sur sa classe « signalée » (par la valeur 0.512, par exemple). Puis voir le scénario vert sur les deux clients.
- **S5 (suggestion)** — E2E-BIO-001 v4 : à l'intérieur du poll, lire `chip.textContent({ timeout: 2000 })`.

#### Arbitrage humain
Les trois points du passage 1 restent ouverts, sans élément nouveau.

### Passage 3 (revue anticipée) — APPROVED

- Relecteur : `reviewer` (Opus 5.5). Serena : indisponible (aucune session ouverte par le relecteur), repli `git grep`.
- Impact contrat : rc 0, aucun impact (api-mcp, client-mobile, client-angular).
- Diff de la reprise 2 relu en premier. Il ne casse rien :
  - les appelants de `isAbnormalBio` et `getBioLevel` sont les gabarits seulement ;
  - `level()` mobile est correct ;
  - le filtre `0.512` désigne une seule ligne (« ≥ 0.512 » rendu par `CDAParser`).
- N1, N2 et S5 sont corrigés, avec preuve rouge, et N2 est vu vert sur les deux clients. Aucun constat des passages 1 et 2 n'est revenu.
- ⚠️ Suggestion, non bloquante : `isCriticalBio` (`mail-header`, web et mobile) compare le code sans le normaliser. Un « hh » signalé y serait marqué « anormal » au lieu de « critique ». L'écart existait avant la task.
- Arbitrages humains : les trois points du passage 1 restent ouverts.
- **approved at** : api-mail 8b520bd4, client-angular 4ab8e315, client-mobile e80b1406.

### Passage 4 (validation finale) — APPROVED

- Build et tests : vert réutilisé, aucun rejeu. api-mail `ded483ab` (/sonar), client-angular `61c64503` (/lint-angular), client-mobile `e80b1406` (/develop). Les branches sont à jour de leur branche d'intégration et aucun merge n'a été nécessaire.
- Diff relu depuis l'approbation :
  - api-mail : le commit Sonar n'ajoute que deux assertions de test (code `<H`) ;
  - client-angular : le commit lint ne porte que du Prettier et de la JSDoc, sans changement de comportement, sélecteurs e2e compris ;
  - client-mobile : aucun commit.
- Relecteur : `reviewer` (Opus 5.5). Serena : non sollicité, aucun symbole de production n'ayant changé. Vérifications faites par `git show`.
- Règle 1b : la table des passages 1 à 3 reste valable, aucun comportement nouveau.
- E2E : `## E2E log` vert, socle et 3 scénarios (E2E-BIO-001 v4, E2E-BIO-008 v1, E2E-SEARCH-008 v2), conformes au diff du catalogue.
- Impact contrat : rc 0, aucun impact pour api-mcp, client-mobile et client-angular.
- DoD : toutes les lignes sont cochées, et les points observables sont renvoyés au Manual Test Plan.
- Arbitrages humains : les trois points du passage 1 restent ouverts, à trancher au merge.

### Passage 5 (recette humaine du 2026-12-15) — CHANGES REQUESTED

La recette humaine a été jugée **ko** sur le poste. Le détail est dans `## Retours de recette`. Ce passage sert de
liste à la reprise. Une fois corrigée, la chaîne reprend son cours normal : `/review --code`, `/sonar`, lint,
`/e2e`, puis `/review` en validation finale. Les PR ouvertes sont mises à jour, sans nouvelle PR.

#### À corriger par la reprise
- **R1 (bloquant, recette)** — weda2 `biology-value.component.ts` `valueClass` : une valeur `AA` hors bornes
  s'affiche orange (INR 5,5 sur 2,0–5,0). Sa gravité doit venir du seul code du laboratoire, dans les bornes ou
  hors bornes. Critiques (rouge) : `LL`, `HH`, `AA`. Même contrôle sur le mobile. Preuves attendues :
  - un test unitaire vu rouge ;
  - un trou du filet : un scénario e2e qui affirme la gravité d'une valeur `AA` hors bornes, sur les deux clients.
- **R2 (bloquant, décision humaine du 2026-12-15)** — retirer l'escalade au rouge par l'écart aux bornes
  (`deviation > 0.5`), sur weda2 et sur le mobile, frises et widget compris. Une valeur `H` ou `L` très hors bornes
  reste orange. Preuve : un test unitaire vu rouge.

#### Arbitrage humain
- Aucun.

### Passage 6 (revue anticipée, après la reprise 3) — CHANGES REQUESTED

- Relecteur : `reviewer` (Opus 5.5). Serena : non utilisé (outils MCP non chargés), repli `git grep` (≈ 15 recherches).
- Impact contrat : rc 0, aucun impact (api-mcp, client-mobile, client-angular).
- Diff de la reprise 3 relu en premier :
  - R1 et R2 sont corrigés sur les deux clients, frise et widget compris (le widget lit `IsCritical` du serveur).
  - Les preuves rouges sont lues : unitaires, e2e E2E-BIO-009 et mutation mobile.
  - Aucun comportement serveur n'a changé (seed, catalogue et tests seulement). Aucun constat antérieur n'est revenu.
- Règle 1b : E2E-BIO-009 (parcours) et les tests de composant couvrent R1 et R2. Aucun changement dans `src/` d'api-mail.

#### À corriger par la reprise
- **B1 (bloquant, né du correctif)** — weda2 `functional.e2e.ts`, `E2E-SEARCH-008` v2 :
  - *Défaut* : le filtre « Biologie anormale » attend exactement 4 lignes. Or le seed `cr-bio-critique-hors-bornes` porte deux résultats signalés, et le filtre serveur (`ApplyAbnormalBiologyFilter`) ignore la date de début du suivi : il rendra 5 lignes.
  - *Correctif attendu* : attendre la ligne du nouveau seed, passer le compte à 5 et l'affirmer visible. Ajouter le seed à `seed:` d'E2E-SEARCH-008 dans le catalogue, décider de la version selon `conventions/e2e.md`, puis rejouer E2E-SEARCH-008 sur weda2.
  - *Prévention* : dans `conventions/e2e.md`, signaler qu'un seed nouveau porteur de biologie signalée oblige à relire les comptes fixes des filtres médicaux.
- ⚠️ Suggestion : le commentaire de `E2eSeedPlan.cs`, « le seul message plus ancien que la date de début du suivi », est devenu faux.

#### Arbitrage humain
- Aucun.

### Passage 7 (revue anticipée, après la reprise 4) — APPROVED

- Relecteur : `reviewer` (Opus 5.5). Serena : non utilisé (la reprise ne change aucun symbole de production), repli `git grep` (≈ 15 recherches).
- Impact contrat : rc 0, aucun impact (api-mcp, client-mobile, client-angular).
- Diff de la reprise 4 relu en premier :
  - il ne touche que des tests et le catalogue ;
  - B1 est corrigé : 5 lignes, la ligne du nouveau seed est visible, prémisse d'analyse, seed déclaré, v2 conservée ;
  - aucun autre compte fixe n'est cassé par le seed `cr-bio-critique-hors-bornes` : plan de seed, puces, widget, recherches, mobile.
- Règle 1b : la table des passages 3 et 4 reste valable. E2E-BIO-009 (R1, R2) et E2E-SEARCH-008 v2 sont vus rouges.
- ⚠️ Suggestion (hors task, depuis task-466) : le `seed:` d'E2E-SEARCH-008 ne déclare pas `cr-bio-historique`, dont dépend le test weda2.
- Arbitrage humain : aucun nouveau ; les points du passage 1 restent ouverts.
- **approved at** : api-mail `b7be4f44`, client-angular `500079e2`, client-mobile `ed78a81`.

### Passage 8 (validation finale, après les reprises 3 et 4) — APPROVED

- **Build et tests** : non rejoués, le vert de ce code exact est réutilisé.
  - api-mail : vert de /sonar (`b7be4f44`).
  - client-mobile : vert de /develop (`ed78a81`).
  - client-angular : vert de /lint-angular (`500079e2`).
- **Diff depuis l'approbation du passage 7** : vide. /sonar, /lint-angular et /lint-mobile n'ont rien commité ; le code relu est le code approuvé.
- **Synchronisation** : les trois branches sont à jour avec leur base (`origin/develop` ; `origin/feature/nova-mss-weda-integration` pour client-angular), sans fusion.
- **Verrou e2e (4b)** : `## E2E log` vert. Socle + 4 scénarios, conformes au diff du catalogue (E2E-BIO-009 v1 nouveau ; BIO-001 v4, BIO-008 v1, SEARCH-008 v2).
- **Règle 1b** : la table des passages 3, 4 et 7 reste valable ; aucun comportement serveur n'a changé dans les reprises 3 et 4.
- **Impact contrat** : rc 0, aucun impact.
- **DoD** : les lignes sont tenues. Les points observables sont renvoyés au Manual Test Plan, recopié dans les PR GitHub.
- **PR mises à jour**, sans nouvelle PR : corps refait avec la mention de la reprise après recette en tête.
- **Arbitrages humains** : les trois points du passage 1 restent ouverts, à trancher au merge.

## Sonar log

**Sonar : joué** sur l'instance SonarQube 26.12 locale du couloir forge-1 : 2 analyses complètes d'api-mail (build Release + 5 projets de tests sous OpenCover).

- **Pas de baseline** : c'est la première analyse du projet sur ce serveur (même cas que task-508 sur forge-2).
  - La période de nouveau code a été réglée à 1 jour (`NUMBER_OF_DAYS`) ; le serveur la mesure pourtant depuis l'analyse précédente (`new_lines` = 2).
  - La Phase 1 a donc été vérifiée **ligne à ligne** sur les 25 fichiers `.cs` du diff (`git diff -U0 origin/develop...HEAD` croisé avec `api/sources/lines`).
  - Les KPI « baseline → final » ne sont pas disponibles.
- Phase 1, après l'itération 1 : ✓ Quality Gate OK.
  - Aucune issue ouverte sur les fichiers touchés.
  - Aucun hotspot à revoir.
  - Toutes les lignes et conditions modifiées sont couvertes.
- Phase 1, itération 1 :
  - *Constat* : `BiologyInterpretation.cs:81` (`MetricLabelOf`) avait une condition non couverte, 7/8 (un code inconnu contenant « < »).
  - *Correctif* : test complété (`ReadReceived_AFreeTextCode_…` : « <H » compté sous son nom), commit ded483ab `test(sonar/new)`.
- Issues fixées : 0. Tests complétés : 1.
- Phase 2 (legacy) : non jouée (best-effort, optionnelle). Les 24 issues ouvertes sont toutes antérieures à la task.
- Build / tests : ✓ verts, sous l'analyse 2 : domaine 388, application 4568, infrastructure 750, api 1460, intégration 1504 (18 sautés), 0 échec. Vert marqué `--by sonar` sur ded483ab.

### Analyse après les reprises 3 et 4 (2026-12-15)

- Diff d'api-mail depuis `ded483ab` : tests, seed e2e et catalogue seulement (exclus de la couverture). Aucun code de production.
- Analyse complète à `b7be4f44` : ✓ Quality Gate OK. KPIs inchangés (bugs 11, vulnérabilités 4, smells 9, couverture 97,4 %, duplication 0,3 %, C / D / A, 0 hotspot).
- Itérations : 1 analyse, aucun fix.
- Build / tests : ✓ verts, 0 échec (domaine 388, application 4568, infrastructure 750, api 1461, intégration 1504 dont 18 sautés).
- Vert marqué `--by sonar` sur `b7be4f44`.

### KPIs qualité (final, sans baseline)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | — (première analyse) | OK | — |
| New coverage (lignes modifiées par la task) | — | 100 % des lignes et conditions modifiées | — |
| Bugs | — | 11 | — |
| Vulnerabilities | — | 4 | — |
| Security hotspots | — | 0 | — |
| Code smells | — | 9 | — |
| Coverage (projet) | — | 97,4 % | — |
| Duplication | — | 0,3 % | — |
| Reliability / Security / Maintainability | — | C / D / A | — |

## Lint log

### client-angular (/lint-angular)

- **Méthode** : contournement documenté par le playbook (`nx affected --projects=tag:scope:mss` ne restreint pas le périmètre). J'ai lancé `npx eslint --format json` sur les 13 fichiers `.ts` du diff, et attribué chaque message aux lignes ajoutées par `git diff -U0`.
- **Base** : `origin/feature/nova-mss-weda-integration`.

| Iter | Errors before | Errors after | Δ | Warnings before | Warnings after | Build | Tests |
|------|---------------|--------------|---|-----------------|----------------|-------|-------|
| 1 (auto-fix prettier) | 14 | 2 | −12 | 14 | 14 | ✓ | ✓ |
| 2 (manuel) | 2 | 0 | −2 | 14 | 14 | ✓ | ✓ |

- **Itération 1** : 12 `prettier/prettier` sur des lignes de la task (`functional.e2e.ts`, `biology-result.util.ts`, `biology-ack-panel.component.ts`), corrigés par `prettier --write`.
- **Itération 2** : 2 `jsdoc/require-jsdoc`, antérieurs à la task (`chooseFolderAction`, `depositForFolder` dans `functional.e2e.ts`). JSDoc ajoutée à la main.
- **Restent 14 warnings**, tous antérieurs à la task : `max-lines` sur des fichiers déjà longs, `jsdoc/require-example`.
- **Validation** : `tsc` des e2e propre ; `nx build weda2` vert ; `nx test mss-lib weda2` vert.
- **Commit** : 61c64503 `refactor(angular): eslint cleanup (/lint-angular) — task-467`, poussé. Vert marqué `--by lint-angular`.
- **Conventions** : rien à ajouter. Le formatage relève de l'auto-fixer, et les deux JSDoc corrigées sont du code ancien.

### Passe après les reprises 3 et 4 (2026-12-15)

- **Périmètre** : fichiers `.ts` changés depuis `61c64503` (`biology-value.component.ts`, `functional.e2e.ts` ; spec ignorée par ESLint).
- **Résultat** : 0 erreur, 5 warnings antérieurs (`jsdoc/require-example`, `max-lines`). Aucun fix, aucun commit.
- **Prettier** : le `.html` et le `.scss` de `biology-value` sont signalés, mais ils sont antérieurs et la task ne les touche pas. Laissés tels quels.
- **Validation** : `nx build weda2` vert ; `nx test weda2 mss-lib` vert. Vert marqué `--by lint-angular` sur `500079e2`.

## Lint mobile log

- `npm run lint` (`ng lint`) sur la branche de la task : **All files pass linting**. 0 erreur, 0 warning, aucune itération, aucun commit.
- Le vert de /develop tient : e80b1406, code inchangé depuis.
- Après les reprises 3 et 4 (2026-12-15) : `npm run lint` sur `ed78a81` donne **All files pass linting**, sans aucun commit. Le vert de /develop tient : `ed78a81`, code inchangé depuis.

## E2E log

Socle + 4 scénarios créés ou montés de version : E2E-BIO-001 (v4), E2E-BIO-008 (v1), E2E-BIO-009 (v1), E2E-SEARCH-008 (v2). Le périmètre `socle,E2E-BIO-001,E2E-BIO-008,E2E-BIO-009,E2E-SEARCH-008` est identique dans `scope.txt` et dans les deux `*-lane.json`. Passage du 2026-12-15, après les reprises 3 et 4.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail + client-mobile touchés | ✅ verte (jouée, 1er passage ; réutilisée au 2e, même empreinte) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 1 min 6 s de suite |
| angular | api-mail + client-angular touchés | ✅ verte (rejouée seule, 2e passage) | 6 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 31 s |

- **Code joué** : api-mail `b7be4f44`, client-mobile `ed78a81`, client-angular `500079e2`. Arbres propres.
- **Catalogue** : `Api/Mail/e2e/scenarios.yml`, sur la branche de la task.
- **1er passage** (voies concurrentes, montage commun) :
  - La voie mobile est verte (4/4).
  - La voie Angular est rouge sur E2E-SEARCH-008, aux deux essais, et E2E-BIO-001 est vert au 2e essai.
  - Signature unique : `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/INBOX`, par le proxy du serveur de dev weda2 (port 4200). L'échec survient dans `OtherDevice.mailBySubject`, avant toute assertion du parcours.
  - C'est la coupure connue du proxy en montage commun : c'est pour elle que la nuit joue ses voies l'une après l'autre. Elle est consignée au registre des flaky de `conventions/e2e.md`.
- **2e passage** (`lane_cache.py run`, même commande) :
  - La voie mobile est réutilisée : même empreinte, verte.
  - La voie Angular est jouée seule : 6/6 verts.
  - La porte rend 0, et c'est son verdict qui est reproduit ci-dessous.
- **Quarantaines** : aucune.
- **Divergences ouvertes** : E2E-SEARCH-008 [mobile] → task-451 (antérieure à la task).
- **Parcours touchés sans spec e2e modifié** : aucun (les specs e2e mobile et Angular sont modifiées).
- **Démontage** : complet. Les ports sont libres et aucun conteneur e2e ne reste ; seuls tournent les conteneurs persistants du couloir et `postgres-pgvector`.

Socle + 4 scénarios créés : E2E-BIO-001, E2E-BIO-008, E2E-BIO-009, E2E-SEARCH-008

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-001 | 4 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-008 | 1 | headless | Un résultat hors échelle signalé par le laboratoire apparaît dans les anormaux et à acquitter | ✅ | ✅ |
| E2E-BIO-009 | 1 | headless | La gravité d'un résultat est celle que le laboratoire a écrite, jamais l'écart aux bornes | ✅ | ✅ |
| E2E-SEARCH-008 | 2 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Divergences temporaires ouvertes** (1) :

- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/401 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/148 — label `awaiting-human-merge`
- `client-angular` (Azure DevOps, cible `feature/nova-mss-weda-integration`) : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12452 — label `awaiting-human-merge`. Corps abrégé : `pr.sh` a d'abord refusé le corps complet, `truncate` comptant en caractères Python alors qu'Azure compte en unités UTF-16 (4 000 → 4 001). Le détail complet est dans les PR GitHub.
- Ordre de merge (règle 11) : api-mail d'abord, puis client-mobile et client-angular.
- 2026-12-15, après les reprises 3 et 4 : corps des trois PR mis à jour (reprise après recette en tête). Le corps Azure est compact : 1 784 unités UTF-16.

## Retours de recette

### Recette du 2026-12-15 — **ko** (humain, poste)

Recette humaine sur le poste, avec la connexion PSC réelle, le proxy local et la boîte de test de Virginie. Le
code venait de copies jetables des trois branches : api-mail `ded483ab`, client-mobile `e80b140`, client-angular
`61c64503`. Elle a été arrêtée au premier écart. Les bases de dev ont été restaurées à leur état d'avant la recette.

**Vérifié conforme**

- weda2, lecture du mail (UID 5195, patient NESSI) : ASAT 45 UI/L (10–50) codé `H` affiché en **orange**
  (pastille et point de jauge), avec le libellé « Anormalement haut ». Sur `develop`, la même ligne était verte.

**À corriger par la reprise**

- **R1 — Une valeur `AA` hors bornes n'est pas affichée critique (weda2).**
  - Constat : INR 5,5 (bornes 2,0–5,0) codé `AA`, mail UID 5278 (patient REMOND). Pastille et point **orange**,
    badge orange, alors que le laboratoire a écrit « CriticallyAbnormal ».
  - Cause (`libs/mss/src/ui/biology-value/biology-value.component.ts`, `valueClass`) :
    - dans les bornes, la gravité vient du code (`flagSeverity`) ;
    - hors bornes, l'ancien calcul reconnaît `HH` et `LL` comme critiques, mais pas `AA`, puis déduit la gravité
      de l'écart aux bornes (0,5 / 3 = 17 %, donc `high`).
  - Le même code `AA` est donc rouge dans les bornes et orange hors bornes. Cela contredit la règle 1 de la task
    (critiques : `LL`, `HH`, `AA`).
  - Attendu : une valeur signalée prend sa gravité **du seul code du laboratoire**, qu'elle soit dans les bornes
    ou hors bornes. `LL`, `HH` et `AA` sont critiques (rouge) ; `L`, `H`, `A`, `LU`, `HU`, `<` et `>` sont simples
    (orange).
  - Vérifier le même cas sur le mobile, non vu en recette.
  - Preuve : test unitaire vu rouge sur le code actuel (`AA` hors bornes → `very-high`), et trou du filet :
    un scénario e2e ou un cas de scénario existant qui affirme la gravité d'une valeur `AA` hors bornes.

- **R2 — Supprimer l'escalade par l'écart aux bornes (décision humaine du 2026-12-15).**
  - Constat : aujourd'hui, une valeur `H` ou `L` qui sort de plus de 50 % de l'étendue normale devient rouge
    (« très haut » ou « très bas »), sans que le laboratoire l'ait jugée critique. C'est un comportement existant
    de `develop`.
  - Décision de l'humain, du 2026-12-15 : supprimer cette escalade, conformément à task-392. La gravité est le
    jugement du biologiste ; les bornes ne servent qu'à l'affichage.
  - Attendu sur weda2 et sur le mobile : une valeur `H` très hors bornes reste **orange**. Seuls `LL`, `HH` et
    `AA` sont rouges.
  - Preuve : un test unitaire vu rouge. Vérifier que ni la frise ni le widget des anormaux ne gardent leur propre
    escalade.

**Reprise demandée par l'humain le 2026-12-15** : `/develop task-467 --reprise` sur forge-1. La liste à corriger
est le passage 5 du `## Code Review Summary`, qui reprend R1 et R2.

**Non vérifié (recette arrêtée au premier écart)**

- Frise de la fiche patient pour `A` / `AA` (REMOND).
- Mobile : tout le Manual Test Plan.
- Valeur à comparateur (`>`) hors jauge, v1 remplacée par la v2, panne de l'API (étapes 6 à 8).

### Recette du 2026-12-15 (après les reprises 3 et 4) — **ok** (humain, poste)

Seconde recette humaine sur le poste, montée par `/recette` (`Tools/recette/recette.py`, montage en 123 s). Elle
s'est déroulée avec la connexion PSC réelle, le proxy local et la boîte de test de Virginie. Le code venait de
copies jetables des trois branches : api-mail `b7be4f44`, client-mobile `ed78a81`, client-angular `500079e2`. Ce sont
les commits approuvés aux passages 7 et 8. Les bases de dev n'ont pas été restaurées : après le merge, `develop`
porte ce code.

**Données proposées pour la recette** (INBOX de Virginie) :
- R1 : INR 5,5 `AA` (UID 5278, REMOND) et Fer `AA` (UID 5234), attendus en rouge ;
- R2 : Sodium 219 `H` (UID 15486, MARCHAND) et Chlore 171 `H` (UID 16046, ROGER), attendus en orange ;
- témoins : ASAT 45 `H` dans les bornes (UID 5195, NESSI), INR `A` (UID 5276 et 5277), `HH` (UID 5280) et `LL`
  (UID 5286).

**Verdict de l'humain** : recette **ok**, R1 et R2 jugés corrigés. Aucun écart n'a été relevé. La recherche par
patient REMOND remonte bien le mail UID 5278 : un doute en cours de recette, levé par l'humain lui-même.

**Non vérifié dans cette recette** : la panne de l'API (étapes 7 et 8 du Manual Test Plan), l'API n'ayant pas été
coupée. Les parcours e2e de la task restent couverts : socle, E2E-BIO-001 v4, BIO-008, BIO-009, SEARCH-008 v2.

## Timings

*(généré par `tools/timing/report.sh --task task-467 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 38 s | — | — | — | — |
| /develop | ok | 15 min 18 s | 20 (12 min 18 s) | 30 (2 h 15 min) | — | api-mail 9B/13T, client-mobile 6B/10T, client-angular 5B/7T, reprise 4 |
| /review-code | ok | 2 min 10 s | — | — | — | — |
| /sonar | ok | 33 min 01 s | 3 (4 min 31 s) | 15 (1 h 24 min) | 4 (2 min 58 s) | 1 itération(s), api-mail 3B/15T |
| /lint-angular | ok | 4 min 30 s | 2 (1 min 25 s) | 3 (4 min 54 s) | — | 1 itération(s), client-angular 2B/3T |
| /lint-mobile | ok | 30 s | — | — | — | — |
| /e2e | ok | 11 min 32 s | — | — | — | e2e ×6 (14 min 05 s) |
| /review | ok | 1 min 45 s | — | — | — | — |
| /tech-writer | ok | 13 s | — | — | — | — |
| /recette | ok | 8 min 29 s | — | — | — | — |
| **Total cycle** | | **1 h 18 min** | **25 (18 min 15 s)** | **48 (3 h 44 min)** | **4 (2 min 58 s)** | |

Autres commandes mesurées : lint ×3 (59 s)

## Merged

2026-12-15T12:40Z, par `/merge task-467 --i-tested` (humain, HAG).

- **Garde 2 ter forcée, décision humaine du 2026-12-15** (« on force /merge task-467 --i-tested ») : la nuit e2e du
  2026-12-15 était rouge sur E2E-FOLDER-005. Ce défaut vient de task-524, hors du périmètre de task-467 ; il est
  diagnostiqué dans `questions/merge-task-467.md` et corrigé par task-532. Toutes les autres gardes ont passé.
- `api-mail` : `014335e6` (PR #401). CI `develop` verte :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49541237832
- `client-mobile` : `aab4438` (PR #148). CI `develop` verte :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49541303864
- `client-angular` : PR !12452 complétée (squash) dans `feature/nova-mss-weda-integration`, `6dc0dccc`.
- Branches `fix/hpf-task-467-biologie-l-anomalie-du-laboratoire` supprimées (distantes et locales). Aucune staging.
