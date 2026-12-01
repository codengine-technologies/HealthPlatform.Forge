# todo-task-502.md — Flagsmith : chaque flag dit ce qu'il active

**Repos**: api-mail
**Dependencies**: aucune

> **Origine.** Demande humaine du 2026-11-29 : « lorsque tu crées les flags dans Flagsmith, as-tu la possibilité
> d'injecter à quoi correspond le flag afin de bien comprendre ce qu'il active/désactive ? », puis « oui » à la
> rédaction de cette US.
>
> **Un seul dépôt, justifié** : le changement porte sur le seeder de l'AppHost et sur les constantes de flags
> d'`Application`, tous deux dans `api-mail`. Aucun contrat d'API ne change, aucun client n'est touché.
>
> **Mise à jour du 2026-12-01** (demande humaine, avant `/start`) : le code a bougé depuis la rédaction. Un 16e flag,
> `dashboard_widget_unassigned`, est né avec task-499 et a changé de sens avec task-503 ; la colonne « Où » est
> corrigée sur 8 lignes après relecture des trois clients ; les numéros de ligne du seeder sont remis à jour.

## Objectif

Dans l'interface Flagsmith, chaque flag de la messagerie porte une **description en français** qui dit :

- ce qu'il active ou désactive, en langage d'exploitant ;
- où ça se voit : weda2, mobile, backend seul ;
- son **repli de démarrage à froid** : ce que fait l'application quand Flagsmith n'a jamais répondu (« visible » pour
  les tuiles, « éteint » pour l'IA et Weda).

La description a **une seule source**, dans le code, à côté des constantes et de la politique de repli. Le seeder la
pose à la création et la remet à jour sur les flags qui existent déjà. Pour la recette et la production, où les flags
sont créés à la main, la même liste est lisible dans un document destiné à l'exploitant.

### Ce qui est établi

Lecture du code au 2026-12-01 (api-mail `8ec25222`) :

- **Le seeder n'envoie aucune description.** `FlagsmithSeeder.EnsureFeatureFlagsExistAsync`
  (`Api/Mail/src/AppHost/FlagsmithSeeder.cs`, l. 498-499) crée chaque flag avec
  `{ name, default_enabled = true, type = "FLAG" }`. L'API Flagsmith accepte un champ `description` sur une feature.
- **Les flags existants ne sont jamais revus** : un flag déjà présent est sauté (l. 493-494). Sur un poste où les
  16 flags existent, ajouter la description au seul POST ne changerait rien.
- **La liste des flags est en double.** Le seeder a sa propre liste `FeatureFlags` (l. 35-67), distincte de
  `FeatureFlags.All` (`Api/Mail/src/Application/Constants/FeatureFlags.cs`). L'AppHost référence
  `mss.mail.api.csproj`, donc atteint `Application` : le seeder peut lire la liste canonique.
- **Le sens des flags est éparpillé** dans les commentaires XML de `FeatureFlags.cs`, les commentaires de la liste du
  seeder, et `ColdStartDefaults`.
- **Un test de convention existe déjà** : `FeatureFlagsConventionTests` (`tests/mss.mail.api.tests/Extensions/`)
  refuse un flag de `All` sans repli déclaré (task-289). La description suit le même modèle.
- **Seul l'environnement `Development` local est semé.** En recette et en production, la création est un geste
  d'exploitation (task-274, task-349, task-356).

### Textes de référence (sens fixé par le PO)

Le sens de chaque description est fixé ici. `/develop` peut ajuster la formulation, **pas le sens**. Avant d'écrire,
il revérifie la colonne « Où » dans le code des clients (lecture par `grep` au 2026-12-01, résultat ci-dessous ; les trois flags `ai_pipeline`, `ai_embedding` et
`ai_auto_tagging` n'ont pas été recontrôlés ce jour-là).

| Flag | Ce qu'il active | Où | Repli |
|---|---|---|---|
| `ai_pipeline` | Interrupteur général de l'IA sur les messages reçus : résumé d'un message, et condition de `ai_embedding` et `ai_auto_tagging`. Éteint, le résumé est indisponible et aucun traitement IA n'a lieu. | backend (résumé affiché par les clients) | éteint |
| `ai_embedding` | Indexation sémantique des messages reçus, qui alimente la recherche sémantique. Sans effet si `ai_pipeline` est éteint. | backend | éteint |
| `ai_auto_tagging` | Étiquettes posées par l'IA sur les messages reçus (urgence, catégorie), et reprise des étiquetages manqués. Sans effet si `ai_pipeline` est éteint. | backend | éteint |
| `ai_text_correction` | Correction orthographique du message en cours de rédaction. Le texte part chez le fournisseur IA, non qualifié HDS : à laisser éteint en production. | Blazor, weda2, mobile | éteint |
| `weda_integration` | Pont entre weda2 et le dossier patient Weda : recherche de patient, classement. Activé par identité pour les pilotes. | weda2 embarqué dans Weda | éteint |
| `dashboard_widget_mail_counters` | Tuile « compteurs de messages » du tableau de bord. | Blazor, weda2, mobile | visible |
| `dashboard_widget_mail_notifications` | Tuile « notifications de messages » du tableau de bord. | Blazor, weda2 | visible |
| `dashboard_widget_today_summary` | Tuile « résumé du jour » du tableau de bord. | mobile | visible |
| `dashboard_widget_abnormal_biology` | Tuile « biologie anormale » du tableau de bord. | Blazor, weda2, mobile | visible |
| `dashboard_widget_biology_ack_pending` | Tuile « Bio à acquitter » du tableau de bord. | Blazor, weda2, mobile | visible |
| `dashboard_widget_patients` | Tuile « patients » du tableau de bord. | Blazor, weda2, mobile | visible |
| `dashboard_widget_sync_progress` | Tuile « progression de la synchronisation » du tableau de bord. | Blazor, weda2 | visible |
| `dashboard_widget_offline_status` | Tuile « état hors ligne » du tableau de bord. | Blazor, weda2 | visible |
| `dashboard_widget_to_handle` | Tuile « À traiter » du tableau de bord. | weda2, mobile | visible |
| `dashboard_widget_for_me` | Tuile « Pour moi » du tableau de bord. | mobile | visible |
| `dashboard_widget_unassigned` | Ligne « dont N en retard que personne n'a pris » de la tuile « À traiter », dans une boîte où l'équipe se répartit les messages. Ce n'est plus une tuile : « Non affectées » a été retirée (task-503), le nom du flag est resté. Sans effet si `dashboard_widget_to_handle` est éteint. | weda2, mobile | visible |

La mention du repli dans la description est **dérivée** de `ColdStartDefaults`, pas recopiée à la main : le repli
change, la description suit. Le mot du repli fail-open reste « visible » pour `dashboard_widget_unassigned`, bien
qu'il commande une ligne et non une tuile.

### Règles

1. **Une source unique.** La description de chaque flag vit dans `Application` (à côté de `FeatureFlags.All` et de
   `ColdStartDefaults`). Le seeder ne garde **aucune** liste propre : il itère `FeatureFlags.All`.
2. **Tout flag a sa description.** Un test de convention refuse un flag de `All` sans description, comme il refuse
   déjà un flag sans repli. Une future task qui ajoute un flag (par exemple une tuile du tableau de bord) ne peut pas
   l'oublier.
3. **Création** : le POST du seeder porte la description. `default_enabled` reste `true` (comportement actuel,
   inchangé).
4. **Mise à jour idempotente** : un flag qui existe déjà et dont la description est vide ou différente reçoit la
   description de référence. Un flag déjà à jour ne reçoit **aucune** requête d'écriture. Le seeder ne touche
   **jamais** à l'état activé/désactivé d'un flag existant : seul le texte change.
5. **Best-effort** : une mise à jour refusée par Flagsmith est journalisée (nom du flag, statut, corps d'erreur) et
   n'empêche ni les autres flags ni le démarrage de l'AppHost, comme aujourd'hui.
6. **Rien de sensible** dans une description : ni secret, ni clé, ni donnée de santé. Flagsmith est un service tiers.
7. **Document d'exploitation** : `Api/Mail/docs/feature-flags.md` liste, pour chaque flag, son nom, sa description,
   son repli, et les contraintes d'état connues par environnement :
   - `ai_text_correction` éteint en production tant que le fournisseur IA n'est pas qualifié HDS (task-349) ;
   - `weda_integration` créé éteint en recette et production, activé par identité pour les pilotes (task-356) ;
   - les tuiles `dashboard_widget_*` créées actives (task-274).

   Un test vérifie que le document cite **chaque** flag de `All` avec **la même** description que le code. Le
   document ne peut pas dériver en silence.
8. **Hors scope** : les tags Flagsmith, l'exposition des descriptions par `GET /api/v1/FeatureFlag`, et toute
   écriture dans un Flagsmith autre que l'instance locale semée par l'AppHost.

## Definition of Done

- [ ] Build passes on api-mail (0 errors)
- [ ] Tests pass on api-mail (0 failures)
- [ ] La description de chaque flag vit dans `Application`, à côté de `FeatureFlags.All` ; la liste propre du seeder
      est supprimée et le seeder itère `FeatureFlags.All`
- [ ] Test de convention : chaque flag de `FeatureFlags.All` a une description non vide, vu rouge par mutation
      (description retirée d'un flag → le test échoue en le nommant)
- [ ] La mention du repli dans la description est dérivée de `ColdStartDefaults` ; un test unitaire le prouve sur un
      flag fail-open (« visible ») et un flag fail-closed (« éteint »)
- [ ] Tests unitaires du seeder (client HTTP simulé, Flagsmith est un fournisseur externe) :
  - [ ] création : le corps du POST porte `name`, `description`, `default_enabled = true`, `type = "FLAG"` ;
  - [ ] flag existant à description vide ou différente : une requête de mise à jour porte la description de
        référence, et **aucun** champ d'état (activé/désactivé) ;
  - [ ] flag existant déjà à jour : aucune requête d'écriture ;
  - [ ] mise à jour refusée (4xx) : journalisée, les flags suivants sont traités, pas d'exception remontée.

  Chaque test est vu rouge (règle 1b, point 3 : preuve par mutation consignée dans le `## Develop log`).
- [ ] `Api/Mail/docs/feature-flags.md` écrit (règle 7), et un test vérifie qu'il cite chaque flag de `All` avec la
      même description que le code, vu rouge par mutation
- [ ] Les textes respectent le sens du tableau « Textes de référence » ; toute correction de la colonne « Où » après
      relecture du code des clients est notée dans le `## Develop log`
- [ ] Aucune donnée de santé, aucun secret dans les descriptions ni dans les journaux du seeder
- [ ] Règle 1b : **non applicable**, justifié. Aucun comportement atteignable par un endpoint d'api-mail ne change :
      `GET /api/v1/FeatureFlag` et `GET /api/v1/FeatureFlag/{featureName}` rendent la même réponse. Le seeder tourne au
      démarrage de l'AppHost, contre Flagsmith, fournisseur externe. Sa preuve de bout en bout est le Manual Test Plan.
- [ ] Pas de scénario e2e : aucun parcours médecin ne change

## Manual Test Plan

**Prérequis** : le `.env` du workspace porte `FLAGSMITH_ADMIN_EMAIL`, `FLAGSMITH_ADMIN_PASSWORD` et
`FLAGSMITH_ENVIRONMENT_KEY` du Flagsmith local (comme aujourd'hui).

1. **Flags existants, sans description (cas de ton poste)**
   - Lancer l'AppHost : `cd Api/Mail/src/AppHost && dotnet run`.
   - Dans la console de la ressource AppHost, voir une ligne par flag mis à jour
     (`[FlagsmithSeeder] Feature flag '…' description updated`, ou formulation équivalente).
   - Ouvrir http://localhost:8400, projet `HealthPlatform.Mss`, environnement `Development`, onglet Features.
   - Chaque flag affiche sa description sous son nom : ce qu'il active, où, et son repli.
   - **Vérifier que l'état ON/OFF de chaque flag n'a pas changé** (en éteindre un avant le lancement, par exemple
     `dashboard_widget_for_me`, et constater qu'il est toujours éteint après).
2. **Relance sans changement** : relancer l'AppHost. Aucune ligne « description updated » : le seeder ne réécrit
   rien.
3. **Description modifiée à la main** : dans l'UI Flagsmith, changer la description d'un flag. Relancer l'AppHost.
   La description de référence est rétablie, et seul ce flag est mis à jour.
4. **Création** : supprimer un flag dans l'UI (par exemple `dashboard_widget_for_me`). Relancer l'AppHost. Il est
   recréé, actif, avec sa description.
5. **Document d'exploitation** : ouvrir `Api/Mail/docs/feature-flags.md`. Les 16 flags y sont, avec la même
   description que dans l'UI, leur repli et les contraintes de recette et de production.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage d'exploitation des interrupteurs de fonctionnalités, sans effet métier
- **Vague Ségur** : hors Ségur — aucune exigence de référencement concernée
- **Exigences DSR honorées** : non applicable — aucune fonctionnalité métier ajoutée ou modifiée
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : non applicable — aucun parcours du médecin ; le seeder s'authentifie auprès du Flagsmith
  local avec le compte d'administration du `.env`, inchangé
- **Habilitations** : non applicable — aucune donnée ni action d'un professionnel
- **Interop CI-SIS** : non applicable — aucun échange de santé ; API d'administration Flagsmith (JSON propriétaire)
- **Tracé PGSSI-S** : non applicable — aucun acte sur une boîte (règle 14 non concernée) ; les journaux du seeder
  restent dans la console de l'AppHost, sans secret (task-177)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — Flagsmith ne reçoit que des noms et des descriptions de flags, jamais de donnée de santé
  (règle 6). L'évaluation par identité de `weda_integration` est inchangée.
- **AIPD / impact RGPD** : inchangé — aucun traitement de données personnelles nouveau

## Branches
- `api-mail` (pushed) : feat/task-502-flagsmith-chaque-flag-dit-ce-qu-il — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-502-flagsmith-chaque-flag-dit-ce-qu-il

## Timings

*(généré par `tools/timing/report.sh --task task-502 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 21 s | — | — | — | — |
| /develop | ok | 19 min 29 s | 2 (28 s) | 1 (7 min 50 s) | — | api-mail 2B/1T |
| /review-code | ok | 10 min 28 s | — | — | — | — |
| /sonar | ok | 12 min 00 s | 1 (56 s) | 5 (8 min 45 s) | 2 (51 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 8.8 s | — | — | — | client-angular non touché (18 fichiers de WIP task-503) |
| /lint-mobile | skipped | 1.0 s | — | — | — | client-mobile non touché |
| /e2e | ok | 33 min 09 s | — | — | — | e2e ×3 (32 min 08 s) |
| /review | ok | 48 s | — | — | — | — |
| /merge | ok | 5 min 28 s | — | — | — | — |
| **Total cycle** | | **1 h 21 min** | **3 (1 min 24 s)** | **6 (16 min 35 s)** | **2 (51 s)** | |

## Develop log

- Repos touchés : api-mail.
- DTOs publiés : aucun changement de DTO (`dtos-mss` non touché, aucune branche créée).
- Interop : aucun changement.
- Commit (poussé) : api-mail `b9364c27` feat(flags): chaque flag Flagsmith dit ce qu'il active (task-502).
- Serena : utilisé (2 recherches : références de `FeatureFlags.All` et de `FeatureFlags.ColdStartDefault`).
- Aucune migration, aucun contrat d'API changé. `contract_impact.py check` : aucun impact (api-mcp, client-mobile,
  client-angular ; avertissements de lecture tolérante antérieurs à la task).

### Ce que l'US affirmait et qui était faux

L'US disait : « l'AppHost référence `mss.mail.api.csproj`, donc atteint `Application` ». Le SDK Aspire pose
`ReferenceOutputAssembly=false` sur les références de projet d'un AppHost : elles servent à lancer le projet, et ses
types ne sont pas visibles de l'hôte. La source unique est donc tenue autrement : `FeatureFlags.cs` et
`FeatureFlags.Descriptions.cs` sont **liés** dans `mss.mail.AppHost.csproj` (`<Compile Include … Link … />`). C'est le
motif déjà utilisé, en sens inverse, par `mss.mail.api.tests` pour les fichiers de l'AppHost. Le seeder n'a plus de
liste propre et itère `FeatureFlags.All`. Consigné dans `conventions/csharp.md`
(« apphost-ne-voit-pas-les-types-de-l-api »).

### Ce qui est livré

- `src/Application/Constants/FeatureFlags.Descriptions.cs` (classe partielle de `FeatureFlags`) : pour chaque flag, ce
  qu'il active, où ça se voit, et la contrainte d'état en recette et en production quand il y en a une.
  `Description(flag)` compose le texte posé dans Flagsmith ; le mot du repli (« visible » ou « éteint ») vient de
  `ColdStartDefault`, par `ColdStartLabel`.
- `src/AppHost/FlagsmithSeeder.cs` : `SyncFeatureFlagsAsync` crée les flags absents avec leur description (POST,
  `default_enabled = true` inchangé), met à jour par `PATCH …/features/{id}/` un flag dont la description est vide ou
  différente, et n'écrit rien sur un flag à jour. Le corps du PATCH ne porte que `description`.
- `docs/feature-flags.md` : généré depuis le code, sur le modèle de `docs/codes-erreur.md`. Régénération :
  `MSS_WRITE_FEATURE_FLAGS_DOC=1 dotnet test tests/mss.mail.api.tests --filter FeatureFlagsDocumentTests`.
- Colonne « Où » : celle de l'US mise à jour le 2026-12-01, reprise telle quelle. Les trois flags IA du backend ont été
  recontrôlés pendant `/develop` : aucun client ne les lit (les seules occurrences côté Blazor sont dans un document).

### Contrôle sur le Flagsmith local, avant d'écrire le code

Lecture de l'API du Flagsmith local (`localhost:8400`) : la liste des flags rend `id`, `name`, `description` ; les
16 flags existent, tous avec une description nulle, sur une seule page (`next` nul). Un `PATCH` de la seule description
sur `dashboard_widget_unassigned` a répondu 200, sans changer l'état du flag dans les environnements `Development` et
`Production` ; la description a ensuite été remise à nul. Le Flagsmith local est donc dans l'état « cas de ton poste »
de l'étape 1 du Manual Test Plan.

### Validation complète

- Build : 0 erreur, 0 avertissement.
- Tests : domain 388, infrastructure 749, application 4 449, api 1 431 (1 419 + 12 nouveaux), intégration 1 415
  (+17 ignorés), tous verts ; aucun `FATAL`, totaux égaux à ceux de task-503 plus les 12 tests ajoutés.
- Vert marqué (`Tools/green/green.py`) : api-mail `b9364c27`.

### Preuves par mutation (règle 1b, point 3)

Chaque mutation est jouée depuis une copie du fichier, avec `build=0`, puis restaurée ; la série se termine par
« code restauré : 16 verts sur 16 » (tests ciblés des trois classes).

| Mutation | Tests rouges |
|---|---|
| M1 — description de `dashboard_widget_for_me` retirée | `EveryDeclaredFlag_HasADescription` (nomme le flag), et par ricochet le test du document, celui du repli de chaque flag et la théorie de mise à jour |
| M2a — le mot du repli vaut toujours « visible » | `Description_OfAFailClosedFlag_SaysItStaysOffAtColdStart`, `Description_OfEveryFlag_EndsWithTheFallbackItsColdStartDefaultDeclares`, test du document |
| M2b — le mot du repli vaut toujours « éteint » | `Description_OfAFailOpenFlag_SaysItStaysVisibleAtColdStart`, `Description_OfEveryFlag_…`, test du document |
| M3 — le POST de création ne porte plus la description | `AProjectWithoutFlags_CreatesEveryDeclaredFlagWithItsDescription` |
| M4 — le PATCH porte aussi `default_enabled` | `AnExistingFlagWithAnotherDescription_ReceivesTheReferenceDescriptionAndNothingElse` (3 cas) |
| M5 — un flag à jour est quand même réécrit | `FlagsAlreadyUpToDate_ReceiveNoWrite` (et deux autres par ricochet) |
| M6 — une mise à jour refusée lève au lieu d'être journalisée | `ARefusedUpdate_IsLoggedAndTheFollowingFlagsAreStillProcessed` |
| M7 — une description change dans le code, document non régénéré | `TheDocumentInTheRepository_IsTheOneTheDeclaredFlagsRender` |
| M8 — une description se termine par une espace | `Description_OfEveryFlag_HasNoLeadingOrTrailingWhitespace` (et quatre autres par ricochet) |

### Passe qualité (/simplify)

- api-mail : faite sur le diff avant la validation complète, donc aucun commit séparé. Une constante inutilisée retirée
  (`OnBlazorOnly`), et un test tautologique retiré (il comparait le rendu du document à la description dont il est fait,
  et n'avait été rougi par aucune mutation).
- Contrôles mécaniques (S125, xUnit1045, S4457, xUnit2032, CA1068, xUnit1051, CA1861, S1905, CA1826) : 0 ligne. Aucune
  ligne ajoutée au-delà de 150 caractères.
- Sautés (porteurs de contrat ou hors périmètre) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*.

### DOD self-check

- Faits et vérifiés par commande : build ; suite complète ; description dans `Application` et liste propre du seeder
  supprimée ; test de convention vu rouge (M1) ; repli dérivé, prouvé sur un flag fail-open et un flag fail-closed
  (M2a, M2b) ; quatre comportements du seeder testés et vus rouges (M3 à M6) ; document écrit et tenu par un test vu
  rouge (M7) ; sens des textes de référence respecté ; aucun secret ni donnée de santé dans les descriptions.
- Règle 1b : non applicable, comme le dit la DoD. Aucun endpoint d'api-mail ne change.
- Différé au test manuel (HAG) : les cinq étapes du Manual Test Plan, sur l'AppHost et l'interface Flagsmith.

### Limites connues

1. **Première page seulement** : le seeder lit la liste des flags du projet sans suivre la pagination, comme avant.
   Sur le Flagsmith local, les 16 flags tiennent sur une page. Un flag rendu sur une page suivante serait pris pour
   absent : le POST serait refusé par Flagsmith et journalisé, et sa description ne serait pas posée.
2. **Une erreur réseau arrête la boucle** : un refus de Flagsmith (4xx, 5xx) est journalisé et les flags suivants sont
   traités. Une exception de transport, elle, est journalisée une fois et arrête la synchronisation, comme avant.

- Next step : `/review task-502 --code`

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `b9364c27`.
- Relecteur indépendant (sous-agent, code et US seuls, sans les conclusions de `/develop`) : 9 fichiers relus,
  0 bloquant, 6 suggestions.
- Serena : utilisé (10 recherches de références : `FeatureFlags.All`, `Description`, `Notes`,
  `HasDeclaredDescription`, `EnvironmentConstraint`, `ColdStartLabel`, `FlagsmithSeeder.SeedAsync`,
  `SyncFeatureFlagsAsync`, `PostJsonAsync`, `SendJsonAsync`).

#### Règle 1b — non applicable, confirmé sur le diff

Aucun fichier de `src/Api`, `src/Infrastructure` ni `src/Domain` n'est touché. Dans `src/Application`, seules
changent la déclaration `partial` de `FeatureFlags` et une classe partielle neuve ; `All` et `ColdStartDefaults` sont
inchangés. Serena ne trouve aucun appelant de `Description`, `HasDeclaredDescription`, `EnvironmentConstraint` ni
`ColdStartLabel` hors du seeder de l'AppHost et des tests. `GET /api/v1/FeatureFlag`, le snapshot Redis et le service
de flags rendent donc la même chose. Le seeder tourne au démarrage de l'AppHost, contre Flagsmith, fournisseur externe.

| Comportement | Test | Preuve rouge |
|---|---|---|
| Tout flag de `All` a une description | `EveryDeclaredFlag_HasADescription` | M1 |
| Le mot du repli suit `ColdStartDefaults` | `Description_OfAFailOpenFlag_…`, `Description_OfAFailClosedFlag_…`, `Description_OfEveryFlag_EndsWith…` | M2a, M2b |
| Création : POST avec nom, description, `default_enabled = true`, type | `AProjectWithoutFlags_CreatesEveryDeclaredFlagWithItsDescription` | M3 |
| Flag existant : PATCH de la seule description | `AnExistingFlagWithAnotherDescription_…` (3 cas) | M4 |
| Flag à jour : aucune écriture | `FlagsAlreadyUpToDate_ReceiveNoWrite` | M5 |
| Refus de Flagsmith : journalisé, flags suivants traités | `ARefusedUpdate_IsLoggedAndTheFollowingFlagsAreStillProcessed` | M6 |
| Le document cite chaque flag avec la description du code | `TheDocumentInTheRepository_IsTheOneTheDeclaredFlagsRender` | M7 |
| Aucune espace de début ou de fin (idempotence) | `Description_OfEveryFlag_HasNoLeadingOrTrailingWhitespace` | M8 |

#### Consommateurs du contrat (`contract_impact.py check`, sortie 0)

- api-mcp : aucun impact
- client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur à la task)
- client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur à la task)

#### Clause DoD e2e

Sans objet : aucun parcours médecin ne change, la DoD le dit et le diff le confirme (aucun client touché).

#### Vérifié sans défaut par le relecteur

- Règles 1 à 8 de l'US, une par une ; les 16 noms et leur ordre sont identiques à l'ancienne liste du seeder.
- Sens des 16 textes de référence, colonne « Où » recontrôlée par `grep` sur les trois clients, hors specs.
- Manual Test Plan : les messages attendus existent tels quels dans le code.
- Reste du seeder inchangé : `PostJsonAsync` par `HttpRequestMessage` + `SendAsync` équivaut à `PostAsync` (URI relative,
  corps bufferisé avec `Content-Length`).
- Montage du build : `ReferenceOutputAssembly=false` est bien posé par le SDK Aspire ; aucun autre symbole
  `FeatureFlags` dans l'AppHost ; le Dockerfile ne publie que l'API ; Sonar exclut `**/AppHost/**`.
- Aucun secret ni donnée de santé dans les 16 textes ni dans les journaux ajoutés.

#### Suggestions (non bloquantes, laissées au merge)

1. **Une erreur de transport sur un flag arrête les suivants** (`FlagsmithSeeder.cs`, `SyncFeatureFlagsAsync`) : le
   `try/catch` entoure toute la boucle. La règle 5 ne vise que le refus HTTP, qui est traité et testé. Le démarrage
   suivant reprend là où le précédent s'est arrêté, la synchronisation étant idempotente. Correctif possible : un
   `try/catch` par flag. Recommandation de la forge : le prendre, dans une task de suivi ou avant le merge.
2. **Une lecture de liste en échec est muette** (`ReadExistingFeaturesAsync`) : un GET en 500 rend une liste vide sans
   journal, puis 16 POST refusés. Comportement hérité. Correctif possible : journaliser le statut et sortir.
   Recommandation : le prendre avec le point 1.
3. **Faux Flagsmith un peu complaisant** (`FlagsmithSeederFeatureFlagsTests.cs`) : tout GET rend la liste, quel que
   soit le chemin, et rien n'affirme que le corps part avec un `Content-Length` (piège task-274). Deux assertions
   suffiraient.
4. **Type public en double dans deux assemblies** (`mss.mail.AppHost.csproj`) : `FeatureFlags` existe dans
   `mss.mail.application` et dans `mss.mail.AppHost`. Aucun projet ne référence l'AppHost aujourd'hui. Un futur projet
   qui référencerait les deux aurait un CS0433. Ajouté à la consigne `apphost-ne-voit-pas-les-types-de-l-api` de
   `conventions/csharp.md`.
5. **Le test de convention vérifie la présence d'une entrée, pas un texte non vide** : un effet vide est rattrapé par
   le test des espaces, un « Où » vide ne l'est pas.
6. **Mineurs** : le commentaire de `AppHost.cs` (l. 197) cite encore « le tableau FeatureFlags » du seeder, que le diff
   supprime ; un `foreach` dont tout le corps est un `if` dans `ReadExistingFeaturesAsync` (règle 9 des règles de
   codage, sans effet Sonar puisque l'AppHost est exclu) ; le câblage `SeedAsync` → `SyncFeatureFlagsAsync` n'est tenu
   que par le Manual Test Plan.

#### Non vérifié par le relecteur

- Build, suites et mutations non rejoués (mode `--code`).
- Comportement réel de Flagsmith, qu'il n'a pas appelé. `/develop` en a mesuré une partie sur l'instance locale :
  le PATCH de la seule description répond 200 et ne change pas l'état du flag. La taille de page et le retrait des
  espaces ne sont pas mesurés.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de `/develop` réutilisé (api-mail `b9364c27`, `Tools/green/green.py check` : même empreinte).
  `/sonar` a rejoué la suite complète en Release sur ce même code, verte.
- Diff depuis l'approbation : aucun. `/sonar` n'a rien eu à corriger, `/lint-angular` et `/lint-mobile` ont sauté.
- DoD : toutes les lignes vérifiables par commande sont tenues ; les cinq étapes du Manual Test Plan sont reportées
  dans la PR pour le test humain.
- Règle 1b : sans objet (aucun endpoint ne change). Verrou e2e : `## E2E log` vert, mobile 89 et angular 112.
- `contract_impact.py check` : aucun impact pour api-mcp, client-mobile, client-angular.
- Branche à jour avec `origin/develop` (`8ec25222`), PR fusionnable.

## Sonar log

- Analyse complète d'api-mail sur `b9364c27` (SonarQube local, une itération, aucun correctif nécessaire).
- Phase 1 (code neuf) : ✓ Quality Gate OK, new_coverage = 96,2 %.
- Phase 1 — Issues à corriger : 0 (0 bug, 0 vulnérabilité, 0 code smell, 0 hotspot à revoir).
- Phase 1 — Tests ajoutés : 0. Les deux fichiers de la task analysés par Sonar :
  `FeatureFlags.Descriptions.cs` 97,0 % (60 lignes à couvrir, 0 ligne non couverte, 2 branches non couvertes : le
  repli « flag sans description déclarée » de `Description` et de `EnvironmentConstraint`, que le test de convention
  interdit d'atteindre) ; `FeatureFlags.cs` 100 %. Le seeder est hors analyse (`**/AppHost/**` exclu).
- Phase 2 (dette existante) : sans objet, le projet est à 0 bug, 0 vulnérabilité, 0 code smell.
- Build / tests : ✓ verts (Release, avec couverture) — domain 388, application 4 449, infrastructure 749, api 1 431,
  intégration 1 415 (+17 ignorés).
- Aucune règle corrigée à la main : `conventions/csharp.md` inchangé par cette étape.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,2 % | 96,2 % | 0 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

Détail du code neuf : 5 022 lignes à couvrir (+60), 86 lignes non couvertes (inchangé), 179 branches non couvertes
(+2, celles citées plus haut).

## Lint log

- skipped — no angular change : `client-angular` n'est pas dans les `**Repos**` et le `## Develop log` ne cite aucun fichier Angular.
- L'arbre de `Client/Angular` porte 18 fichiers non commités : c'est le travail de task-503, en attente de commit TFS par l'humain, hors du périmètre de cette task. Il ne déclenche pas l'étape.

## Lint mobile log

- skipped — no mobile change : `client-mobile` n'est pas dans les `**Repos**`, son clone est sur `develop`, arbre propre.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée) | 89 verts, 0 flaky, 0 rouge, 0 sauté | 14 min 59 s |
| angular | api-mail touché | ✅ verte (jouée) | 112 verts, 0 flaky, 0 rouge, 0 sauté | 17 min 10 s |

- Code testé : api-mail `b9364c27` (branche de la task), client-mobile `5ec5247f` (`develop`), client-angular
  `cff2d4a2` + arbre de travail non commité (les 18 fichiers de task-503, en attente de commit TFS).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à `origin/develop` : la task ne le touche pas).
- Quarantaines : 1 — E2E-COMPOSE-002 (angular), correction citée : task-350. Antérieure à la task.
- Divergences ouvertes : 9, toutes antérieures à la task.
- Parcours touchés sans spec e2e modifié : aucun (la task ne touche aucun écran).
- Démontage : complet, ports libres. Deux conteneurs `e2e-greenmail-gcgjbrzp` et `e2e-dovecot-kgrndjwd`, arrêtés
  depuis le 2026-10-14, sont antérieurs à ce run et laissés en place.
- Le backend e2e a été construit deux fois depuis la branche de la task : l'AppHost compile donc avec les deux
  fichiers de flags liés.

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
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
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
| E2E-SEARCH-015 | 1 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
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
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |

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

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/389 — label `awaiting-human-merge`

## Merged

- Mergé le 2026-12-01 par `/merge task-502 --i-tested` (test humain attesté, HAG).
- `api-mail` : squash `25d2a7ab` — PR #389 mergée, label `awaiting-human-merge` retiré, branche
  `feat/task-502-flagsmith-chaque-flag-dit-ce-qu-il` supprimée (distante et locale).
- CI `develop` api-mail : verte (build et publish) —
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46749091012
- Staging : aucune branche staging (task lancée par `/start`, hors run `/forge`).
