# task-599 — [BUG] Un message attribué manque dans « Pour moi »

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-ea027025ba20c248 (P2)
**Contre-analyse**: registre — 2026-12-23 (mineur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Votre secrétaire vous attribue deux résultats d’examens. Vous ouvrez « Pour moi » pour faire le point avant la fin des consultations.

### Le problème

Un seul courrier peut apparaître dans votre liste personnelle alors que les deux vous sont bien attribués.

### Le risque pour vous

Après avoir lu le premier résultat, vous pourriez penser avoir terminé. Votre secrétaire vous a pourtant confié les deux.

### Le comportement attendu

« Pour moi » doit montrer les deux courriers qui vous sont attribués.

### Comment vérifier la correction

1. Faites préparer trois courriers fictifs, dont un qui restera sans attribution.
2. Demandez à votre secrétaire de vous attribuer les deux premiers avec « À traiter par ».
3. Vérifiez les deux attributions dans la boîte de réception.
4. Ouvrez « Pour moi » sans filtre ni recherche. Vérifiez que seuls les deux courriers attribués apparaissent, même après actualisation.

### Niveau de preuve

Deux attributions ont donné un seul courrier dans la liste de test. Aucune perte de courrier n’a été constatée. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

Le cas reste rare : il faut un courrier dont l’identifiant technique est mal formé par le logiciel de l’expéditeur. Aucun courrier de ce type n’a été trouvé dans la base locale de 11 421 messages (contrôle du 2026-12-23).

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-ea027025ba20c248).

## Contre-analyse (2026-12-23)

Relecture par Claude de la fiche BugHunter (`agents/contre-analyse.md`). Détail dans « Condition de déclenchement » plus bas.

1. **Déclencheur** : un Message-ID **sans chevrons** entouré de blancs. MailKit retire chevrons et blancs d'un Message-ID conforme ; seul un en-tête hors norme (RFC 5322 impose les chevrons) garde ses blancs. Base locale du poste : 0 sur 11 421 messages. **Fréquence : rare.**
2. **Écran** : le message manquerait dans « Pour moi » et dans « À traiter ». La liste est servie telle quelle par l'API ; l'effet client n'a pas été lu ligne à ligne.
3. **Voisins** : `MailHandlingQueries.HasAnchorIn` porte la même expression (« À traiter », compteurs, retards). Déjà dans la fiche.
4. **Chemin sensible** : SQL optimisé. Les expressions d'ancrage sont écrites en égalité simple pour une semi-jointure par hachage (task-499) : les élargir dégraderait la performance. Correctif recommandé à l'écriture (`Trim()` dans `MapDtoToMail`).
5. **Test fragile** : lit par réflexion le champ privé `BaseRepository._dataContext`, sur une base de test et non sur PostgreSQL, alors que le défaut est dans une expression SQL. À remplacer par un test d'intégration (règle 1b).

Gravité **mineur**, fréquence **rare** → matrice : **registre**. Verdict : **registre** — défaut réel, mais aucun message réel connu ne le déclenche. À trancher par l'humain.

## Titre
[BUG] Un message attribué manque dans « Pour moi »

## Sévérité
MINOR — Le dépôt renvoie une seule clé pour deux attributions ouvertes. À l’écran, le médecin pourrait oublier le second message et « Tout sélectionner » pourrait le laisser hors du marquage comme lu. Le test ne démontre ni perte du courrier ni modification du statut de lecture.

## Fonctionnalité concernée
Messages attribués, vue « Pour moi » avant une sélection groupée (api-mail)

## Description du problème
Dans INBOX, attribuer ensemble deux messages non lus au même lecteur. Le miroir conserve des espaces autour du Message-ID du second. Demander la première page de 25 sans filtre de retard.

La lecture des attributions par message donne deux attributions ouvertes. La page du même lecteur ne contient que le premier message.

**Condition de déclenchement (contre-analyse du 2026-12-23).** MailKit 4.18.1 retire chevrons et blancs d’un Message-ID entre chevrons, mais rend tel quel un Message-ID **sans chevrons** entouré de blancs. Essai sur `Envelope.TryParse` : `" <cible@exemple.test> "` → `cible@exemple.test` ; `" cible@exemple.test "` → `" cible@exemple.test "`. Le défaut demande donc un en-tête hors norme (RFC 5322 impose les chevrons). Base locale du poste : 0 Message-ID avec blancs extérieurs sur 11 421 messages, et 0 avec chevrons.

## Impact utilisateur et métier
Le dépôt renvoie une seule clé pour deux attributions ouvertes. À l’écran, le médecin pourrait oublier le second message et « Tout sélectionner » pourrait le laisser hors du marquage comme lu. Le test ne démontre ni perte du courrier ni modification du statut de lecture.

**Même défaut hors de « Pour moi »** : `MailHandlingQueries.HasAnchorIn` (MailHandlingQueries.cs:150-153) retire aussi les seuls chevrons côté `Mails`. Un message ainsi identifié perd donc aussi son état de traitement dans les requêtes qui passent par `AnchoredIn` : « À traiter », compteurs, retards (`MailHandlingQueries.cs:136`, `MailAssignmentRepository.cs:226`).

## Prérequis de reproduction
Jeu synthétique en mémoire, trois messages non lus dans INBOX, sans traitement. Les UID 11, 12 et 13 portent respectivement un Message-ID entre chevrons, un autre entouré de deux espaces extérieurs (un de chaque côté) et un troisième simple. Pour la recette écran, disposer d’une boîte de test contenant ces lignes et de deux personnes actives.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans la boîte de réception de test, sélectionner 11 et 12, puis les attribuer avec « À traiter par » à la même personne. Laisser 13 libre.
2. Pour cette personne, vérifier sur les lignes de réception que les deux attributions sont ouvertes.
3. Ouvrir « Pour moi », première page de 25, sans filtre de retard ni recherche. Comparer les lignes aux deux attributions.
4. Pour la non-régression, utiliser « Tout sélectionner » puis « Marquer lu » et recharger la réception. Cette recette écran reste à exécuter.

## Résultat observé
La lecture des attributions par message donne deux attributions ouvertes. La page du même lecteur ne contient que le premier message.

## Résultat attendu
« Pour moi » présente 11 et 12 une fois chacun. Le message 13 reste hors de la liste.

## Critères d'acceptation
La page testée contient la clé INBOX/12 si son attribution est ouverte pour le lecteur. INBOX/11 reste présent et INBOX/13 absent.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterAttributionPourMoiTests.PourMoiInclutLeMessageAttribueMalgreLesEspacesAutourDeSonIdentifiant dans tests/mss.mail.infrastructure.tests/BugHunterAttributionPourMoiTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterAttributionPourMoiTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterAttributionPourMoiTests.cs
new file mode 100644
index 00000000..2bc1b41a
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterAttributionPourMoiTests.cs
@@ -0,0 +1,55 @@
+using System.Reflection;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.application.Helpers;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterAttributionPourMoiTests
+{
+    [Fact]
+    public async Task PourMoiInclutLeMessageAttribueMalgreLesEspacesAutourDeSonIdentifiant()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var db = TestDbContextFactory.Create();
+        using var mails = new MailRepository(db, NullLogger<MailRepository>.Instance);
+        using var attributions = new MailAssignmentRepository(new UserContextInfo(),
+            NoOpResilientCacheService.Instance, NullLogger<MailAssignmentRepository>.Instance);
+        // Ce dépôt ne propose pas de constructeur prenant le contexte en mémoire.
+        var champ = typeof(BaseRepository).GetField("_dataContext", BindingFlags.Instance | BindingFlags.NonPublic);
+        Assert.NotNull(champ);
+        champ.SetValue(attributions, db);
+
+        static MailKeyDto Cle(uint uid) => new() { FolderPath = "INBOX", Uid = uid };
+        static MailDto Courrier(uint uid, string id) => new()
+        {
+            FolderPath = "INBOX", Uid = uid, MessageId = id, Subject = "Test",
+            From = new MailAddressDto { Address = "dr.exemple@exemple.test" },
+            To = [], Cc = [], Bcc = [], Attachments = [], IsRead = false,
+        };
+        const string ordinaire = "<temoin@exemple.test>";
+        const string avecEspaces = " cible@exemple.test ";
+        await mails.AddNewMail(Courrier(11, ordinaire));
+        await mails.AddNewMail(Courrier(12, avecEspaces));
+        await mails.AddNewMail(Courrier(13, "libre@exemple.test"));
+        var personne = new AssigneeSnapshot(Guid.NewGuid(), null, null, null, null);
+        var auteur = new HandlingActor(null, "Exemple", "Test", null);
+        var instant = new DateTime(2026, 12, 1, 10, 0, 0, DateTimeKind.Utc);
+        await attributions.SetAsync([ordinaire, avecEspaces], personne, auteur, instant, false, ct);
+        db.ChangeTracker.Clear();
+
+        var vues = await attributions.GetViewsAsync([Cle(11), Cle(12), Cle(13)], ct);
+        Assert.True(vues[Cle(11)].IsOpen);
+        Assert.True(vues[Cle(12)].IsOpen);
+        Assert.Equal(personne.TenantId, vues[Cle(12)].Assignment.AssigneeTenantId);
+        Assert.DoesNotContain(Cle(13), vues.Keys);
+        var page = await attributions.GetForMePageAsync(personne.TenantId, 1, 25, null, ct);
+        Assert.DoesNotContain(Cle(13), page.Items);
+        Assert.Contains(Cle(11), page.Items);
+        Assert.Contains(Cle(12), page.Items);
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterAttributionPourMoiTests.PourMoiInclutLeMessageAttribueMalgreLesEspacesAutourDeSonIdentifiant`

Avant correction, deux échecs attendus et observés sur ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f. Assertion relevée « Assert.Contains() Failure: Item not found in collection
Collection: [MailKeyDto { FolderPath = INBOX, Uid = 11 }]
Not found:  MailKeyDto { FolderPath = INBOX, Uid = 12 } ».

## Analyse technique
Dans api-mail, MailRepository.MapDtoToMail (src/Infrastructure/Repositories/MailDb/MailRepository.cs:240) conserve les blancs. MailHandlingRepository.TargetsAsync (même dossier, MailHandlingRepository.cs:415) normalise le Message-ID pour MailAssignmentService.AssignBulkAsync puis AssignTargetsAsync (src/Application/Services/Implementation/MailAssignmentService.cs:106-111 et 253-254). Le test exécute AddNewMail, SetAsync, GetViewsAsync et GetForMePageAsync avec EF Core InMemory. Il injecte le contexte de test dans BaseRepository._dataContext par réflexion, sans simuler les requêtes. MailAssignmentRepository.cs:97 et 272-273 normalisent, tandis que ForMe joint à la ligne 238 le résultat de Anchored (261-269). Le contrôleur transmettrait la page via MailAssignmentService.cs:165-169. La présence de blancs en sortie d’un serveur IMAP reste une hypothèse. Aucun échange IMAP, appel HTTP, rendu client ou plan PostgreSQL n’a été exécuté.

Contre-analyse du 2026-12-23 : toutes les lignes `Mails` viennent de l’enveloppe IMAP (`EmailBuildingService.cs:160`, `MessageId = envelope.MessageId`), sans normalisation avant `MapDtoToMail`. Deux expressions SQL comparent l’ancre : `MailAssignmentRepository.Anchored` (261-269) et `MailHandlingQueries.HasAnchorIn` (150-153). Toutes deux ne retirent que les chevrons, alors que `MailReplySummaries.Normalize` retire aussi les blancs.

Contrat vérifié dans api-mail, src/Api/Controllers/V1/MailAssignmentController.cs:109-124 (GetForMePageAsync), src/Application/Services/Repository/IMailAssignmentRepository.cs:52-56 et 71-76, src/Domain/Rules/MailHandlingRule.cs:71, src/Domain/Rules/MailReplySummaries.cs:29-35 et tests/mss.mail.domain.tests/Rules/MailHandlingRuleTests.cs:70-76. Invariant — Chaque message de la boîte de réception attribué au lecteur et non traité depuis doit figurer une fois dans « Pour moi », même si son Message-ID comporte des espaces en début et en fin.

## Pistes de correction
Recommandé : normaliser à l’entrée. `MapDtoToMail` stocke le Message-ID sans blancs extérieurs (`Trim()`), comme le fait déjà le domaine. Aucune ligne existante n’est à reprendre dans la base locale. Vérifier en production avant de renoncer à une migration de données.

À éviter : élargir les deux expressions SQL (`Anchored`, `HasAnchorIn`). task-499 les a écrites en une seule expression comparée par égalité, pour obtenir une semi-jointure par hachage (118 566 pages lues sur 9 000 messages avant). Toute modification devra être mesurée sur le plan PostgreSQL.

Le test d’intégration couvre « Pour moi » et un compteur ou une liste « À traiter » sur un message dont le Message-ID est sans chevrons et entouré de blancs.

## Recette après correction
1. Sur le jeu décrit, les clés de la première page sont exactement INBOX/11 et INBOX/12 et le compteur vaut 2.
2. Une copie supplémentaire du même message ne change pas le compteur. Une attribution close par un traitement ultérieur ne figure plus dans la page.
3. En recette écran sur les trois messages initiaux, après sélection et marquage, 11 et 12 sont lus et 13 reste non lu.

## Traçabilité
Finding BH-ea027025ba20c248, investigation 46f7a0b482b844f3b38e12b388a5a221, unité 044a40aa49d54d9ee0f4278c0ea61c91c112d340581ef1d0d8854536173d71d7, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "9c4a59cf3737bee26edcfc3a4a60f841a3842c78", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/46f7a0b482b844f3b38e12b388a5a221.json.

## Objectif
« Pour moi » présente 11 et 12 une fois chacun. Le message 13 reste hors de la liste.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterAttributionPourMoiTests.PourMoiInclutLeMessageAttribueMalgreLesEspacesAutourDeSonIdentifiant, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore && dotnet test tests/mss.mail.infrastructure.tests/mss.mail.infrastructure.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterAttributionPourMoiTests.PourMoiInclutLeMessageAttribueMalgreLesEspacesAutourDeSonIdentifiant"

Jeu synthétique en mémoire, trois messages non lus dans INBOX, sans traitement. Les UID 11, 12 et 13 portent respectivement un Message-ID entre chevrons, un autre entouré de deux espaces extérieurs (un de chaque côté) et un troisième simple. Pour la recette écran, disposer d’une boîte de test contenant ces lignes et de deux personnes actives.

1. Dans la boîte de réception de test, sélectionner 11 et 12, puis les attribuer avec « À traiter par » à la même personne. Laisser 13 libre.
2. Pour cette personne, vérifier sur les lignes de réception que les deux attributions sont ouvertes.
3. Ouvrir « Pour moi », première page de 25, sans filtre de retard ni recherche. Comparer les lignes aux deux attributions.
4. Pour la non-régression, utiliser « Tout sélectionner » puis « Marquer lu » et recharger la réception. Cette recette écran reste à exécuter.

1. Sur le jeu décrit, les clés de la première page sont exactement INBOX/11 et INBOX/12 et le compteur vaut 2.
2. Une copie supplémentaire du même message ne change pas le compteur. Une attribution close par un traitement ultérieur ne figure plus dans la page.
3. En recette écran sur les trois messages initiaux, après sélection et marquage, 11 et 12 sont lus et 13 reste non lu.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-599.md.

Empreinte BugHunter ea027025ba20c248c2d98b57577512e3faef77f43d547978759d6d44feef9ce1
