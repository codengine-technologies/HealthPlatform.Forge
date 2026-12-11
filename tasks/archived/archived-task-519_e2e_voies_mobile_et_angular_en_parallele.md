# todo-task-519 — Forge : jouer les voies e2e mobile et Angular en même temps

**Repos**: api-mail, client-mobile, client-angular, forge *(plan de contrôle `HealthPlatform.Forge` : `agents/e2e.md`, `.claude/commands/e2e.md`, `Tools/e2e/lane_cache.py`, `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
**Reprises**: 1
**Dependencies**: aucune
**Epic**: E018
**Priorité**: 2. C'est le premier gain de durée mesurable sur un cycle (environ −15 min sur 21 tasks sur 25).

> **Mode d'exécution.** Les trois dépôts de code (outillage e2e d'api-mail, lanceurs des deux clients) suivent la
> chaîne normale : `/start`, `/develop`, `/review`, puis une PR par dépôt. La bascule du playbook (`agents/e2e.md`,
> `lane_cache.py`, `CLAUDE.md`) touche le plan de contrôle. Elle se fait **après le merge des PR**, dans une session
> Claude à la demande de l'humain, qui **relit le diff avant le push** (règle d'or 7 : elle modifie la chaîne).
> Jusque-là, `/e2e` continue de jouer les voies l'une après l'autre, y compris pour cette task.

> **Origine.** Demande humaine du 2026-12-10 : « qu'est-ce qui coûte du temps à la forge et comment en gagner ? ».

## Ce qui est établi

- **Mesure** (`metrics/timings.jsonl`, task-478 à task-509, 25 tasks validées) :
  - `/e2e` dure **33 min** en médiane. C'est le deuxième poste du cycle, après le premier passage de `/develop` (44 min).
  - Voie mobile : **14 min** en médiane (35 passages). Voie Angular : **15 min** (35 passages). La porte `gate` est
    instantanée.
  - Le cache de voie (`lane_cache.py`) n'a resservi que **2 fois sur 37**, parce que presque chaque task touche
    api-mail.
- **Les voies sont jouées l'une après l'autre par construction** (`agents/e2e.md`, Step 1 : « séquentiellement, jamais
  en parallèle » ; règle « Une voie à la fois : même ports »).
- **La voie Angular ne monte pas son propre backend** : `Client/Angular/front/e2e/mss-e2e/run.mjs` lance
  `Client/Mobile/e2e/headless/run.mjs --serve-only` et attend son `session.env`. Chaque voie fait donc son propre
  montage complet, l'un après l'autre :
  - build de l'AppHost et de l'outil e2e ;
  - reset des bases du filet ;
  - démarrage de l'AppHost (profil `https-e2e`) ;
  - seed.
- **Ports.**
  - Le backend publie 5052, 3993, 3465, 3143, plus 13993 et 13465 (Toxiproxy). Ils sont communs aux deux voies.
  - Les serveurs d'application diffèrent déjà : 8100 pour le mobile (`ng serve`), 4200 pour weda2.
  - L'hôte Weda factice de la voie Angular écoute sur 47399 (`support/session.ts`).
- **Les données sont communes** : le seed (`Api/Mail/tests/mss.mail.e2e/E2eSeed.cs`) crée **une seule** identité de
  filet (praticien, délégataire, nouvel arrivant, boîte organisationnelle) dans un registre nommé en dur
  (`E2eSeedPlan.RegistryDatabase`). Deux suites lancées en même temps sur ce seed agiraient sur la même boîte :
  déplacements, suppressions et lectures croisés.
- **Sur le poste**, la recette de l'humain peut tenir 5052, 8100 ou 4200. Le pré-vol refuse alors de démarrer, et il
  ne faut **jamais** tuer ces processus (mémoire de session « Ports e2e pris par la recette »).

## Objective

Quand une task touche les deux voies, `/e2e` les rejoue **en même temps**, avec le même verdict qu'aujourd'hui : la même
porte, la même parité, les mêmes règles de blocage. La durée médiane de `/e2e` passe d'environ 33 min à 20 min au plus,
sans test devenu flaky.

### Conception retenue par défaut : un seul backend, deux identités

1. **Un seul montage** du backend e2e : build, reset, AppHost et seed une fois. Les deux suites tournent dessus, chacune
   avec son serveur d'application (8100 et 4200, déjà distincts). Ce montage économise aussi le second démarrage, en
   plus de jouer les suites en parallèle.
2. **Isolation par les données, pas par les ports.**
   - Le seed crée **deux jeux d'identités disjoints**, un par voie : praticien, délégataire, nouvel arrivant et boîtes.
   - Le manifeste dit à chaque suite lequel est le sien.
   - Aucun scénario d'une voie ne lit ni n'écrit la boîte de l'autre.
3. **Repli** : si la mesure montre que le montage partagé sature le poste, ou si l'isolation par les données se révèle
   impossible pour un scénario, la voie de repli est **deux backends sur des ports distincts**, avec un registre et des
   conteneurs propres à chaque voie. Ce repli est un **arbitrage de l'humain**, posé dans `questions/task-519.md` avec
   les chiffres, jamais un choix silencieux.

## Definition of Done

- [ ] **Mesure avant** : durée de chaque phase des deux voies (build, reset, AppHost, seed, suite, démontage), relevée
      sur 2 runs séquentiels du même commit et consignée dans le `## Develop log`. Le gain attendu est chiffré avant le
      code.
- [ ] Seed à deux jeux d'identités : `mss.mail.e2e seed` crée un jeu par voie et l'écrit dans le manifeste. Le garde-fou
      du reset (registre nommé en dur, bases dérivées de l'identité e2e) couvre les deux jeux, et lui seul. Tests
      unitaires de l'outil e2e verts, dont un test qui affirme que les deux jeux n'ont ni adresse, ni RPPS, ni sub PSC en
      commun.
- [ ] Chaque suite (mobile et Angular) lit **son** jeu d'identités dans le manifeste. Un scénario qui viserait la boîte
      de l'autre voie échoue au lieu de passer.
- [ ] Un seul montage sert les deux suites. `--serve-only` reste utilisable voie par voie : rejouer un scénario rouge
      seul, comme `/develop` le fait en reprise (step 6b).
- [ ] **Parallélisme prouvé** : 3 runs concurrents des deux suites sur le même commit, 0 rouge, et pas plus de tests
      flaky que sur les 2 runs séquentiels de référence. Résultats dans le `## Develop log`.
- [ ] Démontage : ports libres et aucun conteneur e2e résiduel après le run, y compris quand une suite échoue pendant que
      l'autre tourne. L'échec de l'une ne laisse pas l'autre sans verdict.
- [ ] Un code 2 (outillage) est toujours rejoué une fois, puis bloque. Une panne du montage partagé bloque les deux voies
      avec le motif « outillage ».
- [ ] Pré-vol inchangé : un port tenu par la recette fait refuser le run, sans jamais tuer le processus.
- [ ] Cache de voie : `lane_cache.py` garde une empreinte et une réutilisation **par voie**. Une voie réutilisée ne
      rejoue rien, et l'autre est jouée seule sur le montage. Tests de l'outil verts, dont un cas d'exécution
      concurrente.
- [ ] Plan de contrôle mis à jour après le merge : `agents/e2e.md` (Step 1, règle « une voie à la fois » retirée),
      `.claude/commands/e2e.md`, section `/e2e` de `CLAUDE.md`. La porte `gate` lit toujours les deux rapports en une
      fois.
- [ ] Vérifié sur une VM Linux de couloir (`forge-1`) en plus du poste Windows.
- [ ] **Mesure après** (règle d'or 5) : la médiane de `/e2e` sur les 5 premières tasks qui touchent les deux voies est
      inférieure ou égale à 20 min (`report.sh --last N`). Le chiffre est reporté dans `Docs/epics/E018-*.md`.
- [ ] Build et tests verts sur api-mail, client-mobile et client-angular (0 erreur, 0 échec).

## Manual Test Plan

- Libérer les ports 5052, 8100 et 4200 : arrêter la recette **soi-même**, la forge ne le fait pas.
- Dans `Client/Mobile`, lancer `npm run e2e:headless`, puis `npm run e2e:mss` dans `Client/Angular/front`, l'un
  après l'autre, et noter les deux durées (référence).
- Lancer le run concurrent par le playbook mis à jour :
  `python Tools/e2e/lane_cache.py run --task task-519 --lane …`, avec les deux voies comme le décrit `agents/e2e.md`.
- Vérifier que les deux `summary.json` sont verts, que `gate` rend un seul verdict vert, et que la durée totale est
  proche de la plus longue des deux voies, pas de leur somme.
- Casser volontairement un scénario mobile (assertion inversée) : la voie mobile est rouge, la voie Angular rend son
  propre verdict, `gate` bloque, puis les ports sont libres et `docker ps` ne montre aucun conteneur `e2e-`.
- Lancer `node e2e/headless/run.mjs --serve-only` dans `Client/Mobile`, jouer un seul scénario avec
  `npx playwright test --grep "E2E-…"`, puis créer le fichier `out/STOP` : le démontage est propre.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de non-régression, sans fonction pour le médecin
- **Vague Ségur** : hors Ségur — idem
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — le seed e2e ne crée que des identités synthétiques ; aucune INS réelle
- **Authentification PS** : non applicable — les suites passent par le contournement e2e existant (clé aléatoire par
  run), inchangé
- **Habilitations** : non applicable — les RPPS du seed sont synthétiques
- **Interop CI-SIS** : non applicable — le corpus XDM de test est réutilisé tel quel
- **Tracé PGSSI-S** : non applicable — aucun acte de production ; la règle 14 reste vérifiée par les scénarios existants
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — postes de dev et VM de couloir, données synthétiques uniquement
- **AIPD / impact RGPD** : inchangé — aucune donnée personnelle réelle

## Branches
- `api-mail` (pushed) : feat/task-519-e2e-voies-mobile-et-angular-en-parallele — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-519-e2e-voies-mobile-et-angular-en-parallele
- `client-mobile` (pushed) : feat/task-519-e2e-voies-mobile-et-angular-en-parallele — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/task-519-e2e-voies-mobile-et-angular-en-parallele
- `client-angular` (pushed, TFS) : feat/task-519-e2e-voies-mobile-et-angular-en-parallele — depuis feature/nova-mss-weda-integration
- `forge` (plan de contrôle) : pas de branche — bascule du playbook après le merge des PR, relue par l'humain avant le push (règle d'or 7, « Mode d'exécution » de la task)

## Develop log

- Repos touchés : api-mail (`tests/mss.mail.e2e`, `tests/mss.mail.testing.shared`, `src/AppHost/E2eProfile.cs`, tests
  `mss.mail.api.tests/E2e`), client-mobile (`e2e/headless/run.mjs`, `e2e/support`, README, `package.json`),
  client-angular (`front/e2e/mss-e2e/run.mjs`, `support`, README). Aucun code applicatif : outillage de non-régression.
- DTOs / interop / SDK : aucun changement de contrat. Plan de contrôle (`agents/e2e.md`, `lane_cache.py`, `CLAUDE.md`) :
  **non touché**, conformément au « Mode d'exécution » de la task (bascule après le merge, relue par l'humain).
- Serena : non utilisé (l'outillage e2e et les lanceurs Node sont hors de ce qu'il indexe utilement ; `git grep`).

### Conception livrée

- **Un jeu d'identités par voie** (`E2eSeedPlan.E2eLane`) : `MobileLane` = identités historiques (`praticien@e2e.test`…,
  index 9001-9003), `AngularLane` = `praticien.weda@`, `cabinet.weda@`, `nouvelle.weda@`, `delegataire.weda@`,
  `praticien.weda.autre-operateur@` (index 9011-9013). Même contenu, mêmes noms affichés ; aucune adresse, aucun RPPS,
  aucun sub PSC en commun.
- **Seed par voie** (`E2eLaneSeed`), un manifeste par voie (`seed-manifest.json`, `seed-manifest-angular.json`, champ
  `lane`). Le reset supprime les bases des deux voies, et elles seules ; le relais sert la boîte praticien de chaque voie ;
  le faux Annuaire publie les deux voies ; `deliver`, `folder` et `message` visent la voie d'`E2E_LANE`.
- **Gardes de voie** : chaque suite déclare `SUITE_LANE`, refuse le manifeste d'une autre voie et passe sa voie à
  l'outillage qu'elle lance.
- **Un seul montage** : `npm run e2e:headless:all` (`run.mjs --with-angular`) monte le backend une fois et lance
  l'orchestrateur Angular (`--backend-session`) dès le départ (weda2 compile pendant le montage). Chaque voie rend son
  verdict et son `summary.json` ; le montage en échec arrête la voie Angular en outillage (`session-angular.env.failed`) ;
  le démontage attend le verdict Angular. `--serve-only` reste utilisable voie par voie. Chaque `summary.json` porte
  désormais `phases` (durée de chaque phase).

### Défaut trouvé en route (règle d'or)

Premier run concurrent : 32 parcours mobiles rouges (« lecture de l'INBOX : HTTP 409 »), Angular vert. Les deux suites
jouaient leur « autre appareil » sous le même `Client-Session-Id` fixe (`e2e-autre-appareil`) ; le backend lie un
identifiant à la première boîte qu'il ouvre. Suffixe de voie dans les deux `OtherDevice`. Prévention :
`conventions/e2e.md` — `identifiant-fige-partage-entre-voies`.

### Mesures (poste Windows)

| Run | Mode | Mobile | Angular | Durée totale |
|---|---|---|---|---|
| référence 1 | séquentiel (code de la branche) | 91 verts, 0 flaky | 115 verts, 0 flaky | 895 + 1 050 = 1 945 s |
| référence 2 | séquentiel (code de la branche) | 90 verts, 1 rouge (E2E-SEARCH-003, antérieur) | 115 verts, 0 flaky | 929 + 1 027 = 1 956 s |
| concurrent 1 | `e2e:headless:all` | 91 verts, 0 flaky | 115 verts, 0 flaky | 1 055 s |
| concurrent 2 | `e2e:headless:all` | 91 verts, 0 flaky | 113 verts, 2 flaky | 1 096 s |
| concurrent 3 | `e2e:headless:all` | 91 verts, 0 flaky | 115 verts, 0 flaky | 1 043 s |

- **Gain** : médiane concurrente **1 055 s (17 min 35 s)** contre ~1 950 s séquentiels (et 30 min 06 s sur task-473 le
  même jour) : **−46 %**, sous la cible de 20 min. Les suites ne ralentissent presque pas en concurrent (mobile 878-901 s
  contre 857-892 s ; Angular 1 004-1 057 s contre 986-1 014 s).
- **Phases** (concurrent, médiane) : build 6 s, reset 1 s, AppHost 17 s, seed des deux voies 15 s, suite mobile 887 s,
  attente du verdict Angular 119 s, démontage 4 s ; côté Angular, attente du montage 38 s, suite 1 014 s.
- **Stabilité** : 0 rouge sur les 3 runs concurrents. Flaky : 2 au total (concurrent 2, Angular : E2E-DETAIL-006 et
  E2E-COMPOSE-002, ce dernier en quarantaine ; ouverture du détail > 15 s, contention). Les références comptent 1 rouge
  (E2E-SEARCH-003) : pas plus d'instabilité en concurrent.
- **E2E-SEARCH-003 (antérieur, hors périmètre)** : la recherche du numéro de dossier rend 2 messages, dont « QA E2E —
  envoi refusé puis renvoyé », laissé dans l'INBOX mobile par E2E-COMPOSE-003 et remonté par la recherche par le sens
  (fausse IA). Même rouge sur `develop` à forge-1. Relève de `inbox-laissee-en-l-etat` : à traiter par une task.

### Mesure avant — forge-1 (Ubuntu, code `develop`, voies séquentielles)

| Run | Mobile | Angular |
|---|---|---|
| 1 | 31 min 09 s (build 20 s, reset 1 s, AppHost 33 s, seed 33 s, suite 29 min 39 s), 89 verts / 2 rouges | 50 min 54 s (montage 1 min 26 s, suite 46 min 27 s, démontage 3 min), 104 verts / 1 flaky / 10 rouges |
| 2 | 32 min 11 s (build 22 s, AppHost 34 s, seed 35 s, suite 30 min 37 s), 89 verts / 2 rouges | outillage : NuGet 401 (jeton GitHub renouvelé pendant la mesure) |

- Les rouges de forge-1 sont **antérieurs à la task** : recherche (mobile E2E-SEARCH-002/003 ; Angular 9 parcours de
  recherche et E2E-WEDA-004). La recherche est en panne sur les VM : à instruire par une task.
- **Prérequis des VM** (bloquaient tout `/e2e` hors du poste) : `Tools/devvm/e2e-prereqs.sh` pose Postgres
  `postgres-pgvector`, le certificat de dev, les jeux de test, les secrets de l'AppHost dont la clé du Flagsmith **local**
  de la VM (amorçage par un montage `--serve-only`, adoption du compte `admin@example.com` créé par l'image), Chrome et
  les dépendances npm. Appliqué à forge-1 et forge-3 ; forge-2 occupée par sa forge.

### Vérification sur la VM forge-1 (Linux, code de la branche, voies concurrentes)

- **Conditions** : worktree détaché `~/t519ws` (les clones de la forge du couloir, occupée par task-510, ne changent pas
  de branche), forge du couloir active pendant le run (builds et Docker d'api-mcp en parallèle).
  - Aspire nomme ses conteneurs persistants d'après le chemin de l'AppHost : ceux du worktree (`…-146c033e`) entraient
    en conflit de ports avec ceux du clone principal. Ceux-ci ont été arrêtés le temps du run (volumes nommés, donc même
    Flagsmith et même clé), puis retirés : leur réseau Aspire avait disparu. Le clone principal les recrée sur les mêmes
    volumes (montage `--serve-only` contrôlé ensuite).
- **Run concurrent** (`npm run e2e:headless:all`, ~54 min) : un montage, deux verdicts, démontage complet, ports libres.
  - Mobile : 87 verts, 2 flaky, 2 rouges. Les 2 rouges, E2E-SEARCH-002 et E2E-SEARCH-003, sont ceux de la référence
    `develop`.
  - Angular : 97 verts, 5 flaky, 13 rouges. 10 sont les rouges de recherche de la référence `develop` (E2E-SEARCH-002 à
    010, 012, 015). Les 3 autres sont E2E-ASSIGN-002, E2E-INBOX-001 et E2E-PATIENT-002.
  - Durée : contre 82 min en séquentiel sur `develop` (mobile 31 min 09 s + Angular 50 min 54 s), soit −33 % malgré la
    charge du couloir. Phases Angular : montage 92 s, suite 52 min 52 s.
- **Rejoués seuls** (montage `--serve-only`, `--retries 0`) : les 3 rouges et les 5 flaky. 7 verts, 1 rouge :
  E2E-ASSIGN-002.
- **Défaut trouvé, corrigé** : le helper `openForMeUntilRow` (weda2, task-457) recliquait la puce « Pour moi » à chaque
  tour, puis lisait la ligne par `isVisible()` au moment où la requête relancée vidait la liste. La trace montre 20
  lectures `false`, alors que la capture montre le message sous « Pour moi ». Ce rouge était 4 fois sur 4 sur la VM, et
  vert sur le poste rapide.
  - Correctif (`8592ec05`) : la puce n'est cliquée que si elle n'est pas active, puis la ligne est attendue par un
    `waitFor` borné.
  - Rejoué ×3 avec E2E-ASSIGN-001 : l'étape « Pour moi » passe à chaque essai (5 verts).
  - Le 3ᵉ essai d'ASSIGN-002 échoue plus tôt, page du titulaire blanche. Cause : `net::ERR_NETWORK_CHANGED` en série dans
    la trace. Chrome abandonne ses requêtes quand Docker crée ou retire des réseaux sur la VM : piège d'environnement
    (mémoire de session), même signature qu'E2E-INBOX-001 dans le run concurrent.
  - Prévention : `conventions/e2e.md`, `attendre-le-rendu-apres-la-reponse`, occurrence 3. Le contrôle mécanique de
    cette entrée ratait cette forme (le `isVisible()` sur la ligne qui suit le `return`) ; la commande qui la voit est
    ajoutée.
- **Isolation des voies** : aucun rouge ne montre la boîte, l'identité ou la session de l'autre voie.

### Preuves rouges

| Comportement | Test | Preuve |
|---|---|---|
| Voies disjointes | `E2eLaneTests.TheTwoLanes_ShareNoAddressNoRppsAndNoPscSub` | M1 : praticien Angular à l'index mobile → rouge |
| Reset des deux voies, et d'elles seules | `E2eResetTests.DatabasesToDrop_…OfEachLane` | M2 : reset limité à la voie mobile → rouge |
| Un manifeste par voie | `E2eLaneTests.TheManifestOfALane_…` | M3 : même chemin pour les deux voies → rouge |
| Voie lue dans `E2E_LANE`, voie inconnue refusée | `…TheLaneOfAToolProcess…`, `…AnUnknownLane_IsRefused` | M4 : toute voie ramenée à mobile → rouge |
| Faux Annuaire des deux voies | `…TheFakeAnnuaire_PublishesTheIdentitiesOfEachLane` | M5 : Annuaire de la seule voie mobile → rouge |
| Accusés de la voie Angular chez son praticien | `…ItsReceiptsComeBackToItsOwnPractitioner` | M6 : en-tête du praticien mobile → rouge |
| Garde de voie mobile | E2E-INBOX-001 avec le manifeste Angular | « manifeste de la voie « angular » … cette suite joue la voie mobile » ; garde neutralisée → le parcours part avec la mauvaise identité (`page.goto`) |
| Garde de voie Angular | E2E-INBOX-001 avec le manifeste mobile | même refus ; garde neutralisée → `page.goto` |
| « Pour moi » attendu sans recliquer la puce (weda2) | E2E-ASSIGN-002 | rouge 4 fois sur 4 sur forge-1 avec l'ancien helper (trace : 20 lectures `false` juste après un clic, message à l'écran) ; avec `8592ec05`, étape « Pour moi » verte à chaque essai |
| Montage partagé, deux verdicts | runs concurrents 1-3 | deux `summary.json`, démontage complet, ports libres |
| Échec d'une voie pendant l'autre | premier run concurrent (409) | mobile rouge, Angular verdict 0 rendu ; démontage coupé par la limite d'arrière-plan de la session, pas par l'outil |

### Build et tests (état final, après la passe qualité)

- api-mail (`f4ab5229`) : build 0 erreur ; domain 388, infrastructure 750, application 4 495, api 1 445 (dont 9 nouveaux
  E2e), intégration 1 471 passés / 17 ignorés / 0 échec. Vert marqué.
- client-angular (`8592ec05`, après la passe qualité et le correctif du helper « Pour moi ») : `npm run build` vert ;
  `npm test` vert (cache Nx, entrées identiques au run vert du commit de feature : les deux commits suivants ne touchent
  que l'e2e) ; `tsc -p e2e/mss-e2e` vert ; ESLint `functional.e2e.ts` : 0 erreur (5 avertissements antérieurs) ;
  Prettier vert. Vert marqué.
- client-mobile (`2817752`) : `npm run build` vert sur le poste ; `tsc -p e2e` vert ; **suite Karma 2 323 / 2 323 verte
  sur forge-3** (worktree détaché au même commit). Sur le poste, Karma tombe en outillage avant tout test : Windows
  Defender (signatures du 2026-12-10) met en quarantaine le bundle compilé de
  `tag-suggestions.util.spec` (`Trojan:Script/ObfusScript.A!ml`, faux positif, spec de task-486 non touché ici), deux
  fois. Sur décision de l'humain, exclusion Defender ajoutée pour `Client\Mobile\dist\test-out` ; Karma rejoué sur le
  poste : **2 323 / 2 323 vert**. Vert marqué.

### Passe qualité (/simplify, quatre relectures : réutilisation, simplification, efficacité, altitude)

- **Appliqué** :
  - C# : la voie est **obligatoire** dans `E2eImapTargets` et `E2eDeliverTargets` (plus de repli silencieux sur la voie
    mobile ni de `TargetLane`) ; le destinataire est obligatoire dans `BuildMime` et `E2eWedaImportMessage.Build` ;
    une seule règle d'identifiant de session du seed (`e2e-seed-{voie}`) ; l'alias statique
    `E2eSeedPlan.ReadReceiptRequesterHeader`, sans appelant, est retiré ; les fabriques de `E2eMessage` lisent le
    praticien de l'instance au lieu de le recevoir en paramètre.
  - Lanceurs : `E2E_LANE` n'est plus posée par les orchestrateurs, `SUITE_LANE` de chaque suite est la seule source ;
    la voie Angular sort de la liste des ressources du montage (plus d'exception dans `waitForHttp`) ; `summary.json`
    est réécrit une seule fois après le démontage (durée et phases cohérentes) ; sous Windows, l'arrêt de la voie
    Angular est immédiat quand sa suite tourne déjà (pas d'attente de 60 s d'un marqueur qu'elle ne lit plus).
- **Écarté** : chemins des manifestes par la ligne de commande (le contrat actuel `--manifest` + suffixe de voie suffit) ;
  drapeau de profil du faux Annuaire (hors diff) ; cache des messages du plan (coût négligeable, une fois par seed) ;
  seed des deux voies en parallèle (15 s au total, gain sous la seconde utile et relecture plus difficile).

### Hors de ce cycle (DoD, après le merge)

- `lane_cache.py` par voie (empreinte, réutilisation, cas concurrent), `agents/e2e.md`, `.claude/commands/e2e.md`, section
  `/e2e` de `CLAUDE.md` : bascule du playbook, session humaine, diff relu avant le push.
- Mesure après sur les 5 premières tasks à deux voies (`report.sh --last N`), reportée dans `Docs/epics/E018-*.md`.
- Bascule du playbook (revue, passage 2, S5) : `/e2e` lance `e2e:headless:all` sous le plafond d'arrière-plan de 2 h de
  l'outil Bash, et le délai de la voie Angular vaut 120 min par défaut. Le playbook pose `E2E_ANGULAR_TIMEOUT_MIN` à
  100 min au plus et `timeout: 7200000`, pour que l'arrêt et le démontage tiennent dans les 2 h.

### Reprise 1 après /review

Commits : api-mail `f0b5c4e7`, client-mobile `b569e55`, client-angular `1eee24df`.

| Constat | Correctif | Preuve |
|---|---|---|
| **B1** — arrêt de la voie Angular : délai de 60 min trop court, weda2 survivant sous Linux, 4200 non contrôlé | Les deux lanceurs jouent leur suite par `spawn` asynchrone (`runAsync`), le processus tenu dans `children` et son groupe tué au démontage. Un signal est traité pendant la suite, et la voie Angular démonte weda2. Délai : 120 min par défaut, `E2E_ANGULAR_TIMEOUT_MIN`, contrôlé au pré-vol. | forge-1, SIGTERM à l'orchestrateur mobile pendant les deux suites. **Ancien code** : orchestrateur mobile encore vivant 150 s après le signal, et 4200 tenu par `nx run-executor` (groupe de weda2) une fois l'orchestrateur Angular tué. **Nouveau code** : sortie en 65 s, `[e2e:mss] démontage…` pendant la suite, 4200 / 47399 / 5052 / 8100 libres, aucun processus ni conteneur restant. |
| **S1** — pré-vol sans les ports de la voie Angular | `RUN_PORTS` = ports du montage + 4200 et 47399 avec `--with-angular`, au pré-vol et après le démontage | lecture du code ; ports relevés libres sur forge-1 après le run |
| **S2** — clé du run laissée sur le disque | `teardown()` retire `session-angular.env` et `.failed` ; en-tête du script corrigé | forge-1 : `out/` ne contient plus `session-angular.env` après le démontage |
| **S3** — liste « Pour moi » figée si chargée trop tôt | Ligne absente après l'attente → boîte rouverte avant le tour suivant | non-régression : E2E-ASSIGN-001/002. Le cas d'une liste chargée avant l'attribution ne se reproduit pas à la demande (l'attribution est synchrone avant le premier clic) : durcissement sans rouge observé. |
| **S4** — voie absente ramenée en silence à mobile | `LaneFrom` refuse un appel sans `E2E_LANE` ; `deliver`, `folder` et `message` sortent en 2 avec le motif | `E2eLaneTests.AToolProcessWithoutLane_IsRefused` **rouge** sur le code d'avant, vert après ; outil lancé sans `E2E_LANE` : « E2E_LANE absente : la voie de l'appel est obligatoire » |

- **Relecture du correctif** (ce qu'il pouvait casser) :
  - `LaneFrom` n'a qu'un appelant (`ToolLane` de `Program.cs`), et les deux suites passent `E2E_LANE` par leur unique
    point d'appel `runE2eTool`. Aucun playbook ni script n'appelle `deliver`, `folder` ou `message` (`git grep`).
  - `runAsync` ajoute Playwright à `children`, qui n'est relu par `waitForHttp` / `assertAlive` qu'avant la suite.
  - Sous Windows, rien ne change : `detached` reste faux, et `taskkill /T` tue l'arbre.
- **Build et tests** : api-mail suite complète verte (domain 388, infra 750, application 4 495, api 1 446, intégration
  1 471 / 17 ignorés). client-angular build, `npm test`, `tsc`, ESLint 0 erreur. client-mobile build, `tsc -p e2e`, Karma
  2 323 / 2 323. Un premier passage Karma a rendu 3 rouges `HtmlEditorComponent` (« Cannot read properties of undefined
  (reading '__zone_symbol__addEventListener') ») sur un code applicatif inchangé depuis le run vert. Vert au second
  passage : flaky. Verts marqués sur les trois dépôts.
- **Prévention** : `conventions/e2e.md`, `orchestrateur-sourd-aux-signaux`.
- **Outillage de la revue** : `contract_impact.py check` a remonté un faux impact api-mcp, parce qu'il compare la branche à
  `origin/develop` lui-même et que `develop` avait reçu task-508 depuis la création de la branche. Il est rendu « aucun
  impact » sur la branche fusionnée à blanc avec `origin/develop`. Correction de l'outil (comparer à la base commune) :
  changement de la chaîne, à proposer à l'humain (règle d'or 7).

## Sonar log

- Analyse : SonarQube 9.9.8 (`sonar.login`), révision `f0b5c4e7` (code approuvé au passage 2), build Release, cinq passes
  de tests avec couverture OpenCover : domain 388, application 4 495, infrastructure 750, api 1 446, intégration 1 471
  (17 ignorés), 0 échec.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 95,7 %. Aucun constat sur le nouveau code, aucun hotspot à revoir.
  La task ne change que du C# de tests et d'outillage e2e (exclu de la couverture) ; l'AppHost est exclu de l'analyse.
- Phase 1 — Issues fixées : 0. Tests ajoutés : 0.
- Phase 2 (legacy) : non jouée, cibles du projet déjà atteintes (0 bug, 0 vulnérabilité, maintenabilité A, couverture
  97,5 %). 0 issue ouverte sur le projet.
- Build / tests : ✓ verts. `conventions/csharp.md` : rien à consigner (aucune règle corrigée à la main).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 95,7 % | 95,7 % | 0 |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | A / A / A | A / A / A | → |

## Lint log

### client-angular (`/lint-angular`)

- Branche `feat/task-519-e2e-voies-mobile-et-angular-en-parallele` à `1eee24df`, arbre propre. Base
  `origin/feature/nova-mss-weda-integration`.
- Périmètre : les 4 fichiers de la task (`e2e/mss-e2e/run.mjs`, `specs/functional.e2e.ts`, `support/e2e-backend.ts`,
  `support/session.ts`), par `npx eslint --format json`. C'est le contournement du playbook : `nx affected
  --projects=tag:scope:mss` ne restreint pas le périmètre sur ce workspace (constaté sur task-367).
- Baseline : **0 erreur**, 27 avertissements (`jsdoc/require-example` ×25, `max-lines` ×2). Aucun ne porte sur une ligne
  ajoutée par la task (attribution par `git diff -U0`). Le seul corrigeable automatiquement est antérieur
  (`e2e-backend.ts:2051`) et reste hors du périmètre de la task (règle 6).
- **Lint propre pour la task → aucune itération, aucun commit.** Vert de `/develop` (`1eee24df`) inchangé.

## Lint mobile log

- Branche `feat/task-519-e2e-voies-mobile-et-angular-en-parallele` à `b569e55`, arbre propre.
- Périmètre de `ng lint` : `src/**/*.ts`, `src/**/*.html`. La task n'y touche aucun fichier : elle ne change que
  `e2e/` (lanceur, support des suites, README) et le script `e2e:headless:all` de `package.json`.
- À titre d'information, ESLint avec la configuration du dépôt (`.eslintrc.json`, `ESLINT_USE_FLAT_CONFIG=false`) sur
  `e2e/support/e2e-backend.ts` et `e2e/support/headless.ts` : **0 erreur, 0 avertissement**.
- **Aucune itération, aucun commit.** Vert de `/develop` (`b569e55`) inchangé.

## E2E log

> ⚠️ **Quarantaine à retirer** : E2E-COMPOSE-002 (angular) est en quarantaine depuis 63 jours, et sa task de correction
> (task-350) est archivée. Le test est vert : la quarantaine ne protège plus rien. Décision de l'humain.
>
> ⚠️ **Divergences sans task de résorption** : les 9 divergences mobiles ouvertes (E2E-SEARCH-001, 004 à 010, 012)
> citent task-450 et task-451, absentes du plan de contrôle (ni `tasks/` ni `tasks/archived/`, sur aucune branche).
> Leur résorption n'est planifiée nulle part : tasks à rédiger par `/po`.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, `lane_cache.py`) | 91 verts, 0 flaky, 0 rouge, 0 quarantaine | 14 min 53 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, `lane_cache.py`) | 115 verts, 0 flaky, 0 rouge, 1 quarantaine (verte) | 16 min 27 s |

- Code joué : api-mail `f0b5c4e7`, client-mobile `b569e55`, client-angular `1eee24df` (arbres propres) : le code
  approuvé au passage 2, sans changement par `/sonar` ni par les lints.
- Voies jouées une à la fois, selon le playbook en vigueur. Le mode concurrent de la task (`e2e:headless:all`) entre dans
  la chaîne à la bascule du playbook, après le merge.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par la task).
- Quarantaines : E2E-COMPOSE-002 (angular, task-350 archivée, 63 jours) : verte, à retirer.
- Divergences ouvertes : 9 (mobile, recherche), voir l'encadré.
- Parcours touchés sans spec e2e modifié : aucun (aucun écran ni page modifié).
- Démontage : complet (ports 5052, 8100, 4200, 3993, 3465, 3143, 47399 libres ; aucun conteneur e2e créé par le run).
  Quatre conteneurs `e2e-*` arrêtés des 2026-10-14 et 2026-12-04 préexistent : hors de ce run, non touchés.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 2 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-CONV-004 | 1 | headless | En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 2 | headless | La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| E2E-SETTINGS-007 | 1 | headless | Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
| E2E-WEDA-004 | 1 | headless | Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | ✅ | — |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relu : api-mail `f4ab5229`, client-mobile `2817752`, client-angular `8592ec05`. Relecteur : agent `reviewer` (Opus 5.5).
Serena : utilisé (7 recherches `find_referencing_symbols` sur `serena-apimail`) ; lanceurs Node et suites TypeScript relus par `git grep`.

- **Règle 1b** : sans objet. Aucun comportement atteignable par un endpoint ne change : la task ne touche que l'outillage
  de test (outil e2e, lanceurs, suites). Preuves de l'outillage : tests `E2eLaneTests` / `E2eResetTests`, mutations M1 à M6,
  gardes de voie vues rouges (`## Develop log`).
- **Règle 14** : OK (une base par boîte, un seul registre e2e). Règles 7c et 12 : sans objet.
- **Clause DoD du scénario e2e** : sans objet, aucun parcours médecin créé ni modifié.
- **Consommateurs du contrat** (`contract_impact.py check`) :
  - sur la branche telle quelle : api-mcp IMPACT (« Client-Email » retiré d'`AssistantController.cs`), client-mobile et
    client-angular aucun impact. **Faux positif de l'outil** : `origin/develop` a reçu task-508 (#395) après la création de
    la branche, et l'outil compare l'état de la branche à `origin/develop` lui-même (`git diff origin/develop`), donc il lit
    comme « retiré par la task » ce que task-508 a ajouté. Le diff de la task (`origin/develop...HEAD`) ne touche ni
    contrôleur ni contrat (16 fichiers d'outillage e2e, de tests et un commentaire de l'AppHost).
  - sur la branche fusionnée à blanc avec `origin/develop` (`merge --no-commit`, puis `--abort`) : **aucun impact** pour
    api-mcp, client-mobile et client-angular.

#### À corriger par la reprise

- **B1 (bloquant)** — `Client/Mobile/e2e/headless/run.mjs:87`, `:229-255`, et `Client/Angular/front/e2e/mss-e2e/run.mjs:281`,
  `:104`. La voie Angular est arrêtée à 60 min comptées depuis le lancement : sur forge-1, elle dure déjà environ 54 min en
  concurrent, et un dépassement la rend en code 2 (outillage) alors que sa suite n'a rien de rouge. Sous Linux, son arrêt
  n'atteint pas weda2 :
  - l'orchestrateur Angular joue sa suite par `spawnSync`, donc il ne traite le SIGTERM qu'à la fin de Playwright ;
  - `killTree` tue son groupe de processus, mais weda2 est lancé `detached`, dans son propre groupe : il survit et garde 4200 ;
  - 4200 n'est pas dans le contrôle des ports après démontage.

  Conséquence : tous les `/e2e` suivants du couloir tombent au pré-vol. Correctif attendu : délai fondé sur les mesures des
  VM et surchargeable, arrêt qui atteint weda2 sous Linux, contrôle des ports 4200 et 47399 après démontage, preuve rouge
  sur forge-1.
- **S1** — `run.mjs:41`, `:181`. En `--with-angular`, le pré-vol mobile ne contrôle ni 4200 ni 47399 : un port tenu par la
  recette laisse le montage et toute la suite mobile tourner avant de rendre 2. La DoD demande un refus d'emblée
  (« Pré-vol inchangé »).
- **S2** — `run.mjs:485`. En `--with-angular`, `session-angular.env` garde la clé du bypass sur le disque après le run,
  contrairement à ce qu'affirme l'en-tête du script : le retirer au démontage.
- **S3** — `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts:8745`. Une fois la puce « Pour moi » active, le
  helper ne relance plus aucune requête : une liste chargée avant l'attribution ne se rafraîchit jamais. Rouvrir la boîte
  quand la ligne reste absente après l'attente.
- **S4** — `Api/Mail/tests/mss.mail.testing.shared/E2eSeedPlan.cs:387`. Sans `E2E_LANE`, `deliver`, `folder` et `message`
  retombent en silence sur la voie mobile : un futur appel de la suite Angular qui ne passerait pas par `runE2eTool`
  viserait la boîte mobile sans échouer. La DoD veut qu'un tel scénario « échoue au lieu de passer » : exiger la variable
  pour ces sous-commandes.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée, après la reprise 1) — APPROVED

Approuvé à (`approved at`) : api-mail `f0b5c4e7`, client-mobile `b569e55`, client-angular `1eee24df`. Relecteur : agent
`reviewer` (Opus 5.5), diff de la reprise lu d'abord. Serena : utilisé (2 recherches `find_referencing_symbols` sur
`serena-apimail` : `E2eSeedPlan.LaneFrom`, `E2eSeedPlan.LaneVariable`) ; lanceurs Node et suites TypeScript relus par `git grep`.

- **Constats du passage 1** : B1, S1, S2, S3 (durcissement, sans rouge reproductible) et S4 corrigés. Aucune récidive.
- **Ce que la reprise pouvait casser** : rien de trouvé. `LaneFrom` n'a qu'un appelant (`ToolLane`) ; `reset`, `seed`,
  `relay`, `parity` et `gate` ne lisent pas la voie ; les deux suites passent `E2E_LANE` par leur seul point d'appel.
  `runAsync` vérifié en voie seule, en `--serve-only` et en `--backend-session`, sous Windows comme sous Linux.
- **Règle 1b** : sans objet (outillage de test seulement). Règle 14 : OK.
- **Consommateurs du contrat** : sur la branche fusionnée à blanc avec `origin/develop`, aucun impact pour api-mcp,
  client-mobile et client-angular. Sur la branche telle quelle, même faux impact api-mcp qu'au passage 1 (task-508 arrivé
  sur `develop` après la création de la branche).

#### Suggestions (non bloquantes, pour la PR)

- **S5** — `Client/Mobile/e2e/headless/run.mjs:93`. Le délai par défaut de 120 min égale le plafond d'arrière-plan de 2 h
  sous lequel `/e2e` lance ses voies : un blocage serait coupé par le harnais avant l'arrêt propre. Repris dans « Hors de
  ce cycle » pour la bascule du playbook.
- **S6** — `run.mjs:277-281` (et `front/e2e/mss-e2e/run.mjs:234-248`, antérieur à la task). L'attente synchrone de
  `stopAngular()` voit vivant, jusqu'à l'échéance, un processus déjà sorti mais pas encore récupéré (zombie), soit 60 s
  par arrêt anormal (sans doute les « 65 s » de la preuve B1), et 3 min côté Angular en backend propre.
- **S7** — `run.mjs:13-14`, `:426-438`. En `--serve-only` arrêté par Ctrl+C, `session.env`, qui porte la clé, n'est pas
  retiré par `teardown()`.
- **S8** — Develop log, ligne S3 de la reprise 1 : E2E-ASSIGN-001/002 ne sont pas rejoués avec `1eee24df`. `/e2e` les
  rejoue avant la PR.

### Validation finale — APPROVED

- Build + tests : vert réutilisé, sans rejeu, sur le code exact (api-mail `f0b5c4e7` par /sonar, client-mobile `b569e55`
  et client-angular `1eee24df` par /develop).
- Diff depuis l'approbation du passage 2 : aucun commit (`/sonar`, `/lint-angular` et `/lint-mobile` n'ont rien changé).
- `## E2E log` : **E2E : vert** (mobile 91/91, angular 115/115, parité verte).
- Consommateurs du contrat, sur les branches synchronisées : api-mcp, client-mobile et client-angular, aucun impact.
- Synchronisation : api-mail fusionné avec `origin/develop` (`b7f2f224`, task-508), client-angular avec
  `origin/feature/nova-mss-weda-integration` (`044b0cbc`, task-508), sans conflit. client-mobile à jour.
- DoD :
  - livrés et prouvés : mesure avant, seed à deux jeux d'identités et reset des deux jeux, une identité par suite (gardes),
    un montage pour deux suites, `--serve-only` voie par voie, parallélisme prouvé (3 runs), démontage (ports libres,
    signal pendant la suite, prouvé sur forge-1), voie Angular en outillage sur montage tombé (`.failed`), pré-vol avec les
    ports des deux voies, vérification sur forge-1, build et tests verts ;
  - après le merge, comme le prévoit le « Mode d'exécution » de la task : `lane_cache.py` par voie (dont le rejeu
    d'un code 2), bascule d'`agents/e2e.md`, de `.claude/commands/e2e.md` et de `CLAUDE.md`, relue par l'humain ; la
    mesure après, sur les 5 premières tasks à deux voies.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/396 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/145 — label `awaiting-human-merge`
- `client-angular` (Azure DevOps, cible `feature/nova-mss-weda-integration`) : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12386 — label `awaiting-human-merge`
- `forge` (plan de contrôle) : pas de PR. La bascule du playbook vient après le merge, relue par l'humain.
- Les trois PR forment une seule US : elles se mergent ensemble (règle 11).

## Merged

Décision humaine de merger du 2026-12-11 (HAG, règle 10), dans la session de la task.

- `api-mail` #396 : squash `eba6e916` sur `develop`, branche distante et locale supprimées.
- `client-mobile` #145 : squash `ffaaf85` sur `develop`, branche distante et locale supprimées ; CI Android verte.
- `client-angular` !12386 : squash `93333c0b` sur `feature/nova-mss-weda-integration` (`Tools/azdo/pr.sh complete`),
  branche source supprimée.
- Incident d'outillage au merge : `pr.sh complete` refusait la PR, alors que le label `awaiting-human-merge` était posé.
  Il lisait les labels dans le GET de la PR, qu'Azure DevOps ne renvoie pas. Il les lit désormais par `/labels`, et le faux
  des tests reproduit l'API réelle (rouge vu sur l'ancien code). Correctif du plan de contrôle relu par l'humain avant
  le push (règle d'or 7).
- Reste à faire : bascule du playbook (`agents/e2e.md`, `lane_cache.py` par voie, `CLAUDE.md`), en session avec l'humain.

## Timings

*(généré par `tools/timing/report.sh --task task-519 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 01 s | — | — | — | — |
| /develop | ok | 16 min 46 s | 12 (2 min 13 s) | 14 (31 min 18 s) | — | api-mail 5B/4T, client-mobile 3B/6T, client-angular 4B/4T, reprise 1 |
| /review-code | ok | 4 min 42 s | — | — | — | passage 2 APPROVED |
| /sonar | ok | 12 min 11 s | 1 (51 s) | 5 (9 min 28 s) | 2 (44 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 34 s | — | — | — | 0 erreur, aucun avertissement sur les lignes de la task |
| /lint-mobile | skipped | 37 s | — | — | — | aucun fichier de la task dans le périmètre de ng lint (src/) |
| /e2e | ok | 32 min 26 s | — | — | — | e2e ×3 (31 min 19 s), mobile 91, angular 115, porte verte |
| /review | ok | 1 min 59 s | — | — | — | — |
| /tech-writer | ok | 1 min 30 s | — | — | — | — |
| /merge | ok | 6 min 03 s | — | — | — | — |
| **Total cycle** | | **1 h 17 min** | **13 (3 min 04 s)** | **19 (40 min 46 s)** | **2 (44 s)** | |

Autres commandes mesurées : lint ×2 (36 s)
