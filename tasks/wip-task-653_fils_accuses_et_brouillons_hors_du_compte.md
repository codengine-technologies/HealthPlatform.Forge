# task-653 — Accusés et brouillons ne comptent plus dans la ligne d'un échange

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-5
**Dependencies**: task-646
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E5 à E8** de l'épreuve « fils de conversation » :
> 1. un **accusé** ne compte pas, ne garde pas la ligne en gras et ne devient pas la ligne ;
> 2. un **brouillon** de réponse ne compte pas.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-fils-conversation/` (commit `99efbf4a`), `rapport.md`, sur api-mail `e81b534d`.
> **Dépendance** : task-646 change les mêmes méthodes. À démarrer après son merge.
> Le correctif est dans api-mail. Les deux clients sont listés pour leur scénario e2e, obligatoire des deux côtés.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous échangez avec un confrère en mode Conversation. Son logiciel vous renvoie un accusé de lecture.

### Le problème

La ligne montre l'accusé à la place de son dernier message. Elle annonce 6 messages, et l'échange en montre 5. Elle reste en gras même
après l'ouverture. Et pendant que vous écrivez votre réponse, votre propre brouillon est compté.

### Le risque pour vous

Vous cherchez un message qui n'existe pas, et vous rouvrez un échange déjà lu.

### Le comportement attendu

La ligne montre le dernier vrai message, avec le nombre exact de messages que l'échange affiche.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E5**, mineur, occasionnel | R1 : une ligne par échange, celle du message le plus récent | l'accusé devient la ligne, ou fait une ligne à part | `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2585` | 40000029, 30000016 |
| **E6**, mineur, occasionnel | R3 : ouvrir l'échange le marque lu | la ligne reste en gras à cause d'un accusé non lu | `src/Application/Services/Implementation/ConversationService.cs:340` | 40000029, 10000002 |
| **E7**, mineur, occasionnel | R2 : le nombre est celui des messages affichés | l'accusé est compté | `MailRepository.cs:2667` | 30000016 |
| **E8**, mineur, courant | R2 | le brouillon de réponse est compté | `MailRepository.cs:2667` | 40000019 |

**Cause** : la liste compte ce que l'échange ouvert n'affiche pas. E6 était l'arbitrage H1 de task-494, tranché le 2026-12-31.

## Règles

1. En mode Conversation, la liste et l'échange ouvert appliquent la **même définition** d'un message : ni accusé de lecture ou de
   distribution, ni brouillon.
2. Un accusé n'est jamais la ligne d'un échange, et ne fait pas de ligne à part quand son message d'origine est connu.
3. Un accusé non lu ne met pas la ligne en gras. Il n'est **pas** marqué lu en cachette : son état ne change pas.
4. Un accusé reste **visible en mode Liste**, et l'avis « lu » ou « distribué » sur le message envoyé ne change pas.
5. Dans le dossier des brouillons, un brouillon garde sa ligne et s'ouvre.
6. Un accusé dont l'original est inconnu garde sa propre ligne : rien ne doit devenir introuvable.
7. Un message de la Corbeille reste compté **et** affiché, comme aujourd'hui.
8. Les listes en mode connecté et hors ligne restent identiques (`ThreadCountConvergenceTests`).

## Tests rouges

**La campagne n'en a publié aucun** : ces constats sont prouvés par le générateur (`EpreuveFils.cs.txt`) et ses graines. Un test par
constat est à écrire ici, et à voir rouge avant le correctif.

## Points de vigilance

- Un accusé d'échec de distribution est important : vérifier que son avis reste visible sur le message envoyé, sinon écrire
  `questions/task-653.md` avant de le retirer de la ligne.
- L'accusé envoyé par notre application ne cite que l'original (`MdnService.cs:276`) : c'est le cas de la ligne à part.
- Relire E2E-CONV-004, E2E-CONV-005 et E2E-RING-005, et monter leur version si leur attendu change.
- Le nombre de requêtes d'une page de liste ne doit pas augmenter (task-247).

## Hors périmètre

- E1 à E4 : task-646. E9 et E10 : au registre.
- La façon dont l'échange ouvert affiche ses messages.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] E5 : test d'intégration, la ligne est le dernier vrai message, et l'accusé n'a pas de ligne à part ; vu rouge (règle 1b)
- [ ] E6 : test d'intégration, après ouverture la ligne n'est plus en gras, et l'accusé garde son état non lu ; vu rouge
- [ ] E7 et E8 : test d'intégration, le nombre de la ligne est celui des messages de l'échange ouvert, avec un accusé et avec un
      brouillon ; vu rouge
- [ ] Chaque test ci-dessus vaut en mode connecté **et** hors ligne
- [ ] Règles 4 à 7 prouvées : mode Liste, dossier des brouillons, accusé orphelin, Corbeille
- [ ] Les graines 40000029, 30000016, 10000002 et 40000019 ne donnent plus d'écart de cette cause ; résultat au `## Develop log`
- [ ] Scénario **E2E-CONV-007** ajouté, `mobile: requis`, `angular: requis`, vu rouge : un échange de deux messages reçoit un accusé non
      lu et un brouillon ; la ligne montre le dernier message et « 2 messages » ; ouverte puis refermée, elle n'est plus en gras
- [ ] Fiches d'aide `conversation.md` et `liste-des-messages.md` à jour ; `python Tools/aide/aide.py check --task task-653` vert

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, en mode Conversation, sur le web puis sur le mobile.
2. Envoyer un message en demandant un accusé de lecture. Faire répondre l'autre boîte de test, puis envoyer l'accusé.
3. La ligne montre la réponse, pas l'accusé, avec « 2 messages ».
4. Ouvrir puis refermer : la ligne n'est plus en gras.
5. Commencer une réponse et attendre l'enregistrement du brouillon : le nombre ne change pas.
6. Passer en mode Liste : l'accusé est toujours là.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-644-tests-de-l-epreuve-pannes-et-coupures (task-644 en archived-) → develop @0b3ce618.
- `api-mail` (pushed) : fix/hpf-task-653-fils-accuses-et-brouillons-hors-du
- `client-mobile` (pushed) : fix/hpf-task-653-fils-accuses-et-brouillons-hors-du
- `client-angular` (pushed, TFS) : fix/hpf-task-653-fils-accuses-et-brouillons-hors-du — depuis feature/nova-mss-weda-integration

## Develop log

> **Arrêt sur décision humaine** : `questions/task-653.md` (un échec de distribution doit-il garder sa ligne ?). Le reste est écrit, testé et
> poussé, sous un comportement provisoire qui ne cache jamais un échec. Après la réponse : `/develop task-653`, puis `/review --code`.

- **Commits** : api-mail `6bfcc3fd` (correctif et tests), `5e6db4d1` (scénario, outil de dépôt, fiches) ; client-mobile `1b35383` ;
  client-angular `025f5bcf`. Aucun contrat, aucune migration, aucun code d'application changé dans les clients.
- **Correctif** : ce qu'est un message d'un échange est écrit une fois, `ThreadMessages` (ni brouillon ni accusé), lu par l'échange ouvert, la
  liste hors ligne et la liste connectée. Accusés et brouillons ne comptent plus, ne mettent plus en gras et ne sont plus la ligne.
- **Provisoire, en attente de la réponse** : un accusé n'est rangé (sans ligne à part) que s'il est lu « lu » ou « distribué » et que son
  original est connu (`MailThreadLinks.IsFoldedReport`). L'application ne lit son type qu'à l'ouverture d'un échange : **un accusé de
  lecture garde donc sa ligne jusque-là**. C'est l'écart restant avec la règle 2 et E5. Sur le mobile, cette ligne ne part qu'à la relecture
  complète de la liste, pas au simple retour.
- **Inchangé, à savoir** : le compteur de non lus du dossier compte toujours un accusé non lu, même rangé (règle 3).
- **Requêtes par page** : inchangé (`TheListPage_ServesTheStage_WithoutOneMoreSqlCommand`, `ThreadCountsScopedLoadTests`).
- **Suites** (`6bfcc3fd`, lots en parallèle) : build 0 erreur ; domain 480, application 5 452 (1 ignoré), infrastructure 801, api 1 604,
  intégration 2 085 verts et 19 ignorés, **1 rouge** : `BackgroundSyncIngestionTests.ASyncedMailWithAnArchive_IsTraced…`. Hors de ce
  correctif : le canal d'audit partagé était plein (même erreur reproduite en le remplissant). Le test le vide désormais, et passe.
  Sur `5e6db4d1`, rejoués : application, api, et 42 tests d'intégration ciblés, verts. **Suite complète non rejouée sur ce commit : pas de
  marqueur vert.**
- **Reste à faire à la reprise** : l'option choisie, la passe `/simplify` (le code va encore bouger), la suite complète, le marqueur vert.
- **Contrats** (`contract_impact.py check`, code 0) : aucun impact.
- Aide : fiches mises à jour (`conversation.md`, `liste-des-messages.md`) ; `aide.py check` vert.
- frontend-design : sans objet.
- Serena : non utilisé, repli git grep.
- **Prévention** (règle d'or) : `conventions/csharp.md`, entrée `meme-definition-liste-et-detail`, et récidive du canal d'audit.
- E2E-CONV-004, 005 et RING-005 relus : attendu inchangé, version inchangée.

### Comportement → test → preuve rouge

Intégration sur la vraie pile. Mutation 1 : accusés et brouillons comptés, comme avant. Mutation 2 : tout accusé rangé. Mutation 3 :
Corbeille exclue, aucun accusé rangé.

| Comportement | Test | Preuve rouge |
|---|---|---|
| **E5, E6, E7, E8**, connecté et hors ligne | `AReadReceiptAndADraft_AreNeitherTheLineNorCounted_AndDoNotKeepItBold` | mutation 1 : nombre 5 au lieu de 3, et la réponse n'est plus la ligne. Le gras (E6) est vu rouge par les graines |
| Accusé non lu conservé, en base et sur le serveur (règle 3) | même test | garde, non vu rouge |
| Mode Liste : l'accusé reste (règle 4) | `TheListView_StillShowsTheReceipt` | mutations 1 et 3, sur la vue Conversation ; la partie Liste est une garde |
| Dossier des brouillons (règle 5) | même test que E5, et `BothPathsKeepADraftOutOfTheThread_WithItsOwnLine` | mutations 1 et 2 |
| Accusé orphelin (règle 6) | `BothPathsKeepTheLineOfAReportWhoseOriginalIsUnknown` | mutation 2 |
| Corbeille comptée et affichée (règle 7) | `AMessageOfTheTrash_IsStillCounted_AndStillShown` | mutation 3 : 2 au lieu de 3 |
| Les deux listes d'accord (règle 8), cinq types d'accusé | `BothPathsKeepAReportOutOfTheThread_AndFoldItOnlyWhenItAnnouncesNoFailure` | mutations 1, 2 et 3 |
| Un échec garde sa ligne (provisoire) | `ADeliveryFailure_KeepsItsOwnLine_OnceTheExchangeIsOpened` | mutations 1 et 2 |
| **E2E-CONV-007**, mobile et Angular | hors socle, joué seul puis avec ses voisins | mutation 1 : « la ligne est la réponse, avec deux messages » échoue sur les deux clients |

**E2E-CONV-007** n'affirme pas l'absence de ligne à part avant l'ouverture de l'échange : à ajouter si l'option 1 ou 2 est retenue. Joués verts
avec lui : E2E-MAIL-002, E2E-CONV-001 à 006 et RING-005 (Angular 9 sur 9 ; mobile 8, puis CONV-007 après correction du test).

### Graines de l'épreuve

| Graine | Avant (mutation 1) | Après |
|---|---|---|
| 40000019 | E8, 8 écarts | aucun |
| 30000016 | E5, E6, E7 | E7 et E6 disparus ; E5 : une ligne à part à l'arrivée |
| 40000029 | E5, E6 | E6 disparu ; E5 : une ligne à part à l'arrivée |
| 10000002 | E5, E6, E10 | E6 disparu ; E5 : une ligne à part à l'arrivée ; E9 et E10 au registre, hors périmètre |

`tests/epreuves.json` : E6, E7, E8 et « la ligne affichée est un accusé » retirés. La ligne « plusieurs lignes » d'E5 reste jusqu'à la réponse.

## Timings

*(généré par `tools/timing/report.sh --task task-653 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 42 s | — | — | — | — |
| /develop | failed | 1 h 10 min | 3 (1 min 54 s) | 13 (50 min 13 s) | — | api-mail 3B/13T, arbitrage humain : échec de distribution dans la ligne d'un échange, questions/task-653.md ; reste fait et poussé |
| **Total cycle** | | **1 h 10 min** | **3 (1 min 54 s)** | **13 (50 min 13 s)** | **0 (0.0 s)** | |
