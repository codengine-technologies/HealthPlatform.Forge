# todo-task-525 — VM de la forge : la recherche et la suite api-mail au vert

**Repos**: forge, api-mail *(forge : plan de contrôle `HealthPlatform.Forge` — `Tools/devvm/` (`provision.sh`,
`e2e-prereqs.sh`, `workspace.sh`), `.claude/commands/review.md`, `CLAUDE.md` ; api-mail : configuration du profil
AppHost e2e si le diagnostic l'établit, et tests non portables sous Linux)*
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune. Ne chevauche ni task-520 ni task-523 (fichiers distincts), sauf `CLAUDE.md` (sections
différentes).
**Priorité**: 1. Tant qu'elle n'est pas faite, aucune task api-mail lancée par `/pilote` ne peut finir proprement sur
une VM : `/e2e` y est rouge sur `develop`, et la suite api-mail aussi.

> **Mode d'exécution.** Task du plan de contrôle, qui se diagnostique **sur les VM** par `ssh forge-N` : implémentée
> **à la main, dans une session Claude du poste, par l'humain**, qui relit le diff avant le push (règle d'or 7).
> Jamais par `/pilote` ni `/forge`. La partie api-mail, si elle existe, suit le cycle ordinaire (branche, PR, HAG).

> **Origine.** Demande humaine du 2026-12-12, après task-522 (PR api-mail #397). Son `/e2e` est rouge sur forge-1 :
> 14 parcours, tous hors diff. Ensuite, sa validation finale a ouvert la PR malgré 10 tests api-mail rouges, qualifiés
> « d'environnement ». task-519 avait déjà écrit : « La recherche est en panne sur les VM : à instruire par une task. »

## Ce qui est établi

- **La recherche répond HTTP 409 en e2e sur forge-1**, sur `develop` comme sur les branches de task (task-519,
  task-522). Le 409 est le `ConflictException` « le modèle d'embedding actif ne produit pas des vecteurs de la dimension
  de ceux déjà indexés ». 12 parcours rouges : mobile E2E-SEARCH-002 et 003 ; Angular E2E-SEARCH-002 à 007, 009, 010,
  012 et 015. Sur le poste Windows, les mêmes parcours sont verts.
- **Le profil e2e n'utilise ni OpenAI ni Ollama** : son faux fournisseur (`tests/mss.mail.e2e/FakeAi/FakeAiServer.cs`)
  sert des vecteurs de 768 dimensions. `appsettings.json` déclare 1536 pour OpenAI et 1024 pour Ollama. Le 409 veut donc
  dire que la configuration IA vue par l'API e2e de la VM, ou les vecteurs déjà en base, ne sont pas ceux du poste.
  Deux pistes : les secrets de l'AppHost que `e2e-prereqs.sh` recopie depuis `Api/Mail/.env` du poste, et les bases
  du conteneur partagé `postgres-pgvector`.
- **La suite api-mail a des rouges sur `develop` sous Linux, sur les VM** (task-508, task-522) :
  - `MdnServiceTests` : fins de ligne (CRLF attendu, LF lu) ;
  - un test TLS (suite de chiffrement) ;
  - 4 tests pgvector : `different vector dimensions 3 and 1536` ;
  - `Le_maintien_des_partitions…` : rouge dans la suite, vert seul (ordre d'exécution, base partagée) ;
  - 3 bancs GreenMail / SMTP.
- **La validation finale n'a pas suivi son playbook.** `.claude/commands/review.md` (étape 1) : « Any non-zero exit on
  build/test → validation FAILS […] Do NOT attempt a fix. » task-508 a accepté ces rouges en les déclarant « non liés
  au diff ». task-522 l'a cité comme précédent et a ouvert la PR #397. C'est une récidive de lecture (règle d'or 3) :
  une suite rouge sur `develop` n'exempte de rien.

## Diagnostic mesuré — 2026-12-12

VM de référence : forge-2, `develop` api-mail `eba6e916`. Commande complète :
`cd ~/HealthPlatform/Api/Mail && dotnet test HealthPlatform.Api.Mail.sln`.
Sortie après 24 min 25 s : application **1 échec / 4 522** ; intégration **7 échecs / 1 500** ;
domain **388/388**, infrastructure **750/750**, API **1 447/1 447**.

| Famille | Rouge mesuré sur `develop` | Cause / nature | Vérification du correctif |
|---|---|---|---|
| Recherche e2e | HTTP 409 ; le faux Ollama sert 768 dimensions, l'AppHost héritait de 1024 | Configuration du profil e2e, pas l'état de la VM | AppHost branche task-525 force la même dimension que le faux serveur ; mobile 91/91 et Angular 113/113 verts sur forge-1, dont les parcours SEARCH. |
| MDN | L'assertion attendait `CRLF`, le texte lu sous Linux contient `LF` | Assertion de fin de ligne non portable | Normalisation CRLF→LF ; suite application forge-1 : 4 521 passés, 1 sauté, 0 échec. |
| GreenMail / réutilisation SMTP | Le test de deux envois échouait à l'établissement SMTPS | Le test attendait le bandeau de démarrage, émis avant l'ouverture du port ; attente ajoutée sur le port TLS | Le test GreenMail ciblé passe sur forge-1 et forge-2. |
| TLS / suite de chiffrement | La connexion échoue comme prévu, mais OpenSSL retourne un message SSL/TLS générique au lieu de `TLS connection rejected` | Assertion sur le texte propre à une plateforme ; sécurité toujours vérifiée par l'absence de `AUTH` et l'absence de demande de jeton | Test TLS ciblé vert sur forge-1 et forge-2. |
| pgvector | 4 tests lèvent `different vector dimensions 3 and 1536` | Fixtures 3D persistées dans la base PostgreSQL partagée, consommée par des recherches 1536D | Les fixtures sont maintenant 1536D ; tests sémantiques + diagnostics ciblés verts sur forge-1 et forge-2. |
| Partitions audit | Attendu 5 partitions, mesuré 6 | Le test comptait toutes les partitions du parent partagé, dont une partition historique valide | Le test vérifie les partitions requises, puis l'invariance de l'ensemble après un second passage ; ciblé vert sur forge-1 et forge-2. |

Sur la branche corrigée et la base e2e de forge-1, la commande `cd ~/HealthPlatform/Client/Mobile && npm run e2e:headless:all`
a produit `exitCode: 0`, `suite: green`, `parity: green` : mobile **91 passés, 0 flaky** ; Angular **113 passés,
0 échec final, 3 rejoués avec succès**. Tous les scénarios de recherche du catalogue sont `ok: true` dans le rapport
Angular. Sur forge-2, les 34 tests d'intégration ciblés passent (`dotnet test tests/mss.mail.integration.tests/...`
avec les six filtres de la suite pgvector/TLS/GreenMail/partitions), et les deux tests du contrôle IA passent
(`E2eProfileTests.FakeAiEmbeddingConfiguration_MatchesTheFakeProviderCommand` et
`FakeAiTests.OllamaConnector_GetsDeterministicUnitVectors_FromTheFakeServer`). `bash Tools/devvm/e2e-prereqs.sh
forge-1 forge-2 forge-3` a terminé à 0 ; sur chaque VM, le contrôle IA donne 2/2. Le premier essai forge-3 avait
échoué sur `NU1301` / GitHub Packages 401, le paquet 658.0.0 étant absent du cache ; le script copie maintenant le
paquet épinglé depuis le cache NuGet du poste, sans transmettre de jeton. L'essai suivant a restauré forge-3 et les
Task-branch validation on all three VMs is recorded in the final section. `develop` remains pending human PR integration and revalidation.

## Final validation - 2026-12-13

All commands below ran on the task-525 branches, not on `develop`:

- **API-mail full solution** - `dotnet test HealthPlatform.Api.Mail.sln`: exit 0 on forge-1, forge-2 and forge-3. Each VM: Domain 388/388, Infrastructure 750/750, Application 4,521 passed + 1 skipped, API 1,448/1,448, Integration 1,482 passed + 18 skipped. Total per VM: **8,589 passed, 19 skipped, 0 failed**.
- **forge-2 E2E** - standalone mobile: 91/91, no retries; Angular: 116/116, no retries; `gate` reports and parity green. An earlier combined attempt had a transient socket hang-up in TRIAGE-002; its isolated repeat (3/3) and both standalone lanes passed without flaky tests.
- **forge-3 E2E** - mobile: 91/91, no retries; Angular: 114 passed, 2 successful retries (TRIAGE-007, DASH-002), no final failures; `gate` and parity green. The combined attempt hit an HTTP 409 setup conflict in SHARED-001; that scenario passed alone (42.9 s). Angular teardown reported forced shutdown after 3 min; a follow-up check found no E2E ports listening.
- **forge-1 E2E** - earlier validation recorded above: mobile 91/91, Angular 113 passed, 3 successful retries; `gate` green and SEARCH scenarios green.
- **API-mail PR**: [#398](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/398), open against `develop`, not merged.
- **API-mail task-522 PR**: context comment added to [#397](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/397#issuecomment-7663792240): baseline failures are handled by task-525; `develop` will only be reported green after integration and revalidation.
- **Angular**: pushed branch `fix/525-angular-audit-e2e-isolation`, commit `a2a7ea31`; targeted E2E passed on forge-1 and the reference VM. Azure DevOps PR to `feature/nova-mss-weda-integration` still needs creation.

These runs prove the task branches green on all three VMs. They do not prove `develop` green: PR #398 is unmerged and the Angular fix is not yet integrated. The `develop` green criteria and post-merge reruns remain pending HAG.

## Objective

The forge and api-mail task branches are validated on forge-1/2/3: `/e2e` (mobile and Angular lanes, `gate`) and the full API-mail suite are green, without bypasses. `develop` must be revalidated after human integration of the PRs; until then no `develop` green criterion is checked.
## Definition of Done

- [x] **Diagnostic consigné dans la task, cause mesurée par famille** (pas d'hypothèse) : recherche 409, MDN,
      TLS, pgvector, partitions, GreenMail / SMTP. Pour chacune : la cause, la preuve (commande et sortie), et la
      réponse à la question « environnement de la VM ou test non portable ? ».
- [x] **Search on task branches**: the AppHost E2E embedding dimension now matches the fake provider; AI checks passed 2/2 on all VMs and SEARCH scenarios passed in the forge-1 report. Rerun `/e2e` on `develop` after merge.
- [x] **API-mail task branch**: full solution passed on forge-1/2/3 (8,589 passed, 19 skipped, 0 failed per VM). Re-run `develop` after PR #398 merges.
- [x] **Task branches validated on all three VMs**: `e2e-prereqs.sh` AI checks passed on forge-1/2/3; corrected E2E and API-mail suites passed there. `develop` after merge remains pending.
- [ ] **Preuve rouge → vert** : pour chaque correctif d'outillage, l'état d'avant est vu rouge sur une VM, puis vert.
      Exemple : le 409 reproduit, puis disparu.
- [x] **Prévention, `.claude/commands/review.md`** : l'étape 1 dit en clair qu'un test rouge aussi rouge sur `develop`
      ne permet pas d'ouvrir la PR. La validation échoue, `questions/{task-id}.md` nomme les tests et dit s'ils sont
      rouges sur `develop`, et la décision revient à l'humain.
- [x] **Prévention, contrôle d'environnement** : `Tools/devvm/` gagne un contrôle rapide, joué par
      `e2e-prereqs.sh` en fin de pose. Il sonde la dimension servie par l'API e2e et la configuration IA vue par
      l'AppHost, et sort non nul sur un écart. Il a des tests si c'est un script avec de la logique.
- [x] `CLAUDE.md`, section « Couloirs parallèles » : une ligne dit ce qu'une VM doit avoir pour être verte, et le
      contrôle qui le vérifie.
- [x] PR api-mail #397 (task-522): context comment added; link is in the validation section. Baseline failures are addressed in #398.

## Manual Test Plan

1. `ssh forge-1`, puis sur `develop` : `cd ~/HealthPlatform/Api/Mail && dotnet test HealthPlatform.Api.Mail.sln`.
   Attendu : 0 échec.
2. Sur forge-1, `/e2e` hors task sur `develop` (ou la commande de `agents/e2e.md` pour les deux voies ensemble).
   Attendu : porte `gate` verte, parcours E2E-SEARCH verts sur les deux voies.
3. Depuis le poste : `bash Tools/devvm/e2e-prereqs.sh forge-2`. Attendu : le contrôle d'environnement passe. Puis
   rejouer 1 et 2 sur forge-2.
4. Fausser volontairement la configuration IA sur une VM (la variable identifiée au diagnostic). Attendu : le
   contrôle d'environnement sort non nul et nomme l'écart. Puis restaurer.
5. Lancer `/pilote` sur une petite task api-mail. Attendu : `/e2e` vert et `/review` sans test rouge accepté.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage des VM de la forge
- **Vague Ségur** : hors Ségur — aucune fonction produit touchée
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient manipulé (jeux e2e synthétiques)
- **Authentification PS** : non applicable
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucune trace produit modifiée
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — VM de développement, jeux de test synthétiques. Les secrets recopiés du poste restent
  hors dépôt (`~/.forge-vm.env`, 600), et le contrôle d'environnement n'affiche aucune valeur de secret
- **AIPD / impact RGPD** : inchangé

## Branches

> **Mode** : plan de contrôle + diagnostic sur les VM. `/start` lancé par l'humain le 2026-12-12 sur le poste. La partie
> `forge` se fait dans la session, sur `develop` du plan de contrôle, et l'humain relit le diff avant le push (règle 5,
> règle d'or 7), comme task-347, task-433 et task-484.

- `forge` (plan de contrôle, racine du workspace) : **aucune branche**.
- `api-mail` (pushed): `chore/task-525-vm-de-la-forge-recherche-et-suite-api`; [branch](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/task-525-vm-de-la-forge-recherche-et-suite-api), PR [#398](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/398), open/unmerged.
- `Angular` (pushed): `fix/525-angular-audit-e2e-isolation`, commit `a2a7ea31`; Azure DevOps PR still needs creation against `feature/nova-mss-weda-integration`.

## Timings

*(généré par `tools/timing/report.sh --task task-525 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 38 s | — | — | — | — |
| **Total cycle** | | **38 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |