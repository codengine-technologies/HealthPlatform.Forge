# todo-task-529 — Trigramme hpf dans toutes les branches que la forge fabrique

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : `Tools/tasks/task-file.sh` et ses tests, `Tools/e2e/lot.py`
et ses tests, `Tools/azdo/pr.py` si un contrôle de source le demande, `.claude/hooks/verify-before-push.sh` si un motif
le demande, les playbooks qui composent ou reconnaissent un nom de branche (`.claude/commands/{start,forge,review,merge,lint-angular,lint-mobile}.md`,
`agents/{develop,merge,orchestrator,sonar,lint-angular,lint-mobile,e2e,verify-visual,po}.md`), `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c 
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-13 : « est-il possible de prévoir sur toutes les branches que la forge fabrique d'intégrer
> le trigramme hpf (healthplatform), afin de les identifier facilement ? »
>
> **Décision de l'humain, le 2026-12-13 : format A**, le trigramme dans le nom, sous le préfixe de type habituel :
> `feat/hpf-task-529-trigramme-hpf-…`. Le format B (dossier `hpf/feat/…`) est écarté : il imposait de revoir tous les
> contrôles `feat/*`.

## Objectif

Toute branche que la forge crée porte le trigramme **`hpf`** (HealthPlatform). Un développeur la reconnaît d'un coup
d'œil, en particulier dans le dépôt TFS `weda2-frontend`, partagé avec d'autres équipes, où les branches de la forge se
mêlent aujourd'hui aux `feat/` des autres.

## Règles

1. **Branche de task** : `{type}/hpf-{task-id}-{slug}`, avec `{type}` = `feat`, `fix` ou `chore`. Exemple :
   `feat/hpf-task-529-trigramme-hpf-dans-les-branches`. Le slug garde sa règle actuelle (titre du task file, 40
   caractères au plus). Même nom sur chaque dépôt de la task, comme aujourd'hui (1 US = 1 nom de branche).
2. **Branches paresseuses** (`dtos-mss`, `api-mcp`, `client-mobile`, `client-angular` créées par `/develop` sur un
   impact de contrat) : même nom, même trigramme.
3. **Branche staging d'un run `/forge`** : `forge/hpf-staging-task-{début}-{fin}-{date}-{couloir}`.
4. **Un seul endroit compose le nom.** `Tools/tasks/task-file.sh` rend le nom complet de la branche d'une task (nouvelle
   sous-commande, par exemple `branch {task-id} [type]`). Les playbooks l'appellent au lieu d'écrire
   `feat/{task-id}-{slug}` à la main, comme ils appellent déjà `path` pour un task file.
5. **Transition sans renommage.** Les branches déjà ouvertes gardent leur nom. Tout ce qui **retrouve** la branche d'une
   task (`/review`, `/merge`, `/e2e --lot` par `Tools/e2e/lot.py`, `/forge`, `/lint-*`, `/sonar`) accepte l'ancienne
   forme `{type}/{task-id}-…` **et** la nouvelle `{type}/hpf-{task-id}-…`, sans confondre `task-52` avec `task-529`.
6. **Rien ne change pour les garde-fous** : les filtres `feat/*` restent valides. Les verrous de `client-angular` (jamais
   `next` ni `master`, cible unique `feature/nova-mss-weda-integration`) ne bougent pas.
7. **Hors champ** : les branches que l'humain crée à la main, et les branches d'intégration (`develop`,
   `feature/nova-mss-weda-integration`).

## Definition of Done

- [x] `Tools/tasks/task-file.sh` rend le nom complet de la branche d'une task avec le trigramme (règle 4), et la
      branche staging suit la règle 3. Tests dans `Tools/tasks/test_task_file.sh` : nom avec trigramme, type `fix` et
      `chore`, task sans titre (ancien format), longueur du slug inchangée. Chaque cas vu rouge *(règles 1, 3, 4)*
- [x] `Tools/e2e/lot.py` retrouve la branche d'une task sous ses deux formes, sans prendre `task-52` pour `task-529`.
      Tests dans `Tools/e2e/test_lot.py`, vus rouges *(règle 5)*
- [x] Les playbooks qui créent une branche (`/start`, `/develop` pour les branches paresseuses, `/forge` pour la
      staging) passent par l'outil. Plus aucun `feat/{task-id}-{slug}` composé à la main dans `.claude/commands/` ni
      `agents/` : `grep` consigné dans le `## Develop log` *(règles 1 à 4)*
- [x] Les playbooks qui retrouvent une branche (`/review`, `/merge`, `/lint-angular`, `/lint-mobile`, `/sonar`, `/e2e`)
      acceptent les deux formes *(règle 5)*
- [x] `Tools/azdo/pr.py` et `.claude/hooks/verify-before-push.sh` acceptent une source `feat/hpf-…`. Tests existants
      verts, plus un cas `feat/hpf-…` dans `Tools/azdo/test_pr.py` *(règle 6)*
- [x] `CLAUDE.md` : le nom de branche (« 1 US = 1 task file = 1 branch name », « Branche staging par run `/forge` »,
      tableau des commandes) dit le nouveau format et la transition. `agents/po.md` (« Numbering and naming
      convention ») de même
- [ ] Une task réelle démarrée après le push crée `feat/hpf-{task-id}-…` sur chacun de ses dépôts, `client-angular`
      compris s'il est listé (constat dans son `## Branches`)

## Manual Test Plan

1. Depuis la racine du workspace : `Tools/tasks/task-file.sh branch task-529` → `feat/hpf-task-529-trigramme-hpf-dans-les-branches`
   (ou le nom exact de la sous-commande retenue).
2. Sur une task sans titre (ancien format), la commande rend le même trigramme, slug tiré du titre H1, ou le dit.
3. Lancer `/start` sur la task suivante du backlog : `git branch -r | grep hpf` dans chaque dépôt listé montre la
   branche `feat/hpf-{task-id}-…`. Dans l'interface TFS de `weda2-frontend`, une recherche « hpf » la trouve.
4. Sur une task encore ouverte sous l'ancien nom (s'il en reste), `/review` et `/merge` la retrouvent toujours.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : non applicable — aucune fonction médecin
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — noms de branches git, aucune donnée de santé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable — dépôts de code
- **AIPD / impact RGPD** : inchangé — aucune donnée personnelle

## Notes techniques (orientations pour /develop, non contractuelles)

- Recensement fait à la rédaction : `agents/develop.md` (19 occurrences d'un nom de branche), `agents/merge.md` (15),
  `agents/orchestrator.md` (14), `CLAUDE.md` (9), `.claude/commands/forge.md` (7), `.claude/commands/start.md` (5), puis
  `agents/sonar.md`, `agents/lint-angular.md`, `.claude/commands/review.md`, `agents/lint-mobile.md`, `agents/e2e.md`.
  Côté outils : `Tools/tasks/task-file.sh` (`branch-slug`), `Tools/e2e/lot.py` (`remote_branch(…, f'feat/{task}-*')`),
  `Tools/azdo/pr.py` (contrôle de source).
- Motif de recherche des deux formes : `{type}/{task-id}-*` et `{type}/hpf-{task-id}-*`. Le `-` qui suit l'identifiant
  évite déjà que `task-52` attrape `task-529`.
- Changement de chaîne (règle d'or 7) : diff relu par l'humain avant le push, et poussé quand aucun couloir n'a de task
  en `wip-` ni `review-` (`/status`). Les VM le récupèrent par `pull.sh` au `/start` suivant.

## Timings

*(généré par `tools/timing/report.sh --task task-529 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 33 s | — | — | — | — |
| /develop | ok | 2 min 55 s | — | 6 (1 min 45 s) | — | forge 0B/6T, Tests forge verts, relecture humaine avant envoi du solde |
| /merge | ok | 22 s | — | — | — | Validation humaine, forge déjà publiée sans PR, archivage |
| **Total cycle** | | **3 min 51 s** | **0 (0.0 s)** | **6 (1 min 45 s)** | **0 (0.0 s)** | |

## Branches
- `forge` sur develop, sans branche applicative (arbitrage humain du 13 décembre 2026). Diff relu et envoi autorisé.

## Develop log

- Reprise sur desktop-dev-x2c, exception Orca Windows limitée à la 529. Hooks exécutés explicitement.
- Rouge avant implémentation sur forge-2 pour les six cas de génération (H1, défaut, fix, chore, 40 caractères, staging). Rouge reproduit ici pour lot.py (quatre échecs, retour erroné sur origin/develop).
- Vert local via measure.sh. 25 contrôles task-file, 31 tests Python (lot et Azure DevOps), 16 contrôles des hooks. Le hook accepte aussi feat/hpf-task-529-trigramme sur un dépôt temporaire avec build factice. Aucun envoi de branche de test.
- `git grep -n -F 'feat/{task-id}-{slug}' -- .claude/commands agents` ne trouve aucune occurrence (code 1). Diff vérifié depuis 0bd3eb1b, y compris le commit 03f20953 déjà présent sur origin/develop.
- Nom calculé pour la fiche réelle : `feat/hpf-task-529-trigramme-hpf-dans-les-branches-de-la`. Le découpage existant conserve « de la ».
- Serena hors périmètre. Aucun changement applicatif. Relecture humaine confirmée le 13 décembre 2026 et envoi du solde autorisé. Constat sur une prochaine tâche applicative après déploiement encore à faire.

## Amélioration continue

Les tests couvrent les deux générations de branches, les collisions de numéros et les branches ambiguës. La procédure /start et CLAUDE.md précisent que seul /pilote répartit les tâches sur les VM.


## Merged

Validation humaine du 2026-12-13T18:28:09+01:00 par `/merge 529 --i-tested`. Plan de contrôle seul, publié directement sur `develop` (règle 5). Aucune PR, branche de tâche ou staging à supprimer. CI de PR et squash sans objet.

- `03f20953` — outils et premiers tests.
- `f05f129d` — relecture et libération du couloir.
- `94205908` — publication du solde relu.
- Contrôle de nuit du 2026-12-13 « outillage », non bloquant. Aucune nuit complète publiée.
- Les 72 contrôles précédents sont réutilisés. La validation humaine est enregistrée. Aucun exemple de branche d’une tâche ultérieure ne figure encore dans le journal de la forge.
