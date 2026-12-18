> **Résolu le 2026-12-18** : nuit du 2026-12-18 rejouée sur forge-3, verte (86 min). `/merge task-470 --i-tested`
> passé : api-mail `b093d4f9`, client-mobile `6bae283b`, client-angular `53d8f055`. Task archivée.
>
> **Suite (décision humaine du 2026-12-17)** : option 2. Le correctif de la nuit est porté par **task-541**
> (`**Corrige la nuit**: 2026-12-17`), créée par `/po`. Relancer `/merge task-470 --i-tested` une fois la nuit
> verte.
>
> **2026-12-17, 22:27** : task-541 mergée (client-angular !12616, `e5cd65be`). Nouveau `/merge task-470 --i-tested`
> refusé par la même garde (`merge-check` code 1) : aucune nuit complète n'a encore tourné depuis le correctif. La
> nuit du 2026-12-18 (automations `e2e-nuit` à partir de 00:00) joue `feature/nova-mss-weda-integration`, qui le
> porte. Verte → relancer `/merge task-470 --i-tested`. Rien n'est mergé.
>
> **2026-12-18, 18:34** : troisième `/merge task-470 --i-tested`, refusé (`merge-check` code 1, dernière nuit complète
> = 2026-12-17 rouge). La nuit du 2026-12-18 est restée « en cours » : forge-3 a pris le verrou à 05:40, joué la voie
> mobile, **verte** (104 attendus, 0 rouge, 0 flaky, fin à 06:17), puis s'est arrêtée sans jouer la voie Angular ni
> écrire de verdict. Aucun processus de nuit ne tourne sur forge-3, et `~/e2e-nuit/out/2026-12-18/` ne contient que
> `mobile-report.json`. Une nuit en cours ne lève pas le blocage. Rien n'est mergé.
> **Décision attendue** : attendre la nuit du 2026-12-19, ou faire rejouer une nuit complète plus tôt.
> **Défaut de la forge** : une nuit interrompue reste « en cours » sans limite et ne se signale pas en « outillage ».

# merge-task-470 — /merge refusé : la dernière nuit e2e (2026-12-17) est rouge

**Étape** : `/merge task-470 --i-tested`, le 2026-12-17, après une recette humaine ok le même jour.
**Rien n'est mergé** : `/merge` fusionne tout ou rien.

## Constat

- **Garde 2 ter** : `nightly.py merge-check` rend le code 1. La nuit du 2026-12-17 (forge-1) est rouge.
  - Rouges, voie Angular seule : E2E-SESSION-001, E2E-SESSION-002 et E2E-SESSION-003.
  - La voie mobile est verte.
  - Compte rendu : `metrics/e2e-nuit/2026-12-17.md`.
  - Aucune task ne porte `**Corrige la nuit**: 2026-12-17`, et task-470 ne corrige pas cette nuit.
- **Les autres gardes sont vertes** :

  | PR | État | Contrôles | Label |
  |---|---|---|---|
  | `api-mail` #413 | MERGEABLE, CLEAN | CI `build` verte | `awaiting-human-merge` |
  | `client-mobile` #157 | MERGEABLE, CLEAN | CI `build-android` verte | `awaiting-human-merge` |
  | `client-angular` PR 12564 | `status=active`, `mergeStatus=succeeded` | sans objet | `awaiting-human-merge` |

  Les arbres de travail sont propres, et chaque clone est sur sa branche d'intégration.

## Décision attendue

Choisir l'une des deux voies :

1. **Forcer le merge malgré la nuit rouge.** Les merges de task-488 et task-536, le 2026-12-16, ont été forcés de la
   même façon. Le forçage serait noté dans la section `## Merged` de la task.
2. **Attendre une nuit verte**, ou la PR qui porte `**Corrige la nuit**: 2026-12-17`.
