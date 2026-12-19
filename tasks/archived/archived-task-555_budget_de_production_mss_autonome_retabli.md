# todo-task-555 — Rétablir le budget de production de l'application autonome MSS

**Repos**: client-angular
**Couloir**: forge-4
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-19, transmise par le coordinateur `pilote-forge`. Le même jour, l'humain a accordé une
> dérogation tracée aux tasks Angular en vol (`questions/task-549.md` et `questions/task-546.md`, en tête : « Résolu le
> 2026-12-19 par l'humain ») : le budget reste inchangé et l'échec est cité dans le `## Lint log` et dans la PR.
> **Cette task rétablit le contrôle** : après elle, `mss:build:production` repasse sur la branche d'intégration, et la
> dérogation n'a plus lieu d'être.
>
> **US limitée à un seul dépôt** : le défaut est propre au build de l'application autonome `mss` du monorepo Nx de
> `client-angular`. Aucun autre client et aucun backend ne sont concernés.

## Ce qui est établi (lecture du 2026-12-19)

- **L'échec** : depuis `Client/Angular/front`,
  `npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3` (étape build de
  `/lint-angular`) échoue sur `mss:build:production` :
  `✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.36 MB with a total of 2.36 MB.`
  Constaté par task-549 (forge-3) et task-546 (forge-5), 2,37 Mo sur leurs branches.
- **Il ne vient d'aucune task** : reproduit dans une extraction isolée de `origin/feature/nova-mss-weda-integration`
  à `f711f3a4`, sans aucune task, avec `npx nx build mss --output-style=static` : 2,36 Mo. Le build de `weda2`
  passe, et les tests Nx de task-546 aussi.
- **La limite** : `front/apps/mss/project.json`, `targets.build.configurations.production.budgets` :
  `{ "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" }`. Seul commit sur ce fichier dans
  l'historique de la branche d'intégration : `5553c561` (« Merged PR 6849: poc mono repo »). Le budget n'a donc jamais
  bougé depuis la création de l'application. C'est le contenu du paquet initial qui a grossi.
- **Ce qui n'est pas établi** : à quel commit le paquet initial a franchi 1 Mo, et ce qui le remplit (bibliothèques
  chargées d'emblée, routes ou composants importés directement au lieu d'être chargés à la demande, thème Material
  `azure-blue.css` dans `styles`, code de `mss-lib` tiré par l'application…). Aucun `## Lint log` archivé ne cite cet
  échec avant le 2026-12-19. L'enquête revient à `/develop`.

## Objectif

`npx nx build mss --configuration=production` repasse sous son budget sur `feature/nova-mss-weda-integration`.
Le remède s'attaque à ce qui fait grossir le paquet initial de l'application autonome. Le chiffre du budget ne bouge
que sur décision humaine, au vu d'une mesure.

## Règles

1. **Mesurer d'abord.** Avant toute modification, `/develop` mesure le paquet initial de `mss` sur la base, en
   production, et en tire la composition par fichier et par module d'origine. Il prend l'outil de son choix, par
   exemple le tableau `Initial chunk files` de la sortie du build, ou `--stats-json` puis un analyseur de bundle.
   Il consigne au `## Develop log` la taille totale, les dix plus gros contributeurs et, si possible, le commit où
   le seuil de 1 Mo a été franchi (`git bisect` ou mesures espacées). Le bisect est best-effort : un build trop long
   ou trop ancien pour aboutir se dit, il ne bloque pas.
2. **La cause et le remède sont à l'enquête.** Pistes à vérifier, sans ordre imposé : dépendance lourde importée
   dans le paquet initial alors qu'un seul écran s'en sert ; route ou composant importé directement au lieu d'un
   chargement différé (`loadComponent` / `loadChildren`, `@defer`) ; import d'un barrel (`index.ts`) qui tire toute
   une bibliothèque ; feuille de style globale ou thème complet ; budget irréaliste pour ce que l'application
   autonome doit charger au démarrage. Le `## Develop log` dit quelle piste a été retenue, chiffres à l'appui, et
   lesquelles ont été écartées.
3. **Le budget ne bouge pas par défaut.** Changer `maximumError` ou `maximumWarning` dans
   `front/apps/mss/project.json` n'est permis qu'avec deux conditions :
   - une justification mesurée : ce qui reste dans le paquet initial après les remèdes de la règle 2, et pourquoi
     cela doit être chargé au démarrage ;
   - une **décision humaine** écrite dans ce task file.

   Si `/develop` arrive à cette conclusion, il écrit `questions/task-555.md`. La question donne la mesure, le chiffre
   proposé et ce qui a déjà été retiré, puis il s'arrête (CLAUDE.md, règle 7). **Arbitrage humain requis** sur ce
   seul point. Un relèvement partiel n'est jamais pris d'office, même combiné à des remèdes.
4. **Aucun contournement** : ni `--skip`, ni configuration de production allégée, ni `budgets` retiré, ni cible `mss`
   sortie du `nx affected`. Le contrôle que la dérogation suspend doit redevenir effectif.
5. **Le comportement ne change pas.** Un chargement différé ne retire aucun écran ni aucun geste au médecin. Le
   premier affichage de la boîte reste celui d'aujourd'hui. Le socle `/e2e` sur la voie Angular le prouve (règle 1b
   côté frontend : pas de nouveau parcours, le socle sert de non-régression).
6. **Pas d'effet sur `weda2`.** Le build de `weda2` reste vert, et le widget MSS (`mss-lib`, détecté par la CI Azure)
   aussi. Un changement dans `mss-lib` qui sert l'application autonome ne doit pas alourdir `weda2`. La taille du
   paquet initial de `weda2` se mesure avant et après.
7. **Prévention (règle d'or 1).** Le défaut est passé parce que rien ne jouait `mss:build:production` avant que
   `/lint-angular` ne le fasse sur une base déjà en dépassement. `/develop` ajoute au moins une consigne dans
   `conventions/angular.md` : ce qui a fait grossir le paquet, et comment l'éviter (par exemple : pas d'import direct
   d'un écran secondaire dans les routes de démarrage). Il dit au `## Develop log` si une garde de plus est utile,
   comme un seuil d'avertissement relevé, sans l'ajouter sans décision humaine.

## Conflit possible avec les tasks Angular en vol

task-545, task-546, task-549 (`wip-*`) et task-552 (`done-*`, PR ouverte) partent de la même branche d'intégration
et touchent `libs/mss`. Le remède peut entrer en conflit avec elles sur deux points :

- **`front/apps/mss/project.json`**, si le budget change (règle 3, sur décision humaine seulement) ;
- **les imports et les routes** de `apps/mss` ou de `libs/mss` (`app.routes.ts`, barrels `index.ts`, composants
  importés par la mise en page ou par la boîte), si le remède passe un écran en chargement différé ou découpe un
  barrel. task-552 (sélecteur de boîte), task-549 (couleurs, `mss-layout`) et task-546 (liste au clavier) touchent ces
  zones.

`/develop` liste au `## Develop log` les fichiers qu'il change, croisés avec les branches de ces tasks
(`git diff --name-only origin/feature/nova-mss-weda-integration...origin/{branche}`). Les conflits éventuels se
règlent par la fusion habituelle (`git merge`, CLAUDE.md règle 4), du côté de la task mergée en second. Le remède doit
aussi tenir après ces merges : une task en vol qui ajouterait au paquet initial le ferait repasser au-dessus du budget.
`/develop` mesure donc aussi, à titre indicatif, le paquet initial sur la branche de chacune de ces tasks, et le
consigne au `## Develop log`.

## Definition of Done

- [ ] **Mesure avant** : taille du paquet initial de `mss` (production) sur `origin/feature/nova-mss-weda-integration`,
      avec les dix plus gros contributeurs, consignée au `## Develop log` avec la commande *(règle 1)*
- [ ] Cause identifiée au `## Develop log` : piste retenue chiffrée, pistes écartées et pourquoi ; commit de
      franchissement du seuil si trouvé *(règles 1, 2)*
- [ ] `npx nx build mss --configuration=production --output-style=static` passe sans erreur de budget sur la branche
      de la task, depuis `Client/Angular/front`. Sortie citée *(objectif)*
- [ ] **Mesure après** : taille du paquet initial de `mss` sur la branche, à côté de la mesure avant, au `## Develop log`
      et dans la description de la PR *(règle 1)*
- [ ] `front/apps/mss/project.json` : `budgets` inchangé, **ou** changé avec une décision humaine citée dans ce task
      file (`questions/task-555.md` résolu) et sa justification mesurée *(règle 3)*
- [ ] Aucun contournement : `git diff` sans `--skip`, sans configuration allégée, sans retrait de `budgets` ni
      exclusion de `mss` *(règle 4)*
- [ ] `npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3` vert, `mss`
      et `weda2` compris *(règles 4, 6)*
- [ ] Taille du paquet initial de `weda2` avant / après consignée, sans hausse *(règle 6)*
- [ ] `npm test` (suite de `Client/Angular/front`) verte *(règle 5)*
- [ ] Tests unitaires mis à jour pour tout composant ou route dont le chargement change (le composant reste chargé et
      rendu sur sa route) *(règle 5)*
- [ ] `/e2e` vert sur la voie Angular, socle compris. Aucun scénario ajouté : aucun parcours médecin ne change. Le socle
      couvre la non-régression du premier affichage et des écrans passés en chargement différé *(règle 5)*
- [ ] `/lint-angular` passe son étape build **sans dérogation** : le `## Lint log` ne cite plus l'échec de budget
- [ ] Consigne ajoutée (ou compteur incrémenté) dans `conventions/angular.md` *(règle 7)*
- [ ] Fichiers changés croisés avec les branches de task-545, task-546, task-549 et task-552 ; paquet initial mesuré
      sur chacune, consigné au `## Develop log` *(section « Conflit possible »)*
- [ ] Aucune donnée de santé dans le `## Develop log`, les sorties citées ni la PR (tailles, noms de fichiers et de
      modules seulement)

## Manual Test Plan

- Depuis `Client/Angular/front`, sur la branche de la task : `npm ci`, puis
  `npx nx build mss --configuration=production --output-style=static`. Le build passe, et le tableau
  `Initial chunk files` affiche un total sous 1 Mo, ou sous le budget fixé par décision humaine.
- Même commande sur `origin/feature/nova-mss-weda-integration` (copie jetable) : l'erreur
  « bundle initial exceeded maximum budget » apparaît, avec environ 2,36 Mo.
- `npx nx build weda2` : vert.
- Lancer l'application autonome (`npx nx serve mss`, environnement de dev habituel) et se connecter. La boîte s'affiche
  comme avant. Ouvrir chaque écran passé en chargement différé (liste dans le `## Develop log`) : il s'affiche sans
  erreur dans la console, et l'onglet Réseau montre son fichier chargé à la demande.
- Lancer weda2 avec le widget MSS : la messagerie s'ouvre comme avant.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de build de l'application autonome (taille du paquet JavaScript)
- **Vague Ségur** : hors Ségur — aucune exigence fonctionnelle
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — la connexion PSC / e-CPS n'est pas modifiée ; le socle `/e2e` vérifie
  qu'elle s'ouvre toujours
- **Habilitations** : non applicable — aucun contrôle d'accès ne change
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — aucun acte nouveau ni modifié ; les mesures de build ne portent aucune donnée
  de santé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — artefacts de build statiques, sans donnée de santé
- **AIPD / impact RGPD** : inchangé — aucun traitement de données personnelles nouveau

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration backend (règle 1b)** : aucun endpoint touché. Côté frontend, la non-régression passe par
  le socle `/e2e` de la voie Angular.
- **`/sonar`, `/lint-mobile`** : `api-mail` et `client-mobile` ne sont pas touchés, ces étapes sautent.
- **`/e2e`** : `client-angular` change, donc les deux voies jouent le socle (CLAUDE.md, « Périmètre par tâche »). Aucun
  scénario créé ni monté de version.
- **Fin de la dérogation** : après le merge, `/lint-angular` ne cite plus l'échec de budget. Les tasks encore en vol
  qui l'avaient cité se synchronisent avec la branche d'intégration à leur fusion habituelle. Si l'une d'elles refait
  dépasser le budget, c'est son propre défaut, et la dérogation du 2026-12-19 ne la couvre pas.

## Branches
- `client-angular` (pushed, TFS) : fix/hpf-task-555-budget-de-production-mss-autonome — depuis feature/nova-mss-weda-integration @a5445194

## Timings

*(généré par `tools/timing/report.sh --task task-555 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 00 s | 1 (3.5 s) | — | — | client-angular 1B/0T |
| /develop | ok | 8 min 40 s | 15 (10 min 50 s) | 8 (4 min 49 s) | — | client-angular 15B/8T |
| /review-code | ok | 2 min 29 s | — | — | — | — |
| /sonar | skipped | 0.1 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 5 min 02 s | 2 (8.6 s) | 1 (2 min 32 s) | — | 1 itération(s), client-angular 2B/1T |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 34 s | — | — | — | e2e ×2 (3 min 05 s) |
| /review | ok | 1 min 19 s | — | — | — | — |
| /tech-writer | skipped | 0.1 s | — | — | — | aucun EPIC lié |
| **Total cycle** | | **22 min 07 s** | **18 (11 min 02 s)** | **9 (7 min 22 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×7 (2 min 19 s)

## Develop log

### Mesure de production

Depuis `Client/Angular/front`, `npx nx build mss --configuration=production --output-style=static --stats-json`
sur la base `origin/feature/nova-mss-weda-integration` à a5445194. Échec reproduit sur 1 Mo.
Angular ne publie pas le JSON après cet échec. Un second tir identique a capturé en mémoire, par un
observateur Node temporaire, les métadonnées du bundler et les fichiers initiaux de `generateBudgetStats`
sans changer les résultats ni les seuils. Même erreur, même total.

| Application | Base | Après | Transfert estimé avant → après |
|---|---:|---:|---:|
| MSS autonome | 2 361 824 octets | 751 010 octets | 494,58 → 179,87 ko |
| weda2 | 2,51 Mo | 900 548 octets | 543,92 → 230,07 ko |

MSS avant, dix premiers fichiers émis en ko (les autres font moins de 13 ko) :
`main-QAIHOFQ2.js` 1 789,65, `chunk-DtrKIkpd.js` 175,61, `chunk-lrLXvoZ-.js` 92,19,
`styles-RWCCFRJ7.css` 92,14, `chunk-Cbe4A5D1.js` 45,06, `chunk-DcAYGer6.js` 40,99,
`chunk-4q9HZDU-.js` 26,55, `chunk-w-0iUTLy.js` 19,91, `chunk-DzANx3jY.js` 17,53,
`chunk-D4_q9CYM.js` 16,49.

Dix plus grosses sources initiales selon `inputs[].bytesInOutput`, en octets attribués par le bundler.
Les valeurs précèdent les optimisations finales, leur somme ne donne pas la taille livrée.

| Module | Fichier | Octets |
|---|---|---:|
| @angular/core | _debug_node-chunk.mjs | 138 330 |
| prosemirror-view | dist/index.js | 125 752 |
| @tiptap/core | dist/index.js | 124 769 |
| libs/mss | mss-contacts.component.ts | 109 452 |
| libs/mss | mail-compose.component.ts | 93 355 |
| libs/mss | mail-detail.component.ts | 87 782 |
| @angular/router | _router-chunk.mjs | 85 468 |
| apps/mss | styles.scss | 85 286 |
| prosemirror-model | dist/index.js | 57 203 |
| libs/mss | mss-settings.component.ts | 55 666 |

### Cause et correction

Les routes déclarent déjà `loadComponent`. Le point d’entrée statique `@weda/mss` importé pour les
routes, le jeton et l’intercepteur réexportait aussi les écrans par `features/index` et l’éditeur
par `ui/index`. Ces deux chemins ramenaient Tiptap et ProseMirror avant navigation. Retrait de ces
réexports sans consommateur hors bibliothèque (recherche par symbole et imports). Les composants
et leurs imports directs restent en place. Aucun changement de route, de garde, de style ni de
parcours. Le thème azure-blue ne pèse que 6 852 octets attribués, tout le CSS global 92,14 ko.
Différer la table des routes ou retirer le thème aurait laissé les imports statiques.

- Rouge sur la base dans `libs/mss/src/index.spec.ts` : les deux indicateurs de chargement étaient
  vrais avant navigation. Vert après correction, chargement des deux vrais modules puis titre rendu
  via RouterTestingHarness sur `/signatures`. Les fichiers différés comprennent désormais messagerie
  (600,28 ko), contacts (92,59 ko), réglages (48,56 ko), signatures (14,56 ko).
- Le contrôle du paquet autonome en Chromium sur `/psc-required` a révélé NG0201 dans le layout.
  Rouge reproduit par `apps/mss/src/app/app.routes.spec.ts` avec la vraie configuration :
  SvgIconRegistryService absent. Le fournisseur de weda2 et les SVG statiques demandés par les
  icônes sont raccordés dans MSS. Test vert et contrôle Playwright local sur le paquet de production
  avec réseau externe bloqué : action visible, 11 SVG, aucune erreur console ni ressource manquante.
- `npx nx build mss --configuration=production --output-style=static` vert : « Initial total | 751.01 kB ».
  Seuils inchangés (500 ko reste un avertissement, 1 Mo une erreur). `npx nx build weda2` et
  `npm run build` verts. La consigne budget-initial-mss de `conventions/angular.md` et les deux
  tests préviennent la récidive. Un contrôle systématique de ce build en CI serait utile même si
  Nx ne détecte pas de changement MSS. Aucun changement de CI ni de seuil.
- Serena : indisponible (MCP absent), repli git grep.
- frontend-design : sans objet (aucun gabarit, style ni libellé modifié).
- Aucun contrat, DTO, endpoint ou paquet NuGet modifié. Pas de nouveau parcours médecin.

### Concurrence et historique

Mesures indicatives par la même commande de production dans des extractions `git archive` séparées,
mêmes dépendances. Comparaison par `git diff --name-only origin/feature/nova-mss-weda-integration...origin/{branche}`
avec les six fichiers sous `front/` : `apps/mss/project.json`, `apps/mss/src/app/{app.config.ts,app.routes.spec.ts}`,
`libs/mss/src/{index.ts,index.spec.ts,ui/index.ts}`.

| Task | Tête mesurée | Initial MSS | Fichiers communs |
|---|---|---:|---|
| 545 | e126b500 | 2,36 Mo | aucun |
| 546 | bb038fb2 | 2,37 Mo | aucun |
| 549 | 1a0c418a | 2,37 Mo | aucun |
| 552 | f1f2aeb8 (référence locale de la branche distante déjà supprimée, intégrée à a5445194) | 2,36 Mo | aucun |

Le parent c49efacd passe à 333,10 ko. Son successeur 20363c73 (intégration de la messagerie)
échoue à 2,26 Mo : import statique de la bibliothèque, y compris les écrans. Ce franchissement
est reproduit avec le même node_modules du couloir, pas avec l’ancien verrou de c49efacd.

### Validation locale

- client-angular 0820b34b — fix(mss): différer les écrans et l’éditeur au chargement des routes — task-555.
- `npm test` : 12/12 cibles, 10 en cache Nx, 0 échec. Contrôle du push et marqueur vert de /develop.
- Passe qualité §Q sur les six fichiers (relecture locale, outil natif /simplify absent) :
  réemploi des routes, du fournisseur et des SVG, aucun nettoyage supplémentaire. Contrôles TS
  et fins de ligne verts. ESLint ciblé sans erreur, les deux specs ignorées par la configuration.
- DoD : 12/15 points vérifiés. Restent build affected et lint sans dérogation puis socles e2e.
  Mesures à copier dans la PR. Recette réelle réservée au HAG.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `0820b34b5d16b2485ff16900188edb7f92d0249e`.
- Relecteur indépendant `reviewer` (Claude Code, Opus 5.5), 6 fichiers, aucun bloquant.
  Les exports retirés n’ont pas de consommateurs par le point d’entrée. Seuils et routes conservés.
- Règle 1b : aucun endpoint. Les deux tests de navigation vus rouges puis verts couvrent le
  chargement différé et le rendu autonome. Aucun nouveau parcours ni changement de catalogue.
- Suggestions : consigner la source des SVG de weda2 (fait), éviter de réintroduire le réexport
  de features/index désormais sans appelant (test et consigne, suppression hors diff), préciser
  en PR que le socle Angular couvre weda2 et que le contrôle autonome est distinct.
- Serena : indisponible (permission MCP du relecteur), repli git grep.
- Contrats, code 0, avertissements préexistants de lecture tolérante (14 mobile, 13 Angular) :

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant reviewer, Opus 5.5. Diff vide depuis 0820b34b. Build et suite
  de /develop réutilisés par marqueur vert. Branche à jour avec la cible. DoD 15/15,
  recette humaine à faire. Aucune reprise. Aucune synchronisation conflictuelle.
- Serena : indisponible (permission MCP du relecteur), repli git grep. Vérification
  complémentaire par analyse TypeScript des imports, y compris multilignes, dans les
  20 fichiers consommateurs. Aucun import des symboles retirés.
- Règle 1b : preuves du passage 1, socle et parité au vert. Aucun endpoint touché.
  Contrats revérifiés, code 0, mêmes avertissements de lecture tolérante.

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss`,
  build et tests sans filtre de projet. Aucun changement après correction automatique.
- Repli task-367 : `nx affected -t lint` a joué 4 cibles et préfixé le chemin du JSON partagé.
  `nx run-many -t lint --projects=mss,mss-lib` a isolé les deux projets. Les 15 avertissements
  potentiellement corrigeables sont hors diff. Pour protéger `src/core/` et le périmètre,
  `eslint --fix` limité aux TS de la tâche (0 erreur, 0 avertissement de règle, 2 specs ignorées).
- `npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3`
  vert. Cache Nx vérifié par sortie statique : mss 751,01 ko et weda2 900,55 ko.
- Tests affected avec couverture sans cache : 3/3 cibles, rapports JUnit mss-lib 2 777,
  weda2 2 686, mss 1, zéro échec. Aucun correctif manuel. Re-lint à code identique en cache.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 0 → 0 | 57 → 57 | vert | verts |

## Lint mobile log
- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat sur montage commun | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | jouée, verte | 1/1 | 183,76 s |
| angular | client-angular | jouée, verte | 2/2 | 181,31 s |

- Mobile : montage 121,25 s, suite 43,73 s, parité 0,73 s, attente Angular 15,70 s, démontage 1,91 s.
- Angular : backend partagé 122,16 s, suite 58,29 s, parité 0,72 s, démontage commun.
- Catalogue `Api/Mail/e2e/scenarios.yml` à e5dba884. Aucun flaky, aucune quarantaine
  ni divergence sur le périmètre, aucun parcours changé sans scénario. Démontage complet,
  six ports libres et aucun conteneur de test résiduel.
- La voie Angular joue weda2. Le rendu du paquet autonome est vérifié séparément en Chromium.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12695 — `awaiting-human-merge`

## Amélioration continue

- Consigne budget-initial-mss dans `conventions/angular.md`. Tests de chargement différé et du
  rendu autonome. Aucun EPIC associé, pas de documentation d’EPIC à régénérer.

## Merged

- 2026-12-19T21:35Z — `/merge task-555 --i-tested` (humain).
- `client-angular` : PR 12695 complétée (squash) dans `feature/nova-mss-weda-integration`, commit `9adbb0a0`. Branche
  source supprimée sur TFS. Aucune CI GitHub concernée (dépôt Azure DevOps).
- Nuit e2e du 2026-12-19 verte.
