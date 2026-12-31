# Épreuve « fils de conversation »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain, jouées par des gestes sur la vraie API, une
vraie base PostgreSQL et le serveur de messagerie du banc : 138 cas, quatre graines de 110 s. Chaque cas porte deux échanges
et deux personnes sur la même boîte. Aucun correctif, aucune task rédigée : l'humain choisit.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Un échange tient sur une ligne, celle de son message le plus récent | 2 006 | 166 | E3, E5, E9 | oui : ligne du plus ancien message |
| R2 | Le nombre de la ligne est celui des messages affichés | 2 206 | 384 | E7, E8, E10 | oui : copies comptées deux fois |
| R3 | Ouvrir l'échange le marque lu, et lui seul | 855 | 12 | E4, E6 | oui : un seul message marqué lu |
| R4 | Le même échange, quel que soit le message ouvert | 2 504 | 186 | E2 | oui : échange suivi sur un seul lien |
| R5 | « Traité » traite aussi les messages plus anciens, et eux seuls | 702 | 0 | aucun, elle tient | oui : messages plus récents traités aussi |
| R6 | « Annuler » rend l'état d'avant, et rien d'autre | 702 | 0 | aucun, elle tient | oui : un seul message annulé |
| R7 | La réponse part à tous les participants, et à eux seuls | 414 | 18 | E1 | oui : destinataires en copie oubliés |

Le nombre d'écarts mesure le générateur, pas la vie réelle.

**Ce qui tient** :
- R5 et R6 en entier : message seul ou sélection, message attribué à un collègue, déjà traité, remis à traiter, biologie à
  acquitter, brouillon et Corbeille ;
- les sept règles sur un échange ordinaire, et quand le seul défaut est un message à soi-même, une copie dans un autre
  dossier, un message en Corbeille, un début d'échange absent, deux messages à la même seconde ou une horloge décalée : aucun
  écart. La Corbeille est comptée **et** affichée, donc les deux disent la même chose ;
- connecté et hors ligne donnent la même liste, y compris quand elle est fausse.

## Les trois causes

| Cause | Constats | Où |
|---|---|---|
| Un identifiant de message est reconnu comme **morceau** d'un autre (« 12@labo » dans « 112@labo ») | E1 à E4 | ouverture, réponse, liste |
| La liste compte ce que l'échange ouvert n'affiche pas : **accusés** et **brouillons** | E5 à E8 | liste |
| La liste regroupe sur le premier message cité, l'ouverture suit les liens **de proche en proche** | E9, E10 | liste |

## Constats

### E1 — Une réponse part à des correspondants d'un autre échange
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:45`
- **Cause** : l'échange est réuni en cherchant l'identifiant de chaque message comme un morceau de texte dans les en-têtes des autres. Si un identifiant en contient un autre, deux échanges sans lien n'en font qu'un, et leurs participants aussi.
- **Effet pour le médecin** : la réponse écrite pour un patient part aussi aux correspondants d'un autre patient, et se range dans l'autre échange. Un message envoyé ne se rattrape pas. Les destinataires sont affichés au-dessus de la zone de saisie, seul moyen de le voir.
- **Gravité** : critique
- **Fréquence** : rare
- **Issue** : task
- **Rejeu** : graine 40000022

Fréquence inconnue, donc « rare » : il faut un logiciel qui numérote ses messages à la suite, sans zéros devant, et deux de ces
numéros dans la même boîte. Aucun logiciel de ce genre n'a été identifié ; l'écart est peut-être théorique. Une lecture des
identifiants d'une vraie boîte trancherait. Autres rejeux : 40000028, 40000005. task-268 avait laissé cette recherche hors de
son périmètre, sans la dire voulue. « Traité » n'a pas ce défaut : il sépare les échanges par identifiant exact.

### E2 — L'échange ouvert montre les messages d'un autre échange
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:45`
- **Cause** : même cause qu'E1.
- **Effet pour le médecin** : les messages de deux correspondances, donc de deux patients possibles, se suivent dans le même échange, sans séparation.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 40000022

Même fréquence et même correctif qu'E1. Autre rejeu : 30000009.

### E3 — Un échange disparaît de la liste en mode Conversation
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2621`
- **Cause** : même recherche par morceau, côté liste. Le message le plus récent est pris dans l'autre échange, donc aucun message du premier n'est retenu comme ligne.
- **Effet pour le médecin** : les deux écrans cachent les messages qui ne sont pas la ligne de leur échange. L'échange entier est invisible en mode Conversation. Il reste visible en mode Liste.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 20000030

Même fréquence qu'E1. Même recherche connecté : `OnlineMailDataProvider.cs:274`. Le nombre de la ligne devient faux aussi (R2,
20000030). Autre rejeu : 40000005.

### E4 — Ouvrir un échange marque lus les messages d'un autre
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:45`
- **Cause** : même cause qu'E1 : tous les messages réunis sont marqués lus.
- **Effet pour le médecin** : un message non lu d'un autre correspondant perd son gras sans que son échange ait été ouvert. S'il disparaît aussi de la liste (E3), plus rien ne le signale.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 40000022

Même fréquence et même correctif qu'E1. Autre rejeu : 40000005.

### E5 — Un accusé devient la ligne de l'échange, ou une ligne à part
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2585`
- **Cause** : la liste choisit le message le plus récent sans écarter les accusés de lecture ou de distribution. L'accusé qui ne cite que le message auquel il répond forme en plus son propre échange.
- **Effet pour le médecin** : la ligne montre l'accusé à la place du dernier message du confrère, ou l'échange occupe deux lignes.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000029

Occasionnel : l'accusé de lecture se demande message par message, case décochée au départ sur les deux écrans, et la réponse
écrite dans l'échange n'en demande jamais. Celui qu'envoie notre propre application ne cite que l'original
(`MdnService.cs:276`), donc il fait une ligne à part au milieu d'un échange. Accusé affiché comme ligne : 30000016.

### E6 — La ligne reste en gras après l'ouverture, à cause d'un accusé non lu
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ConversationService.cs:340`
- **Cause** : l'ouverture ne marque lus que les messages affichés, donc pas l'accusé. La liste, elle, le compte comme non lu.
- **Effet pour le médecin** : l'échange paraît toujours non lu. Le rouvrir n'y change rien ; il faut retrouver l'accusé en mode Liste.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000029

Même fréquence qu'E5. La revue de task-494 (H1) l'avait laissé à l'arbitrage ; la réponse Q1 du 2026-12-31 le tranche. Autre
rejeu : 10000002.

### E7 — Le nombre de messages compte les accusés
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2667`
- **Cause** : le compte prend toutes les lignes de la base qui citent l'échange, accusés compris. L'ouverture les écarte.
- **Effet pour le médecin** : la ligne annonce 6 messages, l'échange en montre 5. Il cherche celui qui manque.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 30000016

Même fréquence qu'E5.

### E8 — Le nombre de messages compte le brouillon de réponse
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2667`
- **Cause** : même compte qu'E7, brouillons compris.
- **Effet pour le médecin** : un message de trop sur la ligne tant que la réponse n'est pas envoyée.
- **Gravité** : mineur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 40000019

Courant : les deux écrans enregistrent un brouillon toutes les 30 s pendant la rédaction. E5 à E8 se corrigent au même endroit.

### E9 — Un échange se partage en plusieurs lignes quand un logiciel cite mal les messages précédents
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2450`
- **Cause** : la liste rattache un message au premier message qu'il cite. Si le logiciel du confrère ne cite que le précédent, ou raccourcit la liste, la réponse n'est plus rattachée au début de l'échange.
- **Effet pour le médecin** : deux lignes pour le même échange, chacune ouvrant l'échange complet. Rien n'est perdu.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000015

Fréquence inconnue, donc « rare » : nos applications citent tout, et la part des logiciels de confrères qui ne le font pas n'est
pas mesurée. Même cause connecté : `OnlineMailDataProvider.cs:231`. Citations raccourcies : 40000031. Si la mesure dit « occasionnel », l'issue devient une task.

### E10 — Le nombre de messages est trop petit pour ces mêmes échanges
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2667`
- **Cause** : même cause qu'E9 : seuls les messages qui citent la même racine sont comptés.
- **Effet pour le médecin** : la ligne annonce 2 messages, l'échange en montre 3. Quand elle n'en annonce qu'un, les deux écrans ouvrent le message seul, pas l'échange.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000015

Même fréquence qu'E9. Autre rejeu : 40000031. Un message qui cite l'échange sans dire à quel message il
répond fausse aussi le nombre : 10000023, 20000012.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 10 min, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Sans test | Score |
|---|---|---|---|---|
| `ConversationParticipants.cs` | 30 | 0 | 1 | 96,8 % |
| `ConversationReplyComposer.cs` | 30 | 5 | 0 | 85,7 % |
| `MailHandlingService.cs` | 34 | 5 | 7 | 73,9 % |
| `ConversationService.cs` | 36 | 7 | 6 | 73,5 % |
| `MailRepository.cs` | 78 | 16 | 17 | 70,3 % |
| `OnlineMailDataProvider.cs` | 31 | 34 | 1 | 47,0 % |
| `MailThreadHandlingRule.cs` | 1 | 3 | 1 | 20,0 % |
| `ConversationRepository.cs` | 0 | 0 | 14 | 0 % |
| `MailHandlingRepository.cs` | 0 | 0 | 23 | 0 % |
| `ThreadMessageIds.cs` | 0 | 0 | 36 | 0 % |

Les trois zéros ne disent rien : ces requêtes ne sont jouées que par les tests d'intégration, que Stryker ne joue pas.

Dix erreurs non vues ont été retenues pour leur effet métier et rejouées avec les sept sabotages contre les tests existants,
**intégration comprise** : 15 défauts sur 17 sont vus, dont les sept sabotages. Les deux autres ne font rougir aucun test :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **S7** | connecté, une réponse qui ne cite que son parent compte l'échange, même si ce parent est hors de la page (`OnlineMailDataProvider.cs:172`) | la ligne perd son nombre et ouvre le message seul |
| **S8** | la même chose hors ligne (`MailRepository.cs:2343`) | même effet |

Un seul test d'intégration couvre les deux, dans `FilsTestsVerts.cs.txt` : vert sur le code sain, rouge sur S7 seul et sur S8
seul. Le fichier porte deux autres tests, pour S3 et S5 : un test existant les voit déjà, ceux-ci les gardent mieux. Les trois
sont verts sur le code actuel et ne sont **pas** dans api-mail. Tous les mutants non tués : `mutants.md` et `mutation.json`.

**Aucun test rouge n'est joint** : E1 à E10 sont prouvés par le générateur (`EpreuveFils.cs.txt`) et leurs graines, pas encore
par des tests réduits.

Contrôle sur les suites entières, les défauts non vus par les classes proches (S3, S7, S8) posés ensemble : aucun rouge sur
`application` (5 271 tests passés), `domain` (432), `infrastructure` (799) et `integration` (1 956 passés, 19 ignorés). Un seul
rouge sur `api` (1 600) : un test d'architecture voit S3, la trace d'« Annuler » supprimée. S3 est donc compté comme gardé.

E1 à E10 auront aussi besoin de leur test permanent s'ils sont retenus : la règle, sur des cas réduits et une graine fixe.

## Limites

- Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients (`client-angular` 8691cb8e, `client-mobile`
  3e83a07).
- Les destinataires d'E1 sont lus dans la copie rangée dans Envoyés, pas dans les boîtes des destinataires.
- La fréquence des identifiants contenus l'un dans l'autre et des citations incomplètes n'est pas mesurée. Les seuls messages
  disponibles sont ceux du banc.
- **Horloge décalée** : un message plus ancien daté après celui qu'on traite reste à traiter. C'est `voulu` (réponse Q4), donc
  l'épreuve ne le compte pas comme un écart.
- Redis est un substitut sans mémoire : les défauts de cache échappent à l'épreuve.
- Carte faite par `git grep` et lecture : graphify est absent de la VM, Serena n'a pas été utilisée.
- 138 cas seulement : chaque geste passe par le serveur de messagerie. Un défaut qui demande plus de deux formes à la fois peut
  échapper.

## Ce que la campagne apprend sur la méthode

- **Un sabotage se tire aussi longtemps que le tir normal.** R2 et R7 avaient déjà des écarts. Tirés 40 s contre 110 s, leurs
  sabotages sortaient « PAS VU » ; à durée égale, ils sont vus (570 contre 384, 56 contre 18). L'outil compare des nombres, il
  devrait refuser deux durées différentes.
- **`epreuve.py mutation` n'a pas le filtre de task-602.** Sur `Application`, il rejoue 5 261 tests et dépasse sa borne de 25 min
  sans aucun score. Avec les seules classes liées, il finit en 10 min. À reporter dans l'outil.
- **Le contrôle des tests existants est la partie longue** : environ 5 min par défaut, presque tout en intégration, l'un après
  l'autre. Deux copies en parallèle divisent ce temps.
- **Les suites entières ont encore sauvé une fausse annonce.** S3 semblait sans test ; un test d'architecture, dans un autre projet,
  le voit.
- **Écrire les questions avec leur proposition a suffi** : la validation est arrivée en une réponse.
