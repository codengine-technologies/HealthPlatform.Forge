# task-630 — Aide : des fiches de documentation livrées avec api-mail

**Repos**: api-mail
**Reprises**: 3
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: haute
**Epic**: E030
**EpicTitle**: Aide en ligne

## 🩺 Explication métier — Point de vue du médecin

Demain, vous poserez une question à l'application et une IA vous répondra. Pour répondre juste, elle a besoin d'une
documentation exacte, de la même version que l'application que vous utilisez.

Cette task pose cette base : des fiches courtes, écrites avec vos mots, livrées avec le serveur. Vous ne les voyez pas
encore. L'écran d'aide arrive avec task-634.

## Objectif

Les fiches vivent dans api-mail, ont un format unique contrôlé par un test, et partent avec chaque livraison. Les deux
fiches de l'essai, « Acquitter un résultat de biologie » et « Régler l'application », en sont les premières.

## Règles métier

- **R1** — Une fiche traite **un sujet du médecin**, pas un écran ni une task. Ses sous-titres sont des questions qu'il
  poserait.
- **R2** — Une fiche décrit **l'état actuel seulement** : ni historique, ni numéro de task ou d'EPIC, ni terme de code.
- **R3** — Une fiche dit la vérité, même gênante : une limite, un réglage sans effet, une différence entre web et mobile.
- **R4** — Les libellés de l'écran sont écrits entre « guillemets », exactement comme à l'écran.
- **R5** — Quand le geste diffère, la fiche dit « Sur le web » et « Sur le mobile ». Un nom propre à une application est
  toujours rattaché à elle : l'essai a vu l'IA citer « Accueil », nom du mobile, pour le web.
- **R6** — Une fiche ne contient ni image, ni donnée de santé, ni conseil médical, ni secret.
- **R7** — **Documentation publiée** = les fiches de la version d'api-mail en service. Le merge humain vaut validation.
- **R8** — Les vérifications de la QA ne sont pas dans les fiches (décision humaine du 2026-12-29). Elles restent dans
  `Docs/qa/`.

## Ce qui est établi

- Les deux fiches existent en brouillon dans le plan de contrôle : `Docs/produit/`. Elles ont été écrites depuis le code
  (api-mail `a816cb3e`, client-angular `b0b19c53`, client-mobile `8c9bcec`), sans lancer l'application.
- L'essai du 2026-12-29 montre qu'une IA répond juste avec elles : `Docs/audits/aide-ia/essai-2026-12-29/rapport.md`.
- api-mail a déjà un dossier `docs/`, technique. Les fiches d'aide ont leur propre dossier pour ne jamais s'y mêler.

## Périmètre

- Un dossier de fiches dans api-mail (proposé : `docs/aide/`), présent dans l'image livrée.
- Un en-tête par fiche : titre, applications concernées, fiches liées, scénarios e2e décrits avec leur version.
- Les deux fiches déplacées depuis le plan de contrôle, relues contre les règles, R5 en particulier.
- Un guide d'écriture court pour la forge (`conventions/aide.md`, plan de contrôle), tiré des règles R1 à R8.

**Hors de la task** : la réponse de l'IA et l'écran (task-634), les autres fiches (task-632 et 633), le contrôle par la
forge (task-631).

## Definition of Done

- [x] Build et suite complète d'api-mail verts.
- [x] Les deux fiches sont dans api-mail et retirées de `Docs/produit/`.
- [x] Test : toute fiche a un en-tête complet, au moins un sous-titre en forme de question, et des fiches liées qui
      existent. Vu rouge sur une fiche fautive.
- [x] Test : aucune fiche ne contient d'image, de numéro de task ou d'EPIC. Vu rouge.
- [x] Test : chaque scénario cité existe au catalogue `e2e/scenarios.yml`. Vu rouge.
- [x] Preuve au `## Develop log` que les fiches sont dans la sortie publiée et dans l'image Docker.
- [x] `conventions/aide.md` écrit, et lu par `/develop` avant toute fiche.
- [x] Aucune route ajoutée : règle 1b et scénario e2e sans objet, dit au `## Develop log`.

## Manual Test Plan

1. Ouvrir la PR et lire les deux fiches.
2. **Attendu** : un médecin les comprend sans aide, et rien n'y parle de code ou de task.
3. Prendre trois affirmations au hasard et les vérifier dans l'application, sur le web et sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — documentation du logiciel
- **Vague Ségur** : hors Ségur — aucune exigence visée
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; les exemples sont fictifs
- **Authentification PS** : non applicable — aucun accès nouveau
- **Habilitations** : non applicable — aucune donnée de boîte lue ni écrite
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : non applicable — aucun acte sur une boîte
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé dans les fiches
- **AIPD / impact RGPD** : inchangé — aucun traitement de donnée personnelle

## Branches
> **Pré-flight** : bascule de `api-mail` et `client-mobile` fix/hpf-task-628-… (task-628 en archived-) → develop @a816cb3e et @8c9bcecf ;
> `client-angular` fix/hpf-task-628-… → feature/nova-mss-weda-integration @72f48c74, **non mis à jour** (branche locale divergée d'origin, réécrite à distance).

- `api-mail` (pushed) : feat/hpf-task-630-aide-fiches-de-documentation-livrees — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-630-aide-fiches-de-documentation-livrees
- `forge` (plan de contrôle, relecture humaine avant `develop`, règle d'or 7) : feat/hpf-task-630-aide-fiches-de-documentation-livrees

## Develop log

- Repos touched : api-mail ; plan de contrôle (`HealthPlatform.Forge`), sur une branche à relire (règle d'or 7).
- DTOs published : no DTO change. Interop published : no interop change.
- Commits :
  - api-mail : 6f35d1ab feat(aide): fiches de documentation livrées avec l'API, format contrôlé
  - forge (branche `feat/hpf-task-630-aide-fiches-de-documentation-livrees`) : 9bccbe9a guide `conventions/aide.md`, lu par
    `/develop` (Step 4, 0c), deux lignes de `CLAUDE.md`, retrait de `Docs/produit/`, chemin de l'essai mis à jour.
- **Livré** : `docs/aide/*.md`, copié dans `aide/` à côté de l'API (sortie de build, publication, image Docker). Un build
  sans aucune fiche échoue.
- **Fiches relues contre le code** (client-angular `origin` b0b19c53, client-mobile 8c9bcecf, api-mail a816cb3e) : tous les
  libellés entre guillemets sont cherchés dans les deux clients. Corrigé :
  - sur le mobile, « Bio à acquitter » est aussi masqué par « Pour moi » ;
  - message d'échec du web cité par sa partie exacte ;
  - emplacement de « Seuils d'ancienneté » et d'« Affichage de la liste » donné pour chaque application (R5) ;
  - « Icône classique » et version du serveur sur le mobile, ajoutées.
- **Preuves rouges** (`HelpSheetTests`, 26 tests) :
  - avant toute fiche : `DeliveredSheets_AllFollowTheFormat`, `SheetDirectory_HoldsOnlyFlatMarkdownFiles`,
    `BuildOutput_ContainsEverySheet` rouges ;
  - fiche réelle rendue fautive, puis restaurée : rouge, chaque défaut nommé (resume manquant, fiche liée `fantome`, scénario
    `E2E-BIO-999` absent du catalogue, sous-titre sans question, image, « task-630 ») ;
  - 21 cas permanents : une fiche fautive par règle, le défaut attendu nommé ;
  - dossier des fiches retiré : build en erreur « Aucune fiche d'aide dans docs/aide ».
- **Preuve de livraison** : `dotnet publish -c Release` → `aide/` contient les deux fiches. `docker build` du `Dockerfile` →
  `/app/aide/` contient les deux fiches, lisibles par l'utilisateur `app`, md5 identiques aux sources.
- **Aucune route ajoutée** : règle 1b et scénario e2e sans objet.
- Consommateurs du contrat (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14
  champs lus absents de develop, antérieurs) ; client-angular aucun impact (avertissement : 13 champs, antérieurs).
- Local build / test : ✓ 9 899 tests, 0 échec, 20 ignorés (unitaires 8 019, intégration 1 880 en cinq parts parallèles).
- Passe qualité (/simplify) : aucun changement. Diff relu sans sous-agents, vu sa taille.
- Serena : non utilisé (aucun symbole existant modifié).
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- DOD self-check : 8/8 vérifiés ; `conventions/aide.md` et sa lecture par `/develop` prennent effet au merge de la PR forge.
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-630 --code

### Reprise 1 après /review
- **B1** : la fiche des réglages dit les deux cas, avec et sans titulaire dans l'application (règle lue dans `CanEditAsync`).
- **B2** : « Sensibilité de la recherche » est annoncée sans effet, dans la liste et dans la section dédiée.
- **B3** : « Retour haptique » est annoncé non conservé à la prochaine ouverture.
- **B4** : la fiche de biologie fait d'abord ouvrir le bloc « Traitement » (web et mobile), puis donne les deux causes d'absence.
- **B5** : périmètre de la tuile dit (boîte de réception et sous-dossiers), corbeille et compte rendu remplacé aussi.
- **S1 à S4** : filtre partagé avec le mobile, libellés d'indisponibilité par application, date de suivi et « À traiter », « H+N ».
- **S5** : `conventions/aide.md` porte une récidive et trois entrées nouvelles.
- **Vu rouge** : sans objet. Ces constats portent sur la vérité du texte, qu'un test de format ne juge pas ; la prévention est
  la consigne. Chaque affirmation corrigée a été relue dans le code, et chaque libellé cité recherché dans les deux clients.
- **Preuves** : suite complète rejouée verte (rc 0), `HelpSheetTests` 26/26, build de la solution sans erreur, api-mail `9623ce04`, forge `7e70a1cd`.
- frontend-design : sans objet.

### Reprise 2 après /review
- **B6** : la fiche dit que l'application ne reconnaît que les valeurs transmises comme des données, dans « Quels comptes
  rendus » et dans « Pourquoi n'y a-t-il pas de bouton ». Preuve lue : `CdaParsingService.ProcessBiologyResults`, lignes `RES|`.
- **S6 à S10** : heures jusqu'à 72 heures ; ancienne version remplacée ; retrait et doublon ; introduction ; « Pour info ».
- **Prévention** : `conventions/aide.md`, ne jamais conclure « rien à faire » d'une absence (occurrence 3).
- **Vu rouge** : sans objet, comme à la reprise 1.
- **Test instable antérieur** : `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows` rouge au premier passage
  de la suite. Projet `application` rejoué en entier : 5 222 verts, 0 échec. Joué seul, ce test échoue 6 fois sur 8 : il annule
  après avoir rendu le verrou, donc l'attente peut avoir déjà abouti. Non touché ici (règle 6) ; task de correction à ouvrir.
- **Preuves** : suite complète rejouée sur api-mail `7f01c28b` ; forge `6e2910ee`.

### Reprise 3 après /review
- **B7** : la notification de biologie anormale est dite sans effet partout où elle est citée, et une question dédiée a été
  ajoutée à la fiche de biologie. Vérifié : `HandleAbnormalBiologyAsync` n'a aucun appelant dans `src`.
- **S11 à S14** : sens de « urgent », résultats en PDF et traitement groupé, retrait et copie, notifications du mobile. Ajouté : un
  message envoyé plus de 10 minutes avant n'est pas notifié (`FreshnessWindowMinutes`).
- **Au-delà du constat** : toutes les propriétés de `UserSettingsDto` cherchées dans l'API et les deux clients. Aucun autre
  réglage affiché sans effet trouvé.
- **Prévention** : `conventions/aide.md`, chercher l'émetteur d'une notification et dérouler tout le DTO des réglages.
- **Vu rouge** : sans objet, comme à la reprise 1.
- **Preuves** : suite complète rejouée sur api-mail `5389be36` ; forge `759dbcf4`.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer`, sur api-mail 6f35d1ab et la branche forge. Code, livraison et tests corrects ; cinq affirmations des
  fiches fausses ou trompeuses.
- Règle 1b : aucun comportement atteignable par un endpoint, sans objet. Rouges des tests de format consignés.
- Consommateurs : api-mcp, client-mobile, client-angular — aucun impact.
- Serena : indisponible (appels sans résultat), repli git grep.

#### À corriger par la reprise
- **B1** `reglages.md` : l'identité de l'expéditeur est modifiable par toute personne quand la boîte n'a pas de titulaire actif.
- **B2** `reglages.md` : « Sensibilité de la recherche » (mobile) est sans effet, le serveur l'ignore ; la fiche ne le dit pas.
- **B3** `reglages.md` : « Retour haptique » (mobile) n'est pas conservé d'une ouverture à l'autre.
- **B4** `biologie-…md` : absence de boutons expliquée par une cause unique, alors que le bloc peut être replié ou fermé.
- **B5** `biologie-…md` : la tuile ne compte que la Boîte de réception et ses sous-dossiers ; la Corbeille n'est pas comptée.
- **S1 à S5** : filtre web appliqué par le mobile ; libellé d'indisponibilité par application ; date de suivi et « À traiter » ;
  « H+N » pour la biologie critique ; leçons à porter dans `conventions/aide.md`.

#### Arbitrage humain
- Deux défauts du mobile révélés par la relecture, hors de cette task : « Sensibilité de la recherche » sans effet, et « Retour
  haptique » non conservé. Recommandation : une task mobile pour retirer le premier réglage et conserver le second.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer`, sur api-mail 9623ce04 et la branche forge 7e70a1cd, diff de la reprise lu en premier. B1 à B5 et S1 à
  S5 corrigés, aucune régression, aucune récidive.
- Règle 1b : sans objet. Consommateurs : api-mcp, client-mobile, client-angular — aucun impact.
- Serena : utilisé (4 recherches).

#### À corriger par la reprise
- **B6** `biologie-…md` : bouton absent expliqué par « le laboratoire n'a rien signalé ». Un résultat reçu seulement en PDF ou en
  texte n'a ni badge ni bouton, même anormal : la fiche rassure à tort.
- **S6** compteur en heures jusqu'à 72 heures seulement. **S7** version remplacée : son message reste « À traiter ». **S8** retrait
  et doublon non cités. **S9** phrase d'introduction trop absolue. **S10** « Pour info » et « À traiter ».

#### Arbitrage humain
- Les deux défauts du mobile du passage 1.
- Un compte rendu remplacé par le laboratoire sort de « Bio à acquitter », mais son message reste « À traiter » et refuse
  « traité » (`ActiveMedicalDocuments` contre `MailHandlingQueries.PendingDocuments`). Lu dans le code, non reproduit.
  Recommandation : une task api-mail.

### Passage 3 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer`, sur api-mail 7f01c28b et la branche forge, diff de la reprise lu en premier : rien de cassé. B6 et S6 à
  S10 corrigés, aucune récidive.
- Règle 1b : sans objet. Consommateurs : api-mcp, client-mobile, client-angular — aucun impact.
- Serena : utilisé (3 recherches).

#### À corriger par la reprise
- **B7** `reglages.md` : la notification « biologie anormale » n'est jamais émise (`HandleAbnormalBiologyAsync` sans appelant dans
  `src`) ; la fiche la présente comme active et ne la cite pas parmi les réglages sans effet.
- **S11** « urgent » veut dire marqué important à l'arrivée. **S12** « Traiter les résultats sans anomalie » traite aussi un résultat
  en PDF. **S13** retrait et copie : message encore « À traiter ». **S14** mobile : bandeau dans « Messages » seulement.

#### Arbitrage humain
- Notification de biologie anormale proposée sur les deux clients, jamais émise. Recommandation : une task prioritaire pour la
  brancher, ou retirer le réglage en attendant.
- « Traiter les résultats sans anomalie » marque aussi comme traités des comptes rendus que l'application n'a pas pu lire.
  Recommandation : une task api-mail.
- Points des passages 1 et 2 toujours ouverts.

### Passage 4 (revue anticipée) — APPROVED

- Relecteur : `reviewer`. `approved at` : api-mail `5389be36`, forge `759dbcf4`. B7 et S11 à S14 traités, aucune récidive.
- Règle 1b : sans objet. Consommateurs : api-mcp, client-mobile, client-angular — aucun impact.
- Serena : utilisé (2 recherches).
- Suggestions S15 à S18 (moment du bandeau mobile, état par défaut des notifications, avis d'attribution, phrase du guide) :
  corrigées juste après l'approbation, à relire dans le diff de la validation finale.

#### Arbitrage humain
- Mobile : « Nouveaux messages » paraît activé alors que le serveur n'envoie rien tant qu'aucun choix n'est enregistré.
  Recommandation : à joindre à la task de la notification de biologie anormale.
- Points des passages 1 à 3 toujours ouverts.

## Sonar log
- Analyse sur api-mail `8388b161`, SonarQube 26.12. Seuls deux fichiers C# de tests sont dans le diff.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 99,4 %, aucune anomalie nouvelle. Issues fixées : 0. Tests ajoutés : 0.
- Phase 2 (legacy) : non jouée, optionnelle. Les 24 issues restantes sont antérieures et hors du sujet de la task.
- Build / tests : ✓ Release, 9 899 tests sur ce commit, 0 échec. Un test est rouge **sous couverture seulement** :
  `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed`, 3 fois sur 3 dans la suite instrumentée, vert sans
  instrumentation et vert joué seul. Il mesure un budget de temps que l'instrumentation dépasse. Antérieur (task-470), non touché.
- `conventions/csharp.md` : rien à ajouter, aucune règle corrigée.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 98,5 % | 99,4 % | +0,9 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

Socle + 0 scénarios créés — aucun scénario ajouté ni monté de version par la task.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 28 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 25 s |

- Phases : mobile — montage 149 s, suite 43 s, parité 1 s, démontage 2 s ; angular — montage commun 150 s, suite 54 s, parité 1 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé).
- ⚠️ **client-angular joué sur `72f48c74` (27/12), pas sur la tête distante `b0b19c53` (28/12)** : la branche d'intégration
  distante a été réécrite, l'avance rapide est impossible, et l'étape ne fait aucun autre rattrapage. Sans effet sur la parité du
  socle. La copie locale de forge-1 est à réaligner par l'humain.
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun.
- Démontage : complet (ports libres, aucun conteneur `e2e-dovecot-*` ni `e2e-greenmail-*`).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 5 (validation finale) — APPROVED

- Build et suite : vert de /sonar réutilisé (api-mail `8388b161`, `green.py check` confirmé). Rien à fusionner depuis `develop`.
- Relecteur : `reviewer`, sur le seul diff postérieur au passage 4. S15 à S18 traitées, chaque phrase vérifiée dans le code.
- DoD : 8/8. `conventions/aide.md` et sa lecture par `/develop` prennent effet au merge de la PR du plan de contrôle.
- Serena : indisponible (appels sans résultat), repli git grep.
- Deux précisions laissées pour la suite, non bloquantes : bandeau mobile « depuis le lancement » ; sur le web, la notification sur
  le bureau suppose celle des nouveaux messages.

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/462 — `awaiting-human-merge`
- plan de contrôle (relecture humaine, règle d'or 7) : https://github.com/codengine-technologies/HealthPlatform.Forge/pull/3 — `awaiting-human-merge`

Les deux PR se mergent ensemble.

## Timings

*(généré par `tools/timing/report.sh --task task-630 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 49 s | — | — | — | — |
| /develop | ok | 16 min 14 s | 6 (8 min 04 s) | 5 (58 min 51 s) | — | api-mail 6B/5T |
| /review-code | ok | 3 min 03 s | — | — | — | — |
| /sonar | ok | 29 min 13 s | 1 (1 min 52 s) | 4 (21 min 01 s) | 2 (1 min 25 s) | 1 itération(s), api-mail 1B/4T |
| /mutation | skipped | 6.5 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | client non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client non touché |
| /e2e | ok | 3 min 59 s | — | — | — | e2e ×2 (3 min 29 s) |
| /review | ok | 1 min 40 s | — | — | — | — |
| /tech-writer | ok | 39 s | — | — | — | — |
| **Total cycle** | | **55 min 47 s** | **7 (9 min 56 s)** | **9 (1 h 19 min)** | **2 (1 min 25 s)** | |

## Merged

- **Date** : 2026-12-29T12:56:27Z — `/merge task-630 --i-tested` (attestation humaine).
- **api-mail** : PR #462, squash `2f2d51687cb60ace1eac6c392c838a4659f1b98e`. Branche de la task supprimée.
- **CI `develop`** : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52525300137
- **Nuit e2e** : 2026-12-29, verte.
- **Plan de contrôle** : PR #3, squash `7adaae4d890464f37699de0cd9651937e4b5287a`, mergée à la demande de l'humain. Branche supprimée.
