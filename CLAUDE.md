# CLAUDE.md — Forge Factory Rules

> Read automatically by all agents at startup. Non-negotiable rules.
> When in doubt about a rule → questions/, never improvise.

---

## ⭐ Règle d'or — la forge s'améliore toujours (non négociable)

**Chaque cycle laisse la forge meilleure qu'il ne l'a trouvée.** C'est l'objectif de la forge,
avant la vitesse et avant l'autonomie. Une forge qui corrige les mêmes défauts deux fois recule.
(Posée par l'humain le 2026-09-29, avec la task-347.)

1. **Tout défaut trouvé laisse une prévention**, en plus de sa correction.
   - Le défaut peut venir de `/review`, `/sonar`, du lint ou de `/e2e`, de l'humain au HAG, de
     la recette ou de la production.
   - La prévention est une **consigne** (`conventions/*.md`), un **test ou un scénario prouvé
     rouge**, ou une **règle ou un playbook corrigé** (`CLAUDE.md`, `agents/`, `.claude/commands/`).
   - Un défaut corrigé sans prévention n'est corrigé qu'à moitié.
2. **Où vit chaque prévention** :

   | Défaut | Prévention | Lue par |
   |---|---|---|
   | Règle ESLint corrigée à la main | `conventions/angular.md` | `/develop` avant tout code Angular / Ionic |
   | Règle Sonar corrigée à la main | `conventions/csharp.md` | `/develop` avant tout code C# |
   | Test e2e « vert qui ment », flaky, quarantaine, bug passé au travers du filet | `conventions/e2e.md` + scénario au catalogue | `/develop` avant tout test e2e, `/review` |
   | Fiche d'aide fausse, imprécise ou mal rattachée à une application | `conventions/aide.md` ; fiche oubliée ou périmée : `Tools/aide/aide.py check` | `/develop` avant toute fiche `Api/Mail/docs/aide/`, `/review` |
   | Étape qui bloque à tort, ou qui laisse passer | le playbook de l'étape, par une task du plan de contrôle | toute la chaîne |
   | Piège d'environnement ou d'outillage (banc, Docker, poste) | la mémoire de session, ou le README de l'outil | les sessions suivantes |

3. **Une récidive est un signal sur la lecture, pas seulement sur le code.** Une consigne violée
   dans du code frais veut dire que le fichier n'a pas été lu. On corrige la lecture (le playbook
   qui doit l'imposer), pas seulement la ligne.
4. **Le cycle rend compte de ce qu'il a appris.** Le rapport de fin de cycle de `/review` porte
   une section **« Amélioration continue »** : ce que le cycle a appris, et où c'est désormais
   capturé. S'il n'a rien appris, il le dit : « aucune leçon ». Jamais de silence.
5. **Mesurer avant d'améliorer.** Une amélioration de la chaîne se juge sur le journal
   (`metrics/timings.jsonl`) et sur des compteurs (Occurrences, registres), avant et après. Pas sur
   une impression.
6. **S'améliorer, c'est aussi retirer.** Une étape, une règle ou une consigne qui ne sert plus se
   retire, chiffres à l'appui. Exemple : `/verify-visual`, sorti de la chaîne par la task-347,
   n'avait jamais bloqué en 66 tasks, et son seul cas bloquant est couvert par `/e2e`.
7. **HAG inchangé** : s'améliorer ne donne aucun droit de merger. Les changements du plan de
   contrôle qui modifient la chaîne sont relus par l'humain avant le push.

---

## Forge philosophy — autonomous (since 2026-04-27)

> **Inversion** — la philosophie historique « la forge n'écrit pas de code,
> WindSurf le fait » a été inversée le 2026-04-27. Par défaut **la forge
> développe** ; l'humain n'intervient que pour **merger la PR finale** (HAG,
> règle 10). L'échappatoire est `/start {task-id} --no-code` qui rebascule
> l'implémentation côté humain.

### Cycle autonome par défaut

```
/po                                 (humain rédige la US)
    ↓
/start {NNN}                        (crée les branches)
    ↓ (auto)
/develop {NNN}                      (écrit code + tests, build + tests verts,
                                     PUIS passe qualité /simplify intégrée par
                                     repo — reuse/simplif/efficacité/altitude,
                                     quality only, re-valide seulement si des
                                     cleanups sont appliqués, jamais
                                     dtos-mss/interop/sdk — publie DTOs/interop/
                                     SDK NuGet, un seul push par repo, marque
                                     le vert de chaque repo validé)
    ↓ (auto)
/review {NNN} --code                (REVUE ANTICIPÉE : revue de code + règle 1b,
                                     sans build ni test ni PR — sur le code frais,
                                     avant tout Sonar / e2e)
    ↓ (auto)                        CHANGES REQUESTED corrigeable → (auto)
                                     /develop {NNN} --reprise → /review --code,
                                     boucle courte, 5 reprises au plus
    ↓ (auto, APPROVED)
/sonar {NNN}                        (cleanup SonarQube best-effort 5 itérations,
                                     api-mail uniquement — skip si non touché)
    ↓ (auto)
/mutation {NNN}                     (mesure par mutation du code nouveau d'api-mail,
                                     indicateur non bloquant — skip si non touché)
    ↓ (auto)
/lint-angular {NNN}                 (cleanup ESLint best-effort 5 itérations,
                                     client-angular uniquement — skip si non touché)
    ↓ (auto)
/lint-mobile {NNN}                  (cleanup ESLint best-effort 5 itérations,
                                     client-mobile uniquement — skip si non touché)
    ↓ (auto)
/e2e {NNN}                          (mobile et Angular : socle + scénarios ajoutés
                                     ou montés de version, parité sur ce périmètre,
                                     blocage sur rouge, écart ou panne, skip si
                                     aucune voie touchée)
    ↓ (auto)
/review {NNN}                       (VALIDATION FINALE : build + test sautés si
                                     le marqueur vert tient, DOD, e2e, revue du
                                     seul diff depuis l'approbation (fixes Sonar/
                                     lint), commit/push/sync develop, ouvre la PR,
                                     label awaiting-human-merge, rename done-*)
    ↓ (auto)                        CHANGES REQUESTED corrigeable → (auto)
                                     /develop --reprise → /review --code → …
    ↓ (auto)
/tech-writer E{NNN}                 (refresh Docs/epics/E{NNN}-{slug}.md)
    ↓
fin de cycle                        (PR en attente de merge humain — HAG)
```

`/forge` répète ce cycle séquentiellement sur tous les `tasks/todo-task-*.md`.
Chaque tâche joue son propre socle et ses scénarios ajoutés ou montés de version avant sa PR.
Les suites complètes et la parité complète sont réservées à la nuit.
Si une étape échoue, la chaîne s'arrête, écrit `questions/{task-id}.md`,
laisse la task dans son état actuel, et `/forge` passe à la task suivante.

**Objectif** : minimiser les interactions humaines. La forge est autonome
de bout en bout, sauf merge final.

### Revue anticipée et marqueur vert — une reprise ne rejoue pas toute la chaîne (depuis 2026-11-12)

> Demande humaine du 2026-11-12, sur task-449 : **8 h 34 de cycle mesuré** contre ~1 h 30 pour une
> task ordinaire. Cinq revues CHANGES REQUESTED, et chacune relançait la chaîne entière (Sonar
> ≈ 15 min, deux voies e2e ≈ 20 min, la suite api-mail rejouée par `/develop` puis par `/review`
> ≈ 2 × 7 min) pour un correctif de quelques lignes. Plusieurs bloquants étaient nés du correctif
> précédent (B3 → B4, S4 → B1, S1 → B2) : la revue arrivait trop tard pour coûter peu.

1. **La revue de code passe juste après `/develop`** : `/review {id} --code` relit le diff (règle 1b,
   sécurité, conventions, preuves rouges) **sans build, sans test, sans PR**. CHANGES REQUESTED
   corrigeable → `/develop --reprise` → `/review --code` : la boucle courte ne contient ni Sonar ni
   e2e. APPROVED → `/sonar` → `/mutation` → lint → `/e2e` → `/review` (validation finale), une seule fois.
2. **Une reprise se relit d'abord comme un correctif** : la revue qui suit une reprise lit en
   premier le diff de la reprise et cherche ce qu'il **a cassé** (un correctif qui introduit le
   bloquant suivant), avant de vérifier les constats corrigés.
3. **Marqueur vert partagé** (`Tools/green/green.py`) : toute étape qui vient de jouer build +
   suite complète d'un repo au vert **marque** son empreinte (HEAD + diff + non suivis — celle des
   voies e2e). `/review` **vérifie** avant de rejouer : même empreinte → build + tests non rejoués
   (la preuve existe pour ce code exact) ; sinon, ou au moindre doute, il rejoue. Tests :
   `python -m unittest Tools/green/test_green.py`.
4. **e2e une fois, sur du code approuvé** : `/e2e` ne tourne plus pendant les reprises de revue.
   Quand une reprise corrige un **parcours rouge**, `/develop` rejoue d'abord les seuls scénarios
   rouges (`--serve-only` + `playwright --grep E2E-…`) pour voir le correctif vert, puis la chaîne
   rejoue le socle et les scénarios créés ou montés de version sur les deux clients avant la PR.
5. **Rattraper `develop` n'est pas une reprise** (task-539, demande humaine du 2026-12-16 : task-470 et task-472
   refusées par `/recette` en code 4, chaque rattrapage coûtait une reprise complète, ≈ 1 h 30 à 2 h). Quand la
   fusion avec la branche d'intégration est en conflit (`/review` étape 8, ou `/recette` code 4 avec l'accord de
   l'humain), un passage « synchronisation » lance `/develop --synchro` : fusion, résolution qui garde les deux
   côtés, build + suite complète, puis `/review --code` sur **la seule résolution** (`git show --remerge-diff`).
   `/sonar` saute quand la fusion est le seul code nouveau, et `/e2e` ajoute les scénarios que la fusion a apportés
   (`lane_cache.py --since-base`). Compteur séparé `**Synchronisations**: N`, 3 au plus ; `**Reprises**` ne bouge
   pas. Une résolution refusée par la revue repasse en reprise ordinaire. Le catalogue `e2e/scenarios.yml` reste en
   fusion normale : la fusion « union » essayée par task-539 entrelaçait deux entrées (décision humaine du
   2026-12-16) ; le chargeur refuse désormais une clé en double dans une entrée.

Les garde-fous : 5 reprises au plus, un même bloquant revenu une seconde fois arrête la chaîne
(règle 13, relevée le 2026-11-18), HAG au merge. Mesure attendue (règle d'or 5) : un tour de reprise ≈ 15 min au lieu de ≈ 45 min,
coût fixe de fin de cycle inchangé — à vérifier par `report.sh --last N` sur les tasks suivantes.

### Instrumentation — le cycle se mesure (depuis 2026-08-31)

**Chaque étape de la chaîne mesure son coût, et aucune durée n'est estimée par
un agent.** L'outillage vit dans `Tools/timing/` et écrit un journal
append-only versionné : `metrics/timings.jsonl`.

```bash
Tools/timing/step.sh start --task {task-id} --step develop
Tools/timing/measure.sh --task {task-id} --step develop --repo api-mail \
    --cwd Api/Mail --kind build -- dotnet build HealthPlatform.Api.Mail.sln
Tools/timing/step.sh end --task {task-id} --step develop --status ok
```

- **Deux granularités** : la durée de chaque étape (`step.sh`), et le coût de
  chaque commande lourde (`measure.sh`, dimension `--kind` : `build`, `test`,
  `scan`, `lint`, `capture`, `restore`, `nuget-wait`).
- **Toujours invoqué depuis la racine du workspace**, avec `--cwd {repo-path}`
  au lieu d'un `cd` préalable : c'est ce qui garantit que le chemin du wrapper
  résout toujours. Un `--cwd` introuvable sort en 66 **sans** exécuter la
  commande.
- **`measure.sh` est transparent** : sortie et code retour inchangés, commande
  exécutée telle quelle — envelopper une commande ne change ni la logique
  RED/GREEN ni le comportement du scanner Sonar. Une panne du harnais ne casse
  jamais une étape (tous ses chemins sortent en 0).
- **Le skip se mesure aussi** (`--status skipped`) : sinon on ne distingue plus
  « gratuit » de « pas mesuré ».
- **Restitution** : `step.sh end` régénère la section `## Timings` du task file
  (reprise par `/review` dans son rapport de fin de cycle), et `/forge` publie
  `report.sh --last N` + `report.sh --by-kind` dans son rapport de run.
- **Pourquoi** : le coût du cycle était jusque-là *compté sur les playbooks*
  (« ~13 builds et ~11 suites de tests pour une task backend »), jamais mesuré.
  Toute optimisation de la chaîne — supprimer un build redondant, sortir la
  dette legacy du chemin critique, paralléliser des lanes — était donc un pari.
  Le journal transforme les paris en avant/après chiffré.

Protocole détaillé, vocabulaire des kinds et limites assumées :
`Tools/timing/README.md`.

### Notifications Telegram — la forge prévient quand elle attend l'humain (depuis 2026-11-11)

La forge envoie un message Telegram (bot `@healthplatform_forge_mail_bot`) aux moments où elle
attend l'humain. Le mécanisme est **branché sur des points fixes, pas sur les playbooks** : aucun
agent n'a à y penser, donc aucun ne peut l'oublier.

| Moment | Déclencheur | Message |
|---|---|---|
| Question d'arbitrage | hook `PostToolUse` (Write) sur `questions/task-*.md` (`.claude/hooks/notify-question.sh`) | 🛑 id, étape, titre de la question |
| PR prête pour le merge (HAG) | `Tools/timing/step.sh end --step review --status ok` | ✅ id, titre, liens des PRs |
| Étape en échec | `Tools/timing/step.sh end --status failed` | ⚠️ id, étape |
| Fin d'un run `/forge` | dernière commande du run (`.claude/commands/forge.md`) | 📦 bilan, une ligne par task |

- **Envoi** : `Tools/notify/notify.sh`, **best-effort comme le timing** : il sort toujours en 0,
  borné à 5 s. Sans identifiants, il se tait. Tests : `bash Tools/notify/test_notify.sh`.
- **Identifiants hors dépôt** : `TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID`, dans l'environnement
  ou dans `~/.forge-telegram.env`. **Jamais commités.**
- **Rien de sensible ne part** : Telegram est un service externe. Seuls partent l'identifiant et le
  titre de la task, l'étape, le titre de la question et les liens des PRs. **Jamais** le corps d'une
  question ni d'un task file. Une question réécrite avec « Résolu » en tête ne notifie pas.
- **Interrupteurs** : `FORGE_NOTIFY=off` coupe tout ; `FORGE_NOTIFY_DRY_RUN=1` écrit le message
  sur stdout au lieu de l'envoyer.
- **Limite assumée** : une question écrite autrement que par l'outil Write (heredoc Bash) ne
  déclenche pas le hook. Les playbooks écrivent `questions/` avec Write.

### Anti-veille — le poste ne s'endort pas pendant la chaîne (depuis 2026-11-12)

Une veille Windows sur inactivité tue un cycle en plein build ou en pleine voie e2e, comme elle
a déjà rendu VOID des tirs de banc (2026-08-07, 2026-08-24). La forge tient donc le poste éveillé
tant qu'elle travaille, par le même principe que les notifications : **branché sur des points
fixes, pas sur les playbooks**.

| Moment | Effet |
|---|---|
| `step.sh start`, `step.sh end` (statut ≠ `failed`), chaque `measure.sh` | arme ou prolonge un **bail de 3 h** |
| `step.sh end --status failed`, fin de `tech-writer`, fin de `merge` | relâche : la forge attend l'humain ou a fini |
| fin d'un run `/forge` (`.claude/commands/forge.md`) | relâche |

- **Outil** : `Tools/keepawake/keep-awake.sh {ensure|release|status}`, qui lance en arrière-plan
  `keep-awake.ps1` (`SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)`, dérivé du script
  du banc de charge). Best-effort : sort toujours en 0, silencieux, no-op hors Windows. Tests :
  `bash Tools/keepawake/test_keep_awake.sh`.
- **Le bail protège de l'oubli** : si la forge plante ou si la session est coupée, plus rien ne le
  touche et la veille normale revient seule au bout de 3 h. Durée fixée sur le journal : plage
  silencieuse p99 de 71 min dans une étape.
- **Rien n'est modifié dans le système** (pas de `powercfg`) : l'état retombe avec le processus.
  L'écran peut s'éteindre, et fermer le capot ou demander la veille reste possible.
- **Preuve d'armement** : `metrics/.state/keep-awake.log` porte une ligne `ARME` avec l'état rendu
  par l'API. Sans elle, le poste n'est pas protégé (piège UInt32 du banc, 2026-08-24).
- **Interrupteur** : `FORGE_KEEPAWAKE=off`. État à la main : `Tools/keepawake/keep-awake.sh status`.

### Serena — les références d'api-mail par le serveur de langage (essai depuis le 2026-11-30)

Serena est un serveur MCP qui branche l'agent sur Roslyn. Il donne les **références exactes** d'un
symbole d'`api-mail`, tests compris, là où un `git grep` ramène les homonymes et les commentaires.
(Demande humaine du 2026-11-30.)

- **Périmètre** : `api-mail` (1 641 fichiers `.cs`, serveur MCP `serena-apimail`) et `client-angular`
  (monorepo Nx `Client/Angular/front`, ~1 800 fichiers `.ts`, serveur MCP `serena-angular`, ajouté
  le 2026-11-30 à la demande de l'humain). Les autres dépôts sont assez petits pour Grep. Un
  serveur par dépôt : Serena n'active qu'un projet à la fois. Serena ne voit rien entre dépôts :
  `contract_impact.py` reste le seul contrôle des consommateurs.
- **Lecture seule** : Serena sert à **trouver** (`s.lsp.find_referencing_symbols`, `find_symbol`,
  `get_symbols_overview`, `find_implementations`). On lit et on modifie avec les outils de Claude
  Code. Ses fonctions `edit`, `shell` et `mem` sont exclues (`excluded_apis` de
  `~/.serena/serena_config.yml`, donc pour tout projet) :
  elles écrivent hors des outils de Claude Code, donc **hors des hooks** `guard-shared.sh` et
  `verify-before-push.sh`.
- **Ses consignes cèdent aux nôtres.** Son manuel (`initial_instructions`) interdit Read et Edit
  sur le code et propose un « onboarding » et des mémoires. On ne suit ni l'un ni l'autre : la
  mémoire de la forge reste `CLAUDE.md`, `conventions/` et les playbooks.
- **Où la chaîne s'en sert** (chaque usage est imposé à son étape, règle d'or 3) :

  | Étape | Usage | Gain attendu |
  |---|---|---|
  | `/develop` Step 4 (0b), Step 5b | localiser le code, lire les seules méthodes utiles, lister les appelants avant de modifier | moins de lecture de fichiers entiers ; l'impact connu avant le code, donc moins de reprises |
  | `/develop` Rules | vérifier un « code mort » avant suppression | pas de récidive task-456 |
  | `/review --code` après reprise | appelants de ce que la reprise a changé | trouver le bloquant né du correctif au premier passage |
  | `/review` étape 5 (relecteur indépendant) | appelants hors diff, harnais d'intégration (règle 1b), accès à une base de boîte (règle 14) | constats plus sûrs, moins de faux positifs d'homonymes |
- **Best-effort, jamais un motif d'arrêt** : Serena absent, en timeout ou en erreur → `git grep`,
  comme avant.
- **Le repli se dit** : le `## Develop log` et le `## Code Review Summary` portent une ligne
  `Serena : utilisé ({n} recherches)` ou `Serena : indisponible ({raison}), repli git grep`. Sans
  elle, un repli silencieux rend la mesure inattribuable. Journal de chaque appel, côté poste :
  `~/.serena/logs/{date}/mcp_*.txt`.
- **Installation, propre au poste** : entrée `serena-apimail` du `.mcp.json` (non versionné), lancée par
  `uvx --from git+https://github.com/oraios/serena@{commit} serena start-mcp-server --context claude-code
  --project D:/TechWatch/HealthPlatform/Api/Mail --open-web-dashboard False` (même commande avec
  `Client/Angular/front` pour `serena-angular`). Les dossiers `.serena/` sont exclus par le
  `.git/info/exclude` de chaque dépôt, **jamais commités** : non ignorés, ils changeraient
  l'empreinte de `lane_cache.py` (voie Angular comprise) et du marqueur vert. Côté
  `client-angular`, l'humain ne voit pas `.serena/` dans son `git status`. Vérifié le 2026-11-30 : build
  d'api-mail vert (48 s) avec Serena actif, sans verrou sur `obj/`.
- **Mises à jour** :
  - **Le code** : Serena suit les fichiers sans redémarrage. Vérifié le 2026-11-30 : un appelant
    ajouté dans un nouveau fichier est vu (~30 s la première fois, le temps que Roslyn l'intègre),
    puis disparaît à la suppression du fichier. Un changement de branche est le même mécanisme.
  - **Le logiciel** : épinglé sur un commit (`@{commit}` dans `.mcp.json`, aujourd'hui
    `46f5dca7`, version 2.1.1.dev0). Sans épingle, `uvx` suivrait la branche principale et Serena
    changerait sans décision ni mesure. Monter de version = changer l'épingle sur les deux entrées,
    redémarrer, refaire le contrôle Serena / grep, puis noter le nouveau commit ici.
- **Mesure (règle d'or 5)** : avant l'essai, sur task-462 à task-501 (9 cycles complets), durée
  de cycle médiane 2 h 50 et 15 reprises (médiane 1). On compare `report.sh --last N` et les
  `**Reprises**` sur les tasks backend suivantes. Sans gain, Serena se retire (règle d'or 6) :
  entrée du `.mcp.json`, dossier `.serena/` et cette section.

### Branche staging par run `/forge`

Chaque run `/forge` **agrège le travail validé de toutes ses tasks sur une
branche staging par repo pushable**, pour que l'humain puisse `git checkout`
**une** branche et tester le lot complet de bout en bout au lieu de jongler
entre N branches `feat/*`.

- **Nom** calculé par `Tools/tasks/task-file.sh staging {début} {fin} {date} {couloir}`.
  Conserver les anciennes branches `forge/staging-task-…` jusqu’à leur nettoyage habituel.
  Format `forge/hpf-staging-task-{début}-{fin}-{date}-{couloir}` (`{début}`/`{fin}` =
  plus petit / plus grand task-id du backlog du run, même id deux fois si une
  seule task ; `{date}` = `YYYYMMDD` ; `{couloir}` = `Tools/lanes/lane.sh id`, sans quoi des
  couloirs parallèles calculeraient le même nom). Même nom sur tous les repos du couloir.
- **Fraîche depuis `develop`** : créée paresseusement depuis `origin/develop`
  à la première task validée qui pousse un `feat/*` sur ce repo. Jamais
  réutilisée d'un run à l'autre, jamais périmée, jamais de branche vide.
- **Scope** : repos pushables (`api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `dtos-mss`, `sdk`,
  `host`, `interop-cda`) et **`client-angular`**. Sa staging est tirée d’`origin/feature/nova-mss-weda-integration`, jamais de `next`
  ni de `master`, et n'a pas de PR. **Jamais** `devops`, `psc-proxy-*`.
- **Dernier maillon par task, après `/review`** : `git merge --no-ff
  $branch` d'une branche **déjà nettoyée par toute la chaîne qualité**
  (la passe `/simplify` de `/develop`, puis `/sonar`, `/lint-angular`,
  `/lint-mobile` ont committé leurs fixes sur `feat/*` **avant** `/review`). Staging hérite mécaniquement
  de tous les fixes qualité ; aucune re-qualification sur staging.
- **Best-effort, jamais un point d'échec** : un conflit d'agrégation →
  `git merge --abort`, log, la PR `feat/* → develop` de la task reste intacte,
  la task reste `done-*`, le run continue.
- **HAG préservé, pas de PR staging** : les PRs `feat/* → develop` par task
  (label `awaiting-human-merge`) restent inchangées et sont le véhicule de
  merge. La branche staging n'a **aucune** PR vers `develop` et la forge ne
  merge **jamais** `develop` (règle 10). Seules les tasks passées par `/review`
  (build + tests + DOD + code review verts) rejoignent staging.

### Couloirs parallèles — une forge par machine (depuis le 2026-12-10)

Demande humaine du 2026-12-10 : des VM de dev sur l'ESXi (`forge-1` à `forge-3`, puis `forge-4` le 2026-12-13, `forge-5` le 2026-12-16 et `forge-6` le 2026-12-20,
Ubuntu 24.04, pilotées par Orca) font tourner chacune sa forge, en plus du poste de l'humain. **La liste des VM fait
foi dans Orca** (`orca environment list`), jamais dans un playbook : `/pilote` la lit à chaque appel (corrigé le
2026-12-14, forge-4 était oubliée par une liste écrite en dur). Chaque machine est un
**couloir** : ses propres clones, son Docker, ses ports e2e. Les couloirs ne partagent qu'une chose,
le plan de contrôle. Dans un couloir, la chaîne reste séquentielle. Entre couloirs, un seul outil
arbitre : `Tools/lanes/lane.sh` (tests : `bash Tools/lanes/test_lane.sh`).

- **Réserver une task** : `lane.sh claim {task-id}` (`/start` step 4b, **avant** toute branche). Le
  push sur `origin/develop` fait foi : deux couloirs qui visent la même task, un seul gagne, l'autre
  reçoit **3** et prend la suivante. La task porte `**Couloir**: {couloir}` sous `**Repos**:`.
- **Porteurs de contrat** : une task qui liste `dtos-mss`, `sdk` ou `interop-cda` n'est réservée que si
  aucune task `wip-`/`review-` n'en liste un (sinon **4**, la task reste en `todo-*`). Deux contrats
  changés en parallèle depuis le même `develop` publieraient chacun un paquet ignorant l'autre. Les
  numéros de version, eux, ne se télescopent pas : `{run_number}.0.0` de la CI. Limite assumée : la
  branche paresseuse de `dtos-mss` échappe au contrôle quand la task ne liste pas le dépôt.
- **Tout commit du plan de contrôle se pousse par `lane.sh sync "message" [chemins…]`** : commit, fusion
  d'`origin/develop` (merge, règle 4), push, cinq essais. Plus de `git push` direct depuis la racine :
  trois couloirs y poussent en même temps. `sync` pose aussi le bit d'exécution de tout script `.sh`
  commité : sous Windows, git et GitKraken l'oublient, et l'appel direct échoue alors sur les VM Linux
  (deux fois le 2026-12-10). `Tools/repos/pull.sh` signale à chaque `/start` un script resté sans bit.
  `sync` embarque aussi toujours `metrics/timings.jsonl`, nommé ou non (task-539) : un commit qui ne nommait que
  le task file laissait le journal sur la machine (180 lignes de forge-3 jamais poussées). Et `report.py --sync`
  garde les lignes de `## Timings` des étapes absentes du journal local, au lieu de les effacer.
- **`metrics/timings.jsonl` fusionne en `union`** (`.gitattributes`) : des ajouts concurrents gardent
  toutes les lignes au lieu d'un conflit. Avant la fusion, `lane.sh claim` commite séparément les
  mesures en attente, dont celle du début de `/start` (task-575). Ce commit reste local si la
  réservation échoue. Seul le push de la réservation attribue la task au couloir.
- **Nom du couloir** : `$FORGE_LANE`, sinon le nom de la machine (`lane.sh id`). Les VM le posent dans
  `~/.forge-vm.env`.
- **VM** : création, provisionnement, clonage et service Orca par les scripts idempotents de
  `Tools/devvm/`. Secrets dans `~/.forge-vm.env` (600), jamais commités. Ce que `/e2e` attend et qu'aucun clone
  n'apporte (Postgres `postgres-pgvector`, certificat de dev, jeux de test `JEUX_TESTS_FULL` non versionnés, secrets
  de l'AppHost repris d'`Api/Mail/.env` du poste sauf les clés Flagsmith / Seq propres à chaque machine) se pose
  depuis le poste : `bash Tools/devvm/e2e-prereqs.sh forge-1 forge-2 forge-3 forge-4 forge-5 forge-6` (2026-12-11, `/e2e` bloqué sur forge-2).
- **Profil IA e2e** : `e2e-prereqs.sh` vérifie le vecteur réellement servi et la dimension d'embedding injectée par l'AppHost ; les deux doivent rester à 768, faute de quoi la recherche retourne 409.
- **Linux** : le dossier est `Docs/` (majuscule). Écrire `docs/epics` créerait un second dossier
  (9 playbooks corrigés le 2026-12-10). L'anti-veille est sans effet hors Windows, ce qui ne gêne
  pas : les VM ne dorment pas.
- **Mise à jour de la forge elle-même** : son code (`CLAUDE.md`, `.claude/`, `agents/`, `Tools/`) se
  change sur le poste, est relu par l'humain (règle d'or 7), puis poussé. Chaque couloir le récupère
  seul : `pull.sh` au début de `/forge` et à chaque `/start`, et la fusion d'`origin/develop` par
  `lane.sh claim` et `sync`. Un outil, un hook ou un `agents/*.md` s'applique dès l'appel suivant.
  `CLAUDE.md` et la configuration des hooks (`.claude/settings.json`) sont chargés au démarrage de la
  session : `pull.sh` signale leur changement, l'agent relit `CLAUDE.md`, et les hooks ne changent qu'à
  la session suivante. D'où **une nouvelle session de chat par run `/forge`** sur chaque VM. Un
  changement incompatible (champ renommé, étape qui attend ce que la précédente n'écrit pas encore) se
  pousse quand aucun couloir n'a de task en `wip-` ni `review-` (`/status`). L'outillage installé sur
  les VM (Claude Code, serveur Orca, .NET, Playwright) n'est pas dans le dépôt : `Tools/devvm/provision.sh`,
  idempotent, se relance pour le mettre à jour. Claude Code et Codex se mettent à jour seuls chaque matin, sur une VM
  libre seulement : minuteur `forge-agents-update` (`Tools/devvm/agents-update.sh`, 05:30 à 07:30, depuis le 2026-12-20).
- **Mesure (règle d'or 5)** : débit de tasks par jour et durée de cycle par couloir
  (`report.sh --last N`), comparés à la forge mono-poste. Les tasks qui reviennent en conflit au merge
  sont le signal à surveiller.

### Pilotage des couloirs — `/pilote` (Orca, depuis le 2026-12-12)

Demande humaine du 2026-12-12 : une session Orca du poste **répartit sur les VM des tasks choisies par l'humain**.
`/pilote 488 520 521` donne une task à chaque VM libre : un **worker Orca** (`orca orchestration worker-start --on
forge-N --worktree name:develop-forge-N --agent claude`) y joue `/start {task-id}`, donc le cycle complet de la task,
dans une session neuve (`Tools/pilot/brief-start.md`). Les tasks en surnombre attendent en file. Orca réveille le
coordinateur à chaque compte rendu (`worker_done`) ; il lance alors la task suivante sur la VM libérée, puis fait le
rapport d'ensemble.

> ⚠️ **Inversé le jour même, décision humaine.** La première version lançait un run `/forge` complet sur chaque VM, qui
> puisait dans tout le backlog. L'humain a arrêté ce premier run et l'a fait annuler. **`/pilote` ne lance jamais
> `/forge`** : seules partent les tasks que l'humain a listées.

- **Le coordinateur sérialise** deux tasks qui partagent un porteur de contrat (`dtos-mss`, `sdk`, `interop-cda`) ou
  le plan de contrôle (`**Repos**: forge`). Une task dont la dépendance est plus tôt dans la liste attend sa PR.
  `lane.sh claim` reste le verrou de chaque task, contre un cycle lancé à la main en même temps.
- **Le coordinateur n'écrit pas de code et ne merge jamais** (HAG). Rien ne se code sur le poste depuis Orca : les
  hooks du projet n'y tournent pas ; sur les VM Linux, ils tournent.
- Les VM sont en mode bypass : un worker ne demande pas de permission (test à blanc du 2026-12-12 sur `forge-1`,
  `/pilote --test`). Une décision humaine passe toujours par `questions/` et Telegram.
- **Bot `pilote-forge`** (décision humaine du 2026-12-14) : le coordinateur devient un bot Orca permanent du poste, créé
  à la main dans l'interface d'Orca ; la file avance même Orca fermé. Son `SOUL.md` est versionné dans
  `Tools/pilot/soul.md`. Chaque task est un **item** du bot (comptes rendus, PR). Un worker qui attend l'humain
  déclenche aussi un message Telegram. `/pilote --reprendre {task-id}` relance, à la demande de l'humain, une task
  arrêtée sur une question tranchée, sur la VM de son couloir.
- **Veille des silences** : l'automation `pilote-point` (toutes les 15 min) lance en precheck un détecteur
  déterministe, `Tools/pilot/point.py`, qui lit le journal de mesure poussé sur `origin/develop` et compare le silence
  de chaque task au p95 mesuré de son étape. Le bot n'est réveillé que par un silence nouveau ; une task qui attend
  l'humain n'en est jamais un. Lecture seule : la veille prévient, l'humain décide.
- Playbook : `.claude/commands/pilote.md`. Guide d'Orca de la version installée : `orca skills get orchestration`.

### Recette humaine sur le poste — `/recette` (depuis le 2026-12-15)

Demande humaine du 2026-12-15 : les VM codent, mais l'humain ne peut lancer l'application et la tester que sur son
poste. `/recette {task-id}` monte le code d'une task dont les PR sont ouvertes, dans l'**environnement réel** du
poste : connexion PSC, proxy local, ports habituels, base de la boîte choisie par l'adresse Keycloak. Seul le code
est jetable : des copies `git worktree` détachées dans `D:\recette\{task-id}\`, fusionnées localement avec leur
branche d'intégration si besoin. Les clones de l'humain ne changent pas.

- **Bases sauvegardées avant le montage** : le registre et les bases de boîtes de dev, jamais celles du banc.
  `/recette {task-id} ko` les restaure. `/recette {task-id} ok` les garde : après le merge, `develop` porte le même
  code, migration comprise.
- **`ok`** : tout est défait, la recette est notée dans le task file, et l'humain tape `/merge {task-id} --i-tested`
  (HAG, règle 10 : `/recette` ne merge jamais).
- **`ko`** : tout est défait et les bases sont restaurées. Les constats vont dans `## Retours de recette`, et un
  passage « recette humaine » dans le `## Code Review Summary` (lu par `/develop --reprise`). La task repasse en
  `wip-*` avec une reprise de plus, et ses PR restent ouvertes. La relance est un geste humain :
  `/pilote --reprendre {task-id}` pour une task de VM, sinon `/develop {task-id} --reprise`.
- **N'arrête rien que la recette n'a pas lancé** : ports pris → l'outil s'arrête et les liste. Il retire seulement ce
  qu'il a créé, plus les conteneurs persistants du clone de dev (mêmes ports), avec `rm -f` sans `-v`. Ces
  conteneurs se recréent au prochain lancement normal.
- **Outil** : `Tools/recette/recette.py` (tests : `python -m unittest Tools/recette/test_recette.py`). Mesuré par
  l'outil sur task-468 le 2026-12-15 : montage 114 s (sauvegarde de 145 Mo comprise), arrêt 24 s, restauration 37 s.
- **Mesure (règle d'or 5)** : `step.sh --step recette`, statut `ok` ou `changes`. On suit la part des recettes ko,
  et les écarts que la recette trouve mais que `/e2e` n'a pas vus : ce sont des trous du filet, à combler dans
  `conventions/e2e.md`.
- Playbook : `.claude/commands/recette.md`.

### Mutation du code nouveau — `/mutation` (task-592, mesure fiabilisée par task-602)

Demande humaine du 2026-12-22 : la couverture de lignes d'api-mail est de 97,5 %, mais BugHunter a confirmé 13 défauts
sur 16 unités explorées. Une ligne exécutée par un test n'est pas une ligne vérifiée. Après `/sonar`, `/mutation` fait
introduire par Stryker.NET de petites erreurs dans les méthodes de production d'api-mail que la task a modifiées, puis
rejoue les tests unitaires. Un mutant qui survit est un comportement que les tests joués ne vérifient pas.

- **Indicateur, jamais bloquant** : score par fichier et survivants des lignes modifiées dans le `## Mutation log`,
  recopié par `/review` dans la PR api-mail et dans le rapport de fin de cycle. Ni `questions/`, ni arrêt.
- **Aucune modification d'api-mail** : une copie `git worktree` jetable, où le seul projet de tests muté passe de
  `xunit.v3.mtp-off` à `xunit.v3`. Sous `mtp-off` (VSTest), Stryker rend un **faux 0 %** : l'outil le détecte et ne
  rend alors aucun score. Basculer api-mail casserait la couverture de Sonar, les `--filter` des preuves rouges et la CI.
- **Une fois, sur le code approuvé**, jamais dans la boucle courte des reprises. Tests d'intégration hors périmètre.
  Appels de journalisation filtrés. Durée bornée (20 min par défaut) : au-delà, rapport partiel.
- **Le code métier d'abord** (task-602) : `Domain`, `Application`, `Infrastructure`, puis `Api`. Seules les méthodes que
  le correctif touche sont mutées. Pour `Application`, seules les classes de tests liées aux fichiers mutés sont jouées :
  la suite entière vidait la borne avant le premier mutant, et une task sur 9 seulement avait un score complet.
- **Un survivant n'est pas annoncé plus fort qu'il n'est prouvé** : le log nomme les projets de tests joués, en entier ou en
  partie. Mutants statiques hors score, mutants non compilables comptés par fichier, SHA muté écrit même en échec.
- **Mesure et décision** : `step.sh --step mutation`, `measure.sh --kind mutation`. Après **10 tasks** api-mail passées par
  la version de task-602, la forge propose à l'humain, chiffres à l'appui, de garder l'étape, d'y ajouter une passe qui
  écrit les tests manquants, ou de la retirer (règle d'or 6).
- Playbook : `agents/mutation.md`. Outil : `Tools/mutation/` (tests : `python -m unittest Tools/mutation/test_mutation.py`).

### Audits de code par Codex — `/audit-code` (depuis le 2026-12-20, task-577)

Demande humaine du 2026-12-20 : les audits passés (E025, client-angular, recherche) ont tous été faits par Claude ; un
second modèle n'a pas les mêmes angles morts. `/audit-code {périmètre}` confie à Codex la recherche de défauts dans un
périmètre du code (`Tools/audit/perimetres/`, premier : `envoi-brouillons`). **Hors chaîne**, lancé par l'humain sur
le poste.

- **Lecture seule par construction** : Codex tourne sur une VM libre (`nightly.py busy`), dans des clones dédiés
  (`~/audit/ws`) sans adresse de push, et **dans une cage bubblewrap** : ni `~/.forge-vm.env`, ni clones du couloir, ni
  Docker, environnement vidé. La cage est prouvée avant chaque campagne (`audit.py verify`). Ni worker Orca ni
  `/pilote` : Orca lance Codex hors bac à sable, avec les secrets du couloir lisibles (constaté le 2026-12-20).
- **Codex envoie à OpenAI ce qu'il lit** (accepté par l'humain le 2026-12-20) : du code versionné seulement. Un nouveau
  périmètre se relit avant sa première campagne (règle d'or 7).
- **Findings prouvés** : `fichier:ligne` au SHA audité, extrait, cause, effet pour le médecin, gravité, verdict
  **confirmé** (test vu rouge, joint), **plausible** ou **écarté**, prévention (règle d'or 1). `audit.py check` refuse
  un extrait absent du fichier, un confirmé sans rouge, un identifiant en double et toute donnée sensible. Un rapport
  refusé n'est pas publié.
- **Contre-vérification** : l'agent `reviewer` cherche à réfuter chaque finding (maintenu, requalifié, réfuté). Les deux
  avis restent, l'humain tranche.
- **Registre** `Docs/audits/code/registre.md` : `CODE-NNN` jamais réattribué, liste des déjà connus, amorcé avec les
  trois audits passés. **La campagne ne rédige aucune task** : l'humain choisit, `/po` rédige et passe la ligne en
  `task`.
- **Mesure et retrait** : `step.sh --task audit-{date}-{périmètre} --step audit`, bilan dans le rapport, table des
  campagnes du registre. Après trois campagnes sans finding critique ou majeur maintenu devenu task, la forge propose le
  retrait (règle d'or 6).
- Playbook : `agents/audit-code.md`. Outil : `Tools/audit/` (tests : `python -m unittest Tools/audit/test_audit.py`).

### Règles métier éprouvées — `/epreuve` (depuis le 2026-12-24)

Demande humaine du 2026-12-24, après quatre essais (`Docs/audits/tests/essais-2026-12-24/rapport.md`) : ce qui trouve
les défauts, c'est une **règle métier** vérifiée sur des milliers de cas générés, pas l'outil. `/epreuve {périmètre}`
l'applique à un périmètre d'api-mail. **Hors chaîne**, lancé par l'humain.

- **L'humain valide 3 à 7 règles** en langage médecin, seul arrêt avant le rapport. Un seul kit, trois générateurs :
  textes, fichiers, gestes.
- **Carte par graphify** (analyse locale, sans IA) : portes d'entrée, autres écritures de la même donnée, méthodes sans
  test direct. Une aide à la lecture, jamais une preuve.
- **Un vert se prouve** : nombre de vérifications et défaut volontaire vu, sinon `epreuve.py check` refuse le rapport.
- **Les tests existants sont jugés aussi** (demande humaine du 2026-12-25) : Stryker sur les méthodes du périmètre, puis les
  défauts volontaires et les survivants importants rejoués contre les tests, intégration comprise. Ce que rien ne voit
  devient la section « Tests à ajouter » du rapport, obligatoire.
- **Copie jetable** : api-mail n'est pas modifié. **Aucune task pour un constat** : l'humain choisit, puis `/po`.
- **Elle livre les tests manquants** (demande humaine du 2026-12-31, task-645) : tests verts, tests rouges portant leur constat,
  mutants triés ; `check` refuse un dossier incomplet. Une seule task est rédigée, « tests verts », dans `tasks/onhold/` : elle
  n'en sort qu'à l'accord de l'humain.
- **Son générateur reste** (task-645) : suite `Epreuves/` d'api-mail, hors des `dotnet test` ordinaires, rejouée chaque nuit après
  `/e2e`. Les écarts connus sont déclarés dans `tests/epreuves.json`, et **le correctif d'un constat retire sa ligne**.
- **Mesure et retrait** : après trois campagnes sans défaut critique ou majeur devenu task, la forge propose le retrait. Le rejeu
  de nuit se juge à part, après 14 nuits.
- Playbook : `agents/epreuve.md`. Outil : `Tools/epreuve/` (tests : `python -m unittest Tools/epreuve/test_epreuve.py`).

### Documentation du médecin — complète et à jour (`Tools/aide/`, task-631)

Demande humaine du 2026-12-29 (EPIC E030) : une IA répond au médecin avec les seules fiches `Api/Mail/docs/aide/`. Une fiche
fausse donne une réponse fausse. La documentation suit donc le code, dans la même livraison.

- **`aide.py check --task {task-id}`** : refuse une fiche que **cette** task rend périmée (scénario monté, libellé cité
  disparu) et un scénario qu'**elle** ajoute sans fiche. Un retard plus ancien est listé, jamais bloquant. Joué par `/develop`
  (Step 6c), `/review` (étape 4d, les deux modes) et `/correctif`. Trace : `Aide : fiche mise à jour | sans objet`.
- **`aide.py couverture`** : ce qui est expliqué, écarté ou manquant, relevé dans le code des deux clients, le catalogue e2e et
  les messages du serveur. Rien n'est écrit à la main, sauf les mises à l'écart, chacune avec sa raison
  (`Tools/aide/couverture.json`).
- **Une source introuvable est une erreur (code 2)**, jamais un feu vert. L'outil dit qu'un sujet est abordé, pas qu'il l'est
  bien : la relecture reste nécessaire.
- **Une fiche n'est pas du code** : api-mail changé seulement sous `docs/aide/` ne déclenche ni `/sonar`, ni `/mutation`, ni
  `/e2e` ; build et tests des fiches suffisent.
- **La nuit constate** : nombre de contenus périmés et de manques dans le compte rendu e2e, sans rien bloquer.
- **Mesure (règle d'or 5)** : durée du contrôle, et refus pour fiche oubliée, relus après 10 tasks.
- Guide d'écriture : `conventions/aide.md`. Tests : `python -m unittest Tools/aide/test_aide.py`.

### Contre-analyse des fiches BugHunter — `/contre-analyse` (depuis le 2026-12-23)

Décision humaine du 2026-12-23 : BugHunter (Codex) découvre et relit ses défauts avec le même modèle. Ses défauts de
code sont réels, mais ses fiches se trompent souvent sur la probabilité, l'effet à l'écran ou la portée (sur 9 fiches
examinées : 3 justes, 5 corrigées, 1 doublon). L'objectif : **un défaut qu'un médecin remonterait au support**, pas un
cas limite.

- **Porte** : `/start` (étape 1b) refuse une task `**Origine**: BugHunter BH-…` sans contre-analyse et la lance
  (`Tools/contre-analyse/gate.py check`, tests : `python -m unittest Tools/contre-analyse/test_gate.py`).
- **Cinq questions**, par Claude : déclencheur réaliste (données comptées), effet réel à l'écran (code du client),
  voisins de même cause, chemin sensible, test fragile.
- **Gravité × fréquence** (courant, occasionnel, rare, théorique) → task, humain ou registre. Un mineur rare ou un
  majeur théorique ne fait pas de task. Verdict dans le champ `**Contre-analyse**:` ; un verdict qui retient écrit
  `questions/` et l'humain tranche (`; décision humaine du {date} : développer|registre|écarter`).
- **À la source** : le brief de BugHunter (`Tools/bughunter/investigation.md`) exige la même fréquence et l'effet
  d'écran lu dans le code du client, et sa revue refuse un rare classé majeur.
- **Mesure et retrait** : note de chaque contre-analyse au journal (`--step contre-analyse`). Quand BugHunter fera
  cette relecture lui-même (V4), la porte se retire si elle ne retient plus rien (règle d'or 6).
- Playbook : `agents/contre-analyse.md`.

### Échappatoire — mode `no-code`

```
/start {task-id} --no-code
```

Casse la chaîne après création des branches. La task reste en `wip-*`,
l'humain implémente lui-même, puis lance `/review {task-id}` lui-même
(qui reste autonome — plus de prompt d'approbation côté forge).

À utiliser quand :
- L'US est exploratoire / heavy-design / hors zone de confort de `/develop`
- Le humain veut piloter à la main pour des raisons spécifiques
- `/develop` ou `/sonar` ont mishandled un cas similaire récemment

### Correctif léger — `/correctif` (depuis le 2026-12-24)

Demande humaine du 2026-12-24, après task-605. `/correctif {task-id}` corrige un petit défaut localisé en une seule
étape, du code à la PR : sans Sonar, mutation, e2e ni revue par agent, et chaque PR le dit en tête.

- **Lancé par l'humain seul**, jamais par `/forge`, `/pilote` ou la chaîne. HAG (règle 10) ne change pas.
- **Exclus** : migration, suppression de données, porteurs de contrat, accès aux boîtes et imputation (règle 14),
  authentification, envoi, parcours e2e à créer ou modifier. Une condition qui tombe renvoie à `/develop`.
- **Deux lectures obligatoires avant le code**, tracées au `## Develop log` : les conventions du dépôt touché, et les
  écrans de tous les clients qui consomment la route modifiée. Ce sont les deux oublis de task-605.
- **Gardés** : règle 1b, tests vus rouges, suite complète de chaque dépôt touché.
- **Mesure et retrait** : `--step correctif`. Après 5 usages, deux défauts trouvés après l'ouverture de la PR suffisent
  à resserrer ou à retirer le mode.
- Playbook : `.claude/commands/correctif.md`.

### Étapes du cycle — ownership

| Étape | Agent / commande | Écrit du code ? | Notes |
|---|---|---|---|
| Rédaction US | `/po` (humain) | non | Pas de `.feature`, juste `todo-*.md` |
| Création branches | `/start` | non | Pre-flight : tous les repos sur `develop` (`client-angular` : sur `feature/nova-mss-weda-integration`) |
| **Implémentation + passe qualité** | **`/develop`** | **oui** | Test-first, cross-repo dans l'ordre dtos→interop→sdk→backend→frontend, publie NuGet pour DTOs/interop/SDK. Pour `client-angular` (depuis le 2026-12-10) : écrit sur la branche `feat/*` que `/start` a tirée de `feature/nova-mss-weda-integration`, build + test dans `Client/Angular/front`, commit et push sur le remote TFS, comme `client-mobile`. **Inclut la passe qualité `/simplify`** (ex-`/forge-simplify`, fusionnée le 2026-08-31) : par repo éligible, une fois, après le vert de la feature et **avant le push** — quality-only (reuse/simplif/efficacité/altitude, jamais de chasse aux bugs), re-validation build+test **seulement si des cleanups sont appliqués**, commit `refactor(module): simplify pass`, rollback au rouge (best-effort). **Jamais** `dtos-mss`/`interop-cda`/`sdk` (porteurs de contrat — `sdk` depuis le 2026-09-13, E016). |
| Cleanup Sonar | `/sonar` (api-mail) | oui | Best-effort 5 itérations, accepte les issues restantes. Skip clean si api-mail non touché. |
| Mesure par mutation (task-592) | `/mutation` (api-mail) | non (mesure ; copie jetable, api-mail jamais modifié) | Stryker.NET sur les fichiers de production modifiés, tests unitaires. **Jamais bloquant** : score et survivants des lignes modifiées dans le `## Mutation log`, recopié dans la PR. Faux zéro détecté → aucun score. Skip clean si api-mail non touché. |
| Cleanup Lint Angular | `/lint-angular` (client-angular) | oui | Best-effort 5 itérations (`lint:fix` + fix manuels), accepte les erreurs restantes. **Automation git complète** depuis le 2026-12-10 (remote TFS) : commit/push des fixes sur la branche `feat/*`. Skip clean si client-angular non touché. |
| Cleanup Lint Mobile | `/lint-mobile` (client-mobile) | oui | Best-effort 5 itérations (`ng lint --fix` + fix manuels), accepte les erreurs restantes. **Automation git complète** (remote GitHub) : commit/push des fixes. Skip clean si client-mobile non touché. |
| Vérification visuelle — **hors chaîne, à la demande** (depuis task-347) | `/verify-visual` (client-mobile) | non (captures uniquement, commit des PNG) | Playwright headless : session factice + API mockée (fixtures), capture 390×844 de chaque écran touché, pairée à la référence Stitch dans la PR. **Bloquant uniquement sur écran blanc/crash** ; écart design = best-effort (juge = humain au HAG). Skip clean si aucun écran touché. |
| Parcours e2e | `/e2e` | non | Socle et scénarios créés ou montés de version sur les deux clients. La porte contrôle le périmètre joué. Un rouge hors quarantaine, un écart de parité ou une panne bloque la PR. |
| Validation + PR | `/review` | non (lecture seule sur le code) | Plus de prompt humain — autonome. Recopie KPIs Sonar + table de vérification visuelle + `## E2E log` dans le body des PRs. **Refuse** d'ouvrir une PR si la task touche une voie et que le `## E2E log` est absent ou rouge. |
| Doc EPIC | `/tech-writer` | non (écrit dans `Docs/epics/` uniquement) | Idempotent |
| **Merge develop** | **humain** | — | **HAG, règle 10 — non négociable** |

### Sonar + Lint Angular + Lint Mobile — étapes standard du cycle

`/sonar` (api-mail), `/lint-angular` (client-angular) et `/lint-mobile`
(client-mobile) ne sont pas des « exceptions d'automation » — ce sont **des
étapes intégrées du cycle autonome**, insérées entre `/develop` et `/review`,
dans cet ordre. Elles tournent **après la passe qualité `/simplify`** — qui est
désormais une sous-étape de `/develop`, pas un maillon de la chaîne — pour
re-scanner et re-valider ce que cette passe a touché. Toutes sont best-effort :
acceptation des findings restants, hand-off à l'étape suivante quoi qu'il
arrive (sauf erreur de tooling). Toutes skip cleanly quand leur repo cible n'a
pas été touché par la task — la chaîne saute simplement à l'étape suivante.

**Bypass humain de `/sonar`** : `/start {task-id} --no-sonar` (ou le champ
`**Sonar**: bypass — décision humaine du …` écrit à la main dans le task file)
fait sauter l'analyse pour cette task, sur décision de **l'humain seul**. Le
`## Sonar log`, la PR api-mail et le rapport de fin de cycle le disent : la dette
introduite n'est pas mesurée. Build, tests, règle 1b, revue de code et `/mutation` ne changent pas.

`/lint-mobile` est le pendant de `/lint-angular` pour `client-mobile` (app
Ionic/Angular). Les deux sont en **automation git complète** depuis le 2026-12-10 : ils
commitent et poussent leurs fixes sur la branche `feat/*` de la task. Seuls diffèrent le remote
(GitHub pour `client-mobile`, TFS pour `client-angular`) et la base (`develop` pour l'un,
`feature/nova-mss-weda-integration` pour l'autre).

### `/e2e` — le filet fonctionnel, bloquant (task-347, EPIC E018)

Contrairement aux étapes de cleanup, `/e2e` est **bloquante**. Elle se place entre
`/lint-mobile` et `/review`, **après** tous les fixes qualité, pour que `/review` valide
exactement le code testé.

- **Périmètre par tâche** (task-528) : dès que `api-mail`, `client-mobile`, `client-angular` ou
  `dtos-mss` change, jouer les deux clients. Le socle couvre l’ouverture de session de test,
  la réception, la lecture et l’envoi. Chaque scénario `socle: true` porte le tag `@socle`.
  Ajouter les identifiants nouveaux ou montés de version par rapport à `origin/develop` du
  catalogue api-mail. Les suppressions sont exclues. Chaque client joue les scénarios requis.
- **Porte `gate`** : contrôler les deux rapports exécutés sur ce périmètre. Bloquer les écarts
  de parité (dont le tag socle), les pannes et tout rouge hors quarantaine,
  **y compris** un rouge déjà présent sur `develop`. Elle liste sans bloquer les flaky, les
  quarantaines et les divergences ouvertes.
- **Échappatoires** : la **quarantaine** d'un test (tag `@quarantaine` + task de correction) et
  la **divergence temporaire** d'un client sur un scénario (raison + task de résorption, déclarée
  au catalogue). Les deux sont des décisions de **l'humain seul**.
- **Outillage en panne** = bloquant : la non-régression n'est pas prouvée. Un code 2 est rejoué
  une fois, automatiquement, avant de bloquer.
- **Bypass humain** : `/start {task-id} --no-e2e` (ou le champ `**E2E**: bypass — décision
  humaine du …` écrit à la main dans le task file) fait sauter `/e2e` pour cette task, sur
  décision de **l'humain seul**. `/review` l'accepte, et chaque PR l'annonce en tête. La DoD
  (scénario écrit) et HAG ne changent pas.
- **Voie incrémentale** (depuis le 2026-10-24) : une voie verte dont les dépôts couverts n'ont pas
  changé (HEAD + diff + non suivis) est **réutilisée**, pas rejouée — `Tools/e2e/lane_cache.py`.
- **Montage commun** : les deux voies partagent le backend et gardent leurs identités, seeds et
  verdicts distincts. L’empreinte de chaque voie inclut le périmètre. Le `## E2E log` indique
  « socle + N scénarios créés » et les identifiants. `/review` exige le vert avant ouverture de PR.
- **Nuit seulement** : suites et parité complètes. La dernière nuit complète rouge est le seul
  motif e2e de refus de `/merge`. Les autres contrôles et l’exception corrective restent en vigueur.

**e2e de nuit** (task-527, décisions humaines du 2026-12-13) : chaque nuit, une VM libre rejoue les **deux suites
complètes** et la porte `gate` (parité complète, quarantaines exemptées) sur les **branches de référence** seulement :
`origin/develop` d'api-mail et de client-mobile, `origin/feature/nova-mss-weda-integration` de client-angular (jamais
`next` ni `master`).
- **Qui joue** : une automation Orca `e2e-nuit` par VM, à heures décalées (00:00, 00:20, 00:40… heure de Paris),
  posée par `bash Tools/devvm/e2e-nuit.sh forge-1 forge-2 forge-3 forge-4 forge-5 forge-6`. Son precheck (`Tools/e2e/nightly.py precheck`)
  saute une VM occupée (task du couloir en `wip-`/`review-`, port e2e pris, montage en cours) ou une nuit déjà prise :
  la première VM libre prend la nuit par un verrou poussé sur `origin` (premier push gagnant, comme `lane.sh claim`).
- **Où** : dans des clones dédiés (`~/e2e-nuit/ws`). Les clones de travail du couloir ne sont jamais touchés, et le
  plan de contrôle ne l'est que par `git fetch` (verrou et compte rendu sont des commits faits hors de l'arbre).
- **Les deux voies l'une après l'autre**, chacune sur son montage (décision humaine du 2026-12-13), et non en même
  temps comme `/e2e` : en montage commun, le proxy du serveur de dev weda2 coupait des appels d'API de la voie Angular
  (`socket hang up`), jamais les mêmes d'une VM à l'autre sur le même code. La nuit a le temps (≈ 1 h).
- **Conteneurs persistants d'Aspire du couloir** : la nuit les **retire** (volumes nommés gardés) le temps de jouer,
  puisque ceux du clone de nuit prennent les mêmes ports ; le prochain montage du couloir les recrée. Les arrêter ne
  suffit pas : DCP supprime leur réseau resté vide, et ils ne redémarrent plus.
- **Le bot constate** : aucun code modifié, ni quarantaine ni divergence, ni task, ni PR, ni merge.
- **Verdict** : `metrics/e2e-nuit/{AAAA-MM-JJ}.md` sur `develop` (verdict, SHA joués, durées, identifiants rouges /
  flaky / quarantaine, et pour un rouge les merges depuis la dernière nuit verte), plus un message Telegram ✅, 🛑 ou
  🔧. Aucune donnée de santé. Une panne de montage ou un code 2 rejoué sans succès donne « outillage », pas « rouge ».
  Coût mesuré sous `--task e2e-nuit-{date} --step e2e-nuit`.
- **Option A, conséquence assumée** : la nuit ne joue pas les branches de task. Une régression qui passe le socle de la
  boucle agentique peut arriver sur `develop` ; elle est vue la nuit suivante, au plus une journée après le merge.
- **Épreuves, une fois le verdict publié** (task-645) : les générateurs de `/epreuve` gardés dans api-mail, 30 min au plus. Un écart non
  déclaré va dans la section « Épreuves » du compte rendu, et Telegram n'en porte que les compteurs. **Jamais de nuit rouge ni
  de `/merge` refusé** à cause d'elles ; leur panne se dit « épreuves : outillage ».
- **Une nuit rouge bloque `/merge`** : tant que la dernière nuit complète (verte ou rouge) est rouge, `/merge` refuse
  toute PR (`nightly.py merge-check`), sauf celle dont le task file porte `**Corrige la nuit**: {AAAA-MM-JJ}` (écrit
  par `/po` ou par l'humain). Une nuit outillage, en cours ou absente est signalée sans refus, et ne lève pas un
  blocage : seule une nuit verte le lève. Les cycles des tasks ne sont jamais bloqués.
- Essai : `nightly.py run --ref {dépôt}={branche}` joue une branche jetable (preuve d'un rouge) et publie sous
  `metrics/e2e-nuit/essai/`, sans verrou ni effet sur `/merge` ; un essai rouge nomme les commits de la branche
  jouée absents de la référence. `merge-check --reports {fichiers}` éprouve la règle de `/merge` sur des comptes
  rendus d'essai. Tests : `python -m unittest Tools/e2e/test_nightly.py`.

Playbook : `agents/e2e.md`.

**Fusion `/forge-simplify` → `/develop` (2026-08-31).** La passe qualité était
un maillon séparé de la chaîne : elle refaisait intégralement la cérémonie que
`/develop` venait de finir — pré-flight, détection du diff, **build + tests
complets par repo**, commit, push — pour appliquer des cleanups cosmétiques.
Elle est désormais la **sous-étape « passe qualité » de `/develop`** (§Q de
`agents/develop.md`), exécutée par repo juste après le vert de la feature et
avant le push : **un seul cycle build+test par repo au lieu de deux, un seul
tour d'agent au lieu de deux**. Les invariants sont conservés : quality-only
(jamais de chasse aux bugs — c'est `/code-review`), les tests existants comme
filet anti-régression, rollback du repo si la re-validation passe au rouge,
**jamais** `dtos-mss`/`interop-cda`/`sdk` (porteurs de contrat → éviter un republish
NuGet cosmétique ; `sdk` depuis le 2026-09-13 : il porte les contrats de plateforme
`IDirectoryClient`/`IAuditSink` de l'EPIC E016, implémentés dans `api-mail`). La commande
`/forge-simplify` et `agents/forge-simplify.md` sont supprimés ; le built-in
`/simplify` standalone reste dispo pour l'usage ad-hoc humain (simplifier le
diff courant, sans cérémonie forge).

`/sonar-s3776` (cognitive complexity, 1 méthode = 1 PR) **reste manuel** —
hors chaîne autonome, sinon on se retrouve avec N PRs par task.

### Conventions apprises — boucle d'auto-amélioration

Les fichiers de conventions vivent à la racine du workspace et ferment la
boucle « le nettoyage d'aujourd'hui devient la prévention de demain » (règle d'or) :

| Fichier | Alimenté par | Lu par |
|---|---|---|
| `conventions/angular.md` | `/lint-angular`, `/lint-mobile` (règles ESLint corrigées **manuellement**) | `/develop` avant tout code Angular/Ionic |
| `conventions/csharp.md` | `/sonar` (règles corrigées manuellement, new-code en priorité) | `/develop` avant tout code C# |
| `conventions/e2e.md` | `/review` (« verts qui mentent » trouvés en revue), `/e2e` (registre des flaky, quarantaines), toute task corrigeant un bug passé au travers du filet (« trous du filet ») | `/develop` avant tout test e2e, `/review` |
| `conventions/aide.md` | toute task ou revue qui trouve un défaut dans une fiche d'aide | `/develop` avant de créer ou de modifier une fiche `Api/Mail/docs/aide/` (task-630) |

Protocole : première correction manuelle d'une règle → entrée créée ;
récidive → compteur incrémenté. `/develop` applique les « Consignes »
d'emblée — une récidive lint/Sonar sur du code frais signale que le fichier
n'a pas été lu. Les fixes de l'auto-fixer ESLint ne comptent pas (gratuits).
Format d'entrée et protocole détaillés en tête de chaque fichier.

### Design des écrans Angular et Ionic — skill `frontend-design` (depuis le 2026-12-18)

Demande humaine du 2026-12-18 : le skill `frontend-design` (plugin officiel 1.1.1, Apache 2.0) est rapatrié dans
`.claude/skills/frontend-design/`, donc versionné et présent sur chaque couloir. Il ne s'installe plus comme plugin.
`/develop` le charge avant tout gabarit, style ou libellé d'interface créé ou modifié dans `client-angular` (Step 5b)
ou `client-mobile` (Step 5c).

- **La charte gagne** : `@weda/design-system` côté `client-angular`, la référence Stitch côté `client-mobile`. La
  section « Application dans la forge », en tête du skill, prime sur le texte d'origine : ni nouvelle palette, ni
  nouvelle police, ni question de goût à l'humain.
- **Ce qu'il apporte** : une structure qui porte l'information, des animations sobres, un plancher d'accessibilité
  (focus visible, `prefers-reduced-motion`) et une rédaction d'interface cohérente (une action garde son nom, une
  erreur dit comment corriger). Un écran créé ou remanié a un plan court dans le `## Develop log`.
- **Trace** : ligne `frontend-design : appliqué (…)` ou `sans objet` au `## Develop log`. Sans elle, le skill n'a pas
  été lu.
- **Mesure (règle d'or 5)** : les constats visuels et de libellés en recette (`## Retours de recette`) et au HAG, avant
  et après. Sans effet, le skill se retire (règle d'or 6).

Task lifecycle : `todo → wip → review → done → archived`
- `tasks/todo-*.md` : PO a rédigé la US, en attente de `/start`
- `tasks/wip-*.md`  : branche créée, `/develop` en cours **OU** mode `no-code` (l'humain code lui-même)
- `tasks/review-*.md` : implémentation finie (par `/develop` ou par l'humain en `no-code`), en attente de `/review`
- `tasks/done-*.md` : validée, PR ouverte, en attente du merge humain (HAG, règle 10)
- `tasks/archived/archived-*.md` : **état terminal**, post-merge. Le fichier est déplacé dans le sous-répertoire `tasks/archived/` par `/merge` une fois la PR mergée par l'humain. Les globs `/forge` et `/status` ne recursent pas — ce sous-dir reste invisible des cycles actifs. Seul `/tech-writer` le scanne pour le changelog historique.

**Nom d'un task file : `{état}-{task-id}_{titre}.md`** (depuis le 2026-10-25, demande humaine).
Exemple : `todo-task-400_delegation_tracer_ce_qui_agit.md`.
- Le **titre** est un repère pour le développeur : quelques mots choisis par `/po`, normalisés
  en ASCII minuscule séparé par `_`, **100 caractères au plus**. Il est fixé à la création et ne
  change plus : les renommages du cycle de vie ne touchent que le préfixe d'état.
- L'**identifiant** (`task-400`) reste la seule clé : `questions/{task-id}.md`, le journal de
  mesure, les champs `**Dependencies**:` et les arguments des commandes (`/start task-400`) ne
  portent jamais le titre. Le `_` qui suit l'identifiant empêche `task-40` d'attraper `task-400`.
- Les task files **sans titre** (antérieurs au 2026-10-25, `done-task-397.md`) restent valides et ne sont pas
  renommés.
- **On ne compose jamais un chemin de task file à la main.** Dans les playbooks, la notation
  `tasks/wip-{task-id}[_{titre}].md` désigne le fichier, quelle que soit sa forme ; on le trouve
  et on le déplace par **`Tools/tasks/task-file.sh`** :
  `path {task-id} [état]` (introuvable → 1, deux fichiers → 2), `move {task-id} {état}` (`git mv`,
  titre conservé), `name {task-id} "{titre}"` (nom canonique pour `/po`), `branch-slug {task-id}`
  (slug de branche tiré du titre). Tests : `bash Tools/tasks/test_task_file.sh`.

### Epic linkage (optional)

Each `todo-*.md` MAY declare `**Epic**: E{NNN}` to associate the US with a
broader EPIC. The first task that introduces a new EPIC also declares
`**EpicTitle**:` so the technical writer can derive the slug. The EPIC
documentation lives in `Docs/epics/E{NNN}-{slug}.md` — **one file per EPIC**,
rebuilt idempotently by `/tech-writer` at the tail of every `/review` cycle.
Tasks without `**Epic**:` are simply ignored by the tech-writer.

### 1 US = 1 task file = 1 branch name across every impacted repo

**A user story is a single, end-to-end slice of product value.** The PO produces
**one** `todo-*.md` task file per US, listing **every** repo the US touches in
a `**Repos**:` field (plural). A full-stack feature touches at minimum :

- `api-mail` (backend)
- `client-blazor` (new frontend)
- `client-angular` (legacy frontend)

and, when the mobile messaging client is impacted, `client-mobile`
(Ionic/Angular mobile frontend), plus possibly `dtos-mss` or others.

`/start` reste dans la session courante. Seul `/pilote` lance les tâches sur les VM.
`Tools/tasks/task-file.sh branch {task-id} [type]` compose le nom (feat par défaut, fix ou chore).
Le slug garde 40 caractères au plus. Les branches paresseuses reprennent le nom exact de la task.
Pour une branche existante, lire `## Branches` et conserver le nom sans renommage.
Accepter `{type}/{task-id}-*` et `{type}/hpf-{task-id}-*` avec le tiret après le numéro.
En cas de plusieurs correspondances sans nom consigné, arrêter avant toute opération.

**`/start` creates the SAME branch name `{type}/hpf-{task-id}-{slug}` on each listed
repo** — one logical branch, multiple physical checkouts. The human implements
the US end-to-end on these branches (backend + blazor + angular in
lockstep). `/review` validates every repo and opens one PR per pushable repo,
linking them together in the task file.

**No more split `todo-back-*` / `todo-front-blazor-*` / `todo-front-angular-*`
files.** One US = one task = one branch name.

**Exception** : a US that is genuinely scoped to a single layer (e.g. pure
backend migration, pure Angular-only polish) may list fewer repos, but this
must be justified in the task body. The default is "all 3 frontends and
backend".

**Pre-flight for `/start`** : the forge refuses to create a new working branch
unless **every forge-automated repo is on `develop`**. The check covers
`api-mail`, `api-mcp`, `client-blazor`, `client-mobile`, `dtos-mss`, `sdk`, `host`,
`interop-cda`, and `client-angular`, which must be on its own integration branch
`feature/nova-mss-weda-integration` (its `develop`, since 2026-12-10 — `Tools/azdo/pr.sh preflight`,
checked **whether or not the task touches `client-angular`**, non-negotiable) ; it **explicitly skips** `devops`, `psc-proxy-server`,
`psc-proxy-client`, `psc-proxy-dto` (entièrement hors automation). The check runs through
**`Tools/repos/preflight.sh`** (tests : `bash Tools/repos/test_preflight.sh`), then `pr.sh preflight` for
`client-angular`.

> ⚠️ **Règle inversée le 2026-12-15, décision humaine (task-533).** Elle disait : « The forge never switches
> branches on the human's behalf ». Constat de `/pilote 530 532 470` : les trois `/start` ont été refusés au
> pré-flight, parce que chaque VM était restée sur la branche de sa task précédente, déjà en `done-*`, avec un
> arbre propre. `/review` finit sur la branche de la task, et seul `/merge`, joué sur le poste, ramène les clones :
> chaque fin de cycle laissait la VM inutilisable jusqu'à un geste à la main.

A repo left on the branch of a **finished** task is now brought back by the forge to its integration branch
(`develop`, `feature/nova-mss-weda-integration` for `client-angular`, never `next` or `master`), then
fast-forwarded. All of these must hold :
- a clean tree : no tracked change, no staged file, no untracked file (ignored files, `.serena/` included, do
  not count) ;
- a branch named `{feat|fix|chore}/task-NNN-…` or `{feat|fix|chore}/hpf-task-NNN-…` ;
- a task in `done-` or `archived-`, in the local control plane **and** on `origin/develop` (a live state on
  either side wins) ;
- no unpushed commit, except for an archived task, whose PR `/merge` squashed and whose remote branch it deleted.

The left branch is kept (deleting it stays `/merge`'s job). Nothing is forced : no `checkout -f`, `reset`, `stash`
or `clean`. Each switch is a `basculé : …` line, written in the `/start` output, in the `/forge` report and in
the note heading `## Branches` of the reserved task file.

Anything else is refused, as before, and the reason is given per repo : a task in `todo-`, `wip-` or `review-`, a
branch without a task file, a manual or staging branch, a dirty tree, an unpushed commit. The human finishes,
stashes, or checks out the integration branch in the listed repos, then retries `/start`. Outside the conditions
above, the forge never switches branches on the human's behalf.

**Dernière version avant de travailler** (demande humaine du 2026-12-10) : une fois le pré-flight
passé, `/start` (step 0b) et le pré-flight de `/forge` jouent `Tools/repos/pull.sh`. Sur le plan de
contrôle et sur chaque dépôt automatisé : `git fetch origin {branche}` puis `git merge --ff-only`
sur sa branche d'intégration (`feature/nova-mss-weda-integration` pour `client-angular`, jamais
`next` ni `master`). Avance rapide seulement : ni bascule de branche, ni commit de fusion, ni travail
local écrasé. Un dépôt qui ne peut pas avancer (autre branche, `develop` local divergé, modification
locale en conflit, réseau) est listé et **ne bloque pas** : les branches de la task partent
d'`origin` de toute façon. Tests : `bash Tools/repos/test_pull.sh`.

**Exception humaine — pré-flight limité aux repos de la task** (depuis le 2026-11-13, task-478) :
le champ `**Pré-flight**: limité aux Repos — décision humaine du {date}`, écrit dans le task file
sur décision de **l'humain seul**, restreint le contrôle aux repos de son `**Repos**:`. Le contrôle de
`Client/Angular` (`pr.sh preflight`) n'en profite jamais : il est inconditionnel (décision humaine du
2026-12-10). Il sert à
démarrer une task isolée dans un repo qu'aucune task en cours ne touche (premier cas : `api-mcp`
pendant que task-466 occupait `api-mail`). Les autres repos ne sont ni contrôlés ni touchés.

---

## Workspace layout — POLYREPO

`D:\TechWatch\HealthPlatform\` is the **forge control plane** — CLAUDE.md,
agents/, tasks/, questions/, Docs/, .claude/ — and it contains the code
repositories as sibling directories. Every code-touching action MUST happen
inside one of those repos, never at the workspace root.

> ⚠️ **Corrigé le 2026-08-02 (task-219).** Ce paragraphe affirmait que la racine
> n'est **pas** un dépôt git, et la règle 5 qu'elle **n'a pas de remote**. Les
> deux étaient faux : la racine est le dépôt **`HealthPlatform.Forge`**, sur
> `develop`, avec un remote GitHub. Le plan de contrôle est donc **versionné et
> poussé** — les task files, la doc d'EPIC et les skills se commitent comme le
> reste. Découvert en constatant que `git -C Host/Modules status` remontait des
> fichiers de la racine.

> ⚠️ **Le dépôt `interop-cda` est `interop/interop.cda.parser`, pas `interop/`** (corrigé le
> 2026-10-11, task-366). Le tableau donnait `interop` : `/start` y a créé et poussé la branche
> de la task… sur le plan de contrôle, puisque `interop/` n'a pas de `.git`. Défaite le jour même.
> Garde : `/start` vérifie que `git rev-parse --show-prefix` est vide (racine d'un dépôt) avant toute
> création de branche.
>
> ⚠️ **Re-corrigé le 2026-10-23 (task-373)** : le clone a été réorganisé, `interop/` porte désormais
> lui-même le `.git` (remote `interop.cda.parser`) et `interop/interop.cda.parser` n'existe plus.
> Le chemin du dépôt est donc `interop`. La garde `--show-prefix` reste la seule source de vérité.
>
> ⚠️ **Re-corrigé le 2026-12-10** : constaté sur le poste et sur les VM, `interop/` n'a pas de `.git`
> (`--show-prefix` y rend `interop/`) ; le dépôt est de nouveau `interop/interop.cda.parser`, chemin
> repris dans le tableau ci-dessous et dans `Tools/repos/pull.sh`.

> ⚠️ **`Host/Modules` n'est pas un dépôt** — il ne contient aucun `.git` et
> `git ls-files Host/` renvoie 0 fichier. Toute commande git qui le cible
> remonte donc jusqu'au dépôt de la forge et répond pour lui. **Conséquence
> pratique : le pré-flight de `/start` ne mesure rien sur `host`** ; il lit la
> branche du plan de contrôle. Ne pas s'y fier, et ne pas accuser `host` quand
> le pré-flight le signale.

### Repos

| Repo key | Path | Stack | Build cmd | Test cmd |
|---|---|---|---|---|
| `api-mail` | `Api/Mail` | .NET 10, xUnit | `dotnet build HealthPlatform.Api.Mail.sln` | `dotnet test HealthPlatform.Api.Mail.sln` |
| `api-mcp` | `Api/Mcp` | .NET 10, serveur MCP + serveur d'autorisation OAuth, xUnit | `dotnet build HealthPlatform.Api.Mcp.sln` | `dotnet test HealthPlatform.Api.Mcp.sln` |
| `client-blazor` | `Client/Blazor` | Blazor WASM, .NET 10, xUnit | `dotnet build HealthPlatform.Client.sln` | `dotnet test HealthPlatform.Client.sln` |
| `client-angular` | `Client/Angular` (workspace Nx : `front/`) — branche d'intégration **`feature/nova-mss-weda-integration`** | Angular, Nx, Node | `cd front && npm ci && npm run build` | `cd front && npm test` |
| `client-mobile` | `Client/Mobile` | Ionic 8 + Angular 20 + Capacitor, Node | `npm ci && npm run build` | `npm test -- --watch=false --browsers=ChromeHeadless` |
| `dtos-mss` | `Dtos` | .NET 10 class lib (NuGet) | `dotnet build HealthPlatform.Dtos.Mss.csproj` | n/a |
| `sdk` | `Sdk` | .NET 10 host SDK | `dotnet build HealthPlatform.Host.Sdk.csproj` | n/a |
| `host` | `Host/Modules` | .NET 10 modules | `dotnet build` | n/a — ⚠️ **pas de `.git`**, cf. l'avertissement ci-dessus |
| `interop-cda` | `interop/interop.cda.parser` | .NET 10 | `dotnet build interop.cda.parser.sln` | `dotnet test` |
| `psc-proxy-server` | `psc/proxy/psc.proxy.server` | .NET 10 DDD | `dotnet build psc.proxy.server.sln` | `dotnet test` |
| `psc-proxy-client` | `psc/proxy/psc.proxy.client` | .NET 10 client | `dotnet build psc.proxy.client.sln` | n/a |
| `psc-proxy-dto` | `psc/proxy/psc.proxy.dto` | .NET 10 DTOs | `dotnet build psc.proxy.dto.sln` | n/a |
| `devops` | `DevOps` | CI/CD configs | n/a | n/a |

### Backend pushable : `api-mcp` (depuis le 2026-11-13, task-478)

`api-mcp` (`Api/Mcp`, remote GitHub `HealthPlatform.Api.Mcp`, branche d'intégration `develop`) est
le **serveur MCP de la messagerie** : un médecin y accède depuis un client IA. Il est
entièrement automatisé, comme `api-mail` : branche, commit, push, PR, passe qualité `/simplify`.

- **Il ne lit les données que par api-mail**, en HTTP, avec le jeton Keycloak et la session du
  proxy du médecin, gardés côté serveur. Il n'a jamais d'accès direct aux bases d'api-mail.
- **Il est le serveur d'autorisation OAuth de ses clients MCP.** Le médecin s'authentifie par
  CIBA e-CPS à travers psc-auth-proxy (`/auth/connect` puis `/auth/keycloak-exchange`, comme
  `client-mobile`). Le jeton remis au client IA n'est valable que pour `api-mcp`. Le jeton
  Keycloak ne sort jamais du serveur.
- **La forge suit le contrat que lisent ses consommateurs** (api-mcp depuis le 2026-11-13 ;
  client-mobile et client-angular depuis le 2026-11-20, task-484 ; demandes humaines). api-mcp lit
  api-mail par ses contrats locaux C#, et les deux clients recopient les contrats à la main dans leurs
  modèles TypeScript. Aucun ne dépend d'un paquet NuGet : un changement d'api-mail ou de dtos-mss ne les
  casse pas à la compilation, mais peut leur retirer un champ, une route ou un code d'erreur sans que
  rien ne rougisse. `/e2e` ne le voit pas quand aucun parcours n'affirme le champ : l'écran affiche un vide.
  - **Outil** : `python Tools/contracts/contract_impact.py check` (`mcp_impact.py` : alias, même ligne de
    commande). Il déduit la surface lue **du code de chaque consommateur** et la compare à ce que la
    branche change dans api-mail et dtos-mss, par rapport à `origin/develop`. Verdict **par
    consommateur** : `api-mcp`, `client-mobile`, `client-angular`.
    - Surface d'api-mcp : `ApiMailContracts.cs` et `ApiMailRoutes.cs` (table `RECORD_TO_DTO`).
    - Surface d'un client : les interfaces et types de ses dossiers de modèles qui portent le nom d'une
      classe de dtos-mss, ou qui sont déclarés dans `CLIENT_ALIASES`. Un modèle en `*Dto` sans classe est
      une erreur d'outil, sauf s'il est déclaré dans `CLIENT_OUTSIDE_DTOS`. S'y ajoutent les énumérations
      homonymes, les routes `api/v1/…` de ses services et les codes d'erreur qu'il cite. Les autres
      modèles sont des modèles de vue locaux, hors surface.
    - Impacts remontés : un champ lu qui disparaît ou change de type, une route appelée qui disparaît,
      une énumération décodée par rang qui change, un code d'erreur, un en-tête ou un cookie retiré, la
      forme du JSON modifiée. Ajouter un champ n'est jamais un impact.
    - Sorties : 0 aucun impact, 1 impact (raisons listées par consommateur), 2 erreur d'outil (surface
      introuvable sur `origin/develop` : un analyseur ou une déclaration est périmé, jamais un feu vert
      silencieux). `surface --consumer {nom}` affiche la surface d'un consommateur, modèles de vue à part.
    - Tests : `python -m unittest Tools/contracts/test_mcp_impact.py Tools/contracts/test_contract_impact.py`.
  - **`/po`** liste le consommateur touché dans les `**Repos**` d'une US qui touche sa surface.
  - **`/develop`** joue `check` après le code d'api-mail et de dtos-mss (Step 4c). Un consommateur en
    IMPACT entre dans la task :
    - `api-mcp`, `client-mobile` et `client-angular` reçoivent une branche **paresseuse**, comme
      dtos-mss : seuls ces quatre dépôts reçoivent une branche sans être listés au `/start`. Celle de
      `client-angular` part d'`origin/feature/nova-mss-weda-integration`. Le champ `**Repos**` est
      complété, le consommateur est adapté (tests vus rouges ; scénario e2e pour un client si un
      parcours lit le champ), sa suite rejouée, puis commit et push.
      (Avant le 2026-12-10, `client-angular` était adapté sans git : l'humain commitait sur TFS la liste
      de fichiers du `## Develop log`.)
  - **`/review`** joue `check` (étape 4c, en `--code` comme en validation finale). Un impact non adapté est
    un **CHANGES REQUESTED corrigeable**. L'adaptation se lit sur la branche `feat/*` du consommateur,
    client-angular compris. Les PR api-mcp, client-mobile et client-angular se mergent **avec** la PR
    api-mail (US complète, règle 11), et après elle (ordre de `/merge`).
  - **Limite assumée** : psc-auth-proxy et Keycloak sont hors forge. Un changement de leurs contrats
    (`/auth/connect`, `/auth/keycloak-exchange`, `/auth/refresh`, codes `PROXY-*`) reste à reporter à la
    main dans api-mcp.
- **Chaîne** : `/sonar` ne couvre qu'`api-mail` et `/e2e` n'a pas de voie `api-mcp`. Ces deux
  étapes skippent donc proprement. Le filet de la règle 1b passe par les tests d'intégration
  d'`api-mcp` : vraie pile HTTP MCP, avec api-mail et les proxies simulés comme fournisseurs
  externes.

### Pushable repo à PR Azure DevOps : `client-angular` (depuis le 2026-12-10)

> ⚠️ **Règle inversée le 2026-12-10, décision humaine.** `client-angular` était en **mode
> code-only** : la forge écrivait le code sur la branche extraite par l'humain, sans jamais toucher
> à git, et l'humain commitait, poussait sur TFS et ouvrait la PR. Avec trois couloirs de forge en
> parallèle (VM `forge-1` à `forge-3`), ce mode laissait du travail non commité sur chaque machine et
> 70 fichiers en attente sur le poste. L'humain a décidé que `client-angular` suit désormais le
> modèle des autres dépôts : des sous-branches et des PR.

`client-angular` (`Client/Angular`, remote TFS `dev.azure.com/wedafr/WD/_git/weda2-frontend`) est
désormais **automatisé comme `client-mobile`**. Une seule différence de fond : sa branche
d'intégration n'est pas `develop`, c'est **`feature/nova-mss-weda-integration`**, qui tient pour ce
dépôt le rôle de `develop`. Ce nom se change à **un seul endroit** : le tableau Repos ci-dessus et la
constante `AZDO_TARGET` de `Tools/azdo/pr.sh`, qui n'est **pas** surchargeable par l'environnement.

> ⛔ **Non négociable (décision humaine du 2026-12-10)** — trois règles, chacune verrouillée par un
> outil :
>
> 1. **La forge ne touche jamais `next` ni `master`** sur `client-angular` : ni push, ni merge
>    depuis eux, ni rebase, ni checkout, ni reset, ni suppression, ni comme base de lint
>    `affected`. La seule branche racine est `feature/nova-mss-weda-integration`, et toute
>    synchronisation se fait par `git merge origin/feature/nova-mss-weda-integration`, rien
>    d'autre. **Verrou** : le hook `verify-before-push.sh` bloque toute commande git qui vise
>    `next` ou `master` dans `Client/Angular`.
> 2. **Refus de démarrer** : `/start` et `/forge` (pré-flight de l'orchestrateur) refusent de
>    démarrer si `Client/Angular` n'est pas sur `feature/nova-mss-weda-integration`, **que la task
>    touche `client-angular` ou non**. Ce contrôle échappe à l'exception « pré-flight limité aux
>    Repos ». **Verrou** : `Tools/azdo/pr.sh preflight` (0 sur la branche d'intégration, 6 sinon,
>    branche trouvée sur stderr). Même arrêt que le pré-flight `develop` : le fautif est listé. Seule
>    exception, `Tools/repos/preflight.sh` ramène le dépôt sur `feature/nova-mss-weda-integration` quand
>    il est resté sur la branche d'une task finie, arbre propre (task-533, décision humaine du
>    2026-12-15). La forge ne bascule aucune autre branche.
> 3. **Toute PR `client-angular` cible uniquement `feature/nova-mss-weda-integration`.**
>    **Verrou** : `pr.sh` refuse un `--target` différent (code 5), et `complete` refuse une PR dont la
>    cible n'est pas la branche d'intégration. Les playbooks omettent `--target` (la cible par défaut
>    est la branche d'intégration) et n'en écrivent jamais d'autre.

Concrètement :
- **`/start`** : le pré-flight **contrôle** que `client-angular` est sur
  `feature/nova-mss-weda-integration` (`Tools/azdo/pr.sh preflight`, règle 2 ci-dessus). La task crée `{type}/hpf-{task-id}-{slug}` depuis
  `origin/feature/nova-mss-weda-integration` et la pousse. L'authentification passe par le PAT
  `AZDO_PAT`, déjà configuré. La garde `--show-prefix` s'applique : le dépôt est `Client/Angular`, le
  workspace Nx est `Client/Angular/front`.
- **`/develop`** : écrit sur la branche `feat/*`, build + test dans `Client/Angular/front`, puis
  commit et push, comme pour `client-mobile`. La passe qualité `/simplify` y est éligible, avec git.
- **`/lint-angular`** : automatisation git complète, comme `/lint-mobile`. La base du lint `affected`
  est `origin/feature/nova-mss-weda-integration`.
- **`/review`** : build + test, synchronisation par `git merge origin/feature/nova-mss-weda-integration`
  (règle 4), puis ouverture de la PR par
  `Tools/azdo/pr.sh create --source "$branch" --title "{titre}" --body-file {fichier}
  --label awaiting-human-merge` (cible verrouillée sur la branche d'intégration). L'appel est idempotent :
  relancé, il met à jour la PR active. Le corps est celui des autres dépôts, tronqué par `pr.sh` à la
  limite de 4 000 caractères d'Azure DevOps, avec un renvoi au task file. Le label
  `awaiting-us-completion` (règle 11) s'applique de la même façon.
- **`/merge`** (humain seul, HAG) : `Tools/azdo/pr.sh complete {id}` fait un squash et supprime la
  branche source. Il refuse une PR sans le label `awaiting-human-merge`, ou qui porte
  `awaiting-us-completion`. La branche d'intégration est ensuite synchronisée en local.
- **Hors staging** : voir « Branche staging par run `/forge` ».
- **Couloirs** : aucune sérialisation propre à Angular. Les PR règlent les conflits, comme pour les
  autres dépôts.
- Une task doit lister `client-angular` dans `**Repos**:` pour que la forge écrive du code Angular. Le
  filet des frontends appairés est désactivé (voir plus bas) : Angular n'est jamais ajouté d'office,
  sauf par une adaptation de contrat (`contract_impact.py`, branche paresseuse).

### Full-automation frontend : `client-mobile`

`client-mobile` (`Client/Mobile`) is the **mobile messaging client** — an
Ionic 8 + Angular 20 + Capacitor app (plain Angular CLI, **not** Nx). Unlike
`client-angular` (TFS remote, PR via `Tools/azdo/pr.sh`), its remote is **GitHub** (`gh pr` usable) and its
integration branch is **`develop`**, so it is a **fully-automated, pushable
repo** : the forge writes code **and owns git** (branch, commit, push, PR,
merge) exactly like `api-mail` / `client-blazor`.

Concretely :
- **`/start`** : creates the branch `{type}/hpf-{task-id}-{slug}` from `origin/develop`
  and pushes it (pushable repo). Pre-flight **checks** that `client-mobile` is
  on `develop`.
- **`/develop`** : writes code on the feature branch, runs `npm ci && npm run
  build` and `npm test -- --watch=false --browsers=ChromeHeadless`, commits and
  pushes. Before coding each mobile screen it invokes **`/stitch-design`**
  (Step 5c sub-step) to get the design reference (see below).
- **`/stitch-design`** : the **design sub-step** of `/develop` for mobile
  screens. Stitch is the **single source of truth for the `client-mobile` UI
  design** (Stitch project `client-mobile`, id `10088502293310567548`,
  MOBILE). Convention : **Stitch screen title = component/page kebab-case name**
  — le nom de fichier/sélecteur (`inbox`, `mail-list`, `mail-folder-list`, …),
  pas le nom de classe PascalCase. For each target screen it **reuses**
  the matching Stitch screen if present, else **creates** it
  (`generate_screen_from_text`), and logs the screenshot + HTML/CSS reference in
  the task file. Stitch output is a **reference, not applied code** : `/develop`
  translates the visual/structural intent into Ionic, never pastes the HTML.
  Best-effort & non-blocking (a Stitch/MCP outage doesn't kill the task). The
  Stitch MCP has **no rename** op, so renaming existing screens to match
  component names is the **human's job in the Stitch UI**. Deux pièges connus
  du connecteur MCP : un **timeout de `generate_screen_from_text` = succès
  probable côté Stitch** (jamais de re-génération — source de doublons ;
  détection du nouvel écran par **diff des `screenInstances` de
  `get_project`**), et **`list_screens` est périmé** pendant des heures sur
  les créations récentes (`get_project` fait foi). See
  `agents/stitch-design.md`.
- **Passe qualité `/simplify`** (sous-étape de `/develop`) : eligible
  (frontend code repo, pushable) — quality pass, re-validate, commit/push.
  Not a contract carrier.
- **`/lint-mobile`** : its dedicated ESLint cleanup step (`ng lint --fix` +
  manual fixes, best-effort 5 iterations), inserted after `/lint-angular`.
  Commits/pushes its fixes (git automation, like `/lint-angular` since 2026-12-10).
- **`/review`** : build + test on the feature branch, opens the PR via `gh`,
  label `awaiting-human-merge`.
- **`/merge`** : squash-merges the PR, syncs `develop`, deletes the remote
  branch (human-triggered, HAG).

Like `client-angular`, `client-mobile` consumes the backend contracts via its
own **TypeScript types** (regenerated manually) — it is **not** a NuGet
consumer, so a `dtos-mss` contract change never auto-bumps it. A task MUST list
`client-mobile` explicitly in `**Repos**:` to opt into mobile code generation
(the paired-frontend safety net is disabled — see below).

### Excluded repos (entirely manual)

The following repos are **entirely excluded from forge automation**. The
forge writes no code, runs no build/test, and never touches git for them. If
a task file lists any of them in `**Repos**:`, the forge acknowledges and
adds the note : "managed manually by the human".

**`devops`** — CI/CD configs, human manages independently.

**`psc-proxy-dto`** — human manages independently.

**`psc-proxy-server`** — convention de branche `master` (pas de `develop`), human manages independently.

**`psc-proxy-client`** — convention de branche `master` (pas de `develop`), human manages independently.

For all four :
- `/start` does **NOT** create any branch
- `/develop` does **NOT** write code
- `/review` does **NOT** build, test, or open PRs
- Pre-flight does **NOT** check their current branch

### Paired frontends safety net

The paired frontends safety net is **disabled**. `/start` does NOT auto-add
`client-angular` (or `client-mobile`) when a task lists `client-blazor` (or
vice-versa). The PO must explicitly list `client-angular` and/or
`client-mobile` in `**Repos**:` whenever the forge should generate Angular
or mobile code. Without an explicit listing, the human keeps that frontend's
implementation as a manual task.

### Repo à branche PARESSEUSE : `dtos-mss`

`dtos-mss` is the shared DTO package consumed by `api-mail` and `client-blazor`.

**`/start` ne crée AUCUNE branche sur `dtos-mss`.** C'est `/develop` qui la crée
— depuis `origin/develop`, au nom `{type}/hpf-{task-id}-{slug}` — **au moment où il
touche réellement un contrat** (§ Step 2). Une task qui ne change aucun DTO ne
produit donc aucune branche sur ce repo.

> ⚠️ **Règle inversée le 2026-09-16, sur constat humain.** Elle disait :
> « `/start` MUST always create a branch on `dtos-mss` […] the branch will
> simply have no commits and no PR will be opened for it ».
>
> Le proactif coûtait plus qu'il ne rapportait, et la preuve était **déjà dans
> le plan de contrôle** : `agents/merge.md` porte une étape entière — « 5 bis.
> Les branches auto-incluses restées VIDES » — qui n'existe que pour nettoyer
> ce que cette règle produisait. Une règle dont l'unique effet mesurable est de
> nourrir une étape de nettoyage ne paie pas sa place.
>
> **Constaté** : trois branches fantômes sur `dtos-mss` le 2026-09-14
> (`feat/task-304-…`, `feat/task-308-…`, `fix/task-289-…`), toutes à zéro
> commit ; puis task-310 et task-313, mêmes branches vides, dont une dont la
> suppression a elle-même échoué en transitoire.
>
> **Ce que le proactif protégeait**, et qui ne se perd pas : la branche était
> créée depuis le même `origin/develop` que les autres repos. `/develop` la
> crée aussi depuis `origin/develop` ; un contrat qui bouge déclenche de toute
> façon une publication NuGet et un bump des consommateurs, donc une
> synchronisation explicite. L'ancrage n'était pas le vrai sujet.

### Cross-repo dependencies

- `api-mail`, `client-blazor` consume `dtos-mss` as a NuGet package.
  `client-angular` and `client-mobile` consume the contracts via their own
  TypeScript types (regenerated manually) — `contract_impact.py check` detects
  what a change of api-mail or dtos-mss removes from them (« La forge suit le
  contrat que lisent ses consommateurs », section api-mcp).
  Any contract change → `/publish-dtos` first (publishes + bumps .NET consumers).
- `client-blazor` and `host` consume `sdk`.
- `psc-proxy-server` consumes `psc-proxy-dto`.
- All other links are independent.

### Task → Repos routing

Each `tasks/todo-*.md` MUST declare a `**Repos**:` field (plural) with the
comma-separated list of every repo key the US touches. For a full-stack US the
list is at minimum `api-mail, client-blazor, client-angular`. `/start` creates
the same branch name in every listed repo, and `/review` `cd`s into each path
to run the repo-specific build/test before opening one PR per pushable repo.

---

## Absolute rules

### 1. Unit-test-first mandatory

```
Step 0: PO writes the todo-*.md task (Objectif + DOD + Manual Test Plan) — NO .feature file
Step 1: Human writes unit tests for the new behavior → verify RED
Step 2: Human implements until GREEN
Step 3: Human runs /review → forge validates (build + tests + DOD) and opens the PR
```

`/review` refuses to open a PR with red tests.

**Test style — unit tests only (xUnit/NUnit/Jest/etc.):**
- Arrange / Act / Assert
- Small, focused, fast
- Mock external collaborators via NSubstitute/Moq/Jest mocks
- One behavior per test, descriptive name (`Method_Context_ExpectedResult`)
- No Reqnroll/SpecFlow, no Gherkin `.feature` files, no step definitions

**BDD (Reqnroll/SpecFlow) is deprecated across this workspace.** The
`mss.mail.bdd.tests` project has been removed (chore bundled with task-008).
Future tasks MUST cover behavior via unit + integration tests. Do not
resurrect `.feature` files.

### 1b. Un développement n'est valide que prouvé par un test d'intégration — non-négociable

> Posée par l'humain le 2026-10-01, sur constat de task-192 : « Un développement
> est valide uniquement sur test d'intégration. »

**Tout comportement ajouté ou modifié qui est atteignable par un endpoint** — que le
changement soit dans le contrôleur, le service, le repository, le SQL ou un champ du
contrat — **DOIT être prouvé par au moins un test d'intégration** qui :

1. **traverse la vraie pile** : routage HTTP, DI, gestion d'erreurs RFC 7807, vraies couches
   applicatives, jusqu'au **vrai stockage** (PostgreSQL du fixture). Seuls les fournisseurs
   **externes** peuvent être simulés : IA, annuaire, et Redis lorsqu'il ne porte pas le
   comportement testé. **Jamais** la couche que la task a modifiée ;
2. **lit le comportement modifié dans la réponse réelle** : champs du JSON, code de statut,
   effet en base. Un « 200 » seul ne prouve rien ;
3. **a été vu rouge** : sur le code d'avant le correctif, ou par **preuve par mutation**
   (réinjecter le défaut, voir l'assertion attendue échouer, restaurer). La preuve est
   consignée dans le `## Develop log`.

- Les tests unitaires restent requis pour les branches, mais **ne suffisent jamais seuls**. Un
  test de contrôleur sur un service simulé, ou de service sur un repository simulé, ne prouve
  rien sur le comportement assemblé.
- « Au moins un test d'intégration par endpoint » est un **plancher, pas le critère**. Un test
  d'intégration existant sur la route ne couvre pas un comportement qu'il n'affirme pas.
- **Côté frontend**, le test d'intégration d'un parcours médecin est son **scénario e2e**
  (règle 1c). Le prouver rouge puis vert dans la tâche, puis le rejouer chaque nuit.
- Les endpoints vides (qui compilent sans rien rendre d'utile) restent des bugs.
- **`/review` refuse la PR** (CHANGES REQUESTED, bloquant) si un comportement atteignable par
  un endpoint n'a pas son test d'intégration ainsi prouvé.

**Pourquoi** : task-192 a changé la recherche (dédoublonnage, casse, jokers, troncature) et
ajouté deux champs au contrat de `POST /search/semantic`. Les seuls tests d'intégration
portaient sur le repository, et la route n'avait qu'un test d'erreur 400 sur un service
simulé. La règle « un test d'intégration par endpoint » était donc satisfaite sur le papier,
alors qu'aucun test ne lisait `Hits` ni `IsTruncated` dans une vraie réponse. Ni `/develop`
ni `/review` ne l'ont vu, parce que la règle comptait des tests par endpoint, pas des
comportements prouvés.

### 1c. Test coverage expectation per task

Every `todo-*.md` MUST list in its DOD the concrete test artifacts the task
will produce. Examples:
- `[ ] Unit tests for {ServiceName} (>= 1 test per public method / branch)`
- `[ ] Test d'intégration de bout en bout pour {Endpoint} : {comportement} lu dans la réponse réelle (happy path + 1 cas d'échec), vu rouge (règle 1b)`
  — **obligatoire** dès qu'un comportement atteignable par un endpoint change.
- `[ ] UI component test for {Component} (render + primary interaction)`
- `[ ] Scénario E2E-{DOMAINE}-{NNN} ajouté / versionné dans Api/Mail/e2e/scenarios.yml, et implémenté dans chaque client où il est requis`
  — **obligatoire** pour toute US qui crée ou modifie un parcours médecin sur `client-mobile`
  ou `client-angular` (task-347). `/po` fixe la colonne `clients` dès la rédaction, et chaque
  client `requis` figure dans les `**Repos**`, avec `api-mail`. `/develop` écrit l'entrée du
   catalogue **avant** les tests. La tâche joue ce scénario et le socle avant la PR.
   La nuit rejoue les suites complètes et contrôle toute la parité.

`/review` verifies these items before opening the PR.

### 2. Local verification mandatory BEFORE the PR

**No code leaves the machine without local verification.**

Build + test commands are **per-repo** (see the Repos table above). Run them from
the repo root, never from the workspace root. Example for `api-mail`:

```bash
cd Api/Mail
dotnet build HealthPlatform.Api.Mail.sln    # MUST return 0 errors
dotnet test  HealthPlatform.Api.Mail.sln    # MUST pass
```

`/review` re-runs these commands before opening the PR and refuses RED.

### 4. Merge-based sync, not rebase

**When a PR has conflicts with develop, use `git merge origin/develop` instead of `git rebase`.**

### 5. PR hygiene (polyrepo)

- **1 task = 1 branch = 1 PR per repo** towards `develop` — in the **repo declared by the
  task's `**Repos**:` field**. `/start` creates the same branch on every listed repo, `/review` opens one PR per pushable repo.
- A task that legitimately needs to touch N repos lists each repo — `/start` creates
  the SAME branch name `{type}/hpf-{task-id}-{slug}` in each, and `/review` opens N PRs
  (one per repo) and links them in the task file.
- Max ~30 modified files per PR
- After each merge (by the human) → verify that repo's `develop` CI GREEN within 2 minutes
- Le **plan de contrôle** (racine du workspace, dépôt `HealthPlatform.Forge`)
  est versionné et poussé sur `develop`, **sans PR** : c'est le journal de la
  forge, pas du code applicatif. Il ne suit donc pas la règle 1 US = 1 PR.
  (Corrigé le 2026-08-02 — cette ligne affirmait qu'il n'avait pas de remote.)

### 6. Isolated scopes

A task only touches files in its module. If a cross-module need appears → stop, ask the PO.

### 7. Fail-fast mandatory

Stop and create `questions/{task-id}.md` if:
- Edge case not covered by the task DOD / Manual Test Plan
- Business rule ambiguity
- Need to modify frozen files

### 7c. Schema migration audit

After generating any database migration (EF Core, Prisma, Alembic, Knex, etc.), the human (or `/review`) MUST:
1. **Read the generated migration file** and verify it matches intent
2. **Check for phantom operations** (altering columns that were never created, dropping tables that shouldn't be dropped)
3. **Verify companion/metadata files exist** (e.g., `.Designer.cs` for EF Core, snapshot files)
4. **Run the framework's "has pending changes" command** to confirm no drift
5. **Une suppression de données que voit le médecin exige une décision humaine écrite dans le task file** (depuis le
   2026-11-17, task-456). Sont visés un `DELETE`, un `DROP` ou un `TRUNCATE` sur des données affichées : tags,
   dossiers, messages, documents, réglages. Il faut une décision humaine citée dans l'Objectif ou la DOD. Sinon,
   `/review` rend **CHANGES REQUESTED, arbitrage humain** : la forge ne décide pas seule d'effacer ce qu'un médecin
   voyait.

**Why:** auto-generated migrations can produce phantom operations when the snapshot diverges from the actual schema.
Le point 5 vient de task-456 : sa migration supprimait tous les tags de catégorie (Consultation, Imagerie…),
sur la seule foi d'un « code mort » qui ne l'était pas. Quatre passages de revue l'ont laissé passer, et l'humain
l'a constaté en recette.

### 8. Commit convention

```
feat(module): add feature description
fix(module): fix description
test(module): add test description
refactor(module): refactor description
```

### 9. Definition of Done (DOD) mandatory

Every task file (`todo-*.md`) MUST include a `## Definition of Done` section with concrete, verifiable criteria. No subjective criteria ("clean code") — only binary checks `/review` can verify.

The DOD is the contract entre la forge (`/develop` qui implémente, `/sonar` qui nettoie, `/review` qui valide) et l'humain. If a criterion is not in the DOD, `/review` won't check it. If it IS in the DOD, `/review` WILL check it and REFUSE to open the PR if it's not met. En mode `no-code`, c'est l'humain qui implémente, mais le contrat DOD/`/review` reste identique.

Template:
```
## Definition of Done
- [ ] Build passes (0 errors)
- [ ] Tests pass (0 failures)
- [ ] New handlers have unit tests (>=1 test per handler)
- [ ] No hardcoded strings in UI (all through i18n)
- [ ] data-testid on all interactive elements
- [ ] DTO types match backend contracts
```

### 10. Human Acceptance Gate (HAG) — non-négociable

**Aucune PR n'est mergée sur `develop` par la forge. Jamais. Le merge est l'action exclusive du humain.**

`/review` ouvre la PR et pose le label `awaiting-human-merge`. Le humain teste, puis merge lui-même via `gh pr merge` ou l'UI GitHub. Pas d'exception — même les PRs triviales (CI fix, doc fix, version bump).

**Contrat task file** : chaque `todo-*.md` doit contenir une section `## Manual Test Plan` listant :
- la commande exacte pour lancer l'app localement
- l'écran/URL à ouvrir
- les actions à effectuer
- ce que le humain doit voir/vérifier
- les données de test si nécessaires

`/review` recopie ce bloc dans le body de la PR au moment de l'ouvrir.

**Pourquoi cette règle :** la forge a mergé sur `develop` sans validation humaine pendant plusieurs vagues. Inacceptable. Le humain doit rester man-in-the-middle. Avec la bascule autonome (2026-04-27), la forge écrit du code et ouvre des PRs end-to-end — HAG est désormais **la seule** barrière humaine du cycle, et c'est précisément pour ça qu'elle est non-négociable.

### 11. US-complete merge gate — non-négociable

**Aucune PR ne merge sur `develop` tant que la User Story complète n'est pas fonctionnellement opérationnelle ET validée humainement de bout en bout.**

Pas de "scaffold first, enrich later". Pas de plomberie nue mergée en attendant l'enrichissement. Pas de "fausse v1" sur develop.

**Conséquences :**
- Une US découpée en plusieurs waves (wave 1 plomberie + wave 2 enrichissement) reste **entièrement en attente** jusqu'à ce que toutes les waves soient en PR prête. Les PRs intermédiaires attendent.
- Le test humain (règle 10 HAG) se fait sur la **US assemblée**, pas sur chaque wave isolée. 1 validation humaine = la US entière, pas chaque morceau.
- `/review` marque les PRs intermédiaires `awaiting-us-completion` au lieu de `awaiting-human-merge` tant que toutes les waves d'une même US ne sont pas prêtes.
- Les PRs vraiment orthogonales à toute US en cours (CI/devops indépendant, hotfix sécurité, bump deps non lié) peuvent merger indépendamment. **En cas de doute, demander au humain.**

**Pourquoi :** une wave 1 "plomberie SSE/SignalR + toast générique" mergée sans la wave 2 enrichissement clinique CDA aurait posé une "fausse v1 notifications" sur develop avec aucune valeur médicale (pas de patient, pas de findings, pas de sévérité réelle). Inacceptable. Le médecin doit voir la valeur du premier coup, pas attendre une wave suivante.

Cette règle compose avec la règle 10 HAG : HAG dit "pas de merge sans validation humaine", US-complete dit "pas de validation humaine sur des morceaux".

### 12. Gestion d'erreurs API — `ProblemDetails` (RFC 7807) obligatoire — non-négociable

**Toute réponse d'erreur d'un controller backend (4xx/5xx) DOIT sortir en
`application/problem+json` conforme RFC 7807, produite par le
`GlobalExceptionHandler` (`IExceptionHandler`), jamais par du code ad hoc dans
l'action.** (Gravé par task-055.)

Concrètement, pour toute nouvelle US backend (`api-mail` et tout futur service
.NET de la plateforme) :

- **Interdit** : les `try/catch` boilerplate par action qui retournent
  `StatusCode(500, "...")`, `ErrorResponse(Success, Message)`, ou une string
  brute. La gestion des exceptions est **déléguée au `GlobalExceptionHandler`**
  branché via `AddProblemDetails()` + `AddExceptionHandler<GlobalExceptionHandler>()`
  + `app.UseExceptionHandler()`.
- **Mapping par type, pas par chaîne** : lever une exception métier typée
  (`NotFoundException` → 404, `ValidationException` → 400,
  `ConflictException` → 409, `UnavailableException` → 503) ou retourner le
  `ResultStatus` Ardalis correspondant. Aucune heuristique de mots-clés sur le
  message.
- **`OperationCanceledException` → 499** est gérée centralement, jamais
  ré-attrapée dans chaque action.
- **Zéro fuite** : le `detail` exposé au client ne contient jamais de stack
  trace, de message d'exception système brut, ni de donnée de santé
  (INS/NIR/contenu CDA/MSSanté). Le détail technique reste dans les logs
  serveur, corrélé par `traceId`.
- **Frontends** : consommer le schéma `ProblemDetails` (`title`/`detail`/`status`)
  — `HttpRequestService` (Blazor) et le mapping d'erreurs MSS (Angular) lisent
  `ProblemDetails`, pas l'ancien `ErrorResponse`.

`GlobalExceptionHandler` (`Api/Mail/src/Api/ErrorHandling/GlobalExceptionHandler.cs`)
est le mécanisme canonique de référence.

**Pourquoi :** avant task-055, ~93 `catch (Exception)`, ~97 retours `500`
codés en dur et trois formats d'erreur incohérents coexistaient, avec un
mapping HTTP par heuristique de mots-clés fragile. Un format d'erreur unique et
typé est une exigence de robustesse, d'observabilité et de non-fuite de données
de santé.

---

### 13. La chaîne autonome ne s'interrompt pas — non-négociable

**Chaque étape de la chaîne invoque l'étape suivante via l'outil `Skill`, dans le
même tour, sans rapport intermédiaire et sans rien demander à l'humain.**

```
/start → /develop (code + tests + passe qualité /simplify) → /review --code
       → /sonar → /mutation → /lint-angular → /lint-mobile → /e2e → /review → /tech-writer
```

**Pourquoi cette règle existe** (posée le 2026-08-04, sur constat humain) : les
fichiers de commande décrivaient le chaînage en prose — « hand off to
l'étape suivante » — sans jamais **ordonner** de l'appeler.
L'agent lisait « passe la main », rédigeait un rapport de fin d'étape, et rendait
la main. L'humain devait relancer « continue la chaîne » à chaque maillon, ce qui
vide de son sens la boucle autonome et transforme un cycle en huit interactions.

**Les DEUX seuls arrêts légitimes** :

1. **Fail-fast** sur un vrai blocage technique → `questions/{task-id}.md` écrit,
   arrêt annoncé. Plafond d'itérations, build irréparable, ambiguïté métier.
2. **Décision humaine explicitement requise** par le task file (encadré
   « arbitrage humain requis »). Tout le reste est traité d'abord ; la question
   ne porte que sur ce point.

**Ce qui n'est PAS un motif d'arrêt** : une étape qui skippe proprement, une
étape best-effort avec des findings restants, un flaky pré-existant identifié,
la longueur du travail déjà fait dans le tour, l'envie de faire valider une
étape intermédiaire, **ni une revue CHANGES REQUESTED dont tous les bloquants sont
corrigeables par la forge**.

**Reprise automatique après revue** (demande humaine du 2026-11-12, task-449) : quand
`/review` rend CHANGES REQUESTED, elle trie ses constats en **corrigeables** (défaut de
code, test absent ou menteur, preuve rouge manquante, piège de performance, trou de
traçabilité que les règles tranchent déjà) et **arbitrages humains** (ambiguïté métier,
conflit avec une règle, choix produit). Si tous les bloquants sont corrigeables, elle
enchaîne `/develop {task-id} --reprise`, qui corrige la liste « À corriger par la
reprise » (chaque correctif vu rouge), puis la **boucle courte** reprend : `/review --code`
(revue anticipée, sans build ni Sonar ni e2e — voir « Revue anticipée et marqueur vert »). Les
arbitrages ne bloquent pas : ils vont dans la PR, à trancher au merge (HAG).
Garde-fous : **5 reprises au plus** par task (champ `**Reprises**: N` du task file) ; un même
bloquant **peut revenir une fois** (récidive tolérée, notée « récidive » dans la liste de la reprise) ;
**revenu une seconde fois**, il arrête la chaîne ; un bloquant qui demande une décision l'arrête
aussitôt. Rattraper la branche d'intégration n'est pas une reprise : compteur `**Synchronisations**: N`,
3 au plus (task-539, « Revue anticipée et marqueur vert », point 5).

> **Relevé le 2026-11-18, demande humaine (task-487).** Le plafond était de 2 reprises, et un
> bloquant revenu une seule fois arrêtait tout. Le plafond datait d'avant la revue anticipée,
> quand une reprise relançait Sonar, les deux voies e2e et deux suites (≈ 45 min) ; la boucle
> courte coûte ≈ 15 à 30 min. Sur task-487, B2 est revenu parce que le correctif était partiel,
> cause identifiée et correctif borné : l'arrêt n'apportait rien. Trois échecs sur le même
> bloquant restent le signe d'un défaut que la forge ne sait pas corriger. Mesure (règle d'or 5) :
> nombre de reprises et durée de cycle par `report.sh --last N`, pour vérifier que 5 ne devient
> pas la norme. Une reprise n'écrit pas `questions/` : personne n'est
attendu, personne n'est notifié. Avant cette règle, chaque CHANGES REQUESTED corrigeable
(task-448 B1/B2, task-449 B1) attendait que l'humain relance `/develop` à la main. **HAG (règle 10) est la seule barrière humaine du cycle, et
elle se situe au merge de la PR — jamais avant.**

Un rapport intermédiaire entre deux étapes n'est pas une faute de style : il
**termine le tour**, donc il casse la chaîne. Le rapport unique de fin de cycle
est celui produit après `/tech-writer`.

---

### 14. Boîte partagée : une base par boîte, l'opérateur ouvre l'accès, tout acte est imputé à son auteur — non-négociable

> Réécrite par l'humain le 2026-10-28 (EPIC E020). Elle remplace la règle « BAL déléguée : aucune
> donnée n'est persistée chez le délégataire » du 2026-10-25 (task-397), écrite pour l'espace IMAP
> `shared/<adresse du délégant>/…`. L'ANS retire cet espace (déjà absent en production, bientôt en
> formation) : le délégataire ouvre la BAL du délégant **avec son propre jeton PSC**.

- **Une boîte = une base.** Toutes les personnes qui travaillent sur une adresse partagent **la même
  base** : titulaire, délégataires, membres d'une adresse organisationnelle. Le nom de base ne
  dépend que de l'adresse, et le registre réutilise la base existante de l'adresse. **Interdit** :
  une base, ou une copie de données de santé, par personne.
- **Ce qui appartient à la boîte** : messages, dossiers, documents, patients, biologie, étiquettes,
  contacts, modèles. **Ce qui appartient à la personne** : ses réglages et ses signatures.
- **Le rôle se décide au rattachement, par l'Annuaire Santé.** Deux voies, et deux seulement :
  - **« Mes boîtes »** : la liste des BAL que l'Annuaire Santé publie pour le RPPS du jeton PSC. La
    personne ne peut que **choisir**, jamais saisir. Une BAL personnelle en fait le **titulaire** ;
    une BAL organisationnelle de son activité en fait un **membre**. Une adresse organisationnelle
    n'a pas de titulaire ;
  - **la saisie libre d'une adresse**, réservée à la **délégation** : elle fait un **délégataire** et
    n'ouvre jamais le rôle de titulaire.

  Les deux voies exigent une sonde IMAP réussie avec le jeton PSC de la personne avant toute
  écriture. Le rôle est requalifié à chaque ré-authentification.
- **L'opérateur ouvre l'accès.** Lire ou écrire la base d'une boîte exige un **verdict favorable
  récent de l'opérateur MSSanté** pour cette personne sur cette adresse, dans une fenêtre alignée
  sur la révocation. Un refus, `AuthFailing` ou une révocation ferment tout accès.
  - **Seule exception, le hors-ligne du titulaire** : sur son adresse personnelle, le titulaire
    garde la lecture hors ligne. Un délégataire ou un membre n'a pas de hors-ligne.
- **Tout acte est imputé à son auteur réel — règle d'or de la traçabilité.** Chaque action est
  tracée **au nom de la personne qui l'a faite** : lecture, envoi, suppression, déplacement,
  étiquette, rattachement patient, acquittement, réglage. La trace porte le RPPS et le nom PSC, le
  rôle, la boîte, l'instant, l'action et l'objet. Elle n'est jamais au nom de la boîte ni du
  titulaire. *Si Cyril supprime un message de la BAL du titulaire, la trace dit que Cyril l'a
  supprimé.*
  - Un acte sans personne (tâche de fond, consommateur du bus, purge) est tracé comme **acte
    système**, explicitement, et n'est jamais attribué à quelqu'un.
- **Lecture du journal** : toute personne rattachée à la boîte voit tous les actes faits sur cette
  boîte. Conservation inchangée : 3 653 jours pour la famille `HealthDataAccess`.
- **`/review` refuse la PR** (CHANGES REQUESTED, bloquant) dans quatre cas :
  - un acte sans auteur réel ;
  - un accès à la base qui ne passe pas par le verdict de l'opérateur ;
  - une donnée de la boîte écrite dans une base par personne ;
  - un rôle de titulaire ouvert autrement que par la liste de l'Annuaire Santé.

**Pourquoi** : le 2026-10-28, l'analyse du nommage `u_{rpps}_{slug}_{hash(adresse)}` a montré
qu'un délégataire qui ouvre la boîte de son délégant obtient **une seconde base**, copie complète
des données de santé du délégant. Cette copie survit à la révocation et diverge de l'original, et
Redis, indexé par adresse, mélangeait en plus les deux bases. La délégation donne un droit
d'**accès**, pas de copie. Partager la base règle la copie, le verrou de l'opérateur règle la
révocation, et l'imputation règle l'imputabilité PGSSI-S.

**Conséquence assumée** : une BAL personnelle en **liste rouge** n'est pas publiée dans l'Annuaire.
Son titulaire ne peut la rattacher que par saisie libre, donc en délégation, sans hors-ligne.

---

## Frozen files

Never modify without human arbitration:
- `src/core/`

---

## Hooks

| Hook | Trigger | Effect |
|---|---|---|
| `guard-shared.sh` | Write/Edit | Blocks modification of frozen files |
| `verify-before-push.sh` | Bash `git push` | Build + tests MUST pass. Dans `Client/Angular` : bloque aussi toute commande git qui vise `next` ou `master` (non négociable, 2026-12-10) |

---

## Commands

> **⛓️ Chaînage** — les étapes `/develop` → `/review --code` → `/sonar` →
> `/mutation` → `/lint-angular` → `/lint-mobile` → `/e2e` → `/review` →
> `/tech-writer` s'appellent **les unes les autres via l'outil `Skill`, sans
> rapport intermédiaire ni retour à l'humain** (règle 13). Une étape qui rend la
> main au milieu de la chaîne est un défaut, pas une politesse.

| Command | Effect |
|---|---|
| `/po` | Write a new US : `todo-*.md` task file only (no .feature). With `--from <doc.md>` : batch-extract US from a markdown document (one-by-one human validation) |
| `/start {task-id}` | Create `{type}/hpf-{task-id}-{slug}` in the target repos (keep existing branches without `hpf-`) and **chain into `/develop`** by default. The full cycle then runs autonomously : `/develop` (code + passe qualité `/simplify`) → `/sonar` → `/mutation` → `/lint-angular` → `/lint-mobile` → `/e2e` → `/review` → `/tech-writer`. |
| `/start {task-id} --no-e2e` | Same as `/start {task-id}`, but **`/e2e` is bypassed** on the human's request : the task file gets the field `**E2E**: bypass — décision humaine du {date}`, `/e2e` plays no lane (measured skip), `/review` accepts it and flags it at the top of every PR. Combinable with `--no-code` and `--no-sonar`. |
| `/start {task-id} --no-sonar` | Same as `/start {task-id}`, but **`/sonar` is bypassed** on the human's request : the task file gets the field `**Sonar**: bypass — décision humaine du {date}`, `/sonar` analyses nothing (measured skip) and hands over to `/mutation`, which still measures (task-592) ; the api-mail PR and the final report state that the debt is not measured. Combinable with `--no-code` and `--no-e2e`. |
| `/start {task-id} --no-code` | Create the working branches and **stop**. Task stays in `wip-*` ; the human implements and runs `/review {task-id}` manually when ready. Escape hatch when `/develop` is unsuitable. |
| `/correctif {task-id}` | **[Humain seul, hors chaîne]** Correctif léger d'un petit défaut localisé, du code à la PR : sans Sonar, mutation, e2e ni revue par agent. Deux lectures obligatoires et tracées avant le code (conventions du dépôt, écrans qui consomment la route modifiée), tests vus rouges, suite complète. Hors conditions → `/develop`. Voir `.claude/commands/correctif.md`. |
| `/develop {task-id}` | **Autonomous implementation + passe qualité** : write code + tests, build, test, run the integrated `/simplify` quality pass per eligible repo (quality-only, before the push — ex-`/forge-simplify`, fusionnée le 2026-08-31), publish DTOs / interop / SDK NuGet packages when contracts change, bump consumers, push, mark the green of each validated repo (`Tools/green/green.py mark`), hand off to `/review {task-id} --code` (revue anticipée, depuis le 2026-11-12). Frontends covered : `client-blazor`, `client-angular` (full git automation since 2026-12-10, branch from `feature/nova-mss-weda-integration`, TFS remote), `client-mobile` (full git automation). For mobile screens, calls `/stitch-design` first to get the design reference. See `agents/develop.md`. |
| `/stitch-design {task-id}` | **Design sub-step of `/develop`** (mobile only). Ensures each `client-mobile` screen has a matching design in the Stitch project `client-mobile` (id `10088502293310567548`) — reuse if present, **create** via the Stitch MCP if missing (convention : screen title = component kebab-case name, e.g. `mail-list`). Logs the screenshot + HTML/CSS reference so `/develop` codes the Ionic screen against it. Stitch = design source of truth ; output is a **reference, not code**. Best-effort & non-blocking. Stand-alone form `/stitch-design {screen-name}` for manual design create/refresh. See `agents/stitch-design.md`. |
| `/sonar {task-id}` | Best-effort SonarQube cleanup on `api-mail` (5 iterations max, accepts remaining issues). Standard step in the autonomous chain. Consigne un tableau de **KPIs qualité (baseline → final + Quality Gate)** dans le `## Sonar log` de la task — restitué par `/review` dans le body de la PR api-mail et dans le rapport de fin de cycle (on monitore toujours la qualité, jamais de fin de cycle silencieuse sur ce plan). See `agents/sonar.md`. |
| `/mutation {task-id}` | **Mesure, non bloquante** (task-592) : Stryker.NET sur les fichiers de production d'`api-mail` modifiés par la task, contre leurs tests unitaires, dans une copie `git worktree` jetable où le projet de tests passe à `xunit.v3` (sous `xunit.v3.mtp-off`, faux 0 % détecté → aucun score). Écrit le `## Mutation log` (score par fichier, survivants des lignes modifiées), recopié par `/review` dans la PR api-mail. Après `/sonar`, avant `/lint-angular`. Skip clean si api-mail non touché. See `agents/mutation.md`. |
| `/lint-mobile {task-id}` | Best-effort ESLint cleanup on `client-mobile` (Working dir `Client/Mobile/`). Plain Angular CLI : `ng lint --fix` then manual fixes, build (`npm run build`) + test (`npm test -- --watch=false --browsers=ChromeHeadless`) as the anti-regression net, 5 iterations max, accepts remaining errors. **Full git automation** (GitHub remote) : commits/pushes its fixes, unlike `/lint-angular`. Standard step in the autonomous chain, after `/lint-angular`, skip clean if client-mobile non touché. Hands off to `/e2e`. See `agents/lint-mobile.md`. |
| `/verify-visual {task-id}` | **[À la demande, hors chaîne autonome depuis task-347]** — son seul cas bloquant (écran blanc, crash de navigation) est couvert par `/e2e`, contre le vrai backend. **Vérification visuelle** des écrans `client-mobile` touchés. Playwright headless (`Tools/visual-verify/`) : session factice, API mockée par fixtures (aucun backend, aucune donnée de santé), capture 390×844 par écran, **pairée à la référence Stitch** dans le `## Visual verify log` (recopié par `/review` dans la PR). Captures rangées par task (`e2e/screenshots/{task-id}/`, liens SHA-pinnés) **et copiées dans `Docs/epics/img/screens/client-mobile/{écran}.png`** (sous-répertoire par app) — l'**état visuel global de l'application**, intégré par `/tech-writer` dans la galerie « État visuel » du doc produit de l'EPIC. Bloquant **uniquement** sur écran blanc/crash de navigation (`questions/` + halt) ; écarts design/outillage = best-effort. Skip clean si aucun écran touché. Forme stand-alone `/verify-visual {screen-name}`. See `agents/verify-visual.md`. |
| `/e2e {task-id}` | Socle + scénarios ajoutés ou montés de version sur mobile et Angular. Porte bloquante sur ce périmètre. Suites et parité complètes la nuit. Voir `agents/e2e.md`. |
| `/lint-angular {task-id}` | Best-effort ESLint cleanup on `client-angular` (Working dir `Client/Angular/front/`). Reproduit la forme des commandes lint/build/test du pipeline Azure `Client/Angular/azure-pipelines.yml` (Stage 2 CI), avec deux divergences intentionnelles : (1) default `$BASE_BRANCH = origin/feature/nova-mss-weda-integration` (branche d'intégration de la forge sur le repo TFS depuis le 2026-12-10, pas l'`origin/master` du pipeline) ; (2) lint scopé via `--projects=tag:scope:mss` (le forge ne fixe que le module MSS — `mss` + `mss-lib`). Build/test restent en scope complet pour détecter les régressions downstream. Auto-fix puis fix manuels 5 itérations max, accepte les errors restantes. **Automation git complète** depuis le 2026-12-10 : commit/push des fixes sur la branche `feat/*`. Standard step in the autonomous chain, skip clean si client-angular non touché. See `agents/lint-angular.md`. |
| `/sonar-s3776 api-mail` | **[Manual]** Reduce cognitive complexity of ONE method (S3776). One method = one PR. Characterisation tests written first. Out of the autonomous chain. See `.claude/commands/sonar-s3776.md`. |
| `/loadtest-findings {rapport.md}` | **[Hors chaîne autonome — banc]** (task-433) Après un tir de banc, explore au plus 8 formes SQL coûteuses (signalées par `report_signals.py` d'abord) jusqu'à leur code et leur plan, et ajoute au rapport la section « Findings — analyse de code ». Chaque finding porte : site au commit du tir, plan sur une base du banc, cause, gain borné par le tir, correctif et test (règle 1b), verdict confirmé / plausible / écarté. Tient `Docs/audits/findings-registry.md` (récidives nommées). Contrôle de non-confabulation bloquant (`Tools/loadtest-findings/findings.py check`). Appelé par le skill de banc (§ 5b-quater) pour tout rapport copié dans `Docs/audits/`. **Ne rédige aucune task** : l'humain choisit, puis `/po`. See `agents/loadtest-findings.md`. |
| `/audit-code {périmètre} [--on forge-N]` | **[Hors chaîne autonome — poste]** (task-577) Campagne d'audit de code par Codex : VM libre, clones dédiés sans push, Codex dans une cage bubblewrap (secrets du couloir invisibles, prouvé à chaque campagne), rapport de findings prouvés (confirmé / plausible / écarté) contrôlé par `Tools/audit/audit.py check`, contre-vérifié par l'agent `reviewer`, registre `Docs/audits/code/registre.md`, Telegram `🔎` (compteurs seulement). **Ne rédige aucune task, ne corrige rien.** See `agents/audit-code.md`. |
| `/epreuve {périmètre} [--suite \| --sans-attendre]` | **[Hors chaîne autonome — poste]** Règles métier d'un périmètre d'api-mail, validées par l'humain, éprouvées sur des milliers de cas générés dans une copie jetable ; carte par graphify, sabotage obligatoire des règles qui tiennent, rapport contrôlé. Livre tests verts, tests rouges et mutants triés. **Ne rédige aucune task pour un constat** ; la seule, « tests verts », attend l'accord de l'humain dans `tasks/onhold/`. See `agents/epreuve.md`. |
| `/contre-analyse {task-id} \| --toutes` | **Porte des fiches BugHunter** (2026-12-23) : Claude relit la fiche Codex en cinq questions (déclencheur réaliste, écran, voisins, chemin sensible, test fragile), fixe gravité × fréquence et un verdict `développer`, `élargie`, `à trancher`, `registre`, `doublon` ou `écarter`. Appelée par `/start` (étape 1b) ; un verdict qui retient écrit `questions/`. See `agents/contre-analyse.md`. |
| `/review {task-id} --code` | **Revue anticipée** (depuis le 2026-11-12) : juste après `/develop`, revue de code + règle 1b sur le diff, **sans build, sans test, sans PR**. APPROVED → `/sonar` (puis lint, `/e2e`, `/review`). CHANGES REQUESTED corrigeable → `/develop {task-id} --reprise` → `/review --code` (boucle courte, 5 reprises au plus, un bloquant toléré une fois en récidive). Après une reprise, lit d'abord le diff de la reprise pour ce qu'il a cassé. |
| `/review {task-id}` | **Validation finale** : build + tests (sautés par repo si `Tools/green/green.py check` confirme le vert de ce code exact), DOD, verrous 1b / e2e, revue du seul diff postérieur à l'approbation de `--code` (fixes Sonar / lint), commit/push/sync develop (`feature/nova-mss-weda-integration` for `client-angular`), open the PR (label `awaiting-human-merge` ; `gh` on GitHub, `Tools/azdo/pr.sh create` on TFS for `client-angular`, target locked on `feature/nova-mss-weda-integration`), rename `done-*`, chain into `/tech-writer`. Autonomous — no human prompt. |
| `/recette {task-id} [ok\|ko]` | **[Poste, humain]** Recette d'une task aux PR ouvertes, dans l'environnement réel du poste (PSC, ports habituels, base de la boîte), avec un code jetable (`git worktree` dans `D:\recette\`). Bases de dev sauvegardées avant. `ok` → tout défait, `/merge` proposé. `ko` → tout défait, bases restaurées, constats dans `## Retours de recette` et passage de recette au `## Code Review Summary`, task en `wip-`, relance par `/pilote --reprendre`. Ne merge jamais. Voir `.claude/commands/recette.md`. |
| `/merge {task-id} --i-tested` | **[Human only]** After the human has tested the US end-to-end on the open PRs, squash-merge each pushable PR (`client-angular` : `Tools/azdo/pr.sh complete {id}`), sync `develop` (`feature/nova-mss-weda-integration` for `client-angular`), delete the branches, move the task into `tasks/archived/archived-{task-id}[_{titre}].md`. Refuses without `--i-tested`, on `awaiting-us-completion` label, on red CI, or while the last complete **e2e night** is red (`Tools/e2e/nightly.py merge-check`, task-527 — except the PR whose task file carries `**Corrige la nuit**: {date}`). Never invoked by `/forge` — HAG (rule 10) stays. See `agents/merge.md`. |
| `/tech-writer E{NNN}` | Refresh `Docs/epics/E{NNN}-{slug}.md` from all tasks that declare `**Epic**: E{NNN}` — y compris la galerie **« État visuel de l'application »** (copies d'écran de `Docs/epics/img/screens/{app}/` appartenant à l'EPIC, embeds relatifs, libellés produit). Called automatically at the tail of `/review` ; can be run manually for retro-generation or `--refresh`. See `agents/technical-writer.md`. |
| `/forge` | Loop autonome : pour chaque `tasks/todo-task-*.md`, déclenche `/start` → `/develop` (code + passe qualité `/simplify`) → `/sonar` → `/mutation` → `/lint-angular` → `/lint-mobile` → `/e2e` → `/review` → `/tech-writer`. Séquentiel dans un couloir ; plusieurs couloirs (une machine chacun) tournent en parallèle, arbitrés par `Tools/lanes/lane.sh claim` — voir « Couloirs parallèles ». Stop sur la première task qui échoue (écrit `questions/`, passe à la suivante). Agrège chaque task validée sur une **branche staging par run** `forge/hpf-staging-task-{début}-{fin}-{date}-{couloir}` (fraîche depuis `develop`, par repo pushable, best-effort) pour test du lot complet — voir « Branche staging par run `/forge` ». Chaque tâche joue son socle et ses scénarios créés avant la PR. **Ne déclenche jamais `/merge`**, n'ouvre **aucune** PR staging → develop — HAG, règle 10. |
| `/status` | Quick status in < 10 lines |
| `/pilote {task …} [--on forge-N …] \| --test \| --etat` | **[Poste, session Orca]** Répartit les tasks listées par l'humain sur les VM libres : un worker Orca par VM joue `/start {task-id}` (cycle complet), les tasks en surnombre attendent en file et partent quand une VM se libère ; tasks sérialisées sur un porteur de contrat ou le plan de contrôle ; rapport d'ensemble, notification. **Ne lance jamais `/forge`**, jamais de merge, rien ne se code sur le poste depuis Orca. `--test` : `/status` en lecture seule sur chaque VM. See `.claude/commands/pilote.md`. |
| `Tools/timing/report.sh` | **[Outil, pas une commande de chaîne]** Lecture du journal de mesure `metrics/timings.jsonl` : `--task {id}` (coût d'un cycle), `--task {id} --sync` (régénère la section `## Timings` du task file), `--last N` (derniers cycles), `--by-kind` (combien de builds / suites / scans par task, et ce qu'ils coûtent — le tableau qui valide une optimisation). Voir `Tools/timing/README.md`. |
| `/publish-dtos` | Publish the DTO NuGet package and bump consumers (manual command — `/develop` does the equivalent inline as part of the autonomous cycle). |
| `/kickoff` | Bootstrap a new project (scaffold `.claude/`, agents, templates) |
