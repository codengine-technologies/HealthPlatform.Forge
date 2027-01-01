# task-646 — Deux échanges sans lien ne sont plus réunis dans la même conversation

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E009

> Décision humaine du 2026-12-31 : corriger les constats **E1 à E4** de l'épreuve « fils de conversation ».
> **Source** : `Docs/audits/epreuves/2026-12-31-fils-conversation/` (commit `99efbf4a`), `rapport.md`, sur api-mail `e81b534d`.
> Un seul dépôt : ni écran, ni contrat ne change. Le correctif est côté serveur, les deux clients en profitent.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Deux confrères vous écrivent pour deux patients différents. Leur logiciel numérote ses messages à la suite : 12, puis 112.

### Le problème

L'application croit reconnaître « 12 » dans « 112 ». Elle réunit alors les deux échanges en un seul.

### Le risque pour vous

Votre réponse pour un patient part aussi au correspondant de l'autre patient. Un message envoyé ne se rattrape pas. L'échange
peut aussi disparaître de la liste, ou un message jamais ouvert passer pour lu.

### Le comportement attendu

Deux échanges sans lien restent deux échanges, à la lecture, dans la liste et à la réponse.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E1**, critique, rare | R7 : la réponse part à tous les participants, et à eux seuls | la réponse part aussi aux correspondants d'un autre échange | `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:45` | 40000022, 40000028, 40000005 |
| **E2**, majeur, rare | R4 : le même échange, quel que soit le message ouvert | les messages de deux correspondances se suivent sans séparation | même site | 40000022, 30000009 |
| **E3**, majeur, rare | R1 : un échange tient sur une ligne | l'échange entier est invisible en mode Conversation ; le nombre de la ligne est faux (R2) | `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2621` et, connecté, `OnlineMailDataProvider.cs:274` | 20000030, 40000005 |
| **E4**, majeur, rare | R3 : ouvrir l'échange le marque lu, et lui seul | un message d'un autre correspondant perd son gras sans avoir été ouvert | `ThreadMessageIds.cs:45` | 40000022, 40000005 |

**Cause unique** : l'identifiant d'un message est cherché comme un **morceau de texte** dans les en-têtes des autres.

**Fréquence** : inconnue, donc « rare ». Il faut un logiciel qui numérote ses messages sans zéros devant. Aucun n'a été identifié.
La gravité d'E1 justifie le correctif à elle seule.

## Règles

1. Un message appartient à un échange seulement si un identifiant **entier** correspond. Un identifiant contenu dans un autre ne
   suffit jamais.
2. La règle vaut aux trois endroits : ouverture et réponse, liste en mode hors ligne, liste en mode connecté. Les deux listes
   restent identiques entre elles (`ThreadCountConvergenceTests`).
3. Un échange réel n'est pas coupé. Un identifiant écrit avec ou sans chevrons, et des identifiants séparés par des espaces ou des
   retours à la ligne, restent reconnus.
4. « Traité » compare déjà les identifiants exacts (`ThreadMessageIds.Roots`). Même façon de faire, sans seconde version de la règle.

**Piste** : garder la recherche par morceau comme premier tri en base, puis comparer les identifiants exacts en mémoire. Le nombre
de requêtes par page ne doit pas augmenter (task-247).

## Tests rouges

**La campagne n'en a publié aucun** : ces constats sont prouvés par le générateur (`EpreuveFils.cs.txt`) et ses graines. Ils sont
donc à écrire ici, un par constat, sur un cas réduit (« 12@labo » dans « 112@labo »), et à voir rouges avant le correctif.

## Points de vigilance

- task-641 intègre les tests verts de la même épreuve. Si elle n'est pas encore mergée, ne pas refaire ses tests.
- `GET thread/{id}` est aussi lu par api-mcp. La forme de la réponse ne change pas : `contract_impact.py check` doit rendre 0.
- Les numéros de ligne valent pour `e81b534d`. Si `develop` a avancé, retrouver le code par la cause.

## Hors périmètre

- E5 à E8, accusés et brouillons dans la liste : task-653, qui suit celle-ci dans les mêmes fichiers.
- E9 et E10, échange partagé en plusieurs lignes quand un logiciel cite mal : au registre.
- Séparer après coup des réponses déjà parties ou des messages déjà marqués lus.

## Definition of Done

- [x] Build sans erreur, suites entières vertes
- [x] E1 : test d'intégration de bout en bout, la réponse à l'échange « 112 » n'a que ses propres destinataires, lus dans le message
      réellement envoyé ; vu rouge sur le code actuel (règle 1b)
- [x] E2 : test d'intégration, l'échange ouvert depuis l'un ou l'autre message ne contient que les siens ; vu rouge
- [x] E3 : test d'intégration, les deux échanges ont chacun leur ligne et leur nombre juste, en mode connecté **et** hors ligne ; vu rouge
- [x] E4 : test d'intégration, le message non lu de l'autre échange le reste après l'ouverture, relu en base et sur le serveur ; vu rouge
- [x] Un échange réel de trois messages reste entier : identifiants avec et sans chevrons, en-tête sur plusieurs lignes
- [x] Les graines 40000022, 40000028, 40000005, 30000009 et 20000030, rejouées avec le générateur publié, ne donnent plus d'écart
      de cette cause ; résultat noté au `## Develop log`
- [x] Le nombre de requêtes d'une page de liste n'augmente pas
- [x] Aucune donnée de santé ni adresse réelle dans les tests, les journaux ou la PR

Pas de scénario e2e : aucun parcours ne change, et le cas demande des identifiants fabriqués. La preuve est l'intégration.

## Manual Test Plan

1. Depuis `Api/Mail`, Docker démarré : `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR).
2. Lancer l'application comme d'habitude, sur une boîte de test, en mode Conversation.
3. Avec l'équipe de test, déposer deux messages d'objets différents, de deux expéditeurs, d'identifiants `12@test` et `112@test`,
   puis une réponse à chacun.
4. La liste montre deux lignes de deux messages. Ouvrir chacune : seuls ses messages s'affichent.
5. Répondre dans la seconde : seul son correspondant figure dans les destinataires.
6. Ouvrir un échange ordinaire : il est complet, comme avant.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : amélioré — un message ne part plus au correspondant d'un autre patient ; aucune donnée nouvelle

## Branches

> **Pré-flight** : bascule de `api-mail` chore/hpf-task-641-tests-de-l-epreuve-fils-de-conversation (task-641 en done-) → develop @4c898ea3.

- `api-mail` (pushed) : fix/hpf-task-646-fils-ne-plus-reunir-deux-echanges-sans — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-646-fils-ne-plus-reunir-deux-echanges-sans

## Develop log

- **Commits api-mail** : `8f766c9b` (correctif et tests), `5e23115c` (passe qualité). Aucun contrat, aucune migration, aucun écran.
- **Correctif** : une seule règle, `MailThreadLinks` (domaine), compare des identifiants **entiers**. Elle est lue par l'ouverture et la
  réponse (`ThreadMessageIds.CollectAsync`, `MailRepository.GetThreadAsync`), la liste hors ligne (`MailRepository`) et la liste connectée
  (`OnlineMailDataProvider`). Les deux copies privées de `RootOf` sont retirées. La recherche par morceau reste un premier tri en SQL.
- **Requêtes par page** : inchangé. `ThreadCountsScopedLoadTests` affirme désormais exactement 3 requêtes sur les messages.
- **Suites** : build 0 erreur. domain 473, application 5 288 (1 ignoré), infrastructure 801, api 1 600, intégration 1 996 verts et 19 ignorés
  sur 2 015 (5 lots en parallèle ; 2 018 listés : 3 tests explicites de contrat Annuaire hors total). 0 rouge, aucun `Skip` ajouté.
- **Passe `/simplify`** : relue en ligne sous les quatre angles, sans les quatre agents (consigne du coordinateur). Un nettoyage :
  `ThreadMessageIds.BareIds` remplace cinq copies de la même normalisation. Suites complètes jouées après ce nettoyage.
- **Contrats** (`contract_impact.py check`, code 0) : aucun impact pour api-mcp, client-mobile, client-angular.
- Aide : sans objet (comportement fiabilisé, aucun écran ni libellé changé).
- frontend-design : sans objet.
- Serena : utilisé (3 recherches). Appelants de `CollectAsync`, `Variants` et `IsDescendantOf` relus : aucun inattendu.
- **Prévention** (règle d'or) : `conventions/csharp.md`, entrée `identifiant-compare-entier`.
- Marqueur vert : api-mail `5e23115c`.

### Comportement → test → preuve rouge

Tests d'intégration sur la vraie pile (HTTP, PostgreSQL, Dovecot), sauf mention. « Rouge » : vu sur le code d'avant le correctif.

| Comportement | Test | Preuve rouge |
|---|---|---|
| **E1** réponse à ses seuls correspondants, lue dans le message envoyé | `TheReply_ToAThreadWhoseIdentifierContainsAnother_GoesToItsOwnCorrespondentOnly` (2 cas) | échange « 12 » ouvert : les deux correspondants figurent dans les destinataires. **Le cas « 112 » était déjà vert** : la contamination va dans un seul sens |
| **E2** chaque échange ne montre que ses messages | `OpeningAThreadWhoseIdentifierContainsAnother_ShowsItsOwnMessagesOnly` | les messages des deux échanges sont réunis |
| **E3** une ligne et un nombre juste par échange | `TheList_GivesEachLookalikeThreadItsOwnLineAndItsOwnCount` (connecté, hors ligne) | rouge dans les deux modes |
| **E3** les deux listes restent d'accord | `BothPathsKeepTwoThreadsApart_WhenOneIdentifierContainsTheOther` (dépôt réel) | rouge |
| **E4** le message non lu de l'autre échange le reste, en base et sur le serveur | `OpeningAThread_LeavesTheUnreadMessageOfALookalikeThreadUnread_InTheDatabaseAndOnTheServer` | lus `[T,T,T,T]` au lieu de `[T,T,F,F]` sur le serveur. Mutation (contrôle exact de `CollectAsync` neutralisé) : les trois assertions rouges |
| Réponse sans Message-ID comptée dans l'échange qu'elle cite | `AReplyWithoutMessageId_CountsInTheThreadItCites_NotInTheOneWhoseIdentifierIsContained` | rouge ; mutation (filtre en mémoire retiré) : 3 au lieu de 2 |
| Un échange réel de trois messages reste entier (chevrons, espaces, retours à la ligne) | `ARealThreadStaysWhole_WhateverTheWritingOfItsIdentifiers` (3 cas, dépôt réel) | rouge |
| La règle elle-même | `MailThreadLinksTests` (unitaires, domaine) | règle nouvelle |

### Graines de l'épreuve rejouées (générateur publié, copie jetable)

| Graine | `origin/develop` | `8f766c9b` |
|---|---|---|
| 20000030 | écart (R1, R2, R4, R7) | 0 écart, 64 vérifications |
| 30000009 | écart (R1, R4, R7) | 0 écart, 64 vérifications |
| 40000005 | écart (R1, R3, R4, R7) | 0 écart, 75 vérifications |
| 40000022 | écart (R1, R2, R3, R4, R7) | 0 écart, 75 vérifications |
| 40000028 | écart (R1, R2, R4, R7) | 0 écart, 50 vérifications |

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `5e23115c`.
- **Relecteur** : agent indépendant `reviewer`, diff complet (9 fichiers) et appelants hors diff. 0 bloquant, 4 suggestions.
- **Contrats** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (code 0).
- Aide : sans objet.
- Serena : utilisé (9 recherches de références), complété par `git grep`.
- **Règle 1b** : tenue. La table comportement → test → preuve rouge est celle du `## Develop log`, vérifiée comportement par comportement.
- **Requêtes SQL** : nombre inchangé. Aucun nouveau chemin n'ouvre une base de boîte (règle 14).
- **Écart de lettre avec la DoD (E1)** : elle demande le rouge sur la réponse à l'échange « 112 ». Ce cas était déjà vert, car la contamination ne
  va que dans un sens. Le rouge a été vu sur l'échange « 12 », le cas dangereux. Les deux cas sont testés.

#### Suggestions (non bloquantes, non corrigées)

- S1 — `ThreadCountsScopedLoadTests.cs:105` : la branche `@__roots` de l'assertion ne peut plus être atteinte.
- S2 — `ThreadCountConvergenceTests.cs:563` : le test du vrai fil ne lit pas aussi `ConversationRepository.GetThreadAsync` (la collecte est commune).
- S3 — `ConversationEndToEndTests.cs:1031` : le type `ThreadOfThree` sert aussi à des fils de deux messages.
- S4 — `MailRepository.cs:2340`, `OnlineMailDataProvider.cs:168` : un `References` sans aucun identifiant (`<>`) isole le message. Antérieur à la
  task, et l'ingestion ne produit pas cette valeur.

### Passage 2 (validation finale) — APPROVED

- api-mail `5e23115c` : build + tests, vert de /develop réutilisé. Aucun commit depuis l'approbation, `develop` déjà inclus.
- Contrats : aucun impact pour les trois consommateurs. Aide : sans objet. E2E : vert, socle + 0 scénario, catalogue inchangé.
- DoD : tous les critères tenus, avec l'écart de lettre sur E1 noté au passage 1.

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, 0 finding, couverture 99 % (0 ligne non couverte, 1 condition). Aucun correctif, 0 itération.
- Phase 2 (dette ancienne) : non jouée (facultative) ; les compteurs du projet ne bougent pas.
- Build Release vert, 9 rapports OpenCover importés.
- **1 test rouge sous couverture** : `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed`, un test de budget de temps
  sans lien avec la task, que l'instrumentation ralentit (déjà connu sur forge-1). Il est vert sans couverture, sur ce même code (`5e23115c`,
  suite complète de `/develop`). Le marqueur vert reste celui de `/develop`.

### KPIs qualité (baseline → final)

| Métrique | Baseline (2026-12-31) | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | ERROR (task-640) | OK | ↑ |
| New coverage | 100 % | 99 % | −1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 11 | 11 | 0 |
| Coverage (projet) | 97,5 % | 97,6 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 50,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `5e23115c` (base `origin/develop`)
- Projets de tests : `mss.mail.domain.tests` (entier), `mss.mail.application.tests` (en partie : 7 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 623 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/OnlineMailDataProvider.cs` | 13 | 30 | 1 | 29,5 % | 1 |
| `src/Domain/Rules/MailThreadLinks.cs` | 15 | 0 | 0 | 100,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs` | 44 | 17 | 17 | 56,4 % | 10 |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs` | 14 | 0 | 21 | 40,0 % | 12 |

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Services/Implementation/OnlineMailDataProvider.cs` (2), `src/Domain/Rules/MailThreadLinks.cs` (6), `src/Infrastructure/Repositories/MailDb/MailRepository.cs` (66), `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs` (2).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.domain.tests`, `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Application/Services/Implementation/OnlineMailDataProvider.cs:162` | Survived | Linq method mutation (FirstOrDefault() to First()) | `…s).FirstOrDefault` → `…s).First` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2337` | Survived | Linq method mutation (FirstOrDefault() to First()) | `…s).FirstOrDefault` → `…s).First` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2651` | Survived | Conditional (true) mutation | `rootExists ? ids.Append(rootId) : ids` → `(true?ids.Append(rootId) :ids)` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2651` | Survived | Linq method mutation (Append() to Prepend()) | `ids.Append` → `ids.Prepend` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2771` | Survived | Logical mutation | `…!= null && variants.Contains(m.Message…` → `…!= null \|\| variants.Contains(m.Messa…` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2777` | Survived | Logical mutation | `…!= null && variants.Contains(m.InReply…` → `…!= null \|\| variants.Contains(m.InRep…` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:5488` | NoCoverage | Logical mutation | `…plyTo!) \|\| (m.References != null && …` → `…plyTo!) && (m.References != null && ba…` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:5488` | NoCoverage | Logical mutation | `…ageId!) \|\| variants.Contains(m.InRep…` → `…ageId!) && variants.Contains(m.InReply…` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:5490` | NoCoverage | Logical mutation | `…!= null && bareIds.Any(id => m.Referen…` → `…!= null \|\| bareIds.Any(id => m.Refer…` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:5490` | NoCoverage | Equality mutation | `m.References != null` → `m.References == null` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:5490` | NoCoverage | Linq method mutation (Any() to All()) | `bareIds.Any` → `bareIds.All` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:56` | NoCoverage | Logical mutation | `…ageId)) && !links.Overlaps(processedId…` → `…ageId)) \|\| !links.Overlaps(processed…` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:56` | NoCoverage | Negate expression | `!processedIds.Contains(Bare(mail.Messag…` → `!(!processedIds.Contains(Bare(mail.Mess…` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:56` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!processedIds.Contains(Bare(mail.Messag…` → `processedIds.Contains(Bare(mail.Message…` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:56` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!links.Overlaps(processedIds)` → `links.Overlaps(processedIds)` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:58` | NoCoverage | Statement mutation | `continue;` → `;` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:61` | NoCoverage | Statement mutation | `allMessageIds.UnionWith(links);` → `;` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:62` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!string.IsNullOrEmpty(mail.MessageId)` → `string.IsNullOrEmpty(mail.MessageId)` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:62` | NoCoverage | String mutation | `string.IsNullOrEmpty(mail.MessageId)` → `(mail.MessageId!=null)` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:62` | NoCoverage | String mutation | `string.IsNullOrEmpty(mail.MessageId)` → `(mail.MessageId!="")` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:64` | NoCoverage | Statement mutation | `allMessageIds.Add(mail.MessageId);` → `;` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:74` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!processedIds.Contains(id)` → `processedIds.Contains(id)` |
| `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:154` | NoCoverage | String mutation | `string.Empty` → `"Stryker was here!"` |

Autres survivants (reste des méthodes touchées) : 63.

## E2E log

Socle + 0 scénarios créés (aucun scénario ajouté ni monté de version).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 51 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 48 s |

- Phases : mobile — montage 161 s, suite 55 s, parité 1 s, démontage 2 s ; angular — suite 65 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ `5e23115c`, identique à `origin/develop`
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/476 — `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-646 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| /develop | ok | 39 min 34 s | 8 (4 min 14 s) | 27 (1 h 03 min) | — | api-mail 8B/27T |
| /review-code | ok | 3 min 07 s | — | — | — | — |
| /sonar | ok | 23 min 19 s | 1 (1 min 55 s) | 1 (18 min 47 s) | 2 (1 min 31 s) | api-mail 1B/1T |
| /mutation | ok | 10 min 29 s | — | — | — | mutation ×1 (10 min 23 s) |
| /lint-angular | skipped | 0.2 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 4 min 19 s | — | — | — | e2e ×2 (3 min 52 s) |
| /review | ok | 51 s | — | — | — | — |
| /tech-writer | ok | 42 s | — | — | — | — |
| **Total cycle** | | **1 h 23 min** | **9 (6 min 10 s)** | **28 (1 h 22 min)** | **2 (1 min 31 s)** | |

## Merged

Mergée le 2027-01-02 par l’humain (`/merge 644 646 --i-tested`). Nuit e2e du 2027-01-01 : verte.

- api-mail : `643dc4dfa185b58c2282d1854649a989f1653a1f` (PR #476) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53212973043
- Code assemblé (develop + 644 + 646) contrôlé avant le merge : 8 188 tests unitaires verts ; intégration, un seul rouge sur 2 029,
  `AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge aussi sur `develop` sans les deux PR (4 fois sur 4, lancé seul).
