Résolu le 2026-12-22 — synchronisation faite le 2026-12-22 sur forge-2 : fusion 2e6453b4 poussée, PR #431 MERGEABLE et CI verte. Relancer `/merge task-585 --i-tested`.
Résolu le 2026-12-22 : l'humain demande la synchronisation. Passage 3 au `## Code Review Summary`, task repassée en
`wip-`, relancée sur forge-2 par `/pilote --reprendre task-585`. Relancer `/merge task-585 --i-tested` une fois la
PR #431 verte et mergeable.

# merge-task-585 — Merge refusé : branche en retard sur develop (conflit + CI rouge)

**Étape** : /merge (contrôles 4 et 5)
**Date** : 2026-12-22
**PR** : api-mail #431 (`fix/hpf-task-585-bug-un-document-resolu-repasse-en`), label `awaiting-human-merge`

Rien n'a été mergé : un merge est tout ou rien.

## Contrôles

| Contrôle | Résultat |
|---|---|
| `--i-tested` | présent |
| Nuit e2e (`nightly.py merge-check`) | 0 : nuit du 2026-12-22 verte |
| Label `awaiting-us-completion` | absent |
| Revue | aucune demande de changement |
| **CI de la PR** | **rouge** : job `build` |
| **Mergeable** | **CONFLICTING** (`mergeStateStatus=DIRTY`) |
| Arbre d'api-mail | propre, sur `develop` |

## Cause, une seule pour les deux contrôles

La branche part de `a6e3e82c`. Depuis, `develop` a reçu deux merges :
- `5fbf340b` (task-586, #430) ;
- `eb43f660` (task-584, #432).

1. **Conflit add/add sur `tests/mss.mail.infrastructure.tests/BugHunterTests.cs`.** task-586 et task-585 ont chacune
   créé ce fichier. La résolution doit garder les tests des deux côtés.
2. **CI rouge : NU1903 sur `YamlDotNet` 18.1.0**, un avis de sécurité élevé (GHSA-r5w3-c3gf-w53h), traité comme une
   erreur. `develop` porte déjà `YamlDotNet` 18.1.2, et sa CI est verte sur `eb43f660`. La fusion d'`origin/develop`
   devrait donc régler ce rouge aussi.

## Suite proposée

Une **synchronisation** suffit, et ce n'est pas une reprise (CLAUDE.md, « Revue anticipée et marqueur vert »,
point 5) :

```
/develop task-585 --synchro
```

La commande fusionne `origin/develop`, résout `BugHunterTests.cs` en gardant les deux côtés, rejoue build et suite
complète, puis fait relire la seule résolution par `/review --code`. `/review` remet ensuite la PR à jour. Une fois la CI
verte et la PR mergeable, relancer `/merge task-585 --i-tested`.

Le couloir de la task est `forge-2` : `/pilote --reprendre task-585` relance la synchronisation sur cette VM.
