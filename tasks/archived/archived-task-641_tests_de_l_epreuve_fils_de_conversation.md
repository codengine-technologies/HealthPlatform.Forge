# task-641 — Tests de l'épreuve « fils de conversation »

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-fils-conversation/` (commit `99efbf4a`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

Vous répondez à un échange : la réponse doit partir aux personnes que vous avez choisies, et à elles seules. Vous annulez un
« Traité » : votre secrétaire doit le voir, et le journal doit porter votre nom. L'application le fait aujourd'hui. Mais si une
modification future cassait ces points, aucun test ne le dirait. Cette task pose ces tests. Rien ne change à l'écran.

## Objectif

Intégrer les 3 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 240
mutants vus sur 416 (57,7 %), tests unitaires seuls.

## Partie A — Tests verts à intégrer (3 méthodes, 4 cas)

`FilsTestsVerts.cs.txt` : chaque bloc nomme la classe où il se colle. Aucun montage nouveau.

| Test publié | Classe d'accueil (`tests/mss.mail.integration.tests/`) | Défaut |
|---|---|---|
| `UndoingTheThread_IsTracedOncePerMessage_InTheNameOfThePersonWhoUndoes` | `UseCases/FolderOperationsEndToEndTests.ThreadHandling.cs` | S3, `MailHandlingService.cs:258` : trace d'« Annuler » supprimée |
| `ADraftKnownByItsFolderAloneOrItsFlagAlone_IsNotABubble` (2 cas) | `UseCases/ConversationEndToEndTests.cs` | S5, `ConversationRepository.cs:37` : un brouillon s'affiche comme un message |
| `BothPathsCountTheThreadOfAReplyWithoutReferences_WhenItsParentIsOutsideThePage` | `Repository/ThreadCountConvergenceTests.cs` | S7, `OnlineMailDataProvider.cs:172`, et S8, `MailRepository.cs:2343`, l'un **puis** l'autre |

## Partie B — Tests à écrire, par priorité (11 prévus)

| # | Site | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | `ConversationService.cs:145` (4 mutants) | la réponse part aux destinataires **choisis** par le médecin, pas à tous les participants | 1 |
| 2 | `ConversationService.cs:145` | une adresse vide dans la liste choisie est ignorée, les autres reçoivent la réponse | 1 |
| 3 | `ConversationService.cs:150` | sans aucun destinataire, la réponse est refusée (400) et rien ne part | 1 |
| 4 | `MailHandlingRepository.cs:105-106` (9 mutants) | « Traité » ne touche ni un brouillon (reconnu par son drapeau, ou par son dossier) ni un message en Corbeille, sur la vraie base. Règle 3 d'abord | 1 (3 cas) |
| 5 | `MailRepository.cs:2585` (`FirstOrDefault` → `First`) et `5493` (« toujours », `>= 0`) | connecté, la liste se lit même si aucun message de l'échange n'est encore en base | 1 |
| 6 | `ConversationService.cs:89` | le nom du patient est en tête de l'échange quand la dernière pièce jointe n'en porte pas mais qu'une autre en porte un | 1 |
| 7 | `MailHandlingService.cs:259` | « Annuler » prévient les autres personnes ouvertes sur la boîte | 1 |
| 8 | `ConversationReplyComposer.cs:101` | répondre au premier message d'un échange ne cite que ce message, sans identifiant inventé | 1 |
| 9 | `MailThreadHandlingRule.cs:21` (2), `23`, `26` | un brouillon et un message en Corbeille ne sont pas des précédents ; un message plus ancien l'est, un plus récent ne l'est pas. À ajouter à `MailThreadHandlingRuleTests` | 1 (4 cas) |
| 10 | `ThreadMessageIds.cs`, `Roots` (12 mutants : 74 à 102) | fonction pure sans test direct : deux messages liés de proche en proche ont la même racine, deux échanges sans lien en ont deux, avec ou sans chevrons, un identifiant inconnu est sa propre racine | 2 |

**À vérifier en intégration, test seulement si rien ne le voit** : le reste de `ThreadMessageIds` (24),
`ConversationRepository.cs:37` et `42`, le reste de `MailHandlingRepository`, `MailRepository.cs:5478-5493`.

**Traité ailleurs** : `ConversationReplyComposer.cs:89` et `93` (message sans texte, correspondant sans nom) sont dans task-642.
**Rien à écrire** pour les mutants classés équivalents ou sans intérêt dans `mutants.md` § 3.

## Points de vigilance

- `ThreadMessageIds` est interne : `InternalsVisibleTo` le rend déjà visible d'`infrastructure.tests` et d'`integration.tests`.
- Un sabotage se tire sur la même durée et avec les mêmes tests que le tir sain.
- Le constat E1 (identifiant contenu dans un autre) touche la même recherche que la ligne 10. Le cas « 12@labo » dans
  « 112@labo » est un défaut connu de `CollectAsync` : ne pas l'affirmer ici, dans un sens ni dans l'autre.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans
   `src/`, le test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les
   mutations exactes (avant, après) sont dans `mutation.json`. Pour les tests unitaires, une passe Stryker ciblée sur les
   lignes et les classes de tests liées vaut preuve, si elle nomme le mutant comme tué.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Avant d'écrire un test pour un mutant d'une
   requête en base, le rejouer contre les tests d'intégration proches. S'il y est déjà vu, ne rien écrire et citer le test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas, ne se contourne pas et ne
   s'ajuste pas au défaut : il est signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation, pas par
   la ligne. Un mutant dont le code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom de test en anglais `Méthode_Contexte_Résultat`, pas de `S3`, `Ajout_` ni `Ajoute_` dans les
   noms, espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test peut couvrir plusieurs mutants, et un test existant peut être renforcé plutôt que doublé. Le nombre de tests
   ci-dessous est une prévision ; la liste des **défauts à couvrir**, elle, est ferme.

## Hors périmètre

- **Les tests rouges** (`*TestsRouges.cs.txt`) ne s'intègrent pas ici : ils partent avec la task corrective de leur constat. Cette
  campagne n'en a publié aucun, E1 à E10 sont prouvés par leurs graines.
- **Les constats E1 à E10 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.

## Definition of Done

- [x] Partie A : les 3 tests verts sont dans leur classe, chacun rejoué sur son défaut (S3, S5, S7, S8)
- [x] Partie B : les 10 lignes sont couvertes, dans l'ordre du tableau
- [x] Les mutants « à vérifier en intégration » ont chacun un verdict : vu par {test}, test ajouté, ou sans objet
- [x] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [x] La PR api-mail porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y
      compris ceux « déjà vus par {test} » ou « sans objet »
- [x] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`
- [x] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [x] Build sans erreur, et suites existantes entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [x] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [x] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.domain.tests --filter "FullyQualifiedName~MailThreadHandlingRuleTests"` : vert.
2. `dotnet test tests/mss.mail.integration.tests --filter "FullyQualifiedName~ThreadCountConvergenceTests|FullyQualifiedName~UndoingTheThread|FullyQualifiedName~ADraftKnownByItsFolderAlone"` : vert.
3. Dans `MailHandlingService.cs`, retirer l'appel qui prévient les autres personnes à l'annulation (ligne 259), relancer le
   test de la ligne 7 : il échoue. Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — un test vérifie que la trace d'« Annuler » porte la personne réelle (règle 14).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.

## Branches

- `api-mail` (pushed) : chore/hpf-task-641-tests-de-l-epreuve-fils-de-conversation — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-641-tests-de-l-epreuve-fils-de-conversation

## Develop log

- **Périmètre** : api-mail, 8 fichiers, tous sous `tests/`. Rien ne change dans `src/`. Commits `2e261551`, `94beb997`, `40663864`.
- **Tests** : 17 méthodes ajoutées (23 cas), 1 test existant renforcé (B7).
- **Constat sur le code actuel** : aucun. Tous les tests ajoutés passent sur le code d'aujourd'hui.
- **À savoir sur B4** : par `MailHandlingRule`, un message hors de la Boîte de réception classé Envoyés, Brouillons ou Corbeille n'est
  jamais « à traiter ». Cette seconde garde cachait la lecture du fil : le test affirme donc aussi ce que le vrai dépôt lit.
- **Suites, sur `40663864`** : build de la solution, 0 erreur, 0 avertissement. domain 436, application 5 273 (1 ignoré), infrastructure 801, api
  1 600, integration 1 971 verts et 19 ignorés sur 1 990 (5 lots en parallèle). 0 rouge. Les tests ignorés existaient avant ; aucun `Skip` ajouté.
- **Trois fois de suite** : les tests ajoutés ou renforcés (23 cas et B7), 3 passages verts. Chacun a sa boîte ou ses identifiants propres.
- **Passe `/simplify`** : relue en ligne, sans les quatre agents (petit diff, tests seulement). Un nettoyage appliqué (test de l'adresse vide).
- **Contrats** (`contract_impact.py`) : aucun impact pour api-mcp, client-mobile, client-angular.
- frontend-design : sans objet. Aide : sans objet (tests seulement).
- Serena : non utilisé, repli `git grep` (tests seulement, aucune méthode de production modifiée).
- Marqueur vert : api-mail `40663864`.

### Défaut → test → preuve rouge

Preuve : le mutant de `mutation.json` est remis dans `src/` d'une copie `git worktree` jetable, l'assembly est recompilée, et
les tests proches sont rejoués avec la même sélection que sur le code sain. 109 mutants rejoués, puis 10 contre les tests
ajoutés ensuite. Le montage est resté vert à chaque fois : chaque rouge vient de l'exécution du test.

| Défaut (site) | Test | Preuve rouge |
|---|---|---|
| **A** S3 — `MailHandlingService:258`, trace d'« Annuler » (supprimée ; mention « undo » perdue) | `UndoingTheThread_IsTracedOncePerMessage_InTheNameOfThePersonWhoUndoes` (ajouté) | 2 mutants : `Assert.Equal` (aucune trace) ; `Assert.All` (3 sur 3 sans « undo ») |
| **A** S5 — `ConversationRepository:37`, brouillon affiché | `ADraftKnownByItsFolderAloneOrItsFlagAlone_IsNotABubble`, 2 cas (ajouté) | 7 mutants. Le défaut S5 (ou pour et) : `Assert.Equal`, le brouillon est dans l'échange. Trois autres : route en 404 au lieu de 200, l'échange est vide |
| **A** S7 — `OnlineMailDataProvider:172`, parent hors de la page | `BothPathsCountTheThreadOfAReplyWithoutReferences_WhenItsParentIsOutsideThePage` (ajouté) ; déjà vu aussi par `BothPathsAgreeWhenAnUnreadReplyOfThePageCarriesNoReferences` | 2 mutants : `Assert.Equal` |
| **A** S8 — `MailRepository:2343` (2 mutants), remis seul, après S7 | le même (ajouté) | 2 mutants : `Assert.Equal` sur le compte du chemin base |
| **B1** `ConversationService:145` (4), destinataires choisis | `TheReply_GoesToTheChosenRecipientsOnly_NotToEveryParticipant` (ajouté) | 4 mutants : `Assert.Equal` sur les destinataires du message reçu |
| **B2** `ConversationService:145`, adresse vide | `TheReply_IgnoresABlankChosenRecipient_AndReachesTheOthers` (ajouté) | 4 mutants, et filtre d'adresse retiré : 400 au lieu de 200, ou destinataires différents |
| **B3** `ConversationService:150`, aucun destinataire | `TheReply_WithoutAnyRecipient_Is400_InProblemDetails_AndNothingLeaves` (ajouté) | `Assert.Equal` sur le `detail` du 400 : sans la garde, un contrôle plus loin refuse aussi, avec un autre message |
| **B4** `MailHandlingRepository:105-106` (9) | `HandlingAMessage_LeavesAnEarlierDraftOrTrashedMessageOfItsThread`, 3 cas (ajouté) | 9 mutants : `Assert.Equal` (brouillon ? en Corbeille ?) lu par le vrai dépôt |
| **B5** `MailRepository:2585` (`First`), `5493` (« toujours », `>= 0`) | `TheConnectedListIsReadable_WhenNoMessageOfTheThreadIsInTheDatabaseYet` (ajouté) | 3 mutants : la lecture lève (`Sequence contains no elements`, `ArgumentOutOfRangeException`), ce qui est le défaut |
| **B6** `ConversationService:89`, nom du patient | `Get_ThePatientName_IsTheLastKnownOne_WhenTheLastAttachmentCarriesNone` (ajouté) | `Assert.Equal` : chaînes différentes |
| **B7** `MailHandlingService:259`, « Annuler » prévient | `TheDelegateHandlesTheThread_TheJournalNamesHer_TheHolderSeesIt_AndUndoRestoresTheMessagesBefore` (renforcé) | `ReceivedCallsException` : aucun appel au relais temps réel |
| **B8** `ConversationReplyComposer:101` | `Compose_AReplyToTheFirstMessage_ReferencesOnlyThatMessage` (ajouté) | `Assert.Equal` sur les `References` |
| **B9** `MailThreadHandlingRule:21` (2), `23`, `26` | `OnlyAnOlderMessage_NeitherDraftNorTrashed_IsAPredecessor`, 4 cas (ajouté) | 4 mutants : `Assert.Equal` |
| **B10** `ThreadMessageIds.Roots` (12 : 74 à 102) | `Roots_MessagesLinkedStepByStep_ShareOneRoot_WithOrWithoutChevrons`, `Roots_UnrelatedThreadsStaySeparate_AndAnUnknownIdentifierIsItsOwnRoot` (ajoutés) | 12 mutants : `Assert.All` / `Assert.Equal` pour 8, exception de la fonction pour 3 (74 ×2, 95). Le dernier (75, corps retiré) boucle sans fin : détecté par le délai, pas par une assertion |

**À vérifier en intégration : un verdict par mutant**

| Site | Verdict | Preuve |
|---|---|---|
| `ConversationRepository:42` (`All`) | déjà vu | `SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate` |
| `ConversationRepository:42` (3 autres) | **test ajouté** : personne ne les voyait | `OpeningTheThread_MarksTheReceivedMessagesRead_WhenTheFoldersOfTheBoxAreKnown`, `Assert.All` : les reçus restent non lus |
| `ConversationRepository:44` | déjà vu | `TheConversation_ReadsTheThreadInOrder…` et 6 autres |
| `MailHandlingRepository:88, 90 (2 sur 4), 93, 110 (3), 115, 116 (2 sur 3)` | déjà vus | `HandlingAMessage_HandlesItsEarlierMessagesToHandle…`, `TheDelegateHandlesTheThread…`, `TheBulkHandling_RaisesTheThreadOnlyWhenAsked` |
| `MailHandlingRepository:116` (`FolderPath ==`) | **test ajouté** : personne ne le voyait | `HandlingAMessage_HandlesAnEarlierMessageFiledElsewhere_UnderTheSameUid`, `Assert.Equal` : le précédent classé ailleurs est oublié |
| `MailHandlingRepository:90` (`\|\|`, texte) | équivalent (cas inatteignable) | un message sans Message-ID n'atteint jamais cette requête : `MailHandlingService.PlanAsync` l'écarte avant |
| `MailRepository` 5454, 5478, 5481, 5482 (« et » entre les deux premiers), 5493 (`< 0`, « jamais ») | déjà vus | `BothPathsIgnoreAnUnreadMessageOfAStaleGeneration…`, `AThreadLine_SaysAnOlderMessageIsUnread…`, `BothPathsSayAnOlderMessageIsUnread…` |
| `MailRepository` 5482 (« et » devant les References), 5484 (« null », `All`) | **test ajouté** : personne ne les voyait | `BothPathsSayAMessageLinkedByItsReferencesAloneIsUnread_WhenItIsOutsideThePage`, `Assert.Equal` (chemin connecté) |
| `MailRepository:5484` (« ou ») | équivalent | la requête ramène plus de lignes, `BelongsToThread` les écarte ensuite |
| `MailRepository:5489` (`First`) | équivalent | dans une projection SQL, les deux formes donnent la même sous-requête ; 39 tests sans ligne de dossier restent verts |
| `ThreadMessageIds` 36 (`< 0`, négation), 43 (2), 45 (« null »), 51, 116, 122 (« "" »), 124 | déjà vus | `ExpandingAThreadYieldsAsManyItems…`, `DistinctThread_RepliesWithoutMessageIdsCountIndividually` et d'autres |
| `ThreadMessageIds` 36 (`>= 0`), 38, 54 | déjà vus, par le délai | la collecte ne s'arrête plus : aucun test ne rend la main |
| `ThreadMessageIds:45` (« ou », `All`) | **test ajouté** : personne ne les voyait | `TheConversation_KeepsAMessageLinkedByItsReferencesAlone_AndLeavesAnotherThreadOut`, `Assert.Equal` sur l'échange |
| `ThreadMessageIds:122 (2 sur 3), 126, 128, 130, 135` | vus par les deux tests `Roots_…` ajoutés (la même méthode privée sert aux deux) | `Assert.All` / exception |
| `ConversationRepository:35, 45`, `MailHandlingRepository:94`, `MailRepository:5455` | équivalents (`mutants.md` § 3) | rejoués : aucun rouge, comme prévu |
| `MailRepository:2343` (3ᵉ mutant) | équivalent | il ajoute à la recherche le parent des messages qui ont des `References` ; leur racine est la première référence, déjà cherchée, et les clés en plus ne sont jamais lues. Des `References` vides ne sont jamais enregistrées (`MailRepository:254`) |
| `MailRepository:2585` (`ThenBy`) | sans intérêt (`mutants.md` § 3) | rejoué : aucun rouge |


## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- `approved at` : api-mail `40663864`
- Relecteur : `reviewer` (indépendant, par lecture). 0 bloquant, 4 suggestions, 0 arbitrage humain.
- Suggestions 1 et 2 (raison fausse pour `MailRepository:2343`, « sans objet » pour un cas inatteignable) : corrigées dans le tableau
  du `## Develop log`. Suggestion 3 (rouges par exception ou par délai) : gardés, dits comme tels dans le tableau. Suggestion 4 (lecture de la boîte du
  participant écarté sans attente) : rien à changer, l'égalité stricte des destinataires porte la preuve.
- **Règle 1b** : aucun comportement de production ne change. Correspondance comportement → test → preuve : tableau du `## Develop log`.
  B6 et B8 sont des tests unitaires ; S7, S8 et B5 passent par la vraie base, sans HTTP.
- **Contrats** : api-mcp, client-mobile, client-angular : aucun impact. **Aide** : sans objet.
- Serena : utilisé par le relecteur (3 recherches), `git grep` pour les index de boîte.


### Passage 2 (validation finale) — APPROVED

- Aucun commit depuis l'approbation (`40663864`), `develop` inchangé. Build + tests : vert de /sonar réutilisé (`40663864`).
- DoD : tous les points tenus. E2E : vert, socle + 0 scénario, les deux rapports joués. Contrats : aucun impact. Aide : sans objet.
- Amélioration continue : les quatre trous trouvés en rejouant les mutants sont fermés par des tests ; aucune consigne nouvelle.

## Sonar log

- **Fichiers de la task : 0 finding.** Couverture du code nouveau : 100 %.
- **Quality Gate : ERROR, à cause de deux `CA1859` (INFO) hors de cette task** : `ImapServiceCoverageTests.cs:449` et `:470`, écrits par task-640
  (`e81b534d`, déjà sur `develop`) et vus parce que la fenêtre « nouveau code » de ce serveur remonte au 2026-12-30. Non corrigés ici :
  fichier hors du périmètre.
- Phase 2 (dette ancienne) : non jouée. La task interdit tout changement sous `src/`.
- Build Release et suite complète avec couverture : verts (9 rapports OpenCover importés). Aucun correctif, 0 itération.

### KPIs qualité (baseline → final)

| Métrique | Baseline (2026-12-30) | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | ERROR | 2 findings de task-640, 0 de cette task |
| New coverage | 100 % | 100 % | 0 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 11 | +2 (task-640) |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |


## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## E2E log

Socle + 0 scénarios créés (task de tests : aucun scénario ajouté ni monté de version).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 43 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 40 s |

- Phases : mobile — montage 103 s, suite 44 s, parité 1 s, démontage 2 s ; angular — suite 55 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ `40663864`, identique à `origin/develop`
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet. Quatre ports encore occupés à la fin du run, libres au contrôle suivant ; aucun conteneur e2e résiduel

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.


## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/473 (label `awaiting-human-merge`)

## Timings

*(généré par `tools/timing/report.sh --task task-641 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 48 s | — | — | — | — |
| /develop | ok | 1 h 07 min | 1 (1 min 14 s) | 2 (20 min 10 s) | — | api-mail 1B/2T, mutation ×2 (31 min 04 s) |
| /review-code | ok | 3 min 43 s | — | — | — | — |
| /sonar | ok | 21 min 31 s | 1 (1 min 41 s) | 1 (17 min 32 s) | 2 (1 min 18 s) | api-mail 1B/1T, 0 finding de la task ; gate rouge par 2 CA1859 de task-640 |
| /mutation | skipped | 3.5 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 10 s | — | — | — | e2e ×2 (2 min 43 s) |
| /review | ok | 50 s | — | — | — | — |
| /merge | ok | 20 s | — | — | — | — |
| **Total cycle** | | **1 h 38 min** | **2 (2 min 56 s)** | **3 (37 min 43 s)** | **2 (1 min 18 s)** | |

Autres commandes mesurées : lint ×1 (25 s)

## Merged

Mergée le 2027-01-01 par l'humain (`/merge task-641 --i-tested`). Nuit e2e du 2027-01-01 : verte.

- api-mail : `edb3c0dcbd820645eb0a474562ae6a1cfc079b83` (PR #473) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53136647338
