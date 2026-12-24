# task-609 — Ajouter à api-mail les tests manquants de `Domain` trouvés par l'essai de mutation

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: aucun
**Type**: chore

> Demande humaine du 2026-12-24 : rédiger la task « pour ne pas perdre cette analyse ». Rapport complet, code des tests et
> liste des mutants restants : `Docs/audits/tests/essais-2026-12-24/` (plan de contrôle).
>
> **Tests seulement.** Aucun fichier de `src/` ne change.

## Objectif

Six règles de `Domain` peuvent aujourd'hui être cassées sans qu'aucun test unitaire ne rougisse. Deux touchent un risque
critique : l'accès au serveur de messagerie avec le jeton d'un autre professionnel, et la clé qui rattache un acquittement
à son document. Cette task ajoute les sept tests qui les protègent, déjà écrits et éprouvés sur `67267b03`.

## Règles

| Test | Règle protégée |
|---|---|
| `ATokenOfAnotherProfessional_NeverOpensTheMailServer` | Le jeton d'un autre professionnel n'ouvre ni la boîte, ni IMAP (`MailboxCompatibility`) |
| `TheKeyOfADocument_NeverChangesFromOneReleaseToTheNext` | La clé `v1:` d'un document est fixe : valeur calculée hors du code, d'après la forme documentée (`DocumentAnchor`) |
| `TheBoxInCopyAmongOthers_IsForInformation` | « Pour info » aussi quand la boîte est en copie avec d'autres (`SystemTagRule`) |
| `TheParent_IsInReplyTo_EvenWhenReferencesEndOnAnotherMessage` | `In-Reply-To` prime sur `References` (`MailReplySummaries`) |
| `AReplyMovedSinceItWasSent_IsShownWhereItIsToday` | L'emplacement actuel de la réponse prime sur l'archivage (`MailReplySummaries`) |
| `AMessageSentAtTheSameInstant_IsNotAPredecessor` | Un message du même instant n'est pas un précédent (`MailThreadHandlingRule`) |
| `TwoReportsActedAtTheSameInstant_NameTheSameAction_WhateverTheOrder` | Résultat stable quel que soit l'ordre de lecture (`BiologyAckProgressRule`) |

1. Source : `Docs/audits/tests/essais-2026-12-24/EssaiMutationDomainTests.cs.txt`. Chaque test rejoint le fichier de test
   existant de sa règle, avec ses aides et son style. Pas de fichier « Essai » dans api-mail.
2. Si un test échoue sur le code du jour, c'est un défaut : `questions/`, jamais un attendu adapté au code.
3. **Hors périmètre** : le paquet CsCheck et les tests par propriétés (technique encore à l'essai), et le défaut du
   découpage des citations ci-dessous.

## Défaut trouvé, à trancher par l'humain (non corrigé ici)

L'essai par propriétés a montré qu'une ligne écrite par le médecin peut être masquée dans une bulle de conversation, avec
la citation : « Traitement à réduire. / De : 10 mg à 5 mg par jour » s'affiche « Traitement à réduire. ». Le texte reste
accessible en dépliant. Fréquence estimée rare, non comptée. Détail et preuves : rapport, « Défaut trouvé ». Décision
attendue : une task de correction, ou le registre.

## Definition of Done

- [x] Les sept tests sont dans les fichiers de test de leur règle, sous `tests/mss.mail.domain.tests/`
- [x] Chaque test est **vu rouge** avec sa mutation appliquée dans une copie jetable, puis vert sur le code réel ; preuve au
      `## Develop log`
- [x] Nouvelle mesure Stryker 5.2.0 de `Domain` avec `domain.tests` : avant → après consigné (essai : 82,4 % → 84,4 %)
- [x] Aucun fichier de `src/` ni aucun paquet modifié
- [x] Build et suite complète d'api-mail verts

## Manual Test Plan

- Dans `Api/Mail`, sur la branche de la task :
  `dotnet test tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj`. Tous les tests passent.
- `git diff --stat origin/develop` ne liste que des fichiers de `tests/`.
- Aucun écran à vérifier : le comportement de l'application ne change pas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Tests unitaires seulement.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable. Aucun comportement ne change.
- **INS** : non applicable. Aucune donnée patient.
- **Authentification PS** : comportement inchangé ; un test protège le refus du jeton d'un autre professionnel.
- **Habilitations** : comportement inchangé (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : non applicable. Aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Données fictives.
- **AIPD / impact RGPD** : inchangé.

## Notes pour la chaîne

- Pas de test d'intégration (règle 1b) ni de scénario e2e : aucun comportement ajouté ou modifié.
- `/mutation` saute : aucun fichier de production modifié. La mesure de la DOD se fait à la main.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-595-bug-impossible-d-annuler-le-traitement (task-595 en archived-) → develop @973be106.

- `api-mail` (pushed) : chore/hpf-task-609-tests-manquants-de-domain-trouves-par — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-609-tests-manquants-de-domain-trouves-par

## Develop log

- Repos touched : api-mail (tests de `Domain` seulement, aucun fichier de `src/`, aucun paquet)
- DTOs published : no DTO change — Interop published : no interop change
- Commits :
  - api-mail : 40c6226b test(domain): sept règles que la mutation montrait sans test
- Serena : sans objet (aucun code de production modifié, sites donnés par la task et lus dans le fichier)
- Conventions lues : `conventions/csharp.md` — titres de toutes les entrées, texte des entrées appliquées : CA1861, xUnit1045, S6562,
  test-de-rejet-attribuable, restauration-de-mutation, mutation-restauree-sans-date, mutation-non-constante, artifacts-path
- Emplacement des tests : chacun dans le fichier de sa règle. `MailThreadHandlingRule` n'en avait pas dans `domain.tests` (elle n'était
  couverte que par `application.tests`) : `MailThreadHandlingRuleTests.cs` créé.
- Clés de `DocumentAnchor` recalculées hors du code par `sha256sum` : identiques aux deux attendus.
- Règle 1b : aucun comportement ajouté ou modifié, aucun test d'intégration requis.
- `contract_impact.py check` : aucun impact.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)

### Preuves rouges (copies `git worktree` jetables, build sans erreur à chaque mutation)

Témoin sans mutation : 397/397. Chaque copie, une fois restaurée : 397/397.

| # | Mutation | Tests rouges |
|---|---|---|
| M1 | `MailboxCompatibility` : jeton d'un autre professionnel → `CanUseImap` vrai | `ATokenOfAnotherProfessional_NeverOpensTheMailServer` |
| M2 | `DocumentAnchor` : séparateur `\n` retiré | `TheKeyOfADocument_…` (2 cas) |
| M3 | `DocumentAnchor` : préfixe `fp:` retiré | `TheKeyOfADocument_…` (HPRIM) |
| M4 | `DocumentAnchor` : préfixe `cda:` retiré | `TheKeyOfADocument_…` (CDA) |
| M5 | `SystemTagRule` : `Any` → `All` | `TheBoxInCopyAmongOthers_IsForInformation` |
| M6 | `MailReplySummaries` : `References` avant `In-Reply-To` | `TheParent_IsInReplyTo_…` |
| M7 | `MailReplySummaries` : dossier d'archivage prioritaire | `AReplyMovedSinceItWasSent_…` |
| M8 | `MailReplySummaries` : UID d'archivage prioritaire | `AReplyMovedSinceItWasSent_…` |
| M9 | `MailThreadHandlingRule` : `<` → `<=` | `AMessageSentAtTheSameInstant_IsNotAPredecessor` |
| M10 | `BiologyAckProgressRule` : départage inversé | `TwoReportsActedAtTheSameInstant_…` |
| M11 | `BiologyAckProgressRule` : `!=` → `==` sur l'instant | `TwoReportsActedAtTheSameInstant_…` et `TwoReportsAtTheSameStage_…` (déjà existant) |

### Mesure Stryker 5.2.0 de `Domain` contre `domain.tests`

| | Avant (`origin/develop` 973be106) | Après (40c6226b) |
|---|---|---|
| Tous les mutants (607) | 81,2 % (493) | 81,5 % (495) |
| Hors mutants statiques (576) | 82,6 % (476) | **84,7 %** (488) |

- Mutant par mutant : 13 mutants visés passent à « tué », aucun mutant visé ne survit.
- Le score brut ne monte presque pas à cause des mutants **statiques** (libellés de `MailFolderNamingRule`, couleurs de `SystemTagRule`) : leur
  verdict change d'une mesure à l'autre, comme l'a noté le rapport du 2026-12-24. 14 pertes, 13 statiques et une
  (`MailFolderNamingRule.cs:132`) non marquée statique, dans un fichier que la task ne touche pas.
- Les deux mesures ont tourné en même temps (≈ 2 min), chacune dans sa copie.

- Local build / test (40c6226b) : ✓ build 0 erreur 0 avertissement ; suite complète 9 509 réussis, 0 échec, 19 ignorés (domain 397,
  infrastructure 766, api 1 554, application 5 048, integration 1 744)
- Green marked : api-mail (`Tools/green/green.py`)
- DOD self-check : 5/5 items verifiable via command verified
- Next step : /review task-609 --code
- Passe qualité (/simplify) : No change — api-mail. Les quatre angles ont été relus par la session elle-même, sans les quatre agents du
  skill (79 lignes de tests, consigne du coordinateur).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `40c6226b`
- Relecteur : `reviewer` (indépendant). 6 fichiers de tests relus, 0 bloquant, 4 suggestions.
- Serena : utilisé (2 recherches)
- 4a (règle 1b) : aucun comportement ajouté ou modifié, aucun test d'intégration requis. Chaque test a sa preuve rouge (M1 à M11).
- 4a bis : `MailThreadHandlingRuleTests`, nom propre à sa règle, unique dans le dépôt.
- 4c : api-mcp : aucun impact ; client-mobile : aucun impact ; client-angular : aucun impact.

| Suggestion | Suite |
|---|---|
| S1 — `MailThreadHandlingRuleTests` renvoie à un test simulé au lieu du test d'intégration | corrigée (commentaire) |
| S2 — la seconde branche de refus de `MailboxCompatibility` (compte non ancré) n'est pas visée par ce test | non retenue : hors des sept tests, et couverte par `MailboxCompatibilityCoverageTests.UnanchoredAccount_WithASessionOfAnotherProfessionalThanTheValidator_IsRefused` |
| S3 — la forme documentée de la clé d'ancrage n'est complète que dans le code | corrigée (commentaire du test) |
| S4 — `MailThreadHandlingRuleTests` n'a pas de cas positif | non retenue : couvert par `MailHandlingServiceTests`, hors des sept tests |

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /sonar réutilisé (`9b2ae1d4`), aucun retard sur `develop`
- Diff depuis l'approbation (`40c6226b..9b2ae1d4`) : deux commentaires de tests (S1, S3), aucun code. Relu par la session, sans relancer le
  relecteur indépendant.
- DoD : 5/5. Règle 1b : sans objet. E2E : vert. `contract_impact.py check` : aucun impact pour les trois consommateurs.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,8 %, 0 finding nouveau
- Phase 1 — Issues fixées : 0 ; tests ajoutés : 0 ; règle nouvelle pour `conventions/csharp.md` : aucune
- Phase 2 (legacy) : non jouée. Les fixes toucheraient `src/`, ce que la DoD de cette task interdit.
- Build / tests : ✓ build Release 0 erreur ; 9 509 réussis, 0 échec, 19 ignorés, sur `HEAD` de la branche
- Exécution : les suites ont tourné en parallèle, l'intégration en trois tranches (593 + 389 + 780 = 1 762 tests, le total du passage entier)
- Rejeu : au premier passage, 2 tests d'`application.tests` ont rougi (`HtmlBodySanitizerAllowlistTests`, tests à budget de temps, machine à
  charge 17 sur 8 cœurs à cause de ce parallélisme). Le projet entier rejoué une fois est vert (5 048 réussis).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 100,0 % | 98,8 % | −1,2 pt (période glissante d'un jour : code d'autres tasks déjà mergées) |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Lint log

- skipped — no angular change

## Lint mobile log

- skipped — no mobile change

## E2E log

Socle + 0 scénario créé — aucun ajout ni montée de version au catalogue.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 10 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 7 s |

- Phases : mobile — montage 131 s, suite 46 s, parité 1 s, démontage 2 s ; angular — suite 54 s, parité 1 s (montage commun)
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé)
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/446 (mergée)

## Merged

- Fusionnée le 2026-12-24 à 17:11:23 UTC, sur `/merge 609 --i-tested` de l'humain (HAG, règle 10)
- api-mail : `c878088bc2526356bfa67f12164480d857725704` (squash, PR #446)
- CI `develop` : ✓ verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51631834063
- Nuit e2e : 2026-12-24 verte
- Branche supprimée, distante et locale. Aucune branche staging.

## Timings

*(généré par `tools/timing/report.sh --task task-609 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 41 s | — | — | — | — |
| /develop | ok | 43 min 34 s | 1 (1 min 19 s) | 2 (37 min 34 s) | — | api-mail 1B/2T, mutation ×2 (3 min 55 s) |
| /review-code | ok | 36 min 03 s | — | — | — | — |
| /sonar | ok | 27 min 34 s | 1 (1 min 41 s) | 8 (44 min 04 s) | 2 (1 min 17 s) | 1 itération(s), api-mail 1B/8T |
| /mutation | skipped | 0.6 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 42 s | — | — | — | e2e ×2 (3 min 11 s) |
| /review | ok | 22 s | — | — | — | — |
| /merge | ok | 6 min 46 s | — | — | — | — |
| **Total cycle** | | **1 h 58 min** | **2 (3 min 01 s)** | **10 (1 h 21 min)** | **2 (1 min 17 s)** | |
