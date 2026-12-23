# task-595 — [BUG] Impossible d’annuler le traitement de 2 001 messages par étiquette

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **2**
**Origine**: BugHunter BH-36fa4035019f4c88 (P1)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous voulez classer quelques courriers. Par erreur, vous marquez comme traités les 2 001 messages d’une même étiquette. Vous choisissez aussitôt « Annuler ».

### Le problème

Le traitement est accepté, puis l’annulation de tout le lot est refusée.

### Le risque pour vous

Ces courriers pourraient rester hors de votre liste « À traiter ». Vous auriez alors du mal à retrouver ceux qui demandent encore une réponse.

### Le comportement attendu

Vous devez retrouver la liste initiale. Si l’annulation est impossible, vous devez être prévenu avant toute modification.

### Comment vérifier la correction

1. Demandez une boîte de test avec 2 001 courriers « À traiter » sous la même étiquette.
2. Ouvrez cette étiquette et demandez à traiter tous les messages.
3. Si le traitement est accepté, choisissez « Annuler » sans autre intervention.
4. Rechargez la liste et vérifiez que les 2 001 courriers y figurent de nouveau.

### Niveau de preuve

Dans le test, les 2 001 courriers sont restés marqués comme traités. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-36fa4035019f4c88).

## Titre
[BUG] Impossible d’annuler le traitement de 2 001 messages par étiquette

## Sévérité
MAJOR — Majeur. L’essai bloque l’annulation de tout le lot et laisse 2 001 états traités en mémoire. Sur le web et sur mobile, ces messages pourraient rester absents de la liste « À traiter » après le clic. Aucune perte de courrier démontrée.

## Fonctionnalité concernée
Messages · Traiter puis annuler une vue par étiquette (api-mail)

## Description du problème
Traiter les 2 001 messages admissibles d’une seule étiquette puis renvoyer le résultat entier à « Annuler ».

Le contrôleur accepte le traitement, puis refuse son propre résultat à l’annulation.

## Impact utilisateur et métier
Majeur. L’essai bloque l’annulation de tout le lot et laisse 2 001 états traités en mémoire. Sur le web et sur mobile, ces messages pourraient rester absents de la liste « À traiter » après le clic. Aucune perte de courrier démontrée.

## Prérequis de reproduction
Une boîte de test stable, une étiquette TEST et 2 001 messages synthétiques distincts dans la réception, tous suivis, à traiter par défaut et sans exclusion. Aucun autre geste pendant la recette.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans Messages, ouvrir l’étiquette TEST et choisir « À traiter ».
2. Vérifier le total de 2 001 et confirmer « Traiter les 2001 messages affichés ».
3. Dès que le traitement est annoncé, cliquer sur « Annuler ».
4. Recharger la vue et comparer le total et les messages à la liste initiale.

## Résultat observé
Le contrôleur accepte le traitement, puis refuse son propre résultat à l’annulation.

## Résultat attendu
Le médecin retrouve les 2 001 messages après l’annulation. Si la taille empêche ce retour, il doit être averti avant toute modification.

## Critères d'acceptation
À 2 000, le traitement et son annulation réussissent. À 2 001, aucun traitement annoncé comme réussi ne laisse un lot impossible à annuler. Un refus initial conserve la liste intacte.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..a8b88898
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,115 @@
+using Ardalis.Result;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Time.Testing;
+using mss.mail.api.Controllers.V1;
+using mss.mail.application.Exceptions;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Rules;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public sealed class BugHunterTests
+{
+    [Fact]
+    public async Task UneVueParEtiquetteTraiteeEnEntierResteAnnulable()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const int limite = BulkMailActionRequestDto.MaxItems;
+        var temoin = await TraiterPuisAnnuler(limite, ct);
+        Assert.Null(temoin.Refus);
+        Assert.Equal(0, temoin.Restants);
+
+        var essai = await TraiterPuisAnnuler(limite + 1, ct);
+        Assert.True(essai.Refus is null && essai.Restants == 0,
+            $"Après « Annuler », {essai.Restants} messages restent traités. {essai.Refus}");
+    }
+
+    private static async Task<(int Restants, string? Refus)> TraiterPuisAnnuler(int taille, CancellationToken ct)
+    {
+        const string dossier = "INBOX";
+        var uids = Enumerable.Range(1, taille).Select(i => (uint)i).Reverse().ToArray();
+        var cles = uids.ToDictionary(i => $"message-test-{i}", i => new MailKeyDto { FolderPath = dossier, Uid = i });
+        var etats = new Dictionary<string, MailHandlingState>();
+        var depot = Substitute.For<IMailHandlingRepository>();
+        depot.GetTagViewUidsAsync(Arg.Any<IReadOnlyCollection<string>>(), TagViewFilterType.ToHandle, false, ct)
+            .Returns((IReadOnlyList<uint>?)uids);
+        depot.GetTargetsAsync(dossier, Arg.Any<IReadOnlyCollection<uint>>(), ct)
+            .Returns(c => (IReadOnlyList<HandlingTarget>)c.Arg<IReadOnlyCollection<uint>>()
+                .Select(i => new HandlingTarget(dossier, i, $"message-test-{i}", null, false)).ToList());
+        depot.GetKeysByMessageIdsAsync(Arg.Any<IReadOnlyCollection<string>>(), ct)
+            .Returns(c => (IReadOnlyList<MailKeyDto>)c.Arg<IReadOnlyCollection<string>>().Select(id => cles[id]).ToList());
+        depot.GetViewsAsync(Arg.Any<IReadOnlyCollection<MailKeyDto>>(), ct)
+            .Returns(c => (IReadOnlyDictionary<MailKeyDto, MailHandlingView>)c.Arg<IReadOnlyCollection<MailKeyDto>>()
+                .ToDictionary(k => k, k =>
+                {
+                    var etat = etats.GetValueOrDefault($"message-test-{k.Uid}");
+                    var faits = new MailHandlingFacts(false, false, etat?.State, true, false);
+                    return new MailHandlingView(MailHandlingRule.IsToHandle(faits), etat);
+                }));
+        depot.SetStateAsync(Arg.Any<IReadOnlyCollection<string>>(), Arg.Any<MailHandlingStateKind>(),
+            Arg.Any<MailHandlingGesture?>(), Arg.Any<HandlingActor>(), Arg.Any<DateTime>(), ct)
+            .Returns(c =>
+            {
+                foreach (var id in c.Arg<IReadOnlyCollection<string>>())
+                {
+                    etats[id] = new MailHandlingState { MessageId = id, State = c.Arg<MailHandlingStateKind>() };
+                }
+                return Task.CompletedTask;
+            });
+        depot.ClearHandledAsync(Arg.Any<IReadOnlyCollection<string>>(), ct)
+            .Returns(c =>
+            {
+                foreach (var id in c.Arg<IReadOnlyCollection<string>>())
+                {
+                    if (etats[id].State == MailHandlingStateKind.Handled) etats.Remove(id);
+                }
+                return Task.CompletedTask;
+            });
+        var lecture = Substitute.For<IEmailFlagService>();
+        lecture.UpdateEmailsReadStatusAsync(dossier, Arg.Any<List<uint>>(), ct).Returns(Result<int>.Success(taille));
+        var service = new MailHandlingService(depot, Substitute.For<IMailAssignmentRepository>(), lecture,
+            Substitute.For<IAuditService>(), new UserContextInfo(), new FakeTimeProvider(), NullLogger<MailHandlingService>.Instance);
+        var controleur = new MailHandlingController(service, depot, NullLogger<MailHandlingController>.Instance,
+            Substitute.For<IOverdueCutoffsProvider>());
+
+        Assert.Equal(taille, cles.Count);
+        Assert.Empty(etats);
+        ActionResult<MailHandlingBulkResultDto> reponse;
+        try
+        {
+            reponse = await controleur.MarkTagViewHandledAsync(["TEST"], "to-handle", false, ct);
+        }
+        catch (ValidationException) when (taille > BulkMailActionRequestDto.MaxItems)
+        {
+            // Un refus avant toute écriture préserve également la liste initiale.
+            Assert.Empty(etats);
+            return (0, null);
+        }
+        var succes = Assert.IsType<OkObjectResult>(reponse.Result);
+        var lot = Assert.IsType<MailHandlingBulkResultDto>(succes.Value);
+        Assert.Equal(taille, lot.Handled.Count);
+        Assert.True(cles.Values.ToHashSet().SetEquals(lot.Handled));
+        Assert.Empty(lot.PutBack);
+        Assert.Empty(lot.ExcludedBiology);
+        Assert.Equal(taille, etats.Count);
+        Assert.True(etats.Values.All(e => e.State == MailHandlingStateKind.Handled));
+
+        try
+        {
+            var retour = await controleur.UndoHandledAsync(lot, ct);
+            Assert.IsType<OkResult>(retour);
+            return (etats.Count, null);
+        }
+        catch (ValidationException refus)
+        {
+            return (etats.Count, refus.Message);
+        }
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable`

Avant correction, deux échecs attendus et observés sur 1544221797a4f1dab4c92f4785e7c77ae0ec4a4f. Assertion relevée « Après « Annuler », 2001 messages restent traités. Au plus 2000 messages par annulation. ».

## Analyse technique
MailHandlingRepository.GetTagViewUidsAsync (src/Infrastructure/Repositories/MailDb/MailHandlingRepository.cs:358-378) collecte tous les UID admissibles. MailHandlingService (src/Application/Services/Implementation/MailHandlingService.cs:152-155,256-261,276-284,430) prépare HandlingPlan sans extension au fil, écrit les états et rend toutes les clés. MailHandlingController.UndoHandledAsync (src/Api/Controllers/V1/MailHandlingController.cs:96-101) refuse le lot avant restauration. Le test appelle directement les deux actions avec le vrai service et la règle métier, un dépôt en mémoire et des doublures pour les dépendances externes. La sélection SQL, le transport HTTP et les écrans sont déduits du code. Il n’y a ni rejeu ni geste d’un collègue dans ce cas.

Contrat vérifié dans dtos-mss/MailHandlingBulkResultDto.cs:5-14 et api-mail/src/Application/Services/Interfaces/IMailHandlingService.cs:67-82. Borne de la demande d’annulation dans api-mail/src/Api/Controllers/V1/MailHandlingController.cs:86-101 et dtos-mss/BulkMailActionRequestDto.cs:14-15. Invariant — Si le traitement de la vue réussit, le médecin doit pouvoir annuler ce geste avec le résultat reçu et retrouver les états antérieurs en l’absence de changement concurrent.

## Pistes de correction
Vérifier la taille du lot effectivement traitable avant l’écriture et conserver la borne de l’annulation. En cas de dépassement, indiquer comment réduire la sélection.

## Recette après correction
1. Refaire la recette à 2 000 puis à 2 001 et vérifier les clés après rechargement. 2. Si le lot est refusé, vérifier qu’aucun état n’a changé. 3. Pour un lot accepté, vérifier qu’« Annuler » rétablit aussi un message précédemment remis à traiter et laisse intact un message déjà traité. 4. Conserver le refus d’une demande d’annulation isolée dépassant la borne.

## Traçabilité
Finding BH-36fa4035019f4c88, investigation 96ffb86d32744a62aa7354c81070f30b, unité 0d1031de954e2a14a6630a185df3fc827a56475dc2dbb3c1d0cb9bce6e3d69d2, détection 2026-12-23.
Versions {"api-mail": "1544221797a4f1dab4c92f4785e7c77ae0ec4a4f", "api-mcp": "16e2264690ca4124ac560a909f09f764f8e33747", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/96ffb86d32744a62aa7354c81070f30b.json.

## Objectif
Le médecin retrouve les 2 001 messages après l’annulation. Si la taille empêche ce retour, il doit être averti avant toute modification.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.api.tests.BugHunterTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable'

Une boîte de test stable, une étiquette TEST et 2 001 messages synthétiques distincts dans la réception, tous suivis, à traiter par défaut et sans exclusion. Aucun autre geste pendant la recette.

1. Dans Messages, ouvrir l’étiquette TEST et choisir « À traiter ».
2. Vérifier le total de 2 001 et confirmer « Traiter les 2001 messages affichés ».
3. Dès que le traitement est annoncé, cliquer sur « Annuler ».
4. Recharger la vue et comparer le total et les messages à la liste initiale.

1. Refaire la recette à 2 000 puis à 2 001 et vérifier les clés après rechargement. 2. Si le lot est refusé, vérifier qu’aucun état n’a changé. 3. Pour un lot accepté, vérifier qu’« Annuler » rétablit aussi un message précédemment remis à traiter et laisse intact un message déjà traité. 4. Conserver le refus d’une demande d’annulation isolée dépassant la borne.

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
- **MSSanté** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit
- **Sécurité / confidentialité** : inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-595.md.

Empreinte BugHunter 36fa4035019f4c8812c234747a272406a8e06654b02c4a2c3f02f36ab93c4025

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-584-bug-apres-une-panne-un-message-remis-en (task-584 en archived-) → develop @a0d42a62.

- `api-mail` (pushed) : fix/hpf-task-595-bug-impossible-d-annuler-le-traitement — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-595-bug-impossible-d-annuler-le-traitement

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Serena : non utilisé (serveur encore en connexion au démarrage), repli git grep
- Commits :
  - api-mail : 2858e592 fix(mail-handling): refuse a handling batch an undo could not take back — task-595
- Correctif : `MailHandlingService.HandleWithThreadAsync` calcule ce que le geste rendra à « Annuler » (messages désignés
  et précédents du fil), puis refuse en 400 (`ValidationException`, problem+json) **avant toute écriture** au-delà de
  `BulkMailActionRequestDto.MaxItems`, avec un message qui dit comment réduire la sélection. La borne d'« Annuler » est
  conservée. Le garde couvre la vue par étiquette, le lot (avec ou sans fil) et le bouton « Traité » avec son fil.
- Preuve déplacée : tests/mss.mail.api.tests/BugHunterTests.cs → tests/mss.mail.api.tests/Controllers/V1/MailHandlingTagViewUndoTests.cs
  (mss.mail.api.tests.Controllers.V1.MailHandlingTagViewUndoTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable). Rouge
  sur develop (« Après « Annuler », 2001 messages restent traités. Au plus 2000 messages par annulation. »), vert après.
- Tests unitaires (`MailHandlingServiceTests`, 4 ajoutés) : refus à 2 001 sans écriture ni trace, 2 000 accepté, compte
  rendu écarté non compté, précédents du fil qui font dépasser la borne refusés. Rouges avant correctif : les deux refus.
  Mutation `>` → `>=` : rouges `…AsManyMessagesAsAnUndoAccepts_HandlesThemAll` et `…AnExcludedReportDoesNotCount…`.
- Test d'intégration (règle 1b) : `FolderOperationsEndToEndTests.HandlingATagViewBeyondTheUndoBound_IsRefusedBeforeAnyWrite_AndAtTheBoundItIsHandledThenUndone`
  — vraie pile HTTP, vrai service, vrai dépôt, base PostgreSQL de la boîte, 2 001 messages synthétiques semés en base.
  `PUT tags/emails/status/handled` à 2 001 : 400 problem+json, détail lu, aucun état écrit, compteurs inchangés ; à
  2 000 : 200, 2 000 états, puis `PUT emails/status/handled/undo` du résultat entier : 200, aucun état, compteurs
  d'avant. Prémisse affirmée (les messages semés sont à traiter). Mutation (appel `EnsureUndoable` retiré) : rouge sur
  l'assertion 400 (ligne 39), garde restauré par édition inverse.
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissement : 14 champs lus absents, lecture
  tolérante) ; client-angular aucun impact (avertissement : 13 champs lus absents, lecture tolérante).
- Clients (constat, hors périmètre) : sur refus, mobile et Angular affichent leur avis générique d'échec du traitement
  sans le détail du serveur ; aucun état n'est modifié, le médecin est donc averti avant toute modification.
- Local build / test : ✓ api-mail — build 0 erreur ; suite complète 9 424 réussis, 0 échec (domain 389, infrastructure
  765, api 1 538, application 5 013 + 1 ignoré, intégration 1 710 + 18 ignorés, 35 min 21 s)
- Passe qualité (/simplify) :
  - No change : api-mail (relu sous les quatre angles par l'agent lui-même, sans sous-agent : rien à appliquer)
  - Skipped (contract/excluded) : dtos-mss, interop-cda, devops, psc-proxy-*
- Contrôles mécaniques §Q 2b : aucun résultat
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Prévention : `conventions/csharp.md`, entrée `resultat-rendu-reaccepte`
- DOD self-check : 5/5 — preuve rouge puis verte ; branches couvertes, build et suite verts ; intégration succès et
  échec rouge puis vert ; aucun parcours médecin modifié (pas de scénario e2e) ; prévention consignée
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-595 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail 2858e592
- Relecteur : agent `reviewer` (indépendant). Serena : utilisé (4 recherches), complété par git grep.
- 4a bis : aucun fichier ni classe au nom générique (preuve dans `Controllers/V1/MailHandlingTagViewUndoTests.cs`).
- 4c contract_impact : api-mcp aucun impact ; client-mobile aucun impact (avertissement lecture tolérante, 14 champs) ;
  client-angular aucun impact (avertissement lecture tolérante, 13 champs).
- 4b (clause DOD) : aucun parcours médecin modifié, pas de scénario au catalogue.
- Règle 1b :

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Vue par étiquette à 2 001 : 400 problem+json, détail lu, rien d'écrit | `FolderOperationsEndToEndTests.HandlingATagViewBeyondTheUndoBound_IsRefusedBeforeAnyWrite_AndAtTheBoundItIsHandledThenUndone` | mutation : appel `EnsureUndoable` retiré → rouge sur l'assertion 400 |
| Vue à 2 000 : traitée puis annulée en entier | même test | témoin (vert avant comme après) |
| Lot `thread=true` / « Traité » dont les précédents du fil dépassent la borne | unitaire seulement (même garde, même liste) | unitaire rouge avant correctif |

- Fichiers : `MailHandlingService.cs` ✅ ; `MailHandlingController.cs` ✅ (borne d'« Annuler » conservée) ;
  `MailHandlingServiceTests.cs` ✅ ; `MailHandlingTagViewUndoTests.cs` ✅ ; `FolderOperationsEndToEndTests.HandlingUndoBound.cs` ✅.
- Suggestions (non bloquantes) :
  - le `## Manual Test Plan` (section du PO) cite encore `mss.mail.api.tests.BugHunterTests.…` : la PR donne le nom
    complet actuel, `mss.mail.api.tests.Controllers.V1.MailHandlingTagViewUndoTests.UneVueParEtiquetteTraiteeEnEntierResteAnnulable` ;
  - aucun test d'intégration `thread=true` n'affirme le comptage des précédents du fil ;
  - sur une très grande vue, le refus arrive après la lecture des cibles et des états (coût déjà présent avant).

#### Arbitrage humain

- Sur refus, mobile et Angular affichent leur avis générique d'échec, sans le détail « Réduisez la sélection… ». Rien
  n'est modifié, donc le médecin est averti avant toute modification. Afficher le détail du serveur, ou désactiver
  « Traiter les N messages affichés » au-delà de 2 000, est un choix produit hors du périmètre api-mail de la task.
  Recommandation de la forge : une task client qui affiche le `detail` du problem+json sur ce refus.

### Passage 2 (validation finale) — APPROVED

- Diff relu : api-mail 2858e592..8e1901f0 (test d'intégration seul : vidange des traces de sa boîte dans le canal d'audit partagé).
- Relecteur : agent `reviewer`. Serena : utilisé (1 recherche), complété par git grep.
- Build + tests : vert de /sonar réutilisé (8e1901f0). Synchronisation : `origin/develop` fusionné (0de9556a, task-594), sans conflit → 3ee64619.
- 4a : inchangé depuis le passage 1. 4b : `## E2E log` vert, socle + 0 scénario créé (catalogue inchangé). 4c : aucun impact pour les trois consommateurs.
- Suggestions (non bloquantes) : dans le `finally`, un `Assert` sur `TryWrite` pourrait masquer l'échec du corps (inatteignable en collection série) ; la boucle reprend `TakeTraces` avec un autre critère (factorisable par prédicat).

## Sonar log

- Serveur 26.12.0 (`sonar.token`), projet `healthplatform-api-mail`, analyse de la branche à 2858e592 : build Release,
  cinq passes de tests avec couverture OpenCover, analyse publiée (traitement serveur SUCCESS).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 %, 0 issue new-code, 0 hotspot à revoir.
- Phase 1 — Issues fixées : 0. Tests ajoutés : 0.
- Phase 2 (legacy) : non jouée (best-effort, optionnelle). Une itération coûte une suite instrumentée complète, environ
  40 min, et la task ne touche pas la dette existante.
- Passe OpenCover : 3 rouges dans `FolderOperationsEndToEndTests` (`FolderAction_MirrorFailureAfterStore_StillAuditsTheActualSuccess`,
  `ADocumentBroughtBackFromArchive_WithACopyElsewhere_IsNotGuessed_AndItsActIsKept`,
  `WhenTheDocumentIdentityPointsToTwoDocuments_NothingIsRelinked_AndTheResultIsStillToAcknowledge`), verts isolés,
  reproduits en rejouant la classe en Release. Cause : le nouveau test de task-595 écrivait environ 4 000 traces dans
  le canal d'audit borné (1 000) que la classe partage, et les traces des tests suivants partaient au débordement.
  Correctif du test : 8e1901f0 (`finally` qui retire du canal les traces de sa boîte). Classe en Release : 182 verts,
  0 échec. Prévention : `conventions/csharp.md`, entrée `canal-d-audit-partage-sature`.
- Build / tests : ✓ green sur 8e1901f0, suite complète 9 424 réussis, 0 échec (vert marqué par /sonar).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 100 % | = |
| New bugs / vulnérabilités / smells | 0 / 0 / 0 | 0 / 0 / 0 | = |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | = |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 23,9 %** (partiel : borne de durée atteinte) — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `8e1901f0` (base `origin/develop`)
- Projets de tests : `mss.mail.api.tests`, `mss.mail.application.tests` (tests d'intégration hors périmètre)
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1202 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailHandlingController.cs` | 11 | 5 | 30 | 23,9 % | 0 |
| `src/Api/DependencyInjection.cs` | 0 | 0 | 0 | — | 0 |

Non mutés (borne de durée) : `src/Application/Services/Implementation/MailHandlingService.cs`.

Aucun survivant sur les lignes modifiées.

Autres survivants (reste des fichiers modifiés) : 35.

> Anomalie d'outillage (relevée par /mutation) : `src/Api/DependencyInjection.cs` figure dans la table alors que la task ne le modifie pas (absent de `git diff origin/develop...HEAD` comme de `git diff origin/develop HEAD` dans le clone). Cause non identifiée, à examiner dans `Tools/mutation/`. Le fichier du correctif, `MailHandlingService.cs`, n'a pas été muté (borne de durée).

## E2E log

Socle + 0 scénarios créés — aucun scénario ajouté ni monté de version (aucun parcours médecin modifié).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | suite 43 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | suite 61 s |

- Phases (voies jouées, `{voie}-lane.json`) : mobile — montage 101 s (build 19, reset 1, apphost 36, seed 44), suite
  43 s, parité 1 s, démontage 2 s ; angular — attente du backend 102 s, suite 61 s, parité 1 s
- Périmètre : `socle` ; api-mail à 8e1901f0, client-mobile `develop` @cf4ec4d, client-angular
  `feature/nova-mss-weda-integration` @9ebb7631 (rattrapés en avance rapide)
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

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/439 — label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-595 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 49 s | — | — | — | — |
| /develop | ok | 58 min 47 s | 2 (1 min 19 s) | 7 (41 min 29 s) | — | api-mail 2B/7T |
| /review-code | ok | 2 min 42 s | — | — | — | — |
| /sonar | ok | 1 h 45 min | 3 (2 min 34 s) | 8 (1 h 37 min) | 2 (1 min 14 s) | 1 itération(s), api-mail 3B/8T |
| /mutation | ok | 20 min 15 s | — | — | — | mutation ×1 (20 min 02 s), partiel |
| /lint-angular | skipped | 0.2 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 17 s | — | — | — | e2e ×2 (2 min 48 s) |
| /review | ok | 2 min 13 s | — | — | — | — |
| **Total cycle** | | **3 h 13 min** | **5 (3 min 54 s)** | **15 (2 h 18 min)** | **2 (1 min 14 s)** | |

## Merged
- Date : 2026-12-23 (`/merge task-595 --i-tested`, humain)
- `api-mail` : PR #439 squash-mergée → `a4014aa312577a33d07ab3ee46055e9e8b62c3ef` ; branche `fix/hpf-task-595-bug-impossible-d-annuler-le-traitement` supprimée (distante)
- CI `develop` : ✓ https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51450918389
- Nuit e2e : nuit du 2026-12-23 verte
