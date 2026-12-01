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
| **Total cycle** | | **35 min 14 s** | **2 (23 s)** | **4 (10 min 02 s)** | **0 (0.0 s)** | |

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
