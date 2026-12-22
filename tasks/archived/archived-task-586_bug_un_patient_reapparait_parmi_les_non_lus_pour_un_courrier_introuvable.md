# task-586 — [BUG] Un patient réapparaît parmi les non-lus pour un courrier introuvable

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-a6deeabd1920aec0 (P2)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-a6deeabd1920aec0).

## Titre
[BUG] Un patient réapparaît parmi les non-lus pour un courrier introuvable

## Sévérité
MINOR — Le service indique à tort qu’il reste un courrier à lire. Le médecin pourrait chercher en vain ce courrier dans le tableau de bord. Aucun affichage client, mélange de boîtes ou perte de courrier n’a été démontré.

## Fonctionnalité concernée
Tableau de bord des patients ayant du courrier non lu (api-mail)

## Description du problème
Après lecture du seul courrier courant, une écriture tardive ajoute un ancien courrier non lu rattaché à la même fiche avant la prochaine synchronisation.

Le service renvoie de nouveau une ligne de patient avec l’UID 7 comme dernier non-lu. La lecture locale de cet UID ne trouve aucun courrier.

## Impact utilisateur et métier
Le service indique à tort qu’il reste un courrier à lire. Le médecin pourrait chercher en vain ce courrier dans le tableau de bord. Aucun affichage client, mélange de boîtes ou perte de courrier n’a été démontré.

## Prérequis de reproduction
Jeu synthétique en mémoire, une boîte, INBOX de génération 20, une fiche patient-test et un seul courrier courant non lu lié à cette fiche, UID 8. Propagation simulée avec succès. Recette écran à vérifier séparément.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans le tableau de bord de test, consulter les patients avec courriers non lus et vérifier que patient-test a un seul non-lu, UID 8.
2. Dans la réception, marquer ce courrier comme lu et vérifier que la liste du tableau de bord se vide.
3. Dans le jeu de test, simuler l’arrivée tardive d’une ligne non lue de génération 10, UID 7, reliée à la même fiche. Conserver INBOX en génération 20.
4. Avant la synchronisation suivante, vérifier que la lecture locale de 7 ne trouve rien et actualiser la liste des patients avec courriers non lus.

## Résultat observé
Le service renvoie de nouveau une ligne de patient avec l’UID 7 comme dernier non-lu. La lecture locale de cet UID ne trouve aucun courrier.

## Résultat attendu
La liste reste vide tant qu’aucun courrier courant n’est non lu.

## Critères d'acceptation
La lecture locale de 7 ne trouve aucun message. Après l’insertion tardive, la liste contient zéro ligne. Un non-lu courant reste éligible.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus dans tests/mss.mail.infrastructure.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
new file mode 100644
index 00000000..aff7569d
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
@@ -0,0 +1,71 @@
+using Ardalis.Result;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+using Xunit;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        using var mails = new MailRepository(db, NullLogger<MailRepository>.Instance);
+        using var fiches = new PatientRepository(db, NullLogger<PatientRepository>.Instance);
+        var audit = Substitute.For<IAuditService>();
+        var propagation = Substitute.For<IFlagPropagationService>();
+        propagation.EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", 8u, ct)
+            .Returns(Result.Success());
+        var flags = new EmailFlagService(mails, audit, propagation);
+        var patients = new PatientService(fiches, audit);
+        var patient = new MailPatient { LastName = "patient-test" };
+
+        MailMedicalDocument Document(int uid, long generation) => new()
+        {
+            Patient = patient,
+            Mail = new Mail
+            {
+                FolderPath = "INBOX", Uid = uid, UidValidity = generation,
+                FromAddress = "dr.exemple@exemple.test", IsRead = false,
+                SentDate = new DateTime(2026, 1, 1, 12, 0, 0, DateTimeKind.Utc)
+            }
+        };
+
+        db.MailFolders.Add(new MailFolder { Path = "INBOX", Name = "INBOX", UidValidity = 20 });
+        db.MailMedicalDocuments.Add(Document(8, 20));
+        await db.SaveChangesAsync(ct);
+        var avant = await patients.GetWithUnreadMailsAsync(5, ct);
+        var ligne = Assert.Single(avant);
+        Assert.Equal(patient.Id, ligne.PatientId);
+        Assert.Equal(8u, ligne.LastUnreadMailUid);
+        Assert.Equal(1, ligne.UnreadCount);
+
+        var lecture = await flags.UpdateEmailsReadStatusAsync("INBOX", [8u], ct);
+        Assert.True(lecture.IsSuccess);
+        var courant = await db.Mails.AsNoTracking().SingleAsync(m => m.Uid == 8, ct);
+        Assert.True(courant.IsRead);
+        var temoin = await patients.GetWithUnreadMailsAsync(5, ct);
+        Assert.Empty(temoin);
+
+        // Écriture tardive d'un courrier de la génération précédente.
+        db.MailMedicalDocuments.Add(Document(7, 10));
+        await db.SaveChangesAsync(ct);
+        var ancien = await db.Mails.AsNoTracking().SingleAsync(m => m.Uid == 7, ct);
+        Assert.Equal(10L, ancien.UidValidity);
+        Assert.False(ancien.IsRead);
+        var introuvable = await mails.GetMailAsync("INBOX", 7u, MailBuildType.Header);
+        Assert.Null(introuvable);
+
+        var apres = await patients.GetWithUnreadMailsAsync(5, ct);
+        Assert.Empty(apres.Select(p => p.LastUnreadMailUid));
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Empty() Failure: Collection was not empty
Collection: [7] ».

## Analyse technique
Le Fact appelle EmailFlagService.UpdateEmailsReadStatusAsync puis PatientService.GetWithUnreadMailsAsync avec les vrais MailRepository et PatientRepository sous EF Core InMemory. Audit et propagation sont simulés. Le contrôleur MailController.cs:1430 délègue le marquage et PatientsController.cs:507-508 restitue la liste sans la filtrer. PatientRepository.cs:1372-1380 admet la ligne ancienne avant le regroupement et la limite en 1434-1441. BuildUnreadPatientDto en reprend l’UID en 1513. MailRepository.cs:171-179,225 et 1147-1153 documente la possibilité d’une insertion concurrente avec une purge. Seul l’état résultant est simulé. FolderRepository.cs:424-450 peut éliminer cette ligne à la synchronisation suivante. Aucune durée mesurée. Ni HTTP, ni PostgreSQL, ni concurrence réelle, ni changement de boîte exécutés.

Contrat vérifié dans api-mail/src/Api/Controllers/V1/PatientsController.cs:485-495 et src/Application/Services/Repository/IPatientRepository.cs:194-202 définissent la liste des patients ayant au moins un courrier non lu dans INBOX. src/Infrastructure/Repositories/MailDb/MailRepository.cs:1143-1153,1222-1239 exclut les autres générations de la lecture. src/Infrastructure/Repositories/MailDb/FolderRepository.cs:413-417 précise qu’une ancienne génération non nulle est inaccessible.. Invariant — Quand la génération d’INBOX est connue, un courrier d’une ancienne génération non nulle ne doit pas faire apparaître un patient parmi les non-lus.

## Pistes de correction
Comparer le périmètre des courriers agrégés à celui de GetMailAsync avant le calcul des compteurs, du dernier UID et de la limite.

## Recette après correction
Reprendre la recette avec les générations 20 et 10. Vérifier que la liste reste vide après l’étape 4. En non-régression, remettre le courrier courant 8 en non lu et vérifier une seule ligne, un seul non-lu et le dernier UID 8. Le marquer lu à nouveau doit vider la liste.

## Traçabilité
Finding BH-a6deeabd1920aec0, investigation 1fd492f18ec44b7a8489afd5e898f8dc, unité 02aeca96f5cb64858d8824064043909455e35786f470a42824a7cf8171589156, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/1fd492f18ec44b7a8489afd5e898f8dc.json.

## Objectif
La liste reste vide tant qu’aucun courrier courant n’est non lu.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests --no-restore && dotnet test tests/mss.mail.infrastructure.tests --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus"

Jeu synthétique en mémoire, une boîte, INBOX de génération 20, une fiche patient-test et un seul courrier courant non lu lié à cette fiche, UID 8. Propagation simulée avec succès. Recette écran à vérifier séparément.

1. Dans le tableau de bord de test, consulter les patients avec courriers non lus et vérifier que patient-test a un seul non-lu, UID 8.
2. Dans la réception, marquer ce courrier comme lu et vérifier que la liste du tableau de bord se vide.
3. Dans le jeu de test, simuler l’arrivée tardive d’une ligne non lue de génération 10, UID 7, reliée à la même fiche. Conserver INBOX en génération 20.
4. Avant la synchronisation suivante, vérifier que la lecture locale de 7 ne trouve rien et actualiser la liste des patients avec courriers non lus.

Reprendre la recette avec les générations 20 et 10. Vérifier que la liste reste vide après l’étape 4. En non-régression, remettre le courrier courant 8 en non lu et vérifier une seule ligne, un seul non-lu et le dernier UID 8. Le marquer lu à nouveau doit vider la liste.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-586.md.

Empreinte BugHunter a6deeabd1920aec01afdd21ab54620a365f11da1e80d0cfd949078ed937ab42a

## Branches
> **Pré-flight** : bascule de `client-angular` feat/hpf-task-571-composants-de-la-charte-lot-4-redaction (task-571 en archived-) → feature/nova-mss-weda-integration @bf95153e.

- `api-mail` (pushed) : fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non

## Timings

*(généré par `tools/timing/report.sh --task task-586 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| /develop | ok | 41 min 40 s | 3 (1 min 43 s) | 5 (32 min 12 s) | — | api-mail 3B/5T |
| /review-code | ok | 2 min 27 s | — | — | — | — |
| /sonar | ok | 39 min 54 s | 1 (1 min 00 s) | 5 (35 min 41 s) | 2 (1 min 14 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 10 min 15 s | — | — | — | e2e ×2 (2 min 22 s) |
| /review | ok | 31 s | — | — | — | — |
| **Total cycle** | | **1 h 35 min** | **4 (2 min 44 s)** | **10 (1 h 07 min)** | **2 (1 min 14 s)** | |

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change — Interop published : no interop change
- Serena : non utilisé (code localisé par `git grep` sur `GetWithUnreadMailsAsync`, `CurrentGeneration`, `UidValidity` : 3 fichiers, aucun symbole ambigu)
- Cause : `PatientRepository.GetWithUnreadMailsAsync` joignait les documents à `Mails` sans filtre de génération (task-179), alors que `GetMailAsync` en a un. Une ligne d'une autre génération du dossier comptait, et pouvait fournir le « dernier non-lu ».
- Correctif : le périmètre agrégé passe par `MailHandlingQueries.CurrentGeneration(db, …)` (même prédicat que les lectures base-d'abord : génération du dossier connue ⇒ seule celle-ci ; dossier inconnu ⇒ tout). Une seule commande SQL (sous-requête `IN`), aucun aller-retour de plus.
- Endpoint touché (diff) : `GET /api/v1/patients/with-unread-mails` (seul appelant du dépôt, via `PatientService`).
- Tests :
  - `BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus` (infrastructure, repris tel quel) : rouge avant correctif (`Assert.Empty() Failure … [7]`), vert après.
  - Intégration règle 1b, `PatientsWithUnreadMailsEndToEndTests` (vraie pile HTTP, `PatientsController` → `PatientService` → `PatientRepository`, PostgreSQL de la boîte 5860, audit seul simulé) :
    - `AnUnreadMailOfTheCurrentGeneration_PutsItsPatientOnTheDashboard` (succès : une ligne, 1 non-lu, UID courant) — vert avant et après (non-régression) ;
    - `AnUnreadMailOfAnotherGeneration_NeverPutsItsPatientOnTheDashboard` — rouge avant correctif (`DoesNotContain … Filter matched`), vert après ;
    - `AStaleMailNextToACurrentOne_IsNeitherCountedNorTheLastUnread` — rouge avant correctif (`Expected: 1, Actual: 2`), vert après.
  - Unitaire `PatientRepositoryCoverageTests.GetWithUnreadMailsAsync_WhenTheInboxGenerationIsKnown_CountsOnlyItsMails` : preuve par mutation (filtre neutralisé par `md.MailId != Guid.Empty || …`, restauré depuis une copie le 2026-12-22) → rouge `Expected: 1, Actual: 2`, vert restauré. La branche « dossier inconnu » reste couverte par les tests existants (aucune ligne `MailFolders`).
- Commits : api-mail : 4a52841f fix(patients): le tableau des non-lus ne compte que la génération courante de la boîte
- Local build / test : ✓ api-mail — build 0 erreur ; suite complète 9 352 passés, 0 échec, 19 ignorés (intégration 30 min 36 s)
- contract_impact.py check : api-mcp aucun impact ; client-mobile aucun impact (avertissement de lecture tolérante préexistant) ; client-angular aucun impact (idem)
- Contrôles mécaniques §Q 2b : aucun résultat
- Passe qualité (/simplify) : api-mail : no simplification applied (réutilise déjà `CurrentGeneration` ; factoriser le harnais avec `PatientFolderEndToEndTests` sortirait du diff)
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Parcours e2e : aucun parcours médecin modifié côté client (correctif serveur d'un agrégat) — pas de scénario à versionner
- Prévention (règle d'or) : `conventions/csharp.md`, entrée `agregat-a-la-generation-courante` (Occurrences 1)
- DOD self-check : 5/5 (test BugHunter rouge→vert ; unitaires ; intégration succès + échec rouge→vert ; e2e sans objet ; prévention consignée)
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-586 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `4a52841f7916e9c533e51cd0b1f4fb82acc9b2db`
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (3 recherches).
- contract_impact.py check : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements de lecture tolérante préexistants).
- Règle 1b — `GET /api/v1/patients/with-unread-mails` :
  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | non-lu courant ⇒ patient listé (1 non-lu, UID courant) | `AnUnreadMailOfTheCurrentGeneration_PutsItsPatientOnTheDashboard` | non-régression (vert avant et après) |
  | non-lu d'une autre génération ⇒ patient absent | `AnUnreadMailOfAnotherGeneration_NeverPutsItsPatientOnTheDashboard` | rouge avant correctif |
  | périmé à côté d'un courant ⇒ ni compté ni dernier non-lu | `AStaleMailNextToACurrentOne_IsNeitherCountedNorTheLastUnread` | rouge avant correctif |
- 4b : aucun parcours médecin client modifié, pas de scénario à versionner.
- Suggestions (non bloquantes) :
  - `PatientRepository.cs:1375` — sous-requête `IN` sur `Mails` non bornée ; un `NOT EXISTS` posé sur la jointure existante serait plus direct (coût non mesuré par EXPLAIN ; même `NOT EXISTS` déjà mesuré peu coûteux sur 10 000 messages).
  - `PatientsWithUnreadMailsEndToEndTests.cs:179` — UID aléatoire, collision négligeable.
  - `BugHunterTests.cs` — nom générique : la prochaine fiche BugHunter du même projet fournira le même fichier (point de l'outil BugHunter, hors diff).
- Bloquants : aucun. Arbitrage humain : aucun.

## Sonar log

- Serveur 26.12.0 (`sonar.token`), analyse complète sur api-mail `4a52841f` (build Release + 5 passes OpenCover, toutes vertes : 9 352 passés, 0 échec).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,2 %, 0 issue new-code ; 0 issue sur les 4 fichiers du diff.
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0 (rien à corriger)
- Phase 2 (legacy) : non jouée (best-effort, optionnelle : dette préexistante hors du périmètre de ce correctif ; une itération coûte ≈ 40 min de suite instrumentée)
- Build / tests : ✓ green

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,3 % | 97,2 % | −0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,4 % | −0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## E2E log

Socle + 0 scénarios créés (aucun scénario ajouté ni monté de version : correctif serveur d'un agrégat, aucun parcours client modifié).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 21 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 18 s |

- Phases : mobile — montage 87 s (build 17 + reset 1 + apphost 28 + seed 41), suite 40 s, parité 0,4 s, démontage 2 s ; angular — backend partagé 88 s, suite 50 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à origin/develop)
- Quarantaines : aucune — Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (aucun conteneur e2e résiduel ; ports 5052, 3993, 3465, 3143 signalés encore occupés à l'instant du démontage, libres au contrôle suivant)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de /develop réutilisé (api-mail `4a52841f`, `green.py check` = 0) ; même code rejoué vert par /sonar (Release + couverture).
- Diff depuis l'approbation : vide (aucun commit après `4a52841f`) — aucune revue supplémentaire.
- DOD : 5/5 (BugHunter rouge→vert ; unitaires ; intégration succès + échec rouge→vert ; e2e sans objet, socle vert ; prévention consignée).
- 4b : `## E2E log` vert, socle + 0 scénario (catalogue inchangé vs origin/develop).
- 4c : api-mcp, client-mobile, client-angular : aucun impact.
- Synchronisation develop : déjà à jour, aucune fusion.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/430 — label `awaiting-human-merge`

## Merged

- 2026-12-22 — `/merge task-586 --i-tested`
- api-mail : squash `5fbf340b` (PR #430), branche `fix/hpf-task-586-bug-un-patient-reapparait-parmi-les-non` supprimée (distante et locale)
- Avant le merge : YamlDotNet 18.1.0 → 18.1.2 sur la branche (`b52cba2b`), avis GHSA-r5w3-c3gf-w53h (NU1903) qui rougissait la CI de la PR, décision humaine du 2026-12-22 (`questions/merge-task-586.md`)
- CI develop : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51048796893
