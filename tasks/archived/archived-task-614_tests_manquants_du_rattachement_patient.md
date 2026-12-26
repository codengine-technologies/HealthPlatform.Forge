# task-614 — Tests manquants du rattachement patient

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: task-613
**Epic**: E009
**Type**: chore

> Demande humaine du 2026-12-25. Section « Tests à ajouter » de l'épreuve « rattachement d'un document au bon patient » :
> `Docs/audits/epreuves/2026-12-24-rattachement-patient/rapport.md`.

## Constat

L'application se comporte bien dans les trois cas ci-dessous, mais **aucun test ne le vérifie** : une modification future
pourrait casser ces comportements sans que rien ne rougisse. Joué sur api-mail `c878088b` : chaque défaut a été introduit
dans une copie, et les suites `application`, `infrastructure`, `api` et `integration` sont restées vertes. Relu le
2026-12-25 sur la branche de task-612 : le code et les trous sont toujours là.

| Défaut introduit | Code | Effet si le code casse |
|---|---|---|
| **S10** : le message d'un patient remplace l'adresse déjà connue de sa fiche, ou ne complète plus une adresse absente | `MailRepository`, `else if (string.IsNullOrEmpty(patient.Email))` | la fiche perd l'adresse connue du patient |
| **R6** : un document à l'INS refusée n'est plus compté « à intégrer » quand le message est lu seul | `MailRepository.PopulateMailContentAsync` | voir ci-dessous |
| **S1** : une clé d'INS faite d'un chiffre et d'une lettre passe le premier contrôle | `PatientIdentityCheck.HasValidControlKey` | une erreur technique au lieu d'un refus |

**Portée de R6, précisée le 2026-12-25.** Le compteur est calculé à deux endroits. Celui des listes et de la lecture
courante est déjà testé. Celui du message lu seul n'atteint l'écran que par un chemin : quand une nouvelle version d'un
document ou une demande de suppression arrive, le message **d'origine** est renvoyé aux écrans ouverts par l'événement
`EmailsEnriched`. Un compteur faux y effacerait la pastille « à rattacher » de ce message, jusqu'au rechargement.

## Objectif

Les trois comportements actuels sont gardés par des tests permanents. **Aucun code de production ne change.**

## Règles vérifiées

1. Le message d'un patient complète l'adresse absente de sa fiche. Il ne remplace jamais une adresse déjà connue.
2. Un document qui n'est dans aucune fiche est compté « à intégrer », qu'il porte ou non une INS, et quel que soit le chemin
   de lecture du message.
3. Une INS dont la clé n'est pas faite de deux chiffres est refusée, sans erreur.

**Hors périmètre** : réunir les deux calculs du compteur ; les 42 autres erreurs de Stryker non rejouées contre les tests
d'intégration ; les tests de propriété, portés par task-612 et task-613.

## Definition of Done

- [x] S1, test unitaire : deux cas ajoutés à `PatientIdentityCheckTests.HasValidControlKey_AWrongKeyOrShape_IsFalse`
      (`18504751234561A` et `1850475123456A1`)
- [x] R6, test de dépôt : `GetMailAsync` d'un message dont le document porte une INS refusée et n'a pas de fiche rend
      `PendingIntegrationsCount` = 1
- [x] R6, test d'intégration de bout en bout : un document à l'INS refusée est reçu, puis sa nouvelle version ;
      l'événement `EmailsEnriched` du message d'origine porte `PendingIntegrationsCount` = 1. Cas contraire : document d'origine
      rangé dans une fiche → 0
- [x] S10, test d'intégration de bout en bout : le message d'un patient arrive ; l'adresse lue par la route patient est
      l'adresse déjà connue si la fiche en avait une, celle du message si la fiche n'en avait pas (chaîne vide et valeur nulle)
- [x] Chaque test **vu rouge** en introduisant le défaut correspondant, puis le code restauré ; preuve au `## Develop log`.
      Les défauts S1 et S10 sont ceux du tableau ; R6 : ne compter que les documents sans fiche **et sans INS**
- [x] `git diff` sur `src/` vide. Si un test révèle un vrai défaut : ne pas le corriger ici, écrire `questions/task-614.md`
- [x] Données fictives, aucune INS réelle, aucun nouveau paquet
- [x] Build et suite complète d'api-mail verts

## Manual Test Plan

Aucun écran ne change : la validation se fait sur les tests.

1. Dans `Api/Mail`, lancer `dotnet test HealthPlatform.Api.Mail.sln` : tout est vert.
2. Dans la PR, vérifier que seuls des fichiers sous `tests/` sont modifiés.
3. Lire au `## Develop log` la preuve rouge de chacun des trois défauts.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (réception des documents et messages de patients)
- **Vague Ségur** : V2 — intégration des documents au dossier patient, comportement inchangé
- **Exigences DSR honorées** : non applicable — aucun comportement nouveau, tests seulement
- **INS** : contrôle de la clé vérifié ; INS de test fictives
- **Authentification PS** : non applicable — inchangée
- **Habilitations** : non applicable — inchangées (règle 14)
- **Interop CI-SIS** : CDA R2 en lecture, inchangé
- **Tracé PGSSI-S** : non applicable — aucun acte nouveau
- **Consentement patient** : non applicable — aucun envoi
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — données de test fictives
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Notes pour la chaîne

- Point de départ : `Docs/audits/epreuves/2026-12-24-rattachement-patient/RattachementTestsAjoutes.cs.txt`. Ces tests jouent
  sur une base en mémoire : ils ne remplacent pas les tests d'intégration demandés.
- task-613 change le code du message de patient, juste à côté de S10 : d'où la dépendance.
- Pas de scénario e2e : aucun parcours n'est créé ni modifié.

## Branches
> **Pré-flight** : bascule de `api-mail`, `client-mobile`, `dtos-mss` fix/hpf-task-613-patient-connu-par-son-message-nom-entier (task-613 en done-) → develop @229d86c6, @647253e7, @db403b16 ;
> `client-angular` même branche (task-613 en done-) → feature/nova-mss-weda-integration @f9d14b31.

- `api-mail` (pushed) : chore/hpf-task-614-tests-manquants-du-rattachement-patient — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-614-tests-manquants-du-rattachement-patient

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Timings

*(généré par `tools/timing/report.sh --task task-614 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| /develop | ok | 47 min 16 s | 2 (1 min 38 s) | 16 (42 min 38 s) | — | api-mail 2B/16T |
| /review-code | ok | 5 min 38 s | 1 (35 s) | 3 (3 min 15 s) | — | api-mail 1B/3T |
| /sonar | ok | 17 min 55 s | 1 (45 s) | 8 (40 min 39 s) | 2 (1 min 10 s) | 1 itération(s), api-mail 1B/8T |
| /mutation | skipped | 0.6 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 34 s | — | — | — | e2e ×2 (2 min 19 s) |
| /review | ok | 19 s | — | — | — | — |
| /tech-writer | ok | 17 s | — | — | — | — |
| **Total cycle** | | **1 h 14 min** | **4 (3 min 00 s)** | **27 (1 h 26 min)** | **2 (1 min 10 s)** | |

## Develop log

- Dépôt touché : api-mail, tests seulement (`git diff origin/develop...HEAD -- src` vide). Aucun DTO, interop ni paquet.
- Commits : 48ba4732 `test(patient)` ; 345eee88 `refactor(patient)` (passe qualité)
- Tests ajoutés :
  - S1 : `PatientIdentityCheckTests.HasValidControlKey_AWrongKeyOrShape_IsFalse`, deux cas (`18504751234561A`, `1850475123456A1`)
  - R6, dépôt : `MailRepositoryTests.GetMailAsync_ADocumentCarryingARefusedIns_IsCountedAsPending`
  - R6, bout en bout : `PatientAttachmentGuardsEndToEndTests.ANewVersion_RefreshesTheOriginalMessage_WithItsPendingCount`
    (INS refusée → 1 ; document rangé dans une fiche → 0). Prémisse affirmée : la nouvelle version remplace bien l'original.
  - S10, bout en bout : `PatientAttachmentGuardsEndToEndTests.APatientMessage_FillsAMissingAddress_AndNeverReplacesAKnownOne`
    (adresse connue, vide, nulle), lue par `GET /api/v1/patients/{id}`. Prémisse affirmée : le message est rangé dans la fiche.
- Preuves rouges (défaut introduit, tests rejoués, code restauré depuis une copie, puis tout vert) :

  | Défaut introduit | Tests rouges |
  |---|---|
  | S1 : `key.All(IsAsciiDigit)` → `Any` | les 2 nouveaux cas (`FormatException`) |
  | R6 : `PatientId == null` → `PatientId == null && Ins == null` dans `PopulateMailContentAsync` | test de dépôt et test de bout en bout, cas INS refusée (attendu 1, lu 0) |
  | S10 : condition `IsNullOrEmpty(patient.Email)` inversée | les 3 cas (adresse connue remplacée ; absente non complétée) |

- Build : 0 erreur, 0 avertissement. Suite complète : 9 608 verts, 0 échec, 19 ignorés (domain 432, infrastructure 767, api 1 554,
  application 5 101, integration 1 754). La suite d'intégration a pris 35 min sur ce couloir.
- Transport temps réel : simulé par la fixture. Le compteur affirmé est calculé par le vrai dépôt et lu dans ce que
  l'ingestion remet à `NotifyEmailsEnrichedAsync` ; le passage de cet appel au flux SSE a déjà ses tests (`MultiReplicaRedisIntegrationTests`).
- task-613 n'est pas encore mergée : la branche part de `develop` sans elle. `Fixtures/CdaIdentityArchive.cs` est repris à
  l'identique de sa branche, pour que les deux PR fusionnent sans conflit sur ce fichier.
- Constat hors périmètre, non corrigé : `AddPatientMessageDocument` n'est appelé qu'à l'enregistrement d'un bloc du message
  (`AddNewMail`). Si la liste a d'abord écrit les en-têtes, l'analyse passe par un autre chemin, qui ne l'appelle pas : lu
  dans le code, non éprouvé ici. Les tests S10 portent sur l'enregistrement d'un bloc.
- Consommateurs du contrat (`contract_impact.py check`) : api-mcp, client-mobile et client-angular, aucun impact
  (avertissements de lecture tolérante sur les deux clients : champs absents de `origin/develop`, sans effet).
- Passe qualité (/simplify) : appliquée, 1 fichier (la lecture du document ouvre elle-même la base). Faite sans sous-agents
  (consigne du worker). Laissé : l'aide `Archive` privée d'`IdentityVigilanceEndToEndTests`, déjà retirée par task-613.
- Serena : non utilisé, repli git grep (aucun code de production modifié)
- frontend-design : sans objet
- DOD : 8/8 vérifiés
- Vert marqué : api-mail
- Next step : /review task-614 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- `approved at` : api-mail 345eee88
- Relecteur : agent `reviewer`. 4 fichiers relus, 0 bloquant, 2 suggestions, toutes deux traitées pendant la revue.
- Serena : utilisé (2 recherches), complété par git grep.
- Consommateurs du contrat : api-mcp, client-mobile, client-angular, aucun impact.

| Comportement gardé | Test | Preuve rouge |
|---|---|---|
| Message d'origine rafraîchi, INS refusée → 1 | `ANewVersion_RefreshesTheOriginalMessage_WithItsPendingCount` | défaut R6 : attendu 1, lu 0 |
| Même message, document rangé → 0 | même théorie | `Count(d => d.PatientId == null)` → `Count` : attendu 0, lu 1 (joué pendant la revue) |
| Adresse complétée si vide ou nulle, jamais remplacée | `APatientMessage_FillsAMissingAddress_AndNeverReplacesAKnownOne` | défaut S10 : les 3 cas |
| Clé d'INS chiffre et lettre refusée sans erreur | `HasValidControlKey_AWrongKeyOrShape_IsFalse` | défaut S1 : `FormatException` |

- Suggestion 1 (cas contraire sans rouge propre) : prouvé, ligne 2 du tableau. Code restauré, recompilé, empreinte verte intacte.
- Suggestion 2 (task-613 non mergée) : fusion essayée dans une copie jetable, sans conflit ; les 5 tests de bout en bout et les 46 de
  `PatientIdentityCheckTests` y sont verts. Les deux PR peuvent donc se merger dans les deux ordres ; task-613 d'abord reste l'ordre prévu.
- Hors périmètre, confirmé par le relecteur : `AddPatientMessageDocument` n'a qu'un appelant (`AddNewMail`). À signaler dans la PR.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /sonar réutilisé (345eee88). Aucun commit depuis l'approbation : rien de nouveau à relire.
- DOD : 8/8. `git diff` sur `src/` vide, aucun paquet ajouté. `develop` déjà intégré, aucune fusion nécessaire.
- Contrat : api-mcp, client-mobile, client-angular, aucun impact. `## E2E log` vert sur les deux clients.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,5 %, 0 issue nouvelle, 0 hotspot, 0 correctif nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Build / suite complète avec couverture : verts sur `345eee88`, 8 rapports fusionnés (9 608 verts, 0 échec, 19 ignorés).
- Baseline : l'analyse de task-613, dont les branches ne sont pas encore mergées. Les écarts de couverture viennent donc aussi
  du code de task-613, absent de cette branche.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 97,4 % | 97,5 % | +0,1 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

Socle + 0 scénario créé (tests d'api-mail seulement, aucun parcours créé ni modifié).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 scénario vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 18 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 scénarios verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 16 s |

- Phases : mobile — montage 82 s, suite 43 s, parité < 1 s, démontage 2 s ; angular — montage 82 s, suite 53 s, parité < 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (345eee88), inchangé
- Quarantaines : aucune
- Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet. L'orchestrateur a signalé quatre ports encore pris juste après l'arrêt ; relus ensuite, tous sont libres et aucun
  conteneur e2e ne reste.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/451 — `awaiting-human-merge`

## Merged

- Fusionnée le 2026-12-26T14:25:37Z (UTC), sur `/merge 614 --i-tested` de l'humain (HAG, règle 10)
- api-mail : `82bef85cedbf19c9e242b926dbc6999be0654196` (squash, PR #451)
- CI `develop` : ✓ verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51960928675
- Nuit e2e : 2026-12-26 verte
- Mergée avant task-613, dont elle dépend : les deux ordres ont été vérifiés par la revue (passage 1, suggestion 2)
- Branche supprimée, distante et locale. Aucune branche staging.
