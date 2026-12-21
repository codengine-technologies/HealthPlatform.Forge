# E029 — Vue messagerie de weda2 : charte, clavier et vocabulaire

> **Statut** : 🟡 En cours
> **Modèle** : task-driven
> **Version** : 0.1
> **Audience** : médecins, équipes du cabinet, responsables produit et direction
> **Dernière mise à jour** : 2026-12-21
> **Vue ingénierie** : [Historique détaillé](E029-Changelogs.md)

---

<!-- toc:start — section générée par /tech-writer -->

## Sommaire

- [1. Vision](#1-vision)
- [2. Objectifs métier](#2-objectifs-métier)
- [3. Acteurs concernés](#3-acteurs-concernés)
- [4. Fonctionnalités de la messagerie](#4-fonctionnalités-de-la-messagerie)
- [5. Parcours du praticien](#5-parcours-du-praticien)
  - [5.1 Vérifier ou changer de boîte](#51-vérifier-ou-changer-de-boîte)
  - [5.2 Parcourir la liste au clavier](#52-parcourir-la-liste-au-clavier)
  - [5.3 Retrouver le message ouvert](#53-retrouver-le-message-ouvert)
  - [5.4 Lire les résultats de biologie](#54-lire-les-résultats-de-biologie)
  - [5.5 Lire le tableau de bord](#55-lire-le-tableau-de-bord)
  - [5.6 Rédiger et suivre une conversation](#56-rédiger-et-suivre-une-conversation)
  - [5.7 Lire les signalements dans un message](#57-lire-les-signalements-dans-un-message)
  - [5.8 Retrouver un contact et vérifier son adresse](#58-retrouver-un-contact-et-vérifier-son-adresse)
  - [5.9 Vérifier un acte dans le journal d’audit](#59-vérifier-un-acte-dans-le-journal-daudit)
  - [5.10 Vérifier le quota de la boîte et la sélection dans les listes](#510-vérifier-le-quota-de-la-boîte-et-la-sélection-dans-les-listes)
  - [5.11 Lire les dossiers et les résultats de recherche](#511-lire-les-dossiers-et-les-résultats-de-recherche)
  - [5.12 Classer un message dans un nouveau dossier](#512-classer-un-message-dans-un-nouveau-dossier)
  - [5.13 Agir sur un message ouvert au clavier](#513-agir-sur-un-message-ouvert-au-clavier)
- [6. Règles métier transverses](#6-règles-métier-transverses)
- [7. Contraintes et hypothèses](#7-contraintes-et-hypothèses)
- [8. Critères d’acceptation](#8-critères-dacceptation)
- [9. Hors périmètre](#9-hors-périmètre)
- [État de couverture (2026-12-21)](#état-de-couverture-2026-12-21)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Le médecin retrouve dans la messagerie les repères visuels et les mots qu'il connaît dans Weda. Il peut trier et ouvrir ses messages au clavier, tout en gardant la boîte active en vue et davantage de place pour lire.

---

## 2. Objectifs métier

*À compléter.*

---

## 3. Acteurs concernés

*À compléter.*

---

## 4. Fonctionnalités de la messagerie

| Fonctionnalité | Ce que le praticien peut faire | Tâche | Statut |
|---|---|---|---|
| Boîte active | Vérifier l’adresse au-dessus des dossiers et changer de boîte depuis cette même ligne. | task-552 | ✅ Validée |
| Repères visuels de Weda | Repérer le message ouvert et le filtre actif, lire les compteurs des dossiers et les initiales sur fond coloré. | task-549 | ✅ Validée |
| Liste au clavier | Parcourir les messages avec les flèches, ouvrir un message avec Entrée et cocher des lignes avec Espace en mode sélection. | task-546 | ✅ Validée |
| Rédaction et conversation | Reconnaître les commandes de rédaction, de conversation et de l’assistant aux couleurs de Weda. | task-550 | ✅ Validée |
| Lecture des messages | Lire les pièces jointes et distinguer une anomalie d’une valeur critique dans l’anneau et le message. | task-551 | ✅ Validée |
| Fiche patient et biologie | Distinguer les résultats normaux, anormaux et critiques dans la grille et sur les jauges. | task-557 | ✅ Validée |
| Tableau de bord | Repérer les messages non lus et distinguer les anomalies des résultats critiques. | task-558 | ✅ Validée |
| Journal des actes | Retrouver un acte, son auteur et son résultat dans le journal. | task-559 | ✅ Validée |
| Carnet de contacts | Repérer le contact sélectionné et les fiches sans adresse MSSanté. | task-560 | ✅ Validée |
| Réglages et boîtes | Lire le quota de la boîte et reconnaître la signature ou le modèle sélectionné. | task-561 | ✅ Validée |
| Espacement de la liste | Lire les dossiers, les résultats de recherche et les messages avec les espacements de Weda. | task-562 | ✅ Validée |
| Espacement en rédaction | Repérer l’option « Accusé de lecture » même quand la fenêtre de rédaction est étroite. | task-563 | ✅ Validée |
| Espacement en lecture | Lire le détail et la biologie d’un message avec les interlignes de Weda. | task-564 | ✅ Validée |
| Espacement de la fiche patient | Parcourir les documents et résultats avec les espacements de Weda. | task-565 | ✅ Validée |
| Espacement des indicateurs | Retrouver les espacements de Weda dans le tableau de bord et le journal. | task-566 | ✅ Validée |
| Espacement des formulaires | Repérer les choix du type de contact et distinguer les sections des réglages. | task-567 | ✅ Validée |
| Commandes de la liste | Sélectionner un message, le déplacer ou créer un dossier avec les commandes de Weda. | task-568 | ✅ Validée |
| Champs de recherche | Combiner des critères, relancer une recherche récente et sélectionner plusieurs résultats au clavier. | task-569 | ✅ Validée |
| Commandes de lecture | Répondre, classer le message et acquitter un résultat de biologie avec les boutons de Weda. | task-570 | ✅ Validée |
| Commandes de rédaction | Utiliser les contrôles de Weda pour rédiger, dialoguer et interroger l’assistant. | task-571 | ✅ Validée |
| Commandes de la fiche patient | Filtrer les résultats de biologie et ouvrir le dossier depuis le tableau de bord avec les commandes de Weda. | task-572 | ✅ Validée |
| Commandes de gestion | Filtrer le journal, choisir une adresse et modifier les réglages, les signatures et les modèles au clavier. | task-573 | À valider |

Le [bilan d’avancement](#état-de-couverture-2026-12-21) figure en fin de document.

---

## 5. Parcours du praticien

```mermaid
flowchart TD
    A["Lire l’adresse au-dessus des dossiers"] --> B{"Est-ce la bonne boîte ?"}
    B -->|Oui| D["Choisir un dossier"]
    B -->|Non| C["Ouvrir le menu et choisir une autre boîte"]
    C --> A
    B -->|Oui| K["Rédiger un nouveau message"]
    K --> L["Vérifier les destinataires puis envoyer"]
    B -->|Oui| U["Ouvrir la recherche"]
    U --> V["Vérifier les critères cochés et lancer la recherche"]
    V --> E
    D --> E["Repérer le message dans la liste"]
    E --> T["Déplacer le message dans un autre dossier"]
    E --> F["Ouvrir le message pour le lire"]
    F --> M["Consulter les résultats de biologie du message"]
    B -->|Oui| R["Ouvrir les réglages"]
    R --> S["Lire le quota de la boîte ouverte"]
    B -->|Oui| J["Consulter les compteurs du tableau de bord"]
    B -->|Oui| P["Filtrer le journal d’audit"]
    P --> Q["Vérifier l’auteur et le résultat de l’acte"]
    A --> N["Rechercher un contact"]
    N --> O["Vérifier son adresse MSSanté"]
    A --> H["Rechercher un patient"]
    H --> I["Ouvrir sa fiche et consulter ses résultats"]
    I --> W["Choisir la période à comparer"]
    J --> X["Afficher les messages d’un patient"]
    E --> G["Sélectionner plusieurs messages pour les trier"]
```

### 5.1 Vérifier ou changer de boîte

1. Sous « Nouveau message » et les compteurs, lisez l’adresse à gauche des boutons d’actualisation et de création de dossier. Si elle se termine par « … », survolez-la pour la lire en entier.
2. Pour changer de boîte, cliquez sur l’adresse ou rejoignez-la avec Tab et appuyez sur Entrée. Échap referme le menu sans changer de boîte.
3. Choisissez une adresse dans « Mes messageries » ou « Délégations ». Si la fenêtre est basse, faites défiler le menu pour atteindre les dernières commandes.
4. Attendez la disparition de « Changement de messagerie… ». Vérifiez la nouvelle adresse et les dossiers affichés avant de poursuivre.

### 5.2 Parcourir la liste au clavier

Appuyez sur Tab pour rejoindre le message ouvert ou, à défaut, le premier message affiché. Un contour indique la ligne active et ses commandes apparaissent.

- Les flèches haut et bas changent de ligne. Début et Fin rejoignent les extrémités de la page. Pour passer à la page suivante, utilisez la pagination.
- Entrée ouvre le message. Avec le volet de lecture, la ligne reste active. Sans volet, « Retour » ramène à cette ligne.
- En mode sélection, Espace coche ou décoche la ligne et met le compteur à jour. Hors de ce mode, Espace ouvre le message.
- Appuyez sur Tab pour parcourir les commandes de cette seule ligne. Après la dernière commande, Tab quitte la liste. Pour atteindre un autre message, utilisez les flèches depuis la ligne.

### 5.3 Retrouver le message ouvert

1. Choisissez un dossier. Le fond gris suit le pointeur quand vous survolez la liste.
2. Ouvrez un message puis déplacez le pointeur sur une autre ligne. Le trait vert reste sur le message ouvert. Le bleu signale les messages non lus.
3. Appliquez un filtre. Son bouton prend le bleu de Weda. Les initiales sur fond coloré et les compteurs des dossiers restent lisibles.

### 5.4 Lire les résultats de biologie

1. Recherchez un patient et vérifiez son identité sur la fiche. Dans « Documents », dépliez le compte rendu pour lire les résultats ou choisissez « Voir le document » pour l’ouvrir dans une fenêtre. Lorsque la fiche contient des résultats, « Synthèse biologie » permet de les comparer par date.
2. Dans la grille et sur les jauges, le vert indique une valeur normale, l’ambre une anomalie et le rouge une valeur critique. Une valeur sans signalement peut aussi apparaître en couleur neutre.
3. Sur la petite courbe, un point ambre signale un écart. Lisez la cellule correspondante pour connaître sa gravité. Survolez la valeur pour consulter les bornes de référence et, si elle est fournie, l’interprétation du laboratoire. La flèche indique l’évolution par rapport à la mesure précédente.
4. Dans « Synthèse biologie », choisissez trois, six ou douze mois, ou « Tout ». Au clavier, utilisez les flèches pour changer la période puis Tab pour passer à la commande suivante. Les colonnes de dates suivent votre choix.

### 5.5 Lire le tableau de bord

1. Repérez le compteur « Non lus » à son trait bleu. Les nombres sur fond bleu indiquent les messages non lus pour chaque étiquette.
2. Consultez les tuiles « À traiter » et « Bio en attente d’acquittement ». Cliquez sur le nombre de comptes rendus à acquitter pour ouvrir la liste correspondante.
3. Dans les cartes de patients, un trait ambre signale une anomalie et un trait rouge un résultat critique. Le trait reste visible lorsque vous survolez la carte.
4. Dans le menu « Actions » de la carte, choisissez « Filtrer mails sur ce patient » pour retrouver ses messages. « Voir le dossier patient » est indisponible si son identité nationale de santé n’est pas qualifiée.

### 5.6 Rédiger et suivre une conversation

1. Choisissez « Nouveau message ». Saisissez une adresse et validez-la avec Entrée, ou choisissez un destinataire dans les suggestions. Renseignez l’objet.
2. Rédigez le message. Dans la barre de mise en forme, les boutons indiquent les styles actifs. Pour joindre un fichier, choisissez « Joindre ». Les commandes « Modèle » et « Signature » sont indisponibles si vous n’avez rien enregistré.
3. Pour demander un accusé de lecture, activez « Accusé de lecture ». Si la barre manque de place, cette option passe à la ligne sous les commandes de rédaction.
4. Vérifiez les destinataires puis choisissez « Envoyer ». Sans carte, le bouton orange « Mettre de côté — à confirmer avec votre carte » vous indique que le message attendra votre confirmation avant de partir.
5. Dans une conversation, vos messages apparaissent à droite sur fond bleu et les réponses à gauche sur fond clair. Pour relire un passage masqué, utilisez « Afficher le texte cité et la signature ».
6. Dans l’assistant, retrouvez votre question sur fond bleu et la réponse sur fond clair. Si l’assistant propose une action, choisissez « Confirmer » ou « Annuler ».

### 5.7 Lire les signalements dans un message

1. Dans la liste, un anneau brun foncé signale une anomalie et un anneau rouge une valeur critique. Les pointillés indiquent les étapes restantes. Retrouvez la légende dans les réglages.
2. Ouvrez le message. Dans le volet de biologie, les couleurs des valeurs permettent de distinguer les deux niveaux de gravité, y compris pour un résultat antérieur au début du suivi.
3. Dans le volet « Traitement », repérez les actions en face de chaque étape. Ouvrez la fenêtre d’acquittement.
4. Dans la fenêtre d’acquittement, vérifiez les valeurs signalées. Le titre peut mentionner une valeur critique même lorsqu’il s’agit d’une anomalie simple.

### 5.8 Retrouver un contact et vérifier son adresse

1. Dans le carnet, recherchez un contact par nom, adresse MSSanté ou spécialité. Ouvrez sa fiche. Un trait vert bordé de vert foncé reste visible à gauche de la ligne sélectionnée.
2. Le filtre « Sans adresse MSSanté » regroupe les fiches à compléter. Le repère « Annuaire » distingue les contacts issus de l’annuaire.
3. Pour trouver un confrère, choisissez « Rechercher dans l’Annuaire santé ». Cochez « Possède une adresse MSSanté » pour limiter les résultats aux professionnels qui en disposent.
4. Pour ajouter une fiche, cliquez sur « Nouveau contact ». Les choix du type de contact restent groupés à côté du titre et passent sur plusieurs lignes si la fenêtre est étroite.
5. Si un contact possède plusieurs adresses, cochez celle que vous utilisez le plus souvent. Choisissez « Aucune — proposer toutes les adresses » pour décider à chaque envoi.

### 5.9 Vérifier un acte dans le journal d’audit

1. Ouvrez le journal d’audit. Choisissez une période et une action, puis cliquez sur « Rechercher ». Pour limiter la liste aux échecs, activez « Erreurs ». Au clavier, placez-vous sur « Statut », tapez E puis appuyez sur Tab. Le choix « Erreur » reste sélectionné. Lancez la recherche.
2. Lisez la colonne « Qui » pour identifier la personne à l’origine de l’acte ou repérer la mention « Acte système ». Une coche verte signale une réussite et une croix rouge un échec.
3. Sélectionnez une ligne pour consulter la chronologie. Un trait vert à gauche marque la ligne ouverte, même lorsque vous déplacez le pointeur.

### 5.10 Vérifier le quota de la boîte et la sélection dans les listes

1. Dans les réglages, consultez « Quota de la boîte ». Le pourcentage indique la part de stockage utilisée. La jauge passe du bleu au brun à l’approche de la limite, puis au rouge au seuil critique. Si la mention « Quota non disponible » apparaît, la messagerie ne peut pas afficher la mesure.
2. Consultez la légende des anneaux. Le compteur sur fond sombre indique que le dernier seuil de retard est atteint, comme dans la liste des messages.
3. Dans les signatures ou les modèles, sélectionnez une fiche. Son nom apparaît en blanc sur fond bleu foncé. Pour un modèle, vous retrouvez aussi son objet sur la fiche.

### 5.11 Lire les dossiers et les résultats de recherche

1. Choisissez un dossier. Les lignes de la liste sont légèrement plus hautes et les icônes de navigation plus espacées.
2. Ouvrez la recherche. Choisissez un patient dans les suggestions et activez « Non lus ». Une coche indique que le filtre est actif. Pour le retirer, appuyez de nouveau sur le bouton.
3. Choisissez un type de document puis « Lancer la recherche ». Pour reprendre une recherche précédente, sélectionnez son intitulé dans « Recherches récentes ».
4. Dans les résultats, utilisez Tab pour atteindre « Tout sélectionner ». Appuyez sur Espace pour sélectionner les messages affichés. Si d’autres résultats sont disponibles, vérifiez le nombre proposé avant d’étendre la sélection.
5. Si le décompte échoue, seuls les messages affichés sont sélectionnés. Vérifiez la sélection avant de confirmer une action groupée.

### 5.12 Classer un message dans un nouveau dossier

1. Au-dessus des dossiers, choisissez « Nouveau dossier ». Saisissez son nom et validez avec « Créer le dossier ».
2. Dans la liste, activez « Mode sélection » et cochez le message. Cliquez sur « Déplacer » et choisissez le dossier que vous venez de créer.
3. Ouvrez ce dossier pour retrouver le message. Au clavier, le contour de la commande indique où vous vous trouvez.

### 5.13 Agir sur un message ouvert au clavier

1. Attendez la fin du chargement du message pour utiliser « Répondre », « Répondre à tous » ou « Transférer ».
2. Pour imprimer ou déplacer le message, rejoignez « Plus d’actions » avec Tab. Ouvrez le menu avec Entrée ou Espace. Tab parcourt les commandes et Maj+Tab revient en arrière. Échap referme le menu et vous ramène à « Plus d’actions ».
3. Dans le volet « Traitement », choisissez l’action sous le compte rendu concerné. Dans la fenêtre de confirmation, ajoutez une note si nécessaire, puis confirmez ou annulez.

---

## 6. Règles métier transverses

L’adresse au-dessus des dossiers indique la boîte dans laquelle le médecin agit. Le bandeau de Weda conserve l’identité de la personne connectée, y compris lorsqu’elle travaille par délégation.

Chaque étiquette garde la couleur que vous lui avez attribuée. La couleur du texte s’adapte au fond. Les documents médicaux conservent leur taille de texte.

Les droits d’accès restent identiques. Les actions au clavier et à la souris ont le même effet. Ces évolutions d’ergonomie ne répondent à aucune nouvelle exigence Ségur.

---

## 7. Contraintes et hypothèses

*À compléter.*

---

## 8. Critères d’acceptation

- [ ] Toutes les fonctionnalités sont réalisées et validées.
- [ ] Dans une colonne étroite, l’adresse complète reste consultable et les deux boutons de dossier restent accessibles.
- [ ] La ligne ouverte, le filtre actif et les compteurs restent lisibles avec les couleurs de Weda.
- [ ] Le médecin peut ouvrir un message et en sélectionner plusieurs sans utiliser la souris.
- [ ] Dans la liste et les résultats de recherche, les lignes, les pastilles et les commandes restent lisibles sans chevauchement ni nouvelle barre de défilement.

---

## 9. Hors périmètre

*À compléter.*

---

## État de couverture (2026-12-21)

| Fonctionnalité | Statut | Couverture | Tâche contributive |
|---|---|---|---|
| Boîte active | ✅ Validée | 100 % | task-552 |
| Repères visuels de Weda | ✅ Validée | 100 % | task-549 |
| Liste au clavier | ✅ Validée | 100 % | task-546 |
| Rédaction et conversation | ✅ Validée | 100 % | task-550 |
| Lecture des messages | ✅ Validée | 100 % | task-551 |
| Fiche patient et biologie | ✅ Validée | 100 % | task-557 |
| Tableau de bord | ✅ Validée | 100 % | task-558 |
| Journal des actes | ✅ Validée | 100 % | task-559 |
| Carnet de contacts | ✅ Validée | 100 % | task-560 |
| Réglages et boîtes | ✅ Validée | 100 % | task-561 |
| Espacement de la liste | ✅ Validée | 100 % | task-562 |
| Espacement en rédaction | ✅ Validée | 100 % | task-563 |
| Espacement en lecture | ✅ Validée | 100 % | task-564 |
| Espacement de la fiche patient | ✅ Validée | 100 % | task-565 |
| Espacement des indicateurs | ✅ Validée | 100 % | task-566 |
| Espacement des formulaires | ✅ Validée | 100 % | task-567 |
| Commandes de la liste | ✅ Validée | 100 % | task-568 |
| Champs de recherche | ✅ Validée | 100 % | task-569 |
| Commandes de lecture | ✅ Validée | 100 % | task-570 |
| Commandes de rédaction | ✅ Validée | 100 % | task-571 |
| Commandes de la fiche patient | ✅ Validée | 100 % | task-572 |
| Commandes de gestion | À valider | 100 % | task-573 |

**Couverture EPIC consolidée de 100 %**. Les 22 évolutions sont réalisées. 21 sont validées. Les commandes de gestion attendent la recette.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v0.1 — L’adresse de la boîte remplace le titre « Dossiers ». La liste et le volet de lecture gagnent une ligne en hauteur. Le médecin garde l’adresse sous les yeux lorsqu’il lit un message.
- v0.2 — Le médecin peut lire et trier ses messages au clavier. « Retour » le ramène à sa ligne et le compteur indique combien de messages il a cochés.
- v0.3 — La liste et les dossiers reprennent les couleurs de Weda. Les petits textes sont agrandis pour faciliter la lecture des compteurs et des indications de suivi.
- v0.4 — Dans la fiche patient, les résultats de biologie reprennent les couleurs de Weda. La grille et les jauges distinguent les anomalies des valeurs critiques.
- v0.5 — Le tableau de bord reprend le bleu des messages non lus et les repères ambre et rouge de la fiche patient.
- v0.6 — Les commandes de rédaction indisponibles se distinguent par leur contour. Les couleurs de Weda aident à différencier les interlocuteurs et à repérer une erreur.
- v0.7 — Dans la liste des messages, le brun foncé distingue une anomalie du rouge d’une valeur critique. Le médecin retrouve ces repères en ouvrant le message.
- v0.8 — Dans le carnet, la ligne sélectionnée reste repérable au survol. Les initiales et les indications d’adresse reprennent les couleurs de Weda.
- v0.9 — Dans le journal d’audit, le filtre « Erreurs » reste lisible au survol et un trait vert marque l’acte sélectionné.
- v0.10 — Les réglages reprennent les couleurs de la messagerie. La signature ou le modèle choisi se distingue du reste de la liste.
- v0.11 — Les lignes de la liste et des résultats de recherche sont un peu plus hautes. Les pastilles de recherche et les icônes de navigation ont plus de place.
- v0.12 — Les pastilles du tableau de bord sont un peu plus larges. Dans le journal d’audit, les lignes sont plus hautes et les boutons de chaque acte plus larges.
- v0.13 — À l’ouverture d’un message, les étiquettes et les pièces jointes restent dans l’en-tête. Le volet de suivi et la synthèse reprennent les espacements et les interlignes de Weda.
- v0.14 — Dans la fiche patient, les résultats de recherche et les lignes de la chronologie gagnent quelques pixels en hauteur. Les valeurs de biologie sont plus espacées dans le document déplié.
- v0.15 — Dans une fenêtre de rédaction étroite, « Corriger l’orthographe » et « Accusé de lecture » restent lisibles sur deux lignes. Les boutons de la fenêtre des doublons sont plus espacés.
- v0.16 — Dans le carnet, les lignes de navigation sont plus espacées. Dans les réglages, davantage d’espace sépare les sections.
- v0.17 — Pour classer un message, créer un dossier ou ajouter une étiquette, le médecin retrouve les boutons et les champs de Weda. Le contour du bouton indique quelle commande le clavier activera.
- v0.18 — Les filtres cochés se repèrent dans la recherche. Au clavier, la touche Espace permet de sélectionner les résultats affichés depuis « Tout sélectionner ».
- v0.19 — Dans le message et le volet de biologie, les boutons reprennent la présentation de Weda. Le menu « Plus d’actions » se ferme dès que vous le quittez au clavier.
- v0.20 — Sur la fiche patient, les flèches permettent de changer la période des résultats. Sur le tableau de bord, les libellés longs des commandes restent lisibles sur plusieurs lignes.
- v0.21 — Les commandes de rédaction, de conversation et de l’assistant reprennent la présentation de Weda. Sans carte, le bouton orange distingue la mise de côté de l’envoi immédiat.
- v0.22 — Dans le journal, une initiale suffit pour choisir un statut. Dans les contacts et les réglages, utilisez les flèches pour passer d’un choix à l’autre et Tab pour poursuivre. La signature ou le modèle sélectionné reste lisible sur fond foncé.

---

*Document vivant de la messagerie de weda2.*
