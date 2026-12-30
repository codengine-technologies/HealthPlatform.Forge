# E028 — Vue email allégée : une information, un emplacement

> **Statut** : 🟡 En cours — 3 features livrées, 1 prête à valider (task-639).
> **Modèle** : task-driven
> **Version** : 0.4
> **Auteur** : PO forge (task-542)
> **Audience** : PO, médecins, secrétaires médicales, direction, conformité
> **Dernière mise à jour** : 2026-12-30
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
- [Annexe — Sources documentaires](#annexe---sources-documentaires)
- [État de couverture (2026-12-30)](#état-de-couverture-2026-12-30)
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
| Vue email du poste allégée | Lire un message ouvert dans une colonne de lecture toujours visible, et trouver les gestes attendus dans un panneau qui s'ouvre seul quand il le faut | task-542 | ✅ Livrée (2026-12-19) |
| Biologie : anomalies comptées une fois | Lire le nombre d'anomalies d'un compte rendu dans le seul bouton « Hors norme · N », et aller droit aux valeurs surlignées | task-543 | ✅ Livrée (2026-12-19) |
| Vue email mobile allégée | Voir d'abord l'objet, l'expéditeur et le patient sur son téléphone, puis le contenu, avec l'état de traitement à un seul endroit | task-544 | ✅ Livrée (2026-12-20) |
| Rouvrir un compte rendu résolu | Corriger un « Marquer comme résolu » choisi trop vite, sur le poste comme sur le téléphone, et lire une carte « Traitement » sans répétition | task-639 | 🟢 Prête à valider |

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

### Vue email mobile allégée

Sur le téléphone, ouvrez le message. L’objet, l’expéditeur et le patient apparaissent en premier.
Si l’expéditeur demande un accusé de lecture, vous pouvez l’envoyer ou le refuser sous cet en-tête.

1. **Vérifiez le traitement attendu.** Le bloc « Traitement » s’ouvre si vous devez traiter le courrier
   ou acquitter un compte rendu. Pour un courrier déjà traité, touchez la ligne d’état pour consulter
   les étapes et leur auteur. La messagerie garde votre choix pour ce message pendant la session.
2. **Agissez sur la ligne de l’étape.** Pour un compte rendu, touchez « Pris connaissance » et confirmez.
   Tant qu’un compte rendu attend un acquittement, utilisez « Marquer comme résolu » pour le clôturer.
   Pour un courrier simple, vous pouvez l’attribuer, le marquer « Traité » ou le remettre à traiter.
3. **Vérifiez le rattachement.** Si le bandeau « Document non rattaché » apparaît sous le traitement,
   recherchez la fiche du patient et vérifiez son identité avant de rattacher le document.
4. **Lisez les résultats.** Touchez « Hors norme · N » pour isoler les valeurs signalées. Touchez à nouveau
   le bouton pour retrouver toutes les valeurs. Le nombre revient sur l’onglet Biologie quand vous le quittez.

Vous retrouvez les pièces jointes après le corps du message. Si une réponse a déjà été envoyée,
« Voir la réponse » permet de la relire dans le bloc « Traitement ».

### Rouvrir un compte rendu résolu

Vous avez choisi « Marquer comme résolu » un peu vite sur un résultat anormal ? Vous pouvez revenir en arrière, de la
même façon sur le poste et sur le téléphone.

1. Ouvrez le message. Un compte rendu résolu ne propose plus qu'un geste : **« Rouvrir »**, sur l'étape « Résolu ».
2. Choisissez « Rouvrir ». « Pris connaissance », « Rappel patient », « Convocation » et « Adressage confrère »
   apparaissent, et le bouton devient « Annuler ». À ce stade, rien n'est enregistré.
3. Choisissez l'action voulue et confirmez-la, avec une note si vous le souhaitez. Le compte rendu revient dans « Bio à
   acquitter » et son message dans « À traiter ». Si vous fermez la fenêtre sans confirmer, il reste résolu.

Un compte rendu arrivé avant le début du suivi se rouvre aussi, mais ne réclame toujours rien. Si l'enregistrement
échoue, le compte rendu reste résolu et la messagerie vous le dit.

**Rien n'est effacé.** L'étape garde la trace de la première décision : « Auparavant résolu par … le … ». Toute personne
qui peut acquitter peut rouvrir, et l'acte est à son nom. Si une autre personne agit pendant que vous lisez le message,
la carte se met à jour.

Sur le poste, la carte « Traitement » ne répète plus rien : « Reçu » n'y figure qu'une fois, chaque étape faite porte
son auteur et sa date au format français, et la ligne sous « À traiter par » dit seulement qui a attribué le message et
quand.

---

## 5. Workflow entre Features

Sur le poste comme sur le téléphone, commencez par vérifier le patient et l’expéditeur. Les gestes
disponibles dépendent ensuite du message.

```mermaid
flowchart TD
    A["Ouvrir le message et vérifier le patient"] --> B{"Quel document lire ?"}
    B -->|Courrier| C["Lire le courrier et vérifier son attribution"]
    B -->|Compte rendu| D["Consulter les résultats et filtrer les valeurs hors norme"]
    C --> E["Répondre ou marquer le courrier traité"]
    D --> F["Acquitter le compte rendu si nécessaire"]
    E --> G["Relire les étapes dans Traitement"]
    F --> G
    G -->|Résolu par erreur| H["Rouvrir et confirmer une nouvelle action"]
    H --> G
```

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| Rien n’est perdu | Le médecin garde accès aux gestes de traitement, aux documents et aux pièces jointes. | Livré sur le poste et le téléphone (task-544) |
| Traitement | Un compte rendu en attente s’acquitte sur son étape. Le bouton « Traité » redevient disponible quand tous les comptes rendus sont acquittés. | Livré sur le poste et le téléphone (task-544) |
| Une information, un emplacement | Dans Biologie, le filtre indique le nombre d’anomalies. Hors de cette vue, le nombre apparaît sur l’onglet. | Livré sur le poste et le téléphone (task-544) |
| Revenir en arrière | Un compte rendu résolu se rouvre par une nouvelle action confirmée. L’ancienne résolution reste lisible, chaque acte garde son auteur. | À valider (task-639) |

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

## État de couverture (2026-12-30)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| Vue email du poste allégée | ✅ Livrée (2026-12-19) | 100 % | task-542 |
| Biologie, anomalies comptées une fois | ✅ Livrée (2026-12-19) | 100 % | task-543 |
| Vue email mobile allégée | ✅ Livrée (2026-12-20) | 100 % | task-544 |
| Rouvrir un compte rendu résolu | 🟢 Prête à valider | 100 % (validation attendue) | task-639 |

**Couverture EPIC consolidée de 100 %** pour les quatre fonctionnalités réalisées. Trois sont livrées.
La réouverture d'un compte rendu résolu attend la validation du product owner.

---

## Synthèse fonctionnelle des changelogs

**Fonctionnalités métier**

- v0.4 — Un compte rendu marqué « résolu » par erreur se rouvre, sur le poste et sur le téléphone, sans effacer l'historique. Sur le poste, la carte « Traitement » n'écrit plus chaque information qu'une fois, et l'heure de réception affichée est exacte (task-639).
- v0.3 — Sur téléphone, ouvrez le message sur son objet et le patient. Le bloc « Traitement » réunit les actions attendues et l’historique (task-544).
- v0.2 — Sur le poste, le message reste visible pendant que vous agissez dans le panneau latéral (task-542).
- v0.1 — Dans Biologie, le bouton « Hors norme · N » indique le nombre d’anomalies et permet de les isoler (task-543).

---

*Document vivant maintenu par la forge (/tech-writer) à partir des task files de l'EPIC.*
