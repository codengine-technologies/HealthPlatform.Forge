# task-632 — Aide : fiches lire, trier, traiter, biologie et patients

**Repos**: api-mail
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: done-task-630, done-task-631
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: moyenne
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

Vous voulez savoir comment retrouver ce qui reste à traiter, ce que montre l'anneau ou comment rattacher un document à un
patient. Ces questions portent sur votre travail quotidien : elles doivent avoir une réponse les premières.

## Objectif

Tous les parcours des domaines ci-dessous sont couverts par une fiche publiée, exacte pour le web et pour le mobile.

## Domaines à couvrir

- Boîte de réception, dossiers, messages : `INBOX`, `FOLDER`, `MAIL`, `LIVE`
- Lecture et pièces jointes : `DETAIL`, `ATTACH`
- Conversations : `CONV`
- Traiter, attribuer, anneau, étiquettes : `TRIAGE`, `ASSIGN`, `RING`, `TAG`
- Biologie : `BIO` (compléter la fiche existante : lecture d'un résultat, plusieurs patients, « Hors norme »)
- Patients : `PATIENT`
- Tableau de bord : `DASH`

**Fonctions sans scénario** (relevées dans le code le 2026-12-29 ; liste à compléter par l'inventaire de task-631) :
- Imprimer un message et l'exporter en PDF (web)
- Synthèse d'un message par l'IA
- Document reçu deux fois (« DOUBLON ») : confirmer, rejeter, nettoyer (web)
- Nouvelle version d'un document (« REMPLACÉ ») : ouvrir la version précédente (web)
- Demandes de suppression affichées dans un message (web)
- Supprimer définitivement, restaurer
- Fiche patient : chronologie des biologies, synthèse clinique, antécédents
- Oppositions du patient : envoi vers Mon Espace Santé, envoi entre professionnels
- Rattachement : score de correspondance, intégration en attente
- Espace utilisé par la boîte
- Avancement de la synchronisation, sur le tableau de bord (web)
- Tableau de bord : résumé des non lus, patients avec messages non lus, résultats anormaux
- Dossiers : créer un sous-dossier, renommer

Avant d'écrire, vérifier que chaque fonction est réellement accessible au médecin.

**Documents d'EPIC : une piste, jamais une preuve.** `Docs/epics/` décrit bien les fonctions voulues (E009 § 5, E012 § 10,
E020, E023, E024, E027 à E029), et a servi à compléter cette liste. Mais une partie est périmée. Exemples constatés le
2026-12-29 : E009 réserve l'acquittement au médecin et le dit visible de lui seul ; E009 décrit des réglages « Avancé » et
« Serveur » modifiables qui ne sont plus à l'écran ; E012 nomme encore « Clore le suivi ». La vérité est dans le code.

Une fiche regroupe plusieurs scénarios ou fonctions. Repère, à ajuster : 15 à 20 fiches, 30 fichiers au plus dans la PR.

## Règles métier

- **R1** — Le format et l'écriture suivent `conventions/aide.md` (task-630).
- **R2** — Chaque affirmation est **vérifiée dans le code actuel** ou par un scénario. Les documents d'EPIC et les anciennes
  tasks expliquent le pourquoi ; ils ne prouvent jamais l'état actuel.
- **R3** — Un défaut trouvé en écrivant n'est ni corrigé ni caché : la fiche décrit le comportement réel, et le défaut va
  dans une liste pour le PO.
- **R4** — Aucun conseil médical, aucune donnée de santé.

## Ce qui est établi

- Défauts déjà relevés sur l'acquittement, à reprendre dans la liste du PO : la note clinique n'est jamais réaffichée sur le
  mobile ; la confirmation du web parle toujours de « valeur critique » ; après « Marquer comme résolu », les boutons restent
  sur le mobile et disparaissent sur le web ; le mobile perd la note quand l'enregistrement échoue.

## Definition of Done

- [x] Build et tests des fiches verts.
- [x] L'outil de couverture (task-631) ne liste plus aucun manque dans ces domaines ; chaque élément écarté a sa raison.
- [x] L'outil de contrôle ne signale aucune fiche périmée.
- [x] Le `## Develop log` donne, par fiche, les fichiers de code lus pour le web et pour le mobile.
- [x] Relecture par un agent qui n'a pas écrit les fiches : il cherche à réfuter au moins 5 affirmations par fiche, code à
      l'appui. Les erreurs trouvées sont corrigées.
- [x] Au moins 3 questions d'essai par fiche, avec la réponse attendue, dont une question à laquelle elle ne répond pas.
      Elles servent au contrôle des réponses de task-634.
- [x] La liste des défauts trouvés est dans la PR, avec l'effet pour le médecin.
- [x] Aucune route ni écran modifié : règle 1b et scénario e2e sans objet, dit au `## Develop log`.

## Manual Test Plan

1. Lire les fiches dans la PR. **Attendu** : compréhensibles sans aide, sans mot technique.
2. Choisir une fiche par domaine et suivre ses gestes dans l'application, sur le web puis sur le mobile.
3. Lire la liste des défauts et décider lesquels deviennent une task.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — documentation du logiciel
- **Vague Ségur** : hors Ségur — aucune exigence visée
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; les exemples sont fictifs
- **Authentification PS** : non applicable — aucun accès nouveau
- **Habilitations** : non applicable — aucune donnée de boîte lue ni écrite
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : non applicable — aucun acte sur une boîte
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé dans les fiches
- **AIPD / impact RGPD** : inchangé — aucun traitement de donnée personnelle

## Branches

> **Pré-flight** : bascule d'`api-mail` (task-629 en archived-) → develop @2f2d5168 ; `client-mobile` (task-629 en archived-) → develop @8c9bcecf ;
> `client-angular` (task-629 en archived-) → feature/nova-mss-weda-integration @72f48c74, non mis à jour (branche locale divergée d'origin).

- `api-mail` (pushed) : feat/hpf-task-632-aide-fiches-lire-trier-traiter-biologie — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-632-aide-fiches-lire-trier-traiter-biologie

## Develop log

- **Dépôt** : `api-mail` seul, 22 fiches ajoutées sous `docs/aide/`, aucun code, aucune route, aucun écran. Règle 1b et scénario e2e :
  **sans objet**. Plan de contrôle : `Tools/aide/couverture.json`, `conventions/aide.md`, `Docs/audits/aide-ia/`.
- **22 fiches** au lieu des 15 à 20 du repère, qui était à ajuster : une fiche par sujet, 22 fichiers dans la PR (30 au plus).
- **Vérifications** : build vert (0 avertissement) ; tests des fiches 26/26 ; tests de l'outil d'aide verts. Validation légère prévue
  pour une fiche : la suite complète n'a pas été jouée, donc le vert **n'est pas marqué** (`green.py`).
- **Aide : fiche mise à jour** (22 fiches créées), `aide.py check --task task-632` : aucune fiche périmée.
- **Couverture** : 0 manque dans Biologie, Suivi du courrier, Patients, Tableau de bord, Lire et trier. Conversation, synthèse IA et
  espace de la boîte couverts pour leur seule part ; le reste de « Assistant IA » (la discussion) n'est pas dans cette task.
  Chaque élément écarté a sa raison.
- **Relecture indépendante** : quatre agents qui n'ont pas écrit les fiches, au moins 5 affirmations par fiche, preuves
  `fichier:ligne`. Plus de 60 phrases fausses ou imprécises, corrigées. Constats vérifiés par sondage dans le code avant correction.
- **Questions d'essai** : 66 (3 par fiche, dont une sans réponse), `Docs/audits/aide-ia/questions-task-632.json`, pour task-634.
- **Défauts pour le PO** : `Docs/audits/aide-ia/defauts-task-632.md`, repris dans la PR. Aucun n'est corrigé (R3).
- **Passe qualité /simplify** : sans objet, aucun code dans le diff.
- Serena : non utilisé, repli `git grep` (lecture de texte, aucun appelant à lister : aucun code modifié).
- frontend-design : sans objet.

### Fichiers de code lus, par fiche

Web : `Client/Angular/front/libs/mss/src` (`b0b19c53`). Mobile : `Client/Mobile/src/app` (`8c9bcec`). Le serveur est lu dans tous les cas.

| Fiche | Web | Mobile | Serveur |
|---|---|---|---|
| dossiers-organiser | mail-folder-list, mail-folder-item, mail-state | mail-folder-list, mail-folder-item | ImapFolderService, MailController |
| dossiers-traiter-en-une-fois | folder-action(s), mss-mail | folder-action(s) | FolderActionService, FolderActionPolicy |
| liste-des-messages | mail-list, mail-header, mail-state | inbox.page, mail-list, mail-header | MailHandlingQueries |
| messages-selectionner-deplacer | mail-list, mail-header, mail-drop-rules | inbox.page, mail-list, mail-detail | MailController, MailHandlingRule |
| messages-supprimer-restaurer | mail-list, mail-detail | mail-list, mail-pending-delete, mail-detail | ImapService, DocumentWorkStateRelinker |
| message-lire | mail-detail, mail-body, mail-side-panel, medical-html-frame | mail-detail, mail-body | EmailBuildingService, OutgoingMailService |
| pieces-jointes | mail-attachment, mail-detail, attachment-preview | mail-attachment, mail-detail | MailController |
| message-imprimer-exporter | mail-detail | mail-detail (absence vérifiée) | MailExportService |
| etiquettes | mail-tag, mail-folder-list | mail-detail, inbox-tag-chips | SystemTagRule, TagNameRule, MailRepository |
| message-traiter | mail-ring-panel, mail-handling, mail-list | mail-detail, mail-handling, mail-handling-menu | MailHandlingService, MailHandlingRule |
| message-attribuer | mail-assignee-picker, mail-assignment | mail-detail, mail-assignment | MailAssignmentService, MailAssignmentRepository |
| anneau-et-retard | mail-ring, mail-aging, ring-legend | treatment-ring, treatment-ring-legend | MailboxDto (seuils), MailHandlingQueries |
| conversation | mail-conversation, chat-composer, chat-bubble | conversation-chat.page, patient-document-picker | ConversationService, ConversationParticipants |
| biologie-lire-un-resultat | ui/biology, mail-body | biology, mail-body | BiologyInterpretation |
| documents-doublons-et-versions | duplicate-cleanup-dialog, mail-detail, mail-header | absence vérifiée | MailRepository, PatientRepository, MailCancellationService |
| synthese-ia | mail-summary, mail-list | mail-summary, mail-detail | EmailSummaryService |
| patient-consulter-une-fiche | patient-search, patient-card, patient-timeline, medical-document-modal | mêmes composants | PatientRepository, ActiveMedicalDocuments |
| patient-biologie-et-synthese | biology-timeline, clinical-synthesis | mêmes composants, medical-history | BiologyRepository |
| patient-rattacher-un-document | patient-attachment-dialog, manual-attachment-panel | mêmes composants | PatientRepository, PatientIdentityCheck, MedicalDocumentsController |
| patient-opposition | patient-card, mail-compose | patient-consent, mail-compose | PatientOppositionGuard |
| tableau-de-bord | dashboard, ui/*-widget, tuiles | home, widgets du tableau de bord | MailHandlingRepository, BiologyAckRepository, MailboxWorkCountersService |
| synchronisation-et-espace | sync-progress-widget, mailbox-quota-widget | mailbox-quota-widget, mail-folder-list | BackgroundSyncManager, BackgroundImapService, MailboxQuotaService |

### DOD

- [x] Build et tests des fiches verts
- [x] Aucun manque de couverture dans ces domaines, raisons données
- [x] Aucune fiche périmée
- [x] Fichiers lus par fiche
- [x] Relecture indépendante, erreurs corrigées
- [x] Questions d'essai
- [x] Liste des défauts dans la PR, avec l'effet pour le médecin
- [x] Règle 1b et e2e : sans objet

Étape suivante : `/review task-632 --code`.

### Reprise 1 après /review

Textes seuls : aucune preuve rouge possible (règle 1b sans objet). Chaque phrase est relue dans le code des deux clients et du serveur.

- **B1** (`conversation.md`) — l'effet de la réponse sur la pastille n'avait pas été suivi. La fiche dit de lire avant de répondre, que
  répondre marque ces messages lus et que la réponse part à la liste mise à jour. Défaut 5 bis ajouté.
- **B2** (`patient-opposition.md`, `conversation.md`) — la confirmation n'existe que dans l'envoi ordinaire (`DraftService`). Les deux
  fiches disent le refus en vue conversation et la voie qui marche. Question d'essai corrigée, défaut 5 ter ajouté.
- **S1** (`conversation.md`) — le dernier message venant de la boîte : celui du correspondant reste à traiter.
- **S2** (`liste-des-messages.md`, `tableau-de-bord.md`) — « Pour moi » : attribués, et non traités depuis l'attribution.
- **S3** (`liste-des-messages.md`) — « Non lus » dans la vue d'une étiquette porte sur toute la vue (critère envoyé au serveur).
- **S4** (`message-traiter.md`) — la vue d'une seule étiquette laisse à traiter les messages attribués à une autre personne.

Contrôles : tests des fiches 26/26, `aide.py check` sans fiche périmée, 0 manque dans les domaines de la task (la première reformulation de S2
avait fait disparaître un libellé mobile, rétabli).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (9 recherches, serena-apimail) ; clients web et mobile lus par grep.
Règle 1b et scénario e2e : sans objet (fiches seules). Contrats : api-mcp, client-mobile, client-angular — aucun impact.
Aide : fiche mise à jour (22 fiches créées), aucune périmée. Relu à `93650ca3`.

#### À corriger par la reprise

- **B1** — `conversation.md` : « jusque-là, ils restent non lus » est faux si l'on répond sans lire. L'envoi marque ces messages lus et
  part à la liste mise à jour, jamais montrée. À ajouter aussi à la liste des défauts.
- **B2** — `patient-opposition.md` et `conversation.md` : en vue conversation, aucune confirmation n'est proposée et le serveur refuse
  chaque essai. Corriger aussi la question d'essai et la liste des défauts.
- **S1 à S4** (non bloquants, repris) : dernier message de l'échange venant de la boîte ; « Pour moi » et message déjà traité ; « Non lus »
  dans la vue d'une étiquette ; traitement de la vue d'une seule étiquette.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

Relecteur : `reviewer`. Serena : utilisé (7 recherches, serena-apimail) ; clients web et mobile lus par grep aux références d'intégration.
Approved at : `api-mail` 87dc25fca41db53b5b7ef7a1a0d799c766a2fdfb.
Contrats : api-mcp, client-mobile, client-angular — aucun impact. Aide : fiche mise à jour, aucune périmée. Règle 1b et e2e : sans objet.

B1, B2 et S1 à S4 sont corrigés, sans récidive ni contradiction nouvelle.

Suggestions (non bloquantes), appliquées ensuite dans un commit séparé, relu en validation finale :
- défaut 5 ter : l'écran explique le refus, « sans explication » est faux ;
- répondre au patient depuis un message envoyé par lui, « Vue email » pouvant ouvrir celui d'une autre personne ;
- `message-traiter.md` : la vue de plusieurs étiquettes traite aussi les messages attribués à une autre personne.

### Passage 3 (validation finale) — APPROVED

Relecteur : `reviewer`, diff `87dc25fc..97d61158`. Serena : utilisé (2 recherches, serena-apimail) ; clients lus par grep.
Approved at : `api-mail` 97d61158. Build vert (0 avertissement), tests des fiches 26/26 (validation légère, suite complète non jouée).
Contrats : api-mcp, client-mobile, client-angular — aucun impact. Aide : fiche mise à jour, aucune périmée. Aucun commit de `develop` à fusionner.
DOD : tous les points vérifiés. Règle 1b et e2e : sans objet.

Suggestion restante, non bloquante : lier `patient-opposition` à `conversation` et `liste-des-messages`.

#### Amélioration continue

- Un geste se suit jusqu'à son effet, une panne peut ressembler à « rien », une différence web / mobile ne se suppose pas : trois
  consignes dans `conventions/aide.md`.
- Une reformulation peut faire disparaître un libellé couvert : la couverture se recalcule après chaque retouche
  (`conventions/aide.md`, libelle-perdu-a-la-reformulation).

## Sonar log

Sonar : sauté — api-mail n'est changé que sous `docs/aide/`, aucun fichier analysé par Sonar. Aucune dette introduite, pas de tableau de KPIs.

## Mutation log

Mutation : sautée — aucun fichier de production modifié (`docs/aide/` seulement).

## Lint log

- skipped — no angular change

## Lint mobile log

- skipped — no mobile change

## E2E log

**E2E : skipped** — aucune voie touchée : api-mail n'est changé que sous `docs/aide/` (task-631, R6), dtos-mss, client-mobile et client-angular ne le sont pas. Aucun parcours créé ni modifié.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/466 — label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-632 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 45 s | — | — | — | — |
| /develop | ok | 31 s | 1 (1 min 18 s) | 5 (2 min 39 s) | — | api-mail 1B/5T |
| /review-code | ok | 2 min 27 s | — | — | — | — |
| /sonar | skipped | 0.1 s | — | — | — | aucun fichier analysé par Sonar |
| /mutation | skipped | 0.1 s | — | — | — | aucun fichier de production modifié (docs/aide seulement) |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.1 s | — | — | — | aucune voie touchée |
| /review | ok | 2 min 43 s | 1 (33 s) | 1 (8.8 s) | — | api-mail 1B/1T |
| /tech-writer | ok | 18 s | — | — | — | — |
| **Total cycle** | | **6 min 47 s** | **2 (1 min 51 s)** | **6 (2 min 48 s)** | **0 (0.0 s)** | |

## Merged

- **2026-12-29 16:36 UTC**, sur `/merge 632 --i-tested` de l'humain.
- `api-mail` : `e3ef746c709e02f295928cf49a63cf5ae08102ab` (PR #466, squash), branche distante et locale supprimées.
- CI de `develop` verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52565361211 (compilation, sans les tests).
- Nuit e2e du 2026-12-29 verte. Aucune branche staging.
- **À reprendre avec task-636** : `docs/aide/message-traiter.md`, section « Que fait « Traiter les résultats sans anomalie » ? », décrit
  le comportement d'avant task-636. La fiche ne cite pas `E2E-TRIAGE-006` : `aide.py check` ne la signalera pas.
