Résolu le 2026-12-11 — décision humaine : l'archivage dans « Envoyés » reste en mémoire seulement.

# task-473 — Archivage dans « Envoyés » persisté

## Décision

L'humain retire la règle 2 de la task : l'archivage dans « Envoyés » reste **en mémoire seulement**. La perte de la
copie quand un pod s'arrête pendant l'archivage est un défaut **accepté pour le moment** : l'arrêt d'un pod est rare.
Le test d'intégration de la DoD et l'étape 2 du Manual Test Plan sont retirés avec la règle.

## Ce qui a été examiné

- Rejouer un `APPEND` dans « Envoyés » exige le jeton PSC de la personne. api-mail ne le garde qu'en mémoire et
  l'obtient du proxy avec le cookie `proxy_session_id`.
- Ce cookie donne accès aux jetons Keycloak **et** PSC de la personne (précision de l'humain) : le stocker pour
  rejouer au démarrage revient à stocker ses identifiants.
- Sans secret, on ne pouvait rejouer qu'au retour de la personne. L'humain a préféré ne rien persister.

## Points restés ouverts

- **Clés de cache** (règle 5) : la génération n'est pas dans la clé ; le contenu et le résumé en cache sont évincés
  à la confrontation de la `UIDVALIDITY`. Écart conservé, non tranché, signalé dans la PR.
- **Défaut trouvé hors task** : `PersonNameResolver.cs:100` écrit dans Redis la clé
  `psc:person-name:{proxy_session_id}`, donc le cookie en clair dans le nom de la clé. `ProxySessionPoolKey`
  le dérive pourtant par SHA-256 (« le cookie est un secret »). Signalé à l'humain le 2026-12-11, à traiter par
  une task dédiée (`/po`).
