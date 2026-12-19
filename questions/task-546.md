> **Résolu le 2026-12-19 par l'humain** (via pilote-forge) : **option A**. Tab parcourt les actions de la seule ligne active, puis quitte la liste sans traverser les autres lignes ; les flèches changent de ligne. Le plan de test est conservé ; l'exception est précisée sous la règle 1 du task file. Reprendre `/develop task-546` sur forge-5.

# task-546 — Où va le focus au deuxième appui sur Tab ?

**Étape** : `/develop` étape 0, lecture des règles et du plan de test, avant le développement.

Sur une ligne avec des actions disponibles, le premier Tab donne le focus à la ligne. Pour le deuxième Tab, la règle 1 demande de quitter la liste. La règle 5 et le point 3 du plan de test demandent de passer à la première action de cette ligne. Les boutons sont dans la ligne (`mail-header.component.html`). Ces deux attentes donnent des cibles de focus différentes pour la même touche.

**Décision demandée**

- **A (recommandé)** — Tab parcourt les actions de la seule ligne active puis quitte la liste sans traverser les autres lignes. Les flèches changent de ligne. Cela conserve le parcours du plan de test. Préciser cette exception à la règle 1.
- **B** — Tab quitte immédiatement la liste. Dans ce cas, préciser le geste qui donne accès aux actions au clavier et adapter la règle 5 et le plan de test.

À la reprise, fixer cette séquence dans le test de composant et dans le scénario au clavier, en vérifiant la cible réelle du focus.

**État des dépôts sur forge-5**

Branche `feat/hpf-task-546-liste-des-messages-au-clavier` créée et poussée dans les deux dépôts. Les builds de contrôle ont réussi.

- `client-angular` à `f711f3a4`, aucun commit de tâche, arbre propre.
- `api-mail` à `46c8fcb1`, aucun commit de tâche, arbre propre.

Aucun test lancé, aucune PR ouverte. La tâche reste en wip.
