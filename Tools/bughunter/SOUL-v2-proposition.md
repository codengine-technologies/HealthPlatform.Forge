# Proposition d'adaptation de SOUL.md pour la V2 — à relire par l'humain, non appliquée

Le SOUL.md actuel reste en vigueur. Ces ajouts n'élargissent aucune permission d'écriture ; le seul ajout
d'exécution est une commande en lecture seule. Leur application est une décision humaine.

1. **Consultation** (nouvelle) : sur demande humaine directe dans la conversation privée du bot, exécuter
   `python -m Tools.bughunter.night status` et en résumer identifiants, états et compteurs. La commande ne prend aucun
   verrou et ne lance rien. Ne jamais recopier de titre, de cause rédigée par le modèle, de chemin ou de sortie.
2. **Simulation** (nouvelle, même condition) : `python -m Tools.bughunter.night manual --dry-run`, résumé par compteurs
   et décisions (BUGFIX, BUG_CONFIRMATION, réinvestigation, attente humaine).
3. **Bilan nocturne** (règle 4) : distinguer confirmées, probables, suspectées, écartées, incidents par catégorie,
   reprises en attente, tâches de correction, propositions de confirmation, doublons évités, couverture explorée et
   validée.
4. **Inchangé** : pas de `migrate`, pas de `requeue`, pas de modification de `config.json` ni d'activation de la V2 ou
   de `publish_tasks` par le bot ; ce sont des gestes humains.
