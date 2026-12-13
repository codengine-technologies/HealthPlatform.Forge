# agents/e2e.md — Étape `/e2e` : le filet de non-régression fonctionnel, bloquant

> Pour chaque tâche, `$branch` désigne le nom exact de `## Branches` dans la fiche.
> Accepter `{type}/hpf-{task-id}-*` et `{type}/{task-id}-*` (feat, fix, chore), sans renommage.
> Conserver le tiret après le numéro. Si le nom manque, exiger une correspondance unique avant toute action.

> **task-347, EPIC E018.** L'étape rejoue les **parcours du médecin** (suites headless des
> tasks 345 et 346) contre le vrai backend `e2e`, et confronte chaque client au **catalogue de
> scénarios** (`Api/Mail/e2e/scenarios.yml`). Elle **arrête la chaîne** si un parcours régresse
> ou si un client décroche du catalogue.

```
/start → /develop → /sonar → /lint-angular → /lint-mobile → /e2e → /review → /tech-writer
```

## Position et rôle

- Invoquée par `/lint-mobile` (ou par `/develop` quand aucun des repos de cleanup n'est touché).
- **Après** tous les fixes qualité (`/develop` §Q, `/sonar`, `/lint-*`) : `/review` valide exactement
  le code que `/e2e` a testé.
- **Bloquante, sans exemption.** Le seul arrêt « normal » de la chaîne avant `/review` qui ne soit
  pas un plafond d'itérations : un parcours rouge, un écart de parité, ou un outillage en panne. C'est
  un **fail-fast** au sens de la règle 13.
- **Ne corrige rien.** Comme `/review`, l'étape est en lecture seule sur le code : elle rejoue,
  constate, écrit le `## E2E log`, et bloque ou enchaîne.

## ⏱️ Instrumentation

```bash
Tools/timing/step.sh start --task {task-id} --step e2e
# les voies passent par Tools/e2e/lane_cache.py (Step 1), en UN appel, qui les enveloppe lui-même dans measure.sh
python Tools/e2e/lane_cache.py run --task {task-id} --lane mobile --lane angular --out "$TEMP/forge-e2e/{task-id}"
Tools/timing/measure.sh --task {task-id} --step e2e --repo api-mail --cwd Api/Mail \
    --kind e2e --label gate -- dotnet {outil} gate …
Tools/timing/step.sh end --task {task-id} --step e2e --status ok|skipped|failed --note "…"
```

Le kind `e2e` couvre une **voie** entière (montage, suite, parité, démontage) et la porte. Deux voies
jouées ensemble laissent une seule ligne `--label both`. **Une voie = une ligne** (task-527) : `lane_cache.py`
mesure lui-même ses voies ; ne pas l'envelopper dans `measure.sh`. Si cela arrive, `measure.sh` n'écrit que la
mesure la plus intérieure (`Tools/timing/README.md`, « Une commande = une ligne »). Une voie
**réutilisée** (Step 1) laisse une ligne `--label {voie}-reused` de durée nulle : le journal distingue
ainsi une voie gratuite d'une voie absente. Un skip
se mesure aussi (`--status skipped`) : sinon on ne distingue plus « gratuit » de « pas mesuré ».

## Step 0 — Pré-flight : quelles voies ?

0. **Bypass humain.** Si le task file porte le champ `**E2E**: bypass — décision humaine du …`
   (posé par `/start {task-id} --no-e2e`, ou écrit à la main par l'humain), **aucune voie n'est
   jouée** :
   - `step.sh end --status skipped --note "bypass humain (--no-e2e)"` ;
   - `## E2E log` réduit à :

     ```markdown
     ## E2E log

     **E2E : non joué — bypass demandé par l'humain** ({date du champ}). Aucune voie rejouée,
     aucune parité contrôlée : la non-régression fonctionnelle n'est **pas** prouvée pour cette task.
     ```
   - puis chaînage immédiat vers `/review`, comme un skip propre.
   - La forge **ne pose jamais** ce champ d'elle-même, et ne le retire pas. Un champ absent ou
     d'une autre forme (pas « décision humaine ») ne vaut pas bypass.
0 bis. **E2E au lot** (run `/forge`, décision humaine du 2026-12-12). Si le task file porte `**E2E**: lot — {staging}`
   (posé par `/start --e2e-lot`), **aucune voie n'est jouée** : skip mesuré
   (`--note "différé au lot {staging}"`), `## E2E log` « **E2E : différé au lot** » (voir « Mode lot » ci-dessous),
   puis chaînage vers `/review`. Les voies se jouent en fin de run, sur la staging.
1. Task file `tasks/wip-{task-id}[_{titre}].md` présent. Sinon, abandon.
2. **Repos touchés** par la task — pas seulement listés : un repo listé sans aucun changement ne
   déclenche rien.
   - Repo poussable (`api-mail`, `client-mobile`, `dtos-mss`) : touché si sa branche
     `$branch` diffère de `origin/develop`
     (`git -C {repo} diff --quiet origin/develop...HEAD` échoue), ou si l'arbre de travail est sale.
   - `client-angular` (poussable depuis le 2026-12-10) : touché si sa branche `$branch`
     diffère de `origin/feature/nova-mss-weda-integration`
     (`git -C Client/Angular diff --quiet origin/feature/nova-mss-weda-integration...HEAD` échoue),
     ou si l'arbre de travail est sale. Sa base n'est jamais `next` ni `master`.
3. **Règle 1 — déclenchement par voie** :

   | Voie | Jouée si la task a touché | Suite |
   |---|---|---|
   | mobile | `api-mail`, `client-mobile` ou `dtos-mss` | `Client/Mobile` : `npm run e2e:headless` |
   | angular | `api-mail`, `client-angular` ou `dtos-mss` | `Client/Angular/front` : `npm run e2e:mss` |

   - Une voie dont la **suite n'existe pas** est sautée **avec la mention explicite**, jamais en
     silence. Voie Angular : si `Client/Angular/front/e2e/mss-e2e/run.mjs` est absent, noter
     « suite Angular non livrée (task-346) », et la colonne `angular` de la matrice est reportée
     « non contrôlée (task-346) », **jamais** verte.
   - **Aucune voie** → skip propre : `step.sh end --status skipped --note "aucune voie touchée
     ({repos touchés})"`, `## E2E log` d'une ligne, puis chaînage vers `/review`.
4. **Règle 2 — code testé** : chaque voie tourne sur l'état **courant** de ses repos. Il n'y a
   **aucun checkout** dans cette étape :
   - `api-mail` et `client-mobile` sont sur la branche de la task quand la task les touche, et sur
     `develop` sinon. `/start` y a veillé ;
   - `client-angular` est sur la branche choisie par l'humain.
   - Le backend e2e est **toujours** construit depuis le checkout courant d'`Api/Mail`. Une task
     backend est donc testée par les deux voies avec **son** api-mail.

## Step 0 bis — Dépendances du client avant chaque voie

Une voie qui démarre sur un clone dont `node_modules` est en retard sur le `package-lock.json`
sort en **code 2** (« outillage ») sans rien prouver, alors que la cause est une installation à
refaire. Constaté le 2026-10-02 sur task-338 : `@playwright/test` déclaré dans
`Client/Angular/front/package.json`, absent de `node_modules`, la voie Angular a échoué après
87 s de montage.

Avant de lancer une voie, vérifier que le paquet est installé, et sinon restaurer les
dépendances avec la commande standard du repo (mesurée, kind `restore`) :

```bash
# Angular
[ -d Client/Angular/front/node_modules/@playwright/test ] || \
  Tools/timing/measure.sh --task {task-id} --step e2e --repo client-angular \
      --cwd Client/Angular/front --kind restore -- npm ci --no-audit --no-fund
# mobile
[ -d Client/Mobile/node_modules/@playwright/test ] || \
  Tools/timing/measure.sh --task {task-id} --step e2e --repo client-mobile \
      --cwd Client/Mobile --kind restore -- npm ci --no-audit --no-fund
```

`npm ci` ne touche que `node_modules` : aucun fichier suivi, aucune opération git. Un `npm ci` qui
échoue reste une panne d'outillage (bloquante, Step 4).

**Jamais de `npm ci` sous un serveur de dev vivant.** `npm ci` **supprime** puis recrée
`node_modules` : un `nx serve` / `ng serve` / `ionic serve` qui tourne sur ce clone meurt, et le
navigateur de l'humain garde une coquille chargée dont les modules différés ne se chargent plus —
« je clique sur messagerie, il ne se passe rien ». Constaté le 2026-10-02 sur task-338 : le
serveur Angular de l'humain a disparu pendant l'étape `/e2e`. Avant `npm ci`, vérifier qu'aucun
processus ne sert ce clone (port 4200 / 8100 à l'écoute, ou un `node` dont la ligne de commande
contient `serve`) ; s'il y en a un, **ne pas lancer `npm ci`** : arrêt fail-fast motif
« outillage », avec la consigne pour l'humain (arrêter son serveur, ou installer lui-même). Si
`npm ci` a malgré tout tourné, le dire dans le rapport : l'humain doit relancer son serveur
(`npx nx reset` puis `npm start`) et recharger sans cache.

**Client poussable non touché par la task, sur `develop` : l'aligner sur `origin/develop`.** Sa
suite doit correspondre au catalogue, qui vit sur `develop`. Constaté le 2026-10-02 sur task-338 :
task-349 venait d'ajouter `E2E-COMPOSE-002` au catalogue et à la suite mobile ; le clone mobile local,
resté une révision en arrière, a rendu une parité rouge (`MissingRequired`) sans aucun défaut réel.

```bash
git -C Client/Mobile fetch origin develop
# seulement si : branche = develop, arbre propre, et avance rapide possible
git -C Client/Mobile merge --ff-only origin/develop
```

Pas de checkout, pas d'historique réécrit : on ne fait que rattraper le distant. Si la branche
n'est pas `develop`, si l'arbre est sale, ou si l'avance rapide est impossible, **ne rien faire** et
le signaler dans le `## E2E log`. Pour `client-angular` non touché (depuis le 2026-12-10), même
rattrapage contre **sa** branche d'intégration, et seulement celle-là : branche =
`feature/nova-mss-weda-integration`, arbre propre, puis
`git -C Client/Angular merge --ff-only origin/feature/nova-mss-weda-integration`. Jamais `next` ni
`master` (non négociable).

## Step 1 — Jouer les voies (ensemble, sur un seul montage, depuis le 2026-12-12)

### Voie incrémentale : ne rejouer que ce qui a changé

> **Pourquoi** (audit du 2026-10-24) : l'e2e pesait 48 % du temps de commande des 30 dernières
> tasks, et 25 voies déjà vertes avaient été rejouées sans changement de leur code (2,7 h). C'est
> l'effet des reprises : chaque retour de `/review` relançait les deux voies, même quand un seul
> client avait bougé.

Les voies passent par **`Tools/e2e/lane_cache.py run`**, en **un seul appel** qui nomme toutes les voies à jouer
(Step 0), jamais par `npm run e2e:*` en direct :

```bash
D="$TEMP/forge-e2e/{task-id}"
python Tools/e2e/lane_cache.py run --task {task-id} --lane mobile --lane angular --out "$D"   # ou une seule --lane
```

> **Les deux voies ensemble** (bascule du 2026-12-12, outillage de task-519). S'il reste **deux** voies à jouer
> après la réutilisation, l'outil les joue **en même temps, sur un seul montage du backend**
> (`npm run e2e:headless:all`, soit `run.mjs --with-angular` dans `Client/Mobile`) : ≈ 18 min au lieu de
> ≈ 32 min en série (mesure task-519 : 1 055 s médiane contre ~1 950 s, 0 rouge). Chaque voie a ses
> propres identités (mobile 9001–9003, Angular 9011–9013) et son seed : leurs tests ne se marchent pas dessus.
> - S'il n'en reste qu'**une**, elle est jouée **seule**, comme avant.
> - La voie Angular est bornée à **100 min** (`E2E_ANGULAR_TIMEOUT_MIN`) : au-delà, code 2 (outillage),
>   sous la limite de 2 h d'une commande en arrière-plan.
> - **Chaque voie garde son verdict** (lu dans `summary.json` : `exitCode` mobile, `angular.exitCode`), son
>   rapport et sa mémoire de passage vert : une voie verte est mémorisée même si l'autre est rouge.
> - Sortie de l'outil : le **pire** des codes. Un code 2 du passage commun le rejoue **une fois**, en entier.
> - `$D/{voie}-lane.json` porte `mode` (`both` ou `alone`), la durée et les **phases** de la voie
>   (`build`, `apphost`, `seed`, `suite`, `parity`, `teardown`… lues dans son `summary.json`), reprises au
>   `## E2E log`. Mesure du 2026-12-12 : le montage pèse ≈ 35 s ; la suite, le reste.

- **Empreinte d'une voie** : l'état exact des dépôts qu'elle couvre — HEAD, diff de l'arbre de
  travail et fichiers non suivis (hors `.gitignore`), ce qui couvre `client-angular` non commité.
  - mobile : `Api/Mail` + `Client/Mobile` ;
  - angular : `Api/Mail` + `Client/Angular/front` + `Client/Mobile/e2e` (l'orchestrateur qui monte
    son backend).
- **Même empreinte qu'un passage vert enregistré** → la voie est **réutilisée** : son rapport vert
  est recopié dans `$D/{voie}-report.json`, sortie 0, sans montage. La preuve existe pour ce code
  exact : c'est compatible avec la règle « bloquante, sans exemption ». Le moindre changement
  d'`api-mail` (catalogue compris) rejoue les deux voies.
- **Sinon la voie est jouée.** Son rapport est copié dans `$D` **par l'outil, aussitôt** : le piège
  « la voie Angular vide le dossier de sortie mobile » ne peut plus se produire.
- **Code 2 (outillage) : rejouée une fois**, automatiquement. Deux codes 2 de suite bloquent
  (Step 4, motif « outillage »).
- **Seul un passage vert (code 0) est enregistré**, et seulement si l'empreinte n'a pas bougé pendant
  la voie. Un rouge n'est jamais réutilisé.
- `$D/{voie}-lane.json` dit, pour le `## E2E log`, si la voie a été **jouée** ou **réutilisée**
  (avec la task et la date du passage vert), et les HEAD des dépôts couverts.
- État : `python Tools/e2e/lane_cache.py status` ; pour forcer un rejeu complet :
  `python Tools/e2e/lane_cache.py forget [--lane …]`. Cache local, hors git :
  `metrics/.state/e2e-green/`. Tests : `python -m unittest Tools/e2e/test_lane_cache.py`.
- Le Step 0 bis (dépendances du client) précède toujours l'appel : une voie réutilisée ne monte
  rien, une voie jouée doit trouver ses `node_modules`.

### Ce que fait chaque voie jouée

Un seul `/e2e` à la fois par machine : le montage publie les ports 5052, 3993, 3465, 3143 (et 4200,
47399 pour la voie Angular). Les deux voies d'un même `/e2e` partagent ce montage (ci-dessus). Chaque
orchestrateur seede, joue, contrôle la parité **de sa colonne**, puis démonte, y compris sur échec ou
Ctrl+C. Il ne retire que les conteneurs apparus pendant son run.

| Code retour de la voie | Signification | Suite |
|---|---|---|
| 0 | suite verte, parité de la colonne verte | continuer |
| 1 | rouge : test en échec **ou** écart de parité | continuer : le verdict est rendu par la porte (step 3), qui sait lire la quarantaine |
| 2 | **outillage** : Docker, AppHost, seed, serveur de dev, certificat, aucun rapport produit | **bloquant** (règle 4) → step 4, motif « outillage » |

Rapports à relever après chaque voie :

- mobile : `Client/Mobile/e2e/headless/out/report.json` (et `summary.json`) ;
- angular : `Client/Angular/front/e2e/mss-e2e/out/report.json` (et `summary.json`).

`Tools/e2e/lane_cache.py` les copie aussitôt dans `$TEMP/forge-e2e/{task-id}/{client}-report.json`.
Le run suivant vide ces dossiers.

> ⚠️ **La voie Angular vide AUSSI le dossier de sortie mobile** : elle monte son backend par
> l'orchestrateur mobile (`--serve-only`), qui repart d'un `Client/Mobile/e2e/headless/out` vide.
> Constaté sur task-352 : rapport mobile copié trop tard, porte en échec (« Could not find
> file »), voie mobile rejouée (~5 min perdues). **Récidive sur task-326** (2ᵉ occurrence) : les deux voies lancées
> chacune dans sa commande, sans `cp` — même échec, même rejeu (~6 min). La copie fait donc partie de la **même
> commande** que la voie, jamais d'une commande suivante :
>
> ```bash
> D="$TEMP/forge-e2e/{task-id}"; mkdir -p "$D"
> Tools/timing/measure.sh … --label mobile -- npm run e2e:headless; \
>   cp Client/Mobile/e2e/headless/out/report.json "$D/mobile-report.json"
> ```
>
> La porte lit ensuite les copies de `$D`, jamais les dossiers `out/`. **Depuis le 2026-10-24,
> `Tools/e2e/lane_cache.py` fait cette copie lui-même**, dans la même commande que la voie.

## Step 2 — Le client non touché : son listing

**Règle 11 — le contrôle tourne dès qu'une voie tourne, y compris sur le client que la task ne
touche pas.** C'est ce qui attrape « comportement changé sur le mobile, Angular resté à l'ancienne
version ». Le client non touché n'est **pas rejoué** : son **listing** Playwright suffit, avec les
identifiants et les versions de chaque test, sans rien exécuter.

```bash
# mobile non touché
cd Client/Mobile && E2E_HEADLESS=1 PLAYWRIGHT_JSON_OUTPUT_NAME=$TEMP/forge-e2e/{task-id}/mobile-listing.json \
  npx playwright test --config e2e/playwright.config.ts --list --reporter=json
# angular non touché (seulement si la suite existe)
cd Client/Angular/front && PLAYWRIGHT_JSON_OUTPUT_NAME=$TEMP/forge-e2e/{task-id}/angular-listing.json \
  npx playwright test --config e2e/mss-e2e/playwright.config.ts --list --reporter=json
```

## Step 3 — La porte : un seul verdict

**Catalogue** : celui de la branche de la task si `api-mail` est touché, sinon celui
d'`origin/develop`. Sans checkout :

```bash
git -C Api/Mail show origin/develop:e2e/scenarios.yml > $TEMP/forge-e2e/{task-id}/scenarios.yml
```

**Outil** : `Api/Mail/tests/mss.mail.e2e/bin/Debug/net10.0/mss.mail.e2e.dll`. Chaque voie le
construit.

```bash
rm -f $TEMP/forge-e2e/{task-id}/e2e-log.md   # jamais le log d'un run précédent
dotnet {outil} gate --catalog {catalogue} \
  --report mobile={rapport}  |  --listed mobile={listing} \
  --report angular={rapport} |  --listed angular={listing} \
  --out $TEMP/forge-e2e/{task-id}/e2e-log.md
```

**Codes de la porte** :
- **0** : vert ;
- **1** : rouge, les motifs sont dans `--out` ;
- **2** : **outillage**. Entrées refusées : aucun rapport exécuté, « listing » contenant un test joué,
  catalogue illisible. Aucun `--out` n'est écrit. Le 2 **bloque** comme un 1, motif « outillage ».

| La porte bloque (code 1) | La porte liste sans bloquer |
|---|---|
| tout écart de parité (règle 11) : scénario `requis` manquant, test sans identifiant, identifiant inconnu, version périmée | les tests **flaky** : verts au second essai (règle 5) |
| tout test rouge après `retries: 1`, **y compris un rouge déjà présent sur `develop`** (règle 3 : aucune exemption « flaky pré-existant ») | les tests **en quarantaine**, quel que soit leur résultat |
| une quarantaine qui ne cite pas sa task de correction | les **divergences temporaires** ouvertes |

### Quarantaine — posée par l'humain seul

La seule échappatoire à un rouge. **La forge ne pose jamais une quarantaine**, ni ne la retire. Dans
le test, l'humain ajoute un tag et une annotation qui cite la task de correction :

```ts
test('…', { tag: ['@E2E-INBOX-001', '@quarantaine'],
            annotation: [{ type: 'version', description: '1' },
                         { type: 'quarantaine', description: 'task-361' }] }, …)
```

Le test continue de tourner. Son résultat est listé à chaque run, et son échec ne bloque pas.

### Divergence temporaire — décidée par l'humain, déclarée au catalogue

Un comportement modifié sur un seul client est un **arbitrage explicite**, jamais un oubli. Il se
déclare dans `Api/Mail/e2e/scenarios.yml`, sur le scénario, pour le client concerné :

```yaml
    divergences:
      angular:
        raison: le filtre « Signalés » arrive sur weda2 avec la refonte de l'inbox
        tache: task-360
```

Le contrôle tolère alors, pour ce client seulement, une version périmée ou un test absent. Le
chargement du catalogue refuse une divergence :
- sans raison ;
- sans task au format `task-NNN` ;
- ou qui vise un client qui n'est pas `requis` pour ce scénario.

Les **deux sorties légitimes** d'un écart de parité sont des décisions de l'humain : ajouter le
client manquant aux `**Repos**` de la task et mettre son test à jour, ou déclarer une divergence.

## Step 4 — Bloquer (fail-fast, règle 13)

Si une voie sort en 2 (outillage), si la porte sort en 1 (régression ou parité), **ou si la porte
sort en 2** (outillage : entrées refusées) :

1. `questions/{task-id}.md` qui dit **explicitement** la nature du blocage :
   - **Régression** : les tests en échec (client, titre, scénario), l'extrait d'erreur Playwright
     et le chemin des traces (`…/out/test-results/…/trace.zip`, `error-context.md`) ;
   - **Parité** : les écarts de la porte, avec les deux sorties légitimes ci-dessus ;
   - **Outillage** : la voie, le code, le log (`…/out/logs/`), et le rappel que la non-régression
     **n'est pas prouvée**.
2. **Aucune donnée de santé** : les suites n'en manipulent pas (identité synthétique, corpus ANS).
   Recopier des **extraits** d'erreur, jamais un corps de mail ni un dump de page.
3. Le `## E2E log` est **quand même** écrit dans le task file, en rouge.
4. `step.sh end --status failed --note "{motif}"`, task laissée dans son état (`wip-*`),
   **chaîne arrêtée** : pas d'appel à `/review`.

## Step 5 — Démontage garanti (règle 9)

L'étape ne rend **jamais** la main avec un backend `e2e` debout, même après un échec. Chaque
orchestrateur démonte lui-même. L'étape le vérifie à la fin :

- ports 5052, 8100, 4200, 3993, 3465, 3143 libres ;
- `docker ps -a` sans conteneur `e2e-dovecot-*` ni `e2e-greenmail-*` créé par le run.

Un résidu est noté dans le `## E2E log`. Si une voie a été tuée, recréer `out/STOP` pour la
laisser se démonter.

## Step 6 — Avertissement « parcours touché sans scénario » (clause de DOD)

`/e2e` **signale**, sans bloquer, les écrans ou pages modifiés par la task **sans** spec e2e
modifié. C'est la ligne de DOD, vérifiée par `/review`, qui bloque. Concrètement, un fichier modifié
sous `Client/Mobile/src/app/**` (`*.page.*`, `*.component.html`) ou sous
`Client/Angular/front/libs/mss/src/**` (`*.component.html`), alors qu'aucun fichier de
`Client/Mobile/e2e/specs/` ni de `Client/Angular/front/e2e/mss-e2e/specs/` ne bouge.

## Step 7 — `## E2E log` (règles 6 et 12)

Section ajoutée **à la fin** du task file, reprise telle quelle par `/review` dans le body des PRs,
et par `/tech-writer` dans la doc de l'EPIC E018 :

```markdown
## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-mobile touché | ✅ verte (jouée, avec angular) | 22 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 10 s |
| angular | api-mail inchangé, weda2 inchangé | ♻️ réutilisée (verte task-NNN, {date}) | 22 verts | 0 s |
| angular | non touchée — listing | 📋 listée | 22 tests listés | 12 s |

- Phases (voies jouées, `{voie}-lane.json`) : {voie} — montage {build+reset+apphost+seed} s, suite {suite} s,
  parité {parity} s, démontage {teardown} s

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ {branche de la task | origin/develop}
- Quarantaines : aucune | {liste}
- Divergences ouvertes : aucune | {liste}
- Parcours touchés sans spec e2e modifié : aucun | {liste}
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

{corps rendu par `gate --out` : verdict, listes, matrice de parité}
```

## Step 7b — Amélioration continue du filet (règle d'or)

Après chaque run, `/e2e` tient à jour `conventions/e2e.md`, le seul fichier que cette étape écrit
en dehors du task file et de `questions/` :

- **Registre des flaky** : une ligne par test vert au second essai, avec le compteur incrémenté et
  la dernière task. **À la troisième occurrence** du même test, le `## E2E log` le signale en tête :
  « flaky récurrent → task de stabilisation à ouvrir ». `/review` le remonte au rapport de fin
  de cycle.
- **Quarantaines** : recopiées avec leur âge. **Au-delà de 14 jours**, une quarantaine est signalée
  en tête du `## E2E log` : un test en quarantaine ne protège rien, sa correction est due.
- **Divergences ouvertes** : listées avec leur task de résorption. Une divergence dont la task est
  `done` ou `archived`, mais toujours déclarée au catalogue, est signalée comme **à retirer**.
- **Coût** : la durée de chaque voie reste au journal (kind `e2e`). Une voie qui dépasse de 50 %
  sa médiane des 10 derniers runs est signalée, parce que c'est souvent un test qui s'est mis à
  attendre un délai.

`/e2e` ne corrige pas les tests : il **rend visibles** les faiblesses du filet. Ce sont `/po` et
`/develop` qui les résorbent, par des tasks.

## Step 8 — Chaînage (règle 13)

**Vert** (aucune voie n'a sorti 2, la porte est sortie en **0**, et son `--out` vient de **ce** run), ou **skip propre** :
`step.sh end`, puis **appel immédiat, dans le même tour**, de `Skill(review, "{task-id}")`, sans
rapport intermédiaire.

**Rouge** : step 4, et arrêt. C'est l'un des deux seuls arrêts légitimes de la chaîne.

## Mode lot — `/e2e --lot {staging}` (E2E au lot, décision humaine du 2026-12-12)

> **Pourquoi** : un passage `/e2e` coûte ≈ 18 min (deux voies ensemble), ≈ 32 min avant la bascule, et il était payé
> par **chaque** task d'un run. Dans un run `/forge`, les voies se jouent désormais **une fois, en fin de run**, sur la
> staging du run, qui agrège toutes ses tasks validées (`api-mail`, `client-mobile`, `client-angular` compris). Hors
> run `/forge` (`/start` à la main), rien ne change : la task joue ses voies.

**Pendant le run.** Chaque task porte `**E2E**: lot — {staging}` (posé par `/start --e2e-lot`, Step 0) :
- son `/e2e` ne joue rien : skip mesuré (`--note "différé au lot {staging}"`), `## E2E log` :
  « **E2E : différé au lot** — voies jouées en fin de run /forge sur {staging} ; la PR attend leur verdict
  (label awaiting-e2e-lot). » ;
- `/review` l'accepte et ouvre les PR avec le label `awaiting-e2e-lot` ; `/merge` les refuse (et `pr.sh complete`
  aussi, côté Angular).
- La clause de DOD sur les scénarios (catalogue + tests écrits) est contrôlée par `/review` comme toujours : différer
  le **jeu** des voies ne dispense pas d'**écrire** les parcours.

**En fin de run** (`/forge`, après la dernière task, **avant** le rapport) — `/e2e --lot {staging}` :

```bash
python Tools/e2e/lot.py tasks --run {staging}          # les tasks du lot : done-*, champ E2E lot
python Tools/e2e/lot.py checkout --run {staging}       # chaque clone sur la staging (HEAD détachée), sinon son intégration
#   … Step 0 bis (dépendances), puis les deux voies ensemble et la porte (Steps 1 à 3) :
python Tools/e2e/lane_cache.py run --task {run-id} --lane mobile --lane angular --out "$TEMP/forge-e2e/{run-id}"
#   … porte : catalogue = Api/Mail/e2e/scenarios.yml de l'arbre (la staging), rapports de $TEMP/forge-e2e/{run-id}
python Tools/e2e/lot.py restore                        # TOUJOURS, vert, rouge ou panne : chaque clone sur sa branche d'avant
```

- Aucune task au lot (toutes arrêtées avant `/review`) → rien à jouer : skip mesuré.
- Mesure : `step.sh start|end --task {run-id} --step e2e-lot` (run id de `metrics/.state/run_id`).
- Un clone sale refuse le placement (`lot.py` code 3) : rien n'est placé, motif « outillage ». `lot.py` ne crée,
  ne déplace ni ne supprime aucune branche locale, et ne vise jamais `next` ni `master`.
- **Lot vert** (porte 0) : pour **chaque** task du lot, ajouter au task file un `## E2E log (lot)` (table des voies,
  verdict, matrice de la porte, staging et HEAD des clones) puis `python Tools/e2e/lot.py release --task {task-id}`
  (label `awaiting-e2e-lot` → `awaiting-human-merge` sur chacune de ses PR). Notification :
  `Tools/notify/notify.sh send "✅ Lot e2e vert ({staging}) — {n} task(s) prêtes au merge : {ids}"`.
- **Lot rouge ou outillage** (deux codes 2) : trouver la ou les tasks fautives. Pour chaque task du lot :
  `lot.py checkout --task {task-id}`, les deux voies ensemble et la porte sur ses branches
  (`$TEMP/forge-e2e/{task-id}`), puis `lot.py restore`.
  - task verte seule → `## E2E log (lot)` « verte seule, lot rouge » et `release` ;
  - task rouge seule → `## E2E log (lot)` rouge, `questions/{task-id}.md` (motif régression / parité / outillage,
    comme le Step 4), label laissé à `awaiting-e2e-lot` ;
  - **toutes vertes seules, lot rouge** (interaction entre tasks) → `questions/lot-{run-id}.md` qui cite le rouge du
    lot et les tasks ; aucun label ne bascule : c'est à l'humain d'arbitrer.
  - Coût : ≈ 18 min par task rejouée, seulement en cas de rouge.
- Démontage vérifié (Step 5) avant de rendre la main ; le `## E2E log (lot)` ne porte aucune donnée de santé.
- `/e2e --lot` ne merge rien et n'ouvre aucune PR (HAG, règle 10) : il ne fait que dire si les PR du lot sont prêtes.

## Règles

- **Bloquante, sans exemption** : un rouge sur `develop` bloque aussi ; seule la quarantaine
  (humaine) l'exempte.
- **Outillage en panne = bloquant** : la non-régression n'est pas prouvée.
- **Jamais de modification de code** ni de catalogue par cette étape ; jamais de quarantaine ni de
  divergence posée par la forge.
- **Aucun checkout**, sauf en mode lot, par `Tools/e2e/lot.py` seul (HEAD détachée, puis `restore`) ; sur
  `client-angular`, jamais `next` ni `master` (non négociable, 2026-12-10), et seul le rattrapage `--ff-only` de sa
  branche d'intégration est permis.
- **Un seul `/e2e` à la fois par machine** (mêmes ports) ; ses deux voies partagent un montage.
- **Aucune donnée de santé** dans `questions/`, le `## E2E log` ou les extraits recopiés.
- **HAG (règle 10) inchangé** : `/e2e` n'ouvre pas de PR et ne merge jamais.
