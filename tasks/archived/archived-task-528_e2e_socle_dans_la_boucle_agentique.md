# todo-task-528 — e2e : un socle minimal dans la boucle agentique, les suites complètes la nuit seulement

**Repos**: forge, api-mail, client-mobile, client-angular *(forge : `agents/e2e.md`, `.claude/commands/e2e.md`,
`.claude/commands/review.md`, `agents/develop.md`, `agents/po.md`, `agents/merge.md`, `.claude/commands/merge.md`,
`.claude/commands/forge.md`, `Tools/e2e/lane_cache.py`, `Tools/e2e/lot.py` (retiré), `CLAUDE.md` ; api-mail : catalogue
`Api/Mail/e2e/scenarios.yml` et porte `tests/mss.mail.e2e` ; client-mobile et client-angular : tag `@socle` sur les
tests du socle)*
**Reprises**: 2
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune — prérequis de première nuit verte de task-527 levé par décision humaine du 2026-12-13. La nuit complète et le refus de merge sur nuit rouge restent en vigueur.
**Poste**: exception Orca Windows autorisée pour la 528 dans cette session, contrôles explicites et relecture humaine du plan de contrôle avant envoi.
**Epic**: E018

> Demande humaine du 2026-12-12 : « réserver un test e2e minimaliste pour la boucle agentique (connexion, réception,
> lecture, envoi) ».
>
> **Décision de l'humain, le 2026-12-13** (elle remplace les arbitrages posés plus tôt le même jour) : « je veux sortir
> les tests e2e complets de la boucle agentique, et refuser les merges uniquement si les tests nocturnes complets ont un
> état rouge. Dans la boucle on conserve un test e2e minimaliste et c'est tout. » Concrètement :
> - **dans la boucle** (`/e2e` de chaque task) : **le socle, plus les scénarios que la task crée** (précisé par
>   l'humain le même jour : « il faut que les tests e2e socle intègrent en plus ceux qu'une task crée »). Un scénario
>   dont la task monte la `version` est traité comme créé : son comportement attendu est nouveau. Jamais les suites
>   complètes ;
> - **le mode lot est retiré** (`/e2e --lot`, label `awaiting-e2e-lot`). Le socle se joue déjà dans chaque task, et le
>   label était un refus de merge sans lien avec la nuit ;
> - **socle** : les quatre gestes seulement (connexion, réception, lecture, envoi) ;
> - **merge** : la seule condition e2e de `/merge` est l'état de la dernière nuit complète (task-527, règle 8).
>
> ⚠️ **Cette task change trois règles de `CLAUDE.md`** :
> - « `/e2e` bloquant sans exemption » ;
> - le scénario e2e comme test d'intégration d'un parcours (règle 1b, côté frontend) ;
> - l'« E2E au lot » de `/forge`.
>
> Ce sont des changements de chaîne : l'humain relit le diff du plan de contrôle avant le push (règle d'or 7).

## Objectif

Dans la boucle agentique, `/e2e` ne joue plus que le **socle** (les parcours vitaux du médecin, sur les deux
clients) et les **scénarios que la task crée**. Une task verte passe d'environ 30 min d'e2e à environ 5 à 8 min. Les suites complètes et la parité complète au catalogue se
jouent chaque nuit sur les branches de référence (task-527), et seule une nuit rouge refuse un merge.

### Ce qui est établi

- **Le catalogue** (`Api/Mail/e2e/scenarios.yml`) compte 118 scénarios répartis en 30 domaines. Chaque test de client
  déclare son scénario par le tag `@E2E-…` et une annotation `version`.
- **Candidats du socle** :
  - `E2E-COMPOSE-001` : envoyer un message, le recevoir, le lire, le supprimer. Il couvre à lui seul envoi, réception
    et lecture ;
  - `E2E-INBOX-001` : la réception (sans ses filtres si un test plus court la couvre) ;
  - `E2E-DETAIL-001` : lecture d'un message ;
  - `E2E-AUTH-001` et `E2E-AUTH-002` : rester connecté à l'expiration du jeton, se déconnecter ;
  - côté Angular, l'entrée dans weda2 (`E2E-WEDA-001`).
- **La porte `gate`** contrôle la parité entre le catalogue et le rapport **exécuté** de chaque suite. Sur un rapport
  réduit au socle, tous les autres scénarios ressortiraient « manquants ». La porte doit donc connaître le périmètre
  joué.
- **Le mode lot** (`Tools/e2e/lot.py`, `/e2e --lot`, label `awaiting-e2e-lot` que `/merge` refuse) existe depuis le
  2026-12-12. Il est retiré par cette task.
- **Un scénario créé par la task doit être vu dans sa task.** Pour un parcours frontend, il tient lieu de test
  d'intégration (règle 1b) et doit être vu rouge puis vert (règle 1c). Le socle seul ne le jouerait jamais avant la
  PR : un scénario faux ne serait découvert que la nuit suivant le merge, et fermerait `/merge` pour tout le monde.

## Règles

1. **Le socle est déclaré au catalogue**, par un champ `socle: true` sur chaque scénario concerné. Chaque test de
   client qui implémente un scénario du socle porte le tag `@socle`. La porte vérifie que les deux concordent.
2. **Par task, `/e2e` joue le socle et les scénarios créés par la task**, sur les deux clients, sur un seul montage
   (task-519), avec `--grep "@socle|@E2E-…"`. Les scénarios créés sont ceux que le diff du catalogue ajoute, ou dont il
   monte la `version`, par rapport à `origin/develop`. Ils sont joués dans chaque client où le catalogue les déclare
   requis.
3. **La porte rend son verdict sur ce périmètre** : tests rouges et parité du socle et des scénarios créés. Le reste du
   catalogue est contrôlé la nuit. Le `## E2E log` dit « socle + N scénarios créés » et les nomme.
4. **Un rouge du périmètre bloque**, y compris un rouge déjà présent sur `develop`, et `/review` refuse une PR sans
   `## E2E log` vert. La quarantaine reste une décision humaine. La reprise d'un parcours rouge rejoue d'abord ses
   scénarios (`/develop`, étape 6b).
5. **Le mode lot est retiré** : `lot.py` et ses tests, la section « Mode lot » d'`agents/e2e.md`, l'appel en fin de
   run dans `.claude/commands/forge.md`, et le label `awaiting-e2e-lot` dans `/review`, `/forge` et `/merge`.
6. **`/merge` n'a qu'une condition e2e : la dernière nuit complète n'est pas rouge** (task-527, règle 8). Les autres
   conditions de `/merge` (`--i-tested`, CI verte, US complète, …) ne changent pas.
7. **Écrire un scénario reste dû, et il est vu dans sa task.** La DoD d'une US qui crée ou modifie un parcours garde
   sa ligne « Scénario E2E-… ajouté / versionné au catalogue, et implémenté dans chaque client requis ». Le scénario
   est joué par `/e2e` de la task (règle 2), puis chaque nuit avec les suites complètes.

## Definition of Done

- [x] Catalogue : champ `socle` décrit dans `Api/Mail/e2e/README.md` et vérifié par `ScenarioCatalogTests`. La liste du
      socle est arrêtée parmi les candidats, couvre connexion, réception, lecture et envoi, et compte le moins de tests
      possible, 15 au plus par client *(règle 1)*
- [x] Tag `@socle` posé dans `client-mobile` et `client-angular` sur les tests des scénarios du socle *(règle 1)*
- [x] Porte `gate` : un périmètre joué (socle + liste d'identifiants). La parité et le verdict portent sur ce
      périmètre, et un écart entre `socle: true` et le tag `@socle` est une erreur. Le mode complet reste disponible
      pour la nuit. Tests de l'outil, chaque cas vu rouge *(règles 1, 3)*
- [x] `/e2e` (`agents/e2e.md`, `.claude/commands/e2e.md`, `Tools/e2e/lane_cache.py`) calcule les scénarios créés depuis
      le diff du catalogue (identifiants ajoutés ou de `version` montée) et joue les voies avec ce `--grep`.
      L'empreinte de `lane_cache` inclut le périmètre, et le `## E2E log` le dit. Tests de la logique du calcul :
      scénario ajouté, version montée, scénario retiré (non joué), aucun scénario créé (socle seul), chaque cas vu
      rouge *(règles 2, 3)*
- [x] Mode lot retiré, sans référence restante (`git grep -n "awaiting-e2e-lot\|e2e --lot\|lot.py"` vide hors
      historique) *(règle 5)*
- [x] `/merge` : plus de refus sur `awaiting-e2e-lot`. La seule condition e2e est celle de task-527 *(règle 6)*
- [x] Preuve sur une task réelle : l'étape `/e2e` verte joue le socle et dure 8 min au plus (journal cité). Preuve, sur
      une branche d'essai qui ajoute un scénario hors socle : ce scénario est joué par `/e2e`, vu rouge puis vert
      *(règles 2, 3, 7)*
- [x] `CLAUDE.md` réécrit sur cinq points :
  - la section « `/e2e` — le filet fonctionnel » ;
  - la ligne frontend de la règle 1b et la règle 1c (scénario écrit et joué dans la task, puis chaque nuit) ;
  - « E2E au lot » dans la philosophie et la ligne `/forge` ;
  - la ligne `/e2e` du tableau des étapes ;
  - la ligne `/merge`.
  Ils disent le socle et les scénarios créés dans la boucle, les suites complètes la nuit seulement, et le refus de
  merge sur une nuit rouge seulement *(règles 2 à 7)*
- [x] `.claude/commands/review.md` (étape 4b) et `agents/develop.md` : le `## E2E log` attendu est celui du socle. La
      clause de DoD « scénario ajouté / versionné » reste vérifiée sur le diff du catalogue *(règles 4, 7)*
- [x] `agents/po.md` : une DOD ne demande un `/e2e` vert que pour un parcours médecin. Pour prouver qu'un backend
      démarre (AppHost, `.csproj`, lock file), elle demande le montage (`run.mjs --serve-only` et sa sonde de santé).
      Leçon de task-522, reprise de task-523, supprimée le 2026-12-13 parce que task-527 et task-528 la rendent sans
      objet
- [ ] **Suivi différé aux cinq prochaines tâches.** Mesure avant / après (règle d'or 5) : durée de l'étape `/e2e` sur les 5 tasks suivantes, comparée à la médiane
      d'environ 30 min, par `report.sh --last N`

## Manual Test Plan

1. Lancer `/start` sur une petite task qui touche api-mail et un écran mobile, et laisser la chaîne aller jusqu'à
   `/e2e`.
2. Attendu dans le `## E2E log` : « socle + N scénarios créés », les deux voies vertes, une durée d'étape de 8 min au
   plus.
3. Vérifier dans le rapport Playwright copié par l'étape que seuls les tests `@socle` et les scénarios créés par la
   task ont été joués.
4. La PR ouverte ne porte pas `awaiting-e2e-lot`.
5. Le lendemain matin : le compte rendu de nuit (task-527) montre les suites complètes sur `develop`. Si la nuit est
   verte, `/merge` accepte la PR ; si elle est rouge, il la refuse en nommant les scénarios rouges.

- [ ] Après les cinq tâches suivantes, comparer leurs durées E2E à la médiane de 30 min avec `Tools/timing/report.sh --last 5`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : non applicable — identités de test
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucun comportement du produit ne change
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable
- **AIPD / impact RGPD** : non applicable

## Notes techniques (orientations pour /develop, non contractuelles)

- Playwright accepte `--grep "@socle|@E2E-FOLDER-005|…"`. Les scénarios créés se calculent avec
  `git diff origin/develop -- Api/Mail/e2e/scenarios.yml` (identifiants ajoutés ou de `version` montée). `run.mjs` accepte déjà des options (`--serve-only`, `--with-angular`). Le plus
  simple est d'y faire passer un filtre jusqu'à `playwright test`.
- `/develop` peut toujours jouer à la main le scénario qu'il écrit (`--serve-only` puis `npx playwright test --grep
  "E2E-…"`) pour le mettre au point : c'est un outil de développement, pas une étape de la chaîne.

## Branches

- `forge` sur develop, relecture humaine avant envoi du diff.
- `api-mail` (pushed) : [feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique)
- `client-mobile` (pushed) : [feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique](https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique)
- `client-angular` (pushed, TFS) : feat/hpf-task-528-e2e-socle-dans-la-boucle-agentique — depuis feature/nova-mss-weda-integration.

## Timings

*(généré par `tools/timing/report.sh --task task-528 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 24 s | — | — | — | — |
| /develop | ok | 56 s | 3 (17 s) | 16 (13 min 34 s) | — | api-mail 1B/4T, forge 0B/8T, client-angular 1B/2T, client-mobile 1B/2T, Reprise 2, lint ciblé et documentation |
| /e2e | ok | 6.0 s | — | — | — | e2e ×12 (4 min 46 s), Socle vert, deux preuves réutilisées |
| /review-code | ok | 1 min 09 s | — | — | — | Reprise 2 approuvée |
| /sonar | ok | 13 s | — | — | — | Référence Sonar inchangée, cibles atteintes |
| /lint-angular | ok | 4.4 s | 2 (4.0 s) | 3 (6.7 s) | — | client-angular 2B/3T, Nx vert, 0 erreur |
| /lint-mobile | ok | 7.5 s | — | — | — | Aucun écart |
| /review | ok | 1 min 45 s | — | — | — | APPROVED, PR 399, 146 et 12393 |
| /tech-writer | ok | 21 s | — | — | — | E018, 6 tâches liées |
| **Total cycle** | | **7 min 10 s** | **5 (21 s)** | **19 (13 min 41 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×10 (1 min 19 s)

## Develop log

- Dépôts et commits poussés après relecture humaine du 13 décembre 2026 : api-mail 1326dcfd, client-mobile fc51f976, client-angular 894966e4. Forge sur develop, plan de contrôle relu. Aucun changement de DTO ou d’interop.
- Builds verts. API 8 600 réussis, 17 ignorés dont les tests IA, aucun échec. Mobile 2 323 réussis. Angular 12 tâches réussies dont 9 en cache. Deux contrôles TypeScript verts. Forge 96 tests verts. Marqueurs verts posés sur les trois commits.
- Règle 1b. Périmètre et tags → ScenarioCatalogTests et E2eGateTests, six échecs fonctionnels avant correction. Ajout, montée de version, retrait et socle seul → test_lane_cache, rouge initial et retrait vérifié aussi par mutation isolée. Label de lot → test_pr, ancien refus 5 reproduit. Filtre hérité la nuit → test_nightly rouge avant suppression de E2E_SCOPE. Voir metrics/timings.jsonl, task-528.
- Essai temporaire sur la branche de travail avant commit, retiré ensuite. E2E-PROBE-528 hors socle, mobile uniquement, contrôle de visibilité de la boîte. Porte rouge en 90 812 + 205 ms, puis verte en 66 845 + 203 ms. Rapports locaux sous %TEMP%/forge-e2e/task-528-{red,green}/gate.md.
- Qualification des commits poussés, 18 h 51. Socle + 0 scénarios créés, COMPOSE-001 sur les deux clients avec session synthétique, WEDA-001 sur Angular. Pas de connexion PSC humaine automatisée. Un montage, mobile 1/1 et Angular 2/2, 68 871 ms + porte 191 ms. Démontage complet. Parité des listes complètes verte sur 118 scénarios, sans exécution nocturne.
- Passe qualité manuelle des diffs, outil natif /simplify absent. Pas de retouche supplémentaire. Serena indisponible, repli git grep. Contrats sans impact sur les trois consommateurs.
- DoD technique vérifiée localement. Étape /e2e formelle après nettoyage et comparaison sur les cinq tâches suivantes en attente.
- Suite : /review task-528 --code.

### Reprise 1 — suivi de la récidive

J’ai repris la signature de scenario() sur le modèle du support mobile sans confronter chaque paramètre à la JSDoc Angular existante. Ma lecture des conventions a laissé de côté cette vérification dans les utilitaires de test. L’étape 5 de /develop impose déjà cette lecture. Sur une signature modifiée, vérifier le bloc précédent et les paramètres rest avant le premier commit. Le lint a signalé extraTags et le correctif documentaire 1678d7c6 a ramené les erreurs à zéro. Le contrôle de présence de task-528 et du compteur 16 était négatif avant cette reprise. Aucun changement des dépôts applicatifs.

### Reprise 2 — contrôle ESLint ciblé

J’ai omis le lint ciblé de /develop §Q après la dernière modification des fichiers E2E, avant le premier push. Je m’étais arrêté à TypeScript, aux tests et à la relecture du diff. Cette omission explique pourquoi seul /lint-angular a signalé le paramètre absent. La convention Angular consigne aussi cette cause et le passage du support mobile au support Angular.

Contrôle rattrapé sur les cinq fichiers des deux clients à leurs commits finaux. `npx eslint` sur les trois fichiers Angular donne zéro erreur et cinq avertissements préexistants dans functional.e2e.ts. Sur mobile, la configuration historique requiert ESLINT_USE_FLAT_CONFIG=false et le lanceur .mjs requiert le mode module. Après correction des options de lecture, les deux fichiers passent sans erreur. Aucune modification du code applicatif.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Relecteur indépendant reviewer, lecture seule. Approved at forge f23a5e37, api-mail 1326dcfd, client-mobile fc51f976, client-angular 894966e4.
- Règle 1b vérifiée sur les tests de sélection, de porte, de nuit et l’essai temporaire. Pas de nouveau parcours produit. Aucun impact de contrat. Aucun bloquant.
- W1 : coordonner la fusion humaine des trois PR avant la prochaine tâche E2E, le sélecteur publié refuse les anciennes références sans socle. Humain averti.
- Suggestions non bloquantes : préciser le diagnostic d’un tag hors périmètre, contrôler la borne de 15 sur les tests réellement joués, distinguer les éventuels scénarios humains dans le journal.
- Serena : indisponible (outils MCP non exposés au relecteur), repli git grep.

### Passage 2 (revue finale) — CHANGES REQUESTED

#### À corriger par la reprise

- B1. Consigner dans conventions/angular.md la récidive de jsdoc/require-param sur extraTags et la raison de son omission. S1. Rendre le suivi des cinq prochaines tâches explicite dans le plan manuel des PR.
- Serena indisponible, repli git grep. Aucun changement de comportement demandé.

#### Arbitrage humain

Aucun.

### Passage 3 (revue anticipée) — CHANGES REQUESTED

#### À corriger par la reprise

- B1 (récidive). Le compteur et l’origine sont corrigés. Ajouter la cause dans la convention, préciser le cas du paramètre rest et documenter le lint ciblé omis dans la convention et la fiche.
- S1 corrigé. Serena indisponible, repli git grep.

#### Arbitrage humain

Aucun.

### Passage 4 (revue anticipée) — APPROVED

- Reprise 2 approuvée par reviewer. B1 et S1 corrigés, aucun bloquant. Serena indisponible, repli git grep.
- Approved at forge f55e6514, api-mail 1326dcfd, client-mobile fc51f976, client-angular 1678d7c6. Aucun changement de code dans les reprises.

### Passage 5 (revue finale) — APPROVED

- Relecteur indépendant reviewer. B1 et S1 corrigés, aucun bloquant. Serena indisponible, repli git diff et grep. Aucun comportement exposé par un endpoint ou un écran modifié.
- Marqueurs verts vérifiés sur les trois commits finaux. Parité recalculée sur les preuves identiques, porte verte, 6 s. Aucun impact de contrat. Mesure sur les cinq tâches suivantes différée au plan manuel.

## Sonar log

Arrêt anticipé selon agents/sonar.md étape 1. SonarQube 9.9.8, dernière analyse serveur du 11 décembre 2026 sur f0b5c4e7. Valeurs réutilisées, aucun scan du commit 1326dcfd. Zéro issue ouverte ou hotspot à revoir en période de nouveau code. Aucune itération ni correction. Builds et tests de /develop.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 95,7 % | 95,7 % | 0 |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

## Lint log

- Angular, nx affected sur origin/feature/nova-mss-weda-integration. Projet mss-e2e. Une erreur et 51 avertissements avant correction. Documentation de extraTags et exemple complétés dans fixtures.ts, commit 1678d7c6. Zéro erreur et 50 avertissements existants après correction.
- Aucune cible build ou test Nx affectée. TypeScript vérifié, build et 12 tâches de tests du workspace verts par cache Nx. Marqueur actualisé.

## Lint mobile log

- npm run lint vert, aucune modification.

## E2E log

Socle + 0 scénarios créés. Premier passage de l’étape en 1 min 15 s, voir metrics/timings.jsonl du 13 décembre 2026.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile | API et mobile | Vert réutilisé de task-528 à 18 h 51, même empreinte | 1 vert | 0 s |
| Angular | API et Angular | Vert réutilisé de task-528 à 19 h 01, même empreinte | 2 verts | 0 s |

- Dernière reprise documentaire, deux rapports réutilisés et porte recalculée sur les mêmes commits.
- Angular au passage précédent, 54,4 s dont montage 34,2 s, suite 20,0 s et parité 0,16 s. Démontage complet, ports libres et aucun conteneur de test résiduel.
- Catalogue de la branche task-528 à 1326dcfd. Aucun flaky, aucune quarantaine ou divergence dans le périmètre, aucun écran modifié.
- Essai hors socle rouge puis vert avant retrait, détaillé dans le Develop log.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/399
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/146
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12393

Label `awaiting-human-merge`. Fusion humaine coordonnée des trois PR avant la prochaine tâche E2E.


## Merged

Fusion demandée et validation humaine attestée par `/merge 528 --i-tested` le 13 décembre 2026. Dernière fusion à 19 h 28 min 19 s (Paris).

- API Mail [#399](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/399) sur develop, `e8fcdd80bf5a955dbd58e0f9940977ffa43d0732`. [CI develop](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49146887547) en cours au terme des deux minutes de surveillance, build réussi et publication en cours.
- Mobile [#146](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/146) sur develop, `aa0cc074154ba9b28da720ddbf84f4b2f0e3cf46`. [CI develop](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49146962659) en cours au terme des deux minutes de surveillance, compilation Android en cours.
- Angular [#12393](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12393) sur feature/nova-mss-weda-integration, `2ba36b9d62b8bb4f6d3138b051a81ac9b674c762`.

CI des PR GitHub vertes et PR Azure DevOps terminée. Branches locales et distantes supprimées, labels retirés et trois clones synchronisés. Aucun staging. Contrôle de nuit du 13 décembre classé « outillage », non bloquant. Aucune nuit complète publiée. Le suivi des cinq prochaines tâches reste ouvert.
