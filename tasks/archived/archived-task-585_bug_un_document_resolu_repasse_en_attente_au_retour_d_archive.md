# task-585 — [BUG] Un document résolu repasse en attente au retour d’Archive

**Repos**: api-mail
**Couloir**: forge-2
**Synchronisations**: 1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-71e5638a12594239 (P1)

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-71e5638a12594239).

## Titre
[BUG] Un document résolu repasse en attente au retour d’Archive

## Sévérité
MAJOR — Démontré au dépôt, l’unique document suivi perd son état résolu à la relecture malgré la conservation de l’acte. À l’écran, le médecin pourrait croire que le document reste à traiter et refaire l’acquittement. Aucun doublon ni effacement irréversible démontré.

## Fonctionnalité concernée
Messages · Archivage et retour en boîte de réception · Suivi des acquittements (api-mail)

## Description du problème
Au retour d’Archive, le serveur fournit un nouvel UID. La synchronisation enregistre le contenu complet dans INBOX avant la mise à jour locale du déplacement, alors que le document source porte encore la résolution.

La lecture du document renvoie Pending après le retour alors qu’elle renvoyait Resolved dans Archive.

## Impact utilisateur et métier
Démontré au dépôt, l’unique document suivi perd son état résolu à la relecture malgré la conservation de l’acte. À l’écran, le médecin pourrait croire que le document reste à traiter et refaire l’acquittement. Aucun doublon ni effacement irréversible démontré.

## Prérequis de reproduction
Recette proposée, non exécutée à l’écran. Boîte de test avec deux sessions, dossiers INBOX et Archive de générations connues, serveur renvoyant les nouveaux UID, possibilité de suspendre la mise à jour locale. Un seul message fictif avec un document de test signalé, suivi, de clé stable et sans copie initiale.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la boîte de réception, ouvrir le message de test et marquer son document résolu.
2. Déplacer le message vers Archive sans synchronisation concurrente et vérifier dans le détail que le document reste résolu.
3. Depuis Archive, déplacer le message vers la boîte de réception. Suspendre la première session après le déplacement serveur et avant RekeyMovedMailsAsync.
4. Dans la seconde session, synchroniser la boîte de réception et attendre l’enregistrement complet du nouvel UID sans purger Archive.
5. Reprendre la première session et rouvrir le détail hors cache après disparition de la ligne source.

## Résultat observé
La lecture du document renvoie Pending après le retour alors qu’elle renvoyait Resolved dans Archive.

## Résultat attendu
Le document reste résolu et conserve le même acte de résolution, une seule fois.

## Critères d'acceptation
La recette est exploitable si la cible est enrichie avant le retrait de la source, si les deux clés sont identiques et si un seul document demeure ensuite. Le résultat est conforme si le détail renvoie Resolved avec l’acte initial unique. Pending constitue un échec.

## Preuve automatisée
Test mss.mail.infrastructure.tests.Repository.BugHunterTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution dans tests/mss.mail.infrastructure.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
new file mode 100644
index 00000000..e28f50f5
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterTests.cs
@@ -0,0 +1,90 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Models;
+using mss.mail.domain.Enums;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+
+namespace mss.mail.infrastructure.tests.Repository;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task RetourArchive_CibleDejaSynchronisee_ConserveLaResolution()
+    {
+        const string adresse = "dr.exemple@exemple.test";
+        var date = new DateTime(2026, 12, 1, 8, 0, 0, DateTimeKind.Utc);
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        var boite = new UserContextInfo { Email = adresse };
+        using var mails = new MailRepository(db, boite, NullLogger<MailRepository>.Instance);
+        using var actes = new BiologyAckRepository(db, boite, NullLogger<BiologyAckRepository>.Instance);
+        db.MailFolders.AddRange(
+            new MailFolder { Path = "INBOX", Name = "INBOX", UidValidity = 11 },
+            new MailFolder { Path = "Archive", Name = "Archive", UidValidity = 22 });
+        await db.SaveChangesAsync(ct);
+
+        MailDto Message(uint uid) => new()
+        {
+            FolderPath = "INBOX", Uid = uid, MessageId = "message-test",
+            From = new() { Address = adresse }, Subject = "test", SentDate = date, ArrivalDate = date,
+            Content = new()
+            {
+                MedicalDocuments =
+                [
+                    new MailMedicalDocumentDto
+                    {
+                        Format = "CDA", DocumentId = "document-test", SetId = "lot-test", Version = "1",
+                        Category = new() { Type = "Bio" }, HasBiologyResults = true,
+                        BiologyResults = [new() { Name = "test", PrimaryValue = "test", IsFlagged = true }]
+                    }
+                ]
+            }
+        };
+
+        var origine = await mails.AddNewMail(Message(10));
+        var source = await db.MailMedicalDocuments.SingleAsync(d => d.MailId == origine, ct);
+        Assert.False(string.IsNullOrEmpty(source.AnchorKey));
+        var acteId = await actes.AddAsync(new BiologyAck
+        {
+            MedicalDocumentId = source.Id, Action = BiologyAckActionType.MarkResolved,
+            CreatedByUserEmail = adresse, CreatedAt = date.AddMinutes(1)
+        }, ct);
+        var acte = await db.BiologyAcks.AsNoTracking().SingleAsync(ct);
+        Assert.Equal(source.AnchorKey, acte.AnchorKey);
+        Assert.Equal(source.Id, acte.MedicalDocumentId);
+
+        // Témoin sans concurrence à l'aller.
+        await mails.RekeyMovedMailsAsync("INBOX", "Archive", [new MailUidRemap(10, 20)], ct);
+        var archive = await mails.GetMailAsync("Archive", 20, MailBuildType.WithContent);
+        Assert.NotNull(archive?.Content);
+        var avant = Assert.Single(archive.Content.MedicalDocuments);
+        Assert.Equal(acteId, avant.LastBiologyAck?.Id);
+        Assert.Equal(BiologyAckResolutionState.Resolved, avant.BiologyAckState);
+
+        // Au retour, la synchronisation finit l'ingestion avant la mise à jour locale du déplacement.
+        var cible = await mails.AddNewMail(Message(30));
+        var copie = await db.MailMedicalDocuments.AsNoTracking().SingleAsync(d => d.MailId == cible, ct);
+        Assert.NotEqual(source.Id, copie.Id);
+        Assert.Equal(source.AnchorKey, copie.AnchorKey);
+        var avantRetour = await db.BiologyAcks.AsNoTracking().SingleAsync(ct);
+        Assert.Equal(source.Id, avantRetour.MedicalDocumentId);
+
+        await mails.RekeyMovedMailsAsync("Archive", "INBOX", [new MailUidRemap(20, 30)], ct);
+        db.ChangeTracker.Clear();
+        var unique = await db.MailMedicalDocuments.AsNoTracking().SingleAsync(ct);
+        Assert.Equal(source.AnchorKey, unique.AnchorKey);
+        var conserve = await db.BiologyAcks.AsNoTracking().SingleAsync(ct);
+        Assert.Equal(acteId, conserve.Id);
+        Assert.Equal(BiologyAckActionType.MarkResolved, conserve.Action);
+        var retour = await mails.GetMailAsync("INBOX", 30, MailBuildType.WithContent);
+        Assert.NotNull(retour?.Content);
+        var apres = Assert.Single(retour.Content.MedicalDocuments);
+        Assert.Equal(unique.Id, apres.Id);
+        Assert.True(apres.IsTracked);
+        Assert.True(retour.HasAbnormalBiology);
+        Assert.Equal(BiologyAckResolutionState.Resolved, apres.BiologyAckState);
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.Repository.BugHunterTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution`

Avant correction, deux échecs attendus et observés sur a6e3e82c74939b4822984adbcb0310669bbfd113. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Resolved
Actual:   Pending ».

## Analyse technique
Le Fact appelle MailRepository.AddNewMail deux fois, BiologyAckRepository.AddAsync, RekeyMovedMailsAsync à l’aller puis au retour et GetMailAsync avec contenu. MailRepository.cs:374 et 715-717 calcule la clé et tente le rattachement avant la collision. DocumentWorkStateRelinker.cs:78-89 ignore alors l’acte encore lié. MailRepository.cs:4499-4522 retire la source sans la reprise de DeleteMailsByUidsAsync aux lignes 4392-4397. MailDataContext.cs:622-630 prévoit SET NULL. La lecture aux lignes 5709-5758 filtre par identifiant de document. L’essai utilise le paquet HealthPlatform.Dtos.Mss 667.0.0 et EF Core InMemory, avec les entités suivies lors de la suppression puis une relecture après vidage du suivi. L’ordre est imposé séquentiellement. La survenue de cet ordre entre sessions, PostgreSQL, HTTP et l’écran restent à vérifier.

Contrat vérifié dans api-mail/src/Application/Services/Repository/IMailRepository.cs:482-497 (données conservées lors du déplacement), api-mail/src/Infrastructure/Repositories/MailDb/DocumentWorkStateRelinker.cs:36-47 (ordre indifférent, candidat unique, acte inchangé), api-mail/src/Domain/Entities/MailDb/BiologyAck.cs:18-31 et dtos-mss/MailMedicalDocumentDto.cs:174-181 (dernier acte MarkResolved).. Invariant — Après le déplacement, si un seul document conserve l’identité d’origine et si la dernière action reste la résolution, ce document doit rester résolu.

## Pistes de correction
Comparer le traitement des clés de la source supprimée avec RelinkAfterPurgeAsync. Vérifier la conservation de l’acte existant et l’absence de rattachement en cas d’ambiguïté.

## Recette après correction
1. Retour avec cible déjà enrichie et unique, le détail indique Resolved et contient une seule fois le même acte avec sa date et son auteur. 2. Aller et retour sans collision, le même état et le même acte sont conservés. 3. Deux candidats survivants de même clé, aucun ne reçoit l’acte orphelin. 4. Une version différente ne reprend aucun acte de la version précédente.

## Traçabilité
Finding BH-71e5638a12594239, investigation 60e202c094474888bdb0f28cfca5eb95, unité 0085e951fb92d9a8d399b2823a11d27b1fbc0cd12fdbd9f4c994bfd74a6c01d0, détection 2026-12-21.
Versions {"api-mail": "a6e3e82c74939b4822984adbcb0310669bbfd113", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/60e202c094474888bdb0f28cfca5eb95.json.

## Objectif
Le document reste résolu et conserve le même acte de résolution, une seule fois.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.Repository.BugHunterTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build --no-restore tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj && dotnet test --no-restore --no-build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --filter "FullyQualifiedName=mss.mail.infrastructure.tests.Repository.BugHunterTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution"

Recette proposée, non exécutée à l’écran. Boîte de test avec deux sessions, dossiers INBOX et Archive de générations connues, serveur renvoyant les nouveaux UID, possibilité de suspendre la mise à jour locale. Un seul message fictif avec un document de test signalé, suivi, de clé stable et sans copie initiale.

1. Dans la boîte de réception, ouvrir le message de test et marquer son document résolu.
2. Déplacer le message vers Archive sans synchronisation concurrente et vérifier dans le détail que le document reste résolu.
3. Depuis Archive, déplacer le message vers la boîte de réception. Suspendre la première session après le déplacement serveur et avant RekeyMovedMailsAsync.
4. Dans la seconde session, synchroniser la boîte de réception et attendre l’enregistrement complet du nouvel UID sans purger Archive.
5. Reprendre la première session et rouvrir le détail hors cache après disparition de la ligne source.

1. Retour avec cible déjà enrichie et unique, le détail indique Resolved et contient une seule fois le même acte avec sa date et son auteur. 2. Aller et retour sans collision, le même état et le même acte sont conservés. 3. Deux candidats survivants de même clé, aucun ne reçoit l’acte orphelin. 4. Une version différente ne reprend aucun acte de la version précédente.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-585.md.

Empreinte BugHunter 71e5638a12594239560bbf3bddc2e9d6cdafbfee8157f549ecbf6818c934a26d

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-579-envoi-une-piece-jointe-sans-nom-ne (task-579 en archived-) → develop @a6e3e82c.

- `api-mail` (pushed) : fix/hpf-task-585-bug-un-document-resolu-repasse-en — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-585-bug-un-document-resolu-repasse-en

## Timings

*(généré par `tools/timing/report.sh --task task-585 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 35 s | — | — | — | — |
| /develop | ok | 35 min 49 s | 11 (5 min 32 s) | 12 (2 h 00 min) | — | api-mail 11B/12T, synchronisation 1 |
| /review-code | ok | 21 s | — | — | — | synchronisation 1 relue |
| /sonar | skipped | 0.1 s | 1 (1 min 44 s) | 5 (35 min 33 s) | 2 (1 min 19 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 05 s | — | — | — | e2e ×4 (5 min 44 s), synchronisation 1, socle vert |
| /review | ok | 28 s | — | — | — | synchronisation 1, PR #431 à jour |
| /mutation | skipped | 0.1 s | — | — | — | synchronisation, mutation non rejouée |
| **Total cycle** | | **40 min 21 s** | **12 (7 min 17 s)** | **17 (2 h 36 min)** | **2 (1 min 19 s)** | |

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Cause : `MailRepository.RekeyMovedMailsAsync` retirait la ligne source quand la cible était déjà enregistrée par une autre session, sans re-relier les états de travail rendus orphelins (SET NULL), contrairement à `DeleteMailsByUidsAsync`. Correctif : identités des documents retirés lues avant le retrait (`AnchorKeysOfAsync`), puis `RelinkAfterPurgeAsync` après l'enregistrement (même règle : un seul candidat, sinon rien, trace système). Aucune requête de plus quand rien n'est retiré.
- Commits :
  - api-mail : f6a4a250 fix(mail): un document résolu le reste au retour d'Archive quand la cible est déjà enregistrée
  - api-mail : 9012b0d2 refactor(mail): simplify pass (/simplify)
- Tests et preuves rouges :
  - `mss.mail.infrastructure.tests.Repository.BugHunterTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution` (ajouté tel quel) : rouge sur `origin/develop` a6e3e82c (« Expected: Resolved / Actual: Pending »), vert après correctif.
  - Règle 1b, `FolderOperationsEndToEndTests.AResolvedDocumentBroughtBackFromArchive_WhileAnotherSessionAlreadyReadIt_StaysResolved` (vraie pile HTTP `PUT …/move` aller puis retour, services IMAP réels, PostgreSQL, Dovecot ; la seconde session, `ClientSessionId` distinct, enregistre la cible entre le MOVE serveur et la mise à jour locale) : rouge avant correctif sur l'assertion `BiologyAckState` (Pending au lieu de Resolved), vert après. Affirme : Resolved, acte d'origine identique (id, action, note, instant, auteur), un seul document, un seul acte, une trace `DocumentWorkStateRelinked`.
  - Règle 1b, cas d'échec `ADocumentBroughtBackFromArchive_WithACopyElsewhere_IsNotGuessed_AndItsActIsKept` (une copie de même identité dans un autre dossier) : rouge avant correctif (aucune trace `DocumentWorkStateRelinkSkipped`), vert après. Affirme : aucun document ne reçoit l'acte, acte conservé non relié, écart tracé.
  - Prémisses gardées par les tests : la seconde session a bien analysé le message (`Analysed = 1`) et la cible existait avant la mise à jour locale (2, resp. 3 documents). Premier essai du crochet dans la même session : `Unreachable` (verrou IMAP de la session qui déplace), d'où la seconde session.
- Local build / test : ✓ api-mail, suite complète 9 369 réussis, 0 échec, 19 ignorés (deux fois : après le correctif, puis après la passe qualité ; intégration 33 min).
- contract_impact.py check : api-mcp aucun impact ; client-mobile aucun impact (avertissement préexistant, 14 champs en lecture tolérante) ; client-angular aucun impact (avertissement préexistant, 13 champs).
- Serena : non utilisé (serveur encore en connexion au début de l'étape), repli git grep.
- Passe qualité (/simplify) :
  - Applied & committed : api-mail : 3 fichiers (9012b0d2). `Server.EnrichAsync` rend désormais le résultat et prend une session facultative, au lieu d'un second assistant de test. Commentaire du garde « rien retiré, aucune requête ».
  - Skipped : factorisation de la mise en place commune aux deux tests d'intégration (durées de vie `await using`) ; observation d'altitude non appliquée, hors périmètre : d'autres purges de lignes `Mails` ne re-relient pas les états de travail (`MailRepository.DeleteMailAsync`, `FolderRepository.PurgeMailsOfFolderAsync`, `ReconcileForeignGenerationMailsAsync`, purge des dossiers absents du serveur). Une purge commune est proposée à l'humain comme suite possible, non vérifiée comme défaut.
  - Skipped (contract/excluded) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*
- Contrôles mécaniques §Q 2b : un S125 attrapé avant le premier commit (« … ; … » dans un commentaire de test), réécrit avec un point ; `conventions/csharp.md` S125 → 51.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- e2e : aucun parcours médecin modifié, catalogue inchangé ; `/e2e` jouera le socle (api-mail touché).
- DOD self-check : 5/5 — test BugHunter rouge puis vert ; branches couvertes (retrait avec et sans états, candidat unique et ambigu) ; endpoint `PUT …/move` prouvé en intégration, succès et échec, rouge puis vert ; aucun parcours modifié ; prévention : test unitaire et deux tests d'intégration au dépôt, consigne S125 incrémentée.
- Green marked : api-mail 9012b0d2 (`Tools/green/green.py`)
- Next step : /review task-585 --code

### Synchronisation 1 (2026-12-22, forge-2, demandée par /merge puis l'humain)
- api-mail, branche `fix/hpf-task-585-bug-un-document-resolu-repasse-en` :
  - tête avant fusion : 9012b0d23b738df187deb2c19f64055bcda72ea0
  - base avant fusion : a6e3e82c74939b4822984adbcb0310669bbfd113
  - fusion : 2e6453b429e820f4c3cdb79c343a4b702cc1ffb7 (`git merge --no-ff origin/develop`, poussée)
  - branche locale alignée sur `origin/$branch` avant fusion (0 commit d'écart) : aucun merge laissé à défaire.
- Conflit (add/add) : `tests/mss.mail.infrastructure.tests/BugHunterTests.cs`. Version de develop (task-586) gardée
  telle quelle, identique à `origin/develop`. Le test de la task, inchangé, passe dans
  `tests/mss.mail.infrastructure.tests/Repository/RetourArchiveResolutionBiologieTests.cs`, classe renommée
  `RetourArchiveResolutionBiologieTests` (seule modification ; espace de noms et test identiques). Nouveau nom complet :
  `mss.mail.infrastructure.tests.Repository.RetourArchiveResolutionBiologieTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution`.
- Fusion sans conflit : `Directory.Packages.props` porte `YamlDotNet` 18.1.2 de develop (cause du NU1903 de la CI).
- Aucune autre retouche de code.
- Build : 0 erreur, 0 avertissement. Suite complète : 9 366 réussis, 0 échec, 19 ignorés (intégration 33 min 31 s ;
  étape test 2 024 s).
- Green marked : api-mail 2e6453b4 (`Tools/green/green.py`)
- Next step : /review task-585 --code (la résolution seule)

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail 9012b0d2
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (1 recherche : références de `RekeyMovedMailsAsync`), complété par git grep.
- 4a, règle 1b :
  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | Retour d'Archive, cible déjà enregistrée par une autre session : Resolved, même acte, une fois, trace système | `AResolvedDocumentBroughtBackFromArchive_WhileAnotherSessionAlreadyReadIt_StaysResolved` | Pending au lieu de Resolved avant correctif |
  | Copie de même identité ailleurs : acte conservé, non relié, écart tracé | `ADocumentBroughtBackFromArchive_WithACopyElsewhere_IsNotGuessed_AndItsActIsKept` | aucune trace RelinkSkipped avant correctif |
  | Autre version : aucun acte repris | inchangé (règle de `DocumentAnchor`, task-453) | sans objet |
- 4b : aucun parcours médecin modifié, catalogue e2e inchangé.
- 4c, contract_impact.py check : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (avertissements préexistants de lecture tolérante).
- Fichiers : MailRepository.cs ✅ ; BugHunterTests.cs ✅ ; FolderOperationsEndToEndTests.ArchiveReturn.cs ✅ ; FolderOperationsEndToEndTests.cs ✅.
- Suggestions (non bloquantes) :
  - Le retrait et la re-liaison font deux enregistrements distincts. Une panne entre les deux laisse l'acte orphelin. Le défaut est le même que dans `DeleteMailsByUidsAsync` (patron task-453). Correctifs possibles : rattrapage des orphelins à la synchronisation, ou transaction englobante.
  - Le déplacement en lot passe par le même code, sans test d'intégration concurrent propre.
  - Hors task, à l'appréciation de l'humain : d'autres purges de `Mails` ne re-relient pas les états de travail (`DeleteMailAsync`, `FolderRepository.PurgeMailsOfFolderAsync`, `ReconcileForeignGenerationMailsAsync`, purge des dossiers absents). Une purge commune est une suite possible.

## Sonar log
- Serveur 26.12.0 (`sonar.token`), analyse de la branche à 9012b0d2 : build Release, suite complète avec couverture OpenCover (9 369 réussis, 0 échec).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 %, 0 issue new-code, 0 hotspot à revoir, 0 issue sur les quatre fichiers touchés.
- Phase 1 — Issues fixées : 0. Tests ajoutés : 0.
- Phase 2 (legacy) : non jouée (best-effort, optionnelle). Une itération coûte une suite instrumentée complète, environ 35 min, et la task ne touche pas la dette existante.
- Build / tests : ✓ green (vert marqué par /sonar).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 100 % | = |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | = |
| Duplication | 0,2 % | 0,2 % | = |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

### Synchronisation 1
Sonar : analyse non rejouée — synchronisation. Aucun commit sur la branche hors la fusion `2e6453b4` depuis la tête `9012b0d2` (analysée ci-dessus) ; le code de develop a été analysé dans sa propre task, et la résolution (un fichier de test) est relue par `/review --code` (passage 4). Les KPIs ci-dessus restent ceux de l'analyse d'origine.

## Mutation log
Mutation : skipped — synchronisation, mutation non rejouée (fusion `2e6453b4` seul code nouveau ; l'étape n'existait pas lors du cycle d'origine).

## E2E log

Socle + 0 scénarios créés (périmètre : socle).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | montage commun |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | montage commun |

- Phases : mobile — build 55 s, reset 1 s, apphost 32 s, seed 42 s, suite 41 s, parité 0,5 s, attente angular 14 s, démontage 2 s ; angular — backend 130 s, suite 54 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé par rapport à origin/develop)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun fichier client touché)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Synchronisation 1 (2026-12-22)
Voies rejouées sur la fusion `2e6453b4` (api-mail), `--since-base a6e3e82c` : montage commun, les deux voies jouées.

| Voie | Comment | Périmètre | Code | Durée |
|---|---|---|---|---|
| mobile | jouée (api-mail 2e6453b4, client-mobile cf4ec4d8) | socle | 0 | 154 s |
| angular | jouée (api-mail 2e6453b4, client-angular bf95153e) | socle | 0 | 151 s |

Socle + 0 scénarios créés + 0 apportés par la synchronisation (aucun scénario créé ni monté de version par develop depuis `a6e3e82c`).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte. Flaky : aucun. Quarantaines : aucune. Divergences : aucune.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte**. Démontage vérifié : aucun conteneur e2e résiduel, ports e2e libres.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/431 (label awaiting-human-merge)

### Passage 2 (validation finale) — APPROVED
- Build + tests : vert de /sonar réutilisé (9012b0d2), 9 369 réussis, 0 échec.
- Aucun commit depuis l'approbation de la revue anticipée : aucun diff à relire. `origin/develop` n'a pas avancé depuis la création de la branche, donc pas de fusion.
- DOD : 5/5 vérifiés (voir le Develop log). E2E : vert (socle, deux voies). contract_impact : aucun impact sur les trois consommateurs.

### Passage 3 (synchronisation avec develop, constatée par /merge du 2026-12-22) — CHANGES REQUESTED
`/merge task-585 --i-tested` a refusé la PR api-mail #431. Elle est `CONFLICTING` et sa CI est rouge. Le détail est
dans `questions/merge-task-585.md`. La recette humaine est faite : seule la fusion manque.
- Dépôt : `api-mail`, branche `fix/hpf-task-585-bug-un-document-resolu-repasse-en`, partie de `a6e3e82c`.
- Commits arrivés sur `origin/develop` depuis : `5fbf340b` (task-586, #430) et `eb43f660` (task-584, #432).
- Fichier en conflit (add/add) : `tests/mss.mail.infrastructure.tests/BugHunterTests.cs`. Chaque côté y déclare une
  classe `BugHunterTests`, dans deux espaces de noms différents :
  - develop (task-586) : `mss.mail.infrastructure.tests`, test `UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus` ;
  - la task : `mss.mail.infrastructure.tests.Repository`, test `RetourArchive_CibleDejaSynchronisee_ConserveLaResolution`.

  Un fichier C# n'admet qu'un espace de noms de fichier. **Garder les deux tests** :
  - le fichier de develop reste tel quel ;
  - le test de la task passe dans un fichier à part, sous un nom propre à son comportement ;
  - le `## Develop log` cite le nouveau nom.
- CI rouge : NU1903 sur `YamlDotNet` 18.1.0. `develop` porte 18.1.2 : garder la version de develop.

#### À corriger par la reprise
- S1 — synchroniser `api-mail` avec `origin/develop` (`/develop task-585 --synchro`), garder les deux tests comme
  décrit ci-dessus, puis rejouer le build et la suite complète. Ensuite `/review --code` sur la seule résolution, puis
  la validation finale, qui remet la PR #431 à jour. La CI de la PR doit repasser au vert.

#### Arbitrage humain
Aucun nouveau. Synchronisation demandée par l'humain le 2026-12-22 (`/pilote --reprendre task-585`).

#### Note (règle d'or 1)
Les tasks BugHunter nomment toutes leur fichier de test `BugHunterTests.cs`. Deux tasks parallèles se heurtent donc à
coup sûr. La prévention, un nom de fichier propre à chaque task dans le modèle de BugHunter, est signalée à l'humain.
Elle ne relève pas de cette reprise.

### Passage 4 (revue de la synchronisation) — APPROVED
- Résolution relue : `git show --remerge-diff 2e6453b4` (api-mail). Un seul fichier en conflit,
  `tests/mss.mail.infrastructure.tests/BugHunterTests.cs` ; seul fichier modifié des deux côtés depuis `a6e3e82c`.
  - Côté develop (task-586) : fichier identique à `origin/develop`, test conservé.
  - Côté task : test déplacé dans `Repository/RetourArchiveResolutionBiologieTests.cs`, seule différence le nom de la
    classe ; espace de noms, corps et assertions inchangés. Aucun test perdu ni affaibli.
  - Aucune retouche de code de production par la résolution. `YamlDotNet` 18.1.2 repris de develop (NU1903).
- 4c `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact (avertissement préexistant, 14 champs) ;
  client-angular aucun impact (avertissement préexistant, 13 champs).
- Relecteur : revue de la résolution faite par l'étape (résolution mécanique d'un seul fichier de test), sans sous-agent.
- Serena : non utilisé (aucun appelant à suivre : seul un fichier de test a bougé), repli sans objet.
- approved at : api-mail 2e6453b429e820f4c3cdb79c343a4b702cc1ffb7

### Passage 5 (validation finale après synchronisation) — APPROVED
- Build + tests : vert de /develop réutilisé (2e6453b4), 9 366 réussis, 0 échec.
- Aucun commit depuis l'approbation de la synchronisation (`approved at` 2e6453b4) : aucun diff à relire. `origin/develop` n'a pas avancé depuis la fusion.
- DOD : 5/5 (le test BugHunter du DOD porte désormais le nom `Repository.RetourArchiveResolutionBiologieTests.RetourArchive_CibleDejaSynchronisee_ConserveLaResolution`, corps inchangé). E2E : vert (socle, deux voies, synchronisation 1). contract_impact : aucun impact.
- PR api-mail #431 mise à jour : MERGEABLE, CI `build` verte, label `awaiting-human-merge`.

## Merged

- **Date** : 2026-12-22, par `/merge task-585 --i-tested` (HAG, geste humain).
- `api-mail` : PR #431 squash `15442217` (1544221797a4f1dab4c92f4785e7c77ae0ec4a4f), label `awaiting-human-merge` retiré, branche `fix/hpf-task-585-bug-un-document-resolu-repasse-en` supprimée (distante ; pas de copie locale sur le poste).
- CI `develop` : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51145841248
- e2e de nuit : nuit du 2026-12-22 verte.
- Staging : aucune branche de staging (task lancée par `/pilote`).
