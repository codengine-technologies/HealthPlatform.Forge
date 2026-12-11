# todo-task-519 — Forge : jouer les voies e2e mobile et Angular en même temps

**Repos**: api-mail, client-mobile, client-angular, forge *(plan de contrôle `HealthPlatform.Forge` : `agents/e2e.md`, `.claude/commands/e2e.md`, `Tools/e2e/lane_cache.py`, `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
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

## Timings

*(généré par `tools/timing/report.sh --task task-519 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 01 s | — | — | — | — |
| **Total cycle** | | **1 min 01 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
