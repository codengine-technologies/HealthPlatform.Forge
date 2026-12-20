Résolu le 2026-12-20 : synchronisation 1 sur le poste (décision humaine), puis PR 12701 mergée (`f15554ef`).

# merge-task-551 — PR client-angular 12701 en conflit avec la branche d'intégration

**Étape** : `/merge task-551 --i-tested` (2026-12-20), sur le poste.
**Arrêt** : `Tools/azdo/pr.sh complete 12701` → Azure DevOps laisse la PR `active`, `mergeStatus=conflicts`. Rien n'est
mergé ; la PR, sa branche et son label `awaiting-human-merge` sont intacts. La task reste en `done-`.

## Cause

task-550 (même EPIC E029, lot 2) vient d'être mergée dans `feature/nova-mss-weda-integration` (`0a787292`). Les deux
tasks ont retiré leurs propres fichiers de la **liste d'attente** du test « Jetons définis du design system » :

- un seul fichier en conflit : `front/libs/mss/src/design-tokens.spec.ts` (deux blocs) ;
- côté intégration (task-550) : restent les entrées que task-551 a retirées (`biology-ack-*`, `mail-attachment`,
  `mail-body`, `mail-detail`, `mail-folder-item`, `mail-read-only-view`, `mail-ring-panel`, `mail-side-panel`,
  `mail-summary`, `mail-tag`, `medical-html-frame`, `ui/mail-summary`) ;
- côté task-551 : restent celles que task-550 a retirées (`ai-chat-panel`, `duplicate-cleanup-dialog`,
  `mail-assignee-picker`, `mail-compose`, `mail-list`, `manual-attachment-panel`, `patient-attachment-dialog`,
  `mail-pending-delete.service`, `mail-state.service`, `ui/html-editor`).

Résolution probable : **retirer les deux côtés** des deux blocs (chaque task a corrigé ses fichiers), puis rejouer le
test pour le prouver. À confirmer par le build et la suite, pas à la main.

## Décision humaine attendue

Rattraper la branche d'intégration n'est pas une reprise (CLAUDE.md, « Revue anticipée », point 5) : un passage
`/develop task-551 --synchro` (fusion, résolution, build + suite, `/review --code` sur la seule résolution) ;
compteur `**Synchronisations**: 1`, `**Reprises**` inchangé. Puis une nouvelle recette si tu le juges utile, et
`/merge task-551 --i-tested`.

- sur le poste (précédent : synchronisation 1 de task-543, 2026-12-19) ;
- ou sur forge-3, le couloir de la task, par `/pilote --reprendre task-551`.
