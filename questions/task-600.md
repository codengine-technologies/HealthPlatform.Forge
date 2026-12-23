**Résolu (2026-12-23, décision humaine) : option 1.** Les deux tests `mss-lib` sont corrigés sur la branche d'intégration `feature/nova-mss-weda-integration` (commit `e0909e7b`, diff relu par l'humain avant push : nom du jeton à la place de `#151b6c` dans le commentaire de `chat-bubble.component.scss`, `[ariaLabel]` sur l'entrée « Bio à acquitter » de `mail-list` ; suite `mss-lib` 2963 verts). Reprendre `/review task-600` : synchroniser avec l'intégration, rejouer build + tests, puis ouvrir les PR.

# task-600 — /review (validation finale) : suite client-angular rouge après fusion de la branche d'intégration

**Étape** : `/review task-600` (validation finale), étape 3 (build + tests) après la synchronisation de l'étape 8.
**Couloir** : forge-5 — 2026-12-23
**Nature** : rouge **préexistant sur la branche d'intégration** `feature/nova-mss-weda-integration`, hors du code de la task. Le playbook interdit d'ouvrir la PR sur une suite rouge, même rouge sur la branche d'intégration : décision humaine.

## Ce qui est vert
- Revue anticipée APPROVED (passage 2), `/sonar` Quality Gate OK (0 issue new code), `/mutation` mesurée, lint Angular 0 erreur, `/e2e` **vert** (socle + E2E-DETAIL-009, parité verte).
- api-mail : `origin/develop` fusionné (commit `ecb60457`, poussé), build + suite complète verts (domain 389, infra 765, api 1 551, application 5 023, intégration 1 727).
- client-angular avant fusion (`42898899`, poussé) : build + suite complète verts (marqueur vert de /develop).

## Ce qui est rouge
Après `git merge origin/feature/nova-mss-weda-integration` (5 commits : `9997c95e`, `894d4510`, `4bcf114a`, `ebb0ff4a`, `9ebb7631`), `npm test` échoue sur `mss-lib` :

| Test | Message | Fichier en cause | Introduit par |
|---|---|---|---|
| `src/design-tokens.spec.ts` › refuse les couleurs hexadécimales et rgba dans les feuilles SCSS | `chat-bubble.component.scss:63 #151b6c` | `features/mail/components/mail-conversation/chat-bubble.component.scss` | `4bcf114a` (intégration) |
| `src/features/mail/mail-button-names.spec.ts` › les commandes sans texte fixe ont un nom accessible explicite | `mail-list showPendingBiology()` | `features/mail/components/mail-list/` | `9ebb7631` (intégration) |

**Preuve que la task n'y est pour rien** : les mêmes deux specs, jouées seules sur `origin/feature/nova-mss-weda-integration` (`9ebb7631`, copie `git worktree` jetable, sans le code de task-600) : **2 rouges sur 15**, mêmes messages. Les fichiers en cause et les deux specs sont identiques entre la branche d'intégration et la branche fusionnée ; task-600 ne les touche pas.

La fusion Angular **n'a pas été poussée** : la branche client-angular a été remise sur `42898899` (`git reset --keep`), l'état poussé et vert. Aucune PR ouverte. Task laissée en `wip-`.

## Décision attendue (l'une des trois)
1. **Corriger d'abord la branche d'intégration** (task à part : remplacer `#151b6c` par un jeton du design system dans `chat-bubble.component.scss`, et donner un `aria-label` à la commande `showPendingBiology()` de `mail-list`), puis relancer `/review task-600` (`/pilote --reprendre task-600`).
2. **Autoriser task-600 à porter ces deux correctifs** (hors périmètre, règle 6), puis `/develop task-600 --reprise`.
3. **Ouvrir les PR malgré ce rouge préexistant**, par décision écrite de votre part : relancer `/review task-600` avec cette décision dans le task file.

Recommandation de la forge : 1. Le défaut vient de la branche d'intégration, et il fera rougir toute PR client-angular synchronisée jusqu'à sa correction.
