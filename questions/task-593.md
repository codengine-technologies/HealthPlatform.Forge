# task-593 — contre-analyse : registre (mineur, rare)

**Étape** : `/start` étape 1b (contre-analyse BugHunter), couloir forge-2.

**Verdict** : registre — matrice mineur × rare.

**Raison** : le défaut de code est réel (un retrait de cache manqué n'est jamais retenté, sur les 7 sites de
`MailCacheEviction`), mais il ne se déclenche que si un seul retrait Redis échoue au moment exact où la relecture
purge un message supprimé ailleurs, puis que le médecin rouvre ce message depuis une liste périmée dans les 15 minutes.
L'effet est l'affichage de l'ancienne copie de son propre message, sans perte ni fuite.

**Décision attendue** : ajouter au champ `**Contre-analyse**:` du task file
`; décision humaine du {AAAA-MM-JJ} : développer` (le cycle part, la cause traitée sur les 7 sites),
`: registre` (ligne au registre `Docs/audits/bughunter-registre.md`, task retirée) ou `: écarter`.

Note : la réservation `lane.sh claim` avait déjà eu lieu (la porte 1b est arrivée avec la fusion d'`origin/develop`
faite par `claim`). La task est remise en `todo-` (aucune branche créée) : un `/start` relancé après la décision la réservera de nouveau.
