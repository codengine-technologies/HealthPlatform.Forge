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

- [ ] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] Test d'intégration de bout en bout pour `POST /mail/folder-actions` suivi de `GET /mail/folders` sans `refresh`,
      après un premier `GET /mail/folders` qui a mis l'arbre en cache :
  - « tout marquer comme lu » sur la Réception → `unreadCount` de la Réception vaut 0 dans la réponse réelle ;
  - « Annuler » → `unreadCount` revient au nombre d'avant ;
  - cas d'échec : action refusée (dossier inconnu ou droit manquant) → l'arbre et ses compteurs sont inchangés ;
  - vu rouge sur le code d'avant le correctif, ou par mutation (règle 1b).
- [ ] Même preuve, au moins en cas nominal, pour « Tout marquer comme traité » (compteur à traiter) et « Vider la
      Corbeille » (compteur de la Corbeille)
- [ ] Tests unitaires de l'invalidation, y compris quand la réconciliation échoue en partie
- [ ] Scénario E2E-FOLDER-005 versionné (v2) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il
      est requis :
  - attendu v2 : la pastille tombe à zéro alors que la liste des dossiers était chargée avant le geste ;
  - clients : mobile requis, angular requis.
- [ ] Trou du filet : E2E-FOLDER-005 v2 prouvé rouge **joué seul** sur le bug non corrigé (voie Angular au moins),
      puis vert sur le correctif. Une ligne est ajoutée dans `conventions/e2e.md` : un scénario dont l'état initial
      dépend d'un cache doit charger ce cache avant le geste.
- [ ] E2E-FOLDER-006 : cause établie et consignée dans le `## Develop log`. Il est durci et monté de version s'il
      partage la cause.
- [ ] `/e2e` vert sur les deux clients : socle et scénarios montés de version
- [ ] Aucune donnée de santé dans les logs ajoutés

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
| **Total cycle** | | **55 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
