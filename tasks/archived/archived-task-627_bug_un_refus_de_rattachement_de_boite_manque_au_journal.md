# task-627 — [BUG] Un refus de rattachement de boîte manque au journal

**Repos**: api-mail
**Couloir**: forge-3
**Reprises**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-4b4137610f051050 (P2)
**Contre-analyse**: élargie — 2026-12-27 (mineur, occasionnel) ; décision humaine du 2026-12-27 : développer

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Une personne essaie d'ajouter une boîte MSSanté à son compte. L'opérateur refuse, car elle n'y a pas accès. Ou bien la
boîte est déjà rattachée.

### Le problème

L'écran affiche bien le refus, mais le journal n'en garde aucune trace. D'autres refus, eux, y figurent.

### Le risque pour vous

Vous ne pourriez pas retrouver qui a essayé d'ouvrir une boîte sans y avoir droit. Aucun accès n'est donné à tort.

### Le comportement attendu

Toute tentative de rattachement refusée figure une seule fois au journal, au nom de son auteur, avec le motif.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Compléter la règle posée par task-171 (« un rattachement refusé est un événement d'audit ») pour les deux refus qu'elle ne
couvre pas.

## Périmètre

`MailboxManagementService.AttachCoreAsync`, sur `origin/develop` d'api-mail (`5251ebb8`) :

| Refus | Tracé aujourd'hui ? |
|---|---|
| Pas de session PSC (l. 107-110) | oui |
| Identité PSC d'un autre compte (l. 117-120, 167-170) | oui |
| Rôle refusé par l'Annuaire Santé (l. 125-129) | oui |
| **Opérateur : accès refusé, domaine inconnu ou serveur injoignable** (l. 135-145) | **non**, seulement un journal applicatif |
| **Boîte déjà rattachée** (l. 172-173) | **non** |

**Hors de la task** :
- la ré-authentification d'une boîte, déjà tracée en succès comme en échec (`MailServerAuthRetry`, l. 423) ;
- l'adresse vide (l. 95-99), une saisie incomplète et non une tentative d'accès ;
- l'Annuaire Santé indisponible (503) : aucune décision n'a été prise ;
- les écrans, qui affichent déjà ces refus.

`api-mail` seul : ni l'écran ni le contrat ne changent, donc aucun scénario e2e nouveau.

## Contre-analyse (2026-12-27)

- **Q1, déclencheur** : une saisie refusée par l'opérateur, ou répétée. Aucune panne nécessaire. Fréquence :
  **occasionnel**.
- **Q2, écran** : le refus s'affiche déjà. Le manque ne se voit que dans le journal. Gravité **mineur** : aucun accès indu, et
  un refus n'est pas un acte sur la boîte.
- **Q3, voisins** : la fiche ne citait que « déjà rattachée ». Le refus de l'opérateur est le plus utile à retrouver : c'est
  la tentative d'ouvrir une boîte sans droit.
- **Q4, chemin sensible** : le journal d'une boîte est lu par toutes les personnes qui y sont rattachées. Voir R3.
- **Q5, preuve** : test unitaire sur des doubles. C'est une preuve, pas le test de non-régression.

Issue de la matrice : **task**. Verdict : **élargie**.

## Règles métier

- **R1** — Une tentative refusée laisse **une seule** trace d'échec `MailboxAttached`, avec le code du refus, la voie
  (« Mes boîtes » ou délégation) et l'auteur réel (règle 14).
- **R2** — « Déjà rattachée » se rapporte à la boîte **visée**, avec le rôle que la personne y a.
- **R3** — Un refus de l'opérateur n'est pas un acte sur la boîte **ouverte** à ce moment-là, qui peut être partagée. Il
  suit le même rangement que les refus déjà tracés, et l'adresse visée n'y est **pas** écrite.
- **R4** — Une requalification réussie depuis « Mes boîtes » (`RequalifyFromDirectoryAsync`) reste un succès : aucune trace
  de refus en plus.

## Résultat observé

La seconde saisie d'une boîte déjà rattachée ne laisse aucune trace. Preuve BugHunter sur `229d86c6` :
`Assert.Equal() Failure — Expected: 1, Actual: 0`.

## Critères d'acceptation

1. Accès refusé par l'opérateur : réponse 400 inchangée, une trace d'échec portant le code du refus. Même chose pour un
   domaine inconnu et un serveur injoignable, chacun avec son propre code.
2. Boîte déjà rattachée : réponse 409 inchangée, une trace d'échec rapportée à la boîte visée.
3. Requalification depuis « Mes boîtes » : une trace de succès, aucune trace d'échec.
4. Les trois refus déjà tracés gardent exactement une trace.
5. Rien n'est écrit au registre des boîtes après un refus.

## Pistes de correction

- Passer par le chemin existant (`Refused`, `TraceMailboxAttachRefused`), sans nouveau type d'action : l'énumération est
  recopiée à la main dans les clients.
- « Déjà rattachée » rend aujourd'hui le code `NotAttached` (l. 173), qui dirait le contraire au journal. La trace doit
  porter un code juste. Avant de changer le code **renvoyé**, vérifier ce que lisent les clients
  (`contract_impact.py check`) ; à défaut, ne corriger que la trace.
- `AuditService.Trace` rattache par défaut une trace à la boîte ouverte (`TenantId`, `MailboxAddress`). Pour « déjà
  rattachée », poser la boîte visée et le rôle, comme le fait `Attached` (task-312, task-594).

## Definition of Done

- [x] Build et suite complète d'api-mail verts.
- [x] Test d'intégration de bout en bout de `POST /api/v1/account/mailboxes`, accès refusé par l'opérateur : 400, et une
      seule trace d'échec relue au journal avec son code et son auteur, vu rouge (règle 1b).
- [x] Test d'intégration de bout en bout, boîte déjà rattachée : 409, et une seule trace d'échec rapportée à la boîte visée,
      vu rouge (règle 1b).
- [x] Test d'intégration à deux personnes : la tentative refusée d'une personne porte son nom, jamais celui du titulaire
      (règle 14).
- [x] Tests unitaires : domaine inconnu, serveur injoignable, requalification réussie, et les trois refus déjà tracés, avec
      exactement une trace chacun.
- [x] L'adresse visée n'apparaît ni dans la trace d'un refus de l'opérateur, ni dans les journaux applicatifs.
- [x] Prévention (règle d'or) : un test qui parcourt toutes les valeurs d'`AttachMailboxStatus` et rougit si l'une d'elles
      n'est ni tracée ni exclue avec une raison.

## Manual Test Plan

Monter la task sur le poste : `/recette task-627`. Ouvrir weda2 avec le compte de test.

1. « Ajouter une BAL déléguée » : saisir une adresse à laquelle le compte n'a pas droit. Le refus s'affiche comme avant.
2. Saisir l'adresse d'une boîte déjà rattachée en délégation : « Cette messagerie est déjà rattachée à votre compte. »
3. Ouvrir le journal de cette boîte : une ligne d'échec pour l'étape 2, à votre nom.
4. Refus de l'étape 1 : il se lit au même endroit que les refus déjà tracés, à votre nom, avec son motif et sans l'adresse.

⚠️ Une seule tentative à l'étape 1 : des échecs répétés peuvent verrouiller le compte chez l'opérateur.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de traçabilité d'une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — comportement existant rétabli
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : inchangé — session Pro Santé Connect exigée, sonde de l'opérateur inchangée
- **Habilitations** : inchangé — mêmes refus, mêmes rôles
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : concerné — échec de rattachement ajouté pour deux motifs ; durée de conservation de `MailboxAttached` inchangée
- **Consentement patient** : non applicable — aucune donnée de patient
- **Référentiels métier** : aucun
- **MSSanté** : inchangé — aucune sollicitation supplémentaire de l'opérateur
- **Sécurité / confidentialité** : concerné — l'adresse visée n'est pas exposée au journal d'une autre boîte (R3)
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — journal existant, aucune donnée nouvelle

## Traçabilité

BH-4b4137610f051050, constaté sur api-mail `229d86c661bf50fcd59490f50f394a4045422a98`. Test
`BugHunterConflitRattachementTests.LaNouvelleSaisieDUneBoiteDejaRattacheeLaisseUneTraceDeRefus`, vu rouge deux fois. Il
reste sur le poste (`Tools/bughunter/state`, non versionné) : `/develop` écrit ses propres tests.

## Branches

> **Pré-flight** : bascule de `api-mail` chore/hpf-task-614-tests-manquants-du-rattachement-patient (task-614 en archived-) → develop @5251ebb8.

- `api-mail` (pushed) : fix/hpf-task-627-bug-un-refus-de-rattachement-de-boite — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-627-bug-un-refus-de-rattachement-de-boite

## Develop log

- **api-mail** : `9097eeec` fix(mail) — poussé, suite complète verte (9 755 verts, 0 rouge, 19 ignorés), vert marqué.
- **Contrats** : aucun DTO changé. `contract_impact.py check` : `api-mcp` aucun impact, `client-mobile` aucun impact,
  `client-angular` aucun impact.

### Ce qui change

- `MailboxManagementService` : tout refus passe par `Refused`, qui trace le code, la voie et l'auteur. Le refus de
  l'opérateur se range comme les refus déjà tracés et ne nomme pas l'adresse visée (R3).
- « Déjà rattachée » relit le rattachement et se range dans le journal de la boîte visée, avec le rôle qu'on y a (R2). La
  trace n'y nomme pas la boîte que l'auteur avait ouverte. Relecture impossible : refus rendu et tracé quand même.
- Code du journal : `MAILBOX_ALREADY_ATTACHED`, propre à api-mail. La réponse 409 ne porte pas de code : rien ne change pour
  les clients.
- `MssAccountOnboardingService` : la sonde écrivait l'adresse visée en clair aux journaux applicatifs (domaine inconnu,
  exception IMAP entière). Elle écrit un pseudonyme et le type d'exception. La pile d'une erreur inattendue de la sonde
  n'est donc plus journalisée.

### Preuves rouges

- Avant tout correctif : 8 tests unitaires sur 11 rouges (`Assert.Single() … empty`), 5 cas d'intégration sur 5 rouges
  (aucune trace `MailboxAttached` au journal), réponses 400 et 409 déjà bonnes.
- Trace corrigée, journaux pas encore : 2 cas d'intégration rouges sur la seule assertion d'adresse (`AUTH_FAILED`,
  `MAILBOX_NOT_FOUND`).
- Garde `SensitiveLogTemplateScanTests` élargi : rouge sur la seule ligne `'{email}'`, vert après.
- Trois tests déjà verts avant le correctif, prouvés par mutation : adresse vide tracée (1 rouge), refus en plus d'une
  requalification (6 rouges), double trace sur conflit d'identité (1 rouge).

### Passe qualité

`/simplify` : faite en ligne, sans les quatre agents du skill (la consigne du run interdit les sous-agents non demandés).
Aucun nettoyage appliqué. `AllLogCapture` non réutilisé : capture statique réservée à la collection « UseCases ». Contrôles
mécaniques : aucun résultat.

Serena : utilisé (3 recherches)
frontend-design : sans objet

### Prévention

- `MailboxAttachRefusalAuditTests.EveryAttachStatus_LeavesExactlyOneTrace` : une issue sans scénario rougit.
- Garde des journaux élargi aux gabarits `[LoggerMessage]` en minuscule.
- `conventions/csharp.md` : `gabarit-de-journal-sans-adresse` (4), `trace-role-de-la-boite-visee` (2).

### Hors périmètre, signalé

CODE-060 : les traces de **succès** (rattachement, boîte par défaut) restent rangées sous la boîte ouverte. Choix produit de
l'humain, non traité ici.

### DOD

Tous les points sont couverts par les tests ci-dessus. Le test à deux personnes est
`AnAttachRefusedToTheDelegate_IsReadByTheHolder_UnderTheDelegatesName`.

### Reprise 1 après /review

Commit `06879239`.

- **B1** — tests d'intégration ajoutés. `AnAttachWithoutPscSession_…` : 401, une trace, voie, auteur au nom du titulaire hors
  ligne. `AnAttachWithAnIdentityOfAnotherAccount_…` (compte neuf) : 409, une trace, voie et auteur, refus du registre après
  la sonde. Rouges par mutation (détail remis à nul : `Actual: null`).
- **Trou trouvé par B1** — compte ancré sur une autre identité : la requête réelle est refusée en 409 par
  `UserContextEnricherMiddleware`, avant le service, **sans aucune trace**. La fiche la croyait tracée (l. 117-120, garde
  que HTTP n'atteint pas). Le middleware trace désormais ce refus comme son voisin (session d'un autre compte). Rouge avant
  (`Assert.Single … empty`), vert après. La demande n'y est pas lue : la trace porte l'auteur et le code, pas la voie. Elle
  n'a pas de boîte, car aucune n'est ouverte : elle est au journal, mais aucun écran ne la montre.
- **S1** — la panne inattendue journalise les types (exception et cause) et la pile, jamais les messages. Rouge puis vert.
- **S2** — `INVALID_EMAIL` ajouté à la théorie unitaire : une saisie mal formée est une tentative, tracée.
- **S3** — l'annulation de l'appelant remonte (499) et ne laisse plus de « serveur injoignable ». Un délai interne reste
  « injoignable ». `AnAttachAbandonedDuringTheProbe_…` et un test unitaire, rouges puis verts.
- Relecture du correctif : les deux autres appelants de la sonde (verrou d'accès, ré-authentification) rendaient déjà la main
  à une requête abandonnée. Ils n'écrivent plus non plus un refus faux.

- **Validation** — build 0 erreur. Suite complète : domain 432, infrastructure 773, api 1 556, intégration 1 798, verts du
  premier coup. Application : **rouge deux fois**, un test différent à chaque fois
  (`AcquireSmtpSlotAsync_WhenCancelledAsTheSlotIsGranted…`, `LockImapFolderAsync_WhenCancelledAsTheLockIsGranted…`), puis
  5 204 verts deux fois de suite, sur le même code. Tests instables préexistants, déjà notés par cinq tasks (376, 532, 537,
  584, 620) : ils libèrent le verrou puis annulent, et échouent quand l'attente se termine entre les deux. Le gestionnaire de
  session n'est pas dans le diff. **À corriger par une task dédiée.**

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer`, sur `9097eeec`. Contrats : `api-mcp`, `client-mobile`, `client-angular` aucun impact.
Serena : utilisé (3 recherches), complété par git grep.

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Refus de l'opérateur (3 codes) : 400, une trace, sans l'adresse | `AnAttachRefusedByTheOperator_…` | oui, trace puis adresse |
| Refus du délégataire, à son nom | `AnAttachRefusedToTheDelegate_…` | oui |
| Déjà rattachée : 409, journal de la boîte visée | `AnAttachOfAMailboxAlreadyAttached_…` | oui |
| Session absente, identité d'un autre compte : voie et auteur au journal | **aucun** | **non** (B1) |

#### À corriger par la reprise

- **B1 (bloquant)** — `MailboxManagementService.cs:109`, `:119`, `:170` : la trace porte désormais la voie et l'auteur, sans
  test d'intégration. Ajouter : sans session PSC (401, une trace, voie, auteur absent) et compte ancré sur une autre identité
  (409, une trace, voie et auteur), vus rouges.
- **S1** — `MssAccountOnboardingService.cs` : la sonde ne journalise plus la cause d'une panne inattendue. Ajouter le type de
  l'exception interne et la pile, sans le message.
- **S2** — adresse mal formée : tracée désormais (`INVALID_EMAIL`), sans test qui fixe ce choix.
- **S3** — requête abandonnée pendant la sonde : tracée « serveur injoignable » alors que l'opérateur n'a rien refusé. Laisser
  remonter l'annulation.

#### Arbitrage humain

Aucun.

#### Signalé, hors périmètre (préexistant)

- **S4** — `RedisAuditSpillStore` et `NullAuditSpillStore` journalisent `{UserId}`, une adresse en clair, quand l'audit est
  saturé. Task à ouvrir.

### Passage 2 (revue anticipée) — APPROVED

`approved at` : api-mail `06879239`. Relecteur : agent `reviewer`. Contrats : `api-mcp`, `client-mobile`, `client-angular`
aucun impact. Serena : utilisé (3 recherches), complété par git grep.

| Comportement ajouté par la reprise | Test d'intégration | Preuve rouge |
|---|---|---|
| Sans session PSC : 401, une trace, voie et auteur | `AnAttachWithoutPscSession_…` | mutation |
| Identité d'un autre compte, refus du registre : 409, une trace | `AnAttachWithAnIdentityOfAnotherAccount_…(false)` | mutation |
| Compte ancré ailleurs, refus du middleware : 409, une trace | `AnAttachWithAnIdentityOfAnotherAccount_…(true)` | avant correctif |
| Requête abandonnée : aucun refus tracé | `AnAttachAbandonedDuringTheProbe_…` | avant correctif |

B1, S1, S2, S3 corrigés, aucune récidive. Suggestions, non bloquantes :

- **S5** — la garde d'identité du service reste utile : si le registre est injoignable pendant la sélection puis répond, c'est
  elle qui refuse. Ne pas la supprimer comme code mort. (Nuance « HTTP n'atteint pas » du Develop log.)
- **S7** — l'annulation remontée n'a pas de test propre au verrou d'accès. Même ligne de la sonde, déjà prouvée.

#### Arbitrage humain

- **S6** — les deux refus d'identité du middleware (403, 409) portent le code, le compte et le RPPS, mais ni la voie ni le nom :
  la demande n'est pas lue et aucune boîte n'est ouverte. Écart à R1. Recommandation de la forge : l'accepter, ce refus
  n'était pas tracé du tout avant.

### Validation finale — APPROVED

- Aucun code nouveau depuis `06879239` (ni Sonar ni lint n'ont corrigé). Contrats : `api-mcp`, `client-mobile`,
  `client-angular` aucun impact. DOD : tous les points tenus. E2E : vert.
- Synchronisation : fusion d'`origin/develop` sans conflit (`e9df53c7`, task-616 et task-621). Build et suite complète rejoués
  sur ce code : 9 782 verts, 0 rouge, 19 ignorés. Sonar, mutation et e2e datent d'avant la fusion.
- S6 reste à trancher au merge (repris dans la PR).

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,6 % (cible 95 %), 0 issue, 0 hotspot, aucune correction nécessaire.
  Aucun fichier de la task parmi ceux qui ont des lignes non couvertes.
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests : ✓ verts en Release avec couverture, du premier coup (9 763 réussis, 19 ignorés).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,5 % | 97,6 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 94,8 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `06879239` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 9 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 563 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Extensions/AuditServiceExtensions.cs` | 4 | 1 | 0 | 80,0 % | 0 |
| `src/Application/Services/Implementation/MssAccountOnboardingService.cs` | 38 | 2 | 0 | 95,0 % | 0 |
| `src/Application/Services/Mailboxes/MailboxManagementService.cs` | 31 | 1 | 0 | 96,9 % | 0 |

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Api/Middleware/UserContextEnricherMiddleware.cs`, `src/Application/Services/Mailboxes/IMailboxManagementService.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Api/Middleware/UserContextEnricherMiddleware.cs` (8), `src/Application/Services/Mailboxes/MailboxManagementService.cs` (1).

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des méthodes touchées) : 4.

## E2E log

Socle + 0 scénarios créés.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 21 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 19 s |

- Phases : mobile — montage 86 s, suite 42 s, démontage 2 s. angular — montage partagé 88 s, suite 50 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/459 (`awaiting-human-merge`)

## Timings

*(généré par `tools/timing/report.sh --task task-627 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 01 s | — | — | — | — |
| /develop | ok | 54 min 28 s | 8 (3 min 48 s) | 18 (1 h 24 min) | — | api-mail 8B/18T |
| /review-code | ok | 1 min 28 s | — | — | — | — |
| /sonar | ok | 44 min 38 s | 1 (1 min 33 s) | 5 (41 min 05 s) | 2 (1 min 07 s) | 1 itération(s), api-mail 1B/5T |
| /mutation | ok | 9 min 30 s | — | — | — | mutation ×1 (9 min 24 s) |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 10 min 05 s | — | — | — | e2e ×2 (2 min 22 s) |
| /review | ok | 38 min 25 s | 1 (59 s) | 1 (36 min 48 s) | — | api-mail 1B/1T |
| /merge | ok | 7 min 54 s | — | — | — | — |
| **Total cycle** | | **2 h 47 min** | **10 (6 min 21 s)** | **24 (2 h 42 min)** | **2 (1 min 07 s)** | |

## Merged

- 2026-12-28, par `/merge 627 --i-tested`.
- **api-mail** #459 : squash `6a3463a8dad2fbd9456b8255e1cb7db657ce8947`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52325468144
- **Nuit e2e** : 2026-12-28 verte, avant ce merge.
- **Assemblage avec task-625**, jamais joué ensemble avant : build sans erreur et tests verts sur le même arbre que `develop`
  (api 1 559 ; application 842 et intégration 35, ciblés). Suite complète et `/e2e` non rejoués.
- Branche de la task supprimée. Aucune branche staging.
