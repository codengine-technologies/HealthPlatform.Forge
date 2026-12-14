# E025 — Audit 2026-11 : sécurité et fiabilité — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E025-audit-2026-11-securite-et-fiabilite.md](E025-audit-2026-11-securite-et-fiabilite.md)
> **Dernière mise à jour** : 2026-12-14

---

## Historique détaillé des changelogs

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


### v0.2 — task-467 : biologie, l'anomalie du laboratoire n'est jamais perdue (api-mail, client-angular, client-mobile)

- **État** : `done`. PR ouvertes le 2026-12-14, en attente du merge humain (HAG). Couloir `forge-1`. Deux reprises :
  - passage 1 de la revue anticipée : CHANGES REQUESTED (B1, S1 à S4) ;
  - passage 2 : CHANGES REQUESTED (N1, N2, S5) ;
  - passage 3 : APPROVED (api-mail `8b520bd4`, client-angular `4ab8e315`, client-mobile `e80b1406`) ;
  - validation finale : APPROVED sur le diff `/sonar` (`ded483ab`) et `/lint-angular` (`61c64503`).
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
| task-467 | done (PR api-mail #401, mobile #148, angular !12452) | api-mail, client-angular, client-mobile | Biologie : l'anomalie du laboratoire n'est jamais perdue — règle unique HL7 0078, documents actifs seulement, panne visible |
| task-468 | wip | api-mail, client-angular, client-mobile | HPRIM et INS : chaque document au bon patient |
| task-469 | wip | api-mail, client-mobile, client-angular | Rédaction sans script : citations, brouillons, modèles, signatures |
| task-470 | todo | api-mail, client-angular, client-mobile | Pièces jointes et contenus distants |
| task-471 | todo | api-mail | Accès à l'API : jeton, diagnostics, flux temps réel, journaux |
| task-472 | todo | api-mail | Règle 14 : chaque personne son accès, chaque acte sa trace exacte |
| task-473 | archived (PR #394 mergée) | api-mail | Envoi et synchronisation : jamais deux fois, jamais perdu |
| task-474 | todo | api-mail | Entrées bornées, erreurs propres, assistant IA borné |
| task-475 | todo | client-angular, api-mail | Angular : rédaction fiable et session de boîte étanche |
| task-476 | todo | client-mobile, api-mail | Mobile : une liste montre ce qui existe, une panne se voit |
| task-530 | todo | api-mail, client-blazor, dtos-mss | Supprimer les routes de diagnostic IA et la page de gestion Blazor |
| task-477 | abandonnée (2026-12-13) | client-mobile, client-angular, api-mail | Mobile : session, stockage et écran protégés |
