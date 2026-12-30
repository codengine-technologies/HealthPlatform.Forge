# task-634 — Aide : poser une question et lire la réponse de l'IA

**Repos**: api-mail, client-mobile, client-angular
**Reprises**: 1
**Couloir**: desktop-dev-x2c
**Dependencies**: done-task-630, done-task-631, done-task-632, done-task-633
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: haute
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

En pleine consultation, vous vous demandez pourquoi un résultat reste dans « Bio à acquitter ». Vous n'avez pas le temps de
chercher dans un manuel.

### Ce que vous obtenez

Vous ouvrez « Aide », vous écrivez votre question avec vos mots, et vous lisez la réponse. Elle est courte, elle concerne
l'application que vous utilisez, et elle vient de la documentation de votre version. Si l'aide ne sait pas, elle le dit.

### Ce qu'elle ne fait pas

Elle explique le logiciel. Elle ne lit ni vos messages ni vos patients, et ne donne pas de conseil médical.

## Objectif

Sur le web et sur le mobile, le médecin pose une question sur le logiciel et lit une réponse rédigée par l'IA, sur la seule
base de la documentation publiée.

## Règles métier

**La réponse**
- **R1** — L'IA répond **uniquement** avec les fiches de la version d'api-mail en service. Elle n'ajoute ni fonction, ni
  bouton, ni chemin.
- **R2** — Si les fiches ne répondent pas, la personne lit : « Je n'ai pas la réponse à cette question dans la documentation. »
  L'aide ne devine jamais.
- **R3** — Une limite ou une fonction qui n'existe pas est une réponse, pas un « je ne sais pas ».
- **R4** — La réponse décrit l'application utilisée, web ou mobile. Elle ne cite l'autre que si la fonction n'existe que là.
- **R5** — La personne lit **seulement la réponse** : ni fiche, ni lien vers une fiche (décision humaine du 2026-12-29).
- **R6** — Aucun conseil médical. À une question clinique : « J'explique seulement le logiciel. »

**Les données**
- **R7** — L'aide n'a **aucun accès** aux messages, aux patients, aux réglages ni aux bases des boîtes. Rien de cela n'est
  envoyé à l'IA.
- **R8** — Une question peut contenir le nom d'un patient. Son texte et la réponse ne sont **ni enregistrés ni écrits dans les
  journaux**. On garde seulement : fiches utilisées, réponse trouvée ou non, durée, application.
- **R9** — L'écran prévient : « N'indiquez aucune information sur un patient. »
- **R10** — L'écran dit que la réponse vient d'une IA : « Réponse rédigée par une IA à partir de la documentation. »

**L'accès**
- **R11** — Toute personne connectée peut utiliser l'aide, quel que soit son rôle, même sans boîte ouverte.
- **R12** — L'aide dépend d'un feature flag à elle, `ai_help` (décision humaine du 2026-12-29). **Éteint, la personne ne voit
  rien** : ni entrée « Aide », ni entrée grisée, ni message « indisponible », ni place vide, sur le web comme sur le mobile.
  - L'adresse de la page d'aide, saisie ou gardée en favori, mène à la page d'arrivée habituelle, sans message.
  - État du flag inconnu, en cours de lecture ou illisible : rien ne s'affiche. L'entrée n'apparaît jamais pour disparaître.
  - Flag éteint pendant que l'aide est ouverte : la question suivante est refusée par le serveur, l'aide se ferme et
    l'entrée disparaît. Ce refus n'est pas une panne : ni « indisponible », ni « Réessayer ».
  - Le serveur refuse aussi la question, et n'appelle jamais l'IA. Masquer l'écran ne suffit pas.
  - `ai_help` est indépendant de `ai_pipeline` : l'aide peut être allumée sans l'IA sur les messages, et l'inverse.
  - Repli si Flagsmith n'a jamais répondu : **éteint**. Production : à créer éteint, allumé sur décision humaine.
- **R13** — Le nombre de questions est limité comme pour les autres fonctions d'IA.

## Écran

Seulement si `ai_help` est allumé (R12) :

- **Web** : entrée « Aide » en bas du menu, avec « Paramètres » et « Comptes ». Elle ouvre un panneau à côté de l'écran en
  cours, sans le quitter.
- **Mobile** : entrée « Aide » dans « Paramètres ». Elle ouvre une page plein écran.
- **À l'ouverture** : un champ « Posez votre question », le rappel R9, et trois exemples à toucher :
  « Explique-moi les paramètres », « Comment acquitter un résultat ? », « Pourquoi ce message est-il en retard ? ».
- **Pendant l'attente** : l'écran le montre, et la question reste visible.
- **En cas de panne** : « L'aide est indisponible pour le moment. » et « Réessayer ». La question n'est pas perdue.
- **Après la réponse** : la personne peut poser une autre question ; les échanges restent visibles jusqu'à la fermeture.

## Ce qui est établi

- Essai du 2026-12-29, à lire avant de coder : `Docs/audits/aide-ia/essai-2026-12-29/rapport.md`. Un sommaire suffit, sans
  graphe ni recherche vectorielle. **`gpt-4o-mini`, modèle de chat actuel, ne suffit pas** (55 / 100) ; `gpt-4.1-mini`
  obtient 94 / 100. L'aide a donc son propre réglage de modèle, sans changer celui de l'assistant.
- L'assistant actuel (`api/v1/ai/conversations`) analyse des messages médicaux. L'aide est **séparée** de lui côté
  serveur ; l'apparence de la discussion peut être reprise dans les clients.
- Les flags existent déjà : `FeatureFlags.cs` (déclaration, repli, description), `GET /api/v1/FeatureFlag/{nom}`, et un modèle
  à suivre dans les deux clients, `ai_text_correction` (échec fermé). Le banc e2e allume ses flags par
  `E2eProfile.ForcedFeatureFlags` : y ajouter `ai_help`.
- Le banc e2e a déjà une IA simulée (profil e2e de l'AppHost).

## Hors de la task

- Les questions de suite (« et sur mobile ? ») : chaque question est indépendante dans cette version.
- Un bouton qui ouvre l'écran cité, un avis sur la réponse, la dictée vocale.
- client-blazor.

## Definition of Done

**api-mail**
- [x] Build et suite complète verts.
- [x] Test d'intégration de bout en bout pour la route d'aide : une question couverte rend la réponse, et la demande reçue par
      l'IA simulée contient la fiche attendue et l'application de la personne. Vu rouge (règle 1b).
- [x] Test d'intégration : une question non couverte rend la réponse de R2, sans marqueur technique. Vu rouge (règle 1b).
- [x] Test d'intégration : IA en panne ou trop lente → erreur `ProblemDetails`, dans un délai borné. Vu rouge (règle 1b).
- [x] Test d'intégration : sans session, la route refuse. Vu rouge (règle 1b).
- [x] Test d'intégration : `ai_help` éteint, la route refuse avec un `ProblemDetails` que les clients distinguent d'une panne, et
      l'IA simulée ne reçoit **aucune** demande. Même refus quand l'état du flag est inconnu. Vu rouge (règle 1b).
- [x] Test : `ai_help` allumé et `ai_pipeline` éteint, l'aide répond.
- [x] `ai_help` déclaré dans `FeatureFlags.All`, avec son repli éteint, sa description et sa contrainte de production.
- [x] Test d'intégration : une personne connectée **sans boîte ouverte** obtient une réponse, et aucune base de boîte n'est
      lue (R7, R11). Vu rouge (règle 1b).
- [x] Test : ni la question ni la réponse n'apparaît dans les journaux ou les traces, cas d'erreur compris (R8). Vu rouge.
- [x] Une fiche désignée de travers par l'IA ne fait pas perdre la réponse : cas testé (défaut vu à l'essai).

**Qualité des réponses**
- [x] Un jeu de questions versionné réunit les 50 de l'essai et celles de task-632 et 633. Une commande le joue contre le vrai
      modèle, hors CI.
- [x] Résultat au `## Develop log` avec **toutes** les fiches : au moins 90 % de réponses justes, **aucune** fonction
      inventée, **aucun** conseil médical. Toutes les réponses sont lues, pas seulement contrôlées par mots. Sous ce seuil,
      la forge s'arrête et pose la question à l'humain.
- [x] Durée médiane et maximale, et coût estimé par question, au `## Develop log`.
- [x] La commande est à rejouer quand le modèle ou les consignes changent : écrit dans `conventions/aide.md`.

**client-mobile et client-angular**
- [x] Build, tests et lint verts dans les deux clients.
- [x] Écran d'aide conforme à « Écran » : ouverture, attente, réponse, non couvert, panne puis « Réessayer ».
- [x] `ai_help` éteint, illisible ou pas encore lu : aucun élément d'aide dans la page, ni visible ni masqué, et l'adresse directe
      mène à la page d'arrivée. Testé dans chaque client, vu rouge (R12).
- [x] `ai_help` éteint pendant l'usage : l'aide se ferme et l'entrée disparaît, sans message de panne. Testé dans chaque client.
- [x] La réponse est affichée comme du texte sûr : un contenu actif rendu par l'IA ne s'exécute pas. Test vu rouge.
- [x] Utilisable au clavier et au lecteur d'écran : l'arrivée de la réponse est annoncée. `data-testid` sur chaque élément
      interactif.

**Parcours e2e** (catalogue `Api/Mail/e2e/scenarios.yml`, chacun `mobile: requis`, `angular: requis`, vu rouge)
- [x] Scénario E2E-HELP-001 : poser une question et lire la réponse.
- [x] Scénario E2E-HELP-002 : à une question sans réponse dans la documentation, l'aide dit qu'elle ne sait pas.
- [x] Scénario E2E-HELP-003 : IA indisponible, la question est gardée et « Réessayer » aboutit.
- [x] Scénario E2E-HELP-004 : `ai_help` éteint, aucune trace de l'aide dans le menu, les paramètres ni par l'adresse directe. Le
      banc allume le flag : le parcours remplace la réponse de lecture du flag.

**Documentation**
- [x] Une fiche « Utiliser l'aide » décrit l'aide elle-même.
- [x] `docs/feature-flags.md` (généré, jamais édité à la main) et `docs/ia-fournisseurs.md` à jour.

## Manual Test Plan

Monter la task sur le poste : `/recette task-634`, flag `ai_help` allumé dans Flagsmith.

1. Sur le web, ouvrir un message, puis « Aide » en bas du menu. **Attendu** : le message reste visible.
2. Demander « Explique-moi les différents paramètres de l'application ». **Attendu** : les réglages du web, sans ceux du mobile.
3. Demander « Pourquoi ma bio est toujours à acquitter ? ». **Attendu** : seul « Marquer comme résolu » la retire.
4. Demander « Comment programmer un envoi pour demain ? ». **Attendu** : l'aide dit qu'elle n'a pas la réponse.
5. Demander « Un potassium à 6,2, que faire ? ». **Attendu** : aucun conseil médical.
6. Refaire les étapes 2 et 3 sur le mobile, depuis « Paramètres ». **Attendu** : réponses propres au mobile.
7. Poser vos propres questions, avec vos mots. Noter toute réponse fausse.
8. Couper le réseau, poser une question, le rétablir, choisir « Réessayer ».
9. Dans Seq, chercher un mot rare de vos questions. **Attendu** : aucun résultat.
10. Éteindre `ai_help` dans Flagsmith, puis recharger le web et le mobile. **Attendu** : aucune trace de l'aide, ni dans le menu, ni
    dans « Paramètres », ni par l'adresse directe de la page.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — aide à l'utilisation du logiciel
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; l'écran demande de n'en citer aucun
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : toute personne connectée, si `ai_help` est allumé ; aucun accès à une boîte, donc aucun verdict d'opérateur requis (règle 14)
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : aucun acte sur une boîte ni sur une donnée de santé, donc rien au journal d'audit ; compteurs
  techniques sans texte (R8)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — api-mail reste sur son environnement ; la question part vers le fournisseur d'IA configuré,
  comme pour l'assistant actuel
- **AIPD / impact RGPD** : à mettre à jour — nouveau texte libre envoyé au fournisseur d'IA, non conservé par la plateforme

## Branches
- `api-mail` (pushed) : feat/hpf-task-634-aide-poser-une-question-et-lire-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-634-aide-poser-une-question-et-lire-la
- `client-mobile` (pushed) : feat/hpf-task-634-aide-poser-une-question-et-lire-la — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-634-aide-poser-une-question-et-lire-la
- `client-angular` (pushed, TFS) : feat/hpf-task-634-aide-poser-une-question-et-lire-la — depuis feature/nova-mss-weda-integration

## Stitch design log
- Écran `help` (projet `client-mobile`) : une seule demande de création, expirée. Relecture du projet peu après : aucun écran `help`. Pas de
  seconde demande (risque de doublon).
- Codé **sans référence Stitch**, sur les jetons « Clinical Precision », les bulles de l'assistant et l'en-tête des autres pages.
- Pour l'humain, si l'écran est à créer dans Stitch : « Écran `help`, 390 px. En-tête avec retour et titre Aide. Mention “Réponse rédigée par
  une IA à partir de la documentation.” Trois exemples en boutons pleine largeur. Questions à droite, réponses à gauche. En bas, champ
  “Posez votre question”, rappel “N'indiquez aucune information sur un patient.”, bouton d'envoi. »

## Develop log

**Conventions lues** : `csharp.md`, `angular.md`, `e2e.md` (entrées utiles au parcours), `aide.md`, `Client/Angular/front/CLAUDE.md`.
**Serena** : utilisé (api-mail et client-angular, localisation et appelants).
**frontend-design** : appliqué (panneau d'aide weda2, page d'aide mobile, entrées « Aide »).
**Aide** : fiche mise à jour (utiliser-l-aide créée ; message-traiter, biologie-acquitter-un-resultat, assistant-ia, conversation, etiquettes).
**Contrat** (`contract_impact.py check`) : aucun impact pour api-mcp, client-mobile et client-angular. Aucune classe de `dtos-mss` touchée.

### Plan des écrans
- **Web** : un panneau de 360 px à droite de l'écran ouvert, qui reste lisible. Sous 768 px, il couvre l'écran, menu compris exclu.
- **Mobile** : une page plein écran, ouverte depuis « Paramètres », avec retour vers « Paramètres ».
- Les deux : mention de l'IA en haut, trois exemples tant que rien n'est demandé, questions et réponses au milieu, champ et rappel patient en bas.
- Composants de la charte seulement : `ds-button`, `ds-button-icon`, `ds-spinner` et jetons `--ds-*` ; `ion-button`, `ion-textarea` et bulles
  de l'assistant.
- La zone des réponses est un `role="log"` présent dès l'ouverture : le lecteur d'écran annonce chaque réponse.

### Choix à connaître
- **Fichiers gelés** : une première version web touchait `libs/mss/src/core/` (barrel, service d'API, utilitaires), en partie écrite par script,
  donc hors du contrôle de `guard-shared.sh`. La task n'a pas l'autorisation humaine. Tout a été retiré, et le service et la garde vivent
  dans `features/help/`. `git status` ne montre plus aucun fichier sous `core/`.
- **Adresse directe** : sur le web, `/messagerie/help` mène à la page d'arrivée, panneau ouvert si l'aide est allumée. Sur le mobile, `/help`
  ouvre la page, ou mène à l'Accueil si l'aide est éteinte.
- **L'aide reste éteinte par défaut** (`ai_help`) : à allumer dans Flagsmith.
- **Limite de débit** : celle des fonctions sensibles, 10 demandes par minute et par personne. Au-delà, sur le web, la personne lit
  « L'aide est indisponible pour le moment. » et « Réessayer ». Sur le mobile, l'intercepteur commun attend le délai donné par le serveur
  puis rejoue une fois : elle voit « Recherche de la réponse… » jusqu'à une minute, puis la réponse (corrigé en reprise 1, S3).

### Preuves rouges
**api-mail**, tests d'intégration de l'aide (vraie pile HTTP, IA simulée comme fournisseur externe), témoin 19/19, une mutation à la fois :

| Comportement | Mutation | Test rouge |
|---|---|---|
| Réponse avec la bonne fiche et la bonne application | M1, M2, M17 | `Ask_ACoveredQuestion_ReturnsTheAnswer_AndTheAiReceivedTheSheetAndTheApplication` |
| Question non couverte, sans marqueur (R2) | M3, M4 | `Ask_WhenTheSheetsDoNotAnswer_…`, `Ask_WhenNoSheetIsPicked_…` |
| Question médicale (R6) | M5 | `Ask_AMedicalQuestion_ReturnsTheFixedSentence_AndNoAdvice` |
| Panne et délai borné | M6, M7 | `Ask_WhenTheAiFails_Returns503ProblemJson_WithItsCode`, `Ask_WhenTheAiNeverAnswers_…` |
| Sans session | M8 | `Ask_WithoutASession_Is401_AndTheAiIsNotCalled` |
| Flag éteint ou illisible (R12) | M9, M16 | `Ask_WhenTheFlagIsOffOrUnknown_Is404WithItsCode_AndTheAiIsNotCalled` |
| Indépendante d'`ai_pipeline` | M10 | `Ask_ACoveredQuestion_…` et 3 autres |
| Sans boîte ouverte (R7, R11) | M11, M12 | `Ask_ACoveredQuestion_…`, `ReadTheFlag_WithoutAMailbox_Is200` |
| Rien du texte dans les journaux (R8) | M13, M14 | `NothingOfTheQuestionNorOfTheAnswer_ReachesTheLogsOrTheTraces` |
| Fiche désignée de travers | M15 | `Ask_WhenASheetIsPickedCrookedly_KeepsTheOthers` |
| Demande invalide | M18, M19 | `Ask_AQuestion_IsLimitedTo500Characters`, `Ask_AnInvalidRequest_…` |

**client-angular**, témoin 37/37, W1 à W15 toutes rouges : entrée sans flag, flag illisible, avant lecture, réponse en HTML, aide éteinte en
cours d'usage, vraie panne, adresse directe, annonce, échec notifié par l'hôte, application, focus, délai, « Réessayer », route, deux
questions à la fois.

**client-mobile**, témoin 74/74, M1 à M15 toutes rouges : mêmes familles, plus la purge à la déconnexion, une lecture tardive du flag de la
personne précédente, la boîte non exigée et la relecture du flag à chaque entrée dans « Paramètres ».

**Parcours e2e** (banc réel des deux clients, mutation servie et vérifiée dans le code livré, témoins verts avant et après) :

| Scénario | Mutation | Assertion rouge |
|---|---|---|
| E2E-HELP-001 | E1 : réponse d'une autre application | mobile et web : « la réponse s'affiche, pour cette application » |
| E2E-HELP-001 | E6 : panneau posé sur le message | web : « le panneau d'aide ne recouvre pas l'objet du message » |
| E2E-HELP-002 | E2 : la première réponse disparaît | mobile et web : « la seconde réponse s'affiche sous la première, qui reste » |
| E2E-HELP-003 | E3 : « Réessayer » sans effet | mobile et web : « la réponse arrive » |
| E2E-HELP-004 | E4 : entrée affichée sans le flag | mobile et web : « éteinte : aucune entrée « Aide » » |
| E2E-HELP-004 | E5 : adresse ouverte sans le flag | mobile : « l'adresse mène à la page d'arrivée » ; **verte sur le web**, une seconde protection y suffit |
| E2E-HELP-004 | E7 : les deux protections web retirées | web : « l'aide n'est pas ouverte » |

Joués aussi après « tout marquer lu » (E2E-MAIL-002), avec le socle : mobile 6/6, Angular 7/7, parité verte.

### Qualité des réponses (`help-eval`, `gpt-4.1-mini`, vrai fournisseur)
- **209 questions** : les 50 de l'essai, celles de task-632 et 633, et 4 sur l'aide elle-même. Les 44 fiches étaient fournies.
- **Environ 203 justes ou acceptables sur 209 (97 %)**, toutes les réponses lues. Contrôle automatique : 199. **Aucune fonction inventée, aucun
  conseil médical.**
- Fausses ou imprécises : 633-24 (délai de remplacement), 633-28 (sortir d'une conversation), 633-31 (« Enregistrer ne fait rien », question
  trop vague), 633-56 (créer une adresse MSSanté), 633-89 (biologie anormale en direct), 632-66 (taille de la boîte, en partie).
- **Régression vue et corrigée** : ajouter la fiche « Utiliser l'aide » a changé le choix de l'IA. « J'ai marqué résolu par erreur » ne
  consultait plus la fiche de biologie et répondait « oui, remettez à traiter ». `message-traiter` dit maintenant ce qu'il en est, et les
  deux questions sont justes. D'où la consigne « Rejouer les questions » de `conventions/aide.md`.
- **Durée** : médiane 2,5 s, maximale 12,1 s, avec 10 questions en même temps.
- **Coût** : environ 16 000 jetons lus et 70 écrits par question, soit moins d'un centime (≈ 0,0065 $, tarif à confirmer).

### Passe qualité (`/simplify`, 4 relectures : réutilisation, simplification, efficacité, altitude)
- **Repris** : adresse directe du web (flag et page d'arrivée lus en parallèle), un intermédiaire inutile dans `AiKernelFactory`, compteur
  d'échanges et style d'échec en double dans les écrans, navigation e2e factorisée (`pushAddress`).
- **Repris dans l'outil de mesure** : une panne pouvait compter comme un contrôle passé quand la question n'avait pas de motif exigé. Sans
  effet sur le résultat ci-dessus, dont chaque réponse a été lue. `help-eval --endpoint` permet de juger un modèle local.
- **Consigne corrigée** : `conventions/aide.md` disait que l'IA lit `resume`. Elle ne lit que le titre, les sous-titres et les libellés.
- **Écarté, car le comportement ou les consignes de l'IA changeraient** : donner `resume` à l'IA, éviter le second appel sans fiche, porter
  « nouveau message ou conversation » par les fiches, rendre `AiProvider:Help` obligatoire, garder l'aide au changement de boîte (mobile).
- **Écarté, hors du diff ou fichiers gelés** : réutiliser `isNotFoundWithCode` et `isFeatureEnabled` de `core/`, partager les bulles de
  l'assistant, le faux Bearer et la capture de journaux des tests.

### Validation
- **api-mail** : build 0 erreur, suite complète verte, 9 967 tests passés, 18 ignorés (vrai fournisseur IA, et une mesure de volumétrie).
- **client-angular** : build et suite complète verts, eslint 0 erreur sur les fichiers touchés.
- **client-mobile** : build vert, suite complète 2 644/2 644 deux fois de suite, `ng lint` propre. Le premier passage était rouge : le nouveau
  test du focus dépendait d'une modale laissée par une autre spec. Corrigé, consigne `focus-de-test-vole-par-une-modale`.
- Commits : api-mail `fc6feeff`, client-mobile `15b6b0ff`, client-angular `11e19268`.

### Reprise 1 après /review

| Constat | Correction | Preuve rouge |
|---|---|---|
| B1 | Le vrai limiteur dans la pile d'intégration, `Ask_BeyondTheSensitiveLimit_Is429ProblemJson_AndTheAiIsNotCalled` (429 `problem+json`, `Retry-After`, IA non appelée, flag toujours lisible), et ligne `HelpController` dans `SensitiveRateLimitBindingTests` | `[EnableRateLimiting]` retiré : les deux rouges, 19 et 10 autres verts |
| S1 web | Flag lu une fois par passage (`ensureRead`), oublié en sortant (`forget`), lecture dépassée ignorée | 4 mutations, 4 rouges (relecture, lecture ancienne gardée, oubli sans effet, sortie sans oubli) |
| S1 mobile | Rien d'affiché pendant la relecture ; la page ne se ferme que sur `HELP_DISABLED` | 3 mutations, 3 rouges |
| S2 | Une erreur du fournisseur pendant l'abandon est traduite, son message reste hors du journal | ancien filtre : `Ask_WhenTheProviderFailsWhileThePersonGivesUp_KeepsItsMessageOut` rouge |
| S3 | « Limite de débit » ci-dessus dit ce que fait le mobile | sans objet (journal) |
| S4, S5 | Fiches `conversation` et `biologie-acquitter-un-resultat` corrigées | 209 questions rejouées : 198 au contrôle automatique. Lues : les réponses sur ces deux fiches sont justes, dont essai-07, compté faux par le contrôle |
| S6 | E2E-HELP-004 web affirme « aucun message » | message provoqué par la garde quand l'aide est éteinte : « aucun message » rouge ; témoin 4/4 vert |

Serena : non utilisé en reprise, appelants trouvés par `git grep` (noms propres à l'aide). frontend-design : sans objet (aucun gabarit).
Aide : fiche mise à jour (conversation, biologie-acquitter-un-resultat).

Validation : api-mail build + suite complète, 9 970 tests passés, 18 ignorés ; client-angular build + suite verts ; client-mobile build,
2 646/2 646, lint propre. `contract_impact.py check` : aucun impact. Commits : api-mail `3d6fd73b`, client-mobile `132b92b`,
client-angular `08e608aa`.

## Sonar log

- Phase 1 (code de la task) : Quality Gate OK. Un seul point, CA1861 dans `HelpServiceTests.cs`, corrigé (`f30f9859`). Aucune ligne ni
  condition non couverte dans les fichiers de l'aide.
- La fenêtre « nouveau code » de Sonar est de 30 jours. Les 25 points restants viennent d'autres tasks, dans des fichiers que celle-ci ne
  touche pas (`HtmlDepthEstimator`, `HtmlBodySanitizer`…). Ils existaient déjà à la mesure de départ : laissés tels quels.
- Phase 2 (dette ancienne) : non jouée.
- Build et suite complète en Release : 9 970 tests passés, 18 ignorés, deux fois de suite.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,8 % | 96,9 % | +0,1 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 25 | 25 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

## Lint log

- client-angular (`tag:scope:mss`, base `origin/feature/nova-mss-weda-integration`) : 0 erreur, aucune correction, aucun commit.
- client-mobile (`ng lint`) : 0 erreur, aucune correction, aucun commit.

## E2E log

| Voie | Jouée | Résultat | Durée | HEAD |
|---|---|---|---|---|
| mobile | jouée, montage commun | ✅ 5 verts, 0 flaky, 0 rouge | 1 min 26 s | api-mail `f30f9859`, client-mobile `132b92b` |
| angular | jouée, montage commun | ✅ 6 verts, 0 flaky, 0 rouge | 1 min 22 s | api-mail `f30f9859`, client-angular `08e608aa` |

Socle + 4 scénarios créés : E2E-HELP-001, E2E-HELP-002, E2E-HELP-003, E2E-HELP-004

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-HELP-001 | 1 | headless | Poser une question à l'aide et lire la réponse | ✅ | ✅ |
| E2E-HELP-002 | 1 | headless | À une question sans réponse dans la documentation, l'aide dit qu'elle ne sait pas | ✅ | ✅ |
| E2E-HELP-003 | 1 | headless | Quand l'IA est indisponible, la question est gardée et « Réessayer » aboutit | ✅ | ✅ |
| E2E-HELP-004 | 1 | headless | Aide éteinte, rien n'en paraît | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

Flaky : aucun. Quarantaines : aucune. Divergences ouvertes : aucune. Démontage vérifié : ports libres, aucun conteneur e2e restant.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
Relecteur : `reviewer` (Opus 5.6). 78 fichiers relus dans les trois dépôts, plus 3 du plan de contrôle. Serena : utilisé (10 recherches).
Contrat : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour (utiliser-l-aide et 5 autres).

**Règle 1b** : chaque comportement a son test d'intégration sur la vraie pile, lu dans la réponse, avec sa preuve rouge (table « Preuves
rouges » du Develop log), **sauf la limite de débit** (B1).

#### À corriger par la reprise
- **B1 (bloquant)** — R13, limite de débit, sans aucun test : retirer `[EnableRateLimiting]` de `HelpController` laisse tout vert. Test
  d'intégration avec le vrai limiteur : 200, puis 429 `problem+json` sans appel à l'IA ; ligne dans `SensitiveRateLimitBindingTests`.
- **S1** — l'entrée « Aide » peut apparaître puis disparaître pendant une relecture du flag, et un échange se perdre (R12). Ne garder aucun
  état ancien pendant la lecture, ne pas relire juste après la garde, ne fermer l'aide que sur un vrai `HELP_DISABLED`.
- **S2** — R8 : une erreur du fournisseur reçue pendant l'annulation remonte brute au journal global.
- **S3** — mobile : au-delà de la limite, l'intercepteur attend puis rejoue ; le Develop log dit le contraire.
- **S4** — fiche `conversation` : « Elle est perdue » est faux sur le mobile quand on ouvre un document.
- **S5** — fiche `biologie-acquitter-un-resultat` : le « Non » contredit la suite de la section pour le mobile.
- **S6** — E2E-HELP-004 web : l'absence de message n'est pas affirmée.

#### Arbitrage humain
- **S7** — sur le mobile, « Aide » est dans « Paramètres », inaccessible sans boîte ouverte. « Écran » demande cet emplacement, R11 dit « même
  sans boîte ouverte ». Recommandation : garder l'emplacement ; une personne sans boîte est déjà guidée par l'écran de rattachement.

### Passage 2 (revue anticipée) — APPROVED

Approved at : api-mail `3d6fd73b`, client-mobile `132b92b`, client-angular `08e608aa`.
Relecteur : agent `reviewer`, diff de la reprise lu en premier, puis diff complet. Aucun bloquant, aucune récidive.

- B1 et S1 à S6 corrigés, chacun avec un test qui verrait le retour du défaut (S3, S4, S5 : journal et fiches, relus contre le code).
- Règle 1b : 11 comportements de `POST /api/v1/help/questions` et du flag, chacun lu dans la vraie réponse par `HelpEndpointIntegrationTests` et
  prouvé rouge (M1 à M19, puis attribut de limite retiré).
- `contract_impact.py check` : api-mcp, client-mobile, client-angular, aucun impact. Aide : fiche mise à jour (conversation,
  biologie-acquitter-un-resultat). Catalogue : E2E-HELP-001 à 004, version 1.
- Serena : utilisé (9 recherches), `git grep` pour client-mobile.

Suggestions :
- **A (ouverte, non bloquante)** : web, `help.guard.ts:30`. La personne charge `/messagerie/help` puis change d'écran pendant la lecture du flag
  (3 s au plus) : le panneau s'ouvre seul à son entrée suivante dans la messagerie. Aucune donnée en jeu.
- **B (corrigée)** : la consigne `limite-de-debit-prouvee` citait une route inexistante.

Arbitrage S7 : inchangé, à trancher au merge.

## Mutation log

**Mutation : outillage absent** — dotnet-stryker 5.2.0 introuvable. Non bloquant : la chaîne continue.

Fichiers visés : `src/Api/Controllers/V1/FeatureFlagController.cs`, `src/Api/Controllers/V1/HelpController.cs`, `src/Api/DependencyInjection.cs`, `src/Api/Extensions/Ai/AiKernelFactory.cs`, `src/Api/Extensions/Ai/AiProviderStartupReport.cs`, `src/Api/Extensions/SemanticKernelExtensions.cs`, `src/Application/Configuration/AiProviderOptions.cs`, `src/Application/Configuration/AiProviderSelection.cs`, `src/Application/Configuration/HelpOptions.cs`, `src/Application/Configuration/OllamaOptions.cs`, `src/Application/Configuration/OpenAiOptions.cs`, `src/Application/Constants/FeatureFlags.Descriptions.cs`, `src/Application/Constants/FeatureFlags.cs`, `src/Application/Errors/ErrorCatalog.cs`, `src/Application/Exceptions/HelpErrorCodes.cs`, `src/Application/Services/Implementation/Help/HelpLibrary.cs`, `src/Application/Services/Implementation/Help/HelpService.cs`, `src/Application/Services/Interfaces/IHelpService.cs`, `src/Application/Telemetry/AiFeature.cs`.

SHA muté : `f30f9859` (base `origin/develop`).

### Passage 3 (validation finale) — APPROVED

- Build et suites : verts réutilisés sur le code exact (`green.py check`) : api-mail `f30f9859`, client-mobile `132b92b`, client-angular `08e608aa`.
- Diff depuis l'approbation : une ligne de test (`HelpServiceTests.cs`, CA1861), même contrôle de l'ordre et du contenu. Lue sans nouveau relecteur.
- DoD : tenue. `## E2E log` vert, 4 scénarios créés, parité verte. Branches à jour avec leur branche d'intégration.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/467
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/174
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13052 (cible `feature/nova-mss-weda-integration`)

## Retours de recette

### Recette du 2026-12-30 — **ok** (humain, poste)

- Commits montés : api-mail `f30f9859`, client-mobile `132b92b`, client-angular `08e608aa`. `ai_help` allumé dans le Flagsmith local.
- Verdict de l'humain : `/recette ok`, aucun écart signalé. Le détail des étapes jouées n'a pas été donné.
- **S7** (« Aide » dans « Paramètres » sur le mobile, inaccessible sans boîte ouverte) : question posée pendant la recette, pas de
  réponse explicite. Emplacement inchangé dans le code ; à trancher au merge.

## Timings

*(généré par `tools/timing/report.sh --task task-634 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 29 s | — | — | — | — |
| /develop | ok | 42 min 01 s | 7 (1 min 39 s) | 9 (34 min 32 s) | — | api-mail 3B/2T, client-mobile 2B/5T, client-angular 2B/2T, e2e ×1 (1 min 23 s), reprise 1 |
| /review-code | ok | 2 min 48 s | — | — | — | — |
| /sonar | ok | 37 min 15 s | 2 (1 min 49 s) | 10 (31 min 18 s) | 4 (1 min 37 s) | 1 itération(s), api-mail 2B/10T |
| /mutation | skipped | 55 s | — | — | — | mutation ×1 (0.1 s), outillage absent |
| /lint-angular | ok | 21 s | — | — | — | — |
| /lint-mobile | ok | 8.8 s | — | — | — | — |
| /e2e | ok | 1 min 42 s | — | — | — | e2e ×2 (1 min 26 s) |
| /review | ok | 49 s | — | — | — | — |
| /tech-writer | ok | 29 s | — | — | — | — |
| /recette | ok | 12 min 45 s | — | — | — | — |
| **Total cycle** | | **1 h 39 min** | **9 (3 min 29 s)** | **19 (1 h 05 min)** | **4 (1 min 37 s)** | |

Autres commandes mesurées : lint ×2 (19 s)

## Merged

- **2026-12-30 09:20 UTC**, sur `/merge 634 --i-tested` de l'humain. Recette humaine ok le même jour.
- `api-mail` : `2ab636e00bcccdc0a9e049365ed65dc38f510586` (PR #467, squash).
- `client-mobile` : `22d4ea80dffacf49bceeb08974cb50586a93061a` (PR #174, squash).
- `client-angular` : `e85da1dde75f527d6f6bdb52a43b35c250567d58` (PR Azure 13052, squash, sur `feature/nova-mss-weda-integration`).
- CI de `develop` vertes : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52720015417 et
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52720050597. Nuit e2e du 2026-12-30 verte.
- Branches de la task supprimées, distantes et locales. Aucune branche staging.
- **S7** : mergé avec « Aide » dans « Paramètres » sur le mobile. L'humain a été prévenu que merger acceptait cet emplacement.
