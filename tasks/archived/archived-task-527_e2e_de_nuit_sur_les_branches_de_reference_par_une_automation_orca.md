# todo-task-527 — e2e de nuit : les suites complètes sur les branches de référence, par une automation Orca

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : `Tools/e2e/` (nouveau `nightly.sh` et ses tests),
`Tools/devvm/` (serveur Orca et projet sur chaque VM, création des automations), `Tools/notify/` si un format de
message s'ajoute, `agents/merge.md` et `.claude/commands/merge.md` (blocage sur nuit rouge), `agents/po.md`,
`CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
**Dependencies**: task-525 (les bancs e2e des VM verts sur `develop`. Sans elle, chaque nuit serait rouge pour une
raison d'environnement)
**Epic**: E018
**Priorité**: 1 des deux tasks e2e. task-528, qui réduit l'e2e de la boucle agentique, n'est livrée qu'après au moins
une nuit verte de cette task.

> Demande humaine du 2026-12-12 : « avec orca.dev est-il possible de mettre en place un bot qui va exécuter les tests
> e2e à minuit par exemple sur un worker disponible sur les branches de référence. Ainsi réserver un test e2e
> minimaliste pour la boucle agentique (connexion, réception, lecture, envoi) ».
>
> **Arbitrage de l'humain, le 2026-12-13 : option A.** La nuit ne joue **que les branches de référence**. Elle ne joue
> pas les branches de task en attente de merge. Conséquence assumée : une régression qui passe le socle de la boucle
> agentique peut arriver sur `develop`. Elle est vue la nuit suivante, au plus une journée après le merge.
>
> **Décision de l'humain, le 2026-12-13 : les suites e2e complètes sortent de la boucle agentique, et un merge n'est
> refusé, côté e2e, que si la dernière nuit complète est rouge.** Tant que la dernière nuit est rouge pour une
> régression, `/merge` refuse toute PR, sauf celle qui corrige cette nuit (sans quoi la correction ne pourrait jamais
> être mergée). Les cycles des tasks continuent. Une nuit « outillage » ne bloque pas. Dans la boucle, il ne reste que
> le socle et les scénarios que la task crée (task-528).

## Objectif

Chaque nuit, une VM libre rejoue les **deux suites e2e complètes** (mobile et Angular), avec le contrôle de parité au
catalogue, sur l'état de référence du produit :
- `origin/develop` pour api-mail et client-mobile ;
- `origin/feature/nova-mss-weda-integration` pour client-angular.

Le matin, l'humain sait si `develop` est vert, et sinon quels parcours sont rouges et quels merges de la veille sont
en cause. C'est ce filet qui permet ensuite (task-528) de ne garder dans la boucle agentique qu'un socle court.

### Ce qui est établi

- **Coût actuel de l'e2e dans le cycle** (journal `metrics/timings.jsonl`, depuis le 2026-11-01) :
  - une voie verte durait environ 9 min début novembre, et 13 à 15 min début décembre. La durée suit la taille du
    catalogue (91 tests mobile, 115 Angular), joués un par un (`workers: 1`) ;
  - l'étape `/e2e` d'une task qui touche api-mail dure environ 30 min quand tout est vert ;
  - 55 runs de voie sur 272 ne sont pas verts, soit environ 22 % du temps e2e. Un run rouge est plus long : 50 à
    60 min sur task-485 et task-508 ;
  - le journal compte des voies en double, à durée identique : `lane_cache` se mesure lui-même, et un `measure.sh`
    l'entoure. Les totaux sont donc gonflés (voir la DOD).
- **Orca 1.4.304 a des automations planifiées** (`orca automations create`) :
  - déclencheur cron, avec `--timezone` ;
  - un agent (`--provider claude`) et un prompt ;
  - une cible (`--environment` d'un serveur Orca appairé, `--project`, `--host`) ;
  - `--precheck <commande>` : un code non nul saute le run, et le saut reste visible dans `orca automations runs`
    (`skipped_precheck`) ;
  - `orca automations run` déclenche un run à la main, sans precheck.
- **Une automation cible un seul hôte.** Orca n'a pas d'ordonnanceur « premier worker libre ». La disponibilité se
  règle donc par le precheck et par un verrou de nuit.
- **Le poste dort la nuit** (anti-veille relâché à la fin d'un run). Les VM ne dorment pas. La nuit se joue donc sur
  les VM.
- **État d'Orca sur les VM, au 2026-12-13** : seule forge-1 est appairée comme serveur (`orca environment list`), et
  le projet n'est installé que sur le poste (`orca project setups`). `Tools/devvm/orca-service.sh` installe le service
  Orca d'une VM.
- **L'outillage e2e existe déjà** :
  - `Tools/e2e/lane_cache.py` joue une voie et réutilise une voie verte inchangée ;
  - le montage commun des deux voies existe depuis task-519 ;
  - la porte `gate` de `tests/mss.mail.e2e` rend le verdict ;
  - `Tools/e2e/lot.py` joue le mode lot.
  La nuit les réutilise : elle ne réécrit pas l'outillage.

## Règles

1. **Une nuit, une VM.** Une automation par VM, à des heures décalées (par exemple 00:00, 00:20 et 00:40, heure de
   Paris). La première VM libre prend la nuit par un **verrou poussé sur `origin`**. Le premier push gagne, comme
   `lane.sh claim`. Les autres sautent.
2. **Une VM occupée ne joue pas.** Le precheck sort en non nul dans quatre cas :
   - une task `wip-` ou `review-` porte le couloir de la VM ;
   - un port e2e est pris ;
   - le Docker du couloir est occupé par un montage ;
   - la nuit est déjà prise par une autre VM.
   Le travail d'un couloir n'est jamais interrompu par la nuit.
3. **Les branches de référence, jamais d'autres**, et toujours dans des **clones dédiés** à la nuit. Les clones de
   travail du couloir (branches, arbres, stashes) ne sont jamais touchés.
   - **client-angular** : `origin/feature/nova-mss-weda-integration` seulement, jamais `next` ni `master`.
     Le hook `verify-before-push.sh` s'applique.
4. **Les suites complètes et la parité complète**, comme `/e2e` aujourd'hui : les deux voies, puis la porte `gate`.
   Les tests en quarantaine restent exemptés.
5. **Le bot constate, il ne corrige pas.**
   - Il ne modifie aucun code.
   - Il ne pose ni quarantaine ni divergence : ces deux décisions restent à l'humain seul.
   - Il n'ouvre ni task ni PR.
   - Il ne merge rien.
6. **Le compte rendu est court et sans donnée de santé.**
   - Fichier `metrics/e2e-nuit/{AAAA-MM-JJ}.md`, poussé par `lane.sh sync`. Il porte :
     - le verdict ;
     - les SHA joués de chaque dépôt ;
     - les durées ;
     - les identifiants des scénarios rouges, flaky et en quarantaine ;
     - pour un rouge, les commits mergés depuis la dernière nuit verte.
   - Une notification Telegram (`Tools/notify/notify.sh`) : ✅ ou 🛑, avec les identifiants rouges et le lien du
     compte rendu. Aucun extrait de message, de patient ni de corps de test.
7. **La panne d'outillage se distingue d'une régression.** Un montage qui échoue, un banc incomplet ou un code 2
   rejoué une fois sans succès donnent un verdict « outillage », pas « rouge ». Le message le dit, pour que l'humain
   ne cherche pas un coupable dans les merges.
8. **Une nuit rouge bloque `/merge`** (arbitrage du 2026-12-13).
   - `/merge` lit le dernier compte rendu de nuit. S'il est **rouge** (régression), il refuse toute PR et nomme la nuit
     et ses scénarios rouges.
   - Seule exception, la PR qui corrige cette nuit : son task file porte `**Corrige la nuit**: {AAAA-MM-JJ}`. Ce champ
     est écrit par `/po` à la création de la task de correction, ou à la main par l'humain.
   - Une nuit **outillage** ne bloque pas, et l'absence de nuit non plus (VM toutes occupées, poste sans réseau) :
     `/merge` le signale sans refuser.
   - La nuit verte suivante lève le blocage.
   - Les cycles des tasks (`/start` à `/review`) ne sont jamais bloqués.
9. **Le coût se mesure** (règle d'or 5) : bornes d'étape `step.sh` et voies mesurées, sous un identifiant de nuit,
   par exemple `--task e2e-nuit-2026-12-14 --step e2e-nuit`, sans double comptage.

## Definition of Done

- [x] `Tools/e2e/nightly.sh` (ou `.py`), avec deux sous-commandes.
  - `precheck` sort en non nul sur chacun des quatre cas de la règle 2. Il pose le verrou de nuit sur `origin`, et
    deux VM qui le tentent ensemble n'obtiennent qu'un gagnant.
  - `run` prépare les clones dédiés aux branches de référence, joue les deux voies et la porte, puis écrit le compte
    rendu.
  - Tests unitaires de la logique (precheck, verrou, classement vert / rouge / outillage), sur le modèle des autres
    tests `Tools/`. Chaque cas est vu rouge *(règles 1, 2, 7)*
- [x] Un serveur Orca et le projet sont installés sur forge-1, forge-2 et forge-3, par un script idempotent de
      `Tools/devvm/`. Une automation par VM, aux heures décalées, est visible dans `orca automations list` de chaque
      serveur *(règle 1)*
- [~] **Preuve sur VM, consignée dans le `## Develop log`** *(verrou et VM occupée : faits ; ✅ : reporté à la première nuit, décision humaine du 2026-12-13)* :
  - un `orca automations run` sur une VM libre produit le compte rendu et le message ✅ ;
  - une VM occupée donne `skipped_precheck` ;
  - deux VM déclenchées à la suite : la seconde saute sur le verrou *(règles 1, 2, 6)*
- [x] **Preuve d'une nuit rouge**, par mutation sur une branche jetable que la sous-commande `run` accepte en
      surcharge, pour le test seulement. Le compte rendu et le message 🛑 nomment le scénario rouge et les commits en
      cause. Le cas « outillage » est prouvé de même, par un banc volontairement incomplet *(règles 6, 7)*
- [x] Aucune opération git sur les clones de travail du couloir pendant un run : leur `git status` et leur branche
      sont identiques avant et après, constat consigné *(règle 3)*
- [x] Le double comptage des voies est corrigé dans le journal : une voie = une ligne. Avec un test, ou la règle
      écrite dans `Tools/timing/README.md` et `agents/e2e.md` (règle d'or 5) *(règle 9)*
- [x] `/merge` (`agents/merge.md`, `.claude/commands/merge.md`) applique la règle 8, sur trois cas prouvés sur un
      compte rendu d'essai :
  - une nuit rouge refuse une PR ordinaire et nomme ses scénarios rouges ;
  - une PR dont le task file porte `**Corrige la nuit**` passe ;
  - une nuit outillage, ou l'absence de nuit, est signalée sans refus.
  `agents/po.md` dit d'écrire le champ dans une task de correction de nuit *(règle 8)*
- [ ] *(reportée à la nuit qui suit le push, décision humaine du 2026-12-13)* Une première **nuit réelle** verte sur `develop`, avec son compte rendu poussé et sa durée relevée dans le
      journal
- [x] `CLAUDE.md`, section « `/e2e` — le filet fonctionnel » : un paragraphe « e2e de nuit ». Il dit ce que la nuit
      joue, sur quelles branches et où lire son verdict. Il note l'option A et sa conséquence (une régression peut
      être vue après le merge, au plus le lendemain), ainsi que le blocage de `/merge` sur une nuit rouge. La ligne
      `/merge` du tableau des commandes le mentionne

## Manual Test Plan

1. Sur le poste : `orca automations list --environment forge-1` (puis forge-2 et forge-3) montre l'automation
   e2e de nuit, son heure et son fuseau.
2. Lancer un run à la main : `orca automations run --environment forge-1 --id {id}`. Attendre la fin, environ 20 à
   30 min.
3. Attendu :
   - un message Telegram ✅ ;
   - `metrics/e2e-nuit/{date}.md` poussé sur `origin/develop`, avec les SHA joués et les deux voies vertes.
4. Le lendemain matin, sans rien lancer : un compte rendu de la nuit et un message, envoyés par une seule VM.
   `orca automations runs` montre `skipped_precheck` sur les deux autres.
5. Pendant qu'une VM joue une task (`/pilote`), déclencher son automation par le cron de test : le run est sauté et
   la task n'est pas perturbée.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — le seed e2e ne porte que des patients fictifs
- **Authentification PS** : non applicable — identités de test du banc e2e
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — banc de test. Aucune donnée de santé dans le compte rendu ni dans Telegram
  (règle 6)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable — VM de développement, données synthétiques (kit de test ANS)
- **AIPD / impact RGPD** : non applicable. Telegram ne reçoit que des identifiants de scénarios et des SHA

## Notes techniques (orientations pour /develop, non contractuelles)

- `orca skills get orchestration` donne le guide de la version installée. Pour une automation sur une VM, la cible est
  le serveur Orca de la VM (`--environment forge-N`), avec `--host local` vu de ce serveur.
- Le prompt de l'automation doit rester court : jouer `nightly.sh run`, lire le verdict, écrire le compte rendu,
  notifier. L'agent ne sert qu'au tri d'un rouge (commits depuis la dernière nuit verte).
- Les montages `run.mjs` supposent la disposition du workspace (`Api/Mail`, `Client/Mobile`, `Client/Angular/front`
  côte à côte). Les clones dédiés peuvent être des `git worktree add --detach` des clones de la VM, posés dans un
  dossier de nuit à la même disposition. Un worktree partage les objets, mais pas la branche ni l'arbre.
- Le verrou de nuit peut être un fichier `metrics/e2e-nuit/{date}.lock` poussé par `lane.sh sync` : le premier push
  gagne, et le second voit le fichier après la fusion.

## Branches

> **Mode** : plan de contrôle + mise en place sur les VM. `/start` relancé par l'humain le 2026-12-13 sur le poste,
> depuis VS Code (hooks actifs), après l'arrêt de la tentative Orca (`questions/task-527.md`, résolue). La task se
> fait dans la session, sur `develop` du plan de contrôle, et l'humain relit le diff avant le push (règle 5, règle
> d'or 7), comme task-347, task-433, task-484 et task-525. Les VM (`ssh forge-N`) ne reçoivent que l'installation
> Orca et les automations, par les scripts de `Tools/devvm/`. Dépendance task-525 : archivée le 2026-12-13, donc
> satisfaite.

- `forge` (plan de contrôle, racine du workspace) : **aucune branche**.

## Develop log

> Plan de contrôle seul (`**Repos**: forge`) : aucune branche, aucune PR (règle 5). Clôture demandée par l'humain le
> 2026-12-13, qui a fait arrêter les derniers passages de preuve : le ✅ et la première nuit verte seront constatés par
> la première nuit après le push. Serena : non applicable (plan de contrôle, Python et Bash).

### Livré

- `Tools/e2e/nightly.py` : `precheck` (règle 2, codes 10 task / 11 port / 12 montage / 13 nuit prise, puis verrou),
  `run` (clones dédiés `~/e2e-nuit/ws` en HEAD détachée, les deux voies **l'une après l'autre**, porte `gate`,
  classement vert / rouge / outillage, code 2 rejoué une fois par voie, compte rendu + mesures en un commit poussé hors
  de l'arbre, message Telegram), `status`, `merge-check` (règle 8, `--reports` pour l'essai). `--ref` pour l'essai
  (publie sous `metrics/e2e-nuit/essai/`, sans verrou, nomme les commits de la branche absents de la référence).
- `Tools/e2e/test_nightly.py` : **50 tests**, verts.
- `Tools/devvm/e2e-nuit.sh` : installation idempotente depuis le poste (environnement appairé, projet, worktree,
  automation `e2e-nuit` à heures décalées). Rejoué : « présente — gardée ».
- `Tools/timing/measure.sh` + `Tools/timing/test_measure.sh` : une commande = une ligne, même imbriquée (règle 9).
- `agents/merge.md`, `.claude/commands/merge.md` (porte « nuit »), `agents/po.md` (champ `**Corrige la nuit**`),
  `agents/e2e.md`, `Tools/timing/README.md`, `CLAUDE.md` (paragraphe « e2e de nuit », ligne `/merge`).

### Preuves rouges

- **Mutations de `nightly.py`** (une règle réinjectée fausse, suite rejouée, puis restaurée) : **16 / 16 prises**.

  | Mutation | Test(s) rouge(s) |
  |---|---|
  | R2 task du couloir ignorée | `test_task_du_couloir_en_cours_locale`, `…_sur_origin` |
  | R2 port pris ignoré | `test_port_pris` |
  | R2 montage docker ignoré | `test_montage_docker`, `test_orchestrateur_vivant` |
  | R1 verrou sans « premier gagne » | `test_deux_vm_en_meme_temps_un_seul_gagnant`, `test_premier_gagne_second_saute` |
  | R3 verrou écrit dans l'index du couloir | `test_arbre_de_travail_index_et_branche_intacts` (+3) |
  | R3 next/master acceptés | `test_refs_interdites_et_inconnues` |
  | R3 checkout dans le clone de travail | `test_clones_dedies_sur_la_reference` |
  | R3 conteneurs du couloir non retirés / retrait non vérifié / nuit non retirée / volumes supprimés | `test_couloir_retire_volumes_gardes_puis_nuit_retiree`, `test_echec_du_retrait_arrete_la_nuit` |
  | R3 tri des conteneurs persistants | `test_tri_couloir_et_nuit` |
  | R7 rouge ne prime plus / porte muette non outillage | `test_rouge_rapporte_prime_sur_l_outillage`, `test_porte_muette` |
  | R8 PR corrective refusée / outillage lève un blocage / essai sur comptes rendus | `test_pr_corrective_passe` (+2), `test_outillage_ne_leve_pas_un_blocage`, `test_essai_sur_comptes_rendus_donnes` |

- **`measure.sh`** : `test_measure.sh` sur l'ancienne version → 4 échecs (lignes en double) ; sur la nouvelle → vert.

### Preuves sur VM

| Preuve | Où | Résultat |
|---|---|---|
| Verrou : la seconde VM saute | forge-2, automation d'essai déclenchée pendant que forge-1 tenait la nuit | code 3, « nuit déjà prise par forge-1 » |
| VM occupée | forge-3, port 5052 tenu, automation planifiée | `skipped_precheck`, « exit 11 ; port(s) e2e pris : 5052 » |
| Outillage | forge-4, `E2E_XDM_FILE` inexistant | code 2, deux passages, 🔧, `essai/2026-12-13-forge-4.md` (342402d8, 9a3849c2) |
| Nuit rouge par mutation | forge-3, `--ref client-mobile=essai/task-527-nuit-rouge` (unflag cassé, 09ea159) | 🛑 nommant **E2E-MAIL-003** ; voie mobile 90 verts / 1 rouge, parité verte (c6c93bc7). Branche jetable supprimée. |
| Nuit réelle de bout en bout | forge-1, `orca automations run` | clones, montage, deux voies, porte, compte rendu poussé, message ; 43 min. Verdict publié rouge, **requalifié outillage par l'humain** (021f8586) : voir ci-dessous |
| Règle 8 sur comptes rendus d'essai | poste, `merge-check --reports` | nuit rouge + PR ordinaire → code 1, rouges nommés ; PR `**Corrige la nuit**: 2026-12-13` → 0 ; nuit outillage → 0 signalée ; aucune nuit → 0 signalée |
| Clones de travail inchangés | forge-1 (avant / après), forge-4 | branche, HEAD et `git status` identiques (Api/Mail de forge-1 : empreinte 469ab41d avant et après) |

Automations en place (une par VM, Europe/Paris) : forge-1 00:00 `ba841c20`, forge-2 00:20 `9f149147`, forge-3 00:40
`09df60b4`, forge-4 01:00 `06f57e36`. L'automation d'essai et les copies `~/e2e-nuit-essai` sont retirées.

### Ce que les passages réels ont appris (règle d'or)

1. **Conteneurs persistants d'Aspire** : leur suffixe est le hash du chemin de l'AppHost, figé au build. Le clone de
   nuit crée un second jeu sur les mêmes ports : bloqué « Created », nuit en outillage. Les **arrêter** ne suffit pas :
   DCP supprime leur réseau resté vide et ils ne redémarrent plus. La nuit les **retire** (volumes gardés) ; le
   prochain montage du couloir les recrée. Capturé : commentaire de `nightly.py`, `CLAUDE.md`, mémoire de session.
2. **Montage commun des deux voies** : `socket hang up` du proxy weda2 sur la voie Angular, des rouges différents
   d'une VM à l'autre sur le même code. Décision humaine : la nuit joue les voies l'une après l'autre. `/e2e` garde le
   montage commun ; à surveiller si les mêmes coupures y apparaissent.
3. Un `pgrep -f` ou `pkill -f` lancé par ssh s'attrape lui-même (déjà en mémoire) : récidive, contournée.

### Reste à constater

- La première nuit réelle **verte**, avec les voies à la suite, après le push : `metrics/e2e-nuit/{date}.md` et le ✅.
- Sur forge-1, les conteneurs persistants du couloir ont été retirés : son prochain montage e2e les recrée.

## Timings

*(généré par `tools/timing/report.sh --task task-527 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 51 s | — | — | — | relance poste VS Code ; plan de contrôle, aucune branche |
| /develop | ok | 7 h 32 min | — | — | — | clôture humaine : preuves VM faites sauf ✅, reporté à la première nuit |
| **Total cycle** | | **7 h 33 min** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
