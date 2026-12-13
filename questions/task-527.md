# Résolu — task-527 — /start bloqué sur le poste Orca

> **Résolu le 2026-12-13** : l'humain a relancé `/start 527` lui-même, depuis VS Code sur le poste (hooks du projet
> actifs, contrairement à Orca). Précédent suivi : task-525, task-347, task-433, task-484 — la partie `forge` se fait
> dans la session, sur `develop` du plan de contrôle, sans branche, et l'humain relit le diff avant le push (règle 5,
> règle d'or 7). La dépendance task-525 est archivée (mergée le 2026-12-13) : l'état `archived` suit `done`, la
> dépendance est satisfaite. Pas de `/pilote` pour cette task.

## Question d'origine

Le 2026-12-13, le pré-flight et la synchronisation ont réussi. La tâche 525 est fusionnée et archivée. La recherche
stricte de son fichier en état done échoue à l'étape 2 de /start.

La 527 vise uniquement le plan de contrôle forge. La procédure /start ne prévoit pas de branche applicative pour cette
clé, et le poste Orca Windows interdit le développement local. Aucune réservation ni branche créée.

Faut-il lancer /pilote 527 sur une VM avec les hooks actifs, en tenant compte de la dépendance archivée et du
traitement spécifique du plan de contrôle ? Toute modification de la chaîne reste soumise à relecture humaine avant
envoi.
