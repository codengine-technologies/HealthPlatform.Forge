# E018 — Filet de non-régression fonctionnel — parcours e2e headless

> **Statut** : 🟡 En validation — 5 fonctionnalités livrées sur 6, le contrôle ciblé attend la validation humaine
> **Modèle** : task-driven
> **Version** : 1.5
> **Auteur** : PO forge
> **Audience** : PO, direction, équipe produit — la vue ingénierie vit dans [E018-Changelogs.md](E018-Changelogs.md)
> **Dernière mise à jour** : 2026-12-20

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
- [État de couverture (2026-12-20)](#état-de-couverture-2026-12-20)
- [Parcours vérifiés automatiquement (2026-12-20)](#parcours-vérifiés-automatiquement-2026-12-20)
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
| **F3 — Détecter un parcours en échec** | Une erreur sur un geste contrôlé ou un écart avec le catalogue interrompt la validation. | task-347 | ✅ Livré |
| **F4 — Contrôler les deux applications ensemble** | Chaque application utilise sa propre boîte fictive sur le même service de messagerie. | task-519 | ✅ Livré |
| **F5 — Vérifier tous les parcours la nuit** | Chaque nuit, les deux applications passent successivement le contrôle complet. Un échec de la dernière nuit complète suspend l’intégration des évolutions. | task-527 | ✅ Livré |
| **F6 — Vérifier les gestes essentiels à chaque évolution** | Les contrôles ouvrent la messagerie avec une session d’essai, envoient, reçoivent et lisent un message. Ils couvrent aussi les parcours nouveaux ou modifiés. La vérification du dialogue avec l’assistant distingue les questions du médecin des messages sélectionnés. | task-581 | 🟡 En validation |

---

## 5. Workflow entre Features

```mermaid
flowchart LR
    C["Catalogue commun<br/>des parcours du médecin"] --> F1["F1 — Parcours mobiles<br/>rejoués"]
    C --> F2["F2 — Parcours web<br/>rejoués"]
    F1 --> F4["F4 — Les deux applications<br/>vérifiées en même temps"]
    F2 --> F4
    F4 --> F6["F6 — Gestes essentiels et parcours nouveaux ou modifiés"]
    C --> F5["F5 — Tous les parcours la nuit"]
    F6 --> F3["F3 — Arrêt en cas d’échec"]
    F5 --> F3
```

Un parcours ajouté ou révisé est vérifié dès son introduction. Le contrôle nocturne reprend ensuite
tous les parcours automatisables sur les versions de référence.

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| RG-E018-01 | Aucune donnée de santé réelle : identités, messages et comptes rendus sont fictifs ou issus du corpus de test officiel | ✅ Tenue (task-345) |
| RG-E018-02 | Le contournement de la connexion n'existe que dans l'outillage de test : il est absent de l'application livrée et impossible en production | ✅ Tenue (task-345) |
| RG-E018-03 | Un même parcours se vérifie à l'identique sur mobile et sur web, ou le catalogue dit pourquoi il ne s'applique pas | ✅ Tenue sur les deux applications, contrôlée sur les parcours sélectionnés puis sur le catalogue complet la nuit (task-528) |
| RG-E018-05 | Aucune évolution n'est proposée tant qu'un parcours du contrôle ciblé est en échec. Seule une mise à l'écart décidée par un humain, avec sa correction planifiée, lève l'arrêt | ✅ Tenue (task-347) |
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

## État de couverture (2026-12-20)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| F1 — Parcours mobiles | ✅ Livré | Vérification sur une boîte fictive | task-345 |
| F2 — Parcours web | ✅ Livré | Même catalogue sur la messagerie web | task-346 |
| F3 — Détection des régressions | ✅ Livré | Arrêt sur un échec du périmètre contrôlé | task-347 |
| F4 — Contrôle simultané | ✅ Livré | Deux boîtes distinctes sur le même service | task-519 |
| F5 — Contrôle nocturne | ✅ Livré | Contrôle complet réussi dans la nuit du 20 décembre | task-527 |
| F6 — Contrôle ciblé | 🟡 En validation | Gestes essentiels et dialogue avec l’assistant vérifiés sur les deux applications | task-581 |

**Couverture consolidée de l’EPIC — 5 fonctionnalités sur 6 livrées (83 %).**

---

## Parcours vérifiés automatiquement (2026-12-20)

Le contrôle du 20 décembre (task-581) a vérifié l’envoi et la réception des messages, l’ouverture de la boîte choisie dans Weda et le dialogue avec l’assistant. Les questions du médecin sont comptées dans l’ordre, même si les messages sélectionnés contiennent eux-mêmes des questions.

✅ vérifié dans ce cycle · 📋 présent, sans nouvelle exécution · 👤 contrôle manuel · ⏳ en attente · — sans objet

| Parcours du médecin | Application mobile | Application web |
|---|---|---|
| Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | 📋 | 📋 |
| Parcourir, ouvrir et sélectionner les messages au clavier | — | 📋 |
| Naviguer vers les dossiers Archive et Corbeille | 📋 | 📋 |
| Afficher la vue patients | 📋 | 📋 |
| Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | 📋 | 📋 |
| La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | 📋 | 📋 |
| La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | — | 📋 |
| Un mail de laboratoire à deux patients range chaque compte rendu et son PDF dans la bonne fiche | 📋 | 📋 |
| Une seule lettre ne lance pas la recherche de patients, deux lettres la lancent | 📋 | 📋 |
| Rechercher dans le carnet et interroger l'annuaire national | 👤 | 👤 |
| Changer le filtre par défaut et le retrouver après rechargement | 📋 | 📋 |
| Marquer un message lu puis non lu | 📋 | 📋 |
| Tout sélectionner et marquer lu en masse | 📋 | 📋 |
| Répondre et transférer depuis la lecture d'un message | 📋 | 📋 |
| Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | 📋 | 📋 |
| Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | 📋 | 📋 |
| Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | 📋 | 📋 |
| Une remise incertaine n'est jamais présentée comme un échec à renvoyer | 📋 | 📋 |
| Répondre sans exécuter le contenu actif du message cité | 📋 | 📋 |
| Signaler puis ne plus signaler un message | 📋 | 📋 |
| Déplacer un message vers Archive puis le ramener | 📋 | 📋 |
| Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | 📋 | 📋 |
| Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | — | 📋 |
| Créer un brouillon, le reprendre, le supprimer | 📋 | 📋 |
| Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | 📋 | 📋 |
| Quitter une rédaction récente ne perd rien | 📋 | 📋 |
| Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | 📋 | 📋 |
| Acquitter un compte rendu de biologie, à son nom | 📋 | 📋 |
| La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | 📋 | 📋 |
| Lire un résultat HPRIM puis l'acquitter | 📋 | 📋 |
| Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | 📋 | 📋 |
| Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | 📋 | 📋 |
| Un résultat hors échelle signalé par le laboratoire apparaît dans les anormaux et à acquitter | 📋 | 📋 |
| La gravité d'un résultat est celle que le laboratoire a écrite, jamais l'écart aux bornes | 📋 | 📋 |
| Un mail de laboratoire à deux patients se lit patient par patient | 📋 | 📋 |
| Le filtre « Hors norme » compte les anomalies une fois | 📋 | 📋 |
| Afficher les widgets du tableau de bord | 📋 | 📋 |
| Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | 📋 | 📋 |
| Afficher le message avec ou sans mise en forme | 📋 | 📋 |
| Répondre à tous depuis la lecture d'un message | 📋 | 📋 |
| Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | — | 📋 |
| Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | 📋 | 📋 |
| Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | 📋 | 📋 |
| Un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les images » | 📋 | 📋 |
| Sur le mobile, le message s'ouvre sur son objet | 📋 | — |
| Changer la vue par défaut et la retrouver après rechargement | 📋 | 📋 |
| Lire la version du serveur de messagerie dans les Paramètres | 📋 | 📋 |
| Paramètres indisponibles — rien n'est écrasé | — | 📋 |
| Composer ses critères puis lancer la recherche | 📋² | 📋 |
| Un mot rare et accentué trouve le message qui le contient | 📋 | 📋 |
| Un numéro de dossier trouve son message, et un seul | 📋 | 📋 |
| Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ⏳ | 📋 |
| Un mot absent de la boîte affiche « Aucun résultat » | ⏳ | 📋 |
| Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ⏳ | 📋 |
| Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ⏳ | 📋 |
| Fermer la recherche rend le dossier à la même position. Retirer une étiquette relance sans elle | ⏳ | 📋 |
| Reconnaître un résultat et ouvrir le dossier du patient | ⏳ | 📋 |
| Traiter tous les résultats d'une recherche | ⏳ | 📋 |
| Le détail surligne ce qui a été cherché | — | 📋 |
| Rechercher puis revenir rend la boîte de réception entière | 📋 | — |
| Restreindre la recherche à un patient et à ses biologies anormales | ⏳ | 📋 |
| Voir les pièces jointes d'un message | 📋 | 📋 |
| Lire le fichier HPRIM joint à un message | 📋 | 📋 |
| Le PDF d'un document médical s'affiche. Une pièce jointe déguisée ne s'exécute pas | 📋 | 📋 |
| Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | 📋 | 📋 |
| Créer puis supprimer une signature | 📋 | 📋 |
| Créer puis supprimer un groupe de contacts | 📋 | 📋 |
| Consulter un contact depuis le carnet et lui écrire | 📋 | 📋 |
| Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | 📋 | 📋 |
| Créer puis supprimer un dossier | 📋 | 📋 |
| Ouvrir un dossier supprimé depuis un autre logiciel | 📋 | 📋 |
| Tout marquer comme lu et annuler | 📋 | 📋 |
| Tout marquer comme traité sans acquitter | 📋 | 📋 |
| Vider la Corbeille | 📋 | 📋 |
| Actualiser la liste des dossiers après un changement fait dans un autre logiciel | 📋 | 📋 |
| Les compteurs des dossiers et des tags s'alignent sur une même colonne | — | 📋 |
| Rester connecté quand le jeton d'accès expire | 👤 | 👤 |
| Se déconnecter | 👤 | 👤 |
| Recevoir un nouveau message en temps réel, sans recharger | 📋 | 📋 |
| Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | — | ✅ |
| Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | — | 📋 |
| Envoyer un document du dossier patient Weda par la nouvelle messagerie | — | 📋 |
| Demander un accusé de lecture à l'envoi | 📋 | 📋 |
| Envoyer l'accusé de lecture d'un message reçu, une seule fois | 📋 | 📋 |
| Refuser l'accusé de lecture d'un message reçu | 📋 | 📋 |
| Un contenu reçu piégé ne s'exécute pas | 📋 | 📋 |
| Changer de messagerie depuis l'écran mail | 📋 | 📋 |
| Réessayer après une indisponibilité de la messagerie à l’ouverture | 📋 | 📋 |
| Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | 📋 | 📋 |
| Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | 📋 | 📋 |
| Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | 📋 | 📋 |
| Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne. Le titulaire garde le sien | 📋 | 📋 |
| Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | — | 📋 |
| Le journal d'audit montre chaque action sur un mail | — | 📋 |
| Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | 📋 | 📋 |
| Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | 📋 | 📋 |
| Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | 📋 | 📋 |
| Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | — | 📋 |
| Naviguer dans Weda ne multiplie pas les sessions de messagerie | — | 📋 |
| Quitter weda2 autonome ne ferme pas la session partagée | — | 📋 |
| La session fermée par Weda fait quitter weda2 | — | 📋 |
| Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | 📋 | 📋 |
| Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | 📋 | 📋 |
| L'adresse de la boîte ouverte remplace le titre des dossiers | — | 📋 |
| Une erreur affiche un code et une référence à transmettre au support | 📋 | 📋 |
| Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | 📋 | 📋 |
| Les tags système classent la Boîte de réception — Biologie, Patient, Pour info | 📋 | 📋 |
| Combiner deux tags et retrouver le filtre « Non lus » | 📋 | 📋 |
| Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | 📋 | 📋 |
| Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | 📋 | 📋 |
| Traiter les messages affichés laisse le compte rendu de biologie à acquitter | 📋 | 📋 |
| Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | 📋 | 📋 |
| Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | 📋 | 📋 |
| « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent. « Annuler » les remet | 📋 | 📋 |
| Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | 📋 | 📋 |
| Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | 📋 | 📋 |
| Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | 📋 | 📋 |
| La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | 📋 | 📋 |
| Lire un fil en vue chat et y répondre en une ligne, à tous les participants | 📋 | 📋 |
| Joindre un fichier depuis la vue chat | 📋 | 📋 |
| La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | 📋 | 📋 |
| En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | 📋 | 📋 |
| Une réponse à soi-même actualise la seule ligne du fil ouvert dans la liste | 📋 | 📋 |
| Ouvrir le fil lit la copie reçue d’une réponse à soi-même | 📋 | 📋 |
| Une réponse ne cite que le texte propre du message auquel on répond | 📋 | 📋 |
| Vers un confrère absent de l'échange, la citation est retirée, puis remise à la demande | 📋 | 📋 |
| Dans la vue chat, décocher « Inclure le message d'origine » envoie une réponse sans citation | 📋 | 📋 |
| L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | 📋 | 📋 |
| L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | 📋 | 📋 |
| En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | 📋 | 📋 |
| Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | 📋 | 📋 |
| La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | 📋 | 📋 |
| « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | 📋 | 📋 |
| Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | 📋 | 📋 |
| La légende des anneaux cite les seuils de la boîte. Masquer l'ancienneté est retenu pour la personne | 📋 | 📋 |
| Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | 📋 | 📋 |
| Choisir l'accès de l'assistant IA « Lecture et écriture », le retrouver après rechargement | — | 📋 |
| Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | — | 📋 |

² Sur mobile, le formulaire de recherche conserve sa présentation précédente.
La recherche mobile attend encore la nouvelle liste de résultats, la lecture enrichie, la sélection de tous les résultats et les critères médicaux.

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
  Ce contrôle simultané a été intégré (task-519).
- v1.4 — Chaque nuit, les parcours sont vérifiés sur les versions de référence des deux applications (task-527).
- v1.5 — Les gestes essentiels et les parcours nouveaux ou modifiés sont vérifiés dès chaque évolution (task-528).

- v1.6 — Les contrôles vérifient deux réponses successives de l’assistant sur mobile et sur le web. Ils vérifient aussi la première réponse dans une boîte déléguée (task-581).

---

*Document vivant — maintenu par /tech-writer à partir des task files déclarant `**Epic**: E018`.*
