# todo-task-521 — Forge : la reprise cherche la cause avant de corriger, et peut contester un constat faux

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : racine du workspace, hors table des repos de code — `agents/develop.md`, `.claude/commands/develop.md`, `.claude/commands/review.md`, `.claude/agents/reviewer.md`, `CLAUDE.md`)*
**Dependencies**: aucune
**Priorité**: 2. Vise les bloquants nés d'un correctif, premier poste de durée des cycles longs (task-449, task-479).

> **Mode d'exécution.** Le plan de contrôle n'est pas un repo de code de la table : `/start` n'y crée pas de branche
> et `/develop` ne le prend pas en charge. Cette task est implémentée **dans une session Claude, à la demande de
> l'humain**, qui **relit le diff avant le push** sur `develop` (règle 5 : le plan de contrôle se pousse sans PR). Elle
> modifie la chaîne elle-même, d'où cette relecture explicite (règle d'or 7). Comme elle change ce que `/review --code`
> attend du `## Develop log`, elle se pousse quand aucun couloir n'a de task en `wip-` ni `review-` (`/status`).

> **Origine.** Demande humaine du 2026-12-11, après l'analyse du framework `obra/superpowers` (MIT) : reprendre deux de
> ses idées, celle du skill `receiving-code-review` (vérifier un constat avant de le corriger, le contester preuve à
> l'appui s'il est faux) et celle du skill `systematic-debugging` (« pas de correctif sans recherche de la cause » ;
> après des correctifs ratés, remettre la conception en question). On ne reprend ni le plugin ni son texte, seulement
> ces deux mécanismes, réécrits dans nos playbooks.

## Ce qui est établi

- **Une reprise n'a que deux issues.** `agents/develop.md`, « Mode reprise », points 1 à 3 : chaque constat de
  `#### À corriger par la reprise` est corrigé test d'abord, ou, s'il demande une décision, la reprise s'arrête sur
  `questions/`. Rien n'est prévu pour un constat **faux** (faux positif du relecteur, homonyme pris pour un appelant,
  comportement déjà couvert par un test qu'il n'a pas vu). La reprise le « corrige » donc quand même : code inutile,
  voire défaut introduit, et une reprise dépensée.
- **Le relecteur se sait contestable, mais personne ne conteste.** `.claude/agents/reviewer.md` : « Un bloquant doit
  tenir devant un développeur qui le conteste : cite la ligne et le cas. » La chaîne ne prévoit aucun développeur qui
  le fasse.
- **Une contestation compte déjà dans le mécanisme de récidive.** `.claude/commands/review.md`, étape 6 : un constat
  revenu est marqué « (récidive) », toléré une fois ; revenu une seconde fois, il arrête la chaîne (règle 13). Une
  contestation rejetée peut donc s'y ranger sans nouveau garde-fou.
- **Le correctif arrive avant la cause.** Le point 6 du mode reprise (« relire le correctif comme un correctif »,
  task-449) contrôle **après coup** ce qu'un correctif a cassé. Rien n'exige, **avant** de corriger, d'écrire pourquoi le
  code produit le défaut ni où d'autre la même cause agit. Cas connus :
  - task-449 : B3 → B4, S4 → B1, S1 → B2, trois bloquants nés du correctif précédent (8 h 34 de cycle) ;
  - task-487 : B2 revenu, « correctif partiel, cause identifiée » après coup.
- **Base de mesure approximative** (relevé grep du champ `**Reprises**:` dans `tasks/` et `tasks/archived/`, task-449 à
  task-508, à refaire proprement dans la DOD) : 24 tasks avec au moins une reprise, 61 reprises au total, médiane 2,
  maxima 9 (task-479), 7 (task-449), 6 (task-462). Un tour de reprise (`/develop --reprise` puis `/review --code`)
  coûte environ 15 min en médiane (10 + 5, `metrics/timings.jsonl`, task-478 à task-509).
- **Ce que disent les task files** (relevé du 2026-12-11, task-449 à task-508), et qui fixe l'ordre des priorités :
  - **Bloquants nés d'un correctif : fréquents.** Neuf task files en portent la trace (task-449, 456, 459, 462, 479,
    486, 492, 494, 507). C'est le défaut que vise d'abord cette task.
  - **Constats faux dans une reprise : aucun cas trouvé.** Les faux positifs relevés viennent de Sonar ou de
    `contract_impact.py`, qui ont déjà leur traitement. La contestation est donc une issue de secours, pas le gain
    attendu.
  - **Récidives : rares.** Trois marques « (récidive) » en 60 tasks (task-462 ×2, task-494 ×1).
- **Le cas le plus coûteux échappe au mécanisme de récidive.** task-479 (9 reprises), passage 3 : « le correctif de R1
  a introduit deux bloquants. Ce ne sont pas des récidives : ce sont de nouveaux défauts du même code. » La chaîne
  S3 → R1 → F1/F2 → B1/B2 ne compte aucune récidive. La forge a changé d'approche d'elle-même au passage 4 (parseur
  maison remplacé par AngleSharp), après trois tours. Un déclencheur fondé sur la seule récidive ne s'y serait jamais
  déclenché.

## Objective

Trois changements, par ordre d'importance :

1. **La cause avant le correctif.** Avant de corriger un défaut, la reprise écrit pourquoi le code le produit et où
   d'autre la même cause agit, puis corrige chaque site. C'est le gain attendu : moins de bloquants nés d'un correctif.
2. **La conception remise en question dès qu'un correctif en fait naître un autre.** Quand la revue trouve un nouveau
   bloquant né du correctif précédent dans le même composant, ou quand un constat revient (récidive), la reprise ne fait
   plus de correctif local : elle remet d'abord en question la conception qui produit ces défauts. Sur task-479, ce
   déclencheur aurait joué au passage 3 au lieu du changement d'approche spontané du passage 4.
3. **Une issue de secours pour un constat faux.** La reprise vérifie chaque constat avant d'y toucher. Un constat établi
   faux, preuve à l'appui, est **contesté** au lieu d'être corrigé ; la revue `--code` suivante tranche. Aucun cas n'a été
   relevé à ce jour : cette issue évite qu'un faux positif futur coûte un correctif inutile, elle n'est pas l'objectif de
   la task.

Effet attendu, mesuré : moins de bloquants nés d'un correctif par task, et des cycles extrêmes raccourcis (task-449,
task-479 : 2 à 4 tours de reprise en moins, soit 30 à 60 min). Peu de changement attendu sur une task ordinaire à une ou
deux reprises.

## Definition of Done

- [ ] **Mesure avant** (règle d'or 5) : par task, de task-449 à la dernière task terminée, nombre de reprises,
      **bloquants nés d'un correctif** (constat que la revue attribue au correctif de la reprise précédente), bloquants
      revenus (« récidive ») et durée de cycle (`report.sh --last N`). Tableau consigné dans le `## Develop log` de cette
      task, avec la commande ou la méthode de relevé qui l'a produit.
- [ ] **La revue qualifie l'origine d'un bloquant** (`.claude/commands/review.md`, revue `--code` après reprise, et
      `.claude/agents/reviewer.md`) : chaque nouveau bloquant porte la mention « (né du correctif de {id}) » quand il
      vient du diff de la reprise précédente. C'est ce marquage qui rend le compteur ci-dessus relevable sans relecture.
- [ ] **Vérification avant correction** (`agents/develop.md`, mode reprise) : pour chaque constat, la reprise établit
      d'abord s'il est vrai : appelants réels (Serena, sinon `git grep`), test existant qui couvre déjà le cas, ou test
      nouveau qui reproduit le défaut. La commande ou le test et son résultat sont cités.
- [ ] **Issue « constat contesté »** : un constat établi faux n'est pas corrigé. Le `## Develop log` porte, sous
      `### Reprise N après /review`, une ligne `Contesté : {id} — {pourquoi le constat est faux} — preuve : {commande et
      résultat, ou test et son verdict}`. Le code n'est pas modifié pour ce constat. Un test écrit pour la preuve reste
      dans la branche.
- [ ] **Ce qui ne se conteste jamais**, écrit dans le playbook : un test exigé nommément par la revue (task-462), un
      constat qui relève d'une règle non négociable (1b, 7c.5, 12, 14, HAG), et les items `#### Arbitrage humain`. Une
      préférence ou un doute ne suffit pas : sans preuve, le constat se corrige.
- [ ] **La revue tranche** (`.claude/commands/review.md`, revue `--code` après reprise, et `.claude/agents/reviewer.md`) :
      chaque contestation reçoit un verdict écrit dans le `## Code Review Summary` : `Contestation {id} : acceptée —
      {raison}` (constat clos) ou `rejetée — {raison}` (le constat revient dans `#### À corriger par la reprise`, marqué
      « (récidive) », et suit la règle 13 : toléré une fois, revenu une seconde fois il arrête la chaîne). Le relecteur
      indépendant reçoit la preuve et la juge lui-même ; la forge ne lui transmet pas sa conclusion.
- [ ] **Cause avant correctif** (`agents/develop.md`, mode reprise) : avant de corriger un défaut de code, la reprise
      écrit dans le `## Develop log` une ligne `Cause : {pourquoi le code produit ce comportement} — agit aussi : {autres
      sites, ou « aucun » avec la recherche qui le montre}`. Le correctif couvre chaque site listé, ou dit pourquoi un
      site est hors de la task.
- [ ] **La conception d'abord, dès le premier bloquant né d'un correctif** : un constat marqué « (récidive) » **ou**
      « (né du correctif de …) » dans le même composant ne reçoit pas un correctif local de plus. La reprise écrit
      `Conception : {ce qui, dans la structure du code, reproduit ces défauts} — {changement retenu}` avant de corriger
      (exemple de référence : task-479, parseur HTML maison remplacé par AngleSharp). Si le changement dépasse la task
      (autre module, règle 6), elle s'arrête sur `questions/`.
- [ ] **Restitution** : la PR de la task porte une section « Constats contestés » (constat, preuve, verdict de la
      revue) quand il y en a au moins un ; le rapport de fin de cycle donne le nombre de contestations acceptées et
      rejetées.
- [ ] **Épreuve du playbook, vue rouge** (méthode de `writing-skills`) : sur une task archivée, une liste de reprise
      fabriquée contient un constat vrai et un constat faux (par exemple un « appelant non mis à jour » qui est un
      homonyme). Un sous-agent joue la reprise **avec le playbook d'avant** : il corrige les deux (rouge attendu, son
      raisonnement consigné). Le même scénario **avec le playbook modifié** : il corrige le vrai, écrit la cause, et
      conteste le faux avec une preuve, sans toucher au code. Un second scénario rejoue la liste du passage 3 de
      task-479 (F1/F2 nés du correctif de R1) : avec l'ancien playbook, un correctif local de plus (rouge attendu) ;
      avec le nouveau, une ligne `Conception :` écrite avant tout correctif. Les transcriptions sont résumées dans le
      `## Develop log`. Aucun push, aucune branche de code modifiée : l'épreuve travaille dans un clone jetable.
- [ ] **Documentation** : `agents/develop.md` (mode reprise), `.claude/commands/develop.md` si le mode reprise y est
      résumé, `.claude/commands/review.md` (étape 6 et revue après reprise), `.claude/agents/reviewer.md` (mention « né
      du correctif », jugement des contestations), `CLAUDE.md` (règle 13, « Reprise automatique après revue » : la règle
      « cause avant correctif », le déclencheur « conception d'abord » et l'issue « constat contesté »).
- [ ] **Mesure après** (règle d'or 5) : sur les 10 premières tasks à reprise qui suivent le push, mêmes chiffres que la
      mesure avant. **Critère de succès** : le nombre de bloquants nés d'un correctif par task baisse, et la médiane des
      reprises ne monte pas. Les contestations se comptent à part (acceptées, rejetées) : plus d'une sur deux rejetée,
      l'issue se discute avec l'humain (la forge conteste à tort). Si les bloquants nés d'un correctif ne baissent pas,
      les règles « cause » et « conception » se revoient avec l'humain ou se retirent (règle d'or 6).

## Manual Test Plan

- Relire le diff du plan de contrôle : les quatre fichiers de playbook et `CLAUDE.md`. Vérifier que la liste « ne se
  conteste jamais » cite bien 1b, 7c.5, 12, 14, HAG, les tests exigés par la revue et les arbitrages humains.
- Lire, dans le `## Develop log` de cette task, l'épreuve rouge puis verte : avec l'ancien playbook, le constat faux est
  « corrigé » ; avec le nouveau, il est contesté et sa preuve est une commande ou un test réellement joué.
- Lire le second scénario de l'épreuve (task-479, passage 3) : avec le nouveau playbook, la ligne `Conception :` précède
  tout correctif.
- Sur la première task réelle qui passe par une reprise après le push : vérifier dans son `## Develop log` une ligne
  `Cause :` par défaut corrigé ; dans son `## Code Review Summary`, la mention « (né du correctif de …) » sur tout
  bloquant venu de la reprise ; et, s'il y a une contestation, son verdict.
- Lire le tableau « mesure avant » et vérifier un chiffre au hasard contre `report.sh --task {id}`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de la forge, sans fonction pour le médecin
- **Vague Ségur** : hors Ségur — idem
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — aucune donnée patient
- **Authentification PS** : non applicable
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucun acte de production ; la traçabilité visée est celle du cycle de la forge
  (`## Develop log`, `## Code Review Summary`)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — playbooks et journaux de la forge, aucune donnée de santé ; l'épreuve travaille sur une
  task archivée, dans un clone jetable, sans base ni boîte
- **AIPD / impact RGPD** : inchangé — aucune donnée personnelle
