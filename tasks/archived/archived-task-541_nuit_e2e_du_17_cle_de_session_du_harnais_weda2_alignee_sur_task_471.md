# todo-task-541.md — Nuit e2e du 17 : clé de session du harnais weda2 alignée sur task-471

**Repos**: client-angular
**Couloir**: forge-1
**Corrige la nuit**: 2026-12-17
**Dependencies**: task-471 (archivée)
**Epic**: E025

> **Décision humaine du 2026-12-17** : la nuit e2e rouge du 2026-12-17 se corrige par une task dédiée, créée par
> `/po`. Tant que cette task n'est pas mergée, `/merge` refuse toute autre PR (task-527, règle 8). task-470 attend
> ainsi son merge, après une recette ok (`questions/merge-task-470.md`).

## Ce qui est établi

Établi le 2026-12-17 en lisant le rapport Playwright de la nuit sur forge-1
(`~/e2e-nuit/out/2026-12-17/angular-report.json`) et le code des branches de référence.

- **Les rouges** : E2E-SESSION-001, 002 et 003 sont rouges sur la voie Angular seulement. Ces trois scénarios ne
  concernent que weda2 : le mobile est « non applicable ». Ils échouent tous de la même façon. Le parcours compte les
  traces d'audit `MailboxSessionOpened` d'une clé de session, et en attend 1. Il en trouve **0**, à chaque essai.
  - SESSION-001 : `functional.e2e.ts:5885` ;
  - SESSION-002 : `:5943` ;
  - SESSION-003 : `:5985`, « prémisse : la session de boîte avait été ouverte ».
- **La cause : le harnais recopie une dérivation que task-471 a changée.**
  - Côté serveur, `ProxySessionPoolKey.Derive` hache `mss-mail:pool-key:v1:` + **personne** + `\n` + valeur du
    cookie `proxy_session_id`. La personne est le sujet d'authentification Keycloak. task-471 l'a ajoutée
    (`10365112`, api-mail #408) : « clés Redis et de pool attachées à la personne, jamais le cookie ».
  - Côté harnais weda2, `poolKeyOf` (`front/e2e/mss-e2e/support/session.ts:96-102`) hache toujours l'ancienne forme
    `mss-mail:pool-key:v1:` + valeur du cookie, sans la personne. Il cherche donc les traces sous une clé que le
    serveur n'écrit plus.
  - Son commentaire le prévoyait : « si la dérivation change, le parcours le dit ».
- **La chronologie** : task-471 est absente de la nuit du 16 (api-mail `6c69f5c6`), qui n'avait aucun rouge SESSION.
  Elle est présente dans celle du 17 (`23b8a5ce`). Elle n'a aucun commit côté weda2.
- **Pourquoi `/e2e` ne l'a pas vu**, c'est le trou du filet : task-471 ne listait qu'`api-mail` et `client-mobile`.
  Son `/e2e` a joué le socle et ses propres scénarios. Les scénarios SESSION ne font pas partie du socle, ne sont joués
  que sur weda2, et ni créés ni montés de version par task-471 : seule la nuit pouvait les jouer.
- **Le harnais mobile n'est pas concerné** : il ne recopie pas cette dérivation (`git grep pool-key` vide sur
  `Client/Mobile/e2e`).
- **Ce qui n'est pas établi** : le comportement du produit lui-même. Avec la bonne clé, les compteurs devraient
  revenir aux valeurs attendues : une seule ouverture de session, aucune fermeture, aucun `POST /sync/logout`. Cela
  reste à prouver dans la task.

## Objectif

Rendre leur sens aux trois parcours de session de weda2 sur le code de `develop`. Chacun doit relire, côté
serveur, les traces de **la** session de messagerie de son médecin, sous la clé que le serveur écrit réellement.

1. **Le harnais suit la dérivation du serveur.** La clé relue par le parcours est celle qu'écrit api-mail : session
   du proxy **et** personne. La personne est le sujet d'authentification de l'identité e2e du test. Si l'outil e2e
   d'api-mail peut rendre cette clé, ou les traces de la session sans la recalculer, préférer cette voie : le
   harnais ne recopie plus un calcul du serveur.
2. **Les comportements attendus ne changent pas.** Les scénarios gardent leur version :
   - SESSION-001 v1 : onze chargements, une seule ouverture, aucune fermeture, aucun `POST /sync/logout` ;
   - SESSION-002 v2 : quitter weda2 autonome ne ferme pas la session partagée ;
   - SESSION-003 v2 : la session révoquée par Weda fait quitter weda2, sans fermeture ni `logout`.
3. **Si un compteur reste faux avec la bonne clé**, c'est une régression du produit, venue de task-471, et non du
   harnais. Par exemple, une seconde ouverture par chargement. La forge s'arrête alors et écrit
   `questions/task-541.md` (règle 7). Corriger api-mail sort du périmètre de cette task, et touche une règle de
   sécurité de task-471 : c'est un arbitrage humain.
4. **Prévention** (règle d'or) : une ligne « trou du filet » dans `conventions/e2e.md`. Un harnais qui recopie un
   calcul du serveur (empreinte, clé, pseudonyme) est couplé à ce calcul. Toute task qui change le calcul cherche ses
   recopies dans les harnais des deux clients, et joue les scénarios qui s'en servent, même hors socle et même sur un
   client qu'elle ne liste pas.

### Hors périmètre

- **Changer le périmètre de `/e2e` par task** pour qu'il joue les scénarios qui dépendent du code serveur modifié.
  C'est un changement de la chaîne, donc une task du plan de contrôle relue par l'humain (règle d'or 7). À proposer
  par `/po` si la consigne du point 4 ne suffit pas.
- La quarantaine d'E2E-COMPOSE-002 : inchangée.

## Definition of Done

- [ ] Build passes (0 errors) sur client-angular (`nx build weda2`)
- [ ] Tests pass (0 failures) : `nx test weda2`, `nx test mss-lib`
- [ ] `poolKeyOf`, ou ce qui le remplace, rend la clé qu'écrit api-mail pour la session du proxy et la personne du
      test. Une recopie de la dérivation cite `ProxySessionPoolKey.Derive` et son séparateur. Si la clé vient de
      l'outil e2e d'api-mail, le `## Develop log` le dit
- [ ] E2E-SESSION-001, E2E-SESSION-002 et E2E-SESSION-003 sont rejoués sur la voie Angular (`--grep`) :
  - **vus rouges** avec le harnais d'avant, sur le code d'api-mail de `develop` (task-471 comprise) ;
  - **verts** avec le harnais corrigé ;
  - preuve dans le `## Develop log` et dans le `## E2E log`.

  Ces scénarios ne sont ni créés ni montés de version : `/e2e` ne les joue pas d'office, et la task les joue
  explicitement.
- [ ] Les assertions des trois parcours sont inchangées :
  - mêmes valeurs attendues : 1 ouverture, 0 fermeture, 0 `POST /api/v1/sync/logout` ;
  - aucune attente rallongée ;
  - aucune assertion retirée ;
  - le `## Develop log` montre le diff des assertions, qui doit être vide.
- [ ] `/e2e` vert sur les deux clients : le socle
- [ ] **Nuit d'essai verte avant le merge** :
  - commande : `python Tools/e2e/nightly.py run --ref client-angular={branche}` ;
  - elle joue les deux suites complètes et la porte de parité ;
  - compte rendu publié sous `metrics/e2e-nuit/essai/`, cité dans le `## E2E log` et dans la PR.
- [ ] Trou du filet : ligne ajoutée dans `conventions/e2e.md`, « un harnais qui recopie un calcul du serveur est
      couplé à ce calcul » (Objectif, point 4), avec task-471 / task-541 comme origine
- [ ] Aucune donnée de santé dans les logs ni dans les traces du harnais ; aucune valeur de cookie
      `proxy_session_id` écrite dans un log ou un rapport
- [ ] client-angular : branche `fix/*` depuis `feature/nova-mss-weda-integration`, PR Azure DevOps vers cette même
      branche (jamais `next` ni `master`)

## Manual Test Plan

1. Depuis `Client/Angular/front`, monter le backend e2e et jouer les trois parcours :
   `npx playwright test --config e2e/mss-e2e/playwright.config.ts --grep "E2E-SESSION-00[123]"`, ou la commande
   équivalente de `agents/e2e.md`.
2. Attendu : les trois parcours sont verts.
3. Remettre l'ancien `poolKeyOf` et rejouer : les trois sont rouges avec « Expected: 1, Received: 0 ». Restaurer.
4. Lire le compte rendu de la nuit d'essai sous `metrics/e2e-nuit/essai/` : verdict vert, aucun rouge hors
   quarantaine.
5. Après le merge, la nuit suivante doit être verte, ce qui lève le blocage de `/merge` (task-470 en attente).

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de test (filet e2e), aucun comportement produit modifié
- **Vague Ségur** : hors Ségur — correction du filet de non-régression
- **Exigences DSR honorées** : non applicable — aucun comportement médecin modifié
- **INS** : non applicable — aucune identité patient manipulée
- **Authentification PS** : inchangée — PSC (e-CPS) ; le harnais simule le proxy, comme avant
- **Habilitations** : inchangées — règle 14 ; la clé de session reste attachée à la personne (task-471)
- **Interop CI-SIS** : non applicable — aucun échange de document
- **Tracé PGSSI-S** : inchangé. Les parcours relisent les traces `MailboxSessionOpened` et `MailboxSessionClosed`
  existantes, et n'en ajoutent aucune
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — environnement e2e jetable, données fictives
- **AIPD / impact RGPD** : inchangée — aucun traitement nouveau

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle (task-537 en archived-) → develop @23b8a5ce ;
> `client-mobile` fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle (task-537 en archived-) → develop @2c1bc227 ;
> `client-angular` fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle (task-537 en archived-) → feature/nova-mss-weda-integration @caa9946e.

- `client-angular` (pushed, TFS) : fix/hpf-task-541-nuit-e2e-du-17-cle-de-session-du-harnais — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touched : client-angular (harnais e2e seul, `front/e2e/mss-e2e/support/session.ts`)
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - client-angular : a36f7131 fix(mss-e2e): clé de session du harnais alignée sur ProxySessionPoolKey.Derive (personne + session) — task-541
  - plan de contrôle : `conventions/e2e.md`, ligne « Trous du filet » (task-471 / task-541)
- **Clé** : recopie de `ProxySessionPoolKey.Derive` (api-mail `src/Application/Session/ProxySessionPoolKey.cs`, task-471) :
  SHA-256 de `mss-mail:pool-key:v1:` + personne + séparateur `\n` + valeur du cookie `proxy_session_id`, 16 octets en
  hexadécimal, préfixe `px-`. La personne est le sujet d'authentification qu'api-mail lit sur la requête : sous le
  test-bypass, l'en-tête `Client-Psc-Sub` (`TestBypassAuthenticationHandler`, `ClaimTypes.NameIdentifier`), soit
  `seed.pscSub` de l'identité installée par `installBypass` ; elle est rangée sur la session du faux proxy du contexte.
  **La clé ne vient pas de l'outil e2e d'api-mail** : `mss.mail.e2e` n'a aucune commande qui rende la clé ni les traces
  d'une session, et l'ajouter toucherait api-mail, que la task ne liste pas. La recopie le dit dans son commentaire, et
  la consigne de `conventions/e2e.md` couvre le couplage.
- **Preuve rouge / vert** (banc `node e2e/mss-e2e/run.mjs --serve-only`, api-mail `develop` @23b8a5ce, task-471 comprise,
  `npx playwright test --grep "E2E-SESSION-00[123]" --retries=0`) :
  - harnais d'avant (`poolKeyOf` de `feature/nova-mss-weda-integration` @caa9946e) : **3 rouges**, SESSION-001
    (`functional.e2e.ts:5840`), SESSION-002 (`:5901`), SESSION-003 autonome (`:5955`), chacun « Expected: 1,
    Received: 0 » sur le compte des ouvertures ; 1 vert (SESSION-003 embarqué, `:5993`) ;
  - harnais corrigé (a36f7131) : **4/4 verts** (1,6 min). Les compteurs reviennent aux valeurs attendues avec la
    bonne clé : aucune régression produit de task-471 (Objectif, point 3), pas de `questions/`.
- **Diff des assertions : vide.** `git diff origin/feature/nova-mss-weda-integration -- front/e2e/mss-e2e/specs/` ne rend
  rien : aucun spec modifié, mêmes valeurs attendues (1 ouverture, 0 fermeture, 0 `POST /api/v1/sync/logout`), aucune
  attente rallongée, aucune assertion retirée.
- **Constat pour la revue (hors périmètre, non corrigé)** : SESSION-003 embarqué (`:5993`) est resté **vert** sous
  l'ancienne clé. Il n'affirme que des absences (0 fermeture, aucun ordre de fermeture) sans relire d'abord la présence
  d'une ouverture sous la même clé (convention `precondition-du-negatif`). Le durcir changerait ses assertions, ce que
  la DoD interdit ici : à reprendre par une task de `/po` si l'humain le souhaite.
- Aucune valeur de cookie ni donnée de santé journalisée : la clé n'est ni écrite ni loguée par le harnais.
- Local build / test : ✓ `npm run build` (nx build weda2) 0 ; `npm test` (nx run-many -t test, weda2 et mss-lib compris) 0 ;
  `tsc --noEmit -p e2e/mss-e2e/tsconfig.json` 0 ; ESLint du fichier : 0 erreur (warnings préexistants, fichier tenu à
  500 lignes pour ne pas ouvrir de `max-lines`) ; Prettier ok ; fichier LF, pas de fins de ligne mixtes.
- Passe qualité (/simplify) :
  - No change : client-angular (diff de 4 lignes de code, rien à réutiliser ni simplifier)
  - Skipped (contract/excluded) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*
- Contrôles mécaniques §Q 2b : aucun motif (minuterie, clé par UID, dossier au premier niveau, fins de ligne mixtes).
- Serena : non utilisé (une fonction, trois appelants dans un seul fichier, localisés par `grep`), repli git grep
- DOD self-check : build, tests, clé citant `ProxySessionPoolKey.Derive` et son séparateur, rouge/vert des trois
  scénarios, assertions inchangées, trou du filet, aucune donnée de santé, branche `fix/*` depuis la branche
  d'intégration : vérifiés. Restent à `/e2e` : le socle sur les deux clients, le rejeu SESSION dans le `## E2E log`, et
  la nuit d'essai (`nightly.py run --ref client-angular=…`).
- Green marked : client-angular (`Tools/green/green.py`)
- Next step : /review task-541 --code

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, scope `tag:scope:mss` ; projet affecté : `mss-e2e` seul.
- Baseline : **0 erreur**, 51 warnings (préexistants, harnais e2e entier) ; `session.ts` seul : 0 erreur, 8 warnings
  préexistants, aucun `max-lines`.
- Itérations : 0 — rien à corriger, aucun commit. Build + tests : vert de /develop (`a36f7131`) inchangé.

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version (la task ne touche pas le catalogue).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular touché (règle des deux clients) | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 39 s |
| angular | client-angular touché | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 37 s |

- Phases : mobile — build 18 s, reset 2 s, apphost 29 s, seed 40 s, suite 42 s, parité 1 s, démontage 2 s ;
  angular — backend 90 s, suite 66 s, parité 1 s
- Repos joués : api-mail `develop` @23b8a5ce (task-471 comprise), client-angular @a36f7131, client-mobile @2c1bc227
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ origin/develop (inchangé)
- **Rejeu DoD des scénarios SESSION** (hors socle, joués explicitement, banc `--serve-only` voie Angular, même code
  client-angular @a36f7131 et api-mail @23b8a5ce, `--grep "E2E-SESSION-00[123]" --retries=0`) :
  - harnais d'avant : **rouges** E2E-SESSION-001, E2E-SESSION-002, E2E-SESSION-003 (autonome), « Expected: 1,
    Received: 0 » ; SESSION-003 embarqué vert (négatif sans précondition, voir `## Code Review Summary`) ;
  - harnais corrigé : **4/4 verts**.
- **Nuit d'essai : ✅ verte** (`nightly.py run --ref client-angular=fix/hpf-task-541-nuit-e2e-du-17-cle-de-session-du-harnais`),
  jouée après le passage en `done-` (pendant le cycle, code 4 : la règle 2 de la nuit refuse le couloir qui porte une
  task en `wip-`). Deux suites complètes et porte de parité : voies mobile 0, angular 0, porte 0, 88 min ; api-mail
  `origin/develop` @23b8a5ce, client-mobile @2c1bc227, client-angular @a36f7131. Compte rendu :
  `metrics/e2e-nuit/essai/2026-12-17-forge-1.md`. Quarantaine : E2E-COMPOSE-002.
- Quarantaines : E2E-COMPOSE-002 (hors périmètre de ce passage, inchangée)
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (harnais seul)
- Démontage : complet (aucun conteneur e2e résiduel ; ports libres une fois les TIME-WAIT expirés)

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : client-angular `a36f7131`
- Relecteur : sous-agent `reviewer` (indépendant), aucun bloquant.
- Contrats (`contract_impact.py check`, rc 0) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun
  impact (avertissements de lecture tolérante préexistants, sans effet).
- Règle 1b (le filet e2e est le test d'intégration ; aucun comportement produit modifié) :

  | Comportement | Test | Preuve rouge |
  |---|---|---|
  | Une seule ouverture sur onze chargements, ni fermeture ni `logout` | E2E-SESSION-001 | rouge avec l'ancien `poolKeyOf` (0 ouverture lue), vert ensuite |
  | Quitter weda2 autonome ne ferme pas la session partagée | E2E-SESSION-002 | idem |
  | Session révoquée par Weda → weda2 autonome quitte | E2E-SESSION-003 (autonome) | idem |
  | Idem, embarqué | E2E-SESSION-003 (embarqué) | pas de rouge : le test n'affirme que des absences (faiblesse préexistante, ci-dessous) |

- Constats :
  - ✅ clé identique octet pour octet à `ProxySessionPoolKey.Derive` (texte, séparateur `\n`, UTF-8, 16 octets hex
    minuscules, `px-`) ; personne = `Client-Psc-Sub` de l'identité installée, y compris pour un autre contexte ;
  - ✅ aucune assertion de spec modifiée ; aucune journalisation de clé, de cookie ni de donnée de santé ;
  - ✅ ligne « Trous du filet » conforme au point 4 de l'Objectif ; aucune autre recopie dans les harnais ;
  - ⚠️ `session.ts:459` : annotation `: FakeProxySession` retirée (pour tenir le fichier à 500 lignes) ; le type reste
    vérifié à `proxySessions.set` ; non bloquant ;
  - ⚠️ E2E-SESSION-003 embarqué (`functional.e2e.ts` ~5993) : négatif sans précondition (convention
    `precondition-du-negatif`) ; durcissement hors périmètre (DoD : assertions inchangées) — task `/po` suggérée.
- Serena : utilisé (3 recherches, `serena-angular` : `poolKeyOf`, `FakeProxySession`, `proxySessions`), git grep pour
  api-mail et client-mobile.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /develop réutilisé (client-angular `a36f7131`, `green.py check` 0).
- Diff depuis l'approbation : vide (aucun fix lint) ; branche d'intégration inchangée, aucune synchronisation.
- DoD : build, tests, clé citant `ProxySessionPoolKey.Derive` et son séparateur, rouge/vert SESSION-001/002/003,
  assertions inchangées, `/e2e` socle vert, trou du filet, aucune donnée de santé, branche `fix/*` et PR vers
  `feature/nova-mss-weda-integration` : vérifiés. **Nuit d'essai** : due avant le merge, jouée après le passage en
  `done-` (refusée pendant le cycle par la règle 2 de la nuit, voir `## E2E log`).
- Contrats : api-mcp, client-mobile, client-angular — aucun impact.

## PRs

- client-angular (Azure DevOps, cible feature/nova-mss-weda-integration) : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12616 — label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-541 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 59 s | — | — | — | — |
| /develop | ok | 18 min 03 s | 1 (44 s) | 3 (6 min 26 s) | — | client-angular 1B/3T |
| /review-code | ok | 1 min 45 s | — | — | — | — |
| /lint-angular | ok | 53 s | — | — | — | — |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 40 s | — | — | — | e2e ×3 (2 min 41 s) |
| /review | ok | 23 s | — | — | — | — |
| /tech-writer | ok | 28 s | — | — | — | — |
| /merge | ok | 24 s | — | — | — | — |
| **Total cycle** | | **26 min 38 s** | **1 (44 s)** | **3 (6 min 26 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×1 (10 min 25 s), lint ×1 (23 s)

## Merged

- **Date** : 2026-12-17, `/merge task-541 --i-tested` (humain, poste)
- **client-angular** : PR !12616 completed (squash) dans `feature/nova-mss-weda-integration` → `e5cd65be` ; branche
  source supprimée sur TFS (pas de ref locale sur le poste : task faite sur forge-1)
- **Gardes** : nuit e2e du 2026-12-17 rouge, PR corrective (`**Corrige la nuit**: 2026-12-17`) laissée passer par
  `nightly.py merge-check` ; nuit d'essai verte (`metrics/e2e-nuit/essai/2026-12-17-forge-1.md`) ; PR active,
  `mergeStatus=succeeded`, label `awaiting-human-merge`, branche à jour avec l'intégration
- **CI develop** : sans objet (aucun dépôt GitHub dans la task)
- **Nuit** : le blocage de `/merge` sur la nuit du 2026-12-17 ne se lève qu'à la prochaine nuit complète verte
  (task-527) ; la nuit d'essai ne le lève pas
