# E027 — Anneau de traitement : voir les boucles ouvertes — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E027-anneau-de-traitement-voir-les-boucles-ou.md](E027-anneau-de-traitement-voir-les-boucles-ou.md)
> **Conception** : [`Docs/specs/anneau-de-traitement/`](../specs/anneau-de-traitement/specification.md) (spécification,
> maquettes variante D, revue de design — validées le 2026-11-27)
> **Dernière mise à jour** : 2026-12-01

---

## Historique détaillé des changelogs

### v0.6 — task-503 : tableau de bord, « en retard que personne n'a pris » ; biologie sans répétition (api-mail, client-mobile, weda2)

- **État** : `archived` — mergée le 2026-12-01 (squash api-mail `8ec25222`, client-mobile `5ec5247f`). 0 reprise ; revue anticipée APPROVED au passage 1
  (0 bloquant, 6 suggestions, 2 arbitrages au merge).
- **Origine** : décision du product owner du 2026-12-01. La tuile « Non affectées » de task-499 comptait un état
  normal et ne menait à aucun geste : elle est retirée, remplacée par une ligne d'exception.
- **PRs** : api-mail [#388](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/388), client-mobile
  [#142](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/142) — mergées, api-mail d'abord. client-angular en code-only sur `feature/nova-mss-weda-integration` (18 fichiers, liste TFS au task file).
  `dtos-mss` non touché : contrat inchangé, aucune publication NuGet.
- **api-mail** (`6bde80fc`) : `GET api/v1/dashboard/work-counters` ne rend `unassigned` que dans une boîte qui pratique
  l'attribution — `MailboxWorkCountersService.PractisesAssignmentAsync` : au moins 2 personnes actives (registre, lu
  d'abord), puis `IMailAssignmentRepository.AnyAssignedSinceAsync(maintenant − 30 jours)` (`AnyAsync(a => a.At >= since)`,
  `TimeProvider`, borne incluse, UTC ; constante `AssignmentPracticeDays = 30`). Une attribution close par un traitement
  compte, une attribution retirée n'a plus de ligne. Drapeau `dashboard_widget_unassigned` gardé (commentaires seuls).
  Aucune migration, aucun index, aucun code d'erreur.
- **client-mobile** (`3dfc2ff`) : `unassigned-tile/` supprimé ; `to-handle-tile` : entrée signal
  `showUnassignedOverdue = input(true)`, `unassignedOverdue`, `openUnassignedOverdue()`, bouton
  `dashboard-to-handle-overdue-unassigned` ; `home.page.html` lie l'entrée à
  `isWidgetVisible('dashboard_widget_unassigned')` ; `biology-ack-pending-tile` : `dashboard-biology-critical-overdue`
  retiré ; `_work-overdue.scss` : `text-align: start`.
- **weda2** : `unassigned-kpi-tile/` supprimé ; `to-handle-kpi-tile` : même entrée, même `data-testid`, navigation
  `toHandle=true&unassigned=1&overdue=1` ; `biology-ack-pending-kpi-tile` : « N critiques · N en retard », séparateur
  `aria-hidden`, `computed` `criticalOverdue` retiré. Les modèles gardent `unassigned` et `criticalOverdue` (toujours
  servis).
- **Tests et preuves** : api-mail, 10 mutations (M1 à M10) toutes rouges, compilation prouvée ; intégration
  `FolderOperationsEndToEndTests.AssignmentPractice` (boîtes 5031 à 5033 : délégataire qui s'attribue un message, trace
  `MailAssigned` à son nom, attribution de plus de 30 jours par avance de l'horloge du test, attribution retirée) et
  `.WorkCounters` (médecin seul durci, deux tests de task-499 adaptés). Mobile : 17 mutations de composant ; weda2 :
  18 mutations. Suites : api-mail 388 / 4 449 / 749 / 1 419 / 1 415 (+17 ignorés) ; mobile 2 183 ; mss-lib 2 415,
  weda2 2 684.
- **Mesure (règle 8)** : harnais de task-499, boîte de 12 000 messages, 400 attributions. Appel entier : 162-164 ms
  avant, 159-173 ms après ; l'écart est sous le bruit entre tirs (témoin alterné sans la lecture : 161-171 ms).
  `AnyAssignedSinceAsync` seule : 0,7 ms médiane ; pire cas à 12 400 lignes hors fenêtre : `Seq Scan`, 0,8 ms → pas
  d'index.
- **e2e** : E2E-DASH-002 **v2** (mobile, angular). Joué seul par `/develop` sur les deux bancs et vu rouge par
  mutation (ligne jamais affichée). Voies complètes : mobile 89, angular 112, 0 flaky, parité verte.
- **Sonar** : Quality Gate OK ; 0 issue sur le nouveau code ; new_coverage 96,1 → 96,2 % ; couverture projet 97,5 %.
- **Arbitrages au merge** : plus aucun parcours e2e ne clique « dont N en retard » (couvert par les tests de
  composant) ; deux bords de la fenêtre de 30 jours (attributions ouvertes anciennes, attribution d'un message
  supprimé).
- **Limites** : la référence Stitch de l'écran `home` n'a pas pris l'édition (à mettre à jour dans l'interface
  Stitch) ; la doc XML de `DashboardWorkCountersDto.Unassigned` (dtos-mss) décrit encore l'ancienne condition ;
  quelques commentaires et titres de specs hors diff citent encore la tuile ; le parcours e2e ne prouve pas l'absence
  de `unassigned` (le banc pratique déjà l'attribution), preuve portée par l'intégration.

### v0.5 — task-499 : tableau de bord, boucles en retard et non affectées (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG). 4 reprises : 2 sur la revue anticipée (passages 1-2), 2 après
  `/e2e` (passages 4-5) ; revue APPROVED au passage 5.
- **PRs** : dtos-mss [#77](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/77), api-mail
  [#386](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/386), client-mobile
  [#141](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/141) — label `awaiting-human-merge`, api-mail
  d'abord. client-angular en code-only sur `feature/nova-mss-weda-integration` (liste TFS au task file).
- **dtos-mss** (`d316a770`) : `DashboardWorkCountersDto` (`toHandle`, `forMe`, `biologyPending`, `unassigned` nul sous
  deux personnes actives — omis du JSON, `WhenWritingNull`), `WorkCounterDto`, `BiologyWorkCounterDto` →
  **HealthPlatform.Dtos.Mss 644.0.0** (CI run 644).
- **api-mail** (`9cceef3a`) : `GET api/v1/dashboard/work-counters` (`DashboardController`, verdict de l'opérateur,
  `[TraceExempt]`) ; `overdue` / `unassigned` sur `mail/folders/{f}/emails/to-handle/page`, `overdue` sur
  `mail/emails/for-me/page` et `biology-acks/pending-mail-uids/page`. `OverdueRule` (règle pure : référence, catégorie,
  coupures — jours calendaires Europe/Paris par `PractitionerDay`, critique en heures, `<=`) ; forme SQL dans
  `MailHandlingQueries` (`Overdue`, `IsOverdue`, `IsUnassigned`), `MailPredicates` ; `MailboxWorkCountersService`
  (registre injoignable → `unassigned` nul) ; `CountInboxWorkAsync` en une requête (`GroupBy(_ => 1)` + `Count(prédicat)`).
  Ancre Message-ID réécrite (`CASE … IN` au lieu de « égal OU égal sans chevrons ») : « À traiter » 109 → ~85 ms. Drapeau
  `dashboard_widget_unassigned` (FeatureFlags + FlagsmithSeeder). Aucune migration, aucun code d'erreur.
- **client-mobile** (`80e7d487`) : `DashboardWorkCountersService` (un appel partagé, `refresh$`), tuiles « À traiter »,
  « Pour moi », « Bio à acquitter », `mss-unassigned-tile` ; `InboxEntryIntent` + `overdue` / `unassigned`,
  `mss-work-filter-bar` ; puce bio `[overdue]`. Stitch `home` : édition lancée une fois, non matérialisée au contrôle.
- **weda2** : `DashboardWorkCountersStore` (SSE `handlingChanged$` / `assignmentChanged$` / `biologyAckChanged$`,
  `notification$`, `syncCompleted$`), `mss-unassigned-kpi-tile`, tuiles À traiter (légende en fenêtre) et Bio ;
  `overdue=1` / `unassigned=1` lus par `listenToQueryParams` ; bandeau de filtres de `mail-list` ;
  `MailEventsStreamService.enabled` en signal (`connect()` rouvre le flux, reprise 1 B2).
- **Tests et preuves** : 26 mutations api-mail au passage 1, puis R1-R6 ; jeu de cas **AGE-01 à AGE-12** versionné dans
  `specification.md` § 6.1 et joué par les trois dépôts (+ accord SQL / mémoire en intégration) ; intégration
  `FolderOperationsEndToEndTests.WorkCounters` (compteurs, listes page par page, délégataire, boîte à une personne,
  Message-ID nul, boîte sans boucle ouverte). Suites : api-mail 388 / 4 440 / 749 / 1 400 / 1 406 (Release, `/sonar`) ;
  mss-lib 2 410, weda2 2 684 ; mobile 2 176 / 2 179 (3 specs d'animation de task-497 rouges à l'identique sur develop,
  réglage « animations réduites » du poste).
- **Mesure (règle 6)** : boîte de 12 000 messages, appel 190-193 ms (p95 197-223) contre 140 ms pour « À traiter » +
  « Pour moi » de `develop` ; index candidat non partiel essayé : dégrade (288 ms) → pas d'index. **Arbitrage humain
  ouvert** au merge (et périmètre docs / messages de « Bio à acquitter »).
- **e2e** : E2E-DASH-002 v1 (mobile, angular). Run final vert — mobile 89, angular 109 + 3 flaky (E2E-SEARCH-001,
  E2E-WEDA-002, E2E-DASH-002), parité verte. Run précédent rouge sur E2E-DETAIL-004 : course du helper
  `openSidePanelSection` (bisection : pas le code de la task), corrigée ; DETAIL-004 prouve désormais sans helper que la
  puce ouvre la section (mutation).
- **Sonar** : phase 1 verte sur le code de la task (CA1822, CA1866 corrigés ; couverture des lignes ajoutées 97,4 %) ; QG
  projet ERROR hors task (période de nouveau code depuis le 2026-04-17) ; KPIs : new_coverage 97,7 → 97,5 %, smells
  95 → 97 (hors fichiers de la task).
- **Prévention** : `conventions/angular.md` (`chainage-optionnel-qui-ment` variante « champ omis », `animation-depend-du-poste`) ;
  `conventions/csharp.md` (CA1822, CA1866) ; `conventions/e2e.md` (`deux-depots-un-seul-vu`,
  `panneau-qui-s-ouvre-de-lui-meme`, registre des flaky : E2E-DASH-002 instable dès sa création → task de stabilisation).
- **Limites** : fuseau (serveur Paris, postes heure locale) ; `toHandleUids` mobile partiel au-delà de 20 pages ;
  `analyse(uids)` mobile doublonne `synchronize()`.

### v0.4 — task-501 : « Vue email » et copies d'un message, « Traité » ferme la ligne (api-mail, client-mobile, weda2)

- **État** : `archived` — mergée (api-mail `a8f249c0`, mobile `2ddc16a7`). 1 reprise, sur la revue anticipée (B1 à B3).
- **Origine** : bug de recette du 2026-11-29 (weda2). « Vue email » ouvrait la dernière bulle du fil (copie d'Envoyés
  retenue par `ConversationService`), « Traité » visait cette copie, et l'écran comme le temps réel ne corrigeaient que
  la copie visée. Décision humaine du 2026-11-29 : « Vue email » ouvre la ligne.
- **PRs** : api-mail [#385](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/385), client-mobile
  [#140](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/140) — label `awaiting-human-merge`, la
  mobile après api-mail. client-angular en code-only, commité par l'humain sur `feature/nova-mss-weda-integration`
  (« Task 501 » `9107e88f` et `3c8093c3`). Aucun changement de contrat ; `contract_impact.py check` : aucun impact.
- **api-mail** (`c15a45bf`) : `MailHandlingService.HandleAsync` lit les autres copies des Message-ID écrits
  (`IMailHandlingRepository.GetKeysByMessageIdsAsync`, clés seules, génération courante), les marque lues (hors geste
  Ranger) et publie `MailHandlingChanged` pour elles ; `MarkToHandleAsync` et `UndoHandledAsync` publient aussi toutes
  les copies. La réponse du geste et « Annuler » ne portent que les messages désignés ; une seule trace
  `MailMarkedHandled`. `MailEnrichmentNotifier.NotifyMailHandlingChangedAsync` ne journalise plus le dossier.
- **weda2** : `toEmailView()` ouvre `openedConversation()` d'abord ; `MailStateService.copiesOf` (liste, recherche,
  message ouvert, Message-ID nu) et `applyHandling(…, messageId)` qui rend les copies corrigées ;
  `MailHandlingService.apply` retire chaque copie d'une liste « À traiter » / « Pour moi ».
- **client-mobile** (`ea7e31a4`) : `openEmailView()` ouvre la copie listée du Message-ID de la route, puis sa bulle,
  puis le dernier message ; `MailStateService.copiesOf` et `applyHandling(…, messageId)`. Une copie d'Envoyés ne
  propose pas « Traité » sur mobile : le premier temps du scénario est propre au web (arbitrage S2 porté dans les PRs).
- **Tests** : intégration `FolderOperationsEndToEndTests.HandlingTheSentCopy_NotifiesTheInboxCopyToo_TracesTheDelegate_AndPuttingBackReopensBoth`
  (délégataire, copie INBOX notifiée, lue et traitée, trace unique, autre Message-ID intact — rouge sur le code d'avant,
  deux fois) ; `MailEnrichmentNotifierLogTests` (rouge) ; unitaires weda2 (6 + 1, dont la recherche prouvée par
  mutation) et mobile (7). Suites : api-mail 7 932 verts (16 ignorés), mss-lib 2 332, mobile 2 104.
- **e2e** : E2E-RING-006 v1 (mobile, angular), outil `message --create … --also-in <dossier>`. Rouge sur le code d'avant
  (weda2 : ligne restée ouverte ; mobile : « Vue email » ouvrait `Sent/3`), vert après ; voies complètes vertes (mobile
  88, angular 110 + 1 flaky E2E-SEARCH-004, 5ᵉ occurrence), parité verte.
- **Sonar** : Quality Gate OK, new_coverage 96,1 %, 0 issue, KPIs projet inchangés (couverture 97,5 %, A/A/A).
- **Prévention** : `conventions/e2e.md` (trou du filet : messages à copie unique), `conventions/angular.md`
  (« copies-d-un-message »), `conventions/csharp.md` (« chemin-dans-les-journaux », occurrence 3). `maquettes.html`
  remise en phase avec le livré (variante D, cernes et envois écartés).
- **Limites connues (suggestions de revue)** : le dossier figure encore dans les journaux de `SseMailEventBroker` et
  de `FlagPropagationService` ; pas d'index sur `Mails.MessageId` (à mesurer au banc) ; le geste Ranger publie ses
  copies sans les marquer lues alors que les clients posent `isRead`. Défauts antérieurs à la task.

### v0.3 — task-498 : ancienneté, seuils de la boîte, préférences et légende (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `archived` — mergée (PRs #76, #384, #139). 2 reprises (1 sur revue anticipée, 1 sur `/e2e` rouge).
- **PRs** : dtos-mss [#76](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/76), api-mail
  [#384](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/384), client-mobile
  [#139](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/139) — label `awaiting-human-merge`.
  client-angular en code-only : 31 fichiers modifiés et 16 créés, non commités sur `feature/nova-mss-weda-integration`
  (base `3f6e9119`, liste dans le task file). Ordre de merge : dtos-mss et api-mail, puis client-mobile ; weda2 avec eux.
- **Contrat** : `HealthPlatform.Dtos.Mss` 641.0.0 (`MailboxAgingThresholdsDto`, `AgingThresholdsDto`,
  `UserSettingsDto.RingDisplay`, `AuditActionType.MailboxAgingThresholdsChanged` = 77), api-mail bumpé.
  `contract_impact.py check` : api-mcp et client-mobile aucun impact ; client-angular IMPACT (`AuditActionType` décodé
  par rang) adapté dans `audit.model.ts`.
- **api-mail** (`459e5769`) : `GET|PUT api/v1/account/mailboxes/current/aging-thresholds`
  (`MailboxAgingThresholdsController`, sans `[MailboxNotRequired]` : verdict opérateur exigé) ;
  `MailboxAgingThresholdsService` + `MailboxAgingThresholdsRule` (entiers, 1-720 h / 1-365 j, strictement croissants,
  catégorie absente refusée — 400 `MAILBOX_AGING_THRESHOLDS_INVALID` avec `field`) ; table d'une ligne
  `MailboxAgingThresholds` (migration FluentMigrator 20261127120000, ajout seul, descente qui retire la table) ;
  écriture `INSERT … ON CONFLICT DO NOTHING` + `FOR UPDATE` (premières écritures simultanées sans 500, anciennes valeurs
  justes dans la trace) ; acte tracé avec auteur réel, rôle, anciennes et nouvelles valeurs ; `docs/codes-erreur.md`
  régénéré. Catalogue : `E2E-RING-004` v1, `E2E-SETTINGS-006` v1 (`mobile: requis`, `angular: requis`).
- **weda2** : `core/utils/mail-aging.util.ts` (référence, catégorie, niveau, compteur, phrase, validation locale, refus
  serveur), `core/utils/server-date.util.ts` (lecture en UTC d'une date servie sans fuseau), horloge injectée
  `MSS_CLOCK`, `RingSettingsService` (seuils de boîte, remis à zéro au changement de boîte), sections « Anneau de
  traitement » et seuils dans « Boîte aux lettres » des Paramètres, légende dessinée par `MailRingComponent`.
- **client-mobile** (`1745cea`) : `core/utils/treatment-ring-aging.util.ts`, `core/utils/server-date.util.ts`,
  `mailbox-aging-thresholds.service.ts` (`ensureLoaded`, dernière valeur gardée sur échec), page
  `treatment-ring-legend` (gardes `authGuard` / `mailboxGuard`), seuils dans « Suivi ».
- **Revue** : passage 1 CHANGES REQUESTED (B1 à B6, S-A1 à S-A3, S-W1 à S-W5, S-M1 à S-M4, S-L1) ; passage 2 APPROVED ;
  `/e2e` rouge sur la voie mobile (E2E-RING-004 : `ArrivalDate` servie sans `Z`, lue en heure locale par les clients et
  le helper e2e ; « J+N » d'un jour de trop entre minuit local et minuit UTC, « H+N » d'une heure de trop) → reprise 2
  (B-E1) ; passage 3 APPROVED. Arbitrage ouvert : A1 (préférence « Affectation » en icône classique — recommandation :
  non).
- **Preuves** : api-mail 11 comportements prouvés par tests d'intégration (mutations M1-M19, R2-R5) ; weda2 mutations
  R1-R12 et 4 tests B-E1 vus rouges ; mobile rouges consignés et 4 tests B-E1 vus rouges. Validation : api-mail domain
  388, application 4 397, infrastructure 749, api 1 398, intégration 1 395 ; mobile 2 098 ; weda2 mss-lib 2 330 + weda2
  2 684 ; `/e2e` vert (mobile 87, angular 110, parité verte).
- **Sonar** : Quality Gate OK, new coverage 96,1 %, 0 bug / vulnérabilité / hotspot ; 1 S3925 faux positif.
- **Consignes** : `catalogue-erreur-document-regenere` (`conventions/csharp.md`), horloge injectée figée dans les specs
  (`conventions/angular.md`, récidive B5), `date-serveur-sans-fuseau` (`conventions/angular.md`, nouvelle).
- **Signalé hors task** : l'affichage des heures de `sentDate` (et « Traité le … à HH:MM » de weda2) peut porter le
  même décalage qu'une date lue sans fuseau — à vérifier à l'écran, task à part.

### v0.2 — task-500 : une ligne de liste allégée (api-mail, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG). 1 reprise.
- **PRs** : api-mail [#383](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/383) (catalogue e2e
  seul), client-mobile [#137](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/137) — label
  `awaiting-human-merge`. client-angular en code-only : 16 fichiers non commités sur `feature/nova-mss-weda-integration`
  (liste dans le task file). Ordre de merge : api-mail, puis client-mobile ; weda2 avec eux.
- **Contrat** : aucun changement ; `contract_impact.py check` : aucun impact pour les trois consommateurs.
- **api-mail** (`c8aa3845`) : catalogue — `E2E-RING-003` v2 (« Non affecté » lu dans l'état en clair de l'anneau),
  `E2E-RING-005` v1 (pastille du compteur de conversation, icône « répondu » au bord de l'anneau). /sonar : skip mesuré
  (aucun fichier analysé).
- **weda2** : `MailRingComponent` porte les pastilles (`threadCount`, `replyText`, `hint` pour l'identifiant ; boîtes
  `BADGES_AT_32`, compteur borné à la gouttière de la ligne, « 99+ » en 9 px) ; `MailHeaderComponent` allégé (règles 1 à
  11, `rowBiology`, espaceur de ligne 1) ; `MailStateService.listedFolderType` (dossier listé, vues mêlées) ;
  `MailRingChips.unassigned` retiré. Revue : B1 (mode sélection : la ligne reprend ce que l'anneau porterait), S1
  (« 99+ » dans la gouttière).
- **client-mobile** (`9d17da7`, `205c8eb`) : `.mail-ring-wrap` (bouton compteur 32×32, `aria-expanded`, `pointerdown`
  stoppé ; pastille réponse) ; biologie 2 + « +N », sens de la valeur sur la flèche, « Document médical » en icône ;
  `TreatmentRing.unassigned` retiré.
- **Preuves** : weda2 36 mutations, mobile ~20 mutations, chacune rouge ; e2e RING-003 et RING-005 vus rouges par
  mutation sur les deux clients (recompilation prouvée). Validation : mobile 1 977, weda2 2 212 + 2 683, api-mail 8 284 ;
  /e2e vert (mobile 85, angular 107 + 1 flaky SEARCH-004, 4ᵉ occurrence au registre).
- **Consignes** : `mesure-composant-ionic-apres-hydratation` (`conventions/angular.md`).

### v0.1 — task-497 : l'anneau dans la liste et le détail (api-mail, dtos-mss, client-mobile, weda2)

- **État** : `done` — PRs en attente du merge humain (HAG). 3 reprises (1 sur revue, 1 sur décision humaine au HAG,
  1 sur la revue de cette décision).
- **PRs** : dtos-mss [#75](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/75), api-mail
  [#382](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/382), client-mobile
  [#136](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/136) — label `awaiting-human-merge`.
  client-angular : commité par l'humain sur TFS, `feature/nova-mss-weda-integration` `2b991559` (56 fichiers). Ordre de
  merge : dtos-mss, api-mail, client-mobile ; weda2 avec eux.
- **Reprise 2 — décision humaine au HAG (2026-11-27)** : sur weda2, le bloc de l'anneau quitte `.mail-detail-reading`
  pour la section `ring` (« Traitement », icône `check-circle`) de `MailSidePanelComponent`, en premier ; présence par
  `hasRingSection` (= unités du bloc), pastille du rail, puce « Acquittement à traiter » rétablie, `requestedSidePanel`
  rétabli pour l'avis task-454 ; anneau du détail 72 → 56 px (panneau de 320 px). Catalogue (`3ad2b65b`) : textes de
  BIO-001 v3, BIO-003 v2, BIO-007 v2, DETAIL-004 v2 corrigés pour weda2, sans montée de version. Consigne
  `bloc-en-tete-de-lecture` (`conventions/angular.md`).
- **Reprise 3** (passage 4, B5) : l'avis consommait sa demande dans le tour du changement de message, puis le
  `resetKey` du panneau le repliait en lecture étroite. `RequestedSidePanel` porte désormais sa clé de message et n'est
  consommé qu'une fois ce message affiché et son contenu servi ; pastille du rail lue sur la ligne avant le chargement
  (S7). Consigne `demande-d-ouverture-liee-a-son-objet`. Passage 5 APPROVED ; suggestions N4 (demande en suspens), N5
  (ordre d'effets), N6 (`openSidePanelSection`).
- **Après les reprises** : /sonar et /lint-mobile en skip mesuré (aucun code concerné changé), /lint-angular 0 erreur,
  /e2e vert (mobile 84, angular 107), validation finale : api-mail 8 284 tests, mss-lib 2 167, weda2 2 683.
- **Contrat** : `HealthPlatform.Dtos.Mss` 635.0.0 → **638.0.0** (`6f00908`) — `MailDto.PendingBiologyAckStage` /
  `PendingBiologyAckLastAction`, `MailMedicalDocumentDto.BiologyAckHistory`, `MailBiologyAckProgressDto`,
  `UserSettingsDto.ListMarker` ; bump `api-mail` seul (avec ses `packages.lock.json`). `contract_impact.py check` :
  api-mcp, client-mobile, client-angular — aucun impact (un premier passage sortait en 2 : modèle mobile nommé
  `MailBiologyAckSummaryDto`, renommé `MailBiologyAckProgressDto`).
- **api-mail** (`bbb6d978`) :
  - règle pure `Domain/Rules/BiologyAckProgressRule.cs` : étape d'un compte rendu (aucune action → Reçu ; Pris
    connaissance ; rappel / convocation / adressage → Suite donnée ; Résolu ou antérieur au suivi → rien) ; le message
    suit le compte rendu le moins avancé, puis la dernière action la plus récente ;
  - appliquée dans `MailRepository.ApplyEnrichmentToMail`, dans la lecture groupée existante
    (`EnrichManyWithBiologyAcksAsync`) : **32 commandes SQL avant et après** sur la page de liste ;
  - historique des acquittements servi par `GET …/emails/content/{uid}` seulement, `null` sur les pages de liste et la
    vue par tag ;
  - évènement `MailBiologyAckChanged` après **tout** acquittement, intermédiaire compris, recalculé de la base,
    best-effort (une panne du relais ne fait pas échouer l'acquittement), aussi au rejeu de la file hors ligne ; sans
    auteur ni donnée de santé ;
  - aucune colonne « état d'anneau », aucune migration.
- **client-mobile** (`888f7cc`, `9ec2ddb`, `6f0e8f7`, reprise `06fb9b5`) : `treatment-ring.util.ts` (règle pure),
  `mss-treatment-ring` (SVG), `mss-treatment-ring-steps` (bloc du détail) ; ligne : anneau à la place de l'initiale,
  pastille d'initiales retirée, pastilles « Non affecté » / « Attente patient » / « Attente confrère », ⚠ atténué ;
  détail : boutons d'acquittement sous l'anneau, retirés de l'onglet Biologie ; réglage dans « Organisation » ;
  évènement en direct appliqué à la ligne et au détail ouvert.
- **weda2** (code-only) : `core/utils/mail-ring.util.ts`, `mail-ring-steps.util.ts`, `mail-ring-row.util.ts`,
  `ui/mail-ring/` (`mss-mail-ring`), `features/mail/components/mail-ring-panel/`,
  `features/mail/services/mail-biology-ack-live.service.ts` ; section d'acquittement retirée de
  `mail-side-panel` ; `biology-ack-panel` compacté (correctif DETAIL-004, voir E2E) ; réglage dans `mss-settings`.
- **Contraste** (spec du composant mobile) : étapes restantes `--app-outline` 4,49 à 3,67:1 ; anomalie `--app-flag`
  ≥ 4,84:1. weda2 : couleurs littérales dans `mail-ring.component.scss` (arbitrage A2).
- **Passe qualité `/simplify`** : client-mobile `9ec2ddb` (type de dossier mis en cache par chemin, tableau mort,
  gardes redondantes) ; weda2 3 fichiers (contexte de l'anneau calculé une fois par ligne) ; api-mail sans changement ;
  dtos-mss ignoré (porteur de contrat).
- **Revue** : anticipée passage 1 — backend APPROVED, clients CHANGES REQUESTED : B1 (mobile, `isHandled` testé avant
  `isToHandle` → anneau fermé sur un message à traiter), B2 (mobile et web, le patch en direct laissait la ligne
  « traitée » après une action postérieure à « Résolu »), B3 (mobile, la page renvoyait au détail sa copie périmée du
  message), B4 (web, parcours de l'arbre des dossiers et vue neuve à chaque rendu de chaque ligne), S1 (web, 4 segments
  avec les étapes du courrier), S2 (mobile, « Antérieur au suivi » déduit des compteurs au lieu de `isTracked`), S3
  (mobile, sous-dossier d'Envoyés avec anneau), S6 (mobile, « Masquer » cachait les boutons d'acquittement) ; reprise
  1 ; passage 2 APPROVED ; validation finale sans diff depuis l'approbation.
- **Arbitrages humains ouverts** (recopiés en PR) : A1 « reste : … » dans tous les libellés accessibles (exemple 2 de
  la règle 8) ; A2 couleurs littérales du SCSS weda2 contre les jetons `--ds-*` ; A3 compte rendu résolu : anneau
  fermé sur mobile, étapes seules sur web, coche animée sur mobile seulement.
- **Tests** :
  - unitaires api-mail `BiologyAckProgressRuleTests` (20 : les 9 cas de la DoD, départage, gravité ; 9 mutations
    rouges) ;
  - intégration (règle 1b) : `TheListRow_SaysTheAcknowledgementStage…` ×3 (dossier, tag, hors ligne — code d'avant :
    `Expected (1, Received, null) Actual (1, null, null)`), `TheListRow_CarriesTheStageAsAnInteger…` (sans anomalie →
    400), `TwoReportsInOneMessage…`, `AnAcknowledgementOnAMessageOfAPastFolderGeneration…`,
    `TheListPage_ServesTheStage_WithoutOneMoreSqlCommand` (32 = 32, rouge si l'historique est lu sur les listes),
    `ReadingOneMessage_ServesTheAcknowledgementHistory…` (4 mutations), `TheDelegateAcknowledges_…` (règle 14 :
    titulaire relit l'étape, trace au nom du délégataire, évènement livré — 3 mutations), `TheListMarker_…`,
    `BiologyAckServiceLiveProgressTests` (6 mutations) ;
  - mobile : 120 mutations unitaires, 118 rouges sur l'assertion visée, 2 sans effet observable (U15, C13) ; reprise :
    mutations B1 à S6 ;
  - weda2 : 83 mutations unitaires, toutes rouges ; reprise : 11 mutations B4 (1 équivalente survit), 6 B2, 3 S1 ;
  - suites : api-mail domain 388, infrastructure 749, application 4 373, api 1 388, intégration 1 386 (+16 ignorés),
    0 échec, build 0 avertissement ; mobile **1 933 / 1 933** ; `nx test mss-lib` **2 160 / 2 160**, `nx test weda2`
    **2 683 / 2 683**, `nx build weda2` OK.
- **Sonar** (api-mail `bbb6d978`) : QG OK, new coverage 95,9 → **96,1 %** (lignes 98,3 %, branches 90,6 %), 0 bug /
  vulnérabilité / hotspot / smell, couverture projet 97,6 %, duplication 0,3 %, A/A/A ; aucun commit. Conditions non
  couvertes : 2 dans `BiologyAckProgressRule.Leader.Leads`, 1 dans `MailRepository.ToBiologyAckDto`.
- **Lint** : weda2 0 erreur (41 warnings préexistants, aucun sur une ligne ajoutée), aucun fichier modifié ; mobile
  « All files pass linting ».
- **E2E** :
  - catalogue : ajoutés v1 **E2E-RING-001**, **E2E-RING-002**, **E2E-RING-003**, **E2E-SETTINGS-005** ; montés
    E2E-ASSIGN-001 2 → 3, E2E-BIO-001 2 → 3, E2E-BIO-003 1 → 2, E2E-BIO-007 1 → 2, E2E-DETAIL-004 1 → 2 (angular) ;
    E2E-BIO-004 adapté sans changer de version ;
  - preuves par mutation : mobile M1 à M7b ; weda2 8 mutations (recompilation prouvée par un marqueur dans le bundle
    servi) ;
  - DETAIL-004 rouge sur un vrai défaut weda2 : à 1366×768 le bloc de l'anneau défilait en interne et coupait
    « Marquer comme résolu » ; `biology-ack-panel` compacté, plafond du bloc à 75 %, 265 px sans défilement interne ;
    DETAIL-004 v2 affirme le bouton dans la vue (`toBeInViewport({ ratio: 1 })`) ;
  - `/e2e` : mobile **84 verts**, angular **107 verts**, 0 flaky, 0 rouge, quarantaine E2E-COMPOSE-002 (angular),
    parité verte, porte code 0.
- **Prévention** : `conventions/angular.md`, entrées `drapeaux-serveur-combinables` et
  `page-hote-ne-renvoie-pas-sa-copie`.
- **Ouvert** :
  - DoD « références Stitch `mail-list` et `mail-detail` mises à jour » non faite (écrans d'avant l'anneau ; laissée à
    l'humain) ;
  - mobile : l'anneau remplace aussi l'avatar vert des messages de patient (le tag « Patient » reste) ; après un
    acquittement, la ligne est relue du serveur en plus de l'évènement ;
  - hors ligne, le contenu d'un message ne porte pas ses documents : pas d'historique d'acquittement hors ligne
    (antérieur à la task) ;
  - suggestions de revue N1 (mobile, `mail-detail.page.ts` renvoie encore sa copie sur `mailUpdated$` /
    `emailsEnriched$`, défaut antérieur), N2 (web, `refreshRing` peut écraser `isRead` / `assignment` par une réponse
    périmée et pose `handling` hors `MailHandlingService.apply`), N3 (web pose `isToHandle`, mobile s'en remet à la
    règle) ; backend : collecte unique ligne / évènement, test de composition du relais, `ThenBy(Id)` sur
    l'historique ; pas de parcours e2e en direct à deux personnes avec une action après « Résolu » (aurait attrapé
    B2) ;
  - taille : PR mobile ≈ 52 fichiers, au-delà du repère d'environ 30.
- **Cycle** : 1 h 18 min (dont `/e2e` 30 min, `/develop` 22 min 31 s, `/sonar` 15 min 44 s).

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle | Task |
|---|---|---|
| `api-mail/src/Domain/Rules/BiologyAckProgressRule.cs` | étape d'acquittement d'un compte rendu et d'un message | task-497 |
| `api-mail` `MailRepository.ApplyEnrichmentToMail`, `EnrichManyWithBiologyAcksAsync` | étape servie sur la ligne, sans requête de plus | task-497 |
| `api-mail` `MailRepository.ToBiologyAckDto`, `GET …/emails/content/{uid}` | historique des acquittements du détail | task-497 |
| `api-mail` évènement `MailBiologyAckChanged` (`BiologyAckService`) | mise à jour en direct après tout acquittement | task-497 |
| `dtos-mss` `MailDto.PendingBiologyAckStage` / `PendingBiologyAckLastAction`, `MailMedicalDocumentDto.BiologyAckHistory`, `MailBiologyAckProgressDto`, `UserSettingsDto.ListMarker` | contrat de l'anneau (638.0.0) | task-497 |
| client-mobile `core/utils/treatment-ring.util.ts`, `mss-treatment-ring`, `mss-treatment-ring-steps` | règle, anneau, bloc du détail mobile | task-497 |
| weda2 `libs/mss/src/core/utils/mail-ring.util.ts`, `mail-ring-steps.util.ts`, `mail-ring-row.util.ts` | règle, étapes, mémoire de ligne web | task-497 |
| weda2 `libs/mss/src/ui/mail-ring/`, `features/mail/components/mail-ring-panel/` | anneau et bloc du détail web | task-497 |
| weda2 `features/mail/services/mail-biology-ack-live.service.ts`, `MailStateService.ringFolderTypes` | direct et type de dossier mis en cache | task-497 |
| `Api/Mail/e2e/scenarios.yml` E2E-RING-001/002/003, E2E-SETTINGS-005 | parcours de l'anneau | task-497 |
| `api-mail` `MailboxAgingThresholdsController`, `MailboxAgingThresholdsService`, `MailboxAgingThresholdsRule`, `MailboxAgingThresholdsRepository`, migration `20261127120000_AddMailboxAgingThresholds` | seuils d'ancienneté de la boîte, validation, écriture tracée | task-498 |
| `dtos-mss` `MailboxAgingThresholdsDto`, `AgingThresholdsDto`, `UserSettingsDto.RingDisplay`, `AuditActionType.MailboxAgingThresholdsChanged` | contrat de l'ancienneté et des préférences (641.0.0) | task-498 |
| client-mobile `core/utils/treatment-ring-aging.util.ts`, `core/utils/server-date.util.ts`, `mailbox-aging-thresholds.service.ts`, page `treatment-ring-legend` | ancienneté, lecture des dates serveur, seuils, légende mobile | task-498 |
| weda2 `libs/mss/src/core/utils/mail-aging.util.ts`, `core/utils/server-date.util.ts`, `RingSettingsService`, section « Anneau de traitement » des Paramètres | ancienneté, lecture des dates serveur, seuils, légende web | task-498 |
| `Api/Mail/e2e/scenarios.yml` E2E-RING-004, E2E-SETTINGS-006 | parcours de l'ancienneté et de la légende | task-498 |
| `api-mail` `MailHandlingService.OtherCopiesAsync` / `HandleAsync`, `IMailHandlingRepository.GetKeysByMessageIdsAsync` | publication et lecture de toutes les copies d'un message | task-501 |
| client-mobile `MailStateService.copiesOf`, `ConversationChatPage.openEmailView` ; weda2 `MailStateService.copiesOf`, `MailConversationComponent.toEmailView` | copies affichées, « Vue email » ouvre la ligne | task-501 |
| `Api/Mail/e2e/scenarios.yml` E2E-RING-006, outil e2e `--also-in` | parcours d'un message en deux copies | task-501 |
| `api-mail` `DashboardController`, `OverdueRule`, `MailboxWorkCountersService`, `MailHandlingQueries.Overdue` / `IsUnassigned`, `MailPredicates`, `OverdueFilter` | compteurs du tableau de bord, règle « en retard », listes filtrées | task-499 |
| `dtos-mss` `DashboardWorkCountersDto`, `WorkCounterDto`, `BiologyWorkCounterDto` | contrat des compteurs (644.0.0) | task-499 |
| client-mobile `DashboardWorkCountersService`, `mss-unassigned-tile`, `mss-work-filter-bar` ; weda2 `DashboardWorkCountersStore`, `mss-unassigned-kpi-tile`, bandeau de filtres de `mail-list` | tuiles et listes filtrées | task-499 |
| `Api/Mail/e2e/scenarios.yml` E2E-DASH-002 | parcours du tableau de bord en boîte partagée | task-499 |
| `api-mail` `MailboxWorkCountersService.PractisesAssignmentAsync`, `IMailAssignmentRepository.AnyAssignedSinceAsync` | la boîte pratique-t-elle l'attribution (2 personnes actives, attribution de moins de 30 jours) | task-503 |
| client-mobile `to-handle-tile` (`showUnassignedOverdue`, `dashboard-to-handle-overdue-unassigned`) ; weda2 `to-handle-kpi-tile` (mêmes noms) | ligne « dont N en retard que personne n'a pris » ; `mss-unassigned-tile` et `mss-unassigned-kpi-tile` supprimés | task-503 |
| client-mobile `biology-ack-pending-tile` ; weda2 `biology-ack-pending-kpi-tile` | chaque nombre une seule fois, `dashboard-biology-critical-overdue` supprimé | task-503 |
| `Api/Mail/e2e/scenarios.yml` E2E-DASH-002 v2 | parcours du retard que personne n'a pris | task-503 |

---

## Annexe B — Inventaire fonctionnel daté (2026-12-01)

- Tasks de l'EPIC : 6, toutes `archived` (497, 498, 499, 500, 501, 503).
- Scénarios e2e de l'EPIC au catalogue : 4 ajoutés (E2E-RING-001, E2E-RING-002, E2E-RING-003, E2E-SETTINGS-005) ;
  5 montés de version (E2E-ASSIGN-001 v3, E2E-BIO-001 v3, E2E-BIO-003 v2, E2E-BIO-007 v2, E2E-DETAIL-004 v2).
- Ajoutés ensuite : E2E-RING-005 v1 et E2E-RING-003 v2 (task-500), E2E-RING-004 v1 et E2E-SETTINGS-006 v1 (task-498),
  E2E-RING-006 v1 (task-501).
- Ajouté par task-499 : E2E-DASH-002 v1.
- Monté de version par task-503 : E2E-DASH-002 v2.

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | Contribution | État |
|---|---|---|
| task-497 | L'anneau dans la liste et le détail : étape d'acquittement servie sur la ligne sans requête de plus, historique daté dans le détail, évènement en direct pour tout acquittement, anneau et bloc du détail sur les deux clients, initiales dans l'anneau, « Non affecté » / « Attente patient » / « Attente confrère », boutons d'acquittement sous l'anneau (section « Traitement » du panneau latéral sur weda2), préférence anneau / icône classique | `archived` — mergée le 2026-11-27 (PRs #75, #382, #136) |
| task-498 | Ancienneté : seuils par catégorie réglés au niveau de la boîte (changement tracé), compteur J+N / H+N calculé sur le poste, préférences d'affichage, contraste renforcé, légende ; dates servies sans fuseau lues en UTC | `archived` — mergée (PRs #76, #384, #139) |
| task-499 | Tableau de bord : « dont N en retard » sur les tuiles existantes, tuile « Non affectées », listes filtrées servies par le serveur, règle « en retard » serveur alignée sur les postes (jeu AGE partagé), mesure sur 12 000 messages | `archived` — mergée (PRs #77, #386, #141) |
| task-500 | Ligne de liste allégée : « Non affecté » et identifiant hors de la ligne (survol de l'anneau), compteur de conversation en pastille grise sur l'anneau, icône « répondu » au bord de l'anneau, 2 valeurs de biologie au plus, une seule date, moins de puces redondantes (weda2 et mobile) | `archived` — mergée le 2026-11-27 (PRs #383, #137 ; recette #138) |
| task-501 | Correctif : « Vue email » ouvre la ligne de la conversation ; un geste de traitement vaut pour toutes les copies d'un message (Boîte de réception et Envoyés) — lecture, publication en direct et écran ; dossier hors du journal | `archived` — mergée (PRs #385, #140) |
| task-503 | Tableau de bord : tuile « Non affectées » retirée, ligne « dont N en retard que personne n'a pris » sous « À traiter », servie seulement dans une boîte qui pratique l'attribution (2 personnes actives, attribution de moins de 30 jours) ; tuile de biologie : chaque nombre une seule fois | `archived` — mergée le 2026-12-01 (PRs #388, #142) |
