# todo-task-581.md — Faux fournisseur IA du banc e2e : compter les questions sans le contexte

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: — (aucune)
**Epic**: E018
**Priorité**: **1** — bloque la reprise de task-568 (client-angular, en `wip-` sur forge-3) et rendra rouges
E2E-AI-001 et E2E-AI-002 à la prochaine nuit e2e complète (voir « Nuit e2e »).

> **Origine.** Constat de forge-3 du 2026-12-20, pendant `/develop` de task-568 (`questions/task-568.md`). Décision
> humaine du 2026-12-20, via le coordinateur pilote-forge (note « Résolu » en tête de `questions/task-568.md`, commit
> `fcfe4e53`) : corriger le faux fournisseur IA dans une task dédiée à api-mail.

**Une seule couche** : le défaut est dans le double de test du banc e2e (`Api/Mail/tests/mss.mail.e2e/FakeAi/`), pas
dans le produit ni dans les clients. D'où `**Repos**: api-mail` seul, sans client.

## Ce qui est établi

Lu sur `Api/Mail` au SHA `e31d4d17` (tête d'`origin/develop` au moment de la rédaction).

- **Le produit, voulu tel quel.** Depuis `f65d8ad3` (task-474, mergé le 2026-12-20 à 13 h 08),
  `AiConversationService.BuildChatHistory` (`src/Application/Services/Implementation/AiConversationService.cs`,
  l. 626 et suivantes) envoie au fournisseur : un message `system` (consignes de la plateforme et
  `UntrustedMailContext.SystemRule`), puis **un message `user`** qui porte la mémoire et les emails, encadré par
  `UntrustedMailContext.Begin` / `End` (`<<<DEBUT_CONTENU_MAILS_NON_FIABLE>>>` …), puis les tours de dialogue et la
  question courante. Ce message de contexte sépare les données non fiables des consignes : il reste en production.
- **Le double, qui n'a pas suivi.** `tests/mss.mail.e2e/FakeAi/FakeAiScript.cs`, `Reply`, branche « tour de
  conversation » : `questions = messages.Where(m => m.Role == "user")`, puis `DistinctQuestions(questions)` compte
  **tous** les contenus `user` distincts, contexte compris. À la première question, il répond donc
  « Réponse e2e n°2 » au lieu de « n°1 ».
- **Les clients attendent « n°1 ».** `Client/Mobile/e2e/specs/live-ai.spec.ts` et
  `Client/Angular/front/e2e/mss-e2e/specs/live-ai.e2e.ts` assertent `FAKE_AI.answer(index + 1, question)` : la
  question n°k reçoit la réponse n°k. Ces assertions sont justes et ne changent pas.
- **Le test du double ne voyait rien.** `tests/mss.mail.api.tests/E2e/FakeAiTests.cs`,
  `ChatTurn_QuotesTheQuestion_AndIsNumberedByTheQuestionsAsked`, construit une conversation **sans** message de
  contexte : l'ancienne forme. Il est resté vert après task-474.
- **Reproduction** (forge-3, deux montages indépendants) : sélection, ouverture du panneau et résumé initial passent ;
  E2E-AI-001 et E2E-AI-002 échouent à la première question sur « n°2 ». Voie Angular rejouée par
  `npx playwright test --config e2e/mss-e2e/playwright.config.ts --grep 'E2E-AI-00[12]' --retries=0` après
  `--serve-only`. La voie mobile lit le même faux fournisseur et la même attente.

### Le filet ne l'a pas vu — vérifié

- E2E-AI-001 (v1, task-343) et E2E-AI-002 (v1, task-412) **ne sont pas au socle** : seuls deux scénarios du catalogue
  portent `socle: true` (E2E-COMPOSE-001, E2E-WEDA-001).
- Le `## E2E log` de task-474 (`tasks/archived/archived-task-474_…md`, l. 267 et suivantes) n'a joué que ces deux
  scénarios du socle, catalogue inchangé : la règle de périmètre par tâche (task-528) n'a ajouté aucun scénario
  AI, puisque task-474 n'en créait ni n'en montait aucun. **Aucun cycle n'a joué E2E-AI-001/002 sur le code de
  task-474.**
- La dernière nuit, celle du 2026-12-20 (forge-2, verte), a joué api-mail à `0b49c09f`, qui **ne contient pas**
  `f65d8ad3` (`git merge-base --is-ancestor` : non). Aucune nuit n'a donc encore joué ces scénarios depuis task-474.
- Les deux scénarios n'étaient pas rouges avant : nuits du 2026-12-19 et du 2026-12-20 vertes, sans eux dans les
  rouges ni dans les flaky.

C'est un **trou du filet** : un changement de la forme de la demande envoyée au fournisseur IA (côté produit) a
cassé le double, et ni le test du double ni le périmètre e2e de la tâche ne pouvaient le voir. La prévention est
dans la DoD (test du double branché sur la forme de production, ligne dans `conventions/e2e.md`).

### Nuit e2e

La prochaine nuit complète (2026-12-21) jouera `f65d8ad3` et devrait rendre E2E-AI-001 et E2E-AI-002 rouges sur les
deux voies. Tant qu'elle reste la dernière nuit complète et rouge, `/merge` refuse toute PR sauf celle qui porte
`**Corrige la nuit**: {date}`. **Si le compte rendu `metrics/e2e-nuit/2026-12-21.md` est rouge sur ces scénarios**,
l'humain (ou `/po`) ajoute sous `**Repos**:` le champ `**Corrige la nuit**: 2026-12-21`. Il n'est pas écrit
d'avance : la nuit n'a pas encore eu lieu.

### task-568 attend cette PR

task-568 (client-angular, `wip-` sur forge-3) est arrêtée sur ce défaut, ses 57 fichiers applicatifs en local. Elle
reprend **une fois la PR de cette task ouverte**, en synchronisant api-mail sur sa branche, puis rejoue
E2E-AI-001/002 (décision humaine du 2026-12-20).

## Objectif

Le faux fournisseur IA du banc e2e distingue le **contexte délimité** des **vraies questions** du médecin : la
question n°k reçoit la réponse « Réponse e2e n°k », quel que soit le contexte qui la précède. Ce qui ne change
pas :

- le code de production (`AiConversationService`, `UntrustedMailContext`) : la séparation du contexte reste ;
- les assertions de E2E-AI-001 et E2E-AI-002, dans les deux clients, et leur version au catalogue ;
- tout contrat d'api-mail (aucune route, aucun champ, aucun DTO).

Le choix technique de la reconnaissance revient à `/develop`. Une contrainte : le double reconnaît le contexte par
le **gabarit qu'api-mail émet** (les délimiteurs de `UntrustedMailContext`, référencés et non recopiés), jamais par
un contenu reçu, comme il le fait déjà pour ses autres demandes.

## Definition of Done

- [ ] Build passes (0 errors) : `HealthPlatform.Api.Mail.sln`
- [ ] Tests pass (0 failures) : `HealthPlatform.Api.Mail.sln`
- [ ] Test unitaire du double (`FakeAiTests`) sur **deux tours** dans la forme réelle : `system`, message `user` de
      contexte délimité par `UntrustedMailContext`, question 1 → « Réponse e2e n°1 » ; puis contexte, question 1,
      réponse, question 2 → « Réponse e2e n°2 ». **Vu rouge** sur le double actuel (« n°2 » puis « n°3 ») avant le
      correctif, puis vert ; preuve consignée dans le `## Develop log`
- [ ] Un contexte qui contient du texte ressemblant à une question n'est pas compté (test unitaire)
- [ ] Le test existant `ChatTurn_QuotesTheQuestion_AndIsNumberedByTheQuestionsAsked` reste vert (forme sans contexte)
- [ ] E2E-AI-001 et E2E-AI-002 **verts sur les deux voies** (mobile et angular) par `/e2e`, vus rouges avant le
      correctif (rouge du constat de forge-3, ou rejeu `--grep` sur la branche avant correctif), **sans modifier**
      leurs assertions, leurs specs ni leur version dans `Api/Mail/e2e/scenarios.yml`. Comme la task ne crée ni ne
      monte de scénario, `/develop` les ajoute explicitement au périmètre joué (`--grep 'E2E-AI-00[12]'` sur les
      deux voies) et consigne les rapports dans le `## E2E log`
- [ ] Aucun fichier de `Api/Mail/src/` modifié (diff limité à `tests/`) ; `contract_impact.py check` : aucun impact
- [ ] Trou du filet : ligne ajoutée dans `conventions/e2e.md` — un changement de la demande envoyée à un
      fournisseur IA (gabarit, rôles, ordre des messages) rejoue les scénarios `E2E-AI-*` qui lisent la réponse du
      faux fournisseur, et le test du double suit la forme de production
- [ ] Règle 1b : sans objet motivé dans le `## Develop log` — aucun comportement atteignable par un endpoint ne
      change ; la preuve d'intégration est le parcours e2e de bout en bout (vraie pile api-mail, faux fournisseur
      externe)
- [ ] Aucune donnée de santé en clair dans les logs (le double ne journalise ni la question ni le contexte)

## Manual Test Plan

Banc e2e seulement : aucune donnée réelle, aucun écran modifié.

1. Monter le backend e2e depuis `Client/Mobile` : `node e2e/headless/run.mjs --serve-only` (sonde de santé verte).
2. Voie Angular, depuis `Client/Angular/front` :
   `npx playwright test --config e2e/mss-e2e/playwright.config.ts --grep 'E2E-AI-00[12]' --retries=0`.
3. Voie mobile, depuis `Client/Mobile` : même filtre `--grep 'E2E-AI-00[12]'` sur la suite headless.
4. Attendu : sélection de messages, panneau de l'assistant, résumé initial, puis « Réponse e2e n°1 : « … » » à la
   première question et « Réponse e2e n°2 : « … » » à la seconde. E2E-AI-002 : la réponse s'affiche dans la boîte
   ouverte par délégation.
5. Démonter le banc (ports libres, aucun conteneur e2e résiduel).

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de test du banc e2e, aucune fonctionnalité livrée au médecin
- **Vague Ségur** : hors Ségur — même raison
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — le double ne manipule aucun patient ; les données du banc sont synthétiques
- **Authentification PS** : non applicable — inchangée ; le banc utilise la session de test du filet
- **Habilitations** : non applicable — inchangées (E2E-AI-002 continue de vérifier que la délégation vise la bonne
  boîte, règle 14, sans changement)
- **Interop CI-SIS** : non applicable — aucun échange CDA, FHIR ni HL7v2
- **Tracé PGSSI-S** : non applicable — aucun acte ni évènement journalisé ne change ; l'imputation de l'assistant
  reste celle de la production
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — banc e2e local (VM de la forge), données synthétiques, faux fournisseur IA sans appel
  externe
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau, aucune donnée réelle
- **MSSanté** : non applicable — le transport (GreenMail du banc) ne change pas
- **Sécurité / confidentialité** : la séparation du contexte non fiable en production (task-474) est **conservée** ;
  le double ne journalise pas les contenus reçus

## Branches

> **Pré-flight** : client-angular basculé : feat/hpf-task-563-mesures-de-la-charte-lot-2-redaction (task-563 en archived-) → feature/nova-mss-weda-integration @45aede97.
> forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé). Journal synchronisé par lane.sh sync avant réservation.

- `api-mail` (pushed) : fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les

## Timings

*(généré par `tools/timing/report.sh --task task-581 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 39 s | — | — | — | — |
| /develop | ok | 1 h 14 min | 1 (26 s) | 6 (1 h 12 min) | — | api-mail 1B/5T, client-mobile 0B/1T, e2e ×3 (6 min 42 s) |
| /review-code | ok | 1 min 15 s | — | — | — | — |
| /sonar | ok | 41 min 40 s | 1 (1 min 37 s) | 5 (37 min 17 s) | 3 (1 min 53 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 1.5 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 10 s | — | — | — | e2e ×2 (2 min 28 s), socle + 0 scénarios créés, 2 IA ciblés par client sous develop |
| /review | ok | 1 min 00 s | — | — | — | — |
| /tech-writer | ok | 1.0 s | — | — | — | E018, task-581 livrée |
| /merge | ok | 4.3 s | — | — | — | — |
| **Total cycle** | | **2 h 03 min** | **2 (2 min 03 s)** | **11 (1 h 49 min)** | **3 (1 min 53 s)** | |

Autres commandes mesurées : restore ×1 (7.7 s)

## Develop log

- Dépôt touché : api-mail, uniquement sous `tests/`. Aucun changement de DTO, SDK, interop, client, catalogue ni code de production.
- Serena : indisponible (MCP absent), repli git grep. Appelants vérifiés dans FakeAiServer et FakeOpenAiServer, dont la sélection de classification avant Reply.
- frontend-design : sans objet.
- Avant correctif à e31d4d17, FakeAiTests donnait 11 verts et 2 rouges. ChatTurn_WithMailContext_CountsOnlyQuestionsAcrossTwoTurns renvoyait n°2 et n°3 au lieu de n°1 et n°2. ChatTurn_WithPromptMarkersInMail_StillAnswersTheQuestion prenait le contexte pour une classification. Après correctif, les 13 tests passent, dont ChatTurn_QuotesTheQuestion_AndIsNumberedByTheQuestionsAsked sans contexte.
- Seul le message utilisateur encadré par les deux délimiteurs de production juste après le système de conversation est écarté avant le choix du script. Le double conserve les tours suivants, y compris les questions rejouées. Aucun journal de contenu.
- Règle 1b sans objet pour les endpoints produit, dont aucun comportement ne change. Preuve d’intégration sur la pile réelle avec fournisseur externe simulé, E2E-AI-001 et E2E-AI-002 v1. Rouge mobile local avant correction aux deux essais, n°2 à la première question. Rouge Angular repris du constat de forge-3 sur deux montages. Rejeu ciblé des deux clients avec --serve-only et --grep 'E2E-AI-00[12]' --retries=0, 2/2 verts par client. Prévention dans les trous du filet de conventions/e2e.md.
- Build Debug vert, zéro avertissement. Première suite complète : 9 331 réussis, 19 ignorés, 1 échec hors diff. ThreadCountsScopedLoadTests.AddingForeignMailsDoesNotReadMoreRows, 23505 à l’insertion de 40 UID tirés au hasard, vert au rejeu ciblé sans changement. Récidive notée dans conventions/csharp.md, identifiant-aleatoire-sous-index-unique. Suite complète relancée.
- Rejeu intégral au vert sur le même code : 9 332 réussis, 19 ignorés, 0 échec. Commit api-mail 301ef3ae poussé. Marqueur vert de /develop posé.
- Passe qualité §Q sur le diff, en lecture directe (commande native /simplify absente de Codex). Réutilisation de Wrap et DistinctQuestions, traitement du contexte avant concaténation, contrôles mécaniques C# sans résultat. Aucune simplification appliquée.
- DOD vérifiée, passage du socle et rapport final à produire par /e2e. Contrats contrôlés par contract_impact.py :

    api-mcp        : aucun impact
    client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
    client-mobile  : aucun impact
    client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
    client-angular : aucun impact

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mail approved at `301ef3ae`. Relecteur indépendant : reviewer (Claude Code, lecture seule). Serena : indisponible (connexion en cours), repli git grep / Grep.
- ✅ FakeAiScript.cs : position, rôle et délimiteurs conformes à BuildChatHistory. Les deux serveurs simulés sélectionnent le bon script. Aucun contenu journalisé.
- ✅ FakeAiTests.cs : deux tours, texte de contexte en forme de question ou de consigne, ancien cas sans contexte conservé. Aucun bloquant ni arbitrage.
- Règle 1b : aucun endpoint produit modifié. Numérotation du double → E2E-AI-001 et E2E-AI-002 v1 inchangés → rouges sur mobile localement et sur Angular sur forge-3, verts sur les deux voies au rejeu ciblé. Aucun changement de parcours ni de catalogue.
- Contrats vérifiés à la revue :

    api-mcp        : aucun impact
    client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
    client-mobile  : aucun impact
    client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
    client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant : reviewer. Serena : 0 recherche, aucun symbole modifié depuis l’approbation. Diff `301ef3ae..HEAD` vide. Branche à jour avec origin/develop.
- Build + tests : vert de /sonar réutilisé (301ef3ae). 9 332 réussis, 19 ignorés, zéro échec. DoD vérifiée intégralement, aucun code de production ni contrat modifié. Règle 1b inchangée. Socle vert et compléments IA verts, aucune reprise, aucun arbitrage.
- Contrôle final des contrats :

    api-mcp        : aucun impact
    client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
    client-mobile  : aucun impact
    client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
    client-angular : aucun impact

## Sonar log

- Phase 1 verte au premier scan, aucune issue nouvelle ni hotspot à revoir, aucune correction ni test ajouté. Le périmètre Sonar est celui du jour, les tests sont exclus du calcul de couverture.
- Release : zéro erreur, 25 avertissements hors diff. 9 332 tests réussis, 19 ignorés, 0 échec. Les cinq rapports OpenCover ont été importés malgré l’avertissement VSTest sur le répertoire temporaire absent.
- SonarQube 26.12 demande `project` pour la requête hotspots, appel adapté après HTTP 400. Phase 2 facultative hors périmètre du double, 0/5 itérations, 24 issues historiques inchangées.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,6 % | 98,0 % | +0,4 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests du socle | Durée |
|---|---|---|---|---|
| mobile | api-mail | ✅ jouée avec Angular | 1 vert | 147,627 s |
| angular | api-mail | ✅ jouée avec mobile | 2 verts | 145,318 s |

- Mobile : montage 93,359 s, application 0,084 s, suite 42,532 s, parité 0,430 s, attente Angular 9,096 s, démontage 1,759 s.
- Angular : montage partagé 94,116 s, application 0,138 s, suite 50,293 s, parité 0,742 s. Démontage commun. Passage commun mesuré à 148,120 s, médiane des dix précédents 163,088 s.
- Catalogue inchangé, api-mail 301ef3ae. Aucun écran modifié, aucun flaky, aucune quarantaine ou divergence dans le périmètre joué.
- Démontage complet. Alerte de fin de montage sur quatre ports, six ports libres lors de la vérification système, aucun conteneur e2e résiduel. Au rejeu ciblé, Angular avait signalé la limite de 3 min après le démontage du backend, également sans résidu.

### Complément demandé par la DoD, hors socle

E2E-AI-001 et E2E-AI-002 v1 ont été joués sous /develop avec le filtre `--grep 'E2E-AI-00[12]' --retries=0` sur ce même code. Aucune modification des attentes ni du catalogue. Les deux rapports Playwright indiquent deux réussites sans nouvel essai par client.

| Parcours | Mobile | Angular |
|---|---|---|
| E2E-AI-001 v1 | ✅ | ✅ |
| E2E-AI-002 v1 | ✅ | ✅ |

Rapports locaux ciblés : `/tmp/task581.YwhsRl/mobile-ai.json`, `/tmp/task581.YwhsRl/angular-ai.json`. Rapports du socle et porte : `/tmp/forge-e2e/task-581`.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424 — `awaiting-human-merge`

## Merged

- 2026-12-20, par l'humain (`/merge task-581 --i-tested`).
- `api-mail` : [#424](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424) mergée en squash
  `56088339` sur `develop`. CI `Build and Publish` verte sur ce commit. Branche
  `fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les` supprimée sur origin (aucune branche locale sur le poste) ;
  clone du poste à jour sur `develop`.
- Nuit e2e du 2026-12-20 verte.
