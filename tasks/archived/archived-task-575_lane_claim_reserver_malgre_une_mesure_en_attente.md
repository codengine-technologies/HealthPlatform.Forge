# todo-task-575 — lane.sh claim : réserver malgré une mesure en attente

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : `Tools/lanes/lane.sh`, `Tools/lanes/test_lane.sh`, et le
playbook ou `CLAUDE.md` si le comportement visible change)*
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-20, transmise par le coordinateur `pilote-forge` : rendre `Tools/lanes/lane.sh claim` sûr
> face aux écritures simultanées du journal de mesure `metrics/timings.jsonl`.

## Ce qui est établi (lecture du 2026-12-20)

- **Le symptôme** : à l'étape 4b de `/start`, `Tools/lanes/lane.sh claim {task-id}` rend le code 1 avec
  « lane.sh : conflit en fusionnant origin/develop dans le plan de contrôle — fusion annulée ». Rien n'est réservé, la
  task reste en `todo-*`, le worker écrit `questions/{task-id}.md` et s'arrête. Une relance passe.
- **Les occurrences** :
  - task-512, 2026-12-11, forge-1 (note de session de la VM) ;
  - task-554, 2026-12-19, relancée ;
  - task-559, 2026-12-19, forge-4 (`questions/task-559.md`) : `origin/develop` passé de `750ca751` à `3e663853`,
    avec cinq ajouts au journal, entre la mise à jour et la réservation ;
  - task-574, 2026-12-20, forge-2 (`questions/task-574.md`).

  Plus il y a de VM qui démarrent ensemble, plus l'arrêt revient.
- **La cause** :
  - `/start` borne son étape par `Tools/timing/step.sh start --task {task-id} --step start`
    (`.claude/commands/start.md`, « Instrumentation »). Cette commande ajoute une ligne à `metrics/timings.jsonl`,
    **non commitée**, avant l'étape 4b.
  - `cmd_claim` appelle `merge_origin` (`git merge -q --no-edit origin/develop`) sur cet arbre de travail sale. Si
    `origin/develop` a reçu d'autres lignes du journal entre-temps, git refuse la fusion : elle écraserait un fichier
    modifié localement. `merge_origin` l'annule et rend 1.
  - La fusion `union` du `.gitattributes` protège les lignes **commitées** de part et d'autre. Elle ne protège pas une
    ligne en attente dans l'arbre de travail. `git read-tree -n -m -u HEAD origin/develop` confirme le refus sur
    `metrics/timings.jsonl` (task-574).
- **Ce qui ne pose pas problème** : `cmd_sync` embarque toujours le journal dans son commit **avant** `merge_origin`
  (task-539). Sa fusion ne rencontre donc jamais une ligne en attente. Seul `claim` fusionne sur un journal sale.
- **Le contournement à la main**, connu depuis task-512 : `git stash push metrics/timings.jsonl`, puis `lane.sh claim`,
  puis `git stash pop`. Aucun playbook ne l'impose, et il ne vaut que pour l'agent qui y pense.

## Objectif

`lane.sh claim` réserve la task quand la seule modification locale est une ligne de mesure en attente, même si
d'autres couloirs ont poussé des lignes dans `metrics/timings.jsonl` depuis la dernière mise à jour. La course
disparaît des démarrages simultanés, sans qu'un agent ait à y penser. Aucune ligne de mesure n'est perdue.

## Règles

1. **Le remède est au choix de `/develop`.** Par exemple :
   - mettre les mesures en attente hors de l'arbre pendant la fusion, puis les remettre ;
   - les commiter avant la fusion, comme le fait déjà `cmd_sync`.

   Piste du worker de task-574. Le `## Develop log` dit le remède retenu et pourquoi.
2. **Aucune ligne de mesure perdue ni dupliquée.** Après la réservation, le journal local contient chaque ligne
   distante une fois, et chaque ligne locale en attente une fois, commitée ou en attente. C'est vrai aussi quand la
   réservation échoue : code 3, code 4, push refusé puis retenté, ou réseau.
3. **Les verrous ne changent pas.**
   - Code **3** : la task n'est plus en `todo-*`, un autre couloir l'a prise.
   - Code **4** : un porteur de contrat (`dtos-mss`, `sdk`, `interop-cda`) est déjà pris.
   - Le push sur `origin/develop` fait toujours foi, avec ses cinq essais.
   - Le code de sortie et le message de chaque cas restent ceux d'aujourd'hui. La task n'est jamais réservée sans un
     push réussi.
4. **Seul le journal de mesure est toléré.** Une autre modification locale qui entre en conflit avec `origin/develop`,
   un task file ou un outil par exemple, donne toujours le code 1 et la fusion annulée. Le correctif ne doit pas
   masquer un vrai conflit. Il ne doit pas non plus commiter des fichiers que l'appelant n'a pas nommés, hormis le
   journal.
5. **Prévention (règle d'or 1)** : un test déterministe de `Tools/lanes/test_lane.sh` (ou d'un fichier voisin, joué par
   la même commande) reproduit la course, sans réseau ni attente :
   - le couloir A porte une ligne locale non commitée dans `metrics/timings.jsonl` ;
   - le couloir B pousse de nouvelles lignes du journal sur l'origin ;
   - A lance `claim`.

   Le test est vu **rouge** sur le `lane.sh` actuel (code 1), puis vert. Il vérifie la règle 2 (lignes comptées), puis
   la règle 4 avec un vrai conflit sur un autre fichier (toujours code 1).
6. **Le contournement manuel disparaît** : si le stash à la main n'est plus utile, la note de session qui le décrit sur
   les VM (`lane-claim-dirty-timings`) est retirée, ou marquée périmée, par le couloir qui joue la task. La mémoire de
   session n'est pas versionnée, et chaque VM garde sa copie : le `## Develop log` le signale pour les autres couloirs.

## Definition of Done

- [x] `lane.sh claim` réserve la task quand seule une ligne de `metrics/timings.jsonl` est en attente et qu'`origin/develop`
      a reçu d'autres lignes du journal *(règle 1)*
- [x] Test de course déterministe dans `Tools/lanes/test_lane.sh`, ou à côté et joué par la même commande, vu **rouge**
      sur le `lane.sh` actuel puis vert, rouge et vert consignés au `## Develop log` *(règle 5)*
- [x] Le test compte les lignes du journal après la réservation : chaque ligne distante et chaque ligne locale une fois
      *(règle 2)*
- [x] Le test garde un vrai conflit sur un autre fichier en code 1, fusion annulée *(règle 4)*
- [x] Les cas existants de `bash Tools/lanes/test_lane.sh` restent verts, notamment les codes 3 et 4 et le push refusé
      puis retenté *(règle 3)*
- [x] `.claude/commands/start.md` (étape 4b), `CLAUDE.md` (« Couloirs parallèles ») et l'en-tête de `lane.sh` sont mis à
      jour si le comportement visible change, par exemple si `claim` commite désormais le journal. Sinon, la relecture
      est consignée au `## Develop log`
- [x] Le `## Develop log` dit si la note de session `lane-claim-dirty-timings` est retirée ou périmée *(règle 6)*
- [x] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop` (changement de la chaîne)
- [ ] Mesure (règle d'or 5) : avant, quatre arrêts en dix jours (task-512, task-554, task-559, task-574). Après, aucun
      `questions/task-*.md` sur ce motif dans les cycles suivants : `grep -l "conflit en fusionnant origin/develop"
      questions/*.md`, relu

## Manual Test Plan

- Sur une VM, depuis la racine du plan de contrôle : `bash Tools/lanes/test_lane.sh`. Tous les cas sont `ok`, dont le
  nouveau cas de course.
- Remettre le `lane.sh` d'avant (`git show origin/develop~N:Tools/lanes/lane.sh` dans une copie jetable), puis
  rejouer le test sur cette copie : le cas de course est `FAIL`, avec le code 1.
- Reproduction à la main, dans le bac à sable du test ou dans deux clones jetables d'un origin nu :
  1. ajouter une ligne à `metrics/timings.jsonl` dans le clone A, sans commit ;
  2. pousser deux lignes depuis le clone B ;
  3. lancer `lane.sh claim task-…` dans A ;
  4. vérifier le code 0, la task en `wip-*` sur l'origin, et les trois lignes, une fois chacune, dans le journal de A.
- Après diffusion : lancer `/pilote` sur deux ou trois tasks à la fois. Aucune réservation ne s'arrête sur
  « conflit en fusionnant origin/develop ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit.
- **INS** : non applicable. Aucune donnée patient manipulée.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Le journal de mesure ne porte que des identifiants de task, des étapes et des durées,
  aucune donnée de santé.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Aucune donnée de santé.
- **AIPD / impact RGPD** : inchangé. Aucun traitement de données personnelles.

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. La preuve est le test
  de course de la règle 5.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent.
- **Changement de la chaîne** : `claim` est appelé par chaque `/start` de chaque couloir. Le changement doit rester
  compatible : mêmes codes de sortie, même chemin imprimé. Il peut alors se pousser avec des tasks en vol, et chaque
  couloir le récupère au `pull.sh` suivant. S'il ne l'est pas, il se pousse quand aucun couloir n'a de task en `wip-`
  ni `review-` (`/status`).
- **Pilotage** : `**Repos**: forge`, donc `/pilote` sérialise cette task avec toute autre task du plan de contrôle.

## Branches

> client-angular  basculé : feat/hpf-task-551-couleurs-de-la-charte-lot-3-detail-du (task-551 en archived-) → feature/nova-mss-weda-integration @54f54a75
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)

- `forge` sur `develop` (règle 5), réservation par forge-3 après mise à l’écart temporaire du seul journal selon la note de session. Synchronisation par claim, mesure restaurée une fois. Aucun dépôt applicatif.

## Timings

*(généré par `tools/timing/report.sh --task task-575 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 43 s | — | — | — | — |
| /develop | ok | 3 min 44 s | — | 5 (42 s) | — | forge 0B/5T |
| /review-code | ok | 1 min 20 s | — | — | — | — |
| /sonar | skipped | 0.3 s | — | — | — | api-mail non touché |
| /lint-angular | skipped | 0.3 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.4 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.4 s | — | — | — | aucune voie touchée |
| /review | ok | 34 s | — | 2 (10 s) | — | forge 0B/2T, plan de contrôle sans PR |
| /tech-writer | skipped | 0.1 s | — | — | — | aucun EPIC lié |
| **Total cycle** | | **6 min 24 s** | **0 (0.0 s)** | **7 (52 s)** | **0 (0.0 s)** | |

## Develop log

- Dépôt forge, commit local ee6c91ef78ea. Aucun changement de contrat, de paquet, de client ou d’endpoint.
- Avant la première fusion, `claim` réutilise `commit_paths` pour isoler le seul journal modifié dans un commit local. La fusion union traite les deux historiques. Le retour en arrière d’une réservation refusée conserve ce commit. Les cinq essais et le push qui fait foi restent inchangés.
- Rouge sur la version initiale et confirmé avec la suite finale dans une copie jetable de 51a5bada. A ajoute une ligne, B en pousse deux, la réservation 105 renvoie 1 au lieu de 0 et les deux mesures distantes manquent dans A.
- Vert sur la correction, 56 contrôles de `bash Tools/lanes/test_lane.sh`. Chemin de sortie et réservation distante vérifiés, chaque ajout compté une fois. Codes 3 et 4 avec mesures concurrentes, premier push refusé puis accepté, origine inaccessible, index tiers isolé et conflit réel sur Tools/e.txt avec code 1, travail conservé et fusion annulée. Les 3 tests de `Tools/lanes/test_wip_playbooks.py`, les deux `bash -n` et `git diff --check` passent.
- Observation hors périmètre sur le reset existant après refus du push. Un fichier tiers indexé peut revenir non indexé, contenu conservé. Le test d’isolation vérifie donc le commit de mesure en cas de fetch impossible, séparément du réessai.
- En-tête, étape 4b de /start et Couloirs parallèles relus et mis à jour. Note lane-claim-dirty-timings et index local marqués périmés avec task-575 sur forge-3. Chaque autre VM garde sa propre copie.
- Mesure avant diffusion, quatre arrêts en dix jours, dont trois fichiers au grep (554, 559, 574) et une note locale (512). Après diffusion, surveiller les nouveaux cas aux démarrages simultanés. Diff ee6c91ef validé tel quel par l’humain le 20 décembre 2026 avant push (règle d’or 7).
- Serena : indisponible (hors périmètre applicatif), repli git grep. frontend-design : sans objet. Passe qualité et marqueur vert applicatifs sans objet pour forge. Prochaine étape après validation humaine et publication, /review task-575 --code.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- forge approved at `ee6c91ef78eaff961a898622caaf67333adbc45b`, publié sur develop après validation humaine. Quatre fichiers relus, une suggestion, aucun bloquant.
- Relecteur : reviewer indisponible (type Claude absent dans Codex), repli sur un agent généraliste indépendant en lecture seule. Serena : indisponible (hors périmètre applicatif), repli git grep.
- `Tools/lanes/lane.sh` isole les mesures avant la fusion et conserve le verrou, les diagnostics de réservation et les cinq essais. Documentation cohérente dans `CLAUDE.md` et le playbook de démarrage.
- Règle 1b sans objet. La course de réservation est prouvée sur de vrais dépôts Git par `Tools/lanes/test_lane.sh`, code 1 avant correction puis 0 avec comptage des lignes et refus préservés.
- Suggestion non bloquante, `Tools/lanes/lane.sh:215`. L’extraction fixe de l’aide sans argument s’arrête désormais avant le code 4. Étendre l’aide jusqu’au code 64 et vérifier son rendu lors d’une prochaine modification. Aucun changement du diagnostic de claim.
- `contract_impact.py check` retourne 0. Avertissements de lecture tolérante sur la référence mobile (14 champs) et Angular (13 champs).
  - api-mcp : aucun impact
  - client-mobile : aucun impact
  - client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Aucun changement des quatre fichiers depuis ee6c91ef. Rejeu complet des 56 contrôles de réservation et synchronisation et des 3 tests de playbooks, tous verts. Aucun build applicatif. Contrôle de contrats rejoué, mêmes avertissements de référence.
  - api-mcp : aucun impact
  - client-mobile : aucun impact
  - client-angular : aucun impact
- Serena : indisponible (hors périmètre applicatif), repli git grep. Aucune reprise. Aucune voie E2E touchée, aucun EPIC lié.
- Huit critères vérifiés. Critère d’observation après diffusion différé aux prochains cycles simultanés. Au contrôle du 20 décembre, le grep ne retrouve que les trois fichiers historiques (554, 559, 574).
- Amélioration continue. Le test de course prévient la récidive. La mémoire de forge-3 consigne aussi le contrôle de l’aide sans argument et de l’index après refus de push.

## Sonar log

- skipped — api-mail non touché.

## Lint log

- skipped — client-angular non touché.

## Lint mobile log

- skipped — client-mobile non touché.

## E2E log

- skipped — aucune voie touchée.

## PRs

- Aucune. Plan de contrôle publié sur `develop` après validation humaine de `ee6c91ef` (règle 5 et règle d’or 7).

## Merged

- **Date** : 2026-12-20, par `/merge task-575 --i-tested` (HAG : validation attestée par l'humain)
- **forge** (plan de contrôle) : aucune PR (règle 5) ; correctif `ee6c91ef` déjà sur `origin/develop` (`lane.sh`, `test_lane.sh`, `start.md`, `CLAUDE.md`)
- **Nuit e2e** : nuit du 2026-12-20 verte (`nightly.py merge-check`)
- **Branches** : aucune branche de task à supprimer
- **CI develop** : sans objet (aucun dépôt applicatif)
- **Staging** : aucune
