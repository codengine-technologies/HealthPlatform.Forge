> **Résolu le 13 décembre 2026** — Branche resynchronisée et revalidée sur `1ef1d508`, PR #397 mergée sur `953b91f3`, CI verte et tâche archivée. Le contrôle de retard par ascendance Git a permis de détecter le décalage malgré le statut CLEAN.

# merge-task-522 — Garde 5 bloquée par un commit de retard

Le 13 décembre 2026, l’humain a validé la task avec `/merge task-522 --i-tested`. La garde 1 est levée. La [PR api-mail #397](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/397) reste ouverte avec le label `awaiting-human-merge`. Aucun merge, aucune suppression de branche, aucun archivage.

## Contrôles effectués

- La nuit E2E du 13 décembre a donné « outillage ». Aucune nuit complète publiée. Ce résultat ne bloque pas le merge.
- GitHub indique `MERGEABLE` et `CLEAN`. Aucune demande de changement. Le [build de la PR](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/48982863930) a réussi, la publication a été ignorée. L’arbre de travail api-mail est propre.
- La branche `feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock` pointe sur `23d3c8b2`. Il lui manque `5e7d2a2b` ([PR #398](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/398), task-525), présent sur `origin/develop`.
- GitHub Compare indique `behind_by=1` et `ahead_by=1`. Les références locales correspondent aux SHA distants. `git merge-base --is-ancestor origin/develop origin/feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock` renvoie 1.

## Reprise

Synchroniser la branche de la PR avec `origin/develop` par fusion, sans rebase, selon l’étape 8 de `/review`. Vérifier la CI sur la nouvelle tête avant de relancer `/merge task-522 --i-tested`.
