# /mutation — Ce que les tests vérifient dans le code nouveau d'api-mail (mesure, non bloquante)

Usage : `/mutation {task-id}`. Invoqué par `/sonar` dans le cycle autonome (task-592), avant `/lint-angular`.

Purpose : mesurer, par mutation (Stryker.NET), si les tests unitaires d'api-mail **vérifient** les méthodes de
production que la task a modifiées, code métier d'abord et contrôleurs en dernier (task-602), et restituer les
survivants des lignes modifiées dans un `## Mutation log`, recopié par `/review` dans la PR api-mail.
Aucune modification d'api-mail : la mutation tourne dans une copie
jetable (`Tools/mutation/`).

Read `agents/mutation.md` and execute the playbook :

1. Skip mesuré si api-mail n'est pas touché, ou après une synchronisation sans code nouveau.
2. `python Tools/mutation/mutation.py run --task {task-id} --task-file {task file}` (enveloppé par `measure.sh
   --kind mutation`).
3. Codes 0 / 3 / 4 / 5 : aucun ne bloque. 4 et 5 sont dits dans le log et dans le rapport final.
4. `lane.sh sync` du task file, puis l'étape suivante.

## ⏱️ Instrumentation (obligatoire)

```bash
Tools/timing/step.sh start --task {task-id} --step mutation
Tools/timing/measure.sh --task {task-id} --step mutation --repo api-mail --cwd . --kind mutation -- {commande}
Tools/timing/step.sh end --task {task-id} --step mutation --status ok
```

- **Kind de cette étape** : `mutation` (un run de `Tools/mutation/mutation.py`, copie, Stryker et nettoyage compris).
- `step.sh end` est appelé **aussi** quand l'étape skip (`--status skipped --note "{raison}"`).

## Rules

- Jamais de modification, de commit ni de push dans api-mail.
- Un survivant se dit « non vu par {projets de tests joués} », jamais « aucun test » : les tests d'intégration ne sont pas
  joués, et `Application` ne joue que les classes de tests liées aux fichiers mutés.
- Jamais bloquante : ni `questions/`, ni arrêt de la chaîne, quel que soit le score.
- Jamais de Stryker lancé à la main dans le clone d'api-mail (faux 0 % sous `xunit.v3.mtp-off`).

---

## ⛓️ Chaînage — NE PAS INTERROMPRE

**À la fin de cette étape, quel que soit son résultat, tu invoques immédiatement l'étape suivante via l'outil
`Skill`, dans le MÊME tour, sans rien demander et sans rapport intermédiaire.**

`Skill(lint-angular, "{task-id}")` — c'est-à-dire `/lint-angular {task-id}`, comme le faisait `/sonar` avant
task-592. `/lint-angular` saute proprement vers `/lint-mobile`, puis `/e2e`, quand son dépôt n'est pas touché.

Le rapport unique de fin de cycle est celui de `/review`.

### Les DEUX seuls arrêts légitimes

1. **Fail-fast** — un vrai blocage technique : `questions/{task-id}.md`, arrêt annoncé. **Un score bas, des
   survivants ou un outillage absent n'en sont pas** : l'étape est une mesure.
2. **Décision humaine explicitement requise** par le task file.

### Ce qui n'est PAS un motif d'arrêt

- une étape qui **skippe** ;
- des survivants, un score bas, une borne de durée atteinte, un outillage absent ou en échec ;
- la longueur du travail déjà accompli dans le tour.
