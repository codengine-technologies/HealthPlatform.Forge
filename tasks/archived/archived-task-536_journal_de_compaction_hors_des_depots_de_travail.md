# todo-task-536 — Journal de compaction hors des dépôts de travail

**Repos**: forge, client-angular *(forge : plan de contrôle `HealthPlatform.Forge`, le hook `PostCompact` de
`.claude/settings.json` et son test ; client-angular : retirer `front/.claude/compact-log.txt` du suivi et l'ignorer,
PR Azure DevOps vers `feature/nova-mss-weda-integration`)*
**Couloir**: forge-4
**Dependencies**: aucune
**Epic**: aucun

> **Décision humaine du 2026-12-16 (transmise par `/pilote`, avant `/develop`)** : l'humain retient la **variante
> « suppression du hook »**. La règle 1 devient « le hook `PostCompact` est supprimé de `.claude/settings.json` du plan
> de contrôle » ; la règle 2 (repli) devient sans objet. Le reste ne change pas : client-angular retire
> `front/.claude/compact-log.txt` du suivi et l'ignore (règle 3) ; le test de prévention (règle 6) reste exigé, vu
> rouge sur le hook actuel : **aucun hook de `settings.json` n'écrit par un chemin relatif au répertoire courant**. Les
> points de DoD qui parlent du journal « écrit dans le plan de contrôle » s'entendent comme « plus aucun journal de
> compaction n'est écrit ».

> Demande humaine du 2026-12-16 : « Pour que ça ne revienne pas » : un journal écrit par les sessions Claude ne doit
> plus salir l'arbre d'un dépôt de travail, ni bloquer le pré-flight.
>
> **Constat du 2026-12-16** : `/pilote 535` a lancé `/start task-535` sur forge-1. Il s'est arrêté au pré-flight, avant
> toute réservation (`pr.sh preflight` code 6). `Tools/repos/preflight.sh` avait basculé api-mail, api-mcp,
> client-mobile et dtos-mss de la branche de task-488 (en `done-`) vers `develop`. Il a refusé client-angular :
> « REFUS : sur feat/hpf-task-488-reponse-ne-citer-que-le-message-d — arbre sale : M front/.claude/compact-log.txt ».
> Le diff ne contenait que deux lignes `[COMPACT] 2026-12-15T… — context compacted in …/Client/Angular/front`.
> L'humain a fait nettoyer forge-1 à la main.

## Ce qui est établi (lecture du 2026-12-16)

- **La source** : `.claude/settings.json` du plan de contrôle, hook **`PostCompact`** (et non `PreCompact`), ligne 21 :
  `bash -c 'echo "[COMPACT] $(date -Iseconds) — context compacted in $(pwd)" >> .claude/compact-log.txt'`.
  Le chemin est **relatif au répertoire courant** de la session au moment du compactage.
- **Dans le plan de contrôle**, le fichier est ignoré : `git check-ignore -v .claude/compact-log.txt` →
  `.gitignore:138`. Écrit depuis la racine, il est inoffensif.
- **Dans `Client/Angular`**, le fichier `front/.claude/compact-log.txt` est **suivi** (`git ls-files`), commité le
  2026-11-01 dans le commit d'intégration `20363c73` (« feat(mss): intégration messagerie MSSanté dans weda2 … »), avec
  des lignes du poste (`/d/TechWatch/…`). Il n'est pas ignoré (`git check-ignore` muet). `front/.claude/` existe parce
  que le dépôt a ses propres réglages Claude (`front/.claude/settings.json`, hooks de lint, skills) : une session qui
  compacte dans `Client/Angular/front` y ajoute donc une ligne.
- **Les autres dépôts de travail** (api-mail, api-mcp, client-blazor, client-mobile, dtos-mss, sdk, interop-cda) : aucun
  n'a de dossier `.claude/` aujourd'hui (`find … -maxdepth 4 -type d -name .claude` : seul `Client/Angular/front/.claude`).
  Le `>>` y échoue en silence, sans rien écrire. Aucun n'ignore `.claude/compact-log.txt` : le jour où l'un d'eux reçoit
  un `.claude/`, le défaut y apparaîtrait (fichier non suivi, donc arbre sale pour `preflight.sh`).
- **Personne ne lit ce journal** : `grep -rn compact-log` sur le plan de contrôle ne trouve que le hook et des task files
  qui le subissent. Aucun outil, playbook ni rapport ne le consomme.
- **Récidive** : le même fichier a déjà gêné la chaîne au moins six fois, toujours contourné à la main :
  task-375 et task-401 (exclu à la main du commit), task-488 (l'empreinte du marqueur vert l'inclut), task-532 et
  task-534 (garde 6 de `/merge`, « arbre sale », forcée par décision humaine du 2026-12-15), task-535 (pré-flight
  refusé, 2026-12-16).

## Objectif

Le journal de compaction des sessions Claude ne s'écrit plus jamais dans un dépôt de travail, quel que soit le
répertoire où la session compacte. Le fichier déjà suivi dans client-angular sort du suivi et y est ignoré. Le
pré-flight garde sa règle « arbre propre » sans exception : c'est la cause qui disparaît, pas le contrôle qui
s'assouplit.

## Règles

1. **Le journal est gardé, à un seul endroit** : `.claude/compact-log.txt` **à la racine du plan de contrôle** (fichier
   déjà ignoré), écrit par un chemin **absolu**, indépendant du répertoire courant (par exemple
   `$CLAUDE_PROJECT_DIR`, que Claude Code fournit aux hooks ; le choix technique revient à `/develop`). Le format de
   la ligne ne change pas ; elle garde le répertoire où la session a compacté, ce qui reste son seul intérêt.
   - *Décision PO* : garder plutôt que retirer, parce que le journal ne coûte rien une fois hors des dépôts et que son
     retrait (règle d'or 6) se décide sur une mesure d'usage, pas sur ce défaut. Si l'humain préfère le retirer, la
     règle 1 devient « le hook `PostCompact` est supprimé » ; le reste de la task ne change pas.
2. **Repli silencieux** : si le plan de contrôle est introuvable, le hook n'écrit rien et sort en 0. Il n'écrit
   **jamais** dans le répertoire courant. Un compactage ne doit jamais échouer à cause du journal.
3. **client-angular** : `front/.claude/compact-log.txt` est retiré du suivi (`git rm --cached`, sans toucher au reste de
   `front/.claude/`, qui est la configuration du dépôt) et ajouté au `.gitignore` du dépôt. Une PR, cible
   `feature/nova-mss-weda-integration` (verrou de `pr.sh`), jamais `next` ni `master`.
4. **Les autres dépôts ne changent pas** : aucun n'a de `.claude/`, et la règle 1 rend le chemin relatif impossible.
   On n'ajoute pas d'entrée `.gitignore` préventive dans sept dépôts pour un fichier que plus rien ne peut y écrire.
5. **Le pré-flight ne tolère aucun fichier connu** : `Tools/repos/preflight.sh` et la garde 6 de `/merge` restent
   inchangés. Une liste de « fichiers de journal tolérés » ouvrirait un trou dans « arbre propre », qui protège le
   travail local ; ce trou serait à tenir à jour à chaque nouvel outil.
6. **Prévention (règle d'or 1)** : un test, vu rouge sur le hook actuel, lance la commande du hook `PostCompact` telle
   qu'écrite dans `.claude/settings.json` depuis un répertoire de travail jetable qui possède un `.claude/`, et vérifie
   qu'aucun fichier n'y est créé ni modifié, et que la ligne arrive dans le journal du plan de contrôle. Le même test
   relit les autres hooks de `settings.json` et échoue sur toute écriture par chemin relatif au répertoire courant.
7. **Remise en état des couloirs** : sur chaque machine (poste, forge-1 à forge-5), une modification locale de
   `Client/Angular/front/.claude/compact-log.txt` bloquerait l'avance rapide de `pull.sh` une fois la PR mergée. La
   commande de remise en état est donnée dans le `## Develop log` et dans la PR client-angular ; elle est jouée par
   l'humain ou, sur les VM, par le `/start` suivant **seulement** si l'humain le décide. La forge ne jette rien d'office.

## Definition of Done

- [ ] Le hook `PostCompact` de `.claude/settings.json` écrit dans `.claude/compact-log.txt` du plan de contrôle par un
      chemin absolu, et n'écrit rien quand ce plan est introuvable *(règles 1, 2)*
- [ ] Test de la règle 6 (script versionné dans le plan de contrôle, lancé par une commande citée dans le
      `## Develop log`) : vu **rouge** sur le hook actuel (fichier créé dans le répertoire jetable), puis vert
      *(règle 6)*
- [ ] Le test échoue sur une écriture relative au répertoire courant introduite dans un autre hook de `settings.json`
      (preuve par mutation consignée) *(règle 6)*
- [ ] client-angular : `front/.claude/compact-log.txt` n'est plus suivi (`git ls-files` vide) et est ignoré
      (`git check-ignore -v` cite la ligne du `.gitignore`) ; le reste de `front/.claude/` est intact *(règle 3)*
- [ ] client-angular : build et tests verts (`cd front && npm run build`, `npm test`), PR vers
      `feature/nova-mss-weda-integration` ouverte par `Tools/azdo/pr.sh create` *(règle 3)*
- [ ] `Tools/repos/preflight.sh` et `agents/merge.md` (garde 6) inchangés ; `bash Tools/repos/test_preflight.sh` vert
      *(règle 5)*
- [ ] Commande de remise en état des couloirs écrite dans le `## Develop log` et dans le corps de la PR client-angular
      *(règle 7)*
- [ ] `CLAUDE.md` n'a pas à changer (le hook n'y est pas décrit) ; si `/develop` juge utile d'en parler, une ligne dans
      la section « Hooks », pas davantage
- [ ] Règle d'or 7 : le diff du plan de contrôle (`.claude/settings.json`, le test) est relu par l'humain avant le push
- [ ] Mesure (règle d'or 5) : avant, six cycles gênés par ce fichier (task-375, 401, 488, 532, 534, 535) ; après, zéro
      mention de `compact-log` dans les task files des cycles suivants (`grep -l compact-log tasks/*.md`)

## Manual Test Plan

- Depuis la racine du plan de contrôle, jouer le test de la règle 6 (commande du `## Develop log`) : vert.
- Ouvrir une session Claude Code à la racine, `cd Client/Angular/front`, lancer `/compact`. Puis :
  - `git -C Client/Angular status --porcelain` ne montre rien ;
  - `tail -1 .claude/compact-log.txt` (à la racine) montre la ligne `[COMPACT] … context compacted in …/Client/Angular/front`.
- Sur la branche de la task dans `Client/Angular` : `git ls-files front/.claude/compact-log.txt` ne rend rien, et
  `git check-ignore -v front/.claude/compact-log.txt` cite le `.gitignore`.
- Après le merge des deux côtés, sur une VM restée sur la branche d'une task finie : `/start` sur une task `todo-*`
  bascule client-angular sans refus « arbre sale ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de la forge, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — outillage de développement
- **Exigences DSR honorées** : non applicable — aucun comportement produit
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — aucun accès PS
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — le journal de compaction est un journal de la forge (horodatage et chemin de
  répertoire), sans donnée de santé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles

## Notes pour la chaîne

- **e2e** : client-angular figure dans les `**Repos**`, donc `/e2e` jouera le socle sur les deux clients alors que le
  changement ne touche aucun code exécuté. Le PO ne pose pas de bypass : `--no-e2e` est une décision de l'humain seul.
- **Parcours médecin** : aucun parcours créé ni modifié, donc pas de scénario e2e à cataloguer.
- **Pilotage** : `**Repos**: forge` — `/pilote` sérialise cette task avec toute autre task du plan de contrôle.

## Branches

> **Pré-flight** : bascule de `api-mail` feat/hpf-task-474-entrees-bornees-erreurs-propres (task-474 en done-) → develop @6c69f5c6.

- `forge` (plan de contrôle `HealthPlatform.Forge`) : pas de branche de task au `/start`. Pour la relecture humaine
  (règle d'or 7), `/develop` a commité le diff du plan de contrôle sur la branche
  `chore/hpf-task-536-journal-de-compaction-hors-des-depots-de`, poussée sur GitHub, **pas sur `develop`** :
  https://github.com/codengine-technologies/HealthPlatform.Forge/tree/chore/hpf-task-536-journal-de-compaction-hors-des-depots-de
- `client-angular` (pushed, TFS) : chore/hpf-task-536-journal-de-compaction-hors-des-depots-de — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touched : forge (branche de relecture, voir `## Branches`), client-angular
- DTOs published : no DTO change — Interop published : no interop change
- Décision appliquée : variante « suppression du hook » (décision humaine du 2026-12-16, en tête du task file).
- Commits :
  - forge : `e6ffa83f` chore(forge): task-536 — suppression du hook PostCompact, test : aucun hook n'écrit dans le
    répertoire courant (`.claude/settings.json`, `.claude/hooks/test_settings_hooks.py` nouveau,
    `.claude/hooks/test_hooks.sh` qui le joue). **Non poussé sur `develop`** : branche
    `chore/hpf-task-536-journal-de-compaction-hors-des-depots-de` du plan de contrôle, à relire puis fusionner par
    l'humain (règle d'or 7). Tant qu'elle n'est pas fusionnée, `develop` garde l'ancien hook.
  - client-angular : `033f01e3` chore(mss): `git rm --cached front/.claude/compact-log.txt` + ligne
    `**/.claude/compact-log.txt` au `.gitignore` racine du dépôt. Le reste de `front/.claude/` est intact
    (`hooks/lint-models.mjs`, `hooks/lint-styles.mjs`, `settings.json`, `skills/…` toujours suivis).
- **Test de prévention (règle 6)** : `python3 .claude/hooks/test_settings_hooks.py [settings.json]`, aussi joué en fin
  de `bash .claude/hooks/test_hooks.sh`. Pour chaque hook de type command : (1) jouée depuis un dépôt jetable doté
  d'un `.claude/` (`CLAUDE_PROJECT_DIR` pointé ailleurs), la commande n'y crée, modifie ni supprime aucun fichier ;
  (2) aucune redirection `>`, `>>`, `tee` vers un chemin relatif.
  - **Vu rouge** sur le hook actuel (`git stash push -- .claude/settings.json` puis le test) : `FAIL - PostCompact …
    écrit dans le répertoire courant : .claude/compact-log.txt` et `redirection vers un chemin relatif :
    .claude/compact-log.txt`, code 1. **Vert** après suppression : 6 contrôles ok, code 0.
  - **Mutations** (copies de `settings.json` passées en argument, le vrai fichier intact) : un `PreToolUse`
    `bash -c 'echo trace >> logs/hook.log'` → FAIL (redirection relative ; le contrôle (1) seul ne le voit pas, le
    dossier `logs/` n'existant pas, d'où les deux contrôles) ; un `Stop` `tee -a journal.txt` → FAIL (les deux
    contrôles). Témoin : un `Stop` `echo x >> "$CLAUDE_PROJECT_DIR/.claude/ok.log"` → vert (chemin absolu accepté).
- Règle 5 : `Tools/repos/preflight.sh` et `agents/merge.md` inchangés (`git diff --quiet origin/develop -- …`),
  `bash Tools/repos/test_preflight.sh` vert. `bash .claude/hooks/test_hooks.sh` : TOUS LES TESTS PASSENT.
- `CLAUDE.md` : inchangé (le hook n'y était pas décrit).
- Le `.gitignore` du plan de contrôle garde sa ligne `.claude/compact-log.txt` : les anciens journaux locaux restent
  ignorés.
- Local build / test : client-angular `npm ci` ✓, `npm run build` ✓, `npm test` ✓ (12/12, cache Nx : le changement ne
  touche aucune entrée de projet).
- **Remise en état des couloirs (règle 7)** — à jouer **par l'humain**, ou par un `/start` de VM seulement s'il le décide,
  sur chaque machine (poste, forge-1 à forge-5), depuis la racine du workspace, **avant** le `pull.sh` qui suit le
  merge de la PR client-angular. Elle jette les lignes locales du journal (que personne ne lit) :
  ```bash
  git -C Client/Angular restore --staged --worktree -- front/.claude/compact-log.txt 2>/dev/null || true
  ```
  Après le merge, l'avance rapide supprime le fichier du suivi ; une copie restée sur le disque est ignorée.
  La session doit aussi être relancée après la fusion de la branche du plan de contrôle : les hooks se chargent au
  démarrage.
- Passe qualité (/simplify) : No change — client-angular (deux lignes de `.gitignore` et une sortie de suivi) ; forge
  (un test de 120 lignes relu, rien à factoriser : aucun utilitaire existant ne parse les hooks).
- DOD self-check : 9/10 vérifiés par commande ; restent la relecture humaine du diff forge (règle d'or 7) et la
  mesure après coup (règle d'or 5, `grep -l compact-log tasks/*.md` sur les cycles suivants).
- Green marked : client-angular (`Tools/green/green.py`)
- Serena : non utilisé (aucun code C# ni TypeScript touché), recherche par `grep`.
- Next step : /review task-536 --code

## Lint log

- `/lint-angular` (mode A) : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --head=HEAD
  --parallel=3 --projects=tag:scope:mss` → **0 projet affecté**, 0 erreur (la task ne touche que `.gitignore` et la
  sortie de suivi d'un `.txt`). Aucune itération, aucun commit. Vert de `/develop` (`033f01e3`) inchangé.

## Lint mobile log

- skipped — no mobile change (`client-mobile` absent des `**Repos**`)

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version (périmètre `socle`).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular touché (règle des deux voies) | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 51 s |
| angular | client-angular touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 48 s |

- Phases : mobile — montage 156 s (build 55 + reset 1 + apphost 54 + seed 46), suite 45 s, parité 1 s, démontage 2 s ;
  angular — backend partagé 156 s, suite 71 s, parité 1 s.
- HEAD joués : api-mail `6c69f5c6` (develop), client-mobile `d27c66d6` (develop), client-angular `033f01e3`.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ origin/develop
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (aucun conteneur e2e résiduel ; ports 5052, 3993, 3465, 3143 signalés occupés juste après le
  démontage, libres au contrôle suivant)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : forge `e6ffa83f` (branche `chore/hpf-task-536-journal-de-compaction-hors-des-depots-de`) ;
  client-angular `033f01e3`.
- Relecteur : sous-agent `reviewer` (indépendant). Serena : non utilisé (aucun code C# ni TypeScript touché), recherches
  par git et grep.
- Règle 1b : sans objet, aucun comportement atteignable par un endpoint. Prévention de la règle 6 : preuve rouge
  rejouée par le relecteur (ancien `settings.json` → 2 FAIL, code 1 ; branche → 6 ok, code 0).
- 4c, `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
  (avertissements de lecture tolérante préexistants, sans effet).
- 4b, clause DoD scénario : sans objet, aucun parcours médecin créé ni modifié.
- ✅ `.claude/settings.json` : seul le bloc `PostCompact` retiré, JSON valide, trois autres hooks inchangés.
- ✅ Effets de bord du test maîtrisés (répertoire jetable, `CLAUDE_PROJECT_DIR` ailleurs, `FORGE_NOTIFY=off`,
  `FORGE_KEEPAWAKE=off`, `GIT_CEILING_DIRECTORIES`, délai 20 s).
- ✅ client-angular : fichier hors suivi, ignoré (`.gitignore:9`), reste de `front/.claude/` suivi, `next`/`master`
  intacts. Règle 5 : `preflight.sh`, `agents/merge.md`, `CLAUDE.md` inchangés.

#### Suggestions (non bloquantes)
- ⚠️ `test_settings_hooks.py` : une cible en `$PWD/…` ou `$(pwd)/…` n'est pas vue par le contrôle de lecture (la
  forme d'une réécriture « en absolu » mal faite) ; à traiter comme relative.
- ⚠️ `test_settings_hooks.py` : tout `>` compte comme redirection ; une comparaison (`jq 'select(.n > 0)'`) donnerait
  un rouge à tort (sens sûr). Ignorer les cibles numériques ou documenter la limite.
- ⚠️ Portée : seules les commandes en ligne sont relues ; un script appelé par un hook n'est pas inspecté (les trois
  actuels n'écrivent rien en relatif). Limite à documenter.

#### À corriger par la reprise
- aucun

#### Arbitrage humain
- aucun (reste la relecture du diff du plan de contrôle avant fusion, règle d'or 7, prévue par la DoD)

### Validation finale — APPROVED

- Build + tests client-angular : vert de /develop réutilisé (`033f01e3`, `green.py check`). Plan de contrôle :
  `test_settings_hooks.py`, `test_hooks.sh`, `test_preflight.sh` verts sur la branche fusionnée avec `origin/develop`
  (`b5481a64`).
- Diff depuis l'approbation : aucun (ni Sonar, ni lint n'ont commité) ; pas de seconde relecture.
- 4b : `## E2E log` vert, socle + 0 scénarios créés (catalogue inchangé), deux rapports exécutés.
- DoD : 8/10 vérifiés par commande ; restent la relecture humaine du diff forge (PR #1) et la mesure après coup.

## PRs

- forge (plan de contrôle, relecture humaine avant `develop`, règle d'or 7) :
  https://github.com/codengine-technologies/HealthPlatform.Forge/pull/1 [label: awaiting-human-merge]
- client-angular (Azure DevOps, cible `feature/nova-mss-weda-integration`) :
  https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12539 [label: awaiting-human-merge]
- Les deux se mergent ensemble (US complète, règle 11), dans n'importe quel ordre. La PR forge se merge à la main
  (`gh pr merge`), `/merge` ne connaissant que les dépôts de travail.

## Timings

*(généré par `tools/timing/report.sh --task task-536 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | — |
| /develop | ok | 5 min 26 s | 1 (7.1 s) | 1 (2.9 s) | — | client-angular 1B/1T |
| /review-code | ok | 1 min 41 s | — | — | — | — |
| /lint-angular | ok | 8.7 s | — | — | — | — |
| /lint-mobile | skipped | — | — | — | — | client-mobile non touché; no start marker |
| /e2e | ok | 4 min 21 s | — | — | — | e2e ×2 (3 min 52 s) |
| /review | ok | 1 min 05 s | — | — | — | — |
| **Total cycle** | | **13 min 33 s** | **1 (7.1 s)** | **1 (2.9 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×1 (3.4 s), restore ×1 (2 min 13 s)

## Merged

Merge du 2026-12-16, **forcé par l'humain** malgré la nuit e2e rouge du 2026-12-16 (E2E-BIO-002, E2E-BIO-008 —
`nightly.py merge-check` code 1). Cette task ne porte pas `**Corrige la nuit**` (elle ne corrige pas la nuit).

- `forge` PR #1 → squash `021bddce` sur `develop` du plan de contrôle. Avant le merge, `test_settings_hooks.py` et
  `test_hooks.sh` verts sur la branche fusionnée avec `develop` ; plus aucune entrée `PostCompact`, JSON valide.
- `client-angular` PR 12539 → squash `3b5d5112` sur `feature/nova-mss-weda-integration`.
- Branches distantes supprimées ; pas de branche locale sur le poste (task codée sur forge-4).
- Poste : la modification locale de `front/.claude/compact-log.txt` (clone Angular) a été mise de côté le temps de
  l'avance rapide, puis remise ; le fichier est désormais ignoré (`.gitignore:9`), l'arbre est propre.
- `.claude/settings.json` a changé : les sessions déjà ouvertes gardent l'ancien hook jusqu'à la suivante.
