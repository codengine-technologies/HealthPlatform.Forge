# /pilote — Piloter les couloirs de la forge depuis une seule session (Orca)

Usage :
- `/pilote` — un run `/forge` sur chaque VM de la forge disponible (`forge-1` à `forge-3`).
- `/pilote forge-1 forge-3` — sur ces VM seulement.
- `/pilote --test [forge-N …]` — test à blanc : `/status` en lecture seule sur chaque VM (aucune écriture).
- `/pilote --etat` — l'état des couloirs et des workers, sans rien lancer.

Purpose : la session Orca du poste devient le **coordinateur** des couloirs (décision humaine du 2026-12-12). Elle
lance un **worker Orca** par VM, qui joue un run `/forge` complet, puis Orca la **réveille** quand un worker rend
compte. Elle relance, signale, et fait le rapport d'ensemble. Elle n'écrit aucun code et ne merge jamais.

> **Ce qui ne change pas.** `Tools/lanes/lane.sh claim` reste le **seul arbitre** des tasks : le coordinateur ne dit
> pas à une VM quelle task prendre, il lui dit « lance `/forge` », et les VM se partagent le backlog comme avant. Le
> HAG (règle 10) reste la seule barrière humaine : `/merge` est ton geste.

## Conditions

- **Une session Orca du poste** (`ORCA_AGENT_SESSION_ID` défini, `CLAUDE_CODE_ENTRYPOINT=orca`). Ailleurs, s'arrêter :
  Orca ne saurait pas qui réveiller.
- **Jamais `/forge` sur le poste depuis Orca** : sous Orca Windows, les hooks du projet ne tournent pas (mémoire
  `orca-hooks-projet-non-executes`). Le coordinateur ne fait que piloter ; le code s'écrit sur les VM, où les hooks
  tournent.
- Guide d'Orca de la version installée : `orca skills get orchestration` (et `--reference placement-and-remote`).

## Étapes

1. **Plan de contrôle à jour** : `Tools/repos/pull.sh` (lecture du backlog). Compter les `tasks/todo-task-*.md`.
   Aucun → « rien à faire », sauf `--test` et `--etat`.

2. **Machines** (`orca host list --json`, lignes `kind: environment`) : pour chaque VM `forge-N` demandée,
   `orca worktree list --environment forge-N --json` doit répondre et contenir l'espace `develop-forge-N`
   (`/home/forge/HealthPlatform`). Une VM est **écartée**, avec sa raison, si :
   - elle ne répond pas (`remote_runtime_unavailable`, `runtime_timeout`…) ;
   - un worker de pilotage y tourne encore (`orca orchestration worker-list --environment local --json`) ;
   - une task `wip-*` / `review-*` porte `**Couloir**: forge-N` (un run y est déjà en vol, lancé à la main).

3. **Run** : `orca orchestration run-create --environment local --objective "Pilotage forge {date} — {VM}"`.
   `--environment local` partout côté coordinateur (`run-create`, `task-list`, `worker-list`) : sinon une variable
   `ORCA_PAIRING_CODE` du shell enverrait la commande à un serveur.

4. **Lancer les workers en une seule commande shell** (ils démarrent ensemble) :

   ```bash
   for vm in {VM retenues}; do
     orca orchestration worker-start --on "$vm" --worktree "name:develop-$vm" --agent claude \
       --spec-file Tools/pilot/brief-forge.md --task-title "/forge $vm" --json &
   done; wait
   ```

   `--test` : `Tools/pilot/brief-status.md` au lieu de `brief-forge.md`. Noter le `dispatchId` de chaque VM.
   **Un `worker-start` en échec n'est jamais relancé tel quel** : lire `failedStage`, puis
   `orca skills get orchestration --reference recovery-and-cleanup`.

5. **Rendre la main.** Ne jamais surveiller (pas de boucle, pas de `check` en script) : Orca réveille le coordinateur.

## Au réveil

- **`worker_done`** : noter le compte rendu de la VM (tasks, PR, questions, lot, durée). Puis :
  - s'il reste des `todo-*` et que des tasks ont été sautées en code 4 (porteur de contrat occupé ailleurs) ou
    réservées puis libérées, et que **toutes** les autres VM ont rendu, relancer un worker sur une VM libre
    (étape 4, une VM) — **3 lancements au plus par VM et par `/pilote`** ;
  - sinon, rien : la VM a fini.
- **`escalation`** (le worker s'est arrêté sans `worker_done`) : `orca orchestration worker-show --dispatch {id}`.
  `lost` / `unverifiable` → ne rien relancer, le dire ; `exited` → le dire, et relancer seulement si la cause est
  comprise. Ne jamais lire ni piloter le terminal d'un worker : `worker-read` pour lire, `send` pour parler.
- **`ask`** (un worker pose une question) : répondre (`orca orchestration reply --id …`) seulement quand `CLAUDE.md`
  ou les playbooks tranchent ; sinon, la remonter à l'humain mot pour mot et attendre sa réponse.
- **Tous les workers ont rendu** : rapport d'ensemble, puis
  `Tools/notify/notify.sh send "🧭 /pilote {run-id} — {n} VM, {n_pr} PR, {n_q} question(s)"` (best-effort).

## Rapport

```
/pilote {run-id} — {date}

forge-1 : ✅ 3 tasks — task-520 PR #… (awaiting-human-merge), task-521 🛑 questions/task-521.md, task-523 ⤍ code 4
          lot e2e vert (forge/staging-…) — 2 h 10 min
forge-2 : ✅ …
forge-3 : ⛔ écartée — un run en vol (task-517, wip)

PR prêtes pour ton merge (HAG) : …
Questions qui t'attendent : questions/task-521.md
Backlog restant : N todo-* (raison)
```

`--etat` : seulement les machines (étape 2), les workers en vol (`worker-list`), et les tasks `wip-*` / `review-*` /
`done-*` par `**Couloir**`.

## Règles

- **Ne merge jamais**, n'ouvre aucune PR, n'écrit aucun code, ne pousse rien hors du plan de contrôle.
- **Un worker par VM à la fois.** Deux runs `/forge` sur la même machine se marcheraient dessus (ports e2e, clones).
- **Pas de polling**, pas de pilotage par le terminal d'un worker.
- **Aucune donnée de santé** dans les messages, le rapport ou la notification.
