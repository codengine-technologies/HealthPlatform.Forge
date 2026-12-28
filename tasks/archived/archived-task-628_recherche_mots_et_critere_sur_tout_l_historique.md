# task-628 — [BUG] Des mots avec un critère ne trouvent que les messages récents

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, courant)
**Epic**: E022
**Origine**: épreuve du 2026-12-27, constats E1 et E7 (`Docs/audits/epreuves/2026-12-27-recherche-filtres/rapport.md`)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous cherchez un compte rendu ancien. Vous tapez le nom du patient et vous cochez « Avec pièce jointe ».

### Le problème

L'application répond « Aucun résultat », alors que le message est dans votre boîte. Sans la case cochée, il apparaît.

Elle regarde d'abord les messages les plus récents qui ont une pièce jointe, puis cherche le nom parmi eux seulement. Un
message plus ancien n'est jamais examiné. Il en va de même avec « Non lus », une période ou tout autre critère.

### Le risque pour vous

- Vous concluez qu'un résultat n'est pas arrivé, alors qu'il est là.
- Dans weda2, « Sélectionner tous les résultats » peut prendre des messages que la liste ne vous a jamais montrés. Une
  action groupée porte alors sur un message que vous n'avez pas vu.
- Dans weda2, « Voir plus » peut sauter un message.

### Le comportement attendu

Un critère réduit les résultats, il n'en cache aucun. La liste, « Voir plus » et « Sélectionner tous » désignent
exactement les mêmes messages.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Des mots et un critère cherchent ensemble dans tout l'historique de la boîte, quels que soient la taille de la page et le
nombre de messages qui respectent le critère.

## Règles métier

- **R1** — Un message qui contient tous les mots et respecte tous les critères est toujours trouvé, quel que soit son âge
  (décision humaine du 2026-12-27 ; étend RG-E022-03 aux critères).
- **R2** — Aucun message rendu ne contredit un critère, résultats « proches » compris.
- **R3** — De page en page, chaque résultat apparaît une fois et une seule, dans un ordre qui ne change pas d'une page à
  l'autre. « Sélectionner tous les résultats » désigne exactement ces messages.
- **R4** — « Aucun résultat » est vrai. Une réponse incomplète se signale comme telle, résultats « proches » compris.
- **R5** — L'ordre des groupes ne change pas : tous les mots, puis une partie des mots, puis les résultats proches.

## Ce qui est établi

Révision `1caffbf1` d'api-mail. Constats exécutés sur la vraie route et une vraie base PostgreSQL.

- **Cause unique** — `SemanticSearchService.cs:95` : avec des mots, `SearchByFiltersAsync` ne rend que les `pageEnd * 10`
  messages les plus récents qui respectent le critère. Les résultats des mots sont ensuite croisés avec cette liste.
- **Seuil** : 150 messages en pages de 15, 250 en pages de 25, 500 sur mobile (50 résultats demandés). La boîte cible compte
  environ 10 000 messages.
- **Page suivante et sélection complète** : la fenêtre grandit avec la page, donc l'ensemble examiné change d'une demande à
  l'autre. D'où les messages sautés et la sélection plus large que la liste.
- **Résultats proches** : le moteur de sens lit deux fois la fin de page, sans le critère, puis on croise. Un résultat
  proche conforme peut manquer.
- **Rejeux** : graines 20000127 (E1), 10000276 (réponse dite complète à tort), 30000190 (E7).

Lu dans le code, non exécuté : mobile demande 50 résultats et n'a ni page suivante ni sélection de tous les résultats.

## Périmètre

La route `POST /api/v1/search/semantic`, avec des mots et au moins un critère. Aucun changement de contrat attendu ; les
clients ne changent que par leurs tests e2e.

**Hors de la task** :
- E2, De et Objet sensibles aux accents : task-629 ;
- E3 (« À ou Cc » par nom), E4 (mot ignoré), E5 (ancienne numérotation) et E6 (historique partagé) ;
- l'arrêt du mobile à 50 résultats, et « Non lus » / « Lus » dans la liste d'un dossier.

## Pistes de correction

- Appliquer le critère et les mots **dans la même requête**, avant toute limite. La requête des mots est déjà composable
  avec le dossier (`SearchTextSchema.MatchesSql`) : le critère s'y joindrait de la même façon.
- Ne pas se contenter de relever le facteur 10 : le défaut reviendrait sur une boîte plus grande.
- Garder une seule écriture des critères, commune à la recherche avec et sans mots.
- Résultats proches : appliquer le critère avant la coupe. Vérifier que l'index vectoriel sert encore et rend assez de
  voisins quand le critère est rare.
- Tri par date : départager les messages de même date, sinon deux pages peuvent se recouvrir.

## Definition of Done

- [x] Build et suite complète d'api-mail verts.
- [x] Test d'intégration de bout en bout pour `POST /api/v1/search/semantic` : un message plus ancien que `10 × la fin de
      page` messages respectant le critère est dans `Hits`, pour « Non lus », « Avec pièce jointe » et une période ; un
      message qui porte le mot sans respecter le critère n'y est pas. Vu rouge (règle 1b).
- [x] Test d'intégration de bout en bout de la même route : parcourue de page en page, la réponse rend chaque message une
      fois, dans l'ordre d'une demande unique, et la demande de sélection complète rend le même ensemble. Vu rouge (règle 1b).
- [x] Test d'intégration de bout en bout : la réponse est complète quand tout est rendu, et signalée incomplète quand un
      résultat manque, résultats proches compris (R4). Vu rouge (règle 1b).
- [x] Les tests S1, S4 et S10 de `RechercheTestsAjoutes.cs.txt` (dossier de l'épreuve) sont repris dans api-mail, chacun vu
      rouge sur son défaut. Si le correctif rend S4 sans objet, le `## Develop log` le dit et R4 garde son test.
- [x] La règle devient un test permanent : cas générés, réduits, graine fixe, boîtes qui **dépassent** les limites du code.
- [x] L'épreuve rejouée sur les graines 20000127, 10000276 et 30000190 ne montre plus d'écart d'E1 ni d'E7.
- [x] **Vitesse** : temps de la recherche avec mots et critère mesuré avant et après, sur une boîte d'au moins 10 000
      messages, pour un critère large (« Avec pièce jointe ») et un critère rare, première page et sélection complète.
      Mesures et plans SQL au `## Develop log`. Un temps après correctif supérieur au double d'avant est signalé en tête de la PR.
- [x] Scénario E2E-SEARCH-017 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis` : des mots et un
      critère trouvent un message plus ancien que les messages récents qui respectent le critère.
- [x] Scénario E2E-SEARCH-018 ajouté, `angular: requis`, `mobile: non-applicable` (la sélection de tous les résultats n'existe
      pas sur mobile) : avec un critère, « Voir plus » jusqu'au bout et « Sélectionner tous les résultats » désignent les mêmes
      messages.
- [x] Trou du filet : les deux scénarios prouvés rouges sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`. Une
      petite page suffit à passer sous la limite sans remplir la boîte (réglage `pageSize`, comme E2E-SEARCH-006 ; sur
      mobile, réduire `maxResults` dans la requête interceptée).
- [x] Prévention consignée dans `conventions/csharp.md` : une limite posée avant un croisement cache des résultats.
- [x] Aucun terme cherché ni donnée de santé dans les logs. Trace de recherche inchangée, au nom de la personne réelle.

## Manual Test Plan

Monter la task sur le poste : `/recette task-628`. Prendre la boîte de test qui contient le plus de messages.

1. Dans weda2, sans critère, chercher un mot rare porté par un message **ancien** qui a une pièce jointe. Il apparaît.
2. Ajouter « Avec pièce jointe » et relancer. **Attendu** : le message est toujours là.
3. Recommencer avec une période large, puis avec « Non lus » sur un message ancien non lu.
4. Chercher un mot fréquent avec un critère. Cliquer « Voir plus » jusqu'au bout. **Attendu** : aucun doublon, et le nombre
   final est celui de « Sélectionner les N résultats de la recherche ».
5. Sur mobile, refaire les étapes 1 à 3. **Attendu** : même message trouvé. La limite de 50 résultats affichés demeure.
6. Vérifier que la recherche ne paraît pas plus lente qu'avant.

Le défaut n'est visible que si plus de 150 à 500 messages plus récents respectent le critère, selon la taille de page.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'une recherche existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun changement d'identité ; l'INS n'est ni affichée ni journalisée
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; la donnée lue appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — chaque recherche tracée au nom de la personne réelle, avec son rôle, 3 653 jours ; ni terme
  ni identité de patient dans la trace
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches

> **Pré-flight** : bascule de `api-mail` (task-625 en done-) → develop @1caffbf1 ; `client-mobile` (task-625 en done-)
> → develop @25fc8c7b ; `client-angular` (task-625 en done-) → feature/nova-mss-weda-integration @72f48c74.

- `api-mail` (pushed) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l
- `client-mobile` (pushed) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l
- `client-angular` (pushed, TFS) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — depuis feature/nova-mss-weda-integration

> **Recalage du 2026-12-28** : l'humain a rebasé `feature/nova-mss-weda-integration` (nouvelle tête `d956e386`). La branche
> `client-angular` y est recalée par un commit de fusion : `4bc0df89` → `6af9f00c`, sans push forcé. Le changement de la task est
> identique. Rejoués sur la nouvelle base : build weda2, 2 686 tests weda2, 3 028 tests mss-lib, types du scénario e2e, verts.
> `/e2e` non rejoué.

## Develop log

**Cause corrigée.** Le critère et les mots passent dans la même requête, avant toute limite. Une seule écriture des critères
(`InScope`, `SemanticSearchRepository.Criteria.cs`) sert la recherche par mots, par sens et par critère seul. Plus aucun
croisement en mémoire.

- **Résultats proches** : l'index vectoriel lit 300 voisins, puis le critère s'applique. Si cette coupe a pu perdre un
  message, la recherche répond par la voie exacte, sans index. Le choix ne dépend pas de la page demandée.
- **Ordre total** : à égalité, le plus récent d'abord, puis l'uid, puis le dossier, dans le SQL et en mémoire. Un message
  trouvé par son corps et par un document prend le rang du plus proche des deux.
- Paramètres de nom de patient jamais utilisés retirés des recherches vectorielles.
- `Serena : utilisé (4 recherches)` — chaque méthode de recherche du dépôt a un seul appelant de production.
- `frontend-design : sans objet` — les clients ne changent que par leurs tests e2e.
- `contract_impact.py check` : aucun impact pour api-mcp, client-mobile et client-angular. Aucun contrat modifié.

### Preuves rouges (règle 1b)

`SearchWordsAndCriterionIntegrationTests` (12 cas) : vraie route, vraie base PostgreSQL. **9 cas rouges sur l'ancien code** :
les 3 critères (« Non lus », « Avec pièce jointe », période), les messages de même instant, la lecture page après page avec la
sélection complète, les 3 graines, et S4. Les 3 autres, et les tests de l'index, sont vus rouges par mutation :

| Défaut réinjecté (copie jetable) | Test rouge |
|---|---|
| Mots coupés avant le critère | S1 `MailsOlderThanManyMatchesThatBreakTheCriterion_AreAllFound`, 3 graines |
| Parcours de l'index sans le critère | `SemanticSearch_WithACriterion_WithinTheReachOfTheIndex_ReturnsOnlyTheMailsOfTheCriterion` |
| Tri par date inversé | S10 `CriterionOnly_ReturnsTheMostRecentFirst` |
| Parcours coupé gardé tel quel | `SemanticSearch_WithACriterion_BeyondTheReachOfTheIndex_LosesNoMail` |
| Réponse incomplète non signalée | `SimilarResults_SayTheyAreIncomplete_UntilTheLastOneIsRendered`, S10, page après page, 3 graines, 2 tests d'index |

**S4** (`ASimilarMailBehindCloserOnesThatBreakTheCriterion_IsFound_AndTheAnswerIsComplete`) : son résultat attendu change avec
le correctif. L'épreuve attendait une réponse signalée incomplète ; désormais le message est trouvé et la réponse est complète.
R4 garde son propre test, `SimilarResults_SayTheyAreIncomplete…`.

**Test permanent** : `GeneratedMailboxes_WordsAndCriteria_FindEveryMail_OnlyThem_Once`, boîtes générées au-delà des limites du
code, réduites en cas d'échec, graines fixes 20000127, 10000276 et 30000190.

### E2e

- E2E-SEARCH-017 (mobile et Angular) et E2E-SEARCH-018 (Angular) : **rouges sur l'ancien api-mail** (message introuvable ;
  « Voir plus » n'ajoute rien, 3 messages sur 7), **verts sur le correctif**. Sur mobile, SEARCH-001, 002, 003 et 016
  rejoués verts aussi.
- Trou du filet consigné dans `conventions/e2e.md`.

### Épreuve rejouée

Graines 20000127, 10000276 et 30000190 : plus aucun écart d'E1 ni d'E7. Campagne de 3 × 300 s, 1 999 cas : aucun écart d'E1 ni
d'E7. Les écarts restants sont ceux d'E2 à E6, hors de la task. La carte graphify n'était pas disponible.

### Vitesse — boîte de 10 000 messages, médiane de 7 mesures

> ⚠️ **Plus du double d'avant** sur la première page avec un critère large : 177 → 422 ms (mot fréquent) et 74 → 281 ms (mot
> rare). Aussi 52 → 120 ms pour un mot rare et un critère rare. L'ancienne réponse était incomplète : 5 résultats sur 25 pour
> le mot rare et le critère large, 1 sur 12 pour le critère rare. La sélection complète est partout plus rapide avec un critère.

Thème courant (sens proche de beaucoup de messages) :

| Recherche | Première page avant → après | Sélection complète avant → après |
|---|---|---|
| Mot fréquent, sans critère | 213 → 222 ms | 832 → 802 ms |
| Mot fréquent, « Avec pièce jointe » (large) | 177 → **422 ms** | 739 → 423 ms |
| Mot fréquent, biologie anormale (rare) | 222 → 240 ms | 663 → 218 ms |
| Mot rare, sans critère | 62 → 62 ms | 616 → 721 ms |
| Mot rare, « Avec pièce jointe » | 74 → **281 ms** | 707 → 271 ms |
| Mot rare, biologie anormale | 52 → **120 ms** | 692 → 87 ms |

Thème rare :

| Recherche | Première page avant → après | Sélection complète avant → après |
|---|---|---|
| Mot fréquent, sans critère | 187 → 200 ms | 695 → 837 ms |
| Mot fréquent, « Avec pièce jointe » | 216 → 266 ms | 683 → 252 ms |
| Mot fréquent, biologie anormale | 215 → 231 ms | 682 → 199 ms |
| Mot rare, sans critère | 61 → 54 ms | 482 → 677 ms |
| Mot rare, « Avec pièce jointe » | 70 → 131 ms | 633 → 104 ms |
| Mot rare, biologie anormale | 43 → 83 ms | 530 → 63 ms |

Plans SQL après correctif :

- **Index vectoriel** : `Index Scan using IX_MailContents_Embedding_…`, `Limit` à 300 lignes (30 à 60 ms), puis jointure avec
  les critères.
- **Voie exacte, contenus** (149 ms) : `Limit → Sort (top-N heapsort, 4 000 lignes) → Hash Join` entre `Seq Scan on
  MailContents` (10 000 lignes) et `Hash Semi Join` `Mails` × `MailAttachments` (4 000 lignes). La distance n'est calculée
  que pour les 4 000 messages du critère.
- **Voie exacte, documents** (85 ms) : même forme, avec un `HashAggregate` par message (1 333 lignes).
- **Mots** : `Bitmap Index Scan` sur l'index `SearchText` (environ 120 ms).

### Passe qualité (`/simplify`)

- **Régression du correctif trouvée et corrigée** : sans critère, un message aux nombreux documents proches raccourcissait la
  liste lue de l'index, et la réponse se disait complète. Test
  `SemanticSearch_AMailWhoseDocumentsFillTheReach_NeverClaimsACompleteAnswer`, vu rouge sur le commit précédent.
- **Efficacité** : le seuil de similarité se vérifie sur les lignes lues (718 → 422 ms et 460 → 281 ms, mêmes résultats).
- Tri commun aux deux voies exactes, pagination commune des tests, `LikePattern` supprimé.
- **Écarté** : normaliser les filtres dans le service changeait un avertissement figé par un test existant.

### Validation

- **api-mail** : build 0 erreur. Tests unitaires : 7 959 verts, 1 ignoré. Intégration : 1 815 verts, 18 ignorés, 0 rouge
  (quatre lots parallèles).
- **client-mobile** : build vert, 2 612 tests verts.
- **client-angular** : build et tests verts ; Nx a repris 12 projets sur 13 de son cache, leurs sources n'ayant pas changé.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- `approved at` : api-mail `8da149e8`, client-mobile `75ac875e`, client-angular `4bc0df89`.
- Relecteur indépendant : agent `reviewer`. 0 bloquant, 7 suggestions.
- `Serena : utilisé (9 recherches)`
- Contrats (`contract_impact.py check`) : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.
- Catalogue : E2E-SEARCH-017 et 018 présents en version 1. Aucun fichier de test au nom générique.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| R1, message ancien trouvé (3 critères) | `AMailOlderThanEveryRecentMailOfTheCriterion_IsFound` | ancien code |
| R1 et R2, mots coupés avant le critère (S1) | `MailsOlderThanManyMatchesThatBreakTheCriterion_AreAllFound` | mutation |
| R3 et R5, pages et sélection complète | `PageAfterPage_EachResultComesOnce_AndTheFullSelectionIsTheSameSet` | ancien code |
| R3, messages du même instant | `CriterionOnly_OnMailsOfTheSameInstant_PagesDoNotOverlap` | ancien code |
| Critère seul, plus récent d'abord (S10) | `CriterionOnly_ReturnsTheMostRecentFirst` | mutation |
| R4, proche trouvé et réponse complète (S4) | `ASimilarMailBehindCloserOnesThatBreakTheCriterion_IsFound_AndTheAnswerIsComplete` | ancien code |
| R4, réponse signalée incomplète | `SimilarResults_SayTheyAreIncomplete_UntilTheLastOneIsRendered` | mutation |
| Index vectoriel, au-delà et dans sa portée | `SemanticSearch_WithACriterion_BeyondTheReachOfTheIndex_LosesNoMail`, `…_WithinTheReachOfTheIndex_…` | mutation |
| Index sans critère, incomplétude signalée | `SemanticSearch_AMailWhoseDocumentsFillTheReach_NeverClaimsACompleteAnswer` | commit précédent |
| Règle permanente | `GeneratedMailboxes_WordsAndCriteria_FindEveryMail_OnlyThem_Once` | ancien code et mutations |

#### Suggestions, non bloquantes

- **S2** — le commentaire de l'index dit « tous les proches » ; le parcours est approché (rappel mesuré de 97,5 %).
- **S3** — `UnreadPagesAsync` n'affirme pas que la dernière page se dit complète.
- **S4** — deux commentaires périmés (`SemanticSearchService.cs:525`, voies exactes « every row of the folder »).
- **S6** — les e2e 017 et 018 comptent les messages plus récents sans vérifier leur date.
- **S7** — critère seul : les messages sans date passent en premier (préexistant).

#### Arbitrage humain

- **S1** — sans critère, un message aux très nombreux documents proches peut empêcher « Voir plus » d'avancer, la réponse
  restant signalée incomplète. Préexistant, rare, hors périmètre. Recommandation : une task séparée par `/po`.
- **S5** — vitesse : plus du double d'avant sur la première page avec un critère large, et avec un critère rare pour un mot
  rare. Recommandation : accepter, l'ancienne réponse était incomplète et le temps reste sous 0,5 s.

### Passage 2 (validation finale) — APPROVED

- Code relu depuis l'approbation : une ligne d'api-mail (`6d61377f`, `NearestAsync` statique). Clients inchangés. 0 bloquant.
- Build + tests : vert de /sonar réutilisé (api-mail `6d61377f`), vert de /develop réutilisé (client-mobile `75ac875e`,
  client-angular `4bc0df89`).
- `Serena : utilisé (1 recherche)`. Contrats : aucun impact pour les trois consommateurs. E2e vert, socle + 017 et 018.
- Branches à jour de leur base d'intégration : aucune fusion nécessaire.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,5 % (cible 95 %), 0 ligne neuve non couverte, 0 hotspot.
- Phase 1 — Issues fixées : 1 code smell, CA1822 (`NearestAsync` rendue statique, commit `6d61377f`). Aucun test à ajouter.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Build / tests : ✓ verts en Release avec couverture sur `6d61377f`, 8 rapports (9 774 verts, 0 échec, 19 ignorés).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 100,0 % | 98,5 % | -1,5 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : 32,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `6d61377f` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 9 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 549 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/SemanticSearchService.cs` | 54 | 30 | 0 | 64,3 % | 10 |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Criteria.cs` | 0 | 0 | 2 | 0,0 % | 2 |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs` | 1 | 0 | 85 | 1,2 % | 58 |

Score nul sur peu de mutants, à lire avec prudence : `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Criteria.cs`.

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Models/EmailContentWithEmbedding.cs`, `src/Application/Models/SemanticSearchResult.cs`, `src/Application/Services/Repository/ISemanticSearchRepository.cs`, `src/Infrastructure/Repositories/MailDb/VectorIndexSchema.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs` (45).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Application/Services/Implementation/SemanticSearchService.cs:104` | Survived | Linq method mutation (Min() to Max()) | `Math.Min` → `Math.Max` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:104` | Survived | Arithmetic mutation | `pageEnd + 1` → `pageEnd - 1` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:158` | Survived | Arithmetic mutation | `options.Offset + options.MaxResults` → `options.Offset - options.MaxResults` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:160` | Survived | Arithmetic mutation | `pageEnd + 1` → `pageEnd - 1` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:162` | Survived | Statement mutation | `window.Capped(filterResults.Count, page…` → `;` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:184` | Survived | Arithmetic mutation | `…esults) * 2` → `…esults) / 2` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:184` | Survived | Arithmetic mutation | `options.Offset + options.MaxResults` → `options.Offset - options.MaxResults` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:654` | Survived | Linq method mutation (ThenBy() to ThenByDescending()) | `… .ThenBy` → `… .ThenByDescending` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:654` | Survived | Linq method mutation (ThenByDescending() to ThenBy()) | `… .ThenByDescending` → `… .ThenBy` |
| `src/Application/Services/Implementation/SemanticSearchService.cs:654` | Survived | Linq method mutation (ThenByDescending() to ThenBy()) | `… .ThenByDescending` → `… .ThenBy` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Criteria.cs:31` | NoCoverage | Equality mutation | `filters is null` → `filters is not null` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Criteria.cs:32` | NoCoverage | Block removal mutation | `{ return mails; }` → `{}` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:213` | NoCoverage | Object initializer mutation | `…torHit { Uid = m.Uid, FolderPath = m.F…` → `…torHit {}` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (Take() to Skip()) | `…rPath) .Take` → `…rPath) .Skip` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (ThenBy() to ThenByDescending()) | `… .ThenBy` → `… .ThenByDescending` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (ThenByDescending() to ThenBy()) | `… .ThenByDescending` → `… .ThenBy` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (ThenByDescending() to ThenBy()) | `… .ThenByDescending` → `… .ThenBy` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (ThenBy() to ThenByDescending()) | `… .ThenBy` → `… .ThenByDescending` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:230` | NoCoverage | Linq method mutation (OrderBy() to OrderByDescending()) | `hits .OrderBy` → `hits .OrderByDescending` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:232` | NoCoverage | Equality mutation | `h.SentDate == null` → `h.SentDate != null` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:239` | NoCoverage | Linq method mutation (TakeWhile() to SkipWhile()) | `rows.TakeWhile` → `rows.SkipWhile` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:239` | NoCoverage | Equality mutation | `h.Distance <= search.MaxDistance` → `h.Distance > search.MaxDistance` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:239` | NoCoverage | Equality mutation | `h.Distance <= search.MaxDistance` → `h.Distance < search.MaxDistance` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:245` | NoCoverage | Null coalescing mutation (remove left) | `hit.FolderPath ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:245` | NoCoverage | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:313` | NoCoverage | Object initializer mutation | `…torHit { Uid = g.Key.Uid, FolderPath =…` → `…torHit {}` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:313` | NoCoverage | Linq method mutation (Min() to Max()) | `g.Min` → `g.Max` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:348` | NoCoverage | Conditional (true) mutation | `search.Filters is null ? search.MaxResu…` → `(true?search.MaxResults :VectorIndexSch…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:348` | NoCoverage | Conditional (false) mutation | `search.Filters is null ? search.MaxResu…` → `(false?search.MaxResults :VectorIndexSc…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:348` | NoCoverage | Equality mutation | `search.Filters is null` → `search.Filters is not null` |
| … | 40 de plus | | |

Autres survivants (reste des méthodes touchées) : 47.

## Lint log

### client-angular

- Seul fichier touché : `front/e2e/mss-e2e/specs/functional.e2e.ts` (projet Nx `mss-e2e`).
- Lint du module MSS (`tag:scope:mss`, base `origin/feature/nova-mss-weda-integration`) : 0 erreur.
- Fichier touché : 0 erreur, 8 avertissements antérieurs, aucun sur une ligne ajoutée.
- Itérations : 0 / 5. Aucun correctif, aucun commit.

## Lint mobile log

- `ng lint` : 0 erreur, 0 avertissement. Aucun correctif, aucun commit. Itérations : 0 / 5.
- Le seul fichier touché, `e2e/specs/functional.spec.ts`, est hors du périmètre d'`ng lint` (`src/**`) ; il compile (`tsc`).

## E2E log

Socle + 2 scénarios créés — E2E-SEARCH-017, E2E-SEARCH-018.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 2 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 59 s |

- Phases : mobile — montage 141 s, suite 54 s, parité 1 s, démontage 2 s ; angular — suite 96 s, parité 1 s.
- Code joué : api-mail `6d61377f`, client-mobile `75ac875e`, client-angular `4bc0df89`.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel). L'outil a signalé quatre ports encore occupés à la
  seconde du démontage ; ils étaient libres au contrôle suivant.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-SEARCH-017 | 1 | headless | Des mots et un critère trouvent un message plus ancien que les messages récents du critère | ✅ | ✅ |
| E2E-SEARCH-018 | 1 | headless | Avec un critère, « Voir plus » et « Sélectionner tous les résultats » désignent les mêmes messages | ✅ | — |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/460
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/170
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12914

Label `awaiting-human-merge` sur les trois. Ordre de merge : api-mail d'abord.

## Timings

*(généré par `tools/timing/report.sh --task task-628 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 35 s | — | — | — | — |
| /develop | ok | 1 h 38 min | 3 (56 s) | 8 (25 min 54 s) | — | api-mail 1B/6T, client-mobile 1B/1T, client-angular 1B/1T |
| /review-code | ok | 3 min 20 s | — | — | — | — |
| /sonar | ok | 59 min 32 s | 2 (3 min 45 s) | 10 (51 min 06 s) | 4 (2 min 34 s) | 2 itération(s), api-mail 2B/10T |
| /mutation | ok | 9 min 20 s | — | — | — | mutation ×1 (9 min 09 s) |
| /lint-angular | ok | 1 min 14 s | — | — | — | — |
| /lint-mobile | ok | 31 s | — | — | — | — |
| /e2e | ok | 9 min 51 s | — | — | — | e2e ×2 (4 min 03 s) |
| /review | ok | 1 min 27 s | — | — | — | — |
| /tech-writer | ok | 33 s | — | — | — | — |
| /merge | ok | 9 min 15 s | — | — | — | — |
| **Total cycle** | | **3 h 14 min** | **5 (4 min 41 s)** | **18 (1 h 17 min)** | **4 (2 min 34 s)** | |

Autres commandes mesurées : lint ×2 (1 min 10 s)

## Merged

- 2026-12-28, par `/merge 628 --i-tested`.
- **api-mail** #460 : squash `98179655f940d0179788ee1ee70440e3a5a48cda`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52332128320
- **client-mobile** #170 : squash `d84d02b0a361214d3f5d2d90f1dd7c9825f8ab06`. CI `develop` verte :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52332161513
- **client-angular** 12914 : squash `d4fc2f7713361155c4d322ec6e969597ef923767` sur `feature/nova-mss-weda-integration`.
- **Nuit e2e** : 2026-12-28 verte, avant ce merge.
- **Assemblage avec task-625 et task-627**, contrôlé avant le merge sur les arbres exacts de `develop` : build api-mail sans
  erreur, tests verts (application 5 223, infrastructure 773, recherche en intégration 316) ; types du scénario e2e mobile
  verts. Suite d'intégration complète et `/e2e` non rejoués.
- Branches de la task supprimées. Aucune branche staging.
