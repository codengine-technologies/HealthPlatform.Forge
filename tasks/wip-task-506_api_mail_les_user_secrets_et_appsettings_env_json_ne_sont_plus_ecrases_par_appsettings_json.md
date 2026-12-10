# todo-task-506 — api-mail : les user-secrets et `appsettings.{Env}.json` ne sont plus écrasés par `appsettings.json`

**Repos**: api-mail
**Dependencies**: aucune
**Single frontend**: true

> **Origine.** Constat du 2026-12-10, en essayant le serveur MCP messagerie (E026). `read_message` répondait
> « La lecture du contenu des messages n'est pas disponible sur ce serveur ». api-mail refusait l'appel en
> 403 `ASSISTANT_CHANNEL_REFUSED`, parce que sa clé `AssistantChannel:Key` était vide. Elle était pourtant
> posée dans les user-secrets d'api-mail : même longueur et même empreinte que la clé d'api-mcp.
>
> **Cause.** `Api/Mail/src/Api/Program.cs`, juste après `WebApplication.CreateBuilder(args)` :
>
> ```csharp
> builder.Configuration
>     .AddJsonFile("appsettings.json", optional: true, reloadOnChange: true)
>     .AddEnvironmentVariables();
> ```
>
> `CreateBuilder` charge déjà, dans l'ordre : `appsettings.json`, `appsettings.{Env}.json`, les user-secrets
> (Development), les variables d'environnement, puis les arguments. La dernière source ajoutée gagne. Ces deux
> lignes rajoutent donc `appsettings.json` **au-dessus** du fichier d'environnement et des user-secrets. Toute
> clé présente dans `appsettings.json` écrase ces deux sources, y compris une valeur vide comme
> `AssistantChannel:Key: ""`. Les variables d'environnement restent au-dessus, parce qu'elles sont rajoutées
> juste après. Ces lignes existent depuis le commit initial (`2e9bf93b`).
>
> **Portée unique, justifiée.** Seul `Program.cs` d'api-mail change. Aucun contrat ne bouge, donc les
> consommateurs (`api-mcp`, `client-mobile`, `client-angular`) ne sont pas touchés. Aucun parcours médecin ne
> change, donc pas de scénario e2e.

## Objectif

Dans api-mail, la configuration suit l'ordre standard d'ASP.NET Core, du plus faible au plus fort :

1. `appsettings.json`
2. `appsettings.{Env}.json`
3. user-secrets (Development)
4. variables d'environnement
5. arguments

Un secret posé en user-secret sur le poste, ou une valeur posée dans le fichier d'environnement, est donc
réellement lu. C'est le cas de la clé du canal de l'assistant.

## Règles

- **R1** — Retirer le second `AddJsonFile("appsettings.json")` de `Program.cs`. Retirer aussi le second
  `AddEnvironmentVariables()`, s'il ne sert plus à rien : `CreateBuilder` les ajoute déjà sans préfixe. Les
  variables d'environnement et les arguments restent les sources les plus fortes.
- **R2** — **Effet de bord à assumer, à écrire dans le `## Develop log` et dans la PR.** `appsettings.Production.json`
  est aujourd'hui masqué par `appsettings.json` sur deux clés, qui vont donc changer en Production :

  | Clé | Valeur lue aujourd'hui | Valeur lue après correction |
  |---|---|---|
  | `Serilog:MinimumLevel:Default` | `Debug` (vient d'`appsettings.json`) | `Information` (vient d'`appsettings.Production.json`) |
  | `Serilog:MinimumLevel:Override:mss.mail.infrastructure` | la valeur d'`appsettings.json` | la valeur d'`appsettings.Production.json` |

  C'est l'intention écrite du fichier de Production : `BenchLogLevelTests.TheProductionSettingsAlreadySayInformation`
  l'affirme déjà. Moins de journaux en Debug en Production, c'est aussi moins de risque d'y voir passer une
  donnée de santé. `/develop` refait cet inventaire sur le code du jour. Une **autre** clé qui changerait de
  valeur en Production est un arrêt (`questions/task-506.md`) : la forge ne change pas seule un réglage de
  production qu'on ne lui a pas montré.
- **R3** — Les autres hôtes qui chargent la configuration d'api-mail sont vérifiés et gardent leur
  comportement : AppHost, banc de charge, fixtures d'intégration (`appsettings.test.json`). On vérifie
  notamment que les variables posées par l'AppHost l'emportent toujours.
- **R4** — Aucun secret n'est ajouté dans un `appsettings*.json`. `AssistantChannel:Key` reste vide dans
  `appsettings.json`. Sa valeur vient du user-secret sur le poste, et de l'environnement ou d'un coffre ailleurs.

## Definition of Done

- [ ] Build passes on `api-mail` (0 errors)
- [ ] Suite complète d'`api-mail` verte (0 failure)
- [ ] Test de l'ordre des sources, vu rouge sur le `Program.cs` actuel, puis vert :
  - une clé présente dans `appsettings.json` et dans une source plus forte (fichier d'environnement,
    user-secret ou source équivalente) prend la valeur de la source plus forte ;
  - une variable d'environnement l'emporte toujours sur les fichiers.
- [ ] Test d'intégration de bout en bout (règle 1b) sur une route du canal de l'assistant
  (en-tête `X-Assistant-Channel-Key`), par la vraie pile HTTP et le vrai `Program`. La clé attendue n'est
  posée **que** dans une source plus forte qu'`appsettings.json`, et `appsettings.json` la laisse vide.
  - Cas nominal : l'appel qui présente cette clé n'est **pas** refusé. On lit dans la réponse réelle
    l'absence du 403 `ASSISTANT_CHANNEL_REFUSED`.
  - Cas d'échec : l'appel qui présente une autre clé reçoit le 403 `ASSISTANT_CHANNEL_REFUSED` en
    `application/problem+json`.
  - Vu rouge sur le `Program.cs` actuel, ou par mutation qui remet le second `AddJsonFile`. La preuve est
    consignée dans le `## Develop log`.
- [ ] Inventaire R2 consigné dans le `## Develop log` : chaque clé d'`appsettings.Production.json` dont la valeur lue change.
- [ ] Vérification R3 consignée : AppHost, banc, fixtures d'intégration.
- [ ] Aucune donnée de santé ni aucun secret dans les logs, les tests ou les fichiers de configuration versionnés.
- [ ] La règle d'ordre des sources est écrite là où le développeur la lira : commentaire court dans
  `Program.cs`, et README ou doc de configuration d'api-mail s'il en existe une.

## Manual Test Plan

1. Sur le poste, la clé du canal est posée en user-secret pour api-mail et pour api-mcp, avec la même
   valeur (c'est déjà le cas au 2026-12-10). Aucune variable d'environnement `AssistantChannel__Key`
   ne doit être posée.
2. Lancer api-mail par l'AppHost : `cd Api/Mail/src/AppHost && dotnet run`.
3. Lancer api-mcp : `cd Api/Mcp && dotnet run --project src/HealthPlatform.Api.Mcp --launch-profile https`.
4. Dans le client IA branché sur le MCP messagerie, s'authentifier (e-CPS), puis lire un message de la
   boîte de test avec `read_message`.
5. **Attendu** : le contenu du message s'affiche, sans « La lecture du contenu des messages n'est pas
   disponible sur ce serveur ». Dans Seq, aucune ligne `ASSISTANT_CHANNEL_REFUSED` pour cet appel.
6. Contre-épreuve : vider le user-secret `AssistantChannel:Key` d'api-mail, relancer l'AppHost, refaire la
   lecture. Attendu : le refus revient, ce qui montre que la valeur venait bien du user-secret.
7. Vérifier, dans les logs d'un api-mail lancé en environnement `Production` (ou par le test R2), que le
   niveau par défaut est `Information`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Correctif de configuration technique, sans fonctionnalité métier nouvelle.
- **Vague Ségur** : hors Ségur, pour la même raison.
- **Exigences DSR honorées** : non applicable, pas d'exigence fonctionnelle visée.
- **INS** : non applicable, aucun patient manipulé.
- **Authentification PS** : inchangée (PSC / e-CPS, eIDAS substantiel). Le canal de l'assistant reste
  fermé sans clé, et sa comparaison à temps constant n'est pas touchée.
- **Habilitations** : inchangées. Le verrou de l'opérateur et le rattachement à la boîte (règle 14)
  s'appliquent comme avant.
- **Interop CI-SIS** : non applicable, aucun échange métier modifié.
- **Tracé PGSSI-S** : inchangé. La lecture par l'assistant reste tracée au nom du médecin (E026).
  Conservation inchangée : 3 653 jours pour `HealthDataAccess`.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. La task ne crée ni ne déplace aucune donnée de santé. Elle baisse le
  niveau de log par défaut en Production (R2), ce qui va dans le sens de la PGSSI-S § journalisation.
- **AIPD / impact RGPD** : inchangée, aucun traitement nouveau.

## Branches

- `api-mail` (pushed) : fix/task-506-api-mail-les-user-secrets-et-appsettings — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/task-506-api-mail-les-user-secrets-et-appsettings

> Premier `/start` refusé au pré-flight (api-mcp sur la branche de task-505). Relancé après `/merge task-505 --i-tested`.

## Timings

*(généré par `tools/timing/report.sh --task task-506 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 18 s | — | — | — | — |
| **Total cycle** | | **18 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
