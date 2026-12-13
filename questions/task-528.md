# Résolu le 13 décembre 2026 — dérogation humaine pour la 528 et exécution dans cette session.

# task-528 — /start — Première nuit E2E verte manquante

Le 13 décembre 2026, le précontrôle et la synchronisation ont réussi dans la session locale. Arrêt à l’étape 2 avant réservation et création de branche.

La 527 est archivée avec une preuve différée. La 528 exige une nuit complète verte enregistrée sur les références avant de réduire la couverture en journée. Le seul [rapport réel](../metrics/e2e-nuit/2026-12-13.md) porte le verdict « outillage ». Le contrôle nightly.py merge-check confirme l’absence de nuit complète publiée. Les rapports d’essai ne satisfont pas ce prérequis.

Reprendre /start 528 après publication du premier rapport réel vert. Sous Orca Windows, l’exception de développement accordée pour la 529 ne couvre pas la 528.
