# /contre-analyse — Relire une fiche BugHunter avant son cycle

Usage :
- `/contre-analyse {task-id}` — une fiche ; appelée automatiquement par `/start` (étape 1b) pour une task
  `**Origine**: BugHunter BH-…` sans champ `**Contre-analyse**:`.
- `/contre-analyse --toutes` — toutes les `tasks/todo-*` BugHunter sans contre-analyse, une par une.
- `--refaire` — refait une contre-analyse existante.

Purpose : BugHunter (Codex) découvre et relit ses défauts avec le même modèle. Claude relit chaque fiche comme une
affirmation à réfuter, en cinq questions : déclencheur réaliste (données comptées), effet réel à l'écran (code du
client), voisins de même cause, chemin sensible, test fragile. Il en tire une **fréquence** et une **issue** par la
matrice gravité × fréquence (`Tools/contre-analyse/gate.py matrix`), puis un verdict : `développer`, `élargie`,
`à trancher`, `registre`, `doublon de task-NNN` ou `écarter`.

Read `agents/contre-analyse.md` and execute the full playbook.

La porte : `python Tools/contre-analyse/gate.py check {task file}` — 0 la task peut partir, 3 contre-analyse absente,
4 verdict qui retient sans décision humaine « développer », 2 erreur d'outil.
Tests : `python -m unittest Tools/contre-analyse/test_gate.py`.

## ⏱️ Instrumentation (obligatoire)

```bash
Tools/timing/step.sh start --task {task-id} --step contre-analyse
Tools/timing/step.sh end --task {task-id} --step contre-analyse --status ok --note "{verdict}, {gravité}, {fréquence}"
```

## Rules

- Lecture seule sur le code ; la preuve automatisée et `Tools/bughunter` ne changent pas.
- Données : comptages seulement, jamais une valeur, rien vers l'extérieur.
- La contre-analyse recommande, la porte retient, l'humain décide (`; décision humaine du {date} : développer|registre|écarter`).

## ⛓️ Chaînage

Appelée par `/start` : sur `développer` ou `élargie`, **reprends `/start` à l'étape 2 dans le même tour**, sans
rapport intermédiaire (règle 13). Sur un verdict qui retient : `questions/{task-id}.md` écrit, arrêt annoncé — c'est
une décision humaine explicitement requise, l'un des deux arrêts légitimes.
