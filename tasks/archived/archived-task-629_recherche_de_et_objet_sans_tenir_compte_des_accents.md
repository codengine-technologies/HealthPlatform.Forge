# task-629 — [BUG] « resultat » dans Objet ne trouve pas « Résultat »

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-2
**Synchronisations**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, courant)
**Epic**: E022
**Origine**: épreuve du 2026-12-27, constat E2 (`Docs/audits/epreuves/2026-12-27-recherche-filtres/rapport.md`)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous cherchez un courrier par son objet. Vous tapez « resultat », sans accent, comme vous le faites dans la recherche
principale.

### Le problème

L'application répond « Aucun résultat », alors que des messages s'intitulent « Résultat de biologie ». La recherche
principale ignore les accents, les champs du formulaire non. Sur mobile, le champ « De » a le même défaut : « Lefevre » ne
trouve pas « Lefèvre ».

Un espace tapé en trop dans weda2 suffit aussi à ne rien trouver.

### Le risque pour vous

Vous concluez qu'un courrier n'est pas arrivé, alors qu'il est dans votre boîte.

### Le comportement attendu

Les champs du formulaire se lisent comme la recherche principale : accents, majuscules et espaces en trop sans effet.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Un critère tapé trouve le même message, qu'il soit écrit avec ou sans accents, en majuscules ou en minuscules, avec ou sans
espaces en trop.

## Règles métier

- **R1** — Dans De, À ou Cc et Objet, les accents, la casse et les espaces en trop sont sans effet, dans le texte tapé comme
  dans le message (décision humaine du 2026-12-27 ; étend RG-E022-01 aux critères).
- **R2** — Un même accent peut être écrit de deux façons selon l'appareil (Mac, iPhone). Les deux se valent, des deux côtés.
- **R3** — « œ » et « oe », « æ » et « ae » se valent, comme dans la recherche principale.
- **R4** — Le texte tapé reste cherché **d'un seul tenant**, au milieu d'un mot compris. « % » et « _ » restent des
  caractères ordinaires.
- **R5** — Un champ rempli d'espaces seulement équivaut à un champ vide.
- **R6** — La même règle vaut pour le nom et le prénom du patient, qui ont le même défaut (voir « Ce qui est établi »).

## Ce qui est établi

Révision `1caffbf1` d'api-mail.

**Exécuté par l'épreuve**, sur la vraie route et une vraie base PostgreSQL :

| Cas | Graine |
|---|---|
| Objet sans accent | 20000219 |
| De sans accent | 30000042 |
| Accents écrits autrement dans le texte tapé | 20000287, 10000251 |
| Accents écrits autrement dans le message | 30000189 |
| Espaces en trop | 10000273, 10000219, 20000312 |

**Lu dans le code** :
- `SemanticSearchRepository.cs`, `ApplyFieldFilters` (l. 829-879) : De (l. 840), Objet (l. 853) et l'adresse d'À ou Cc
  (l. 859) sont comparés au texte brut par `ILike`, qui n'ignore que la casse.
- **Même cause, non éprouvé** : le nom et le prénom du patient, dans la même méthode et dans `ApplyPatientFilters`. weda2 et
  mobile ne les envoient pas ; Blazor et l'assistant IA (`api-mcp`) les envoient.
- La bonne normalisation existe : `search_normalize` en base et `SearchTerms.Normalize` en C#. Le nom de pièce jointe
  l'emploie déjà (`ApplyAttachmentNameFilter`).
- Portée par écran : dans weda2, « De » se choisit parmi les contacts, donc les accents ne touchent qu'Objet. Sur mobile, De
  et Objet sont touchés. Mobile enlève les espaces au début et à la fin.

## Périmètre

La route `POST /api/v1/search/semantic`, critères tapés. Aucun changement de contrat ; les clients ne changent que par leurs
tests e2e.

**Hors de la task** :
- chercher le **nom** du destinataire dans « À ou Cc » (E3) : question ouverte pour l'humain, l'adresse seule reste lue ;
- chercher les mots d'un critère dans le désordre (« Martin Paul » pour « Paul Martin ») ;
- E1 et E7 : task-628. Les deux tasks touchent le même fichier ; celle qui merge en second rattrape `develop`.

## Pistes de correction

- Une seule façon de comparer un critère tapé, partagée par tous les champs. Pas de seconde normalisation.
- `search_normalize` ne réduit pas les espaces : les réduire des deux côtés.
- **Vitesse** : normaliser à la volée coûte plus que comparer le texte brut. La colonne `SearchText` de `Mails`, déjà
  normalisée et indexée, contient l'objet, le nom et l'adresse de l'expéditeur : elle peut présélectionner les messages, le
  champ demandé étant vérifié ensuite. Attention aux espaces, qu'elle garde tels quels, et aux boîtes où elle n'est pas
  encore construite.

## Definition of Done

- [x] Build et suite complète d'api-mail verts.
- [x] Test d'intégration de bout en bout pour `POST /api/v1/search/semantic` : « resultat » dans Objet rend le message
      « Résultat … » dans `Hits`, et l'inverse ; un message d'un autre objet n'y est pas. Vu rouge (règle 1b).
- [x] Même test pour De, par le nom et par l'adresse, et pour l'adresse d'À ou Cc avec des espaces en trop. Vu rouge (règle 1b).
- [x] Même test pour les accents écrits autrement (R2), dans le texte tapé puis dans le message, pour les espaces en trop au
      début, au milieu et à la fin, et pour « œ » (R3). Vu rouge, ou prouvé par mutation si le cas passait déjà.
- [x] Même test pour le nom et le prénom du patient (R6). Vu rouge (règle 1b).
- [x] Tests de R4 et R5 : « % » et « _ » cherchés tels quels ; un champ d'espaces ne filtre rien. Preuve par mutation si déjà verts.
- [x] La règle devient un test permanent : cas générés, réduits, graine fixe. L'épreuve rejouée sur les huit graines du
      tableau ne montre plus d'écart d'E2.
- [x] **Vitesse** : temps d'une recherche par Objet et par De mesuré avant et après, sur une boîte d'au moins 10 000 messages,
      colonne `SearchText` construite puis absente. Mesures et plans SQL au `## Develop log`. Un temps après correctif supérieur
      au double d'avant est signalé en tête de la PR.
- [x] Scénario E2E-SEARCH-019 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis` : le critère Objet,
      tapé sans accent, trouve un message dont l'objet est accentué.
- [x] Trou du filet : scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Prévention consignée dans `conventions/csharp.md` : un texte tapé par le médecin se compare par `search_normalize`, jamais
      par `ILike` sur le texte brut.
- [x] Aucun critère tapé ni donnée de santé dans les logs. Trace de recherche inchangée, au nom de la personne réelle.

## Manual Test Plan

Monter la task sur le poste : `/recette task-629`. Envoyer à la boîte de test un message fictif dont l'objet est « Résultat
d'échographie », depuis un compte dont le nom porte un accent.

1. Dans weda2, ouvrir la recherche, taper « resultat » dans **Objet** et lancer. **Attendu** : le message apparaît.
2. Recommencer avec « RÉSULTAT », puis avec deux espaces entre « Résultat » et « d'échographie ».
3. Sur mobile, ouvrir la recherche avancée et refaire l'étape 1.
4. Sur mobile, taper dans **De** le nom de l'expéditeur sans son accent. **Attendu** : le message apparaît.
5. Taper un objet qui n'existe pas. **Attendu** : « Aucun résultat ».
6. Dans weda2 et sur mobile, taper un mot du message dans la recherche **et** « resultat » dans **Objet** (croisement avec
   task-628). **Attendu** : seuls des messages de cet objet apparaissent.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'une recherche existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — l'INS reste comparée exactement et n'est ni affichée ni journalisée. Le nom du patient sert à
  trouver un message, jamais à identifier ou à rattacher un patient
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; la donnée lue appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — chaque recherche tracée au nom de la personne réelle, avec son rôle, 3 653 jours ; ni critère
  tapé ni identité de patient dans la trace
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-626-… (task-626 en done-) → develop @1caffbf1 ;
> `client-mobile` fix/hpf-task-626-… (task-626 en done-) → develop @25fc8c7b ;
> `dtos-mss` fix/hpf-task-626-… (task-626 en done-) → develop @5d39b2ab ;
> `client-angular` fix/hpf-task-626-… (task-626 en done-) → feature/nova-mss-weda-integration @72f48c74.

- `api-mail` (pushed) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte
- `client-mobile` (pushed) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte
- `client-angular` (pushed, TFS) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — depuis feature/nova-mss-weda-integration

> **Recalage du 2026-12-28** : l'humain a rebasé `feature/nova-mss-weda-integration` (nouvelle tête `d956e386`). La branche
> `client-angular` y est recalée par un commit de fusion : `03ab9e76` → `14aed19b`, sans push forcé. Le changement de la task est
> identique. Rejoués sur la nouvelle base : build weda2, 2 686 tests weda2, 3 028 tests mss-lib, types du scénario e2e, verts.
> `/e2e` non rejoué.

## Develop log

**Couloir** : forge-2. **Reprises** : 0.

**Ce qui change** : De, À / Cc, Objet et le nom ou prénom du patient passent par une seule comparaison (`Holds`,
`SemanticSearchRepository.TypedCriteria.cs`). Les deux côtés sont normalisés par la fonction SQL `search_normalize`, leurs
espaces réduits, et le texte tapé est cherché d'un seul tenant. Ni contrat, ni migration, ni écran modifiés.

| Dépôt | Commits |
|---|---|
| `api-mail` | `de066e7e` correctif et tests ; `68f7e2cf` passe qualité ; `a75e0e1c` test du lancement de la construction |
| `client-mobile` | `73033aa2` scénario E2E-SEARCH-019 |
| `client-angular` | `03ab9e76` scénario E2E-SEARCH-019 |

- **Suites** : api-mail build 0 erreur, 9 787 tests verts sur `a75e0e1c` (9 786 sur `68f7e2cf`, avant le dernier test), 20 sautés (mesures à la demande et tests sous condition, dont la mesure de cette task) ; client-mobile build et 2 612 tests verts ; client-angular build et tests verts.
- **Contrat** (`contract_impact.py check`) : `api-mcp` aucun impact ; `client-mobile` aucun impact (avertissement : 14 champs
  lus absents d'origin/develop, lecture tolérante) ; `client-angular` aucun impact (même avertissement, 13 champs).
- Serena : non utilisé, repli git grep.
- frontend-design : sans objet (aucun gabarit, style ni libellé modifié).

### Preuves rouges (règle 1b)

- **Intégration, de bout en bout** (`SearchTypedCriteriaIntegrationTests`, vraie route `POST /api/v1/search/semantic`,
  PostgreSQL réel, lecture des `hits`) : 11 tests joués deux fois, texte cherchable construit puis absent. Sur le code
  d'avant : **22 rouges sur 22**. Après : 22 verts.
- **Construction du texte cherchable** lancée par la première recherche par Objet ou par De : test ajouté après `/mutation`, vu rouge
  sans le lancement.
- **Test permanent** : 250 critères générés, graine fixe 629, attendu calculé par le test. Garde : plus de 80 critères
  doivent échapper au texte brut, sinon le test échoue.
- **E2E-SEARCH-019**, backend non corrigé : rouge sur les deux clients (0 message au lieu de 1). Backend corrigé : vert sur les deux.
- **Épreuve du 2026-12-27 rejouée sur ses huit graines**, dans une copie jetable : les huit montrent l'écart R4 sans le
  correctif, aucune avec. En plus, trois tirages libres de 60 s (151 cas, 42 vérifications de R4) : aucun écart R4. Les écarts
  R3 et R5 de ces tirages sont les constats E5 et E4 de la campagne, hors de cette task. Les huit graines ont été rejouées sur
  la forme finale du correctif, après la passe qualité : aucun écart.

### Mutations (9 sur 9 vues rouges)

| Mutation | Rouges |
|---|---|
| Jokers `%` `_` `\` non échappés (R4) | 4 |
| Mots dans l'ordre, plus d'un seul tenant (R4) | 6 |
| Espaces insécables oubliés (R1) | 4 |
| Présélection prise pour réponse, champ non vérifié | 10 |
| Texte tapé non normalisé (R1 à R3) | 16 |
| Champ non normalisé (R1 à R3) | 10 |
| Présélection par le motif brut d'espaces | 2 |
| Nom de l'expéditeur oublié dans De | 4 |
| Champ d'espaces pris pour un critère (R5) | 18 |

### Vitesse, 12 000 messages (vraie route, médiane / p95 en ms, 25 appels)

Mesure rejouable : `SearchTypedCriteriaCostTests`, `MSS_MEASURE_TYPED_CRITERIA=1`.

| Critère | Avant, colonne absente | Après, colonne absente | Avant, colonne construite | Après, colonne construite |
|---|---|---|---|---|
| Objet, un mot rare | 45,2 / 58,6 | **104,5** / 113,3 (×2,3) | 43,9 | 5,2 / 5,8 |
| Objet, deux mots rares | 50,2 / 54,4 | **103,9** / 117,8 (×2,1) | 46,9 | 5,7 / 6,3 |
| Objet, trois mots courants | 53,7 / 60,3 | **123,3** / 131,4 (×2,3) | 52,2 | 77,4 / 79,2 (×1,5) |
| De, un nom | 48,7 / 77,5 | **160,0** / 173,1 (×3,3) | 65,9 | 9,2 / 10,1 |
| De, une adresse | 81,5 / 100,1 | 161,2 / 172,6 (×2,0) | 80,1 | 9,1 / 10,1 |
| À ou Cc, une adresse | 86,6 / 99,4 | 97,6 / 143,5 | 84,6 | 93,9 / 157,2 |

> ⚠️ **À signaler en tête de la PR** : tant que la colonne `SearchText` n'est pas construite, une recherche par Objet ou par De
> prend de 2 à 3,3 fois le temps d'avant (au plus 161 ms de médiane). C'est passager : la première recherche par Objet ou par
> De lance désormais la construction, comme le fait déjà la recherche par mots. Ensuite, elle est 7 à 9 fois plus rapide
> qu'avant, sauf pour des mots portés par un message sur quatre (×1,5 plus lent).

Plans SQL (`auto_explain`), Objet, un mot rare :

```
AVANT — duration: 40.403 ms
WHERE m."FolderPath" = $1 AND m."Subject" IS NOT NULL AND m."Subject" ILIKE $2 ESCAPE '\'
  ->  Seq Scan on "Mails" m (actual time=3.632..40.321 rows=12)   Rows Removed by Filter: 11988

APRÈS, colonne absente — duration: 99.436 ms
WHERE m."FolderPath" = $1 AND public.search_normalize(m."Subject") LIKE $2 ESCAPE '\'
  ->  Seq Scan on "Mails" m (actual time=11.332..99.375 rows=12)   Rows Removed by Filter: 11988

APRÈS, colonne construite — duration: 0.290 ms
WHERE m."FolderPath" = $1 AND m."Id" IN (SELECT x."Id" FROM "Mails" AS x WHERE x."SearchText" LIKE $2)
  AND public.search_normalize(m."Subject") LIKE $3 ESCAPE '\'
  ->  Bitmap Index Scan on "IX_Mails_SearchText" (actual time=0.111..0.112 rows=12)
  ->  Index Scan using "PK_Mails" on "Mails" m (rows=1 loops=12)   Filter: search_normalize("Subject") ~~ '%resultat%'
```

Autres plans, colonne construite :

```
Objet, trois mots courants — duration: 75.862 ms : Seq Scan on "Mails" x (15.6 ms, 2 988 lignes gardées), puis "PK_Mails" ×2988
À ou Cc, une adresse — duration: 66.152 ms : Seq Scan on "MailRecipients" (65.8 ms, 23 940 lignes écartées), aucun index sur l'adresse
```

### Passe qualité (`/simplify`)

Appliqué : critères lus par leur texte et non par leur position, `MailPredicates.Or` réutilisé, bloc patient écrit une fois,
SQL de présélection rangé dans `SearchTextSchema`, à côté de la colonne dont il dépend. Écarté : index sur l'adresse des
destinataires (changement de schéma), chronométrage commun aux tests de mesure (hors du diff).

### Constats voisins, hors périmètre

- La **recherche de patients** (`PatientRepository`, `:189`, `:216`) et celle des **contacts** (`ContactRepository:319`)
  comparent encore au texte brut par `ILike` : même défaut que celui-ci, sur d'autres écrans.
- Les deux recherches vectorielles gardent un critère de nom de patient par `ILike`, que l'application ne passe jamais.

### Préventions

`conventions/csharp.md` (`texte-tape-compare-normalise`) et `conventions/e2e.md` (« Trous du filet », E2E-SEARCH-019).

### Synchronisation 1

Jouée sur le poste le 2026-12-28. Serena : non utilisé, repli git grep.

**`api-mail`**
- tête avant fusion : a75e0e1c
- base avant fusion : 1caffbf1
- fusion : 66797308
- `SemanticSearchRepository.cs` et `SemanticSearchRepository.Criteria.cs` : task-628 avait rassemblé les critères dans `InScope`, lu par
  toutes les recherches ; task-629 y ajoute la comparaison normalisée, qui interroge la base. `InScope` devient donc `InScopeAsync` et
  applique `ApplyTypedCriteriaAsync` avant les autres critères. La règle de task-629 vaut désormais aussi pour les recherches par mots et par sens.
  `VectorQuery` porte les messages déjà filtrés (`Mails`, `HasCriteria`) au lieu du dossier et des critères : ils sont préparés une
  seule fois, avant la transaction du parcours de l'index. L'ancien `ILike` du nom de patient n'est pas repris.
- `e2e/scenarios.yml` : E2E-SEARCH-017, 018 et 019 gardés, chacun entier.
- Tests ajoutés, car aucune des deux tasks ne couvrait la combinaison : `WordsAndATypedCriterion_AccentsAndSpacesHaveNoEffect_OnTheExactAndTheSimilarResults`
  (4 cas, texte cherchable construit puis absent) et `SemanticSearch_WithATypedCriterion_ThroughTheIndex_IgnoresAccentsAndExtraSpaces`
  (index vectoriel). Vus rouges par mutation : critère Objet remis en `ILike` sur le texte brut, 5 cas rouges sur 5, aucun résultat rendu.
- Build 0 erreur ; suite complète : 9 855 verts, 18 sautés, 0 rouge (14 min 8 s).

**`client-mobile`**
- tête avant fusion : 73033aa2
- base avant fusion : 25fc8c7b
- fusion : 7d1e97a9
- `e2e/specs/functional.spec.ts` : les tests E2E-SEARCH-017 et 019 gardés, l'un après l'autre.
- Build, types e2e et 2 612 tests verts.

**`client-angular`**
- tête avant fusion : 14aed19b
- base avant fusion : d956e386
- fusion : efe2dcf5
- Aucun conflit. Build weda2, types e2e, 2 686 tests weda2 et 3 028 tests mss-lib verts.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

`approved at` : api-mail `68f7e2cf`, client-mobile `73033aa2`, client-angular `03ab9e76`.
Relecteur : agent `reviewer`. Serena : utilisé (3 recherches sur api-mail), complété par git grep.
Contrat : `api-mcp` aucun impact ; `client-mobile` aucun impact ; `client-angular` aucun impact.

**Règle 1b** : tous les tests sont dans `SearchTypedCriteriaIntegrationTests` (vraie route, PostgreSQL réel, lecture des `hits`,
colonne construite puis absente). 22 cas rouges sur 22 sur l'ancien code.

| Comportement | Test | Preuve rouge |
|---|---|---|
| Objet : accents et casse | `Subject_AccentsAndCase_HaveNoEffect_EitherWay` | ancien code |
| De : nom et adresse | `From_AccentsAndCase_HaveNoEffect_InTheNameAndInTheAddress` | ancien code, mutation |
| À et Cc | `Recipient_CaseAccentsAndExtraSpaces_HaveNoEffect_InToAndInCc` | ancien code |
| Espaces en trop, insécables compris | `ExtraSpaces_HaveNoEffect_WhereverTheyStand_InWhatIsTypedOrInTheMail` | ancien code, mutation |
| Accents écrits autrement | `AccentsWrittenTheOtherWay_AreTheSame_InWhatIsTypedAndInTheMail` | ancien code, mutations |
| « œ », « æ » | `LigaturesAndTypographicSigns_AreTheirPlainForm_EitherWay` | ancien code |
| D'un seul tenant | `TypedText_IsLookedForInOnePiece_InsideAWordIncluded` | ancien code, mutations |
| `%`, `_`, `\` ordinaires | `PercentUnderscoreAndBackslash_AreOrdinaryCharacters` | ancien code, mutation |
| Champ d'espaces | `FieldOfSpaces_IsAnEmptyField` | ancien code, mutation |
| Nom et prénom du patient | `PatientNames_AreReadTheSameWay_InBothCriteria` | ancien code |
| 250 cas générés | `GeneratedCriteria_FindExactlyTheMailsThatHoldThem` | ancien code |

Suggestions, aucune bloquante :
- **S1, non corrigée** : un champ qui ne contient qu'un accent combinant isolé (U+0301, sans lettre) devient vide une fois
  normalisé, donc ne filtre rien alors que l'écran affiche un critère. Saisie presque impossible au clavier.
- **S2, corrigée** : la ligne de `conventions/e2e.md` décrivait mal la cause du trou.
- **S3, corrigée** : 161 ms de médiane au plus, et non 160.
- **S4** : signalement de vitesse à recopier en tête de la PR api-mail.

### Passage 2 (validation finale) — APPROVED

`approved at` : api-mail `a75e0e1c`, client-mobile `73033aa2`, client-angular `03ab9e76`.
Relecteur : agent `reviewer`. Serena : utilisé (2 recherches), complété par git grep.
Build et tests : vert réutilisé sur les trois dépôts, même code exact. Aucun retard sur les branches d'intégration.
Contrat : `api-mcp` aucun impact ; `client-mobile` aucun impact ; `client-angular` aucun impact.

Diff depuis l'approbation : un test, `FirstTypedCriterion_StartsBuildingTheSearchText`. Il ne peut pas être vert sans le
lancement de la construction, et il a été vu rouge. DoD tenue ; les huit graines rejouées sont déclarées au log, non vérifiables
dans le dépôt.

Suggestions, aucune bloquante :
- **S1, non corrigée** : `await build` sans borne d'une minute (`SearchTypedCriteriaIntegrationTests.cs:142`), contrairement au
  test voisin. En cas de blocage, le test échouerait plus tard. Le corriger ferait rejouer 40 minutes de suite.
- **S2, S3, corrigées dans ce log** : construction lancée par Objet ou De seulement ; suite complète de `a75e0e1c` notée.

**Conflit à prévoir** avec task-628, dont les PR sont ouvertes : `SemanticSearchRepository.cs` et `e2e/scenarios.yml` côté api-mail,
`e2e/specs/functional.spec.ts` côté client-mobile. La seconde des deux tasks mergées devra se synchroniser.

### Passage 3 (synchronisation avec develop et feature/nova-mss-weda-integration, constatée au merge de task-628, 2026-12-28) — CHANGES REQUESTED

Accord de l'humain le 2026-12-28 pour lancer la synchronisation.

| Dépôt | Intégration | Fichiers en conflit | Commits arrivés |
|---|---|---|---|
| `api-mail` | `develop` `98179655` | `e2e/scenarios.yml`, `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs` | `98179655` (task-628), `6a3463a8` (task-627), `2d88760f` (task-625) |
| `client-mobile` | `develop` `d84d02b0` | `e2e/specs/functional.spec.ts` | `d84d02b0` (task-628), `a56bee5e` (task-625) |
| `client-angular` | `feature/nova-mss-weda-integration` `d4fc2f77` | aucun | `d4fc2f77` (task-628) |

#### À corriger par la reprise

- **S1 — synchroniser les trois dépôts.** Garder de task-628 : les critères écrits une seule fois (`InScope`), appliqués avant toute
  limite à la recherche par critères, par mots et par sens, et l'ordre total des résultats. Garder de task-629 : De, À ou Cc, Objet et
  nom du patient comparés normalisés, sur toutes ces recherches. Garder les scénarios E2E-SEARCH-017, 018 et 019.

#### Arbitrage humain

Aucun nouveau.

### Passage 4 (revue de la synchronisation) — APPROVED

`approved at` : api-mail `66797308`, client-mobile `7d1e97a9`, client-angular `efe2dcf5`.
Relecteur : agent `reviewer`, sur la seule résolution (`git show --remerge-diff`). Serena : non utilisé, repli git grep.
Contrat : `api-mcp`, `client-mobile` et `client-angular` aucun impact. Aucun bloquant, S1 du passage 3 corrigé.

Le relecteur a lu la fusion api-mail dans son premier état, `8ff3f7c2`. Avant tout push, elle a été complétée par les tests qu'il
demandait (S1 ci-dessous) : `git diff 8ff3f7c2 66797308` ne touche que deux fichiers de tests.

- **S1, corrigée** : les chemins indexés n'étaient pas testés avec un critère tapé (texte cherchable construit, index vectoriel).
- **S2, corrigée** : `### Synchronisation 1` écrit au `## Develop log`.
- **S3, à signaler dans la PR** : avec des mots, le critère tapé est évalué par chacune des recherches (mots, contenus, documents). Tant
  que le texte cherchable n'est pas construit, le surcoût passager mesuré pour une recherche par critère seul peut donc se cumuler.
  Cette combinaison n'a pas été mesurée.

### Passage 5 (validation finale, après synchronisation) — APPROVED

`approved at` : api-mail `66797308`, client-mobile `7d1e97a9`, client-angular `efe2dcf5`.
Aucun changement de code depuis le passage 4. Build et tests : vert réutilisé sur les trois dépôts, même code exact. E2E vert, parité
verte. Aucun retard sur les branches d'intégration. Contrat sans impact. Les trois PR ouvertes sont mises à jour.
**La recette humaine est à faire sur le code fusionné**, avant `/merge task-629 --i-tested`.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 % (cible 95 %), 0 issue, 0 hotspot, aucune correction nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests en Release avec couverture : 9 785 réussis, 20 ignorés, **1 rouge** :
  `MailClientSessionManagerCoverageTests.AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted_ReleasesItAndThrows`. C'est une
  course du test, instable et déjà notée dans task-532, 537, 584, 620 et 627 ; le code n'est pas touché ici. Sa classe rejouée est
  verte 5 fois sur 5, et la suite complète de `/develop` est verte sur ce même code (`68f7e2cf`).

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir, celle d'une task précédente.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,8 % | 100 % | +3,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

### Synchronisation 1

Synchronisation, analyse non rejouée : la fusion est le seul code nouveau d'api-mail depuis `a75e0e1c`, et sa résolution est relue
(passage 4). Les KPIs ci-dessus restent ceux de l'analyse de la task.

## Mutation log

**Mutation : 25,6 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `68f7e2cf` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 1 classe de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 472 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Helpers/SearchQueryHelper.cs` | 5 | 0 | 0 | 100,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/SearchTextSchema.cs` | 0 | 0 | 1 | 0,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs` | 6 | 0 | 23 | 20,7 % | 23 |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs` | 0 | 0 | 8 | 0,0 % | 1 |

Score nul sur peu de mutants, à lire avec prudence : `src/Infrastructure/Repositories/MailDb/SearchTextSchema.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Helpers/SearchQueryHelper.cs` (1), `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs` (16), `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs` (27).

Mutants statiques, hors score (verdict instable) : `src/Infrastructure/Repositories/MailDb/SearchTextSchema.cs` (1).

**Lecture** : ce code compose du SQL, que seuls les tests d'intégration vérifient (12 tests, et 9 mutations écrites à la main
toutes vues rouges, `## Develop log`). Un survivant était un vrai manque, intégration comprise : ligne 132, le lancement de la
construction du texte cherchable. Test ajouté après la mesure, vu rouge sans ce lancement :
`SearchTypedCriteriaIntegrationTests.FirstTypedCriterion_StartsBuildingTheSearchText`.

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:51` | NoCoverage | Conditional (true) mutation | `string.IsNullOrWhiteSpace(typed) ? null…` → `(true?null :read[typed])` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:51` | NoCoverage | Conditional (false) mutation | `string.IsNullOrWhiteSpace(typed) ? null…` → `(false?null :read[typed])` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:51` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(typed)` → `(typed!=null)` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:51` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(typed)` → `(typed!="")` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:51` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(typed)` → `(typed.Trim()!="")` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:63` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!string.IsNullOrWhiteSpace(t)` → `string.IsNullOrWhiteSpace(t)` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:63` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(t)` → `(t!=null)` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:63` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(t)` → `(t!="")` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:63` | NoCoverage | String mutation | `string.IsNullOrWhiteSpace(t)` → `(t.Trim()!="")` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:64` | NoCoverage | Conditional (true) mutation | `typed.Length == 0 ? [] : await db.Datab…` → `(true?[] :await db.Database.SqlQueryRaw…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:64` | NoCoverage | Conditional (false) mutation | `typed.Length == 0 ? [] : await db.Datab…` → `(false?[] :await db.Database.SqlQueryRa…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:64` | NoCoverage | Equality mutation | `typed.Length == 0` → `typed.Length != 0` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:125` | NoCoverage | Equality mutation | `patterns.Length == 0` → `patterns.Length != 0` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:126` | NoCoverage | Block removal mutation | `{ return query; }` → `{}` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:130` | NoCoverage | LogicalNotExpression to un-LogicalNotExpression mutation | `!await SearchTextIndex.IsReadyAsync(db,…` → `await SearchTextIndex.IsReadyAsync(db, …` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:132` | NoCoverage | Statement mutation | `StartBuildingSearchIndexes(db);` → `;` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:137` | NoCoverage | Block removal mutation | `{ var candidates = db.Database.SqlQuery…` → `{}` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:154` | NoCoverage | Conditional (true) mutation | `typed.HasSpaces ? text => EF.Functions.…` → `(true?text => EF.Functions.Like(MailDat…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:154` | NoCoverage | Conditional (false) mutation | `typed.HasSpaces ? text => EF.Functions.…` → `(false?text => EF.Functions.Like(MailDa…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:155` | NoCoverage | Logical mutation | `…Escape) && (EF.Functions.Like(MailData…` → `…Escape) \|\| (EF.Functions.Like(MailDa…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:156` | NoCoverage | Logical mutation | `…Escape) \|\| EF.Functions.Like( MailDa…` → `…Escape) && EF.Functions.Like( MailData…` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:158` | NoCoverage | String mutation | `" "` → `""` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.TypedCriteria.cs:158` | NoCoverage | String mutation | `"g"` → `""` |
| `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:811` | NoCoverage | Block removal mutation | `{ query = await ApplyTypedCriteriaAsync…` → `{}` |

Autres survivants (reste des méthodes touchées) : 8.

### Synchronisation 1

Synchronisation, mutation non rejouée : la fusion est le seul code nouveau d'api-mail.

## Lint log

`client-angular`, module `mss` : 0 erreur, aucune correction (rejoué après la synchronisation). Le seul fichier modifié est une spec e2e : 0 erreur, et aucun de ses
8 avertissements (préexistants) ne porte sur les lignes ajoutées.

## Lint mobile log

`client-mobile` : lint propre, aucune correction (rejoué après la synchronisation).

## E2E log

Socle + 1 scénario créé + 3 apportés par la synchronisation — créé : E2E-SEARCH-019 ; apportés : E2E-MAIL-008, E2E-SEARCH-017, E2E-SEARCH-018.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 1 min 52 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 6 verts, 0 flaky, 0 rouge, 0 quarantaine | 1 min 47 s |

- Joués sur le code fusionné : api-mail `66797308`, client-mobile `7d1e97a9`, client-angular `efe2dcf5`
- Phases : montage 50 s ; suite mobile 47 s, suite angular 54 s ; parité moins de 1 s ; démontage 4 s
- Quarantaines : aucune
- Divergences ouvertes sur ce périmètre : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-MAIL-008 | 1 | headless | « Lu » et « suivi » posés hors ligne tiennent au rechargement, puis atteignent la messagerie | ✅ | ✅ |
| E2E-SEARCH-017 | 1 | headless | Des mots et un critère trouvent un message plus ancien que les messages récents du critère | ✅ | ✅ |
| E2E-SEARCH-018 | 1 | headless | Avec un critère, « Voir plus » et « Sélectionner tous les résultats » désignent les mêmes messages | ✅ | — |
| E2E-SEARCH-019 | 1 | headless | Le critère « Objet », tapé sans accent, trouve un objet accentué | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/461
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/171
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12915

Label `awaiting-human-merge` sur les trois. Ordre de merge : api-mail d'abord.

## Timings

*(généré par `tools/timing/report.sh --task task-629 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 44 s | — | — | — | — |
| /develop | ok | 34 min 37 s | 18 (7 min 55 s) | 23 (1 h 29 min) | — | api-mail 14B/18T, client-mobile 2B/2T, client-angular 2B/3T, synchronisation 1 |
| /review-code | ok | 1.2 s | — | — | — | revue de la synchronisation, jouée pendant les suites |
| /sonar | skipped | 1.1 s | 1 (1 min 10 s) | 7 (47 min 31 s) | 2 (1 min 14 s) | api-mail 1B/7T, synchronisation, analyse non rejouée |
| /mutation | skipped | 1.1 s | 1 (36 s) | 1 (40 min 56 s) | — | api-mail 1B/1T, mutation ×1 (7 min 53 s), synchronisation, mutation non rejouée |
| /lint-angular | ok | 26 s | — | — | — | 0 erreur |
| /lint-mobile | ok | 27 s | — | — | — | propre |
| /e2e | ok | 3 min 02 s | — | — | — | e2e ×4 (4 min 45 s) |
| /review | ok | 23 s | — | — | — | — |
| /tech-writer | ok | 1.6 s | — | — | — | — |
| /merge | ok | 5 min 55 s | — | — | — | — |
| **Total cycle** | | **45 min 42 s** | **20 (9 min 42 s)** | **31 (2 h 57 min)** | **2 (1 min 14 s)** | |

Autres commandes mesurées : lint ×4 (1 min 29 s), restore ×1 (8.0 s)

## Merged

- 2026-12-28, par `/merge 629 --i-tested`.
- **api-mail** #461 : squash `a816cb3ec91e5116b069ed4642c1ae3a282eb67e`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52345698306
- **client-mobile** #171 : squash `8c9bcecfcd3669f5940acbeacf1a9cfff342f523`. CI `develop` verte :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52345724835
- **client-angular** 12915 : squash `b0b19c53590e5cb99f6c85139f50de065a9716d3` sur `feature/nova-mss-weda-integration`.
- **Nuit e2e** : 2026-12-28 verte, avant ce merge.
- Sur les trois dépôts, le code mergé est identique au code testé par la synchronisation (même arbre git).
- Branches de la task supprimées. Aucune branche staging.
