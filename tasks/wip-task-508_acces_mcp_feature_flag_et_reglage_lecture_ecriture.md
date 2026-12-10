# todo-task-508 — Accès par un assistant IA (MCP) : feature flag, réglage de la personne, garde d'api-mail

**Repos**: api-mail, dtos-mss, client-angular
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

## Timings

*(généré par `tools/timing/report.sh --task task-508 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| **Total cycle** | | **31 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
