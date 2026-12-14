# todo-task-524.md — Menu de dossier : tout marquer comme lu, tout traiter, vider la Corbeille

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
**Reprises**: 2
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: E024

Décision humaine du 13 décembre 2026 pour « Tout marquer comme traité » : ignorer et compter le message si une copie est hors périmètre, sans modifier aucune copie.

Décision humaine du 13 décembre 2026 pour task-524 uniquement. Dans `Client/Angular/front/libs/mss/src/core/`, seuls les contrats, les appels HTTP et leurs tests sont autorisés.
Le marqueur du hook a été testé en local puis retiré avant synchronisation, car il ouvre tous les chemins gelés de tous les couloirs. Le réactiver localement uniquement pendant les éditions autorisées de cette tâche.

> Demande humaine du 2026-12-12 : « quelle option de menu on pourrait placer dans les répertoires IMAP, comme par
> exemple "tout marquer comme lu", "tout acquitter" etc ».
>
> Arbitrages de l'humain, le même jour :
> - **périmètre** : le niveau 1 seul, sur les deux clients : tout marquer comme lu, tout marquer comme traité, vider
>   la Corbeille ou les Indésirables, et un raccourci « Voir les résultats à acquitter ». Le niveau 2 (sous-dossier
>   sous la Réception, actualiser, déplacer tout le contenu) viendra dans une task suivante ;
> - **pas d'acquittement groupé** : l'acquittement d'un résultat de biologie reste un acte par résultat. Le menu
>   propose à la place « Voir les résultats à acquitter » ;
> - **« Tout marquer comme lu » dans une boîte partagée** : toute personne rattachée peut le faire. Dans une boîte
>   partagée, la confirmation dit que les messages seront lus pour toutes les personnes de la boîte ;
> - **vider la Corbeille ou les Indésirables** : le titulaire et les membres d'une adresse organisationnelle, jamais
>   un délégataire ;
> - **trace** : **une ligne par action**, qui porte la liste des messages touchés. L'historique d'un message retrouve
>   cette ligne ;
> - **pas d'action inverse** dans le menu (« tout non lu », « tout remettre à traiter ») : le toast « Annuler », juste
>   après l'action, suffit.

## Objectif

Le praticien agit sur un dossier entier depuis son menu, sans sélectionner les messages page par page. Il vide la
Réception de ses non-lus après une absence, clôt d'un geste un dossier dont tout a été vu, et vide sa Corbeille.
Aujourd'hui, le menu d'un dossier ne propose que créer, renommer et supprimer, et seulement sur les dossiers
personnels. La Réception, les Envoyés, la Corbeille, les Indésirables et les étiquettes n'en ont aucun.

### Ce qui est établi

- **Le menu existe sur les dossiers personnels seulement.**
  - weda2 : `libs/mss/src/features/mail/components/mail-folder-item/mail-folder-item.component.html`, bouton `⋯`
    (`folder-context-menu-btn`), affiché `@if (isCustomFolder)`.
  - Mobile : `mail-folder-item.component.html` émet `folderMenu`, et `mail-folder-list.component.ts` ouvre une
    feuille d'actions (Nouveau sous-dossier, Renommer, Supprimer), seulement `@if (isCustom)`.
- **Les actions groupées du serveur prennent toutes une liste explicite de messages**, jamais un dossier :
  - `PUT api/v1/Mail/folders/{f}/emails/bulk/status/read` (`MailController`) ;
  - `PUT api/v1/Mail/folders/{f}/emails/bulk/status/handled` (`MailHandlingController`). Il exclut et compte les
    comptes rendus de biologie en attente d'acquittement ; « Annuler » passe par `PUT …/emails/status/handled/undo` ;
  - `DELETE api/v1/Mail/folders/{f}/emails/bulk`, purge définitive depuis la Corbeille ;
  - `POST api/v1/mail/bulk-actions` (task-448), 2 000 messages au plus, périmètre figé, une trace par message.
- **Une boîte cible compte environ 10 000 messages** : le client ne peut pas envoyer la liste d'un dossier entier.
  L'action « dossier entier » est donc une opération du serveur.
- **L'acquittement de biologie** se fait un document à la fois (`POST medical-documents/{id}/biology-ack`), et
  task-448 l'a exclu des actions groupées. La file des résultats à acquitter existe
  (`GET biology-acks/pending-mail-uids/page`, `GET biology-acks/pending-summary`).
- **Le journal d'audit se filtre par message** : `AuditTraceFilterDto` porte `MailUid` et `MailMessageId`
  (`GET api/v1/audit/traces`).
- **Identifiant canonique disponible côté serveur** : `Mail.Id` est un GUID stable de la ligne de message en base.
  `MailDto` n'expose actuellement que l'UID IMAP, le dossier et le `Message-ID` RFC 5322 ; l'UID est propre au
  dossier et à son `UIDVALIDITY`, et le `Message-ID` n'est pas une clé interne garantie unique.
- **Modèle actuel du journal** : une ligne `audit_traces` ne porte qu'un `MailUid` et un `MailMessageId` ; le journal
  est partitionné par mois, écrit en lots via un canal asynchrone, et relu sous RLS par boîte.
- **api-mcp** ne lit aucune de ces routes. Une route ajoutée n'est pas un impact de contrat.

### Règles

1. **Le menu s'ouvre sur tout dossier** : système, personnel et étiquette. Les entrées dépendent du dossier :

   | Entrée | Réception, personnels, étiquettes | Envoyés, Brouillons | Corbeille | Indésirables |
   |---|---|---|---|---|
   | Tout marquer comme lu | oui | non | oui | oui |
   | Tout marquer comme traité | oui | non | non | non |
   | Voir les résultats à acquitter | oui, s'il en reste dans le dossier | non | non | non |
   | Vider la Corbeille / Vider les Indésirables | non | non | oui | oui |
   | Créer, renommer, supprimer (existant) | dossiers personnels, comme aujourd'hui | non | non | non |

   L'ordre suit le compteur affiché par le dossier (task-454) : « Tout marquer comme traité » en premier quand le
   compteur montre « À traiter », « Tout marquer comme lu » en premier quand il montre « Non lus ».
2. **Périmètre figé à la confirmation.** L'action touche les messages présents dans le dossier au moment où le
   praticien confirme, et seulement eux. Un message arrivé pendant l'action n'est jamais touché : un résultat urgent
   arrivé à ce moment ne doit pas être marqué lu ou traité sans avoir été vu. Pour une étiquette, le périmètre est
   celui de la vue de l'étiquette.
3. **Tout marquer comme lu** : sans confirmation dans une boîte personnelle. Dans une boîte partagée (délégation ou
   adresse organisationnelle), une confirmation dit : « Ces {N} messages seront marqués comme lus pour toutes les
   personnes qui travaillent sur cette boîte. » Toute personne rattachée peut le faire. Un toast « {N} messages
   marqués comme lus » propose « Annuler », qui remet non lus exactement ceux que l'action a touchés.
4. **Tout marquer comme traité** reprend les règles du traitement groupé d'aujourd'hui :
   - seuls les messages à traiter changent d'état ;
   - un compte rendu de biologie en attente d'acquittement reste à traiter, et il est compté ;
   - un message attribué à une autre personne reste à traiter (task-457).

   Une confirmation donne le nombre : « Marquer {N} messages comme traités ? » Le toast dit « {N} traités, {M} restent
   à traiter : compte rendu à acquitter » et propose « Annuler ».
5. **Aucun acquittement groupé.** « Voir les résultats à acquitter » ouvre la file d'acquittement filtrée sur ce
   dossier. C'est une navigation, pas un acte : rien n'est acquitté.
6. **Vider la Corbeille / Vider les Indésirables** : suppression définitive. Une confirmation donne le nombre exact
   et dit « Cette action est irréversible ». Pas d'« Annuler ». Seuls **le titulaire** et **les membres d'une adresse
   organisationnelle** voient l'entrée, et le serveur refuse un délégataire (403, ProblemDetails). Pour le délégataire,
   l'entrée n'est pas affichée.
7. **Traçabilité (règle 14, arbitrage humain)** :
   - **Une ligne d'audit par action groupée**, au nom de la personne réelle (RPPS, nom PSC, rôle). Elle porte la boîte,
     le dossier ou la vue d'étiquette, l'instant, l'action, le résultat et **les `Mail.Id` des messages effectivement
     traités avec succès**. Le périmètre demandé, le nombre traité et le nombre ignoré/échoué sont conservés pour
     distinguer une réussite complète, partielle ou échouée. Les identifiants IMAP observés au moment de l'action
     (`FolderPath`, `MailUid`, `UIDVALIDITY`) peuvent être conservés comme contexte, mais ne sont pas la clé de liaison.
   - **Stockage** : ajouter à la trace un tableau PostgreSQL `uuid[]` de `Mail.Id`, persisté sur la même ligne que
     l'action et indexé par GIN. Cela garde l'événement atomique et permet la recherche inverse par message dans le
     journal partitionné. Ne pas écrire une trace par message puis tenter de les regrouper ; ne pas créer une table
     de liaison séparée pour cette task.
   - **Historique d'un message** : `GET audit/traces` accepte un filtre `MailId` (GUID de `Mail.Id`) qui retrouve
     aussi toute action groupée dont le tableau de cibles contient ce message. Les filtres existants `MailMessageId`
     et `MailUid` restent compatibles avec les anciennes traces et les gestes unitaires ; ils ne sont pas la clé du
     nouveau lien groupé. Exposer `Mail.Id` au client via `MailDto` ou ajouter une route serveur qui résout le message
     courant en `Mail.Id`, puis adapter le parcours d'historique.
   - **« Annuler » écrit sa propre ligne**, reliée à l'action d'origine par son identifiant de trace (`RelatedActionId`).
   - Les cibles sont uniquement des identifiants et des métadonnées d'action : aucun sujet, contenu, destinataire,
     identifiant patient ou donnée clinique ne doit être ajouté à cette trace groupée.
   - L'état « traité » de chaque message garde son auteur, comme aujourd'hui : le détail dit « Traité par {personne}
     le … ».
8. **Accès** : un délégataire ou un membre sans verdict récent de l'opérateur ne voit ni n'agit (règle 14), comme
   pour toute action. Hors ligne, les entrées sont désactivées : ce sont des actions du serveur.
9. **Erreurs** en ProblemDetails (règle 12). Un message déjà supprimé par une autre personne pendant l'action est
   ignoré, compté et rendu dans la réponse. Il ne fait jamais échouer l'action.
10. **Aucune donnée de santé** dans les journaux, les toasts ni les confirmations : seulement des nombres et le nom du
    dossier.

### Hors périmètre

- Créer un sous-dossier sous la Réception, actualiser un dossier, déplacer tout le contenu vers un autre dossier :
  task suivante (niveau 2).
- Toute action inverse dans le menu (« tout non lu », « tout remettre à traiter »).
- Supprimer définitivement hors de la Corbeille et des Indésirables, et rattacher tout un dossier à un patient.

## Definition of Done

- [ ] Build passes : api-mail, dtos-mss (si le contrat change), `nx build weda2`, client-mobile (0 erreur).
- [ ] Tests pass : api-mail, `nx test mss-lib`, `nx test weda2`, client-mobile (0 échec).
- [ ] Tests unitaires des services d'api-mail, chacun vu rouge. Ils couvrent :
  - le périmètre figé : un message arrivé après la confirmation n'est pas touché ;
  - « tout traiter » : les messages déjà traités restent intacts ; la biologie en attente est exclue et comptée ; un
    message attribué à une autre personne est exclu ;
  - « vider » : refusé à un délégataire, accepté pour le titulaire et pour un membre ;
  - un message disparu pendant l'action est ignoré et compté ;
  - une seule ligne d'audit porte les `Mail.Id` des messages effectivement traités, les comptes demandé/traité/ignoré,
    et n'inclut ni sujet ni donnée clinique ; le filtre `MailId` retrouve cette ligne ;
  - l'écriture du parent et de sa liste de cibles est atomique et la recherche inverse utilise l'index GIN.
- [ ] Test d'intégration de bout en bout pour **« Tout marquer comme lu »**. Sur un dossier de 3 messages non lus, plus
      un 4ᵉ déposé après la confirmation : les 3 sont lus (relus du serveur), le 4ᵉ reste non lu, la réponse dit 3.
      « Annuler » les remet non lus. Une seule ligne d'audit porte les 3 `Mail.Id`, au nom de la personne réelle ;
      une deuxième ligne d'audit décrit l'annulation et référence l'action d'origine.
      Vu rouge (règle 1b).
- [ ] Test d'intégration de bout en bout pour **« Tout marquer comme traité »**. Sur un dossier qui contient un message
      à traiter, un déjà traité par une autre personne, un compte rendu de biologie en attente et un message attribué à
      une autre personne :
  - seul le premier devient traité (relu du serveur) ;
  - les trois autres sont intacts ;
  - la réponse compte la biologie écartée et le message attribué ;
  - « Annuler » remet le premier à traiter.

  Vu rouge (règle 1b).
- [ ] Test d'intégration de bout en bout pour **« Vider la Corbeille »** :
  - le titulaire vide une Corbeille de 2 messages : ils n'existent plus côté serveur ;
  - un délégataire reçoit un 403 en ProblemDetails, et rien n'est supprimé.

  Vu rouge (règle 1b).
- [ ] Test d'intégration où **deux personnes travaillent sur la même boîte** : la délégataire fait « Tout marquer
      comme lu ». La ligne d'audit porte la délégataire (RPPS, rôle), jamais le titulaire. Le titulaire voit les
      messages lus. `GET audit/traces?MailId=…` avec le `Mail.Id` d'un message cible rend exactement une fois la ligne
      d'action groupée. Vu rouge (règle 1b).
- [ ] Migration obligatoire du journal mutualisé : colonne `uuid[]` des `Mail.Id` sur `audit_traces`, index GIN,
      migration du contrat DTO/filtre pour `MailId`, et mise à jour du drain, lecteur, projection et clients. Les traces
      historiques gardent leurs champs unitaires et restent lisibles ; aucune reprise des anciennes traces n'est
      requise. L'ajout d'identifiants de message respecte la conservation et le périmètre RLS par boîte existants.
- [ ] Test d'audit partiel : les cibles listées sont exactement celles traitées avec succès ; un message disparu ou
      refusé n'est pas présenté comme modifié, et les comptes succès/ignoré/échec correspondent à la réponse.
- [ ] Test de recherche inverse : filtrer par `MailId` d'un message cible retourne la ligne groupée une fois ; un
      identifiant non ciblé ne retourne pas cette ligne. Vérifier également l'index GIN sur une partition réelle.
- [ ] Tests de composant weda2 et mobile, chacun vu rouge :
  - le menu s'ouvre sur un dossier système et sur une étiquette, avec les entrées du tableau des règles ;
  - l'ordre suit le compteur affiché ;
  - la confirmation de boîte partagée apparaît pour « Tout marquer comme lu » ;
  - « Vider » est absent pour un délégataire ;
  - le toast et « Annuler » fonctionnent ;
  - les entrées sont désactivées hors ligne.
- [ ] `data-testid` sur tout élément ajouté ; aucun texte en dur hors de la convention de chaque client.
- [ ] Contrat : dtos-mss publié si les requêtes ou réponses sont nouvelles, consommateurs .NET adaptés ;
      `contract_impact.py check` sans impact non adapté.
- [ ] Scénarios ajoutés à `Api/Mail/e2e/scenarios.yml` (version 1, `mobile: requis`, `angular: requis`) et
      implémentés dans les deux clients. Chaque résultat est relu du serveur.
  - **E2E-FOLDER-005**, tout marquer comme lu : le test dépose 3 messages non lus dans la Réception, le praticien
    ouvre le menu de la Réception et choisit « Tout marquer comme lu ». Le compteur tombe à 0, les 3 messages sont lus.
    « Annuler » les remet non lus.
  - **E2E-FOLDER-006**, tout marquer comme traité : 2 messages à traiter, dont un compte rendu de biologie en attente,
    puis « Tout marquer comme traité » depuis le menu. Un message est traité, la biologie reste à traiter, et le toast
    le dit.
  - **E2E-FOLDER-007**, vider la Corbeille : 2 messages mis à la Corbeille, puis « Vider la Corbeille » et
    confirmation. La Corbeille est vide.
- [ ] Aucune donnée de santé dans les journaux, les toasts ni les confirmations.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, ouvrir la messagerie.
- Mobile : `cd Client/Mobile && npm start`, ouvrir la boîte.
- Données : depuis une autre boîte, envoyer 4 messages à la boîte de test, dont un compte rendu de biologie avec une
  anomalie. Mettre 2 autres messages à la Corbeille.

1. weda2, Réception, compteur « Non lus » : ouvrir le menu `⋯` de la Réception. On voit « Tout marquer comme lu » en
   premier, puis « Tout marquer comme traité » et « Voir les résultats à acquitter ».
2. « Tout marquer comme lu » : le compteur tombe à 0, le toast dit « 4 messages marqués comme lus ». « Annuler » :
   les 4 messages redeviennent non lus.
3. Basculer le compteur sur « À traiter » : « Tout marquer comme traité » passe en premier. Le choisir et confirmer.
   Le toast dit « 3 traités, 1 restent à traiter : compte rendu à acquitter ». Le compte rendu reste dans « À traiter ».
4. « Voir les résultats à acquitter » : la file d'acquittement s'ouvre, filtrée sur la Réception. Rien n'est acquitté.
5. Corbeille, menu : « Vider la Corbeille ». La confirmation dit « 2 messages, action irréversible ». Après
   confirmation, la Corbeille est vide.
6. Se connecter en délégataire sur la même boîte. Le menu de la Corbeille ne propose pas « Vider ».
   « Tout marquer comme lu » sur la Réception affiche la confirmation de boîte partagée.
7. Journal d'audit de la boîte : une seule ligne par action, au nom de la personne qui a agi. Ouvrir l'historique d'un
   des messages : la ligne d'action y figure.
8. Refaire 1 à 6 sur le mobile, par l'appui sur le dossier ou le bouton d'options.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur. Organisation du travail sur des messages déjà reçus, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable, aucun échange ni document nouveau.
- **INS** : non applicable, aucun patient manipulé ni identifié.
- **Authentification PS** : inchangée. Session PSC (e-CPS) de la messagerie ; les actions exigent la session en
  ligne.
- **Habilitations** :
  - « Tout marquer comme lu » et « Tout marquer comme traité » : toute personne rattachée (titulaire, délégataire,
    membre) avec un verdict récent de l'opérateur (règle 14).
  - « Vider » : titulaire et membres d'une adresse organisationnelle seulement (arbitrage humain du 2026-12-12).
  - Les messages attribués à une autre personne ne sont pas traités.
- **Interop CI-SIS** : non applicable, aucun document CDA produit. L'état « lu » est le drapeau IMAP standard
  `\Seen`.
- **Tracé PGSSI-S** : une ligne d'audit par action, au nom de la personne réelle (RPPS, nom PSC, rôle), avec la boîte,
  le dossier, l'instant, l'action, le nombre de messages et la liste de leurs identifiants. L'historique d'un message
  la retrouve. « Annuler » écrit sa propre ligne. Conservation inchangée : famille `HealthDataAccess`, 3 653 jours.
- **Suppression de données vues par le médecin (règle 7c, point 5)** : « Vider la Corbeille / les Indésirables » est
  une suppression définitive voulue par la personne qui la déclenche, confirmée avec le nombre exact. Elle est décidée
  par l'humain dans cette task (arbitrage du 2026-12-12).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui. Base de la boîte et journal d'audit dans l'environnement HDS existant ; aucune donnée de
  santé nouvelle.
- **AIPD / impact RGPD** : inchangée. Même traitement (état de travail des messages, purge de la Corbeille), étendu à
  un dossier entier par geste.

## Branches

Dérogation humaine du 13 décembre 2026 pour développer dans cette session Orca, avec appel explicite des hooks.

- `api-mail` (pushed) : feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout
- `client-angular` (pushed, TFS) : feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout

- `dtos-mss` (pushed) : feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/hpf-task-524-menu-de-dossier-tout-marquer-lu-tout

## Develop log

- Serena : indisponible (aucun serveur exposé à Codex), repli git grep.
- Contrats 40442b9, build local vert, [CI 662](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/49160399569) verte, paquet 662.0.0 publié. Blazor hors périmètre, comme pour task-508.
- API 559abd21 local, restauration 662.0.0 réussie après NU1301 (401) en utilisant l’authentification GitHub de la session. Aucun changement de configuration persistant.
- Étape 4 reprise après [arbitrage](../questions/task-524.md). Toute copie hors de la sélection exclut le message, compté comme ignoré, sans changer l’état de lecture ni de traitement des copies.
- Dépôts concernés : dtos-mss, api-mail (658.0.0 → 662.0.0), client-angular, client-mobile. Aucun changement interop.
- API, preuves rouges puis vertes sur le pipeline HTTP réel (PostgreSQL et Dovecot), filtre FolderAction dans FolderOperationsEndToEndTests :
  - OutsideCopy, DelegateReadsThree, Handled et Empty ont d’abord obtenu 404. Après implémentation, relecture des deux copies inchangées, du message indépendant traité, des exclusions de biologie et d’attribution et de l’auteur antérieur. Délégataire refusé pour la purge (403 ProblemDetails), titulaire autorisé.
  - DelegateReadsThree relit 3 messages lus et le quatrième non lu, puis l’annulation, les deux traces liées, la délégataire réelle, le filtre MailId positif et négatif et l’index GIN d’une partition. La mutation qui conserve le jeton après lecture a fait échouer le contrôle du rejeu (ligne 80).
  - UnopenedFolderAndDisappearingMessage a reçu 0 cible au lieu de 2 avant enrichissement du dossier. Une cible disparue est comptée et exclue du tableau de l’unique trace, vérifiée après drainage du journal.
  - TagPending a obtenu 404 avant création de la route. Vérification des UID filtrés, de l’absence d’acquittement et du périmètre du traitement par étiquette.
  - FolderActionTests, 5 cas rouges en neutralisant contrôle des rôles, intersection et exclusions, mutations retirées. Seuls les jetons et les comptes transitent pour les gestes de dossier. Redis GETDEL entre réplicas, avec repli mémoire dans les hôtes sans Redis.
  - Handle_OnlySuccessfulConfirmedTargetsAreAudited, test unitaire du service. Mutation du tableau MailIds en tableau vide, échec sur Assert.Single à la ligne 89. Mutation retirée, 4 528 tests applicatifs réussis après cet ajout. Les six tests HTTP passent également après retrait de la mutation du rejeu.
- client-angular a8ba771b, menu et historique. Compilation weda2 réussie et 5 249 tests réussis sur mss-lib et weda2. Menu Réception, étiquette et paramètre MailId vus rouges avant implémentation. Tests de confirmation, annulation, ordre, rôle, mode hors ligne et réunion des traces.
- client-mobile 22ef9fe, feuille de dossier et file de biologie. Compilation réussie et 2 327 tests ChromeHeadless réussis. 3 puis 5 échecs avant implémentation, dont confirmation, ordre, rôle et raccourci de biologie.
- E2E-FOLDER-005, 006 et 007 version 1 sur chaque client. Mutation Playwright temporaire du POST /mail/folder-actions en succès sans écriture. Les 6 tests ont échoué sur la relecture du serveur (3 non lus, message non traité, Corbeille non vide). Mutation retirée. Banc partagé, 3/3 réussis par client après correction du badge mobile et de l’annulation pendant l’animation Ionic. Type-check des deux suites réussi après formatage. Ces essais ciblés ne remplacent pas la porte /e2e.
- Passe qualité intégrée avant publication, revue directe des diff en l’absence de /simplify natif. Réutilisation des composants, relecture forcée des compteurs mobiles, invalidations de cache par lots bornés, jetons à usage unique et isolation des boîtes. Pas de changement de la chaîne. Contrats exclus de la passe.
- contract_impact.py check indique aucun impact pour api-mcp, client-mobile et client-angular, avec avertissements de lecture tolérante.

- API 229767c0, actions de dossier et audit, publiée après le contrôle de compilation. Build Release et 8 611 tests réussis, 17 ignorés. Après ajout du dernier test seul, suite application rejouée intégralement (4 528 au lieu de 4 527), soit 8 612 réussites au total sans double compte.
- Autocontrôle des 15 critères effectué, vérifications automatisées ci-dessus. L’index GIN et la persistance atomique sont vérifiés en intégration réelle. Les essais manuels restent à faire. Le périmètre est figé au dénombrement avant confirmation puis réduit aux cibles toujours valides. Une arrivée entre affichage et validation reste exclue.
- Marqueurs verts enregistrés sur dtos-mss, api-mail, client-angular et client-mobile. Étape suivante /review task-524 --code.

### Reprise 1 après /review

- B1. FolderAction_ExternalUnreadAfterRead reçu 0 au lieu de 1. FolderAction_WarmListing avec mutation supprimant le dernier UID du relevé a reçu 1 au lieu de 2. Lecture directe des UID, de la génération et des drapeaux IMAP, même si le cache est chaud. Le second client ajoute un message avant le dénombrement.
- B2. FolderAction_HeaderOnlyReport reçu (1 traité, 0 écarté) au lieu de (0, 1). Vérification de MailContents et enrichissement des en-têtes seuls avant le traitement, y compris les étiquettes. Arrêt si la synchronisation est incomplète.
- B3. Handle_OnlySuccessfulConfirmedTargetsAreAudited en erreur en simulant la panne du miroir. En intégration, FolderAction_MirrorFailureAfterStore a obtenu HTTP 500 sous mutation qui laissait remonter l’erreur PostgreSQL. Relecture du drapeau sur Dovecot et de la trace malgré une contrainte temporaire bloquant le miroir. Les suites locales ne retirent plus les succès de la trace. FolderAction_WarmListing vérifie les deux Mail.Id de la purge. Migration 20261213214700 additive relue, aucun fichier compagnon généré par FluentMigrator, HasMigrationsToApplyUp faux avec le coureur du registre.
- B4. InboxPage et InboxBiologyAckChipComponent ont échoué sur la sortie et l’activation de la file. Le chargement du dossier complet conserve sa pagination pendant le filtrage, la puce se resynchronise sur l’étiquette. Tests ciblés 115/115, mobile e478019, build et 2 329 tests réussis.
- B5. FolderAction_UndoRestoresImplicitAndExplicitHandling a retrouvé 4 états au lieu d’un. Annuler conserve seulement l’état explicite antérieur et retire le traitement pour les états implicites, sous garde temporelle.
- B6. Les réponses par MailId et Message-ID sont disjointes. Sans fusion des cibles, échec dans les deux ordres, puis 12/12. Angular ce557caf, build et weda2 réutilisés par Nx, mss-lib rejoué (2 564 réussites), total 5 250.
- Prévention par tests de régression. Le banc de développement de 5 réplicas lancé séparément à 22 h 23 verrouille les binaires Debug. Aucun processus tiers arrêté. Preuves API en Release, 11/11 tests HTTP ciblés. Commit api-mail 8b0d5284 publié. Build Release et 8 618 réussites, 17 ignorés. Marqueurs verts à jour.

### Reprise 2 — api-mail 1e8251f1

- FolderAction_HandlingFailure_PreservesUndoOrAuditsOnlyNewReads, deux cas rouges sur HTTP et PostgreSQL avant correction (524-r2red.log). N1 conservait 1 état sur 4. B3 ne produisait aucune trace MailRead liée au traitement échoué malgré le STORE sur Dovecot.
- N1. Suppression et restauration dans la même transaction, garde sur état et horodatage, contrôle des nombres de lignes. B3. Recherche des non-lus sous verrou IMAP et journalisation distincte des seuls passages à lu en cas d’échec, aucun message compté traité. Tests verts 13/13 (524-r2proof.log), puis suite complète Release après simplification des signatures, build sans avertissement, 8 620 réussis dont 1 496 en intégration, 17 ignorés (524-full5.log). Relecture manuelle du diff en repli de /simplify. Push contrôlé, marqueur vert renouvelé. Autres dépôts inchangés.

## Stitch design log

Stitch indisponible dans cette session (outil list_projects absent). Réutilisation des composants Ionic de mail-folder-item, mail-folder-list et inbox.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : reviewer indisponible (outil Claude Agent et Opus 5.5 absents), repli généraliste indépendant. Serena : indisponible, repli git grep. Diff relu à 229767c0, a8ba771b, 22ef9fe et 40442b9.
Contrats : api-mcp : aucun impact, client-mobile : aucun impact, client-angular : aucun impact. Catalogue 005/006/007 v1 conforme dans les deux clients.
Règle 1b : lecture, historique et index → DelegateReadsThree (404 puis mutation rejeu). Disparition → UnopenedFolder (0 au lieu de 2). Biologie et attribution → Handled (404). Copies → OutsideCopy (404). Purge → Empty (404). File → TagPending (404).

#### À corriger par la reprise

- B1. FolderActionService 72–83. Relire UID, génération et drapeaux IMAP sans cache avant confirmation, tester avec un deuxième client.
- B2. Même zone. Vérifier les en-têtes seuls par enrichissement, y compris les étiquettes, avant de traiter la biologie.
- B3. FolderActionService 175–209, ImapService.FolderActions 29–47. Une panne après STORE ou EXPUNGE ne doit pas faire disparaître les succès du journal. Vérifier aussi les cibles de la trace de purge, et l’absence de migration en attente (règle 7c).
- B4. inbox.page.ts 204–215. La file mobile doit charger les vrais UID, activer la puce, respecter l’étiquette puis restituer le dossier complet.
- B5. FolderActionService 196–200. Restaurer l’état implicite ou explicite antérieur en annulant le traitement.
- B6. mss-audit.component.spec.ts 119–121. Séparer les réponses historique et groupée, vérifier les deux ordres et le rouge sans fusion.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

Relecture indépendante du diff de reprise, repli git grep (Serena indisponible). B1, B2, B4, B5 nominal et B6 vérifiés, migration vérifiée. Preuves rouges et vertes de reprise ci-dessus, contrôle 4c sans impact api-mcp, client-mobile et client-angular.

#### À corriger par la reprise

- N1. FolderActionService 212–215, MailHandlingRepository 192–203 et 421–450. Rendre atomique l’annulation mixte et tester un refus de la seconde écriture.
- B3 (récidive). FolderActionService 217–221. Couvrir et tracer le passage à lu si la persistance du traitement échoue après STORE, avec drapeaux mixtes.

Deux corrections autonomes. Règle 1b, preuves manquantes sur ces deux pannes intermédiaires.

### Passage 3 (revue anticipée) — APPROVED

- approved at api-mail 1e8251f1, dtos-mss 40442b9, client-angular ce557caf, client-mobile e478019.
- Revue indépendante par sous-agent généraliste, git grep en repli de Serena indisponible. N1 et B3 résolus, aucun autre appelant de production touché, B1 B2 B4 B5 B6 restent validés. Aucun arbitrage.
- Règle 1b vérifiée avec les preuves de la fiche, notamment les deux pannes de la reprise 2 (1 état sur 4 et trace liée absente avant correction). Suite Release 8 620 réussites, 17 ignorés. Relecture sans nouveau build. E2E-FOLDER-005/006/007 v1 au catalogue et dans les deux clients.
- Contrôle 4c rejoué, code 0, avertissements de lectures tolérantes.

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

### Validation finale — APPROVED

Relecture indépendante après nettoyage, aucun diff supplémentaire sur les 76 fichiers. Marqueurs verts réutilisés pour dtos-mss 40442b9f, client-mobile e4780197 et client-angular ce557caf (/develop), api-mail 1e8251f1 (/sonar). Contrat 4c rejoué, aucun impact sur api-mcp, client-mobile et client-angular. 13 cas HTTP, preuves de mutation, 9 parcours joués, porte verte. Validation manuelle de la story complète et fusion réservées à l’humain.

## PRs

- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/82
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/400
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/147
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12395

## Sonar log

Analyse complète de 1e8251f1 sur SonarQube 9.9.8, cinq rapports OpenCover, 8 620 réussites, 17 ignorés. Référence serveur précédente f0b5c4e7. Phase 1, une analyse, aucun test ajouté. Phase 2, zéro itération, aucun reliquat. Marqueur vert renouvelé.

Les quatre alertes de la fenêtre de nouveau code provenaient de 46463f4b (task-508), hors diff 524. Classement FALSE-POSITIVE vérifié côté serveur. Les trois exceptions AssistantAccessRefusedExceptions.cs (7, 35, 63) ont les trois constructeurs requis, la sérialisation demandée par S3925 est obsolète (SYSLIB0051, convention C#). AssistantAccessRuleTests.cs:59 S3415 vérifie que la valeur par défaut du type correspond à None, valeur attendue en premier et expression default testée en second. Aucun changement de code.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 95,7 % | 95,4 % | −0,3 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,4 % | −0,1 pt |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

## Lint log

Base origin/feature/nova-mss-weda-integration, arbre propre, ce557caf. Repli task-367 après ENOENT du chemin absolu et sélection de quatre projets par affected. run-many mss,mss-lib et JSON ESLint des fichiers de tâche.

| Passe | Erreurs | Avertissements | Corrigeables |
|---|---:|---:|---:|
| Initiale | 0 | 50 | 8 |
| 1, simulation ESLint | 0 | 50 | 8 |

Aucun avertissement corrigeable dans le diff. Corrections circulaires dans panel-splitter.component.ts, seul fichier proposé, sortie identique octet pour octet. Aucune écriture, aucun nouveau build ou test. Preuves de développement conservées.

## Lint mobile log

e478019, arbre propre. npm run lint réussi, aucune erreur, aucun avertissement, aucun correctif.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | API, contrats et client | verte, jouée avec Angular | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 165,22 s |
| angular | API, contrats et client | verte, jouée avec mobile | 5 verts, 0 flaky, 0 rouge, 0 quarantaine | 131,66 s |

Montage partagé 47,08 s. Mobile, suite 114,85 s et parité 0,16 s. Angular, attente serveur 48,18 s, suite 83,22 s et parité 0,21 s. Démontage 2,82 s, six ports libres et aucun conteneur résiduel. Catalogue api-mail 1e8251f1. Aucune divergence, quarantaine ou interface modifiée sans spec. Périmètres identiques, porte 0.

Socle + 3 scénarios créés : E2E-FOLDER-005, E2E-FOLDER-006, E2E-FOLDER-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-FOLDER-005 | 1 | headless | Tout marquer comme lu et annuler | ✅ | ✅ |
| E2E-FOLDER-006 | 1 | headless | Tout marquer comme traité sans acquitter | ✅ | ✅ |
| E2E-FOLDER-007 | 1 | headless | Vider la Corbeille | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Timings

*(généré par `tools/timing/report.sh --task task-524 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 30 s | 4 (49 s) | — | — | api-mail 1B/0T, client-angular 1B/0T, client-mobile 2B/0T |
| /develop | ok | 11 min 14 s | 23 (3 min 17 s) | 47 (1 h 00 min) | — | dtos-mss 1B/0T, api-mail 8B/30T, client-angular 7B/9T, client-mobile 7B/8T, e2e ×6 (16 min 10 s), reprise 2 |
| /review-code | ok | 45 s | — | — | — | — |
| /sonar | ok | 13 min 19 s | 1 (23 s) | 5 (10 min 32 s) | 3 (56 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 1 min 39 s | — | — | — | 1 itération(s) |
| /lint-mobile | ok | 16 s | — | — | — | — |
| /e2e | ok | 3 min 35 s | — | — | — | e2e ×2 (2 min 45 s) |
| /review | ok | 2 min 16 s | — | — | — | — |
| /tech-writer | ok | 1 min 13 s | — | — | — | — |
| **Total cycle** | | **36 min 52 s** | **28 (4 min 29 s)** | **52 (1 h 11 min)** | **3 (56 s)** | |

Autres commandes mesurées : lint ×5 (43 s), nuget-wait ×1 (23 s), restore ×2 (12 s)


## Merged

Validation humaine par `/merge 524 --i-tested`. Nuit E2E du 14 décembre 2026 verte. Aucune branche de staging associée.

| Dépôt | Fusion (UTC) | Commit squash | Vérification |
|---|---|---|---|
| Dtos | 2026-12-14T18:06:02Z | 4beaef6db6ee0424e658f9a6dc718ca5d914ffae | [CI develop verte](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/49355948928) |
| Api/Mail | 2026-12-14T18:06:18Z | 1ed95ec46097790d35da6a00f1d6e084880e07a6 | [CI develop verte](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49356006319) |
| Client/Mobile | 2026-12-14T18:06:58Z | 1ac063f227d5b09c8c980ef3e69e67673e88ae18 | [CI develop verte](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49356146818) |
| client-angular | 2026-12-14T18:07:48Z | 4e7eac619f628bdfa0bb4c825f1b1023271f69c2 | [Azure DevOps, PR terminée](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12395) sur feature/nova-mss-weda-integration |

Les CI API et mobile étaient encore en cours au contrôle des deux minutes. Leurs résultats ont été vérifiés à la fin des exécutions. Branches de tâche locales et distantes supprimées.
