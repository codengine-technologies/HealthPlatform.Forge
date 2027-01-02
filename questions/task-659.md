# task-659 — contre-analyse : à trancher (majeur, rare)

**Étape** : /start, étape 1b (contre-analyse BugHunter).

**Verdict** : à trancher — majeur × rare, issue « humain » de la matrice.

**Raison** : le défaut est réel : si le nettoyage local échoue juste après la mise en Corbeille, le journal garde une
erreur collective au nom de la personne, sans dire quels messages sont partis. Mais l'échec doit tomber dans la courte
fenêtre entre la confirmation du serveur et la trace, sans aucun courrier perdu. Trois défauts de même nature
(BH-7b20e70671ff2145, BH-317da16481dbc416, BH-87d3d899f468b902) ont été classés au registre.

**Décision attendue** : ajouter au champ `**Contre-analyse**:` du task file
`; décision humaine du {AAAA-MM-JJ} : développer`, `: registre` ou `: écarter`.

- **Développer** (conseillé, après le merge de task-649) : le correctif est borné à quatre sites d'un seul fichier,
  dont la suppression définitive. La PR api-mail #481 de task-649 réécrit les mêmes méthodes : partir avant son merge
  garantit un conflit. Relancer ensuite `/start task-659`.
- **Registre** : même choix que les trois précédents ; une task qui touche ce code peut le corriger au passage.

Détail dans la section « Contre-analyse (2027-01-02) » du task file. Aucune branche créée, aucune réservation : la task
reste en `todo-`.
