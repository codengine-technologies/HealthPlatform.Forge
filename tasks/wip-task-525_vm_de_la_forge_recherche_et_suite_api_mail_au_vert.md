# todo-task-525 — VM de la forge : la recherche et la suite api-mail au vert

**Repos**: forge, api-mail *(forge : plan de contrôle `HealthPlatform.Forge` — `Tools/devvm/` (`provision.sh`,
**Couloir**: desktop-dev-x2c
`e2e-prereqs.sh`, `workspace.sh`), `.claude/commands/review.md`, `CLAUDE.md` ; api-mail : seulement les tests qui ne
sont pas portables sous Linux, si le diagnostic l'établit)*
**Dependencies**: aucune. Ne chevauche ni task-520 ni task-523 (fichiers distincts), sauf `CLAUDE.md` (sections
différentes).
**Priorité**: 1. Tant qu'elle n'est pas faite, aucune task api-mail lancée par `/pilote` ne peut finir proprement sur
une VM : `/e2e` y est rouge sur `develop`, et la suite api-mail aussi.

> **Mode d'exécution.** Task du plan de contrôle, qui se diagnostique **sur les VM** par `ssh forge-N` : implémentée
> **à la main, dans une session Claude du poste, par l'humain**, qui relit le diff avant le push (règle d'or 7).
> Jamais par `/pilote` ni `/forge`. La partie api-mail, si elle existe, suit le cycle ordinaire (branche, PR, HAG).

> **Origine.** Demande humaine du 2026-12-12, après task-522 (PR api-mail #397). Son `/e2e` est rouge sur forge-1 :
> 14 parcours, tous hors diff. Ensuite, sa validation finale a ouvert la PR malgré 10 tests api-mail rouges, qualifiés
> « d'environnement ». task-519 avait déjà écrit : « La recherche est en panne sur les VM : à instruire par une task. »

## Ce qui est établi

- **La recherche répond HTTP 409 en e2e sur forge-1**, sur `develop` comme sur les branches de task (task-519,
  task-522). Le 409 est le `ConflictException` « le modèle d'embedding actif ne produit pas des vecteurs de la dimension
  de ceux déjà indexés ». 12 parcours rouges : mobile E2E-SEARCH-002 et 003 ; Angular E2E-SEARCH-002 à 007, 009, 010,
  012 et 015. Sur le poste Windows, les mêmes parcours sont verts.
- **Le profil e2e n'utilise ni OpenAI ni Ollama** : son faux fournisseur (`tests/mss.mail.e2e/FakeAi/FakeAiServer.cs`)
  sert des vecteurs de 768 dimensions. `appsettings.json` déclare 1536 pour OpenAI et 1024 pour Ollama. Le 409 veut donc
  dire que la configuration IA vue par l'API e2e de la VM, ou les vecteurs déjà en base, ne sont pas ceux du poste.
  Deux pistes : les secrets de l'AppHost que `e2e-prereqs.sh` recopie depuis `Api/Mail/.env` du poste, et les bases
  du conteneur partagé `postgres-pgvector`.
- **La suite api-mail a des rouges sur `develop` sous Linux, sur les VM** (task-508, task-522) :
  - `MdnServiceTests` : fins de ligne (CRLF attendu, LF lu) ;
  - un test TLS (suite de chiffrement) ;
  - 4 tests pgvector : `different vector dimensions 3 and 1536` ;
  - `Le_maintien_des_partitions…` : rouge dans la suite, vert seul (ordre d'exécution, base partagée) ;
  - 3 bancs GreenMail / SMTP.
- **La validation finale n'a pas suivi son playbook.** `.claude/commands/review.md` (étape 1) : « Any non-zero exit on
  build/test → validation FAILS […] Do NOT attempt a fix. » task-508 a accepté ces rouges en les déclarant « non liés
  au diff ». task-522 l'a cité comme précédent et a ouvert la PR #397. C'est une récidive de lecture (règle d'or 3) :
  une suite rouge sur `develop` n'exempte de rien.

## Objective

Sur chaque VM (`forge-1` à `forge-3`), `develop` passe **au vert** pour `/e2e` (voies mobile et Angular, porte `gate`)
et pour la suite complète d'api-mail, sans quarantaine ni bypass. Ce qui manquait est posé par les scripts idempotents
de `Tools/devvm/`, pour qu'une VM recréée soit verte du premier coup. La validation finale ne peut plus ouvrir de PR
sur une suite rouge, même si `develop` l'est aussi.

## Definition of Done

- [ ] **Diagnostic consigné dans la task, cause mesurée par famille** (pas d'hypothèse) : recherche 409, MDN,
      TLS, pgvector, partitions, GreenMail / SMTP. Pour chacune : la cause, la preuve (commande et sortie), et la
      réponse à la question « environnement de la VM ou test non portable ? ».
- [ ] **Recherche** : la cause du 409 est corrigée là où elle naît. C'est `e2e-prereqs.sh` si c'est une variable
      recopiée, ou `provision.sh` / `workspace.sh` si c'est un état de la VM. `/e2e` sur `develop` est vert sur
      forge-1, avec les 12 parcours de recherche verts (verdict `gate` cité).
- [ ] **Suite api-mail** : `dotnet test HealthPlatform.Api.Mail.sln` sur `develop` vert sur forge-1. Chaque rouge
      d'environnement est corrigé par l'outillage de la VM, et chaque test non portable par une PR api-mail. Un test
      dépendant de l'ordre est rendu indépendant, pas désactivé.
- [ ] **Vert des trois VM** : après `bash Tools/devvm/e2e-prereqs.sh forge-1 forge-2 forge-3` (et `provision.sh` si
      touché), `/e2e` et la suite api-mail de `develop` sont verts sur forge-2 et forge-3. Résultat noté ici.
- [ ] **Preuve rouge → vert** : pour chaque correctif d'outillage, l'état d'avant est vu rouge sur une VM, puis vert.
      Exemple : le 409 reproduit, puis disparu.
- [ ] **Prévention, `.claude/commands/review.md`** : l'étape 1 dit en clair qu'un test rouge aussi rouge sur `develop`
      ne permet pas d'ouvrir la PR. La validation échoue, `questions/{task-id}.md` nomme les tests et dit s'ils sont
      rouges sur `develop`, et la décision revient à l'humain.
- [ ] **Prévention, contrôle d'environnement** : `Tools/devvm/` gagne un contrôle rapide, joué par
      `e2e-prereqs.sh` en fin de pose. Il sonde la dimension servie par l'API e2e et la configuration IA vue par
      l'AppHost, et sort non nul sur un écart. Il a des tests si c'est un script avec de la logique.
- [ ] `CLAUDE.md`, section « Couloirs parallèles » : une ligne dit ce qu'une VM doit avoir pour être verte, et le
      contrôle qui le vérifie.
- [ ] PR api-mail #397 (task-522) : la PR et le task file notent que sa suite rouge relevait de cette task.

## Manual Test Plan

1. `ssh forge-1`, puis sur `develop` : `cd ~/HealthPlatform/Api/Mail && dotnet test HealthPlatform.Api.Mail.sln`.
   Attendu : 0 échec.
2. Sur forge-1, `/e2e` hors task sur `develop` (ou la commande de `agents/e2e.md` pour les deux voies ensemble).
   Attendu : porte `gate` verte, parcours E2E-SEARCH verts sur les deux voies.
3. Depuis le poste : `bash Tools/devvm/e2e-prereqs.sh forge-2`. Attendu : le contrôle d'environnement passe. Puis
   rejouer 1 et 2 sur forge-2.
4. Fausser volontairement la configuration IA sur une VM (la variable identifiée au diagnostic). Attendu : le
   contrôle d'environnement sort non nul et nomme l'écart. Puis restaurer.
5. Lancer `/pilote` sur une petite task api-mail. Attendu : `/e2e` vert et `/review` sans test rouge accepté.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage des VM de la forge
- **Vague Ségur** : hors Ségur — aucune fonction produit touchée
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient manipulé (jeux e2e synthétiques)
- **Authentification PS** : non applicable
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucune trace produit modifiée
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — VM de développement, jeux de test synthétiques. Les secrets recopiés du poste restent
  hors dépôt (`~/.forge-vm.env`, 600), et le contrôle d'environnement n'affiche aucune valeur de secret
- **AIPD / impact RGPD** : inchangé

## Branches

> **Mode** : plan de contrôle + diagnostic sur les VM. `/start` lancé par l'humain le 2026-12-12 sur le poste. La partie
> `forge` se fait dans la session, sur `develop` du plan de contrôle, et l'humain relit le diff avant le push (règle 5,
> règle d'or 7), comme task-347, task-433 et task-484.

- `forge` (plan de contrôle, racine du workspace) : **aucune branche**.
- `api-mail` (pushed) : chore/task-525-vm-de-la-forge-recherche-et-suite-api — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/task-525-vm-de-la-forge-recherche-et-suite-api (ne recevra de commit que si le diagnostic désigne un test non portable)
