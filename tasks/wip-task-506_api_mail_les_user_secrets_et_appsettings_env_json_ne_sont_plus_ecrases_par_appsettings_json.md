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

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Commits :
  - api-mail : `bf114bbc` fix(api) : appsettings.json ne passe plus au-dessus du fichier d'environnement ni des user-secrets
  - api-mail : `a7d302f6` refactor(api) : simplify pass (/simplify)
- Serena : non utilisé. Le correctif retire trois lignes de `Program.Main`, qui n'a aucun appelant à lister. Les tests du canal ont été repérés par `git grep`.
- **Correctif** (`src/Api/Program.cs`) : les lignes `builder.Configuration.AddJsonFile("appsettings.json", …).AddEnvironmentVariables()`
  sont retirées. Un commentaire les remplace et donne l'ordre des sources standard. Aucune source n'est rajoutée.
- **Comment les tests lisent le vrai `Program`** (`tests/mss.mail.integration.tests/Harness/`) :
  - `EntryPointConfigurationProbe` appelle `Program.Main` tel quel, avec `--contentRoot` et `--environment`. Il
    intercepte l'hôte construit à l'événement `HostBuilt` de la source de diagnostic `Microsoft.Extensions.Hosting`,
    comme le fait `WebApplicationFactory`. Il recopie la configuration, libère l'hôte, puis interrompt `Main` avant
    `Run` : aucun port, aucune base, aucun service démarré. Seul l'hôte de l'appel courant est intercepté
    (`AsyncLocal`), parce que les autres tests construisent leurs hôtes en parallèle.
  - `ApiContentRoot` est un dossier de contenu jetable. Il porte une copie du vrai `appsettings.json`, complétée d'une
    autorité Keycloak fictive : hors Development, `Program` refuse de construire l'hôte sans elle. Il porte aussi un
    fichier d'environnement écrit par le test (environnement `Task506`), ou les vrais fichiers de Production.
- **Tests et preuve rouge** (règle 1b). Les tests ont été joués sur le `Program.cs` d'avant le correctif, puis sur le
  correctif :

  | Test | Rouge sur le code d'avant | Vert |
  |---|---|---|
  | `ProgramConfigurationPrecedenceTests.AKeyOfTheEnvironmentFile_OverridesTheSameKeyOfAppSettingsJson` | attendu `appsettings.Task506.json`, lu `appsettings.json` | ✓ |
  | `…AnEmptyValueOfAppSettingsJson_DoesNotHideTheValueOfTheEnvironmentFile` (le cas du 2026-12-10) | attendu la valeur du fichier d'environnement, lu `""` | ✓ |
  | `…ACommandLineArgument_OverridesEveryFile` | attendu `argument`, lu `appsettings.json` (l'ancien code passait aussi au-dessus des arguments) | ✓ |
  | `…InProduction_TheDefaultLogLevelIsTheOneOfTheProductionFile` (R2) | attendu `Information`, lu `Debug` | ✓ |
  | `…AnEnvironmentVariable_OverridesBothFiles` | vert sur le code d'avant : non-régression (les variables restent au-dessus des fichiers) | ✓ |
  | `FolderOperationsEndToEndTests.TheChannelKeySetAboveAppSettingsJson_OpensTheAssistantRoute_AndOnlyThatKeyDoes` | `Attendu 200, reçu 403` (`ASSISTANT_CHANNEL_REFUSED`) : exactement le défaut du 2026-12-10 | ✓ |

  Le test d'intégration traverse la vraie pile HTTP du harnais `FolderOperationsEndToEndTests` : la route
  `/api/v1/assistant/…/content`, la gestion d'erreurs RFC 7807, le vrai `ImapService`, la base PostgreSQL de la
  boîte et Dovecot. Les options du canal y sont liées à la configuration composée par le vrai `Program.Main`, comme le
  fait `AddApi` (`DependencyInjection.cs`). La clé posée dans le fichier d'environnement ouvre la route et rend le corps
  du message. La clé du harnais reçoit le 403 codé en `application/problem+json`.
  - **Limite assumée** : le harnais compose ses services lui-même. Seule la configuration vient du vrai `Program`, pas
    l'hôte HTTP entier, qui exigerait Redis, RabbitMQ et le registre.
  - Deux tests sont ignorés (`Assert.SkipWhen`) quand une variable d'environnement du poste l'emporte sur les fichiers :
    `AssistantChannel__Key` et `Serilog__MinimumLevel__Default`. La première est le contournement proposé le
    2026-12-10 : la retirer après le merge.
- **R2, inventaire du jour** : sur les 10 clés d'`appsettings.Production.json`, deux seulement changent de valeur lue en
  Production :
  - `Serilog:MinimumLevel:Default` : `Debug` → `Information` ;
  - `Serilog:MinimumLevel:Override:mss.mail.infrastructure` : la valeur d'`appsettings.json` → celle de
    `appsettings.Production.json`.

  Aucune autre clé. Aucun déploiement versionné ne tourne en `Production` : `DevOps/Prod`, `DevOps/Staging` et
  `DevOps/Weda` posent `ASPNETCORE_ENVIRONMENT=Staging`, et il n'existe pas d'`appsettings.Staging.json`. Leur
  configuration ne change donc pas.
- **R3, autres hôtes** :
  - **AppHost et banc** : `ASPNETCORE_ENVIRONMENT=Development`. Leurs réglages passent par des variables
    d'environnement (`WithEnvironment`), qui restent les plus fortes. Il n'existe pas d'`appsettings.Development.json`,
    donc rien ne change de ce côté.
  - **User-secrets du poste** : une seule clé (`AssistantChannel:Key`), lue désormais en Development. C'est le but.
  - **Fixtures d'intégration** : `appsettings.test.json` est chargé par leur propre `ConfigurationBuilder`, sans passer
    par `Program`. Elles ne changent pas.
- **R4** : aucun secret dans un `appsettings*.json`. `AssistantChannel:Key` reste vide dans `appsettings.json`.
- Contrats (Step 4c, `contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact (avertissement préexistant : 14 champs lus absents, lecture tolérante) ;
  - client-angular : aucun impact (avertissement préexistant : 13 champs lus absents, lecture tolérante).
- Contrôles mécaniques §Q 2b : aucune occurrence (S125, xUnit1045, xUnit2032, CA1068, CA1861, S1905, CA1826).
- Local build / test : ✓ api-mail. Build 0 erreur, 0 avertissement. Suite complète : 8 490 tests passent, 0 échec, 17 ignorés
  dans la suite d'intégration. Même total avant et après la passe qualité.
- Passe qualité (/simplify) :
  - Applied & committed : api-mail, 1 fichier (`a7d302f6`). Le dossier de contenu commun à deux tests de priorité
    est factorisé. Aucun utilitaire de dossier temporaire partagé n'existait à réutiliser.
  - Skipped (contract/excluded) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*
- DOD self-check :
  - build, suite, test de priorité vu rouge, test d'intégration vu rouge, inventaire R2 et vérification R3 : ✓ ;
  - aucune donnée de santé ni aucun secret : ✓ (les clés des tests sont fictives) ;
  - règle d'ordre écrite dans `Program.cs` : ✓. Pas de README de configuration d'api-mail à mettre à jour ;
  - Manual Test Plan : reporté au test humain (HAG).
- Green marked : api-mail `a7d302f6` (`Tools/green/green.py`)
- Next step : /review task-506 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `a7d302f6`
- Serena : utilisé par le relecteur indépendant (2 recherches, dont `find_symbol SqlCallSiteComments/Configure`), complété par `git grep`.
- 4c, consommateurs du contrat (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact ;
  - client-mobile : aucun impact (avertissement préexistant, lecture tolérante) ;
  - client-angular : aucun impact (avertissement préexistant, lecture tolérante).
- 4b : aucun parcours médecin modifié, donc aucun scénario e2e attendu.
- 4a, règle 1b, comportement → test → preuve rouge :

  | Comportement | Test | Preuve rouge |
  |---|---|---|
  | La clé du canal posée au-dessus d'`appsettings.json` ouvre `GET /api/v1/assistant/folders/{f}/emails/{uid}/content`. Une autre clé reçoit le 403 `ASSISTANT_CHANNEL_REFUSED`. | `FolderOperationsEndToEndTests.TheChannelKeySetAboveAppSettingsJson_OpensTheAssistantRoute_AndOnlyThatKeyDoes` | `Attendu 200, reçu 403` sur le `Program.cs` d'avant (Develop log) |
  | Ordre des sources : fichier d'environnement > `appsettings.json`, valeur vide incluse ; arguments > fichiers ; Production lit son fichier | `ProgramConfigurationPrecedenceTests` (4 tests rouges) | Develop log, tableau |
  | Variables d'environnement > fichiers | `ProgramConfigurationPrecedenceTests.AnEnvironmentVariable_OverridesBothFiles` | Non-régression, vert avant comme après (attendu par la DoD) |

- Revue indépendante (5.1 à 5.6), fichier par fichier :
  - ✅ `src/Api/Program.cs`. Aucune autre source n'est rajoutée ailleurs (`src/`, `Sdk/`, ServiceDefaults, AppHost). L'ancien code passait aussi au-dessus des arguments : c'est corrigé.
  - ✅ R4 et sécurité. La clé reste vide dans `appsettings.json`, et le canal reste fermé sans clé. Les valeurs des tests sont fictives.
  - ✅ `Harness/EntryPointConfigurationProbe.cs`. L'interception `HostBuilt` est robuste, filtrée par `AsyncLocal`, et l'hôte est libéré. L'état statique touché par `Main` ne fuit pas vers les autres tests : `SqlCallSiteComments` reprend sa valeur par défaut, et `UseVector` est idempotent.
  - ✅ `Harness/ApiContentRoot.cs`.
  - ✅ `Harness/ProgramConfigurationPrecedenceTests.cs`.
  - ✅ `FolderOperationsEndToEndTests.AssistantRead.cs` (règle 1b).
- Suggestions non bloquantes, à reporter dans la PR :
  - **S1** : les déploiements versionnés (`DevOps/Prod`, `Staging`, `Weda`) tournent en `Staging`, sans `appsettings.Staging.json`. Leur configuration ne change donc pas. L'effet R2 (Debug → Information) ne joue que pour un hôte lancé en `Production`.
  - **S2** : le test de bout en bout passe par la pile HTTP du harnais `UseCaseHttpHost`. La configuration vient du vrai `Program.Main`, et la liaison des options recopie la ligne de `DependencyInjection.cs` au lieu d'appeler `AddApi`.
  - **S3** : la liste des abonnements de `EntryPointConfigurationProbe` n'est pas synchronisée. Ce n'est pas un problème tant que la suite d'intégration reste sérialisée (`xunit.runner.json`).

## Sonar log

**Sonar : 1 itération, Quality Gate OK** sur api-mail `a9e1c41a`, analyse du 2026-12-10 à 16:28 UTC. Aucune issue sur le nouveau code.

### KPIs qualité (baseline → final)

| Métrique | Baseline (2026-12-09, `ba23f1d`) | Final (`a9e1c41a`) | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 96,1 % | 95,9 % | −0,2 (seuil 95) |
| Nouveaux bugs / vulnérabilités / smells / hotspots | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | = |
| Bugs / Vulnérabilités / Smells (projet) | 0 / 0 / 0 | 0 / 0 / 0 | = |
| Security hotspots | 0 | 0 | = |
| Coverage projet | 97,5 % | 97,5 % | = |
| Duplication | 0,3 % | 0,3 % | = |
| Ratings (fiabilité / sécurité / maintenabilité) | A / A / A | A / A / A | = |

Le seul changement de `src/` retire trois lignes. Les fichiers de test sont exclus de la couverture. L'écart de new coverage vient de la fenêtre du nouveau code, pas de la task.

### Ce que l'étape a corrigé (2 commits api-mail)

La première analyse avait 5 tests rouges en Release : la suite était verte, mais pas dans le même ordre de fixtures. Elle a été rejouée en entier après ces correctifs.

- `a9e1c41a` **test(api)** : les tests qui jouent `Program.Main` ne passaient que si une autre fixture avait déjà chargé `Api/Mail/.env` (`DotEnvLoader`) dans le processus. C'est ce fichier qui fournit `OpenAi:ApiKey`. Résultat : rouges en Release, rouges seuls, et rouges en CI, où il n'y a pas de `.env`. `ApiContentRoot.HostPrerequisites` porte désormais une clé OpenAI factice, jamais appelée. Les 6 tests sont verts seuls et dans la suite Release.
- `eef596b8` **fix(deps)** : le restore échouait en NU1903 après deux avis publiés le 2026-12-10. Le rouge ne vient pas de la task : `develop` porte les mêmes versions, donc le même restore échoue.
  - `Microsoft.AspNetCore.Mvc.NewtonsoftJson` passe de 10.0.13 à 10.0.16 (GHSA-ffhp-5cmr-mj35).
  - `Microsoft.Bcl.Cryptography`, dépendance transitive en 10.0.2, est épinglée en 10.0.16 (GHSA-jhxf-6qff-p2jg). Elle est référencée dans `src/Application`, comme Pkcs depuis task-374, et c'est le même geste qu'api-mcp sur task-505.
  - Les lock files sont régénérés (`restore --force-evaluate`).

### Preuve rouge rejouée en isolation, binaire recompilé

Le premier essai était un faux vert. Le build de `Program.cs` muté avait échoué en NU1903, donc les tests ont tourné sur l'ancien binaire. L'essai est rejoué après le correctif de dépendances :

1. Ligne `AddJsonFile("appsettings.json")…AddEnvironmentVariables()` réinjectée. Build en code 0, `mss.mail.Api.dll` régénérée (17:17:19).
2. Les 6 tests joués seuls : **5 rouges sur leurs assertions**.
   - « Expected appsettings.Task506.json / Actual appsettings.json ».
   - « Expected Information / Actual Debug ».
   - « Expected valeur-du-fichier-d-environnement / Actual "" ».
   - « Expected argument / Actual appsettings.json ».
   - « Attendu 200, reçu 403 ASSISTANT_CHANNEL_REFUSED ».
   - 1 vert, attendu : le test des variables d'environnement, qui prouve la non-régression.
3. Mutation retirée, `Program.cs` identique au commit, rebuild : 6/6 verts.

### Suite complète (Release, couverture)

domain 388, application 4 458, infrastructure 756, api 1 436, integration 1 435 (+17 skips préexistants). 0 échec.

Vert marqué : api-mail `a9e1c41a` (sonar).

Prévention : `conventions/csharp.md` § « test-de-program-main-sans-environnement-ambiant ». Mémoire NU1903 mise à jour (api-mail touché, NewtonsoftJson).

## Timings

*(généré par `tools/timing/report.sh --task task-506 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 18 s | — | — | — | — |
| /develop | ok | 26 min 57 s | 5 (39 s) | 5 (19 min 06 s) | — | api-mail 5B/5T |
| /review-code | ok | 3 min 32 s | — | — | — | — |
| /sonar | ok | 30 min 07 s | 4 (1 min 53 s) | 10 (18 min 59 s) | 4 (1 min 38 s) | 1 itération(s), api-mail 4B/10T |
| **Total cycle** | | **1 h 00 min** | **9 (2 min 33 s)** | **15 (38 min 05 s)** | **4 (1 min 38 s)** | |
