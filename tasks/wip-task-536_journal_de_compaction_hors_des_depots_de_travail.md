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

- `forge` (plan de contrôle `HealthPlatform.Forge`) : pas de branche de task au `/start` ; le diff du plan de contrôle
  est soumis à la relecture humaine avant d'atteindre `develop` (règle d'or 7), modalité consignée par `/develop`.
- `client-angular` (pushed, TFS) : chore/hpf-task-536-journal-de-compaction-hors-des-depots-de — depuis feature/nova-mss-weda-integration
