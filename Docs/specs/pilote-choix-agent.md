# Choix de l’agent des workers de /pilote

Demande du 19 décembre 2026. Le changement de procédure est à relire avant envoi.

| Commande | Agent attendu sur les VM |
|---|---|
| `/pilote 545` | Claude Code par défaut |
| `/pilote 545 --agent claude` | Claude Code |
| `/pilote 545 --agent codex` | Codex, GPT-6.3 Astra, effort `high` |

Le choix vaut pour tous les workers de la commande, y compris les tâches en file.
Il est indépendant de l’agent du coordinateur. Transmettre le choix à
`orca orchestration worker-start --agent`. Si l’agent demandé est indisponible,
signaler la VM et la cause sans basculer silencieusement sur un autre agent.

## Vérification du 19 décembre 2026

Sur forge-1 à forge-5, le service Orca est actif sous le compte `forge`.
Codex CLI 0.179.0 a été installé sous `~/.local/bin` sur les cinq VM.
`orca agent installed` y détecte Claude et Codex. Sur chacune des VM,
`~/.local/bin/codex login status` a confirmé la connexion à ChatGPT après authentification.

Pour connecter chaque VM, lancer `ssh -t forge-N '~/.local/bin/codex login --device-auth'`
en remplaçant N par le numéro de la VM et suivre les indications dans le navigateur.
Ne pas consigner de code de connexion. Vérifier ensuite `codex login status`.

Le bloc de lancement de `.claude/commands/pilote.md` a été testé avec Orca simulé
pour chaque agent (démarrage, test et reprise avec item) et refuse un agent inconnu.
Le test réel `/pilote --test --agent codex` a réussi sur les cinq VM avec l’ancien effort `low`.
Les cinq catalogues Orca proposent `gpt-6.3-astra` avec `high`. Vérifier en simulation que
chaque lancement Codex transmet `--model gpt-6.3-astra --effort high` et que Claude ne reçoit
aucune de ces options. Un test en lecture seule ne prouve pas les protections
d’écriture et de push, à vérifier séparément selon `AGENTS.md`.
