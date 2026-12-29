# E030 — Aide en ligne

> **Statut** : 🟡 En cours
> **Modèle** : task-driven
> **Version** : 0.6
> **Audience** : médecins, équipes du cabinet, responsables produit et direction
> **Dernière mise à jour** : 2026-12-30
> **Vue ingénierie** : [Historique détaillé](E030-Changelogs.md)

---

<!-- toc:start — section générée par /tech-writer -->

## Sommaire

- [1. Vision](#1-vision)
- [2. Objectifs métier](#2-objectifs-métier)
- [3. Acteurs concernés](#3-acteurs-concernés)
- [4. Features de l'EPIC](#4-features-de-lepic)
- [5. Parcours du praticien](#5-parcours-du-praticien)
- [6. Règles métier transverses](#6-règles-métier-transverses)
- [7. Contraintes et hypothèses](#7-contraintes-et-hypothèses)
- [8. Critères d'acceptation](#8-critères-dacceptation)
- [9. Hors périmètre](#9-hors-périmètre)
- [État de couverture (2026-12-30)](#état-de-couverture-2026-12-30)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Le médecin pose une question sur l'application avec ses propres mots, sur le web ou sur le mobile, et lit une réponse courte et juste. Cette réponse vient d'une documentation exacte, de la même version que l'application qu'il utilise.

---

## 2. Objectifs métier

*À compléter.*

---

## 3. Acteurs concernés

*À compléter.*

---

## 4. Features de l'EPIC

| Fonctionnalité | Ce que le praticien peut faire | Tâche | Statut |
|---|---|---|---|
| Premières fiches | Rien de visible pour l'instant : les réponses sur l'acquittement d'un résultat et sur les paramètres sont écrites et livrées avec l'application. | task-630 | ✅ Livrée |
| Documentation tenue à jour | Se fier à l'aide : elle change en même temps que l'application. | task-631 | ✅ Livrée |
| Lire, trier, traiter | Rien de visible pour l'instant : les réponses sur la lecture, le tri, le suivi du courrier, la biologie, les patients et le tableau de bord sont écrites. | task-632 | ✅ Livrée |
| Écrire, chercher, régler | Rien de visible pour l'instant : les réponses sur la rédaction, la recherche, les boîtes, les réglages et la sécurité sont écrites. | task-633 | ✅ Livrée |
| Poser une question | Ouvrir « Aide », écrire sa question et lire la réponse. Sur le web, le message ouvert reste à l'écran ; sur le mobile, l'aide est dans « Paramètres ». | task-634 | 🟡 En attente de validation humaine |

Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans la section *État de couverture*.

---

## 5. Parcours du praticien

L'aide n'est visible que si elle a été activée. Éteinte, rien n'en paraît.

```mermaid
flowchart TD
    A["Ouvrir « Aide » sur le web ou le mobile"] --> B["Écrire sa question avec ses mots"]
    B --> P{"L'aide est-elle joignable ?"}
    P -->|Non| R["Garder sa question et choisir « Réessayer »"]
    R --> P
    P -->|Oui| C{"La documentation contient-elle la réponse ?"}
    C -->|Oui| D["Lire la réponse, pour l'application utilisée"]
    C -->|Non| E["Lire que la réponse n'est pas dans la documentation"]
    D --> F["Poser une autre question ou fermer"]
    E --> F
```

---

## 6. Règles métier transverses

| Règle | Statut |
|---|---|
| Une fiche traite un sujet du médecin, avec les questions qu'il se pose. | ✅ Validée (task-630) |
| Une fiche décrit l'état actuel et dit la vérité, même gênante : une limite, un réglage sans effet, une différence entre web et mobile. | ✅ Validée (task-630) |
| Les mots de l'écran sont repris à l'identique, et rattachés à la bonne application. | ✅ Validée (task-630) |
| Une fiche ne contient ni donnée de santé, ni conseil médical. | ✅ Validée (task-630) |
| L'aide correspond toujours à la version de l'application en service. | ✅ Validée (task-630) |
| Une évolution de l'application met l'aide à jour dans la même livraison. | ✅ Validée (task-631) |
| L'aide ne devine jamais : sans réponse dans la documentation, elle le dit. | 🟡 En attente de validation humaine (task-634) |
| À une question médicale, l'aide ne donne aucun conseil. | 🟡 En attente de validation humaine (task-634) |
| La question et la réponse ne sont pas conservées. L'écran demande de ne citer aucun patient. | 🟡 En attente de validation humaine (task-634) |
| L'aide n'a aucun accès aux messages ni aux patients. | 🟡 En attente de validation humaine (task-634) |

---

## 7. Contraintes et hypothèses

*À compléter.*

---

## 8. Critères d'acceptation

- [ ] Toutes les fonctionnalités de l'EPIC sont livrées.
- [ ] Un médecin comprend les fiches sans aide extérieure.
- [ ] Trois affirmations prises au hasard se vérifient dans l'application, sur le web et sur le mobile.

---

## 9. Hors périmètre

- Les conseils médicaux.
- Les vérifications destinées à l'équipe qualité, tenues à part.

---

## État de couverture (2026-12-30)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| Premières fiches | ✅ Livrée | 100 % | task-630 |
| Documentation tenue à jour | ✅ Livrée | 100 % | task-631 |
| Lire, trier, traiter | ✅ Livrée | 100 % | task-632 |
| Écrire, chercher, régler | ✅ Livrée | 100 % | task-633 |
| Poser une question | 🟡 En attente de validation humaine | 100 % | task-634 |

**Couverture EPIC consolidée : 100 %** (cinq fonctionnalités réalisées sur cinq, dont une en attente de validation humaine).

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v0.1 — Deux premières fiches écrites pour le médecin : « Acquitter un résultat de biologie » et « Régler l'application ». Elles disent aussi ce qui ne fonctionne pas encore, comme l'absence d'alerte propre aux résultats anormaux. (task-630)
- v0.2 — L'aide suit l'application : une évolution qui rend une réponse fausse n'est plus livrée sans la réponse corrigée. Ce qui n'est pas encore expliqué est connu et compté. (task-631)
- v0.3 — Vingt nouveaux sujets et des réglages complétés : écrire et envoyer, chercher, utiliser ses boîtes et celles d'un confrère, régler l'application, comprendre la sécurité. Les limites de l'application y sont dites. (task-633)
- v0.4 — Vingt-deux sujets sur le travail quotidien : retrouver ce qui reste à traiter, comprendre l'anneau, suivre une conversation, lire un résultat de biologie, consulter la fiche d'un patient et noter son opposition. Les limites de l'application y sont dites. (task-632)
- v0.5 — Les deux séries de sujets ne se contredisent plus : une seule réponse sur la conversation, et des mises en garde plus claires sur la réponse à un patient, l'envoi incertain et le texte perdu en quittant une conversation. (task-633)
- v0.6 — Le médecin pose sa question avec ses mots, sur le web et sur le mobile, et lit une réponse courte, propre à l'application qu'il utilise. Sans réponse dans la documentation, l'aide le dit. En cas de panne, sa question est gardée. En attente de validation humaine. (task-634)

---

*Documentation produit de l'EPIC E030 — Aide en ligne.*
