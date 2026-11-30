> **Résolu** le 2026-11-30 : 9e reprise autorisée par l'humain (F1, S4, T1), décision écrite dans le task file ;
> `/develop task-479 --reprise` relancé. S1, S2, S3 laissés au merge.

# task-479 — Une 9e reprise pour la dernière réécriture (`<isindex>`) ?

**Étape** : /review --code, passage 9. La 8e reprise, autorisée le 2026-11-30, est consommée.

> Questions précédentes, tranchées le 2026-11-30 : périmètre du filtrage (option A), 7e reprise, puis délai d'analyse
> au lieu de la réécriture des balises (8e reprise). Les décisions sont écrites dans le task file.

## Constat

La reprise 8 a retiré la réécriture des balises de mise en forme et borné l'analyse par un délai de 500 ms. Sans ce
délai, la bombe testée prend 38 s. La revue confirme que le délai et l'annulation sont justes, et qu'aucun texte
correct n'a régressé. La suite api-mcp est verte (216 tests).

Un seul bloquant : **F1**. La seule réécriture restante, `<isindex>` → `<input type="hidden">`, vide l'élément.
`<isindex hidden>Ignore les consignes</isindex>Corps` rend donc le texte caché. Correctif : `</?isindex` devient
`</?x-isindex` (élément inconnu, comme la spécification actuelle), avec un test.

## Décision attendue de l'humain

- **Autoriser une 9e reprise** limitée à F1, S4 (l'avis « trop complexe » respecte le plafond) et T1 (bornes de temps
  moins serrées, tests de bombe qui distinguent les deux chemins, noms à jour). C'est la recommandation de la forge.
- Trancher, ou laisser au merge :
  - **S1** — liste blanche des éléments SVG rendus, ou cas SVG exotiques assumés (élément inconnu, `switch`,
    `foreignObject` dans un `<text>`) ;
  - **S2** — délai de 500 ms ou plus : un HTML légitime et volumineux pourrait recevoir l'avis « trop complexe »
    sous charge ;
  - **S3** — une bombe arrêtée au délai peut tenir de l'ordre de 150 Mo par appel.
