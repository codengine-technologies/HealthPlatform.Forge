# todo-task-499.md — Tableau de bord : boucles en retard et non affectées

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
**Reprises**: 4
**Dependencies**: task-498
**Epic**: E027

> **Origine.** Demande humaine du 2026-11-27 (« un widget au dashboard offrant une vision globale de l'état de la
> messagerie […] l'urgence des éléments très en retard doit ressortir »), phase de conception validée le même jour :
> `Docs/specs/anneau-de-traitement/` (spécification § 10 et § 11, maquettes section 4, revue de design § 3).
>
> **Lecture de la forge, à confirmer avant `/start`** : la décision 7 offrait deux formes, une tuile « Boucles
> ouvertes » ou l'enrichissement des tuiles existantes. La revue de design préfère la seconde, parce que la tuile
> unique doublerait « À traiter », « Pour moi » et « Bio à acquitter ». « D'accord pour le reste » est lu comme
> l'accord sur cette préférence. Si l'humain veut la tuile unique, cette task se réécrit avant d'être lancée.

## Objectif

Le tableau de bord dit ce qui **traîne** et ce que **personne n'a pris**. Les tuiles existantes gagnent « dont N en
retard », une tuile « Non affectées » s'ajoute, et un clic ouvre la liste correspondante. La légende des anneaux est
à portée depuis le tableau de bord.

### Ce qui est établi

Lecture du code au 2026-11-27 :

- **Tuiles existantes.**
  - weda2 (`libs/mss/src/features/dashboard/`) : « À traiter » (`mss-to-handle-kpi-tile`, lit `toHandleCount` de la
    Boîte de réception) et « Bio à acquitter » (`mss-biology-ack-pending-kpi-tile`,
    `GET api/v1/biology-acks/pending-summary`). Pas de tuile « Pour moi » : la puce de la liste en tient lieu.
  - Mobile (`src/app/features/dashboard/components/`) : « À traiter », « Pour moi », « Bio à acquitter ».
  - Chaque tuile est sous drapeau `dashboard_widget_*` (`Application/Constants/FeatureFlags.cs`).
- **Compteurs.** `ToHandleCount` et `ForMeCount` sont calculés **par requête à chaque appel** de la liste des
  dossiers (`MailController.ApplyWorkCountsAsync`, `MailHandlingRepository.CountToHandleByFolderAsync`,
  `MailAssignmentRepository.CountForMeAsync`). Aucun agrégat n'est tenu à jour.
- **Ouvrir une liste filtrée.** weda2 : paramètres d'adresse lus par `MssMailComponent.listenToQueryParams`
  (`toHandle`, `onlyPendingBiologyAck`, `ackAction`). Mobile : intention d'entrée
  (`MailStateService.requestInboxIntent`). Les vues « À traiter », « Pour moi » et « Bio à acquitter » sont servies
  par pages par le serveur.
- **L'ancienneté** est calculée sur le poste (task-498) : le serveur ne sait pas encore dire « en retard ».
- **Coût déjà connu** : la recherche est linéaire en taille de boîte sur une boîte de 11 000 messages (mesure du
  2026-11-09). Le coût des compteurs de travail n'a pas été mesuré à cette taille.

### Règles

1. **« En retard »** : une boucle ouverte qui a atteint le dernier seuil de sa catégorie (task-498, règles 1 à 3).
   Le serveur applique **la même règle** que les postes, avec les seuils de la boîte.
2. **Tuiles existantes** : chacune ajoute « dont N en retard » sous son nombre, sur son périmètre d'aujourd'hui.
   Rien ne s'affiche à zéro. La tuile « Bio à acquitter » met en avant le nombre de critiques.
   - weda2 : « À traiter », « Bio à acquitter ».
   - Mobile : « À traiter », « Pour moi », « Bio à acquitter ».
3. **Tuile « Non affectées »**, nouvelle, sous le drapeau `dashboard_widget_unassigned` : le nombre de boucles
   ouvertes sans attribution, sur le périmètre de la tuile « À traiter », et « dont N en retard ». Elle n'existe que
   dans une boîte d'au moins **deux personnes actives**.
4. **Un clic ouvre la liste.**
   - Sur le nombre : la vue d'aujourd'hui (« À traiter », « Pour moi », « Bio à acquitter ») ; pour « Non
     affectées », la vue « À traiter » réduite aux messages sans attribution.
   - Sur « dont N en retard » : la même vue, réduite aux boucles en retard. Un filtre actif « En retard » ou « Non
     affecté » est visible en tête de liste et se retire d'un geste.
   - Les listes filtrées sont servies par pages par le serveur : le nombre de lignes est celui de la tuile.
5. **Légende** : une icône d'aide sur la tuile « À traiter » ouvre la légende des anneaux (task-498).
6. **Performance — mesurer avant de choisir** (règle d'or 5).
   - Les compteurs du tableau de bord ont **leur propre appel**. Le chemin de la liste des messages et celui de la
     liste des dossiers ne s'alourdissent pas.
   - Le coût est mesuré **avant et après** sur une boîte d'au moins 10 000 messages, et consigné.
   - Si l'appel coûte plus que le calcul actuel de « À traiter » et « Pour moi » réunis, on ajoute un index sur les
     boucles ouvertes et on re-mesure. Un agrégat tenu à jour ne vient qu'ensuite, si l'index ne suffit pas.
   - Aucun compteur ne parcourt les messages sur le poste.
7. **En direct** : les nombres se mettent à jour quand une boucle est traitée, attribuée ou acquittée, par les
   évènements existants.

### Hors périmètre

- Une tuile unique « Boucles ouvertes » (non retenue, voir l'encadré).
- Les envois sans réponse (décision 9).
- Les deux définitions de « biologie à acquitter » (Boîte de réception pour le résumé, tout dossier pour « à
  traiter ») : relevées au § 12 de la spécification, à traiter dans une task dédiée. Ici, chaque tuile garde son
  périmètre.
- Une tuile « Pour moi » sur weda2.

## Definition of Done

- [ ] Build passes : api-mail, dtos-mss, `nx build weda2`, client-mobile (0 erreur).
- [ ] Tests pass : api-mail, `nx test mss-lib`, `nx test weda2`, client-mobile (0 échec).
- [ ] Tests unitaires (api-mail) de la règle « en retard » côté serveur : chaque catégorie avant et au dernier seuil ;
      biologie critique en heures ; message remis à traiter (la date du geste commande) ; message traité ou hors suivi
      (jamais en retard) ; seuils de la boîte modifiés. Chacun vu rouge.
- [ ] Test qui prouve que la règle du serveur et celle des postes **s'accordent** : mêmes cas, même verdict (jeu de
      cas partagé ou test d'intégration qui compare). Vu rouge.
- [ ] Test d'intégration de bout en bout pour l'appel des compteurs du tableau de bord : sur une boîte portant 3
      courriers à traiter dont 1 au-delà du dernier seuil, 1 biologie critique à acquitter depuis plus de 72 heures et
      1 message attribué à la personne, la réponse réelle rend les nombres et les « en retard » attendus pour « À
      traiter », « Pour moi », « Bio à acquitter » et « Non affectées ». Cas d'échec : un message traité, un « Pour
      info » et un message antérieur au suivi ne comptent nulle part. Vu rouge (règle 1b).
- [ ] Test d'intégration des listes filtrées « en retard » et « non affecté » : les messages rendus sont exactement
      ceux que les compteurs comptent, page par page, relus dans la réponse réelle. Vu rouge.
- [ ] Test d'intégration en boîte partagée (règle 14) : le délégataire traite un message en retard ; le titulaire
      relit les compteurs, qui ont baissé ; la trace du geste porte le délégataire. « Non affectées » est absent de la
      réponse pour une boîte à une seule personne active. Vu rouge.
- [ ] **Mesure** consignée dans le `## Develop log` : coût de l'appel des compteurs et de la liste des dossiers, avant
      et après, sur une boîte d'au moins 10 000 messages (`Tools/timing/measure.sh` ou `DbOperationScope`) ; plan
      d'exécution relu ; décision « index ou non » justifiée par les chiffres.
- [ ] Toute migration (index) relue : aucune donnée modifiée ni supprimée, descente propre (règle 7c).
- [ ] Drapeau `dashboard_widget_unassigned` déclaré et semé comme les autres ; tuile absente quand il est éteint.
- [ ] dtos-mss : contrats ajoutés publiés, api-mail bumpé ; `python Tools/contracts/contract_impact.py check` sans
      impact non adapté.
- [ ] Tests de composant, weda2 et mobile, vus rouges : « dont N en retard » affiché, absent à zéro ; tuile « Non
      affectées » absente en boîte à une personne ; chaque clic ouvre la bonne vue avec le bon filtre ; le filtre
      actif est visible et se retire ; l'icône d'aide ouvre la légende ; état « indisponible » si l'appel échoue.
- [ ] `data-testid` sur chaque nombre, chaque « en retard », la tuile et les filtres ; aucun texte en dur hors de la
      convention de chaque client.
- [ ] Mobile : référence Stitch de l'écran `home` mise à jour (`/stitch-design`, best-effort).
- [ ] Scénario **E2E-DASH-002** (version 1, `mobile: requis`, `angular: requis`) ajouté à
      `Api/Mail/e2e/scenarios.yml` et implémenté dans les deux clients : en boîte partagée, le test dépose un
      courrier à traiter arrivé au-delà du dernier seuil et un autre arrivé aujourd'hui, tous deux sans attribution.
      La tuile « À traiter » annonce « dont 1 en retard » et la tuile « Non affectées » compte les deux, comme le
      serveur les compte. Le praticien touche « dont 1 en retard » : la liste ne montre que le courrier ancien, filtre
      « En retard » visible. Il le marque « Traité » ; de retour au tableau de bord, « en retard » a disparu et « Non
      affectées » a baissé de un.
- [ ] E2E-DASH-001 rejoué vert, attendu inchangé.
- [ ] Aucune donnée de santé dans les journaux ni dans la réponse des compteurs (des nombres seulement).

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, ouvrir « Tableau de bord ».
- Mobile : `cd Client/Mobile && npm start`, onglet « Accueil ».
- Données : une boîte partagée avec un délégataire ; plusieurs courriers à traiter dont un arrivé il y a plus de 14
  jours ; un compte rendu de biologie critique à acquitter depuis plus de 72 heures ; un message attribué à soi.
- Référence visuelle : `Docs/specs/anneau-de-traitement/maquettes.html`, section 4, « Alternative : enrichir les
  tuiles existantes ».

1. Tableau de bord : « À traiter » affiche son nombre et « dont N en retard » ; « Bio à acquitter » met en avant le
   critique et son retard ; « Non affectées » affiche les messages que personne n'a pris.
2. Cliquer « dont N en retard » sous « À traiter » : la liste ne montre que les boucles en retard, le filtre « En
   retard » est visible. Le retirer : la vue « À traiter » complète revient.
3. Cliquer « Non affectées » : la liste ne montre que les messages sans attribution. En attribuer un : de retour au
   tableau de bord, le nombre a baissé.
4. Traiter le courrier en retard depuis un second poste (délégataire) : le tableau de bord du titulaire se met à
   jour sans rechargement.
5. Icône d'aide : la légende des anneaux s'ouvre.
6. Ouvrir une boîte à une seule personne : pas de tuile « Non affectées ».
7. Refaire 1 à 6 sur le mobile, avec la tuile « Pour moi ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — aide à l'organisation du cabinet, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — les compteurs ne portent aucun patient.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées. Les compteurs sont ceux de la boîte, vus de toute personne rattachée et active ;
  « Pour moi » est celui de la personne connectée. Sans verdict récent de l'opérateur, aucun compteur n'est rendu
  (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : aucun acte nouveau. Lire des compteurs n'ouvre aucune donnée de santé ; ouvrir un message
  depuis une liste filtrée est tracé comme aujourd'hui, au nom de la personne réelle.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui — compteurs calculés dans la base de la boîte, environnement HDS existant ; aucune donnée
  de santé nouvelle.
- **AIPD / impact RGPD** : inchangée — des nombres, aucune donnée de santé ni décision automatisée.

## Branches
- `api-mail` (pushed) : feat/task-499-tableau-de-bord-boucles-en-retard-et-non — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-499-tableau-de-bord-boucles-en-retard-et-non
- `client-mobile` (pushed) : feat/task-499-tableau-de-bord-boucles-en-retard-et-non — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/task-499-tableau-de-bord-boucles-en-retard-et-non
- `dtos-mss` (pushed, paresseuse) : feat/task-499-tableau-de-bord-boucles-en-retard-et-non, créée par `/develop` depuis `origin/develop` au premier contrat touché — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/task-499-tableau-de-bord-boucles-en-retard-et-non
- `client-angular` (code-only) : la forge écrit sur la branche extraite dans `Client/Angular/` — au /start : `feature/nova-mss-weda-integration` ; l'humain gère branche, commit, push, PR TFS

## Timings

*(généré par `tools/timing/report.sh --task task-499 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 56 s | — | — | — | — |
| /develop | ok | 9 min 54 s | 74 (26 min 48 s) | 115 (1 h 50 min) | — | dtos-mss 1B/0T, api-mail 58B/73T, client-mobile 5B/13T, client-angular 10B/29T, reprise 4 (e2e) |
| /review-code | ok | 3 min 16 s | — | — | — | passage 5 APPROVED |
| /sonar | skipped | 4.2 s | 3 (11 min 42 s) | 11 (31 min 47 s) | 4 (9 min 51 s) | api-mail 3B/11T, api-mail inchangé depuis l'analyse à 9cceef3a |
| /lint-angular | ok | 51 s | — | — | — | 0 erreur (après reprises 3-4) |
| /lint-mobile | ok | 45 s | — | — | — | 0 erreur (après reprises 3-4) |
| /e2e | ok | 42 min 49 s | — | — | — | e2e ×10 (2 h 44 min), vert (mobile 89, angular 109 + 3 flaky) |
| /review | ok | 15 min 47 s | 2 (1 min 32 s) | 3 (4 min 24 s) | — | client-mobile 1B/1T, client-angular 1B/2T, PRs #77, #386, #141 |
| /tech-writer | ok | 2 min 31 s | — | — | — | E027 v0.5 |
| /merge | ok | 6 min 15 s | — | — | — | PRs #77, #386, #141 mergées |
| **Total cycle** | | **1 h 23 min** | **79 (40 min 03 s)** | **129 (2 h 26 min)** | **4 (9 min 51 s)** | |

Autres commandes mesurées : lint ×9 (17 min 39 s), nuget-wait ×1 (15 s), restore ×1 (9.3 s)

## Develop log

Contrat commun fixé par l'orchestrateur avant le code (DTO publié, routes, règle « en retard » et ses instants de
coupure, jeu de cas partagé AGE-01 à AGE-12, libellés et `data-testid`, texte d'E2E-DASH-002) :
`scratchpad/t499/contract.md`. Puis trois agents en parallèle (api-mail, weda2, mobile), tests ciblés seulement ;
validation complète jouée ensuite par l'orchestrateur, une suite à la fois (voir « Validation complète »).

- Repos touchés : dtos-mss, api-mail, client-mobile, client-angular (code seul).
- DTOs publiés : `HealthPlatform.Dtos.Mss` **644.0.0** (`d316a770`, CI run 644 vert, attente mesurée `nuget-wait`) :
  `DashboardWorkCountersDto`, `WorkCounterDto`, `BiologyWorkCounterDto`. Pas de passe qualité (porteur de contrat).
- Interop : aucun changement.
- Serena : api-mail utilisé (18 recherches : `find_symbol` ×9, `find_referencing_symbols` ×6, `find_implementations`
  ×3) ; weda2 utilisé (7 recherches, complété par grep pour le texte) ; orchestrateur utilisé (~10 recherches pour
  fixer le contrat). client-mobile : pas de serveur Serena, `git grep`.

### api-mail

Commits (locaux puis poussés par l'orchestrateur après la validation) :

| SHA | Message |
|---|---|
| `e48a2b48` | chore(deps): bump HealthPlatform.Dtos.Mss to 644.0.0 (`Directory.Packages.props` + 13 `packages.lock.json`) |
| `cfd15661` | feat(dashboard): compteurs de travail — boucles en retard et non affectées (task-499) |
| `653f5c0f` | test(e2e): scénario E2E-DASH-002 — le tableau de bord dit ce qui traîne (task-499) |
| `d7a2f0fe` | test(perf): harnais de mesure des compteurs de travail sur 12 000 messages (task-499) |

Fichiers par rôle :
- Règle pure : `src/Application/Services/Mailboxes/OverdueRule.cs` (`AgingCategory`, `OverdueCutoffs`,
  `CutoffsAt`, `ReferenceDate`, `CategoryOf`, `IsOverdueLoop` ; boucle ouverte = `MailHandlingRule.IsToHandle`).
- Service : `src/Application/Services/Mailboxes/MailboxWorkCountersService.cs` (`IOverdueCutoffsProvider`,
  `IMailboxWorkCountersService` ; « Non affectées » `null` sous deux personnes actives ; registre injoignable →
  `null` + avertissement, le reste rendu ; une annulation n'est pas avalée).
- Forme SQL : `MailHandlingQueries.cs` (`Overdue`, `IsOverdue`, `IsUnassigned`, `AnchoredIn`,
  `CriticalPendingDocuments`), `MailPredicates.cs` (combinateur Et / Ou / Non, projection `OpenLoopFlags`).
- Dépôts : `MailHandlingRepository.CountInboxWorkAsync` (une requête) et `GetToHandleUidsPageAsync(…, WorkListFilter)` ;
  `MailAssignmentRepository.CountForMeWorkAsync`, `GetForMePageAsync(…, OverdueCutoffs?)` ;
  `BiologyAckRepository.GetPendingWorkAsync`, `GetOverduePendingMailUidsAsync` ; `BiologyInterpretation.CriticalCodes`
  (LL, HH, AA, partagés).
- Routes : `src/Api/Controllers/V1/DashboardController.cs` (`GET api/v1/dashboard/work-counters`, `[TraceExempt]`,
  verdict de l'opérateur par le middleware) ; paramètres `overdue` / `unassigned` sur `MailHandlingController`
  (`to-handle/page`), `MailAssignmentController` (`for-me/page`), `BiologyAcksController` (`pending-mail-uids/page`) ;
  `src/Api/Helpers/OverdueFilter.cs` ; DI.
- Drapeau `dashboard_widget_unassigned` : `FeatureFlags.DashboardWidgetUnassigned` (dans `All`, repli à froid
  `true`), semé dans `FlagsmithSeeder.cs`, ajouté à `FlagsmithMissingFlagIsolationTests` et
  `FeatureFlagEndpointIntegrationTests`.
- Aucun code d'erreur nouveau (`ErrorCatalog` inchangé), **aucune migration**.

Règle et coupures retenues :
- Référence : état `ToHandle` → `MailHandlingStates.At`, sinon `ArrivalDate`, à défaut `SentDate`.
- Catégorie : compte rendu critique en attente (message suivi) → critique ; sinon compte rendu signalé en attente →
  biologie ; sinon courrier.
- Coupures (`OverdueRule.CutoffsAt`) : critique `now − late h`, en retard si `ref <= coupure` ; biologie et courrier :
  début du jour parisien `aujourd'hui − late + 1` (`PractitionerDay.TimeZone`), en retard si `ref < coupure`. En SQL,
  comparaison aux mêmes instants, au type de la colonne ; aucune fonction de date dans la requête.
- « En retard » ⊂ « À traiter » ; « Pour moi en retard » = « Pour moi » ∩ boucles ouvertes en retard ;
  « Non affectées » = « À traiter » INBOX sans attribution ouverte (`MailAssignmentRule.IsOpen`).

Cas AGE : `OverdueRuleTests.TheSharedAgeCases_GiveTheVerdictOfTheContract` (AGE-01 à AGE-11) et
`AGE12_AMessagePutBackToHandle_IsDatedByTheGesture_NotByItsArrival`. Accord SQL / C# / contrat prouvé de bout en bout
par `FolderOperationsEndToEndTests.TheOverdueRuleInSql_AgreesWithTheRuleInMemory_AndWithTheContract_OnTheSharedAgeCases`
(horloge fixée au 2026-11-27 12:00 Paris, messages déposés à l'`INTERNALDATE` du cas, biologie H / HH, AGE-12 remis à
traiter avec un Message-ID entre chevrons ; verdicts du contrat, de la page `?overdue=true` + `toHandle.overdue`, et
de la règle C# sur les `MailDto` servis ; seuils par défaut puis courrier 2/5/8).

Comportement → test → mutation (26 mutations, toutes rouges sur leur assertion, compilation exigée ;
`scratchpad/t499/mutate.py`, `mutate.out`, `mut-*.log`) :

| # | Comportement | Test | Mutation |
|---|---|---|---|
| U1 | Dernier seuil du courrier | `OverdueRuleTests` | « late » → « second » |
| U2 | Jours calendaires de Paris | idem | `1 - late` → `-late` |
| U3 | Critique : 72 h pile en retard | idem | `<=` → `<` |
| U4 | Remis à traiter : la date du geste commande | AGE12 | référence = arrivée |
| U5 | Traité / hors suivi / Pour info jamais en retard | OnlyAnOpenLoop_IsOverdue | sans `IsToHandle` |
| U6 | Catégorie critique | TheCategory_… | critique → biologie |
| U7 | Seuils de la boîte appliqués | cas AGE, TheThresholdsOfTheMailbox | défauts forcés |
| I1 | SQL : remis à traiter daté du geste | accord AGE (intégration) | arrivée aussi pour les remis |
| I2 | SQL : critique inclusif | accord AGE | `<=` → `<` |
| I3 | SQL : biologie à ses seuils | accord AGE | seuils du courrier |
| I4 | SQL : critique = LL/HH/AA | accord AGE | tout signalé = critique |
| I5 | « en retard » ⊂ boucles ouvertes | `TheDashboardCounters_…`, `TheOverdueAndUnassignedLists_…` | sans `ToHandle` |
| I6 | « Non affectées » exclut les attributions ouvertes | DashboardCounters, Lists, `TheDelegateHandles…` | prédicat neutralisé |
| I7 | Compteur « en retard » | DashboardCounters, Lists, accord AGE | overdue = count |
| I8 | « Pour moi » en retard | DashboardCounters, Lists, DelegateHandles | `ToHandle` au lieu d'`Overdue` |
| I9 | Tuile bio : critique compté en heures | DashboardCounters, Lists | catégorie toujours biologie |
| I10 | Page bio `overdue` | Lists | `Intersect` → `Union` |
| I11 | Page À traiter `unassigned` | Lists | filtre ignoré |
| I12 | Page Pour moi `overdue` | Lists | filtre ignoré |
| I13 | « Non affectées » absent, boîte à une personne | `Unassigned_IsAbsent…` | seuil 2 → 1 |
| I14 | Registre injoignable : `null`, le reste rendu | `Unassigned_IsAbsent…` | exception non rattrapée → 500 |
| I15 | Page À traiter `overdue` | Lists, accord AGE | filtre ignoré |
| A1 | Ancre Message-ID entre chevrons | DashboardCounters, accord AGE | chevrons non retirés (d'abord vert : prémisse `KeepMessageIdChevronsAsync` ajoutée, puis rouge) |
| S1 | Service : « Non affectées » dès 2 personnes | `MailboxWorkCountersServiceTests` | seuil 2 → 3 |
| F1 | Drapeau déclaré avec sa politique | `FeatureFlagsConventionTests` (×2) | entrée de repli retirée |

Endpoints touchés d'après le diff, chacun avec son test d'intégration : `GET dashboard/work-counters` ;
`GET mail/folders/{f}/emails/to-handle/page` (`overdue`, `unassigned`, règle « À traiter » réécrite) ;
`GET mail/emails/for-me/page?overdue` ; `GET biology-acks/pending-mail-uids/page?overdue` ; `GET mail/folders`
(compteurs `ToHandleCount` / `ForMeCount`, ancre réécrite : suites FolderOperations, CountingQueries, MailListSources
vertes).

Boîte partagée (règle 14) : la délégataire traite le courrier en retard ; le titulaire relit `toHandle` −1, `overdue`
−1, « Pour moi » 2/1 → 1/0 ; le journal (vrai `AuditService` → `PostgresAuditSink` → `GET /audit/traces`) porte
`MailMarkedHandled` au nom de la délégataire (RPPS, rôle `Delegate`). Scénario de la DoD : 3 courriers (20 j attribué,
hier, aujourd'hui attribué), un critique HH de 4 j, un H de 2 j → `toHandle` 5/2, `forMe` 2/1, bio 2/1/1/1,
`unassigned` 3/1 ; un traité, un « Pour info » et un antérieur au suivi (plus de 14 j) ne sont nulle part.

**Mesure (règle 6), boîte de 12 000 messages** — harnais hors suite (`MSS_MEASURE_WORK_COUNTERS=1`), base construite
par le coureur de migrations de production ; 9 000 messages INBOX, 1 200 boucles ouvertes dont 1 092 en retard (cas
pessimiste). Médianes sur 25 tirs (rapports `scratchpad/t499/measure-*.md`) :

| Mesure | Code `develop` | 1er jet « ensembles » | Forme retenue |
|---|---|---|---|
| « À traiter » INBOX (`CountToHandleByFolderAsync`) | 109 ms (118 566 pages) | — | 78–89 ms |
| « Pour moi » (`CountForMeAsync`) | 31 ms | — | 22 ms |
| Liste des dossiers (`GET mail/folders`) | 260 ms | — | 215–229 ms |
| `CountInboxWorkAsync` (une requête) | — | 1 912–2 574 ms | 93–133 ms |
| « Pour moi » + retard | — | 1 096 ms | 40–48 ms |
| Tuile bio | — | — | 7–12 ms |
| **Appel `GET dashboard/work-counters`** | — | 1 745–3 276 ms | **172–196 ms** |
| `to-handle/page?overdue=true` | — | 944–1 024 ms | 177–188 ms |

Plans relus (`EXPLAIN (ANALYZE, BUFFERS)`) : l'ancre « égal OU égal sans chevrons » faisait parcourir les états pour
chaque message (nested loop) ; réécrite en une expression `CASE` comparée par égalité, elle sonde
`UX_MailHandlingStates_MessageId` par ligne. Le 1er jet relisait toute la Boîte de réception par catégorie
(1,5 M pages) ; la forme retenue est un prédicat ligne à ligne sur les seules boucles ouvertes (~15 ms au-delà de
« À traiter »). **Index : non.** L'index candidat `("FolderPath", COALESCE("ArrivalDate","SentDate"))`, essayé dans la
base mesurée, **dégrade** l'appel (288 ms au lieu de 172 ms, rapport `measure-experiment-index.md`). Aucune migration,
règle 7c sans objet. Voir « Arbitrage humain » plus bas pour l'écart restant.

E2E-DASH-002 v1 au catalogue (`e2e/scenarios.yml`, après E2E-DASH-001), `seed: [delegataire, boite-praticien]` comme
E2E-RING-003 ; aucune option ajoutée à l'outil e2e (`--arrived-days-ago` existe). `ScenarioCatalogTests` vert.

Passe qualité §Q (appliquée avant le commit de la fonctionnalité, tests ciblés rejoués verts) : forme « ensembles »
remplacée par des prédicats ligne à ligne ; `Unassigned(mails)` retiré ; une forme « Pour moi » en une requête essayée
puis écartée sur mesure ; `CriticalCodes` partagé. Contrôles 2b : S125 ×3 et S103 ×10 réécrits ; xUnit1045, S4457,
xUnit2032, CA1068, xUnit1051, CA1861, S1905, CA1826 : rien.

### client-mobile

Commits : `9fda336` feat(mobile): tableau de bord — « dont N en retard », tuile « Non affectées », listes filtrées ;
`9056ed4` test(mobile): jeu de cas partagé AGE-01 à AGE-12 ; `1aa13d0` test(mobile): E2E-DASH-002 ; `ae03365`
refactor(mobile): simplify pass (/simplify) — task-499. 40 fichiers.

- Contrat et API : `core/models/dashboard.model.ts` (nouveau) ; `mss-api.service.ts` (`getDashboardWorkCounters`,
  `getToHandlePage(…, filters)`, `getForMePage(…, overdue)`, `getOverdueBiologyAckPendingMailUids` page par page).
- Tableau de bord : `DashboardWorkCountersService` (fourni par `HomePage`, un appel partagé par les 4 tuiles, relu à
  chaque `refresh$`, panne → `unavailable`) ; tuiles « À traiter » (`to-handle-total` gardé), « Pour moi »,
  « Bio à acquitter » (critiques en avant, ventilation toujours lue dans `pending-summary`), « Non affectées »
  (`mss-unassigned-tile`, nouvelle) ; aide → `/treatment-ring-legend`.
- En direct : `handlingChanged$`, `assignmentChanged$`, `biologyAckChanged$` → `refresh.trigger()`, entre
  `ionViewWillEnter` et `ionViewDidLeave`.
- Liste : `InboxEntryIntent` + `overdue`, `unassigned` ; signaux `overdueFilter` / `unassignedFilter` remis à zéro au
  changement de boîte ; `mss-work-filter-bar` (nouveau) ; puce bio `@Input() overdue`.
- Tests (497 verts avant la passe, 927 ciblés verts après), chacun vu rouge (`scratchpad/t499/mobile/`, `mutate.py`,
  lots A/B/C : 20 + 13 + 2 rouges) : `mss-api.work-counters.spec` (M1, M2), `dashboard-work-counters.service.spec`
  (M7), `to-handle-tile` (M3, M4, M6, M7), `for-me-tile` (M7, M17), `biology-ack-pending-tile` (M7, M16),
  `unassigned-tile` (M5 : rendue à 0 dans une boîte d'une personne), `home.page` (M12, M13, M18), `inbox.page` (M8,
  M9, M17), `work-filter-bar` (M10), `inbox-biology-ack-chip` (M14), `mail-state.work-filters` (M11),
  `treatment-ring-aging.age-cases` (M15a : 5 rouges ; M15b : AGE-12). Algorithme d'ancienneté inchangé : les 12 cas
  AGE passent tels quels.
- E2E-DASH-002 : `e2e/specs/functional.spec.ts` (`isolateAging(other, 30)`, E2E-RING-003 pour la délégataire) ;
  `npx tsc --noEmit -p e2e/tsconfig.json` = 0. Non joué ici (joué par `/e2e`) ; mutations prévues : `overdue` ignoré
  par `getToHandlePage`, « dont N en retard » retiré du gabarit, compteurs non relus.
- Stitch : écran `home` (`8c3d240e346f42f8a4bbd55c57f98a70`) ; `edit_screens` lancé une fois, timeout, **non
  relancé** ; `get_project` : `updateTime` changé, capture inchangée au contrôle. À vérifier par l'humain dans
  l'interface Stitch.
- ESLint : 0 erreur, 0 avertissement sur les 35 fichiers touchés (specs et e2e compris), après la dernière
  modification. Contrôles 2b : rien.
- Choix : l'intention « Bio à acquitter » ouvre `{ filter: All, bioAck: true[, overdue] }` ; les filtres de travail
  tombent au changement manuel de filtre, de dossier ou de boîte.

### client-angular (weda2) — code seul

Branche extraite : `feature/nova-mss-weda-integration` (HEAD `3c8093c3`, arbre propre au départ). Aucune opération
git. CRLF partout, aucune fin de ligne mêlée.

#### client-angular — fichiers à commiter sur TFS (32 entrées, 36 fichiers)

Modifiés :
- `front/libs/mss/src/core/services/mss-api.service.ts` — appel des compteurs, `overdue` / `unassigned` des pages.
- `front/libs/mss/src/features/dashboard/mss-dashboard.component.{ts,html,spec.ts}` — store des compteurs fourni par
  l'écran, tuile « Non affectées » après « À traiter » sous `dashboard_widget_unassigned`.
- `front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.{ts,html,scss,spec.ts}`
  — nombre lu dans les compteurs, « dont N en retard », icône d'aide → légende des anneaux (fenêtre, Échap).
- `front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.{ts,html,scss,spec.ts}`
  — total, critiques, « en retard » ; répartition par geste gardée ; corrige au passage le libellé visible cassé
  « Adressage confrÃ¨re ».
- `front/libs/mss/src/features/mail/services/mail-state.service.ts` (+ `mail-state.service.handling.spec.ts`) —
  filtres `overdueFilter` / `unassignedFilter` envoyés avec les pages servies par le serveur.
- `front/libs/mss/src/features/mail/mss-mail.component.ts` (+ `mss-mail.component.list-sources.spec.ts`) —
  paramètres d'adresse `overdue=1`, `unassigned=1`.
- `front/libs/mss/src/features/mail/components/mail-list/mail-list.component.{ts,html,scss}`
  (+ `mail-list.chip-counters.spec.ts`, `mail-list.list-sources.spec.ts`, `mail-list.tag-view.spec.ts`) — bandeau des
  filtres actifs, retrait d'un geste.
- `front/libs/mss/src/features/mail/services/mail-assignment.service.{ts,spec.ts}` — sous « Non affecté », un
  message attribué sort de la liste.
- `front/e2e/mss-e2e/support/e2e-backend.ts`, `front/e2e/mss-e2e/specs/functional.e2e.ts` — E2E-DASH-002 v1.

Créés :
- `front/libs/mss/src/core/models/dashboard-work-counters.model.ts` — recopie du contrat (+ `WorkListFilters`).
- `front/libs/mss/src/core/services/mss-api.work-counters.service.spec.ts` — route et paramètres jusqu'à la requête.
- `front/libs/mss/src/core/utils/mail-aging.shared-cases.spec.ts` — jeu AGE-01 à AGE-12.
- `front/libs/mss/src/features/dashboard/services/dashboard-work-counters.store.{ts,spec.ts}` — un appel partagé,
  relu sur les évènements existants (SSE `handlingChanged$`, `assignmentChanged$`, `biologyAckChanged$` ;
  `notification$` ; `syncCompleted$`), `switchMap`.
- `front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.{ts,html,scss,spec.ts}`
  — tuile « Non affectées ».
- `front/libs/mss/src/features/mail/services/mail-state.service.work-filters.spec.ts`.

Tests (vitest ciblé `libs/mss` : 168 fichiers, 2 064 verts), chacun vu rouge (`scratchpad/t499/weda2/`, 26
mutations) : `mss-api.work-counters` (4 rouges avant le code ; M15, M25) ; `mail-aging.shared-cases` (M-AGE1 :
5 rouges ; M-AGE2 : AGE-12 ; M-AGE3 jours de 24 h : AGE-03) ; store (M1 à M5) ; `to-handle-kpi-tile` (7/8 rouges sur
HEAD ; M6, M7, M21, M22) ; `biology-ack-pending-kpi-tile` (M10, M11) ; `unassigned-kpi-tile` (M8, M9) ;
`mss-dashboard` (M12) ; `mail-state.work-filters` (M13, M26 ; M14 a survécu au premier jet, un test ajouté l'a fait
rougir) ; `mss-mail.list-sources` (M16, M17, M23) ; `mail-list.chip-counters` (M18, M19, M24) ;
`mail-assignment.service` (M20). Algorithme d'ancienneté inchangé.

E2E-DASH-002 : `functional.e2e.ts`, `scenario('E2E-DASH-002', 1)` ; `npx tsc --noEmit -p e2e/mss-e2e/tsconfig.json`
= 0 ; non joué ici. `nx build weda2 --skipNxCache` : OK. ESLint sur les 31 fichiers touchés : 0 erreur (49
avertissements antérieurs, sur des lignes non ajoutées) ; stylelint 0 ; prettier OK. Passe §Q : deux retouches
(ordre du constructeur de la tuile bio, `openPendingBiology`), specs rejoués verts.

### contract_impact

`python Tools/contracts/contract_impact.py check` : api-mcp, client-mobile, client-angular **sans impact** (seuls les
avertissements de lecture tolérante déjà connus). Remarque : le serveur omet les nuls (`WhenWritingNull`),
`unassigned` est donc **absent** de la réponse sous deux personnes ; les deux clients lisent
`counters()?.unassigned ?? null` (vérifié par l'orchestrateur).

### Arbitrage humain (à trancher au merge, ne bloque pas)

- **Règle 6, coût de l'appel** : l'appel des compteurs coûte ~150–190 ms en base (172–196 ms par HTTP) sur 12 000
  messages, contre 140 ms pour « À traiter » + « Pour moi » du code `develop`, soit 1,1 à 1,4 fois. La règle demande
  alors un index : essayé, il **dégrade** (288 ms). Elle prévoit ensuite un agrégat tenu à jour, que la
  spécification § 11 déconseille (« un anneau qui ment ») et que la forge n'a pas engagé. En contrepartie, la
  réécriture de l'ancre allège la liste des dossiers (« À traiter » 109 → ~80 ms ; `GET mail/folders` 260 → ~220 ms).

### Limites assumées

1. **Fuseau** : jours calendaires à l'heure de Paris côté serveur, à l'heure locale côté postes. Identique en
   métropole ; écart possible pour un poste outre-mer, sur la seule ligne de liste (les tuiles affichent les nombres
   du serveur).
2. **Périmètre biologie** : la tuile compte des comptes rendus (INBOX et sous-dossiers), la liste « en retard » des
   messages d'un dossier (spécification § 12, hors périmètre). `lastAction` + `overdue` = intersection.
3. **Attribution sur un message déjà traité** : compte dans « Pour moi », jamais dans « Pour moi en retard » (règle
   existante : le message n'est pas « à traiter »).
4. **Ancre réécrite** (« égal OU égal sans chevrons » → une expression) : équivalente pour des états et attributions
   enregistrés sans chevrons (`MailHandlingRule.AnchorOf`) ; touche aussi la règle « À traiter » de la liste des
   dossiers et des vues par tag, dont les suites restent vertes.
5. **weda2, en direct** : évènements écoutés sur `INBOX` ; un geste dans un sous-dossier n'est vu que par l'avis
   d'arrivée ou la synchronisation.
6. **Identifiant de test du nombre « À traiter »** : l'existant est gardé (`to-handle-kpi-total` weda2,
   `to-handle-total` mobile), comme le contrat le permettait.
7. **Stitch `home`** : édition non matérialisée au contrôle, à vérifier.

### Validation complète (orchestrateur, une suite à la fois)

- **api-mail** `d7a2f0fe` (poussé) : build 0 erreur, 0 avertissement ; domain 388, infrastructure 749, application
  4 438, api 1 399, intégration 1 404 (+17 ignorés, dont le harnais de mesure), tous verts.
- **client-mobile** `ae033658` (poussé) : `npm run build` OK ; suite complète 2 176 verts.
- **client-angular** (arbre, non commité) : `nx build weda2` OK ; `nx test mss-lib` 2 404 verts (203 fichiers) ;
  `nx test weda2` 2 684 verts (107 fichiers).
- **dtos-mss** `d316a770` (poussé) : build 0 erreur.
- Vert marqué (`Tools/green/green.py`) : api-mail, client-mobile, client-angular (arbre modifié), dtos-mss.
- DOD self-check : build, tests, unitaires de la règle (cas AGE), accord serveur / postes (AGE dans les trois dépôts
  + intégration SQL / C#), intégration compteurs, listes filtrées, boîte partagée, mesure et décision d'index, drapeau,
  dtos publiés et `contract_impact` sans impact, tests de composant weda2 et mobile, `data-testid`, E2E-DASH-002 au
  catalogue et dans les deux clients : **faits**. Différés : E2E-DASH-002 et E2E-DASH-001 joués par `/e2e` ; Stitch
  `home` à vérifier par l'humain ; observation manuelle (HAG).
- Next step : `/review task-499 --code`.

### Reprise 1 après /review

Constats du passage 1 (`## Code Review Summary`), corrigés par les trois agents d'origine ; points du plan de contrôle
par l'orchestrateur. Chaque correctif vu rouge (sur le code d'avant ou par mutation).

| Constat | Ce qui était faux | Correctif | Test | Preuve rouge |
|---|---|---|---|---|
| **B1** mobile | `unassigned` omis par le serveur (`WhenWritingNull`) : garde `!== null` vraie sur un champ absent, puis `TypeError` | modèle et e2e typés `unassigned?: … \| null` ; attente `!= null`, erreur explicite si le champ manque | `unassigned-tile` : tuile absente quand la clé est **absente** (fixture `delete`, prémisse `'unassigned' in served === false`) | mutation (garde `!== null`) : rouge, la fixture `null` reste verte ; e2e : `tsc` 0, joué par `/e2e` |
| **B1** weda2 | mêmes gardes (`not.toBeNull()`), départ à `{0,0}` inventé | gardes `!= null`, `servedUnassigned()` qui lève au lieu d'inventer un zéro, types optionnels | `unassigned-kpi-tile` : clé absente | rejeu de l'ancienne garde sur `{ toHandle }` : passe ; nouvelle : rouge ; mutation tuile : 2 rouges |
| **B2** weda2 | retour liste INBOX → tableau de bord : `connect()` + `setFolder('INBOX')` ne changeaient aucun signal, aucun `EventSource` | `MailEventsStreamService.enabled` devient un `signal` lu par l'effet : `connect()` rouvre le flux (service partagé, appelants relus avec Serena ; aussi le cas « liste recréée sur le même dossier ») | `dashboard-work-counters.store.live.spec.ts`, **vrai** service, `EventSource` simulé : (1) liste → release → tableau de bord → `MailHandlingChanged` → compteurs relus ; (2) liste recréée | 2 rouges sur le code d'avant |
| **A-S1** api-mail | risque : Message-ID nul → `CASE … IN` inconnu | aucun correctif : `ToQueryString` montre la compensation d'EF Core (`… IS NOT NULL` / `… IS NULL`) | `AMessageWithoutMessageId_IsToHandle_Overdue_AndUnassigned_InTheCountersAndTheFilteredList` (compteurs + page filtrée ; `ToHandleCount` de `GET mail/folders` inchangé) | vert d'emblée ; R1a et R1b (garde `MessageId != null` sur `IsUnassigned`, puis sur `IsReferencedBefore`) : rouges |
| **A-S2** api-mail | verdict de l'opérateur sans test sur la route des compteurs | `nameof(DashboardController)` dans la théorie | `MailboxDataRoutesRequireTheOperatorVerdictTests` | R2 (`[MailboxNotRequired]` posé) : rouge |
| **A-S5** api-mail | `IOverdueCutoffsProvider?` optionnel → 500 non typé | dépendance requise ; trois hôtes de test complétés (`AddProductionOverdueCutoffs`, `TryAdd`) | suites MailListSources, Hprim, SharedMailbox, `BiologyAcksControllerTests` | R3 (enregistrement retiré) : rouge |
| **A-S6** api-mail | comptage en mémoire | `GroupBy(_ => 1)` + `Count(prédicat)` en SQL | tests des compteurs, listes, délégataire, accord AGE | R4, R5 : rouges |
| **A-S3** api-mail | étiquettes du harnais fausses | « Existant, code de la branche » / « Nouveau » ; référence `develop` datée | harnais | — |
| **A-S7** | jeu AGE dans un fichier non versionné | versé par l'orchestrateur dans `specification.md` § 6.1 ; cité par les trois tests | — | — |
| **C-S1** mobile | tuile « Non affectées » « indisponible » en panne, même seul | absente en panne, comme weda2 | test remplacé | rouge sur le code d'avant |
| **C-S2** | mobile : `· N critiques` sans `data-testid` ; weda2 : `criticalOverdue` non affiché | `dashboard-biology-critical-overdue` dans les deux clients | specs des deux tuiles | mobile rouge sur le code d'avant ; weda2 2 rouges + mutation `>= 0` |
| **C-S4** | filtres de travail masqués mais posés (vue par tag ; mobile : repli `settleCountedChip`) | retirés à l'entrée en vue par tag (les deux) et au repli (mobile) | `inbox.page`, `inbox.page.chip-counters`, `mail-state.service.work-filters` | rouges sur le code d'avant |

- Commits : api-mail `b36d5140` fix(dashboard): reprise 1 …, `b572b7da` test(perf): étiquettes du harnais … ; client-mobile
  `c5cf23b` fix(mobile): reprise 1 …, `826965e` test(mobile): reprise 1 … ; weda2 : arbre de travail, + 2 fichiers à
  commiter sur TFS : `front/libs/mss/src/core/services/mail-events-stream.service.ts` (modifié, B2) et
  `front/libs/mss/src/features/dashboard/services/dashboard-work-counters.store.live.spec.ts` (créé, B2).
- Mesure rejouée (12 000 messages, deux tirs) : appel `GET dashboard/work-counters` **190–193 ms** (p95 197–223) ;
  référence `develop` du 2026-11-30 12:05 UTC : « À traiter » 109 ms + « Pour moi » 31 ms = 140 ms. Le comptage en
  SQL ne change pas le coût (115–132 ms contre 93–133 ms) : il reste celui de la règle « À traiter ». L'arbitrage
  humain du passage 1 est inchangé.
- Prévention : `conventions/angular.md` `chainage-optionnel-qui-ment`, variante « champ omis par le serveur »,
  Occurrences 3.
- Relecture des correctifs (Serena) : `OverdueFilter.ResolveAsync`, `CountInboxWorkAsync`, `MailPredicates.Flags`,
  `AddProductionBiologyAcks` (api-mail) ; `connect` / `disconnect` / `setFolder` / `reset` / `openTagView` (weda2).
  Effet de bord signalé (B2) : une liste recréée sur un **autre** dossier peut ouvrir un instant le flux du dossier
  précédent, de la même boîte, avant son `setFolder` ; la bascule de boîte passe par `reset()`.
- Tests ciblés : api-mail 639 + 41 + 171 verts ; mobile 357/357 ; weda2 vitest ciblé 2 070 verts ; builds OK ;
  `tsc` e2e 0 dans les deux clients ; eslint 0 erreur.
- Serena : api-mail 4 recherches (22 au total), weda2 6 recherches.

- **Validation complète après la reprise** (orchestrateur) : api-mail `b572b7da` (poussé) — build 0 erreur ; domain 388,
  infrastructure 749, application 4 438, api 1 400, intégration 1 404 verts (+17 ignorés) et **1 rouge pré-existant
  hors diff** : `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` (8
  « gagnants » rendant la même ligne ; rouge aussi isolé, et sur `origin/develop` d'après la mémoire du projet, task-465 ;
  **vert dans son lot** `~TenantRegistry` 62/62 ; la task ne touche ni le registre ni ce test). client-mobile `826965e0`
  (poussé) — build OK, 2 179 verts. client-angular (arbre) — `nx build weda2` OK, `mss-lib` 2 410 verts, `weda2`
  2 684 verts. Vert re-marqué : api-mail, client-mobile, client-angular.

### Reprise 2 après /review

| Constat | Ce qui était faux | Correctif | Test | Preuve rouge |
|---|---|---|---|---|
| **S1** api-mail | le chemin « zéro groupe » de `CountInboxWorkAsync` (`GroupBy(_ => 1)` → `SingleOrDefaultAsync` → `?? new InboxWorkCounts(0,0,0,0)`), créé par la reprise 1, n'avait aucun test d'intégration | aucun correctif de code : le test fixe le comportement | `FolderOperationsEndToEndTests.AMailboxWithoutAnyOpenLoop_ServesEveryTileAtZero` : boîte partagée à deux messages, aucun à traiter (un traité, un antérieur au suivi) ; `GET dashboard/work-counters` → 200, `toHandle` 0/0, `forMe` 0/0, `biologyPending` 0/0/0/0, `unassigned` présent à 0/0 | R6 (`?? …` → `!`) : rouge, « attendu 200, reçu 500 », `NullReferenceException` ; restauré, build 0 erreur |

- `CountForMeWorkAsync` (deux `CountAsync`) et `GetPendingWorkAsync` (comptage en mémoire) rendent 0 sur un ensemble
  vide ; le même test les lit à zéro.
- Commit api-mail `7667ce98` test(dashboard): reprise 2 — boîte sans boucle ouverte, compteurs à zéro (poussé ; fichier
  de test seul). Tests : build 0 erreur ; tests task-499 des compteurs 7/7 ; `MailboxWorkCountersServiceTests` 7/7 ;
  contrôles 2b : rien. Suite complète non rejouée (test seul) : vert non re-marqué, rejoué par `/sonar` et vérifié par
  `/review`.

## Sonar log

- Serveur SonarQube 25.6.0 (`sonar.token`), projet `healthplatform-api-mail`. Deux analyses complètes (build Release +
  5 suites OpenCover). Baseline = dernière analyse du serveur avant la task (2026-11-18, `develop` d'alors).
- **Phase 1 (nouveau code de la task)** : ✓. Le Quality Gate du projet reste en ERROR, mais pas du fait de la task :
  sa période de nouveau code court depuis le 2026-04-17 (`PREVIOUS_VERSION`) et englobe les tasks déjà mergées
  (101 constats, 14 hotspots non revus ; **aucun hotspot et aucun constat de la task** dans ses fichiers).
  - Constats de la task, corrigés : `CA1822` (`ReceiveWorkBoxAsync` statique) ; `CA1866` (`StartsWith("<")` dans un
    `ExecuteUpdateAsync` EF : surcharge `string` exigée par Npgsql, `#pragma` justifié) ; code mort `WorkListFilter.None`
    retiré. Commit `f7742edd`.
  - Constat restant dans un fichier de la task, **pas de la task** : `S103` `BiologyAcksController.cs:64` (ligne de
    task-397, 2026-10-29, non modifiée).
  - Couverture : lignes ajoutées par la task 228, couvertes 97,4 % (cible 95 %). Test ajouté pour la garde
    « dossier vide » de `GetOverduePendingMailUidsAsync` (`test(sonar/new)` `9cceef3a`), vu rouge en neutralisant la garde
    (2 rouges « No exception was thrown »). Restent partielles : branches du geste « remis à traiter » d'une biologie
    (`BiologyAckRepository` 408-412), boîte sans date de suivi (`MailHandlingQueries` 174), accesseurs de `OpenLoopFlags`
    lus en SQL seulement.
- **Phase 2 (dette ancienne)** : non jouée (best-effort, hors chemin critique).
- Build / tests : ✓ vert sur `9cceef3a` (Release) — domain 388, application 4 440, infrastructure 749, api 1 400,
  intégration 1 406 (+17 ignorés). À la première analyse, deux flaky pré-existants hors diff du registre
  (`AttachMailboxAsync_UnderConcurrency`, `DetachMailbox_OfTheOnlyDefault_LeavesNoDefault`, vert 2/2 isolé) ; seconde
  analyse entièrement verte. Vert marqué (`--by sonar`).
- `conventions/csharp.md` : CA1822 Occurrences 4, CA1866 Occurrences 2.
- **Après les reprises 3 et 4** (e2e seulement) : api-mail inchangé depuis `9cceef3a`, analysé et marqué vert par `/sonar` : skip mesuré, KPIs ci-dessous toujours valables.

### KPIs qualité (baseline → final)

| Métrique | Baseline (2026-11-18) | Final (`9cceef3a`) | Δ |
|---|---|---|---|
| Quality Gate (new code) | ERROR | ERROR | → (période depuis le 2026-04-17, constats d'autres tasks) |
| New coverage | 97,7 % | 97,5 % | −0,2 pt |
| Bugs | 2 | 2 | 0 |
| Vulnerabilities | 2 | 2 | 0 |
| Security hotspots | 16 | 16 | 0 |
| Code smells | 95 | 97 | +2 (hors fichiers de la task : code mergé depuis le 18/11) |
| Coverage (projet) | 97,7 % | 97,6 % | −0,1 pt |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | D / D / A | D / D / A | → |

## Lint log

- `npx nx affected -t lint --base=origin/next --head=HEAD --parallel=3 --projects=tag:scope:mss` (arbre de
  `feature/nova-mss-weda-integration`, reprise 1 comprise) : **0 erreur**, 13 cibles réussies (avertissements seulement,
  antérieurs à la task : `require-example` hors lignes ajoutées, `max-lines`). Aucune itération, aucun fichier modifié ;
  le vert de `/develop` (reprise 1 : `nx build weda2`, mss-lib 2 410, weda2 2 684) tient.
- **Après les reprises 3 et 4** (e2e seulement) : même commande sur l'arbre final : **0 erreur**, 13 cibles réussies
  (avertissements antérieurs). Aucune itération, aucun fichier modifié.

## Lint mobile log

- `npm run lint` sur `feat/task-499-tableau-de-bord-boucles-en-retard-et-non` (`826965e`) : **All files pass linting**.
  Aucune itération, aucun commit ; le vert de `/develop` (reprise 1 : build OK, 2 179 verts) tient.
- **Après les reprises 3 et 4** (e2e seulement) : `npm run lint` sur `80e7d48` : **All files pass linting**. Aucune
  itération, aucun commit.

## E2E log

Run final du 2026-11-30, sur le code approuvé au passage 5 (après les reprises 3 et 4). Voies jouées en entier par
`Tools/e2e/lane_cache.py`. Démontage vérifié : ports libres, aucun conteneur e2e résiduel.

| Voie | Jouée / réutilisée | Dépôts | Résultat |
|---|---|---|---|
| mobile | jouée | api-mail `9cceef3a`, client-mobile `80e7d487` | **vert** — 89 verts, 0 flaky, 0 rouge, parité verte |
| angular | jouée | api-mail `9cceef3a`, weda2 arbre de la task sur `3c8093c3` | **vert** — 109 verts, 3 flaky, 0 rouge, parité verte |

Porte (`mss.mail.e2e gate`) : code 0.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (3) :

- [angular] « recherche — composer ses critères puis lancer la recherche » (E2E-SEARCH-001)
- [angular] « weda — dossier Weda du patient, ouverture, puis import à la demande dans un dossier » (E2E-WEDA-002)
- [angular] « tableau de bord — « dont N en retard » et « Non affectées » : comptés par le serveur, ils ouvrent la liste filtrée » (E2E-DASH-002)

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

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
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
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
| E2E-DASH-002 | 1 | headless | Le tableau de bord dit ce qui traîne et ce que personne n'a pris, et ouvre la liste filtrée | ⚠️ flaky | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ⚠️ flaky | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 1 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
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
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ⚠️ flaky | — |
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
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |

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

**Signal de la forge — E2E-DASH-002 (Angular) toujours flaky**, test neuf de la task : premier essai rouge au bout de
90 s sur `waitForWorkCounters` (« Non affectées » 17 au lieu de 18, « en retard » +1 bien vu), alors que
`waitForDepositsCounted` venait de voir les **deux** dépôts rangés dans les listes filtrées. Le point de départ stable
ne suffit donc pas : un **autre** message de la boîte partagée quitte « non affecté » pendant le parcours (base
mouvante), ou le delta global doit être remplacé par l'appartenance des deux dépôts. Inscrit au registre des flaky ;
task de stabilisation proposée. Le mobile, qui mesure son delta après `analyse` et un départ stable, est vert sans flaky.

Historique : le run précédent (même jour) était **rouge** sur E2E-DETAIL-004 — course du helper e2e
`openSidePanelSection`, pas le code de la task (reprises 3 et 4) ; un premier essai avait été coupé par un redémarrage du
poste.

## PRs

- `dtos-mss` : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/77 — `awaiting-human-merge`
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/386 — `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/141 — `awaiting-human-merge`
  (⚠️ 3 specs d'animation de l'anneau rouges à l'identique sur `origin/develop`, réglage « animations réduites » du poste)
- `client-angular` : code-only — humain gère commit/push TFS et ouverture PR, sur `feature/nova-mss-weda-integration`.
  Fichiers modifiés (raisons : `## Develop log`, « client-angular — fichiers à commiter sur TFS », et reprises 1, 3, 4) :
  - `front/e2e/mss-e2e/specs/functional.e2e.ts`
  - `front/e2e/mss-e2e/support/e2e-backend.ts`
  - `front/e2e/mss-e2e/support/weda.ts`
  - `front/libs/mss/src/core/services/mail-events-stream.service.ts`
  - `front/libs/mss/src/core/services/mss-api.service.ts`
  - `front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.html`
  - `front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.scss`
  - `front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.spec.ts`
  - `front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.ts`
  - `front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.html`
  - `front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.scss`
  - `front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.spec.ts`
  - `front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.ts`
  - `front/libs/mss/src/features/dashboard/mss-dashboard.component.html`
  - `front/libs/mss/src/features/dashboard/mss-dashboard.component.spec.ts`
  - `front/libs/mss/src/features/dashboard/mss-dashboard.component.ts`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.chip-counters.spec.ts`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.component.html`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.component.scss`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.component.ts`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.list-sources.spec.ts`
  - `front/libs/mss/src/features/mail/components/mail-list/mail-list.tag-view.spec.ts`
  - `front/libs/mss/src/features/mail/mss-mail.component.list-sources.spec.ts`
  - `front/libs/mss/src/features/mail/mss-mail.component.ts`
  - `front/libs/mss/src/features/mail/services/mail-assignment.service.spec.ts`
  - `front/libs/mss/src/features/mail/services/mail-assignment.service.ts`
  - `front/libs/mss/src/features/mail/services/mail-state.service.handling.spec.ts`
  - `front/libs/mss/src/features/mail/services/mail-state.service.ts`
  - `front/libs/mss/src/core/models/dashboard-work-counters.model.ts`
  - `front/libs/mss/src/core/services/mss-api.work-counters.service.spec.ts`
  - `front/libs/mss/src/core/utils/mail-aging.shared-cases.spec.ts`
  - `front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/`
  - `front/libs/mss/src/features/dashboard/services/`
  - `front/libs/mss/src/features/mail/services/mail-state.service.work-filters.spec.ts`

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Revue par deux relecteurs indépendants (code et exigences, pas les conclusions de la forge) : api-mail (APPROVED,
7 suggestions) et clients (CHANGES REQUESTED, 2 bloquants). Sur : api-mail `d7a2f0fe`, client-mobile `ae03365`,
dtos-mss `d316a770`, client-angular arbre de travail sur `feature/nova-mss-weda-integration` (`3c8093c3` + modifications).

- **4a (règle 1b)** : chaque comportement atteignable par un endpoint a son test d'intégration sur la vraie pile, lu
  dans la réponse réelle, avec sa preuve rouge (tableau du `## Develop log`, tests vérifiés par le relecteur) :
  `GET dashboard/work-counters` (`TheDashboardCounters_…`, accord AGE, `TheDelegateHandles…`,
  `Unassigned_IsAbsent…`), pages `to-handle` / `for-me` / `pending-mail-uids` filtrées (`TheOverdueAndUnassignedLists_…`),
  `GET mail/folders` après réécriture de l'ancre (suites existantes, A1). Trous : Message-ID nul (A-S1) et verdict de
  l'opérateur sans test (A-S2), repris ci-dessous.
- **4b (DOD)** : E2E-DASH-002 v1 au catalogue, `scenario('E2E-DASH-002', 1)` dans les deux clients.
- **4c** : `contract_impact.py check` — api-mcp : aucun impact ; client-mobile : aucun impact ; client-angular : aucun
  impact (avertissements de lecture tolérante déjà connus).
- Serena : relecteur api-mail utilisé (7 recherches) ; relecteur clients utilisé sur weda2 (6 recherches), git grep sur
  le mobile.

#### À corriger par la reprise

1. **B1 — les deux E2E-DASH-002 : `unassigned` absent pris pour présent** (bloquant). api-mail sérialise avec
   `WhenWritingNull` : sous deux personnes actives, ou registre injoignable, `unassigned` est **absent**, pas `null`.
   Mobile : `waitForWorkCounters(…, c => c.unassigned !== null)` puis `before.unassigned as E2eWorkCounter` →
   `TypeError` à chaque essai, rouge au bout de 90 s avec un diagnostic faux. weda2 : `workCountersWithUnassigned` et
   `expectDashboardShowsServerCounters` (`expect(read.unassigned).not.toBeNull()`), puis
   `start.unassigned ?? { count: 0, overdue: 0 }` → attente de 2 au lieu de N+2. Correctif : attendre
   `unassigned != null` / `toBeTruthy()` ; typer `unassigned?: WorkCounterDto | null` dans les modèles des deux clients
   et les deux `e2e-backend.ts` ; un test de tuile, dans chaque client, avec la clé **absente** (les fixtures ne
   posent aujourd'hui que `null`, une forme que le serveur ne sert jamais). **Récidive de lecture** de
   `conventions/angular.md` `chainage-optionnel-qui-ment` : incrémenter ses Occurrences, et y ajouter la variante
   « champ omis par le serveur (`WhenWritingNull`) ≠ `null` ».
2. **B2 — weda2 : pas de mise à jour en direct en revenant de la liste INBOX** (bloquant, règle 7).
   `dashboard-work-counters.store.ts` `listenToLiveEvents` fait `connect()` puis `setFolder('INBOX')` ; la liste
   détruite a appelé `disconnect()` en laissant `currentFolder = 'INBOX'` : le signal ne change pas, l'effet de
   `MailEventsStreamService` ne repasse pas, aucun `EventSource` n'est ouvert jusqu'au prochain jeton. Correctif dans
   le store ou dans `connect()` (service partagé : vérifier ses appelants avec Serena), et un test qui joue le **vrai**
   service sur ce parcours (liste INBOX → tableau de bord → évènement), vu rouge.
3. **A-S1 — api-mail : Message-ID nul** (`MailHandlingQueries.HasAnchorIn`, `.Not()` lignes ~109 et ~170, projection
   `MailPredicates.Flags`). `Mail.MessageId` peut être nul ; `CASE … IN (sous-requête)` vaut `NULL`, et sa négation
   aussi, selon la compensation des nuls d'EF Core. Risque : un courrier sans Message-ID, ancien, compte dans « À
   traiter » mais jamais dans « en retard » ni « Non affectées » (la règle en mémoire et les postes le disent en
   retard), ou un booléen `NULL` dans la projection. Prouver par un test d'intégration (Message-ID nul sur
   `work-counters` et `?overdue=true&unassigned=true`), corriger si rouge, et consigner la preuve.
4. **A-S2 — api-mail : verdict de l'opérateur sans test** : ajouter `nameof(DashboardController)` à la théorie
   `MailboxDataRoutesRequireTheOperatorVerdictTests` (règle 14), vu rouge en posant `[MailboxNotRequired]`.
5. **A-S7 — jeu de cas AGE versionné** : le tableau AGE-01 à AGE-12 n'existe que dans un fichier de travail non
   versionné. Le verser dans `Docs/specs/anneau-de-traitement/specification.md` (§ 6) et citer cette source dans les
   trois tests.
6. **C-S1 — mobile : tuile « Non affectées » en panne** : elle affiche « indisponible » même dans une boîte d'une
   personne. Aligner sur weda2 : absente en panne, « À traiter » dit la panne.
7. **C-S2 — biologie, critique en retard** : mobile, `· N critiques` en retard sans `data-testid` (DoD) ; weda2
   n'affiche pas `criticalOverdue`. Aligner les deux clients, `data-testid` `dashboard-biology-critical-overdue`.
8. **C-S4 — filtres de travail masqués mais toujours posés** : à l'entrée en vue par tag (les deux clients) et au repli
   automatique `settleCountedChip` du mobile, retirer les filtres de travail.
9. **A-S5 — `IOverdueCutoffsProvider?` optionnel** dans trois contrôleurs : une dépendance manquante devient un 500
   non typé à la première requête filtrée. Le rendre requis (ou dire pourquoi il est optionnel).
10. **A-S6 — `CountInboxWorkAsync`** matérialise une ligne par boucle ouverte pour compter en mémoire : compter en
    SQL, puis rejouer la mesure de l'appel (harnais `MSS_MEASURE_WORK_COUNTERS=1`) et corriger les étiquettes du
    harnais (A-S3 : « AVANT » mesure la branche, « GET mail/folders, code inchangé » est faux).

#### Arbitrage humain

- **Règle 6, coût de l'appel** (A-S3) : 172–196 ms sur 12 000 messages, 1,2 à 1,4 fois « À traiter » + « Pour moi »
  de `develop` (1,6 à 1,8 fois après la réécriture de l'ancre, qui allège la liste des dossiers). L'index essayé,
  non partiel, dégrade ; la spécification § 11 parle d'un index **partiel**, puis d'un agrégat qu'elle déconseille.
  Le coût dominant est la règle « À traiter » existante (~80 000 pages), « en retard » n'ajoute que 15 à 40 ms.
  Recommandation de la forge : accepter en l'état, et ouvrir une task de performance de la règle « À traiter »
  si le banc le demande.
- **« Bio à acquitter » : comptes rendus contre messages** (A-S4, C-S3) : la tuile compte des comptes rendus (INBOX et
  sous-dossiers), la liste montre des messages d'un dossier ; la règle 4 (« le nombre de lignes est celui de la
  tuile ») ne peut pas tenir. Hors périmètre de la task (spécification § 12) : à trancher dans la task dédiée.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur indépendant sur le diff de la reprise (api-mail `d7a2f0fe..b572b7da`, client-mobile `ae03365..826965e`,
weda2 arbre de travail, plan de contrôle). **Ce que le correctif a cassé** : rien. `MailEventsStreamService.enabled` en
signal : pas de double `EventSource`, pas de boucle, pas de mauvaise boîte (`reset()` par `MSS_RESETTABLE_STORES`),
bail inchangé ; gain : une liste recréée sur le même dossier rouvre maintenant son flux. `IOverdueCutoffsProvider`
requis : enregistré sans condition par `AddInfrastructure` ; seul `BiologyAcksControllerTests` construit un contrôleur
à la main, complété. Mobile `setWorkFilters({})` : appelants tous en vue par tag ; le repli ne joue que sur un compteur
à 0. Les **10 constats du passage 1 sont corrigés**, chacun avec un test qui peut rougir. 4c : `contract_impact` —
api-mcp, client-mobile, client-angular : aucun impact. Serena : utilisé (5 appels sur serena-angular), git grep pour
api-mail et le mobile.

#### À corriger par la reprise

1. **S1 — api-mail, boîte sans boucle ouverte non prouvée** (règle 1b). La reprise 1 a créé le chemin
   `MailHandlingRepository.CountInboxWorkAsync` → zéro groupe → `?? new InboxWorkCounts(0,0,0,0)`. Aucun test
   d'intégration n'appelle `GET dashboard/work-counters` sur une boîte sans « À traiter » : si le `??` disparaît, toute
   boîte neuve ou vidée rend un 500 sur le tableau de bord, et rien ne rougit. Ajouter le cas « boîte sans message à
   traiter → `toHandle`, `forMe`, `biologyPending` à zéro, `200` » (et `unassigned` à zéro en boîte partagée), vu rouge
   en retirant le `??`.

#### Pour information (aucune action)

- **S2 — weda2** : en venant du tableau de bord vers un autre dossier, `connect()` relance l'effet avant le `setFolder`
  de la liste : un `EventSource` est construit sur `INBOX` puis fermé dans le même tick. Aucun évènement d'un autre
  dossier livré, jamais une autre boîte ; coût : une requête SSE avortée. Déjà consigné à la reprise 1.

#### Arbitrage humain

Inchangé depuis le passage 1 (coût de l'appel, règle 6 ; « Bio à acquitter », comptes rendus contre messages).

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

Relecteur indépendant sur `b572b7da..7667ce98` (un commit de test). `AMailboxWithoutAnyOpenLoop_ServesEveryTileAtZero` passe
par la vraie pile ; sa boîte n'a aucune boucle ouverte (prémisses relues du serveur : `ToHandleCount` INBOX = 0, même
filtre que `CountInboxWorkAsync`, 2 messages en base) ; la preuve R6 est cohérente avec le code (`record` → `null` →
`NullReferenceException` → 500). Aucun effet de bord (index 4999, base et boîte propres au test). **S1 du passage 2
corrigé.** Aucun bloquant, aucune suggestion. 4c : `contract_impact` — api-mcp, client-mobile, client-angular : aucun
impact.

- **approved at** : api-mail `7667ce98`, client-mobile `826965e0`, dtos-mss `d316a770`, client-angular arbre de travail sur
  `feature/nova-mss-weda-integration` (`3c8093c3` + modifications de la task, reprises 1 comprises).
- Vert : api-mail à rejouer (reprise 2 = test seul, non re-marqué) ; client-mobile, client-angular, dtos-mss marqués.
- Arbitrage humain ouvert : inchangé depuis le passage 1.

### Constat de `/e2e` (2026-11-30) — reprise 3

#### À corriger par la reprise

1. **E-B1 — weda2 : E2E-DETAIL-004 rouge, régression de la task** (bloquant). Le panneau « Actions & dossier » est
   re-rendu en boucle au message suivant : `mail-rail-icon-ring` n'est jamais stable. Vert à la task-501 sur le même
   weda2, rouge 3/3 avec la task. Trouver la cause (suspect : B2, flux SSE rouvert à chaque recréation de la liste →
   relectures ; sinon un `effect` des filtres de travail), corriger sans perdre B2 (le tableau de bord doit toujours
   rouvrir son flux en revenant de la liste INBOX), un test de composant ou de service vu rouge sur la boucle, puis
   **E2E-DETAIL-004 rejoué seul et vu vert** (banc `--serve-only` déjà monté, `out/session.env`), et E2E-DASH-002 aussi.
2. **E-S1 — E2E-DASH-002 flaky dans les deux voies** (nouveau test, vert au second essai). Lire la signature du premier
   essai dans les rapports (`$TEMP/forge-e2e/task-499/{mobile,angular}-report.json`) et rendre le test stable
   (`conventions/e2e.md` : état relu du serveur, attentes explicites). Un test neuf ne naît pas flaky.

### Passage 4 (revue anticipée, après la reprise 3) — CHANGES REQUESTED

Relecteur indépendant sur le diff de la reprise 3 (e2e seulement : mobile `826965e..8704858`, weda2 `weda.ts`,
`e2e-backend.ts`, `functional.e2e.ts`, `conventions/e2e.md`). **Diagnostic d'E-B1 confirmé** : le journal d'appel du
rapport porte **une seule** ligne « element was detached » (pas de re-rendu sans fin), la capture montre le panneau
déplié par la puce ; le helper ne masque pas une icône du rail en panne (section visible ⇔ panneau déplié ⇔ rail absent ;
aucun appelant ne prouve le clic du rail). **E-S1** : l'attente « chaque dépôt compté » lit la même source que les
compteurs dans les deux clients, deltas en `toEqual` exact. 4c : `contract_impact` — aucun impact pour les trois
consommateurs.

#### À corriger par la reprise

1. **B1 (récidive d'E-B1) — weda2, E2E-DETAIL-004 : « la puce ouvre la section » n'est pas prouvé** (vert qui ment).
   `functional.e2e.ts:943-948` : après `mail-summary-chip-ack.click()`, `expectAckUnderRing` → `openSidePanelSection`
   peut ouvrir le panneau **lui-même** (premier essai ~62 ms, puce ~77-86 ms) ; si le `(click)` de la puce régresse, le
   rail ouvre et le test reste vert. Après le clic sur la puce, affirmer **sans le helper** `rail` à 0 puis
   `mail-side-panel-section-ring` visible, puis les assertions d'acquittement. Preuve par mutation : neutraliser
   l'ouverture du panneau par la puce → rouge. Compléter `panneau-qui-s-ouvre-de-lui-meme` (`conventions/e2e.md`) :
   l'effet qui est le sujet du test s'affirme sans le helper qui pourrait le produire.
2. **B2 (récidive d'E-S1) — E2E-DASH-002, point de départ stable** : weda2 `stableWorkCounters`
   (`functional.e2e.ts:10536-10560`) compare deux lectures à quelques millisecondes (`expect.poll` lit d'abord
   **immédiatement**) : la garde est sans effet. Mobile (`functional.spec.ts:6116`) : `before` lu aussitôt après
   `isolateAging`, sans garde ni analyse des dépôts. Écrire explicitement deux lectures espacées de 3 s (weda2 et
   mobile), et compléter `deux-depots-un-seul-vu` (« `expect.poll` lit d'abord immédiatement »).
3. **S1** — weda2 `toHandleUids` ne lit que la première page de 200 : lire toutes les pages, comme le mobile.

#### Arbitrage humain

Inchangé (coût de l'appel, règle 6 ; « Bio à acquitter », comptes rendus contre messages).

### Passage 5 (revue anticipée, après la reprise 4) — APPROVED

Relecteur indépendant sur le diff de la reprise 4 (mobile `8704858..80e7d487`, weda2 e2e). **B1 corrigé** : prémisse « rail
visible » avant la puce, puis sans helper rail à 0, section « Traitement », acquittement, « résolu » à l'écran ;
DETAIL-004 v2 entièrement couvert ; fichier muté pour la preuve remis à l'identique. **B2 corrigé** : deux lectures
réellement espacées de 3 s dans les deux clients, comparaison complète (champ omis = `null`), dépôts analysés côté mobile
avant la mesure. **S1 corrigé** : `toHandleUids` weda2 lit toutes les pages, borné. Rien de cassé
(`waitForWorkCounters` sans appelant). 4c : `contract_impact` — aucun impact pour les trois consommateurs. Suggestions
appliquées au plan de contrôle : `conventions/e2e.md` Occurrences 2 pour `deux-depots-un-seul-vu` et
`panneau-qui-s-ouvre-de-lui-meme`, et prémisse de l'état d'avant le geste. Restent non bloquants : `analyse(uids)` mobile
fait le même POST que `synchronize()` ; le `toHandleUids` mobile rend une liste partielle sans le dire au-delà de 20 pages.

- **approved at** : api-mail `9cceef3a`, client-mobile `80e7d487`, dtos-mss `d316a770`, client-angular arbre de travail sur
  `feature/nova-mss-weda-integration` (`3c8093c3` + modifications de la task, reprises 1, 3 et 4 comprises).
- Code de production inchangé depuis le passage 3 (reprises 3 et 4 : e2e seulement).

### Validation finale — APPROVED

- Build + tests : api-mail vert de `/sonar` réutilisé (`9cceef3a`) ; dtos-mss vert de `/develop` réutilisé (`d316a770`) ;
  client-angular rejoué (`nx build weda2` OK, mss-lib 2 410, weda2 2 684) ; client-mobile rejoué (build OK,
  **2 176 / 2 179** : 3 specs d'animation de l'anneau de task-497, rouges à l'identique sur `origin/develop` par
  worktree, réglage « animations réduites » du poste — pré-existant, hors diff ; consigne `animation-depend-du-poste`).
- DOD : tous les points vérifiables faits ; Stitch `home` à vérifier par l'humain ; observations au Manual Test Plan.
- 4a : tableau comportement → test → preuve (passage 1 et reprises). 4b : `## E2E log` **vert**. 4c : aucun impact.
- Étape 5 : aucun code changé depuis l'approbation du passage 5 (diff vide).
- Synchronisation `develop` : aucune branche en retard, pas de fusion.

## Merged

Merge humain déclenché le 2026-11-30 par `/merge task-499` (attestation de test humain, HAG). Squash, ordre dtos-mss →
api-mail → client-mobile ; branches `feat/task-499-…` supprimées (distante et locale) ; labels `awaiting-human-merge`
retirés.

| Dépôt | PR | Commit squash sur `develop` | CI `develop` |
|---|---|---|---|
| dtos-mss | [#77](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/77) | `dfb8e745` | ✅ [run](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/46513541838) |
| api-mail | [#386](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/386) | `28d3bcaa` | ✅ [run](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46513582097) |
| client-mobile | [#141](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/141) | `e36a7e08` | ✅ [run](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/46513635031) |

- client-angular : managed manually by the human.
- Staging : aucune branche staging (task lancée par `/start`, hors run `/forge`).

