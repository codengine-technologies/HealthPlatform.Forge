# E024 — Messagerie premium : traiter, déléguer, boucler — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E024-messagerie-premium-traiter-deleguer-bouc.md](E024-messagerie-premium-traiter-deleguer-bouc.md)
> **Dernière mise à jour** : 2026-12-24

---

## Historique détaillé des changelogs

### v0.1 — task-453 : un acquittement ne disparaît jamais (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `archived` — PRs mergées par l'humain.
- **PRs** : api-mail [#364](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/364),
  dtos-mss [#63](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/63),
  client-mobile [#123](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/123). client-angular en
  code-only : 4 fichiers non commités sur `feature/nova-mss-weda-integration` (`audit.model.ts` + spec,
  `e2e/mss-e2e/specs/functional.e2e.ts`, `e2e/mss-e2e/support/e2e-backend.ts`), **à commiter sur TFS avant le merge de
  la PR api-mail**.
- **NuGet** : `HealthPlatform.Dtos.Mss` 588.0.0 → **591.0.0** (`AuditActionType.DocumentWorkStateRelinked = 70`,
  `DocumentWorkStateRelinkSkipped = 71`) ; bump `api-mail` seul.
- **Défaut** : `Mails` → `MailMedicalDocuments` → `BiologyAcks` en `CASCADE`. Un déplacement hors plateforme
  (`DeleteMailsByUidsAsync` puis ré-ingestion), une purge d'UIDVALIDITY (`FolderRepository.SyncUidValidityAsync`) ou
  une suppression/restauration détruisaient acquittements et rattachement manuel. Prouvé par 8 tests d'intégration
  rouges sur `aeee2ba2`.
- **Conception** (ADR `Docs/adr/ADR-2026-11-11-ancrage-etats-de-travail.md`) :
  - `Domain/Rules/DocumentAnchor` : `v1:` + SHA-256(`Message-ID` + `\n` + identité) ; identité = `fp:{empreinte}`
    (HPRIM) ou `cda:{DocumentId}|{SetId}|{Version}` ; pas de clé pour `EMAIL` ni sans `Message-ID` ;
  - `BiologyAcks.AnchorKey`, `MedicalDocumentId` nullable, FK `SET NULL` ; table `ManualPatientAttachments`
    (`UX_…_AnchorKey`, patient `CASCADE`, document `SET NULL`) ; `MailMedicalDocuments.AnchorKey` (index partiel) ;
  - `DocumentWorkStateRelinker` : re-liaison à l'identique à l'ingestion (insertion et promotion, dans la
    transaction) et après la purge de `DeleteMailsByUidsAsync` ; une requête dans le cas courant (union des clés en
    attente) ; > 1 candidat → rien, avertissement + trace `DocumentWorkStateRelinkSkipped` ;
  - traces système après validation (`MailRepository.TraceRelinks`) ; `AuditService.Impute` laisse système un acte
    déclaré système ; `IAuditService` optionnel dans le constructeur DI de `MailRepository` ;
  - migration `20261111120000_AnchorDocumentWorkStates` : **schéma seul**. La reprise SQL d'abord écrite (clé des
    documents et des acquittements existants, rattachements manuels) a été **retirée** après la revue, sur décision
    humaine du 2026-11-12 (bases de test uniquement, perte des données existantes acceptée) — `fa144450`.
- **Tests** :
  - intégration `FolderOperationsEndToEndTests.WorkStateAnchoring` : 11 cas (déplacement, UIDVALIDITY,
    corbeille/restauration, destruction puis retour, ordre inverse purge/ingestion, CDA sans INS rattaché à la main,
    détachement, HPRIM, ambiguïté, délégataire) ;
  - migration `AnchorDocumentWorkStatesMigrationTests` (aucune ligne existante touchée — rouge sur la version avec
    reprise —, `confdeltype = 'n'`, aller-retour) ;
  - unitaires `DocumentAnchorTests` (11), `DocumentWorkStateRelinkerTests` (6), `AuditServiceSystemActTests`, contrat
    et rétention d'audit ;
  - mutations M1 à M7, toutes rouges sur l'assertion prévue (M7, détachement, faite à `/review`).
- **Suite complète api-mail** (état fusionné avec `develop`) : domain 221, infrastructure 749, application 4 197, api
  1 376, integration 1 263 — 0 rouge.
- **Sonar** : 1 issue imputable (S3776 sur `RelinkAsync`, complexité 16), corrigée (`RelinkKeyAsync`) ; aucune
  restante. QG projet ERROR inchangé dans ses causes (dette antérieure de la période « new code »).
- **Lint** : weda2 0 erreur sur les fichiers de la task ; mobile hors portée de `ng lint` (fichiers e2e seuls).
- **E2E** : E2E-BIO-004 v1 (mobile, angular) ajouté ; prouvé rouge sur le backend sans re-liaison (mutation M6),
  vert sur le correctif. `/e2e` : mobile 61 verts, angular 78 verts (3 flaky), porte verte sur le catalogue du merge
  à venir. Outil e2e : `message --move`, `message --create --kind bio-hprim`.
- **Limites différées** (suggestions de revue) : re-liaison après purge seulement sur `DeleteMailsByUidsAsync` ;
  re-liaison après purge hors transaction ; unicité `ManualPatientAttachments.AnchorKey` sans upsert SQL ; surcharge
  `IAuditService.TraceSystem` plutôt qu'un `IsSystemAct` posé par l'appelant.


### v0.2 — task-465 : mesurer la charge de la boîte (api-mail, dtos-mss) — ANNULÉE

- **État** : **annulée** le 2026-11-12 (voir l'entrée « Annulation de task-465 » ci-dessous) ; rien sur `develop`.
- **PRs** : api-mail [#366](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/366),
  dtos-mss [#64](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/64).
- **NuGet** : `HealthPlatform.Dtos.Mss` 597.0.0 → **601.0.0** (`AuditActionType.MailboxLoadComputed = 72`, famille
  technique) ; bump `api-mail` seul. Miroirs à reporter : `client-angular` `audit.model.ts`, `client-blazor`
  `AuditActionLabels.cs`.
- **Conception** :
  - migration registre `20261112090000_AddMailboxLoadStatistics` : rôle `mss_audit_statistics` (NOLOGIN, `SELECT` sur
    `audit_traces` et `mss_mailboxes(id, created_at)`), politique RLS `audit_traces_statistics_read`, tables
    `mailbox_load_days` / `mailbox_load_values` (`CHECK mailbox_count >= 5`) ;
  - `PostgresMailboxLoadStore` : faits du jour sous `SET LOCAL ROLE` (gestes, réceptions INBOX dédupliquées avec
    rodage de 24 h après création de la boîte, premières lectures, premiers acquittements, réception cherchée 30 j) ;
  - `MailboxLoadCalculator` (seuil par découpage, sessions à 15 min d'inactivité + 1 min, quantiles interpolés),
    `MailboxLoadCalendar` (Europe/Paris), `MailboxLoadGestures` (52 actions comptées, liste d'exclusion, test
    d'exhaustivité) ;
  - `MailboxLoadHostedService` : passe horaire, 7 jours rattrapés, verrou Redis `lock:mailbox-load:{jour}` (6 h),
    sans Redis aucun calcul ; jauges `mss_mailbox_load{indicator,breakdown,statistic}` et `mss_mailbox_load_day` ;
  - `GET /api/v1/product-metrics/mailbox-load?from=&to=` (366 j max) : `X-Product-Metrics-Key`, 404 sans clé
    configurée, 401 sinon, 400 RFC 7807 ; clé de dev dans l'AppHost ;
  - tableau de bord `src/AppHost/grafana/dashboards/mssante-mailbox-load.json` (13 panneaux + 3 réservés).
- **Écart de DoD à arbitrer** : le calcul ne lit pas les bases de boîte (catégorie tirée du LOINC du journal ; pool par
  praticien et règle 14) ; réception = instant vu par la plateforme.
- **Tests** : 61 unitaires (`Services/ProductMetrics/`), 9 d'intégration `MailboxLoadEndpointIntegrationTests` (base
  de registre propre à la classe) ; mutations : politique RLS fermée, seuil 4 (code + `CHECK` → `23514`), rodage
  retiré, validation de plage, clé de personne en découpage, contrôle de clé, garde de configuration — toutes rouges.
- **Suite complète api-mail** : domain 221, infrastructure 749, application 4 284, api 1 380, integration 1 291
  (+16 ignorés) — 0 rouge. Rouge préexistant instable, aussi sur `develop` :
  `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`.
- **Sonar** : 4 findings dans le diff (CA1068, ASP0025, S138 ×2 aggravés sur `ConfigureOpenTelemetry` et
  `AddApplication`) → corrigés (`AddMssMeters`, `AddImap`, `AddMailSending`, `AddSemanticSearch`) ; 0 restant ;
  new coverage 97,8 → 97,9 %, new violations 98 → 96, code smells 94 → 92 ; QG projet ERROR inchangé dans ses causes.
- **E2E** : mobile 61 verts ; Angular 80 verts, 2 flaky (E2E-SEARCH-001, E2E-LIVE-001), quarantaine E2E-COMPOSE-002
  (34 j) ; porte verte. Aucun scénario ajouté (aucun parcours médecin).
- **Restes** : capture Grafana et mesure de référence sur la recette (HAG) ; secret `ProductMetrics__MailboxLoad__ApiKey`
  (DevOps) ; AIPD.


### v0.2.1 — task-465 (reprise du 2026-11-12) : indicateurs d'usage (api-mail) — ANNULÉE

- **Décision humaine** : ajoutés dans la même PR (#366, encore ouverte).
- **Indicateurs** : `connected_persons` (traces `MailboxSessionOpened`), `active_mailboxes`, `registered_mailboxes`
  et `registered_delegates` (`mss_accounts` actifs en fin de journée), `active_persons` (all/holder/delegate/member),
  `active_persons_by_hour` et `gesture_share_by_hour` (`00`…`23`, Paris) ; seuil 5 boîtes par valeur et par tranche.
- **Migration** `20261112110000_GrantMailboxLoadRegistryRead` : `GRANT SELECT (mailbox_id, account_id, role,
  attached_at, detached_at) ON mss_accounts` au rôle statistique.
- **Tableau de bord** : rangée « Usage » (6 stats) et 2 histogrammes horaires ; 29 panneaux.
- **Tests** : 69 unitaires, 10 d'intégration (`…ExposesUsage`) ; mutations : droit retiré (`42501`), borne de fin de
  journée retirée (`5` → `7`), heure en UTC — toutes rouges. Suite complète : 7 934 verts.
- **Sonar** : 0 finding dans le diff. **E2E** : mobile 61, Angular 80 (mêmes 2 flaky), porte verte.


### v0.3 — task-459 : bandeau « Vous avez répondu à ce message le… » (api-mail, dtos-mss, client-mobile, weda2)

- **PRs** : api-mail [#369](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/369), dtos-mss
  [#67](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/67), client-mobile
  [#125](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/125) — label `awaiting-human-merge` ;
  client-angular code-only (branche `feature/nova-mss-weda-integration`, 18 fichiers, git à la main de l'humain).
- **Contrat** : `MailReplySummaryDto` (nombre, dernière date, auteur, « vous », emplacement de l'envoi) ;
  `MailDto.Reply` absent du JSON quand nul (`WhenWritingNull` : une notification `EmailsEnriched` ne l'efface plus,
  vu rouge sur 605), `MailDto.IsReport`. Paquet `HealthPlatform.Dtos.Mss` **606.0.0**.
- **api-mail** : table `MailReplies` ancrée aux Message-ID (migration `20261113120000_AddMailReplies`, colonne
  `Mails.IsReport`) ; auteur réel enregistré à l'envoi (`sendmail`, brouillon, confirmation hors ligne ; jamais
  annule-et-remplace), jeton non annulable et enregistreur best-effort, enregistrement **avant** la mise en file de
  l'archivage (l'archivage note l'emplacement de la copie) ; `\Answered` posé par `FlagPropagationService`
  (`MarkAnswered`, rejeu hors ligne) ; résumé calculé par lecteur sur `GET …/emails/{ids}` en ligne et hors ligne
  (réponses par `In-Reply-To` ou dernier `References`, dossier Envoyés par nom ou SPECIAL-USE, rapports exclus) ;
  `HasReplies` du fil hors rapports.
- **Clients** : bandeau `mss-reply-banner` (trois libellés, « Voir la réponse », nombre) et icône
  `mail-replied-{uid}` sur la ligne, dans weda2 et le mobile ; rafraîchissement du message d'origine après l'envoi.
- **Tests** : 12 tests d'intégration bout en bout `ReplyBannerEndToEndTests` (titulaire, délégataire, accusé de
  lecture, autre logiciel, brouillon, `References` seul, hors ligne, SPECIAL-USE, annule-et-remplace, fil, envoi
  confirmé, dépôt), mutations M1–M7, Ra–Rfg, S7a/b toutes rouges ; scénario **E2E-DETAIL-006** v1, mobile et Angular.
- **Revue** : 3 passages de revue anticipée (B1 annulation après envoi, B2 six routes sans test 1b, N1 ordre
  archivage/enregistrement né du correctif B1), 2 reprises, puis APPROVED. Arbitrages ouverts A1–A5 (liste par
  étiquette et recherche sans bandeau, `\Answered` limité aux messages en base, réponse par copie jamais « Vous »,
  coût du chemin chaud, suppression de brouillon annulable).
- **Sonar** : 0 finding de la task, couverture des fichiers ≥ 95 %, QG ERROR hérité. **E2E** : mobile 62 verts,
  Angular 80 (3 flaky récurrents hors task), porte verte.

### Retrait des tasks 454 à 466 (2026-11-12, décision humaine)

- **Décision** : l'humain ne souhaite pas engager ces développements. Les task files `todo` 454 à 464 et 466, et
  le task file archivé de task-465 (déjà annulée), sont **supprimés sans archivage**.
- **Rien à défaire dans le code** : aucune branche, aucune PR, aucun commit applicatif n'existait pour ces tasks.
- **Reste de l'EPIC** : task-453, livrée.
- **Correction (2026-11-13)** : les task files `todo` 454, 456, 457, 458, 462 et 466 sont toujours présents dans
  `tasks/`, et task-459 a été relancée puis livrée le 2026-11-13. Le backlog de l'EPIC compte donc six tasks.

### Annulation de task-465 (2026-11-12, décision humaine)

- **Motif** : calcul jugé trop lourd pour l'API et ajoutant de la complexité (tâche de fond dans chaque réplica,
  lecture du journal de toutes les boîtes, verrou Redis, rôle statistique).
- **Défait** : PR api-mail [#366](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/366) et
  dtos-mss [#64](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/64) fermées sans merge ;
  branches `feat/task-465-mesurer-la-charge-de-la-boite` supprimées (locales et distantes). Paquet
  `HealthPlatform.Dtos.Mss` 601.0.0 publié mais non référencé ; ordinal 72 libre.
- **Conséquences** : task-454 et task-456 ne dépendent plus de task-465 ; leurs indicateurs de tableau de bord sont
  retirés de leur DoD.
- **Suite** : extraction des usages par un **cron job hors de l'API**, sur la base d'un rapport journalier (task à
  rédiger). Le task file de task-465 a été supprimé le 2026-11-12 ; sa conception et ses preuves restent dans l'historique git
  du plan de contrôle (commit `14464bf`).
- **Acquis conservés** : consignes `conventions/csharp.md` (S125, S4457, CA1068, S138, ASP0025,
  capture-de-metriques-serialisee), registre e2e des flaky.

### v0.3 — task-466 : date de début du suivi par boîte (api-mail, dtos-mss, client-mobile, weda2)

- **Contexte** : task réécrite le 2026-11-13 après le retrait du 2026-11-12 ; tasks 454, 456 à 459 et 462 de nouveau
  au backlog (454 dépend de 466).
- **État** : `done` — PRs ouvertes, `awaiting-human-merge` : api-mail
  [#368](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/368), dtos-mss
  [#66](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/66), client-mobile
  [#124](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/124). client-angular en code-only :
  22 fichiers non commités sur `feature/nova-mss-weda-integration`.
- **NuGet** : `HealthPlatform.Dtos.Mss` 597.0.0 → 604.0.0 (`MailDto.ArrivalDate`,
  `BiologyAckResolutionState.BeforeTrackingStart = 3`, `AuditActionType.MailboxTrackingStartChanged = 72`,
  `MailboxTrackingStartDto`, `MailboxErrorCodes.TrackingStartInFuture`) → **607.0.0** (`MailMedicalDocumentDto.IsTracked`,
  reprise 1) ; bump `api-mail` seul.
- **Conception** :
  - `Mails.ArrivalDate` (INTERNALDATE, insertion et promotion d'en-tête `??=`) ; table `MailboxTrackingStart` (une
    ligne), migration `20261113120000_AddMailboxTrackingStart` (date = montée de la base − 5 min, tronquée à la seconde) ;
  - `Domain/Rules/MessageTracking` : `IsTracked` (mémoire), `TrackedSince` (SQL), repli `SentDate`, sans date →
    historique ; appliquée à `pending-summary`, `pending-mail-uids[/page]` et à l'état des documents de `emails/{ids}` ;
  - `IsTracked` posé par document, indépendant de l'acquittement (un historique « en cours » ne réclame rien) ;
  - `GET/PUT api/v1/account/mailboxes/current/tracking-start` : date future → 400 `MAILBOX_TRACKING_START_IN_FUTURE`,
    corps sans date → 400 ; `[TracedInCode]` (ancienne et nouvelle date dans la trace) ;
  - éviction du seul contenu en cache (`RedisKeys.Mail.Email`) des messages reclassés (fenêtre [min, max) entre les
    deux dates), par lots de 50.
- **Tests** : intégration `FolderOperationsEndToEndTests.TrackingStart` (10 cas : avant/après la date, 400, UIDVALIDITY,
  recul de la date, délégataire, geste intermédiaire, cache de contenu, promotion d'en-tête, base sans ligne) ;
  migration `MailboxTrackingStartMigrationTests` ; unitaires règle, service, exception. Mutations M1 à M9 rouges ;
  B1 et S9 rouges avant correctif (weda2, mobile).
- **Suite complète api-mail** : domain 237, infrastructure 749, application 4 236, api 1 381, integration 1 295
  (+16 ignorés) — 0 rouge. Mobile Karma 1 430 ; weda2 2 683, mss-lib 1 648.
- **Sonar** : 1 S3925 (faux positif, triplet présent) ; QG OK, new coverage 96,3 → 96,5 %, 0 bug / smell.
- **E2E** : E2E-BIO-007 v1 (mobile, angular). 1er `/e2e` rouge (Angular : PATIENT-004, SEARCH-008, SEARCH-010,
  DASH-001) — donnée de seed sur le patient partagé ; corrigé en reprise 2 (HPRIM « HISTOE2E Dominique »). 2e `/e2e` :
  mobile 62/62, angular 83/83, porte verte.
- **Revue** : 3 passages (CHANGES REQUESTED B1/B3/B4, puis APPROVED ×2), 2 reprises.
- **Arbitrage ouvert (merge)** : B2 — la migration classe « antérieur au suivi » les résultats en attente des boîtes
  existantes ; S1 pose initiale non tracée ; S2 widget « Résultats anormaux » hors suivi ; S8 `ArrivalDate` sans `Z`.
- **Avant task-454** : S-A (`IsTracked` vrai pour un document non signalé d'un message historique), S-C
  (`GetStateAsync` ignore le suivi).

### v0.4 — task-486 : saisie des tags, espaces acceptés et liste de choix (api-mail, client-mobile, weda2)

- **PRs** : api-mail [#371](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/371), client-mobile
  [#126](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/126) — label `awaiting-human-merge` ;
  client-angular code-only (branche `feature/nova-mss-weda-integration`, 8 fichiers, git à la main de l'humain).
  Mergées le 2026-11-16 (squash `c9fa45f0`, `592db41c`), CI `develop` verte. dtos-mss : aucune branche, `TagDto` inchangé.
- **api-mail** : règle de domaine `TagNameRule` (nettoyage, 40 caractères après nettoyage, caractère de contrôle
  refusé, refus en français, code = nom nettoyé en majuscules sans accents, rang des types) ; le refus des espaces et le
  plafond de 20 du contrôleur remplacés ; `GET api/v1/Mail/tags` (`[TraceExempt]`) trié système → IA → utilisateur →
  code ; migration `20261116203100_WidenTagNames` (`Tags.Name`/`Code` de `varchar(20)` à `varchar(40)` — sans elle,
  500 de 21 à 40 caractères) ; reprise sur conflit de `IX_Tags_Code` (`CreateTagOrReadWinnerAsync`, déjà utilisé par
  les voies IA et catégorie) et de `IX_MailTags_MailId_TagId` (`PoseMailTagOrKeepWinnerAsync`).
- **Clients** : `tag-suggestions.util.ts` (weda2 et mobile : nom exact en tête, « commence par », « contient »,
  tags posés exclus, ligne « Créer le tag ») ; weda2 `MailTagComponent` (signaux, liste `mail-tag-suggestions`,
  refus du serveur sous le champ, double envoi ignoré) ; mobile `mail-detail` (liste sous le champ, au toucher).
- **Tests** : `TagNameRuleTests` ; intégration de bout en bout `FolderOperationsEndToEndTests.TagEntry` (8 cas,
  vus rouges par mutation) ; `MailRepositoryUserTagRaceTests` (course forcée, intercepteur partagé
  `Fixtures/BeforeCommandInterceptor.cs` extrait du test AUD-36) ; `WidenTagNamesMigrationTests` (coureur de
  production, `Pooling = false`) ; tests de composant weda2 et mobile vus rouges par mutation ; scénario
  **E2E-TAG-001** v1, mobile et Angular, rejouable (jeton propre à l'essai).
- **Revue** : 3 passages de revue anticipée — passage 1 CHANGES REQUESTED (B1 refus et accents sans test 1b, B2 nom
  exact pas en tête, B3 refus weda2 non affiché, B4 créations concurrentes) ; passage 2, B2 revenu (nom exact d'un
  tag déjà posé), chaîne arrêtée puis reprise 2 autorisée par l'humain ; passage 3 APPROVED. Arbitrages ouverts A1
  (Entrée pose le préfixe existant), A2 (pose par le nom, contrat avec task-456). Suggestions S4, S5.
- **Sonar** : QG OK, `new_coverage` 96,6 % ; 2 S3604 corrigés dans `MailReplySummaries` (code de task-459). **E2E** :
  mobile 64 verts, Angular 85 verts, 0 flaky, parité verte, porte verte.
- **Pièges** : un test de migration aux bases poolées a fait tomber `MailboxPrefillIntegrationTests` en `53300` (deux
  suites sur deux) ; conventions `borne-de-saisie-egale-a-la-colonne`, `base-neuve-de-test-sans-pool`,
  `unicite-garantie-par-la-base` (2), `suggestions-de-saisie-choisies-visibles` (5).

### v0.5 — task-456 : tags système et vues par tag (api-mail, dtos-mss, api-mcp, client-mobile, weda2)

- **PRs** : dtos-mss [#68](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/68), api-mail
  [#372](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/372), api-mcp
  [#2](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/2), client-mobile
  [#127](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/127). Label `awaiting-human-merge`, ordre
  de merge dtos-mss → api-mail → api-mcp → client-mobile. client-angular est en code-only, sur la branche
  `feature/nova-mss-weda-integration`, mêlé aux fichiers non commités de task-486.
- **api-mail — la règle** : `SystemTagRule` (domaine) porte les quatre tags `SYSTEM` (bits Biologie 1, Patient 2,
  Professionnel de santé 4, Pour info 8) et la décision unique `Decide(…)`.
  - Colonne `Mails.SystemTagsDecided` : un tag est décidé une seule fois, donc un tag retiré n'est jamais reposé.
  - Migration `20261116232800_AddSystemTags`, aux littéraux figés, avec un index partiel des messages INBOX non
    décidés.
- **api-mail — quand les tags sont posés** :
  - à l'insertion, sur les en-têtes ;
  - à la promotion, pour la biologie, par `EF.Functions.ILike` sur le type du document ;
  - par le rattrapage `RecoverSystemTagsAsync` : verrou des lignes `Mails` du lot (`FOR UPDATE`, même ordre que la
    promotion), insertions `unnest` en UUID v7 avec `ON CONFLICT DO NOTHING`, trace des seules poses réelles.
  - Le rattrapage est porté par `SystemTagsRecoveryService` (lot de 200, 50 lots au plus) et
    `SystemTagsRecoveryScheduler` (créneau Redis de 10 min, file `system-tags-recovery`), programmé à la première
    ouverture de la boîte.
- **api-mail — la vue par tag** : route `GET api/v1/mail/tags/emails?tag=&filter=all|unread&page=&pageSize=`
  (intersection des tags, 404 et 400 en `ProblemDetails`).
  - Les dossiers de tag rendent le total et les non lus ; les tags système sont toujours présents.
  - `IsAutomatic` est rendu par les routes de liste et de message.
  - Les anciennes routes `tags/{tagcode}/emails[/{uids}]` sont retirées, avec la surcharge publique sans appelant
    `AddCategoryTagsToMailAsync`.
- **dtos-mss 614.0.0** : `MailDto.IsAutomatic`, `FolderDto.TagType`, `UserSettingsDto.TagViewFilter`.
- **api-mcp** : `ToolViews.IsVirtual` écarte les dossiers de tag de `list_folders`. Impact relevé par
  `mcp_impact.py`, avec un faux positif de forme JSON sur une route supprimée.
- **Clients** :
  - weda2 : section « Tags » (tags système en tête), combinaison, filtre retenu par personne, recherche masquée en
    vue par tag, tableau de bord en non lus ;
  - mobile : puces de l'Accueil, vue par tag avec garde d'abandon (`tagViewAbortSeq`).
- **Tests** :
  - `SystemTagRuleTests` (29) ;
  - `FolderOperationsEndToEndTests.SystemTags` (arrivée, vues, intersection, 404/400, rattrapage, promotion d'en-têtes,
    réglage par personne, retrait par un délégataire et journal) ;
  - `SystemTagsRecoveryRaceTests` (conflit, garde, interblocage) et `SystemTagsRecoverySchedulerTests` ;
  - tous vus rouges par mutation (M1–M10, R1–R5, B5, T, A2, CA1862) ;
  - scénarios **E2E-TAG-002** et **E2E-TAG-003** v1, mobile et Angular.
- **Revue** : 4 passages de revue anticipée.
  - Passage 1, CHANGES REQUESTED (B1–B4, S1–S6, clients C1–C3) ; passage 2, CHANGES REQUESTED (B5, interblocage né du
    correctif S1).
  - Passage 3 APPROVED ; reprise 3 hors plafond, autorisée par l'humain, pour l'aide e2e weda2 ; passage 4 APPROVED.
  - Arbitrages ouverts au merge :
    - « Pour info » et la copie cachée ;
    - adresse de la boîte inconnue ;
    - choix d'interface ;
    - « Non lus » non enregistré ;
    - le trou du filet weda2 : aucun scénario ne prouve que weda2 déclenche l'analyse.
  - Suggestions S-1 à S-4.
- **Sonar** : Quality Gate OK, `new_coverage` 96,7 %, 1 CA1862 corrigé (4e occurrence).
- **E2E** : premier passage rouge en voie Angular (E2E-TAG-002 et 003 : l'aide weda2 n'analysait pas le message).
  Après la reprise 3 : Angular 87 verts, mobile 66 verts, 0 flaky, parité verte.
- **Pièges** : conventions `assert-all-jamais-sur-du-vide` (csharp), `spec-qui-lit-une-ligne-de-liste-cible-l-objet`
  (angular), `etat-decide-a-l-analyse-attendu-cote-serveur` (e2e).
- **Reprise 4 (retour humain du 2026-11-17) — tags de catégorie rétablis, sauf la biologie** :
  - La task avait retiré à tort la pose des tags `CATEGORY` (Imagerie, Consultation, LettreLiaison…), donnée pour
    « code mort ». Sa migration supprimait aussi tous ces tags.
  - La pose est rétablie à l'insertion et à la promotion, dans la transaction d'ingestion, sans le type Bio. La
    biologie n'est portée que par le tag système « Biologie ». La migration ne supprime plus que le tag `BIO`.
  - Aucun script de repose : les bases déjà migrées sont des bases de test.
  - Tests : `TheDocumentCategoryTags_ArePosedAtInsertionAndPromotion_ButBiologyIsOnlyTheSystemTag` (CDA ANS imagerie
    et microbiologie), `AddSystemTagsMigrationTests`, et les trois cas de `MailRepositoryCategoryTagRaceTests`, dont
    l'atomicité AUD-36. Tous vus rouges.
  - Commits : api-mail `a9859b87` et `9c6f6a43`, client-mobile `71dc3b2b` (`TagKind`).
  - Revue anticipée : passage 6 CHANGES REQUESTED (atomicité sans preuve, comblée dans la reprise), passage 7
    APPROVED. Sonar : QG OK, 0 issue. E2E : mobile 66/66, Angular 87/87, parité verte.
  - Arbitrages ajoutés :
    - la pose des tags de catégorie et IA n'est pas tracée en acte système (règle 14) ;
    - un tag « BIO » de type IA survivrait à la migration.
- **Reprise 5 (retour humain du 2026-11-17) — un tag sans message n'est pas affiché** :
  - `GetTagFoldersAsync` ne liste plus les tags système à zéro. Un tag, système compris, n'est listé que s'il porte
    un message de la Boîte de réception, lu ou non. La route de vue rend une page vide (200) pour un tag sans message.
  - Mobile : `setFolders` relâche une puce active dont le tag n'est plus listé, et le menu latéral rouvre la Boîte de
    réception. Sans cela, une vue orpheline restait ouverte, sans nom, sur « 0 message ».
  - E2E-TAG-002 passe en v2. Tests : `ASystemTagWithoutMail_IsNotListed_…` (intégration) et 3 specs mobiles, vus
    rouges. Sonar : 1 S3267 corrigé (5e occurrence).
  - Commits : api-mail `3ee8c973` et `9697e4f6`, client-mobile `7aefb357` et `f3069875`.
  - E2E : mobile 66/66, Angular 87/87.
  - Arbitrage ajouté : refermer aussi sur weda2 une vue par tag dont le tag disparaît.

### v0.6 — task-454 : marquer un message traité (api-mail, dtos-mss, client-mobile, weda2)

- **PRs** : dtos-mss [#69](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/69), api-mail
  [#373](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/373), client-mobile
  [#128](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/128). Label `awaiting-human-merge`, ordre de
  merge dtos-mss → api-mail → client-mobile. client-angular est en code-only, sur `feature/nova-mss-weda-integration`
  (arbre mêlé aux fichiers non commités de task-456 et task-486) : à commiter sur TFS avant le merge de la PR api-mail.
- **dtos-mss 618.0.0** (617.0.0 puis 618.0.0 à la reprise) : `MailDto.Handling` (`MailHandlingDto`),
  `MailDto.ForwardedMessageId`, `FolderDto.ToHandleCount`, `MailHandlingGesture`, `MailHandlingRequestDto`,
  `MailHandlingBulkResultDto` (dont `PutBack`), `TagViewFilterType.ToHandle`, `InboxFilterType.ToHandle`,
  `UserSettingsDto.FolderCounter`, `AuditActionType.MailMarkedHandled = 73`, `MailMarkedToHandle = 74`.
- **api-mail — la règle** : `MailHandlingRule` (domaine). Un message est à traiter si son dossier n'est ni Envoyés, ni
  Brouillons, ni Corbeille, et :
  - il porte un compte rendu signalé, suivi et non résolu (quel que soit son état) ; ou
  - un état explicite « remis à traiter » existe ; ou
  - il n'a pas d'état « traité », est suivi (task-466) et ne porte pas le tag système « Pour info » (task-456).
- **api-mail — les données** : table `MailHandlingStates`, une ligne par message, clé = Message-ID (comme `MailReply`,
  task-459), sans clé étrangère vers `Mails` : l'état survit au déplacement et à la purge sans relieur. Migration
  `20261117150000_AddMailHandlingStates` (`Down` = suppression de la table, aucune donnée existante touchée, règle 7c
  relue). Un message sans Message-ID ne peut pas porter d'état : 409 `ProblemDetails`.
- **api-mail — routes et service** : `MailHandlingController` (5 routes), `MailHandlingService`, `MailHandlingQueries`
  (compteurs, pages, filtre de vue, en SQL dans la base de la boîte).
  - `PUT folders/{f}/emails/{uid}/status/handled|to-handle` ; groupé `…/bulk/status/handled` ; vue par tag
    `PUT tags/emails/status/handled?tag=&filter=` (+ `withoutAnomaly=true`) ; page `GET …/emails/to-handle/page`.
  - Gestes naturels posés côté serveur au nom de la personne : réponse et transfert (`MailReplyRecorder`,
    `OutgoingMailService`), rangement unitaire et groupé (`MailController`, `BulkMailActionService`), rattachement
    (`MedicalDocumentsController`), « Résolu » (`BiologyAckService`).
  - SSE `MailHandlingChanged` ; flag `dashboard_widget_to_handle` (fail-open).
  - Audit : `[TracedInCode]`, le geste dans `ServerRequest`, famille `HealthDataAccess`. « Traité » n'écrit jamais de
    `BiologyMarkedResolved`.
  - Hors ligne : l'état est écrit directement en base, sans `PendingAction` (un rejeu sans personne violerait la règle 14).
- **weda2 (code-only) et client-mobile** : filtre « À traiter », sélecteur de compteurs, bouton de ligne, détail, panneau
  « Actions & dossier », balayage mobile, toast « Annuler » 6 s (`mail-undo-toast`), traitement de la vue, tuile du tableau de
  bord, SSE. Specs nouvelles `*.handled.spec.ts`, `*.handling.spec.ts`, `mail-handling.service.spec.ts`.
- **Preuves rouges (règle 1b)** : par mutation sur api-mail (script `mutate.py`, M1 à M15 puis R5 à R7 de la reprise), sur
  weda2 (W17 à W21) et sur client-mobile (M1 à M28, V1 à V7, R1 à R8), consignées au `## Develop log` de la task ; sources
  restaurées. Intégration : `FolderOperationsEndToEndTests.Handling` et `ReplyBannerEndToEndTests` (réponse, transfert,
  délégataire), `BulkMovesOutOfTheInbox_…`, `InvalidHandlingRequests_AreRefusedIn400_AndHandleNothing`.
- **Cycle** : revue anticipée passage 1 CHANGES REQUESTED (B1 un traitement groupé et « Annuler » touchaient des états qu'ils
  ne devaient pas ; B2 rangement groupé non prouvé ; B3 preuves mobiles non consignées) → reprise 1 : le groupé ne traite que
  l'à traiter, `PutBack` restitue l'état d'avant → passage 2 APPROVED. Une seule reprise.
- **Sonar** : Quality Gate OK, new coverage 96,7 %, 10 code smells corrigés (CA1826 ×3, CA1859, CA1866 ×2 dont un justifié
  localement, CA1861 ×4 — récidive de task-449 et task-459), 4 tests ajoutés vus rouges ; legacy : 0 issue.
- **Lint** : Angular 107 → 0 erreurs (98 prettier, 9 JSDoc), mobile propre.
- **E2E** : mobile 71/71, angular 92/92, parité verte. Nouveaux scénarios : E2E-TRIAGE-001, 002, 006, 007, E2E-SHARED-003 (v1) ;
  E2E-TAG-002 passe en v2. Quarantaine E2E-COMPOSE-002 [angular] âgée de 39 jours, passée verte : levée à décider par l'humain.
- **Timings** : cycle de 1 h 49 min (develop 30 min 40 s, sonar 37 min 25 s, e2e 24 min 13 s).
- **Arbitrages portés dans la PR** :
  - hors ligne sans `PendingAction` (écart à l'US) ;
  - un geste naturel sur un message à biologie en attente écrit « traité — rangé » alors que le message reste à traiter
    (libellé à compléter) ;
  - coût des requêtes sur les chemins chauds à mesurer sur une boîte de 6 à 11 000 messages avant toute optimisation.
- **Limites résiduelles (suggestions non bloquantes)** : la doc de `UndoHandledAsync` est plus large que le comportement
  (un « Annuler » peut effacer l'état posé entre-temps par un délégataire) ; bornes inégales (annulation limitée à 2 000,
  groupé sans borne ; `"handled": null` → 500) ; `GetTargetOfDocumentAsync` sans test vu rouge ; sans SSE, un détail ouvert
  garde « Traité par … » après « Annuler ».

### v0.7 — task-457 : « À traiter par », attribuer un message dans la boîte (api-mail, dtos-mss, client-mobile, weda2)

- **PRs** : dtos-mss [#70](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/70), api-mail
  [#374](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/374), client-mobile
  [#129](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/129). Label `awaiting-human-merge`, ordre de
  merge dtos-mss → api-mail → client-mobile. client-angular est en code-only, sur `feature/nova-mss-weda-integration`
  (40 fichiers non commités, dont les specs e2e E2E-ASSIGN) : à commiter sur TFS avant le merge de la PR api-mail.
- **dtos-mss 623.0.0** (622.0.0, puis 623.0.0 : `MailAssignmentDto.cs` réencodé en UTF-8) : `MailAssignmentDto`,
  `MailboxPersonDto`, `MailAssignRequestDto`, `MailBulkAssignRequestDto`, `MailAssignmentBulkResultDto`,
  `MailAssignmentNoticeDto` ; `MailDto.Assignment`, `FolderDto.ForMeCount`, `InboxFilter.ForMe`,
  `NotificationPayloadDto.RecipientId`, `NotificationKind.MailAssigned = 2`, `AuditActionType.MailAssigned = 75`,
  `MailUnassigned = 76`.
- **api-mail — les données** : table `MailAssignments` dans la base de la boîte, une ligne par message, clé = Message-ID
  (ancrage task-453, comme `MailHandlingStates`), avec la personne attribuée recopiée (nom, RPPS, rôle), l'auteur, l'instant
  et `SeenAt` (avis vu). L'attribution est close quand le message a été traité après elle (lecture croisée avec
  `MailHandlingStates`, sans écriture). Migration `20261117180000_AddMailAssignments` (`Down` =
  suppression de la table, aucune donnée existante touchée, règle 7c relue).
- **api-mail — routes et service** : `MailAssignmentController`, `MailAssignmentService`, `MailAssignmentRepository`.
  - `GET mailbox/people` (personnes du registre commun rattachées et `Active`, 403 hors boîte) ;
    `PUT|DELETE folders/{f}/emails/{uid}/assignee` ; `PUT folders/{f}/emails/bulk/assignee` (2 000 au plus) ;
    `GET emails/for-me/page` (clés dossier + UID, tous dossiers hors Envoyés, Brouillons, Corbeille, une ligne par
    Message-ID) ; `GET assignments/notices`, `PUT assignments/notices/seen?until=`.
  - Compteur `ForMeCount` posé dans `GET /folders` (`ApplyWorkCountsAsync`, avec « à traiter ») ; nom de la personne
    attribuée lu au registre tant qu'elle est active (sinon le nom recopié, « accès retiré »).
  - Avis : `SseNotificationBroker` filtre sur `RecipientId` ; l'abonnement des contrôleurs de flux porte `TenantId`.
    Avis non vus rendus à l'ouverture (attributions ouvertes seules, 50 au plus).
  - Audit : `[TracedInCode]`, personne attribuée dans `ServerRequest`, famille `HealthDataAccess` ; un retrait sans objet
    ne trace rien.
- **weda2 (code-only) et client-mobile** : sélecteur « À traiter par » (`mail-assignee-picker` sur weda2, `ion-select` sur
  mobile), pastille d'initiales, ligne « attribué par … le … », vue et compteur « Pour moi » (arborescence weda2 ; puce et tuile
  d'Accueil mobile, flag `dashboard_widget_for_me`), attribution groupée, avis à l'ouverture et en direct. Types weda2 dans
  `core/models/mail-assignment.model.ts`.
- **Preuves rouges (règle 1b)** : mutations api-mail M1 à M24 et Q1 à Q3, weda2 W/A et WM1 à WM5, client-mobile MM1 à MM6 et
  parcours E1 à E4, A1 à A4, consignées au `## Develop log` et au `## Sonar log` de la task. Intégration :
  `FolderOperationsEndToEndTests.Assignment` (parcours de la DoD, 400, 403, 404, groupé, « Pour moi » multi-dossiers,
  avis), `MailboxAccessLockIntegrationTests.AnAddressedNotice_ReachesTheStreamOfItsRecipientOnly_…` (vrais flux SSE).
- **Défaut trouvé par le parcours e2e** : une personne n'est nommée au registre qu'à sa première session sur la boîte ;
  l'attribution recopiait donc un RPPS. Correctif : nom courant lu au registre (`eb6d9a10`, M16).
- **Cycle** : revue anticipée passage 1 CHANGES REQUESTED (B1 avis ciblé non prouvé sur les vrais flux ; B2 « Pour moi »
  limité à la Boîte de réception ; S2-S4, S6-S8, S10) → reprise 1 → passage 2 APPROVED. Une seule reprise.
- **Sonar** (serveur 25.6) : 1 S3776 de la task corrigé (`GetFoldersAsync`, récidive : `conventions/csharp.md` → 9),
  2 tests ajoutés vus rouges ; new coverage 97,7 %. Quality Gate ERROR inchangé depuis la baseline (constats d'autres tasks
  dans la période de new code, dont les scripts du banc).
- **Lint** : Angular 0 erreur ; `max-lines` de `mail.model.ts` (521) résolu par la séparation des types ; mobile propre.
- **E2E** : mobile 73/73, angular 92/92 (2 flaky : E2E-SEARCH-001, E2E-SESSION-004), parité verte. Nouveaux scénarios :
  E2E-ASSIGN-001, E2E-ASSIGN-002 (v1). Quarantaine E2E-COMPOSE-002 [angular] âgée de 40 jours, passée verte.
- **Timings** : cycle de 2 h 34 min (develop 52 min, sonar 41 min, e2e 30 min).
- **Arbitrages portés dans la PR** : S1 « active » = rattachement `Active` (la révocation devient visible à la prochaine
  requête de la personne révoquée) ; S5 une lecture du registre par page portant des attributions ; S9 test 403 par la garde
  du service, pas par le middleware.
- **Limites résiduelles (suggestions non bloquantes)** : N1 la page « Pour moi » mobile ne demande pas l'enrichissement ;
  N2 pas d'évènement en direct pour une ligne « Pour moi » d'un autre dossier ; N3 jointure sur une ancre calculée, sans index
  sur `Mails.MessageId`, à chaque `GET /folders` (à mesurer au banc) ; N4 pagination sans départage par dossier.

### v0.8 — task-487 : conversation en chat, lire le fil et répondre (api-mail, dtos-mss, client-mobile, weda2)

- **PRs** : dtos-mss [#71](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/71), api-mail
  [#375](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/375), client-mobile
  [#130](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/130). Label `awaiting-human-merge`, ordre de
  merge dtos-mss → api-mail → client-mobile. client-angular est en code-only, sur `feature/nova-mss-weda-integration`
  (47 fichiers ou dossiers non commités, dont les specs e2e E2E-CONV) : à commiter sur TFS avant le merge de la PR
  api-mail. La PR api-mail compte 72 fichiers (règle 5 : ~30), dont 44 sous `tests/` ; la règle 11 interdit de la scinder.
- **dtos-mss 621.0.0** : `MailConversationDto` (objet, patient, participants, destinataires de réponse,
  `RecipientsChanged`, pagination `Page`/`PageSize`/`HasOlder`), `ConversationMessageDto` (sens, auteur réel, `NewText`,
  `FullText`, `IsSplitSafe`, `HasFoldedText`, `HasRichContent`, pièces, `DeliveryState`, `ReadAt`),
  `ConversationAttachmentDto`, `ConversationDirection`, `ConversationDeliveryState`, `ConversationAttachmentKind`,
  `ConversationReplyRequestDto`, `ConversationReplyResultDto`.
- **api-mail — règles** : `ConversationQuoteSplitter` (ne replie que le texte retrouvé dans le parent ; une signature
  ne se replie que si son début et sa fin sont connus — commentaires `<!-- signature -->` de la plateforme,
  conteneurs `moz-signature` / `gmail_signature` hors citation, la première fermée, avant l'historique),
  `ConversationDeliveryStates` (échec > lu, le plus ancien > distribué > envoyé), `ConversationParticipants`,
  `ThreadMessageIds` (parcours du fil par Message-ID / In-Reply-To, avec ou sans chevrons), `DeliveryReportParser`
  (RFC 3464 et RFC 8098, rattachement par `Original-Message-ID` ou en-têtes renvoyés, repli In-Reply-To),
  `ConversationReplyComposer` (« RE: », `References`, citation, signature, aucun `Disposition-Notification-To`).
- **api-mail — routes et service** : `ConversationController` (`GET api/v1/mail/conversation/{messageId}`, `POST …/reply`),
  `ConversationService`, `ConversationRepository` (fil sans brouillons, copies de réponse non synchronisées, accusés à
  lire, `SetReportAsync`). Accusés lus à l'ouverture du fil (page 1, en ligne, 20 au plus par ouverture). Lecture des
  reçus non lus de la page 1 par `UpdateEmailReadStatusAsync` : une trace `MailRead` par message, au nom de la personne
  réelle. Migration `20261117221900_AddMailReportLinks` (liens des accusés vers le message envoyé, aucune donnée
  supprimée, règle 7c relue).
- **weda2 (code-only) et client-mobile** : vue chat (`mail-conversation` + `chat-bubble` + `chat-composer` sur weda2,
  `conversation-chat.page` sur mobile, écran conçu avec `/stitch-design`), séparateurs de jour, texte replié, message
  long coupé à 12 lignes, états d'envoi, pastille « nouveau message », chargement des précédents, avertissement de
  changement de destinataires, garde IME et double envoi, réessai. Mobile : `patient-document-picker` pour joindre un
  document du dossier.
- **Preuves rouges (règle 1b)** : intégration `ConversationEndToEndTests` (10 tests : fil de trois messages, 404,
  réponse composée et relue en bulle envoyée, 400, accusés distribué / lu / non distribué sans bulle, délégataire et
  titulaire sur la même boîte, brouillons exclus, page lointaine et accusé expurgé, texte non vérifié jamais replié) ;
  corpus anonymisé du découpage (Mailiz, Outlook, Thunderbird, Apple Mail, `>`, plateforme, signé des deux côtés) ;
  29 mutations serveur puis M30-M37, mutations e2e mobile et weda2 (A1-A4), consignées au `## Develop log`.
- **Cycle** : revue anticipée passage 1 CHANGES REQUESTED → reprise 1 → passage 2 CHANGES REQUESTED, B2 (signature)
  revenu : la chaîne s'est arrêtée ; la règle 13 a été relevée le 2026-11-18 (5 reprises, un bloquant toléré une fois
  en récidive) → reprise 2 → passage 3 APPROVED. Deux reprises.
- **Sonar** (9.9.8) : 2 S3604 de la task corrigés (`ConversationService.Texts`, récidive : `conventions/csharp.md` → 6) ;
  Quality Gate OK, new coverage 96,2 %, 0 constat sur le new code.
- **Lint** : Angular 0 erreur, 1 avertissement né de la task accepté (`max-lines`, `mail-conversation.component.ts`,
  790 lignes) ; mobile propre.
- **E2E** : mobile 73/73, angular 94/94, 0 flaky, parité verte. Nouveaux scénarios : E2E-CONV-001, E2E-CONV-002 (v1).
- **Timings** : 1 h 23 min mesurées sur les dernières étapes (develop de la reprise 2 15 min, sonar 24 min, e2e 25 min) ;
  les passages précédents, avant la levée de l'arrêt, ne sont pas dans ce total.
- **Arbitrages portés dans la PR** : joindre un document du dossier depuis weda2 (absent, task à ouvrir) ; entrée weda2
  par bouton ; sens de l'avertissement de changement de destinataires ; coupe en lignes de texte ; réalisme du corpus ;
  accusés reçus avant task-459 encore affichés en bulles ; réponse abandonnée sans le dire quand le fil change pendant
  la relecture.
- **Limites résiduelles (suggestions non bloquantes)** : accusés lus à la synchronisation plutôt qu'à l'ouverture ;
  pagination par curseur ; idempotence serveur de `POST …/reply` ; identification mobile d'une réponse en attente.

### v0.8.1 — task-462 : relance sans réponse — ANNULÉE

- **Décision humaine du 2026-11-21** : « je ne veux pas conserver le développement de 462, il ne me convient pas ». La feature « Relance sans réponse » est retirée de l'EPIC.
- **Rien n'a été mergé** : PRs Dtos #72, Api.Mail #378 et Mobile #132 fermées sans merge, branches supprimées ; l'arbre de weda2 est revenu à son dernier commit. Aucune migration n'a atteint `develop`.
- **Conservé** : les consignes apprises pendant le cycle (`conventions/csharp.md`, `conventions/e2e.md`, `agents/develop.md`) et le correctif de `Tools/contracts/contract_impact.py`, indépendants du code retiré.

### v0.9 — task-492 : « Pour moi » et « À traiter », la puce porte son compteur (client-mobile, weda2, catalogue api-mail)

- **État** : `done` — PRs en attente du merge humain (HAG).
- **PRs** : api-mail [#379](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/379) (catalogue
  e2e seul), client-mobile [#133](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/133).
  client-angular en code-only, non commité sur `feature/nova-mss-weda-integration` (mêlé à task-491 et au correctif
  « Pour moi » du 2026-11-22), **à commiter sur TFS avant le merge de la PR api-mail** (tests e2e Angular des
  scénarios montés).
- **Aucun changement de contrat** : `FolderDto.ToHandleCount` (chaque dossier IMAP et chaque tag) et `ForMeCount`
  (Boîte de réception, par personne) existaient. `contract_impact.py` : aucun impact.
- **Règles** (les deux clients) :
  - `toHandleChipCount` : le dossier affiché cherché **dans l'arbre** (`findFolderByPath`, `core/utils/folder-tree.util.ts`),
    ou le tag d'une vue sur un seul tag ; `null` pour une combinaison de tags et (weda2) la vue « Mails du patient » ;
  - `forMeChipCount` : `ForMeCount` de la Boîte de réception, `null` s'il n'est pas servi ;
  - puce affichée si le compteur n'est pas 0, ou si elle est active ; sans chiffre si `null` ;
  - effet de la liste : la vue active (puce, tags, dossier, et la génération de la boîte sur mobile) est retenue dès
    qu'elle compte au moins 1 ; un compteur 0 dans une vue jamais vue non nulle renvoie sur « Tous » (weda2 :
    `setFilter`, mobile : `applyInboxFilter`), et pour une vue par tag un repli sur « Tous » propre à la combinaison
    (`tagViewFilterFallback` weda2, `tagViewFallback` mobile) qui n'enregistre jamais le réglage ;
  - weda2 : la mémoire de la vue vit dans `MailStateService.countedChipSeen` (la liste est démontée quand un message
    occupe l'écran) ; l'entrée « Pour moi » du menu (`folder-for-me`), `MailEventService.forMeRequested$` et
    `MssMailComponent.openForMe` sont retirés.
- **Revue** : passage 1 CHANGES REQUESTED — B1 (sous-dossiers : recherche au seul premier niveau), S1 (mobile, clé
  sans la boîte), S2 (weda2, mémoire dans le composant), S3 (solde e2e limité à l'INBOX), S4 (tests mobile) ; reprise 1 ;
  passage 2 APPROVED.
- **Tests** :
  - weda2 `mail-list.chip-counters.spec.ts` (22 cas), `folder-tree.util.spec.ts`, `mail-folder-list.for-me.spec.ts`
    réécrit (l'entrée a disparu) ; mobile `inbox.page.chip-counters.spec.ts` (20 cas), `folder-tree.util.spec.ts` ;
    rouges sur le code d'avant ou par mutation (collante, retour sur « Tous », inconnu lu comme 0, repli qui enregistre) ;
  - e2e : E2E-TRIAGE-001 v2 (la puce porte le nombre du serveur et baisse de un), E2E-ASSIGN-001 v2 (puce « Pour moi »
    au nombre du serveur, plus d'entrée de menu sur weda2), E2E-ASSIGN-003 v1 (0 → 1 → 0 actif → disparaît sur
    « Tous ») ; mutations servies rouges sur l'assertion visée, sur les deux clients ;
  - voies complètes : mobile 77/77, angular 98/98 (1 flaky E2E-SEARCH-004 hors task), parité verte ; Sonar skipped
    (aucun fichier analysé).
- **Prévention** : `conventions/angular.md` — `dossier-cherche-dans-l-arbre` (deux autres sites de même forme
  relevés : weda2 `mail-list.component.ts`, dossier source d'un déplacement ; mobile `mail-detail.component.ts`),
  `service-propre-au-composant` passe à 2 ; `agents/develop.md` §Q 2b : contrôle mécanique `folders().find` sur un
  chemin.
- **Ouvert** : S-a (`forMeKeys` lit 100 attributions au plus) ; S-b (weda2, même dossier rechoisi, message ouvert :
  la puce active reste à 0, conforme à la règle).
- **État au 2026-11-25** : `archived` (mergée).

### v0.10 — task-493 : « Traité » traite aussi les précédents du fil (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG).
- **PRs** : dtos-mss [#73](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/73), api-mail
  [#380](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/380), client-mobile
  [#134](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/134). client-angular en code-only, non
  commité sur `feature/nova-mss-weda-integration` (10 fichiers, liste dans le task file).
- **Contrat** : `HealthPlatform.Dtos.Mss` **632.0.0** — `MailHandlingGesture.Thread = 8` (ajouté en fin),
  `MailHandlingResultDto : MailHandlingDto { Thread }` (réponse du bouton, corps de « Annuler »).
  `contract_impact.py` : api-mcp aucun impact ; client-mobile et client-angular IMPACT « énumération
  MailHandlingGesture modifiée », adaptés (`Thread = 8`, libellé « (avec le fil) »).
- **Règles** (`MailHandlingService`, `MailThreadHandlingRule`) :
  - bouton « Traité » et `PUT …/emails/bulk/status/handled?thread=true` (« Traité » sur une sélection) : précédents =
    messages du fil envoyés strictement avant (date d'envoi), ni brouillon ni Corbeille (SPECIAL-USE ; la Corbeille par
    nom est déjà hors « À traiter »), **à traiter**, non attribués à une autre personne (attribution ouverte,
    `AssigneeTenantId` ≠ la personne) ; un CR de biologie en attente est écarté et rendu dans `ExcludedBiology` ;
  - un message **désigné** par le geste n'est jamais candidat précédent (B2) ; filtre « à traiter » avant le
    dédoublonnage par Message-ID (S1) ;
  - geste `Thread`, une trace `MailMarkedHandled` par message ; une passe « lu » et une publication temps réel pour le
    message et son fil ; l'import Weda et « Traiter les N messages affichés » restent sans fil.
- **Lecture des fils** : `MailHandlingRepository.GetThreadsAsync` — `ThreadMessageIds.CollectAsync` à plusieurs départs
  (une passe de requêtes pour toute une sélection), `ThreadMessageIds.Roots` (union-find sur `In-Reply-To` /
  `References`), `ThreadMessageIds.Variants` partagé ; génération courante, biologie en attente en une requête.
- **Revue** : anticipée passage 1 CHANGES REQUESTED — B1 (mobile : `inbox.page.ts` `bulkHandle` sans `thread`), B2 (CR
  sélectionné écarté deux fois), B3 (« lu » des précédents non prouvé), S1, S4 (fenêtre d'annulation e2e), S5 ; reprise
  1 ; passage 2 APPROVED ; validation finale APPROVED.
- **Tests** :
  - unitaires `MailHandlingServiceTests` (+14 cas : précédents seuls, plus récent exclu, déjà traité, attribué à un
    autre / à soi, biologie, Corbeille et brouillons, hors fil, biologie sur le message, import Weda, remis à traiter,
    sélection avec / sans fil, CR désigné écarté une fois, deux copies) ;
  - intégration `FolderOperationsEndToEndTests.ThreadHandling` (3) : fil A, CR signalé, B attribué à la délégataire, C,
    D ; refus 409 ; délégataire et « Annuler » ; sélection avec / sans fil ; « lu » des précédents ;
  - mutations rouges M1 à M13 (bouton sans fil, attribution ignorée, plus récent traité, sélection sans fil, biologie
    traitée, « Annuler » réduit, Corbeille/brouillon, biologie du message, affichés avec fil, dépôt sans fil,
    précédents non lus, désigné candidat, dédoublonnage avant filtre) ;
  - weda2 : `mail-handling.service.spec` (+7), `mail-handling.util.spec`, `mail-detail.handled.spec`,
    `mail-list.gestures.spec` ; mobile : `mail-handling.service.spec` (+6), `mail-handling.util.spec`,
    `mail-detail.handling.spec`, `mss-api.service.spec`, `inbox.page.spec` ;
  - suites : api-mail 368 + 4 360 + 749 + 1 388 + 1 375 (Release, couverture) ; mobile 1 713 ; mss-lib 1 948 ; weda2
    2 683 ;
  - e2e : **E2E-TRIAGE-008** v1 (mobile et angular, rouge sous mutation client sur mobile) ; voies mobile 79/79,
    angular 100 (+1 flaky E2E-SEARCH-004, 1 quarantaine E2E-COMPOSE-002), parité verte.
- **Sonar** : QG OK, new coverage 95,7 → 95,9 %, 0 bug / vulnérabilité / smell ; 1 S125 corrigé dans `MailRepository`
  (commentaire du correctif `6bd1a610`, hors task).
- **E2E-CONV-003 stabilisé** (mobile, `d748346`, sur demande humaine) : la poll lisait le chip du fil par `isVisible()`
  juste après le rechargement (rouge 2/2 alors que le fil était formé) ; lecture par `isShown`, choix de la vue rejoué
  jusqu'au segment coché ; rouge sous mutation (chip masqué). Le parcours weda2 a la même forme, vert, non modifié.
- **Prévention** : `conventions/csharp.md` S125 → 39 ; `conventions/angular.md` `action-a-deux-entrees` → 2 (recenser
  les points d'entrée sur tout `src/` de chaque client) ; `conventions/e2e.md` `mutation-non-servie` → 9 (serveur weda2
  tombé, ne jamais laisser une mutation dans l'arbre servi par la recette), `fil-depose-a-la-seconde` → 4 (cause
  établie), `isvisible-sans-attente` → 2.
- **Ouvert (suggestions de revue)** : mobile `applyBulk` pose `Bulk` sans auteur sur les précédents rendus par
  `?thread=true` jusqu'au temps réel ; sélection sur deux dossiers (une requête par dossier) : un message peut être
  traité deux fois et un CR compté deux fois ; coût de `References LIKE` à mesurer au banc ; preuve d'intégration
  Corbeille / brouillons ; preuve par mutation du parcours weda2 non obtenue (serveur de dev tombé, puis recette de
  l'humain sur les ports), parcours vert sans mutation.

### v0.11 — task-494 : en mode Conversation, la ligne d'un fil ne se déplie plus (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG).
- **PRs** : dtos-mss [#79](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/79), api-mail
  [#391](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/391), client-mobile
  [#143](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/143). client-angular en code-only, non
  commité sur `feature/nova-mss-weda-integration` (20 fichiers, liste dans le task file).
- **Contrat** : `HealthPlatform.Dtos.Mss` **651.0.0** — `MailDto.HasUnreadInThread` (`bool?`, absent du JSON quand il
  est nul). `contract_impact.py` : api-mcp, client-mobile et client-angular « aucun impact » (ajout de champ).
- **Règle** : vrai si un message du fil est non lu **dans le dossier listé**, ce message compris, dans la génération
  courante du dossier (`UidValidity`) ; sans les fils (mode Liste), `!IsRead`. Le compteur de non-lus du dossier et la
  route `GET /api/v1/mail/thread/{messageId}` ne changent pas (la vue chat de task-487 appelle toujours la route).
- **api-mail** :
  - chemin base : `MailRepository.GetThreadFolderViewsAsync` (`ThreadFolderView` : feuille et UID non lus par fil),
    génération lue par sous-requête scalaire dans la commande des candidates — budget de la page de liste inchangé,
    32 commandes SQL ; `ComputeThreadCountsAsync`, `BuildBulkMailDto` ;
  - chemin en ligne : `OnlineMailDataProvider` — l'état lu de la messagerie fait foi pour les messages de la page, la
    base de la boîte pour les messages du fil hors page ; même appartenance au fil sur les deux chemins (reprise 1).
- **Clients** : dépliage retiré (état, appels du dépliage, lignes enfants, styles) ; indicateur
  `mail-list-row-thread-indicator` (bulle + nombre, libellé « N messages », à partir de 2, mode Conversation) qui
  remplace « (N) » / « N messages » sur weda2 et la pastille de l'anneau sur mobile ; gras
  `!isRead || (Conversation && hasUnreadInThread === true)` ; `markListedRead` au retour de la vue chat ; relecture du
  champ après un geste « Lu », une requête par dossier.
- **Revue** : anticipée passage 1 CHANGES REQUESTED (appartenance au fil sur les deux chemins d'api-mail, preuve hors
  ligne, état de la ligne après un geste « Lu ») ; reprise 1 ; passage 2 CHANGES REQUESTED — P1, né de la reprise 1 :
  une relecture `GET emails/{ids}` par écho temps réel d'un « Traité » ; reprise 2 (mobile : attente d'écho posée avant
  l'envoi, fenêtre de 500 ms, droit de relecture pris à la réponse ; weda2 : une relecture en vol par dossier et un
  rattrapage, `handledSeen`, retenue pendant `markHandled` / `handleBulk`) ; passage 3 APPROVED ; validation finale
  APPROVED, sans diff depuis l'approbation.
- **Tests** :
  - intégration `ConversationEndToEndTests` (3) : feuille lue et ancien non lu, puis lu ; non-lu rangé dans un autre
    dossier ; mode Liste. `ThreadCountConvergenceTests` (4), `MailRepositoryThreadUnreadTests` (7, PostgreSQL),
    `ThreadUnreadFlagTests` (9 unitaires) ;
  - mutations rouges M1 à M7 et D (ligne réduite au message affiché, base qui fait foi pour la page, non-lus de tous
    les dossiers, portée au dossier et filtre de génération retirés, génération périmée, pas de champ sans les fils,
    génération lue à −1) ;
  - weda2 : `mail-list.thread-indicator.spec` (51), `mail-key.util.spec` (7), specs adaptés de `mail-header`,
    `mail-list`, `mail-search`, `mail-state.service`, `mail-ring.util` ; mobile : tests de liste, d'état et de
    traitement qui comptent les requêtes ;
  - suites : api-mail 388 + 4 458 + 756 + 1 431 + 1 425 (Release, couverture) ; mobile 2 291 ; mss-lib 2 488 ; weda2
    2 684 ;
  - e2e : **E2E-CONV-004** v1 (mobile et angular), **E2E-MAIL-006** v2 (angular), **E2E-RING-005** v2 ; voies mobile
    90/90, angular 113/113, 0 flaky, 1 quarantaine (E2E-COMPOSE-002, 60 jours, à lever), parité verte.
- **Sonar** : QG OK, new coverage 96,2 → 96,1 %, 0 bug / vulnérabilité / smell, aucune issue à corriger.
- **Spec stabilisé** (mobile, `9f44d6c`) : `mail-compose.component.spec.ts`, « suggestions de destinataires »
  (task-388), n'était vert que si un autre spec avait démarré Ionic avant lui (ordre Jasmine aléatoire) ; il définit
  maintenant les composants Ionic qu'il lit (`defineCustomElements`).
- **Prévention** : `conventions/csharp.md` S125 (récidive), `premisse-de-test-integration` (récidive),
  `page-de-liste-budget-sql` (nouveau) ; `conventions/angular.md` `erreur-rxjs-non-geree-test-vert`,
  `style-calcule-vide-sous-ionic`, `echo-temps-reel-compte-ses-requetes`, `spec-vert-grace-a-un-autre-spec`
  (nouveaux) ; `conventions/e2e.md` `absence-pendant-chargement` (récidive), `depot-en-chaine-deux-fils`,
  `dernier-depose-n-est-pas-le-dernier-du-fil` (nouveaux).
- **Ouvert (arbitrages H1 à H7, portés dans les PR)** : accusé ou copie non lus que la vue chat ne lit pas (H1) ; ligne
  de DoD « plus aucun appel à la route du fil » à amender (H2) ; un seul indicateur de compte (H3) ; filtre « Non lus »
  en mode Conversation (H4) ; portée de « Marquer comme lu » sur la ligne (H5) ; résultats de recherche (H6) ; compteur
  du dossier après la vue chat sur mobile (H7). Suggestions laissées : G1, G2 (mobile), S-A, S-B, S-C (weda2).
  `state.threadCounts` (weda2) n'est plus lu que par son spec : candidat au retrait. Stitch `mail-list` non mis à jour.

### v0.12 — task-504 : réglages, la page d'arrivée au choix de la personne (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG).
- **PRs** : dtos-mss [#80](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/80), api-mail
  [#392](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/392), client-mobile
  [#144](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/144). client-angular en code-only, non
  commité sur `feature/nova-mss-weda-integration` (33 fichiers, liste dans le task file). Les tests Angular
  d'E2E-SETTINGS-007 et d'E2E-WEDA-004 sont à commiter sur TFS avant le merge de la PR api-mail (le catalogue les
  exige).
- **Contrat** : `HealthPlatform.Dtos.Mss` **654.0.0** — `UserSettingsDto.LandingPage` (`LandingPageType?`,
  `Dashboard = 0`, `Mail = 1`), absent du JSON tant que rien n'est choisi ; le serveur ne pose aucune valeur par
  défaut. `contract_impact.py` : api-mcp, client-mobile et client-angular « aucun impact » (ajout de champ). Aucune
  route nouvelle, aucune migration : le réglage vit dans le JSON de la ligne `UserSettings` de la personne.
- **api-mail** (`ba23f1dd`) : `SettingsController.SaveSettingsAsync` refuse une valeur hors énumération
  (`ValidationException` → 400 `problem+json`), réglage précédent conservé ; `[Audited(SettingsChanged)]` inchangé.
- **weda2** : `LandingPageService.resolve()` (choix de la personne dans la boîte ouverte, sinon `MSS_HOME_PAGE` ;
  lecture marquée `MSS_SILENT_READ`, bornée à 3 s ; l'intention d'envoi de Weda l'emporte sur le tableau de bord) ;
  `landingPageGuard` sur l'entrée `''` du module, après `mailboxGuard` ; les retours qui lisaient `MSS_HOME_PAGE`
  passent par `resolve()` (sélecteur, rattachement, choix, gestion, accès suspendu), et l'écran « messagerie
  indisponible » rend la main à l'entrée du module ; cartes `settings-landing-page`, `-dashboard`, `-mail`, `-check`
  (groupe radio, flèches, Espace, Entrée) ; `error.interceptor` de weda2 muet sur une lecture silencieuse.
- **client-mobile** (`d08020d6`) : `landingPageGuard` sur l'enfant `''` de la coquille à onglets (Messages si choisi,
  Accueil sinon, repli à 3 s) ; `/home` → `/tabs` ; connexion e-CPS et retour Pro Santé Connect par `/tabs`
  (`LANDING_ENTRY_URL`), adresse mémorisée prioritaire ; cartes « Accueil » et « Messages » ;
  `UserSettingsService.updateLandingPage` part de l'objet lu du serveur. Après un changement de boîte : onglet
  Messages, inchangé.
- **Revue** : anticipée passage 1 CHANGES REQUESTED (B1 : l'écran « messagerie indisponible » de weda2 lisait le
  réglage avant qu'une boîte soit ouverte ; R2 : négatif non prouvé dans E2E-SETTINGS-007 mobile) ; reprise 1 ;
  passage 2 APPROVED ; `/e2e` rouge sur la voie Angular (3 tests : ancre `patient-widget` dépendante des données dans
  E2E-SETTINGS-007 et E2E-WEDA-004, course avec la navigation de la bascule dans E2E-MAILBOX-007) ; reprise 2 lancée
  par l'humain, tests seuls ; passage 3 APPROVED ; validation finale APPROVED, sans diff depuis l'approbation.
- **Tests** :
  - intégration `FolderOperationsEndToEndTests.LandingPage.cs` (2) : absente tant que rien n'est choisi, relue après
    enregistrement, propre à chaque personne de la boîte, 5 traces `SettingsChanged` au nom de la personne réelle ;
    valeur hors énumération refusée (2, -1, 99) ;
  - rouges : « Attendu 400, reçu 200 » avant le correctif ; mutations M1 (champ annulé avant l'écriture), M2 (défaut
    posé à la lecture), M3 (`[Audited]` → `[TraceExempt]`) ;
  - weda2 : `landing-page.service.spec`, `landing-page.guard.spec`, `mss-settings.landing-page.spec`, un
    `*.landing-page.spec` par écran de retour ; mutations W1 à W6f, S1 à S8, MS1 à MS4 ; mobile :
    `landing-page.guard.spec` (garde seule puis routage réel), `authentication.page.spec` ; mutations G1 à G6, L1 à
    L3, U1, P1 à P6 ;
  - suites : api-mail 388 + 4 458 + 756 + 1 436 + 1 429 (17 ignorés) ; mobile 2 323 ; mss-lib 2 545 ; weda2 2 686 ;
  - e2e : **E2E-SETTINGS-007** v1 (mobile et angular), **E2E-WEDA-004** v1 (angular) ; mutations servies E1 à E3
    (Angular), ME1 à ME6 (mobile) ; voies mobile 91/91 (réutilisée, même empreinte), angular 115/115, 0 flaky,
    1 quarantaine (E2E-COMPOSE-002, 61 jours, à lever), parité verte.
- **Sonar** : QG OK, new coverage 96,1 %, 0 bug / vulnérabilité / smell, aucune issue à corriger. Analyse réutilisée au
  second passage de la chaîne (même révision `ba23f1dd` sur le serveur).
- **Prévention** : `conventions/angular.md` `reglage-de-boite-lu-boite-ouverte` (nouveau) ; `conventions/e2e.md`
  `banniere-d-erreur-en-attente`, `attente-de-reponse-qui-masque-l-assertion`, `scenario-neuf-vu-vert-seul`
  (nouveaux), `ancre-conditionnelle`, `accueil-selon-l-hote`, `precondition-du-negatif`, `mutation-non-servie`
  (récidives).
- **Ouvert (arbitrages A1 à A4, portés dans les PR)** : dans Weda avec « Tableau de bord » choisi, l'entrée attend la
  réponse de l'hôte sur l'intention d'envoi, sans écran (A1), jusqu'à 120 s si l'hôte ne répond pas (A4) ; mobile,
  l'écran de choix de boîte à la connexion ouvre toujours Messages (A2) ; weda2, un clic fait pendant la lecture du
  réglage après une bascule de boîte est écrasé par la navigation (A3). Suggestions laissées : S2, S3, S5
  (`--ds-color-brand` défini nulle part), S6, S8 à S15 (dont E2E-DASH-001 dépendant des non lus du jeu de données).
  Stitch `settings` : les deux cartes restent à ajouter.

---

### v0.13 — task-524 — Actions de dossier sur weda2 et mobile

- PR ouvertes le 13 décembre 2026, validation humaine en attente. Contrats 662.0.0.
- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/82
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/400
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/147
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12395
- `FolderActionService.cs` fige les cibles à la prévisualisation et réduit la sélection à la confirmation.
  Une copie hors périmètre exclut le message entier. Les résultats à acquitter et les attributions à un tiers
  sont écartés. Annulation du traitement en transaction, avec contrôle de l'horodatage.
- Migration 20261213214700 du registre, `audit_traces.mail_ids` en uuid[] et GIN par partition.
  Le filtre MailId retrouve les cibles. Si la persistance du traitement échoue après la lecture IMAP,
  une trace liée conserve les nouvelles lectures sans compter de traitement réussi.
- API 8 620 réussites, 17 ignorés. Tests Angular 5 250, mobile 2 329. SonarQube OK, 95,4 % de couverture
  du nouveau code. Socle et E2E-FOLDER-005/006/007 v1, neuf parcours verts et parité vérifiée.
  Les suites intégrales de nuit et la validation manuelle restent distinctes.

---

### v0.14 — task-532 : la pastille du dossier est juste après une action de dossier (api-mail, client-mobile, weda2)

- PR ouvertes le 15 décembre 2026 (forge-2), label `awaiting-human-merge`. La task porte `**Corrige la nuit**: 2026-12-15`.
  - api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/405
  - client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/151
  - client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12519
- Cause : la nuit e2e du 2026-12-15 a vu E2E-FOLDER-005 v1 rouge sur la voie Angular. Après une action de dossier,
  `ReconcileFolderAsync` (task-524) invalidait le cache de la liste des messages, mais jamais
  `RedisKeys.Folder.Metadata(email)`. Ce cache porte `UnreadCount` et `Count` et vit 5 min (task-229). weda2 relit
  l'arbre sans `refresh`, et recevait donc l'ancien compteur. `ToHandleCount` et `ForMeCount` sont calculés après le
  cache (`MailController.ApplyWorkCountsAsync`) : ils étaient déjà justes.
- Correctif : `ImapService.FolderActions.cs`, `ApplyFolderFlagsAsync`. Un drapeau `stored` est posé avant le premier
  STORE/EXPUNGE, puis `ForgetFolderTreeAsync()` s'exécute dans le `finally`, même si la réconciliation échoue en
  partie. Une panne du cache est journalisée par type d'exception, sans donnée, et l'action n'échoue pas.
- Tests :
  - `ImapServiceFolderTreeCacheTests`, 9 tests unitaires ;
  - `FolderOperationsEndToEndTests.FolderTree`, 4 tests d'intégration sur la vraie pile : lu et « Annuler »,
    traité, Vider la Corbeille, refus. Rouges sous mutation : attendu 0 / obtenu 3 ; (3,1) / (6,1) ; (0,0) / (2,2).
  - Deux tests instables antérieurs corrigés : capture d'activités en `ConcurrentQueue`, et
    `CapturingLogger.Snapshot()`.
- E2E-FOLDER-005 v2 (mobile et Angular requis) : l'arbre est chargé et la pastille vue avant le geste. Le scénario
  est rouge joué seul sur le bug (pastille restée à 7) et sur la mutation mobile de `refreshFromMailServer`, puis
  vert. Consigne `etat-initial-en-cache` dans `conventions/e2e.md`. E2E-FOLDER-006 ne partage pas cette cause : il
  reste au registre des flaky.
- Suites :
  - api-mail : domain 388, infra 752, api 1483, application 4630 (1 ignoré), integration 1528 (18 ignorés), sur le
    code fusionné avec `develop`. `MailClientSessionManagerCoverageTests.AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted…`
    a été rouge une fois, puis vert 5/5 seul : c'est une course antérieure dans le test, une task est à ouvrir.
  - mobile et Angular : build et suites verts.
- SonarQube : Quality Gate OK, 100 % de couverture du nouveau code, CA1859 corrigé dans un helper de test. Couverture
  du projet de 97,4 à 98,5 %.
- e2e : socle et E2E-FOLDER-005 v2 sur les deux clients, porte verte. Un flaky Angular : coupure du proxy de dev en
  montage commun.
- Revue : APPROVED aux deux passages, aucune reprise.

### v0.15 — task-488 : une réponse ne cite que le message d'origine (dtos-mss, api-mail, api-mcp, client-mobile, weda2)

- PR ouvertes le 16 décembre 2026 (forge-1), label `awaiting-human-merge`. Ordre de merge : dtos-mss, api-mail, puis
  les consommateurs (règle 11).
  - dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/84
  - api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/407
  - api-mcp : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/17
  - client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/153
  - client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12529
- Contrat : `ReplyQuoteDto` et `ConversationReplyRequestDto.IncludeOriginal`, `HealthPlatform.Dtos.Mss` 667.0.0 ; miroirs
  TypeScript sur les deux clients. `contract_impact.py check` : aucun impact × 3.
- api-mail : `GET …/reply-quote` (`ReplyQuoteController`) et `ReplyQuotes.Of`, qui réutilise
  `ConversationQuoteSplitter` (task-487) : texte propre, ou message entier dans le doute. `ConversationReplyComposer`
  cite le texte propre et respecte `IncludeOriginal`, sans en-tête « a écrit » pour une citation sans texte.
  `ConversationService` attend jusqu'à 8 s le texte d'un message « analysé ailleurs » (`EnrichmentOutcome.InProgressElsewhere`,
  `MailPromotionClaim`), et seulement pour les messages du fil. Sinon, 503 `UnavailableException` (`RequireContent`),
  avec un message propre au hors-ligne (`QuotedMessageOffline`). Rien ne part, et une réponse sans citation reste
  possible (202, mise en file).
- api-mcp : `ReplyTools` cite le message entier quand la citation est introuvable (404) ou indisponible (503).
- Clients : citation du texte propre, case « Inclure le message d'origine » (rédaction et vue chat), retrait vers un
  destinataire nouveau avec « Citation retirée » et « Remettre la citation ». Une citation vide se replie sur le message
  entier, et les participants du fil sont conservés.
- Règle 1b : tests d'intégration de bout en bout sur GreenMail pour la citation, la réponse en chat (texte propre,
  `IncludeOriginal` faux, en-têtes du fil), l'attente du texte analysé ailleurs, le 503 sans envoi et le refus hors
  ligne. Chacun est vu rouge, par mutation ou sur le code d'avant.
- e2e : E2E-QUOTE-001, 002 et 003 v1, requis sur mobile et Angular. Le premier `/e2e` était rouge sur E2E-QUOTE-002 :
  le déroulé réutilisait le même destinataire nouveau pour la seconde réponse. Le scénario a été corrigé sur décision
  humaine du 2026-12-15, avec une seconde adresse distincte. Passage final : socle + 3 scénarios, mobile 4/4 et
  Angular 5/5, aucun flaky, parité verte.
- Revue : 7 passages, **5 reprises** (plafond atteint sans arrêt). Cause racine du bloquant principal : une citation
  vide quand le message était en cours d'analyse par une autre requête. Ont suivi le hors-ligne, la preuve
  d'intégration manquante (récidive tolérée une fois) et la cible de l'attente. APPROVED au passage 7.
  Arbitrage ouvert : refuser ou envoyer sans citation hors ligne ; citation d'un brouillon de réponse rouvert.
- Suites après fusion de `develop` : api-mail domain 388, application 4 649 (1 ignoré), infrastructure 757, api 1 453,
  intégration 1 533 (18 ignorés) ; api-mcp 794 ; client-mobile 2 400 ; weda2 vert. SonarQube : Quality Gate OK,
  couverture du nouveau code 99,1 %, 0 nouveau constat, couverture du projet 97,4 → 97,5 %.
- Conventions : `conventions/csharp.md` (« analysé ailleurs » n'est pas encore en base), `conventions/angular.md`
  (`citation-serveur-vide`).

### v0.16 — task-556 — Lecture de la copie reçue dans une conversation

- État `done`, recette humaine en attente. PR [api-mail #423](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/423),
  [mobile #162](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/162)
  et [weda2 #12704](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12704).
- Dans `src/Application/Services/Implementation/ConversationService.cs`, la première page marque les copies
  reçues avant pagination, indépendamment du choix de la bulle par Message-ID. Ni accusé ni copie envoyée
  modifiés. Le test HTTP `SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate` vérifie la relecture en base,
  la bulle unique, la page suivante et la personne réelle dans la trace MailRead. Aucun nouveau journal
  applicatif dans les ajouts des trois dépôts. Aucun changement de contrat ni publication NuGet.
- Les clients mettent à jour la liste par dossier et UID, avec les copies lues du fil. Les gardes écartent
  les réponses obsolètes. Deux reprises couvrent les arrivées concurrentes et les fausses pastilles.
  En cas d’arrivée simultanée, la pastille peut tarder sur le web ou manquer sur mobile.
- API 9 183 réussites et 19 tests ignorés. Mobile 2 507 réussites. weda2 12 cibles vertes, dont 9 en cache,
  et 3 cibles affectées avec couverture sans cache. MSS 757,86 ko pour 1 Mo après deux synchronisations.
  SonarQube vert sur af9311af, nouveau code 97,6 %, projet 97,4 %, zéro anomalie nouvelle. Mesures conservées
  après synchronisation, seul le catalogue a changé sur l’API.
- `E2E-CONV-006` v1 rouge puis vert sur les deux clients. Porte finale verte, 4 tests weda2 rejoués et
  2 mobiles réutilisés à empreinte identique. Le parcours clavier a échoué en préparation lors du premier
  passage puis réussi sur la voie seule. Le diagnostic commun reste suivi dans task-574.

### v0.17 — task-591 — L'assistant IA ouvert depuis une sélection remplace la vue chat (weda2, catalogue api-mail)

- État `done`, recette humaine en attente. PR [api-mail #433](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/433)
  (catalogue seul) et [weda2 #12789](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12789).
  `client-mobile` non concerné : l'assistant y est une page à part, sans volet partagé avec la conversation.
- Cause : `MssMailComponent` posait l'état de l'assistant à côté de celui de la vue chat, et le gabarit donne la
  priorité à la conversation. L'assistant restait actif, invisible, et réapparaissait à la fermeture du fil.
- Correctif dans `libs/mss/src/features/mail/services/mail-state.service.ts` : `openAiChat()` ferme la conversation,
  `openConversation()` ferme l'assistant (`closeAiChat()`, qui oublie les messages confiés). Le composant délègue
  au service ; sa méthode privée `closeAiChat` disparaît.
- Tests : 4 tests unitaires du service et un test de composant (`mss-mail.component.ai-conversation.spec.ts`, avec
  et sans volet de lecture), vus rouges avant le correctif. mss-lib : 232 fichiers, 2 940 tests verts. Aucun code
  serveur, aucun contrat, aucun impact sur les consommateurs (`contract_impact.py`).
- `E2E-AI-003` v1 (angular requis, mobile non applicable) : vu rouge par deux mutations servies (assistant non
  affiché, puis assistant qui réapparaît), puis vert. Porte finale verte sur `socle,E2E-AI-003`, un flaky connu
  (E2E-COMPOSE-001 angular, 12 occurrences). Sonar sans objet (aucun fichier C#), lint MSS propre.

### v0.18 — task-601 — Mobile et catalogue e2e : traiter la liste et « Tout marquer comme traité » comme weda2 (client-mobile, catalogue api-mail, tests weda2)

- État `done`, recette humaine en attente. PR [api-mail #441](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/441)
  (catalogue seul), [client-mobile #163](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/163) et
  [weda2 #12857](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12857) (tests e2e seuls ; le
  comportement weda2 est arrivé sur `feature/nova-mss-weda-integration` le 2026-12-23, hors chaîne, sur décision humaine).
- client-mobile : `services/folder-actions.ts` porté de weda2 (libellé « Voir le(s) N résultat(s) à acquitter », ordre,
  `question()` à zéro avec et sans raisons) ; `FolderActionService` (nouveau, extrait de `MailFolderListComponent` :
  aperçu, confirmation « Fermer » / « Voir les résultats à acquitter » sans « Confirmer », file, application, annulation) ;
  `MailHandlingMenuComponent` (`mss-mail-handling-menu`, menu « ⋯ » de la rangée des filtres de `inbox.page`) ; boutons
  de traitement retirés de `mail-list`.
- Tests : 10 preuves par mutation des tests unitaires et de composant mobile, toutes rouges ; suite mobile 2 602 verts ;
  api-mail inchangé hors catalogue (suite complète verte) ; mss-lib vert après synchronisation (correctif humain
  `e0909e7b` des tests `design-tokens` et `mail-button-names`, rouges sur la branche d'intégration).
- E2E : `E2E-TRIAGE-002` v2 et `E2E-FOLDER-009` v1 (mobile et angular requis). FOLDER-009 vu rouge sur le mobile non
  corrigé, puis par mutation du geste et du filtre de la file sur les deux clients (deux reprises de revue). Porte
  verte sur `socle,E2E-FOLDER-009,E2E-TRIAGE-002`, parité verte, aucun flaky. Sonar et mutation sans objet (aucun
  fichier C#), lint propre. Stitch : écran `mail-handling-menu` non matérialisé (timeout), prompt consigné.

### v0.19 — task-610 — Conversation et réponse : ne jamais masquer une ligne écrite par l'auteur (api-mail)

- État `done`, recette humaine en attente. PR [api-mail #447](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/447).
  Aucun contrat, client ni migration touché (`contract_impact.py` : aucun impact).
- Cause : `ConversationQuoteSplitter.SkipMarks` sautait les lignes « De : », « Date : », « Objet : »… de tête d'historique
  sans les comparer au message parent, et le découpage se disait sûr. Même règle dans la vue chat et dans `ReplyQuotes`.
  Trouvé par l'essai de tests par propriétés du 2026-12-24.
- Correctif : `SkipMarks` supprimé, une seule introduction passée ; bloc d'en-têtes complet et contigu (De, Envoyé ou Date
  daté, À, Objet ; Cc avec adresse) ; attribution ancrée (date après « Le » / « On », ou adresse avant « a écrit ») ; marque
  apparente non reconnue → `IsSafe` faux, message entier.
- Tests : `ConversationRulesTests`, `ReplyQuotesTests` et `ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_…`
  (bulle et citation lues dans les réponses HTTP), vus rouges. `ConversationCorpusTests` inchangé et vert. Propriétés P1 à P5
  vertes sur 200 000 messages (copie jetable, CsCheck hors api-mail). Suite complète : 0 échec.
- 1 reprise de revue (preuve cherchée n'importe où dans la ligne). Sonar : Quality Gate OK, code nouveau couvert à 97,5 %, 0 constat
  nouveau. Mutation : 83,2 %, 8 survivants sur lignes modifiées. e2e : socle vert sur les deux clients, aucun scénario créé.
- Limites : une phrase de l'auteur en forme d'attribution datée ou adressée, juste au-dessus de « > » sans vraie attribution, se
  replie encore (S3, S4 de la revue) ; un vrai bloc d'en-têtes incomplet n'est plus replié. Prévention : `conventions/csharp.md`,
  « ligne-masquee-sans-preuve ».

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle | Task |
|---|---|---|
| `api-mail/src/Domain/Rules/DocumentAnchor.cs` | identité stable d'un document reçu | task-453 |
| `api-mail/src/Domain/Entities/MailDb/ManualPatientAttachment.cs` | rattachement manuel ancré | task-453 |
| `api-mail/src/Infrastructure/Repositories/MailDb/DocumentWorkStateRelinker.cs` | re-liaison des états orphelins | task-453 |
| `api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.WorkStates.cs` | clé à l'ingestion, re-liaison, traces | task-453 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261111120000_AnchorDocumentWorkStates.cs` | schéma (sans reprise de données) | task-453 |
| `dtos-mss/AuditActionType.cs` (70, 71) | actes système de re-liaison | task-453 |
| `api-mail/tests/mss.mail.e2e/E2eMessage.cs` | `message --move`, `--kind bio-hprim` | task-453 |
| `api-mail/src/Domain/Rules/MessageTracking.cs` | règle unique du suivi | task-466 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261113120000_AddMailboxTrackingStart.cs` | `Mails.ArrivalDate`, table `MailboxTrackingStart` | task-466 |
| `api-mail/src/Application/Services/Mailboxes/MailboxTrackingService.cs` | lecture, changement tracé, éviction | task-466 |
| `api-mail/src/Api/Controllers/V1/MailboxTrackingStartController.cs` | `account/mailboxes/current/tracking-start` | task-466 |
| `dtos-mss/MailMedicalDocumentDto.cs` (`IsTracked`), `BiologyAckResolutionState` (3) | contrat du suivi | task-466 |
| weda2 `libs/mss/src/core/models/biology-ack.model.ts` (`isBiologyAckClaimed`) | règle « réclamé » côté web | task-466 |
| client-mobile `core/services/mailbox-tracking.service.ts` | date de la boîte ouverte | task-466 |
| `api-mail/src/Domain/Rules/MailReplySummaries.cs` | règle : qu'est-ce qu'une réponse, qui l'a écrite | task-459 |
| `api-mail/src/Infrastructure/Repositories/MailDb/MailReplyRepository.cs` | trace et lecture des réponses | task-459 |
| `api-mail/src/Application/Services/Implementation/MailReplyRecorder.cs` | auteur réel à l'envoi, `\Answered` | task-459 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261113130000_AddMailReplies.cs` | schéma `MailReplies`, `Mails.IsReport` | task-459 |
| `dtos-mss/MailReplySummaryDto.cs` | contrat du résumé de réponse | task-459 |
| `client-mobile` + weda2 `reply-banner` | bandeau et icône « répondu » | task-459 |
| `api-mail/src/Domain/Rules/TagNameRule.cs` | règle du nom et du code d'un tag | task-486 |
| `api-mail/src/Api/Controllers/V1/MailController.cs` (`GET tags`) | liste des tags de la boîte | task-486 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261116203100_WidenTagNames.cs` | `Tags.Name`/`Code` à 40 | task-486 |
| `client-mobile` + weda2 `core/utils/tag-suggestions.util.ts` | liste de choix de la saisie d'un tag | task-486 |
| `api-mail/src/Domain/Rules/SystemTagRule.cs` | les quatre tags système, décision unique | task-456 |
| `api-mail/src/Infrastructure/Repositories/MailDb/MailRepository.SystemTags.cs` | pose à l'arrivée, promotion, rattrapage | task-456 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261116232800_AddSystemTags.cs` | tags `SYSTEM`, `Mails.SystemTagsDecided` | task-456 |
| `api-mail` `SystemTagsRecoveryService` / `SystemTagsRecoveryScheduler` | rattrapage des messages existants | task-456 |
| `api-mail/src/Api/Controllers/V1/MailController.cs` (`GET tags/emails`) | vue paginée par tag(s), filtre | task-456 |
| `dtos-mss` `MailDto.IsAutomatic`, `FolderDto.TagType`, `UserSettingsDto.TagViewFilter` | contrat des vues par tag | task-456 |
| `api-mcp` `ToolViews.IsVirtual` | dossiers de tag hors de `list_folders` | task-456 |
| `api-mail/src/Domain/Rules/MailHandlingRule.cs` | règle « à traiter », décision unique | task-454 |
| `api-mail` `MailHandlingService`, `MailHandlingQueries`, `MailHandlingController` | gestes, compteurs, pages, 5 routes | task-454 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261117150000_AddMailHandlingStates.cs` | table `MailHandlingStates` (clé Message-ID) | task-454 |
| `dtos-mss` `MailHandlingDto`, `MailHandlingBulkResultDto`, `FolderDto.ToHandleCount`, `UserSettingsDto.FolderCounter`, `AuditActionType` 73 et 74 | contrat de l'état traité | task-454 |
| weda2 `mail-handling.service.ts`, `mail-handling.util.ts`, `ui/mail-undo-toast/`, `to-handle-kpi-tile/` | geste, annulation, tuile web | task-454 |
| client-mobile `mail-handling.service.ts`, balayage `mail-list` | geste, annulation, balayage mobile | task-454 |
| `api-mail` `MailAssignmentController`, `MailAssignmentService`, `MailAssignmentRepository` | attribution, « Pour moi », avis | task-457 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261117180000_AddMailAssignments.cs` | table `MailAssignments` (clé Message-ID) | task-457 |
| `api-mail` `SseNotificationBroker` (`RecipientId`) | avis adressé à une personne de la boîte | task-457 |
| `dtos-mss/MailAssignmentDto.cs`, `FolderDto.ForMeCount`, `AuditActionType` 75 et 76 | contrat de l'attribution | task-457 |
| weda2 `mail-assignment.service.ts`, `mail-assignee-picker/`, `core/models/mail-assignment.model.ts` | sélecteur, vue, avis web | task-457 |
| client-mobile `mail-assignment.service.ts`, `inbox.page.ts` (`loadNextForMePage`) | sélecteur, vue, avis mobile | task-457 |
| `api-mail/src/Domain/Rules/ConversationQuoteSplitter.cs` | découpage sûr de la citation et de la signature | task-487 |
| `api-mail` `ConversationDeliveryStates`, `DeliveryReportParser` | état d'envoi tiré des accusés reçus | task-487 |
| `api-mail` `ConversationController`, `ConversationService`, `ConversationRepository`, `ThreadMessageIds` | fil, lecture, réponse | task-487 |
| `api-mail` `ConversationReplyComposer`, `SignatureMarkers` | réponse composée par le serveur | task-487 |
| `api-mail/src/Infrastructure/Migrations/MailDb/20261117221900_AddMailReportLinks.cs` | liens des accusés vers l'envoi | task-487 |
| `dtos-mss/MailConversationDto.cs` | contrat de la conversation | task-487 |
| weda2 `features/mail/components/mail-conversation/`, `core/utils/conversation.util.ts` | vue chat web | task-487 |
| client-mobile `conversation/conversation-chat.page.*`, `patient-document-picker` | vue chat mobile | task-487 |
| `api-mail/src/Domain/Rules/MailThreadHandlingRule.cs` | règle « précédent du fil » | task-493 |
| `api-mail` `MailHandlingRepository.GetThreadsAsync`, `ThreadMessageIds` (`CollectAsync` multi-départs, `Roots`, `Variants`) | fils d'une sélection en une lecture | task-493 |
| `api-mail` `MailHandlingService` (`PlanAsync`, `PredecessorsAsync`, `HandleWithThreadAsync`), `MailHandlingController` (`thread`) | traiter avec le fil | task-493 |
| `dtos-mss` `MailHandlingGesture.Thread`, `MailHandlingResultDto` | contrat du geste « avec le fil » | task-493 |
| weda2 et client-mobile `mail-handling.service.ts`, `mail-handling.util.ts` ; mobile `inbox.page.ts` (`bulkHandle`) | avis, liste, « Annuler », sélection avec fil | task-493 |
| `dtos-mss/MailDto.cs` (`HasUnreadInThread`) | contrat : un message du fil est non lu dans le dossier | task-494 |
| `api-mail` `MailRepository.GetThreadFolderViewsAsync`, `ThreadFolderView`, `OnlineMailDataProvider.ApplyThreadFlags` | non-lu du fil par dossier, sur les deux chemins | task-494 |
| weda2 `mail-header` (indicateur), `mail-state.service.ts` (`markListedRead`, relecture par dossier), `core/utils/mail-key.util.ts` (`threadRootOf`, `belongsToThread`) | indicateur, gras et relecture web | task-494 |
| client-mobile `mail-list` (indicateur), `mail-state.service.ts` (`applyLiveEnrichment`, `beginThreadReread`), `mail-handling.service.ts` (attentes d'écho) | indicateur, gras et relecture mobile | task-494 |
| `dtos-mss/UserSettingsDto.cs` (`LandingPage`, `LandingPageType`) | contrat : la page d'arrivée de la personne | task-504 |
| `api-mail/src/Api/Controllers/V1/SettingsController.cs` (`SaveSettingsAsync`) | refus d'une page d'arrivée hors énumération | task-504 |
| weda2 `core/services/landing-page.service.ts`, `core/guards/landing-page.guard.ts`, `core/tokens/mss-silent-read.token.ts`, `core/utils/module-url.util.ts` | résolution de la page d'arrivée, garde d'entrée, lecture silencieuse | task-504 |
| weda2 `features/settings/mss-settings.component.*` (cartes « Page d'arrivée ») | choix de la page d'arrivée web | task-504 |
| client-mobile `core/auth/landing-page.guard.ts`, `tabs-routing.module.ts`, `settings/settings.page.*`, `user-settings.service.ts` (`updateLandingPage`) | garde d'entrée, cartes et enregistrement mobile | task-504 |

| `api-mail/src/Application/Services/Implementation/ImapService.FolderActions.cs` (`ForgetFolderTreeAsync`) | oubli de l'arbre des dossiers en cache après une action de dossier | task-532 |
| `dtos-mss` `ReplyQuoteDto`, `ConversationReplyRequestDto.IncludeOriginal` | contrat : citation de réponse et case « Inclure le message d'origine » | task-488 |
| `api-mail` `ReplyQuoteController`, `ReplyQuotes`, `ConversationReplyComposer`, `ConversationService` (`RequireContent`, attente « analysé ailleurs ») | citation du texte propre, attente du texte, refus 503 | task-488 |
| `api-mcp` `ReplyTools.ReplyQuotedTextAsync` | repli sur le message entier (404, 503) | task-488 |
| weda2 et client-mobile : rédaction (citation, case, « Citation retirée ») et vue chat (case sous la saisie) | citation de réponse côté clients | task-488 |
| `ConversationService`, `mail-conversation.component.ts`, `conversation-chat.page.ts`, `mail-state.service.ts` | Lecture des copies reçues et mise à jour du compteur | task-556 |
| client-mobile `services/folder-action.service.ts`, `services/folder-actions.ts`, `components/mail-handling-menu/` | actions de dossier et traitements de la liste alignés sur weda2 | task-601 |
| `api-mail/src/Domain/Rules/ConversationQuoteSplitter.cs` (`IntroductionEnd`, `HeaderBlockEnd`, `IsGenuineAttribution`) | reconnaissance d'un vrai début de citation, message entier au doute | task-610 |

---

## Annexe B — Inventaire fonctionnel daté (2026-12-24)

- 22 tâches historiques, dont 18 archivées (453, 454, 456, 457, 459, 466, 486, 487, 488, 492, 493, 494, 504, 524, 532,
  556, 591, 601), une en validation (610) et trois abandonnées (458, 462, 465).
- Scénarios e2e de l'EPIC au catalogue : 28 (E2E-AI-003 v1, E2E-CONV-006 v1, E2E-QUOTE-001, E2E-QUOTE-002, E2E-QUOTE-003, E2E-FOLDER-005, E2E-FOLDER-006, E2E-FOLDER-007, E2E-BIO-004, E2E-BIO-007, E2E-DETAIL-006, E2E-TAG-001, E2E-TAG-002,
  E2E-TAG-003, E2E-TRIAGE-001 v2, E2E-TRIAGE-002, E2E-TRIAGE-006, E2E-TRIAGE-007, E2E-TRIAGE-008, E2E-SHARED-003,
  E2E-ASSIGN-001 v2, E2E-ASSIGN-002, E2E-ASSIGN-003, E2E-CONV-001, E2E-CONV-002, E2E-CONV-004, E2E-SETTINGS-007,
  E2E-WEDA-004). task-532 a monté E2E-FOLDER-005 en v2. task-494 a aussi versionné deux scénarios d'autres EPIC : E2E-MAIL-006 v2 et E2E-RING-005 v2.

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | Contribution | État |
|---|---|---|
| task-453 | Ancrage des acquittements et du rattachement manuel à l'identité stable du document ; re-liaison ; modèle imposé aux tasks 454 à 463 | `archived` (PRs #364, #63, #123) |
| task-459 | Bandeau « Vous avez répondu à ce message le… » : trace `MailReplies`, résumé par lecteur, `\Answered`, bandeau et icône sur les deux clients | `archived` (PRs #369, #67, #125) |
| task-465 | Mesure de la charge et de l'usage — **annulée** le 2026-11-12 (décision humaine, reprise hors API par un cron job) | annulée (PRs #366, #64 fermées) |
| task-462 | Relance sans réponse — **annulée** le 2026-11-21 (décision humaine : développement non conservé) | annulée (PRs #378, #72, #132 fermées) |
| task-466 | Date de début du suivi par boîte : seul ce qui arrive après réclame un acquittement ; socle de « À traiter » (task-454) | `archived` (PRs #368, #66, #124) |
| task-486 | Saisie des tags : noms de plusieurs mots (40 caractères), liste des tags de la boîte à la frappe, créations concurrentes sans doublon ; première brique des vues par tag (task-456) | `archived` (PRs #371, #126) |
| task-456 | Tags système (Biologie, Patient, Professionnel de santé, Pour info) posés à l'arrivée et par rattrapage, vues par tag combinables en « Tous » / « Non lus », réglage par personne | `archived` (PRs #68, #372, #2, #127) |
| task-454 | Marquer un message traité : état partagé par la boîte (Message-ID), compteurs et filtre « À traiter », gestes naturels, bouton et balayage, « Annuler », traitement groupé sans jamais acquitter une biologie, tuile du tableau de bord | `archived` (PRs #69, #373, #128) |
| task-457 | « À traiter par » : attribuer un message à une personne active de la boîte (Message-ID), vue et compteur « Pour moi » sur tous les dossiers, avis ciblé sur la personne, attribution groupée, imputée à l'auteur réel | `archived` (PRs #70, #374, #129) |
| task-487 | Conversation en chat : fil en bulles, découpage sûr de la citation, état d'envoi par les accusés reçus (jamais des bulles), réponse en une ligne composée par le serveur et adressée à tous les participants, lecture tracée au nom de la personne réelle | `archived` (PRs #71, #375, #130) |
| task-492 | Puces « À traiter » et « Pour moi » à compteur, masquées à zéro sauf active, repli sur « Tous » ; entrée « Pour moi » retirée du menu de weda2 | `archived` (PRs #379, #133) |
| task-493 | « Traité » sur un message d'un fil traite aussi ses précédents à traiter (jamais un plus récent, ni un message attribué à un autre, ni une biologie à acquitter), « Annuler » de tout le fil, trace par message « avec le fil », « Traité » sur une sélection avec fil | `archived` (PRs #73, #380, #134) |
| task-494 | Liste en conversation plus sobre : un fil sur une ligne, indicateur discret du nombre de messages, plus de dépliage ; la ligne dit qu'un message du fil est non lu dans le dossier (`MailDto.HasUnreadInThread`), calculé par le serveur sur les deux chemins | `archived` (PRs #79, #391, #143) |
| task-504 | Page d'arrivée au choix de la personne : tableau de bord ou messagerie, par deux cartes illustrées dans les réglages des deux clients ; choix retenu par personne dans la boîte ouverte (`UserSettingsDto.LandingPage`), sans valeur par défaut côté serveur ; appliqué à l'entrée sur weda2 (autonome et dans Weda) et sur le mobile | `archived` (PRs #80, #392, #144) |
| task-524 | Actions de dossier, file de biologie et historique par message | `archived` (PRs #82, #400, #147, Azure 12395) |
| task-532 | Pastille du dossier juste après une action de dossier : invalidation du cache de l'arbre des dossiers, E2E-FOLDER-005 v2 ; corrige la nuit e2e du 2026-12-15 | `archived` (PRs #405, #151, Azure 12519) |
| task-488 | Réponse : ne citer que le message d'origine — texte propre, case « Inclure le message d'origine », retrait vers un destinataire nouveau, attente du texte en cours d'analyse et refus 503 ; E2E-QUOTE-001/002/003 | `archived` (PRs #84, #407, #17, #153, Azure 12529) |
| task-556 | Lecture de la copie reçue à l’ouverture du fil, bulle unique et compteur du dossier actualisé | `archived` (PRs #423, #162, Azure 12704) |
| task-591 | L'assistant IA ouvert depuis une sélection remplace la vue chat, et la vue chat ouverte ensuite ferme l'assistant (weda2) ; E2E-AI-003 | `archived` (PRs #433, Azure 12789) |
| task-601 | Mobile aligné sur weda2 : « Tout marquer comme traité » dit pourquoi, menu « ⋯ » des traitements de la liste ; E2E-TRIAGE-002 v2, E2E-FOLDER-009 | `archived` (PRs #441, #163, Azure 12857) |
| task-610 | Une ligne de l'auteur près d'une citation n'est plus masquée, ni dans la bulle ni dans la citation d'une réponse ; message entier au doute | `done` (PR #447) |
