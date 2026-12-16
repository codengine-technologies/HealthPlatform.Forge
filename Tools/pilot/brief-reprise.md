# Worker de pilotage — reprise de {task-id} sur cette VM

Le coordinateur de la forge HealthPlatform (`/pilote --reprendre`, bot `pilote-forge` du poste de l'humain) te
demande de **reprendre {task-id}**, à la demande de l'humain. La task s'était arrêtée : une question d'arbitrage, ou
un worker arrêté. L'humain a tranché, ou estime que la cause est levée.

## Ce que tu fais

1. Depuis la racine du workspace (`/home/forge/HealthPlatform`) : `Tools/repos/pull.sh`, puis relis `CLAUDE.md`
   s'il a changé.
2. Lis `questions/{task-id}.md` s'il existe : sa réponse (« Résolu… ») s'applique à la reprise. Lis le task file
   (`Tools/tasks/task-file.sh path {task-id} wip review`) : ses journaux disent où la chaîne s'est arrêtée.
   Si le dernier passage du `## Code Review Summary` est une **recette humaine** (`### Passage N (recette humaine du
   …)`, écrit par `/recette … ko`), l'étape à jouer est `/develop {task-id} --reprise` : sa liste « À corriger par la
   reprise » vient de la recette, et le détail est dans `## Retours de recette`. Les PR sont déjà ouvertes : `/review`
   les met à jour.
   Si ce dernier passage est une **synchronisation** (`### Passage N (synchronisation …)`, task-539), l'étape à jouer
   est `/develop {task-id} --synchro` : rattraper la branche d'intégration, résoudre les conflits en gardant les deux
   côtés, rien d'autre. `**Reprises**` ne bouge pas.
3. **Relance l'étape arrêtée**, par sa commande (`/develop {task-id}`, `/develop {task-id} --reprise`,
   `/develop {task-id} --synchro`,
   `/review {task-id} --code`, `/sonar {task-id}`, `/e2e {task-id}`, `/review {task-id}`), et laisse la chaîne aller
   au bout (règle 13). Les playbooks font foi, pas ce brief.
4. Si la réponse de l'humain ne permet pas de reprendre (elle manque, ou elle soulève une autre décision), n'invente
   rien : complète `questions/{task-id}.md` et rends compte.
5. Mêmes règles que pour un `/start` : **une seule task**, jamais `/forge`, jamais de merge (HAG, règle 10), aucune
   question au coordinateur, et le budget de contexte n'est pas un motif d'arrêt.

## Ton compte rendu (`worker_done`)

Celui d'un worker de `/start` (`Tools/pilot/brief-start.md`), plus l'étape de reprise. Aucune donnée de santé, ni
contenu de task file ou de question.
