# task-635 — La notification « biologie anormale » est vraiment envoyée

**Repos**: api-mail, client-mobile, client-angular
**Reprises**: 1
**Couloir**: forge-1
**Dependencies**: task-630
**Type**: fix
**Catégorie**: BUG
**Priorité**: haute
**Epic**: E009

## 🩺 Explication métier — Point de vue du médecin

Dans vos paramètres, vous pouvez activer « Résultats biologiques anormaux » (web) ou « Biologie anormale » (mobile). Vous
pensez alors être prévenu quand un laboratoire signale une valeur anormale. Aujourd'hui, **aucune notification de ce type ne
part jamais** : le résultat arrive comme un message ordinaire.

Après cette task, un résultat signalé par le laboratoire vous prévient, avec un avis qui se distingue des autres.

## Objectif

Le réglage fait ce qu'il annonce, sur le web et sur le mobile, et chaque écran montre l'état réel du réglage.

## Ce qui est établi (lu dans le code, api-mail `a816cb3e`, non reproduit)

- `NewMailNotifier.HandleAbnormalBiologyAsync` n'a **aucun appelant** dans `src`. Son commentaire le dit :
  « not yet wired ». Seul un test unitaire l'appelle.
- Le point d'arrivée d'un nouveau message est `EnrichedMailPersistence.MaybeNotifyNewMailAsync`. Il n'appelle que
  `HandleNewMailAsync`.
- Le tri par personne existe déjà : `NotificationPreferencesFilter`. Mais avec « Uniquement les messages urgents », il
  écarterait l'avis, car l'urgence ne vient que du marquage « important » (`DeriveUrgency`).
- **Piège des clients** : l'ajout du nouveau message à la liste et la mise à jour d'une conversation ne réagissent qu'à l'avis
  « nouveau message » (`inbox.page.ts` ; `mss-mail.component.ts`, `mail-conversation.component.ts`). Un avis de biologie qui le
  remplace ferait disparaître cette mise à jour.
- **Réglage jamais choisi** : le serveur n'envoie rien (`prefs=null`), le web affiche « NON », le mobile affiche activé.

## Règles métier

- **R1** — L'avis part quand un message nouveau porte au moins un résultat **signalé par le laboratoire**. Jamais sur une
  comparaison aux bornes. La règle est celle qui existe (`BiologyInterpretation`), sans en écrire une seconde.
- **R2** — **Un message donne un seul avis par personne.** Biologie anormale activée : avis de biologie. Désactivée, mais
  « nouveaux messages » activé : avis de nouveau message, comme aujourd'hui.
- **R3** — « Uniquement les messages urgents » ne retient jamais l'avis de biologie anormale : la personne l'a demandé à part.
- **R4** — L'avis ne contient ni nom de patient, ni valeur, ni objet du message : il peut s'afficher sur le bureau du poste, à
  la vue d'un tiers. Il dit « Résultat biologique anormal » et le nom ou l'adresse de l'expéditeur. Une valeur critique, au sens du laboratoire,
  est dite « Résultat biologique critique ».
- **R5** — L'avis se distingue à l'œil d'un nouveau message, sur le web et sur le mobile, et pas par la seule couleur.
- **R6** — La liste, les compteurs et la conversation ouverte se mettent à jour comme pour un nouveau message.
- **R7** — Une personne qui n'a **jamais enregistré** de choix reçoit l'avis de biologie anormale. (Décision humaine du 2026-12-29.) Celui des nouveaux messages
  reste coupé, comme aujourd'hui. Un choix déjà enregistré n'est jamais modifié.
- **R8** — Le web et le mobile montrent l'état réellement appliqué par le serveur, y compris quand rien n'a été choisi.
- **R9** — Inchangé : pas d'avis à la première synchronisation, dans les envoyés, brouillons et corbeille, ni pour un message
  envoyé plus de 10 minutes avant. « Bio à acquitter » reste la référence pour ne rien manquer.

**Hors de la task** : notification quand l'application est fermée ; « Son des notifications » ; avis hors de la page
« Messages » sur le mobile ; valeur anormale écrite seulement dans un PDF ou un texte, que l'application ne lit pas.

## Definition of Done

- [x] Build et suites complètes verts dans les trois dépôts.
- [x] Test d'intégration de bout en bout, du dépôt du message au flux d'avis lu par l'abonné : un compte rendu signalé donne
      **un** avis de biologie ; un compte rendu sans signalement donne un avis de nouveau message. Vu rouge (règle 1b).
- [x] Même test pour R2 (biologie coupée, nouveaux messages actifs), R3 et R7, et le cas « tout coupé » : aucun avis. Vu rouge.
- [x] Deux personnes sur la même boîte, aux réglages différents, reçoivent chacune le bon avis.
- [x] Test : le corps de l'avis ne contient ni objet, ni patient, ni valeur (R4). Aucune donnée de santé dans les logs.
- [x] Tests des deux clients : affichage distinct (R5), mise à jour de la liste et de la conversation (R6), état affiché (R8).
- [x] Nouveau scénario `E2E-LIVE-*` (numéro libre au catalogue), requis sur `mobile` et `angular` : un résultat signalé arrive,
      l'avis de biologie s'affiche et la ligne apparaît sans recharger. Socle et scénario verts.
- [x] `E2E-LIVE-001` relu : son compte rendu de test est-il signalé ? Si l'attendu change, sa version monte sur les deux clients.
- [x] Trou du filet : le nouveau scénario est prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Fiches `Api/Mail/docs/aide/reglages.md` et `biologie-acquitter-un-resultat.md` corrigées : elles disent aujourd'hui que le
      réglage est sans effet et qu'aucun avis ne part. `conventions/aide.md` lu avant.

## Manual Test Plan

1. Prendre une boîte de test. Dans « Paramètres », « Notifications », activer la biologie anormale. Ouvrir « Messages ».
2. Depuis une autre boîte de test, envoyer un compte rendu HPRIM (`.hpm`) dont une valeur est signalée.
3. **Attendu** : un seul avis, « Résultat biologique anormal », sans patient ni valeur. Le message apparaît dans la liste.
4. Couper la biologie anormale, garder les nouveaux messages, recommencer : avis ordinaire.
5. Activer « Uniquement les messages urgents » (web) et la biologie anormale : l'avis de biologie arrive quand même.
6. Refaire l'étape 3 sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville — réception de biologie par MSSanté
- **Vague Ségur** : hors Ségur — correction d'un réglage existant
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité lue ni affichée par l'avis (R4)
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — seules les personnes connectées à la boîte reçoivent l'avis (règle 14)
- **Interop CI-SIS** : lecture inchangée des comptes rendus CDA et HPRIM ; aucun format modifié
- **Tracé PGSSI-S** : aucun acte nouveau ; l'avis n'est pas une lecture du message. Réception tracée comme aujourd'hui
- **Consentement patient** : non applicable
- **Référentiels métier** : code d'interprétation posé par le laboratoire (règle existante)
- **Hébergement HDS** : inchangé
- **AIPD / impact RGPD** : inchangé — l'avis de biologie porte moins de données que l'avis actuel

## Branches

> **Pré-flight** : bascule de `api-mail` feat/hpf-task-630-aide-fiches-de-documentation-livrees (task-630 en done-) → develop @2f2d5168.

- `api-mail` (pushed) : fix/hpf-task-635-notification-biologie-anormale-envoyee — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-635-notification-biologie-anormale-envoyee
- `client-mobile` (pushed) : fix/hpf-task-635-notification-biologie-anormale-envoyee — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-635-notification-biologie-anormale-envoyee
- `client-angular` (pushed, TFS) : fix/hpf-task-635-notification-biologie-anormale-envoyee — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touched : api-mail, client-mobile, client-angular. DTOs published : no DTO change. Interop published : no interop change.
- **Conception** : un message porteur d'un résultat signalé est diffusé **une** fois à la boîte, comme avis de biologie qui
  transporte l'avis ordinaire (`MailNoticeBroadcast`, enveloppe interne aux réplicas). Les réglages de chaque personne
  choisissent à la livraison (`NotificationPreferencesFilter`) : un seul avis par personne (R2). La règle de signalement est
  l'existante (`IsFlagged` et `BiologyInterpretation`), sans seconde règle (R1).
- **Jamais choisi (R7, R8)** : une seule source, `NotificationPreferencesFilter.NeverChosen()`, appliquée à la livraison et servie
  par `GET settings`. Les replis des deux clients portent les mêmes valeurs.
- **Sans patient ni valeur (R4)** : le corps est l'expéditeur seul. Une adresse patient, qui porte l'INS, devient
  « Mon espace santé ». Le journal ne dit plus la nature de l'avis (elle dirait que ce message porte un résultat anormal).
- **Clients** : avis de biologie distinct sans la couleur (mobile : icône et titre ; web : signe ⚠ et intitulé, plus longtemps à
  l'écran) ; liste et fil ouvert suivent les deux avis.
- **Preuves rouges** :
  - Intégration (`FolderOperationsEndToEndTests.AbnormalBiologyNotice`, 7 cas, dépôt IMAP → flux SSE) : 6 rouges sur le code
    d'avant. Le 7ᵉ, « tout coupé », était vert par défaut : prouvé par mutation (réglage de biologie ignoré → rouge). 7 verts.
  - Unitaires clients : 4 rouges par client avant le code, puis verts.
  - Non-fuite du journal : 2 tests rouges par mutation (`kind=AbnormalBiology`), puis verts.
  - e2e : E2E-LIVE-002 rouge sur les **deux** clients sans le classement serveur (l'avis ordinaire arrive, celui de biologie
    jamais) ; E2E-LIVE-001 v2 et E2E-LIVE-002 v1 verts avec le correctif.
- **E2E-LIVE-001 relu** : son compte rendu porte un résultat signalé « L ». Il affirmait l'avis ordinaire, donc figeait le
  défaut : version 2 sur les deux clients. L'avis ordinaire est désormais affirmé par la première moitié de E2E-LIVE-002.
- Contrat (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Passe qualité (/simplify) : faite en ligne sur les quatre angles, sans les quatre sous-agents du skill (consigne du worker : pas
  de sous-agent). Appliqué, api-mail : avis construit après le contrôle de fraîcheur. Rien à changer dans les deux clients.
- frontend-design : appliqué (avis temps réel mobile et web) ; jetons existants, aucun écran créé, donc pas de référence Stitch.
- Aide : fiche mise à jour (reglages, biologie-acquitter-un-resultat)
- Serena : utilisé (4 recherches, appelants d'api-mail après le code) ; git grep avant.
- **À savoir au merge** :
  - une personne qui a déjà enregistré n'importe quel réglage sur le web a pu y enregistrer « biologie anormale : NON » sans l'avoir
    choisi : l'écran enregistre tous ses réglages d'un bloc. R7 interdit d'y toucher ; la fiche d'aide le dit.
  - constaté, hors périmètre (R9) : la fenêtre de 10 minutes lit une heure locale comme une heure UTC. Sur un serveur hors
    UTC, elle est décalée d'autant.
- Commits : api-mail `b684f905`, `56bdece0` ; client-mobile `558e7d7` ; client-angular `234a5c62`.
- Local build : verts (0 erreur) dans les trois dépôts.
- Local tests : api-mail domaine 432, application 5239 (1 ignoré), infrastructure 779, API 1587, intégration 1868 (19 ignorés, tous
  préexistants : IA réelle, Annuaire réel, mesures) ; mobile 2617 ; Angular 13 lots.
  - Instables connus, hors task : `MailClientSessionManagerCoverageTests.*_WhenCancelledAsTheLockIsGranted_*` (course entre
    annulation et libération). Un rouge sur deux passages du projet application, vert au troisième, code identique.
- Green marked : api-mail, client-mobile, client-angular.
- DOD self-check : 10/10, scénario et preuves rouges ci-dessus ; socle rejoué par /e2e.
- Next step : /review task-635 --code


### Reprise 1 après /review

- **B1** : la nature de l'avis sort des trois journaux restants (courtier, contrôleur du flux). Tests
  `SseNotificationBrokerTests.Publish_ABiologyNotice_IsLoggedWithoutItsNature` et
  `NotificationsControllerTests.Stream_ADeliveredBiologyNotice_IsLoggedWithoutItsNature`, rouges avant. La ligne Debug « aucun flux
  ici » n'est atteignable que dans une course : corrigée, sans test. Prévention : `conventions/csharp.md`,
  « valeur-devenue-sensible-tous-les-journaux ».
- **S1** : le mobile ne refiltre plus ; il affiche l'avis choisi par le serveur et ajoute la ligne. 2 tests (un par nature), rouges avant.
  Ils remplacent les deux tests qui figeaient le refiltrage local.
- **S3** : `UserSettingsRepositoryCacheTests.GetSettingsAsync_CachedEntryWithoutNotificationPreferences_ServesWhatApplies`, rouge par
  mutation (repli retiré), restauré.
- **S4** : test sur dépôt simulé supprimé. **S6** : commentaire de `MailNoticeBroadcast` corrigé.
- Relecture du correctif : couper un avis depuis le mobile enregistre le réglage, que le serveur relit à chaque réveil du flux ; le
  retrait du filtre local ne rouvre donc rien. Les autres `{Kind}` journalisés d'api-mail ne parlent pas d'avis.
- Commits : api-mail `0f1ea54b`, client-mobile `9a83d8a`. client-angular inchangé.
- Tests : api-mail domaine 432, application 5239 (course connue rouge une fois, verte au rejeu), infrastructure 780, API 1588,
  intégration 1868 ; mobile 2617. Green marked : api-mail, client-mobile.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : `reviewer`. Serena : utilisé (4 recherches abouties), repli git grep pour un symbole et pour les clients mobile et Blazor.
- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : fiche mise à jour (reglages, biologie-acquitter-un-resultat). E2E-LIVE-001 n'avait déjà aucune fiche (non bloquant).
- Règle 1b : signalé / non signalé (`AFlaggedReport_…`), critique (`ACriticalValue_…`), R3 (`UrgentOnly_…`), R7 et R8
  (`APersonWhoNeverChose_…`), deux personnes (`TwoPeopleOnOneMailbox_…`) : rouges avant ; tout coupé (`EverythingTurnedOff_…`) :
  rouge par mutation. Clients : E2E-LIVE-002 rouge sur les deux.

#### À corriger par la reprise

- **B1 (bloquant)** : le journal dit encore quel message porte un résultat anormal. `SseNotificationBroker.cs` (publication, et
  la ligne Debug) et `NotificationsController.cs` (écriture dans le flux) journalisent la nature de l'avis, avec l'uid. Retirer la
  nature, tests vus rouges sur le courtier et le contrôleur, consigne dans `conventions/csharp.md`.
- S1 : `inbox.page.ts` refiltre avec des réglages lus une fois par session : un avis choisi par le serveur est jeté, la ligne avec.
- S3 : repli du cache des réglages (`UserSettingsRepository`) sans test.
- S4 : `UserSettingsNotificationTests.…_WithoutNotificationPreferences_ReturnsNullPreferences` teste un dépôt simulé et affirme
  l'ancien comportement : à supprimer.
- S6 : commentaire inexact de `MailNoticeBroadcast`.

#### Arbitrage humain

- S2 : client-blazor (hors `**Repos**`) n'ajoute la ligne en temps réel que sur `NewMail` : un résultat signalé n'y apparaît
  qu'à l'actualisation périodique. Recommandation : accepter l'écart ici, et ouvrir une petite task Blazor.

#### À dire dans la PR

- S5 : pendant un déploiement mêlant anciens et nouveaux réplicas, une personne qui a coupé la biologie ou n'a jamais choisi peut ne
  recevoir aucun avis (le message arrive bien). Déployer les clients avec l'API, ou avant.

### Passage 2 (revue anticipée) — APPROVED

- approved at : api-mail `0f1ea54b`, client-mobile `9a83d8a`, client-angular `234a5c62`.
- Relecteur : `reviewer`. Serena : utilisé (4 recherches abouties), repli git grep pour un symbole, les journaux et le mobile.
- B1, S1, S3, S4, S6 corrigés, aucune récidive. Règle 1b : aucun manque. Contrat : aucun impact pour les trois consommateurs.
- Aide : fiche mise à jour (reglages, biologie-acquitter-un-resultat).
- Suggestions non bloquantes, à dire dans la PR :
  - N1 (ancien, rendu visible par S1) : sur le mobile, un réglage dont l'enregistrement échoue reste affiché comme enregistré. Une
    coupure faite pendant une perte de réseau n'arrête donc pas les avis.
  - N2 : `NotificationPreferencesFilter` a une raison qui nomme la biologie ; inatteignable aujourd'hui.
  - N3 : un commentaire et un titre de test du mobile parlent encore du filtrage local.

### Passage 3 (validation finale) — APPROVED

- Aucun commit depuis l'approbation : api-mail `0f1ea54b`, client-mobile `9a83d8a`, client-angular `234a5c62`. Rien à relire de neuf.
- Build + tests : vert de /sonar réutilisé (api-mail), verts de /develop réutilisés (client-mobile, client-angular).
- DOD : 10/10. E2E : vert, socle + E2E-LIVE-001 v2 et E2E-LIVE-002 v1 sur les deux clients. Branches à jour avec leur intégration.
- Contrat : aucun impact pour les trois consommateurs. Aide : fiche mise à jour (reglages, biologie-acquitter-un-resultat).
- Conflit attendu au merge, fiches d'aide seulement : PR api-mail 463 (task-636) et 464 (task-633).

## Sonar log

- Analyse sur api-mail `0f1ea54b`, SonarQube 26.12.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,8 % (cible 95 %), 0 anomalie, 0 hotspot, aucune correction nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests : ✓ verts en Release avec couverture, du premier coup (9 907 réussis, 20 ignorés), 9 rapports.
- `conventions/csharp.md` : rien à ajouter au titre de Sonar.

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir, celle d'une task précédente.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 99,4 % | 98,8 % | -0,6 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 84,6 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `0f1ea54b` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 17 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 964 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/NotificationsController.cs` | 5 | 0 | 1 | 83,3 % | 0 |
| `src/Api/Helpers/SseSubscriberPreferences.cs` | 13 | 0 | 0 | 100,0 % | 0 |
| `src/Application/Services/Implementation/NewMailNotifier.cs` | 32 | 3 | 0 | 91,4 % | 3 |
| `src/Application/Services/Implementation/NotificationPreferencesFilter.cs` | 16 | 5 | 0 | 76,2 % | 2 |
| `src/Application/Services/Implementation/SseNotificationBroker.cs` | 4 | 1 | 1 | 66,7 % | 0 |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs` | 7 | 3 | 0 | 70,0 % | 2 |

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Models/MailNoticeBroadcast.cs`, `src/Application/Services/Implementation/SseBackplaneSerializer.cs`, `src/Application/Services/Interfaces/INewMailNotifier.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Services/Implementation/NotificationPreferencesFilter.cs` (3), `src/Application/Services/Implementation/SseNotificationBroker.cs` (8).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, `mss.mail.api.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Application/Services/Implementation/NewMailNotifier.cs:78` | Survived | String mutation | `"sse"` → `""` |
| `src/Application/Services/Implementation/NewMailNotifier.cs:134` | Survived | Conditional (false) mutation | `mail.SentDate.HasValue ? new DateTimeOf…` → `(false?new DateTimeOffset(DateTime.Spec…` |
| `src/Application/Services/Implementation/NewMailNotifier.cs:142` | Survived | Null coalescing mutation (remove right) | `document.BiologyResults ?? []` → `document.BiologyResults` |
| `src/Application/Services/Implementation/NotificationPreferencesFilter.cs:35` | Survived | Boolean mutation | `false` → `true` |
| `src/Application/Services/Implementation/NotificationPreferencesFilter.cs:74` | Survived | String mutation | `"EnableAbnormalBiology=false"` → `""` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:111` | Survived | CoalesceAssignmentExpression to SimpleAssignmentExpression mutation | `…erences ??= NotificationPreferencesFil…` → `…erences = NotificationPreferencesFilte…` |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:144` | Survived | CoalesceAssignmentExpression to SimpleAssignmentExpression mutation | `…erences ??= NotificationPreferencesFil…` → `…erences = NotificationPreferencesFilte…` |

Autres survivants (reste des méthodes touchées) : 7.

## Lint log

- Lint clean sur `mss` et `mss-lib` : 0 erreur, aucun avertissement sur les lignes de la task. Aucune correction, aucun commit.
  Restent des avertissements antérieurs dans les fichiers touchés : `max-lines` (3), `jsdoc/require-example` (2).

## Lint mobile log

- Lint clean : 0 erreur, 0 avertissement. Aucune correction, aucun commit.

## E2E log

Socle + 2 scénarios créés ou montés de version — E2E-LIVE-001 (v2), E2E-LIVE-002 (v1).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 03 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 01 s |

- Phases : mobile — montage 127 s, suite 95 s, parité 1 s, démontage 2 s ; angular — suite 112 s, parité 1 s, même montage.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`0f1ea54b`)
- Quarantaines : aucune dans ce périmètre (E2E-COMPOSE-002, posée côté Angular pour task-350, n'est pas joué ici)
- Divergences ouvertes : aucune dans ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-LIVE-001 | 2 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-LIVE-002 | 1 | headless | Être prévenu d'un résultat biologique signalé par le laboratoire | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/465
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/173
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13003

Label `awaiting-human-merge` sur les trois. Ordre de merge : api-mail d'abord.

## Timings

*(généré par `tools/timing/report.sh --task task-635 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 51 s | — | — | — | — |
| /develop | ok | 22 min 31 s | 13 (6 min 37 s) | 21 (1 h 06 min) | — | api-mail 8B/16T, client-mobile 3B/3T, client-angular 2B/2T |
| /review-code | ok | 2 min 46 s | — | — | — | — |
| /sonar | ok | 20 min 49 s | 1 (1 min 49 s) | 1 (16 min 58 s) | 2 (1 min 20 s) | 1 itération(s), api-mail 1B/1T |
| /mutation | ok | 16 min 12 s | — | — | — | mutation ×1 (16 min 05 s) |
| /lint-angular | ok | 1 min 10 s | — | — | — | — |
| /lint-mobile | ok | 28 s | — | — | — | — |
| /e2e | ok | 4 min 24 s | — | — | — | e2e ×2 (4 min 04 s) |
| /review | ok | 1 min 34 s | — | — | — | — |
| /tech-writer | ok | 22 s | — | — | — | — |
| /merge | ok | 6 min 42 s | — | — | — | — |
| **Total cycle** | | **1 h 17 min** | **14 (8 min 26 s)** | **22 (1 h 23 min)** | **2 (1 min 20 s)** | |

Autres commandes mesurées : lint ×4 (1 min 40 s)

## Merged

- **2026-12-29 16:50 UTC**, sur `/merge 635 --i-tested` de l'humain.
- `api-mail` : `05af298b7b76c4869a0c01892509dcc01c788e9a` (PR #465, squash).
- `client-mobile` : `277f16a9f39294053f0259baadafbb27bceef3f9` (PR #173, squash).
- `client-angular` : `7e9054740f65fafddb1d6625ae49f002900404b2` (PR 13003, squash) sur `feature/nova-mss-weda-integration`.
- Branches distantes et locales supprimées. Aucune branche staging.
- CI de `develop` verte : api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52566852951 (compilation, sans les tests),
  mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52566885331.
- Nuit e2e du 2026-12-29 verte (avant ce merge).
- **À reprendre** : `docs/aide/liste-des-messages.md` (task-632) cite `E2E-LIVE-001` en version 1, le catalogue est en version 2.
