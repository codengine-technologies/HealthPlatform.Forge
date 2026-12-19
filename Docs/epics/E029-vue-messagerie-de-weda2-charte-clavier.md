# E029 — Vue messagerie de weda2 : charte, clavier et vocabulaire

> **Statut** : 🟡 En cours
> **Modèle** : task-driven
> **Version** : 0.1
> **Audience** : médecins, équipes du cabinet, responsables produit et direction
> **Dernière mise à jour** : 2026-12-19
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
- [6. Règles métier transverses](#6-règles-métier-transverses)
- [7. Contraintes et hypothèses](#7-contraintes-et-hypothèses)
- [8. Critères d’acceptation](#8-critères-dacceptation)
- [9. Hors périmètre](#9-hors-périmètre)
- [État de couverture (2026-12-19)](#état-de-couverture-2026-12-19)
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
| Repères visuels de Weda | Repérer le message ouvert et le filtre actif, lire les compteurs des dossiers et les initiales sur fond coloré. | task-549 | 🟢 Prête à valider |
| Liste au clavier | Parcourir les messages avec les flèches, ouvrir un message avec Entrée et cocher des lignes avec Espace en mode sélection. | task-546 | 🟢 Prête à valider |

Le [bilan d’avancement](#état-de-couverture-2026-12-19) figure en fin de document.

---

## 5. Parcours du praticien

```mermaid
flowchart TD
    A["Lire l’adresse au-dessus des dossiers"] --> B{"Est-ce la bonne boîte ?"}
    B -->|Oui| D["Choisir un dossier"]
    B -->|Non| C["Ouvrir le menu et choisir une autre boîte"]
    C --> A
    D --> E["Repérer le message dans la liste"]
    E --> F["Ouvrir le message pour le lire"]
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
2. Ouvrez un message puis déplacez le pointeur sur une autre ligne. Le repère bleu reste sur le message ouvert.
3. Appliquez un filtre. Son bouton prend le bleu de Weda. Les initiales sur fond coloré et les compteurs des dossiers restent lisibles.

---

## 6. Règles métier transverses

L’adresse au-dessus des dossiers indique la boîte dans laquelle le médecin agit. Le bandeau de Weda conserve l’identité de la personne connectée, y compris lorsqu’elle travaille par délégation.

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

---

## 9. Hors périmètre

*À compléter.*

---

## État de couverture (2026-12-19)

| Fonctionnalité | Statut | Couverture | Tâche contributive |
|---|---|---|---|
| Boîte active | ✅ Validée | 100 % | task-552 |
| Repères visuels de Weda | 🟢 Prête à valider | 100 % | task-549 |
| Liste au clavier | 🟢 Prête à valider | 100 % | task-546 |

**Couverture EPIC consolidée : 100 %** des trois fonctionnalités réalisées. Le changement de boîte est validé. Les repères visuels et la navigation au clavier restent à vérifier en recette.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v0.1 — L’adresse de la boîte remplace le titre « Dossiers ». La liste et le volet de lecture gagnent une ligne en hauteur. Le médecin garde l’adresse sous les yeux lorsqu’il lit un message.
- v0.2 — Le médecin peut lire et trier ses messages au clavier. « Retour » le ramène à sa ligne et le compteur indique combien de messages il a cochés.
- v0.3 — La liste et les dossiers reprennent les couleurs de Weda. Les petits textes sont agrandis pour faciliter la lecture des compteurs et des indications de suivi.

---

*Document vivant de la messagerie de weda2.*
