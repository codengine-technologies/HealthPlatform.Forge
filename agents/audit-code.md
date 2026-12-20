# Agent : audit-code — campagne d'audit de code par Codex (task-577)

> Hors chaîne autonome. Lancé par l'humain sur le **poste** : `/audit-code {perimetre} [--on forge-N]`.
> Codex cherche des défauts dans un périmètre du code, sur une VM libre, dans une cage. Claude contre-vérifie sur le
> poste. L'humain lit le rapport final et choisit ce qui devient une task (`/po`). La campagne ne corrige rien et ne
> rédige aucune task.

## Pourquoi

Les audits passés (E025, `client-angular-audit-bugs-20261013.md`, `recherche-campagne-bugs-weda2-mobile-20261109.md`)
ont tous été faits par Claude. Un second modèle n'a pas les mêmes angles morts. Le modèle de l'étape est
`/loadtest-findings` : findings prouvés, verdicts, contrôle de non-confabulation, registre, aucune task rédigée.

## Ce qui est garanti par construction, pas par consigne

| Garantie | Mécanisme | Preuve rejouée à chaque campagne |
|---|---|---|
| Codex ne touche aucun clone de travail du couloir | clones dédiés `~/audit/ws`, détachés sur `origin/{branche d'intégration}` | `prepare` |
| Rien ne peut être poussé | adresse de push `audit-interdit:/aucun-push` sur chaque clone ; aucun identifiant git dans la cage | `verify` : `git push --dry-run` doit échouer, dehors et dedans |
| Aucun secret ni jeu de données lisible | cage bubblewrap : home en tmpfs (ni `~/.forge-vm.env`, ni `~/.ssh`, ni `~/HealthPlatform`, ni `~/e2e-nuit`), `/run` vide (pas de socket Docker), environnement vidé (`--clearenv`) ; les jetons du couloir ne sont chargés que dans le sous-processus de restauration, jamais dans `run.sh` | `verify` : sonde dans la cage, et `git status --ignored` des clones (rien hors `bin/`, `obj/`, `node_modules/`…) ; aucun `JEUX_TESTS_FULL` |
| Aucun service de la VM joignable | réseau propre à la cage (pas de `--share-net`) ; seule sortie : le mandataire `audit.py proxy`, hors cage, par une socket Unix, qui n'ouvre qu'un `CONNECT` port 443 vers `chatgpt.com`, `api.openai.com`, `auth.openai.com` résolus en adresses publiques (refus et tunnels dans `proxy.log`) | `verify` : la sonde réseau voit les ports de la VM hors de la cage, aucun dans la cage (5432, 5341, 6379, 8400, 3001, 9090… et tout port en écoute), ni `1.1.1.1` en direct ; le mandataire refuse `127.0.0.1:5432`, `localhost`, `example.com` |
| Rien d'écrit par Codex ne s'exécute hors de la cage | `.git` des clones en lecture seule dans la cage ; après Codex, git ne tourne que désarmé (`audit.py collect` : sans jeton, sans configuration globale, `core.fsmonitor`, hooks, pager, diff externe et textconv neutralisés) ; `~/audit/ws` supprimé et recloné à chaque campagne ; `RAPPORT.md` copié seulement s'il est un fichier ordinaire (pas un lien) | `verify` : `.git` non inscriptible dans la cage |
| Seul du code versionné part chez OpenAI | la cage ne contient que les clones, le brief, le registre et une copie de `auth.json` de Codex | idem |
| Aucun extrait inventé, aucune donnée sensible publiée | `audit.py check --shas` : en-tête identique aux SHA de la campagne (`shas.json`), chaque `fichier:ligne` existe au SHA audité, l'extrait s'y trouve, un confirmé porte un diff qui figure dans `tests-{dépôt}.diff` capturé hors cage et une vraie sortie rouge (ni résumé vert, ni erreur de compilation), motifs NIR / INS / NIA / MSSanté / jeton refusés dans le rapport et dans les lignes ajoutées de chaque `tests-*.diff` publié, diff d'un dépôt hors campagne refusé | `check` sur la VM, puis sur le poste |

**Écart assumé avec la task** (règle 2 de task-577, « worker Orca `--agent codex` ») : Orca lance Codex en
`danger-full-access` avec le home réel (constaté le 2026-12-20 sur forge-6). Codex y lirait `~/.forge-vm.env` (jetons
GitHub, Azure DevOps, Claude) et les clones du couloir. La campagne passe donc par `ssh` et `Tools/audit/run.sh`, qui
enferme Codex dans la cage. Le choix de la VM suit les mêmes contrôles que `/pilote`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `Tools/audit/perimetres/{perimetre}.md` | le périmètre : `**Dépôts**:`, routes, services, questions, hors périmètre |
| `Tools/audit/brief-codex.md` | le brief de Codex (Codex ne lit pas `CLAUDE.md` dans la cage) : règles 1b, 12, 14, preuves, format |
| `Tools/audit/audit.py` | `prepare`, `verify`, `proxy`, `cage`, `collect`, `brief`, `check`, `finalize`, `next-id`. Tests : `python -m unittest Tools/audit/test_audit.py` |
| `Tools/audit/run.sh` | le côté VM : verrou, VM libre, clones neufs, restauration hors cage, mandataire, preuve d'isolement, Codex dans la cage, collecte désarmée, contrôle. Toute sortie écrit `STATUS`, interruption comprise |
| `Docs/audits/code/registre.md` | les findings `CODE-NNN`, déjà connus compris ; la table des campagnes |
| `Docs/audits/code/{campagne}/rapport.md` | le rapport, brut puis final, avec à côté `shas.json` et les diffs des tests de preuve (`tests-{dépôt}.diff`), que `check --shas` et `finalize` relisent |

`{campagne}` = `audit-{AAAA-MM-JJ}-{perimetre}`. C'est aussi l'identifiant de mesure (`--task {campagne}`).

## Déroulé

### 0. Pré-vol (poste)

- Le plan de contrôle est sur `develop`, à jour (`Tools/repos/pull.sh`), et `Tools/audit/run.sh` est sur
  `origin/develop` : la VM prend les outils d'`origin/develop`, jamais d'une copie locale non poussée.
- Le périmètre existe : `python Tools/audit/audit.py brief --perimetre {p} …` le lit, ou `ls Tools/audit/perimetres/`.
- `Tools/timing/step.sh start --task {campagne} --step audit`.

### 1. Choisir la VM (poste)

Liste des VM : `orca environment list` (elle fait foi, comme pour `/pilote`). Avec `--on forge-N`, seulement celle-là.
Pour chaque VM, dans l'ordre, la première qui passe les trois contrôles :

```bash
ssh -o BatchMode=yes forge-N 'python3 ~/HealthPlatform/Tools/e2e/nightly.py busy'      # 0 = libre
ssh -o BatchMode=yes forge-N '~/.local/bin/codex login status'                         # « Logged in »
ssh -o BatchMode=yes forge-N 'command -v bwrap timeout flock >/dev/null && mkdir -p ~/audit && flock -n ~/audit/LOCK true'
```

`nightly.py busy` refuse une VM dont le couloir a une task en `wip-`/`review-`, un port e2e pris ou un montage en
cours. Le troisième contrôle vérifie la cage (`bwrap`) et qu'aucune campagne ne tourne déjà. Aucune VM libre → `step.sh end --status skipped --note "aucune VM libre"`, le dire, s'arrêter.

**Limite assumée** : pendant la campagne (2 h au plus), `/pilote` ne voit pas la VM occupée. Ne pas lancer de
`/pilote` vers elle ; la campagne ne prend ni port ni Docker, seulement du CPU.

### 2. Lancer (poste → VM, détaché)

Les outils sont extraits d'`origin/develop` dans `~/audit/tools`, hors du couloir :

```bash
ssh -o BatchMode=yes forge-N "set -e; cd ~/HealthPlatform && git fetch -q origin develop \
  && rm -rf ~/audit/tools && mkdir -p ~/audit/tools \
  && git archive origin/develop Tools/audit Docs/audits/code/registre.md | tar -x -C ~/audit/tools \
  && mkdir -p ~/audit/out/{campagne} \
  && setsid nohup bash ~/audit/tools/Tools/audit/run.sh {perimetre} {campagne} \
     > ~/audit/out/{campagne}/nohup.log 2>&1 < /dev/null &"
```

`git fetch` ne touche que les références distantes du plan de contrôle du couloir, comme l'e2e de nuit. Borne :
`--timeout-min 120` par défaut (`AUDIT_TIMEOUT_MIN`). Modèle et effort : ceux de `/pilote --agent codex`
(`gpt-6.3-astra`, `high`).

### 3. Attendre (poste)

Une commande en arrière-plan (`run_in_background`) qui sonde toutes les 2 min jusqu'à `code=` différent de `running`
dans `~/audit/out/{campagne}/STATUS`, **2 h 15 au plus** (la borne de Codex, 2 h, plus la préparation) :

```bash
fin=$(( $(date +%s) + 8100 ))
until s=$(ssh -o BatchMode=yes forge-N "cat ~/audit/out/{campagne}/STATUS 2>/dev/null"); \
      echo "$s" | grep -qE '^code=[0-9]'; do
  [ "$(date +%s)" -lt "$fin" ] || { echo "code=délai"; break; }
  sleep 120
done; echo "$s"
```

`run.sh` écrit `STATUS` à chaque sortie, interruption (`TERM`, `INT`, `HUP`) comprise. `code=délai` (rien après 2 h 15 :
VM éteinte, processus tué net) se traite comme un **2** : lire `run.log`, ne rien publier.

### 4. Rapatrier et contrôler (poste)

```bash
mkdir -p Docs/audits/code/{campagne}
scp -q "forge-N:~/audit/out/{campagne}/{RAPPORT.md,shas.json,check.txt,isolement.txt,proxy.log,duree,tests-*.diff}" \
    "$SCRATCH/{campagne}/"
```

Selon `STATUS` :
- **2** (isolement non prouvé, outillage) ou **4** (Codex en échec ou hors délai) : lire `run.log` et
  `isolement.txt`, le dire, `step.sh end --status failed --note "{étape}"`. Rien n'est publié.
- **3** (VM occupée entre-temps, ou verrou d'une autre campagne) : revenir à l'étape 1.
- **1** (rapport refusé sur la VM) ou **0** : continuer, le contrôle du poste fait foi.

Le contrôle se rejoue sur le poste, contre les clones du poste mis à jour (`git fetch origin {branche}` dans chaque
dépôt du périmètre : `git show {sha}:{chemin}` y trouve les SHA audités sans changer de branche) :

```bash
python Tools/audit/audit.py check --report "$SCRATCH/{campagne}/RAPPORT.md" --registry Docs/audits/code/registre.md \
    --shas "$SCRATCH/{campagne}/shas.json" --clone api-mail=Api/Mail [--clone …]
```

`--shas` est **obligatoire** : l'en-tête écrit par Codex doit porter les SHA de `shas.json` (écrit par `prepare`, hors
cage), et le diff de chaque confirmé doit figurer dans le `tests-{dépôt}.diff` rapatrié à côté. Le dossier du rapport
porte le nom de la campagne : l'identifiant d'un finding déjà au registre n'est accepté que pour la source exacte
`Docs/audits/code/{campagne}/rapport.md`.

**Refus** : le rapport n'est pas publié. Écrire `Docs/audits/code/{campagne}/refus.md` (les lignes `REFUS`, la raison,
sans extrait du rapport), le dire. Une donnée sensible détectée se signale sans être recopiée.

### 5. Publier le rapport brut (poste)

Copier le rapport en `Docs/audits/code/{campagne}/rapport.md` (statut `à contre-vérifier` dans l'en-tête), et à côté
`shas.json` et les `tests-*.diff`. Commit et push par `Tools/lanes/lane.sh sync "chore(audit): {campagne} — rapport brut" {chemins}`.

### 6. Contre-vérification (poste, agent `reviewer`)

Un agent `reviewer` (lecture seule, Opus) reçoit **le rapport et les SHA**, sans l'avis du coordinateur. Consigne :

> Pour chaque finding de `Docs/audits/code/{campagne}/rapport.md`, cherche à le **réfuter** en lisant le code au SHA
> cité (`git -C {dépôt} show {sha}:{chemin}`), ses appelants (Serena pour api-mail et client-angular, sinon
> `git grep`) et ses tests. Un confirmé : rejoue mentalement le test joint, vérifie qu'il prouve le défaut annoncé et
> pas un artefact du test. Conclus pour chacun : `maintenu`, `requalifié` (verdict ou gravité changés, dis lesquels)
> ou `réfuté`, avec une raison d'une à trois phrases. Ne propose aucun correctif. Rends un bloc par identifiant.

Le coordinateur reporte chaque avis dans le rapport, sous le finding, **sans réécrire celui de Codex** :

```markdown
**Contre-vérification** : maintenu — {raison}
**Contre-vérification** : requalifié (gravité {avant} → {après}) — {raison}
**Contre-vérification** : requalifié (verdict {avant} → {après} ; gravité {avant} → {après}) — {raison}
```

Une requalification nomme ce qui change, avant le `—` : `finalize` en tire la gravité retenue, qui va au bilan
(« Après contre-vérification ») et au registre (`mineur (critique à l'audit)`). Sans `gravité X → Y` ni
`verdict X → Y`, le contrôle final la refuse.

Un désaccord n'est pas tranché par la forge : les deux avis restent, l'humain lit.

### 7. Finaliser et publier (poste)

```bash
python Tools/audit/audit.py finalize --report Docs/audits/code/{campagne}/rapport.md \
    --registry Docs/audits/code/registre.md --report-rel Docs/audits/code/{campagne}/rapport.md \
    --shas Docs/audits/code/{campagne}/shas.json --clone api-mail=Api/Mail [--clone …] --duree "{durée de Codex}"
```

`--shas` y est exigé. Un identifiant déjà attribué à une autre source fait échouer `finalize` (code 2) : rien n'est
écarté en silence.

`finalize` passe le statut à `final`, écrit le `## Bilan` (verdict × gravité, contre-vérification, déjà connus,
durée), rejoue le contrôle complet (contre-vérification comprise) et ajoute les lignes au registre. Il n'écrit rien
s'il refuse. Ajouter ensuite à la main la ligne de la campagne dans la table `## Campagnes` du registre.

`Tools/lanes/lane.sh sync "chore(audit): {campagne} — rapport final" Docs/audits/code/{campagne} Docs/audits/code/registre.md`

### 8. Notifier, mesurer, nettoyer

```bash
Tools/notify/notify.sh send "🔎 Audit de code {perimetre} : {n} finding(s) — {c} confirmé(s), {p} plausible(s), \
{e} écarté(s) ; {m} maintenu(s) après contre-vérification. Docs/audits/code/{campagne}/rapport.md"
Tools/timing/step.sh end --task {campagne} --step audit --status ok --note "{n} findings, {m} maintenus"
ssh forge-N 'chmod -R u+rwX ~/audit/ws 2>/dev/null; rm -rf ~/audit/ws ~/audit/codex-home'   # out/ reste pour relecture
```

**Rien d'autre ne part sur Telegram** : ni extrait, ni titre de finding, ni description de défaut.

### 9. Rapport à l'humain

Une table : identifiant, titre, gravité, verdict de Codex, avis de Claude. Puis : « Dites-moi lesquels deviennent une
task ; `/po` les rédigera et passera leur ligne du registre en `task` ». **Ne jamais rédiger de task.**

## Mesure et retrait (règles d'or 5 et 6)

- Par campagne : durée (`step.sh --step audit`), findings par verdict et gravité, part maintenue, part déjà connue
  (`## Bilan` du rapport, table `## Campagnes` du registre).
- Dans le temps : la part des findings devenus `task` puis `corrigé` (registre).
- **Retrait** : après trois campagnes, si aucune n'a produit de finding critique ou majeur **maintenu** et devenu task,
  la forge propose le retrait du dispositif, chiffres à l'appui (seuil posé par le PO, à confirmer par l'humain).

## Règles

- Jamais sur une VM occupée, jamais depuis une VM : le coordinateur est le poste.
- Jamais de push depuis la VM. Le seul écrit poussé est le rapport, par `lane.sh sync` du poste.
- Jamais `next` ni `master` (client-angular : `feature/nova-mss-weda-integration`).
- Jamais de correctif, jamais de task. L'humain choisit.
- Un nouveau périmètre est un fichier de `Tools/audit/perimetres/` relu par l'humain avant sa première campagne
  (règle d'or 7) : il dit ce que Codex lira et enverra à OpenAI.
