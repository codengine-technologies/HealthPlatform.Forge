# todo-task-512 — Serveur MCP messagerie : trouver un destinataire (Annuaire Santé, contacts)

**Repos**: api-mcp
**Reprises**: 1
**Couloir**: forge-3
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4). Besoins B3 (écrire à
> un confrère) et B4 (transférer).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/DirectoryTools.cs`,
> `Tools/Views/DirectoryViews.cs`, `Integration/DirectoryToolsTests.cs`, `Infrastructure/Stubs.Directory.cs`.

## Objectif

« Écris à la cardiologue de Vannes » : le modèle trouve l'adresse MSSanté du bon professionnel dans l'Annuaire
Santé, ou dans les contacts de la boîte, et la fait choisir au médecin quand il y en a plusieurs. Il ne devine
jamais une adresse.

## Règles métier

1. **`search_directory(lastName?, firstName?, specialty?, city?, postalCode?, organization?)`** interroge l'Annuaire
   Santé par api-mail (`GET api/v1/Directory/practitioners/search`).
   - Ne rend que les professionnels qui ont une adresse MSSanté (`HasMssAddress = true`).
   - Au moins un critère parmi `lastName`, `organization` et `city`, pour ne pas parcourir l'annuaire.
   - 20 résultats au plus.
   - Chaque résultat porte : nom, prénom, profession, spécialité, structure d'exercice, ville, et les adresses
     MSSanté avec leur type (personnelle ou organisationnelle) quand l'annuaire le donne.
2. **`specialty` est un texte libre** (« cardiologue ») rapproché des libellés de spécialité rendus. Le modèle n'a
   pas à connaître les codes de nomenclature. Le résultat dit quand ce rapprochement a été fait.
3. **`search_contacts(mailbox, query)`** cherche dans les contacts de la boîte (`GET api/v1/Contact/search?q=`),
   20 résultats au plus.
4. **Le RPPS n'est jamais un critère ni un champ rendu par ces outils.** Le nom suffit au médecin pour choisir.
5. **Description et instructions** : en cas d'homonymes ou de plusieurs adresses, le modèle présente les choix au
   médecin et attend sa réponse. Une adresse n'est jamais construite ni devinée.
6. Ces outils sont de **lecture** (niveau « lecture » au moins) : trouver une adresse n'envoie rien.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `search_directory` (`lastName` + `city`) : la requête envoyée à
      api-mail porte les critères et `HasMssAddress=true` ; nom, spécialité, ville et adresses MSSanté sont lus dans
      la sortie structurée ; aucun RPPS n'y figure. Vu rouge (règle 1b) *(règles 1, 4)*
- [ ] Test d'intégration : `specialty: "cardiologue"` ne garde que les résultats dont la spécialité correspond, et
      le dit *(règle 2)*
- [ ] Test d'intégration : sans aucun des trois critères obligatoires → erreur claire, aucun appel à api-mail
      *(règle 1)*
- [ ] Test d'intégration de bout en bout de `search_contacts` : résultats lus, 20 au plus. Vu rouge *(règle 3)*
- [ ] Test d'intégration : annuaire indisponible (503 d'api-mail) → « indisponible », jamais une liste vide
      présentée comme « aucun résultat »
- [ ] Annotations : `ReadOnly`, `Idempotent`. `search_directory` est `OpenWorld` (annuaire externe) ;
      `search_contacts` ne l'est pas
- [ ] README d'api-mcp : les deux outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture seule » ou plus, Annuaire Santé de test joignable.

1. « Trouve l'adresse MSSanté d'un cardiologue à Vannes » : liste de professionnels avec spécialité et adresses,
   sans RPPS.
2. Chercher un nom porté par plusieurs professionnels : l'assistant demande lequel, il ne choisit pas.
3. « Cherche le secrétariat dans mes contacts » : résultats des contacts de la boîte.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture » au moins ; l'annuaire est public. Le RPPS n'est pas exposé à l'assistant
  (minimisation)
- **Interop CI-SIS** : Annuaire Santé (ANS) via le service existant d'api-mail ; aucun nouveau format
- **Tracé PGSSI-S** : annuaire exempt de trace (public), comme dans l'application ; recherche de contacts exempte
  comme dans l'application
- **Consentement patient** : non applicable
- **Référentiels métier** : nomenclature des spécialités de l'annuaire (libellés), rapprochement textuel seulement
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : inchangée — données publiques de l'annuaire ; contacts de la boîte déjà exposés à
  l'application. Les contacts sortent vers l'éditeur du client IA : couvert par l'arbitrage DPO / RSSI de l'EPIC

## Notes techniques (orientations pour /develop, non contractuelles)

- `PractitionerSearchQueryDto` n'accepte que des codes de spécialité : le rapprochement du texte se fait sur les
  libellés des résultats (une page plus large, puis un filtre).
- Routes posées par task-507 (C6). Le type d'adresse vient de `PractitionerDto.Emails` si l'annuaire le distingue ;
  sinon, ne pas l'inventer.

## Branches
- `api-mcp` (pushed) : feat/task-512-mcp-trouver-un-destinataire-annuaire-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-512-mcp-trouver-un-destinataire-annuaire-et

## Develop log

- Repos touched : `api-mcp` (seul repo listé). Aucun changement de contrat : ni DTO, ni interop, ni SDK publiés.
- Serena : non utilisé, le dépôt touché est `api-mcp` (hors périmètre Serena). Recherches dans `api-mail` par `git grep`.
- Commits (`api-mcp`, poussés) :
  - `46d2f76` feat(mcp): trouver un destinataire — search_directory (Annuaire Santé) et search_contacts
  - `ff8433d` refactor(mcp): simplify pass (/simplify)
- Local build / test : `api-mcp` build ✓, suite complète 473/473 ✓ (rejouée après la passe qualité et sur le dernier état poussé).
- `contract_impact.py check` (Step 4c) : api-mcp, client-mobile et client-angular sans impact (api-mail et dtos-mss non touchés).
  La surface d'api-mcp couvre désormais `PractitionerDto`, `ReferenceCodeDto`, `ContactDto`, l'énumération `ContactType`
  (lue par rang) et les trois routes GET (déclarations ajoutées dans `Tools/contracts/contract_impact.py` ; banc de test
  étendu, 36 tests verts). Une constante absente d'un api-mcp d'avant cette task est ignorée : les autres couloirs gardent
  un `check` valide jusqu'au merge.

### Ce que la task demandait et ce que le code d'api-mail imposait (à relire au HAG)

1. **`search_directory` prend un paramètre `mailbox`** (absent de la signature de la règle 1). La route d'annuaire
   d'api-mail n'est pas `[MailboxNotRequired]` : sans `Client-Email`, sa garde de l'assistant
   (`AssistantAccessGuardMiddleware`) lit le niveau d'une boîte inexistante et refuse. La boîte donne aussi le niveau
   « lecture » qu'exige la règle 6.
2. **Ville seule** : api-mail refuse une recherche par lieu seul (`ValidateSearchCriteria`, « localisation seule »), sauf
   avec un **code** de spécialité. Le cas 1 du Manual Test Plan (« un cardiologue à Vannes ») passe donc par la
   nomenclature `GET api/v1/Directory/specialties` (référentiel public, ajouté au catalogue C6 d'`ApiMailRoutes`) : le
   texte y est rapproché des libellés, puis l'annuaire est interrogé par code (3 codes au plus, sinon
   `specialty_too_vague` ; aucun, `specialty_unknown`). Une ville sans spécialité est refusée avant tout appel
   (`directory_criteria_required`). Avec un nom ou une structure, le rapprochement se fait sur les libellés des résultats
   d'une page de 100, comme le proposaient les notes techniques.
3. **Type d'adresse** : `PractitionerDto.Emails` est une liste de chaînes, sans type. Le type n'est donc pas rendu (« ne
   pas l'inventer »).
4. **Adresses et contacts patients écartés** : une adresse `{INS}@patient.mssante.fr` porte l'INS, et la règle
   `RecipientRule` des prompts (task-509) interdit de la proposer. `search_contacts` n'expose ni les contacts de type
   Patient ni ces adresses. Ni RPPS ni INS ne sont déclarés dans les contrats locaux : ils ne sortent jamais.
5. **Issue de la recherche** : l'en-tête `X-Directory-Search-Outcome` d'api-mail est lu. `isComplete` et
   `incompleteReason` le relaient. Une panne partielle qui ne laisse aucun résultat est `directory_unavailable`, comme un 503.

### Tests d'intégration (règle 1b) — vraie pile du serveur MCP, api-mail et proxy simulés, vus rouges par mutation

| Test (`DirectoryToolsTests`) | Mutation | Rouge sur |
|---|---|---|
| `SearchDirectory_ByNameAndCity_SendsTheCriteriaWithHasMssAddress_AndRendersTheAddresses_NeverTheRpps` | M1 `HasMssAddress` retiré | `Param(HasMssAddress)` |
| `SearchDirectory_WithASpecialtyInPlainWords_KeepsOnlyTheMatchingSpecialty_AndSaysSo` | M2 filtre neutralisé | résultats gardés |
| `SearchDirectory_ByCityAndSpecialty_ResolvesTheSpecialtyCode_FromItsLabel` | M3 code non envoyé | `Param(SpecialtyCode)` |
| `SearchDirectory_WithoutTheRequiredCriteria_RefusesClearly_WithoutCallingApiMail` (×3) | M4 garde retirée | `IsError` / code |
| `SearchDirectory_WhenTheDirectoryAnswers503_SaysUnavailable_NeverNoResult` | M5 503 non traduit | code |
| `SearchDirectory_WhenAPartialOutageLeavesNoResult_SaysUnavailable` | M6 liste vide rendue | code |
| `SearchDirectory_WhenTheDirectoryRejectsTheCriteria_SaysSo` | M11 400 non traduit | code |
| `SearchContacts_ReturnsTheMailboxContacts_AtMost20_WithoutRppsInsOrPatient` | M7 plafond retiré, M8 patient rendu | nombre ; type |
| `SearchContacts_WithoutTerms_RefusesClearly_WithoutCallingApiMail` | M10 garde retirée | code |
| `TheRecipientTools_AreReadOnlyIdempotentReads` | M9 `OpenWorld=false` | annotation |

Aussi : `SearchDirectory_WhenTheSearchIsIncomplete_SaysSo_WithTheReason`,
`SearchDirectory_OnAMailboxNotOpenedToTheAssistant_IsRefused_WithoutCallingTheDirectory`, et
`MailToolsTests.EveryTool_Succeeds_AndCallsExactlyTheExpectedReadRoutesOfApiMail`, qui inclut les deux outils et leurs
routes. Tests unitaires : `SpecialtyTextTests` (rapprochement), `DirectoryOutcomeTests` (issue, traduction des erreurs).
Mutations du 2026-12-11, chacune restaurée depuis une copie et redatée (`os.utime`). La série s'est terminée par
« code restauré → 473 verts » après recompilation (voir `mutation-restauree-sans-date`, récidive).

- Passe qualité (/simplify) :
  - Appliquée et commitée : `api-mcp`, 6 fichiers (`ff8433d`). Panne partielle levée en `ToolRefusalException`
    plutôt qu'en faux 503 ; 400 « critères refusés » limité à la recherche ; demande découpée une fois par
    rapprochement ; contacts arrêtés à 21 ; `DirectoryOutcome` réduit à une fonction ; constante d'en-tête reprise dans le stub.
  - Écartées : `Count` et `IsComplete` dérivables (forme du JSON lue par l'assistant), cache de la nomenclature
    (api-mail la met déjà en cache Redis), appels par code en parallèle (quota partagé de l'annuaire), helper de
    connexion commun aux classes de test (hors du diff).
  - Skipped (contract/excluded) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*
- Contrôles mécaniques §Q 2b : 1 S125 attrapé avant le commit, réécrit (compteur incrémenté dans `conventions/csharp.md`).
- DOD self-check : 8/8 critères vérifiables par commande couverts (build et tests, 5 tests d'intégration nommés par la
  DoD, annotations, README marqué « livré (task-512) »).
- Green marked : `api-mcp` (`Tools/green/green.py`, `ff8433da`).
- Next step : /review task-512 --code

### Reprise 1 après /review

Commit `api-mcp` `9010abb` (poussé), suite complète 483/483 verte, vert marqué `9010abb9`. Chaque correctif a été vu rouge par
mutation (fichier restauré puis daté, convention `mutation-restauree-sans-date`, et suite recompilée avant le marquage).

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| B1 | — (code déjà juste, test manquant) | `SearchDirectory_WithMoreThan20Matches_Returns20_AndSaysTheListIsLimited` ; `PageSize=20` affirmé dans `ByNameAndCity…` | R1 `.Take(MaxResults)` retiré → `Equal` 25≠20 ; R2 raison `limit` perdue → `False` ; R4 `PageSize` large sans spécialité → `ByNameAndCity` rouge |
| B2 | stub de nomenclature étendu (4 chirurgies, 2 psychiatries) | `…UnknownSpecialty…` (théorie « astrologue », « médecin »), `…MoreThanThreeCodes_RefusesAsTooVague…`, `…TheNomenclatureAnswers503…`, `…OfTwoCodes_MergesBothSearches_WithoutDuplicate_OrRefiltering` | R7 garde « aucun code » retirée → théorie rouge ; R8 plafond de 3 codes → 99, rouge ; R12 503 non traduit → rouge ; R5 `DistinctBy(SourceId)` retiré → collection différente |
| B3 | — (filtre déjà en place) | `SearchDirectory_NeverRendersAPatientAddress_NorAPractitionerLeftWithoutAddress`, `SearchContacts_NeverRendersAPatientAddress_NorAContactLeftWithoutAddress` | R10 filtre `@patient.mssante.fr` retiré → les deux rouges (`Single` : 2 éléments) |
| B4 | `contract_impact.py` : `MCP_READ_TOKENS` (en-tête `X-Directory-Search-Outcome`, paramètre `q`) ajoutés aux jetons surveillés ; record `ApiPractitionerSearchQuery` → `PractitionerSearchQueryDto` (paramètres nommés par `nameof`) | `test_renaming_the_directory_outcome_header_is_an_impact`, `test_removing_a_criterion_sent_to_the_directory_is_an_impact`, surface étendue | jetons retirés → « aucun impact », rouge ; record mappé sur un autre DTO → rouge |
| S1 | voie « ville seule » : pas de refiltrage par libellé (`SpecialtyFilter.Matches = null`) | `…OfTwoCodes…` (fiche « Neuro-psychiatrie » et fiche sans libellé gardées) | R6 refiltrage réinjecté → rouge |
| S2 | contact sans adresse professionnelle écarté | `SearchContacts_NeverRendersAPatientAddress…` (nom absent du texte brut) | R11 → rouge |
| S3 | `directory_first_name_alone` avant tout appel | `SearchDirectory_WithAFirstNameButNoLastName_RefusesClearly_WithoutCallingApiMail` | R9 → rouge |
| S4 | la raison d'api-mail prime sur `limit` | `SearchDirectory_WhenAPartialOutageAndTheLimitCoincide_SaysThePartialOutage` | R3 ordre inversé → rouge |

- Théorie `WithoutTheRequiredCriteria` : `firstName` retiré, pour que chaque cas soit refusé par sa seule règle de critères et pas par la
  nouvelle garde S3.
- Plan de contrôle : `test_surface_covers_the_thread_and_the_work_counters` (task-511, autre couloir) échouait dans ce couloir, dont
  l'api-mcp ne porte pas get_thread. Le couloir de task-511 a posé la même garde de tolérance entre couloirs pendant la reprise :
  la sienne est gardée à la fusion. Tests de contrat OK (2 skips d'autres couloirs, task-510 et task-511), `check` : aucun impact
  pour les trois consommateurs.
- Contrôles §Q 2b : trois « ; » de commentaire réécrits avant le commit (S125), une ligne de plus de 150 caractères repliée.
- Serena : non utilisé (api-mcp et `Tools/contracts/` hors périmètre Serena), `git grep`.

## E2E log

**E2E : skipped** — aucune voie touchée : la task ne touche que `api-mcp` (ni api-mail, ni client-mobile, ni client-angular, ni
dtos-mss). Le filet de la règle 1b passe par les tests d'intégration d'api-mcp (vraie pile HTTP MCP, api-mail et proxy simulés).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : sous-agent `reviewer` (Opus 5.5), diff `api-mcp` `origin/develop...ff8433d` et plan de contrôle `Tools/contracts/`.
- Serena : utilisé (9 recherches) côté api-mail ; api-mcp et `Tools/contracts/` relus par `git grep` (hors périmètre Serena).
- `contract_impact.py check` : api-mcp aucun impact · client-mobile aucun impact · client-angular aucun impact.
- E2E (4b, clause DoD) : sans objet, aucun parcours médecin de client-mobile ou client-angular touché.
- Hypothèses sur api-mail et dtos-mss (routes, noms des paramètres, en-tête d'issue, `ContactType` en nombre, `PageSize` ≤ 500,
  garde de l'assistant et `mailbox`) : exactes. Règle 14 ✅, minimisation RPPS / INS ✅, `ExchangeAsync` ✅, `FailureFor` ✅.

#### À corriger par la reprise

- **B1** : le plafond de 20 de `search_directory` (règle 1) n'est prouvé par aucun test. Mutation verte : `MaxResults` → `WidePageSize`
  (l.230) et `.Take(MaxResults)` retiré (l.330). Il faut un test d'intégration `lastName` + `specialty` avec plus de 20 correspondances,
  qui lit 20 résultats, `isComplete=false` et `incompleteReason=limit`, plus `PageSize=20` affirmé sans spécialité. Vu rouge.
- **B2** : en intégration, rien ne prouve `specialty_unknown` (nomenclature sans correspondance, ou « médecin »), `specialty_too_vague`
  (plus de 3 codes), le 503 de `Directory/specialties` vu « indisponible », ni la fusion de plusieurs codes avec dédoublonnage par
  `SourceId`. Mutation verte : la garde `codes.Count > MaxSpecialtyCodes` retirée. Tests d'intégration, chacun vu rouge.
- **B3** : le filtre des adresses `@patient.mssante.fr` (porteuses de l'INS) n'est exercé par aucun test. Le seul patient du test des
  contacts est écarté par son type. Il faut un contact Professional et un professionnel de l'annuaire qui portent chacun une adresse
  patient à côté d'une adresse professionnelle : l'adresse patient est absente, l'autre présente. Prouver aussi l'exclusion d'un
  professionnel resté sans adresse. Vu rouge.
- **B4** : `contract_impact.py` ne surveille pas ce qu'api-mcp lit ou envoie hors DTO, à savoir l'en-tête `X-Directory-Search-Outcome`
  et les paramètres `HasMssAddress`, `SpecialtyCode`, `PageSize`, `q`. Si l'en-tête était renommé, une panne partielle passerait pour
  « aucun résultat », et `check` répondrait 0. Il faut ajouter ces jetons à la surface et un cas au test de surface.
- Défauts réels relevés en suggestion, à corriger dans la même passe :
  - **S1** : dans la voie « ville seule », la spécialité est refiltrée sur le libellé alors qu'api-mail a déjà filtré par code.
    `ExtractQualifications` ne garde que la dernière qualification : un professionnel trouvé par SM04 peut être écarté, et une liste
    vide passe pour « aucun résultat ». Ne pas refiltrer quand la recherche s'est faite par code.
  - **S2** : un contact sans adresse professionnelle (par exemple de type Professional avec une seule adresse patient) est rendu, ce qui
    peut faire partir le nom d'un patient. Il faut l'écarter, comme dans l'annuaire.
  - **S3** : `firstName` est envoyé sans `lastName`, et api-mail rend alors un 400 trompeur (« nom trop court »). Le refuser en amont
    avec un message clair.
  - **S4** : la raison `limit` écrase une panne partielle (`unavailable`, `quota`, `deadline`). Donner la priorité à la raison d'api-mail.

#### Arbitrage humain

- Aucun bloquant. Deux écarts à la lettre de la US viennent d'api-mail et sont consignés dans le `## Develop log` : le paramètre `mailbox`
  de `search_directory`, et une ville seule qui exige une spécialité, résolue par la nomenclature. À relire au HAG.
- Hors diff : `ContactController.SearchAsync` d'api-mail journalise le terme `q` en Information. Ce terme peut être un nom de patient.
  Task api-mail à ouvrir, au choix de l'humain.

### Passage 2 (revue anticipée) — APPROVED

- **approved at** : `api-mcp` `9010abb` ; plan de contrôle `Tools/contracts/` après a2619cb et 6e981f6.
- Relecteur : sous-agent `reviewer` (Opus 5.5). Diff de la reprise `ff8433d..9010abb` lu en premier, puis le diff complet.
  La reprise ne casse aucun appelant (`DirectoryCriteria`, `Assemble`, `ToView(ApiContact)`, `ToolErrors`), ni `MailToolsTests`,
  ni la théorie des critères. La garde S3 est conforme au contrôle d'api-mail (`AnnuaireSanteService.cs:246`).
- Serena : indisponible (api-mcp et `Tools/contracts/` hors périmètre Serena), repli git grep.
- `contract_impact.py check` : api-mcp aucun impact · client-mobile aucun impact · client-angular aucun impact.
- E2E (4b, clause DoD) : sans objet, aucun parcours médecin de client-mobile ou client-angular touché.
- B1–B4 et S1–S4 : tous corrigés, chacun prouvé par un test d'intégration sur la vraie pile MCP et vu rouge (R1–R12, B4 par banc).
  Aucune récidive.
- Suggestions (non bloquantes) :
  - **S-a, traitée dans ce passage (plan de contrôle)** : `check` ne voyait pas un en-tête d'issue qui n'est plus émis tant que
    la constante survit (CORS). Jeton `Response.Headers[DirectorySearchHeaders.Outcome]` ajouté à `MCP_READ_TOKENS`, test
    `test_no_longer_emitting_the_directory_outcome_header_is_an_impact` vu rouge sans le jeton, puis vert.
  - S-b : la théorie des critères a perdu le cas « prénom seul, rien d'autre ». Couvert aujourd'hui par le test S3 (prénom +
    structure). À ajouter si la théorie est retouchée.
  - S-c : affirmer `defaultMssAddress == null` pour le contact dont l'adresse par défaut est celle d'un patient. Elle est couverte
    aujourd'hui par l'absence de l'INS dans le texte brut.
- Arbitrage humain : inchangé (passage 1).

### Validation finale — APPROVED

- Build + tests `api-mcp` : rejoués après fusion d'`origin/develop` (task-511, conflits additifs README et `MailToolsTests`,
  deux côtés gardés) — 494/494 verts, vert marqué `2654e1f8` (review).
- Diff depuis l'approbation (`9010abb`) : la seule fusion de `develop`. DoD 8/8. E2E : skipped (aucune voie). Sonar : skipped
  (api-mail non touché). `contract_impact.py check` : aucun impact pour les trois consommateurs.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/10 — label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-512 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 48 s | — | — | — | branche api-mcp |
| /develop | ok | 19 min 04 s | 8 (1 min 22 s) | 6 (8 min 45 s) | — | api-mcp 8B/6T, reprise 1 |
| /review-code | ok | 4 min 53 s | — | — | — | — |
| /e2e | skipped | 0.2 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 2 min 56 s | 1 (20 s) | 1 (1 min 30 s) | — | api-mcp 1B/1T |
| /tech-writer | ok | 36 s | — | — | — | — |
| /merge | ok | 2 min 49 s | — | — | — | — |
| **Total cycle** | | **31 min 10 s** | **9 (1 min 43 s)** | **7 (10 min 16 s)** | **0 (0.0 s)** | |

## Merged

- `api-mcp` : PR #10 squash-mergée le 2026-12-11 par `/merge --i-tested` (HAG), commit `1c6a008` sur `develop`. Branche
  `feat/task-512-…` supprimée (distante et locale).
- Avant le merge, `develop` avait reçu task-510 (#9). Le code assemblé (branche + `develop`) a été vérifié dans un worktree
  jetable : build vert, 556/556 tests verts.
- CI : le dépôt api-mcp n'a aucun workflow sur `develop`. Pas de statut à attendre (règle 5 sans objet).
- Branche staging : aucune (task hors run `/forge`).
