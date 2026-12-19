# todo-task-553 — VM : bubblewrap pour le bac à sable de Codex

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : `Tools/devvm/provision.sh` seulement)*
**Couloir**: forge-5
**Dependencies**: done-task-554
**Epic**: aucun

> Demande humaine du 2026-12-19, transmise par le coordinateur `pilote-forge` : le correctif fait à la main sur
> forge-1 à forge-5 entre dans `Tools/devvm/provision.sh`, pour qu'une VM recréée ou reprovisionnée l'ait d'emblée.
>
> **Dépendance** : task-554 passe d'abord. Elle débloque les workers Codex, alors que celle-ci rend durable un correctif
> déjà appliqué sur les cinq VM. Les deux tasks touchent le plan de contrôle et ne peuvent pas tourner en même temps.

## Ce qui est établi (constat et correctif du 2026-12-19)

- **Le symptôme** : sur les VM forge (Ubuntu 24.04.5), Codex (`codex-cli` 0.179.0) affichait au lancement « Codex
  could not find bubblewrap on PATH… Codex will use the bundled bubblewrap ». `provision.sh` n'installe pas
  `bubblewrap`. Il n'installe pas Codex non plus : Codex est installé à part, dans `~/.local/bin/codex`.
- **Premier geste**, `sudo apt-get install -y bubblewrap` : installe `/usr/bin/bwrap` 0.9.0. Le `bwrap` du système
  échoue ensuite (« bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted », « setting up uid map: Permission
  denied »). En cause, `kernel.apparmor_restrict_unprivileged_userns=1`, réglage par défaut d'Ubuntu 24.04 : un
  programme non confiné ne peut pas créer d'espace de noms utilisateur.
- **Second geste** : le profil AppArmor `/etc/apparmor.d/bwrap`, chargé par
  `sudo apparmor_parser -r /etc/apparmor.d/bwrap`, autorise ces espaces de noms au seul `bwrap` :

  ```
  abi <abi/4.0>,
  include <tunables/global>

  profile bwrap /usr/bin/bwrap flags=(unconfined) {
    userns,

    include if exists <local/bwrap>
  }
  ```
- **Preuves** obtenues sur les cinq VM après ces deux gestes :
  - `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` réussit (code 0) ;
  - `codex sandbox -- sh -c "echo inside"`, lancé depuis `~/HealthPlatform`, affiche `inside`.
- **Documentation** : `Tools/devvm/` n'a pas de README. `provision.sh` se documente par ses commentaires d'en-tête et
  par un `log` par bloc. `CLAUDE.md` (« Couloirs parallèles ») le cite pour « l'outillage installé sur les VM », sans
  liste de paquets.

## Objectif

Une VM forge provisionnée par `Tools/devvm/provision.sh` offre à Codex un `bwrap` du système qui fonctionne, sans geste
manuel. Relancer le script sur une VM déjà corrigée ne change rien et n'échoue pas.

## Règles

1. **Paquet** : `bubblewrap` rejoint les paquets installés par `provision.sh`. Installer un paquet déjà présent ne fait
   rien, ce qui suffit à l'idempotence.
2. **Profil AppArmor** : `provision.sh` écrit `/etc/apparmor.d/bwrap` avec le contenu exact ci-dessus, puis le charge
   par `apparmor_parser -r`. Rejoué, il réécrit le même contenu et recharge le profil sans erreur. Même façon de faire
   que `/etc/sysctl.d/90-forge.conf`.
3. **Pas de relâchement global** : la forge ne passe pas `kernel.apparmor_restrict_unprivileged_userns` à 0. Cette
   protection d'Ubuntu reste active pour tous les autres programmes. Seul `/usr/bin/bwrap` reçoit le droit `userns`.
   *Décision PO* : un correctif ciblé plutôt qu'une protection système retirée sur des machines qui exécutent du code
   d'agents.
4. **Ajustements locaux préservés** : le profil inclut `<local/bwrap>`, et `provision.sh` n'écrit jamais dans
   `/etc/apparmor.d/local/`.
5. **Contrôle visible au bilan (prévention, règle d'or 1)** : le `Bilan` de fin de script affiche une ligne `bwrap` qui
   joue `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` et écrit `ok` ou `KO`. Un `KO` est
   visible à chaque provisionnement : un `bubblewrap` absent, ou un profil non chargé après une mise à jour d'Ubuntu ou
   d'AppArmor, se voit sans attendre le message de Codex. Le script garde son `PROVISION_OK` final.
   *Décision PO* : la ligne informe sans arrêter le script, parce que Codex retombe alors sur son `bwrap` embarqué et
   que le reste de la VM reste utilisable. Si l'humain préfère un arrêt, la règle devient « `KO` → sortie non nulle
   avant `PROVISION_OK` ».
6. **Périmètre** : seul `Tools/devvm/provision.sh` change. L'installation de Codex reste hors du script (hors de cette
   task). `CLAUDE.md` ne change pas. Pas de README à créer dans `Tools/devvm/` : le commentaire du bloc explique
   pourquoi le profil existe, avec le constat du 2026-12-19 et le réglage `apparmor_restrict_unprivileged_userns`.

## Definition of Done

- [x] `provision.sh` installe `bubblewrap` *(règle 1)*
- [x] `provision.sh` écrit `/etc/apparmor.d/bwrap` avec le contenu cité, puis le charge par
      `sudo apparmor_parser -r /etc/apparmor.d/bwrap` *(règle 2)*
- [x] Aucune écriture de `kernel.apparmor_restrict_unprivileged_userns` dans le script ni dans
      `/etc/sysctl.d/90-forge.conf` : `grep -n apparmor_restrict Tools/devvm/provision.sh` ne trouve que le
      commentaire *(règle 3)*
- [x] Rien n'est écrit dans `/etc/apparmor.d/local/` *(règle 4)*
- [x] Le `Bilan` affiche `bwrap ok` sur une VM corrigée. **Preuve rouge** consignée au `## Develop log` : profil
      déchargé (`sudo apparmor_parser -R /etc/apparmor.d/bwrap`), la commande du bilan rend `KO` et le
      message `setting up uid map: Permission denied` ou `Failed RTM_NEWADDR`. Profil rechargé ensuite, la ligne rend
      `ok` *(règle 5)*
- [x] `bash -n Tools/devvm/provision.sh` sans erreur
- [x] Idempotence prouvée sur une VM **sans task en `wip-`/`review-` dans son couloir** (`/status`) : le script, lancé
      deux fois de suite, rend `PROVISION_OK` les deux fois, et `/etc/apparmor.d/bwrap` est identique après les deux
      passages (`sha256sum`) *(règles 1, 2)*
- [x] Après provisionnement, `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` rend 0, et
      `cd ~/HealthPlatform && codex sandbox -- sh -c "echo inside"` affiche `inside`
- [x] Règle d'or 7 : le diff de `provision.sh` est relu par l'humain avant le push sur `develop`
- [x] Mesure (règle d'or 5) : avant, cinq VM corrigées à la main le 2026-12-19 ; après, une VM recréée par
      `create-vm.sh` puis `provision.sh` affiche `bwrap ok` sans geste manuel. Cette mesure est constatée à la prochaine
      création de VM ; à défaut, la preuve d'idempotence ci-dessus tient lieu de preuve

## Manual Test Plan

- Sur une VM libre (aucune task en `wip-`/`review-` dans son couloir), depuis le poste :
  `ssh forge-N 'bash -s' < Tools/devvm/provision.sh`. Attendu : une ligne `bwrap      ok` au bilan, puis
  `PROVISION_OK`.
- Relancer la même commande. Attendu : même sortie, aucune erreur.
- Sur la VM :
  - `cat /etc/apparmor.d/bwrap` : le profil cité ;
  - `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true; echo $?` : `0` ;
  - `cd ~/HealthPlatform && codex sandbox -- sh -c "echo inside"` : `inside` ;
  - lancer `codex` : le message « could not find bubblewrap on PATH » n'apparaît plus.
- Contre-épreuve : `sudo apparmor_parser -R /etc/apparmor.d/bwrap`, puis la commande `bwrap` ci-dessus échoue
  (`Permission denied`). Recharger le profil par `sudo apparmor_parser -r /etc/apparmor.d/bwrap` et vérifier que la
  commande réussit de nouveau.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage interne des VM de la forge, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — outillage de développement
- **Exigences DSR honorées** : non applicable — aucun comportement produit
- **INS** : non applicable — aucune donnée patient manipulée
- **Authentification PS** : non applicable — aucun accès PS
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : non applicable — aucun acte sur une donnée de santé ; le script n'écrit aucun journal applicatif
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — VM de développement, aucune donnée de santé réelle ; le bac à sable de Codex isole
  davantage les commandes des agents, sans rien exposer de plus
- **AIPD / impact RGPD** : inchangé — aucun traitement de données personnelles

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. La preuve est la
  ligne du bilan, vue `KO` puis `ok` (règle 5), et les deux commandes de la DoD.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent.
- **Pilotage** : `**Repos**: forge`, donc `/pilote` sérialise cette task avec toute autre task du plan de contrôle.
  Rejouer `provision.sh` sur une VM pendant un cycle relance `apt-get update` et réinstalle des paquets : le faire
  seulement sur une VM libre.

## Branches

> api-mail        basculé : feat/hpf-task-546-liste-des-messages-au-clavier (task-546 en done-) → develop @e5dba884
>
> client-angular  basculé : feat/hpf-task-546-liste-des-messages-au-clavier (task-546 en done-) → feature/nova-mss-weda-integration @a5445194

- forge — branche locale de relecture fix/hpf-task-553-vm-bubblewrap-pour-le-bac-a-sable-de dans /home/forge/relecture-task-553, depuis origin/develop. Règle d’or 7, relecture humaine avant envoi.
- forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
- Journal de début de cycle synchronisé par lane.sh sync avant la réservation. Dépendance task-554 vérifiée en done.

## Timings

*(généré par `tools/timing/report.sh --task task-553 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 13 s | — | — | — | — |
| /develop | ok | 1 min 35 s | — | 3 (4.0 s) | — | forge 0B/3T |
| /review-code | ok | 1 min 47 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | api-mail non touché |
| /lint-angular | skipped | 0.7 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | skipped | 0.5 s | — | — | — | aucune voie touchée |
| /review | ok | 1 min 03 s | — | 2 (2.7 s) | — | forge 0B/2T, Validation humaine et double provisionnement confirmés, forge seule sans PR |
| **Total cycle** | | **5 min 42 s** | **0 (0.0 s)** | **5 (6.7 s)** | **0 (0.0 s)** | |

## Develop log

- forge seul, commit local `bcd830dd` dans le worktree de relecture de forge-5. Seul `Tools/devvm/provision.sh` change. Aucune publication, aucun contrat, endpoint ni parcours. Passe qualité applicative, build et marqueur vert sans objet. Serena : indisponible (hors périmètre), repli git grep. frontend-design : sans objet.
- Avant modification, le bilan n’affichait aucune ligne bwrap. L’environnement Orca de cette session omet /usr/sbin, rétabli dans le PATH du test pour swapon.
- Sur forge-5, profil initial comparé octet par octet au bloc du script. Après `sudo apparmor_parser -R /etc/apparmor.d/bwrap`, exécution du Bilan extrait du script sous `set -euo pipefail` avec rechargement garanti par trap. Résultat réel `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`, puis `bwrap      KO` et `PROVISION_OK`. Profil rechargé immédiatement avec -r.
- Deux exécutions ciblées du bloc AppArmor et du Bilan, les deux donnent `bwrap      ok` et `PROVISION_OK`. SHA-256 initial et après chaque écriture identique, `a8233a819d4e29aaebcf8c6ef93369aae9efd063f6af1bfeec0e0b011f6f6885`. Profil chargé vérifié par aa-status, restriction noyau toujours à 1. Seule occurrence du réglage en commentaire ligne 32, aucune dans 90-forge.conf. Aucun fichier local écrit.
- `bash -n Tools/devvm/provision.sh` et `git diff --check` réussis. `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` code 0 et depuis ~/HealthPlatform `codex sandbox -- sh -c "echo inside"` affiche `inside` sur la VM déjà corrigée.
- Restent le double provisionnement intégral et les contrôles après celui-ci sur VM libre, la relecture humaine avant envoi et la mesure à la prochaine création. forge-5 porte cette fiche wip. La clé SSH de forge-4 n’est pas connue sur forge-5. Aucun apt-get lancé.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- forge approved at `bcd830dd`. Relecteur indépendant `reviewer` en lecture seule. Premier accès aux fichiers refusé, revue refaite avec les références, la fiche, le diff et le fichier complet fournis en entrée. Aucun bloquant. Deux observations non bloquantes conservées pour la relecture humaine. Le diagnostic de bwrap apparaît sur stderr avant le tableau. Un échec du chargement par apparmor_parser arrête le script, seule la ligne de bilan est informative.
- Règles 1b et 1c sans objet. Preuves KO et ok vérifiées dans le journal. Serena : indisponible (hors périmètre), repli git grep côté forge.
- Contrats, code 0. Avertissements de lecture tolérante sur la base, 14 mobile et 13 Angular.

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

## Sonar log

- skipped — api-mail non touché.

## Lint log

- skipped — client-angular non touché.

## Lint mobile log

- skipped — client-mobile non touché.

## E2E log

- skipped — aucune voie touchée.

## Validation finale

### Passage 2 — attente humaine initiale

- Aucun diff depuis le commit approuvé `bcd830dd`. Revue indépendante réutilisée. `green.py check` ne gère pas forge (code 2). Rejeu ciblé réussi de bash -n, comparaison du profil, contrôle du réglage, bilan, bwrap et codex sandbox. Contrats vérifiés à nouveau, code 0, aucun impact sur api-mcp, client-mobile ni client-angular.
- Six critères vérifiés. Le double provisionnement intégral et ses contrôles nécessitent une VM libre. Relecture humaine avant envoi du script et mesure sur la prochaine VM encore attendues. Voir `questions/task-553.md`.
- Aucune reprise. Aucune PR du plan de contrôle. Aucun EPIC associé, tech-writer sans objet.

### Passage 3 — APPROVED

Le 19 décembre 2026, l’humain a relu `bcd830dd` et autorisé son envoi sous condition de deux passages complets sur une VM libre. Le coordinateur a confirmé les deux passages depuis le poste sur forge-3, libre après task-549, sans fiche wip ni review dans ce couloir. Le fichier joué par `ssh forge-3 'bash -s' < provision.sh` a pour SHA-256 `d6672fbf903466a767012c3ce6c92863cdbe17bc13492b52f4fef3c12613a45c`.

| Passage complet | Code | Bilan | Fin du script | SHA-256 de /etc/apparmor.d/bwrap (préfixe transmis) |
|---|---|---|---|---|
| 1 | 0 | `bwrap ok` | `PROVISION_OK` | `a8233a819d4e29aa…` |
| 2 | 0 | `bwrap ok` | `PROVISION_OK` | `a8233a819d4e29aa…` |

Le coordinateur confirme que les deux empreintes du profil sont identiques. Après le second passage, `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` a rendu 0 et `cd ~/HealthPlatform && codex sandbox -- sh -c "echo inside"` a affiché `inside`. La condition d’envoi est remplie.

La preuve d’idempotence satisfait le dernier critère de la fiche. La mesure sur VM neuve reste prévue à la prochaine création.

Sur forge-5, l’empreinte du script intégré est identique à celle du fichier relu et exécuté sur forge-3. La revue indépendante de `bcd830dd` reste valable. Vérifications rejouées sur le fichier intégré, syntaxe Bash, profil identique, restriction noyau à 1, bilan `bwrap ok` puis `PROVISION_OK`, commande bwrap et sortie `inside` de Codex. Contrats revérifiés sans impact pour les trois consommateurs. Aucun changement applicatif. Zéro reprise de code et aucun EPIC à documenter.

## PRs

Plan de contrôle seul, sans PR. Commit relu `bcd830dd` intégré à `develop` par `9b9d4c71`. Présence du commit et identité du script vérifiées sur `origin/develop` après envoi par `lane.sh sync`. Résolution et preuves publiées dans `28998883`.

## Amélioration continue

- La ligne bwrap du bilan prévient une régression silencieuse après reprovisionnement. La preuve réelle sans profil confirme que le diagnostic reste visible et que PROVISION_OK est conservé.

## Merged

- 2026-12-19T14:23Z — `/merge task-553 --i-tested` (humain). Plan de contrôle seul, sans PR : commit relu `bcd830dd`, intégré
  par `9b9d4c71`, tous deux vérifiés sur `origin/develop`. Rien à merger ni à supprimer.
