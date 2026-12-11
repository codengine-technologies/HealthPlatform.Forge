# task-508 — /sonar bloqué : SonarQube absent du couloir forge-2

**Étape** : sonar (après `/review --code` passage 2 APPROVED)

## Constat

Le pré-flight de `agents/sonar.md` (step 0) ne peut pas passer sur cette VM :

- pas de `.env` à la racine du plan de contrôle (`SONAR_HOST_URL`, `SONAR_TOKEN`, `SONAR_PROJECT_KEY` absentes) ;
- aucun conteneur Docker (`docker ps -a` vide), donc rien à démarrer (step 0a) ;
- rien n'écoute sur `localhost:9000` ;
- ni `dotnet-sonarscanner` ni `sonar-scanner` installés.

Le playbook demande d'arrêter et de prévenir l'humain. Un saut de Sonar est une décision humaine
(`**Sonar**: bypass`), que la forge ne prend jamais d'elle-même.

## Décision attendue (au choix)

1. **Bypass** pour task-508 : ajouter dans le task file, sous `**Repos**:`,
   `**Sonar**: bypass — décision humaine du {date}`, puis relancer `/lint-angular task-508`
   (la chaîne reprend : lint-angular → e2e → review → tech-writer). La dette n'est alors pas mesurée.
2. **Fournir Sonar** sur forge-2 (serveur joignable + `.env` hors dépôt), puis relancer `/sonar task-508`.

## État

Code approuvé : api-mail `0329bd0b`, client-angular `2642f5c9`, dtos-mss `7a06531`. Rien d'autre n'est bloqué.
