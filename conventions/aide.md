# conventions/aide.md — Écrire une fiche d'aide

> **Portée** : les fiches `Api/Mail/docs/aide/*.md`, livrées avec api-mail. Une IA répond au médecin avec elles seules.
> **Lu par** : `/develop`, avant de créer ou de modifier une fiche.
> **Alimenté par** : toute task ou revue qui trouve un défaut dans une fiche (règle d'or).
> **Origine** : task-630, et l'essai du 2026-12-29 (`Docs/audits/aide-ia/essai-2026-12-29/rapport.md`).

## Règles

1. **Un sujet du médecin par fiche**, pas un écran ni une task. Chaque sous-titre `##` est une question qu'il poserait, et
   finit par « ? ».
2. **L'état actuel seulement.** Ni historique, ni « désormais », ni numéro de task ou d'EPIC, ni terme de code (route, base,
   nom de composant).
3. **La vérité, même gênante** : une limite, un réglage sans effet, une différence entre web et mobile s'écrivent.
4. **Les libellés entre « guillemets », recopiés du code du client**, au caractère près. Un libellé composé à l'affichage se
   cite par sa partie fixe : l'acquittement « n'a pas été enregistré », jamais « L'acquittement … n'a pas été enregistré ».
5. **« Sur le web », « Sur le mobile »** dès que le geste, le chemin ou le nom diffère. Un nom propre à une application lui est
   toujours rattaché : « Sur le tableau de bord (« Accueil » sur le mobile) ».
6. **Ni image, ni donnée de santé, ni conseil médical, ni secret.** Les exemples sont fictifs.
7. **Documentation publiée** = les fiches de la version d'api-mail en service. Le merge humain vaut validation.
8. **Les vérifications de la QA restent dans `Docs/qa/`**, jamais dans une fiche (décision humaine du 2026-12-29).

## Contrôle

`python Tools/aide/aide.py check` dit si une fiche est périmée ; `couverture --detail` liste ce qu'aucune fiche n'explique ;
`inventaire --cherche MOT` dit où une fonction apparaît, sur le web et sur le mobile (task-631). L'outil constate qu'un sujet
est abordé, pas qu'il l'est bien : la relecture reste nécessaire.

- Une fiche nouvelle déclare ses écrans dans `Tools/aide/couverture.json`, rubrique `fiches`.
- Un élément qui ne mérite aucune explication s'écarte dans le même fichier, avec sa raison.
- L'outil rattache un libellé à l'application que la phrase nomme (« sur le web », « sur le mobile »). Sans mention, le libellé
  doit exister dans toutes les applications de la fiche.

## Rejouer les questions

Une fiche, une consigne de l'aide (`HelpService`) ou son modèle change : rejouer le jeu de questions, puis **lire toutes les réponses**
(task-634). Le contrôle automatique ne voit que des mots : sur 205 questions, il acceptait des réponses fausses et en refusait de justes.

- Depuis `Api/Mail` : `OpenAi__ApiKey=… dotnet run --project tests/mss.mail.e2e -- help-eval --out rapport.md`.
- Une fiche nouvelle apporte ses questions, écrites comme un médecin les poserait, dans `tests/mss.mail.e2e/Help/questions.json`.
- **Le sommaire compte autant que la fiche** : l'IA choisit une fiche d'après son titre, ses sous-titres (`##`) et les libellés cités entre « ». Elle ne lit
  pas l'en-tête, `resume` compris. Une réponse « Je n'ai pas la réponse » alors que la fiche existe se corrige donc dans les sous-titres,
  avec les mots du médecin.
- Seuil : 90 % de réponses justes, aucune fonction inventée, aucun conseil médical.

## Format

```markdown
---
titre: Acquitter un résultat de biologie
resume: Une phrase, avec les mots que le médecin emploierait pour chercher.
applications: [web, mobile]
liees: [reglages]
scenarios: {E2E-BIO-001: 5}
---

# Acquitter un résultat de biologie

## Comment acquitter un compte rendu ?
```

- Nom de fichier : le sujet, en minuscules sans accent, mots séparés par `-`. Pas de sous-dossier.
- `applications` : `web`, `mobile` ou les deux. `liees` : noms de fichier sans extension, `[]` si aucune.
- `scenarios` : les scénarios que la fiche décrit, avec la version **lue au catalogue** (`Api/Mail/e2e/scenarios.yml`) ;
  `{}` si aucun.
- Le titre `#` reprend `titre` mot pour mot.
- Le test `HelpSheetTests` (api-mail) contrôle ce format, les fiches liées, les scénarios, et l'absence d'image et de numéro de
  task ou d'EPIC. Il ne contrôle ni la vérité ni les libellés.

## Avant de commiter

- Chaque affirmation est vérifiée **dans le code des deux clients**, sur leur branche d'intégration à jour
  (`origin/develop`, `origin/feature/nova-mss-weda-integration`), et dans api-mail pour une valeur par défaut ou une borne.
- Chaque libellé entre guillemets est cherché dans les deux clients. Absent du web, il est rattaché au mobile, et inversement.
- Pour un élément masqué, lire **toute** la condition d'affichage.

## Défauts trouvés

### condition-d-affichage-lue-en-entier — un élément masqué dans deux cas, décrit pour un seul
- **Piège** : la fiche disait le filtre « Bio à acquitter » masqué sur le mobile quand « À traiter » est actif. Le code le
  masque aussi avec « Pour moi » (`isServerFilteredInbox`).
- **Consigne** : suivre la condition jusqu'à sa définition, et citer tous ses cas. Pour un bouton absent, chercher aussi ce qui
  le replie : la fiche expliquait l'absence des boutons d'acquittement par une cause unique et rassurante (« rien à
  acquitter »), alors que le panneau peut être fermé avec un résultat critique en attente.
- **Consigne** : remonter aussi jusqu'à la donnée reçue. Un badge ou un bouton absent peut vouloir dire « non reconnu » : un
  résultat en PDF n'a ni l'un ni l'autre. **Ne jamais conclure « rien à faire » ou « tout est normal » d'une absence.**
- **Origine** : task-630. **Occurrences** : 3 (deux trouvées par `/review`)

### chemin-d-un-reglage-par-application — un même réglage, deux emplacements
- **Piège** : « Affichage de la liste » et « Seuils d'ancienneté » étaient cités sans dire où ils sont. Leur section n'est pas
  la même sur le web et sur le mobile.
- **Consigne** : donner la section de chaque application.
- **Origine** : task-630. **Occurrences** : 1

### reglage-suivi-jusqu-au-serveur — un réglage affiché, sans effet ou non conservé
- **Piège** : « Sensibilité de la recherche » et « Retour haptique » (mobile) étaient décrits comme des réglages ordinaires. Le
  serveur ignore le premier (`SearchController`), et `UserSettingsDto` n'a pas de champ pour le second.
- **Consigne** : pour chaque réglage, vérifier qu'il existe dans le DTO enregistré, puis suivre sa lecture jusqu'à son effet, sur
  le serveur et dans **chaque** client : un réglage partagé peut être sans effet sur l'un et actif sur l'autre.
- **Notification** : chercher qui l'**émet** en production, pas seulement qui la filtre ou l'affiche. Celle de biologie anormale
  avait un réglage, un filtre et un affichage, mais aucun émetteur (`NewMailNotifier.HandleAbnormalBiologyAsync` sans appelant ; émise depuis task-635).
- **Fiche de réglages** : dérouler **toutes** les propriétés du DTO, une par une, avant la première revue, avec sa
  **valeur par défaut réelle** (serveur) et celle que l'écran affiche. Deux revues sur trois ont trouvé des réglages sans effet
  oubliés, et la quatrième un réglage affiché activé alors que le serveur n'envoyait rien.
- **Origine** : task-630 (`/review`). **Occurrences** : 2

### droit-lu-dans-api-mail — « seul le titulaire » était faux
- **Piège** : le texte de l'écran dit « Seul son titulaire la modifie », mais il ne s'affiche que s'il y a un titulaire. Sans
  titulaire actif, toute personne de la boîte peut modifier (`MailboxSenderIdentityService.CanEditAsync`).
- **Consigne** : lire la règle de droit en entier dans api-mail, avec le cas de la boîte organisationnelle.
- **Origine** : task-630 (`/review`). **Occurrences** : 1

### perimetre-d-un-compteur — ce qu'un nombre ne compte pas
- **Piège** : la tuile « Bio à acquitter » était dite complète. Elle ne compte que la boîte de réception et ses sous-dossiers.
- **Consigne** : lire la requête du compteur, et dire les dossiers et les cas qu'il laisse de côté.
- **Origine** : task-630 (`/review`). **Occurrences** : 1

### mot-de-la-fiche-contredit-ailleurs — « acquitté » employé pour « résolu »
- **Piège** : la nouvelle question sur « Traiter les résultats sans anomalie » disait les résultats signalés à traiter « tant qu'ils ne
  sont pas acquittés ». La même fiche explique plus haut que « Pris connaissance » acquitte sans rien retirer : seul « Marquer comme
  résolu » clôt le compte rendu.
- **Consigne** : après avoir ajouté une question, relire la fiche entière et vérifier que chaque mot métier (acquitté, résolu, traité)
  y garde un seul sens. Une condition « tant que… » se confronte à la requête du serveur, pas au souvenir de la règle.
- **Origine** : task-636, revue anticipée
- **Occurrences** : 1

### geste-suivi-jusqu-a-son-effet — le nom du bouton ne dit pas ce qu'il fait
- **Piège** : 22 fiches écrites à partir des écrans, puis relues contre le code : plus de 60 phrases fausses ou imprécises. « Annuler »
  ne remet pas non lu, « Rattacher » marque aussi le message lu et traité, l'export PDF remplace le texte de l'expéditeur par le
  document, une réponse en conversation repart aux personnes écartées, `[ANNULÉ]` ne vient pas d'une demande de suppression.
- **Consigne** : pour chaque geste, lire la méthode du serveur et noter **tout** ce qu'elle écrit (lu, traité, fiche, corbeille).
  Pour chaque « tous », « seul » ou « jamais », chercher le chemin qui le contredit (sélection, sous-dossier, étiquette).
- **Consigne** : un filtre, un nombre ou une recherche a un périmètre : page affichée, messages chargés, limite, accents. Le dire.
- **Origine** : task-632, relecture indépendante. **Occurrences** : 1

### panne-qui-ressemble-a-rien — un écran vide n'est pas une absence
- **Piège** : « Pas d'opposition », « Aucun patient trouvé. », un onglet Biologie absent ou un compteur à 0 s'affichent aussi quand la
  lecture a échoué. La fiche disait « il n'a pas de fiche », « aucune valeur reçue ».
- **Consigne** : lire la branche d'erreur du composant avant d'expliquer un écran vide, et dire au médecin que la lecture a pu échouer.
- **Origine** : task-632, relecture indépendante. **Occurrences** : 1

### difference-web-mobile-supposee — « sur le web » écrit pour les deux
- **Piège** : dix libellés donnés pour le web seul existent aussi sur le mobile (« Répondre à tous », « Contraste renforcé »…).
- **Consigne** : avant d'écrire « Sur le web » ou « Sur le mobile », chercher le libellé et sa condition dans l'autre client.
- **Origine** : task-632, relecture indépendante. **Occurrences** : 1

### libelle-perdu-a-la-reformulation — une phrase plus juste, un libellé qui n'est plus couvert
- **Piège** : corriger « les messages qui vous sont attribués » a fait disparaître le libellé affiché par la tuile. `aide.py check`
  restait vert ; seule `aide.py couverture --detail` a vu le manque.
- **Consigne** : garder le libellé exact entre guillemets et mettre l'explication à côté. Rejouer `couverture --detail` après chaque
  retouche d'une fiche, reprise de revue comprise.
- **Origine** : task-632, reprise 1. **Occurrences** : 1

### avertissement-retire-trop-tot — une règle change, une partie de l'ancien risque reste
- **Piège** : « Traiter les résultats sans anomalie » laisse désormais les PDF seuls à traiter. La fiche a donc perdu « Lisez ces
  documents avant ». Mais une seule valeur lue suffit à classer un compte rendu comme lu : un texte lu en partie, ou un PDF à côté de
  résultats lus, est encore traité avec son anomalie.
- **Consigne** : avant de retirer un avertissement, lister les cas qu'il couvrait et vérifier dans la requête du serveur que **chacun** a
  disparu. « Lu » se définit : lu en entier, ou au moins une valeur lue.
- **Origine** : task-636, revue de la synchronisation. **Occurrences** : 2

### meme-geste-effet-oppose — la croix abandonne sur le web, enregistre sur le mobile
- **Piège** : une phrase commune aux deux applications (« fermer garde votre brouillon ») aurait fait perdre un message sur le web.
- **Consigne** : pour chaque geste qui ferme, supprime ou quitte, lire le code des **deux** clients jusqu'à l'appel au serveur, puis dire
  l'effet de chacun.
- **Origine** : task-633. **Occurrences** : 1

### duree-de-vie-sur-le-serveur — ce qui expire sans que l'écran le dise
- **Piège** : aucun écran ne dit qu'un brouillon disparaît 7 jours après son dernier enregistrement (`DraftService.DraftSlidingTtl`),
  ni qu'une conversation avec l'assistant expire. Lire les seuls clients ne le montre pas.
- **Consigne** : pour toute donnée gardée (brouillon, historique, conversation, envoi en attente), chercher dans api-mail sa durée de vie
  **et** sa clé : boîte (partagée) ou personne.
- **Origine** : task-633. **Occurrences** : 1

### promesse-du-champ — un texte d'aide qui annonce plus que le serveur ne cherche
- **Piège** : « Rechercher par nom, adresse MSSanté, spécialité… » et « Sujet, adresse, erreur... » : le serveur ignore la spécialité et
  le texte de l'erreur.
- **Consigne** : un texte d'exemple n'est pas une preuve. Lire la requête du serveur, et décrire ce qu'elle cherche.
- **Origine** : task-633. **Occurrences** : 1

### message-suivi-jusqu-a-l-ecran — un message du serveur que personne ne voit
- **Piège** : quatre messages du serveur étaient expliqués alors que les clients en affichent un autre (action expirée, archive illisible,
  RPPS déjà rattaché, messagerie indisponible). L'outil de couverture les liste tous : il ne sait pas lesquels arrivent à l'écran.
- **Consigne** : pour chaque message du serveur, suivre l'exception jusqu'au texte affiché par **chaque** client. Remplacé en route : citer
  le texte affiché, et écarter l'autre dans `couverture.json` avec cette raison.
- **Origine** : task-633 (`/review`). **Occurrences** : 2

### trace-et-son-emission — « chaque lecture est tracée » était faux
- **Piège** : la règle du produit dit que tout acte est tracé ; le code ne trace que le passage de non lu à lu.
- **Consigne** : pour une trace, une notification ou un état, lire la condition qui l'émet, dans le serveur **et** dans les clients qui
  l'appellent. Une règle de `CLAUDE.md` ou d'EPIC n'est pas une preuve.
- **Origine** : task-633 (`/review`). **Occurrences** : 1

### complete-ou-remplace — « le contact est complété » écrasait des valeurs
- **Piège** : importer un contact, un vCard ou un texte de l'IA était dit « compléter » ou « proposer » ; le code remplace.
- **Consigne** : pour toute écriture, dire ce qui est remplacé, ce qui est ajouté, ce qui est fusionné, et avec quel critère.
- **Origine** : task-633 (`/review`). **Occurrences** : 3

### etat-de-plusieurs-destinataires — « lu » voulait dire « lu par au moins un »
- **Piège** : « distribué » et « lu » étaient décrits comme si le message avait un seul destinataire.
- **Consigne** : pour un état calculé, chercher ce qu'il devient avec plusieurs personnes, plusieurs documents ou aucun texte.
- **Origine** : task-633 (`/review`). **Occurrences** : 1

### conseil-qui-detruit — « reconnectez-vous, puis réessayez » faisait perdre la réponse
- **Piège** : le conseil était juste pour l'erreur, mais se reconnecter oblige à quitter l'écran, et ce qui devait être renvoyé disparaît.
- **Consigne** : suivre chaque conseil geste par geste dans le code : où est le bouton, et qu'est-ce que l'écran perd en route.
- **Origine** : task-633, validation finale. **Occurrences** : 1

### deux-fiches-un-sujet — deux tasks menées en parallèle ont écrit chacune leur fiche sur la conversation
- **Piège** : task-632 et task-633 ont livré `conversation.md` et `vue-conversation.md`, pour les six mêmes scénarios, avec un nom de
  bouton différent. Git n'y voit aucun conflit, `check` et `couverture` non plus.
- **Consigne** : avant de créer une fiche, chercher ses scénarios dans l'en-tête des fiches publiées **et** dans les PR d'aide ouvertes.
  Après une fusion qui apporte des fiches, refaire cette recherche ; deux fiches aux mêmes scénarios se fondent en une. Comparer aussi
  les fiches voisines : la revue a trouvé six contradictions entre les deux lots, dont une sur l'envoi à un patient.
- **Origine** : task-633, synchronisation 1. **Occurrences** : 1

### exception-qui-efface-la-regle — « Non » devenu « Une seule » faisait inventer le geste sur le mobile
- **Piège** : la fiche des doublons répondait « Non, seulement sur le web ». L'ajout d'une mention visible sur le mobile a remplacé ce
  « Non » par l'exception. L'IA décrivait alors le nettoyage sur le mobile, où il n'existe pas : 3 réponses fausses sur 3, contre 3
  justes avec l'ancienne fiche.
- **Consigne** : garder la règle en tête de réponse, puis l'exception. Un geste propre à une application le dit sous **son** sous-titre
  (« Sur le web seulement »), pas seulement en tête de fiche. Rejouer aussi les anciennes questions de la fiche, pas les nouvelles seules.
- **Origine** : task-638 (`help-eval`, question 632-44). **Occurrences** : 1

### droit-restreint-dans-toutes-les-fiches — une action réservée à certains restait promise à tous dans une fiche voisine
- **Piège** : la fiche de la suppression disait bien qui peut supprimer définitivement ; celle de la sélection l'annonçait encore à tous.
  `aide.py check` ne le voit pas : le libellé existe toujours dans l'écran.
- **Consigne** : quand un droit change, chercher le libellé de l'action dans **toutes** les fiches (`grep -rn "{libellé}" docs/aide`), pas
  seulement dans celles du scénario. Dire aussi ce que devient chaque rôle affiché, « À requalifier » compris. Avant de réécrire une phrase
  avec « seulement », relire le gabarit : la ligne et la sélection n'offrent pas les mêmes gestes.
- **Origine** : task-649 (`/review`). **Occurrences** : 2
