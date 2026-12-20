# todo-task-476.md — Mobile : une liste montre ce qui existe, une panne se voit

**Repos**: client-mobile, api-mail
**Couloir**: forge-4
**Reprises**: 2
**Synchronisations**: 1
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13. Porte le seul constat
classé **critique** côté mobile (recherche puis retour).

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agent « bugs mobile »). La recherche qui écrit dans l'état de la
> boîte de réception et la recherche de patients morte après une erreur ont été relues dans le code par
> l'orchestrateur le 2026-11-13. Le constat critique repose sur la lecture du code Ionic 8.8.12 : à reproduire sur
> appareil.
>
> **api-mail** n'est listé que pour le catalogue des scénarios e2e (`Api/Mail/e2e/scenarios.yml`).

## Ce qui est établi

Lecture du code au 2026-11-13 (`Client/Mobile/src/app`) :

- **Recherche puis retour.** `mail-search/mail-search.page.ts:49-70` écrit dans l'état partagé de la boîte de réception
  (`state.setSearchActive(true)`, `state.setEmails(emails)` ; `onSearchCleared` fait `setEmails([])`). La remise en état
  n'est que dans `inbox/inbox.page.ts:200-203` (`ionViewWillEnter`). `/mail-search` est poussée dans l'outlet racine ;
  au retour, l'outlet des onglets réactive la même vue et `StackController.transition` sort sur
  `leavingView === enteringView` : `ionViewWillEnter` de la page d'onglet ne se rejoue pas (le commentaire
  `inbox.page.ts:159-163` décrit déjà ce comportement pour la bascule). `hasMore` reste faux
  (`mail-state.service.ts:223-225`), `loadNextPage` sort aussitôt (`inbox.page.ts:484`). Écran : les résultats de
  recherche sous le titre du dossier, puis « Aucun mail dans ce répertoire » et « Fin de la liste » dans **tous** les
  dossiers, jusqu'à un aller-retour d'onglet. Même cause : `home/home.page.ts:65-76` ne recharge pas le tableau de bord
  au retour d'un mail ouvert depuis un widget.
- **Changement de dossier rapide.** `inbox.page.ts:103-111` lance `loadEmailsForFolder` sans annulation ; `:374-437` ne
  garde que la génération de boîte (`isStale`). `currentTagCode` est posé avant l'`await` (`:395`) ; la réponse lente
  d'INBOX, arrivée après celle d'un petit dossier, impose sa liste sous le titre du second ; si l'un est une étiquette,
  `getMailsByTag(étiquette de B, UID de A)` peut partir.
- **Recherche de patients.** `features/patient/components/patient-search/patient-search.component.ts:58-61` : le
  `catchError` est hors du `switchMap` ; à la première erreur, le flux se termine, plus rien n'écoute la saisie
  jusqu'au redémarrage (l'onglet est gardé vivant). `loadInitialPatients()` (`:113-122`) n'est pas annulé par une
  recherche.
- **Fiche patient.** `features/patient/components/patient-timeline/patient-timeline.component.ts:297`, `:312` :
  `catchError(() => of(vide))` affiche « Aucun document » pendant une coupure ; `:335-349` avance `currentPage` même
  sur échec : la page en échec est sautée pour de bon.
- **Assistant IA.** `features/mail/components/ai-chat/ai-chat.component.ts:116-160` : `createConversation` souscrit
  sans annulation ; `reset()` (`:462-475`) n'annule que le flux de réponse. Deux créations en vol (patient X, puis
  patient Y) : les deux résumés s'empilent, `conversationId` est celui de la dernière réponse ; les questions sur Y
  peuvent recevoir des réponses tirées des documents de X.
- **Temps réel.** `core/services/mail-events-stream.service.ts:84-129` et `notification-stream.service.ts:68-104` :
  aucun `onerror`, aucun écouteur de reprise d'application ni de réseau dans `src/app`. Après une veille, si la
  reconnexion automatique d'`EventSource` est refusée (jeton figé dans l'URL et expiré), le flux est fermé pour de bon ;
  les événements manqués ne sont jamais rattrapés.
- **Recherche de mails.** `features/mail/components/mail-search/mail-search.component.ts:130-137`, `:267-282` :
  `debounceTime` puis `subscribe`, sans `switchMap` ; `mail-search.page.ts:49-63` second étage non gardé. Le retour du
  détail restaure `lastResultEmails` (`:40-47`), copie d'avant la lecture ou la suppression. La puce « Aujourd'hui »
  envoie « maintenant − 24 h » (`mail-search.component.ts:328-330`).
- **Écritures liées à la vie de l'écran.** `features/mail/components/mail-detail/mail-detail.component.ts:164`
  (marquage lu), `:462-464` (accusé de lecture), `:884-886` et `:913-915` (étiquettes) : `takeUntilDestroyed` ; quitter
  l'écran annule la requête, sans retour arrière ni message.
- **Suppression différée.** `features/mail/services/mail-pending-delete.service.ts:168-174` :
  `catchError(() => of(undefined))` avale l'échec ; `undo()` (`:93-107`) appelle `state.addMailToList(mail)`, qui ne
  vérifie pas le dossier affiché (`mail-state.service.ts:410-414`) ; un rafraîchissement dans les 6 s fait revenir le
  mail encore présent côté serveur, puis il est supprimé : ligne fantôme.
- **Puce « Bio à acquitter ».** `inbox.page.ts:388` remet le filtre à `null` à chaque chargement ;
  `inbox-biology-ack-chip.component.ts:101-110` ne s'éteint que si le dossier change. Puce active, liste non filtrée ;
  `bioAckAutoActivate` n'est jamais remis à `false` : un second lien depuis l'accueil ne l'active pas.
- **Divers.** `patient-timeline.component.ts:460-485` : « Aujourd'hui » = moins de 24 h ; `inbox.page.ts:561-585` : si
  `getFolders()` échoue dans `onFolderGone`, le rafraîchissement ne se termine jamais ;
  `mail-list.component.html:19,27,33,141` : `track mail.uid` alors que l'identité est (dossier, UID) ;
  `core/utils/http-error.util.ts:98-108` : un statut 0 (requête jamais partie, sans réseau) est dit « peut-être parti »
  et bloque « Envoyer ».

## Objective

Sur mobile, réseau instable compris, la liste affichée est celle du dossier et de la boîte choisis ; une panne ne se
fait jamais passer pour « rien » ; une action n'est ni perdue ni appliquée ailleurs.

Règles :

1. **La recherche a sa propre liste** et ne touche jamais l'état de la boîte de réception. Une page d'onglet ne compte
   jamais sur `ionViewWillEnter` au retour d'une page poussée dans l'outlet racine (accueil compris).
2. **Toute réponse est vérifiée contre ce qui est encore affiché** avant d'être appliquée : dossier (séquence de
   chargement, `currentTagCode` et `currentFolderPath` posés ensemble après le contrôle), conversation IA, requête de
   recherche, génération de boîte.
3. **Une panne s'affiche « Indisponible — Réessayer »** (fiche patient, recherche de patients) ; une page n'avance que
   sur succès ; une erreur ne termine jamais un flux de saisie.
4. **Temps réel.** À la reprise de l'application et après une coupure, le flux est rouvert avec le jeton courant, puis
   le dossier affiché et les compteurs sont relus.
5. **Une écriture ne dépend pas de la vie de l'écran** (marquage lu, accusé de lecture, étiquettes) : elle est portée
   par un service racine, avec retour arrière et message en cas d'échec.
6. **Suppression différée.** Un échec réinsère le mail et le signale ; le lot en attente est soldé ou annulé au
   changement de dossier et au rafraîchissement ; une réinsertion n'a lieu que si le dossier du mail est celui affiché.
7. **Puce « Bio à acquitter ».** Son état actif a une seule source (l'état de la liste) ; chaque lien depuis l'accueil
   l'active.
8. **Divers.** « Aujourd'hui » vaut depuis minuit (recherche, frise) ; un rafraîchissement se termine toujours ; les
   listes sont suivies par (dossier, UID) ; un statut 0 sans réseau vaut « non parti ».

### Hors périmètre

- Les états « Indisponible » de la tuile et de la puce de biologie, la frise de biologie : task-467.
- La fenêtre de rattachement patient : task-468. La rédaction (brouillons, signatures, favoris) : task-469.
- Le jeton dans l'URL du flux : restreint côté serveur par task-471.

## Definition of Done

- [ ] Tests de composant et de service, vus rouges par mutation :
      - recherche puis retour : la boîte de réception garde son dossier, sa liste et son défilement ; l'accueil se
        recharge au retour d'un mail ;
      - deux changements de dossier rapides : la liste correspond au dossier sélectionné ;
      - recherche de patients vivante après une erreur ; chargement initial annulé par la recherche ;
      - fiche patient : état « Indisponible », page non sautée ;
      - assistant IA : la conversation d'un autre mail est ignorée ;
      - flux rouvert à la reprise de l'application, dossier relu ;
      - recherche de mails dans l'ordre de la saisie ; retour du détail sur l'état vivant ;
      - écritures du détail qui survivent à la destruction de la page, retour arrière sur échec ;
      - suppression différée : échec signalé, annulation dans le bon dossier, lot soldé au changement de dossier ;
      - puce « Bio à acquitter » : état unique, second lien qui l'active ;
      - « Aujourd'hui » depuis minuit ; rafraîchissement terminé sur échec ; statut 0.
- [ ] **Scénario e2e** `E2E-SEARCH-015` v1 ajouté à `Api/Mail/e2e/scenarios.yml` : « rechercher puis revenir : la boîte
      de réception retrouve son dossier et charge la suite au défilement ». Mobile requis ; angular **non-applicable** —
      sur le web, la recherche s'affiche dans la liste elle-même, sans page à quitter.
- [ ] Trou du filet : scénario `E2E-SEARCH-015` prouvé rouge sur le code non corrigé, ligne ajoutée dans
      `conventions/e2e.md`.
- [ ] Prévention (règle d'or) : `conventions/angular.md` — « une page d'onglet Ionic ne recharge jamais son état dans
      `ionViewWillEnter` au retour d'une page poussée » ; « une réponse se vérifie contre l'objet encore affiché » ;
      « jamais de `catchError` hors du `switchMap` d'un flux de saisie » ; « une écriture ne se lie jamais à la vie
      d'une page ».
- [ ] Aucune donnée de santé dans `console.*` ; `data-testid` sur chaque élément interactif ajouté.
- [ ] Build et tests verts : client-mobile (`npm run build`, `npm test -- --watch=false --browsers=ChromeHeadless`),
      lint.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et le mobile (`cd Client/Mobile && npm start`, ou
   l'APK de dev sur appareil).
2. Ouvrir la loupe, rechercher « potassium », revenir : la boîte de réception affiche son dossier et charge la suite au
   défilement ; changer de dossier : la liste est juste.
3. Toucher INBOX puis aussitôt un petit dossier : la liste correspond au titre.
4. Passer en mode avion, rechercher un patient (échec affiché), rétablir le réseau, rechercher à nouveau : résultats.
5. Ouvrir une fiche patient en mode avion : « Indisponible — Réessayer », jamais « Aucun document ».
6. Verrouiller le téléphone dix minutes, injecter un mail, déverrouiller : le mail apparaît et la notification arrive.
7. Supprimer un mail, ouvrir un autre dossier dans les 6 s, toucher « Annuler » : le mail revient dans son dossier
   d'origine, pas dans celui affiché.
8. Depuis l'accueil, toucher « Bio à acquitter » deux fois de suite (retour entre les deux) : la puce est active et la
   liste filtrée les deux fois.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — fiabilité de l'affichage mobile
- **Vague Ségur** : hors Ségur — correctif de fiabilité
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée — PSC (e-CPS) CIBA, eIDAS substantiel ; flux rouverts avec le jeton courant
- **Habilitations** : aucune donnée d'une boîte, d'un dossier ou d'un patient affichée sous un autre (règle 14)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : inchangé côté serveur ; une écriture n'est plus annulée en quittant l'écran, sa trace aboutit
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable — aucune donnée de santé persistée sur l'appareil
- **AIPD / impact RGPD** : inchangée

## Branches
> **Pré-flight** : bascule de `client-angular` chore/hpf-task-536-journal-de-compaction-hors-des-depots-de (task-536 en done-) → feature/nova-mss-weda-integration @2294a849.

- `client-mobile` (pushed) : fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe
- `api-mail` (pushed) : fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe

## Develop log

**Serena** : non utilisé (client-mobile n'a pas de serveur Serena ; recherche par `grep`).
**Contrats (4c)** : `contract_impact.py check` — aucun impact (api-mail ne change que le catalogue e2e).

### client-mobile — `fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe`
- `583ff0d` correctif, `44e0457` passe qualité. Build vert, suite complète **2423/2423**, ESLint 0 erreur sur les fichiers touchés, vert marqué.
- Écart de numéro : la DoD nomme `E2E-SEARCH-015`, déjà pris au catalogue par task-485 (« Le détail surligne ce qui a été cherché »). Le scénario de cette task est **`E2E-SEARCH-016` v1**, premier numéro libre sur toutes les branches d'api-mail.
- **E2E-SEARCH-016** (mobile requis, Angular non-applicable) : backend monté par `run.mjs --serve-only`, puis `playwright --grep E2E-SEARCH-016`. Vert sur le correctif, puis **rouge sur le code d'avant** (`src/` remis à `origin/develop`, spec gardée) : « la boîte de réception retrouve tous ses messages », attendu 19, reçu 1. Revert, vert de nouveau.
- **Preuves rouges par mutation** (Karma `--include` sur la spec visée ; chaque défaut réinjecté, puis restauré) :

| # | Mutation | Spec rouge |
|---|---|---|
| M1 | `switchMap` → `mergeMap` dans la recherche de mails | 2 tests (ordre de la saisie, effacement en vol) |
| M2 | « Aujourd'hui » sans `setHours(0,0,0,0)` | minuit local |
| M3 | garde de séquence retirée dans la page de recherche | recherche dépassée |
| M4 | `outdatePaging()` retiré du chargement de dossier | deux changements rapides de dossier |
| M5 | lot en attente non soldé avant relecture | ligne fantôme |
| M6b | panne de `getFolders` dans `onFolderGone` relancée | rafraîchissement terminé sur panne |
| M6c | M6b + `complete()` hors du `finally` | même test (le rafraîchissement ne finit plus) |
| M7 | relecture à la réouverture du flux débranchée | relecture compteurs + dossier |
| M8 | échec de suppression non réinséré | échec réinséré et signalé |
| M9b | réinsertion sans garde de liste | 2 tests (annulation dans un autre dossier, échec après changement de dossier) |
| M10 | `catchError` retiré de la requête patient | 2 tests (recherche vivante après panne) |
| M11 | page suivante en échec non signalée | frise « page suivante indisponible » |
| M12b | jours du calendrier remplacés par 24 h glissantes | « Aujourd'hui » / « Hier » |
| M13d | création IA non annulée par `reset()` | 2 tests (autre mail, assistant fermé) |
| M14 / M16 | flux mail / notifications non rouverts à la reprise | 1 test chacun |
| M15 / M17 | pas de relance après fermeture définitive | 1 test chacun |
| M18 | accueil non relu au retour d'un mail | retour d'onglet |
| M19 | `runDetached` lié à l'abonnement de l'écran | 4 tests du détail (étiquettes, lu, accusé) |
| M20 | second lien « Bio à acquitter » sans nouvelle demande | second lien |
| M21 | `filterActive` sans effet | état de la puce suit la liste |
| M22 | statut 0 hors ligne compté « peut-être parti » | statut 0 hors ligne |

  Mutations restées vertes, et ce qui en a été tiré : M6 (le `finally` seul : le test affirme le correctif d'`onFolderGone`, d'où M6b/M6c) ; M9 (`get === époque` ≡ `has` : l'époque était redondante, remplacée par un `Set` en passe qualité) ; M12 (mutait l'appelant, pas la fonction testée, d'où M12b) ; M13/M13c (`request() !== req` et l'annulation dans `createConversation` étaient du code mort : `openFor` passe par `reset()`, qui annule ; retirés).
- **Passe qualité** (`/simplify`, 4 relectures) — appliqué :
  - les époques remplacées par des `Set` et deux helpers `removeListed` / `reinsertListed` (une seule passe) ;
  - `calendarDays` partagé dans `core/utils/local-date.util.ts`, réutilisé par la frise et `treatment-ring-aging` ;
  - `EventSource.CLOSED` au lieu d'une constante recopiée ;
  - relecture des compteurs et du dossier en parallèle après une coupure ;
  - la recherche vide n'est plus recopiée à chaque mise à jour de la liste ;
  - le commentaire de la puce dit qui fait foi.

  Re-validation : build et 2423/2423 tests verts.

  Écarté, pour `/review` :
  - le copier-coller de reconnexion entre les deux services de flux (≈ 50 lignes ; un helper `ReconnectingEventSource` est le bon pas suivant) ;
  - `runDetached` porté par chaque appel plutôt que par `MailActionsService` ;
  - les `source()` dispersés dans `mail-list` ;
  - une reprise de l'app rouvre aussi un flux encore ouvert (choix délibéré : le jeton de l'URL a pu expirer pendant la veille, et des évènements être manqués).
- **À juger par `/review`** :
  - `isDeliveryUncertain` lit `navigator.onLine` au moment de l'erreur. Une coupure de réseau **pendant** un envoi peut alors lire « non parti » alors que le message est peut-être parti. L'alternative est de vérifier le réseau avant d'envoyer, chez les quatre appelants.
- **Conflit DoD / Manual Test Plan, pour l'humain** : l'étape 7 attend qu'« Annuler », touché après un changement de dossier, rende le mail à son dossier. La DoD (« lot soldé au changement de dossier ») est appliquée : le changement de dossier solde la suppression en attente avant de relire, et « Annuler » ne ramène plus rien ensuite. L'Objectif 6 admet les deux (« soldé ou annulé »).
- Taille : 43 fichiers sur le correctif, au-delà de la cible d'environ 30 (règle 5). Les specs en font plus de la moitié ; la DoD impose une preuve par point.

### api-mail — même branche
- `8a810759` : entrée `E2E-SEARCH-016` du catalogue. `ScenarioCatalogTests` 19/19 ; build et suite complète d'api-mail rejoués avant le push.

### Plan de contrôle
- `conventions/angular.md` : deux nouvelles entrées (`onglet-ionic-au-retour-d-une-page-poussee`, `catcherror-dans-le-switchmap`). Récidives comptées sur `reponse-verifiee-contre-l-objet-affiche` (alias `reponse-d-un-contexte-depasse`, cité par le code sans entrée), `panne-jamais-rendue-comme-vide` et `desabonnement-annule-un-envoi`.
- `conventions/e2e.md` : ligne « Trous du filet » pour E2E-SEARCH-016.

### Reprise 1 après /review

`a6e6a98` (client-mobile). Build vert, suite complète **2432/2432**, ESLint 0 erreur, vert marqué. api-mail inchangé.

- **B1** — la relecture après une coupure ne recharge plus le dossier. `resyncAfterCut` relit les compteurs ; `mergeShownFolder` relit les UID du dossier affiché. `MailStateService.mergeFolderUids` retire les disparus, charge seulement les nouveaux de la partie déjà défilée, et garde le curseur. Une vue filtrée (puce, portée de l'accueil) ou paginée par le serveur ne relit que ses compteurs. Aucune suppression en attente n'est soldée.
  - Tests (`inbox.page.spec.ts`, « la relecture après une coupure garde les choix de la personne ») : pages gardées et nouveau message ajouté ; message supprimé ailleurs retiré sans rechargement ; filtre « Bio à acquitter » gardé ; suppression en attente laissée dans sa fenêtre d'annulation.
  - Preuve : **R1a** (relecture par `loadEmailsForFolder`, le code du passage 1) → les 4 rouges. **R1b** est resté vert : l'exclusion des retraits en attente dans `mergeFolderUids` était du code mort (un message retiré était chargé, donc connu), retirée.
- **B2** — la demande « Bio à acquitter » repasse à 0 une fois servie (`onBioFilterChanged` avec une liste) et au changement de boîte (`reloadForNewMailbox`).
  - Tests : « une demande servie ne se rejoue pas sur une puce recréée », « une demande ne suit pas un changement de boîte ».
  - Preuves : **R2a** et **R2b**, 1 rouge chacune.
- **B3** — `isDeliveryUncertain` ne lit plus `navigator.onLine`. `sendWhenOnline` (dans `http-error.util.ts`, appelé par `sendMail`, `sendDraft` et `sendPendingEmail`) refuse l'envoi **avant** la requête quand l'appareil se sait hors ligne, avec l'erreur typée `notSentOffline`. Seule celle-ci vaut « non parti » (« Pas de réseau : le message n'est pas parti. »), et « Envoyer » reste ouvert. Un statut 0 reçu après le départ reste « peut-être parti », même hors ligne. Les messages prêts à partir disent la même chose.
  - Preuves : **R3a** (classifieur du passage 1, `navigator.onLine`) → 2 rouges ; **R3b** (envoi parti même hors ligne) → 1 rouge.
- **Preuves manquantes du passage 1** :
  - **S1** : `mergeMap` au lieu de `switchMap` dans la recherche de patients → « a search cancels the initial load » rouge ;
  - **S2** : première page de la fiche en panne rendue comme vide → « says Indisponible — Réessayer » rouge ;
  - **S3** : geste non reporté sur les résultats de recherche → « keeps the live state of a result » rouge.
- `conventions/angular.md` : la récidive de `reponse-verifiee-contre-l-objet-affiche` cite M9b et M13d, et des `Set`.
- Auto-contrôle du correctif : ~~les quatre appelants d'un envoi passent par `sendWhenOnline`~~ — **faux, corrigé en reprise 2** : la conversation envoie par `replyToConversation`, qui n'était pas enveloppé (N3) ; leur classement ne change qu'avec `notSentOffline`. `mergeFolderUids` n'avance pas `pagingSeq` : une page suivante en vol s'ajoute, sans doublon (`appendEmails` dédoublonne).

### Reprise 2 après /review

`4512099` (client-mobile). Build vert, suite complète **2441/2441**, ESLint 0 erreur, vert marqué.

- **N1** — `applyFolderMerge` retire toujours les disparus, même quand plus rien de chargé n'existe. Test « a folder emptied elsewhere during the cut empties the list ». Preuve **Q1** (retrait sauté) : 2 rouges, celui-ci et « removes a mail deleted elsewhere ».
- **N2** — la relecture est coupée en deux temps : `planFolderMerge` (UID à charger, sans rien changer), puis `applyFolderMerge` après le chargement réussi. Un échec n'applique rien. Test « a failed load keeps nothing half applied: the next reread brings the new mail ». Preuve **Q2** (application avant le chargement, le code de la reprise 1) : rouge.
- **N3** — `replyToConversation` passe par `sendWhenOnline`.
  - Tests de service : hors ligne, aucune requête et erreur `notSentOffline` pour `sendMail`, `sendDraft`, `sendPendingEmail` et `replyToConversation`. Preuve **Q4** (réponse sans enveloppe) : rouge.
  - Test de page : « offline, a reply that never left says so and keeps « Réessayer » ». Preuve **Q6** (le classifieur ignore `notSentOffline`) : rouge.
- Suggestions retenues :
  - chargement de l'arriéré par lots de `PAGE_SIZE` : test « loads a long backlog by pages », preuve **Q3** rouge ;
  - relecture ignorée sur les brouillons et pendant un chargement de dossier ;
  - la puce ne se relit plus sur le seul retour du filtre ou d'une demande servie : test « the filter state coming back… reads nothing again », preuve **Q5** rouge.
- Auto-contrôle : `mergeFolderUids` n'a plus d'appelant (remplacé). Les envois, eux, passent tous par `sendMail`, `sendDraft`, `sendPendingEmail` ou `replyToConversation` (vérifié par `grep` de `this.http.post` vers `send`/`reply` dans `mss-api.service.ts`).

### Synchronisation 1 (avec develop, `/develop --synchro`, 2026-12-16)

Périmètre : la fusion seule. Ni correctif, ni passe qualité. `**Reprises**` inchangé.

#### client-mobile
- tête avant fusion : `4512099ff2af4dd6b6e018c5456b119659b7a2c2`
- base avant fusion : `d27c66d65c8df42762c92abb5e025448b073afcf`
- fusion : `ed3ee01a51f9781650ef7d01b02129337139aecc` (`git merge --no-ff origin/develop`, poussée)
- Apporté par develop : `e822257` task-471, `7a61e39` task-535, `8b7e7f4` task-537, `2bad132` task-538, `2c1bc22` task-488.
- Conflits et résolution :
  - `mail-events-stream.service.ts`, `notification-stream.service.ts` : les deux côtés gardés. La relance par jeton
    frais de task-471 (`sessionRefresh.bindStream`, `onerror` / `onopen`, réouverture au changement de jeton) est
    enregistrée **avant** les écouteurs `error` / `open` de task-476 (relance après 5 s, `reopened$`). Un vrai
    EventSource sert les gestionnaires dans l'ordre d'enregistrement : si task-471 ferme le flux pour un jeton frais,
    `this.eventSource !== es` et task-476 ne relance rien ; sinon (flux jamais servi, jeton valide), task-476 relance.
  - Specs des deux flux : le faux EventSource sert désormais `error` et `open` **dans l'ordre d'enregistrement**
    (gestionnaire à sa première affectation, puis chaque écouteur) au lieu de deux méthodes `fail` / `open` en double.
    Les tests de task-476 changent le jeton par la session de test de task-471 (`FakeStreamSession`,
    `testSession`). Nouveau test par flux : « un 401 après un flux servi : un seul jeton frais, pas de seconde
    réouverture, l'écran relit ». Preuve par mutation : ordre d'enregistrement inversé dans les deux services → 4
    échecs dont ces deux tests ; restauré, vert. (Avec l'ancien faux, la même mutation restait verte.)
  - `patient-search.component.ts` : version de task-538, sur-ensemble de task-476 (flux unique `load$`, erreur rendue
    dans le `switchMap`, « Indisponible — Réessayer », recherche qui abandonne le chargement initial) plus le seuil de
    deux lettres et son `distinctUntilChanged`. Commentaire crédité aux deux tasks.
  - `patient-search.component.spec.ts` : tests des deux côtés gardés ; « keeps listening to the input after a failed
    search » (task-476) a pour double exact « keeps searching after a failed search » (task-538), seule cette
    dernière est gardée.
- Retouches de code hors combinaison : aucune.
- Build `npm run build` vert (24 s) ; suite complète 2 497 / 2 497 (79 s) ; lint : 0 erreur. Vert marqué (`ed3ee01a`).

#### api-mail
- tête avant fusion : `8a810759149837b4965dfd96fce4da259bb1fa70`
- base avant fusion : `6c69f5c6e4b795075237661f78085d376d130524`
- fusion : `84384e4618e44474e6018235d70ba3e412f027ce` (`git merge --no-ff origin/develop`, sans conflit, poussée).
  D'abord laissée de côté (le passage 4 disait la PR #411 sans conflit) : `contract_impact.py check` lisait alors
  comme « retirés » une route et des en-têtes que develop venait d'ajouter (branche en retard de 6 commits). Le
  point 3 du mode synchronisation fusionne tout dépôt de la task qui n'est pas à jour ; corrigé avant la revue.
- Après fusion, `git diff origin/develop` ne porte que l'entrée `E2E-SEARCH-016` v1 du catalogue (identifiant unique).
- Build vert (0 avertissement). Suite complète : domain 389, infrastructure 757, api 1 493, intégration 1 555 (18
  ignorés) verts ; application 4 664 / 4 666 avec **un échec** dans le passage complet (nom non retenu par le
  filtre de sortie), non reproduit sur trois passages isolés (4 665 / 4 666, 1 ignoré, 30 à 33 s). Aucun code C#
  ne diffère de develop. **Vert non marqué** : `/review` rejouera build et suite.

## Sonar log

Sonar : skipped — aucun fichier analysé par Sonar (api-mail ne change que `e2e/scenarios.yml`, règle du 2026-11-19). Pas de KPI : la PR api-mail le dit.

### Synchronisation 1

Analyse non rejouée : la fusion `84384e46` est le seul code nouveau d'api-mail depuis `8a810759`
(`git rev-list --no-merges HEAD ^8a810759 ^origin/develop` → 0), et api-mail ne change toujours que le catalogue YAML.

## Lint log

`/lint-angular` : skipped — client-angular non touché.

## Lint mobile log

`npm run lint` (ng lint) : **0 erreur, 0 avertissement** au premier passage (« All files pass linting »). Aucune itération, aucun commit. Le vert de `/develop` (`4512099`) reste valable.


### Synchronisation 1

Sur la fusion `ed3ee01` : 0 erreur, 0 itération, aucun correctif ; vert de /develop toujours valide.

## E2E log

Socle + 1 scénario créé + 7 apportés par la synchronisation — E2E-SEARCH-016 ; E2E-ATTACH-002, E2E-BIO-002,
E2E-BIO-008, E2E-PATIENT-006, E2E-QUOTE-001, E2E-QUOTE-002, E2E-QUOTE-003 (`--since-base 6c69f5c6`, montage commun).
Rejoué après la synchronisation 1 ; le passage précédent (socle + E2E-SEARCH-016, vert) est remplacé.

| Voie | Joué | Code | Durée | Dépôts (HEAD) |
|---|---|---|---|---|
| mobile | joué | 0 | 288 s | api-mail 84384e46, client-mobile ed3ee01a |
| angular | joué | 0 | 285 s | api-mail 84384e46, client-angular caa9946e |

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-PATIENT-006 | 1 | headless | Une seule lettre ne lance pas la recherche de patients, deux lettres la lancent | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-002 | 2 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-008 | 2 | headless | Un résultat hors échelle signalé par le laboratoire apparaît dans les anormaux et à acquitter | ✅ | ✅ |
| E2E-SEARCH-016 | 1 | headless | Rechercher puis revenir rend la boîte de réception entière | — | ✅ |
| E2E-ATTACH-002 | 1 | headless | Lire le fichier HPRIM joint à un message | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-QUOTE-001 | 1 | headless | Une réponse ne cite que le texte propre du message auquel on répond | ✅ | ✅ |
| E2E-QUOTE-002 | 1 | headless | Vers un confrère absent de l'échange, la citation est retirée, puis remise à la demande | ✅ | ✅ |
| E2E-QUOTE-003 | 1 | headless | Dans la vue chat, décocher « Inclure le message d'origine » envoie une réponse sans citation | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

Flaky : aucun. Quarantaine : aucune. Divergence ouverte : aucune.
Démontage : complet (aucun conteneur e2e résiduel).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : indisponible (client-mobile n'a pas de serveur Serena, api-mail ne change que du YAML), repli git grep.

**Contrats (4c)** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.

**Règle 1b / DoD e2e** : E2E-SEARCH-016 v1 au catalogue (diff api-mail), déclaré `scenario('E2E-SEARCH-016', 1)` côté mobile, rouge sur le code d'avant (19 attendus, 1 reçu). api-mail ne change aucun endpoint.

#### À corriger par la reprise
- **B1** — `inbox.page.ts` `resyncAfterCut` : chaque retour au premier plan (`visibilitychange`, `online`) et chaque reconnexion rouvrent les flux, puis relancent `loadEmailsForFolder`. Cela solde la suppression en attente (« Annuler » coupé), éteint le filtre « Bio à acquitter » et la portée de l'accueil, et repart de la page 1. Correctif attendu : la relecture après coupure garde ce que la personne a choisi (filtre, portée, pages chargées, fenêtre d'annulation), et un test le prouve, vu rouge.
- **B2** — `bioAckAutoActivate` ne revient jamais à 0 : une puce recréée (changement de boîte, retour d'une vue étiquette ou « À traiter ») revoit une demande > 0 et s'active seule. Correctif attendu : une demande se consomme une seule fois (remise à 0 au changement de boîte, ou numéro consommé), et un test « boîte changée après un lien : puce éteinte », vu rouge.
- **B3** — `http-error.util.ts` `isDeliveryUncertain` lit `navigator.onLine` au moment de l'erreur. Une coupure pendant l'envoi peut lire « non parti » sur un message peut-être parti, d'où un double envoi (task-376). Correctif attendu : l'état hors ligne est noté avant l'envoi, et seule une requête partie hors ligne vaut « non parti » ; un test « coupure pendant l'envoi : peut-être parti », vu rouge.
- Dans la même passe (suggestions du relecteur) :
  - consigner les preuves rouges de « une recherche annule le chargement initial des patients », de « fiche patient Indisponible sur la première page » et de « retour du détail sur l'état vivant » ;
  - corriger la récidive de `conventions/angular.md` (M9b et M13d, des `Set` au lieu d'époques).

#### Arbitrage humain
- Aucun bloquant. Pour la PR : l'étape 7 du Manual Test Plan (« Annuler » après un changement de dossier) contredit la DoD (« lot soldé au changement de dossier ») ; la forge applique la DoD.

#### Suggestions (non bloquantes)
- E2E-SEARCH-016 n'exerce pas la pagination (19 messages pour des pages de 30) : seuls les tests unitaires couvrent « charge la suite au défilement », à dire dans la PR.
- Défaut antérieur : `applyHandling` et `applyAssignment` retirent aussi la ligne des résultats de recherche quand le dossier est filtré « À traiter » ou « Pour moi ».
- Le détail ne cherche son message en cache que dans `emails()`, pas dans `searchResults()` : un appel en plus.
- La relance des flux toutes les 5 s n'a pas de délai croissant.
- 45 fichiers pour une cible d'environ 30 (règle 5) : justifié dans le Develop log.

### Passage 2 (revue anticipée, après reprise 1) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : indisponible (client-mobile n'a pas de serveur Serena), repli git grep. Contrats (4c) : api-mcp, client-mobile et client-angular, aucun impact.

B1, B2 et B3 sont corrigés, chacun prouvé rouge (R1a, R2a/R2b, R3a/R3b), et S1 à S3 sont consignés. Aucune récidive. Le diff de la reprise introduit trois défauts.

#### À corriger par la reprise
- **N1** — `mergeFolderUids` : quand aucun message chargé n'existe plus (dossier vidé ailleurs), la sortie anticipée saute le retrait des disparus. Les lignes fantômes restent. Correctif : retirer les disparus dans les deux branches, et le prouver par un test « dossier vidé ailleurs : la liste se vide », vu rouge.
- **N2** — `mergeFolderUids` avance curseur et `pagedUids` avant `getEmails`. Un échec de chargement perd alors les nouveaux messages : ni la relecture suivante ni le défilement ne les chargent. Correctif : n'avancer qu'après succès, ou revenir en arrière sur échec. Test « échec puis relecture suivante : le message apparaît », vu rouge.
- **N3** — `replyToConversation` n'est pas enveloppé par `sendWhenOnline`. Une réponse hors ligne dans une conversation est dite « peut-être parti », sans « Réessayer », et son texte est perdu. Correctif : l'envelopper, ajouter un test hors ligne (aucune requête, « Réessayer » ouvert) vu rouge, et corriger la phrase du Develop log.
- Dans la même passe (suggestions retenues) :
  - `mergeShownFolder` sort tout de suite sur le dossier virtuel Brouillons et pendant un chargement de dossier ;
  - la relecture charge les nouveaux UID par lots de `PAGE_SIZE` ;
  - la puce ne relance pas `refresh()` quand seul `autoActivate` retombe à 0 ;
  - un test de service par route d'envoi hors ligne.

#### Arbitrage humain
- Aucun nouveau (étape 7 du Manual Test Plan contre la DoD, déjà noté).

#### Suggestions (non bloquantes)
- « Tout envoyer » hors ligne pourrait s'arrêter au premier `notSentOffline`.

### Passage 3 (revue anticipée, après reprise 2) — APPROVED

approved at : client-mobile `4512099`, api-mail `8a810759`.

Relecteur : sous-agent `reviewer`. Serena : indisponible (client-mobile n'a pas de serveur Serena), repli git grep. Contrats (4c) : api-mcp, client-mobile et client-angular, aucun impact.

N1, N2 et N3 sont corrigés et prouvés rouges (Q1 à Q6). Le diff de la reprise ne casse rien : un seul appelant pour `replyToConversation` et pour `planFolderMerge` / `applyFolderMerge`. Les gardes de `mergeShownFolder` et la garde `quiet` de la puce laissent passer toute vraie relecture. Aucune récidive.

**Règle 1b** : E2E-SEARCH-016 v1, rouge sur le code d'avant. Le reste est prouvé par des tests de page et de service, tous vus rouges.

#### Suggestions (non bloquantes, pour la PR)
- Après une très longue veille, la relecture charge tout l'arriéré par lots de 30, l'un après l'autre. Au-delà d'une page, repartir de la première serait plus léger.
- Défaut antérieur (task-467) : la puce « Bio à acquitter » ne relit pas son compteur quand le même dossier est rafraîchi.
- Deux réouvertures espacées de plus de 300 ms déclenchent deux relectures, sans effet sur le résultat.

#### Arbitrage humain (pour la PR)
- L'étape 7 du Manual Test Plan (« Annuler » après un changement de dossier) contredit la DoD (« lot soldé au changement de dossier ») : la forge applique la DoD.

### Validation finale — APPROVED

Build + tests : vert de /develop réutilisé (client-mobile `4512099f`, api-mail `8a810759`, `green.py check`).
Diff depuis l'approbation : aucun (Sonar skipped, lint mobile 0 erreur sans correctif) ; à jour d'`origin/develop`.
Contrats (4c) : api-mcp, client-mobile et client-angular, aucun impact. E2E : vert, socle + E2E-SEARCH-016.
DoD : tests vus rouges (Develop log), E2E-SEARCH-016 v1 au catalogue et prouvé rouge (identifiant 015 déjà pris par
task-485), `conventions/e2e.md` et `conventions/angular.md` complétés, build, tests et lint verts. Fichiers : 49 côté
mobile, au-dessus de la cible d'environ 30 (règle 5), justifié dans le Develop log.

### Passage 4 (synchronisation avec develop, constatée par /merge du 2026-12-16) — CHANGES REQUESTED

`/merge task-476 --i-tested` refusé (questions/merge-task-476.md) : `client-mobile` #156 en conflit avec
`origin/develop`. `api-mail` #411 est propre (MERGEABLE, CI verte) : rien à synchroniser de ce côté.

Dépôt : `client-mobile`, branche `fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe`. Fichiers en conflit :
- `src/app/core/services/mail-events-stream.service.ts` et son spec ;
- `src/app/core/services/notification-stream.service.ts` et son spec ;
- `src/app/features/patient/components/patient-search/patient-search.component.ts` et son spec.

Commits arrivés sur develop depuis la branche : `e822257` task-471 (rouvrir les flux temps réel avec le jeton frais),
`7a61e39` task-535 (fichier HPRIM .hpm), `8b7e7f4` task-537 (E2E-BIO-008 / BIO-002 v2), `2bad132` task-538
(recherche de patients : deux lettres au moins, une erreur ne l'arrête jamais), `2c1bc22` task-488 (réponse : ne
citer que le message d'origine).

La fusion garde les deux côtés : la réouverture des flux SSE avec le jeton frais (task-471) et la relecture des flux de
task-476 ; la règle des deux lettres et la recherche qui survit à une erreur (task-538) avec les correctifs de
task-476 sur la recherche de patients.

#### À corriger par la reprise
- S1 — synchroniser `client-mobile` avec `origin/develop` (`/develop task-476 --synchro`), résolution qui garde les
  deux côtés, build + suite complète, `/review --code` sur la seule résolution.

#### Arbitrage humain
- Aucun nouveau. Synchronisation acceptée par l'humain le 2026-12-16 (`/pilote --reprendre task-476`).

### Passage 5 (revue de la synchronisation) — APPROVED

approved at : client-mobile `ed3ee01a` (fusion), api-mail `84384e46` (fusion).

Relecteur : sous-agent `reviewer`, sur `git show --remerge-diff ed3ee01` (six fichiers) et `git diff origin/develop
84384e46`. Serena : indisponible (pas de serveur pour client-mobile), repli git grep.
Contrats (4c), après fusion d'api-mail : api-mcp, client-mobile et client-angular, aucun impact. (Avant cette fusion,
la branche api-mail en retard faisait lire comme « retirés » une route et des en-têtes ajoutés par develop.)

La résolution garde les deux côtés : relance par jeton frais et réouverture au changement de jeton (task-471), reprise
de l'app, relance différée et `reopened$` (task-476), dans l'ordre d'enregistrement d'un vrai EventSource ; seuil de
deux lettres (task-538) avec le flux unique et la panne visible (task-476). Aucun test perdu ni affaibli ; le bloc
task-471 des specs est identique à celui de develop. Specs ciblées : 52 / 52.

#### Suggestions (non bloquantes, pour la PR)
- Une réouverture provoquée par un nouveau jeton (rafraîchi par une requête HTTP) ne pose pas `cut` : `reopened$` ne
  part pas, et un évènement arrivé pendant l'établissement du nouveau flux n'est relu qu'à la relecture suivante.
  Fenêtre d'un aller-retour réseau ; les chemins nés d'une erreur relisent.

### Validation finale après synchronisation 1 — APPROVED

client-mobile : vert de /develop réutilisé (`ed3ee01a`). api-mail : build + suite complète rejoués, verts (domain 389,
infrastructure 757, api 1 493, application 4 665 + 1 ignoré, intégration 1 555 + 18 ignorés), vert marqué (`84384e46`).
Aucun commit depuis les fusions approuvées ; à jour d'`origin/develop` ; contrats : aucun impact ; E2E vert (socle + 1
créé + 7 apportés). PR mises à jour (#156, #411), mergeables, label `awaiting-human-merge`.

## Timings

*(généré par `tools/timing/report.sh --task task-476 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 17 s | — | — | — | — |
| /develop | ok | 31 min 08 s | 6 (3 min 54 s) | 8 (59 min 44 s) | — | client-mobile 4B/5T, api-mail 2B/3T, synchronisation 1 (api-mail) |
| /review-code | ok | 20 min 59 s | — | — | — | revue de la synchronisation 1 |
| /sonar | skipped | 0.2 s | — | — | — | synchronisation, analyse non rejouée |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | ok | 27 s | — | — | — | — |
| /e2e | ok | 5 min 03 s | — | — | — | e2e ×4 (7 min 15 s), synchronisation 1, since-base |
| /review | ok | 27 min 04 s | 1 (8.4 s) | 1 (26 min 30 s) | — | api-mail 1B/1T, après synchronisation 1 |
| /tech-writer | ok | 4.6 s | — | — | — | E025 déjà à jour, aucune écriture |
| **Total cycle** | | **1 h 25 min** | **7 (4 min 03 s)** | **9 (1 h 26 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×2 (49 s)

## PRs
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/156 — label `awaiting-human-merge`
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/411 — label `awaiting-human-merge`

## Merged

- **Date** : 2026-12-20, par `/merge task-476 --i-tested` (HAG : recette attestée par l'humain).
- `api-mail` : PR #411 squash-mergée dans `develop` → `a26d8e80188c58d389aef44116e533e46c450f74`.
- `client-mobile` : PR #156 squash-mergée dans `develop` → `e4b7bd800be1b00050898914a76d73b2c62a7113`.
- Labels `awaiting-human-merge` retirés ; branche `fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe` supprimée sur origin des deux dépôts (pas de branche locale sur le poste).
- **Avant merge** : seul fichier commun avec #409 (task-474, mergée juste avant) : `e2e/scenarios.yml` ; catalogue fusionné à blanc sain (140 scénarios, aucun identifiant ni clé en double).
- **Nuit e2e** (`nightly.py merge-check`) : nuit du 2026-12-20 verte.
- **CI `develop`** : verte — api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50623759095 ; client-mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/50623792706
- **Staging** : aucune (task lancée par `/pilote` sur forge-4, hors run `/forge`).
