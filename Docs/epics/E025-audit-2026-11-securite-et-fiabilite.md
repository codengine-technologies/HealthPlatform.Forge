# E025 — Audit 2026-11 : sécurité et fiabilité

> **Statut** : 🟡 En cours — 11 features livrées, 1 prête à valider (task-638), 1 abandonnée.
> **Modèle** : task-driven
> **Version** : 0.15
> **Auteur** : PO forge (audit du 2026-11-12/13)
> **Audience** : PO, médecins, secrétaires médicales, direction, conformité
> **Dernière mise à jour** : 2026-12-30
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
- [État de couverture (2026-12-30)](#état-de-couverture-2026-12-30)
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
| L'anomalie du laboratoire n'est jamais perdue | Voir toujours un résultat que le laboratoire a signalé anormal, sur le web comme sur le mobile ; ne plus voir une valeur que le laboratoire a corrigée ou retirée ; savoir qu'une panne est une panne, jamais « rien à signaler » | task-467, task-537 | ✅ Livrée |
| Un résultat sans patient sûr reste visible | Voir dans « Résultats anormaux » un résultat signalé même quand son document n'est rattaché à aucun patient, avec la mention « Patient non rattaché » et le nom écrit sur le document ; ouvrir le message depuis cette ligne pour le rattacher vous-même | task-638 | 🟡 Livrée, en attente de validation |
| Chaque document au bon patient | Trouver un compte rendu, son PDF et l'identité affichée toujours rattachés au bon patient ; le rattachement automatique n'a lieu que sur une identité sûre, et le doute part en intégration manuelle | task-468 | ✅ Livrée |
| Une rédaction sans script | Citer un message reçu, reprendre un brouillon, utiliser un modèle ou une signature sans qu'aucun contenu venu d'ailleurs ne puisse agir dans la rédaction | task-469 | ✅ Livrée |
| Pièces jointes et contenus distants maîtrisés | Ouvrir une pièce jointe ou un message sans qu'il s'exécute dans l'application ni charge une ressource distante sans votre geste | task-470 | ✅ Livrée |
| Un accès à la messagerie réservé et des journaux sans donnée de santé | Compter sur un accès ouvert seulement à votre session, refermé dès qu'elle tombe, et sur des journaux techniques qui ne contiennent aucune donnée de santé | task-471, task-541 | ✅ Livrée |
| Boîte partagée : chaque acte à son auteur | Dans une boîte partagée, garder pour vous ce qui vous appartient, et lire un journal d'audit complet où chaque acte porte le nom de la personne qui l'a fait | task-472 | ✅ Livrée |
| Un courrier jamais envoyé deux fois, une synchronisation qui ne perd rien | Envoyer un courrier qui part une seule fois, même quand l'enregistrement de la trace est momentanément saturé ; retrouver tous ses messages après une synchronisation, y compris ceux arrivés pendant ; lire les heures à l'heure de Paris dans un accusé de lecture, un export et la vue « aujourd'hui » | task-473 | ✅ Livrée |
| Des saisies bornées et des erreurs claires | Recevoir un message d'erreur compréhensible, sans détail technique ; utiliser un assistant qui ne prend jamais le contenu d'un mail pour une consigne | task-474 | ✅ Livrée |
| Application mobile : une liste fidèle, une panne visible | Voir sur le téléphone la liste du dossier et de la boîte choisis, même sur un réseau instable ; voir une panne comme une panne ; ne jamais voir une action perdue ou appliquée ailleurs | task-476 | ✅ Livrée |
| Une recherche de patients qui ne se bloque jamais | Chercher un patient par son nom : la recherche attend deux lettres, sans message d'erreur, et une panne n'empêche jamais la recherche suivante | task-538 | ✅ Livrée |
| Plus aucune page de diagnostic exposée | Compter sur une messagerie qui n'offre plus de page de diagnostic capable de montrer des documents médicaux, ni sur le serveur ni dans l'application de gestion | task-530 | ✅ Livrée |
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

La première livrée porte sur l'envoi et la synchronisation (task-473) ; la deuxième garantit qu'un résultat anormal n'est jamais perdu (task-467) ; la troisième range chaque compte rendu dans la fiche du bon patient (task-468) ; la quatrième empêche tout contenu venu d'ailleurs d'agir dans la rédaction (task-469) ; la cinquième retire du serveur les pages de diagnostic (task-530) ; la sixième réserve l'accès aux seules applications de la messagerie, referme le temps réel à la fin de la session, et retire des journaux toute adresse et toute donnée de santé (task-471) ; la septième borne les saisies, rend des erreurs claires et tient l'assistant à l'écart des consignes cachées dans un mail (task-474) ; la huitième rend l'application mobile fidèle à ce qui existe, même sur un réseau instable (task-476) ; la neuvième donne à chaque personne d'une boîte partagée son propre accès, et à chaque acte sa trace exacte (task-472) ; la dixième rend la recherche de patients fiable sur le web comme sur le mobile : elle attend deux lettres et reprend après une panne (task-538) ; la onzième montre aussi les résultats anormaux dont le patient n'est pas identifié (task-638).

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| Un envoi accepté est acquis | Dès que la messagerie a accepté un courrier, rien de ce qui suit ne le fait passer pour un échec : ni une trace d'audit momentanément impossible à écrire, ni l'abandon de l'écran, ni une panne de la base. Le courrier n'est jamais présenté comme « à renvoyer » alors qu'il est parti | ✅ Livré (task-473) |
| Un annule-et-remplace dit ce qu'il a fait | Quand le message d'origine n'a pas pu être marqué « annulé », le remplacement reste envoyé et le praticien en est averti | ✅ Livré (task-473) |
| Un geste fait hors connexion n'est pas perdu | « Lu », « non lu » et les autres marques sont rejoués jusqu'à dix fois ; le geste inverse annule celui qui était en route | ✅ Livré (task-473) |
| Une synchronisation ne supprime que ce qui a disparu | Un message arrivé pendant une synchronisation reste dans la boîte ; seul ce qui a vraiment disparu de la messagerie est retiré | ✅ Livré (task-473) |
| Un dossier recréé ne montre jamais l'ancien contenu | Quand la messagerie recrée un dossier, les anciens messages ne s'affichent plus sous les nouveaux, ni à l'ouverture d'un dossier, ni à la lecture d'un message | ✅ Livré (task-473) |
| Un contact par patient et par praticien | Les résultats d'un même patient, ou d'un même praticien, reçus en même temps créent un seul contact ; les doublons existants sont fusionnés sans perdre ce qu'une personne y avait ajouté | ✅ Livré (task-473) |
| L'heure lue est l'heure de Paris | Un accusé de lecture, un export et la vue « aujourd'hui » affichent l'heure de Paris avec son décalage | ✅ Livré (task-473) |
| L'envoi du délégataire est à son nom | Dans une boîte partagée, l'envoi fait par un délégataire est tracé à son nom, et le titulaire le retrouve dans « Envoyés » | ✅ Livré (task-473) |
| Seul le laboratoire dit qu'un résultat est anormal | Un résultat est anormal quand le laboratoire l'a signalé, quelle que soit la forme de son indication : bas, haut, critique, anormal, ou hors de l'échelle de mesure (« < », « > »). Les bornes de référence ne servent qu'à l'affichage. Le web, le mobile et l'assistant suivent la même règle | ✅ Livré (task-467) |
| Un résultat signalé n'est jamais affiché « normal » | Une valeur signalée par le laboratoire est toujours mise en évidence, même comprise dans les bornes ; une valeur hors échelle n'est pas placée sur la jauge | ✅ Livré (task-467) |
| La gravité est celle que le laboratoire a écrite | Un résultat est critique quand le laboratoire l'a marqué critique (très bas, très haut, critique), qu'il soit dans ses bornes ou en dehors. Un résultat simplement haut ou bas n'est jamais promu critique, même très loin de ses bornes. Décision de la recette humaine du 2026-12-15 ; même règle sur le web et le mobile | ✅ Livré (task-467) |
| Seule la dernière version d'un compte rendu compte | Quand le laboratoire corrige ou retire un compte rendu, l'ancienne version disparaît de la fiche patient, des résultats anormaux, des compteurs et de la liste « à acquitter » ; un compte rendu reçu deux fois ne compte qu'une fois | ✅ Livré (task-467) |
| Un résultat sans patient identifié n'est pas caché | Un résultat signalé dont le document n'est rattaché à aucun patient figure dans « Résultats anormaux », « Patient non rattaché ». Le nom écrit sur le document est affiché comme non vérifié ; ni INS, ni téléphone, ni adresse. L'application ne rattache rien à votre place | 🟡 Livré, en attente de validation (task-638) |
| Un doublon non confirmé reste visible dans les résultats anormaux | Un doublon signalé automatiquement y reste, « Doublon potentiel », tant que vous ne l'avez pas confirmé. La fiche du patient et la liste « à acquitter » ne changent pas | 🟡 Livré, en attente de validation (task-638) |
| Une panne n'est jamais « rien à signaler » | Quand les résultats ne peuvent pas être lus, le tableau de bord, la tuile et la puce affichent « Indisponible » et « Réessayer », jamais « aucun » ; un acquittement qui échoue le dit et garde la note | ✅ Livré (task-467) |
| Un PDF ne va qu'au compte rendu qu'il désigne sans ambiguïté | Un mail de laboratoire à un seul résultat et un seul PDF les associe ; à plusieurs résultats, un PDF ne rejoint que le compte rendu dont il porte le nom sans ambiguïté. Sinon il reste une pièce jointe du message | ✅ Livré (task-468) |
| Une date douteuse est absente plutôt que fausse | Les dates des comptes rendus de laboratoire sont lues dans tous les formats usuels ; une année impossible donne une date absente, jamais une date inventée | ✅ Livré (task-468) |
| Le rattachement automatique exige une identité sûre | Un document n'est rangé seul dans une fiche que si son INS est valide et que ses traits concordent avec la fiche ; sinon il part dans « à intégrer ». Aucune fiche n'est créée sur une identité douteuse | ✅ Livré (task-468) |
| Jamais de date de naissance déduite de l'INS | La confirmation d'identité avant envoi lit la date de naissance de la fiche patient ; sans fiche, aucune date n'est affichée. Un INS né en Corse (2A, 2B) est reconnu valide | ✅ Livré (task-468) |
| Le rattachement manuel est imputé à son auteur | Dans une boîte partagée, la personne qui intègre un document à une fiche est tracée à son nom ; un document rangé par son INS ne peut pas être déplacé ni détaché à la main | ✅ Livré (task-468) |
| Une citation montre le texte, jamais du code | Répondre ou transférer un message cite le nom de l'expéditeur et un corps en texte tels qu'ils sont écrits ; seul un corps mis en forme et déjà nettoyé par le serveur est cité comme tel | ✅ Livré (task-469) |
| Brouillons, modèles et signatures sont nettoyés | Tout contenu mis en forme qu'une personne de la boîte enregistre est débarrassé de ce qui pourrait agir, à l'enregistrement comme à la relecture, y compris pour ce qui était déjà enregistré ; un modèle ou une signature sans nom ou trop long est refusé avec un message clair | ✅ Livré (task-469) |
| La rédaction mobile n'applique que ce qui lui appartient | Un brouillon ou une signature qui arrive en retard pour une rédaction déjà fermée est ignoré ; après un changement de boîte, seuls les favoris de la nouvelle boîte sont proposés | ✅ Livré (task-469) |
| Seule une application de la messagerie ouvre l'accès | Le serveur n'accepte qu'une connexion émise pour lui, par une application de la messagerie (web, mobile, assistant) ; une connexion émise pour un autre service est refusée. Le serveur ne démarre pas en production si ce contrôle n'est pas configuré | ✅ Livré (task-471) |
| Le temps réel suit la session | L'arrivée en temps réel des messages s'arrête dès que l'accès à la boîte tombe, qu'il ne peut plus être vérifié ou que la connexion expire ; sur le mobile, elle reprend seule avec la connexion renouvelée | ✅ Livré (task-471) |
| Aucune adresse ni donnée de santé dans les journaux | Les journaux techniques ne contiennent ni INS, ni adresse de patient ou de destinataire, ni adresse de boîte en clair : une boîte y figure sous un pseudonyme, un envoi par le nombre et les domaines de ses destinataires | ✅ Livré (task-471) |
| Aucune page de diagnostic sur le serveur | Le serveur de messagerie n'offre plus aucune page de diagnostic : ni recherche d'essai sur les documents, ni état des index, ni recalcul de résumé. Une telle adresse répond « introuvable », même à une personne connectée | ✅ Livré (task-530) |
| Une adresse d'envoi est une adresse, rien d'autre | Une adresse, une copie ou un nom qui cache une ligne d'en-tête est refusé avec un message clair ; un courrier part toujours avec un seul expéditeur, celui de la boîte, sous le nom que donne la messagerie | ✅ Livré (task-474) |
| Un contact se relit tel qu'il a été saisi | « D'Artagnan » ou une note « TA <120 et FC >60 » se relisent et se retrouvent intacts ; les contacts déjà enregistrés sous une forme altérée sont rétablis | ✅ Livré (task-474) |
| Une demande trop grande est refusée, jamais subie | Une page, une liste de messages ou un fichier de contacts au-delà des limites est refusé avec un message clair, au lieu de ralentir ou de bloquer la messagerie | ✅ Livré (task-474) |
| Une erreur se comprend sans rien révéler | Un échec d'envoi, une messagerie indisponible ou un message introuvable donnent un message clair, sans texte technique, sans nom de dossier ni de fichier ; un brouillon qui n'est pas parti affiche un motif lisible | ✅ Livré (task-474) |
| Seuls vos dossiers sont accessibles | Un dossier qui n'appartient pas à votre boîte répond « introuvable », en lecture, en écriture comme à l'export | ✅ Livré (task-474) |
| Un mail ne donne jamais d'ordre à l'assistant | Le contenu d'un mail est lu par l'assistant comme un document, jamais comme une consigne ; une conversation porte sur 50 messages au plus, et l'assistant dit en clair quand des messages n'ont pas pu être pris en compte | ✅ Livré (task-474) |
| Revenir de la recherche rend la boîte entière | Sur le mobile, une recherche a sa propre liste : en revenir rend la boîte de réception avec son dossier, ses messages et sa position, et la suite se charge au défilement | ✅ Livré (task-476) |
| Une réponse n'est appliquée qu'à ce qui est encore affiché | Sur le mobile, une liste arrivée en retard pour un dossier, une boîte, une recherche ou une conversation de l'assistant déjà quittés est ignorée ; deux changements de dossier rapides affichent toujours le dossier choisi | ✅ Livré (task-476) |
| Une panne s'affiche « Indisponible — Réessayer » | Sur le mobile, la fiche patient et la recherche de patients disent qu'elles n'ont pas pu lire, au lieu d'afficher « aucun document » ; la recherche de patients refonctionne après une erreur | ✅ Livré (task-476) |
| Le temps réel reprend au retour dans l'application | Au retour au premier plan ou après une coupure, l'arrivée en temps réel reprend et le dossier affiché est relu, sans perdre le filtre, la portée ni les messages déjà chargés | ✅ Livré (task-476) |
| Une action n'est ni perdue ni appliquée ailleurs | Marquer lu, accuser lecture ou étiqueter aboutit même si l'on quitte l'écran, et un échec le dit ; une suppression qui échoue fait revenir le message, une annulation le remet dans son dossier d'origine ; un message écrit hors connexion n'est pas parti et peut être renvoyé | ✅ Livré (task-476) |
| Chaque personne a son propre accès à une boîte partagée | Le travail de fond de la messagerie (synchronisation) se fait, pour chaque personne, avec sa propre connexion. Quand l'accès d'une personne est retiré ou suspendu, ou qu'elle ferme sa dernière session sur la boîte, sa synchronisation s'arrête et ses connexions se ferment ; celles des autres personnes continuent. Changer de boîte dans un onglet n'arrête rien tant que la personne lit encore la boîte ailleurs | ✅ Livré (task-472) |
| Les préférences de notification sont celles de chacun | Dans une boîte partagée, chaque personne reçoit ou non les avis « nouveau message » et « résultat anormal » selon ses propres préférences, sur le web comme sur le mobile ; ce qu'une autre personne a coupé ne la concerne pas | ✅ Livré (task-472) |
| Réglages et signatures appartiennent à la personne | Les réglages et les signatures lus ou enregistrés sont toujours ceux de la personne connectée, jamais ceux de la boîte ni d'une autre personne | ✅ Livré (task-472) |
| Aucune trace d'audit n'est perdue | Une trace qui ne peut pas être enregistrée est mise de côté pour être relue, jamais effacée, et n'emporte pas les autres traces avec elle ; une panne passagère retarde l'enregistrement sans rien perdre | ✅ Livré (task-472) |
| Chaque acte nomme son objet et son auteur réel | La consultation d'une fiche patient est tracée avec l'INS et le nom du patient ; l'arrivée et le traitement automatiques des messages sont tracés comme des actes du système, jamais au nom d'une personne | ✅ Livré (task-472) |
| Une recherche de patients ou de contacts lit ce qui est tapé | Les caractères spéciaux sont cherchés tels quels ; une recherche demande au moins deux caractères et rend cinquante résultats au plus ; chaque recherche de patients est tracée, sans les lettres tapées | ✅ Livré (task-472) |
| Le journal d'audit se lit par période et se garde dix ans | Une lecture du journal porte sur 92 jours au plus ; les traces d'accès aux données de santé sont conservées dix ans au moins, quel que soit le réglage | ✅ Livré (task-472) |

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

## État de couverture (2026-12-30)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| L'anomalie du laboratoire n'est jamais perdue | ✅ Livrée | Serveur de messagerie, application web et application mobile ; parcours rejoués sur le web et le mobile, et chaque nuit sur les suites complètes | task-467, task-537 |
| Un résultat sans patient sûr reste visible | 🟡 Livrée, en attente de validation | Serveur de messagerie, application web et application mobile ; parcours « résultat critique sans patient rattaché » rejoué sur le web et le mobile | task-638 |
| Chaque document au bon patient | ✅ Livrée | Serveur de messagerie, application web et application mobile ; parcours rejoué sur le web et le mobile | task-468 |
| Une rédaction sans script | ✅ Livrée | Serveur de messagerie et application mobile ; parcours rejoué sur le web et le mobile | task-469 |
| Pièces jointes et contenus distants maîtrisés | ✅ Livrée | Serveur de messagerie, application web et application mobile ; parcours « images distantes » et « PDF d'un document médical » rejoués sur le web et le mobile. Trois réglages à confirmer au merge : taille maximale d'un corps, liens retirés des signatures et modèles, taille du mode document médical | task-470 |
| Un accès à la messagerie réservé et des journaux sans donnée de santé | ✅ Livrée | Serveur de messagerie et application mobile ; parcours rejoués sur le web et le mobile. Mise en production subordonnée au réglage des paramètres de connexion par l'exploitation. Contrôle nocturne « une seule session de messagerie par médecin » remis d'aplomb sur le web | task-471, task-541 |
| Boîte partagée : chaque acte à son auteur | ✅ Livrée | Serveur de messagerie, pour les deux applications ; socle rejoué sur le web et le mobile. Les deux applications attendent désormais deux lettres avant de chercher un patient | task-472 |
| Un courrier jamais envoyé deux fois, une synchronisation qui ne perd rien | ✅ Livrée | Serveur de messagerie, pour les deux applications ; parcours rejoués sur le web et le mobile | task-473 |
| Des saisies bornées et des erreurs claires | ✅ Livrée | Serveur de messagerie, pour les deux applications ; parcours rejoués sur le web et le mobile | task-474 |
| Application mobile : une liste fidèle, une panne visible | ✅ Livrée | Application mobile ; parcours « rechercher puis revenir » rejoué sur le mobile, socle rejoué sur le web et le mobile | task-476 |
| Une recherche de patients qui ne se bloque jamais | ✅ Livrée | Application web et application mobile ; parcours « recherche de patients à deux lettres » rejoué sur le web et le mobile | task-538 |
| Plus aucune page de diagnostic exposée | ✅ Livrée | Serveur de messagerie ; parcours rejoués sur le web et le mobile. L'application de gestion reste à mettre à niveau par une task séparée | task-530 |
| Application mobile : session, stockage et écran protégés | ❌ Abandonnée (décision humaine du 2026-12-13) | — | task-477 |

**Couverture EPIC consolidée : 11 features livrées sur 13**, 1 en attente de validation, 1 abandonnée.

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- v0.1 — Un courrier part une seule fois, même quand l'enregistrement de la trace est saturé ou que l'écran est fermé
  juste après l'envoi ; un annule-et-remplace dit s'il n'a pas pu marquer le message d'origine. Une synchronisation ne
  perd plus un message arrivé pendant qu'elle tourne, et un dossier recréé ne montre plus l'ancien contenu (task-473).
- v0.2 — Un résultat que le laboratoire a signalé anormal est toujours vu, sur le web comme sur le mobile, y compris
  une valeur hors de l'échelle de mesure ; une version corrigée ou retirée par le laboratoire ne reste plus affichée ;
  une panne s'affiche comme une panne, jamais comme « rien à signaler » (task-467).
- v0.3 — Un mail de laboratoire qui concerne deux patients range chaque compte rendu et son PDF dans la bonne fiche ;
  une date de compte rendu écrite à l'envers n'est plus mal lue ; la confirmation d'identité avant envoi ne montre plus
  de date de naissance inventée, et un patient né en Corse n'est plus refusé (task-468).
- v0.4 — Répondre ou transférer un message cite son texte tel quel ; une signature peut être enregistrée avec son seul
  nom ; sur mobile, rouvrir un brouillon ou changer de boîte ne mélange plus deux rédactions (task-469).
- v0.7 — Un contact se relit tel qu'il a été saisi, apostrophes et signes compris ; une erreur d'envoi ou de
  messagerie s'affiche en clair, et un brouillon qui n'est pas parti dit pourquoi ; une conversation avec l'assistant
  dit quand des messages n'ont pas pu être pris en compte (task-474).
- v0.8 — Sur le mobile, revenir d'une recherche rend la boîte de réception entière ; la liste affichée est toujours
  celle du dossier et de la boîte choisis, même sur un réseau instable ; une fiche patient ou une recherche de patients
  en panne dit « Indisponible — Réessayer » ; un message écrit hors connexion n'est pas parti et se renvoie (task-476).
- v0.9 — Dans une boîte partagée, chaque personne reçoit les avis selon ses propres préférences, retrouve ses propres
  réglages et signatures, et un changement de boîte dans un onglet n'arrête plus la synchronisation qu'elle garde
  ouverte ailleurs ; une recherche de patients ou de contacts lit les caractères spéciaux tels quels (task-472).
- v0.11 — Sur le web comme sur le mobile, la recherche de patients attend deux lettres et le dit, sans message
  d'erreur ; une recherche en panne affiche « Indisponible » sur le mobile, et la recherche suivante repart toujours
  (task-538).
- v0.15 — Le tableau de bord montre aussi les résultats anormaux dont le document n'est rattaché à aucun patient, avec
  la mention « Patient non rattaché ». Un doublon non confirmé y reste, « Doublon potentiel ». Sur le web, « Voir les
  détails » ouvre désormais le message (task-638).

### Conformité réglementaire

- v0.1 — Dans une boîte partagée, l'envoi d'un délégataire est tracé à son nom et le titulaire le retrouve dans
  « Envoyés » (task-473).
- v0.3 — Identitovigilance : un document n'est rattaché automatiquement que sur une INS valide et des traits
  concordants ; le doute va à l'intégration manuelle, imputée à la personne qui l'a faite (task-468).
- v0.9 — Traçabilité (règle de la boîte partagée) : chaque acte porte son auteur réel et son objet — patient d'une
  fiche consultée, recherche de patients —, l'arrivée automatique des messages est un acte du système, aucune trace
  n'est perdue, et les traces d'accès aux données de santé sont gardées dix ans au moins (task-472).

### Sécurité

- v0.1 — Une synchronisation arrêtée ne bloque plus la boîte, et deux synchronisations ne peuvent plus se gêner
  (task-473).
- v0.2 — Le tableau des résultats anormaux non lus présente chaque patient sous sa propre identité, même quand
  un message porte les documents de plusieurs patients, et les résultats critiques passent en premier (task-467).
- v0.4 — Aucun contenu venu d'un mail reçu ou d'une autre personne de la boîte (citation, brouillon, modèle, signature)
  ne peut plus agir dans la rédaction ; l'application mobile n'accepte plus de code ajouté ni d'appel vers un serveur
  inconnu (task-469).
- v0.5 — Le serveur de messagerie n'offre plus de page de diagnostic : plus aucune adresse ne peut montrer des
  documents médicaux ou l'identité d'un patient hors des écrans prévus, ni être utilisée sans trace dans une boîte
  partagée (task-530).
- v0.6 — Le serveur n'accepte plus qu'une connexion émise pour lui, par une application de la messagerie ; le temps
  réel se referme dès que l'accès tombe ou que la connexion expire ; les journaux ne contiennent plus aucune adresse
  ni INS, y compris dans les messages d'erreur ; l'adresse réelle de l'appelant n'est plus falsifiable derrière le
  proxy (task-471).
- v0.7 — Une adresse ne peut plus cacher un second expéditeur ni un en-tête ; un dossier hors de la boîte reste
  inaccessible ; les messages d'erreur ne révèlent plus de texte technique, de dossier ni de fichier ; le contenu d'un
  mail ne peut plus donner d'ordre à l'assistant (task-474).
- v0.9 — Retirer l'accès d'une personne à une boîte partagée ferme ses seules connexions, ouvertes avec sa propre
  identité, et arrête la synchronisation qu'elle avait lancée ; la recherche de patients ne peut plus rendre la base
  entière (task-472).
- v0.10 — Une pièce jointe ou un message ne peut plus s'exécuter dans l'application : un fichier d'un type inattendu
  est proposé au téléchargement, jamais affiché, et le PDF d'un document médical est toujours le bon, même si une
  autre pièce porte son nom. Aucune image ou ressource distante ne se charge avant « Afficher les images », même
  déguisée. Une pièce qui annonce une taille démesurée ne fait plus tomber le serveur. Un lien de mail ou de
  l'assistant s'ouvre hors de l'application, adresse visible, et un export ne peut plus déclencher de formule dans un
  tableur (task-470).

### Technique / observabilité (sans impact utilisateur direct)

- v0.1 — Contacts créés depuis les documents dédoublonnés et protégés contre les créations simultanées ; échéances
  internes en temps universel, heures affichées à l'heure de Paris (task-473).
- v0.2 — Un code de laboratoire inconnu est compté par une mesure technique, sans aucune donnée de santé, pour
  repérer un émetteur qui utilise un code nouveau (task-467).
- v0.5 — L'application de gestion doit encore être mise à niveau : sa page de gestion appelle des adresses retirées
  et affiche une erreur, en attendant une task séparée (task-530).
- v0.6 — Sur le mobile, le temps réel se rouvre de lui-même avec la connexion renouvelée, sans recharger l'écran
  (task-471).
- v0.7 — Pages, listes et import de contacts bornés, pour qu'une demande démesurée ne pèse plus sur le serveur
  (task-474).
- v0.13 — Le contrôle nocturne des parcours « résultats anormaux » et « biologie à acquitter » ne dépend plus de
  l'ordre des tests : chaque parcours prépare lui-même ce qu'il vérifie, et le nombre attendu est celui qu'annonce le
  serveur. Les patients fictifs des données de test portent une identité nationale valide (task-537).
- v0.14 — Le contrôle nocturne qui vérifie qu'une navigation dans Weda n'ouvre qu'une seule session de messagerie relit
  de nouveau la session du médecin, attachée à sa personne depuis la v0.6 (task-471) ; aucun changement pour le praticien (task-541).

---

*Document vivant maintenu par la forge (/tech-writer) à partir des task files de l'EPIC E025.*
