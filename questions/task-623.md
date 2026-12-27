# task-623 — développer ou mettre au registre ? (contre-analyse : à trancher)

**Étape** : /start, étape 1b (contre-analyse BugHunter). Aucune branche créée, task non réservée, toujours en `todo-*`.

**Verdict** : à trancher (majeur, rare). La fiche disait « occasionnel ».

**Raison** : le défaut est réel. « Annuler » fait deux écritures sans transaction et ne trace qu'après la seconde : si
la base échoue entre les deux, un message est rouvert sans trace d'auteur (règle 14). Mais il faut réunir un fil dont un
message avait déjà été remis à traiter à la main, un « Annuler » dans les 6 secondes, et une panne de quelques
millisecondes exactement entre ces deux écritures.

**Ce que voit le médecin** : « Le traitement n'a pas pu être annulé », alors que l'un des messages est revenu dans
« À traiter ». Aucun courrier perdu.

**Deux éléments pour décider** :
- Pour le registre : task-618, comparable (trace perdue en quelques millisecondes, majeur et rare), y a été mise le
  2026-12-26.
- Pour développer : le correctif est court (une transaction dans api-mail). Il peut corriger au passage le défaut voisin du
  registre, dans la même méthode : « Annuler » qui remet à traiter un message qu'un collègue vient de traiter
  (BH-2c9eabbc7767c211, BH-831edfc28ad8c443).

**Décision attendue** : compléter la ligne `**Contre-analyse**:` du task file par l'une de ces mentions, puis pousser :
- `; décision humaine du AAAA-MM-JJ : développer`, puis relancer `/pilote 623` ou `/start task-623` ; préciser si le défaut
  voisin entre dans le périmètre ;
- `; décision humaine du AAAA-MM-JJ : registre` ;
- `; décision humaine du AAAA-MM-JJ : écarter`.
