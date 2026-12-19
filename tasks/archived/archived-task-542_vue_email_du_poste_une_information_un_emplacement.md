# todo-task-542.md — Vue email du poste : une information, un seul emplacement

**Repos**: api-mail, client-angular
**Reprises**: 3
**Synchronisations**: 1
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: E028
**EpicTitle**: Vue email allégée : une information, un emplacement

> **Origine.** Demande humaine du 2026-12-17. Dans weda2, un message ouvert affiche trop de choses, et plusieurs fois
> les mêmes : l'état de traitement se lit à cinq endroits du détail. Principe posé par l'humain : **« une information
> ne s'affiche qu'une fois »**, en respectant les codes d'une messagerie (l'objet est dans la liste et dans le détail).
>
> **Cadre fixé par l'humain le 2026-12-17** : « On ne doit rien perdre comme fonctionnalité, ce n'est que de
> l'optimisation de l'affichage pour réduire la charge visuelle et permettre au médecin de se concentrer sur
> l'information médicale. »
>
> **Décisions de l'humain, le même jour** :
> - trois tâches, une validation par écran : celle-ci (poste de travail), task-543 (biologie), task-544 (mobile) ;
> - le panneau « Actions & dossier » s'ouvre quand un geste est attendu, la carte concernée dépliée ;
> - les pièces jointes restent toujours visibles, hors du panneau ;
> - les étiquettes et l'identité du patient vont dans l'en-tête ;
> - l'attribution se fait par une liste déroulante visible, pas par un nom cliquable ;
> - l'étiquette d'urgence est posée par l'IA : « on ne change rien à ce mécanisme » ;
> - « Marquer traité, valide l'acquittement » (lecture retenue : règle 12) ;
> - « Pour le reste on ne change rien » : l'identité d'un expéditeur patient s'écrit comme aujourd'hui, la barre d'un
>   document PDF garde son nom et son téléchargement, la ligne de la liste garde sa bande d'urgence et ses valeurs de
>   biologie.
>
> **Repris de la maquette, vue par l'humain avant « Tu peux rédiger »** : le grand anneau du panneau est retiré (ce
> point revient sur la décision du 2026-11-27, task-497) ; les boutons d'acquittement sont sur la ligne de leur
> étape ; les statuts du document sont à côté de l'objet ; « Conversation » reste visible quand un fil existe ;
> « Imprimer » et « Synthèse IA » passent dans « Plus d'actions » ; l'adresse de l'expéditeur se replie avec les
> destinataires.
>
> Analyse et inventaire : `Docs/audits/messagerie-ux-vue-email-une-information-une-fois-20261217.md`.
> Maquette, pour l'humain : canevas « Maquettes — vue email allégée », planche « Vue complète — email sélectionné ».

## Objectif

En tant que médecin qui ouvre un message dans weda2, je veux lire d'abord l'information médicale, et trouver chaque
information à un seul endroit.

- Ce qui se **lit** est dans la colonne de lecture, toujours visible : qui écrit, quel patient, quel document,
  quelles pièces, quel contenu.
- Ce qui se **fait** est dans le panneau, qui s'ouvre seul quand un geste est attendu : traiter, acquitter, attribuer,
  trancher un doublon, rattacher.

**Aucune fonctionnalité ne disparaît, et aucune règle du serveur ne change.** Seuls changent l'emplacement des
éléments et le nombre de fois où ils sont écrits.

### Ce qui est établi (code relu le 2026-12-17, branche `feature/nova-mss-weda-integration`)

- `mail-detail.component.html` (1 079 lignes). L'en-tête porte jusqu'à 9 commandes et 6 rangées : objet, version et
  lien « Version précédente », liste « À traiter par », bouton « Traité », Répondre, Répondre à tous, Transférer,
  Conversation, Imprimer, Synthèse IA, Plus d'actions ; puis expéditeur, destinataires et date ; puis le bandeau
  « Vous avez répondu… », la phrase « Traité par… », la phrase « À traiter par… », et une rangée de puces
  (`mail-summary-chip-*`).
- L'état de traitement se lit à cinq endroits du détail : le bouton et la phrase de l'en-tête, la puce
  « Acquittement à traiter », le grand anneau et ses étapes (`mail-ring-panel`), le bloc d'acquittement
  (`biology-ack-panel` : titre, pastille de statut, dernière action), et un second bouton « Marquer traité » dans la
  section « Étiquettes » du panneau (`side-panel-handled-btn`).
- Le panneau (`mail-side-panel`) a cinq sections : Traitement, Doublon, Patient, Pièces jointes, Étiquettes. Il
  s'ouvre à chaque message dès que la zone de lecture fait 1 000 px (`NARROW_READING_WIDTH_PX`), et ne retient pas le
  choix de la personne. Réduit, il cache les pièces jointes, les étiquettes et le patient.
- Hors de Weda, le détail ne nomme le patient que dans les résultats de biologie (`hasPatientSection`).
- La vue « Synthèse IA » (`mail-summary`) répète le titre, le patient, l'expéditeur et la date de l'en-tête.
- Serveur, inchangé par cette tâche : `MailHandlingRule.CanMarkHandled` refuse « Traité » tant qu'un compte rendu
  signalé et suivi n'est pas résolu (décision humaine du 2026-11-12, task-454). L'écran affiche alors l'avis « Ce
  compte rendu de biologie reste à acquitter » et son bouton « Acquitter » (`mail-handling-notice-ack`), qui ouvre la
  section « Traitement ». Résoudre le dernier compte rendu sort le message de « À traiter » (E2E-RING-002).
- Les parcours e2e de weda2 sont dans `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`.

### Cible, en un schéma (données fictives)

```
EN-TÊTE
 Objet  v2  Doublon  [Urgent — potassium critique] [Biologie] [+]      Répondre  Répondre à tous  Transférer
                                                                        Conversation · 3   Plus d'actions
 MARTIN Jeanne, née le 03/04/1959 (67 ans), F | Laboratoire des Tilleuls → moi et 2 autres
                                              | Document du 15/12/2026 · reçu le 16/12/2026 à 09:42
 Pièces jointes (2) : CR_biologie.pdf 184 Ko · IHE_XDM.zip 212 Ko, Document médical · Tout télécharger

AVIS (une ligne par demande)                          PANNEAU « Actions & dossier »
CORPS                                                  Traitement — J+1          (dépliée : un geste est attendu)
                                                         À traiter par [ Anne LEFEVRE ▾ ]
                                                         ✓ Reçu le 16/12 à 09:42
                                                         ● Pris connaissance        [Pris connaissance]
                                                         ○ Suite donnée  [Rappel patient] [Convocation] [Adressage confrère]
                                                         ○ Résolu                   [Marquer comme résolu]
                                                       Doublon potentiel — à vérifier        (repliée)
                                                       Patient — Rattaché au dossier         (repliée)
```

### Règles

**Cadre**

1. **Rien n'est perdu.** Tout élément affiché aujourd'hui dans le détail figure dans la table « Rien n'est perdu »
   plus bas, avec son emplacement d'arrivée. Un élément **déplacé** garde son texte, ses conditions d'affichage, son
   comportement, les appels de service qu'il déclenche et son `data-testid`. Seuls les doublons marqués « retiré »
   disparaissent, et leur information reste lisible à l'emplacement nommé.
2. **Aucune règle du serveur, aucun contrat, aucune route ne change.** api-mail n'est touché que par le catalogue e2e.
3. **La liste ne change pas** : ligne, filtres, actions au survol, actions groupées. Les avis en bas d'écran non
   plus (« Message traité — Annuler », avis d'attribution, avis de traitement et son bouton « Acquitter »).
   L'analyse proposait de retirer la pastille ⚠ de la ligne en mode anneau : c'est abandonné. Cette pastille est le
   repère de l'anomalie qui ne dépend pas de la couleur, et E2E-RING-002 la lit.
4. **Chaque lot livre l'emplacement d'arrivée avant de retirer l'ancien.**

**En-tête**

5. **Rangée 1 : objet, version, statuts du document, étiquettes, commandes.**
   - Objet : inchangé (mots cherchés surlignés, objet d'origine en infobulle). Les étiquettes ne le tronquent
     jamais : elles passent à la ligne.
   - Version « vN » : la pastille devient le bouton qui ouvre la version précédente, quand elle existe. Le lien
     « Version précédente » disparaît. Nom accessible : « Version N, ouvrir la version précédente ».
   - Statuts du document, écrits en toutes lettres à côté de l'objet : « Remplacé », « Annulé », et « Doublon » quand
     le doublon est confirmé. « Doublon » ouvre « Consulter et nettoyer ».
   - Étiquettes : mêmes pastilles qu'aujourd'hui (couleur, nom, retrait), puis un bouton « + » qui ouvre la saisie
     actuelle (suggestions, création, erreur). L'étiquette d'urgence écrit son explication à la suite de son nom ;
     trop longue, elle est coupée et le texte entier est dans l'infobulle et le nom accessible. Qui pose cette
     étiquette ne change pas (l'IA).
   - Commandes : Répondre, Répondre à tous, Transférer, Conversation (même condition d'affichage qu'aujourd'hui),
     Plus d'actions. « Plus d'actions » garde ses entrées (Annuler et remplacer, Exporter PDF et EML, Déplacer vers,
     Signaler, Texte brut, Supprimer) et reçoit « Imprimer » et « Synthèse IA ».
   - « Retour » (sans volet de lecture) : inchangé.
6. **Rangée 2 : patient, expéditeur et destinataires, dates.**
   - Patient : nom, date de naissance, âge, sexe, tirés du document médical comme le fait la ligne de la liste. C'est
     du texte, pas un lien.
   - Message écrit par un patient : la mention « PATIENT » et son identité, écrites comme aujourd'hui.
   - Documents de plusieurs patients : « N patients », leurs noms en infobulle. Chaque document nomme son patient
     dans le corps, comme aujourd'hui. L'en-tête ne présente jamais un seul d'entre eux comme « le » patient.
   - Aucun patient connu : rien.
   - Expéditeur : son nom ; son adresse est dans l'infobulle du nom et dans le détail déplié. Destinataires repliés
     en « moi et N autres » ; un clic déplie « À », « Cc » et l'adresse de l'expéditeur. La mention « envoyé par …
     pour le compte de … » reste visible.
   - Dates : la date et l'heure de réception. La date du document, « Document du JJ/MM/AAAA », seulement pour un
     document médical daté d'un autre jour (même règle que la liste, task-500 règle 9).
7. **Rangée 3 : pièces jointes**, seulement s'il y en a, toujours visible. Elle porte tout ce que porte la carte
   actuelle : le nombre, chaque fichier (icône, nom, taille, « Document médical », état sélectionné, « Télécharger »),
   et « Tout télécharger (ZIP) » à partir de 2 fichiers. Un clic ouvre l'aperçu, comme aujourd'hui. Au-delà de deux
   lignes de fichiers, « Afficher les N pièces jointes » déplie le reste.
8. **Quittent l'en-tête** : la rangée de puces, et tout ce qui dit ou change le traitement (règle 12).

**Avis au-dessus du corps**

9. **Une ligne par demande, sans texte permanent.**
   - « Message d'origine illisible », l'accusé de lecture (phrase, « Envoyer l'accusé », « Ne pas envoyer », résultat,
     erreur et sa référence) : inchangés.
   - Demande de suppression : une ligne par document, avec le titre du document, la date de la demande, la
     conséquence (« accepter masque le document du dossier patient ») et les boutons « Accepter » et « Refuser ». Le
     titre et l'explication de deux lignes disparaissent ; la conséquence reste visible au moment de décider.
   - Suppression traitée : une ligne, avec le titre du document, l'issue, la conséquence et la date de la demande.
     Elle reste au-dessus du corps : un document retiré par son expéditeur est une information de lecture.

**Panneau « Actions & dossier »**

10. **Trois cartes au plus** : « Traitement », « Doublon potentiel », « Patient ». Les sections « Pièces jointes » et
    « Étiquettes » quittent le panneau, et leurs icônes quittent le rail.
11. **Chaque carte se replie.** Repliée, elle montre un résumé à la place de son contenu, jamais en plus :
    - Traitement : l'état en clair de l'anneau (le texte que dit l'infobulle de l'anneau dans la liste) ;
    - Doublon potentiel : « à vérifier » ;
    - Patient : l'état du dossier (« Rattaché au dossier », « À vérifier », « Aucun dossier », « Recherche
      impossible », « Recherche… »), ou « Rattachement en attente », ou « Rattaché à la main à … ».
    Le bouton de pliage porte `aria-expanded`.
12. **Carte « Traitement » : le seul endroit du détail qui dit l'état de traitement et qui le change.**
    - Titre « Traitement ». À droite, l'ancienneté « J+N » ou « H+N » (mêmes seuils, même préférence « masquer
      l'ancienneté ») ; la phrase d'ancienneté passe dans l'infobulle et le nom accessible.
    - Une unité hors suivi garde son état écrit en clair, comme aujourd'hui (par exemple « Antérieur au suivi :
      aucune action attendue. ») : sans anneau, rien d'autre ne le dit.
    - Ligne « À traiter par » : la liste déroulante actuelle (`mail-assignee-select`, personnes de la boîte,
      « Retirer l'attribution »), et dessous la phrase d'attribution actuelle (`mail-assignment-label`). Mêmes
      conditions d'affichage.
    - Étapes : une liste par unité, comme `mail-ring-panel` les calcule aujourd'hui (une par compte rendu à
      acquitter, avec son titre s'il y en a plusieurs ; sinon celle du message). Libellés inchangés : Reçu, Lu,
      Traité ; ou Reçu, Pris connaissance, Suite donnée, Résolu. Chaque étape faite garde son auteur et sa date.
      L'étape en cours porte `aria-current="step"`.
    - Le grand anneau disparaît (`mail-detail-ring`, `mail-report-ring-*`) : les étapes disent l'avancement, et
      l'anneau reste dans la liste.
    - Compte rendu à acquitter : chaque bouton est sur la ligne de son étape. « Pris connaissance » sur l'étape 2 ;
      « Rappel patient », « Convocation », « Adressage confrère » sur l'étape 3 ; « Marquer comme résolu » sur
      l'étape 4. Mêmes boutons, mêmes conditions d'affichage et d'activation, même fenêtre de confirmation, même
      erreur et même « Réessayer ». Sous l'étape faite : l'action enregistrée, son auteur, sa date et sa note. Le
      texte « Arrivé avant le début du suivi… » reste.
    - Disparaissent du bloc d'acquittement, parce que l'étape le dit : le titre « Acquittement biologique
      (critique) », la pastille de statut, les libellés « Étape 2 », « Étape 3 — suite donnée », « Fermer la boucle »,
      et le bandeau « Acquittement résolu par … » avec son bouton « Masquer ».
    - Message sans compte rendu à acquitter : l'étape « Traité » porte le bouton « Marquer traité »
      (`mail-handled-btn`). Une fois traité, elle porte la phrase actuelle (`mail-handled-label` : « Traité par …
      (rôle) le … — geste ») et le bouton « Remettre à traiter » (`mail-to-handle-btn`).
    - Message dont les unités sont des comptes rendus : tant qu'un compte rendu reste à acquitter, la carte n'offre
      pas « Marquer traité ». Le geste qui ferme est « Marquer comme résolu » : il acquitte, et résoudre le dernier
      compte rendu sort le message de « À traiter », comme aujourd'hui. Dès que plus rien n'est à acquitter, le pied
      de la carte porte « Marquer traité » ou « Remettre à traiter », aux conditions d'aujourd'hui.
      Depuis la liste, « Traité » sur un tel message reste refusé par le serveur, avec le même avis et son bouton
      « Acquitter ».
      *Lecture retenue de « Marquer traité, valide l'acquittement ».* Si l'humain voulait que le bouton « Traité »
      écrive lui-même l'acquittement, c'est une règle du serveur qui change, et elle revient sur la décision du
      2026-11-12 (task-454) : hors de cette tâche.
    - Réponse envoyée, une seule ligne. Si le message a été traité par sa réponse, l'étape « Traité » porte la
      phrase actuelle (« … — répondu ») suivie de « Voir la réponse ». Sinon, sous les étapes, la ligne actuelle du
      bandeau : « Vous avez répondu à ce message le … » et « Voir la réponse » (`reply-banner`).
    - Le second bouton « Marquer traité » de la section « Étiquettes » disparaît (`side-panel-handled-btn`,
      `side-panel-to-handle-btn`) : c'est le même geste.
13. **Le panneau s'ouvre quand un geste est attendu.** Zone de lecture d'au moins 1 000 px (seuil actuel) :

    | Geste attendu | Carte dépliée |
    |---|---|
    | Boucle de traitement ouverte : message à traiter, ou compte rendu à acquitter | Traitement |
    | Doublon non tranché | Doublon potentiel |
    | Rattachement en attente, ou dossiers Weda « à vérifier » | Patient |

    - Au moins un geste attendu : le panneau est ouvert, les cartes concernées dépliées, les autres repliées.
    - Aucun geste attendu (message traité, envoyé, hors suivi) : le panneau est réduit à son rail.
    - Un geste qui devient attendu pendant la lecture (l'enrichissement apporte un compte rendu à acquitter) ouvre
      le panneau, sauf s'il a été fermé à la main sur ce message.
    - Ouvert ou fermé à la main, le panneau garde ce choix pour ce message pendant la session. Le choix ne se
      reporte pas sur les autres messages, et n'est pas enregistré.
    - Sous 1 000 px : le panneau part en rail et se superpose au corps une fois ouvert, comme aujourd'hui.
    - L'avis « Acquitter » en bas d'écran et les liens du tableau de bord ouvrent toujours la carte « Traitement ».
    - Rail : une icône par carte présente, le point « en attente » d'aujourd'hui, et en infobulle le titre de la
      carte suivi de son résumé.
14. **Carte « Doublon potentiel »** : affichée seulement tant que le doublon est à trancher, avec le document,
    l'original (date, expéditeur), « Consulter », « Confirmer », « Rejeter » et « Masquer ». La pastille « À vérifier »
    disparaît (le résumé le dit), et la phrase « Signalé à la réception… » passe dans l'infobulle du titre. Une fois
    le doublon confirmé, la carte disparaît et le statut « Doublon » de l'en-tête la remplace (règle 5).
15. **Carte « Patient » : les gestes sur le dossier.**
    - Inchangés : « Rattachement en attente — identité non qualifiée », son explication et son bouton par document ;
      « Rattaché à la main à … — par … », « Changer de patient », « Détacher » et sa confirmation ; l'état du dossier
      Weda, les dossiers « à vérifier » et leur bouton « Ouvrir » ; l'import dans le dossier Weda.
    - Un seul patient : son nom et sa date de naissance sont dans l'en-tête, la carte ne les répète pas. Le bouton
      que formait le nom (`weda-patient-open`, « Ouvrir le dossier dans Weda ») devient un bouton « Ouvrir le
      dossier », à côté de l'état, avec le même `data-testid`. Son erreur d'ouverture reste (`weda-patient-open-error`).
    - Plusieurs patients : la carte garde le nom de chaque patient devant son état. Sans lui, un état ne se
      rattache à personne.
    - L'identité d'un expéditeur patient quitte la carte pour l'en-tête (règle 6).

**Corps**

16. **Synthèse IA** : la vue garde le praticien cité et le texte. Son titre, le patient, l'expéditeur et la date
    disparaissent : l'en-tête de la page les dit. Elle porte un bouton « Revenir au message ».
17. **Mail d'un seul patient** : la vue Biologie n'écrit plus le libellé du patient au-dessus des résultats
    (`biology-document-patient`), l'en-tête le dit. **Mail de plusieurs patients** : chaque bloc de résultats et
    chaque en-tête de document garde le nom de son patient (task-534, E2E-BIO-010). C'est le seul changement de
    cette tâche dans `ui/biology` ; le reste de la vue Biologie est l'objet de task-543.
18. Le reste du corps ne change pas : onglets et leur mention « Rattaché », barre d'un document PDF (nom du fichier,
    bascule PDF / vue structurée, « Télécharger »), HPRIM, texte brut, corps HTML, aperçu d'une pièce jointe. La vue
    Biologie est l'objet de task-543.

### Rien n'est perdu — chaque élément d'aujourd'hui et son emplacement d'arrivée

| Aujourd'hui | Après |
|---|---|
| En-tête : objet, « Retour », Répondre, Répondre à tous, Transférer, Conversation, Plus d'actions et ses entrées | gardé |
| En-tête : pastille de version, lien « Version précédente » | la pastille ouvre la version précédente (règle 5) |
| En-tête : Imprimer, Synthèse IA | « Plus d'actions » (règle 5) |
| En-tête : liste « À traiter par », phrase « À traiter par … — attribué par … » | carte « Traitement » (règle 12) |
| En-tête : bouton « Traité » / « À traiter », phrase « Traité par … le … — geste » | étape « Traité » de la carte (règle 12) |
| En-tête : bandeau « Vous avez répondu… · Voir la réponse » | carte « Traitement », une ligne (règle 12) |
| En-tête : expéditeur, destinataires, copie, date, mention « pour le compte de » | gardé, destinataires repliables (règle 6) |
| En-tête : adresse de l'expéditeur | infobulle du nom et détail déplié (règle 6) |
| Puce « Acquittement à traiter » | retiré : la carte « Traitement », dépliée, le dit |
| Puce « N pièces jointes » | retiré : la rangée des pièces jointes le dit |
| Puces d'étiquettes | étiquettes de l'en-tête (règle 5) |
| Puce « Doublon potentiel » | retiré : la carte « Doublon potentiel », dépliée, le dit |
| Puce « Doublon confirmé » | statut « Doublon » à côté de l'objet |
| Avis : message illisible, accusé de lecture | gardé |
| Avis : demande de suppression, suppression traitée | une ligne chacun, mêmes informations (règle 9) |
| Panneau : titre, « Masquer », rail, point « en attente » | gardé |
| Rail : compteur de pièces jointes, icône d'étiquettes | retiré : les deux sections sont dans l'en-tête |
| Traitement : grand anneau | retiré : les étapes disent l'avancement |
| Traitement : étapes, auteur et date, titre du compte rendu, « hors suivi » | gardé |
| Traitement : phrase d'ancienneté | « J+N » au titre, phrase en infobulle |
| Acquittement : titre et pastille de statut, libellés de groupe, bandeau « résolu » | retiré : l'étape le dit |
| Acquittement : dernière action, auteur, date, note | sous l'étape faite |
| Acquittement : les cinq boutons, confirmation, erreur et « Réessayer », « Arrivé avant le suivi… » | gardé, sur la ligne de l'étape |
| Doublon : document, original, Consulter, Confirmer, Rejeter, Masquer | gardé |
| Doublon : pastille « À vérifier » / « Confirmé », phrase « Signalé à la réception… » | résumé de la carte, infobulle du titre |
| Patient : identité de l'expéditeur patient ; nom et naissance du dossier Weda | en-tête (règle 6) ; « Ouvrir le dossier » dans la carte |
| Patient : rattachement en attente, rattachement à la main, état Weda, dossiers à vérifier, import | gardé |
| Pièces jointes : nombre, ZIP, fichiers et leurs éléments | rangée 3 de l'en-tête (règle 7) |
| Étiquettes : pastilles, retrait, ajout | en-tête (règle 5) |
| Étiquettes : second bouton « Marquer traité » | retiré : celui de la carte « Traitement » |
| Synthèse IA : titre, patient, expéditeur, date | retiré : l'en-tête de la page le dit |
| Vue Biologie : libellé du patient, mail d'un seul patient | retiré : l'en-tête le dit ; gardé pour plusieurs patients (règle 17) |

Identifiants de test **retirés** avec leur élément : `mail-summary-chip-*`, `mail-detail-previous-version-link`,
`mail-detail-ring`, `mail-report-ring-*`, `biology-ack-title`, `biology-ack-status`, `side-panel-handled-btn`,
`side-panel-to-handle-btn`, `mail-side-panel-section-attachments`, `mail-side-panel-section-tags`. Tous les autres
sont gardés, à leur nouvel emplacement.

### Parcours e2e (catalogue `Api/Mail/e2e/scenarios.yml`)

Montent de version, weda2 seul (mobile « non-applicable », inchangé) :

- **E2E-DETAIL-004, v3.** Le compte rendu à acquitter, porteur d'une pièce jointe et d'une étiquette : l'en-tête nomme
  le patient, porte l'étiquette (ajoutée depuis l'en-tête) et la rangée des pièces jointes. Sur grand écran, le
  panneau s'ouvre sur la carte « Traitement » dépliée ; fermé à la main, il ne se rouvre pas sur ce message ; un
  message traité s'ouvre panneau réduit. Sur un écran de portable, le panneau part en rail, et son icône signale
  l'acquittement.
- **E2E-WEDA-002, v3.** Le nom du patient est dans l'en-tête ; la carte « Patient » montre l'état du dossier, les
  correspondances « à vérifier » et « Ouvrir le dossier ». Le reste du parcours ne change pas.

Montent de version, requis sur les deux clients. Leur texte nomme aujourd'hui un emplacement de weda2 qui change :

| Scénario | Nouvelle version | Ce que dit la nouvelle version |
|---|---|---|
| E2E-BIO-001 | v5 | les boutons d'acquittement sont sur la ligne de leur étape, dans « Traitement » |
| E2E-BIO-003 | v3 | idem |
| E2E-BIO-007 | v3 | « Antérieur au suivi » et les boutons sont dans « Traitement », sur la ligne de leur étape |
| E2E-RING-002 | v2 | « Rappel patient » et « Marquer comme résolu » se choisissent dans « Traitement », sans grand anneau |
| E2E-DETAIL-006 | v2 | la réponse se lit dans « Traitement », et « Voir la réponse » ouvre le message envoyé |

> **Arbitrage humain à confirmer avant `/start`** (décision de l'humain seul, catalogue e2e). Le mobile ne change
> qu'avec task-544. Ces cinq scénarios portent donc une **divergence temporaire `mobile`** : raison « le mobile
> adopte le bloc « Traitement » avec task-544 », tâche `task-544`. Sans cet accord écrit ici, `/develop` n'écrit
> aucune divergence et s'arrête (`questions/task-542.md`).
>
> **Accordé par l'humain le 2026-12-18 — A** (décision humaine, via pilote-forge) : monter E2E-BIO-001 v5, BIO-003 v3, BIO-007 v3, RING-002 v2 et DETAIL-006 v2, chacun avec une divergence temporaire `mobile`, raison « le mobile adopte le bloc « Traitement » avec task-544 », tâche `task-544`.

Restent verts **sans** changer de version, parce que les textes et les identifiants de test sont gardés :
E2E-DETAIL-001, E2E-DETAIL-003, E2E-ATTACH-001, E2E-ATTACH-002, E2E-TAG-001, E2E-TRIAGE-001, E2E-TRIAGE-007,
E2E-SHARED-003, E2E-ASSIGN-001, E2E-ASSIGN-002, E2E-RING-001, E2E-RING-003, E2E-RING-006, E2E-RECEIPT-002,
E2E-RECEIPT-003, E2E-PATIENT-002, E2E-CONV-001, E2E-BIO-010. Leur test weda2 peut devoir ouvrir le panneau avant de
lire une phrase : ce n'est pas un changement de l'attendu.

### Taille

La tâche dépasse sans doute 30 fichiers (règle 5). Elle reste une seule tâche : une validation par écran, décision
humaine du 2026-12-17. `/develop` travaille par lots, chacun avec ses tests, dans cet ordre : carte « Traitement »
(règle 12), ouverture du panneau et cartes repliables (règles 10, 11, 13), en-tête (règles 5, 6, 8, 16, 17), pièces
jointes (règle 7), avis (règle 9), doublon et patient (règles 14, 15).

### Hors périmètre

- La liste des messages, les filtres, la liste des dossiers, le sélecteur de boîte.
- La vue Biologie du corps : task-543. L'application mobile : task-544.
- Les fenêtres d'import dans Weda, de nettoyage des doublons et de rattachement patient : inchangées.
- Toute règle du serveur, dont le refus de « Traité » sur un compte rendu à acquitter.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur) ; api-mail inchangé hors catalogue e2e.
- [ ] Tests pass : `nx test mss-lib`, `nx test weda2` (0 échec) ; `ScenarioCatalogTests` d'api-mail verts.
- [ ] Aucun fichier modifié sous `Api/Mail/src`, ni dans `libs/mss/src/core/services` et `libs/mss/src/core/models` de
      client-angular : `git diff --stat` vide sur ces chemins, par rapport à la branche d'intégration.
- [ ] **Rien n'est perdu** : pour chaque ligne « gardé » ou déplacée de la table, un test de composant trouve
      l'élément à son emplacement d'arrivée, avec son texte et son `data-testid`. Pour chaque ligne « retiré », un test
      prouve que l'information reste lisible à l'emplacement nommé.
- [ ] Tests de composant, chacun vu rouge :
      - carte « Traitement » : boutons d'acquittement sur la ligne de leur étape ; action, auteur, date et note sous
        l'étape faite ; plus de grand anneau, de titre ni de pastille de statut ; « J+N » au titre, absent si la
        préférence masque l'ancienneté ;
      - « À traiter par » et sa phrase dans la carte, plus dans l'en-tête ; l'attribution et son retrait appellent
        les mêmes méthodes qu'aujourd'hui ;
      - « Marquer traité » sur l'étape « Traité » ; absent tant qu'un compte rendu reste à acquitter, présent au pied
        de la carte ensuite ; « Remettre à traiter » sur un message traité ; un seul bouton de traitement dans le
        détail ;
      - réponse : une seule ligne, « … — répondu » suivi de « Voir la réponse » quand la réponse a traité le
        message, la ligne du bandeau sinon ;
      - panneau : ouvert et carte dépliée pour chacun des trois gestes de la règle 13 ; réduit pour un message
        traité ; fermé à la main, il reste fermé sur ce message et s'ouvre sur le suivant qui attend un geste ; part
        en rail sous 1 000 px ; l'avis « Acquitter » ouvre la carte « Traitement » ;
      - carte repliée : le résumé de la règle 11, et pas le contenu ; `aria-expanded` suit ;
      - en-tête : patient unique nommé ; « N patients » pour plusieurs ; rien sans patient ; date du document
        seulement si elle diffère du jour de réception ; « Remplacé », « Annulé », « Doublon » confirmé ; pastille de
        version qui ouvre la version précédente ; destinataires repliés, puis dépliés avec l'adresse de
        l'expéditeur ;
      - étiquettes dans l'en-tête : retrait, ajout par « + », suggestion, création, erreur ; explication de
        l'étiquette d'urgence, entière dans le nom accessible ;
      - pièces jointes : rangée présente panneau réduit ; aperçu, téléchargement, ZIP à partir de 2 fichiers,
        « Document médical » ; « Afficher les N pièces jointes » au-delà de deux lignes ;
      - avis de suppression : une ligne par document, conséquence visible, « Accepter » et « Refuser » ; suppression
        traitée en une ligne au-dessus du corps ;
      - doublon : carte tant qu'il est à trancher, statut « Doublon » ensuite, qui ouvre « Consulter et nettoyer » ;
      - carte « Patient » : pas de nom pour un seul patient, « Ouvrir le dossier » ; le nom de chaque patient devant
        son état quand il y en a plusieurs ;
      - synthèse IA : plus de titre, de patient, d'expéditeur ni de date ; « Revenir au message » ;
      - vue Biologie : pas de libellé de patient pour un mail d'un seul patient ; le nom de chaque patient devant
        ses résultats pour un mail de deux patients ;
      - « Imprimer » et « Synthèse IA » dans « Plus d'actions », « Conversation » visible quand un fil existe.
- [ ] La liste est inchangée : aucun fichier de `mail-header` modifié.
- [ ] Les identifiants de test retirés sont exactement ceux de la liste ci-dessus ; `data-testid` sur tout élément
      interactif nouveau (pliage des cartes, « + », pastille de version, statut « Doublon », dépliage des
      destinataires et des pièces jointes, « Revenir au message », « Ouvrir le dossier »).
- [ ] Libellés en français, écrits comme les libellés existants du module MSS (pas de ngx-translate).
- [ ] Clavier : chaque geste déplacé reste atteignable au clavier, et le pliage d'une carte ne perd pas le focus.
- [ ] Scénario E2E-DETAIL-004 versionné (v3) dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il
      est requis (weda2), vu rouge puis vert.
- [ ] Scénario E2E-WEDA-002 versionné (v3), implémenté sur weda2.
- [ ] Scénarios E2E-BIO-001 (v5), E2E-BIO-003 (v3), E2E-BIO-007 (v3), E2E-RING-002 (v2), E2E-DETAIL-006 (v2) versionnés
      et implémentés sur weda2 ; divergence temporaire `mobile` déclarée vers `task-544`, **si l'humain l'a accordée**.
- [ ] Les scénarios listés « sans changer de version » sont verts sur weda2.
- [ ] Mesure (règle d'or 5), dans le `## Develop log`, sur le compte rendu de référence à 1 440 px, avant et après :
      nombre de commandes de l'en-tête, nombre de rangées de l'en-tête, nombre d'endroits du détail qui disent l'état
      de traitement, hauteur du corps visible sans défilement.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, fenêtre d'au moins 1 440 px de large.
- Données : un compte rendu de biologie à acquitter, avec deux pièces jointes et une étiquette d'urgence ; un courrier
  à traiter non attribué ; un message traité par une réponse ; un document sans INS ; un doublon potentiel ; un
  message portant une demande de suppression ; un mail qui porte les documents de deux patients.
- Référence visuelle : le schéma de cette tâche, et la planche « Vue complète — email sélectionné ».

1. Ouvrir le compte rendu de biologie. L'en-tête montre l'objet, la version, l'étiquette d'urgence avec son
   explication, puis le patient, le laboratoire et les dates, puis les deux pièces jointes. Aucune puce
   « Acquittement à traiter ».
2. Le panneau est ouvert, la carte « Traitement » dépliée, sans grand anneau. « Pris connaissance » est sur sa ligne.
   Le choisir, confirmer : l'étape affiche l'auteur et la date. Aucun bouton « Marquer traité » tant qu'il reste à
   acquitter.
3. « Marquer comme résolu » : l'étape « Résolu » est faite, la ligne de la liste porte la coche, et le pied de la carte
   propose « Remettre à traiter ».
4. Fermer le panneau à la main, ouvrir un autre message, revenir : le panneau est resté fermé. Les pièces jointes et
   les étiquettes sont toujours à l'écran.
5. Ouvrir le courrier à traiter : panneau ouvert, « À traiter par » en tête de la carte. Attribuer à une personne :
   la phrase d'attribution apparaît sous la liste, et l'anneau de la ligne porte ses initiales. « Marquer traité » :
   l'étape dit « Traité par … le … », et « Annuler » en bas d'écran fonctionne.
6. Ouvrir le message traité par une réponse : panneau réduit. L'ouvrir : l'étape « Traité » dit « … — répondu », et
   « Voir la réponse » ouvre le message envoyé. Une seule mention de la réponse.
7. Dans l'en-tête : retirer une étiquette, en ajouter une par « + » (suggestion, puis création). Cliquer « moi et N
   autres » : « À », « Cc » et l'adresse de l'expéditeur s'affichent.
8. « Plus d'actions » : « Imprimer » et « Synthèse IA » y sont. La synthèse ne répète ni l'objet ni le patient, et
   « Revenir au message » ramène au corps.
9. Document sans INS : la carte « Patient » est dépliée sur « Rattachement en attente ». Rattacher, puis « Détacher ».
10. Doublon potentiel : la carte est dépliée. « Confirmer » : la carte disparaît, « Doublon » apparaît à côté de
    l'objet et ouvre « Consulter et nettoyer ».
11. Demande de suppression : une ligne, la conséquence est lisible avant de cliquer « Accepter ».
12. Mail de deux patients : l'en-tête dit « 2 patients », et la carte « Patient » nomme chacun devant son état.
13. Réduire la fenêtre sous 1 000 px de lecture : le panneau part en rail, son icône signale le geste attendu.
14. Depuis la liste, « Traité » au survol d'un compte rendu à acquitter : l'avis « Ce compte rendu de biologie reste à
    acquitter » s'affiche, et « Acquitter » ouvre la carte « Traitement ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — ergonomie de la lecture, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : aucune donnée nouvelle. L'en-tête reprend les traits d'identité que l'écran affiche déjà (liste, corps,
  carte « Patient ») : nom, date de naissance, âge, sexe. L'identité d'un expéditeur patient s'écrit comme
  aujourd'hui. Identito-vigilance : un mail de plusieurs patients n'en présente aucun comme « le » patient (règle 6).
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — l'écran affiche ce que la personne voit déjà, et aucun geste n'est ajouté.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau. Les gestes déplacés (acquitter, traiter, attribuer, étiqueter, rattacher,
  accepter une suppression) appellent les mêmes routes et gardent leur trace au nom de leur auteur réel (règle 14 de `CLAUDE.md`).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle, rien de plus dans les journaux ni dans les infobulles que
  ce que l'écran affiche déjà.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches
> **Pré-flight** : bascule de `client-angular` fix/hpf-task-541-nuit-e2e-du-17-cle-de-session-du-harnais (task-541 en done-) → feature/nova-mss-weda-integration @e5cd65be.

- `api-mail` (pushed) : feat/hpf-task-542-vue-email-du-poste-une-information-un — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-542-vue-email-du-poste-une-information-un
- `client-angular` (pushed, TFS) : feat/hpf-task-542-vue-email-du-poste-une-information-un — depuis feature/nova-mss-weda-integration

## Develop log

- Serena : non utilisé (lecture ciblée du composant et des specs, recherches par git grep).
- **client-angular** `feat/hpf-task-542-vue-email-du-poste-une-information-un` @d3f07ee0, poussé (TFS).
  - `nx build weda2` : 0 erreur, 0 avertissement.
  - `nx test mss-lib` 222 fichiers / 2 713 tests verts ; `nx test weda2` 107 / 2 686 verts. Vert marqué (`green.py`).
  - ESLint : 0 erreur sur les fichiers touchés, e2e compris (avertissements préexistants : `max-lines`,
    `complexity`). Stylelint : 0 (doublon de sélecteur de `mail-ring-panel.scss` fusionné).
    `tsc` du projet e2e : 0 erreur. Contrôles mécaniques §Q 2b : aucun relevé.
  - Rien sous `libs/mss/src/core/` (gelé) : l'utilitaire d'en-tête est dans
    `features/mail/components/mail-detail/mail-detail-header.util.ts`.
- **api-mail** @62ce0aaf, poussé : catalogue seul (E2E-DETAIL-004 v3, E2E-WEDA-002 v3). `ScenarioCatalogTests` : 20 verts.
  Suite complète non rejouée (aucun code C#) : pas de marqueur vert.
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular).
- **Passe qualité §Q** : `hasDuplicates` et `allDuplicatesConfirmed` de `mail-detail` retirés (plus lus depuis le retrait
  du bandeau de doublon confirmé) ; build et suites rejoués verts.
- **Défaut trouvé en cours de route** (NG0950) : le détail lisait le résumé de la carte « Traitement » avant que
  l'entrée `mail` du panneau projeté soit posée. L'entrée est devenue optionnelle, avec gardes : sans cela, l'ouverture
  d'un message aurait planté.
- **Preuves par mutation** (défaut réinjecté, test vu rouge, fichier restauré à l'identique) : M1 « Marquer traité »
  proposé pendant un acquittement ; M2 bouton sur la mauvaise étape ; M3 panneau ouvert sans geste attendu ; M4 carte
  repliée qui montre résumé et contenu ; M5 choix manuel oublié au retour sur le message ; M6 patient unique non nommé ;
  M7 « moi » absent des destinataires ; M8 date du document le jour même ; M9 pièces jointes jamais repliées ; M10
  libellé d'accessibilité des étiquettes ; M11 « Revenir au message » de la synthèse ; M12 / M12b libellé patient de la
  vue Biologie ; M13 carte « Patient » qui répète le nom ; M14 réponse sur deux lignes ; M15 ancienneté qui ignore le
  réglage ; M16 carte « Traitement » toujours en attention ; M17 doublon confirmé qui garde sa carte ; M18 conséquence
  de la demande de suppression ; M19 bouton de traitement dans l'en-tête ; M20 libellé de l'attribution. Toutes rouges.
  Incident : la restauration automatique de M17 a visé une autre occurrence ; corrigée à la main et vérifiée au diff.
- **E2E weda2** : DETAIL-004 réécrit en v3 (en-tête, carte dépliée, fermeture à la main, message traité réduit,
  rail au portable) ; WEDA-002 en v3 (patient de l'en-tête). Sélecteurs retirés remplacés partout : étapes
  (`mail-ring-step-*`, `aria-current`, `data-done`) au lieu de `biology-ack-status` / `-title` et des grands anneaux ;
  `openSidePanelSection` déplie la carte repliée ; le geste de traitement et « À traiter par » s'ouvrent par la carte
  « Traitement ». BIO-001, BIO-003, BIO-007, RING-002 et DETAIL-006 sont adaptés côté weda2 **sans montée de version** :
  leur version et une divergence `mobile` attendent l'arbitrage humain (`questions/task-542.md`). Pas encore joués.
- **Mesure (règle d'or 5), compte rendu de référence à 1 440 px**, lue sur les gabarits :
  - commandes visibles de l'en-tête : 8 → 5 (Imprimer, Synthèse IA et le geste de traitement passent au menu ou à la
    carte « Traitement ») ;
  - endroits du détail qui disent l'état de traitement : 5 → 1 (libellé et boutons de l'en-tête, grand anneau, pastille
    de statut et titre d'acquittement, puce d'acquittement, boutons du panneau → la carte « Traitement ») ;
  - **non mesurés** : nombre de rangées rendues de l'en-tête et hauteur du corps visible sans défilement. Ils exigent la
    pile montée ; ils seront relevés au premier montage e2e de la task, après l'arbitrage.

### Après l'arbitrage (décision humaine du 2026-12-18, réponse A)

- api-mail @17590ada, poussé : E2E-BIO-001 v5, BIO-003 v3, BIO-007 v3, RING-002 v2, DETAIL-006 v2, chacun avec la
  divergence temporaire `mobile` (raison « le mobile adopte le bloc « Traitement » avec task-544 », tâche `task-544`).
  `ScenarioCatalogTests` : 20 verts.
- client-angular @3eec167b : versions des cinq tests weda2 alignées sur le catalogue. `tsc` e2e : 0 erreur ; ESLint :
  0 erreur. Build weda2 et suites rejoués avant le marquage du vert.

### Reprise 1 (revue anticipée, passage 1)

- **B1** — `mail-side-panel` rejoue la règle d'ouverture quand la lecture franchit le seuil de 1 000 px sur le même
  message (`lastNarrow`) : large → étroit replie au rail, étroit → large rouvre si un geste est attendu ; un choix
  fait à la main sur le message garde la main. Trois tests de composant, **vus rouges sur le code d'avant** (deux
  rouges : « devient étroite » et « redevient large » ; le troisième garde le choix manuel), verts après.
- **S2** — chaque carte est un `h3` qui porte son bouton (le libellé devient un `span`). Test vu rouge par mutation
  (titre remplacé par un `div`), restauré à l'identique.
- **S3** — flèche « à » de l'en-tête en `aria-hidden="true"`. Test vu rouge par mutation (`aria-label` remis).
- **S4** — identifiants retirés hors de la liste du task file, avec leur élément (règle 12) : `biology-ack-dismiss`,
  le libellé de statut d'acquittement, `mail-ring-aging` (remplacé par `mail-side-panel-badge-ring`). Aucun e2e ne les
  lit. `@example` de `support/weda.ts` mis à jour.
- **S5** — DETAIL-006 v2 : une seule branche, la réponse traite le message d'origine (task-454, `OutgoingMailService`) ;
  prémisse relue du serveur (`handling.isHandled`), puis « — répondu » et le seul lien « Voir la réponse ».
- **S6** — DETAIL-004 v3 retire le message traité qu'il dépose (`finally`). Que `mail-avec-pj` soit à traiter sera
  confirmé par `/e2e`.
- Serena : non utilisé, repli git grep (appelants de `applyOpeningRule` : le seul effet du composant).

### Reprise 2 (revue anticipée, passage 2)

- **B2** — DETAIL-004 v3, étape 3 refaite sur un message jamais fermé à la main : à 1 920 px, le message à traiter a le
  panneau ouvert par la règle (prémisse affirmée), puis 1 366 px sur le même message → rail. **Vu rouge sur la pile
  e2e montée** (`run.mjs --serve-only`) par mutation `newMessage || (widthChanged && Date.now() < 0)`, servie
  (relue dans le bundle du serveur de dev) : rouge sur « lecture étroite sur le même message : le panneau part en
  rail » ; restauré à l'identique, servi, vert. Premier essai de mutation invalide (variable devenue inutilisée,
  TS6133 : l'ancien bundle restait servi), repéré par la relecture du bundle (consigne `mutation-non-servie`).
  Prévention : `conventions/e2e.md`, nouvelle entrée `etat-manuel-ne-prouve-pas-la-regle`.
- **S7** — `show()` compte comme un choix fait à la main sur le message : une carte demandée (rail, avis, tableau de
  bord) n'est pas refermée par la première mesure étroite. Test de composant vu rouge sur le code d'avant, vert après.
- **S8** — le test « titre qui porte son bouton » couvre aussi la carte `duplicate`.
- **Scénarios weda2 joués sur la pile montée** : DETAIL-004, DETAIL-006, WEDA-002, BIO-001, BIO-003, BIO-007, RING-002
  verts ; et la liste « sans changer de version » (PATIENT-002, DETAIL-001, DETAIL-003, ATTACH-001, ATTACH-002,
  RECEIPT-002, RECEIPT-003, BIO-010, TAG-001, TRIAGE-001, TRIAGE-007, SHARED-003, CONV-001, ASSIGN-001, ASSIGN-002,
  RING-001, RING-003, RING-006) verte. Deux rouges au premier passage, corrigés dans le test seul : BIO-007 lisait la
  note du message (« Pour info ») au lieu de celle du compte rendu ; RING-001 lisait toute la ligne « Traité », qui
  porte désormais « Remettre à traiter ».
- Serena : non utilisé, repli git grep.

### Mesure complétée à la validation finale (règle d'or 5)

Les deux mesures restées « non mesurées » ont été prises sur la pile e2e montée (`--serve-only`), sur le compte rendu
de référence du seed (`cr-bio-a-acquitter`), fenêtre 1 440 × 900 : avant = `origin/feature/nova-mss-weda-integration`
(`e5cd65be`, arbre détaché le temps de la mesure), après = `a6fd8869`. Spec de mesure temporaire, jamais commitée ;
arbre rendu propre, branche de la task restaurée. Dans les deux états, le panneau est en rail à cette largeur.

| Mesure | Avant | Après |
|---|---|---|
| Commandes visibles de l'en-tête (capture) | 8 | 3 |
| Endroits qui disent l'état de traitement | 5 | 1 |
| Hauteur de l'en-tête (haut de l'objet → haut du corps) | 102 px | 194 px |
| Rangées de l'en-tête (lignes de texte distinctes) | 5 | 12 (≈ 7 rangées visuelles) |
| Corps visible sans défilement | 663 px | **576 px (− 87 px)** |

**Constat défavorable** : l'en-tête est plus haut et le corps visible perd 87 px. Cause : la rangée « Pièces
jointes » est désormais toujours dans l'en-tête (DOD : présente panneau réduit), et la ligne patient complète s'y
ajoute ; ils étaient avant dans le panneau, replié à cette largeur. Moins de commandes et un seul emplacement de l'état,
mais pas de hauteur gagnée. Remonté en arbitrage humain dans les PR.

### Reprise 3 après la recette humaine du 2026-12-18 (passage 5)

- frontend-design : appliqué (rangée des pièces jointes, liste de choix d'étiquette, « À traiter par » de la carte
  « Traitement », compteurs de la colonne des dossiers) ; retouches, sans plan : charte `@weda/design-system` inchangée,
  ombre `--ds-shadow-md` existante, aucun libellé nouveau.
- Serena : non utilisé, repli git grep (`mss-mail-attachment` : un appelant ; `mss-mail-assignee-picker` : détail et
  liste ; `mss-mail-folder-item` : liste des dossiers et des tags).
- **R1** — `mail-attachment` : plus de titre « Pièces jointes (N) » ; la rangée est un `role="group"` dont le nom
  accessible garde le nombre, et « Tout télécharger (ZIP) » vient au bout des fichiers. Test de composant **vu rouge**
  sur le code d'avant (`role` absent, titre présent), vert après ; E2E-DETAIL-004 v4 lit l'absence du titre.
- **R2** — `mail-tag.component.scss` : la liste de choix est en surimpression sous le champ (`position: absolute`,
  `top: 100%`, largeur du champ, `z-index`). Preuve demandée « test de composant » impossible : les styles d'un
  composant ne sont pas appliqués sous Vitest (`getComputedStyle(.tag-entry).position === ''`, prémisse rouge) ;
  prouvé par **E2E-DETAIL-004 v4** : la ligne patient ne bouge pas à l'ouverture de la liste, qui reste entière dans la
  vue. **Vu rouge par mutation servie** (seul le `.scss` d'avant remis, relu dans le bundle) : « la liste de choix ne
  déplace pas la ligne patient », 26,9 px ; restauré, vert. Prévention : `conventions/angular.md`
  `style-de-composant-absent-sous-vitest`.
- **R3** — la rangée « À traiter par » passe à la ligne (`flex-wrap`), le sélecteur rétrécit (`min-width: 0`,
  `max-width: 100 %` dans 16 rem) et son infobulle donne le nom entier de la personne attribuée. Test de composant de
  l'infobulle **vu rouge** sur le code d'avant ; E2E-DETAIL-004 v4 : le bord droit de la liste est dans la carte,
  **rouge sur le code d'avant** (« la liste « À traiter par » ne dépasse pas de la carte »), vert après.
- **R4** — `mail-folder-item` : chaque ligne réserve la place du menu (24 px, présent ou non), le compteur est poussé
  à droite (`margin-left: auto`, `flex-shrink: 0`), le nom rétrécit avant lui (`min-width: 0`), et la marge droite
  propre aux tags d'urgence est retirée. Nouveau scénario **E2E-FOLDER-008 v1** (weda2, mobile non-applicable :
  gabarit propre de la colonne des dossiers de weda2) : même bord droit, à 1 px, pour la boîte de réception et sa
  jauge, un dossier créé (avec son menu) et les tags, en mode « Non lus ». **Rouge sur le code d'avant** (4 px), vert
  après. Défaut antérieur à task-542, corrigé ici par décision humaine.
- **Défaut trouvé en vérifiant, né de task-542** : **E2E-RING-005** (hors périmètre e2e de la task, donc jamais joué)
  était rouge : il comparait l'infobulle de l'anneau au bandeau du détail, que task-542 n'affiche plus quand la réponse
  a traité le message (une ligne « … — répondu » sur l'étape « Traité »). Test weda2 adapté : le détail dit « répondu »
  sur l'étape « Traité », avec « Voir la réponse ». **Sans montée de version** : l'`attendu` du catalogue ne parle que
  de l'infobulle de la liste, toujours affirmée (« Vous avez répondu à ce message le … »). Vert sur la pile montée.
  Suite weda2 complète lancée pour trouver tout autre parcours du même cas (résultat ci-dessous).
- **Voie Angular complète** (`npm run e2e:mss`, montage neuf, sans périmètre, comme la nuit) : 128 verts, 1 flaky
  (E2E-SESSION, `socket hang up` du proxy du serveur de dev, vert au second essai), 1 rouge : **E2E-FOLDER-008**, dont la
  prémisse « un tag porte son compteur » dépendait de l'état du banc (aucun tag non lu sur un seed neuf). Corrigé
  dans le test : il dépose son propre message non lu, l'étiquette `Compteur-e2e`, et le retire à la fin. Revu vert sur
  une pile neuve, puis **rouge par mutation servie** (`mail-folder-item` d'avant la reprise remis : 4 px), restauré.
  Parité verte. Aucun autre parcours rouge : RING-005 était le seul cas.
- Premier essai de suite complète abandonné : lancé sur une pile déjà servie pendant un build concurrent, il tombait en
  `socket hang up` dès les premiers tests (outillage, pas de code).
- Catalogue api-mail : E2E-DETAIL-004 v3 → v4, E2E-FOLDER-008 v1 ; `ScenarioCatalogTests` 20 verts.
- client-angular : `mss-lib` 222 fichiers / 2 719 tests, `weda2` 107 / 2 686 verts ; `nx build weda2` vert ; ESLint
  0 erreur ; stylelint 0 sur les fichiers touchés ; `tsc` e2e 0. Prévention e2e : trois lignes « Trous du filet »
  (`conventions/e2e.md`).

### Synchronisation 1 (passage 8, recette du 2026-12-19 arrêtée en code 4) — poste

Jouée sur le poste par `/develop task-542 --synchro`, sur choix de l'humain. Aucune correction, aucune passe qualité.
`**Reprises**` reste à 3.

- **api-mail**
  - tête avant fusion : `6e9f8eb2615eb47db6175948caf95ff93aa13b86`
  - base avant fusion : `23b8a5ce27dc6e38651879eac4e7d0aa4c62c66a`
  - fusion : `d1c0fa55` (`git merge --no-ff origin/develop`, apporte `b093d4f9`, task-470)
  - conflits : aucun. `e2e/scenarios.yml` a fusionné tout seul.
  - code modifié en dehors de la fusion : aucun.
  - suites : build 0 avertissement, 0 erreur (42 s). Tests : 9 108 passés, 0 échec, 17 ignorés (domain 389,
    infrastructure 757, application 4 886, api 1 493, intégration 1 583 + 17 ignorés en 10 min 22 s). Vert marqué
    sur `d1c0fa55`, poussé.
- **client-angular**
  - tête avant fusion : `f56f7bca1ae3030a0660bda40164713de6d2cd91`
  - base avant fusion : `e5cd65bef93605ade39924e8cd472763350c457e`
  - fusion : `a108e69f` (`git merge --no-ff origin/feature/nova-mss-weda-integration`, apporte `53d8f055`,
    task-470)
  - conflit : `front/libs/mss/src/features/mail/components/mail-body/mail-body.component.html`, sur l'`<iframe
    class="medical-doc-pdf-frame">` du PDF d'origine. Résolution : la mise en forme sur plusieurs lignes de task-542
    garde l'attribut `data-testid="medical-doc-pdf-frame"` ajouté par task-470. Aucun comportement n'a eu à être
    choisi entre les deux côtés.
  - code modifié en dehors de la fusion : aucun.
  - suites : `npm ci` et `npm run build` verts. `npm test` : 12 projets sur 12 verts, dont `mss-lib` rejoué (1 min 9 s),
    les 9 autres repris du cache Nx sur des entrées inchangées. Vert marqué sur `a108e69f`, poussé.

## Sonar log

Sonar : non joué — aucun fichier analysé par Sonar dans api-mail (seul `e2e/scenarios.yml` change ; règle du
2026-11-19, task-485). Pas de tableau de KPIs : la dette d'api-mail n'est pas modifiée par cette task.

### Synchronisation 1

Sonar : analyse non rejouée. Seul le commit de fusion `d1c0fa55` est nouveau depuis la tête d'avant la fusion
(`git rev-list --no-merges HEAD ^6e9f8eb2 ^origin/develop` = 0). Chaque côté a été analysé dans sa propre task, et la
résolution est relue par `/review --code` (passage 9).

## Lint log

- `/lint-angular` (forge-1, 2026-12-18) : base `origin/feature/nova-mss-weda-integration`, ESLint lancé sur les 14 fichiers `.ts` de la task (contournement task-367 : `nx affected --projects=tag:scope:mss` ne restreint pas le périmètre).
- Baseline : **0 erreur**, 22 warnings (`jsdoc/require-example` ×18, `max-lines` ×3, `complexity` ×1), 0 auto-corrigeable.
- Itérations : 0 — rien à corriger, aucun commit. Le vert marqué par `/develop` sur `a6fd8869` reste valable (arbre inchangé).
- Reprise 3 (recette) : `nx affected -t lint --projects=tag:scope:mss` vert, et ESLint sur les fichiers `.ts` de la reprise (`a6fd8869..f56f7bca`) : **0 erreur**, 6 warnings existants (`jsdoc/require-example`, `complexity` du spec e2e). Itérations : 0, aucun commit.
- Synchronisation 1 (poste, 2026-12-19) : ESLint sur les 32 fichiers `.ts` du diff de la task contre
  `origin/feature/nova-mss-weda-integration`, après la fusion `a108e69f`. Résultat : **0 erreur**, 40 warnings
  existants, 0 corrigeable automatiquement. Le compte de warnings monte parce que la liste couvre aussi les fichiers
  e2e et les specs. Aucune itération, aucun commit. Le vert marqué par `/develop` sur `a108e69f` reste valable,
  l'arbre n'ayant pas changé.

## Lint mobile log

- skipped — client-mobile non listé dans `**Repos**` (aucun code mobile).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : indisponible (non appelé par le relecteur), repli git grep.
Contrats (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
Catalogue : DETAIL-004 v3, WEDA-002 v3, BIO-001 v5, BIO-003 v3, BIO-007 v3, RING-002 v2, DETAIL-006 v2, versions égales
à celles des tests weda2 ; divergences `mobile` vers task-544 au format du catalogue (arbitrage A).
Règle 1b : aucune route ni règle serveur ne change ; la preuve des parcours est l'e2e weda2, jouée par `/e2e`.

#### À corriger par la reprise

- **B1 (bloquant)** — `mail-side-panel.component.ts` : `narrow` part à `false` et ne passe à `true` qu'au premier
  rappel du `ResizeObserver`, après le premier passage de la règle d'ouverture ; la branche étroite ne replie que pour
  un nouveau message. Sous 1 000 px, à la première ouverture d'un message à traiter, ou quand la fenêtre rétrécit, le
  panneau reste superposé au contenu au lieu de partir en rail (règle 13). Corriger : au passage de large à étroit,
  sans choix manuel sur ce message, replier au rail. Test de composant vu rouge : monté large avec un geste attendu,
  puis `narrow` à `true` → le rail.
- S4 — trois identifiants retirés absents de la liste du task file (`biology-ack-dismiss`, le libellé de statut,
  `mail-ring-aging`) : le noter dans le `## Develop log` ; mettre à jour l'`@example` de `support/weda.ts` qui cite
  encore `biology-ack-status`.
- S5 — DETAIL-006 v2 choisit sa branche selon l'état lu du serveur : figer la branche attendue (prémisse relue).
- S6 — DETAIL-004 v3 : retirer le message `QA-E2E-Detail004-Traite-*` qu'il dépose (`inbox-laissee-en-l-etat`).
- S2 — titres de carte : mettre le bouton dans le `h3`, pas le `h3` dans le bouton.
- S3 — la flèche « à » entre expéditeur et destinataires : `aria-hidden="true"`.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : utilisé (9 recherches, `serena-angular`), complété par git grep.
Contrats : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
Reprise 1 relue d'abord : rien de cassé (choix manuel, rail, Échap, clic dans la lecture, `requestedSidePanel`,
`ResizeObserver` à valeur égale, `h3` sans effet de style). B1, S2 à S6 corrigés, preuves consignées. Aucune récidive.

#### À corriger par la reprise

- **B2 (bloquant)** — `functional.e2e.ts`, DETAIL-004 v3, étape 3 : à 1 366 px, « le panneau est en rail » est vrai
  parce que le panneau a été fermé à la main sur ce message à l'étape 2 ; retirer `widthChanged` laisse le test vert.
  Le comportement de B1 n'a pas de preuve de parcours (règle 1b, côté frontend). Refaire l'étape sur un message à
  traiter jamais fermé à la main (ouvert à 1 920 px, panneau ouvert, puis 1 366 px → rail), preuve rouge par mutation
  (`widthChanged` retiré, scénario rejoué seul), et entrée dans `conventions/e2e.md` : un état obtenu par un geste
  manuel ne prouve pas la règle automatique.
- S7 — `show()` (icône du rail, avis « Acquitter », lien du tableau de bord) avant la première mesure : la mesure
  étroite qui suit referme ce que `show()` vient d'ouvrir. Faire compter `show()` comme un choix fait à la main sur le
  message, avec un test vu rouge.
- S8 — le test « titre qui porte son bouton » couvre aussi la carte `duplicate`.

#### Arbitrage humain

Aucun.

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

- approved at : client-angular `a6fd8869`, api-mail `17590ada`.
- Relecteur : sous-agent `reviewer`. Serena : indisponible (non chargé par le relecteur), repli git grep (7 recherches).
- Contrats : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Reprise 2 relue d'abord : `show()` enregistré comme choix fait à la main, vérifié sur ses deux appelants (icône du
  rail, avis « Acquitter » via `requestedSidePanel`) contre la règle 13 ; specs et e2e compatibles. B2, S7, S8
  corrigés, preuves consignées. Aucune récidive.
- Règle 1b (frontend) : B1 prouvé par DETAIL-004 v3 étape 3, vue rouge par mutation servie ; S7 par test de composant.
- Suggestions non bloquantes : sélecteur « Traité par » de RING-001 à limiter à la carte « Traitement » ;
  `vi.useRealTimers()` en `afterEach` dans la spec du panneau.

### Passage 4 (validation finale) — APPROVED

- Build + tests : client-angular, vert de /develop réutilisé (`a6fd8869`, `green.py check` 0) ; api-mail rejoué
  (aucun marqueur) : build 0 avertissement, 8 859 tests verts, 0 échec (dont intégration 1 555 + 18 ignorés), vert
  marqué par /review sur `17590ada`.
- Diff depuis l'approbation : vide sur les deux dépôts (`/sonar` sauté, `/lint-angular` sans correction, `/lint-mobile`
  sauté) : rien de nouveau à relire, relecteur non relancé.
- DOD : `Api/Mail/src` inchangé (seul `e2e/scenarios.yml`) ; `libs/mss/src/core/services|models` inchangés ; aucun
  fichier `mail-header` modifié ; 7 scénarios montés de version au catalogue = les 7 du `## E2E log` ; divergences
  `mobile` vers task-544 accordées par l'humain (2026-12-18). Les points d'observation vont au Manual Test Plan.
- Règle 1b : aucune route ni règle serveur ne change ; parcours prouvés par l'e2e weda2 (`## E2E log` vert).
- Contrats (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Synchronisation : api-mail déjà à jour avec `origin/develop`, client-angular déjà à jour avec
  `origin/feature/nova-mss-weda-integration`.
- DOD « Mesure » : trouvée incomplète à cette validation (rangées et hauteur « non mesurées » depuis /develop) ;
  mesurée ici avant / après sur la pile e2e (`## Develop log`, « Mesure complétée à la validation finale »). Résultat
  défavorable sur la hauteur : arbitrage humain ouvert ci-dessous, non bloquant (la DOD exige la mesure, pas un gain).
- Taille : la PR client-angular modifie 49 fichiers (plafond indicatif ~30) — refonte d'un seul écran, specs comprises.

#### Arbitrage humain (ouvert au merge)

- **Hauteur de l'en-tête** : à 1 440 px, l'en-tête passe de 102 à 194 px et le corps visible de 663 à 576 px (− 87 px),
  parce que les pièces jointes et la ligne patient y sont désormais toujours. La DOD demandait la mesure, pas un gain ;
  l'objectif (« lire d'abord l'information médicale ») est atteint sur le nombre de commandes (8 → 3) et sur l'état de
  traitement (5 endroits → 1), pas sur la hauteur. Recommandation de la forge : accepter, et ouvrir une task de
  compactage (pièces jointes sur la ligne de l'expéditeur, ou repliées au-delà d'une) si la recette le confirme.

### Passage 5 (recette humaine du 2026-12-18) — CHANGES REQUESTED

Constats de la recette sur le poste : détail dans `## Retours de recette`.

#### À corriger par la reprise

- R1 — retirer le titre « Pièces jointes (N) » de la rangée des pièces jointes de l'en-tête : les fichiers sont visibles,
  le titre coûte une ligne (Retours de recette, R1).
- R2 — la liste de choix d'étiquette (« + ») s'ouvre par-dessus le contenu, sans rien décaler (Retours de recette, R2).
- R3 — la liste « À traiter par » de la carte « Traitement » tient dans la largeur du panneau (Retours de recette, R3).
- R4 — les compteurs « À traiter » et « Non lus » des dossiers et des étiquettes s'alignent tous à droite, sur une même
  colonne, quel que soit le niveau d'imbrication (Retours de recette, R4 ; hors du périmètre d'origine, ajouté par
  décision humaine du 2026-12-18).

#### Arbitrage humain

- **Hauteur de l'en-tête** (passage 4) : tranché le 2026-12-18 par la recette. La rangée des pièces jointes reste dans
  l'en-tête, sans son titre (R1). Pas d'autre compactage demandé dans cette reprise.
- **Constat R4** : défaut déjà présent sur `feature/nova-mss-weda-integration`, que task-542 ne touche pas. L'humain a
  décidé le 2026-12-18 de le corriger dans cette reprise plutôt que par une task à part.

### Passage 6 (revue anticipée, après la reprise 3 de la recette) — APPROVED

- approved at : client-angular `f56f7bca`, api-mail `6e9f8eb2`.
- Relecteur : sous-agent `reviewer`. Serena : indisponible (non chargé par le relecteur), repli git grep (7 recherches).
- Contrats (`contract_impact.py check`, rc 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Reprise relue d'abord : second appelant de `mss-mail-assignee-picker` (barre d'actions groupées de la liste) inchangé ;
  `mss-mail-attachment` à un seul appelant, plus aucune référence au titre ; `mss-mail-folder-item` (arbre récursif et
  tags) : la case réservée garde le compteur à droite ; liste d'étiquettes positionnée sur `.tag-entry`, rien ne la coupe.
- R1 à R4 corrigés ; règle 1b (frontend) : R1 et R3 par specs vues rouges, R2 par DETAIL-004 v4 (mutation servie
  26,9 px), R3 et R4 par e2e vus rouges (FOLDER-008 v1 : 4 px). Catalogue cohérent avec les `scenario(…)` du spec.
- Aucune récidive des passages précédents.

#### Suggestions (non bloquantes)

- S1 — compteurs des tags décalés d'une barre de défilement classique (Chrome Windows) quand la liste des tags défile ;
  invisible en headless. À vérifier à la recette (piste : `scrollbar-gutter: stable` des deux côtés).
- S2 — FOLDER-008 ne crée pas de sous-dossier ; l'imbrication ne joue que sur la gauche de la ligne.
- S3 — FOLDER-008 prépare ses données avant le `try` : un échec d'attente laisserait un message non lu et le mode
  « Non lus ».
- S4 — RING-005 : texte « attendu » du catalogue à mettre à jour (le bandeau ne s'affiche plus après réponse).
- S5 — liste d'étiquettes à la largeur du champ (~150 px) : un nom long passe à la ligne.

### Passage 7 (validation finale, après la reprise 3 de la recette) — APPROVED

- Build + tests : api-mail rejoué (`green.py check` 1 : 17590ada → 6e9f8eb2) — build 0 avertissement, 8 859 tests verts,
  0 échec (dont intégration 1 555 + 18 ignorés), vert marqué par /review sur `6e9f8eb2` ; client-angular rejoué
  (`green.py check` 1 : 493c558e → f56f7bca) — `npm ci`, build et 12 projets de tests verts (cache Nx : seul le spec
  e2e a changé), vert marqué par /review sur `f56f7bca`.
- Diff depuis l'approbation du passage 6 : vide sur les deux dépôts (`/sonar` sauté, `/lint-angular` sans correction,
  `/lint-mobile` sauté) : relecteur non relancé.
- DOD et 4b : `## E2E log` vert, « socle + 8 scénarios » = les 8 identifiants nouveaux ou montés de version du
  catalogue (7 montés + E2E-FOLDER-008 v1) ; flaky DETAIL-004 (proxy de dev) inscrit au registre.
- Règle 1b : aucune route ni règle serveur ne change ; R1–R4 prouvés par specs et e2e (passage 6).
- Contrats : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Synchronisation : api-mail à jour avec `origin/develop`, client-angular à jour avec
  `origin/feature/nova-mss-weda-integration`.
- PR mises à jour (reprise après recette) : api-mail #418 (`gh pr edit`), client-angular 12648 (`pr.sh create`,
  idempotent) ; label `awaiting-human-merge` sur les deux.

### Passage 8 (synchronisation avec feature/nova-mss-weda-integration, constatée par la recette du 2026-12-19) — CHANGES REQUESTED

`/recette task-542` arrêtée en code 4 : la branche client-angular ne fusionne pas avec sa branche d'intégration.
La relance se fait sur le poste par `/develop task-542 --synchro` (choix de l'humain, le 2026-12-19).

- **client-angular** : 1 commit arrivé sur `origin/feature/nova-mss-weda-integration`, `53d8f055` (task-470, mergée).
  Fichier en conflit : `front/libs/mss/src/features/mail/components/mail-body/mail-body.component.html`. Seule ligne
  en cause : l'`<iframe class="medical-doc-pdf-frame">` du PDF d'origine. task-470 y ajoute
  `data-testid="medical-doc-pdf-frame"`, task-542 l'éclate sur plusieurs lignes (mise en forme du gabarit).
- **api-mail** : 1 commit arrivé sur `origin/develop`, `b093d4f9` (task-470). La fusion se fait sans conflit, mais
  doit être faite elle aussi.

#### À corriger par la reprise

- S1 — synchroniser les deux dépôts avec leur branche d'intégration (`git merge`, règle 4). Dans `mail-body.component.html`,
  garder la mise en forme de task-542 **et** le `data-testid="medical-doc-pdf-frame"` de task-470 (repère utilisé par
  les tests de task-470). Build et suite complète rejoués sur les deux dépôts.

#### Arbitrage humain

- Aucun nouveau.

### Passage 9 (revue de la synchronisation) — APPROVED

- approved at : client-angular `a108e69f`, api-mail `d1c0fa55` (les SHA des fusions de la synchronisation 1).
- Relecteur : sous-agent `reviewer`. Serena : utilisé (2 recherches : `find_referencing_symbols` sur
  `MailBodyComponent/loadPdf` et sur `MailBodyComponent/patientInHeader`). Le reste est vérifié par git grep et
  `git show`.
- Contrats (`contract_impact.py check`, rc 0) : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun
  impact. Les avertissements de lecture tolérante ne changent pas.
- **client-angular** (`git show --remerge-diff a108e69f`) : un seul conflit, résolu par 1 insertion et 4 suppressions.
  La mise en forme de task-542 est gardée, et le `data-testid="medical-doc-pdf-frame"` de task-470 aussi. Ce repère
  sert à E2E-ATTACH-003.
  - Deux fichiers ont été fusionnés automatiquement : `mail-body.component.ts` et `functional.e2e.ts`. Les règles des
    deux côtés sont intactes :
    - les ajouts de chaque côté sont dans des zones distinctes ;
    - le PDF est toujours désigné par `pdfAttachmentGuid`, comme le veut task-470 ;
    - les tests DETAIL-007 et ATTACH-003 sont présents, et tous leurs sélecteurs existent dans l'arbre fusionné ;
    - les retraits de `openSidePanelSection('attachments')` faits par task-542 ne touchent aucun test de task-470.
- **api-mail** (`--remerge-diff d1c0fa55` vide) : `e2e/scenarios.yml` a été fusionné automatiquement sans
  entrelacement. DETAIL-006 v2 garde ses divergences, puis viennent DETAIL-007 et ATTACH-003. Aucun identifiant n'est
  en double et le catalogue se charge (134 scénarios).
- Règles 4a et 4b : sans objet pour une résolution. Aucun test d'un côté ou de l'autre n'a été supprimé ni affaibli.

#### Suggestions (non bloquantes)

- S1 : `mail-body.component.patient.spec.ts:89-90` simule encore `downloadAttachment`, alors que le chemin de
  task-470 passe par `downloadMedicalDocumentPdf`. Ce faux est sans effet, car aucune assertion ne porte sur le PDF.
  Le défaut existait déjà sur la branche d'intégration et ne vient pas de la fusion.

### Passage 10 (validation finale, après la synchronisation 1) — APPROVED

- Build et tests : non rejoués, les marqueurs verts couvrent exactement ce code (`green.py check` = 0 sur les deux
  dépôts). api-mail : vert de /develop réutilisé (`d1c0fa55`), 9 108 tests passés et 0 échec. client-angular : vert de
  /develop réutilisé (`a108e69f`), build vert et 12 projets de tests verts.
- Diff depuis l'approbation du passage 9 : vide sur les deux dépôts. `/sonar` a sauté (synchronisation), `/lint-angular`
  n'a rien corrigé et `/lint-mobile` a sauté. Le relecteur n'a donc pas été relancé.
- DOD : inchangée depuis le passage 7, la fusion n'ajoutant aucun comportement. Règle 1b : sans objet (aucune route ni
  règle serveur ne change).
- 4b : `## E2E log` vert (porte 0). Il couvre le socle, les 8 scénarios nouveaux ou montés de version du catalogue de la
  task et les 2 apportés par la synchronisation (DETAIL-007, ATTACH-003).
- Contrats (passage 9, même HEAD) : api-mcp, client-mobile et client-angular sans impact.
- Synchronisation : api-mail à jour avec `origin/develop` (0 commit de retard), client-angular à jour avec
  `origin/feature/nova-mss-weda-integration` (0 commit de retard). Rien à pousser.
- PR mises à jour, corps en tête « Synchronisation avec l'intégration du 2026-12-19 » : api-mail #418 (`gh pr edit`) et
  client-angular 12648 (`pr.sh create`, idempotent). Label `awaiting-human-merge` sur les deux.

## E2E log

### Synchronisation 1 (2026-12-19, poste)

Socle + 8 scénarios créés + 2 apportés par la synchronisation (`--since-base 23b8a5ce`). Les 8 créés ou montés de
version par la task : E2E-BIO-001 (v5), E2E-BIO-003 (v3), E2E-BIO-007 (v3), E2E-DETAIL-004 (v4), E2E-DETAIL-006 (v2),
E2E-FOLDER-008 (v1), E2E-RING-002 (v2), E2E-WEDA-002 (v3). Les 2 apportés par task-470 : E2E-DETAIL-007 (v1) et
E2E-ATTACH-003 (v1).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché (fusion de develop) | ✅ verte (jouée, avec angular) | 8 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 19 s |
| angular | client-angular et api-mail touchés (fusions) | ✅ verte (jouée, avec mobile) | 12 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 15 s |

- Phases :
  - mobile : build 7 s, reset 1 s, apphost 41 s, seed 22 s, suite 83 s, parité 0 s, démontage 3 s ;
  - angular : backend 72 s, suite 122 s, parité 0 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task, fusion `d1c0fa55`. client-angular @ `a108e69f`
  (fusion), client-mobile @ develop `6bae283b`.
- Porte `gate` : code 0.
- Flaky : aucun. Quarantaines : aucune.
- Divergences ouvertes : 5, toutes côté mobile et résorbées par task-544, qui est encore en `todo-` : rien à retirer.
- Parcours touchés sans spec e2e modifié : aucun.
- Démontage : complet (ports libres, aucun conteneur e2e résiduel).

Socle + 10 scénarios créés : E2E-ATTACH-003, E2E-BIO-001, E2E-BIO-003, E2E-BIO-007, E2E-DETAIL-004, E2E-DETAIL-006,
E2E-DETAIL-007, E2E-FOLDER-008, E2E-RING-002, E2E-WEDA-002

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

Matrice de parité : 12 scénarios, tous verts côté angular. Côté mobile, 7 sont verts, dont DETAIL-007 et ATTACH-003 ;
les 5 scénarios en divergence task-544 y restent à leur version précédente ; DETAIL-004, FOLDER-008, WEDA-001 et WEDA-002
ne sont pas requis sur mobile. **Parité : verte**.

### Passage précédent (reprise 3, avant la synchronisation)

Rejoué après la reprise 3 (recette humaine du 2026-12-18). Socle + 8 scénarios créés ou montés de version — E2E-BIO-001 (v5), E2E-BIO-003 (v3), E2E-BIO-007 (v3), E2E-DETAIL-004 (v4), E2E-DETAIL-006 (v2), E2E-FOLDER-008 (v1), E2E-RING-002 (v2), E2E-WEDA-002 (v3).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché (catalogue) | ✅ verte (jouée, avec angular) | 6 verts, 0 flaky, 0 rouge, 0 quarantaine | 6 min 40 s |
| angular | client-angular et api-mail touchés | ✅ verte (jouée, avec mobile) | 10 verts dont 1 flaky, 0 rouge, 0 quarantaine | 6 min 37 s |

- Phases : mobile — build 19 s, reset 1 s, apphost 34 s, seed 42 s, suite 148 s, parité 1 s, démontage 2 s ; angular — backend 96 s, suite 300 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (6e9f8eb2) ; client-angular @ f56f7bca ; client-mobile @ develop 2c1bc227
- Flaky : E2E-DETAIL-004 (angular), 1er essai `socket hang up` du proxy weda2 sur un appel de préparation, vert au 2e ; inscrit au registre des flaky de `conventions/e2e.md`
- Quarantaines : aucune
- Divergences ouvertes : 5 (mobile, task-544, décision humaine du 2026-12-18)
- Parcours touchés sans spec e2e modifié : aucun (`functional.e2e.ts` modifié)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 8 scénarios créés : E2E-BIO-001, E2E-BIO-003, E2E-BIO-007, E2E-DETAIL-004, E2E-DETAIL-006, E2E-FOLDER-008, E2E-RING-002, E2E-WEDA-002

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « détail — une information, un emplacement : en-tête, carte « Traitement », panneau fermé à la main » (E2E-DETAIL-004)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-001 | 5 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ (v4) · divergence (task-544) |
| E2E-BIO-003 | 3 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ (v2) · divergence (task-544) |
| E2E-BIO-007 | 3 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ (v2) · divergence (task-544) |
| E2E-DETAIL-004 | 4 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ⚠️ flaky | — |
| E2E-DETAIL-006 | 2 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ (v1) · divergence (task-544) |
| E2E-FOLDER-008 | 1 | headless | Les compteurs des dossiers et des tags s'alignent sur une même colonne | ✅ | — |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 3 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-RING-002 | 2 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ (v1) · divergence (task-544) |

**Divergences temporaires ouvertes** (5) :

- E2E-BIO-001 [mobile] — le mobile adopte le bloc « Traitement » avec task-544 — résorbée par task-544
- E2E-BIO-003 [mobile] — le mobile adopte le bloc « Traitement » avec task-544 — résorbée par task-544
- E2E-BIO-007 [mobile] — le mobile adopte le bloc « Traitement » avec task-544 — résorbée par task-544
- E2E-DETAIL-006 [mobile] — le mobile adopte le bloc « Traitement » avec task-544 — résorbée par task-544
- E2E-RING-002 [mobile] — le mobile adopte le bloc « Traitement » avec task-544 — résorbée par task-544

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/418 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12648 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`
- Ordre de merge (règle 11) : api-mail puis client-angular, ensemble.

## Retours de recette

### Recette du 2026-12-18 — **ko** (humain, poste)

- **Montée** en 118 s par `Tools/recette/recette.py` :
  - api-mail `17590ada` et client-angular `a6fd8869`, sur `feat/hpf-task-542-vue-email-du-poste-une-information-un` ;
  - client-mobile `2c1bc22`, sur `develop` (non touché par la task).
- **Boîte** : Virginie (`virginie.medecinrpps0062267@…`). Mails proposés :
  - biologie à acquitter, Urgent, 2 pièces jointes : UID 5283 ;
  - courrier : UID 16158 ;
  - traité par une réponse : UID 16342 ;
  - deux patients sans INS : UID 16345 ;
  - doublon : UID 16302.
- **Fin** : bases de dev restaurées.

**Vérifié conforme** : l'humain n'a remonté que les quatre écarts ci-dessous, sans détailler le reste du Manual Test
Plan point par point.

**À corriger par la reprise**

- **R1 — le titre « Pièces jointes (N) » coûte une ligne.**
  - **Constat** : la rangée des pièces jointes porte un titre « Pièces jointes (1) » au-dessus des fichiers. Les
    fichiers sont visibles juste en dessous, et le titre ne dit rien de plus. Capture de la recette sur le compte
    rendu d'examens biologiques de PAT-TROIS DOMINIQUE (UID non relevé) : titre, puis la carte `IHE_XDM.ZIP 12.8 Ko`.
  - **Cause** : `mail-attachment.component.html`, ligne 2 (`<div class="attachments-title">`, ligne 4 :
    `Pièces jointes ({{ attachments.length }})`).
  - **Attendu** : la rangée montre directement les fichiers, sans titre ni nombre. « Afficher les N pièces jointes »
    reste au-delà de deux lignes, et le nom accessible de la rangée reste lisible par un lecteur d'écran.
  - **Preuve** : test de composant vu rouge (le titre est présent sur le code d'avant), et scénario du catalogue qui
    lit la rangée monté de version s'il affirme le titre.
- **R2 — la liste de choix d'étiquette décale tout l'en-tête.**
  - **Constat** : « + » ouvre le champ « Nom du tag… », et la liste des suggestions (Consultation, Pour info,
    Vaccination…) s'insère dans le flux. Elle pousse vers le bas la ligne patient, les pièces jointes et le corps.
  - **Cause** : `mail-tag.component.scss`. `.tag-entry` est en `position: relative`, mais `.tag-suggestions` est un
    bloc en flux (`display: flex`, sans `position: absolute`).
  - **Attendu** : la liste s'ouvre en surimpression sous le champ, au-dessus du contenu, comme une liste déroulante.
    Rien ne bouge sous elle, et elle reste entière à l'écran (au bord droit et en bas de la vue).
  - **Preuve** : test de composant vu rouge, qui lit le positionnement de la liste. Si un scénario e2e couvre l'ajout
    d'étiquette, il vérifie que la ligne patient ne bouge pas à l'ouverture de la liste (trou du filet, ligne dans
    `conventions/e2e.md`).
- **R3 — la liste « À traiter par » dépasse du panneau.**
  - **Constat** : dans « Actions & dossier », carte « Traitement », la liste « À traiter par… » est coupée par le bord
    droit du panneau.
  - **Cause** : dans `mail-detail.component.html` (vers la ligne 793), `.mail-detail-assignee` est une rangée flex qui
    met le libellé « À traiter par » et `mss-mail-assignee-picker` côte à côte. Le sélecteur a `max-width: 16rem`
    (`mail-assignee-picker.component.scss`), donc plus que la place que le panneau laisse à côté du libellé, et ni le
    composant ni la rangée ne peuvent rétrécir (`min-width: 0`). Le composant venait de la barre d'outils de l'en-tête ;
    task-542 l'a déplacé dans le panneau, plus étroit.
  - **Attendu** : la liste tient dans la carte à la largeur la plus étroite du panneau (rail exclu). Le libellé passe
    au-dessus si la place manque, et un nom long est tronqué avec son nom complet en infobulle.
  - **Preuve** : test de composant ou e2e vu rouge, qui lit que la liste ne dépasse pas de la carte à la largeur
    minimale du panneau.
- **R4 — les compteurs des dossiers et des étiquettes ne sont pas alignés.**
  - **Constat** : dans la colonne « Dossiers » et « Tags », en mode « À traiter », les compteurs ne sont pas sur une
    même colonne. Biologie2026 (sous Demo) a son « 7 » plus à gauche que le « 47 » d'INBOX. Les compteurs des
    étiquettes (Biologie 34, Professionnel de santé 47, Important 10, Urgent 16) ne s'alignent ni entre eux ni avec
    ceux des dossiers. La jauge de rafraîchissement d'INBOX occupe aussi une place que les autres lignes n'ont pas.
  - **Cause probable**, à confirmer par la reprise : `mail-folder-item.component.html` et `.scss`. `.folder-item` est
    une rangée flex dont le badge suit le nom. Le retrait d'imbrication et la jauge (`.refresh-gauge`, 24 px)
    décalent la fin de ligne, et les étiquettes ont leur propre gabarit dans `mail-folder-list`. **Défaut antérieur
    à task-542** : ces fichiers ne sont pas dans son diff, et leur dernière modification vient de task-524.
  - **Attendu** : tous les compteurs, de dossiers comme d'étiquettes, s'alignent à droite sur une même colonne, quels
    que soient l'imbrication, la jauge et la longueur du nom. Un nom long est tronqué avant le compteur.
  - **Preuve** : test de composant vu rouge, qui compare le bord droit des compteurs d'un dossier imbriqué, d'INBOX
    avec sa jauge, et d'une étiquette.

**Arbitrage humain**

- 2026-12-18 : la hauteur de l'en-tête (arbitrage ouvert au passage 4) se règle par R1. Pas d'autre compactage dans
  cette reprise.
- 2026-12-18 : R4 entre dans la reprise de task-542, bien qu'il ne vienne pas de cette task.
- Hors task, noté pour un `/po` et rédigé le 2026-12-18 en **task-545** : en mode Conversation, deux lignes pour le
  même fil après un rafraîchissement.

**Non vérifié** :
- l'humain n'a pas détaillé les étapes du Manual Test Plan une à une ;
- l'étape 11 (demande de suppression en attente) n'avait pas de donnée dans la boîte : la seule demande, UID 16297,
  était déjà acceptée.

### Recette du 2026-12-19 — **ok** (humain, poste)

- **Premier montage** : arrêté en code 4. La branche client-angular était en conflit avec task-470, mergée
  entre-temps. La synchronisation 1 a été jouée sur le poste (passages 8 à 10), puis la recette a été remontée.
- **Montage** en 126 s par `Tools/recette/recette.py` :
  - api-mail `d1c0fa55` et client-angular `a108e69f`, fusions de la synchronisation 1, task-470 incluse ;
  - client-mobile `6bae283`, sur `develop` (non touché par la task).
- **Boîte** : Virginie, mêmes mails qu'à la recette du 2026-12-18 (UID 5283, 16158, 16342, 16345, 16302).
- **Verdict** : l'humain a déclaré la recette bonne, sans remonter d'écart. Elle portait sur :
  - le Manual Test Plan ;
  - la correction de R1 à R4 ;
  - l'aperçu PDF touché par la synchronisation.
- **Non vérifié** : l'étape 11, demande de suppression en attente. La boîte n'a toujours pas de donnée pour elle :
  la seule demande, UID 16297, est déjà acceptée.
- **Fin** : bases de dev gardées, sans restauration : après le merge, `develop` porte le même code.

## Timings

*(généré par `tools/timing/report.sh --task task-542 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 44 s | — | — | — | — |
| /develop | ok | 12 min 19 s | 9 (6 min 20 s) | 13 (27 min 05 s) | — | client-angular 8B/9T, api-mail 1B/4T, e2e ×1 (53 min 36 s), synchronisation 1 |
| /review-code | ok | 3 min 31 s | — | — | — | revue de la synchronisation 1 |
| /sonar | skipped | 7.7 s | — | — | — | synchronisation, analyse non rejouée |
| /lint-angular | ok | 26 s | — | — | — | synchronisation 1, 0 erreur |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | ok | 4 min 15 s | — | — | — | e2e ×7 (15 min 53 s), synchronisation 1 : socle + 8 + 2 apportés |
| /review | ok | 57 s | 3 (2 min 16 s) | 3 (56 min 36 s) | — | api-mail 2B/2T, client-angular 1B/1T, validation finale après synchronisation 1 |
| /tech-writer | ok | 30 s | — | — | — | synchronisation 1 |
| /recette | ok | 16 min 16 s | — | — | — | — |
| **Total cycle** | | **39 min 09 s** | **12 (8 min 36 s)** | **16 (1 h 23 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×3 (1 min 16 s), restore ×2 (3 min 58 s)

## Merged

- **2026-12-19** : `/merge task-542 --i-tested`, après la recette humaine **ok** du même jour.
- **api-mail** : PR #418 mergée par squash, en `46c8fcb1` sur `develop`. Label `awaiting-human-merge` retiré, branche
  supprimée sur origin et en local.
- **client-angular** : PR Azure DevOps 12648 complétée par squash, en `f711f3a4` sur
  `feature/nova-mss-weda-integration`. Branche source supprimée sur TFS, branche locale supprimée, clone synchronisé.
- **CI de `develop` (api-mail)** : verte,
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50480089311
- **Nuit e2e** : la nuit du 2026-12-19 est verte, `merge-check` 0.
- **Staging** : aucune. La task a été lancée par `/pilote`, pas par un run `/forge`.
