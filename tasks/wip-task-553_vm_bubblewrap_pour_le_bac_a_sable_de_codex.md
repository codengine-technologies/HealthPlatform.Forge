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

- [ ] `provision.sh` installe `bubblewrap` *(règle 1)*
- [ ] `provision.sh` écrit `/etc/apparmor.d/bwrap` avec le contenu cité, puis le charge par
      `sudo apparmor_parser -r /etc/apparmor.d/bwrap` *(règle 2)*
- [ ] Aucune écriture de `kernel.apparmor_restrict_unprivileged_userns` dans le script ni dans
      `/etc/sysctl.d/90-forge.conf` : `grep -n apparmor_restrict Tools/devvm/provision.sh` ne trouve que le
      commentaire *(règle 3)*
- [ ] Rien n'est écrit dans `/etc/apparmor.d/local/` *(règle 4)*
- [ ] Le `Bilan` affiche `bwrap ok` sur une VM corrigée. **Preuve rouge** consignée au `## Develop log` : profil
      déchargé (`sudo apparmor_parser -R /etc/apparmor.d/bwrap`), la commande du bilan rend `KO` et le
      message `setting up uid map: Permission denied` ou `Failed RTM_NEWADDR`. Profil rechargé ensuite, la ligne rend
      `ok` *(règle 5)*
- [ ] `bash -n Tools/devvm/provision.sh` sans erreur
- [ ] Idempotence prouvée sur une VM **sans task en `wip-`/`review-` dans son couloir** (`/status`) : le script, lancé
      deux fois de suite, rend `PROVISION_OK` les deux fois, et `/etc/apparmor.d/bwrap` est identique après les deux
      passages (`sha256sum`) *(règles 1, 2)*
- [ ] Après provisionnement, `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` rend 0, et
      `cd ~/HealthPlatform && codex sandbox -- sh -c "echo inside"` affiche `inside`
- [ ] Règle d'or 7 : le diff de `provision.sh` est relu par l'humain avant le push sur `develop`
- [ ] Mesure (règle d'or 5) : avant, cinq VM corrigées à la main le 2026-12-19 ; après, une VM recréée par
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
