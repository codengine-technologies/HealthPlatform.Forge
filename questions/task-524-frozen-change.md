# Résolu le 13 décembre 2026 — périmètre autorisé par l’humain pour la tâche 524 uniquement.

# task-524 — Arbitrage sur le client Angular

Le 13 décembre 2026, guard-shared.sh a refusé les trois chemins suivants sous Client/Angular/front/libs/mss/src/core/ (code 2).

- models/mail.model.ts pour exposer MailId sur MailDto.
- models/audit.model.ts pour typer le filtre MailId et le lien vers l’action annulée.
- services/mss-api.service.ts pour transmettre le filtre dans getAuditTraces et appeler les actions de dossier.

Autoriser les changements limités aux contrats, aux appels HTTP et à leurs tests dans ce dossier pour la tâche 524 ? La dérogation au poste Orca ne lève pas ce gel.
