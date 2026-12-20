> **Résolu le 2026-12-20** : `/develop task-564 --synchro` (fusion `8a92a040`, résolution relue APPROVED, suite et e2e verts). PR !12710 de nouveau fusionnable : relancer `/merge task-564 --i-tested`.

# /merge task-564 arrêté : conflit avec la branche d'intégration

**Date** : 2026-12-20
**Étape** : `/merge task-564 --i-tested`, fusion de la PR client-angular !12710

## Ce qui s'est passé

- Contrôles passés : nuit e2e du 2026-12-20 verte, PR active, label `awaiting-human-merge`, cible
  `feature/nova-mss-weda-integration`.
- `Tools/azdo/pr.sh complete 12710` a été refusé par Azure DevOps : la PR est restée `active`, `mergeStatus=conflicts`.
  Aucune auto-complétion n'est posée : rien ne fusionnera seul.
- Cause : task-563 (!12712, squash `37816018`), fusionnée juste avant, touche le même bloc de
  `front/stylelint.config.mjs`.

## Le conflit

Un seul fichier, `front/stylelint.config.mjs`, liste `mssPendingMeasures`. task-563 et task-564 en retirent chacune
des lignes différentes (les feuilles de style qu'elles ont mises aux mesures de la charte). La résolution attendue
garde **les deux retraits**. Aucun autre fichier n'est en conflit (`git merge-tree`).

## Ce qui reste à décider (humain)

Relancer par un passage de synchronisation, qui n'est pas une reprise :

1. `/develop task-564 --synchro` : fusion d'`origin/feature/nova-mss-weda-integration`, résolution qui garde les deux
   retraits, build et suite complète, push ;
2. `/review task-564 --code` sur la seule résolution ;
3. `/merge task-564 --i-tested` de nouveau. La résolution ne change que la configuration de stylelint, sans effet à
   l'exécution.

La task reste en `done-`, sa PR reste ouverte.
