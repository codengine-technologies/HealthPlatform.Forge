Résolu — A (décision humaine du 2026-12-15)

> L'humain autorise une reprise 4 pour corriger B7 et B8, chaque correctif vu rouge, avant un nouveau passage en
> revue. Si l'estimation passe une quatrième fois sous la pile réelle, la chaîne s'arrête de nouveau.

# task-470 — Arbitrage : estimation de profondeur, troisième retour (règle 13)

**Étape** : `/review task-470 --code`, passage 4, après la reprise 3.
**Couloir** : forge-3. **Reprises** : 3 sur 5.
**État** : la task est en `wip-`. Rien n'a été mergé et aucune PR n'est ouverte.

## Pourquoi la chaîne s'arrête

Pour éviter qu'un HTML très imbriqué ne bloque l'analyseur, la forge estime en amont la profondeur
d'imbrication. Cette estimation doit toujours être supérieure ou égale à la profondeur réelle.

Le défaut « l'estimation passe sous la profondeur réelle » apparaît pour la troisième fois :
- **B1** au passage 1 ;
- **B1, en récidive**, au passage 2 ;
- **B7** au passage 4.

B7 a été introduit par la reprise 3. Elle corrigeait un faux positif : un tableau qui laisse une mise en forme
ouverte dans chaque cellule était servi en texte. La règle 13 arrête la chaîne au troisième retour d'un même
constat.

## Ce qui est déjà vrai sur `f7508d16`

- Le coût est **borné quoi qu'il arrive**. Un délai de 2 s couvre l'analyse et le parcours de l'arbre, puis le
  contenu est rendu en texte (`<pre>`). Les formes de B7 sont donc servies en texte au bout d'environ 2 s, et
  jamais au-delà.
- B5 est corrigé : les commentaires en masse sont lus en temps linéaire.
- B6 est corrigé pour le parcours de l'arbre. Il reste un défaut, B8, ci-dessous.
- La revue n'a trouvé aucune régression de sécurité ni de rendu (45 vecteurs XSS, 4 000 entrées comparées à
  l'ancien code).

## Les deux constats ouverts

1. **B7** : sur certaines formes, l'estimation passe sous la profondeur réelle :
   - une cellule de tableau fermée par-dessus un `object` ;
   - une balise `<td>` à l'intérieur d'un `svg`.

   Le correctif est identifié et court : vider la liste de mise en forme une seule fois par fermeture, et ne poser
   aucun marqueur dans `svg` ou `math`.
2. **B8** : un élément qui porte des centaines de milliers d'attributs coûte de 40 à 60 s, hors délai, dans les
   deux modes. Le défaut existe déjà sur `develop`. Le correctif est identifié : écrire la balise à partir des seuls
   attributs gardés, sans modifier l'arbre.

## Décision demandée

- **A — autoriser une reprise 4** (recommandé). La forge corrige B7 et B8, chaque correctif vu rouge, puis repasse
  en revue. Si l'estimation repasse une quatrième fois sous la pile réelle, la chaîne s'arrête de nouveau.
- **B — simplifier l'estimateur.** On retire la gestion des marqueurs ajoutée par la reprise 3 : on revient au
  comportement prudent de `9e5ca5d3`, qui sur-estime sans jamais sous-estimer. On accepte le faux positif : un
  tableau de plusieurs centaines de lignes, avec une mise en forme distincte laissée ouverte dans chaque cellule,
  est servi en texte. B8 est corrigé dans la même reprise.
- **C — accepter l'état actuel**, en laissant le délai de 2 s seul garant du coût. B7 est alors noté comme une
  limite connue, et B8 est corrigé ou reporté à une autre task.

Pour relancer après la décision : `/pilote --reprendre task-470`, ou `/develop task-470 --reprise`, en indiquant
l'option retenue dans le task file.
