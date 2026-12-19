> **Résolu le 2026-12-19 par l'humain** (via pilote-forge) : à l'étape 0 de `/develop` (point 3), les `wip-*` se comptent **par couloir**, comme le pré-flight de `/forge` (`agents/orchestrator.md`) : seules comptent les fiches dont `**Couloir**` est `Tools/lanes/lane.sh id`, plus celles sans `**Couloir**` (couloir du poste). Les `wip-*` des autres VM ne bloquent pas. Reprendre `/develop task-545` sur forge-1.

# task-545 — Périmètre du contrôle des tâches en cours sur les VM

**Étape** : `/develop` — pré-flight, étape 0, point 3, le 19 décembre 2026 sur forge-1.

Le pré-flight de `/start` a réussi. Le point 3 de `agents/develop.md` exige ensuite que la fiche de la tâche soit la seule en cours dans le workspace et ordonne « If multiple `wip-*` files coexist, abort ». Le plan de contrôle synchronisé en contient cinq.

| Couloir | Tâche en cours |
|---|---|
| forge-1 | task-545 |
| forge-2 | task-543 |
| forge-3 | task-549 |
| forge-4 | task-552 |
| forge-5 | task-546 |

`CLAUDE.md` prévoit le travail en parallèle entre couloirs. Le pré-flight de `/forge` dans `agents/orchestrator.md` limite expressément ce décompte au couloir courant. Celui de `/develop` demande l'arrêt sans préciser cette limite.

**Décision demandée** — Peut-on appliquer à l'étape 0 de `/develop` le décompte par couloir pour reprendre task-545 sur forge-1 avec les quatre autres VM en activité ? Je recommande cette option pour conserver la sérialisation sur chaque VM. Une clarification du point 3, à relire sur le poste avant envoi, éviterait que ce cas se reproduise.

**État de reprise** — Réservation conservée en `wip-*`. La branche `fix/hpf-task-545-conversation-une-ligne-par-fil-apres` a été créée et poussée dans les trois dépôts. Les arbres sont propres et identiques à leur branche distante, sans commit applicatif de la tâche.

| Dépôt | HEAD |
|---|---|
| api-mail | 46c8fcb1 |
| client-angular | f711f3a4 |
| client-mobile | 6bae283 |

Les builds du contrôle avant envoi ont porté uniquement sur les bases de départ. Aucune suite de tests ni voie e2e exécutée, aucune preuve réutilisée. Après arbitrage, reprendre à `/develop task-545` sur forge-1.
