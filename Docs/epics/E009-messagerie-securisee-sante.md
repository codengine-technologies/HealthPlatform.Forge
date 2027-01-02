# E009 — Messagerie intelligente MSSante

> **Statut** : En cours
> **Modèle** : hand-crafted
> **Version** : 1.95
> **Auteur** : Pascal Cabanel
> **Dernière mise à jour** : 2027-01-02 (un tableau cité garde ses cellules sur le web — task-657)
> **Audience** : PO, médecin, direction produit, conformité.
> **Document frère (vue ingénierie / dette / audit)** : [`E009-Changelogs.md`](./E009-Changelogs.md)

---

<!-- toc:start — section générée par /tech-writer ; ne pas éditer manuellement -->

## Sommaire

- [Contexte du projet — opportunité d'internalisation Weda](#contexte-du-projet--opportunité-dinternalisation-weda)
- [1. Vision](#1-vision)
- [2. Objectifs métier](#2-objectifs-métier)
- [3. Acteurs concernés](#3-acteurs-concernés)
- [4. Fonctionnalités de la messagerie intelligente](#4-fonctionnalités-de-la-messagerie-intelligente)
- [5. Fonctionnalités détaillées](#5-fonctionnalités-détaillées)
  - [5.1 Vue d'ensemble](#51-vue-densemble)
  - [5.2 Description du workflow](#52-description-du-workflow)
  - [5.3 Paramètres utilisateurs](#53-paramètres-utilisateurs)
  - [5.4 Trace transverse](#54-trace-transverse)
- [6. Règles métier transverses (conformité Ségur V1/V2)](#6-règles-métier-transverses-conformité-ségur-v1v2)
  - [6.1 Domaine 1 — Interopérabilité avec les opérateurs MSSante (14 exigences)](#61-domaine-1--interopérabilité-avec-les-opérateurs-mssante-14-exigences)
  - [6.2 Domaine 2 — Auto-configuration de la BAL MSSante (1 exigence)](#62-domaine-2--auto-configuration-de-la-bal-mssante-1-exigence)
  - [6.3 Domaine 3 — Envoi sécurisé vers Mon Espace Santé (5 exigences)](#63-domaine-3--envoi-sécurisé-vers-mon-espace-santé-5-exigences)
  - [6.4 Domaine 4 — Intégration de l'Annuaire Santé (6 exigences)](#64-domaine-4--intégration-de-lannuaire-santé-6-exigences)
  - [6.5 Domaine 5 — Intégration et gestion des documents reçus (10 exigences)](#65-domaine-5--intégration-et-gestion-des-documents-reçus-10-exigences)
  - [6.6 Domaine 6 — Envoi de messages et documents CDA (7 exigences)](#66-domaine-6--envoi-de-messages-et-documents-cda-7-exigences)
  - [6.7 Domaine 7 — Production et conservation de traces MSS (3 exigences)](#67-domaine-7--production-et-conservation-de-traces-mss-3-exigences)
  - [6.8 Domaine 8 — Gestion des professionnels associés (1 exigence)](#68-domaine-8--gestion-des-professionnels-associés-1-exigence)
  - [6.9 Domaine 9 — Biologie médicale reçue par MSSante (6 exigences)](#69-domaine-9--biologie-médicale-reçue-par-mssante-6-exigences)
  - [6.10 Domaine 10 — Affichage des documents CDA reçus (4 exigences)](#610-domaine-10--affichage-des-documents-cda-reçus-4-exigences)
  - [6.11 Domaine 11 — Navigation dossier patient (4 exigences)](#611-domaine-11--navigation-dossier-patient-4-exigences)
  - [6.12 Domaine 12 — Authentification PSC (1 exigence)](#612-domaine-12--authentification-psc-1-exigence)
  - [6.13 Domaine 13 — Sécurité (3 exigences)](#613-domaine-13--sécurité-3-exigences)
  - [6.14 Domaine 14 — Identité patient (2 exigences)](#614-domaine-14--identité-patient-2-exigences)
  - [6.15 Exigences complémentaires du Ref#2 v1.0.1 non mappées au REM Ségur](#615-exigences-complémentaires-du-ref2-v101-non-mappées-au-rem-ségur)
  - [6.16 Exigences ENS Mon espace santé v1.3 (volet E009-F007)](#616-exigences-ens-mon-espace-santé-v13-volet-e009-f007)
- [7. Couverture d'implémentation vs REM-MDV-LGC-Va2 (scope MSS)](#7-couverture-dimplémentation-vs-rem-mdv-lgc-va2-scope-mss)
  - [7.1 Méthodologie](#71-méthodologie)
  - [7.2 Décompte par domaine](#72-décompte-par-domaine)
  - [7.3 Répartition globale](#73-répartition-globale)
  - [7.4 Lecture des écarts résiduels (9,6 %)](#74-lecture-des-écarts-résiduels-96-)
- [8. Couverture d'implémentation vs EPIC NOVA Messagerie (Weda, 10/04/2026)](#8-couverture-dimplémentation-vs-epic-nova-messagerie-weda-10042026)
  - [8.1 Décompte feature par feature](#81-décompte-feature-par-feature)
  - [8.2 Répartition globale](#82-répartition-globale)
  - [8.3 Lecture par priorité](#83-lecture-par-priorité)
  - [8.4 Lecture des écarts](#84-lecture-des-écarts)
- [9. Reste à faire — estimation de charge pour internalisation](#9-reste-à-faire--estimation-de-charge-pour-internalisation)
  - [9.1 Reste à faire fonctionnel & réglementaire (déjà identifié)](#91-reste-à-faire-fonctionnel--réglementaire-déjà-identifié)
  - [9.2 Phases industrielles (mise en production)](#92-phases-industrielles-mise-en-production)
  - [9.3 Production-readiness complémentaire (ajouts recommandés)](#93-production-readiness-complémentaire-ajouts-recommandés)
  - [9.4 Synthèse de charge](#94-synthèse-de-charge)
- [10. Migration Weda Échange → NOVA Messagerie](#10-migration-weda-échange--nova-messagerie)
- [Annexes](#annexes)
  - [A. Sources documentaires](#a-sources-documentaires)
  - [B. Table de correspondance REM Ségur ↔ Ref#2](#b-table-de-correspondance-rem-ségur--ref2)
- [État de couverture (2027-01-02)](#état-de-couverture-2027-01-02)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## Contexte du projet — opportunité d'internalisation Weda

Cette messagerie intelligente MSSanté a été conçue et développée **sur temps personnel** par **Pascal Cabanel**, sur une période d'**un an et demi** entamée fin 2024.

Le produit est aujourd'hui composé de trois briques techniques :

- un **backend** mutualisé portant l'interopérabilité MSSanté (IMAP / SMTP / STARTTLS / XOAUTH2), le traitement des documents CDA et IHE_XDM, le pipeline d'assistance IA (résumés, tags, chat contextuel, recherche sémantique), le journal d'audit Ségur et l'ensemble des règles métier décrites dans ce document ;
- un **frontend Blazor** complet, qui a servi de référence d'implémentation initiale et reste maintenu à parité fonctionnelle ;
- une **version Angular** issue de la conversion du frontend Blazor, **destinée à l'intégration native dans Nova** — c'est cette version qui fait l'objet de la présente documentation produit.

La proposition faite à Weda est l'**internalisation** du produit : code source, contrats partagés et expertise associée rejoindraient le périmètre Weda. La base de code Angular est délibérément alignée sur les standards techniques de Nova (Angular 21, composants standalone, signals, zoneless, NgRx Signal Store, design system maison) pour rendre l'intégration aussi directe que possible.

L'opportunité est double :

1. **Accélérer significativement la trajectoire d'innovation MSSanté** de l'éditeur en s'appuyant sur une base à un **stade de développement très avancé**, déjà conforme Ségur V1/V2 et couverte par une suite de tests substantielle ;
2. **Mutualiser l'effort de conformité réglementaire à venir** (envoi vers Mon Espace Santé, modèle de rôles RBAC, suivi d'acheminement complet, délégation entre praticiens) sur un socle technique déjà construit, plutôt que de partir d'une page blanche.

> **Statut du produit** — le logiciel est à un stade de développement très avancé mais **n'a pas encore été mis en production**. Il est proposé **en l'état**. Les éventuelles adaptations souhaitées par l'éditeur Weda — intégration au shell Nova, branding, exigences de gouvernance interne, finalisation des chantiers en construction (envoi MES, RBAC, suivi d'acheminement, délégation), durcissement opérationnel pour la mise en production — relèveront du chantier d'internalisation et seront conduites par les équipes Weda sur cette **base solide**.

> **Propriété intellectuelle** — le **code source** du logiciel et la **présente documentation** sont la **propriété intellectuelle exclusive de Pascal Cabanel**. L'internalisation décrite ci-dessous suppose un transfert formel encadré.
---

## 1. Vision

La **Messagerie intelligente** est un client de messagerie sécurisée destiné aux professionnels de santé, conforme aux exigences Ségur V1 et V2. Elle permet de **recevoir, classer automatiquement, prioriser, traiter et émettre** des documents médicaux via le réseau MSSante, avec une couche d'**intelligence artificielle** intégrée pour assister le praticien dans son quotidien (résumés, tags, recherche sémantique, chat conversationnel).

Le produit s'adresse en priorité au **médecin généraliste**, mais s'étend à la secrétaire médicale, au coordinateur de soins, et — à terme — au patient via Mon Espace Santé. La conformité Ségur est l'objectif de fond, l'IA est le différenciateur produit.

---

## 2. Objectifs métier

- [ ] **Conformité réglementaire** : atteindre 100% des exigences applicables au périmètre messagerie, issues de trois référentiels :
  - **REM Ségur V1/V2** (REM-MDV-LGC-Va2) — 72 exigences identifiées.
  - **Référentiel socle MSSanté #2 v1.0.1** (ANS, 18/01/2024) — 34 exigences `ECO.*` obligatoires pour les BAL personnelles/organisationnelles.
  - **ENS Mon espace santé — Messagerie v1.3** (Assurance Maladie, 28/06/2023) — 6 règles complémentaires pour le volet patient MES.

  Après dédoublonnage (mapping REM ↔ Ref#2), le périmètre total couvre **~85 règles distinctes**. État actuel : 61% conforme + 22% partiel = 83% au moins partiellement couvert. Cible : 100% conforme.

- [ ] **Réduction du temps de traitement** : automatiser le classement des documents reçus pour qu'un compte-rendu d'examen soit présenté pré-classé dans le dossier patient sans intervention manuelle.

- [ ] **Détection des urgences cliniques** : remonter en alerte temps réel 100% des résultats de biologie marqués `AA` / `HH` / `LL` (critique), conformément à BIO/va1.01.

- [ ] **Annuaire intégré performant** : permettre la recherche d'un correspondant par 5 axes simultanés (RPPS, nom, spécialité, localisation, établissement) en moins de 2 secondes (cible UX).

- [ ] **Mode hors-ligne fonctionnel** : permettre la composition, la lecture des messages déjà synchronisés et la mise en file d'attente d'envois pendant une déconnexion réseau, avec synchronisation transparente au retour de la connexion.

- [ ] **Auditabilité complète** : tracer 100% des actions fonctionnelles MSS (lecture, envoi, suppression, intégration, opposition) dans un journal d'audit interrogeable et exportable, conformément à SC.MSS/CONF.17-18.

---

## 3. Acteurs concernés

| Acteur | Rôle dans l'EPIC |
|--------|------------------|
| **Médecin généraliste (Dr. Sophie)** | Utilisateur principal. Reçoit, lit, traite, envoie des documents médicaux. Consulte son tableau de bord, traite les alertes biologie, rédige des messages contextuels au dossier patient, dialogue avec l'IA. |
| **Secrétaire médicale (Marie)** | Gère les contacts, classe les messages entrants pour le médecin, prépare l'envoi de courriers, consulte les boîtes organisationnelles. Couverture actuelle partielle. |
| **Coordinateur de soins (Thomas)** | Suit les threads inter-professionnels autour d'un patient, consulte l'historique des échanges, recherche dans les conversations. Couverture actuelle partielle. |
| **Patient (Mon Espace Santé)** | Destinataire des documents transmis par le médecin via MES. Peut s'opposer à l'envoi MSS pro/patient. Pas de fonction d'émission depuis le produit. |
| **Opérateur MSSante** | Fournit la BAL, applique les politiques de sécurité (TLS, certificats IGC Santé, taille PJ). Référencé via DNS SRV pour l'auto-configuration. |
| **Annuaire Santé (ANS)** | Source de vérité des correspondants (RPPS, MSSante). Interrogé via API FHIR. |
| **Pro Santé Connect (PSC)** | Fournisseur d'identité pour l'authentification du professionnel. Émet les jetons d'accès et de rafraîchissement. |
| **Annuaire DMP / MES** | Source d'INS qualifiées et d'adresses MSSante patient. Consommé par le service d'envoi MES (à implémenter). |

---

## 4. Fonctionnalités de la messagerie intelligente

La messagerie intelligente est conçue pour libérer du temps médical et fiabiliser la prise en charge des patients. Là où une messagerie ordinaire se contente de transmettre des courriels, elle agit comme une **assistante numérique** qui reçoit, classe et priorise les documents reçus, puis aide le praticien à les exploiter dans son dossier patient — sans rupture de flux, sans saisie redondante, et en respectant à chaque étape les exigences MSSanté et Ségur.

Concrètement, le médecin y trouve sept valeurs métier, déclinées dans les paragraphes suivants.

### Recevoir, classer et prioriser sans effort

À l'arrivée d'un compte-rendu, le praticien n'a rien à faire : la messagerie se connecte à sa boîte aux lettres MSSanté en arrière-plan, synchronise les nouveaux messages, identifie le patient concerné via son identité INS, extrait le type de document (biologie, imagerie, consultation, prescription, hospitalisation…), reconnaît l'auteur et la date de l'acte, puis **rattache automatiquement** le document au bon dossier patient. Une paire CDA + PDF apparaît sur une seule ligne, sans doublon technique. Quand un document est reçu en double, ou comme nouvelle version d'un précédent, la messagerie le détecte et appose un badge *« DOUBLON »* ou *« REMPLACÉ »* — le praticien tranche en un clic et navigue entre les versions sans perdre le fil.

Le tri n'est pas seulement chronologique. Les **résultats biologiques anormaux** sont mis en évidence, les **comptes-rendus critiques** (codes HL7 `AA`, `HH`, `LL`) remontent en alerte, et les messages **émis par un patient** via Mon Espace Santé sont visuellement distincts des messages confraternels — le médecin voit en priorité ce qui mérite son attention.

### Voir l'urgence à temps

Quand un résultat critique arrive, le médecin n'attend pas d'ouvrir sa boîte pour le découvrir : une **notification temps réel** (visuelle et sonore) s'affiche sur le poste, accompagnée du niveau d'urgence apparent. Le praticien règle ses préférences (son, notification bureau, seuil d'urgence minimum) pour ne pas être interrompu sur des messages de routine. La messagerie devient ainsi un capteur vigilant, pas un canal de bruit supplémentaire.

### Une vue patient consolidée de la messagerie

Depuis chaque message, le médecin peut basculer sur une **vue patient de la messagerie** : une consolidation, sous un angle clinique, des échanges et documents MSSanté reçus pour ce patient. Cette vue **ne se substitue pas au dossier patient du LGC** — elle réagence l'information déjà reçue par la messagerie pour faire émerger, à partir de cette seule source, la trajectoire de soin telle qu'elle s'écrit côté MSSanté. Trois modules complémentaires composent la vue :

- une **timeline chronologique** des documents MSSanté reçus pour ce patient, avec filtres par catégorie clinique (biologie, imagerie, consultation, prescription, hospitalisation…) ;
- une **timeline biologique horizontale** qui croise les biomarqueurs et les dates d'examen, avec mini-courbes, indicateurs de tendance et intervalles de référence — onze catégories biologiques regroupées (hématologie, biochimie, ionogramme, enzymologie, hépatique, lipidique, thyroïde, immunologie, sérologie, microbiologie, urinaire) ;
- une **synthèse clinique** compatible *International Patient Summary*, alimentée par les métadonnées des documents CDA reçus (problèmes actifs, antécédents médicaux et chirurgicaux, allergies, biologie anormale récente, mode de vie, antécédents familiaux), dédoublonnée par code LOINC.

Sur la page d'accueil, un **widget Patient** affiche les cinq derniers patients ayant un message non lu, avec un menu contextuel pour ouvrir leur vue patient messagerie, filtrer la boîte sur ce patient, ou lire directement le message — l'idée étant de débuter la journée en sachant exactement qui appeler.

Cette vue patient se veut **un éclairage complémentaire** au dossier officiel tenu par le LGC : elle répond à la question *« qu'est-ce que la messagerie sait de ce patient aujourd'hui ? »* — utile pour préparer une consultation, suivre un envoi de résultats, détecter un retard de prise en charge — sans prétendre porter l'ensemble des données structurées dont le LGC reste la source de vérité.

### Acquitter et tracer la prise en charge biologique

Sur chaque compte-rendu biologique anormal, un **workflow médico-légal d'acquittement** réservé au rôle Médecin permet au praticien de signaler qu'il a pris connaissance du résultat, puis d'enregistrer son action de prise en charge — *Pris connaissance*, *Rappel patient*, *Convocation*, *Adressage confrère*, ou *Marquer comme résolu* — avec une note clinique facultative à chaque étape. La clôture est explicite, l'historique est inaltérable. Le dashboard porte une **tuile de suivi** des comptes-rendus en attente d'acquittement, ventilée par dernière action posée — le médecin sait toujours où en est sa file de prise en charge.

Le détail du parcours est décrit en §5.2, sous-chapitre *Acquittement biologique anormal — workflow médico-légal*.

### Écrire vite, écrire bien, écrire conforme

Côté émission, la messagerie épargne au praticien toute friction technique. Il **recherche un correspondant** dans l'Annuaire Santé selon cinq axes (RPPS, nom, spécialité, localisation, recherche combinée), et retient les confrères dans un **carnet d'adresses** organisé en favoris, groupes et étiquettes qui se construit automatiquement au fil des échanges.

Pour rédiger, il dispose d'une **signature** par défaut paramétrable et de **modèles** classés par catégorie (lettres de liaison, demandes d'examen, accusés…). L'assistance IA peut **générer** un modèle complet à partir d'une description en langage naturel, **corriger** l'orthographe et la grammaire en temps réel, **améliorer** un passage selon une intention donnée (raccourcir, formaliser, adapter au patient), ou **détecter** les placeholders à compléter.

Avant l'envoi, la messagerie veille à la conformité réglementaire : libellé expéditeur normalisé selon le format Ségur officiel, en-têtes MSSanté `X-MSS-*` émis automatiquement, taille des pièces jointes contrôlée selon les limites de l'opérateur. Si le médecin envoie à un patient via Mon Espace Santé, il peut signifier la fin de l'échange via une case dédiée *« Bloquer la réponse du patient »*. Et si un document envoyé doit être corrigé après coup, la fonction **« Annule et remplace »** republie une version corrigée tout en marquant explicitement le message d'origine comme annulé — sans rupture de traçabilité.

### Une assistance IA qui éclaire sans décider

L'assistance IA est intégrée à la messagerie, mais elle reste **un outil au service du jugement médical**. Elle propose des **résumés automatiques** sur chaque message reçu, suggère des **tags d'urgence et de catégorie**, et offre une **synthèse à la demande** depuis la vue détail d'un message — carte structurée patient + praticien + résumé clinique. Sur des comptes-rendus longs ou denses, le praticien priorise sa pile en quelques secondes au lieu de plusieurs minutes.

Plus avancé encore, un **chat IA contextuel multi-emails** permet au médecin de sélectionner plusieurs messages, d'ouvrir une conversation avec l'IA et de lui poser des questions ouvertes — l'IA répond en **citant systématiquement les emails sources** et refuse toute fabrication. Cinq actions métier sont accessibles directement depuis le chat : composer un email, répondre à un email, appeler le patient, envoyer un SMS, contacter un confrère.

Une **recherche sémantique** retrouve un email dans toute la boîte à partir d'une question en langage naturel, et une **recherche structurée à facettes** filtre la liste par statut, catégorie médicale, plage temporelle et critères avancés (expéditeur, destinataire, sujet, type de document — quatorze types disponibles).

L'assistance IA est **désactivable par paramètre d'établissement** et peut tourner en mode *on-premise* (modèles locaux, aucune donnée ne sort de l'établissement) ou *cloud*, au choix de la structure.

### Confidentialité et conformité réglementaire

À chaque étape, la messagerie respecte les exigences applicables à un client MSSanté professionnel : connexion TLS 1.2 minimum, authentification Pro Santé Connect, certificats IGC Santé en validation continue (CRL et OCSP), formats CDA R2 et IHE_XDM conformes au CI-SIS. Les identifiants techniques des ressources sont opaques pour empêcher toute énumération, l'authentification est cryptographiquement validée à chaque requête, et chaque donnée n'est accessible qu'à son propriétaire — un confrère ne voit pas les contacts, les modèles, les notes cliniques ou l'audit d'un autre praticien.

Toute action fonctionnelle du praticien est consignée dans le **journal d'audit MSS** (lecture, envoi, suppression, rattachement et détachement patient, opposition, déconnexion, impression / export d'email, acquittement biologique, suppression CDA, annule et remplace) avec horodatage, identifiant du praticien, INS du patient, code LOINC du document, durée et adresse IP. Le journal est exportable au format CSV pour les contrôles internes et les audits de conformité.

### Périmètre en construction

Certaines fonctionnalités sont en cours de finalisation et seront livrées prochainement :

- **l'envoi vers Mon Espace Santé** (sélection patient depuis la base, vérification de l'identité INS qualifiée, génération du paquet IHE_XDM, gestion des erreurs de distribution renvoyées par MES, adressage des usagers mineurs) ;
- un **modèle de rôles explicite** (médecin, secrétaire, coordinateur de soins) pour gérer les boîtes organisationnelles partagées ;
- le **suivi d'acheminement complet** d'un message (envoyé → accepté par l'opérateur → délivré → lu → répondu), au-delà des seuls accusés MDN aujourd'hui disponibles ;
- un **workflow de délégation** d'un message à un autre praticien, avec notification cible, journal de transmission et accusé de prise en charge.

L'état d'avancement précis de chaque brique fonctionnelle est consigné en fin de document, dans la section **État de couverture**.

---

## 5. Fonctionnalités détaillées

### 5.1 Vue d'ensemble

<p style="margin: 35px">
  <img src="img/v5-1.jpg" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

### 5.2 Description du workflow

#### Prérequis — Configuration initiale MSSanté

Avant le premier accès à la messagerie, le compte du professionnel doit être associé à une adresse MSSanté. Tant que cette association n'est pas réalisée, un écran **« Messagerie non configurée »** bloque l'entrée du module et propose un parcours guidé. Le médecin saisit son adresse MSSanté et son numéro RPPS dans le formulaire de configuration ; le système valide la connexion à la BAL via une sonde IMAP sécurisée vérifiant la chaîne TLS IGC-Santé. Une fois l'association persistée, un écran invite le médecin à se déconnecter puis se reconnecter pour activer son compte (task-037, durci par task-038).

#### Flux RÉCEPTION

<p style="margin: 35px">
  <img src="img/v5-2.jpg" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

#### Tableau de bord MSSanté — point d'entrée et vue d'ensemble

À l'ouverture du module, le médecin atterrit sur un **tableau de bord** organisé en trois colonnes — *Messagerie* à gauche, *Résumé des mails non lus du jour* au centre, *Patients et alertes cliniques* à droite — qui rassemble en une page l'essentiel à voir avant de plonger dans la boîte de réception. Le dashboard est **dynamique** : les compteurs, listes et tuiles **reflètent l'état courant** de la BAL. Quand le médecin marque un message comme lu, traite un acquittement biologique ou qu'un nouveau message arrive, les widgets concernés se rafraîchissent sans rechargement de page. Sept widgets cohabitent.

<p style="margin: 35px">
  <img src="img/Dashboard.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Dashboard avec résumé IA, indicateurs, alertes de biologies
</p>

   **(a) Vignette *Messagerie***
   Trois cartes compteurs côte à côte donnent le pouls de la boîte INBOX : *Aujourd'hui* (messages reçus dans la journée), *Non lus* (total non lus toutes périodes), *Total* (volume global). Sous les compteurs, un nuage de tags listant uniquement les tags ayant au moins un message non lu, triés par volume décroissant ; un clic sur un tag ouvre la liste filtrée sur ce tag.

   **(b) Vignette *État de connexion***
   Indicateur de session : la connexion réseau (en ligne / hors ligne), le nombre de **messages en attente d'envoi** (file d'attente hors ligne), et l'état de la **session Pro Santé Connect** avec un décompte du temps restant avant expiration (format `Hh MMm` ou `MMm SSs`). Le statut PSC est rafraîchi chaque seconde et l'état hors ligne est revérifié toutes les dix secondes — le médecin sait sans ambiguïté s'il est connecté, et combien de temps il lui reste avant la prochaine reconnexion PSC.

   **(c) Vignette *Synchronisation***
   Cercle de progression matérialisant l'avancement de la synchronisation IMAP en cours. Trois états visuels : *en attente* (compte à rebours de 30 secondes avant démarrage automatique au chargement du module), *synchronisation en cours* (anneau qui se remplit, pourcentage au centre), *au repos* (avec mention de la **dernière synchronisation** en temps relatif : « À l'instant », « Il y a 5 min », « Il y a 2 h »…). Le médecin peut **démarrer ou arrêter manuellement** la synchronisation. À la fin de chaque cycle, les actions hors ligne en attente sont automatiquement rejouées.

   **(d) Résumé des mails non lus du jour**
   Colonne centrale dédiée à la lecture rapide : jusqu'à **dix messages** non lus du jour (complétés par les plus récents non lus si la journée en compte moins), chacun présenté sous forme de **carte synthèse IA** — identité du patient (nom + âge), praticien émetteur (nom + spécialité), expéditeur, date, et résumé clinique en langage médical du contenu. Le médecin peut **retirer un message de la liste** d'un geste après l'avoir parcouru, pour focaliser la vue sur ce qui reste à traiter. Cette colonne offre une revue de matin condensée : en 30 secondes de scroll, le médecin sait quels comptes-rendus exigent une action immédiate.

   **(e) Tuile *Bio en attente d'acquittement***
   Présentée en tête de la colonne de droite (cf. §5.2 sous-chapitre *Acquittement biologique anormal*) — compteur total des comptes-rendus biologiques anormaux non encore résolus, ventilation par dernière action posée, deep-link vers la BAL pré-filtrée. La tuile disparaît automatiquement quand la file est vide.

   **(f) Vignette *Résultats anormaux***
   Liste verticale des **patients ayant au moins un résultat biologique anormal non lu**. Chaque patient apparaît avec ses initiales, son nom complet, un indicateur visuel de criticité (codes HL7 colorisés), un horodatage relatif depuis le dernier résultat, et la liste des valeurs biologiques concernées (biomarqueurs hors normes mis en évidence). Le médecin distingue d'un coup d'œil les patients critiques des patients à surveiller.

   **(g) Widget *Patients avec mails non lus*** (task-035)
   Cinq patients par défaut (extensible à vingt via *Voir plus*) ayant au moins un mail non lu, classés par date du mail non lu le plus récent. Chaque ligne agrège l'identité, le compteur de mails non lus, les chips catégories CDA présentes, un badge de sévérité biologique, une pastille d'intégration, et un menu contextuel à trois actions : *Voir le dossier patient*, *Filtrer mails sur ce patient*, *Voir l'email* (qui ouvre un aperçu inline du dernier mail non lu en mode lecture seule, et marque le mail comme lu avec trace audit). Ce widget se rafraîchit en temps réel à chaque enrichissement de mail entrant : le patient nouvellement concerné apparaît immédiatement en tête de liste, sans rechargement.

Le caractère **dynamique** du dashboard est central pour l'usage clinique : le médecin n'a pas besoin de fermer puis rouvrir le module pour voir ses compteurs à jour. Une lecture, un acquittement, une réception : le widget concerné se met à jour, le compteur correspondant décroît ou s'incrémente, le patient disparaît de la liste si tous ses messages ont été lus. Le tableau de bord se comporte ainsi comme une **vue vivante** de l'activité MSSanté du jour, à laquelle le médecin revient autant de fois qu'il le souhaite au cours de sa consultation.

1. **E009-F001 — Boîte de réception et gestion IMAP** : à l'ouverture de la messagerie, l'authentification Pro Santé Connect déverrouille la BAL MSSante du professionnel et la synchronisation s'amorce en arrière-plan. Le praticien consulte son arborescence de dossiers (INBOX, Envoyés, Brouillons, Corbeille, dossiers personnalisés), lit ses messages, marque lu/non lu, signale les messages importants, supprime, envoie un accusé de lecture. La **sélection multiple** active les **opérations en masse** (déplacer, supprimer, marquer lu/non lu, signaler) en un seul geste. En mode hors ligne, les actions du professionnel sont mises en file d'attente et synchronisées automatiquement au retour de la connexion — aucune intervention manuelle requise.

   Depuis la vue détail d'un message, le médecin peut **imprimer** le mail en PDF (en-têtes, corps, liste des pièces jointes, pied de page traçabilité « Imprimé par Dr X le {date} ») ou **télécharger** son contenu source au format EML pour archivage local. L'impression et chacun des deux exports (PDF, EML) sont enregistrés séparément dans le journal d'audit (task-017).

   Un **Mode conversation**, activable depuis les paramètres MSS du praticien, regroupe la liste autour des feuilles de fil : chaque ligne agrégeante affiche un compteur « N messages » et un bouton chevron qui déploie en place les réponses indentées sous le message d'origine. Le médecin retrouve ainsi tout l'historique d'un échange sans quitter la vue liste (task-027).

<p style="margin: 35px">
  <img src="img/bal.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Réception des messages avec affichage des documents CDA
</p>

   Un bouton dédié de la toolbar de la vue détail (icône bulle de discussion) bascule l'affichage entre le corps brut du message et une **synthèse IA** générée automatiquement à la demande. La synthèse se présente sous forme d'une carte structurée en tête de message rappelant l'identité du patient (nom + âge), le praticien émetteur (nom + spécialité), l'expéditeur et la date d'envoi, suivis d'un **résumé en langage médical** du contenu du message et des documents médicaux joints. Pendant la génération, un indicateur *« Génération de la synthèse en cours… »* informe le praticien. Un nouveau clic sur le bouton replie la synthèse et restaure le corps brut. Cette aide à la lecture rapide est précieuse face aux comptes-rendus longs ou denses, et permet au médecin de prioriser sa pile de messages d'un coup d'œil.

<p style="margin: 35px">
  <img src="img/syntheseIA.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Réception des messages avec affichage des documents CDA
</p>

2. **E009-F002 — Classement automatique** : à chaque message reçu portant une archive IHE_XDM, la messagerie analyse le document CDA (R2 N1 ou N3), extrait l'INS du patient, les traits d'identité, l'auteur, la date d'acte, le code LOINC et la catégorie clinique. Le document est rattaché automatiquement au dossier patient correspondant. Une paire CDA + PDF/A-1 est présentée en **une seule ligne** dans la liste — le praticien ne voit pas le doublon technique (task-010). Les dossiers d'**auto-action** (Envoyés, Brouillons, Corbeille) sont écartés du dossier patient par une identification **exacte** de leurs noms, complétée par la classification annoncée par le serveur de messagerie — et non plus par une recherche de fragment : un dossier personnalisé dont le nom contient fortuitement un fragment réservé (`Consentements`, `Présentations`, `Renvoyés`…) est traité comme un dossier de réception à part entière, ses documents sont analysés et restitués (task-182).

   Un **indicateur d'intégration** placé directement sur la ligne d'inbox renseigne le médecin d'un coup d'œil : pastille verte ✓ « tous intégrés » si chaque document médical du message est rattaché à un patient, ou pastille orange ⏳ avec compteur « N en attente » si un ou plusieurs documents nécessitent encore une action. Le même indicateur est rappelé par document dans la vue détail (task-011).

   Quand l'INS portée par le CDA n'est pas qualifiée (matricule incomplet, absence d'OID, traits d'identité partiels), une **bannière amber** s'affiche en tête de la vue détail du message et propose un **rattachement manuel par comparaison visuelle**. Le médecin ouvre une dialog qui liste les patients de la base correspondant aux traits du CDA, classés par score de similarité (nom 40 %, prénom 30 %, date de naissance 20 %, sexe 10 %). Le praticien sélectionne le patient existant à rattacher en un clic ; la bannière disparaît immédiatement (task-012). Quand aucun patient ne correspond aux traits, ou que le document n'en porte aucun, le praticien **cherche la fiche par son nom** dans la même dialog, la choisit, puis **confirme** le rattachement après avoir comparé son identité aux traits du document ; un échec de la recherche des candidats se relance d'un clic. La dialog ne crée jamais de patient (task-331). Un rattachement manuel se **corrige** : le détail du message affiche « Rattaché à la main à {patient} », avec **« Changer de patient »** et **« Détacher »** (après confirmation, le document revient dans « à intégrer »). Un document reçu avec une INS suit l'identité de référence et ne se modifie pas à la main. Si le rattachement a changé entre-temps, la messagerie le signale au lieu d'écraser (task-331).

   Lorsqu'un nouveau document est reconnu comme **doublon** d'un document déjà reçu, ou comme **nouvelle version** d'un document existant, un badge « DOUBLON » ou « REMPLACÉ » est posé conformément à SC.CDA/INT.18 ; le praticien confirme ou rejette la détection, et navigue entre versions (algorithme normatif task-034 ; bannière de demande de suppression task-015a + task-015b ; lien cliquable « Version précédente » task-015c, robustesse de la navigation task-036).

<p style="margin: 35px">
  <img src="img/Classement_Auto.png" alt="Schéma messagerie sécurisée santé" width="800" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Classement automatique, tags
</p>

3. **Recherche avancée à facettes** : pour retrouver rapidement un message dans une boîte volumineuse, la barre de recherche en tête de la liste ouvre au focus une **dropdown enrichie** combinant une saisie en langage naturel et des filtres à facettes cumulables. Le médecin peut formuler une question libre (recherche sémantique sur le corps des messages et les documents joints) tout en filtrant la liste selon plusieurs axes simultanés :

   - **3 chips de statut** — *Non lus*, *Importants*, *Pièces jointes* — activables indépendamment ;
   - **2 chips de portée médicale** — *Tous les documents médicaux*, *Biologie* — pour cibler la nature du contenu reçu ;
   - **6 chips de type de document** — *Consultation*, *Imagerie*, *Ordonnances*, *Hospitalisation*, *Synthèse*, *Vaccination* — mutuellement exclusifs, élagage volontaire des 14 types disponibles vers les 6 plus fréquents en pratique de ville ;
   - **4 chips de plage temporelle** — *Aujourd'hui*, *7 derniers jours*, *30 derniers jours*, *3 derniers mois* — mutuellement exclusifs ;
   - **un panel de recherche avancée** repliable qui ajoute les champs *De*, *À ou Cc*, *Objet*, et un sélecteur du **type de document complet** (les 6 chips ci-dessus + Chirurgie, Urgences, Anatomopathologie, Génétique, Pharmacie, Procédure, Histoire physique, Biologie — soit 14 types au total).

   Toutes les facettes se **cumulent strictement en ET** : un message n'apparaît dans les résultats que s'il satisfait l'intégralité des critères posés (sémantique fiable pour le clinicien — pas d'effet *OU* surprise). Chaque clic sur une chip déclenche la recherche immédiatement, sans appui sur *Entrée* ; la saisie texte se valide par *Entrée*. Un **badge à côté du champ de saisie** indique en permanence le nombre de filtres actifs lorsque la dropdown est repliée. Un clic en dehors de la dropdown ou la touche *Échap* la referme ; un bouton **Tout effacer** réinitialise les filtres et restaure la liste complète. La recherche tient compte du dossier courant : les résultats restent limités à la boîte ou au sous-dossier sélectionné dans l'arborescence (task-029).

<p style="margin: 35px">
  <img src="img/Recherche.png" alt="Schéma messagerie sécurisée santé"  style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Recherche sémentique et textuelle, filtres médicaux
</p>

4. **E009-F003 — Priorisation** : l'assistance IA propose des tags d'urgence sur les messages reçus. Pour les comptes-rendus de biologie, le système identifie automatiquement les résultats critiques (codes HL7 `AA`, `HH`, `LL`, *CriticalLow*, *CriticalHigh*). Les messages émis par un patient via Mon Espace Santé sont visuellement distincts des messages professionnels, et le nom + INS de l'usager sont extraits du libellé pour rester lisibles dans la liste (task-005). Sur chaque compte-rendu portant au moins une valeur anormale, un workflow médico-légal d'acquittement à 5 actions est proposé au médecin avec traçabilité audit — décrit en détail dans le sous-chapitre **Acquittement biologique anormal — workflow médico-légal** ci-dessous, à la suite du Flux RÉCEPTION (task-028).

<p style="margin: 35px">
  <img src="img/Priorisation.png" alt="Schéma messagerie sécurisée santé"  style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Alerte détectée par IA + résumé IA
</p>

5. **Sélection multiple et opérations en masse** : un bouton dédié de la barre d'en-tête de la liste (icône case à cocher) bascule la boîte en **mode sélection**. Une coche apparaît alors sur chaque ligne, et une barre d'actions contextuelles s'affiche sous les filtres. Le médecin coche les messages à traiter (un par un, ou *Tout* pour cocher l'ensemble des messages visibles), puis applique une action collective :

   - **Lu** — marque l'ensemble des messages sélectionnés comme lus (les messages déjà lus sont ignorés silencieusement).
   - **Non lu** — bascule en non lu (idem inverse).
   - **Favori** — appose l'étoile « important » sur les sélectionnés (utile pour préparer une revue ultérieure).
   - **Déplacer** — ouvre une dropdown listant les dossiers IMAP disponibles ; un clic sur la cible déplace les messages en lot. Le dossier courant et les dossiers de stockage local sont exclus de la liste.
   - **Supprimer** — envoie les messages sélectionnés à la corbeille.
   - **IA** — ouvre le chat IA contextuel sur la sélection (équivalent à *« j'ouvre une conversation avec l'IA à propos de ces N emails »*).

   À chaque action, la sélection est vidée et la boîte ressort du mode sélection. Un nouveau clic sur le bouton de bascule (ou la touche *Échap* implicite via la fermeture de la barre) sort du mode sélection sans appliquer d'action. En mode hors ligne, les bascules lu/non lu, favori, déplacement et suppression sont mises en file d'attente et rejouées au retour de la connexion.

   <p style="margin: 35px">
  <img src="img/multi_selection.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Sélection multiple et opérations en masse
</p>

6. **E009-F004 — Vue patient de la messagerie (Timeline + Biologie + Synthèse clinique)** : au-delà du simple widget « nouveaux documents », le professionnel dispose d'une **vue patient consolidée de la messagerie**, articulée en trois modules complémentaires, livrés à parité sur les deux frontends. Cette vue **ne se substitue pas au dossier patient du LGC** ; elle réagence les documents MSSanté reçus pour faire émerger, sous un angle clinique, ce que la messagerie sait du patient à un instant donné.

   **(a) Vue temporelle patient** (*Patient Timeline*) — timeline chronologique des documents MSS reçus pour le patient. Onglets : *Synthèse Clinique*, *Documents*, *Synthèse Biologie*. Filtres par catégorie (Biologie, Imagerie, Consultation, etc.). Séparateurs temporels (Aujourd'hui, Cette semaine, Semaine dernière, Ce mois…). Groupement par date et pagination. La parité fonctionnelle entre les deux frontends a été établie en task-016.

<p style="margin: 35px">
  <img src="img/TimeLinePatient.png" alt="Schéma messagerie sécurisée santé"  style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Timeline patient
</p>

   **(b) Timeline biologie horizontale** (*Biology Timeline*) — grille **biomarqueurs × dates d'examen**, avec :
   - Mini-courbes (sparklines) par biomarqueur avec bandes d'intervalle de référence superposées.
   - Indicateurs de tendance (*stable*, *en hausse*, *en baisse*) calculés sur la période sélectionnée.
   - Mise en évidence des résultats anormaux par sévérité (codes HL7 `AA`, `HH`, `LL` colorisés).
   - Filtre période : 3 / 6 / 12 mois / tout historique.
   - **11 catégories biologiques** regroupées.

<p style="margin: 35px">
  <img src="img/TimeLineBio.png" alt="Schéma messagerie sécurisée santé"  style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Timeline biologie du patient
</p>

   **(c) Synthèse clinique** (*Clinical Synthesis*) — synthèse clinique compatible IPS (International Patient Summary) :
   - Section principale : Problèmes actifs, ATCD médicaux, ATCD chirurgicaux, Allergies, Biologie anormale récente.
   - Barre latérale : Facteurs de style de vie, ATCD familiaux, Derniers résultats anormaux.
   - Dédoublonnage par code LOINC / libellé.

<p style="margin: 35px">
  <img src="img/Synthese_clinique.png" alt="Schéma messagerie sécurisée santé"  style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Problèmes actifs, Allergies, Traitements, Antécédents médicaux, Antécédents chirurgicaux, Antécédents familiaux, Mode de vie
</p>

   **(d) Widget Patient sur le dashboard** (task-035) : le médecin voit en page d'accueil les 5 derniers patients ayant au moins un mail non lu, classés par date du mail non lu le plus récent (extensible à 20 via *Voir plus*). Chaque ligne agrège l'identité du patient, le compteur de mails non lus, les catégories CDA présentes (Biologie, Imagerie, Consultation…), un badge de sévérité biologique (🔴 critique, 🟠 anormal), une pastille d'intégration (✓ tous intégrés / ⏳ en attente) et un menu contextuel à 3 actions : *Voir le dossier patient*, *Filtrer mails sur ce patient*, *Voir l'email*. Le widget se rafraîchit en temps réel à l'arrivée d'un nouveau mail enrichi.

7. **E009-F005 — Alertes temps réel** : à chaque nouveau message reçu, le professionnel est averti en temps réel par notification visuelle et sonore, avec le niveau d'urgence apparent (critique, important, normal). L'alerte s'affiche quelle que soit la fenêtre active. Le médecin règle ses préférences depuis les paramètres utilisateur (son, notification bureau, niveau d'urgence minimum déclenchant l'alerte).

#### Acquittement biologique anormal — workflow médico-légal

Quand un compte-rendu de biologie transmis par MSSanté contient au moins une valeur anormale (codes HL7 `L`, `H`, `A`, `LL`, `HH`, `AA`), la messagerie ouvre un workflow d'**acquittement médico-légal** dédié. Le médecin signale explicitement, en plusieurs étapes si nécessaire, qu'il a pris connaissance du résultat et qu'il a engagé une prise en charge auprès du patient (rappel téléphonique, convocation au cabinet, adressage à un confrère) avant de clore définitivement le dossier. Chaque action est tracée de manière non modifiable dans le journal d'audit (modèle *append-only*) avec l'identité du praticien, l'horodatage et une note clinique facultative ; ni l'effacement ni la modification rétroactive ne sont possibles — le médecin peut uniquement **ajouter** une nouvelle action qui devient la dernière de la chaîne. La fonctionnalité est **réservée au rôle Médecin** : les secrétaires et coordinateurs voient la valeur anormale mais n'accèdent ni au compteur du dashboard ni au panel d'acquittement (task-028).

Trois points d'entrée mènent au workflow :

   **(a) Tuile KPI sur le dashboard MSS** — *« Bio en attente d'acquittement »* apparaît dès qu'au moins un compte-rendu reste non résolu. Couleur rouge si un résultat critique est en attente, orange sinon. La tuile affiche un compteur total accompagné d'une ventilation par dernière action posée : *Pris connaissance — N*, *Rappel patient — N*, *Convocation — N*, *Adressage confrère — N*, *Sans acquittement — N*. Chaque ligne est cliquable et ouvre la BAL pré-filtrée sur les mails correspondants, prêts à être traités.

<p style="margin: 35px">
  <img src="img/Tuile_KPI_acquitement.png" alt="Schéma messagerie sécurisée santé" width="300" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

   **(b) Badge sur la ligne d'inbox** — chaque message portant au moins un compte-rendu anormal non résolu affiche un badge compteur. Rouge si critique, orange sinon. Le survol précise *« Bio critique en attente d'acquittement »* ou *« Bio anormale en attente d'acquittement »*.

   **(c) Panel d'acquittement dans la vue détail** — visible sous le mail à l'ouverture d'un compte-rendu portant au moins une valeur anormale. Il se compose :
   - d'un **en-tête contextualisé** avec titre *« Acquittement biologique critique »* (encadrement rouge) ou *« Acquittement biologique »* (encadrement orange) selon la sévérité, suivi d'une **pastille de statut** — 🔴 *À TRAITER* (aucune action posée), 🟡 *EN COURS* (au moins une action intermédiaire), 🟢 *RÉSOLU* (clôture explicite) ;
   - d'une **frise de la dernière action** rappelant l'action prise, le praticien qui l'a posée, la date et l'heure, et la note clinique éventuelle ;
   - de **cinq actions** disposées en deux groupes : quatre boutons chips intermédiaires — *Pris connaissance*, *Rappel patient*, *Convocation*, *Adressage confrère* — et une action de clôture distincte à droite avec icône, *Marquer comme résolu*.

<p style="margin: 35px">
  <img src="img/acquitement.png" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

Chaque clic sur une action ouvre une **dialog de confirmation** qui rappelle le code LOINC du document, la liste des valeurs critiques le cas échéant, l'action choisie, et propose un champ de **note clinique facultative** (500 caractères maximum). Sur les comptes-rendus critiques (codes HL7 `LL` / `HH` / `AA`), la dialog adopte un visuel renforcé pour rappeler la responsabilité médico-légale du praticien. Après confirmation, l'action est figée et le panel se met à jour immédiatement : la nouvelle action devient la dernière de la frise, la pastille de statut bascule, et le compteur du dashboard est actualisé. Une fois la prise en charge effective, le médecin clôt le dossier via *Marquer comme résolu* ; le panel se replie alors en **bandeau discret** *« Acquittement résolu — par Dr X · {date} »* pour ne plus encombrer la vue tout en conservant la trace visible.

<p style="margin: 35px">
  <img src="img/acquitement_confirm.png" alt="Schéma messagerie sécurisée santé" width="600" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

Sécurité et confidentialité : les acquittements posés par un médecin **ne sont visibles que par ce médecin** (cf. §10, couche 3 ownership scoping). Un associé ou un remplaçant ne voit ni la tuile KPI, ni les notes cliniques, ni l'historique des actions d'un confrère ; pour coordonner une prise en charge, le médecin utilise l'action *Adressage confrère* avec une note explicite, ou envoie un message MSSanté. L'identité du praticien est tracée à chaque acquittement (issue du jeton Pro Santé Connect), et le mode append-only garantit l'inaltérabilité du registre.

<p style="margin: 35px">
  <img src="img/acquitement_baner.png" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

Sur le terrain réglementaire, la fonctionnalité matérialise les exigences **RG-E009-051 (BIO/va1.01)** *— alerte spécifique si code interprétation `AA` / `HH` / `LL` (critique)* — et **RG-E009-052 (BIO/va1.05)** *— élément clinique pertinent visible dans la liste messages*. Le journal d'audit MSS est étendu de 5 nouvelles entrées tracées (*BiologyAcknowledged*, *BiologyPatientCalled*, *BiologyPatientSummoned*, *BiologyReferredToColleague*, *BiologyMarkedResolved*) qui s'ajoutent au périmètre déjà couvert par RG-E009-045/046/047 — voir §5.3 *Trace transverse*.

#### Flux ÉMISSION

<p style="margin: 35px">
  <img src="img/v5-3.jpg" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

8. **E009-F008 — Annuaire Santé** : avant un envoi, le praticien recherche un correspondant dans l'Annuaire Santé de l'ANS selon 5 axes (RPPS, nom, spécialité, localisation, recherche combinée). Le résultat est restitué en moins de 2 secondes en utilisation nominale, grâce à une couche de cache qui amortit la charge sur l'annuaire distant.

9. **E009-F009 — Carnet d'adresses** : un correspondant retenu dans l'annuaire est sauvegardé dans le carnet personnel (favori, groupe, tag). À la première interaction avec un confrère (envoi, réception), le contact est créé automatiquement — le praticien retrouve l'historique de ses échanges sans saisie manuelle.

<p style="margin: 35px">
  <img src="img/Annuaire.png" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Carnet d'adresses / Annuaire
</p>

10. **E009-F006 — Composition et envoi** : le brouillon en cours est sauvegardé automatiquement à chaque saisie. L'éditeur permet d'insérer en un clic une **signature** (F014) ou un **modèle** (F015). Le libellé expéditeur est normalisé au format réglementaire `<Titre>_<Prénom>_<NOM>_<Entité>` pour les BAL personnelles, et au libellé fonctionnel pour les BAL organisationnelles (task-009). Les en-têtes MSSanté `X-MSS-INS`, `X-MSS-CODECDA`, `X-MSS-NIL` sont émis automatiquement à l'envoi selon le Référentiel socle MSSanté #2 (task-001). Avant l'envoi, la taille des pièces jointes est contrôlée (défaut 10 Mo, configurable selon l'opérateur — task-008) ; en cas de dépassement, le praticien voit un message explicite et peut retirer une pièce jointe. Quand un destinataire patient est présent, une case **« Bloquer la réponse du patient »** apparaît pour signifier la fin de l'échange — l'en-tête `X-MSS-MES: FIN` est alors émis conformément à ECO.2.2.8 (task-026). Enfin, le médecin peut **republier une version corrigée** d'un document déjà envoyé via « Annule et remplace » (task-006) : le message original apparaît marqué « annulé » dans les envoyés, le destinataire reçoit la nouvelle version avec mention explicite.

<p style="margin: 35px">
  <img src="img/New_Mail.png" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
  Nouveau mail, Brouillon automatique, modèle contextuel au patient
</p>

10a. **E009-F014 — Signature email** : le praticien crée, modifie, supprime ses signatures enrichies (HTML) depuis l'écran *Mes signatures*. Une signature est désignée *par défaut* et insérée automatiquement à chaque nouvelle composition ; le praticien peut basculer sur une autre signature en un clic. L'éditeur enrichi est disponible à parité sur les deux frontends.

10b. **E009-F015 — Modèles d'email assistés par IA** : le praticien gère ses modèles d'email par catégorie (lettres de liaison, demandes d'examen, accusés). L'**assistance IA** propose 4 actions :
   - **Générer un modèle** à partir d'une description en langage naturel.
   - **Corriger un texte** : correction orthographique et grammaticale en streaming.
   - **Améliorer un texte** avec paramètre d'action (raccourcir, formaliser, adapter au patient).
   - **Détecter les placeholders** automatiquement.

<p style="margin: 35px">
  <img src="img/template.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
</p>

11. **E009-F007 — Envoi Mon Espace Santé** *(à implémenter)* : sélection du patient depuis la base, vérification de l'identité INS qualifiée, génération du paquet IHE_XDM, émission des en-têtes MSSanté spécifiques (`X-MSS-INS`, `X-MSS-CODECDA`, `X-MSS-MES = "FIN"`), respect de l'opposition patient à l'envoi MES pro et patient (task-003). La validation de la connexion à la BAL MSSanté du professionnel (chaîne TLS IGC-Santé) est assurée en amont par le parcours de configuration initiale décrit en tête de §5.2.

12. **E009-F011 — Suivi d'acheminement** : aujourd'hui, le praticien voit les accusés de lecture (MDN) reçus pour ses envois. Le suivi complet (envoyé → accepté par l'opérateur → délivré → lu → répondu) reste à construire au-dessus.

#### Fonctions avancées

13. **E009-F010 — Rôles et permissions** *(à implémenter)*.

14. **E009-F012 — Délégation** *(à implémenter)*.

15. **E009-F013 — Assistance IA, avec chat multi-emails contextuel** : l'assistance IA est activable ou désactivable par l'établissement. Deux modes d'installation sont disponibles : **on-premise** (les modèles tournent dans l'établissement, aucune donnée ne sort) ou **cloud** (modèles distants).

    **Résumés et tags automatiques** : un résumé est généré pour chaque document médical reçu ; les tags d'urgence et de catégorie sont proposés au praticien.

    **Chat IA avec contexte multi-emails** — le médecin sélectionne plusieurs emails dans sa boîte, ouvre une conversation, reçoit un résumé consolidé, puis dialogue avec l'IA en posant des questions ouvertes. L'IA répond en **citant systématiquement les emails sources** et refuse toute fabrication ; le médecin peut vérifier chaque affirmation en un clic.

    **Plugin d'actions métier** — 5 actions exécutables par l'IA depuis le chat : Composer un email, Répondre à un email, Appeler le patient, Envoyer un SMS au patient, Contacter un confrère.

    **Recherche sémantique** : à partir d'une question en langage naturel, le praticien retrouve un email dans toute sa BAL — la recherche combine sens (sémantique) et mots-clés (lexicale).

    **Recherche structurée à facettes** : en complément de la recherche sémantique, une **dropdown de recherche enrichie** permet de filtrer la BAL selon plusieurs dimensions cumulables — 3 chips de statut (Non lus, Importants, Pièces jointes), 6 chips médicaux (Tous, Biologie, Consultation, Imagerie, Prescription, Hospitalisation), 4 chips de plage temporelle (Aujourd'hui, 7 jours, 30 jours, 3 mois), et un panel de recherche avancée pour préciser De / À ou Cc / Objet / Type de document (14 types disponibles). Un badge à côté du champ de saisie indique le nombre de filtres actifs lorsque la dropdown est repliée (task-029).

<p style="margin: 35px">
  <img src="img/chatia.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
</p>

### 5.3 Paramètres utilisateurs

Chaque praticien personnalise sa messagerie depuis un **panneau de paramètres unique**, accessible depuis le menu utilisateur. Les modifications sont **enregistrées automatiquement** au fil des changements et un indicateur visuel (*Enregistrement…* puis *Enregistré*) confirme la prise en compte. Les paramètres sont **scopés par utilisateur** et suivent le praticien quel que soit le poste de travail. Les paramètres pilotés par l'administrateur (taille maximale des pièces jointes, par exemple) apparaissent en lecture seule. Le panneau est organisé en **neuf sections fonctionnelles**.

**1. Identité de l'expéditeur** — configure l'apparence du nom de l'expéditeur sur les courriels sortants, en conformité avec la règle réglementaire de libellé signifiant (RG-E009-043 / `ECO.2.2.7`).
- Type de boîte : **personnelle** ou **organisationnelle** (cabinet)
- Civilité, prénom, nom (boîte personnelle uniquement)
- Organisation
- Aperçu en temps réel du libellé final (nom affiché `<adresse@domaine>`)

**2. Lecture** — disposition de l'écran principal.
- Position du volet de lecture : **à droite** de la liste, ou **masqué** (lecture plein écran)
- Densité d'affichage : **Normal** (lignes espacées) ou **Compact** (jusqu'à 5+ lignes visibles supplémentaires)

**3. Organisation** — comportement par défaut de la boîte.
- Dossier par défaut à l'ouverture (`INBOX` ou autre)
- Filtre de la boîte de réception : **Tous** / **Lus** / **Non lus**
- Taille de la page (nombre d'emails affichés par page)
- **Mode conversation** : grouper les emails par fil de discussion
- Taille maximale des pièces jointes (*lecture seule* — pilotée par l'administrateur)

**4. Avancé** — réglages fins de la recherche.
- Sensibilité de la recherche sémantique : curseur **Large ↔ Précis** (plage 0,3 → 0,8 sur le score de similarité minimum)

**5. Modèles** — raccourci vers la gestion des **modèles d'emails** (cf. E009-F015).

**6. Signatures** — raccourci vers la gestion des **signatures HTML** (cf. E009-F014).

**7. Notifications** — préférences fines par canal et type d'événement.
- Notifications pour les nouveaux messages
- Uniquement les messages urgents
- Résultats biologiques anormaux
- Son des notifications
- Notifications bureau (autorisation du système d'exploitation demandée à l'activation)

**8. Synchronisation** — comportement de récupération des messages.
- **Synchronisation complète** : bascule entre synchronisation incrémentale (par défaut, rapide) et synchronisation complète de la boîte aux lettres (rattrapage exhaustif)

**9. Serveur** — paramètres techniques de connexion à l'opérateur MSSante.
- Serveur **IMAP** : hôte et port
- Serveur **SMTP** : hôte et port
- **Détection automatique** des paramètres serveur (auto-configuration via DNS SRV — cf. RG-E009-015 / `SC.MSS/CONF.04`)
- Enregistrement manuel des paramètres (TLS, STARTTLS et XOAUTH2 sont imposés par le socle réglementaire et non négociables depuis ce panneau)

> Les choix de l'utilisateur dans ce panneau alimentent directement plusieurs comportements visibles ailleurs dans la messagerie : libellé expéditeur des envois (§ 5.2 ÉMISSION), tri/filtre par défaut de la liste (§ 5.2 RÉCEPTION), regroupement en conversation, canaux de notification temps réel (E009-F005), et seuil de pertinence de la recherche sémantique (E009-F013).

<p style="margin: 35px">
  <img src="img/Settings.png" alt="Schéma messagerie sécurisée santé" width="1024" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
</p>

### 5.4 Trace transverse

Toute action fonctionnelle du praticien (lecture, envoi, suppression, rattachement à un patient et détachement, opposition patient, déconnexion, impression / export d'email, acquittement biologie, suppression CDA, annule et remplace) est consignée dans le journal d'audit MSSanté (task-004, étendu par task-017 impression/export, task-015b suppression, task-028 acquittement biologie). Chaque entrée porte horodatage, identifiant du praticien, INS patient si pertinent, code LOINC du document, durée de l'action et adresse IP de connexion. L'export CSV du journal est disponible depuis l'écran d'audit pour les besoins de conformité et de contrôle interne.

<p style="margin: 5px">
  <img src="img/audit.png" alt="Schéma messagerie sécurisée santé" style="border: 1px ridge #b0b0b0; padding: 4px; background: #ffffff; box-shadow: 4px 4px 10px rgba(0,0,0,0.35); border-radius: 4px;" />
  <br>
</p>

---

## 6. Règles métier transverses (conformité Ségur V1/V2)

> Périmètre : **72 exigences** sur 198 du référentiel REM-MDV-LGC-Va2, filtrées sur le périmètre messagerie (hors LGC hôte). Source : `docs/analyse-conformite-messagerie.md`. La traçabilité fine de chaque RG (PR, NuGet, tests) est consignée dans [`E009-Changelogs.md`](./E009-Changelogs.md), annexe C.

### 6.1 Domaine 1 — Interopérabilité avec les opérateurs MSSante (14 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-001 (SC.MSS/CONF.01) | V2 | Connexion TLS 1.2 minimum avec API LPS | ✅ Implémenté |
| RG-E009-002 (SC.MSS/CONF.03) | V2 | Suites de chiffrement TLS autorisées validées | ✅ Implémenté |
| RG-E009-003 (SC.MSS/CONF.05) | V2 | SMTP conforme RFC 5321 avec STARTTLS | ✅ Implémenté |
| RG-E009-004 (SC.MSS/CONF.06) | V2 | IMAP4 conforme RFC 3501/9051 avec STARTTLS | ✅ Implémenté |
| RG-E009-005 (SC.MSS/CONF.07) | V2 | Cinématique de connexion : TLS puis XOAUTH2 (token PSC) | ✅ Implémenté |
| RG-E009-006 (SC.MSS/CONF.08) | V2 | Erreurs de connexion ne perturbent pas les autres fonctions | ✅ Implémenté |
| RG-E009-007 (SC.MSS/CONF.10) | V2 | Fin de session quand le jeton de rafraîchissement PSC est invalide | 🟡 Partiel |
| RG-E009-008 (SC.MSS/CONF.11) | V2 | Réouverture automatique de session si PSC encore valide | ✅ Implémenté |
| RG-E009-009 (SC.MSS/CONF.14) | V2 | En-tête SMTP `X-MSS-INS` dans messages avec IHE_XDM | ✅ Implémenté (task-001) |
| RG-E009-010 (SC.MSS/CONF.15) | V2 | En-tête SMTP `X-MSS-CODECDA` dans messages avec IHE_XDM | ✅ Implémenté (task-001) |
| RG-E009-011 (SC.MSS/CONF.16) | V2 | En-tête SMTP `X-MSS-NIL` dans tous les courriels | ✅ Implémenté (task-001) |
| RG-E009-012 (SC.MSS/CONF.22) | V2 | Conservation de la dernière CRL non expirée | ✅ Implémenté |
| RG-E009-013 (SC.MSS/CONF.27) | V2 | Certificat IGC Santé gamme Élémentaire Organisation uniquement | ✅ Implémenté |
| RG-E009-014 (SC.MSS/CONF.28) | V2 | Jeton d'accès PSC (JWT) non stocké de façon permanente | ✅ Implémenté |

### 6.2 Domaine 2 — Auto-configuration de la BAL MSSante (1 exigence)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-015 (SC.MSS/CONF.04) | V2 | Auto-configuration BAL via DNS SRV | ✅ Implémenté |

### 6.3 Domaine 3 — Envoi sécurisé vers Mon Espace Santé (5 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-016 (SC.MSS/CONF.21) | V2 | En-tête `X-MSS-MES = "FIN"` pour bloquer la réponse patient | ✅ Implémenté (task-001 backend + task-026 UI toggle — opérationnellement actionnable) |
| RG-E009-017 (SC.MSS/UX.32) | V2 | Écrire à un usager depuis la base patients | 🟡 Partiel |
| RG-E009-018 (MSS/va1.01) | V1 | Transmettre documents Ségur aux patients via MSS (IHE_XDM) | 🟡 Partiel |
| RG-E009-019 (MSS/va1.20) | V1 | Enregistrer opposition du patient à l'envoi MSS patient | ✅ Implémenté (task-003) |
| RG-E009-020 (MSS/va1.22) | V1 | Enregistrer opposition du patient à l'envoi MSS professionnel | ✅ Implémenté (task-003) |

### 6.4 Domaine 4 — Intégration de l'Annuaire Santé (6 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-021 (SC.MSS/CONF.20) | V2 | Recherche d'une adresse MSSante dans l'Annuaire Santé | ✅ Implémenté |
| RG-E009-022 (SC.MSS/UX.41) | V2 | Recherche multicritères : RPPS, nom, profession, spécialité, lieu | ✅ Implémenté |
| RG-E009-023 (ANN/va1.01) | V1 | Intégrer Annuaire santé.fr (extraction publique ou API FHIR) | ✅ Implémenté |
| RG-E009-024 (ANN/va1.02) | V1 | Intégrer données Annuaire pour les utilisateurs | ✅ Implémenté |
| RG-E009-025 (ANN/va1.03) | V1 | Intégrer données Annuaire pour les correspondants | ✅ Implémenté |
| RG-E009-026 (ANN/va1.04) | V1 | Appels unitaires en temps réel via API FHIR | ✅ Implémenté |

### 6.5 Domaine 5 — Intégration et gestion des documents reçus (10 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-027 (LGC.MSS/UX.05) | V2 | Gérer messages de suppression / modification de documents intégrés | ✅ Implémenté (task-015a backend + task-015b UI accept/refuse + task-015c navigation versions) |
| RG-E009-028 (SC.MSS/UX.25) | V2 | Distinguer messages professionnels vs patients | ✅ Implémenté (task-005) |
| RG-E009-029 (SC.MSS/UX.28) | V2 | Masquer le préfixe `XDM/1.0/DDM+` dans l'objet | ✅ Implémenté (task-002) |
| RG-E009-030 (SC.MSS/UX.31) | V2 | Afficher nom/prénom/INS de l'usager | ✅ Implémenté (task-005) |
| RG-E009-031 (LGC.MDV.06) | V2 | Informer que le document a déjà été intégré | ✅ Implémenté (task-011 — détection bornée au patient depuis task-193) |
| RG-E009-032 (MSS/va1.25) | V1 | Restituer métadonnées CDA dans la liste messages reçus | ✅ Implémenté |
| RG-E009-033 (MSS/va1.27) | V1 | Rattachement patient par comparaison visuelle si INS sans identité qualifiée | ✅ Implémenté (task-012) |
| RG-E009-034 (MSS/va1.28) | V1 | Visualiser et classer en 1 clic dans le dossier patient | 🟡 Partiel |
| RG-E009-035 (ERGO/va1.05) | V1 | Liste messages : tri / filtre par date, patient, lu/non lu, type | ✅ Implémenté |
| RG-E009-036 (ERGO/va1.08) | V1 | Liste messages reçus transversale depuis MSS | ✅ Implémenté |

### 6.6 Domaine 6 — Envoi de messages et documents CDA (7 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-037 (MSS/va1.08) | V1 | En-têtes `Message-ID`, `In-Reply-To`, `References` conformes RFC 5322 | ✅ Implémenté |
| RG-E009-038 (MSS/va1.11) | V1 | `Content-Type` `text/plain` ou `multipart/alternative` | ✅ Implémenté |
| RG-E009-039 (MSS/va1.12) | V1 | `Message-ID` conforme RFC 5322 | ✅ Implémenté |
| RG-E009-040 (MSS/va1.13) | V1 | Pièce jointe respecte la taille maximale (selon opérateur) | ✅ Implémenté (task-008) |
| RG-E009-041 (MSS/va1.14) | V1 | Afficher la bonne réception si accusé de réception (MDN) | ✅ Implémenté |
| RG-E009-042 (MSS/va1.15) | V1 | Permettre la demande d'accusé DSN (`Return-Receipt-To`) | ✅ Implémenté |
| RG-E009-043 (MSS/va1.16) | V1 | Libellé signifiant en complément de l'adresse expéditeur | ✅ Implémenté (task-009) |
| RG-E009-044 (AMBU.MSS/va1.02) | V1 | Nouvelle version avec mention « annule et remplace » | ✅ Implémenté (task-006) |

### 6.7 Domaine 7 — Production et conservation de traces MSS (3 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-045 (SC.MSS/CONF.17) | V2 | Traces fonctionnelles pour tous les traitements sur la BAL | ✅ Implémenté (task-004 — étendu par task-017 / task-015b / task-028 ; téléchargements de pièces jointes couverts par task-186) |
| RG-E009-046 (SC.MSS/CONF.18) | V2 | Chaque trace : identifiant auteur, horodatage, type d'action, demande serveur | ✅ Implémenté (task-004 — fiabilité et durée de conservation posées par task-186) |
| RG-E009-047 (SC.MSS/UX.37) | V2 | Tracer et historiser tous les flux de transmissions MSSante | ✅ Implémenté (task-004 — sorties de documents complétées par task-186) |

### 6.8 Domaine 8 — Gestion des professionnels associés (1 exigence)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-048 (LABEL.06) | V2 | Gérer la liste des professionnels associés à la prise en charge | 🟡 Partiel |

### 6.9 Domaine 9 — Biologie médicale reçue par MSSante (6 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-049 (LGC.MDV.08) | V2 | Intégrer CR de biologie conformément au CI-SIS | ✅ Implémenté |
| RG-E009-050 (LGC.MDV.09) | V2 | Exploiter le jeu de valeurs Circuit de la biologie, conversion d'unités | 🔴 Non implémenté |
| RG-E009-051 (BIO/va1.01) | V1 | Alerte spécifique si code interprétation `AA` / `HH` / `LL` (critique) | ✅ Implémenté (renforcé par acquittement médico-légal task-028) |
| RG-E009-052 (BIO/va1.05) | V1 | Élément clinique pertinent visible dans la liste messages | ✅ Implémenté |
| RG-E009-053 (BIO/va1.06) | V1 | Signaler résultats en écart par rapport à l'intervalle de référence | 🟡 Partiel |
| RG-E009-054 (BIO/va1.08) | V1 | Afficher CR biologie CDA R2 N3 avec feuille de style | ✅ Implémenté |

### 6.10 Domaine 10 — Affichage des documents CDA reçus (4 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-055 (SC.CDA/DD.15) | V2 | Une seule ligne pour CDA R2 N3 avec PDF encapsulé | ✅ Implémenté (task-010) |
| RG-E009-056 (SC.CDA/VISU.03) | V2 | Afficher préférentiellement le PDF encapsulé | ✅ Implémenté (task-010) |
| RG-E009-057 (SC.CDA/VISU.01) | V2 | Rendre lisible un CDA (en-tête, corps N1, parties narratives N3) | ✅ Implémenté |
| RG-E009-058 (SC.CDA/INT.18) | V2 | Vérifier la cohérence de tout document CDA reçu (détection doublons) | ✅ Implémenté (task-013 puis normative INT.18 task-034) |

### 6.11 Domaine 11 — Navigation dossier patient (4 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-059 (SC.CDA/INT.04) | V2 | Trier les documents importés par type et date | ✅ Implémenté |
| RG-E009-060 (SC.CDA/INT.08) | V2 | Identifier visuellement l'origine (DMP / MSSante) | ✅ Implémenté |
| RG-E009-061 (SC.CDA/INT.17) | V2 | Informations de tri par défaut issues du CDA | ✅ Implémenté |
| RG-E009-062 (LGC.DMP/UX.10) | V2 | Système fonctionnel sans bloquer l'interface | ✅ Implémenté |

### 6.12 Domaine 12 — Authentification PSC (1 exigence)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-063 (SC.PSC.01) | V2 | Configurer PSC comme fournisseur d'identité | ✅ Implémenté |

### 6.13 Domaine 13 — Sécurité (3 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-064 (SC.SSI/IE.33) | V2 | Gérer identifiants professionnel (RPPS, nom, prénom, profession) | ✅ Implémenté |
| RG-E009-065 (SC.SSI/IE.38) | V2 | Permettre au professionnel de fermer sa session | 🟡 Partiel |
| RG-E009-066 (SC.SSI/IE.58) | V2 | Verrouillage automatique après 2h d'inactivité | 🔴 Non implémenté |

### 6.14 Domaine 14 — Identité patient (2 exigences)

| ID | Vague | Règle | Statut |
|----|-------|-------|--------|
| RG-E009-067 (SENTINELLE.20) | V2 | Recherche identité connue à la réception d'un document avec INS qualifiée | 🟡 Partiel |
| RG-E009-068 (INS/va1.53) | V1 | Ne pas transmettre l'INS si identité non qualifiée | 🟡 Partiel — l'annonce de qualification est restreinte au domaine NIR (task-183) |

### 6.15 Exigences complémentaires du Ref#2 v1.0.1 non mappées au REM Ségur

> Règles issues directement du *Référentiel socle MSSanté #2 v1.0.1* (ANS, 18/01/2024), absentes de la grille REM-MDV-LGC-Va2 mais obligatoires pour tout éditeur de client de messagerie MSSanté.

| ID | Ref#2 | Règle | Texte Ref#2 (résumé fidèle) | Statut |
|----|-------|-------|-----------------------------|--------|
| RG-E009-075 | ECO.1.1.5 (§ 2.1.1.2.3, p.12) | Vérifier expiration du certificat serveur | « Le système DOIT vérifier que le certificat présenté par l'Opérateur MSSanté n'est pas expiré. » | ✅ Implémenté |
| RG-E009-076 | ECO.1.1.6 (§ 2.1.1.2.3, p.12) | Vérifier révocation du certificat serveur | « Le système MSSanté DOIT vérifier que le certificat présenté par l'Opérateur MSSanté n'est pas révoqué au moyen des CRL ou du répondeur OCSP. » | ✅ Implémenté |
| RG-E009-077 | ECO.2.1.2 (§ 3.1.2, p.42) | Identifier l'usager via patientId dans METADATA.XML | « Pour identifier l'usager concerné par un courriel, le système destinataire DOIT se référer à la métadonnée `patientId` (matricule INS) contenu dans le fichier METADATA.XML du document CDA contenu dans la pièce jointe IHE_XDM.zip du courriel. » | ✅ Implémenté |
| RG-E009-078 | ECO.2.1.3 (§ 3.1.3, p.42) | Format de l'objet du courriel | « L'objet du courriel DOIT respecter le format suivant : `XDM/1.0/DDM+<libellé> <NOM> <prenom> <date de naissance>`. » | 🟡 Partiel |
| RG-E009-079 | ECO.2.1.5 (§ 3.1.1, p.21) | PDF/A-1 généré depuis le CDA | « Chaque PDF/A-1 rattaché au courriel MSSanté DOIT être généré à partir du ou des documents CDA correspondants contenus dans l'archive ZIP au format IHE_XDM. » | 🟡 Partiel |
| RG-E009-080 | ECO.2.1.6 (§ 3.1.1, p.22) | Convention de nommage des PDF | « Les fichiers PDF en PJ DOIVENT respecter : `<date de l'acte>_<type document>_<NOM>_<prenom>_<numéro de dossier>.pdf`. » | ✅ Implémenté (task-010) |
| RG-E009-081 | ECO.2.2.3 (§ 3.3.1, p.25) | Encodage UTF-8 des parties texte | « Le système MSSante DOIT utiliser l'encodage UTF-8 pour les parties `text` du corps des courriels. » | ✅ Implémenté |
| RG-E009-082 | ECO.2.2.6 (§ 3.4.2, p.28) | Adresse usager construite depuis INS qualifiée | « Un système, qui envoie des courriels MSSanté à des usagers, DOIT utiliser des adresses usagers construites à partir d'Identités Nationales de Santé « qualifiées ». » | 🔴 Non implémenté (bloquant pour E009-F007) |
| RG-E009-083 | ECO.3.1.6 (§ 4.6, p.36) | Permettre de retourner un MDN à la réception | « Le système DOIT permettre de retourner un accusé de lecture (MDN) lorsqu'un message reçu le demande. » | 🟡 Partiel |

### 6.16 Exigences ENS Mon espace santé v1.3 (volet E009-F007)

> Règles issues du document *Eléments d'information à destination des éditeurs de solution MSSanté pour les professionnels — ENS Mon espace santé Messagerie V1.3* (Assurance Maladie / CNAM Dionis, 28/06/2023).

| ID | Réf. ENS | Règle | Texte ENS (résumé fidèle) | Statut |
|----|----------|-------|---------------------------|--------|
| RG-E009-084 | § 2, p.4 | Adressage des usagers mineurs | « Lorsque les données de santé transmises par Messagerie concernent un usager mineur, il faut écrire à l'adresse de messagerie usager de l'usager mineur, et non sur l'adresse de Messagerie du/des représentants légaux. » | 🔴 Non implémenté (bloquant pour E009-F007) |
| RG-E009-085 | § 6, p.8-10 | Gestion des messages de bounce MES | À réception d'un message « Message non distribué » renvoyé par MES, identifier la cause (messagerie fermée, patient non trouvé, adresse invalide, `Undelivered Mail Returned to Sender` pour taille dépassée) et présenter une erreur explicite au professionnel. | 🔴 Non implémenté |
| RG-E009-086 | § 6, p.10 | Limite stricte de 25 Mo pour envoi vers MES | « Un Professionnel envoie un message qui dépasse la taille limite totale de 25 Mo. » | 🟡 Partiel |
| RG-E009-087 | § 7, p.12-13 | Fin d'échange avec un usager | 2 méthodes distinctes possibles : (1) objet `[FIN]` ; (2) entête `X-MSS-MES = "FIN"` (ECO.2.2.8, méthode **privilégiée**). | ✅ Implémenté (task-001 — méthode 2) |
| RG-E009-088 | § 6, p.10-11 | MDN RFC 8098 pour messages vers MES | « Le mécanisme MDN est décrit dans la RFC 8098 et peut être déclenché par le professionnel en ajoutant l'entête SMTP suivante : `Disposition-Notification-To: <adresse_mssante_de_l'expéditeur>`. » | 🟡 Partiel |
| RG-E009-089 | § 9, p.15 | Gestion du `reply-to` dans messages patient | Lorsqu'un message envoyé à un usager dispose d'une entête `reply-to` valorisée avec une adresse MSS, le patient peut répondre à la BAL indiquée dans le `reply-to`. | 🟡 Partiel |

---

## 7. Couverture d'implémentation vs REM-MDV-LGC-Va2 (scope MSS)

> Estimation de la couverture réglementaire de l'EPIC E009 face au référentiel **REM-MDV-LGC-Va2.xlsx** (ANS, vague 2), filtré sur le périmètre **messagerie sécurisée santé** (chapitres « Gestion de la MSSanté », fonctions transverses MSS dans « Gestion de l'INS », « Gestion et partage des documents », « Identification électronique & ProSanté Connect », « Sécurité des SI »).
>
> **Hors scope de cette estimation** : les exigences complémentaires Ref#2 v1.0.1 non mappées au REM (§ 6.15) et les exigences ENS Mon espace santé v1.3 (§ 6.16) — issues d'autres référentiels et tracées séparément.

### 7.1 Méthodologie

L'estimation s'appuie sur les statuts déjà publiés en section 6.1–6.14 et applique la pondération suivante :

| Statut | Pondération | Lecture |
|--------|-------------|---------|
| ✅ Implémenté | 100 % | Build / tests verts, livré sur `develop`, validé end-to-end |
| 🟡 Partiel | 50 % | Tronc commun livré, cas limite ou variante non couvert(e) |
| 🔴 Non implémenté | 0 % | Aucune ligne de code, ou code retiré |

Périmètre comptable : **68 exigences** RG-E009-001 à RG-E009-068 (sections 6.1 → 6.14), correspondant aux lignes REM-MDV-LGC-Va2 filtrées messagerie.

### 7.2 Décompte par domaine

| Domaine REM-MDV-LGC-Va2 | Total | ✅ | 🟡 | 🔴 | Couverture pondérée |
|-------------------------|------:|---:|---:|---:|--------------------:|
| 6.1 Interopérabilité opérateurs MSSante | 14 | 13 | 1 | 0 | **96 %** |
| 6.2 Auto-configuration BAL MSSante | 1 | 1 | 0 | 0 | **100 %** |
| 6.3 Envoi sécurisé vers Mon Espace Santé | 5 | 3 | 2 | 0 | **80 %** |
| 6.4 Intégration Annuaire Santé | 6 | 6 | 0 | 0 | **100 %** |
| 6.5 Intégration et gestion documents reçus | 10 | 9 | 1 | 0 | **95 %** |
| 6.6 Envoi de messages et documents CDA | 8 | 8 | 0 | 0 | **100 %** |
| 6.7 Production et conservation de traces MSS | 3 | 3 | 0 | 0 | **100 %** |
| 6.8 Gestion des professionnels associés | 1 | 0 | 1 | 0 | **50 %** |
| 6.9 Biologie médicale reçue par MSSante | 6 | 4 | 1 | 1 | **75 %** |
| 6.10 Affichage des documents CDA reçus | 4 | 4 | 0 | 0 | **100 %** |
| 6.11 Navigation dossier patient | 4 | 4 | 0 | 0 | **100 %** |
| 6.12 Authentification PSC | 1 | 1 | 0 | 0 | **100 %** |
| 6.13 Sécurité | 3 | 1 | 1 | 1 | **50 %** |
| 6.14 Identité patient | 2 | 0 | 2 | 0 | **50 %** |
| **Total** | **68** | **57** | **9** | **2** | **≈ 90 %** |

Calcul : (57 × 1,0 + 9 × 0,5 + 2 × 0) / 68 = 61,5 / 68 = **90,4 %**.

### 7.3 Répartition globale

```mermaid
pie showData title Couverture E009 vs REM-MDV-LGC-Va2 (scope MSS, 68 exigences)
    "Implémenté" : 57
    "Partiel" : 9
    "Non implémenté" : 2
```

### 7.4 Lecture des écarts résiduels (9,6 %)

Les écarts restants se concentrent sur trois axes fonctionnels précis :

- **Envoi patient (E009-F007)** — RG-E009-017 (sélection usager depuis base patients) et RG-E009-018 (transmission IHE_XDM vers usager) restent partiels ; le chantier ENS Mon espace santé v1.3 traité en § 6.16 pilote leur complétion.
- **Gouvernance & sécurité de session** — RG-E009-065 (fermeture explicite de session, partiel) et RG-E009-066 (verrouillage automatique 2 h, non implémenté) relèvent d'un chantier sécurité transverse au socle, hors flux MSSante stricto sensu.
- **Identité patient** — RG-E009-067 et RG-E009-068 (gestion INS qualifiée à la réception et à l'émission) restent partiels en attendant la généralisation INS dans le module patient.
- **Conversion d'unités biologiques** — RG-E009-050 reste explicitement non priorisé.

Aucun écart bloquant pour la conformité socle MSSanté V2 : les 14 exigences `SC.MSS/CONF.*` du domaine 1 sont à **96 %** et les 3 exigences de traçabilité du domaine 7 à **100 %**.

---

## 8. Couverture d'implémentation vs EPIC NOVA Messagerie (Weda, 10/04/2026)

> Estimation de la couverture de l'EPIC E009 face à la **feature map NOVA Messagerie** (13 features F1–F13).
>
> **Source** : document interne Weda — *[EPIC] Nova Messagerie* (v1.0, Product Management Weda, rédigé le 10/04/2026, généré avec Claude Opus 4.6). Copie locale : `Docs/Referentiel/[EPIC] Nova Messagerie.pdf`. Original Loop : [SharePoint Weda](https://wedafr.sharepoint.com/:fl:/r/contentstorage/CSP_200d22eb-db19-49d7-8c6d-7484bdb4792a/Biblioth%C3%A8que%20de%20documents/LoopAppData/%5BEPIC%5D%20Nova%20Messagerie.loop?d=wb3390ec71bb94cff85384c9bc98ce6b6&csf=1&web=1&e=0BHaHG&nav=cz0lMkZjb250ZW50c3RvcmFnZSUyRkNTUF8yMDBkMjJlYi1kYjE5LTQ5ZDctOGM2ZC03NDg0YmRiNDc5MmEmZD1iJTIxNnlJTklCbmIxMG1NYlhTRXZiUjVLb2hxZ3lkNW9IeEZoMUZXZzJHdjJVVFA2UG1xQmFPRlFvZm1PTDI0ZG9zUyZmPTAxUFlXSkZZR0hCWTQzSE9JMzc1R0lLT0NNVFBFWVpaVlcmYz0lMkYmYT1Mb29wQXBwJnA9JTQwZmx1aWR4JTJGbG9vcC1wYWdlLWNvbnRhaW5lciZ4PSU3QiUyMnclMjIlM0ElMjJUMFJUVUh4M1pXUmhabkl1YzJoaGNtVndiMmx1ZEM1amIyMThZaUUyZVVsT1NVSnVZakV3YlUxaVdGTkZkbUpTTlV0dmFIRm5lV1ExYjBoNFJtZ3hSbGRuTWtkMk1sVlVVRFpRYlhGQ1lVOUdVVzltYlU5TU1qUmtiM05UZkRBeFVGbFdTa1paUVUwMU5WWTJNbEZaVGpKYVJrbFpNbEJhTmtkRE16VTFXVVElM0QlMjIlMkMlMjJpJTIyJTNBJTIyZjUzNjQ0NWItMTc1ZS00MDlmLTgzNzMtY2EwYTRkOTlhZWFmJTIyJTdE) (accès restreint Weda).
>
> ⚠️ **Note d'intégration** : deux features de la feature map NOVA relèvent d'un développement **côté Weda**, car elles supposent un accrochage natif au shell du LGC hôte (dossier patient, document produit dans Weda) que la messagerie ne peut pas réaliser seule depuis son frontend :
>
> - **F4 — Widget « nouveaux documents » dans le dossier patient** : la mise en évidence visuelle des nouveaux documents à l'ouverture d'un dossier patient nécessite l'intégration d'un widget dans l'écran « dossier patient » de Weda. La messagerie expose la donnée (documents reçus rattachés au patient) ; Weda consomme et affiche.
> - **F6 — Envoi contextuel depuis tout document Weda** : le bouton *« Envoyer via messagerie »* / *« Transmettre au patient »* depuis un document produit (ordonnance, CR, lettre…) est ajouté par Weda sur ses propres écrans de production de document. La messagerie expose l'API de composition pré-remplie ; Weda déclenche.
>
> Côté E009, la **plomberie est prête** (API expositions de messages par patient, API de composition pré-remplie, contrats DTO publiés) ; le **dernier kilomètre d'intégration UI** reste à la charge de l'éditeur Weda.
>
> Même règle de pondération qu'en § 7.1 (✅ 100 % / 🟡 50 % / 🔴 0 %).

### 8.1 Décompte feature par feature

| # | Feature NOVA | Priorité | E009 | Statut |
|---|--------------|----------|------|--------|
| F1 | Boîte de réception unifiée multi-boîtes (perso + orga) | Must | F001 95 % mono, F010 0 % multi | 🟡 |
| F2 | Classement automatique INS / CI-SIS | Must | F002 100 %, task-012 | ✅ |
| F3 | Priorisation / scoring de sévérité (CI-SIS + IA) | Must | F003 100 %, task-028 | ✅ |
| F4 | Widget "nouveaux documents" dans le dossier patient | Must | F004 + task-035 (widget dashboard, pas dossier) | 🟡 |
| F5 | Alertes temps réel urgence | Should | F005 100 % | ✅ |
| F6 | Envoi contextuel depuis tout document Weda | Must | F006 composition OK ; déclencheur LGC hors scope | 🟡 |
| F7 | Envoi vers Mon Espace Santé (DMP/MES) | Must | F007 10 % | 🔴 |
| F8 | Annuaire intégré MSSanté + RPPS multi-critères | Must | F008 100 % | ✅ |
| F9 | Carnet d'adresses personnel + organisationnel | Should | F009 100 % | ✅ |
| F10 | Rôles / permissions boîtes organisationnelles | Must | F010 0 % | 🔴 |
| F11 | Suivi d'acheminement des messages envoyés | Should | F011 30 % | 🟡 |
| F12 | Délégation de traitement à un collègue | Nice | F012 0 % | 🔴 |
| F13 | Analyse IA du contenu (enrichissement, résumé) | Nice | F013 100 % | ✅ |
| **Total** | **13** | | | **✅ 6 · 🟡 4 · 🔴 3** |

### 8.2 Répartition globale

```mermaid
pie showData title Couverture E009 vs EPIC NOVA Messagerie (13 features)
    "Implémenté" : 6
    "Partiel" : 4
    "Non implémenté" : 3
```

Calcul : (6 × 1,0 + 4 × 0,5 + 3 × 0) / 13 = 8 / 13 = **≈ 61,5 %**.

### 8.3 Lecture par priorité

| Priorité NOVA | Total | ✅ | 🟡 | 🔴 | Couverture pondérée |
|---------------|------:|---:|---:|---:|--------------------:|
| Must-have | 8 | 3 (F2, F3, F8) | 3 (F1, F4, F6) | 2 (F7, F10) | **56 %** |
| Should-have | 3 | 2 (F5, F9) | 1 (F11) | 0 | **83 %** |
| Nice-to-have | 2 | 1 (F13) | 0 | 1 (F12) | **50 %** |

### 8.4 Lecture des écarts

L'écart vs § 7 (REM ≈ 90 % / NOVA ≈ 62 %) reflète le fait que NOVA cible **au-delà du socle réglementaire** : organisation cabinet (multi-boîte, RBAC, délégation) et envoi patient MES. Les écarts se concentrent sur **3 chantiers** :

- **Cabinet multi-utilisateurs** — F1 (multi-boîte), F10 (RBAC), F12 (délégation). Trois features liées à un même socle d'identité organisationnelle absent aujourd'hui.
- **Envoi patient MES** — F7. Aligné avec les écarts identifiés en § 6.16 (ENS Mon espace santé v1.3) et § 7.4.
- **Intégration LGC hôte** — F6 (déclencheur contextuel depuis un document Weda). Côté composition / envoi, F006 livre 100 % ; l'amorce depuis le LGC est pilotée par l'éditeur du LGC.

Aucun écart sur les capacités **IA** (F3, F13) ni **annuaire** (F8, F9), où E009 livre déjà à 100 %.

---

## 9. Reste à faire — estimation de charge pour internalisation

> Chapitre opérationnel destiné au cadrage d'une **internalisation** du projet chez Weda. Consolide (a) les écarts fonctionnels et réglementaires identifiés en §§ 6, 7 et 8 et (b) les phases industrielles nécessaires pour passer en production. Les charges sont des **estimations de cadrage** en **jours·personne (j·p)**, à confirmer en *kickoff* d'équipe.

### 9.1 Reste à faire fonctionnel & réglementaire (déjà identifié)

Synthèse des écarts repris des §§ 6.1 → 6.16 (REM + Ref#2 + ENS) et de la table des features (§ Annexes / État de couverture).

> **Note :** la sécurité de session (RG-007 refresh token PSC, RG-065 fermeture explicite, RG-066 verrouillage 2 h) est déjà couverte par la plateforme **Nova** et sortie du périmètre de cette estimation.

| # | Périmètre | Détail | Charge (j·p) |
|---|-----------|--------|-------------:|
| R1 | **F007 — Envoi vers Mon Espace Santé** | RG-017, 018, 082, 084, 085, 086, 088, 089 ; adressage mineurs, bounces, MDN RFC 8098, INS qualifiée pour adresse usager | **21** |
| R2 | **F010 — RBAC multi-boîte / boîtes organisationnelles** | Modèle de rôles (médecin / secrétaire / coordinateur), partage de BAL, vues unifiée/séparée | **18** |
| R3 | **F011 — Suivi d'acheminement complet** | Au-delà de MDN/DSN : statuts agrégés, vue d'ensemble, relances | **6** |
| R4 | **F012 — Délégation de traitement** | Workflow d'attribution d'un message à un autre praticien, traçabilité | **7** |
| R5 | **Identité patient INS** | RG-067, RG-068 : généralisation INS qualifiée à l'émission et à la réception | **6** |
| R6 | **Bio — écarts intervalle de référence** | RG-053 signalement des résultats en écart (au-delà de AA/HH/LL) | **4** |
| R7 | **Format objet courriel + PDF/A-1** | RG-078, RG-079 : alignement strict ECO.2.1.3 et ECO.2.1.5 | **3** |
| R8 | **Pros associés au parcours** | RG-048 (LABEL.06) : liste des professionnels associés à la prise en charge | **4** |
| R9 | **Visualisation + classement 1 clic** | RG-034 : amélioration de l'intégration au dossier patient | **4** |
| R10 | **Conversion d'unités biologiques inter-CR** | RG-050 — explicitement non priorisé, gardé pour mémoire | *0 (non priorisé)* |
| | **Sous-total fonctionnel & réglementaire** | | **≈ 73** |

### 9.2 Phases industrielles (mise en production)

Phases listées par l'équipe produit, complétées par les jalons standard d'un go-live SaaS santé HDS.

| # | Phase | Description | Charge (j·p) |
|---|-------|-------------|-------------:|
| P1 | **QA — carte de tests** | Campagne QA structurée sur l'ensemble des fonctionnalités (golden paths + edges), automatisation de la non-régression | **10** |
| P2 | **DevOps — intégration backend** | Pipelines CI/CD, hébergement HDS, gestion des secrets, déploiement multi-env (dev / pré-prod / prod), feature flags, observabilité | **8** |
| P3 | **Front — ajustement design** | Pass design system sur les deux frontends (Angular + Blazor), responsive, accessibilité visuelle | **10** |
| P4 | **Réajustement fonctionnel (retours produit)** | Itérations sur la base des retours de l'équipe produit après revue end-to-end | **8** |
| P5 | **Sécurité — alignement OWASP** | Revue OWASP Top 10 + ASVS niveau santé, correctifs, durcissement headers, validation entrées, gestion sessions | **6** |
| P6 | **IA — alignement provider Weda** | Ajustement des appels (modèles, prompts, quotas, residency HDS) au provider IA finalement retenu par Weda | **8** |
| P7 | **Pré-production Azure** | Provisionnement environnement, configuration, tests de bout en bout en conditions proches prod | **4** |
| P8 | **Pilote « Secure » (2 médecins)** | Mise en ligne sur l'environnement Secure, accompagnement de 2 médecins pilotes, collecte de feedback, hotfix | **5** |
| P9 | **Conformité MOTCO2** | Passage de la grille de tests **MOTCO2** (*MSSanté Outil de Test et COnformité au Référentiel #2*, ANS) — couvre les exigences `ECO.*` du Ref#2 v1.0.1 | **5** |
| P10 | **Dev d'ajustement post-MOTCO2** | Correctifs sur les non-conformités révélées par MOTCO2 (réserve dimensionnée par expérience secteur) | **8** |
| | **Sous-total phases industrielles** | | **≈ 72** |

### 9.3 Production-readiness complémentaire (ajouts recommandés)

Phases non explicitement listées par le produit mais indispensables pour un go-live SaaS santé sérieux.

> **Note :** sortis du périmètre car déjà couverts par la plateforme Nova / Weda — audit RGPD/HDS, homologation CNDA, accessibilité RGAA, plan de migration depuis Weda Échange, observabilité (déjà industrialisée via Grafana).

| # | Phase | Description | Charge (j·p) |
|---|-------|-------------|-------------:|
| C1 | **Tests de charge & performance** | Scénarios SMTP/IMAP en volume, IA, recherche annuaire ; tuning DB et caches | **6** |
| C2 | **Pentest externe + remédiation** | Test d'intrusion par un cabinet tiers (PASSI), correctifs prioritaires | **12** |
| C3 | **Documentation utilisateur + aide en ligne** | Manuel pro de santé, captures, FAQ, vidéos courtes, tooltips contextuels | **10** |
| C4 | **Formation & change management** | Supports formateurs, sessions cabinet-pilote, plan de communication, kit migration Weda Échange → NOVA | **10** |
| C5 | **Support N1/N2 — runbooks** | Procédures incident, escalade, monitoring d'alerte, *rotas* astreinte initiale | **6** |
| C6 | **Plan de continuité (DRP / backup)** | Sauvegardes BDD chiffrées, plan de bascule, RTO/RPO documentés, exercice de restore | **6** |
| C7 | **Réserve risques & coordination** | Buffer ~10 % (intégrations tierces, dépendances ANS, ajustements imprévus, *demos* et go/no-go) | **15** |
| | **Sous-total production-readiness** | | **≈ 65** |

### 9.4 Synthèse de charge

| Bloc | Charge (j·p) |
|------|-------------:|
| 9.1 Fonctionnel & réglementaire restant | **≈ 73** |
| 9.2 Phases industrielles produit | **≈ 72** |
| 9.3 Production-readiness complémentaire | **≈ 65** |
| **Total cadrage internalisation** | **≈ 210 j·p** |

**Lecture rapide :**

- Avec une équipe **dédiée de 5 ETP** (2 back, 2 front, 1 QA-DevOps mutualisé) et ≈ 18 j·p ouvrés / mois·ETP, ce volume correspond à **≈ 2,3 mois calendaires** (≈ 10 semaines) de delivery focalisé.
- La trajectoire critique est **F007 (envoi MES) → MOTCO2 → pilote Secure** : ces 3 jalons s'enchaînent, sans parallélisation possible, et conditionnent la date de production.
- Les chantiers **F010 / F012 (organisation cabinet)** peuvent partir en parallèle dès que le socle RBAC est cadré ; ils ne bloquent pas la conformité MSSanté mais conditionnent la valeur pour les cabinets multi-praticiens.
- Le bloc **C2 (pentest)** est à enclencher **avant** la fin du delivery technique car le cycle externe PASSI est long.

> Ces estimations sont volontairement **prudentes mais non gonflées** : elles supposent une équipe formée au stack, sans pivot d'architecture en cours de route. À pondérer si l'équipe entrante doit absorber simultanément le contexte fonctionnel et le code legacy de Weda Échange.

---

## 10. Migration Weda Échange → NOVA Messagerie

> **Aucun processus technique de migration de données n'est requis dans le cadre de ce projet.**

La bascule depuis Weda Échange vers NOVA Messagerie repose entièrement sur la mécanique **IMAP**, qui est par nature un protocole de **synchronisation côté serveur**. Lorsqu'un praticien configure sa boîte aux lettres MSSante dans NOVA Messagerie pour la première fois :

1. La **synchronisation IMAP** s'établit automatiquement avec l'opérateur MSSante du praticien (auto-configuration via DNS SRV — cf. RG-E009-015).
2. **L'ensemble des courriels déjà stockés** dans la BAL — qu'ils aient été reçus via Weda Échange ou tout autre client MSSante antérieur — sont automatiquement **récupérés** par NOVA Messagerie via la synchronisation initiale.
3. Chaque message rapatrié passe par le **pipeline d'analyse IA** de la messagerie : extraction des métadonnées CDA, détection de doublons (algorithme normatif INT.18), tagging clinique, scoring de sévérité, rattachement automatique au patient (INS qualifiée ou reconnaissance documentaire), détection des résultats biologiques anormaux.
4. Le praticien retrouve **sa boîte historique entièrement classée et exploitable** dans NOVA Messagerie, sans intervention manuelle ni perte d'historique.

**Conséquences opérationnelles :**

- **Pas de script de migration** à développer, pas de fenêtre de bascule, pas d'interruption de service.
- **Pas de reprise d'historique** à coder côté Weda Échange : l'ancien client n'a aucune donnée propriétaire à transmettre — la source de vérité reste la BAL côté opérateur MSSante.
- **Coexistence transparente** des deux clients pendant la phase de bascule : le praticien peut continuer à utiliser Weda Échange en parallèle, les deux voient le même état serveur.
- **Pas de risque de divergence ni de perte d'audit** : les actions tracées dans NOVA Messagerie (lectures, envois, suppressions, acquittements biologie) sont propres au nouveau client ; l'historique d'audit Weda Échange reste consultable séparément côté Weda.

> Ce point est explicitement à distinguer d'un éventuel chantier *Plan de migration* (initialement listé puis retiré du périmètre § 9.3) : le seul effort de bascule réside dans la **conduite du changement** — formation, communication clients, accompagnement — pas dans un traitement technique de données.

---

## Annexes

### A. Sources documentaires

#### Sources primaires

- **Référentiel socle MSSanté #2 — Clients de Messageries Sécurisées de Santé**, ANS, version 1.0.1 du 18/01/2024, 57 pages. Définit **34 exigences `ECO.*` obligatoires** pour les BAL personnelles/organisationnelles (§ 6.1.1) et les exigences complémentaires pour BAL applicatives (§ 6.1.2). Base de la conformité technique MSSanté.

- **Eléments d'information à destination des éditeurs de solution MSSanté pour les professionnels — ENS Mon espace santé Messagerie V1.3**, Assurance Maladie / CNAM Dionis, 28/06/2023, 15 pages. Précise les **comportements spécifiques à MES** : adressage mineurs, bounces, fin d'échange, MDN RFC 8098, `reply-to`. Base de E009-F007.

#### Sources secondaires (contextuelles)

- `docs/synthese-direction-messagerie.md` (2026-04-11) — synthèse direction produit, indicateurs de couverture par phase et par persona.
- `docs/analyse-conformite-messagerie.md` (juillet 2025) — analyse fonctionnelle vs spécification NOVA + matrice des 72 exigences REM Ségur, cartographie fonctionnelle.
- `docs/Referentiel/MSSANTE/Guide_de_mise_en_oeuvre_MSSante_et_alimentationDMP_v1.0.0_20160323 (1).pdf` — guide historique MSSante / DMP (2016).
- `docs/Referentiel/MSSANTE/ANS_MSS_Manuel_d'utilisation_Outil_de_test_editeurs_MOTCO2_publique_20231220_v1.0-rwceJ8RA.pdf` — manuel de l'outil de test éditeurs MOTCO2.

> La liste exhaustive des tasks contributives et leurs apports techniques détaillés est dans [`E009-Changelogs.md`](./E009-Changelogs.md), annexe C.

### B. Table de correspondance REM Ségur ↔ Ref#2

> Référence croisée pour naviguer entre la numérotation REM Ségur (REM-MDV-LGC-Va2) utilisée en section 6.1-6.14 et la numérotation ECO.* du Ref#2 v1.0.1. Utile pour les audits de conformité.

| REM Ségur | Ref#2 ECO.* | Règle | RG-E009 |
|-----------|-------------|-------|---------|
| SC.MSS/CONF.01 | ECO.1.1.1 | TLS 1.2 minimum | RG-E009-001 |
| SC.MSS/CONF.03 | ECO.1.1.3 | Suites de chiffrement | RG-E009-002 |
| SC.MSS/CONF.05 | ECO.1.0.1 | SMTP + STARTTLS | RG-E009-003 |
| SC.MSS/CONF.06 | ECO.1.0.2 | IMAP4 + STARTTLS | RG-E009-004 |
| SC.MSS/CONF.07 | ECO.1.2.1 | Cinématique TLS + XOAUTH2 | RG-E009-005 |
| SC.MSS/CONF.08 | ECO.1.2.3 | Isolation des erreurs | RG-E009-006 |
| SC.MSS/CONF.10 | ECO.1.2.6 | Fin session sur jeton de rafraîchissement invalide | RG-E009-007 |
| SC.MSS/CONF.11 | ECO.1.2.7 | Réouverture automatique | RG-E009-008 |
| SC.MSS/CONF.14 | ECO.2.4.2 | Entête X-MSS-INS | RG-E009-009 |
| SC.MSS/CONF.15 | ECO.2.4.1 | Entête X-MSS-CODECDA | RG-E009-010 |
| SC.MSS/CONF.16 | ECO.2.4.3 | Entête X-MSS-NIL | RG-E009-011 |
| SC.MSS/CONF.22 | ECO.1.1.7 | Conservation dernière CRL | RG-E009-012 |
| SC.MSS/CONF.27 | ECO.1.1.10 | Certificat IGC Santé Organisation | RG-E009-013 |
| SC.MSS/CONF.28 | ECO.1.2.5 | Jeton d'accès PSC non permanent | RG-E009-014 |
| SC.MSS/CONF.04 | ECO.1.1.9 | Auto-configuration DNS SRV | RG-E009-015 |
| SC.MSS/CONF.21 | ECO.2.2.8 | Entête X-MSS-MES "FIN" | RG-E009-016 |
| SC.MSS/UX.32 | ECO.3.1.5 | Écrire à un usager | RG-E009-017 |
| MSS/va1.01 | ECO.2.1.1 | Documents IHE_XDM | RG-E009-018 |
| SC.MSS/UX.25 | ECO.3.1.1 | Distinguer pro/patient | RG-E009-028 |
| SC.MSS/UX.28 | ECO.3.1.3 | Masquer préfixe XDM | RG-E009-029 |
| SC.MSS/UX.31 | ECO.3.1.2 | Afficher nom/INS usager | RG-E009-030 |
| MSS/va1.08 | ECO.2.2.2 | Entêtes RFC 5322 réponse | RG-E009-037 |
| MSS/va1.11 | ECO.2.2.4 | Content-Type | RG-E009-038 |
| MSS/va1.12 | ECO.2.2.1 | Message-ID | RG-E009-039 |
| MSS/va1.14 | ECO.3.1.6 (retour) | Retour MDN | RG-E009-041 + RG-E009-083 |
| MSS/va1.15 | ECO.2.3.1 | Demande DSN | RG-E009-042 |
| MSS/va1.16 | ECO.2.2.7 | Libellé signifiant expéditeur | RG-E009-043 |
| SC.MSS/CONF.17 | ECO.4.1.1 | Traces fonctionnelles | RG-E009-045 |
| SC.MSS/CONF.18 | ECO.4.1.2 | Contenu de la trace | RG-E009-046 |
| SC.MSS/CONF.20 | ECO.3.1.4 | Recherche Annuaire Santé | RG-E009-021 |
| — | ECO.1.1.5 | Expiration certificat | RG-E009-075 |
| — | ECO.1.1.6 | Révocation certificat | RG-E009-076 |
| — | ECO.2.1.2 | patientId METADATA.XML | RG-E009-077 |
| — | ECO.2.1.3 | Format objet XDM/1.0/DDM+ | RG-E009-078 |
| — | ECO.2.1.5 | PDF/A-1 depuis CDA | RG-E009-079 |
| — | ECO.2.1.6 | Nommage PDF | RG-E009-080 |
| — | ECO.2.2.3 | UTF-8 | RG-E009-081 |
| — | ECO.2.2.6 | Adresse usager = INS qualifiée | RG-E009-082 |

Les règles `BIO/va1.*`, `ANN/va1.*`, `SC.CDA/*`, `LGC.*`, `SC.SSI/*`, `SC.PSC.01`, `SENTINELLE.*`, `INS/va1.*`, `ERGO/va1.*`, `LABEL.06`, `AMBU.MSS/va1.02` proviennent d'autres référentiels CI-SIS / Ségur spécialisés et n'ont pas d'équivalent ECO.* dans Ref#2 v1.0.1.

Les règles `RG-E009-084` à `RG-E009-089` sont propres à ENS Mon espace santé v1.3.

---

## État de couverture (2027-01-02)

> Photographie de l'état actuel de l'EPIC, feature par feature. Le détail ingénierie de chaque task contributive (numéros de PR, NuGet, tests, audit grep) est dans [`E009-Changelogs.md`](./E009-Changelogs.md), annexe C.

| Feature | Statut | Couverture | Tasks contributives |
|---------|--------|------------|---------------------|
| E009-F001 | 🟢 Implémenté | 95% — dossiers IMAP CRUD complets, opérations en masse (déplacer/lu/marquer), mono-boîte (multi-boîte via F010), jauge d'occupation de la boîte ; pilotage de la synchronisation d'arrière-plan (pause / relance / arrêt) effectif et état fidèle — task-188 ; gestes hors ligne rejoués jusqu'au succès, jamais effacés en silence — task-330 | task-087, task-330 |
| E009-F002 | 🟢 Implémenté | 100% — traitement CDA et IHE_XDM complet, paire CDA/PDF fusionnée, détection doublons et versions normative INT.18 ; rattachement manuel possible même sans candidat (recherche de la fiche, confirmation), corrigeable (détacher, changer de patient) et tracé — task-331 | task-010, task-013, task-034, task-331 |
| E009-F003 | 🟢 Implémenté | 100% — tags urgence, tagging IA, détection biologie anormale, acquittement médico-légal | task-005, task-028 |
| E009-F004 | 🟢 Implémenté | 100% — Vue temporelle patient, Timeline biologie horizontale, Synthèse clinique livrées sur les deux frontends ; widget Patient sur le dashboard ; dossier et biologie définis par la fiche (document rattaché visible, identités d'un même matricule séparées) — task-331 | task-035, task-331 |
| E009-F005 | 🟢 Implémenté | 100% — canaux temps réel + préférences | — |
| E009-F006 | 🟢 Implémenté | 100% — composition + envoi + accusés + annule et remplace ; « Corriger l'orthographe » avec aperçu et validation, sur les trois fronts (flag `ai_text_correction`, désactivé en production) — task-349 ; un seul chemin d'envoi : brouillon complet, transfert par référence, trace dans « Envoyés » — task-329 | task-002, task-006, task-008, task-009, task-349, task-329, task-651, task-657 |
| E009-F007 | 🔴 Non impl. | 10% — paquet IHE_XDM possible, intégration envoi à confirmer, opposition implémentée, bounces/fin d'échange à ajouter | task-003 |
| E009-F008 | 🟢 Implémenté | 100% — service d'annuaire avec 5 stratégies de recherche | — |
| E009-F009 | 🟢 Implémenté | 100% — CRUD complet, favoris, groupes, fusion | — |
| E009-F010 | 🔴 Non impl. | 0% — Modèle RBAC explicite (médecin / secrétaire / coordinateur) | — |
| E009-F011 | 🟡 Partiel | 30% — MDN / DSN OK, suivi complet à faire | — |
| E009-F012 | 🔴 Non impl. | 0% — Workflow d'attribution d'un message à un autre praticien | — |
| E009-F013 | 🟢 Implémenté | 100% — chat multi-emails avec contexte, résumés, tags, recherche sémantique, plugin 5 actions ; recherche exhaustive et fiable : pannes signalées, chaque filtre appliqué — task-338 | task-192, task-338 |
| E009-F014 | 🟢 Implémenté | 100% — CRUD signatures HTML, signature par défaut, éditeurs sur les deux frontends | task-648 |
| E009-F015 | 🟢 Implémenté | 100% — CRUD modèles par catégorie, 4 endpoints IA, éditeurs sur les deux frontends | — |

**Paramètres (5.3)** — Un réglage enregistré est gardé. Si vos réglages deviennent illisibles, l'application reprend ses valeurs par défaut et vous laisse régler de nouveau (task-650).

**Réponse et transfert (E009-F006)** — Un tableau reçu reste un tableau : chaque valeur est en face de son analyse, à l'écran et chez le destinataire, sur le web et sur le mobile (task-657).

**Signature (E009-F014)** — Le message reçu porte une seule signature, celle de la personne qui l'envoie, ou aucune si elle l'a choisi (task-648).

**Pièces jointes reçues (E009-F001)** — Un fichier placé par l'expéditeur dans le texte du message apparaît dans les pièces jointes, comme les autres (task-647).

**Conversations (E009-F001)** — Chaque échange garde sa ligne, ses messages et ses destinataires, même quand deux correspondants numérotent leurs messages de façon proche (task-646).

**Alerte de biologie anormale (E009-F005)** — Quand le laboratoire signale une valeur, le praticien connecté reçoit un avis distinct des autres, sans nom de patient ni valeur. Il est actif tant que le praticien ne l'a pas coupé (task-635).

**Résultats à traiter en une fois (E009-F003)** — « Traiter les résultats sans anomalie » ne traite que les résultats que la messagerie a pu lire. Un résultat reçu seulement en PDF ou en texte reste à traiter : le praticien l'ouvre et le lit. Une seule valeur lue suffit pour qu'un compte rendu compte comme lu ; l'aide en ligne le dit et invite à ouvrir les documents avant ce geste (task-636).

**Patient qui écrit avant son premier compte rendu (E009-F002)** — Sa fiche garde son nom entier, et ses comptes rendus suivants s'y rangent seuls (task-613).

**Identité du patient (E009-F002)** — Un document dont le prénom contredit celui de la fiche n'est plus rangé seul : il attend « à intégrer ». Tout document mal rangé se corrige depuis le détail du message, et la correction tient (task-612).

**Résultats de laboratoire (E009-F002)** — Dans un fichier HPRIM, chaque patient garde son compte rendu sous sa propre identité, même si la fin du fichier est incomplète ou si des lignes vides s'y sont glissées (task-611).

**Pièces jointes (E009-F006)** — Quand un fichier joint n’a pas de nom, la messagerie lui attribue un nom générique et transmet son contenu intact au destinataire (task-579).

**Envoi des brouillons (E009-F006)** — Si les dernières modifications sont illisibles, la messagerie bloque l’envoi et conserve le brouillon enregistré (task-578).

**Couverture EPIC consolidée : 80%** (12 features sur 15 au moins partiellement livrées, dont 11 implémentées à 100%).

---

## Synthèse fonctionnelle des changelogs

Cette synthèse digère l'historique des versions en langage produit. Le détail ingénierie (numéros de PR, versions NuGet, métriques tests, audits grep) est consigné dans le document frère [`E009-Changelogs.md`](./E009-Changelogs.md).

> **↪ Renvoi vers l'EPIC E016 — travailler sans sa carte, envoyer avec elle** (task-320,
> en attente de merge). Le fonctionnement **sans carte CPS** de la messagerie évolue ; il
> est décrit dans [E016 — Socle multi-tenant](./E016-socle-multi-tenant.md), section
> *Travailler sans sa carte, envoyer avec elle*. En résumé :
>
> - sans sa carte, le médecin **lit**, **classe** et **rédige** comme d'habitude ;
> - lu / non lu, signalement et suppression faits sans carte sont **appliqués au retour de
>   la carte**, comme auparavant ;
> - un message rédigé sans carte **ne part plus de lui-même** au retour de la carte ni à la
>   synchronisation suivante : il est mis de côté, **« prêt à partir »** ;
> - carte présentée, le médecin retrouve ses messages prêts à partir, les relit, puis choisit
>   pour chacun **Envoyer** ou **Annuler**. L'envoi lui est imputé à l'instant de cette
>   confirmation.
>
> Là où la présente fiche évoque une file d'envois hors ligne « synchronisée
> automatiquement au retour de la connexion », c'est cette description qui fait foi.

### Fonctionnalités métier

- **v1.137 — Un tableau de résultats reste lisible dans votre réponse** (task-657) : sur le web, répondre à un message qui contenait un tableau en collait toutes les valeurs, à l'écran comme chez votre confrère.
  - **Chaque valeur reste en face de son analyse**, que vous répondiez, transfériez ou rouvriez un brouillon.
  - **Les images venues d'internet placées dans un tableau ne se chargent pas** pendant que vous écrivez. Un texte les remplace à l'écran, même pour le logo de votre signature s'il est dans un tableau. Votre correspondant reçoit bien l'image.
  - **Limite actuelle** : ouvrir une réponse à un très long tableau, de plusieurs centaines de lignes, prend un peu de temps.
- **v1.136 — Des réglages abîmés ne bloquent plus votre messagerie** (task-650) : la page des paramètres pouvait rester en erreur, sans moyen de la réparer, et l'avis de résultat anormal n'arrivait plus.
  - **Vous gardez la main.** L'application reprend ses valeurs par défaut, et votre prochain réglage est enregistré.
  - **L'avis de résultat anormal part**, comme pour une personne qui n'a rien réglé.
  - **Votre réglage ne revient plus en arrière.** Deux premiers réglages faits en même temps, sur deux appareils, ne se contredisent plus : le dernier l'emporte.
  - **L'accusé de lecture part** même si l'identité enregistrée pour la boîte est illisible. Elle est alors à saisir de nouveau.
  - **À la mise à jour**, s'il existait plusieurs versions de vos réglages, seule la plus récemment modifiée est gardée.
  - **Limite actuelle** : aucun message ne signale que les valeurs par défaut ont été reprises. Si vous aviez activé la synchronisation complète, réactivez-la.
- **v1.134 — La signature envoyée est celle que vous voyez** (task-648) : un courrier préparé par une secrétaire pouvait partir avec sa signature, et un message sans signature à l'écran partait quand même signé.
  - **Une seule signature.** Elle se place au-dessus du message cité, sur le web et sur le mobile.
  - **« Aucune signature » est respecté.** Le choix vaut pour tous les envois. Il est gardé dans le brouillon, même si une autre personne l'envoie.
  - **Un brouillon repris prend votre signature.** Elle s'affiche dès l'ouverture, avant l'envoi. Sans signature enregistrée, le message part sans.
  - **Le texte saisi dans la zone de signature n'est pas perdu** quand la signature change.
  - **Limite actuelle** : les brouillons enregistrés avant cette version gardent leur signature d'origine. Vérifiez-la avant l'envoi.
- **v1.133 — Aucun fichier reçu ne passe inaperçu** (task-647) : certains logiciels placent un compte rendu ou une photo dans le texte du message. Rien ne le signalait au praticien.
  - **Le fichier est dans la liste.** Il apparaît dans les pièces jointes, s'ouvre et part avec un transfert, sur le web et sur le mobile.
  - **Une image déjà visible dans le texte n'est pas répétée.** Une image que le texte n'affiche pas, comme certains logos de signature, apparaît dans la liste.
  - **Limite actuelle** : un fichier sans nom ou un message joint est signalé, mais ne s'ouvre pas encore. Un message qui en contient un ne peut pas être transféré tel quel.
  - **Ce qui ne change pas** : les messages déjà reçus gardent leur liste d'origine.
- **v1.132 — Deux échanges sans lien ne se mélangent plus** (task-646) : dans de rares cas, deux correspondances sur deux patients différents pouvaient être réunies en une seule.
  - **La réponse part aux bons correspondants.** Répondre à un échange n'écrit plus au correspondant d'un autre patient.
  - **Chaque échange a sa ligne.** La liste montre les deux échanges, avec leur nombre de messages juste, connecté ou hors ligne.
  - **Un message non ouvert reste non lu.** Ouvrir un échange ne marque plus comme lu le message d'un autre correspondant.
  - **Ce qui ne change pas** : un échange réel reste entier. Les réponses déjà envoyées ne sont pas modifiées.
- **v1.131 — Un résultat anormal prévient vraiment le praticien** (task-635) : le réglage existait, mais aucun avis ne partait.
  - **Un avis qui se reconnaît.** « Résultat biologique anormal », ou « critique », s'affiche avec un signe distinctif et le nom de l'expéditeur, sur le web et sur le mobile. Il ne montre ni le patient, ni l'objet, ni la valeur.
  - **Un seul avis par message.** Le praticien qui a coupé ces alertes reçoit l'avis ordinaire, s'il l'a activé. « Uniquement les messages urgents » ne retient jamais un résultat anormal.
  - **Chacun ses réglages.** Deux personnes sur la même boîte reçoivent chacune l'avis qu'elles ont choisi.
  - **À vérifier une fois.** Un praticien qui a déjà enregistré ses paramètres sur le web peut y trouver cette alerte sur « NON » : il lui suffit de l'activer.
- **v1.130 — « Traiter les résultats sans anomalie » laisse à traiter ce qui n'a pas pu être lu** (task-636) : ce geste traitait aussi les résultats reçus seulement en PDF ou en texte, dont la messagerie ne connaît pas les valeurs. Un résultat anormal pouvait ainsi quitter « À traiter » sans avoir été lu. Désormais, seuls les messages dont chaque compte rendu a été lu, sans valeur signalée par le laboratoire, sont traités. La confirmation le rappelle, sur le web et sur le mobile, et « Annuler » remet les messages à traiter.
- **v1.128 — Un patient qui vous écrit en premier retrouve ses comptes rendus dans sa fiche** (task-613).
  - **Son nom reste entier.** Quand un patient inconnu écrit depuis Mon espace santé, sa fiche garde tous les mots de son nom. « Marie LE GALL » n'est plus enregistrée sous « GALL ».
  - **Ses comptes rendus se rangent seuls.** Le nom du message est provisoire : il est comparé au nom de naissance et au nom d'usage du document. Le premier compte rendu qui concorde fixe le nom de naissance, le prénom et la date de naissance de la fiche.
  - **Les fiches au nom déjà coupé se corrigent** à l'arrivée du prochain compte rendu qui concorde.
  - **Au moindre doute, rien n'est rangé.** Un compte rendu au nom d'une autre personne attend « à intégrer », même s'il porte la même INS.
  - **Ce qui reste à savoir** : les documents déjà « à intégrer » se rangent toujours à la main.

- **v1.127 — Un document ne se range plus dans la fiche d'un proche, et une erreur se corrige toujours** (task-612).
  - **Le prénom est vérifié.** Deux jumeaux partagent le nom et la date de naissance. Si l'expéditeur a confondu leurs identités, le document attend désormais « à intégrer » au lieu d'entrer dans le mauvais dossier. Tous les prénoms du document sont comparés : un seul prénom commun suffit pour le ranger.
  - **Tout document rattaché peut changer de patient ou être détaché**, même s'il porte une INS. Pour un document rangé automatiquement, ouvrez « Plus d'actions », puis « Corriger le patient ». L'écran habituel ne change pas.
  - **Une question vous protège.** Quand le document porte l'INS de la fiche qu'il quitte, la messagerie demande : « Ce document porte l'INS de cette fiche. Le retirer quand même ? ».
  - **La correction tient**, même si le message est déplacé, relu ou sorti de la corbeille. Elle est consignée au nom de la personne qui l'a faite.
  - **Ce qui reste à savoir** : les documents déjà rangés ne sont pas réexaminés. Deux prénoms dont l'un contient l'autre, comme « Marie » et « Marie-Anne », sont considérés comme concordants.

- **v1.126 — Aucun patient n'est oublié dans un fichier de laboratoire mal terminé** (task-611).
  Quand un fichier HPRIM contient plusieurs patients, chacun a son compte rendu, même s'il manque la fin du fichier ou si le laboratoire a mis plusieurs fichiers bout à bout.
  Des lignes vides en trop avant un patient ne décalent plus son nom ni sa date de naissance.
  **Ce qui reste à savoir** : si la séparation entre deux patients manque ou est abîmée, leurs résultats peuvent encore être mélangés. En cas de doute, ouvrez le fichier joint au message.

- **v1.125 — Une pièce jointe sans nom arrive avec le courrier** (task-579).
  Le destinataire la reçoit sous le nom `piece-jointe.bin`, y compris si vous envoyez le courrier depuis vos brouillons.

- **v1.124 — Vos dernières modifications sont prises en compte avant l’envoi** (task-578).
  Si la messagerie ne peut pas lire les modifications, elle vous prévient et n’envoie rien.
  La version enregistrée reste dans les brouillons. Vérifiez le contenu, les destinataires et les pièces jointes avant de réessayer.

- **v1.122 — Le fichier HPRIM joint se lit à l'écran** (task-535, messagerie web et application mobile) :
  - **Un clic sur le fichier `.hpm` joint l'affiche en texte** dans la vue de lecture du message, tel que le laboratoire l'a envoyé, lignes techniques comprises. Il n'est plus téléchargé, quel que soit le type que la messagerie de l'expéditeur lui a donné.
  - **Les accents sont justes** : « Hémoglobine », « Créatinine » s'affichent correctement, que le laboratoire ait écrit son fichier sous Windows, sur un ancien poste DOS ou sur Mac. Le mobile n'affiche plus de « � ».
  - **Ce qui ne change pas** : le compte rendu HPRIM décodé du message, la vue conversation, l'affichage des PDF et des images. Un autre fichier de type inconnu reste téléchargé.
- **v1.121 — Un mail de laboratoire à plusieurs patients se lit patient par patient** (task-534, messagerie web et application mobile) :
  - **Chaque document nomme son patient** : dans la messagerie web, l'onglet du document porte le titre suivi du nom du patient ; dans l'application mobile, le nom figure en tête du document ouvert.
  - **La vue Biologie sépare les patients** : chaque bloc commence par le patient et sa date de naissance, tels que le laboratoire les a écrits.
  - **Les documents gardent l'ordre du fichier reçu** : le premier résultat du laboratoire s'affiche en premier, sur les deux applications. Les messages déjà reçus avant cette version gardent leur ordre d'origine.
  - **Un résultat HPRIM se présente comme tel dans la messagerie web** : le bouton s'intitule « HPRIM » et montre le tableau des résultats, puis le texte du laboratoire, dans le message comme dans la fiche patient. « CDA structuré » reste pour un compte rendu CDA.
- **v1.120 — Un refus s'affiche une seule fois, avec son vrai motif** (task-381, messagerie web) :
  - **Quand la messagerie refuse une action pour une raison précise** (carte d'un autre praticien sur la boîte, message peut-être déjà parti…), seul l'écran de la messagerie l'explique. Le message générique « Accès refusé » ou « Service temporairement indisponible » ne s'y ajoute plus pour le contredire.
  - **Une vraie panne** (serveur injoignable, passerelle) reste signalée par le message générique, comme avant.
- **v1.119 — Le journal d'audit montre tout, et vos paramètres résistent à une panne** (task-380, messagerie web) :
  - **Chaque action sur un message a sa ligne** : lu, signalé, déplacé, supprimé, le journal les montre toutes, dans l'ordre que vous demandez. Un tri ou un filtre « Erreurs uniquement » reste en place quand vous changez de période.
  - **La période choisie est celle de votre journée** : du 1er au 1er octobre couvre toute la journée du 1er, à votre heure.
  - **L'export contient tout ce que le filtre trouve**, pas seulement la page affichée.
  - **L'aperçu montre le bon message**, même si vous passez vite d'une ligne à l'autre ; s'il a quitté son dossier, l'écran le dit.
  - **Vos paramètres ne sont jamais remplacés par des valeurs par défaut** : s'ils ne peuvent pas être lus, l'écran le dit et rien n'est modifiable jusqu'à ce que vous cliquiez sur « Réessayer ». Un enregistrement en échec est signalé, et le suivant part normalement.
  - **La recherche de patient** dit ce qu'elle cherche : le nom.
- **v1.118 — La liste montre ce qu'elle annonce, et dit quand elle ne peut pas** (task-377, messagerie web et application mobile) :
  - **« Bio à acquitter » montre tous vos résultats en attente**, pas seulement ceux de la page affichée. Le nombre de la puce et la liste disent la même chose.
  - **« Mails du patient » reste ouvert** et se parcourt page par page ; il ne revient plus tout seul à la boîte de réception. L'identifiant du patient ne passe plus dans les adresses échangées avec le serveur.
  - **La recherche s'efface quand vous changez de dossier**, et « effacer » arrête une recherche encore en cours.
  - **Sans volet de lecture**, « Version précédente » et l'assistant fonctionnent.
  - **Une panne se voit** : le tableau de bord, la puce, les dossiers ou la liste affichent « indisponible » avec un bouton « Réessayer », au lieu d'un zéro ou d'une liste vide.
- **v1.117 — La délégation de boîte est retirée, en attendant la nouvelle forme proposée par Mailiz** (task-401, application mobile et messagerie web) :
  - **Ce qui change pour vous** : la section « Boîtes déléguées », le choix de la boîte au nom de laquelle vous écrivez et le bandeau « Boîte de … (délégation) » disparaissent. Ils décrivaient un accès que Mailiz ne propose plus.
  - **Pourquoi** : Mailiz donne désormais l'accès à la boîte d'un confrère d'une autre façon, avec votre propre carte (Pro Santé Connect), en ouvrant directement sa boîte. Cette nouvelle forme sera proposée dans une prochaine version.
  - **Ce qui ne change pas** : votre propre boîte, vos documents, vos résultats de biologie (comptes rendus et HPRIM) et vos envois fonctionnent comme avant.
  - **Le principe reste** : quand la délégation reviendra, rien de la boîte d'un confrère ne sera conservé chez vous.
  - Les évolutions v1.109, v1.110, v1.111 et v1.114, ainsi que les mentions « Boîte d'un confrère » des versions suivantes, sont donc retirées.
- **v1.116 — Un résultat HPRIM se lit comme un compte rendu de biologie CDA** (task-392, application mobile et messagerie web) :
  - **L'anomalie est le jugement du biologiste.** Une valeur n'est signalée, mise en évidence, comptée dans « anormaux non lus » et mise dans la file « à acquitter » que si **le laboratoire l'a indiquée** (bas, haut, critique, anormal). C'est la règle des comptes rendus CDA. Une valeur hors de ses normes sans indication du laboratoire s'affiche normalement, ses normes à côté : vous voyez l'écart et vous en jugez. Cette règle remplace celle de la v1.113.
  - **Dans la messagerie web, la même règle vaut aussi pour les comptes rendus CDA.** Une valeur hors normes sans code du laboratoire n'y est plus colorée, comme sur le mobile.
  - **Le résultat partiel se voit** : la mention « partiel » figure sur la ligne, en tête du document et sur la frise de biologie du patient.
  - **Le code du laboratoire est présenté comme un « code labo »**, jamais comme un code LOINC. La seconde valeur, dans une autre unité, s'affiche quand le laboratoire la donne.
  - **Le texte du compte rendu est lisible**, sans les lignes techniques du laboratoire. Le tableau des résultats vient en tête, le texte ensuite.
  - **Boîte d'un confrère** : même lecture, avec la même règle d'anomalie, et rien n'en est conservé chez vous.
- **v1.115 — Le même résultat HPRIM, rattaché deux fois au même patient, est signalé comme doublon** (task-391) :
  - **Quand un laboratoire renvoie le même résultat**, par un renvoi ou un double adressage, le second exemplaire rattaché au même patient porte le **bandeau doublon** habituel. Vous gardez ou écartez, comme pour un compte rendu CDA.
  - **Le même résultat est reconnu** même s'il est renvoyé dans un autre encodage ou regroupé avec le résultat d'un autre patient. Un résultat dont une seule valeur change n'est **pas** un doublon.
  - **Seulement au rattachement, et seulement dans le dossier du patient que vous choisissez** : rien n'est rapproché à la réception, et le dossier d'un autre patient n'est jamais touché.
  - **Changer le document de patient, ou le détacher**, retire le signal posé dans le dossier quitté. Rien ne disparaît du dossier.
- **v1.114 — Écrire de la part d'un confrère qui vous a délégué sa boîte** (task-399, application mobile et messagerie web) :
  - **Vous choisissez toujours au nom de qui vous écrivez.** Dès qu'un confrère vous a délégué sa boîte, chaque rédaction (nouveau message, réponse, transfert) commence avec le champ « De » vide. Tant que vous n'avez pas choisi entre vous-même et votre confrère, rien ne part et aucun brouillon n'est enregistré. Sans délégation, rien ne change.
  - **Au nom de votre confrère**, le destinataire reçoit un message de votre confrère, « de la part de » vous. La copie est rangée une seule fois dans les Envoyés de **sa** boîte, jamais dans les vôtres.
  - **Ses brouillons restent chez lui.** Un brouillon écrit en son nom est rangé dans les Brouillons de sa boîte, où son propre webmail le voit. Vous pouvez le rouvrir et l'envoyer. En changeant d'avis sur l'émetteur, le brouillon passe d'une boîte à l'autre sans laisser de doublon.
  - **Répondre et Transférer sont de retour** sur les messages de sa boîte. Vous pouvez aussi répondre en votre propre nom : c'est alors votre message, qui suit votre circuit habituel.
  - **Des garde-fous** : en son nom, l'assistant de rédaction (correction, amélioration) n'est pas proposé, et un bandeau rappelle que son opposition MSSanté n'est pas vérifiable. Hors connexion, l'envoi et le brouillon en son nom sont refusés clairement : rien n'est mis en attente. Le serveur refuse tout émetteur qui n'est ni vous ni une délégation en cours.
  - **Rien de sa boîte ne reste chez vous**, pas même quand vous transférez en votre nom une pièce jointe de sa boîte : seul le document transféré est gardé dans votre brouillon, jamais le nom de ses dossiers.
- **v1.113 — Les valeurs d'un résultat HPRIM rejoignent la biologie du patient** (task-390) :
  - **Chaque valeur devient un résultat de biologie** : valeur, unité, normes, et seconde valeur dans une autre unité quand le laboratoire la donne. Le document HPRIM n'est plus seulement un texte.
  - ~~**Les anomalies sont signalées.** Si le laboratoire indique une anomalie (bas, haut, critique), elle est reprise telle quelle. Sinon, une valeur numérique hors de ses normes est signalée.~~ **Remplacé par la v1.116** : seule l'indication du laboratoire fait une anomalie.
  - **Le résultat partiel reste reconnaissable.** Un résultat marqué « partiel » le reste, et le compte rendu complété ne le remplace pas à la réception : le remplacement se fera au rattachement.
  - **Les codes du laboratoire ne sont jamais présentés comme des codes LOINC.** Une glycémie reçue en HPRIM et une glycémie reçue en CDA restent deux séries distinctes.
  - **« Anormaux non lus »** ne compte un résultat HPRIM qu'une fois son document rattaché à un patient.
  - **Boîte d'un confrère** : les résultats d'un HPRIM délégué sont lisibles, anomalies comprises, mais rien n'en est conservé chez vous.
- **v1.112 — Les résultats de laboratoire au format HPRIM deviennent des documents de biologie** (task-389) :
  - **Fini le fichier technique illisible.** Quand un laboratoire envoie encore ses résultats au format historique HPRIM (fichier `.hpm`, joint ou intégré au message), chaque résultat devient un **document de biologie** : date du résultat, laboratoire, nom, prénom et date de naissance du patient, texte du résultat.
  - **Il attend dans la file « à intégrer ».** Le format ne porte pas d'INS : le document n'est jamais rattaché automatiquement à un patient. Le choix du patient se fait à la main, et la suggestion viendra avec task-391.
  - **Avec son PDF.** Le compte rendu PDF joint au même message est associé à chaque document, nommé au patient concerné. Un fichier à plusieurs résultats donne plusieurs documents, chacun avec son propre PDF.
  - **Le CDA reste prioritaire.** Si le message porte aussi un compte rendu de biologie CDA valide, seul celui-ci est retenu. Le HPRIM n'est lu que si le CDA est absent ou illisible.
  - **Le message reste lisible.** Le texte HPRIM n'est jamais affiché comme corps du message. Un fichier `.hpm` illisible laisse un message normal, avec sa pièce jointe.
  - **Boîte d'un confrère.** Un HPRIM reçu dans une boîte déléguée est lisible à l'ouverture du message, mais **rien n'en est conservé** chez vous : aucun document, aucune entrée « à intégrer ».
- **v1.111 — La boîte d'un confrère, rangée à part et sans confusion possible** (task-398, application mobile et messagerie web) :
  - **Une section « Boîtes déléguées »**, toujours sous vos propres dossiers. Chaque boîte porte l'adresse de votre confrère et une couleur à part, et arrive repliée avec le nombre de messages non lus. Une fois dépliée, elle montre Réception, Envoyés, Brouillons, Spam et Corbeille, puis ses dossiers personnels.
  - **Vous savez toujours où vous êtes.** Le titre de la liste indique « adresse — dossier », et un bandeau « Boîte de … (délégation) » surmonte chaque message.
  - **Des gestes de gestion seulement.** Vous pouvez lire, marquer, déplacer dans sa boîte, supprimer, restaurer ou supprimer définitivement depuis sa corbeille, imprimer et exporter. Répondre, transférer, l'assistant IA, les étiquettes, l'accusé de lecture et le dossier patient Weda ne sont pas proposés. Aucune recherche de patient n'est envoyée à votre dossier Weda. Un fichier exporté ne porte jamais l'objet du message dans son nom.
  - **Rien ne s'échappe de sa boîte.** « Déplacer vers… » et le glisser-déposer ne proposent que ses dossiers. La recherche et les notifications de nouveau message ne portent jamais sur elle.
  - **Délégation retirée.** Vous lisez « Cette boîte ne vous est plus déléguée », vous revenez à votre propre réception, et sa boîte quitte la section. Hors connexion, ou à la déconnexion, rien de sa boîte ne reste affiché.
  - **Messagerie web : un panneau des dossiers redimensionnable.** Tirez le séparateur pour l'élargir ou le réduire. La largeur choisie est conservée, et un double-clic rend la largeur d'origine.
- **v1.110 — Boîte déléguée : passer d'une page à l'autre sans attendre** (task-397) :
  - **Revenir sur une page déjà vue l'affiche aussitôt enrichie**, sans nouveau décodage, pendant quelques minutes.
  - **Les lignes se complètent au fil de l'eau**, dix par dix, au lieu d'attendre la page entière.
  - **Chaque utilisateur a son propre cache**, y compris un médecin qui a reçu la même délégation sur deux de ses boîtes.
- **v1.109 — Ouvrir la boîte qu'un confrère vous délègue, sans rien en garder chez vous** (task-397, délégation de BAL Mailiz) :
  - **Lire et trier la boîte déléguée.** Les dossiers, les messages et leurs documents (comptes rendus, biologie) s'affichent comme dans votre boîte, lus en direct chez Mailiz. Les en-têtes se complètent d'eux-mêmes quelques secondes après l'ouverture : patient, type de document, biologie anormale.
  - **Gérer sans abîmer.** Vous pouvez marquer lu, signaler, déplacer dans la boîte déléguée, supprimer : le message part dans la corbeille de votre confrère. Ses dossiers système (Envoyés, Corbeille…) ne peuvent être ni renommés ni supprimés, et rien ne passe d'une boîte à l'autre.
  - **Rien n'est conservé chez vous.** Aucun message, document, patient ni nom de dossier de la boîte déléguée n'est enregistré dans votre espace, ni dans les journaux. Seule reste la trace d'audit réglementaire de vos gestes. Un document ouvert reste disponible quelques minutes pour éviter de le décoder à nouveau.
  - **Ce qui reste propre à votre boîte.** Synthèse IA, étiquettes, accusés de lecture, recherche, rattachement à un patient : refusés sur une boîte déléguée. Hors connexion, la boîte déléguée n'est pas accessible.
  - **Retrait de la délégation.** Quand votre confrère retire la délégation, l'accès s'arrête au plus tard après quelques minutes, avec le message « délégation retirée ».
- **v1.108 — Un geste sur la liste touche exactement les messages que vous voyez** (task-375, messagerie web et application mobile) :
  - **Le bon message, dans son dossier.** En vue Conversation, un fil réunit des messages de plusieurs dossiers : vos réponses viennent d'« Envoyés ». Glisser l'un d'eux sur la Corbeille supprime ce message-là, et plus jamais un message de la boîte de réception qui porterait le même numéro. Il en va de même pour les actions groupées (lu, non lu, signalé, déplacer, supprimer) sur une sélection qui couvre plusieurs dossiers.
  - **Ce qui est coché est ce qui part.** Changer de page, de filtre ou de recherche vide la sélection, et le nombre de messages sélectionnés est affiché. « Tout », puis le filtre « Non lus », puis « Supprimer » ne supprime que les non-lus affichés, jamais les messages lus masqués par le filtre.
  - **Un dossier ouvert est celui que vous voyez.** Passer vite d'un dossier à l'autre ne mélange plus leurs listes. Après un échec de chargement, recliquer sur le dossier le recharge.
  - **Une suppression qui échoue est rendue.** Les messages réapparaissent et un message vous en avertit. Un brouillon glissé sur la Corbeille est supprimé pour de bon.
  - **Le compteur de non-lus baisse d'un seul** quand vous supprimez un message non lu.
- **v1.107 — Un message que vous n'avez pas écrit ne laisse ni brouillon ni question** (task-394, messagerie web et application mobile) :
  - **Fermer un message où rien n'a été écrit dans le corps ne demande rien.** Sur la messagerie web, la croix le ferme directement, sans « abandonner le brouillon ? ». Aucun brouillon n'est créé, même si un destinataire, un objet ou une pièce jointe avaient été saisis.
  - **Un brouillon n'existe que si vous avez écrit dans le corps.** Tout ajout compte, où qu'il soit : au-dessus ou sous votre signature, sous le message cité d'une réponse, au milieu de la citation, une image collée. La signature et la citation proposées à l'ouverture ne comptent pas. Le dossier « Brouillons » ne se remplit plus de messages vides.
  - **Rien de ce que vous écrivez n'est perdu.** Avec du texte, la rédaction est enregistrée comme avant : automatiquement, en la quittant, et la messagerie web demande confirmation avant d'abandonner.
  - **Un brouillon rouvert est enregistré tel que vous le voyez**, même si vous n'en corrigez que l'objet.
- **v1.106 — Le carnet d'adresses se consulte, écrit et se modifie sans erreur** (task-393, messagerie web et application mobile) :
  - **Voir un contact sans quitter le carnet.** Sur la messagerie web, choisir un contact affiche sa fiche à côté de la liste : identité, activité, toutes ses adresses MSSanté (l'adresse par défaut en premier), étiquettes et notes. Sur l'application mobile, la fiche s'ouvre en plein écran, avec un retour au carnet.
  - **Écrire en un geste.** « Écrire un message » ouvre la rédaction avec l'adresse par défaut du contact. S'il a plusieurs adresses et aucune par défaut, vous choisissez d'abord l'adresse. Chaque adresse peut aussi être copiée.
  - **Des marques qui disent ce qu'elles veulent dire.** « Sans adresse MSSanté » signale un contact à qui vous ne pouvez pas écrire, « Annuaire » un confrère importé de l'Annuaire Santé. Deux filtres rapides, avec leur nombre, gardent ces seuls contacts ; « Réinitialiser » rend tout le carnet.
  - **L'adresse par défaut se choisit sur l'adresse elle-même.** Dans la fiche, chaque adresse a sa ligne, avec un bouton « par défaut ». Le choix « Aucune — proposer toutes les adresses » reste possible.
  - **Une adresse mal saisie est signalée sous son champ**, et la fiche n'est pas enregistrée tant qu'elle reste. Seul le format d'une adresse électronique est contrôlé : une adresse valable d'un autre domaine de l'espace de confiance MSSanté (Apicrypt, par exemple) est acceptée.
  - **Rien ne se perd sans votre accord.** Quitter une fiche modifiée sans l'enregistrer demande « Abandonner les modifications ? ». « Continuer la saisie » garde ce que vous avez tapé. Le numéro RPPS d'un confrère importé de l'Annuaire Santé est affiché sans pouvoir être modifié.
  - **Sur la messagerie web, la fiche tient sur un écran de portable** (1366×768), sans défilement.
- **v1.105 — Vous reconnaissez vos correspondants dès la saisie de l'adresse** (task-388, messagerie web et application mobile) :
  - **Une suggestion se lit comme une fiche.** En tapant un nom dans A, Cc ou Cci, chaque proposition montre l'avatar du correspondant, une icône qui indique son type (stéthoscope pour un professionnel de santé, silhouette pour un patient, bâtiment pour un établissement), son nom, sa spécialité dessous quand elle est connue, et son adresse à droite.
  - **La spécialité a sa propre place.** Importer un confrère depuis l'Annuaire Santé enregistre sa profession et sa spécialité dans sa fiche, et n'ajoute plus d'étiquettes. Vos étiquettes restent les vôtres.
  - **Les icônes de la liste des contacts sont corrigées.** Un professionnel porte le stéthoscope et un patient une silhouette, dans la liste comme dans le filtre « Types de contact ».
  - **La spécialité se lit dans la liste des contacts.** Sous le nom de chaque contact s'affiche sa spécialité, à défaut sa profession (messagerie web, application mobile et Blazor).
  - **Profession et spécialité se modifient dans la fiche.** La profession se saisit librement ; la spécialité se choisit dans une liste de suggestions, ou se tape si elle n'y figure pas.
  - **La fiche d'un contact est redessinée** (messagerie web). Elle s'ouvre sous un fil d'Ariane. L'en-tête montre les initiales, le nom, le badge « RPPS Certifié » (seulement pour un confrère importé de l'Annuaire Santé), puis la spécialité, l'établissement et la date de mise à jour. Le contenu tient sur deux colonnes, en quatre cartes : identité et type ; activité (profession, spécialité, RPPS avec contrôle du format, téléphone) ; adresses MSSanté, avec l'adresse par défaut signalée ; étiquettes et notes. Un seul bouton, en haut, enregistre la fiche. Sur un écran de portable, tous les champs sont visibles sans défilement.
- **v1.104 — La fiche d'un patient ne montre que ce qui lui appartient** (task-373, messagerie web et application mobile) :
  - **Un courrier qui concerne deux patients est rangé chez chacun, séparément.** Quand un même message apporte le compte rendu de deux patients, la fiche de chacun ne montre que son propre document, sa biologie et sa synthèse, jamais ceux de l'autre. Un document dont la suppression a été acceptée, ou qui a été remplacé par une version plus récente, n'apparaît plus dans la fiche.
  - **Deux fiches au même matricule ne se mélangent plus.** Chaque fiche affiche ses propres documents et sa propre opposition.
  - **Chaque résultat de biologie garde son unité.** Une même analyse rendue en g/L par un laboratoire et en mmol/L par un autre s'affiche sur deux lignes distinctes, chacune avec son unité ; aucune tendance ne compare les deux.
  - **La biologie et la synthèse couvrent tout le dossier**, pas seulement les derniers messages affichés. La période proposée automatiquement montre toujours le résultat le plus ancien, et elle ne remplace plus la période que vous avez choisie.
  - **L'opposition affichée est celle qui est enregistrée.** Si elle ne peut pas être enregistrée (réseau coupé, par exemple), la case revient à son état précédent et un message vous le dit. Une fois enregistrée, l'état et la date affichés sont ceux du serveur.
  - **Rattacher un document vise toujours le bon document.** Les patients proposés dans la fenêtre de rattachement sont ceux du document ouvert, même si vous en avez changé pendant la recherche.
  - **Sur l'application mobile, la fiche patient affiche désormais ses documents**, sa biologie et sa synthèse : elle restait vide jusque-là.
- **v1.103 — La recherche dans l'Annuaire Santé ne montre plus de message technique, ni de cause fausse** (task-388, les trois applications) :
  - **Une spécialité avec un nom d'établissement trop court demande un lieu.** « Médecine générale » avec « CH », sans code postal ni commune, est refusée tout de suite avec la raison : il faut au moins 3 lettres du nom de l'établissement. Avec 3 lettres, ou avec un lieu, la recherche part.
  - **Sur mobile, une coupure réseau donne un message clair.** En mode avion, ou quand un serveur intermédiaire est en panne, vous lisez « L'annuaire santé est momentanément indisponible. Réessayez dans un instant. » L'adresse technique de la requête, qui contenait les critères saisis, n'est plus jamais affichée.
  - **Sur le poste (Blazor), une session expirée est dite comme telle.** « Votre session a expiré. Reconnectez-vous pour interroger l'annuaire. » remplace « annuaire indisponible ». Appuyer plusieurs fois sur Entrée ne lance qu'une seule recherche.
  - **Une page de maintenance de l'annuaire national** est présentée comme « annuaire indisponible », et non comme une erreur.
- **v1.102 — Ce que vous écrivez n'est jamais perdu, et un message ne part jamais deux fois sans que vous le sachiez** (task-376, messagerie web et application mobile) :
  - **Un envoi peut-être parti le dit.** Quand la connexion à la messagerie se coupe juste après la transmission, vous lisez « Ce message est peut-être parti : vérifiez auprès du destinataire avant de le renvoyer. » Le bouton Envoyer est alors bloqué : un courrier médical n'est plus envoyé deux fois par erreur. Il en va de même pour un envoi resté sans réponse (réseau coupé, délai dépassé), et dans la liste des envois en attente.
  - **Le brouillon n'est jamais perdu.** Fermer la rédaction, ouvrir un autre message ou un autre brouillon enregistre d'abord ce qui est en cours. Si l'enregistrement échoue, la rédaction reste ouverte et vous en êtes averti. Un envoi lancé pendant un enregistrement automatique ne laisse plus de brouillon fantôme derrière lui.
  - **« Annuler et remplacer » ne vise que le message choisi.** Un nouveau message rédigé ensuite part normalement, sans annuler l'envoi précédent.
  - **Les pièces jointes transférées arrivent toutes.** Deux documents portant le même nom (par exemple deux « document.pdf ») sont tous deux transmis au confrère. Envoyer reste indisponible tant qu'une pièce jointe est encore en cours de récupération.
  - **Rien de ce que vous avez tapé n'est ignoré.** Une adresse saisie sans appuyer sur Entrée est prise en compte à l'envoi. Les champs Cc et Cci ne peuvent pas être masqués tant qu'ils contiennent une adresse.
  - **Les refus du serveur sont expliqués.** Une opposition du patient, une taille dépassée ou un message verrouillé s'affichent avec le motif exact, plutôt qu'un échec générique. Appliquer un modèle en réponse conserve le message cité et votre signature.
- **v1.101 — La recherche dans l'Annuaire Santé trouve le confrère, et dit quand elle n'a pas pu aller au bout** (task-386, les trois applications) :
  - **Un confrère cherché par nom et département est trouvé.** Une recherche comme « dup » dans le Cher répondait « aucun praticien » alors que plusieurs existaient : la recherche part désormais du nom, puis vérifie le lieu, et rend ses résultats en quelques secondes (22 praticiens en 5,5 s sur l'annuaire réel).
  - **Une recherche incomplète le dit.** Quand l'annuaire national est saturé ou trop lent, les résultats déjà obtenus s'affichent avec le message « Recherche incomplète », et le médecin est invité à préciser ses critères ou à réessayer. « Aucun praticien trouvé » n'apparaît qu'après une recherche complète.
  - **Un annuaire indisponible n'est plus un résultat vide.** S'il ne répond pas du tout, le médecin lit « L'annuaire santé est momentanément indisponible. Réessayez dans un instant. »
  - **Les recherches trop larges sont refusées tout de suite, avec la raison** : nom de moins de 3 lettres, prénom seul, spécialité sans code postal ni commune, organisation seule de moins de 3 lettres, lieu seul. Aucune requête n'est envoyée.
  - **« Possède une adresse MSSanté » est coché par défaut** : une messagerie MSSanté n'écrit qu'aux confrères joignables. Le médecin peut le décocher.
  - **Respect du quota de l'annuaire national** : toutes les instances partagent un même budget d'appels, et la recherche patiente brièvement plutôt que d'échouer quand l'annuaire demande de ralentir.
- **v1.100 — Chaque correspondant garde toutes ses adresses MSSanté, et vous choisissez celle à utiliser** (task-379, les deux applications) :
  - **Plus aucune adresse perdue.** Un confrère importé de l'annuaire ou complété automatiquement peut avoir plusieurs boîtes MSSanté (cabinet, établissement). Modifier sa fiche, même seulement son téléphone, conserve désormais toutes ses adresses ; la fiche les affiche toutes et permet d'en ajouter ou d'en retirer.
  - **Une adresse par défaut, si vous le souhaitez.** Dans la fiche, vous pouvez marquer une adresse « Par défaut ». En rédigeant un message, taper le nom du confrère ne propose alors que cette adresse ; sans adresse par défaut, une suggestion apparaît pour chacune de ses adresses, et celle que vous choisissez est celle qui part.
  - **L'annuaire complète au lieu de dupliquer.** Importer depuis l'annuaire un praticien déjà présent dans vos contacts ajoute ses nouvelles boîtes à sa fiche existante, sans changer l'adresse par défaut que vous aviez choisie. Les résultats de l'annuaire montrent toutes les boîtes du praticien avant l'import.
  - **La recherche ne se fige plus.** Une coupure réseau pendant la recherche d'un patient ou d'un contact affiche un message, et la recherche reprend dès la frappe suivante.
- **v1.97 — L'accusé de lecture fonctionne enfin de bout en bout** (task-340, les trois
  applications) :
  - **Votre demande d'accusé est comprise.** Un message envoyé avec « Accusé de lecture » coché
    fait désormais proposer l'accusé chez votre confrère, dans les messageries courantes
    (Thunderbird, Outlook). Avant, la demande y passait inaperçue.
  - **L'accusé vous est proposé à l'ouverture d'un message qui le demande** — sur mobile et dans
    Weda, où il ne l'était jamais, comme dans l'application web.
  - **Envoyer, ou ne pas envoyer.** Vous choisissez « Envoyer l'accusé » ou « Ne pas envoyer ».
    Rien ne part sans votre geste, et votre choix est définitif : l'accusé ne vous est plus
    proposé, sur aucun poste.
  - **Un seul accusé, au bon destinataire.** L'accusé part une fois, même si l'expéditeur a un nom
    d'affichage (« Dr X »), et sa messagerie le reconnaît comme un accusé de lecture.
  - **Chaque réponse est tracée.** Le journal d'audit montre l'accusé envoyé ou refusé, avec son vrai
    résultat ; une messagerie indisponible est signalée et tracée comme telle.

- **v1.96 — Une réponse ou un transfert part toujours avec le message d'origine** (task-350, les
  trois applications) :
  - **Plus de transfert incomplet.** Avant, un transfert cliqué trop vite pouvait partir chez le
    confrère sans le compte rendu d'origine, sans aucune erreur visible.
  - **Les boutons attendent le message.** Répondre, Répondre à tous et Transférer restent grisés
    (« Chargement du message… ») tant que le message affiché n'est pas chargé.
  - **Un échec est signalé.** Si le message ne peut pas être chargé, un avis clair s'affiche
    (« Le message d'origine n'a pas pu être chargé : réessayez. ») et aucune rédaction ne s'ouvre.
  - **La réponse proposée par l'assistant IA** cite elle aussi le message d'origine.

- **v1.95 — Lire un message, c'est d'abord lire son contenu** (task-364, weda2) :
  - **Le compte rendu est visible sans faire défiler.** L'en-tête tient sur deux lignes. Les
    actions moins fréquentes (Exporter, Déplacer vers, Supprimer…) sont rangées dans
    « Plus d'actions ».
  - **Les actions passent dans un panneau « Actions & dossier », à droite du contenu** :
    acquittement biologique, doublon potentiel, patient et dossier Weda, pièces jointes, étiquettes.
  - **Le comportement du panneau** :
    - il est déplié à chaque message, et le praticien peut le masquer pour le message en cours ;
    - masqué, il devient un rail d'icônes qui signale ce qui reste à traiter ;
    - sur un écran étroit, ou embarqué dans Weda, il s'ouvre par-dessus le contenu.
  - **Les puces de l'en-tête résument le message** : acquittement à traiter, pièces jointes,
    étiquettes, doublon. Chacune ouvre la section correspondante.
  - **Un seul défilement** pour le contenu, et l'aperçu d'une pièce jointe s'ouvre dans la zone de
    lecture.

- **v1.94 — Un message reçu pendant la synchronisation automatique est traité comme s'il avait été
  ouvert** (task-334) :
  - **La demande d'accusé de lecture n'est plus perdue.** À l'ouverture, l'application propose
    l'accusé de lecture, que le message ait été ouvert à l'écran ou intégré en arrière-plan.
  - **Les messages de vos patients sont rattachés à leur dossier.** Un message reçu par Mon Espace
    Santé est rangé comme courrier du patient et relié à sa fiche, quel que soit le chemin
    d'arrivée.
  - **Un message dont l'ouverture avait échoué est repris.** Si l'affichage d'un message a été
    interrompu (messagerie momentanément indisponible), la synchronisation suivante l'intègre, sans
    que le praticien ait à le rouvrir.
  - **Les nouveaux messages sont signalés.** Un message arrivé pendant une synchronisation déclenche
    la notification de nouveau message, comme au premier plan.
  - **La progression dit vrai.** Quand la messagerie ne répond pas, la synchronisation n'affiche plus
    100 % : elle ne compte que les messages réellement intégrés.

- **v1.91 — Un compte rendu reçu n'est plus perdu sur un incident technique** (task-333) :
  - **Plus de message « vide » pour toujours.** Si le serveur ne parvient pas à lire les documents d'un message (incident de disque, de droits, fichier momentanément indisponible), le message n'est plus enregistré comme analysé sans ses comptes rendus. Il reste à traiter, et ses documents sont intégrés dès que l'incident est levé.
  - **Le praticien est prévenu** : l'application affiche « Le traitement des documents est temporairement indisponible… Réessayez » au lieu de montrer un message amputé de ses documents.
  - **Exporter ou résumer un message ne fausse plus son analyse.** Ces gestes lisent le message sans l'enregistrer : l'intégration des documents et le rattachement au patient restent l'affaire de l'analyse complète.

- **v1.90 — Un message supprimé ailleurs n'apparaît plus vide** (task-353) :
  - **Plus de compte rendu « vide » trompeur.** Ouvrir un message supprimé ou déplacé depuis un autre logiciel affiche « Ce message n'existe plus : il a été supprimé ou déplacé depuis un autre logiciel de messagerie. » Avant, l'application affichait un contenu vide, qu'on pouvait prendre pour un document vide ou perdu.
  - **Il quitte la liste.** Sur le web (Angular et Blazor), au rafraîchissement automatique ; sur mobile, au geste « tirer pour rafraîchir ». Les compteurs du dossier suivent.
  - Ouvert juste avant ce rafraîchissement (une demi-minute au plus), il montre encore son contenu d'origine, puis disparaît. Ce choix évite de ralentir l'ouverture des messages, et le cas est rare.
  - **Un message tout juste arrivé n'est jamais retiré par erreur.**
  - Sur les trois applications : web Angular, web Blazor et mobile.

- **v1.89 — Un dossier supprimé ailleurs ne bloque plus l'écran** (task-352) :
  - **Plus de chargement sans fin.** Quand le praticien ouvre un dossier qui a été supprimé ou renommé depuis un autre logiciel de messagerie (logiciel de cabinet, webmail de l'opérateur), l'application le dit : « Ce dossier n'existe plus : il a été supprimé ou renommé depuis un autre logiciel de messagerie. »
  - **Retour automatique à la boîte de réception**, et le dossier disparu quitte la liste des dossiers. Même chose si le dossier ouvert disparaît pendant la consultation : le message ouvert se referme.
  - **Toute autre panne de chargement d'un dossier** est annoncée par un message simple, jamais par un message technique ni par une attente sans fin.
  - **Un bouton « Actualiser les dossiers »** : un dossier créé, renommé ou supprimé dans un autre logiciel apparaît (ou disparaît) aussitôt dans le menu, sans attendre quelques minutes.
  - Sur les trois applications : web Angular, web Blazor et mobile.

- **v1.88 — Le praticien n'a plus à connaître son serveur de messagerie** (task-348) :
  - **Plus aucun réglage serveur.** L'écran Paramètres n'affiche plus de champs serveur ni de bouton « Détecter » : la messagerie retrouve seule le serveur adapté à l'adresse du praticien.
  - **Un encart en lecture seule** indique le serveur utilisé et s'il vient de la configuration de l'établissement ou de la détection automatique MSSanté. Si aucun serveur n'est connu pour l'adresse, un message le dit clairement.
  - **Sur mobile, un message ne paraît plus vide pendant son chargement** : un indicateur s'affiche jusqu'à l'arrivée du contenu.

- **v1.87 — Ranger ses messages ne détruit plus rien d'autre** (task-339) :
  - **La Corbeille ne détruit plus les messages d'un autre logiciel.** Un message marqué « supprimé » dans un autre client de messagerie (sans être vidé) n'est plus effacé quand le praticien met un autre message à la Corbeille.
  - **Renommer un dossier emporte tout son contenu.** Les sous-dossiers suivent, et les comptes rendus déjà rattachés à un patient restent rattachés : plus de bandeau « doublon », ni de document qu'on ne peut plus ouvrir ou déplacer.
  - **Un dossier supprimé ailleurs disparaît avec ses messages**, et les anciens doublons laissés par les renommages passés se nettoient d'eux-mêmes.
  - **La vue par étiquette n'affiche que les bons messages** de la boîte de réception, jamais un message d'un autre dossier, et l'assistant IA ne reçoit plus que ceux-là.
  - **Déplacer un message met à jour aussitôt** les compteurs et la liste « reçus aujourd'hui ». Le journal d'audit garde le sujet du message déplacé.

- **v1.86 — Corriger un rattachement manuel** (task-331, suite) :
  - **Détacher.** Un document rattaché à la main au mauvais patient se détache depuis le détail du message, après confirmation : il revient dans « à intégrer » et quitte le dossier du patient.
  - **Changer de patient.** « Changer de patient » rouvre la fenêtre de rattachement ; le document passe d'un dossier à l'autre.
  - **Plus d'écrasement silencieux.** Si un autre poste a modifié le rattachement entre-temps, la messagerie le dit (« a changé entre-temps : rechargez le message ») au lieu de remplacer le patient sans prévenir.
  - **Tracé.** Chaque rattachement et chaque détachement manuels sont désormais consignés au journal d'audit, avec le document et le patient concernés. La première version de cette fonctionnalité annonçait un tracé qui n'existait pas.
  - Un document reçu avec une identité INS suit l'identité de référence : il ne se détache pas et ne change pas de patient à la main (règle remplacée en v1.127, task-612).
  - Disponible sur les trois applications (web Weda, Blazor, mobile).

- **v1.85 — Rattacher un document même quand aucun patient ne correspond** (task-331, suite) :
  - **Le praticien n'est plus bloqué.** Quand les traits d'identité d'un compte rendu ne trouvent aucun patient (nom d'usage, faute de frappe, accent), ou que le document n'en porte aucun, il cherche la fiche par son nom dans la fenêtre de rattachement et la choisit.
  - **Un choix manuel se confirme.** Le patient trouvé par la recherche n'a pas été proposé par la comparaison : avant de rattacher, la fenêtre montre son identité sous celle du document, et le praticien confirme.
  - **Chaque document sans patient a son bouton**, y compris celui qui ne porte aucun trait : le bandeau compte désormais exactement les documents signalés « en attente ».
  - Disponible sur les trois applications (web Weda, Blazor, mobile). Aucune création de patient depuis cette fenêtre.

- **v1.84 — Le dossier d'un patient est celui de sa fiche** (task-331) :
  - **Un document rattaché à la main apparaît enfin dans le dossier du patient.** Un compte rendu reçu sans identité INS, puis rattaché par le praticien, quittait la liste « à intégrer » sans entrer dans aucun dossier. Les documents déjà rattachés réapparaissent sans action.
  - **Deux identités qui partagent un matricule ne se mélangent plus.** Pour un même matricule enregistré en identité qualifiée et en identité provisoire, chaque fiche ne montre que ses propres documents, ses propres résultats de biologie et sa propre opposition.
  - **L'opposition du patient est toujours respectée** : si l'une des fiches du destinataire s'oppose aux échanges Mon Espace Santé, l'envoi demande l'acquittement du praticien.
  - Le dossier s'ouvre aussi depuis la recherche de patients et depuis la liste des patients du jour.

- **v1.83 — Un message part complet, quel que soit le chemin** (task-329) : un message rédigé
  plus de 30 secondes est enregistré automatiquement en brouillon, et « Envoyer » partait alors de
  ce brouillon, qui perdait une partie de ce que le praticien avait préparé. C'est corrigé sur la
  messagerie web, la messagerie intégrée au logiciel et l'application mobile.
  - **Les pièces jointes partent** : un compte rendu joint arrive chez le destinataire, même après
    l'enregistrement du brouillon. Rouvrir un brouillon retrouve ses pièces.
  - **Les choix du praticien sont respectés** : accusé de lecture demandé, opposition du patient
    acquittée, fin d'échange avec le patient.
  - **Transfert complet** : un message transféré depuis l'application mobile emporte ses pièces
    d'origine, y compris une archive de documents de santé et ses en-têtes MSSanté. Si une pièce ne
    peut pas être relue, l'envoi est refusé avec un message clair. Rien ne part amputé.
  - **Une trace dans « Envoyés »** pour chaque message parti, y compris depuis un brouillon.
  - **« Annule et remplace » tient sa promesse** : rédigé sans la carte ou enregistré en brouillon,
    le remplacement marque l'original annulé dès qu'il part.
  - **Jamais deux fois** : deux clics sur « Envoyer » pendant un envoi lent n'envoient qu'un message.

- **v1.82 — Ce que le médecin fait hors ligne finit par être appliqué, ou il est averti**
  (task-330) : lu / non lu, signalement, suppression et acquittement d'un résultat de biologie
  faits sans connexion ne se perdent plus au premier incident.
  - **Rejoués jusqu'au succès** : un geste qui échoue (serveur de messagerie momentanément
    indisponible) reste en attente et repart à la synchronisation suivante. Après dix échecs, il
    est conservé et compté comme non appliqué, jamais effacé en silence.
  - **Un arrêt n'est pas un échec** : une synchronisation interrompue rend le geste intact, et un
    traitement coupé en route ne bloque plus rien.
  - **Jamais deux fois le même courrier** : quand un envoi confirmé échoue alors que le message a
    peut-être déjà quitté le serveur, il n'est plus proposé à l'envoi. Il reste dans la liste
    avec l'avertissement « Ce message est peut-être parti : vérifiez auprès du destinataire avant
    de le renvoyer », et le médecin peut seulement le retirer. Quand rien n'est parti, le message
    reste prêt à envoyer, avec sa cause.
  - **Refus immédiat** : un message sans destinataire écrit hors ligne est refusé tout de suite,
    au lieu d'être accepté puis perdu.
  - L'affichage de l'avertissement et du nombre de gestes non appliqués dans les écrans fait
    l'objet d'une prochaine évolution. Le serveur les fournit déjà.

- **v1.81 — La recherche dit la vérité : une panne n'est plus « aucun résultat »** (task-338) :
  quand la recherche ne peut pas aboutir — serveur indisponible, service d'intelligence
  artificielle injoignable —, la messagerie le dit au lieu d'afficher une liste vide, et le
  praticien ne conclut plus à tort qu'un compte rendu n'existe pas. Si un seul des deux moteurs
  de recherche est disponible, les résultats de l'autre s'affichent, et la messagerie sait
  signaler qu'ils sont incomplets. Chaque filtre choisi est réellement appliqué : patient (nom,
  identité, dossier), message répondu ou brouillon, période du document ou du résultat de
  biologie ; désactiver la pastille « pièce jointe » montre les messages qui n'en ont pas, au
  lieu de toute la boîte, et un type de document inconnu est refusé plutôt qu'ignoré. La
  recherche par mot-clé fonctionne aussi depuis une vue par étiquette, comme « Urgent ». Enfin,
  régler une similarité minimale élevée n'efface plus les messages trouvés par leur seul mot-clé.
  L'affichage du mode dégradé dans les écrans suivra.
- **v1.80 — Corriger l'orthographe avant d'envoyer, sans que rien ne change à l'insu du
  praticien** (task-349) : dans la rédaction, l'action « Corriger l'orthographe » propose les
  corrections d'orthographe, de grammaire et d'accords d'un message, sur la messagerie web, la
  messagerie intégrée au logiciel et l'application mobile.
  - **Aperçu avant tout changement** : les mots corrigés sont mis en évidence dans un aperçu
    (« Corrections proposées, 3 anomalies détectées »). Le praticien applique ou ignore : rien
    n'est modifié sans son accord.
  - **Ce qui est corrigé** : la sélection si le praticien en a fait une, sinon son seul texte.
    La signature et le message cité en réponse ou en transfert ne sont jamais envoyés à la
    correction.
  - **Orthographe seulement** : une correction qui reformulerait, ajouterait ou retirerait une
    posologie, une valeur, une unité, un nom ou un identifiant n'est pas proposée. Le praticien
    voit alors « Aucune correction proposée ».
  - **Sans perte** : si le texte change pendant la correction, la proposition n'écrase rien. Une
    sélection sur plusieurs paragraphes est refusée, avec un message clair. Si le service ne
    répond pas, le texte reste intact.
  - **Traçabilité** : chaque demande est tracée (horodatage, boîte, longueur du texte), sans
    jamais son contenu.
  - **Production** : la fonction est **désactivée**. Le texte rédigé est transmis au fournisseur
    d'IA, aujourd'hui hors hébergement HDS. L'activation attend sa qualification (EPIC E017) et
    la mise à jour de l'AIPD.
  - **Nouvelle barre de rédaction** sur la messagerie web, d'après la maquette validée :
    - barre placée sous les destinataires et l'objet ;
    - menus Modèle et Signature ;
    - correction (badge IA, raccourci F7) ;
    - interrupteur d'accusé de lecture ;
    - mode plein écran ;
    - croix « Fermer et abandonner le brouillon ».
- **v1.79 — La recherche ne cache plus aucun message** (task-192) : une
  recherche lancée sur l'ensemble de la messagerie retrouve désormais tous les
  messages pertinents, y compris quand deux messages rangés dans des dossiers
  différents portaient le même numéro interne — l'un des deux disparaissait
  jusqu'ici des résultats sans aucune indication. Les messages retenus en
  priorité sont les plus récents, quel que soit le dossier où ils sont
  classés : un compte rendu récent déplacé dans les archives n'est plus écarté.
  La recherche ne tient plus compte des majuscules : « dupont » trouve
  « DUPONT » et « Dupont », sur le nom du patient comme sur l'objet,
  l'expéditeur ou le destinataire. Les caractères « % » et « _ » saisis sont
  cherchés tels quels. Enfin, quand une recherche très large atteint sa limite
  de résultats, la messagerie le sait et peut en informer le praticien, pour
  qu'il affine sa recherche plutôt que de conclure à l'absence d'un document.
  L'affichage de cette indication dans les écrans suivra.
- **v1.78 — Un patient, un dossier : l'historique complet au même endroit, et
  aucun message de patient perdu** (task-191) : quand plusieurs documents d'un
  même patient arrivent ensemble — un laboratoire ou un hôpital qui envoie une
  série de résultats —, ils rejoignent désormais toujours le même dossier. Le
  praticien ne voit plus l'historique d'un patient réparti sur deux dossiers
  dont il n'en consultait qu'un, et une opposition à l'envoi posée sur le
  dossier est respectée dans tous les cas. Un message envoyé par un patient
  depuis Mon espace santé rejoint le dossier déjà connu pour ce patient au
  lieu d'en ouvrir un second. Un patient qui répond dans une conversation où
  figure un document n'est plus perdu : son message est reçu normalement, et
  le document concerné n'est pas considéré comme retiré. Les dossiers déjà
  dédoublés avant ce correctif sont recensés sans rien modifier. Leur
  réunion, qui touche au dossier médical, suivra une procédure validée par
  le praticien et le délégué à la protection des données.
- **v1.77 — Documents, pièces jointes et « reçus aujourd'hui » : ce que le
  praticien voit est désormais exact** (task-342) : un compte rendu ouvert juste
  avant la fin de son analyse affiche ses documents dès qu'ils sont prêts, au
  lieu de rester incomplet un quart d'heure. Deux pièces jointes portant le
  même nom (deux « resultat.pdf ») sont bien deux fichiers distincts dans
  l'archive téléchargée. Un message reçu entre minuit et deux heures du matin
  figure dans « reçus aujourd'hui », en ligne comme hors ligne. Changer de
  boîte par défaut puis revenir à la précédente fonctionne, et un praticien
  exerçant en plusieurs lieux retrouve toutes ses adresses MSSanté dans
  l'annuaire.
- **v1.73 — Les boutons « pause », « relancer » et « arrêter » de la
  synchronisation fonctionnent, et l'état affiché dit la vérité** (task-188) :
  la messagerie rapatrie les messages de la boîte MSSanté en arrière-plan,
  pendant que le praticien continue de travailler. Trois défauts se combinaient
  pour rendre ce travail incontrôlable. **Mettre en pause ne mettait rien en
  pause** : le praticien cliquait, l'écran acquiesçait, et le rapatriement
  continuait — en ouvrant au passage une **seconde connexion** à la boîte à
  chaque consultation, ce que certains opérateurs MSSanté refusent. **Au bout de
  quinze minutes**, une synchronisation longue sur une boîte déjà à jour était
  déclarée « inactive » alors qu'elle tournait toujours ; le praticien relançait
  logiquement, et cette relance créait une **synchronisation fantôme** que plus
  aucun bouton ne pouvait arrêter, pendant une demi-heure. Enfin, une pause
  demandée **juste après** avoir lancé était purement et simplement ignorée.
  Depuis cette version, l'ordre atteint la synchronisation qui travaille
  réellement, l'état reste vrai tant qu'elle vit, une relance ne peut plus
  abandonner celle qui est en cours, et un ordre reçu trop tôt est mémorisé puis
  appliqué. Effet de bord voulu : consulter ses dossiers pendant une
  synchronisation lui fait céder la place le temps de la lecture, **sans** pour
  autant annuler une pause que le praticien, lui, n'a pas levée.

- **v1.72 — Les comptes-rendus et résultats reçus ne peuvent plus disparaître en
  silence à cause d'un dossier de travail effacé** (task-293) : pour constituer
  les documents de santé joints aux messages MSSanté (biologie, comptes-rendus),
  la messagerie les décompresse dans un dossier de travail du serveur. Lors du
  test de charge du 8 septembre, ce dossier a été supprimé pendant que le
  service tournait ; à partir de cet instant, **plus aucun document n'était
  constitué**, alors que la messagerie répondait au praticien que le traitement
  avait réussi. Un simple nettoyage de fichiers temporaires suffisait à
  provoquer l'incident, jusqu'au redémarrage du service. Désormais le dossier
  est **recréé automatiquement** dès qu'il manque, avec les mêmes protections
  d'accès qu'au démarrage, et lorsque l'extraction échoue malgré tout pour une
  cause technique (disque, droits), le message **n'est pas considéré comme
  traité** : il reste à traiter, et la demande **échoue visiblement** avec un
  message clair et réessayable — au lieu d'un succès muet. Une pièce jointe
  réellement invalide reste distinguée d'une panne du serveur. L'exploitation
  dispose d'un compteur par cause et d'un journal qui dit une fois par minute ce
  qu'il disait neuf cents fois.

- **v1.70 — Un résultat de biologie imprimé devenait illisible, et pouvait se
  lire de travers** (task-190) : quand un praticien imprimait (ou exportait en
  PDF) un message contenant un **tableau de résultats de biologie**, les
  colonnes du tableau étaient collées les unes aux autres. Un hémogramme
  s'imprimait `Hémoglobine7,2g/dL13,0-17,0` : le libellé de l'analyse, sa
  valeur, son unité et son intervalle de référence formaient une seule suite de
  caractères.

  **Pourquoi c'est plus qu'un défaut de confort.** Rien n'indiquait au lecteur
  où finit la valeur et où commence l'intervalle de référence. `7,2g/dL` suivi
  de `13,0-17,0` peut se lire comme une hémoglobine à 7,2 — ou à 7,213. Sur un
  document **imprimé au point de soin et versé au dossier patient**, c'est un
  risque d'interprétation, pas seulement une gêne de lecture. Les intervalles
  de référence et les unités sont précisément ce qui permet de juger si un
  résultat est normal.

  **Ce qui change.** Chaque ligne du tableau s'imprime désormais avec ses
  colonnes séparées par une barre verticale :
  `Hémoglobine | 7,2 | g/dL | 13,0-17,0`. Une tabulation ou des espaces
  n'auraient rien garanti — le PDF utilise une police à largeur variable, où
  ces séparateurs se dessinent de façon imprévisible. La barre verticale reste
  visible en toutes circonstances. Le même choix était déjà en place dans
  l'autre convertisseur de la plateforme, ce qui rend l'impression cohérente
  avec le reste.

  La correction vaut aussi pour les **comptes-rendus structurés (CDA)** reçus
  par messagerie, pas seulement pour le corps des messages : les deux
  empruntent le même chemin de restitution.

  **Limites assumées.** Un tableau dont des cellules sont fusionnées
  (`rowspan`/`colspan`) perd l'alignement de ses colonnes sur les lignes
  suivantes, et une barre verticale déjà présente dans le texte d'une cellule
  reste indistinguable d'une séparation. La mise en page typographique du PDF
  (vraies colonnes alignées, bordures) n'est pas l'objet de cette correction :
  elle relève d'une refonte de la présentation, non traitée ici.

  **Ce qui n'était plus à corriger.** Cette évolution devait aussi rétablir
  l'impression, réputée tomber en erreur. Vérification faite, ce défaut
  **n'existait plus depuis juin 2026** : il avait été corrigé sans que la fiche
  soit mise à jour. L'impression fonctionnait ; seule la qualité de restitution
  restait en jeu.

- **v1.69 — La messagerie déclarait « identité vérifiée » sur des identités qui
  ne l'étaient pas, et coupait en deux l'histoire de certains patients**
  (task-183) : chaque patient porte un numéro national de santé (INS). Ce numéro
  est délivré par une **autorité**, et l'autorité change tout : le numéro
  définitif d'une identité vérifiée, le numéro **provisoire** d'une identité
  encore en cours de vérification (patient né à l'étranger, par exemple), ou
  encore un numéro de **jeu d'essai** n'ont pas la même valeur — et peuvent se
  ressembler au point d'être identiques.

  **Ce qui n'allait pas, à l'envoi.** En joignant un document de santé à un
  message, la messagerie annonce au logiciel du confrère destinataire si
  l'identité du patient est **vérifiée** — ce qui autorise ce logiciel à classer
  le document automatiquement dans le bon dossier. Cette annonce était émise dès
  qu'un numéro **et** une autorité étaient présents, **sans jamais regarder de
  quelle autorité il s'agissait**. Une identité provisoire, et même un numéro de
  jeu d'essai, étaient donc annoncés comme vérifiés. Le confrère pouvait classer,
  au titre d'une identité certaine, un document qui n'en portait pas.

  **Ce qui n'allait pas, à la réception.** L'autorité n'était **pas conservée** :
  seul le numéro était enregistré. Deux conséquences opposées, aussi graves l'une
  que l'autre. Un même patient dont un document arrive sous son numéro provisoire
  et un autre sous son numéro définitif se retrouvait avec **deux dossiers** — son
  histoire médicale coupée en deux, sans que rien ne le signale. À l'inverse, un
  numéro de jeu d'essai qui coïncide avec un vrai numéro faisait **fusionner deux
  personnes** dans un seul dossier.

  **Ce qui change.** L'annonce « identité vérifiée » n'est plus faite que pour le
  numéro délivré par l'autorité de référence, et seulement si les traits
  d'identité exigés (nom de naissance, premier prénom, date de naissance, sexe)
  sont tous présents. Un refus d'annonce est tracé pour être vérifiable, **sans
  jamais recopier le numéro du patient** dans le journal. À la réception,
  l'autorité est désormais **conservée** et fait partie de l'identité : un numéro
  n'est plus jamais interprété hors de l'autorité qui l'a délivré.

  **Pour les dossiers déjà constitués.** L'autorité n'a jamais été enregistrée et
  **ne peut pas être devinée** — lui attribuer d'office l'autorité de référence
  aurait été affirmer quelque chose de faux sur des données de santé. Les dossiers
  existants sont donc marqués « autorité inconnue » et **adoptent** celle du
  premier document qui la porte, ce qui évite d'ouvrir un second dossier à chaque
  patient déjà suivi. Les dossiers **déjà** coupés en deux, eux, ne sont pas
  réunis par ce correctif : les réunir est un acte d'identito-vigilance qui
  demande un protocole et une décision humaine, en cours d'arbitrage.

  **Reste à arbitrer** (décisions produit, hors de ce correctif) : ce que doit
  devenir un document porteur d'une identité **provisoire** — rattachement avec
  mention du statut, ou reprise manuelle comme pour un document sans identité ; et
  ce que doit devenir un document porteur d'un numéro de **jeu d'essai** en
  production — rejet, mise en quarantaine, ou ingestion signalée. D'ici là, ces
  documents ne sont plus confondus avec des identités vérifiées, ce qui était le
  risque principal.

  **À traiter côté conformité.** Un logiciel destinataire a pu classer
  automatiquement, au titre d'une identité vérifiée, des documents qui ne
  l'étaient pas. Le volume concerné **n'est pas reconstituable** — ni l'autorité
  ni l'annonce n'étaient journalisées. La portée et l'éventuelle information des
  destinataires restent à qualifier avec le DPO, ainsi que la mise à jour de
  l'analyse d'impact.

- **v1.68 — Un compte rendu pouvait disparaître du dossier d'un patient, pris
  pour le doublon du document d'un autre** (task-193) : quand un laboratoire ou
  un confrère envoie un document de santé, la messagerie vérifie s'il ne l'a pas
  déjà reçu, pour ne pas afficher deux fois la même chose. Les doublons sont
  alors masqués du dossier patient.

  **Ce qui n'allait pas.** Cette vérification comparait les documents par leur
  numéro d'identification — **sans jamais regarder de quel patient il
  s'agissait**. Et quand un émetteur ne respecte pas la norme et n'envoie
  *aucun* numéro, la messagerie lui en fabriquait un, identique pour tous ces
  documents-là.

  Les deux défauts se combinaient. Le deuxième document sans numéro reçu était
  déclaré doublon du premier — un document appartenant à **un autre patient** —
  et, à ce titre, **retiré du dossier de son propre patient et du tableau de
  bord**.

  **Ce que le praticien voyait.** Rien, dans le dossier. Le document
  n'apparaissait que dans la boîte de réception, accompagné d'un signal de
  doublon renvoyant au dossier de quelqu'un d'autre. Il fallait le repérer et
  écarter ce signal à la main pour que le document réintègre le dossier. Sur un
  compte rendu ou un résultat de biologie, c'est un retard de prise en charge que
  rien ne signale.

  **Ce qui change.** Deux documents ne peuvent plus être déclarés identiques
  s'ils ne concernent pas **le même patient** — quelle que soit la façon dont
  leurs numéros se ressemblent. Un document sans numéro exploitable n'est plus
  rapproché de rien : il entre dans le dossier de son patient, tout simplement.
  Et un document dont le patient n'est pas identifié n'est jamais masqué — le
  principe retenu est qu'**un doublon affiché est un désagrément, un document
  masqué est un risque**.

  La détection des vrais doublons, elle, ne change pas : renvoyer deux fois le
  même document au même patient reste signalé, et le suivi des versions
  successives d'un même compte rendu continue de fonctionner à l'identique.

  **Pour les documents déjà reçus.** Le correctif empêche que cela se reproduise,
  mais il ne touche pas aux documents déjà enregistrés. Une requête d'inventaire
  est livrée avec ce correctif pour recenser, base par base, les documents qui
  ont pu être masqués à tort — leur rétablissement demande une décision humaine
  et fera l'objet d'un travail distinct. **L'analyse d'impact est à mettre à jour
  avec le DPO** : des documents cliniques ont pu manquer à des dossiers.

  **Une trace technique est désormais écrite** à chaque réception d'un document
  sans numéro d'identification — sans aucun contenu ni donnée patient. Elle sert
  à repérer les émetteurs qui n'appliquent pas la norme, ce que rien ne remontait
  jusqu'ici : ce défaut avait été trouvé en relisant le code, pas par une alerte.

- **v1.66 — Le journal des accès ne disait pas tout, et pouvait s'effacer tout
  seul** (task-186) : la messagerie tient un journal de ce que chaque praticien
  fait des documents de santé qu'il reçoit — qui a lu quoi, qui a exporté,
  imprimé, envoyé. C'est ce journal qui permet de reconstituer les accès en cas
  de réclamation d'un patient, de contrôle, ou de litige.

  **Ce qu'il ne disait pas.** Exporter un compte rendu en PDF, l'imprimer ou
  l'envoyer laissait une trace. **Télécharger la pièce jointe du même message
  n'en laissait aucune** — ni le téléchargement d'un document, ni celui de
  toutes les pièces d'un message d'un seul geste. Or c'est exactement la même
  chose : un document de santé sort de la plateforme. Le journal affirmait
  couvrir ces sorties ; il en couvrait la moitié.

  **Ce n'est pas une question de droits d'accès.** Personne ne pouvait consulter
  la boîte d'un confrère — cela n'a jamais été possible et ne l'est toujours
  pas. Ce qui manquait, c'est la capacité à dire *après coup* ce qui est sorti,
  et par qui. C'est précisément ce qu'aucun contrôle d'accès ne peut faire :
  distinguer un usage normal d'un usage anormal par une personne qui a le droit
  d'être là.

  **Un second défaut, plus grave.** Le journal gardait en mémoire une file
  d'attente d'écriture. Quand elle était pleine — une base lente, ou une grosse
  synchronisation de boîte — les traces **les plus anciennes étaient effacées
  pour faire de la place aux nouvelles**, sans le moindre signal. Autrement dit,
  produire beaucoup d'activité suffisait à faire disparaître l'historique, et
  rien ne l'indiquait. Un journal qui peut se vider en silence ne prouve plus
  rien, y compris pour les traces qu'il a correctement conservées.

  **Un troisième, découvert en instruisant le sujet.** Aucune durée de
  conservation n'était fixée : le journal grandissait indéfiniment. Une durée non
  fixée est un manquement en soi.

  **Un quatrième.** Quand le journal rencontrait une action qu'il ne
  reconnaissait pas, il l'affichait comme « Connexion IMAP ». Pas une case vide :
  **une étiquette fausse**, sans avertissement. C'est pire qu'une trace
  manquante — cela fausse la lecture au lieu de la trouer.

  **Ce qui change.** Les deux formes de téléchargement laissent désormais une
  trace, au même titre que l'export. Une trace acceptée n'est **plus jamais**
  effacée par une plus récente ; en cas d'affluence, elle est mise de côté puis
  reprise, et une trace ne peut être perdue qu'en dernier recours — auquel cas
  c'est signalé et compté, jamais silencieux. Le journal a une **durée de
  conservation**, distincte selon la nature de la trace : dix ans par défaut pour
  les accès aux documents de santé (alignée sur la conservation du dossier
  médical, réglable jusqu'à vingt ans), un an pour les évènements purement
  techniques. Cette durée est **paramétrable** — c'est le responsable de
  traitement qui la fixe, pas l'éditeur — et peut être suspendue en cas de
  contentieux. Le nettoyage se journalise lui-même : on sait ce qui a été
  supprimé, et jusqu'à quand. Enfin, une action non reconnue s'affiche comme
  telle, avec son nom réel, au lieu d'emprunter celui d'une autre.

  **Sur les deux écrans de consultation du journal**, douze actions
  s'affichaient jusqu'ici sous leur nom technique en anglais — « MailExportPdf »
  au lieu de « Export PDF » — et les deux écrans ne nommaient pas les mêmes
  actions de la même façon. Ils sont désormais alignés, en français, sur la
  totalité des actions.

  **À noter pour la conformité** : les périodes antérieures ne sont **pas
  reconstituables** sur les deux routes de téléchargement, et le journal a pu
  perdre des traces sous charge sans que rien ne l'indique. L'analyse d'impact
  est à mettre à jour avec le DPO, ainsi que la durée de conservation retenue
  dans le registre des traitements.

- **v1.62 — ⚠️ ENTRÉE CADUQUE — Des messages reçus pouvaient ne jamais arriver
  dans la boîte, sans aucune alerte** (task-187) :

  > **Ce correctif n'a jamais été livré.** La task-187 a été abandonnée et sa
  > demande d'intégration fermée sans être retenue ; le défaut décrit ci-dessous
  > **est toujours présent**. Le diagnostic reste valable et est conservé à ce
  > titre, mais rien de ce qui suit n'est en production. Entrée à retirer ou à
  > requalifier en anomalie ouverte — arbitrage humain.
 quand la messagerie récupère un lot de messages
  auprès du serveur MSSanté, elle ouvre une connexion et la garde le temps du
  travail. Un ménage automatique fermait les connexions restées **inactives**
  plus de cinq minutes — mais il ne savait pas distinguer « inactive » de
  « occupée depuis longtemps ».

  **Ce que le praticien constatait.** Sur une boîte volumineuse, ou avec un
  serveur MSSanté lent, la récupération d'un lot pouvait dépasser ces cinq
  minutes. Le ménage fermait alors la connexion **en pleine lecture**. Le lot en
  cours était perdu — **en silence** : aucune erreur à l'écran, aucune alerte.
  Les messages concernés ne réapparaissaient qu'à une synchronisation ultérieure,
  et rien n'indiquait qu'ils avaient manqué entre-temps. Sur des comptes rendus
  ou des résultats de biologie, c'est un retard de prise en charge que personne
  ne voit venir.

  **Un second effet, plus rare et plus déroutant.** La même situation pouvait
  amener **deux actions à piloter la même connexion en même temps**. La
  messagerie affichait alors une erreur technique inattendue, ou se figeait, sur
  un geste aussi banal que changer de dossier depuis un second onglet.

  **Et un troisième, invisible mais large.** Si un serveur MSSanté cessait de
  répondre, le ménage restait bloqué à l'attendre — et **les connexions de tous
  les autres praticiens n'étaient plus recyclées** pendant ce temps. Le problème
  d'un opérateur devenait le problème de tout le monde.

  **Ce qui change.** Une connexion en cours d'utilisation n'est **plus jamais**
  fermée par le ménage, quelle que soit la durée du travail. Les fermetures
  attendent la fin de ce qui est en cours avant de couper, chacune dans un délai
  borné et indépendamment des autres : un serveur muet ne pénalise plus que sa
  propre boîte. Enfin, se déconnecter au milieu d'une synchronisation ne lui fait
  plus perdre ce qu'elle avait déjà récupéré — elle termine d'enregistrer avant
  que la session ne soit libérée.

  **Ce qui reste à vérifier à la main.** Les conditions qui déclenchaient ce
  défaut — une boîte lente, un serveur qui ne répond plus, deux onglets ouverts
  en même temps — ne se reproduisent pas dans des tests automatiques. Elles
  demandent un essai sur un environnement réel avant mise en production.

- **v1.61 — Une conversation s'affiche enfin de la même façon partout**
  (task-268) : la messagerie regroupe les messages d'un même échange en
  « conversations ». Elle le faisait de **deux façons différentes** selon la
  manière dont la page était servie — et le praticien ne pouvait pas savoir
  laquelle il regardait.

  **Ce qu'il voyait.** Un même échange pouvait afficher, comme ligne de
  conversation, soit le **dernier** message reçu, soit le **premier** de
  l'échange — donc un objet et une date différents pour la même conversation.

  **Le cas le plus gênant : les conversations que le praticien a lui-même
  ouvertes.** Quand il écrit le premier message et que le correspondant répond,
  le premier message vit dans « Messages envoyés ». L'un des deux modes de
  lecture ne le comptait pas : l'échange n'était **pas** présenté comme une
  conversation, la réponse s'affichait seule, et le lien avec ce qui avait été
  demandé était perdu.

  **Et une incohérence visible à l'œil nu** : un échange annoncé « 2 messages »
  pouvait n'en afficher **qu'un** quand on le dépliait, parce que le comptage et
  le contenu ne répondaient pas à la même question.

  **Ce qui change.** Une règle unique, désormais la même partout : une
  conversation regroupe tous les messages de l'échange, **dans tous les dossiers
  — messages envoyés compris** ; la ligne affichée est le message **le plus
  récent** ; et la déplier montre l'échange **entier**. Le compteur et le contenu
  disent la même chose.

  **Ce qui a permis de le voir, et qui reste.** Un contrôle automatique compare
  désormais les **deux** modes de lecture sur les mêmes données et refuse qu'ils
  divergent. C'est le livrable qui compte le plus : la divergence corrigée ici
  s'était installée précisément parce que rien ne la surveillait — l'un des deux
  comportements n'était couvert par **aucun** contrôle.

- **v1.60 — Le résumé d'un message ne peut plus échouer à cause de ce que le
  message contient** (task-265) : le 17 août, un praticien a demandé le résumé
  d'un message reçu et a obtenu **une erreur technique** à la place. La cause
  tenait au contenu du message lui-même : le logiciel qui l'avait émis y avait
  laissé un **champ de fusion non remplacé** — le genre de `{{Nom du médecin}}`
  qu'un modèle de courrier oublie parfois de substituer. Notre assistant
  d'analyse lisait cette marque comme **une instruction à exécuter**, pas comme
  du texte à lire, et s'arrêtait net.

  **Deux conséquences, dont une invisible.** Côté résumé, le praticien voyait
  l'erreur. Côté classement, le **même** message échouait au calcul de sa
  priorité et repartait **sans étiquette**, sans que rien ne le signale : un
  compte rendu potentiellement urgent pouvait ainsi perdre sa marque d'urgence en
  silence.

  **Ce qui change.** Le corps d'un message est désormais traité pour ce qu'il
  est — **une donnée à analyser, jamais des instructions à exécuter**. Quel que
  soit son contenu, un message reçu ne peut plus faire échouer son propre résumé
  ni son propre classement. Le texte parvient à l'analyse **exactement tel qu'il
  a été écrit** : c'est important en clinique, car une valeur comme « K+ &lt; 4 »
  doit être lue avec son comparateur, pas transformée en chemin.

  **Au-delà de l'incident.** Le défaut ouvrait la porte à un usage détourné :
  un expéditeur pouvait, par le simple contenu d'un mail, atteindre le moteur
  interne de l'assistant. Sans effet aujourd'hui, cela devenait exploitable dès
  que l'assistant gagnerait de nouvelles capacités. La porte est fermée, et un
  contrôle automatique interdit désormais qu'elle se rouvre.

  **Enfin, un échec de classement se voit.** Il est maintenant compté et
  journalisé — sans jamais recopier le contenu du message — pour qu'un message
  laissé sans étiquette soit constatable, et non découvert par hasard.

- **v1.59 — Les contrôles automatiques de la messagerie cessent de dépendre d'une
  boîte mail personnelle** (task-197) : aucune fonctionnalité nouvelle pour le
  praticien — cette version répare l'outil qui **protège** toutes les autres.
  Quatre-vingt-sept contrôles automatiques s'exécutaient jusqu'ici contre une
  **vraie boîte de messagerie personnelle**, si bien que leur verdict dépendait de
  ce qui s'y trouvait ce jour-là, et que chaque message présent dans ce compte
  traversait la chaîne de validation d'un service hébergeant des données de santé.
  Ils s'exécutent désormais contre des serveurs de test **jetables, montés et
  détruits à chaque exécution**, sur une boîte au contenu connu d'avance : plus
  aucune donnée personnelle réelle n'entre dans la validation, et le résultat ne
  dépend plus de personne. **Le gain principal est ailleurs** : la moitié de ces
  contrôles ne vérifiait rien. Ils se déclaraient satisfaits sur une boîte vide,
  affichaient « succès » à partir de données inventées quand le compte rendu
  attendu manquait, et deux d'entre eux, nommés « supprimer un message »,
  n'essayaient jamais de supprimer quoi que ce soit. Ils vérifient maintenant ce
  que leur nom annonce. **Ce qui compte cliniquement** : la chaîne qui transforme
  un compte rendu reçu en document médical, résultats de biologie et dossier
  patient est désormais éprouvée **de bout en bout sur de vrais comptes rendus**,
  y compris le cas d'une pièce jointe illisible — où il est vérifié que le message
  reste conservé, et qu'aucun patient n'est inventé. C'est le contrôle qui manquait
  pour que le décodage des comptes rendus ne puisse plus s'arrêter sans que
  personne ne le voie.

- **v1.57 — Le contenu clinique d'un message ne peut plus disparaître en silence**
  (task-227) : aucune fonctionnalité nouvelle pour le praticien, et c'est
  volontaire — cette version **protège** ce qui existe. Quand un compte rendu
  arrive, la messagerie l'analyse pour en extraire les documents médicaux, les
  résultats de biologie et le rattachement au patient. Le signal qui dit
  « ce message a été analysé » gouvernait ce déclenchement **sans qu'aucun contrôle
  automatique ne le vérifie** : une modification anodine ailleurs dans le logiciel
  pouvait donc arrêter l'analyse d'un message, et le praticien aurait vu arriver un
  compte rendu **dont le contenu médical ne serait jamais apparu** — sans message
  d'erreur, sans avertissement, sans trace. Le poste aurait même annoncé
  « analyse terminée », donc cessé d'attendre.
  Ce n'est pas une crainte théorique : le défaut a été réellement écrit, il a
  franchi toutes les étapes de validation automatique, et seule une relecture
  humaine l'a arrêté avant sa mise en service. Treize contrôles automatiques
  gardent désormais cette chaîne — dont un qui **vérifie de bout en bout** qu'un
  message analysé porte bien son document médical, et un autre qui **refuse toute
  nouvelle façon d'écrire ce signal** tant qu'elle n'a pas été explicitement
  déclarée. Aucun comportement du logiciel n'a été modifié.

- **v1.55 — « Patients du jour » désigne le bon jour, à toute heure** (task-212) : la liste des patients ayant reçu un document médical « aujourd'hui » se trompait de jour **entre minuit et deux heures du matin** en heure d'été. Un document reçu à 00 h 30 n'y figurait pas, et réapparaissait le lendemain — un jour trop tard. Deux causes, corrigées ensemble : la liste définissait « aujourd'hui » dans une échelle de temps différente de celle où les dates sont enregistrées, et **les documents issus des deux canaux d'arrivée n'étaient pas horodatés dans la même échelle** — de sorte que les vrais documents médicaux (canal CDA) et les courriers n'étaient pas comparables entre eux. « Aujourd'hui » désigne désormais **la journée du praticien**, explicitement calée sur le fuseau français plutôt que sur celui du serveur — un serveur hébergé en temps universel aurait sinon reproduit le décalage sans que rien ne le signale. Les jours de changement d'heure, qui durent 23 ou 25 heures, sont traités correctement. Le plafond de 500 patients affichés est inchangé.
- **v1.51 — Déplacement de courrier plus fluide** (task-094) : lorsqu'un praticien glisse un ou plusieurs courriers vers un dossier, le courrier déplacé **apparaît dans le dossier de destination en quelques secondes**, sans attendre le rafraîchissement périodique. Le dossier d'arrivée est rafraîchi automatiquement juste après le dépôt, et ses compteurs (total / non lus) restent cohérents. Le geste reste **instantané à l'écran** : le courrier quitte aussitôt la liste de départ, et en cas d'échec côté serveur il y revient avec un message d'erreur discret. Le comportement de suppression réversible (Corbeille · Annuler) est inchangé.
- **v1.50 — Glisser-déposer des courriers (Angular)** (task-093) : le praticien peut désormais **faire glisser** un courrier — ou plusieurs courriers sélectionnés — de la liste vers un dossier du volet de gauche pour le **déplacer**, ou vers la **Corbeille** pour le **supprimer**. Les déplacements impossibles sont refusés visuellement : on ne peut pas déposer un courrier dans « Envoyés » ni dans « Brouillons ». Un message envoyé ne peut aller qu'à la Corbeille. Depuis la Corbeille, glisser un courrier vers un autre dossier le **restaure**. Après une suppression, un message « Email supprimé · Annuler » s'affiche quelques secondes : tant qu'il est visible, un clic sur « Annuler » remet le courrier à sa place sans qu'aucune suppression ne soit réellement effectuée. La mise à la Corbeille retire temporairement le rattachement du courrier au dossier patient ; la restauration le rétablit.
- **v1.44 — Affichage du quota de la boîte MSSanté** (task-087) : le praticien voit en pied du volet des dossiers une jauge d'occupation de sa boîte (`Utilisé X Go / Y Go · Z %`). La barre passe en **ambre dès 80 %** de remplissage et en **rouge dès 90 %**, pour anticiper une boîte pleine qui bloquerait la réception de nouveaux courriers de santé. Si l'opérateur MSSanté n'annonce pas de quota, le pied de volet indique simplement « Quota non disponible », sans erreur bloquante. La valeur est rafraîchie au chargement de la messagerie.
- **v1.43 — Import/export du carnet d'adresses (vCard)** (task-086) : le praticien peut désormais **exporter** l'intégralité de son carnet d'adresses dans un fichier standard `.vcf` (pour le sauvegarder ou le transférer vers un autre logiciel) et **importer** un fichier `.vcf` reçu d'un confrère ou exporté d'une autre messagerie. À l'import, un compte-rendu indique le nombre de correspondants créés, mis à jour et ignorés. Le système évite tout doublon : un correspondant dont le RPPS ou l'adresse MSSanté existe déjà est mis à jour, jamais recréé. Un fichier illisible est signalé par un message clair.
- **v1.42 — Correcteur orthographique français** (task-085) : le compositeur active la vérification orthographique du navigateur en français. Les mots mal orthographiés sont soulignés et le praticien accède aux suggestions par un clic droit. La correction reste **entièrement locale au poste** : aucun contenu du courrier n'est envoyé à un service externe, garantissant la confidentialité des données de santé.
- **v1.41 — Rappel de pièce jointe oubliée** (task-084) : si le praticien rédige un courrier qui évoque une pièce jointe (« ci-joint », « pièce jointe », « PJ », « en annexe », « veuillez trouver »…) mais oublie d'attacher un fichier, un message lui demande de confirmer avant l'envoi (« Envoyer quand même ? »). Il peut confirmer ou revenir au courrier pour ajouter le document. La détection ignore les majuscules et les accents ; aucun avertissement si un fichier est déjà joint.
- **v1.40 — Téléchargement groupé des pièces jointes** (task-083) : lorsqu'un courrier comporte au moins deux pièces jointes, le praticien dispose d'un bouton « Tout télécharger (ZIP) » qui récupère l'ensemble des documents (compte-rendu de biologie, imagerie, lettre de liaison…) dans une seule archive, au lieu de les enregistrer un par un. Les fichiers conservent leur nom d'origine, les doublons éventuels étant automatiquement numérotés. Geste unique pour archiver tout un courrier dans le dossier patient.
- **v1.30 — Opt-in MSSanté simplifié** (task-054) : l'écran de première configuration de la messagerie ne demande plus que **l'adresse MSSanté**. Le numéro RPPS / ADELI n'est plus saisi : le serveur le récupère automatiquement depuis la session Pro Santé Connect du praticien. Une formalité de saisie en moins, aucun changement sur la suite du parcours.
- **v1.24 — Recherche Angular alignée sur Blazor** (task-029) : la barre de recherche Angular passe d'un simple input texte à un dropdown riche avec 3 chips de statut (Non lus / Importants / Pièces jointes), 6 chips médicaux (Tous, Biologie, Consultation, Imagerie, Prescription, Hospitalisation — élagage volontaire 14 → 6), 4 chips de plage (Aujourd'hui / 7 j / 30 j / 3 mois) et un panel de recherche avancée (De / À-CC / Objet / Type de document — 14 types). Aucun changement backend ; la pertinence des résultats sera traitée dans une US dédiée.
- **v1.23 — Vue conversation Angular (parité Blazor)** (task-027) : quand le médecin active « Mode conversation » dans ses paramètres MSS, la liste se replie sur les feuilles de fil et chaque ligne agrégeante affiche un compteur « N messages » + un bouton chevron pour déplier ses enfants en place.
- **v1.22 — Bloquer la réponse du patient** (task-026) : case à cocher dans le compose, visible uniquement quand au moins un destinataire Mon Espace Santé est présent. Permet de signifier la fin d'un échange.
- **v1.21 — Annule et remplace** (task-006) : republier une version corrigée d'un document médical déjà envoyé. Le message original apparaît marqué « annulé » dans les envoyés.
- **v1.13 — Détection des doublons** (task-013, durcie par task-034) : badge « DOUBLON » sur les documents médicaux reçus en double. Le praticien confirme ou rejette la détection. La détection a été refondue en algorithme normatif INT.18 (id + setId + versionNumber CDA) au cours de la version 1.x.
- **Suppression et navigation entre versions** (task-015a + task-015b + task-015c, complétées par task-036) : bannière « Demande de suppression reçue » avec verdict Accepter / Refuser + traçabilité audit ; badge « REMPLACÉ » cliquable + lien « Version précédente » pour naviguer entre versions de CDA.
- **Widget Patient sur le dashboard** (task-035) : nouveau widget vertical qui propose les 5 derniers patients ayant ≥ 1 mail non lu, classés par date du mail non-lu le plus récent. Chips catégories CDA, badge sévérité biologie, pastille intégration, menu contextuel à 3 actions (Voir dossier patient / Filtrer mails / Voir l'email). Bouton « Voir plus » étend la liste 5 → 20.
- **Acquittement biologie anormale (médico-légal)** (task-028) : nouveau workflow append-only de 5 actions (*Acquitté*, *Patient appelé*, *Patient convoqué*, *Confrère consulté*, *Résolu*) tracées en audit médico-légal sur chaque CDA portant au moins une valeur biologique anormale (codes HL7). Réservé au rôle Médecin.
- **v1.12 — Rattachement patient simplifié** (task-012) : retrait du bouton « Créer un nouveau patient » de la dialog (action gérée ailleurs).
- **v1.11 — Rattachement manuel par comparaison visuelle** (task-012) : quand l'INS du CDA n'est pas qualifiée, le praticien choisit un patient parmi les candidats proposés avec score de similarité.
- **v1.10 — Indicateur d'intégration** (task-011) : pastille verte (✓ tous intégrés) ou orange (⏳ N en attente) sur les mails comportant des documents médicaux.
- **v1.7 — Impression et export** (task-017) : email imprimable en PDF ou téléchargeable en EML, avec traçabilité.
- **v1.5 — Libellé expéditeur** (task-009) normalisé selon le format réglementaire ECO.2.2.7.

### Conformité réglementaire MSSanté

- **v1.8 — En-têtes SMTP MSSanté** (`X-MSS-CODECDA`, `X-MSS-INS`, `X-MSS-NIL`, `X-MSS-MES`) émis automatiquement à l'envoi selon le Référentiel socle MSSanté #2 (task-001).
- **Onboarding MSSanté** (task-037, durci par task-038) : parcours d'opt-in explicite quand le compte Keycloak n'a pas encore d'adresse MSSanté mappée — écran « Messagerie non configurée » + formulaire setup avec sonde IMAP MSSanté + persistance du profil + écran de reconnexion. La sonde TLS valide la chaîne IGC-Santé conformément au socle.

### Sécurité — défense en profondeur

- **v1.135 — Correction coupée, aucun texte dicté ne part à l'IA** (task-651) : quand l'établissement coupait la correction de texte, un message dicté partait quand même chez le fournisseur d'IA pour être corrigé.
  - **La coupure vaut partout.** La correction du message rédigé et celle du texte dicté s'arrêtent ensemble.
  - **La dictée n'est pas perdue.** Le texte s'insère tel que le praticien l'a dicté, sans correction. À lui de le relire.
  - **L'administrateur sait ce qu'il coupe.** La description de l'interrupteur « traitement par l'IA » nomme ce qui continue : la conversation avec l'IA, l'aide à la rédaction et la recherche sémantique.
  Le journal d’audit conserve la trace de votre action.

- **v1.99 — Le contenu affiché est toujours celui du mail sélectionné** (task-371) : quand le
  médecin passe vite d'un mail à l'autre, ou qu'un chargement échoue, la messagerie n'affiche plus
  jamais le corps, les documents médicaux, les résultats de biologie, le panneau d'acquittement ou la
  section Patient d'un autre mail sous l'en-tête du mail ouvert. Un résultat critique ne peut donc plus
  être acquitté, ni un document importé, pour le mauvais patient. Même garantie pour la synthèse IA,
  la fenêtre d'un document du dossier patient, l'aperçu d'une pièce jointe et la vue de nettoyage des
  doublons. Deux mails de même numéro dans deux dossiers ne sont plus confondus. Corrigé sur weda2 et
  sur le mobile ; un message en texte brut s'affiche désormais aussi sur weda2.

- **v1.98 — Un document ou une pièce reçus ne peuvent plus agir dans la messagerie du médecin**
  (task-368) : un compte rendu, un corps de message, une pièce jointe ou une synthèse produite par
  l'assistant viennent d'un expéditeur externe. Ils s'affichent désormais dans un espace cloisonné,
  d'où ils ne peuvent ni lancer de programme, ni lire la session du médecin, ni envoyer de message
  en son nom. Une pièce jointe que l'application ne sait pas afficher sans risque se télécharge.
  Les images distantes restent bloquées jusqu'au clic sur « Afficher les images », y compris dans
  les comptes rendus CDA : l'expéditeur n'apprend pas que le document a été ouvert. Corrigé à trois
  endroits (transformation du CDA, serveur, applications weda2 et mobile), y compris pour les
  documents déjà reçus.

- **v1.91 — Une archive de documents anormale ne peut plus saturer le serveur**
  (task-333) : une pièce jointe de documents médicaux qui se décompresse en un volume
  démesuré est désormais refusée avant d'occuper l'espace de travail partagé par tous les
  praticiens. Le message concerné n'est pas marqué analysé, et le refus est consigné pour
  l'exploitant.

- **v1.92 — Plus aucune trace d'un serveur de messagerie saisi à la main** (task-351) : un
  serveur saisi avant la v1.88 restait enregistré dans les réglages du praticien, même s'il
  n'était plus utilisé. Il est désormais effacé des réglages, et le contrat
  de la plateforme ne permet plus de l'envoyer. Rien ne change à l'écran : l'encart du serveur
  reste en lecture seule.

- **v1.93 — Les journaux techniques ne gardent plus aucune donnée de santé, ni ce que le praticien
  saisit** (task-341) : la supervision technique est consultée par une population plus large que
  celle habilitée aux données de santé. Quatre fuites y sont fermées :
  - Quand l'assistant de priorisation lisait mal un compte rendu de biologie, son analyse, qui
    cite les valeurs et les diagnostics trouvés, était recopiée en entier dans les journaux. Seule
    sa longueur reste désormais, et ces échecs sont comptés pour l'exploitant.
  - La description d'un modèle de courrier (« courrier pour Mme Martin, suivi de son diabète »)
    et le texte médical corrigé par la dictée ne sont plus journalisés. Il en va de même pour
    l'objet des messages et le contenu des accusés de lecture.
  - Une ancienne vérification de messagerie, devenue inutile, est retirée. Elle notait l'adresse
    saisie en clair.
  - Les indicateurs de suivi ne nomment plus les dossiers personnels du praticien, qui portent
    souvent le nom d'un patient. Ils indiquent seulement une catégorie (réception, envoyés,
    brouillons, corbeille, autre).

  Un contrôle automatique empêche le retour de ces fuites. **Rien ne change pour le praticien**,
  et le journal d'audit réglementaire reste complet. **À traiter côté exploitation** : les
  journaux déjà accumulés contiennent ces données. Leur purge reste à statuer avec le DPO.

- **v1.94 — L'arrière-plan suit les mêmes règles de sécurité que l'écran** (task-334) :
  - les documents médicaux extraits pendant une synchronisation automatique sont effacés de
    l'espace de travail dès leur intégration, au lieu d'y rester jusqu'au redémarrage du serveur ;
  - le contenu des courriers intégrés en arrière-plan est nettoyé de tout code actif, comme à
    l'ouverture ;
  - la réception et le traitement des documents sont inscrits au journal d'audit du praticien, à son
    nom. Avant, les actions rejouées par la synchronisation y étaient invisibles.

- **v1.88 — Les identifiants de connexion ne partent plus que vers un serveur de confiance**
  (task-348) : un serveur de messagerie saisi à la main pouvait recevoir les identifiants
  de connexion du praticien. Le serveur est désormais choisi par la seule plateforme : la
  configuration de l'établissement d'abord, puis la détection automatique, limitée aux
  serveurs de l'espace de confiance MSSanté. Toute adresse interne ou non publique est
  refusée.

- **v1.77 — Une archive de pièces jointes ne peut plus écrire hors de son
  dossier, et le praticien garde toujours la main sur ses boîtes** (task-342) :
  le nom d'une pièce jointe est choisi par l'expéditeur ; il est désormais
  réduit à un simple nom de fichier avant d'entrer dans l'archive téléchargée,
  pour qu'aucun fichier ne puisse être déposé ailleurs sur le poste à
  l'extraction. Les opérations coûteuses ou sensibles — rattachement d'une
  boîte, assistant IA, outils de diagnostic — sont limitées en fréquence pour
  chaque praticien. Enfin, une boîte détachée ou devenue inutilisable
  n'empêche plus d'afficher, de rattacher ou de détacher ses boîtes, ni de se
  déconnecter.
- **v1.76 — L'assistant ne montre plus jamais à un médecin l'action préparée pour
  la conversation d'un confrère** (task-328) : quand deux praticiens dialoguaient
  avec l'assistant IA au même moment, une action qu'il proposait à l'un —
  appeler le patient, un brouillon de réponse, un message à un confrère —
  pouvait, dans de rares cas, s'afficher chez l'autre, avec le **nom et le
  numéro de téléphone du patient concerné**. Chaque conversation dispose
  désormais de son propre espace d'exécution, strictement réservé au praticien
  qui l'a ouverte : l'action que l'assistant propose à un médecin ne peut plus
  être vue par personne d'autre. Rien ne change dans l'usage quotidien de
  l'assistant. **AIPD** : le DPO est informé de la fuite potentielle
  antérieure au correctif.
- **v1.74 — Plus aucun moyen, pour un praticien, de vider sa messagerie d'un seul
  appel, et une demande mal formée est refusée proprement** (task-189) : l'API
  exposait un outil de remise à zéro prévu pour le développement, qui effaçait
  en une fois tous les messages, comptes rendus, pièces jointes et résultats de
  biologie enregistrés pour le praticien connecté — sans rôle particulier ni
  confirmation. Il est **supprimé**, ainsi que l'ensemble des outils de
  diagnostic hérités du développement qui l'accompagnaient (liste technique des
  messages, remise à jour manuelle de l'index de recherche) et les écrans de la
  page de gestion qui s'en servaient (v1.75). Par ailleurs, une demande envoyée sans contenu, ou avec un
  contenu illisible, provoquait une erreur interne du serveur ; elle reçoit
  désormais une réponse claire indiquant que la demande est incomplète, sur
  toutes les fonctions concernées (assistant de rédaction, recherche, dossier
  patient, signatures, modèles, analyse des messages). Rien ne change pour un
  usage normal de la messagerie.

- **v1.71 — Le journal des accès ne perd plus rien quand la plateforme sature, et
  il ne ralentit plus le médecin** (task-292) : le journal qui retrace qui a lu,
  exporté ou envoyé quel document de santé (v1.66) se déclarait lui-même
  incomplet lors du test de charge à 1000 médecins du 8 septembre — 1 477
  traces jetées quand ses tampons étaient pleins, c'est-à-dire précisément au
  moment où un journal d'imputabilité doit tenir. Deux causes : ses écritures
  passaient par la même file d'attente vers la base que les lectures du
  médecin, et son tampon de secours était compté en nombre de traces alors
  qu'une saturation se compte en minutes. Désormais le journal emprunte un
  **chemin séparé** vers la base — une base saturée ralentit le médecin, elle
  ne peut plus faire échouer son journal —, son tampon est dimensionné pour
  **tenir une heure au débit de pointe mesuré**, et lorsque même ce tampon est
  plein, la messagerie **ralentit puis refuse l'action** (message clair,
  réessayable) plutôt que d'oublier de la tracer : une trace n'est jamais moins
  importante que le geste qu'elle enregistre. Le tampon ne partage plus
  l'espace du cache applicatif, qu'il faisait attendre. L'exploitation dispose
  de compteurs (émises, écrites, en attente, perdues — qui doit rester à zéro)
  et d'une mesure du retard du journal en secondes, alertables. Un interrupteur
  réservé au banc de mesure permet de chiffrer le coût du journal ; il est
  refusé en production. Aucune donnée de santé ne transite par les nouveaux
  journaux techniques.

- **v1.65 — L'INS du patient ne circule plus dans les adresses web, et n'apparaît plus dans les journaux techniques** (task-184) : pour afficher un dossier patient, ses documents ou son opposition, la messagerie plaçait jusqu'ici l'**INS du patient dans l'adresse de la page et dans celle de chaque requête**. Une adresse est la partie d'un échange que **tout le monde enregistre** : le serveur, chaque équipement réseau traversé, l'historique du navigateur du praticien, et la supervision technique. L'INS y était donc recopié en clair, à chaque consultation, dans des journaux lisibles par une population **bien plus large** que celle habilitée aux documents de santé. Plusieurs messages de supervision affichaient de surcroît, en clair, l'INS, le nom, le prénom, la date de naissance du patient, ou le **texte exact d'une recherche** — laquelle est le plus souvent nominative (« résultats Dupont »). Désormais, le patient est désigné par un **identifiant technique sans signification**, qui ne dit rien de lui à qui l'intercepte, et l'INS n'est transmis que dans la partie confidentielle de la requête, celle qu'aucun de ces journaux n'enregistre. La supervision ne conserve que des grandeurs non identifiantes — des durées, des compteurs, des longueurs. **Rien ne change pour le praticien** : mêmes écrans, mêmes données, mêmes liens de raccourci depuis le tableau de bord. **La traçabilité n'est pas réduite** : tous les évènements restent journalisés, et l'on sait toujours quelle opération a eu lieu — seule la valeur identifiante disparaît, ce que le journal d'audit MSS, lui, continue de consigner comme la réglementation l'exige. La correction couvre les **trois interfaces** (poste de travail, interface historique, application mobile) ainsi que le serveur, car chacune exposait l'information par ses propres moyens. **À traiter côté exploitation** : les journaux **déjà accumulés** contiennent ces données ; leur purge et la mise à jour de l'analyse d'impact restent à statuer avec le DPO.
- **v1.64 — La vérification de non-révocation des certificats MSSanté est remise en état de marche** (task-288) : avant chaque échange avec l'opérateur MSSanté, la messagerie vérifie que le certificat présenté par le serveur n'a pas été révoqué. Cette vérification s'appuie sur deux sources — un service d'interrogation en direct (voie nominale) et une liste de révocation publiée (voie de secours). **La voie nominale était en panne**, parce que le service de l'ANS qui publie le certificat d'autorité nécessaire à l'interrogation refusait les demandes : la messagerie le sollicitait à **chaque** connexion, dépassait sa limite de débit, et **entretenait ainsi son propre blocage**. Rien ne cassait, parce que la voie de secours fonctionnait — mais **le dernier filet servait en permanence**, et la règle retenue en arbitrage (tolérance de 4 h puis refus de connexion) suppose exactement l'inverse. Trois changements ferment le sujet. Le certificat d'autorité est désormais **livré avec l'application** : il n'y a plus rien à télécharger au démarrage, la vérification fonctionne dès la première connexion et même si l'ANS est injoignable. Un échec de sollicitation est **mémorisé** et les tentatives suivantes **s'espacent**, au lieu d'être rejouées à chaque connexion. Enfin, plusieurs connexions simultanées **partagent une seule** sollicitation au lieu d'en émettre une chacune. En régime établi, la messagerie ne sollicite l'ANS qu'**une fois par jour et par autorité**. **Aucun contrôle n'est relâché** : une autorité inconnue reste résolue en ligne, un certificat révoqué reste refusé **immédiatement et sans tolérance**, et un échec de vérification n'est jamais transformé en acceptation. Aucun changement visible pour le praticien — sinon que la panne silencieuse de la voie nominale est réparée.
- **v1.63 — Se déconnecter ferme vraiment la messagerie** (task-285) : jusqu'ici, quitter l'application ne coupait pas la liaison avec l'opérateur MSSanté. Le praticien se croyait sorti, mais une connexion authentifiée **à son nom** restait ouverte plusieurs minutes, le temps qu'un délai d'inactivité l'éteigne — et sur un serveur qui répartit la charge entre plusieurs machines, l'ordre de fermeture n'en atteignait qu'une seule. Désormais, la déconnexion **prévient la messagerie avant de rendre la main**, et cet ordre atteint **toutes** les machines : les connexions tombent en quelques secondes, partout. La déconnexion reste garantie même si la messagerie ne répond pas — le praticien n'est jamais retenu sur un écran de déconnexion, et la fermeture est alors reprise par le mécanisme d'expiration existant. Se déconnecter d'un appareil **ne déconnecte pas les autres** : une session ouverte sur le mobile survit à une déconnexion depuis le poste, et réciproquement.
- **v1.56 — Les pièces jointes médicales ne restent plus en clair sur le serveur** (task-185) : à la réception d'un compte-rendu ou d'un résultat de biologie, la messagerie décompressait la pièce jointe dans un dossier de travail partagé du serveur — et **ne l'effaçait jamais**. Ces copies s'accumulaient sans limite, survivaient à la suppression du message, à sa mise à la corbeille et à une opposition du patient, et échappaient à toute règle de conservation ; à terme, le disque se remplissait et l'analyse des documents s'interrompait sans prévenir. Chaque copie est désormais **effacée dès la fin du traitement**, y compris si celui-ci échoue ou est interrompu, et le dossier de travail est **réservé au compte de l'application** au lieu d'être visible de tout utilisateur du serveur. Un ménage est fait **à chaque démarrage**, ce qui efface aussi les copies déjà accumulées. Enfin, un échec de décompression était jusqu'ici silencieux : le message s'enregistrait **sans ses documents médicaux** sans que personne ne le sache — il est maintenant signalé comme une erreur. **À traiter côté exploitation** : le volume déjà accumulé en production reste à qualifier avec le DPO ; l'analyse d'impact doit être mise à jour.
- **v1.49 — Politique CORS restreinte** (task-092) : l'API n'autorise plus que les origines explicitement déclarées (frontends officiels) à l'appeler depuis un autre domaine ; aucune ouverture générale n'est possible, en particulier en production. La liste des origines autorisées est configurable par environnement. Une origine non déclarée se voit refuser l'accès cross-origin. Les frontends officiels continuent de fonctionner normalement.
- **v1.48 — En-têtes de sécurité HTTP** (task-091) : les réponses de l'API portent désormais les en-têtes de sécurité standards (politique de sécurité du contenu / CSP, anti-encadrement, anti-sniffing, politique de référent, et transport strict HTTPS / HSTS). Ces mesures renforcent la protection contre l'exécution de code malveillant (deuxième barrière complétant l'assainissement anti-XSS), contre l'encadrement abusif des pages (clickjacking) et garantissent un transport chiffré. Les frontends officiels ne sont pas affectés ; les seuils et la politique sont ajustables par environnement.
- **v1.47 — Limitation de débit des requêtes** (task-090) : l'API de messagerie limite désormais le nombre de requêtes qu'un même professionnel (ou une même origine) peut envoyer dans un court laps de temps. En cas d'usage anormal (rafale, tentative d'énumération ou de force brute), les requêtes excédentaires sont temporairement refusées avec une indication du délai avant nouvelle tentative, sans pénaliser les autres utilisateurs. L'usage normal de la messagerie n'est jamais affecté. Les seuils sont ajustables par environnement.
- **v1.46 — Blocage du contenu distant des courriers** (task-089) : à l'ouverture d'un courrier, les images et ressources hébergées sur des serveurs externes ne sont **plus chargées automatiquement**. Une bannière discrète informe le praticien et propose « Afficher les images » s'il souhaite les charger — pour ce courrier seulement, sans mémorisation. Les images embarquées dans le courrier (pièces jointes) restent affichées normalement. Cette mesure empêche les « pixels traceurs » de confirmer la lecture d'un courrier de santé à un tiers et protège l'adresse IP / le poste du praticien.
- **v1.45 — Protection anti-XSS des courriers** (task-088) : le corps HTML des courriers reçus est désormais **assaini côté serveur** avant d'être affiché. Les contenus actifs piégés (scripts, gestionnaires d'évènements, liens `javascript:`, cadres et objets non maîtrisés) sont neutralisés, tandis que la mise en forme légitime (titres, listes, tableaux, liens, images) est conservée. Les deux interfaces (Blazor et Angular) affichent en outre le corps dans un cadre isolé (iframe sandboxée), ajoutant une seconde barrière. Un courrier de santé piégé ne peut plus exécuter de code dans le poste du praticien. Le rendu des documents CDA n'est pas affecté.
- **v1.29 — Prérequis d'enforcement PSC/KC livrés** (task-049 + task-050) : le proxy Keycloak provisionne désormais les identifiants PSC (`mssSub`, `mssRpps`) dans le profil utilisateur lors de l'opt-in MSSanté, et les Protocol Mappers du realm projettent ces deux attributs en claims du jeton d'accès. La barrière de cross-check côté backend (task-048) peut donc s'appliquer effectivement : un praticien qui présente un jeton Pro Santé Connect d'un autre praticien voit sa requête refusée par 403 avant tout accès à la boîte aux lettres MSSanté. Le suivi opérationnel se fait dans Seq (EventId 3722 — KC token incomplete — pour mesurer la proportion d'utilisateurs pas encore opt-in après ré-authentification ; cible < 5 % du trafic online).
- **v1.28 — Cross-check d'identité PSC ↔ Keycloak** (task-048, phase 1 observation) : nouvelle barrière côté backend qui refusera (en phase 2 enforcement) toute requête où l'identité du token Pro Santé Connect ne correspond pas à l'identité du jeton Keycloak. Réponse à un incident de production où la boîte aux lettres d'un autre praticien était affichée après un changement de carte CPS sur le même navigateur. La phase 1 mesure la prévalence du problème en prod sans bloquer les utilisateurs ; l'activation de l'enforcement attend l'opt-in des claims Keycloak côté backend d'authentification (task-049) et la projection des attributs en claims du JWT par les Protocol Mappers Keycloak (task-050).
- **v1.19 — Cloisonnement par utilisateur** (task-023) : contacts, signatures, modèles, audit, actions en attente accessibles uniquement à leur propriétaire.
- **v1.18 — Flux temps réel sécurisés** (task-022) : impossible de s'abonner aux notifications d'un autre utilisateur.
- **v1.17 — Authentification cryptographique** (task-021) : identité vérifiée par jeton signé, plus de spoofing par simple entête d'email.
- **v1.16 / v1.15 / v1.14 — Identifiants opaques (Guid v7)** (tasks 018 / 019 / 020) sur toutes les entités (utilisateurs, contacts, mails, documents, patients), rendant l'énumération impossible.

### Technique / observabilité (sans impact utilisateur direct)

- **v1.129 — Le rattachement au bon patient est mieux protégé contre les régressions** (task-614) : trois comportements déjà en place sont désormais vérifiés à chaque évolution. L'adresse connue d'un patient n'est jamais remplacée par celle d'un message, la pastille « à intégrer » reste juste quand une nouvelle version d'un document arrive, et une INS à la clé invalide est refusée sans erreur. Aucun changement visible pour le praticien.
- **v1.78 — Enregistrement des messages tout ou rien** (task-191) : un message
  reçu, avec ses documents et le dossier de son patient, est enregistré d'un
  seul bloc. Un incident en cours d'enregistrement ne laisse plus de dossier
  patient orphelin ; le message est simplement repris au passage suivant.
  Aucun changement visible pour le praticien.
- **v1.77 — Fiabilité du traitement des messages** (task-342) : un message
  dont l'enregistrement échoue en cours de route est repris intégralement au
  passage suivant au lieu de rester à moitié traité ; le bilan d'analyse ne
  compte plus comme « analysés » des messages non enregistrés ; l'archivage
  dans « Envoyés » ne dépose plus de copie en double ; les listes paginées du
  dossier patient et du journal d'audit ne sautent ni ne répètent plus de
  ligne ; la consommation de l'assistant IA est mesurée sur le décompte réel
  du fournisseur.
- **v1.67 — Fiabilisation de la suite de tests automatisés** (task-291) : la suite de tests du backend de la messagerie rougissait **au hasard** — un test différent échouait à presque chaque exécution complète, alors que chacun passait lancé seul. La cause dominante est identifiée et corrigée : les tests qui mesurent les compteurs internes de la plateforme s'observaient mutuellement, faute d'un mot-clé d'isolation manquant dans un mécanisme pourtant déjà en place. Un contrôle automatique empêche désormais la récidive, et il a immédiatement trouvé un cas oublié. **Enjeu réel malgré l'absence d'impact visible** : un filet de tests qui alerte au hasard apprend à ignorer ses alertes — et c'est lui qui garantit les vérifications de confidentialité livrées par task-184 (masquage des identifiants patient dans les journaux). Deux causes secondaires subsistent, documentées et sans correctif à ce stade sur décision produit : la suite peut encore échouer environ une exécution sur cinq. Aucun test n'a été désactivé. Aucun changement visible pour le praticien.
- **v1.39 — Renforcement des tests automatisés de la messagerie** (task-082) : la couverture de tests du moteur de messagerie a été étendue (gestion des dossiers, brouillons, étiquettes, connexions sécurisées, rattachement des pièces jointes), ce qui consolide la fiabilité du service sans rien changer à son fonctionnement visible. Ce travail purement interne réduit le risque de régression lors des évolutions futures. Aucun changement visible pour le praticien.
- **v1.38 — Diagnostic des listages de dossier lents** (task-081) : lorsqu'un dossier de la messagerie met longtemps à s'afficher, la supervision indique désormais précisément laquelle des quatre étapes de consultation de la boîte aux lettres a consommé le temps. Ce diagnostic permettra de cibler l'optimisation ou d'objectiver un ralentissement imputable à l'opérateur MSSanté. Seules des durées et des compteurs sont journalisés — aucune donnée de santé. Aucun changement visible pour le praticien.
- **v1.36 — Campagne de renforcement des tests automatisés** (task-067) : la couverture de tests du backend de la messagerie passe de 77 % à 83 % (+69 tests), et le portail qualité du projet est désormais entièrement au vert. Les zones nouvellement protégées contre les régressions incluent la synchronisation multi-postes, les résumés et conversations d'assistance IA, la recherche sémantique, le classement par étiquettes, les brouillons et les fils de discussion. La campagne a également mis au jour un défaut latent sur le traitement des courriers émis par les patients, qui sera corrigé séparément. Aucun changement visible pour le praticien.
- **v1.35 — Stabilité mémoire des sessions de messagerie** (task-058) : le service qui gère les sessions de connexion à la boîte aux lettres libère désormais correctement toutes les ressources internes quand une session expire (fermeture du navigateur sans déconnexion explicite), et la tâche d'entretien périodique survit aux incidents ponctuels au lieu de s'arrêter silencieusement. Un serveur qui tourne plusieurs semaines ne voit plus sa mémoire croître au fil des connexions : la disponibilité du service sur la durée est renforcée. Aucun changement visible pour le praticien.
- **v1.34 — Connexions de vérification de certificats fiabilisées** (task-057) : les vérifications de non-révocation des certificats de la chaîne de confiance MSSanté réutilisent désormais des connexions réseau partagées au lieu d'en ouvrir une nouvelle à chaque contrôle. Sous forte charge, la plateforme ne risque plus d'épuiser ses connexions sortantes, les contrôles bénéficient des mécanismes standard de nouvelle tentative en cas d'incident réseau passager, et chaque vérification est désormais visible dans la supervision. Le résultat des contrôles est strictement identique : un certificat révoqué reste rejeté. Aucun changement visible pour le praticien.
- **v1.33 — Sondes de santé en production** (task-056) : la plateforme expose désormais en production des sondes de disponibilité que l'hébergeur utilise pour surveiller le service en continu : une sonde « vivant » qui vérifie que l'application répond, et une sonde « prêt » qui vérifie que la base de données, le cache et le bus de messages sont joignables. En cas de défaillance d'une dépendance, le service est automatiquement retiré du trafic le temps du rétablissement, sans intervention manuelle. Les réponses de ces sondes sont réservées au réseau interne et ne contiennent aucune donnée de santé ni détail technique. Aucun changement visible pour le praticien.
- **v1.32 — Erreurs applicatives normalisées de bout en bout** (task-059) : les opérations métier qui échouent (dossier indisponible, contact introuvable, demande invalide…) renvoient désormais le même format d'erreur standard que le reste de la plateforme, avec l'identifiant de corrélation qui relie l'erreur affichée aux journaux serveur. La garantie de non-divulgation est étendue à ce dernier canal : aucun détail technique ni donnée de santé ne sort vers le poste de travail. Aucun changement visible pour le praticien.
- **v1.31 — Gestion d'erreurs API harmonisée** (task-055) : toutes les réponses d'erreur de l'API suivent désormais un format unique et standard (RFC 7807 `application/problem+json`) avec un identifiant de corrélation (`traceId`) qui relie l'erreur affichée à l'utilisateur aux journaux serveur. Garantie renforcée de **non-divulgation** : aucun détail technique ni donnée de santé n'apparaît dans le message d'erreur renvoyé au poste de travail ; le diagnostic reste côté serveur. Les toasts et notifications restent identiques pour le praticien (aucune régression visible).
- **v1.27 — Cleanup Sonar massif api-mail** (task-033) : code smells 166 → 124 (-25 %), hotspots 6 → 5, ratings A/A/A maintenus.
- **v1.26 / v1.25 — Harness de tests api-mail** (task-032ter, task-032quater, task-032bis-fhir-mock) : extraction d'interface IMAP, samples CDA, mocks FHIR — préparent les futures campagnes qualité.
- **v1.20 — Amélioration des logs** (task-024) : verrous IMAP instrumentés, fix log-level race `AddNewMail`.
- **v1.9 — Optimisation du parsing CDA à l'envoi** (task-014) : moins de charge, moins d'erreurs log.
- **v1.6 — Alignement iso-fonctionnel** des frontends Angular et Blazor (task-016).


