# todo-task-490.md — Surlignage : ligatures œ et æ comme la recherche

**Repos**: client-angular, api-mail
**Dependencies**: task-485
**Epic**: E023
**Single frontend**: true

> Suggestion de la revue de task-485 (2026-11-19), retenue par l'humain : un médecin qui tape `oedeme` trouve le
> compte rendu qui contient « œdème », mais le détail ne le surligne pas. L'inverse aussi : `cœur` ne surligne pas
> « coeur ». « œdème », « cœur », « œsophage », « fœtus » sont courants dans un texte médical.

## Objectif

Dans le détail d'un message ouvert depuis une recherche, un mot cherché est surligné qu'il soit écrit avec ou sans
ligature, exactement comme la recherche le trouve : « oedeme » surligne « œdème » et « Œdème », « cœur » surligne
« coeur ».

### Ce qui est établi

- La recherche (api-mail, `SearchTerms.Normalize`, `Api/Mail/src/Application/Helpers/SearchTerms.cs`) écrit les
  ligatures en toutes lettres avant de comparer : table `Ligatures` — `œ Œ` → `oe`, `æ Æ` → `ae`, `ß` → `ss`,
  `ø Ø` → `o`, `ł Ł` → `l`, `đ Đ` → `d`. La SQL `search_normalize` fait de même (`unaccent`).
- Le surlignage du détail (weda2, `libs/mss/src/core/utils/text-highlight.util.ts`, `foldChar`) replie par `NFD` sans
  marques diacritiques : `NFD` ne décompose pas « œ », « æ », qui restent tels quels. D'où l'écart.
- `foldText` tient déjà la table `origin` d'un caractère replié en plusieurs lettres : une ligature qui devient deux
  lettres garde sa position d'origine.
- Les extraits de la liste de résultats (positions rendues par le serveur) ne sont pas concernés.

### Règles

1. Le repliement du surlignage écrit les ligatures **comme `SearchTerms.Normalize`** : même table, **recopiée** avec
   la source citée en commentaire (consigne `code-externe-recopie`).
2. Le surlignage couvre la ligature entière dans le texte d'origine (« œ » est surligné, pas la moitié d'un caractère).
3. Les règles de task-485 (mots vides, 3 caractères, bloc d'une phrase) sont inchangées.

## Definition of Done

- [ ] Build passes (`nx build weda2`, 0 erreur).
- [ ] Tests pass (`nx test mss-lib`, `nx test weda2` : 0 échec).
- [ ] Tests unitaires de `findTermRanges` / `searchTermsOf`, chacun **vu rouge par mutation** : « oedeme » surligne
      « œdème » et « Œdème » ; « cœur » surligne « coeur » ; « oesophage » surligne « œsophage » dans un bloc avec un
      autre mot cherché ; les plages couvrent la ligature entière ; « æ », « ß » suivent la table.
- [ ] Table des ligatures recopiée de `SearchTerms.Ligatures`, source citée en commentaire, identité vérifiée.
- [ ] Scénario **E2E-SEARCH-015 v2** dans `Api/Mail/e2e/scenarios.yml` : attendu complété — la recherche « oedeme »
      surligne « œdème » dans le détail. Clients : `angular: requis`, `mobile: non-applicable` (le détail mobile ne
      surligne pas). Implémenté dans `mss-e2e`, prouvé rouge sur le code d'avant.
- [ ] Aucune donnée de santé dans les journaux (le surlignage reste côté client).

## Manual Test Plan

- Lancer l'AppHost api-mail, puis weda2 : `cd Client/Angular/front && npm run start:weda2`.
- Rechercher `oedeme` dans une boîte qui contient un compte rendu portant « œdème » : ouvrir le message, « œdème » est
  surligné.
- Rechercher `cœur` : un message qui écrit « coeur » le surligne.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — confort de lecture de la messagerie, sans exigence DSR
- **Exigences DSR honorées** : non applicable — affichage côté client seulement
- **INS** : non applicable — aucun patient manipulé ni identifié
- **Authentification PS** : inchangée — PSC / e-CPS de la session messagerie
- **Habilitations** : inchangées — le détail n'affiche que les messages de la boîte ouverte (règle 14)
- **Interop CI-SIS** : non applicable — le document CDA est affiché tel que reçu ; seul le surlignage change
- **Tracé PGSSI-S** : aucun nouvel évènement
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée nouvelle stockée ni transmise
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Branches
- `api-mail` (pushed) : feat/task-490-surlignage-ligatures-oe-et-ae-comme-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-490-surlignage-ligatures-oe-et-ae-comme-la
- `client-angular` (code-only) : la forge écrit le code sur la branche extraite dans `Client/Angular/` (au /start : `feature/nova-mss-weda-integration`, avec les 18 fichiers non commités de task-503) — l'humain gère branche, commit, push et PR TFS

## Timings

*(généré par `tools/timing/report.sh --task task-490 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 21 s | — | — | — | — |
| /develop | ok | 26 min 38 s | 2 (23 s) | 4 (10 min 02 s) | — | client-angular 1B/3T, api-mail 1B/1T |
| /review-code | ok | 7 min 34 s | — | — | — | — |
| /sonar | skipped | 1.0 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | ok | 37 s | — | — | — | lint propre, aucune correction |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | ok | 32 min 23 s | — | — | — | e2e ×3 (31 min 15 s) |
| /review | ok | 40 s | — | — | — | — |
| /tech-writer | ok | 59 s | — | — | — | — |
| /merge | ok | 5 min 29 s | — | — | — | — |
| **Total cycle** | | **1 h 14 min** | **2 (23 s)** | **4 (10 min 02 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×1 (11 s)

## Develop log

- Repos touchés : `client-angular` (code seul, non commité), `api-mail` (catalogue e2e seulement).
- DTOs publiés : aucun changement de DTO. Interop : aucun changement.
- Serena : utilisé (5 recherches de références sur `serena-angular` : `findTermRanges`, `searchTermsOf`,
  `highlightHtml`, `foldChar`, `foldText`). Les appelants du repliement sont le corps du message (texte et HTML) et
  l'objet du détail ; les extraits de la liste lisent les positions du serveur et ne passent pas par lui.
- Consommateurs du contrat (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur à la task)
  - client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur à la task)

### Ce qui change

- `libs/mss/src/core/utils/text-highlight.util.ts` : table `SEARCH_LIGATURES`, recopiée de `SearchTerms.Ligatures`
  (source citée, même découpage de lignes, `// prettier-ignore`). `foldChar` décompose (`NFD`), puis écrit chaque
  lettre de la table en toutes lettres, comme `SearchTerms.Normalize` ; les autres lettres restent repliées comme
  avant. Rien d'autre ne change : `foldText` tenait déjà la position d'origine de chaque lettre repliée, donc une
  ligature se surligne en entier (règle 2). Les règles de task-485 sont intactes (règle 3).
- Identité de la table vérifiée par script (lecture seule des deux fichiers) : 11 paires des deux côtés, mêmes
  lettres, même ordre.
- Règle 1b : sans objet. Aucun endpoint ne change, le surlignage se calcule dans le navigateur. La preuve de bout en
  bout est le scénario E2E-SEARCH-015 v2 (règle 1c).

### Tests unitaires (`text-highlight.util.spec.ts`, 19 tests ajoutés)

Vus rouges sur le code d'avant : 19 échecs, les 24 tests existants verts. Puis une mutation par comportement, chacune
rouge sur les tests visés, code restauré entre chaque (43/43 verts, aucun marqueur restant) :

| Mutation | Tests rouges |
|---|---|
| M1 — « Œ » retirée de la table | « oedeme » surligne « œdème » et « Œdème » ; entrée « Œ » ; mots de la recherche ; corps HTML (4) |
| M2 — « œ » retirée de la table | « oedeme » ; « cœur » surligne « coeur » ; « oesophage » d'un bloc ; plage entière ; entrée « œ » ; mots de la recherche (6) |
| M3 — « æ » → « a », « ß » → « s » | entrées « æ » et « ß » ; « caecum » et « hauptstrasse » (3) |
| M4 — table lue avant la décomposition | une lettre de la table qui porte un accent (« ǿ ») (1) |
| M5 — fin de plage = début + longueur du mot replié | plage entière ; « oedeme » ; « oesophage » ; 4 entrées à deux lettres ; « caecum » ; corps HTML (10) |

### Parcours e2e — E2E-SEARCH-015 v2

- Catalogue (`Api/Mail/e2e/scenarios.yml`, branche api-mail) : version 2, attendu complété (« oedeme » surligne
  « œdème » dans le détail du même message). Clients inchangés : `angular: requis`, `mobile: non-applicable`.
  `yaml.safe_load` relit le fichier ; `ScenarioCatalogTests` verts dans la suite api.
- Test (`e2e/mss-e2e/specs/functional.e2e.ts`) : `scenario('E2E-SEARCH-015', 2)`. Le message déposé porte une ligne
  « Membres inférieurs : œdème modéré. ». Après la première recherche, le test rouvre la boîte, cherche « oedeme »,
  ouvre le message et exige un seul surlignage : « œdème ». La boucle « relancer la recherche jusqu'au résultat, puis
  ouvrir » est sortie en `openFromSearch`, appelée deux fois.
- Preuve par mutation, banc `--serve-only` monté avec la mutation en place (consigne task-493) :
  - E1 — la table n'est plus lue (`String('mutation-t490-e1').length < 0 ? … : undefined`). Marqueur servi : 1 script
    sur 86. Rouge sur l'assertion visée, « seul « œdème » est surligné, ligature comprise » ; la première moitié du
    parcours et la recherche « oedeme » passent.
  - Code restauré : marqueur servi dans 0 script, 15 s d'attente, parcours vert (4,9 s).
  - Banc démonté, ports libres, aucune mutation laissée dans l'arbre.
- `npx tsc --noEmit -p e2e/mss-e2e/tsconfig.json` : 0 erreur.

### Validation

- client-angular (arbre final) : `mss-lib` 203 fichiers, 2 434 tests verts (2 415 + 19) ; `nx test weda2` 107
  fichiers, 2 684 tests verts ; `nx build weda2` vert (2 avertissements de budget, antérieurs).
- ESLint sur les fichiers touchés : 0 erreur (5 avertissements antérieurs dans `functional.e2e.ts`, hors des lignes
  de la task). Prettier : les trois fichiers sont propres ; fins de ligne CRLF conservées.
- api-mail : build 0 erreur, 0 avertissement ; suite complète verte — domain 388, infrastructure 749, application 4 449, api 1 431, intégration 1 415 (+17 ignorés), totaux inchangés.

### client-angular — fichiers à commiter sur TFS

Branche extraite : `feature/nova-mss-weda-integration`. Ces trois fichiers s'ajoutent aux 18 fichiers de task-503,
toujours non commités ; `functional.e2e.ts` porte les deux tasks.

- `front/libs/mss/src/core/utils/text-highlight.util.ts` — table des ligatures et repliement.
- `front/libs/mss/src/core/utils/text-highlight.util.spec.ts` — 19 tests.
- `front/e2e/mss-e2e/specs/functional.e2e.ts` — E2E-SEARCH-015 en version 2. **À commiter avant le merge de la PR
  api-mail** : le catalogue en version 2 part avec elle, et un test resté en version 1 bloquerait la parité des
  tasks suivantes (conventions/e2e.md, test-angular-non-commite).

### Passe qualité (/simplify)

- Aucun changement : `client-angular` (trois fichiers relus : la boucle de recherche du test e2e était déjà
  factorisée à l'écriture), `api-mail` (catalogue seul).
- Contrôles mécaniques §Q 2b sur le diff TypeScript : aucune minuterie, aucune clé sur l'UID seul, aucun dossier
  cherché au premier niveau, aucune fin de ligne mêlée.

### Commits

- api-mail : `4700eb2c` test(e2e): E2E-SEARCH-015 v2 — « oedeme » surligne « œdème » dans le détail (task-490), poussé.
- client-angular : aucun commit (code seul).

### DOD

- Build et tests : vérifiés ci-dessus.
- Tests unitaires vus rouges par mutation : oui (M1 à M5).
- Table recopiée, source citée, identité vérifiée : oui.
- E2E-SEARCH-015 v2 au catalogue, implémenté dans `mss-e2e`, prouvé rouge : oui (E1).
- Aucune donnée de santé dans les journaux : le surlignage reste dans le navigateur, aucun journal ajouté.
- Vert marqué : client-angular (`cff2d4a2` + arbre modifié), api-mail (`4700eb2c`) (`Tools/green/green.py`).
- Étape suivante : `/review task-490 --code`.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- **approved at** : api-mail `4700eb2c` ; client-angular `cff2d4a2` + arbre de travail non commité (les trois fichiers
  de la task).
- Relecteur indépendant (sous-agent, code et US seuls, sans le `## Develop log`) : 4 fichiers relus, 0 bloquant,
  3 suggestions.
- Serena : utilisé (9 recherches de références sur `serena-angular` ; `serena-apimail` non sollicité, le diff
  api-mail ne touche que le catalogue). Appelants hors diff, aucun cassé : `MailBodyComponent.plainSegments`,
  `mailBodyHtml`, `documentBodyHtml` ; `MailDetailComponent.subjectSegments` et `highlightTerms`.

#### Règle 1b — non applicable, confirmé sur le diff

Le diff d'api-mail ne porte que `e2e/scenarios.yml`. Aucun contrôleur, service, repository, SQL ni contrat ne change.
Le surlignage se calcule dans le navigateur. La preuve de bout en bout est le scénario E2E-SEARCH-015 v2 (règle 1c).

| Comportement | Test | Preuve rouge (`## Develop log`) |
|---|---|---|
| « oedeme » surligne « œdème » et « Œdème » | `« oedeme » surligne « œdème » et « Œdème »` | code d'avant, M1, M2 |
| « cœur » surligne « coeur » | `« cœur » surligne « coeur », quelle que soit la casse` | code d'avant, M2 |
| « oesophage » d'un bloc avec un autre mot | `« oesophage » surligne « œsophage », d’un bloc…` | code d'avant, M2, M5 |
| La plage couvre la ligature entière | `la plage couvre la ligature entière…` | code d'avant, M2, M5 |
| Les 11 lettres de la table | `« %s » se replie en « %s »…` (11 cas) | code d'avant, M1, M2, M3 |
| Décomposer, puis lire la table | `une lettre de la table qui porte un accent…` | code d'avant, M4 |
| Mots de la recherche : ligature comptée pour ses lettres | `les mots de la recherche : une ligature compte…` | code d'avant, M1, M2 |
| Détail d'un message ouvert depuis la recherche | E2E-SEARCH-015 v2 (weda2) | E1, sur l'assertion visée |

#### Consommateurs du contrat (`contract_impact.py check`, sortie 0)

- api-mcp : aucun impact
- client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur à la task)
- client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur à la task)

#### Clause DoD e2e

E2E-SEARCH-015 est en version 2 dans le diff du catalogue, et le test weda2 déclare `scenario('E2E-SEARCH-015', 2)`.
Aucun test mobile ne porte ce scénario (`mobile: non-applicable`).

#### Vérifié sans défaut par le relecteur

- Table identique, octet par octet, à `SearchTerms.Ligatures` ; `Đ` est bien U+0110.
- Ordre « décomposer, puis lire la table » identique à `Normalize`. Sur tout le plan de base, le repliement ne change
  que pour 17 caractères : les 11 lettres de la table et leurs 6 formes accentuées.
- Plages : les deux lettres d'une ligature renvoient au même caractère d'origine ; aucun décalage d'indice.
- Règles de task-485 intactes : aucun mot vide ne contient une lettre de la table ; `IGNORED_STOP_WORDS` est
  initialisé après la table.
- Sécurité : mécanisme inchangé (positions, texte échappé, aucun HTML reçu injecté).
- Test e2e : `openInbox` recharge la page, donc rien ne reste de la première recherche ; la ligne cliquée est celle
  des résultats ; l'attente lit le rendu, pas `isVisible()`.
- Catalogue : YAML bien formé, `mode` et `origine` à leur place, attendu cohérent avec le test.
- Aucune donnée de santé réelle, aucun secret.

#### Suggestions (non bloquantes, laissées au merge)

1. **Coût du repliement par caractère** (`text-highlight.util.ts`, `foldChar`) : le nouveau code crée un tableau et
   une chaîne par caractère. Mesure du relecteur sous Node : 88 ms pour 200 000 caractères, contre 11,6 ms avant.
   Un message ordinaire (2 à 20 Ko) reste sous 10 ms, et le calcul est gardé en mémoire par message. Le coût ne se
   voit que sur un très gros corps. Un raccourci pour les caractères ASCII en tête de `foldChar` le ramènerait au
   niveau d'avant. Recommandation de la forge : le prendre, c'est une ligne.
2. **JSDoc resté à l'ancien comportement** (même fichier) : `searchTermsOf` dit « 3 caractères au moins, sans doublon
   d'accent ni de casse », et `isIgnoredWord` décrit un mot « sans accent ». Ni l'un ni l'autre ne cite les
   ligatures : « bœ » est gardé (il vaut « boe ») et « œdème » / « oedeme » sont dédoublonnés. Recommandation : le
   corriger avec le point 1.
3. **Aucune garde contre la dérive de la table** : elle existe en trois copies (C#, TypeScript, `it.each` du spec).
   Une lettre ajoutée côté serveur ne rougirait rien. Même état que la liste des mots vides de task-485. Une
   prévention commune aux deux listes (un contrôle du plan de contrôle qui compare les copies) est à décider par
   l'humain.

#### Non vérifié par le relecteur

- Build, suites, lint et preuves par mutation non rejoués (mode `--code`).
- Les règles `unaccent` de la SQL `search_normalize` ne sont pas lues : si elles épellent plus de lettres que la
  table C# (« ĳ », « ﬁ »), recherche et surlignage divergeraient sur ces lettres. Hors de la règle 1 de l'US, qui
  fixe la parité sur `SearchTerms.Ligatures`.
- « ẞ » (majuscule, U+1E9E) se replie en « ß » et non en « ss » côté TypeScript ; antérieur au diff, et le
  comportement C# sur cette lettre n'a pas été exécuté.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /develop réutilisé pour api-mail (`4700eb2c`) et pour client-angular (`cff2d4a2` + arbre
  non commité). `green.py check` : sortie 0 pour les deux, rien n'a changé depuis.
- Diff depuis l'approbation : aucun. `/sonar` et `/lint-mobile` ont sauté, `/lint-angular` n'a rien corrigé.
- DOD : build et tests verts ; tests unitaires vus rouges (code d'avant, puis M1 à M5) ; table recopiée, source
  citée, identité vérifiée ; E2E-SEARCH-015 v2 au catalogue, implémenté dans `mss-e2e`, prouvé rouge (E1) et joué
  vert par `/e2e` ; aucun journal ajouté. Le Manual Test Plan reste à jouer par l'humain (HAG).
- Verrou e2e : `## E2E log` vert (mobile 89, angular 112, parité verte).
- Consommateurs du contrat : api-mcp, client-mobile, client-angular — aucun impact (sortie 0).
- Branche api-mail à jour avec `origin/develop`, sans conflit.

## Sonar log

- **Sonar : sauté — aucun fichier analysé par Sonar.** Le seul fichier d'api-mail changé par la task est
  `e2e/scenarios.yml` (catalogue des scénarios e2e) : aucun fichier C# (`git diff --name-only origin/develop...HEAD
  -- '*.cs'` ne rend rien). Une analyse complète n'aurait rien mesuré (décision humaine du 2026-11-19, task-485).
- Pas de table de KPIs : aucune analyse jouée. Le vert d'api-mail marqué par `/develop` (`4700eb2c`) reste valable.

## Lint log

- Branche extraite : `feature/nova-mss-weda-integration` ; arbre non commité (les trois fichiers de la task, plus
  les 18 fichiers de task-503).
- Lint du projet touché (`nx run-many -t lint --projects=mss-lib`) : 0 erreur, 49 avertissements, aucun dans
  `text-highlight.util.ts`.
- ESLint sur les fichiers de la task : `text-highlight.util.ts` 0 erreur, 0 avertissement ; `functional.e2e.ts`
  0 erreur, 5 avertissements (lignes 501, 814, 842, 4737, 4748), tous hors des lignes de la task (1367 à 1453) ;
  `text-highlight.util.spec.ts` ignoré par ESLint (les specs le sont), contrôlé par Prettier à `/develop`.
- **Lint propre sur le code de la task : aucune correction, aucune itération.** L'arbre n'a pas changé : le vert
  marqué par `/develop` reste valable. `conventions/angular.md` inchangé (aucune règle corrigée à la main).

## Lint mobile log

- Sauté : `client-mobile` n'est ni listé dans les `**Repos**` ni modifié (clone sur `develop`, arbre propre).

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 (angular), posée le 2026-10-09, cite task-350, qui est
> archivée. Le test passe à ce run : la quarantaine est à lever par l'humain, ou sa correction à replanifier.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché (catalogue) | ✅ verte (jouée) | 89 verts, 0 flaky, 0 rouge, 0 sauté | 14 min 59 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée) | 112 verts, 0 flaky, 0 rouge, 0 sauté | 16 min 16 s |

- Code testé : api-mail `4700eb2c` (branche de la task), client-mobile `5ec5247f` (`develop`, à jour),
  client-angular `cff2d4a2` + arbre de travail non commité (les trois fichiers de la task et les 18 de task-503).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task. **E2E-SEARCH-015 en version 2 : joué, vert**
  (weda2, 15,1 s), parité verte sur la colonne angular.
- Quarantaines : 1 — E2E-COMPOSE-002 (angular), correction citée : task-350. Antérieure à la task.
- Divergences ouvertes : 9 (mobile), toutes antérieures à la task. Elles citent task-450 et task-451, qui n'ont
  aucun task file (ni actif ni archivé) : à créer ou à renuméroter par l'humain.
- Flaky : aucun à ce run. `conventions/e2e.md` inchangé.
- Parcours touchés sans spec e2e modifié : aucun (la task ne modifie aucun gabarit d'écran, et son spec e2e change).
- Démontage : complet, ports libres. Deux conteneurs `e2e-greenmail-gcgjbrzp` et `e2e-dovecot-kgrndjwd`, arrêtés
  depuis six semaines, sont antérieurs à ce run et laissés en place.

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
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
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
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |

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

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/390 — label `awaiting-human-merge`
- `client-angular` : code seul — l'humain gère commit, push TFS et ouverture de la PR. Fichiers de la task, non
  commités sur `feature/nova-mss-weda-integration` (à commiter **avant** le merge de la PR api-mail) :
  - `front/e2e/mss-e2e/specs/functional.e2e.ts`
  - `front/libs/mss/src/core/utils/text-highlight.util.spec.ts`
  - `front/libs/mss/src/core/utils/text-highlight.util.ts`

## Merged

- Mergé le 2026-12-02 par `/merge task-490 --i-tested` (test humain attesté, HAG).
- `api-mail` : squash `fbbf9a47` — PR #390 mergée, label `awaiting-human-merge` retiré, branche
  `feat/task-490-surlignage-ligatures-oe-et-ae-comme-la` supprimée (distante et locale).
- CI `develop` api-mail : verte (build et publish) —
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46832523038
- `client-angular` : géré à la main par l'humain.
- Staging : aucune branche staging (task lancée par `/start`, hors run `/forge`).
