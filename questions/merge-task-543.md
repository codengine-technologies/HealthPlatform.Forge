# merge-task-543 — Merge refusé : client-angular en conflit avec l'intégration

**Étape** : `/merge task-543 --i-tested`, le 2026-12-19, sur le poste.
**Verdict** : refus, garde 5. La branche est en retard sur l'intégration et la fusion est en conflit. **Aucune PR n'a été
mergée** (règle tout ou rien).

## Contrôles

| Garde | Résultat |
|---|---|
| `--i-tested` | présent |
| Nuit e2e (`merge-check`) | 0 : la nuit du 2026-12-19 est verte |
| api-mail PR #417 | OPEN, `awaiting-human-merge`, CI verte, MERGEABLE / CLEAN. 2 commits de retard sur `develop`, sans conflit |
| client-angular PR 12645 | `pr.sh show` affiche `mergeStatus=succeeded`, mais cet état est **périmé** : il a été calculé avant le merge de task-542 |
| Fusion client-angular (`git merge-tree`) | **conflit** |
| Arbres de travail | propres |

## Le conflit

La branche `feat/hpf-task-543-biologie-anomalies-comptees-une-fois` (client-angular) a 2 commits de retard sur
`origin/feature/nova-mss-weda-integration` :

- `53d8f055` : task-470, pièces jointes et contenus distants ;
- `f711f3a4` : task-542, vue email du poste, mergée le 2026-12-19.

Fichiers en conflit :

- `front/libs/mss/src/features/mail/components/mail-body/mail-body.component.html`
  - task-543 (+2 / −1) masque le badge « N anomalies » de l'onglet Biologie quand cet onglet est ouvert
    (`&& !isShowingBiology`).
  - task-542 a reformaté tout le gabarit (+76 / −22).
- `front/libs/mss/src/ui/biology/biology.component.html`
  - task-543 : +9 / −15.
  - task-542 : +110 / −33, dont l'entrée `patientInHeader`.

C'est du **code**, pas seulement un registre. La fusion doit garder les deux côtés :

- les règles de task-543 (une anomalie comptée une fois) ;
- la nouvelle vue de task-542.

## Ce qu'il faut décider

1. **Synchroniser task-543** (`**Synchronisations**: 1`, `**Reprises**` inchangé). Deux façons de lancer :
   - `/pilote --reprendre task-543` : son couloir est forge-2 ;
   - `/develop task-543 --synchro` sur le poste.
2. **Refaire la recette après la synchronisation** : à recommander. Le code testé ne contenait pas la vue de
   task-542, qui remanie le même affichage de biologie.
