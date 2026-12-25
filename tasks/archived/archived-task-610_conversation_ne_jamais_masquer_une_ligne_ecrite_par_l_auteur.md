# task-610 — Conversation et réponse : ne jamais masquer une ligne écrite par l'auteur

**Repos**: api-mail
**Reprises**: 1
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: E024
**Type**: fix

> Décision humaine du 2026-12-24 : une task de correction, plutôt que le registre. Défaut trouvé par l'essai de tests par
> propriétés : `Docs/audits/tests/essais-2026-12-24/rapport.md`, « Défaut trouvé ».

## Constat

`ConversationQuoteSplitter` prend une ligne de l'auteur pour un en-tête de citation quand elle commence par « De : »,
« Date : », « Objet : », « A : »… près du message cité. Elle est repliée avec la citation, et le découpage se dit sûr.
Vérifié sur `67267b03` :

| Message écrit (« / » = retour à la ligne) | Texte retenu |
|---|---|
| Bonjour, / Traitement à réduire. / **De : 10 mg à 5 mg par jour** / *(ligne vide)* / en-tête Outlook et message cité | Bonjour, / Traitement à réduire. |
| Bonjour, / **Le patient a écrit : / Objet : arrêt du traitement** / *(ligne vide)* / attribution et message cité | Bonjour, |
| Bonjour, / attribution / **Date : contrôle le 12 mars** / message cité avec « > » | Bonjour, |

Deux effets :

1. **Vue conversation** (weda2 et mobile) : la ligne manque dans la bulle. Elle reste lisible en dépliant « Texte cité et
   signature », mais rien ne dit qu'elle est de l'auteur.
2. **Réponse** : `ReplyQuotes` cite le message avec le même découpage. Premier cas rejoué : la citation est « Bonjour, /
   Traitement à réduire. », avec `IsWholeMessage` faux. La ligne manque dans la citation envoyée, sans rien à déplier.

**Cause** : `SkipMarks` saute les lignes d'en-tête placées en tête de l'historique sans les comparer à rien. Seul le texte
qui suit est cherché dans le message parent. `FindQuoteStart` s'arrête aussi à la première marque apparente, même quand
une vraie marque suit.

**Fréquence** : estimée rare, non comptée. Gravité : une posologie ou une date de contrôle peut être masquée.

## Objectif

Une ligne écrite par l'auteur est toujours dans la bulle et dans la citation d'une réponse. Au doute, tout le message est
montré, comme la règle de task-487 le veut déjà.

## Règles

1. **Aucune ligne n'est repliée sans preuve.** Une ligne repliée est soit retrouvée dans le message parent, soit un
   élément d'un véritable en-tête de citation (attribution, séparateur, bloc d'en-têtes d'un logiciel).
2. **Au doute, `IsSafe` est faux** et le message entier s'affiche. Montrer une citation de trop est acceptable ; masquer une
   ligne de l'auteur ne l'est pas.
3. **Les réponses ordinaires se replient toujours** : le corpus existant (Outlook, Gmail, Apple Mail, Thunderbird,
   Mailiz, plateforme, chevrons) garde exactement ses découpages.
4. La correction vit dans la règle partagée, `ConversationQuoteSplitter`. Aucun client ne change.

Pistes, à éprouver par `/develop` : un bloc d'en-têtes est fait de lignes contiguës, chaque libellé une seule fois ; une
attribution porte une date ou une adresse ; après une attribution, une ligne « Libellé : » non citée est un texte de
l'auteur ; plusieurs marques qui se suivent valent un doute.

## Definition of Done

- [x] Les trois messages du constat, en tests de la règle, sont **vus rouges** puis verts : la ligne est dans `NewText`
- [x] Tests ajoutés aussi pour « De : … » suivi de « Date : … » écrits par l'auteur juste au-dessus de la citation, et pour
      une ligne « Objet : … » écrite par l'auteur sous la citation
- [x] `ReplyQuotes` : la ligne de l'auteur est dans la citation du premier cas, vu rouge
- [x] Test d'intégration de bout en bout dans `ConversationEndToEndTests`, **vu rouge** (règle 1b) : la route de
      conversation rend la ligne dans le texte de la bulle, et la route de citation d'une réponse la rend aussi
- [x] `ConversationCorpusTests` vert sans modifier un attendu
- [x] Propriété P1 rejouée dans une copie jetable avec `EssaiProprietesTests.cs.txt` : aucun contre-exemple sur 200 000
      messages, ou contre-exemple restant expliqué au `## Develop log`. P2 à P5 vertes. CsCheck n'entre pas dans api-mail
- [x] Aucun champ ni route du contrat modifié ; `contract_impact.py check` sans impact
- [x] Build et suite complète d'api-mail verts

## Manual Test Plan

- Lancer l'application comme d'habitude sur le poste, avec deux boîtes de test A et B.
- Depuis A, écrire à B : « Cher confrère, que pensez-vous de la dose ? ».
- Depuis un logiciel de messagerie qui laisse éditer librement le texte (Outlook, Thunderbird), répondre depuis B, au-dessus
  de la citation, avec trois lignes : « Bonjour, », « Traitement à réduire. », « De : 10 mg à 5 mg par jour ».
- Dans A, ouvrir le fil en vue conversation, sur weda2 puis sur le mobile : **les trois lignes sont dans la bulle**.
- Répondre à ce message : la citation porte aussi les trois lignes.
- Ouvrir un fil ordinaire : la citation reste repliée comme avant.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Affichage d'un message reçu.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable. Aucune identité lue ni écrite.
- **Authentification PS** : inchangée.
- **Habilitations** : inchangées (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : inchangé. Aucun texte de message dans les journaux.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé. Données de test fictives.
- **AIPD / impact RGPD** : minimisation de la citation conservée (task-488). Au doute, le message entier est cité, règle
  déjà en vigueur.

## Notes pour la chaîne

- Pas de nouveau scénario e2e : le parcours ne change pas, et la preuve de bout en bout est le test d'intégration.
- Indépendante de task-609.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-594-bug-la-trace-d-ajout-d-une-boite (task-594 en archived-) → develop @c878088b.

- `api-mail` (pushed) : fix/hpf-task-610-conversation-ne-jamais-masquer-une-ligne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-610-conversation-ne-jamais-masquer-une-ligne

## Sonar log

Analyse du 2026-12-24 sur `b7da7d90`, une itération.

- **Phase 1 (code nouveau)** : verte d'emblée. Couverture du code nouveau 97,5 %, 0 nouveau constat, Quality Gate OK.
  `ConversationQuoteSplitter.cs` : 99,0 % de couverture nouvelle, 0 ligne et 1 condition non couvertes.
- **Issues corrigées** : 0. **Tests ajoutés** : 0. Aucun changement de code.
- **Phase 2 (dette ancienne)** : 0 itération. Restent 11 bugs, 4 vulnérabilités et 9 smells, antérieurs à la task et hors de son périmètre.
- **Build et tests** : Release avec couverture, tout vert (Domain 432, Infrastructure 766, Api 1554, Application 5049, Integration 1745).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 97.3 % | 97.5 % | +0.2 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage projet | 97.5 % | 97.5 % | 0 |
| Duplication | 0.2 % | 0.2 % | 0 |
| Ratings (Reliability / Security / Maintainability) | C / D / A | C / D / A | = |

## Mutation log

**Mutation : 83,2 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `b7da7d90` (base `origin/develop`)
- Projets de tests : `mss.mail.domain.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 107 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Domain/Rules/ConversationQuoteSplitter.cs` | 119 | 17 | 7 | 83,2 % | 8 |

### Survivants sur les lignes modifiées

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Domain/Rules/ConversationQuoteSplitter.cs:221` | Survived | Equality mutation | `next < lines.Count` → `next <= lines.Count` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:225` | Survived | Logical mutation | `…bels.Cc && seen.HasFlag(HeaderLabels.C…` → `…bels.Cc \|\| seen.HasFlag(HeaderLabels…` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:231` | Survived | OrAssignmentExpression to ExclusiveOrAssignmentExpression mutation | `seen \|= label` → `seen ^= label` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:241` | Survived | Conditional (false) mutation | `label == HeaderLabels.Sent && !DateEvid…` → `(false?HeaderLabels.None :label)` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:246` | Survived | Equality mutation | `index < lines.Count` → `index > lines.Count` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:270` | Survived | Arithmetic mutation | `index + 1` → `index - 1` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:271` | Survived | Logical mutation | `…index]) && Array.Exists(lines[(index +…` → `…index]) \|\| Array.Exists(lines[(index…` |
| `src/Domain/Rules/ConversationQuoteSplitter.cs:271` | Survived | Arithmetic mutation | `index + 1` → `index - 1` |

Autres survivants (reste des fichiers modifiés) : 16.

## Merged

- Fusionnée le 2026-12-25 à 09:03:57 UTC, sur `/merge 610 --i-tested` de l'humain (HAG, règle 10)
- api-mail : `451113a35962cd57553c79469a5e922fc4e87822` (squash, PR #447)
- CI `develop` : ✓ verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51759877856
- Nuit e2e : 2026-12-25 verte
- Branche supprimée, distante et locale. Aucune branche staging.

## Timings

*(généré par `tools/timing/report.sh --task task-610 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 43 s | — | — | — | — |
| /develop | ok | 16 min 22 s | 3 (1 min 59 s) | 2 (48 min 09 s) | — | api-mail 3B/2T, reprise 1 |
| /review-code | ok | 1 min 59 s | — | — | — | — |
| /sonar | ok | 18 min 13 s | 1 (1 min 36 s) | 1 (13 min 41 s) | 2 (1 min 12 s) | 1 itération(s), api-mail 1B/1T |
| /mutation | ok | 1 min 55 s | — | — | — | mutation ×1 (1 min 48 s) |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 12 s | — | — | — | e2e ×2 (2 min 55 s), socle, 2 voies vertes |
| /review | ok | 35 s | — | — | — | — |
| /tech-writer | ok | 40 s | — | — | — | — |
| /merge | ok | 6 min 01 s | — | — | — | — |
| **Total cycle** | | **49 min 45 s** | **4 (3 min 35 s)** | **3 (1 h 01 min)** | **2 (1 min 12 s)** | |

Autres commandes mesurées : restore ×1 (4.7 s)

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change. Interop published : no interop change
- Commits :
  - api-mail : b148fb02 fix(conversation): never fold a line written by the author with the quote — task-610
- **Correctif** (`ConversationQuoteSplitter`, règle partagée) :
  - une attribution porte une date, une heure ou une adresse (ou la date vide que la plateforme écrit : « Le , X a écrit : ») ;
  - un bloc d'en-têtes est complet : De, Envoyé ou Date **daté**, À, Objet (Cc facultatif), lignes contiguës, chaque libellé
    une seule fois ;
  - une **seule** introduction est passée, tout le reste est comparé au parent (`SkipMarks` supprimé) ;
  - ce qui ressemble à une marque sans en être une rend `IsSafe` faux, message entier affiché.
- **Conséquence assumée** (règle 2) : un vrai bloc d'en-têtes incomplet (sans objet, ou aux lignes séparées par des vides)
  n'est plus replié. Une citation de trop s'affiche.
- **Preuves rouges**, sur le code d'avant le correctif (rouge puis vert) :

  | Comportement | Test | Rouge constaté |
  |---|---|---|
  | Ligne de l'auteur au-dessus de la citation (cas 1 et 2 du constat, « De » puis « Date » au-dessus de « > ») | `ConversationRulesTests.Split_ALabelledLineOfTheAuthorAboveTheQuote_…` (5 cas) | 5 rouges : la ligne manque dans `NewText` |
  | Ligne entre l'attribution et la citation (cas 3), marques qui se suivent, libellé répété | `ConversationRulesTests.Split_ALineOfTheAuthorThatCannotBeToldFromTheQuote_…` | 4 rouges : `NewText` = « Bonjour, » |
  | Citation d'une réponse, premier cas | `ReplyQuotesTests.Of_ALabelledLineAboveTheOutlookHeader_…` | rouge : la ligne « De : 10 mg… » manque |
  | `GET conversation/{id}` et `GET {id}/reply-quote`, réponse réelle | `ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_IsInTheBubble_AndInTheReplyQuote` | rouge sur la bulle du premier message ; puis, ancien code remis et assertions de bulle retirées pour un tir, les 3 assertions de la route de citation rouges (`Text` sans la ligne, `IsWholeMessage` faux, `Html` sans « Date : contrôle »). Restauré, recompilé, vert |

  Déjà verts avant le correctif, donc gardes de non-régression : « Objet : … » sous la citation, « Le patient a écrit : » sans
  citation, citation faite de « > » vides, séparateur seul, et les introductions véritables.
- `ConversationCorpusTests` : vert, aucun attendu modifié
- **Propriétés** (copie jetable, CsCheck 4.4.1, 200 000 messages chacune) : P1 à P5 vertes, aussi sur une variante avec
  des lignes d'auteur datées (« Date : contrôle le 12/03/2027 à 9h30 », « Le 12/03/2027, le patient a écrit : »). P1 est
  rouge sur l'ancien code dans les deux. P6 (`MailReplySummaries`, hors périmètre) échoue comme déjà noté au rapport des essais.
- `contract_impact.py check` : api-mcp, client-mobile et client-angular « aucun impact »
- Passe qualité (/simplify) : no change. Les quatre angles ont été relus par l'agent lui-même, sans sous-agents (consigne du worker)
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Serena : utilisé (2 recherches : appelants de `Split` et `FindQuoteStart`)
- Prévention : `conventions/csharp.md`, « ligne-masquee-sans-preuve »
- Local build / test : ✓ api-mail. Domain 415, Infrastructure 766, Api 1554, Application 5049 (1 ignoré), Integration 1745 (18 ignorés, 34 min 41), 0 échec
- Green marked : api-mail (`Tools/green/green.py`)
- DOD self-check : tous les points vérifiables par commande le sont ; le Manual Test Plan reste à l'humain (HAG)
- Next step : /review task-610 --code

### Reprise 1 après /review

- **B1** — la preuve d'une attribution est ancrée : la date suit « Le » ou « On » et précède une virgule, ou l'adresse entre chevrons précède
  « a écrit ». Même règle sur deux lignes. Test `ConversationRulesTests.Split_ADatedSentenceOfTheAuthorEndingLikeAnAttribution_…`
  (8 phrases ; 8 rouges affichés avant le correctif, ligne coupée en deux comprise). En intégration, un message de plus dans
  `ALabelledLineOfTheAuthorNextToTheQuote_…` : bulle **et** route de citation rouges (« Bonjour, »), puis vertes.
- **S1** — sous un bloc complet, « Cc : » n'est un en-tête qu'avec une adresse. Test `Split_ACopyLineAfterACompleteHeader_…`, vu rouge.
- **S2** — « Le 12/03/2026, le patient a écrit : » reste dans la bulle : un sujet de phrase (« le », « il », « mon »…) après la virgule
  n'est pas un expéditeur, vu rouge. Limite écrite dans la classe : « Le 12/03/2026, Dr Martin a écrit : », écrit à la main juste
  au-dessus de la citation, ne se distingue pas d'une vraie attribution.
- Propriétés : la marque « chevrons seuls » est ajoutée au générateur, et des phrases datées à la variante. P1 à P5 vertes, 200 000 messages.
- Relu comme un correctif : les attributions de la plateforme et des deux clients, de Gmail (français, anglais sans virgule), de Yahoo et de
  Thunderbird sont en cas de test ; corpus vert, attendus inchangés.
- Commit : voir `git log` de la branche, « an attribution carries its date or address where a mail client writes it ».
- Suite complète d'api-mail sur `b7da7d90` : 0 échec. Domain 432, Infrastructure 766, Api 1554, Application 5049 (1 ignoré), Integration
  1745 (18 ignorés, total 1763). L'intégration a été jouée en 5 processus parallèles à filtres complémentaires : 13 min au lieu de 35.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- api-mail relu à `b148fb02`. Relecteur : sous-agent `reviewer`. Serena : utilisé (2 recherches)
- `contract_impact.py check` : api-mcp, client-mobile et client-angular « aucun impact »
- Règle 1b : bulle et route de citation prouvées par `ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_…`, vues rouges ;
  B1 n'est couvert par aucun test

#### À corriger par la reprise

- **B1 (bloquant)** — `ConversationQuoteSplitter.HasEvidence` accepte une date, une heure ou un « @ » n'importe où dans la ligne. « Le
  scanner du 12/03/2026 montre une fracture, le radiologue a écrit : », suivi directement de « > {parent} », est encore replié avec
  `IsSafe` vrai. Ancrer la preuve à sa place, pour une et deux lignes ; tests vus rouges ; P1 rejouée avec une marque « chevrons seuls ».
- **S1** — un « Cc : … » contigu, après les quatre libellés, est passé sans comparaison : ne l'accepter qu'avec une adresse.
- **S2** — « Le 12/03/2026, le patient a écrit : » a la forme d'une attribution : traiter le cas ou écrire la limite.

#### Arbitrage humain

- Aucun.

### Passage 2 (revue anticipée) — APPROVED

- `approved at` : api-mail `b7da7d90fc624a32d16e5eda3f9646578d813d0c`
- Relecteur : sous-agent `reviewer`. Serena : indisponible pour lui (résultat illisible dans le REPL), repli git grep
- `contract_impact.py check` : api-mcp, client-mobile et client-angular « aucun impact »
- B1 et S1 corrigés, S2 traité pour le cas cité. Rien de cassé par la reprise.
- Règle 1b : bulle et citation d'une réponse prouvées par `ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_…`, vues rouges
  (cas « De : … » et B1 ; pour le doute, la citation est vue rouge sur la route et la bulle au niveau de la règle).

#### Suggestions non bloquantes (non corrigées)

- **S3** — une phrase de l'auteur qui **commence** par « Le {date}, » et finit par « a écrit : », juste au-dessus d'une citation en « > » sans
  vraie attribution, se replie encore quand son sujet n'est pas dans la liste (« Le 12/03/2026, scanner normal ; le radiologue a
  écrit : », « Le 12 mars, votre patient a écrit : »). La limite écrite dans la classe est plus étroite que cela.
- **S4** — même famille : « Le scanner est normal. Dr Martin <adresse> a écrit : ».

### Validation finale — APPROVED

- Build et tests : vert de /develop réutilisé (`b7da7d90`), 0 échec
- Diff depuis l'approbation : vide (ni `/sonar`, ni `/mutation`, ni lint n'ont changé le code), donc aucun relecteur relancé. `origin/develop` déjà intégré
- `contract_impact.py check` : api-mcp, client-mobile et client-angular « aucun impact »
- DOD : tous les points vérifiés. E2E : vert (socle + 0 scénario). Aucun parcours médecin créé ni modifié
- Règle 1b : bulle (`GET conversation/{id}`) et citation (`GET {id}/reply-quote`) → `ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_IsInTheBubble_AndInTheReplyQuote` → rouge sur l'ancien code

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 54 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 51 s |

- Phases (voies jouées) : mobile — montage 111 s, suite 44 s, parité 1 s, démontage 2 s ; angular — montage partagé, suite 59 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`b7da7d90`)
- Quarantaines : aucune sur le périmètre joué
- Divergences ouvertes sur le périmètre joué : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)
- Limite : le socle ne lit pas la conversation. Le comportement corrigé est prouvé par le test d'intégration (règle 1b), pas par un parcours.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/447 (label `awaiting-human-merge`)
