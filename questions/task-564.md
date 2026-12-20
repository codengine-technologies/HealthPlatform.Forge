> **Résolu le 2026-12-20 par l'humain** — Décision humaine du 20/12/2026 (via pilote-forge), valable pour le lot task-563, task-564, task-565 et task-566 : si `prescription:build:production` échoue sur le budget initial (1 Mo dans `apps/prescription/project.json`), compare sur ta VM ce build sur la branche d'intégration seule (`origin/feature/nova-mss-weda-integration`, copie jetable) et sur ta branche. Si le dépassement est identique : dérogation tracée pour ce seul échec, budget inchangé, aucun contournement ni `--skip` ; le Lint log et la description de la PR client-angular citent l'échec avec la taille sur la base et sur la branche, et renvoient à la correction en cours, task-576 (PR weda2-frontend !12708, non mergée) ; le reste de `/lint-angular` doit être vert, et tous les autres contrôles restent dus, `/e2e` compris. Si ta branche aggrave le dépassement : blocage maintenu, arrête-toi et rends compte. Si task-576 est mergée entre-temps, la synchronisation normale suffit et la dérogation tombe.

# task-564 — Dépassement du budget de production de prescription

Étape `/lint-angular`, mode A, itération 1, forge-2 le 20 décembre 2026.

## Décision demandée

Faut-il attendre l’intégration de task-576 ou autoriser une dérogation pour ce seul échec de task-564 si une comparaison sur cette VM confirme que la branche ne l’aggrave pas ?

Je recommande d’attendre la correction de task-576 puis de synchroniser et de reprendre les contrôles. La décision sur task-562 concernait uniquement son propre cycle. Aucun plafond ni périmètre n’a été modifié.

## Constat

Depuis `Client/Angular/front`, le build suivant sort en 1.

```text
npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3 --output-style=static
> nx run prescription:build:production
                    | Initial total |   1.40 MB |               270.54 kB
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 395.79 kB with a total of 1.40 MB.
 NX   Running target build for 5 projects failed
Failed tasks:
- prescription:build:production
```

Les builds weda2, dmp et ins sont verts depuis le cache. Le build mss a réussi sur cette exécution. Le lint des trois projets MSS donne 0 erreur et 109 avertissements hors diff. ESLint ne traite pas les 15 feuilles SCSS, vérifiées par Stylelint. La correction automatique sur le fichier de configuration ne produit aucune sortie ni modification. Le patch avant correction et le diff après sont vides.

## État du cycle

Seul client-angular a changé. La branche `feat/hpf-task-564-mesures-de-la-charte-lot-3-detail-du` est poussée à `e80d3f7f`, base `f8779f84`, avec 15 feuilles du lot et `front/stylelint.config.mjs`. Aucun fichier modifié depuis ce commit. Le build weda2, npm test (13 cibles, 9 en cache), Stylelint et la revue anticipée ont réussi. Les tests affectés avec couverture, le second lint, le socle E2E, la validation finale, la PR et la documentation restent à faire. La tâche reste en wip.
