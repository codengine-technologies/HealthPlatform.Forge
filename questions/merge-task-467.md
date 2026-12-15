**Résolu le 2026-12-15** : l'humain a forcé la garde 2 ter (« on force /merge task-467 --i-tested »). Les trois PR de
task-467 sont mergées, et toutes les autres gardes ont passé. La nuit du 2026-12-15 reste rouge : elle bloque les
autres merges jusqu'à une nuit verte, et task-532 la corrige.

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

## Diagnostic (2026-12-15)

- **Rejoué seul**, sur le poste, avec les mêmes SHA que la nuit (api-mail `1ed95ec4`, weda2 `4e7eac61`) et le
  périmètre `socle,E2E-FOLDER-005` : vert au premier essai, en 29,9 s.
- **Rouge de la nuit** (`report.json` de forge-1, lu sans rien modifier) : aux deux essais, le serveur confirme que
  les trois messages sont lus. La pastille `folder-item-unread` de la Réception reste pourtant à **4** au-delà des
  4 s attendues.
- **Cause probable, lue dans le code** :
  - après le geste, weda2 relit l'arbre des dossiers par `getFolders()` sans `refresh` ;
  - api-mail sert alors le cache Redis `Folder.Metadata`, qui vit 5 min et porte les compteurs ;
  - les actions de dossier de task-524 (`ImapService.ReconcileFolderAsync`) n'invalident que la liste des messages,
    jamais ce cache ;
  - si l'arbre a été mis en cache avant le geste (boîte déjà servie, suite complète), le compteur reste périmé.
    Avec un cache froid (scénario seul), le test passe.
- C'est donc un défaut du produit, visible du médecin, et pas seulement un test fragile.

## Décision humaine attendue

**Option 1 retenue par l'humain le 2026-12-15** : la task corrective est
`tasks/todo-task-532_pastille_du_dossier_juste_apres_une_action_de_dossier.md`, avec `**Corrige la nuit**: 2026-12-15`.
Le merge de task-532 ne lève pas le blocage à lui seul : seule une nuit verte le lève. Il faut donc merger task-532,
attendre la nuit suivante, et si elle est verte, retaper `/merge task-467 --i-tested`.

1. Une task corrective de E2E-FOLDER-005 (`/po`, avec `**Corrige la nuit**: 2026-12-15`), mergée avant task-467.
2. Ou attendre une nuit verte : celle de cette nuit lève le blocage si E2E-FOLDER-005 passe sur `develop`.

La quarantaine de E2E-FOLDER-005 est une décision de l'humain seul. Elle ne lève pas le blocage en cours : seule une
nuit verte le lève.
