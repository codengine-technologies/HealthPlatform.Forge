# Vérifier : acquitter un résultat de biologie

Fiche produit : [Acquitter un résultat de biologie](../produit/biologie-acquitter-un-resultat.md)

**Préparer** : dans la boîte de test, un compte rendu de biologie avec une valeur signalée `H`, un autre avec une valeur `HH`, et un message ordinaire, tous arrivés après la date de début du suivi. N'utilisez que des patients fictifs.

| N° | Faire | Résultat attendu | Test automatisé |
|---|---|---|---|
| 1 | Ouvrir le compte rendu `H`, choisir « Pris connaissance », confirmer | L'action, votre nom et la date s'affichent ; le compte rendu reste dans « Bio à acquitter » | E2E-BIO-001 |
| 2 | Choisir « Rappel patient » | La ligne de la liste indique « Attente patient » | E2E-RING-002 |
| 3 | Choisir « Marquer comme résolu » | Le compte rendu quitte « Bio à acquitter », le message est traité | E2E-RING-002 |
| 4 | Activer « Bio à acquitter » avec plusieurs pages de messages | Le nombre annoncé est égal au nombre de messages listés | E2E-BIO-002 |
| 5 | Ouvrir un compte rendu avec une valeur hors bornes, non signalée | La valeur n'est pas mise en évidence | E2E-BIO-003 |
| 6 | Ouvrir un résultat signalé `AA`, puis un résultat `H` très au-dessus des bornes | Le premier est critique, le second ne l'est pas | E2E-BIO-009 |
| 7 | Ouvrir un compte rendu arrivé avant la date de début du suivi | Il n'est pas dans « Bio à acquitter », mais peut être acquitté | E2E-BIO-007 |
| 8 | Ranger ailleurs un compte rendu acquitté depuis un autre logiciel, puis le remettre | L'acquittement et son auteur sont conservés | E2E-BIO-004 |
| 9 | « Tout marquer comme traité » sur un dossier contenant un compte rendu à acquitter | Le compte rendu reste à acquitter, un message le dit | E2E-FOLDER-006, E2E-FOLDER-009 |
| 10 | Dans la vue « Biologie », « Traiter les résultats sans anomalie » | Le compte rendu signalé reste à traiter et à acquitter | E2E-TRIAGE-006 |
| 11 | Acquitter le compte rendu `HH` | La confirmation rappelle la valeur critique | à faire à la main |
| 12 | Saisir une note, confirmer, puis rouvrir le message | Sur le web, la note est affichée sous l'action ; sur le mobile, elle n'apparaît pas | à faire à la main |
| 13 | Couper la connexion, puis acquitter | Le message d'échec s'affiche et rien n'est enregistré | à faire à la main |
| 14 | Avec une seconde personne de la boîte, acquitter le même compte rendu | Le nom de la personne qui a agi en dernier s'affiche ; les deux actes sont dans le journal | à faire à la main |
