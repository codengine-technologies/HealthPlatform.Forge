# task-633 — Aide : fiches écrire, chercher, boîtes, réglages et sécurité

**Repos**: api-mail
**Reprises**: 3
**Synchronisations**: 1
**Couloir**: desktop-dev-x2c
**Dependencies**: done-task-630, done-task-631
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: moyenne
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

Vous voulez savoir comment écrire pour le compte d'un confrère, retrouver un ancien message, rattacher une boîte ou
comprendre une erreur. Ces fiches complètent la documentation.

## Objectif

Tous les parcours des domaines ci-dessous sont couverts par une fiche publiée, exacte pour le web et pour le mobile.

## Domaines à couvrir

- Écrire et répondre : `COMPOSE`, `DRAFT`, `QUOTE`, `RECEIPT`, `SIGNATURE`, et les modèles
- Contacts : `CONTACT`
- Recherche : `SEARCH`
- Boîtes, délégation, journal d'audit : `MAILBOX`, `SHARED`, `AUDIT`
- Réglages : `SETTINGS` (compléter la fiche existante)
- Assistant IA et messagerie dans Weda : `AI`, `WEDA`
- Connexion, sécurité, erreurs : `AUTH`, `SESSION`, `SECURITY`, `ERROR`

**Fonctions sans scénario** (relevées dans le code le 2026-12-29 ; liste à compléter par l'inventaire de task-631) :
- Modèles de message : créer, modifier, utiliser (web)
- Écrire à un patient sur Mon Espace Santé, et « Bloquer la réponse du patient »
- Envois en attente : les retrouver, les valider, les abandonner
- Travailler hors ligne : ce qui reste possible, ce qui part au retour du réseau
- Importer et exporter le carnet de contacts (web)
- Exporter le journal d'audit en CSV (web)
- Post-it posé dans un dossier Weda à l'import d'un document (web)
- Se connecter avec l'e-CPS sur le mobile, et le code de vérification
- Relier un assistant IA externe (MCP) à sa boîte, et ce qu'il peut faire
- Notifications : les recevoir et les régler
- « Annule et remplace » : corriger un message déjà envoyé (web ; le mobile ne fait que reprendre un tel brouillon)
- Avant l'envoi à un patient : identité (INS) non qualifiée, envoi bloqué ; confirmation de l'identité ; opposition
- « Envoyer quand même ? » quand une pièce jointe semble oubliée
- Modèles : générer, améliorer ou reformuler par l'IA, repérer les champs à compléter (web)
- Recherche : « Résultats proches » (web) et « Recherches récentes »
- Contacts favoris
- Boîtes : « Toujours ouvrir cette messagerie », détacher puis rattacher
- État d'un envoi dans une conversation : distribué, non distribué, lu
- Actions proposées par l'assistant (écrire, répondre, appeler, SMS)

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

- Sur le web, trois réglages s'enregistrent sans rien changer : « Densité d'affichage », « Son des notifications » et
  « Filtre de la boîte de réception ». Lu dans le code de client-angular `b0b19c53`. À porter à la liste du PO.

## Definition of Done

- [ ] Build et tests des fiches verts.
- [ ] L'outil de couverture (task-631) ne liste plus aucun manque dans ces domaines ; chaque élément écarté a sa raison.
- [ ] L'outil de contrôle ne signale aucune fiche périmée.
- [ ] Le `## Develop log` donne, par fiche, les fichiers de code lus pour le web et pour le mobile.
- [ ] Relecture par un agent qui n'a pas écrit les fiches : il cherche à réfuter au moins 5 affirmations par fiche, code à
      l'appui. Les erreurs trouvées sont corrigées.
- [ ] Au moins 3 questions d'essai par fiche, avec la réponse attendue, dont une question à laquelle elle ne répond pas.
      Elles servent au contrôle des réponses de task-634.
- [ ] La liste des défauts trouvés est dans la PR, avec l'effet pour le médecin.
- [ ] Aucune route ni écran modifié : règle 1b et scénario e2e sans objet, dit au `## Develop log`.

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
- `api-mail` (pushed) : feat/hpf-task-633-aide-fiches-ecrire-chercher-boites

## Timings

*(généré par `tools/timing/report.sh --task task-633 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 00 s | — | — | — | — |
| /develop | ok | 6.3 s | 4 (2 min 04 s) | 6 (1 min 16 s) | — | api-mail 4B/6T, reprise 3 |
| /review-code | ok | 3 min 15 s | — | 1 (29 s) | — | api-mail 0B/1T |
| /sonar | skipped | 0.8 s | — | — | — | aucun fichier analysé par Sonar |
| /mutation | skipped | 0.8 s | — | — | — | aucun fichier de production modifié |
| /lint-angular | skipped | 0.9 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.8 s | — | — | — | aucune voie touchée |
| /review | ok | 49 s | 3 (40 s) | 4 (39 s) | — | api-mail 3B/4T |
| /tech-writer | ok | 17 s | — | — | — | — |
| /merge | ok | 5 min 53 s | — | — | — | — |
| **Total cycle** | | **11 min 27 s** | **7 (2 min 44 s)** | **11 (2 min 25 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×1 (18 s)

## Develop log

- **Livré** : 20 fiches nouvelles et `reglages.md` complétée dans `Api/Mail/docs/aide/` (21 fichiers). Règles de couverture, consignes et questions d'essai sur une branche du plan de contrôle (`HealthPlatform.Forge`), avec sa PR.
- **Règle 1b et scénario e2e : sans objet.** Aucune route, aucun écran, aucun comportement ne change : seules des fiches sont écrites.
- **Validation légère** (fiches seules) : build d'api-mail, tests `HelpSheet`. Pas de marqueur vert : la suite complète n'a pas été jouée.
- **Passe qualité `/simplify` : sans objet** (aucun code).
- frontend-design : sans objet (aucun écran).
- Serena : non utilisé, recherches par `git grep` et lecture directe des fichiers.
- Aide : fiche mise à jour (21 fiches). `aide.py check` : 22 fiches à jour. `aide.py couverture` avec les règles de la branche : 0 manque dans les neuf domaines (954 au départ).

### Code lu par fiche

Web = `Client/Angular/front/libs/mss/src`, mobile = `Client/Mobile/src/app`, serveur = `Api/Mail/src`.

| Fiche | Web | Mobile | Serveur |
|---|---|---|---|
| ecrire-et-envoyer-un-message | `mail-compose`, `ui/html-editor`, `problem-details` | `mail-compose`, `html-editor`, `attachment-reminder.util` | `OutgoingMailService`, `MailSendRules`, `SpellingCorrectionService` |
| repondre-et-transferer | `mail-detail`, `mail-compose`, `reply-banner` | `mail-detail.page`, `mail-compose`, `reply-banner`, `reply-all-recipients.util` | `MailReplySummaries` |
| brouillons | `mail-compose` | `mail-compose`, `mail-draft-list` | `DraftService` |
| ecrire-a-un-patient | `mail-compose` | `mail-compose` | validation INS, opposition |
| accuses-de-lecture | `mail-detail`, `mail-compose` | `mail-detail`, `mail-compose` | `MdnService` |
| annuler-et-remplacer | `mail-detail`, `mail-compose` | `mail-compose` | `MailCancellationService`, `MailController` |
| vue-conversation | `mail-conversation`, `chat-bubble`, `chat-composer` | `conversation-chat` | `ConversationService`, `ConversationDeliveryStates` |
| signatures | `mss-signatures`, `mail-compose` | `signatures`, `mail-compose` | signatures (portée personne) |
| modeles-de-courrier | `mss-templates`, `mail-compose` | absent, vérifié | modèles (portée boîte) |
| envois-en-attente-et-hors-ligne | `mss-pending-sends`, `pending-sends-banner`, `offline-status-widget` | `pending-emails`, `pending-sends-banner` | envois en attente, actions hors ligne |
| contacts | `mss-contacts` | `contacts` | `ContactRepository`, vCard, contacts tirés des CDA |
| annuaire-sante | `mss-contacts`, `directory-search` | `contacts`, `directory-search` | `AnnuaireSanteService`, `DirectorySearchEngine` |
| rechercher-un-message | `mail-search`, `-results`, `-bulk`, `-history` | `mail-search` | `SearchController`, recherche plein texte et historique |
| rattacher-et-changer-de-boite | `mailbox-management`, `-onboarding`, `-select`, `mailbox-switcher`, `attach-*` | `mailbox/*` | `AccountController`, `MailboxQuotaService` |
| boite-partagee-et-acces-suspendu | `mailbox-access-suspended`, `-unavailable`, `-psc-required` | `mailbox/*`, `mail-outage-notifier` | verdict de l'opérateur |
| se-connecter | `mailbox-psc-required`, `problem-details` | `login`, `authentication`, `core/auth/ciba` | `PscTokenProvider` |
| journal-d-audit | `audit-filter`, `audit-list`, `audit-timeline`, `mss-audit` | absent, vérifié | recherche d'audit, rétention |
| assistant-ia | `ai-chat-panel`, `mail-summary` | `ai-chat`, `mail-summary` | `AiAction`, `AiConversationStateManager` ; outils d'`api-mcp` |
| dossier-weda | `weda-import`, `weda-patient-panel`, `compose-intent` | absent, vérifié | `IheXdmEnvelopeService` |
| erreurs-et-securite | `error-reference`, `problem-details`, `medical-html-frame`, `mss-layout` | `error-reference`, `medical-html-frame`, `tabs` | messages d'erreur des contrôleurs et services |
| reglages (complétée) | `mss-settings` | `settings` | déjà vérifiée par task-630 |

### Questions d'essai

84 questions, 4 par fiche dont une sans réponse : `Docs/audits/aide-ia/questions-task-633.json` (branche du plan de contrôle, même format que task-632), pour task-634.

### Défauts trouvés, non corrigés (R3), à trier par le PO

Les fiches décrivent le comportement réel. Effet pour le médecin :

1. **Brouillons** (web, mobile) : un brouillon disparaît 7 jours après son dernier enregistrement, sans avertissement. Un message préparé peut être perdu.
2. **Assistant IA** (web) : confirmer « répondre » n'ouvre rien. Les questions de confirmation sont en anglais.
3. **Assistant IA** (mobile) : le destinataire, l'objet et le texte proposés peuvent être perdus ; la réponse s'ouvre sur le premier message choisi, pas forcément sur celui visé ; « Contacter un confrère » n'apparaît jamais.
4. **Journal d'audit** (web) : l'export CSV ne dit pas qui a agi (ni nom, ni RPPS, ni rôle, ni « via l'assistant IA ») ; il ne donne qu'un identifiant technique.
5. **Groupes de contacts** : on ne peut pas écrire à un groupe, alors que le web l'annonce (« pour écrire à plusieurs »). Sur le web, on ne peut pas y ajouter un contact.
6. **Contacts récents** (web, mobile) : la vue « Récents » est toujours vide, et le tri « Dernière utilisation » est sans effet, car la date n'est jamais écrite.
7. **Recherche de contacts** (web) : le champ annonce la spécialité, qui n'est pas cherchée.
8. **Recherche dans le journal** (web) : le champ annonce « erreur », qui n'est pas cherchée.
9. **Contacts** (web) : un enregistrement, un favori ou un import en échec peut ne rien afficher. Le médecin croit la fiche enregistrée.
10. **Signatures et modèles** (web) : sans nom, « Enregistrer » ne fait rien et ne dit rien.
11. **Contacts** : le mobile exige une adresse MSSanté pour enregistrer, le web non.
12. **Import vCard** (web) : un fichier trop gros est dit « invalide ou illisible ».
13. **Recherche** (mobile) : 50 résultats au plus, sans le dire. Un message peut paraître absent.
14. **« Aujourd'hui »** : dernières 24 heures sur le web, depuis minuit sur le mobile.
15. **Recherches récentes** : communes à toutes les personnes de la boîte ; un délégataire voit ce que le titulaire a cherché.
16. **Envois en attente** (web) : « Annuler » est immédiat, sans confirmation.
17. **Envois en attente** (mobile) : une panne de la messagerie est présentée comme une panne d'authentification.
18. **Rédaction** (mobile) : un enregistrement automatique en échec n'est pas signalé ; une adresse mal écrite n'est pas bloquée ; l'opposition venant d'un professionnel n'est qu'un bandeau.
19. **Rédaction** (mobile) : un message envoyé depuis un brouillon ne porte pas le nom affiché à l'envoi.
20. **Messages en anglais** : plusieurs refus du serveur (règles d'envoi, modèles par défaut).
21. **Réglages** (web) : « Densité d'affichage », « Son des notifications » et « Filtre de la boîte de réception » s'enregistrent sans rien changer sur le web (connu à la rédaction de la task).

Ajoutés par la relecture indépendante :

22. **Traçabilité** (web, mobile) : ouvrir un message déjà lu ne laisse aucune trace. Le journal ne dit pas tous ceux qui ont lu (à rapprocher de la règle 14 de `CLAUDE.md`).
23. **Accès suspendu** (mobile) : « Se connecter avec Pro Santé Connect » mène à un écran d'échec d'authentification. Sur le web, un écran intermédiaire dit à tort qu'aucune messagerie n'est rattachée.
24. **Rédaction** (web) : passer à une autre page de l'application perd le texte non enregistré, sans question. La corbeille de la liste supprime un brouillon sans confirmation.
25. **Rédaction** (mobile) : la croix perd destinataires, objet et pièces jointes si aucun texte n'est écrit.
26. **Photos** : la position géographique reste dans une photo jointe par « Choisir un fichier » (mobile) ou « Joindre » (web).
27. **Assistant IA** : le texte du message n'est pas transmis à l'assistant quand un document médical est présent. Une réponse peut omettre ce que le confrère a écrit.
28. **Modèles** (web) : une variable de patient sans patient laisse un blanc, sans avertissement.
29. **Import de contacts** : une adresse partagée fusionne deux personnes (vCard), ou transforme une fiche de cabinet en praticien (annuaire, mobile). L'export vCard contient l'INS des patients, dans leur adresse.
30. **Conversation** : avec plusieurs destinataires, « distribué » et « lu » valent dès qu'un seul a répondu. Une réponse en échec disparaît en quittant la conversation.
31. **Annuler et remplacer** (web) : si la préparation échoue, une simple réponse s'ouvre sans le dire.
32. **Identité du patient** (web, mobile) : si la vérification ne répond pas, l'envoi continue sans prévenir ; le blocage « INS non qualifiée » ne contrôle que la forme du numéro.
33. **Contacts** (mobile) : la recherche ignore le RPPS. **Recherche** (mobile) : une recherche partielle n'est pas signalée.
34. **Images placées dans le texte** d'un message : aucun code trouvé pour les afficher. Lu dans le code, à confirmer à l'écran.
35. **Import Weda** : dans un message reconnu comme biologie, aucun autre document ne peut être importé.
36. **Réponse à un patient en conversation** (web, mobile) : aucun contrôle du numéro ni de l'identité, contrairement à la rédaction. Seule l'opposition vers Mon Espace Santé est vérifiée, par le serveur. Risque d'envoi à la mauvaise personne.
37. **Conversation** (web) : ouvrir « Vue email », « Lire le message complet » ou un document efface la réponse en cours d'écriture, sans prévenir.
38. **Conversation** : quand le message cité n'est pas disponible, le web affiche seulement « Erreur lors de l'envoi du message ». Sur les deux applications, « Réessayer » ignore la case décochée depuis : la réponse échoue encore.

### Reprise 1 après /review

- Les 26 bloquants B1 à B26 et les suggestions portant sur une phrase de fiche sont corrigés, fiche par fiche, dans le commit « corriger les fiches après relecture indépendante ».
- Preuve rouge : sans objet (texte seul). Chaque correction s'appuie sur le `fichier:ligne` donné par le relecteur ; les messages du serveur et le critère de biologie ont été relus dans le code avant correction.
- `couverture.json` : 5 messages du serveur jamais affichés sont écartés avec leur raison, une mise à l'écart fausse est retirée (« Utilisateur »), 3 rattachements sont complétés.
- Questions d'essai : 7 réponses attendues ou questions corrigées.
- Prévention : 4 consignes de plus dans `conventions/aide.md` (message suivi jusqu'à l'écran, trace et son émission, complète ou remplace, état de plusieurs destinataires).
- Vérifié : 26 tests `HelpSheet` verts, `aide.py check` sans fiche périmée, couverture sans manque dans les neuf domaines.

### Synchronisation 1

- **api-mail**
  - tête avant fusion : `8666d693f5ec55762f8d5f8532f5d88b45956f10`
  - base avant fusion : `2f2d51687cb60ace1eac6c392c838a4659f1b98e`
  - fusion : `26b0a3300495ffabfa4830342ec0aec209c31cdd`
  - `docs/aide/reglages.md`, trois endroits : scénarios et fiches liées des deux côtés ; notifications selon task-635 (la biologie anormale prévient), avec les libellés exacts de task-633.
- **plan de contrôle** (branche de la PR Forge #5)
  - tête avant fusion : `9d7e1ac5b036a25011360bd6316b7d594396fb19`
  - base avant fusion : `baece9bc6448587ac9fe0c567c8667f21ab6a720`
  - fusion : `c889f8343dfa69746d03079c16960d4636b2949a`
  - `conventions/aide.md` : consignes des deux côtés gardées.
- **Retouches après la fusion** (commits à part, api-mail `84014060`, Forge `00daeb73`) :
  - **Conflit que git ne voit pas** : task-632 et task-633 avaient chacune une fiche sur la conversation, pour les six mêmes scénarios. `vue-conversation.md` est fondue dans `conversation.md` (règle 1 : un sujet par fiche). Repris de la 633, relus dans le code des deux clients : texte non enregistré, réponse en échec qui disparaît, citation indisponible hors ligne, 50 messages du dossier patient, sens de « distribué » et « lu à ». Écarté : « Voir en conversation » comme nom du bouton web, qui affiche « Conversation ».
  - `liste-des-messages.md` : relue contre E2E-LIVE-001 v2. Sur le mobile, une biologie signalée apparaît même si les avis de nouveaux messages sont coupés (`inbox.page.ts`, `NotificationPreferencesFilter`).
  - `couverture.json` et questions d'essai : renvoient à `conversation`.
- **Validation** (fiches seules, task-631 R6) : build 0 erreur, 26 tests `HelpSheet` verts, 25 tests de l'outil d'aide verts, 43 fiches à jour, 0 manque dans tous les domaines. Pas de marqueur vert : suite complète non jouée.
- La livraison compte donc 19 fiches nouvelles et 3 complétées (`reglages`, `conversation`, `liste-des-messages`).

### Reprise 2 après la revue de la synchronisation

- B1 à B5 et toutes les suggestions corrigés, dans sept fiches : `conversation`, `liste-des-messages`, `ecrire-a-un-patient`, `repondre-et-transferer`, `rattacher-et-changer-de-boite`, `rechercher-un-message`, `message-lire`.
- Preuve rouge : sans objet (texte seul). Le code cité par les relecteurs a été relu avant correction (`SendAndArchiveAsync`, `sendErrorMessage`, `retry` des deux clients, `RequireContent`, `mail-ring-panel`, `mail-outage-notifier`).
- Défauts 36 à 38 ajoutés à la liste du PO ; le 36 (aucun contrôle d'identité en réponse à un patient) est le plus sérieux.
- Prévention : deux consignes passent à 2 occurrences (`message-suivi-jusqu-a-l-ecran`, `avertissement-retire-trop-tot`) ; `deux-fiches-un-sujet` demande aussi de comparer les fiches voisines après une fusion. 5 questions d'essai de plus (89).

### Reprise 3 après la validation finale

- B6 et les deux précisions corrigés. Preuve rouge : sans objet (texte seul).
- Prévention : consigne `conseil-qui-detruit` dans `conventions/aide.md`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteurs : quatre agents `reviewer` indépendants, un par groupe de fiches, au moins 5 affirmations attaquées par fiche. SHA relu : api-mail `2fdd80ca`.
Contrat : api-mcp, client-mobile, client-angular, aucun impact. Aide : fiche mise à jour (21 fiches). Règle 1b : sans objet.
Serena : utilisé (1 recherche, groupe 1), sinon git grep et lecture directe.

#### À corriger par la reprise

Bloquants :
- **B1** ecrire-a-un-patient : « INS non qualifiée » veut dire numéro invalide dans l'adresse, pas identité à qualifier.
- **B2** ecrire-a-un-patient : la seconde opposition vient du patient, pour l'envoi entre professionnels.
- **B3** ecrire-et-envoyer : la position n'est pas retirée avec « Choisir un fichier », ni sur le web.
- **B4** brouillons : la croix du mobile ne garde rien si aucun texte n'est écrit.
- **B5** annuler-et-remplacer : il faut un document structuré, pas un simple PDF.
- **B6** dossier-weda : une biologie reçue en PDF s'importe à la main.
- **B7** assistant-ia : il ne lit ni les pièces ordinaires, ni le texte du message quand un document médical est présent.
- **B8** contacts : l'import vCard remplace les valeurs et fusionne deux personnes qui partagent une adresse.
- **B9** annuaire-sante : l'import remplace des valeurs du contact existant.
- **B10** contacts : le mobile ne cherche pas par RPPS.
- **B11, B12** journal-d-audit, boite-partagee : ouvrir un message déjà lu n'est pas tracé.
- **B13** journal-d-audit : l'historique d'un message est borné à 3 mois et 100 traces.
- **B14** journal-d-audit (et question d'essai) : « Utilisateur » porte l'adresse de la boîte.
- **B15** rattacher : « Basculer dessus maintenant » n'apparaît pas après « Rattacher » d'une boîte détachée.
- **B16** boite-partagee : les trois messages de panne existent aussi sur le web.
- **B17** boite-partagee : sur le mobile, le bouton Pro Santé Connect mène à un écran d'échec.
- **B18** vue-conversation : un état vaut pour au moins un destinataire, pas pour tous.
- **B19** envois-en-attente : « Annuler » sur un message « Peut-être parti ».
- **B20** envois-en-attente : « Réessayer » recharge la liste.
- **B21** modeles : sans patient, la variable laisse un blanc.
- **B22** modeles : « Améliorer » et « Reformuler » remplacent aussitôt.
- **B23 à B26** erreurs-et-securite : trois messages mal expliqués, images intégrées non affichées.

Suggestions reprises dans le même passage : celles des quatre relecteurs qui portent sur une phrase de fiche, une question d'essai ou une règle de couverture.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- Relecteurs : deux agents `reviewer` indépendants, sur le diff de la reprise (`2fdd80ca..7bf49bd2`) puis sur les constats B1 à B26 : tous corrigés, aucun bloquant.
- approved at : api-mail `7bf49bd2`.
- 9 suggestions d'une phrase, appliquées ensuite dans un commit séparé, à relire par la validation finale.
- Contrat : api-mcp, client-mobile, client-angular, aucun impact. Aide : fiche mise à jour (21 fiches). Règle 1b : sans objet, aucun comportement modifié.
- Serena : utilisé (3 recherches), sinon git grep et lecture directe.

## Sonar log

/sonar skipped : aucun fichier analysé par Sonar. api-mail n'est changé que sous `docs/aide/`. Même skip après la synchronisation 1.

## Mutation log

Sautée : aucun fichier de production modifié. Même skip après la synchronisation 1.

## Lint log

/lint-angular et /lint-mobile skipped : client-angular et client-mobile non touchés. Même skip après la synchronisation 1.

## E2E log

**E2E : skipped** : aucune voie touchée. api-mail n'est changé que sous `docs/aide/` (task-631, R6). Même skip après la synchronisation 1.

### Passage 3 (validation finale) — APPROVED

- Build d'api-mail : 0 erreur ; tests `HelpSheet` : 26 sur 26. Suite complète non jouée (`docs/aide/` seulement, task-631 R6).
- Relecteur : `reviewer`, sur `7bf49bd2..6287509a` (neuf phrases) : aucun bloquant.
- Après cette relecture, deux phrases précisées (`8666d693`) : destinataires d'une réponse en conversation (`ConversationParticipants`), brouillon sans texte. Vérifiées dans le code, sans nouveau relecteur ; dit dans la PR.
- DoD : tenue. La couverture à 0 manque vaut avec les règles de la PR du plan de contrôle.
- Serena : non utilisé pour ce passage (aucun code).

### Passage 4 (synchronisation, conflit constaté avant le merge) — CHANGES REQUESTED

Demande humaine du 2026-12-29 : rattraper `develop` avant le merge. Aucun défaut du code de la task.

- **api-mail** (PR #464) : conflit sur `docs/aide/reglages.md`. `develop` a apporté `e3ef746c` (task-632, 21 fiches), `05af298b` (task-635, la biologie anormale prévient), `b4496f21` (task-636, « sans anomalie ») et `73845fe9` (#456, plafond IMAP du banc).
- **plan de contrôle** (PR Forge #5) : conflit sur `conventions/aide.md`. `develop` a apporté deux consignes au même endroit (task-632 et task-636).

### Passage 5 (revue de la synchronisation) — CHANGES REQUESTED

- Relecteurs : deux agents `reviewer`, l'un sur la résolution et les retouches, l'autre sur les contradictions entre les 43 fiches réunies par la fusion.
- La fusion elle-même est propre : `reglages.md`, `conventions/aide.md` et `couverture.json` n'ont rien perdu.
- Contrat : api-mcp, client-mobile, client-angular, aucun impact. Aide : `check` sans fiche périmée. Règle 1b : sans objet.
- Serena : utilisé (8 recherches), sinon git grep et lecture directe.

#### À corriger par la reprise

Bloquants :
- **B1** conversation : « vérifiez les envoyés avant de recommencer » peut faire envoyer deux fois ; un envoi incertain n'est pas rangé dans Envoyés.
- **B2** conversation : les messages « cité indisponible » n'existent que sur le mobile, et « Réessayer » garde la case cochée.
- **B3** conversation : sur le web, le texte est aussi perdu par « Vue email », « Lire le message complet », un document ouvert, un autre dossier.
- **B4** liste-des-messages : une biologie signalée n'apparaît seule que si le message a moins de 10 minutes et si son dossier est affiché.
- **B5** ecrire-a-un-patient : les contrôles avant envoi n'existent pas dans la vue en conversation.

Suggestions reprises dans le même passage : documents proposés (50 messages avec document), « prêt à partir », icône du texte replié, opposition entre professionnels, pannes affichées aussi sur le mobile, bandeau « répondu », nom à l'envoi, sous-dossiers absents de la recherche, « Adresse d'accusé de lecture invalide », questions d'essai.

#### Arbitrage humain

Aucun.

### Passage 6 (revue anticipée) — APPROVED

- Relecteur : un agent `reviewer`, sur la reprise 2 : B1 à B5 corrigés, aucun bloquant, aucune récidive.
- approved at : api-mail `26ef092b7064ef9d5734ec3c3d1634502e3b3605`, plan de contrôle `604ef2b9fd1a5bd1b9a2115aa669a4b86615763f`.
- 6 suggestions d'une phrase, appliquées ensuite dans un commit séparé, à relire par la validation finale.
- Contrat : api-mcp, client-mobile, client-angular, aucun impact. Aide : fiche mise à jour. Règle 1b : sans objet.
- Serena : utilisé (2 recherches), sinon git grep et lecture directe.

### Passage 7 (validation finale) — CHANGES REQUESTED

- Relecteur : un agent `reviewer`, sur `26ef092b..7edbb88b` (les phrases ajoutées après l'approbation).

#### À corriger par la reprise

- **B6** conversation : « Reconnectez-vous, puis choisissez « Réessayer » » fait perdre la réponse sur le mobile, car il faut quitter la conversation pour se reconnecter.
- Deux précisions : erreurs-et-securite (« l'absence du message »), repondre-et-transferer (« Boucle fermée : résolu. »).

#### Arbitrage humain

Aucun.

### Passage 8 (validation finale) — APPROVED

- Build d'api-mail : 0 erreur ; tests `HelpSheet` : 26 sur 26. Suite complète non jouée (`docs/aide/` seulement, task-631 R6).
- approved at : api-mail `a7d97d24e620f932d86109ab8b18b53ab78bec7c`. Le relecteur a confirmé B6 et les deux précisions, sans nouveau constat.
- Plan de contrôle `968d326c` : fusion de `origin/develop` sans conflit et une consigne ajoutée (`conseil-qui-detruit`), sans relecteur.
- `/sonar`, `/mutation`, lint et `/e2e` : sautés une fois après l'approbation du passage 6 ; la reprise 3 ne change que trois phrases de fiches, ils restent sans objet.
- Fiches : 43 à jour, 0 manque dans tous les domaines, avec les règles de la PR du plan de contrôle.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/464 — awaiting-human-merge
- plan de contrôle (HealthPlatform.Forge) : https://github.com/codengine-technologies/HealthPlatform.Forge/pull/5 — awaiting-human-merge, à merger avec la précédente

## Merged

- **2026-12-29**, sur `/merge 633 --i-tested` de l'humain.
- `api-mail` : `d02350cfce16a6e5197a47879801ffe159bb4479` (PR #464, squash).
- plan de contrôle (`HealthPlatform.Forge`) : `8dfa926b208cfd43fb82d59d5bad94ab740fd887` (PR #5, squash).
- Branches distantes et locales supprimées. Aucune branche staging.
- CI de `develop` verte : api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52613531383 (compilation, sans les tests). Le plan de contrôle n'a pas de CI.
- Contrôle sur `develop` assemblé : 43 fiches à jour, 0 manque (1571 couverts, 411 écartés), 25/25 tests de l'outil d'aide.
- Nuit e2e du 2026-12-29 verte (avant ce merge).
- **Reste ouvert** : 38 défauts du produit non corrigés, `Docs/audits/aide-ia/defauts-task-633.md`. Le n° 36 (réponse à un patient en vue conversation, sans contrôle du numéro ni de l'identité) est à traiter en premier.
