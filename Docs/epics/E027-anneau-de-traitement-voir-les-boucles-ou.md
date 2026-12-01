# E027 — Anneau de traitement : voir les boucles ouvertes

> **Statut** : 🟡 En cours — 5 features livrées : 4 mergées (tasks 497, 498, 499, 500, et le correctif task-501), la cinquième en attente de validation (task-503).
> **Modèle** : task-driven
> **Version** : 0.6
> **Auteur** : PO forge (task-497)
> **Audience** : PO, médecins, secrétaires médicales, direction, conformité
> **Dernière mise à jour** : 2026-12-01
> **Vue ingénierie** : [E027-Changelogs.md](E027-Changelogs.md)

---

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
- [Annexe — Sources documentaires](#annexe--sources-documentaires)
- [État de couverture (2026-12-01)](#état-de-couverture-2026-12-01)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Chaque message qui attend une action porte un **anneau incomplet**. Chaque étape franchie remplit un segment, le vide
montre ce qui reste à faire, et l'anneau se ferme d'une coche quand le message est traité. Le médecin ne gère plus des
messages : il gère des **boucles ouvertes**.

D'un regard sur sa liste, le praticien, sa secrétaire ou son confrère voit où en est chaque message, à qui il est
confié, s'il porte une anomalie de biologie et, à terme, depuis combien de temps il attend. L'anneau n'invente rien :
il dessine ce que la boîte sait déjà (lu, traité, attribué, acquitté), pour toutes les personnes qui y travaillent.

*Source : demande du product owner du 2026-11-27 et phase de conception validée le même jour
([spécification](../specs/anneau-de-traitement/specification.md), variante D des
[maquettes](../specs/anneau-de-traitement/maquettes.html), [revue de design](../specs/anneau-de-traitement/revue-design.md)).*

---

## 2. Objectifs métier

- Le praticien voit d'un regard **où en est** chaque message qui attend une action, sans l'ouvrir.
- Dans une boîte partagée, chacun voit **à qui** un message est confié, et ce que **personne n'a pris**.
- Un compte rendu de biologie anormal se repère par sa **gravité** jusqu'à sa résolution, et l'anomalie reste visible
  une fois la boucle fermée.
- Ce qui **traîne** se voit avant de devenir un oubli, avec des seuils adaptés à la gravité : quelques heures pour une
  valeur critique, quelques jours pour un courrier.
- Le tableau de bord dit ce qui est **en retard** et ce qui n'est **affecté à personne**, et y mène d'un geste.

---

## 3. Acteurs concernés

| Acteur | Rôle dans l'EPIC |
|--------|------------------|
| Médecin titulaire de la boîte | Utilisateur principal : suit ses boucles ouvertes, confie des messages, acquitte la biologie |
| Secrétaire ou assistante délégataire | Travaille dans la boîte du médecin : voit les mêmes anneaux, reconnaît d'un fond plein les messages qui lui sont confiés |
| Confrère membre d'une boîte organisationnelle | Partage les mêmes boucles que les autres personnes de la boîte |
| Laboratoire de biologie | Pose l'anomalie ou la valeur critique sur le compte rendu ; l'anneau en reprend la gravité, sans jamais la recalculer |
| Patient, confrère destinataire | Le tiers dont la boucle attend la réponse après un rappel, une convocation ou un adressage |

---

## 4. Features de l'EPIC

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans
> la section *État de couverture*.

| Fonctionnalité | Ce que le praticien peut faire | Tasks | Statut |
|---|---|---|---|
| L'anneau dans la liste et le détail | Voir, à la place de l'initiale de l'expéditeur, un anneau qui dit l'étape atteinte par chaque message à traiter : trois étapes pour un courrier (reçu, lu, traité), quatre pour un compte rendu de biologie à acquitter (reçu, pris connaissance, suite donnée, résolu). Lire au centre les initiales de la personne à qui le message est confié, sur fond plein quand c'est soi ; lire à droite « Non affecté », « Attente patient » ou « Attente confrère ». Reconnaître la gravité à la couleur, ambre pour une anomalie, rouge pour une valeur critique. Ouvrir le message et trouver l'anneau, les étapes datées et signées, et les boutons d'acquittement rangés par étape : dans la section « Traitement » du panneau latéral sur le web, en tête du message sur le mobile. Revenir à l'icône classique si on le préfère | task-497, task-501 | ✅ Livrée et mergée |
| Une ligne de liste allégée | Lire une ligne qui ne dit que l'utile : plus de « Non affecté » ni d'identifiant écrits, le nombre de messages d'une conversation en pastille grise sur l'anneau, la réponse envoyée en icône au bord de l'anneau, deux valeurs de biologie au plus puis « +N », une seule date, moins de puces redondantes | task-500 | ✅ Livrée et mergée |
| Ancienneté et légende des anneaux | Voir depuis combien de temps une boucle est ouverte (« J+N », ou « H+N » pour une valeur critique) dès le premier seuil, et le compteur en fond plein avec « en retard » au dernier ; lire « Ouvert depuis N jours » dans le détail ; régler les seuils de la boîte, partagés par toutes les personnes qui y travaillent ; choisir les signes que l'on veut voir et le contraste renforcé ; ouvrir une légende qui dessine chaque état et cite les seuils en vigueur | task-498 | ✅ Livrée et mergée |
| Tableau de bord : boucles en retard | Lire sous les tuiles « À traiter », « Pour moi » (mobile) et « Bio à acquitter » combien de boucles sont en retard ; toucher un nombre pour ouvrir la liste correspondante, réduite aux boucles en retard, et retirer ce filtre d'un geste ; ouvrir la légende des anneaux depuis le tableau de bord | task-499 | ✅ Livrée et mergée |
| Tableau de bord : le retard que personne n'a pris | Dans une équipe qui se répartit les messages, lire sous « À traiter » la ligne « dont N en retard que personne n'a pris », qui n'apparaît que lorsqu'il y en a ; la toucher pour ouvrir ces seuls messages. La tuile « Non affectées » disparaît : elle comptait tous les messages sans personne attribuée, ce qui est leur état normal. Lire la tuile de biologie à acquitter sans répétition : le nombre de valeurs critiques une seule fois, puis le nombre en retard | task-503 | 🟡 Livrée, en attente de validation |

---

## 5. Workflow entre Features

Le parcours d'un message à traiter, tel que l'anneau le montre :

```mermaid
flowchart LR
    A[Un message à traiter arrive] --> B{Sa nature}
    B -->|Courrier, message,<br/>biologie sans anomalie| C[Reçu<br/>1 segment sur 3]
    C -->|Le message est ouvert| D[Lu<br/>2 segments sur 3]
    D -->|Traité, répondu, rangé…| Z[Boucle fermée<br/>coche]
    B -->|Biologie avec anomalie| E[Reçu<br/>1 segment sur 4]
    E -->|Pris connaissance| F[2 segments sur 4]
    F -->|Rappel patient, convocation,<br/>adressage confrère| G[Suite donnée<br/>Attente patient ou confrère]
    G -->|Marquer comme résolu| Z
    C -.->|À traiter par…| H[Initiales<br/>dans l'anneau]
    E -.->|À traiter par…| H
    C -.->|Le temps passe| I[J+N, puis en retard]
    E -.->|Le temps passe| I
    I -.-> J[Tableau de bord :<br/>en retard, et le retard<br/>que personne n'a pris]
```

L'anneau est livré (task-497), l'ancienneté aussi (task-498), et le tableau de bord dit ce qui est en retard
(task-499). Le signal « en retard que personne n'a pris » est livré et attend la validation (task-503).

### Lire un anneau

| Ce que le praticien voit | Ce que cela veut dire |
|---|---|
| Segments pleins et traits fins | Les étapes franchies, et celles qui restent |
| Une coche dans un cercle fin | La boucle est fermée : le message est traité |
| Un cercle en pointillé | Hors suivi : message « Pour info », accusé, message antérieur à la date de début du suivi. Aucune action n'est attendue |
| Des initiales au centre | Le message est confié à cette personne ; sur fond plein, il vous est confié ; barrées, la personne n'a plus accès à la boîte |
| « Non affecté » à droite | Le message attend une action et personne ne l'a pris. Ce signe n'apparaît que dans une boîte d'au moins deux personnes |
| « Attente patient », « Attente confrère » | La suite est entre les mains d'un tiers, après un rappel, une convocation ou un adressage |
| Anneau ambre ou rouge | Un compte rendu avec anomalie (ambre) ou avec valeur critique (rouge) reste à acquitter |
| Un ⚠ atténué sur une ligne fermée | L'anomalie demeure, même une fois la boucle fermée |
| « J+N » ou « H+N » près de l'anneau | La boucle est ouverte depuis N jours (N heures pour une valeur critique) et a passé le premier seuil de la boîte |
| Le compteur en fond plein | La boucle est en retard : le dernier seuil de la boîte est atteint, et l'état en clair le dit |

L'état de chaque anneau s'écrit en clair au survol sur l'application web et à l'appui long sur l'application mobile,
par exemple : « Courrier. Étape 2 sur 3 : lu ; reste : traité. À traiter par … ». Ce texte ne cite jamais le patient.

### Dans la liste

L'anneau prend la place de l'initiale de l'expéditeur, à gauche de la ligne. Les signes « non lu » (gras, point)
restent. La pastille d'initiales et la pastille « Traité » disparaissent de la ligne : l'anneau les porte. Dans
Envoyés, Brouillons et Corbeille, la ligne garde l'initiale de l'expéditeur. Le badge ⚠ du nombre de comptes rendus à
acquitter reste à droite, inchangé (task-497).

La ligne est allégée (task-500, décisions du 2026-11-27) : l'anneau porte aussi le nombre de messages d'une
conversation, en pastille grise en haut à droite (sur le mobile, un appui déplie le fil), et l'icône « répondu » à son
bord, en bas à droite. « Non affecté », « N messages » et l'identifiant du message ne s'écrivent plus sur la ligne :
« Non affecté » reste dans l'état en clair de l'anneau, l'identifiant dans son texte au survol. Deux valeurs de
biologie au plus, les critiques d'abord, puis « +N autres » ; une seule date par ligne ; plus de « MESSAGE » ni de
« COURRIER » ; « Envoyé » et « Brouillon » seulement hors de leur dossier ; sur le mobile, plus de puce « Biologie » en
mode anneau, plus de code « (H) », et « Document médical » en icône. En mode sélection, la case remplace l'anneau et
la ligne reprend ce qu'il porterait.

### Dans le détail

Sur l'application web, le bloc de l'anneau est la première section, « Traitement », du panneau « Actions & dossier » :
il ne charge pas la lecture du message. Panneau replié, son icône porte une pastille tant qu'un compte rendu reste à
acquitter ; la puce « Acquittement à traiter » de l'en-tête et l'avis « ce compte rendu reste à acquitter » ouvrent la
section (décision du 2026-11-27). Sur l'application mobile, qui n'a pas de panneau latéral, le bloc est en tête du
message. Il montre un anneau et la liste de ses étapes : « Reçu » avec sa date d'arrivée, « Lu », « Traité par …
le … » avec le geste, et chaque acquittement avec son auteur et sa date. Pour un compte rendu à acquitter, les boutons
sont juste sous l'anneau, rangés par étape : « Pris connaissance » ; « Rappel patient », « Convocation », « Adressage
confrère » ; « Marquer comme résolu ». La fenêtre de confirmation et la note ne changent pas. Un message qui porte
plusieurs comptes rendus à acquitter montre un anneau et ses boutons par compte rendu ; dans la liste, le moins avancé
commande l'anneau. « Traité », « Remettre à traiter » et « À traiter par » restent à leur place habituelle (task-497).

### En direct, pour toute la boîte

Chaque geste remplit son segment par une courte transition. Un acquittement, même intermédiaire, met à jour l'anneau
chez les autres personnes connectées à la boîte, sans rechargement, comme « Traité » et l'attribution (task-497).

Un message peut exister en plusieurs copies : la réponse que la boîte s'est aussi adressée est à la fois dans la Boîte
de réception et dans Envoyés. « Traité » et « Remettre à traiter » valent pour le message, donc pour toutes ses copies :
la ligne de la Boîte de réception se ferme et se rouvre sans rechargement, chez la personne qui agit comme chez ses
collègues, même quand le geste a été fait sur la copie d'Envoyés. Le message traité est lu dans toutes ses copies. Sur
une conversation, « Vue email » ouvre le message de la ligne d'où la conversation a été ouverte, et non la dernière
bulle du fil : « Traité » agit alors sur la ligne que voit le praticien (task-501).

### Préférence d'affichage

Dans les Paramètres, chaque personne choisit « Affichage de la liste : Anneau de traitement » (par défaut) ou « Icône
classique ». En icône classique, la liste redevient celle d'avant, pastilles comprises ; le bloc du détail ne change
pas. Ce choix est propre à chaque personne et revient à la réouverture (task-497).

### Depuis combien de temps une boucle est ouverte

Une boucle ouverte se compte à partir de l'arrivée du message, ou du geste « Remettre à traiter » s'il a été rouvert.
Avant le premier seuil, rien ne s'affiche. À partir du premier seuil, la ligne porte « J+N », N étant le nombre de jours
calendaires écoulés ; pour une valeur critique de biologie, « H+N » en heures jusqu'à 72 heures, puis « J+N ». Au dernier
seuil, le compteur passe en fond plein et l'état en clair de l'anneau ajoute « en retard ». Dans le détail, le bloc de
l'anneau dit « Ouvert depuis N jours », et « en retard » au dernier seuil. Une boucle fermée ou hors suivi n'affiche
jamais d'ancienneté. Le compte se fait sur le poste du praticien, à l'heure de son fuseau (task-498).

### Les seuils de la boîte

Trois seuils par catégorie, strictement croissants :

| Catégorie | 1er seuil | 2e seuil | En retard |
|---|---|---|---|
| Biologie critique | 4 h | 24 h | 72 h |
| Biologie avec anomalie | 1 j | 3 j | 7 j |
| Courrier et tout le reste | 3 j | 7 j | 14 j |

Ce sont les valeurs par défaut. Les seuils appartiennent à la boîte : toute personne qui y travaille peut les changer,
dans « Boîte aux lettres » des Paramètres sur l'application web, dans « Suivi » sur l'application mobile, et tout le
monde voit les mêmes. Une valeur refusée (non entière, hors bornes, non croissante) est expliquée sous le champ. Chaque
changement est tracé au nom de la personne qui l'a fait, avec les anciennes et les nouvelles valeurs (task-498).

### Ce que chacun choisit d'afficher

Chaque personne choisit les signes qu'elle veut voir : affectation (initiales, « Non affecté »), attente d'un tiers,
gravité, ancienneté, animations ; tous sont affichés par défaut. « Contraste renforcé », inactif par défaut, épaissit et
assombrit les traits. Masquer la couleur de gravité laisse le badge ⚠ : une anomalie à acquitter reste toujours
visible. Ces choix sont propres à la personne et ne changent rien pour ses collègues (task-498).

### La légende des anneaux

La légende dessine chaque état avec l'anneau réel : étapes, boucle fermée, hors suivi, initiales (d'un collègue, de
soi, d'une personne dont l'accès est retiré), « Non affecté », attente d'un tiers, gravité, compteur et retard. Elle cite
les seuils en vigueur de la boîte, suit les préférences de la personne, et rappelle que les messages « Pour info », les
accusés et les messages antérieurs au suivi n'ouvrent pas de boucle. Sur l'application web, c'est la section « Anneau de
traitement » des Paramètres ; sur l'application mobile, l'entrée du même nom ouvre une page (task-498).

### Le tableau de bord : ce qui traîne, ce que personne n'a pris

Les tuiles du tableau de bord disent ce qui est en retard (task-499), et signalent le retard que personne n'a pris
(task-503) :

| Tuile | Ce qu'elle dit | Ce qu'elle ouvre |
|---|---|---|
| À traiter | Le nombre de messages à traiter de la Boîte de réception, puis « dont N en retard ». Dans une équipe qui se répartit les messages : « dont N en retard que personne n'a pris » | La liste « À traiter » ; depuis « dont N en retard », la même liste réduite aux boucles en retard ; depuis « que personne n'a pris », les seuls messages en retard sans personne attribuée |
| Pour moi (application mobile) | Les messages confiés à la personne qui regarde, puis « dont N en retard » | La liste « Pour moi », ou ses seules boucles en retard |
| Bio à acquitter | Les comptes rendus à acquitter, le nombre de valeurs critiques mis en avant, puis le nombre en retard : chaque nombre une seule fois | La liste des résultats à acquitter, ou ceux en retard |

« dont N en retard » n'apparaît que s'il y a au moins une boucle en retard. La liste ouverte affiche ses filtres « En
retard » et « Non affecté » en tête ; un geste en retire un et élargit la liste. Les nombres se mettent à jour sans
rechargement quand une personne de la boîte traite, attribue ou acquitte un message. Une icône d'aide sur la tuile
« À traiter » ouvre la légende des anneaux. Si les nombres ne peuvent pas être lus, la tuile le dit.

« En retard » veut dire la même chose sur le tableau de bord et sur la ligne de la liste : le dernier seuil de la
boîte est atteint.

« dont N en retard que personne n'a pris » est un signal d'exception : le message a dépassé son dernier seuil et
personne ne s'en est chargé. Il n'apparaît que dans une boîte qui pratique l'attribution, c'est-à-dire où au moins deux
personnes travaillent et où un message a été confié à quelqu'un dans les 30 derniers jours. Un médecin seul ne le voit
jamais, une équipe qui ne se répartit pas les messages non plus. À zéro, rien ne s'affiche (task-503).

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| L'anneau dessine, il n'ajoute rien | L'anneau représente des états que la boîte connaît déjà : lu, traité, attribué, acquitté. Aucun état nouveau n'est saisi, aucun acte nouveau n'est créé ; chaque geste qui le fait avancer reste tracé comme avant, au nom de la personne qui l'a fait | ✅ Implémenté (task-497) |
| Qui a un anneau | Un message à traiter a un anneau ouvert ; un message traité, un anneau fermé. Les messages « Pour info », les accusés, les rapports et les messages arrivés avant la date de début du suivi sont hors suivi. Envoyés, Brouillons et Corbeille n'ont jamais d'anneau | ✅ Implémenté (task-497) |
| Les étapes suivent le geste réel | Un courrier passe par reçu, lu, traité. Un compte rendu de biologie à acquitter passe par reçu, pris connaissance, suite donnée, résolu : l'étape suit la dernière action, et une action peut en sauter une. Le compte rendu le moins avancé commande l'anneau de la liste | ✅ Implémenté (task-497) |
| La couleur ne dit que la gravité clinique | Neutre sans compte rendu à acquitter, ambre pour une anomalie, rouge pour une valeur critique, telles que le laboratoire les a posées. Aucun état ne repose sur la seule couleur : segments, coche, pointillé, initiales et texte suffisent en niveaux de gris | ✅ Implémenté (task-497) |
| Fermer la boucle n'efface pas l'anomalie | Un message traité ou hors suivi qui porte une anomalie garde un ⚠ atténué | ✅ Implémenté (task-497) |
| À qui le tour se lit dans l'anneau | Les initiales de la personne à qui le message est confié sont au centre de l'anneau, sur fond plein pour soi, barrées si l'accès est retiré. « Non affecté » ne s'affiche que dans une boîte d'au moins deux personnes actives | ✅ Implémenté (task-497) |
| L'état en clair ne nomme jamais le patient | Le texte de l'anneau décrit l'étape et la personne responsable, jamais le patient, son INS ni une valeur de biologie | ✅ Implémenté (task-497) |
| L'anneau appartient à la boîte | Titulaire, délégataire et membre voient les mêmes anneaux, mis à jour en direct. Seul le fond plein des initiales dépend de la personne qui regarde. Une personne sans accès ouvert par l'opérateur ne voit rien | ✅ Implémenté (task-497) |
| L'affichage est un choix personnel | Le choix entre anneau et icône classique appartient à la personne et n'est pas tracé | ✅ Implémenté (task-497) |
| Les seuils d'ancienneté appartiennent à la boîte | Trois seuils par catégorie (valeur critique en heures, biologie et courrier en jours), réglables par toute personne active de la boîte ; chaque changement est tracé au nom de son auteur, avec les anciennes et les nouvelles valeurs | ✅ Implémenté (task-498) |
| L'ancienneté part de l'ouverture de la boucle | Elle se compte en jours calendaires depuis l'arrivée du message, ou depuis « Remettre à traiter » s'il a été rouvert ; une boucle fermée ou hors suivi n'en affiche jamais | ✅ Implémenté (task-498) |
| Les signes affichés sont un choix personnel | Chaque personne masque ou montre affectation, attente, gravité, ancienneté et animations, et choisit le contraste renforcé, sans effet pour ses collègues. Une anomalie à acquitter garde toujours son badge ⚠ | ✅ Implémenté (task-498) |
| Un message en plusieurs copies a un seul état | Traiter, remettre à traiter ou lire un message vaut pour toutes ses copies (Boîte de réception et Envoyés) ; chaque ligne affichée suit le geste, en direct pour toute la boîte, et le geste reste tracé une seule fois au nom de son auteur | ✅ Implémenté (task-501) |
| « En retard » veut dire la même chose partout | Le tableau de bord et la liste comptent les mêmes boucles en retard, selon les seuils de la boîte : dernier seuil atteint, en jours calendaires (en heures pour une valeur critique), depuis l'arrivée ou depuis « Remettre à traiter » | ✅ Implémenté (task-499) |
| Le retard que personne n'a pris ne se signale qu'à une équipe qui se répartit le travail | La ligne « dont N en retard que personne n'a pris » n'apparaît que dans une boîte d'au moins deux personnes actives où un message a été confié à quelqu'un dans les 30 derniers jours, et seulement s'il y a au moins un tel message. Ailleurs, un message sans personne attribuée est l'état normal, pas une exception | 🟡 Implémenté, en attente de validation (task-503) |
| Un nombre ne s'écrit qu'une fois | La tuile de biologie à acquitter affiche le nombre de valeurs critiques une seule fois, puis le nombre en retard : une valeur critique demande un geste immédiat, en retard ou non | 🟡 Implémenté, en attente de validation (task-503) |

---

## 7. Contraintes et hypothèses

### Contraintes

- **« Lu » est partagé par la boîte.** Le segment « lu » veut dire « lu par une personne de la boîte », pas forcément
  par soi. L'étape « Lu » du détail s'affiche sans date ni auteur.
- **La gravité dépend du codage du laboratoire.** Certains codes d'anomalie ne sont pas encore reconnus par la
  messagerie (task-467) : tant que ce travail n'est pas livré, un anneau peut rester neutre sur un compte rendu
  anormal. Le compte rendu lui-même, et son ⚠ quand il est reconnu, restent la référence.
- **Hors ligne**, l'anneau se dessine sur les données gardées sur l'appareil ; le détail ne montre pas l'historique
  des acquittements.
- **Le tableau de bord compte les jours à l'heure de Paris**, la ligne de la liste à l'heure du poste. Les deux disent
  la même chose en métropole ; sur un poste réglé sur un autre fuseau (outre-mer), un message peut passer « en retard »
  quelques heures plus tôt ou plus tard d'un côté que de l'autre (task-499).
- **« Bio à acquitter » compte des comptes rendus**, et la liste qu'elle ouvre montre des messages : un message qui porte
  deux comptes rendus en retard compte pour deux sur la tuile et s'affiche sur une ligne. Les deux définitions de la
  biologie à acquitter seront rapprochées dans une évolution dédiée.

### Hypothèses

- La variante D a été retenue par le product owner sans l'épreuve auprès de trois à cinq médecins que recommandait la
  revue de design. Le risque principal relevé est qu'un rond portant des initiales se lise comme l'expéditeur ; le
  texte au survol et la légende des anneaux (task-498) le couvrent.

---

## 8. Critères d'acceptation de l'EPIC

- [ ] Toutes les features du §4 sont livrées et validées par l'humain.
- [x] Le praticien voit d'un regard où en est chaque message à traiter, à qui il est confié et s'il porte une anomalie
      de biologie (vérifié automatiquement sur l'application mobile et sur l'application web, task-497).
- [x] Le praticien voit depuis combien de temps chaque boucle est ouverte, et lesquelles sont en retard (task-498 :
      livrée, vérifiée automatiquement sur les deux applications et validée).
- [ ] Le tableau de bord dit ce qui est en retard et ce que personne n'a pris, et y mène d'un geste (task-499 :
      livrée et validée ; task-503 : livrée, vérifiée automatiquement sur les deux applications, en attente de
      validation).

---

## 9. Hors périmètre

- **Les messages envoyés** : leur acheminement et l'attente d'une réponse n'ouvrent pas de boucle dans cet EPIC.
- **Une étape « patient vu »** : elle demanderait une donnée clinique nouvelle à saisir et à tracer. Les étapes de la
  biologie suivent l'acquittement existant.
- **Des règles propres à chaque personne** pour décider qu'un message n'attend rien : la règle de la boîte (« Pour
  info », accusés, rapports, messages antérieurs au suivi) s'applique à tous.
- **Une tuile unique « Boucles ouvertes »** au tableau de bord : elle doublerait « À traiter », « Pour moi » et « Bio à
  acquitter ». Les tuiles existantes s'enrichissent (task-499). La tuile « Non affectées », d'abord ajoutée, est
  remplacée par la ligne « dont N en retard que personne n'a pris » (task-503).
- **Une vue d'équipe « qui a quoi »**, par personne : à décider plus tard, quand l'usage réel des attributions sera
  mesuré.
- **Les codes visuels écartés par la revue de design** : pointe et sens de rotation, balle, cernes d'ancienneté.
- **L'application Blazor** : les fonctions de suivi du travail n'y existent pas.

---

## Annexe — Sources documentaires

- [Spécification fonctionnelle de l'anneau de traitement](../specs/anneau-de-traitement/specification.md) : règles,
  machines à états, ancienneté, gravité, droits, cas particuliers, décisions du 2026-11-27.
- [Maquettes](../specs/anneau-de-traitement/maquettes.html) : quatre variantes sur les mêmes données ; la variante D est
  la référence visuelle.
- [Revue de design](../specs/anneau-de-traitement/revue-design.md) : revue contradictoire des variantes et origine de la
  variante D.
- EPIC E024 *Messagerie premium : traiter, déléguer, boucler* : les états que l'anneau représente (traité, « À traiter
  par », acquittement, date de début du suivi).

---

## État de couverture (2026-12-01)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| L'anneau dans la liste et le détail | ✅ Livrée et mergée | 100 % sur l'application web et l'application mobile | task-497, task-501 |
| Une ligne de liste allégée | ✅ Livrée et mergée | 100 % sur l'application web et l'application mobile | task-500 |
| Ancienneté et légende des anneaux | ✅ Livrée et mergée | 100 % sur l'application web et l'application mobile | task-498 |
| Tableau de bord : boucles en retard | ✅ Livrée et mergée | 100 % sur l'application web et l'application mobile (tuile « Pour moi » sur le mobile seulement) | task-499 |
| Tableau de bord : le retard que personne n'a pris | 🟡 Livrée, en attente de validation | 100 % sur l'application web et l'application mobile | task-503 |

**Couverture EPIC consolidée : 5 features livrées sur 5**, dont 4 mergées et 1 en attente de la validation humaine.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- **v0.1 — L'anneau dans la liste et le détail.** Chaque message à traiter porte, à la place de l'initiale de
  l'expéditeur, un anneau qui dit son étape : trois segments pour un courrier (reçu, lu, traité), quatre pour un compte
  rendu de biologie à acquitter (reçu, pris connaissance, suite donnée, résolu). Une coche ferme la boucle ; un cercle
  en pointillé signale un message qui n'attend rien. Les initiales de la personne à qui le message est confié sont au
  centre de l'anneau, sur fond plein pour soi ; « Non affecté », « Attente patient » et « Attente confrère » s'écrivent
  à droite. L'anneau est ambre pour une anomalie, rouge pour une valeur critique, et un ⚠ atténué reste sur une boucle
  fermée. Le détail montre l'anneau, les étapes datées et signées, et les boutons d'acquittement rangés par étape juste
  en dessous : dans la section « Traitement » du panneau latéral sur l'application web (décision du 2026-11-27, pour
  ne pas alourdir la lecture), en tête du message sur l'application mobile. Chacun peut revenir à l'icône classique.
  Sur l'application web et sur l'application mobile (task-497).
- **v0.2 — Une ligne de liste allégée.** L'anneau rassemble l'état du message : le nombre de messages d'une
  conversation en pastille grise, la réponse envoyée en icône à son bord. La ligne ne dit plus « Non affecté », ni
  « N messages », ni l'identifiant (passé au survol), montre deux valeurs de biologie au plus puis « +N », une seule date,
  et perd les mentions redondantes (« MESSAGE », « Envoyé » dans Envoyés, puce « Biologie » et code « (H) » sur le
  mobile). Sur l'application web et sur l'application mobile (task-500).
- **v0.3 — Ancienneté et légende des anneaux.** Une boucle ouverte dit depuis combien de temps elle l'est : « J+N » dès
  le premier seuil (« H+N » pour une valeur critique), en fond plein avec « en retard » au dernier, et « Ouvert depuis N
  jours » dans le détail. Les seuils, trois par catégorie, appartiennent à la boîte et se règlent dans les Paramètres.
  Chacun choisit les signes qu'il veut voir et peut renforcer le contraste ; une légende dessine chaque état avec
  l'anneau réel et cite les seuils en vigueur. Sur l'application web et sur l'application mobile (task-498).
- **v0.4 — « Traité » ferme la ligne, quelle que soit la copie.** Un message présent en Boîte de réception et dans
  Envoyés n'a qu'un état : traité, remis à traiter ou lu sur l'une de ses copies, il l'est sur toutes. La ligne suit
  le geste sans rechargement, chez chacun. Sur une conversation, « Vue email » ouvre le message de la ligne, et non la
  dernière bulle du fil. Correctif d'un défaut vu en recette sur l'application web, porté aussi sur l'application
  mobile (task-501).
- **v0.5 — Le tableau de bord dit ce qui traîne et ce que personne n'a pris.** Les tuiles « À traiter », « Pour moi »
  (mobile) et « Bio à acquitter » disent combien de boucles sont en retard ; une tuile « Non affectées » compte, dans une
  boîte partagée, les messages que personne n'a pris. Un geste ouvre la liste correspondante, réduite aux boucles en
  retard ou non affectées, avec un filtre visible que l'on retire d'un geste ; la légende des anneaux s'ouvre depuis la
  tuile « À traiter ». Les nombres suivent en direct les gestes de toute la boîte. Sur l'application web et sur
  l'application mobile (task-499).
- **v0.6 — Le tableau de bord ne signale que l'exception.** La tuile « Non affectées » disparaît : elle comptait un
  état normal, puisque tout message arrive sans personne attribuée. À sa place, la tuile « À traiter » porte « dont N
  en retard que personne n'a pris », seulement dans une équipe qui se répartit les messages, et seulement quand il y
  en a. Un geste ouvre ces seuls messages. La tuile de biologie à acquitter n'écrit plus deux fois le nombre de
  valeurs critiques. Sur l'application web et sur l'application mobile (task-503).

### Conformité réglementaire

- **v0.1 — Aucun acte nouveau, chaque étape reste imputée.** Lire, traiter, attribuer et acquitter restent tracés
  comme avant, au nom de la personne réelle, délégataire compris ; afficher un anneau n'est pas un acte. En boîte
  partagée, un acquittement posé par un délégataire apparaît chez le titulaire avec le délégataire pour auteur
  (task-497).
- **v0.3 — Le réglage des seuils est tracé.** Changer les seuils de la boîte est un acte imputé à son auteur réel,
  délégataire compris, avec les anciennes et les nouvelles valeurs ; les choix d'affichage de chacun ne sont pas tracés
  (task-498).
- **v0.4 — Un geste, une trace.** Mettre à jour les autres copies d'un message n'écrit aucun acte de plus : le geste
  reste tracé une fois, au nom de la personne réelle, délégataire compris (task-501).
- **v0.5 — Lire des compteurs n'est pas un acte.** Les tuiles ne montrent que des nombres ; ouvrir un message depuis
  une liste filtrée est tracé comme avant, au nom de la personne réelle. Quand un délégataire traite un message en
  retard, les compteurs du titulaire baissent et la trace porte le délégataire (task-499).
- **v0.6 — Toujours aucun acte nouveau.** Le signal se déduit des attributions déjà tracées. Quand un délégataire se
  confie un message, la trace porte son nom, et le titulaire voit apparaître le signal (task-503).

### Sécurité

- **v0.1 — Rien du patient dans les signes de l'anneau.** Le texte en clair de l'anneau et les mises à jour en direct
  envoyées aux autres personnes de la boîte ne portent ni nom de patient, ni INS, ni valeur de biologie (task-497).
- **v0.3 — Les seuils ne s'ouvrent qu'aux personnes autorisées.** Lire ou changer les seuils exige l'accès ouvert par
  l'opérateur pour cette boîte ; la trace du changement ne porte que des nombres (task-498).
- **v0.4 — Aucun dossier dans le journal.** La mise à jour en direct d'une copie classée dans un dossier au nom d'un
  patient n'écrit pas ce nom dans les journaux du serveur (task-501).
- **v0.5 — Des nombres, et seulement pour qui a l'accès.** Les compteurs ne portent aucune donnée de santé, et ne sont
  rendus qu'aux personnes dont l'accès à la boîte est ouvert par l'opérateur (task-499).
- **v0.6 — Rien de plus n'est exposé.** Le signal est un nombre, rendu aux mêmes personnes que les autres compteurs
  (task-503).

### Technique / observabilité (sans impact utilisateur direct)

- **v0.1 — Une liste aussi rapide qu'avant.** L'étape d'acquittement de chaque message est calculée dans la lecture
  existante de la page de liste, sans requête de plus vers la base ; aucun état d'anneau n'est stocké. Un acquittement
  intermédiaire prévient désormais en direct les autres personnes connectées. Quatre parcours automatiques vérifient
  l'anneau du courrier, celui de la biologie, l'affectation en boîte partagée et le choix de l'icône classique, sur les
  deux applications (task-497).
- **v0.3 — Une ancienneté calculée à l'affichage.** Aucun compteur n'est stocké ni recalculé en tâche de fond :
  l'ancienneté se calcule sur le poste à partir de la date de référence et des seuils lus avec les réglages. Deux
  parcours automatiques vérifient le compteur, le retard, les seuils et la légende sur les deux applications ; ils ont
  attrapé, avant la mise en revue, un compteur faux d'un jour peu après minuit, aussitôt corrigé (task-498).
- **v0.4 — Un parcours de plus pour un trou du filet.** Les parcours automatiques ne déposaient que des messages à une
  seule copie. Un nouveau parcours dépose une réponse en deux copies et vérifie « Vue email » puis « Traité » sur les
  deux applications. Il était rouge sur le défaut et il est vert sur le correctif. Retrouver les copies d'un message
  coûte une lecture légère par geste (task-501).
- **v0.5 — Des compteurs mesurés avant d'être servis.** Les compteurs du tableau de bord ont leur propre lecture, sans
  alourdir la liste des messages ; mesurés sur une boîte de 12 000 messages, ils se lisent en un cinquième de seconde,
  et la liste des dossiers est devenue plus rapide au passage. La règle « en retard » du serveur et celle des postes
  jouent un même jeu de cas, versionné dans la spécification. Un nouveau parcours automatique vérifie, en boîte
  partagée, « dont N en retard », « Non affectées » et la liste filtrée sur les deux applications (task-499).
- **v0.6 — Un tableau de bord aussi rapide.** Savoir si une équipe se répartit les messages coûte moins d'un
  millième de seconde, mesuré sur une boîte de 12 000 messages. Le parcours automatique du tableau de bord vérifie
  désormais le nouveau signal et la liste qu'il ouvre, sur les deux applications (task-503).

---

*Document vivant, reconstruit par la forge à chaque fin de cycle d'une task de l'EPIC.*
