# task-596 — [BUG] « Tout marquer comme lu » laisse un non-lu dans « Pour info »

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-b97286cbfc989d27 (P2)
**Contre-analyse**: registre — 2026-12-23 (mineur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous sélectionnez les deux avis non lus de « Pour info » pour les marquer comme lus.

### Le problème

Le bilan annonce deux réussites. Pourtant, un avis reste non lu car le changement a porté sur un ancien courrier à sa place.

### Le risque pour vous

Vous pourriez rouvrir inutilement cet avis en pensant qu’il vient d’arriver.

### Le comportement attendu

Les deux avis sélectionnés doivent passer en lus. Le compteur doit revenir à zéro.

### Comment vérifier la correction

1. Demandez à l’équipe de préparer une boîte de test avec les deux avis et l’ancien courrier.
2. Vérifiez que « Pour info » compte deux non-lus.
3. Utilisez « Tout sélectionner » puis « Marquer comme lu ».
4. Ouvrez aussitôt « Pour info » avec le filtre « Non lus ». Vérifiez que la liste est vide et le compteur à zéro.

### Niveau de preuve

Le compteur est resté à un en test. On ignore combien de temps cet écart durerait. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-b97286cbfc989d27).

## Contre-analyse (2026-12-23)

- **Q1 — Déclencheur** : il faut, dans INBOX, une ligne d'une génération révolue (UIDVALIDITY ancienne) qui coexiste avec une ligne de la génération courante de même UID. La purge d'invalidation est atomique avec la mise à jour de la génération du dossier (`MailRepository.cs:1143-1153`, task-179) : la coexistence n'existe que si (a) le serveur MSSanté change l'UIDVALIDITY d'INBOX (reconstruction de la boîte côté opérateur) **et** (b) un second pod insère tardivement un message de l'ancienne génération pendant la purge, **et** (c) un UID de la nouvelle génération retombe sur celui de la ligne tardive, avant la réconciliation suivante. Comptages sur les quatre bases de boîte de la VM e2e (forge-4) : 0 dossier à plusieurs générations, 0 couple (dossier, UID) en double. Aucune entrée réelle connue ne produit ce cas ; la fiche le simule. **Fréquence : rare** (double condition, fenêtre multi-pods), à la limite du théorique.
- **Q2 — Effet à l'écran** : la route `PUT folders/{folder}/emails/bulk/status/read` est appelée par client-mobile (`mail-actions.service.ts:259`) et client-angular (`mss-api.service.ts`, depuis `mail-list.component.ts`). Dans le cas déclenché, un avis resterait affiché non lu et le compteur « Pour info » à 1, jusqu'à la réconciliation suivante qui purge la ligne révolue et relit le flag \Seen posé sur le serveur (la propagation IMAP vise le bon UID). Effet passager, non vérifié à l'écran.
- **Q3 — Voisins de même cause** : la même résolution `FolderPath + Uid` sans génération se retrouve sur 23 sites des dépôts de messages (`MailRepository.cs` : non-lu, suivi, drapeaux, suppression, pièces jointes… ; `ConversationRepository.cs:171`). Si la task était développée, ce serait une task par cause : tous ces sites, pas le seul marquage groupé en lu.
- **Q4 — Chemin sensible** : la trace du lot (task-587) résout les identifiants par `GetMailIdsAsync` ; un correctif devrait aligner écriture et trace sur la génération courante, sans changer le contrat de la route ni la propagation IMAP.
- **Q5 — Test fourni** : EF Core InMemory, dont l'ordre des lignes provoque le défaut ; il ne dit rien de PostgreSQL. La preuve BugHunter est une preuve, pas le test de non-régression : `/develop` écrirait le sien par la surface publique, en intégration (règle 1b).
- **Gravité** : mineur (écart local passager, réparé par la réconciliation). **Fréquence** : rare. **Matrice** : registre.
- **Verdict** : registre — défaut de code réel, mais aucun médecin ne le remonterait au support dans les conditions connues.

## Titre
[BUG] « Tout marquer comme lu » laisse un non-lu dans « Pour info »

## Sévérité
MINOR — Le test constate un état de lecture local erroné et un compteur de non-lus à 1 malgré le succès du lot. À l’écran, le médecin pourrait revoir un avis qu’il vient de marquer comme lu. La durée de cet écart et l’état du serveur de messagerie restent inconnus.

## Fonctionnalité concernée
Messages · Tout sélectionner et marquer comme lu dans la boîte de réception (api-mail)

## Description du problème
Dans INBOX, une ancienne ligne non lue de numéro 7 précède le courrier actuel de même numéro. Le lot contient les numéros actuels 7 et 8.

Le service renvoie un succès pour deux messages. Le compteur « Pour info » passe de deux à un non-lu. Le message actuel 7 reste non lu et l’ancien passe en lu.

## Impact utilisateur et métier
Le test constate un état de lecture local erroné et un compteur de non-lus à 1 malgré le succès du lot. À l’écran, le médecin pourrait revoir un avis qu’il vient de marquer comme lu. La durée de cet écart et l’état du serveur de messagerie restent inconnus.

## Prérequis de reproduction
Boîte de test avec INBOX de génération 20. Simuler avant la prochaine réconciliation une écriture tardive du numéro 7 de génération 10, non lu, puis ajouter deux avis automatiques non lus de génération 20, numéros 7 et 8. Pour reproduire l’écart, la recherche sans filtre doit rencontrer l’ancienne ligne en premier.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la boîte de réception de test, vérifier que les deux avis actuels sont les seuls visibles et que « Pour info » indique deux non-lus.
2. Utiliser « Tout sélectionner » puis « Marquer comme lu » pour les deux avis.
3. Avant toute resynchronisation, relire les compteurs des dossiers et ouvrir « Pour info » avec le filtre « Non lus ».
4. Comparer les états locaux des deux numéros 7 et du témoin 8. Ce parcours écran reste à vérifier.

## Résultat observé
Le service renvoie un succès pour deux messages. Le compteur « Pour info » passe de deux à un non-lu. Le message actuel 7 reste non lu et l’ancien passe en lu.

## Résultat attendu
Le lot réussit pour deux messages. Les deux avis actuels sont lus, le compteur affiche zéro et l’ancien message ne reçoit aucun marquage.

## Critères d'acceptation
Les numéros 7 et 8 de génération 20 sont lus. Aucune ligne 7 de génération 10 ne passe en lu. « Pour info » conserve deux messages et compte zéro non-lu.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterLectureGroupeeGenerationTests.ToutMarquerLuNeLaisseAucunNonLuDansPourInfoQuandUnNumeroEstReutilise dans tests/mss.mail.infrastructure.tests/BugHunterLectureGroupeeGenerationTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterLectureGroupeeGenerationTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterLectureGroupeeGenerationTests.cs
new file mode 100644
index 00000000..ee2e0124
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterLectureGroupeeGenerationTests.cs
@@ -0,0 +1,71 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.EntityFrameworkCore;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+using Xunit;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterLectureGroupeeGenerationTests
+{
+    [Fact]
+    public async Task ToutMarquerLuNeLaisseAucunNonLuDansPourInfoQuandUnNumeroEstReutilise()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        using var db = TestDbContextFactory.Create();
+        using var mails = new MailRepository(db, NullLogger<MailRepository>.Instance);
+        var propagation = Substitute.For<IFlagPropagationService>();
+        propagation.EnqueueFlagChangeAsync(FlagChangeKind.MarkRead, "INBOX", Arg.Any<uint>(), ct)
+            .Returns(Result.Success());
+        var service = new EmailFlagService(mails, Substitute.For<IAuditService>(), propagation);
+
+        // Une écriture tardive de la génération 10 précède les deux arrivées de la génération 20.
+        db.MailFolders.Add(new MailFolder { Path = "INBOX", Name = "INBOX", UidValidity = 20 });
+        var ancien = new Mail
+        {
+            FolderPath = "INBOX", UidValidity = 10, Uid = 7, IsRead = false,
+            FromAddress = "dr.exemple@exemple.test"
+        };
+        db.Mails.Add(ancien);
+        await db.SaveChangesAsync(ct);
+
+        static MailDto Avis(uint uid) => new()
+        {
+            FolderPath = "INBOX", Uid = uid, IsRead = false, IsAutomatic = true,
+            From = new MailAddressDto { Address = "dr.exemple@exemple.test" }
+        };
+
+        var cible = await mails.AddNewMail(Avis(7));
+        var temoin = await mails.AddNewMail(Avis(8));
+        db.ChangeTracker.Clear();
+        Assert.NotEqual(ancien.Id, cible);
+        var courant = await db.Mails.AsNoTracking().SingleAsync(m => m.Id == cible, ct);
+        Assert.Equal(20L, courant.UidValidity);
+        Assert.False(courant.IsRead);
+        var avant = Assert.Single(await mails.GetTagFoldersAsync());
+        Assert.Equal("Pour info", avant.Name);
+        Assert.Equal(2, avant.Count);
+        Assert.Equal(2, avant.UnreadCount);
+
+        var resultat = await service.UpdateEmailsReadStatusAsync("INBOX", [7u, 8u], ct);
+        Assert.True(resultat.IsSuccess);
+        Assert.Equal(2, resultat.Value);
+        db.ChangeTracker.Clear();
+
+        // Sans réutilisation de numéro, le même lot doit bien faire passer le témoin en lu.
+        var sansCollision = await db.Mails.AsNoTracking().SingleAsync(m => m.Id == temoin, ct);
+        Assert.True(sansCollision.IsRead);
+        var apres = Assert.Single(await mails.GetTagFoldersAsync());
+        Assert.Equal(avant.TagCode, apres.TagCode);
+        Assert.Equal(2, apres.Count);
+        var ancienLu = await db.Mails.AnyAsync(m => m.Id == ancien.Id && m.IsRead, ct);
+        var cibleLue = await db.Mails.AnyAsync(m => m.Id == cible && m.IsRead, ct);
+        Assert.Equal((false, true, 0), (ancienLu, cibleLue, apres.UnreadCount));
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterLectureGroupeeGenerationTests.ToutMarquerLuNeLaisseAucunNonLuDansPourInfoQuandUnNumeroEstReutilise`

Avant correction, deux échecs attendus et observés sur ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: Tuple (False, True, 0)
Actual:   Tuple (True, False, 1) ».

## Analyse technique
Le PUT de src/Api/Controllers/V1/MailController.cs:1408-1438 transmet le dossier et les UID. Le test démarre dans la couche applicative, avec préparation par MailRepository.AddNewMail et pose réelle du tag via MailRepository.SystemTags.cs:63-95. Dans src/Application/Services/Implementation/EmailFlagService.cs:194-208 et 281-289, le service appelle le dépôt par UID et renvoie la taille du lot après prise en charge. Dans src/Infrastructure/Repositories/MailDb/MailRepository.cs:2951-2963, le prédicat d’écriture omet la génération que CurrentInboxMailsAsync applique au compteur. EF Core InMemory retrouve ici l’ancienne ligne en premier. La coexistence est prévue par le modèle et par tests/mss.mail.integration.tests/Repository/UidValidityCollisionIntegrationTests.cs:136-158. La fenêtre entre écriture tardive et réconciliation est simulée, voir MailRepository.cs:1147-1153. Audit et propagation sont doublés. Ni l’ordre des lignes sous PostgreSQL, ni HTTP, ni IMAP, ni l’écran n’ont été exercés.

Contrat vérifié dans api-mail, src/Application/Services/Interfaces/IEmailFlagService.cs:31-34 (messages visés et nombre affecté), src/Infrastructure/Persistance/MailDataContext.cs:125-129 (identité par dossier, génération et UID), src/Infrastructure/Repositories/MailDb/MailRepository.cs:1156-1163 et 3666-3685 (périmètre et compteur). dtos-mss, FolderDto.cs:45-56 (compteurs et portée de l’UID). Invariant — Après le marquage réussi des deux seuls avis non lus de « Pour info », les deux avis actuels doivent être lus et le compteur doit valoir zéro. Un ancien courrier de même numéro doit rester hors de la sélection.

## Pistes de correction
Comparer la résolution du message à celle de GetMailAuditSnapshotAsync et vérifier que l’écriture cible la génération en vigueur, quel que soit l’ordre des lignes.

## Recette après correction
Sur le jeu avec collision, vérifier un retour de deux, les deux avis actuels lus, l’ancien sans nouveau marquage et le compteur à zéro sur deux. Refaire avec les lignes insérées dans l’ordre inverse, puis sans ancienne ligne. Les deux avis doivent rester lus et le filtre des non-lus doit être vide dans chaque cas.

## Traçabilité
Finding BH-b97286cbfc989d27, investigation f3ce67eea6144c168732b81fe0e7bf12, unité 0398116906d5edd10c2e28987457f3c548b1fad8f6ca7d1a3f5cf2c9ea80f3af, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/f3ce67eea6144c168732b81fe0e7bf12.json.

## Objectif
Le lot réussit pour deux messages. Les deux avis actuels sont lus, le compteur affiche zéro et l’ancien message ne reçoit aucun marquage.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterLectureGroupeeGenerationTests.ToutMarquerLuNeLaisseAucunNonLuDansPourInfoQuandUnNumeroEstReutilise, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
Depuis Api/Mail, exécuter dotnet build tests/mss.mail.infrastructure.tests --no-restore puis dotnet test tests/mss.mail.infrastructure.tests --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterLectureGroupeeGenerationTests.ToutMarquerLuNeLaisseAucunNonLuDansPourInfoQuandUnNumeroEstReutilise"

Boîte de test avec INBOX de génération 20. Simuler avant la prochaine réconciliation une écriture tardive du numéro 7 de génération 10, non lu, puis ajouter deux avis automatiques non lus de génération 20, numéros 7 et 8. Pour reproduire l’écart, la recherche sans filtre doit rencontrer l’ancienne ligne en premier.

1. Dans la boîte de réception de test, vérifier que les deux avis actuels sont les seuls visibles et que « Pour info » indique deux non-lus.
2. Utiliser « Tout sélectionner » puis « Marquer comme lu » pour les deux avis.
3. Avant toute resynchronisation, relire les compteurs des dossiers et ouvrir « Pour info » avec le filtre « Non lus ».
4. Comparer les états locaux des deux numéros 7 et du témoin 8. Ce parcours écran reste à vérifier.

Sur le jeu avec collision, vérifier un retour de deux, les deux avis actuels lus, l’ancien sans nouveau marquage et le compteur à zéro sur deux. Refaire avec les lignes insérées dans l’ordre inverse, puis sans ancienne ligne. Les deux avis doivent rester lus et le filtre des non-lus doit être vide dans chaque cas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-596.md.

Empreinte BugHunter b97286cbfc989d271c1aa660af12859ab0f7ae3f8f6bb2f634bed7551c364719

## Timings

*(généré par `tools/timing/report.sh --task task-596 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 1 min 45 s | — | — | — | contre-analyse : registre, décision humaine requise |
| /contre-analyse | ok | 1 min 04 s | — | — | — | registre, mineur, rare |
| **Total cycle** | | **2 min 49 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
