# Analyse design et UX — charge visuelle de la vue email (2026-12-17)

> **Question posée** : la vue email affiche beaucoup d'informations à l'écran. Comment la décharger visuellement ?
> **Périmètre** : la lecture d'un message et la liste qui la côtoie, sur `client-angular` (`libs/mss/src/features/mail`) et sur `client-mobile` (`src/app/features/mail`). Le tableau de bord, la rédaction, la recherche et les écrans patient sont hors périmètre.
> **Versions lues** : `client-angular` sur `feature/nova-mss-weda-integration`, `client-mobile` sur `develop`, le 2026-12-17.
> **Méthode** : lecture des gabarits et des styles, et comptage de ce que chaque zone peut afficher. Aucun code n'a été exécuté ni modifié.
> **Limite** : l'écran n'a pas été vu en fonctionnement. Le serveur Playwright n'était pas joignable, et les captures web du dépôt datent d'avril et mai 2026, avant le panneau latéral. Les largeurs viennent des styles. Les hauteurs et le nombre d'éléments réellement visibles restent à mesurer sur trois messages de référence (§ 6) avant de décider.

---

## 1. Synthèse

La vue n'a pas un problème de densité. Elle a un problème de **répétition** et de **hiérarchie**.

1. **Un même fait est dit jusqu'à cinq fois.** L'état de traitement d'un message figure dans la barre d'actions, dans une ligne de texte, dans une puce, dans l'anneau du panneau et dans un second bouton en bas du panneau. Les étiquettes, les pièces jointes, le doublon, le patient et le nombre d'anomalies sont tous dits deux à trois fois.
2. **Tout est au même niveau.** L'en-tête peut empiler sept rangées avant le contenu. La barre d'actions porte jusqu'à neuf commandes de trois natures différentes. Le panneau latéral ouvre ses cinq sections en même temps, chacune dans une carte.
3. **Le panneau se rouvre à chaque message.** Sur grand écran, l'écran compte alors quatre colonnes, et masquer le panneau ne vaut que pour le message en cours.
4. **La couleur sert à tout.** Étiquettes, alertes, doublon, patient, urgence et biologie utilisent des fonds colorés. L'alerte ne ressort plus.
5. **Sur mobile, le message arrive après son traitement.** Jusqu'à huit blocs précèdent l'objet et l'expéditeur.

La voie proposée : **un fait, un endroit**. Retirer les répétitions libère l'en-tête sans rien cacher au médecin. Viennent ensuite le panneau qui se souvient de son état, la barre d'actions réduite, puis la ligne de liste et l'ordre de l'écran mobile.

Le premier lot ne fait que retirer : il n'ajoute aucun composant.

---

## 2. Ce que l'écran affiche aujourd'hui

### 2.1 Les colonnes (web)

| Colonne | Largeur | Source |
|---|---|---|
| Dossiers et étiquettes | 240 px, redimensionnable | `mss-mail.component.scss` |
| Liste des messages | 380 px (300 au moins) | `mss-mail.component.scss` |
| Lecture | le reste | — |
| Panneau « Actions & dossier » | 320 px déplié, 48 px en rail | `mail-side-panel.component.scss` |

Le panneau passe en rail quand la lecture et le panneau réunis font moins de 1 000 px (`NARROW_READING_WIDTH_PX`). Sur un écran de 1 920 px, les quatre colonnes sont donc visibles, et la lecture garde environ 900 px. Sur un portable de 1 440 px, le panneau est en rail.

### 2.2 L'en-tête du message (web)

Fichier : `mail-detail.component.html`, lignes 8 à 459.

| Rangée | Contenu | Condition |
|---|---|---|
| 1 | Objet, badge de version, barre d'actions | toujours |
| 2 | « Version précédente », nom et adresse de l'expéditeur, flèche, destinataires, Cc, date | toujours |
| 3 | « Envoyé par … pour le compte de … » | délégation |
| 4 | « Vous avez répondu à ce message le … » | message répondu |
| 5 | « Traité par … le … — … » | message traité |
| 6 | « À traiter par … — attribué par … le … » | message attribué |
| 7 | Puces : acquittement, pièces jointes, une puce par étiquette, doublon | selon le message |

La barre d'actions de la rangée 1 porte jusqu'à neuf commandes :

| Commande | Forme | Nature |
|---|---|---|
| « À traiter par… » | liste déroulante | travail |
| « Traité » ou « À traiter » | icône et libellé | travail |
| Répondre | icône | message |
| Répondre à tous | icône | message |
| Transférer | icône | message |
| « Conversation » | icône et libellé | affichage |
| Imprimer | icône | message |
| Synthèse IA | icône | affichage |
| Plus d'actions | icône | menu de 7 entrées |

### 2.3 Les bandeaux au-dessus du contenu (web)

Cinq bandeaux peuvent s'empiler entre l'en-tête et le corps : échec de chargement, demande d'accusé de lecture, résultat de l'accusé, demande de suppression, demande de suppression traitée. Le bandeau de suppression porte trois lignes d'explication, une ligne par document et deux boutons par document.

### 2.4 Le corps (web)

Pour un compte rendu de biologie, avant la première valeur :

- la rangée d'onglets, avec « ✓ Rattaché » et « N anomalies » dans l'onglet ;
- la barre de la biologie : « N analyses », le nombre d'anomalies, « Hors norme », « Tout déplier » ;
- le libellé du patient ;
- l'avis « Résultats partiels », s'il y a lieu ;
- l'en-tête de chaque section, avec son nombre de valeurs et son nombre d'anomalies.

Toutes les sections sont dépliées à l'ouverture (`expandedByDefault`).

### 2.5 Le panneau « Actions & dossier » (web)

Cinq sections, toutes ouvertes, chacune dans une carte blanche à bordure sur fond gris :

| Section | Contenu |
|---|---|
| Traitement | grand anneau, étapes datées et imputées, ancienneté, note ; puis le panneau d'acquittement : titre, pastille d'état, dernière action, trois libellés de groupe, cinq boutons |
| Doublon | titre, pastille, texte d'aide, une carte par document avec trois boutons |
| Patient | badge « PATIENT », bandeau de rattachement en attente, rattachement manuel, carte du dossier Weda, bouton d'import |
| Pièces jointes | titre avec le nombre, une ligne par pièce : icône, nom, taille, badge « Document médical », téléchargement |
| Étiquettes | un second bouton « Marquer traité », les étiquettes, le bouton d'ajout |

Les cartes de document, de patient et de pièce jointe sont elles-mêmes des cartes dans la carte de leur section.

### 2.6 La ligne de la liste (web)

Fichier : `mail-header.component.html`. Une ligne peut compter cinq rangées :

| Rangée | Contenu possible |
|---|---|
| Type | Brouillon ou Envoyé, type de document, version, DOUBLON, badge d'acquittement, anomalie atténuée, REMPLACÉ, SUPPRESSION DEMANDÉE, répondu, pièces jointes, attente patient ou confrère, ancienneté, initiales de la personne, Traité, date — puis cinq actions au survol |
| Objet | [ANNULÉ], objet, indicateur de fil, date du document |
| Patient | rattachement en attente, nom, âge, sexe |
| Biologie | tableau de deux valeurs, « + N » |
| Urgence | explication sur fond coloré, bordure à gauche |

La rangée « Type » peut donc porter quatorze marqueurs. Sur la capture d'avril 2026 (`Docs/epics/img/Bal.png`), une ligne de biologie fait entre 130 et 190 px de haut, et la liste montre quatre à cinq messages par écran.

Le réglage « densité d'affichage » existe dans les paramètres (`displayDensity`, Normal ou Compact). Aucun composant ne le lit en dehors de l'écran de réglages : la recherche de `displayDensity` dans `libs/mss/src` ne rend que le modèle et les paramètres. **Le réglage est sans effet.**

### 2.7 L'écran mobile

Fichier : `mail-detail.component.html` de `client-mobile`. Ordre des blocs, de haut en bas :

1. anneau de traitement, étapes, panneau d'acquittement (un par compte rendu) ;
2. demande d'accusé de lecture ;
3. « Vous avez répondu… » ;
4. « Voir en conversation » ;
5. état de traitement et bouton « Traité » ;
6. attribution et sélecteur « À traiter par » ;
7. bandeau « Document non rattaché » ;
8. rattachement manuel ;
9. **objet, expéditeur, date, destinataires** ;
10. bandeau patient ;
11. étiquettes et ajout ;
12. puces d'état (Biologie, À rattacher, Marqué, Non lu) ;
13. « Synthèse IA », « Poser une question à l'IA » ;
14. corps, puis pièces jointes.

Sur un écran de 844 px, un compte rendu à acquitter peut s'ouvrir sans que l'objet ni l'expéditeur soient à l'écran.

Sur le web, l'anneau a quitté l'en-tête le 2026-11-27 parce qu'il « alourdissait la tête du message » (commentaire de task-497). Sur mobile, il y est resté.

---

## 3. Constats

### C1 — Un même fait est dit plusieurs fois (cause principale)

| Fait | Où il est dit dans la vue du message (web) | Fois |
|---|---|---|
| Traité ou à traiter | bouton de la barre ; ligne « Traité par… » ; puce « Acquittement à traiter » ; anneau et étapes ; second bouton dans « Étiquettes » ; pastille du rail | 5 à 6 |
| Attribution | liste déroulante (elle montre la personne) ; ligne « À traiter par… » ; étape de l'anneau | 3 |
| Acquittement à faire | puce ; titre du panneau d'acquittement ; pastille d'état ; anneau | 4 |
| Anomalies de biologie | onglet ; barre de la biologie ; en-tête de chaque section ; lignes en couleur | 4 |
| Pièces jointes | puce ; titre de section avec le nombre ; compteur du rail ; onglets du corps pour les documents médicaux | 3 à 4 |
| Étiquettes | puces de l'en-tête ; section du panneau | 2 |
| Doublon | puce ; titre de section ; pastille « À vérifier » | 3 |
| Patient | libellé dans la biologie ; carte du panneau ; badge « PATIENT » | 2 à 3 |

La ligne de liste sélectionnée, à gauche, redit en plus l'anneau, le patient, les valeurs anormales et l'urgence.

Chaque répétition a été ajoutée par une task différente (364, 454, 457, 459, 497, 013), chacune pour une bonne raison. Aucune n'a retiré ce que la suivante rendait inutile. Les puces de task-364 résumaient un panneau qui pouvait être fermé ; depuis, le rail porte les mêmes signaux, et le panneau se rouvre à chaque message.

### C2 — L'en-tête n'a pas de hiérarchie

- Les rangées 3 à 6 sont des phrases complètes, de même taille (12 ou 13 px) et de même poids. Aucune n'est plus importante que les autres à l'œil.
- La rangée 2 montre le nom **et** l'adresse de l'expéditeur, puis tous les destinataires et les copies. Pour un message reçu dans sa propre boîte, « à moi » est connu d'avance.
- La barre mélange trois natures de commandes sans les séparer. Trois commandes ont un libellé, six n'en ont pas, sans règle visible.
- Le bouton libellé « À traiter », affiché quand le message est traité, se lit comme un état alors que c'est une action (« Remettre à traiter »).
- Répondre, Répondre à tous et Transférer utilisent des icônes d'import, de groupe et d'export. Ce ne sont pas les icônes que les messageries ont rendues familières.

### C3 — Le panneau se rouvre à chaque message et ouvre tout

- `MailSidePanelComponent` redéplie le panneau à chaque changement de message (`expanded.set(!narrow)` sur `resetKey`). Le choix de la personne ne tient que pour un message.
- Les cinq sections sont ouvertes ensemble, qu'elles demandent une action ou non. Un patient déjà rattaché et deux pièces jointes prennent autant de place qu'un acquittement en attente.
- Le titre « Actions & dossier » couvre cinq natures de contenu : un historique (les étapes), une décision (l'acquittement, le doublon), une référence (le patient), du contenu (les pièces jointes) et du classement (les étiquettes).
- Les cartes dans des cartes ajoutent des bordures et des fonds sans ajouter d'information.

### C4 — Le panneau d'acquittement présente cinq choix au même poids

Cinq boutons, trois libellés de groupe, un titre, une pastille et la dernière action tiennent dans 320 px. Le geste le plus fréquent (« Pris connaissance », puis « Marquer comme résolu ») n'est pas distingué des suites plus rares (rappel, convocation, adressage).

### C5 — La prose explicative est affichée en permanence

Le bandeau de suppression, l'aide du doublon, l'avis « avant le début du suivi » et le bandeau de rattachement expliquent leur règle en deux ou trois lignes, à chaque affichage. Un médecin qui a lu l'explication une fois la relit ensuite sans besoin.

Le bandeau « Demande de suppression traitée » est un état passé. Il occupe pourtant la même place qu'une alerte.

### C6 — La couleur ne distingue plus l'alerte

Fonds colorés présents dans la même vue : étiquettes (couleur libre, fond plein), puce d'acquittement, puce de doublon, badge patient, panneau d'acquittement, pastilles d'état, lignes de biologie, bandeau d'urgence de la liste, badges en capitales de la liste. Une valeur critique partage son rouge ou son orange avec une étiquette « Important ».

### C7 — La ligne de liste porte le détail du message

Le tableau de biologie et l'explication d'urgence font de la ligne un résumé du message. C'est utile pour trier sans ouvrir. Mais quand le message est ouvert à droite, ces rangées répètent ce que la lecture montre, et elles réduisent le nombre de messages visibles.

### C8 — Sur mobile, le traitement passe avant le message

Voir § 2.7. S'y ajoutent deux doublons : les puces d'état répètent l'anneau et le bandeau, et les deux boutons d'IA occupent une rangée entière au-dessus du corps de chaque message.

---

## 4. Principes proposés

1. **Un fait, un endroit.** Dans la vue du message, chaque fait a une place, et une seule.
2. **Le contenu d'abord.** Au repos, l'en-tête tient en deux rangées, plus une rangée d'état quand le message demande un geste.
3. **Trois niveaux, pas plus.** Ce qui demande un geste maintenant (une seule commande mise en avant). Ce qui situe le message (lisible d'un coup d'œil). Tout le reste (à la demande).
4. **La couleur pleine est réservée à l'alerte.** Le classement utilise un point de couleur et un contour.
5. **L'explication se demande.** Une règle s'explique derrière « En savoir plus » ou dans une infobulle.
6. **L'écran se souvient.** Un panneau fermé reste fermé, sauf si le message demande un geste.

---

## 5. Recommandations

### R1 — Une seule « ligne d'état » pour le travail (répond à C1, C2)

Remplacer les rangées 4, 5 et 6, la puce d'acquittement, la puce de doublon, le bouton « Traité » de la barre et la liste « À traiter par… » par une rangée unique, sous l'expéditeur :

```
(anneau 20 px)  À traiter par Dr Martin · J+3 · acquittement attendu        [ Acquitter ]
(anneau 20 px)  Traité par Cyril DELEGUE le 12/12 · répondu le 11/12        Remettre à traiter
```

- La phrase dit l'état, la personne et l'ancienneté. Un clic ouvre la section « Traitement » du panneau, qui garde l'historique complet.
- Une seule commande à droite : le prochain geste attendu. L'attribution se change depuis la phrase (clic sur le nom).
- La rangée est absente quand le message n'a ni suivi ni attribution.
- Le second bouton « Marquer traité » de la section « Étiquettes » est retiré.

Gain attendu sur un compte rendu à acquitter, attribué et répondu : quatre rangées et deux commandes de moins dans l'en-tête.

### R2 — Un en-tête en deux rangées (C2)

- Rangée 1 : objet et barre d'actions.
- Rangée 2 : nom de l'expéditeur, date, et « à moi » ou « à N destinataires ». Un clic déplie les adresses, les copies, la mention de délégation et le lien « Version précédente ».
- L'adresse de l'expéditeur n'est affichée au repos que si aucun nom n'est connu.
- La mention de délégation reste visible au repos quand elle existe : elle dit qui a réellement écrit (règle 14).

### R3 — Une barre d'actions de quatre commandes (C2)

| Visible | Dans « Plus d'actions » |
|---|---|
| Répondre (icône et libellé), Répondre à tous, Transférer, Plus d'actions | Voir en conversation, Imprimer, Synthèse IA, Exporter, Déplacer, Signaler, Texte brut, Supprimer |

Les commandes de travail ont quitté la barre (R1). Les icônes de réponse et de transfert reprennent les flèches courbes habituelles, que le mobile utilise déjà.

Point à trancher par l'humain : la place de « Synthèse IA ». Si elle est un axe du produit, elle garde une icône visible.

### R4 — Supprimer la rangée de puces (C1)

Une fois R1 faite, il reste les puces de pièces jointes et d'étiquettes. Deux options :

- **Recommandée** : les retirer. Le rail montre déjà l'icône des pièces jointes avec son nombre, et le panneau ouvert montre les deux sections.
- Sinon, les réduire à du texte neutre en fin de rangée 2 (« 2 pièces jointes · Bio, Urgent »), sans fond.

### R5 — Un panneau qui se souvient et n'ouvre que l'utile (C3)

- L'état déplié ou rail est retenu dans les réglages de la personne. Il ne change plus à chaque message.
- Exception : le panneau s'ouvre de lui-même quand le message demande un geste (acquittement, doublon à vérifier, rattachement en attente). La ligne d'état de R1 peut tenir ce rôle à elle seule ; dans ce cas, le panneau reste comme la personne l'a laissé.
- Les sections deviennent un accordéon. Une section qui attend un geste est ouverte. Les autres tiennent en une ligne de résumé : « Patient — REMOND Jean, rattaché », « 2 pièces jointes », « Étiquettes — Bio ».
- Les étapes de l'anneau montrent l'étape en cours, puis « Voir l'historique (N) ».
- Les cartes intérieures perdent leur bordure. Un filet sépare les sections.

### R6 — Un acquittement à deux niveaux (C4)

Mettre en avant le prochain geste de la boucle (« Pris connaissance », puis « Marquer comme résolu ») et ranger les suites plus rares sous « Autre suite… ».

Point à trancher par l'humain : c'est un geste médical. Les cinq choix au même poids sont peut-être voulus, pour ne pas orienter le médecin.

### R7 — Un seul bandeau, court (C5)

- Un seul emplacement de bandeau au-dessus du corps. S'il y en a plusieurs, le plus urgent est affiché avec « + N autres ».
- Chaque bandeau tient en une ligne : le fait, puis les boutons. L'explication passe derrière « En savoir plus ».
- « Demande de suppression traitée » quitte la zone de lecture pour l'historique de la section « Traitement ».

### R8 — Compter les anomalies une fois (C1)

Garder le nombre d'anomalies dans la barre de la biologie et la couleur des lignes. Le retirer de l'onglet et des en-têtes de section, ou n'y laisser qu'un point de couleur. « ✓ Rattaché » dans l'onglet devient une coche avec infobulle.

Point à trancher par l'humain : replier à l'ouverture les sections sans anomalie. Le gain de place est fort, mais c'est un choix clinique.

### R9 — Réserver la couleur pleine (C6)

- Étiquettes : contour neutre et point de couleur, comme le fait déjà la liste de suggestions de `mail-tag`.
- Badges de la liste en capitales (DOUBLON, REMPLACÉ, SUPPRESSION DEMANDÉE) : texte en minuscules, contour, sans fond.
- Le fond plein reste aux valeurs critiques, au retard et à l'acquittement en attente.

### R10 — Une ligne de liste en trois rangées (C7)

- Au repos : type et date, objet, patient ou expéditeur. Deux marqueurs au plus sur la rangée « Type », puis « + N ».
- Le tableau de biologie et l'explication d'urgence restent sur les messages **non traités**, parce qu'ils servent à trier. Ils disparaissent sur les messages traités et sur la ligne du message ouvert.
- Brancher le réglage « densité d'affichage », aujourd'hui sans effet : en mode compact, deux rangées, et le détail au survol.

### R11 — Mobile : le message, puis l'état, puis le corps (C8)

1. Objet, expéditeur, date.
2. La ligne d'état de R1, en une rangée.
3. Le corps.
4. Une barre fixe en bas de l'écran quand un geste est attendu (« Acquitter », « Traité »). Elle ouvre une feuille avec l'anneau, les étapes et les boutons d'acquittement.
5. Attribution, étiquettes, patient et pièces jointes dans une feuille « Détails ».
6. Les deux commandes d'IA rejoignent le menu « ⋮ » de la barre du haut.

Les puces d'état (§ 2.7, bloc 12) sont retirées : la ligne d'état les remplace. La maquette se fait d'abord dans Stitch, source de vérité du design mobile.

---

## 6. Mesurer avant et après (règle d'or 5)

Trois messages de référence, à capturer sur les deux clients avant toute modification :

| Message | Ce qu'il exerce |
|---|---|
| A — courrier simple d'un confrère, sans pièce jointe | l'état de repos |
| B — compte rendu avec une pièce jointe, patient rattaché, deux étiquettes | le cas courant |
| C — biologie avec anomalie, à acquitter, attribuée, répondue, doublon potentiel | le pire cas |

Compteurs, par message, à 1 920 × 1 080, à 1 440 × 900 et à 390 × 844 :

| Compteur | Comment |
|---|---|
| Position du haut du corps, en px | `getBoundingClientRect()` de `mail-detail-body` |
| Rangées de l'en-tête | compte des blocs rendus |
| Commandes visibles sans clic | boutons et listes dans la fenêtre |
| Fois où l'état de traitement est écrit | compte des éléments qui le disent |
| Messages visibles dans la liste | lignes entières dans la fenêtre |

Cibles proposées pour le message C sur le web : corps à moins de 140 px du haut de la zone de lecture, trois rangées d'en-tête au plus, cinq commandes visibles au plus dans l'en-tête, état de traitement écrit une fois hors du panneau.

La position du corps peut devenir une affirmation d'un scénario e2e. Elle empêcherait la charge de revenir, task après task, comme elle est venue.

---

## 7. Découpage proposé

Aucune task n'est rédigée ici : l'humain choisit, puis `/po`.

| Lot | Contenu | Recommandations | Risque |
|---|---|---|---|
| 0 | Capturer les messages A, B, C et relever les compteurs | § 6 | nul |
| 1 | Ligne d'état unique, retrait des doublons de l'en-tête et du second bouton « Traité » | R1, R4 | faible : on retire |
| 2 | En-tête en deux rangées, barre de quatre commandes | R2, R3 | faible |
| 3 | Panneau qui se souvient, sections en accordéon, cartes aplanies | R5 | moyen |
| 4 | Bandeau unique, anomalies comptées une fois, couleur réservée | R7, R8, R9 | faible |
| 5 | Ligne de liste en trois rangées, densité branchée | R10 | moyen |
| 6 | Écran mobile réordonné, après maquette Stitch | R11 | moyen |
| à part | Acquittement à deux niveaux | R6 | décision humaine |

Ce que chaque lot touche en dehors du gabarit :

- **Scénarios e2e** : plusieurs identifiants de test disparaissent ou changent de place (`mail-summary-chip-*`, `mail-handled-btn`, `mail-assignee-select`, `side-panel-handled-btn`, `mail-handled-label`, `mail-assignment-label`). Les scénarios du catalogue qui les lisent montent de version.
- **Parité** : un parcours modifié sur un client l'est sur l'autre. Les lots 1 et 6 portent la même ligne d'état.
- **Règle 14** : la ligne d'état continue de nommer l'auteur réel du geste. L'historique complet reste dans le panneau.

---

## 8. Décisions attendues de l'humain

1. La rangée de puces : la retirer (recommandé) ou la réduire à du texte neutre ?
2. Le panneau : s'ouvre-t-il de lui-même quand un geste est attendu, ou la ligne d'état suffit-elle ?
3. « Synthèse IA » : icône visible ou entrée du menu ?
4. L'acquittement : un geste mis en avant (R6), ou cinq choix au même poids ?
5. La biologie : replier à l'ouverture les sections sans anomalie ?
6. La liste : retirer le tableau de biologie et l'urgence des messages traités ?
