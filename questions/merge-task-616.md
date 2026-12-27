> **Résolu le 2026-12-27** : l'humain a demandé de forcer le merge malgré la nuit rouge. task-616 est mergée et archivée.
> Reste ouvert : api-mail #456, puis une nuit complète verte.

# merge task-616 — refusé : la nuit e2e du 2026-12-27 est rouge

**Étape** : /merge, garde 2 ter (`nightly.py merge-check`, code 1). Aucune PR mergée, aucune branche supprimée.
**PR** : api-mail #452 et client-angular 12894, ouvertes. Leurs autres contrôles passent : mergeables, label
`awaiting-human-merge`, CI d'api-mail verte (build).

**Task-616 n'est pas en cause** : la nuit a joué `develop` d'api-mail à `5251ebb8` et `feature/nova-mss-weda-integration` à
`4d5f549f`, sans elle.

**Cause de la nuit rouge** : plafond IMAP du banc, prouvée le 2026-12-27. Voir `questions/merge-task-621.md`.

**Reste à faire** :
1. Merger api-mail #456 (plafond du banc à 50), à la main.
2. Obtenir une nuit complète verte sur `develop` : celle du 2026-12-28, ou un rejeu.
3. Relancer `/merge 616 --i-tested`.
