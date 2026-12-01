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
| **Total cycle** | | **21 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
