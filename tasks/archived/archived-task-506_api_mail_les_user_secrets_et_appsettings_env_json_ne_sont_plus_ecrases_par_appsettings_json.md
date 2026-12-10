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

- [x] Build passes on `api-mail` (0 errors)
- [x] Suite complète d'`api-mail` verte (0 failure)
- [x] Test de l'ordre des sources, vu rouge sur le `Program.cs` actuel, puis vert :
  - une clé présente dans `appsettings.json` et dans une source plus forte (fichier d'environnement,
    user-secret ou source équivalente) prend la valeur de la source plus forte ;
  - une variable d'environnement l'emporte toujours sur les fichiers.
- [x] Test d'intégration de bout en bout (règle 1b) sur une route du canal de l'assistant
  (en-tête `X-Assistant-Channel-Key`), par la vraie pile HTTP et le vrai `Program`. La clé attendue n'est
  posée **que** dans une source plus forte qu'`appsettings.json`, et `appsettings.json` la laisse vide.
  - Cas nominal : l'appel qui présente cette clé n'est **pas** refusé. On lit dans la réponse réelle
    l'absence du 403 `ASSISTANT_CHANNEL_REFUSED`.
  - Cas d'échec : l'appel qui présente une autre clé reçoit le 403 `ASSISTANT_CHANNEL_REFUSED` en
    `application/problem+json`.
  - Vu rouge sur le `Program.cs` actuel, ou par mutation qui remet le second `AddJsonFile`. La preuve est
    consignée dans le `## Develop log`.
- [x] Inventaire R2 consigné dans le `## Develop log` : chaque clé d'`appsettings.Production.json` dont la valeur lue change.
- [x] Vérification R3 consignée : AppHost, banc, fixtures d'intégration.
- [x] Aucune donnée de santé ni aucun secret dans les logs, les tests ou les fichiers de configuration versionnés.
- [x] La règle d'ordre des sources est écrite là où le développeur la lira : commentaire court dans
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

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/393 (label `awaiting-human-merge`). Base `develop`, tête `a9e1c41a`.
  - Création : GitHub a répondu 500 pendant environ 12 min, en GraphQL comme en REST et même avec un corps court. La PR est créée au 12ᵉ essai, après vérification qu'aucune n'existait déjà.
- Aucun autre dépôt : client-angular, client-mobile, api-mcp et dtos-mss ne sont pas touchés.
- Pas de `/tech-writer` : la task ne déclare aucun EPIC.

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

### Passage 2 (validation finale) — APPROVED

- **Périmètre** : diff postérieur à l'approbation, `a7d302f6..a9e1c41a` (commits de /sonar : `eef596b8` fix(deps), `a9e1c41a` test(api)). Plus 4, 4a, 4b et 4c complets.
- Build + tests : vert de /sonar réutilisé (`a9e1c41a`, `green.py check` en sortie 0). Suite Release complète : 8 473 tests passent, 0 échec, 17 ignorés.
- DoD : tous les points sont vérifiés. Le Manual Test Plan revient au test humain (HAG).
- 4a, règle 1b : inchangé depuis le passage 1. La preuve rouge a été rejouée en isolation, sur un binaire recompilé (`## Sonar log`) : 5 rouges sur leurs assertions, 1 vert de non-régression attendu.
- 4b : `## E2E log` vert. Voie mobile 91/91, voie Angular 115/115, parité verte.
- 4c (`contract_impact.py check`, sortie 0) : aucun impact pour api-mcp, client-mobile et client-angular (avertissements préexistants de lecture tolérante).
- Serena : non utilisé par le relecteur indépendant (deux symboles de test seulement), repli `git grep` (4 recherches).
- Revue indépendante :
  - ✅ `ApiContentRoot.cs`. Aucun test n'affirme une clé `OpenAi:*`. La clé factice ne peut pas faire passer un test à tort, et elle n'atteint aucun service : `Main` est interrompu à `HostBuilt`, avant `Run`.
  - ✅ `Directory.Packages.props` et `mss.mail.application.csproj` : les avis GHSA sont cités, et la référence est placée au plus bas de la pile.
  - ✅ lock files : trois versions résolues seulement changent (NewtonsoftJson, JsonPatch sa dépendance, Bcl.Cryptography).
  - ✅ sécurité : la clé et l'autorité sont manifestement fictives, aucun secret n'est commité.
- Suggestions non bloquantes, ajoutées à S1–S3 :
  - **S4** : le préfixe `sk-` de la clé factice peut faire réagir un scanner de secrets générique. Un nom sans `sk-` éviterait l'ambiguïté.
  - **S5** : JwtBearer et EF Core restent en 10.0.13. Aucun avis ne les vise, mais ils sont à aligner au prochain passage des paquets 10.0.x.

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

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 [angular], posée le 2026-10-09. Sa task de correction, task-350, est **archivée**, et le test est **vert** sur ce run. La quarantaine est à retirer (décision de l'humain).
> ⚠️ **Divergences sans task** : les 9 divergences mobiles de la recherche citent task-450 et task-451. Ni `tasks/` ni `tasks/archived/` n'ont de fichier pour ces deux tasks. La résorption est à rédiger (`/po`), ou les numéros sont à corriger au catalogue.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée) | 91 verts, 0 flaky, 0 rouge, 0 quarantaine | 14 min 56 s |
| angular | api-mail touché | ✅ verte (jouée) | 115 verts, 0 flaky, 0 rouge, 1 quarantaine (verte) | 17 min 30 s |

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`a9e1c41a`). Le catalogue n'est pas modifié par la task.
- Empreintes : api-mail `a9e1c41a`. client-mobile `02b52baf`, sur `develop`, à jour avec `origin/develop`. client-angular : arbre de l'humain, sans aucune opération git.
- Quarantaines : E2E-COMPOSE-002 [angular], correction task-350 (voir l'alerte ci-dessus).
- Divergences ouvertes : 9 (E2E-SEARCH-001, -004, -005, -006, -007, -008, -009, -010 et -012, mobile). Elles sont résorbées par task-450 et task-451 (voir l'alerte ci-dessus).
- Parcours touchés sans spec e2e modifié : aucun. Aucun écran n'est touché : la task est backend seule.
- Démontage : complet, ports libres. Quatre conteneurs `e2e-dovecot-*` et `e2e-greenmail-*` restent arrêtés, datés du 2026-10-14 et du 2026-12-04. Ils sont antérieurs à ce run et ne lui appartiennent pas, donc ils n'ont pas été touchés.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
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
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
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
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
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
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| E2E-SETTINGS-007 | 1 | headless | Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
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

## Timings

*(généré par `tools/timing/report.sh --task task-506 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 18 s | — | — | — | — |
| /develop | ok | 26 min 57 s | 5 (39 s) | 5 (19 min 06 s) | — | api-mail 5B/5T |
| /review-code | ok | 3 min 32 s | — | — | — | — |
| /sonar | ok | 30 min 07 s | 4 (1 min 53 s) | 10 (18 min 59 s) | 4 (1 min 38 s) | 1 itération(s), api-mail 4B/10T |
| /lint-angular | skipped | 0.8 s | — | — | — | client-angular non listé dans Repos |
| /lint-mobile | skipped | 0.8 s | — | — | — | client-mobile non listé dans Repos |
| /e2e | ok | 33 min 30 s | — | — | — | e2e ×3 (32 min 26 s) |
| /review | ok | 13 min 58 s | — | — | — | — |
| /merge | ok | 6 min 01 s | — | — | — | — |
| **Total cycle** | | **1 h 54 min** | **9 (2 min 33 s)** | **15 (38 min 05 s)** | **4 (1 min 38 s)** | |

## Merged

- 2026-12-10, `/merge task-506 --i-tested` : test attesté par l'humain.
- `api-mail` : PR #393 mergée en squash, `e86dee1d` sur `develop`. Branche `fix/task-506-api-mail-les-user-secrets-et-appsettings` supprimée en distant et en local. Label `awaiting-human-merge` retiré.
- CI de `develop` : run 48612094138 « Build and Publish » vert (build, publish).
- Pas de branche staging : la task n'a pas été jouée par un run `/forge`.
- Après le merge : retirer la variable `AssistantChannel__Key` du poste si elle a été posée en contournement. La clé vient désormais du user-secret.
