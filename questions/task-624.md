# task-624 — « Lu » groupé absent du journal après une coupure : corriger ou mettre au registre ?

**Étape** : contre-analyse, avant `/start`. Aucune branche créée, task non réservée.
**Verdict** : à trancher (majeur, rare).

Le défaut est réel : si PostgreSQL tombe pendant le traitement du lot, les courriers peuvent être lus en base sans ligne au
journal (règle 14). Il est rare : la panne doit tomber dans cette courte fenêtre. La requête échoue alors, l'écran ne montre
pas le lot comme lu, et un second essai est tracé.

## Décision attendue

- **Registre** : même choix que pour task-618, le 2026-12-26 (même défaut, sur l'acquittement de biologie).
- **Développer** : conseillé seulement en incluant les voisins de même cause. Les quatre gestes groupés sont touchés, et les
  quatre gestes unitaires perdent en plus l'envoi au serveur. Dans ce cas, attendre la fin de task-625, qui touche les mêmes
  gestes unitaires.
- **Écarter**.

**Recommandation** : registre, par cohérence avec task-618.

Pour répondre, compléter la ligne `**Contre-analyse**:` du task file :
`; décision humaine du {AAAA-MM-JJ} : développer` (ou `registre`, ou `écarter`).
