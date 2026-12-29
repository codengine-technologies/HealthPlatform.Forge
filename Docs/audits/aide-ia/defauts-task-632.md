# Défauts vus en écrivant les fiches — task-632

Rien n'est corrigé ici (R3) : les fiches décrivent le comportement réel. Lecture du code seulement, au 2026-12-29
(api-mail `2f2d5168`, web `b0b19c53`, mobile `8c9bcec`) : à confirmer à l'écran avant d'en faire une task.

## À regarder en premier

| N° | Où | Défaut | Effet pour le médecin |
|---|---|---|---|
| 1 | serveur | Toute réponse sans document médical à un message qui en porte un est prise pour une demande de suppression (`MailRepository`, sauf patient) | Un simple « merci » propose de retirer un compte rendu de la fiche du patient |
| 2 | web, mobile | « Pas d'opposition » s'affiche quand la lecture échoue, et les deux choix s'enregistrent ensemble (`patient-card`, `patient-consent`) | Une opposition déjà notée peut être effacée sans le savoir |
| 3 | serveur | Rattacher un premier document marque le message lu et traité (`MailHandlingService`) | Le compte rendu d'un second patient, encore à rattacher, sort du suivi |
| 4 | web | Dans la corbeille, « Supprimer » efface définitivement sans question (`mail-list`) ; le mobile demande | Perte sans retour sur un clic |
| 5 | serveur | Une réponse en vue conversation part à toutes les personnes vues dans l'échange (`ConversationParticipants`) | Une personne écartée reçoit de nouveau des données de santé |
| 5 bis | web, mobile | Vue conversation : répondre alors qu'un nouveau message attend relit l'échange et envoie à la liste mise à jour (`mail-conversation`, `conversation-chat`) | La réponse part à une personne que l'écran n'a jamais montrée, et un message jamais lu devient lu |
| 5 ter | web, mobile, serveur | Vue conversation : répondre à un patient opposé est toujours refusé, sans confirmation proposée (`ConversationService`) | L'écran réclame une confirmation qu'il ne propose nulle part ; « Réessayer » échoue sans fin |
| 6 | serveur | Export PDF et impression : le document médical remplace le texte de l'expéditeur (`MailExportService`) | Un message archivé en PDF est incomplet, sans avertissement |
| 7 | serveur | ZIP des pièces jointes : une pièce illisible est sautée sans avis (`MailController`) | Le médecin croit avoir tout enregistré |
| 8 | serveur | Synthèse IA : texte coupé à 15 000 caractères sans avis, et patients d'un même message mélangés (`EmailSummaryService`) | Une conclusion manque, ou est attribuée au mauvais patient |
| 9 | web, mobile | Message en texte simple avec un document : le texte de l'expéditeur n'a pas d'onglet (`mail-body`) | Une consigne du confrère peut ne pas être vue, surtout sur le mobile |
| 10 | web, mobile | Fiche patient : en cas de panne, les onglets Biologie et Synthèse disparaissent sans message (`patient-timeline`) | Fausse absence de résultats ou d'allergies |
| 11 | web, mobile | « Non lus » ne trie que la page affichée ou les messages chargés (`mail-state`) | La liste paraît vide alors qu'il reste des non lus |
| 12 | serveur | Les sous-dossiers ne sont pas synchronisés en arrière-plan (`BackgroundImapService`) | Des documents manquent dans la recherche et les fiches |

## Suivi, biologie et accueil

- Acquittement, connus avant cette task : sur le mobile, la note clinique n'est jamais réaffichée ; elle est perdue si
  l'enregistrement échoue ; les boutons restent après « Marquer comme résolu », alors qu'ils disparaissent sur le web ; sur le
  web, la confirmation parle toujours de « valeur critique ».
- Une sélection, les messages affichés ou « Traiter les résultats sans anomalie » traitent aussi les messages d'un collègue.
  « Tout marquer comme traité » les épargne.
- « Annuler » un traitement laisse les messages lus.
- Attribuer un message déjà traité le met dans « Pour moi » avec une coche : la personne peut le croire réglé.
- Sélection sur plusieurs dossiers : une partie peut être faite alors que l'avis annonce un échec. Au-delà de 2 000 messages,
  le refus ne dit pas pourquoi.
- Mobile : « Biologie CRITIQUE » est invisible avec l'affichage par défaut (anneau).
- Biologie du patient : un filtre sans résultat affiche « pas de résultats » et retire les boutons qui l'annulent.
- Web : le nombre d'anomalies d'un document de la fiche ajoute un calcul sur les bornes, à l'inverse des autres écrans.
- « Synthèse issue de 1 document » : le nombre est toujours 1. « Aucune allergie connue » quand les documents n'en parlent pas.
- Web, accueil : « Email à » et « Voir les détails » sans effet ; une panne affiche des compteurs à 0, « Aucun email récent »
  ou « vous êtes à jour ».
- Mobile, accueil : « Aujourd'hui » ouvre tous les non lus ; chaque ligne de la tuile de biologie ouvre la même liste.

## Messages, dossiers et patients

- Web : échecs muets (lu, important, suppression par bouton, dossiers, retrait d'étiquette, décision sur un doublon ou une
  suppression). Le médecin croit l'action faite.
- Aucun retour possible après « Confirmer », « Rejeter », « Accepter » ou « Refuser ».
- Nettoyage des doublons : l'original se supprime d'un clic ; un échec affiche aussi « Aucun doublon » ; « supprimer
  définitivement » met à la corbeille ; tutoiement et mot « cluster ».
- « REMPLACÉ » ouvre la version suivante, pas forcément la plus récente.
- Une étiquette ajoutée à la main est perdue si le message passe par la corbeille ; valider une saisie prend la première
  étiquette proposée (« Bio » donne « Biologie »).
- Sous-dossiers absents de « Déplacer » : impossible d'y ranger un message depuis le mobile.
- Glisser un message refuse des déplacements que le menu accepte.
- Suppression d'un dossier : l'écran ne dit pas que ses messages vont à la corbeille.
- Mobile : couper les notifications de nouveaux messages empêche aussi leur arrivée dans la liste ouverte.
- Recherche de patient et score sensibles aux accents : « Lefevre » ne trouve pas « Lefèvre » ; cinquante résultats au plus,
  sans le dire ; une recherche en échec affiche « Aucun patient trouvé. »
- « Opposition envoi entre professionnels » est sans effet à l'envoi vers un professionnel.
- « Synthèse IA » s'affiche même quand l'IA est arrêtée ; « Réessayer » échoue alors sans fin.
- L'espace utilisé reste ancien jusqu'à une heure après avoir vidé la corbeille.
- Web : le décompte de synchronisation continue après avoir quitté l'accueil.
- Mobile : aperçu ou téléchargement d'une pièce en échec sans message ; l'avis sur un PDF externe annonce une fonction à venir.
- Vocabulaire : favori, drapeau, signalé, important et « Flag » pour une seule marque ; étiquette et tag.
