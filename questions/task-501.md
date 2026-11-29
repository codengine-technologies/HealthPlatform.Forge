> **Résolu** le 2026-11-29 : l'humain a arrêté son environnement de recette ; /e2e relancé.

# task-501 — /e2e en attente : ports du banc e2e occupés par l'environnement de recette

**Étape** : /e2e (outillage — ni régression, ni parité).

## Constat

Les voies e2e montent leur backend et leurs clients sur les ports 5052, 4200 et 8100. À 18 h 41 (2026-11-29), ces
ports sont tenus par un environnement de recette lancé hors de la forge :

- 5052 : AppHost Aspire (`dcp.exe run-controllers`) ;
- 4200 : `nx serve weda2` ;
- 8100 : `ng serve --port 8100 --proxy-config proxy.conf.json` (mobile).

Jouer les voies maintenant les ferait tourner contre cet environnement : les rouges n'auraient aucune valeur. La forge
n'arrête pas ces processus.

## Ce qui est fait

- Revue anticipée APPROVED (passage 2).
- /sonar : Quality Gate OK, nouveau code à 96,1 %, 0 issue.
- /lint-angular : 0 erreur. /lint-mobile : tous les fichiers passent.
- E2E-RING-006 a déjà été joué seul sur le banc pendant /develop : rouge avant le correctif et vert après, sur les deux
  clients.

## Ce qui est attendu de l'humain

Arrêter l'environnement de recette (AppHost, weda2, mobile), puis relancer `/e2e task-501`. La chaîne reprend alors
d'elle-même : voies mobile et Angular, porte, puis /review (validation finale, PR api-mail et mobile).
