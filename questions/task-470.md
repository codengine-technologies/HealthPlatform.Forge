Résolu — A, reprise limitée à la synchronisation (décision humaine du 2026-12-16)

> L'humain choisit l'option A. La forge fusionne les branches d'intégration et résout les deux conflits en gardant les
> deux comportements (l'aperçu HPRIM de task-534 et le blob typé de task-470). Elle renomme le scénario de task-470
> en `E2E-ATTACH-003`, et task-535 garde `E2E-ATTACH-002`. Elle applique les trois suggestions de test de la revue
> finale. Elle rejoue ensuite les suites, `/review --code`, `/e2e` et la validation finale, puis ouvre les PR. Rien
> d'autre n'entre dans cette reprise.

# task-470 — Synchronisation en conflit avant l'ouverture des PR, et identifiant e2e en double

**Étape** : `/review task-470` (validation finale), étape 8, synchronisation des branches.
**Couloir** : forge-3. **Reprises** : 6 (la sixième est autorisée par la décision humaine du 2026-12-16).
**État** : la task est en `wip-`. Aucune PR n'est ouverte et rien n'est mergé. Les fusions ont été annulées, et les
trois arbres sont propres.

## Ce qui est fait
- La reprise 6 (B9, S3) est faite, et le passage 7 l'a approuvée.
- `/sonar` : Quality Gate OK, couverture du nouveau code 96,7 %. Deux règles corrigées, tests ajoutés.
- `/lint-angular` et `/lint-mobile` : 0 erreur.
- `/e2e` : vert, parité verte (socle + E2E-ATTACH-002 et E2E-DETAIL-007, deux clients).
- La revue finale du diff de `/sonar` est **APPROVED**, avec trois suggestions sur la force des tests ajoutés.

## Point 1 — Synchronisation : deux conflits

La validation finale fusionne la branche d'intégration dans chaque branche avant d'ouvrir les PR. Le playbook
s'arrête sur conflit, car le résoudre, c'est écrire du code.

| Dépôt | Fusion | Résultat |
|---|---|---|
| api-mail | `origin/develop` (5 commits) | sans conflit |
| client-mobile | `origin/develop` (task-534, 532, 469, 468) | conflit : `e2e/specs/functional.spec.ts` |
| client-angular | `origin/feature/nova-mss-weda-integration` (task-534, 532, 469, 468) | conflit : `medical-document-modal.component.ts` (l'aperçu HPRIM de task-534 rencontre l'aperçu typé de cette task) |

Après la résolution, il faut rejouer les builds et les suites des deux clients et `/e2e`, puisque le code a changé,
avant d'ouvrir les PR.

## Point 2 — `E2E-ATTACH-002` pris deux fois

- task-470 a pris `E2E-ATTACH-002` v1 le 2026-12-15 : « le PDF d'un document médical s'affiche ; une pièce HTML
  déguisée ne s'exécute pas ».
- task-535 (forge-2, PR api-mail #410 ouverte) a repris le même identifiant le 2026-12-16 : « lire le fichier HPRIM
  joint ».
- La seconde PR mergée portera deux scénarios sous le même identifiant, et deux tests du même tag dans chaque client.

Prévention écrite : `conventions/e2e.md` § `identifiant-de-scenario-entre-couloirs`.

## Options

- **A (recommandée)** : une reprise **limitée à la synchronisation**.
  - La forge fusionne les deux branches d'intégration et résout les deux conflits en gardant les deux
    comportements (aperçu HPRIM de task-534 et blob typé de task-470).
  - Elle renomme le scénario de task-470 en `E2E-ATTACH-003` (catalogue, deux clients, `conventions/e2e.md`),
    puisque task-535 a déjà sa PR ouverte.
  - Elle applique les trois suggestions de test de la revue.
  - Elle rejoue les suites, `/review --code`, `/e2e`, puis ouvre les PR.
- **B** : comme A, mais c'est task-535 qui renomme son scénario, et task-470 garde `E2E-ATTACH-002`, qu'elle avait
  pris en premier. Il faut alors reprendre task-535 aussi.
- **C** : l'humain résout lui-même les deux conflits sur les branches `fix/hpf-task-470-…`, puis relance
  `/review task-470`.
