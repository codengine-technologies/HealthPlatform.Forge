# todo-task-505 — Serveur MCP messagerie : corriger les défauts de la recherche de bugs

**Repos**: api-mcp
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

- [ ] Build `HealthPlatform.Api.Mcp.sln` : 0 erreur ; tests : 0 échec
- [ ] Tests unitaires par règle : format du RPPS (chiffres ASCII seulement), choix de l'adresse cliente (proxy déclaré / non déclaré), intersection des scopes, remise des résultats de recherche dans l'ordre des hits, critères de révocation et de suppression d'une session, garde `AllowInsecureHttp` par environnement
- [ ] Test d'intégration de bout en bout pour `POST /login/start` : derrière un proxy déclaré, deux `X-Forwarded-For` différents ont chacun leur propre limite, et le 21e envoi depuis la même adresse (RPPS tous différents) rend 429 ; un `X-Forwarded-For` venu d'un appelant non déclaré est ignoré. Vu rouge (règle 1b) *(règle 1)*
- [ ] Test d'intégration de bout en bout pour `POST /login/start` : un RPPS en chiffres non ASCII rend le message de format, le proxy simulé ne reçoit aucun appel, et la limite de ce RPPS n'est pas entamée. Vu rouge *(règle 2)*
- [ ] Test d'intégration de bout en bout pour `POST /connect/authorize` : après la connexion e-CPS, le retour reprend `client_id`, `redirect_uri`, `code_challenge` et `resource`, et un code est délivré au client. Vu rouge *(règle 4)*
- [ ] Test d'intégration de bout en bout pour `POST /connect/token` (rafraîchissement) : le proxy simulé rend un corps illisible en 200 → `temporarily_unavailable` lu dans la réponse, jamais 500 ; la session n'est pas révoquée. Vu rouge *(règle 6)*
- [ ] Test d'intégration : deux appels d'outil concurrents sur une session à rafraîchir, servis par **deux hôtes** sur la même base → le proxy simulé reçoit **un seul** `/auth/refresh`, et les deux appels réussissent. Vu rouge *(règle 7)*
- [ ] Test d'intégration de bout en bout pour `POST /connect/token` : une autorisation demandée sans `offline_access` ne reçoit pas de `refresh_token` ; avec `offline_access`, elle en reçoit un. Vu rouge *(règle 8)*
- [ ] Test d'intégration de bout en bout pour l'outil `search_messages` : api-mail simulé rend des hits de deux dossiers entrelacés (`INBOX:1, Sent:2, INBOX:3`) → l'outil les rend dans cet ordre. Vu rouge *(règle 9)*
- [ ] Test d'intégration de la purge, sur la vraie base du fixture :
  - une connexion validée sans autorisation au bout de 10 minutes est révoquée, ses jetons chiffrés sont effacés, et une autorisation tentée ensuite avec ce cookie de connexion échoue ;
  - une session révoquée depuis plus de 30 jours est supprimée, une session révoquée depuis 29 jours est gardée ;
  - un jeton OpenIddict expiré est élagué.

  Temps simulé (`TimeProvider`), vu rouge *(règle 10)*
- [ ] Test d'intégration : deux hôtes démarrent en même temps sur une base vide → aucun ne plante, et chaque client configuré existe une seule fois. Vu rouge *(règle 11)*
- [ ] Page d'attente : la boucle d'interrogation retente après une erreur réseau ou une réponse non JSON, prouvée par un test qui fait échouer une interrogation puis valide la connexion *(règle 3)*
- [ ] Démarrage refusé avec `Mcp:AllowInsecureHttp` sous `Staging` (test unitaire ou d'intégration de l'assemblage) *(règle 5)*
- [ ] Toute migration de schéma relue (règle 7c) : aucune opération fantôme, `has-pending-model-changes` propre
- [ ] Aucune donnée de santé ni RPPS en clair dans les journaux ajoutés : purge et rafraîchissement journalisent l'identifiant de session, jamais le RPPS en clair ni un jeton
- [ ] Configuration documentée dans le README d'api-mcp : proxies déclarés (adresses ou réseaux) et réglages de la purge, sans secret commité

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
