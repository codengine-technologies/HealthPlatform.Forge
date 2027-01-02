# conventions/e2e.md — Ce que la forge a appris sur ses tests de parcours

> **Portée** : les suites e2e headless, `Client/Mobile/e2e/specs/` (task-345) et
> `Client/Angular/front/e2e/mss-e2e/specs/` (task-346), et leur catalogue
> `Api/Mail/e2e/scenarios.yml`.
> **Lu par** : `/develop` avant d'écrire ou de modifier un test e2e (Step 6b), et par la revue de
> code de `/review`.
> **Alimenté par** : `/review`, qui ajoute une convention à chaque « vert qui ment » trouvé en revue ;
> `/e2e`, qui tient le registre des flaky et des quarantaines ; et toute task qui corrige un bug
> passé au travers du filet, qui ouvre une entrée « trou du filet ».
> **Règle d'or de la forge** (CLAUDE.md) : chaque défaut trouvé laisse une prévention. Ce fichier est
> l'endroit où les défauts des tests de parcours deviennent des consignes.

## Protocole d'alimentation

1. **Un « vert qui ment » trouvé en revue** : un test qui reste vert quand la fonctionnalité est
   cassée.
   - Au premier cas, créer l'entrée dans « Conventions actives », avec la mutation qui l'a prouvé.
   - En cas de récidive, incrémenter **Occurrences**.
   - Une récidive sur un test **frais** signale que ce fichier n'a pas été lu.
2. **Un test flaky relevé par `/e2e`** : ligne dans le « Registre des flaky ».
   - Troisième occurrence du même test : `/e2e` le signale dans son log, et `/review` le remonte au
     rapport de fin de cycle comme **task de stabilisation à ouvrir**.
3. **Une quarantaine** : posée par l'humain seul. `/e2e` la liste à chaque run, avec son âge.
   - Au-delà de **14 jours**, elle est signalée en tête du `## E2E log` et du rapport de fin de cycle.
4. **Un trou du filet** : un bug visible du médecin, trouvé par un humain, en recette ou en
   production, que `/e2e` n'a pas attrapé.
   - La task de correction ouvre une entrée dans « Trous du filet ».
   - Elle ajoute ou durcit le scénario qui l'aurait attrapé, et **le prouve rouge d'abord** sur le
     bug non corrigé.

## Format d'entrée

```markdown
### {slug} — {titre court}
- **Piège** : {ce qui laissait le test vert à tort}
- **Consigne** : {ce que /develop fait d'emblée}
- **Preuve** : {la mutation qui a fait tomber le test une fois la consigne appliquée}
- **Origine** : task-NNN
- **Occurrences** : {n}
```

---

## Conventions actives

### sortie-menu-deporte — Vérifier les deux sorties du menu au clavier
- **Piège** — Un menu CDK peut laisser ses boutons en fin de document après le passage au contrôle suivant. Tester seulement l’ouverture, le premier Tab et Échap laisse passer ce défaut.
- **Consigne** — Vérifier au navigateur les deux sens avec de vraies frappes. Au premier bouton, Maj+Tab revient au déclencheur. À la sortie du couple déclencheur et panneau, vérifier le focus sur le voisin et la fermeture du menu.
- **Preuve** — Sur le premier commit de task-570, E2E-DETAIL-002 renforcé trouve le panneau encore visible après Maj+Tab. Le test passe quand le panneau se ferme au départ du focus.
- **Origine** — task-570
- **Occurrences** — 1

### libelle-projete — Vérifier le texte dans le bouton Weda rendu
- **Piège** — Le texte projeté est imbriqué dans le bouton intérieur. Le sélecteur enfant direct de l’hôte ne l’atteint pas. Le clic fonctionne même si deux longs libellés se chevauchent.
- **Consigne** — Cibler le texte projeté par sa propre classe. Dans le navigateur, contrôler ses limites par rapport au bouton et son nom accessible complet sur plusieurs actions contiguës.
- **Preuve** — Sur le premier commit de task-570, E2E-PATIENT-005 renforcé lit `clip` au lieu de `ellipsis`. Il passe après ciblage du libellé et calcul de la largeur disponible.
- **Origine** — task-570
- **Occurrences** — 1

### doublon-dans-une-barre — Vérifier tout le texte de la barre quand un compteur disparaît
- **Piège** — Compter les éléments qui portent l'ancienne classe CSS laisse passer le même compteur
  rendu par un autre élément.
- **Consigne** — Vérifier le texte complet du conteneur visible qui garde la commande, en plus du
  texte du bouton et de l'effet du clic.
- **Preuve** — E2E-BIO-011 mobile échoue si le total des analyses est réintroduit dans un span sans
  classe à côté du filtre. La barre affiche alors deux nombres. Le test repasse sans ce total.
- **Origine** — task-544
- **Occurrences** — 1

### couleur-de-charte — Une couleur Weda se compare au jeton résolu dans le navigateur
- **Piège** : le compteur en retard avait changé de couleur avec la charte. Son scénario hors socle
  exigeait toujours l’ancienne valeur RGB. Le socle seul ne pouvait pas le signaler.
- **Consigne** : avant de modifier des couleurs, chercher aussi les comparaisons de styles calculés
  dans les specs hors socle. Comparer à un jeton résolu indépendamment dans la page et vérifier
  l’effet attendu (ici, fond opaque distinct du compteur ordinaire). Un jeton manquant qui donne
  deux fonds transparents ne doit jamais suffire.
- **Preuve** : E2E-RING-004 v1 sur weda2. Avec le fond ordinaire réinjecté au dernier seuil,
  l’assertion du fond plein échoue sur le blanc reçu à la place du fond inverse Weda.
- **Origine** : task-549 (revue anticipée B1)
- **Occurrences** : 1

### fil-depose-a-la-seconde — Un fil déposé hors de l'application dépend de dates à la seconde
- **Piège** : l'en-tête `Date` d'un message est à la seconde, et le dernier message d'un fil se lit en
  base sur cette date. Une réponse déposée par l'outil e2e dans la même seconde que l'original lui est
  **égale** : le fil peut prendre l'original pour son dernier message, et la vue Conversation masque la
  réponse. Le test échouait environ une fois sur quatre, sans rien dire du code testé. Deuxième piège
  du même parcours : basculer la vue (Liste / Conversation) puis recharger aussitôt. Le réglage est
  enregistré après coup, et la page suivante, ou le parcours suivant, part de l'ancienne vue.
- **Consigne** : `message --create … --in-reply-to` date la réponse au moins une seconde après
  l'original (l'outil le fait depuis task-375). Un parcours qui forme un fil fait lire **chacun** de ses
  messages par l'application (ouvrir son dossier en vue liste) avant la vue Conversation. Basculer la
  vue attend la réponse `POST /api/v1/Settings`, à l'aller **et** au retour, jamais un délai fixe.
- **Preuve** : 9 passages verts d'affilée après le correctif, contre environ 1 rouge sur 4 avant ;
  l'API relue sur un passage rouge rendait les deux messages à la même seconde, avec
  `isThreadRoot: false` pour la réponse.
- **Origine** : task-375
- **Occurrences** : 4 (task-493, voie mobile du 2026-11-25 — rouge aux **deux** essais, et **cause établie** : à l'échec, la
  ligne du fil portait bien le chip « 2 messages » (`mail-thread-{uid}`). Le fil était formé ; c'est l'interrogation du test qui
  lisait l'écran par `isVisible()` juste après la bascule en vue Conversation, avant le rendu de la liste regroupée
  (`isvisible-sans-attente`). Corrigé côté mobile par `isShown(…, 10_000)`. Le parcours weda2 a la même forme (`isVisible()` dans la poll), vert ce jour : à corriger de même au prochain passage ; task-489, voie mobile du 2026-11-19 — rouge au 1er essai, vert au retry : « les deux messages forment un fil » non vu en 90 s, **sur le test de `develop` qui porte déjà le correctif de task-487**. La lecture de chaque message ne suffit donc pas toujours. Cause non établie, à instrumenter si une 4ᵉ occurrence tombe (relire `isThreadRoot` et les dates des deux messages sur le passage rouge) ; task-487, recette du 2026-11-18 — **récidive sur du code frais** : le test mobile E2E-CONV-003
  n'ouvrait que la réponse en vue Liste, pas le message d'origine ; le fil ne s'est jamais formé en 90 s au premier
  essai, vert au second. Un parcours qui forme un fil fait lire **tous** ses messages, chacun par son uid.)

### catalogue-edite-sans-son-test — Une entrée insérée au milieu d'une autre casse le catalogue
- **Piège** : une entrée de `Api/Mail/e2e/scenarios.yml` se termine par `mode:` et `origine:`, **après** `clients:`.
  Insérer la nouvelle entrée juste après `clients:` de la précédente lui vole ces deux champs : l'entrée précédente
  n'a plus de `mode`, et le catalogue devient invalide. Rien ne le dit avant la fin d'une voie e2e, une demi-heure
  plus tard (« catalogue invalide : … mode «  » inconnu »).
- **Consigne** : insérer une entrée **après la ligne vide** qui suit `origine:` de la précédente. Toute modification
  du catalogue joue `dotnet test tests/mss.mail.api.tests --filter "FullyQualifiedName~ScenarioCatalogTests"` avant
  le push : `RealCatalog_Loads` charge le vrai catalogue en 0,3 s.
- **Preuve** : `RealCatalog_Loads` et `RealCatalog_DeclaresExactlyTheDataTheSeedProduces` rouges sur le catalogue
  cassé (`3d924a0e`), verts sur la réparation.
- **Origine** : task-487 (recette du 2026-11-18)
- **Occurrences** : 1

### identifiant-de-scenario-entre-couloirs — Deux couloirs peuvent prendre le même identifiant de scénario
- **Piège** : le prochain identifiant libre (`E2E-ATTACH-002`) se lit sur `origin/develop`. Deux tasks en cours dans
  deux couloirs, parties du même `develop`, le prennent toutes deux pour deux scénarios différents. Chaque branche
  est verte, chaque porte aussi : la collision n'apparaît qu'au merge de la seconde PR (conflit du catalogue, deux
  tests du même tag dans chaque client).
- **Consigne** : avant d'ajouter un scénario, chercher l'identifiant visé sur les branches ouvertes d'api-mail, en
  plus d'`origin/develop`. Tout identifiant pris par une branche distante est occupé :
  `git -C Api/Mail fetch -q origin && git -C Api/Mail grep -l "id: E2E-ATTACH-002" $(git -C Api/Mail branch -r --format='%(refname:short)' | grep -E '(feat|fix|chore)/') -- e2e/scenarios.yml`.
  Si l'identifiant est déjà pris, prendre le suivant.
- **Preuve** : la collision a été constatée à la validation finale de task-470. `E2E-ATTACH-002` v1 était pris le
  2026-12-15 (task-470, forge-3), puis repris le 2026-12-16 par task-535 (forge-2, PR #410). La commande ci-dessus
  liste les deux branches.
- **Résolution** : décision humaine du 2026-12-16. task-535 garde `E2E-ATTACH-002`, dont la PR était ouverte la
  première. Le scénario de task-470 devient `E2E-ATTACH-003`.
- **Origine** : task-470 (validation finale, 2026-12-16)
- **Occurrences** : 1

### controle-sous-la-csp-de-l-application — Un contrôle exécuté dans la page passe sous la CSP de l'application
- **Piège** : un test qui vérifie une ressource en la relisant **dans la page**, par
  `page.evaluate(() => fetch(url))` sur une URL `blob:` ou externe. La page applique la Content-Security-Policy de
  l'application : sans `blob:` dans `connect-src`, le `fetch` échoue (`TypeError: Failed to fetch`). L'écran est
  pourtant correct. Le test, vert tant que la CSP n'existait pas, rougit le jour où une autre task la pose ou la
  durcit.
- **Consigne** : contrôler une ressource **hors de la page**, depuis le contexte Playwright. Utiliser la réponse
  réseau (`page.waitForResponse`), `request.get` avec les en-têtes de l'identité, ou le contenu du cadre (`frame`).
  Ne jamais assouplir la CSP pour un test. Avant d'écrire un `page.evaluate` qui fait un `fetch`, lire la CSP des
  `src/index*.html` du client.
- **Preuve** : E2E-ATTACH-003 (mobile, task-470). Le test était vert avant la synchronisation. Il est rouge aux deux
  essais dès la fusion de la CSP de task-469 (`connect-src` sans `blob:`). Le client Angular, sans CSP, reste vert.
- **Résolution** : décision humaine du 2026-12-16. Le test lit le blob par un script d'amorce Playwright
  (`page.addInitScript` enveloppant `URL.createObjectURL`), sans `fetch`. La CSP reste inchangée (client-mobile `30d4951`).
- **Origine** : task-470 (`/e2e` après la reprise 7, 2026-12-16)
- **Occurrences** : 1

### attendre-le-rendu-apres-la-reponse — Une réponse reçue n'est pas une liste affichée
- **Piège** : un `expect.poll` qui relance une recherche puis lit aussitôt `isVisible()` sur la ligne attendue. La
  réponse est arrivée, mais la liste ne l'a pas encore rendue : `false` à chaque tour, et le tour suivant relance la
  recherche, qui vide la liste. Le parcours échoue sur « la recherche trouve le message » alors que la capture montre
  le message en tête des résultats. Le rouge ne dit rien du code testé.
- **Consigne** : après une requête qui recharge une liste, attendre l'élément (`waitFor({ state: 'visible',
  timeout })`, ou un `expect(...).toBeVisible()`), jamais un `isVisible()` immédiat. Un rouge doit tomber sur
  l'assertion qui porte le comportement : on lit la capture avant de croire un rouge de prémisse.
- **Preuve** : E2E-SEARCH-015, rouge trois fois sur « la recherche trouve le message » avec le message à l'écran ;
  vert sur la prémisse dès l'attente du rendu, puis rouge sur l'assertion du surlignage (code d'avant).
  task-462 : E2E-CONV-003 (mobile), même forme. Le poll recharge la page, passe en vue Conversation, puis lit aussitôt
  `isVisible()` sur la puce du fil. Il ne passait que si la liste arrivait avant la lecture : vert sur `develop`, rouge
  4 fois sur 4 dès que task-462 a déplacé ce minutage, et vert 3 fois sur 3 avec `waitFor`.
- **Contrôle mécanique** (depuis task-462) : `grep -nE "return .*\.isVisible\(\)" e2e/specs/*.ts` et
  `grep -nE "return .*\.isVisible\(\)" e2e/mss-e2e/specs/*.ts` ne doivent rien rendre dans un `expect.poll`.
  Dette relevée le 2026-11-21 : 1 occurrence(s) côté mobile et 13 côté Angular. Toutes ne suivent pas un
  rechargement : chacune se lit avant de corriger. Une task de résorption est à ouvrir par l'humain.
  Le contrôle ne voit pas un `isVisible()` écrit sur la ligne suivant le `return` (Prettier coupe la chaîne) :
  c'était la forme d'`openForMeUntilRow`. Le relire aussi : `grep -nE -A3 "return page$" e2e/mss-e2e/specs/*.ts`.
  Dette relue le 2026-12-11 : 1 côté mobile, 11 côté Angular.
- **Récidive (task-519, VM forge-1)** : `openForMeUntilRow` (weda2, task-457) recliquait la puce « Pour moi » à chaque
  tour puis lisait la ligne par `isVisible()`. Le clic relance la requête et vide la liste (`setFilter` n'est pas une
  bascule). Vert sur le poste, mais E2E-ASSIGN-002 était rouge 4 fois sur 4 sur la VM Linux, plus lente, avec le
  message affiché sous « Pour moi » sur la capture. La trace montre 20 lectures `false`, chacune juste après un clic.
  Corrigé : clic seulement si la puce n'est pas active, puis `waitFor` borné. Un correctif de minutage se juge aussi
  sur une VM de couloir : le poste rapide masque la course.
- **Origine** : task-485, task-462
- **Occurrences** : 3

### relais-non-demarre-build-concurrent — Un envoi « jamais reçu » peut être un relais qui n'a pas démarré
- **Piège** : l'AppHost e2e lance trois ressources depuis le même projet d'outillage (`e2e-relay`, `e2e-fake-ai`,
  `e2e-fake-annuaire`, toutes `AddProject(…mss.mail.e2e.csproj)`), chacune par `dotnet run --project` **sans
  `--no-build`**, en parallèle. Quand MSBuild réécrit un fichier partagé
  (`obj/Debug/net10.0/mss.mail.testing.shared.sourcelink.json`), deux builds se disputent le fichier et échouent
  (« The build failed ») :
  le relais ou le faux annuaire ne démarre pas, sans que la voie le dise. Symptôme : 12 rouges sur la voie mobile
  (task-485, 2026-11-19), tous des parcours qui attendent un message envoyé (« un nouvel email arrive », « le transfert
  arrive ») ou l'annuaire (E2E-MAILBOX-003/004/006) ; `sendmail` répond 200, `GET folders/INBOX` garde le même
  `uidNext`, et l'écran finit blanc après les rechargements.
- **Consigne** : devant des rouges groupés sur l'arrivée d'un envoi ou l'annuaire, **vérifier les ressources de
  l'outillage avant de soupçonner le code** : `mss.mail.e2e.exe` doit tourner trois fois (`relay`, `fake-ai`,
  `fake-annuaire`) ; sinon lire les `*_err` du dossier `%TEMP%/aspire-dcp*` (« The build failed »). C'est une **panne d'outillage**,
  pas une régression : la voie se rejoue.
- **Correctif livré (task-489)** : les trois ressources lancent l'outillage **déjà construit**
  (`AddExecutable("dotnet", …, "tests/mss.mail.e2e/bin/Debug/net10.0/mss.mail.e2e.dll", "<sous-commande>", …)`),
  déclarées par `E2eProfile.Tools` et `E2eProfile.ResolveTooling`. Plus aucun build au démarrage de l'AppHost
  e2e. DLL absente → le profil refuse de démarrer et dit quoi construire (`dotnet build tests/mss.mail.e2e`,
  ce que fait le script `e2e:headless`). **Consigne pour toute nouvelle ressource d'outillage** de l'AppHost :
  l'ajouter à `E2eProfile.Tools`, jamais par `AddProject` sur un projet que d'autres ressources lancent aussi.
- **Preuve** : sur le banc `--serve-only`, seul `fake-ai` tournait ; `relay` lancé à la main relaie aussitôt le message
  bloqué (« 1 message(s) relayé(s) ») ; deux `_err` DCP portent « The build failed ».
- **Origine** : task-485 ; correctif de fond task-489
- **Occurrences** : 1

### garde-de-port-ipv4-seul — Un port « libre » en IPv4 peut être tenu en IPv6
- **Piège** : l'orchestrateur Angular (`run.mjs`, `portBusy`) ne sonde que `127.0.0.1:4200`.
  Or `nx serve` en dev écoute sur `[::1]:4200`, et `https://localhost:4200` (`BASE_URL`,
  `APP_URL`) résout **d'abord** `::1`. Avec le serveur de dev de l'humain debout, le garde répond
  « libre ». Deux issues sont alors possibles : un `EADDRINUSE` confus, ou une suite qui joue contre
  le serveur de dev (sans proxy e2e) au lieu du sien.
- **Consigne** : un garde de port sonde **les deux** familles (`127.0.0.1` et `::1`). Avant de
  lancer une voie, `/e2e` contrôle les ports par `netstat` (toutes adresses), pas par l'outil
  lui-même.
- **Preuve** : constaté sur task-325. `netstat` montrait `[::1]:4200 LISTENING` (le `nx serve`
  de l'humain) pendant que le garde IPv4 n'aurait rien vu. Le correctif de `portBusy` reste à
  faire sur `client-angular` (code-only, par une task) ; la preuve attendue est un garde rouge
  avec un serveur écoutant sur `::1` seul.
- **Origine** : task-325
- **Occurrences** : 1

### etat-optimiste — Juger ce que le serveur a enregistré, pas ce que l'écran affiche
- **Piège** : lu, signalé, acquittement, suppression… Les deux clients mettent l'écran à jour
  **avant** l'appel serveur, et ne reviennent en arrière que sur erreur. Un appel jamais émis passe
  donc vert.
- **Consigne** : armer l'attente de la réponse **avant** le clic (`waitForResponse`), exiger
  `ok()`, puis **recharger** et relire l'état.
- **Preuve** : no-op sur `updateReadStatus`, `updateFlagStatus`, `recordBiologyAck`,
  `delete*` → exactement les parcours visés rouges.
- **Origine** : task-345, task-346
- **Occurrences** : 3

### absence-pendant-chargement — Une absence ne se lit qu'une fois la liste chargée
- **Piège** : `toBeHidden()` ou `toHaveCount(0)` passent pendant le spinner. Une suppression sans
  effet serveur restait verte, notamment dans un dossier vide comme Brouillons.
- **Consigne** : attendre la fin du chargement, ou une ancre qui n'existe qu'une fois la liste
  chargée (`.sig-empty`, `.mail-list-empty`), avant d'asserter une absence.
- **Preuve** : no-op `deleteDraft`, `deleteSignature` → DRAFT-001 et SIGNATURE-001 rouges.
- **Origine** : task-346
- **Occurrences** : 3 (task-494, /develop, weda2 — E2E-MAIL-006 v2 lisait « aucune ligne ne porte l'indicateur de
  fil » dès la ligne visible. Or la ligne s'affiche d'abord **sans** les données du fil : l'indicateur n'arrive qu'à la
  relecture qui suit l'enrichissement. La mutation qui demandait les fils en mode Liste restait verte. **Une liste
  « chargée » n'est pas une liste « stabilisée »** : quand la donnée dont on lit l'absence arrive par une seconde
  réponse, le test attend cette seconde réponse (ici deux réponses terminées de la page d'Envoyés, puis deux images)
  avant de lire l'absence. Preuve : mutation Ed, rouge « attendu 0, reçu 1 » une fois le test ancré.)

### isvisible-sans-attente — `isVisible({ timeout })` n'attend pas
- **Piège** : `isVisible()` rend l'état **instantané** et ignore son `timeout`. Un élément encore en
  chargement est lu « absent », et le test saute ou passe.
- **Consigne** : utiliser `locator.waitFor({ state })` ou un helper `isShown(locator, ms)`, jamais
  `isVisible({ timeout })`.
- **Preuve** : 29 occurrences corrigées ; les parcours concernés sont devenus déterministes.
- **Récidive (task-493)** : `isVisible()` sans attente dans un `expect.poll` qui recharge la page à chaque passage :
  chaque lecture tombe juste après le rechargement, avant le rendu, et la poll échoue même quand l'état attendu est atteint
  (E2E-CONV-003 mobile ; même forme dans le parcours weda2). Dans une poll, lire par une attente bornée (`isShown`, `waitFor`), jamais par `isVisible()`.
- **Origine** : task-345, task-493
- **Occurrences** : 2

### headless-jamais-skip — En headless, une donnée seedée absente est une régression
- **Piège** : `if (!visible) return;`, `expect.soft` puis `return`, `test.skip`. Hérités du mode
  humain, ces gardes rendaient vert un parcours qui ne s'était pas joué.
- **Consigne** : en headless, `requireData` et `softSkip` **échouent** ; `check` y est l'assertion
  bloquante. Aucun `return` silencieux.
- **Preuve** : revues de task-345 (deux passages) : 15 parcours durcis.
- **Origine** : task-345
- **Occurrences** : 2

### fenetre-annulation — Une suppression est différée : laisser la fenêtre expirer dans l'app
- **Piège** : sur les deux clients, la suppression n'est envoyée qu'au bout de 6 s (fenêtre
  d'annulation). Recharger avant ce délai l'annule, et le mail « revient ».
- **Consigne** : attendre la fenêtre (`UNDO_WINDOW_ELAPSED_MS`, 7 s) **dans l'app**, puis
  recharger et vérifier.
- **Preuve** : COMPOSE-001 rouge sous no-op `deleteEmail`, vert une fois la fenêtre respectée.
- **Origine** : task-345, task-346
- **Occurrences** : 2

### geste-differe — Seul le geste différé prouve une course avec la fenêtre d'annulation
- **Piège** : E2E-MAILBOX-001 supprimait d'abord depuis le détail (« Plus d'actions » → Supprimer).
  Or ce chemin appelle `deleteEmail` **aussitôt** : seul le glisser vers la Corbeille (weda2) ou le
  balayage « Supprimer » de la liste (mobile) passe par la suppression différée. Le parcours restait
  vert sous la mutation qu'il devait attraper (épinglage et solde retirés) : il ne jouait pas la
  course qu'il prétendait prouver.
- **Consigne** : un parcours qui dépend de la fenêtre d'annulation emprunte le geste qui l'ouvre
  (vérifier dans le code que le geste aboutit à `MailPendingDeleteService.enqueue`), et pose sa
  **précondition** : l'évènement concurrent survient avant la fin de la fenêtre (mesure de durée
  bornée à 6 s dans le test).
- **Preuve** : MA2 (épinglage + solde retirés) vert avec la suppression depuis le détail ; rouge avec
  le glisser vers la Corbeille, sur « le message supprimé a quitté l'INBOX de la boîte praticien ».
  Même chose sur le mobile (MM2) avec `swipe-delete`.
- **Origine** : task-374
- **Occurrences** : 1

### selecteur-ambigu — Scoper un sélecteur à l'écran voulu
- **Piège** : un sélecteur de classe (`ion-title.inbox-title`) résout aussi le menu latéral : le
  mode strict échoue, ou un faux titre est lu.
- **Consigne** : scoper à la page (`#inbox-main …`, `.mail-detail-toolbar …`) ou filtrer par texte.
  Dans weda2, qui a peu de `data-testid`, s'appuyer sur un `id`, un `title` ou le nom d'une icône
  (`ds-icon[name=…]`), jamais sur la position.
- **Preuve** : FOLDER-001 (mobile) en strict mode ; les boutons de la barre du détail weda2 sans
  libellé.
- **Origine** : task-345, task-346
- **Occurrences** : 2

### geste-cache — Une action révélée par un geste doit être révélée par ce geste
- **Piège** : les options de swipe (brouillon, groupe) et les actions de ligne visibles au
  survol n'existent pas pour Playwright tant que le geste n'est pas joué.
- **Consigne** : helper `swipeRowOpen` (mobile) ou `hover()` (weda2) avant le clic, jamais un `force`.
- **Preuve** : DRAFT-001 (mobile) et MAIL-001/003 (weda2) rouges tant que le geste manquait.
- **Origine** : task-345, task-346
- **Occurrences** : 2

### session-non-persistee — weda2 rejoue le login à chaque chargement
- **Piège** : weda2 ne garde pas ses jetons. Un `page.goto` direct part au login : il se trompe de
  page ou rend blanc.
- **Consigne** : entrer une fois par `openMss` / `openInbox`, puis naviguer **dans l'app**
  (`pushState` + `popstate`). « Relu après rechargement » signifie un rechargement complet.
- **Origine** : task-346
- **Occurrences** : 1

### porte-valide-ses-entrees — Une porte bloquante refuse les entrées qui la rendraient verte à tort
- **Piège** : la porte `gate` rendait **vert** sur des entrées vides ou fausses. Sans aucun
  `--report`, tout était « non contrôlé » ou « listé ». Un vrai rapport passé en `--listed` voyait
  ses rouges ignorés.
- **Consigne** : un outil qui rend un verdict **bloquant** valide ses entrées avant de conclure. Un
  verdict ne tombe jamais par défaut sur « vert ». Il faut au moins un rapport exécuté, un listing
  ne doit contenir aucun test joué, et toute entrée incohérente est une panne d'outillage (code 2).
  Chaque branche de tolérance (divergence, quarantaine) a son test positif **et** son test négatif.
- **Preuve** : `Evaluate_ListingWithAPlayedTest_IsRefused`,
  `Evaluate_WithoutAnyExecutedReport_IsRefused` ; branche « test absent sous divergence » rouge
  sous mutation.
- **Origine** : task-347 (revue)
- **Occurrences** : 1

### temps-reel-deja-charge — Une donnée déjà présente au chargement ne prouve pas le temps réel
- **Piège** : le signalement d'urgence d'un message arrivé « en direct » était déjà posé quand l'app
  chargeait la ligne. Le bandeau s'affichait donc sans que le flux `TagsUpdated` n'y soit pour
  rien, et le parcours restait vert avec un écouteur SSE neutralisé.
- **Consigne** : un parcours temps réel prouve d'abord **l'absence** de l'effet au moment où
  l'écran l'aurait lu autrement, puis son **arrivée**. Pour les résultats d'analyse, le faux
  fournisseur IA retarde ses réponses de classification (`--tagging-delay-ms`, 5 s dans le profil
  e2e). La preuve s'appuie sur ce que seul le flux apporte : une notification, pas une ligne que le
  rafraîchissement périodique de weda2 (30 s) ramènerait aussi.
- **Preuve** : `TagsUpdated` ignoré dans l'app → E2E-LIVE-001 rouge sur « le signalement d'urgence
  arrive en temps réel », sur les deux clients.
- **Origine** : task-343
- **Occurrences** : 1

### mutation-non-servie — Une mutation qui ne compile pas laisse servir l'ancien code
- **Piège** : sous `ng serve` / `nx serve`, une mutation qui casse la compilation (`return` en tête
  qui rétrécit un type à `never`, variable devenue inutilisée → TS6133) laisse le serveur servir
  le **dernier bundle valide**. Le parcours joue alors le code précédent : vert, ou rouge pour une
  autre raison, et la preuve est fausse dans les deux cas.
- **Consigne** : après chaque mutation, attendre dans le journal du serveur de dev un **nouveau**
  « Application bundle generation complete » (et aucun `[ERROR]`) avant de jouer. Écrire la
  mutation pour qu'elle compile : `if (Date.now() > 0) { return }`, `void uid; void tags`.
- **Preuve** : M1/MA2 invalides lors des premiers essais (TS2339, TS6133), puis rouges sur
  l'assertion visée une fois servies.
- **Variante .NET (task-349)** : les analyseurs Sonar du build `client-blazor` refusent une
  mutation triviale (`if (false)` → S4487 champ jamais lu, `x.Length < 0` → S3981). Le build
  échoue, aucun test ne tourne, et un filtre sur « Passed!/Failed! » n'affiche **rien** : la
  mutation a l'air sans effet. Prédicat opaque aux analyseurs : `Environment.TickCount64 < 0`
  (C#), `Date.now() < 0` (TS).
- **Variante « journal muet » (task-380)** : sur le banc `--serve-only` weda2, `out/logs/weda2.log`
  reste **vide** : la ligne « Application bundle generation complete » n'y apparaît jamais, la
  consigne ci-dessus est inapplicable. Et un marqueur écrit en comparaison de littéraux
  (`'mutation-x' !== ''`) est **plié par esbuild** : il n'atteint jamais le bundle, la mutation
  paraît non servie. **Consigne** : un marqueur qui survit à la compilation
  (`String('mutation-x').length > 0 &&`), puis la preuve qu'il est **servi** en lisant les chunks
  de `https://localhost:4200` (parcours des `*.js` référencés depuis `/`), avant de jouer ; et la
  disparition du marqueur après restauration, avant le vert final.
- **Variante « mutation jamais appliquée » (task-354)** : deux fois dans la même task, la preuve a
  failli conclure sur un code non muté. Un `sed` ancré sur une expression que Prettier avait
  répartie sur deux lignes n'a rien remplacé (Angular), et une mutation .NET n'a recompilé que le
  projet de tests unitaires : le projet d'intégration a rejoué son ancienne copie de la DLL
  (« vert » sous mutation). **Consigne** : après avoir planté la mutation, compter son marqueur
  (`grep -c MUTATION` doit rendre 1) avant de jouer, et recompiler **le projet qui exécute le
  test**, pas celui qu'on vient d'éditer. Un vert sous mutation se vérifie d'abord sur ces deux
  points, avant de conclure à un vert qui ment.
- **Récidive task-363, deux fois dans la même task.** (1) Neutraliser `documents.some(…) ||` a
  rendu le paramètre `documents` inutilisé (TS6133), et le serveur a gardé l'ancien bundle
  (« bundles : 2 → 2 »). Le rouge obtenu était un dépassement de délai, pas l'assertion visée.
  (2) Une ancre `python` écrite sur une ligne que Prettier avait coupée n'a rien remplacé, et le
  parcours a passé « vert » sur du code non muté. Les deux ont été vus grâce au compteur de
  bundles et au `grep -c MUTATION` imprimés à chaque mutation, puis rejoués valides (ME4 :
  comparer à une valeur impossible, `document.loinc === 'MUTATION-JAMAIS'` ; ME6 : ancre sur
  une ligne entière, `this.successMessage.set(`). **Consigne ajoutée** : le harnais de mutation
  **refuse de jouer** si le marqueur vaut 0, ou si le compteur de bundles n'a pas bougé. Il
  imprime l'un et l'autre, et un « vert » sous mutation sans ces deux preuves n'est pas une
  mesure.
- **Récidive task-367 — la mutation servie, le parcours joué trop tôt.** Le nouveau bundle était
  servi (compteur + 1, aucun `[ERROR]`), mais le rechargement à chaud était encore en cours : ME1 et
  ME2 sont tombés rouges sur une autre assertion (le clic « Envoyer », le signal de la pièce), et le
  témoin restauré lui-même a échoué. **Consigne** : laisser passer ~15 s après le nouveau bundle
  avant de jouer, et toujours rejouer le témoin restauré : un témoin rouge invalide la série.
- **Variante « serveur tombé » (task-493)** : sur le banc `--serve-only` weda2, la réécriture du fichier muté a fait
  tomber `nx serve weda2` (code 1, `1 task: 0 succeeded, 1 failed`, aucun message d'erreur dans `out/logs/weda2.log`),
  et l'orchestrateur a démonté tout le banc. Le lecteur de chunks rendait « marqueur servi : 0 » à chaque passage, sans
  dire que le serveur était parti. Cause non établie (une seule occurrence). **Consigne** : avant de conclure « non
  servi », relire la fin du journal de l'orchestrateur (`OUTILLAGE : weda2 s'est arrêté`). Parade : monter le banc avec
  la mutation déjà en place, jouer, puis restaurer et remonter pour le témoin. **Et ne jamais laisser une mutation dans
  l'arbre de `client-angular` quand le banc ne tourne plus** : l'humain sert ce même arbre en recette (task-493 : sa
  recette a démarré sur le code muté, restauré dans la minute).
- **Origine** : task-343, task-349, task-354, task-363, task-367, task-372 (méthode privée laissée sans appel par la mutation : TS6133, aucun bundle), task-459 (import `replySummaryText` laissé inutilisé par la mutation d'un getter weda2 : la page ne se charge plus et le test tombe sur un clic de `openFolder`, pas sur l'assertion protégée ; une mutation garde ses imports utilisés — `replySummaryText(this.mail.reply && null)`), task-457 (paramètre `mail` laissé inutilisé, puis méthode privée `forMePage$` laissée sans appel : même clic de `openFolder` en échec dans la session de la délégataire, avant le geste visé ; réécrites en `void mail` et `&& Date.now() < 0`, qui gardent tout utilisé), task-493 (serveur weda2 tombé à la recompilation de la mutation)
- **Récidive task-504 (weda2).** Une mutation qui laissait un membre privé injecté sans usage
  (`landingPages`) : TS6133, bundle précédent servi, parcours vert sous mutation. Le marqueur cherché
  dans les chunks servis l'a montré absent avant de conclure. Mutation réécrite pour garder le membre
  lu (`Date.now() > 0 ? valeurMutée : this.landingPages.hostDefault`), puis rouge sur l'assertion visée.
- **Occurrences** : 10
### predicat-de-reponse — Un prédicat de `waitForResponse` se lit comme du code, pas comme un texte
- **Piège** : une expression régulière littérale réécrite en ligne de commande est devenue
  `//api/v1/settings$/i`, c'est-à-dire un **commentaire**. Le prédicat acceptait alors tout POST,
  et l'étape « le réglage est enregistré » était verte sans rien vérifier. Deuxième piège sur la
  même ligne : weda2 poste sur `/api/v1/Settings`, avec une majuscule.
- **Consigne** : relire dans le fichier le prédicat d'attente après toute édition automatisée. Le
  comparer à l'URL **réelle** vue dans une trace (`i` si la casse varie). Exiger `ok()` sur la
  réponse obtenue.
- **Récidive (task-348)** : `E2E-SEARCH-001` (Angular) attendait « toute requête dont l'URL contient
  `/api/v1/search/` ». Le client appelle aussi `GET /search/history`, parti 10 ms avant le `POST
  /search/semantic` dans une trace : le test capturait l'historique (sans corps) et lisait « la
  requête ne porte pas les termes ». Flaky, puis rouge, selon l'ordre des requêtes.
- **Consigne (ajoutée)** : un prédicat d'attente fixe la **méthode** et le **chemin exact** de
  l'endpoint attendu (`r.method() === 'POST' && /\/search\/semantic$/i.test(pathname)`), jamais un
  préfixe partagé par plusieurs routes.
- **Origine** : task-343, task-348
- **Occurrences** : 2

### ligne-de-cda — Une ligne porteuse d'un CDA ou d'un HPRIM affiche le titre du document, pas le sujet
*(ex-`ligne-de-biologie`, élargie par task-388, puis au HPRIM par task-443)*
- **Piège** : `rowBySubject` ne trouve pas un message porteur d'un document CDA, **quel qu'il soit**
  (compte rendu de biologie, lettre de liaison dans un `IHE_XDM.ZIP`…). Une fois le document analysé,
  la liste affiche son titre (« Compte rendu d'examens biologiques », « Lettre de liaison à la sortie
  de l'établissement… ») à la place de l'objet. Avant l'analyse, elle affiche l'objet : le test passe
  ou casse selon la vitesse du pipeline, d'où un **faux flaky**. task-388 : E2E-DETAIL-001 v3
  (mobile), 3 rouges sur 4 essais. Le transfert, bien parti vers la bonne adresse (corps de
  `sendmail` lu dans la trace), était arrivé sous le titre de la lettre de liaison.
- **Consigne** : désigner un message porteur d'un CDA (déposé par `--kind weda-import`, transféré
  depuis un tel message, ou seedé avec un document) par son **uid relu côté serveur**
  (`OtherDevice.waitForUidBySubject` sur le mobile), puis `mail-row-{uid}` (mobile) ou
  `mail-row-subject-{uid}` (weda2). Réserver la désignation par sujet aux messages sans document.
  **Diagnostic** : avant de qualifier un « message qui n'arrive pas », regarder la dernière image du
  screencast de la trace. La ligne est souvent là, sous un autre libellé.
- **Origine** : task-343, task-388, task-443 (E2E-SEARCH-008 : `mailRow(page, seededSubject('cr-bio-hprim'))`
  ne trouvait pas la ligne, affichée « Résultats de biologie » ; récidive sur du code frais, donc entrée non relue
  avant d'écrire le test)
- **Occurrences** : 3

### en-tete-force-par-le-banc — Un harnais qui réécrit un en-tête de l'app rend son effet inobservable
- **Piège** : le test-bypass des deux suites (`installBypass`) posait `client-email` sur **toute**
  requête vers `/api/**`, par-dessus celui de l'app. La boîte lue était donc toujours la boîte
  praticien, quoi que l'app ait ouvert : une bascule de messagerie, une suppression partie avec la
  mauvaise boîte, un flux SSE ouvert sur la mauvaise boîte… rien de cela n'était observable. Le
  seed ne portait de toute façon qu'une boîte.
- **Consigne** : un harnais n'ajoute que ce que l'app **ne peut pas** fournir (clé de bypass,
  identité PSC simulée). Une donnée que l'app désigne elle-même (boîte courante, identifiant de
  session, `?mailbox=`) n'est posée par le harnais que si l'app n'en désigne aucune. Avant d'écrire
  un parcours, vérifier que le harnais ne réécrit pas l'en-tête dont le parcours lit l'effet.
- **Variante (même task)** : le bypass laissait passer le jeton simulé de weda2 (`Authorization`),
  qu'api-mail refuse en **~4 s** (aucune clé de signature connue) avant de retomber sur le bypass.
  Chaque requête payait ce délai : une bascule de messagerie durait plus que la fenêtre d'annulation
  de 6 s, et la course que le parcours prétendait prouver n'avait jamais lieu. **Consigne** : le
  harnais retire `authorization` des requêtes qu'il authentifie par bypass.
- **Preuve** : E2E-MAILBOX-001 (task-374). Avec le bypass corrigé, MA1 (vue non recréée) rouge sur
  « la liste est celle de la seconde boîte » ; avant, aucune lecture de la seconde boîte n'était
  possible. Avec le jeton retiré, le parcours passe de ~60 s à ~18 s.
- **Origine** : task-374
- **Occurrences** : 1

### preuve-par-mutation — Un test e2e n'est terminé qu'une fois prouvé rouge
- **Piège** : un test écrit contre l'app qui marche ne dit rien de sa capacité à échouer.
- **Consigne** : pour chaque test ajouté ou durci, planter un no-op dans l'appel qu'il protège,
  constater le rouge **sur l'assertion prévue**, puis annuler. Consigner la mutation dans le
  `## Develop log`.
- **Récidive task-467 (relevée en revue anticipée, 2026-12-14)** : E2E-BIO-008 a été prouvé rouge par une mutation
  serveur qui le faisait tomber **dès l'étape 1**, mais il n'a jamais été joué vert. L'étape 4 sélectionnait
  « Amoxicilline », que le CDA du seed porte deux fois (deux isolats) : `toHaveCount(1)` était rouge sur le code
  correct des deux clients. **Consigne** : un scénario neuf est vu **vert de bout en bout** avant la revue
  (`E2E_SCOPE=socle,E2E-…`), en plus de la preuve rouge. Une mutation qui fait tomber la première étape ne dit rien
  des suivantes. Une ligne de résultat se désigne par ce qui la rend unique dans le document du seed (sa valeur),
  jamais par son seul libellé.
- **Origine** : task-345, task-346, task-347, task-343, task-340
- **Occurrences** : 6 (… , task-467)

---

### ancre-conditionnelle — L'ancre « contenu chargé » doit exister dans tous les cas du parcours
- **Piège** : pour lire l'absence du bandeau de rattachement après rechargement, le test Angular
  attendait l'indicateur « rattaché » de l'onglet du document. Or weda2 n'affiche des onglets que
  pour un message à **plusieurs** documents : avec un seul, l'ancre n'existe jamais, et le test
  tombait sur l'attente alors que l'écran était juste.
- **Consigne** : une ancre de chargement est un élément rendu **sans condition** une fois la donnée
  arrivée, et alimenté par la **même source** que ce dont on lit l'absence (ici `mss-mail-body`,
  qui reçoit `mailContent()` comme le bandeau). Vérifier dans le template qu'aucun `@if` ne la
  conditionne à autre chose que le chargement.
- **Preuve** : constaté en preuve par mutation sur task-331 (le parcours restauré restait rouge sur
  l'ancre). Avec `mss-mail-body .mail-body`, vert sur un seed neuf.
- **Récidive task-504 (relevée par /e2e, 2026-12-09)** : E2E-SETTINGS-007 et E2E-WEDA-004 (Angular) disaient « le
  tableau de bord est rendu » par `patient-widget`, qui n'existe que s'il reste des patients avec mails non lus
  (`patient-widget-empty` sinon). Verts joués seuls sur un banc neuf, rouges aux deux essais dans la voie complète,
  où les parcours précédents ont tout lu. Corrigé par la racine de l'écran (`mss-dashboard .mss-dashboard`), la même
  que celle dont le parcours lit l'absence (« le tableau de bord n'est pas monté »). **Avant de choisir une ancre,
  ouvrir le template du composant qui la porte** : un testid peut n'exister que dans une des branches d'un `@if`.
- **Origine** : task-331
- **Occurrences** : 2 (task-331, task-504)

---

### retrait-sur-liste-perimee — Un état serveur « en train de changer » ne se relit pas pour décider
- **Piège** : sur une révocation de délégation, le client relisait la liste des dossiers pour savoir
  si la BAL était retirée. Pendant la fenêtre où la session IMAP mutualisée d'api-mail sert encore
  l'ancienne vue, cette liste porte toujours la BAL : l'entrée restait dans la section après l'avis
  « plus déléguée », l'avis générique « dossier supprimé » pouvait s'afficher, et une réception
  déléguée introuvable se rouvrait en boucle. E2E-DELEG-004 était vert ou rouge selon l'instant de la
  révocation : un « flaky » qui était un défaut produit.
- **Consigne** : un verdict explicite du serveur (`DELEGATION_WITHDRAWN`) s'applique tel quel, sans
  relecture ; le client retient le retrait en mémoire et l'applique aux listes suivantes jusqu'à une
  liste qui en est cohérente. Un test unitaire sert une **liste périmée** (le serveur en retard) :
  c'est elle qui rend le scénario déterministe, pas l'attente dans le test e2e. Un parcours e2e qui
  « reclique jusqu'à voir » le bon état masque l'état intermédiaire : il le signale au lieu d'attendre.
- **Preuve** : tests « liste relue périmée » et « réception déléguée elle-même introuvable » (mobile
  et weda2), rouges avant le correctif : section non vidée, avis générique, 4 rechargements de la
  réception déléguée au lieu d'1.
- **Origine** : task-398 (/review, 2026-10-26)
- **Occurrences** : 1

### precondition-du-negatif — Une assertion d'absence ne prouve rien sans la présence d'avant
- **Piège** : « la citation n'est pas envoyée » est restée verte alors que la citation n'avait
  jamais été dans le message. Le transfert, cliqué 80 ms après l'ouverture du mail, était parti
  sans contenu. Une absence se vérifie aussi quand la chose n'existe pas : le test ne voyait ni le
  bug du transfert, ni ce qu'il croyait protéger.
- **Consigne** : toute assertion d'absence (« X n'est pas envoyé », « X n'est pas modifié ») est
  précédée de l'assertion de sa **présence** dans l'état de départ. Exemple : la citation est dans
  l'éditeur avant de demander la correction.
- **Preuve** : à faire avec le correctif du transfert. Retirer la citation du préremplissage doit
  faire tomber le test sur la précondition, pas plus loin.
- **Récidive task-374 (relevée en revue)** : E2E-MAILBOX-001 affirme « la seconde boîte a gardé son
  message », mais ce message porte l'UID 1 quand la suppression vise un UID plus élevé : une
  suppression partie vers la seconde boîte ne pouvait rien y toucher, l'assertion ne peut pas
  échouer. La preuve tient par l'autre côté (MA2 rouge sur la relecture de la boîte praticien).
  **Consigne** : un négatif « X n'a pas touché Y » se rend capable d'échouer — ici, seeder dans la
  seconde boîte un message de même UID que la cible. À faire par une task de suivi.
- **Récidive task-466 (relevée en revue anticipée, 2026-11-13)** : E2E-BIO-007 affirmait « le compte rendu
  historique n'est pas parmi les résultats à acquitter » avec pour seule prémisse « le serveur compte des
  résultats en attente », qui portait sur les AUTRES comptes rendus. Tant que l'historique n'était pas analysé,
  l'absence passait d'office. **Consigne** : la présence d'avant porte sur **l'objet même** de l'absence
  (ici `mailBySubject('cr-bio-historique').hasAbnormalBiology === true`), jamais sur un voisin.
- **Récidive task-504 (relevée en revue anticipée, 2026-12-09)** : E2E-SETTINGS-007 (mobile) affirmait « aucun
  passage par l'Accueil, même bref » sur un journal de navigations armé juste avant, qui n'avait jamais vu
  `/tabs/home`. Rien ne prouvait que le journal relève une navigation du routeur, et aucune mutation n'avait fait
  tomber l'assertion. **Consigne** : un journal qui sert à prouver une absence est armé assez tôt pour avoir vu
  **la chose même** (ici `/tabs/home` à l'entrée sans choix), et cette présence est affirmée avant l'absence.
- **Récidive task-467 (relevée en revue anticipée, 2026-12-14)** : E2E-BIO-008 (weda2) affirmait « le résultat
  signalé n'est jamais affiché normal » par `.bv-value-label.normal` à 0. Une valeur « > … » n'a pas de jauge : le
  composant passe par la branche sans bornes, où `.bv-value-label` n'existe pas. L'absence passait donc toujours.
  **Consigne** : une absence de classe se lit sur un élément que l'on sait rendu. Sinon, on affirme le marquage
  positif de la branche réellement rendue (ici `.bv-value-only.bv-flagged` et `.bv-flag`).
- **Origine** : task-349 (/e2e, 2026-10-01)
- **Occurrences** : 5 (task-349, task-374, task-466, task-504, task-467)

### depot-hors-application — Un message déposé hors de l'app n'apparaît qu'à une relecture du dossier
- **Piège** : un message déposé directement en IMAP (outil `message --create`, relais `deliver`)
  n'est vu par l'application qu'à la prochaine relecture **réelle** du dossier. L'état du dossier
  est en cache (statut 10 s), et le rafraîchissement de la liste passe toutes les 30 s. Un unique
  `toBeVisible({ timeout: 30000 })` tombe donc pile sur la limite. Il est vert en `--serve-only` à
  froid, et rouge dans la suite complète, où la liste vient d'être lue.
- **Consigne** : attendre un dépôt hors de l'application en **rouvrant la boîte jusqu'à son
  arrivée** (`expect.poll` + `openInbox`, 90 s, pas de 3 s), comme E2E-COMPOSE-001 ; côté mobile,
  `waitForSubject`. Jamais une seule attente passive bornée à l'intervalle de rafraîchissement.
- **Preuve** : E2E-MAIL-005 (Angular), rouge aux deux essais dans la suite complète du
  2026-10-04 (« le message déposé est dans la liste », 30 s), vert seul à froid.
- **Origine** : task-353
- **Occurrences** : 1

### suite-e2e-non-compilee — Ni le build ni les tests unitaires ne compilent les specs e2e
- **Piège** : les specs Playwright vivent hors du build de l'app (`tsconfig` isolé). Une erreur de
  syntaxe y passe donc `npm run build`, `npm test` et le lint, et ne se voit qu'au lancement de la
  voie, qui tombe **entière** en outillage. Sur task-352, la même faute dans les deux clients : un
  libellé français entre apostrophes simples qui contient une apostrophe
  (`'la boîte de réception s'affiche'`).
- **Consigne** : après toute écriture de spec e2e, compiler la suite avant de commiter :
  `npx tsc -p e2e/tsconfig.json` (mobile, depuis `Client/Mobile`) et
  `npx tsc -p e2e/mss-e2e/tsconfig.json` (Angular, depuis `Client/Angular/front`). **Les deux
  suites, chacune.** Les libellés français s'écrivent entre **guillemets doubles**.
  `agents/develop.md` Step 6b.5 l'exigeait déjà. Sur task-352, seule la suite mobile avait été
  compilée, et la faute Angular n'a été vue qu'à la passe qualité. Il s'agit d'une récidive de
  lecture (règle d'or 3), pas d'un trou du playbook.
- **Preuve** : les deux `tsc` rouges (TS1005, chaîne non terminée) sur le code fautif, verts
  après correction.
- **Origine** : task-352, task-368
- **Occurrences** : 3 (une par client sur task-352 ; task-368 : libellés mobiles réécrits par un
  script d'édition qui a perdu les barres obliques d'échappement, attrapé par le `tsc` de la suite avant tout commit)

### catalogue-yaml-relu — Le catalogue se relit avant le commit, comme une spec se compile
- **Piège** : `scenarios.yml` n'est lu qu'à la fin d'une voie, par le contrôle de parité. Une valeur
  YAML invalide y passe donc build, tests, lint et `tsc`, et ne se voit qu'après une voie complète
  (une dizaine de minutes), en « parité ROUGE : catalogue illisible ». Sur task-409, une `origine`
  non citée contenait « : » (`task-409 (v2 : …)`), que YAML lit comme une clé.
- **Consigne** : après toute écriture du catalogue, le relire avant de commiter :
  `python -c "import yaml; yaml.safe_load(open('Api/Mail/e2e/scenarios.yml', encoding='utf-8'))"`.
  Une valeur sur une ligne qui contient « : », « # » ou commence par « { » se met entre guillemets
  doubles ; un texte long s'écrit en bloc `>-`, comme `attendu`.
- **Preuve** : la voie mobile de task-409 en « parité ROUGE » sur la valeur non citée, verte une fois
  la valeur entre guillemets, `yaml.safe_load` relevant la même erreur.
- **Origine** : task-409
- **Occurrences** : 1

### test-angular-non-commite — Un scénario requis côté Angular repose sur un test que la forge ne commite pas
- **Piège** : en mode code-only, le test Angular d'un nouveau scénario reste **non commité** sur
  l'arbre de l'humain. Le catalogue, lui, part sur `develop` avec la PR api-mail. Si l'arbre Angular
  est ensuite nettoyé, remis à zéro ou changé de branche avant le commit TFS, le test disparaît.
  Le scénario reste `requis`, et **toutes** les tasks suivantes qui touchent `api-mail` bloquent à
  `/e2e` sur une parité rouge qui ne les concerne pas. Constaté sur task-341 : `E2E-MAIL-005`
  (ajouté par task-353) n'était dans aucun commit ni stash du clone Angular.
- **Consigne** : quand une task ajoute ou monte un scénario requis pour `angular`, `/review` le
  signale **en tête** du rapport de fin de cycle et dans le body de la PR api-mail : « à commiter
  sur TFS **avant** le merge de la PR api-mail : `functional.e2e.ts` (scénario …) ». Au `/e2e` d'une
  task suivante, un `MissingRequired` côté angular est d'abord cherché dans l'historique
  (`git log --all -S {id}`, stash) avant tout autre diagnostic.
- **Preuve** : porte rouge `MissingRequired [angular] E2E-MAIL-005` au 1er passage de task-341,
  puis verte une fois le test restauré (`8a288e97`).
- **Origine** : task-341 (héritage de task-353) ; task-453 (héritage de task-445 : `E2E-SEARCH-004` à `009`, tests weda2 écrits non commités sur `feature/nova-mss-weda-integration`, absents de tout commit au 2026-11-12)
- **Occurrences** : 2

---

### refus-simule-a-la-frontiere — Un refus que le backend e2e ne sait pas produire
- **Piège** : le backend e2e s'authentifie par mot de passe (GreenMail sans authentification,
  Dovecot en `passdb static`) et n'a ni XOAUTH2 ni proxy PSC. Le refus du jeton PSC par la
  messagerie (task-354) n'y existe donc pas : un parcours qui l'attend du backend ne peut que
  sauter ou mentir.
- **Consigne** : simuler le refus **une seule fois**, à la frontière réseau du client
  (`page.route` + `route.fulfill`), avec le **contrat exact** que rend l'API (statut,
  `application/problem+json`, `code`), puis `route.fallback()` pour toute autre requête : la
  suite du parcours (le renvoi) passe par le vrai backend et se juge dans la boîte relue. Le test
  affirme que le refus simulé a bien été servi (compteur à 1), et le scénario du catalogue le
  dit dans son `attendu`. Le chemin serveur du refus est prouvé ailleurs, par un test
  d'intégration (règle 1b) — jamais par le parcours.
- **Preuve** : E2E-COMPOSE-003 rouge sur les deux clients avec le message générique réinjecté
  (mobile : « Http failure response … 503 », Angular : « Erreur lors de l'envoi du message »).
- **Origine** : task-354
- **Occurrences** : 1

---

### angular-commite-en-local — Un client-angular commité en local reste « touché »

**Occurrences : 1** (task-357)

Le pré-vol (`agents/e2e.md`, step 0) déclare `client-angular` touché quand
`git status --porcelain -- front/` n'est pas vide. Or l'humain, ou la forge à sa demande, peut
avoir **déjà commité en local** les changements de la task sur sa branche, sans les avoir encore
poussés sur TFS. La règle conclut alors « non touché », et **la voie angular serait sautée sur une
task qui modifie l'application web**.

**Consigne** : une task qui liste `client-angular` dans ses `**Repos**` et dont le task file cite
des commits Angular (`## Avancement`, `## Branches`, `## PRs`) est **touchée**, même avec un arbre
propre. Jouer la voie angular, et noter dans le `## E2E log` pourquoi la règle de pré-vol a été
dépassée.

---

### hote-embarquant-en-loopback — Une page hôte servie par `route.fulfill` ne peut pas embarquer `localhost`
- **Piège** : le faux hôte Weda de E2E-WEDA-001 était d'abord une page fournie par
  `context.route` + `route.fulfill`. Une réponse fabriquée par Playwright n'a pas d'adresse IP.
  Chrome la classe donc « publique », et son contrôle d'accès au réseau local (Local Network
  Access) bloque l'iframe `https://localhost:4200` : « The connection is blocked because it was
  initiated by a public page to connect to devices or servers on your local network ». L'iframe
  reste vide, et le test tombe sur son attente de chargement, aux deux essais. Second piège : la
  plage de ports 44300-44399 est réservée par `http.sys` aux liaisons SSL d'IIS Express (PID 4).
- **Consigne** : une page qui en **embarque** une autre (hôte, iframe, parent de `postMessage`) se
  sert depuis un **vrai serveur loopback** du test (`startFakeHost`, `support/weda-host.ts` :
  `https.createServer` avec le certificat de dev de `run.mjs`), fermé en `finally`. Port hors de la
  plage 44300-44399, et vérifié libre par `netstat`. Pour une ressource que la page **consomme**,
  `route.fulfill` reste le bon outil.
- **Preuve** : rouge 2/2 avec `route.fulfill` (snapshot de l'iframe : message de blocage). Vert en
  2-3 s avec le serveur loopback. Rouge ensuite sous les mutations ME1 (fournisseur absent) et ME2
  (garde qui ignore la désignation), sur l'assertion visée.
- **Origine** : task-362
- **Occurrences** : 1

---

### negatif-a-delai-fixe — Une absence d'exécution ne se lit pas après un délai fixe
- **Piège** : « le script de la pièce ne s'est pas exécuté » se lisait 1,5 s après le
  téléchargement. Sur le code vulnérable, à froid, l'aperçu s'est affiché **après** ce délai : le
  test est resté vert. Un délai ne prouve que la lenteur de l'application.
- **Consigne** : avant de lire l'absence d'un effet, attendre un **signal positif** que le contenu
  a été traité, quelle que soit la branche : ici, le téléchargement (attendu) **ou** le corps du
  cadre d'aperçu (le défaut, dont le script a déjà tourné quand le corps existe). Le test échoue si
  aucun des deux n'arrive. Le délai fixe ne reste admis que pour un effet synchrone d'une action
  déjà terminée (le survol, dont le gestionnaire s'exécute pendant l'évènement).
- **Preuve** : E2E-SECURITY-001 (weda2), vert puis rouge sur la même mutation selon le délai ;
  avec le signal, rouge à chaque passage sur le code d'avant, vert sur le correctif.
- **Origine** : task-368
- **Occurrences** : 1

---

### shell-dans-out — Un shell posé dans `out/` empêche la voie de démarrer
- **Piège** : un `cd` dans `e2e/mss-e2e/out/test-results` pour lire une trace laisse le répertoire
  courant du shell **dans** ce dossier ; sous Windows, il est verrouillé. La voie suivante, qui
  vide `out/`, tombe en outillage (`EPERM, Permission denied: …\out\test-results`).
- **Consigne** : lire les traces par chemin absolu, sans `cd` ; si un `cd` a eu lieu, revenir à la
  racine du dépôt **avant** de relancer une voie.
- **Preuve** : deux montages `--serve-only` perdus sur task-368, repartis dès le `cd` retiré.
- **Origine** : task-368
- **Occurrences** : 1

---

### latence-cdp-n-ordonne-pas — Une latence CDP ne fait pas répondre A après B
- **Piège** : pour « A répond après B », le test posait une latence CDP de 3 s, cliquait A, levait la
  latence et cliquait B. Deux défauts, vus en preuve par mutation (vert sous mutation) : la requête de
  A part un tour de détection après le clic, donc **après** la levée de la latence ; et, une fois la
  latence bien appliquée à A, Chrome sert B **derrière** A. Le code d'avant affichait donc B en
  dernier : le test était vert sur le bug.
- **Consigne** : pour ordonner deux réponses, **retenir** la première à la frontière réseau :
  `page.route` sur sa seule URL, `route.fetch({ headers: { ...route.request().headers(), ...bypassHeaders() } })`,
  attendre une promesse levée une fois le second affiché, puis `route.fulfill({ response })`
  (`.catch` : sur le correctif la requête est annulée). C'est remplacer une réponse, pas la faire
  suivre (cf. retarder-une-requete-sans-casser-l-authentification). Attendre l'issue de la requête
  retenue (`requestfinished` **ou** `requestfailed`) avant de lire l'écran.
- **Preuve** : task-371, E2E-DETAIL-005 weda2 — vert sous mutation avec la latence CDP (2 essais),
  rouge sur l'assertion visée avec la réponse retenue, vert sur le correctif.
- **Origine** : task-371
- **Occurrences** : 1

---

### keepalive-au-dechargement — Une requête émise pendant le déchargement échappe au relais du banc
- **Piège** : pour prouver « quitter la page ferme la session », le test naviguait vers
  `about:blank`. Le `fetch` keepalive du `pagehide` part bien, mais une fois le document déchargé
  Playwright ne le relaie plus par la route de contexte (bypass d'authentification) : statut `-1`
  dans la trace, aucune réponse, rien côté serveur.
- **Consigne** : déclencher le `pagehide` sur la page **vivante**
  (`dispatchEvent(new PageTransitionEvent('pagehide', { persisted: false }))`). L'acheminement d'une
  requête keepalive au déchargement est une garantie du navigateur, pas du code éprouvé.
- **Preuve** : task-365, E2E-SESSION-002 : rouge avec la navigation, vert avec l'événement, rouge
  sous mutation (aucun ordre émis).
- **Origine** : task-365
- **Occurrences** : 1

### en-tetes-apres-relais — `headers()` et `allHeaders()` rendent la requête réécrite par le banc
- **Piège** : le relais du banc (`context.route`) remplace le jeton simulé par les en-têtes du
  bypass. Sur l'objet `Request`, `headers()` comme `allHeaders()` rendent alors la requête
  **réécrite** : `authorization` absent, `x-test-bypass` présent.
- **Consigne** : pour vérifier un en-tête émis par l'app, poser une `page.route` sur l'URL visée
  (elle passe avant la route de contexte), relever `route.request().headers()`, puis
  `route.fallback()`.
- **Preuve** : task-365, E2E-SESSION-002 (« l'ordre porte le jeton Bearer »).
- **Origine** : task-365
- **Occurrences** : 1

### jeton-du-banc-a-echeance-lointaine — Un minuteur sur l'échéance du jeton déborde setTimeout
- **Piège** : le faux proxy rend des jetons échus en 2099. Tout `setTimeout` calé sur cette échéance
  dépasse 2³¹−1 ms et se déclenche **aussitôt** : `TokenRefreshSchedulerService` rafraîchissait en
  boucle (4 844 `POST /auth/refresh` sur un test), relançant flux SSE et requêtes. Seul un parcours
  sensible à un état d'écran durable (E2E-PATIENT-002, la boîte de rattachement) l'a montré.
- **Consigne** : un rouge « l'écran est revenu à son état initial » se lit d'abord dans la trace
  réseau (compter les requêtes par URL). Côté code, un délai calculé depuis une échéance se borne à
  2³¹−1 ms.
- **Preuve** : task-365, E2E-PATIENT-002 rouge deux fois, vert après le bornage (test unitaire rouge
  d'abord).
- **Origine** : task-365
- **Occurrences** : 1

### rapport-ecrase-par-serve-only — Un montage `--serve-only` vide le rapport de la voie précédente
- **Piège** : la voie mobile a produit son `report.json`, puis des montages `--serve-only` (voie
  Angular, preuves par mutation) ont vidé `Client/Mobile/e2e/headless/out/`. La porte a échoué :
  rapport introuvable, voie mobile à rejouer.
- **Consigne** : copier le rapport de chaque voie **aussitôt** (Step 1 de `agents/e2e.md`), avant
  tout autre montage du banc.
- **Origine** : task-365
- **Occurrences** : 1

### outil-e2e-reecrit-en-cours-de-voie — Un build concurrent retire `runtimeconfig.json` de l'outil e2e
- **Piège** : l'outil `mss.mail.e2e.dll` (`bin/Debug`) a perdu `mss.mail.e2e.runtimeconfig.json` et
  `deps.json` **pendant** la voie mobile : le `reset` du début avait réussi, puis chaque appel suivant
  (`folder`, `message --create`, `deliver`) a échoué en `hostpolicy.dll … not found`. Six parcours
  sont tombés rouges, dont des rouges « en cascade » (inbox vide, compte rendu absent) qui
  ressemblaient à une régression. Visual Studio était ouvert sur la solution (`devenv.exe` + 5
  `MSBuild.exe`) : un build de l'IDE a réécrit `bin/Debug` en cours de run.
- **Consigne** : un rouge dont l'erreur cite `hostpolicy.dll` ou un `runtimeconfig.json` manquant
  est une panne d'**outillage**, pas une régression. Reconstruire l'outil
  (`dotnet build Api/Mail/tests/mss.mail.e2e`), vérifier la présence de `runtimeconfig.json`, puis
  rejouer la voie. Signaler à l'humain qu'un IDE ouvert sur `Api/Mail` peut réécrire les binaires du
  banc pendant une voie.
- **Preuve** : task-385, voie mobile rejouée après reconstruction : 38/38 verts, parité verte.
- **Origine** : task-385
- **Occurrences** : 1

### selecteur-de-controle-de-formulaire — `ds-select` et `ion-select` ne se pilotent pas comme un bouton
- **Piège** : deux sélecteurs écrits sans avoir vu le composant rendu, tous deux rouges au premier
  `/e2e`. weda2 : l'`id` passé à `ds-select` est posé sur l'**hôte** et sur son **bouton
  déclencheur** — `#mon-id` résout deux éléments (violation du mode strict). Mobile : les options
  d'un `ion-select` en `interface="action-sheet"` sont des **`radio`**, pas des `button` — un
  `getByRole('button', { name })` attend 15 s sur une feuille pourtant ouverte.
- **Consigne** : weda2, `page.locator('button#{id}')` pour ouvrir un `ds-select`, puis
  `getByRole('option', { name })`. Mobile, `page.locator('ion-action-sheet').getByRole('radio', { name })`
  pour une option d'`ion-select`. Et un test e2e neuf se **joue** sur le banc `--serve-only` en
  `/develop` (Step 6b.3) : un `tsc` vert ne dit rien d'un sélecteur.
- **Preuve** : E2E-COMPOSE-005 rouge aux deux clients au run n°1, vert après correction des seuls
  sélecteurs, puis rouge sous mutation produit sur l'assertion visée (task-379).
- **Origine** : task-379
- **Occurrences** : 1

---

### etat-desactive-d-un-ion-button — `toBeDisabled()` / `toBeEnabled()` ne lisent pas un `ion-button`
- **Piège** : Playwright juge l'état « désactivé » sur les contrôles natifs (et `aria-disabled` sur les
  rôles qui le portent). `ion-button` est un élément personnalisé : son attribut `disabled` est ignoré.
  `toBeEnabled()` passe donc **toujours** (vert qui ment : E2E-COMPOSE-003 mobile, « Envoyer reste
  actif », depuis task-354), et `toBeDisabled()` échoue toujours (E2E-COMPOSE-005, rouge alors que le
  bouton portait `disabled`, `aria-disabled="true"` et `button-disabled`).
- **Consigne** : sur un `ion-*` (bouton, item, toggle), lire l'état par `toHaveAttribute('aria-disabled',
  'true')`, et son contraire par `not.toHaveAttribute('aria-disabled', 'true')`. `toBeDisabled()` /
  `toBeEnabled()` restent réservés aux contrôles natifs (le `<button>` de weda2).
- **Preuve** : task-376, voie mobile du /e2e — COMPOSE-005 rouge sur `toBeDisabled()` avec le bouton
  désactivé ; vert avec `aria-disabled`. COMPOSE-003 durci de la même façon.
- **Origine** : task-376 (/e2e)
- **Occurrences** : 1

---

### testid-prefixe-d-un-autre — Un testid d'action ne commence pas par le préfixe d'un testid de ligne
- **Piège** : une ligne `contact-row-{id}` et une action `contact-row-write-{id}`. Le sélecteur
  `[data-testid^="contact-row-"]`, qui compte ou vise les lignes, ramasse aussi les actions : un compte faux, ou un
  clic sur un bouton au lieu de la ligne.
- **Consigne** : un testid d'action ou de sous-élément ne prolonge jamais le préfixe d'un testid de collection.
  Le nommer à part (`contact-quick-write-{id}`), ou cibler la collection par un sélecteur exact.
- **Origine** : task-393 (/develop, weda2), évité avant tout test
- **Occurrences** : 1

### confirmation-attendue-avant-le-clic — un test unitaire qui attend une méthode à confirmation se bloque
- **Piège** : `await page.requestCloseEditor()` dans un test unitaire, alors que la méthode attend la réponse
  d'une alerte : le test attend une promesse que seul le clic qui suit pourrait résoudre. Il expire sans dire
  pourquoi.
- **Consigne** : lancer l'appel sans l'attendre (`const done = page.requestCloseEditor()`), vider la file
  (`await fixture.whenStable()` ou `flush`), cliquer le bouton de l'alerte, puis `await done`.
- **Origine** : task-393 (/develop, mobile)
- **Occurrences** : 1

### comportement-retire-encore-traverse — Retirer un comportement, c'est chercher les tests e2e qui le traversent
- **Piège** : task-394 retire la confirmation « abandonner le brouillon ? » d'une rédaction sans texte. E2E-DETAIL-001
  (weda2), qui ne teste pas les brouillons, fermait sa réponse par la croix puis cliquait cette confirmation pour
  nettoyer. Les tests unitaires étaient verts, et la voie Angular a rougi sur un scénario sans rapport apparent.
- **Consigne** : avant de retirer ou de conditionner un comportement d'interface (dialogue, confirmation, étape),
  chercher dans **toutes** les specs e2e les sélecteurs qu'il affiche (`grep -rn "confirm-discard-draft-btn"
  e2e/*/specs e2e/*/support`), y compris les gestes de nettoyage. Pour chaque appelant, dire s'il passe encore. C'est
  `garde-sur-point-d-entree-commun` (conventions/angular.md), appliquée aux tests.
- **Origine** : task-394 (/develop, voie Angular) ; task-394 (/e2e, voie mobile)
- **Occurrences** : 2 (même task, côté mobile : E2E-COMPOSE-003 attendait `compose-draft-saved` sur une rédaction sans texte. La recherche aurait dû porter sur le comportement retiré — l'enregistrement d'une rédaction sans texte — et pas seulement sur le sélecteur de la confirmation : chercher aussi `compose-draft-saved` et tout test qui saisit un objet sans corps.)

### html-construit-a-la-main — Un test de « ce qui a été tapé » doit taper dans l'éditeur
- **Piège** : task-394 juge « le médecin a écrit » sur la position du texte dans le HTML (hors signature, hors
  citation). Les tests unitaires construisaient ce HTML à la main, avec le texte déjà hors des marqueurs. Dans le vrai
  éditeur, le curseur d'un nouveau message avec signature est **dans** les marqueurs (mobile), et le texte d'une
  réponse peut aller sous la citation (weda2). Tous les tests étaient verts, et le texte réel était perdu.
- **Consigne** : un comportement qui dépend de ce que le médecin a saisi se teste en saisissant dans l'éditeur réel
  (frappe dans le `contenteditable` ou par tiptap, curseur à sa place par défaut), au moins une fois par configuration
  du corps : vide, avec signature par défaut, réponse avec citation. En e2e, la boîte du banc doit avoir une
  signature par défaut pour au moins un parcours de rédaction.
- **Origine** : task-394 (/review)
- **Occurrences** : 1

### inbox-laissee-en-l-etat — un parcours qui envoie retire ce qu'il laisse dans l'INBOX
- **Piège** : déjà consigné sur task-340 (E2E-AI-001 mobile), reproduit sur task-376 : E2E-DETAIL-001 v3
  ajoutait un second transfert dans l'INBOX ; les lignes seedées de E2E-MAIL-004 et E2E-AI-001 sont
  sorties de la zone visible, deux rouges « donnée seedée attendue » sans rapport avec la task.
- **Consigne** : tout message reçu par un parcours (transfert, envoi à soi) est supprimé en `finally`
  (`deleteMessageElsewhere` par objet), comme le message déposé. Rejouer la voie **entière** après un
  parcours qui envoie, jamais seulement le parcours.
- **Récidive (task-399, 2026-10-26)** : E2E-DELEG-005, 006 et 007 écrivent chacun au praticien (« Robert E2E »)
  sans supprimer le message reçu. Trois lignes de plus dans l'INBOX : la ligne seedée de E2E-AI-001 (mobile) sort de
  l'écran, l'appui long tombe sur l'onglet « Patients ». `/develop` n'avait rejoué que les parcours DELEG, pas la
  voie entière : c'est la lecture de la consigne qui a manqué, pas seulement le code.
- **Origine** : task-340, task-376, task-399
- **Occurrences** : 3

### regle-transverse-tous-les-specs — un comportement transverse se répercute dans chaque spec qui le traverse
- **Piège** : task-399 rend le choix de la boîte émettrice obligatoire dès qu'une délégation existe, et
  l'utilisateur du banc en a une. Les parcours de rédaction de `functional.spec.ts` ont été adaptés, mais pas
  E2E-COMPOSE-002, qui vit dans `live-ai.spec.ts` (mobile) et `live-ai.e2e.ts` (Angular). Il est donc resté
  bloqué sur « Envoyer » désactivé. Côté Angular, la quarantaine de task-350 a masqué ce nouveau rouge.
- **Consigne** : quand une task change un comportement commun (rédaction, envoi, ouverture d'un message,
  sélection), chercher le geste dans **tous** les specs des deux clients (`grep compose-send`,
  `grep longPress`…), pas seulement dans le fichier qu'on édite. Rejouer la voie entière, quarantaines
  comprises : un test en quarantaine qui change de motif d'échec est un défaut nouveau.
- **Origine** : task-399
- **Occurrences** : 1

### accueil-selon-l-hote — « revenir à l'accueil » n'ouvre pas la même page dans chaque hôte
- **Piège** : E2E-MAILBOX-002 (task-378) attendait la boîte de réception après le réessai, qui
  rend la main à la page d'accueil (`MSS_HOME_PAGE`). Embarqué dans Weda, c'est la boîte de réception ;
  en weda2 **autonome** (la voie headless), c'est le **tableau de bord**. Le test cherchait le dossier
  INBOX sur le tableau de bord : rouge, alors que la boîte était bien ouverte. Le mobile, lui, revient
  toujours sur `/tabs/messages`, et sa voie était verte.
- **Consigne** : après une action qui « revient à l'accueil » côté weda2, attendre d'avoir quitté
  l'écran de départ, puis **naviguer explicitement** vers l'écran à juger (`spaNavigate`). Ne jamais
  supposer que l'accueil est la boîte de réception. Lire `MSS_HOME_PAGE` dans le contexte du test
  (autonome ou faux hôte) avant d'écrire l'assertion.
- **Preuve** : task-378. Rouge au premier passage de la voie (test frais), vert une fois la navigation
  explicite ajoutée. Le test a ensuite été prouvé rouge par mutation (`initialize()` remis à « échec =
  zéro boîte ») sur l'assertion « la panne est dite comme une panne », sur les deux clients.
- **Récidive task-504 (relevée par /e2e, 2026-12-09)** : E2E-MAILBOX-007 cliquait une autre boîte puis naviguait
  aussitôt vers la liste, sans attendre la navigation de la bascule. Tant que celle-ci partait dès la bascule faite,
  la course était gagnée. task-504 fait lire le réglage de la personne avant de naviguer (page d'arrivée) : la
  navigation de la bascule est arrivée après celle du test et a ramené au tableau de bord. **Quand une task ajoute
  une attente avant une navigation du produit** (ici `landingPage.resolve()` dans le sélecteur de boîte, les écrans
  de retour et la garde d'entrée), chercher dans les deux suites chaque test qui fait ce geste puis navigue
  (`git grep -n "mailbox-item"`), et lui faire attendre la page d'arrivée (`toHaveURL`) avant sa propre navigation.
- **Origine** : task-378 (/e2e)
- **Occurrences** : 2 (task-378, task-504)

---

### geste-recouvert — Un geste en coordonnées doit vérifier qu'il touche sa cible
- **Piège** : `longPress` / `swipeRowOpen` (mobile, `e2e/support/ui.ts`) pressent aux coordonnées de la
  boîte de la ligne, après un `scrollIntoViewIfNeeded`. Celui-ci juge « visible » une ligne passée sous la
  barre d'onglets Ionic, qui la recouvre : le geste part sur l'onglet du dessous. task-392 a ajouté une
  ligne épinglée en tête de l'inbox ; E2E-AI-001 a appuyé sur « Patients » au lieu de `mail-non-lu`.
  L'échec se lit loin de sa cause (« mode sélection » absent).
- **Consigne** : un geste joué en coordonnées centre sa cible (`scrollIntoView({ block: 'center' })`) puis
  vérifie par `document.elementFromPoint` que le point visé appartient à la cible ; sinon, il lève une
  erreur qui nomme le recouvrement. C'est ce que fait `gestureBox` depuis task-392 : ne pas écrire de
  geste à la souris hors de ce helper.
- **Preuve** : E2E-AI-001 rouge au 1ᵉʳ passage de la voie mobile de task-392 (capture : onglet Patients
  ouvert), vert au 2ᵉ avec le helper corrigé, seed inchangé.
- **Origine** : task-392 (/e2e)
- **Occurrences** : 1

---

### seed-partage-des-deux-clients — Une donnée ajoutée au seed se vérifie dans les specs des DEUX clients
- **Piège** : le seed e2e (`E2eSeedPlan`) est commun aux voies mobile et weda2. Un message ajouté
  change ce que d'autres parcours comptent ou trouvent en tête (une puce « (N) », un premier élément,
  un groupe épinglé). task-392 a ajouté un résultat HPRIM signalé « H » : la vérification « aucun
  scénario ne compte les comptes rendus à acquitter » n'avait porté que sur le mobile, alors que
  E2E-BIO-001 côté weda2 lisait « (1) » sur la puce. Il serait passé au rouge au premier `/e2e`.
- **Consigne** : avant d'ajouter une donnée au seed, chercher dans **les deux** dossiers de specs
  (`Client/Mobile/e2e/specs/` et `Client/Angular/front/e2e/mss-e2e/specs/`) les assertions de compte
  (`(1)`, `toHaveCount(`, `.first()` après un filtre) et les tris par date qui la verraient. Placer la
  donnée (âge, lu/non lu) pour qu'elle ne s'intercale pas, ou mettre à jour l'assertion, et le noter
  au `## Develop log`.
- **Preuve** : weda2 E2E-BIO-001 passé de « (1) » à « (2) » avant le premier `/e2e` de task-392
  (relecture du diff du client, pas de mutation : le défaut était dans la vérification, pas dans un test).
- **Récidive task-466 (relevée par /e2e, 2026-11-13)** : `cr-bio-historique` réutilisait le CDA de
  `cr-bio-a-acquitter`, donc le **même patient** : 4 parcours web de ce patient (PATIENT-004, SEARCH-008,
  SEARCH-010, DASH-001) sont tombés, la vérification n'ayant porté que sur les assertions de BIO et de recherche.
  **Consigne** : une donnée de seed porteuse d'un document médical prend un **patient fictif propre**
  (HPRIM synthétique de `HprimSamples`, ou CDA réécrit), sauf si le parcours exige ce patient ; et la recherche
  des assertions couvre aussi les parcours **patient** et **tableau de bord**, pas seulement ceux du scénario.
- **Récidive task-467, reprise 3 (relevée en revue anticipée, 2026-12-15)** : `cr-bio-critique-hors-bornes`, une
  biologie signalée antérieure au suivi, a été placée pour ne toucher aucun compteur. Mais le filtre de recherche
  « Biologie anormale » (`ApplyAbnormalBiologyFilter`) ignore la date de début du suivi, et weda2 E2E-SEARCH-008
  comptait exactement 4 lignes : il en aurait rendu 5. La vérification avait porté sur les compteurs du tableau de
  bord et les acquittements, pas sur les **filtres médicaux de la recherche**. **Consigne** : une donnée de seed
  porteuse d'une biologie signalée se relit aussi contre les comptes fixes des filtres médicaux
  (`grep "mail-search-medical"` dans les deux suites). Et « antérieur au suivi » ne protège que les compteurs
  d'acquittement.
- **Origine** : task-392 (/develop)
- **Occurrences** : 3 (task-392, task-466, task-467)

---

### corps-de-reponse-libere — Le corps d'une réponse interceptée ne se relit pas après coup

- **Piège** : un test attend la réponse de l'application (`page.waitForResponse`), puis lit son corps
  (`await response.json()`). Le navigateur a parfois déjà libéré ce corps : `Protocol error
  (Network.getResponseBody): No data found for resource`. Le test tombe au 1er essai et passe au 2e,
  sans que l'application soit en cause.
- **Consigne** : depuis une réponse interceptée, ne lire que le **statut** et l'**URL** (méthode,
  chemin, paramètres). Une valeur portée par le corps (total, contenu relu) se relit **côté serveur**,
  par `OtherDevice`, sur la même route ou sur l'état enregistré.
- **Preuve** : weda2 E2E-BIO-002 instable aux deux premières voies de task-377 (même signature,
  `response.json()` sur la page des résultats en attente), voie stable une fois le total relu par
  `OtherDevice.pendingBiologyTotal()`. Même signature au registre des flaky sur E2E-AI-001 (task-352) et
  E2E-SETTINGS-003 (task-388).
- **Origine** : task-352, task-388, task-377, task-407 (E2E-SETTINGS-003 rouge **aux deux essais** :
  la signature ne se contente plus de ralentir la voie, elle la bloque ; corrigé par
  `OtherDevice.serverVersion()`)
- **Récidive task-620**, sur les deux clients : écrite par `/develop` sur mobile et approuvée sans être vue par la revue, puis
  reproduite sur weda2 en appliquant une suggestion de cette revue. Les voies étaient vertes. **Avant de lire `await response.json()` dans un test, chercher
  la méthode d'`OtherDevice` qui lit déjà la même route** (ici `tagView`) et y ajouter le champ manquant.
- **Occurrences** : 5

---

### personne-nommee-a-sa-session — Un délégataire rattaché par l'API n'est nommé qu'à sa première session sur la boîte
- **Piège** : le registre enregistre le nom d'une personne quand une de ses requêtes résout son rattachement
  (`PersonNameResolver`, dans le middleware), pas au rattachement lui-même. `attachDelegation` rattache par l'API,
  sans ouvrir la boîte : tant que la délégataire n'a rien lu, « À traiter par » la propose par son RPPS
  (« 90000009003 — délégataire »). Deux parcours écrits sans ce détail sont tombés au premier passage (option
  introuvable par le nom, « Attribué à 90000009003 »).
- **Consigne** : un parcours qui fait **nommer** une personne rattachée par l'API lui fait d'abord ouvrir la boîte dans
  son application (`waitForInbox` mobile, `openInboxUntilRow` weda2), comme le fait l'écran après un rattachement.
  Côté serveur, une donnée affichée qui recopie un nom (attribution, trace) lit le nom **courant** du registre pour une
  personne encore active.
- **Preuve** : E2E-ASSIGN-001 et 002, rouges au premier passage mobile ; le correctif serveur (nom courant) est vu
  rouge par la mutation M16 du test d'intégration.
- **Origine** : task-457
- **Occurrences** : 1

### reglage-remis-au-defaut-pour-s-isoler — Un parcours isolé par un réglage remis au défaut ne joue pas le médecin qui l'a changé
- **Piège** : E2E-TAG-003 remet le filtre des vues par tag sur « Tous » avant de commencer, pour ne pas dépendre
  des essais précédents. C'est juste pour l'isolement, mais aucun parcours ne jouait plus une vue par tag ouverte
  sur un autre filtre retenu. Le médecin de la recette avait « À traiter » retenu : « Important » + « Biologie »
  s'ouvrait sur une liste vide, et le filet restait vert.
- **Consigne** : quand un parcours fixe un réglage pour s'isoler et que le comportement testé en dépend, la valeur
  par défaut ne suffit pas. Chaque valeur que le médecin peut retenir et qui change ce que l'écran montre à
  l'ouverture a son parcours. Un filtre retenu se joue aussi sur une vue où il ne trouve rien : l'écran ne doit
  jamais rester vide sans le dire (conventions/angular.md, `filtre-retenu-jamais-sur-une-vue-vide-muette`).
- **Preuve** : E2E-TAG-004, rouge sur les deux clients avec la règle d'avant réinjectée (une combinaison a un
  compteur « À traiter » inconnu) : la combinaison n'est jamais redemandée avec « Tous ».
- **Origine** : task-492 (recette du 2026-11-22)
- **Occurrences** : 1

### banniere-d-erreur-en-attente — Un build raté sans page ouverte ressort à la première page chargée
- **Piège** : sous un banc `--serve-only`, on écrit le code pendant que le serveur de dev tourne. Un état
  intermédiaire qui ne compile pas (un fichier modifié, son import pas encore) produit un « Application bundle
  generation failed ». Le build suivant réussit, mais la première page ouverte ensuite a reçu quand même l'erreur
  ancienne : `<vite-error-overlay>` recouvre l'écran et intercepte les clics. Le parcours tombe sur
  `locator.click: Timeout` (« vite-error-overlay intercepts pointer events »), sans rapport avec le code testé.
  Cause probable (interprétation, non vérifiée dans le code de Vite) : l'erreur est gardée pour le premier
  client quand aucun navigateur n'était connecté.
- **Consigne** : avant de juger un premier rouge sous `--serve-only`, lire le journal du serveur de dev
  (`out/logs/ngserve.log`) : le dernier build doit être « complete ». Un rouge qui cite `vite-error-overlay`
  n'est pas un rouge du code : rejouer une fois. Et modifier les fichiers liés dans un même geste, pour ne pas
  laisser d'état non compilable entre deux éditions.
- **Preuve** : task-504, E2E-SETTINGS-007 mobile : premier jeu rouge sur le clic de l'onglet Paramètres, bannière
  `TS2304` d'un build raté huit minutes plus tôt ; rejoué aussitôt, vert, puis rouge sur l'assertion visée
  pour chacune de ses cinq mutations.
- **Origine** : task-504 (/develop)
- **Occurrences** : 1

### attente-de-reponse-qui-masque-l-assertion — Un `waitForResponse` qui expire parle à la place de l'assertion
- **Piège** : `expect((await saved).ok(), 'le serveur enregistre le choix')` : si l'enregistrement ne part
  jamais, c'est `await saved` qui lève un `TimeoutError` anonyme au bout de 30 s. Le message de l'assertion
  n'est jamais affiché, et une preuve par mutation tombe « rouge pour une autre raison ».
- **Consigne** : quand l'absence de la requête est un échec attendu du scénario, armer l'attente avec un repli
  (`settingsSavedCall(page).catch(() => null)`) et affirmer `(await saved)?.ok() ?? false`. Le rouge porte
  alors le message de l'assertion.
- **Preuve** : task-504, mutation « le clic n'enregistre pas » : d'abord `TimeoutError` de `waitForResponse`,
  puis rouge sur « le serveur enregistre la page choisie » (weda2 et mobile).
- **Origine** : task-504 (/develop)
- **Occurrences** : 1

### stop-du-banc-laisse-en-place — Le fichier `out/STOP` d'un `--serve-only` survit à l'arrêt
- **Piège** : `--serve-only` s'arrête quand on crée `out/STOP`, mais ni la voie mobile ni la voie Angular ne le
  suppriment, ni à l'arrêt ni au démarrage. Le banc Angular monte le backend par le script mobile : avec un
  `Client/Mobile/e2e/headless/out/STOP` resté d'un banc précédent, le backend s'arrête aussitôt monté.
- **Consigne** : après chaque arrêt d'un banc `--serve-only`, retirer les deux fichiers par leur chemin littéral
  (`rm Client/Mobile/e2e/headless/out/STOP Client/Angular/front/e2e/mss-e2e/out/STOP`), et le vérifier avant
  d'en monter un autre.
- **Origine** : task-495 (/develop, preuves par mutation des voies mobile puis Angular)
- **Occurrences** : 1

### widget-patients-non-lus-trois-conditions — Un message n'entre dans « Patients avec mails non lus » qu'à trois conditions
- **Piège** : la route `Patients/with-unread-mails` ne retient qu'un document **rattaché à une fiche**
  (`PatientId`), **non doublon** (`DuplicateOfId` vide) et porté par un message **non lu** de l'INBOX. Un résultat
  HPRIM n'a pas de fiche ; `--kind bio-hprim` reprend le contenu du seed `cr-bio-hprim`, donc un doublon ; et
  `ActorInMailbox.attachDocument` lit le contenu du message pour trouver son document, ce qui le **marque lu**.
  Trois essais rouges de E2E-SHARED-005 pour une seule cause à chaque fois. Le pire : « Voir l'email » ouvrait
  alors un autre message de la fiche (le seed `cr-bio-a-acquitter`) et le marquait lu.
- **Consigne** : déposer un contenu absent du seed (`bio-hprim-normal`), rattacher le document, **remettre le
  message non lu** (`ActorInMailbox.markUnread`), puis attendre par l'API que la fiche annonce ce message comme son
  dernier non lu (`lastUnreadMailOf`) avant d'ouvrir le widget. Ne jamais juger la seule présence de la ligne de
  la fiche : elle peut venir d'un autre message.
- **Preuve** : E2E-SHARED-005 vert après les trois corrections, rouge sous mutation de l'aperçu.
- **Origine** : task-495 (/develop)
- **Occurrences** : 1

### deux-depots-un-seul-vu — Un delta de compteurs se lit une fois chaque dépôt rangé, depuis un départ stable
- **Piège** : E2E-DASH-002 (weda2) lisait les compteurs du tableau de bord avant le parcours, déposait deux courriers,
  puis attendait « Non affectées » +2. Premier essai rouge au bout de 90 s : +1 seulement (17 au lieu de 18), alors que
  « en retard » +1 était bien vu. Les prémisses par message (`mailByUid` : à traiter, non attribué) étaient vertes :
  elles ne lisent pas la liste que comptent les compteurs. Et le point de départ avait été lu juste après l'ouverture
  de la boîte par la délégataire et le recul du début du suivi, pendant que l'analyse des messages faisait encore
  bouger « À traiter ».
- **Consigne** : avant de juger un delta de compteurs :
  - faire analyser chaque dépôt comme l'app qui l'affiche (`OtherDevice.analyse`, voir
    `etat-decide-a-l-analyse-attendu-cote-serveur`) ;
  - attendre que **chaque** dépôt soit rangé, message par message, dans la liste que le compteur compte (route de page
    filtrée, ici `to-handle/page?unassigned=true` / `?overdue=true`), présence **et** absence attendues ;
  - lire le point de départ une fois les compteurs stables (deux lectures identiques à quelques secondes d'écart),
    après tout geste qui fait analyser ou reclasser la boîte (ouverture par une autre personne, réglage du suivi).
    `expect.poll` lit d'abord **immédiatement** : son `intervals` n'espace pas la première lecture de la précédente.
    Deux lectures espacées s'écrivent explicitement (boucle avec attente, échéance bornée) ;
  - une liste lue pour vérifier une présence se lit **en entier** (toutes les pages), jamais sa première page seule.
- **Preuve** : E2E-DASH-002 vert 5 fois sur 5 sur le banc après la correction (`waitForDepositsCounted`,
  `stableWorkCounters`). Le rouge d'origine (premier essai de `/e2e`, 2026-11-30) n'a pas été reproduit à la demande.
- **Origine** : task-499 (/e2e, reprise 3 ; revue passage 4)
- **Occurrences** : 2 (task-499, revue passage 4 — récidive sur code frais : la reprise 3 écrivait « deux lectures
  identiques à 3 s » avec un `expect.poll` qui lisait la seconde aussitôt, et le mobile lisait son départ sans garde.)

### panneau-qui-s-ouvre-de-lui-meme — Un rail lu juste après un geste peut disparaître sous le clic
- **Piège** : `openSidePanelSection` (weda2, `support/weda.ts`) lisait la présence du rail, puis cliquait l'icône de la
  section. Après la puce « à acquitter » de l'en-tête, qui ouvre elle-même le panneau sur « Traitement », le rail est
  encore là quand le clic de Playwright rend la main (weda2 rend sans zone.js), puis il est retiré environ 20 ms plus
  tard. Le clic suivant visait un élément détaché, et il attendait 15 s un rail qui ne revient pas (« element was
  detached from the DOM, retrying »). E2E-DETAIL-004 était rouge 3 fois sur 3. Le parcours le lisait comme un
  re-rendu sans fin, mais aucune requête ni aucune mutation ne se répétait.
- **Consigne** : un helper qui choisit un geste d'après l'état de l'écran relit cet état à chaque essai
  (`expect(async () => …).toPass()`) : section déjà affichée, rien à faire ; rail présent, son icône, avec un délai
  court. Ne jamais décider une fois pour toutes d'un état lu juste après un geste qui le change.
  **Revers (revue de task-499, passage 4)** : un helper rendu tolérant sait produire lui-même l'effet. Le test qui a
  pour sujet « la puce ouvre la section » ne l'appelle donc pas : il affirme l'effet de la puce sans lui (rail à 0, puis
  la section visible). Sinon, une puce qui n'ouvre plus rien laisse le test vert. L'effet qui est le sujet d'un test
  s'affirme toujours sans le helper qui pourrait le produire, **et l'état d'avant le geste s'affirme d'abord** (rail
  visible avant la puce) : sans cette prémisse, « rail à 0 » ne prouve rien.
  Preuve : la puce neutralisée (`(click)` sans `openSidePanel('ring')`, recompilation prouvée par un marqueur console) rend
  E2E-DETAIL-004 rouge sur « la puce déplie le panneau : le rail a disparu », et le test redevient vert, 3 sur 3, une fois
  la puce restaurée.
- **Preuve** : E2E-DETAIL-004 rouge avec l'ancien helper (mutation : `support/weda.ts` remis tel qu'en HEAD), vert 5
  fois sur 5 avec le nouveau. Bisection : rouge aussi avec **tous** les fichiers weda2 de la task remis tels qu'en HEAD
  (marqueur console relu dans la trace, pour prouver que le serveur de développement avait recompilé).
- **Origine** : task-499 (/e2e, reprise 3 ; revue passage 4)
- **Occurrences** : 2 (task-499, revue passage 4 — récidive sur code frais : après le correctif du helper, DETAIL-004
  appelait encore le helper juste après la puce, qui pouvait donc ouvrir le panneau à sa place.)

### depot-en-chaine-deux-fils — L'outil de dépôt ne chaîne pas : une réponse à une réponse fait deux fils
- **Piège** : l'outil de dépôt e2e (`E2eMessage.cs`) retrouve l'original par `SubjectContains`, en prenant le dernier
  trouvé, et n'écrit que **le parent** dans `References`. Un fil de trois messages déposé en chaîne (réponse, puis
  réponse à la réponse) fait donc **deux fils** côté serveur. E2E-CONV-004 (weda2) voyait deux lignes « 2 messages »
  au lieu d'une ligne « 3 messages », et le rouge ressemblait à un défaut du code.
- **Consigne** : pour un fil de N messages dont le test affirme le **compte** ou l'unicité de la ligne :
  - chaque réponse répond au **premier** message ;
  - l'objet d'une réponse ne contient pas l'objet du premier message (sinon `SubjectContains` peut la prendre pour
    l'original de la suivante) ;
  - une réponse n'est déposée qu'une fois les précédentes arrivées dans la liste.

  Un parcours qui dépose en chaîne sans affirmer de compte n'est pas faux, mais son fil n'est pas celui qu'il croit.
- **Preuve** : E2E-CONV-004 rouge deux fois sur les données déposées en chaîne (deux lignes « 2 messages »), vert
  quatre fois de suite une fois les réponses rattachées au premier message.
- **Origine** : task-494 (/develop, weda2 ; consigne transmise à la voie mobile avant ses parcours)
- **Occurrences** : 1

### dernier-depose-n-est-pas-le-dernier-du-fil — L'outil de dépôt avance la date d'une réponse d'une minute
- **Piège** : une réponse déposée dans la même seconde que son original voit sa date avancée d'une minute par l'outil
  de dépôt e2e. « Le dernier message du fil » n'est donc pas forcément le dernier déposé. E2E-CONV-004 (mobile)
  cherchait la ligne du fil par l'UID de son dernier dépôt : la ligne affichait la deuxième réponse, pas la troisième,
  et le rouge ressemblait à un défaut du code.
- **Consigne** : ne jamais désigner la ligne d'un fil par l'UID du dernier dépôt. La retrouver par une donnée propre au
  passage (un expéditeur, un objet unique), puis lire **sur elle** le message qu'elle affiche.
- **Preuve** : E2E-CONV-004 (mobile) rouge sur la ligne introuvable avec l'UID du dernier dépôt, vert une fois la ligne
  retrouvée par son expéditeur. Le rouge suivant du même parcours était, lui, un vrai défaut du code (la ligne restait
  en gras au retour de la vue chat).
- **Origine** : task-494 (/develop, mobile)
- **Occurrences** : 1

### scenario-neuf-vu-vert-seul — Un scénario neuf vu vert seul, sur un banc neuf, n'a pas vu l'état que la suite lui laisse
- **Piège** : `/develop` prouve un scénario neuf en le jouant seul sur un banc `--serve-only` neuf (vert, puis rouge
  sous mutation). Le seed y est intact : des messages non lus, des fiches avec des non lus, rien de choisi. Dans la
  voie complète, le scénario passe après une centaine d'autres, qui ont tout lu, déplacé et réglé. Sur task-504, deux
  scénarios neufs étaient verts seuls et rouges aux deux essais dans la voie (voir « ancre-conditionnelle ») : le
  défaut n'a été vu qu'à `/e2e`, après Sonar et les lints, et a coûté un arrêt de chaîne.
- **Consigne** : un scénario neuf se rejoue au moins une fois **après** un parcours qui consomme les données du seed,
  dans la même commande : `--grep "E2E-MAIL-002|E2E-…"` (« tout marquer lu » passe avant, l'ordre est celui du
  fichier). Tout ce que le scénario lit sans l'avoir posé lui-même (un non lu, une ligne du seed, un réglage par
  défaut) est une hypothèse sur l'état : soit il le pose, soit il ne s'y appuie pas. À l'inverse, un scénario rejoué
  sur un banc déjà consommé peut rougir à tort (E2E-DASH-001 exige des non lus du seed) : le dire, et le rejuger sur
  un banc neuf.
- **Preuve** : task-504, reprise 2. `--grep "E2E-MAIL-002|E2E-SETTINGS-007|E2E-WEDA-004"` sur un banc neuf : 2 rouges
  avec l'ancien test (`patient-widget` introuvable), 3 verts avec le test corrigé ; mutation E1 rejouée, rouge sur
  les assertions attendues.
- **Origine** : task-504 (/e2e, puis reprise 2) ; task-537 (nuit e2e du 2026-12-16)
- **Occurrences** : 2
- **Récidive (task-537)** : E2E-BIO-008 v1 (task-467) lisait le widget des anormaux **non lus** sans poser l'état
  « non lu » : vert seul et dans le `/e2e` de sa task, rouge la nuit sur les deux clients, parce que « tout marquer lu »
  (E2E-MAIL-002 mobile, son pendant weda2) passe avant lui dans la suite complète. **Consigne précisée : un scénario
  qui lit un état « non lu » (widget des anormaux, patients avec mails non lus, compteur, filtre Non lus) le pose
  lui-même** (`OtherDevice.markUnread(uid)`, relu au serveur avant l'écran), et se prouve par
  `--grep "E2E-MAIL-002|E2E-…"`. Preuve : `--grep "E2E-MAIL-002|E2E-BIO-008"`, rouge sur la v1 (« 0 élément au lieu de
  1 », signature de la nuit) sur les deux clients, vert en v2, rouge sous mutation de `markUnread` (relecture serveur).
  Signal de lecture (règle d'or 3) : la consigne existait depuis task-504 ; le `/develop` de task-467 ne l'a pas
  appliquée.

---

### attendu-sur-seeds-en-dur — Un nombre attendu ne se calcule pas sur une liste de seeds écrite en dur
- **Piège** : E2E-BIO-002 (weda2) construisait la liste attendue des résultats en attente à partir de deux seeds nommés
  (`cr-bio-a-acquitter`, `cr-bio-hprim`). task-467 a ajouté `cr-bio-hors-echelle`, en attente lui aussi, dans la même
  boîte : la puce annonçait 3, le test en attendait 2. Vert dans la task qui l'a écrit, rouge dès qu'une autre task
  ajoute un seed. Le mobile, qui lisait la liste au serveur (`OtherDevice.pendingBiologyUids()`), restait vert.
- **Consigne** : la boîte e2e est partagée et les seeds s'y ajoutent. Un nombre attendu (puce, compteur, liste) se lit
  **au serveur** (`pendingBiologyUids()`, `inboxUnreadCount()`…), jamais sur une liste de seeds écrite dans le test.
  Un seed nommé ne sert qu'à désigner l'objet du parcours.
- **Preuve** : `--grep "E2E-MAIL-002|E2E-BIO-002"` sur weda2 : rouge en v1 (« (2) » attendu, « Bio à acquitter (3) »
  reçu), vert en v2.
- **Origine** : task-537 (nuit e2e du 2026-12-16)
- **Occurrences** : 1

---

### scenario-qui-se-rejoue-lui-meme — Un scénario en deux temps relit l'état que son premier temps a laissé
- **Piège** (task-488, /e2e) : E2E-QUOTE-002 répondait deux fois au même message. La première réponse mettait en
  copie un confrère « nouveau » ; la seconde le remettait en copie et attendait le même avis « Citation retirée ».
  Mais la première réponse l'avait fait **entrer dans l'échange** : pour la seconde, il n'était plus nouveau, et le
  produit, à raison, n'affichait rien. Rouge sur les deux clients, au même pas. Le scénario n'avait été joué ni seul
  ni en voie avant `/e2e` : le défaut a coûté un arrêt de chaîne après Sonar et les lints.
- **Consigne** : quand un scénario enchaîne deux gestes sur le même objet (deux réponses au même fil, deux
  déplacements du même message), écrire pour chaque geste ce que le précédent a changé (participants du fil, état lu,
  dossier) et donner au second ses **propres** données (une autre adresse, un autre message). Puis jouer le scénario
  neuf en `--serve-only` + `--grep` avant de rendre la main à `/develop` (voir « scenario-neuf-vu-vert-seul »).
- **Origine** : task-488 (/e2e)
- **Occurrences** : 1

---

### etat-initial-en-cache — Un scénario dont l'écran lit un cache serveur doit charger ce cache avant le geste
- **Piège** (task-532, nuit e2e du 2026-12-15) : E2E-FOLDER-005 v1 déposait trois messages, ouvrait la boîte, faisait
  « Tout marquer comme lu » et attendait la pastille à zéro. Le serveur sert l'arbre des dossiers depuis un cache de
  5 min, que l'action de dossier n'invalidait pas. Joué seul, le scénario partait souvent d'un cache froid ou
  invalidé par une passe de synchronisation : vert. Dans la suite de nuit, le cache était chaud : pastille restée à 4,
  rouge aux deux essais. Le test ne fixait pas l'état dont dépendait son verdict.
- **Consigne** : quand l'écran lit une donnée que le serveur met en cache (arbre des dossiers, compteurs, liste d'un
  dossier), le scénario **charge ce cache et l'affiche avant le geste**, et l'affirme : relire du serveur la valeur
  de départ (`?refresh=true`, qui repose aussi le cache), ouvrir l'écran, attendre que l'écran l'affiche, puis
  seulement agir. Le verdict lit ensuite l'écran **sans recharger la page**.
- **Preuve** : E2E-FOLDER-005 v2, voie Angular jouée seule sur un banc `--serve-only` neuf, invalidation retirée du
  serveur par mutation : rouge sur « la pastille tombe à zéro sans recharger la page » (pastille restée à 7) ; vert
  sur le correctif. Voir le `## Develop log` de task-532.
- **Origine** : task-532 (nuit e2e du 2026-12-15)
- **Occurrences** : 1

### etat-manuel-ne-prouve-pas-la-regle — Un état obtenu par un geste manuel ne prouve pas la règle automatique
- **Piège** : E2E-DETAIL-004 v3 (weda2) affirmait « sur un écran de portable, le panneau part en rail » sur un
  message où le praticien venait de masquer le panneau à la main. Le choix manuel prime sur la règle de largeur : le
  rail était là quelle que soit la règle. Le défaut que la règle corrigeait (panneau resté superposé quand la lecture
  devient étroite, B1 de la revue anticipée) passait le test vert.
- **Consigne** : un test qui prouve une règle automatique (ouverture, repli, tri, filtre par défaut) part d'un état
  que **seule cette règle** a produit : pas de geste manuel sur le même objet avant l'assertion. La prémisse (« le
  panneau est ouvert par la règle ») s'affirme d'abord, puis le changement qui déclenche la règle, puis l'effet.
- **Preuve** : `widthChanged` neutralisé (`widthChanged && Date.now() < 0`, mutation qui compile, relue dans le bundle
  servi) fait tomber l'étape 3 de DETAIL-004 sur « lecture étroite sur le même message : le panneau part en rail » ;
  restauré et servi, vert.
- **Origine** : task-542 (/review --code, passage 2)
- **Occurrences** : 1

### filtre-has-relatif — Un `filter({ has })` cherche son locator à l'intérieur de l'élément filtré
- **Piège** : `view.locator('.biology__section').filter({ has: potassium })`, où `potassium` est lui-même tiré de
  `view` (`view.locator(…).filter({ hasText: 'Potassium' })`), ne trouve rien. Playwright évalue le locator de `has`
  **relativement** à chaque élément candidat : sa chaîne commence par le sélecteur de `view`, un ancêtre, qui n'existe
  pas sous la section. L'erreur est un « element(s) not found » sur l'assertion suivante, pas sur le filtre.
- **Consigne** : dans `has`, ne passer qu'un locator sans ancêtre (`page.getByTestId(…)`, `page.locator('css')`), ou
  filtrer par `hasText`. Jamais un locator déjà construit depuis un conteneur de l'écran.
- **Preuve** : E2E-BIO-011 (task-543, reprise 1) rouge sur « la section du potassium est dépliée », élément introuvable,
  sous mutation comme sans elle ; vert avec `filter({ hasText: 'Potassium' })`.
- **Origine** : task-543 (reprise 1, preuve par mutation de B1)
- **Occurrences** : 1

### menu-decale-apres-ouverture — Le bouton peut bouger pendant que son menu reste ouvert

- **Piège** : vérifier les coordonnées à l’ouverture laisse passer un menu figé au clic. Un bandeau
  tardif déplace le bouton, et le menu peut le masquer ou sortir de la fenêtre.
- **Consigne** : retenir la réponse qui déclenche le bandeau, ouvrir le menu, puis libérer la réponse.
  Vérifier que le bouton a bougé, que la carte le suit, reste entièrement visible dans une fenêtre
  basse et permet d’atteindre sa dernière action par défilement interne.
- **Preuve** : E2E-MAILBOX-008 rouge sur le décalage de 41 px après la réponse 503 des dossiers.
  À 400 px de haut, retirer le bloc CSS @supports du premier correctif ne laissait que 75,39 % de la
  carte visible. Les deux contrôles passent après correction.
- **Origine** : task-552 (revue, B1 et B2)
- **Occurrences** : 1

### taille-annoncee-estimee — La taille d'une pièce jointe n'est pas la preuve de son contenu
- **Portée** : tout test e2e qui vérifie une pièce reçue
- **Piège** : api-mail annonce une taille **estimée** depuis les octets encodés tant que le message n'est pas
  analysé, puis la taille réelle. La même pièce de 40 octets est lue 40 ou 51 : une égalité de tailles est verte ou
  rouge selon l'instant de la lecture.
- **Consigne** : comparer le **contenu** téléchargé (`OtherDevice.attachmentContent`), jamais `size`. Un scénario neuf
  se rejoue avec `--repeat-each` : le défaut n'est apparu qu'au second passage.
- **Preuve** : E2E-DETAIL-010, rouge 1 fois sur 2 avec `attachmentSizes`, vert 4 fois sur 4 avec le contenu.
- **Origine** : task-606 (vu par `/develop`, avant commit)
- **Occurrences** : 1

### ligne-qui-bouge-pendant-le-glisser — Une ligne fraîche raccourcit quand son enrichissement finit
- **Piège** : dans weda2, un message tout juste déposé porte des barres d'attente (`.placeholder-bar`). Quand son
  enrichissement finit, la ligne raccourcit et la liste remonte. `dragTo` calcule le point, puis presse : si la
  liste remonte entre les deux, le navigateur glisse la ligne **du dessous**, et un autre message est supprimé.
  Playwright ne le voit pas : la ligne était « visible et stable » au moment du calcul.
- **Consigne** : avant un `dragTo` depuis la liste, attendre, pour chaque message déposé par le test, que sa ligne
  soit visible, puis `toHaveCount(0)` sur sa `.placeholder-bar` (vert à vide si la ligne manque). Affirmer ensuite que la requête émise vise l'UID glissé : sinon l'échec se lit loin de
  sa cause (« le message est toujours dans la boîte »).
- **Preuve** : trace du 1er essai rouge de E2E-FOLDER-010 (task-615) : ligne de l'UID 21 visée, barres disparues
  dans les 130 ms du geste, `DELETE …/emails/19` émis.
  Course rare (8 verts sur 8 sans l'attente) : la provoquer en retenant `**/emails/enrich/sync` par `page.route` +
  `route.fallback()` jusqu'au geste (`continue()` saute le relais du banc). Sans l'attente 2 rouges sur 2, avec 2 verts.
- **Origine** : task-615 (/e2e)
- **Occurrences** : 1

### ligne-completee-par-le-temps-reel — Un enrichissement en direct peut remplir la ligne que la liste a servie incomplète
- **Piège** : E2E-TAG-002 v3 (mobile) lisait « À rattacher (1) » sur la ligne de la vue « Biologie » et restait **vert**
  sur le code fautif. La boîte, ouverte juste avant, avait fait partir un enrichissement ; son évènement, reçu une fois la
  vue ouverte, complétait la ligne que la vue avait servie à zéro. Le médecin, lui, voit la ligne muette dès qu'aucun
  évènement n'arrive.
- **Consigne** : pour prouver qu'une liste sert une indication, relire **cette liste seule** (changer son filtre), affirmer
  le champ dans **sa réponse**, puis la ligne. Une ligne juste ne dit pas de quelle source elle vient.
- **Preuve** : vert à tort sur l'ancien api-mail avec la seule ligne, rouge avec la réponse relue.
- **Origine** : task-620 (preuve rouge de /develop, 2026-12-26)
- **Occurrences** : 1

## Registre des flaky

*(tenu par `/e2e` : une ligne par test vert au second essai ; troisième occurrence du même test →
task de stabilisation proposée)*

| Test | Client | Occurrences | Dernière task | Cause connue |
|---|---|---|---|---|
| dossiers — supprimer un message non lu puis revenir : la pastille suit le serveur (E2E-FOLDER-010) | angular | 1 | task-615 | **établie et corrigée dans la task** — test neuf : la liste remontait pendant le glisser (consigne `ligne-qui-bouge-pendant-le-glisser`) |
| tableau de bord — « dont N en retard » et « Non affectées » (E2E-DASH-002) | angular | 3 | task-499 (×3) | **test neuf, instable dès sa création → task de stabilisation à proposer.** 1er essai rouge à `waitForWorkCounters` : « Non affectées » +1 au lieu de +2 (17/18), « en retard » +1 vu ; au 3e run, après `stableWorkCounters` et `waitForDepositsCounted` (les deux dépôts vus dans les listes filtrées) : un autre message de la boîte partagée quitte « non affecté » pendant le parcours. Piste : affirmer l'appartenance des deux dépôts aux listes comptées plutôt qu'un delta global, ou isoler la boîte du scénario. Mobile : vert sans flaky au run final |
| dossiers — naviguer vers Archive et Corbeille (E2E-FOLDER-001) | angular | 1 | task-347 | à établir — 1er essai : « le dossier INBOX est ouvert » (titre de liste absent au retour vers INBOX) |
| dossiers — traiter en laissant la biologie à acquitter (E2E-FOLDER-006) | angular | 1 | task-532 (nuit e2e du 2026-12-15) | nuit du 2026-12-15 : 1er essai `socket hang up` sur `GET /api/v1/mail/folders/INBOX/emails/{uid}`, vert au 2e (relevé par task-537). À établir, **mais ce n'est pas la cause d'E2E-FOLDER-005** : le compteur « À traiter » est posé hors du cache de l'arbre des dossiers (`ApplyWorkCountsAsync`, après le cache), et le scénario n'affirme aucune pastille (toast puis états relus du serveur). Prouvé par `FolderTree_AfterMarkHandled_ShowsTheServerCountersWithoutRefresh` sous mutation : seul `unreadCount` restait périmé, `toHandleCount` identique avec ou sans cache. Traces de la nuit restées sur forge-1 ; vert seul et après E2E-MAIL-002 sur forge-2 (task-532). Non durci, non monté de version |
| inbox — filtres Non lus / Lus / Tous et recherche (E2E-INBOX-001) | angular | 3 | task-398, task-397, task-343 | **3ᵉ occurrence → task de stabilisation à ouvrir.** task-398 (2026-10-26) : 1er essai `page.waitForURL` en dépassement (60 s), vert au 2e ; la task ne touche ni les filtres ni la recherche de la boîte propre. à établir — vert au 2e essai. task-397 (2026-10-25) : vert au 2e essai, task backend seule qui ne touche ni les filtres ni la recherche de la BAL propre |
| recherche — requête et recherche avancée (E2E-SEARCH-001) | angular | 19 | task-459, task-465 (×2), task-453, task-402, task-399, task-375, task-378 | à établir — task-459 (2026-11-13) : vert au 2e essai, task qui ne touche pas la recherche. task-465 (2026-11-12) : vert au 2e essai (« composer ses critères puis lancer la recherche »), task backend qui ne touche pas la recherche. task-453 (2026-11-12) : vert au 2e essai, task qui ne touche pas la recherche. task-402 (2026-10-28) : vert au 2e essai, task qui ne touche pas la recherche. task-399 (2026-10-26) : vert au 2e essai sur deux passages (1er essai `route.fetch: Test ended`), task qui ne touche pas la recherche. task-375 (2026-10-25) : vert au 2e essai, task qui ne touche pas la recherche. task-378 (2026-10-25) : vert au 2e essai aux trois passages de la voie, task qui ne touche pas la recherche. Vert au 2e essai sur cinq runs de suite de task-376 et le run de task-373 (dont le run après sync develop du 2026-10-23) (task qui ne touche pas la recherche). **Troisième occurrence → task de stabilisation à ouvrir.** Piste : prédicat de réponse (cf. « predicat-de-reponse », déjà relevé sur ce test en task-348) |
| messagerie — changer de boîte depuis l’écran mail, embarqué (E2E-MAILBOX-001) | angular | 1 | task-376 | à établir — vert au 2e essai (reprise de task-376), task qui ne touche pas la bascule de boîte |
| détail — bascule texte brut / HTML (E2E-DETAIL-002) | mobile | 2 | task-338 | à établir — 1er essai : « mail sans corps affichable » (`mail-body-empty` reste affiché, le corps seedé n'apparaît pas dans les 15 s). Sur task-192 : rouge aux 2 essais d'un premier run, flaky au run suivant (3 échecs sur 4 essais) ; vert au 1er essai sur `develop` (1 run). Piste : course entre l'état « Aucun contenu » affiché pendant le chargement et le corps enrichi. Récidive sur task-338 (rouge au 1er essai, vert au 2e), task qui ne touche pas la lecture d'un message : le soupçon porté sur task-192 est levé, l'instabilité est propre au test |
| contacts — créer un contact à deux adresses, le modifier, le supprimer (E2E-CONTACT-002) | angular | 1 | task-409 | à établir — task-409 (2026-10-29) : 1er essai `response.json: Protocol error (Network.getResponseBody): No data found` sur la réponse lue par le test (`functional.e2e.ts:2835`), vert au 2e ; la task ne touche pas le carnet. Piste : corps de réponse relu après que le navigateur l'a libéré (lire le corps dans le prédicat, cf. « predicat-de-reponse ») |
| rédaction — écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut (E2E-COMPOSE-004) | angular | 1 | task-420 | à établir — task-420 (2026-11-02) : vert au 2e essai ; la task ne touche ni la rédaction ni le carnet (codes d'erreur côté api-mail) |
| rédaction — envoyer, recevoir, lire, supprimer (E2E-COMPOSE-001) | angular | 15 | task-588, task-591 | **15ᵉ occurrence, stabilisation à ouvrir.** task-588, rejeu après synchronisation (2026-12-22, forge-3) : même délai de 15 s au clic sur `delete-mail-btn`, vert au 2e essai. task-589 (2026-12-22, forge-4, voies concurrentes) : même délai de 15 s au clic sur `delete-mail-btn`, vert au 2e essai ; la task ne touche qu'api-mail (libération du verrou de lecture). task-588 (2026-12-22, forge-3, voies concurrentes) : même délai de 15 s au clic sur `delete-mail-btn`, vert au 2e essai ; la task ne touche qu'api-mail (motif de refus d'une boîte détachée). task-591 (2026-12-22, forge-5, voies concurrentes) : même délai de 15 s au clic sur `delete-mail-btn` dans `moreAction` (weda.ts:286), vert au 2e essai ; la task ne touche ni la rédaction ni la suppression. task-582 (2026-12-21, forge-3) — même délai de 15 s au clic sur `delete-mail-btn` dans `moreAction` (weda.ts:286), vert au deuxième essai. **10ᵉ occurrence, task de stabilisation à ouvrir.** task-566 (2026-12-20, forge-4, socle simultané) — délai de 15 s dépassé au clic sur `delete-mail-btn` dans `moreAction` (weda.ts:286), vert au 2e essai. task-449 (2026-11-12) : vert au 2e essai ; la task touche la barre de recherche (suggestions), ni la rédaction ni la lecture. **9ᵉ occurrence, task de stabilisation toujours à ouvrir.** task-421 (2026-11-02) : vert au 2e essai ; la task touche l'affichage des erreurs de la rédaction (ligne de référence sous un échec), pas le parcours d'envoi réussi ni la lecture. **Flaky récurrent, 8ᵉ occurrence → task de stabilisation à ouvrir.** task-408 (2026-10-29) : 1er essai, même signature (`delete-mail-btn` en dépassement, 15 s), vert au 2e ; la task touche le formulaire de rattachement et la source de l'annuaire, ni la rédaction ni la lecture. task-379 (2026-10-22) : 1er essai, même signature (`delete-mail-btn` en dépassement, 15 s), vert au 2e ; la task touche les suggestions de la rédaction, pas la lecture ni le menu « Plus d’actions ». **Récidive après le correctif de task-370** (task-384, 2026-10-20) : 1er essai, même signature `locator.click` en dépassement (15 s) sur `delete-mail-btn`, vert au 2e, sur la branche `feature/nova-mss-weda-integration` (report sur `next`) et une task qui ne touche ni la rédaction ni la lecture. **Flaky récurrent → task de stabilisation à ouvrir.** **établie et corrigée (task-370, 2026-10-14)** : bug produit, pas un flaky — `mail-detail.loadContent` refermait le menu « Plus d’actions » (et l’aperçu de pièce jointe) sur l’enrichissement temps réel du **même** mail, qui arrive juste après l’ouverture d’un mail tout juste reçu. Flaky au /e2e de task-370, rouge aux deux essais au rejeu de task-383, vert après correctif (test unitaire rouge d’abord). Historique : vert au 2e essai, sur le run vert de task-364 (plafond Dovecot du banc relevé à 1000 juste avant). task-340, 1er essai : `locator.click` en dépassement (15 s) sur `delete-mail-btn` du menu « Plus d’actions » (`moreAction`, `weda.ts:278`) |
| temps réel — un compte rendu arrive, notifié et affiché sans rechargement (E2E-LIVE-001) | angular | 7 | task-459, task-465 (×2), task-453, task-417, task-383 | à établir — **3ᵉ occurrence → flaky récurrent, task de stabilisation à ouvrir** (task-459, 2026-11-13 : vert au 2e essai, task qui ne touche ni le temps réel ni la boîte de réception ; task-465, 2026-11-12 : vert au 2e essai, task backend qui ne touche ni le temps réel ni la boîte de réception ; task-453, 2026-11-12 : vert au 2e essai, task qui ne touche ni le temps réel ni la boîte de réception). task-417 (2026-10-30) : vert au 2e essai, task qui ne touche ni le temps réel ni la boîte de réception. vert au 2e essai (rejeu après merge de task-374 et mise à jour NuGet) |
| assistant — résumé initial puis deux questions de suite (E2E-AI-001) | angular | 3 | task-417, task-352 | **3ᵉ occurrence → task de stabilisation à ouvrir.** task-417 (2026-10-30) : vert au 2e essai, task qui ne touche pas l'assistant de weda2. task-338, 1er essai : `locator.click` en dépassement (15 s), puis `page.waitForResponse: Test ended`. task-352, 1er essai : `response.json: Protocol error (Network.getResponseBody): No data found for resource` (le corps de la réponse attendue n'est plus lisible par le navigateur quand le test le lit). Vert au 2e essai les deux fois. Voie Angular sur `feature/nova-rewriting-mss`. Piste : lire le corps par `waitForResponse` puis `await response.json()` sans délai, ou relire la conversation au serveur plutôt que dans la réponse |

| biologie — la puce montre tous les résultats en attente, sur toutes les pages (E2E-BIO-002) | angular | 3 | task-537, task-377 | task-537 (2026-12-16, forge-1, /e2e, voies concurrentes, v2) : 1er essai `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/INBOX` par le proxy du serveur de dev weda2 (port 4200), dans `OtherDevice.folderUids`, pendant la préparation et avant toute assertion ; vert au 2e. Signature du proxy en montage commun (E2E-BIO-001, E2E-SEARCH-008, E2E-FOLDER-005, E2E-ATTACH-002/003), **pas** le défaut corrigé en task-377 ni la v2 de task-537 — **3ᵉ occurrence : flaky récurrent, la task d'outillage (voies l'une après l'autre, ou `OtherDevice` direct sur api-mail) reste à ouvrir**. **établie, défaut du test** (task-377, 2026-10-28) : 1er essai `response.json: Protocol error (Network.getResponseBody): No data found for resource` sur la page des résultats en attente, vert au 2e, sur deux voies de suite. Le total est désormais relu côté serveur (`OtherDevice.pendingBiologyTotal()`), voir `corps-de-reponse-libere` |
| patients — la vue « Mails du patient » reste ouverte, pages servies (E2E-PATIENT-004) | angular | 2 | task-417, task-404 | à établir — task-417 (2026-10-30) : vert au 2e essai, task qui ne touche pas cette vue. 1er essai : `response.json: Protocol error (Network.getResponseBody): No data found for resource` (`functional.e2e.ts:251`), vert au 2e. La task ne touche pas la vue patients. Même signature que E2E-AI-001, E2E-SETTINGS-003 et E2E-BIO-002 : corps de réponse déjà libéré, voir `corps-de-reponse-libere` |
| rédaction — écrire à l'adresse choisie d'un contact à plusieurs adresses (E2E-COMPOSE-004) | angular | 1 | task-404 | à établir — 1er essai : même signature `response.json … No data found for resource` à la création du contact (`functional.e2e.ts:2828`), vert au 2e. La task touche la rédaction (placeholders `Sender…`), pas les suggestions de destinataires. Cinq tests portent maintenant cette signature : la lecture du corps après `waitForResponse` mérite une correction transverse |
| paramètres — version du serveur de messagerie (E2E-SETTINGS-003) | angular | 3 | nuit e2e du 2026-12-16, task-407 | **récidive après « corrigé »** (nuit du 2026-12-16, forge-1, voies jouées l'une après l'autre) : vert au 2e essai, signature nouvelle `apiRequestContext.get: socket hang up` sur `GET /api/v1/build-info` (la relecture serveur de task-407), et non plus le corps libéré. Récidive notée, non durcie (task-537). Avant : rouge aux deux essais, même signature ; la version se relit désormais au serveur (`OtherDevice.serverVersion()`), voir `corps-de-reponse-libere`. Historique : task-388, 1er essai : `response.json: Protocol error (Network.getResponseBody): No data found for resource` (corps de la réponse attendue déjà libéré par le navigateur), vert au 2e. Même signature que E2E-AI-001 (angular) : même piste, lire le corps aussitôt après `waitForResponse` ou relire la valeur au serveur |
| détail — Répondre et Transférer, pièces homonymes (E2E-DETAIL-001 v3) | mobile | 2 | task-388 | à établir — **3 échecs sur 4 essais** sur deux runs de task-388 (2026-10-23), task qui ne touche ni la lecture, ni le transfert, ni l'envoi ; vert le matin même sur task-386, et vert côté Angular sur le même backend. Run 1 : rouge aux deux essais (1er : « le transfert arrive », `functional.spec.ts:594` ; 2e : « le message à pièces homonymes est dans la boîte », `:574`) — porte rouge ; relance de la voie entière : même signature `:574` au 1er essai (2,8 min), vert au 2e (35 s). Toujours l'arrivée d'un message dans la liste, jamais le transfert lui-même. **Établie le 2026-10-24 (task-388), ce n'est pas un flaky** : les deux messages de l'étape 3 portent des CDA, et leur ligne prend le titre du document dès l'analyse. `waitForSubject` les cherchait par leur objet. Le transfert était parti vers `praticien@e2e.test` (corps `sendmail` dans la trace), puis arrivé sous « Lettre de liaison… » (dernière image du screencast). Corrigé : désignation par uid relu côté serveur, voir `ligne-de-cda` |
| rédaction — corriger l'orthographe, appliquer, envoyer (E2E-COMPOSE-002) | angular | 6 | task-357 | task-355 : même signature au 1er essai (« le transfert porte la citation d'origine », `live-ai.e2e.ts:231`), vert au 2e, sur une task qui ne touche ni la rédaction ni Angular. **établie, ce n'est pas un flaky** : « Transférer » cliqué avant le chargement du contenu → transfert sans le message d'origine (`initializeFromPrefill` ne cite que `if (prefill.content)`). Reproduit 1/5 au premier passage à froid. Bug produit, voir Trous du filet (task-350). task-353 : de nouveau au 1er essai sur deux passages ; au 2e essai d'un passage, **incident de banc distinct** : rafale de connexions IMAP coupées à l'authentification (10053/10054, Seq 12:20:29 UTC), `enrich/sync` puis contenu en 503 → « Aucun contenu ». Piste : `mail_max_userip_connections` (10, défaut Dovecot du banc) atteint par des requêtes simultanées du même praticien task-356 : **rouge aux deux essais**, la porte bloque (1er essai, même signature `live-ai.e2e.ts:231` ; 2e essai, « le dossier INBOX est ouvert » introuvable, `support/weda.ts:78` — signature de l'incident de banc de task-353). Sur une task qui ne touche ni la rédaction ni le parcours. Sortie : quarantaine humaine citant task-350, ou task-350 corrigée d'abord 2e run de task-356 : de nouveau rouge aux deux essais (2e essai : page connectée, « Le dossier n'a pas pu être chargé », donc incident de banc et non authentification). **Mis en quarantaine par l'humain le 2026-10-09 (task-350)** task-357 : en quarantaine, vert au 2e essai (même signature au 1er essai) |
| BAL déléguée — la délégation retirée ramène à sa propre réception (E2E-DELEG-004) | mobile | 3 | task-399, task-398 | **Close, sans objet depuis le 2026-10-28** : le scénario a quitté le catalogue avec l'espace `shared/` (task-401), et la règle 14 a été réécrite (EPIC E020). Historique gardé ci-après. **3ᵉ occurrence → task de stabilisation à ouvrir** (task-399, 2026-10-26) : même signature que la 2ᵉ, avis « plus déléguée » attendu 180 s, vert au 2e essai. **2ᵉ occurrence (après la tranche 9), signature différente** : pendant 180 s, le sous-dossier délégué répond `FOLDER_NOT_FOUND` alors que la liste et la racine sont encore servies. C'est la fenêtre de révocation de task-397 (décision 9) : le client ne peut pas distinguer un sous-dossier supprimé d'une délégation retirée, et affiche « Ce dossier n'existe plus ». Le parcours reclique le sous-dossier, toujours listé, et ne retente jamais la racine. **Sortie : requalifier côté API** (sur un 404 délégué, revérifier la racine sur une session renouvelée) — task de suivi à rédiger par l'humain. 1ʳᵉ occurrence, **défaut produit corrigé par la tranche 9** (convention `retrait-sur-liste-perimee`) — 1er essai : « la BAL retirée a quitté la section » rouge (l'entrée déléguée encore là 15 s après l'avis « plus déléguée »), vert au 2e. Juste après `--revoke`, la liste des dossiers relue sur le serveur (`getFolders(true)`) peut encore porter la racine `shared/<délégante>` : la session IMAP mutualisée d'api-mail garde un instant l'ancienne vue. Écart produit (l'avis dit « retirée », la section la montre encore), même cause que l'écart d'altitude noté au `## Develop log` de task-398 (requalification côté API). Sorties : retirer côté client, en mémoire, la BAL qu'on vient de déclarer retirée, ou relister côté API sur une session fraîche. |
| **voie Angular entière — le backend e2e s’arrête en cours de voie** (1er touché : E2E-WEDA-003, puis les 14 tests suivants) | angular | 1 | task-416 | à établir — task-416 (2026-10-30), 1er run : `GET /api/v1/mail/folders/INBOX` → HTTP 500 sur E2E-WEDA-003, puis le proxy vite journalise `read ECONNRESET` puis `ECONNREFUSED 127.0.0.1:5052` à 17:15:47, et `nx serve` de weda2 s’arrête à son tour : 15 rouges en `ECONNREFUSED ::1:4200`. Le processus api-mail du backend s’est arrêté **sans aucune trace** (dernier événement Seq à 16:15:45 UTC, ni exception ni arrêt d’hôte). La porte n’en voit qu’un « rouge » (code 1), pas une panne d’outillage (code 2). Rejeu de la voie seule : 65 verts, parité verte ; la task ne change qu’une constante de route du proxy PSC, que le backend e2e n’appelle pas (contournement de test). Piste : un arrêt du processus api-mail à surveiller (mémoire, arrêt de l’AppHost) ; un second cas → instrumenter le code de sortie du processus dans l’orchestrateur |
| session — après la déconnexion, la personne suivante n’arrive jamais dans la boîte de la précédente (E2E-SESSION-004) | angular | 4 | task-522, task-459, task-453, task-412 | task-522 (2026-12-12, forge-1, voies concurrentes) : vert au 2e essai, task d'outillage (lock file de l'AppHost) qui ne touche ni la session ni la déconnexion. **3ᵉ occurrence → flaky récurrent, task de stabilisation à ouvrir** (task-459, 2026-11-13 : vert au 2e essai, task qui ne touche ni la session ni la déconnexion). **Récidive** task-453 (2026-11-12, 2ᵉ passage de /e2e) : vert au 2e essai, task qui ne touche ni la session ni la déconnexion — le correctif du test (task-412) ne suffit pas, à rétablir. **établie, défaut du test, corrigé** (task-412, 2026-10-30) : 1er essai, « la seconde personne est connectée » en dépassement (60 s). Le test ne guettait que `/auth/token`, alors que weda2 peut reprendre la session du proxy par `/session/token`. Corrigé : les deux chemins, et le bouton de déconnexion attendu visible ; 5/5 verts en `--repeat-each=5` |
| patients — rattacher à la main un document sans INS à une fiche cherchée par son nom (E2E-PATIENT-002) | angular | 1 | task-522 | à établir — task-522 (2026-12-12, forge-1, voies concurrentes) : vert au 2e essai, task d'outillage qui ne touche pas les patients. Déjà relevé flaky par task-519 sur forge-1 (rejoué seul : vert) |
| paramètres — « Icône classique » pour la liste, retenue après rechargement, puis retour à l’anneau (E2E-SETTINGS-005) | angular | 1 | task-522 | à établir — task-522 (2026-12-12, forge-1, voies concurrentes) : vert au 2e essai, task d'outillage qui ne touche pas les paramètres |
| recherche — un nom de patient sans accent, puis les messages partiels (E2E-SEARCH-004) | angular | 5 | task-501, task-500, task-495 (×2), task-489 | **5ᵉ occurrence → task de stabilisation à ouvrir (toujours pas ouverte).** task-501 (2026-11-29) : vert au 2e essai, même signature `lecture du dossier INBOX : HTTP 500` (`OtherDevice.folderUids`) ; la task ne touche pas la recherche. task-500 (2026-11-27) : vert au 2e essai, même signature `lecture du dossier INBOX : HTTP 500` ; la task ne touche pas la recherche. task-495 (2026-11-26) : vert au 2e essai aux deux passages de la voie, même signature `lecture du dossier INBOX : HTTP 500` (`e2e-backend.ts:430`) ; la task ne touche pas la recherche. Piste : un 500 transitoire d'api-mail sur `GET …/folders/INBOX` lu par `OtherDevice` juste après le seed, à lire dans le journal d'api-mail du run (`traceId`). task-489 (2026-11-19) : 1er essai `lecture du dossier INBOX : HTTP 500` en 251 ms (`OtherDevice.folderUids`, `e2e-backend.ts:423`), vert au 2e. La task ne touche que l'outillage de l'AppHost. Même signature que la ligne « backend e2e s'arrête » de task-416 (`GET …/folders/INBOX` → 500) : si elle revient, lire le journal d'api-mail du run (`traceId` du 500) |
| biologie — acquitter un compte rendu (E2E-BIO-001 v4) | angular | 2 | task-467 (×2) | à établir — task-467 (2026-12-15, /e2e après la reprise 4, voies concurrentes) : même signature `socket hang up` (`OtherDevice.mailBySubject` → `folderUids`, `e2e-backend.ts:545`), vert au 2e. task-467 (2026-12-14, forge-1, voies concurrentes) : 1er essai, `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/INBOX` par le proxy du serveur de dev weda2 (port 4200), vert au 2e. Même signature que celle qui a fait jouer la nuit en voies séparées (CLAUDE.md, « e2e de nuit ») : coupure du proxy en montage commun, pas le parcours |
| recherche — restreindre à un patient et à ses biologies anormales (E2E-SEARCH-008 v2) | angular | 3 | task-467 (×3) | à établir — **3ᵉ occurrence, et rouge aux deux essais : la coupure du proxy weda2 en montage commun ne se rattrape plus par le second essai.** task-467 (2026-12-15, /e2e après la reprise 4) : rouge aux deux essais, `socket hang up` sur `GET /api/v1/mail/folders/INBOX` (`OtherDevice.mailBySubject`, `e2e-backend.ts:545`, avant toute assertion du parcours). Rejeu par `lane_cache.py` : voie mobile réutilisée, voie Angular jouée seule, 6/6 verts, porte 0. task-467 (2026-12-15, /develop reprise 4) : même rouge aux deux essais en voies concurrentes, vert seul. **Piste, task d'outillage à ouvrir** : jouer les voies l'une après l'autre (comme la nuit), ou faire passer `OtherDevice` directement par api-mail plutôt que par le proxy de dev (port 4200). task-467 (2026-12-14, forge-1, voies concurrentes) : 1er essai, `socket hang up` sur un `GET /api/v1/mail/folders/INBOX/emails/…` par le proxy weda2 (port 4200), vert au 2e. Même cause probable que la ligne E2E-BIO-001 du même run |
| dossiers — lire la Réception entière et annuler (E2E-FOLDER-005 v2) | angular | 1 | task-532 | à établir — task-532 (2026-12-15, forge-2, /e2e, voies concurrentes) : 1er essai, `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/INBOX/emails/{uid}` par le proxy du serveur de dev weda2 (port 4200), dans `OtherDevice.mailByUid` (`e2e-backend.ts:1585`), pendant la préparation et avant toute assertion de la pastille ; vert au 2e. Même signature que les lignes E2E-BIO-001 et E2E-SEARCH-008 : coupure du proxy en montage commun, pas le parcours. Vert seul trois fois sur les bancs `--serve-only` de la task |
| pièces jointes — lire le fichier HPRIM joint à un message (E2E-ATTACH-002 v1) | angular | 1 | task-535 | à établir — task-535 (2026-12-16, forge-2, /e2e, voies concurrentes) : **rouge aux deux essais**, `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/INBOX` par le proxy du serveur de dev weda2 (port 4200), dans `OtherDevice.mailBySubject`, avant toute assertion du parcours. Rejeu par `lane_cache.py` : voie mobile réutilisée, voie Angular jouée seule, 3/3 verts, porte 0. Même signature que E2E-SEARCH-008, E2E-BIO-001 et E2E-FOLDER-005 : **4ᵉ scénario touché**, la task d'outillage (voies l'une après l'autre, ou `OtherDevice` direct sur api-mail) reste à ouvrir |
| pièces jointes — le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas (E2E-ATTACH-003 v1) | angular | 1 | task-470 | à établir — task-470 (2026-12-16, forge-3, /e2e après la reprise 8, voies concurrentes) : 1er essai, `apiRequestContext.post: socket hang up` sur `POST /api/v1/mail/folders/INBOX/emails/enrich/sync` par le proxy du serveur de dev weda2 (port 4200), pendant la préparation et avant toute assertion du parcours ; vert au 2e. Même signature que E2E-BIO-001, E2E-SEARCH-008, E2E-FOLDER-005 et E2E-ATTACH-002 : **5ᵉ scénario touché**, la task d'outillage (voies l'une après l'autre, ou `OtherDevice` direct sur api-mail) reste à ouvrir |
| dossiers — vider définitivement la Corbeille (E2E-FOLDER-007) | angular | 1 | nuit e2e du 2026-12-16 (relevé par task-537) | à établir — forge-1, voies jouées l'une après l'autre : 1er essai `apiRequestContext.get: socket hang up` sur `GET /api/v1/mail/folders/Trash`, vert au 2e. La coupure du proxy weda2 se voit donc aussi hors montage commun |
| paramètres — la légende des anneaux cite les seuils de la boîte (E2E-SETTINGS-006) | angular | 1 | nuit e2e du 2026-12-15 (relevé par task-537) | à établir — 1er essai `apiRequestContext.get: socket hang up` sur `GET /api/v1/Settings/getsettings`, vert au 2e |
| conversation — un fil engagé s'ouvre en vue chat (E2E-CONV-003) | mobile | 1 | task-489 | voie jouée par `/develop` (preuve DOD), pas par `/e2e` : « les deux messages forment un fil » non vu en 90 s au 1er essai, vert au 2e, sur le test qui porte le correctif de task-487. Suivi dans l'entrée `fil-depose-a-la-seconde` (3 occurrences) |
| détail — une information, un emplacement (E2E-DETAIL-004 v4) | angular | 1 | task-542 | à établir — task-542 (2026-12-18, forge-1, /e2e après la reprise 3 de la recette, voies concurrentes) : 1er essai `apiRequestContext.put: socket hang up` sur `PUT /api/v1/mail/folders/INBOX/emails/{uid}/status/handled` par le proxy du serveur de dev weda2 (port 4200), appel de préparation d'`OtherDevice`, vert au 2e. Même signature que E2E-BIO-001, E2E-SEARCH-008, E2E-FOLDER-005, E2E-ATTACH-002/003 : **6ᵉ scénario touché**, la task d'outillage (voies l'une après l'autre, ou `OtherDevice` direct sur api-mail) reste à ouvrir |
| boîte de réception — navigation au clavier (E2E-INBOX-002 v1) | angular | 1 | task-556 | 20 décembre 2026, forge-1. Deux coupures « socket hang up » à la lecture des réglages dans OtherDevice.userSettings via 4200, avant la première action clavier, en montage commun. Après synchronisation sans changement du harnais, voie seule verte dès le premier essai, mobile réutilisé. Origine exacte à établir dans task-574. |

## Quarantaines

*(posées par l'humain seul ; listées par `/e2e` à chaque run ; signalées au-delà de 14 jours)*

| Test | Client | Task de correction | Posée le |
|---|---|---|---|
| rédaction — corriger l'orthographe, appliquer, envoyer (E2E-COMPOSE-002), `Client/Angular/front/e2e/mss-e2e/specs/live-ai.e2e.ts` | angular | task-350 | 2026-10-09 (choix de l'humain, `questions/task-356.md` ; rouge aux deux essais sur deux runs de task-356). task-506 (2026-12-10) : **62 jours**, verte, task-350 archivée → **à retirer**, signalé en tête du `## E2E log`. task-519 (2026-12-11) : **63 jours**, verte, toujours à retirer. Au 21 décembre 2026 (task-580), **73 jours**, toujours présente hors socle, retrait réservé à l’humain. |

### deux-saisies-memes-attendus — La seconde saisie se vérifie sur la liste de la première
- **Piège** : un test tape deux textes de suite dans un champ à suggestions, avec les mêmes attendus. La liste du premier texte reste
  affichée pendant la frappe et la requête du second : les attendus sont déjà vrais, et le second texte n'est jamais vérifié.
- **Consigne** : entre les deux, taper un texte que rien ne porte et attendre que la liste se vide. Une boucle `for` sur des textes est le
  signe à chercher.
- **Preuve** : E2E-CONTACT-006 v1. Réponse vide simulée pour le seul second texte : rouge sur les deux clients.
- **Origine** : task-637 (revue anticipée B2)
- **Occurrences** : 1

## Trous du filet

*(un bug visible du médecin que `/e2e` n'a pas attrapé ; la task de correction ajoute le
scénario qui l'aurait attrapé, prouvé rouge sur le bug)*

| Bug | Trouvé par | Scénario ajouté / durci | Task |
|---|---|---|---|
| weda2 : un tableau de résultats cité dans une réponse perdait ses cellules ; le confrère recevait « Potassium4,1mmol/LSodium138 » | campagne `/epreuve`, non vu par `/e2e` : les parcours de citation ne citaient que du texte, et cherchaient un mot par `toContain`, resté vrai quand les cellules sont collées | **E2E-QUOTE-004 v1** sur les deux clients : tableau déposé par l'outil (`--kind results-table`), relu **cellule par cellule** à l'écran après la frappe, puis dans le message reçu. Rouge sur weda2 avec le code d'avant, rouge par mutation sur mobile. **Consigne** : un contenu structuré se compare par sa structure, jamais par la présence de ses mots | task-657 |
| « Aucune signature » n'était pas respectée : le message partait quand même avec la signature par défaut. Un brouillon préparé par une délégataire partait avec **sa** signature, ou deux signatures, quand le titulaire l'envoyait | campagne `/epreuve`, non vu par `/e2e` : aucun parcours ne relisait la signature du message **reçu**, et aucun n'ouvrait le brouillon d'une autre personne | **E2E-SIGNATURE-002 v1** et **E2E-SIGNATURE-003 v1** sur les deux clients. **Consigne** : ce que l'écran montre avant l'envoi se relit dans le message reçu, et un objet de la boîte partagée se joue avec deux personnes | task-648 |
| Un message joint à un message ne s'ouvrait pas (erreur 500, sans rien à l'écran), et le ZIP partait sans lui, présenté comme complet. Un fichier vide ou sans nom ne s'ouvrait pas non plus | campagne `/epreuve` du 2026-12-31, non vu par `/e2e` : tous les messages du seed portent des fichiers ordinaires, et aucun parcours n'ouvrait le ZIP téléchargé | **E2E-ATTACH-005 v1** sur les deux clients : message joint et PDF déposés par l'outil (`--kind joined-message`), fichier enregistré relu, ZIP ouvert et comparé **nom par nom et contenu par contenu** (`zipEntries`). **Consigne** : un fichier produit par l'application se juge en l'ouvrant, jamais sur le seul départ du téléchargement ; un téléchargement qui échoue doit le dire à l'écran | task-652 |
| Un PDF, une photo ou un message placés **dans le corps** du message (« inline » ou sans mention) n'étaient listés nulle part, et un transfert partait sans eux, annoncé réussi | campagne `/epreuve` du 2026-12-31 (constats E1, E2, E8), non vu par `/e2e` : tous les messages du seed portent leurs fichiers par `BodyBuilder.Attachments`, donc marqués « pièce jointe » ; aucun scénario n'avait de fichier placé dans le corps | **E2E-ATTACH-004 v1** sur les deux clients : PDF `inline` déposé par l'outil (`--kind pdf-in-body`), listé, ouvert, contenu servi relu. Un message de test qui imite un confrère varie aussi la **mention** de ses fichiers, pas seulement leur type | task-647 |
| « Résultats anormaux » restait **vide** alors que la boîte avait cinq résultats critiques non lus : aucun n'avait de patient rattaché. Sur weda2, « Voir les détails » n'avait aucun effet | l'humain, sur sa boîte de test (2026-12-30), non vu par `/e2e` : E2E-BIO-008 ne regardait qu'un compte rendu rattaché, et aucun parcours ne cliquait « Voir les détails » | **E2E-BIO-012 v1** sur les deux clients : un résultat critique sans patient est sur l'accueil, le dit, et ouvre son message. **Consigne** : un parcours sur une liste qui alerte essaie aussi la donnée incertaine, et clique chaque action de la ligne | task-638 |
| Carnet : « lefevre » ne trouvait pas Lefèvre, et le nom suivi du prénom ne trouvait personne, ni dans le carnet, ni parmi les destinataires proposés | campagne `/epreuve` du 2026-12-30 (contacts et annuaire), non vu par `/e2e` : les parcours cherchaient « robert », un seul mot sans accent | **E2E-CONTACT-006 v1** sur les deux clients : contact au nom et au prénom accentués, cherché par « nom prénom » sans accents dans le carnet (un seul contact reste), puis proposé en rédaction avec sa seule adresse par défaut, l'autre adresse portant le nom tapé. Carnet et rédaction vus rouges séparément, sur les deux clients | task-637 |
| La notification « biologie anormale » n'était **jamais envoyée** : réglage, filtre et affichage existaient, sans aucun émetteur. Un résultat signalé arrivait comme un message ordinaire, ou sans avis du tout | écriture de la fiche d'aide (task-630), non vu par `/e2e` : E2E-LIVE-001 remettait un compte rendu signalé « L » et **affirmait l'avis ordinaire**, donc figeait le défaut en attendu | **E2E-LIVE-002 v1** sur les deux clients (un résultat normal puis un résultat signalé, chacun son avis), et **E2E-LIVE-001 v2** (son compte rendu est signalé). Vu rouge sur les deux clients sans le classement serveur. **Consigne** : un parcours de notification affirme **quel** avis arrive pour la donnée remise, et lit d'abord ce que cette donnée porte | task-635 |
| Des mots avec un critère (« Non lus », « Avec pièce jointe », une période) répondaient **« Aucun résultat »** pour un message ancien : seuls les messages les plus récents du critère étaient regardés. Sur weda2, « Voir plus » répétait un message et en sautait un autre | campagne `/epreuve` du 2026-12-27 (constats E1 et E7), non vu par `/e2e` : la boîte seedée tient sous la limite (10 fois la page). Une page d'**un** résultat (`pageSize` sur weda2, `maxResults` réduit dans la requête sur mobile) passe au-dessus sans remplir la boîte | **E2E-SEARCH-017 v1** sur les deux clients, **E2E-SEARCH-018 v1** (Angular requis, mobile non-applicable : pas de sélection de tous les résultats). Vus rouges sur l'ancien code : le message ancien absent des résultats, et « Voir plus » qui n'ajoute rien à la 3ᵉ page | task-628 |
| Recherche : le champ Objet « resultat » ne trouvait pas « Résultat », et un espace en trop rendait zéro message ; De et À / Cc avaient le même défaut | campagne `/epreuve` du 2026-12-27 (constat E2), non vu par `/e2e` : les parcours tapaient sans accent dans la recherche principale, mais aucun ne tapait un **critère** du formulaire (Objet, De, À / Cc) | **E2E-SEARCH-019 v1** sur les deux clients : l'objet accentué d'un message du seed, tapé sans accent ni majuscule, puis avec un double espace. **Consigne** : une règle de lecture du texte tapé (accents, casse, espaces) se prouve sur **chaque champ** où le médecin tape, pas sur la seule recherche principale | task-629 |
| « Lu » et « suivi » posés **hors ligne** revenaient en arrière au rechargement, et le journal ignorait le geste : la branche hors ligne ne faisait qu'enfiler l'ordre | BugHunter BH-841fe152a511aa7d (et CODE-061), non vu par `/e2e` : aucun parcours ne faisait de geste sans session PSC | **E2E-MAIL-008 v1** sur les deux clients : session PSC retirée par le banc (`setPscSession`), deux gestes, rechargement, retour en ligne, drapeaux relus en IMAP (`message --flags`), une trace par geste. Vu rouge sur les deux clients avec le code d'avant | task-625 |
| En compteur « Non lus », la pastille d'un dossier reprenait l'ancien nombre au retour dans la messagerie, jusqu'à 5 min, après une suppression, un déplacement ou une lecture : l'arbre des dossiers en cache n'était pas retiré | BugHunter BH-dd3c21ebe1dc8d49, non vu par `/e2e` : E2E-FOLDER-005 ne couvre que les actions de dossier | **E2E-FOLDER-010 v1** sur les deux clients : pastille affichée depuis le cache, suppression d'un non lu, retour, un de moins | task-615 |
| weda2 : un déplacement refusé, par le menu de la lecture ou d'une sélection, n'affichait **rien** ; le message restait en place sans un mot | contre-analyse d'une fiche BugHunter (constat voisin, 2026-12-26), non vu par `/e2e` : E2E-MAIL-004 ne jouait que le déplacement réussi | **E2E-MAIL-007 v1** (Angular requis, mobile non-applicable : il annonçait déjà l'échec) : 503 simulé une fois par menu, explication lue, message en place, second essai par le vrai backend. Vu rouge sur chacun des deux menus d'avant | task-616 |
| Un patient au nom en deux mots, connu d'abord par son message Mon Espace Santé, avait une fiche au nom tronqué (« GALL »), et **chaque compte rendu suivant restait « à intégrer »** | campagne `/epreuve` du 2026-12-24 (constat E3), non vu par `/e2e` : aucun message de patient au seed, et les CDA du seed portaient une INS de test, jamais comparée à la fiche | **E2E-PATIENT-008 v1** sur les deux clients : message puis compte rendu du même patient, le message analysé d'abord par le seed, INS fictive de type NIR ; une seule fiche au nom entier, le compte rendu dedans, aucun rattachement réclamé. Rouge sur les deux clients avec le code d'avant | task-613 |
| Un document rangé seul dans la mauvaise fiche (INS d'un proche sur le document) ne pouvait **plus en sortir** : ni « Changer de patient » ni « Détacher » pour un document porteur d'une INS, et l'API refusait (409) | campagne `/epreuve` du 2026-12-24 (règle R8), non vu par `/e2e` : E2E-PATIENT-002 et 005 ne corrigeaient que des documents sans INS, rattachés à la main | **E2E-PATIENT-007 v1** sur les deux clients : document rangé seul par son INS, « Corriger le patient », détaché après la question sur l'INS, resté à rattacher après rechargement, puis remis dans sa fiche ; dossier relu du serveur à chaque geste | task-612 |
| Mobile : « Tout marquer comme traité » demandait « Marquer 0 messages comme traités ? » avec un « Confirmer » sans effet, quand tous les messages « À traiter » de l'étiquette étaient des résultats à acquitter ou attribués à une autre personne ; et « Traiter les 33 messages affichés » s'affichait sous une page de 25, traitant toute la vue, attributions à une autre personne comprises | constat humain du 23 décembre 2026 (corrigé le jour même dans weda2, hors chaîne) | **E2E-FOLDER-009 v1** sur les deux clients : un tag de l'essai qui ne porte qu'un compte rendu à acquitter, « Tout marquer comme traité » depuis son menu ; la question dit pourquoi rien n'est marquable, sans « Confirmer », et « Voir les résultats à acquitter » ouvre la file. **E2E-TRIAGE-002 v2** : la vue d'un seul tag passe par l'action de dossier. Consigne : un geste groupé se joue aussi quand **rien** n'est éligible, pas seulement sur le cas où il agit. | task-601 |
| Transférer un message avec sa pièce jointe pendant une coupure de la messagerie conseillait de **retirer la pièce**, intacte (400 au lieu du 503 typé) | BugHunter (Codex), contre-analysé le 2026-12-23, non vu par `/e2e` : aucun scénario ne faisait échouer l'envoi d'une pièce reprise d'un message | **E2E-DETAIL-010 v1** (Angular requis, mobile non-applicable : il affiche déjà l'explication du serveur) : 503 `MAIL_SERVER_UNAVAILABLE` simulé une fois à la frontière réseau, message lu, rédaction et pièce conservées, puis même envoi reçu avec la pièce entière. Rouge avec la branche retirée de `sendErrorMessage`. | task-606 |
| L'export EML/PDF et l'impression d'un message échouaient **sans un mot** pendant une panne de la messagerie (weda2), et l'API rendait 500 ou 404 (« message introuvable ») au lieu du 503 typé | BugHunter (Codex), contre-analysé le 2026-12-23, non vu par `/e2e` : aucun scénario n'exportait ni n'imprimait un message | **E2E-DETAIL-009 v1** (Angular requis, mobile non-applicable : ni export ni impression) : 503 `MAIL_SERVER_UNAVAILABLE` simulé une fois à la frontière réseau sur l'export EML, alerte lue dans la zone de lecture avec sa référence, aucun téléchargement, puis export réel téléchargé et alerte retirée. Rouge avec le silence d'origine réinjecté dans `exportAsEml`. Chemin serveur prouvé par `MailExportOutageEndToEndTests` (session coupée) | task-600 |
| weda2, mode Conversation : l'action « IA » sur une sélection laissait la vue chat du fil ouverte ; l'assistant, actif mais caché, réapparaissait à la fermeture du fil (deux panneaux du volet de lecture, deux drapeaux indépendants, la vue chat prioritaire au gabarit) | constat humain du 22 décembre 2026 | **E2E-AI-003 v1** (Angular). Deux panneaux du volet de lecture ouverts l'un après l'autre : chaque scénario d'un panneau vérifie qu'il prend la place de l'autre, et que l'autre ne revient pas quand il se ferme. E2E-AI-001 n'ouvrait l'assistant que sans fil ouvert, les E2E-CONV-* jamais l'assistant | task-591 |
| Le faux fournisseur IA comptait le contexte comme première question après le changement de gabarit de task-474 | forge-3 pendant task-568 | Pour tout changement du gabarit, des rôles ou de l’ordre des messages envoyés à un fournisseur IA, aligner le test du double sur la forme de production et rejouer sur les deux clients les `E2E-AI-*` qui lisent sa réponse, même sans changement du catalogue. **E2E-AI-001 et E2E-AI-002** restent en v1. | task-581 |
| La copie reçue derrière une bulle envoyée restait non lue après ouverture du fil | recette humaine du 19 décembre 2026 | **E2E-CONV-006 v1** sur les deux clients. Un fil e2e qui ne contient que des messages de confrères ne prouve pas la lecture d’un message à soi-même. Déposer les deux copies de même Message-ID, seule la copie reçue non lue. Vérifier la ligne sans rechargement puis relire le serveur. Rouge sur les deux clients avant le correctif. | task-556 |
| Une réponse reçue pendant la consultation laissait deux lignes pour le même fil et ses copies gonflaient le compteur | recette humaine du 18 décembre 2026 | **E2E-CONV-005 v1** sur les deux clients. Pour tester une liste, faire arriver une réponse dans un fil **déjà affiché** et attendre sa nouvelle ligne sans navigation avant de vérifier son unicité et son compteur. Rouge sur le poste avec deux lignes et sur mobile avec quatre messages au lieu de trois. | task-545 |
| Liste de choix d'étiquette (« + ») de l'en-tête du détail weda2 insérée dans le flux : elle poussait la ligne patient, les pièces jointes et le corps | recette humaine de task-542 (R2, 2026-12-18) | **E2E-DETAIL-004 v4** : la ligne patient ne bouge pas à l'ouverture de la liste, qui reste entière dans la vue (vu rouge : 27 px) | task-542 |
| Liste « À traiter par » de la carte « Traitement » plus large que le panneau (320 px), coupée par son bord droit | recette humaine de task-542 (R3) | **E2E-DETAIL-004 v4** : le bord droit de la liste est dans la carte (vu rouge sur le code d'avant) | task-542 |
| Compteurs des dossiers et des tags de weda2 sur des colonnes différentes (menu d'un dossier créé, bordure des tags d'urgence) | recette humaine de task-542 (R4) | **E2E-FOLDER-008 v1** (weda2) : même bord droit, à 1 px, pour la boîte de réception, un dossier créé et les tags (vu rouge : 4 px) | task-542 |
| Onglet Biologie du mail weda2 : une section pliée se redépliait aussitôt (« Réduire » sans effet) — liste recréée par un getter à chaque détection de changements | `/review --code` de task-543 (B1), par la preuve par mutation | E2E-BIO-011 v1 (plie la section du potassium, lit son nombre, la redéplie) | task-543 |
| Transférer (et Répondre, même chemin) cliqué avant le chargement du contenu du mail : le message part **sans le message d'origine**, sans erreur visible | /e2e task-349 (E2E-COMPOSE-002, 1er passage à froid) | **E2E-DETAIL-001 v2** (mobile et Angular requis) : réseau ralenti (latence CDP 3 s), Transférer cliqué aussitôt, le message **reçu**, relu côté serveur, porte la citation d'origine ; Répondre la cite dans l'éditeur. Rouge sur les deux clients avec la garde retirée (corps reçu vide côté Angular, en-tête de citation sans corps côté mobile), vert sur le correctif. Blazor : le contenu chargé à la demande n'était jamais rattaché au message, défaut identique, couvert en bUnit | task-350 |
| Glisser un message d'un fil (vue Conversation) sur un dossier, ou agir en groupe sur une sélection de deux dossiers : weda2 envoyait les UID **du dossier affiché**, alors que les UID repartent à 1 dans chaque dossier. Le geste frappait le message de même numéro de la boîte de réception, sans erreur visible (audit Angular ANG-12) | audit Angular du 2026-10-13 | **E2E-MAIL-006 v1** (angular requis, mobile non-applicable : pas de glisser-déposer) : message envoyé de même numéro qu'un message de la boîte de réception, déplié dans le fil, glissé sur la Corbeille ; la suppression vise Envoyés, relu côté serveur. Rouge par mutation (le message glissé prend le dossier affiché : `DELETE …/folders/INBOX/emails/1`), vert sur le correctif | task-375 |
| Un message rédigé plus de 30 s (brouillon enregistré automatiquement) part **sans ses pièces jointes**, sans accusé de lecture ni acquittement d'opposition, « envoyé » affiché (Angular et Blazor : route des brouillons dès qu'un brouillon existe) | Audit de bugs du 2026-09-27 (AUD-06), non vu par `/e2e` : aucun scénario n'envoyait un brouillon, ni une pièce jointe | **E2E-DRAFT-002** ajouté (mobile et Angular requis) : la pièce jointe est relue dans le message **reçu**, après l'enregistrement automatique. Rouge sur les deux clients avec le bug réinjecté côté serveur | task-329 |
| Un document sans INS dont les traits ne correspondent à aucune fiche (ou sans trait) ne peut **pas être rattaché** : le dialogue n'offre que les candidats de `/patients/match`, puis « Ignorer » (Angular, Blazor, mobile) | L'humain au HAG de task-331, non vu par `/e2e` : aucun scénario ne rattachait un document à la main | **E2E-PATIENT-002** ajouté (mobile et Angular requis) : document sans INS seedé, aucun candidat, recherche libre, confirmation, message relu dans le dossier de la fiche. Rouge sous mutation (confirmation sans appel) sur les deux clients | task-331 |
| Un dossier supprimé ou renommé depuis un autre logiciel de messagerie, puis ouvert dans l'app : **chargement sans fin** (Angular), anciens messages affichés (Blazor), message technique brut (mobile). Le serveur répondait 404 sans nommer la cause | L'humain, en recette (Seq : `GET /folders/…` → 404), non vu par `/e2e` : aucun scénario ne modifiait la boîte hors de l'application | **E2E-FOLDER-003** ajouté (mobile et Angular requis) : dossier créé dans l'app, supprimé par IMAP (`mss.mail.e2e folder --delete`), puis ouvert. Rouge sur les deux clients avec le bug réinjecté (Angular : spinner sans fin reproduit) | task-352 |
| Un message supprimé ou déplacé depuis un autre logiciel **reste dans la liste** (rafraîchissement aveugle aux disparus) et s'ouvre sur un **contenu vide ou périmé** servi par la ligne locale (200, aucun accès IMAP) | L'humain, en recette (Seq : `GET …/emails/content/10` → 200 en 20 ms), non vu par `/e2e` : aucun scénario ne supprimait un message hors de l'application | **E2E-MAIL-005** ajouté (mobile et Angular requis) : message déposé puis supprimé par IMAP (`mss.mail.e2e message --create|--delete`), ouvert aussitôt (« n'existe plus », jamais vide), puis retiré au rafraîchissement. Rouge sous mutation sur les deux clients, et sur chacune des deux branches côté Angular (ouverture, rafraîchissement) | task-353 |
| Un envoi refusé par la messagerie MSSanté (jeton PSC refusé au challenge XOAUTH2) rendait un **502** générique, et le nouvel essai échouait à coup sûr pendant deux à trois minutes : api-mail resservait de son cache le jeton refusé. Le praticien lisait un message technique (« Http failure response … » sur mobile) | L'humain, dans Seq le 2026-10-05 (boîte de formation), non vu par `/e2e` : le backend e2e n'a pas de voie XOAUTH2 et aucun scénario ne faisait échouer un envoi | **E2E-COMPOSE-003** ajouté (mobile et Angular requis) : refus simulé au premier envoi (503 `MAIL_SERVER_AUTH_REFUSED`), message dédié lu, objet conservé, « Envoyer » actif, renvoi reçu. Rouge sur les deux clients avec le message générique réinjecté. Chemin serveur prouvé par `MailServerTokenRefusalEndpointIntegrationTests` | task-354 |
| L'accusé de lecture demandé par un expéditeur n'était **jamais proposé** sur mobile (bandeau conditionné à `requestReadReceipt`, que l'API ne renseigne que pour les brouillons) ni sur weda2 (aucun écran) ; quand Blazor le proposait, l'accusé partait sans être enregistré (AUD-32) et pouvait être renvoyé. Le refus n'était ni possible (mobile, weda2) ni tracé | Audit de bugs du 2026-09-27 (AUD-32, AUD-43), non vu par `/e2e` : aucun scénario ne portait sur l'accusé de lecture | **E2E-RECEIPT-001, 002, 003** ajoutés (mobile et Angular requis) : demande à l'envoi relue côté serveur, envoi et refus relus côté serveur et dans le journal d'audit, accusé « Lu: … » reçu, plus de proposition après rechargement. Rouges sur le bug d'origine réinjecté, sur l'assertion « l'accusé est proposé », les trois scénarios et les deux clients (mobile : bandeau sur `requestReadReceipt` ; weda2 : aucune proposition). Le refus rendu sans effet côté client fait tomber E2E-RECEIPT-003 sur l'appel jamais émis (mobile et weda2) | task-340 |
| Un contenu reçu s'exécutait dans la session du médecin : une pièce `text/html` cliquée était rendue dans une `iframe` non isolée (weda2), une cellule de CDA portant un gestionnaire d'évènement l'exécutait au survol (transformation CDA qui recopiait tous les attributs, cadre de même origine) | Audit de bugs du client Angular du 2026-10-13 (ANG-01, ANG-02), non vu par `/e2e` : aucun scénario ne portait de contenu piégé | **E2E-SECURITY-001** ajouté (mobile et Angular requis) : pièce HTML et cellule de CDA piégées seedées, l'onglet ne prend jamais le titre du piège. Rouge sur le code d'avant (Interop 107, pas d'assainissement à la lecture) : weda2 sur la cellule (cadre sans `sandbox`) et sur la pièce (aperçu d'avant), mobile sur la cellule (cadre sans `sandbox` ni nettoyage client) | task-368 |
| weda2 hors de Weda : « session expirée » ~4 min après la connexion (api-mail jamais rafraîchie, flux temps réel mort sur 401), et **aucune déconnexion pour inactivité** (service jamais initialisé) | Audit de bugs du client Angular du 2026-10-13 (ANG-06, ANG-07), non vu par `/e2e` : le faux proxy du banc rend des jetons à échéance lointaine, et le banc authentifie api-mail par test-bypass (l'échéance du jeton n'y est pas examinée) | **E2E-AUTH-003** ajouté (Angular requis, mobile non-applicable) : horloge du navigateur avancée de 11 min, la déconnexion part et ramène à `/logout` ; rouge avec l'effet de déconnexion neutralisé. **E2E-AUTH-001** reste humain (raison consignée au catalogue) ; le rafraîchissement d'api-mail est prouvé par les tests unitaires (`session-continuity`, `token-refresh-scheduler`) | task-370 |
| Changer de messagerie (embarqué : depuis l'écran mail) : l'écran gardait dossiers, liste, mail ouvert et rédaction de la boîte quittée sous l'en-tête de la nouvelle ; une suppression annulable faite juste avant partait dans la NOUVELLE boîte (mail de même UID) ; les alertes « biologie anormale » d'une boîte non par défaut n'arrivaient jamais ; le compteur « prêts à partir » comptait ceux d'une autre boîte | audit Angular du 2026-10-13 (ANG-10, ANG-11, ANG-25, ANG-27, ANG-77) — **le filet ne jouait qu'un praticien à une seule boîte**, et son bypass forçait `client-email` (voir « en-tete-force-par-le-banc ») | **E2E-MAILBOX-001 v1** (mobile et Angular requis) : seed d'une seconde boîte (`boite-secondaire`, même compte), suppression puis bascule dans la fenêtre d'annulation, la liste est celle de la seconde boîte, et relu côté serveur la suppression a eu lieu dans la boîte praticien, pas dans l'autre | task-374 |
| weda2 hors de Weda : « session expirée » ~4 min après la connexion (api-mail jamais rafraîchie, flux temps réel mort sur 401), et **aucune déconnexion pour inactivité** (service jamais initialisé) | Audit de bugs du client Angular du 2026-10-13 (ANG-06, ANG-07), non vu par `/e2e` : le faux proxy du banc rend des jetons à échéance lointaine, et le banc authentifie api-mail par test-bypass (l'échéance du jeton n'y est pas examinée) | **E2E-AUTH-003** (déconnexion pour inactivité, ANG-07) : **déplacé dans task-382** quand task-370 a été réduite à ANG-06 (2026-10-14) ; prouvé rouge avec l'effet de déconnexion neutralisé, à rejouer avec task-382. **E2E-AUTH-001** reste humain (raison consignée au catalogue) ; le rafraîchissement d'api-mail est prouvé par les tests unitaires (`session-continuity`, `token-refresh-scheduler`) | task-370 |
| Passer vite d'un mail à l'autre affichait le **contenu du précédent** sous l'objet du suivant (corps, onglets CDA, biologie, panneau d'acquittement, section Patient), durablement si le premier répondait en dernier ou si le second échouait (weda2) ; même course sur la page de lecture mobile quand une même instance change de mail | Audit de bugs du client Angular du 2026-10-13 (ANG-08), non vu par `/e2e` : aucun scénario ne changeait de mail pendant un chargement | **E2E-DETAIL-005** ajouté (mobile et Angular requis) : la réponse du premier est retenue jusqu'à l'affichage du second, puis rendue. weda2 : rouge sur le code d'avant réinjecté (`mergeMap`, contenu rendu sans garde de propriétaire) — corps de `mail-flagge` sous l'objet de `mail-lu` —, vert sur le correctif (2 passages). Mobile : le retour à la liste détruit la page du premier, le parcours reste vert sur le code d'avant ; la course est prouvée par les tests unitaires de `MailDetailPage` (4 rouges sur la page de `develop`) | task-371 |
| Import dans le dossier Weda : un message portant les documents de **deux patients** présélectionnait le premier trouvé par INS et cochait tout (document classé chez le mauvais patient) ; deux pièces **de même nom** importaient deux fois la première, « 2 document(s) importé(s) » affiché ; l'avis `document-sent` citait un document **retiré** de la rédaction (fausse trace « Traces MSSanté » dans Weda) | Audit de bugs du client Angular du 2026-10-13 (ANG-48, ANG-18, ANG-49), non vu par `/e2e` : le faux hôte ne trouvait jamais de dossier par INS, aucun message du banc ne portait deux patients ni deux pièces homonymes, et aucun parcours ne modifiait la rédaction d'une intention avant l'envoi | **E2E-WEDA-002 v2** (Angular requis) : message déposé par l'outil e2e (`message --create --kind weda-import`, deux CDA à INS de test, deux `scan.pdf`), le faux hôte trouve chaque patient par INS ; aucun dossier présélectionné, rien de coché, les deux pièces arrivent avec deux tailles. **E2E-WEDA-003 v2** : document de l'intention retiré, pièce jointe à la main, aucun avis reçu par l'hôte. Rouge sous mutation sur le banc `--serve-only` : présélection du premier trouvé par INS (« aucun dossier présélectionné » tombe), `occurrence` non transmise (une seule taille reçue), avis calculé sur toute l'intention (« aucun avis pour le document retiré » tombe) ; vert après restauration | task-372 |
| Un envoi dont la connexion à la messagerie s'est coupée après la transmission (503 `MAIL_DELIVERY_UNCERTAIN`, réponse jamais reçue) s'affichait « Erreur lors de l'envoi » avec « Envoyer » actif (weda2, mobile) ; un message mis de côté dans le même cas restait « prêt à partir » : **le praticien renvoyait un message peut-être parti**. La route du brouillon le rendait en 502, indistinct d'un échec franc | Audit de bugs du client Angular du 2026-10-13 (ANG-14, ANG-26), non vu par `/e2e` : le banc ne sait pas couper SMTP après DATA, et aucun scénario ne faisait échouer un envoi autrement que par le refus du jeton (E2E-COMPOSE-003) | **E2E-COMPOSE-005** ajouté (mobile et Angular requis) : remise incertaine simulée à la frontière, sur sendmail et sur la route du brouillon ; « peut-être parti » lu, « Envoyer » désactivé, aucun second envoi (compteur de requêtes). Chemin serveur : la route du brouillon rend désormais le 503 typé, prouvé par `ADraftSendThatFails_IsClassifiedByItsStage_ByTheRealSmtpService` (mutation : 502 d'avant) | task-376 |
| Une rédaction quittée moins de 30 s après son ouverture (autre message, « Nouveau message », brouillon de la liste) était **perdue sans un mot** : l'identifiant du brouillon était posé avant sa création, l'enregistrement de fermeture partait en `PUT` sur un identifiant inconnu du serveur (404) et la rédaction se fermait quand même ; un premier enregistrement automatique en échec rendait aussi l'envoi impossible (weda2, mobile) | Audit de bugs du client Angular du 2026-10-13 (ANG-16, ANG-17), non vu par `/e2e` : DRAFT-001 et DRAFT-002 attendaient toujours l'enregistrement automatique (30 s) avant d'agir | **E2E-DRAFT-003** ajouté (mobile et Angular requis) : rédaction quittée avant tout enregistrement (précondition : aucun brouillon côté serveur), brouillon relu côté serveur (objet, texte), puis rouvert depuis Brouillons | task-376 |
| Transférer un message portant deux pièces **de même nom** envoyait deux fois la première ; et « Envoyer » pouvait partir avant la fin du téléchargement des pièces d'origine : le confrère recevait le message sans l'IHE_XDM, « envoyé » affiché (weda2) | Audit de bugs du client Angular du 2026-10-13 (ANG-18, ANG-19), non vu par `/e2e` : le transfert de E2E-DETAIL-001 portait un message sans pièce jointe | **E2E-DETAIL-001 v3** (mobile et Angular requis) : message à deux `scan.pdf` déposé par l'outil e2e, transféré ; le message reçu, relu côté serveur, porte deux `scan.pdf` de tailles différentes. weda2 transfère désormais par référence (`sourceOccurrence`), rien n'est téléchargé. Chemin serveur : `AForwardOfTwoHomonymParts_ByReference_DeliversBothContents` (sendmail, brouillon, envoi mis de côté ; mutation : occurrence ignorée) | task-376 |
| Fermer une rédaction où rien n'a été écrit dans le corps posait la question « abandonner le brouillon ? » (weda2, croix), et un objet ou un destinataire seuls suffisaient à créer un brouillon (weda2 et mobile : enregistrement automatique, fermeture), signature comprise sur le mobile | L'humain, le 2026-10-24, non vu par `/e2e` : aucun scénario ne fermait une rédaction vide, et les aides mobiles de DRAFT-001 et 002 créaient justement un brouillon avec un objet seul | **E2E-DRAFT-004** ajouté (mobile et Angular requis) : destinataire et objet, corps vide, croix ; aucune question, aucun enregistrement parti, aucun brouillon relu côté serveur. Rouge sur l'ancien critère réinjecté : weda2, la question posée garde la rédaction ouverte (MA1) ou le brouillon part (MA3) ; mobile, un brouillon est relu côté serveur (M1) | task-394 |
| Répondre ou transférer un message texte dont le nom d'expéditeur ou le corps portent du HTML actif (`<img src=x onerror=…>`) **l'exécutait dans la session du médecin** (mobile : citation interpolée dans le HTML de l'éditeur, posé par `innerHTML` sans assainissement ; analyse du corps dans une `div` du document, rejouée par l'enregistrement automatique) | Audit de sécurité de la rédaction du 2026-11-13, non vu par `/e2e` : aucun message du banc ne portait de HTML actif dans son nom d'expéditeur ni dans un corps texte | **E2E-COMPOSE-007** ajouté (mobile et Angular requis) : seed `mail-html-actif`, Répondre puis Transférer, la citation montre le texte, aucune image, l'onglet ne prend jamais le marqueur. Rouge sur le mobile non corrigé (voir le `## Develop log` de task-469), vert sur le correctif ; weda2 échappait déjà la citation | task-469 |
| Enregistrer un contact à plusieurs adresses MSSanté (importé de l'annuaire ou enrichi automatiquement) **supprimait toutes ses adresses sauf la première**, sans avertissement : la fiche weda2 ne chargeait et ne renvoyait que `mssAddresses[0]`, et l'écran ne montrant que cette adresse, la perte était invisible. À la rédaction, un contact ne proposait que sa première adresse, même trouvé par une autre | Audit de bugs du client Angular du 2026-10-13 (ANG-57), non vu par `/e2e` : E2E-CONTACT-002 ne créait qu'un contact à une seule adresse, et aucun scénario n'écrivait à un contact à plusieurs adresses | **E2E-CONTACT-002 v2** (mobile et Angular requis) : contact créé avec deux adresses, téléphone modifié, les deux adresses relues dans la réponse du `PUT`. **E2E-COMPOSE-004** ajouté : une suggestion par adresse, la seconde insérée ; avec une adresse par défaut, elle seule proposée. Rouge sous mutation sur le banc `--serve-only`, sur l'assertion visée et les deux clients : fiche qui n'envoie que la 1re adresse (« le serveur a reçu les deux adresses » tombe), rédaction qui insère la 1re adresse (« la seconde adresse est dans « À » » tombe) ; témoins restaurés verts | task-379 |
| La fiche d'un patient montrait le **document, la biologie et la synthèse d'un autre patient** envoyés dans le même mail (weda2 : chronologie construite depuis le contenu complet de chaque mail, sans regarder la fiche du document), y compris des documents « suppression acceptée » ou supplantés ; chronologie et opposition relues par INS (deux fiches d'un même matricule : celles de l'autre) | Audit de bugs du client Angular du 2026-10-13 (ANG-20, ANG-50) | **E2E-PATIENT-003** ajouté : un mail porteur des documents de deux patients (seed `cda-deux-patients`), chaque fiche relue du serveur (route `folder`) puis à l'écran, présence du sien avant absence de l'autre | task-373 |
| La puce « Bio à acquitter » filtrait la **seule page chargée** : un résultat de biologie en attente rangé sur une autre page restait invisible, alors que la puce l'annonçait ; et la vue « Mails du patient » (dossier virtuel `__patient__/{handle}`) **retombait sur la boîte de réception au bout de 30 s** avec un faux « dossier supprimé », sur une seule page, le handle dans les URL (weda2) | Audit de bugs du client Angular du 2026-10-13 (ANG-31, ANG-33), non vu par `/e2e` : E2E-BIO-001 activait la puce sur une boîte d'une seule page, et E2E-PATIENT-001 ne quittait pas la recherche patients ; aucun parcours ne restait 30 s sur un écran | **E2E-BIO-002** ajouté (Angular et mobile requis) : taille de page réduite pour qu'un résultat en attente tombe hors de la page 1, puce activée, tous listés, page servie par le serveur. Sur le mobile (banc d'un seul lot de 30), le parcours vérifie que la puce fait demander au serveur exactement les résultats en attente et que la liste en montre autant. **E2E-PATIENT-004** ajouté (Angular requis, mobile non-applicable : écran absent) : vue ouverte au-delà du rafraîchissement, pages de `POST /patients/mails`, handle absent de tout chemin. Rouges sous mutation sur le banc `--serve-only` (puce qui ne demande plus les pages au serveur ; vue patient de nouveau rafraîchie comme un dossier ; puce mobile revenue au filtre local), témoins restaurés verts. Trouvé en route : `spaNavigate` ne savait pas attendre un chemin à requête (`?patient=`), corrigé | task-377 |
| Mobile, poste partagé : après une déconnexion, la personne suivante connectée par e-CPS sans recharger arrivait **dans la boîte de la précédente** (la boîte ouverte survivait à la déconnexion, et la garde d'entrée laissait passer) | Audit du périmètre boîte déléguée du 2026-10-30 (M1), vérifié sur le code | **E2E-SESSION-004 v1** (mobile et angular requis) : déconnexion par l'application, connexion e-CPS de la seconde personne simulée à la frontière réseau, arrivée sur le rattachement de SES boîtes et aucune requête ne désignant la boîte précédente. Rouge sur le mobile sans le correctif (l'écran de rattachement n'apparaît pas) ; weda2 vert par son rechargement complet à la connexion (task-052) | task-412 |
| Mobile : un délégataire interrogeait l'assistant IA dans la boîte du titulaire, et le flux de réponse partait **vers sa propre boîte** (en-tête `Client-Email` = adresse du compte, `fetch` direct hors intercepteur) | Audit du périmètre boîte déléguée du 2026-10-30 (M8) | **E2E-AI-002 v1** (mobile et angular requis) : relit l'en-tête `Client-Email` de la requête de flux. Rouge sur les deux clients sous mutation (« delegataire@e2e.test » au lieu de la boîte ouverte) | task-412 |
| Un document CDA qui porte son PDF (`nonXMLBody`) s'affichait **bloqué** dans weda2 (« This page has been blocked by Microsoft Edge ») : la feuille de style CDA d'interop suffixe l'adresse `data:application/pdf;base64,…` de `#toolbar=0`, `atob()` refusait le `#`, et le PDF restait dans le cadre isolé, que Chromium refuse d'afficher. Touche **tout** CDA à PDF embarqué. Le mobile n'extrait pas du tout ces PDF de son cadre isolé (à vérifier sur Android). | Humain, mail 4653 de la boîte de Virginie (2026-10-30) | Test unitaire `medical-html-frame` au balisage réel (`#toolbar=0`), vu rouge. **Scénario e2e à ajouter** : aucun seed ne porte de CDA à PDF embarqué | hors task (correction weda2 du 2026-10-30) |
| Base saturée (Postgres au plafond `max_connections`) : `GET /mail/folders` rendait un **500 générique** (le `catch` de la persistance des dossiers transformait l'erreur du pilote en `Result.Error`), et un registre injoignable faisait lire au médecin **« Cette messagerie n'est pas rattachée à votre compte »** (403), au lieu d'un 503 « momentanément indisponible » | Banc de charge du 2026-11-05 (escalier IA simulée, palier 1400 : 4 323 × 500, 915 × 403), non vu par `/e2e` : le backend e2e ne sait pas saturer Postgres ni couper le registre | **Pas de scénario e2e** (panne non rejouable par le banc e2e). Filet : `PractitionerDatabaseUnavailableEndToEndTests` (vrai `ImapService`, Dovecot, base praticien dont le serveur annule les requêtes, `57014`) et `RegistryUnavailableEndpointIntegrationTests` (vrai middleware et vrai registre, base `ALLOW_CONNECTIONS false`, compte en cache et cache froid). Rouges par mutation : filtre retiré du `catch` (500), dégradation en `null` remise sur le rattachement puis sur le compte (403), filtre du middleware inversé (route sans boîte en 503). Les 500 du même tir sur la lecture d'un dossier, « aujourd'hui » et le contenu viennent de pannes **IMAP** en cours de lecture, pas de la base : task-425 | task-423 |
| Messagerie MSSanté injoignable ou session coupée par le serveur : la lecture d'un dossier, de « aujourd'hui », d'un message et la liste des dossiers rendaient un **500 « An unexpected error occurred »**, au lieu du 503 `MAIL_SERVER_UNAVAILABLE` qui fait afficher « messagerie momentanément injoignable » (mobile). Trois causes établies dans Seq : le `Unavailable` de la connexion réécrit en `Error` par la lecture du dossier ; une poignée de main TLS coupée par le serveur (`SslHandshakeException` sur `IOException` 10054) classée erreur imprévue ; une requête annulée par le client rendue en `Result.Error` (500 au lieu de 499). Le `detail` du contenu portait en outre le message brut de l'exception | Banc de charge du 2026-11-05 (escalier palier 1400 : 3 841 × 500 sur le dossier ; jambe B de task-422, pod Toxiproxy redémarré : ≈ 11 328 × 500), non vu par `/e2e` : le backend e2e ne sait pas couper la messagerie en cours de lecture | **Pas de scénario e2e** (panne non rejouable par le banc e2e). Filet : quatre tests de `FolderOperationsEndToEndTests.MailServerOutage` (vrai `ImapService`, vrai Dovecot, session de la boîte coupée par `ScriptedImapClientWrapperFactory` : 503, `code`, `detail` fixe, puis relecture normale). Rouges sur le code d'avant (500 sur les quatre routes), et par mutation : statut aplati par `FailureOf`, `code` retiré du 503, coupure non classée, coupure avalée par la résolution du dossier | task-425 |
| Le journal d'audit (weda2) **fusionnait les traces d'un même message** : lu, signalé puis supprimé, il n'en montrait qu'une (dédoublonnage par UID sur chaque page, sans le dossier), retriait la page par date (le tri demandé ignoré), et l'export CSV ne contenait que cette page. Le journal d'imputabilité PGSSI-S cachait donc des actes | Audit de bugs du client Angular du 2026-10-13 (ANG-59), non vu par `/e2e` : E2E-AUDIT-001 ne cherchait qu'**une** trace (la suppression) | **E2E-AUDIT-002** ajouté (Angular requis, mobile non-applicable : pas d'écran de journal) : un message lu, signalé, supprimé ; le journal, cherché sur son objet, en montre autant de lignes que le serveur a enregistré de traces. Rouge en unitaire sous mutation (dédoublonnage réinjecté : 3 tests du parent tombent) ; parcours prouvé par mutation sur le banc `--serve-only` | task-380 |
| Une pièce jointe **image** (`.png`, `.jpg`…), et aussi `.json`, `.mp3`, `.mp4`, `.wav`, ne s'ouvrait ni en aperçu ni en téléchargement dans weda2 : **401**, aperçu vide. L'intercepteur d'authentification jugeait la requête par l'extension de l'URL (`isAssetRequest`), or la route d'api-mail finit par le nom de la pièce (`…/download/attachment/scan.png`) : partie sans Bearer. Mobile non touché | L'humain, dans Seq le 2026-11-09 (UID 15515, boîte de formation, jeu `EmlFactory`), non vu par `/e2e` : **aucun seed ne porte de pièce jointe image**, ni aucun scénario n'en ouvre une | **À ajouter** (Angular requis, mobile conseillé) : un message seedé avec une pièce `.png`, l'aperçu ouvert, l'image chargée et la requête portant `Authorization`. Correctif du 2026-11-09 couvert pour l'instant par les unitaires de `shouldSkipRequest` et de l'intercepteur, vus rouges sur le bug (6 échecs, `Authorization` nul) | hors task (correction directe du 2026-11-09, `feature/nova-mss-weda-integration`) |
| La recherche rate une grande part de la boîte, ou noie les bons messages : un accent oublié (« hemoglobine » : 2 messages sur 804), un mot de l'objet (« urgent » : 5 sur 72), l'historique ancien d'un patient (« Catherine BERNARD » : 22 sur 51, les plus anciens manquent), une virgule collée au mot, un mot absent qui ramène 50 résultats sur le mobile, le mobile qui retrie les résultats par date (R1 à R9) | L'humain doute de la recherche ; campagne du 2026-11-09 sur la boîte de formation de Virginie (`Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md`). Non vu par `/e2e` : le seul scénario (`E2E-SEARCH-001`) n'affirmait pas le contenu des résultats ; côté api-mail, les tests jouaient le plein texte seul, jamais le mode hybride des clients, sur 1 à 4 messages, en cherchant le mot exact qu'ils venaient d'écrire, et l'un d'eux figeait le défaut R3 | **Corpus et requêtes de référence** (api-mail, `Search/Reference/`) joués en mode hybride avec les seuils des deux clients, jugés contre un oracle ; les défauts R1 à R6 y sont prouvés rouges et marqués avec la task qui les corrige (439, 440). **E2E-SEARCH-002 v1** et **003 v1** (mobile et Angular requis) affirment le contenu de la liste de résultats. Rouges sous mutation sur le banc `--serve-only`, sur les deux clients (plein texte qui ne lit plus le corps : 0 résultat au lieu de 1), alors qu'E2E-SEARCH-001 restait vert : la preuve du trou. Les tasks 439 à 441 ajoutent les scénarios des comportements corrigés | task-438 |
| Un compte rendu de biologie acquitté (et un document rattaché à la main) perdait son acquittement, son auteur et son patient dès que le message était **déplacé depuis un autre client** (webmail de l'opérateur), son dossier purgé sur changement d'UIDVALIDITY, ou supprimé puis restauré : la ligne `Mails` purgée emportait tout en cascade, et le compte rendu revenait « à acquitter » | Analyse fonctionnelle du 2026-11-11 et lecture du code, non vu par `/e2e` : aucun scénario ne déplaçait un message hors de l'application après l'avoir acquitté | **E2E-BIO-004 v1** (mobile et angular requis) : un résultat HPRIM déposé hors de l'app, acquitté « résolu » dans l'app, rangé puis remis dans la boîte par l'outil (`message --move`), revient sous un nouvel uid ; l'acquittement est relu du serveur avec son auteur réel. Rouge sur le code non corrigé (voir `## Develop log` de task-453) | task-453 |
| Un compte rendu ouvert depuis une recherche surlignait **tous les « du »** (seuls, et dans « produits », « durant ») pour « Clinique du Belvédère » : le détail découpait lui-même la saisie (2 caractères, mots vides gardés), en divergence avec la recherche ; le vrai résultat était noyé | L'humain le 2026-11-15, non vu par `/e2e` : E2E-SEARCH-010 ne lit que l'**extrait** de la liste (positions du serveur), jamais le surlignage du détail | **E2E-SEARCH-015 v1** (angular requis, mobile non-applicable : le détail mobile ne surligne pas) : message déposé hors de l'application, recherche, résultat ouvert ; les surlignages du corps sont exactement `['Clinique du Belvédère']`. Rouge sur l'utilitaire d'avant (7 surlignages : « du » ×5, « Clinique », « Belvédère »), vert deux fois sur le correctif | task-485 |
| Une combinaison de tags ouverte sur le filtre retenu « À traiter », où rien n'est à traiter, restait **vide et muette** (« Important » + « Biologie » : 18 messages communs, aucun affiché) : la combinaison n'avait pas de compteur « À traiter », donc pas de retour sur « Tous » (weda2, mobile) | L'humain en recette de task-492, le 2026-11-22 (Seq : `?tag=IMPORTANT&tag=BIOLOGIE&filter=to-handle`). Non vu par `/e2e` : E2E-TAG-003 remet le filtre sur « Tous » avant de commencer (voir `reglage-remis-au-defaut-pour-s-isoler`) | **E2E-TAG-004 v1** (mobile et Angular requis) : filtre retenu « À traiter », deux tags propres à l'essai, la combinaison n'a rien à traiter (relu du serveur) ; elle passe sur « Tous » et montre son message, le réglage reste « À traiter ». Rouge sous mutation (règle d'avant réinjectée) sur le banc `--serve-only` : la combinaison n'est jamais redemandée avec « Tous ». Chemin serveur : `ACombinationOfTags_ServesTheToHandleTotal_EvenAtZeroWhileItStillHoldsMails` (mutation : total compté avant le filtre, 1 au lieu de 0) | task-492 |
| Sur une conversation, « Vue email » puis « Traité » ne fermait pas l'anneau de la ligne dans la liste (weda2) : « Vue email » ouvrait la dernière bulle du fil, souvent la **copie d'Envoyés** d'une réponse que la boîte s'était adressée ; l'état s'écrit pour le Message-ID, mais l'écran et le temps réel ne corrigeaient que la copie visée. Tous les scénarios de traitement déposaient des messages d'un confrère, **à copie unique**. Consigne : un message peut exister en plusieurs copies (Boîte de réception et Envoyés, même Message-ID) ; un geste fait sur une copie doit se voir sur la ligne, et un parcours de traitement qui passe par la vue chat en dépose un | humain, recette du 2026-11-29 | **E2E-RING-006** (v1, mobile et angular) : réponse en deux copies, « Lire le message complet » sur la copie d'Envoyés puis « Traité » et « Remettre à traiter », puis « Vue email » et « Traité » ; la ligne suit sans rechargement (weda2) | task-501 |
| Un mail de laboratoire portant un HPRIM à deux patients et deux PDF : seul le premier PDF du message était lu, et **chaque** compte rendu le portait. Rattachés, les documents faisaient afficher à la fiche d'un patient le PDF d'un autre patient (weda2, mobile) | L'humain, en recette (task-468) | **E2E-PATIENT-005 v1** (mobile et Angular) : le compte rendu du premier patient, dont le PDF est la seconde pièce du message, entre dans la fiche avec son PDF (relu du serveur), jamais celui de l'autre ; rouge sur la mutation « premier PDF à chaque document » | task-468 |
| Un résultat de biologie marqué par le laboratoire « hors échelle » (`>`, `<`), « très anormal » (`AA`) ou en minuscules passait pour **normal** : absent du widget « biologie anormale » et de la puce « Bio à acquitter », sans marque à l'ouverture ; les compteurs comptaient aussi les documents supplantés ou retirés, et un widget en panne se lisait « aucun résultat » | Revue de la chaîne biologie (task-467), non vu par `/e2e` : tous les résultats anormaux du banc portaient `H` ou `L` | **E2E-BIO-008 v1** (mobile et Angular requis) : seed `cr-bio-hors-echelle` (résultat `>` sans autre marque), le widget montre le patient, la puce liste le message, le résultat ouvert est marqué anormal ; état lu côté serveur. Chemin serveur prouvé par `LaboratoryFlagsEndToEndTests`, rouge sur le code d'avant | task-467 |
| La **gravité** d'un résultat de biologie ne suivait pas le laboratoire sur weda2 : un `AA` hors bornes (INR 5,5 sur 2,0–5,0) s'affichait orange au lieu de rouge, et un `H` très hors bornes passait au rouge par l'écart aux bornes | Recette humaine du 2026-12-15 (task-467), non vu par `/e2e` : aucun scénario n'affirmait la couleur d'une valeur signalée hors bornes, seulement sa présence | **E2E-BIO-009 v1** (mobile et Angular requis) : seed `cr-bio-critique-hors-bornes` (INR `AA` hors bornes, potassium `H` très hors bornes, antérieur au suivi). Prouvé rouge sur weda2 sans le correctif, et sur le mobile par mutation (escalade réinjectée) | task-467 (reprise 3) |
| Après « Tout marquer comme lu » (ou « Vider », ou « Tout marquer comme traité », qui lit les non-lus), weda2 gardait la pastille du dossier jusqu'à 5 min : le serveur servait l'arbre des dossiers depuis son cache, que l'action de dossier n'invalidait pas | nuit e2e du 2026-12-15 (E2E-FOLDER-005 rouge, voie Angular) | **E2E-FOLDER-005 v2** (mobile et Angular requis) : arbre des dossiers relu, mis en cache et affiché, pastille vue, **avant** le geste ; la pastille tombe à zéro sans recharger, puis « Annuler » la rend. Rouge joué seul sur le bug non corrigé (voie Angular, pastille restée à 7), vert sur le correctif. Consigne `etat-initial-en-cache` | task-532 |
| Un mail aux images distantes **déguisées** (`https:\\hôte\…`, URL relative sous un `<base href>`, `\75 rl(` en CSS) les chargeait **à l'ouverture**, sans « Afficher les images » : l'expéditeur savait que le médecin lisait (weda2, mobile). Le blocage décidait sur une regex du texte | Audit de sécurité des contenus reçus (task-470), non vu par `/e2e` : aucun scénario n'observait les requêtes émises | **E2E-DETAIL-007 v1** (mobile et Angular requis) : un mail aux images déguisées, déposé par le parcours ; aucune requête vers l'hôte distant (ni l'image relative) avant le geste, l'image témoin après, jamais le `srcdoc`. Rouge sur le blocage par regex | task-470 |
| Une pièce `text/html` jointe **sous le nom exact du PDF** d'un document médical prenait sa place à l'aperçu (PDF désigné par son nom), et le serveur la servait en `text/html` (weda2, mobile) | Audit de sécurité des contenus reçus (task-470), non vu par `/e2e` : E2E-SECURITY-001 ne testait que la pièce HTML cliquée, pas l'homonyme du PDF | **E2E-ATTACH-003 v1** (mobile et Angular requis) : le PDF du document s'affiche, typé `application/pdf` et commençant par `%PDF-` ; le script de la pièce homonyme ne pose rien dans la fenêtre. Rouge sur le PDF demandé par son nom | task-470 |
| Un mail de laboratoire à **deux patients** (HPRIM à deux résultats) : les deux onglets s'intitulaient « Résultats de biologie », sans patient, et le second résultat passait parfois avant le premier ; les blocs de la vue Biologie ne nommaient aucun patient ; le document s'ouvrait sur « CDA structuré » et ne montrait que le texte, sans les résultats (weda2 ; mobile : aucun patient nommé) | L'humain, en recette de task-468, non vu par `/e2e` : E2E-PATIENT-005 comptait les comptes rendus proposés au rattachement, sans affirmer quel patient chaque document **affiche**. **Consigne** : un parcours sur un mail à plusieurs patients affirme quel patient chaque document affiche (onglet ou en-tête, bloc de biologie), dans l'ordre du fichier, jamais le seul nombre de documents | **E2E-BIO-010 v1** (mobile et Angular requis) : patient de chaque onglet (weda2) ou en-tête (mobile) et de chaque bloc Biologie, ordre du fichier, bouton « HPRIM » et résultats du seul patient du document. Rouge sur le patient absent des blocs Biologie (voie Angular, mutation du code d'avant) | task-534 |
| Un fichier HPRIM `.hpm` joint, déclaré `application/octet-stream` par le laboratoire (le cas courant), **se téléchargeait au clic** au lieu de s'afficher (weda2, mobile) ; déclaré `text/plain`, le mobile le lisait en UTF-8 seul et chaque accent d'un fichier windows-1252 sortait en « � ». Aucun scénario n'ouvrait le fichier brut : E2E-ATTACH-001 ne lisait qu'une ligne de la liste, sur une pièce `text/plain` UTF-8 | L'humain (demande du 2026-12-15) | **E2E-ATTACH-002 v1** (mobile et weda2) : seed `cr-bio-hprim` en windows-1252 déclaré `application/octet-stream`. **Consigne** : un scénario d'aperçu de pièce jointe affirme le **texte lu à l'écran**, avec un caractère accentué, sur un fichier déclaré `application/octet-stream` ; jamais la seule présence de la ligne dans la liste | task-535 |
| Mobile : rechercher puis revenir laissait la boîte de réception sur les **résultats de la recherche**, pagination suspendue (la recherche écrivait dans la liste de la boîte, et Ionic ne rejoue pas `ionViewWillEnter` au retour d'une page poussée) | L'audit de fiabilité de la liste mobile (task-476), non vu par `/e2e` : les scénarios de recherche ouvraient `/mail-search` par `page.goto`, qui recharge l'état | **E2E-SEARCH-016 v1** ajouté (mobile requis, Angular non-applicable : la recherche web s'affiche dans la liste) : boîte, bouton de recherche, un résultat, bouton retour ; la boîte retrouve tous ses messages. Preuve rouge : voir le `## Develop log` de task-476 | task-476 |
| Deux tasks vertes chacune de leur côté rendent la nuit rouge : task-468 durcit le rattachement automatique (clé d'INS) pendant que task-467, sur une autre VM, ajoute un seed (`cr-bio-hors-echelle`) dont la donnée de test viole la règle (clé fausse, sans effet aujourd'hui sous l'OID de test) et un scénario qui lit un « non lu » qu'une suite complète consomme. Le `/e2e` de chaque task ne rejoue que le socle et ses propres scénarios (task-528) | Nuit e2e du 2026-12-16 (E2E-BIO-008 mobile et weda2, E2E-BIO-002 weda2) | **E2E-BIO-008 v2** (pose son non-lu, prouvé rouge après E2E-MAIL-002), **E2E-BIO-002 v2** (nombre lu au serveur), test de garde `E2eFixtureInsKeyTests` (toute INS des données e2e a une clé juste, vu rouge sur 4 jeux). **Consigne** : une task qui durcit une règle d'ingestion ou de validation (INS, rattachement, interprétation) rejoue les scénarios dont les seeds passent par cette règle, par montée de version ou par une nuit d'essai (`nightly.py run --ref …`), sans se limiter au socle | task-537 |
| Recherche de patients (mobile, weda2) : une **seule lettre** partait au serveur, qui la refuse depuis task-472 (400, deux caractères au moins). Le mobile, `catchError` placé après le `switchMap`, rendait la recherche muette jusqu'au rechargement de l'écran ; weda2 affichait le message d'échec à la première lettre. Le `/e2e` de task-472 était vert : aucun scénario ne tapait **sous** le seuil | revue de task-472 (arbitrage au merge) | **E2E-PATIENT-006 v1** (mobile et Angular requis) : une lettre, aucune requête `patients/search` (trafic du navigateur, après le signal positif de la relecture des patients du jour), indication des deux lettres, aucun message d'échec ; le nom complété rend la fiche PAT-TROIS, relue du serveur. Rouge par mutation (seuil retiré). **Consigne** : un seuil de saisie imposé par le serveur se prouve par un scénario qui tape **sous** le seuil, pas seulement au-dessus | task-538 |
| La nuit e2e du 2026-12-17 rouge sur E2E-SESSION-001/002/003 (weda2) : task-471 a ajouté la **personne** à la clé de pool (`ProxySessionPoolKey.Derive`), et le harnais weda2 (`poolKeyOf`, `support/session.ts`) recopiait l'ancienne dérivation. Il relisait les traces `MailboxSessionOpened` sous une clé que le serveur n'écrit plus (« Expected: 1, Received: 0 »). Le `/e2e` de task-471 ne l'a pas vu : la task ne listait pas `client-angular`, et ces scénarios ne sont ni au socle ni créés ou montés de version par elle | nuit e2e du 2026-12-17 (forge-1) | Aucun scénario ajouté : E2E-SESSION-001/002/003 rejoués avec la bonne clé, vus rouges sur l'ancien harnais et verts après. **Consigne** : un harnais qui recopie un calcul du serveur (empreinte, clé, pseudonyme) est **couplé** à ce calcul. Toute task qui change le calcul cherche ses recopies dans les harnais des **deux** clients (`git grep` du séparateur de domaine, par exemple `pool-key`) et joue les scénarios qui s'en servent (`--grep`), même hors socle et même sur un client qu'elle ne liste pas. La recopie cite la méthode du serveur et son séparateur | task-471 / task-541 |
| La vue « Biologie » et « Mails du patient » ne disaient pas ce qui reste à faire : ni document à rattacher, ni résultat à acquitter, alors que la réception les montrait (weda2, mobile pour la vue par étiquette) | BugHunter et contre-analyse du 2026-12-26, non vu par `/e2e` : les parcours affirmaient la **présence** de la ligne dans la vue, jamais ses indications | **E2E-TAG-002 v3** (mobile et Angular requis) et **E2E-PATIENT-004 v2** (Angular requis) : l'indication de la réception, relue du serveur, est lue sur la ligne de l'autre liste. **Consigne** : un parcours qui ouvre une liste autre que la réception affirme aussi une indication de la ligne | task-620 |
| « Traiter les résultats sans anomalie » traitait aussi un résultat reçu **seulement en PDF ou en texte**, dont l'application n'avait lu aucune valeur : un résultat anormal quittait « À traiter » sans avoir été lu (weda2, mobile) | Lecture du code pendant la rédaction de la fiche d'aide (task-630), non vu par `/e2e` : E2E-TRIAGE-006 v1 et le test d'intégration ne déposaient que des résultats **lus**. Consigne : un tri « sans X » s'éprouve aussi sur une donnée où X est **inconnu**, pas seulement absent ou présent | **E2E-TRIAGE-006 v2** (mobile et Angular requis) : message `--kind bio-pdf` (HPRIM sans ligne `RES|`, avec son PDF), à traiter avant et après le geste, relu du serveur | task-636 |
| Un compte rendu de biologie marqué « résolu » par erreur n'avait **plus aucun bouton** (weda2) : il restait hors de « Bio à acquitter » sans retour possible, alors que le serveur accepte une nouvelle action et que le mobile l'offrait encore | L'humain (demande de task-639), non vu par `/e2e` : les parcours d'acquittement (E2E-BIO-001, 003, 004, RING-002) s'arrêtaient à « Marquer comme résolu ». Aucun ne jouait un geste **après**, donc la perte des boutons n'a rien rougi. **Consigne** : un parcours qui ferme un suivi clinique (résolu, traité, supprimé) a son pendant qui revient sur ce geste, relu du serveur | **E2E-BIO-013 v1** (mobile et Angular requis) : « Marquer comme résolu », puis « Rouvrir » qui n'enregistre rien, puis « Rappel patient » qui remet à acquitter et à traiter, les deux actes gardés avec leur auteur | task-639 |

---

### attente-satisfaite-par-un-placeholder — « visible » n'est pas « chargé » quand un élément vide porte le même testid
- **Piège** : pour attendre le corps du mail, `E2E-DETAIL-002` (mobile) attendait
  `mail-body-html` ou `mail-body-plain` **visible**. Pendant le chargement (détail ouvert avec le
  `MailDto` de la liste, contenu pas encore arrivé), le composant rendait un `<pre
  data-testid="mail-body-plain">` **vide**, que son padding rend « visible », **et** l'état
  « Aucun contenu disponible ». L'attente passait à 50 ms, avant toute réponse, et le contrôle
  suivant voyait l'état vide. Le test était rouge selon la vitesse du contenu (3/3 sur la
  combinaison task-331 + task-348, vert sur chacune seule), et l'écran montrait vraiment un
  courrier vide pendant un instant.
- **Consigne** : une attente de chargement porte sur le **contenu attendu**, pas sur la
  visibilité d'un conteneur : `toContainText(/\S/)` ou le texte seedé. Un `toBeVisible()` ne
  suffit jamais sur un élément qui peut être rendu vide. Côté composant, un état « vide » ne se
  rend que sur une donnée **chargée** et vide, et un placeholder de chargement a son propre
  `data-testid` (`mail-body-loading`).
- **Preuve** : test de composant « squelette pendant le chargement, ni état vide ni corps vide »
  rouge sur l'ancien `mail-body` (`squelette: Expected null not to be null`), vert après.
  `E2E-DETAIL-002` rouge 3/3 en `--serve-only` avant, vert après.
- **Origine** : task-348
- **Occurrences** : 1

### check-sur-composant-ds — `check()` échoue sur `ds-radio-button` / `ds-checkbox` (weda2 sans zone.js)
- **Piège** : `locator.check()` clique, puis vérifie **aussitôt** que l'état a changé. Un composant
  du design system porte `role="radio"` ou `role="checkbox"` et `aria-checked` sur son hôte, et
  weda2 rend sans zone.js : `aria-checked` ne change qu'au tick de rendu suivant. Playwright
  conclut « Clicking the checkbox did not change its state », alors que l'instantané de la page
  montre l'élément `[checked]`. Un `<input type="radio">` natif, lui, change de façon synchrone :
  le test passait avant la refonte au design system.
- **Consigne** : sur un composant `ds-*`, `await x.click()` puis
  `await expect(x).toBeChecked()`, qui attend. `check()` reste réservé aux contrôles natifs.
- **Preuve** : E2E-WEDA-002 rouge aux deux essais avec `check()` (task-364), vert avec
  `click()` + `toBeChecked()`.
- **Origine** : task-364
- **Occurrences** : 1

### plafond-userip-du-banc — chaque test consomme des connexions IMAP qui vivent 5 min
- **Piège** : le filet joue tous ses tests avec **un** praticien, depuis **une** IP. Chaque test
  ouvre une nouvelle session navigateur, donc un nouveau `Client-Session-Id` : api-mail ouvre une
  connexion IMAP neuve, parfois une par réplica, plus la voie d'écriture d'un envoi, et la garde
  `ImapIdleTimeout` (5 min). Une voie de ~35 tests en ~5 min empile environ 100 connexions.
  Au-delà de `mail_max_userip_connections`, Dovecot coupe les connexions neuves : `SocketException
  10053` en plein TLS côté api-mail, puis 500/503 sur dossiers et quota. Le **dernier** fichier
  joué tombe, sur un test différent à chaque run. Ça ressemble à du flaky, et c'est un plafond.
- **Consigne** : un rouge « le dossier INBOX est ouvert » / « Quota non disponible » en fin de
  suite se diagnostique dans Seq (`IO error connecting to IMAP server`). On compte les
  `🌱 New ImapClient` depuis le début de la voie et on les compare au plafond. Quand la suite
  grandit, relever le plafond du banc (`src/AppHost/dovecot/dovecot.conf`). Le phénomène de
  fond, l'empilement des sessions, est un sujet produit (task-365).
- **Calcul du plafond** : depuis task-472, api-mail garde 3 sessions par **personne**, par boîte et par réplica. Une boîte
  partagée consomme donc 5 réplicas × 3 × le nombre de personnes, plus l'outillage e2e. Un scénario qui ajoute une personne sur la
  boîte du praticien refait ce calcul face à `mail_max_userip_connections` (50 depuis le 2026-12-27).
- **Autre signature** : `ImapProtocolException: The IMAP server has unexpectedly disconnected` dans `AuthenticateAsync` de
  l'outillage e2e, sur une dizaine de tests de suite, puis retour au vert seul après environ 5 min. Compter les connexions simultanées
  dans le journal de Dovecot (`docker logs`), que ni `/e2e` ni la nuit ne conservent.
- **Preuve** : nuit du 2026-12-27, 12 rouges mobiles à un plafond de 30 ; rejeu vert à 50, pic mesuré à 31 pendant les tests de boîte
  partagée (api-mail #456). task-364, deux runs rouges à 107 et ~100 connexions neuves (Seq, 2026-10-10
  21:17 et 21:23 UTC). Plafond relevé de 100 à 1000 (api-mail `ca7e9e0a`) : les deux voies sont
  vertes au run suivant.
- **Origine** : task-364 (signature déjà vue sur task-353 et task-356, alors à un plafond de 10)
- **Occurrences** : 4

### assertion-sans-cas-declencheur — une mesure de mise en page verte sur une donnée qui ne la sollicite pas
- **Piège** : E2E-DETAIL-004 affirme « un seul défilement dans la zone de lecture ». Le contrôle
  compte bien les régions défilantes dans un vrai navigateur. Mais le compte rendu seedé, à
  1366×768, n'est pas assez haut pour produire un double défilement : avec `min-height: 60vh`
  remis sur le cadre (la régression visée), le cadre grandit, seule la zone extérieure défile,
  et le test reste vert. L'assertion est juste. C'est la donnée qui ne déclenche jamais le cas.
- **Consigne** : une assertion de mise en page (défilement, débordement, position) se prouve par
  mutation **avec une donnée qui sollicite le cas** : document plus haut que la zone, ou viewport
  assez bas. Si la mutation survit, on change la donnée ou la fenêtre, pas l'assertion.
- **Preuve** : task-364, mutation A (`min-height: 60vh` sur `.mail-body-html`) verte en
  `--serve-only`. Mutation B (redéploiement neutralisé), sur le même test, rouge comme attendu.
- **Origine** : task-364 (revue), task-552 (E2E-MAILBOX-008, fenêtre basse après bandeau)
- **Occurrences** : 2

### retarder-une-requete-sans-casser-l-authentification — `page.route` + `continue` court-circuite les routes des fixtures
- **Piège** : pour cliquer « avant la fin du chargement », un test retarde la réponse du contenu
  avec `page.route(…, route => … route.continue())`. Côté mobile, les fixtures injectent
  l'authentification du banc par **`context.route`** (`support/headless.ts`). Une route de page
  passe avant, et `continue()` envoie la requête **sans** les en-têtes des fixtures : réponse
  **401**, puis « Votre session a expiré ». Repasser par `route.fallback()` ne suffit pas non plus.
  L'app redemande le contenu (rafraîchissement temps réel), la requête retardée est abandonnée,
  et le `continue` des fixtures lève « Route is already handled! ».
- **Consigne** : pour simuler une connexion lente, ralentir **le réseau**, pas une requête :
  `const cdp = await page.context().newCDPSession(page)`, puis
  `cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 3000, downloadThroughput: -1, uploadThroughput: -1 })`,
  et `latency: 0` une fois le geste fait. On ne pose de `page.route` que pour **remplacer** une
  réponse, jamais pour la faire suivre.
- **Preuve** : task-350, E2E-DETAIL-001 v2. Le 401 sur `…/emails/content/8` est lu dans la trace.
  Avec la latence CDP, le test est vert sur le correctif et rouge sur le bug réinjecté, sur les
  deux clients.
- **Origine** : task-350
- **Occurrences** : 1

### etat-decide-a-l-analyse-attendu-cote-serveur — une attente côté serveur d'un état posé à l'analyse fait d'abord analyser le message
- **Piège** : les tags système Biologie (task-456) sont décidés quand le message est **analysé** (`enrich`), c'est-à-dire
  quand une app l'affiche. Le test weda2 de E2E-TAG-002 et E2E-TAG-003 attendait la vue « Biologie » côté serveur
  **avant** que l'écran n'ait affiché la boîte, en relisant seulement les en-têtes (`mailBySubject`). Personne ne
  demandait l'analyse : la vue est restée vide pendant les 180 s, aux deux essais des deux tests. Le test mobile du
  même scénario était vert, parce que son aide (`OtherDevice.waitForTags`) appelle `enrich/sync` comme l'app qui
  affiche le message.
- **Consigne** :
  - une aide e2e qui attend côté serveur un état décidé à l'analyse (tags système, documents, biologie, patient)
    commence par faire analyser le message (`POST …/emails/enrich/sync` avec son uid), comme le ferait l'app qui
    l'affiche ;
  - les aides des deux clients pour un même scénario font **les mêmes appels** au serveur. Recopier l'aide de l'autre
    client plutôt que la réécrire.
- **Preuve** : voie Angular de task-456, E2E-TAG-002 et E2E-TAG-003 rouges (« est dans la vue BIOLOGIE, côté serveur »,
  attente de 180 s épuisée), voie mobile verte sur le même backend.
- **Origine** : task-456 (`/e2e`)
- **Occurrences** : 1

---

### disparition-lue-sur-une-marque-derivee — « Le message quitte la liste » se lit sur la ligne, pas sur sa marque
- **Piège** (task-462, revue anticipée) : E2E-FOLLOWUP-001 affirmait « le message quitte « À traiter » » par la
  disparition du bandeau (mobile) ou de la marque « Sans réponse » (weda2). Or la marque tombe dès que le rappel n'est
  plus revenu, même si la ligne reste dans la liste : l'assertion ne pouvait pas rougir sur le défaut qu'elle nommait.
- **Consigne** : une sortie de liste s'affirme sur la **ligne** elle-même, désignée par une donnée stable (son objet),
  après le geste et avant les relectures serveur ; jamais sur un élément dérivé d'un état que le geste change aussi.
- **Preuve** : voir le `## Develop log` de task-462, reprise 1 (mutations e2e).
- **Origine** : task-462 (/review --code)
- **Occurrences** : 1

---

### identifiant-fige-partage-entre-voies — Un identifiant fixe envoyé au backend se croise quand les deux voies jouent ensemble
- **Piège** (task-519, /develop) : les deux suites jouaient leur « autre appareil » (`OtherDevice`, `support/e2e-backend.ts`)
  sous le même `Client-Session-Id` fixe, `e2e-autre-appareil`. Le backend lie un identifiant de session à la **première**
  boîte qu'il ouvre, et refuse en 409 le même identifiant présenté avec une autre. Seules, les voies ne se voyaient pas ;
  jouées en même temps sur le même backend (`npm run e2e:headless:all`), la première liait l'identifiant à sa boîte et
  l'autre recevait 409 : 32 parcours mobiles rouges (« lecture de l'INBOX : HTTP 409 »), la voie Angular verte.
- **Consigne** : tout identifiant **fixe** qu'une suite envoie au backend (session, client, appareil, clé de cache) porte
  la voie de la suite (`SUITE_LANE`). Les identités viennent du manifeste de la voie, jamais d'une constante partagée.
  Avant d'ajouter une constante à un en-tête ou à une route, chercher la même dans la suite de l'autre client.
- **Preuve** : run concurrent rejoué après le suffixe de voie, voir le `## Develop log` de task-519.
- **Origine** : task-519 (/develop)
- **Occurrences** : 1

### orchestrateur-sourd-aux-signaux — Une suite jouée par `spawnSync` rend l'orchestrateur sourd, et un groupe détaché survit à son arrêt
- **Piège** (task-519, revue anticipée, B1) : les lanceurs `run.mjs` (mobile et weda2) jouaient leur suite Playwright par
  `spawnSync`. La boucle d'événements est alors bloquée, et un gestionnaire `process.on('SIGTERM')` ne s'exécute qu'à la
  fin de la suite. Arrêtée par l'autre voie (délai, montage tombé, signal), la voie Angular ne démontait donc rien.
  L'arrêt forcé qui suivait tuait le groupe de l'orchestrateur, mais pas weda2, lancé `detached` dans **son propre
  groupe** : il gardait 4200, et chaque run suivant du couloir tombait au pré-vol. Sur forge-1, ancien code : orchestrateur
  mobile encore vivant 150 s après SIGTERM, 4200 tenu par `nx run-executor` (groupe de weda2).
- **Consigne** : un orchestrateur qui doit réagir à un signal joue ses commandes longues par `spawn` (asynchrone), et
  tient chaque processus qu'il lance dans `children`. `teardown()` tue chaque **groupe** (`process.kill(-pid)`) qu'il a
  créé. Le pré-vol et le contrôle d'après démontage listent **tous** les ports du run, ceux de l'autre voie compris.
  Un arrêt se prouve sur Linux : sous Windows, `taskkill /T` tue l'arbre et masque le défaut.
- **Preuve** : forge-1, SIGTERM à l'orchestrateur mobile pendant les deux suites. Nouveau code : sortie en 65 s,
  4200 / 47399 / 5052 / 8100 libres, aucun reste. Voir la reprise 1 du `## Develop log` de task-519.
- **Origine** : task-519 (/review --code, reprise 1)
- **Occurrences** : 1
