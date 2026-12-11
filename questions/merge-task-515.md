# /merge task-515 — refusé : PR api-mcp #12 en conflit avec develop

**Étape** : /merge (garde 5, branche en retard ou en conflit)
**Date** : 2026-12-11

## Blocage

PR https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/12 :
`mergeable = CONFLICTING`, `mergeStateStatus = DIRTY`.

`origin/develop` d'api-mcp a reçu, après l'ouverture de la PR, le squash de task-513
(`643986a`, PR #13, brouillons). Simulation `git merge-tree` :

- **conflit** : `README.md` (tableau des outils : task-513 et task-515 marquent chacun leurs lignes « livré ») ;
- fusion automatique : `ApiMail/ApiMailContracts.cs`, `ApiMail/ApiMailRoutes.cs` (les deux tasks y ajoutent
  des contrats et des routes POST). Fusion textuelle propre, mais build + suite complète à rejouer.

Aucune PR n'a été mergée (merge atomique). Aucune branche supprimée. La task reste en `done-*`.

## Pour débloquer

Au choix de l'humain :

1. **Relancer `/review task-515`** : il fusionne `origin/develop` dans la branche (merge, règle 4), résout le
   conflit du README, rejoue build + tests (le marqueur vert ne tient plus), pousse ; puis `/merge task-515 --i-tested`.
2. Résoudre à la main sur `feat/task-515-mcp-supprimer-et-restaurer`, puis relancer `/merge task-515 --i-tested`.

Le test manuel déjà fait reste valable : le conflit ne touche que la documentation, mais le code fusionné
(contrats et routes de 513 + 515) doit repasser au vert avant le merge.
