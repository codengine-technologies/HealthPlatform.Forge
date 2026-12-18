> **Résolu** — divergence temporaire `mobile` d'E2E-BIO-011 accordée (décision humaine du 2026-12-17), accord recopié dans l'encadré du task file. Relance `/pilote --reprendre task-543` sur forge-2.

# task-543 — divergence temporaire `mobile` d'E2E-BIO-011 : accord humain requis

**Étape** : `/develop` (couloir forge-2), le 2026-12-17.

## La question

La task demande, avant tout, un accord écrit de l'humain (encadré « Arbitrage humain à confirmer avant `/start` ») :
E2E-BIO-011 est `requis` sur les deux clients, mais le mobile n'aura le bouton « Hors norme · N » qu'avec task-544.
Sans divergence temporaire `mobile`, `/e2e` bloquera la PR (scénario requis absent de la suite mobile). La forge ne
pose jamais une divergence d'elle-même, et l'accord n'est pas écrit dans le task file.

**Accordez-vous la divergence temporaire `mobile` d'E2E-BIO-011 ?**
- raison : « le mobile adopte le bouton « Hors norme · N » avec task-544 »
- tâche : `task-544`

## Ce qui est déjà fait

Tout le reste de la task est fait, poussé et vert (détail dans le `## Develop log`) :
- weda2 : branche `feat/hpf-task-543-biologie-anomalies-comptees-une-fois`, commit 5bce5a29, build et `npm test` verts ;
- api-mail : même branche, commit a0112a1c (catalogue seul : E2E-BIO-011 v1, `mobile: requis`, `angular: requis`) ;
- E2E-BIO-011 vu rouge sur le code d'avant, puis vert avec le socle et E2E-BIO-003, 008, 009, 010 sur weda2.

## Pour reprendre

- **Oui** : écrire l'accord dans le task file (par exemple sous l'encadré : « Accordé par l'humain le {date} »),
  puis `/pilote --reprendre task-543` (ou `/develop task-543` à la main). La reprise ajoute au catalogue le bloc
  `divergences: mobile: { raison, tache: task-544 }` et enchaîne `/review --code`.
- **Non** : dire ce que vous préférez (par exemple `mobile: requis` sans divergence, en jouant task-544 avant le
  merge, ou le scénario limité à `angular`) ; la task reste en `wip-`.
