# todo-task-508 — Accès par un assistant IA (MCP) : feature flag, réglage de la personne, garde d'api-mail

**Repos**: api-mail, dtos-mss, client-angular
**E2E**: bypass — décision humaine du 2026-12-11 (choix 3 à la question de /e2e : voies rouges sur le banc incomplet de forge-2 ; scénario E2E-SETTINGS-008 vert)
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: aucune
**Epic**: E026
**Single frontend**: true

> **Origine.** Demande humaine du 2026-12-10 : « introduire un paramètre supplémentaire pour autoriser dans
> client-angular l'accès via MCP en lecture et écriture, couvert par un feature flag qui, lorsqu'il est désactivé,
> rend impossible l'usage du MCP ».
>
> **Analyse de référence** : `Docs/analyse-mcp-messagerie-ecriture-2026-12.md`. Ses §§ 6 et 7 (contrats C1, C2, C3)
> sont **contractuels**. Toute divergence est un CHANGES REQUESTED.
>
> **Vague 1** : se développe en même temps que task-507 (socle api-mcp) et task-509 (prompts), sans les attendre.
> **Se merge avec task-507** (règle 11). Seule task du lot qui porte `dtos-mss`.
>
> **client-mobile** n'est pas listé : le réglage n'existe que dans client-angular (demande humaine), et il est rangé
> à part des autres réglages (règle 6). Un enregistrement des Paramètres depuis le mobile ne peut donc pas l'écraser.

## Objectif

Chaque personne décide, pour chaque boîte qu'elle utilise, si un assistant IA peut y accéder, et comment :
désactivé, lecture seule, ou lecture et écriture. La plateforme peut couper tout accès par un assistant d'un seul
geste. api-mail fait respecter ce choix sur chaque requête de l'assistant, quoi que fasse le serveur MCP, et le
journal de la boîte dit quels actes ont été faits via l'assistant.

## Décisions prises par défaut (analyse § 9, à confirmer par l'humain avant `/start`)

- **A1** : le réglage vaut « Désactivé » par défaut.
- **A2** : il appartient à la personne et vaut pour une boîte. Le délégataire règle son propre accès, pas celui du
  titulaire.
- **A10** : le flag s'évalue globalement, comme interrupteur général.

## Règles métier

1. **Feature flag `mcp_assistant_access`** (Flagsmith, global, **défaut à froid : désactivé**). Coupé :
   - le réglage est **masqué** dans les Paramètres ;
   - toute requête du canal de l'assistant est refusée (403 `ASSISTANT_DISABLED`), sauf la lecture du niveau
     d'accès (C2) qui rend `enabled: false` ;
   - l'application n'est en rien affectée.
2. **Réglage « Assistant IA (MCP) »** dans les Paramètres de la messagerie (client-angular). Trois choix :
   - **Désactivé** : aucun assistant n'accède à cette boîte en votre nom ;
   - **Lecture seule** : l'assistant peut lister, rechercher et lire, sans rien modifier ;
   - **Lecture et écriture** : il peut aussi préparer et envoyer des messages, supprimer (vers la Corbeille),
     déplacer, marquer et étiqueter. Votre client IA vous demande votre accord à chaque action.

   Un texte rappelle que les actes de l'assistant sont tracés à votre nom, avec la mention « via l'assistant IA ».
3. **Le réglage est à la personne, pour la boîte courante** (règle 14). Il est lu par
   `GET api/v1/assistant/access` (C2) et modifié par `PUT api/v1/assistant/access` (`{ "level": "readWrite" }`).
4. **L'assistant ne peut jamais changer son propre accès.** `PUT api/v1/assistant/access` présenté avec la clé du
   canal est refusé (403 `ASSISTANT_CHANNEL_REFUSED`).
5. **La garde d'api-mail fait foi** (C3). Pour toute requête qui présente une clé de canal valide, une fois la boîte
   rattachée et le verdict de l'opérateur rendu :
   - flag coupé → 403 `ASSISTANT_DISABLED` ;
   - réglage `none` → 403 `ASSISTANT_ACCESS_NOT_GRANTED` ;
   - écriture (verbe autre que `GET`/`HEAD`, hors `POST api/v1/Search/semantic|keys|patient`) avec un réglage
     `read` → 403 `ASSISTANT_WRITE_NOT_GRANTED`.

   Les routes sans boîte (`[MailboxNotRequired]`) ne vérifient que le flag. La route de contenu existante
   (`api/v1/Assistant/folders/{f}/emails/{uid}/content`, task-479) est gardée comme les autres. Les erreurs
   sortent en `ProblemDetails` (règle 12).
6. **Changer les autres réglages ne touche jamais celui-ci.** Il est rangé hors de `UserSettingsDto`, que
   `POST api/v1/Settings` remplace en entier depuis chaque client.
7. **Tout acte via l'assistant est marqué comme tel dans le journal** (règle 14, PGSSI-S). Toute trace écrite pendant
   une requête du canal porte la mention du canal, quel que soit son type (`MailSend`, `MailDelete`, `MailMove`,
   `DraftSave`…). L'auteur reste la personne réelle. Le journal de client-angular affiche « via l'assistant IA »
   sur ces lignes.
8. **Changer le réglage est un acte tracé** : un nouveau type `AssistantAccessChanged`, avec l'ancien et le nouveau
   niveau, au nom de la personne, famille `HealthDataAccess`.

## Definition of Done

- [ ] Build et tests verts : `api-mail`, `dtos-mss` (build), `client-angular` (`npm run build`, `npm test`)
- [ ] Flag déclaré selon la convention d'api-mail : constante, `All`, défaut à froid **false**, description, et
      graine de développement et d'e2e **active** (`FlagsmithSeeder`) *(règle 1)*
- [ ] Test d'intégration de bout en bout (vraie pile, vraie base, vrai `AuditService`) : flag coupé →
      `GET api/v1/assistant/access` rend `enabled: false` ; une requête de dossier **avec** la clé du canal rend 403
      `ASSISTANT_DISABLED` ; la même requête **sans** la clé (application) rend 200. Vu rouge (règle 1b) *(règle 1)*
- [ ] Test d'intégration **à deux personnes sur la même boîte** (règle 14) : le titulaire règle `readWrite`, le
      délégataire laisse `none`.
  - Le délégataire, via le canal, rend 403 `ASSISTANT_ACCESS_NOT_GRANTED`.
  - Le titulaire, via le canal, déplace un message (`PUT …/move`) : 200.
  - La trace `MailMove` porte le titulaire comme auteur (RPPS, nom, rôle) **et** le marqueur du canal.
  - Le même geste fait par l'application ne porte pas le marqueur.

  Vu rouge *(règles 2, 5, 7)*
- [ ] Test d'intégration : réglage `read` → `DELETE …/emails/{uid}` via le canal rend 403
      `ASSISTANT_WRITE_NOT_GRANTED` et le message est toujours dans son dossier ; `POST api/v1/Search/semantic` via
      le canal rend 200. Vu rouge *(règle 5)*
- [ ] Test d'intégration de `PUT api/v1/assistant/access` : depuis l'application, le niveau change et
      `GET` le relit ; via le canal, 403 et le niveau reste inchangé ; la trace `AssistantAccessChanged` porte les
      deux niveaux et l'auteur. Vu rouge *(règles 3, 4, 8)*
- [ ] Test d'intégration : `POST api/v1/Settings` avec un `UserSettingsDto` complet laisse le niveau `readWrite`
      inchangé. Vu rouge *(règle 6)*
- [ ] Test d'intégration : la route de contenu de l'assistant (task-479) rend 403 `ASSISTANT_ACCESS_NOT_GRANTED`
      avec un réglage `none`, et 200 avec `read` *(règle 5)*
- [ ] `GET api/v1/assistant/access` rend `level` sous forme de **chaîne** (`"none"`, `"read"`, `"readWrite"`), lu
      dans la réponse réelle (contrat C2)
- [ ] Tests unitaires : le classement lecture / écriture des requêtes (verbes, les trois recherches en `POST`) ; la
      valeur par défaut `none`
- [ ] Toute migration de schéma relue (règle 7c) : aucune opération fantôme, aucune suppression de données ;
      `has-pending-model-changes` propre
- [ ] client-angular, section « Assistant IA (MCP) » des Paramètres :
  - trois choix en boutons radio, enregistrés aussitôt (`PUT`), erreur d'enregistrement affichée ;
  - `data-testid` : `settings-assistant-access`, `-none`, `-read`, `-read-write`, `-save-error` ;
  - masquée quand le flag est coupé **ou** illisible (fermée par défaut, comme `ai_text_correction`) ;
  - textes en français dans le gabarit (convention du module) ;
  - tests Vitest du rendu, du choix, de l'erreur et du masquage.
- [ ] client-angular, journal de la boîte : « via l'assistant IA » affiché sur les lignes marquées, et le libellé
      du nouveau type `AssistantAccessChanged` (test Vitest du modèle d'audit)
- [ ] Scénario **E2E-SETTINGS-008** v1 ajouté dans `Api/Mail/e2e/scenarios.yml` (`clients: { mobile:
      non-applicable, angular: requis }`, raison : l'écran Paramètres de l'assistant n'existe que dans
      client-angular, décision humaine du 2026-12-10), et implémenté dans la suite Angular : choisir « Lecture et
      écriture », recharger, retrouver le choix
- [ ] `contract_impact.py check` : aucun champ retiré ni changé pour api-mcp, client-mobile et client-angular (seuls
      des ajouts)
- [ ] Aucune donnée de santé en clair dans les journaux ajoutés

## Manual Test Plan

1. api-mail par son AppHost (Flagsmith local), client-angular : `cd Client/Angular/front && npm start`, ouvrir la
   messagerie, puis « Paramètres ».
2. Flag `mcp_assistant_access` coupé dans Flagsmith : la section « Assistant IA (MCP) » n'apparaît pas.
3. Flag actif : la section apparaît sur « Désactivé ». Choisir « Lecture et écriture », recharger la page : le
   choix est conservé.
4. Changer un autre réglage (vue par défaut, par exemple) depuis l'application mobile, puis revenir : le choix de
   l'assistant n'a pas bougé.
5. Ouvrir le journal de la boîte : une ligne « Accès de l'assistant IA modifié » donne l'ancien et le nouveau
   niveau, à votre nom.
6. Avec task-507 sur sa branche : depuis l'assistant, lister les dossiers (réglage « Lecture seule ») ; puis
   repasser sur « Désactivé » et redemander : refus dans la minute.
7. Se connecter avec un compte délégataire sur la même boîte : sa section est sur « Désactivé », quel que soit le
   choix du titulaire.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — gouvernance de l'accès MCP à la messagerie
- **Vague Ségur** : hors Ségur — même raison
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : inchangée (PSC / e-CPS). Le réglage se change dans l'application authentifiée,
  **jamais** par l'assistant (règle 4)
- **Habilitations** : la règle 14 est inchangée. S'y ajoute une autorisation propre à la personne, par boîte. Le
  délégataire et le membre décident de leur seul accès
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** :
  - nouvel évènement `AssistantAccessChanged` (ancien et nouveau niveau, auteur réel, boîte, instant) ;
  - marqueur « via l'assistant IA » sur tout acte fait par le canal ;
  - famille `HealthDataAccess`, conservation 3 653 jours ;
  - lecture du journal : toute personne rattachée à la boîte (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — environnement HDS de la plateforme. Le flag reste coupé en production jusqu'à
  l'arbitrage DPO / RSSI (EPIC E026, § 7)
- **AIPD / impact RGPD** : à mettre à jour — nouvelle finalité « action par un assistant IA au nom du
  professionnel », sur autorisation explicite et révocable de la personne (protection par défaut : désactivé)

## Notes techniques (orientations pour /develop, non contractuelles)

- Garde : dans `UserContextEnricherMiddleware`, juste après `ApplyAttachmentAsync`, là où la personne, le rôle et
  la boîte sont connus. Vérifier `AssistantChannel.IsPresentedBy`, puis le flag (`IsEnabledAsync`), puis le niveau.
  Les routes `[MailboxNotRequired]` passent par le seul contrôle du flag.
- Stockage du niveau : hors du JSON de `UserSettings` (règle 6), par exemple une table ou une colonne dédiée, clé
  personne, dans la base de la boîte. Cache Redis court, invalidé à l'écriture.
- Marqueur de canal : un champ de la trace (`Channel` ou équivalent), posé dans le contexte de la requête par la
  garde, et lu par `AuditService.Trace`. Un seul point de pose couvre ainsi les traces `[Audited]` et
  `[TracedInCode]`. `MailContentViewedByAssistant` (78) est conservé.
- `AssistantAccessLevel` (`None`, `Read`, `ReadWrite`) et le DTO du niveau dans `dtos-mss`. La sortie de C2 est
  forcée en chaîne camelCase (`JsonStringEnumConverter` sur la propriété).
- client-angular : copier le groupe radio `listMarker` (`mss-settings.component.html:227-262`) et la lecture fermée
  du flag de `mail-compose.component.ts:580-588`. Le `setup()` des trois specs des Paramètres est à compléter (le
  nouveau service ou les nouvelles méthodes d'API).

## Branches
- `api-mail` (pushed) : feat/task-508-acces-mcp-feature-flag-et-reglage — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-508-acces-mcp-feature-flag-et-reglage
- `dtos-mss` (pushed) : feat/task-508-acces-mcp-feature-flag-et-reglage — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/task-508-acces-mcp-feature-flag-et-reglage
- `client-angular` (pushed, TFS) : feat/task-508-acces-mcp-feature-flag-et-reglage — depuis feature/nova-mss-weda-integration

## Develop log

**Dépôts touchés** : `dtos-mss` (`7a06531`, paquet **658.0.0** publié par la CI, non soumis à la passe qualité), `api-mail` (`cd4b0733` feature, `01f67575` passe `/simplify`, Dtos bumpé 654 → 658 ; le lock de l'AppHost n'est pas commité, Linux y change le RID), `client-angular` (`b75fa112`, branche tirée de `feature/nova-mss-weda-integration`). `client-blazor` non touché (hors task), donc pas de bump. `client-mobile` non touché.

**Écart assumé au contrat C2** : `GET api/v1/assistant/access` n'exige plus la clé du canal. L'application lit son propre réglage par la même route, et ne détient jamais la clé (secret du serveur MCP). La clé reste acceptée, api-mcp n'est pas touché ; la route ne livre qu'un réglage de la personne et l'état d'un flag. Prouvé par `TheAccessLevel_IsReadAsAString…` (rouge si la clé redevient obligatoire, mutation m8). **À trancher à la revue / au HAG** (la spec disait « clé du canal obligatoire »).

**Preuves rouges (règle 1b), api-mail** : sept tests d'intégration (`FolderOperationsEndToEndTests.AssistantAccess.cs`), chacun vu rouge par mutation puis restauré :
- m1 flag non contrôlé → `TheFlagOff_…` rouge ; m2 niveau « aucun » ignoré → `TheContentRouteOfTheAssistant…`, `TwoPeopleOnTheSameMailbox…` rouges ;
- m3 écriture tolérée en lecture seule → `AReadOnlySetting…` ; m4 `Channel = null` → `TwoPeopleOnTheSameMailbox…` ;
- m5 refus du canal sur `PUT` retiré → `ChangingTheSetting…` ; m6 niveau toujours nul → trois tests ; m7 enregistrement des autres réglages qui efface la ligne → `SavingTheOtherSettings…` ;
- m8 clé du canal exigée sur `GET` → `TheAccessLevel_IsReadAsAString…`.

**Preuves rouges, client-angular** (7 mutations, fichiers restaurés) : a1 section toujours visible → 3 tests « masque la section » ; a2 flag ignoré → « flag éteint » ; a3 choix d'avant non rendu à l'échec → 2 tests ; a4 pas de `PUT` → 3 tests ; a5 niveau déjà choisi réenregistré → « ne réenregistre pas » ; a6 mention « via l'assistant IA » retirée → test du journal ; a7 libellé d'`AssistantAccessChanged` → `audit.model.spec`.

**Validations** :
- api-mail : build 0 erreur ; suite complète rejouée après la passe qualité : domain 388, infrastructure 756, api 1436 verts. Échecs **non liés au diff** : `MdnServiceTests` (CRLF, fichier non touché), 8 tests d'intégration d'environnement (pgvector 3 ≠ 1536 ×4, TLS/GreenMail ×4) et `Le_maintien_des_partitions…` (rouge dans la suite, vert seul : ordre d'exécution, base partagée). Non vérifiés sur `develop`. **Marqueur vert non posé pour api-mail** : `/review` rejouera.
- client-angular : `npm run build` vert, `npm test` vert (mss-lib 2555 tests, 12 tâches), `npx eslint` sur les fichiers touchés : 0 erreur. **Vert marqué** (`b75fa112`).
- Scénario `E2E-SETTINGS-008` v1 écrit au catalogue (`mobile: non-applicable`, `angular: requis`) et dans la suite Angular (type-check vert) ; il sera joué par `/e2e`.
- Migrations (règle 7c) relues : `AddAssistantAccess` et `AddAuditChannel` n'ajoutent qu'une table et une colonne, aucune suppression, aucune opération fantôme.
- `contract_impact.py check` : api-mcp, client-mobile, client-angular **aucun impact** (ajouts seuls), après correction de l'outil (voir Amélioration continue).
- Aucune donnée de santé dans les nouveaux journaux ; le chemin passe par `SanitizePath`.

**Passe qualité `/simplify`** : api-mail, un cleanup appliqué (service d'accès résolu seulement pour une requête du canal). Écartés : refactor par attribut `[AssistantReadOnly]` (change le mécanisme, hors diff), constructeurs d'exception inutilisés, clé de cache sans `userId` (règle 14). client-angular : aucune simplification.

**Amélioration continue** :
- `Tools/contracts/contract_impact.py` : deux faux positifs levés, avec tests rouges (membre ajouté en fin d'énumération ou sentinelle négative `Unknown = -1` ; jeton JSON dans un fichier neuf). **Changement du plan de contrôle : à relire par l'humain avant push (règle d'or 7)**.
- `conventions/csharp.md` : S125 (45), catalogue d'erreurs (2), et trois entrées neuves (flag ajouté → trois contrôles de la suite complète, dépendance de contrôleur → harnais d'intégration, SQL brut et `DateTime`).

**Serena** : indisponible (non utilisé), repli `git grep`.

**Suite** : `/review task-508 --code`.

### Reprise 1 (corrige le passage 1 de `/review --code`)

**Commits** : `api-mail` `0329bd0b`, `client-angular` `2642f5c9` (`dtos-mss` inchangé).

- **B1** (écritures sans boîte) : la garde classe la requête avant de regarder la boîte ; une écriture via le canal sur une route `[MailboxNotRequired]` rend 403 `ASSISTANT_WRITE_NOT_GRANTED`. Test d'intégration `ARouteWithoutMailbox_RefusesAWriteThroughTheChannel_WhateverTheLevel` (niveaux lecture et lecture-écriture, sur `POST Sync/logout`, seule route sans boîte et sans `[Authorize]` que le harnais atteigne ; le détachement `DELETE Account/mailboxes/{id}` suit la même branche). **Vu rouge** : rouge sur le code d'avant (la requête atteint le contrôleur), puis mutation (refus retiré) rouge, vert après correctif.
- **B2** (ordre de la garde) : `AssistantGuardPipelineTests` lit `Program.cs` (la garde après `UseAuthentication`, `UseAuthorization` et l'enrichisseur, avant `MapControllers`). **Vu rouge** : garde déplacée avant l'enrichisseur, test rouge, fichier restauré.
- **S3** (course au double-clic, Angular) : `Subject` + `concatMap`, écran qui suit le dernier choix et ne revient en arrière que sans enregistrement en attente, vers le dernier niveau confirmé. Deux tests Vitest (double clic dont le premier `PUT` échoue ; dernier `PUT` en échec). **Vu rouge** sur le code d'avant ; mutations `mergeMap` et restauration sans garde de file rouges, restaurées.
- **S5** (migration) : `AddAssistantAccessMigrationTests` rejoue le coureur FluentMigrator (la fixture construit sa base par `EnsureCreated`, le SQL de `Up()` n'y passait jamais). **Vu rouge** : défaut de colonne changé en `2`. La colonne d'audit `channel` était déjà jouée : le journal des tests d'intégration passe par `TenantRegistryMigrator.EnsureUpToDate`.
- **S4** : libellé « Désactivé » (composant, scénario `E2E-SETTINGS-008`, spec e2e), vérifié par le spec.

**Validations de la reprise** : api-mail, `api.tests` 1437 verts, `application.tests` 4482 verts (un échec `MdnServiceTests`, CRLF sous Linux, fichier non touché), tests d'intégration ciblés (`FolderOperationsEndToEndTests`, migration) verts ; un échec `Le_maintien_des_partitions…` (ordre d'exécution de sa classe, vert seul, test sans lien avec le diff). La suite complète d'api-mail n'est pas rejouée (22 min, 8 échecs d'environnement) : **pas de marqueur vert pour api-mail**. client-angular : build 0, tests (mss-lib), ESLint 0 erreur, **vert marqué** (`2642f5c9`). Mécaniques §Q 2b : rien. Passe `/simplify` non rejouée (diff de reprise de 130 lignes, relu à la main). Serena : indisponible, repli `git grep`.

**Amélioration continue** : `conventions/csharp.md` (garde-route-sans-boite-ecriture) et `conventions/angular.md` (enregistrement-immediat-serialise).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Serena : indisponible (outils non chargés chez le relecteur), repli `git grep`. Relecteur indépendant (sous-agent), code seul.

**Contrat (4c)** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (ajouts seuls, après correction de l'outil).
**Règle 1b (4a)** : les huit comportements de la DoD ont leur test d'intégration (vraie pile HTTP, vrai PostgreSQL, vrai `AuditService`), lus dans la réponse réelle, avec preuve par mutation m1–m8 au `## Develop log`. Seul manque : l'ordre réel de la garde dans `Program.cs` (B2).
**Scénario (4b, clause DoD)** : `E2E-SETTINGS-008` v1 au catalogue, implémenté dans la suite Angular.
**Écart C2** (clé du canal facultative sur `GET access`) : justifié (le client Angular ne détient jamais la clé, la route ne livre que le flag et le niveau de l'appelant). Non bloquant, à confirmer au HAG.

#### À corriger par la reprise
- **B1** — `AssistantAccessGuardMiddleware.cs:57-60` : une route `[MailboxNotRequired]` ne vérifie que le flag. Avec le flag actif et le niveau `none` ou `read`, une requête portant la clé du canal peut `DELETE api/v1/Account/mailboxes/{id}`, `POST …/mailboxes` (rattachement, règle 14), `PUT …/default`, `POST …/reauthenticate`. Cela contredit « lecture seule : sans rien modifier ». Correctif : sur une route sans boîte, une **écriture** (`AssistantAccessRule.IsWrite`) via le canal est refusée en 403 `ASSISTANT_WRITE_NOT_GRANTED` (plus strict que le texte de la task, sans lui retirer son sens : aucun niveau n'existe sans boîte). Test d'intégration sur `DELETE api/v1/Account/mailboxes/{id}` avec la clé et le niveau `read`, vu rouge (règle 1b).
- **B2** — l'ordre de la garde n'est prouvé que sur un faux principal (`UseCaseHttpHost.cs:191-202`) : aucun test ne couvre l'ordre réel. Correctif : un test d'architecture sur la source de `Program.cs` (la garde après `UseAuthentication`, `UseAuthorization` et `UserContextEnricherMiddleware`, avant `MapControllers`), sur le modèle de `SqlCallSiteMiddlewareTests.cs:96`, vu rouge par déplacement.
- **S3 (défaut réel)** — `mss-settings.component.ts` `onAssistantAccessChanged` : pas de sérialisation des `PUT`. A → B → C rapidement : si le `PUT` de B échoue après le choix de C, l'erreur restaure A alors que C est enregistré ; des réponses dans le désordre laissent le serveur sur B et l'écran sur C. Correctif : `concatMap` sur les `PUT` et restauration de la dernière valeur confirmée par le serveur ; test Vitest du double-clic vu rouge.
- **S5 (défaut réel)** — aucun test n'exécute `AddAssistantAccessMigration` ni `AddAuditChannel` (modèle de `AddSystemTagsMigrationTests.cs`) : le SQL de `Up()` n'est jamais joué. Correctif : un test par migration (table / colonne créée, `Down` symétrique), vu rouge.
- **S4** — libellé « Aucun accès » alors que la task dit « Désactivé » : aligner le libellé (le `data-testid` `-none` ne change pas) et la description du scénario `E2E-SETTINGS-008`.

#### Arbitrage humain
- **Libellés de la section** : la task cite « Désactivé » ; la reprise l'applique. À confirmer au HAG si une autre formulation est préférée.
- **Actes système dans une requête du canal** (`AuditService.cs:108`) : ils portent `channel = assistant` tout en restant `IsSystemAct = true` (« Système via l'assistant IA »). Conforme à la règle 7 de la task (toute trace écrite pendant une requête du canal) ; recommandation de la forge : garder.
- **Écart C2** ci-dessus.

#### Suggestions non retenues (justifiées)
- S7 (`GetCurrentUserIdAsync` sans sujet) : n'arrive qu'avec le contournement de test, hors périmètre de la task.
- S8 (`SanitizePath` dans la garde) : exigé par `SensitiveLogTemplateScanTests`.
- S9 (`takeUntilDestroyed` sur le `PUT`) : même motif que les autres réglages.

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

Relecteur : `reviewer` (Opus 5.5), reprise relue en premier. Serena : utilisé (4 recherches, api-mail) ; repli `git grep` pour api-mcp, sans serveur Serena.
**Approved at** : `api-mail` `0329bd0b`, `client-angular` `2642f5c9`, `dtos-mss` `7a06531`.

**Contrat (4c)** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
**Constats du passage 1** : B1, B2, S3, S4 et S5 vérifiés corrigés dans le code, aucun revenu. Aucun bloquant nouveau : la garde ne touche que les requêtes authentifiées portant une clé de canal valide ; aucune route que le canal appelle (liste blanche d'api-mcp : lectures seules) n'est cassée ; `PUT access` reste exempté (refus `ASSISTANT_CHANNEL_REFUSED`).
**Règle 1b** : les huit comportements de la DoD gardent leur test d'intégration et leur preuve par mutation ; B1 s'y ajoute (`ARouteWithoutMailbox_…`, vu rouge).

#### Suggestions (non bloquantes)
- Le commentaire XML de la garde dit encore « route sans boîte : le seul contrôle du flag » (à aligner avec le code).
- **Écart au texte de la task à confirmer au HAG** : la règle 5 dit « les routes sans boîte ne vérifient que le flag » ; la garde refuse désormais aussi leurs écritures (aucun niveau n'existe sans boîte). Plus strict, sans effet sur les routes que le canal appelle.
- Si une route sans boîte entre un jour au catalogue d'api-mcp, `ASSISTANT_WRITE_NOT_GRANTED` serait traduit « lecture seule sur cette boîte » (message trompeur) : prévoir un code dédié à ce moment-là.

#### Arbitrage humain (reporté au HAG)
- Écart C2 (clé du canal facultative sur `GET access`) ; actes système marqués `channel = assistant` dans une requête du canal (recommandation : garder) ; écart à la règle 5 ci-dessus.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/395 [awaiting-human-merge]
- `dtos-mss` : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/81 [awaiting-human-merge]
- `client-angular` (Azure DevOps, cible feature/nova-mss-weda-integration) : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12368 [awaiting-human-merge]
Ordre de merge (règle 11, US complète) : dtos-mss, api-mail, puis client-angular.

### Passage final (validation finale)
Build api-mail 0 erreur ; suites domain/infrastructure/api vertes ; application 1 échec (MDN CRLF, aussi sur develop) ; intégration 7 échecs d'environnement ou dépendants de l'ordre, comparés à une suite complète de `develop` (6 échecs, mêmes familles). `e2e` : bypass humain. Arbitrages C2, actes système et écriture sans boîte tranchés par l'humain (2026-12-11).

## Sonar log

**Sonar : joué** (SonarQube 26.12 community, instance locale du couloir forge-2, installée pour l'occasion par `Tools/sonar/setup.sh`). 2 analyses complètes d'api-mail (branche `feat/task-508-…`, build Release + 5 projets de tests sous OpenCover).

| KPI | Valeur |
|---|---|
| Quality Gate | **OK** (new_coverage 100 %, new_duplicated_lines_density 0 %, aucune condition rouge) |
| Issues ouvertes sur les fichiers touchés par la task | **0** (1 trouvée à l'analyse 1 : S6932 `AssistantController.GetAccessAsync`, corrigée) |
| Couverture globale | 97,4 % |
| Bugs / vulnérabilités / code smells | 11 / 4 / 9 (tous antérieurs à la task : S8949, S3981, scripts python et k6 de tests ; Phase 2 non jouée) |
| Hotspots | 0 · Dette A · Fiabilité C · Sécurité D (héritées du legacy) |

**Pas de baseline** : première analyse du projet sur ce serveur. Période de nouveau code réglée sur 1 jour (`NUMBER_OF_DAYS`, API `new_code_periods/set`) : approximation, elle inclut les commits de `develop` des dernières 24 h. Les KPI « baseline → final » ne sont donc pas disponibles pour cette task.

**Itération 1** (commit `1f79d63b`) : S6932 → `[FromHeader(Name = "Client-Email")]` à la place de `Request.Headers` ; tests ajoutés pour les lignes neuves non couvertes (refus 400 d'un niveau inconnu ou d'un corps nul, vu rouge par mutation ; constructeurs des trois exceptions de la garde).

**Suite de tests (tous échecs hors du diff, aucun marqueur vert posé)** : application 1 (`MdnServiceTests…IdentifiesTheReaderByAddress`, CRLF sous Linux) ; intégration 9 en fin d'analyse 2 : pgvector ×4 (dimension 3≠1536), TLS ×1, partitions ×1 (dépend de l'ordre) et 3 tests IMAP/SMTP (`Bench_…`, `TwoPractitioners_…`, `TwoSends…`) qui échouent sur `SMTP … SSL/TLS` dans la suite complète et **passent isolés** (3/3). `/review` rejouera la suite.

**Serveur Sonar** : compose adapté dans `Tools/sonar/`, image épinglée 26.12.0.136340-community (le scanner .NET 12 refuse la 9.9 LTS), `sonar.login` → `sonar.token` dans `agents/sonar.md`.

## Lint log

**/lint-angular** (client-angular) : `nx affected -t lint --projects=tag:scope:mss` contre `origin/feature/nova-mss-weda-integration` → 4 tâches, **0 erreur**, rien à corriger, aucun commit. Build et suite déjà verts sur ce code exact (marqueur vert `develop` à `2642f5c9`, arbre inchangé).

## Lint mobile log

- skipped — client-mobile non touché (Repos : api-mail, dtos-mss, client-angular ; `contract_impact.py` : aucun impact sur client-mobile).

## E2E log

**E2E : non joué — bypass demandé par l'humain** (2026-12-11). Aucune voie rejouée dans le cycle final, aucune parité recontrôlée : la non-régression fonctionnelle n'est **pas** prouvée pour cette task.

Contexte, pour le test manuel : un essai complet sur forge-2 (banc incomplet : clés d'embeddings factices, Chromium de Playwright) a donné mobile 89 verts / 2 rouges, Angular 103 verts / 2 flaky / 11 rouges, **parité verte** sur les deux voies. `E2E-SETTINGS-008` (scénario de la task) est **vert**. Les rouges sont 12 tests de recherche (`POST /search/semantic` ≠ 200) et 1 test « À traiter par » (cause non établie, non rejoué isolément), aucun sur les réglages ni l'audit. Détail : `questions/task-508.md`.

## Timings

*(généré par `tools/timing/report.sh --task task-508 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| /develop | ok | 23 min 35 s | 12 (3 min 50 s) | 17 (1 h 15 min) | — | api-mail 10B/13T, client-angular 2B/4T |
| /review-code | ok | 3 min 33 s | — | — | — | — |
| /sonar | ok | 1 h 16 min | 2 (2 min 24 s) | 10 (56 min 10 s) | — | 1 itération(s), api-mail 2B/10T |
| /lint-angular | ok | 57 s | — | — | — | — |
| /lint-mobile | skipped | 0.3 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.4 s | — | — | — | e2e ×20 (3 h 51 min), bypass humain (--no-e2e) |
| /review | ok | 57 min 26 s | 1 (1 min 18 s) | 5 (27 min 19 s) | — | api-mail 1B/5T |
| /tech-writer | ok | 52 s | — | — | — | — |
| **Total cycle** | | **2 h 43 min** | **15 (7 min 33 s)** | **32 (2 h 39 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : nuget-wait ×1 (32 s), restore ×3 (3 min 07 s)

## Merged
Merge humain (HAG) déclenché par `/merge task-508 --i-tested` le 2026-12-11, squash, ordre dtos-mss → api-mail → client-angular.
- `dtos-mss` : `73332f7d` (PR #81), CI `develop` : success
- `api-mail` : `46463f4b` (PR #395), CI `develop` : success (build + publish) — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/48805935379
- `client-angular` : PR 12368 complétée (squash) dans `feature/nova-mss-weda-integration`, `8a0b1169`
Branches `feat/task-508-…` supprimées (distante et locale) sur les trois dépôts.
Hors task : l'écart de `Tools/azdo/pr.py` (labels lus par l'endpoint dédié) reste à relire par l'humain avant push.
