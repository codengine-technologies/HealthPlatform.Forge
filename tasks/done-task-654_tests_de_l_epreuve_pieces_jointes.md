# task-654 — Tests de l'épreuve « pièces jointes et lecture MIME »

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), api-mail `e81b534d` : `rapport.md`, `mutants.md`, `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

Deux comptes rendus qui portent le même nom sont bien listés tous les deux, et chacun s'ouvre avec son contenu. C'est le cas
aujourd'hui. Mais si une modification future en faisait disparaître un, aucun test ne l'arrêterait. Cette task pose ces tests. Rien ne
change à l'écran.

## Objectif

Intégrer les 4 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 165 mutants
vus sur 238 (69,3 %), tests unitaires seuls.

IS = `ImapService.cs`, OMS = `OutgoingMailService.cs`, MC = `MailController.cs`, SI = `ServiceImplementation.cs`.

## Partie A — Tests verts à intégrer (4 méthodes, d'intégration)

`PiecesJointesTestsVerts.cs.txt`, dans `tests/mss.mail.integration.tests/` :

| Test publié | Défaut |
|---|---|
| `R1_DeuxPiecesDeMemeNom_SontListeesToutesLesDeux` | R1, `EmailAddressHelper.cs:109` : une des deux homonymes disparaît |
| `R5_LExportPdf_CiteChaquePieceJointe` | R5, `MailExportService.cs:127` : le PDF s'arrête à trois noms |
| `S5_UnHprimPlaceDansLeCorps_SeTelecharge` | S5, IS:3813 : le résultat de laboratoire est listé mais ne s'ouvre pas |
| `S7_OuvrirLaSecondeHomonyme_NeChangePasLaPremiere` | S7, IS:3824 : la première rend ensuite le contenu de la seconde |

Le test R5 relit le PDF : il demande **`PdfPig`** au projet d'intégration. Le paquet est déjà utilisé par
`mss.mail.application.tests` : même version, déjà gérée au niveau de la solution.

## Partie B — Assertions à ajouter (4 défauts)

| # | Site | Comportement attendu, que le test affirme |
|---|---|---|
| 1 | OMS:176 | une référence de pièce sans dossier, ou sans numéro de message, est refusée avec un motif (400), rien ne part |
| 2 | MC:1042 et 1045 | le ZIP sort en « pièce jointe », avec son nom |
| 3 | IS:3812 (ordre inversé) | une pièce jointe et une partie du corps de même nom : la pièce jointe est servie d'abord |
| 4 | OMS:207 | une pièce transférée garde son type |

## Partie C — À rejouer contre l'intégration, test seulement si rien ne les voit

MC:830 ; SI:190 (trois mutants) ; IS:3730, 3802, 3803 et 3813. Chacun reçoit un verdict : vu par un test cité, ou test ajouté.

**Déjà vus, rien à écrire** : S2, S3, S4, S6, S8 et S10. Rien non plus pour ceux classés équivalents ou sans intérêt.

## Points de vigilance

- **task-647 et task-652 changent ce code.** Aucun test ajouté ici ne doit affirmer un comportement qu'elles corrigent : fichier du
  corps non listé, pièce sans nom, message joint, pièce vide ou ZIP incomplet. EAH:111 et IS:3690 partent avec task-652.
- Si l'une d'elles est mergée avant, rejouer chaque défaut sur le nouveau code.
- Les tests rouges publiés utilisent les aides du fichier vert. Si task-647 les a déjà intégrées, les reprendre sans copie.
- Le nettoyage d'un grand corps HTML dépasse sa limite de temps quand plusieurs lots tournent : ce n'est pas un défaut de cette task.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`, plus la référence à `PdfPig` dans le projet d'intégration.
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

- **Les tests rouges** (`PiecesJointesTestsRouges.cs.txt`) : ceux de E1, E2 et E8 partent avec task-647, ceux de E3, E4, E6 et E7 avec
  task-652. Les autres constats sont au registre ou non retenus.
- **Le générateur** : task-645.
- **Aucun code de production** : rien ne change sous `src/`.

## Definition of Done

- [x] Partie A : les 4 tests verts sont intégrés, chacun rejoué sur son défaut (R1, R5, S5, S7)
- [x] Partie B : les 4 lignes sont couvertes
- [x] Partie C : les 8 mutants ont chacun un verdict
- [x] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [x] La PR porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y compris ceux « déjà vus
      par {test} » ou « sans objet »
- [x] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`, projet de tests compris
- [x] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [x] Build sans erreur, et suites entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [x] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [x] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR) : vert.
2. Dans `MailExportService.cs`, limiter la liste des pièces du PDF à trois, relancer le test de l'export : il échoue. Restaurer.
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
> **Pré-flight** : bascule de `api-mail`, `client-mobile` et `client-angular` depuis fix/hpf-task-649-corbeille-delegataire-et-journal-de (task-649 en done-) → develop @9404dfa2, develop @cff56b53, feature/nova-mss-weda-integration @e7c00e3b.
- `api-mail` (pushed) : chore/hpf-task-654-tests-de-l-epreuve-pieces-jointes — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-654-tests-de-l-epreuve-pieces-jointes

## Develop log

- Repos touched : api-mail (tests seuls, rien sous `src/`)
- DTOs / interop / SDK published : aucun changement
- Commits : `test(mail): tests de l'épreuve « pièces jointes et lecture MIME »`, puis `f4c9337c` passe /simplify
- Base : api-mail `9404dfa2`. task-647 est mergée, task-652 ne l'est pas. Chaque défaut a été rejoué sur ce nouveau code.
- Nouveaux : `UseCases/AttachmentReadingEndToEndTests.cs` (partie A), `UseCases/ReceivedFiles.cs` (harnais repris de `FilesInMessageBodyEndToEndTests`, partagé). Renforcés : `FilesInMessageBodyEndToEndTests`, `SendPathsEndToEndTests`, `MailAttachmentDownloadIntegrationTests`.

### Défaut → test → preuve rouge

Méthode : copie `git worktree` jetable, chaque défaut derrière une variable d'environnement, un seul build. Un compteur prouve que chaque mutation a été exécutée. Le `src/` de la branche n'a jamais été modifié.

| Défaut | Test | Rouge constaté |
|---|---|---|
| R1, homonyme retirée de la liste (`EmailAddressHelper.ExtractAttachments`) | `GetMail_TwoAttachmentsOfTheSameName_ListsBoth` | attendu `["scan.pdf", "scan.pdf"]`, reçu `["scan.pdf"]` |
| R5, PDF arrêté à trois noms (`MailExportService`) | `ExportPdf_FiveAttachments_NamesEachOfThem` | `resultats.csv` et `ordonnance.pdf` absents du texte du PDF |
| S5, plus de recherche dans le corps (`FindAttachmentPartAsync`) | `DownloadAttachment_AnHprimPlacedInTheBody_ReturnsItsContent` | attendu 200, reçu 404 « Attachment not found » |
| S7, écriture toujours sur la première homonyme (`WriteCachedAttachmentAsync`) | `DownloadAttachment_TheSecondHomonymFirst_LeavesTheFirstIntact` | contenu de la première = celui de la seconde |
| B1, OMS:176, `\|\|` devenu `&&` (dossier / numéro) | `AMessageWithAnAttachmentWithoutContent_Is400ProblemJson_AndNothingLeaves` (théorie, 3 lignes) | sans numéro : 500 au lieu de 400. Sans dossier : autre motif |
| B1, OMS:176, `part is null &&` dossier vide | même test, ligne sans dossier | « …reprise d'un message n'a pas pu ê… » au lieu du motif attendu |
| B2, MC:1042, nom de l'archive vide | `DownloadAttachmentsZip_IsServedAsAnAttachmentToSave_UnderItsNeutralName` | attendu `pieces-jointes-4343.zip`, reçu null |
| B2, MC:1045, `inline: true` | même test | attendu `attachment`, reçu `inline` |
| B3, IS:3812, ordre inversé (au téléchargement seul, puis dans `VisibleAttachments`) | `TwoFilesOfTheSameName_OneInTheBody_OneAttached_EachGivesItsOwnContent`, renforcé : la pièce jointe d'abord | dans les deux formes, le contenu du fichier du corps est servi au rang 0 |
| B4, OMS:207, toujours le type relu, ou `!= null` | `AForwardedPart_KeepsItsType("image/png")` | attendu `image/png`, reçu `application/pdf` |
| B4, sens inverse : type annoncé vide non remplacé | `AForwardedPart_KeepsItsType("")` | attendu `application/pdf`, reçu `application/octet-stream` |

### Partie C — verdicts

| Mutant | Verdict | Assertion échouée |
|---|---|---|
| MC:830, rang 0 refusé | vu par `FilesInMessageBodyEndToEndTests.APdfPlacedInTheBody_IsListed_AndDownloadsByteForByte` | attendu 200, reçu 400 « occurrence must be zero or positive » |
| SI:190, toujours la première | vu par `MailAttachmentDownloadIntegrationTests.DownloadAttachment_WithOccurrenceOne_ReturnsTheSecondHomonym` | le contenu reçu est celui de la première |
| SI:190, condition inversée | vu par le même test | même assertion |
| SI:190, toujours l'appel avec rang | sans effet pour le médecin : l'appel sans rang délègue au rang 0. Vu en unitaire par `MailControllerTests.DownloadAttachment_HappyPath_ReturnsFileStream` | le substitut ne répond qu'à l'appel sans rang : `NullReferenceException` dans l'action |
| IS:3730, dossier non ouvert | vu par `APdfPlacedInTheBody_IsListed_AndDownloadsByteForByte` | attendu 200, reçu 500 |
| IS:3802, aucun message demandé | vu par le même test | attendu 200, reçu 404 |
| IS:3803, structure non demandée | vu par le même test | attendu 200, reçu 404 |
| IS:3813, nom différent | sans objet tel quel : task-647 a fondu les deux recherches en une. Sur le filtre restant, vu par `DownloadAttachment_WithoutOccurrence_ReturnsTheFirstHomonym` | attendu OK, reçu NotFound |

### Défauts déjà vus avant cette task — rejoués pour nommer le test

| Défaut | Vu par (test existant) | Rouge constaté |
|---|---|---|
| S2, MC:864, rang demandé ignoré | `MailAttachmentDownloadIntegrationTests.DownloadAttachment_WithOccurrenceOne_ReturnsTheSecondHomonym` | le contenu reçu est celui de la première |
| S3, MC:948, trace du téléchargement retirée | `AttachmentsAndRemoteContentEndToEndTests.ADelegateDownloadsThePdf_TheTraceNamesTheDelegate` | aucune trace `AttachmentDownload` (liste vide) |
| S4, EAH:111, nom toujours vide | `FilesInMessageBodyEndToEndTests.TheDisplayedText_IsNeverListed_EvenNamed` | attendu `lettre de sortie.pdf`, reçu un nom vide |
| S6, IS:3819, relit toujours la première homonyme | `AttachmentsAndRemoteContentEndToEndTests.AHtmlPartNamedLikeTheDocumentPdf_IsServedAsOctetStream_AndThePdfIsReachedByItsIdentifier` | une seule pièce attendue dans ce type, deux reçues |
| S8, IS:3856, pièce vide mise en base | `AttachmentBytesReadEndToEndTests.TheWholePatientFolder_ListsTheAttachments_WithoutReadingTheirContent` | le contrôle du montage échoue : aucune pièce n'a son contenu en base |
| S10, OMS:173, pièce présente relue comme une référence | `DraftingEndToEndTests.SendMail_WithAPdf_DeliversItWithItsType` | attendu 200, reçu 400 « Une pièce jointe n'a pas de contenu » |

Depuis task-647, S5 et S7 sont aussi vus par des tests existants ; les tests de la partie A sont intégrés quand même, comme la DOD le demande.

- Constats (tests qui échouent sur le code actuel) : aucun.
- À savoir : PdfPig passe de 0.1.13 (transitif) à 0.1.16 dans le seul projet d'intégration, comme dans `mss.mail.application.tests`.
- Serena : non utilisé, aucune méthode de production modifiée ; recherche par git grep
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Aide : sans objet (aucun comportement changé ; `aide.py check` rend 0)
- contract_impact : api-mcp, client-mobile et client-angular, aucun impact
- Passe qualité (/simplify) : appliquée, harnais dupliqué mis en commun (3 fichiers)
- Stabilité : tests ajoutés ou renforcés joués trois fois de suite, 11/11 à chaque fois
- Suites entières, vertes : application 5 337 (1 ignoré), domain 473, infrastructure 801, api 1 604, integration 2 031 (19 ignorés), soit 0 échec. Aucun `Skip` ajouté. Intégration jouée en cinq lots parallèles.
- DOD self-check : 10/10 (diff limité à `tests/`, aucune donnée réelle)
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-654 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- `approved at` : api-mail `f4c9337c`
- Relecteur : sous-agent `reviewer`, aucun bloquant, trois suggestions. Serena : utilisé (3 recherches), complété par git grep.
- Règle 1b : aucun comportement de production ne change. Chaque défaut des parties A et B a son test et sa preuve rouge (table du `## Develop log`).
- Contrats : api-mcp, client-mobile et client-angular, aucun impact. Aide : sans objet.
- Suggestions :
  - PdfPig 0.1.16 dans le projet d'intégration, 0.1.13 (transitif) dans `src/` : signalé dans la PR, demandé par la task ;
  - `AForwardedPart_KeepsItsType` garde le type **annoncé** par le client, pas celui de l'original : le commentaire du test le dit, nom gardé ;
  - assertions échouées de la partie C : ajoutées à la table.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /sonar réutilisé (api-mail `f4c9337c`, Release, suites entières).
- Aucun commit depuis l'approbation du passage 1 : rien de nouveau à relire. Branche à jour avec `develop`, aucun conflit.
- DOD : 10/10. La ligne « déjà vus par {test} » n'était pas tenue : la fiche citait `mutants.md` sans nommer de test. Les six défauts ont été rejoués et leurs tests nommés (table du `## Develop log`).
- E2E : vert, socle + 0 scénario créé. Contrats : aucun impact pour api-mcp, client-mobile et client-angular. Aide : sans objet.

## Sonar log

Une analyse, aucun correctif nécessaire (commit analysé `f4c9337c`). La task ne change que des tests.

| KPI | Baseline | Final |
|---|---|---|
| Quality Gate | OK | **OK** |
| Nouvelles violations | 0 | 0 |
| Couverture du nouveau code | 99,1 % | 96,9 % (cible 95 %) |
| Duplication du nouveau code | — | 0,0 % |
| Bugs | 11 | 11 |
| Vulnérabilités | 4 | 4 |
| Points de sécurité à revoir | 0 | 0 |
| Code smells | 9 | 9 |
| Couverture globale | 97,6 % | 97,6 % |
| Duplication globale | 0,2 % | 0,2 % |
| Notes fiabilité / sécurité / maintenabilité | C / D / A | C / D / A |

- **Couverture du nouveau code en baisse, sans lien avec la task** : la période « nouveau code » du serveur est une
  fenêtre glissante d'un jour. Elle ne contient plus que 56 lignes de production à couvrir, toutes venues de tasks déjà
  mergées : 0 ligne découverte, 3 branches sur 40 (`MedicalSourceParts.cs`, `MessageBodyFiles.cs`).
- Suites jouées en Release avec couverture (11 rapports sur 11) : application 5337 verts (1 ignoré), domain 473,
  infrastructure 801, api 1604, intégration 2031 verts (19 ignorés). Aucun rouge.
- Dette ancienne (11 bugs, 4 vulnérabilités, 9 smells) non traitée : hors du périmètre de cette task de tests.

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Lint log

- `/lint-angular` : sauté, client-angular non touché.
- `/lint-mobile` : sauté, client-mobile non touché.

## E2E log

Socle + 0 scénario créé.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché (tests) | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 04 s |
| angular | api-mail touché (tests) | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 02 s |

- Phases : mobile — montage 118 s, suite 43 s, parité 1 s, démontage 2 s ; angular — montage commun 120 s, suite 61 s,
  parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par elle)
- Quarantaines : aucune
- Divergences ouvertes : aucune dans le périmètre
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

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/482 — label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-654 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 42 s | — | — | — | — |
| /develop | ok | 31 min 41 s | 4 (2 min 19 s) | 3 (18 min 32 s) | — | api-mail 4B/3T |
| /review-code | ok | 2 min 47 s | — | — | — | — |
| /sonar | ok | 22 min 58 s | 1 (1 min 50 s) | 1 (18 min 13 s) | 2 (1 min 34 s) | 1 itération(s), api-mail 1B/1T |
| /mutation | skipped | 4.8 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production d'api-mail modifié |
| /lint-angular | skipped | 0.2 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 23 s | — | — | — | e2e ×2 (3 min 05 s) |
| /review | ok | 8 min 06 s | — | — | — | — |
| **Total cycle** | | **1 h 09 min** | **5 (4 min 09 s)** | **4 (36 min 46 s)** | **2 (1 min 34 s)** | |

Autres commandes mesurées : restore ×1 (5.2 s)
