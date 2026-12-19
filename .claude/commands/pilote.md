# /pilote — Répartir des tasks choisies sur les VM de la forge, depuis une seule session (Orca)

Usage :
- `/pilote 488 520 521` — chaque task listée est démarrée par un `/start` sur une VM libre (toutes les VM `forge-N`
  appairées à Orca, étape 3), une task par VM. Les tasks en surnombre attendent en file et partent dès qu'une VM se libère.
- `/pilote 488 520 --on forge-1 forge-3` — seulement sur ces VM.
- `/pilote 488 520 --agent codex` — GPT-6.3 Astra avec l’effort `high` sur toutes les VM retenues. Sans option ou avec `--agent claude`, utiliser Claude Code.
- `/pilote --test forge-1 --agent codex` et `/pilote --reprendre 468 --agent codex` — même choix pour un test ou une reprise.
- `/pilote --test [forge-N …]` — test à blanc : `/status` en lecture seule sur chaque VM (aucune écriture).
- `/pilote --etat` — l'état des VM, des workers et des tasks en vol, sans rien lancer.
- `/pilote --reprendre 468` — relance, sur la VM de son couloir, une task arrêtée sur une question que l'humain a
  tranchée, ou renvoyée en `wip-` par une recette ko (`/recette`) (section « `--reprendre` »).

Les identifiants s'écrivent `488` ou `task-488`. **Sans task, `/pilote` ne lance rien** : il affiche l'usage.

## Choix de l’agent

Avant toute action, extraire au plus une paire `--agent claude` ou `--agent codex` où qu’elle se trouve
dans les arguments, y compris après `--on`. Retirer la paire avant de lire les tâches et les VM.
Valeur absente, autre valeur, option répétée ou associée à `--etat` → afficher l’usage et arrêter.
Sans option, choisir `claude`, quel que soit le coordinateur. Ne jamais changer d’agent en cas d’échec.
Conserver ce choix dans le plan et l’objectif du run (`agent=claude` ou `agent=codex`).
À chaque réveil, reprendre la valeur du run pour toute la file, y compris les relances.
Avec Codex, transmettre explicitement `--model gpt-6.3-astra --effort high` à chaque lancement
(test, reprise et nouvelle tentative compris). Si Orca refuse ces paramètres, signaler l’échec
sans les retirer. Avec Claude, laisser le modèle et l’effort à la configuration existante.

Purpose : la session Orca du poste devient le **coordinateur** (décision humaine du 2026-12-12). **L'humain choisit les
tasks ; le coordinateur les répartit.** Pour chacune, il lance un **worker Orca** sur une VM libre, qui joue
`/start {task-id}`, c'est-à-dire le cycle complet de la task (`/develop` → … → `/review` → `/tech-writer`). Orca
réveille le coordinateur quand un worker rend compte. Le coordinateur lance alors la task suivante de la file, puis fait
le rapport d'ensemble. Il n'écrit aucun code et ne merge jamais.

> ⚠️ **Inversé le 2026-12-12, décision humaine.** La première version lançait un run `/forge` complet sur chaque VM :
> les trois VM puisaient dans tout le backlog, sans que l'humain ait choisi les tasks. L'humain a arrêté ce premier run
> (task-458 réservée par forge-1, puis annulée). **`/pilote` ne lance jamais `/forge`**, ni sur une VM ni sur le poste.

> **Ce qui ne change pas.** `Tools/lanes/lane.sh claim` (`/start` étape 4b) reste le **verrou** de chaque task : si
> un couloir lancé à la main l'a prise entre-temps, le `/start` du worker s'arrête proprement (code 3). Le HAG
> (règle 10) reste la seule barrière humaine : `/merge` est ton geste.

## Conditions

- **Une session Orca du poste** (`ORCA_AGENT_SESSION_ID` défini, et `CLAUDE_CODE_ENTRYPOINT=orca` si le coordinateur est Claude Code). Ailleurs, s'arrêter :
  Orca ne saurait pas qui réveiller. Le chat du bot `pilote-forge` en est une : c'est le **mode bot** (section
  ci-dessous), à préférer à une session jetable.
- **Rien ne se code sur le poste depuis Orca** : sous Orca Windows, les hooks du projet ne tournent pas (mémoire
  `orca-hooks-projet-non-executes`). Le code s'écrit sur les VM. Avec Codex, suivre `AGENTS.md`
  et vérifier les contrôles avant toute opération protégée.
- Guide d'Orca de la version installée : `orca skills get orchestration` (et `--reference placement-and-remote`).
- **Git Bash** : toute commande `orca` qui porte un argument commençant par `/` se préfixe de `MSYS_NO_PATHCONV=1`.
  Sinon `--task-title "/start task-488"` devient `C:/Program Files/Git/start task-488` (constaté le 2026-12-12).

## Étapes

1. **Plan de contrôle à jour** : `Tools/repos/pull.sh`.

2. **Tasks** : pour chaque identifiant, dans l'ordre donné, ramené à `task-NNN` :
   - `Tools/tasks/task-file.sh path {task-id} todo` doit trouver le fichier. Sinon la task est **écartée**, avec sa
     raison (déjà en `wip-`/`review-`/`done-`, introuvable, deux fichiers) ;
   - lire `**Repos**:` et `**Dependencies**:`. Une dépendance qui n'est ni `done-*` ni `archived-*` écarte la task,
     **sauf** si elle figure plus tôt dans la même liste : la task attend alors en file que le worker de sa dépendance
     ait rendu avec une PR ouverte (task en `done-*`).

   Deux tasks ne sont **jamais en vol en même temps** quand elles partagent :
   - un **porteur de contrat** (`dtos-mss`, `sdk`, `interop-cda` dans leurs `**Repos**`) : deux contrats changés en
     parallèle depuis le même `develop` publieraient chacun un paquet ignorant l'autre (`lane.sh claim` code 4 n'est que
     le filet) ;
   - le **plan de contrôle** (`**Repos**: forge`) : elles modifient les mêmes `CLAUDE.md`, playbooks et outils, et
     leurs pushes sur `develop` se télescoperaient.

   La seconde attend en file que la première ait rendu.

3. **Machines** : la liste des VM **se lit dans Orca, jamais dans ce playbook** :

   ```bash
   orca environment list --json | grep -oE '"name": *"forge-[0-9]+"' | grep -oE 'forge-[0-9]+' | sort -t- -k2 -n
   ```

   Sans `--on`, toutes ces VM sont visées. Avec `--on`, seulement celles citées, et une VM citée absente de la liste est
   signalée. **Le rapport de l'étape 4 nomme toutes les VM trouvées** : une VM qui ne reçoit rien y figure avec sa
   raison, jamais en silence.

   > ⚠️ **Corrigé le 2026-12-14.** Ce playbook écrivait la liste en dur (« de `forge-1` à `forge-3` »). forge-4,
   > appairée et provisionnée depuis le 2026-12-13, n'aurait jamais rien reçu. Constaté par l'humain lors d'un contrôle
   > des VM. Une machine ajoutée à Orca est désormais prise d'office.

   Pour chaque VM visée, `orca worktree list --environment forge-N --json` doit répondre et contenir l'espace
   `develop-forge-N` (`/home/forge/HealthPlatform`). Une VM est **écartée**, avec sa raison, si :
   - elle ne répond pas (`remote_runtime_unavailable`, `runtime_timeout`…) ;
   - un worker de pilotage y tourne encore : `orca orchestration worker-list --environment local --json` liste aussi les
     workers finis, et seul un `state` non terminal compte (`succeeded` et `failed` libèrent la VM) ;
   - une task `wip-*` / `review-*` porte `**Couloir**: forge-N` (un cycle y est déjà en vol, lancé à la main).

   Avant toute affectation (test et reprise compris, jamais pour `--etat`), vérifier que
   `orca agent installed --environment forge-N --json` contient l’identifiant exact dans `result.agents[].id`.
   Pour Codex, vérifier aussi `ssh -o BatchMode=yes forge-N '~/.local/bin/codex login status'`.
   Si un contrôle échoue, écarter cette VM et indiquer la cause (agent absent, connexion requise ou
   vérification impossible). Si aucune VM ne convient, ne créer ni item ni run et rendre la liste des tâches en attente.

4. **Plan de répartition** : la file = les tasks retenues, dans l'ordre donné. Chaque VM libre, dans l'ordre numérique
   de l'étape 3, reçoit la première task de la file qui peut partir (étape 2). L'afficher avant de lancer :

   ```
   VM trouvées dans Orca : forge-1, forge-2, forge-3, forge-4
   forge-1 ← task-488   forge-2 ← task-520   forge-3 : libre (file vide)   forge-4 : écartée (ne répond pas)
   en file : task-521 (plan de contrôle, après task-520)
   écartées : task-458 (déjà en wip, couloir forge-1)
   ```

5. **Run** : `orca orchestration run-create --environment local --objective "Pilotage forge {date} — {tasks} agent={agent}"`.
   `--environment local` partout côté coordinateur (`run-create`, `task-list`, `worker-list`) : sinon une variable
   `ORCA_PAIRING_CODE` du shell enverrait la commande à un serveur.

6. **Lancer les workers en une seule commande shell** (ils démarrent ensemble). Le brief porte la task : on remplace
   `{task-id}` dans le brief et on le passe sur l'entrée standard. Remplacer `{agent}` par le choix validé
   à chaque invocation, même dans un nouveau shell. Le troisième argument est l’item du bot s’il existe.

   ```bash
   export MSYS_NO_PATHCONV=1
   launch() {  # launch <vm> <task-id|--test> [item] [--reprendre]
     local agent='{agent}' brief=start title="/start $2 @$1" spec
     local -a options=()
     case "$agent" in claude|codex) ;; *) return 2 ;; esac
     if [[ $2 == --test ]]; then
       brief=status
       title="/status @$1"
     elif [[ ${4:-} == --reprendre ]]; then
       brief=reprise
       title="reprise $2 @$1"
     fi
     if [[ -n ${3:-} ]]; then options+=(--item "$3"); fi
     spec=$(sed "s/{task-id}/$2/g" "Tools/pilot/brief-$brief.md") || return 1
     if [[ $agent == codex ]]; then
       options+=(--model gpt-6.3-astra --effort high)
       spec=$'Lis AGENTS.md et CLAUDE.md en entier. Applique les commandes de forge depuis .claude/commands/, y compris /status. Vérifie les protections selon AGENTS.md.\n'"$spec"
     fi
     orca orchestration worker-start --on "$1" --worktree "name:develop-$1" --agent "$agent" \
       --spec-file - --task-title "$title" "${options[@]}" --json <<< "$spec"
   }
   launch forge-1 task-488 & launch forge-2 task-520 & wait
   ```

   En mode bot, chaque `worker-start` porte aussi `--item {n}`, l'item de sa task : le worker s'y lie seul.

   `--test` : `launch forge-1 --test` sur chaque VM visée en adaptant son nom. Noter par VM l’agent, le `dispatchId` et la task.
   - **Un `worker-start` en échec n'est jamais relancé tel quel** : lire `failedStage`, puis
     `orca skills get orchestration --reference recovery-and-cleanup`.
   - **`blockedReason: agent-interactive-prompt`** : l’agent attend un geste humain sur la VM. C'est souvent
     l'écran de thème d'un premier lancement (forge-2 et forge-3, le 2026-12-12). Le dire à l'humain, avec l'écran
     affiché. Ne jamais répondre à sa place.

7. **Rendre la main.** Ne jamais surveiller (pas de boucle, pas de `check` en script) : Orca réveille le coordinateur.

## Au réveil

- **`worker_done`** : noter le compte rendu (task, PR, question, e2e, durée). La VM est libre :
  - le worker a rendu **code 4** (porteur de contrat pris par un cycle lancé à la main) → la task repasse **en fin de
    file**, une fois au plus ; la seconde fois, elle est écartée et le rapport le dit ;
  - **code 3** (prise par un autre couloir) → écartée, le rapport le dit ;
  - puis la VM reçoit la première task de la file qui peut partir (étape 2, avec l'état à jour : `pull.sh` d'abord),
    par un seul `launch` (étape 6). Si aucune ne peut partir, la VM reste libre.
- **`escalation`** (le worker s'est arrêté sans `worker_done`) : `orca orchestration worker-show --dispatch {id}`.
  `lost` / `unverifiable` → ne rien relancer, le dire ; `exited` → le dire, et relancer seulement si la cause est
  comprise. Une task réservée (`wip-*`, `**Couloir**: forge-N`) par un worker arrêté reste à l'humain : la reprendre
  (`/pilote --reprendre {task-id}`) ou l'annuler. Le coordinateur ne fait ni l'un ni l'autre seul.
  Ne jamais lire ni piloter le terminal d'un worker : `worker-read` pour lire, `send` pour parler.
- **`ask`** (un worker pose une question) : répondre (`orca orchestration reply --id …`) seulement quand `CLAUDE.md`
  ou les playbooks tranchent ; sinon, la remonter à l'humain mot pour mot et attendre sa réponse.
- **File vide et tous les workers rendus** : rapport d'ensemble, puis
  `Tools/notify/notify.sh send "🧭 /pilote {run-id} — {n} task(s), {n_pr} PR, {n_q} question(s)"` (best-effort).

## Mode bot — le coordinateur permanent `pilote-forge`

Le bot Orca `pilote-forge` (décision humaine du 2026-12-14) tient le rôle de coordinateur sans dépendre d'une session
qu'on ferme : la file continue d'avancer quand l'humain ferme Orca. Son `SOUL.md` est versionné dans
`Tools/pilot/soul.md` : il se modifie là, relu par l'humain, puis se recopie dans le bot. Le bot se crée **à la main
dans l'interface d'Orca** : `orca bot create` ne marche que depuis le chat d'un bot existant, et ne fait que proposer
une carte.

Le déroulé ci-dessus ne change pas. S'y ajoutent :

- **Un item par task.** Pour chaque task retenue à l'étape 4 :
  `orca bot item add --title "{task-id} — {titre}" --done-means "PR mergées par l'humain, task archivée" --status planned --json`.
  Au lancement (étape 6), `worker-start … --item {n}` (le worker s'y lie seul), puis
  `orca bot item set {n} --status in-progress`. Une task écartée : `orca bot item cancel {n} --reason "{raison}"`.
- **Au réveil**, le compte rendu du worker va **sur l'item** (`orca bot item comment {n} --text-file {fichier}`), et
  ses PR y sont liées (`orca bot item link {n} {url}`). L'item reste ouvert : la PR attend le merge humain (HAG). Une
  task archivée (après `/merge`) ferme son item : `orca bot item done {n}`, vérifié à chaque réveil et à chaque `--etat`.
- **L'humain est prévenu hors d'Orca** quand un worker l'attend : un `ask` que les règles ne tranchent pas, ou une
  `escalation` `agent-interactive-prompt`, envoie
  `Tools/notify/notify.sh send "🛑 {task-id} @{vm} attend ta réponse dans le chat pilote-forge"`. Jamais le texte
  de la question (Telegram est un service externe). Sans ce message, le worker attendrait tant que l'humain n'ouvre
  pas Orca.
- **La veille des silences** (section suivante) remplace la surveillance : le bot n'est réveillé que par une anomalie.

## `--reprendre {task-id}` — relancer une task arrêtée sur une question

Une task qui a écrit `questions/{task-id}.md` s'est arrêtée (son worker a rendu). Une fois la question tranchée par
l'humain (fichier réécrit avec « Résolu » en tête, poussé), `/pilote --reprendre {task-id}` la relance :

Même relance pour une task renvoyée par une **recette ko** (`/recette`, depuis le 2026-12-15) : elle est repassée en
`wip-*`, sans question, avec un passage « recette humaine » à la fin de son `## Code Review Summary`. Le worker y lit
qu'il doit jouer `/develop {task-id} --reprise`. Et pour une task renvoyée par une recette en **code 4** (conflit avec
la branche d'intégration, task-539) : le passage est une « synchronisation », et le worker joue
`/develop {task-id} --synchro`, la boucle courte qui ne relance pas Sonar quand la fusion est le seul code nouveau.

1. `Tools/repos/pull.sh`, puis contrôles. Tout échec arrête sans rien lancer, avec la raison :
   - le task file est en `wip-*` ou `review-*` (`Tools/tasks/task-file.sh path {task-id} wip review`) ;
   - sa question n'est plus ouverte (absente, ou « Résolu » en tête) ;
   - son `**Couloir**` est une VM `forge-N` appairée et libre (étape 3). **Toujours la VM du couloir** : la réservation,
     le marqueur vert et le cache des voies e2e de la task y sont.
2. **Le dernier worker est connu et son agent vérifié correspond au choix de cette commande**
   (pour Codex, vérifier aussi le modèle `gpt-6.3-astra` et l’effort `high` avant de réutiliser la session)
   (lien `dispatch:` sur son item, `worker-show --dispatch {id}`) : lui écrire, il reprend avec son
   contexte, sur la même VM : `orca orchestration send --to dispatch:{id} --subject "Reprise {task-id}" --body-file {brief}`,
   le brief étant `Tools/pilot/brief-reprise.md` où `{task-id}` est remplacé.
   **Sinon** (agent, modèle ou effort requis différent ou inconnu, task lancée à la main, item absent) : un worker neuf sur la VM
   du couloir, après les contrôles de disponibilité, via `launch forge-N task-468 "{item}" --reprendre`
   (adapter VM et tâche, passer `""` sans item).
3. Commentaire sur l'item, `--status in-progress`. La suite est celle d'un worker ordinaire (« Au réveil »).

Une reprise n'est **jamais** décidée par le bot seul : seul l'humain la demande, par cette commande.

## Veille des silences (mode bot, automation `pilote-point`)

Entre le lancement et le `worker_done`, Telegram signale déjà une question, un échec et une PR prête, et Orca une
`escalation` (worker perdu ou sorti). Il reste un angle mort : un worker **vivant qui n'avance plus**. La veille le
détecte, en séparant la vie du processus (Orca) de la progression du travail (le journal) :

- **Détecteur déterministe**, `Tools/pilot/point.py` (tests : `python -m unittest Tools/pilot/test_point.py`). Il lit
  `origin/develop` après un `git fetch`, sans toucher l'arbre : les tasks `wip-*` / `review-*` d'un couloir VM, et le
  journal `metrics/timings.jsonl`, que chaque couloir pousse à chaque étape.
- **Seuil par étape, mesuré** : le p95 des durées réussies de l'étape (plancher 30 min). Après une étape finie, le
  seuil est celui de l'étape suivante la plus longue (une reprise après `/review --code` compte comme `/develop`).
  Au 2026-12-14 : `/develop` 122 min, `/sonar` 66 min, `/e2e` 34 min, `/review --code` 11 min.
- **Jamais un silence** : une task en attente de l'humain par construction (question ouverte, étape en échec, fin de
  chaîne). Telegram l'a déjà dit.
- **Un silence ne réveille qu'une fois** (état dans `metrics/.state/pilote-point.json`, non versionné).
- **Coût** : le détecteur tourne en precheck, sans agent. Le bot n'est lancé que sur un silence nouveau.

**Création**, une fois, depuis le chat du bot, après `orca automations trigger-options --bot pilote-forge` :

```bash
orca automations create --bot pilote-forge --name pilote-point \
  --trigger "*/15 * * * *" --timezone Europe/Paris \
  --runs-in new --results-to chat \
  --precheck "python Tools/pilot/point.py precheck" --precheck-timeout 120 \
  --prompt "Veille des silences de /pilote : suis la section « Veille des silences » de .claude/commands/pilote.md. Lecture seule. Ne lance jamais orca orchestration check." \
  --enabled
```

`--runs-in new` : chaque veille tourne dans un **chat neuf**, jamais dans celui du coordinateur, dont elle
intercepterait le courrier. « Run now » dans Orca saute le precheck : pour un essai, lancer d'abord
`python Tools/pilot/point.py rapport`.

**Déroulé d'une veille** (le bot est réveillé) :

1. `python Tools/pilot/point.py rapport` : les silences en cours, une ligne chacun.
2. Pour chacun, le worker du couloir (`orca orchestration worker-list --environment local --json`, item de la task) :
   `orca orchestration worker-read --dispatch {id}`, pour dire en une phrase ce qu'il fait (une commande longue, une
   attente, une boucle), sans recopier sa sortie.
3. Commentaire sur l'item, et `Tools/notify/notify.sh send "🐢 {task-id} @{vm} : {étape} silencieux depuis {n} min — {diagnostic court}"`.
4. Message final : les mêmes lignes.

**Interdits** de la veille : `orca orchestration check`, relancer, arrêter ou écrire à un worker, répondre à sa
place, écrire dans le plan de contrôle. Elle constate et prévient ; l'humain décide.

### Événements GitHub (si `trigger-options` les liste)

`github.ci_failed` et `github.pr_merged` sur les dépôts GitHub de la forge (api-mail, api-mcp, client-mobile,
dtos-mss, sdk, interop-cda) réveillent le bot sans attendre : CI rouge d'une PR de task → commentaire sur l'item et
Telegram 🔴 (`/merge` la refusera) ; PR mergée → l'item de sa task est revu (fermé si la task est archivée). Une
règle par dépôt, `--runs-in new`. `client-angular` (Azure DevOps) n'a pas d'événement : la veille et `--etat` le
couvrent. Si `trigger-options` ne les liste pas (connecteur GitHub absent), ne rien créer et le dire.

## Pistes non retenues pour l'instant

- **La file en DAG de Tasks Orca** (`task-create --deps`, `task-list --ready`) : la file survivrait à une perte du
  contexte du bot. Écartée tant que la file vit le temps d'une demande ; à reprendre si des files de plusieurs jours
  apparaissent.
- **Un point d'étape horaire systématique** : du bruit, puisque Telegram signale déjà les moments où l'humain est
  attendu. Seules les anomalies réveillent.

## Rapport

```
/pilote {run-id} — {date} — agent={agent}

task-488 @forge-1 : ✅ PR api-mail #…, dtos-mss #…, client-mobile #…, client-angular !… (awaiting-human-merge) — e2e vert — 2 h 40
task-520 @forge-2 : 🛑 questions/task-520.md — arrêtée à /review --code
task-521 @forge-2 : ✅ … (partie après task-520)
task-458          : ⛔ écartée — déjà en wip (couloir forge-1)

PR prêtes pour ton merge (HAG) : …
Questions qui t'attendent : questions/task-520.md
```

`--etat` : les machines (étape 3), les workers en vol (`worker-list`), et les tasks `wip-*` / `review-*` / `done-*`
par `**Couloir**`.

## Règles

- **Ne lance jamais `/forge`.** Seules les tasks données par l'humain partent, et chacune par `/start`.
- **Ne merge jamais**, n'ouvre aucune PR, n'écrit aucun code, ne pousse rien hors du plan de contrôle.
- **Un worker par VM à la fois** : deux cycles sur la même machine se marcheraient dessus (ports e2e, clones).
- **Pas de polling**, pas de pilotage par le terminal d'un worker.
- **Aucune donnée de santé** dans les messages, le rapport ou la notification.
