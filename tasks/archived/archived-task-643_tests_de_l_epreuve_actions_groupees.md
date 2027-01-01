# task-643 — Tests de l'épreuve « actions groupées et actions de dossier »

**Repos**: api-mail
**Couloir**: forge-4
**Reprises**: 1
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-actions-groupees/` (commit `ff60c719`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

« Vider la Corbeille » demande une confirmation, ne détruit que ce que vous avez vu, et le journal dit vrai. C'est le cas
aujourd'hui. Mais si une modification future retirait la confirmation, ou détruisait un message arrivé entre-temps, aucun test
ne l'arrêterait. Cette task pose ces tests. Rien ne change à l'écran.

## Objectif

Intégrer les 8 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 220
mutants vus sur 391 (56,3 %), tests unitaires seuls.

FAS = `FolderActionService.cs`, IFA = `ImapService.FolderActions.cs`, FAP = `FolderActionPolicy.cs`,
EFS = `EmailFlagService.cs`, dans `src/Application/Services/Implementation/`.

## Partie A — Tests verts à intégrer (8 méthodes)

**Intégration, 6** — `ActionsGroupeesTestsVerts.cs.txt`, nouveau fichier partiel de
`tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests` :

| Test publié (`Ajout_…`) | Défaut |
|---|---|
| `MarkRead_AsksTheHolderToConfirm_OnlyWhenTheMailboxIsShared` | S4, FAS:96 : tout passe en lu sans confirmation |
| `FolderUndo_LeavesAMessageHandledSinceByAnotherPerson_AndCountsItAside` | S5, FAS:176 (variante) |
| `HandlingATagView_LeavesTheEarlierMessagesOfTheThreadOutsideTheView` | S6, `MailHandlingService.cs:156` |
| `AFolderHandling_ItsUndoIsToHandle_AndAPartialOneIsNotASuccess` | S9, FAS:259, et S10, FAS:266 (variante) |
| `ABulkDelete_IsTracedAsASuccessForEachMessage` | S7, `ImapService.cs:4316` |
| `AFolderAction_NeverTouchesAMessageThatReachedTheServerAfterThePreview` | R1, IFA:58 |

**Unitaire, 2** — `ActionsGroupeesUnitairesTestsVerts.cs.txt`, à côté de `FolderActionTests` dans
`tests/mss.mail.application.tests/Services/Mail/` :

| Test publié | Défaut |
|---|---|
| `Apply_AReportFlaggedAfterThePreview_IsAddedToThePendingCount` | S2, FAS:158 |
| `Apply_AMessageAssignedToThePersonWhoActs_IsHandled` | S3, FAS:129 |

## Partie B — Tests à écrire, par priorité (5 prévus)

| # | Site | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | FAS:92 (« ou » → « et ») | un titulaire **seul** sur sa boîte doit confirmer « Vider » et « Tout marquer comme traité » ; « Tout marquer comme lu », seul, ne demande rien | 1 (3 cas) |
| 2 | FAS:150 | l'aperçu d'une action ne confirme ni une autre action (« lu » puis « vider »), ni un autre dossier : refus (409), rien n'est changé sur le serveur | 1 (2 cas) |
| 3 | FAS:266 (`failed != 0`) | une action de dossier **complète** est un succès au journal, au nom de son auteur | 1 |
| 4 | FAS:83-84 | un dossier dont tous les messages ne sont pas encore connus : refus « synchronisation en cours », rien n'est changé | 1 |
| 5 | IFA:31-32 | un dossier qui change pendant la lecture : refus « le dossier a changé », rien n'est changé | 1 |

## Partie C — Assertions à ajouter à un test (6 mutants)

| Site | Assertion |
|---|---|
| FAS:159 | le bilan additionne les messages attribués à d'autres avant et après l'aperçu (à côté de S2) |
| FAS:160 | le bilan compte juste les messages écartés entre l'aperçu et la confirmation (à côté de S2) |
| FAP:24 | une action inconnue est refusée (`FolderActionTests`) |
| FAS:58 | l'aperçu de « Vider » est déjà refusé à un délégataire, avant toute confirmation |
| EFS:358 | après un refus de mise en file, la réponse tracée est l'erreur, pas « queued » |
| FAS:269 | après un échec partiel, les échecs ne sont pas comptés aussi comme ignorés |

**À rejouer contre l'intégration, test seulement si rien ne les voit** : FAS:176 (la mutation exacte de `mutation.json`, seule une
variante a été rejouée), FAS:37 (un aperçu utilisable par une autre personne), IFA:50 (second contrôle du rôle, juste avant de
détruire), `MailHandlingService.cs:253`.

Les autres mutants « sans doute vus par l'intégration » de `mutants.md` ne sont pas rejoués ici : la PR le dit. **Rien à écrire**
pour ceux classés équivalents ou sans intérêt.

## Points de vigilance

- **Le premier sabotage de R1 n'était pas vu par le générateur** : la confirmation applique tout ce que l'application connaît
  alors du dossier, sans recouper avec l'aperçu. Rejouer les **deux** sabotages de R1. Le second doit rougir sur le test intégré ;
  pour le premier (S1), citer le test existant qui le voit.
- Un message « arrivé entre-temps » a deux formes : inconnu de l'application, ou déjà affiché chez un collègue. Le test publié ne
  joue que la première.
- `MarkRead_AsksTheHolderToConfirm_OnlyWhenTheMailboxIsShared` ne joue que la boîte partagée : la ligne B1 apporte l'autre moitié
  de son nom.
- Le constat E1 (un délégataire détruit une sélection de la Corbeille) est un défaut ouvert : aucun test ne doit affirmer que
  c'est permis.
- `FolderOperationsEndToEndTests` entière prend plus de dix minutes : viser les tests par leur nom, puis finir par la suite.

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

- **Les tests rouges** (`ActionsGroupeesTestsRouges.cs.txt` : un par constat, E1 à E8) ne s'intègrent pas ici : ils partent avec
  la task corrective de leur constat.
- **Les constats E1 à E8 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.
- **Les quatre questions à trancher** du rapport : aucun test ne préjuge de la réponse.

## Definition of Done

- [x] Partie A : les 8 tests verts sont intégrés, chacun rejoué sur son défaut (R1, S2 à S7, S9, S10)
- [x] Partie B : les 5 lignes sont couvertes, dans l'ordre du tableau
- [x] Partie C : les 6 assertions sont ajoutées
- [x] Les deux sabotages de R1, FAS:176, FAS:37, IFA:50 et `MailHandlingService.cs:253` ont chacun un verdict : vu par {test}, ou test ajouté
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

1. `dotnet test tests/mss.mail.application.tests --filter "FullyQualifiedName~FolderAction"` : vert.
2. `dotnet test tests/mss.mail.integration.tests` filtré sur les tests ajoutés (noms dans la PR) : vert.
3. Dans `FolderActionService.cs`, ligne 92, remplacer « ou » par « et », relancer le test B1 : il échoue pour « Vider ». Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — des tests vérifient que le journal des actions groupées dit vrai, au nom de la personne réelle (règle 14).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.

## Branches
- `api-mail` (pushed) : chore/hpf-task-643-tests-de-l-epreuve-actions-groupees — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-643-tests-de-l-epreuve-actions-groupees

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Timings

*(généré par `tools/timing/report.sh --task task-643 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 41 s | — | — | — | — |
| /develop | ok | 55 min 13 s | 3 (2 min 10 s) | 2 (1 h 25 min) | — | api-mail 3B/2T, reprise 1 |
| /review-code | ok | 1 min 23 s | — | — | — | — |
| /sonar | ok | 20 min 57 s | 1 (1 min 34 s) | 8 (46 min 20 s) | 2 (1 min 22 s) | 1 itération(s), api-mail 1B/8T |
| /mutation | skipped | 0.6 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | dépôt non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | dépôt non touché |
| /e2e | ok | 2 min 41 s | — | — | — | e2e ×2 (2 min 29 s) |
| /review | ok | 58 s | — | — | — | — |
| **Total cycle** | | **1 h 21 min** | **4 (3 min 44 s)** | **10 (2 h 12 min)** | **2 (1 min 22 s)** | |

## Develop log

- Repo : `api-mail` seul, tests seulement (`src/` intact, vérifié par `git diff --stat origin/develop`).
- Serena : non utilisé, sans objet (aucun code de production modifié ; sites donnés par `mutation.json`).
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Aide : sans objet (aucun comportement ne change ; `aide.py check` vert)
- Contrats : `contract_impact.py check` sans impact sur les trois consommateurs.
- Passe qualité §Q : lecture partagée de l'aperçu (`ReadPreviewAsync`), `UndoFolderAsync` rend le bilan, une assertion raccourcie.
  Faite sans sous-agents (consigne du worker). S4 et FAS:269 rejoués après elle.

### Défaut → test → preuve rouge

Chaque mutation a été posée dans `src/`, compilée (0 erreur), jouée, puis restaurée. (I) intégration, (U) unitaire.
Abréviations : voir l'Objectif, plus GRD = `FolderOperationsEndToEndTests.FolderActionGuards.cs`, SRV = `FolderActionServiceTests.cs`.

| Défaut | Mutation jouée | Test | Assertion tombée |
|---|---|---|---|
| R1, serveur (IFA:58) | la recherche ignore les messages demandés | (I) GRD `AFolderAction_NeverTouchesAMessageThatReachedTheServerAfterThePreview` | le message arrivé après est lu : attendu `False`, reçu `True` |
| R1, application (S1, FAS:151) | `subset = current.Items` | **déjà vu** : (I) `FolderAction_DelegateReadsThree_OneIndexedTrace_AndUndoLeavesLaterMailAlone`, (U) `Handle_OnlySuccessfulConfirmedTargetsAreAudited` | 3 attendus, 4 traités |
| S2 (FAS:158) | `+` → `-` | (U) SRV `Apply_AReportFlaggedAfterThePreview_IsAddedToThePendingCount` | `(3, 1, 2)` attendu, `(1, 1, 0)` |
| S3 (FAS:129) | « et » → « ou » | (U) SRV `Apply_AMessageAssignedToThePersonWhoActs_IsHandled` | `(2, 0)` attendu, `(1, 1)` |
| S4 (FAS:96) | `!= 1` → `== 1` | (I) GRD `MarkRead_AsksTheHolderToConfirm_OnlyWhenTheMailboxIsShared` | confirmation attendue, absente |
| S5 (FAS:176, variante) | `At == saved.At` → `!= null`, seule | (I) GRD `FolderUndo_LeavesAMessageHandledSinceByAnotherPerson_AndCountsItAside` | 200 attendu, 409 (la seconde garde, au dépôt, refuse toute l'annulation) |
| S5, les deux gardes | la même, plus `h.At >= expectedAt` au dépôt | le même | bilan `(2, 1)` attendu, `(3, 0)` |
| S6 (MHS:156) | `withThread: true` | (I) GRD `HandlingATagView_LeavesTheEarlierMessagesOfTheThreadOutsideTheView` | le message hors de la vue est dans le résultat |
| S7 (`ImapService.cs:4316`) | `Success = false` | (I) GRD `ABulkDelete_IsTracedAsASuccessForEachMessage` | 2 traces sur 2 en échec |
| S9 (FAS:259) | toujours « traité » | (I) GRD `AFolderHandling_ItsUndoIsToHandle_AndAPartialOneIsNotASuccess` | `MailMarkedToHandle` attendu, `MailMarkedHandled` |
| S10 (FAS:266) | « et » → « ou » | le même | échec attendu, succès |
| B1 (FAS:92) | « ou » → « et », puis `!=` → `==` | (I) GRD `FolderAction_AHolderAloneOnTheMailbox_ConfirmsEverythingButMarkRead` (3 cas) | « Vider » et « traité » : confirmation attendue, absente ; `==` : les 3 cas |
| B2 (FAS:150) | refus retiré | (I) GRD `Apply_WithThePreviewOfAnotherActionOrFolder_IsRefusedAndChangesNothing` (2 cas) | 409 attendu, 200 (« vider » a détruit 1 message) |
| B3 (FAS:266) | `failed != 0`, puis `Count != requested` | (I) GRD `AFolderAction_CompletedForEveryMessage_IsTracedAsASuccessOfItsAuthor` | succès attendu, échec |
| B4 (FAS:83-84) | « ou » → « et » ; action inversée ; `Any` → `All` ; refus retiré | (U) SRV `Preview_AFolderNotFullyKnownYet_IsRefusedAndChangesNothing` (2 cas) | aucun refus levé (les 4 mutants) |
| B5 (IFA:31-32) | `!=` → `==` ; refus retiré | (U) `ImapServiceFolderTreeCacheTests.ReadFolderFlagsAsync_WhenTheFolderChangesDuringTheRead_IsRefusedAndChangesNothing` | aucun refus levé (les 2) |
| C FAS:159 | `+` → `-` | (U) SRV `Apply_AMessageAssignedToAnotherAfterThePreview_IsAddedToTheAssignedCount` | `(3, 1, 2)` attendu, `(1, 1, 0)` |
| C FAS:160 | `+` → `-` | (U) SRV `Apply_MessagesSetAsideBeforeAndAfterThePreview_AreAllCountedOnce` | `(4, 1, 3)` attendu, `(2, 1, 1)` |
| C FAP:24 | `false` → `true` | (U) `FolderActionTests.Check_AnUnknownAction_IsRefusedEvenToTheHolder` | aucun refus levé |
| C FAS:58 | contrôle retiré | (I) `FolderAction_Empty_RejectsDelegateAndDeletesOnlyConfirmedTrash`, renforcé | aperçu : 403 attendu, 200 |
| C EFS:358 | toujours « queued » | (U) `ABatch_QueueRefusedMidway_TracesTheFailureWithWhatWasQueued` (4 cas), renforcé | « full » attendu, « queued… » |
| C FAS:269 | `-` → `+` | (I) `FolderAction_HandlingFailure_PreservesUndoOrAuditsOnlyNewReads` (2 cas), renforcé | ignorés : 0 et 1 attendus, 8 et 9 |
| V FAS:176, exacte | `==` → `!=` | **déjà vu** : (I) `FolderAction_UndoRestoresImplicitAndExplicitHandling`, `FolderAction_OutsideCopy_…`, `FolderAction_Handled_RespectsBiologyAssigneeAndEarlierAuthor` | le message n'est pas remis à traiter |
| V FAS:37 | clé vide, commune à tous | **déjà vu** : (I) `FolderAction_DelegateReadsThree_…` | l'aperçu d'une autre personne : 409 attendu, 200 |
| V IFA:50 | contrôle du rôle retiré | vu par rien (43 tests d'intégration verts) → **ajouté** : (U) `ApplyFolderFlagsAsync_EmptyByADelegate_IsRefusedBeforeAnyWrite` | aucun refus levé |
| V MHS:253 | `Except` → `Concat` | vu par rien (136 unitaires, 43 intégration verts) → **ajouté** : (U) `MailHandlingServiceTests.UndoHandledAsync_AMessageThatHadBeenPutBack_IsPutBackWithoutBeingCleared` | l'effacement reçoit aussi le message remis à traiter |

- B4 et B5 sont unitaires : l'état (analyse qui n'aboutit pas, dossier modifié entre deux commandes IMAP) ne se provoque pas de façon
  déterministe sur le vrai serveur. Aucun comportement de route ne change (règle 1b sans objet).
- Non rejoués, comme prévu par la task : les autres mutants que `mutants.md` dit « sans doute vus par l'intégration ».
- Aucun test n'a échoué sur le code actuel : pas de nouveau constat.
- Commits :
  - api-mail : 540d6bcc test(mail): actions groupées et de dossier — tests de l'épreuve, confirmation, refus et journal — task-643
  - api-mail : a07f9dca test(mail): l'annulation d'un « Traité » n'efface pas un message remis à traiter — task-643
  - api-mail : 7279ba67 refactor(mail): simplify pass (/simplify) — task-643
- Build : 0 erreur, 0 avertissement. Suite complète verte : domain 432, infrastructure 799, api 1 600, application 5 281, integration
  1 968 (19 ignorés + 1 déjà présents, aucun `Skip` ajouté).
- Tests ajoutés ou renforcés joués trois fois de suite : 99 unitaires (classes entières) et 16 d'intégration, verts les trois fois.
- Green marked : api-mail
- Amélioration : `conventions/csharp.md`, « rouge-sur-l-assertion-visee » (une seconde garde peut masquer la première).
- Next step : /review task-643 --code

### Reprise 1 après /review

| Constat | Correctif | Preuve rouge |
|---|---|---|
| B1 | `ForgetTraces()` avant le geste tracé dans les quatre tests | canal d'audit rempli avant le geste : sans l'appel, les quatre tests rougissent sur un journal vide ; avec, verts |
| S1 | aucun code à changer, preuve ajoutée | `SearchQuery.All` pour « Vider » seulement : rouge sur l'assertion « Corbeille » |
| S2, auteur | aucun code à changer, preuve ajoutée | remise à traiter de tous les messages après le calcul du bilan (garde du dépôt neutralisée) : rouge sur « DELEGUE », lu null |
| S2, trace | aucun code à changer, preuve ajoutée | trace écrite avec tous les messages du plan : rouge sur l'absence du message du collègue |

- Prévention : `conventions/csharp.md`, `canal-d-audit-borne-de-la-fixture` (Occurrences 2, preuve rouge décrite).
- Validation sur `139f0df4` : build sans avertissement, tests ajoutés verts trois fois, suite complète verte (0 échec, intégration 1968).
- Serena : non utilisé pendant la reprise, sans objet (aucun symbole de production changé).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relu : `git diff origin/develop...7279ba67`, 7 fichiers de tests, par l'agent `reviewer`. Serena : utilisé (3 recherches).
- Contrats : api-mcp, client-mobile, client-angular, aucun impact. Aide : sans objet.
- Règle 1b : aucun comportement ne change. Parties A (8/8), B (5/5), C (6/6) et verdicts livrés. Rien n'affirme E1 à E8.

#### À corriger par la reprise

- **B1 (bloquant)** : les quatre tests de `FolderActionGuards.cs` qui lisent le journal ne vident pas le canal d'audit avant d'agir
  (`canal-d-audit-borne-de-la-fixture`) : verts seuls, rouges si un test voisin a rempli le canal.
- **S1** : l'assertion « Corbeille » du test de R1 n'a jamais été vue rouge, le test s'arrête avant, sur la Réception.
- **S2** : dans `FolderUndo_…`, l'auteur et la trace n'ont pas été vus rouges, seul le bilan.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- **approved at** : `api-mail` 139f0df40afcde7e85ed21ffce13bf4ebe923ad2
- Relu : le diff de la reprise d'abord (`7279ba67..139f0df4`), puis l'ensemble, par l'agent `reviewer`. Serena : utilisé (2 recherches).
- B1, S1 et S2 corrigés, preuves rouges jugées crédibles à la lecture du code. Aucune récidive, aucun arbitrage humain.
- Contrats : api-mcp, client-mobile, client-angular, aucun impact. Aide : sans objet.
- Règle 1b : aucun comportement de production ne change.
- Suggestion non bloquante, non traitée : `FolderAction_HandlingFailure_…` (`FolderOperationsEndToEndTests.FolderActions.cs:142`) et
  cinq autres lectures du journal dans ce fichier ne vident pas le canal avant d'agir. Défaut antérieur à la task.
- À faire dans la PR : ajouter au tableau « défaut → test → preuve rouge » les trois preuves de la reprise.

### Passage 3 (validation finale) — APPROVED

- Aucun commit depuis l'approbation (`139f0df4`) : rien de nouveau à relire. `develop` n'a pas avancé, pas de fusion.
- Build + tests : vert de /develop réutilisé (`139f0df4`). `## E2E log` vert, périmètre « socle + 0 scénario », conforme au catalogue.
- Definition of Done : tous les points vérifiés. Contrats : aucun impact ×3. Aide : sans objet.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/475 (label `awaiting-human-merge`)

## Sonar log

- Analyse sur api-mail `139f0df4`, SonarQube 26.12, une analyse, 0 correctif.
- **Fichiers de la task : 0 constat.** new_coverage 97,7 % (cible 95 %), 0 hotspot.
- **Quality Gate : ERROR, à cause de deux `CA1859` (INFO) hors de cette task** : `ImapServiceCoverageTests.cs:449` et `:470`, écrits par
  task-640, déjà sur `develop`. Non corrigés ici : fichier non touché (règle 6), et déjà corrigés sur une autre branche (`a97fc94d`).
- Phase 2 (dette ancienne) : non jouée. La task interdit tout changement sous `src/`.
- Build Release et suite complète avec couverture : verts, 0 échec, intégration en quatre parts parallèles, 16 rapports importés.

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir (2026-12-22) : les écarts viennent du code arrivé sur `develop` depuis.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | ERROR | 2 constats de task-640, 0 de cette task |
| New coverage | 96,9 % | 97,7 % | +0,8 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 11 | +2 (task-640) |
| Coverage (projet) | 97,5 % | 97,6 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## E2E log

Socle + 0 scénarios créés (task de tests : aucun scénario ajouté ni monté de version).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 28 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 25 s |

- Phases : mobile — montage 91 s, suite 45 s, parité 0,4 s, démontage 2 s ; angular — suite 52 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml`, identique à `origin/develop`
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet. Quatre ports encore occupés à la fin du run, libres au contrôle suivant ; aucun conteneur e2e résiduel

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Merged

Mergée le 2027-01-01 par l'humain (`/merge task-643 --i-tested`). Nuit e2e du 2027-01-01 : verte.

- api-mail : `ab54e7678150d923849826d915d1b497752fd3ae` (PR #475) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53210810427
- Code assemblé avec 641 et 642 contrôlé avant le merge : `FolderOperationsEndToEndTests` 254 verts ; `application.tests` 5 299 verts
  deux fois, après un premier passage avec un rouge instable et antérieur à la task
  (`LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`).
