# todo-task-532.md — La pastille du dossier est juste après une action de dossier

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-2
**Corrige la nuit**: 2026-12-15
**Dependencies**: task-524 (archivée)
**Epic**: E024

> Décision humaine du 2026-12-15 : corriger la nuit e2e rouge du 2026-12-15 par une task dédiée, plutôt que d'attendre
> une nuit verte. Tant que cette task n'est pas mergée, `/merge` refuse toute autre PR, dont celles de task-467
> (`questions/merge-task-467.md`).

## Objectif

Après « Tout marquer comme lu » sur un dossier, le médecin voit la pastille « Non lus » de ce dossier tomber à zéro
**aussitôt**, même si la liste des dossiers était déjà chargée. Il en va de même pour le compteur « À traiter » après
« Tout marquer comme traité », pour le compteur de la Corbeille ou des Indésirables après « Vider », et pour
« Annuler » qui suit chacun de ces gestes.

### Ce que la nuit a vu

Nuit e2e du 2026-12-15 (`metrics/e2e-nuit/2026-12-15.md`), rouge sur **E2E-FOLDER-005 v1**, voie Angular, aux deux
essais (44 s puis 41 s) :

- le serveur confirme que les trois messages sont lus ;
- la pastille `folder-item-unread` de la Réception reste affichée **à 4** au-delà des 4 s attendues.

Le même scénario est vert quand il est joué seul (rejoué sur le poste le 2026-12-15, mêmes SHA que la nuit : 29,9 s,
premier essai). La même nuit, E2E-FOLDER-006 (« Tout marquer comme traité ») est flaky. À vérifier : il pourrait avoir
la même cause.

### Cause probable (à confirmer par un test vu rouge)

- Après une action de dossier, weda2 relit l'arbre des dossiers : `FolderActionService.refresh()` émet
  `tagCountChanged$`, puis `MailFolderListComponent.refreshFolders()` appelle `getFolders()` **sans** `refresh`.
- `GET /folders` sert alors l'arbre depuis le cache Redis `RedisKeys.Folder.Metadata(email)`, qui porte les compteurs
  et vit 5 min (task-229).
- `ImapService.ReconcileFolderAsync` (task-524) invalide le cache de la **liste des messages**
  (`InvalidateFolderListingCacheAsync`) et les caches de chaque message. Il n'invalide jamais
  `Folder.Metadata`.
- Si l'arbre a été mis en cache avant le geste, ce qui arrive quand la boîte a déjà servi, il garde l'ancien compteur
  jusqu'à 5 min. Joué seul, le scénario part d'un cache froid et passe : c'est le trou du filet.

Un médecin le voit aussi : après « Tout marquer comme lu », la Réception affiche encore des non-lus pendant quelques
minutes.

### Attendu

- Toute action de dossier qui change un compteur, et son « Annuler », rend l'arbre des dossiers juste à la lecture
  suivante :
  - « Tout marquer comme lu » ;
  - « Tout marquer comme traité » ;
  - « Vider » la Corbeille ou les Indésirables.

  C'est vrai dans le cas nominal, et aussi quand la réconciliation qui suit le geste n'aboutit qu'en partie.
- Le correctif est côté serveur : les deux clients relisent déjà l'arbre après le geste. Si `/develop` établit le
  contraire pour un client, il corrige ce client et le consigne dans le `## Develop log`.
- E2E-FOLDER-005 passe en **version 2**. L'arbre des dossiers est chargé, pastille à 3 visible, **avant** le geste.
  Le scénario échoue donc sur ce défaut même quand il est joué seul.
- E2E-FOLDER-006 est durci de la même façon si sa cause est la même. Le `## Develop log` dit ce qui a été établi.

## Definition of Done

- [x] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [x] Tests pass (0 failures) sur les trois dépôts
- [x] Test d'intégration de bout en bout pour `POST /mail/folder-actions` suivi de `GET /mail/folders` sans `refresh`,
      après un premier `GET /mail/folders` qui a mis l'arbre en cache :
  - « tout marquer comme lu » sur la Réception → `unreadCount` de la Réception vaut 0 dans la réponse réelle ;
  - « Annuler » → `unreadCount` revient au nombre d'avant ;
  - cas d'échec : action refusée (dossier inconnu ou droit manquant) → l'arbre et ses compteurs sont inchangés ;
  - vu rouge sur le code d'avant le correctif, ou par mutation (règle 1b).
- [x] Même preuve, au moins en cas nominal, pour « Tout marquer comme traité » (compteur à traiter) et « Vider la
      Corbeille » (compteur de la Corbeille)
- [x] Tests unitaires de l'invalidation, y compris quand la réconciliation échoue en partie
- [x] Scénario E2E-FOLDER-005 versionné (v2) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il
      est requis :
  - attendu v2 : la pastille tombe à zéro alors que la liste des dossiers était chargée avant le geste ;
  - clients : mobile requis, angular requis.
- [x] Trou du filet : E2E-FOLDER-005 v2 prouvé rouge **joué seul** sur le bug non corrigé (voie Angular au moins),
      puis vert sur le correctif. Une ligne est ajoutée dans `conventions/e2e.md` : un scénario dont l'état initial
      dépend d'un cache doit charger ce cache avant le geste.
- [x] E2E-FOLDER-006 : cause établie et consignée dans le `## Develop log`. Il est durci et monté de version s'il
      partage la cause.
- [x] `/e2e` vert sur les deux clients : socle et scénarios montés de version
- [x] Aucune donnée de santé dans les logs ajoutés

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, ouvrir la messagerie, compteur « Non lus ».
- Mobile : `cd Client/Mobile && npm start`, ouvrir la boîte.
- Données : depuis une autre boîte, envoyer 3 messages à la boîte de test. Mettre 2 autres messages à la Corbeille.

1. weda2 : attendre que la pastille de la Réception affiche les non-lus. Changer de dossier, puis revenir, pour que la
   liste des dossiers soit déjà chargée.
2. Menu `⋯` de la Réception, « Tout marquer comme lu », confirmer. La pastille disparaît **en moins de 2 s**, sans
   recharger la page.
3. « Annuler » dans le toast : la pastille revient au nombre d'avant, sans recharger.
4. Compteur « À traiter », « Tout marquer comme traité » : la pastille « À traiter » baisse aussitôt.
5. Corbeille, « Vider la Corbeille » : son compteur tombe à zéro aussitôt.
6. Refaire 1 à 5 sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur. C'est un correctif d'affichage d'un compteur, sans exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable, aucun échange ni document nouveau.
- **INS** : non applicable, aucun patient manipulé.
- **Authentification PS** : inchangée (session PSC / e-CPS de la messagerie).
- **Habilitations** : inchangées. Ce sont celles des actions de dossier de task-524, avec le verdict de l'opérateur
  (règle 14).
- **Interop CI-SIS** : non applicable. L'état « lu » est le drapeau IMAP `\Seen`.
- **Tracé PGSSI-S** : inchangé. Les actions de dossier sont déjà tracées au nom de leur auteur réel (task-524).
  Invalider un cache n'est pas un acte du médecin.
- **Suppression de données vues par le médecin (règle 7c, point 5)** : aucune. Seule une entrée de cache est retirée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui, environnement existant. Aucune donnée de santé nouvelle.
- **AIPD / impact RGPD** : inchangée.

## Branches
> **Pré-flight** (`Tools/repos/preflight.sh`) : basculé : api-mail, client-mobile et client-angular quittent `fix/hpf-task-468-hprim-et-ins-chaque-document-au-bon` (task-468 en done-) vers leur branche d'intégration.

- `api-mail` (pushed) : fix/hpf-task-532-pastille-du-dossier-juste-apres-une — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-532-pastille-du-dossier-juste-apres-une
- `client-mobile` (pushed) : fix/hpf-task-532-pastille-du-dossier-juste-apres-une — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-532-pastille-du-dossier-juste-apres-une
- `client-angular` (pushed, TFS) : fix/hpf-task-532-pastille-du-dossier-juste-apres-une — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-532 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 55 s | — | — | — | — |
| /develop | ok | 1 h 58 min | 7 (4 min 53 s) | 9 (1 h 20 min) | — | api-mail 5B/6T, client-mobile 1B/2T, client-angular 1B/1T |
| /review-code | ok | 3 min 19 s | — | — | — | — |
| /sonar | ok | 55 min 25 s | 3 (3 min 14 s) | 7 (28 min 50 s) | 4 (2 min 19 s) | 2 itération(s), api-mail 3B/7T |
| /lint-angular | ok | 1 min 24 s | — | — | — | — |
| /lint-mobile | ok | 32 s | — | — | — | — |
| /e2e | ok | 4 min 34 s | — | — | — | e2e ×2 (3 min 49 s) |
| /review | ok | 30 min 37 s | 3 (1 min 58 s) | 4 (30 min 28 s) | — | api-mail 1B/2T, client-mobile 1B/1T, client-angular 1B/1T |
| /tech-writer | ok | 48 s | — | — | — | — |
| **Total cycle** | | **3 h 36 min** | **13 (10 min 07 s)** | **20 (2 h 19 min)** | **4 (2 min 19 s)** | |

Autres commandes mesurées : lint ×2 (54 s), restore ×1 (43 s)

## Develop log

- Repos touched : api-mail, client-mobile, client-angular
- DTOs published : no DTO change ; Interop published : no interop change
- Serena : non sollicité, repli git grep (diff borné à deux méthodes d'`ImapService.FolderActions.cs` ; seul appelant
  d'`ApplyFolderFlagsAsync` : `FolderActionService.MutateAsync`, confirmé par `git grep`)
- `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
  (avertissements de lecture tolérante préexistants, sans effet ; la task ne change aucun contrat)

### Cause établie (Objectif, « cause probable »)

- Confirmée. `GET /mail/folders` sert l'arbre depuis `RedisKeys.Folder.Metadata` (5 min), et
  `ImapService.ApplyFolderFlagsAsync` ne le retirait jamais : seuls la liste du dossier et les caches de chaque message
  l'étaient. `UnreadCount` et `Count` venaient donc du cache ; `ToHandleCount` et `ForMeCount` sont posés **après** le
  cache (`MailController.ApplyWorkCountsAsync`), donc toujours frais.
- Correctif côté serveur : `ForgetFolderTreeAsync` retire l'arbre en cache dans le `finally` d'`ApplyFolderFlagsAsync`
  dès qu'un STORE / EXPUNGE a été tenté (drapeau `stored`), donc aussi quand le STORE échoue en partie ou que la
  réconciliation locale (`ReconcileFolderAsync`) échoue. Une panne du cache est journalisée, sans faire échouer
  l'action déjà faite sur le serveur IMAP. L'annulation de « Tout marquer comme traité » ne touche pas IMAP
  (`RestoreFolderHandlingAsync`) : elle ne change ni non-lus ni total, et « À traiter » est frais.
- Clients : weda2 relit l'arbre après le geste sans `refresh` (`FolderActionService.refresh` → `tagCountChanged$`) :
  le correctif serveur suffit. Le mobile relit déjà avec `refresh=true` (`refreshFromMailServer`) : il n'avait pas le
  défaut (nuit mobile verte). Aucun code client modifié.

### E2E-FOLDER-006 (DOD)

- **Ne partage pas la cause.** Le scénario n'affirme aucune pastille (toast « restent à traiter », puis états relus
  du serveur), et le compteur « À traiter » est calculé hors cache. Preuve :
  `FolderTree_AfterMarkHandled_ShowsTheServerCountersWithoutRefresh` sous mutation M1 : seul `unreadCount` restait
  périmé (6 au lieu de 3), `toHandleCount` identique avec ou sans cache. Non durci, non monté de version.
- Cause propre du flaky de nuit non établie : traces restées sur forge-1. Vert sur forge-2 joué après E2E-MAIL-002 et
  E2E-FOLDER-005. Inscrit au registre des flaky de `conventions/e2e.md`.

### Tests et preuves rouges

- Unitaires `ImapServiceFolderTreeCacheTests` (9) : arbre retiré après STORE pour MarkRead, MarkRead annulé,
  MarkHandled, Empty ; retiré quand l'invalidation de la liste échoue (réconciliation partielle) ; retiré quand le
  STORE lève ; résultat conservé quand le cache lève ; arbre gardé quand rien n'est trouvé ou que la génération a changé.
- Intégration de bout en bout (vraie pile HTTP, PostgreSQL et Dovecot du fixture, arbre gardé en cache comme Redis par
  `KeepFolderListInCache`, chargé par `GET /mail/folders?refresh=true` **avant** le geste, relu **sans** `refresh`
  après) :
  - `FolderTree_AfterMarkReadAndUndo_ShowsTheServerUnreadCountWithoutRefresh` : `unreadCount` de l'INBOX 3 → 0, puis
    « Annuler » → 3 ;
  - `FolderTree_RefusedFolderAction_LeavesTheTreeAndItsCountsUnchanged` (cas d'échec) : dossier inconnu refusé, et
    « Vider » refusé au délégataire (403 problem+json) → arbre et compteurs (`count`, `unreadCount`,
    `toHandleCount`) identiques, message toujours sur le serveur ;
  - `FolderTree_AfterMarkHandled_ShowsTheServerCountersWithoutRefresh` : arbre servi = arbre relu du serveur
    (`unreadCount`, `toHandleCount`), « À traiter » en baisse ;
  - `FolderTree_AfterEmptyingTheTrash_ShowsAnEmptyTrashWithoutRefresh` : Corbeille 2 → (0, 0).
- **Mutation M1** (`ForgetFolderTreeAsync` réduit à `await Task.CompletedTask`, `grep -c MUTATION` = 1, solution
  recompilée) : unitaires 6 rouges sur 9 (les 3 verts sont les cas où l'arbre doit rester) ; intégration 3 rouges sur 4
  sur les assertions prévues (`Expected 0, Actual 3` ; `(3, 1)` contre `(6, 1)` ; `(0, 0)` contre `(2, 2)`) — le
  4ᵉ est le cas d'échec, vert par construction. Restauré, tout vert.
- **Trou du filet — E2E-FOLDER-005 v2** (catalogue monté de version, mobile et Angular requis) : valeur de départ
  relue du serveur (`inboxUnreadCount`, `?refresh=true`), écran ouvert, pastille affichée à cette valeur **avant** le
  geste ; pastille tombée à zéro en 4 s sans recharger ; « Annuler » rend la pastille d'avant.
  - Voie Angular jouée **seule**, banc `--serve-only` neuf, api-mail sous M1 (bug non corrigé) : **rouge** sur « la
    pastille tombe à zéro sans recharger la page » (pastille restée à 7) ;
  - même voie, banc remonté sur le correctif : vert seul (54,8 s), puis vert joué après E2E-MAIL-002 (consigne
    `scenario-neuf-vu-vert-seul`) avec E2E-FOLDER-006 ;
  - voie mobile, correctif : vert seul et après E2E-MAIL-002. **Mutation M2** (mobile : `refreshFromMailServer()`
    après le geste neutralisé par `String("MUTATION").length < 0`, nouveau bundle servi sans erreur) : rouge sur
    « la pastille tombe à zéro sans recharger la page » ; restauré, témoin vert (41 s).
- Type-check des deux suites e2e (`tsc --noEmit`) ; ESLint des fichiers e2e weda2 touchés : 0 erreur (prettier
  appliqué). Mobile : l'écart prettier des fichiers e2e est préexistant (même avertissement sur `develop`).
- Prévention (règle d'or) : `conventions/e2e.md`, consigne `etat-initial-en-cache` + ligne « Trous du filet » +
  registre des flaky (E2E-FOLDER-006).

### Flaky préexistants rencontrés, corrigés au passage (hors chemin de la feature)

- `ImapServiceCoverageTests.GetFolderTodayAsync_WithATracingListener_TagsEachImapCommandDurationAsync` : rouge isolé
  dans la suite complète. L'écouteur d'activités est global et gardait la **dernière** `GetFolderQuery` vue, qu'un test
  parallèle pouvait écraser. Corrigé : toutes les activités sont gardées, l'assertion porte sur celle qui a les trois
  mesures. Vert ×3.
- `BackgroundSyncServiceCoverageTests.StartSyncAsync_WhenTheLeaseRenewalIsRefused_StopsBeforeTheNextFolder` :
  `ArgumentException` (« Destination array was not long enough ») : `Lines.ToArray()` lu sans verrou pendant que la
  synchro de fond écrit. Corrigé à la source : `CapturingLogger.Snapshot()` copie sous le verrou d'écriture, utilisé
  par les trois tests qui sondaient le journal. Vert ×3.
- client-mobile : `MailboxSwitcherComponent … ferme la feuille AVANT de naviguer` rouge une fois (`onAriaChanged`
  d'Ionic, erreur asynchrone non rattrapée), vert au rejeu ; hors diff, non corrigé.

- Commits :
  - api-mail : 4a4c5bc4 fix(mail): l'arbre des dossiers relu juste après une action de dossier ; c9e7ed7d test(mail):
    écoute des traces IMAP ; 34340055 refactor(mail): simplify pass ; f1554f0b test(mail): journal capturé sous verrou
  - client-mobile : a399e9f test(mobile): E2E-FOLDER-005 v2
  - client-angular : 6ee39149 test(mss): E2E-FOLDER-005 v2
- Local build / test : ✓ api-mail, client-mobile (2 342), client-angular (Nx)
- Passe qualité (/simplify) — revue des quatre axes faite sur place, sans sous-agents (consigne du worker Orca) :
  - Applied & committed : api-mail : 1 fichier (34340055) — l'aplatissement de l'arbre du test d'intégration en une
    ligne ; écarté : retirer le `try/catch` de `ForgetFolderTreeAsync` (il protège un `finally` après un STORE déjà
    fait)
  - No change : client-mobile, client-angular (tests e2e seuls)
  - Skipped (contract/excluded) : dtos-mss, interop-cda, devops, psc-proxy-*
- DOD self-check : build et tests des trois dépôts ✓ ; intégration nominal + annuler + échec + mutation ✓ ; « traité »
  et « Vider » en nominal ✓ ; unitaires dont réconciliation partielle ✓ ; E2E-FOLDER-005 v2 au catalogue et dans les
  deux clients ✓ ; trou du filet rouge seul puis vert + consigne `conventions/e2e.md` ✓ ; E2E-FOLDER-006 établi ✓ ;
  `/e2e` à venir ; aucun log ajouté ne porte de donnée de santé (type d'exception et nombre seulement) ✓
- Green marked : client-mobile, client-angular, api-mail (`Tools/green/green.py`)
- Next step : /review task-532 --code

## Sonar log
- Serveur SonarQube 26.12 (`sonar.token`), analyse sur `fix/hpf-task-532-…` d'api-mail.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 %
- Phase 1 — Issues fixées : 1 (0 bug / 0 vuln / 1 smell / 0 hotspot) — CA1859, helper de test `ForgottenTreeAsync` déclaré `Task` pour rendre le `Task<bool>` de `RemoveAsync` (325f830a)
- Phase 1 — Tests ajoutés : 0 (couverture du new code déjà à 100 %)
- Phase 2 (legacy) : itérations 0 / 5 — non jouée (best-effort) : les issues ouvertes (11 bugs, 4 vulnérabilités, 9 smells) sont toutes antérieures à la task et hors de ses fichiers
- Phase 2 — Issues fixées : 0
- Phase 2 — Issues restantes : 24 (best-effort acceptance)
- Build / tests : ✓ green — 5 passes OpenCover vertes (388 / 4577 / 750 / 1461 / 1508) ; après le correctif CA1859, build Release + suite application (4577) verts
- Incident d'outillage : la passe d'intégration a été relancée deux fois (limite de temps de la tâche de fond, puis `pkill -f` qui tuait son propre shell) ; troisième passe verte en 24 min 45 s

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 100 % | 0 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97.4 % | 98.5 % | +1.1 pt |
| Duplication | 0.3 % | 0.3 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log
- client-angular : `nx affected -t lint --base=origin/feature/nova-mss-weda-integration --projects=tag:scope:mss` → projet affecté `mss-e2e` seul ; baseline 0 erreur, 50 avertissements, tous hors des lignes de la task (JSDoc des fichiers e2e existants).
- Itérations : 0 / 5 — rien à corriger, aucun commit, arbre inchangé (6ee39149) ; vert de /develop conservé.

## Lint mobile log
- client-mobile : `npm run lint` → « All files pass linting » (baseline = final, 0 erreur). Les deux fichiers de la task sont sous `e2e/`, hors du périmètre de `ng lint` (aucune config ESLint n'y porte).
- Itérations : 0 / 5 — rien à corriger, aucun commit (a399e9f8) ; vert de /develop conservé.

## E2E log

| Voie | Jouée / réutilisée | Mode | HEAD couverts | Durée | Code |
|---|---|---|---|---|---|
| mobile | jouée | both (montage commun) | api-mail 325f830a, client-mobile a399e9f8 | ≈ 3 min 45 s (montage ≈ 100 s) | 0 |
| angular | jouée | both (montage commun) | api-mail 325f830a, client-angular 6ee39149, client-mobile/e2e a399e9f8 | 3 min 45 s (montage 100 s, suite 124 s) | 0 |

Périmètre : `socle,E2E-FOLDER-005` (scope.txt identique dans les deux `*-lane.json`). Porte `gate` : code 0.

Socle + 1 scénario créé : E2E-FOLDER-005

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « dossiers — lire la Réception entière et annuler » (E2E-FOLDER-005)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-FOLDER-005 | 2 | headless | Tout marquer comme lu et annuler | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- Flaky E2E-FOLDER-005 (angular) : 1er essai rouge sur `socket hang up` du proxy de dev weda2 (port 4200) dans la préparation (`OtherDevice.mailByUid`), avant toute assertion de la pastille ; vert au 2e. Signature connue du montage commun, inscrite au registre des flaky de `conventions/e2e.md`.
- Démontage vérifié : ports 5052, 8100, 4200, 3993, 3465, 3143, 47399 libres, aucun conteneur `e2e-*` résiduel.
- Parcours touchés sans spec e2e modifié : aucun (seuls les specs e2e des deux clients changent).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `f1554f0b` ; client-mobile `a399e9f` ; client-angular `6ee39149`
- Relecteur : sous-agent `reviewer` (indépendant). Serena : utilisé (1 recherche) : `ApplyFolderFlagsAsync` n'a qu'un
  appelant hors tests, `FolderActionService.MutateAsync`. Le reste a été vérifié par `git grep`.
- `contract_impact.py check` :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact ;
  - client-angular : aucun impact.
- Règle 1b, comportement → test → preuve rouge :
  - non-lus à 0 → `FolderTree_AfterMarkReadAndUndo_…` → M1 (attendu 0, obtenu 3) ;
  - « Annuler » → même test. Il est rouge sous M1 en amont ; cette assertion, prise seule, n'est pas éprouvée ;
  - traité → `FolderTree_AfterMarkHandled_…` → M1 (attendu (3, 1), obtenu (6, 1)) ;
  - Vider → `FolderTree_AfterEmptyingTheTrash_…` → M1 (attendu (0, 0), obtenu (2, 2)) ;
  - refus → `FolderTree_RefusedFolderAction_…` : vert par construction ;
  - parcours weda2 → E2E-FOLDER-005 v2 : rouge joué seul sous M1, puis vert ;
  - parcours mobile → E2E-FOLDER-005 v2 : rouge sous M2, puis vert.
- Catalogue : E2E-FOLDER-005 v2. Les deux clients déclarent la version 2.
- Suggestions non bloquantes :
  - lire le `bool` que rend `IResilientCacheService.RemoveAsync`, qui rend `false` en cas de panne : aujourd'hui, un
    arbre resté en cache passe sans avertissement ;
  - affirmer le `problem+json` 404 du dossier inconnu dans le test du refus (aujourd'hui `IsSuccessStatusCode` seul) ;
  - un test de concurrence entre deux sessions de la même boîte : une lecture avant le STORE peut remettre en cache
    un arbre périmé. Le risque existait déjà, il est hors périmètre ;
  - le cache des tests d'intégration est un substitut qui imite Redis (`KeepInCache`), comme le faisait déjà un test
    de ce fichier.
- Arbitrage humain : aucun.

### Passage 2 (validation finale) — APPROVED

- Synchronisation (merge, jamais rebase) : api-mail et client-mobile ← `origin/develop`, client-angular ←
  `origin/feature/nova-mss-weda-integration` ; ces fusions apportent task-468 et task-469, déjà mergées. Aucun conflit.
  HEAD validés : api-mail `547ffe31`, client-mobile `e449ff1f`, client-angular `17ea95d6`.
- Build + tests rejoués sur le code fusionné (les marqueurs verts ne tenaient plus après la fusion) :
  - api-mail : build vert ; domain 388, infra 752, api 1483, integration 1528 (18 sautés), application 4630 (1 sauté) ;
  - client-mobile : build vert, suite verte ;
  - client-angular : `npm ci`, build et suite verts.
- Test instable antérieur à la task, hors de son diff :
  `MailClientSessionManagerCoverageTests.AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted_ReleasesItAndThrows`.
  - Il a été rouge une fois pendant la suite complète, avec l'erreur « No exception was thrown ».
  - Il passe 5 fois sur 5 joué seul, et la suite application rejouée est verte (4630).
  - Le fichier n'a pas changé depuis task-335.
  - Cause probable : `holder.Dispose()` remet le créneau SMTP au test en attente. Sous charge, la suite de ce test
    peut s'exécuter avant `cts.CancelAsync()`, et l'annulation n'est alors jamais observée. C'est une course dans le
    test lui-même, à corriger par une task dédiée.
- Relecteur : sous-agent `reviewer`, sur le diff postérieur à l'approbation (correctif Sonar CA1859 et fusions) :
  APPROVED, aucun bloquant.
  - Aucun code fusionné n'écrit de drapeau IMAP ni ne touche `RedisKeys.Folder.Metadata`.
  - `ImapService.FolderActions.cs` n'est touché par aucune des tasks fusionnées.
  - E2E-FOLDER-005 v2 n'est pas touché, et les deux identifiants nouveaux du catalogue n'entrent pas en collision.
  - Serena : non utilisé (0 recherche), repli `git grep` : aucun symbole commun entre les fusions et la task.
- `contract_impact.py check` après la fusion :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact (avertissement de lecture tolérante seulement) ;
  - client-angular : aucun impact (avertissement de lecture tolérante seulement).
- E2E : le `## E2E log` est vert (socle + E2E-FOLDER-005 v2, deux rapports exécutés, porte à 0). Il a été joué
  avant la fusion de task-468 et task-469 ; ces tasks avaient joué leurs propres parcours avant leur merge.
- DOD : tous les points sont vérifiés. Le rouge seul sous mutation, le vert, la cause d'E2E-FOLDER-006 et la ligne
  de `conventions/e2e.md` sont dans le `## Develop log`.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/405 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/151 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12519 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`
- Ordre de merge : api-mail d'abord, puis client-mobile et client-angular (même US, règle 11). Cette task porte `**Corrige la nuit**: 2026-12-15` : `/merge` l'accepte malgré la nuit rouge.

## Merged

- **Date** : 2026-12-15, `/merge task-532 --i-tested` (« force » demandé par l'humain).
- **Nuit e2e** : nuit du 2026-12-15 rouge (`E2E-FOLDER-005`) ; task-532 porte `**Corrige la nuit**: 2026-12-15`, la
  gate 2 ter la laisse passer. Le blocage de `/merge` ne se lève qu'à la prochaine nuit **verte**.
- **Gate 6 forcée — décision humaine du 2026-12-15** : `Client/Angular` portait une modification non commitée,
  `front/.claude/compact-log.txt` (une ligne de journal du hook de compactage de Claude Code, pas du code). Laissée
  telle quelle ; la synchronisation de la branche d'intégration ne touchait pas ce fichier.
- `api-mail` : `f7b7f2b2` (PR #405 mergée, squash)
- `client-mobile` : `f2a5b30` (PR #151 mergée, squash)
- `client-angular` : PR 12519 complétée (squash) dans `feature/nova-mss-weda-integration`, `acfe0348`
- CI `develop` : verte — api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49650555246 ; client-mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49650589492
