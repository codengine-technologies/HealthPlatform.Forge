**Résolu — A (décision humaine du 2026-12-15)** : `client-mobile` ajouté aux `**Repos**` de task-471 ; la reprise 1
adapte ses deux services de flux et corrige les deux défauts réels ci-dessous. `client-angular` vérifié : son flux
de notifications se rouvre au changement de jeton, rafraîchi avant échéance par `TokenRefreshSchedulerService` ;
non ajouté.

# task-471 — Arbitrage humain : temps réel mobile à l'échéance du jeton

**Étape** : `/review task-471 --code`, passage 1 (revue anticipée) — CHANGES REQUESTED
**Couloir** : forge-2
**Branche api-mail** : `feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux` @ ba7e2557 (poussée, aucune PR)

## Le bloquant

task-471 fait fermer par le serveur chaque flux SSE (`/mail/events/stream`, `/notifications/stream`) à
l'échéance (`exp`) du jeton qui l'a ouvert. C'est voulu par la DoD : un jeton expiré ne doit plus recevoir
d'événements.

Côté `client-mobile`, `mail-events-stream.service.ts` et `notification-stream.service.ts` construisent l'URL
`?token=…` une seule fois. Ils ne la recalculent qu'au changement de boîte ou de dossier, jamais au
rafraîchissement du jeton. À la fermeture, EventSource se reconnecte avec le jeton expiré, reçoit 401 et
s'arrête. **Le temps réel mobile meurt donc à la première échéance du jeton**, sans message à l'écran.

`client-mobile` n'est pas dans les `**Repos**` de la task : la forge ne peut pas l'ajouter seule (règle 6).
`client-angular` : le flux d'événements se rouvre déjà au changement de jeton ; `notification-stream.service.ts`
est à vérifier dans la même décision.

## Options

- **A (recommandée par la forge)** : ajouter `client-mobile` (et `client-angular` si son flux de notifications
  a le même défaut) aux `**Repos**` de task-471. La reprise adapte les deux services mobiles pour rouvrir le
  flux avec le jeton courant à chaque rafraîchissement de session et à la fermeture serveur, avec tests unitaires
  vus rouges. Une seule US, une seule recette.
- **B** : ouvrir une task liée (client-mobile), dont les PR se mergent avec celles de task-471 (règle 11). La
  PR api-mail de task-471 attend alors `awaiting-us-completion`.

## Défauts réels corrigés dans la même reprise

1. `Task.Delay` au-delà de ~49,7 jours lève `ArgumentOutOfRangeException` (jetons à échéance lointaine) : délai borné.
2. `sid` / `jti` vide → 500 : test `IsNullOrWhiteSpace`.

## Pour relancer

Trancher ci-dessus (écrire « Résolu — option … » en tête), compléter `**Repos**` si option A, puis
`/pilote --reprendre task-471` (ou `/develop task-471 --reprise`).
