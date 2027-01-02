# task-661 — Stabiliser les tests instables d'api-mail qui bloquent les cycles

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: TECHNIQUE
**Priorité**: haute
**Epic**: aucun

> Demande humaine du 2027-01-02. Sources : `questions/task-655.md`, et les constats des tasks 457 à 657.
> Un seul dépôt : aucun écran ne change et aucun champ du contrat ne change.

> ## 🛑 Arbitrage humain requis avant tout code
>
> **Quand deux demandes de rattachement de la même boîte, pour le même compte, arrivent en même temps, que reçoit celle qui perd la course ?**
>
> - **Option A, un refus** : « Cette messagerie est déjà rattachée à votre compte » (409).
> - **Option B, la réponse du gagnant** : la boîte rattachée, comme si la demande avait abouti (201).
>
> Les conséquences de chaque option sont dans la partie A. Cette fiche ne recommande rien.
>
> **Aucune ligne de code, même pour les parties B et C, avant la réponse.** C'est une exception demandée à la règle 13, qui fait d'ordinaire
> traiter le reste d'abord. Sans réponse écrite ci-dessous, `/develop` écrit `questions/task-661.md` et s'arrête.
>
> **Réponse** : Décision humaine du 2027-01-02 : Q1 refus (409) ; Q2 un seul rattachement réussi au journal.

## 🩺 Explication métier — Point de vue du médecin

Les tests automatiques protègent le médecin : un test rouge arrête une livraison. Quelques-uns rougissent au hasard, sans défaut nouveau.
Les corrections attendues par les médecins sont alors retardées, et l'équipe risque de ne plus croire un test qui signale un vrai problème.

Un cas concerne aussi le produit. Si la même boîte est rattachée deux fois au même instant (double clic, deux onglets), la seconde demande
reçoit aujourd'hui tantôt un refus, tantôt un succès, à quelques millièmes de seconde près. La boîte, elle, n'est bien rattachée qu'une fois.

## Objectif

Le verdict de ces tests dépend du code, plus de l'ordre ni de la vitesse d'exécution. Chacun continue de voir le défaut pour lequel il a été écrit.

## Ce qui est établi (lu sur api-mail `origin/develop` @ `8abcec2d`)

| Groupe | Test | Mesures relevées | Cause |
|---|---|---|---|
| A | `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` | seul sur `develop` : rouge 7 fois sur 7 ; suite complète : rouge 1 fois sur 4 (task-655) | le test attend un seul gagnant, le code rend le rattachement du gagnant à des perdants |
| B | `MailClientSessionManagerCoverageTests.LockImapClientAsync_…` et `LockImapFolderAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows` | seuls sur `develop` : rouge 2 fois sur 3 ; suite `application` : rouge 1 fois sur 6 (task-655) | le test libère le verrou, **puis** annule : l'attente peut finir avant l'annulation |
| B | `MailClientSessionManagerCoverageTests.AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted_ReleasesItAndThrows` | rouge dans les tasks 537 et 627 | la même : même construction |
| C | `HtmlBodySanitizerAllowlistTests`, tests mesurés au temps réel | rouges sous couverture ou machine chargée, verts seuls (tasks 600, 613, 625, 630, 639, 642, 644, 646 à 649, 657) | borne ou budget en secondes réelles |
| C | `BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement` | rouge 1 fois avec dix lots en parallèle, vert 3 fois sur 3 seul (task-655) | budget réel de 3 s par appel au registre (`TenantRegistryOptions.CallTimeout`, valeur par défaut) |

**Pourquoi le groupe C est inclus** : c'est le même genre de défaut, un verdict qui dépend du moment et non du comportement. Il ne demande pas
de décision produit.

## Partie A — Deux rattachements simultanés

Dans `PostgresTenantRegistryClient.AttachMailboxCoreAsync`, une demande qui n'est pas la première peut finir de deux façons :

- elle **lit** la ligne déjà écrite : elle est refusée (`MailboxAlreadyAttached`) ;
- elle ne la voit pas encore et **perd à l'écriture**, sur l'unicité compte + adresse : elle relit la ligne du gagnant et la rend comme un succès.

Dans les deux cas, une seule ligne existe en base, et l'identifiant rendu est le bon. Les écrits se contredisent sur l'intention, tous deux
présents depuis task-303 et task-308 :

- pour le refus : le commentaire du test (« les autres sont refusés, jamais absorbés en silence ») et la documentation de
  `ITenantRegistryClient.AttachMailboxAsync` (conflit si la messagerie est « déjà rattachée et active ») ;
- pour la réponse du gagnant : la documentation de `SaveIdempotentAsync` (« c'est le résultat voulu, pas une erreur »).

| | Option A : refus | Option B : réponse du gagnant |
|---|---|---|
| Ce que voit la personne après un double clic | une des deux réponses peut dire « déjà rattachée », alors que la boîte vient de l'être | deux succès |
| Cohérence avec une seconde demande faite plus tard | la même réponse : refus | différente : refus plus tard, succès en même temps |
| Journal de la boîte | un rattachement réussi, et un refus par demande perdante | aujourd'hui, un « rattachement réussi » **par demande**, pour un seul rattachement (question 2) |
| Rôle | le perdant est refusé ; par « Mes boîtes », la requalification existante s'applique comme pour une demande plus tardive | le perdant reçoit le rôle du gagnant, même s'il en demandait un autre |
| Ce qui change | le code du registre ; le test reste tel quel | le test et la documentation du contrat ; le code selon la question 2 |

**Question 2, seulement si l'option B est choisie** : le journal porte-t-il un seul rattachement réussi, ou un par demande ?

Quelle que soit l'option : une seule ligne en base, l'identifiant rendu est celui de cette ligne, et les trois écrits cités disent la même chose
que le code.

## Partie B — Annulation au moment où le verrou est accordé

Comportement voulu, inchangé : une attente annulée **juste après** avoir obtenu le verrou le rend et signale l'annulation. Sinon le verrou
resterait pris et la boîte serait bloquée pour cette session.

- Si l'attente finit **avant** l'annulation, l'appelant reçoit le verrou, à bon droit. C'est le test qui est faux, pas le code.
- Chaque test corrigé provoque à coup sûr l'annulation **après** l'octroi et **avant** le retour à l'appelant. Accepter les deux issues, ou annuler
  avant de libérer, ne prouverait plus rien.
- Ces tests peuvent aussi fausser une preuve : task-644 a noté qu'un rouge de hasard peut faire croire qu'un défaut est vu.

## Partie C — Tests au temps réel

- `HtmlBodySanitizerAllowlistTests`, tests concernés :
  - `Sanitize_AHtmlNestedBeyondTheBound_IsRenderedAsText_InABoundedTime` (10 s) ;
  - `ExceedsDepth_ManyComments_AreReadInLinearTime` (2 s) ;
  - `Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime` (10 s) ;
  - `Sanitize_AnEstimateOfMillionsOfTags_StaysWithinTheBudget` (3,5 s) ;
  - `Sanitize_AnElementOfManyAttributes_IsReadInLinearTime` (5 s) ;
  - `Sanitize_AParseWithinTheBudget_IsAnalysed` (budget par défaut de 2 s, le plus souvent cité).
- La consigne `borne-de-temps-au-chronometre` de `conventions/csharp.md` s'applique : comparer deux tailles dans le même test, ou laisser une borne
  très au-dessus du temps normal. Une horloge simulée existe déjà dans la classe (`SteppingClock`).
- `LeFluxDeLaBoiteDetachee…` vérifie la fin d'un rattachement, pas le délai du registre : ce délai ne doit plus décider de son verdict.
- Les budgets **de production** (2 s et 3 s) ne changent pas.

## Règles

1. **Aucun contournement** : ni `Skip`, ni nouvelle tentative automatique, ni pause fixe, ni assertion retirée ou affaiblie, ni test supprimé.
2. **Un test stabilisé garde son pouvoir** : il est vu rouge, à l'assertion attendue, sur le défaut qu'il surveille, réinjecté puis retiré.
3. **Parties B et C : tests seulement.** Si un test ne peut pas devenir sûr sans toucher `src/`, s'arrêter et poser la question.
4. **Partie A** : le code de production ne change que dans la mesure de l'option choisie.
5. Chercher les autres tests d'api-mail construits comme ceux du groupe B (libérer puis annuler). Les corriger s'ils sont dans la même classe,
   sinon les lister dans la PR.

## Hors périmètre

- Les instables des clients (`MailComposeComponent` mobile) et les autres tests au chronomètre d'api-mail : les lister si vus, sans les changer.
- La décision sur la PR de task-655 (`questions/task-655.md`) : elle reste ouverte et ne dépend pas de cette fiche.
- Le cas de deux **premières** boîtes différentes rattachées en même temps au même compte : non mesuré ici, à signaler si un défaut apparaît.

## Definition of Done

- [x] La réponse de l'humain est écrite dans cette fiche, avec sa date, **avant** le premier commit de code (2027-01-02)
- [ ] Partie A : `AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` affirme un seul gagnant, les autres refusés, une seule ligne en base et
      l'identifiant de cette ligne
- [ ] Partie A : test d'intégration de bout en bout pour `POST /api/v1/account/mailboxes` : des demandes simultanées pour la même adresse
      donnent un seul 201, et 409 pour toutes les autres, **y compris quand un perdant échoue à l'écriture** ; le journal porte **un seul**
      rattachement réussi ; cas d'échec : une demande faite après coup reçoit 409. Vu rouge (règle 1b)
- [ ] Partie A : le commentaire du test, la documentation de `AttachMailboxAsync` et celle de `SaveIdempotentAsync` disent la même chose que le code
- [ ] Partie B : les trois tests (verrou de session, verrou de dossier, envoi) sont vus rouges quand le verrou n'est plus rendu après
      l'annulation, et quand l'annulation n'est plus signalée
- [ ] Partie C : les six tests de `HtmlBodySanitizerAllowlistTests` et `LeFluxDeLaBoiteDetachee…` ne dépendent plus d'une borne serrée en temps réel, et
      chacun est vu rouge sur son défaut
- [ ] Chaque test visé passe **20 fois sur 20 lancé seul**, et **5 fois sur 5 machine chargée** (quatre suites en parallèle ou plus). Nombre de
      tirs et d'échecs, avant et après, au `## Develop log`
- [ ] `git diff` ne montre aucun `Skip`, aucune nouvelle tentative et aucune pause fixe ajoutés ; sous `src/`, rien hors de la partie A
- [ ] Prévention (règle d'or 1) : dans `conventions/csharp.md`, une consigne sur l'annulation au moment de l'octroi, et l'entrée
      `borne-de-temps-au-chronometre` mise à jour (occurrences comprises)
- [ ] `contract_impact.py check` : aucun impact ; `aide.py check --task task-661` vert
- [ ] Build sans erreur, et suites entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [ ] Aucune donnée de santé ni adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran nouveau. Depuis `Api/Mail`, Docker démarré :

1. Vérifier que la réponse à l'arbitrage, en tête de cette fiche, est bien celle que la PR applique.
2. Lancer dix fois de suite, seul, le test du rattachement simultané : vert dix fois.
   `dotnet test tests/mss.mail.integration.tests --filter "FullyQualifiedName~AttachMailboxAsync_UnderConcurrency"`
3. Lancer dix fois de suite les trois tests d'annulation : vert dix fois.
   `dotnet test tests/mss.mail.application.tests --filter "FullyQualifiedName~MailClientSessionManagerCoverageTests"`
4. Lire dans la PR le tableau test → défaut réinjecté → preuve rouge, et les mesures avant / après.

Données : aucune à préparer, tout est synthétique.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — fiabilité des tests, et réponse à deux rattachements simultanés
- **Vague Ségur** : hors Ségur — qualité interne
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : inchangée — PSC et sonde de l'opérateur avant tout rattachement
- **Habilitations** : inchangées — le rôle reste fixé par l'Annuaire Santé (règle 14)
- **Interop CI-SIS** : non applicable — aucun échange de document
- **Tracé PGSSI-S** : rattachement réussi et rattachement refusé, au nom de la personne réelle ; nombre de lignes selon l'arbitrage ; conservation
  inchangée
- **Consentement patient** : non applicable — aucun patient concerné
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — tests sur des bases jetables
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-654-tests-de-l-epreuve-pieces-jointes (task-654 en done-) → develop @0b3ce618.

- `api-mail` (pushed) : fix/hpf-task-661-tests-instables-d-api-mail-qui-bloquent

## Develop log

### api-mail — correctif (partie A) et tests stables (parties B et C)

**Partie A, règle Q1 (refus 409) et Q2 (un seul rattachement réussi au journal)**
- Une demande qui perd à l'écriture est refusée « déjà rattachée », comme une demande faite plus tard (`RefuseAfterLostRaceAsync`).
- Réactivation d'une boîte détachée : aucun index unique ne départage deux `UPDATE`. Le passage « détachée » → « active » est un
  ordre conditionnel (`SaveAttachmentAsync`).
- **Troisième cause, trouvée en rejouant le test de bout en bout** (2 tirs rouges sur 11) : pour une adresse neuve, la demande
  perdante pouvait heurter l'index unique du nom de base avant celui de l'adresse. `ON CONFLICT (address)` ne l'absorbait pas, et le
  médecin recevait un 503 « registre indisponible ». L'ordre ne nomme plus de colonne.
- Documentation du test, d'`AttachMailboxAsync` et de `SaveIdempotentAsync` alignée sur le code.

**Partie B** : `HeldReturn` retient la reprise de l'attente entre l'octroi et l'appelant. L'annulation tombe toujours entre les deux.
**Partie C** : temps linéaire comparé à cent contenus cent fois plus petits ; budget sur une horloge simulée ; budget du registre retiré
du test du flux. Budgets de production (2 s, 3 s) inchangés.

### Preuves rouges

| Test | Défaut réinjecté | Résultat |
|---|---|---|
| `AttachMailboxAsync_UnderConcurrency…` et bout en bout (2 cas) | la perdante rend la ligne du gagnant (code d'avant) | rouge : 8 succès ; quatre 201 |
| Bout en bout, boîte détachée | réactivation sans ordre conditionnel | rouge sur ce seul cas |
| `AttachMailboxAsync_FirstAttachesOfANewAddressAtOnce…` | `ON CONFLICT (address)` (code d'avant) | rouge 3 fois sur 3 : registre « injoignable » |
| Bout en bout, adresse neuve | `ON CONFLICT (address)` (code d'avant) | rouge 2 fois sur 11 : 503 au lieu de 409 (l'index heurté ne se commande pas) |
| Trois tests d'annulation | verrou, place d'envoi ou dossier non rendu ; annulation non signalée | rouge, chacun sur son seul défaut |
| `LeFluxDeLaBoiteDetachee…` | refus d'accès rendu comme vide | rouge |
| `Sanitize_AHtmlNestedBeyondTheBound…` | la borne n'arrête plus l'estimation | rouge (18,4 s contre 0,57 s) |
| `ExceedsDepth_ManyComments…` | fin de commentaire recherchée à chaque fois | rouge (4,7 s contre 0,10 s) |
| `Sanitize_AFlatBodyOfManySiblings…` (3 cas) | frères parcourus pour chaque nœud | rouge (16 s contre 0,9 à 1,6 s ; 64 s contre 2,3 s) |
| `Sanitize_AnElementOfManyAttributes…` | attributs parcourus pour chaque attribut | rouge (36,8 s contre 0,56 s) |
| `Sanitize_AnEstimateOfMillions…` | l'estimation ignore le budget, ou le lit trop rarement | rouge |
| `Sanitize_AParseWithinTheBudget…` | budget par défaut réduit, ou jugé épuisé à tort | rouge |

Retirer entièrement l'estimation de profondeur ne rougit **pas** le test d'imbrication : l'AngleSharp actuel ne coûte plus un temps
quadratique à cet endroit. Le test garde donc la borne de l'estimation, pas la lenteur d'origine de la bibliothèque.

### Tirs (rouges / tirs)

| Groupe | Avant, seul | Avant, chargé | Après, seul | Après, chargé |
|---|---|---|---|---|
| `AttachMailboxAsync_UnderConcurrency…` | 9 / 9 | 5 / 5 | 0 / 20 | 0 / 5 |
| Bout en bout (2 cas) | — | — | 0 / 20 | 0 / 5 |
| Premiers rattachements d'une adresse neuve | — | — | 0 / 20 | 0 / 5 |
| Trois tests d'annulation | 16 / 20 | 2 / 5 | 0 / 20 | 0 / 5 |
| Six tests HTML (9 cas) | 0 / 9 | 0 / 5 | 0 / 20 | 0 / 5 |
| Flux de la boîte détachée | 0 / 20 | 0 / 5 | 0 / 20 | 0 / 5 |

- « Seul » : un seul test par processus, mais 4 à 6 groupes tournaient en même temps. « Chargé » : pendant les cinq lots de la suite
  d'intégration, charge 29 pour 8 cœurs à la fin des tirs d'après, 24 à la fin des tirs d'avant (quatre lots restants).
- Les groupes HTML et flux n'ont **pas** rougi ici sur le code d'avant : leur instabilité vient du constat de task-613, sous
  couverture. Leur gain se vérifiera donc à l'étape `/sonar`.

### Validation
- Build de la solution : 0 erreur, 0 avertissement. Suites : `domain` 473, `application` 5 451 (+ 1 sauté), `infrastructure` 801, `api` 1 604,
  `integration` 2 074 (+ 19 sautés), 0 échec. Intégration jouée en cinq lots ; les 15 cas listés en plus sont les tests `Explicit`.
- `contract_impact.py check` : aucun impact. Aide : sans objet (`aide.py check --task task-661` vert).
- Serena : non utilisé, repli git grep. frontend-design : sans objet.
- Passe qualité : relectures faites en ligne, sans sous-agents (consigne du pilotage). Deux nettoyages : une seule construction du
  client de test du registre, minuterie de `FakeTimeProvider` au lieu d'une minuterie écrite à la main.

### À signaler dans la PR (hors périmètre, non corrigé)
- Deux **premières** boîtes **différentes** rattachées au même instant par le même compte : la perdante heurte l'index « une boîte par
  défaut par compte » et reçoit « déjà rattachée », à tort. Lu dans le code, non mesuré.
- Autres tests jugés au chronomètre : `SignedBodyTests` (temps linéaire), `SearchTextIndexIntegrationTests`, `SearchVectorIndexIntegrationTests`,
  `SyncControlPlaneIntegrationTests`, `AttachmentsAndRemoteContentEndToEndTests`, `SmtpConnectionFactoryTlsIntegrationTests`,
  `DirectorySearchEndpointIntegrationTests`, `AuditServiceCoverageTests`, `ReadListLockContentionTests`, `ReadListNonBlockingTests`.
- Aucun autre test construit sur « libérer puis annuler ».

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED
- approved at : `api-mail` 079f8a46
- Relecteur : agent `reviewer`. 0 bloquant, 4 suggestions. Serena : utilisé par le relecteur (1 recherche), complété par git grep.
- Consommateurs du contrat : aucun impact (api-mcp, client-mobile, client-angular). Aide : sans objet.

| Comportement (`POST /api/v1/account/mailboxes`) | Test sur la vraie pile | Preuve rouge |
|---|---|---|
| Demandes simultanées, adresse neuve : un 201, les autres 409 | `SimultaneousAttachesOfTheSameMailbox_…(false)` | quatre 201 sur le code d'avant |
| Même chose, boîte détachée puis réactivée | `SimultaneousAttachesOfTheSameMailbox_…(true)` | rouge sans l'ordre conditionnel |
| Un seul rattachement réussi au journal, refus au nom de la personne | même test, traces relues en base | même rouge ; l'assertion du journal n'a pas été vue rouge seule |
| Nom de base disputé : 409, pas 503 | même test, complété par `…FirstAttachesOfANewAddressAtOnce…` | 2 / 11 par la route, 3 / 3 au registre |

Suggestions :
- S1 (le refus est rendu puis levé, le compilateur voit la fin du chemin) et S3 (garde-fou d'une minute sur deux attentes de test) :
  appliquées après l'approbation, commit 1b2459af, à relire par la validation finale.
- S2 : ligne ajoutée aux preuves rouges.
- S4 : à préciser dans la PR. Deux boîtes **différentes** rattachées ou réactivées en même temps se heurtent sur l'index « une boîte par défaut ».

## Sonar log

- Phase 1 (new code) : **aucun constat introduit par task-661**. `PostgresTenantRegistryClient.cs` : new_coverage 100 %, 0 ligne et 0 condition nouvelles non couvertes.
- **Quality Gate ERROR, non imputable à task-661** : `new_violations` = 15, toutes de niveau INFO, toutes dans `tests/mss.mail.integration.tests/Epreuves/`
  (CA1861, SYSLIB1045, CA1822, CA1859, CA1869, CA1826, CA1827), entrées par task-645. Déjà signalées par task-660. Hors périmètre
  (règle 6), non corrigées : à reprendre par une task dédiée.
- Phase 1 : 0 constat corrigé, 0 test ajouté. Phase 2 (dette ancienne) : non jouée, optionnelle.
- Build Release et suites entières sous couverture : verts au premier passage (10 403 joués verts, 20 sautés), machine chargée par plusieurs lots
  en parallèle. Les tests HTML, dont `Sanitize_AParseWithinTheBudget_IsAnalysed` qui rougissait sous couverture à chaque cycle, passent.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | ERROR | hérité de task-645 (15 constats INFO hors diff) |
| New coverage | 96,9 % | 97,0 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 27 | +18 (0 dans le diff) |
| Coverage (projet) | 97,6 % | 97,6 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Timings

*(généré par `tools/timing/report.sh --task task-661 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 53 s | — | — | — | — |
| /develop | ok | 1 h 14 min | 3 (2 min 48 s) | 9 (54 min 58 s) | — | api-mail 3B/9T |
| /review-code | ok | 5 min 29 s | — | — | — | — |
| /sonar | ok | 20 min 45 s | 1 (2 min 10 s) | 10 (56 min 16 s) | 3 (1 min 33 s) | 1 itération(s), api-mail 1B/10T |
| **Total cycle** | | **1 h 41 min** | **4 (4 min 59 s)** | **19 (1 h 51 min)** | **3 (1 min 33 s)** | |
