# task-655 — Tests de l'épreuve « réglages et fonctions coupables par la plateforme »

**Repos**: api-mail
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), api-mail `e81b534d` : `rapport.md`, `mutants.md`, `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

L'assistant IA d'une personne n'hérite pas de l'accès d'une autre, et un accès retiré l'est tout de suite. C'est le cas aujourd'hui. Mais
si une modification future le cassait, aucun test ne l'arrêterait. Cette task pose ces tests. Rien ne change à l'écran.

## Objectif

Intégrer les 8 tests verts de l'épreuve et couvrir les défauts que `mutants.md` laisse à vérifier. Score de départ : 167 mutants vus sur
297 (56,2 %), tests unitaires seuls : 18 survivants et 112 sans test unitaire.

URS = `UserSettingsRepository.cs`, AAR = `AssistantAccessRepository.cs`, dans `src/Infrastructure/Repositories/MailDb/`.

## Partie A — Tests verts à intégrer (8 méthodes, 10 cas, d'intégration)

`ReglagesTestsVerts.cs.txt`, nouveau fichier partiel de `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests` :

| Test publié (`AjoutReglages_…`) | Défaut | Effet si le code casse |
|---|---|---|
| `R2_EnLectureSeule_UnPostParLAssistantEstRefuse_EtRienNeChange` | R2, `AssistantAccessGuardMiddleware.cs` | l'assistant modifie des données |
| `R4_ChangerUnSeulReglage_NEnModifieAucunAutre` | R4, URS:223 | un choix retombe à son défaut sans signal |
| `R5_LeNiveauResteACelleQuiLAChoisi_CacheCompris` | R5, AAR:23 | l'assistant d'un délégataire hérite de l'accès du titulaire |
| `R6_UnNiveauInconnuEnBaseVautDesactive` (3 cas) | R6, AAR:83 | une valeur future ouvre un accès |
| `S2_LesChoixDAvisRelusDuCacheSontCeuxDeLaPersonne` | S2, URS:111 | ses choix d'avis disparaissent à la seconde lecture |
| `S4_SansTitulaire_UnMembreRegleLIdentiteDeLaBoite` | S4, `MailboxSenderIdentityService.cs:74` | plus personne ne peut changer l'identité |
| `S5_UnAccesRetireEstRefuseDesLaRequeteSuivante_CacheCompris` | S5, AAR:78 | l'assistant garde l'accès 30 s |
| `S6_UneIdentiteChangeeEstRelueAussitot_CacheCompris` | S6, URS:220 | l'ancien nom part encore pendant 5 min |

## Cause commune de quatre manques : le cache du banc n'a pas de mémoire

Le banc d'intégration remplace le cache par un substitut qui ne retient rien. Un réglage périmé, ou partagé entre deux personnes par le
cache, n'y paraît **jamais**. R5, S2, S5 et S6 en viennent.

- Les tests publiés utilisent un montage avec le vrai cache sur Redis (`WithRealCache`). Il est intégré comme aide **réutilisable** du
  banc, pas recopié dans chaque test.
- Le substitut du banc ordinaire ne change pas ici : le remplacer partout toucherait près de 2 000 tests.
- **Prévention** (règle d'or 1) : une consigne dans `conventions/csharp.md` : un comportement qui dépend du cache se prouve avec le vrai
  cache. Ce fichier est dans le plan de contrôle : le pousser par `lane.sh sync`, comme les autres consignes apprises.

## Partie B — À rejouer contre l'intégration, test seulement si rien ne les voit

| Site | Changement | Effet si le code casse |
|---|---|---|
| AAR:76 | transaction non validée | le niveau choisi n'est pas enregistré |
| URS:158 | clé du cache de l'identité vidée | l'identité d'une boîte servie à une autre |
| URS:173 | `==` → `!=` sur la boîte | l'identité lue est celle d'une autre ligne |
| `NotificationPreferencesFilter.cs:35` | `false` → `true` | seuls les messages urgents préviennent |
| `AssistantController.cs:84` | refus du canal inversé | l'assistant change son propre niveau |
| `AssistantController.cs:89` | contrôle du niveau affaibli | un niveau inconnu est enregistré |
| `MailboxSenderIdentityService.cs:57` | contrôle du titulaire inversé | un délégataire change l'identité du titulaire |
| `MailboxAgingThresholdsRepository.cs:60` | copie des seuils retirée | les seuils enregistrés ne changent pas |

AAR:38 et URS:214 sont visés par les tests verts R5 et S6 : confirmer qu'ils les voient.

Les autres dépôts et contrôleurs de la liste n'ont pas été rejoués : la PR le dit. **Rien à écrire** pour les textes de journal, les noms de
portée et les contrôles de null.

## Points de vigilance

- Le défaut S4 fait aussi rougir le test S6 : prouver chaque test sur **son** défaut.
- task-650 change `UserSettingsRepository.cs`. Aucun test ajouté ici ne doit affirmer ce qu'elle corrige : ligne en double, illisible ou
  vide. Si elle est mergée avant, rejouer les défauts sur le nouveau code.
- E2 et E4 sont des défauts ouverts au registre : aucun test ne doit affirmer que c'est permis.
- `FolderOperationsEndToEndTests` entière prend plus de dix minutes : viser les tests par leur nom, puis finir par la suite.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans `src/`, le
   test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les mutations exactes sont
   dans `mutation.json`.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Si un test d'intégration voit déjà le défaut, ne rien
   écrire et citer ce test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas et ne s'ajuste pas au défaut : il est
   signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation. Un mutant dont le
   code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom en anglais `Méthode_Contexte_Résultat`, sans identifiant de campagne (`R1_`, `S5_`, `AjoutReglages_`),
   espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test existant peut être renforcé plutôt que doublé. Le nombre de tests est une prévision ; la liste des **défauts à couvrir** est
   ferme.

## Hors périmètre

- **Les tests rouges** (`ReglagesTestsRouges.cs.txt`) : ceux de E3, E5, E6 et E7 partent avec task-650, celui de E1 avec task-651. Ceux de E2 et
  E4 restent dans le dossier de campagne.
- **Le générateur** : task-645.
- **Aucun code de production** : rien ne change sous `src/`.

## Definition of Done

- [x] Partie A : les 8 tests verts (10 cas) sont intégrés, chacun rejoué sur son défaut (R2, R4, R5, R6, S2, S4, S5, S6)
- [x] Le montage avec le vrai cache est une aide du banc, réutilisable, et n'altère pas les tests existants
- [x] Partie B : les 8 lignes ont chacune un verdict, ainsi que AAR:38 et URS:214
- [x] Consigne sur le cache ajoutée dans `conventions/csharp.md`
- [x] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [x] La PR porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y compris ceux « déjà vus
      par {test} » ou « sans objet »
- [x] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/` (dépôt api-mail)
- [x] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [x] Build sans erreur, et suites entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [x] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [x] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR) : vert.
2. Dans `AssistantAccessRepository.cs`, retirer l'effacement du cache après un changement de niveau, relancer le test de l'accès retiré :
   il échoue. Restaurer.
3. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — qualité interne
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — patients et messages synthétiques seulement
- **Authentification PS** : non applicable — identités fictives du banc
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test
- **Interop CI-SIS** : non applicable — aucun échange réel
- **Tracé PGSSI-S** : inchangé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-650-reglages-fiables-ligne-illisible-et (task-650 en done-) → develop @9404dfa2.

- `api-mail` (pushed) : chore/hpf-task-655-tests-de-l-epreuve-reglages — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-655-tests-de-l-epreuve-reglages

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/486 (`awaiting-human-merge`)

## Timings

*(généré par `tools/timing/report.sh --task task-655 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 56 s | — | — | — | — |
| /develop | ok | 38 min 18 s | 8 (4 min 17 s) | 32 (1 h 42 min) | — | api-mail 8B/32T, reprise 1 |
| /review-code | ok | 1 min 54 s | — | — | — | — |
| /sonar | ok | 20 min 40 s | 1 (1 min 57 s) | 11 (1 h 03 min) | 2 (1 min 19 s) | 1 itération(s), api-mail 1B/11T |
| /mutation | skipped | 6.2 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | client non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client non touché |
| /e2e | ok | 7 min 43 s | 1 (1 min 32 s) | — | — | api-mail 1B/0T, e2e ×2 (3 min 29 s), socle + 2 apportés par develop |
| /review | ok | 39 min 53 s | 2 (1 min 21 s) | 30 (2 h 44 min) | — | api-mail 2B/30T |
| **Total cycle** | | **1 h 49 min** | **12 (9 min 09 s)** | **73 (5 h 30 min)** | **2 (1 min 19 s)** | |

## Develop log

- Repos touched : api-mail, tests seulement (`git diff --stat origin/develop` : 6 fichiers, tous sous `tests/`)
- DTOs published : no DTO change. Interop : no interop change
- Serena : non utilisé (aucun code de production modifié, sites donnés par la fiche), `git grep`
- frontend-design : sans objet. Aide : sans objet (`aide.py check` : aucune fiche périmée)
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular)
- Passe qualité (/simplify) : un nettoyage, le montage de l'équipe « assistant » avec cache fusionné dans `StartAccessTeamAsync`
  (paramètre facultatif). Quatre angles relus sans agent : le brief du worker les exclut. R5 et S5 rejoués rouges ensuite.
- task-650 n'est pas mergée : les défauts sont rejoués sur le code de `develop` d'avant elle (`9404dfa2`), et aucun test ajouté n'affirme ce
  qu'elle corrige.

### Preuves rouges

Méthode : une copie `git worktree` jetable, où chaque défaut est posé à sa place dans `src/` et activé un par un. Le clone de travail n'a
jamais été muté. Sans défaut, tout est vert (11 cas ajoutés, 60 cas existants rejoués).

**Partie A et cache** — `FolderOperationsEndToEndTests.SettingsIsolation.cs`

| Défaut | Test | Preuve rouge (assertion échouée) |
|---|---|---|
| R2, garde : seules les suppressions refusées | `PostingThroughTheChannel_WithAReadOnlySetting_IsRefused_AndChangesNothing` | attendu 403, reçu 200 |
| R4, URS `SaveSettingsAsync` : mode conversation remis à son défaut | `SavingSettings_WithOneChange_KeepsEveryOtherChoice` | `mailViewMode` attendu 1, lu 0 |
| R5, AAR:23 : clé du cache sans la personne | `ReadingTheAccessLevel_AfterAnotherPersonOfTheMailbox_NeverServesHerLevel` | attendu `None`, lu `ReadWrite` |
| R6, AAR:83-84 : `Enum.IsDefined` retiré | `ReadingTheAccessLevel_WhenTheStoredValueIsUnknown_IsDisabled_AndTheChannelIsRefused` (3 cas) | attendu `None`, lu la valeur brute |
| S2, URS:111 : `??=` → `=` | `ReadingTheNoticeChoices_FromTheCache_ServesThoseOfThePerson` | `enableNewMail` attendu true, lu false |
| S4, MSI:74 : `\|\|` → `&&` | `SavingTheSenderIdentity_OnAMailboxWithoutHolder_IsOpenToItsMembers` | attendu 200, reçu 403 |
| S5, AAR:78 : cache non vidé | `WithdrawingTheAccess_IsEnforcedFromTheNextRequest_EvenWhenTheLevelWasCached` | attendu 403, reçu 200 |
| S6, URS:220 : cache non vidé | `ChangingTheSenderIdentity_IsReadBackAtOnce_EvenWhenTheFormerOneWasCached` | attendu « Dominique », lu « Camille » |

S4, seconde mutation de la ligne 74 (`== Holder` → `!= Holder`) : déjà vue par
`SharedMailboxIntegrationTests.TheSenderIdentity_SetByTheHolder_IsReadByTheDelegate_WhoCannotChangeIt` (le titulaire reçoit 403).

**Partie B** — rejouée d'abord contre les tests d'intégration existants

| Défaut | Verdict | Preuve rouge |
|---|---|---|
| AAR:76, transaction non validée | déjà vu par `ChangingTheSetting_FromTheApplication_IsReadBack_…` | attendu `ReadWrite`, lu `None` |
| URS:158, clé de l'identité vidée | **non vu** (60 tests verts) → test ajouté `ReadingTheSenderIdentity_AfterAnotherMailbox_NeverServesTheOtherOne` | attendu « Camille », lu « Dominique », l'identité de l'autre boîte |
| URS:173, `==` → `!=` sur la boîte | déjà vu par `SharedMailboxIntegrationTests.TheSenderIdentity_SetByTheHolder_…` | attendu « Titulaire », lu null |
| `NotificationPreferencesFilter.cs:35`, `false` → `true` | déjà vu par `APersonWhoNeverChose_GetsTheBiologyNoticeOnly_…` | attendu (False, True, False, False, False), lu (False, True, True, False, False) |
| `AssistantController.cs:84`, refus du canal inversé | déjà vu par `ChangingTheSetting_FromTheApplication_…` | attendu 200, reçu 403 |
| `AssistantController.cs:89`, contrôle du niveau affaibli (les 4 mutations) | déjà vues par `ChangingTheSetting_WithAnUnknownLevelOrNoBody_Is400_…` et `ChangingTheSetting_FromTheApplication_…` | `\|\|` → `&&` : attendu 400, reçu 200 ; les 3 autres : attendu 200, reçu 400 |
| MSI:57, contrôle du titulaire inversé | déjà vu par `SharedMailboxIntegrationTests.TheSenderIdentity_SetByTheHolder_…` | le titulaire reçoit 403 |
| `MailboxAgingThresholdsRepository.cs:60`, copie retirée | déjà vu par `WithoutASetting_TheDefaultsAreRead_…` | courrier attendu (2, 5, 8), lu (3, 7, 14) |
| AAR:38, `==` → `!=` sur la personne | vu par le test R5, et déjà par `ChangingTheSetting_FromTheApplication_…` | attendu `ReadWrite`, lu `None` |
| URS:214, mise à jour de l'identité retirée | non vu par l'existant, vu par le test S6 | attendu « Dominique », lu « Camille » |

Les autres dépôts et contrôleurs de la liste de mutants n'ont pas été rejoués.

### Écarts aux tests publiés

- **S4 et S6** : le test publié simulait le registre commun, qui décide justement du droit de modifier. Il est ici le vrai, avec un membre
  rattaché à une boîte organisationnelle (`conventions/csharp.md`, `integration-simule-la-couche-affirmee`).
- **Tests « cache compris »** : `AssertServedByTheCacheAsync` affirme que la seconde lecture vient bien du cache, sur la clé éprouvée
  (corrigé par la reprise 1).
- **Aide du banc** : `UseCaseFixture.CreateRealCache()` et `UseCaseHttpHost.UseRealCache(…)`. Les trois montages à la main du dossier `UseCases`
  (`KeepFolderListInCache`, `UseTheRealPatientCache`, `PatientCacheAcrossMailboxes…`) l'utilisent, sans changement de comportement.
- **Prévention** : consigne `cache-prouve-par-le-vrai-cache` dans `conventions/csharp.md`.
- Aucun test ajouté n'échoue sur le code actuel : aucun constat nouveau.

### Validation

- Commits : api-mail `bbe82ec8` (tests), `1e73ba8a` (passe qualité), poussés.
- Build : 0 erreur, 0 avertissement.
- Suites : `domain` 473, `application` 5 337 (1 ignoré), `infrastructure` 801, `api` 1 604, toutes vertes. `integration`, jouée en quatre lots
  disjoints : 2 032 verts, 19 ignorés (déjà là), **1 rouge**.
- Les 11 cas ajoutés sont passés trois fois de suite (une fois dans la suite, deux fois seuls).
- **Le rouge est hors du diff et présent sur `develop`** :
  `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`. Sur une copie d'`origin/develop`
  (`9404dfa2`), lancé seul : rouge 4 fois sur 4. Le vert d'api-mail n'est donc **pas** marqué (`green.py`).
- Cause lue dans `PostgresTenantRegistryClient.AttachMailboxCoreAsync` : un appel qui perd la course sur l'index unique reçoit le
  rattachement du gagnant, alors que le test attend un refus. Les deux réponses portent le **même** identifiant, et une seule ligne existe en base.

### Reprise 1 après /review

Méthode inchangée : copie `git worktree` jetable, un défaut activé à la fois, retirée ensuite. Sans défaut, les 6 tests touchés sont verts.

- **B1** : la prémisse lisait `TotalHits`, que la résolution de la personne fait monter à chaque requête. `HitRecordingCache` (nouveau, même
  dossier) retient les clés servies, et `AssertServedByTheCacheAsync` affirme un succès sous le préfixe éprouvé. Prémisse vue rouge en
  retirant l'écriture au cache (`SetAsync`) de chaque dépôt, « La seconde lecture n'a rien reçu du cache sous … » :
  - URS `GetSettingsAsync` : le test S2 (`usersettings:`) ;
  - URS `GetMailboxSenderIdentityAsync` : le test S6 et celui d'URS:158 (`mailbox-sender:`) ;
  - AAR:43 : les tests R5 et S5 (`assistant-access:`).

  Les défauts R5, S2, S5, S6 et URS:158 restent rouges ensuite, sur les mêmes valeurs. Consigne corrigée dans `conventions/csharp.md`.
- **B2** : `SignedInHandler` renommé `MemberSignInHandler`. Aucune branche distante ne porte ce nom, ni celui des autres aides ajoutées.
- **B3** : rejouée sur le test final, la preuve d'URS:158 était bien notée : attendu « Camille », lu « Dominique ». Avec une clé commune,
  l'enregistrement de la seconde boîte vide la clé puis **relit** l'identité pour répondre : la clé porte alors « Dominique », et c'est la
  **première** boîte qui reçoit l'identité de l'autre.
- **S1** : `SavingSettings_WithOneChange_…` pose maintenant tous les réglages hors de leur défaut, et l'affirme : un réglage ajouté plus tard
  et oublié fait échouer le test en le nommant. Seule exception, `maxAttachmentSizeBytes`, que le serveur impose. Vu rouge sur deux réglages
  que l'ancienne version ne posait pas : langue (attendu 1, lu 0) et animations de l'anneau (attendu false, lu true).
- **S2** : `PatientCacheAcrossMailboxesEndToEndTests` prend `fixture.CreateRealCache()`. Ses 3 tests sont verts.

Validation (`de918e0e`, poussé) : build 0 erreur, 0 avertissement. Suites rejouées entières : `domain` 473, `application` 5 337, `infrastructure`
801, `api` 1 604, `integration` 2 033 en quatre lots, toutes vertes. Le test du registre, rouge au premier tour, est passé **dans** la suite
cette fois, puis rouge 3 fois sur 3 lancé seul juste après, sur le même binaire. Rien ne l'a corrigé : il dépend de l'ordre de la course. Le vert
n'est donc toujours **pas** marqué.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relu à : api-mail `1e73ba8a`
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (5 recherches), `git grep` pour les branches non mergées et le SDK.
- Contrats : api-mcp, client-mobile, client-angular, aucun impact. Aide : sans objet.

#### À corriger par la reprise

- **B1** : `AssertServedByTheCacheAsync` compte les succès de toutes les clés. Chaque lecture résout d'abord la personne par le même cache
  (`user:id:…`) : la prémisse est toujours vraie. L'affirmer sur la clé éprouvée, la voir rouge, corriger la consigne.
- **B2** : `SignedInHandler` est déclaré aussi par la branche de task-650, dans la même classe partielle. Aucun conflit git, mais `develop` ne
  compilerait plus après les deux merges. Renommer.
- **B3** : la preuve rouge d'URS:158 paraît inversée. La rejouer sur le test final et dire ce qu'elle montre.
- **S1** : `SavingSettings_WithOneChange_…` ne pose pas tous les réglages hors de leur défaut, alors que son commentaire le dit.
- **S2** : `PatientCacheAcrossMailboxesEndToEndTests.SharedCache()` recopie encore le montage du cache.

#### Arbitrage humain

Aucun sur le diff.

### Passage 2 (revue anticipée) — APPROVED

- approved at : api-mail `de918e0e` (diff de la reprise `1e73ba8a..de918e0e` lu en premier)
- Relecteur : agent `reviewer`. Serena : utilisé (3 recherches), `git grep` pour les branches non mergées et le SDK.
- Contrats : api-mcp, client-mobile, client-angular, aucun impact. Aide : sans objet.
- B1, B2, B3, S1, S2 corrigés, aucune récidive. Règle 1b : aucun comportement de production ne change ; chaque défaut a son test et sa preuve
  rouge, tables du `## Develop log`.
- Suggestions non bloquantes : `AssertServedByTheCacheAsync` est privée à la classe, à porter par `HitRecordingCache` au prochain test d'une autre
  classe ; après le merge de task-650, réunir ses aides du banc avec celles-ci.
- À porter par la validation finale : le test instable du registre, et le tableau défaut → test → preuve dans la PR.

### Passage 3 (validation finale) — ARRÊT, décision humaine attendue

- Code : api-mail `e134ee52`. Depuis l'approbation (`de918e0e`), seule la fusion d'`origin/develop` s'est ajoutée, sans conflit ni résolution
  (`git show --remerge-diff` vide) : pas de code nouveau à relire, relecteur non relancé.
- Build : 0 erreur, 0 avertissement. Suite complète : 1 rouge, hors du diff, et deux tests instables rouges sur `develop`.
  Détail et décision attendue : `questions/task-655.md`. **Aucune PR ouverte.**
- DOD : tout est coché sauf « suites entières vertes » et le tableau de la PR, qui part avec elle (tables du `## Develop log`).
- E2E vert (socle + 2 apportés par `develop`, aucun scénario ajouté par la task). Contrats : aucun impact pour les trois consommateurs. Aide : sans objet.
- Le rouge d'`infrastructure` vient de dix lots de tests lancés en parallèle : ce projet a un délai réel de 3 s, il se joue sans charge.

### Passage 4 (validation finale) — APPROVED

- Décision humaine du 2027-01-02 : option 1 (`questions/task-655.md`). La PR nomme en tête les trois tests rouges hors du diff.
- Code : api-mail `3eea5d57`, seconde fusion d'`origin/develop` (`8abcec2d`, task-645, tests seulement), sans conflit. `src/` et `e2e/` inchangés
  depuis `/e2e` : son vert tient. Pas de code nouveau de la task, relecteur non relancé.
- Build : 0 erreur, 0 avertissement. Suites, 0 rouge au dernier tir : `domain` 473, `application` 5 448, `infrastructure` 801, `api` 1 604,
  `integration` 2 082 (19 ignorés).
- `integration` jouée deux fois : au premier tir, un quatrième test rouge, `SearchBiologyFilterFromCda…FiltersOnly_NotBiology_…`, causé par les
  lots parallèles de la forge qui partageaient un dossier de sortie. Reproduit en dossier partagé, jamais en dossiers séparés. Dit dans la PR.
- Le vert n'est pas marqué (`green.py`) : deux tests restent instables.
- Contrats : aucun impact pour les trois consommateurs. Aide : sans objet. Nuit e2e du 2027-01-02 : verte.

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, new_coverage = 98,0 % (118 lignes à couvrir, toutes venues de `develop` : la task n'a pas de
  code de production), 0 problème nouveau
- Phase 1, corrigés : 0. Tests ajoutés : 0
- Phase 2 (dette ancienne) : non jouée (best-effort), aucun fichier de la task concerné
- Analyses : 1, sur `de918e0e`. 11 rapports de couverture sur 11.
- Suite pendant l'analyse : 10 248 cas, 1 rouge, hors du diff : `MailClientSessionManagerCoverageTests.LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (code nouveau) | OK | OK | = |
| New coverage | 98,7 % | 98,0 % | -0,7 |
| Problèmes nouveaux | 0 | 0 | = |
| Bugs / Vulnérabilités / Smells | 11 / 4 / 9 | 11 / 4 / 9 | = |
| Hotspots à revoir | 0 | 0 | = |
| Coverage projet | 97,6 % | 97,6 % | = |
| Duplication | 0,2 % | 0,2 % | = |
| Fiabilité / Sécurité / Maintenabilité | C / D / A | C / D / A | = |

La baseline est la dernière analyse de ce serveur, celle de la branche de task-650 : l'écart de new coverage vient de son code, absent d'ici.

**Deux tests instables, hors du diff.** Le vert d'api-mail n'est **pas** marqué.
- `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` : vert dans cette analyse, rouge seul.
- `MailClientSessionManagerCoverageTests.Lock…_WhenCancelledAsTheLockIsGranted_…` (deux variantes) : ils libèrent le verrou **puis** annulent
  l'attente, et attendent toujours une annulation. L'attente peut finir avant : rien ne l'en empêche. Lancés seuls : rouge 4 fois sur 5. Suite
  `application` entière : vert 4 fois sur 5. Déjà signalés par les tasks 376, 530, 532, 537, 627, 630, 635, 643 et 644.

## E2E log

Socle + 0 scénario créé + 2 apportés par la fusion de `develop` — E2E-SIGNATURE-002, E2E-SIGNATURE-003 (task-648).

> **Fusion avant les voies** : `develop` a reçu task-648 pendant le cycle, et les deux clients portaient déjà ses scénarios. Le catalogue de la
> branche ne les connaissait pas encore. `origin/develop` (`f1b3279f`) a donc été fusionné ici, sans conflit, et non à l'étape 8 de `/review` :
> api-mail `de918e0e` → `e134ee52`. Build vert, 63 tests d'intégration ciblés verts. La suite entière est rejouée par `/review`.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 28 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 4 scénarios verts, 0 rouge | 3 min 26 s |

- Phases : mobile — montage 91 s, suite 91 s, parité 0,4 s, démontage 2 s ; angular — attente du backend 92 s, suite 113 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (aucun changement de la task)
- Quarantaines : aucune. Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (aucun conteneur e2e résiduel ; quatre ports encore occupés à la fin du démontage, libres au contrôle suivant)

Socle + 2 scénarios créés : E2E-SIGNATURE-002, E2E-SIGNATURE-003

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-002 | 1 | headless | Choisir « Aucune signature » envoie le message sans signature | ✅ | ✅ |
| E2E-SIGNATURE-003 | 1 | headless | Un brouillon préparé par la délégataire part avec la seule signature du titulaire | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.
