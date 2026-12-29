# /correctif — Correctif léger d'un petit défaut, sans cycle complet

Usage : `/correctif {task-id}` (ex. `/correctif task-605`)

Purpose : corriger un défaut localisé en une seule étape, du code à la PR. Pas de `/sonar`, `/mutation`, lint de
chaîne, `/e2e`, ni revue par agent. Restent obligatoires : les tests vus rouges, la suite complète, et les **deux
lectures** de l'étape 3. HAG inchangé (règle 10) : l'humain relit et merge.

> **Pourquoi** (décision humaine du 2026-12-24, task-605). Le premier correctif fait hors cycle a laissé passer deux
> défauts. Le statut d'erreur était réécrit à la main au lieu de `PropagateFailure`, pourtant consigné dans
> `conventions/csharp.md`. Et l'écran weda2 qui consomme la route était oublié : c'est l'humain qui l'a vu.

**Demande humaine seulement.** Ni `/forge`, ni `/pilote`, ni une étape de la chaîne ne lance `/correctif`. La forge
peut le proposer, jamais le choisir.

## Conditions — toutes, sinon `/start {task-id}`

- Un seul défaut, dont la cause est lue dans le code avant de commencer.
- Aucune migration, aucune suppression de données (règle 7c).
- Aucun changement de `dtos-mss`, `sdk` ou `interop-cda`.
- Rien qui touche l'accès à une boîte, l'imputation des actes (règle 14), l'authentification ou l'envoi de messages.
- Aucun parcours e2e à créer ou à monter de version (règle 1c).
- Environ 5 fichiers de production au plus, tous dépôts compris.

Une condition qui tombe **en cours de route** arrête le mode : le dire à l'humain, garder branches et commits, noter la
raison au `## Develop log`, retirer le champ `**Correctif léger**`, puis enchaîner `/develop {task-id}`.

## Étapes

1. **Démarrer** : `Tools/timing/step.sh start --task {task-id} --step correctif`, puis les étapes 0 à 7 de
   `.claude/commands/start.md` (pré-flight, contre-analyse, réservation, branches), sans chaîner `/develop`. Écrire
   sous `**Repos**:` :
   ```markdown
   **Correctif léger**: décision humaine du {YYYY-MM-DD} (`/correctif`)
   ```
2. **Lire la cause** dans le code et vérifier les conditions ci-dessus.
3. **Les deux lectures, avant d'écrire la moindre ligne.** Leur trace va au `## Develop log` ; sans elle, pas de PR.
   - **Conventions** : lire `conventions/csharp.md` (C#), `conventions/angular.md` (Angular, Ionic) et les règles du
     dépôt touché (son `CLAUDE.md`), puis chercher l'entrée du défaut par ses mots (`panne`, `statut`, `cache`…).
     Un gabarit, un style ou un libellé touché charge aussi `Skill(frontend-design)`.
     Trace : `Conventions lues : {fichiers} — entrées appliquées : {slugs, ou « aucune »}`.
   - **Consommateurs** : dès que la réponse d'une route change (champ, statut, code d'erreur, message), chercher ses
     appelants dans **tous** les clients, par un morceau stable de la route puis par la méthode de service trouvée :
     ```bash
     grep -rnE "{morceau de route}" Client/Angular/front/libs/mss/src Client/Mobile/src Client/Blazor/Src Api/Mcp/src \
         --include=*.ts --include=*.cs --include=*.razor
     ```
     Pour chaque écran, lire ce qu'il affiche dans le cas corrigé, **intercepteur d'erreurs compris**, avant et après.
     Trace : une ligne par consommateur, `{dépôt} {écran} : {avant} → {après} — {inchangé | à corriger}`.
     Un écran que le correctif rend muet, faux ou technique **entre dans la task** : compléter `**Repos**:` et créer sa
     branche, du même nom (étape 5 de `start.md`).
     `contract_impact.py check` se joue aussi, mais ne suffit pas : il ne voit pas un statut HTTP qui change
     (task-605 : « aucun impact », alors que l'encart weda2 perdait son message).
4. **Corriger, test d'abord.** Règle 1b pour ce qu'un endpoint atteint, spec de composant pour un écran. Chaque test est
   vu rouge sur le code d'avant, ou par mutation ; la preuve va au `## Develop log`.
   **Fiche d'aide** (task-631) : `python Tools/aide/aide.py check --task {task-id}`. Code 1 → la fiche se corrige dans ce
   correctif (`conventions/aide.md`) ; code 2 → erreur d'outil, pas de PR. Un geste ou un message changé sans que l'outil le
   voie se relit aussi dans la fiche. Trace au `## Develop log` : `Aide : fiche mise à jour ({fiches}) | sans objet`.
5. **Valider chaque dépôt touché** : lint des fichiers touchés, build, suite **complète**, sous `measure.sh`
   (`--step correctif`). Les suites de dépôts différents peuvent tourner en même temps. Puis relire tout le diff en
   cherchant ce qu'il casse ailleurs. Commit, `Tools/green/green.py mark --by correctif`, push.
6. **Ouvrir les PR** : rattraper la branche d'intégration si besoin (règle 4 ; build et suite rejoués). `gh pr create`
   sur GitHub, `Tools/azdo/pr.sh create` pour `client-angular` (sans `--target`), label `awaiting-human-merge`. Le corps
   porte le `## Manual Test Plan`, les liens entre PR à merger ensemble (règle 11), et commence par :
   ```markdown
   > ⚠️ **Correctif léger, décision humaine du {date}.** Sonar, mutation, e2e et revue par agent non joués.
   > La relecture est la vôtre, au merge.
   ```
7. **Clore** : section `## PRs`, DoD cochée (un critère non tenu arrête l'étape), prévention écrite dans
   `conventions/*.md` (règle d'or), `step.sh end --task {task-id} --step correctif --status ok`,
   `Tools/tasks/task-file.sh move {task-id} done`, puis
   `lane.sh sync "chore({task-id}): done — correctif léger" {nouveau nom} {ancien nom} {conventions modifiées}`.
   Contrôler `git status -sb` : rien ne doit rester.
8. **Rapport** à l'humain : liens des PR, ce qui change pour le médecin, consommateurs examinés, ce qui n'a pas été
   joué, section « Amélioration continue ».

Un blocage suit la règle 7 : `questions/{task-id}.md`, `step.sh end --status failed`, arrêt.

## Mesure et retrait (règles d'or 5 et 6)

Durée : `Tools/timing/report.sh --task {task-id}`. Après 5 correctifs légers, la forge compte les défauts trouvés
**après** l'ouverture de la PR (relecture humaine, recette, nuit e2e). Deux ou plus : les conditions se resserrent ou la
commande se retire, chiffres à l'appui.
