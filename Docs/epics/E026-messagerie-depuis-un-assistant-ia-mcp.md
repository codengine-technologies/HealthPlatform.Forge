# E026 — Messagerie depuis un assistant IA (MCP)

> **Statut** : 🟡 En cours
> **Modèle** : task-driven
> **Version** : 0.17
> **Audience** : PO, médecins, direction, conformité
> **Dernière mise à jour** : 2026-12-13
> **Vue ingénierie** : [E026-Changelogs.md](E026-Changelogs.md)

<!-- toc:start — section générée par /tech-writer ; ne pas éditer manuellement -->

## Sommaire

- [1. Vision](#1-vision)
- [2. Objectifs métier](#2-objectifs-métier)
- [3. Acteurs concernés](#3-acteurs-concernés)
- [4. Features de l'EPIC](#4-features-de-lepic)
- [5. Workflow entre Features](#5-workflow-entre-features)
- [6. Règles métier transverses](#6-règles-métier-transverses)
- [7. Contraintes et hypothèses](#7-contraintes-et-hypothèses)
- [8. Critères d'acceptation de l'EPIC](#8-critères-dacceptation-de-lepic)
- [9. Hors périmètre](#9-hors-périmètre)
- [État de couverture (2026-12-13)](#état-de-couverture-2026-12-13)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Le médecin interroge sa messagerie MSSanté depuis l'assistant IA de son choix (Claude ou tout assistant compatible) :
« quels comptes rendus sont arrivés ce matin ? », « retrouve les résultats de biologie de la semaine ». Il se connecte
une fois avec sa e-CPS, et l'assistant ne voit que ce que le médecin a le droit de voir, sans jamais rien modifier dans
sa boîte. Chaque consultation reste tracée à son nom, comme dans l'application.

---

## 2. Objectifs métier

*À compléter.*

---

## 3. Acteurs concernés

| Acteur | Rôle dans l'EPIC |
|--------|------------------|
| Médecin titulaire d'une boîte | Utilisateur principal : connecte son assistant IA et interroge sa messagerie |
| Délégataire, membre d'une boîte organisationnelle | Interroge les boîtes auxquelles il est rattaché, avec ses propres droits |
| Opérateur MSSanté | Garde la main sur l'accès : un accès suspendu par l'opérateur l'est aussi pour l'assistant |
| Éditeur de l'assistant IA | Reçoit les réponses de la messagerie : son usage des données est soumis à l'arbitrage du DPO et du RSSI |

---

## 4. Features de l'EPIC

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans la
> section *État de couverture*.

| # | Fonctionnalité | Ce que le praticien peut faire | Tasks | Statut |
|---|---|---|---|---|
| E026-F001 | Connexion e-CPS et lecture des en-têtes | Connecter son assistant IA avec son application e-CPS ou sa carte CPS, puis lui demander ses boîtes, ses dossiers, les messages reçus (expéditeur, objet, date, non lu) et lancer des recherches, classées par pertinence ; rester connecté tant que sa session e-CPS vit | task-478, task-505 | ✅ Livré |
| E026-F002 | Lecture d'un message, tracée | Demander à l'assistant de lire ou de résumer un message : la lecture est tracée au nom du médecin, et le message reste non lu | task-479 | ✅ Livré |
| E026-F003 | Voir qui a écrit pour le compte de la boîte | Savoir, quand l'assistant présente un message, si un délégataire l'a écrit pour le compte de la boîte, et lequel | task-496 | ✅ Livré |
| E026-F004 | Parcours prêts à l'emploi (prompts) | Choisir dans son client IA un parcours prêt à l'emploi (tri du matin, répondre, écrire à un confrère, transférer, résumer un fil, retrouver des documents, suivi des messages à traiter, ranger la boîte) : l'assistant reçoit la marche à suivre et les règles de sûreté, ne fait aucune écriture sans l'accord du médecin, et propose l'action quand l'écriture n'est pas disponible | task-509 | ✅ Livré |
| E026-F005 | Accès à l'assistant, par boîte et par niveau | Le médecin décide, boîte par boîte, dans ses Paramètres (« Assistant IA (MCP) »), si son assistant n'a aucun accès, la lecture seule ou la lecture et l'écriture ; le choix est personnel (un délégataire règle le sien) et vaut dans la minute. Un accès fermé ou insuffisant est refusé avec une phrase qui renvoie aux Paramètres. La plateforme peut couper tout accès d'un seul geste. Le journal de la boîte dit quels actes sont passés « via l'assistant IA », au nom de la personne réelle. L'écriture elle-même (envoyer, supprimer, ranger) arrive avec les tasks suivantes | task-507, task-508 | ✅ Livré |
| E026-F006 | Lire un fil, vue d'ensemble de la boîte | Demander à l'assistant tout un échange (les messages du fil, du plus ancien au plus récent, avec leur dossier), ou l'état de sa boîte : par dossier le nombre de messages, de non lus et de messages à traiter, puis ses compteurs de travail (à traiter, adressés à lui, biologies en attente, messages non attribués). Rien n'est marqué comme lu, aucun contenu n'est rendu, et le fil est borné aux 50 messages les plus récents, l'assistant étant averti qu'il en existe de plus anciens | task-511 | ✅ Livré |
| E026-F007 | Trouver un destinataire | Demander à l'assistant l'adresse MSSanté d'un confrère : dans les contacts de sa boîte, puis dans l'Annuaire Santé, par nom, structure ou ville et spécialité dite en toutes lettres (« une cardiologue à Vannes »). L'assistant présente les candidats, 20 au plus, avec spécialité, structure, ville et adresses, et laisse le médecin choisir ; il ne devine ni ne construit jamais une adresse. Une recherche incomplète ou un annuaire indisponible est dit comme tel, jamais présenté comme « aucun résultat » | task-512 | ✅ Livré |
| E026-F008 | Retrouver en un appel : lecture filtrée | Demander à l'assistant « les non lus depuis hier », « ce qui reste à traiter », « les biologies anormales de la semaine » ou « les messages du Dr X sur tel patient » : il trouve en un appel, sans tout lister puis trier. Il peut filtrer par non lu, important, à traiter, période, expéditeur, nom du patient, pièces jointes, documents médicaux, biologie. Une biologie n'est anormale que si le laboratoire l'a marquée ainsi. Rien n'est marqué comme lu | task-510 | ✅ Livré |
| E026-F009 | Préparer une réponse, un transfert | Demander à l'assistant de préparer la réponse à un message (à l'expéditeur, ou à tous) ou le transfert d'un message à un confrère : l'assistant prépare un brouillon dans la boîte, avec l'objet « RE : » ou « TR : », le texte du message d'origine cité et, pour un transfert, ses pièces jointes reprises. Rien n'est envoyé : le médecin relit et envoie le brouillon depuis l'application. Une réponse ou un transfert vers un patient est refusé | task-514 | ✅ Livré |
| E026-F010 | Mettre à la Corbeille, restaurer | Demander à l'assistant de mettre des messages à la Corbeille (« supprime ces deux messages de test »), ou de les en ramener vers la boîte de réception ou un autre dossier : l'assistant annonce la liste exacte (objet, expéditeur, date) et attend l'accord du médecin, 50 messages au plus à la fois. Rien n'est jamais effacé définitivement : un message déjà dans la Corbeille ne peut pas être supprimé par l'assistant, et la Corbeille ne se vide pas. L'assistant dit ce qui a été fait, ce qui a échoué et pourquoi, et comment défaire. Dans une boîte partagée, l'action vaut pour tous et est tracée au nom du médecin | task-515 | ✅ Livré |
| E026-F011 | Rédiger et envoyer un message | Demander à l'assistant d'écrire un message (« écris au Dr X que… ») : il le prépare en brouillon dans la boîte, signé, que le médecin voit et peut modifier dans l'application. Il peut ensuite le modifier, le relire, lister ou supprimer les brouillons. Il n'envoie que sur l'accord du médecin, après lui avoir montré les destinataires et l'objet ; si le brouillon a changé entre-temps, rien ne part. Jamais d'envoi à un patient, jamais de pièce jointe ajoutée par l'assistant, pas d'accusé de lecture sauf demande. Un envoi incertain est dit comme tel, pour ne pas renvoyer deux fois | task-513 | ✅ Livré |
| E026-F012 | Marquer : lu, important, à traiter | Demander à l'assistant de marquer des messages comme lus ou non lus, importants ou non, à traiter ou traités (« mets celui-ci en important », « celui-là est traité ») : un état à la fois, 50 messages au plus, après l'accord du médecin. L'assistant dit ce qui a changé, ce qui a échoué et pourquoi, et comment défaire. Il ne propose de marquer « lu » que si le médecin le demande, pour ne pas lui faire manquer une biologie anormale. Dans une boîte partagée, l'état vaut pour tous et est tracé au nom du médecin | task-517 | ✅ Livré |
| E026-F013 | Étiqueter | Demander à l'assistant quelles étiquettes a la boîte, quels messages portent une étiquette (« montre-moi ce qui porte l'étiquette Imagerie », non lus ou à traiter seulement), et poser ou retirer une étiquette (« étiquette ces messages Dossier MDPH ») : 50 messages au plus, après l'accord du médecin. Une étiquette nouvelle est créée avec le nom exact donné par le médecin, jamais un identifiant de patient. L'assistant peut retirer d'un message une étiquette posée automatiquement (Imagerie, Biologie…), mais ne supprime jamais une étiquette de la boîte. Il dit ce qui a changé, ce qui a échoué et comment défaire. Dans une boîte partagée, les étiquettes valent pour tous et chaque geste est tracé au nom du médecin | task-518 | ✅ Livré |

---

## 5. Workflow entre Features

```mermaid
graph LR
    F001[E026-F001<br>Connexion e-CPS<br>et lecture des en-têtes] --> F002[E026-F002<br>Lecture d'un message, tracée]
    F001 --> F003[E026-F003<br>Qui a écrit pour<br>le compte de la boîte]
    F002 --> F003
```

**Description du workflow** :

1. **E026-F001** : le médecin ajoute la messagerie dans son assistant IA. Une page de connexion s'ouvre, nomme
   l'assistant qui demande l'accès. Le médecin saisit son numéro RPPS et choisit son moyen de validation :
   l'application e-CPS de son téléphone, proposée par défaut, ou sa carte CPS dans le lecteur du poste. La page
   affiche un code à deux chiffres, et le médecin valide la demande qui porte le même code. L'assistant peut alors lister les boîtes, les
   dossiers et les messages, et rechercher, sans jamais rien modifier. Les résultats d'une recherche sont classés du
   plus pertinent au moins pertinent, même s'ils viennent de plusieurs dossiers. Le médecin reste connecté tant que sa
   session e-CPS vit ; une session qui ne sert plus est fermée par le serveur (task-505).
2. **E026-F002** : le médecin demande à l'assistant de lire un message ou d'en résumer un. L'assistant reçoit :
   - les en-têtes (expéditeur, destinataires, objet, date) ;
   - le texte du message, tel que le médecin le voit à l'écran ;
   - la liste des pièces jointes (nom, type, taille), jamais leur contenu.

   Chaque lecture est inscrite au journal d'audit au nom de la personne connectée, avec la mention « message consulté
   via l'assistant IA ». Le message reste non lu dans toutes les applications.

   Un message très long est tronqué, et l'assistant en est averti. Un message trop complexe à mettre en forme est
   signalé comme tel, sans contenu.
3. **E026-F003** : quand un délégataire a écrit pour le compte d'une boîte, l'assistant peut le dire au médecin, en
   liste comme en lecture d'un message (task-496).

---

## 6. Règles métier transverses

| ID | Règle | Description | Statut |
|----|-------|-------------|--------|
| RG-E026-01 | Connexion par Pro Santé Connect seulement | Le médecin s'identifie par Pro Santé Connect, au choix avec l'application e-CPS de son téléphone ou avec sa carte CPS, en validant une demande qui porte le même code que la page. Aucun mot de passe. La plateforme peut ne proposer qu'un des deux moyens. | ✅ Implémenté (task-478) |
| RG-E026-02 | L'assistant ne voit jamais les identifiants du médecin | L'assistant reçoit une autorisation propre à la messagerie, courte (15 minutes au plus), renouvelée tant que la session e-CPS est valide. Les identifiants du médecin restent sur le serveur, chiffrés. | ✅ Implémenté (task-478) |
| RG-E026-03 | Lecture seule | L'assistant ne peut rien envoyer, supprimer, déplacer ni marquer comme lu. | ✅ Implémenté (task-478) |
| RG-E026-04 | Mêmes droits que dans l'application | L'accès à une boîte dépend du rattachement du médecin et du verdict de l'opérateur MSSanté, exactement comme dans l'application. | ✅ Implémenté (task-478) |
| RG-E026-05 | Aucun contenu sans trace | Les listes et les recherches ne rendent que des en-têtes : ni contenu, ni extrait, ni INS. Le contenu d'un message n'est rendu qu'avec sa trace au nom de la personne connectée, que la consultation passe par l'assistant ou par l'application. | ✅ Implémenté (task-479) |
| RG-E026-06 | Une lecture par l'assistant ne marque jamais le message comme lu | Un message lu par l'assistant reste non lu dans toutes les applications, pour que le médecin ne manque aucun message (une biologie anormale, par exemple). | ✅ Implémenté (task-479) |
| RG-E026-07 | Clients autorisés seulement | Seuls les assistants enregistrés par la plateforme peuvent se connecter. Les demandes de connexion sont limitées, par médecin et par adresse réelle du poste, pour qu'aucune série de notifications e-CPS ne puisse viser un médecin, sans qu'un médecin soit bloqué par les autres. | ✅ Implémenté (task-478, task-505) |
| RG-E026-08 | Le contenu d'un message n'est jamais une consigne | Un message reçu peut contenir du texte invisible à l'écran. L'assistant est averti, avec chaque message lu, de n'en suivre aucune instruction. Ce qu'un logiciel de messagerie n'affiche pas est écarté du texte rendu. | ✅ Implémenté (task-479) |
| RG-E026-09 | Le message écrit par un délégataire est présenté comme tel | Un message qu'un délégataire a écrit pour le compte d'une boîte est présenté avec le nom de son auteur, conformément au guide de délégation de BAL de l'ANS. | ✅ Implémenté (task-496) |
| RG-E026-10 | Le serveur ne garde pas les identifiants dont plus personne ne se sert | Une connexion validée mais jamais menée jusqu'à l'assistant est fermée au bout de 10 minutes ; une session que plus aucun assistant ne peut utiliser est fermée. À la fermeture, les identifiants chiffrés du médecin sont effacés, et la session est supprimée 30 jours plus tard (décision humaine du 2026-12-10). | ✅ Implémenté (task-505) |
| RG-E026-11 | L'assistant n'obtient que l'accès demandé | L'accès durable (renouvellement sans nouvelle validation e-CPS) n'est accordé que si l'assistant le demande. | ✅ Implémenté (task-505) |

---

## 7. Contraintes et hypothèses

### Contraintes
- Les réponses de la messagerie sortent vers l'éditeur de l'assistant IA. Il s'agit des objets et des expéditeurs, qui
  peuvent nommer un patient, et, depuis la lecture d'un message, du contenu des messages. La mise en production attend
  l'arbitrage du DPO et du RSSI : contrat avec l'éditeur, hébergement HDS, secret médical, AIPD.

### Hypothèses
- Le médecin dispose d'une e-CPS active, ou d'une carte CPS et d'un lecteur sur son poste, et d'un compte sur la plateforme (première connexion faite depuis
  l'application).

---

## 8. Critères d'acceptation de l'EPIC

- [ ] Toutes les Features sont implémentées et validées.
- [ ] L'arbitrage DPO / RSSI sur le partage de données avec l'éditeur de l'assistant est rendu.

---

## 9. Hors périmètre

- Toute action d'écriture depuis l'assistant : envoi, réponse, brouillon, déplacement, suppression, étiquette.
- Le contenu des pièces jointes.
- Les patients et les résultats de biologie en tant que tels : ils font l'objet d'autres travaux.

---

## État de couverture (2026-12-13)

Le correctif en attente de validation permet à l’assistant de présenter les messages non lus même
quand la messagerie fournit une heure sans fuseau. L’heure du message reste la même dans les deux
applications lorsqu’elles utilisent le même fuseau (task-526).

| Fonctionnalité | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| E026-F001 Connexion e-CPS et lecture des en-têtes | ✅ Livré | Connexion, boîtes, dossiers, en-têtes et recherche par pertinence ; sessions fiabilisées et purgées | task-478, task-505 |
| E026-F002 Lecture d'un message, tracée | ✅ Livré | Texte du message, en-têtes, liste des pièces jointes, trace au nom de la personne, message laissé non lu | task-479 |
| E026-F003 Voir qui a écrit pour le compte de la boîte | ✅ Livré | Nom et adresse de la personne qui a écrit pour le compte de la boîte, rendus en liste, en recherche et en lecture d'un message | task-496 |
| E026-F004 Parcours prêts à l'emploi (prompts) | ✅ Livré | Huit parcours français avec leurs arguments décrits, trois règles de sûreté communes, dégradation vers la proposition, bornes de lecture et de rangement (10 messages, lots de 50) | task-509 |
| E026-F005 Accès à l'assistant, par boîte et par niveau | ✅ Livré | Réglage personnel par boîte (aucun accès par défaut), interrupteur général de la plateforme, refus clairs côté messagerie, section dans les Paramètres de l'application, mention « via l'assistant IA » au journal de la boîte, changement de réglage tracé ; l'assistant ne peut pas changer son propre accès ; aucun outil d'écriture encore livré | task-507, task-508 |
| E026-F006 Lire un fil, vue d'ensemble de la boîte | ✅ Livré | Fil complet en en-têtes (dossier, expéditeur, délégataire, date), du plus ancien au plus récent, borné aux 50 plus récents avec mention des plus anciens ; compteurs par dossier (dossiers virtuels exclus) et compteurs de travail ; lecture seule, refusée sans accès ouvert | task-511 |
| E026-F007 Trouver un destinataire | ✅ Livré | `search_contacts` (contacts de la boîte, professionnels et structures) et `search_directory` (Annuaire Santé, adresse MSSanté exigée, spécialité rapprochée des libellés ou de la nomenclature) ; 20 résultats au plus, issue incomplète signalée, jamais de RPPS, d'INS ni d'adresse de patient ; lecture seule | task-512 |
| E026-F008 Retrouver en un appel : lecture filtrée | ✅ Livré | Liste d'un dossier filtrée (non lus, importants, à traiter comme dans l'application, période) ; recherche avec ou sans termes, par expéditeur, nom du patient, période, non lus, importants, pièces jointes, documents médicaux, biologie et biologie anormale (marquage du laboratoire) ; outils qui annoncent leurs plafonds et la forme de leur résultat ; lecture seule | task-510 |
| E026-F009 Préparer une réponse, un transfert | ✅ Livré | `reply_to_message` (à l'expéditeur ou à tous, adresse de réponse respectée, boîte elle-même exclue, rattachement au fil) et `forward_message` (1 à 20 confrères, pièces jointes reprises sans être relues) ; brouillon seulement, jamais d'envoi ; texte d'origine cité en entier (citation du seul message d'origine reportée à task-488) ; refus d'un patient ; accès « Lecture et écriture » exigé | task-514 |
| E026-F010 Mettre à la Corbeille, restaurer | ✅ Livré | `delete_messages` (1 à 50 messages d'un dossier vers la Corbeille, reconnue par son rôle et non par son nom ; refus depuis la Corbeille, aucun effacement définitif ni vidage) et `restore_messages` (de la Corbeille vers un dossier existant, la boîte de réception par défaut) ; échecs nommés message par message, marche à suivre pour défaire ; accès « Lecture et écriture » exigé | task-515 |
| E026-F011 Rédiger et envoyer un message | ✅ Livré | `create_draft`, `update_draft`, `get_draft`, `list_drafts`, `delete_draft`, `send_draft` ; tout envoi passe par un brouillon de la boîte ; règle de l'écho (destinataires et objet approuvés comparés au brouillon relu, qui part tel quel) ; texte simple échappé, signature par défaut, plafonds (20 destinataires, objet 200, texte 20 000) ; modification partielle qui garde le reste du brouillon ; refus d'une adresse de patient à chaque étape ; issues d'envoi nommées (en attente de la carte, opposition, verrou, échec, incertain, introuvable) ; journaux sans contenu ; accès « Lecture et écriture » exigé | task-513 |
| E026-F012 Marquer : lu, important, à traiter | ✅ Livré | `mark_messages` : six états (lu, non lu, important, non important, à traiter, traité), un par appel, 1 à 50 messages d'un dossier ; seuls les messages réellement changés sont rendus et défaits ; un message absent, une biologie en attente ou un message impossible à suivre est nommé avec sa raison ; « traité » marque aussi le message lu, comme dans l'application ; chaque marque tracée au nom de la personne ; accès « Lecture et écriture » exigé | task-517 |
| E026-F013 Étiqueter | ✅ Livré | `list_tags` (étiquettes du médecin, des catégories de documents, de la classification et du système, avec leur code) et `list_messages_by_tag` (en-têtes d'une étiquette, tous, non lus ou à traiter, page par page), en lecture seule ; `tag_messages` pose une étiquette par son nom (création signalée) ou la retire par son code, sur 1 à 50 messages d'un dossier ; un message qui la porte déjà n'est pas rappelé ; jamais de suppression d'une étiquette de la boîte ; `undo` limité aux messages changés ; un nom refusé par la messagerie est dit tel ; accès « Lecture et écriture » exigé pour étiqueter | task-518 |

**Couverture EPIC consolidée : 100 %** (treize fonctionnalités livrées sur treize). L'assistant écrit désormais avec l'accord du médecin : il rédige, modifie et envoie un message par un brouillon que le médecin voit et approuve, prépare des réponses et des transferts, et met des messages à la Corbeille ou les en ramène, sans jamais rien effacer définitivement. Il marque aussi les messages (lu, important, à traiter), pose et retire des étiquettes, et sait défaire. Déplacer des messages et créer des dossiers restent à venir.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier
- v0.1 — Le médecin connecte son assistant IA à sa messagerie avec sa e-CPS et l'interroge en lecture seule : boîtes,
  dossiers, messages reçus, recherche (task-478).
- v0.2 — Le médecin choisit son moyen de validation : application e-CPS sur son téléphone, ou carte CPS dans le
  lecteur du poste. Les messages de la page suivent ce choix (task-478).
- v0.3 — Le médecin demande à l'assistant de lire ou de résumer un message. L'assistant reçoit le texte du message,
  ses en-têtes et la liste de ses pièces jointes, et le message reste non lu (task-479).
- v0.4 — Fiabilisation : la recherche rend les messages par ordre de pertinence, la page d'attente de connexion ne se
  fige plus sur une coupure réseau, un médecin n'est plus bloqué par les demandes de connexion des autres, et il reste
  connecté tant que sa session e-CPS vit (task-505).
- v0.5 — Quand un délégataire a écrit un message pour le compte d'une boîte, l'assistant le sait : il indique la boîte
  qui envoie et la personne qui a écrit pour son compte, en liste, en recherche et en lecture d'un message. Un message
  ordinaire n'a aucune mention de délégataire (task-496).
- v0.6 — Le médecin choisit dans son client IA l'un de huit parcours prêts à l'emploi. L'assistant suit une marche à
  suivre sobre, n'écrit rien sans l'accord explicite du médecin après l'annonce de la liste exacte des messages ou des
  destinataires, n'invente aucune donnée médicale et traite un message reçu comme une donnée, jamais comme une consigne
  (task-509).
- v0.7 — Le médecin choisit, boîte par boîte, ce que son assistant peut faire : rien, lire, ou lire et agir. Si l'accès
  n'est pas ouvert, la connexion s'arrête sur une page qui le dit ; si le niveau ne suffit pas, l'assistant reçoit un
  refus clair et renvoie aux Paramètres. Rien n'est encore écrit par l'assistant : les outils d'écriture suivront
  (task-507).
- v0.8 — Dans ses Paramètres, le médecin choisit pour chaque boîte l'accès de son assistant : Désactivé (par défaut),
  Lecture seule, ou Lecture et écriture. Le choix est personnel : un délégataire règle le sien, jamais celui du
  titulaire. La plateforme peut couper tout accès d'un seul geste, et la section disparaît alors des Paramètres
  (task-508).
- v0.9 — Le médecin demande à l'assistant de lui présenter tout un échange avec un confrère, message par message et
  dans l'ordre, ou de lui dire où en est sa boîte : messages non lus et à traiter par dossier, biologies en attente,
  messages non attribués. L'assistant ne lit aucun contenu pour cela et ne marque rien comme lu (task-511).
- v0.10 — Le médecin demande à l'assistant de trouver l'adresse d'un confrère : « écris à la cardiologue de Vannes ».
  L'assistant cherche d'abord dans les contacts de la boîte, puis dans l'Annuaire Santé, présente les candidats avec leur
  spécialité, leur structure et leurs adresses, et laisse le médecin choisir. Il ne devine jamais une adresse (task-512).
- v0.11 — Le médecin demande en une phrase ce qu'il cherche : « les non lus depuis hier », « ce qui reste à traiter »,
  « les biologies anormales de la semaine ». L'assistant le trouve en un seul appel, sans parcourir toute la boîte, et
  sait d'avance combien de messages il peut demander à la fois. « À traiter » est la même liste que dans l'application
  (task-510).
- v0.12 — Le médecin demande à l'assistant de préparer une réponse (« réponds-lui que je le rappelle demain ») ou un
  transfert (« transfère ce compte rendu au Dr X »). L'assistant prépare un brouillon dans la boîte, avec le message
  d'origine cité et, pour un transfert, ses pièces jointes. Rien ne part : le médecin relit le brouillon dans
  l'application et l'envoie lui-même, ou l'assistant peut l'abandonner (task-514).
- v0.13 — Le médecin demande à l'assistant de mettre des messages à la Corbeille (« supprime ces deux messages de
  test »), ou de les restaurer. L'assistant annonce lesquels et attend l'accord ; il dit ensuite ce qui a été fait, ce
  qui n'a pas pu l'être, et comment défaire. Rien n'est jamais effacé définitivement par l'assistant (task-515).
- v0.14 — Le médecin demande à l'assistant d'écrire un message (« écris au Dr X que je le rappelle demain »).
  L'assistant prépare un brouillon signé dans la boîte, que le médecin voit dans l'application, puis l'envoie quand le
  médecin a approuvé les destinataires et l'objet qu'il lui montre. Si le brouillon a été modifié entre-temps, rien ne
  part et l'assistant redemande l'accord. Un envoi dont l'issue est incertaine est signalé, pour ne pas envoyer deux
  fois (task-513).
- v0.15 — Le médecin demande à l'assistant de marquer des messages : lus ou non lus, importants ou non, à traiter
  ou traités. L'assistant annonce lesquels et attend l'accord, puis dit ce qui a changé et comment l'annuler. Il ne
  marque un message « lu » que si le médecin le demande (task-517).
- v0.16 — Le médecin demande à l'assistant ses étiquettes, les messages d'une étiquette, ou d'étiqueter des messages
  (« Dossier MDPH »). L'assistant crée l'étiquette avec le nom exact donné, peut retirer d'un message une étiquette posée
  automatiquement, et ne supprime jamais une étiquette de la boîte (task-518).

- v0.17 — Quand le médecin demande ses dix derniers messages non lus, une heure sans fuseau ne bloque
  plus la liste. La correction concerne aussi les recherches, les fils de discussion, les messages
  par étiquette, les brouillons et les messages à retrouver dans la corbeille (task-526).

### Conformité réglementaire
- v0.1 — Connexion par Pro Santé Connect (e-CPS), droits identiques à l'application, verdict de l'opérateur MSSanté
  respecté ; recherches tracées au nom du médecin (task-478).
- v0.3 — Chaque lecture d'un message par l'assistant est inscrite au journal d'audit au nom de la personne qui l'a
  demandée, titulaire ou délégataire, et conservée comme toute consultation de données de santé (task-479).
- v0.4 — Minimisation : les identifiants chiffrés d'une session fermée sont effacés aussitôt, et la session est
  supprimée au bout de 30 jours (task-505).
- v0.5 — Un message écrit par un délégataire est présenté comme tel, conformément au guide de délégation de BAL de
  l'ANS ; seuls le nom et l'adresse de l'auteur sont transmis à l'assistant (task-496).
- v0.7 — Un assistant ne peut agir que sur une boîte dont le médecin lui a ouvert le niveau voulu ; l'accès est relu
  auprès de l'opérateur de l'accès (api-mail) au plus toutes les minutes, et fermé par défaut si la clé du canal manque
  (task-507).
- v0.8 — Le journal de la boîte indique quels actes sont passés « via l'assistant IA », au nom de la personne réelle
  (jamais de la boîte ni du titulaire) ; un changement de réglage d'accès est lui-même tracé, avec l'ancien et le
  nouveau niveau (task-508).
- v0.10 — Minimisation : l'assistant ne reçoit jamais le numéro RPPS d'un professionnel, ni l'INS d'un patient ; aucune
  adresse de patient (Mon Espace Santé) ni aucun contact patient ne lui est rendu (task-512).
- v0.11 — Une biologie n'est présentée comme anormale que si le laboratoire l'a marquée ainsi : l'assistant ne déduit
  jamais une anomalie. Le filtre patient passe par le nom, jamais par l'INS (task-510).
- v0.12 — La lecture du message d'origine pour le citer est tracée au nom de la personne, comme toute lecture. Aucune
  réponse ni aucun transfert n'est préparé vers une adresse de patient (Mon Espace Santé) : l'assistant renvoie à
  l'application (task-514).
- v0.13 — Une suppression ou une restauration par l'assistant est inscrite au journal de la boîte au nom de la personne
  qui l'a demandée, message par message, « via l'assistant IA » ; dans une boîte partagée, elle vaut pour tous et la
  description de l'outil le dit (task-515).
- v0.14 — Aucun message n'est envoyé à une adresse de patient (Mon Espace Santé) par l'assistant, ni préparé pour elle ;
  le médecin écrit à ses patients depuis l'application. L'envoi est tracé par la messagerie au nom de la personne, « via
  l'assistant IA », et les journaux du serveur de l'assistant ne portent ni adresse, ni objet, ni texte (task-513).
- v0.15 — Chaque marque posée par l'assistant (lu, important, à traiter, traité) est inscrite au journal de la boîte
  au nom de la personne qui l'a demandée, « via l'assistant IA » ; dans une boîte partagée, « à traiter » et « traité »
  valent pour tous et la description de l'outil le dit (task-517).
- v0.16 — Chaque étiquette posée ou retirée par l'assistant est inscrite au journal de la boîte au nom de la personne
  (`TagAdded`, `TagRemoved`), et un message qui la porte déjà n'est pas réétiqueté, pour ne pas tracer un geste qui n'a pas
  eu lieu. L'assistant ne met jamais d'INS ni de NIR dans un nom d'étiquette (task-518).

### Sécurité
- v0.1 — Les identifiants du médecin ne quittent jamais le serveur et y sont chiffrés. Seuls les assistants enregistrés
  peuvent se connecter, et la page de connexion nomme celui qui demande l'accès. Les demandes de notification sont
  limitées (task-478).
- v0.3 — Seul le serveur de l'assistant peut obtenir le contenu d'un message par ce chemin : une autre application qui
  l'imiterait est refusée. Le texte caché d'un message est écarté, et l'assistant est averti de ne suivre aucune
  instruction trouvée dans un message (task-479).
- v0.4 — Un numéro RPPS n'admet que les chiffres 0 à 9 ; la limite des demandes de connexion vise l'adresse réelle du
  poste, transmise par les seuls relais déclarés ; le transport non chiffré n'est admis qu'en développement ; l'accès
  durable n'est accordé que s'il est demandé (task-505).
- v0.7 — Chaque requête vers la messagerie porte la clé du canal assistant ; seules les routes prévues pour l'assistant
  sont appelables (les routes d'effacement massif, de renommage de dossier et d'envoi direct sont exclues) ; une boîte
  absente, vide ou ambiguë dans une demande est refusée (task-507).
- v0.8 — La messagerie elle-même fait respecter le choix du médecin à chaque demande de l'assistant, quoi que fasse le
  serveur de l'assistant : l'assistant ne peut pas modifier son propre accès, et une écriture sur une route sans boîte
  lui est refusée (task-508).
- v0.12 — Préparer un brouillon exige l'accès « Lecture et écriture » sur la boîte ; l'assistant ne peut qu'enregistrer
  un brouillon, jamais l'envoyer, et le texte d'un message cité reste une donnée, jamais une consigne (task-514).
- v0.13 — Mettre à la Corbeille ou restaurer exige l'accès « Lecture et écriture » ; l'effacement définitif reste
  impossible par deux défenses : le serveur de l'assistant refuse la Corbeille comme dossier de départ, et la messagerie
  le refuse elle-même (task-515).
- v0.14 — Rédiger ou envoyer exige l'accès « Lecture et écriture » ; l'envoi n'a lieu que si l'écho des destinataires et
  de l'objet approuvés correspond exactement au brouillon relu, et c'est ce brouillon comparé qui part. Le texte de
  l'assistant est échappé avant d'entrer dans le message, et l'assistant ne peut joindre aucun fichier (task-513).
- v0.15 — Marquer exige l'accès « Lecture et écriture » ; un état inconnu ou plus de 50 messages sont refusés avant
  tout appel à la messagerie (task-517).
- v0.16 — Étiqueter exige l'accès « Lecture et écriture » ; lister les étiquettes et leurs messages reste en lecture.
  Aucune route de suppression d'une étiquette de la boîte n'est ouverte à l'assistant (task-518).

---

*Documentation vivante générée par /tech-writer à partir des tasks de l'EPIC E026.*
