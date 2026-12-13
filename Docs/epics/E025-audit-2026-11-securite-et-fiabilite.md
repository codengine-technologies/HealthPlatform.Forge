# E025 — Audit 2026-11 : sécurité et fiabilité

> **Statut** : 🟡 En cours — 1 feature sur 11 livrée, en attente de validation (task-473) ; 10 à venir.
> **Modèle** : task-driven
> **Version** : 0.1
> **Auteur** : PO forge (audit du 2026-11-12/13)
> **Audience** : PO, médecins, secrétaires médicales, direction, conformité
> **Dernière mise à jour** : 2026-12-11
> **Vue ingénierie** : [E025-Changelogs.md](E025-Changelogs.md)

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
- [État de couverture (2026-12-11)](#état-de-couverture-2026-12-11)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

La messagerie transporte des données de santé et engage la responsabilité du médecin. Elle doit donc tenir sa parole
dans les situations difficiles autant que dans les cas simples : un réseau instable, une panne passagère, une boîte
partagée, un contenu reçu piégé, un téléphone perdu.

Cet EPIC regroupe les corrections issues d'un audit de la messagerie mené les 12 et 13 novembre 2026. Chaque feature
ferme une famille de défauts : un résultat anormal jamais perdu, un document toujours rattaché au bon patient, un
courrier jamais envoyé deux fois, une trace d'audit toujours exacte, une session qui ne survit pas à l'appareil qui la
porte.

*Source : audit en lecture seule du 2026-11-12/13, validé par l'humain le 2026-11-13.*

---

## 2. Objectifs métier

*À compléter.*

---

## 3. Acteurs concernés

*À compléter.*

---

## 4. Features de l'EPIC

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans
> la section *État de couverture*.

| Fonctionnalité | Ce que le praticien peut faire | Tasks | Statut |
|---|---|---|---|
| L'anomalie du laboratoire n'est jamais perdue | Voir toujours un résultat que le laboratoire a signalé anormal, sur le web comme sur le mobile ; ne plus voir une valeur que le laboratoire a corrigée ou retirée ; savoir qu'une panne est une panne, jamais « rien à signaler » | task-467 | ⏳ À venir |
| Chaque document au bon patient | Trouver un compte rendu, son PDF et l'identité affichée toujours rattachés au bon patient ; le rattachement automatique n'a lieu que sur une identité sûre, et le doute part en intégration manuelle | task-468 | ⏳ À venir |
| Une rédaction sans script | Citer un message reçu, reprendre un brouillon, utiliser un modèle ou une signature sans qu'aucun contenu venu d'ailleurs ne puisse agir dans la rédaction | task-469 | ⏳ À venir |
| Pièces jointes et contenus distants maîtrisés | Ouvrir une pièce jointe ou un message sans qu'il s'exécute dans l'application ni charge une ressource distante sans votre geste | task-470 | ⏳ À venir |
| Un accès à la messagerie réservé et des journaux sans donnée de santé | Compter sur un accès ouvert seulement à votre session, refermé dès qu'elle tombe, et sur des journaux techniques qui ne contiennent aucune donnée de santé | task-471 | ⏳ À venir |
| Boîte partagée : chaque acte à son auteur | Dans une boîte partagée, garder pour vous ce qui vous appartient, et lire un journal d'audit complet où chaque acte porte le nom de la personne qui l'a fait | task-472 | ⏳ À venir |
| Un courrier jamais envoyé deux fois, une synchronisation qui ne perd rien | Envoyer un courrier qui part une seule fois, même quand l'enregistrement de la trace est momentanément saturé ; retrouver tous ses messages après une synchronisation, y compris ceux arrivés pendant ; lire les heures à l'heure de Paris dans un accusé de lecture, un export et la vue « aujourd'hui » | task-473 | 🟡 Livrée, en attente de validation |
| Des saisies bornées et des erreurs claires | Recevoir un message d'erreur compréhensible, sans détail technique ; utiliser un assistant qui ne prend jamais le contenu d'un mail pour une consigne | task-474 | ⏳ À venir |
| Application web : une rédaction fiable et une boîte étanche | Voir l'issue de chaque envoi ; ne jamais perdre ni voir écraser une rédaction ; ne rien retrouver d'une boîte après avoir changé de boîte ou s'être déconnecté | task-475 | ⏳ À venir |
| Application mobile : une liste fidèle, une panne visible | Voir sur le téléphone la liste du dossier et de la boîte choisis, même sur un réseau instable ; voir une panne comme une panne ; ne jamais voir une action perdue ou appliquée ailleurs | task-476 | ⏳ À venir |
| Application mobile : session, stockage et écran protégés | Perdre ou prêter son téléphone sans livrer sa session ; ne rien laisser derrière soi en fin de session ; ne pas voir de données de santé à l'écran hors de l'application | task-477 | ❌ Abandonnée (décision humaine du 2026-12-13) |

---

## 5. Workflow entre Features

Les features sont indépendantes : chacune ferme une famille de défauts et peut être livrée seule. Elles protègent
ensemble le parcours quotidien du praticien :

```mermaid
flowchart LR
    A[Recevoir] --> B[Lire et classer]
    B --> C[Rédiger et envoyer]
    C --> D[Retrouver et partager]
    A -.- A1[Résultat anormal jamais perdu<br/>Document au bon patient<br/>Contenu reçu sans effet]
    B -.- B1[Liste fidèle, panne visible<br/>Synchronisation sans perte]
    C -.- C1[Rédaction sans script<br/>Envoi unique<br/>Erreurs claires]
    D -.- D1[Boîte partagée : acte à son auteur<br/>Session et appareil protégés]
```

La première livrée porte sur l'envoi et la synchronisation (task-473).

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| Un envoi accepté est acquis | Dès que la messagerie a accepté un courrier, rien de ce qui suit ne le fait passer pour un échec : ni une trace d'audit momentanément impossible à écrire, ni l'abandon de l'écran, ni une panne de la base. Le courrier n'est jamais présenté comme « à renvoyer » alors qu'il est parti | 🟡 Livré, en attente de validation (task-473) |
| Un annule-et-remplace dit ce qu'il a fait | Quand le message d'origine n'a pas pu être marqué « annulé », le remplacement reste envoyé et le praticien en est averti | 🟡 Livré, en attente de validation (task-473) |
| Un geste fait hors connexion n'est pas perdu | « Lu », « non lu » et les autres marques sont rejoués jusqu'à dix fois ; le geste inverse annule celui qui était en route | 🟡 Livré, en attente de validation (task-473) |
| Une synchronisation ne supprime que ce qui a disparu | Un message arrivé pendant une synchronisation reste dans la boîte ; seul ce qui a vraiment disparu de la messagerie est retiré | 🟡 Livré, en attente de validation (task-473) |
| Un dossier recréé ne montre jamais l'ancien contenu | Quand la messagerie recrée un dossier, les anciens messages ne s'affichent plus sous les nouveaux, ni à l'ouverture d'un dossier, ni à la lecture d'un message | 🟡 Livré, en attente de validation (task-473) |
| Un contact par patient et par praticien | Les résultats d'un même patient, ou d'un même praticien, reçus en même temps créent un seul contact ; les doublons existants sont fusionnés sans perdre ce qu'une personne y avait ajouté | 🟡 Livré, en attente de validation (task-473) |
| L'heure lue est l'heure de Paris | Un accusé de lecture, un export et la vue « aujourd'hui » affichent l'heure de Paris avec son décalage | 🟡 Livré, en attente de validation (task-473) |
| L'envoi du délégataire est à son nom | Dans une boîte partagée, l'envoi fait par un délégataire est tracé à son nom, et le titulaire le retrouve dans « Envoyés » | 🟡 Livré, en attente de validation (task-473) |

---

## 7. Contraintes et hypothèses

### Contraintes

- **La copie dans « Envoyés » se fait juste après l'envoi.** Si le serveur s'arrête à cet instant précis, le courrier
  est bien parti chez le destinataire mais sa copie peut manquer dans « Envoyés ». Ce cas, rare, est accepté pour le
  moment (décision humaine du 2026-12-11) : rejouer la copie au redémarrage obligerait à conserver la session du
  praticien, ce que la messagerie s'interdit.
- **Fusion des contacts en double** : quand deux doublons portent un téléphone, une profession ou une spécialité
  différents, le contact conservé garde les siens ; les notes différentes sont ajoutées les unes aux autres.

### Hypothèses

*À compléter.*

---

## 8. Critères d'acceptation de l'EPIC

- [ ] Toutes les features du §4 sont livrées et validées par l'humain.

---

## 9. Hors périmètre

- **Conserver la copie « Envoyés » à travers un redémarrage du serveur** : écarté pour ne pas conserver la session du
  praticien (task-473).

---

## Annexe — Sources documentaires

- Audit en lecture seule de la messagerie, 12 et 13 novembre 2026 (concurrence et sessions, entrées et injections).

---

## État de couverture (2026-12-11)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| L'anomalie du laboratoire n'est jamais perdue | ⏳ À venir | — | task-467 |
| Chaque document au bon patient | ⏳ À venir | — | task-468 |
| Une rédaction sans script | ⏳ À venir | — | task-469 |
| Pièces jointes et contenus distants maîtrisés | ⏳ À venir | — | task-470 |
| Un accès à la messagerie réservé et des journaux sans donnée de santé | ⏳ À venir | — | task-471 |
| Boîte partagée : chaque acte à son auteur | ⏳ À venir | — | task-472 |
| Un courrier jamais envoyé deux fois, une synchronisation qui ne perd rien | 🟡 Livrée, en attente de validation | Serveur de messagerie, pour les deux applications ; parcours rejoués sur le web et le mobile | task-473 |
| Des saisies bornées et des erreurs claires | ⏳ À venir | — | task-474 |
| Application web : une rédaction fiable et une boîte étanche | ⏳ À venir | — | task-475 |
| Application mobile : une liste fidèle, une panne visible | ⏳ À venir | — | task-476 |
| Application mobile : session, stockage et écran protégés | ❌ Abandonnée (décision humaine du 2026-12-13) | — | task-477 |

**Couverture EPIC consolidée : 1 feature livrée sur 11**, en attente de validation.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v0.1 — Un courrier part une seule fois, même quand l'enregistrement de la trace est saturé ou que l'écran est fermé
  juste après l'envoi ; un annule-et-remplace dit s'il n'a pas pu marquer le message d'origine. Une synchronisation ne
  perd plus un message arrivé pendant qu'elle tourne, et un dossier recréé ne montre plus l'ancien contenu (task-473).

### Conformité réglementaire

- v0.1 — Dans une boîte partagée, l'envoi d'un délégataire est tracé à son nom et le titulaire le retrouve dans
  « Envoyés » (task-473).

### Sécurité

- v0.1 — Une synchronisation arrêtée ne bloque plus la boîte, et deux synchronisations ne peuvent plus se gêner
  (task-473).

### Technique / observabilité (sans impact utilisateur direct)

- v0.1 — Contacts créés depuis les documents dédoublonnés et protégés contre les créations simultanées ; échéances
  internes en temps universel, heures affichées à l'heure de Paris (task-473).

---

*Document vivant maintenu par la forge (/tech-writer) à partir des task files de l'EPIC E025.*
