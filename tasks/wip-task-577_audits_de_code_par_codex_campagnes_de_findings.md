# todo-task-577 — Audits de code par Codex : campagnes de findings

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : une commande `.claude/commands/`, son playbook `agents/`, un
outil `Tools/audit/` et ses tests, le brief versionné de Codex, le registre `Docs/audits/code/`, `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-20 : « prévoir une task dédiée à la qualité, la recherche de bug ou de défaut ; on n'a
> jamais fait cela avec un agent Codex pour identifier de nouveaux findings ». L'humain a validé la proposition
> ci-dessous le même jour et demandé sa rédaction.
>
> **Exécution** : task du plan de contrôle, **faite à la main sur le poste**, jamais par `/pilote`. L'humain relit le
> diff avant le push sur `develop` (règle d'or 7).

## Ce qui est établi (lecture du 2026-12-20)

- **Les audits passés ont tous été faits par Claude** :
  - l'audit en lecture seule de la messagerie des 12 et 13 novembre 2026 (concurrence et sessions, entrées et
    injections). Il n'a pas de rapport à part : sa trace est l'EPIC `Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md`
    et ses tasks (467 à 476, 530, 538) ;
  - `Docs/audits/client-angular-audit-bugs-20261013.md` ;
  - `Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md`.

  Un second modèle n'a pas les mêmes angles morts. Aucune campagne n'a encore été confiée à Codex.
- **Codex est prêt sur les VM** : installé dans `~/.local/bin/codex`, mis à jour chaque matin sur une VM libre
  (`Tools/devvm/agents-update.sh`), avec un bac à sable bubblewrap (task-553). `/pilote --agent codex` le lance déjà
  par Orca (`worker-start --agent codex --model gpt-6.3-astra --effort high`). Codex suit `AGENTS.md`, qui lui fait lire
  `CLAUDE.md`. Les hooks de `.claude/settings.json` ne s'appliquent pas à Codex.
- **Le modèle de l'étape existe** : `/loadtest-findings` (`agents/loadtest-findings.md`, task-433). Il produit des
  findings confirmés, plausibles ou écartés, tient un registre (`Docs/audits/findings-registry.md`), passe un contrôle
  déterministe de non-confabulation (`findings.py check`) et ne rédige aucune task.
- **Le clone dédié existe** : l'e2e de nuit (`Tools/e2e/nightly.py`) joue dans ses propres clones (`~/e2e-nuit/ws`),
  sans toucher aux clones du couloir. Il pousse son compte rendu par un commit construit hors de l'arbre de travail.
- **Le contre-relecteur existe** : l'agent `reviewer` (`.claude/agents/reviewer.md`, Opus 5.5, lecture seule).

## Objectif

Une **campagne d'audit** confie à Codex la recherche de défauts dans un **périmètre** du code. Elle s'exécute sur une
VM libre et produit des findings prouvés, contre-vérifiés par Claude, que l'humain lit pour choisir ce qui devient une
task. La campagne ne modifie aucun code applicatif et ne rédige aucune task.

La **première campagne** porte sur l'**envoi et les brouillons d'`api-mail`** (rédaction, pièces jointes, envoi SMTP,
accusés, brouillons et leur reprise), là où un défaut coûte le plus au médecin.

## Règles

1. **Une campagne = un périmètre.** Le périmètre est nommé (`envoi-brouillons` pour la première) et décrit dans un
   fichier versionné : dépôts, dossiers, routes, et axes de recherche. Axes par défaut :
   - perte ou duplication de données (envoi, brouillon, pièce jointe) ;
   - erreur de destinataire, de patient ou de boîte ;
   - accès sans verdict de l'opérateur, acte sans auteur réel (règle 14) ;
   - donnée de santé qui fuit dans un journal, une erreur (`detail` RFC 7807, règle 12) ou une réponse ;
   - concurrence, annulation, reprise après panne ;
   - entrées non bornées, cas limites.
2. **Codex chasse sur une VM libre, lancé depuis le poste.** La commande se joue sur le poste, dans la session Orca
   coordinatrice comme `/pilote`. Elle vérifie que la VM est libre, avec les mêmes contrôles que `/pilote` (agent
   installé, `codex login status`), puis lance un worker Codex sur cette VM, par défaut la première VM libre.
   - Modèle et effort : ceux de `/pilote --agent codex`.
   - La durée de la campagne est bornée. `/develop` fixe la borne et la consigne.
   - Codex reçoit un **brief versionné**. Le brief rappelle les règles 1b, 12 et 14 et le format attendu, et interdit
     toute donnée de santé dans le rapport.
3. **Lecture seule, garantie par construction, pas par consigne.**
   - Codex travaille dans des **clones dédiés**, distincts des clones du couloir, comme l'e2e de nuit. Ils sont pris
     au SHA d'`origin/develop` de chaque dépôt audité, consigné dans le rapport.
   - **Ces clones ne peuvent rien pousser** : aucune adresse de push utilisable. Le seul écrit poussé est le rapport,
     par l'outil de la campagne et non par Codex.
   - **Le clone ne contient ni secrets ni jeux de données** : pas de `.env`, pas de `~/.forge-vm.env` lisible depuis
     le bac à sable, pas de jeux `JEUX_TESTS_FULL`, pas de base de boîte. Codex envoie à OpenAI ce qu'il lit :
     seul du code versionné doit y passer (accepté par l'humain le 2026-12-20).
   - Le `## Develop log` démontre ces trois points par une vérification, pas par une affirmation.
4. **Chaque finding porte ses preuves** :
   - le dépôt, le **`fichier:ligne` au SHA audité** et l'extrait cité ;
   - la cause, puis **l'effet pour le médecin** ou la secrétaire, en langage métier ;
   - la gravité : **critique** (perte de donnée, mauvais patient ou destinataire, fuite, accès indu), **majeur**,
     **mineur** ;
   - le verdict :
     - **confirmé** : un test écrit dans le clone jetable **et vu rouge**, joint au rapport (diff du test, commande,
       sortie rouge abrégée). Pour un comportement atteignable par un endpoint, un test d'intégration au sens de la
       règle 1b quand c'est faisable ;
     - **plausible** : raisonnement sur le code, sans preuve exécutée ; ce qui manque pour trancher est écrit ;
     - **écarté** : avec sa raison ;
   - la **prévention** proposée (règle d'or 1) : consigne, test, règle de revue.
5. **Contrôle de non-confabulation, déterministe et bloquant.** Un outil (`Tools/audit/`, tests unitaires) vérifie le
   rapport avant sa publication :
   - chaque `fichier:ligne` existe au SHA cité, et l'extrait cité s'y trouve ;
   - chaque finding confirmé porte un test et sa sortie rouge ;
   - chaque identifiant est unique, au format du registre ;
   - aucun motif de donnée sensible : NIR, INS, adresse MSSanté réelle, jeton, secret. Les motifs sont listés dans
     l'outil.

   Un rapport refusé n'est pas publié. Le refus et sa raison sont consignés.
6. **Contre-vérification par Claude, sur le poste, avant l'humain.** Le rapport brut est publié avec le statut
   « à contre-vérifier ». Sur le poste, l'agent `reviewer` cherche à **réfuter** chaque finding, sans connaître
   l'avis de Codex au-delà du rapport. Pour chacun, il conclut **maintenu**, **requalifié** (verdict ou gravité
   changés) ou **réfuté**, avec sa raison. Le rapport final porte les deux avis. Un désaccord n'est pas tranché par la
   forge : il est présenté à l'humain.
7. **Un registre des findings de code** : `Docs/audits/code/registre.md`.
   - Identifiant `CODE-NNN`, jamais réattribué.
   - Statut : `ouvert`, `task` (l'humain a demandé une task), `corrigé`, `écarté`.
   - Il sert de liste « **déjà connus** » à chaque campagne. Un finding déjà connu est cité comme tel, pas recompté.
   - À la création, il est amorcé avec les défauts des audits passés, sans réécrire leur histoire : l'EPIC E025 et ses
     tasks, `client-angular-audit-bugs-20261013.md`, `recherche-campagne-bugs-weda2-mobile-20261109.md`. Chacun y entre
     avec un renvoi à sa source et son statut actuel.
8. **La campagne ne rédige aucune task et ne corrige rien.** Elle propose ; l'humain choisit ; `/po` rédige. Le
   registre passe en `task` à la création du task file.
9. **Notification** : à la publication du rapport final, un message Telegram par `Tools/notify/notify.sh` (`🔎`,
   périmètre, nombre de findings par verdict, chemin du rapport). Rien d'autre ne part : ni extrait de code, ni
   description de défaut.
10. **Mesure (règle d'or 5)** : `Tools/timing/step.sh` borne l'étape (`--task audit-{AAAA-MM-JJ}-{périmètre}
    --step audit`). Le rapport porte un bilan : findings par verdict et par gravité, part maintenue après
    contre-vérification, part déjà connue, durée. Le registre permet de compter, campagne après campagne, la part
    devenue task.
11. **Retrait (règle d'or 6)** : après trois campagnes, si aucune n'a produit de finding critique ou majeur maintenu
    devenu task, la forge propose le retrait du dispositif, chiffres à l'appui. *Décision PO* : seuil à confirmer par
    l'humain à la relecture du diff.

## Definition of Done

- [ ] Une commande `.claude/commands/{nom}.md` et son playbook `agents/{nom}.md` décrivent la campagne : lancement
      depuis le poste, VM libre, brief, clone dédié, rapport, contrôle, contre-vérification, registre, notification
      *(règles 1, 2, 6, 8, 9)*
- [ ] Le brief versionné de Codex et le fichier du périmètre `envoi-brouillons` existent *(règles 1, 2)*
- [ ] L'outil de `Tools/audit/` prépare le clone dédié et contrôle le rapport, avec des tests unitaires qui passent
      *(règles 3, 5)*
- [ ] Chaque refus du contrôle (`fichier:ligne` absent, extrait faux, confirmé sans rouge, identifiant en double,
      motif sensible) a son cas de test, vu rouge sur un rapport fabriqué *(règle 5)*
- [ ] Le `## Develop log` démontre que le clone d'audit ne peut rien pousser et ne contient ni `.env`, ni jeux
      `JEUX_TESTS_FULL`, ni secret lisible depuis le bac à sable de Codex *(règle 3)*
- [ ] `Docs/audits/code/registre.md` existe, amorcé avec les défauts des trois audits passés, chacun avec sa source et
      son statut *(règle 7)*
- [ ] La première campagne `envoi-brouillons` est jouée sur une VM libre. Son rapport final, contre-vérifié, est publié
      sous `Docs/audits/code/`, et le registre est à jour *(objectif)*
- [ ] La campagne est mesurée sous `--step audit`, et son bilan figure dans le rapport *(règle 10)*
- [ ] `CLAUDE.md` décrit le dispositif en une section courte (commande, hors chaîne, lecture seule, contre-vérification,
      mesure et retrait), et la table des commandes le liste *(règles 8, 10, 11)*
- [ ] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop`

## Manual Test Plan

- Depuis la racine du plan de contrôle : lancer les tests de `Tools/audit/`. Tous passent.
- Fabriquer un rapport fautif (un extrait qui n'existe pas au SHA cité, un finding confirmé sans sortie rouge, un NIR
  de test) : le contrôle le refuse, avec la raison.
- Sur la VM retenue, dans le clone d'audit : `git push` échoue ; `ls -a` ne montre ni `.env` ni jeu de test ; depuis le
  bac à sable de Codex, `~/.forge-vm.env` n'est pas lisible.
- Depuis la session Orca du poste, lancer la campagne `envoi-brouillons`. Vérifier :
  - le worker Codex part sur une VM libre, jamais sur une VM qui a une task en `wip-` ou `review-` ;
  - aucun clone de travail du couloir ne change (`git status` et branche identiques avant et après) ;
  - le rapport brut arrive sous `Docs/audits/code/`, statut « à contre-vérifier » ;
  - après la contre-vérification, chaque finding porte les deux avis, et le registre est à jour ;
  - le message Telegram ne contient que le périmètre, les compteurs et le chemin.
- Lire le rapport final : chaque finding confirmé se rejoue (commande du test, sur le SHA cité) et donne le rouge annoncé.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit ; la campagne cherche des écarts, elle n'en
  corrige aucun.
- **INS** : non applicable. Aucune donnée patient lue ni produite ; le contrôle refuse tout NIR ou INS dans le rapport.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Le journal de mesure ne porte que l'identifiant de la campagne, l'étape et des
  durées.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Aucune donnée de santé : le clone d'audit ne contient que du code versionné, sans jeux de
  données ni base.
- **AIPD / impact RGPD** : inchangé. Le code lu par Codex part chez OpenAI (accepté par l'humain le 2026-12-20) ; il ne
  contient aucune donnée personnelle. Le clone dédié garantit qu'aucun secret ni jeu de données n'y figure (règle 3).

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. Les preuves sont
  les tests de l'outil de contrôle et la première campagne jouée.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent.
- **Hors chaîne** : la campagne n'est jamais appelée par `/start`, `/forge` ni `/pilote` (règle 13 inchangée). Elle ne
  réserve pas de task par `lane.sh claim`, mais elle ne doit jamais prendre une VM qui en a une en cours.
- **Pilotage** : `**Repos**: forge`. Task faite à la main sur le poste ; diff relu par l'humain avant le push.
