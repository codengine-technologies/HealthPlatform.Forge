> **Résolu le 2026-12-20** : `/develop task-570 --synchro` (fusion `51e5f0e6`), puis reprise 2 (`c1b44354`, `aria-controls` de la recherche) ; PR !12719 complétée en squash `c77cbb36`.

# /merge task-570 arrêté : conflit avec la branche d'intégration

**Date** : 2026-12-20
**Étape** : `/merge task-570 --i-tested`, fusion de la PR client-angular !12719

## Ce qui s'est passé

- Contrôles passés : nuit e2e du 2026-12-20 verte, PR active, label `awaiting-human-merge`, cible
  `feature/nova-mss-weda-integration`.
- Azure DevOps affiche encore `mergeStatus=succeeded`, calculé avant la fusion de task-569. `git merge-tree` sur
  l'intégration à jour trouve un conflit : la PR n'a **pas** été complétée, rien n'a été fusionné.
- Cause : task-569 (!12717, squash `71953529`), fusionnée juste avant, touche le même bloc de
  `front/libs/mss/src/native-controls.spec.ts`.

## Le conflit

Un seul fichier, `front/libs/mss/src/native-controls.spec.ts`, porte la liste d'attente des gabarits encore en contrôles
natifs. task-569 retire les six gabarits de la recherche et ajoute une entrée motivée pour `mail-search.component.html`
(Du et Au gardent le calendrier natif). task-570 retire les onze gabarits du détail du message et
`medical-html-frame.component.ts`. La résolution attendue garde **les deux côtés** : l'entrée motivée de task-569,
et aucun des gabarits retirés par l'une ou l'autre. Aucun autre fichier n'est en conflit (`git merge-tree`).

## Ce qui reste à décider (humain)

Relancer par un passage de synchronisation, qui n'est pas une reprise :

1. `/develop task-570 --synchro` : fusion d'`origin/feature/nova-mss-weda-integration`, résolution qui garde les deux
   côtés, build et suite complète, push ;
2. `/review task-570 --code` sur la seule résolution, puis la fin de chaîne (lint, e2e avec les scénarios apportés par
   la fusion, validation finale) ;
3. `/merge task-570 --i-tested` de nouveau. La résolution ne touche qu'un test de contrôle des gabarits, sans effet à
   l'écran : la recette déjà faite reste valable.

task-571 aura le même conflit sur le même fichier, après la fusion de task-570.
