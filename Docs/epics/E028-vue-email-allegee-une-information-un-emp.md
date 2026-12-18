# E028 — Vue email allégée : une information, un emplacement

> **Statut** : 🟡 En cours — 2 features sur 3 prêtes à être validées (task-542, task-543), 1 à venir.
> **Modèle** : task-driven
> **Version** : 0.2
> **Auteur** : PO forge (task-542)
> **Audience** : PO, médecins, secrétaires médicales, direction, conformité
> **Dernière mise à jour** : 2026-12-18
> **Vue ingénierie** : [E028-Changelogs.md](E028-Changelogs.md)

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
- [État de couverture (2026-12-18)](#état-de-couverture-2026-12-18)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Un message ouvert doit laisser le médecin lire d'abord l'**information médicale**. Aujourd'hui, la même information
s'écrit à plusieurs endroits : l'état de traitement d'un message se lit à cinq endroits du détail, et le nombre
d'anomalies d'un compte rendu de biologie à trois.

Le principe posé par le product owner est simple : **une information ne s'affiche qu'une fois**, en respectant les
codes d'une messagerie. Ce qui se lit reste toujours visible ; ce qui se fait se présente quand un geste est attendu.

**Rien n'est perdu** : aucune fonctionnalité ne disparaît et aucune règle de traitement ne change. Seuls changent
l'emplacement des éléments et le nombre de fois où ils sont écrits.

*Source : demande du product owner du 2026-12-17, et analyse de la vue email du même jour.*

---

## 2. Objectifs métier

- Le médecin voit d'abord **qui écrit, pour quel patient, quel document**, puis le contenu médical.
- Chaque information (état de traitement, nombre d'anomalies, patient) se trouve **à un seul endroit** à l'écran.
- Les gestes à faire (traiter, acquitter, attribuer, rattacher) se présentent **quand ils sont attendus**, sans
  encombrer la lecture le reste du temps.
- La charge visuelle baisse **sans rien retirer** : chaque élément retiré reste lisible à l'endroit qui le dit déjà.

---

## 3. Acteurs concernés

- **Le médecin**, qui lit ses messages et ses comptes rendus sur le poste de travail ou sur son téléphone.
- **La secrétaire médicale et les membres d'une boîte partagée**, qui attribuent et traitent les messages.

---

## 4. Features de l'EPIC

| Fonctionnalité | Ce que le praticien peut faire | Tasks | Statut |
|---|---|---|---|
| Vue email du poste allégée | Lire un message ouvert dans une colonne de lecture toujours visible, et trouver les gestes attendus dans un panneau qui s'ouvre seul quand il le faut | task-542 | 🟢 Prête à valider |
| Biologie : anomalies comptées une fois | Lire le nombre d'anomalies d'un compte rendu dans le seul bouton « Hors norme · N », et aller droit aux valeurs surlignées | task-543 | 🟢 Prête à valider |
| Vue email mobile allégée | Voir d'abord l'objet, l'expéditeur et le patient sur son téléphone, puis le contenu, avec l'état de traitement à un seul endroit | task-544 | ⚪ À venir |

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans la
> section *État de couverture*.

### Vue email du poste allégée

Sur le poste de travail, un message ouvert se lit en deux zones :

1. **La colonne de lecture**, toujours visible, dit qui écrit, pour quel patient, quel document, avec quelles pièces
   jointes : l'objet et ses étiquettes, puis le patient (« N patients » quand le document en concerne plusieurs),
   l'expéditeur et les destinataires (repliés derrière « moi et N autres »), la date du document quand elle diffère du
   jour de réception, puis les pièces jointes. Une étiquette s'ajoute par « + » et se retire d'un clic, dans l'en-tête.
2. **Le panneau** porte ce qui se fait, en cartes : **Traitement**, **Patient**, **Doublon**. Il s'ouvre seul quand un
   geste est attendu (un compte rendu à acquitter, un courrier à traiter, un patient à rattacher, un doublon à
   trancher), et reste réduit sinon. Fermé à la main sur un message, il reste fermé sur ce message. Sur un écran
   étroit, il part en rail, dont l'icône signale le geste attendu.

La carte **Traitement** dit l'état du message à un seul endroit : chaque étape (Reçu, Pris connaissance, Résolu, Traité)
porte son geste sur sa ligne, puis l'auteur et la date une fois faite. « À traiter par » et l'attribution y sont ;
« Marquer traité » n'apparaît qu'une fois les comptes rendus acquittés, et « Remettre à traiter » le défait. Un message
traité par une réponse le dit en une ligne, avec « Voir la réponse ».

« Imprimer » et « Synthèse IA » passent dans « Plus d'actions » ; la synthèse ne répète plus l'objet, le patient ni
l'expéditeur, et « Revenir au message » ramène au corps.

**Rien n'est perdu** : acquitter, attribuer, rattacher, trancher un doublon, accepter une demande de suppression,
ouvrir la version précédente fonctionnent comme avant. Seuls changent leur emplacement et le nombre de fois où
l'information est écrite : l'état de traitement passe de cinq endroits à un, et l'en-tête de huit commandes à trois.

Après la recette du 2026-12-18 : la rangée des pièces jointes reste dans l'en-tête, sans titre (le nombre de fichiers
est dit aux lecteurs d'écran) ; la liste de choix d'une étiquette s'ouvre par-dessus le message sans le décaler ;
« À traiter par » tient dans la carte « Traitement », le nom entier en infobulle ; dans la colonne des dossiers, les
compteurs des dossiers, sous-dossiers et étiquettes s'alignent sur une même colonne à droite.

### Biologie : anomalies comptées une fois

Sur l'onglet Biologie d'un message, le nombre de valeurs hors norme n'est plus écrit qu'une fois :

1. La barre de la vue Biologie porte un seul bouton, **« Hors norme · N »**. Il dit combien de valeurs sont hors
   norme et, d'un clic, n'affiche qu'elles ; un second clic rend toutes les valeurs. Sans anomalie, il s'écrit
   « Hors norme ».
2. Le total « N analyses » quitte la barre : chaque section donne déjà son nombre d'analyses.
3. Une section **dépliée** n'écrit plus son nombre d'anomalies, puisque ses lignes hors norme sont surlignées. Une
   section **pliée** le garde : c'est alors le seul repère.
4. L'onglet Biologie n'écrit « N anomalies » que lorsqu'un **autre onglet** est affiché, pour signaler les anomalies
   sans quitter le document en cours.

Le filtre, « Tout déplier » / « Réduire », le pliage des sections, les valeurs et leur mise en évidence, la barre d'un
document PDF (nom du fichier, bascule, téléchargement) et la vue HPRIM ne changent pas. Une section pliée reste
désormais pliée tant que le message reste ouvert.

---

## 5. Workflow entre Features

```mermaid
flowchart LR
    A["Vue email du poste allégée<br/>(task-542)"] --> C["Vue email mobile allégée<br/>(task-544)"]
    B["Biologie : anomalies comptées une fois<br/>(task-543)"] --> C
```

Le poste de travail et la biologie sont livrés d'abord ; l'application mobile reprend ensuite les mêmes règles, pour
que le médecin retrouve chaque information au même endroit sur ses deux écrans.

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| Rien n'est perdu | Tout élément déplacé garde son texte, ses conditions d'affichage et son comportement ; un élément retiré n'est qu'un doublon, lisible à l'emplacement qui le dit déjà | 🟡 Appliquée écran par écran (task-542) |
| Aucune règle de traitement ne change | « Traité » reste refusé tant qu'un compte rendu signalé n'est pas acquitté ; l'acquittement, l'attribution et le rattachement fonctionnent comme avant | 🟡 Appliquée écran par écran (task-542) |
| Une information, un emplacement | Le nombre d'anomalies, l'état de traitement et l'identité du patient ne s'écrivent qu'une fois à l'écran | 🟡 Poste de travail prêt, mobile à venir (task-542) |

---

## 7. Contraintes et hypothèses

- Le cadre est fixé par le product owner le 2026-12-17 : « On ne doit rien perdre comme fonctionnalité, ce n'est que
  de l'optimisation de l'affichage pour réduire la charge visuelle et permettre au médecin de se concentrer sur
  l'information médicale. »
- Trois livraisons, une validation par écran : le poste de travail, la biologie, l'application mobile.
- Tant que l'application mobile n'a pas le bouton « Hors norme · N », le poste de travail l'a seul ; l'écart est
  connu et se résorbe avec la vue email mobile.

---

## 8. Critères d'acceptation de l'EPIC

- [ ] Toutes les features de l'EPIC sont livrées et validées par le product owner.
- [ ] Sur un message ouvert, chaque information n'est écrite qu'une fois, sur le poste comme sur le téléphone.
- [ ] Aucune fonctionnalité de la vue email n'a disparu.

---

## 9. Hors périmètre

- Le contenu médical, son ordre, ses seuils et sa mise en évidence.
- La liste des messages et l'étiquette d'urgence posée par l'IA.

---

## Annexe — Sources documentaires

- Analyse de la vue email du 2026-12-17 (« une information, une fois »), § 3.4 pour la biologie.
- Maquette « Vue email allégée », planche « Vue complète — email sélectionné », vue par le product owner.

---

## État de couverture (2026-12-18)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| Vue email du poste allégée | 🟢 Prête à valider | 100 % (en attente de validation) | task-542 |
| Biologie : anomalies comptées une fois | 🟢 Prête à valider | 100 % (en attente de validation) | task-543 |
| Vue email mobile allégée | ⚪ À venir | 0 % | task-544 |

**Couverture EPIC consolidée : 67 %** (2 features sur 3 prêtes à valider, aucune encore livrée).

---

## Synthèse fonctionnelle des changelogs

**Fonctionnalités métier**

- v0.2 — Poste de travail : un message ouvert se lit dans une colonne toujours visible, et les gestes attendus se
  font dans un panneau en cartes (Traitement, Patient, Doublon) qui s'ouvre seul ; l'état de traitement n'est plus
  écrit qu'à un endroit (task-542).
- v0.1 — Biologie : le nombre de valeurs hors norme n'est écrit qu'une fois, dans le bouton « Hors norme · N » ; une
  section pliée de l'onglet Biologie reste pliée (task-543).

---

*Document vivant maintenu par la forge (/tech-writer) à partir des task files de l'EPIC.*
