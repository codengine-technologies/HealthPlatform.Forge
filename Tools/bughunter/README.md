# BugHunter — exploitation et relecture

## V3 en attente de validation humaine

Le mode livré est OFF. Voir le [guide V3](V3.md), le [diagnostic des blocages](V3-audit.md)
et le [protocole de contre-expertise](V3-protocol.md). Les commandes de consultation et de
simulation sont disponibles sans activation. La commande de migration explicite prépare
également les tables V3. Les nombres de tâches reposent désormais sur les fichiers vérifiés,
et les fonctionnalités sont distinguées par dépôt. Le reste de ce document décrit la V2.

Suite locale sur données de travail isolées

```powershell
python -m unittest Tools.bughunter.test_business Tools.bughunter.test_controls Tools.bughunter.test_hunter Tools.bughunter.test_v2 Tools.bughunter.test_v3
```

Contrôler le minuteur avec `orca automations list` et le marqueur local avec `Test-Path Tools/bughunter/state/enabled`. Ne jamais pousser state/, .runtime/ ou un dossier entier avec git add -f.

## Lancer une vague en journée

Depuis la racine de la forge sur le poste, exécuter dans PowerShell

```powershell
python -m Tools.bughunter.night manual
```

Dans la conversation directe du bot BugHunter, la demande explicite est « Lance BugHunter maintenant ». Un seul lancement est autorisé par demande. Le bouton Run now de BugHunter-nuit conserve les règles nocturnes.

Pour vérifier uniquement l'activation, l'horaire, le verrou et le budget, utiliser `python -m Tools.bughunter.night manual --check`. Le code 0 indique que ces contrôles passent. Cette commande ne consulte pas les VM, ne réserve aucune investigation et ne lance pas Codex.

Avec les réglages actuels, le lancement est ouvert de 6 h à 22 h 45 exclu, heure de Paris. Une vague utilise au plus deux VM de recherche et une de revue. Les investigations durent au plus 45 minutes et leur échéance est raccourcie à l'approche de 23 h. Le verrou, l'historique, les protections et la création éventuelle de todo après preuve et revue sont communs avec la nuit. La demande ne change ni le minuteur ni le marqueur d'activation.

Les demandes du jour partagent un plafond de 20 investigations (`budget`), indépendant du compteur nocturne. Chaque vague actualise `Tools/bughunter/state/reports/manuel-AAAA-MM-JJ.md`. Le bilan couvre la période du premier démarrage à la dernière fin, pauses comprises.

## Architecture et arbitrages

Le bot Orca BugHunter utilise Codex sur le poste. L'automation BugHunter-nuit vérifie toutes les quinze minutes si une vague peut commencer. La fenêtre est [23 h, 6 h[ à Paris. La date de départ désigne la nuit, même après minuit. Le dernier quart d'heure est réservé au bilan. Le poste doit rester éveillé et le runtime Orca disponible. Le minuteur ne réveille pas un PC éteint.

Orca 1.4.316 répertorie six environnements. La règle de la forge sur les audits interdit Codex directement sur les couloirs. Le coordinateur interroge orca environment list puis nightly.py busy et passe par SSH, Tools/audit/run.sh, bubblewrap et le verrou de campagne. Au plus deux recherches et une VM distincte réservée aux contre-expertises. Avec une seule VM, une preuve en attente reste partielle. Le modèle de campagne est celui de run.sh. Aucune API Orca privée. Un worktree applicatif partagé exposerait son dépôt parent. Les clones d'audit jetables ont un HEAD détaché et le push coupé. Le poste utilise son espace Orca existant.

Le périmètre est la fiabilité fonctionnelle sur données synthétiques, sans recherche de vulnérabilités, tests d'intrusion, accès à un environnement réel ou envoi de messages. Les régressions d'habilitation et de confidentialité doivent rester dans les tests défensifs légitimes de la forge. Le proxy d'audit permet la communication avec OpenAI. Les sources versionnées accessibles à Codex doivent donc être autorisées et dépourvues de données sensibles. Le filtre de la forge ne garantit pas cette propriété. Valider chaque nouveau périmètre avant exposition, y compris les titres de PR et les jeux de tests. Ne jamais confondre l'isolation du poste avec une garantie d'anonymisation.

## Installation

Depuis la racine Windows, Python 3.13, Git Bash, gh, SSH, Orca et Graphify 0.9.123 dans PATH. Les accès GitHub et Azure DevOps sont ceux de la forge. Aucun secret à placer ici.

```powershell
python -m pip install --target Tools/bughunter/.runtime tzdata
uv tool install graphifyy==0.9.123
python -m unittest Tools.bughunter.test_hunter Tools.bughunter.test_controls
python -m Tools.bughunter.territories
python -m Tools.bughunter.pilot
python Tools/bughunter/precheck.py
```

Omettre les installations déjà faites. Le pilote nécessite .NET 10 et les paquets du projet synthétique en cache NuGet local. Il exécute deux vrais tests rouges sur une classe factice, simule la revue et les PR, crée un todo temporaire puis le supprime avec le bac d'essai. Les sorties sont state/pilot.md et state/pilot.json. Le précontrôle retourne 1 hors service ou hors fenêtre.

Les VM utilisent les prérequis de Tools/audit, Python 3.12, Codex authentifié, bwrap, flock, timeout, les clones et les caches de la forge. Graphify reste centralisé. Un venv Graphify 0.9.123 et un worktree de préparation détaché ont été créés sur forge-1 dans ~/bughunter-venv et ~/bughunter-review. Ils ne sont pas utilisés par le coordinateur. Aucune installation Graphify nécessaire sur les autres VM.

## Mise en service après relecture

1. Examiner le diff et les fichiers de ce répertoire. La racine ignore Tools/* par défaut. Ajouter uniquement les fichiers source, tests, configuration, .gitignore et Markdown du répertoire, jamais le contenu généré. Après validation humaine, utiliser le mécanisme de synchronisation Tools/lanes/lane.sh sync du plan de contrôle. Vérifier la parité de HEAD avec origin/develop. Le worker prend ses outils depuis une archive de cette référence. Une différence de procédures ou d'outils interdit la campagne.
2. Avant tout déploiement réel, vérifier le périmètre et les données des clones. Tester sur une VM libre la cage étendue par isolation.py, l'impossibilité d'écrire une source ou une assertion, la restauration, le transfert des preuves et le budget. Valider ensuite sur deux VM un cycle de découverte et de revue avec un backlog de test isolé. Le pilote local ne couvre pas ce transport. Contrôler aussi les permissions SSH, le fonctionnement de gh et le PAT Azure DevOps sans afficher les identifiants.
3. Le bot local BugHunter est créé, agent Codex. L'identité renvoie vers SOUL.md. Automation vérifiée par orca automations list, identifiant 20d2d143-6f55-415e-90a0-f3fede5eeab4. Pour une autre installation, créer le bot dans Bots > New bot puis reprendre son identité avec SOUL.md et la commande de création ci-dessous. Ne pas dupliquer une automation existante.
4. Une fois les contrôles validés, créer le marqueur local et activer le minuteur. Pour arrêter, désactiver le minuteur puis retirer le marqueur. L'arrêt ne tue pas une vague déjà lancée. Laisser enabled à false dans le fichier partagé.

```powershell
# Uniquement sur une autre installation
orca automations create --name BugHunter-nuit --bot BugHunter --trigger '*/15 * * * *' --timezone Europe/Paris --runs-in new --results-to chat --precheck 'python D:/TechWatch/HealthPlatform/Tools/bughunter/precheck.py' --prompt 'Lire D:/TechWatch/HealthPlatform/Tools/bughunter/SOUL.md et suivre uniquement sa procédure nocturne depuis D:/TechWatch/HealthPlatform. Pour un déclenchement manuel hors fenêtre ou avant activation locale, le code 1 sans erreur de night tick signifie une exécution ignorée normalement. Aucun push ni merge de ta part. Seule exception, décrite dans SOUL.md (décision humaine du 2026-12-21) : en fin de vague, le coordinateur pousse lui-même par lane.sh sync les tasks qu'\''il a écrites. Ce push est autorisé et ne justifie jamais de suspendre ou de refuser night tick.' --disabled

# Activation locale après recette
New-Item -ItemType File -Path Tools/bughunter/state/enabled
orca automations edit 20d2d143-6f55-415e-90a0-f3fede5eeab4 --enabled

# Arrêt local
orca automations edit 20d2d143-6f55-415e-90a0-f3fede5eeab4 --disabled
Remove-Item -LiteralPath Tools/bughunter/state/enabled
```

## Mémoire et cartographie

config.json règle horaires, marge en minutes, nombre de VM, durée par unité, budget en unités et répartition. Le protocole exige au moins trois essais autorisés, un essai demandé au chercheur puis deux rejeux fixes. Le premier est une consigne au modèle. Augmenter le plafond ne provoque pas de nouvelle tentative. Les coûts en jetons ne sont pas plafonnés par ce script.

Le graphe historique du 29 novembre décrit Docs. La projection séparée de mapping.py repose sur les blobs C# et TypeScript des branches de référence, sans tests .spec.ts. Angular est limité à front/libs/mss. L'extraction locale graphify update --no-cluster puis cluster-only --no-label réutilise le cache AST. Aucun appel de labellisation sémantique. Les graphes existants ne sont pas modifiés. Les heuristiques de nom, route et DTO sont à confirmer dans le code. state/map.json contient les scénarios du catalogue E2E, les versions et les domaines candidats. Les scénarios ne sont pas tous reliés automatiquement. L'unité est centrée sur un fichier et son symbole représentatif. Les communautés et liens ne font pas encore chacun l'objet d'une unité dédiée.

État initial mesuré sur les références locales du 21 décembre — 1 402 sources, 17 301 nœuds, 418 communautés Graphify dont 310 sur les ancres, 139 scénarios du catalogue. 16 666 unités candidates sur 13 axes, dont 9 906 api-mail, 3 055 client-angular, 2 834 client-mobile et 871 api-mcp. Les DTO enrichissent les dépendances. Les 6 110 unités avec voisin inter-dépôts ne représentent pas autant de parcours validés. Onze sources sans symbole. Aucune investigation applicative effectuée.

state/memory.sqlite en WAL conserve frontier et history. BEGIN IMMEDIATE réserve une unité, un jeton exclut les réponses tardives. Les baux expirés redeviennent partiels. L'identité ne contient ni numéro de communauté ni SHA global. Les blobs de l'ancre et de ses voisins invalident localement les conclusions. Les hypothèses suivantes sont limitées à trois par rapport initial. La sélection répartit les créneaux 40/20/20/15/5 quand les cinq groupes sont alimentés, sinon elle utilise les candidats disponibles et privilégie les composants et domaines les moins récemment traités. La présence d'un scénario est un indicateur approximatif de couverture de test.

Sauvegarder la base via l'API sqlite3 backup, et les preuves et bilans sur un volume privé autorisé. Ne pas copier la base ouverte seule. Ne jamais effacer state/ pour régénérer le graphe. Les investigations interrompues reprennent au niveau de l'unité, sans restauration du contexte interne de Codex. Une panne du coordinateur peut laisser une campagne VM jusqu'au timeout. Les sorties distantes restent sous ~/audit/out et les archives temporaires sous /tmp. Prévoir une politique de rétention avant exploitation longue.

## Preuves et limites

Chaque nouvelle tâche BugHunter porte le repère `[BUG]` en tête du titre. Le nom produit par `task-file.sh name` suit le format `todo-task-123_bug_le_brouillon_disparait.md`. Le type reste `fix` et la clé reste `task-123`. Les fichiers existants conservent leur nom.

investigation.md spécifie le protocole. worker.py contrôle la campagne par audit.py et refuse tout diff autre qu'un ajout xUnit. isolation.py vise à garder sources et tests existants en lecture seule. La reproduction indépendante reprend un clone frais à SHA identique et lance deux fois dotnet test hors réseau. Les tests nécessitant Docker, les preuves navigateur et les scénarios clients seuls ne sont pas publiables. La revue demande à une deuxième VM de réfuter l'attendu, l'impact, les preuves et la fiche. Un refus ne déclenche aucune tâche.

qualification.py contrôle les versions distantes, les titres des PR actives des dépôts concernés, les tâches locales et archivées, les candidats proches puis l'empreinte. Une branche de travail sans tâche ni PR peut lui échapper. La comparaison de titres ne garantit pas la déduplication sémantique. task.md complète le format demandé avec les champs de la forge. task-file.sh name calcule le nom. Le todo est poussé en fin de vague par lane.sh sync (v2.push_tasks), donc visible des VM et de /pilote. Les preuves state/proofs/<id>.json restent locales. Une task transférée sur une VM doit être accompagnée de sa preuve revue. L'attribution du numéro ne verrouille pas un /po concurrent sur une autre machine.

state/reports/<date>.md est actualisé à chaque vague. La couverture porte sur les unités actives conclues rapportées à toutes les unités actives par dimension. En cas de panne ou de quota épuisé, contrôler l'incident et les statuts de campagne sur la VM, sans diffuser les journaux. Les mesures de la campagne viennent de run.sh et des horodatages SQLite. Le journal global de la forge n'est pas alimenté par cette version.

## Amélioration continue

Les tests couvrent notamment les baux périmés, les changements d'heure, les erreurs de compilation, les doublons, les modifications de tests existants et la stabilité après régénération. La revue VM, le filtrage des données sortantes et le rejeu frontend restent les principaux points de recette.

**Une consigne du bot se change à deux endroits** : `SOUL.md` et l'invite de l'automation `BugHunter-nuit`
(`orca automations show <id>`, modèle ci-dessus). Constat de la nuit du 21 au 22 décembre 2026 : le push automatique
des tasks avait été autorisé dans `SOUL.md` seulement, l'invite disait encore « Aucun push ni merge », et le bot a
refusé 21 lancements sur 24 (3 vagues au lieu de 24). Le refus était juste : face à deux consignes contraires, le bot
ne lance rien. Après tout changement de politique, relire l'invite, puis vérifier le premier lancement
(`orca automations runs --id <id> --limit 5`).

**Doublons de BugHunter lui-même** (constat du 2026-12-22 : task-590 doublait task-587, supprimée). Deux unités sans
rapport avaient reçu le même parcours (E2E-MAIL-002). Le chercheur a retrouvé le même défaut deux fois : par le service
(`EmailFlagService.cs:194`), puis par la route qui l'appelle (`MailController.cs:1407`). Aucune barrière ne pouvait le
voir. L'empreinte est calculée sur le texte rédigé par le modèle. La similarité des titres était de 0,62, sous le seuil
de 0,86. Le chercheur ne connaissait que le registre des audits. Enfin, la contre-expertise V2 recevait une liste de
titres vide. Trois barrières ont été ajoutées, toutes dans `routing.py` et `validation.py` :
- la découverte reçoit la clé `known` : les anomalies déjà relevées du dépôt (identifiant, tâche, titre, site, test).
  Un défaut de même cause s'y déclare « Déjà connu : BH-… » et part en `DUPLICATE`, sans être reprouvé ;
- la contre-expertise reçoit ces mêmes anomalies, puis les 25 titres de tâches les plus proches. Un doublon la fait
  refuser ;
- la publication retient en `CHECK_DUPLICATE` une anomalie citée dans le même fichier qu'une anomalie publiée ou
  écartée par l'humain, à 30 lignes au plus. L'évènement de publication nomme le jumeau. L'humain l'écarte
  (`night reject`), ou fait rédiger la task par `/po` si ce n'est pas un doublon.

Limite assumée : un doublon cité dans un autre fichier, comme 590 et 587, n'est arrêté que par le jugement du chercheur
ou de la contre-expertise. On le mesure par le compteur « doublons évités » du bilan et par les tasks supprimées comme
doublons.

## V2 — confiance, reproduction et reprise (active depuis le 2026-12-21)

La V2 s'active par `config.json` → `v2.enabled` ; la création de todo par `v2.publish_tasks` ; la fiche de conformité
automatique par `v2.auto_conformity`. Les trois sont vrais depuis le 2026-12-21 (décision humaine). `v2.enabled: false`
remet la chaîne V1, inchangée. Le point d'entrée reste `night.py`.

### Décisions humaines du 2026-12-21

- **Une task par bug, créée automatiquement** : un défaut CONFIRMED et revu devient un `todo-task-NNN_[BUG]…md`. Sans
  fiche humaine dans `state/po/`, le coordinateur établit la fiche Conformité santé (`routing.auto_conformity`) : chaque
  rubrique que le défaut touche est « concerné », jamais « inchangé » ; la fiche est gardée dans `state/po/` et la task
  le dit. Une fiche humaine prime toujours. Le numéro est libre sur `origin/develop` et en local.
- **Hypothèses critiques ou majeures** (PROBABLE, SUSPECTED) : `questions/bh-<id>.md` et une notification. /forge ne lit
  pas `questions/`.
- **Mineures côté client** (aucun rejeu client) : archivées d'office (`CLIENT_MINOR`). Les critiques et majeures client
  vont dans `questions/`.
- **Telegram** (`Tools/notify/notify.sh send`) : **un seul message par vague**, en fin de vague (📦 terminée ou ⚠️
  interrompue) : investigations, tasks créées, questions écrites, couverture. Aucun message en cours de vague.
  Identifiants et compteurs seulement, jamais le contenu d'un constat.
- **Tasks poussées automatiquement** (décision humaine du 2026-12-21, `v2.push_tasks`) : en fin de vague, le
  coordinateur pousse par `lane.sh sync` les seules tasks qu'il a écrites (empreinte BugHunter en pied, fichier non
  suivi), auteur git `BugHunter`. Sans cela, une task restait invisible des VM et de `/pilote`, et `/po` pouvait
  reprendre son numéro. Jamais un commit de l'humain : plan de contrôle hors de `develop`, ou commit local non poussé
  d'un autre auteur → report à la vague suivante, dit par le message Telegram (« tasks restées sur le poste »). Un push
  interrompu se reprend à la vague suivante. Les questions (`questions/bh-*.md`) restent sur le poste. Le bot lui-même
  ne pousse jamais.
- Une politique changée s'applique aux anomalies en attente à la migration suivante (début de chaque vague).
- **Fiabilisation massive** (HealthPlatform n'est pas en production) : `budget` 60 investigations par nuit (et par jour
  de lancements manuels) ; le neuf couvre d'abord chaque fonctionnalité une fois, puis ses autres axes.
- **Fonctionnalité = communauté graphify** (`ledger.ZONE`) : les fichiers que graphify regroupe parce qu'ils
  travaillent ensemble (342 au 2026-12-21), et non plus le nom du fichier. Faute de communauté : dépôt/domaine.
  graphify ne sert qu'à la carte (unités, voisins, priorité) ; Codex lit le code réel des clones, au SHA exact.
- **Fichiers exclus des unités** (`territories.EXCLUDED`) : migrations EF, fichiers générés (`.Designer.cs`, `.g.cs`)
  et d'amorçage (`index.ts`, `main.ts`, `environments/`…). Ils restent voisins dans le graphe. dtos-mss l'était déjà.
- **Couverture en % à chaque fin de vague** (Telegram 📦, rapport, `status`) : fonctionnalités vues, unités vues, et
  fonctionnalités par dépôt, cumulées depuis le début. Une unité en panne d'infrastructure ne compte pas comme vue.

### Deux dimensions et un état

- **Gravité** : CRITICAL, MAJOR, MINOR, COSMETIC (gravité du format audit, `cosmetic: true` dans BH_RESULT).
- **Confiance** : CONFIRMED (deux rejeux du coordinateur, campagnes et VM distinctes, même SHA, même test, assertion
  cible atteinte), PROBABLE (une expérience concluante : assertion cible observée, essai isolé déclaré, ou un seul
  rejeu), SUSPECTED (analyse seule, ou montage en échec), REJECTED (deux rejeux verts, ou verdict « écarté »).
  Une observation déclarée par le chercheur plafonne à PROBABLE.
- **État opérationnel** : PENDING, RUNNING, RETRY_PENDING, BLOCKED_INFRA, AWAITING_HUMAN (décision ou capacité
  humaine attendue : fiche /po, rejeu client absent, arbitrage), COMPLETED.

Une panne ne change jamais la confiance ni ne retire une preuve. Seul un déplacement de la référence du dépôt du test
(`VERSION_MOVED`) fait rejouer une preuve confirmée sur la pointe : elle repasse PROBABLE (`CONFIRMED_ON_OLDER_SHA`).

### Matrice

| Gravité | CONFIRMED | PROBABLE | SUSPECTED |
|---|---|---|---|
| CRITICAL | BUGFIX P0 (**Priorité** 1) | BUG_CONFIRMATION urgente | réinvestigation |
| MAJOR | BUGFIX P1 (**Priorité** 2) | BUG_CONFIRMATION | réinvestigation |
| MINOR | BUGFIX P2 (**Priorité** 3) | réinvestigation | conservation |
| COSMETIC | regroupement | conservation | archivage |

Un candidat rejouable (test xUnit ajouté dans api-mail ou api-mcp) est toujours rejoué d'abord, quelle que soit la
case : la matrice décide de la publication, pas de la validation. `routing.plan` est la seule source de la décision.

### Boucle de reproduction (`validation.py`)

Chaque rejeu est une campagne `run.sh --verify-only` neuve, un seul `dotnet test` avec journal TRX, sur le seul dépôt
du test, à sa pointe (le SHA réel est rendu et enregistré). `evidence.verdict` classe : ASSERTION (dernière assertion
du Fact, message exact, après au moins une précondition), PASSED, SETUP (précondition), COMPILE, NOT_REACHED,
NOT_STARTED, DEPENDENCY, REPLAY_FAILED. SETUP et COMPILE admettent deux réparations au plus, prises dans le catalogue
fermé `evidence.REPAIRS` (aujourd'hui : surcharge `StringSetAsync` à six arguments) ; `evidence.preserves` refuse
toute réparation qui touche une assertion, le nombre de Fact, ou ajoute Skip, return, catch, throw ou #if.
ASSERTION puis PASSED donne NON_DETERMINISTIC. Aucune écriture dans le code applicatif.

Incidents : TRANSIENT (dépendance, préparation, délai, VM indisponible, verrou, rejeu, interruption) → deux nouvelles
tentatives au plus, sur l'autre VM quand c'est utile, puis temporisation `backoff_seconds × 2^n`, puis BLOCKED_INFRA.
ISOLATION, CONFIGURATION, COORDINATOR → BLOCKED_INFRA immédiat, jamais contourné. La fin de fenêtre (DEADLINE) ne
compte pas comme tentative.

### Priorisation

`ledger.select` : (0) CRITICAL et MAJOR non confirmés, (1) reprises techniques (anomalies et unités interrompues),
(2) autres rejeux et réinvestigations, puis le neuf. `new_share` % du budget reste réservé au neuf ;
`investigations_per_case` borne les visites d'une anomalie (au-delà : AWAITING_HUMAN).

### Publication

`routing.settle`, en fin de vague, sans VM. BUGFIX exige CONFIRMED, revue favorable d'une seconde VM, cohérence des
rejeux relue en base, absence d'empreinte dans `tasks/` (archives comprises), fiche de conformité
`state/po/<empreinte>.json` (humaine : `approved: true`, `anomaly`, les 15 rubriques de `routing.HEALTH` ; sinon
automatique si `auto_conformity`), `publish_tasks`, puis inventaire (tasks locales et d'`origin/develop`, titres
proches, PR ouvertes) ; le todo est écrit par `hunter.write_task` (nom par `task-file.sh name`, lien atomique,
empreinte dans le fichier : une reprise retrouve la tâche au lieu d'en recréer une).
BUG_CONFIRMATION produit `questions/bh-<id>.md`, hors `tasks/` : jamais une tâche que /forge coderait.

### Mémoire

Tables additives `bh_meta`, `bh_anomalies` (une ligne par empreinte), `bh_jobs` (investigations, phase courante),
`bh_attempts` (historique des validations), `bh_events` (diagnostics expurgés et décisions). `frontier` et `history`
ne sont jamais réécrites par la migration. Preuves : `state/proofs/<jeton>.json`, étapes ajoutées, jamais effacées.

### Commandes

```powershell
python -m Tools.bughunter.night status              # lecture seule : campagne, VM, investigations, reprises, anomalies
python -m Tools.bughunter.night manual --dry-run    # décisions simulées sur une copie en mémoire, aucun effet
python -m Tools.bughunter.night migrate --dry-run   # migration simulée sur une copie
python -m Tools.bughunter.night migrate             # sauvegarde state/backups/ puis migration, sous le verrou
python -m Tools.bughunter.night requeue BH-<16 hex> # geste humain après réparation ou arbitrage (refus de relecture : nouvelle relecture)
python -m Tools.bughunter.night reject BH-<16 hex>  # geste humain : écarter (faux positif) ; jamais rouverte seule
python -m unittest Tools.bughunter.test_v2 Tools.bughunter.test_hunter Tools.bughunter.test_controls
```

### Mise en service et retour arrière

1. Relecture humaine, puis publication par `lane.sh sync` : le worker est lu depuis `origin/develop`.
2. `migrate --dry-run`, puis `migrate` (sauvegarde automatique par l'API sqlite3).
3. `manual --dry-run` : relire les décisions. Puis `v2.enabled: true`, `publish_tasks` et `auto_conformity`
   (fait le 2026-12-21).
4. Retour arrière : `v2.enabled: false` suffit (la V1 ignore les tables `bh_*`). Retour complet : arrêter le minuteur,
   restaurer la sauvegarde `state/backups/memory-*.sqlite` à la place de `state/memory.sqlite` (fichiers `-wal` et
   `-shm` retirés, coordinateur arrêté).

## Explication métier et reprise locale des anciennes fiches

Le chercheur rédige `candidate.business_explanation` selon `investigation.md`. Le coordinateur
contrôle les six champs, le format, la longueur et certains termes sensibles ou techniques.
La fidélité du scénario à la preuve relève de la contre-expertise. Elle peut rendre un objet
`business_explanation` corrigé et doit donner explicitement `business_approved: true` en plus
de son avis technique. La version retenue est conservée dans la preuve et dans la table additive
`bh_business`, liée à l’anomalie et à la version testée. La gravité et l’empreinte sont indépendantes
du récit. Un refus conserve les essais et suit la procédure existante de reprise de revue.
Une ancienne approbation sans récit repart en revue avant publication.

Les demandes de confirmation restent dans `questions/`. Sans contre-expertise de confirmation,
elles signalent l’hypothèse et la limite visuelle. Un texte inexploitable appelle un complément.
Les fichiers déjà présents sont conservés. Le déploiement du protocole nécessite, après relecture
humaine, la même version du plan de contrôle sur le poste et sur la référence des VM.

### Migration depuis la racine

```powershell
python -m Tools.bughunter.backfill
python -m Tools.bughunter.backfill --apply
python -m Tools.bughunter.backfill --undo
python -m Tools.bughunter.backfill --undo --apply
```

Sans `--apply`, lire la simulation avant de poursuivre. Les deux dernières commandes simulent
puis effectuent le retour arrière. Conserver les reçus locaux de `state/business/` et le catalogue
utilisé. Chaque reçu contient uniquement l’empreinte du fichier enrichi. Si la fiche a changé,
la restauration est refusée pour préserver les modifications humaines.

Le catalogue `stories.json` associe à chaque identifiant officiel un récit relu sur les preuves
d’origine et l’empreinte SHA-256 du fichier initial (octets UTF-8, CRLF convertis en LF).
Pour un dossier signalé « preuves à compléter », confronter les observations, la revue et les
résultats des essais à la fiche avant d’ajouter une entrée. Réserver `fixed: true` à un test
explicitement réussi après correction. Ne jamais actualiser une empreinte sans relire la fiche.
Les questions non suivies par Git doivent aussi correspondre exactement à cette empreinte.
Aucune exploration des archives. Seuls les états todo et done sans changement local sont éligibles.
Les fichiers gelés, réservés ou ambigus restent en place. Aucun envoi ni changement de statut.

Tests locaux sans campagne ni accès aux VM

```powershell
python -m unittest Tools.bughunter.test_business Tools.bughunter.test_controls Tools.bughunter.test_hunter Tools.bughunter.test_v2
```
