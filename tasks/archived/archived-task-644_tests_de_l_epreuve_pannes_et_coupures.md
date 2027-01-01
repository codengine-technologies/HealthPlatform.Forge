# task-644 — Tests de l'épreuve « pannes et coupures »

**Repos**: api-mail
**Couloir**: forge-5
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-pannes-coupures/` (commit `11deea6a`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

La messagerie coupe pendant que vous supprimez un message ou juste après un envoi. L'application doit dire que c'est une panne,
réessayer la copie dans « Envoyés », et noter au journal ce qui s'est vraiment passé. Une partie de ces points n'est gardée par aucun
test. Cette task les ajoute. Rien ne change à l'écran.

## Objectif

Intégrer les 7 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 238
mutants vus sur 310 (76,8 %), tests unitaires seuls. 27 méritent un test : 8 sont couverts par les tests publiés, **19 restent**.

## Partie A — Tests verts à intégrer (7 méthodes, unitaires)

`PannesTestsVerts.cs.txt`, projet `tests/mss.mail.application.tests` :

| Test publié | Défaut (`src/Application/Services/Implementation/`) |
|---|---|
| `Supprimer_MessagerieInjoignable_ResteUneIndisponibilite` | S1, `ImapService.cs:3888` |
| `Supprimer_MessageDejaParti_NeVidePasLesAutresMessagesMarques` | S2, `ImapService.cs:4028` |
| `Supprimer_OublieLesListesDesDeuxDossiers` | S3, `ImapService.cs:4041` et `4042`, **chacun seul** |
| `SupprimerUnDossier_OublieLArbreDesDossiers` | S4, `ImapFolderService.cs:562` |
| `CopieEnvoyes_LesReprisesSontEspacees` | S5, `SentArchiveService.cs:89` |
| `Supprimer_TraceUneReussite` | S6, `ImapService.cs:4049` |
| `Supprimer_MessageDejaParti_OublieLArbreDesDossiers` | S7, `ImapService.cs:4027` |

S2 et S3 sont déjà vus par des tests d'`api.tests` : ils entrent quand même, comme garde directe. Ces sept tests n'ont **pas**
besoin d'`harnais.diff.txt` ni de `Coupure.cs.txt`, qui servent au générateur et arrivent avec task-645.

## Partie B — Tests à écrire, par priorité (8 prévus, 2 renforcés)

| # | Site | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | `SentArchiveService.cs:95` (2 mutants) | une copie « Envoyés » abandonnée est comptée une fois, sous le nom `failed` | 1 |
| 2 | `SentArchiveService.cs:71` (2) | une copie réussie du premier coup est comptée `success` ; après une reprise, `retried` | 1 (2 cas) |
| 3 | `SentArchiveService.cs:79` (3), `83` | la première reprise attend le **premier** délai, la seconde le second, et rien n'attend après le dernier essai | renforcer S5 |
| 4 | `SmtpService.cs:154` (3) | la trace d'un envoi en échec garde ses destinataires ; sans liste de destinataires, la trace est écrite quand même | 1 (2 cas) |
| 5 | `ImapService.cs:4055` (2), `4096`, `4098` | la trace d'une mise à la corbeille garde les destinataires et dit la commande réelle : MOVE, ou copie de repli si le serveur refuse MOVE | renforcer S6 (2 cas) |
| 6 | `ImapFolderService.cs:709` | la trace d'un déplacement en échec dit d'où vers où | 1 |
| 7 | `ImapFolderService.cs:357` | un nom de dossier avec un caractère de contrôle ou « / » est refusé, et rien n'est envoyé au serveur | 1 (2 cas) |
| 8 | `ImapFolderService.cs:725` | sans UIDPLUS, si le serveur nomme les messages déplacés, seuls ceux-là sont comptés déplacés | 1 |
| 9 | `ImapFolderService.cs:724` | sans liste rendue par le serveur, la réponse contient une liste vide, pas « rien » | 1 |
| 10 | parcours assemblé des lignes 4 et 5 | par la vraie route, sur un envoi en échec et sur une mise à la corbeille, le journal porte les destinataires et la personne réelle. Règle 3 d'abord : si un test d'intégration l'affirme déjà, le citer | 1 |

**Rien à écrire** pour les 45 mutants classés équivalents ou sans intérêt. Parmi eux, `ImapService.cs:4093` et `4110` sont
du code mort présumé : à signaler dans la PR, **pas** à retirer ici.

## Points de vigilance

- **Tests de durée** (S5) : une VM chargée est lente. Des délais courts, une borne basse stricte et une borne haute large ;
  pour distinguer les deux délais, les choisir très différents plutôt que de serrer la borne.
- **Vérifier que chaque défaut est bien posé.** S7 touche les mêmes lignes que S2 et avait manqué dans un tir groupé.
- **Un test instable peut « garder » un défaut à tort** : `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`
  a rougi une fois sur le code intact. Son rouge ne prouve rien.
- La fermeture qui efface (`CloseAsync(true)`) est interdite partout par un test d'architecture d'`api.tests`.
- E15 et E16 (copie « Envoyés » absente ou en double) sont des questions ouvertes : les tests 1 à 3 affirment le comptage et
  l'espacement actuels, pas le nombre d'essais.
- La suite d'intégration entière dure environ 46 min : la jouer une fois, à la fin.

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

- **Les tests rouges** (`PannesTestsRouges.cs.txt`) ne s'intègrent pas ici : ils partent avec la task corrective de leur constat. Le
  seul publié, `TemoinPieceJointe`, prouve l'observation hors règles du rapport.
- **Les constats E1 à E16 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.

## Definition of Done

- [x] Partie A : les 7 tests verts sont intégrés, chacun rejoué sur son défaut (S1 à S7)
- [x] Partie B : les 10 lignes sont couvertes ; les 19 mutants restants ont chacun un verdict
- [x] Les tests de durée passent dix fois de suite, suite `application` entière en parallèle
- [x] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [x] La PR api-mail porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y
      compris ceux « déjà vus par {test} » ou « sans objet »
- [x] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`
- [x] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [x] Build sans erreur, et suites existantes entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [x] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [x] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail` :

1. `dotnet test tests/mss.mail.application.tests` : vert.
2. Dans `SentArchiveService.cs`, ligne 95, retirer le comptage de l'abandon, relancer le test B1 : il échoue. Restaurer.
3. Dans `ImapService.cs`, ligne 4049, remplacer `true` par `false`, relancer le test S6 : il échoue. Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — des tests vérifient que la trace d'un envoi, d'un déplacement ou d'une mise à la corbeille dit vrai.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.

## Branches
- `api-mail` (pushed) : chore/hpf-task-644-tests-de-l-epreuve-pannes-et-coupures — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-644-tests-de-l-epreuve-pannes-et-coupures

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Timings

*(généré par `tools/timing/report.sh --task task-644 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 08 s | — | — | — | — |
| /develop | ok | 35 min 08 s | 2 (1 min 44 s) | 17 (50 min 43 s) | — | api-mail 2B/17T |
| /review-code | ok | 3 min 22 s | — | — | — | — |
| /sonar | ok | 47 min 29 s | 2 (3 min 13 s) | 17 (1 h 45 min) | 4 (2 min 53 s) | 2 itération(s), api-mail 2B/17T |
| /mutation | skipped | 4.1 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.6 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.3 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 58 s | — | — | — | e2e ×2 (3 min 22 s), socle vert, parité verte |
| /review | ok | 1 min 45 s | — | — | — | — |
| **Total cycle** | | **1 h 32 min** | **4 (4 min 57 s)** | **34 (2 h 36 min)** | **4 (2 min 53 s)** | |

## Develop log

- Repos touched : api-mail, tests seulement (`git diff --stat origin/develop` : 8 fichiers sous `tests/`, +328 / −6)
- DTOs published : no DTO change. Interop : no interop change
- Commits : api-mail `e3e9eabe` test(mail): garder les pannes et coupures…
- Serena : non utilisé (aucun code de production modifié, fichiers et lignes donnés par la fiche), `git grep`
- frontend-design : sans objet. Aide : sans objet (aucun comportement ne change ; `aide.py check` : aucune fiche périmée)
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular)
- Passe qualité (/simplify) : no change (api-mail). Quatre angles relus sans agent : le brief du worker les exclut, diff de tests.

### Preuves rouges

Méthode : une copie `git worktree` jetable, où chaque défaut est posé à sa place exacte dans `src/`, activé un par un. Le clone de
travail n'a jamais été muté. Sans défaut : tout est vert. Chaque rouge est lu sur l'assertion visée.

| Défaut | Test | Preuve rouge (assertion échouée) |
|---|---|---|
| S1 `ImapService:3888` | `DeleteEmailAsync_MailServerUnreachable_StaysUnavailable` | attendu `Unavailable`, reçu `Error` |
| S2 `ImapService:4028` (ferme en effaçant) | `DeleteEmailAsync_MessageAlreadyGone_NeverExpungesTheOtherMarkedMessages` | `CloseAsync(true)` reçu |
| S3 `ImapService:4041`, seul | `DeleteEmailAsync_MovedToTrash_ForgetsTheCachedListsOfBothFolders` | liste du dossier de départ non oubliée |
| S3 `ImapService:4042`, seul | même test | liste de la corbeille non oubliée |
| S4 `ImapFolderService:562` | `DeleteFolderAsync_DeletedOnTheServer_ForgetsTheCachedFolderTree` | arbre non oublié |
| S5 `SentArchiveService:89` | `ArchiveWithRetryAsync_EveryAttemptFails_WaitsEachDelayInOrderAndNothingAfterTheLastAttempt` | premier écart 11 ms (attendu ≥ 125) |
| S6 `ImapService:4049` | `DeleteEmailAsync_MovedToTrash_TracesASuccessWithTheRecipientsAndTheRealCommand` | `Success` attendu vrai, reçu faux |
| S7 `ImapService:4027` | `DeletingAMessage_AlreadyGoneFromTheServer_ForgetsTheCachedFolderTree` | arbre non oublié |
| B1 `SentArchiveService:95` retiré | `ArchiveWithRetryAsync_EveryAttemptFails_CountsOneFailedCopy` | attendu (1, 0, 0), reçu (0, 0, 0) |
| B1 `SentArchiveService:95` nom vide | même test | attendu (1, 0, 0), reçu (0, 0, 0) |
| B2 `SentArchiveService:71` toujours `retried` | `ArchiveWithRetryAsync_CopyArchived_CountsWhetherARetryWasNeeded` | attendu (1, 0, 0), reçu (0, 1, 0) |
| B2 `SentArchiveService:71` nom vide | même test | attendu (1, 0, 0), reçu (0, 0, 0) |
| B3 `SentArchiveService:79` `>` | test S5 renforcé | premier écart 10 ms |
| B3 `SentArchiveService:79` condition inversée | test S5 renforcé | premier écart 10 ms |
| B3 `SentArchiveService:79` `<=` | test S5 renforcé | 2 002 ms après le dernier essai (attendu < 1 900) |
| B3 `SentArchiveService:83` Max | test S5 renforcé | premier écart 2 019 ms (attendu < 1 900) |
| B4 `SmtpService:154` séparateur | `SendMailAsync_TransmissionFails_TracesTheFailureWithItsRecipients` | adresses collées |
| B4 `SmtpService:154` liste perdue | même test, et B10 envoi | destinataires vides |
| B4 `SmtpService:154` `?? []` retiré | **aucun : équivalent** | **resté vert** : `MailSendRules.CheckEnvelope` refuse (400) un envoi sans « À » avant la transmission, ce code n'est jamais atteint avec une liste absente |
| B5 `ImapService:4055` liste perdue | test S6 renforcé (2 cas), et B10 corbeille | destinataires `null` |
| B5 `ImapService:4055` séparateur | test S6 renforcé | adresses collées |
| B5 `ImapService:4096` | test S6 renforcé (cas MOVE), et B10 corbeille | `COPY…` au lieu de `MOVE…` |
| B5 `ImapService:4098` | test S6 renforcé (cas MOVE) | commande vide |
| B6 `ImapFolderService:709` | `MoveEmailAsync_WhenUnexpectedErrorOccurs_AuditsFailureDetailsAndReturnsError` renforcé | trajet vide |
| B7 `ImapFolderService:357` | `CreateFolderAsync_NameWithAControlCharacterOrASlash_IsRefusedBeforeAnyServerCall` (2 cas) | attendu `Invalid`, reçu `Ok` |
| B8 `ImapFolderService:725` | `BulkMoveEmailsAsync_PartialMapFromAServerWithoutUidPlus_CountsOnlyTheNamedMessagesMoved` | attendu [8], reçu [7, 8] |
| B9 `ImapFolderService:724` | `BulkMoveEmailsAsync_ServerReturnsNoMap_AnswersAnEmptyListOfNewUids` | `NewUids` null |
| B10 envoi refusé, par la vraie route | `ADelegatesRefusedSend_IsReadInTheJournal_WithItsRecipientsAndTheDelegatesName` | destinataires vides ; RPPS de l'auteur retiré : tuple différent |
| B10 corbeille, par la vraie route | `ADelegatesMoveToTrash_IsReadInTheJournal_WithTheRecipientsAndTheRealCommand` | destinataires `null` ; RPPS de l'auteur retiré : tuple différent |

- **Constat** : la ligne 4 prévoyait un second cas, « sans liste de destinataires, la trace est écrite quand même ». Un tel envoi
  n'existe pas (refusé en 400 avant la transmission). Le test aurait éprouvé un état impossible : il n'est pas écrit.
- **Règle 3** : aucun test d'intégration n'affirmait les destinataires d'une trace d'envoi ou de mise à la corbeille
  (`ToAddresses` n'y est lu que pour les accusés de lecture). Les deux tests B10 sont donc écrits.
- **B10, ce qui est simulé** : le serveur SMTP de l'opérateur seulement, pour l'envoi refusé (GreenMail accepte tout destinataire).
- `DeleteEmailAsync_WhenMoveIsRejected_AuditsTheCopyFallbackAsync` est devenu le cas « MOVE refusé » du test S6, assertions gardées.
- **Code mort présumé, à signaler dans la PR, non retiré** : `ImapService:4093` et `4110` (`fetchFailedButPresent` toujours faux).

### Suites

- Build de la solution : 0 erreur, 0 avertissement.
- `domain` 432, `infrastructure` 799, `api` 1 600, `application` 5 286 (1 ignoré, déjà présent) : vertes.
- `integration` : jouée une fois, entière, en quatre parts complémentaires et simultanées (11 min) : 1 958 réussis, 19 ignorés déjà
  présents, 0 échec. Les deux tests B10, trois fois : verts.
- Tests de durée : suite `application` entière jouée dix fois, dont neuf par deux à la fois. **Les tests ajoutés sont verts dix fois sur
  dix.** Quatre passages ont un rouge ailleurs, sur deux tests que cette task ne touche pas :
  `HtmlBodySanitizerAllowlistTests.Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime` (trois fois, mesure de temps, seulement quand
  une autre suite charge la machine) et `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows` (une fois, instable
  signalé par la fiche).
- DOD self-check : 10/10, avec l'écart de la ligne 4 dit plus haut (verdict « équivalent »).
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-644 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `e3e9eabe4a33eeb8ebbfe12d918d2ef4a254c9b3`
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (4 recherches), complété par `git grep`.
- Règle 1b : la table du `## Develop log` a été confrontée au code, aucun manque. B10 (deux comportements atteignables par une route) :
  `ADelegatesRefusedSend_…` et `ADelegatesMoveToTrash_…`, vraie pile, journal relu par sa route, vus rouges.
- Confirmé par la relecture : 4 (`?? []`) est équivalent ; `ImapService:4093` et `4110` sont du code mort présumé.
- Contrats : api-mcp, client-mobile, client-angular : aucun impact. Aide : sans objet (aucune fiche périmée).
- Aucun parcours du médecin créé ni modifié : pas de scénario e2e attendu.

Suggestions, non bloquantes :
- `FolderOperationsEndToEndTests.JournalRecipients.cs:24` : le commentaire devrait dire que l'identité et le cache sont posés par le harnais.
- même fichier, ligne 80 : une égalité stricte garderait aussi la fin de la commande (déjà affirmée en unitaire).
- `SentArchiveServiceTests`, résumé de classe : « Délais de reprise réduits à zéro » ne vaut plus pour le test de durée.

### Passage 2 (validation finale) — APPROVED

- approved at : api-mail `d6402e2dd465fafe2d43ef33dde2d9d41bd6c261` (diff `e3e9eabe..d6402e2d` : CA1859 ×2, deux commentaires)
- Relecteur : agent `reviewer`. Serena : utilisé (2 recherches), complété par `git grep`. Aucun bloquant, aucune suggestion.
- Build + tests : vert de /sonar réutilisé (`d6402e2d`). E2E : vert, socle + 0 scénario, deux rapports exécutés.
- Contrats : aucun impact. Aide : sans objet. DOD : 10/10, la ligne 4 de la partie B avec le verdict « équivalent » pour un mutant.
- `develop` sans commit nouveau : aucune fusion nécessaire.

### Amélioration continue

- Double SMTP qui ne redéfinit pas la surcharge à enveloppe forcée → `conventions/csharp.md`, `double-smtp-enveloppe-forcee`.
- CA1859, récidive de task-640 → compteur à 23 dans `conventions/csharp.md`.
- Couverture d'intégration perdue sans échec quand les tests partent de la `.dll` → mémoire de session du couloir.
- Signal : deux tests à budget de temps de `HtmlBodySanitizerAllowlistTests` rougissent sur machine chargée ou sous couverture → task de
  stabilisation à ouvrir, si l'humain le veut.

## Sonar log

- Analyse sur api-mail `d6402e2d`, SonarQube 26.12.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,8 % (cible 95 %), 0 point nouveau, 0 hotspot.
- Phase 1 — 2 issues corrigées : CA1859 ×2, deux helpers de `ImapServiceCoverageTests.cs` écrits par task-640, fichier que cette task
  modifie (`a97fc94d`). Le commit `d6402e2d` applique deux suggestions de la revue, des commentaires seulement.
- Phase 1 — Tests ajoutés : 0. Phase 2 (dette ancienne) : non jouée (optionnelle, hors du périmètre).
- Deux analyses. La première avait perdu la couverture d'intégration (collecteur introuvable quand les tests se lancent par la `.dll`) :
  ses 86 % ne valent rien. La seconde a les 8 rapports.
- Build et suite complète en Release sur `d6402e2d` : 10 075 réussis, 20 ignorés déjà présents, intégration en quatre parts parallèles.
  **Avec la couverture**, un rouge connu (`Sanitize_AParseWithinTheBudget_IsAnalysed`, budget de temps, déjà vu par task-637) ; à la
  première analyse, `Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime` aussi. Projet `application` rejoué sans couverture : vert.

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir, celle d'une task précédente (2026-12-23).

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,0 % | 97,8 % | +0,8 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## E2E log

Socle + 0 scénario créé (la task n'ajoute ni ne monte aucun scénario).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 21 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 18 s |

- Phases : mobile — montage 141 s, suite 46 s, parité 0,4 s, démontage 2 s ; angular — suite 55 s, parité 0,7 s
- Code joué : api-mail `d6402e2d`, client-mobile `3e83a076` (develop), client-angular `8691cb8e` (branche d'intégration)
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à origin/develop)
- Quarantaines : aucune. Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/472 — `awaiting-human-merge`

## Merged

Mergée le 2027-01-02 par l’humain (`/merge 644 646 --i-tested`). Nuit e2e du 2027-01-01 : verte.

- api-mail : `fbb6cc81580e7b2355d5b882f22f715eb0b2d5d2` (PR #472) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53212943238
- Code assemblé (develop + 644 + 646) contrôlé avant le merge : 8 188 tests unitaires verts ; intégration, un seul rouge sur 2 029,
  `AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge aussi sur `develop` sans les deux PR (4 fois sur 4, lancé seul).
