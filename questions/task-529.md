# Résolu le 13 décembre 2026 — branches rétablies sur les trois VM, précontrôle validé sur forge-2.

﻿# task-529 — /start — Précontrôle refusé sur les trois VM

Le 13 décembre 2026, l’humain a autorisé le traitement direct sur le plan de contrôle hors Orca Windows, sans branche applicative, avec relecture humaine du diff avant envoi des changements de chaîne. L’arbitrage sur la clé forge est résolu.

Le poste Windows passe le précontrôle. Sur forge-1, forge-2 et forge-3, deux dépôts restent sur des branches de la tâche 525.

- Api/Mail est sur `chore/task-525-vm-de-la-forge-recherche-et-suite-api` au lieu de `develop`.
- Client/Angular est sur `fix/525-angular-audit-e2e-isolation`. Tools/azdo/pr.sh preflight refuse le démarrage.

Pour reprendre, remettre sur une VM ces deux dépôts sur leurs branches d’intégration après préservation du travail en cours. Angular exige `feature/nova-mss-weda-integration`, y compris pour une tâche de la forge seule. Aucune réservation.
