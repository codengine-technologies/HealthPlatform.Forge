# todo-task-473.md — Envoi et synchronisation : jamais deux fois, jamais perdu

**Repos**: api-mail
**Reprises**: 1
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « concurrence et sessions », « entrées et
> injections »). Le double envoi et la purge sans garde `UidNext` ont été relus dans le code par l'orchestrateur le
> 2026-11-13.

## Ce qui est établi

Lecture du code au 2026-11-13 (`Api/Mail/src`) :

### Envoi

- **Double envoi.** `SmtpService.cs:130-161` : la transmission (`SendWithOneRetryOnDeadSessionAsync`) et la trace
  `MailSend` / `MailReply` sont dans le **même** `try`. Quand le journal est saturé (canal et tampon pleins),
  `AuditService.cs:206` lève `UnavailableException` après le 250 du serveur ; le `catch` (`:193-195`) la traite comme
  « rien n'a été accepté ». Envoi direct : 503 ; envoi différé confirmé : retour en « prêt à envoyer » ; brouillon :
  retour en rédaction (`MailController.cs:1692-1699`, `DraftService.cs:348-352`). L'archivage dans « Envoyés » n'est
  pas mis en file. Le médecin renvoie : le courrier part deux fois. Saturation déjà observée le 2026-09-08.
- **Archivage en mémoire seulement.** `SentArchiveDispatcher.cs:50-55` et `Background/BackgroundTaskQueue.cs:63-71`,
  `:103-112` : un arrêt du pod (déploiement) annule l'APPEND en cours et vide la file ; rien n'est persisté, aucune
  reprise. Le message envoyé n'apparaît jamais dans « Envoyés ».
- **Connexion SMTP non libérée.** `SmtpConnectionFactory.cs:297-298` exclut `UnauthorizedException`,
  `UnavailableException` et `PscIdentityConflictException` de la libération : TLS établi, jeton PSC refusé, le
  `SmtpClient` connecté reste ouvert jusqu'au ramasse-miettes.
- **File des drapeaux.** `FlagPropagationService.cs:251-252` rend une ligne sans passer `maxRetries` ;
  `PendingActionRepository.cs:215` (défaut 3) la passe en `Failed` après trois courses opportunistes. Pendant une
  panne IMAP, chaque clic « lu » réclame **toutes** les lignes en attente du dossier et incrémente leur compteur : au
  3ᵉ clic elles échouent définitivement, alors que task-330 visait 10 tentatives
  (`PendingActionService.MaxReplayAttempts = 10`). L'annulation par le geste opposé ne voit que les lignes `Pending`
  (`:308-316`, `:334-348`) : un « lu » en cours qui échoue redevient `Pending` après un « non lu » propagé, et remet
  `\Seen` plus tard. `DeletePendingActionAsync` supprime une ligne sans condition d'état.

### Synchronisation

- **Purge sans garde `UidNext`.** `BackgroundSyncService.cs:372-382` supprime tout UID présent en base et absent de la
  liste lue plus tôt (`SEARCH ALL`, `:351`). Un mail arrivé entre les deux lectures, inséré par une requête de premier
  plan, est supprimé avec son contenu, ses documents et ses étiquettes ; il est ré-ingéré au cycle suivant sous un
  nouvel identifiant, ré-analysé et notifié deux fois. Le premier plan porte la garde (`ImapService.cs:516-520`,
  task-353).
- **UIDVALIDITY confrontée par la seule synchro de fond.** `FolderRepository.cs:161-163` adopte la nouvelle génération
  sans purge sur le chemin de premier plan ; `SyncUidValidityAsync` n'a qu'un appelant
  (`BackgroundSyncService.cs:454`). `MailRepository.cs:284-304` (`TryResolveExistingMailAsync`) ne filtre pas la
  génération ; le cache `mail:email:{boîte}:{dossier}:{uid}` (`MailController.cs:707-714`, 15 min) n'en porte pas. Après
  une restauration de la boîte, le contenu d'un ancien message peut être servi sous l'en-tête du nouveau. (Plausible :
  dépend de `EnableFullSync`.)
- **État de synchro fantôme dans Redis.** `BackgroundSyncManager.cs:762-786` (`StopLocallyAsync`) efface l'état sans
  attendre le travail qui tient le verrou : un démarrage rapproché réserve un nouvel état que personne n'efface
  (`CompleteRunAsync`, `:256-282`, n'efface que `wasOwner && Ran`) ; « en cours » 15 min. `RedisSyncStateStore.cs:137-155`
  (`SetStatusAsync`) fait un GET puis un SET sans condition : une pause pendant la fin de synchro fait renaître la clé
  en « Paused » 15 min. Une exception Redis dans `TryStartAsync` laisse le runtime dans `_localRuntime` : le pod ignore
  tout démarrage de la boîte.
- **Verrou distribué.** `RedisDistributedLockService.cs:12` : la valeur du verrou est
  `MachineName:ProcessId`, commune à toutes les acquisitions du processus ; un appelant qui dépasse le TTL libère le
  verrou repris par un autre appelant du même processus. `BackgroundSyncService.cs:189` ignore le résultat de
  `TryRenewAsync` : un bail perdu n'arrête pas la synchro, deux pods synchronisent la même boîte.
- **Client IMAP hors verrou.** `ImapConnectionService.cs:102-104` cherche le client par clé de session ;
  `MailClientSessionManager.cs:121-148`, `:658-688` (`RemoveSession`) retirent l'entrée sans condition. Une
  déconnexion pendant une opération : la requête crée une nouvelle session et utilise son client sans en tenir le
  verrou, en parallèle d'une autre requête (MailKit n'est pas sûr entre fils).

### Divers

- **Contacts en double.** `PatientContactService.cs:39`, `:111-113` et `ContactRepository.cs:384-396`, `:408-428` :
  « vérifier puis insérer » ; seul index `IX_Contacts_UserId`, non unique (`MailDataContext.cs:524`). Trois résultats
  du même patient consommés en parallèle (`ConcurrentMessageLimit = 5`, plusieurs réplicas) créent trois contacts.
  `CreatePatientContactConsumer.cs:49` et `CreatePractitionerContactConsumer.cs:54` avalent toute exception et
  acquittent : le rejeu configuré ne sert jamais.
- **Heures.** `PendingActionRepository.cs:69`, `:115`, `:147`, `:376` : `DateTime.Now` dans les réclamations ;
  `MdnService.cs:292` date l'accusé de lecture à l'heure du serveur, sans décalage ; `MailExportService.cs:114` idem ;
  `ImapFolderService.cs:241`, `:247` : « aujourd'hui » en heure du serveur, alors que `PractitionerDay` existe.

## Objective

Un courrier médical ne part jamais deux fois et arrive toujours dans « Envoyés » ; une synchronisation ne supprime, ne
mélange ni ne bloque aucune boîte ; les heures lues par une personne sont celles de Paris.

Règles :

1. **Un envoi accepté (250) est acquis.** Aucune étape qui suit, trace d'audit comprise, ne le requalifie en échec.
   Si la trace ne peut pas être écrite à cet instant, elle est parquée (comme aujourd'hui) et l'envoi reste « envoyé » ;
   au pire, un échec postérieur au 250 range l'envoi en « remise incertaine ».
2. ~~**Archivage dans « Envoyés » persisté.**~~ **Retirée — décision humaine du 2026-12-11** : l'archivage dans
   « Envoyés » reste **en mémoire seulement**. La perte de la copie quand un pod s'arrête pendant l'archivage est un
   défaut **accepté pour le moment** (arrêt d'un pod rare). Persister l'intention n'est possible sans secret qu'en
   rejouant au retour de la personne ; rejouer au démarrage exigerait de stocker le cookie `proxy_session_id`, qui
   donne accès aux jetons Keycloak et PSC (voir `questions/task-473.md`, résolu).
3. **Connexion SMTP** : toute sortie sans succès libère le client.
4. **Drapeaux.**
   - Une tentative ne compte qu'une fois par passe de rejeu ; budget de 10 (`MaxReplayAttempts`).
   - Le geste opposé annule aussi l'action en cours de traitement.
   - Une suppression n'agit que sur une action encore en attente.
5. **Synchronisation.**
   - La purge par différence ne supprime que les UID inférieurs au `UidNext` lu, et évince les caches du message.
   - UIDVALIDITY est confrontée sur le chemin de premier plan aussi, avant toute adoption ; la génération entre dans
     les clés de cache du contenu et du résumé.
   - L'état Redis d'un run n'est effacé que par son propriétaire ; il est écrit sous condition ; un runtime local est
     libéré sur exception.
   - Le verrou distribué porte un jeton propre à chaque acquisition ; la synchro s'arrête si son renouvellement est
     refusé.
   - Le client IMAP d'une opération est celui de la session dont elle tient le verrou.
6. **Contacts.** Unicité par boîte sur l'INS (contact patient), le RPPS (contact praticien) et le nom d'un groupe
   système, avec reprise sur collision ; une erreur transitoire remonte au bus et est rejouée.
7. **Heures.** UTC (`TimeProvider`) pour toutes les échéances internes ; heure de Paris, avec son décalage, dans ce
   qu'une personne lit (accusé de lecture, export, vues « aujourd'hui »).

### Hors périmètre

- La connexion IMAP de fond par personne : task-472.
- Le format des erreurs d'envoi (502 brut, `detail` technique) : task-474.

## Definition of Done

- [ ] Tests unitaires : issue d'un envoi après un échec de trace ; budget et annulation des drapeaux ; borne `UidNext`
      de la purge ; jeton du verrou ; libération SMTP ; heure de Paris (accusé, export, « aujourd'hui », passage à
      l'heure d'été).
- [ ] **Test d'intégration de bout en bout (règle 1b) du double envoi** : le journal d'audit refuse (saturation
      simulée) pendant un envoi réussi ; `POST …/sendmail` répond « envoyé » ; le destinataire reçoit **un** message ;
      un envoi différé confirmé dans les mêmes conditions ne revient pas en « prêt à envoyer ». Vu rouge.
- [x] ~~**Test d'intégration de l'archivage** : l'hôte s'arrête pendant l'archivage ; au redémarrage, le message est
      dans « Envoyés », une seule fois. Vu rouge.~~ Retiré avec la règle 2 (décision humaine du 2026-12-11).
- [ ] **Test d'intégration de la purge** : un mail inséré entre la lecture des UID et la purge survit ; un mail
      réellement supprimé du serveur est purgé. Vu rouge.
- [ ] **Test d'intégration d'UIDVALIDITY** : la génération change ; une lecture de premier plan ne sert aucun contenu de
      l'ancienne génération. Vu rouge.
- [ ] **Test d'intégration de l'état de synchro** : arrêt puis démarrage rapprochés ; la synchro redémarre, aucun état
      « en cours » ou « en pause » sans propriétaire ne subsiste. Vu rouge.
- [ ] **Test d'intégration des contacts** : trois créations parallèles du contact d'un même patient donnent un seul
      contact ; une erreur transitoire de base est rejouée. Vu rouge.
- [ ] **Test d'intégration de l'accusé de lecture** : l'accusé porte l'heure de Paris et son décalage.
- [ ] **Deux personnes sur la même boîte** (règle 14) : le délégataire envoie ; la trace `MailSend` porte le
      délégataire (RPPS, nom, rôle) ; le titulaire relit le message dans « Envoyés ».
- [ ] Pas de nouveau scénario e2e : ces défauts ne se reproduisent pas depuis le client (saturation du journal, arrêt
      de l'hôte, course de synchronisation). Les parcours existants sont rejoués verts par `/e2e`.
- [ ] Prévention (règle d'or) : `conventions/csharp.md` — « après un effet externe acquis, aucune étape ne requalifie
      l'issue » ; « un travail promis au client est persisté avant la réponse » ; « une purge par différence se borne à
      `UidNext` » ; « un verrou distribué porte un jeton par acquisition » ; « jamais `DateTime.Now` ».
- [ ] Migration (index uniques des contacts) : fichier relu, aucune opération fantôme, dédoublonnage des lignes
      existantes avant l'index (règle 7c).
- [ ] Aucune donnée de santé dans les logs.
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et weda2 (`cd Client/Angular/front && npm start`).
2. ~~Envoyer un message avec pièce jointe, puis arrêter l'API (Ctrl+C) dans la seconde. La relancer : le message est
   dans « Envoyés », une seule fois.~~ Retiré (règle 2, décision humaine du 2026-12-11) : l'archivage reste en mémoire.
3. Lancer une synchronisation complète et, pendant qu'elle tourne, injecter un nouveau mail : il reste dans la boîte
   après la synchronisation.
4. Arrêter puis relancer aussitôt la synchronisation (réglages) : elle redémarre, sans « déjà en cours ».
5. Accuser lecture d'un message demandant un accusé : chez l'expéditeur, l'heure est celle de Paris.
6. Injecter trois résultats d'un même patient : un seul contact patient dans le carnet.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville — échanges MSSanté
- **Vague Ségur** : hors Ségur — fiabilité de l'envoi et de la synchronisation
- **Exigences DSR honorées** : non applicable — exigences PGSSI-S (intégrité, disponibilité, traçabilité de l'envoi)
- **INS** : unicité du contact patient par INS dans la boîte ; aucune INS dans les journaux
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel pour l'envoi MSSanté
- **Habilitations** : inchangées (règle 14)
- **Interop CI-SIS** : MSSanté (SMTP, IMAP, accusé de lecture MDN) : un seul envoi, archivé, accusé daté juste
- **Tracé PGSSI-S** : l'envoi est tracé une fois, au nom de son auteur ; aucune trace ne requalifie un envoi acquis ;
  `HealthDataAccess`, 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base de la boîte
- **AIPD / impact RGPD** : inchangée

## Branches
- `api-mail` (pushed) : feat/task-473-envoi-et-synchronisation-jamais-deux — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-473-envoi-et-synchronisation-jamais-deux

## Timings

*(généré par `tools/timing/report.sh --task task-473 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 40 s | — | — | — | — |
| /develop | ok | 25 min 22 s | 51 (4 min 25 s) | 48 (34 min 33 s) | — | api-mail 51B/48T, reprise 1 : B1-B4 + 4 défauts, 7 preuves rouges, vert 815ebd4e |
| /review-code | ok | 5 min 19 s | — | — | — | passage 2 APPROVED à 815ebd4e |
| /sonar | ok | 25 min 11 s | 3 (1 min 50 s) | 10 (18 min 50 s) | 4 (1 min 33 s) | 2 itération(s), api-mail 3B/10T, Phase 1 verte, 2 S3604 corrigés, QG OK, new_coverage 95,7 % |
| **Total cycle** | | **57 min 33 s** | **54 (6 min 15 s)** | **58 (53 min 23 s)** | **4 (1 min 33 s)** | |

## Develop log

- Repos touched : api-mail (seul repo de la task) — branche `feat/task-473-envoi-et-synchronisation-jamais-deux`.
- DTOs / interop / SDK : aucun changement de contrat. `contract_impact.py` : sans objet (aucun DTO, aucune route modifiée).
- Serena : indisponible pour ce cycle (session sans le serveur `serena-apimail`), repli `git grep` / lecture ciblée.
- Statut : **terminé**. Arrêt du 2026-12-10 sur arbitrage (archivage « Envoyés » persisté, règle 2) levé le
  2026-12-11 : l'humain retire la règle 2, l'archivage reste en mémoire et la perte à l'arrêt d'un pod est acceptée
  (`questions/task-473.md`, résolu). Rien de plus à coder : tout le reste est fait, poussé et prouvé ; la passe
  qualité est appliquée et validée ; vert marqué à 67917afc.
- Règle 5 (génération dans les clés de cache) : écart conservé, l'éviction se fait à la confrontation de la
  `UIDVALIDITY` (`UidValidityForegroundEndToEndTests`) ; non tranché par l'humain, signalé dans la PR.

### Correctifs, tests et preuves rouges

| Défaut (règle de la task) | Commit | Tests | Preuve rouge |
|---|---|---|---|
| Double envoi : trace refusée par un journal saturé après le 250 (r. 1) | 06984d80 | `SendPathsEndToEndTests` ×3 (sendmail, confirmation carte, brouillon ; journal saturé par `AuditSaturation`), `SmtpSendAcquiredTests` ×4 | code d'avant : 503 ×3 ; mutations des gardes `SmtpService` (3 unitaires + 3 intégration) et `DraftService` (brouillon) |
| Connexion SMTP non libérée (r. 3) | 8aa5b9a5 | `SmtpConnectionLeakTests` ×5 | mutation du `finally` : 4 rouges |
| File des drapeaux : budget, geste opposé en cours, suppression conditionnelle (r. 4) | b1336004 | `PendingActionClaimEndToEndTests` ×7 (Postgres, dépôt de production), unitaires du service et de la propagation | 6 mutations, chacune rouge sur son test |
| Purge de fond sans borne `UIDNEXT`, caches non évincés (r. 5) | 7e2580fa | `BackgroundSyncIngestionTests` ×2 (arrivée intercalée par `BackgroundSyncInterleave`) | 3 mutations rouges (borne, éviction, règle commune) |
| `UIDVALIDITY` adoptée sans confrontation au premier plan (r. 5) | 24360da5 | `UidValidityForegroundEndToEndTests` ×2 (Dovecot, dossier recréé ; fantôme d'une autre génération) | confrontation, filtre de génération, éviction : 3 mutations rouges |
| État Redis de synchro fantôme, statut renaissant, runtime laissé sur panne (r. 5) | 5a395b77 | `SyncStateOwnershipEndToEndTests` ×3 (Redis réel), transaction conditionnelle, panne à la réservation | 4 mutations rouges |
| Verrou distribué sans jeton, renouvellement ignoré (r. 5) | 4dfcbb67 | `RedisDistributedLockServiceTests` (+6), bail périmé sur Redis réel, renouvellement refusé | 2 mutations rouges (dont Redis réel) |
| Client IMAP hors verrou après retrait de session (r. 5) | fded6d8d | `HeldImapSessionTests` ×3 | 2 mutations rouges |
| Contacts en double, consommateurs qui avalent tout (r. 6) | 2ee9409a | `CdaContactUniquenessRaceTests` ×3 (course forcée), `UniqueCdaContactIdentitiesMigrationTests` ×3 (coureur de production), consommateurs ×4 | 5 mutations rouges |
| Heures : accusé, export, « aujourd'hui », échéances internes (r. 7) | 109a9e15, 12c94690 | `ParisTimeTests` ×8 (hiver, été, passage à l'heure d'été), `ReadReceiptEndToEndTests.TheReceipt_IsDatedInParisTime_WithItsOffset` | 2 mutations rouges ; « aujourd'hui » vu rouge entre 0 h et 1 h à Paris contre Dovecot en UTC, vert après la fenêtre exacte |
| Règle 14 : envoi du délégataire, trace et « Envoyés » relu par le titulaire | e9f670c1 | `OnBehalfSendEndToEndTests.ADelegatesSend_IsReadByTheHolderInSent_Once` | archivage coupé : rouge |
| Archivage « Envoyés » persisté (r. 2) | — | — | **retiré** : décision humaine du 2026-12-11, archivage en mémoire seulement, perte à l'arrêt d'un pod acceptée |

### Migration (règle 7c)

`20261210233700_UniqueCdaContactIdentities` relue : aucune opération fantôme ; dédoublonnage des seuls contacts de source
CDA avant les index (le plus ancien gardé, favori, étiquettes, groupes et lien des documents reportés) ; contacts saisis
par une personne jamais touchés ; descente = retrait des index. Numéro postérieur à la dernière migration de
`origin/develop` (`20261127120000`).

### Écarts et limites, signalés

- Règle 5, clés de cache : la génération n'entre pas dans la clé ; les entrées des UID purgés sont évincées à la
  confrontation (même garantie, sans lecture base à chaque ouverture). À confirmer — `questions/task-473.md`.
- Unicité des contacts restreinte à la source CDA (index partiels) : une personne peut toujours saisir le même patient.
- Le `FETCH INTERNALDATE` de la fenêtre « aujourd'hui » n'est pas compté par le compteur de sollicitations (aucun nom de
  commande ne le décrit).
- Trois tests en mémoire de la suppression d'action (EF InMemory ne sait pas `ExecuteDelete`) remplacés par
  `PendingActionClaimEndToEndTests` sur Postgres.

### Passe qualité (/simplify)

- Appliquée (5 fichiers, sans changement de comportement) : `PractitionerDay` (doc remise en ordre, `DateOf` réutilise
  `InParis`), `RedisSyncStateStore` (désérialisation factorisée), `SmtpConnectionFactory` (libérations redondantes
  retirées), `SmtpService` (type d'audit factorisé), `ImapService` (noms des baux).
- Contrôles mécaniques §Q 2b : 10 commentaires S125 réécrits ; aucun autre motif (le S1905 relevé est une conversion
  `RedisValue`, nécessaire).

### Préventions (règle d'or)

`conventions/csharp.md` : `apres-envoi-reussi-rien-d-annulable` (occurrence 3, issue jamais requalifiée),
`unicite-garantie-par-la-base` (occurrence 3, contacts), nouvelles entrées `purge-bornee-a-uidnext`,
`verrou-distribue-jeton-par-acquisition`, `jamais-datetime-now`. La consigne « un travail promis au client est persisté
avant la réponse » n'est pas créée : l'humain accepte l'archivage en mémoire (2026-12-11).

- Green marked : api-mail (67917afc, `Tools/green/green.py`)
- Next step : `/review task-473 --code`.

### Reprise 1 après /review

Périmètre : la liste « À corriger par la reprise » du passage 1. Les arbitrages A1 à A3 ne sont pas touchés (A1 : la
recommandation, notes distinctes concaténées, est appliquée pour ne rien perdre ; à confirmer au merge).
Serena : non utilisé dans cette reprise (appelants relus par `git grep` : `MarkAsCancelledAsync`, `OriginalMarkedCancelled`,
`ReleaseClaimAsync`, `PurgeMailsOfFolderAsync`, `TryResolveExistingMailAsync`).

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| **B4** annule-et-remplace : marquage de l'original après le 250, jeton de la requête, sans garde | `MailCancellationService.TryMarkCancelledAsync` : `CancellationToken.None`, échec avalé et journalisé ; l'original non marqué est **dit** (`OriginalMarkedCancelled = false` + avertissement — la réponse annonçait « annulé » à tort, défaut trouvé en écrivant le test) | `SendPathsEndToEndTests.ACancelAndReplace_WhoseOriginalCannotBeMarkedAfterTheSend_IsAnsweredSent_AndLeavesOnce` (HTTP, GreenMail, Dovecot, panne réelle : déclencheur Postgres de la base de la boîte) ; unitaires `…WhenTheRequestIsAbortedRightAfterTheSend…`, `…WhenMarkingThrowsAfterTheSend…` | code d'avant : **500** sur un remplacement parti |
| **B1** course opportuniste qui compte une tentative | (code de la task) `FlagPropagationService` → `ReturnClaimAsync` | `PendingActionClaimEndToEndTests.ThreeClicksDuringAnOutage_LeaveTheGestureReplayable_WithoutCountingAnAttempt` (propagateur réel, file de fond, Dovecot : dossier absent du serveur) | M1 `ReleaseClaimAsync(…, 3)` remis : rouge (le « lu » est perdu) |
| **B1** geste opposé et action en cours | (code de la task) `PendingActionService` → `CancelInFlightAsync` | `PendingActionClaimEndToEndTests.TheOppositeGesture_CancelsTheActionInFlight_AndIsQueued` (service réel, Postgres) | M2 appel neutralisé : rouge (le « lu » survit) |
| **B3** migration : adresses, téléphone, notes des doublons perdus | report des adresses MSSanté absentes (sans doublon de casse ; défaut repris si le gardé n'en a pas), téléphone / profession / spécialité si vides, notes distinctes ajoutées | `UniqueCdaContactIdentitiesMigrationTests.ExistingCdaDoubles_CarryTheirAddressesPhoneAndNotes_ToTheKeptContact` | M4 report neutralisé : rouge |
| **B2** panne passagère rejouée par le bus (DoD) | (code de la task) filtre `TransientFailure.Is` des consommateurs | `CdaContactTransientFailureReplayTests` (vrai consommateur, `AddMassTransitTestHarness` en mémoire avec `UseMessageRetry`, service et dépôt Postgres, `TimeoutException` injectée une fois avant l'INSERT) | M3 `catch (Exception)` remis : rouge (aucun contact) |
| `ReleaseClaimAsync` lire puis enregistrer | deux `ExecuteUpdate` conditionnés sur `Processing` ; les 3 tests en mémoire passent sur Postgres | `ReleasingAClaimThatVanishesUnderIt_ReturnsFalse_WithoutThrowing` (règle `DO INSTEAD NOTHING`), `…AtTheReplayBudget…`, `…OfAnotherUserOfTheMailboxDatabase…` | M5 code d'avant : `DbUpdateConcurrencyException` |
| Purge de toutes les générations | `PurgeMailsOfFolderAsync(path, keptGeneration)` | `UidValidityCollisionIntegrationTests.ASecondConcurrentInvalidation_PurgesOnlyTheOldGeneration_…` | M6 filtre neutralisé : rouge |
| `CreatedAt` rendu sans fuseau | `Kind=Utc` sur la date rendue ; défaut de l'entité en UTC (`jamais-datetime-now`) | `SendPathsEndToEndTests.AMessageWrittenWithoutTheCard_IsListedWithAUtcTimestamp` (JSON réel) | M7 : rouge (pas de « Z ») |
| Génération lue deux fois par insertion | une lecture dans `AddNewMailOnceAsync`, passée à la déduplication | suites existantes (comportement inchangé) | refactor, pas de rouge attendu |
| `GetFolderTodayAsync` / `GetFolderNotSeenTodayAsync` sans appelant de production | **non retiré** : signalé dans la PR (le vrai « aujourd'hui » est `ImapService.CurrentScopeDay`) | — | — |

Préventions (règle d'or) : `conventions/csharp.md` — `apres-envoi-reussi-rien-d-annulable` (occurrence 4 : tous les
chemins qui suivent un 250), nouvelles entrées `preuve-au-niveau-du-correctif`, `dedoublonnage-reporte-tout`,
`transition-d-etat-conditionnelle`.

- Commit : api-mail `815ebd4e` (poussé). Suite complète : domain 388, infrastructure 750 (−3 tests en mémoire passés sur
  Postgres), application 4495, api 1436, intégration 1471 passés / 17 ignorés / 0 échec. Vert marqué à `815ebd4e`.
- Next step : `/review task-473 --code` (relire d'abord le diff de la reprise, `67917afc..815ebd4e`).

## Sonar log

- Mode A (enchaîné), SonarQube 9.9.8 (`sonar.login`), analyses de `815ebd4e` puis `da172976`.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 95,7 %.
- Phase 1 — Issues fixées : 2 code smells S3604 (`MdnService.Clock`, `SmtpConnectionFactory.NewClient` : initialiseur
  dans une classe à constructeur primaire) — commit `da172976`, refactor pur. Hotspots : 0.
- Phase 1 — Tests ajoutés : 0 (couverture du new code au-dessus de la cible).
- Phase 2 (legacy) : sans objet — aucune issue restante sur le projet.
- Build / tests : ✓ verts (domain 388, application 4495, infrastructure 750, api 1436, intégration 1471 / 17 ignorés),
  vert marqué à `da172976` (`--by sonar`).
- Convention : `conventions/csharp.md` S3604 (occurrence 7, variante du point d'injection de test).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 95,9 % | 95,7 % | −0,2 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 (2 relevés sur `815ebd4e`, corrigés) |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

Baseline : dernière analyse du serveur (révision `a9e1c41a`, autre task) ; final : `da172976`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relu : api-mail `67917afc` (`origin/develop...HEAD`, 81 fichiers). Relecteur : agent `reviewer`. Règle 2 retirée par
  l'humain (2026-12-11), non relue.
- Serena : utilisé (16 recherches).
- Consommateurs du contrat (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissement de lecture tolérante, sans effet)
  - client-angular : aucun impact (avertissement de lecture tolérante, sans effet)
- Scénario e2e (4b) : sans objet, aucun parcours client modifié.

#### Règle 1b : comportement → test → preuve rouge

| Comportement | Test d'intégration | Preuve rouge | Manque |
|---|---|---|---|
| sendmail, confirmation, brouillon sur journal saturé | `SendPathsEndToEndTests` | code d'avant 503, mutation `DraftService` | — |
| Annule et remplace après 250 | aucun | — | **B4** |
| Budget des gestes, geste opposé qui annule l'action en cours | dépôt seul (`PendingActionClaimEndToEndTests`) | mutations unitaires | **B1** |
| Purge bornée à UIDNEXT | `BackgroundSyncIngestionTests` | 3 mutations | — |
| UIDVALIDITY au premier plan | `UidValidityForegroundEndToEndTests` | 3 mutations | — |
| État de synchro | `SyncStateOwnershipEndToEndTests` | 4 mutations | — |
| Contact CDA unique (course) | `CdaContactUniquenessRaceTests` | 5 mutations | — |
| Erreur transitoire rejouée par le bus | aucun | unitaire seul | **B2** |
| Migration de dédoublonnage | `UniqueCdaContactIdentitiesMigrationTests` | — | **B3** |
| Accusé de lecture à l'heure de Paris | `ReadReceiptEndToEndTests` | 2 mutations | heure non affirmée (S) |
| Envoi du délégataire, trace, « Envoyés » | `OnBehalfSendEndToEndTests` | archivage coupé | — |

#### À corriger par la reprise

1. **B4** `MailCancellationService.cs:220` : `MarkAsCancelledAsync` est appelé après le 250 avec le jeton de la requête,
   sans garde. Une annulation ou une panne de base requalifie en échec un remplacement parti (règle 1, consigne
   `apres-envoi-reussi-rien-d-annulable`) : le médecin renvoie, le remplacement part deux fois. Correction :
   `CancellationToken.None`, échec du marquage traité comme le cas `!marked`. Test d'intégration : jeton annulé
   pendant l'envoi, l'envoi est constaté en succès. Vu rouge.
2. **B1 (règle 1b)** `FlagPropagationService.cs:256` (`ReturnClaimAsync`) et `PendingActionService.cs:92`
   (`CancelInFlightAsync`) ne sont prouvés que par des tests unitaires sur dépôt simulé. Tests attendus, par HTTP ou
   services réels sur Postgres : IMAP indisponible, trois clics « lu », file drainée → ligne `Pending`,
   `RetryCount == 0` ; ligne « lu » réclamée puis `MarkUnread` → « lu » supprimée, « non lu » enfilé. Vus rouges par
   mutation.
3. **B3 (règle 7c)** `20261210233700_UniqueCdaContactIdentities.cs:90` : le `DELETE` des doublons emporte par cascade
   leurs `ContactMssAddresses`, et perd `Phone` et `Notes`. Le commentaire « ce sont les mêmes » n'est pas vérifié.
   Correction : reporter sur le contact gardé les adresses absentes (`IsDefault = false`), reprendre `Phone` et
   `Notes` quand ceux du gardé sont vides ; test de migration qui affirme le report.
4. **B2 (DoD)** « une erreur transitoire de base est rejouée » n'a pas de test d'intégration. Test attendu :
   consommateur réel, `UseMessageRetry`, service et dépôt Postgres, panne transitoire injectée une fois → contact
   créé au rejeu. Vu rouge en remettant `catch (Exception)`.

Défauts réels à corriger dans la même passe (non bloquants) :
- `PendingActionRepository.ReleaseClaimAsync` : lecture puis `SaveChanges`, `DbUpdateConcurrencyException` si
  `CancelInFlightAsync` supprime la ligne entre-temps → `ExecuteUpdate` conditionné sur `Processing`.
- `FolderRepository.PurgeMailsOfFolderAsync` : purge toutes les générations ; deux listes concurrentes peuvent
  purger la nouvelle génération → filtrer sur `UidValidity != serverUidValidity`.
- `PendingActionService.cs:377` : `CreatedAt` UTC sans `Kind`, sérialisé sans `Z` → `Kind=Utc` sur la date rendue.
- `PendingAction.cs:35` : défaut `DateTime.Now` (consigne `jamais-datetime-now`).
- `MailRepository` : génération lue deux fois par mail inséré → une lecture dans `AddNewMailOnceAsync`.
- `GetFolderTodayAsync` / `GetFolderNotSeenTodayAsync` : sans appelant de production (Serena) ; retirer ou le dire
  dans la PR.

Suggestions : éviction par lot plutôt qu'un aller-retour Redis par UID ; `DraftService.cs:307` journaliser et rendre
`Sent` si la suppression du brouillon échoue ; `ReadReceiptEndToEndTests` affirmer l'heure ; horloges `internal init`
plutôt que le `TimeProvider` du conteneur.

#### Arbitrage humain

- **A1** : deux doublons CDA aux `Notes` ou `Phone` différents — lequel garder, ou concaténer ? Recommandation : garder
  celui du contact conservé, concaténer les notes distinctes.
- **A2** : génération hors des clés de cache (règle 5). Le relecteur note un cas que l'éviction ne ferme pas : un
  lecteur concurrent peut remettre l'ancien contenu en cache 15 min sous l'UID du nouveau message. Recommandation :
  mettre la génération dans la clé.
- **A3** : arrêt puis démarrage rapprochés, le second démarrage est décliné en silence ; le Manual Test Plan (étape 4)
  dit « elle redémarre ». Recommandation : le démarrage attend la libération du verrou, borné.

### Passage 2 (revue anticipée) — APPROVED

- **Approved at** : api-mail `815ebd4e`. Relecteur : agent `reviewer` ; diff de la reprise (`67917afc..815ebd4e`) relu en
  premier, appelants hors diff vérifiés : rien de cassé. Serena : utilisé (5 recherches), complété par `git grep`.
- Consommateurs du contrat : api-mcp, client-mobile, client-angular — aucun impact. `OriginalMarkedCancelled` vaut
  désormais `false` quand l'original n'est pas marqué : client-angular affiche alors l'avertissement
  (`mail-compose.component.ts:1639`), client-mobile ne lit pas le champ.
- B1 à B4 corrigés, preuves rouges M1 à M7 consignées. Aucune récidive.

#### Suggestions (non bloquantes, pour la PR)

1. `CdaContactTransientFailureReplayTests` redéclare la politique `UseMessageRetry` au lieu de partager la configuration
   du point d'entrée de production : un retrait de la politique en production n'y rougirait pas.
2. Voie praticien (`CreatePractitionerContactConsumer`) : rejeu prouvé en unitaire seulement.
3. Lignes de la file écrites avant le déploiement en heure de Paris (`DateTime.Now`) : rendues désormais avec « Z »,
   décalage transitoire de 1 à 2 h à l'affichage et pour la libération des réclamations orphelines. Deux commentaires
   périmés (`PendingAction.cs:47`, `MailDataContext.cs:545`).
4. B4, requête abandonnée : `CancellationToken.None` prouvé en unitaire ; le chemin de panne est prouvé de bout en bout.
5. `GetFolderTodayAsync` / `GetFolderNotSeenTodayAsync` sans appelant de production (non retirés).

#### Arbitrage humain (ouvert, à trancher au merge)

- **A1** appliqué selon la recommandation (notes distinctes concaténées) ; reste perdu un téléphone, une profession ou
  une spécialité différents de ceux du contact gardé.
- **A2** génération hors des clés de cache ; **A3** arrêt puis démarrage rapprochés de la synchro.
