# todo-task-471.md — Accès à l'API : jeton, flux temps réel, journaux

**Repos**: api-mail, client-mobile
**Reprises**: 2
**Couloir**: forge-2
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13.

> **Action humaine avant déploiement (hors forge).** Une fois cette US livrée, l'API **refuse de démarrer hors
> Development** sans `Keycloak:Audience`. La valeur (`Keycloak__Audience`) et la liste des proxys de confiance
> (règle 7) sont à poser par l'humain dans les manifestes `DevOps/` (dépôt exclu de la forge). Sans elles, le
> déploiement suivant ne démarre pas.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « authentification et isolation », « données, audit,
> IA », « entrées et injections »). L'audience non validée et l'INS dans les journaux ont été relus dans le code par
> l'orchestrateur le 2026-11-13 ; trois audits indépendants ont relevé le jeton dans l'URL.

> **Hors de cette task : les routes de diagnostic.** L'audit les relevait aussi (`api/v1/diagnostics`, servies en
> production sans rôle ni trace). Décision humaine du 2026-12-14 : elles sont supprimées avec leur code par task-530.
> Cette task ne les touche pas et ne les teste pas.

## Ce qui est établi

Lecture du code au 2026-11-13 (`Api/Mail/src`) :

- **Audience facultative.** `Api/Authentication/MssAuthenticationExtensions.cs:118` :
  `ValidateAudience = keycloak.IsConfigured && !string.IsNullOrEmpty(keycloak.Audience)`. Aucun contrôle d'`azp` ni du
  type de jeton. `DevOps/Weda/configmap.yaml` ne pose pas `Keycloak__Audience` : tout jeton signé par le realm
  `weda-realm` est accepté, y compris l'ID token ou le jeton d'accès d'une autre application. Pour un titulaire, il
  ouvre la boîte sans autre contrôle (`MailboxAccessPolicy` : le titulaire est exempté du verdict, task-403).
- **`?token=` sur toutes les routes.** `MssAuthenticationExtensions.cs:138-143` lit le jeton dans la chaîne de requête
  pour toute route, écritures comprises ; le repli n'était prévu que pour les deux flux SSE (`EventSource`).
- **Flux SSE qui échoue ouvert.** `Api/Helpers/SseHelper.cs:50-66` (`AccessWatchAsync`) n'attrape que
  `OperationCanceledException` ; `MailboxStreamAccessWatch.cs:49-63` que `TenantRegistryUnavailableException` ;
  `OperatorAccessProbe.cs:55-62` qu'`UnauthorizedException` ; `PscTokenProvider.cs:144-150` lève
  `UnavailableException` (proxy en 5xx, délai, disjoncteur). La tâche de surveillance meurt, le flux continue
  (`MailEventsController.cs:146`, `NotificationsController.cs:119` : le battement ne finit jamais) et pousse les
  événements après une révocation. Le jeton n'est vérifié qu'à l'ouverture : le flux survit à son expiration.
- **Données de santé dans les journaux.** `SmtpService.cs:103` et `:144` journalisent les adresses des destinataires
  au niveau Information ; `MssanteHeaderService.cs:68` et `:154` aussi (`{Recipients}`). Une adresse patient est
  `{INS}@patient.mssante.fr` (`PatientMessageHelper.cs:7`) : chaque envoi vers Mon Espace Santé écrit l'INS dans Seq.
  Adresses de boîte en clair aussi dans `MailEventsController.cs:109,160`, `NotificationsController.cs:103,132,163`,
  `SseNotificationBroker.cs:69,117-122`, `Hubs/BackgroundSyncNotifier.cs:24`, `BaseRepository.cs:634-705`,
  `MssAccountOnboardingService.cs:68-133`, alors que le reste du code pseudonymise (`MailboxPseudonym`).
  `RequestLoggingMiddleware.cs:102,121` étiquette chaque ligne avec l'en-tête `Client-Email`, lu avant toute
  validation. `appsettings.json:33-35` surcharge `mss.mail.infrastructure` et `mss.mail.api.Controllers` alors que les
  espaces de noms réels sont `mss.mail.Infrastructure.*` et `mss.mail.Api.Controllers.V1`.
- **Secrets de session.** `Services/Psc/PersonNameResolver.cs:100` : clé Redis `psc:person-name:{ProxySessionId}`, la
  valeur du cookie de session du proxy en clair (12 h), alors que `ProxySessionPoolKey` documente que c'est un secret
  et n'en garde qu'une empreinte. `Session/MailClientSessionManager.cs:123` : clé de pool sans la personne ;
  `UserContextEnricherMiddleware.cs:896-910` accepte un `Client-Session-Id` de forme `px-…` ; repli littéral
  `"default"` (`:816`) : deux clients qui y tombent se bloquent en 409 pendant 12 h (`SessionMailboxGuard.cs:55`).
- **Adresse IP.** Aucun `UseForwardedHeaders` : `AuditService.cs:95` enregistre l'IP de l'ingress ;
  `RequestLoggingMiddleware.cs:221-242` croit `X-Forwarded-For` sans liste de proxys ; `RateLimitingSetup.cs:138`
  partitionne les anonymes sur une IP commune ; `SecurityHeadersMiddleware.cs:56` n'émet HSTS que si
  `Request.IsHttps`, jamais vrai derrière un proxy TLS.
- **Restes.** `UserContextEnricherMiddleware.cs:281-286` et `Helpers/RequestHelper.cs:126-131,271` posent
  `userContext.Email` depuis `Client-Email` sans validation (atteint seulement hors routage aujourd'hui) ;
  `Authorize/AuthorizeApiKeyAttribute.cs` est inutilisé, à comparaison non constante ; `appsettings.json:143-160`
  déclare `gmail.com` sans OAuth avec `ValidateServerCertificate: false` ; `Domain/Entities/MailDb/UserContextInfo.cs:172-192`
  (`Reset()`) ne remet pas `MailboxId`, `MailboxRole`, `PersonFirstName`, `PersonLastName` ; une requête authentifiée
  vers une route inexistante déroule la sélection de boîte et peut rendre 403 au lieu de 404.

## Objective

Seul un jeton émis pour l'API l'ouvre ; un flux temps réel se ferme dès que l'accès tombe ou que le jeton expire ; aucune donnée de santé ne finit dans les
journaux.

Règles :

1. **Jeton.** Hors Development, l'API refuse de démarrer sans `Keycloak:Audience`. Elle valide l'audience, le client
   émetteur (`azp`, liste en configuration) et le type de jeton (un ID token est refusé).
2. *(Sans objet : routes de diagnostic, traitées par task-530. Numéro gardé pour ne pas décaler les renvois aux
   règles suivantes.)*
3. **`?token=`** n'est accepté que sur les deux routes de flux SSE.
4. **Flux SSE.** Toute exception de la revérification d'accès vaut refus : événement `ACCESS_UNVERIFIED`, puis
   fermeture. Le flux se ferme à l'échéance (`exp`) du jeton présenté.
5. **Journaux.**
   - Jamais d'adresse de destinataire : le nombre de destinataires, au plus leurs domaines.
   - Les adresses de boîte passent par `MailboxPseudonym`.
   - L'adresse de boîte d'une ligne de requête n'est lue qu'après la sélection de la boîte.
   - Les surcharges de niveau Serilog suivent la casse réelle des espaces de noms.
6. **Secrets de session.** Clé Redis du nom PSC = empreinte de (session, personne) ; clé de pool de sessions et clé de
   liaison de boîte incluant la personne ; un `Client-Session-Id` de forme `px-…` est refusé en 400 ; plus de repli
   `"default"` (un identifiant absent est refusé ou tiré au hasard, au choix du développeur, documenté).
7. **Adresse IP.** Les en-têtes transférés ne sont acceptés que des proxys déclarés en configuration ; une seule source
   d'IP pour l'audit, les journaux et le limiteur ; HSTS émis quand la requête d'origine était en HTTPS.
8. **Restes.** Le repli `Client-Email`, `AuthorizeApiKeyAttribute` et le domaine `gmail.com` sont retirés ; `Reset()`
   remet tout le contexte ; une route inconnue répond 404 sans sélectionner de boîte.

### Hors périmètre (actions humaines)

- Renouveler les secrets versionnés dans `DevOps/Prod/configmap.yaml`, `DevOps/Weda/configmap.yaml` et
  `DevOps/Weda/secrets.yaml`, et les sortir du dépôt (ils restent dans l'historique git).
- Repasser les manifestes de `ASPNETCORE_ENVIRONMENT: Staging` et `Serilog__MinimumLevel__Default: Debug` à leurs
  valeurs de production.
- Servir `/metrics` sur un port de gestion ou le restreindre au réseau du collecteur.
- Renseigner `Keycloak__Audience`, la liste des `azp` admis et celle des proxys de confiance.

## Definition of Done

- [ ] Tests unitaires : paramètres de validation du jeton ; refus de démarrer sans audience hors Development ;
      filtrage de `?token=` par route ; règle de clé Redis et de clé de pool.
- [ ] **Test d'intégration de bout en bout (règle 1b) du jeton** : un jeton signé d'une autre audience, d'un autre
      `azp`, ou de type ID, rend 401 en `ProblemDetails` sur `GET api/v1/Mail/folders` ; le jeton de l'API rend 200.
      Vu rouge.
- [ ] **Test d'intégration de `?token=`** : un jeton passé en `?token=` sur une route d'écriture rend 401 ; sur le flux
      `GET …/events/stream` il est accepté. Vu rouge.
- [ ] **Test d'intégration du flux SSE** : la revérification qui lève une `UnavailableException` ferme le flux avec
      l'événement `ACCESS_UNVERIFIED` ; un jeton qui expire ferme le flux. Vu rouge.
- [ ] **Deux personnes sur la même boîte** (règle 14) : titulaire et délégataire ont chacun un flux ouvert ; la
      délégation est révoquée ; le flux du délégataire se ferme, celui du titulaire reste ouvert.
- [ ] **Test d'intégration des journaux** : journaux capturés pendant un envoi vers une adresse
      `@patient.mssante.fr` : aucune INS, aucune adresse de destinataire, aucune adresse de boîte en clair. Vu rouge.
- [ ] **Test d'intégration des restes** : `Client-Session-Id: px-…` rend 400 ; une route inconnue rend 404.
- [ ] Prévention (règle d'or) : `conventions/csharp.md` — « un gabarit de journal ne porte jamais `{To}`,
      `{Recipients}` ni une adresse en clair ; une boucle de surveillance d'accès échoue fermée ». Le scan des gabarits
      de journaux (task-184) refuse `{To}`, `{Recipients}` et `{Email}` hors pseudonyme.
- [ ] `appsettings.json` : aucun domaine sans OAuth ni certificat non vérifié ; aucune valeur secrète.
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`. Parcours e2e existants rejoués verts par `/e2e`.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) avec `Keycloak:Audience` renseignée.
2. Obtenir un jeton Keycloak d'un **autre** client du realm, et un ID token ; appeler `GET api/v1/Mail/folders` avec
   chacun : 401.
3. Relancer l'API avec `ASPNETCORE_ENVIRONMENT=Staging` et sans `Keycloak:Audience` : elle refuse de démarrer, avec un
   message qui nomme la variable. La renseigner : l'API démarre.
4. Web : ouvrir la boîte (flux SSE actif), arrêter le proxy PSC : le flux se ferme et l'interface le signale.
5. Envoyer un message à un patient (`…@patient.mssante.fr`) ; dans Seq, aucune ligne ne porte l'adresse ni l'INS.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — socle de sécurité de l'API
- **Vague Ségur** : hors Ségur — correctif de sécurité
- **Exigences DSR honorées** : non applicable — exigences PGSSI-S (authentification, journalisation, imputabilité)
- **INS** : jamais dans les journaux ; aucune identité patient manipulée par ailleurs
- **Authentification PS** : PSC (e-CPS), eIDAS substantiel ; jeton d'accès validé complètement (signature, émetteur,
  audience, client, type, échéance)
- **Habilitations** : verdict de l'opérateur revérifié en continu sur les flux (règle 14)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : IP source réelle dans la trace ; refus d'authentification tracés par type (inchangé) ;
  `HealthDataAccess`, 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — l'API et ses journaux
- **AIPD / impact RGPD** : à mettre à jour — retrait de l'INS des journaux d'exploitation (mesure de minimisation)

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-532-pastille-du-dossier-juste-apres-une (task-532 en done-) → develop @be44d483 ;
> `client-mobile` fix/hpf-task-532-pastille-du-dossier-juste-apres-une (task-532 en done-) → develop @4bd51b5c ;
> `client-angular` fix/hpf-task-532-pastille-du-dossier-juste-apres-une (task-532 en done-) → feature/nova-mss-weda-integration @87c3993c.

- `api-mail` (pushed) : feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux
- `client-mobile` (pushed) : feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux (ajouté le 2026-12-15, décision humaine A de `questions/task-471.md`)

> **client-angular vérifié, non ajouté** (2026-12-15) : `notification-stream.service.ts` et `mail-events-stream.service.ts` rouvrent le flux à chaque changement du signal `MSS_ACCESS_TOKEN`, et `TokenRefreshSchedulerService` rafraîchit le jeton avant son échéance : le flux est rouvert avec le jeton frais avant que le serveur le ferme.


## Develop log

### api-mail — branche `feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux`

Serena : non utilisé (0 recherche), repli git grep : la localisation s'est faite par `git grep` sur les gabarits de
journaux et les appelants, sans recours au serveur de langage.

**Règle 1 — jeton** (`MssAuthenticationExtensions`) : hors Development, refus de démarrer sans `Keycloak:Audience`
(`EnsureAudienceConfigured`) ; audience validée dès qu'elle est configurée ; échéance exigée ; après validation,
`CheckIssuedForTheApi` refuse un jeton dont le `typ` n'est pas `Bearer` (ID token, refresh) et un `azp` absent de
`Keycloak:AllowedClients` (liste vide : client non contrôlé). Tout refus d'authentification rend un 401
`application/problem+json` (`OnChallenge`, règle 12), sans la raison dans le corps.

**Règle 3 — `?token=`** : lu par `ReadQueryToken` sur les seules actions marquées `[QueryTokenAllowed]`
(`MailEventsController.Stream`, `NotificationsController.Stream`). Garde : `QueryTokenOnlyOnStreamsTests`.

**Règle 4 — SSE** : `SseHelper.RecheckFailClosedAsync` rend `MAILBOX_ACCESS_UNVERIFIED` sur toute exception de la
revérification (avant : exception avalée, surveillance arrêtée, flux ouvert sans contrôle). `TokenExpiryWatchAsync`
ferme le flux à l'échéance (`exp`) du jeton. La boucle de lecture fusionnée est partagée par les deux contrôleurs.

**Règle 5 — journaux** : `SmtpService` et `MssanteHeaderService` journalisent nombre et domaines des destinataires
(`RecipientDomains.Of`), jamais une adresse. Balayage de 28 fichiers : tout gabarit `{…Email}` / `{To}` /
`{Recipients}` devient `{Mailbox}` = `MailboxPseudonym.Of(…)` (exceptions de `BaseRepository` comprises).
`RequestLoggingMiddleware` ne lit plus l'en-tête `Client-Email` ; la boîte est poussée pseudonymisée après la
sélection. Seuils Serilog : `mss.mail.infrastructure` → `mss.mail.Infrastructure` (cosmétique : Serilog 4.4
compare sans casse, vérifié par `SerilogOverrides_IgnoreTheCasing_OfTheSourceContext` ; une clé qui ne diffère
que par la casse est un doublon de configuration qui fait échouer le démarrage).

**Règle 6 — secrets de session** : clé Redis du nom PSC = empreinte (session, personne)
(`ProxySessionPoolKey.PersonNameCacheKey`), jamais le cookie ; clé de pool `px-` dérivée de (session, personne) ;
sans cookie, `ClientSessionKey.ForPerson(identifiant, personne)` ; `Client-Session-Id` de forme `px-…` → 400
`CLIENT_SESSION_ID_RESERVED`. Plus de repli `"default"`. **Choix documenté** : sans aucun identifiant (ni cookie,
ni en-tête, ni `sid`, ni `jti`), la session est celle de la personne (`ClientSessionKey.PersonOnly`). Un tirage au
hasard aurait ouvert un pool par appel, ce que task-282 avait retiré.

**Règle 7 — IP** : `ForwardedHeadersSetup` (section `ForwardedHeaders:KnownProxies` / `KnownNetworks`),
`UseForwardedHeaders` en tête du pipeline ; une seule source d'IP (`Connection.RemoteIpAddress`) pour l'audit, les
journaux et le limiteur. HSTS émis derrière le proxy TLS déclaré. **Défaut trouvé par mutation (M9)** : deux
listes vides, ASP.NET Core croit tout appelant. Sans proxy déclaré, aucun en-tête transféré n'est donc appliqué.

**Règle 8 — restes** : repli `Client-Email` retiré du middleware, `AuthorizeApiKeyAttribute` et `RequestHelper`
supprimés (plus d'appelant), domaine `gmail.com` retiré des appsettings, `UserContextInfo.Reset()` remet aussi boîte,
rôle et nom de la personne, et une requête sans endpoint (route inconnue) passe sans sélection de boîte (404).

**Prévention** : `conventions/csharp.md` — `gabarit-de-journal-sans-adresse` et
`surveillance-d-acces-echoue-fermee`. Scan `SensitiveLogTemplateScanTests.NoProductionSourceLogsAMailAddressInClear`
(+ gardes de détection et d'acceptation). Garde des appsettings livrés (`ShippedAppSettingsSafetyTests` : OAuth et
certificat vérifié pour chaque domaine, aucune valeur de secret, pas de gmail, seuils de journal sur des espaces de
noms réels). Garde `UserContextResetTests` (toute propriété ajoutée et oubliée dans `Reset()` le fait échouer).

**Commits** : `2a643b33` (feature), `ba7e2557` (passe qualité). Suite complète verte après la passe : 8 633 tests, 0 échec (intégration 1 541 / 18 ignorés). Vert marqué (`green.py`, `ba7e2557`).

**Tests ajoutés** — unitaires : `TokenIssuedForTheApiTests`, `QueryTokenOnlyOnStreamsTests`,
`ForwardedHeadersSetupTests`, `ShippedAppSettingsSafetyTests`, `RecipientDomainsTests`,
`SessionKeysCarryThePersonTests`, `UserContextResetTests`, `ClientSessionIdResolutionTests` (deux personnes, pas de
« default »). Intégration (règle 1b) : `TokenIssuedForTheApiIntegrationTests` (hôte réel, configuration
d'authentification de `Program`, jetons signés ; seule la découverte OIDC est simulée),
`ForwardedHeadersIntegrationTests`, `MailboxAccessLockIntegrationTests` (+5 : fermeture fail-closed, échéance du
jeton, deux personnes, `px-` → 400, route inconnue → 404 sans sonde), `SendPathsEndToEndTests.ASendToAPatient_…`
(vrai envoi SMTP vers GreenMail, capture de toutes les lignes de journal).

**Preuves rouges (mutation de la couche testée, restauration par copie, recompilation)** :

| # | Mutation | Test vu rouge |
|---|---|---|
| M1 | audience non validée | `ATokenNotIssuedForTheApi_Is401ProblemDetails(another audience)` |
| M2 | `typ` / `azp` non contrôlés | `…(another client)`, `…(an ID token)` |
| M3 | `?token=` lu sur toute route | `TheQueryToken_IsIgnored_OnAWriteRoute_401` |
| M4 | exception de revérification relancée, surveillance arrêtée (comportement d'avant) | `AStreamWhoseRecheckFails_IsClosedFailClosed_WithAccessUnverified` (×2 routes) |
| M5 | pas de fermeture à l'échéance | `AStream_IsClosedWhenItsTokenExpires` (×2 routes) |
| M6 | ancien gabarit SMTP `{To}` | `ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs` |
| M7 | `px-` accepté | `AClientSessionIdShapedLikeAProxyPoolKey_Is400ProblemDetails` |
| M8 | sélection de boîte avant le routage | `AnUnknownRoute_Is404_WithoutSelectingAMailbox` |
| M9b | sans proxy déclaré, en-têtes appliqués (avant correctif) | `WithoutADeclaredProxy_NoCallerCanForgeItsAddress` |
| M9c | proxys déclarés ignorés | `FromTheDeclaredProxy_…_AndHstsIsEmitted` |

Un premier M3 (`if (false)`) n'a pas compilé (CS0162 en erreur) : le binaire de M2 avait été rejoué. Il est écarté
et refait (M3 bis). `ADelegationRevoked_ClosesTheDelegatesStream_AndLeavesTheHoldersOpen` couvre un comportement
déjà livré par task-403 : c'est un test de non-régression de la règle 14, sans mutation propre à cette task.

**Tests existants adaptés** : `ClientSessionIdResolutionTests`, `PscSessionResolutionTests`,
`SensitiveUrlLoggingTests`, `ServerConnectionStringDirectRouteTests`, `UserContextEnricherMiddlewareTests` (un
endpoint posé, comme le routage le ferait : helper `RoutedEndpoint.Route()`), `AuthenticationModeEndpointIntegrationTests`
et `ApiContentRoot` (audience hors Development), `BaseRepositoryProvisioningCoverageIntegrationTests` (messages
pseudonymisés), `ProxySessionPoolKeyIntegrationTests` (identifiant attaché à la personne).

**Taille** : plus de 30 fichiers, à cause du balayage des gabarits de journaux (28 fichiers, une ligne chacun en
moyenne). Le balayage ne se découpe pas sans laisser des adresses en clair, que le scan refuserait.

**Actions humaines au déploiement (DevOps, hors forge)** : `Keycloak__Audience` (obligatoire hors Development,
sinon l'API refuse de démarrer), `Keycloak__AllowedClients__0..n` (clients admis), `ForwardedHeaders__KnownProxies__0..n`
ou `ForwardedHeaders__KnownNetworks__0..n` (ingress), sans quoi l'IP d'audit reste celle de l'ingress et HSTS n'est
pas émis.

**`contract_impact.py check`** (sortie 1) :

```
api-mcp        : IMPACT — « Client-Email » retiré de src/Api/Helpers/RequestHelper.cs ; « Client-Email » et
                 « Client-Session-Id » retirés de tests/mss.mail.api.tests/Helpers/RequestHelperTests.cs
client-mobile  : avertissement — 14 champs lus absents d'origin/develop (lecture tolérante) ; aucun impact
client-angular : avertissement — 13 champs lus absents d'origin/develop (lecture tolérante) ; aucun impact
```

L'outil compte un en-tête comme retiré dès qu'il disparaît **d'un fichier**. Ici, les deux fichiers sont supprimés
(code mort, plus d'appelant), et api-mail lit toujours les deux en-têtes. Réponse raison par raison :
- `Client-Email` : toujours lu par la sélection de boîte (`UserContextEnricherMiddleware`, `ReadRequestedMailbox`)
  et par `AssistantController` (`[FromHeader]`). Seul le repli qui posait l'adresse **sans sélection** (requête
  anonyme) est retiré. api-mcp l'envoie sur des requêtes authentifiées, donc sélectionnées.
- `Client-Session-Id` : toujours lu (`ClientHeaders.ClientSessionId`). api-mcp y envoie l'identifiant de grant
  (`Guid`), jamais une valeur `px-…`. La valeur est désormais attachée à la personne, côté serveur, sans effet visible
  pour api-mcp.
- Refus de jeton : api-mcp décide sur le seul code 401 (`ApiMailClient`, `ToolErrors`) et ne lit pas le corps. Le
  401 devenu `problem+json` ne change rien pour lui.

Aucun code d'api-mcp à adapter : pas de branche paresseuse (elle serait vide). Les clients (`client-mobile`, weda2,
Blazor) n'utilisent `?token=` que sur les deux flux SSE (vérifié par `git grep "token="`), et aucun n'envoie de
`Client-Session-Id` en `px-`. **Action humaine au déploiement** : `Keycloak__AllowedClients` liste le client
Keycloak de chaque consommateur (mobile, weda2, Blazor, api-mcp), et leurs jetons portent l'audience d'api-mail.
Faute de quoi ils reçoivent 401.

**Passe qualité §Q (`/simplify`, 4 relecteurs : réutilisation, simplification, efficacité, altitude)** — appliqué :
- `WriteBadRequestProblemAsync` supprimé : le 400 `px-` passe par `WriteMailboxProblemAsync` (titre en paramètre).
- Le 401 d'authentification passe par `IProblemDetailsService` (même `traceId`, `instance` masquée et comptage que
  toute erreur), avec repli sur le même format dans un hôte sans `AddMssProblemDetails`.
- `LogRefusal` partagé par `OnTokenValidated` et `OnAuthenticationFailed`.
- `SseHelper.TokenExpiryWatchAsync(HttpContext, …)` : une ligne par contrôleur au lieu de cinq.
- `ClientSessionKey` réutilise `ProxySessionPoolKey.Digest` ; constantes de `ProxySessionPoolKey` regroupées.
- `RecipientDomains` réutilise `OnBehalfSenderPolicy.DomainOf`.
- `using` mort et commentaires qui citaient `RequestHelper` retirés du middleware d'identité.
- Altitude : le filtre de log des consommateurs MassTransit (`UserContextLogEnricherFilter`) poussait l'adresse en
  clair sous `UserEmail`, et `SetUserEmail` posait `user.email` en clair sur les spans IMAP exportés en OTLP. Les
  deux portent désormais le pseudonyme (`Mailbox`, `user.mailbox`). Test adapté.
- Test « deux personnes » : attente fixe de 600 ms remplacée par l'attente du nombre d'abonnés.

Écarté (noté) : refonte commune des deux flux SSE (`RunStreamAsync`, hors périmètre raisonnable) ; contrôle par le
scan que `{Mailbox}` reçoit bien `MailboxPseudonym.Of(…)` (à faire dans une task dédiée au scan) ; retrait du refus
`px-` (exigé par la DoD) ; enveloppe de fermeture unifiée avec `AccessSuspended` ; calculs de pseudonyme mis en
cache (≈ 1 µs par appel) ; double calcul des domaines dans `SmtpService` (négligeable devant l'envoi SMTP) ;
fusion des captures de journaux de test (hors diff).

### Reprise 1 après /review (2026-12-15, décision humaine A)

Portée : l'arbitrage du passage 1 (option A, `questions/task-471.md`) et les deux défauts réels listés.
`client-mobile` ajouté aux `**Repos**` ; `client-angular` vérifié, non ajouté (`## Branches`).

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| Temps réel mobile coupé à la première échéance du jeton (arbitrage A) | `SessionRefreshService` (client-mobile) : refresh mutualisé sorti de l'intercepteur, dernier jeton rafraîchi publié ; les deux flux se rouvrent à chaque refresh, et sur une erreur qui appelle un jeton frais (jeton expiré, ou reconnexion abandonnée après un flux servi) | `notification-stream.service.spec.ts`, `mail-events-stream.service.spec.ts` (describe « task-471 — le flux suit le jeton de la session », 7 tests chacun), `session-refresh.service.spec.ts` | 10 rouges sur les deux services de `origin/develop` (les 2 gardes anti-boucle restent vertes, attendu) |
| `Task.Delay` > ~49,7 jours lève : la surveillance d'échéance mourait en silence (jetons lointains) | `SseHelper.TokenExpiryWatchAsync` attend par tranches de 24 jours (`MaxExpiryWaitSlice`), échéance relue à chaque tour | `SseHelperTokenExpiryTests` (1, 60, 3650 jours) ; intégration `MailboxAccessLockIntegrationTests.AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires` (deux flux, horloge de l'hôte simulée, 120 jours) | unitaire : 60 et 3650 jours rouges (ArgumentOutOfRangeException) ; **M10** (attente d'un seul tenant réinjectée) : intégration rouge 2/2, deux tirs |
| Claim `sid` / `jti` vide → `ClientSessionKey.ForPerson` lève → 500 | `UserContextEnricherMiddleware.NonBlankClaim` : une claim vide ou blanche est sautée | `ClientSessionIdResolutionTests.ABlankTokenClaim_IsSkipped_NotAnErrorAsync` (3 cas) ; intégration `MailboxAccessLockIntegrationTests.ATokenWithAnEmptySid_IsServed_NotA500` (titulaire hors ligne, liste servie) | unitaire 3/3 et intégration rouges sur le code d'avant (500 au lieu de 200) |

- Piège de test trouvé en route : un seul `FakeTimeProvider.Advance` de 60 jours laissait le test d'intégration vert
  sur le défaut (la surveillance lisait l'horloge déjà avancée) puis instable sur le correctif (tranche réarmée hors
  d'atteinte). Le test n'avance qu'une fois l'attente armée (`ArmedTimersClock`) et pas à pas jusqu'à la fermeture.
  Consigne : `conventions/csharp.md` § `attente-plafonnee-de-task-delay`.
- Prévention : `conventions/angular.md` § `flux-sse-suit-le-jeton`.
- Scénario e2e : aucun ajouté. La décision humaine demande des tests unitaires vus rouges ; un parcours à l'échéance
  du jeton exigerait des jetons e2e de courte durée, absents du banc.
- Passe qualité §Q : client-mobile, lignes vides laissées par le retrait des méthodes de l'intercepteur, note task-171
  reportée sur `isAccessTokenExpired`, `prettier` sur les seuls fichiers créés ; re-validé (build, 2 392 specs). api-mail :
  diff de quelques lignes, rien à simplifier.
- Self-check du correctif : appelants de `refreshSessionShared` / `isAccessTokenExpired` (intercepteur seul) ; le
  refresh mutualisé devient un singleton racine (il était porté par l'intercepteur, lui aussi unique) ; specs qui
  fournissent un faux `AuthSessionService` sans `session$` : non touchés, les flux suivent le jeton par
  `SessionRefreshService` (suite complète verte).

### Reprise 2 après /review (validation finale passage 3, 2026-12-16)

| Constat | Correctif | Test | Preuve rouge |
|---|---|---|---|
| B1 — `{CacheKey}` journalisé en clair (`MailController` : Summary et GetEmail, cache hit) | `MailboxPseudonym.OfKey(cacheKey)` | Garde `NoLogStatementWritesASessionOrLockKeyInClear` élargi à tout `{…Key}` (sauf `{PatientKey}`), avec un `OfKey` exigé par emplacement de clé. Auto-test : cas `{CacheKey}`, cas de deux clés dont une seule enveloppée, cas `{PatientKey}` | Garde rouge avant le correctif : `MailController.cs:716` et `:759 — {CacheKey}` |
| B2 — messages de `TimeoutException` portant la clé de session ou de verrou (`MailClientSessionManager` : verrous IMAP de session, SMTP, dossier, boîte) | `OfKey` dans les 4 messages ; `LockWaitTimeoutOverride` (`internal`, tests seulement) remplace le délai d'attente | `LockTimeoutMessageTests` (4 tests : un délai réellement dépassé par verrou, message sans `@` ni adresse) ; nouveau garde `NoExceptionMessageCarriesASessionOrLockKeyInClear` | 4/4 rouges avant le correctif (message `…session dr.martin@…_s1`) ; garde rouge sur les lignes 198, 259, 527 et 631 |

- Règle 1b : B1 est prouvé par le garde de balayage vu rouge, comme M12. La revue l'accepte à défaut d'un test
  d'intégration de lecture en cache. B2 n'est atteignable par aucun endpoint de façon déterministe, puisque le délai
  est de 120 s : le test unitaire passe par un vrai délai dépassé.
- Relu comme un correctif :
  - `OfKey` ne touche que les messages et les arguments de journal. Les clés réelles sont inchangées
    (`GetOrAdd(lockKey)`, `table.Reference(lockKey)`).
  - `ImapServiceArchiveAuditTests` construit son propre message simulé : il n'est pas touché.
  - `LockWaitTimeoutOverride` est nul en production, donc les délais sont inchangés. Le seuil du balayage
    (`heldFor > ImapLockWaitTimeout`) ne lit pas la surcharge.
- Suites unitaires : application 4637 (1 ignoré), api 1515, infrastructure 752, domain 389. La suite d'intégration
  sera rejouée par `/sonar` (passe de couverture) avant la validation finale.
- Prévention : la consigne `gabarit-de-journal-sans-adresse` passe à 3 occurrences, et le garde couvre tout `{…Key}`
  et les messages d'exception.
- Commit api-mail d789638a, poussé.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relu sur `api-mail` ba7e2557 (`git diff origin/develop...HEAD`). Relecteur : agent `reviewer` (Opus 5.5).
Serena : utilisé (3 recherches find_referencing_symbols : ProxySessionPoolKey.Derive, ProxySessionPoolKey.Prefix,
UserContextInfo.ClientSessionId), complété par git grep.

**Consommateurs du contrat** (`contract_impact.py check` = 1) :
- api-mcp : IMPACT signalé sur `Client-Email` et `Client-Session-Id`, faux positif : seuls les fichiers supprimés
  (`RequestHelper`, `AuthorizeApiKeyAttribute`) les citaient, les en-têtes restent lus ailleurs ; api-mcp envoie un
  GUID de session et ne réagit qu'au statut 401. Aucune adaptation requise (analyse au `## Develop log`).
- client-mobile : aucun impact (avertissement, 14 champs).
- client-angular : aucun impact (avertissement, 13 champs).

**Règle 1b** (comportement → test d'intégration → preuve rouge) : audience, `typ`, `azp`, `?token=` limité aux
flux, refus `px-`, 404 sans sonde, fermeture fail-closed, fermeture à l'échéance du jeton, clé de session par
personne, en-têtes transférés et journaux sans adresse : chacun prouvé par un test d'intégration et une mutation
(M1–M9c du `## Develop log`). Sans mutation dédiée : révocation d'un délégataire (non-régression task-403),
clé par personne (assertion adaptée). Absent : lecture de l'IP source dans la trace d'audit (suggestion 5).

**DoD, scénario e2e** : la task ne crée ni ne modifie de parcours médecin ; aucune entrée de catalogue attendue.

#### À corriger par la reprise

Aucun bloquant corrigeable. Défauts réels à corriger dans la même passe que la décision ci-dessous :
1. `TokenExpiryWatchAsync` : `Task.Delay` au-delà de ~49,7 jours lève `ArgumentOutOfRangeException` (jetons e2e
   à échéance lointaine) ; borner le délai.
2. `sid` / `jti` vide → `ClientSessionKey.ForPerson` lève → 500 ; tester `IsNullOrWhiteSpace`.

Suggestions (non bloquantes) : jeton déjà expiré dans la tolérance d'horloge de 2 min → ouverture puis fermeture
immédiate (boucle de reconnexion) ; hôte d'intégration du jeton minimal (chemin du flux, branche
`IProblemDetailsService` non testée) ; pipeline des en-têtes transférés recopié dans le test ; pas de test
d'intégration « deux personnes, même Client-Session-Id ».

#### Arbitrage humain

- **Temps réel de `client-mobile` coupé à la première échéance du jeton.** Les services
  `mail-events-stream.service.ts` et `notification-stream.service.ts` construisent l'URL `?token=` une seule fois
  et ne la recalculent qu'au changement de boîte ou de dossier. Le serveur ferme désormais le flux à `exp` ;
  EventSource se reconnecte avec le jeton expiré, reçoit 401 et s'arrête. Le correctif est côté client-mobile,
  absent des `**Repos**` : ajouter `client-mobile` à task-471, ou ouvrir une task liée mergée avec celle-ci
  (règle 11). Côté Angular, le flux d'événements se rouvre au changement de jeton ; le flux de notifications est à
  vérifier dans la même décision. Question : `questions/task-471.md`.

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

Approved at : `api-mail` fd0b35eb, `client-mobile` bd182ae. Relecteur : agent `reviewer` (Opus 5.5).
Serena : utilisé (5 recherches find_referencing_symbols : les deux surcharges de `SseHelper.TokenExpiryWatchAsync`,
`SseHelper.MaxExpiryWaitSlice`, `ClientSessionKey.ForPerson`), complété par git grep côté mobile et Angular.

**Consommateurs du contrat** (`contract_impact.py check` = 1, inchangé depuis le passage 1) : api-mcp IMPACT, faux
positif expliqué au passage 1 (en-têtes cités par les seuls fichiers supprimés) ; client-mobile aucun impact
(avertissement, 14 champs) ; client-angular aucun impact (avertissement, 13 champs).

**Diff de la reprise relu d'abord** : rien de cassé hors diff (appelants de `TokenExpiryWatchAsync`, de
`ClientSessionKey.ForPerson`, intercepteur mobile au comportement inchangé, refresh mutualisé devenu singleton racine,
pas de boucle de refresh nominale). Constats du passage 1 : (a) temps réel mobile, (b) `Task.Delay` au-delà de
~49,7 jours, (c) `sid`/`jti` vide : corrigés, aucun revenu. client-angular vérifié non touché.

**Règle 1b (reprise)** :
| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Flux à échéance lointaine (> 49,7 j) fermé à l'échéance, deux routes | `MailboxAccessLockIntegrationTests.AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires` | M10, rouge 2/2, deux tirs |
| `sid` vide → 200, données servies | `MailboxAccessLockIntegrationTests.ATokenWithAnEmptySid_IsServed_NotA500` | rouge sur le code d'avant (500) |
| Mobile : flux rouverts avec le jeton frais | tests unitaires (décision humaine A) | 10 rouges sur `origin/develop` |

**DoD, scénario e2e** : aucun parcours ajouté au catalogue ; la DoD n'en exige pas.

Suggestions (non bloquantes) :
1. `UserContextEnricherMiddleware.cs:861` : le résumé de `NonBlankClaim` est inséré sous la documentation de
   `ReadClientSessionIdHeader` (task-282), qui perd la sienne. Déplacer `NonBlankClaim`.
2. `session-refresh.service.ts:119` : la branche « jeton expiré » relance sans exiger un flux servi ; horloge du
   téléphone très en avance et api-mail injoignable → relances aussi rapides que le réseau. Exiger `wasOpen`, ou
   espacer deux relances d'un même flux.
3. Reconduite : jeton dans la tolérance d'horloge de 2 min, ouvert puis fermé aussitôt (borné côté mobile).

### Passage 3 (validation finale, diff postérieur à l'approbation fd0b35eb → 05d9226c) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (2 recherches : `OfKey` 53 références, `Of` 154 références), complété par git grep.
Marqueurs verts réutilisés : api-mail 05d9226c (/sonar), client-mobile bd182ae5 (/develop). E2E : vert (socle, 2 voies).
contract_impact : api-mcp IMPACT (même faux positif qu'au passage 2 : `Client-Email`, `Client-Session-Id` dans
RequestHelper) ; client-mobile aucun impact ; client-angular aucun impact.

Le diff du /sonar est sain. `OfKey` n'apparaît qu'en argument de journal, et les clés réelles restent en clair. La
preuve M11 tient. Il reste deux fuites de la même famille.

#### À corriger par la reprise
- **B1** — `MailController.cs:716` et `:759` journalisent `{CacheKey}` en Debug. Cette clé de cache Redis
  (`RedisKeys.Mail.Summary` / `Email`) porte l'adresse de la boîte en clair, et le garde
  `NoLogStatementWritesASessionOrLockKeyInClear` ne voit pas `{CacheKey}`.
  Correction attendue :
  - envelopper les deux lignes avec `MailboxPseudonym.OfKey` ;
  - élargir le garde à tout emplacement `{…Key}`, avec une liste d'exceptions pour les clés hachées (`{PatientKey}`) ;
  - voir le garde rouge, puis mettre à jour la consigne.
- **B2** — `MailClientSessionManager.cs:198`, `:259`, `:527` et `:631` : les messages de `TimeoutException`
  portent la clé de session ou de verrou, donc l'adresse, en clair. Ces exceptions sont journalisées au niveau Error
  par `ImapLockScope` et `GlobalExceptionHandler`.
  Correction attendue : `OfKey` dans les quatre messages, et un test unitaire de timeout dont le message ne contient
  pas `@`, vu rouge.

#### Suggestions (non bloquantes)
- Garde : un appel de journal avec deux clés dont une seule enveloppée passe ; les `[LoggerMessage]` et les
  `Log(LogLevel…)` ne sont pas balayés.
- Performance : `OfKey` est évalué même quand Trace ou Debug est désactivé. Sur les lignes chaudes de
  `MailClientSessionManager` et `ImapLockScope`, mettre un `IsEnabled`.

#### Arbitrage humain
Aucun.

### Passage 4 (revue anticipée, après la reprise 2) — APPROVED

**Approved at** : api-mail d789638a, client-mobile bd182ae. Relecteur : `reviewer`. Serena : utilisé (5 recherches
find_referencing_symbols : LockImapClientAsync, AcquireSmtpSlotAsync, LockImapFolderAsync, AcquireMailboxLockAsync,
LockWaitTimeoutOverride), complété par git grep.

contract_impact : api-mcp IMPACT (même faux positif qu'aux passages 2 et 3, `Client-Email` et `Client-Session-Id` dans
RequestHelper) ; client-mobile aucun impact ; client-angular aucun impact.

La reprise ne casse rien hors diff :
- `LockWaitTimeoutOverride` n'est renseignée que par les tests (5 références), et les délais de production sont
  inchangés ;
- aucun test n'affirmait l'ancien texte des messages ;
- les clés réelles (verrous, Redis) restent en clair.

B1 et B2 sont corrigés et ne sont pas revenus.

| Comportement | Test | Preuve rouge |
|---|---|---|
| B1 — clé de cache non journalisée en clair | garde `NoLogStatementWritesASessionOrLockKeyInClear` (tout `{…Key}`) | garde rouge `MailController.cs:716/759` |
| B2 — délai de verrou dépassé sans adresse | `LockTimeoutMessageTests` (4) + garde `NoExceptionMessageCarriesASessionOrLockKeyInClear` | 4/4 rouges, garde rouge (198, 259, 527, 631) |

#### Suggestions (non bloquantes)
- Garde des messages d'exception : `{sessionId}` en minuscule, `{key}`, `$@"…"` et la concaténation ne sont pas
  vus. Aucun cas en production aujourd'hui.
- `[LoggerMessage]` et `Log(LogLevel…)` ne sont pas balayés (reconduit).
- `OfKey` est évalué sur les lignes Trace et Debug chaudes, sans `IsEnabled` (reconduit).
- Défaut antérieur à la task : le message de délai du verrou de dossier (`:527`) porte le nom du dossier en clair.
  Ce nom circule déjà dans les gabarits `{Folder}`. Sujet de produit à traiter hors de cette task.

### Passage 5 (validation finale, après la reprise 2) — APPROVED

Le diff postérieur à l'approbation (d789638a, bd182ae) se réduit à la fusion d'`origin/develop` : api-mail 5193e03e,
client-mobile a4d559b. Relecteur : `reviewer`. Serena : indisponible (non chargé, périmètre de fusion réduit), repli git
grep.

Aucun conflit de sens avec develop (task-530, task-532, task-534) :
- le seul nouveau journal ne porte ni clé ni adresse ;
- les gardes de balayage sont intacts ;
- `DiagnosticsRoutesRemovedIntegrationTests` reste compatible avec le contrôle d'audience ;
- aucun nouvel `EventSource` ni intercepteur côté mobile.

Le diff final de la task compte 88 fichiers api-mail et 8 fichiers mobile, tous dans le périmètre, sans débris.

- Build et tests : le vert de /sonar est réutilisé (api-mail 5193e03e, client-mobile a4d559b4).
- E2E : vert (socle, 2 voies, sur 5193e03e et a4d559b4).
- contract_impact : api-mcp IMPACT, faux positif déjà analysé au Develop log. `Client-Email` est toujours lu par la
  sélection de boîte : seul son repli hors routage est retiré. `Client-Session-Id` est toujours lu. Rien à adapter.
  client-mobile et client-angular : aucun impact.
- DoD : chaque critère est couvert par le Develop log (règle 1b, tables des passages 2 et 4). Les critères
  d'observation (étapes 2 à 5) relèvent du Manual Test Plan.

Bloquants : aucun. Arbitrage humain : aucun.

## Sonar log

**Sonar : Quality Gate OK** — 3 analyses complètes (couverture OpenCover, Release), 1 itération de correction, puis une analyse après la reprise 2.

| KPI | Baseline | Final |
|---|---|---|
| Quality Gate | OK | **OK** |
| Couverture globale | 98,5 % | 97,5 % |
| Couverture du nouveau code | 100 % | 97,7 % |
| Nouvelles issues (bugs / vulnérabilités / code smells) | 0 / 0 / 0 | 0 / 0 / 0 |
| Hotspots du nouveau code à revoir | 0 | 0 |
| Bugs / vulnérabilités / code smells (projet) | 11 / 4 / 9 | 11 / 4 / 9 |
| Notes fiabilité / sécurité / maintenabilité | C / D / A | C / D / A |
| Duplication | 0,3 % | 0,3 % |
| ncloc | 74 706 | 74 425 |

- **Analyse 1** (fd0b35eb) : QG ERROR, `new_violations` = 2 (S2699 : deux tests sans assertion dans
  `TokenIssuedForTheApiTests`), et une suite d'intégration rouge : la passe de couverture a joué
  `SendPathsEndToEndTests.ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs` après d'autres tests, et le test a vu
  une **vraie fuite**. La ligne « réutilise la connexion SMTP de la session {Session} » écrivait la clé de pool
  `{boîte}_{session}`, donc l'adresse, en clair. Le test ne la voyait pas en exécution isolée, faute de connexion à
  réutiliser.
- **Correctif 63c7dd95** : `MailboxPseudonym.OfKey(clé)` pseudonymise chaque adresse d'une clé composée (session,
  verrou). Il est appliqué à 49 appels de journal dans 12 fichiers. Le test d'envoi devient déterministe : il fait un
  envoi de chauffe avant de vider la capture.
  - **M11** : `OfKey` rend la clé telle quelle → le test d'envoi est rouge ; restauré → vert.
  - **Prévention** : un nouveau garde, `SensitiveLogTemplateScanTests.NoLogStatementWritesASessionOrLockKeyInClear`.
    **M12** : retirer `OfKey` de la ligne SMTP → le garde est rouge (`SmtpConnectionFactory.cs:153 — {Session}`) ;
    restauré → vert. La consigne `gabarit-de-journal-sans-adresse` de `conventions/csharp.md` passe à 2 occurrences.
- **Correctif 05d9226c** : S2699, avec `Assert.Null(Record.Exception(…))`.
- Suggestion 1 de la revue appliquée : le résumé de `NonBlankClaim` est remis au-dessus de sa méthode.
- **Analyse 2** (05d9226c) : 0 issue et 0 hotspot sur le nouveau code, QG OK. Suites : domain 389, application 4633
  (1 ignoré), infrastructure 752, api 1513, intégration 1544 (18 ignorés).
- Phase 2 (dette existante) non jouée. La dette du projet n'a pas bougé (11 / 4 / 9).
- La couverture globale passe de 98,5 % à 97,4 %. La baseline datait d'une analyse antérieure à cette task. Le nouveau
  code reste au-dessus du seuil du QG.
- Vert marqué : api-mail 05d9226c (sonar).
- **Analyse 3** (après la reprise 2 et la fusion d'`origin/develop`, api-mail 5193e03e) : 0 issue et 0 hotspot sur le
  nouveau code, QG OK. Suites : domain 389, application 4644 (1 ignoré), infrastructure 757, api 1485 (task-530 fusionnée
  a retiré les tests de diagnostic), intégration 1545 (18 ignorés). ncloc baisse à 74 425 : la suppression des routes de
  diagnostic par task-530 est arrivée par la fusion.
- client-mobile après la fusion d'`origin/develop` (a4d559b) : build OK, 2400 tests SUCCESS.
- Vert marqué : api-mail 5193e03e (sonar), client-mobile a4d559b4 (sonar).

## Lint log
- skipped — no angular change

## Lint mobile log
- Baseline `ng lint` : **0 erreur, 0 avertissement** (« All files pass linting ») sur bd182ae — aucune itération, aucun commit. Vert de /develop (bd182ae) conservé.
- Après la reprise 2 et la fusion d'`origin/develop` (a4d559b) : `ng lint` rend 0 erreur, aucune itération, aucun commit.

## E2E log

Passage 2, après la reprise 2 et la fusion d'`origin/develop`. Le passage 1, sur 05d9226c / bd182ae5, était vert
aussi.

| Voie | Joué / réutilisé | Mode | Périmètre | HEAD couverts | Durée | Code |
|---|---|---|---|---|---|---|
| mobile | joué | both (montage commun) | socle | api-mail 5193e03e, client-mobile a4d559b4 | 150 s (build 17 s, apphost 31 s, seed 41 s, suite 44 s) | 0 |
| angular | joué | both (montage commun) | socle | api-mail 5193e03e, client-angular 87c3993c (branche d'intégration), client-mobile/e2e a4d559b4 | 148 s (backend 90 s, suite 57 s) | 0 |

Porte `gate` : code 0. Démontage : aucun conteneur e2e résiduel, ports e2e libres.

Avertissement non bloquant : les services de flux de client-mobile sont modifiés sans spec e2e modifié. Aucun parcours
médecin n'est créé ni changé. La réouverture des flux est couverte par les tests unitaires vus rouges, et aucun
scénario n'est ajouté au catalogue.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/408 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/154 — label `awaiting-human-merge`
- Les deux PR se mergent ensemble, api-mail d'abord (même US, règle 11).
- Action humaine avant déploiement : poser `Keycloak__Audience` et la liste des proxys de confiance dans `DevOps/`.

## Retours de recette

### Recette du 2026-12-16 — **ok** (humain, poste)

Montés : api-mail `5193e03e`, client-mobile `a4d559b` (branches `feat/hpf-task-471-…`, PR #408 et #154),
client-angular `2294a849` (`feature/nova-mss-weda-integration`, non touché). Environnement réel du poste : PSC,
Keycloak local `weda-realm` (client `weda`), boîte de Virginie.

**Vérifié conforme** :
- Étape 3 : en `Staging` sans `Keycloak:Audience`, l'API refuse de démarrer, message qui nomme `Keycloak__Audience` ;
  avec `Keycloak__Audience=weda`, ce contrôle passe.
- Audience et client contrôlés (`Keycloak:Audience=weda`, `AllowedClients=[weda]`, posés dans la copie jetable puis
  API redémarrée) : weda2 et mobile rouvrent leurs deux flux SSE et fonctionnent, **0 refus** `[Auth] Jeton refusé`
  dans Seq. Les jetons des deux clients portent l'audience et le client `weda` : la règle de déploiement ne casse
  rien si la production pose les mêmes valeurs pour ses clients.
- Flux mobile rouverts avec le jeton frais (fermeture puis réouverture des deux flux en moins d'une seconde, vu dans
  Seq), puis reconnexion après le redémarrage de l'API.
- Journaux SSE : la propriété `Mailbox` est pseudonymisée, le jeton est masqué (`token=***`).

**Non vérifié en recette** : jeton d'un autre client et ID token (étape 2 ; un seul client dans le realm local,
couvert par les tests d'intégration M1–M3), coupure du proxy PSC (étape 4), journaux d'un envoi (étape 5).

**Écart accepté par l'humain, traité hors de cette task** (décision du 2026-12-16 : recette `ok`) : adresse de boîte
en clair dans `RequestQuery`, voir ci-dessous.

### Hors task — pour un `/po` ultérieur (recette du 2026-12-16)

**Adresse de boîte en clair dans la chaîne de requête journalisée** (règle 5 de task-471, écart antérieur à la task).

- **Constat** : sur chaque événement d'une requête de flux SSE (`/mail/events/stream`, `/mail/notifications/stream`),
  la propriété `RequestQuery` vaut `?folder=INBOX&mailbox=virginie.medecinrpps0062267%40medecin.formation.mssante.fr&token=***`.
  Mobile et weda2 passent tous deux `?mailbox=` (EventSource n'envoie pas d'en-tête).
- **Cause** : `RequestLoggingMiddleware.cs:126` pousse la chaîne nettoyée par `SensitiveRequestDataSanitizer`, dont
  `SensitiveQueryKeys` (`token`, `ins`, `lastname`, `firstname`, `birthdate`, `gender`, `query`…) ne contient pas
  `mailbox`. Le test d'intégration des journaux de task-471 capture un envoi (POST sans chaîne de requête), et le `@`
  encodé en `%40` échappe à une recherche de `@` : le filet ne pouvait pas le voir.
- **Attendu** : la valeur de `mailbox` masquée dans la chaîne journalisée (la boîte reste lisible par `Mailbox`,
  pseudonymisée).
- **Preuve demandée** : test d'intégration qui capture les journaux d'une requête SSE et n'y trouve l'adresse ni en
  clair ni encodée, vu rouge ; consigne `conventions/csharp.md` (`gabarit-de-journal-sans-adresse`) : tout paramètre
  de requête qui porte une adresse est dans `SensitiveQueryKeys`.

**Couleur des anomalies de biologie : aligner le mobile sur weda2** (décision humaine du 2026-12-16).

- **Constat** : sur la ligne de la liste des messages, le même compte rendu (UID 16335, boîte de Virginie, INBOX ;
  Hémoglobine 10.2 g/dl `L`, Leucocytes 13.5 G/l `H`) s'affiche **en rouge sur le mobile** et **en orange sur
  weda2**.
- **Cause** : les deux clients classent les valeurs pareil depuis task-467 (critique = LL/HH/AA, anormal = signalé
  par le serveur, normal sinon), mais leurs palettes diffèrent. Mobile, `mail-header.component.scss`
  (`.mail-bio-row--abnormal` → `--ion-color-danger`, `--critical` → `--ion-color-tertiary` #920d00) : anormal et
  critique sont deux rouges presque indiscernables. weda2, `libs/mss/…/mail-header.component.scss` (`.bio-abnormal`
  → orange `#f59e0b`, `.bio-critical` → rouge `#dc2626`). task-467 ne fixait aucune couleur.
- **Attendu** : sur le mobile, anomalie simple (L/H/A) en **orange**, anomalie critique (LL/HH/AA) en **rouge**, comme
  weda2. À vérifier dans la même task : les autres écrans mobiles qui colorent une valeur signalée (lecture du
  compte rendu, panneau d'acquittement, fiche patient), et la référence Stitch des écrans touchés.
- **Sans lien avec task-471**, qui ne touche ni la biologie ni les styles : écart antérieur, présent sur `develop`.

## Timings

*(généré par `tools/timing/report.sh --task task-471 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 38 s | — | — | — | — |
| /develop | ok | 5 min 41 s | 7 (3 min 02 s) | 10 (1 h 22 min) | — | api-mail 4B/7T, client-mobile 3B/3T, reprise 2 |
| /review-code | ok | 2 min 45 s | — | — | — | — |
| /sonar | ok | 32 min 20 s | 4 (3 min 54 s) | 16 (1 h 26 min) | 7 (3 min 38 s) | api-mail 3B/15T, client-mobile 1B/1T, après reprise 2 : QG OK, 0 issue |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | ok | 26 s | — | — | — | 0 erreur lint |
| /e2e | ok | 2 min 51 s | — | — | — | e2e ×4 (5 min 18 s), passage 2 : socle vert, 2 voies |
| /review | ok | 2 min 57 s | — | — | — | PR api-mail #408, client-mobile #154 |
| /tech-writer | ok | 59 s | — | — | — | — |
| /recette | ok | 41 min 36 s | — | — | — | — |
| **Total cycle** | | **1 h 30 min** | **11 (6 min 57 s)** | **26 (2 h 49 min)** | **7 (3 min 38 s)** | |

Autres commandes mesurées : lint ×2 (42 s)

## Merged

Mergé le 2026-12-16 par `/merge task-471 --i-tested`, déclenché par l'humain (HAG), après la recette `ok` du même jour.

- `api-mail` : `10365112` (PR #408, squash) — CI `develop` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49821347612
- `client-mobile` : `e8222571` (PR #154, squash) — CI `develop` : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49821420019
- Branches `feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux` supprimées (distantes ; locales déjà absentes).

**Dérogation humaine au contrôle de la nuit e2e (gate 2 ter), décision du 2026-12-16.** `nightly.py merge-check`
rendait 1 : nuit du 2026-12-16 rouge (E2E-BIO-002, E2E-BIO-008). L'humain a demandé explicitement de forcer le
merge (« force /merge 471 --i-tested »). Seul ce contrôle a été levé ; `**Corrige la nuit**` n'a pas été posé.
Les deux rouges sont sans lien avec task-471 : BIO-008 tient à l'ordre de la suite (MAIL-002 marque la boîte lue
avant lui), BIO-002 weda2 à un attendu écrit en dur ; leur correction est task-537. Tous les autres contrôles ont
passé : `--i-tested`, label `awaiting-human-merge` sans `awaiting-us-completion`, aucune revue bloquante, CI des PR
verte, PR `MERGEABLE`/`CLEAN`, arbres locaux propres.

**Action humaine avant déploiement (rappel)** : `Keycloak__Audience`, `Keycloak__AllowedClients__*` (le client de
chaque consommateur : mobile, weda2, Blazor, api-mcp) et `ForwardedHeaders__KnownProxies__*` /
`KnownNetworks__*` dans `DevOps/`. Sans audience, l'API ne démarre pas hors Development.
