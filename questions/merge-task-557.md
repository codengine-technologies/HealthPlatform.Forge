Résolu le 2026-12-20 : synchronisation 1 sur le poste (décision humaine), puis PR 12698 mergée (`253f6f42`).

# merge-task-557 — PR client-angular 12698 en conflit avec la branche d'intégration

**Étape** : `/merge task-557 --i-tested` (2026-12-20), sur le poste.
**Arrêt avant toute complétion** : `git merge-tree` (fusion simulée de `origin/feat/hpf-task-557-…` dans
`origin/feature/nova-mss-weda-integration`) rend un conflit. Azure DevOps affiche encore `mergeStatus=succeeded`, statut
calculé avant les merges de task-550 et task-551. Rien n'est mergé ; la PR, sa branche et son label sont intacts. La
task reste en `done-`.

## Cause

Même cause que task-551 : `front/libs/mss/src/design-tokens.spec.ts`, la liste d'attente du test « Jetons définis du
design system ». Chaque lot d'E029 y retire ses propres fichiers ; task-550 et task-551, mergées aujourd'hui, ont
retiré les leurs. Résolution attendue : garder les retraits de tous les lots, prouvée par le build et la suite.

## État des autres lots d'E029 en attente de merge (fusion simulée, 2026-12-20)

- task-558 (#12699) : même conflit ;
- task-559 (#12703), task-560 (#12702) : fusion propre aujourd'hui, mais chaque merge d'un lot peut remettre les
  autres en conflit sur cette même liste.

## Décision humaine attendue

`/develop task-557 --synchro` (sur le poste, comme task-551), puis `/merge task-557 --i-tested`.
