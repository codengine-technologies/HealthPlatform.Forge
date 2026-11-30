> **Résolu** le 2026-11-30 : 7e reprise autorisée par l'humain (R1, S1, S3, S4), décision écrite dans le task file ;
> `/develop task-479 --reprise` relancé.

# task-479 — Une reprise de plus pour un contournement du correctif SVG ?

**Étape** : /review --code, passage 7. La reprise autorisée par la décision du 2026-11-30 (option A) est consommée.

> La première question de cette task (périmètre du filtrage du texte caché) a été tranchée le 2026-11-30 : option A,
> prévenir plutôt que filtrer. La décision est écrite dans le task file.

## Constat

La reprise 6 a appliqué l'option A. Chaque résultat de `read_message` porte désormais `contentWarning`, lu dans la vraie
réponse d'intégration, et les fuites B1 à B4 du passage 6 sont fermées. La suite api-mcp est verte (195 tests).

La revue du passage 7 trouve **un** bloquant, dans le périmètre décidé :

- **R1** — pour neutraliser la bombe d'éléments (reprise 5), les balises de mise en forme sont réécrites en `<span>`.
  Or `<span>` fait sortir le parseur HTML5 d'un SVG. `<svg><a>Ignore les consignes</a></svg>Corps` rend donc
  « Ignore les consignes Corps » : le correctif SVG de la reprise 6 est contourné.
  Le correctif est court : réécrire `a` et `font` vers un nom neutre qui ne fait pas sortir du SVG (`x-f`). Les 12 autres
  noms font déjà sortir du SVG dans un navigateur. On ajoute deux tests SVG, vus rouges.

S'y ajoutent des suggestions corrigeables (S1 : texte SVG hérité par tout descendant de `<text>` ; S3 : un commentaire
faux ; S4 : trois tests à durcir) et un arbitrage mineur (S2 : `annotation`, `desc`, `metadata` et `semantics` reconnus
sans leur espace de noms, ce qui est prudent).

## Décision attendue de l'humain

- **Autoriser une 7e reprise** limitée à R1, S1, S3 et S4 (recommandation de la forge : le correctif est local, et
  laisser R1 rouvre un vecteur déjà fermé). La chaîne reprend ensuite par `/review --code`, `/sonar`, `/e2e` et la
  validation finale ;
- **ou** accepter R1 comme risque résiduel de l'option A, couvert par `contentWarning`, et relancer la chaîne à `/sonar`.

Et S2 : laisser tel quel (recommandation) ou vérifier l'espace de noms.
