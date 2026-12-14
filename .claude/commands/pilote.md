# /pilote — Répartir des tasks choisies sur les VM de la forge, depuis une seule session (Orca)

Usage :
- `/pilote 488 520 521` — chaque task listée est démarrée par un `/start` sur une VM libre (toutes les VM `forge-N`
  appairées à Orca, étape 3), une task par VM. Les tasks en surnombre attendent en file et partent dès qu'une VM se libère.
- `/pilote 488 520 --on forge-1 forge-3` — seulement sur ces VM.
- `/pilote --test [forge-N …]` — test à blanc : `/status` en lecture seule sur chaque VM (aucune écriture).
- `/pilote --etat` — l'état des VM, des workers et des tasks en vol, sans rien lancer.

Les identifiants s'écrivent `488` ou `task-488`. **Sans task, `/pilote` ne lance rien** : il affiche l'usage.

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

- **Une session Orca du poste** (`ORCA_AGENT_SESSION_ID` défini, `CLAUDE_CODE_ENTRYPOINT=orca`). Ailleurs, s'arrêter :
  Orca ne saurait pas qui réveiller.
- **Rien ne se code sur le poste depuis Orca** : sous Orca Windows, les hooks du projet ne tournent pas (mémoire
  `orca-hooks-projet-non-executes`). Le code s'écrit sur les VM, où les hooks tournent.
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

4. **Plan de répartition** : la file = les tasks retenues, dans l'ordre donné. Chaque VM libre, dans l'ordre numérique
   de l'étape 3, reçoit la première task de la file qui peut partir (étape 2). L'afficher avant de lancer :

   ```
   VM trouvées dans Orca : forge-1, forge-2, forge-3, forge-4
   forge-1 ← task-488   forge-2 ← task-520   forge-3 : libre (file vide)   forge-4 : écartée (ne répond pas)
   en file : task-521 (plan de contrôle, après task-520)
   écartées : task-458 (déjà en wip, couloir forge-1)
   ```

5. **Run** : `orca orchestration run-create --environment local --objective "Pilotage forge {date} — {tasks}"`.
   `--environment local` partout côté coordinateur (`run-create`, `task-list`, `worker-list`) : sinon une variable
   `ORCA_PAIRING_CODE` du shell enverrait la commande à un serveur.

6. **Lancer les workers en une seule commande shell** (ils démarrent ensemble). Le brief porte la task : on remplace
   `{task-id}` dans `Tools/pilot/brief-start.md` et on le passe sur l'entrée standard :

   ```bash
   export MSYS_NO_PATHCONV=1
   launch() {  # launch <vm> <task-id>
     sed "s/{task-id}/$2/g" Tools/pilot/brief-start.md \
       | orca orchestration worker-start --on "$1" --worktree "name:develop-$1" --agent claude \
           --spec-file - --task-title "/start $2 @$1" --json
   }
   launch forge-1 task-488 & launch forge-2 task-520 & wait
   ```

   `--test` : `--spec-file Tools/pilot/brief-status.md` sur chaque VM visée. Noter, par VM, le `dispatchId` et la task.
   - **Un `worker-start` en échec n'est jamais relancé tel quel** : lire `failedStage`, puis
     `orca skills get orchestration --reference recovery-and-cleanup`.
   - **`blockedReason: agent-interactive-prompt`** : Claude Code attend un geste humain sur la VM. C'est souvent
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
  (`/develop`) ou l'annuler. Le coordinateur ne fait ni l'un ni l'autre seul.
  Ne jamais lire ni piloter le terminal d'un worker : `worker-read` pour lire, `send` pour parler.
- **`ask`** (un worker pose une question) : répondre (`orca orchestration reply --id …`) seulement quand `CLAUDE.md`
  ou les playbooks tranchent ; sinon, la remonter à l'humain mot pour mot et attendre sa réponse.
- **File vide et tous les workers rendus** : rapport d'ensemble, puis
  `Tools/notify/notify.sh send "🧭 /pilote {run-id} — {n} task(s), {n_pr} PR, {n_q} question(s)"` (best-effort).

## Rapport

```
/pilote {run-id} — {date}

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
