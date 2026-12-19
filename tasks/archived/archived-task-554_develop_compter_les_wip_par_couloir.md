# todo-task-554 — /develop : compter les wip par couloir

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : `agents/develop.md` et la prévention de la règle 4)*
**Couloir**: forge-4
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-19, transmise par le coordinateur `pilote-forge`, après la décision du même jour inscrite
> dans `questions/task-545.md` (en tête : « Résolu le 2026-12-19 par l'humain ») : à l'étape 0 de `/develop`
> (point 3), les `wip-*` se comptent **par couloir**, comme au pré-flight de `/forge`.
>
> **Ordre** : cette task passe avant task-553 (bubblewrap dans `provision.sh`), parce qu'elle débloque les workers. Les
> deux touchent le plan de contrôle et ne peuvent pas tourner en même temps.

## Ce qui est établi (lecture du 2026-12-19)

- **`agents/develop.md`, Step 0, point 3** (vers la ligne 212) : « `tasks/wip-{task-id}[_{titre}].md` is the only wip
  task. If multiple `wip-*` files coexist, abort : the autonomous loop serialises tasks, parallel `wip-*` is a sign
  something is off. » Ce texte précède les couloirs parallèles (2026-12-10).
- **`agents/orchestrator.md`, pré-flight de `/forge`** (vers la ligne 139) compte déjà par couloir : au plus une
  `wip-*` dont `**Couloir**:` vaut `Tools/lanes/lane.sh id` ; les `wip-*` des autres couloirs sont normales et ne
  comptent pas ; une `wip-*` sans `**Couloir**:` est antérieure aux couloirs et compte pour le couloir du poste. Plus
  d'une → arrêt avec la liste des fautives.
- **L'incident** : le 2026-12-19, un worker Codex de task-545 a appliqué le point 3 à la lettre sur forge-1 et s'est
  arrêté devant cinq `wip-*`, une par VM (task-543, 545, 546, 549, 552). Claude Code laissait passer ce cas, parce
  qu'il comprenait l'intention, et l'écart ne s'était pas vu. Le cycle de task-545 a attendu une décision humaine pour
  une règle que `CLAUDE.md` tranchait déjà (« Couloirs parallèles »).
- **Les autres textes** :
  - `.claude/commands/develop.md` (point 1 : « Pre-flight (task in `wip-*`, branches exist…, working trees clean) ») ne
    compte pas les `wip-*` et n'a rien de faux ;
  - `.claude/commands/start.md` et `AGENTS.md` n'ont pas cette formule ;
  - aucun autre playbook de `agents/` ni de `.claude/commands/` n'exige une seule `wip-*` dans le workspace
    (`grep` sur `wip-*`, « only wip », « multiple wip »).

## Objectif

`/develop` applique, à l'étape 0, la même règle que le pré-flight de `/forge` : une seule `wip-*` par couloir.
Ce sont la même règle et le même vocabulaire ; un agent qui lit l'un ou l'autre texte à la lettre prend la même décision.
Les `wip-*` des autres couloirs n'arrêtent plus un cycle.

## Règles

1. **La règle** (décision humaine du 2026-12-19) : à l'étape 0 de `/develop`, ne comptent que les `wip-*` dont
   `**Couloir**:` vaut `Tools/lanes/lane.sh id`, plus celles qui n'ont pas de `**Couloir**:` quand le couloir courant
   est celui du poste. La task en cours doit être l'une d'elles, et la seule. Sinon, arrêt avec la liste des fautives.
2. **Même définition aux deux endroits** : le texte de `agents/develop.md` reprend les termes de
   `agents/orchestrator.md` (couloir courant, `wip-*` sans `**Couloir**:` = poste, autres couloirs ignorés). Il ajoute
   pourquoi les autres couloirs ne comptent pas (couloirs parallèles, 2026-12-10) et cite la décision de task-545.
3. **Hors périmètre** : les autres contrôles de l'étape 0 ne changent pas (task en `wip-`, branches extraites, arbres
   propres). Le décompte des `review-*` n'est pas touché, et `lane.sh claim` reste le verrou entre couloirs.
4. **Prévention (règle d'or 1 et 3)** : le défaut vient de deux textes qui disaient la même règle de deux façons,
   et dont l'un a vieilli seul. La prévention retenue (une seule commande partagée, une ligne qui renvoie à l'autre
   texte, ou un test qui relit les deux) est choisie par `/develop`. Elle doit satisfaire deux conditions :
   - un test, vu **rouge** sur le `agents/develop.md` actuel et vert après, garantit qu'aucun playbook de `agents/` ni
     de `.claude/commands/` n'exige à nouveau une `wip-*` unique dans tout le workspace ;
   - si la règle devient une commande (par exemple une sous-commande de `Tools/lanes/lane.sh` qui liste les `wip-*` du
     couloir), `/develop` et le pré-flight de `/forge` l'appellent tous deux, et `Tools/lanes/test_lane.sh` la couvre :
     un couloir avec sa seule task, des `wip-*` d'autres couloirs, une `wip-*` sans `**Couloir**:`, deux `wip-*` dans le
     même couloir.
5. **Récidive** : la règle d'or 3 s'applique à la lecture. Codex lit les playbooks à la lettre, ce qui est voulu
   (`AGENTS.md`). Le `## Develop log` signale tout autre écart du même type, une règle d'avant les couloirs restée
   absolue, trouvé pendant la task. Il ne le corrige pas sans une décision humaine.

## Definition of Done

- [x] `agents/develop.md`, Step 0, point 3 : compte par couloir, dans les termes de la règle 1, avec la référence à la
      décision du 2026-12-19 (task-545) *(règles 1, 2)*
- [x] `agents/orchestrator.md` et `agents/develop.md` disent la même règle (relecture côte à côte consignée au
      `## Develop log`, ou commande commune appelée par les deux) *(règle 2)*
- [x] Test de prévention versionné, joué par une commande citée au `## Develop log`. Il est vu **rouge** sur le
      `agents/develop.md` actuel, puis vert *(règle 4)*
- [ ] Si une commande partagée est créée : `bash Tools/lanes/test_lane.sh` vert, avec les quatre cas de la règle 4
      vus rouges avant le code *(règle 4)*
- [x] `.claude/commands/develop.md`, `.claude/commands/start.md` et `AGENTS.md` relus : changés seulement s'ils portent
      la formule absolue (constat du 2026-12-19 : aucun ne la porte), relecture consignée *(règle 2)*
- [x] Les autres contrôles de l'étape 0 sont inchangés (`git diff` limité au point 3 et à la prévention) *(règle 3)*
- [x] Règle d'or 7 : le diff du plan de contrôle est relu par l'humain avant le push sur `develop`
- [ ] Mesure (règle d'or 5) : avant, un arrêt (task-545, 2026-12-19, cinq `wip-*` sur cinq couloirs) ; après, aucune
      `questions/task-*.md` sur ce motif dans les cycles suivants (`grep -l "wip-" questions/*.md`, relu)

## Manual Test Plan

- Lire côte à côte `agents/develop.md` (Step 0, point 3) et `agents/orchestrator.md` (pré-flight, décompte des
  `wip-*`) : même règle et mêmes cas (couloir courant, autres couloirs, `wip-*` sans `**Couloir**:`).
- Jouer le test de prévention (commande du `## Develop log`) : vert. Remettre l'ancienne phrase dans une copie de
  `agents/develop.md` passée au test : rouge.
- Si une commande partagée existe : sur une VM dont le plan de contrôle compte des `wip-*` de plusieurs couloirs, la
  lancer et vérifier qu'elle ne liste que celles du couloir de la machine.
- Après le merge, sur une VM où d'autres couloirs ont une task en `wip-`, lancer un `/pilote {task} --agent codex`
  (ou `/start` d'une task `todo-*`) : `/develop` passe l'étape 0 sans s'arrêter sur les `wip-*` des autres VM.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — playbook interne de la forge, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — outillage de développement
- **Exigences DSR honorées** : non applicable — aucun comportement produit
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — aucun accès PS
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — les task files ne portent aucune donnée de santé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé
- **AIPD / impact RGPD** : inchangé — aucun traitement de données personnelles

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent.
- **Changement de la chaîne** : `/develop` change de comportement. Le changement est compatible (il arrête moins
  souvent, jamais plus). Il peut donc se pousser pendant que d'autres couloirs ont des tasks en vol. Chaque couloir le
  lit au `pull.sh` suivant.
- **Pilotage** : `**Repos**: forge`, donc `/pilote` sérialise cette task avec toute autre task du plan de contrôle.

## Timings

*(généré par `tools/timing/report.sh --task task-554 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | Réservation au second essai après synchronisation du journal et pull.sh |
| /develop | ok | 2 min 08 s | — | 8 (9.2 s) | — | forge 0B/8T, 2ba1ec6a local, test de prévention 3/3 et suite des couloirs verts |
| /review-code | ok | 1 min 49 s | — | — | — | APPROVED 2ba1ec6a, deux suggestions non bloquantes |
| /sonar | skipped | 0.1 s | — | — | — | api-mail non touché |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.1 s | — | — | — | aucune voie touchée |
| /review | ok | 38 s | — | 4 (11 s) | — | forge 0B/4T, Diff relu par l’humain, 2ba1ec6a vérifié sur origin/develop, tests verts |
| /tech-writer | skipped | 0.1 s | — | — | — | Aucun EPIC lié |
| **Total cycle** | | **5 min 27 s** | **0 (0.0 s)** | **12 (21 s)** | **0 (0.0 s)** | |

## Branches

- `forge` (plan de contrôle) — branche locale de relecture `fix/hpf-task-554-develop-compter-les-wip-par-couloir` dans `/home/forge/relecture-task-554`, créée depuis `origin/develop`. Relecture humaine avant envoi (règle d’or 7).

## Develop log

- `forge` seul, commit local `2ba1ec6a` dans le worktree de relecture. Aucun dépôt applicatif, contrat, endpoint ni parcours touché. Aucun paquet, build applicatif ou marqueur vert. Passe qualité applicative hors périmètre.
- Étape 0 sur forge-4, arbre de relecture propre. Seule task-554 comptait. Les trois autres fiches en cours appartenaient à forge-1, forge-2 et forge-3. Aucune sans couloir.
- Relecture côte à côte de `agents/orchestrator.md` (pré-flight) et de `agents/develop.md` (étape 0, point 3). Les deux comptent les fiches du couloir courant identifié par `Tools/lanes/lane.sh id`, réservent les anciennes fiches sans champ au poste et ignorent les autres couloirs. L’orchestrateur tolère zéro fiche avant le départ. Une fois la tâche réservée, /develop exige exactement la fiche demandée et liste les fautives en cas d’écart.
- `python3 -m unittest -v Tools/lanes/test_wip_playbooks.py` dans la branche de relecture. Deux échecs sur l’ancien point 3 (règle commune absente et décompte global), puis 3/3 au vert. Vérification dans une copie avec le fichier d’origine rétabli, mêmes deux échecs. Le contrôle détecte les formulations françaises et anglaises testées et vérifie les deux pré-flights. Il ne peut pas interpréter toutes les paraphrases en langage naturel.
- `bash Tools/lanes/test_lane.sh` vert. Pas de nouvelle commande partagée. `git diff --check origin/develop...HEAD` vert. Seuls changent le point 3 et le test. Aucune modification du verrou, des autres contrôles ou des fiches en revue.
- Relus sans changement, `.claude/commands/develop.md`, `.claude/commands/start.md` et `AGENTS.md` ne prescrivent pas de décompte global. Aucun autre décompte absolu détecté dans les playbooks. Autre consigne antérieure aux couloirs, les exclusions Git de client-angular dans les règles finales de /develop et à l’étape 1 contredisent son automatisation depuis le 10 décembre. Signalée sans correction.
- Mesure avant, un arrêt sur cinq couloirs (task-545). `grep -l "wip-" questions/*.md` puis relecture des correspondances sur le décompte. Task-068 précède les couloirs. La mesure après diffusion reste à faire sur les cycles suivants.
- Instrumentation, quatre mesures de test initialement écrites dans le worktree ont été reportées à l’identique et vérifiées sans doublon dans le journal principal. Pour la suite, lancer `measure.sh` depuis la racine avec `FORGE_ROOT="$PWD"` quand le répertoire mesuré est un autre worktree de la forge.
- Serena indisponible dans cette session, repli git grep. frontend-design sans objet.
- DoD, cinq critères vérifiés, commande partagée sans objet, relecture humaine avant envoi et mesure après diffusion en attente.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- forge approved at `2ba1ec6a`. Relecteur indépendant `reviewer` en lecture seule. Point 3 conforme, les autres points intacts. Test des deux pré-flights et des formulations absolues dans les deux répertoires, deux échecs sur l’ancienne règle, 3/3 après correction. Aucun bloquant.
- Suggestions non bloquantes pour la relecture humaine, citer la commande du test au point 3 et élargir le contrôle des formulations longues (seuil de 60 caractères après wip dans le second motif).
- Règles 1b et 1c sans objet, aucun endpoint ni parcours modifié. Serena indisponible sur ce périmètre, repli git grep.
- `python3 Tools/contracts/contract_impact.py check`, code 0. Avertissements de lecture tolérante sur les bases des clients (14 mobile, 13 Angular).

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

## Sonar log

- skipped — api-mail non touché.

## Lint log

- skipped — client-angular non touché.

## Lint mobile log

- skipped — client-mobile non touché.

## E2E log

**E2E : skipped** — aucune voie touchée. Diff vide face à leur base et arbres propres pour api-mail, dtos-mss, client-mobile et client-angular. Aucune suite ni parité rejouée.

### Passage 2 (validation finale) — attente de relecture humaine

- Aucun diff depuis `2ba1ec6a`. `green.py check` ne gère pas forge (code 2). Rejeu sur la branche locale des trois tests de prévention et de la suite `test_lane.sh`, tout est vert. Aucun build applicatif à jouer.
- Contrats vérifiés à nouveau, code 0. api-mcp, client-mobile et client-angular sans impact. Règle 1b sans objet. Revue indépendante réutilisée sur le même commit. Serena hors périmètre, repli git grep.
- DoD, cinq critères cochés. Commande partagée sans objet. Restent la relecture humaine du diff avant envoi et l’observation des cycles suivants. Aucun changement de chaîne envoyé, aucune PR ouverte, fiche conservée en wip. Aucun EPIC associé.

### Passage 3 (validation finale du 19 décembre 2026) — APPROVED

L’humain a relu le diff de `2ba1ec6a` et autorisé son envoi. Décision consignée en tête de `questions/task-554.md`. La revue anticipée reste valable sur ce commit inchangé. Sur develop, `python3 -B -m unittest -v Tools/lanes/test_wip_playbooks.py` (3/3) et `bash Tools/lanes/test_lane.sh` ont réussi. Les deux fichiers publiés sont identiques à ceux du commit relu.

Aucune reprise de code. Aucune commande partagée créée. Seule la mesure sur les prochains cycles reste à relever. Aucun EPIC associé, /tech-writer sans objet.

## PRs

Plan de contrôle seul, sans PR (règle 5). Commit `2ba1ec6a` intégré par `f3a4bfb4`, présence vérifiée sur `origin/develop` après publication par `lane.sh sync`. Aucune PR fusionnée.

## Amélioration continue

Le contrôle de la règle dans les deux textes et la détection des décomptes globaux sont versionnés dans `Tools/lanes/test_wip_playbooks.py` sur la branche de relecture. La course à la réservation a été contournée par synchronisation du seul journal avant le second essai autorisé. Elle reste possible dans l’outil.

## Merged

- 2026-12-19T14:23Z — `/merge task-554 --i-tested` (humain). Plan de contrôle seul, sans PR : commit `2ba1ec6a`, intégré par
  `f3a4bfb4`, tous deux vérifiés sur `origin/develop`. Rien à merger ni à supprimer.
