> **Résolu le 2026-12-19 par l'humain** — Décision humaine du 19/12/2026 (via pilote-forge) : dérogation tracée sur le budget de production MSS. L'échec de `mss:build:production` (« bundle initial exceeded maximum budget », 1 Mo dans `front/apps/mss/project.json`) est constaté sur la branche d'intégration seule (f711f3a4, 2,36 Mo) : il ne bloque pas la task. On ne le contourne pas : budget inchangé, pas de `--skip`, aucune modification de `project.json`. Le reste de `/lint-angular` doit être vert (lint, build weda2, tests). Le Lint log et la description de la PR client-angular citent l'échec, avec la taille sur la base et sur la branche ; un écart notable de la branche par rapport à la base se signale. Une task séparée corrigera le budget sur la branche d'intégration. Tous les autres contrôles restent dus, dont les deux voies de `/e2e`.

# task-546 — Le build de production de l’application autonome MSS dépasse sa limite

**Étape** : `/lint-angular`, itération 1 du 19/12/2026 sur forge-5. Arrêt avant `/lint-mobile` et `/e2e`.

**Décision demandée**

Le build de weda2 passe. La cible supplémentaire `mss:build:production` échoue sur le poids initial. Le seuil de 1 Mo de `front/apps/mss/project.json` est inchangé. Le dépassement existe déjà sur la base de départ et augmente légèrement sur la branche.

- **A (recommandé)** — Traiter la taille du paquet autonome séparément et autoriser pour task-546 la poursuite vers `/lint-mobile`, avec ce seul échec signalé dans les PR. Conserver les autres contrôles, dont les deux voies de `/e2e`.
- **B** — Garder task-546 en attente jusqu’à correction du budget de production de MSS sur la branche d’intégration, puis reprendre la validation.

### Preuves

Depuis `Client/Angular/front`, base Nx `origin/feature/nova-mss-weda-integration`. Lint des deux projets MSS touchés réussi. Sur les fichiers de la task, ESLint ne trouve aucune erreur ni correction automatique. Les 36 avertissements comprennent 23 fichiers ignorés et 13 avertissements hors lignes ajoutées.

```text
npx nx run-many -t lint --projects=mss-lib,mss-e2e --parallel=3 --output-style=static
 NX   Successfully ran target lint for 2 projects
npx eslint --fix <fichiers de la task>
✖ 36 problems (0 errors, 36 warnings)

npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3
 NX   2 tasks: 1 succeeded, 1 cached, 1 failed
✖ nx run mss:build:production
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.37 MB with a total of 2.37 MB.

npx nx affected -t test --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3 --skipNxCache -- --coverage --reporter=junit --outputFile=vitest-report.xml
 NX   3 tasks: 3 succeeded
```

Contre-épreuve dans une extraction isolée de `f711f3a4` (parent de `ed0c2a20`), avec les mêmes dépendances. weda2 passe également.

```text
npx nx build mss --output-style=static
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.36 MB with a total of 2.36 MB.
```

**Fichiers modifiés par le lint** — Aucun. Le patch avant correction et le diff après correction sont vides. Les branches de développement sont poussées, les arbres propres. Aucune PR ouverte.

---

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
