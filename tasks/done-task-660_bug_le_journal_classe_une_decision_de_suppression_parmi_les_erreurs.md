# task-660 — [BUG] Le journal classe une décision de suppression, acceptée ou refusée, parmi les erreurs

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-f96e2faaec8aa68c (P2)
**Contre-analyse**: élargie — 2027-01-02 (mineur, occasionnel)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Sur le web, vous acceptez le retrait d’un document dans la boîte partagée du cabinet.

### Le problème

Malgré la confirmation, le journal pourrait indiquer un échec.

### Le risque pour vous

Vous pourriez croire que votre choix reste à faire.

### Le comportement attendu

Votre nom et un succès devraient figurer au journal. Le retrait masque le document sans l’effacer.

### Comment vérifier la correction

1. Avec l’équipe de test, préparez une boîte fictive où vous êtes membre.
2. En réception, lisez la réponse fictive du correspondant. Vérifiez qu’il demande explicitement le retrait.
3. Ouvrez le message original, choisissez « Accepter » et notez l’heure de « Suppression validée ».
4. Dans « Journal d’audit », réglez la période de l’essai, choisissez « Tous » sous « Statut » puis « Rechercher ».
5. Vérifiez l’unique ligne « Suppression acceptée » à cette heure, votre nom dans « Qui » et le statut « Succès ».
6. Activez « ✗ Erreurs » et vérifiez que cette ligne disparaît.

### Niveau de preuve

L’enregistrement simulé a produit une seule trace au nom du membre, marquée en échec. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-f96e2faaec8aa68c) : le résultat de la trace d'une décision de suppression, acceptée **ou refusée**.

## Contre-analyse (2027-01-02)

Relue par Claude sur `origin/develop` d'api-mail (0b3ce618) et de client-angular (9fe2542c). Le défaut est présent.

- **Q1, déclencheur : occasionnel.** Le geste suffit, sans panne ni concurrence : `PatientService.RecordSuppressionDecisionAsync`
  (`PatientService.cs:319-331`) ne pose que `DocumentId` sur la trace, et `MssAuditTrace.Success` vaut `false` par défaut.
  Toute décision enregistrée est donc tracée en échec, à chaque fois. L'entrée existe : `DetectSuppressionRequestAsync`
  marque l'original dès qu'un correspondant professionnel répond sans document (In-Reply-To), même pour un remerciement.
  Base e2e : aucune trace de ce type, donc aucun comptage utile ; fréquence déduite du code.
- **Q2, écran : confirmé par lecture du code, non exécuté.** Le message affiche « Suppression validée » ou « Suppression
  refusée » (`mail-detail.component.html:669`). Le journal web peint la ligne en erreur sur `!trace.success`
  (`audit-list.component.html:58-69`), et « ✗ Erreurs » la garde (`mss-audit.component.ts`, `requestFilter`). Le mobile n'a
  ni cette décision, ni d'écran de journal.
- **Q3, voisin : le refus a le même défaut.** « Refuser » passe par le même appel et sort aussi en échec
  (« Suppression refusée »). Il entre dans le périmètre. Relevé des appels à `Trace` d'api-mail : c'est le seul site qui
  ne pose jamais `Success`. La décision de doublon passe par le filtre `[Audited]`, qui le pose.
- **Q4, chemin sensible : trace d'audit (règle 14).** Ne changer que le résultat : ni type, ni auteur, ni nombre de traces,
  et aucune trace sur un 404. Les traces déjà écrites restent telles quelles : le journal ne se réécrit pas.
- **Q5, test fourni.** Il simule le dépôt et s'arrête au canal. C'est une preuve, pas le test de non-régression : il faut
  un test d'intégration HTTP jusqu'à PostgreSQL, relu par la route du journal (règle 1b).

Gravité : mineur. Fréquence : occasionnel. Matrice : task. Verdict : **élargie** au refus.

## Titre
[BUG] Le journal classe une décision de suppression, acceptée ou refusée, parmi les erreurs

## Sévérité
MINOR — Fréquence : occasionnel — l’expéditeur demande le retrait d’un document déjà reçu. MailRepository.DetectSuppressionRequestAsync (src/Infrastructure/Repositories/MailDb/MailRepository.cs:5128-5179) signale sur l’original une réponse sans document remplissant les conditions prévues. Le médecin peut alors accepter ce retrait. Aucune panne ni simultanéité nécessaire.
Écran : d’après le code Angular, MailDetailComponent pourrait afficher « Suppression validée » (mail-detail.component.html:651-677), tandis que la ligne « Suppression acceptée » porterait la croix « Erreur » dans AuditListComponent (audit-list.component.html:55-70, audit.model.ts:157). Affichage non exécuté.
Démontré en mémoire avec enregistrement simulé — réponse 204, une trace d’échec au nom du membre pour le document attendu. Risque — le médecin pourrait douter de la prise en compte de son choix. Aucune perte de document démontrée.

## Fonctionnalité concernée
Journal d’audit des décisions de suppression de documents dans une boîte partagée (api-mail)

## Description du problème
Dans une boîte où il est membre, le médecin choisit « Accepter » sur le message d’origine portant une « Demande de suppression ». L’enregistrement est confirmé.

L’API répond 204 et émet une seule trace d’acceptation avec le statut d’échec.

## Impact utilisateur et métier
Fréquence : occasionnel — l’expéditeur demande le retrait d’un document déjà reçu. MailRepository.DetectSuppressionRequestAsync (src/Infrastructure/Repositories/MailDb/MailRepository.cs:5128-5179) signale sur l’original une réponse sans document remplissant les conditions prévues. Le médecin peut alors accepter ce retrait. Aucune panne ni simultanéité nécessaire.
Écran : d’après le code Angular, MailDetailComponent pourrait afficher « Suppression validée » (mail-detail.component.html:651-677), tandis que la ligne « Suppression acceptée » porterait la croix « Erreur » dans AuditListComponent (audit-list.component.html:55-70, audit.model.ts:157). Affichage non exécuté.
Démontré en mémoire avec enregistrement simulé — réponse 204, une trace d’échec au nom du membre pour le document attendu. Risque — le médecin pourrait douter de la prise en compte de son choix. Aucune perte de document démontrée.

## Prérequis de reproduction
Sur le web, avec l’équipe de test, ouvrir comme « Membre » une boîte de structure fictive rattachée depuis « Mes boîtes », avec journal d’audit actif. Préparer en boîte de réception un message original contenant un seul document fictif, puis une réponse du même correspondant professionnel, sans document joint, reliée à l’original par In-Reply-To. Son texte demande explicitement le retrait de ce document. Sur l’original, la demande doit être en attente, sans décision antérieure.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans « Messagerie », ouvrir la réponse en boîte de réception. La lire et vérifier que le correspondant demande explicitement le retrait du document concerné. Sans demande claire, ne pas accepter.
2. Ouvrir ensuite le message original marqué « SUPPRESSION DEMANDÉE ». Choisir « Accepter » une seule fois et noter l’heure de la confirmation « Suppression validée ».
3. Dans « Journal d’audit » de la même boîte, régler « Période » pour inclure l’heure de l’essai, « Action » sur « Toutes » et « Statut » sur « Tous ». Laisser les autres filtres vides et « ✗ Erreurs » désactivé. Cliquer sur « Rechercher ».
4. À l’heure relevée, retrouver une seule ligne « Suppression acceptée ». Vérifier le nom et le rôle du membre dans « Qui » et relever le statut, « Succès » ou « Erreur ». Si la ligne manque, ne pas conclure sur son classement.
5. Conserver la période et activer « ✗ Erreurs ». Vérifier si cette même ligne reste visible.

## Résultat observé
L’API répond 204 et émet une seule trace d’acceptation avec le statut d’échec.

## Résultat attendu
Le journal indique une seule acceptation réussie au nom du membre. Elle disparaît de la liste quand « Erreurs » est activé. Accepter masque le document dans la vue patient et le conserve pour le suivi.

## Critères d'acceptation
Pour une réponse 204, une seule trace MailSuppressionAccept avec Success=true, le document visé, la boîte et le membre attendus. Pour un document absent, réponse 404 et aucune trace de réussite. Même exigence pour un refus : une seule trace MailSuppressionRefuse avec Success=true.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTraceSuppressionAccepteeTests.UneSuppressionAccepteeEstTraceeEnSucces dans tests/mss.mail.api.tests/BugHunterTraceSuppressionAccepteeTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTraceSuppressionAccepteeTests.cs b/tests/mss.mail.api.tests/BugHunterTraceSuppressionAccepteeTests.cs
new file mode 100644
index 00000000..33b39869
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTraceSuppressionAccepteeTests.cs
@@ -0,0 +1,101 @@
+using System.Net;
+using System.Net.Http.Json;
+using System.Threading.Channels;
+using Asp.Versioning;
+using HealthPlatform.Dtos.Mss;
+using HealthPlatform.Host.Sdk.Services;
+using Microsoft.AspNetCore.Builder;
+using Microsoft.AspNetCore.Hosting;
+using Microsoft.AspNetCore.TestHost;
+using Microsoft.Extensions.DependencyInjection;
+using Microsoft.Extensions.Hosting;
+using mss.mail.api.Controllers.V1;
+using mss.mail.api.ErrorHandling;
+using mss.mail.api.Helpers;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterTraceSuppressionAccepteeTests
+{
+    [Fact]
+    public async Task UneSuppressionAccepteeEstTraceeEnSucces()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var document = new Guid(1, 0, 0, new byte[8]);
+        var absent = new Guid(2, 0, 0, new byte[8]);
+        var contexte = new UserContextInfo
+        {
+            Email = "dr.exemple@exemple.test",
+            MailboxId = new Guid(3, 0, 0, new byte[8]),
+            TenantId = new Guid(4, 0, 0, new byte[8]),
+            MailboxRole = MailboxRole.Member,
+            AuthenticationSubject = nameof(BugHunterTraceSuppressionAccepteeTests),
+            PersonLastName = "Exemple",
+        };
+        var journal = Channel.CreateUnbounded<MssAuditTrace>();
+        var depot = Substitute.For<IPatientRepository>();
+        depot.RecordSuppressionDecisionAsync(absent, true).Returns(false);
+        depot.RecordSuppressionDecisionAsync(document, true).Returns(true);
+        depot.GetMailLocationByDocumentIdAsync(document).Returns(("INBOX", 1u));
+
+        using var hote = new HostBuilder().ConfigureWebHost(web => web
+            .UseTestServer()
+            .ConfigureServices(services =>
+            {
+                services.AddLogging();
+                services.AddRouting();
+                services.AddMssProblemDetails();
+                services.AddExceptionHandler<GlobalExceptionHandler>();
+                services.AddControllers().AddApplicationPart(typeof(MedicalDocumentsController).Assembly);
+                services.AddApiVersioning(o => o.ApiVersionReader = new UrlSegmentApiVersionReader()).AddMvc();
+                services.AddHttpContextAccessor();
+                services.AddSingleton(contexte);
+                services.AddSingleton(depot);
+                services.AddSingleton(journal);
+                services.AddSingleton(Substitute.For<IAuditSpillStore>());
+                services.AddSingleton(Substitute.For<IResilientCacheService>());
+                services.AddScoped<ModelStateLogger>();
+                services.AddScoped<IAuditService, AuditService>();
+                services.AddScoped<IPatientService, PatientService>();
+            })
+            .Configure(app =>
+            {
+                app.UseRouting();
+                app.UseExceptionHandler();
+                app.UseEndpoints(routes => routes.MapControllers());
+            })).Build();
+        await hote.StartAsync(ct);
+        using var client = hote.GetTestClient();
+        static string Route(Guid id) => $"/api/v1/medical-documents/{id}/suppression-decision";
+        var choix = new SuppressionDecisionRequestDto { Accept = true };
+
+        Assert.NotEqual(absent, document);
+        using var refus = await client.PostAsJsonAsync(Route(absent), choix, ct);
+        Assert.Equal(HttpStatusCode.NotFound, refus.StatusCode);
+        await depot.Received(1).RecordSuppressionDecisionAsync(absent, true);
+        while (journal.Reader.TryRead(out var rejet))
+        {
+            Assert.False(rejet.Success);
+        }
+
+        using var reponse = await client.PostAsJsonAsync(Route(document), choix, ct);
+        Assert.Equal(HttpStatusCode.NoContent, reponse.StatusCode);
+        await depot.Received(1).RecordSuppressionDecisionAsync(document, true);
+        Assert.True(journal.Reader.TryRead(out var trace));
+        Assert.NotNull(trace);
+        Assert.Equal(nameof(AuditActionType.MailSuppressionAccept), trace.ActionType);
+        Assert.Equal(document.ToString(), trace.DocumentId);
+        Assert.Equal(contexte.MailboxId, trace.MailboxId);
+        Assert.False(trace.IsSystemAct);
+        Assert.Equal(contexte.PersonLastName, trace.ActorLastName);
+        Assert.Equal(nameof(MailboxRole.Member), trace.ActorRole);
+        Assert.False(journal.Reader.TryPeek(out _));
+        Assert.True(trace.Success, "La suppression acceptée avec une réponse 204 doit être tracée en succès.");
+    }
+}

```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTraceSuppressionAccepteeTests.UneSuppressionAccepteeEstTraceeEnSucces`

Avant correction, deux échecs attendus et observés sur 643dc4dfa185b58c2282d1854649a989f1653a1f. Assertion relevée « La suppression acceptée avec une réponse 204 doit être tracée en succès. ».

## Analyse technique
Le point de départ MailboxAgingThresholdsRepository.GetAsync fournit les seuils à OverdueCutoffsProvider. MailboxWorkCountersService.GetAsync appelle BiologyAckRepository.PendingReportsAsync via GetPendingWorkAsync. ActiveMedicalDocuments.Received exclut les documents dont SuppressionAccepted est vrai. En remontant à la décision du membre, le POST de MedicalDocumentsController.SuppressionDecisionAsync appelle PatientService.RecordSuppressionDecisionAsync puis AuditService.Trace. Le test utilise TestServer, MVC, ces services réels et un canal en mémoire. Le contexte de membre est fourni, IPatientRepository, le cache et le tampon de secours sont simulés. Le test s’arrête au canal. La conservation du statut découle de la lecture de AuditBackgroundService.cs:415, PostgresAuditSink.cs:210 et PostgresAuditReader.cs:243-246,313. Le filtre Angular MssAuditComponent.requestFilter (mss-audit.component.ts:79-83) demande les échecs. Ni le rattachement, ni PostgreSQL, ni l’écran ne sont exécutés. L’auteur et le rôle sont corrects dans l’essai. L’écart concerne uniquement le résultat de l’acte.

Contrat vérifié dans api-mail/src/Domain/Entities/MailDb/MssAuditTrace.cs:77-78 définit Success comme le résultat de l’acte. src/Api/Controllers/V1/MedicalDocumentsController.cs:230-263 confie la trace au service et renvoie 204 si la décision est enregistrée. src/Infrastructure/Repositories/MailDb/PatientRepository.cs:1279-1290 renvoie vrai après sauvegarde. dtos-mss/SuppressionDecisionRequestDto.cs:5-20 distingue le retrait de l’affichage et la conservation du document. Invariant — Quand l’enregistrement d’une acceptation réussit, la trace de cette décision doit indiquer un succès pour le bon document, la bonne boîte et la personne qui a agi.

## Pistes de correction
Poser `Success = true` sur la trace émise après l'enregistrement, pour les deux décisions. Ne toucher ni au type, ni à l'auteur, ni au nombre de traces.
Comparer le résultat de l’enregistrement au statut de la trace émise, puis au statut relu dans le journal de la même boîte.

## Recette après correction
Après correction, la recherche avec « Statut » sur « Tous » doit montrer une seule ligne « Suppression acceptée » à l’heure de l’essai, au nom du membre, avec le statut « Succès ». Cette ligne doit disparaître sous « ✗ Erreurs ». Une liste vide dès la première recherche ne valide pas ce contrôle. En non-régression, sur un autre document fictif signalé, lire une simple réponse de remerciement puis choisir « Refuser » sur l’original. Refaire la recherche et vérifier que le refus enregistré est une décision distincte en succès. Conserver le contrôle du document absent avec réponse 404 et aucune trace de réussite.

## Traçabilité
Finding BH-f96e2faaec8aa68c, investigation cf2b8cbe073e47acbd8e45b55184c35d, unité 056d5afe58cb312602e79946fc281f3420431222aaa04dfdd121a4549e389f69, détection 2027-01-02.
Versions {"api-mail": "643dc4dfa185b58c2282d1854649a989f1653a1f", "client-angular": "8691cb8e70d4194306d12123668d04bcb2edfdc6", "client-mobile": "3e83a07698b2807f7ba00dff07f0d183ea8edf09", "dtos-mss": "ec92661a4907d21e9f24ca3d9c73043ba55f9ef1"}. Diff et sorties des deux essais dans state/proofs/cf2b8cbe073e47acbd8e45b55184c35d.json, state/proofs/009087b938534c1398aeab44e07025f7.json, state/proofs/3902c4b24b194894ae170fe481c38890.json.

## Objectif
Le journal indique une seule acceptation réussie au nom du membre. Elle disparaît de la liste quand « Erreurs » est activé. Accepter masque le document dans la vue patient et le conserve pour le suivi.

## Definition of Done
- [x] Reprendre mss.mail.api.tests.BugHunterTraceSuppressionAccepteeTests.UneSuppressionAccepteeEstTraceeEnSucces, prouver le rouge initial et le vert après correction.
- [x] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [x] Acceptation et refus : Success=true, lu par la route du journal après écriture en PostgreSQL ; document absent : 404, aucune trace.
- [x] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [x] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [x] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter "FullyQualifiedName=mss.mail.api.tests.Controllers.V1.SuppressionDecisionTraceTests.UneSuppressionAccepteeEstTraceeEnSucces"

Sur le web, avec l’équipe de test, ouvrir comme « Membre » une boîte de structure fictive rattachée depuis « Mes boîtes », avec journal d’audit actif. Préparer en boîte de réception un message original contenant un seul document fictif, puis une réponse du même correspondant professionnel, sans document joint, reliée à l’original par In-Reply-To. Son texte demande explicitement le retrait de ce document. Sur l’original, la demande doit être en attente, sans décision antérieure.

1. Dans « Messagerie », ouvrir la réponse en boîte de réception. La lire et vérifier que le correspondant demande explicitement le retrait du document concerné. Sans demande claire, ne pas accepter.
2. Ouvrir ensuite le message original marqué « SUPPRESSION DEMANDÉE ». Choisir « Accepter » une seule fois et noter l’heure de la confirmation « Suppression validée ».
3. Dans « Journal d’audit » de la même boîte, régler « Période » pour inclure l’heure de l’essai, « Action » sur « Toutes » et « Statut » sur « Tous ». Laisser les autres filtres vides et « ✗ Erreurs » désactivé. Cliquer sur « Rechercher ».
4. À l’heure relevée, retrouver une seule ligne « Suppression acceptée ». Vérifier le nom et le rôle du membre dans « Qui » et relever le statut, « Succès » ou « Erreur ». Si la ligne manque, ne pas conclure sur son classement.
5. Conserver la période et activer « ✗ Erreurs ». Vérifier si cette même ligne reste visible.

Après correction, la recherche avec « Statut » sur « Tous » doit montrer une seule ligne « Suppression acceptée » à l’heure de l’essai, au nom du membre, avec le statut « Succès ». Cette ligne doit disparaître sous « ✗ Erreurs ». Une liste vide dès la première recherche ne valide pas ce contrôle. En non-régression, sur un autre document fictif signalé, lire une simple réponse de remerciement puis choisir « Refuser » sur l’original. Refaire la recherche et vérifier que le refus enregistré est une décision distincte en succès. Conserver le contrôle du document absent avec réponse 404 et aucune trace de réussite.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-660.md.

Empreinte BugHunter f96e2faaec8aa68c332de52e91c03dd32b4edc121c49af1d49420e55c864587b

## Mutation log

**Mutation : 83,3 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `d8688bfc` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 3 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 220 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/PatientService.cs` | 5 | 1 | 0 | 83,3 % | 0 |

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des méthodes touchées) : 1.

## Timings

*(généré par `tools/timing/report.sh --task task-660 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 37 s | — | — | — | — |
| /contre-analyse | ok | 53 s | — | — | — | élargie, mineur, occasionnel |
| /develop | ok | 23 min 59 s | 3 (2 min 05 s) | 12 (18 min 53 s) | — | api-mail 3B/12T |
| /review-code | ok | 3 min 11 s | — | 1 (56 s) | — | api-mail 0B/1T |
| /sonar | ok | 20 min 15 s | 1 (1 min 21 s) | 5 (5 min 34 s) | 2 (1 min 20 s) | api-mail 1B/5T |
| /mutation | ok | 9 min 16 s | — | — | — | mutation ×1 (3 min 40 s) |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 25 s | — | — | — | e2e ×2 (3 min 05 s) |
| /review | ok | 15 min 39 s | 1 (49 s) | 6 (3 min 38 s) | — | api-mail 1B/6T |
| **Total cycle** | | **1 h 18 min** | **5 (4 min 16 s)** | **24 (29 min 03 s)** | **2 (1 min 20 s)** | |

Autres commandes mesurées : lint ×1 (19 s)

## Branches
> **Pré-flight** : bascule de `api-mail` et `client-mobile` fix/hpf-task-657-editeur-web-garder-les-tableaux-cites (task-657 en done-) → develop @0b3ce618 et @86595f1b ;
> `client-angular` même branche → feature/nova-mss-weda-integration @9fe2542c.
- `api-mail` (pushed) : fix/hpf-task-660-bug-le-journal-classe-une-decision-de — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-660-bug-le-journal-classe-une-decision-de

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change ; Interop published : no interop change
- Cause : `PatientService.RecordSuppressionDecisionAsync` ne posait pas `Success` sur la trace (défaut `false`). Correctif : `Success = true` après l'enregistrement, pour l'acceptation et le refus. Type, auteur et nombre de traces inchangés.
- Commits :
  - api-mail : fix(audit): une décision de suppression enregistrée est tracée en succès
  - api-mail : refactor(audit): simplify pass (/simplify)
- Preuve déplacée : tests/mss.mail.api.tests/BugHunterTraceSuppressionAccepteeTests.cs → tests/mss.mail.api.tests/Controllers/V1/SuppressionDecisionTraceTests.cs (`mss.mail.api.tests.Controllers.V1.SuppressionDecisionTraceTests.UneSuppressionAccepteeEstTraceeEnSucces`)

| Comportement | Test | Rouge vu |
|---|---|---|
| Accepter et refuser : 204, une seule trace au nom du délégataire, relue en succès par `GET /audit/traces`, absente de `Success=false` | `AuditImputationIntegrationTests.ASuppressionDecisionOfTheDelegate_IsReadAsASuccess_AndLeavesTheErrorsFilter` (2 cas) | oui, sur le code d'avant : « La décision enregistrée doit être relue en succès » |
| Document inconnu : 404 `problem+json`, aucune décision ajoutée au journal | `ASuppressionDecisionOnAnUnknownDocument_Is404_AndLeavesNoDecisionInTheJournal` (2 cas) | oui, par mutation (trace émise même sans enregistrement) : 2 lignes au lieu d'une |
| Preuve BugHunter | `UneSuppressionAccepteeEstTraceeEnSucces` | oui, sur le code d'avant |
| Service : `Success` et document portés par la trace | `PatientServiceTests.RecordSuppressionDecisionAsyncWhen{Accepting,Refusing}…` | oui, sur le code d'avant |
| Prévention : toute trace dit son résultat | `EveryTraceStatesItsOutcomeScanTests` | oui, sur le code d'avant (`PatientService.cs:326`, seul site) |

- Local build / test : api-mail 0 erreur, 0 avertissement ; unitaires 8 332 verts (1 ignoré), intégration 2 109 joués, 0 échec, 19 ignorés (4 lots parallèles, 1 692 méthodes)
- Passe qualité (/simplify) : appliquée, 2 fichiers de tests (tableau littéral CA1861, ligne trop longue S103). Relue en ligne, sans sous-agents : le brief du worker les exclut.
- Serena : utilisé (1 recherche)
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14 champs lus absents de develop, antérieurs) ; client-angular aucun impact (avertissement : 13 champs, antérieurs)
- frontend-design : sans objet (aucun gabarit, style ni libellé touché)
- Aide : sans objet (aucune fiche périmée ; `journal-d-audit.md` décrit déjà « Succès » et « ✗ Erreurs »)
- E2E : aucun parcours ni client modifié, pas de nouveau scénario
- Prévention : `conventions/csharp.md`, « trace-dit-son-resultat », et la garde ci-dessus
- Limite : les décisions tracées avant le correctif restent en erreur au journal, qui ne se réécrit pas
- Green marked : api-mail
- Next step : /review task-660 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Relecteur : agent `reviewer`, indépendant. approved at : api-mail `c8e16463`
- Aucun bloquant, aucun arbitrage humain.
- Suggestions S1 à S3, sur la garde `EveryTraceStatesItsOutcomeScanTests` : appel conditionnel `?.Trace` et lambda typée non vus, limites non déclarées. Corrigées aussitôt (`d8688bfc`, test seul), à relire par la validation finale.
- Règle 1b : trois comportements, chacun avec son test d'intégration vu rouge (tableau du `## Develop log`).
- contract_impact : aucun impact (api-mcp, client-mobile, client-angular)
- Aide : sans objet
- Serena : utilisé (2 recherches)

### Passage 2 (validation finale) — APPROVED

- Relecteur : agent `reviewer`, indépendant, lancé pendant `/e2e` sur le seul diff postérieur à l'approbation. approved at : api-mail `d8688bfc`
- Aucun bloquant, aucun arbitrage, aucune suggestion. S1 à S3 corrigées.
- Build + tests : vert de /sonar réutilisé (`d8688bfc`).
- Fusion de `origin/develop` (task-657, sans conflit, aucun fichier de `src/`) : `b521fa4e`. Rejoués après la fusion : build 0 erreur, unitaires 8 332 verts (1 ignoré), 10 tests d'intégration ciblés (décision de suppression, outil e2e). Suite d'intégration complète, Sonar et e2e non rejoués après la fusion.
- DOD : tous les points vérifiés. Preuve BugHunter reprise sous son nom de comportement (`SuppressionDecisionTraceTests`) ; aucun parcours médecin modifié, donc aucun scénario à versionner ; recette manuelle laissée à l'humain.
- E2E : vert, socle sur les deux clients, parité verte.
- contract_impact : aucun impact (api-mcp, client-mobile, client-angular)
- Aide : sans objet
- Serena : utilisé (3 recherches)

## Sonar log

- Phase 1 (new code) : **aucun constat introduit par task-660** (0 sur les 5 fichiers du diff), `PatientService.cs` : 0 ligne nouvelle non couverte. new_coverage du projet = 97,6 %
- **Quality Gate ERROR, non imputable à task-660** : `new_violations` = 15, toutes de niveau INFO et toutes dans `tests/mss.mail.integration.tests/Epreuves/` (CA1861, SYSLIB1045, CA1822, CA1859, CA1869, CA1826, CA1827), fichiers entrés sur `develop` par task-645 (#485, `8abcec2d`) après la dernière analyse. Hors périmètre (règle 6), non corrigées : à reprendre par une task dédiée.
- Phase 1 — Issues fixées : 0 ; tests ajoutés : 0
- Phase 2 (legacy) : non jouée (optionnelle), dette inchangée
- Build / tests (Release) : verts sur `d8688bfc`. Sous couverture, un seul rouge : `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed` (budget de temps, ralenti par l'instrumentation, sans lien avec le diff). La suite application rejouée en entier sans couverture : 5 451 verts, 0 rouge.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | ERROR | hérité de task-645 (15 constats INFO hors diff) |
| New coverage | 97,9 % | 97,6 % | −0,3 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 27 | +18 (0 dans le diff) |
| Coverage (projet) | 97,6 % | 97,5 % | −0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log

- no angular change → /lint-angular skipped ; no mobile change → /lint-mobile skipped

## E2E log

Socle + 0 scénario créé (aucun identifiant ajouté ni monté de version).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 04 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 02 s |

- Phases : mobile — montage 131,8 s, suite 46,2 s, parité 0,4 s, démontage 1,8 s ; angular — montage partagé 132,2 s, suite 49,0 s, parité 0,6 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (api-mail `d8688bfc`)
- Quarantaines jouées : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun écran touché)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/488 — label `awaiting-human-merge`
