# task-574 — Réservation interrompue par une mise à jour concurrente du journal

**Étape**: `/start` (4b), forge-2, 20 décembre 2026

Le pré-flight et le contrôle Azure ont réussi. La réservation a rendu le code 1 avant tout déplacement ou création de branche.

> lane.sh : conflit en fusionnant origin/develop dans le plan de contrôle — fusion annulée

Le seul changement local était la mesure de début de /start. Entre la mise à jour et la réservation, deux commits distants ont aussi modifié le journal. Le contrôle sans écriture `git read-tree -n -m -u HEAD origin/develop` confirme le refus sur `metrics/timings.jsonl`. La fusion union des commits ne protège pas une ligne encore non commitée.

Après synchronisation du constat et des mesures, autorisez-vous une nouvelle exécution de `/start task-574` sur un arbre propre ? Pour prévenir une récidive, étudier sur le poste la conservation des mesures en attente hors de l’arbre pendant la réservation, avec un test de mise à jour concurrente.
