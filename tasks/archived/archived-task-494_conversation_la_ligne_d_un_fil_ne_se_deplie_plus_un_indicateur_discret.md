# todo-task-494.md — En mode Conversation, la ligne d'un fil ne se déplie plus : un indicateur discret

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
**Reprises**: 2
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

### Reprise 1 (après la revue anticipée, passage 1)

Périmètre : la liste « À corriger par la reprise » du passage 1. Chaque correctif vu rouge.

- Serena : non utilisé dans la reprise, repli `git grep`. api-mail : les symboles changés (`PageReadState`,
  `SelectLatestPerThread`, `GetThreadFolderViewsAsync`) ont chacun un seul appelant de production, relevé par Serena au
  passage 1 de la revue. client-angular : l'agent a cherché les appelants par `git grep`. client-mobile : pas de
  serveur Serena pour ce dépôt.
- Consommateurs du contrat (`contract_impact.py check`, sortie 0, rejoué) : api-mcp, client-mobile, client-angular :
  aucun impact.

**api-mail** (`d78dc14e`, poussé)

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| A1 — chemin hors ligne sans test de bout en bout | aucun changement de code | `AThreadLine_ServedOffline_SaysAnOlderMessageIsUnread_UntilThatMessageIsRead` (`ConversationEndToEndTests`, userIndex 4944) : fil lu en ligne, page servie hors ligne par la base seule, `(3, true)` puis `(3, false)` après lecture | N1 — `HasUnreadInThread` du dépôt réduit au message affiché : rouge `(3, True)` attendu, `(3, False)` reçu. Les trois tests en ligne restent verts sous N1, comme le relecteur l'avait dit |
| A2 — divergence sur une réponse sans `References` | `OnlineMailDataProvider.PageReadState` : un message non lu de la page appartient au fil par les trois critères du dépôt (`BelongsToThread`), plus par la seule égalité des racines | `BothPathsAgreeWhenAnUnreadReplyOfThePageCarriesNoReferences` | N2 — égalité des racines remise : rouge, `True` attendu, `False` reçu |
| A2 — lignes sans `Message-ID` | le critère « une feuille a un Message-ID » vit dans `SelectLatestPerThread`, pour les deux chemins ; le filtre SQL du seul chemin en ligne est retiré (aucune commande SQL de plus) | `BothPathsAgreeWhenTheLatestMailOfTheThreadCarriesNoMessageId` | N3 — filtre SQL remis : rouge (non-lu ignoré en ligne). N4 — critère retiré de `SelectLatestPerThread` : rouge (le fil perd sa ligne sur le chemin base) |
| A3 — commentaires faux | `PageReadState`, `ToThreadLink`, `ThreadUnreadFlagTests` corrigés | — | — |
| A4 — prémisses | `Assert.Equal(2, fromDb.Count)` sur les deux tests de convergence | — | — |

- Le commentaire de `MailDto.HasUnreadInThread` (dtos-mss) dit encore qu'une notification d'enrichissement ne porte
  pas le champ. Il n'est pas corrigé ici : aucun changement de contrat, donc pas de publication pour un commentaire.
  À corriger au prochain changement de `MailDto`.
- Mutations restaurées depuis une copie (SHA-256 identiques), build rejoué. Suite complète sur le code final : domain
  388, infrastructure 756, application 4 458, api 1 431, integration 1 425 + 17 ignorés, 0 échec. Vert marqué sur
  `d78dc14e`.

**client-mobile** (`0bc7ce7`, `42e2f6d`, `933d85e`, `7f2108e`, poussés)

| Constat | Correctif | Preuve rouge |
|---|---|---|
| C1 — ligne du fil en gras quand un message masqué est lu ailleurs | la relecture vise les lignes listées dont le fil contient le message qui change (appartenance du serveur : racine, réponse directe, références), même dossier, une requête par dossier après la confirmation ; « devenu non lu » met ces lignes en gras sans requête ; un message dont le fil est inconnu (temps réel sans en-têtes, hors des pages chargées) fait relire les lignes en gras par leur fil de ce dossier | code d'avant : 18 specs rouges, dont le cas type de la revue ; mutations R1 à R7, R13 à R19, T1 à T7 |
| M2 — puce « Bio à acquitter » | `onViewModeChange` : puce active, la bascule relit la liste de la puce avec les fils | R8 : « Expected null to equal Set(3, 1) » |
| M3 — `markListedRead` sans garde de boîte | `loadFirstPage` capture `session.generation()` avant l'attente | R9 : « Expected spy markListedRead not to have been called » |
| M4 — annulation sur une copie périmée | `readStateOf` lit la ligne de l'état avant le patch optimiste | R10, R11 |
| M5 — assertion toujours vraie | le spec capte `config.onUnhandledError` | R12 (`catchError` neutralisé) |
| M6 — commentaires | trois commentaires corrigés | — |
| Garde de contexte de la relecture (W4 côté mobile, traité d'office) | chaque ligne relue porte le numéro de la relecture qui a le droit de répondre ; ce droit tombe à une relecture plus récente, à une valeur posée entre-temps, au rechargement de la liste (bascule de boîte comprise) | T8 à T14 |

- Build vert ; Karma 2 268 SUCCESS sur `7f2108e` (2 233 avant la reprise) ; ESLint ciblé 0 erreur. Vert marqué.
- Le premier tir de la suite a rendu 2 rouges sur `mailbox-switcher.component.spec.ts` (« reading 'onAriaChanged' »),
  spec sans rapport, pendant que les suites weda2 tournaient en parallèle. Même arbre rejoué au calme : vert. Consigné
  en mémoire de session (flaky de charge).
- Aucun parcours e2e changé côté mobile.

**client-angular / weda2** (non commité)

| Constat | Correctif | Preuve rouge |
|---|---|---|
| C1 | `MailStateService` : même règle que le mobile (`threadRootOf`, `belongsToThread` dans `core/utils/mail-key.util.ts`) ; `applyHandling` sur un message hors écran relit les lignes de fil en gras du dossier | code d'avant : 7 tests rouges ; 5 mutations (appartenance, relecture des fils en gras, même dossier, mode Conversation, `isHandled`) ; cas « réponse sans References » rouge sur l'égalité des racines |
| M3 côté weda2 | pas de défaut : une bascule de boîte détruit l'écran routé et son `MailStateService` (`mss-layout`, clé `session.generation()`, task-374) | — |
| W2 — E2E-RING-005 v2, mesures inertes | objet court qui tient sur une ligne (précondition affirmée), `aCote` mesuré depuis la fin du texte | Eg — `flex-grow: 0` retiré : rouge (≤ 8 attendu, 110,7 reçu) ; Ei — `margin-left: auto` de `.mail-line-end` retiré : `finDeLigne` rouge (113,3) ; Ee rejouée rouge |
| W3 — code mort | `MailStateService.threadCounts` retiré avec ses assertions | — |
| W4 — relecture sans garde de contexte | numéro de relecture par ligne, retiré à une valeur posée, à une relecture plus récente, au rechargement | 4 mutations, témoin positif compris |
| W5 — pastille de l'initiale | deux tests ajoutés | `!mail.isRead` remis : rouge |

- Retrait hors liste : le `margin-right: auto` de l'indicateur (`mail-header.component.scss`) faisait double emploi
  avec le `margin-left: auto` de `.mail-line-end`. La mutation Eh (le retirer) laissait E2E-RING-005 vert : la
  déclaration est retirée, la mise en page ne change pas.
- Parcours rejoués sur l'arbre final, `--retries 0` : E2E-RING-005, E2E-CONV-004, E2E-RING-006 verts. Banc démonté.
- Arbre final : `nx test mss-lib` 204 fichiers, 2 471 tests ; `nx test weda2` 107 fichiers, 2 684 tests ; `nx build
  weda2` vert ; eslint 0 erreur ; `tsc` e2e 0. Vert marqué.
- **Fichiers à commiter sur TFS, en plus de la liste ci-dessus** : `libs/mss/src/core/utils/mail-key.util.ts`
  (`threadRootOf`, `belongsToThread`) et `libs/mss/src/core/utils/mail-key.util.spec.ts` (7 tests). Retouchés par la
  reprise : `mail-state.service.ts`, `mail-state.service.spec.ts`, `mail-list.thread-indicator.spec.ts` (34 tests),
  `mail-header.component.scss`, `e2e/mss-e2e/specs/functional.e2e.ts` (E2E-RING-005 seulement).

Limites connues après la reprise (pour la revue et pour l'humain) :
- mobile : un geste refusé par le serveur pendant qu'une relecture est en vol perd la réponse de cette relecture pour
  la ligne, jusqu'à la prochaine lecture de la liste (fenêtre étroite) ;
- les deux clients : un message traité dont le fil est inconnu fait relire toutes les lignes de fil en gras du
  dossier, pas le seul fil concerné (une requête) ;
- weda2 : quand la feuille change de lecture, une ligne d'un message plus ancien du fil dont la racine diffère
  (réponse sans `References`) n'est pas concernée ; elle est masquée en mode Conversation.

### Reprise 2 (après la revue anticipée, passage 2)

Périmètre : la liste « À corriger par la reprise » du passage 2 (P1 bloquant, P2 à P5). api-mail et dtos-mss ne sont
pas touchés (`d78dc14e`, `63ae34a`). Chaque correctif vu rouge.

- Serena : non utilisé dans la reprise, repli `git grep` (client-angular) ; client-mobile n'a pas de serveur Serena.
- Consommateurs du contrat : api-mail et dtos-mss inchangés depuis le contrôle du passage 2 (sortie 0, aucun impact).

**client-mobile** (`9f44d6c`, poussé)

| Constat | Correctif | Preuve rouge |
|---|---|---|
| P1 — une relecture par écho temps réel | `applyHandling` ne nomme plus une copie listée déjà lue et déjà traitée ; `MailHandlingService` retient les messages que ce poste traite (attente d'écho posée **avant** l'envoi, retirée au refus, consommée à l'écho, 60 s au plus) ; les évènements d'une autre personne passent par un minuteur unique de 500 ms, une requête par dossier | code d'avant (les trois mécanismes retirés) : 11 rouges, dont « called 4 times » (écho de son geste), « not to have been called » (rafale, vue « À traiter ») ; 9 mutations unitaires rouges (U1 à U11) ; ordre « écho avant la réponse » : 2 rouges sur `7f0b9b8`, 9 mutations (W1 à W8) |
| P2 — un enrichissement faisait jeter la réponse de la relecture | `inbox.page.ts` passe par `state.applyLiveEnrichment`, qui patche la ligne sans dépasser les relectures en vol | U12 : 3 rouges (« Expected true to be false ») ; U13 : le test de page rouge |
| P3 — une relecture valide jetée si la suivante échoue | le droit se prend à la réponse : `beginThreadReread()` rend un numéro, comparé au plancher de la ligne | U14 (droit repris au départ, code d'avant) : 5 rouges, dont « Expected 3 to be 4 » ; U15 à U17 rouges |
| P4 — un test de C1 ne distinguait pas son correctif | seconde ligne en gras par son fil, d'un autre fil ; `getEmails('INBOX', [3])` attendu seul | U5, la mutation de la revue (retrait de `rereadThreadUnread([mail])`) : rouge |

- Commits : `7f0b9b8` (P1 à P4), `60dee5d` (attente d'écho posée à l'envoi), `9f44d6c` (spec de rédaction, ci-dessous).
- **Trouvé en jouant la suite, hors liste : 4 tests de `mail-compose.component.spec.ts` dépendaient de l'ordre des
  specs.** « suggestions de destinataires (task-388) » : 4 FAILED en suite complète, puis seuls, puis seuls sur le
  commit d'avant la reprise, poste à 4 % de CPU. Cause : le banc du spec ne démarre pas Ionic, donc `ion-modal`
  n'est défini que si un autre spec l'a défini avant, et Jasmine tire l'ordre au hasard. Correctif de test :
  `defineCustomElements(window)` en `beforeAll` du describe. Seul : 4 FAILED sur 124 avant, 124 SUCCESS après. Ce
  rouge était pris pour un flaky de charge depuis task-493.
- Validation : `npm run build` vert, suite Karma complète **2 291 / 2 291**, jouée seule sur le poste. Vert marqué
  sur `9f44d6c`.

**client-angular / weda2** (non commité)

| Constat | Correctif | Preuve rouge |
|---|---|---|
| P1 — une relecture par écho temps réel | sans minuteur : une seule relecture en vol par dossier, les lignes demandées entre-temps partent ensemble en un rattrapage ; mémoire des états « traité » déjà vus (`handledSeen`), oubliée au « remis à traiter » et au rechargement ; les relectures attendent la fin de la requête du geste (`holdThreadUnreadRereads`, levée par `finalize` dans `markHandled` et `handleBulk`) ; une ligne qui quitte la liste retire sa demande | code d'avant : 10 tests rouges, dont « 1 times, but got 30 times » (lot d'un collègue), « 1 times, but got 2 times » (écho de son geste), « not be called at all, but actually been called 1 times » (vue « À traiter ») ; 10 mutations nommées (M1 à M15) |
| P2 — enrichissement temps réel | le chemin existait (`EmailsEnriched` porte `hasUnreadInThread`) : seule une valeur décidée par le client retire le droit ; `markListedRead` le retire explicitement | code d'avant et M6 : « expected true to be false » ; M7 rouge |
| P3 — relecture valide jetée | rendu impossible par P1 : le droit appartient à chaque relecture, et une seule vole par dossier | test « la relecture suivante échoue », rouge sur le code d'avant et sous M13 |
| P5 — résultats de recherche sans test | 3 tests avec `search.mails()`, sans `selectedMail`. Pas de défaut : le rattachement repose sur les en-têtes, que les résultats portent | M9 (retirer `search.mails()` des messages affichés) : 2 rouges |

- Un test de la reprise 1 est réécrit : « deux relectures se croisent » devient « une ligne redemandée pendant sa
  relecture : pas de seconde requête en vol, le rattrapage part à la réponse et a le dernier mot ».
- Arbre final : `nx test mss-lib` 204 fichiers, **2 488** tests ; `nx test weda2` 107 fichiers, **2 684** tests ;
  `nx build weda2` vert ; eslint 0 erreur sur les fichiers touchés. Vert marqué.
- **Fichiers à commiter sur TFS, en plus des listes ci-dessus** : `libs/mss/src/features/mail/services/mail-handling.service.ts`
  (**nouveau dans la liste** : `markHandled` et `handleBulk` retiennent les relectures jusqu'à la fin de leur
  requête). Retouchés par la reprise 2 : `mail-state.service.ts`, `mail-list.thread-indicator.spec.ts` (51 tests).

Nombre de requêtes de relecture, par scénario de la revue :

| Scénario | Avant la reprise 2 | Après, mobile | Après, weda2 |
|---|---|---|---|
| « Traité » sur la ligne d'un fil de 3, échos compris | jusqu'à 4 | 1 | 1 |
| « Traité » en vue « À traiter », message seul | 1 relecture en bloc par écho | 0 | 0 |
| Un collègue traite 30 messages en lot | jusqu'à 30 | 1 par fenêtre de 500 ms | 1 en vol + 1 rattrapage |

Limites connues après la reprise 2 (pour la revue et pour l'humain) :
- mobile : fenêtre fixe de 500 ms, une rafale plus longue donne une requête par fenêtre ;
- mobile : les messages que le client ne peut pas nommer avant la réponse (précédents du fil hors des pages
  chargées, contenu d'une vue par tag) gardent une attente posée à la réponse ; si leur écho arrive avant, il coûte
  une requête et laisse une attente de 60 s ;
- mobile : pendant que la requête du geste est en vol, l'évènement d'une autre personne sur un message attendu est
  pris pour l'écho ; si le geste échoue, cet évènement n'est pas relu ;
- weda2 : un état « traité » déjà vu est ignoré jusqu'au prochain chargement de liste ou à un « remis à traiter » ;
- weda2 : une requête « Traité » qui ne se termine pas retient les relectures de l'écran jusqu'à sa fin ;
- les deux clients : un enrichissement calculé avant la lecture mais livré après la réponse de la relecture écrase
  encore la valeur, comme il le fait déjà pour `isRead` ;
- l'ordre réel entre l'écho et la réponse HTTP n'a pas été observé sur un banc : les deux ordres sont couverts par
  des tests.

Leçons capturées (règle d'or) :
- `conventions/angular.md`, `echo-temps-reel-compte-ses-requetes` : une requête déclenchée par un évènement temps
  réel se compte par évènement, écho de son propre geste compris ;
- `conventions/angular.md`, `spec-vert-grace-a-un-autre-spec` : un spec qui lit un composant Ionic démarre Ionic
  lui-même ; un rouge « flaky » se rejoue d'abord seul.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED → reprise 1

Revue de code seule (ni build, ni test, ni PR), par trois relecteurs indépendants à qui le code a été remis sans le
journal de l'implémentation : api-mail + dtos-mss, client-mobile, client-angular (arbre non commité).

- Serena : utilisé — api-mail 10 recherches (`GetThreadFolderViewsAsync`, `ThreadFolderView`, `GetMailsByUidsAsync`,
  `ComputeThreadCountsAsync`, `LoadBulkMailLookupsAsync`, `ToThreadLink`, `ThreadLink`, `UnreadUidsPerThread`,
  `HasUnreadInThread`, `CurrentGenerationAsync`) ; client-angular 16 recherches (`updateMailInList`,
  `markListedRead`, `threadCounts`, `applyHandling`, `refreshRing`, entrées de `mail-header`…), gabarits HTML par
  `git grep`. client-mobile : `git grep` (24 recherches, pas de serveur Serena pour ce dépôt).
- Consommateurs du contrat (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur)
  - client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur)
- Clause DoD du catalogue (4b) : ✅ E2E-CONV-004 v1 (mobile + angular requis), E2E-MAIL-006 v2 et E2E-RING-005 v2 sont
  dans le diff de `Api/Mail/e2e/scenarios.yml`, aux versions que déclarent les tests des deux clients.

#### Règle 1b — comportement → test → preuve rouge

| Comportement atteignable par un endpoint | Test d'intégration | Preuve rouge |
|---|---|---|
| Page d'un dossier, en ligne : `hasUnreadInThread` vrai derrière une feuille lue, `threadCount` = 3, faux après lecture | `AThreadLine_SaysAnOlderMessageIsUnread_BehindItsReadLeaf_UntilThatMessageIsRead` | ✅ M1 |
| En ligne : un non-lu du fil rangé dans un autre dossier ne compte pas | `AnUnreadMessageOfTheThread_FiledInAnotherFolder_DoesNotMakeTheInboxLineUnread` | ✅ M4 + M5 |
| Sans les fils (mode Liste) : le champ suit le message | `WithoutThreadCounts_EachLineSaysItsOwnReadState` | ✅ M7 |
| **Page d'un dossier, hors ligne (chemin base, `OfflineMailDataProvider`)** | **aucun test ne lit le champ dans une réponse HTTP** : prouvé au niveau dépôt seulement (`ThreadCountConvergenceTests`, vrai PostgreSQL) | ❌ A1 |

#### À corriger par la reprise

Bloquants :

- **A1 — api-mail, règle 1b : le chemin hors ligne n'a pas de test de bout en bout.** `MailRepository.HasUnreadInThread`
  / `BuildBulkMailDto`, servis par `OfflineMailDataProvider.GetEmailHeadersAsync`. Les trois tests HTTP tournent en
  ligne, où la valeur du chemin base est écrasée. Mutation qui survit : `HasUnreadInThread(...)` → `return
  !mail.IsRead;`. À écrire : la route `GET folders/{f}/emails/{ids}` hors ligne (le harnais sait basculer,
  `FolderOperationsEndToEndTests`, `IsOnlineMode`), fil semé en ligne, page réduite à la feuille → `(3, true)`, puis
  `false` après lecture ; vu rouge par cette mutation.
- **C1 — mobile et weda2 : la ligne du fil reste en gras quand un message masqué du fil est lu autrement que par la
  vue chat.** Le champ est une propriété du fil, mais le client le tient message par message : la relecture ne part
  que pour le message dont `isRead` change, et sa réponse n'est posée que sur lui.
  - Scénario (données d'E2E-CONV-004) : M1 non lu, M2 et M3 lus, ligne M3 en gras. « Traité » sur la ligne : le serveur
    traite M3 et ses précédents et les lit (task-493). Le client relit `[M1]` seul, ligne masquée ; la ligne M3 reste
    en gras alors que tout le fil est lu, jusqu'au rechargement.
  - Mêmes causes : « Traité » par une autre personne (temps réel), M1 lu depuis la recherche ou une vue paginée par le
    serveur, M1 hors des pages chargées. Sens inverse : « Marquer non lu » sur M1 ne met pas la ligne du fil en gras.
  - mobile : `mail-state.service.ts` (`becomesRead`, `threadRowsToReread`), `mail-handling.service.ts` (`apply`,
    `applyToThread`). Le spec `mail-actions.thread-unread.spec.ts:324-334` fige le défaut (« ni touché ni relu »).
  - weda2 : `mail-state.service.ts` (`threadUnreadAfter`, `updateMailInList`, `rereadThreadUnread`).
  - Correctif attendu : quand la lecture d'un message change en mode Conversation, relire (ou mettre à jour) les
    lignes **affichées du même fil et du même dossier**, toujours une requête par dossier, après la confirmation.
    Test vu rouge dans chaque client (`applyHandling` sur M1, puis la ligne M3 n'est plus en gras).
- **M2 — mobile : passer en mode Conversation fait perdre le filtre « Bio à acquitter », la puce restant active.**
  `inbox.page.ts` : `onViewModeChange` recharge maintenant le dossier, et `loadEmailsForFolder` remet
  `setBiologyAckFilterUids(null)` ; la puce (`inbox-biology-ack-chip.component.ts`) ne s'éteint que sur un changement
  de dossier. Le médecin croit voir ses résultats à acquitter et voit toute la boîte. Correctif + spec vu rouge
  (bascule avec la puce active).
- **M3 — mobile : `markListedRead` s'applique sans garde de boîte.** `conversation-chat.page.ts` (`loadFirstPage`) et
  `mail-state.service.ts`. Si le médecin change de boîte pendant que la page 1 est en vol, les lignes de la nouvelle
  boîte qui portent les mêmes (dossier, UID) passent « lu » et le compteur baisse. Consigne violée :
  `conventions/angular.md`, `reponse-d-un-contexte-depasse`. Correctif : garde de génération de boîte (ou comparaison
  du `messageId`), spec vu rouge. **Vérifier le même chemin côté weda2** (`markListedRead` appelé par la vue chat).
- **W2 — weda2, E2E-RING-005 v2 : les deux mesures de mise en page (`aCote`, `finDeLigne`) ne peuvent pas rougir.**
  `functional.e2e.ts`. L'objet du test passe à la ligne, donc sa boîte prend toute la largeur : l'écart vaut 4 px
  avec ou sans la règle CSS. Mutation qui survit : retirer `.mail-line-3-title:has(.mail-thread-indicator)
  .mail-subject-text { flex-grow: 0 }`. Consigne violée : `conventions/e2e.md`, `assertion-sans-cas-declencheur`.
  Correctif : objet court qui tient sur une ligne, mesure depuis la fin du texte (`Range.getBoundingClientRect()`),
  prouvée rouge par cette mutation (recompilation prouvée).

Défauts réels à corriger dans la même passe :

- **A2 — api-mail : les deux chemins divergent sur un fil sans `References`.** En ligne, `PageReadState.UnreadRoots`
  compare la racine par égalité ; le chemin base passe par `BelongsToThread` (sous-chaîne de `References`). Cas : B
  répond à A sans `References`, C répond à B ; B non lu et C lu dans la page → base `true`, en ligne `false`. Tester
  l'appartenance des messages de la page comme `BelongsToThread` ; test de convergence vu rouge. Même famille :
  `GetThreadFolderViewsAsync` écarte les lignes sans `Message-ID`, pas le chemin base — aligner ou justifier.
- **A3 — api-mail : commentaires faux.** `MailDto.cs` et `ThreadUnreadFlagTests.cs:126-128` (une notification
  d'enrichissement peut porter le champ : `ImapService.NotifyAlreadyEnrichedAsync`) ; `PageReadState` (« la
  messagerie fait foi » : les messages déjà en base sont servis depuis la base) ; `ToThreadLink` « écrite UNE fois »
  (projection recopiée dans `GetThreadFolderViewsAsync`). Le commentaire de `MailDto` vit dans dtos-mss : ne le
  corriger que si un autre changement de contrat impose une publication, sinon le noter pour la prochaine.
- **A4 — api-mail : prémisse manquante.** `BothPathsIgnoreAnUnreadMessageOfTheThreadInAnotherFolder` et
  `BothPathsSayAFullyReadThreadIsRead` font `Assert.All(fromDb, …)` sans affirmer le nombre de lignes.
- **M4 — mobile : annulation sur une copie périmée.** `mail-actions.service.ts` (`readStateOf`) restaure le champ de
  l'objet passé par l'appelant ; le détail garde la copie prise à l'ouverture. Restaurer depuis la ligne de l'état.
- **M5 — mobile : assertion toujours vraie.** `mail-actions.thread-unread.spec.ts:131-144` : retirer `catchError`
  laisse le test vert. Appliquer la consigne `erreur-rxjs-non-geree-test-vert` (`config.onUnhandledError`).
- **M6 — mobile : commentaires inexacts.** `mail-list.thread-row.spec.ts:234-235` (la page ne relit plus la liste au
  retour de la vue chat) ; `patchMail` et deux specs (un enrichissement peut porter le champ).
- **W3 — weda2 : code mort.** `MailStateService.threadCounts` n'a plus de consommateur hors de son spec (DoD « sans
  code mort »).
- **W4 — weda2 : relecture sans garde de contexte.** `rereadThreadUnread` : une relecture lente arrivée après
  `markListedRead` ou un changement de dossier ou de boîte remet un état dépassé (`reponse-d-un-contexte-depasse`).
- **W5 — weda2 : pastille de l'initiale non testée.** `mail-header.component.html:52` (`mail-header-avatar--unread`
  lié à `isUnread`) : la mutation `!mail.isRead` laisse tout vert.

#### Arbitrage humain (ne bloque pas ; à trancher au merge)

- **H1 — un accusé de lecture non lu, ou la copie reçue d'un message que la boîte s'est adressé, garde la ligne en
  gras sans que la vue chat puisse l'éteindre.** Le champ compte tout message non lu du fil dans le dossier
  (`UnreadUidsPerThread`) ; la vue chat ne lit que les bulles reçues, hors accusés, une copie par `Message-ID`
  (`ConversationService`). La règle 4 de la task dit les deux à la fois : « en gras tant qu'un message du fil est non
  lu » et « ouvrir la vue chat éteint le gras ». Trois choix : ne compter que ce que la vue chat lit (l'accusé non lu
  redevient invisible en mode Conversation, comme avant la task) ; faire lire par la vue chat les accusés et toutes
  les copies du fil dans le dossier (une lecture tracée d'un message que le médecin n'a pas vu) ; accepter (le mode
  Liste éteint le gras). **Recommandation de la forge : le premier**, parce qu'il garde une sortie au gras sans
  tracer de lecture fictive (règle 14).
- **H2 — DoD « plus aucun appel client à `GET /api/v1/mail/thread/{messageId}` »** : la vue chat de task-487
  l'appelle dans les deux clients. C'est le libellé de la DoD qui est à amender, pas le code.
- **H3 — un seul indicateur de compte** : E2E-RING-005 v2 retire la pastille de compte de l'anneau (mobile) et
  « (N) » / « N messages » (weda2), d'après task-500 et la recette weda2 du 2026-11-28. Hors de la DoD écrite.
- **H4 — filtre « Non lus » en mode Conversation** : un fil dont le message affiché est lu et un ancien non lu en
  disparaît, alors que le dossier compte 1. Antérieur à la task.
- **H5 — « Marquer comme lu » sur une ligne en gras par son fil** ne change rien à l'écran (portée inchangée,
  règle 7) ; seule la vue chat éteint le gras.
- **H6 — résultats de recherche** : pas d'indicateur (weda2), et la ligne redevient grasse au retour de la vue chat
  (mobile, instantané `lastResultEmails`). La règle 3 cite la recherche.
- **H7 — compteur du dossier après la vue chat (mobile)** : faux jusqu'à la prochaine lecture des dossiers quand le
  non-lu du fil n'est pas dans les pages chargées, ou au-delà de 30 messages. Une relecture des dossiers après la
  page 1 le réglerait.

#### Trouvé correct

- api-mail : convergence nominale des deux chemins (fil à cheval sur deux pages, autre dossier, UIDVALIDITY changée,
  fil lu, hors fil, mode Liste, `Message-ID` en double, dossier vide) ; aucune commande SQL de plus ; appelants hors
  diff intacts ; règles 12 et 14 tenues ; tests HTTP en ligne honnêtes ; catalogue conforme.
- mobile : retrait du dépliage complet, vue chat intacte ; annulations optimistes depuis la liste sans double
  décompte ; règles 5, 6, 7 tenues sur les chemins nominaux ; accessibilité et sécurité ; E2E-CONV-004 honnête.
- weda2 : retrait du dépliage complet, aucune liaison orpheline ; pas de boucle ni de rafale de relecture ; règles 5,
  6, 7 tenues ; specs Vitest sur la vraie liste ; versions e2e conformes, absences lues sur un état stabilisé.

### Passage 2 (revue anticipée) — CHANGES REQUESTED → reprise 2

Relu le 2026-12-08, après la reprise 1 : api-mail `e01f4cff..d78dc14e`, client-mobile `044aca4..7f2108e`,
client-angular sur l'arbre de travail. Trois relecteurs indépendants, en lecture seule. Chacun a lu
d'abord le diff de la reprise pour ce qu'il a cassé, puis vérifié les constats du passage 1.

- Serena : utilisé (7 recherches sur api-mail, 10 sur client-angular) ; client-mobile par `git grep` (16).
- Contrat (`contract_impact.py check`, sortie 0) :
  - `api-mcp        : aucun impact`
  - `client-mobile  : aucun impact`
  - `client-angular : aucun impact`
- Catalogue : E2E-CONV-004 v1 (mobile et Angular), E2E-MAIL-006 v2 (Angular), E2E-RING-005 v2 (les deux),
  aux versions que déclarent les tests.
- Règle 1b : le test hors ligne `AThreadLine_ServedOffline_…` traverse bien `OfflineMailDataProvider`
  (harnais `IsOnlineMode = Online`, `AddApplication` de production) et lit `hasUnreadInThread` dans la
  vraie réponse ; preuve rouge au `## Develop log` (mutation N1). Les deux tests de convergence ajoutés
  sont rouges sur le code d'avant (N2 à N4).

**Verdict.** api-mail : approuvé à `d78dc14e`, aucun bloquant, rien de cassé par la reprise. Les deux
clients : un bloquant commun, **né de la reprise 1**, corrigeable. Aucun constat du passage 1 ne
récidive : tous sont corrigés, tests compris.

#### Constats du passage 1

| Constat | État |
|---|---|
| A1 (test de bout en bout hors ligne) | corrigé |
| A2 à A4 (convergence sans `References`, sans Message-ID, commentaires, prémisses) | corrigés ; le commentaire de `MailDto` attend la prochaine publication du contrat |
| C1 (message masqué du fil lu ou traité autrement que par la vue chat) | corrigé dans les deux clients |
| M2 (puce « Bio à acquitter » au passage en Conversation) | corrigé |
| M3 (garde de boîte de `markListedRead`) | corrigé |
| M4 à M6 (annulation sur copie périmée, assertion toujours vraie, commentaires) | corrigés |
| W2 (E2E-RING-005 : mesures inertes) | corrigé |
| W3 à W5 (`threadCounts` mort, relecture sans garde, pastille sans test) | corrigés |

#### À corriger par la reprise

**Bloquant**

- **P1 — une relecture `GET emails/{ids}` part pour chaque écho temps réel d'un « Traité »**
  (client-mobile et client-angular ; né du correctif C1 de la reprise 1, donc pas une récidive).
  - Le serveur publie un `MailHandlingChanged` par message traité et par copie, à toute la boîte, auteur
    du geste compris (`Api/Mail/src/Application/Services/Implementation/MailHandlingService.cs:483-487`).
    Chaque évènement arrive dans une tâche à part : le regroupement par microtâche ne les réunit pas.
  - Mobile : `mail-state.service.ts:634-636` (`applyHandling` rend une ancre pour toute copie traitée,
    même déjà lue et déjà traitée), `mail-handling.service.ts:228-229` et `:246`, `inbox.page.ts:261-264`,
    branche « fil inconnu » `mail-state.service.ts:821-829`.
  - weda2 : `mail-state.service.ts:1101-1106` (`applyHandling`), `:1558-1568` (`rereadUnreadThreadsOf`),
    `:1536-1546`, appelant `mail-list.component.ts:299-304`.
  - Scénario 1 : mode Conversation, « Traité » sur la ligne d'un fil de 3 messages → 1 requête pour le
    geste, puis jusqu'à 3 identiques pour les échos. Avant la reprise 1 : 1.
  - Scénario 2 : vue « À traiter » ou « Pour moi », mode Conversation. Le message traité quitte la liste ;
    son écho arrive sans ligne, et toutes les lignes « en gras par leur fil » du dossier sont relues.
    Cela se produit à chaque « Traité », même sur un message seul, tant que de telles lignes existent.
  - Scénario 3 : boîte partagée, un collègue traite 30 messages en lot → jusqu'à 30 requêtes identiques
    sur chaque poste connecté ; seule la dernière réponse sert.
  - Pourquoi bloquant : l'écran reste juste, mais `GET emails/{ids}` est la requête dominante de la
    plateforme, et chaque appel refait une lecture IMAP et le calcul des fils. Le geste « Traité » est
    le geste courant des vues de travail.
  - Attendu : l'écho du propre geste du médecin ne coûte aucune requête de plus ; un écho qui ne change
    rien à la lecture d'une copie listée ne relit rien ; une rafale de N évènements sur un dossier
    donne une requête (fenêtre courte, ou pas de nouvelle relecture en bloc tant qu'une est en vol,
    avec une seule relecture de rattrapage). Les cas corrigés par C1 restent verts.
  - Tests, vus rouges : « N évènements → 1 requête », « écho de son propre geste → aucune requête de
    plus », « "Traité" en vue "À traiter" → pas de relecture en bloc ».

**À corriger dans la même passe (non bloquant)**

- **P2 — mobile : un enrichissement temps réel fait jeter la réponse de la relecture**
  (`mail-state.service.ts:775-785`, `inbox.page.ts:240`). Un `EmailsEnriched` qui porte
  `hasUnreadInThread` retire le droit de la relecture en vol, alors que sa valeur a pu être calculée
  avant la lecture. La ligne reste en gras jusqu'au prochain rechargement. Attendu : une valeur venue
  d'un enrichissement ne retire pas le droit. Vérifier le même cas dans weda2 et le corriger s'il existe.
- **P3 — une relecture valide est jetée si la suivante échoue** (mobile ; weda2
  `mail-state.service.ts:1579-1611`). La relecture R2 reprend le droit ; si elle échoue, la réponse de
  R1 arrivée ensuite est ignorée. Attendu : une relecture en échec rend le droit à la précédente encore
  en vol, ou ne le prend qu'à sa réponse.
- **P4 — mobile : un test de C1 ne distingue pas son correctif** (`mail-actions.thread-unread.spec.ts`,
  « "Traité" depuis le détail d'un message qui n'est pas listé »). Retirer
  `this.actions.rereadThreadUnread([mail])` de `mail-handling.service.ts:122` le laisse vert, parce que
  la branche « fil inconnu » relit la même ligne. Attendu : une seconde ligne en gras par son fil, d'un
  autre fil du dossier, et `getEmails('INBOX', [3])` attendu seul.
- **P5 — weda2 : le message lu depuis les résultats de recherche n'a pas de test direct**
  (`mail-list.thread-indicator.spec.ts:792` ne joue que `selectedMail`). Un test avec `search.mails()`,
  dont un résultat sans `inReplyTo` ni `references`.

#### Suggestions laissées (api-mail, sans reprise)

Elles ne justifient pas de rejouer la suite d'api-mail ; à reprendre par une task qui touchera ces fichiers.

- Le test hors ligne n'affirme pas que la page vient de la base (valeurs attendues identiques en ligne
  et hors ligne). Le câblage est bon aujourd'hui.
- La règle d'appartenance au fil est écrite deux fois (`OnlineMailDataProvider.cs:271-274`,
  `MailRepository.cs:2476-2477`). Les tests de convergence tiennent les deux copies ensemble.
- Résidu rare : un fil dont tous les messages du dossier sont sans Message-ID n'a pas de vue
  (`MailRepository.cs:5310-5312`) ; un non-lu hors page y est vu hors ligne et pas en ligne.

#### Arbitrage humain

Inchangé depuis le passage 1 (H1 à H7). La reprise 1 n'en aggrave aucun.

#### Trouvé correct

- api-mail : aucun fil voisin mis en gras à tort ; feuille, compteur et `IsThreadRoot` intacts ; un
  prédicat SQL en moins, aucune commande en plus ; `SelectLatestPerThread` n'a que ses deux appelants.
- client-mobile : `relatesToConversation` inchangé pour la vue chat ; pas de boucle ; une requête par
  dossier et par geste hors échos ; puce Bio, vue par tag et retour en mode Liste corrects.
- client-angular : `threadRootOf` reproduit `RootOf` du serveur ; `beginListLoad` n'a que deux appelants,
  qui remplacent la liste ; retrait SCSS sans effet sur la variante « date de document seule » ;
  E2E-RING-005 peut maintenant rougir sur ses deux mesures.

### Passage 3 (revue anticipée) — APPROVED

Relu le 2026-12-08, après la reprise 2 : client-mobile `7f2108e..9f44d6c`, client-angular par `diff` contre la copie
d'avant la reprise. Deux relecteurs indépendants, en lecture seule. Chacun a lu d'abord la reprise pour ce qu'elle a
cassé, puis vérifié les constats du passage 2. api-mail et dtos-mss n'ont pas changé depuis le passage 2.

**Approved at**

| Dépôt | Référence |
|---|---|
| api-mail | `d78dc14e` |
| dtos-mss | `63ae34a` |
| client-mobile | `9f44d6c` |
| client-angular | arbre de travail non commité (branche de l'humain), vert marqué par `/develop` |

- Serena : utilisé sur client-angular (5 recherches de références : `updateMailInList`, `holdThreadUnreadRereads`,
  `removeMailFromList`, `beginListLoad`, `applyHandling`) ; client-mobile par `git grep` (4) ; api-mail non relu
  (inchangé).
- Contrat (`contract_impact.py check`, sortie 0, rejoué) :
  - `api-mcp        : aucun impact`
  - `client-mobile  : aucun impact`
  - `client-angular : aucun impact`
- Règle 1b et catalogue : inchangés depuis le passage 2 (api-mail non touché par la reprise 2).

**Verdict.** Aucun bloquant, aucune récidive. La reprise 2 ne fait naître ni état faux à l'écran, ni donnée perdue,
ni régression d'un cas corrigé par la reprise 1, ni piège de performance.

#### Constats du passage 2

| Constat | État |
|---|---|
| P1 (une relecture par écho temps réel) | corrigé dans les deux clients : l'écho de son propre « Traité » ne coûte aucune requête, dans les deux ordres d'arrivée ; un écho qui ne change rien ne relit rien ; une rafale donne une requête par fenêtre (mobile) ou une en vol et un rattrapage (weda2). Les tests rougissent sans chaque mécanisme |
| P2 (enrichissement qui retirait le droit) | corrigé dans les deux clients |
| P3 (relecture valide jetée si la suivante échoue) | corrigé : droit pris à la réponse (mobile), une seule relecture en vol par dossier (weda2) |
| P4 (test de C1 qui ne distinguait pas son correctif) | corrigé |
| P5 (résultats de recherche sans test direct) | corrigé, pas de défaut trouvé |

#### Suggestions (non bloquantes, laissées)

Toutes rares et bornées : au pire, une ligne de fil reste en gras jusqu'au prochain chargement de la liste, ou
quelques requêtes de plus. Aucune ne montre un état de traitement faux.

- mobile, G1 : une réponse de « Traité » arrivée après une bascule de boîte pose des attentes d'écho dans la nouvelle
  boîte (clé dossier + UID, sans la boîte), `mail-handling.service.ts`, `settleEchoes`.
- mobile, G2 : écho reçu puis réponse HTTP perdue ; l'attente est retirée mais le fil n'est pas relu.
- weda2, S-A : l'écho tardif d'un traitement groupé n'est pas reconnu comme le sien (`handleBulk` ne nourrit pas
  `handledSeen`) ; coût borné par « une en vol plus un rattrapage ». L'ordre « réponse d'abord » du lot n'a pas de test.
- weda2, S-B : le dossier n'est libéré que par `complete` (`mail-state.service.ts:1655-1675`) ; `finalize` couvrirait
  aussi une exception dans `next`. Pas de scénario réel connu.
- weda2, S-C : pas de test de deux gestes « Traité » qui se chevauchent (la retenue est un compteur, lu dans le code).
- Le `beforeAll` de `mail-compose.component.spec.ts` définit les composants Ionic pour le reste de la suite : les
  autres tests tournaient déjà dans les deux conditions selon l'ordre tiré, ce n'est pas un état nouveau.

Les limites déclarées au `## Develop log` (Reprise 2) ont été jugées une à une : acceptables telles quelles.

#### Arbitrage humain

Inchangé depuis le passage 1 (H1 à H7), à porter dans les PR. La reprise 2 n'en aggrave aucun.

### Validation finale — APPROVED

Jouée le 2026-12-08, après `/sonar`, `/lint-angular`, `/lint-mobile` et `/e2e`.

| Contrôle | Résultat |
|---|---|
| Build + tests api-mail | vert de `/develop` réutilisé (`d78dc14e`, marqueur vérifié) ; suite complète rejouée sous couverture par `/sonar` sur le même commit |
| Build + tests client-mobile | vert de `/develop` réutilisé (`9f44d6c7`) : Karma 2 291 sur 2 291 |
| Build + tests client-angular | vert de `/develop` réutilisé (`cff2d4a2` + arbre de travail, empreinte inchangée) : `nx test mss-lib` 2 488, `nx test weda2` 2 684, `nx build weda2` vert |
| Build dtos-mss | rejoué par `/review` (aucun marqueur) : 0 erreur, 0 avertissement. Vert marqué (`63ae34a0`) |
| Règle 1b (4a) | inchangée depuis le passage 3 : trois tests de bout en bout lisent le champ dans la réponse réelle, vus rouges par mutation |
| Verrou e2e (4b) | `## E2E log` présent, **E2E : vert**, deux voies jouées sur le code approuvé |
| Contrat (4c) | `contract_impact.py check`, sortie 0 : `api-mcp : aucun impact`, `client-mobile : aucun impact`, `client-angular : aucun impact` |
| Diff depuis l'approbation | vide : `/sonar` et les deux lints n'ont modifié aucun fichier, les trois HEAD sont ceux du passage 3 |
| Synchronisation avec `develop` | rien à fusionner : les trois branches contiennent `origin/develop` |

- Serena : non utilisé à ce passage (aucun diff à relire depuis l'approbation).

**Definition of Done**

| Ligne | État |
|---|---|
| Build et tests des quatre dépôts | ✓ |
| Tests unitaires de la règle (api-mail), vus rouges | ✓ `ThreadUnreadFlagTests` (9) |
| Test d'intégration de bout en bout de la liste, vu rouge | ✓ `ConversationEndToEndTests` (3) |
| dtos-mss publié, api-mail monté, contrat sans impact | ✓ 651.0.0 |
| Tests de composant weda2 et mobile, vus rouges | ✓ |
| Code de dépliage retiré | ✓ dans les deux clients |
| « Plus aucun appel client à `GET /api/v1/mail/thread/{messageId}` » | ✗ par nécessité : la vue chat de task-487 l'appelle. Arbitrage H2, la ligne de DoD est à amender |
| `data-testid` sur l'indicateur, pas de texte en dur | ✓ |
| Référence Stitch mise à jour (best-effort) | non faite, laissée à l'humain |
| E2E-CONV-004 v1 au catalogue et dans les deux clients | ✓ vert sur les deux voies |
| E2E-MAIL-006 v2 (angular) | ✓ vert |
| E2E-CONV-001 et E2E-CONV-003 rejoués verts | ✓ sur les deux voies |
| Aucune donnée de santé dans les journaux ni le libellé | ✓ |

**Verdict : APPROVED.** Les arbitrages H1 à H7 sont portés en tête de la revue de code de chaque PR, avec la
recommandation de la forge.

## Sonar log

Analyse du 2026-12-08 sur api-mail `d78dc14e` (SonarQube 9.9.8, projet `healthplatform-api-mail`), une itération.

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,1 %
- Phase 1 — Issues fixées : 0 (aucune issue ouverte, aucun hotspot à revoir)
- Phase 1 — Tests ajoutés : 0
- Phase 2 (legacy) : non lancée, toutes les cibles du projet sont déjà tenues (0 issue ouverte)
- Build / tests : ✓ verts (Release, sous couverture) : domain 388, application 4 458, infrastructure 756, api 1 431,
  intégration 1 425 + 17 ignorés
- Code de la task : toutes les lignes ajoutées en production sont couvertes. Trois conditions le sont en partie
  (`OnlineMailDataProvider.cs:258` et `:272`, `MailRepository.cs:5306`), sans effet sur la cible.
- Aucun code modifié par cette étape : le vert marqué par `/develop` sur `d78dc14e` tient.

### KPIs qualité (baseline → final)

Baseline : dernière analyse du projet (2026-12-01). La période « new code » du serveur couvre 30 jours.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,2 % | 96,1 % | −0,1 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

## Lint log

**client-angular** (2026-12-08, branche `feature/nova-mss-weda-integration`, code-only) : ESLint joué sur les 18
fichiers de la task (`libs/mss`), par `npx eslint --format json` (contournement noté au playbook depuis task-367).

| Iter | Errors before | Errors after | Δ | Warnings before | Warnings after | Build | Tests |
|------|---------------|--------------|---|-----------------|----------------|-------|-------|
| 0 (baseline) | 0 | 0 | 0 | 6 | 6 | non rejoué | non rejoué |

- 0 erreur : rien à corriger, aucune itération, aucun fichier modifié. L'arbre est identique au relevé d'entrée, donc
  le vert marqué par `/develop` (suites complètes et build) tient.
- 6 avertissements, tous sur des lignes antérieures à la task : `max-lines` sur `mail-header.component.ts`,
  `mail-list.component.ts` et `mail-state.service.ts` (déjà au-delà de 500 lignes avant la task), et 3
  `jsdoc/require-example`. Les specs et les gabarits HTML sont hors configuration ESLint (11 fichiers ignorés).
- Aucune règle corrigée à la main : `conventions/angular.md` n'est pas alimenté par cette étape.

## Lint mobile log

**client-mobile** (2026-12-08, `9f44d6c`) : `npm run lint` rend « All files pass linting ». ESLint sur les 20 fichiers
de la task : 0 erreur, 0 avertissement.

| Iter | Errors before | Errors after | Δ | Warnings before | Warnings after | Build | Tests |
|------|---------------|--------------|---|-----------------|----------------|-------|-------|
| 0 (baseline) | 0 | 0 | 0 | 0 | 0 | non rejoué | non rejoué |

- Rien à corriger : aucune itération, aucun commit. Le vert marqué par `/develop` sur `9f44d6c` tient.
- Aucune règle corrigée à la main : `conventions/angular.md` n'est pas alimenté par cette étape.

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 (angular), posée par l'humain le 2026-10-09
> (60 jours). Sa task de correction, task-350, est archivée, et le test est vert sur ce run : la quarantaine
> est à lever par l'humain. Un test en quarantaine ne protège rien.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail, client-mobile et dtos-mss touchés | ✅ verte (jouée) | 90 verts, 0 flaky, 0 rouge, 0 sauté | 15 min 15 s |
| angular | api-mail, client-angular et dtos-mss touchés | ✅ verte (jouée) | 113 verts, 0 flaky, 0 rouge, 0 sauté | 17 min 23 s |

- Code testé : api-mail `d78dc14e` et client-mobile `9f44d6c7` (branches de la task, arbres propres),
  client-angular `cff2d4a2` + arbre de travail non commité (les fichiers de la task, en attente de commit TFS).
  C'est le code approuvé par la revue anticipée (passage 3) : `/sonar` et les deux lints n'ont rien modifié.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (E2E-CONV-004 v1, E2E-MAIL-006 v2,
  E2E-RING-005 v2).
- Scénarios de la task : E2E-CONV-004 ✅ mobile et angular, E2E-RING-005 ✅ mobile et angular,
  E2E-MAIL-006 ✅ angular (non requis sur le mobile).
- Quarantaines : 1, antérieure à la task — E2E-COMPOSE-002 (angular), voir l'avertissement en tête.
- Divergences ouvertes : 9, toutes antérieures à la task (recherche mobile, résorbées par task-450 et
  task-451, qui ne sont pas encore livrées).
- Flaky : aucun. Registre de `conventions/e2e.md` inchangé.
- Parcours touchés sans spec e2e modifié : aucun (les deux fichiers de specs bougent avec les écrans).
- Coût : aucune voie ne dépasse de 50 % sa médiane des 10 derniers runs (mobile 15 min 15 s pour 14 min 59 s,
  angular 17 min 23 s pour 16 min 26 s).
- Démontage : complet, ports libres, aucun conteneur e2e en marche. Quatre conteneurs arrêtés, antérieurs à
  ce run, sont laissés en place : `e2e-greenmail-gcgjbrzp` et `e2e-dovecot-kgrndjwd` (2026-10-14),
  `e2e-greenmail-azesctqx` et `e2e-dovecot-khkyhyww` (2026-12-04).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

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
| E2E-MAIL-006 | 2 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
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
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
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
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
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
| E2E-CONV-004 | 1 | headless | En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 2 | headless | La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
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

## PRs

US complète (règle 11) : les trois PR et le commit TFS de weda2 se testent et se mergent ensemble, dans cet ordre.

| Ordre | Dépôt | PR | Label |
|---|---|---|---|
| 1 | dtos-mss | https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/79 | `awaiting-human-merge` |
| 2 | api-mail | https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/391 | `awaiting-human-merge` |
| 3 | client-mobile | https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/143 | `awaiting-human-merge` |

**client-angular** : code-only — l'humain gère le commit, le push TFS et l'ouverture de la PR. Branche
`feature/nova-mss-weda-integration`, `cff2d4a2`. L'arbre porte aussi le travail en cours de l'humain (39 chemins
modifiés) ; les 20 fichiers de la forge, tous sous `Client/Angular/front/`, sont :

- `e2e/mss-e2e/specs/functional.e2e.ts` (**partagé avec le travail de l'humain** : E2E-CONV-004, E2E-MAIL-006 v2,
  E2E-RING-005 v2, sélecteur de l'indicateur dans E2E-CONV-001, CONV-003, SHARED-004, RING-006)
- `libs/mss/src/core/models/mail.model.ts`
- `libs/mss/src/core/utils/mail-key.util.ts`, `mail-key.util.spec.ts`
- `libs/mss/src/core/utils/mail-ring.util.ts`, `mail-ring.util.spec.ts`
- `libs/mss/src/features/mail/components/mail-header/mail-header.component.ts`, `.html`, `.scss`, `.spec.ts`,
  `mail-header.light-row.spec.ts`
- `libs/mss/src/features/mail/components/mail-list/mail-list.component.ts`, `.html`, `.spec.ts`,
  `mail-list.gestures.spec.ts`, `mail-list.thread-indicator.spec.ts` (**nouveau**, non suivi)
- `libs/mss/src/features/mail/components/mail-search/mail-search.component.spec.ts`
- `libs/mss/src/features/mail/services/mail-state.service.ts`, `mail-state.service.spec.ts`
- `libs/mss/src/features/mail/services/mail-handling.service.ts`

La raison de chaque fichier est au `## Develop log` (« client-angular — fichiers à commiter sur TFS », puis les
ajouts des reprises 1 et 2).

## Merged

Mergée par l'humain le 2026-12-08 (`/merge task-494 --i-tested`), en squash, dans l'ordre dtos-mss, api-mail, client-mobile.

| Dépôt | PR | Commit de squash sur `develop` | Mergée (UTC) | CI `develop` |
|---|---|---|---|---|
| dtos-mss | [#79](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/79) | `7948a4ece1296c2361de912e273dac3a8fbe1fe6` | 2026-12-08 19:50:10 | [verte](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/48146736662) |
| api-mail | [#391](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/391) | `4fa36cea5871594580b66ad6dbe03606d1470465` | 2026-12-08 19:50:27 | [verte](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/48146793250) |
| client-mobile | [#143](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/143) | `2130d97af805b8cca6da03e54f5d1035f161a438` | 2026-12-08 19:50:43 | [verte](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/48146849042) |

- Branches `feat/task-494-conversation-la-ligne-d-un-fil-ne-se` supprimées, refs distantes et locales ; les trois dépôts sont revenus sur `develop`.
- Label `awaiting-human-merge` retiré des trois PR.
- `client-angular` : géré à la main par l'humain (TFS).
- Aucune branche staging : la task n'a pas été jouée par un run `/forge`.

## Timings

*(généré par `tools/timing/report.sh --task task-494 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| /develop | ok | 45 min 45 s | 23 (4 min 12 s) | 67 (55 min 09 s) | — | dtos-mss 1B/0T, api-mail 5B/5T, client-mobile 12B/30T, client-angular 5B/32T, reprise 2 |
| /review-code | ok | 6 min 40 s | — | — | — | passage 3 APPROVED |
| /sonar | ok | 13 min 57 s | 1 (55 s) | 5 (9 min 53 s) | 2 (52 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 39 s | — | — | — | 0 erreur, rien à corriger |
| /lint-mobile | ok | 35 s | — | — | — | lint propre, rien à corriger |
| /e2e | ok | 33 min 56 s | — | — | — | e2e ×3 (32 min 38 s) |
| /review | ok | 3 min 12 s | 1 (2.3 s) | — | — | dtos-mss 1B/0T |
| /tech-writer | ok | 1 min 59 s | — | — | — | — |
| /merge | ok | 6 min 40 s | — | — | — | — |
| **Total cycle** | | **1 h 54 min** | **25 (5 min 10 s)** | **72 (1 h 05 min)** | **2 (52 s)** | |

Autres commandes mesurées : lint ×16 (2 min 31 s), nuget-wait ×1 (20 s), restore ×1 (3.5 s)
