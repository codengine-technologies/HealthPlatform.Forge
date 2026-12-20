**Résolu (2026-12-20, décision humaine) : A.** Accepter la contre-pression existante (task-292) et son résultat pour les appels suivants, y compris un 503 possible après une écriture métier déjà faite. Ajouter le test de saturation du canal avec le vrai consommateur, en plus des preuves de reprise. Aucune trace acceptée ne doit être abandonnée.

# Task-583 — Quel résultat rendre aux actes suivants si le canal d’audit se remplit pendant la double panne ?

**Étape** : `/develop` — étape 4, après les preuves rouges, avant le choix de la politique de saturation.
**Couloir** : forge-4

**Décision demandée** — Peut-on retenir le lot en cours et laisser le mécanisme de task-292 refuser les appels suivants à saturation, y compris si l’écriture métier a déjà eu lieu ?

Je propose de réessayer uniquement les traces que ni PostgreSQL ni Redis n’ont prises, avec une pause entre les essais, sans vider davantage le canal. Le rejeu garde les identifiants et les instants d’origine. La clé du journal et son insertion idempotente couvrent une réponse perdue après écriture.

**Conséquence à valider** — Le consommateur actuel libère de la place en perdant les traces. Garder le lot immobilise le seul lecteur. Même sans créer de seconde file, après remplissage du canal existant (1 000 places par défaut), Redis indisponible, `AuditService.Enqueue` attend cinq secondes par défaut, puis `Park` laisse une écriture en attente et lève `UnavailableException` (503). Dans `MailboxAgingThresholdsService.SetAsync`, le remplacement précède la trace. L’appel peut donc annoncer un échec alors que le changement est enregistré. De plus, les écritures en attente de ces appels ne sont pas bornées par la capacité du canal. Le choix en cas de saturation est expressément réservé à l’humain dans l’objectif.

- **A** — Accepter cette contre-pression existante et son résultat pour les appels suivants. Ajouter le test de saturation du canal avec le vrai consommateur, en plus des preuves de reprise.
- **B** — Exiger que les actes suivants soient refusés avant tout effet métier ou définir une autre issue. Préciser le comportement attendu et le périmètre à couvrir. Une persistance locale demanderait aussi un accord et sortirait du périmètre actuel.

Dans les deux cas, aucune trace acceptée ne doit être abandonnée. Un arrêt du processus pendant la panne peut perdre le lot en mémoire, le canal et ses écritures en attente.

**État** — Branche api-mail créée et poussée à 56088339, aucun commit applicatif ajouté. Sur forge-4, tests non commités dans AuditBackgroundServiceFallbackTests.cs, AuditImputationIntegrationTests.cs et AuditImputationIntegrationTests.DoubleFailure.cs (nouveau). Deux cas unitaires rouges et deux cas HTTP rouges sur le code initial. Les 11 tests de saturation côté appelant et le test de quarantaine passent. Aucun changement de production. Reprendre sur cette VM après décision.
