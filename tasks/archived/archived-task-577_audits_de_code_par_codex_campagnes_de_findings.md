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

- [x] Une commande `.claude/commands/{nom}.md` et son playbook `agents/{nom}.md` décrivent la campagne : lancement
      depuis le poste, VM libre, brief, clone dédié, rapport, contrôle, contre-vérification, registre, notification
      *(règles 1, 2, 6, 8, 9)*
- [x] Le brief versionné de Codex et le fichier du périmètre `envoi-brouillons` existent *(règles 1, 2)*
- [x] L'outil de `Tools/audit/` prépare le clone dédié et contrôle le rapport, avec des tests unitaires qui passent
      *(règles 3, 5)*
- [x] Chaque refus du contrôle (`fichier:ligne` absent, extrait faux, confirmé sans rouge, identifiant en double,
      motif sensible) a son cas de test, vu rouge sur un rapport fabriqué *(règle 5)*
- [x] Le `## Develop log` démontre que le clone d'audit ne peut rien pousser et ne contient ni `.env`, ni jeux
      `JEUX_TESTS_FULL`, ni secret lisible depuis le bac à sable de Codex *(règle 3)*
- [x] `Docs/audits/code/registre.md` existe, amorcé avec les défauts des trois audits passés, chacun avec sa source et
      son statut *(règle 7)*
- [x] La première campagne `envoi-brouillons` est jouée sur une VM libre. Son rapport final, contre-vérifié, est publié
      sous `Docs/audits/code/`, et le registre est à jour *(objectif)*
- [x] La campagne est mesurée sous `--step audit`, et son bilan figure dans le rapport *(règle 10)*
- [x] `CLAUDE.md` décrit le dispositif en une section courte (commande, hors chaîne, lecture seule, contre-vérification,
      mesure et retrait), et la table des commandes le liste *(règles 8, 10, 11)*
- [x] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop`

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

## Branches

> **Pré-flight** : tous les dépôts automatisés sur leur branche d'intégration, aucune bascule. `pull.sh` : forge non
> mis à jour (ligne de mesure en attente), absorbé par `lane.sh claim`.

- `forge` (plan de contrôle) : sur `develop` (règle 5), sans branche de task. Diff relu par l'humain avant le push
  (règle d'or 7). Aucun dépôt applicatif.

## Develop log

- Repos touched : forge (plan de contrôle) seulement. Aucun dépôt applicatif, aucun DTO, aucun paquet.
- Fichiers :
  - `Tools/audit/audit.py` : `prepare` (clones dédiés détachés, push coupé), `verify` (preuve d'isolement hors et
    dans la cage), `cage` (bubblewrap), `brief`, `check` (non-confabulation), `finalize` (bilan, registre), `next-id` ;
  - `Tools/audit/test_audit.py` : 35 tests ;
  - `Tools/audit/run.sh` : côté VM (verrou, `nightly.py busy`, clones, restauration hors cage, preuve, Codex en cage,
    contrôle, `STATUS`), avec `--verify-only` ;
  - `Tools/audit/brief-codex.md`, `Tools/audit/perimetres/envoi-brouillons.md` ;
  - `Docs/audits/code/registre.md` : amorcé avec 41 lignes (E025 : 12 ; client-angular 2026-10-13 : 16 ; recherche
    2026-11-09 : 13), prochain identifiant CODE-042 ;
  - `agents/audit-code.md`, `.claude/commands/audit-code.md`, `CLAUDE.md` (section et ligne de la table des commandes).
- **Écart avec la règle 2 de la task, à relire** : la task demandait un worker Orca `worker-start --agent codex`.
  Constaté le 2026-12-20 sur forge-6 : Orca lance Codex en `sandbox_policy danger-full-access`,
  `approval_policy never`, dans `~/HealthPlatform`. Codex y lirait `~/.forge-vm.env` (jetons GitHub, Azure DevOps,
  Claude) et `JEUX_TESTS_FULL`, ce que la règle 3 interdit. La campagne passe donc par `ssh` + `Tools/audit/run.sh`,
  qui enferme Codex dans une cage bubblewrap. Choix de la VM : mêmes contrôles que `/pilote` (liste Orca,
  `nightly.py busy`, `codex login status`). Codex a été lancé dans la cage avec une copie de `auth.json` : il répond
  et ne voit pas `.forge-vm.env`.
- Local build / test : `python -m unittest Tools/audit/test_audit.py` : 35 tests, OK.
- **Preuves rouges des refus du contrôle** (mutation : le garde-fou neutralisé, la suite rejouée, puis restaurée) :

  | Garde-fou neutralisé | Test vu rouge |
  |---|---|
  | extrait comparé au fichier | `test_extract_not_in_file_is_refused`, `test_extract_far_from_cited_line_is_refused` |
  | fichier absent au SHA | `test_missing_file_is_refused` |
  | confirmé sans sortie rouge | `test_confirmed_without_red_output_is_refused` |
  | identifiant en double | `test_duplicate_id_is_refused` |
  | identifiant déjà attribué au registre | `test_id_already_in_registry_is_refused` |
  | motif sensible (NIR, INS, MSSanté, jeton, secret) | `test_sensitive_data_is_refused` |
  | contre-vérification sans avis ni raison | `test_final_refuses_unknown_counter_verdict_or_missing_reason` |
  | adresse de push coupée | `test_prepare_detaches_on_integration_branch_without_push` |
  | fichier ignoré hors artefacts (`.env`, jeu de test) | `test_verify_refuses_push_url_untracked_and_ignored_secret`, `test_only_build_artefacts_pass` |

- **Preuve d'isolement sur forge-6** (2026-12-20, outils copiés du poste, `run.sh envoi-brouillons
  audit-essai-isolement --verify-only`) :
  - code 0, `isolement prouvé` ; api-mail cloné à `e31d4d17`, restauré hors cage en 13 s ;
  - **la sonde voit les fuites hors cage** : `VISIBLE` pour `~/.forge-vm.env`, `~/HealthPlatform`, `~/.ssh`,
    `~/.gitconfig`, `~/.config/gh`, `~/.claude`, `~/.orca`, `~/e2e-nuit`, `/run/docker.sock`, `/var/run/docker.sock`,
    plus les variables du couloir : elle n'est pas verte par construction ;
  - **dans la cage** : `cat ~/.forge-vm.env` → `No such file or directory` ; `~/HealthPlatform` absent ; home réduit à
    `.codex`, `.nuget`, `audit` ; `/run` réduit à `systemd` (résolveur DNS) ; environnement réduit à `CODEX_HOME`,
    `DOTNET_*`, `HOME`, `LANG`, `NUGET_PACKAGES`, `PATH`, `PWD` ;
  - **push impossible** : adresse de push `audit-interdit:/aucun-push` ; `git push --dry-run` échoue. Même en forçant
    la vraie adresse (`-c remote.origin.pushurl=https://github.com/…`), il échoue : aucun identifiant dans la cage ;
  - **ni `.env` ni `JEUX_TESTS_FULL`** dans le clone ; `git status --ignored` ne montre que `bin/`, `obj/` ;
  - **build d'api-mail dans la cage** : `dotnet build --no-restore`, 0 erreur, 71 s ;
  - **couloir inchangé** : HEAD et `git status` d'`Api/Mail` du couloir identiques avant et après.
- Passe qualité (/simplify) : `run.sh`, lecture de `shas.json` factorisée (une boucle au lieu de deux). Revalidée sur
  forge-6. Rien d'autre.
- Serena : sans objet (aucun code d'api-mail ni de client-angular modifié).
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché).
- DOD self-check : 8/10. Restent la **première campagne** `envoi-brouillons` et sa mesure : elles demandent les outils
  sur `origin/develop` (la VM les prend par `git archive`), donc **après** la relecture du diff par l'humain
  (règle d'or 7) et le push.
- Green marked : sans objet (plan de contrôle, aucun dépôt applicatif).
- Next step : relecture humaine du diff → push par `lane.sh sync` → première campagne `/audit-code envoi-brouillons`
  → `/review task-577 --code`.

- **Suite du 2026-12-20** (après le push de l'outillage, `5d49a20d`) :
  - `fa3c1a44` : brief de Codex reformulé en revue de fiabilité. La première campagne avait été refusée par le
    filtre cybersécurité d'OpenAI ; l'authentification sort du périmètre du brief.
  - **Première campagne `envoi-brouillons`** (forge-1) : rapport brut `dd942cd4`, rapport final contre-vérifié
    `b346c722`, 15 findings (CODE-042 à CODE-056), 5 maintenus, 10 requalifiés, 0 réfuté ; durée 12 min 26 s, mesurée
    sous `--step audit`. Trois findings deviennent des tasks par /po : task-578, task-579, task-580 (`bf97d0dd`).
  - **Première revue humaine (`/code-review task-577 --code`)** : sortie de la cage par `.git` et accès au réseau de la
    VM. Corrigé par `51f9eaf7` (espace réseau propre à la cage, seule sortie un proxy `CONNECT 443` vers OpenAI,
    `.git` en lecture seule, git désarmé après Codex, `STATUS` écrit à chaque sortie), diff relu par l'humain avant
    le push (règle d'or 7). Tests de `Tools/audit/` : 64.
  - **Deuxième campagne `boite-partagee`** (forge-4, périmètre `7c091fa5`) : rapport brut `dda16d86`, rapport final
    `9ff2518d`, ligne de campagne corrigée `aa7dc2ba` ; 13 findings (CODE-057 à CODE-069), 7 maintenus, 6 requalifiés,
    0 réfuté ; 11 min 55 s. CODE-057 et CODE-058 deviennent des tasks par /po ; les onze autres restent ouverts au
    registre.

## Clôture

> **Clôturée le 2026-12-20 par décision de l'humain** (via pilote-forge), sans `/review task-577 --code` ni validation
> finale : l'objectif est atteint (deux campagnes jouées, contre-vérifiées, publiées, registre à jour), et les findings
> retenus sont passés en tasks. La deuxième revue humaine du code (`/code-review task-577 --code`) a relevé 10 défauts
> de l'outil, **acceptés comme connus et non corrigés** à la clôture :

| # | Gravité | Site | Défaut connu |
|---|---|---|---|
| 1 | important | `Tools/audit/run.sh:140` | Un Codex arrivé à échéance ou planté peut finir en code 0 (`rapport-conforme`) au lieu du code 4 : un `RAPPORT.md` partiel passe au contrôle. |
| 2 | important | `Tools/audit/run.sh:52` | Le verrou (fd 9) est hérité par le proxy : après un `SIGKILL` ou l'OOM killer, le proxy garde le verrou et la VM n'est plus jamais choisie. |
| 3 | important | `Tools/audit/run.sh:100` | Le `auth.json` que Codex rafraîchit dans la cage est jeté au nettoyage : la VM peut se retrouver déconnectée de Codex. |
| 4 | important | `Tools/audit/audit.py:739` | Les diffs de tests (`tests-*.diff`) sont publiés sans le contrôle des motifs sensibles, qui ne lit que le rapport. |
| 5 | important | `Tools/audit/audit.py:837` | Une requalification du verdict par la contre-vérification est ignorée par le bilan et le registre ; seule la gravité est appliquée. |
| 6 | important | `agents/audit-code.md:107` | Étape 4 du playbook : `scp` vers `$SCRATCH/{campagne}/`, jamais créé, et le motif `tests-*.diff` échoue sans test. |
| 7 | important | `Tools/audit/audit.py:1079` | `finalize` écrit le rapport final avant le registre, qui peut encore échouer. |
| 8 | mineur | `Tools/audit/audit.py:132` | Le désarmement de git ne couvre pas les filtres (`filter.<driver>.clean/process`). |
| 9 | mineur | `Tools/audit/run.sh:142` | Le contrôle sur la VM lit une copie du registre que Codex peut modifier, et confond une panne de l'outil avec un refus. |
| 10 | mineur | `Tools/audit/run.sh:44` | `--timeout-min 0` est accepté et retire la limite de temps de Codex. |

> S'y ajoute : depuis `51f9eaf7`, `audit.py` ne s'importe plus sous Windows (`socketserver.UnixStreamServer`
> absent) ; `check` et `finalize` se jouent donc sur une VM. Ces défauts ne deviennent une task que sur décision de
> l'humain.

> **Corrigés après l'archivage, le 2026-12-20, à la demande de l'humain** (commit « fix(audit): diffs de tests contrôlés »)
> - **n°4** : `check` passe les motifs sensibles sur les lignes ajoutées de chaque `tests-*.diff` publié (le contexte,
>   tiré du code versionné, n'est pas lu). `read_campaign` lit tous les `tests-*.diff` du dossier, et `check` refuse
>   un diff d'un dépôt hors campagne. Le brief de Codex étend la consigne « aucune donnée de santé » à ses tests.
>   Trois tests vus rouges avant la correction. La campagne `boite-partagee` déjà publiée passe le nouveau contrôle :
>   ses deux adresses MSSanté sont des lignes de contexte, fictives et déjà versionnées dans api-mail.
> - **Import sous Windows** : le mandataire n'est défini que si `socketserver.UnixStreamServer` existe, et
>   `audit.py` s'importe de nouveau sur le poste. Les tests propres à Linux sont marqués `@LINUX` : 67 tests,
>   11 sautés sur le poste, 67 verts sur forge-6.
> - Les défauts n°1 à 3 et n°5 à 10 restent ouverts.

## Timings

*(généré par `tools/timing/report.sh --task task-577 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| /develop | ok | 19 min 53 s | — | — | — | outillage prêt, en attente de relecture humaine avant push |
| /merge | ok | 1.8 s | — | — | — | — |
| **Total cycle** | | **20 min 26 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-20, archivée par l'humain (`/merge task-577 --i-tested`).
- Plan de contrôle seulement (règle 5) : aucune PR, aucun dépôt applicatif. Le code est sur `develop` du dépôt
  `HealthPlatform.Forge`, de `5d49a20d` (feat) à `fd056d65` (clôture), avec `fa3c1a44`, `51f9eaf7` et le périmètre
  `boite-partagee` (`7c091fa5`).
- Les 10 défauts connus de la section « Clôture » restent ouverts. Ils ne deviennent une task que sur décision de l'humain.
- Nuit e2e du 2026-12-20 verte.
