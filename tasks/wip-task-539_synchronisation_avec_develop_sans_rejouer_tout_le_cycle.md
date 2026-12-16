# todo-task-539 — Synchronisation avec develop sans rejouer tout le cycle

**Repos**: forge, api-mail *(forge : plan de contrôle `HealthPlatform.Forge`, playbooks `/develop`, `/review`,
`/sonar`, `/recette`, `/pilote`, outil de mesure `Tools/timing/` ; api-mail : `.gitattributes` du catalogue e2e et son
test)*
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: aucun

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

1. **Catalogue** :
   - dans un clone jetable d'api-mail, créer deux branches depuis `develop`, qui ajoutent chacune une entrée
     `E2E-ATTACH-9xx` à la fin du domaine ATTACH ;
   - fusionner l'une dans l'autre : aucun conflit, les deux entrées sont présentes ;
   - `dotnet test --filter ScenarioCatalogTests` est vert.
2. **Même entrée** : dans ce clone, deux branches montent la version du même scénario. Après la fusion,
   `ScenarioCatalogTests` est rouge, avec un message qui nomme le scénario.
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

## Timings

*(généré par `tools/timing/report.sh --task task-539 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 41 s | — | — | — | 1 branche chore/ (api-mail) ; forge sans branche au /start |
| **Total cycle** | | **41 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
