# task-618 — [BUG] Une prise de connaissance enregistrée peut manquer au journal d’audit

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-7b20e70671ff2145 (P1)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Dans la boîte déléguée du cabinet, vous confirmez « Pris connaissance » sur un compte rendu.

### Le problème

Si la préparation du journal dépasse le délai prévu, votre geste pourrait rester dans l’historique du document sans figurer au journal.

### Le risque pour vous

Vous pourriez refaire un geste déjà enregistré.

### Le comportement attendu

Seuls les gestes conservés doivent figurer comme réussis, chacun une fois à votre nom.

### Comment vérifier la correction

1. Demandez à l’équipe de test deux comptes rendus fictifs et un journal actif.
2. Dans « Traitement », confirmez « Pris connaissance » sur le premier. Faites vérifier sa trace au journal.
3. Faites préparer le dépassement de délai pour le second, puis confirmez une seule fois.
4. Faites contrôler l’enregistrement du geste puis attendez la fin du traitement du journal.
5. Si le geste est conservé, vérifiez une seule mention pour le bon document à votre nom de délégataire.
6. En cas de refus avant enregistrement, vérifiez qu’aucun succès ne figure au journal.

### Niveau de preuve

L’essai simulé a montré un geste accepté sans trace émise. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-7b20e70671ff2145).

## Titre
[BUG] Une prise de connaissance enregistrée peut manquer au journal d’audit

## Sévérité
MAJOR — Fréquence : occasionnel — en boîte déléguée, la prise de connaissance entraîne une lecture supplémentaire pour le journal. Un ralentissement passager de la base peut faire expirer cette lecture après l’écriture du geste.
Écran : non vérifié.
Les deux rejeux fournis du test initial montrent une écriture acceptée par le dépôt simulé et aucune trace de succès émise pour ce document. Gravité majeure selon la règle 14. Le geste pourrait manquer au journal de la boîte tout en restant dans l’historique du document. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Prise de connaissance d’un compte rendu dans une boîte déléguée (api-mail)

## Description du problème
Un délégataire confirme « Pris connaissance ». La lecture du contexte destiné au journal dépasse son délai après l’acceptation de l’écriture.

Le dépôt simulé accepte une prise de connaissance sans que le service émette la trace de succès correspondante.

## Impact utilisateur et métier
Fréquence : occasionnel — en boîte déléguée, la prise de connaissance entraîne une lecture supplémentaire pour le journal. Un ralentissement passager de la base peut faire expirer cette lecture après l’écriture du geste.
Écran : non vérifié.
Les deux rejeux fournis du test initial montrent une écriture acceptée par le dépôt simulé et aucune trace de succès émise pour ce document. Gravité majeure selon la règle 14. Le geste pourrait manquer au journal de la boîte tout en restant dans l’historique du document. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Sur banc isolé, ouvrir la boîte fictive du cabinet déjà rattachée par saisie en délégation. Vérifier le rôle de délégataire, le journal actif et l’accès du titulaire à ce journal. Préparer en réception deux comptes rendus fictifs distincts, signalés et en attente, et un troisième sans signalement. Relever les identifiants des documents et vérifier l’absence de geste ou de trace antérieurs pour eux. L’équipe de test doit pouvoir isoler la panne de lecture du deuxième document, contrôler les écritures indépendamment du cache et suivre la fin du traitement du journal.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Faire soumettre par l’équipe de test une prise de connaissance sans note pour le document sans signalement. Contrôler le refus et l’absence d’écriture.
2. Dans la boîte de réception, ouvrir le premier message signalé. Dans « Traitement », confirmer une fois la prise de connaissance sans note. Faire vérifier l’écriture et attendre que le titulaire retrouve au journal une seule trace de succès pour ce document au nom du délégataire.
3. Faire préparer une expiration de la seule lecture GetAuditMetadataAsync du second document. Ouvrir son message et effectuer le même geste une fois. Faire vérifier que la lecture a bien expiré. Relever le retour sans renouveler le geste.
4. Faire relire les acquittements conservés par la boîte pour chacun des trois documents, indépendamment du retour et du journal. Relever le geste, le nom et le rôle de l’auteur de chaque écriture.
5. Faire confirmer que les lots du test ont fini de s’écrire et qu’aucun événement du test ne reste en attente, en reprise ou en quarantaine. Relire toutes les pages du journal de la même boîte sur la période de l’essai. Rapprocher les succès BiologyAcknowledged par document, puis vérifier leur auteur et son rôle.

## Résultat observé
Le dépôt simulé accepte une prise de connaissance sans que le service émette la trace de succès correspondante.

## Résultat attendu
Si le geste est enregistré, le journal doit en rendre compte une fois pour le bon document. Un refus avant écriture ne doit laisser aucune trace de succès.

## Critères d'acceptation
La trace témoin doit rester lisible. Si elle manque, si la panne ciblée n’est pas constatée ou si le traitement du journal reste incertain, la recherche d’une trace manquante sur la cible est non concluante. Pour chaque document, compter séparément les nouvelles prises de connaissance et les traces de succès correspondantes. Une prise conservée exige un unique succès pour le même document, avec le même nom et le rôle de délégataire. Un refus avant écriture exige zéro écriture et zéro succès. Toute autre combinaison échoue.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTracePriseConnaissanceTests.ChaquePriseDeConnaissanceEnregistreeLaisseUneTraceMalgreUnePanneDeLecture dans tests/mss.mail.api.tests/BugHunterTracePriseConnaissanceTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTracePriseConnaissanceTests.cs b/tests/mss.mail.api.tests/BugHunterTracePriseConnaissanceTests.cs
new file mode 100644
index 00000000..00aaefdd
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTracePriseConnaissanceTests.cs
@@ -0,0 +1,115 @@
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.Helpers;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterTracePriseConnaissanceTests
+{
+    [Fact]
+    public async Task ChaquePriseDeConnaissanceEnregistreeLaisseUneTraceMalgreUnePanneDeLecture()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var temoin = new Guid("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa");
+        var cible = new Guid("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb");
+        var contexte = new UserContextInfo
+        {
+            Email = "cabinet@exemple.test",
+            PersonLastName = "Exemple",
+            MailboxRole = MailboxRole.Delegate
+        };
+        var depot = Substitute.For<IBiologyAckRepository>();
+        var ecritures = new List<BiologyAck>();
+        depot.DocumentExistsAsync(Arg.Any<Guid>(), Arg.Any<CancellationToken>()).Returns(true);
+        depot.DocumentHasAbnormalBiologyAsync(Arg.Any<Guid>(), Arg.Any<CancellationToken>())
+            .Returns(appel => appel.Arg<Guid>() == temoin || appel.Arg<Guid>() == cible);
+        depot.AddAsync(Arg.Any<BiologyAck>(), Arg.Any<CancellationToken>()).Returns(appel =>
+        {
+            var acte = appel.Arg<BiologyAck>();
+            acte.Id = new Guid(ecritures.Count + 1, 0, 0, new byte[8]);
+            ecritures.Add(acte);
+            return acte.Id;
+        });
+        var panne = new TimeoutException("Lecture du contexte du journal interrompue");
+        depot.GetAuditMetadataAsync(temoin, Arg.Any<CancellationToken>())
+            .Returns(new BiologyAckAuditMetadata(null, null, null, 7, "INBOX", null));
+        depot.GetAuditMetadataAsync(cible, Arg.Any<CancellationToken>())
+            .Returns(_ => Task.FromException<BiologyAckAuditMetadata?>(panne));
+
+        var audit = Substitute.For<IAuditService>();
+        var traces = new List<MssAuditTrace>();
+        audit.When(a => a.Trace(AuditActionType.BiologyAcknowledged, Arg.Any<Action<MssAuditTrace>>()))
+            .Do(appel =>
+            {
+                var trace = new MssAuditTrace();
+                appel.Arg<Action<MssAuditTrace>>()(trace);
+                traces.Add(trace);
+            });
+        var service = new BiologyAckService(depot, audit, contexte, NullLogger<BiologyAckService>.Instance);
+        var controleur = new BiologyAcksController(
+            NullLogger<BiologyAcksController>.Instance, service, Substitute.For<IPatientRepository>(),
+            Substitute.For<IResilientCacheService>(), contexte, new ModelStateLogger(NullLogger<ModelStateLogger>.Instance),
+            Substitute.For<IOverdueCutoffsProvider>())
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() }
+        };
+        var geste = new BiologyAckRequestDto(BiologyAckActionType.Acknowledged, null);
+
+        // Un document sans signalement ne déclenche ni écriture ni trace.
+        var nonSignale = new Guid("cccccccc-cccc-cccc-cccc-cccccccccccc");
+        await Assert.ThrowsAsync<BiologyAckBadRequestException>(() => controleur.RecordAckAsync(nonSignale, geste, ct));
+        Assert.Empty(ecritures);
+        Assert.Empty(traces);
+        await depot.Received().DocumentHasAbnormalBiologyAsync(nonSignale, Arg.Any<CancellationToken>());
+
+        // Même délégataire, même geste, lecture disponible.
+        var reponse = await controleur.RecordAckAsync(temoin, geste, ct);
+        var succes = Assert.IsType<OkObjectResult>(reponse);
+        var retour = Assert.IsType<BiologyAckDto>(succes.Value);
+        Assert.Equal(temoin, retour.MedicalDocumentId);
+        var acteTemoin = Assert.Single(ecritures);
+        Assert.Equal(MailboxRoles.Delegate, acteTemoin.CreatedByRole);
+        Assert.Equal(contexte.PersonLastName, acteTemoin.CreatedByLastName);
+        var traceTemoin = Assert.Single(traces);
+        Assert.True(traceTemoin.Success);
+        Assert.Equal(temoin.ToString(), traceTemoin.DocumentId);
+        Assert.Equal(geste.Action, retour.Action);
+        Assert.Equal(acteTemoin.Id, retour.Id);
+        Assert.Equal(temoin, acteTemoin.MedicalDocumentId);
+        Assert.Equal(geste.Action, acteTemoin.Action);
+        await depot.Received().GetAuditMetadataAsync(temoin, Arg.Any<CancellationToken>());
+        await depot.DidNotReceive().GetAuditMetadataAsync(cible, Arg.Any<CancellationToken>());
+
+        // Seule la relecture destinée au journal échoue. Un refus avant écriture reste possible.
+        var erreur = await Record.ExceptionAsync(() => controleur.RecordAckAsync(cible, geste, ct));
+        await depot.Received().DocumentExistsAsync(cible, Arg.Any<CancellationToken>());
+        await depot.Received().DocumentHasAbnormalBiologyAsync(cible, Arg.Any<CancellationToken>());
+        await depot.Received().GetAuditMetadataAsync(cible, Arg.Any<CancellationToken>());
+
+        var actesAcceptes = ecritures.Count(a => a.MedicalDocumentId == cible && a.Action == geste.Action);
+        var tracesDuGeste = traces.Count(t => t.Success && t.DocumentId == cible.ToString());
+        var refus = erreur is UnavailableException && actesAcceptes == 0;
+        Assert.True(erreur is null || ReferenceEquals(erreur, panne) || refus);
+        Assert.True(erreur is not null || actesAcceptes == 1);
+        Assert.InRange(actesAcceptes, 0, 1);
+        Assert.Contains(acteTemoin, ecritures);
+        Assert.Contains(traceTemoin, traces);
+        Assert.Equal(1 + actesAcceptes, ecritures.Count);
+        Assert.DoesNotContain(ecritures, a => a.CreatedByLastName != contexte.PersonLastName);
+        Assert.DoesNotContain(ecritures, a => a.CreatedByRole != MailboxRoles.Delegate);
+        Assert.Equal(1 + tracesDuGeste, traces.Count(t => t.Success));
+        Assert.Equal(actesAcceptes, tracesDuGeste);
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTracePriseConnaissanceTests.ChaquePriseDeConnaissanceEnregistreeLaisseUneTraceMalgreUnePanneDeLecture`

Avant correction, deux échecs attendus et observés sur 229d86c661bf50fcd59490f50f394a4045422a98. Assertion relevée « Assert.Equal() Failure: Values differ
Expected: 1
Actual:   0 ».

## Analyse technique
Le test appelle directement BiologyAcksController.RecordAckAsync sur la route de création /api/v1/medical-documents/{documentId}/biology-ack. Le rôle est déjà fourni. La route identifie le document sans paramètre de dossier. INBOX est la métadonnée du témoin. BiologyAckService vérifie l’existence et le signalement, puis attend AddAsync avant EmitAuditAsync. Dans src/Infrastructure/Repositories/MailDb/BiologyAckRepository.cs:48-50,244-260, la sauvegarde et la relecture destinée au journal sont distinctes. Si cette relecture expire, le service n’atteint pas Trace. TracedInCode ne produit aucun événement de secours. Les deux rejeux initiaux comparent une écriture à zéro succès. Le test renforcé vérifie les appels au dépôt, l’identité du geste témoin, la panne ciblée, le nombre d’écritures, le nom et le rôle sur les actes et l’absence de succès supplémentaire. Le double d’IAuditService recueille immédiatement les émissions BiologyAcknowledged. Il ne valide ni l’attribution des traces par AuditService ni leur persistance. Sur banc, l’historique se relit séparément dans MailRepository.cs:5648-5656. AuditService.cs:99-110,121-145 complète et met en file la trace. AuditBackgroundService.cs:62-85 traite les lots et les reprises. AuditController.cs:47-79 limite la lecture à la boîte ouverte et à la période demandée. La persistance réelle, la réponse HTTP et l’écran restent non vérifiés.

Contrat vérifié dans Dans api-mail, src/Api/Controllers/V1/BiologyAcksController.cs:31-33,64-70,90-92 et src/Api/Audit/AuditAttributes.cs:154-162 confient la trace au code de l’action ou du service. src/Application/Services/Implementation/BiologyAckService.cs:197-223,258-276 relie Acknowledged à BiologyAcknowledged pour le document. tests/mss.mail.application.tests/Services/BiologyAcks/BiologyAckServiceTests.cs:69-90,135-145 vérifie une écriture et une émission pour le geste valide et le refus sans écriture en l’absence de signalement. Dans e2e/scenarios.yml, E2E-MAILBOX-004 (1576-1584) établit le rôle, E2E-BIO-001 (528-541) décrit « Traitement » et l’auteur, E2E-AUDIT-001 (1610-1621) illustre la lecture par le titulaire d’un autre acte délégué. Aucun de ces parcours ne décrit la réponse du client à cette panne. Invariant — Chaque prise de connaissance enregistrée doit produire exactement une trace de succès pour le même document, imputable à la personne qui a agi.

## Pistes de correction
Pour la recette, rapprocher les écritures et les événements du journal par document et par geste. Contrôler séparément le nom et le rôle de l’auteur dans la boîte déléguée.

## Recette après correction
1. Pour le document ciblé, soit une prise de connaissance est conservée avec exactement une trace de succès au nom du délégataire pour ce document, soit la demande est refusée avant écriture sans aucun succès au journal.
2. Le témoin sans incident conserve exactement une prise de connaissance et une trace de succès au nom du même délégataire sur le bon document, y compris après la panne ciblée.
3. La demande sans signalement reste refusée sans écriture ni trace de succès. Aucun des trois gestes ne crée d’écriture ou de succès supplémentaire sur un autre document.

## Traçabilité
Finding BH-7b20e70671ff2145, investigation 770952deeeab43e78fc37587b3c7c0a9, unité 0f645be5a6865f4c9363a62c7eaa0b5a01ff70af16e91ebc6502bbfb44a4a713, détection 2026-12-26.
Versions {"api-mail": "229d86c661bf50fcd59490f50f394a4045422a98", "client-angular": "f9d14b317a0fd7ae39c79b5c76364eda18133f28", "client-mobile": "647253e789e84e2e7d467d2c2877b461cb6d9571", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/770952deeeab43e78fc37587b3c7c0a9.json, state/proofs/90454420d02d46cb8ad208945bf84a64.json.

## Objectif
Si le geste est enregistré, le journal doit en rendre compte une fois pour le bon document. Un refus avant écriture ne doit laisser aucune trace de succès.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTracePriseConnaissanceTests.ChaquePriseDeConnaissanceEnregistreeLaisseUneTraceMalgreUnePanneDeLecture, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.BugHunterTracePriseConnaissanceTests.ChaquePriseDeConnaissanceEnregistreeLaisseUneTraceMalgreUnePanneDeLecture"

Sur banc isolé, ouvrir la boîte fictive du cabinet déjà rattachée par saisie en délégation. Vérifier le rôle de délégataire, le journal actif et l’accès du titulaire à ce journal. Préparer en réception deux comptes rendus fictifs distincts, signalés et en attente, et un troisième sans signalement. Relever les identifiants des documents et vérifier l’absence de geste ou de trace antérieurs pour eux. L’équipe de test doit pouvoir isoler la panne de lecture du deuxième document, contrôler les écritures indépendamment du cache et suivre la fin du traitement du journal.

1. Faire soumettre par l’équipe de test une prise de connaissance sans note pour le document sans signalement. Contrôler le refus et l’absence d’écriture.
2. Dans la boîte de réception, ouvrir le premier message signalé. Dans « Traitement », confirmer une fois la prise de connaissance sans note. Faire vérifier l’écriture et attendre que le titulaire retrouve au journal une seule trace de succès pour ce document au nom du délégataire.
3. Faire préparer une expiration de la seule lecture GetAuditMetadataAsync du second document. Ouvrir son message et effectuer le même geste une fois. Faire vérifier que la lecture a bien expiré. Relever le retour sans renouveler le geste.
4. Faire relire les acquittements conservés par la boîte pour chacun des trois documents, indépendamment du retour et du journal. Relever le geste, le nom et le rôle de l’auteur de chaque écriture.
5. Faire confirmer que les lots du test ont fini de s’écrire et qu’aucun événement du test ne reste en attente, en reprise ou en quarantaine. Relire toutes les pages du journal de la même boîte sur la période de l’essai. Rapprocher les succès BiologyAcknowledged par document, puis vérifier leur auteur et son rôle.

1. Pour le document ciblé, soit une prise de connaissance est conservée avec exactement une trace de succès au nom du délégataire pour ce document, soit la demande est refusée avant écriture sans aucun succès au journal.
2. Le témoin sans incident conserve exactement une prise de connaissance et une trace de succès au nom du même délégataire sur le bon document, y compris après la panne ciblée.
3. La demande sans signalement reste refusée sans écriture ni trace de succès. Aucun des trois gestes ne crée d’écriture ou de succès supplémentaire sur un autre document.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d’une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle, comportement existant rétabli
- **Exigences DSR honorées** : non applicable — aucune exigence DSR nouvelle, comportement existant rétabli
- **INS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Authentification PS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Habilitations** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Interop CI-SIS** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Tracé PGSSI-S** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Consentement patient** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Référentiels métier** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement de données personnelles
- **MSSanté** : concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-618.md.

Empreinte BugHunter 7b20e70671ff214572c59631012f6571cdba07680194a9782b1451da0a5508ab
