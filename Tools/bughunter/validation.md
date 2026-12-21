## Protocole V2 de fiabilité fonctionnelle

La règle d'un seul constat reste applicable. Un test ajouté ne change jamais de cible ou d'assertion en cours de campagne. Pour un Fact xUnit, placer les vérifications des préconditions et un contrôle négatif pertinent avant l'assertion métier. Chaque assertion occupe sa propre ligne. Terminer par l'assertion métier. Indiquer son message xUnit complet dans candidate.assertion, sans pile d'appels. Aucune sortie inventée. Laisser le verdict plausible si le montage a échoué. Joindre le test tel qu'exécuté. Seul le coordinateur peut appliquer une réparation bornée.

Dans BH_RESULT, un essai isolé réellement exécuté peut porter experiment égal à isolated et observed avec le résultat synthétique observé. Pour un écart strictement cosmétique, utiliser la gravité mineur du format audit et cosmetic égal à true. Ne jamais présenter une simulation comme un parcours validé.

En mode review, vérifier aussi la cohérence des deux rejeux, les préconditions, le contrôle négatif, le montage avant et après correction et la gravité. Rendre approved vrai uniquement si l'ensemble des vérifications et celles du protocole initial réussissent. Cet avis ne décide ni de la conformité santé ni de la publication.
