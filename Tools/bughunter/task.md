# {task-id} — {title}

**Repos**: {repo}
**Dependencies**: aucune
**Type**: fix

{business_section}

## Titre
{title}

## Sévérité
{severity} — {impact}

## Fonctionnalité concernée
{feature} ({repo})

## Description du problème
{trigger}

{symptom}

## Impact utilisateur et métier
{impact}

## Prérequis de reproduction
{prerequisites}

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

{steps}

## Résultat observé
{symptom}

## Résultat attendu
{expected}

## Critères d'acceptation
{criteria}

## Preuve automatisée
Test {test} dans {path}, à ajouter tel quel au dépôt {repo} (données synthétiques) :

```diff
{diff}
```

`{command}`

Avant correction, deux échecs attendus et observés sur {sha}. Assertion relevée « {assertion} ».

## Analyse technique
{analysis}

Contrat vérifié dans {source}. Invariant — {invariant}

## Pistes de correction
{suggestions}

## Recette après correction
{acceptance}

## Traçabilité
Finding {anomaly}, investigation {token}, unité {unit}, détection {date}.
Versions {versions}. Diff et sorties des deux essais dans {artifact}.

## Objectif
{expected}

## Definition of Done
- [ ] Reprendre {test}, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
{launch}

{prerequisites}

{steps}

{acceptance}
