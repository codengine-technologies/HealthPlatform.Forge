> **Résolu le 2026-12-20 par l'humain** — Décision humaine du 20/12/2026 (via pilote-forge), valable pour le lot task-563, task-564, task-565 et task-566 : si `prescription:build:production` échoue sur le budget initial (1 Mo dans `apps/prescription/project.json`), compare sur ta VM ce build sur la branche d'intégration seule (`origin/feature/nova-mss-weda-integration`, copie jetable) et sur ta branche. Si le dépassement est identique : dérogation tracée pour ce seul échec, budget inchangé, aucun contournement ni `--skip` ; le Lint log et la description de la PR client-angular citent l'échec avec la taille sur la base et sur la branche, et renvoient à la correction en cours, task-576 (PR weda2-frontend !12708, non mergée) ; le reste de `/lint-angular` doit être vert, et tous les autres contrôles restent dus, `/e2e` compris. Si ta branche aggrave le dépassement : blocage maintenu, arrête-toi et rends compte. Si task-576 est mergée entre-temps, la synchronisation normale suffit et la dérogation tombe.

# task-563 — Dépassement du budget de production de Prescription

**Étape**: /lint-angular, étape 2, première itération, forge-1

Faut-il attendre l’intégration de task-576 puis reprendre la validation, ou accorder à task-563 une dérogation limitée à cet échec après comparaison avec la branche d’intégration seule ? La dérogation de task-562 ne couvre que cette dernière. Je recommande d’attendre la correction de task-576.

Depuis `Client/Angular/front`, la commande suivante échoue avec le code 1.

```sh
npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3 --output-style=static
```

```text
[ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 395.79 kB with a total of 1.40 MB.
NX   Running target build for 5 projects failed
Failed tasks:
- prescription:build:production
```

Les quatre autres projets passent. Le total initial de Prescription atteint 1,40 Mo, dont 270,54 ko estimés au transfert. Le même dépassement est documenté sur task-562. Je n’ai pas rejoué le build sur une copie de la base seule pour task-563.

Le commit Angular `54b7cea0` est poussé et approuvé en revue anticipée. Le diff contient onze feuilles MSS et les onze retraits dans `front/stylelint.config.mjs`. Aucun fichier modifié par ESLint, patch initial vide, arbre propre et aucun budget modifié.

```text
✖ 11 problems (0 errors, 11 warnings)
```

Ces avertissements indiquent les SCSS ignorés par ESLint. Stylelint les contrôle. Le build weda2 et les 13 cibles de tests de /develop sont verts. Les tests affected avec couverture, le second lint, le socle E2E et la validation finale restent à jouer. La tâche demeure en wip, sans PR.
