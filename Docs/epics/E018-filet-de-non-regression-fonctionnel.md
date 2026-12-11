# E018 — Filet de non-régression fonctionnel — parcours e2e headless

> **Statut** : 🟡 En validation — 3 features sur 4 livrées, la 4ᵉ attend la validation humaine
> **Modèle** : task-driven
> **Version** : 1.3
> **Auteur** : PO forge
> **Audience** : PO, direction, équipe produit — la vue ingénierie vit dans [E018-Changelogs.md](E018-Changelogs.md)
> **Dernière mise à jour** : 2026-12-11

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
- [État de couverture (2026-12-11)](#état-de-couverture-2026-12-11)
- [Parcours vérifiés automatiquement (2026-12-11)](#parcours-vérifiés-automatiquement-2026-12-11)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

Les règles de la messagerie sont déjà protégées par des milliers de tests automatiques, mais
les **parcours** du médecin ne l'étaient pas. Un parcours, c'est par exemple : ouvrir sa boîte,
lire un compte rendu, acquitter une biologie anormale, répondre ou classer. Le seul contrôle de
ces enchaînements demandait une connexion Pro Santé Connect faite à la main. Il ne tournait donc
presque jamais.

Cet EPIC fait rejouer ces parcours **automatiquement, à chaque évolution**, sur l'application
mobile et sur l'application web. Ils tournent contre le vrai service de messagerie, avec une boîte
d'essai **entièrement fictive**. Ainsi, une modification qui casse un geste du médecin est arrêtée
avant d'arriver jusqu'à lui.

---

## 2. Objectifs métier

- [ ] Objectif 1 : qu'aucune évolution ne puisse casser un parcours courant du médecin sans être
      arrêtée avant sa mise à disposition.
- [ ] Objectif 2 : que l'application mobile et l'application web restent vérifiées sur **les
      mêmes parcours**, décrits une seule fois dans un catalogue commun.
- [ ] Objectif 3 : que ce contrôle n'introduise **aucun risque** : jamais de donnée de santé
      réelle, jamais activable en production.

---

## 3. Acteurs concernés

| Acteur | Rôle dans l'EPIC |
|---|---|
| Médecin / praticien | Bénéficiaire : les parcours qu'il utilise chaque jour sont rejoués avant chaque livraison |
| PO | Tient le catalogue des parcours à couvrir, en langage métier |
| Équipe produit | Voit un parcours cassé signalé avant la livraison, avec le geste en cause |

---

## 4. Features de l'EPIC

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin
> de document, dans la section *État de couverture*.

| Fonctionnalité | Ce que le praticien y gagne | Tasks | Statut |
|---|---|---|---|
| **F1 — Parcours mobiles rejoués automatiquement** | Ses gestes sur l'application mobile sont rejoués sans connexion humaine : lecture, lu/non lu, signalement, classement, envoi et réception, brouillons, acquittement d'une biologie anormale, contacts, groupes, signatures, dossiers. Un catalogue commun décrit ces parcours pour les deux applications. | task-345 | ✅ Livré |
| **F2 — Parcours web rejoués automatiquement** | Les mêmes parcours sont rejoués sur la messagerie de l'application web, sans connexion humaine et selon le même catalogue : les deux applications sont vérifiées sur les mêmes gestes. | task-346 | ✅ Livré |
| **F3 — Aucune livraison si un parcours régresse** | Une évolution qui casse un parcours, ou qui laisse une application prendre du retard sur le catalogue, est arrêtée avant d'être proposée. Chaque nouvelle fonctionnalité ajoute son propre parcours. | task-347 | ✅ Livré |
| **F4 — Les deux applications vérifiées en même temps** | Les parcours de l'application mobile et ceux de l'application web sont rejoués simultanément, chacun avec sa propre boîte d'essai, sur un seul service de messagerie. Le contrôle d'une évolution qui touche les deux applications dure environ 18 minutes au lieu de 33, avec le même verdict : une évolution validée arrive plus vite au médecin. | task-519 | 🟡 En validation |

---

## 5. Workflow entre Features

```mermaid
flowchart LR
    C["Catalogue commun<br/>des parcours du médecin"] --> F1["F1 — Parcours mobiles<br/>rejoués"]
    C --> F2["F2 — Parcours web<br/>rejoués"]
    F1 --> F4["F4 — Les deux applications<br/>vérifiées en même temps"]
    F2 --> F4
    F4 --> F3["F3 — Livraison arrêtée<br/>si un parcours régresse"]
```

Le catalogue décrit chaque parcours une seule fois, en langage métier. Chaque application le
rejoue (F1, F2), et les deux le rejouent en même temps (F4). La chaîne de livraison refuse
ensuite toute évolution qui en casse un (F3).

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| RG-E018-01 | Aucune donnée de santé réelle : identités, messages et comptes rendus sont fictifs ou issus du corpus de test officiel | ✅ Tenue (task-345) |
| RG-E018-02 | Le contournement de la connexion n'existe que dans l'outillage de test : il est absent de l'application livrée et impossible en production | ✅ Tenue (task-345) |
| RG-E018-03 | Un même parcours se vérifie à l'identique sur mobile et sur web, ou le catalogue dit pourquoi il ne s'applique pas | ✅ Tenue sur les deux applications (task-346), contrôlée à chaque livraison (task-347) |
| RG-E018-05 | Aucune évolution n'est proposée tant qu'un parcours est en échec : seule une mise à l'écart décidée par un humain, avec sa correction planifiée, lève l'arrêt | ✅ Tenue (task-347) |
| RG-E018-04 | Un parcours « vert » doit prouver ce que le serveur a enregistré, pas seulement ce que l'écran affiche | ✅ Tenue (task-345) |

---

## 7. Contraintes et hypothèses

*À compléter.*

---

## 8. Critères d'acceptation de l'EPIC

- [ ] Toutes les features de l'EPIC sont livrées
- [x] Un parcours cassé volontairement est détecté (filtre « Non lus » cassé sur le mobile : parcours en échec, livraison arrêtée)
- [x] La chaîne de livraison s'arrête sur un parcours régressé, et sur une application en retard sur le catalogue
- [ ] Un premier cycle complet d'une évolution mobile passe par le contrôle des parcours

---

## 9. Hors périmètre

- La connexion Pro Santé Connect elle-même (e-CPS, renouvellement de session, déconnexion) et
  l'annuaire national : ils restent vérifiés par le parcours manuel avec connexion humaine.
- L'appréciation visuelle des écrans, qui relève de la vérification visuelle.

---

## État de couverture (2026-12-11)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| F1 — Parcours mobiles rejoués automatiquement | ✅ Livré | 91 parcours rejoués sans humain sur l'application mobile (3 restent manuels : connexion, renouvellement, annuaire) ; 8 parcours de recherche arriveront avec la nouvelle recherche mobile | task-345 |
| F2 — Parcours web rejoués automatiquement | ✅ Livré | 114 parcours rejoués sans humain sur l'application web (3 restent manuels) | task-346 |
| F3 — Aucune livraison si un parcours régresse | ✅ Livré | chaque évolution qui touche la messagerie rejoue les parcours des deux applications et s'arrête au moindre parcours en échec | task-347 |
| F4 — Les deux applications vérifiées en même temps | 🟡 En validation | vérification simultanée prouvée : environ 18 minutes au lieu de 33, aucun parcours en échec sur trois essais ; mise en service dans la chaîne de livraison après validation | task-519 |

**Couverture EPIC consolidée : 75 %** (3 features sur 4 livrées ; la 4ᵉ attend la validation humaine).

---

## Parcours vérifiés automatiquement (2026-12-11)

Dernier contrôle des parcours du médecin, rejoués sur les deux applications (task-519).

| Parcours du médecin | Application mobile | Application web |
|---|---|---|
| Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| Afficher la vue patients | ✅ | ✅ |
| Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | — | ✅ |
| Rechercher dans le carnet et interroger l'annuaire national | 👤 | 👤 |
| Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| Marquer un message lu puis non lu | ✅ | ✅ |
| Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| Signaler puis ne plus signaler un message | ✅ | ✅ |
| Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | — | ✅ |
| Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| Afficher les widgets du tableau de bord | ✅ | ✅ |
| Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | — | ✅ |
| Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| Paramètres indisponibles : rien n'est écrasé | — | ✅ |
| Composer ses critères puis lancer la recherche | ✅ ² | ✅ |
| Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ⏳ | ✅ |
| Un mot absent de la boîte affiche « Aucun résultat » | ⏳ | ✅ |
| Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ⏳ | ✅ |
| Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ⏳ | ✅ |
| Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ⏳ | ✅ |
| Reconnaître un résultat et ouvrir le dossier du patient | ⏳ | ✅ |
| Traiter tous les résultats d'une recherche | ⏳ | ✅ |
| Le détail surligne ce qui a été cherché | — | ✅ |
| Restreindre la recherche à un patient et à ses biologies anormales | ⏳ | ✅ |
| Voir les pièces jointes d'un message | ✅ | ✅ |
| Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| Créer puis supprimer une signature | ✅ | ✅ |
| Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| Créer puis supprimer un dossier | ✅ | ✅ |
| Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| Rester connecté quand le jeton d'accès expire | 👤 | 👤 |
| Se déconnecter | 👤 | 👤 |
| Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | — | ✅ |
| Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | — | ✅ |
| Envoyer un document du dossier patient Weda par la nouvelle messagerie | — | ✅ |
| Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | — | ✅ |
| Le journal d'audit montre chaque action sur un mail | — | ✅ |
| Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | — | ✅ |
| Naviguer dans Weda ne multiplie pas les sessions de messagerie | — | ✅ |
| Quitter weda2 autonome ne ferme pas la session partagée | — | ✅ |
| La session fermée par Weda fait quitter weda2 | — | ✅ |
| Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| Joindre un fichier depuis la vue chat | ✅ | ✅ |
| La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
| « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
| Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | — | ✅ |

✅ vérifié automatiquement — 👤 vérifié à la main (connexion Pro Santé Connect, annuaire national) — ⏳ pas encore
disponible sur cette application — — sans objet sur cette application

² Vérifié dans sa version précédente : l'application mobile adoptera la nouvelle version avec sa nouvelle recherche.

Écarts ouverts entre les deux applications, tous sur la recherche : l'application mobile n'a pas encore le formulaire
de recherche à un seul niveau, l'affichage des résultats en liste dédiée, la lecture enrichie d'un résultat, la
sélection de tous les résultats ni les critères médicaux (patient, biologie anormale). Ils arriveront avec la refonte
de la recherche mobile.

Un parcours de l'application web, la correction de l'orthographe à la rédaction, reste mis à l'écart du contrôle par
décision humaine. Il est de nouveau vérifié avec succès : sa remise sous contrôle attend la décision de l'équipe.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v1.0 — Les parcours du médecin sur l'application mobile sont rejoués automatiquement, sans
  connexion humaine, contre le vrai service de messagerie et une boîte fictive. Le catalogue
  commun des parcours est posé pour le mobile et le web (task-345).
- v1.0 — En chemin, deux défauts visibles corrigés : le trombone des messages avec pièce jointe
  s'affiche de nouveau dans la liste, et le menu des dossiers se referme après un choix sur
  téléphone (task-345).

- v1.1 — Les mêmes parcours sont rejoués sur la messagerie de l'application web, selon le même catalogue. Mobile et web sont vérifiés sur les mêmes gestes, sans aucun écart (task-346).

- v1.2 — Toute évolution qui touche la messagerie rejoue ces parcours avant d'être proposée. Un parcours en échec, ou une application en retard sur le catalogue, arrête la livraison. Chaque nouvelle fonctionnalité du médecin ajoute son parcours au catalogue (task-347).

### Sécurité

- v1.0 — Le contournement de la connexion n'existe que dans l'outillage de test. Il exige une clé
  propre à chaque exécution, n'a aucune valeur par défaut et reste impossible en production
  (task-345).
- v1.2 — Un parcours ne peut être mis à l'écart du contrôle que par un humain, et seulement avec sa correction planifiée (task-347).

### Technique / observabilité (sans impact utilisateur direct)

- v1.3 — Les parcours des deux applications sont rejoués en même temps, chacun avec ses propres identités d'essai, sur
  un seul service de messagerie. Le contrôle d'une évolution passe d'environ 33 à 18 minutes, avec le même verdict.
  La mise en service dans la chaîne de livraison suit la validation humaine (task-519).

---

*Document vivant — maintenu par /tech-writer à partir des task files déclarant `**Epic**: E018`.*
