# todo-task-539 — Synchronisation avec develop sans rejouer tout le cycle

**Repos**: forge, api-mail *(forge : plan de contrôle `HealthPlatform.Forge`, playbooks `/develop`, `/review`,
`/sonar`, `/recette`, `/pilote`, outil de mesure `Tools/timing/` ; api-mail : `.gitattributes` du catalogue e2e et son
test)*
**Couloir**: desktop-dev-x2c
**Reprises**: 2
**Dependencies**: aucune
**Epic**: aucun

> **Décision humaine du 2026-12-16 (pendant `/develop`) : la règle 1 est retirée.** En vrai git, la fusion « union »
> de deux entrées ajoutées au même endroit ne garde pas deux blocs : git aligne les lignes identiques (`seed`,
> `clients`, `mode`) et entrelace les entrées. La première perd ses `clients`, la seconde reçoit deux `origine:`.
> Le chargeur refuse ce catalogue, mais le conflit visible devenait une fusion « réussie » et une CI rouge. Choix
> retenu : **pas de `.gitattributes`**. Le catalogue reste en fusion normale, son conflit passe par la reprise
> `--synchro`. Seule la garde reste : le chargeur refuse une clé YAML en double dans une entrée, ce que pourrait
> laisser une résolution de conflit bâclée. Les points de DoD sur le `.gitattributes` et la fusion « union » sont
> sans objet.

> Demande humaine du 2026-12-16, après les recettes refusées de task-472 et task-470 : « c'est lourd comme process ».
> Rattraper `develop` ne doit pas coûter un cycle complet quand la task n'a rien changé à son propre code.

## Ce qui est établi (lecture du 2026-12-16)

- **Deux recettes refusées le même jour, pour la même raison.** `/recette` fusionne localement une branche en retard
  sur `develop`. Elle s'arrête en code 4 quand la fusion est en conflit :
  - **task-472** (forge-5, PR api-mail #412) : deux commits de retard (task-471 `10365112`, task-535 `e2fad5d2`). Cinq
    fichiers sont en conflit, tous de vrai code : `NotificationsController.cs`, `BackgroundSyncManager.cs`,
    `NewMailNotifier.cs`, `BackgroundImapConnectionRegistry.cs` et `MailboxAccessLockIntegrationTests.cs`.
  - **task-470** (forge-3, PR api-mail #413, mobile #157, TFS 12564) : un commit de retard (task-535). Un seul conflit,
    **textuel**, dans `e2e/scenarios.yml`. task-535 et task-470 ajoutent chacune une entrée au même endroit du
    catalogue (`E2E-ATTACH-002` et `E2E-ATTACH-003`). Les identifiants sont distincts, et aucune ligne de code n'est en
    conflit.
- **Une seule voie de rattrapage aujourd'hui : la reprise complète.** Le passage « synchronisation » est écrit dans
  le `## Code Review Summary`. La task repasse en `wip-` avec une reprise de plus, et `/pilote --reprendre` joue
  ensuite :
  - `/develop --reprise` : fusion, build et suites complètes, le code ayant changé ;
  - `/review --code` ;
  - `/sonar` : une analyse complète, puisqu'api-mail a changé (1 h 08 sur task-472, dont 58 min de suites) ;
  - les lints ;
  - `/e2e` (4 à 13 min mesurées sur task-470) ;
  - `/review` final (34 min sur task-470, suites rejouées) ;
  - `/tech-writer`.

  Ce coût s'estime à **1 h 30 à 2 h de VM** par synchronisation, en additionnant les étapes mesurées de task-470
  et de task-472.
- **Le compteur de reprises en fait les frais.** task-470 compte 9 reprises, dont deux de synchronisation pure (7 et
  9), au-delà du plafond de 5 de la règle 13. Chaque fois, il a fallu une décision humaine.
- **Le conflit de catalogue est structurel.** `e2e/scenarios.yml` est un registre où chaque task ajoute ses entrées,
  souvent à la fin d'un même domaine. Deux tasks ouvertes en même temps sur le même domaine sont en conflit au second
  merge, sans désaccord réel. Récidive constatée : task-470 reprise 7, sur `E2E-ATTACH-002` contre task-535, résolue
  par un renommage ; puis task-470 de nouveau le 2026-12-16.
  - Le plan de contrôle règle déjà ce cas pour `metrics/timings.jsonl` (`merge=union`, `.gitattributes` racine).
  - api-mail n'a **aucun** `.gitattributes`.
  - Le chargeur du catalogue refuse déjà :
    - un identifiant en double (`ScenarioCatalog.cs:173`, « Identifiant de scénario en double ») ;
    - un identifiant mal formé (`:204`) ;
    - une donnée de seed déclarée deux fois (`:169`).
  - Tests existants : `ScenarioCatalogTests.Parse_DuplicateIdentifier_IsRejected`, `RealCatalog_Loads`.
- **Une synchronisation sans conflit n'est pas le sujet.** `/review` (étape 8) fusionne déjà `origin/develop` avant
  d'ouvrir la PR, et `/recette` fusionne localement une branche en retard. Le coût vient des fusions **en conflit**.
  Le playbook dit alors « stop and report. The human resolves in WindSurf », une consigne antérieure aux VM et à
  `--reprise`.
- **Mesure perdue.**
  - Le journal partagé `metrics/timings.jsonl` n'a que trois lignes d'étape pour task-470 : `/start` deux fois et
    `/recette`. Pourtant forge-3 avait mesuré tout le cycle : son tableau `## Timings` (commit `b4417b56`) porte
    `/develop`, `/review-code`, `/sonar`, les lints, `/e2e`, `/review` et `/tech-writer` (50 min 33 s).
  - Ces lignes ne sont jamais arrivées sur `origin/develop`. Hypothèse à vérifier sur forge-3 : un `lane.sh sync`
    avec chemins explicites, le task file seul, qui laisse le journal non commité.
  - Sur le poste, `step.sh end --step recette` a régénéré la section à partir de ce journal incomplet. Le tableau de
    la VM a été **remplacé** par deux lignes : `report.py`, `sync_task_file`, remplace la section sans condition.
  - Rétabli à la main le 2026-12-16 (`3c8c4f70`). task-469 (forge-3) et task-472 (forge-5) ont leurs lignes : le
    défaut n'est pas général.

## Objectif

Rattraper `develop` coûte ce que coûte la fusion, pas un cycle. Une fusion en conflit se corrige par une **reprise de
synchronisation** courte. Un conflit de pur registre, comme le catalogue e2e, ne se produit plus. Aucune
régénération de `## Timings` ne perd une étape déjà mesurée.

## Règles

1. **Catalogue e2e en fusion « union »** : api-mail reçoit un `.gitattributes` avec `e2e/scenarios.yml merge=union`,
   commenté comme celui du plan de contrôle.
   - **Garde** : une fusion « union » qui produit un catalogue incohérent doit rougir `ScenarioCatalogTests` en CI.
     C'est le cas de deux tasks qui modifient **la même** entrée (deux `version:` dans un même bloc, un identifiant
     en double). Si le chargeur accepte une clé YAML en double dans une entrée, il est corrigé pour la refuser, et
     ce refus est prouvé rouge.
   - **Hors périmètre** : les specs e2e des clients (`e2e/specs/functional.spec.ts`, etc.). Ce sont du code
     TypeScript, et une fusion « union » y casserait la syntaxe sans bruit. Elles gardent la fusion normale.
2. **Reprise de synchronisation** (`/develop {task-id} --synchro`), déclenchée par un passage « synchronisation » du
   `## Code Review Summary` :
   1. elle fusionne la branche d'intégration de chaque dépôt de la task : `origin/develop`, ou
      `origin/feature/nova-mss-weda-integration` pour client-angular (jamais `next` ni `master`, jamais de rebase) ;
   2. elle résout les conflits **en gardant les règles des deux côtés** ; un conflit qui exige un choix entre deux
      comportements s'arrête sur `questions/` (règle 7) ;
   3. elle joue build et suites complètes, puis marque le vert ;
   4. elle écrit `### Synchronisation N` au `## Develop log` : fichiers en conflit, résolution, suites.
   - **Rien d'autre** : pas de correctif, pas de passe qualité `/simplify`, pas de nouvelle fonctionnalité.
3. **Chaîne d'une reprise de synchronisation** :
   - `/review --code` relit **le seul diff de résolution** (le commit de fusion contre ses deux parents), en
     cherchant ce que la résolution a perdu ou cassé de chaque côté ;
   - `/sonar` est **sauté** quand le seul code nouveau de la branche est la résolution. Les deux côtés ont été
     analysés dans leur propre task. Le `## Sonar log` et la PR le disent : « synchronisation, analyse non rejouée » ;
   - `/e2e` joue le socle, les scénarios de la task et ceux de `develop` qui touchent les fichiers en conflit ;
   - `/review` final, sans rejeu des suites si le marqueur vert tient. La PR existante est mise à jour, avec en tête
     « Synchronisation avec develop du {date} ».
   - **Si la revue de la résolution rend CHANGES REQUESTED, la chaîne repasse en reprise ordinaire**, avec Sonar.
4. **Compteur séparé** : une synchronisation incrémente `**Synchronisations**: N`, **pas** `**Reprises**`. Le
   plafond de 5 de la règle 13 compte les corrections de la forge, et un retard sur `develop` n'en est pas une.
   **Garde-fou** : 3 synchronisations au plus par task, au-delà `questions/`, signe que les merges ne sont pas
   ordonnés.
   - *Décision PO* : si l'humain préfère garder un seul compteur, la règle 4 se réduit à « une synchronisation
     compte comme une reprise » ; le reste ne change pas.
5. **`/recette` prépare la synchronisation**. Sur un code 4, elle écrit déjà dans son journal les dépôts et les
   fichiers en conflit. Elle propose alors à l'humain le passage « synchronisation », sans l'écrire seule. Sur son
   accord, elle l'écrit dans le task file, remet la task en `wip-` sans toucher à `**Reprises**`, et donne la
   commande `/pilote --reprendre {task-id}`. **La relance reste un geste humain.** `/review` étape 8 remplace
   « The human resolves in WindSurf » par le même passage.
6. **`## Timings` ne perd jamais une ligne** : `report.py --sync` refuse de remplacer une section dont une étape
   mesurée est absente du journal. Il garde ces lignes, signale l'écart sur stderr et sort en 0 (best-effort).
   - Un test le prouve rouge sur le cas de task-470 : section de la VM à 9 étapes, journal à 3.
   - La cause du journal non poussé de forge-3 est établie et corrigée (commit avec chemins ou autre). Sa preuve
     est consignée dans le `## Develop log`.

## Definition of Done

- [ ] api-mail : `.gitattributes` avec `e2e/scenarios.yml merge=union`, commenté *(règle 1)*
- [ ] Test (api-mail, `ScenarioCatalogTests`, ou un test d'outil du plan de contrôle) qui rejoue le cas de task-470 :
      deux branches ajoutent chacune une entrée au même endroit, et `git merge` donne un catalogue sans conflit, chargé
      et vert. **Vu rouge** sans le `.gitattributes`, avec un conflit *(règle 1)*
- [ ] Test : deux branches modifient **la même** entrée, et la fusion « union » donne un catalogue refusé par le
      chargeur. Si le chargeur l'accepte, il est corrigé, et sa correction est vue rouge *(règle 1, garde)*
- [ ] `agents/develop.md` et `.claude/commands/develop.md` : mode `--synchro` (périmètre, résolution, suites, vert,
      `### Synchronisation N`) *(règle 2)*
- [ ] `.claude/commands/review.md` (`--code` : relecture du diff de résolution ; étape 8 : passage synchronisation au
      lieu de « The human resolves in WindSurf »), `agents/sonar.md` (saut motivé), `agents/e2e.md` (périmètre) *(règle 3)*
- [ ] `CLAUDE.md` (règle 13, « Revue anticipée et marqueur vert ») : la boucle de synchronisation et le compteur
      `**Synchronisations**` décrits en quelques lignes *(règles 3, 4)*
- [ ] `.claude/commands/recette.md` (code 4) et `.claude/commands/pilote.md` (`--reprendre` reconnaît un passage de
      synchronisation) *(règle 5)*
- [ ] `Tools/timing/report.py` : `--sync` ne retire aucune étape présente ; test vu rouge sur le cas task-470
      (`python -m unittest` ou `bash` cité dans le `## Develop log`) *(règle 6)*
- [ ] Cause du journal non poussé de forge-3 établie et corrigée, avec sa preuve *(règle 6)*
- [ ] Build et tests api-mail verts (`dotnet build` / `dotnet test HealthPlatform.Api.Mail.sln`) ; tests d'outils du
      plan de contrôle touchés verts (`bash Tools/lanes/test_lane.sh` au moins)
- [ ] Règle d'or 7 : le diff du plan de contrôle (playbooks, `CLAUDE.md`, `Tools/timing/`) est relu par l'humain avant
      le push
- [ ] Mesure (règle d'or 5) :
      - **avant** : le coût de la reprise 3 de task-472 et de la reprise 9 de task-470 (synchronisations jouées en
        reprise complète, `report.sh --task`) ;
      - **après** : le coût des premières synchronisations `--synchro` ;
      - les deux sont notés dans le `## Develop log`, puis dans le rapport de la première task synchronisée.

## Manual Test Plan

1. **Catalogue** : sans objet. La fusion en union est retirée (décision humaine du 2026-12-16, en tête de task) :
   deux entrées ajoutées au même endroit restent un conflit textuel, que résout `/develop --synchro`.
2. **Même entrée** : dans un clone jetable d'api-mail, deux branches montent la version du même scénario.
   Résoudre le conflit en gardant les deux lignes `version:` de l'entrée, puis lancer la porte ou
   `dotnet test --filter ScenarioCatalogTests` : le catalogue est refusé (« Catalogue illisible »). Le message
   de YamlDotNet nomme la clé en double (`version`) et sa position (ligne, colonne), pas l'identifiant du
   scénario. Retrouver l'entrée par la ligne.
3. **`## Timings`** :
   - sur une copie d'un task file dont la section porte 9 étapes, lancer `report.sh --task {id} --sync` avec un
     journal qui n'en a que 3 ;
   - attendu : la section garde ses 9 lignes, et un avertissement s'affiche.
4. **Bout en bout**, à la première task réellement en retard en conflit :
   - `/recette` en code 4 propose la synchronisation, puis l'écrit sur ton accord ;
   - `**Reprises**` ne bouge pas, `**Synchronisations**: 1` apparaît ;
   - `/pilote --reprendre` joue `--synchro`, `/sonar` est sauté avec sa raison, et la PR est mise à jour ;
   - la durée du cycle (`report.sh --task`) est comparée à celle de la mesure « avant ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de la forge, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — outillage de développement
- **Exigences DSR honorées** : non applicable — aucun comportement produit
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — aucun accès PS
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — le journal de mesure de la forge (durées, étapes, identifiants de task) ne
  porte aucune donnée de santé. Les seeds e2e restent des données fictives.
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles

## Notes pour la chaîne

- **Arbitrage humain prévu** : la règle 4 (compteur séparé) et le saut de Sonar en synchronisation (règle 3)
  changent des règles de la chaîne. Ils sont proposés par le PO et tranchés par l'humain à la relecture (règle
  d'or 7). Le bypass de Sonar par task reste, lui, une décision de l'humain seul.
- **GitHub et la fusion « union »** : la fusion locale de la forge (`/review` étape 8, `/recette`, `--synchro`)
  respecte `.gitattributes`. L'indicateur « mergeable » de GitHub peut ne pas le faire. À vérifier, sans bloquer :
  une PR déjà synchronisée par la forge n'a plus de conflit.
- **e2e** : api-mail figure dans les `**Repos**`, donc `/e2e` joue le socle des deux clients. Aucun parcours médecin
  n'est créé ni modifié : pas de scénario à cataloguer.
- **Pilotage** : `**Repos**: forge`. `/pilote` sérialise cette task avec toute autre task du plan de contrôle, et le
  changement de chaîne se pousse quand aucun couloir n'a de task en `wip-` ou `review-` (CLAUDE.md, « Mise à jour de
  la forge elle-même »).

## Branches

- `api-mail` (pushed) : chore/hpf-task-539-synchronisation-avec-develop-sans — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-539-synchronisation-avec-develop-sans
- `forge` (plan de contrôle `HealthPlatform.Forge`) : pas de branche de task au `/start`. Pour la relecture humaine
  (règle d'or 7), `/develop` commite le diff du plan de contrôle sur la branche
  `chore/hpf-task-539-synchronisation-avec-develop-sans`, poussée sur GitHub, **pas sur `develop`**.

## Develop log

- Repos touched : forge (branche de relecture `chore/hpf-task-539-synchronisation-avec-develop-sans`, commit
  `bb81ac31`, **pas sur `develop`** : à relire puis fusionner par l'humain, règle d'or 7), api-mail.
- DTOs published : no DTO change — Interop published : no interop change.
- **Règle 1, retirée sur décision humaine** (encadré en tête) :
  - essai en vrai git (`ScenarioCatalogMergeTests`, puis un dépôt jetable avec le vrai catalogue) : deux entrées
    réalistes ajoutées au même endroit sont **entrelacées** par l'union. Le chargeur refuse le résultat
    (« aucun client déclaré »), donc rien de silencieux, mais le conflit devenait une CI rouge ;
  - le `.gitattributes` et le test de fusion ont été retirés ; seule la garde reste.
- **Garde, clé YAML en double** (api-mail) : `ScenarioCatalog` construit son désérialiseur avec
  `WithDuplicateKeyChecking()`. Test `ScenarioCatalogTests.Parse_DuplicateKeyInAnEntry_IsRejected`, **vu rouge**
  avant le correctif (« No exception was thrown » : YamlDotNet retenait la dernière valeur), vert après. Les 172 tests
  `E2e` d'api-mail sont verts, vrai catalogue compris (`RealCatalog_Loads`). Règle 1b : sans objet, le chargeur est
  un outil de test, aucun endpoint.
- **Règle 2 à 5, playbooks** (branche forge) :
  - `agents/develop.md` (« Mode synchronisation »), `.claude/commands/develop.md` : `--synchro` ;
  - `.claude/commands/review.md` :
    - `--code` relit la seule résolution, par `git show --remerge-diff {fusion}`, avec 4c ;
    - étape 8 : un conflit écrit un passage de synchronisation et enchaîne `/develop --synchro`, au lieu de « The
      human resolves in WindSurf » ;
    - corps de la PR mis à jour ;
  - `agents/sonar.md` : saut mesuré quand `git rev-list --no-merges HEAD ^{tête avant fusion} ^origin/develop` est
    vide ;
  - `agents/e2e.md`, `.claude/commands/e2e.md` : `--since-base {base avant fusion}` ;
  - `.claude/commands/recette.md` :
    - code 4 : liste des conflits, puis proposition ; écriture du passage seulement sur l'accord de l'humain ;
    - `step.sh end` avant le push, au `ok` comme au `ko` ;
  - `.claude/commands/pilote.md`, `Tools/pilot/brief-reprise.md` : `--reprendre` reconnaît la synchronisation ;
  - `CLAUDE.md` : point 5 de « Revue anticipée et marqueur vert », règle 13, couloirs.
- **Outil e2e** : `Tools/e2e/lane_cache.py run --since-base SHA`. Le périmètre gagne les scénarios créés ou montés
  de version par `develop` depuis la base, et la voie reste mémorisée (`settle` relit l'empreinte avec le même
  périmètre). Trois tests, **vus rouges** (`unexpected keyword argument 'since'`), puis verts : 28/28.
- **Règle 6, journal** :
  - **cause établie** sur forge-3, en lecture seule : `metrics/timings.jsonl` y porte **180 lignes non commitées**
    (186 lignes task-470). Les commits du plan de contrôle des étapes ne nommaient que le task file, et
    `lane.sh sync` avec chemins ne prenait que ces chemins. Sur forge-1, 2 et 5, il y a 3 à 7 lignes en cours ;
    forge-4 est à jour ;
  - **correctif** : `lane.sh sync` embarque toujours `metrics/timings.jsonl`, avec ou sans chemins. Trois tests
    `test_lane.sh`, **vus rouges**, puis verts. Le prochain `sync` de forge-3, une fois la branche fusionnée,
    poussera son arriéré ;
  - `report.py --sync` garde les lignes des étapes absentes du journal local, à leur place, et le total les nomme :
    « hors /develop, … : absentes du journal de cette machine ». `test_report.py` (6 tests) : 3 **vus rouges** sur
    le cas task-470 (section à 9 étapes, journal à 3), puis verts ;
  - même défaut côté poste : `/recette` poussait avant `step.sh end`, d'où le journal laissé modifié. L'ordre est
    corrigé dans le playbook.
- Suites d'outils, sur la branche forge : `test_lane.sh`, `test_measure.sh`, `test_pull.sh` (TOUS LES TESTS
  PASSENT) ; `test_report.py` 6, `test_lane_cache.py` 28, `test_point.py` 14, `test_recette.py` 21 (OK).
- Passe qualité (/simplify) : api-mail, rien à simplifier (une ligne de code, un test) ; forge, déjà simplifié
  pendant l'écriture (vérification d'existence par `$(root)`, régénération en une passe).
- Serena : non utilisé, aucun appelant à suivre (désérialiseur privé d'une classe d'outil de test).
- Mesure (règle d'or 5) : « avant » = la reprise 3 de task-472 et la reprise 9 de task-470, jouées en reprise
  complète. « Après » = les premières synchronisations `--synchro`. À comparer par `report.sh --task`.
- Commits : api-mail `faa19350` test(e2e), poussé ; forge `bb81ac31`, branche de relecture.
- Local build / test api-mail : build 0 erreur (14 s). Domaine 389, infrastructure 757, api 1 486, application
  4 645, intégration 1 546 + 17 sautés (9 min 18 s). Les 17 sautés : la mesure de volumétrie, sautée sur `develop`,
  et les cas UC-AI, qui ne tournent qu'avec une clé d'IA absente du poste. Tout est vert.
- Green marked : api-mail `faa19350` (`Tools/green/green.py`).
- DOD self-check : les points de la règle 1 sont sans objet (décision humaine) ; les règles 2 à 6 sont faites et
  testées. Restent la relecture humaine de la branche forge (règle d'or 7) et la mesure après coup (règle d'or 5).
- Next step : /review task-539 --code

### Reprise 1 (2026-12-16) — passage 1 de la revue anticipée

Forge seule, commit `ed664eeb` sur la branche de relecture. api-mail inchangé (`faa19350`, vert marqué).

- **B1** (`.claude/commands/review.md`) : la revue de synchronisation APPROVED écrit `approved at` = tête poussée
  **après** la fusion, pour chaque dépôt. Le mode final relit depuis le dernier `approved at` de chaque dépôt :
  `{fusion}..HEAD`, sans le code apporté par `develop`.
- **B2** (`review.md` étape 8, `agents/develop.md` « Mode synchronisation », point 2) :
  - à l'étape 8, un dépôt fusionné sans conflit avant le dépôt en conflit est ramené par
    `git reset --keep origin/$branch`, et le passage le dit ;
  - `--synchro` relève la tête et la base sur `origin/$branch`. Une fusion locale non poussée y est défaite,
    et tout autre commit non poussé arrête la chaîne sur `questions/`.
  - Preuve du mécanisme (dépôt jetable) :
    - après une fusion réussie, `git merge --abort` répond « There is no merge to abort », et la fusion reste ;
    - `git reset --keep ORIG_HEAD` ramène la tête poussée.
- **Garde du journal** (`Tools/lanes/lane.sh`, sync sans chemins) :
  - nouveau contrôle de `test_lane.sh`, « journal absent du disque, pas supprimé sur origin » ;
  - vu **rouge** avant le correctif (attendu [1], obtenu [0] : la suppression était partie), vert après ;
  - `test_lane.sh` : tous les tests passent ; `test_report.py` et `test_lane_cache.py` : OK.
- **`/recette`**, au code 4 et au `ko` :
  - `git add {nouveau chemin}` après `task-file.sh move`, pour que le contenu du task file parte avec le sync ;
  - la vérification ne porte plus que sur le renommage ;
  - le renvoi pointe sur l'étape 5.
- **`agents/e2e.md`** : `--since-base` vaut pour toute synchronisation postérieure au dernier `## E2E log` vert.
- **`agents/sonar.md`** : le `## Sonar log` d'une synchronisation s'ajoute à l'ancien sans le remplacer.
- **`review.md` étape 8** : filtre `sed` de `/recette` appliqué à `merge-tree`, et commits listés par `git log`.
- **Manual Test Plan** : le point 1 est sans objet (union retirée). Le point 2 est réécrit : YamlDotNet nomme la
  clé et sa position, pas le scénario.
- Next step : /review task-539 --code

### Reprise 2 (2026-12-16) — passage 2 de la revue anticipée

Forge seule, commit `16475bd3` sur la branche de relecture. api-mail inchangé (`faa19350`, vert marqué).

- **B3** (`.claude/commands/review.md`, étape 8) :
  - `pre=$(git rev-parse HEAD)` est noté avant chaque fusion ;
  - une fusion réussie est défaite par `git reset --keep "$pre"`, jamais par `origin/$branch` ;
  - les commits non poussés (`git rev-list --count origin/$branch.."$pre"`) sont nommés dans le passage ;
  - la phrase « step 7 has just pushed » est retirée.
  - Preuve (dépôt jetable, avec un commit non poussé puis une fusion) :
    - `reset --keep origin/feat` donne `feat|init` : le commit est perdu (rouge) ;
    - `reset --keep "$pre"` donne `unpushed|feat|init` (vert).
- **`approved at` d'une synchronisation** = SHA de la fusion, toujours. Un commit postérieur à la fusion entre
  dans le diff du mode final.
- **`agents/develop.md`, Mode synchronisation, point 2** :
  - le contrôle porte sur `git rev-list --first-parent --count origin/$branch..HEAD` ;
  - **1** avec `HEAD^2` ancêtre de `origin/{integration}` : fusion laissée en arrière, défaite par
    `git reset --keep HEAD^1` ;
  - tout autre cas va sur `questions/`.
  - Vérifié dans le dépôt jetable :
    - fusion seule : 1, puis `HEAD^1` égal à `origin/feat` ;
    - fusion avec un commit non poussé : 2, donc arrêt ;
    - le log naïf aurait compté 3.
- **`test_lane.sh`** : le contrôle du journal absent affirme aussi que `Tools/f.txt` est poussé. Tous les tests
  passent.
- Next step : /review task-539 --code

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relu : api-mail `origin/develop...faa19350`, forge `origin/develop...bb81ac31` (branche de relecture). Relecteur :
agent `reviewer`, indépendant.

- **contract_impact.py check** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
  (code 0).
- **Règle 1b** : sans objet. Le diff d'api-mail ne touche que `tests/` (outil `mss.mail.e2e` et ses tests), aucun
  endpoint n'est atteint. Preuves rouges consignées pour chaque comportement : la clé YAML en double
  (`Parse_DuplicateKeyInAnEntry_IsRejected`), le journal embarqué par `sync` (`test_lane.sh`, 3 contrôles), les
  lignes d'étapes absentes gardées (`test_report.py`, 3 tests), `--since-base` (`test_lane_cache.py`, 3 tests).
- **Approuvé** : la garde `WithDuplicateKeyChecking` et son test, `lane.sh`, `report.py`, `lane_cache.py`, la
  condition de saut de `/sonar`, le code 4 de `/recette`, le compteur `**Synchronisations**`, `pilote.md` et
  `brief-reprise.md`.
- Serena : utilisé (3 recherches, `find_referencing_symbols` sur `ScenarioCatalog.Parse`, `.Load` et
  `.Deserializer`). Les appelants hors diff (`Program.cs`, porte et parité, `E2eGateTests`, `ParityCheckTests`) ne
  sont pas cassés.

#### À corriger par la reprise

- **B1** (`.claude/commands/review.md`, « After a synchronisation ») : le passage APPROVED de la revue de
  synchronisation n'écrit aucun SHA `approved at`. La validation finale relit « le diff depuis les SHA approved at »
  et retombe sur ceux d'avant la fusion. Elle relit alors le code des autres tasks apporté par `develop` (task-535
  sur task-470) et peut demander une reprise sur ce code. **Attendu** : la revue de synchronisation écrit
  `approved at` = HEAD de chaque dépôt après la fusion, et la validation finale relit `{fusion}..HEAD`.
- **B2** (`.claude/commands/review.md` étape 8, avec `agents/develop.md` « Mode synchronisation », point 2) :
  `git merge --abort` ne défait pas une fusion déjà réussie dans un dépôt traité avant le dépôt en conflit. Le
  commit de fusion reste en local. `/develop --synchro` relève alors une tête et une base fausses (le dépôt est
  « déjà à jour »), `--since-base` perd les scénarios apportés par `develop`, et la fusion n'est pas journalisée.
  **Attendu** : relever la tête et la base depuis `origin/{branche}` (la dernière tête poussée), ou défaire les
  fusions locales réussies à l'étape 8 (`git reset --keep ORIG_HEAD`), et le dire.
- À traiter dans la même passe (⚠️ du relecteur, de vrais défauts) :
  - `Tools/lanes/lane.sh` sync sans chemins : reprendre la garde `-f` avant `git add` du journal, sinon un journal
    absent du disque partirait comme une suppression ;
  - `.claude/commands/recette.md`, code 4 et `ko` : `git add {nouveau chemin}` après `task-file.sh move`, sans quoi
    le contenu du task file (passage, compteur) reste hors de l'index et ne part pas avec `lane.sh sync` sans
    chemin. Vérifier seulement le renommage et le task file (le journal est indexé ensuite par `lane.sh`). Corriger
    aussi le renvoi « comme au `ko` (étape 4) », qui doit pointer vers l'étape 5 ;
  - `agents/e2e.md` : `--since-base` vaut pour toute synchronisation postérieure au dernier `## E2E log` vert, pas
    seulement quand le dernier passage est la revue de synchronisation (une reprise ordinaire entre les deux le
    ferait perdre) ;
  - `.claude/commands/review.md` étape 8 : appliquer à `merge-tree` le même filtre `sed` que dans `/recette` ;
  - `agents/sonar.md` : le `## Sonar log` d'une synchronisation s'ajoute à l'ancien sans le remplacer, pour garder
    le tableau des KPIs dans la PR ;
  - Manual Test Plan, point 2 : YamlDotNet nomme la clé et sa position, pas le scénario. Réécrire le point.

#### Arbitrage humain

Aucun nouvel arbitrage. Restent ceux que la task prévoit déjà pour la relecture humaine de la branche forge (règle
d'or 7) : le saut de `/sonar` en synchronisation, le compteur `**Synchronisations**` séparé, et la résolution des
conflits de code par la forge à l'étape 8 de `/review`, relue par `--remerge-diff` puis au HAG.

Hors périmètre, noté : `lane.sh claim` fusionne `origin/develop` avec un journal éventuellement non commité
(défaut antérieur). L'avertissement de `report.py` part sur stderr, que `step.sh` jette : seule la ligne de total
le porte.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relu d'abord : le diff de la reprise, forge `bb81ac31..ed664eeb`. api-mail est inchangé (`faa19350`). Relecteur :
agent `reviewer`, indépendant.

- **contract_impact.py check** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
  (code 0).
- **Règle 1b** : sans objet (playbooks et script bash ; api-mail ne touche que `tests/`).
- **Constats du passage 1** :
  - B1, B2 et les six ⚠️ sont corrigés ;
  - aucune récidive.
- Serena : sans objet (aucun C# modifié par la reprise), repli `git grep`.

#### À corriger par la reprise

- **B3** (né du correctif de B2, `.claude/commands/review.md` étape 8) : `git reset --keep origin/$branch` repose
  sur la prémisse « step 7 has just pushed ». Elle est fausse : l'étape 7 saute un dépôt à l'arbre propre qui porte un
  commit local non poussé (push précédent en échec).
  - **Scénario** : api-mail porte un commit non poussé et fusionne sans conflit, puis client-mobile est en
    conflit. Le reset défait la fusion **et** le commit.
  - **Pourquoi personne ne le voit** : `--synchro` trouve ensuite la branche à `origin/$branch` et ne voit rien.
  - **Preuve du relecteur** (dépôt jetable) : `origin/feat` → `feat|init`, `ORIG_HEAD` → `unpushed|feat|init`.
  - **Attendu** :
    - noter `pre=$(git rev-parse HEAD)` avant chaque fusion de l'étape 8 et défaire par `git reset --keep "$pre"` ;
    - corriger la phrase sur l'étape 7 ;
    - signaler dans le passage les commits non poussés (`git rev-list --count origin/$branch.."$pre"`).
- À traiter dans la même passe (⚠️) :
  - `review.md`, « After a synchronisation » : `approved at` = le SHA `fusion`, toujours (pas la « pushed head »).
    Ainsi, un commit postérieur à la fusion est relu par la validation finale ;
  - `agents/develop.md`, Mode synchronisation, point 2 : donner la commande qui distingue la fusion locale
    laissée en arrière des vrais commits non poussés. `git rev-list --first-parent origin/$branch..HEAD` ne doit
    rendre que la fusion, et `HEAD^2` doit être un ancêtre de `origin/{integration}`. Un `git log origin/$branch..HEAD`
    naïf listerait aussi les commits de `develop` ;
  - `Tools/lanes/test_lane.sh`, contrôle « journal absent du disque » : affirmer aussi que `Tools/f.txt` est sur
    origin. Sinon un sync en échec pour une autre raison passerait vert.

#### Arbitrage humain

Aucun nouveau (ceux du passage 1 restent pour la relecture humaine de la branche forge).

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

- **approved at** :
  - api-mail `faa19350` ;
  - forge `16475bd3` (branche de relecture `chore/hpf-task-539-synchronisation-avec-develop-sans`).
- **contract_impact.py check** : api-mcp, client-mobile et client-angular sans impact (code 0).
- **Règle 1b** : sans objet (playbooks, script bash ; api-mail ne touche que `tests/`).
- **B3 et les trois ⚠️ du passage 2** : corrigés. Aucune récidive.
- **Vérifié par le relecteur** dans un dépôt jetable, sur la règle `--first-parent` / `HEAD^2` :
  - fusion seule → `HEAD^1` ;
  - commit non poussé → `questions/` ;
  - avance rapide → `questions/` (prudent) ;
  - dépôt jamais poussé → arrêt.
- Serena : sans objet (aucun C# ni TypeScript modifié par la reprise), repli `git grep` (aucune référence restante
  à `reset --keep origin/$branch`).

#### Suggestions (non bloquantes, pour la relecture humaine de la branche forge)

- **W1** (`review.md`, étape 8) : `$pre` ne survit pas d'un appel Bash à l'autre, et une boucle l'écraserait d'un
  dépôt au suivant. L'échec reste bruyant (`reset --keep ""` rend 128) et ne détruit rien : `--synchro` défait
  ensuite la fusion ou s'arrête. Deux corrections possibles :
  - recopier la tête de chaque dépôt dans le passage ;
  - défaire par `ORIG_HEAD`, que `git merge` pose dans chaque dépôt.
- **W2** (`agents/develop.md`, point 2, défaut antérieur) : une branche locale **en retard** sur `origin/$branch`
  passe le contrôle. Le push échoue ensuite, avec bruit. Correction possible : `git merge --ff-only origin/$branch`
  après le contrôle.

### Passage 4 (validation finale) — APPROVED

- Build + tests api-mail : vert de /sonar réutilisé (`faa19350`, `green.py check` = 0).
- Diff depuis les `approved at` (api-mail `faa19350`, forge `16475bd3`) : vide côté code. La branche forge a reçu
  ensuite la fusion d'`origin/develop` (`bc18e285`, 43 commits du plan de contrôle, sans conflit), après laquelle
  `test_lane.sh`, `test_report.py`, `test_lane_cache.py` et `test_measure.sh` sont verts.
- DoD :
  - les points de la règle 1 (union) sont sans objet, par décision humaine. La garde des clés en double est
    faite ;
  - les règles 2 à 6 sont faites et testées ;
  - restent la relecture humaine de la PR forge (règle d'or 7) et la mesure « après » des premières
    synchronisations.
- 4a, règle 1b : sans objet. 4b : `## E2E log` vert, socle + 0 scénario (aucun écart du catalogue). 4c :
  api-mcp, client-mobile et client-angular sans impact.
- Synchronisation : api-mail déjà à jour avec `develop`.

## Sonar log

Mode A (chaîné), api-mail `faa19350`, serveur SonarQube 9.9.8 (`sonar.login`). Une analyse, aucune itération de
correction.

- Fichiers C# analysés touchés par la task : `tests/mss.mail.e2e/Parity/ScenarioCatalog.cs` et
  `tests/mss.mail.api.tests/E2e/ScenarioCatalogTests.cs`. Ce ne sont pas des fichiers exclus, d'où l'analyse
  complète.
- Build Release et cinq suites avec couverture : domaine 389, application 4 645, infrastructure 757, api 1 486,
  intégration 1 546 + 17 sautés (8 min 35 s). Tout est vert, et le vert est marqué (`green.py`, par sonar).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 95,4 % | 95,2 % | −0,2 (cible 95 % tenue) |
| New bugs / vulnérabilités / hotspots | 0 / 0 / 0 | 0 / 0 / 0 | = |
| New code smells | 0 | 1 | +1 (hérité de `develop`, voir ci-dessous) |
| Bugs / Vulnérabilités / Smells (projet) | 0 / 0 / 0 | 0 / 0 / 1 | +1 smell |
| Coverage projet | 97,4 % | 97,5 % | +0,1 |
| Duplication | 0,3 % | 0,3 % | = |
| Ratings (fiabilité / sécurité / maintenabilité) | A / A / A | A / A / A | = |

- **Smell hérité, non corrigé ici** : `csharpsquid:S4136` (surcharges non adjacentes),
  `src/Application/Helpers/MedicalSourceParts.cs:74`, `HprimSourceParts`.
  - **D'où il vient** : il est entré par task-468 (`d3feac5c`, déjà mergée sur `develop`). Il paraît « nouveau »
    parce que la dernière analyse du serveur datait du 2026-12-13 (`1e8251f1`), avant ce merge. Le fichier
    n'appartient pas au diff de task-539 (`origin/develop...HEAD` : les deux fichiers de tests ci-dessus).
  - **Pourquoi il n'est pas corrigé ici** : le corriger ferait toucher un fichier de production hors du périmètre
    de cette task du plan de contrôle (règle 6), et rejouer build et suites pour un déplacement de méthode. La
    task n'a introduit aucune dette.
  - **Suite** : à corriger par la prochaine task qui touche `MedicalSourceParts.cs`, ou par un `/sonar api-mail`
    autonome.
- Phase 2 (dette héritée) : non jouée, la baseline projet est déjà à 0 bug, 0 vulnérabilité, rating A.
- `conventions/csharp.md` : rien à ajouter, aucune correction manuelle.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/416 [awaiting-human-merge]
- `forge` (HealthPlatform.Forge, relecture humaine de la règle d'or 7) :
  https://github.com/codengine-technologies/HealthPlatform.Forge/pull/2 [awaiting-human-merge]
- Les deux se mergent ensemble (même US, règle 11). La PR forge se merge quand aucun couloir n'a de task en `wip-`
  ni `review-`.

## Merged

Mergé le 2026-12-16 par `/merge task-539 --i-tested`, **forcé par l'humain** : la nuit e2e du 2026-12-16 est rouge
(E2E-BIO-002, E2E-BIO-008, sans lien avec cette task), et le refus de `nightly.py merge-check` est levé par
décision humaine. `**Corrige la nuit**` n'est pas posé.

- `api-mail` : PR #416, squash `882b5ddf`. CI `develop` verte (Build and Publish, success). Branche distante et
  locale supprimées.
- `forge` (HealthPlatform.Forge) : PR #2, squash `0cbabd55`, mergée quand aucun couloir n'avait de task en `wip-`
  ni `review-`. Branche de relecture distante et locale supprimées, worktree retiré.

## Timings

*(généré par `tools/timing/report.sh --task task-539 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 41 s | — | — | — | 1 branche chore/ (api-mail) ; forge sans branche au /start |
| /develop | ok | 1 min 06 s | 1 (14 s) | 5 (10 min 12 s) | — | api-mail 1B/5T, reprise 2 |
| /review-code | ok | 2 min 37 s | — | — | — | — |
| /sonar | ok | 14 min 18 s | 1 (1 min 03 s) | 5 (10 min 27 s) | 2 (53 s) | api-mail 1B/5T, gate OK, 1 smell hérité de develop (task-468) |
| /lint-angular | skipped | 0.9 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 1.0 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 24 s | — | — | — | e2e ×2 (1 min 46 s) |
| /review | ok | 2 min 16 s | — | — | — | — |
| **Total cycle** | | **23 min 27 s** | **2 (1 min 17 s)** | **10 (20 min 39 s)** | **2 (53 s)** | |

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version (la task ne touche que l'outil
`mss.mail.e2e` et son test).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 1 min 46 s |
| angular | api-mail touché | ✅ verte (jouée, montage partagé) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 1 min 36 s |

- Phases : mobile — montage 70,6 s (build 18,8 + reset 1,0 + apphost 34,9 + seed 16,0), suite 31,8 s, parité 0,2 s,
  démontage 3,1 s ; angular — backend 72,3 s, suite 23,1 s, parité 0,2 s.
- Code joué : api-mail `faa19350`, client-mobile `7a61e395` (develop), client-angular `ef8de3a6`
  (feature/nova-mss-weda-integration ; arbre local modifié sur `front/.claude/compact-log.txt` seulement, sans
  effet sur l'application).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à `origin/develop`).
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.
