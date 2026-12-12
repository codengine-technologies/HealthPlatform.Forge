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
| /e2e | failed | 49 min 56 s | — | — | — | e2e ×2 (48 min 28 s), régression préexistante : recherche 409 sur forge-1 (14 rouges hors diff) |
| **Total cycle** | | **1 h 23 min** | **3 (1 min 36 s)** | **3 (26 min 11 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : restore ×4 (24 s)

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

## Sonar log

**Sonar : skipped — aucun fichier analysé par Sonar** (décision humaine du 2026-11-19, task-485). Le diff d'api-mail ne porte
que `src/AppHost/mss.mail.AppHost.csproj` et la suppression de `src/AppHost/packages.lock.json` : aucun fichier `.cs`
hors exclusions (`git diff --name-only origin/develop...HEAD -- '*.cs' …` vide). Aucune analyse, aucun KPI pour cette task.

## Lint log

- `/lint-angular` : skipped — client-angular non touché (non listé, arbre propre sur `feature/nova-mss-weda-integration`).
- `/lint-mobile` : skipped — client-mobile non touché (non listé, arbre propre).

## E2E log

> ⚠️ **flaky récurrent → task de stabilisation à ouvrir** : E2E-SESSION-004 (angular), 4ᵉ occurrence.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ❌ rouge (jouée, avec angular) | 89 verts, 0 flaky, 2 rouges, 0 quarantaine | 48 min 27 s (dont 16 min 10 s d'attente de la voie Angular) |
| angular | api-mail touché | ❌ rouge (jouée, avec mobile) | 12 rouges, 3 flaky, 1 quarantaine (verte) | 48 min 25 s |

- Phases : mobile — montage 103 s (build 15 s, reset 2 s, **AppHost 47 s**, seed 40 s), suite 30 min 31 s, parité 1 s, démontage 2 s ; angular — backend 104 s, suite 46 min 40 s, parité 1 s.
- **L'AppHost démarre** (clause de DOD) : montage et seed réussis sur les deux voies, 89 + ~100 parcours verts contre le backend monté par l'AppHost de la branche.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par la task)
- Quarantaines : E2E-COMPOSE-002 (task-350) — verte
- Divergences ouvertes : 9 (E2E-SEARCH-001, 004 à 010, 012, mobile — task-450, task-451)
- Parcours touchés sans spec e2e modifié : aucun (aucun écran touché)
- Démontage : complet (aucun conteneur e2e résiduel, ports libres)
- **Cause des rouges, hors diff** : 12 rouges de recherche (mobile E2E-SEARCH-002/003 ; angular E2E-SEARCH-002 à 007, 009, 010, 012, 015) = `POST /search` répond **409** (modèle d'embedding actif ≠ dimension des vecteurs indexés). Même panne de la recherche sur les VM que la référence `develop` relevée par task-519 sur forge-1 (« La recherche est en panne sur les VM : à instruire par une task »). 2 rouges angular `socket hang up` (E2E-DETAIL-001, E2E-MAILBOX-005), non rejoués isolés.

**E2E : ROUGE** — 14 motif(s) de blocage.

**Bloquant** (14) :

- [mobile] rouge : « recherche — un mot rare et accentué trouve son message » (E2E-SEARCH-002)
- [mobile] rouge : « recherche — un numéro de dossier trouve son message, et un seul » (E2E-SEARCH-003)
- [angular] rouge : « détail — Répondre et Transférer partent avec le message d’origine, même cliqués pendant son chargement » (E2E-DETAIL-001)
- [angular] rouge : « recherche — un mot rare et accentué trouve son message » (E2E-SEARCH-002)
- [angular] rouge : « recherche — un numéro de dossier trouve son message, et un seul » (E2E-SEARCH-003)
- [angular] rouge : « recherche — le détail surligne ce qui a été cherché, pas les mots ignorés » (E2E-SEARCH-015)
- [angular] rouge : « recherche — un nom de patient sans accent trouve ses messages, puis les messages partiels » (E2E-SEARCH-004)
- [angular] rouge : « recherche — un mot absent de la boîte affiche « Aucun résultat » » (E2E-SEARCH-005)
- [angular] rouge : « recherche — « Voir plus » affiche la suite, jusqu’au dernier résultat » (E2E-SEARCH-006)
- [angular] rouge : « recherche — une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée » (E2E-SEARCH-007)
- [angular] rouge : « recherche — retirer une étiquette relance sans elle, « Fermer la recherche » rend le dossier à sa position » (E2E-SEARCH-009)
- [angular] rouge : « recherche — reconnaître un résultat et ouvrir le dossier du patient » (E2E-SEARCH-010)
- [angular] rouge : « recherche — traiter tous les résultats, y compris ceux qui ne sont pas chargés » (E2E-SEARCH-012)
- [angular] rouge : « messagerie — le délégataire refusé par l’opérateur perd l’accès ; le titulaire garde le sien » (E2E-MAILBOX-005)

**Flaky (vert au second essai, non bloquant)** (3) :

- [angular] « patients — rattacher à la main un document sans INS à une fiche cherchée par son nom » (E2E-PATIENT-002)
- [angular] « session — après la déconnexion, la personne suivante n’arrive jamais dans la boîte de la précédente » (E2E-SESSION-004)
- [angular] « paramètres — « Icône classique » pour la liste, retenue après rechargement, puis retour à l’anneau » (E2E-SETTINGS-005)

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ⚠️ flaky | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ❌ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 2 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ❌ | ❌ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ❌ | ❌ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ❌ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ❌ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ❌ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ❌ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ❌ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ❌ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ❌ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ❌ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ❌ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ⚠️ flaky | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-CONV-004 | 1 | headless | En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 2 | headless | La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ⚠️ flaky | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| E2E-SETTINGS-007 | 1 | headless | Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
| E2E-SETTINGS-008 | 1 | headless | Choisir l'accès de l'assistant IA « Lecture et écriture », le retrouver après rechargement | ✅ | — |
| E2E-WEDA-004 | 1 | headless | Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | ✅ | — |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.
