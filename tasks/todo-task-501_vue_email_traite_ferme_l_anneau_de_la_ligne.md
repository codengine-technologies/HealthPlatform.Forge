# todo-task-501.md — Vue email : « Traité » ferme l'anneau de la ligne

**Repos**: api-mail, client-angular, client-mobile
**Dependencies**: task-497, task-500
**Epic**: E027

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
