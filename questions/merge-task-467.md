# merge-task-467 — merge refusé : dernière nuit e2e rouge

**Date** : 2026-12-15
**Étape** : `/merge task-467 --i-tested`, garde 2 ter (`Tools/e2e/nightly.py merge-check`, code 1)

## Blocage

La dernière nuit e2e complète, celle du 2026-12-15 (forge-1, `metrics/e2e-nuit/2026-12-15.md`), est **rouge**. Le
rouge hors quarantaine est E2E-FOLDER-005 v1 (« Tout marquer comme lu et annuler »), sur la voie Angular. Ce
scénario est né de task-524, le seul merge depuis la nuit verte du 2026-12-14.

Aucune PR de task-467 n'a été mergée : api-mail #401, client-mobile #148 et weda2 !12452 restent ouvertes, avec le
label `awaiting-human-merge`. La recette humaine du 2026-12-15 est ok.

task-467 ne touche pas aux actions de dossier. Elle ne corrige donc pas cette nuit et ne peut pas porter
`**Corrige la nuit**`.

## Décision humaine attendue

1. Une task corrective de E2E-FOLDER-005 (`/po`, avec `**Corrige la nuit**: 2026-12-15`), mergée avant task-467.
2. Ou attendre une nuit verte : celle de cette nuit lève le blocage si E2E-FOLDER-005 passe sur `develop`.

La quarantaine de E2E-FOLDER-005 est une décision de l'humain seul. Elle ne lève pas le blocage en cours : seule une
nuit verte le lève.
