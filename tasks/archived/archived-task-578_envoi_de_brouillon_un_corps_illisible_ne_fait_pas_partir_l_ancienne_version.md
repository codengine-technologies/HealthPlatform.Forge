# todo-task-578.md — Envoi d'un brouillon : un corps illisible ne fait jamais partir l'ancienne version

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: — (aucune)
**Epic**: E009
**Priorité**: **1** — finding critique, confirmé par Codex et maintenu à la contre-vérification : le médecin reçoit un
succès, son brouillon est supprimé, et le courrier parti est la version précédente (destinataires ou pièces corrigés
en dernier perdus).

> **Origine.** Campagne d'audit de code `audit-2026-12-20-envoi-brouillons`, finding **CODE-042**
> (`Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md`, registre `Docs/audits/code/registre.md`).
> Choisi par l'humain le 2026-12-20, via le coordinateur pilote-forge. Dépôt audité : api-mail au SHA `e31d4d17`.
> Déjà connu : non (nouveau).

## Ce qui est établi

Lu au SHA `e31d4d17` (`git -C Api/Mail show e31d4d17:<chemin>`).

- `src/Api/Controllers/V1/DraftController.cs:146` : `SendDraftAsync(Guid draftId, [FromBody] SaveDraftDto? currentContent, …)`.
  Le corps est facultatif : absent, l'envoi part du brouillon en cache. C'est voulu (commentaire de l'action : « the
  optional body carries the freshest client-side content »).
- Un corps **présent mais illisible** (JSON qui ne se désérialise pas, octets base64 impossibles à décoder) donne aussi
  `currentContent == null` :
  - le filtre automatique de validation est désactivé (`Program.cs:71`, `SuppressModelStateInvalidFilter = true`) ;
  - `RequiredBodyFilter` ignore un paramètre de corps facultatif (choix fixé par le test
    `RequiredBodyFilterTests.InvalidModelStateWithABody_IsLeftToTheAction`) ;
  - l'action ne lit jamais `ModelState`.
- `src/Application/Services/Implementation/DraftService.cs:265` : `if (currentContent != null) { … entry.Payload = currentContent; }`.
  Avec un `null`, la version en cache part telle quelle, puis le brouillon est supprimé et la réponse vaut 200.
- **Clients** :
  - `client-angular`, `mail-compose.component.ts`, `executeSendDraft` : le `PUT` d'enregistrement qui précède l'envoi
    ignore son échec (`catchError(() => of(null))`), puis le `POST …/send` part avec le **même** DTO. Un DTO que le
    serveur ne sait pas lire fait donc échouer le PUT en silence, puis partir l'ancienne version par le POST. Une fois
    le serveur corrigé, le POST rend une erreur, et la branche `error` existante (`failSend`, qui affiche le `detail`
    du serveur depuis task-376, ANG-45) prévient le médecin. Le brouillon reste alors ouvert.
  - `client-mobile`, `mss-api.service.ts:1109` : `sendDraft` poste `currentContent ?? {}`, toujours un objet lisible.
    Il n'est pas touché par ce chemin.

### Pourquoi une task api-mail seule (client Angular non inclus)

Le défaut est côté serveur : il prend un corps qu'il n'a pas su lire pour un corps absent. Corrigé, il rend une erreur
au POST. Angular affiche déjà cette erreur et garde la rédaction ouverte, **sans changer une ligne**. Ignorer l'échec
du PUT reste correct, puisque le POST porte le contenu courant. Le commentaire d'`executeSendDraft` (« si cet
enregistrement échoue, l'envoi part avec le dernier contenu sauvegardé ») décrit mal ce comportement, mais un
commentaire faux ne justifie pas une branche et une PR Azure DevOps de plus. Si l'humain veut aussi qu'Angular bloque
l'envoi quand le PUT échoue, c'est un choix de produit, à rédiger dans une task à part.

## Preuve de l'auditeur (point de départ de la règle 1b)

Test HTTP de Codex, `CorpsIllisible` : il envoie la version B avec des octets impossibles à décoder. Le transport
reçoit la version A, la réponse vaut 200 et le cache est vide. Le harnais complet (`tests/mss.mail.api.tests/AuditEnvoi.cs`,
premier diff du rapport) monte les vrais contrôleurs, les filtres de liaison, le `GlobalExceptionHandler` et les
services métier. Les dépôts, la trace, l'archivage et le transport SMTP y sont simulés.

```csharp
[Fact]
public async Task CorpsIllisible()
{
    var json = """{"subject":"B","attachments":[{"content":"!"}]}""";
    var r = await http.PostAsync(Envoi, new StringContent(json, System.Text.Encoding.UTF8, "application/json"), Ct);
    if (r.IsSuccessStatusCode) Assert.Equal("A", Assert.Single(smtp.Messages).Subject);
    Assert.Equal((400, 0, true), ((int)r.StatusCode, smtp.Messages.Count, Lire() != null));
}
```

Sortie rouge au SHA `e31d4d17` :

```text
  Failed mss.mail.api.tests.AuditEnvoi.CorpsIllisible [1 s]
   Assert.Equal() Failure: Values differ
Expected: Tuple (400, 0, True)
Actual:   Tuple (200, 1, False)
```

Ce test simule le cache de brouillons, qui **porte** le comportement testé (brouillon gardé ou supprimé). Il ne suffit
donc pas seul pour la règle 1b. La preuve est à transposer dans le harnais d'intégration existant :
`tests/mss.mail.integration.tests/UseCases/SendPathsEndToEndTests.cs`, avec le vrai `DraftService`, Redis réel, le
vrai `SmtpService` et le puits GreenMail.

**Contre-vérification (agent `reviewer`)** : *maintenu*. Au SHA, `SendDraftAsync` prend `SaveDraftDto?`.
`RequiredBodyFilter` ignore ce paramètre et l'action ne lit jamais `ModelState` (choix confirmé par
`InvalidModelStateWithABody_IsLeftToTheAction`). Un corps illisible arrive donc à `null` et la version en cache part.
Le cas est atteignable depuis le client Angular, dont `executeSendDraft` ignore l'échec du PUT puis envoie le même DTO.

## Objective

Un corps d'envoi que le serveur ne sait pas lire ne fait **jamais** partir le brouillon en cache. Le médecin reçoit un
refus clair, rien n'est transmis, et son brouillon reste intact. Le corps **absent** garde son sens actuel : envoyer
le brouillon tel qu'il est en cache.

Le remède appartient à `/develop` : où distinguer « absent » de « illisible », et quel code d'erreur typé rendre
(règle 12, `ProblemDetails`, `detail` fixe, sans fragment du corps reçu).

### Hors périmètre

- Les autres findings ouverts sur `DraftService` dans la même campagne (CODE-043, même ligne 265, et CODE-044, CODE-048,
  CODE-049) : non choisis par l'humain.
- Le comportement d'`executeSendDraft` côté Angular (voir plus haut).
- Le `PUT /drafts/{id}` : l'audit ne l'a pas signalé. Si `/develop` constate que l'enregistrement accepte lui aussi un
  corps illisible sans le dire, il l'écrit au `## Develop log` et ouvre une question. Il ne l'élargit pas seul.

## Definition of Done

- [ ] Build passes (0 errors) — api-mail
- [ ] Tests pass (0 failures) — api-mail
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/mail/drafts/{id}/send` avec un corps **illisible** :
      réponse 4xx `application/problem+json` à `detail` fixe, **aucun** message remis à GreenMail, brouillon toujours
      présent dans Redis avec son contenu d'avant. Lu dans la réponse réelle, vu rouge sur le code d'avant
      (règle 1b), au départ du test `CorpsIllisible` de l'audit.
- [ ] Test d'intégration de non-régression pour `POST …/send` **sans corps** : le brouillon en cache part, réponse 200,
      brouillon supprimé (le test existant compte s'il affirme ces trois points ; le citer au `## Develop log`).
- [ ] Test d'intégration pour `POST …/send` avec un corps **lisible** : c'est cette version qui part, pas celle du
      cache (le test existant compte s'il l'affirme ; le citer).
- [ ] Tests unitaires de la branche ajoutée (corps absent, corps illisible, corps lisible).
- [ ] `RequiredBodyFilterTests.InvalidModelStateWithABody_IsLeftToTheAction` : si le remède change le contrat du
      filtre, le test est mis à jour et la raison écrite au `## Develop log`. Il n'est jamais supprimé sans
      remplacement.
- [ ] Erreur rendue par le `GlobalExceptionHandler` (règle 12), sans fragment du corps reçu dans le `detail` ni dans le
      journal.
- [ ] `contract_impact.py check` : aucun impact non adapté. Si un nouveau code d'erreur apparaît, vérifier que weda2 et
      le mobile l'affichent par leur chemin générique, sans adaptation.
- [ ] Prévention (règle d'or 1) : consigne dans `conventions/csharp.md`. Un paramètre de corps **facultatif** distingue
      « absent » de « présent mais illisible ». Un corps illisible ne vaut jamais « absent ». Compteur d'occurrence s'il
      existe déjà une entrée voisine.
- [ ] Registre : la ligne CODE-042 reste `task (task-578)` jusqu'au merge (`/merge` la passe en `corrigé`).
- [ ] Aucune donnée de santé dans les tests ni dans les journaux (adresses `exemple.test`, objets « A » / « B »).

**E2E** : pas de scénario. Aucun parcours médecin ne change. Le défaut n'est pas atteignable par un geste normal
dans les clients actuels : il faut qu'un client envoie un corps que le serveur ne sait pas lire. Le scénario E2E-DRAFT-002 (envoi
après l'enregistrement automatique du brouillon) et le socle (E2E-COMPOSE-001) restent verts.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et weda2 (`cd Client/Angular/front && npm start`).
2. Dans weda2, rédiger un brouillon à soi-même, objet « A », attendre l'enregistrement automatique.
3. Avec un client HTTP authentifié (session de test), poster sur `POST /api/v1/mail/drafts/{id}/send` le corps
   `{"subject":"B","attachments":[{"content":"!"}]}`.
4. Attendu : réponse 4xx `application/problem+json`, aucun courrier reçu, brouillon « A » toujours dans la liste des
   brouillons de weda2.
5. Poster ensuite sans corps : le courrier « A » part, et le brouillon disparaît.
6. Dans weda2, envoyer normalement un brouillon : le courrier part avec le dernier contenu écrit.

Aucune donnée réelle : boîte de test, adresses fictives.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de fiabilité de l'envoi MSSanté
- **Exigences DSR honorées** : non applicable — rétablit l'intégrité du courrier envoyé (le contenu parti est celui que
  le médecin a validé)
- **INS** : non applicable — aucune identité patient manipulée par le correctif
- **Authentification PS** : PSC / e-CPS, inchangé ; l'envoi garde ses contrôles (carte, verdict de l'opérateur)
- **Habilitations** : inchangées — boîte, rôle et verdict de l'opérateur (règle 14) non touchés
- **Interop CI-SIS** : non applicable — corps JSON de l'API, aucun document CDA
- **Tracé PGSSI-S** : inchangé — un envoi refusé avant transmission ne produit pas de trace d'envoi réussi ; la trace
  existante de `DraftSend` (`[TracedInCode]`) garde son auteur réel
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — api-mail et son cache de brouillons
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Notes pour /develop

- **Conflits possibles** : `SendPathsEndToEndTests.cs` est aussi le harnais naturel de task-579 (CODE-045) et de
  task-580 (CODE-047). Ajouter des tests en fin de classe, et fusionner `origin/develop` avant la PR (règle 4). Aucune
  dépendance de code avec ces deux tasks.
- Le `## Develop log` cite la preuve rouge (sortie du test d'intégration sur le code d'avant, ou mutation).

## Branches

> **Pré-flight**
> client-angular  basculé : feat/hpf-task-569-composants-de-la-charte-lot-2-recherche (task-569 en done-) → feature/nova-mss-weda-integration @c77cbb36
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Journal local conservé puis synchronisé par lane.sh claim.

- `api-mail` (pushed) : fix/hpf-task-578-envoi-de-brouillon-un-corps-illisible-ne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-578-envoi-de-brouillon-un-corps-illisible-ne

## Timings

*(généré par `tools/timing/report.sh --task task-578 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 01 s | — | — | — | — |
| /develop | ok | 43 min 05 s | 1 (44 s) | 7 (39 min 36 s) | — | api-mail 1B/7T |
| /review-code | ok | 4 min 07 s | — | — | — | — |
| /sonar | ok | 42 min 04 s | 1 (1 min 32 s) | 5 (38 min 04 s) | 3 (1 min 44 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 0.2 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 6 min 21 s | — | — | — | e2e ×4 (5 min 48 s) |
| /review | ok | 1 min 20 s | — | — | — | — |
| /tech-writer | ok | 1 min 21 s | — | — | — | — |
| **Total cycle** | | **1 h 40 min** | **2 (2 min 16 s)** | **12 (1 h 17 min)** | **3 (1 min 44 s)** | |

Autres commandes mesurées : restore ×1 (7.7 s)

## Develop log

- Dépôt applicatif unique `api-mail`. Aucun changement DTO, SDK, interop, base ou client.
- Serena : indisponible (MCP absent dans Codex), repli git grep.
- frontend-design : sans objet.
- Seul comportement modifié, POST `/api/v1/mail/drafts/{id}/send`. Un filtre propre à l’action précède les diagnostics MVC et lève une `ValidationException` à détail fixe. Le gestionnaire global rend le 400 standard. Le PUT a un corps obligatoire et refuse déjà le DTO nul. Contrat de `RequiredBodyFilter` inchangé.
- Rouge unitaire sur 56088339 après initialisation du contexte MVC de test. `SendDraftBody_OnlyRejectsFailedBinding` attendait une ValidationException et recevait null pour l’état invalide. Les deux états valides passaient.
- Rouge d’intégration sur 56088339. `DraftSendBody_Unreadable_RejectsWithoutDeliveryAndPreservesSavedVersion` a lu deux fois (OK, 1, NotFound) au lieu de (BadRequest, 0, OK), sur JSON tronqué et base64 invalide. POST HTTP réel, différence de livraisons GreenMail puis GET HTTP dans Redis, vraie pile métier. Filtres et 400 automatique alignés sur Program.
- Non-régression `DraftSendBody_AbsentOrReadable_SendsExpectedVersionAndConsumesDraft` vérifie sans corps et avec DTO lisible le 200, le seul nouveau message reçu avec l’objet attendu, puis le 404.
- Mutation de confidentialité. Le harnais initial captait aussi le chemin JSON en Debug dans le désérialiseur MVC. Seuil Microsoft.AspNetCore aligné sur Warning comme Serilog en production. Avec l’ordre +1, le test sur JSON tronqué a bien échoué sur la présence du marqueur dans le Warning de ModelStateDiagnosticsFilter. Ordre rétabli à −1. Les journaux du serveur et des services alimentent AllLogCapture.
- Aucun nouveau code d’erreur. Angular passe le 400 de failSend à sendErrorMessage (serverDetail), mobile de failSendWith à sendErrorMessage (problem.detail). Le renvoi direct ne s’applique qu’au 404.
- Prévention dans conventions/csharp.md, entrée corps-facultatif et compteur du harnais. CODE-042 reste task (task-578).
- Contrats vérifiés par contract_impact.py check

```text
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact
```

- Commit api-mail `c780982f`, refus du contenu illisible avant envoi.
- Compilation Debug sans avertissement ni erreur. Suite complète verte, 9 339 réussis dont 1 675 en intégration, 19 ignorés, 0 échec. Sept cas ajoutés par rapport aux 9 332 réussis du cycle précédent. Mutation rétablie et recompilée avant la suite.
- Passe qualité §Q appliquée directement au diff (outil natif Claude /simplify absent). Réutilisation du serveur et des captures existants, pas de relecture du flux ni de nouvelle dépendance. Neuf contrôles mécaniques C# sans résultat. Aucun nettoyage supplémentaire.
- DoD vérifiée sur les 12 critères, contrôle manuel réservé au HAG. Vert marqué pour api-mail.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mail approved at `c780982fc3f7cbb033fcc7059f8e35d33148a5a8`.
- Relecteur : reviewer indisponible (quota hebdomadaire Claude atteint), repli généraliste indépendant Codex, lecture seule. Serena : indisponible (MCP absent dans Codex), repli git grep.
- ✅ DraftController.cs, DraftControllerTests.cs, SendPathsEndToEndTests.cs. Refus avant diagnostic et avant service. Détail constant, gestionnaire global, accès boîte, auteur et schéma inchangés. Aucun parcours client modifié, catalogue inchangé.
- Règle 1b, POST envoi du brouillon. JSON tronqué ou base64 impossible → DraftSendBody_Unreadable_RejectsWithoutDeliveryAndPreservesSavedVersion → deux rouges (200, 1, 404) au lieu de (400, 0, 200) sur 56088339. Confidentialité → même test rouge avec ordre +1 sur l’avertissement du diagnostic. Absence et contenu lisible → DraftSendBody_AbsentOrReadable_SendsExpectedVersionAndConsumesDraft, non-régression verte. Preuves de /develop réutilisées.
- ⚠️ Suggestion non bloquante, SendPathsEndToEndTests.cs:1012. Une attente bornée renforcerait le contrôle d’une livraison tardive à GreenMail. La lecture immédiate détecte les deux remises sur le code précédent, avec contrôle du statut et du brouillon.
- Aucun bloquant ni arbitrage humain.

```text
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact
```

### Passage 2 (validation finale) — APPROVED

- Diff postérieur à l’approbation vide. Relecture indépendante par le même repli généraliste. Serena : indisponible (MCP absent dans Codex), repli git grep.
- Build + tests : vert de /sonar réutilisé (c780982f). 12/12 critères vérifiés. Preuves de la règle 1b du passage 1 confirmées. Socle vert et E2E-DRAFT-002 vert sur les deux clients, quatre rapports et deux portes contrôlés, catalogue inchangé. Recette manuelle au HAG.
- Aucun bloquant. Contrats revérifiés en validation finale.

```text
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact
```

## Sonar log

- Phase 1 verte au premier scan, aucun nouveau défaut ou point sensible à revoir. Aucune correction ni test ajouté à cette étape.
- Phase 2 facultative non jouée, dette antérieure hors périmètre inchangée (24 constats).
- Release, 25 avertissements hors diff, 0 erreur. 9 339 tests réussis, 19 ignorés, 0 échec. Les cinq rapports OpenCover ont été importés malgré l’avertissement VSTest sur le répertoire temporaire. SonarQube 26.12 attend `project` pour la recherche de points sensibles.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 98,0 % | 98,2 % | +0,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Lint log

- skipped — no angular change

## Lint mobile log

- skipped — no mobile change

## E2E log

Socle + 0 scénarios créés — aucune modification du catalogue.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail | ✅ jouée avec Angular | 1 vert | 144,946 s |
| angular | api-mail | ✅ jouée avec mobile | 2 verts | 142,304 s |

- Montage commun mobile 93,711 s, suite 35,871 s, parité 0,350 s, démontage 2,107 s. Angular attend le backend 94,105 s, suite 47,469 s, parité 0,611 s.
- Catalogue api-mail c780982f, mobile cf4ec4d8, Angular avancé à 40d21121. Les deux rapports et les périmètres concordent avec scope.txt. Aucune réutilisation.
- Aucun test instable, aucune quarantaine, aucune divergence ouverte sur ce périmètre. Aucun écran modifié.
- Contrôle complémentaire demandé par la fiche, hors sélection automatique. Second montage par lane_cache.play_both, socle et E2E-DRAFT-002 v1 existant. Porte verte et parité conforme, 2 tests mobiles et 3 Angular réussis dont l’envoi après sauvegarde automatique sur les deux clients. Aucun scénario ajouté.
- Démontage complet. Alerte transitoire sur 5052, 3993, 3465 et 3143 après le complément. Deux vérifications avec ss et Docker confirment les six ports libres et aucun conteneur e2e résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/426 — mergée

## Merged

- **Date** : 2026-12-21, `/merge task-578 --i-tested` (validation humaine attestée).
- **api-mail** : PR #426 squash-mergée sur `develop` → `a56cb7ef`. Label `awaiting-human-merge` retiré, branche distante supprimée (pas de branche locale sur le poste).
- **Garde-fous** : nuit e2e du 2026-12-21 verte ; CI de la PR verte ; `mergeStateStatus=CLEAN` ; aucune revue en attente.
- **CI `develop`** : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50825235016 — in_progress  build=success,publish=.
- **Staging** : aucune branche staging sur api-mail.
