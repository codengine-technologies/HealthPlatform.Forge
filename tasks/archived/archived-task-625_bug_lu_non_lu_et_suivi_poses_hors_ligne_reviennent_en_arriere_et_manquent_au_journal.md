# task-625 — [BUG] « Lu », « non lu » et le suivi posés hors ligne reviennent en arrière et manquent au journal

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-841fe152a511aa7d (P2)
**Contre-analyse**: élargie — 2026-12-27 (majeur, occasionnel) ; décision humaine du 2026-12-27 : développer

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Votre session Pro Santé Connect a expiré, ou votre carte n'est pas là. Vous continuez à trier votre boîte : vous lisez
un courrier, vous en remettez un en non lu, vous retirez le drapeau de suivi d'un troisième.

### Le problème

Sur le moment, l'écran suit vos gestes. Au rechargement, chaque courrier reprend son ancien état. Il le garde même une
fois votre session revenue, alors que le serveur de messagerie, lui, a bien enregistré le geste. De plus, ces gestes
n'apparaissent pas dans le journal de la boîte.

### Le risque pour vous

Vous relisez des courriers déjà lus, ou vous manquez un courrier que vous aviez volontairement remis en non lu. Aucun
courrier n'est perdu.

### Le comportement attendu

Un geste fait hors ligne reste visible après rechargement, puis après le retour en ligne, et figure une seule fois au
journal, à votre nom.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Les quatre gestes unitaires faits hors ligne (« lu », « non lu », « suivi », « suivi retiré ») ont le même effet qu'en
ligne sur la boîte et sur le journal. Seul l'envoi au serveur de messagerie est différé.

## Périmètre

**Dans la task** : les quatre routes unitaires de `MailController`, branche hors ligne.

| Route | Geste mis en file (`origin/develop`, `5251ebb8`) |
|---|---|
| `PUT …/emails/{id}/status/read` | `MailController.cs:1132` |
| `PUT …/emails/{id}/status/unread` | `MailController.cs:1263` |
| `PUT …/emails/{id}/status/flagged` | `MailController.cs:1308` |
| `PUT …/emails/{id}/status/unflagged` | `MailController.cs:1353` |

**Hors de la task** : la suppression hors ligne (`MailController.cs:1397`), les gestes groupés, qui écrivent et tracent
déjà (`EmailFlagService.MarkAndTraceBatchAsync`), et l'envoi hors ligne. `client-mobile` et `client-angular` sont listés
pour le scénario e2e. Aucun changement de contrat attendu.

## Contre-analyse (2026-12-27)

Code relu sur `origin/develop` d'api-mail (`5251ebb8`). Défauts établis par lecture ; seul le retrait du drapeau a été
reproduit, deux fois, par BugHunter.

- **Q1, déclencheur** : le titulaire fait un geste sans session Pro Santé Connect. Seul le titulaire a droit au hors-ligne
  (règle 14). Aucune panne simultanée ni concurrence. Fréquence : **occasionnel**.
- **Q2, écran** (code lu, écran non exécuté) : weda2 change la ligne dès la réponse (`mail-detail.component.ts`,
  `toggleFlag`), sans rien dire de la mise en file. Au rechargement, la liste vient de la base, restée à l'ancien état.
- **Q3, voisins** : la fiche ne citait que le retrait du drapeau. Les quatre routes ont la même branche
  `else { QueueActionAsync(…) }` : ni écriture en base, ni trace. Au rejeu, `PendingActionService.ProcessActionAsync`
  appelle `PropagateFlagChangeAsync`, qui pose le drapeau sur le serveur sans écrire en base ni tracer. Aucune relecture
  corrigeant ensuite la base n'a été trouvée.
- **Journal** : l'acte n'est tracé ni au geste ni au rejeu, alors que les routes déclarent `[TracedInCode]`. La garde
  `EveryControllerActionIsTracedTests` ne le voit pas : le chemin en ligne de la même action trace. C'est un manque à la
  règle 14, d'où la gravité relevée de mineur à **majeur**.
- **Q4, chemin sensible** : file persistée, annulation par geste opposé et rejeu. Voir « Pistes de correction ».
- **Q5, preuve** : test unitaire du contrôleur sur des doubles. C'est une preuve, pas le test de non-régression.

Issue de la matrice : **task**. Verdict : **élargie**.

## Résultat observé

Après « suivi retiré » hors ligne, puis retour en ligne et rejeu, la liste rend toujours le courrier avec son drapeau.
Preuve BugHunter sur `70476868` : `Assert.False() Failure — Expected: False, Actual: True`.

## Critères d'acceptation

1. Hors ligne, chacun des quatre gestes est lu dans la liste **rechargée**, avant tout retour en ligne.
2. Après le retour en ligne et le rejeu, la base et le serveur de messagerie portent le même état.
3. Chaque geste laisse **une seule** trace, au nom de la personne, avec son rôle et la boîte, datée du geste. Le rejeu
   n'en ajoute pas.
4. Deux gestes opposés faits hors ligne (« lu » puis « non lu ») laissent le dernier état demandé en base et sur le
   serveur, et deux traces.
5. « Lu » et « non lu » hors ligne font bouger les compteurs de non-lus comme en ligne.
6. En ligne, rien ne change : même réponse, même trace, même délai.
7. La réponse garde `queued: true` hors ligne.

## Pistes de correction

- Réutiliser l'écriture locale et la trace d'`EmailFlagService`, sans en faire une seconde copie dans le contrôleur.
- Ne pas simplement appeler la méthode en ligne sans regarder : elle lance aussi une propagation immédiate. Sans session,
  celle-ci échouerait et consommerait une des 10 tentatives (`MaxReplayAttempts`). Hors ligne, l'ordre doit seulement
  attendre en file.
- Le rejeu doit continuer de **propager sans enfiler** (`PendingActionService.cs:275-299`, commentaire de task-230) :
  sinon la file ne se vide jamais.
- La trace ne doit pas affirmer une réponse du serveur qui n'a pas eu lieu : dire que l'ordre est en file (task-230).
- **Prévention** : la garde de traçabilité doit voir un chemin non tracé dans une action dont un autre chemin trace. Si ce
  n'est pas raisonnable, un test par branche et une consigne dans `conventions/csharp.md`.

## Definition of Done

- [x] Build et suite complète d'api-mail verts ; build et tests verts des clients touchés.
- [x] Test d'intégration de bout en bout, hors ligne, pour **chacune** des quatre routes `PUT …/status/*` : nouvel état lu
      dans la liste rechargée par l'API, vu rouge (règle 1b).
- [x] Test d'intégration du rejeu : après retour en ligne, base et serveur portent le même état ; cas d'échec : le serveur
      refuse, l'ordre reste en file et l'état local est conservé. Vu rouge (règle 1b).
- [x] Test d'intégration du journal : une seule trace par geste après rejeu, auteur réel et rôle lus, vu rouge. Deux
      personnes sur la même boîte : le titulaire hors ligne et un délégataire en ligne, chacun à son nom (règle 14).
- [x] Test de deux gestes opposés hors ligne : dernier état en base et sur le serveur, deux traces.
- [x] Compteurs de non-lus vérifiés après « lu » et « non lu » hors ligne.
- [x] Aucune donnée de santé dans les journaux applicatifs.
- [x] Scénario E2E-MAIL-008 (premier numéro libre ; prévu : E2E-MAIL-007, ou le premier numéro libre) ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`,
      `angular: requis` : gestes hors ligne, rechargement, retour en ligne, état conservé.
- [x] Trou du filet : scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Prévention de la garde de traçabilité consignée (règle d'or).

## Manual Test Plan

Monter la task sur le poste : `/recette task-625`. Ouvrir weda2, puis le mobile, avec la boîte de test **dont vous êtes
titulaire**.

1. En ligne, repérer trois courriers : un non lu, un lu, un avec le drapeau de suivi.
2. Passer hors ligne : laisser expirer la session Pro Santé Connect, ou se connecter sans elle.
3. Marquer le premier « lu », remettre le deuxième en non lu, retirer le drapeau du troisième.
4. Recharger : les trois nouveaux états sont conservés, le compteur de non-lus est juste.
5. Se reconnecter à Pro Santé Connect, attendre la synchronisation, recharger : rien n'a changé.
6. Ouvrir le journal de la boîte : une ligne par geste, à votre nom.
7. Vérifier dans un autre logiciel de messagerie que les trois états sont identiques.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — comportement existant rétabli
- **INS** : non applicable — aucun trait ni rattachement de patient modifié
- **Authentification PS** : inchangé — le hors-ligne reste réservé au titulaire, l'envoi au serveur exige une session PSC
- **Habilitations** : inchangé — un délégataire ou un membre n'a pas de hors-ligne (règle 14)
- **Interop CI-SIS** : non applicable — aucun échange métier
- **Tracé PGSSI-S** : concerné — lecture et changement de drapeau hors ligne, au nom de leur auteur ; durées de conservation inchangées
- **Consentement patient** : non applicable — aucun partage nouveau
- **Référentiels métier** : aucun
- **MSSanté** : inchangé — mêmes ordres au serveur, seulement différés
- **Sécurité / confidentialité** : inchangé — aucune donnée de santé dans les journaux applicatifs
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement

## Traçabilité

BH-841fe152a511aa7d, constaté sur api-mail `7047686868f29136097d94c79ce1f6eed249e89e`. Test
`BugHunterRetraitDrapeauHorsLigneTests.ApresRejeuDuRetraitLaListeNeSignalePlusLeMessage`, vu rouge deux fois. Il reste sur
le poste (`Tools/bughunter/state`, non versionné) : `/develop` écrit ses propres tests.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-620-bug-biologie-et-mails-du-patient-sans (task-620 en archived-) → develop @5251ebb8 ;
> `client-mobile` même branche (task-620 en archived-) → develop @25fc8c7b ;
> `client-angular` même branche (task-620 en archived-) → feature/nova-mss-weda-integration @4d5f549f.

- `api-mail` (pushed) : fix/hpf-task-625-bug-lu-non-lu-et-suivi-poses-hors-ligne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-625-bug-lu-non-lu-et-suivi-poses-hors-ligne
- `client-mobile` (pushed) : fix/hpf-task-625-bug-lu-non-lu-et-suivi-poses-hors-ligne — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-625-bug-lu-non-lu-et-suivi-poses-hors-ligne
- `client-angular` (pushed, TFS) : fix/hpf-task-625-bug-lu-non-lu-et-suivi-poses-hors-ligne — depuis feature/nova-mss-weda-integration


## Develop log

**Cause** : hors ligne, les quatre routes `status/*` ne faisaient qu'enfiler l'ordre ; ni la base ni le journal n'étaient écrits.

**Correctif** (api-mail)
- `EmailFlagService.MarkOfflineAsync` : enfile l'ordre, écrit l'état local, laisse la trace du geste (« queued offline… »).
- `FlagPropagationService.DeferFlagChangeAsync` : enregistre l'ordre sans lancer de propagation, qui échouerait et userait un essai.
- `PendingActionService.QueueOfflineGestureAsync` : le dernier geste remplace l'opposé en file au lieu de s'annuler avec lui.
- `MailRepository.UpdateReadStateAndFolderUnreadCountAsync` : l'état lu et le compteur du dossier bougent ensemble, seulement si l'état change.
- `ConnectionController` : le rejeu ne déclare plus `MailFlagChange`, la trace est au geste.
- En ligne : chemin inchangé.

**Preuves rouges** (code d'avant)
- Garde `EveryActionDeclaredTracedInCode_EmitsTheActOnlineAndOffline` : rouge, les 4 routes « hors ligne » nommées.
- `FolderOperationsEndToEndTests.OfflineFlags` : 9 rouges sur 9, chacun sur son assertion ; 9 verts après correctif.
  Couvre les 4 gestes (liste rechargée, compteur, rejeu, serveur, une trace), 2 paires d'opposés, le geste répété,
  le refus du serveur au rejeu, le titulaire hors ligne avec le délégataire en ligne.
- E2E-MAIL-008 v1 : rouge sur les deux clients (« rechargé hors ligne, le message est toujours lu »), contrôleur d'avant
  remis en place ; vert sur les deux après restauration et recompilation.

**Identifiant e2e** : E2E-MAIL-007 est pris par task-616, le scénario est E2E-MAIL-008.
**Banc** : `setPscSession` (retire le RPPS du bypass) dans les deux suites ; `message --flags` relit les drapeaux en IMAP.
**Synchronisation** : `origin/develop` (task-616, task-621) et `feature/nova-mss-weda-integration` (task-616) fusionnés sans conflit.
**Contrats** (`contract_impact.py check`) : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.
**Serena** : utilisé (2 recherches : appelants de `QueueActionAsync` et de la nouvelle écriture), le reste par git grep.
**frontend-design** : sans objet (aucun gabarit, style ni libellé modifié ; côté clients, seuls les tests e2e changent).
**Passe qualité** : diff relu en ligne sur les 4 angles, sans sous-agent (consigne du pilotage) ; aucun cleanup appliqué.
**Prévention** : garde des branches en ligne / hors ligne, `conventions/csharp.md`, « Trous du filet » de `conventions/e2e.md`, CODE-061 passé en task.
**Écart connu, hors périmètre** : la suppression hors ligne n'est tracée qu'au rejeu (`KnownUntracedModeBranches`).

**Validation**
- api-mail `d6c79374` : build 0 erreur ; application 5 206, domain 432, infrastructure 773, api 1 559, intégration 1 809 verts, 0 échec
  (19 sautés). Intégration jouée en 3 lots parallèles dont les filtres se complètent : 1 827 tests exécutés.
- client-mobile `6cd5f6cc` : build vert, 2 612 tests verts.
- client-angular `e3a7e912` : build et tests verts.
- Verts marqués (`green.py`) sur les trois dépôts.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED
- `approved at` : api-mail d6c793746901d25ba9c819ee4a9d53be12e18c42 ; client-mobile 6cd5f6ccfe9ecb7f73eae26fa15ed8820a33e31b ;
  client-angular e3a7e912cc0943e6a54373ddf3c7e2af9f18d146
- Relecteur : `reviewer`, 0 bloquant. Serena : utilisé (4 recherches), le reste par git grep.
- Contrats : api-mcp aucun impact, client-mobile aucun impact, client-angular aucun impact.

| Comportement | Test d'intégration (`FolderOperationsEndToEndTests.OfflineFlags`) | Vu rouge |
|---|---|---|
| 4 gestes hors ligne : liste rechargée, `queued: true`, compteur, rejeu, serveur, une trace | `AGestureMadeOffline_…` (4 cas) | oui |
| Gestes opposés : dernier état, deux traces | `TwoOppositeGesturesMadeOffline_…` (2 cas) | oui |
| Geste répété : compté et mis en file une fois | `TheSameGestureTwiceOffline_…` | oui |
| Serveur qui refuse : ordre gardé, état local conservé | `WhenTheServerRefusesTheReplay_…` | oui |
| Titulaire hors ligne, délégataire en ligne : chacun à son nom | `TheHolderOfflineAndTheDelegateOnline_…` | oui |
| Parcours médecin | E2E-MAIL-008 v1, deux clients | oui |

#### Suggestions (non bloquantes)
- Un « non lu » en ligne avant le rejeu annule un « lu » hors ligne sans rien envoyer : écart possible si un autre logiciel avait déjà lu le message (rare).
- E2E-MAIL-008 compte les traces sans lire leur auteur ; l'imputation hors ligne est prouvée par `AuditImputationIntegrationTests`.
- Une panne entre la mise en file et l'écriture locale laisserait un ordre sans trace (même base, très improbable).
- La garde d'architecture ne voit pas une sortie anticipée sans `else`.

#### Arbitrage humain
- **Boîte partagée, geste ancien rejoué après celui d'une autre personne** (préexistant) : le titulaire marque « lu » hors ligne, le
  délégataire remet « non lu » en ligne ; au retour du titulaire, le rejeu repose « lu » sur le serveur, alors que la base dit « non lu ».
  Recommandation : task de suivi, « le geste le plus récent l'emporte ».

### Passage 2 (validation finale) — APPROVED
- Aucun commit depuis l'approbation du passage 1 (Sonar et lint n'ont rien eu à corriger) : aucun code nouveau à relire.
- Build et tests : vert de `/develop` réutilisé sur les trois dépôts (`d6c79374`, `6cd5f6cc`, `e3a7e912`).
- DoD : tous les points vérifiés. E2E : vert, socle + E2E-MAIL-008. Contrats : aucun impact pour les trois consommateurs.
- Branches à jour avec leur branche d'intégration, aucune fusion nécessaire.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 %, 0 issue nouvelle, 0 hotspot. Aucun correctif nécessaire, aucun commit.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Deux envois pour un seul code (`d6c79374`) : le premier ne portait pas la couverture des tests d'intégration (le lancement en tranches masquait le collecteur coverlet, projet affiché à 85,9 %). Tranches rejouées avec le collecteur, 7 rapports, chiffres ci-dessous.
- Suites avec couverture : application 5 205 verts et 1 rouge, domain 432, infrastructure 773, api 1 559, intégration 1 809 verts et 18 ignorés. Le rouge est `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed`, un test à budget de temps, sensible à la charge et hors du diff : la classe rejouée seule passe (143 sur 143), et la suite complète de `/develop` était verte sur ce même code.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 98,2 % | 100,0 % | +1,8 |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : 91,7 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `d6c79374` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 89 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1202 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/EmailFlagService.cs` | 13 | 2 | 0 | 86,7 % | 2 |
| `src/Application/Services/Implementation/FlagPropagationService.cs` | 7 | 1 | 0 | 87,5 % | 0 |
| `src/Application/Services/Implementation/PendingActionService.cs` | 18 | 0 | 0 | 100,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs` | 6 | 1 | 0 | 85,7 % | 0 |

Non mutés (borne de durée) : `src/Api/Controllers/V1/ConnectionController.cs`, `src/Api/Controllers/V1/MailController.cs`.

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Services/Interfaces/IEmailFlagService.cs`, `src/Application/Services/Interfaces/IFlagPropagationService.cs`, `src/Application/Services/Interfaces/IPendingActionService.cs`, `src/Application/Services/Repository/IMailRepository.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Services/Implementation/EmailFlagService.cs` (1), `src/Infrastructure/Repositories/MailDb/MailRepository.cs` (18).

Mutants statiques, hors score (verdict instable) : `src/Application/Services/Implementation/EmailFlagService.cs` (1).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Application/Services/Implementation/EmailFlagService.cs:213` | Survived | Linq method mutation (FirstOrDefault() to First()) | `result.Errors.FirstOrDefault` → `result.Errors.First` |
| `src/Application/Services/Implementation/EmailFlagService.cs:269` | Survived | String mutation | `"Not a gesture of the practitioner"` → `""` |

Autres survivants (reste des méthodes touchées) : 2.

## Lint log

- `/lint-angular` : `nx affected -t lint` sur `tag:scope:mss`, 0 erreur dès la première passe. Les 3 fichiers e2e de la task, hors du périmètre MSS, sont passés à ESLint à part : 0 erreur (avertissements seulement). Aucune correction. Vert de `/develop` (`e3a7e912`) toujours valable.

## Lint mobile log

- `/lint-mobile` : `ng lint`, tous les fichiers couverts par la configuration passent, aucune correction. Vert de `/develop` (`6cd5f6cc`) toujours valable.

## E2E log

Socle + 1 scénario créé — E2E-MAIL-008.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 05 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 02 s |

- Phases : mobile — montage 99 s, suite 75 s, parité 1 s, démontage 2 s ; angular — montage partagé 100 s, suite 81 s, parité 1 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune. Divergences ouvertes : aucune.
- Parcours touchés sans spec e2e modifié : aucun (aucun écran modifié)
- Démontage : complet (port 3993 encore occupé au moment du contrôle de l'outil, libre au contrôle suivant ; aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-MAIL-008 | 1 | headless | « Lu » et « suivi » posés hors ligne tiennent au rechargement, puis atteignent la messagerie | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/457
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/168
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12903 (cible feature/nova-mss-weda-integration)

Label awaiting-human-merge sur les trois. À merger ensemble, api-mail en premier.

## Amélioration continue

- Une branche « hors ligne » peut échapper à la garde de traçabilité : garde étendue aux deux branches, consigne dans conventions/csharp.md.
- Trou du filet e2e (gestes hors ligne jamais rejoués) : E2E-MAIL-008 et ligne dans conventions/e2e.md.
- Tests d'intégration en tranches avec couverture : sans le dossier de coverlet dans --test-adapter-path, la couverture tombe à zéro sans erreur ; noté en mémoire du couloir forge-1.

## Timings

*(généré par `tools/timing/report.sh --task task-625 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | — |
| /develop | ok | 55 min 50 s | 3 (2 min 11 s) | 15 (52 min 15 s) | — | api-mail 1B/13T, client-mobile 1B/1T, client-angular 1B/1T |
| /review-code | ok | 2 min 35 s | — | — | — | — |
| /sonar | ok | 1 h 04 min | 2 (3 min 42 s) | 10 (1 h 26 min) | 4 (2 min 40 s) | 1 itération(s), api-mail 2B/10T |
| /mutation | ok | 20 min 11 s | — | — | — | mutation ×1 (20 min 02 s), partiel |
| /lint-angular | ok | 56 s | — | — | — | — |
| /lint-mobile | ok | 34 s | — | — | — | — |
| /e2e | ok | 3 min 26 s | — | — | — | e2e ×2 (3 min 06 s), vert |
| /review | ok | 53 s | — | — | — | — |
| /merge | ok | 6 min 06 s | — | — | — | — |
| **Total cycle** | | **2 h 36 min** | **5 (5 min 54 s)** | **25 (2 h 18 min)** | **4 (2 min 40 s)** | |

Autres commandes mesurées : lint ×2 (58 s)

## Merged

- 2026-12-28, par `/merge 625 --i-tested`.
- **api-mail** #457 : squash `2d88760f69f14167667229a4b7546099d985fc94`. CI `develop` verte (compile, sans jouer les tests) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52322716539
- **client-mobile** #168 : squash `a56bee5ed1f31ea77c0e9ef97b88ac765a69ae9e`. CI `develop` verte :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52322749720
- **client-angular** 12903 : squash `cffb7fc199c6d92c23850121de192d4711ba3d73` sur `feature/nova-mss-weda-integration`.
- **Nuit e2e** : 2026-12-28 verte (avant ce merge). Les trois branches étaient à jour avec leur branche d'intégration au moment
  du merge : le code mergé est celui des branches validées par `/review`.
- Branches de la task supprimées. Aucune branche staging.
