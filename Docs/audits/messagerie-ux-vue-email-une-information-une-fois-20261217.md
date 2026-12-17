# Vue email — une information, un seul emplacement

Date : 2026-12-17 (version finale, après relecture complète). Périmètre : `client-angular`, écran de la messagerie quand un message est sélectionné. Branche lue : `feature/nova-mss-weda-integration`.

Cette analyse remplace les recommandations R1 à R10 de `messagerie-ux-vue-email-charge-visuelle-20261217.md`. L'écran mobile est traité dans sa tâche (task-544).

Tâches rédigées le 2026-12-17 : task-542 (poste de travail), task-543 (biologie), task-544 (mobile). En cas d'écart, la tâche fait foi. Sa rédaction a corrigé quatre points, reportés ici : la liste ne change pas du tout (D1) ; la mention « Rattaché » d'un onglet reste ; le nom du patient est un texte dans l'en-tête, et « Ouvrir le dossier » un bouton de la carte « Patient » ; un mail de plusieurs patients garde le nom de chaque patient devant ses résultats.

Maquette : canevas « Maquettes — vue email allégée », planches « Vue complète — email sélectionné » et « Carte des informations ».

## 1. Les règles

Principe posé par l'humain le 2026-12-17 : **une information ne s'affiche qu'une fois**, en respectant les codes d'une messagerie (l'objet est dans la liste et dans le détail).

1. **Deux niveaux.** La liste est l'index des messages ; le détail est le message. La règle « une fois » vaut à l'intérieur de chaque niveau.
2. **La liste suit les codes d'une messagerie.** Une ligne dit qui, quoi, quand, et l'état en un pictogramme : patient ou expéditeur, objet, date, anneau, trombone, fil, non lu, drapeau. Le détail redit ces repères en entier. Ce sont les seules répétitions entre niveaux.
3. **Une ligne ne change pas de forme quand on l'ouvre.** Seul son fond change. Sinon la liste bouge sous la souris à chaque clic.
4. **Dans le détail, ce qui se lit et ce qui se fait sont séparés.**
   - Colonne de lecture (en-tête, avis, corps) : ce qu'est le message. Identité, patient, statut du document, étiquettes, pièces jointes, contenu. Toujours visible.
   - Panneau « Actions & dossier » : ce qu'il y a à faire, et qui l'a fait. Traitement, doublon à trancher, gestes sur le dossier patient.
5. **Le panneau s'ouvre quand un geste est attendu**, et la carte concernée est dépliée. Sinon il est réduit à son rail.
6. **Un geste permanent a un seul bouton.** Les actions au survol d'une ligne de la liste restent.
7. **Une carte repliée montre un résumé à la place de son contenu**, jamais en plus.
8. **Rien n'est retiré sans emplacement d'arrivée** (§ 3).

## 2. Ce que la relecture a corrigé dans la cible précédente

Dix pertes ou doublons étaient passés dans mes versions du jour.

| # | Défaut de la cible précédente | Correction |
|---|---|---|
| 1 | La ligne ouverte perdait ses pastilles. Or « [ANNULÉ] », « REMPLACÉ », le nombre de messages du fil, « rattachement en attente », l'âge et le sexe du patient ne sont affichés que là, ou n'avaient pas d'emplacement dans le détail. | La ligne ne change plus à l'ouverture (règle 3). Les statuts du document ont un emplacement dans l'en-tête. |
| 2 | La date du document était retirée de la liste. Elle n'est affichée nulle part ailleurs pour un document unique. | L'en-tête l'affiche quand elle diffère du jour de réception. La liste la garde. |
| 3 | L'adresse de l'expéditeur avait disparu de l'en-tête. | Elle est dans le détail déplié des destinataires, et en infobulle du nom. |
| 4 | La carte « Traitement » ne disait plus qui a fait quoi : dernière action, auteur, date, note, « arrivé avant le suivi », erreur et « Réessayer ». | Chaque étape faite porte « par {personne} le {date} » et sa note. L'erreur et la mention de suivi restent dans la carte. |
| 5 | « Demande de suppression traitée » partait dans le panneau, invisible quand il est réduit. Un document retiré par son expéditeur est une information de lecture. | Elle reste au-dessus du corps, en une ligne. |
| 6 | Un doublon confirmé n'était plus dit que dans le panneau. | Statut « Doublon » à côté de l'objet ; la carte ne s'affiche que tant que le doublon est à trancher. |
| 7 | Le bandeau de suppression cachait sa conséquence derrière « En savoir plus ». | Une phrase de conséquence reste visible au moment de décider. |
| 8 | « Un seul bandeau, + 1 autre » pouvait cacher une demande. | Une ligne par demande, sans texte permanent. |
| 9 | « Conversation » partait dans « Plus d'actions » : dans le détail, rien ne disait plus qu'un fil existe. | La commande reste visible quand le message a un fil. |
| 10 | Traité par une réponse, le message affichait « Traité par… — répondu » et « Répondu le… ». | Une seule ligne : l'étape « Traité », avec « Voir la réponse ». |

Un doublon de plus a été trouvé dans l'existant : la vue « Synthèse IA » répète le titre, le patient, l'expéditeur et la date de l'en-tête. La barre d'un document PDF, qui porte le nom du fichier et son téléchargement, ne change pas (décision humaine du 2026-12-17).

## 3. Inventaire complet : chaque élément, et ce qu'il devient

Statuts : **gardé** (même endroit), **déplacé**, **fusionné**, **retiré** (dit ailleurs, l'endroit est nommé).

### 3.1 Ligne de la liste (`mail-header`)

| Élément | Devenir |
|---|---|
| Anneau : avancement, gravité, initiales de la personne chargée, pointe « répondu », retard, identifiant en infobulle | gardé |
| Case à cocher (mode sélection), initiale de l'expéditeur (sans anneau) | gardé |
| « Brouillon », « Envoyé » | gardé |
| Type du document | gardé |
| Version « vN » | gardé |
| « DOUBLON », « REMPLACÉ », « SUPPRESSION DEMANDÉE » | gardé |
| Pastille d'acquittement (triangle et nombre) | gardé. Son retrait en mode anneau est abandonné : c'est le repère de l'anomalie qui ne dépend pas de la couleur, et E2E-RING-002 la lit. |
| Anomalie atténuée (boucle fermée) | gardé |
| Trombone et nombre de pièces jointes | gardé |
| « Attente patient », « Attente confrère » | gardé |
| Ancienneté « J+N » / « H+N » | gardé |
| Pastille d'initiales, « Traité », icône « répondu » (sans anneau) | gardé |
| Date de réception | gardé |
| « [ANNULÉ] », objet, nombre de messages du fil | gardé |
| Date du document (si autre jour) | gardé |
| Rattachement en attente (horloge et nombre) | gardé |
| Patient, âge, sexe ; ou « PATIENT » et identité ; ou expéditeur | gardé |
| Valeurs de biologie (2 au plus, « + N ») | gardé |
| Bande d'urgence et son explication | gardé |
| Actions au survol : conversation, traité, supprimer, lu / non lu, drapeau | gardé |
| Fond de la ligne ouverte, non lue | gardé |

La liste ne change donc pas : les tasks 497 et 500 y appliquent déjà la règle (en mode anneau, ni « Traité », ni initiales, ni icône « répondu »).

### 3.2 En-tête du détail (`mail-detail`)

| Élément | Devenir |
|---|---|
| « Retour » (sans volet de lecture) | gardé |
| Objet, mots cherchés surlignés, objet d'origine en infobulle | gardé, rangée 1 |
| Version « vN » | gardé ; le clic ouvre la version précédente |
| Lien « Version précédente » | **fusionné** dans la pastille de version |
| Liste « À traiter par » | **déplacé** : carte « Traitement », en tête |
| Bouton « Traité » / « À traiter » | **déplacé** : carte « Traitement » |
| Répondre, Répondre à tous, Transférer | gardé |
| Conversation | gardé, visible quand le message a un fil |
| Imprimer | **déplacé** : « Plus d'actions » |
| Synthèse IA | **déplacé** : « Plus d'actions » ; la vue de synthèse porte « Revenir au message » |
| Plus d'actions : Annuler et remplacer, Exporter (PDF, EML), Déplacer vers, Signaler, Texte brut, Supprimer | gardé |
| Expéditeur (nom) | gardé, rangée 2 |
| Adresse de l'expéditeur | **déplacé** : détail déplié des destinataires, infobulle du nom |
| Destinataires, copie | gardé, repliés en « moi et N autres » ; le clic les déplie |
| Date et heure | gardé |
| Mention « envoyé par … pour le compte de … » | gardé |
| Bandeau « Vous avez répondu… · Voir la réponse » | **déplacé** : carte « Traitement » |
| Phrase « Traité par … le … — geste » | **fusionné** : étape « Traité » de la carte |
| Phrase « À traiter par … — attribué par … le … » | **fusionné** : liste « À traiter par », détail en infobulle |
| Puce « Acquittement à traiter » | **retiré** : dit par la carte « Traitement », dépliée |
| Puce « N pièces jointes » | **retiré** : dit par la rangée des pièces jointes |
| Puces d'étiquettes | **fusionné** : étiquettes à la suite de l'objet |
| Puce « Doublon potentiel / confirmé » | à trancher : **retiré**, dit par la carte dépliée ; confirmé : **gardé** comme statut à côté de l'objet |

Ajouts dans l'en-tête, chacun venu d'ailleurs :

| Ajout | Vient de |
|---|---|
| Patient : nom, date de naissance, âge, sexe, en tête de la rangée 2 | carte « Patient » et libellé de la vue Biologie. Hors de Weda, le détail ne l'affichait que dans les résultats de biologie. Un mail de plusieurs patients écrit « N patients » : aucun n'est présenté comme « le » patient. |
| Date du document, si autre jour que la réception | affichée seulement dans la liste |
| Statuts du document à côté de l'objet : « Remplacé », « Annulé », « Doublon » | affichés seulement dans la liste, ou dans le panneau |
| Étiquettes, ajout et retrait, explication d'urgence | carte « Étiquettes » |
| Rangée des pièces jointes | carte « Pièces jointes » |

### 3.3 Avis au-dessus du corps

| Élément | Devenir |
|---|---|
| « Message d'origine illisible » (alerte) | gardé |
| Accusé de lecture : phrase, « Envoyer l'accusé », « Ne pas envoyer » | gardé (déjà une ligne) |
| Résultat de l'accusé, erreur et sa référence | gardé |
| Demande de suppression : titre, explication de deux lignes, liste des documents, date, « Accepter », « Refuser » | **fusionné** en une ligne par document : « Suppression demandée le … pour « titre » — accepter masque le document du dossier patient », et les deux boutons |
| Suppression traitée : titre, pastille, titre du document, conséquence, date | **fusionné** en une ligne : « Suppression validée — document masqué du dossier patient (demande du …) » |

### 3.4 Corps

| Élément | Devenir |
|---|---|
| Onglets (plusieurs documents), libellé | gardé |
| Mention « Rattaché » de l'onglet | gardé : elle dit l'état du document, la carte « Patient » dit celui du dossier |
| Pastille « N anomalies » de l'onglet | gardé quand un autre onglet est affiché ; **retiré** sur l'onglet actif |
| Barre de biologie : « N analyses » | **retiré** : somme des compteurs de section |
| Barre de biologie : pastille du nombre d'anomalies, bouton « Hors norme » | **fusionné** : bouton « Hors norme · N » |
| « Tout déplier » / « Réduire » | gardé |
| En-tête de document (plusieurs) : titre, patient, date | gardé |
| Libellé patient de la vue Biologie | **retiré** pour un mail d'un seul patient : dit par l'en-tête. Gardé pour un mail de plusieurs patients (task-534, E2E-BIO-010). |
| « Résultats partiels » | gardé |
| Section : nom, nombre d'analyses | gardé |
| Section : nombre d'anomalies | gardé repliée ; **retiré** dépliée (les lignes surlignées le disent) |
| Ligne de résultat : nom, code, « partiel », valeur, valeur secondaire, interprétation | gardé |
| Document PDF : bascule PDF / vue structurée | gardé |
| Document PDF : nom du fichier, « Télécharger » | gardé (décision humaine du 2026-12-17) |
| HPRIM, texte brut, corps HTML, aperçu d'une pièce jointe (plein écran, retour) | gardé |
| Synthèse IA : titre, patient, expéditeur, date | **retiré** : dit par l'en-tête. Le praticien cité et le texte restent. |

### 3.5 Panneau « Actions & dossier »

| Élément | Devenir |
|---|---|
| Titre, bouton « Masquer », rail, point « en attente » | gardé |
| Compteur de pièces jointes et icône d'étiquettes du rail | **retiré** : les deux cartes quittent le panneau |
| **Traitement** — grand anneau | **retiré** : la liste d'étapes dit l'avancement, l'anneau reste dans la liste |
| Étapes (Reçu, Lu, Traité ; ou Reçu, Pris connaissance, Suite donnée, Résolu), auteur et date de chaque étape faite | gardé |
| Titre du compte rendu (plusieurs) | gardé : une liste d'étapes par compte rendu |
| Phrase d'ancienneté | **fusionné** : « J+N » à droite du titre de la carte, phrase en infobulle. La préférence « masquer l'ancienneté » est respectée. |
| État en clair d'une unité hors suivi (« Antérieur au suivi : aucune action attendue. ») | gardé : sans anneau, rien d'autre ne le dit |
| Bloc d'acquittement : titre « Acquittement biologique (critique) », pastille de statut | **retiré** : l'étape en cours le dit, la gravité est dans les résultats |
| Dernière action, auteur, date | **fusionné** : détail de l'étape |
| Note de la dernière action | gardé, sous l'étape |
| « Arrivé avant le début du suivi… » | gardé |
| Libellés « Étape 2 », « Étape 3 — suite donnée », « Fermer la boucle » | **fusionné** : chaque bouton est sur la ligne de son étape |
| Boutons : Pris connaissance, Rappel patient, Convocation, Adressage confrère, Marquer comme résolu | gardé |
| Erreur d'enregistrement, « Réessayer » | gardé |
| Bandeau « Acquittement résolu par … », bouton « Masquer » | **fusionné** : étape « Résolu » faite |
| Fenêtre de confirmation d'acquittement | gardé |
| **Doublon** — titre, pastille « À vérifier » / « Confirmé » | titre gardé ; pastille **retirée** (le titre le dit) |
| Phrase « Signalé à la réception… » | **déplacé** : infobulle du titre |
| Bouton « Masquer » | gardé |
| Document, original (date, expéditeur), « Consulter », « Confirmer », « Rejeter » | gardé |
| Carte une fois le doublon confirmé | **retiré** : statut « Doublon » de l'en-tête, qui ouvre « Consulter et nettoyer » |
| **Patient** — « PATIENT » et identité de l'expéditeur patient | **déplacé** : en-tête |
| « Rattachement en attente — identité non qualifiée », explication, bouton par document | gardé (geste attendu : carte dépliée) |
| « Rattaché à la main à … — par … », « Changer de patient », « Détacher », confirmation | gardé |
| Dossier Weda : nom, naissance | **déplacé** : en-tête, en texte. Le bouton que formait le nom devient « Ouvrir le dossier », dans la carte. Avec plusieurs patients, la carte garde chaque nom devant son état. |
| Dossier Weda : état (« Rattaché au dossier », « À vérifier », « Aucun dossier », « Recherche impossible », « Recherche… ») | gardé ; c'est le résumé de la carte repliée |
| Dossiers à vérifier, « Ouvrir » | gardé (geste attendu : carte dépliée) |
| « Changer de patient », import dans le dossier Weda | gardé |
| **Pièces jointes** — titre et nombre, « Tout télécharger (ZIP) », fichier (icône, nom, taille, « Document médical », sélection, « Télécharger ») | **déplacé** : rangée sous l'en-tête, tous les éléments conservés |
| **Étiquettes** — bouton « Marquer traité » / « Remettre à traiter » | **fusionné** : celui de la carte « Traitement » |
| Étiquettes, retrait, ajout (saisie, suggestions, création, erreur) | **déplacé** : en-tête ; l'ajout s'ouvre depuis « + » |

### 3.6 Hors du détail

Inchangés : sélecteur de boîte, liste des dossiers, filtres de la liste, actions groupées, avis en bas d'écran (« Message traité — Annuler », avis d'attribution, avis de traitement et son bouton « Acquitter »).

## 4. Contrôle de la cible : un emplacement par information dans le détail

| Information | Emplacement dans le détail | Repère dans la liste (règle 2) |
|---|---|---|
| Objet | en-tête, rangée 1 | objet |
| Version, « Remplacé », « Annulé », « Doublon » confirmé | à côté de l'objet | pastilles de la ligne |
| Étiquettes, explication d'urgence | à la suite de l'objet | bande d'urgence |
| Patient | en-tête, rangée 2 | ligne du patient |
| Expéditeur, destinataires | en-tête, rangée 2 | expéditeur, s'il n'y a pas de patient |
| Date de réception, date du document | en-tête, rangée 2 | date |
| Pièces jointes | rangée sous l'en-tête | trombone |
| Fil | commande « Conversation » | nombre de messages |
| Demande en attente sur le message | une ligne au-dessus du corps | « SUPPRESSION DEMANDÉE » |
| Contenu, anomalies | corps ; « Hors norme · N » | 2 valeurs, « + N » |
| Avancement, acquittement, traité | carte « Traitement », étapes | anneau |
| Personne chargée | carte « Traitement », liste | initiales dans l'anneau |
| Ancienneté | titre de la carte « Traitement » | « J+N » |
| Réponse envoyée | carte « Traitement » | pointe de l'anneau |
| Doublon à trancher | carte « Doublon potentiel » | « DOUBLON » |
| État du dossier patient, rattachement | carte « Patient » | horloge de rattachement |
| Signalement (drapeau) | « Plus d'actions » | drapeau |

Répétition assumée dans le détail : l'heure d'arrivée de l'étape « Reçu » est proche de la date de l'en-tête. Ce sont deux faits (envoi, arrivée), et l'étape ouvre la chronologie du traitement.

## 5. Quand le panneau s'ouvre

Aujourd'hui, le panneau s'ouvre à chaque message dès que la zone de lecture fait 1 000 px, et ne retient pas le choix de la personne (`mail-side-panel.component.ts`).

Cible (décision D3) : le panneau s'ouvre quand au moins un geste est attendu, et seule la carte concernée est dépliée.

| Geste attendu | Carte dépliée |
|---|---|
| Boucle de traitement ouverte : message reçu non traité, ou compte rendu à acquitter | Traitement |
| Doublon non tranché | Doublon potentiel |
| Rattachement en attente, ou dossiers Weda à vérifier | Patient |

Un message non attribué et non traité a une boucle ouverte : le panneau est ouvert et la liste « À traiter par » est visible. Un message traité, envoyé ou hors suivi n'attend rien : panneau réduit. Fermé à la main, il ne se rouvre pas sur le même message. Sous 1 000 px, il se superpose au corps, comme aujourd'hui.

## 6. Décisions

| # | Décision | État |
|---|---|---|
| D1 | La liste ne change pas, ni à l'ouverture d'une ligne ni autrement. La pastille d'acquittement reste. | corrigé à la rédaction des tâches (avant : pastille retirée en mode anneau) |
| D2 | Le grand anneau du panneau est retiré. Revient sur la décision du 2026-11-27 (task-497). | repris de la maquette vue par l'humain avant « Tu peux rédiger » (2026-12-17) |
| D3 | Le panneau s'ouvre quand un geste est attendu, la carte concernée dépliée. | tranché par l'humain le 2026-12-17 |
| D4 | Les boutons d'acquittement sont sur la ligne de leur étape. | repris de la maquette (2026-12-17) |
| D5 | Attribution par la liste déroulante actuelle, déplacée en tête de la carte « Traitement ». | demandé par l'humain le 2026-12-17 |
| D6 | Étiquettes et explication d'urgence dans l'en-tête, à la suite de l'objet. | tranché le 2026-12-17 |
| D7 | Pièces jointes toujours visibles, dans une rangée sous l'en-tête. | tranché le 2026-12-17 |
| D8 | Identité du patient dans l'en-tête ; gestes sur le dossier dans la carte « Patient ». | tranché le 2026-12-17 |
| D9 | Statuts du document à côté de l'objet : « Remplacé », « Annulé », « Doublon » confirmé. | repris de la maquette (2026-12-17) |
| D10 | « Conversation » visible quand un fil existe ; Imprimer et Synthèse IA dans « Plus d'actions ». | repris de la maquette (2026-12-17) |
| D11 | Adresse de l'expéditeur repliée avec les destinataires. | repris de la maquette (2026-12-17) |
| D12 | L'étiquette d'urgence est posée par l'IA ; ce mécanisme ne change pas. | tranché par l'humain le 2026-12-17 |
| D13 | « Marquer traité, valide l'acquittement ». Lecture retenue : tant qu'un compte rendu reste à acquitter, la carte n'offre pas « Marquer traité » ; le geste qui ferme est « Marquer comme résolu ». Le serveur refuse déjà « Traité » dans ce cas (décision du 2026-11-12, task-454) et ne change pas. | réponse de l'humain du 2026-12-17 ; **lecture à confirmer** |
| D14 | Pour le reste, rien ne change : identité d'un expéditeur patient, barre d'un document PDF, bande d'urgence et valeurs de biologie de la liste. | tranché par l'humain le 2026-12-17 |

## 7. Tâches

Décision humaine du 2026-12-17 : **trois tâches**, une validation par écran.

| Tâche | Périmètre | Dépôts |
|---|---|---|
| A — task-542, vue email du poste de travail | en-tête, pièces jointes, avis, panneau | `client-angular`, `api-mail` (catalogue e2e) |
| B — task-543, biologie | barre, onglet et sections d'un compte rendu | `client-angular`, `api-mail` (catalogue e2e) |
| C — task-544, mobile | le même principe sur `client-mobile`, après A et B | `client-mobile`, `api-mail` (catalogue e2e) |

Lots de la tâche A, dans l'ordre de travail. Chaque lot livre l'emplacement d'arrivée avant de retirer l'ancien.

| Lot | Livre | Retire |
|---|---|---|
| A1 — Carte « Traitement » | étapes avec leurs boutons, auteur, date et note par étape ; liste « À traiter par » ; « Marquer traité » ; « J+N » au titre ; « Répondu… · Voir la réponse » | grand anneau ; titre et pastille du bloc d'acquittement ; libellés de groupe ; bandeau « Acquittement résolu » ; phrase d'ancienneté ; dans l'en-tête : liste d'attribution, bouton « Traité », phrases « Traité par » et « À traiter par », bandeau de réponse, puce d'acquittement |
| A2 — Panneau qui suit les gestes | ouverture selon le § 5, cartes repliables avec résumé, mémoire d'une fermeture à la main | ouverture systématique à 1 000 px |
| A3 — En-tête | patient ; date du document ; statuts du document ; étiquettes avec ajout et retrait ; destinataires repliables avec l'adresse de l'expéditeur ; pastille de version cliquable ; Imprimer et Synthèse IA dans « Plus d'actions » ; « Revenir au message » dans la synthèse | rangée de puces ; lien « Version précédente » ; carte « Étiquettes » ; identité dans la carte « Patient » ; libellé patient du corps (document unique) ; en-tête de la synthèse IA |
| A4 — Pièces jointes | rangée sous l'en-tête, avec tout ce que porte la carte | carte « Pièces jointes », compteur du rail |
| A5 — Avis | une ligne par demande ; suppression traitée en une ligne | titre et explication permanents du bandeau de suppression |
| A6 — Doublon | carte seulement tant qu'il est à trancher ; statut « Doublon » dans l'en-tête ensuite | pastille « À vérifier », phrase d'explication, puce de l'en-tête |
| A7 — Liste | abandonné : la liste ne change pas (D1) | — |

Tâche B : bouton « Hors norme · N » ; retrait de « N analyses », de la pastille de l'onglet actif, du compteur des sections dépliées. La mention « Rattaché » et la barre PDF ne changent pas.

Points pour `/po` :
- A dépasse sans doute 30 fichiers (règle 5) : accepté dans la tâche, une validation par écran.
- Parité e2e : A fait monter de version cinq scénarios exigés sur les deux clients (E2E-BIO-001, -003, -007, E2E-RING-002, E2E-DETAIL-006), et B en ajoute un (E2E-BIO-011). Il faut une divergence temporaire `mobile` au catalogue, résorbée par C : **décision de l'humain seul, à confirmer**.
- Un élément déplacé garde son texte et son identifiant de test : les parcours e2e qui le lisent restent valides. Seuls disparaissent les identifiants des doublons retirés, listés dans chaque tâche.

## 8. Mesure (règle d'or 5)

Avant et après, sur le message de référence, à 1 440 px de large :
- nombre d'emplacements par information dans le détail (cible : 1) ;
- nombre de commandes et de rangées de l'en-tête (aujourd'hui : 9 commandes, jusqu'à 6 rangées ; cible : 4 ou 5 commandes, 2 rangées, 3 avec des pièces jointes) ;
- hauteur disponible pour le corps ;
- nombre de clics pour acquitter, attribuer, marquer traité, ouvrir une pièce jointe.

## 9. Limites et points à vérifier

- L'écran n'a pas été observé en exécution : l'inventaire vient des gabarits, des styles et du code des composants.
- Non relus, et inchangés par les tâches : la fenêtre d'import dans le dossier Weda, la fenêtre de nettoyage des doublons, la fenêtre de rattachement patient, la liste des dossiers. L'écran mobile a été relu pour task-544.
- « Marquer traité » sur un message dont un compte rendu reste à acquitter : voir D13. Constat du code : le serveur refuse le geste et l'écran affiche « Ce compte rendu de biologie reste à acquitter », avec un bouton « Acquitter ».
- Étiquette d'urgence : posée par l'IA, mécanisme inchangé (D12). Trop longue pour une pastille, son explication est coupée et le texte entier passe en infobulle et dans le nom accessible.
- Identité d'un expéditeur patient : écrite comme aujourd'hui (D14).
- Barre d'un document PDF : inchangée (D14).
- Bande d'urgence et valeurs de biologie de la ligne : inchangées (D14).
- Écran étroit : l'objet partage sa rangée avec les statuts et les étiquettes, et la rangée 2 est longue. Les étiquettes passent à la ligne, puis la rangée 2.
