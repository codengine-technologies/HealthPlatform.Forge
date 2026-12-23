# task-596 — contre-analyse : registre (étape /start 1b)

**Étape** : `/start` → `/contre-analyse` (couloir forge-4, 2026-12-23)
**Verdict** : registre — mineur, rare (matrice : registre)

**Raison** : le défaut de code est réel (l'écriture du marquage en lu résout le message par dossier + UID sans la
génération UIDVALIDITY), mais il ne se déclenche que si l'opérateur change l'UIDVALIDITY d'INBOX **et** qu'un second pod
insère tardivement une ligne de l'ancienne génération de même UID, avant la réconciliation qui la purge. Aucune des
quatre bases de boîte de la VM n'a de dossier à plusieurs générations ni d'UID en double ; l'écart serait passager.

Le détail des cinq questions est dans la section `## Contre-analyse (2026-12-23)` du task file. Si la task part en
cycle, son périmètre est la cause (23 sites `FolderPath + Uid` sans génération), pas le seul lot « lu ».

**Décision attendue** : ajouter au champ `**Contre-analyse**:` du task file
`; décision humaine du {AAAA-MM-JJ} : développer` (la task repart en cycle), `: registre` ou `: écarter`.

La task est remise en `todo-` (la réservation de forge-4 a été défaite) ; aucune branche n'a été créée.
