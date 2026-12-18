> **Résolu — A** (décision humaine du 2026-12-18) : les cinq versions montent, chacune avec une divergence temporaire `mobile` vers task-544 ; accord recopié dans l'encadré du task file. Relance `/pilote --reprendre task-542` sur forge-1.

# task-542 — divergence `mobile` de cinq scénarios e2e : accord requis

**Étape** : `/develop`, fin d'implémentation, couloir forge-1, 2026-12-17. Le code est écrit, vert et poussé ; la chaîne
s'arrête avant `/review --code` sur ce seul point, comme le prévoit l'encadré « Arbitrage humain à confirmer avant
`/start` » du task file.

## Ce qui est fait

- client-angular `feat/hpf-task-542-vue-email-du-poste-une-information-un` @d3f07ee0 : build weda2 vert, `mss-lib`
  2 713 tests et `weda2` 2 686 tests verts, 21 mutations vues rouges (détail dans le `## Develop log`).
- api-mail @62ce0aaf : catalogue, E2E-DETAIL-004 v3 et E2E-WEDA-002 v3 (weda2 seul, mobile « non-applicable »).
- Le code weda2 de E2E-BIO-001, BIO-003, BIO-007, RING-002 et DETAIL-006 est déjà adapté au nouveau détail (étapes de
  la carte « Traitement », plus de pastille de statut ni de grand anneau). **Leur version au catalogue n'a pas bougé.**

## La décision

Ces cinq scénarios sont **requis sur les deux clients**. Leur texte nomme un emplacement de weda2 qui change ; le
mobile ne change qu'avec task-544.

- **A (proposé par le task file)** : monter les cinq versions (BIO-001 v5, BIO-003 v3, BIO-007 v3, RING-002 v2,
  DETAIL-006 v2) et déclarer sur chacun une **divergence temporaire `mobile`** : raison « le mobile adopte le bloc
  « Traitement » avec task-544 », tâche `task-544`. La parité de nuit les exempte jusqu'à task-544.
- **B** : ne rien monter. Les cinq gardent leur version et leur texte actuel ; le test weda2 adapté reste rattaché à
  l'ancienne version. Le texte du catalogue décrit alors un emplacement que weda2 n'a plus.

Sans accord écrit, la forge n'écrit aucune divergence (décision de l'humain seul, catalogue e2e).

## Pour reprendre

Écrire « Résolu — A » (ou B) en tête de ce fichier, recopier l'accord dans l'encadré du task file, puis
`/pilote --reprendre task-542`. `/develop --reprise` monte les versions et écrit les divergences, puis la chaîne
reprend à `/review --code`.
