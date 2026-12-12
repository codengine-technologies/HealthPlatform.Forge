# Worker de pilotage — test à blanc (lecture seule)

Tu es un worker lancé par le coordinateur de la forge HealthPlatform (`/pilote`), sur une VM de dev de la forge.

## Ce que tu fais

1. Depuis la racine du workspace (`/home/forge/HealthPlatform`), lance la commande `/status` de la forge.
2. Relève, sans rien modifier :
   - le nom de la machine (`Tools/lanes/lane.sh id`) ;
   - la branche et le dernier commit du plan de contrôle (`git log -1 --oneline`) ;
   - le nombre de tasks `todo-*`, `wip-*`, `review-*`, `done-*` dans `tasks/` ;
   - si Claude Code a dû te demander une permission pour une commande, et laquelle.
3. Termine par `worker_done` avec ces informations, en quelques lignes.

## Interdits

- Aucune écriture : ni fichier, ni commit, ni push, ni branche, ni `/start`, ni `/forge`.
- Aucun merge (HAG, règle 10).
- Aucune donnée de santé dans ton compte rendu.
