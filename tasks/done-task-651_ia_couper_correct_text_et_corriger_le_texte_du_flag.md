# task-651 — « ai_text_correction » coupé coupe toute la correction, et « ai_pipeline » dit ce qu'il coupe

**Repos**: api-mail, client-blazor
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constat **E1** et observation hors règles de l'épreuve « réglages » :
> 1. `Ai/correct-text` est coupé avec `ai_text_correction` ;
> 2. `ai_pipeline` ne coupe **ni** la conversation avec l'IA, **ni** l'aide à la rédaction, **ni** la recherche sémantique. C'est voulu : sa
>    description, qui dit le contraire, est à corriger.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), `rapport.md`, sur api-mail `e81b534d`.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

La plateforme coupe la correction de texte par l'IA. Vous dictez un message.

### Le problème

Le texte dicté part quand même chez le fournisseur d'IA. Et la personne qui coupe « le traitement IA » lit que toute l'IA est
arrêtée, ce qui est faux.

### Le risque pour vous

Un texte médical sort de l'application alors que la fonction est annoncée coupée. Rien ne vous le signale.

### Le comportement attendu

Fonction coupée, aucun texte ne part. Votre dictée est insérée telle quelle : vous ne perdez rien.

## Constats à corriger

| Constat | Règle | Site (api-mail `e81b534d`) | Graine |
|---|---|---|---|
| **E1**, majeur, rare | R1 : une fonction coupée ne rend plus rien de ce qu'elle couvre | `src/Api/Controllers/V1/AiController.cs:52` ; sa voisine `correct-spelling` lit déjà l'interrupteur (`SpellingCorrectionService.cs:63`) | 30000019 |
| **Texte faux** | décision Q1 | `src/Application/Constants/FeatureFlags.Descriptions.cs:34`, repris dans `docs/feature-flags.md:16` | — |

Seul appelant connu de `correct-text` : la dictée du client Blazor (`NewMailComponent.razor:906`).

## Règles

1. Interrupteur coupé : `correct-text` répond le **même refus** que `correct-spelling`, en `ProblemDetails`, avant d'ouvrir le flux de
   réponse et avant tout appel au fournisseur d'IA.
2. Interrupteur ouvert : rien ne change.
3. Une seule façon de lire l'interrupteur pour les deux routes.
4. La description d'`ai_pipeline` dit ce qu'elle coupe, et nomme ce qui continue : conversation avec l'IA, aide à la rédaction,
   recherche sémantique. Vérifier chaque point dans le code avant de l'écrire.
5. `docs/feature-flags.md` est **généré**, jamais modifié à la main :
   `MSS_WRITE_FEATURE_FLAGS_DOC=1 dotnet test tests/mss.mail.api.tests --filter FeatureFlagsDocumentTests`.

## Test rouge à intégrer (1 test)

`ReglagesTestsRouges.cs.txt` : `RougeReglages_E1_CorrectionCoupee_LeTexteNePartPasALIA`. Le fichier se compile avec
`ReglagesTestsVerts.cs.txt`. Le renommer selon `conventions/csharp.md`.

Deux tests existants appellent la route et devront peut-être ouvrir l'interrupteur :
`AuditImputationIntegrationTests.cs:175` et `AiFreeTextOutOfLogsIntegrationTests.cs:34`.

## Points de vigilance

- **client-blazor n'est pas modifié**, mais son repli est à relire (`Src/Modules/Mss/Application/Services/AiService.cs:20`) : sur un refus, la
  dictée doit insérer le texte brut. Si ce n'est pas le cas, le signaler et ajouter le dépôt.
- **Hors dépôt, à faire par l'exploitation** : recopier la nouvelle description dans Flagsmith, en recette et en production. La PR le
  rappelle.

## Hors périmètre

- Étendre `ai_pipeline` à d'autres fonctions : l'humain a décidé que non.
- E2 à E7 de la même campagne (E3, E5, E6, E7 : task-650).

## Definition of Done

- [x] Build sans erreur, suites entières vertes
- [x] Le test rouge est intégré, vu rouge, puis vert : interrupteur coupé, refus lu dans la vraie réponse, et **aucun** appel reçu par le
      faux fournisseur d'IA (règle 1b)
- [x] Interrupteur ouvert : le texte corrigé arrive comme avant, test d'intégration
- [x] Le refus est identique à celui de `correct-spelling` : statut, code, type de contenu
- [x] La description nomme ce qui est coupé et ce qui continue ; `docs/feature-flags.md` est régénéré et `FeatureFlagsDocumentTests` vert
- [x] Repli de la dictée Blazor relu, conclusion au `## Develop log`
- [x] La PR rappelle la mise à jour à la main de Flagsmith
- [x] Aucun texte dicté dans les journaux ; `python Tools/aide/aide.py check --task task-651` vert

Pas de scénario e2e : ni le web ni le mobile n'appellent cette route.

## Manual Test Plan

1. Lancer l'application comme d'habitude, avec `ai_text_correction` coupé.
2. Dans le client Blazor, dicter une phrase fictive : elle est insérée telle quelle, sans perte.
3. Ouvrir l'interrupteur, dicter de nouveau : la phrase est corrigée.
4. Lire la description d'`ai_pipeline` dans `docs/feature-flags.md` : elle dit ce qui continue.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : amélioré — aucun texte ne part au fournisseur d'IA quand la fonction est coupée

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-648-signature-envoyer-celle-que-la-personne (task-648 en done-) → develop @643dc4df ;
> `client-mobile` même branche → develop @3e83a076 ; `dtos-mss` même branche → develop @ec92661a ;
> `client-angular` même branche → feature/nova-mss-weda-integration @8691cb8e.

- `api-mail` (pushed) : fix/hpf-task-651-ia-couper-correct-text-et-corriger-le — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-651-ia-couper-correct-text-et-corriger-le
- `client-blazor` (pushed) : fix/hpf-task-651-ia-couper-correct-text-et-corriger-le — créée par /develop : le repli de la dictée perdait le texte (« Points de vigilance » : « si ce n'est pas
  le cas, le signaler et ajouter le dépôt ») — https://github.com/codengine-technologies/HealthPlatform.Client/tree/fix/hpf-task-651-ia-couper-correct-text-et-corriger-le

## Mutation log

**Mutation : 80,9 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `0aa98a8f` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 7 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 605 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/AiController.cs` | 18 | 6 | 0 | 75,0 % | 0 |
| `src/Application/Services/Implementation/SpellingCorrectionService.cs` | 20 | 3 | 0 | 87,0 % | 0 |

Non mutés, faute de classe de tests liée dans le projet de tests de leur couche : `src/Application/Extensions/TextCorrectionSwitchExtensions.cs`.

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Constants/FeatureFlags.Descriptions.cs`, `src/Application/Constants/FeatureFlags.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Services/Implementation/SpellingCorrectionService.cs` (3).

Mutants statiques, hors score (verdict instable) : `src/Application/Constants/FeatureFlags.Descriptions.cs` (41).

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des méthodes touchées) : 9.

## Timings

*(généré par `tools/timing/report.sh --task task-651 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| /develop | ok | 29 min 33 s | 3 (1 min 26 s) | 12 (50 min 06 s) | — | client-blazor 1B/3T, api-mail 2B/9T |
| /review-code | ok | 0.1 s | — | — | — | — |
| /sonar | ok | 18 min 15 s | 1 (1 min 18 s) | 8 (48 min 14 s) | 2 (1 min 26 s) | 1 itération(s), api-mail 1B/8T |
| /mutation | ok | 10 min 13 s | — | — | — | mutation ×1 (10 min 06 s) |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 30 s | — | — | — | e2e ×2 (3 min 12 s) |
| /review | ok | 1 min 08 s | — | — | — | — |
| /tech-writer | ok | 26 s | — | — | — | — |
| **Total cycle** | | **1 h 03 min** | **4 (2 min 44 s)** | **20 (1 h 38 min)** | **2 (1 min 26 s)** | |

Autres commandes mesurées : lint ×1 (16 s), restore ×1 (5.0 s)

## Develop log

- Repos touched : api-mail, client-blazor
- DTOs published : no DTO change ; Interop published : no interop change
- Serena : utilisé (2 recherches : appelants de `AiController.CorrectTextAsync` et de `IAiTextService.CorrectTextStreamingAsync`)
- Commits :
  - api-mail : 840a17e2 fix(ai): ai_text_correction coupe aussi la correction de la dictée, ai_pipeline dit ce qu'il coupe
  - client-blazor : d4d935c chore(deps): Microsoft.Extensions.Validation 10.0.16 ; 2f296d5 fix(mss): la dictée est insérée telle quelle quand sa correction est refusée

### Ce qui change

- **Une seule lecture de l'interrupteur** : `TextCorrectionSwitchExtensions.EnsureTextCorrectionEnabledAsync`, appelée par
  `AiController.CorrectTextAsync` (avant l'ouverture du flux et avant la validation) et par `SpellingCorrectionService.CorrectAsync`.
- **Description d'`ai_pipeline`**, vérifiée dans le code. Il est lu par `AddNewMailConsumer` (indexation et étiquettes), `AiTaggingRecoveryService`
  et la route de résumé (`MailController.GetEmailSummaryAsync`). Aucune lecture dans `AiChatController`, `AiController` (modèles, amélioration
  d'un texte, champs) ni `SearchController` : ils continuent. Coupé, les nouveaux messages ne sont plus indexés : la recherche
  sémantique ne les retrouve pas par le sens, la description le dit.
- **Description d'`ai_text_correction`** complétée : elle couvre désormais la dictée. `docs/feature-flags.md` régénéré par la commande de la règle 5.

### Repli de la dictée Blazor, relu : il perdait le texte

`HttpRequestService.PostStreamingSseAsync` journalise un refus et rend une séquence **vide**, sans exception. Le repli de
`OnSpeechRecognized`, écrit dans le `catch`, ne s'exécutait donc pas : rien n'était inséré. **client-blazor ajouté à la task**, comme le
prévoit la fiche. Correctif : sans texte corrigé, le texte dicté est inséré tel quel, encodé en HTML (« < » reste visible). La trace Debug
d'`AiService`, qui écrivait chaque morceau du texte corrigé dans la console, n'en garde que la longueur.

- `develop` de client-blazor ne se construisait plus à cause d'une alerte de sécurité (GHSA-rqwp-67g9-2w53) : épinglée par le commit d4d935c,
  avec `Microsoft.Extensions.DependencyInjection.Abstractions` en 10.0.16 (exigé par le paquet corrigé).
- Le paquet DTO 533.0.0 **existe** sur le flux, contrairement à ce que concluait `questions/task-530.md` : la VM ne déclare pas la source
  `github` pour ce dépôt. Restauré avec `--configfile ../../Api/Mail/nuget.config`. La remise à niveau des DTO de Blazor reste hors périmètre.

### Comportement → test → preuve rouge

| Comportement | Test | Rouge vu |
|---|---|---|
| Coupé : aucun appel au fournisseur, refus identique à `correct-spelling` (statut, type de contenu, type, titre, détail, code) | `DictationCorrectionSwitchIntegrationTests.CorrectText_WhenTheFlagIsOff_IsRefusedAsCorrectSpelling_AndNothingReachesTheProvider` | code d'avant : `Assert.Empty` (le texte était reçu par le faux fournisseur) ; mutation M2 (autre motif de refus) : `Assert.Equal` sur le refus |
| Coupé, texte vide : refusé par l'interrupteur, comme `correct-spelling` | `…CorrectText_WhenTheFlagIsOff_ABlankText_IsRefusedByTheSwitch` | code d'avant : 400 au lieu de 404 |
| Ouvert : le texte corrigé arrive comme avant | `…CorrectText_WhenTheFlagIsOn_StreamsTheCorrectedText` | mutation M1 (garde qui refuse toujours) : 404 au lieu de 200 |
| Blazor, refus : texte dicté inséré tel quel | `NewMailComponentDictationFallbackTests.ARefusedCorrection_InsertsTheDictatedTextAsIs` (vrai `AiService`, 404 HTTP) | code d'avant : aucune insertion (`Assert.Single`, collection vide) |

- Preuve déplacée : `ReglagesTestsRouges.cs.txt`, `RougeReglages_E1_CorrectionCoupee_LeTexteNePartPasALIA` →
  `tests/mss.mail.integration.tests/Api/DictationCorrectionSwitchIntegrationTests.cs`
  (`CorrectText_WhenTheFlagIsOff_IsRefusedAsCorrectSpelling_AndNothingReachesTheProvider`). Renforcée : la preuve d'origine simulait
  `IAiTextService` ; ici le service est réel et seul le fournisseur de chat est simulé, comme le demande la DOD.
- Tests existants adaptés (interrupteur ouvert) : `AuditImputationIntegrationTests`, `AiFreeTextOutOfLogsIntegrationTests`, `AiControllerTests`,
  `AiControllerCoverageTests`.

### Contrôles

- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante, antérieurs).
- Aide : sans objet (aucune fiche périmée, aucune fiche ne parle de la dictée ; la fonction n'existe que dans Blazor)
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Passe qualité (/simplify) : aucune simplification à appliquer dans les deux dépôts (relue en session, sans sous-agents, diff court)
- Hors dépôt : recopier les deux descriptions dans Flagsmith, en recette et en production (rappelé dans la PR)
- Limite connue, antérieure : un flux interrompu **en cours** de correction laisse dans Blazor le début déjà corrigé, sans le reste.
- Prévention : `conventions/csharp.md`, « interrupteur-lu-par-toutes-ses-routes »
- Suites : client-blazor 500 verts, 2 ignorés. api-mail : unitaires 8 193 verts, 1 ignoré ; intégration 2 035 cas en 4 lots parallèles,
  19 ignorés, 3 explicites non joués, **1 rouge sous charge** :
  `AnnuaireQuotaSharedRedisIntegrationTests.TwoInstances_SimultaneousSearches_NeverGetMoreThanTheBudgetPerSecondTogether` (49 au lieu de 48
  recherches par seconde). Rejoué seul : vert 3 fois sur 3. Test de débit, sans lien avec ce code.
- Green marked : client-blazor. api-mail **non marqué** : une description a changé après la suite (S2 de la revue), /sonar rejoue tout.
- Next step : /review task-651 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Relecteur : `reviewer` (indépendant), diff entier des deux dépôts. Serena : utilisé (4 recherches), complété par `git grep`
- approved at : api-mail `0aa98a8f` (relu à `840a17e2`, plus la seule correction S2), client-blazor `2f296d5c`
- Règle 1b : 4 comportements, 4 tests, 4 preuves rouges (table du `## Develop log`). Aucun manque.
- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
- Aide : sans objet
- DOD e2e : sans objet, ni le web ni le mobile n'appellent cette route

#### Suggestions
- S1 (ligne de branche client-blazor rangée sous `## Timings`) : corrigée
- S2 (la dictée corrigée n'existe que dans Blazor, la description ne le disait pas) : corrigée, document régénéré
- S3 : **ordre de livraison**. api-mail livré avant client-blazor avec l'interrupteur coupé ferait perdre la dictée Blazor : à rappeler dans la PR

#### Arbitrage humain
- Aucun

### Passage 2 (validation finale) — APPROVED

- Aucun code postérieur à l'approbation : api-mail `0aa98a8f`, client-blazor `2f296d5c`. Les deux branches sont à jour de `develop`.
- Build + tests : vert de /sonar réutilisé (api-mail), vert de /develop réutilisé (client-blazor)
- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
- Aide : sans objet
- E2E : vert, socle + 0 scénario créé, deux voies jouées

## Sonar log

Analyse jouée le 2027-01-02 sur la branche de la task (build Release, couverture OpenCover des cinq projets de tests). Une itération, aucun correctif nécessaire.

| KPI | Baseline | Final |
|---|---|---|
| Quality Gate | OK | **OK** |
| Nouvelles issues | 0 | **0** |
| Couverture du code nouveau | 97,8 % | 97,9 % |
| Lignes nouvelles non couvertes | 25 | 23 |
| Couverture globale | 97,6 % | 97,6 % |
| Bugs | 11 | 11 |
| Vulnérabilités | 4 | 4 |
| Security hotspots | 0 | 0 |
| Code smells | 9 | 9 |
| Duplication | 0,2 % | 0,2 % |
| Notes fiabilité / sécurité / maintenabilité | C / D / A | C / D / A |

- **Phase 1 (code nouveau)** : verte d'emblée. L'extension partagée et le service de correction n'ont aucune ligne non couverte.
- **Phase 2 (dette ancienne)** : non jouée. Les bugs et vulnérabilités restants précèdent la task (sessions IMAP, scripts de mesure) et sont hors de son périmètre.
- **Suite complète verte sur le code final** : unitaires 473 + 5 313 + 801 + 1 606 (1 ignoré) ; intégration 2 035 cas en quatre lots, dont 19 ignorés, 0 échec. Trois cas à identifiant aléatoire, que le filtre des lots laisse de côté, ont été joués à part avec leur classe (9/9). Le test de débit de l'annuaire, rouge une fois sous charge pendant `/develop`, est vert ici.
- api-mail marqué vert (`Tools/green/green.py`).

## Lint log

- skipped — no angular change

## Lint mobile log

- skipped — no mobile change

## E2E log

Socle + 0 scénario créé.

| Voie | Déclencheur | Résultat | Durée |
|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) : 0 flaky, 0 rouge, 0 quarantaine | 3 min 11 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) : 0 rouge, 0 quarantaine | 3 min 09 s |

- Phases : mobile — montage 131 s, suite 46 s, parité 0,4 s, démontage 1,6 s ; angular — suite 56 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé)
- Quarantaines : aucune. Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun (ni client-mobile ni client-angular ne changent)
- Démontage : complet, aucun conteneur e2e résiduel ; ports signalés occupés juste après le démontage, vérifiés libres ensuite



**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/479 (`awaiting-human-merge`)
- client-blazor : https://github.com/codengine-technologies/HealthPlatform.Client/pull/98 (`awaiting-human-merge`), à livrer avant ou avec api-mail
