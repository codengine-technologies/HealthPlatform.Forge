# E026 — Messagerie depuis un assistant IA (MCP) — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E026-messagerie-depuis-un-assistant-ia-mcp.md](E026-messagerie-depuis-un-assistant-ia-mcp.md)
> **Dernière mise à jour** : 2026-12-13

---

## Historique détaillé des changelogs

### v0.1 — task-478 : serveur MCP, connexion e-CPS et lecture des en-têtes (api-mcp)

- **État** : `done` — PR ouverte, en attente du merge humain (HAG).
- **PR** : api-mcp [#1](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/1), label
  `awaiting-human-merge`, head `5a07884`. Nouveau dépôt `HealthPlatform.Api.Mcp` (`Api/Mcp`). Aucun NuGet publié :
  api-mail est lu par des contrats locaux minimaux (`ApiMail/ApiMailContracts.cs`).
- **Pile** : .NET 10 ; `ModelContextProtocol.AspNetCore` 2.3.1, en transport Streamable HTTP sans état ; OpenIddict
  7.7.2 (serveur et validation locale) ; EF Core + Npgsql ; Data Protection persistée en base et chiffrée par
  certificat.
- **Authentification** :
  - CIBA via psc-auth-proxy : `POST {Ciba}/auth/connect`, puis `POST {Auth}/auth/keycloak-exchange` (rotation du
    `proxy_session_id`), puis `POST {Auth}/auth/refresh`.
  - Jeton Keycloak et session du proxy chiffrés dans `doctor_grants`.
  - Code + PKCE S256 seul ; clients pré-enregistrés (`Mcp:Clients`), aucun `registration_endpoint`.
  - Ressource RFC 8707 `{PublicBaseUrl}/mcp`, métadonnées RFC 9728 servies par le handler `AddMcp`.
  - Jeton d'accès de 15 min au plus ; rotation stricte du rafraîchissement (`RefreshTokenReuseLeeway = 0`).
  - Limitation CIBA par RPPS et par IP (`CibaThrottle`).
- **Outils** : `list_mailboxes`, `list_folders`, `list_messages`, `search_messages`.
  - Liste blanche de routes api-mail (`ApiMailRoutes`, `ReadOnlyGuardHandler`).
  - Erreurs ProblemDetails traduites sur les codes réels de `MailboxErrorCodes`.
- **Tests** : 91/91. Dont tests d'intégration WebApplicationFactory + PostgreSQL Testcontainers + WireMock (proxy,
  api-mail), avec un certificat de test (chemin de production). 26 mutations de preuve, toutes rouges. Migration
  `InitialCreate` auditée (règle 7c).
- **Revue** :
  - passage 1 interrompu (403 de l'API sur les sous-agents) ;
  - passage 2 CHANGES REQUESTED (B1 trousseau en clair, B2 codes inventés, B3 extrait relayé, B4 borne non prouvée) ;
  - reprise 1 ;
  - passage 3 APPROVED à `5a07884`.
- **Défauts trouvés en route** :
  - `tools/` du `.gitignore` (repris d'api-mail) excluait `src/…/Tools/` sous Windows ;
  - une récursion `AddSessionCookie` née d'un remplacement global (consigne `remplacement-global-recursion`).
- **Ouvert** :
  - arbitrage N1 (rotation stricte) ;
  - S2 (`ForwardedHeaders`), S3 (purge des sessions et des jetons), S9 (performance sur une grosse boîte) ;
  - suggestions N2 (journal des refus OpenIddict), N3 (`/login` avec client inconnu), N4 (rotation du certificat) ;
  - arbitrage DPO / RSSI avant toute production.
- **Plan de contrôle** : `api-mcp` est enregistré dans `CLAUDE.md` et les playbooks, avec l'exception « pré-flight
  limité aux Repos ». Non poussé, en attente de relecture humaine.

### v0.2 — task-478 : choix du canal CIBA, application e-CPS ou carte CPS (api-mcp)

- **État** : `done` — évolution demandée par l'humain avant le merge, sur la même PR
  [#1](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/1) (head `b89db38`, corps mis à jour).
- **Contenu** :
  - page de connexion à boutons radio `MOBILE` (par défaut) et `CARD`, transmis à `POST {Ciba}/auth/connect` ;
  - `Proxy:AllowedChannels`, liste vide = les deux (vide par défaut, à cause du binder qui ajoute aux listes
    remplies) ;
  - `ProxyOptions.Canonical` ignore la casse ; `ChannelConfigurationErrors` arrête le démarrage sur une valeur
    inconnue ;
  - page d'attente et messages d'échec selon le canal (`PendingLogin.Channel`).
- **Tests** : 108/108. `CibaChannelTests`, dont un hôte dérivé restreint à MOBILE et un hôte « CARTE » qui ne démarre
  pas ; `ChannelChoiceTests`. Mutations M27 à M33, toutes rouges.
- **Revue** :
  - passage 4 CHANGES REQUESTED (B1 : restriction par configuration non prouvée ; S1 à S3) ;
  - reprise 2 ;
  - passage 5 APPROVED à `b89db38`.
- **Incident** : un vert marqué sur une suite rouge (un `grep` dans une chaîne `&&`), corrigé.
  - Cause du rouge : un test qui laissait sa connexion CIBA tourner en arrière-plan.
  - Consigne ajoutée : `travail-de-fond-attendu` (`conventions/csharp.md`).
  - Mémoire de session ajoutée.
- **Ouvert** : suggestions du passage 5, à savoir un test de `/login/complete` en CARD, et le commentaire XML
  d'`AllowedChannels`, périmé.

### v0.3 — task-479 : outil `read_message`, lecture tracée, jamais marqué lu (api-mail, api-mcp, dtos-mss)

- **État** : `archived`. PRs mergées le 2026-11-30 après validation humaine (HAG), dans l'ordre dtos-mss, api-mail, api-mcp
  (règle 11). CI de `develop` verte sur dtos-mss et api-mail ; api-mcp n'a pas de CI.
  - dtos-mss [#78](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/78) ;
  - api-mail [#387](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/387) (head `581ff660`) ;
  - api-mcp [#3](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/3) (head `6cbd46c8`).
  - client-angular, en code seul, à commiter sur TFS par l'humain : `libs/mss/src/core/models/audit.model.ts` et
    `audit.model.spec.ts`.
- **Contrat** : `AuditActionType.MailContentViewedByAssistant = 78`, famille HealthDataAccess, rétention 3 653 jours.
  - NuGet `HealthPlatform.Dtos.Mss` **648.0.0**. La branche a été fusionnée avec `develop` pour embarquer task-499 ;
    une première publication en 645.0.0 a été dépassée.
  - Miroirs : `AuditActionTypeContractTests` (80 membres) et `AuditRetentionPolicyTests` côté api-mail ; `audit.model.ts`
    côté client-angular, décodé par rang.
- **api-mail** :
  - `AssistantController` : `GET api/v1/Assistant/folders/{dossier}/emails/{uid}/content`, attribut
    `[TracedInCode(MailContentViewedByAssistant)]`.
  - Canal `AssistantChannel` : en-tête `X-Assistant-Channel-Key`, comparaison SHA-256 en temps constant. Sans clé
    configurée, le canal est fermé. Refus : 403 `ASSISTANT_CHANNEL_REFUSED`, levé par
    `AssistantChannelRefusedException`, en RFC 7807 via `GlobalExceptionHandler` ; `ErrorCatalog` et
    `docs/codes-erreur.md` sont à jour.
  - Lecture par `GetEmailContentAsync`, dossier ouvert en lecture seule, aucun drapeau. La trace est écrite après la
    lecture, au nom de l'auteur réel (règle 14).
  - Un seul corps sort : le texte, ou le HTML à défaut.
  - Le client Keycloak (`azp`) a été écarté : api-mcp et client-mobile passent par la même instance du proxy Keycloak.
- **api-mcp** :
  - `MailTools.ReadMessageAsync` (`read_message`), `ApiMailClient.GetAssistantContentAsync` (la clé n'est envoyée que
    sur cette route) ;
  - `ApiMailRoutes.AssistantContent` ajoutée à la liste blanche ;
  - `MessageView` / `AttachmentView` portent `contentWarning`, ajouté à `UntrustedContent` ;
  - `ApiMail:AssistantChannelKey`, `ApiMail:MaxBodyLength` = 20 000.
  - **`MessageText`** (conversion HTML → texte) :
    - parseur HTML5 AngleSharp 1.8.5, sous délai d'analyse de 500 ms ; entrée bornée à 100 000 caractères (10 × le
      plafond) ;
    - parcours itératif à pile explicite, car `TextContent` est récursif ;
    - le texte caché par la feuille de style par défaut est écarté : `head`, `script`, `template`, l'attribut `hidden`,
      un `details` ou un `dialog` fermé, les conteneurs SVG non rendus… ;
    - `<isindex>` est réécrit ;
    - coupe propre (paire de substitution, balise ou entité partielle).
- **Tests** :
  - api-mail, 6 tests d'intégration `FolderOperationsEndToEndTests.AssistantRead` sur la vraie pile, PostgreSQL et
    Dovecot. Couverts : `\Seen` relu sur Dovecot, en base et dans les compteurs ; titulaire et délégataire ; canal
    imité ; route ordinaire ; message seulement listé (repli IMAP) ; message inconnu. Plus des tests unitaires
    (`AssistantChannelTests`, `AssistantControllerTests`, `GlobalExceptionHandlerTests`).
  - Suite api-mail sur l'arbre fusionné : 8 409 tests verts (domaine 388, infrastructure 749, application 4 441,
    api 1 419, intégration 1 412), 17 ignorés.
  - api-mcp : 219 tests, dont environ 40 `MessageTextTests`.
  - Mutations de preuve rouges, consignées au `## Develop log`. Une mutation qui ne compilait pas (CS9113) avait d'abord
    donné un faux vert ; elle a été réécrite.
- **Sonar** (api-mail) : Quality Gate OK, couverture du nouveau code 96,1 %, 0 bug, 0 vulnérabilité, 1 faux positif
  S3925 marqué, A/A/A.
- **e2e** : vert. Mobile 88 tests, Angular 110 tests plus 1 flaky, parité verte. Aucun parcours médecin créé.
- **Revue** : 10 passages et 9 reprises. Les 6e à 9e reprises ont été autorisées par l'humain le 2026-11-30, au-delà
  du plafond de 5.
  - Presque toutes ont porté sur la conversion HTML → texte : texte caché transmis, récursion, bombe de clones de la
    liste des éléments de mise en forme actifs (634 Mo sans garde).
  - Décisions humaines :
    - option A, prévenir plutôt que filtrer (champ `contentWarning`, risque résiduel accepté pour le CSS en ligne) ;
    - délai d'analyse plutôt que réécriture des balises.
  - APPROVED au passage 10 (api-mail `ad8b2c12`, api-mcp `6cbd46c`, dtos-mss `d5182b9`).
  - Validation finale : le merge de `develop` dans api-mail (task-499) a produit des conflits sur les fichiers de
    verrouillage et le harnais. Ils ont été résolus mécaniquement, et l'arbre a été entièrement revalidé ; cet écart au
    playbook est signalé dans la PR.
- **Prévention** (règle d'or) :
  - consigne `html-recu-conversion-lineaire` (`conventions/csharp.md`) ;
  - compteurs S125 → 43 et S3925 → 12 ;
  - `contract_impact.py` suit `ApiAttachment`, `ApiMailContent`, la route et l'en-tête (32 tests).
- **Ouvert, arbitrage humain au merge** :
  - HDS / DPO / RSSI : le contenu sort vers l'éditeur ;
  - rotation de la clé du canal (S6) ;
  - valeur du délai d'analyse (500 ms) et appel de chauffe ;
  - plafond de 100 000 caractères (R5) ;
  - mémoire sous délai (de l'ordre de 150 Mo extrapolés) ;
  - cas SVG exotiques ; noms SVG / MathML sans espace de noms ; Shadow DOM déclaratif (H1).
- **Proposé** : une task sur `HtmlToTextHelper` (interop-cda), qui a les mêmes failles ; le libellé Blazor de
  `MailContentViewedByAssistant`.
- **À noter pour task-496** : `read_message` ne porte pas encore le `Sender`. Comme task-479 est livrée avant elle,
  sa règle 3 fait entrer l'outil de lecture dans son périmètre (fait, v0.5).

### v0.4 — task-505 : corriger les défauts de la recherche de bugs (api-mcp)

- **État** : `done` — PR api-mcp [#4](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/4), label
  `awaiting-human-merge`, approuvée à `27ac1a2`. Origine : recherche de bugs du 2026-12-10, 12 constats, une seule task
  (décision humaine). Aucun contrat d'api-mail touché (`contract_impact.py` : aucun impact).
- **Correctifs** :
  - `ForwardedHeadersSettings` + `UseDeclaredForwardedHeaders` : `X-Forwarded-For` lu des seuls proxies déclarés
    (`Mcp:ForwardedHeaders`), la limite CIBA par IP vise le vrai poste (constat 1) ;
  - `TokenEndpointBarrier` : `/connect/token` ne rend jamais 500 ; corps illisible du proxy ou base indisponible →
    `temporarily_unavailable` (503 pour la base, `no-store`) (constat 2) ;
  - `DoctorGrantPurge` (`BackgroundService`, `Mcp:PurgeIntervalMinutes`, 5 par défaut, 0 = coupée) et
    `GrantRetention` : révocation d'une session jamais autorisée à 10 min ou devenue inutilisable, effacement des
    jetons chiffrés, suppression à 30 jours, élagage OpenIddict après validation ; une instance à la fois
    (`pg_try_advisory_xact_lock`) (constat 3) ;
  - `DoctorSessionProvider.RefreshAsync` sous verrou consultatif PostgreSQL par session, relecture après le verrou ;
    les 64 sémaphores locaux sont retirés (constats 4 et 8) ;
  - `search_messages` garde l'ordre de pertinence d'api-mail (constat 5) ; page d'attente qui retente jusqu'à
    l'échéance (constat 6) ; RPPS `^[0-9]{11}\z` (constat 7) ;
  - scopes accordés = demandés ∩ autorisés (`McpClaims.Grantable`), `offline_access` annoncé dans `scopes_supported`
    (constat 9) ; `POST /connect/authorize` reconstruit ses paramètres (constat 10) ;
  - `AllowInsecureHttp` limité à `Development` et `Testing` (constat 11) ;
  - démarrage : création de base tolérante, puis migrations et alignement des clients sous verrou de session
    (`AdvisoryLocks.HoldAsync`) (constat 12).
  - `Microsoft.Bcl.Cryptography` épinglé en 10.0.16 (GHSA-jhxf-6qff-p2jg) : NU1903 rendait le build rouge, `develop`
    compris.
- **Migration** `20261210135438_GrantRetention` : colonne `AuthorizedAt` (reportée sur l'existant), index `RevokedAt`,
  effacement des jetons des sessions déjà révoquées. Auditée (règle 7c), `has-pending-model-changes` propre.
- **Tests** : 275/275. Tests d'intégration sur deux hôtes et une base (rafraîchissement unique, démarrage concurrent),
  temps simulé pour la purge, panne de base par intercepteur EF. Pré-fix : 17 tests sur 26 rouges ; mutations M1 à M14
  toutes rouges.
- **Revue** :
  - passage 1 CHANGES REQUESTED (B1 création de base cassée par le verrou, B2 base coupée → 500, B3 `offline_access`
    non annoncé ; S2, S4) ;
  - reprise 1 ;
  - passage 2 APPROVED à `27ac1a2`.
- **Ouvert, arbitrage humain au merge** : exiger `mail.read` sur `/mcp` (403 `insufficient_scope`), recommandé par la
  forge.
- **Suggestions** : S1 connexion du pool tenue pendant l'appel au proxy (à mesurer au banc) ; S3 jetons d'une session
  sans `offline_access` gardés 8 h 20 ; S5 client qui raccroche journalisé en panne de base ; S6 barrière limitée au
  chemin exact ; S7 panne partielle après consommation du jeton de rafraîchissement ; S8 déploiement avec recouvrement.

### v0.5 — task-496 : l'assistant voit le `Sender` d'un message écrit pour le compte de la boîte (api-mcp)

- **État** : `done` — PR api-mcp [#5](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/5), label
  `awaiting-human-merge`, approuvée à `f310d5c`. Origine : audit de conformité du 2026-11-26 contre le guide ANS de
  délégation de BAL v1.0, exigence ECO.1.2.10 (écart 4). Dépôt unique : api-mail rend déjà `MailDto.Sender` sur
  `GET api/v1/Mail/folders/{dossier}/emails/{uids}`. `contract_impact.py check` : aucun impact, `sender` dans la surface
  lue d'api-mcp.
- **Changement** :
  - `ApiMailHeader.Sender` (`ApiAddress`, nom et adresse seulement, aucun RPPS) ;
  - `MessageHeaderView` et `MessageView` portent `senderName` et `senderAddress`, `null` pour un message ordinaire
    (règle 3 : `read_message` de task-479 y entre) ;
  - descriptions de `list_messages`, `search_messages` et `read_message` : `fromName`/`fromAddress` désignent la boîte
    qui envoie, `senderName`/`senderAddress` la personne qui a écrit pour son compte.
- **Tests** : 284/284. 3 unit (`SenderViewTests`), 4 tests d'intégration sur la vraie pile HTTP MCP, api-mail simulé
  (liste, recherche, lecture, descriptions exposées par le serveur). Pré-fix : 6 tests d'intégration rouges
  (`KeyNotFoundException` sur `senderName`), les unit rouges à la compilation.
- **Revue** : passage 1 (revue anticipée) APPROVED à `f310d5c`, aucun bloquant ; passage 2 (validation finale),
  vert de `/develop` réutilisé. Aucune reprise.
- **Suggestions** : la description dit « vides » alors que les champs sont `null` ; un `Sender` présent mais à chaînes
  vides sortirait en `""` (api-mail ne le rend que présent et différent du From).
- **Règle 14** : aucun acte nouveau, liste et recherche déjà tracées au nom du médecin.

---

### v0.6 — task-509 : les huit prompts MCP du praticien (api-mcp)

- **État** : `done` — PR api-mcp [#6](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/6), label
  `awaiting-human-merge`, approuvée à `cca9438`. Vague 1 de l'analyse `Docs/analyse-mcp-messagerie-ecriture-2026-12.md`
  (§ 5, catalogue contractuel). Dépôt unique ; `contract_impact.py check` : aucun impact.
- **Changement** :
  - `Prompts/` : `PromptRules` (trois règles de sûreté en constantes uniques, règle de dégradation, envoi, destinataire,
    ton), `TriagePrompts`, `WritingPrompts`, `ReadingPrompts` ; `WithPromptsFromAssembly()` sur sa propre ligne ;
  - `PromptArgumentGuard` (filtre `GetPrompt`) : un argument obligatoire absent rend une erreur française qui le nomme,
    le SDK répondant sinon « An error occurred. » ;
  - README : section « Prompts ».
- **Tests** : 325/325. `PromptsTests` (pile MCP HTTP réelle, session OAuth) : liste des huit prompts, arguments décrits et
  obligatoires, rendu de chaque prompt, argument manquant ou vide, refus sans session ; `PromptRulesTests` (unitaires) :
  source unique des règles, `send_draft` et écho, plafond de 50 et annulation, aucun outil hors catalogue du § 4.
  Rouge par mutation : prompts non enregistrés, filtre retiré, règles de sûreté réduites.
- **Revue** : passage 1 (revue anticipée) APPROVED, aucun bloquant ; passage 2, vert de `/develop` réutilisé. Aucune reprise.
- **Suggestions** : durcir les assertions des tests (S1, S2, S5) ; ajouter `list_mailboxes` à `ecrire_a_un_confrere` (S3) ;
  délimiter les valeurs d'arguments dans le texte rendu (S4).
- **Règle 14** : servir un prompt n'accède à aucune donnée ; les outils enchaînés sont tracés par api-mail.


---

### v0.7 — task-507 : socle de l'écriture (api-mcp)

- **État** : `done` — PR api-mcp [#7](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/7), label
  `awaiting-us-completion` (règle 11 : à merger avec task-508 d'api-mail). Approuvée à `1919eb9a` après deux reprises ;
  `contract_impact.py check` : aucun impact.
- **Changement** :
  - `ApiMailClient` : clé de canal sur **toutes** les requêtes, clé absente = `access_disabled` ; verbes génériques ;
  - `Access/` : niveau par boîte (`AssistantAccess`, cache de 60 s), garde centrale (`AssistantGuard`) appliquée à
    `tools/list` et aux appels, décidée selon le schéma d'entrée de l'outil (paramètre `mailbox` exact) ;
  - `ApiMailRoutes` : liste blanche (verbe + gabarit), segments `.` et `..` encodés refusés ;
  - `ToolErrors` : onze codes d'erreur, traduction des 409 / 502 / 503 sur la route d'envoi ;
  - connexion : accès fermé = session révoquée et page dédiée ; scope `mail.write` ; `list_mailboxes` porte
    `assistantAccess`.
- **Tests** : 433/433 après fusion de `develop`. `AssistantAccessTests` (pile MCP HTTP réelle) et `AccessCatalogueTests` ;
  rouge par mutation pour le canal, la garde, le cache, la connexion, le scope et la clé de boîte.
- **Règle 14** : refus tracés avec l'identifiant du grant, l'outil et le code, sans donnée de santé.
### v0.8 — task-508 : accès par un assistant IA (feature flag, réglage de la personne, garde) (api-mail, dtos-mss, client-angular)

- **État** : `done` — PRs api-mail [#395](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/395),
  dtos-mss [#81](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/81) (paquet 658.0.0), client-angular
  [12368](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12368) (Azure DevOps), label `awaiting-human-merge`.
  Approuvée à api-mail `0329bd0b` / client-angular `2642f5c9` / dtos-mss `7a06531` après une reprise ; `contract_impact.py
  check` : aucun impact. e2e : bypass humain (2026-12-11).
- **Changement** :
  - flag global `mcp_assistant_access` (défaut à froid faux, graine active en dev et en e2e) ;
  - `AssistantAccess` (table MailDb, une ligne par personne, niveau `none` / `read` / `readWrite`, défaut `none`), repository
    avec cache de 30 s, `AssistantAccessService`, `AssistantAccessRule` (classement lecture / écriture, les trois recherches en
    `POST` sont des lectures) ;
  - `AssistantAccessGuardMiddleware` (après `UserContextEnricherMiddleware`, avant `MapControllers`) : 403 `ASSISTANT_DISABLED`,
    `ASSISTANT_ACCESS_NOT_GRANTED`, `ASSISTANT_WRITE_NOT_GRANTED`, `ASSISTANT_CHANNEL_REFUSED` ; une écriture par le canal
    sur une route `[MailboxNotRequired]` est refusée ;
  - `AssistantController` : `GET`/`PUT api/v1/assistant/access` (le `GET` n'exige pas la clé du canal, écart assumé au contrat
    C2 ; le `PUT` par le canal est refusé) ;
  - audit : colonne `channel` (migration `AddAuditChannel`), `Channel = "assistant"` sur tout acte d'une requête du canal,
    type `AssistantAccessChanged = 79` ; migration `AddAssistantAccess` ;
  - client-angular : section « Assistant IA (MCP) » des Paramètres (`PUT` sérialisés), mention « via l'assistant IA » au
    journal ; scénario `E2E-SETTINGS-008`.
- **Tests** : sept tests d'intégration de bout en bout (vraie pile HTTP, vrai PostgreSQL, vrai `AuditService`) plus un test
  d'intégration des refus 400, tests de migration, test d'architecture de l'ordre de la garde dans `Program.cs`, tests unitaires
  de la règle et du service ; mutations m1 à m8 vues rouges ; 2 555 tests `mss-lib` verts côté Angular.
- **Qualité** : SonarQube 26.12 (instance du couloir, `Tools/sonar/`), Quality Gate OK, nouvelle couverture 100 %, 0 issue sur
  les fichiers touchés (S6932 corrigée) ; couverture globale 97,4 %.
- **Règle 14** : acte tracé au nom de la personne réelle, avec le marqueur du canal ; le réglage est personnel (par personne et
  par boîte), jamais copié dans une base par personne.
- **Arbitrages tranchés (2026-12-11)** : clé du canal facultative sur le `GET` ; actes système marqués `channel = assistant` ;
  écritures refusées sur route sans boîte.
- **Limites** : e2e non rejoué en fin de cycle (bypass) ; essai de forge-2 : parité verte, `E2E-SETTINGS-008` vert, 13 tests
  rouges hors périmètre (recherche, « À traiter par »).
### v0.9 — task-511 : lire un fil, vue d'ensemble de la boîte (api-mcp)

- **État** : `done` — PR api-mcp [#8](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/8), label
  `awaiting-human-merge`. Approuvée à api-mcp `3237dfa` après une reprise (B1 : test de surface non gardé entre couloirs ;
  B2 : branches « sans Message-ID » et « message de départ absent » non testées). `contract_impact.py check` : aucun impact
  sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - outil `get_thread(mailbox, folder, uid)` : en-tête du message de départ, puis `GET api/v1/Mail/thread/{messageId}`
    (jamais `conversation/`), fil dédoublonné par (dossier, uid), trié par date puis uid, borné aux 50 plus récents
    (`Total`, `HasOlder`, `OlderCount`), en-têtes relus par dossier ; même vue que `list_messages`, délégataire compris ;
  - outil `get_mailbox_overview(mailbox)` : dossiers réels (virtuels exclus) avec total, non lus et à traiter, puis
    `GET api/v1/dashboard/work-counters` (à traiter, pour moi, biologie, non attribués) ;
  - annotations ReadOnly / Idempotent, schéma de sortie publié, refus `access_not_granted` au niveau `none` par la garde
    centrale ;
  - contrats locaux `ApiMailThread`, `ApiThreadItem`, `ApiWorkCounters`, `ApiFolder.ToHandleCount`, `ApiMailHeader.MessageId` ;
    `ApiMailClient.GetHeadersByFolderAsync`, réutilisé par `search_messages` ;
  - outillage du plan de contrôle : `BUILT_ROUTES_IF_PRESENT` dans `contract_impact.py` (route lue seulement si la méthode
    existe), tests de surface gardés par `skipTest`, pour qu'un couloir ne casse pas les autres avant le merge.
- **Tests** : 11 tests d'intégration sur la vraie pile HTTP MCP (api-mail simulé par WireMock), rouges avant le code
  (outil inconnu) ; mutations M1 à M9 vues rouges ; 444 tests api-mcp verts.
- **Qualité** : `/sonar` skipped (api-mail non touché) ; passe `/simplify` appliquée.
- **Règle 14** : lecture d'en-têtes seulement, aucun contenu, rien marqué lu ; accès par la garde centrale et le verdict
  d'api-mail.
- **Suggestions ouvertes** : un message de départ sans date peut sortir de la fenêtre des 50 sur un très long fil ; promouvoir
  les entrées de `BUILT_ROUTES_IF_PRESENT` vers `BUILT_ROUTES` après merge.

### v0.10 — task-512 : trouver un destinataire (api-mcp)

- **État** : `done` — PR api-mcp [#10](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/10), label
  `awaiting-human-merge`. Approuvée à api-mcp `9010abb` après une reprise (B1 plafond de 20, B2 nomenclature, B3 adresses
  patient non prouvés en intégration ; B4 en-tête et paramètres hors surface de `contract_impact` ; S1 à S4). Validée à
  `2654e1f` après fusion de `develop` (task-511). `contract_impact.py check` : aucun impact. e2e : skipped, aucune voie.
- **Changement** :
  - outil `search_directory(mailbox, lastName?, firstName?, specialty?, city?, postalCode?, organization?)` :
    `GET api/v1/Directory/practitioners/search` avec `HasMssAddress=true` ; nom, structure ou ville exigés ; une ville seule
    exige une spécialité, rapprochée de `GET api/v1/Directory/specialties` (3 codes au plus, recherches fusionnées sans
    doublon) ; avec un nom ou une structure, page de 100 filtrée sur le libellé de spécialité ; 20 résultats au plus ;
    en-tête `X-Directory-Search-Outcome` relayé en `isComplete` / `incompleteReason` ; annotations ReadOnly, Idempotent,
    OpenWorld ;
  - outil `search_contacts(mailbox, query)` : `GET api/v1/Contact/search?q=`, professionnels et structures, 20 au plus
    (`moreResults`) ; annotations ReadOnly, Idempotent ;
  - minimisation : ni RPPS ni INS dans les contrats locaux, adresses `@patient.mssante.fr` filtrées, fiche ou contact sans
    adresse professionnelle écartés ;
  - codes d'erreur d'outil : `directory_criteria_required`, `directory_criteria_rejected`, `directory_first_name_alone`,
    `directory_unavailable`, `specialty_unknown`, `specialty_too_vague`, `contacts_query_required` ;
  - consignes du serveur : contacts d'abord, puis annuaire ; le médecin choisit, l'adresse n'est jamais construite ;
  - plan de contrôle : `contract_impact.py` suit `PractitionerDto`, `ReferenceCodeDto`, `ContactDto`,
    `PractitionerSearchQueryDto`, `ContactType` décodé par rang, l'en-tête d'issue (nom et émission) et le paramètre `q`.
- **Tests** : tests d'intégration sur la vraie pile HTTP MCP (api-mail simulé par WireMock) ; mutations M1 à M11 puis R1 à
  R12 vues rouges ; 494 tests api-mcp verts.
- **Qualité** : `/sonar` skipped (api-mail non touché) ; passe `/simplify` appliquée.
- **Arbitrages ouverts (HAG)** : paramètre `mailbox` de `search_directory` et ville seule avec spécialité, imposés par
  api-mail ; journalisation du terme `q` par `ContactController.SearchAsync` d'api-mail (task api-mail à ouvrir).
- **Suggestions ouvertes** : cas « prénom seul » dans la théorie des critères ; `defaultMssAddress == null` affirmé.

### v0.11 — task-510 : lecture filtrée et descriptions qu'un modèle sait piloter (api-mcp)

- **État** : `done`. PR api-mcp [#9](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/9), label
  `awaiting-human-merge`.
  - Approuvée à api-mcp `d0c5a46` après deux reprises.
    - Passage 1, CHANGES REQUESTED :
      - B1 : l'échec d'un outil n'était pas conforme à son `outputSchema` ;
      - B2 : `Enum.TryParse` acceptait `"unread,important"` (lu comme `toHandle`) et les rangs ;
      - B3 : des preuves de fil manquaient.
    - Passage 2 : B4, la preuve rouge d'`all` + période ; S7, la fusion de task-511.
    - Passage 3 : APPROVED.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - `list_messages` reçoit `filter` (`all`, `unread`, `important`, `toHandle`, nom exact), `since`, `until` (ISO 8601)
    et `offset` :
    - `unread`, `important` et une période passent par `POST api/v1/Search/semantic`, restreint au dossier, sans
      termes, avec `Offset` et `nextOffset` ;
    - `toHandle` passe par `GET …/emails/to-handle/page`, la route de la vue « À traiter », pagination base 1 ;
  - `search_messages` :
    - `query` devient facultatif ;
    - dix filtres traduits vers `SearchFilterDto` : `FieldFilters.FromAddress`, `PatientLastName`, `StatusFilters`,
      `DateFilters`, `ContentFilters` (`hasBiology` → `HasBiologyResults`, `abnormalBiology` → `HasAbnormalBiology`) ;
    - jamais `PatientFilters.Ins` ;
  - `MessageFilters` :
    - analyse des filtres et des dates (`yyyy-MM-dd` ou ISO, en UTC) ;
    - un `until` sans heure vaut la fin de la journée ;
    - `since > until` est refusé ;
  - `ToolArgumentException` → code `invalid_argument` (`ToolErrors`), levée dans le gabarit, avant tout appel ;
  - `ToolDescriptions` (post-configure) : les repères `{maxPageSize}`, `{maxSearchResults}` et `{maxBodyLength}` des
    descriptions et des schémas d'entrée sont remplacés par la configuration ;
  - `UseStructuredContent` et `OutputSchemaType` sur les cinq outils de lecture ;
  - `ToolOutputSchemas` (post-configure) : tout `outputSchema` admet l'échec `{ code, message }` (`anyOf` des champs
    requis). Les outils de task-511 en bénéficient aussi ;
  - contrats locaux `ApiSearchFilters` et `ApiUidPage`, route `ToHandlePage` au catalogue ;
  - plan de contrôle : `RECORD_TO_DTO` (six entrées) et `BUILT_ROUTES` (`ToHandlePage`) dans `contract_impact.py`.
- **Tests** : 506 tests api-mcp verts.
  - 18 tests d'intégration sur la vraie pile MCP (api-mail simulé par WireMock), qui lisent le corps envoyé à api-mail
    et le contenu structuré validé contre le schéma publié (NJsonSchema).
  - Mutations M1 à M10 vues rouges.
- **Qualité** : `/sonar` skipped (api-mail non touché) ; passe `/simplify` appliquée.
- **Règle 14** : en-têtes seulement, aucun contenu, rien n'est marqué comme lu ; accès par la garde centrale.
- **Arbitrage humain ouvert (au merge)** :
  - S1 : une date sans heure est lue à minuit UTC, pas à minuit heure de Paris ;
  - S2 : la liste filtrée entre dans l'historique de recherche du médecin dans api-mail.
- **Suggestions ouvertes** :
  - `AdmitFailure` remplacerait un `anyOf` déjà présent à la racine ;
  - `offset` est ignoré sans filtre ;
  - les bornes `[Range]` d'api-mail ne sont pas contrôlées au démarrage.

---

### v0.12 — task-514 : préparer une réponse, préparer un transfert (api-mcp)

- **État** : `done`. PR api-mcp [#11](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/11), label
  `awaiting-human-merge`, **à merger après task-513** (outil `delete_draft`, cible de l'annulation).
  - Approuvée à api-mcp `ad2c097` au premier passage de la revue anticipée, sans reprise.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - `reply_to_message(mailbox, folder, uid, mode, body, includeQuote)` :
    - `mode` `sender` ou `all` ; destinataires tirés de `Reply-To`, sinon de `From`, plus `To`/`Cc` en `all`, la
      boîte elle-même exclue, doublons écartés sans égard à la casse ;
    - objet `RE :` sans doublement, `InReplyTo` = `MessageId`, `References` complétées une fois ;
    - texte d'origine cité (`> `) sous une attribution datée heure de Paris, en texte et en HTML échappé ;
  - `forward_message(mailbox, folder, uid, to, body)` :
    - 1 à 20 adresses valides, dédoublonnées ; objet `TR :` ;
    - bloc « Message transféré » (De, Date, Objet, À) puis le texte d'origine ;
    - pièces jointes reprises **par référence** (`SourceFolderPath`, `SourceUid`, `SourceOccurrence`), résolues par
      api-mail à l'envoi, jamais relues par api-mcp ;
  - les deux outils enregistrent un brouillon (`POST api/v1/mail/drafts`), ne l'envoient jamais, et rendent
    `PreparedDraftView` (`sent: false`, consigne, `undo` → `delete_draft`) ;
  - écriture : non `ReadOnly`, donc scope `mail.write` et niveau `readWrite` exigés par la garde centrale ;
  - refus `patient_recipient` (unifié en `patient_recipient_refused` à la fusion de task-513) dès qu'un destinataire est en `@patient.mssante.fr` (`PatientAddress`, partagé avec
    `DirectoryTools`) ;
  - texte d'origine lu par la route de contenu de l'assistant (trace au nom de la personne), borné à 100 000
    caractères ;
  - contrats locaux `ApiSaveDraft`, `ApiDraftAttachment`, `ApiDraftResult` ; `ApiMailHeader` gagne `ReplyTo` et
    `References` ; `ApiMailClient.GetHeaderAsync` partagé avec `read_message` et `get_thread` ;
  - plan de contrôle : `RECORD_TO_DTO` (trois entrées) et `MCP_POST_CONSTANTS` (`Drafts`) dans `contract_impact.py`,
    avec son test.
- **Décision humaine (2026-12-11)** : la réponse cite **tout** le texte du message d'origine. Ne citer que le message
  d'origine (sans l'historique déjà cité) est reporté à task-488, qui reçoit `api-mcp` dans ses Repos et branchera
  l'outil sur sa route `reply-quote`.
- **Tests** : 604 tests api-mcp verts.
  - 11 tests d'intégration sur la vraie pile MCP (api-mail simulé par WireMock), qui lisent le corps du brouillon
    envoyé à api-mail et le contenu structuré rendu.
  - Tests unitaires de `ReplyDraft` (objets, destinataires, références, citation, HTML) et de `PatientAddress`.
  - Mutations M1 à M12 vues rouges ; test de surface du contrat vu rouge sous deux mutations.
- **Qualité** : `/sonar` skipped (api-mail non touché) ; passe `/simplify` appliquée (`PatientAddress`,
  `GetHeaderAsync`, `ToolViews.Format` réutilisés).
- **Règle 14** : la lecture du texte cité est tracée au nom de la personne ; le brouillon est écrit dans la base de la
  boîte par api-mail, avec ses droits ; accès par la garde centrale.
- **Limite assumée** : `SaveDraftDto` n'a pas de `ForwardedMessageId` : le message d'origine n'est pas marqué
  « transféré » à l'envoi.
- **Suggestions ouvertes** :
  - signaler à l'assistant un texte cité tronqué au-delà de 100 000 caractères ;
  - `reply` à son propre message envoyé rend une erreur trompeuse ;
  - une pièce jointe sans nom bloquerait l'envoi du transfert ;
  - pas de test de bout en bout pour un patient en `Reply-To` ou en `Cc` ;
  - conflits de fusion probables avec task-513.

### v0.13 — task-515 : mettre à la Corbeille, restaurer (api-mcp)

- **État** : `done`. PR api-mcp [#12](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/12), label
  `awaiting-human-merge`.
  - Revue anticipée : passage 1 CHANGES REQUESTED (restauration vers un dossier choisi et son `undo` non prouvés), une
    reprise, passage 2 APPROVED à api-mcp `3e539bb`.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - `delete_messages(mailbox, folder, uids[])` : 1 à 50 uids (`MessageBatch`), `Destructive`, `Idempotent`, non
    `OpenWorld` ; refus `already_in_trash` si `folder` est la Corbeille, sans écriture ;
  - `restore_messages(mailbox, uids[], targetFolder = INBOX)` : non `Destructive` ; destination inconnue → `not_found`,
    destination = Corbeille → `invalid_argument` ;
  - Corbeille reconnue par son **rôle** (`FolderType.Trash`, attribut IMAP `\Trash`), jamais par son nom
    (`ToolViews.IsTrash`, `TrashTools.TrashOf`, dossiers virtuels exclus) ; boîte sans Corbeille → `not_found`, sans
    écriture ;
  - les deux outils passent par `POST api/v1/mail/bulk-actions` (task-448) : `Action` `Trash` (6) ou `Move` (5) avec
    `TargetFolderPath`, items `(FolderPath, Uid)` ; contrats locaux `ApiBulkMailActionRequest`, `ApiBulkMailAction`,
    `ApiMailKey`, `ApiBulkMailActionResult`, `ApiBulkMailActionFailure` ; route ajoutée à la liste blanche ;
  - résultat `TrashResultView` : `done`, `failed` (uid + raison d'api-mail : `not_found`, `already_in_trash`,
    `folder_type_unknown`, `failed`), `undo` (`TrashUndoView` : outil inverse, dossiers, marche à suivre, objet /
    expéditeur / date lus **avant** l'action, nul si rien n'est fait).
- **Écart à la DoD, arbitrage au merge** : la DoD nommait `DELETE api/v1/Mail/folders/{f}/emails/bulk`. Cette route ne
  rend qu'un compte (pas d'échec par message) et efface définitivement depuis la Corbeille ; `bulk-actions` nomme chaque
  échec et refuse elle-même la Corbeille comme source. Aucune des deux ne rend les nouveaux uid : `undo` est toujours
  une marche à suivre.
- **Tests** : 579 tests api-mcp verts.
  - 23 tests Corbeille, dont des tests d'intégration sur la vraie pile MCP (api-mail simulé par WireMock) qui lisent le
    corps envoyé à api-mail et le contenu structuré rendu.
  - Mutations T1 à T12 et M1 à M3 vues rouges.
- **Plan de contrôle** :
  - `contract_impact.py` : surface étendue à l'action groupée, `MCP_POST_CONSTANTS` (`BulkActions`) ; une énumération
    décodée par rang est désormais comparée **valeur par valeur** (un membre à valeur explicite qui change de valeur
    était invisible ; test vu rouge) ;
  - `conventions/csharp.md` : `test-de-rejet-attribuable`, occurrence 2 (tests WireMock dont le refus venait d'un 404
    non simulé).
- **Qualité** : `/sonar` skipped (api-mail non touché) ; passe `/simplify` appliquée (`PrepareAsync` commun,
  `ToolViews.IsTrash`, énumération typée, `UndoTarget`).
- **Règle 14** : chaque message est tracé par api-mail au nom de la personne, « via l'assistant IA ». **Règle 7c.5** :
  aucun effacement définitif possible.
- **Suggestions ouvertes** :
  - message dédié quand la boîte n'a pas de Corbeille (aujourd'hui `not_found` générique) ;
  - `TrashOf` réaplatit une liste déjà plate (coût négligeable) ;
  - réutiliser `WriteResult` / `UndoAction` du socle de task-507 pour `TrashResultView`.

### v0.14 — task-513 : rédiger et envoyer un message (api-mcp)

- **État** : `done`. PR api-mcp [#13](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/13), label
  `awaiting-human-merge`. **À merger avant #11** (task-514, dont l'`undo` désigne `delete_draft`) ; #11 se synchronise
  ensuite (deux `ApiSaveDraft`, aide `PatientAddress`, code de refus d'un patient à unifier : arbitrage humain).
  - Revue anticipée : passage 1 CHANGES REQUESTED (noms affichés perdus, patient gardé non refusé à la modification,
    tests manquants, fenêtre entre relecture et envoi), passage 2 CHANGES REQUESTED (corps de l'envoi non prouvé, né du
    correctif), passage 3 APPROVED à api-mcp `64d6c62`. Deux reprises, aucune récidive.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - six outils (`Tools/DraftTools`) : `create_draft`, `update_draft`, `get_draft`, `list_drafts` (50 au plus, sans
    texte), `delete_draft`, `send_draft`, avec annotations et schémas de sortie ;
  - `Tools/DraftRules` : adresses seules, plafonds (20 / 200 / 20 000), texte → HTML (cinq caractères réservés échappés,
    accents gardés, `<br/>`), signature par défaut entre les marqueurs `<!-- signature -->` de l'application, écho
    (ensemble casse ignorée, objet aux espaces près), adresse de patient ;
  - `send_draft` relit le brouillon, refuse un patient puis un écho différent (`confirmation_mismatch`), et envoie le
    brouillon comparé comme corps de `POST …/send`, qu'api-mail enregistre avant l'envoi ;
  - `update_draft` garde tel quel tout champ absent (noms affichés, cci, pièces jointes avec contenu, fil, drapeaux,
    annule-et-remplace), refuse un brouillon en cours d'envoi (`draft_locked`) ;
  - `ToolErrors` : `draft_not_found` (404 sur une route de brouillon), `patient_recipient_refused` ; `send_uncertain` dit
    « ne pas renvoyer » ;
  - contrats locaux `ApiSaveDraft`, `ApiDraft`, `ApiSignature` ; `GET api/v1/Signature/default` ajoutée à la liste
    blanche.
- **Écart côté api-mail** : l'opposition du patient sort en 409 sans `code`, lue `draft_locked` ; inatteignable (A6).
  Suite proposée : code `PATIENT_OPPOSITION`.
- **Tests** : 625 tests api-mcp verts ; 39 tests d'intégration des brouillons sur la vraie pile MCP (api-mail simulé
  par WireMock), lisant la réponse ou la requête reçue par api-mail ; 33 tests unitaires des règles. 29 cas écrits
  avant le code (tous rouges), mutations M1 à M13 vues rouges.
- **Plan de contrôle** : `contract_impact.py` déclare les contrats des brouillons et de la signature
  (`DRAFT_ROUTES_IF_PRESENT`, plusieurs verbes), `DraftStatusDto` décodé par rang ; `test_mcp_impact.py` gagne
  `skip_unless_mcp_has` : un test qui affirme la surface d'une task en cours se saute dans un couloir qui n'a pas son
  api-mcp (les tests de task-515 échouaient sur `develop` dans tout autre couloir).
- **Qualité** : `/sonar`, `/lint-*` skipped (non touchés) ; passe `/simplify` appliquée (un chemin de signature, une
  règle d'adresse de patient, gabarits de route en constantes).
- **Suggestions ouvertes** : résumé périmé de `ApiMailRoutes.DraftSend` ; `oppositionAcknowledged` non affirmé ; pas de
  test unitaire de `ToApi(adresses, connues)` ; pièces jointes transitant deux fois par la mémoire d'api-mcp.

### v0.15 — task-517 : marquer lu, important, à traiter (api-mcp)

- **État** : `done`. PR api-mcp [#14](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/14), label
  `awaiting-human-merge`.
  - Revue anticipée : passage 1 CHANGES REQUESTED (B1 : les routes `bulk/status/{read|unread|flagged|unflagged}`
    d'api-mail ne tracent pas, règle 14 ; B2 : l'`undo` de `toHandle` incluait les messages déjà à traiter), passage 2
    APPROVED à api-mcp `6524b55`. Une reprise, aucune récidive.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - outil `mark_messages(mailbox, folder, uids[], state)` (`Tools/MarkTools`), non `ReadOnly`, non `Destructive`,
    `Idempotent` ; table `MarkState` (état, opposé, route, prédicat de changement) ;
  - lu / non lu / important / non important par `POST api/v1/mail/bulk-actions` (`MarkRead`, `MarkUnread`, `Flag`,
    `Unflag`), route tracée par api-mail ; « traité » par `PUT …/bulk/status/handled?thread=false` (biologie exclue →
    `pending_biology`, non traité → `cannot_track`) ; « à traiter » par un `PUT` unitaire par uid (404 → `not_found`,
    409 → `cannot_track`) ;
  - en-têtes lus d'abord : uid absent → `not_found` ; `undo` limité aux messages réellement changés, `null` si rien n'a
    changé ;
  - contrats locaux : `ApiMailHeader.Handling`, `ApiMailHandling`, `ApiMailHandlingBulkResult`, quatre rangs de
    `ApiBulkMailAction` ; `ApiMailRoutes.BulkStatus` / `MessageStatus`.
- **Tests** : 739 tests api-mcp verts ; tests d'intégration sur la vraie pile MCP (api-mail simulé par WireMock) pour
  chaque état (route, uids, `done`, `undo` rejoué), échecs partiels, refus avant appel, `write_not_granted` ;
  mutations M1 à M10, puis MB1a, MB1b, MB2, MS1 en reprise, toutes vues rouges.
- **Plan de contrôle** : `contract_impact.py` déclare `ApiMailHandlingBulkResult` et `ApiMailHandling`, et les routes
  de statut (`DRAFT_ROUTES_IF_PRESENT`) ; `test_mcp_impact.py` gagne le test de surface des marques.
- **Qualité** : `/sonar`, `/lint-*` skipped (non touchés).
- **Arbitrage humain ouvert** : l'`undo` de « traité » rejoue « à traiter » plutôt que la route `handled/undo`
  d'api-mail.
- **Constat hors task** : les routes `bulk/status/{read|unread|flagged|unflagged}` d'api-mail, non tracées, sont
  appelées par client-blazor (`MailService`), client-angular (`mss-api.service.ts`, avec `handled`) et client-mobile
  (lu groupé) : trou de traçabilité (règle 14) à traiter par une task api-mail.
- **Suggestions ouvertes** : restreindre la liste blanche aux seules routes de statut tracées, par un test ; un cas
  d'intégration pour `handling: null`.

### v0.16 — task-518 : étiquettes (api-mcp)

- **État** : `done`. PR api-mcp [#15](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/15), label
  `awaiting-human-merge`.
  - Revue anticipée : passage 1 CHANGES REQUESTED (B1 : `tag_name_refused` sans test ; S1 à S5 corrigés dans la même reprise :
    POST vers un message déjà étiqueté, type `CATEGORY`, retrait par le nom, branche 404 morte, codes fictifs dans les
    simulations), passage 2 APPROVED à api-mcp `99d5ed5`. Une reprise, aucune récidive.
  - `contract_impact.py check` : aucun impact sur les trois consommateurs. e2e : skipped, aucune voie touchée.
- **Changement** :
  - outils `list_tags(mailbox)` et `list_messages_by_tag(mailbox, tag, filter, page, limit)` (`ReadOnly`), et
    `tag_messages(mailbox, folder, uids[], tag, action)` (non `ReadOnly`, non `Destructive`, `Idempotent`) dans
    `Tools/TagTools` ;
  - lecture par `GET api/v1/Mail/tags` et `GET api/v1/Mail/tags/emails` (filtre `to-handle` côté api-mail, page à partir de
    1, 404 → `tag_not_found`) ;
  - pose par `POST …/emails/{uid}/tags` (`{ tagName }`, un appel par message, `created` déduit de la liste lue avant ;
    400 → `tag_name_refused`, lot arrêté) ; retrait par `DELETE …/emails/{uid}/tags/{code}` sur les seuls messages qui la
    portent ; le code se calcule comme `TagNameRule.Code` d'api-mail (`TagTools.CodeOf`), et un message qui porte déjà
    l'étiquette n'est pas rappelé ; 500 d'api-mail → `failed` par message ;
  - contrats locaux `ApiTag`, `ApiMailPage`, `ApiAddTagRequest`, `ApiMailHeader.Tags` ; routes `ApiMailRoutes.TagPage`,
    `MessageTags`, `MessageTag` (code échappé) ; aucune route de suppression d'une étiquette de la boîte au catalogue ;
  - passe qualité : `ApiMailClient.GetBatchHeadersAsync` partagé avec `mark_messages`, raisons `not_found` / `failed` et
    descriptions des arguments `folder` / `uids` mises en commun (`WriteFailure`, `MessageBatch`).
- **Tests** : 785 tests api-mcp verts ; `TagToolsTests` (vraie pile MCP, api-mail simulé par WireMock avec des codes
  réels) ; mutations M1 à M8, puis R1 à R5 en reprise, toutes vues rouges.
- **Plan de contrôle** : `contract_impact.py` déclare `ApiTag` → `TagDto`, `ApiMailPage` → `PagedResultDto`,
  `ApiAddTagRequest` → `AddTagRequest` (déclarée dans `MailController` : `missing_from_base` cherche aussi dans les
  contrôleurs) et les quatre routes d'étiquettes ; `test_mcp_impact.py` gagne quatre tests. **Non poussé, relecture
  humaine (règle d'or 7) : à pousser avant le merge de la PR.**
- **Qualité** : `/sonar`, `/lint-*` skipped (non touchés).
- **Suggestions ouvertes** : prouver en intégration la reconnaissance d'une étiquette déjà posée sous une autre casse ;
  README à aligner (`CATEGORY`, POST sauté) ; renommer `…_DeletesTheTagByItsEscapedCode`.

---

### v0.17 — task-526 · Dates RFC 3339 dans les résultats MCP

- [PR api-mcp #16](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/16), commit `4600f34`, revue APPROVED, en attente de recette humaine.
- `Tools/ToolRunner.cs` sérialise chaque date sans fuseau d’api-mail en UTC avec `Z`. Le texte et le résultat structuré proviennent du même JSON. Les 23 schémas de sortie sont inchangés.
- `Infrastructure/McpTestClient.cs` renforce le contrôle NJsonSchema de `date-time`. Les simulations reproduisent les dates sans fuseau. Les tests contrôlent les succès des neuf outils datés ainsi que la création et la modification des brouillons.
- Trois tests d’intégration rouges avant correction, huit rouges par mutation, puis 791/791 verts après restauration. Build sans avertissement. Sonar, lint et parcours clients hors périmètre.
- Recette à faire sur boîte de formation avec Claude Code, en comparant l’heure de Paris avec celle de la messagerie.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle |
|---|---|
| `Authorization/` (`AuthorizationEndpoints`, `StartupInitializer`, `McpClaims`) | Endpoints OAuth en mode passthrough, synchronisation des clients, scopes |
| `Login/` (`CibaLoginService`, `CibaThrottle`, `LoginEndpoints`, `LoginPages`) | Page de connexion, CIBA en arrière-plan, limitation |
| `Proxy/PscProxyClient` | Client de psc-auth-proxy (connect, échange, rafraîchissement) |
| `Grants/` (`DoctorGrantStore`, `DoctorSessionProvider`, `DoctorGrantPurge`, `GrantRetention`) | Sessions des médecins chiffrées, rafraîchissement unique sous verrou, révocation, purge et conservation |
| `ApiMail/` (`ApiMailClient`, `ApiMailRoutes`, `ApiMailContracts`) | Lecture d'api-mail avec les droits du médecin, liste blanche |
| `Tools/` (`MailTools`, `DirectoryTools`, `ToolViews`, `ToolErrors`, `SpecialtyText`) | Outils MCP, projections, messages d'erreur, rapprochement des spécialités |
| `Tools/MessageFilters`, `ToolDescriptions`, `ToolOutputSchemas` | Filtres de lecture traduits vers la recherche d'api-mail, plafonds écrits en chiffres dans les descriptions, schémas de sortie qui admettent l'échec (task-510) |
| `Tools/ReplyTools`, `PatientAddress` | Préparation d'une réponse et d'un transfert en brouillon (citation, destinataires, pièces jointes par référence), refus d'un patient (task-514) |
| `Tools/DraftTools`, `DraftRules` | Rédaction, modification, lecture, suppression et envoi d'un brouillon ; écho de l'accord, refus d'un patient, signature, texte échappé (task-513) |
| `Tools/TagTools`, `Views/TagViews` | Étiquettes : liste, messages d'une étiquette, pose par le nom (création signalée) et retrait par le code, un appel par message, aucune suppression d'une étiquette de la boîte (task-518) |
| `Tools/MarkTools`, `Views/MarkViews` | Marques lu, important, à traiter : action groupée tracée d'api-mail, statut « traité » groupé, « à traiter » message par message, `undo` limité aux messages changés (task-517) |
| `Tools/TrashTools` | Mise à la Corbeille et restauration par l'action groupée d'api-mail, Corbeille reconnue par son rôle, échecs par message, marche à suivre pour défaire (task-515) |
| `Tools/MessageText` | Conversion HTML → texte du corps rendu à l'assistant (AngleSharp, délai d'analyse, texte caché écarté) |
| api-mail `Controllers/V1/AssistantController` | Route de contenu réservée à l'assistant, trace `MailContentViewedByAssistant` |
| api-mail `Assistant/AssistantChannel` | Clé du canal de l'assistant, refus `ASSISTANT_CHANNEL_REFUSED` |
| `Authorization/TokenEndpointBarrier` | `/connect/token` : panne de stockage → `temporarily_unavailable`, jamais 500 |
| `Persistence/` (`McpDbContext`, `AdvisoryLocks`, migrations `InitialCreate`, `GrantRetention`) | OpenIddict, `doctor_grants`, `DataProtectionKeys`, verrous consultatifs PostgreSQL |

---

## Annexe B — Inventaire fonctionnel (2026-12-13)

- Sur les 23 outils, neuf exposent une date dans leur résultat. Le correctif de task-526 conserve les champs et leur type.

- 11 outils MCP : 9 en lecture seule (`read_message` ajouté par task-479 ; `get_thread`, `get_mailbox_overview` par
  task-511 ; `search_directory`, `search_contacts` par task-512) et 2 qui préparent un brouillon sans l'envoyer
  (`reply_to_message`, `forward_message`, task-514 ; 604 tests api-mcp).
- 2 outils d'écriture sur la Corbeille (`delete_messages`, `restore_messages`, task-515) : 1 à 50 messages, aucun
  effacement définitif, 1 route api-mail (`POST api/v1/mail/bulk-actions`) ajoutée à la liste blanche ; 579 tests api-mcp
  sur sa branche.
- 6 outils de brouillon (task-513) : 2 en lecture seule (`get_draft`, `list_drafts`) et 4 d'écriture (`create_draft`,
  `update_draft`, `delete_draft`, `send_draft`, ce dernier seul `OpenWorld`) ; 1 route api-mail ajoutée à la liste
  blanche (`GET api/v1/Signature/default`) ; 625 tests api-mcp sur sa branche.
- 1 outil de marques (`mark_messages`, task-517) : 6 états, 1 à 50 messages, 2 routes de statut api-mail ajoutées à la
  liste blanche ; 739 tests api-mcp sur sa branche.
- 3 outils d'étiquettes (task-518) : 2 en lecture seule (`list_tags`, `list_messages_by_tag`) et 1 d'écriture
  (`tag_messages`, 1 à 50 messages) ; 2 codes d'erreur ajoutés (`tag_not_found`, `tag_name_refused`) ; 785 tests api-mcp
  sur sa branche.
- 8 prompts MCP (task-509).
- Lecture filtrée (task-510) : 4 filtres de liste et une période, 10 filtres de recherche, schémas de sortie qui admettent l'échec ; 506 tests api-mcp.
- Garde d'accès centrale : niveaux `none` / `read` / `readWrite`, scope `mail.write`, 11 codes d'erreur d'outil (task-507) ; 433 tests api-mcp.
- 2 projets api-mcp : serveur et tests ; 325 tests.
- 1 tâche de fond : purge des sessions (task-505).
- 1 route api-mail réservée à l'assistant, 1 action d'audit dédiée.
- Accès de l'assistant (task-508) : 1 flag global, 2 routes `assistant/access`, 1 garde de requête, 4 codes d'erreur 403, 2 migrations api-mail, 1 type d'audit (79), 1 section de Paramètres client-angular.
- 2 moyens de validation : application e-CPS, carte CPS.

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | Contribution | État |
|---|---|---|
| task-478 | Serveur MCP : connexion CIBA e-CPS, serveur d'autorisation, quatre outils de lecture des en-têtes | archived (PR #1 mergée) |
| task-479 | Lecture du contenu d'un message, tracée au nom du médecin, jamais marqué lu (dtos-mss + api-mail + api-mcp) ; RG-E026-05, 06, 08 | archived (PRs dtos-mss #78, api-mail #387, api-mcp #3 mergées) |
| task-505 | Correction des 12 défauts de la recherche de bugs : limite par vraie adresse, rafraîchissement unique, purge des sessions, ordre de pertinence, scopes ; RG-E026-07, 10, 11 | done (PR api-mcp #4) |
| task-496 | Auteur réel (`Sender`) d'un message écrit par un délégataire, présenté à l'assistant (ECO.1.2.10) ; RG-E026-09 | done (PR api-mcp #5) |
| task-509 | Huit prompts MCP du praticien, règles de sûreté communes, garde d'argument | done (PR api-mcp #6) |
| task-507 | Socle de l'écriture : canal `X-Assistant-Channel-Key`, niveau d'accès par boîte, garde centrale, liste blanche de routes, codes d'erreur C5, scope `mail.write` ; à merger avec task-508 | done (PR api-mcp #7, `awaiting-us-completion`) |
| task-508 | Accès de l'assistant : flag `mcp_assistant_access`, réglage personnel par boîte, garde d'api-mail, marqueur du canal au journal, section des Paramètres (dtos-mss + api-mail + client-angular) ; à merger avec task-507 | done (PRs api-mail #395, dtos-mss #81, client-angular 12368) |
| task-511 | Outils `get_thread` et `get_mailbox_overview` (fil en en-têtes borné à 50, compteurs par dossier et de travail) | archived (PR api-mcp #8 mergée) |
| task-512 | Outils `search_directory` et `search_contacts` (trouver un destinataire, sans RPPS, INS ni adresse de patient) | archived (PR api-mcp #10 mergée) |
| task-510 | Lecture filtrée : `filter` / `since` / `until` sur `list_messages` (dont « À traiter »), dix filtres sur `search_messages`, plafonds en chiffres, schémas de sortie qui admettent l'échec | archived (PR api-mcp #9 mergée) |
| task-514 | Outils `reply_to_message` et `forward_message` : brouillon de réponse ou de transfert, texte cité en entier, pièces jointes par référence, refus d'un patient, jamais d'envoi ; à merger après task-513 | archived (PR api-mcp #11 mergée) |
| task-513 | Outils `create_draft`, `update_draft`, `get_draft`, `list_drafts`, `delete_draft`, `send_draft` : tout envoi par un brouillon, écho de l'accord, refus d'un patient, signature, journaux sans contenu ; à merger avant task-514 | archived (PR api-mcp #13 mergée) |
| task-515 | Outils `delete_messages` et `restore_messages` : Corbeille reconnue par son rôle, refus depuis la Corbeille, aucun effacement définitif, échecs par message, marche à suivre pour défaire | archived (PR api-mcp #12 mergée) |
| task-517 | Outil `mark_messages` : lu, non lu, important, non important, à traiter, traité ; marques tracées au nom de la personne, `undo` limité aux messages changés | archived (PR api-mcp #14 mergée) |
| task-518 | Outils `list_tags`, `list_messages_by_tag` et `tag_messages` : étiquettes de la boîte, pose par le nom et retrait par le code, aucune suppression d'une étiquette de la boîte, `undo` limité aux messages changés | done (PR api-mcp #15) |
| task-526 | Dates des messages et brouillons en UTC avec fuseau, validation stricte des réponses MCP | done (PR api-mcp #16) |
