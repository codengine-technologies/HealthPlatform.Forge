# todo-task-501.md — Vue email : « Traité » ferme l'anneau de la ligne

**Repos**: api-mail, client-angular, client-mobile
**Dependencies**: task-497, task-500
**Epic**: E027
**Reprises**: 1

> **Origine.** Bug constaté par l'humain en recette le 2026-11-29, sur l'application web : « j'ouvre un email qui est
> une conversation, je clique sur "Vue email", je marque comme traité : cela ne se répercute pas dans la liste des
> emails, l'anneau ne se met pas à jour ». Diagnostic de la forge le même jour, en lecture seule (code et base de
> recette).
>
> **Décision humaine du 2026-11-29** : sur une conversation, « Vue email » ouvre **le message de la ligne** d'où la
> conversation a été ouverte, et non plus le dernier message du fil. « Traité » agit donc sur la ligne que le médecin
> voit dans la liste, comme s'il l'avait ouverte directement.

## Objectif

Quand le médecin marque « Traité » un message, l'anneau de **sa ligne** se ferme aussitôt, quel que soit le chemin
par lequel il a ouvert le message : directement, par « Vue email » depuis une conversation, ou par « Lire le message
complet » sur une bulle du fil. Les autres personnes de la boîte voient la ligne se fermer en direct.

### Ce qui est établi

Lecture du code et de la base de recette au 2026-11-29 :

- **« Vue email » ouvre le dernier message du fil**, pas la ligne.
  - weda2 : `mail-conversation.component.ts:718-726` (`toEmailView()` prend `this.messages().at(-1)` ;
    `state.openedConversation()`, la ligne, ne sert qu'en repli). La spec `mail-conversation.component.spec.ts:689`
    fige ce comportement (elle attend `{ uid: 2, folderPath: 'Sent' }`).
  - Mobile : `conversation-chat.page.ts:500-507` (`openEmailView()` ouvre `list[list.length - 1]`).
- **La conversation retient une copie par message** (`ConversationService.cs:232`) : pour un message dont
  l'expéditeur est la boîte, la copie d'Envoyés. « Vue email » ouvre donc souvent la copie Envoyés/M d'un message
  dont la ligne est INBOX/N.
- **L'état « traité » s'écrit par Message-ID** côté serveur (`MailHandlingService.cs:426`), donc pour toutes les copies.
  **Mais tout ce qui le renvoie vers l'écran raisonne par copie** :
  - weda2 : `MailStateService.applyHandling` puis `updateMailInList` (`mail-state.service.ts:1115-1124`,
    `1381-1395`) ne corrigent que `uid` + `folderPath` visés. Mobile : même schéma
    (`mail-handling.service.ts:236`, `MailStateService.applyHandling`).
  - Le fil rendu par le serveur exclut les autres copies du message désigné (`MailHandlingService.cs:331`) : la
    ligne n'est jamais dans `thread.handled`.
  - Le temps réel (`PublishAsync`, `MailHandlingService.cs:466-485`) ne publie `MailHandlingChanged` que pour la
    copie désignée, alors que `GetTargetsByMessageIdsAsync` sait trouver toutes les copies.
- **Effet** : le détail affiche « Traité » (il montre la copie corrigée), la ligne garde son anneau ouvert jusqu'au
  rechargement de la liste. Chez les autres personnes de la boîte, rien ne bouge non plus.
- **Base de recette** : les « Traité » du 2026-11-27 portent sur des messages que la boîte s'est envoyés à
  elle-même, présents en deux copies (INBOX et Envoyés), et un « Traité » porte sur un message présent seulement
  dans Envoyés, ce que seul le chemin « Vue email » produit.
- **Trou du filet** : E2E-TRIAGE-008 et E2E-RING-001 ne déposent que des messages d'un confrère, à copie unique.
  Aucun parcours ne passe par « Vue email » puis « Traité ».

### Règles

1. **« Vue email » ouvre la ligne.** Depuis une conversation, « Vue email » ouvre le message de la ligne d'où la
   conversation a été ouverte, dans la copie que porte cette ligne. Si la ligne n'est plus connue (fil ouvert
   autrement), le dernier message du fil reste le repli. « Lire le message complet » sur une bulle ouvre toujours
   le message de cette bulle.
2. **Un geste de traitement met à jour toutes les copies du message.** « Traité » et « Remettre à traiter » mettent
   à jour, chez la personne qui agit, **toutes les lignes affichées qui portent le même message** (Message-ID
   normalisé, sans chevrons) : la liste, les résultats de recherche et le message ouvert. Il en va de même pour les
   messages du fil que le serveur rend traités (task-493).
3. **En direct, pour toute la boîte.** L'évènement temps réel d'un geste de traitement est émis pour **toutes les
   copies** des messages dont l'état a changé, pour que chaque personne connectée à la boîte voie sa ligne bouger
   (règle 14 : la boîte est une, l'état aussi).
4. **Rien d'autre ne change.** La règle « À traiter » (task-454), le traitement des précédents d'un fil (task-493),
   la trace du geste et son imputation restent tels quels.

### Hors périmètre

- Les autres gestes qui visent une copie (attribution, acquittement) : non signalés, à rouvrir s'ils montrent le même
  défaut.
- Le choix de la copie retenue par la conversation (`ConversationService`) : inchangé.

## Definition of Done

- [ ] Build passes : api-mail, `nx build weda2`, client-mobile (0 erreur).
- [ ] Tests pass : api-mail, `nx test mss-lib`, `nx test weda2`, client-mobile (0 échec).
- [ ] Tests unitaires weda2, vus rouges : `toEmailView()` ouvre la ligne de la conversation (copie INBOX) et non la
      dernière bulle (copie Envoyés) ; repli sur la dernière bulle sans ligne connue. La spec
      `mail-conversation.component.spec.ts:689` est réécrite selon la règle 1.
- [ ] Tests unitaires mobile, vus rouges : `openEmailView()` ouvre la ligne de la conversation ; repli sur le dernier
      message sans ligne connue.
- [ ] Tests unitaires weda2 et mobile (`MailStateService` / `MailHandlingService`), vus rouges : un « Traité » sur la
      copie Envoyés/M ferme aussi la ligne INBOX/N de même Message-ID, dans la liste, la recherche et le message
      ouvert ; un message d'un autre Message-ID n'est pas touché ; « Remettre à traiter » rouvre les deux copies.
- [ ] Test d'intégration de bout en bout pour `POST` « Traité » (MailHandlingController), règle 1b : sur un message
      présent en deux copies (INBOX et Envoyés), « Traité » sur la copie Envoyés émet l'évènement temps réel
      `MailHandlingChanged` **aussi pour la copie INBOX**, lu comme les tests d'intégration existants de cet
      évènement le lisent, et la copie INBOX relue du serveur est traitée. Cas d'échec : un message d'un autre
      Message-ID ne reçoit aucun évènement. Vu rouge.
- [ ] Test d'intégration en boîte partagée (règle 14) : le délégataire marque « Traité » la copie Envoyés ; l'évènement
      de la copie INBOX est émis pour la boîte, et la trace du geste porte le délégataire, pas le titulaire. Vu rouge.
- [ ] Scénario **E2E-RING-006** (version 1, `mobile: requis`, `angular: requis`) ajouté à
      `Api/Mail/e2e/scenarios.yml` et implémenté dans les deux clients : en mode Conversation, le test dépose un fil
      dont le dernier message est une réponse de la boîte (copie dans Envoyés) au courrier d'un confrère, à traiter.
      Le praticien ouvre la ligne du courrier (vue chat), touche « Vue email » : le message ouvert est le courrier du
      confrère. Il le marque « Traité » : **sans rechargement**, la ligne porte la coche. Second temps : un message que
      la boîte s'est envoyé à elle-même (deux copies) ; depuis la vue chat, « Lire le message complet » sur sa bulle
      ouvre la copie Envoyés ; « Traité » : la ligne INBOX porte la coche sans rechargement.
- [ ] Trou du filet : E2E-RING-006 prouvé rouge sur le bug non corrigé (les deux temps), ligne ajoutée dans
      `conventions/e2e.md` (« un message en plusieurs copies : un geste sur une copie doit se voir sur la ligne »).
- [ ] E2E-CONV-003, E2E-RING-001 et E2E-TRIAGE-008 rejoués verts, attendus inchangés.
- [ ] client-angular : fichiers à commiter sur TFS listés dans le `## Develop log`, avec la raison de chacun.
- [ ] Aucune donnée de santé dans les journaux ni dans les évènements temps réel (dossier, UID et état seulement).

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, Messagerie, affichage en mode Conversation.
- Mobile : `cd Client/Mobile && npm start`, Boîte de réception, mode Conversation.
- Données : un courrier à traiter d'un confrère auquel la boîte a répondu (fil de deux messages, réponse dans
  Envoyés) ; un message que la boîte s'est envoyé à elle-même.

1. Ouvrir la ligne du courrier du confrère : la vue chat s'ouvre. Cliquer « Vue email » : c'est le courrier du
   confrère qui s'affiche, pas la réponse.
2. Marquer « Traité » : la ligne porte la coche aussitôt, sans recharger.
3. Ouvrir le message envoyé à soi-même, « Lire le message complet » sur sa bulle, « Traité » : la ligne de la
   Boîte de réception porte la coche aussitôt.
4. Avec un second poste connecté à la même boîte (délégataire) : refaire 2, la ligne se ferme aussi sur le second
   poste, sans rechargement.
5. « Remettre à traiter » : la ligne se rouvre sur les deux postes.
6. Refaire 1 à 5 sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — correctif d'affichage du suivi du travail, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucun patient manipulé.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées. Le geste reste permis à toute personne rattachée et active, avec un verdict récent
  de l'opérateur (règle 14) ; l'évènement temps réel ne part que vers les personnes de la boîte.
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : aucun acte nouveau. « Traité » reste tracé une fois, au nom de la personne réelle, avec son
  rôle ; mettre à jour plusieurs copies à l'écran n'écrit aucune trace de plus.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui — environnement HDS existant ; aucune donnée de santé nouvelle, les évènements ne portent
  que dossier, UID et état.
- **AIPD / impact RGPD** : inchangée — aucun traitement nouveau.

## Branches
- `api-mail` (pushed) : fix/task-501-vue-email-traite-ferme-l-anneau-de-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/task-501-vue-email-traite-ferme-l-anneau-de-la
- `client-mobile` (pushed) : fix/task-501-vue-email-traite-ferme-l-anneau-de-la — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/task-501-vue-email-traite-ferme-l-anneau-de-la
- `client-angular` (code-only) : forge writes code on the branch currently checked out in `Client/Angular/` (au /start : `feature/nova-mss-weda-integration`, arbre propre) — humain gère branche, commit, push, PR TFS

> Pré-flight 2026-11-29 : tous les repos automatisés sur `develop`. `host` (`Host/Modules`) et `interop` répondent
> pour le plan de contrôle (`--show-prefix` non vide) : noté, non bloquant, aucun des deux n'est dans les Repos.

## Develop log

- Repos touchés : api-mail, client-mobile, client-angular (code seul, sans git).
- DTO publiés : aucun changement de contrat. `contract_impact.py check` : aucun impact pour api-mcp, client-mobile et
  client-angular (avertissements de lecture tolérante préexistants, sans effet).
- Commits :
  - api-mail : `9f349965` fix(handling) — publication à toutes les copies ; `99fbed30` test(e2e) — catalogue
    E2E-RING-006 et option `--also-in` de l'outil e2e ; `5fff153b` test(e2e) — attendu précisé par client.
  - client-mobile : `508b553` fix(mobile) — « Vue email » ouvre la ligne, un geste suit toutes les copies listées ;
    `ea7e31a` test(mobile) — E2E-RING-006.
- **Règle 1 (« Vue email » ouvre la ligne)** :
  - weda2 : `mail-conversation.component.ts`, `toEmailView()` prend `state.openedConversation()` d'abord, puis la
    dernière bulle en repli.
  - mobile : `conversation-chat.page.ts`, `openEmailView()` cherche la copie listée du Message-ID de la route, puis sa
    bulle, puis le dernier message du fil.
- **Règle 2 (un geste met à jour toutes les copies)** :
  - weda2 : `MailStateService.copiesOf` (liste, recherche, message ouvert ; Message-ID nu) et `applyHandling(…,
    messageId?)`. `MailHandlingService.apply` passe le Message-ID du geste, et retire de « À traiter » / « Pour moi »
    chaque copie.
  - mobile : `MailStateService.copiesOf` (liste et message ouvert) et `applyHandling(…, messageId?)`, appelé avec le
    Message-ID par `markHandled` et `markToHandle`. L'évènement temps réel retrouve le Message-ID dans la liste.
- **Règle 3 (temps réel pour toute la boîte)** : `MailHandlingService.PublishAsync` publie aussi `MailHandlingChanged`
  pour les autres copies des Message-ID touchés (`OtherCopiesAsync`, par `GetTargetsByMessageIdsAsync`). La réponse du
  geste et « Annuler » ne portent que les messages désignés. Le geste reste tracé une fois.
- **Preuves rouges** :
  - Intégration api-mail (règle 1b) :
    `FolderOperationsEndToEndTests.HandlingTheSentCopy_NotifiesTheInboxCopyToo_TracesTheDelegate_AndPuttingBackReopensBoth`.
    Vraie pile HTTP, PostgreSQL et Dovecot ; seul le relais temps réel est un substitut. Rouge sur le code d'avant :
    `Expected NotifyMailHandlingChangedAsync(…, "INBOX", 1, …)`, `Received 1 non-matching call (…"Sent"…)`. Vert après.
    Couvre « Traité » et « Remettre à traiter » sur la copie d'Envoyés, l'absence d'évènement pour un autre Message-ID,
    et la trace unique au nom de la délégataire (boîte partagée, règle 14).
  - weda2, unitaires : `mail-handling.service.spec.ts` « un message en plusieurs copies (task-501) » (5 tests) et
    `mail-conversation.component.spec.ts` (« Vue email » ouvre la ligne ; repli). Rouges sur le code d'avant : 6 échecs
    sur les assertions prévues, le repli restant vert. Verts après (129/129 sur les specs ciblées).
  - mobile, unitaires : `mail-handling.service.spec.ts` « a message in several copies (task-501) » (4 tests) et
    `conversation-chat.page.spec.ts` (3 tests « Vue email »). Rouges sur le code d'avant (fichiers de production mis de
    côté par `git stash`) : 6 échecs. Verts après. Le jeu d'essai `makeMail` de `mail-state.service.spec.ts` donnait le
    même Message-ID `'m'` à tous les messages : il en donne un par message (deux messages de même Message-ID sont deux
    copies du même).
  - **E2E-RING-006, trou du filet** : banc `npm run e2e:mss -- --serve-only`, serveur et clients revenus au code
    d'avant le correctif.
    - weda2 : rouge sur « traité sur la copie d'Envoyés : la ligne, sans rechargement » (`Expected "closed"`,
      `Received "open"`), le défaut de la recette.
    - mobile : rouge sur « « Vue email » ouvre la ligne » (`Received …/mail/Sent/3`, attendu `/mail/INBOX/20`).
    - Correctifs clients remis (serveur encore d'avant) : vert sur les deux clients. La recompilation servie est
      prouvée par le passage du rouge au vert.
    - Mutation ciblée weda2, ancien `toEmailView` seul : rouge sur « « Vue email » a ouvert la ligne : « Traité » la
      vise » (`Received /api/v1/mail/folders/Sent/emails/6/status/handled`). Restauré.
- **Écart au plan de la DoD, côté mobile** : le premier temps du scénario (« Lire le message complet » puis « Traité » sur
  la copie d'Envoyés) n'existe pas sur l'application mobile. Une copie d'Envoyés n'y propose pas « Traité » (Envoyés n'a
  jamais d'anneau), constaté sur le banc. Le catalogue le dit (attendu précisé par client, sans changer `clients`), et le
  test mobile joue « Vue email » puis « Traité ». De plus, la liste mobile se relit à chaque retour sur la Boîte de
  réception (`ionViewWillEnter`) : le défaut « sans rechargement » n'y était pas visible du médecin. La mise à jour des
  copies y reste prouvée par les tests unitaires.
- Outil e2e : `message --create … --also-in <dossier>` dépose le même message (même Message-ID) dans un second dossier
  et écrit `copie <dossier> uid=N`. Aides e2e : mobile `createMessageElsewhere(…, { alsoIn })` (rend l'UID de la copie)
  et `deleteMessageElsewhere(sujet, dossier)` ; weda2 `createThreadMessageWithCopyElsewhere`.
- Prévention (règle d'or) : ligne « Trous du filet » dans `conventions/e2e.md` (un message peut exister en plusieurs
  copies ; un geste sur une copie doit se voir sur la ligne).
- Passe qualité (/simplify), faite par relecture du diff de chaque repo :
  - api-mail : aucun nettoyage appliqué.
  - client-mobile : aucun nettoyage appliqué.
  - client-angular : aucun nettoyage appliqué. Le spec `mail-handling.service.spec.ts` a été restauré après un
    `prettier --write` qui reformatait des lignes existantes : seul le bloc ajouté est formaté.
  - Ignorés (porteurs de contrat) : dtos-mss, interop-cda, sdk.
- Build et tests locaux, sur l'état final :
  - api-mail : build 0 erreur ; suite complète 7 931 tests verts, 16 ignorés.
  - client-mobile : `npm run build` vert ; suite complète 2 104 tests verts.
  - client-angular : `nx test mss-lib` 198 fichiers, 2 331 tests verts (PowerShell) ; `nx build weda2` vert.
- Vert marqué (`Tools/green/green.py`) : api-mail `5fff153b`, client-mobile `ea7e31a4`, client-angular (arbre `9107e88f`).
- Poussé : api-mail et client-mobile, branche `fix/task-501-vue-email-traite-ferme-l-anneau-de-la`.
- Étape suivante : `/review task-501 --code`.
- Contrôles mécaniques (2b) : aucune occurrence sur le diff C# ni sur le diff TS ; fins de ligne homogènes (CRLF).
- client-angular, fichiers à commiter sur TFS (branche `feature/nova-mss-weda-integration`, non commités) :
  - `front/libs/mss/src/features/mail/components/mail-conversation/mail-conversation.component.ts` : règle 1.
  - `front/libs/mss/src/features/mail/components/mail-conversation/mail-conversation.component.spec.ts` : tests de la
    règle 1.
  - `front/libs/mss/src/features/mail/services/mail-state.service.ts` : règle 2 (`copiesOf`, `applyHandling`).
  - `front/libs/mss/src/features/mail/services/mail-handling.service.ts` : règle 2 (Message-ID du geste, retrait de
    chaque copie).
  - `front/libs/mss/src/features/mail/services/mail-handling.service.spec.ts` : tests de la règle 2.
  - `front/e2e/mss-e2e/specs/functional.e2e.ts` : E2E-RING-006.
  - `front/e2e/mss-e2e/support/e2e-backend.ts` : `createThreadMessageWithCopyElsewhere`.

### Reprise 1 après /review

- **B1** — un écran qui marque lue une copie que le serveur laisse non lue.
  - Correctif : « traité implique lu » couvre toutes les copies du Message-ID, sauf le geste Ranger, comme l'état.
    `MailHandlingService.HandleAsync` marque lus les messages écrits et leurs autres copies (`MarkReadAsync` sur des
    clés), puis publie le tout.
  - Test : le test d'intégration lit la copie INBOX relue lue, et l'autre message resté non lu.
  - Rouge avant le correctif : « traité implique lu : la copie reçue est lue ». Vert après.
  - Les clients posaient déjà `isRead: true` sur les copies : ce n'est plus un mensonge, ils ne changent pas.
- **B2** — weda2, recherche non couverte.
  - Test : « « Traité » sur la copie d'Envoyés ferme sa copie listée dans les résultats de recherche ».
  - Mutation : retirer `...this.search.mails()` de `copiesOf` fait rougir ce test (1 échec sur 19). Restauré, vert.
- **B3** — dossier dans le journal. Correctif : `NotifyMailHandlingChangedAsync` ne journalise plus le dossier.
  - Test : `MailEnrichmentNotifierLogTests` (dossier `Patients/DUPONT Jean`, journal capturé non vide).
  - Rouge avant le correctif : « Assert.DoesNotContain() Failure: Sub-string found ». Vert après.
- **S1** — les autres copies se lisent par leurs seules clés : `IMailHandlingRepository.GetKeysByMessageIdsAsync`, sans
  état ni biologie. Une lecture par geste, qui sert aussi à B1.
- **S5** — weda2 calculait les copies deux fois. `MailStateService.applyHandling` rend les copies qu'il a corrigées, et
  `MailHandlingService.apply` les retire des listes sans recalcul.
- Relecture de la reprise comme un correctif : les autres appelants de `PublishAsync` (« Remettre à traiter »,
  « Annuler ») gardent la publication à toutes les copies, sans marquer lu. `MarkReadAsync` n'a pas d'autre appelant.
  Le temps réel weda2 ignore le retour d'`applyHandling`. La suite complète d'api-mail est verte.
- Prévention (règle d'or) : `conventions/angular.md` « copies-d-un-message » (B1, B2) ; `conventions/csharp.md`
  « chemin-dans-les-journaux », Occurrences 3 (B3).
- Validations :
  - api-mail : build vert, suite complète 7 932 tests verts, 16 ignorés ; commit `c15a45bf`, poussé.
  - client-angular : `nx test mss-lib` 2 332 tests verts, `nx build weda2` vert, non commité. Fichiers à reporter sur
    TFS en plus du commit « Task 501 » : `mail-state.service.ts`, `mail-handling.service.ts`,
    `mail-handling.service.spec.ts`.
  - client-mobile : inchangé dans cette reprise, son vert de `/develop` tient.
  - Vert marqué : api-mail, client-angular.
- Étape suivante : `/review task-501 --code`.

## Sonar log

Analysé à api-mail `c15a45bf` (2026-11-29, SonarQube 9.9.8, projet `healthplatform-api-mail`), avec la propriété
`sonar.login` (serveur < 10.0). Une analyse complète : begin, build Release, cinq suites avec couverture OpenCover, end.

- Phase 1 (nouveau code) : ✓ Quality Gate OK, new_coverage = 96,1 % (lignes 98,3 %, branches 90,7 %).
- Phase 1, issues : 0 sur le nouveau code (bugs, vulnérabilités, code smells) ; 0 hotspot à revoir.
- Phase 1, tests ajoutés : 0 (cible de couverture du nouveau code atteinte).
- Phase 2 (dette existante) : 0 itération sur 5, non jouée. Toutes les cibles du projet sont tenues : 0 bug, 0
  vulnérabilité, maintenabilité A, couverture 97,5 % ≥ 95 %.
- Aucun commit : HEAD inchangé (`c15a45bf`).
- Build et tests (Release, couverture) :
  - domain 388 ; application 4 397 ; infrastructure 749 ; api 1 399 ;
  - integration 1 399, plus 16 ignorés ;
  - 0 rouge.
- Vert marqué par /sonar (`c15a45bf`).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,1 % | 96,1 % | 0 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

La baseline est la dernière analyse du serveur avant ce run (`459e5769`, task-498).

## Lint log

- Commande : `npx nx affected -t lint --base=origin/next --head=HEAD --parallel=3 --projects=tag:scope:mss`.
- Arbre lu : `feature/nova-mss-weda-integration`, commit humain « Task 501 » (`9107e88f`) plus les 3 fichiers de la
  reprise 1.
- Résultat : **0 erreur**, 13 cibles réussies ; les avertissements sont préexistants et hors task.
- Aucune itération de correction, aucun fichier modifié. Le vert de `/develop` (reprise 1 : `nx build weda2` vert,
  mss-lib 2 332 tests verts) tient.

## Lint mobile log

- `npm run lint` sur `fix/task-501-vue-email-traite-ferme-l-anneau-de-la` (`ea7e31a`) : **All files pass linting**.
- Aucune itération, aucun commit. Le vert de `/develop` tient : build vert, 2 104 tests verts.

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 (angular) est en quarantaine depuis le 2026-10-09
> (task-350). Elle dure depuis 51 jours, et sa correction est due.
>
> ⚠️ **Flaky récurrent** : E2E-SEARCH-004 (angular) en est à sa **5ᵉ occurrence**, toujours avec la même signature
> (`lecture du dossier INBOX : HTTP 500`). Une task de stabilisation est à ouvrir, et elle ne l'est toujours pas.

| Voie | Jouée / réutilisée | Dépôts (HEAD) | Résultat | Durée |
|---|---|---|---|---|
| mobile | jouée | api-mail `c15a45bf`, client-mobile `ea7e31a4` | 88 verts, 0 flaky, 0 rouge, parité verte | montage, suite et démontage complets |
| angular | jouée | api-mail `c15a45bf`, client-angular `3c8093c3` (commits humains « Task 501 »), orchestrateur mobile `ea7e31a4` | 110 verts, 1 flaky, 0 rouge, parité verte | backend démonté |

- Porte (`mss.mail.e2e gate`) : code 0.
- Démontage : les ports 5052, 8100, 4200, 3993, 3465 et 3143 sont libres, et aucun conteneur e2e ne reste.
- Le scénario de la task, E2E-RING-006 v1, est vert sur les deux clients (catalogue et suites à la même version).
  E2E-CONV-003, E2E-RING-001 et E2E-TRIAGE-008 sont rejoués verts.
- Le registre des flaky de `conventions/e2e.md` est mis à jour : E2E-SEARCH-004, occurrence 5.
- Une première tentative de /e2e a attendu l'arrêt de l'environnement de recette, qui occupait les ports
  (`questions/task-501.md`, résolu).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « recherche — un nom de patient sans accent trouve ses messages, puis les messages partiels » (E2E-SEARCH-004)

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
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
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
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ⚠️ flaky | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 1 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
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
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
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

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur indépendant (sous-agent, code seul). Diffs : api-mail `origin/develop...5fff153b`, client-mobile
`origin/develop...ea7e31a4`, client-angular `9107e88f` (commit humain « Task 501 », identique à l'arbre validé).

- 4a (règle 1b) : la publication à toutes les copies est prouvée par
  `FolderOperationsEndToEndTests.HandlingTheSentCopy_NotifiesTheInboxCopyToo_TracesTheDelegate_AndPuttingBackReopensBoth`.
  Vraie pile HTTP, PostgreSQL et Dovecot. Elle a été vue rouge sur le code d'avant. ✅
- 4c : `contract_impact.py check`
  - api-mcp : aucun impact
  - client-mobile : aucun impact
  - client-angular : aucun impact
- 4b, clause DoD : E2E-RING-006 v1 au catalogue, tests mobile et weda2 en `scenario('E2E-RING-006', 1)`. ✅

#### À corriger par la reprise
- **B1** — l'écran marque « lue » une copie que le serveur laisse non lue. Où :
  - weda2 `mail-state.service.ts` (`applyHandling` pose `isRead: true` sur toutes les copies) ;
  - mobile `mail-state.service.ts`, même chose ;
  - serveur : `MarkReadAsync(written)` ne marque que les copies écrites.

  Au rechargement, la ligne INBOX traitée revient en gras ; le compteur de non-lus ne bouge pas. Correctif : « Traité
  implique lu » s'étend aux copies, comme l'état, par Message-ID. Le serveur marque lues toutes les copies dans la même
  passe, hors geste Ranger. Le test d'intégration lit la copie INBOX relue lue, vu rouge.
- **B2** — weda2 : aucun test ne place une copie dans les résultats de recherche. Retirer `...this.search.mails()` de
  `copiesOf` laisse tout vert. Correctif : un test où la ligne n'est que dans la recherche, vu rouge par cette mutation.
- **B3** — `MailEnrichmentNotifier.NotifyMailHandlingChangedAsync` journalise `folder={Folder}`. C'est contraire à
  `conventions/csharp.md` « chemin-dans-les-journaux » : le défaut existait, mais la task l'étend aux dossiers des
  autres copies (`Patients/…`). Correctif : retirer le dossier du journal, comme pour l'attribution.
- **S1** (piège de performance, corrigé dans la même passe) : `OtherCopiesAsync` passe par `TargetsAsync`, avec une
  requête de biologie à chaque geste, même sans autre copie. Correctif : une lecture des seules clés (dossier, UID) par
  Message-ID, qui sert aussi à B1.
- **S5** (qualité, même passe) : weda2 calcule `copiesOf` deux fois par geste ; aligner sur le mobile (le retrait des
  listes dans `applyHandling`).

#### Arbitrage humain
- **S2** — mobile : le temps « Lire le message complet » puis « Traité » sur la copie d'Envoyés n'est pas joué, faute de
  « Traité » sur une copie d'Envoyés dans l'application mobile. Le catalogue précise l'attendu par client. C'est un écart
  au texte de la DoD, porté dans la PR. Recommandation de la forge : garder le comportement mobile (Envoyés n'a jamais
  d'anneau).

#### Non bloquant, noté
- S3 : la règle 3 (second poste) n'est prouvée que par le test d'intégration. E2E-CONV-003, E2E-RING-001 et
  E2E-TRIAGE-008 sont rejoués par `/e2e` (voies complètes).
- S4 : sous « À traiter » ou « Pour moi », retirer une copie d'un autre dossier pose aussi sa pierre tombale de 90 s.
  C'est mineur : le comportement existait pour la copie désignée.

### Passage 2 (revue anticipée) — APPROVED

Relecteur indépendant. Il a lu d'abord le diff de la reprise 1, puis vérifié les constats du passage 1.

- Approuvé à :
  - api-mail `c15a45bf` ;
  - client-mobile `ea7e31a4` ;
  - client-angular `9107e88f` + arbre de travail (3 fichiers de la reprise, non commités).
- B1, B2, B3 : corrigés, preuves rouges plausibles. S1 et S5 : corrigés.
- Relecture des autres appelants de `HandleAsync` et `PublishAsync` (Button, Bulk, vue par étiquettes, Thread, Reply,
  Forward, Move, gestes sur un document, Remettre à traiter, Annuler) et d'`applyHandling` (temps réel weda2) : aucune
  régression. Une seule trace `MailMarkedHandled`, au nom de l'auteur réel (règle 14).
- 4c : aucun impact pour api-mcp, client-mobile et client-angular.

#### Suggestions (non bloquantes, pour une task de prévention)
- Le dossier figure encore dans les journaux de `SseMailEventBroker` (Information) et de `FlagPropagationService`. Le
  défaut existait avant la task. La convention « chemin-dans-les-journaux » en est à 3 occurrences : c'est le signal
  qu'une task de prévention est à ouvrir.
- Pas d'index sur `Mails.MessageId` : `GetKeysByMessageIdsAsync` parcourt la table une fois par geste, sans lecture de
  plus qu'avant la task. À mesurer au banc (règle d'or 5).
- Le geste Ranger publie ses copies sans les marquer lues, alors que les clients posent `isRead: true` dès qu'un message
  est traité. Le défaut existait avant la task.

#### Arbitrage humain (inchangé)
- S2 : sur mobile, le premier temps du scénario (« Traité » sur la copie d'Envoyés) n'existe pas. Il est porté dans la PR.


### Validation finale — APPROVED

- Build et tests :
  - api-mail : vert de /sonar réutilisé (`c15a45bf`) ;
  - client-mobile : vert de /develop réutilisé (`ea7e31a4`) ;
  - client-angular : rejoué, car le HEAD a changé (`3c8093c3`, commit humain identique à l'arbre approuvé). mss-lib
    2 332 tests verts, `nx build weda2` vert.
- DoD : tests unitaires (weda2 et mobile), test d'intégration de la règle 1b, test en boîte partagée et scénario
  E2E-RING-006 présents. Trou du filet consigné dans `conventions/e2e.md`. Fichiers client-angular listés et commités
  par l'humain. L'écart S2 (mobile) est porté dans les PR.
- 4b : `## E2E log` vert (mobile 88, angular 110 et 1 flaky), parité verte.
- 4c : aucun impact pour api-mcp, client-mobile et client-angular.
- Revue du diff depuis l'approbation : rien de nouveau (api-mail et mobile inchangés ; client-angular = commit de
  l'arbre approuvé).
- Branches à jour avec `origin/develop` : aucun merge nécessaire.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/385, label `awaiting-human-merge`.
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/140, label
  `awaiting-human-merge`. À merger après api-mail (règle 11).
- client-angular : code seul. L'humain a commité sur TFS, branche `feature/nova-mss-weda-integration` : « Task 501 »
  `9107e88f` (version initiale) et `3c8093c3` (reprise 1 : `mail-state.service.ts`, `mail-handling.service.ts`,
  `mail-handling.service.spec.ts`). Arbre propre, il reste la PR TFS à ouvrir.

## Timings

*(généré par `tools/timing/report.sh --task task-501 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 25 s | — | — | — | — |
| /develop | ok | 16 min 27 s | 7 (1 min 20 s) | 17 (27 min 48 s) | — | api-mail 4B/12T, client-mobile 1B/3T, client-angular 2B/2T |
| /review-code | ok | 5 min 42 s | — | — | — | — |
| /sonar | ok | 12 min 20 s | 1 (56 s) | 5 (8 min 27 s) | 2 (56 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 34 s | — | — | — | — |
| /lint-mobile | ok | 25 s | — | — | — | — |
| /e2e | ok | 31 min 13 s | — | — | — | e2e ×3 (29 min 47 s) |
| /review | ok | 2 min 24 s | 1 (12 s) | 1 (41 s) | — | client-angular 1B/1T |
| /tech-writer | ok | 1 min 37 s | — | — | — | — |
| **Total cycle** | | **1 h 11 min** | **9 (2 min 30 s)** | **23 (36 min 58 s)** | **2 (56 s)** | |

Autres commandes mesurées : lint ×2 (30 s)

## Merged

- 2026-11-29, après validation humaine (`/merge task-501 --i-tested`), squash-merge dans l'ordre api-mail puis mobile :
  - api-mail : `a8f249c0` (PR #385 fermée) ;
  - client-mobile : `2ddc16a7` (PR #140 fermée).
- Label `awaiting-human-merge` retiré des deux PR. Branches `fix/task-501-vue-email-traite-ferme-l-anneau-de-la`
  supprimées (distante et locale), clones revenus sur `develop`.
- client-angular : géré par l'humain (TFS).
- CI `develop` : api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46310884176,
  mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/46310905530.
- Staging : aucune branche `forge/staging-task-*` (task lancée hors `/forge`).
