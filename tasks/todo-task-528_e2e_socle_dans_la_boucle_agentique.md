# todo-task-528 — e2e : un socle court dans la boucle agentique, les suites complètes la nuit

**Repos**: forge, api-mail, client-mobile, client-angular *(forge : `agents/e2e.md`, `.claude/commands/e2e.md`,
`.claude/commands/review.md`, `agents/develop.md`, `Tools/e2e/lane_cache.py`, `Tools/e2e/lot.py`, `CLAUDE.md` ; api-mail : catalogue
`Api/Mail/e2e/scenarios.yml` et porte `tests/mss.mail.e2e` ; client-mobile et client-angular : tag `@socle` sur les
tests du socle)*
**Dependencies**: task-527 (l'e2e de nuit tourne, avec au moins une nuit verte enregistrée). Sans filet de nuit,
réduire l'e2e de la boucle supprimerait la non-régression complète.
**Epic**: E018

> Demande humaine du 2026-12-12 : « réserver un test e2e minimaliste pour la boucle agentique (connexion, réception,
> lecture, envoi) ». Arbitrage du 2026-12-13 : **option A**. Les suites complètes ne se jouent plus que la nuit, sur
> les branches de référence (task-527).
>
> Arbitrages de l'humain, le 2026-12-13 :
> - **périmètre par task** : le socle, plus les scénarios du diff. Pas de table « fichiers → domaines » ;
> - **socle** : les quatre gestes seulement (connexion, réception, lecture, envoi). Aucun autre parcours ajouté :
>   biologie, recherche et boîte partagée sont joués la nuit ;
> - **mode lot** (`/e2e --lot`, fin de run `/forge`) : réduit au même périmètre qu'une task, le socle plus les
>   scénarios du diff des tasks du run. Les suites complètes ne se jouent plus que la nuit ;
> - **nuit rouge** : elle bloque `/merge` (task-527), pas les cycles des tasks.
>
> ⚠️ **Cette task change deux règles de `CLAUDE.md`** :
> - « `/e2e` bloquant sans exemption » ;
> - le scénario e2e comme test d'intégration d'un parcours (règle 1b, côté frontend).
>
> Ce sont des changements de chaîne : l'humain relit le diff du plan de contrôle avant le push (règle d'or 7).

## Objectif

Dans la boucle agentique, `/e2e` ne rejoue plus les 206 tests des deux clients. Il joue :
- le **socle**, c'est-à-dire les parcours vitaux du médecin (connexion, réception, lecture, envoi) ;
- les **scénarios que la task crée ou modifie**.

Une task verte passe d'environ 30 min d'e2e à environ 5 à 8 min. Les suites complètes et la parité complète se jouent
chaque nuit (task-527).

### Ce qui est établi

- **Le catalogue** (`Api/Mail/e2e/scenarios.yml`) compte 118 scénarios répartis en 30 domaines (`E2E-SEARCH-…` 12,
  `E2E-SETTINGS-…` 8, `E2E-MAILBOX-…` 7, …). Chaque test de client déclare son scénario par le tag `@E2E-…` et une
  annotation `version`.
- **Candidats du socle** :
  - `E2E-COMPOSE-001` : envoyer un message, le recevoir, le lire, le supprimer. Il couvre à lui seul envoi, réception
    et lecture ;
  - `E2E-INBOX-001` : filtrer la réception, basculer liste / conversation, ouvrir la recherche ;
  - `E2E-DETAIL-001` : lecture d'un message ;
  - `E2E-AUTH-001` et `E2E-AUTH-002` : rester connecté à l'expiration du jeton, se déconnecter ;
  - côté Angular, l'entrée dans weda2 (`E2E-WEDA-001`).
  `/develop` arrête la liste, parmi ces candidats. Le socle couvre les quatre gestes demandés, et eux seuls
  (arbitrage du 2026-12-13). `E2E-INBOX-001` n'y entre que pour la réception, sans ses filtres si un test plus court
  la couvre. 15 tests au plus par client, et le moins possible.
- **La porte `gate`** contrôle la parité entre le catalogue et le rapport **exécuté** de chaque suite. Sur un rapport
  réduit au socle, tous les autres scénarios ressortiraient « manquants ». La porte doit donc connaître le périmètre
  joué.
- **Un scénario nouveau ou modifié doit être vu dans sa task.** Pour un parcours frontend, il tient lieu de test
  d'intégration (règle 1b) et doit être vu rouge puis vert (règle 1c). Le socle seul ne le jouerait jamais avant la
  PR.
- **Le mode lot** (`/e2e --lot`, fin de run `/forge`) joue aujourd'hui les suites complètes, une fois par run.

## Règles

1. **Le socle est déclaré au catalogue**, par un champ `socle: true` sur chaque scénario concerné. Chaque test de
   client qui implémente un scénario du socle porte le tag `@socle`. La porte vérifie que les deux concordent.
2. **Par task, `/e2e` joue le socle et les scénarios du diff.** Les scénarios du diff sont ceux que le diff du
   catalogue ajoute ou dont il monte la `version`, et ceux dont un test de client a changé. Les deux voies se jouent
   sur un seul montage (task-519), avec `--grep`.
3. **La porte rend son verdict sur le périmètre joué** : tests rouges et parité du socle et des scénarios du diff. Le
   reste du catalogue est contrôlé la nuit (task-527). Le `## E2E log` dit le périmètre : « socle + N scénarios du
   diff ».
4. **Le reste ne change pas.**
   - Un rouge du périmètre joué bloque, y compris un rouge déjà présent sur `develop`.
   - La quarantaine et la divergence restent des décisions humaines.
   - La reprise d'un parcours rouge rejoue d'abord ses scénarios.
   - `/review` refuse une PR sans `## E2E log` vert.
5. **Le mode lot joue le même périmètre qu'une task** (arbitrage du 2026-12-13) : le socle, plus l'union des
   scénarios du diff des tasks du run, sur la staging. Le label `awaiting-e2e-lot` et son refus par `/merge` ne
   changent pas.
6. **Une nuit rouge ne bloque aucun cycle de task.** Elle bloque `/merge` (task-527, règle 8) jusqu'à la nuit verte
   suivante, sauf pour la PR qui la corrige.

## Definition of Done

- [ ] Catalogue : champ `socle` décrit dans `Api/Mail/e2e/README.md` et vérifié par `ScenarioCatalogTests`. La liste du
      socle est arrêtée, couvre connexion, réception, lecture et envoi, et compte 15 tests au plus par client *(règle 1)*
- [ ] Mode lot (`Tools/e2e/lot.py`, section « Mode lot » d'`agents/e2e.md`) : le périmètre est le socle plus l'union
      des scénarios du diff des tasks du run. Tests de `lot.py` mis à jour, le nouveau cas vu rouge *(règle 5)*
- [ ] Tag `@socle` posé dans `client-mobile` et `client-angular` sur les tests des scénarios du socle *(règle 1)*
- [ ] Porte `gate` : un périmètre joué (socle + liste d'identifiants). La parité et le verdict portent sur ce
      périmètre, et un écart entre `socle: true` et le tag `@socle` est une erreur. Tests de l'outil, chaque cas vu
      rouge *(règles 1, 3)*
- [ ] `/e2e` (`agents/e2e.md`, `.claude/commands/e2e.md`, `Tools/e2e/lane_cache.py`) : calcul des scénarios du diff
      depuis le diff du catalogue et des specs de chaque client. Les voies sont jouées avec `--grep`, et le
      `## E2E log` dit le périmètre. Tests de la logique du calcul *(règle 2)*
- [ ] Preuve sur une task réelle, ou sur une branche d'essai qui modifie un scénario hors socle : ce scénario est joué
      et vu rouge puis vert dans la task. L'étape `/e2e` verte dure 8 min au plus (journal cité) *(règles 2, 3)*
- [ ] `CLAUDE.md` réécrit sur trois points : la section « `/e2e` — le filet fonctionnel », la ligne frontend de la
      règle 1b et la ligne `/e2e` du tableau des étapes. Ils disent le socle par task et par lot, les suites
      complètes la nuit seulement, l'option A et le blocage de `/merge` sur une nuit rouge *(règles 3 à 6)*
- [ ] `.claude/commands/review.md` (étape 4b) et `agents/develop.md` : le `## E2E log` attendu porte le périmètre, et
      la clause de DoD « scénario ajouté / versionné » reste vérifiée *(règle 4)*
- [ ] Mesure avant / après (règle d'or 5) : durée de l'étape `/e2e` sur les 5 tasks suivantes, comparée à la médiane
      d'environ 30 min, par `report.sh --last N`

## Manual Test Plan

1. Lancer `/start` sur une petite task qui touche api-mail et un écran mobile, et laisser la chaîne aller jusqu'à
   `/e2e`.
2. Attendu dans le `## E2E log` : « socle + N scénarios du diff », les deux voies vertes, une durée d'étape de 8 min
   au plus.
3. Vérifier dans le rapport Playwright copié par l'étape que seuls les tests `@socle` et ceux du diff ont été joués.
4. Le lendemain matin : le compte rendu de nuit (task-527) montre les suites complètes vertes sur `develop`, après le
   merge éventuel de cette task.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : non applicable — identités de test
- **Habilitations** : non applicable
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : non applicable — aucun comportement du produit ne change
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non applicable
- **AIPD / impact RGPD** : non applicable

## Notes techniques (orientations pour /develop, non contractuelles)

- Playwright accepte `--grep "@socle|@E2E-FOLDER-005|…"`. `run.mjs` accepte déjà des options (`--serve-only`,
  `--with-angular`). Le plus simple est d'y faire passer un filtre jusqu'à `playwright test`.
- Les scénarios du diff peuvent se calculer avec `git diff origin/develop -- Api/Mail/e2e/scenarios.yml` (identifiants
  ajoutés ou de version montée), et avec les tags `@E2E-…` des specs modifiées dans chaque client.
- `lane_cache.py` réutilise une voie verte sur une empreinte inchangée. L'empreinte doit inclure le périmètre, sinon
  une voie verte sur le socle serait réutilisée pour un périmètre plus large.
