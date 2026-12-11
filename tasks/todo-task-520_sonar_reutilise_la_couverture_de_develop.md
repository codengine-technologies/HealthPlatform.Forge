# todo-task-520 — Forge : `/sonar` réutilise la couverture de la dernière suite de `/develop`

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : racine du workspace, hors table des repos de code — `agents/sonar.md`, `agents/develop.md`, `.claude/commands/sonar.md`, `.claude/commands/develop.md`, `Tools/green/`, `CLAUDE.md`)*
**Dependencies**: aucune
**Priorité**: 2. Environ −8 min sur chaque task qui touche api-mail, sans rien changer à ce que Sonar mesure.

> **Mode d'exécution.** Le plan de contrôle n'est pas un repo de code de la table : `/start` n'y crée pas de branche
> et `/develop` ne le prend pas en charge. Cette task est implémentée **dans une session Claude, à la demande de
> l'humain**, qui **relit le diff avant le push** sur `develop` (règle 5 : le plan de contrôle se pousse sans PR). Elle
> modifie la chaîne elle-même, d'où cette relecture explicite (règle d'or 7).

> **Origine.** Demande humaine du 2026-12-10 : « qu'est-ce qui coûte du temps à la forge et comment en gagner ? ».

## Ce qui est établi

- **Mesure** (`metrics/timings.jsonl`, task-478 à task-509) :
  - `/sonar` dure **12,6 min** en médiane sur 20 passages, dont **83 %** en commandes.
  - Sur 17 analyses réelles, 11 ont fait **une seule itération**. Le cas courant est donc une analyse unique, sans
    correctif, sur le code que `/develop` vient de valider.
  - La part dominante est le test avec couverture : 5 passes `dotnet test --collect:"XPlat Code Coverage;Format=opencover"`
    (domain, application, infrastructure, api, integration), 3,6 h sur 16 tasks.
  - À côté : build Release (19 s en médiane) et scanner (`begin` + `end`, environ 1 min).
- **La suite est déjà jouée juste avant.** `/develop` termine par le build et la suite complète d'api-mail au vert, puis
  marque ce vert (`Tools/green/green.py mark --by develop`). L'empreinte du marqueur (HEAD, diff, non suivis) est celle
  de `lane_cache.py`.
- **`/sonar` refait cette suite intégralement**, avec couverture, à chaque itération (`agents/sonar.md`, « Sonar
  analysis commands »). Il commence par `rm -rf TestResults`.
- **Ce que le scanner exige vraiment** :
  - le **build** entre `begin` et `end` est indispensable, car les analyseurs Roslyn s'exécutent pendant la
    compilation ;
  - la **couverture** n'est qu'un fichier lu au `end` (`sonar.cs.opencover.reportsPaths`). Il peut venir d'une exécution
    antérieure, tant qu'il porte sur le même code.
- `/develop` joue ses tests en configuration Debug, `/sonar` en Release. Le mappage des lignes de couverture vers les
  sources doit être vérifié, pas supposé (voir la DOD).

## Objective

Quand le code d'api-mail n'a pas bougé depuis la dernière suite complète de `/develop`, `/sonar` ne rejoue pas les
tests. Il fait `begin`, le build Release et `end`, en lisant la couverture que `/develop` a produite. Dès que le code a
bougé (correctif Sonar, nettoyage de lint, reprise), ou que le moindre doute existe, `/sonar` rejoue la couverture comme
aujourd'hui. La médiane de `/sonar` passe de 12,6 min à 5 min au plus, sans que ses chiffres ne changent.

## Definition of Done

- [ ] **Mesure avant** : durée de la dernière suite complète d'api-mail de `/develop`, avec et sans collecte de
      couverture, sur le même commit. Ce surcoût est consigné : le gain net se calcule avec lui.
- [ ] `/develop` collecte la couverture OpenCover à sa **dernière** suite complète d'api-mail, celle qui précède le
      marquage du vert, et seulement celle-là. Les fichiers sont rangés à un chemin stable par task, hors du
      `TestResults` que `/sonar` vide.
- [ ] Le marqueur vert lie la couverture à l'empreinte : `green.py mark` enregistre le chemin des rapports et
      l'empreinte, et une commande (`green.py coverage --task … --repo api-mail`, ou équivalent) ne rend ce chemin que si
      l'empreinte courante est identique et que les cinq rapports sont présents et lisibles. Sinon, elle rend la raison
      et sort en 1.
- [ ] `/sonar` : si cette commande rend un chemin, alors `begin` (avec `sonar.cs.opencover.reportsPaths` vers ces
      rapports), build Release, `end`, et aucun `dotnet test`. Sinon, déroulé actuel inchangé.
- [ ] Toute itération qui suit un correctif Sonar rejoue la couverture (l'empreinte a changé). Aucune réutilisation
      d'une couverture d'un autre code, jamais.
- [ ] Le `## Sonar log` porte une ligne explicite : `Couverture : réutilisée de /develop ({sha})` ou
      `Couverture : rejouée ({raison})`. Aucun repli silencieux.
- [ ] **Équivalence prouvée** : sur 2 commits différents, une analyse avec couverture réutilisée et une avec couverture
      rejouée donnent le même `coverage` et le même `new_coverage`, à 0,1 point près, et les mêmes issues. Les chiffres
      sont consignés. Un écart plus grand, dû par exemple au mappage Debug/Release, est corrigé avant toute bascule ;
      s'il est inexplicable, il se pose en `questions/task-520.md`.
- [ ] Tests de l'outil verts : `python -m unittest Tools/green/test_green.py`, avec les cas « même empreinte, rapports
      présents », « empreinte différente », « rapport manquant » et « rapport illisible ». Chaque test est vu rouge
      avant le code.
- [ ] Le bypass humain (`--no-sonar`) et les sauts propres (api-mail non touché, aucun fichier analysé, analyse
      réutilisée du serveur) restent inchangés.
- [ ] Documentation : `agents/sonar.md` (« Sonar analysis commands » et Step 0), `agents/develop.md` (passe finale,
      marquage), `.claude/commands/sonar.md`, et `CLAUDE.md` (« Revue anticipée et marqueur vert », point 3).
- [ ] **Mesure après** (règle d'or 5) : la médiane de `/sonar` sur les 5 premières tasks qui touchent api-mail est
      inférieure ou égale à 5 min, et la médiane de `/develop` ne monte pas de plus que le surcoût mesuré avant
      (`report.sh --last N`, `report.sh --by-kind`).

## Manual Test Plan

- Sur une branche de task qui touche api-mail, après `/develop` : lancer
  `python Tools/green/green.py coverage --task {task-id} --repo api-mail` (ou la commande retenue). Elle rend le chemin
  des cinq rapports.
- Lancer `/sonar {task-id}` : le `## Sonar log` dit « Couverture : réutilisée de /develop ({sha}) », le journal ne
  montre aucune commande `test --label coverage` pour cette étape, et le Quality Gate s'affiche comme d'habitude.
- Modifier une ligne de C# dans api-mail, sans commit, puis relancer la commande : elle sort en 1 avec la raison
  « empreinte différente ». `/sonar` rejoue alors la couverture et le dit.
- Supprimer l'un des cinq rapports : même comportement, raison « rapport manquant ».
- Comparer dans SonarQube les deux analyses (réutilisée, rejouée) du même commit : même couverture, mêmes issues.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne de qualité, sans fonction pour le médecin
- **Vague Ségur** : hors Ségur — idem
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — aucune donnée patient
- **Authentification PS** : non applicable
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucun acte de production
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — rapports de couverture du code (fichiers, lignes), aucune donnée de santé ; le jeton
  SonarQube reste lu dans `$SONAR_TOKEN`, jamais écrit
- **AIPD / impact RGPD** : inchangé — aucune donnée personnelle
