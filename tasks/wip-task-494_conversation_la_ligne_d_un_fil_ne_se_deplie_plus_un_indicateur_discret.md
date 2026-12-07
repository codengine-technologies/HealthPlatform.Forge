# todo-task-494.md — En mode Conversation, la ligne d'un fil ne se déplie plus : un indicateur discret

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
**Dependencies**: task-487
**Epic**: E024

> Demande humaine du 2026-11-22 : « Depuis la mise en place de la vue conversation, […] il n'y a plus d'intérêt à
> afficher les mails de la conversation dans la liste des emails. Un indicateur suffit mais il devrait être discret,
> et le fait que les emails s'affichent en dessous devrait disparaître. »
>
> Arbitrages de l'humain, le même jour :
> - **clients** : weda2 et mobile ;
> - **agir sur un seul message d'un fil** : le **mode Liste suffit**. Rien n'est ajouté à la vue chat ; pour supprimer,
>   ranger ou rattacher un message précis, le praticien repasse en mode Liste ou ouvre le dossier du message
>   (Envoyés…).

## Objectif

En mode Conversation, une ligne de la liste représente un fil entier, et la sélectionner ouvre déjà la vue chat
avec tous ses messages (task-487). Le chevron qui déplie les messages du fil sous la ligne les montre une seconde
fois, moins lisiblement, au prix d'une requête et de lignes « enfants » qui gênent la sélection, le glisser-déposer
et les actions au survol. On le retire. La ligne garde un **indicateur discret** du nombre de messages, et elle
**ne cache plus un message non lu** : tant qu'un message du fil est non lu dans le dossier affiché, elle est en gras.

### Ce qui est établi

- **Le mode Conversation** (`MailViewMode.Conversation`) n'affiche que la « feuille » de chaque fil : le message le
  plus récent du fil **dans le dossier listé** (`IsThreadRoot`, calculé par
  `OnlineMailDataProvider.ApplyThreadFlags` avec `GetLatestMessageIdsPerThreadAsync(…, folderPath)`). Les messages
  plus anciens du fil sont masqués de la liste et n'apparaissent qu'en dépliant.
- **Le nombre affiché** est `MailDto.ThreadCount`, compté par `MailRepository.GetThreadCountsAsync` sur le fil entier
  (tous dossiers). Les deux clients ne le transmettent à la ligne qu'en mode Conversation (`threadCountFor`).
- **Le dépliage** : weda2 `MailStateService.expandThread` / `threadChildren`, mobile `MailListComponent.onToggleThread`
  / `MailStateService.expandThread`. Les deux appellent `GET /api/v1/mail/thread/{messageId}` et rendent des lignes
  enfants (`mail-list-row-thread-child` sur weda2) sous la ligne du fil, libellé « N messages » + chevron
  (`mail-list-row-thread-count`, `mail-list-row-thread-toggle`).
- **Le gras de la ligne** est l'état lu du seul message affiché. Aucun champ de la liste ne dit qu'un message plus
  ancien du fil, masqué derrière la ligne, est non lu (`grep IsRead|Unread OnlineMailDataProvider.cs` : rien). Une
  fois le dépliage retiré, ce message serait **invisible** : c'est la seule perte à compenser.
- **La vue chat** marque lus les messages reçus du fil qu'elle ouvre (E2E-CONV-001). « Lire le message complet »
  n'apparaît que sur une bulle coupée (message long) : ce n'est pas un accès général à chaque message, et l'humain a
  choisi de ne pas en ajouter.
- **api-mcp** n'appelle pas la route du fil (`grep thread Api/Mcp/src` : rien hors binaires).

### Règles

1. **En mode Conversation, la ligne d'un fil ne se déplie plus** : plus de chevron, plus de lignes enfants, sur weda2
   et sur mobile. Sélectionner la ligne ouvre la vue chat, comme aujourd'hui (E2E-CONV-003).
2. **Indicateur discret** : à la place de « N messages » et du chevron, un petit chiffre en couleur secondaire avec
   une icône de bulle, à côté de l'objet. Son libellé accessible (survol sur weda2, lecteur d'écran sur les deux) dit
   « N messages ». Il n'apparaît que pour un fil d'au moins deux messages.
3. **Le chiffre est le nombre de messages du fil entier**, tous dossiers (le `ThreadCount` d'aujourd'hui), y compris
   dans une vue filtrée (tag, « À traiter », « Pour moi », recherche) : c'est le fil entier que la vue chat ouvre.
4. **La ligne est en gras tant qu'un message du fil est non lu dans le dossier affiché**, même si le message affiché
   par la ligne est lu. Ouvrir le fil en vue chat lit ses messages reçus : la ligne perd son gras.
5. **Le compteur de non-lus du dossier ne change pas** : il compte toujours des messages, pas des fils.
6. **Le mode Liste ne change pas** : une ligne par message, sans indicateur de fil.
7. **Agir sur un seul message du fil** (supprimer, ranger, étiqueter, rattacher) se fait en mode Liste, ou depuis le
   dossier du message. Les actions de la ligne en mode Conversation gardent leur portée d'aujourd'hui.

### Hors périmètre

- La route `GET /api/v1/mail/thread/{messageId}` reste en place. Si plus aucun client ne l'appelle après cette task,
  son retrait sera une task séparée (règle d'or 6), après vérification de tous ses consommateurs.
- La portée des actions de ligne en mode Conversation (une action sur la ligne vise-t-elle le fil entier ?) n'est pas
  modifiée ici ; task-493 traite le cas de « Traité ».
- Aucun lien « Ouvrir ce message » n'est ajouté aux bulles de la vue chat (arbitrage humain du 2026-11-22).

## Definition of Done

- [ ] Build passes : api-mail, dtos-mss, `nx build weda2`, client-mobile (0 erreur).
- [ ] Tests pass : api-mail, `nx test mss-lib`, `nx test weda2`, client-mobile (0 échec).
- [ ] Tests unitaires (api-mail) de la règle « un message du fil non lu dans le dossier » : message affiché non lu,
      message plus ancien non lu derrière une feuille lue, tous lus, message non lu du fil dans un autre dossier (ne
      compte pas), message hors fil ; chacun vu rouge.
- [ ] Test d'intégration de bout en bout pour la liste d'un dossier (`GET` de la page de la boîte de réception) : sur
      un fil de trois messages reçus dont le plus ancien est non lu et les deux autres lus, la ligne du fil (la
      feuille) porte, relu dans la réponse réelle, « un message du fil est non lu » et `threadCount` = 3 ; après
      lecture du plus ancien, le même champ est faux. Cas d'échec : un message non lu du fil rangé dans un autre
      dossier ne met pas la ligne en non lu. Vu rouge (règle 1b).
- [ ] dtos-mss : le champ ajouté au contrat de la liste est publié et api-mail bumpé ; `contract_impact.py check` sans
      impact non adapté (ajouter un champ n'en est pas un).
- [ ] Tests de composant weda2 et mobile, chacun vu rouge :
  - en mode Conversation, une ligne de fil n'a ni chevron ni ligne enfant, et montre l'indicateur avec le libellé
    accessible « N messages » ;
  - la ligne est en gras quand le contrat dit qu'un message du fil est non lu, même si son message est lu ;
  - en mode Liste, aucun indicateur.
- [ ] Le code de dépliage est retiré des deux clients (état, appels à la route du fil, lignes enfants, styles), sans
      code mort laissé derrière ; plus aucun appel client à `GET /api/v1/mail/thread/{messageId}`.
- [ ] `data-testid` sur l'indicateur ; aucun texte en dur hors de la convention de chaque client.
- [ ] Mobile : référence Stitch de l'écran de liste mise à jour (`/stitch-design`, best-effort).
- [ ] Scénario **E2E-CONV-004** (version 1, `mobile: requis`, `angular: requis`) ajouté à
      `Api/Mail/e2e/scenarios.yml` et implémenté dans les deux clients : le test dépose, comme un autre logiciel, un
      fil de trois messages d'un confrère dans la boîte de réception, le plus ancien non lu, les deux autres lus. En
      mode Conversation, la liste montre **une** ligne pour ce fil, en gras, avec l'indicateur « 3 messages » ; aucun
      chevron, aucune ligne enfant. Le praticien sélectionne la ligne : la vue chat montre les trois messages ; de
      retour à la liste, la ligne n'est plus en gras, et relu du serveur, les trois messages sont lus.
- [ ] Scénario **E2E-MAIL-006** passé en **version 2** (`angular: requis`, mobile inchangé : non-applicable, pas de
      glisser-déposer) : le praticien n'atteint plus le message envoyé en dépliant le fil, il ouvre **Envoyés en mode
      Liste** et glisse le message envoyé sur la Corbeille. Relu du serveur : la suppression vise Envoyés, le message
      envoyé a quitté Envoyés, et le message de même numéro de la boîte de réception y est toujours.
- [ ] E2E-CONV-001 et E2E-CONV-003 : leur attendu ne change pas ; leur implémentation, qui attend le libellé
      `mail-list-row-thread-count` pour savoir que le fil est formé, lit le nouvel indicateur. Rejoués verts par
      `/e2e`.
- [ ] Aucune donnée de santé dans les journaux ni dans le libellé de l'indicateur (il ne cite que le nombre).

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, ouvrir la messagerie.
- Mobile : `cd Client/Mobile && npm start`, ouvrir la boîte.
- Données : depuis une autre boîte, envoyer à la boîte de test un message M1, puis M2 en réponse à M1, puis M3 en
  réponse à M2.

1. weda2, Boîte de réception, mode Conversation : le fil M1-M2-M3 tient sur **une** ligne, avec un petit chiffre
   « 3 » et une icône de bulle à côté de l'objet ; au survol, « 3 messages ». Aucun chevron.
2. Passer en mode Liste, ouvrir M2 et M3 (ils deviennent lus), laisser M1 non lu. Revenir en mode Conversation : la
   ligne du fil est **en gras** alors que M3, le message affiché, est lu.
3. Sélectionner la ligne : la vue chat montre M1, M2 et M3. Revenir à la liste : la ligne n'est plus en gras.
4. Ouvrir la puce « À traiter » (ou un tag posé sur M3) en mode Conversation : l'indicateur dit toujours « 3 ».
5. Passer en mode Liste : trois lignes, sans indicateur. Glisser M1 sur la Corbeille : seul M1 part.
6. Refaire 1 à 3 sur le mobile (le libellé « 3 messages » est lu par le lecteur d'écran).

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — présentation de la liste des messages déjà reçus, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable — aucun échange ni document nouveau.
- **INS** : non applicable — aucun patient manipulé ni identifié.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées. Titulaire, délégataire et membre voient la liste comme aujourd'hui ; un délégataire
  ou un membre sans verdict récent de l'opérateur ne voit rien (règle 14). L'état lu reste celui de la boîte.
- **Interop CI-SIS** : non applicable — le fil est lu des en-têtes MSSanté standard (`Message-ID`, `In-Reply-To`,
  `References`), aucun document CDA produit.
- **Tracé PGSSI-S** : inchangé — la lecture d'un message, y compris par la vue chat, est tracée comme aujourd'hui au
  nom de la personne réelle (règle 14). Afficher un indicateur n'est pas un acte. Conservation inchangée : famille
  `HealthDataAccess`, 3 653 jours.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui — l'état lu est celui de la base de la boîte, environnement HDS existant ; aucune donnée
  de santé nouvelle (un booléen dérivé de l'état lu).
- **AIPD / impact RGPD** : inchangée — même traitement, présentation différente.

## Branches
- `api-mail` (pushed) : feat/task-494-conversation-la-ligne-d-un-fil-ne-se — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-494-conversation-la-ligne-d-un-fil-ne-se
- `client-mobile` (pushed) : feat/task-494-conversation-la-ligne-d-un-fil-ne-se — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/task-494-conversation-la-ligne-d-un-fil-ne-se
- `dtos-mss` (pushed, branche créée par `/develop` depuis `origin/develop`) : feat/task-494-conversation-la-ligne-d-un-fil-ne-se — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/task-494-conversation-la-ligne-d-un-fil-ne-se
- `client-angular` (code-only) : forge writes code on the branch currently checked out in `Client/Angular/` (au /start : `feature/nova-mss-weda-integration`) — humain gère branche, commit, push, PR TFS

## Develop log

- Repos touchés : `dtos-mss` (poussé), `api-mail` (poussé), `client-mobile` (poussé), `client-angular` (code seul,
  non commité, branche `feature/nova-mss-weda-integration`).
- DTOs publiés : `HealthPlatform.Dtos.Mss` 648.0.0 → **651.0.0** (`MailDto.HasUnreadInThread`, commit `63ae34a`).
  api-mail est monté à 651.0.0 (`59877920`). Interop : aucun changement.
- Serena : utilisé (≈ 10 recherches sur `serena-apimail` : appelants de `ComputeThreadCountsAsync`,
  `GetThreadCountsAsync`, `ApplyThreadFlags`, `BuildBulkMailDto` ; 2 recherches sur `serena-angular`, 15 symboles).
  Côté mobile : `git grep` (pas de serveur Serena pour ce dépôt).
- Consommateurs du contrat (`contract_impact.py check`, sortie 0, rejoué sur l'état final) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur à la task)
  - client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur à la task)
- Cycle interrompu deux fois par le quota du modèle (4 décembre 18 h 49, puis 23 h 42 jusqu'au 7 décembre). À chaque
  reprise : aucune mutation restée dans les arbres (SHA-256 des copies de référence), banc e2e démonté par STOP.

### Ce qui change

**Contrat** — `MailDto.HasUnreadInThread` (`bool?`, absent du JSON quand il est nul) : un message du fil est non lu
**dans le dossier listé**, ce message compris, et seulement dans la génération courante du dossier (`UidValidity`).
Sans les fils (mode Liste), il vaut `!IsRead`. Ajouter un champ n'est pas un impact pour les consommateurs.

**api-mail** (`b594f937`)
- Chemin base (`MailRepository`) : `ComputeThreadCountsAsync` rend aussi les fils qui ont un non-lu dans le dossier ;
  `BuildBulkMailDto` pose le champ. `GetThreadFolderViewsAsync` rend, par fil, la feuille et les UID non lus du
  dossier, **sans commande SQL de plus** : la génération du dossier est lue par sous-requête scalaire dans la commande
  des candidates (budget de la page de liste inchangé, 32 commandes).
- Chemin en ligne (`OnlineMailDataProvider`) : pour les messages de la page, l'état lu de la messagerie fait foi ; pour
  les messages du fil hors de la page, celui de la base de la boîte.
- Le compteur de non-lus du dossier, le mode Liste et la route `GET /api/v1/mail/thread/{messageId}` ne changent pas.
- Aucune donnée de santé dans les journaux : le code ajouté n'écrit aucun journal.

**client-mobile** (`baa9dc1`, `e2b82ca`, `e66dc11`, `ab84687`, tests e2e `a97e958`, `044aca4`)
- La ligne d'un fil ne se déplie plus (bouton, lignes filles et chargement du fil retirés de la liste). Toucher la
  ligne ouvre la vue chat.
- Indicateur `data-testid="mail-list-row-thread-indicator"` à côté de l'objet : bulle + nombre en couleur secondaire,
  libellé accessible « N messages », seulement à partir de 2 messages. La pastille de compte de l'anneau et sa puce
  disparaissent (voir arbitrage b).
- Gras : `!isRead || (mode Conversation && hasUnreadInThread === true)`. Un champ absent ne met jamais en gras.
- Après « Marquer comme lu » (glissement, détail, sélection multiple, « Traité » qui lit) : la ligne garde son gras, puis
  le champ est relu du serveur, **une requête par dossier**, après la confirmation. Un échec de relecture est silencieux.
- Au retour de la vue chat : la liste adopte la lecture faite par le serveur (`markListedRead`), sans relecture. Défaut
  trouvé par E2E-CONV-004 : Ionic garde la page Messages en vie, `ionViewWillEnter` ne relisait rien.
- Passage en mode Conversation : la liste est relue pour obtenir les fils.

**client-angular / weda2** (non commité)
- Même règle, même `data-testid`, même libellé (`title` en plus). Dépliage retiré de `mail-list`. L'indicateur
  remplace « (N) » et « N messages » de la ligne.
- « Lu » en lot : appliqué après la confirmation du serveur ; relecture regroupée, une requête par dossier
  (`queueMicrotask` dans `MailStateService.updateMailInList`).
- Retour de la vue chat : `markListedRead` élargi à la ligne d'origine.

### Règle 1b — tests d'intégration vus rouges (api-mail)

Tests de bout en bout, vraie pile HTTP et PostgreSQL du fixture (`ConversationEndToEndTests`) :
- `AThreadLine_SaysAnOlderMessageIsUnread_BehindItsReadLeaf_UntilThatMessageIsRead` — le champ lu dans la réponse de
  la page, avant et après `PUT …/status/read` ;
- `AnUnreadMessageOfTheThread_FiledInAnotherFolder_DoesNotMakeTheInboxLineUnread` — cas d'échec ;
- `WithoutThreadCounts_EachLineSaysItsOwnReadState` — mode Liste.

Plus 4 tests de convergence des deux chemins (`ThreadCountConvergenceTests`), 7 tests de dépôt sur PostgreSQL
(`MailRepositoryThreadUnreadTests`) et 9 tests unitaires (`ThreadUnreadFlagTests`).

Preuves par mutation, code restauré depuis une copie à chaque fois, build rouge refusé comme preuve :

| Mutation | Rouge |
|---|---|
| M1 — en ligne : la ligne ne suit que le message affiché | unitaires, convergence, bout en bout 1 |
| M2 — en ligne : la base fait foi pour un message de la page | `AMessageOfThePageReadElsewhere…` |
| M3 — base : non-lus comptés dans tous les dossiers | dépôt, convergence |
| M4 + M5 — en ligne : portée au dossier et filtre de génération retirés | bout en bout, cas d'échec : `(3, True)` au lieu de `(3, False)` |
| M5 — une génération périmée compte | dépôt, convergence |
| M6 — base : seul le message affiché | dépôt, convergence |
| M7 — pas de champ sans les fils | unitaire, bout en bout 3 |
| D — génération lue à −1 | convergence, génération périmée |

`AnEnrichmentNotification_CarriesNoNullFlag_AndKeepsARealOne` est un test de caractérisation du contrat (l'attribut
vit dans le paquet DTO) : il n'a pas été vu rouge.

Deux défauts trouvés et corrigés avant tout commit : le cas d'échec restait vert sous mutation (les UID repartent à 1
dans chaque dossier), et la page de liste passait à 33 commandes SQL. Les deux sont consignés (`conventions/csharp.md`).

### Tests des clients, vus rouges

- **weda2** : `mail-list.thread-indicator.spec.ts` (nouveau, 20 tests) et specs adaptés. Mutations M2 à M14 (phase 1)
  et R1 à R4 (relecture par dossier, après confirmation, regroupée), toutes rouges.
- **mobile** : `mail-list.thread-row.spec.ts`, `mail-actions.thread-unread.spec.ts` (19 specs),
  `inbox.page.thread-unread.spec.ts`, bloc task-494 de `mail-state.service.spec.ts`, `conversation-chat.page.spec.ts`.
  Mutations M1 à M16 (phase 1), P1 à P21 (relecture), K1 à K11 (retour de la vue chat), toutes rouges. Un spec qui
  simulait à la main l'entrée sur la page (il stubait sa prémisse) a été renommé et complété par un spec « retour sans
  relecture ».

### Parcours e2e (règle 1c)

Catalogue `Api/Mail/e2e/scenarios.yml` (`e01f4cff`) : **E2E-CONV-004** v1 (mobile + angular requis), **E2E-MAIL-006** v2
(Envoyés en mode Liste, sans indicateur), **E2E-RING-005** v2 (indicateur à côté de l'objet, plus de pastille sur
l'anneau). `ScenarioCatalogTests` verts (17). E2E-CONV-001, CONV-003, SHARED-004 et RING-006 lisent le nouvel
indicateur.

Joués en `--serve-only`, `--retries 0`, une voie à la fois ; les voies complètes restent à `/e2e`.

| Parcours | weda2 | mobile |
|---|---|---|
| E2E-CONV-004 | vert (4 passages de suite) | vert |
| E2E-MAIL-006 v2 | vert | non-applicable |
| E2E-RING-005 v2 | vert | vert |
| E2E-CONV-001 | vert | vert |
| E2E-CONV-003 | vert | vert |
| E2E-SHARED-004 | vert | — |
| E2E-RING-006 | vert | vert |

Mutations e2e, recompilation prouvée (marqueur dans le bundle servi, ou valeur reçue), restauration par SHA-256 :
- weda2 : Ea (gras exige `isRead === false`), Eb (`markListedRead` garde le champ), Ec (libellé), Ed (fils demandés en
  mode Liste), Ee et Ef (place de l'indicateur) — rouges sur l'assertion visée.
- mobile : E1 (gras), E2 (`markListedRead` neutralisé), E3 (libellé), E4 (dépliage réinjecté), E5 (pastille réinjectée
  sur l'anneau) — rouges sur l'assertion visée.

Non rejoués après leur dernière retouche : E2E-MAIL-006 côté weda2 (un retour à la ligne demandé par eslint) et les
cinq parcours mobiles (une ligne de commentaire). `/e2e` les rejoue.

### Passe qualité (/simplify)

- client-mobile : `isThreadRow` exporté et réutilisé (`e66dc11`), suite rejouée verte.
- client-angular : une seule évaluation de `threadUnreadAfter` par ligne, `threadUnreadPatch` et
  `MailListComponent.threadCounts` retirés ; suites rejouées vertes.
- api-mail : rien appliqué au-delà de la réécriture de `GetThreadFolderViewsAsync` (sous-requête scalaire).
- dtos-mss : exclu (porteur de contrat).

### Validation

- api-mail : build 0 erreur ; suite complète sur le code final — domain 388, infrastructure 756, application 4 458,
  api 1 431, integration 1 422 + 17 ignorés, 0 échec (7 min 50 s). Vert marqué sur `e01f4cff`.
- client-mobile : build vert ; Karma 2 233 SUCCESS sur `ab84687` (2 183 avant la task) ; depuis, seul
  `e2e/specs/functional.spec.ts` a changé (`044aca4`). ESLint ciblé 0 erreur. Vert marqué sur `044aca4`.
- client-angular (arbre final) : `nx build weda2` vert ; `nx test mss-lib` 204 fichiers, 2 450 tests ; `nx test weda2`
  107 fichiers, 2 684 tests ; eslint 0 erreur sur les fichiers touchés (11 avertissements antérieurs) ; `tsc` du projet
  e2e 0. Vert marqué sur l'arbre.
- dtos-mss : build vert, paquet publié.

### client-angular — fichiers à commiter sur TFS

Tous sous `Client/Angular/front/`. `git status` ne diffère du relevé pris au début de la task que par ces fichiers.

| Fichier | Raison |
|---|---|
| `libs/mss/src/core/models/mail.model.ts` | champ `hasUnreadInThread` |
| `libs/mss/src/core/utils/mail-ring.util.ts` (+ `.spec.ts`) | entrée du compteur de l'anneau |
| `libs/mss/src/features/mail/components/mail-header/mail-header.component.ts` | indicateur de fil, libellé, règle du gras |
| `…/mail-header/mail-header.component.html` | indicateur `mail-list-row-thread-indicator` à côté de l'objet |
| `…/mail-header/mail-header.component.scss` | style de l'indicateur |
| `…/mail-header/mail-header.component.spec.ts`, `mail-header.light-row.spec.ts` | specs adaptés |
| `…/mail-list/mail-list.component.ts` | dépliage retiré, « Lu » en lot après confirmation |
| `…/mail-list/mail-list.component.html` | dépliage retiré, indicateur branché |
| `…/mail-list/mail-list.component.spec.ts`, `mail-list.gestures.spec.ts` | specs adaptés |
| `…/mail-list/mail-list.thread-indicator.spec.ts` | **nouveau** : indicateur, gras, retour de la vue chat, relecture |
| `…/mail-search/mail-search.component.spec.ts` | spec adapté |
| `libs/mss/src/features/mail/services/mail-state.service.ts` (+ `.spec.ts`) | maintien du champ, `markListedRead`, relecture par dossier |
| `e2e/mss-e2e/specs/functional.e2e.ts` | **fichier partagé avec le travail en cours de l'humain.** Part de la forge : E2E-CONV-004 (nouveau), E2E-MAIL-006 v2, E2E-RING-005 v2, sélecteur de l'indicateur dans E2E-CONV-001, CONV-003, SHARED-004, RING-006 |

`e2e/mss-e2e/support/e2e-backend.ts` était déjà modifié avant la task : la forge n'y a pas touché.

### Design mobile (Stitch)

Écran `mail-list` réutilisé (`projects/10088502293310567548/screens/54c10cc75f1f4c7aaa41add1d7a1cfd1`). L'écran
Stitch n'a pas été mis à jour avec l'indicateur (best-effort) : à faire par l'humain dans Stitch s'il le souhaite.

### Arbitrages pour l'humain (à trancher au merge)

- **(a) DoD « plus aucun appel client à `GET /api/v1/mail/thread/{messageId}` » : non tenu, par nécessité.** La vue chat
  de task-487 appelle cette route dans les deux clients (`mail-conversation.component.ts:449` et `:485`,
  `conversation-chat.page.ts`). Seuls les appels du dépliage sont retirés.
- **(b) Un seul indicateur de compte.** task-500 et la recette weda2 du 2026-11-28 ont changé l'affichage du compte
  après la rédaction de cette task. L'indicateur (bulle + nombre) remplace « (N) » / « N messages » sur weda2, et la
  pastille de l'anneau + la puce sur mobile. E2E-RING-005 passe en v2. Le plafond « 99+ » du mobile disparaît.
- **(c) Filtre « Non lus » en mode Conversation** : il cache encore la ligne d'un fil dont la feuille est lue alors
  qu'un message plus ancien est non lu. Antérieur, hors de la task.
- **(d) Stitch** : écran non mis à jour (voir ci-dessus).
- **(e) « Marquer comme lu » sur la ligne** ne lit que le message affiché (portée inchangée, règle 7). La ligne reste
  donc en gras tant qu'un message plus ancien est non lu ; seule la vue chat lit tout le fil.
- **(f) Données de fil périmées** : le nombre et le champ d'une ligne déjà affichée ne sont pas rafraîchis à l'arrivée
  d'une nouvelle réponse (weda2 : jusqu'au rechargement ; mobile : un enrichissement temps réel ne déclenche pas de
  relecture). Antérieur pour le nombre.
- **(g) Fil de plus de 30 messages** : un message reçu absent de la première page de la conversation, et listé à part,
  ne passe pas lu localement au retour de la vue chat (les deux clients). Il le devient à la relecture de la liste.
- **(h) weda2** : les lignes de la recherche n'ont pas d'indicateur ; le dessin de l'indicateur n'a pas été relu à
  l'œil. `state.threadCounts` n'est plus lu que par son propre spec : candidat au retrait.
- **(i) Compteur du dossier mobile** : un `getFolders` parti après la lecture serveur et arrivé avant la réponse de la
  conversation ferait descendre le compteur une fois de trop, jusqu'à la relecture suivante. La fenêtre existe déjà
  pour tous les gestes optimistes.

### Leçons capturées (règle d'or)

- `conventions/csharp.md` : S125 (récidive), `premisse-de-test-integration` (récidive : deux dossiers ne se
  distinguent pas par l'UID), `page-de-liste-budget-sql` (nouveau).
- `conventions/angular.md` : `erreur-rxjs-non-geree-test-vert`, `style-calcule-vide-sous-ionic` (nouveaux).
- `conventions/e2e.md` : `absence-pendant-chargement` (récidive : chargée n'est pas stabilisée),
  `depot-en-chaine-deux-fils` et `dernier-depose-n-est-pas-le-dernier-du-fil` (nouveaux).

## Timings

*(généré par `tools/timing/report.sh --task task-494 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| /develop | ok | 76 h 14 min | 11 (2 min 14 s) | 38 (35 min 36 s) | — | dtos-mss 1B/0T, api-mail 4B/3T, client-mobile 4B/16T, client-angular 2B/19T |
| **Total cycle** | | **76 h 15 min** | **11 (2 min 14 s)** | **38 (35 min 36 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×7 (1 min 31 s), nuget-wait ×1 (20 s), restore ×1 (3.5 s)
