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
