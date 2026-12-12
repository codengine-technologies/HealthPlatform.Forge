# todo-task-522 — api-mail : l'AppHost ne tient plus de lock file NuGet

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: —
**Single frontend**: true
**Priorité**: 3. Outillage des couloirs : supprime une modification parasite permanente sur les VM de la forge.

> **Origine.** Décision humaine du 2026-12-12 (option A), après l'annulation du premier `/pilote` : le fichier
> `Api/Mail/src/AppHost/packages.lock.json` a été trouvé modifié, non commité, sur forge-1 et forge-3.

> **Une seule couche, justifiée.** La task ne touche que le projet AppHost d'api-mail, qui n'est pas livré : il
> orchestre l'environnement local, le banc de charge et les voies e2e. Aucun frontend, aucun contrat, aucun endpoint.

## Ce qui est établi

- `Api/Mail/Directory.Build.props` active `RestorePackagesWithLockFile` pour tous les projets. Ni le dépôt ni la CI
  n'activent `RestoreLockedMode` ou `--locked-mode` : une restauration ne refuse jamais un lock file différent, elle le
  réécrit.
- Le SDK `Aspire.AppHost.Sdk` ajoute à l'AppHost deux paquets **propres à la plateforme** :
  `Aspire.Dashboard.Sdk.{rid}` et `Aspire.Hosting.Orchestration.{rid}`. Le lock file commité porte `win-x64`.
- Toute restauration sous Linux (VM `forge-1` à `forge-3`, runner `ubuntu-latest` de la CI) réécrit ces deux entrées en
  `linux-x64`, avec d'autres `contentHash`. Toute restauration sous Windows les remet en `win-x64`.
- `src/AppHost/packages.lock.json` est le **seul** lock file d'api-mail qui contienne `win-x64`
  (`git grep -l win-x64 -- '*packages.lock.json'`).
- Les versions des paquets sont épinglées par la gestion centrale (`Directory.Packages.props`). Sans lock file,
  l'AppHost garde donc ses versions directes ; seul le verrou des versions transitives disparaît.

**Conséquences du ping-pong** :
- le dépôt reste sale en permanence sur les VM ;
- `/develop` peut embarquer ce fichier dans une PR ; une fois mergé, c'est le poste Windows qui le verra modifié ;
- si `develop` change ce lock (montée d'Aspire), `Tools/repos/pull.sh` ne peut plus avancer api-mail sur une VM qui
  porte la modification locale.

## Objective

Le projet AppHost d'api-mail ne tient plus de lock file NuGet. Une restauration, sous Windows comme sous Linux, ne
laisse plus aucun fichier modifié dans le dépôt. Les autres projets d'api-mail gardent leur lock file, inchangé.

## Definition of Done

- [ ] `src/AppHost/mss.mail.AppHost.csproj` porte `<RestorePackagesWithLockFile>false</RestorePackagesWithLockFile>`,
      avec un commentaire qui en donne la raison (paquets Aspire propres à la plateforme, ping-pong Windows / Linux)
- [ ] `src/AppHost/packages.lock.json` est supprimé du dépôt
- [ ] Aucun autre `packages.lock.json` d'api-mail n'est modifié (`git diff --stat` ne liste que les deux fichiers
      ci-dessus)
- [ ] Build de la solution : 0 erreur, aucun nouvel avertissement
- [ ] Tests de la solution : 0 échec
- [ ] **Preuve du correctif, vue rouge puis verte**, consignée dans le `## Develop log` : sur `develop`, une restauration
      sous Linux (une VM de la forge, ou un conteneur `mcr.microsoft.com/dotnet/sdk:10.0`) laisse
      `src/AppHost/packages.lock.json` modifié ; sur la branche, la même restauration laisse `git status --porcelain`
      vide
- [ ] La même restauration sous Windows laisse aussi `git status --porcelain` vide
- [ ] L'AppHost démarre toujours : `/e2e` vert sur les voies jouées (il monte le backend par l'AppHost)
- [ ] Aucun test d'intégration ajouté : aucun comportement atteignable par un endpoint ne change (règle 1b non
      applicable, justifié ici)

## Manual Test Plan

1. Sur le poste Windows, sur la branche de la task : `cd Api/Mail && dotnet restore HealthPlatform.Api.Mail.sln`, puis
   `git status --porcelain` → aucune ligne.
2. Lancer l'AppHost de dev (`dotnet run --project src/AppHost`) : le dashboard Aspire s'ouvre, api-mail démarre, Seq
   reçoit les journaux.
3. Sur une VM de la forge (`ssh forge-1`), dans `~/HealthPlatform/Api/Mail`, sur la même branche :
   `dotnet restore HealthPlatform.Api.Mail.sln`, puis `git status --porcelain` → aucune ligne.
4. Ouvrir la messagerie (weda2 ou mobile) contre l'AppHost du poste, lire un mail : rien ne change pour le médecin.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de développement, l'AppHost n'est pas livré
- **Vague Ségur** : hors Ségur — aucune fonction produit touchée
- **Exigences DSR honorées** : non applicable — aucun comportement produit modifié
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : non applicable — aucun parcours d'authentification touché
- **Habilitations** : non applicable — aucun contrôle d'accès touché
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : non applicable — aucun évènement journalisé ajouté ni retiré
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — l'AppHost orchestre des environnements de développement, de banc et d'e2e, jamais la
  production
- **AIPD / impact RGPD** : inchangé — aucun traitement de données modifié

## Branches
- `api-mail` (pushed) : feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock

## Timings

*(généré par `tools/timing/report.sh --task task-522 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 32 s | — | — | — | — |
| **Total cycle** | | **32 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
