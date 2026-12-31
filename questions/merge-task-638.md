# merge-task-638 — PR api-mail en conflit avec develop

**Étape** : /merge, porte 5 (branche en conflit). **Rien n'a été mergé.**

- api-mail #470 : `CONFLICTING`, un seul fichier, `e2e/scenarios.yml`. task-639 (mergée, `5569b90d`) et task-638 ajoutent chacune un
  scénario au même endroit : E2E-BIO-013 et E2E-BIO-012. Les deux sont à garder, sans choix métier.
- dtos-mss #88 et client-mobile #177 : fusionnables, CI verte. client-angular 13155 : fusion git sans conflit.
- client-mobile et client-angular ont aussi un commit de retard (task-639), sans conflit.
- Nuit e2e du 2026-12-31 : verte.

## Décision attendue

Autoriser la synchronisation de task-638 (`/develop task-638 --synchro`), puis relancer `/merge task-638 --i-tested`.
