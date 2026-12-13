# E025 — Audit 2026-11 : sécurité et fiabilité — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E025-audit-2026-11-securite-et-fiabilite.md](E025-audit-2026-11-securite-et-fiabilite.md)
> **Dernière mise à jour** : 2026-12-11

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
| task-467 | todo | api-mail, client-angular, client-mobile | Biologie : l'anomalie du laboratoire n'est jamais perdue |
| task-468 | todo | api-mail, client-angular, client-mobile | HPRIM et INS : chaque document au bon patient |
| task-469 | todo | api-mail, client-mobile, client-angular | Rédaction sans script : citations, brouillons, modèles, signatures |
| task-470 | todo | api-mail, client-angular, client-mobile | Pièces jointes et contenus distants |
| task-471 | todo | api-mail | Accès à l'API : jeton, diagnostics, flux temps réel, journaux |
| task-472 | todo | api-mail | Règle 14 : chaque personne son accès, chaque acte sa trace exacte |
| task-473 | done (PR #394) | api-mail | Envoi et synchronisation : jamais deux fois, jamais perdu |
| task-474 | todo | api-mail | Entrées bornées, erreurs propres, assistant IA borné |
| task-475 | todo | client-angular, api-mail | Angular : rédaction fiable et session de boîte étanche |
| task-476 | todo | client-mobile, api-mail | Mobile : une liste montre ce qui existe, une panne se voit |
| task-477 | abandonnée (2026-12-13) | client-mobile, client-angular, api-mail | Mobile : session, stockage et écran protégés |
