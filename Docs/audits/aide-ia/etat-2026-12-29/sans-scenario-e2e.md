# Actions et réglages sans scénario e2e (2026-12-29, task-631)

Lu dans le code : api-mail `2f2d51687c`, web `b0b19c5359`, mobile `8c9bcecfcd`. 513 actions et réglages sur 1290 ne sont nommés par aucun test e2e de leur application, ni par leur
identifiant de test, ni par leur libellé. C'est un trou possible du filet, **à trier par l'humain** : un test peut atteindre
un bouton autrement, et tous ne méritent pas un scénario.

| Domaine | web | mobile |
|---|---|---|
| Assistant IA | 2 | 12 |
| Biologie | 13 | 12 |
| Boîtes et accès | 16 | 30 |
| Contacts | 37 | 20 |
| Dossier Weda | 8 | 0 |
| Général | 2 | 0 |
| Lire et trier | 54 | 27 |
| Patients | 57 | 24 |
| Recherche | 27 | 20 |
| Réglages | 18 | 6 |
| Suivi du courrier | 17 | 8 |
| Tableau de bord | 2 | 4 |
| Traçabilité | 14 | 0 |
| Écrire et envoyer | 50 | 33 |

## Assistant IA

- **mobile**, `features/mail/components/ai-chat/ai-chat` : « (sans libellé lisible : ai-chat-citation-) » ; « Appeler ce numéro ? » ; « Appeler le patient » ; « Composer un email » ; « Contacter un confrère » ; « Envoyer un SMS » ; « Envoyer un SMS à ce numéro ? » ; « Rédiger » ; « Rédiger un message ? » ; « Répondre à cet email » ; « Supprimer la conversation »
- **mobile**, `features/mail/components/mail-summary/mail-summary` : « Réessayer »
- **web**, `features/mail/components/mail-summary/mail-summary` : « Revenir au message »
- **web**, `ui/mail-summary/mail-summary` : « Retirer de la liste »

## Biologie

- **mobile**, `features/dashboard/components/abnormal-biology-widget/abnormal-biology-widget` : « Réessayer »
- **mobile**, `features/dashboard/components/biology-ack-pending-tile/biology-ack-pending-tile` : « (sans libellé lisible : ?) » ; « Réessayer » ; « Sans acquittement »
- **mobile**, `features/mail/components/biology-ack-confirm-dialog/biology-ack-confirm-dialog` : « Note clinique (optionnelle) »
- **mobile**, `features/patient/components/biology-timeline/biology-timeline` : « (sans libellé lisible : bio-sparkline-cell) » ; « 12 mois » ; « 3 mois » ; « 6 mois » ; « En baisse » ; « En hausse » ; « Filtrer biomarqueur... »
- **web**, `features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile` : « Voir les comptes rendus à acquitter »
- **web**, `features/mail/components/biology-ack-confirm-dialog/biology-ack-confirm-dialog` : « Ajouter une note clinique (max 500 caractères) »
- **web**, `features/patient/components/biology-timeline/biology-timeline` : « (sans libellé lisible : bio-sparkline-cell) » ; « … analyses · … dates » ; « Effacer le filtre » ; « En baisse » ; « En hausse » ; « Filtrer biomarqueur... »
- **web**, `ui/abnormal-biology-widget/abnormal-biology-widget` : « Email à » ; « Voir les détails »
- **web**, `ui/biology/biology` : « Réduire » ; « Tout déplier » ; « ▶ Document »

## Boîtes et accès

- **mobile**, `authentication/authentication` : « Réessayer »
- **mobile**, `login/login` : « Application e-CPS » ; « Autre moyen de connexion » ; « Carte CPS »
- **mobile**, `mailbox/access-suspended/mailbox-access-suspended` : « Accès momentanément non vérifié » ; « Cette messagerie ne s'ouvre qu'avec une connexion Pro Santé Connect active. Aucune donnée de cette boîte n'est affichée. » ; « Connexion Pro Santé Connect requise » ; « Gérer mes messageries » ; « L'accès à cette messagerie est refusé par l'opérateur de messagerie. Aucune donnée de cette boîte n'est affichée. » ; « L'opérateur de messagerie n'a pas pu confirmer votre accès. Aucune donnée de cette boîte n'est affichée : réessayez dans un instant. » ; « Réessayer » ; « Se connecter avec Pro Santé Connect »
- **mobile**, `mailbox/management/mailbox-management` : « (sans libellé lisible : ?) » ; « Afficher les messageries détachées » ; « Basculer dessus maintenant » ; « Définir par défaut » ; « Ré-essayer l'authentification »
- **mobile**, `mailbox/onboarding/mailbox-onboarding` : « Ouvrir ma messagerie » ; « Rattacher une autre messagerie »
- **mobile**, `mailbox/psc-required/mailbox-psc-required` : « Se connecter avec Pro Santé Connect »
- **mobile**, `mailbox/select/mailbox-select` : « Ajouter une messagerie » ; « Toujours ouvrir cette messagerie »
- **mobile**, `mailbox/shared/attach-mailbox-form` : « Réessayer » ; « Toujours ouvrir cette messagerie »
- **mobile**, `mailbox/shared/mailbox-list-item` : « Authentification à cette boîte en échec » ; « Cette boîte relève d'une autre identité Pro Santé Connect » ; « Cette messagerie a été détachée » ; « Courante » ; « Hors ligne — lecture locale »
- **mobile**, `mailbox/switcher/mailbox-switcher` : « Gérer mes messageries »
- **web**, `features/mailbox-access-suspended/mss-mailbox-access-suspended` : « (sans libellé lisible : mailbox-access-suspended-action) »
- **web**, `features/mailbox-management/mss-mailbox-management` : « Afficher les messageries détachées » ; « Basculer dessus maintenant » ; « Définir par défaut » ; « Ré-essayer l'authentification »
- **web**, `features/mailbox-onboarding/mss-mailbox-onboarding` : « Ouvrir ma messagerie » ; « Rattacher une autre messagerie »
- **web**, `features/mailbox-psc-required/mss-mailbox-psc-required` : « Se connecter avec Pro Santé Connect »
- **web**, `features/mailbox-select/mss-mailbox-select` : « Ajouter une messagerie » ; « Toujours ouvrir cette messagerie »
- **web**, `ui/attach-mailbox-form/attach-mailbox-form` : « Toujours ouvrir cette messagerie »
- **web**, `ui/mailbox-list-item/mailbox-list-item` : « Authentification à cette boîte en échec » ; « Cette boîte relève d'une autre identité Pro Santé Connect » ; « Cette messagerie a été détachée » ; « Hors ligne — lecture locale »
- **web**, `ui/mailbox-switcher/mailbox-switcher` : « Ajouter une messagerie »

## Contacts

- **mobile**, `contacts/contacts` : « (sans libellé lisible : contacts-back) » ; « (sans libellé lisible : contacts-alpha-) » ; « (sans libellé lisible : ?) » ; « … … contact(s) » ; « Abandonner » ; « Abandonner les modifications ? » ; « Annuaire · … » ; « Aucune — proposer toutes les adresses » ; « Importer dans mon carnet » ; « Notes » ; « Retirer des favoris » ; « Réessayer » ; « Réinitialiser » ; « Sans adresse MSSanté · … » ; « Spécialité » ; « Structure » ; « Structure / organisation » ; « Tous types » ; « Ville » ; « Écrire à quelle adresse ? »
- **web**, `features/contacts/mss-contacts` : « (sans libellé lisible : dir-reset) » ; « (sans libellé lisible : dir-has-mss) » ; « (sans libellé lisible : edit-group-{{ group.id }}) » ; « (sans libellé lisible : delete-group-{{ group.id }}) » ; « (sans libellé lisible : contacts-index-) » ; « (sans libellé lisible : contact-write-address-) » ; « … Carnet d'adresses exporté » ; « … Modifier le nom du groupe : » ; « … Supprimer le groupe "…" ? » ; « … Échec de l'export du carnet d'adresses » ; « Ajouter une adresse MSSanté » ; « Ajouter une étiquette puis Entrée (ou virgule)... » ; « Alphabétique » ; « Aucune — proposer toutes les adresses » ; « Code postal » ; « Copier l'adresse » ; « Dernière utilisation » ; « Ex. : joignable de préférence le mardi après-midi. » ; « Favoris … » ; « Favoris en premier » ; « Importer le contact » ; « Numéro RPPS (11 chiffres) » ; « N° RPPS » ; « Organisation / cabinet / établissement » ; « Professionnels … » ; « Rechercher dans l'Annuaire santé » ; « Rechercher par nom, adresse MSSanté, spécialité... » ; « Retirer des favoris » ; « Retirer l'étiquette » ; « Spécialité » ; « Structures … » ; « Supprimer le groupe "…" ? » ; « Tous les contacts … » ; « Ville » ; « Écrire un message » ; « Établissement / Organisation » ; « Êtes-vous sûr de vouloir supprimer ce contact ? »

## Dossier Weda

- **web**, `features/mail/components/weda-import/weda-import` : « (sans libellé lisible : weda-import-postit-recipient-) » ; « Ajouter un post-it » ; « Commentaire » ; « Date de naissance (facultative) » ; « Message du post-it » ; « Niveau du post-it » ; « Sans classification » ; « Titre dans le dossier »

## Général

- **web**, `features/layout/mss-layout` : « Modèles » ; « Réduire / Agrandir »

## Lire et trier

- **mobile**, `features/mail/components/mail-body/mail-body` : « OK » ; « Ouvrir le lien ? »
- **mobile**, `features/mail/components/mail-detail/mail-detail` : « … (moi) » ; « Annuler l'ajout de tag » ; « Marquer comme lu » ; « Marquer comme non lu » ; « Poser une question à l'IA » ; « Retirer l'attribution » ; « Retirer le marquage » ; « Retirer le tag » ; « Synthèse IA » ; « Valider le tag »
- **mobile**, `features/mail/components/mail-folder-item/mail-folder-item` : « (sans libellé lisible : folder-toggle-) »
- **mobile**, `features/mail/components/mail-folder-list/mail-folder-list` : « Nom du dossier » ; « Nouveau nom » ; « Nouveau sous-dossier »
- **mobile**, `features/mail/components/mail-list/mail-list` : « Marquer comme non lu » ; « Restaurer »
- **mobile**, `features/mail/services/folder-action` : « Voir les résultats à acquitter »
- **mobile**, `features/mail/services/folder-actions` : « Tout marquer comme lu » ; « Vider la Corbeille » ; « Vider les Indésirables » ; « Voir le résultat à acquitter »
- **mobile**, `inbox/inbox` : « … (moi) » ; « Réessayer »
- **mobile**, `mail-detail/mail-detail` : « (sans libellé lisible : ?) » ; « Restaurer »
- **web**, `features/mail/components/duplicate-cleanup-dialog/duplicate-cleanup-dialog` : « (en cours) » ; « Aucun doublon à nettoyer dans ce cluster. » ; « Chargement du cluster... » ; « Impossible de supprimer l'email actuellement consulté » ; « J'ai compris — supprimer définitivement » ; « Nettoyer les doublons » ; « Supprimer tous les doublons (garder l'original) » ; « Supprimer tous les doublons listés »
- **web**, `features/mail/components/mail-attachment/mail-attachment` : « … … Ko » ; « … … Mo » ; « Tout télécharger (ZIP) » ; « Télécharger »
- **web**, `features/mail/components/mail-body/mail-body` : « Télécharger » ; « ✓ Rattaché »
- **web**, `features/mail/components/mail-detail/mail-detail` : « … attribués à une autre personne » ; « … messages supprimés » ; « Accusé de lecture envoyé. » ; « Accusé de lecture non envoyé. » ; « Annuler et remplacer » ; « Changer de patient » ; « Consulter et nettoyer les doublons » ; « Demande de suppression de « … » » ; « Demande reçue le …. » ; « Format non prévisualisable. » ; « Imprimer » ; « L'accusé de lecture a déjà reçu une réponse. » ; « L'accusé de lecture n'a pas pu être traité. » ; « L'expéditeur a demandé un accusé de lecture. » ; « Le message d'origine n'a pas pu être chargé : réessayez. » ; « Le message n'a pas pu être …. Réessayez ; si l'échec se répète, contactez le support. » ; « Quitter le plein écran » ; « Rejeter » ; « Retirer le signalement » ; « Retour au message » ; « Suppression refusée « … » — » ; « Suppression validée « … » — » ; « Synthèse IA » ; « ce document n'est plus visible dans la consolidation patient. » ; « ce document reste visible dans la consolidation patient. » ; « reçue le … » ; « — accepter masque le document du dossier patient. »
- **web**, `features/mail/components/mail-folder-item/mail-folder-item` : « Créer un sous-dossier » ; « Réduire »
- **web**, `features/mail/components/mail-folder-list/mail-folder-list` : « Annuler la création »
- **web**, `features/mail/components/mail-header/mail-header` : « Sélectionner le message »
- **web**, `features/mail/components/mail-list/mail-list` : « Favori » ; « Page précédente » ; « Sans étoile »
- **web**, `features/mail/components/mail-side-panel/mail-side-panel` : « Doublon potentiel »
- **web**, `features/mail/components/mail-tag/mail-tag` : « Ajouter une étiquette » ; « Annuler l'ajout » ; « Retirer l'étiquette »
- **web**, `features/mail/mss-mail` : « Fermer l'avis »
- **web**, `features/mail/services/folder-actions` : « Tout marquer comme lu »

## Patients

- **mobile**, `conversation/patient-document-picker` : « (sans libellé lisible : chat-picker-document-) » ; « Changer de patient »
- **mobile**, `features/dashboard/components/patients-unread-widget/patients-unread-widget` : « Voir le mail » ; « Voir patient » ; « Voir plus »
- **mobile**, `features/mail/components/patient-attachment-dialog/patient-attachment-dialog` : « Ignorer » ; « Réessayer »
- **mobile**, `features/patient/components/clinical-synthesis/clinical-synthesis` : « Allergies » ; « Antécédents » ; « Antécédents familiaux » ; « Mode de vie » ; « Problèmes actifs » ; « Traitements » ; « Vaccinations »
- **mobile**, `features/patient/components/medical-document-modal/medical-document-modal` : « Télécharger le PDF »
- **mobile**, `features/patient/components/patient-card/patient-card` : « Fermer la fiche patient »
- **mobile**, `features/patient/components/patient-consent/patient-consent` : « Opposition envoi entre professionnels » ; « Opposition envoi vers Mon Espace Santé »
- **mobile**, `features/patient/components/patient-search/patient-search` : « Réessayer »
- **mobile**, `features/patient/components/patient-timeline/patient-timeline` : « (sans libellé lisible : timeline-tab-) » ; « (sans libellé lisible : timeline-filter-) » ; « Réessayer » ; « Synthèse »
- **mobile**, `features/patient/components/timeline-document-group/timeline-document-group` : « Document sans titre »
- **web**, `features/mail/components/patient-attachment-dialog/patient-attachment-dialog` : « Aucun candidat ne correspond au document : recherchez le patient par son nom. » ; « Aucun patient candidat dans votre base. » ; « Aucun patient trouvé. » ; « Ce document ne porte aucun trait d'identité exploitable : recherchez le patient. » ; « Chargement des patients candidats... » ; « Ignorer » ; « Patients candidats » ; « Rattachement patient — comparaison visuelle Traits d'identité extraits du CDA Nom … Prénom … Date de naissance » ; « Rattacher à ce patient ? … Ce patient n'a pas été proposé par l'appariement. Vérifiez que les traits d'identité du document, ci-dessus, sont bien les siens avant de confirmer. » ; « Rechercher un patient » ; « Sexe … »
- **web**, `features/patient/components/clinical-synthesis/clinical-synthesis` : « Allergies » ; « Antécédents » ; « Antécédents familiaux » ; « Mode de vie » ; « Traitements » ; « Vaccinations »
- **web**, `features/patient/components/medical-document-modal/medical-document-modal` : « Aucun contenu disponible pour ce document. » ; « Chargement du PDF... » ; « Impossible de charger le PDF. » ; « Télécharger PDF »
- **web**, `features/patient/components/patient-card/patient-card` : « Fermer la fiche patient » ; « Modifier l'opposition » ; « Opposition envoi entre professionnels » ; « Opposition envoi vers Mon Espace Santé »
- **web**, `features/patient/components/patient-search/patient-search` : « Effacer » ; « Rechercher un patient par nom »
- **web**, `features/patient/components/patient-timeline/patient-timeline` : « CR hospitalier » ; « Charger plus de documents » ; « Date inconnue » ; « Imagerie » ; « Ordonnances » ; « Synthèse biologie » ; « Synthèse clinique » ; « Synthèse médicale » ; « Tous Aujourd'hui » ; « Tous Date inconnue » ; « Tous Documents » ; « Tous Hier » ; « Tous Synthèse biologie » ; « Tous Synthèse clinique » ; « Tous compte-rendu d'hospit » ; « Tous cr hospitalier » ; « Tous synthese clinique » ; « Tous synthese medicale » ; « Tous synthèse clinique » ; « Tous synthèse médicale » ; « compte-rendu d'hospit » ; « cr hospitalier » ; « synthese clinique » ; « synthese medicale » ; « synthèse clinique » ; « synthèse médicale »
- **web**, `features/patient/components/timeline-document-group/timeline-document-group` : « … Document sans titre » ; « Voir le document »
- **web**, `ui/patient-widget/patient-widget` : « Filtrer mails sur ce patient » ; « Voir le dossier patient »

## Recherche

- **mobile**, `features/mail/components/mail-search-history/mail-search-history` : « Recherche filtrée il y a … h » ; « Recherche filtrée il y a … j » ; « Recherche filtrée il y a … min » ; « Recherche filtrée à l'instant »
- **mobile**, `features/mail/components/mail-search/mail-search` : « (sans libellé lisible : ?) » ; « Anatomopathologie » ; « Biologie (type) » ; « Chirurgie » ; « Génétique » ; « Histoire physique » ; « Hospitalisation » ; « Imagerie » ; « Importants » ; « Ordonnances » ; « Pharmacie » ; « Procédure » ; « Synthèse » ; « Tous les documents » ; « Urgences » ; « Vaccination »
- **web**, `features/mail/components/mail-search-bulk/mail-search-bulk` : « Réessayer les échecs »
- **web**, `features/mail/components/mail-search-history/mail-search-history` : « Effacer »
- **web**, `features/mail/components/mail-search/mail-search` : « (sans libellé lisible : mail-search-from-suggestion-) » ; « Au » ; « Du » ; « Importants » ; « Retirer l'expéditeur » ; « Tous les types » ; « Type de document » ; « compte rendu, échographie... »
- **web**, `features/mail/components/mail-search/mail-search-patient-picker/mail-search-patient-picker` : « Retirer le patient »
- **web**, `features/mail/components/mail-search/mail-search-sender-picker/mail-search-sender-picker` : « (sans libellé lisible : mail-search-sender-option-) » ; « Établissement, laboratoire, confrère... »
- **web**, `features/mail/services/mail-search-tags` : « Anatomopathologie » ; « Biologie (type) » ; « Chirurgie » ; « De : … » ; « Génétique » ; « Histoire physique » ; « Hospitalisation » ; « Imagerie » ; « Importants » ; « Ordonnances » ; « Pharmacie » ; « Procédure » ; « Urgences » ; « Vaccination »

## Réglages

- **mobile**, `settings/settings` : « (sans libellé lisible : ?) » ; « Biologie anormale » ; « Dossier à l'ouverture » ; « Nouveaux messages » ; « Retour haptique » ; « Réessayer »
- **web**, `features/settings/mss-settings` : « Affectation » ; « Attente d'un tiers » ; « Biologie (jours) » ; « Biologie critique (heures) » ; « Contraste renforcé » ; « Courrier (jours) » ; « Dossier par défaut » ; « Gérer les modèles » ; « Gérer les signatures » ; « Notifications bureau » ; « Notifications pour les nouveaux messages » ; « Organisation » ; « Organisationnelle » ; « Résultats biologiques anormaux » ; « Son des notifications » ; « Synchronisation complète » ; « Taille de la page » ; « Uniquement les messages urgents »

## Suivi du courrier

- **mobile**, `features/dashboard/components/messaging-counters-widget/messaging-counters-widget` : « (sans libellé lisible : messaging-tag) » ; « … Total INBOX »
- **mobile**, `features/mail/components/mail-handling-toast/mail-handling-toast` : « Fermer l'avis »
- **mobile**, `features/mail/components/work-filter-bar/work-filter-bar` : « Retirer le filtre « En retard » » ; « Retirer le filtre « Non affecté » »
- **mobile**, `treatment-ring-legend/treatment-ring-legend` : « (sans libellé lisible : ring-legend-back) » ; « Affectation » ; « Attente d'un tiers »
- **web**, `core/utils/mail-ring-steps` : « Lu »
- **web**, `features/mail/components/mail-assignee-picker/mail-assignee-picker` : « Retirer l'attribution »
- **web**, `features/settings/ring-legend/ring-legend` : « Anneau vide : personne n'a été désigné. L'état en clair le dit, seulement si la boîte a plusieurs personnes. » ; « Après « Rappel patient », « Convocation » ou « Adressage confrère ». » ; « Couleur de l'anneau : ambre pour une valeur anormale, rouge pour une valeur critique, selon le laboratoire. Le badge ⚠ d'acquittement de la ligne reste toujours affiché. » ; « Depuis combien de temps ? » ; « Est-ce grave ? » ; « Il apparaît au premier seuil et passe en fond plein quand la boucle est en retard. Une valeur critique se compte en heures jusqu'à 72 h. … » ; « Où en est-il ? » ; « Reçu, lu, traité. Un segment plein par étape franchie, un trait fin par étape restante. » ; « Reçu, pris connaissance, suite donnée (rappel, convocation, adressage), résolu. » ; « Ses initiales barrées : son accès à la boîte a été retiré. » ; « Ses initiales dans l'anneau. Ici Cyril DELEGUE. » ; « Un cercle en pointillé : les messages « Pour info » (reçus en copie, automatiques), les accusés de lecture et les messages antérieurs au suivi n'ouvrent pas de boucle. » ; « Une coche : plus rien à faire. » ; « Vos initiales sur fond plein, dans l'anneau. » ; « À qui le tour ? »

## Tableau de bord

- **mobile**, `features/dashboard/components/for-me-tile/for-me-tile` : « Messages qui vous sont attribués, à traiter … »
- **mobile**, `features/dashboard/components/to-handle-tile/to-handle-tile` : « Légende des anneaux de traitement » ; « Messages à traiter dans la Boîte de réception … »
- **mobile**, `features/dashboard/components/today-unread-summary-widget/today-unread-summary-widget` : « Retirer cette synthèse »
- **web**, `ui/sync-progress-widget/sync-progress-widget` : « Arrêter la synchronisation » ; « Lancer la synchronisation »

## Traçabilité

- **web**, `features/audit/components/audit-filter/audit-filter` : « Date de fin » ; « Personnalisé »
- **web**, `features/audit/components/audit-list/audit-list` : « (sans libellé lisible : ?) » ; « (sans libellé lisible : audit-page-) » ; « Acte système » ; « Dernière page » ; « Page précédente » ; « Utilisateur… » ; « via l'assistant IA » ; « ⇩ CSV » ; « ✗ Erreurs »
- **web**, `features/audit/components/audit-timeline/audit-timeline` : « Copier cette trace » ; « ⎘ Copier tout » ; « ✓ Copié »

## Écrire et envoyer

- **mobile**, `conversation/conversation-chat` : « (sans libellé lisible : chat-back) » ; « … nouveaux messages » ; « Confirmer avec ma carte » ; « Document du dossier patient » ; « Messages précédents » ; « Réessayer »
- **mobile**, `features/mail/components/html-editor/html-editor` : « Italique »
- **mobile**, `features/mail/components/mail-compose/mail-compose` : « (sans libellé lisible : compose-to-chip-remove-) » ; « (sans libellé lisible : ?) » ; « (sans libellé lisible : compose-contact-cc-) » ; « (sans libellé lisible : compose-contact-bcc-) » ; « … Ko / … Ko » ; « Abandonner » ; « Ajouter une pièce jointe » ; « Aucune signature » ; « Bloquer la réponse du patient » ; « Cci » ; « Choisir une photo » ; « Envoyer quand même » ; « Prendre une photo »
- **mobile**, `features/mail/components/pending-sends-banner/pending-sends-banner` : « … messages prêts à partir Revoyez-les, puis confirmez l'envoi avec votre carte. » ; « 1 message prêt à partir Revoyez-les, puis confirmez l'envoi avec votre carte. »
- **mobile**, `pending-emails/pending-emails` : « (sans libellé lisible : pending-emails-back) » ; « Annuler ce message ? » ; « Annuler le message » ; « Envoyer le message » ; « Envoyer les » ; « Garder » ; « Revoir » ; « Réessayer » ; « Tout envoyer »
- **mobile**, `signatures/signatures` : « (sans libellé lisible : signatures-back) » ; « Réessayer »
- **web**, `features/mail/components/mail-compose/mail-compose` : « (sans libellé lisible : compose-remove-to) » ; « (sans libellé lisible : compose-remove-cc) » ; « (sans libellé lisible : compose-remove-bcc) » ; « … (par défaut) » ; « Bloquer la réponse du patient » ; « Cci... » ; « Envoyer quand même » ; « Fermer ce message » ; « Ignorer » ; « Modèle » ; « Propose des corrections sans rien modifier tant que vous ne les avez pas acceptées (F7) » ; « Quitter le plein écran »
- **web**, `features/mail/components/mail-conversation/chat-bubble` : « Confirmer avec ma carte »
- **web**, `features/mail/components/mail-conversation/chat-composer` : « Entrée : envoyer · Maj+Entrée : nouvelle ligne »
- **web**, `features/mail/components/mail-conversation/mail-conversation` : « … nouveaux messages » ; « Messages précédents »
- **web**, `features/pending-sends/mss-pending-sends` : « Envoyer les … messages » ; « Revoir » ; « Tout envoyer »
- **web**, `features/signatures/mss-signatures` : « (sans libellé lisible : sig-default-toggle) » ; « Rechercher une signature... »
- **web**, `features/templates/mss-templates` : « (sans libellé lisible : tpl-category-) » ; « (sans libellé lisible : tpl-placeholder-) » ; « Améliorer » ; « Demande de RDV » ; « Dupliquer » ; « Détecter variables » ; « Ex: Lettre de liaison pour un patient hospitalisé... » ; « Générer » ; « Générer avec l'IA » ; « Modèles de courrier » ; « Nom * » ; « Rechercher un modèle... » ; « Reformuler » ; « Toutes les catégories »
- **web**, `ui/html-editor/html-editor` : « (sans libellé lisible : ?) » ; « Aligner à droite » ; « Aligner à gauche » ; « Barré » ; « Centrer » ; « Code source HTML » ; « Insérer un lien » ; « Insérer une image » ; « Italique » ; « Ligne horizontale » ; « Liste numérotée » ; « Liste à puces » ; « Rétablir » ; « Souligné »
- **web**, `ui/pending-sends-banner/pending-sends-banner` : « Revoir et envoyer »
