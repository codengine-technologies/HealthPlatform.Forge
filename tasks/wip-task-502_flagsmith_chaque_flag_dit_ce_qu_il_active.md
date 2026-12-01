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
| **Total cycle** | | **42 min 29 s** | **3 (1 min 24 s)** | **6 (16 min 35 s)** | **2 (51 s)** | |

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
