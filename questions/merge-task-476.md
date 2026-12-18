> **Résolu** — synchronisation acceptée (décision humaine du 2026-12-16) : passage 4 dans le task file, task en `wip-`, relance `/pilote --reprendre task-476` sur forge-4.

# merge-task-476 — /merge refusé : PR client-mobile #156 en conflit avec develop

**Étape** : `/merge task-476 --i-tested` (forcé par l'humain malgré la nuit rouge du 2026-12-16), 2026-12-16.
**Rien n'est mergé** (`/merge` est tout ou rien) : api-mail #411 reste ouverte, bien qu'elle soit propre.

## Constat

- `api-mail` #411 : MERGEABLE, CLEAN, CI verte ; catalogue e2e fusionné avec develop sans clé en double.
- `client-mobile` #156 : **CONFLICTING / DIRTY**. Six fichiers en conflit avec `origin/develop` :
  - `src/app/core/services/mail-events-stream.service.ts` et son spec ;
  - `src/app/core/services/notification-stream.service.ts` et son spec ;
  - `src/app/features/patient/components/patient-search/patient-search.component.ts` et son spec.
- Commits arrivés sur develop depuis la branche :
  - `e822257` task-471 — rouvrir les flux temps réel avec le jeton frais (flux SSE) ;
  - `7a61e39` task-535 — fichier HPRIM .hpm ;
  - `8b7e7f4` task-537 — e2e BIO-008 / BIO-002 ;
  - `2bad132` task-538 — recherche de patients : deux lettres au moins, une erreur ne l'arrête jamais ;
  - `2c1bc22` task-488 — réponse : ne citer que le message d'origine.

Les conflits touchent du **code** (pas seulement un registre) : la gestion des flux temps réel (task-471) et la
recherche de patients (task-538). La résolution doit garder les deux côtés.

## Décision attendue

Accepter une **synchronisation** (CLAUDE.md, « Revue anticipée et marqueur vert », point 5) : passage
« synchronisation » dans le `## Code Review Summary`, `**Synchronisations**: 1`, task en `wip-`, puis relance par
l'humain `/pilote --reprendre task-476` (couloir forge-4 ; le worker joue `/develop task-476 --synchro`).
