# todo-task-505 — Serveur MCP messagerie : corriger les défauts de la recherche de bugs

**Repos**: api-mcp
**Reprises**: 1
**Dependencies**: aucune
**Epic**: E026
**Single frontend**: true

> **Origine.** Recherche de bugs dans `api-mcp` du 2026-12-10, à la demande de l'humain : 12 constats, relus dans
> le code. Décisions humaines du 2026-12-10 :
> - **une seule task** pour les 12 constats ;
> - **conservation** d'une session de médecin révoquée ou expirée : ses jetons chiffrés sont effacés dès la
>   révocation, la ligne est **supprimée au bout de 30 jours**.
>
> Deux constats ont été réévalués après lecture du proxy (`D:\Workspaces\psc-auth-proxy`) :
> - **constat 2** : le proxy rend toujours `accessTokenExpirationDateUtc`, un `DateTime` obligatoire égal à
>   l'échéance Keycloak. Il reste seulement l'erreur 500 de l'endpoint de jeton sur une erreur inattendue ;
> - **constat 4** : `/auth/refresh` ne change pas l'identifiant de session : il renvoie le même cookie
>   (`TokenRefreshController`, ligne 66). Il reste deux rafraîchissements forcés concurrents d'une même session.
>
> Scope limité à `api-mcp` : aucun contrat d'api-mail ni écran n'est touché.

## Objectif

Le médecin se connecte sans être bloqué par les autres, et reste connecté tant que sa session e-CPS vit. Sa
recherche lui rend les messages dans l'ordre de pertinence. Le serveur ne garde pas de jetons de médecin dont
plus personne ne se sert.

## Règles métier

1. **La limite de demandes de connexion vise la vraie adresse du médecin.** Derrière un répartiteur, l'adresse
   lue est celle transmise par un proxy **déclaré dans la configuration**. Un en-tête `X-Forwarded-For` envoyé par
   un appelant non déclaré est ignoré : sinon n'importe qui contournerait la limite. *(constat 1)*
2. **Le RPPS ne contient que les chiffres 0 à 9.** Un RPPS en chiffres d'un autre alphabet (arabe, pleine largeur…)
   est refusé avec le message de format, sans appel au proxy et sans consommer la limite. *(constat 7)*
3. **La page d'attente ne se fige jamais.** Une interrogation de l'état qui échoue est retentée, jusqu'à
   l'expiration de la connexion (10 minutes). *(constat 6)*
4. **Une demande d'autorisation reprend après la connexion avec tous ses paramètres**, qu'elle arrive en `GET`
   ou en `POST`. *(constat 10)*
5. **Le transport non chiffré n'est admis qu'en développement et en tests** (`Development`, `Testing`). Tout autre
   environnement refuse de démarrer avec `Mcp:AllowInsecureHttp`. *(constat 11)*
6. **L'endpoint de jeton ne répond jamais 500.** Une réponse inattendue du proxy, ou une base indisponible,
   donne `temporarily_unavailable`. *(constat 2)*
7. **Une session de médecin n'est rafraîchie qu'une fois à la fois, toutes instances confondues.** Le second
   demandeur attend, puis reprend la session rafraîchie sans rappeler le proxy. Un rafraîchissement lent ne
   retarde pas les autres médecins. *(constats 4 et 8)*
8. **Les scopes accordés sont ceux demandés**, dans la limite des scopes autorisés. Sans `offline_access`
   demandé, aucun jeton de rafraîchissement n'est délivré. *(constat 9)*
9. **La recherche rend ses résultats dans l'ordre de pertinence d'api-mail**, même s'ils viennent de plusieurs
   dossiers. *(constat 5)*
10. **Une session de médecin qui ne sert plus est révoquée, puis supprimée** *(constat 3)* :
    - une session dont la connexion n'a abouti à aucune autorisation dans les **10 minutes** est révoquée. C'est le
      cas d'un onglet fermé ou d'une autre instance derrière le répartiteur ;
    - une session dont plus aucun jeton MCP ne peut servir (aucun rafraîchissement depuis la durée de vie du jeton
      de rafraîchissement, plus la durée du jeton d'accès) est révoquée ;
    - à la révocation, le jeton Keycloak et la session du proxy chiffrés sont **effacés** de la ligne ;
    - une ligne révoquée est **supprimée 30 jours** après sa révocation. Décision humaine du 2026-12-10 ;
    - les jetons et autorisations OpenIddict expirés ou révoqués sont élagués.
11. **Plusieurs instances peuvent démarrer ensemble.** L'alignement des clients OAuth sur la configuration ne se
    fait qu'une instance à la fois. Une instance qui démarre ne plante pas parce qu'une autre a déjà créé le
    client. *(constat 12)*

## Constats d'origine (pour /develop)

| # | Constat | Site au commit `26ff7d0` |
|---|---|---|
| 1 | Limite par IP globale derrière un répartiteur (`RemoteIpAddress`, pas de `UseForwardedHeaders`) | `Login/LoginEndpoints.cs:108`, `Program.cs` |
| 2 | `/connect/token` : seules deux exceptions traduites, toute autre → 500 | `Authorization/AuthorizationEndpoints.cs:99-119`, `Proxy/PscProxyClient.cs:123` |
| 3 | Sessions jamais révoquées ni purgées ; jetons OpenIddict non élagués | `Login/CibaLoginService.cs:81-84`, `Grants/DoctorGrantStore.cs`, `Hosting/ServiceRegistration.cs:105-145` |
| 4 | Verrou de rafraîchissement en mémoire de l'instance ; pas de relecture de l'échéance après le verrou | `Grants/DoctorSessionProvider.cs:57`, `:77-90` |
| 5 | `search_messages` regroupe par dossier et perd l'ordre de pertinence | `Tools/MailTools.cs:85-96` |
| 6 | Boucle d'attente sans `catch` : une erreur l'arrête | `Login/LoginPages.cs:73-86` |
| 7 | `\d` admet les chiffres Unicode | `Logging/Rpps.cs:18` |
| 8 | 64 verrous partagés : un rafraîchissement lent bloque ~1/64 des médecins | `Grants/DoctorSessionProvider.cs:57`, `:79-80` |
| 9 | `offline_access` toujours posé | `Authorization/AuthorizationEndpoints.cs:151` |
| 10 | `POST /connect/authorize` : retour sans les paramètres du formulaire | `Authorization/AuthorizationEndpoints.cs:45` |
| 11 | Garde `AllowInsecureHttp` limitée à `Production` | `Hosting/ServiceRegistration.cs:39` |
| 12 | Alignement concurrent des clients OAuth au démarrage | `Authorization/StartupInitializer.cs:46-57` |

## Definition of Done

- [x] Build `HealthPlatform.Api.Mcp.sln` : 0 erreur ; tests : 0 échec
- [x] Tests unitaires par règle : format du RPPS (chiffres ASCII seulement), choix de l'adresse cliente (proxy déclaré / non déclaré), intersection des scopes, remise des résultats de recherche dans l'ordre des hits, critères de révocation et de suppression d'une session, garde `AllowInsecureHttp` par environnement
- [x] Test d'intégration de bout en bout pour `POST /login/start` : derrière un proxy déclaré, deux `X-Forwarded-For` différents ont chacun leur propre limite, et le 21e envoi depuis la même adresse (RPPS tous différents) rend 429 ; un `X-Forwarded-For` venu d'un appelant non déclaré est ignoré. Vu rouge (règle 1b) *(règle 1)*
- [x] Test d'intégration de bout en bout pour `POST /login/start` : un RPPS en chiffres non ASCII rend le message de format, le proxy simulé ne reçoit aucun appel, et la limite de ce RPPS n'est pas entamée. Vu rouge *(règle 2)*
- [x] Test d'intégration de bout en bout pour `POST /connect/authorize` : après la connexion e-CPS, le retour reprend `client_id`, `redirect_uri`, `code_challenge` et `resource`, et un code est délivré au client. Vu rouge *(règle 4)*
- [x] Test d'intégration de bout en bout pour `POST /connect/token` (rafraîchissement) : le proxy simulé rend un corps illisible en 200 → `temporarily_unavailable` lu dans la réponse, jamais 500 ; la session n'est pas révoquée. Vu rouge *(règle 6)*
- [x] Test d'intégration : deux appels d'outil concurrents sur une session à rafraîchir, servis par **deux hôtes** sur la même base → le proxy simulé reçoit **un seul** `/auth/refresh`, et les deux appels réussissent. Vu rouge *(règle 7)*
- [x] Test d'intégration de bout en bout pour `POST /connect/token` : une autorisation demandée sans `offline_access` ne reçoit pas de `refresh_token` ; avec `offline_access`, elle en reçoit un. Vu rouge *(règle 8)*
- [x] Test d'intégration de bout en bout pour l'outil `search_messages` : api-mail simulé rend des hits de deux dossiers entrelacés (`INBOX:1, Sent:2, INBOX:3`) → l'outil les rend dans cet ordre. Vu rouge *(règle 9)*
- [x] Test d'intégration de la purge, sur la vraie base du fixture :
  - une connexion validée sans autorisation au bout de 10 minutes est révoquée, ses jetons chiffrés sont effacés, et une autorisation tentée ensuite avec ce cookie de connexion échoue ;
  - une session révoquée depuis plus de 30 jours est supprimée, une session révoquée depuis 29 jours est gardée ;
  - un jeton OpenIddict expiré est élagué.

  Temps simulé (`TimeProvider`), vu rouge *(règle 10)*
- [x] Test d'intégration : deux hôtes démarrent en même temps sur une base vide → aucun ne plante, et chaque client configuré existe une seule fois. Vu rouge *(règle 11)*
- [x] Page d'attente : la boucle d'interrogation retente après une erreur réseau ou une réponse non JSON, prouvée par un test qui fait échouer une interrogation puis valide la connexion *(règle 3)*
- [x] Démarrage refusé avec `Mcp:AllowInsecureHttp` sous `Staging` (test unitaire ou d'intégration de l'assemblage) *(règle 5)*
- [x] Toute migration de schéma relue (règle 7c) : aucune opération fantôme, `has-pending-model-changes` propre
- [x] Aucune donnée de santé ni RPPS en clair dans les journaux ajoutés : purge et rafraîchissement journalisent l'identifiant de session, jamais le RPPS en clair ni un jeton
- [x] Configuration documentée dans le README d'api-mcp : proxies déclarés (adresses ou réseaux) et réglages de la purge, sans secret commité

## Manual Test Plan

Prérequis : la pile locale de connexion de task-478 (Keycloak, psc-auth-proxy en instances Keycloak `https://localhost:8081/v1` et
CIBA `https://localhost:7129/v1`, api-mail par son AppHost). Il faut aussi un RPPS de test e-CPS du bac à sable.

1. `cd Api/Mcp && dotnet run --project src/HealthPlatform.Api.Mcp`, puis
   `claude mcp add --transport http messagerie {url}/mcp` et s'authentifier depuis `/mcp` dans Claude Code.
2. Sur la page de connexion, saisir un RPPS en chiffres pleine largeur (par exemple `１２３４５６７８９０１`) : le
   message de format s'affiche et aucune notification n'arrive sur le téléphone.
3. Saisir le vrai RPPS. Pendant l'attente, couper le réseau du poste 10 secondes, puis le rétablir et valider sur
   le téléphone : la page reprend et la connexion aboutit.
4. Demander « Cherche les messages de biologie » : les résultats sont classés du plus pertinent au moins pertinent,
   même quand ils viennent de plusieurs dossiers. Le premier résultat correspond le mieux.
5. Lancer une connexion, valider sur le téléphone, puis fermer l'onglet avant le retour vers l'assistant. Au bout de
   10 minutes, la session correspondante est révoquée en base (`doctor_grants.revoked_at` renseigné, jetons
   chiffrés vides).
6. Démarrer le serveur avec `ASPNETCORE_ENVIRONMENT=Staging` et `Mcp__AllowInsecureHttp=true` : il refuse de
   démarrer avec un message clair.
7. Utiliser l'assistant normalement pendant 20 minutes (au-delà de la durée du jeton d'accès) : aucune nouvelle
   validation e-CPS n'est demandée.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctifs du canal d'accès MCP à la messagerie existante
- **Vague Ségur** : hors Ségur — même raison
- **Exigences DSR honorées** : non applicable — aucune fonction référencée n'est modifiée
- **INS** : non applicable — aucun patient manipulé ni identifié par le serveur MCP
- **Authentification PS** : inchangée — Pro Santé Connect en CIBA (application e-CPS ou carte CPS) via psc-auth-proxy,
  niveau eIDAS substantiel. La task renforce la limite de demandes et la validation du RPPS
- **Habilitations** : inchangées — RPPS issu de PSC ; rattachement, rôle et verdict de l'opérateur décidés par api-mail
  (règle 14)
- **Interop CI-SIS** : non applicable — JSON-RPC MCP propriétaire
- **Tracé PGSSI-S** :
  - la révocation d'une session (motif : connexion non aboutie, inactivité) et sa suppression sont journalisées par
    api-mcp, avec l'identifiant de session, sans RPPS en clair ;
  - le journal des jetons existant est inchangé ;
  - les accès aux données restent tracés par api-mail au nom du médecin (`HealthDataAccess`, 3 653 jours)
- **Consentement patient** : non applicable — accès du médecin à sa propre messagerie
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS de la plateforme. La task **réduit** la durée de conservation
  des jetons de médecin chiffrés (effacés à la révocation, ligne supprimée à 30 jours). Le flux vers l'éditeur du
  client IA reste celui arbitré pour task-478 / task-479
- **AIPD / impact RGPD** : inchangée sur le fond. La durée de conservation des sessions MCP (30 jours après révocation)
  est à reporter dans le registre si l'AIPD d'api-mcp la mentionne

## Notes techniques (orientations pour /develop, non contractuelles)

- Adresse cliente : `ForwardedHeadersOptions` avec `KnownProxies` / `KnownNetworks` tirés de la configuration ; liste
  vide = en-têtes ignorés (comportement actuel, sûr).
- Verrou de rafraîchissement : verrou consultatif PostgreSQL par session (`pg_advisory_xact_lock` sur une clé tirée
  de l'identifiant), puis relecture de l'échéance avant d'appeler le proxy. Il remplace les 64 sémaphores partagés.
- Purge : service hébergé périodique, sous un verrou consultatif (une instance à la fois). Élagage OpenIddict :
  `IOpenIddictTokenManager.PruneAsync` / `IOpenIddictAuthorizationManager.PruneAsync`, ou l'intégration Quartz.
  Le marqueur « autorisation accordée » de la session est posé par `/connect/authorize`.
- `POST /connect/authorize` : reconstruire l'URL de retour à partir des paramètres de la requête OpenIddict, ou
  rediriger d'abord en `GET` avec les mêmes paramètres.
- Démarrage : `SyncClientsAsync` sous verrou consultatif ; vérifier que `MigrateAsync` d'EF Core 10 / Npgsql prend
  bien son propre verrou.
- Hors périmètre : fermer la session du proxy à la révocation (route de déconnexion de psc-auth-proxy). À proposer en
  task séparée si l'humain le souhaite.

## Branches
- `api-mcp` (pushed) : fix/task-505-mcp-messagerie-corriger-les-defauts-de — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/fix/task-505-mcp-messagerie-corriger-les-defauts-de
- Pré-flight : les 6 dépôts automatisés sur `develop` ; `host` (Host/Modules) et `interop` sans `.git` à leur racine (préfixe non vide), notés, non bloquants.

## Develop log

**Commits api-mcp** (`fix/task-505-…`, depuis `origin/develop` 26ff7d0) :

- `29543d5` fix(deps) — épingle `Microsoft.Bcl.Cryptography` 10.0.16 ;
- `ff013a4` fix(mcp) — les douze constats ;
- `599c86f` refactor(mcp) — passe qualité `/simplify`.

**Préalable hors périmètre, bloquant** : l'avis GHSA-jhxf-6qff-p2jg, publié le 2026-12-10, rend
`Microsoft.Bcl.Cryptography` 10.0.2 vulnérable (NU1903). Cette version arrive en transitif par OpenIddict et
IdentityModel. Avec `TreatWarningsAsErrors`, le build d'api-mcp était **rouge sur `develop` même**, avant toute
modification. Correctif : épingle 10.0.16 dans un commit séparé. **À vérifier par l'humain** : les autres dépôts
.NET qui tirent ce paquet (api-mail, client-blazor…) rougiront de la même façon à leur prochaine restauration.

**Implémentation, règle par règle** :

| Règle | Correctif |
|---|---|
| 1 | `Mcp:ForwardedHeaders` (`KnownProxies`, `KnownNetworks`). `UseForwardedHeaders` n'est branché que si un répartiteur est déclaré : le middleware croit tout le monde quand ses listes sont vides. `ForwardLimit` est nul ; une valeur illisible arrête le démarrage. |
| 2 | `Rpps.IsValid` : `^[0-9]{11}\z` (chiffres ASCII, pas de saut de ligne final). |
| 3 | Page d'attente : échéance calculée sur `PendingLifetime`. Une erreur réseau ou une réponse non JSON est retentée ; à l'échéance, le message d'expiration s'affiche. |
| 4 | Retour après connexion rebâti en `GET` depuis tous les paramètres de la demande (`ReturnUrl(OpenIddictRequest)`). La demande arrivée en `POST` est donc reprise avec son formulaire. |
| 5 | `Mcp:AllowInsecureHttp` refusé hors `Development` et `Testing`. |
| 6 | `PscProxyClient` : un corps illisible est journalisé (`answered an unreadable body`) puis rendu `Unavailable`. Endpoint de jeton : toute autre erreur inattendue du contrôle de session rend `temporarily_unavailable`, jamais 500. |
| 7 | Les 64 sémaphores en mémoire sont remplacés par un verrou consultatif PostgreSQL par session (`pg_advisory_xact_lock`, clé 64 bits), dans une transaction. Sous le verrou, la session est relue : si une autre requête l'a déjà rafraîchie, elle est reprise sans rappeler le proxy. L'endpoint de jeton rappelle toujours le proxy (`seen: null`). |
| 8 | Scopes accordés = scopes demandés ∩ `GrantedScopes` (`McpClaims.Grantable`). Pas de `refresh_token` sans `offline_access`. |
| 9 | `search_messages` relit les en-têtes dossier par dossier, puis les rend dans l'ordre des hits d'api-mail (`InHitOrder`). |
| 10 | `DoctorGrantPurge` (`BackgroundService`, `Mcp:PurgeIntervalMinutes`, une instance à la fois via `pg_try_advisory_xact_lock`) : connexion jamais autorisée révoquée à 10 min ; session autorisée révoquée quand plus aucun jeton de rafraîchissement ne peut s'en servir (8 h + 15 min + 5 min) ; jetons chiffrés effacés à toute révocation ; ligne supprimée 30 jours après (décision humaine du 2026-12-10) ; `PruneAsync` des jetons et autorisations OpenIddict. Nouvelle colonne `AuthorizedAt`, posée à l'autorisation. Durée du code d'autorisation fixée à 5 min. |
| 11 | Démarrage : migrations **et** alignement des clients sous un verrou consultatif de session (`HoldAsync`). |

**Migration `20261210135438_GrantRetention` — audit règle 7c** :

- Relue : `AddColumn AuthorizedAt` (nullable), `CreateIndex IX_doctor_grants_RevokedAt`, et le `Down` symétrique. Aucune
  opération fantôme ; `.Designer.cs` et snapshot présents.
- Ajout à la main d'une reprise : `UPDATE doctor_grants SET "AuthorizedAt" = "CreatedAt" WHERE "AuthorizedAt" IS NULL`.
  Sans elle, la première purge révoquerait toutes les sessions existantes comme « jamais autorisées ».
- `dotnet ef migrations has-pending-model-changes` : « No changes have been made to the model since the last migration ».
- Point 5 : la purge supprime des lignes de session (jetons techniques, aucune donnée que voit le médecin). La
  suppression à 30 jours est la décision humaine du 2026-12-10 (« Supprimer après 30 jours »).

**Preuves rouges (règle 1b)** — tests écrits d'abord, puis joués sur le code d'avant le correctif : 17 rouges, tous
pour la bonne raison.

| Règle | Test | Rouge constaté |
|---|---|---|
| 1 | `LoginStart_BehindADeclaredProxy_…` | 429 pour le second médecin : toutes les requêtes comptées sous l'adresse du répartiteur |
| 2 | `LoginStart_ANonAsciiRpps_…` + `RppsTests` | page d'attente au lieu du message de format ; `IsValid` vrai sur les chiffres pleine chasse, arabes et `\n` final |
| 3 | `WaitingPageScriptTests` (×2) | une seule interrogation dans les deux scénarios : la boucle s'arrêtait à la première erreur |
| 4 | `AuthorizePost_ResumesAfterLogin_…` | retour `/connect/authorize` sans aucun paramètre |
| 5 | `InsecureHttpGuardTests` | `Staging`, `Recette` : le refus n'était pas celui d'`AllowInsecureHttp` |
| 6 | `Refresh_WhenTheProxyAnswersAnUnreadableBody_…` | `JsonException` propagée, soit un 500 |
| 7 | `ConcurrentToolCalls_OnTwoInstances_…` | 2 appels `/auth/refresh` au lieu d'un |
| 8 | `RedeemCode_IssuesARefreshToken_…` | `refresh_token` émis avec le seul scope `mail.read` |
| 9 | `SearchMessages_KeepsApiMailRelevanceOrder_…` | ordre INBOX 1, INBOX 3, Sent 2 |
| 11 | `ConcurrentStartup_OnAnEmptyDatabase_…` | 3 hôtes sur 4 en échec, 23505 sur `IX_OpenIddictApplications_ClientId` |

Code nouveau, prouvé par **mutation** (défaut réinjecté, test vu rouge, code restauré, recompilé) : 12 sur 12 rouges.

| Mutation | Test rouge |
|---|---|
| M1 purge sans les connexions abandonnées | `Purge_RevokesAConnectionNeverAuthorized_…` |
| M2 révocation sans effacement des jetons | les deux tests de révocation de `GrantPurgeTests` |
| M3 rétention sans la durée du jeton de rafraîchissement | `Purge_RevokesAnAuthorizedSession_…` (révoquée à 8 h) |
| M4 autorisation non marquée | `Purge_RevokesAnAuthorizedSession_…` |
| M5 aucune suppression à 30 jours | `Purge_DeletesSessionsRevokedForMoreThanThirtyDays` |
| M6 purge sans respect du verrou | `Purge_WhileAnotherInstancePurges_DoesNothing` |
| M7 jetons OpenIddict non purgés | `Purge_RevokesAnAuthorizedSession_…` (code racheté resté en base) |
| M8 démarrage sans verrou | `ConcurrentStartup_…` (3 sur 4 en échec) |
| M9 pas de repli sur erreur inattendue (endpoint de jeton) | `Refresh_WhenTheStoredSessionCannotBeRead_…` (`CryptographicException`) |
| M10 JSON illisible non rattrapé à la source | `Refresh_WhenTheProxyAnswersAnUnreadableBody_…` (journal absent) |
| M11 session déjà rafraîchie non reprise | `ConcurrentToolCalls_OnTwoInstances_…` |
| M12 verrou de session sans effet | `ConcurrentToolCalls_OnTwoInstances_…` |

**Constat en cours de route (règle 11)** : la seconde migration a révélé une course de plus. Deux hôtes appliquaient
la même migration (`42701 column "AuthorizedAt" already exists`). Le verrou de démarrage couvre donc les migrations,
et pas seulement l'alignement des clients (M8).

**Tests** : `dotnet test HealthPlatform.Api.Mcp.sln` : 267 réussis, 0 échec, sur le code poussé (`599c86f`), vert marqué.

**Contrats** : `contract_impact.py check` : api-mcp, client-mobile et client-angular sans impact.

**Données de santé** : aucune. La purge journalise l'identifiant de session ; le proxy, la route.
Aucun RPPS en clair, aucun jeton.

**Serena** : non utilisé (api-mcp hors périmètre de Serena), recherches par `git grep`.

### Reprise 1 (revue anticipée, passage 1)

Commit `27ac1a2`.

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| B1 base absente | `StartupInitializer.EnsureDatabaseAsync` : création avant le verrou de démarrage, `42P04` et `23505` tolérés | `ConcurrentStartup_OnAMissingDatabase_…` (4 hôtes) | code d'avant : 4 sur 4 en `3D000` |
| B2 base coupée sur `/connect/token` | `TokenEndpointBarrier`, avant l'authentification : `DbException` ou `TimeoutException`, même enveloppée, donne 503 `temporarily_unavailable` | `Refresh_WhenTheDatabaseIsDown_…`, `RedeemCode_WhenTheDatabaseIsDown_…` (hôte dédié, intercepteur qui fait échouer chaque commande) | code d'avant : `NpgsqlException` jusqu'au client ; mutation M14 (barrière retirée) : 2 rouges |
| B3 `offline_access` non annoncé | `ScopesSupported` = `mail.read`, `offline_access` | `ClientFollowingTheResourceMetadata_…` : scope lu dans `/.well-known/oauth-protected-resource` via le `WWW-Authenticate` du 401 | code d'avant : pas de `refresh_token` |
| S2 jetons des lignes déjà révoquées | la migration vide leurs jetons | `GrantRetentionMigration_…` : base migrée à `InitialCreate`, lignes insérées, puis migration complète (prouve aussi la reprise d'`AuthorizedAt`) | code d'avant : jeton resté |
| S4 purge atomique | révocations validées avant l'élagage OpenIddict | `Purge_WhenPruningFails_KeepsItsRevocations` (suppressions OpenIddict en échec) | mutation M13 (validation après l'élagage) : révocation perdue |

- **Correction annexe** : la passe qualité du premier passage avait laissé deux `<summary>` superposés dans
  `McpServerFixture`. Ils sont remis en ordre.
- **Tests unitaires** : `TokenEndpointBarrierTests`.
- **Migration** : seul ajout, la reprise SQL (aucun changement du modèle). Relue, aucune opération fantôme.
- **Suite** : 275 réussis, 0 échec, sur `27ac1a2` ; vert marqué.
- **Contrats** : aucun impact sur les trois consommateurs.
- **Passe qualité** : diff de la reprise relu. Aucun nettoyage : le `PrepareSuccessfulLogin` répété dans les classes
  de test existait déjà dans `ReviewFindingsTests`, hors du diff.
- **Serena** : non utilisé (api-mcp hors périmètre), git grep.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur indépendant (sous-agent, code et spécification seuls). Diff `origin/develop...599c86f` (37 fichiers).
Serena : non utilisé (api-mcp hors périmètre), git grep.

**Contrats (4c)** :
- api-mcp : aucun impact ;
- client-mobile : aucun impact ;
- client-angular : aucun impact.

**E2E (4b)** : aucune voie touchée (api-mcp seul), aucun parcours médecin modifié.

**Règle 1b (4a)** — comportement → test d'intégration → preuve rouge :

| Règle | Test d'intégration | Preuve rouge |
|---|---|---|
| 1 | `LoginStart_BehindADeclaredProxy_…` | code d'avant |
| 2 | `LoginStart_ANonAsciiRpps_…` | code d'avant |
| 3 | `WaitingPageScriptTests` (script réel de la page) | code d'avant |
| 4 | `AuthorizePost_ResumesAfterLogin_…` | code d'avant |
| 5 | `InsecureHttpGuardTests` (assemblage réel) | code d'avant |
| 6 | `Refresh_WhenTheProxyAnswersAnUnreadableBody_…`, `Refresh_WhenTheStoredSessionCannotBeRead_…` | code d'avant ; M9, M10. **Cas « base indisponible » non prouvé : B2** |
| 7 | `ConcurrentToolCalls_OnTwoInstances_…` | code d'avant ; M11, M12 |
| 8 | `RedeemCode_IssuesARefreshToken_…` | code d'avant |
| 9 | `SearchMessages_KeepsApiMailRelevanceOrder_…` | code d'avant |
| 10 | `GrantPurgeTests` (4 tests) | M1 à M7 |
| 11 | `ConcurrentStartup_OnAnEmptyDatabase_…` | code d'avant ; M8 |

#### À corriger par la reprise

- **B1 — un démarrage sur une base inexistante plante** (`StartupInitializer`). `HoldAsync` ouvre la connexion avant
  `MigrateAsync`, qui créait jusqu'ici la base absente. Sur un nouveau poste ou un nouvel environnement, `3D000` et
  l'hôte ne démarre pas.
  - Correctif : créer la base absente avant de prendre le verrou, en tolérant `42P04` (une autre instance l'a créée).
  - Test : démarrage concurrent sur un nom de base inexistant, vu rouge.
- **B2 — règle 6, base indisponible → 500 possible** (`/connect/token`). Le repli ne couvre que la vérification de la
  session. OpenIddict lit et écrit la base avant et après le handler, et le pipeline n'a pas de gestionnaire
  d'exception.
  - Correctif : barrière sur l'endpoint de jeton, où une `DbException` ou un `TimeoutException` donne
    `temporarily_unavailable`, jamais 500.
  - Test : coupure réelle de la base (intercepteur de commande qui lève une `NpgsqlException` sur un hôte dédié),
    sur un rafraîchissement et sur un échange de code, vu rouge.
- **B3 — régression du jeton de rafraîchissement** (`ProtectedResourceMetadata.ScopesSupported`). Les métadonnées de la
  ressource n'annoncent que `mail.read` ; un client MCP conforme demande donc `mail.read` seul, et ne reçoit plus de
  jeton de rafraîchissement (règle 8). Le médecin revalide sa carte e-CPS toutes les 15 min. Avant la branche,
  `offline_access` était toujours accordé. Le pilote de test, qui force `offline_access`, le masque.
  - Correctif : annoncer `offline_access` dans `scopes_supported`.
  - Test d'intégration : choisir le scope depuis `/.well-known/oauth-protected-resource`, puis obtenir un jeton de
    rafraîchissement. Vu rouge.
- **S2 — les lignes révoquées avant la migration gardent leurs jetons chiffrés** jusqu'à 30 jours (règle 10 : effacés à
  la révocation). Correctif : la migration de reprise vide aussi les jetons des lignes déjà révoquées.
- **S4 — une purge dont l'élagage OpenIddict échoue annule aussi ses révocations.** Correctif : valider révocations et
  suppressions avant l'élagage.

#### Arbitrage humain

- **Le scope `mail.read` n'est pas exigé sur `/mcp`.** Depuis la règle 8, un jeton demandé sans scope, ou avec le
  seul `offline_access`, ne porte pas `mail.read` mais lit quand même la messagerie : le scope ne restreint rien.
  - Recommandation de la forge : exiger `mail.read` sur `/mcp`, avec un 403 `insufficient_scope`.
  - Risque : un client qui ne demande aucun scope ne lirait plus rien. À trancher au merge.

#### Suggestions (non bloquantes)

- **S1 — un rafraîchissement lent tient une connexion du pool** : appel au proxy, jusqu'à 30 s, dans la transaction
  du verrou. Sous un proxy dégradé et à forte charge, environ 100 rafraîchissements simultanés épuiseraient le pool
  Npgsql par défaut. Avant la branche, aucune connexion n'était tenue pendant l'appel réseau. À mesurer au banc ;
  alternative : un bail en colonne.
- **S3 — une session sans `offline_access` garde ses jetons 8 h 20** alors qu'elle devient inutilisable en environ
  20 min. Il faudrait enregistrer à l'autorisation si `offline_access` a été accordé.

### Passage 2 (revue anticipée) — APPROVED

**approved at** : `api-mcp` `27ac1a2`. Relecteur indépendant (sous-agent), lecture seule.
Serena : non applicable (api-mcp hors périmètre Serena), recherche par `git grep`.

**4c — consommateurs** (`contract_impact.py check`, sortie 0) :
- api-mcp : aucun impact
- client-mobile : aucun impact (avertissement de lecture tolérante préexistant, sans effet)
- client-angular : aucun impact (même avertissement préexistant)

**Diff de la reprise (`599c86f..27ac1a2`) : rien de cassé.**
- Verrou de démarrage : la base est créée avant que la connexion du verrou soit ouverte. Le verrou est libéré si le
  démarrage échoue. Pas d'interblocage avec le verrou de migration Npgsql. Les espaces de clés ne se recouvrent pas.
- Barrière `/connect/token` :
  - placée avant l'authentification, elle couvre aussi l'écriture des jetons ;
  - corps de réponse fixe, en-tête `no-store`, garde `HasStarted` ;
  - ne capture que `DbException` et `TimeoutException`.
- Purge : la validation précède l'élagage, qui se fait hors verrou. L'élagage OpenIddict 7 est un `ExecuteDelete`
  idempotent.
- Migration : efface les secrets techniques des sessions révoquées, que plus aucun code ne lit. Ce ne sont pas des
  données vues par le médecin, la règle 7c point 5 ne s'applique donc pas. Aucune opération fantôme.

**Constats du passage 1 : tous corrigés.**

| # | Preuve (test) | Rouge |
|---|---|---|
| B1 | `ConcurrentStartup_OnAMissingDatabase_CreatesItOnce_AndRegistersEachClientOnce` | code d'avant (3D000) |
| B2 | `Refresh_WhenTheDatabaseIsDown_…`, `RedeemCode_WhenTheDatabaseIsDown_…` : vraie pile HTTP, vraie exception Npgsql, 503 `temporarily_unavailable` lu dans la réponse | code d'avant + M14 |
| B3 | `ClientFollowingTheResourceMetadata_RequestsOfflineAccess_AndGetsARefreshToken` | code d'avant |
| S2 | `GrantRetentionMigration_BackfillsActiveSessions_AndWipesTheTokensOfRevokedOnes` | code d'avant |
| S4 | `Purge_WhenPruningFails_KeepsItsRevocations` | M13 |

#### Suggestions (non bloquantes, nouvelles)

- **S5 — un client qui raccroche est journalisé comme une panne de base.** Une annulation par `RequestAborted` produit
  une `OperationCanceledException` qui enveloppe une `PostgresException` 57014, et la barrière la classe en panne. Effet :
  une erreur « Storage unavailable » et une fausse alerte. Correctif : ignorer le cas où `RequestAborted` est déclenché.
- **S6 — la barrière ne couvre que le chemin exact `/connect/token`** (`/connect/token/` non vérifié). Effet faible :
  les clients suivent le `token_endpoint` de la découverte.
- **S7 — une panne partielle peut révoquer la session.** Si la base tombe après que le jeton de rafraîchissement a été
  consommé, la nouvelle tentative du client est vue comme un rejeu (leeway 0) : `invalid_grant`, et le médecin
  revalide e-CPS. C'est rare. Le commentaire de la barrière promet trop et est à nuancer.
- **S8 — déploiement progressif.** Pendant le recouvrement, une session autorisée par une ancienne instance garde
  `AuthorizedAt = null`. La purge d'une nouvelle instance la révoque alors à 10 min. Deux options : déployer sans
  recouvrement, ou le documenter.

Restent ouverts du passage 1 : S1 et S3 (suggestions), et l'arbitrage humain sur `mail.read`. Ils sont recopiés dans
la PR.

## E2E log

Repos touchés : api-mcp seul. api-mail, client-mobile, client-angular et dtos-mss non touchés : aucune voie à jouer (agents/e2e.md, étape 0). api-mcp n'a pas de voie e2e ; son filet est sa suite d'intégration (règle 1b).

**E2E : skipped — aucune voie touchée**

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/4 — label `awaiting-human-merge` (build + tests : vert de /develop réutilisé, `27ac1a2`, 275/275)

## Timings

*(généré par `tools/timing/report.sh --task task-505 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 21 s | — | — | — | — |
| /develop | ok | 4 min 32 s | 5 (19 s) | 9 (3 min 20 s) | — | api-mcp 5B/9T |
| /review-code | ok | 5 min 23 s | — | — | — | passage 2 APPROVED |
| /e2e | skipped | 0.9 s | — | — | — | aucune voie touchée (api-mcp seul) |
| /review | ok | 52 s | — | — | — | — |
| /tech-writer | ok | 49 s | — | — | — | — |
| **Total cycle** | | **11 min 59 s** | **5 (19 s)** | **9 (3 min 20 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-10 — `/merge task-505 --i-tested` (HAG, testé par l'humain)
- `api-mcp` : squash `b12a193` (PR #4 fermée, label retiré, branches distante et locale supprimées)
- CI `develop` : aucun workflow sur api-mcp
- Staging : aucune branche staging (task hors run /forge)
