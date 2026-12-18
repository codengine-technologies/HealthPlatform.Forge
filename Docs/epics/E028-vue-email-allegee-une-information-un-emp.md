# E028 — Vue email allégée : une information, un emplacement

> **Statut** : 🟡 En cours — 1 feature sur 3 prête à être validée (task-543), 2 en cours ou à venir.
> **Modèle** : task-driven
> **Version** : 0.1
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
| Vue email du poste allégée | Lire un message ouvert dans une colonne de lecture toujours visible, et trouver les gestes attendus dans un panneau qui s'ouvre seul quand il le faut | task-542 | 🟡 En cours |
| Biologie : anomalies comptées une fois | Lire le nombre d'anomalies d'un compte rendu dans le seul bouton « Hors norme · N », et aller droit aux valeurs surlignées | task-543 | 🟢 Prête à valider |
| Vue email mobile allégée | Voir d'abord l'objet, l'expéditeur et le patient sur son téléphone, puis le contenu, avec l'état de traitement à un seul endroit | task-544 | ⚪ À venir |

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans la
> section *État de couverture*.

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
| Rien n'est perdu | Tout élément déplacé garde son texte, ses conditions d'affichage et son comportement ; un élément retiré n'est qu'un doublon, lisible à l'emplacement qui le dit déjà | 🟡 Appliquée écran par écran (task-543) |
| Aucune règle de traitement ne change | « Traité » reste refusé tant qu'un compte rendu signalé n'est pas acquitté ; l'acquittement, l'attribution et le rattachement fonctionnent comme avant | 🟡 Appliquée écran par écran (task-543) |
| Une information, un emplacement | Le nombre d'anomalies, l'état de traitement et l'identité du patient ne s'écrivent qu'une fois à l'écran | 🟡 Partiel (task-543) |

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
| Vue email du poste allégée | 🟡 En cours | 0 % livré | task-542 |
| Biologie : anomalies comptées une fois | 🟢 Prête à valider | 100 % (en attente de validation) | task-543 |
| Vue email mobile allégée | ⚪ À venir | 0 % | task-544 |

**Couverture EPIC consolidée : 33 %** (1 feature sur 3 prête à valider, aucune encore livrée).

---

## Synthèse fonctionnelle des changelogs

**Fonctionnalités métier**

- v0.1 — Biologie : le nombre de valeurs hors norme n'est écrit qu'une fois, dans le bouton « Hors norme · N » ; une
  section pliée de l'onglet Biologie reste pliée (task-543).

---

*Document vivant maintenu par la forge (/tech-writer) à partir des task files de l'EPIC.*
