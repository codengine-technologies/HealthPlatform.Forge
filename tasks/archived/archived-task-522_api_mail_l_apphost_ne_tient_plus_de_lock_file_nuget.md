# todo-task-522 — api-mail : l'AppHost ne tient plus de lock file NuGet

**Repos**: api-mail
**Couloir**: forge-1
**E2E**: bypass — décision humaine du 2026-12-12 (recherche en panne sur les VM, rouges préexistants hors diff ; le montage a prouvé que l'AppHost démarre — questions/task-522.md, option 1)
**Dependencies**: aucune
**Epic**: —
**Single frontend**: true
**Priorité**: 3. Outillage des couloirs : supprime une modification parasite permanente sur les VM de la forge.

> **Origine.** Décision humaine du 2026-12-12 (option A), après l'annulation du premier `/pilote` : le fichier
> `Api/Mail/src/AppHost/packages.lock.json` a été trouvé modifié, non commité, sur forge-1 et forge-3.

> **Une seule couche, justifiée.** La task ne touche que le projet AppHost d'api-mail, qui n'est pas livré : il
> orchestre l'environnement local, le banc de charge et les voies e2e. Aucun frontend, aucun contrat, aucun endpoint.

## Ce qui est établi

- `Api/Mail/Directory.Build.props` active `RestorePackagesWithLockFile` pour tous les projets. Ni le dépôt ni la CI
  n'activent `RestoreLockedMode` ou `--locked-mode` : une restauration ne refuse jamais un lock file différent, elle le
  réécrit.
- Le SDK `Aspire.AppHost.Sdk` ajoute à l'AppHost deux paquets **propres à la plateforme** :
  `Aspire.Dashboard.Sdk.{rid}` et `Aspire.Hosting.Orchestration.{rid}`. Le lock file commité porte `win-x64`.
- Toute restauration sous Linux (VM `forge-1` à `forge-3`, runner `ubuntu-latest` de la CI) réécrit ces deux entrées en
  `linux-x64`, avec d'autres `contentHash`. Toute restauration sous Windows les remet en `win-x64`.
- `src/AppHost/packages.lock.json` est le **seul** lock file d'api-mail qui contienne `win-x64`
  (`git grep -l win-x64 -- '*packages.lock.json'`).
- Les versions des paquets sont épinglées par la gestion centrale (`Directory.Packages.props`). Sans lock file,
  l'AppHost garde donc ses versions directes ; seul le verrou des versions transitives disparaît.

**Conséquences du ping-pong** :
- le dépôt reste sale en permanence sur les VM ;
- `/develop` peut embarquer ce fichier dans une PR ; une fois mergé, c'est le poste Windows qui le verra modifié ;
- si `develop` change ce lock (montée d'Aspire), `Tools/repos/pull.sh` ne peut plus avancer api-mail sur une VM qui
  porte la modification locale.

## Objective

Le projet AppHost d'api-mail ne tient plus de lock file NuGet. Une restauration, sous Windows comme sous Linux, ne
laisse plus aucun fichier modifié dans le dépôt. Les autres projets d'api-mail gardent leur lock file, inchangé.

## Definition of Done

- [ ] `src/AppHost/mss.mail.AppHost.csproj` porte `<RestorePackagesWithLockFile>false</RestorePackagesWithLockFile>`,
      avec un commentaire qui en donne la raison (paquets Aspire propres à la plateforme, ping-pong Windows / Linux)
- [ ] `src/AppHost/packages.lock.json` est supprimé du dépôt
- [ ] Aucun autre `packages.lock.json` d'api-mail n'est modifié (`git diff --stat` ne liste que les deux fichiers
      ci-dessus)
- [ ] Build de la solution : 0 erreur, aucun nouvel avertissement
- [ ] Tests de la solution : 0 échec
- [ ] **Preuve du correctif, vue rouge puis verte**, consignée dans le `## Develop log` : sur `develop`, une restauration
      sous Linux (une VM de la forge, ou un conteneur `mcr.microsoft.com/dotnet/sdk:10.0`) laisse
      `src/AppHost/packages.lock.json` modifié ; sur la branche, la même restauration laisse `git status --porcelain`
      vide
- [ ] La même restauration sous Windows laisse aussi `git status --porcelain` vide
- [ ] L'AppHost démarre toujours : `/e2e` vert sur les voies jouées (il monte le backend par l'AppHost)
- [ ] Aucun test d'intégration ajouté : aucun comportement atteignable par un endpoint ne change (règle 1b non
      applicable, justifié ici)

## Manual Test Plan

1. Sur le poste Windows, sur la branche de la task : `cd Api/Mail && dotnet restore HealthPlatform.Api.Mail.sln`, puis
   `git status --porcelain` → aucune ligne.
2. Lancer l'AppHost de dev (`dotnet run --project src/AppHost`) : le dashboard Aspire s'ouvre, api-mail démarre, Seq
   reçoit les journaux.
3. Sur une VM de la forge (`ssh forge-1`), dans `~/HealthPlatform/Api/Mail`, sur la même branche :
   `dotnet restore HealthPlatform.Api.Mail.sln`, puis `git status --porcelain` → aucune ligne.
4. Ouvrir la messagerie (weda2 ou mobile) contre l'AppHost du poste, lire un mail : rien ne change pour le médecin.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de développement, l'AppHost n'est pas livré
- **Vague Ségur** : hors Ségur — aucune fonction produit touchée
- **Exigences DSR honorées** : non applicable — aucun comportement produit modifié
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : non applicable — aucun parcours d'authentification touché
- **Habilitations** : non applicable — aucun contrôle d'accès touché
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : non applicable — aucun évènement journalisé ajouté ni retiré
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — l'AppHost orchestre des environnements de développement, de banc et d'e2e, jamais la
  production
- **AIPD / impact RGPD** : inchangé — aucun traitement de données modifié

## Branches
- `api-mail` (pushed) : feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock

## Timings

*(généré par `tools/timing/report.sh --task task-522 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 32 s | — | — | — | — |
| /develop | ok | 31 min 35 s | 3 (1 min 36 s) | 3 (26 min 11 s) | — | api-mail 3B/3T |
| /review-code | ok | 1 min 07 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.2 s | — | — | — | e2e ×2 (48 min 28 s), bypass humain (--no-e2e) |
| /review | ok | 10 min 41 s | 2 (39 s) | 2 (33 min 00 s) | — | api-mail 2B/2T, PR #397 resynchronisée, suite Windows verte |
| /merge | ok | 7 min 54 s | — | — | — | PR #397 mergée, CI develop verte |
| **Total cycle** | | **51 min 52 s** | **5 (2 min 15 s)** | **5 (59 min 11 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : restore ×5 (26 s)

## Develop log

- Repos touched : api-mail (seul listé ; aucun contrat, aucun consommateur)
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - api-mail : `23d3c8b2` fix(apphost): l'AppHost ne tient plus de lock file NuGet (task-522)
- Diff : `src/AppHost/mss.mail.AppHost.csproj` (+7 : `<RestorePackagesWithLockFile>false</RestorePackagesWithLockFile>` et son commentaire) et `src/AppHost/packages.lock.json` supprimé. Aucun autre lock file touché (`git show --stat HEAD` : 2 fichiers).
- Aucune référence au lock de l'AppHost ailleurs dans le dépôt (`git grep -i packages.lock`, hors lock files : rien ; `RestoreLockedMode` / `--locked-mode` : rien).
- **Preuve du correctif (forge-1, Linux, SDK .NET 10)** :
  - **Rouge, sur le code de `develop`** (branche à `eba6e916` = `origin/develop`) : `dotnet restore HealthPlatform.Api.Mail.sln --force-evaluate` → `git status --porcelain` = ` M src/AppHost/packages.lock.json` (4 lignes : `Aspire.Dashboard.Sdk.win-x64` → `linux-x64`, `Aspire.Hosting.Orchestration.win-x64` → `linux-x64`, `contentHash` changés). Un `dotnet restore` sans `--force-evaluate` ne réécrit rien tant que `obj/` est à jour : la preuve exige `--force-evaluate` (ou un `obj/` neuf).
  - **Vert, sur la branche** : même commande, deux fois → `git status --porcelain` ne liste que les deux changements de la task avant commit, et **vide** après commit ; aucun `packages.lock.json` recréé dans `src/AppHost/`.
  - **Sous Windows** : non vérifiable depuis la VM, reporté au Manual Test Plan (étape 1, HAG). Même mécanisme : sans lock file, rien ne peut être réécrit.
- Contrat (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact (avertissement de lecture tolérante, 14 champs, sans effet) ; client-angular aucun impact (avertissement de lecture tolérante, 13 champs, sans effet).
- Local build : 0 erreur, 0 avertissement.
- **Suite de tests, échecs hors du diff, aucun marqueur vert posé.** Suite complète sur la branche : domain 388, infrastructure 750, api 1447 verts ; application 1 échec / 4522 ; intégration 9 échecs / 1500 (24 min). Aucun projet de test ne référence le projet AppHost (seuls `mss.mail.api.tests` compile cinq de ses fichiers `.cs`, inchangés) : le lock file ne peut pas changer leur verdict. **Comparaison sur `develop`** (même VM, build de `origin/develop`, les 10 tests en échec rejoués par filtre) :
  - rouges aussi sur `develop`, déterministes : `MdnServiceTests…ForAnAnonymousReaderWithoutRecipients_IdentifiesTheReaderByAddressAsync` (fin de ligne sous Linux) et `SmtpConnectionFactoryTlsIntegrationTests.CreateConnectedClient_OAuth2WithDisallowedCipherSuite_IsRejectedBeforeAnyCredential` (TLS sous OpenSSL) ;
  - rouges dans la suite complète, verts isolés sur `develop` : pgvector ×4 (`different vector dimensions 3 and 1536`, base partagée), `Le_maintien_des_partitions_est_idempotent_et_concurrent` (ordre), `GreenMailBenchSmokeTests` et `SmtpSessionReuseBenchSmokeTests` ×2 (`SSL/TLS` sur GreenMail ; `TwoPractitioners_…` rouge une fois sur deux même isolé sur la branche : flaky).
  - Même famille d'échecs que task-508 (archivée), relevés sur une autre VM.
- Passe qualité (/simplify) : no simplification applied (diff de 7 lignes de csproj et une suppression, relu ; aucun code C# ni TS). Mécaniques §Q 2b : sans objet (aucun `.cs` / `.ts` dans le diff).
- Serena : non utilisé (aucun symbole C# à localiser ; changement de csproj seul).
- Règle 1b : non applicable, aucun comportement atteignable par un endpoint ne change (justifié dans la DOD).
- DOD self-check : csproj ✓, lock supprimé ✓, diff limité à 2 fichiers ✓, build 0 erreur / 0 avertissement ✓, tests : échecs d'environnement préexistants sur `develop` (ci-dessus), preuve rouge/vert Linux ✓, Windows → HAG, AppHost démarre → `/e2e`, pas de test d'intégration ✓.
- Green marked : aucun (suite complète non verte sur la VM, échecs hors diff) — `/review` rejouera.
- Next step : /review task-522 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `23d3c8b2`
- Relecteur : sous-agent `reviewer` (indépendant), 0 bloquant.
- Contrat (`contract_impact.py check`, rc 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante, sans effet).
- Règle 1b : sans objet — aucun comportement atteignable par un endpoint (csproj d'outillage non livré + suppression d'un lock file) ; preuve rouge puis verte de la restauration Linux au `## Develop log`.
- E2E (clause DOD) : aucun parcours médecin créé ni modifié, pas de scénario au catalogue requis.
- ✅ `src/AppHost/mss.mail.AppHost.csproj` : la valeur du projet l'emporte sur `Directory.Build.props` (évaluée après) ; `dotnet msbuild -getProperty` rend `RestorePackagesWithLockFile=false`, `NuGetLockFilePath` vide ; le SDK Aspire 9.3.1 ne touche pas la propriété. Commentaire conforme à la DOD.
- ✅ `src/AppHost/packages.lock.json` supprimé ; plus aucun lock file `win-x64`. Rien d'autre ne dépend du fichier (CI `dotnet.yml` sans cache ni `--locked-mode`, Dockerfile sans AppHost).
- ⚠️ DOD Windows (`git status --porcelain` vide) : à présenter comme vérifié par l'humain au HAG, pas par la forge.
- ⚠️ DOD « 0 échec » : échecs d'environnement préexistants sur `develop` (Develop log) ; la validation finale rejoue la suite et tranche.
- ⚠️ DOD « l'AppHost démarre » : prouvé par `/e2e`.
- Serena : sans objet (aucun symbole C# touché), recherches par `git grep`.

### Validation finale — APPROVED

- Aucun commit depuis l'approbation (`23d3c8b2`) : pas de diff à relire, relecteur non relancé.
- Build api-mail : 0 erreur, 0 avertissement. Suite complète (forge-1) : domain 388, infrastructure 750, api 1447 verts ; application 1 échec / 4522 ; intégration 9 échecs / 1500. Les 10 échecs sont exactement ceux relevés sur `develop` au `## Develop log` (environnement des VM), comme pour task-508 ; aucun projet de test ne référence l'AppHost. Pas de marqueur vert.
- Contrat (`contract_impact.py check`, rc 0) : aucun impact pour api-mcp, client-mobile, client-angular.
- DOD : csproj ✓ ; lock supprimé ✓ ; diff 2 fichiers ✓ ; build ✓ ; tests : échecs d'environnement préexistants (ci-dessus) ; preuve Linux rouge/vert ✓ ; Windows → test manuel (HAG) ; AppHost démarre → montage du tir `/e2e` réussi, voies en bypass humain ; pas de test d'intégration ✓.
- E2E : bypass humain (2026-12-12), annoncé en tête de PR.
- Sync `origin/develop` : déjà à jour.

### Revalidation du 13 décembre 2026 — APPROVED

- La branche intègre `origin/develop` (`5e7d2a2b`, task-525) par fusion dans `1ef1d508`. Les deux fichiers du diff de la PR sont identiques à ceux approuvés sur `23d3c8b2`.
- Sur Windows, `dotnet restore HealthPlatform.Api.Mail.sln --force-evaluate` laisse `git status --porcelain` vide et ne recrée pas le lock de l’AppHost. MSBuild confirme `RestorePackagesWithLockFile=false`. Preuve Linux rouge puis verte reprise du Develop log.
- Build sans erreur ni avertissement. Suite .NET complète sur Windows, 8 591 réussites et 0 échec. Le bilan de l’intégration indique 1 483 réussites et 17 tests ignorés sur 1 500 (20 lignes « Skipped » dans la sortie détaillée). Les résultats Linux précédents restent historiques.
- Relecteur Claude `reviewer` indisponible sur ce poste. Relecture indépendante par le repli généraliste, aucun bloquant. Les 13 fichiers intégrés de la task-525 n’interfèrent pas avec le verrou NuGet. Règle 1b sans objet, aucun changement de comportement exposé par un endpoint dans la PR.
- Serena indisponible (MCP absent), repli `git grep`.
- Contrats vérifiés par `contract_impact.py check` (code 0). Aucun impact sur api-mcp, client-mobile et client-angular. Les avertissements de lecture tolérante concernent 14 champs mobile et 13 champs Angular.
- Bypass E2E humain du 12 décembre maintenu. Validation manuelle attestée par `--i-tested`. Sonar sans objet sur ce diff, aucune modification C#. Aucun EPIC associé.
- Amélioration continue — le statut GitHub CLEAN peut masquer un retard. Contrôle de l’ascendance et validation de la branche synchronisée selon le cas documenté dans `questions/merge-task-344.md`.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/397 — label `awaiting-human-merge`

## Sonar log

**Sonar : skipped — aucun fichier analysé par Sonar** (décision humaine du 2026-11-19, task-485). Le diff d'api-mail ne porte
que `src/AppHost/mss.mail.AppHost.csproj` et la suppression de `src/AppHost/packages.lock.json` : aucun fichier `.cs`
hors exclusions (`git diff --name-only origin/develop...HEAD -- '*.cs' …` vide). Aucune analyse, aucun KPI pour cette task.

## Lint log

- `/lint-angular` : skipped — client-angular non touché (non listé, arbre propre sur `feature/nova-mss-weda-integration`).
- `/lint-mobile` : skipped — client-mobile non touché (non listé, arbre propre).

## E2E log

**E2E : non joué — bypass demandé par l'humain** (2026-12-12). Aucune voie rejouée,
aucune parité contrôlée : la non-régression fonctionnelle n'est **pas** prouvée pour cette task.

- Contexte : le tir précédent sur forge-1 (deux voies, montage par l'AppHost de la branche réussi) était rouge sur la
  recherche (`POST /search` en 409, panne des VM hors diff) et deux `socket hang up` ; arbitrage humain option 1 de
  `questions/task-522.md`.

## Merged

- Le 13 décembre 2026 à 17 h 06 min 19 s UTC, squash de la [PR api-mail #397](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/397) dans `develop` à la demande de l’humain après validation `--i-tested`.
- Commit [`953b91f30b9dc12f9d2cc88e5ed4b610e335bbd1`](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/commit/953b91f30b9dc12f9d2cc88e5ed4b610e335bbd1). Arbre identique à la tête validée `1ef1d508`.
- [CI de la PR](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49137987800) et [CI de develop](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49138281131) vertes. La CI de develop était encore en cours à deux minutes du merge.
- Nuit E2E du 13 décembre classée « outillage », aucune nuit complète publiée. Bypass de la tâche maintenu.
- Label retiré, branche supprimée sur origin et en local. Aucune staging associée.
