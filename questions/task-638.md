# task-638 — /e2e bloqué : les ports sont tenus par l'environnement de dev du poste

**Étape** : /e2e. **Nature** : outillage (ni régression, ni parité). Aucun parcours joué, aucune PR ouverte.

**Ce qui bloque** : le montage e2e a besoin de ces trois ports, tenus par l'environnement de dev lancé sur le poste le 2026-12-30 à 16:12.

| Port | Processus |
|---|---|
| 5052 (API, AppHost) | `dcp.exe`, PID 64756 |
| 8100 (client mobile) | `node.exe`, PID 63832 |
| 4200 (weda2) | `node.exe`, PID 62472 |

La forge ne les arrête pas : elle ne les a pas lancés.

**Ce qu'il faut faire** : arrêter cet environnement de dev, puis relancer `/e2e task-638`. La chaîne continue ensuite seule jusqu'aux PR.

**État de la task** : code approuvé par la revue anticipée (passage 3), poussé sur les quatre dépôts. Suites complètes vertes, Sonar sans
dette nouvelle, lints à 0 erreur.

**Reste à prouver** : le scénario E2E-BIO-012 (nouveau, sur les deux clients) n'a été vu ni rouge ni vert. La DoD l'exige avant la PR.
