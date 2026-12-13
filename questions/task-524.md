# Résolu le 13 décembre 2026 — ignorer et compter le message si une copie est hors périmètre, sans modifier aucune copie.

# task-524 — /develop étape 4 — copies hors du dossier confirmé

La règle 2 de task-524 limite l’action aux messages du dossier ou de la vue d’étiquette à la confirmation. Un message que la boîte s’envoie peut avoir une copie en Réception et une autre dans Envoyés, avec deux Mail.Id distincts.

L’état traité est unique par Message-ID dans MailHandlingState (task-454). MailHandlingService.HandleAsync propage aussi la lecture aux autres copies (task-501, lignes 403 à 413). Le test FolderOperationsEndToEndTests.CopiesHandling vérifie cette propagation. Désactiver les précédents du fil ne désactive pas les copies.

Pour « Tout marquer comme traité », faut-il ignorer et compter le message dès qu’une copie sort du périmètre, ou partager le traitement en traçant chaque Mail.Id concerné ? Dans le second cas, la lecture doit-elle aussi s’étendre aux autres copies ? La première option préserve le périmètre confirmé et l’état partagé.

État au 13 décembre 2026

- dtos-mss, commit 40442b9 poussé et paquet 662.0.0 publié.
- api-mail, commit local 559abd21 pour la dépendance et les fichiers de verrouillage. Aucun changement métier.
- client-angular et client-mobile, branches publiées sans changement applicatif. Arbres propres dans les quatre dépôts.
- Reprendre /develop task-524 à l’étape 4 après arbitrage. Ajouter au test d’intégration le cas Réception et Envoyés avec deux Mail.Id, contrôler les deux états, l’annulation et les cibles de la trace.

## Historique du gel

# Résolu le 13 décembre 2026 — autorisation humaine limitée aux contrats Angular, aux appels HTTP et à leurs tests pour la tâche 524.

# task-524 — /develop étape 1 — fichiers gelés Angular

Le parcours d’historique doit rechercher les actions groupées par MailId. Le service getAuditTraces construit explicitement les paramètres de la requête et ne transmet pas ce filtre. La règle 7 impose l’arrêt avant modification des fichiers gelés. Voir [l’arbitrage demandé](task-524-frozen-change.md).

La tâche est réservée sur desktop-dev-x2c. Les branches api-mail, client-angular et client-mobile sont publiées sur leurs bases respectives, sans commit applicatif ni modification locale. dtos-mss est sur develop, sans publication. Reprendre /develop task-524 après décision.

## Historique

# Résolu le 13 décembre 2026 — dérogation humaine pour le développement de la tâche 524 dans cette session. Contrôles de la forge invoqués explicitement.

# task-524 — /start bloqué sur le poste Orca

Le 13 décembre 2026, le précontrôle des branches a réussi et les dépôts sont à jour. La tâche ne déclare aucune dépendance.

CLAUDE.md interdit le développement sur ce poste depuis Orca, où les hooks du projet ne s’exécutent pas. La commande /start reste dans la session courante. Arrêt avant réservation pour laisser la tâche disponible en todo. Aucune branche créée.

Pour reprendre, lancer /start 524 dans une session de développement autorisée ou demander explicitement /pilote 524 depuis Orca pour exécuter le cycle sur une VM.
