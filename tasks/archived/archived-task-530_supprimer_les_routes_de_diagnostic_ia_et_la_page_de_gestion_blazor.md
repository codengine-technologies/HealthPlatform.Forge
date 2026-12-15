# todo-task-530.md — Supprimer les routes de diagnostic IA et la page de gestion Blazor

**Repos**: api-mail, dtos-mss
**Périmètre**: client-blazor sorti de la task — décision humaine B du 2026-12-15 (réponse à `questions/task-530.md`). La PR api-mail + dtos-mss part seule ; une task séparée remettra client-blazor à niveau (DTO, identité d'expéditeur par boîte, retrait de la page de gestion). D'ici là, la page `/Management` de client-blazor appelle des routes qui rendent 404.
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: E025
**Priorité**: décision humaine du 2026-12-14 : « ces routes n'ont plus de raison d'exister aujourd'hui […] elles doivent
être supprimées ainsi que le code qui s'y rattache ». Remplace la règle 2 de task-471 (routes limitées à Development et
Testing, décision du 2026-11-13).

> **Origine.** task-471 (audit du 2026-11-12/13) relevait que les routes `api/v1/diagnostics` sont servies en
> production, sans rôle et sans trace (`[TraceExempt]`), et que `test-similarity` rend jusqu'à 200 documents médicaux
> (corps, titre, nom et prénom du patient). L'audit de la boîte déléguée du 2026-10-30 (M4) en donnait l'exploitation :
> un délégataire lit les comptes rendus et les identités, et le journal reste vide. L'humain a décidé de supprimer ces
> routes plutôt que de les garder.

## Ce qui est établi

Contrôle d'usage du 2026-12-14, par `git grep` sur `origin/develop` de chaque dépôt (api-mail, api-mcp, client-blazor,
client-angular, client-mobile, dtos-mss, sdk, interop-cda, DevOps, plan de contrôle et son outillage) :

- **Aucun appel** depuis client-angular, client-mobile, api-mcp, l'outillage de banc (`Tools/`) ou `DevOps/`.
- **Seul appelant : la page de gestion de client-blazor**, `Src/Modules/Mss/Plugin/Pages/ManagementPage.razor`
  (routes `/Management` et `/Admin`, 643 lignes, trois onglets : « Recherche Sémantique », « État des Embeddings »,
  « Debug Vectoriel »). Aucun lien de navigation n'y mène : elle ne s'ouvre qu'en tapant l'URL. Elle passe par
  `ManagementService` / `IManagementService` (`Src/Modules/Mss/Application/Services/`), enregistré dans
  `Application/Extensions/ServiceCollectionExtensions.cs:51`. `recalculate-summary` n'a plus d'appelant depuis
  task-189, qui a retiré l'onglet « Gestion des Résumés ».
- **Le trafic de production n'a pas été consulté** : le contrôle porte sur le code seul.

Code rattaché, sans autre usage que ces routes et cette page :

| Dépôt | Code |
|---|---|
| api-mail | `src/Api/Controllers/V1/AiDiagnosticsController.cs` en entier (4 routes, `TestSimilarityRequest`, `RecalculateSummaryRequest`, `AiDiagnosticsConstants`) |
| api-mail | `ISemanticSearchRepository.GetEmailContentsWithEmbeddingsAsync` et `GetMedicalDocumentsWithEmbeddingsAsync`, leurs implémentations dans `SemanticSearchRepository.cs`, et les modèles `EmailContentWithEmbedding` et `MedicalDocumentWithEmbedding` (`src/Application/Models/EmailContentWithEmbedding.cs` ; `VectorSearchResult`, dans le même fichier, est à vérifier avant tout retrait) |
| api-mail (tests) | `AiDiagnosticsControllerTests`, `AiDiagnosticsControllerCoverageTests` (api et integration), `AiDiagnosticsControllerIntegrationTests`, `TestSimilarityEndpointIntegrationTests` ; les entrées `AiDiagnosticsController` de `SensitiveRateLimitBindingTests` et `RequiredBodyFilterTests` ; les tests des deux méthodes du dépôt dans `RepositoryTests`, `SemanticSearchRepositoryIntegrationTests`, `SemanticSearchRepositoryCoverageIntegrationTests` et `SemanticSearchRepositoryExhaustivenessIntegrationTests` |
| client-blazor | `ManagementPage.razor`, `ManagementService.cs`, `IManagementService.cs`, l'enregistrement DI |
| dtos-mss | `ManagementDtos.cs` en entier. Ses 15 classes n'ont aucun usage hors de la page et du service. `PurgeMailsResponseDto`, `EmailManagementDto` et `EmailDetailDto` sont déjà morts depuis task-189 |

## Objective

Les routes `api/v1/diagnostics/*` n'existent plus, sur aucun environnement. Le code qui ne servait qu'à elles, la page
de gestion de Blazor qui les appelait et leurs DTO partagés sont retirés.

Règles :

1. **Vérifier avant de supprimer** (leçon task-456) : chaque symbole retiré a zéro appelant hors du périmètre ci-dessus,
   par Serena (`find_referencing_symbols`) ou `git grep`, résultat consigné dans le `## Develop log`. Un appelant imprévu
   arrête la suppression de ce symbole ; il est noté, sans élargir le périmètre.
2. **Pas de garde d'environnement** à la place : le code est supprimé, pas désactivé.
3. **Ne pas toucher** à ce que ces routes appelaient et qui sert ailleurs : `IEmailEmbeddingService.GenerateEmbeddingAsync`
   (`AddNewMailConsumer`), `IEmailSummaryService.ProcessEmailSummariesAsync` (`MailController`),
   `ISemanticSearchService.SearchAsync` (`SearchController`), la politique de limitation `SensitivePolicyName`,
   l'attribut `TraceExempt`.
4. **Contrat** : `dtos-mss` publie une nouvelle version sans `ManagementDtos.cs`, et client-blazor monte sur cette
   version après avoir retiré la page (sinon il ne compile plus).
5. **Prévention** : la consigne de `conventions/csharp.md` sur les vecteurs laissés en base partagée cite
   `AiDiagnosticsControllerIntegrationTests` comme preuve. La consigne reste, sa preuve est réécrite sur un test qui
   existe encore, ou marquée « test supprimé par task-530 ».

### Hors périmètre

- Les textes historiques qui citent ces routes (`Docs/epics/*-Changelogs.md`, `Docs/audits/`) ne sont pas réécrits.
- task-471 garde ses autres règles (jeton, `?token=`, flux SSE, journaux) ; sa règle 2 lui est retirée.

## Definition of Done

- [ ] **Test d'intégration de bout en bout (règle 1b)** : sur la vraie pile, `POST api/v1/diagnostics/test-similarity`,
      `GET api/v1/diagnostics/check-embeddings-status`, `GET api/v1/diagnostics/debug-vector-search` et
      `POST api/v1/diagnostics/recalculate-summary` rendent 404, avec un jeton valide. Vu rouge sur le code d'avant.
- [ ] Zéro appelant restant de chaque symbole retiré, consigné dans le `## Develop log` (règle 1).
- [ ] `git grep -n "api/v1/diagnostics"` ne rend plus rien dans api-mail ~~ni dans client-blazor~~ (client-blazor hors périmètre, décision humaine B du 2026-12-15).
- [ ] `ManagementDtos.cs` retiré de dtos-mss, paquet publié, api-mail ~~et client-blazor~~ monté sur la nouvelle version (client-blazor hors périmètre, décision humaine B du 2026-12-15).
- ~~[ ] Les routes `/Management` et `/Admin` n'existent plus dans client-blazor.~~ Retiré du périmètre (décision humaine B du 2026-12-15) : task séparée.
- [ ] `conventions/csharp.md` : preuve de la consigne des vecteurs mise à jour (règle 5).
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`, ~~`HealthPlatform.Client.sln`~~ (hors périmètre, décision humaine B du 2026-12-15), `HealthPlatform.Dtos.Mss.csproj`.
      Parcours e2e existants rejoués verts par `/e2e`.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et se connecter (jeton valide).
2. `POST api/v1/diagnostics/test-similarity` avec `{"query":"test"}` : 404. Même chose pour les trois autres routes.
3. Lancer client-blazor, ouvrir `/Management` puis `/Admin` : page introuvable. Boîte de réception, lecture d'un message
   et recherche fonctionnent comme avant.
4. Web (client-angular) et mobile : lire un message et lancer une recherche. Le comportement ne change pas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — socle de sécurité de l'API
- **Vague Ségur** : hors Ségur — correctif de sécurité
- **Exigences DSR honorées** : non applicable — PGSSI-S (minimisation, imputabilité)
- **INS** : non manipulée ; la route retirée exposait nom et prénom des patients
- **Authentification PS** : inchangée
- **Habilitations** : une route qui lisait des documents médicaux sans verdict tracé disparaît (règle 14)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : plus aucune lecture de données de santé exemptée de trace par ces routes
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — l'API
- **AIPD / impact RGPD** : à mettre à jour — retrait d'une voie d'accès aux données de santé (mesure de minimisation)

## Timings

*(généré par `tools/timing/report.sh --task task-530 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 11 s | — | — | — | — |
| /develop | ok | 26 min 08 s | 6 (3 min 04 s) | 5 (51 min 50 s) | — | api-mail 3B/4T, dtos-mss 1B/0T, client-blazor 2B/1T |
| /review-code | ok | 3 min 15 s | — | — | — | — |
| /sonar | ok | 33 min 58 s | 1 (1 min 31 s) | 5 (27 min 38 s) | 1 (1 min 09 s) | 1 itération(s), api-mail 1B/5T, QG OK, 0 issue nouveau code, 1 flaky hors task |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 15 s | — | — | — | e2e ×2 (2 min 52 s), socle vert, 2 voies |
| /review | ok | 26 min 29 s | 2 (35 s) | 1 (24 min 56 s) | — | api-mail 1B/1T, dtos-mss 1B/0T |
| /tech-writer | ok | 56 s | — | — | — | — |
| **Total cycle** | | **1 h 35 min** | **9 (5 min 11 s)** | **11 (1 h 44 min)** | **1 (1 min 09 s)** | |

Autres commandes mesurées : nuget-wait ×1 (27 s), restore ×1 (4.7 s)

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-467-biologie-l-anomalie-du-laboratoire (task-467 en archived-) → develop @014335e6 ;
> `client-mobile` fix/hpf-task-467-biologie-l-anomalie-du-laboratoire (task-467 en archived-) → develop @aab4438f ;
> `client-angular` fix/hpf-task-467-biologie-l-anomalie-du-laboratoire (task-467 en archived-) → feature/nova-mss-weda-integration @6dc0dccc.

- `api-mail` (pushed) : fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et
- ~~`client-blazor` (pushed) : fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et~~ — sorti du périmètre (décision humaine B du 2026-12-15) : branche distante vide (aucun commit), aucune PR ; les changements faits avant la décision sont gardés sur la branche locale non poussée `local/task-530-blazor-hors-perimetre` de forge-1.
- `dtos-mss` (paresseuse) : fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et — créée par `/develop` au retrait de `ManagementDtos.cs`

## Develop log

- Repos touched : dtos-mss (poussé), api-mail (poussé), client-blazor (**arrêté, non commité** — voir `questions/task-530.md`)
- DTOs published : `HealthPlatform.Dtos.Mss` 665.0.0 (run 665, sans `ManagementDtos.cs`) ; api-mail 662 → 665
- Interop published : no interop change
- Serena : non utilisé (serveur encore en connexion au démarrage), repli `git grep` sur chaque symbole, dans tous les dépôts automatisés + `Tools/` + `DevOps/`
- Commits :
  - dtos-mss : f1463d2 feat(dto): retirer ManagementDtos (routes de diagnostic IA supprimées)
  - api-mail : 23d4a5b fix(diagnostics): supprimer les routes api/v1/diagnostics et le code rattaché ; 5bcfb53 chore(deps): bump HealthPlatform.Dtos.Mss to 665.0.0
- Contrôle d'usage (règle 1), `git grep -w` :
  - 15 classes de `ManagementDtos.cs` : seuls appelants `ManagementPage.razor`, `ManagementService.cs`, `IManagementService.cs` (client-blazor). Aucun dans api-mail, api-mcp, client-angular, client-mobile, sdk, interop, `Tools/`.
  - `AiDiagnosticsController`, `TestSimilarityRequest`, `RecalculateSummaryRequest`, `AiDiagnosticsConstants` : le contrôleur et ses tests seulement (dont `RequestDtosTests`, entrées retirées aussi).
  - `GetEmailContentsWithEmbeddingsAsync`, `GetMedicalDocumentsWithEmbeddingsAsync` : le contrôleur et les tests listés par la task. Helper privé `Bound` (seul usage : ces deux méthodes) retiré avec elles.
  - **Appelants imprévus → non retirés** : `EmailContentWithEmbedding` et `MedicalDocumentWithEmbedding` restent, rendus par `GetEmailContentsByMailIdsAsync`, `GetMedicalDocumentsByPatientWithEmbeddingsAsync`, `GetMedicalDocumentsByMailIdsAsync` et `ProjectToMedicalDocument`. Ces trois méthodes n'ont elles-mêmes aucun appelant de production (interface + implémentation + tests) : noté, périmètre non élargi. `VectorSearchResult` reste (recherche sémantique).
  - Intouchés (règle 3) : `GenerateEmbeddingAsync`, `ProcessEmailSummariesAsync`, `SearchAsync`, `SensitivePolicyName`, `TraceExempt`.
- Règle 1b : `DiagnosticsRoutesRemovedIntegrationTests` (hôte HTTP réel, `AddMssAuthentication`, tous les contrôleurs d'api-mail, RFC 7807, vrai `SemanticSearchRepository` sur base dédiée). Les 4 routes rendent 404 avec un jeton accepté ; prémisses : la recherche reste routée, une route inconnue rend 404 et non 401. **Vu rouge sur le code d'avant** : test-similarity 200, les trois autres 500, et les 4 gabarits `api/v1/diagnostics/*` présents dans la table de routage.
- `git grep -n "api/v1/diagnostics"` : vide dans api-mail.
- Local build / test : api-mail build 0 erreur ; suite complète verte **avant** le bump DTO (domain 388, infrastructure 750, api 1430, application 4566, integration 1498 — 0 échec). Après le bump 665 : build vert, suite non rejouée → **vert non marqué**.
- contract_impact check : api-mcp, client-mobile, client-angular — aucun impact (avertissements de lecture tolérante préexistants).
- `conventions/csharp.md` (règle 5) : consigne `collection-postgresql-partagee` gardée, preuve réécrite (« test supprimé par task-530 », récidive vivante citée).
- Passe qualité (/simplify) : non jouée — `/develop` s'arrête sur la question avant le vert de tous les dépôts ; à jouer à la reprise.
- client-blazor, état laissé dans l'arbre de travail (branche `fix/hpf-task-530-…`, rien de commité) : page `ManagementPage.razor(.css)`, `ManagementService`, `IManagementService` et leur enregistrement DI retirés ; `ManagementPageRemovedTests` ajouté ; DTO 533 → 665 ; pin `Microsoft.Extensions.Validation` 10.0.16 (+ `DependencyInjection.Abstractions` 10.0.16). Build **rouge** : 5 × CS1061 `UserSettingsDto.SenderIdentity` (retiré par task-404).
- Environnement (VM forge-1) : client-blazor n'avait pas de source NuGet `github` ; ajoutée au `NuGet.Config` utilisateur.
- Next step : arbitrage humain (`questions/task-530.md`), puis `/develop task-530 --reprise`.

### Reprise après arbitrage (décision humaine B du 2026-12-15)

- Périmètre : client-blazor sorti de la task (`**Repos**: api-mail, dtos-mss`, DOD annotée). Les changements client-blazor
  faits avant la décision sont gardés sur la branche locale **non poussée** `local/task-530-blazor-hors-perimetre`
  (c547eed, forge-1) ; le clone est revenu sur `develop`. La branche distante `fix/hpf-task-530-…` de client-blazor est
  vide (aucun commit), sans PR.
- Serena : non utilisé (serveurs en connexion à la reprise), repli `git grep` (contrôle d'usage déjà consigné ci-dessus).
- Passe qualité (/simplify) : api-mail — 1 fichier (`DiagnosticsRoutesRemovedIntegrationTests` : vecteur littéral en
  champ statique, CA1861), 888144d. Skipped (porteur de contrat) : dtos-mss.
- Local build / test api-mail, état final (DTO 665 + passe qualité) : build 0 erreur / 0 avertissement ; suite complète
  verte — domain 388, infrastructure 750, api 1430, application 4566 (1 ignoré), integration 1498 (18 ignorés), 0 échec.
- Commits api-mail : 23d4a5b, 5bcfb53, 888144d (poussés). dtos-mss : f1463d2 (poussé, paquet 665.0.0).
- DOD self-check (périmètre B) : test 1b présent et vu rouge ; zéro appelant consigné ; `git grep "api/v1/diagnostics"`
  vide dans api-mail ; DTO publié et api-mail monté ; `conventions/csharp.md` mis à jour ; build + tests api-mail et
  build dtos-mss verts. Parcours e2e : à jouer par `/e2e`.
- Green marked : api-mail (`Tools/green/green.py`, 888144de).
- Next step : /review task-530 --code

## Sonar log

- Analyse unique (aucune issue sur le nouveau code : pas d'itération de correction), api-mail à `888144d`, projet `healthplatform-api-mail`, période de nouveau code `PREVIOUS_VERSION`.
- Itérations : 0 correction (1 analyse). Aucun commit Sonar.
- Couverture : 1 échec sous Release + OpenCover, sans lien avec la task : `MailClientSessionManagerCoverageTests.LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`. Rejoué seul : vert 3 fois en Release, vert 2 fois avec la couverture (classe entière, 16/16). Vert aussi dans les deux suites Debug complètes de `/develop`. Classé flaky de timing pré-existant (fichier non touché par la task).

| KPI | Baseline | Final |
|---|---|---|
| Quality Gate | OK | OK |
| Bugs | 11 | 11 |
| Vulnérabilités | 4 | 4 |
| Code smells | 9 | 9 |
| Hotspots | 0 | 0 |
| Couverture | 97,4 % | 97,4 % |
| Couverture lignes / branches | 98,9 % / 93,5 % | 98,8 % / 93,5 % |
| Duplication | 0,3 % | 0,3 % |
| Dette (min) | 72 | 72 |
| Lignes de code | 74 691 | 74 242 |
| Nouveau code : bugs / vulnérabilités / smells | 0 / 0 / 0 | 0 / 0 / 0 |

- Marqueur vert : non posé par `/sonar` (une suite de couverture avec un flaky n'est pas un vert complet) ; celui de `/develop` sur `888144d` tient, le code n'a pas bougé.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Approved at : api-mail `888144de`, dtos-mss `f1463d2` (client-blazor hors périmètre, décision humaine B du 2026-12-15).
- Relecteur : agent `reviewer` indépendant. Serena : utilisé (3 recherches `find_referencing_symbols`) ; symboles retirés vérifiés par `git grep -w` dans tous les dépôts automatisés.
- contract_impact (4c) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- 4b (clause DOD) : aucun parcours médecin créé ni modifié, `e2e/scenarios.yml` inchangé.
- Règle 1b :
  | Comportement | Test | Preuve rouge |
  |---|---|---|
  | 4 routes `api/v1/diagnostics/*` → 404 avec jeton valide | `DiagnosticsRoutesRemovedIntegrationTests.ADiagnosticsRoute_WithAValidToken_Is404` | code d'avant : 200 / 500 / 500 / 500 |
  | aucun gabarit `api/v1/diagnostics` routé | `NoDiagnosticsRoute_IsMapped` | code d'avant : 4 gabarits présents |
- Bloquants : aucun. Arbitrages humains : aucun.
- Suggestions (non bloquantes) :
  - ⚠️ `SemanticSearchEmbeddingModelTests.cs:23` cite encore `AiDiagnosticsControllerIntegrationTests` (supprimé) comme raison du nettoyage : commentaire à annoter.
  - ⚠️ `GetEmailContentsByMailIdsAsync`, `GetMedicalDocumentsByPatientWithEmbeddingsAsync`, `GetMedicalDocumentsByMailIdsAsync` sans appelant de production : task de retrait à ouvrir (hors périmètre, règle 1).
  - ⚠️ Le harnais ne monte pas les middlewares de `Program.cs` (journalisation, contexte, limiteur) : l'absence de route reste prouvée par `NoDiagnosticsRoute_IsMapped`.
  - ⚠️ 6 bases PostgreSQL dédiées par exécution du test ; un hôte partagé par classe suffirait.

### Passage 2 (validation finale) — APPROVED

- Diff de la task depuis l'approbation : aucun (Sonar sans correctif, lints sautés). Seule la fusion d'`origin/develop` dans api-mail (task-468, task-469), sans conflit ; relecteur non relancé, rien de la task à relire.
- Build + tests : api-mail rejoués après la fusion — build 0 erreur / 0 avertissement ; domain 388, infrastructure 752, api 1452, application 4619 (1 ignoré), integration 1518 (18 ignorés), 0 échec ; vert marqué `be106381`. dtos-mss : build vert (pas de suite).
- DOD (périmètre B) : test 1b présent et vu rouge ✓ ; zéro appelant consigné ✓ ; `git grep "api/v1/diagnostics"` vide dans api-mail ✓ ; `ManagementDtos.cs` retiré, 665.0.0 publié, api-mail monté ✓ ; `conventions/csharp.md` ✓ ; builds et tests verts ✓ ; e2e vert ✓.
- 4b : `## E2E log` vert, socle + 0 scénario créé, catalogue inchangé (cohérent).
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante préexistants).

## E2E log

Socle + 0 scénarios créés (catalogue inchangé par la task).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et dtos-mss touchés | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 51 s |
| angular | api-mail et dtos-mss touchés | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 49 s |

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à origin/develop)
- Clients non touchés alignés avant jeu : client-mobile sur origin/develop, client-angular sur origin/feature/nova-mss-weda-integration (avance rapide, dépendances inchangées)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (aucun conteneur e2e résiduel ; ports libérés quelques secondes après le démontage)

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/404 [awaiting-human-merge]
- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/83 [awaiting-human-merge]
- client-blazor : aucune PR (hors périmètre, décision humaine B du 2026-12-15)

## Merged

- **Date** : 2026-12-15, `/merge task-530 --i-tested`.
- **Gate 2 ter forcée — décision humaine du 2026-12-15.** La dernière nuit e2e complète (2026-12-15) était rouge
  (`E2E-FOLDER-005`, voie Angular, merge suspect task-524). L'humain a demandé « force /merge 530 --i-tested ».
  task-530 ne corrige pas cette nuit : le champ `**Corrige la nuit**` n'est pas posé. Correctif de la nuit : task-532.
  Toutes les autres gates étaient vertes (PR `CLEAN`, CI verte, aucune revue en attente, arbres propres).
- `dtos-mss` : `0e56b85` (PR #83 mergée, squash)
- `api-mail` : `eb3dec03` (PR #404 mergée, squash)
- `client-blazor` : branche distante vide (0 commit hors `develop`) supprimée ; aucune PR (hors périmètre, décision B).
  La page `/Management` de client-blazor appelle désormais des routes qui rendent 404, jusqu'à la task séparée.
- CI `develop` : verte — api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49649279186 ; dtos-mss https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/49649213390
