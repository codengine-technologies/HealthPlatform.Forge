# todo-task-583.md — Audit : une double panne ne perd plus la trace d'un acte accepté

**Repos**: api-mail
**Reprises**: 1
**Couloir**: forge-4
**Dependencies**: — (aucune) ; indépendante de task-578, task-579, task-580 et task-582 (voir « Conflits avec les tasks
ouvertes »)
**Epic**: E020
**Priorité**: **1** — finding critique, confirmé par Codex et maintenu à la contre-vérification. Le médecin reçoit le
succès de son acte, mais le journal d'imputabilité perd définitivement la preuve de l'acte et de son auteur. Seule une
alerte technique le signale. C'est contraire à CLAUDE.md règle 14 (« tout acte est imputé à son auteur réel ») et à
l'exigence d'exhaustivité du journal PGSSI-S (task-292 : « aucune trace n'est perdue »).

> **Origine.** Campagne d'audit de code `audit-2026-12-20-boite-partagee`, finding **CODE-058**
> (`Docs/audits/code/audit-2026-12-20-boite-partagee/rapport.md`, registre `Docs/audits/code/registre.md`).
> Choisi par l'humain le 2026-12-20, via le coordinateur pilote-forge. Dépôt audité : api-mail au SHA `e31d4d17`.
> Déjà connu : non (nouveau). L'auditeur le distingue de **CODE-007** (courrier renvoyé quand la trace sature, corrigé
> par task-473).

## Ce qui est établi

Lu au SHA `e31d4d17` (`git -C Api/Mail show e31d4d17:<chemin>`).

- **Côté appelant**, `src/Application/Services/Implementation/AuditService.cs:167-174` (`Enqueue`) : une écriture dans le
  canal (`TryWrite`) suffit pour que l'acte soit rendu réussi au médecin. La trace n'est pas encore persistée.
- **Côté consommateur**, `src/Application/Services/Implementation/AuditBackgroundService.cs` :
  - `PersistOrSplitAsync` (l. 320-345) : un échec **du moment** du journal commun (délai dépassé, base injoignable)
    renvoie le lot entier à `ParkAllAsync`, donc trace par trace à `ParkFailedTraceAsync`. Aucun nouvel essai en
    mémoire.
  - `ParkFailedTraceAsync` (l. 209-231) : si le tampon Redis refuse (`ForceSpillAsync` rend `false`, ou lève),
    la trace est comptée perdue (`AuditMetrics.TracesDropped`), un journal `Critical` « it is LOST » est écrit, et la
    méthode rend la main. **La trace n'existe plus nulle part.**
- **Asymétrie** : côté appelant, `AuditService.Park` (l. 215-232) garde en mémoire la trace que Redis refuse (écriture
  en attente sur le canal, « never discarded »). Côté consommateur, la même situation la jette.
- **Limite assumée par task-472**, commentaire de `ParkFailedTraceAsync` (l. 199-207) : « La seule perte restante est
  un tampon lui-même injoignable : comptée et journalisée en critique. » La quarantaine de task-472 traite les refus de
  **contenu** (classes SQL 22 et 23), pas cette panne de stockage.
- Le défaut ne dépend pas de l'acte : toute action tracée par `AuditService.Trace` est exposée. L'auditeur l'a montré
  sur le changement des seuils d'ancienneté d'une boîte : `PUT api/v1/account/mailboxes/current/aging-thresholds`
  (`MailboxAgingThresholdsController`, `[TracedInCode(MailboxAgingThresholdsChanged)]`, trace posée par
  `MailboxAgingThresholdsService.SetAsync`, l. 51).
- Lecture du journal : `GET api/v1/audit/traces` (`AuditController.cs:38`).
- Harnais d'intégration existants : `tests/mss.mail.integration.tests/Services/AuditSpillIntegrationTests.cs` (tampon
  Redis de bout en bout), `tests/mss.mail.integration.tests/Harness/AuditSaturation.cs` (journal saturé d'une seule
  boîte, task-473, Redis seul simulé), `tests/mss.mail.integration.tests/Api/AuditImputationIntegrationTests*.cs`
  (imputation, task-472).

### Régression, cas oublié ou nouveau chemin ? — **limite assumée** de task-472, désormais refusée

Ce n'est pas une régression : task-472 a nommé cette perte et l'a laissée, comptée et alertée. L'humain a choisi le
20/12/2026 d'en faire une task. Une trace n'est pas moins importante que l'acte qu'elle prouve : c'est déjà le principe
de task-292 côté appelant. task-583 l'étend au consommateur.

## Preuve de l'auditeur (point de départ de la règle 1b)

Test unitaire de Codex (`AuditBackgroundServiceFallbackTests.CampagneBoite_ActeAccepte_DoublePanne_NePerdPasLaTrace`,
diff complet dans le rapport et dans `Docs/audits/code/audit-2026-12-20-boite-partagee/tests-api-mail.diff`). Résumé,
sans le reproduire tel quel (le diff porte une adresse de messagerie fictive, que cette fiche ne recopie pas) :

1. Un vrai `AuditService` et le vrai `MailboxAgingThresholdsService`, au-dessus d'un dépôt de seuils simulé.
2. Le puits du journal commun lève `TimeoutException`, et `ForceSpillAsync` du tampon rend `false`.
3. `SetAsync` rend le succès **avant** le démarrage du consommateur.
4. Le vrai `AuditBackgroundService` tourne. Le test vérifie que le tampon a été sollicité, puis qu'aucun journal
   `Critical` ne déclare la trace « LOST ».

Commande : `dotnet build tests/mss.mail.application.tests --no-restore -m:1 -v:q && dotnet test
tests/mss.mail.application.tests --no-restore --no-build --filter FullyQualifiedName~CampagneBoite`

Sortie rouge au SHA `e31d4d17` :

```text
  Failed mss.mail.application.tests.Services.Audit.AuditBackgroundServiceFallbackTests.CampagneBoite_ActeAccepte_DoublePanne_NePerdPasLaTrace [949 ms]
  Error Message:
   La modification a réussi mais le journal déclare sa trace perdue.
```

Ce test unitaire reste un point de départ. Il prouve la déclaration de perte, pas la **présence** de la trace après
reprise. La règle 1b exige la preuve par la **vraie pile** : la route HTTP de l'acte, le vrai `AuditService`, le vrai
consommateur et le **vrai journal PostgreSQL** de la fixture. Seules les **pannes** sont injectées, et elles sont
temporaires : le tampon Redis refuse, et le journal commun échoue un temps. Elles ne remplacent jamais la couche
modifiée. La trace se lit ensuite dans la **réponse réelle** de `GET api/v1/audit/traces`. `/develop` dit au
`## Develop log` comment chaque panne est injectée.

**Prévention proposée par l'auditeur** : « Vérifier qu'après une double panne chaque acte accepté reste récupérable et
apparaît une seule fois après reprise. »

**Contre-vérification (agent `reviewer`)** : *maintenu*. « Côté consommateur, un échec transitoire du puits renvoie le
lot à `ForceSpillAsync` sans nouvel essai en mémoire : si Redis est injoignable, la trace d'un acte déjà accepté est
perdue, alors que `AuditService.Park` garde en mémoire la trace que Redis refuse. Le test est réaliste (délai dépassé du
puits, retour faux de `ForceSpillAsync`, comme le vrai magasin quand Redis est injoignable). »

## Objective

Une trace d'audit **acceptée** (l'acte a été rendu réussi au médecin) n'est **jamais jetée** par le consommateur, même
quand le journal commun et le tampon Redis sont en panne en même temps. Elle reste récupérable. Elle est persistée
**une seule fois** dès qu'un des deux stockages revient, avec son auteur réel, son rôle, sa boîte, son instant et son
action d'origine.

Le remède appartient à `/develop` : garde en mémoire bornée et rejeu, contre-pression, ou autre. Deux contraintes
s'imposent :

- **pas de perte silencieuse ni comptée** : la seule issue admise pour une trace acceptée est sa persistance, au
  journal ou en quarantaine (refus de contenu, task-472). Si une borne mémoire est atteinte, le choix entre refuser les
  **actes suivants** (comme `AuditService` côté appelant, task-292) et une autre issue est une décision humaine.
  `/develop` ouvre alors une question avant de trancher ;
- **pas de doublon** : une trace rejouée après reprise n'apparaît qu'une fois au journal (identifiant de trace).

Le choix et sa raison vont au `## Develop log`. Le commentaire de `ParkFailedTraceAsync` (« la seule perte restante… »)
est corrigé pour dire le nouveau contrat.

### Hors périmètre

- **Arrêt du processus** pendant la double panne (traces en mémoire perdues au redémarrage) : à **décrire** au
  `## Develop log` (ce qui est perdu, ce qui ne l'est pas), sans l'élargir ici. S'il faut une persistance locale, c'est
  une question à l'humain.
- **CODE-066** (même campagne : une panne du tampon d'audit inscrit l'adresse de la boîte dans les journaux techniques,
  `RedisAuditSpillStore.cs:105`) : non choisi, reste ouvert au registre. Si `/develop` touche les mêmes lignes de
  journal, il n'y ajoute aucune adresse, et il le note.
- Les autres findings de la campagne : non choisis par l'humain, ils restent ouverts au registre.

## Definition of Done

- [ ] Build passes (0 errors) — api-mail
- [ ] Tests pass (0 failures) — api-mail
- [ ] Test d'intégration de bout en bout pour `PUT api/v1/account/mailboxes/current/aging-thresholds` (vraie pile, vrai
      journal PostgreSQL ; pannes injectées sur le journal commun et sur le tampon Redis, temporaires). L'acte répond
      200 pendant la double panne. Après le retour du journal, `GET api/v1/audit/traces` rend **exactement une** trace
      `MailboxAgingThresholdsChanged` de cet acte, avec l'auteur réel (RPPS, nom PSC), le rôle, la boîte et les anciennes
      et nouvelles valeurs. Aucun journal `Critical` « LOST ». Vu rouge sur le code d'avant (règle 1b), au départ du test
      `CampagneBoite_ActeAccepte_DoublePanne_NePerdPasLaTrace` de l'audit.
- [ ] Même harnais, reprise par le **tampon** : Redis revient avant le journal. La trace est garée puis persistée une
      seule fois. Vu rouge si elle est perdue ou dupliquée.
- [ ] Imputation (règle 14, deux personnes sur la même boîte) : deux personnes rattachées à la même boîte font chacune
      un acte tracé pendant la double panne. Après reprise, chaque trace porte **son** auteur réel, sans échange entre
      elles, et l'une des deux personnes lit les deux traces au journal de la boîte.
- [ ] Refus de contenu pendant la panne Redis (task-472) : la trace fautive va en quarantaine et ses voisines sont
      persistées. Non-régression, le test existant suffit s'il couvre ce cas, sinon il est ajouté.
- [ ] Si une borne mémoire est introduite : un test l'atteint et affirme l'issue décidée par l'humain (question
      préalable, voir l'Objective).
- [ ] Tests unitaires du consommateur : chaque issue de `ParkFailedTraceAsync` (tampon accepte, refuse, lève) et du
      rejeu (pas de doublon).
- [ ] Prévention (règle d'or 1) :
  - [ ] Un **garde exécutable** : aucun chemin du consommateur ne peut finir sur « trace perdue » pour une trace
        acceptée. Le compteur `TracesDropped` et le journal « LOST » disparaissent, ou deviennent inatteignables, avec un
        test qui le prouve. `/develop` choisit la forme et la prouve rouge sur le code d'avant.
  - [ ] `conventions/csharp.md` : consigne « une trace d'audit acceptée a les mêmes garanties dans le consommateur que
        chez l'appelant : jamais jetée, persistée une fois », avec CODE-058 en exemple.
  - [ ] Le harnais d'intégration du journal (`AuditSaturation.cs` ou un voisin) sait injecter la double panne, pour que
        les tasks suivantes la rejouent sans la reconstruire.
- [ ] Registre : la ligne CODE-058 reste `task (task-583)` jusqu'au merge.
- [ ] Aucune donnée de santé, ni réelle ni réaliste, dans les tests. Identités et adresses fictives des harnais
      existants.

**E2E** : pas de scénario. Aucun parcours médecin ne change : l'acte répond comme avant, et le journal d'audit affiché
reste le même. Le socle reste vert.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), Seq et weda2, sur le poste, avec une boîte de test.
2. Arrêter le conteneur Redis, puis rendre la base du journal commun injoignable (arrêt du conteneur PostgreSQL du
   journal, ou coupure par le proxy de panne du banc, selon le montage du poste).
3. Dans weda2, changer les seuils d'ancienneté de la boîte. Attendu : l'enregistrement réussit, comme avant.
4. Attendu dans Seq : aucune ligne « LOST ». Les pannes sont signalées en avertissement.
5. Relancer la base du journal (Redis toujours arrêté), attendre le prochain cycle du consommateur.
6. Ouvrir le journal d'audit de la boîte. Attendu : **une** trace du changement de seuils, au nom de la personne réelle.
7. Relancer Redis. Attendu : pas de seconde trace.

Aucune donnée réelle : boîte et identités de test.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de conformité du journal d'imputabilité
- **Exigences DSR honorées** : non applicable en tant qu'exigence DSR. Exigences PGSSI-S de journalisation (exhaustivité
  et intégrité des traces, imputabilité de chaque acte)
- **INS** : non applicable — aucun patient manipulé par la task (la trace peut porter un acte sur un patient, sans
  changement de contenu)
- **Authentification PS** : PSC / e-CPS, inchangé
- **Habilitations** : inchangées (règle 14 non touchée sur l'accès)
- **Interop CI-SIS** : non applicable — aucun échange de document
- **Tracé PGSSI-S** : c'est l'objet de la task. Chaque acte rendu réussi a sa trace au journal commun, une fois, avec
  son auteur réel (RPPS, nom PSC), son rôle, sa boîte, son instant, son action et son objet, même après une double panne.
  Famille `HealthDataAccess`, conservation 3 653 jours, lisible par toute personne rattachée à la boîte. Les pannes
  restent visibles de l'exploitation (métriques, avertissements), sans donnée de santé ni adresse dans les journaux
  techniques
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — api-mail, journal d'audit PostgreSQL, tampon Redis
- **AIPD / impact RGPD** : inchangé — le traitement de journalisation est le même. Une garde en mémoire des traces, si
  elle est retenue, reste dans le périmètre HDS du processus api-mail

## Conflits avec les tasks ouvertes — ordre conseillé

- **task-578, task-579, task-580** (CODE-042, 045, 047) : elles touchent `DraftController`, `DraftService`,
  `SmtpService`, `MdnService` et les tests `SendPathsEndToEndTests.cs` et `AuditEnvoi.cs`. task-583 touche
  `AuditBackgroundService`, peut-être `AuditService` et `RedisAuditSpillStore`, et les harnais d'audit
  (`AuditSaturation.cs`, `AuditSpillIntegrationTests.cs`). **Aucun fichier de code en commun**. task-580 et task-583
  changent toutes deux des journaux techniques, mais sur des fichiers distincts : parallèle possible.
- **task-582** (CODE-057) : aucun fichier en commun, parallèle possible.
- Seul point commun possible : `conventions/csharp.md` (plan de contrôle, fusion ordinaire).

## Branches

> **Pré-flight** — client-angular  basculé : feat/hpf-task-572-composants-de-la-charte-lot-5-fiche (task-572 en done-) → feature/nova-mss-weda-integration @c77cbb36
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> La réservation a ensuite fusionné les mesures et synchronisé le plan de contrôle.

- `api-mail` (pushed) : fix/hpf-task-583-audit-une-double-panne-ne-perd-plus-la — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-583-audit-une-double-panne-ne-perd-plus-la

## Timings

*(généré par `tools/timing/report.sh --task task-583 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 16 s | 1 (51 s) | — | — | api-mail 1B/0T |
| /develop | ok | 37 min 41 s | 4 (4 min 24 s) | 9 (1 h 09 min) | — | api-mail 4B/9T, reprise 1, preuve HTTP B1 |
| /review-code | ok | 49 s | — | — | — | — |
| /sonar | ok | 1 h 46 min | 4 (4 min 25 s) | 13 (1 h 37 min) | 6 (3 min 33 s) | 1 itération(s), api-mail 4B/13T |
| /lint-angular | skipped | 1.4 s | — | — | — | no angular change |
| /lint-mobile | skipped | 0.2 s | — | — | — | no mobile change |
| /e2e | ok | 3 min 10 s | — | — | — | e2e ×2 (2 min 35 s) |
| /review | ok | 1 min 25 s | — | — | — | — |
| /tech-writer | ok | 1 min 21 s | — | — | — | — |
| **Total cycle** | | **2 h 33 min** | **9 (9 min 41 s)** | **22 (2 h 46 min)** | **6 (3 min 33 s)** | |

Autres commandes mesurées : restore ×1 (6.7 s)

## Develop log

### Arrêt pour arbitrage — étape 4

- api-mail, branche poussée à 56088339. Aucun changement de production, de DTO ou de contrat. Tests locaux non commités sur forge-4. Voir `questions/task-583.md` pour la saturation.
- Serena : indisponible (serveur MCP absent), repli git grep. frontend-design : sans objet.
- Test unitaire `DoubleFailure_RetriesOnlyTheUnparkedTrace_WhenRedisRefusesOrThrows` rouge dans les deux cas sur le code initial. Aucune réécriture de la trace refusée ou en exception. Le test vérifie aussi que sa voisine déjà garée ne repart pas.
- Règle 1b, `DoubleFailure_EachAcceptedChangeIsReadOnceByTheHolder` rouge dans les deux ordres de reprise. Deux PUT des seuils sur une même boîte par deux auteurs, tous deux 200. Écriture refusée au vrai puits PostgreSQL par retrait temporaire du droit INSERT du rôle du journal. Le harnais refuse la première mise au tampon de chaque trace, puis ouvre soit le journal, soit le vrai Redis de la fixture avec réouverture du journal au rejeu. Droit restauré en finally. Deux identifiants refusés, GET audit réussi, zéro changement lu sur deux attendus à la ligne 45. La perte empêche encore de tester les assertions suivantes.
- 11 tests AuditServiceOverflowTests et AuditServiceParkingCoverageTests verts sur le comportement existant. ABatchOfTenTraces vert avec quarantaine PostgreSQL et tampon nul. CODE-058 reste task (task-583).
- L’arrêt du processus peut perdre les traces du lot, du canal et des écritures en attente non persistées. Les lignes déjà écrites dans PostgreSQL restent acquises. Les traces encore dans Redis dépendent de sa conservation. Pas de stockage local ajouté.
- À reprendre après décision : production, garde de non-perte, saturation, convention C#, validation complète et suite de la chaîne. Aucun marqueur vert.

### Suite de l’étape 4 après arbitrage A du 20/12/2026

- api-mail, commit 3534037a poussé. Aucun DTO, SDK, interop ni parcours client modifié. frontend-design : sans objet. Serena : indisponible (MCP absent), repli git grep.
- Le lecteur conserve les seules traces sans confirmation dans le lot courant et attend une seconde entre essais. Chaque tentative ouvre une nouvelle portée. Pas de retour bloquant dans son propre canal. Même instance, identité, auteur, instant et objet. La clé (id, timestamp) et ON CONFLICT DO NOTHING rendent le rejeu idempotent. Aucun changement de RedisAuditSpillStore ni de ses journaux (CODE-066 hors périmètre).
- Décision A appliquée. En cas de panne prolongée, le canal existant se remplit. Le délai de contre-pression et le risque de 503 après effet métier restent ceux de task-292. Les écritures en attente des appels refusés peuvent s’accumuler. Le consommateur réessaie y compris au dernier drain tant que le processus vit. Les limites en cas de redémarrage restent celles décrites ci-dessus.
- Règle 1b : PUT des seuils → GET du journal, DoubleFailure_EachAcceptedChangeIsReadOnceByTheHolder passe dans les deux ordres après le rouge initial. Deux personnes, deux réponses 200, deux traces avec auteur, rôle, boîte et valeurs avant/après, aucune alerte critique. Tampon réel au retour de Redis. ABatchOfTenTraces couvre la quarantaine sans Redis.
- DoubleFailure_RetriesOnlyTheUnparkedTrace_WhenRedisRefusesOrThrows au vert dans les deux cas après rouge. DoubleFailure_FullChannelRefusesTheNextCall_AndTheDrainLosesNothing rouge sur 56088339 (aucun refus), vert avec le vrai producteur et consommateur sur un canal d’une place. Refus typé du troisième appel, trois traces écrites dans l’ordre et compteur de pertes à zéro. Le test de mutualisation configure maintenant explicitement le succès de la mise au tampon qu’il attend.
- Build 0 erreur, suite complète 9 336 réussis, 19 ignorés, 0 échec. Marqueur vert develop 3534037a. Passe qualité manuelle (outil natif /simplify absent), réutilisation du drain, dichotomie et harnais existants, contrôles mécaniques §Q sans résultat, aucun nettoyage supplémentaire. DoD vérifiable couverte, convention double-panne-audit et registre CODE-058 contrôlés. Recette manuelle au HAG.
- Contrats vérifiés avant revue.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Reprise 1 après /review

- B1. Test HTTP DoubleFailure_WhenTheChannelFills_TheThirdPutReturns503AfterWriting_AndAllThreeTracesSurvive avec canal d’une place et consommateur actif. PostgreSQL refuse les écritures et le tampon échoue. Rouge par mutation du seul AuditBackgroundService.cs à sa version 56088339, troisième PUT 200 au lieu de 503. Restauration vérifiée et recompilation. Vert sur les trois cas HTTP, dont le 503 application/problem+json avec status 503, seuil relu et trois changements distincts lus avec auteur et valeurs.
- Commit api-mail 0074ee6e poussé. Build 0 erreur, 9 337 tests réussis, 19 ignorés, 0 échec. Marqueur vert develop. Passe qualité manuelle et contrôles §Q sans changement. Les autres appelants gardent le canal non borné du harnais. Convention double-panne-audit complétée.
- Serena : indisponible (MCP absent), repli git grep. frontend-design : sans objet. Aucun impact sur les trois consommateurs, mêmes avertissements.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : reviewer indisponible (type Claude absent dans Codex), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
Six fichiers relus à 3534037a. Rejeu sélectif, identité conservée, idempotence SQL, quarantaine, imputation et absence de perte comptée validés. Règle 1b : deux PUT et GET du journal testés sur les deux reprises, rouges à zéro trace sur deux. Aucun parcours modifié. Contrats :

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

#### À corriger par la reprise

- B1. Prouver la saturation aussi en HTTP. Canal d’une place, consommateur réel actif, troisième PUT refusé en 503 application/problem+json après écriture, valeur relue et trois traces uniques après reprise. Rouge sur code initial ou mutation.

#### Arbitrage humain

Aucun. La décision A s’applique.

### Passage 2 (revue anticipée) — APPROVED

- api-mail approved at `0074ee6ed153be884d77a3a8cdac035edd78085f`. Six fichiers, zéro bloquant. Relecteur : reviewer indisponible (type Claude absent dans Codex), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- B1 corrigé sans récidive. Diff de reprise lu en premier, réglages inchangés des autres appelants. Canal partagé d’une place et vrai consommateur pendant les appels. Règle 1b : DoubleFailure_WhenTheChannelFills… rouge par mutation (200 au lieu de 503), puis refus en ProblemDetails, valeur malgré le refus et trois traces distinctes. DoubleFailure_EachAcceptedChange… rouge à zéro trace sur deux, puis deux auteurs et deux traces dans les deux ordres de retour. ABatchOfTenTraces… couvre la quarantaine sans Redis.
- Rejeu sélectif et idempotence SQL validés, aucune modification de contrat ni de parcours. Pas de migration. Contrats :

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Passage 3 (revue finale) — APPROVED

- api-mail approved at `f4d0f586de37203c4c372f284b4dc9f8bfb0e9ea`. Six fichiers relus au total, dont deux tests modifiés depuis 0074ee6e. Zéro suggestion, zéro bloquant, aucun arbitrage ouvert. Relecteur : reviewer indisponible (type Claude absent dans Codex), repli généraliste indépendant. Serena : indisponible (MCP absent), repli git grep.
- Build + tests : vert de /sonar réutilisé (f4d0f586). DoD vérifiée, preuve rouge du passage précédent réutilisée. Les pannes de création et de résolution du journal conduisent à une seule mise au tampon. La portée créée est libérée. L’unique appelant de ClearAsync attend toujours la suppression. Aucun changement de production depuis la revue anticipée.
- B1 sans récidive. Le troisième PUT à saturation renvoie 503 après écriture, puis le journal rend les trois traces distinctes. Les tests du double incident couvrent les deux ordres de retour et les deux auteurs, le refus de contenu et le rejeu sélectif. La garde de non-perte et la convention C# sont en place. CODE-058 reste task (task-583) jusqu’à la fusion humaine.
- Socle joué sur les deux clients et parité verte. Catalogue et parcours inchangés. Aucun changement de contrat, de migration ou d’accès aux bases des boîtes. Recette manuelle à réaliser avant fusion.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,9 %. Analyse initiale de la branche à 96,8 %, bloquée par CA1859. Une itération de correction, zéro anomalie nouvelle et zéro hotspot à examiner.
- Phase 1 — Issues fixées : 1 (0 bug, 0 vulnérabilité, 1 code smell CA1859 dans le harnais, 0 hotspot).
- Phase 1 — Tests ajoutés : 2 cas de panne à la création de la portée d’injection et à la résolution du journal.
- Phase 2 (legacy) : 0 / 5, facultative, dette antérieure laissée hors du correctif après deux collectes complètes.
- Phase 2 — Issues fixées : 0. Issues restantes : 24.
- Build / tests : ✓ Release, 9 339 réussis et 19 ignorés. Recollecte OpenCover des cinq projets au SHA f4d0f586, 9 335 réussis et 23 ignorés dont quatre PgBouncer passés hors collecte en Release.
- La période Sonar depuis la version précédente couvre plusieurs tâches. Le nombre de lignes nouvelles mesurées passe de 3 295 à 14 391, le delta ne mesure donc pas cette task seule.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 98,2 % | 96,9 % | −1,3 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,3 % | 0,2 % | −0,1 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

Hors socle, E2E-COMPOSE-002 reste en quarantaine sur Angular depuis 73 jours. La task-350 est archivée. Le retrait revient à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail modifié | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 153,7 s |
| angular | api-mail modifié | ✅ jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 151,5 s |

- Mobile cf4ec4d8, montage 89,3 s, suite 42,1 s, parité 0,7 s, attente Angular 19,5 s, démontage commun 1,7 s.
- Angular 40d21121, attente du backend 90,1 s, suite 60,7 s et parité 0,6 s.
- Commande commune 154,4 s pour une médiane des dix précédentes de 150,7 s.
- Catalogue Api/Mail/e2e/scenarios.yml de la branche de task-583 à f4d0f586. Aucun écran modifié, aucun scénario ajouté ou monté de version.
- Aucune divergence sur le socle. Hors socle, divergences mobiles E2E-SEARCH-001/004/005/006/007/009 pour task-450 et E2E-SEARCH-008/010/012 pour task-451, fiches absentes.
- Démontage complet, ports libres et aucun conteneur E2E résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/428
