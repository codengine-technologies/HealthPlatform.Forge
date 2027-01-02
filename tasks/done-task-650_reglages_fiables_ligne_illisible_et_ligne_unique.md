# task-650 — Des réglages illisibles ou en double ne bloquent plus rien

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E3, E5, E6 et E7** de l'épreuve « réglages » :
> 1. une ligne illisible redonne les **valeurs par défaut annoncées**, et ne retient plus les avis de biologie anormale ;
> 2. **une seule ligne** de réglages par personne et par boîte ;
> 3. parmi des lignes en double déjà en base, on garde **la plus récemment modifiée** (tranché par l'owner le 2027-01-01).
>
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), `rapport.md`, sur api-mail `e81b534d`. Aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous réglez l'application pour la première fois, sur deux appareils à la fois. Ou bien, après un retour à une version précédente,
un de vos choix n'est plus reconnu.

### Le problème

Dans le premier cas, vos changements semblent enregistrés, puis l'ancienne valeur revient. Dans le second, la page des réglages est
en erreur et vous ne pouvez pas la réparer.

### Le risque pour vous

L'avis de biologie anormale n'arrive plus, et rien ne vous le dit.

### Le comportement attendu

Un réglage enregistré est gardé. Si vos réglages sont illisibles, l'application reprend les valeurs par défaut, vous prévient des
résultats anormaux et vous laisse régler de nouveau.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site | Graines |
|---|---|---|---|---|
| **E3**, majeur, rare | R3 : un réglage enregistré est relu | deux premières lignes créées ensemble : l'ancienne valeur revient, pour toujours | URS:223 ; lu dans le code, même chose pour l'identité (URS:193) | 10000033 (geste simultané, rejeu non garanti) |
| **E5**, majeur, rare | R6 : un réglage illisible redonne les valeurs par défaut | page des réglages en erreur, avis de biologie anormale retenus | URS:137 ; `src/Api/Helpers/SseSubscriberPreferences.cs:33` | 30000032, 20000005, 20000041, 20000039 |
| **E6**, mineur, théorique | R6 | une ligne sans contenu donne d'autres valeurs que celles annoncées | URS:138 | 10000023 |
| **E7**, mineur, rare | R6 | identité de boîte illisible : page en erreur, remplacement impossible, accusé de lecture non envoyé | URS:177 et :200 ; `MdnService.cs:80` | 30000021, 30000039 |

URS = `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs`.

## Règles

1. Une ligne illisible, vide, ou qui porte un choix inconnu rend les valeurs par défaut servies à une personne **sans** réglage. Une
   seule source pour ces valeurs.
2. L'avis de biologie anormale part alors comme par défaut.
3. La lecture n'écrit rien : la ligne illisible n'est remplacée que lorsque la personne enregistre. Ce premier enregistrement réussit.
4. Des valeurs par défaut de secours ne restent pas en cache à la place d'une ligne redevenue lisible.
5. Une ligne illisible laisse un avertissement technique au journal du serveur, sans son contenu ni l'adresse.
6. L'identité de boîte suit les mêmes règles : lue par défaut, remplaçable, et l'accusé de lecture part.
7. La base refuse une seconde ligne pour la même personne dans la même boîte. Deux premiers enregistrements simultanés réussissent
   tous les deux, et la dernière écriture gagne. Même chose pour l'identité de la boîte, rangée dans la même table.
8. Doubles déjà en base : la ligne modifiée le plus récemment (`UpdatedAt`) est gardée, les autres sont supprimées. À date égale, un
   ordre fixe décide, le même à chaque passage. Même règle pour l'identité de la boîte.

## Lignes en double déjà présentes — tranché par l'owner le 2027-01-01

Rendre la ligne unique oblige à **supprimer les doubles existants**. Ce sont des réglages que voit le médecin (règle 7c.5) :
cette suppression est **décidée par l'owner le 2027-01-01**, pour les seuls doubles, selon la règle 8. Plus d'accord à demander avant
le merge.

La migration ne fusionne pas le contenu des lignes : les choix présents seulement dans une ligne plus ancienne sont perdus. Elle écrit
au journal le nombre de lignes retirées, sans leur contenu.

## Tests rouges à intégrer (4 tests, 7 cas)

`ReglagesTestsRouges.cs.txt` : `RougeReglages_E3_…`, `E5_…` (3 cas), `E6_…`, `E7_…` (2 cas). Le fichier se compile avec
`ReglagesTestsVerts.cs.txt`. Les renommer selon `conventions/csharp.md`.
**À écrire** : la campagne n'a pas de test pour l'avis de biologie retenu (E5) ni pour l'accusé de lecture (E7).

## Points de vigilance

- La migration tourne sur **chaque base de boîte**. La relire en entier (règle 7c), avec ses fichiers associés.
- La suppression des doubles et l'index unique vont ensemble, dans la même migration.
- task-655 ajoute des tests dans les mêmes classes. Les deux sont indépendantes : la seconde se synchronise.

## Hors périmètre

- E4 (une valeur hors liste enregistrée) : au registre. E2 (assistant en lecture seule) : non retenu ici.
- E1 et le texte d'`ai_pipeline` : task-651.
- Prévenir la personne à l'écran que ses réglages sont repartis des valeurs par défaut.

## Definition of Done

- [x] Build sans erreur, suites entières vertes
- [x] Les 4 tests rouges sont intégrés, vus rouges, puis verts (règle 1b)
- [x] Test d'intégration : ligne illisible, un résultat anormal arrive, l'avis **part** dans le vrai flux ; vu rouge
- [x] Test d'intégration : identité illisible, l'accusé de lecture part ; vu rouge
- [x] Test d'intégration : ligne illisible, enregistrer réussit, et la relecture rend le nouveau choix, cache compris
- [x] Test de migration sur une base avec doubles, réglages **et** identité : une seule ligne reste, la plus récemment modifiée, avec son
      contenu intact, même si elle n'a pas été créée en dernier ; à dates égales, le résultat est le même à chaque passage
- [x] Une base sans double ne change pas, et les lignes des autres personnes non plus
- [x] La base refuse une seconde ligne ; deux premiers enregistrements simultanés, réglages **et** identité, rendent deux succès
- [x] Deux personnes de la même boîte gardent chacune leurs réglages
- [x] Migration relue, fichiers associés présents, aucun écart de modèle en attente (règle 7c)
- [x] La PR cite la décision du 2027-01-01 et dit ce que la migration supprime
- [x] Fiche d'aide `reglages` relue ; `python Tools/aide/aide.py check --task task-650` vert

Pas de scénario e2e : ces états ne se fabriquent pas depuis un écran.

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test. Changer un réglage, fermer, rouvrir : il est gardé.
2. Avec l'équipe de test, rendre illisible la ligne de réglages de cette boîte de test.
3. Ouvrir « Paramètres » : la page s'affiche avec les valeurs par défaut. Changer un réglage : il est gardé.
4. Recommencer l'étape 2, puis déposer un résultat anormal fictif : l'avis arrive.
5. Avec l'équipe de test, sur une base de test d'avant la migration, créer deux lignes de dates différentes, puis mettre à jour :
   l'application montre les réglages de la plus récente.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — les changements de réglages gardent leur trace, au nom de la personne
- **Consentement patient** : non applicable
- **Référentiels métier** : code d'interprétation posé par le laboratoire (règle existante)
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` (task-647 en done-) → develop @643dc4df ; `client-mobile` (task-647 en done-) → develop @3e83a076 ;
> `client-angular` (task-647 en done-) → feature/nova-mss-weda-integration @8691cb8e.

- `api-mail` (pushed) : fix/hpf-task-650-reglages-fiables-ligne-illisible-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-650-reglages-fiables-ligne-illisible-et

## Develop log

**Fait** (`api-mail`, 3 commits : `fix(settings)`, `test(settings)`, `refactor(settings)`) :
- Lecture : ligne illisible, vide ou avec un choix inconnu → valeurs de la personne sans réglage (`DefaultSettings`, source unique),
  jamais en cache, avertissement sans contenu ni exception. Rien n'est écrit à la lecture.
- Identité de boîte : mêmes règles. Le préremplissage automatique s'abstient devant une identité rangée mais illisible (règle 3).
- Écriture : modification, sinon insertion ; sur violation de l'index unique, modification de la ligne du gagnant (dernière écriture gagne).
- Migration `20270102102200_UniqueUserSettingsRow` : table verrouillée, doubles supprimés (`UpdatedAt`, puis `CreatedAt`, puis `Id`,
  décroissants), nombre journalisé sans contenu, index unique. **Supprime les seuls doubles, décision de l'owner du 2027-01-01.**

**Règle 7c** : migration relue. FluentMigrator : ni `.Designer.cs` ni instantané. Version postérieure à la dernière de MailDb. L'index du
modèle EF et celui de la migration partagent la même constante et la même unicité.

**Rouges vus** (code d'`origin/develop` + nouveaux tests, copie jetable) : 18 rouges sur 20, sur les assertions visées. E5 : 500 au lieu de
200, avis de biologie non reçu. E6 : dossier par défaut vide au lieu d'INBOX. E7 : 500 à la lecture, à l'enregistrement et sur l'accusé. E3 :
4 lignes au lieu d'une, course forcée 2 lignes au lieu d'une. Les 2 verts d'origine : deux personnes d'une boîte (garde) et le préremplissage,
prouvé par mutation.

**Mutants** (chacun rouge, sans mutant vert) : garde du préremplissage retirée ; défauts mis en cache ; tri par date de création ; égalité non
départagée ; reprise après conflit retirée ; `PARTITION BY` retiré ; identifiant de boîte pris pour la personne ; contenu journalisé ; index
non unique. La garde du préremplissage était d'abord restée **verte** en intégration (valeur servie par le cache) : test corrigé (serveur neuf),
puis vu rouge, en intégration et en unitaire.

**Tests de la campagne** : E3, E5, E6, E7 intégrés et renommés (`FolderOperationsEndToEndTests.UnreadableSettings.cs`,
`UserSettingsRepositoryUnreadableRowTests`), plus avis de biologie, accusé de lecture, course forcée et migration.

**Passe qualité `/simplify`** : lecture de ligne unique pour réglages et identité, `IsUniqueViolationOn` remonté dans `BaseRepository`
(3 copies → 1), capture de journaux commune, 10 essais de course au lieu de 40 (la course est forcée ailleurs). Écartés : écriture « si absente »
au dépôt (remanie deux interfaces), fusion des défauts du contrat et du service (change le comportement des lignes partielles), harnais
communs à 16 classes (hors diff).

**Effets à connaître** :
- Synchronisation de fond : une ligne illisible suit désormais la valeur par défaut (désactivée), comme une personne sans réglage. Avant,
  l'erreur la laissait active.
- Base en panne : les avis soumis aux réglages restent retenus, comme avant.
- Une ligne lisible mais incomplète garde les valeurs du contrat, comme avant. E4 reste au registre.

**Suite complète** : 10 238 tests passés, 0 échec (le reste est ignoré, comme sur `develop`) : domaine 473, infrastructure 817, API 1 600, application 5 314, intégration 2 034 sur 2 056 listés, en six lots parallèles (13 min 30).

- Serena : utilisé (4 recherches)
- frontend-design : sans objet (aucun écran)
- Aide : sans objet (fiche `reglages` relue, rien n'y devient faux ; `aide.py check` vert)
- contract_impact : api-mcp, client-mobile, client-angular sans impact. Aucun DTO changé.
- Prévention : `conventions/csharp.md`, `json-stocke-illisible`

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, new_coverage = 98,7 % (144 lignes à couvrir)
- Phase 1, corrigés : 2 (CA1861, tests). Plus les suggestions 1 et 2 de la revue : tests de migration sur leur version, `using` inutile.
- Phase 1, tests ajoutés : 0
- Phase 2 (dette ancienne) : non jouée (best-effort), aucun fichier de la task concerné
- Analyses : 2. Suite complète de la seconde : 10 238 verts, 0 échec, api-mail marqué vert.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (code nouveau) | OK | OK | = |
| New coverage | 96,8 % | 98,7 % | +1,9 |
| Problèmes nouveaux | 0 | 0 | = |
| Bugs / Vulnérabilités / Smells | 11 / 4 / 11 | 11 / 4 / 9 | 0 / 0 / -2 |
| Hotspots à revoir | 0 | 0 | = |
| Coverage projet | 97,6 % | 97,6 % | = |
| Duplication | 0,2 % | 0,2 % | = |
| Fiabilité / Sécurité / Maintenabilité | C / D / A | C / D / A | = |

La baseline est la dernière analyse présente sur ce serveur, celle d'une task précédente.

**Test instable, hors du diff** : `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge pendant la
première analyse et rejoué seul, vert dans la suite de `/develop` et dans la seconde analyse. Rouge aussi sur `develop` (tasks 457, 648).
Il dit que deux rattachements simultanés d'une même adresse peuvent se croire tous deux gagnants. Une task dédiée est à ouvrir.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- `approved at` : api-mail `baf04d837300ad336d7c3922e281ef8340053a95`
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (4 recherches).
- Règle 1b : chaque comportement a son test de bout en bout et son rouge consigné (voir `## Develop log`), aucun manque.
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : sans objet.
- Bloquants : aucun. Arbitrage humain : aucun.
- Suggestions :
  1. Tests de migration : viser la version `20270102102200`, pas la dernière (corrigée à l'étape `/sonar`).
  2. `ContactRepository.cs` : `using Npgsql` inutile (corrigée à l'étape `/sonar`).
  3. Synchronisation complète : une ligne illisible la lit désactivée, comme la page l'affiche. À dire dans la PR.
  4. Le nombre de doubles supprimés sort sur la console, sans nom de base. Accepté, même modèle que task-344.

### Passage 2 (validation finale) — APPROVED

- `approved at` : api-mail `a41c5554c30a3de04535559f12059a2c142fd0dd`. Relecteur : agent `reviewer`. Serena : non utilisé (aucun symbole de production modifié).
- Diff relu : `baf04d83..a41c5554` (tests, et un `using` retiré). Assertions équivalentes, aucun constat. Suggestions 1 et 2 corrigées.
- build + tests : vert de /sonar réutilisé (`a41c5554`). `origin/develop` d'api-mail n'a pas avancé.
- DoD : tous les points vérifiés. E2E vert, socle joué sur les deux clients, aucun scénario nouveau au catalogue.
- contract_impact : aucun impact (api-mcp, client-mobile, client-angular). Aide : sans objet.

## Mutation log

**Mutation : 77,2 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `a41c5554` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 16 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 547 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Mailboxes/MailboxPrefillService.cs` | 22 | 1 | 2 | 88,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/BaseRepository.cs` | 1 | 0 | 0 | 100,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/ContactRepository.cs` | 8 | 2 | 4 | 57,1 % | 0 |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs` | 40 | 9 | 3 | 76,9 % | 6 |

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Services/Mailboxes/MailboxSenderIdentityService.cs`, `src/Application/Services/Repository/IUserSettingsRepository.cs`, `src/Infrastructure/Persistance/MailDataContext.cs`, `src/Infrastructure/Repositories/MailDb/MailRepository.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/BaseRepository.cs` (2), `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs` (14).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:158` | Survived | String mutation | `"settings"` → `""` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:228` | Survived | String mutation | `"sender identity"` → `""` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:246` | Survived | Statement mutation | `await CacheService.RemoveAsync(MailboxS…` → `;` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:255` | Survived | Conditional (false) mutation | `stored is null ? null : JsonNode.Parse(…` → `(false?null :JsonNode.Parse(stored) as …` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:305` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!await TryUpdateRowAsync(db, userId, co…` → `await TryUpdateRowAsync(db, userId, con…` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:307` | NoCoverage | Statement mutation | `throw;` → `;` |

Autres survivants (reste des méthodes touchées) : 15.

## Timings

*(généré par `tools/timing/report.sh --task task-650 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 46 s | — | — | — | — |
| /develop | ok | 33 min 16 s | 2 (1 min 46 s) | 1 (13 min 29 s) | — | api-mail 2B/1T |
| /review-code | ok | 3 min 13 s | — | — | — | — |
| /sonar | ok | 43 min 29 s | 2 (2 min 15 s) | 21 (1 h 47 min) | 4 (3 min 21 s) | 2 itération(s), api-mail 2B/21T |
| /mutation | ok | 9 min 13 s | — | — | — | mutation ×1 (9 min 08 s) |
| /lint-angular | skipped | 0.1 s | — | — | — | client non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client non touché |
| /e2e | ok | 3 min 40 s | — | — | — | e2e ×2 (3 min 16 s) |
| /review | ok | 1 min 14 s | — | — | — | — |
| /tech-writer | ok | 21 s | — | — | — | — |
| **Total cycle** | | **1 h 35 min** | **4 (4 min 02 s)** | **22 (2 h 01 min)** | **4 (3 min 21 s)** | |

## E2E log

Socle + 0 scénario créé (la DoD n'en demande pas : ces états ne se fabriquent pas depuis un écran).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 15 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 12 s |

- Phases : mobile, montage 131 s, suite 42 s, parité 1 s, démontage 2 s ; angular, suite 59 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé)
- Quarantaines : aucune. Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/480 — label `awaiting-human-merge`
