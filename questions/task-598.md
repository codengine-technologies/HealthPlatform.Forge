# task-598 — contre-analyse : registre (mineur, rare)

**Étape** : /start, étape 1b (contre-analyse BugHunter), couloir de la VM.

**Verdict** : registre — mineur × rare.

**Raison** : le défaut de code est réel, mais il demande qu'une autre personne rattachée à la même boîte organisationnelle enregistre l'identité dans une fenêtre de quelques millisecondes, pendant la toute première ouverture d'un nouveau membre, alors que l'identité de la boîte est encore vide. L'effet est un nom d'expéditeur remplacé par le nom de la structure publié par l'annuaire, que l'on peut ressaisir. Détail dans la section « Contre-analyse (2026-12-23) » du task file.

**Décision attendue** : ajouter au champ `**Contre-analyse**:` du task file
`; décision humaine du {AAAA-MM-JJ} : développer` (la task part en cycle), `: registre` ou `: écarter`.

Aucune branche créée, aucune réservation : la task reste en `todo-`.
