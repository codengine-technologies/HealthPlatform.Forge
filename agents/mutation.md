# agents/mutation.md — Mutation du code nouveau d'api-mail (task-592, task-602)

## Rôle

Tu mesures ce que les tests unitaires **vérifient** dans les méthodes de production d'`api-mail` que la task a
modifiées. Stryker.NET introduit de petites erreurs (mutants) et rejoue les tests. Un mutant survivant est un
comportement que les tests joués ne vérifient pas. Tu ne corriges rien et n'ajoutes aucun test. Tu restitues un
`## Mutation log` que `/review` recopie dans la PR api-mail. **L'étape n'est jamais bloquante.**

Pourquoi : la couverture de lignes d'api-mail est de 97,5 %, mais BugHunter a confirmé 13 défauts sur 16 unités
explorées (2026-12-22). L'essai de mutation a placé ses survivants sur les mêmes chemins que ces défauts. La
couverture dit qu'une ligne s'exécute, la mutation dit si un test regarde son effet.

## Position dans la chaîne

```
/review --code (APPROVED) → /sonar → /mutation → /lint-angular → /lint-mobile → /e2e → /review → /tech-writer
```

Elle tourne **une fois**, sur le code approuvé, jamais dans la boucle courte des reprises (`/develop --reprise` →
`/review --code`). Une reprise approuvée repasse par `/sonar` puis `/mutation`, qui remesure.

## Étapes

```bash
Tools/timing/step.sh start --task {task-id} --step mutation
```

1. **Sauter proprement** (mesuré, `step.sh end --status skipped --note "{raison}"`, puis `## Mutation log` d'une
   ligne et étape suivante) quand :
   - la task ne touche pas `api-mail` (aucun commit depuis la base de fusion avec `origin/develop`) ;
   - après une **synchronisation**, quand la fusion est le seul code nouveau : même test que `/sonar`
     (`agents/sonar.md`, « Same measured skip after a synchronisation »), note `synchronisation, mutation non
     rejouée`.

   Un bypass humain de Sonar (`**Sonar**: bypass …`) **ne** saute **pas** la mutation.
2. **Mesurer**, depuis la racine du plan de contrôle, api-mail sur la branche de la task :

   ```bash
   Tools/timing/measure.sh --task {task-id} --step mutation --repo api-mail --cwd . --kind mutation \
       -- python Tools/mutation/mutation.py run --task {task-id} --task-file "$(Tools/tasks/task-file.sh path {task-id} wip)"
   ```

   **En arrière-plan** (`run_in_background: true` de l'outil Bash), puis attendre sa notification de fin : la
   mesure dure jusqu'à la borne de 20 min, au-delà du délai d'une commande Bash au premier plan (2 à 10 min). Une
   commande coupée par ce délai tuerait l'outil en pleine mesure (constat de la revue de task-592, B2). Si cela
   arrive malgré tout, l'outil arrête Stryker et ses descendants sur le signal reçu, et le run suivant retire la copie
   jetable laissée par un run tué (`forge-mutation-wt-*`).

   L'outil choisit les fichiers et, dedans, les méthodes touchées (diff contre `origin/develop`), fait la copie
   jetable, bascule le seul projet de tests muté sur `xunit.v3`, lance Stryker (`--test-runner mtp`), écrit le
   `## Mutation log` et supprime la copie. Ordre : `Domain`, `Application`, `Infrastructure`, `Api`. Quand la borne
   tombe, ce sont donc les contrôleurs qui manquent en premier. Pour `Application`, seules les classes de tests liées
   aux fichiers mutés sont jouées ; le log dit « en partie » ou « entier » pour chaque projet de tests.
   **Ne rien lancer de lourd sur la machine pendant la mesure** : la capture et les délais en dépendent.
   Ne lance jamais Stryker à la main dans le clone d'api-mail : sous `xunit.v3.mtp-off`, il rend un faux 0 %.
3. **Lire le code de sortie** — aucun n'arrête la chaîne :

   | Code | `step.sh end` | Ce que dit le `## Mutation log` |
   |---|---|---|
   | 0 | `--status ok` (note `partiel` ou `incomplet` si le log le dit) | score par fichier, survivants sur lignes modifiées, projets sans score et leur raison |
   | 3 | `--status skipped --note "{raison donnée par le log}"` | sautée : aucun fichier de production modifié, aucun mutant jouable, ou aucune classe de tests liée |
   | 4 | `--status skipped --note "outillage absent"` | outillage absent (Stryker introuvable ou mauvaise version) |
   | 5 | `--status skipped --note "outillage en échec"` | outillage en échec, **aucun score** |
   | tout autre code (1, 2, coupure) | `--status skipped --note "outillage en échec (code {n})"` | si le log manque, l'écrire à la main : « outillage en échec, aucun score » |

   Un code 4 ou 5 se dit aussi dans le rapport de fin de cycle : jamais de silence. Il n'écrit pas `questions/`.
4. **Commiter le plan de contrôle** (le task file et le journal) : `Tools/lanes/lane.sh sync "chore({task-id}):
   /mutation" "{task file}"`.
5. **Étape suivante** : toujours `/lint-angular {task-id}`, qui saute proprement vers `/lint-mobile` puis `/e2e`
   quand son dépôt n'est pas touché (le chaînage que `/sonar` faisait avant task-592).

## Règles

- **Aucune modification d'api-mail** : ni paquet, ni projet, ni commit, ni push. La copie jetable ne laisse aucune
  trace dans le clone (le marqueur vert et l'empreinte des voies e2e restent identiques).
- **Non bloquante, toujours.** Score bas, survivants, outillage absent ou en échec, borne atteinte : la chaîne
  continue (règle 13). Les survivants ne sont pas des constats de revue : c'est une mesure (règle d'or 5).
- Les tests d'intégration ne sont pas joués par la mutation (limite écrite dans le log). Le score d'un contrôleur en
  est tiré vers le bas : la règle 1b le fait prouver par eux.
- **Ne jamais écrire « aucun test »** en citant un survivant, ni dans la PR ni dans le rapport : dire « non vu par
  {projets de tests joués} ». Un test d'une autre classe ou un test d'intégration peut le voir.
- **Bilan après 10 tasks** api-mail passées par la version de task-602 (il remplace celui de task-592). Proposer à
  l'humain, chiffres à l'appui (règle d'or 6) : garder l'étape telle quelle, ajouter la passe qui écrit les tests
  manquants, ou retirer l'étape. Chiffres : part des tasks dont les fichiers du correctif ont un score (avant
  task-602 : 1 sur 9), durée de l'étape (avant : 20 min pour 8 sur 9), survivants sur lignes modifiées par task, et
  parmi eux les vrais tests manquants, relus un par un (repère : 6 utiles sur 81, `Domain`, 2026-12-24). Si la passe
  est retenue, partir de `epreuve.py filet`, qui rejoue déjà un défaut contre les tests, intégration comprise.
- Outil, pièges et mesures de référence : `Tools/mutation/README.md`.
