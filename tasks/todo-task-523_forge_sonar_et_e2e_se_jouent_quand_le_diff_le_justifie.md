# todo-task-523 — Forge : `/sonar` et `/e2e` ne se jouent que quand le diff le justifie

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : racine du workspace, hors table des repos de code — `Tools/relevance/` (nouveau), `agents/e2e.md`, `agents/sonar.md`, `.claude/commands/review.md`, `agents/po.md`, `.claude/commands/e2e.md`, `.claude/commands/sonar.md`, `CLAUDE.md`)*
**Dependencies**: aucune. **Chevauche task-520** (`agents/sonar.md`) : traiter l'une après l'autre.
**Priorité**: 2. `/e2e` est l'étape la plus chère du cycle (≈ 18 min pour les deux voies ensemble) et se joue aujourd'hui
dès qu'api-mail est touché, quel que soit le changement.

> **Mode d'exécution.** Task du plan de contrôle : implémentée **à la main, dans une session Claude, par l'humain**,
> qui relit le diff avant le push (règle d'or 7). Jamais par `/pilote` ni `/forge` (décision humaine du 2026-12-12).

> **Origine.** Demande humaine du 2026-12-12, sur task-522 : un `.csproj` modifié et un lock file supprimé dans
> l'AppHost d'api-mail déclenchaient les deux voies e2e complètes. « Il faudrait que la forge soit capable d'arbitrer
> si Sonar et e2e se justifient, car ces deux étapes ont un coût élevé et on pourrait les sauter quand elles ne sont
> pas pertinentes. »

## Ce qui est établi

- **`/sonar` arbitre déjà, en partie** (task-485, décision humaine du 2026-11-19). Il saute proprement quand le diff
  d'api-mail ne touche aucun `.cs` analysé (mêmes exclusions que `sonar.exclusions` : `Migrations`, `AppHost`,
  `load-tests`, `devops`). La règle vit en prose dans `agents/sonar.md` (Mode A, étape 2), sous forme d'un `git diff`
  à recopier.
- **`/e2e` n'arbitre que par dépôt touché** (`agents/e2e.md`, règle 1) : api-mail, client-mobile ou dtos-mss touché
  → voie mobile ; api-mail, client-angular ou dtos-mss touché → voie Angular. Un diff de documentation, de catalogue,
  de tests unitaires ou de configuration de build paie les suites complètes.
- **Les seules exemptions de `/e2e` sont humaines** : `--no-e2e` et la quarantaine. CLAUDE.md : « sur décision de
  l'humain seul ». Cette task ne les touche pas.
- **Un montage seul existe déjà** : `lane_cache.py` et l'orchestrateur mobile (`--serve-only`) montent le backend e2e
  sans jouer les suites. Le montage pèse ≈ 35 s, et le coût réel est dans les suites (CLAUDE.md, « Deux voies
  ensemble »).
- **Un `.csproj` n'est pas toujours inoffensif** : une montée de paquets change le comportement à l'exécution
  (task-383, Pkcs surclassé, `/e2e` utile). Le classement doit distinguer une version qui bouge d'une configuration
  de build qui ne change pas le code exécuté.
- **La DOD peut forcer l'étape à tort** : la DOD de task-522, rédigée par `/po`, exigeait « `/e2e` vert » pour prouver
  que l'AppHost démarre, alors que le montage suffisait. Le défaut est aussi dans `agents/po.md`.

## Objective

Un outil unique et déterministe, `Tools/relevance/relevance.py`, lit le diff de la task, dépôt par dépôt. Il rend pour
`/sonar` et pour `/e2e` un verdict motivé : **jouer**, **montage seul** (e2e uniquement) ou **sauter**. `/sonar` et
`/e2e` appliquent ce verdict au lieu de leurs règles en prose. Le verdict, sa raison et la liste des fichiers qui l'ont
décidé sont écrits dans le log de l'étape et dans la PR. **Au moindre doute, l'étape se joue en entier.**

### Classement proposé (à valider par la mesure avant de l'activer)

| Diff du dépôt | `/sonar` (api-mail) | Voie e2e qui couvre ce dépôt |
|---|---|---|
| Uniquement de la documentation (`*.md`, `docs/`) | sauter | sauter |
| Uniquement des tests unitaires (`*.spec.ts`, `tests/**` hors intégration et e2e) | **jouer** (le code de test est analysé) | sauter |
| Le catalogue `e2e/scenarios.yml`, sans suite e2e modifiée | sauter | **porte `gate` seule** (parité, sans rejouer) |
| Configuration de build ou d'orchestration sans changement de version : `AppHost/**`, `*.csproj` sans `PackageReference`/`Version` modifié, `packages.lock.json` | sauter | **montage seul** (le backend monte et répond à sa sonde de santé) |
| Tout le reste : code exécuté, `appsettings*.json`, migrations, `Directory.Packages.props`, versions, suites e2e, fichier inconnu de l'outil | jouer | jouer (voies complètes) |

- Le verdict d'une voie est le **plus fort** des verdicts de ses dépôts (jouer > montage > gate > sauter).
- `dtos-mss`, `sdk` et `interop-cda` : tout changement est « jouer » (contrats).
- **Mode lot** (`/e2e --lot`) : le lot joue une voie complète si une seule task du lot l'exige.

## Definition of Done

- [ ] `Tools/relevance/relevance.py {task-id}` rend, par étape et par voie, le verdict, la raison et les fichiers
      décisifs (sortie texte et `--json`). Un fichier que l'outil ne sait pas classer donne « jouer »
- [ ] Tests unitaires de l'outil : une ligne du tableau = au moins un test, plus « fichier inconnu → jouer »,
      « `.csproj` avec version modifiée → jouer », « deux dépôts → verdict le plus fort »
      (`python -m unittest Tools/relevance/test_relevance.py`)
- [ ] **Mesure avant activation (règle d'or 5)**, consignée dans la task :
  - l'outil rejoué sur les diffs des tasks archivées depuis task-347 (première avec `/e2e`) ;
  - le nombre de tasks qui seraient passées en « sauter », « gate » et « montage seul » ;
  - le temps gagné, calculé sur `metrics/timings.jsonl` ;
  - **aucun `/e2e` rouge passé ne tombe dans une classe sautée**. Sinon, la classe fautive est retirée du tableau avant
    activation.
- [ ] `agents/e2e.md` : la règle 1 appelle l'outil ; « montage seul » et « gate seule » y sont décrits, avec
      `step.sh end --status skipped --note "pertinence : {raison}"` ou un statut `ok` pour le montage, et un
      `## E2E log` qui le dit en une ligne
- [ ] `agents/sonar.md` : la règle de task-485 passe par l'outil (même comportement, une seule source de vérité)
- [ ] `.claude/commands/review.md` : `/review` rejoue l'outil sur le code final et refuse un saut que l'outil ne confirme plus
      (le diff a changé après `/e2e`) ; la PR annonce en tête un saut ou un montage seul, comme un bypass
- [ ] `agents/po.md` : une DOD ne demande « `/e2e` vert » que pour un parcours médecin ; pour prouver qu'un
      backend démarre, elle demande le montage
- [ ] `CLAUDE.md` : la section « `/e2e` — le filet fonctionnel » et celle de `/sonar` décrivent l'arbitrage
      automatique, distinct des bypass humains (`--no-e2e`, `--no-sonar`), qui restent inchangés
- [ ] Après activation : `report.sh --last N` compare la durée de cycle des tasks suivantes à celle d'avant, et le
      résultat est noté ici

## Manual Test Plan

1. `python Tools/relevance/relevance.py task-522` (diff : un `.csproj` et un lock file de l'AppHost) → `/sonar` :
   sauter ; voies mobile et Angular : montage seul.
2. Sur une task archivée qui ne touche que `docs/` d'api-mail → tout « sauter ».
3. Sur task-383 (montée de paquets) → tout « jouer ».
4. Sur une task de parcours médecin (par exemple task-487) → tout « jouer ».
5. Lancer une task réelle de type « configuration » : le `## E2E log` dit « montage seul », dure moins de 2 min, et
   la PR l'annonce en tête.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge
- **Vague Ségur** : hors Ségur — aucune fonction produit touchée
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : non applicable
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — le verdict de pertinence est tracé dans le journal de la forge, pas dans le
  produit
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — outillage de développement, aucune donnée de santé lue (l'outil ne lit que des noms
  de fichiers et des diffs de code)
- **AIPD / impact RGPD** : inchangé
