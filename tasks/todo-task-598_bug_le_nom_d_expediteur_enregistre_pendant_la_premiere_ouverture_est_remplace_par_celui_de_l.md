# task-598 — [BUG] Le nom d’expéditeur enregistré pendant la première ouverture est remplacé par celui de l’annuaire

**Repos**: api-mail
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-1bc5e1bd7ee73f13 (P2)
**Contre-analyse**: registre — 2026-12-23 (mineur, rare)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous ouvrez pour la première fois la boîte partagée du cabinet. Dans une seconde fenêtre, vous enregistrez le nom du cabinet comme nom d’expéditeur.

### Le problème

À la fin de la première ouverture, le nom de l’annuaire peut remplacer celui que vous venez d’enregistrer.

### Le risque pour vous

Votre prochain courrier pourrait porter un nom différent de celui que vos correspondants connaissent.

### Le comportement attendu

Le nom que vous avez choisi doit rester enregistré, même si la première ouverture se termine plus tard.

### Comment vérifier la correction

1. Faites ralentir la première ouverture d’une boîte de test sans nom d’expéditeur.
2. Dans une autre fenêtre, ouvrez « Paramètres » puis « Identité de l’expéditeur ».
3. Choisissez « Organisationnelle » et enregistrez un nom distinct de celui de l’annuaire.
4. Une fois la première ouverture terminée, revenez au réglage. Vérifiez que votre choix est conservé.

### Niveau de preuve

Le nom enregistré a changé en test. Aucun courrier n’a été envoyé. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-1bc5e1bd7ee73f13).

## Contre-analyse (2026-12-23)

Relecture du code sur `origin/develop` d'api-mail (a0d42a62) : le défaut de code est réel et inchangé depuis le SHA de la preuve.

- **Q1 — Déclencheur.** Le préremplissage tourne dans le middleware, à la première requête de la personne sur la boîte (`UserContextEnricherMiddleware.cs:499-502`), une fois par rattachement (réservation `TryClaimPrefillAsync`). La fenêtre dangereuse va de la lecture de l'identité (`MailboxPrefillService.cs:188`) à son écriture (`:194`) : une lecture de réglage puis cinq requêtes au registre (`MailboxSenderIdentityService.cs:66-74`, deux fois), soit quelques dizaines de millisecondes. L'appel à l'annuaire, seul appel lent, a lieu **avant** cette fenêtre (`ProfileAsync`). La même personne ne peut pas y enregistrer son nom depuis une seconde fenêtre : chacune de ses requêtes passe d'abord par le même middleware, et l'écran Paramètres n'est affiché qu'après la première ouverture. Il faut donc **une autre personne** rattachée à la même boîte organisationnelle, qui enregistre l'identité dans ces quelques millisecondes, alors que l'identité de la boîte est **encore vide** (aucun préremplissage précédent n'a trouvé de structure, et personne ne l'a saisie) et que le profil de la nouvelle personne porte une structure. Aucun comptage fait (pas de base de dev peuplée sur la VM) : raisonnement sur le code. Fréquence : **rare** (course de quelques millisecondes entre deux personnes, sur un état initial lui-même rare).
- **Q2 — Effet à l'écran.** L'écran Paramètres affiche le nom enregistré (`Client/Mobile/src/app/settings/settings.page.ts:64-66,196`, `Client/Angular/front/libs/mss/src/features/settings/mss-settings.component.html`) ; au rechargement suivant, il montre le nom de la structure publié par l'annuaire. Le prochain envoi porte ce nom dans le `From` (`SmtpService.cs:396-404`). L'adresse ne change pas, et le nom affiché reste celui de la structure dans l'annuaire, pas un nom étranger. La personne peut le ressaisir.
- **Q3 — Voisins.** Même motif « lire vide puis écrire » pour la signature (`PrefillSignatureAsync`, `:207-216`) : mais la signature appartient à la personne, et une autre personne ne peut pas en créer pour elle ; la même personne ne peut pas y écrire pendant sa première requête. Pas d'autre site de même cause.
- **Q4 — Chemin sensible.** Le correctif (écriture conditionnelle « seulement si vide » dans `UserSettingsRepository`) touche une donnée de la boîte partagée et sa trace `SenderIdentityChanged` (règle 14) : la trace ne doit être écrite que si l'écriture a eu lieu.
- **Q5 — Test fourni.** Il double le registre, EF Core est en mémoire, il ne traverse ni HTTP ni PostgreSQL : c'est une preuve, pas le test de non-régression. Un correctif devrait prouver l'écriture conditionnelle sur le vrai PostgreSQL (règle 1b).

**Gravité** : mineur (confirmé, réglage réécrit avec le nom annuaire de la structure, ressaisissable). **Fréquence** : rare. **Issue de la matrice** : registre. **Verdict** : registre.

## Titre
[BUG] Le nom d’expéditeur enregistré pendant la première ouverture est remplacé par celui de l’annuaire

## Sévérité
MINOR — Mineur. Le réglage enregistré est écrasé et peut être saisi à nouveau. Un prochain envoi pourrait afficher le nom de l’annuaire. Aucun envoi ni changement d’adresse n’a été observé.

## Fonctionnalité concernée
Envoi depuis une boîte organisationnelle partagée, identité de l’expéditeur (api-mail)

## Description du problème
Un membre enregistre le nom de la boîte après la lecture d’une identité vide par le préremplissage et avant son écriture.

La relecture du nom donne « Nom choisi » juste après la sauvegarde puis « Nom annuaire » à la fin de la première ouverture.

## Impact utilisateur et métier
Mineur. Le réglage enregistré est écrasé et peut être saisi à nouveau. Un prochain envoi pourrait afficher le nom de l’annuaire. Aucun envoi ni changement d’adresse n’a été observé.

## Prérequis de reproduction
Sur un banc isolé, préparer la boîte organisationnelle dr.exemple@exemple.test sans titulaire, avec une identité vide, un membre autorisé et un premier préremplissage à faire. La structure du profil vaut « Nom annuaire ». Prévoir deux fenêtres et un registre simulé dont une réponse peut être suspendue.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Ouvrir la boîte dans la première fenêtre et suspendre la réponse de HasActiveHolderAsync après la lecture de l’identité vide par le préremplissage.
2. Dans la seconde fenêtre, ouvrir Paramètres > Identité de l’expéditeur, choisir Organisationnelle et saisir « Nom choisi » dans Organisation.
3. Attendre la sauvegarde et vérifier que le PUT renvoie « Nom choisi ».
4. Libérer la première réponse, attendre la fin de l’ouverture puis rouvrir les paramètres et relire le nom.
5. Pour le témoin, refaire la lecture avec le nom déjà enregistré avant le démarrage du préremplissage.

## Résultat observé
La relecture du nom donne « Nom choisi » juste après la sauvegarde puis « Nom annuaire » à la fin de la première ouverture.

## Résultat attendu
La boîte conserve « Nom choisi » dans les deux séquences.

## Critères d'acceptation
Le contrôle commence avec une identité vide et modifiable. La sauvegarde réussit et la lecture immédiate donne « Nom choisi ». Après préremplissage, toute valeur différente à la lecture sans cache constitue un échec.

## Preuve automatisée
Test mss.mail.infrastructure.tests.BugHunterIdentiteExpediteurTests.LePreremplissageConserveLeNomEnregistrePendantLaPremiereOuverture dans tests/mss.mail.infrastructure.tests/BugHunterIdentiteExpediteurTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.infrastructure.tests/BugHunterIdentiteExpediteurTests.cs b/tests/mss.mail.infrastructure.tests/BugHunterIdentiteExpediteurTests.cs
new file mode 100644
index 00000000..53f8151e
--- /dev/null
+++ b/tests/mss.mail.infrastructure.tests/BugHunterIdentiteExpediteurTests.cs
@@ -0,0 +1,96 @@
+using HealthPlatform.Dtos.Mss;
+using Microsoft.Extensions.Logging.Abstractions;
+using Microsoft.Extensions.Options;
+using mss.mail.application.Options;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Repository;
+using mss.mail.application.Services.Repository.TenantDb;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using mss.mail.infrastructure.tests.Helpers;
+using mss.mail.Infrastructure.Repositories.MailDb;
+using NSubstitute;
+
+namespace mss.mail.infrastructure.tests;
+
+public sealed class BugHunterIdentiteExpediteurTests
+{
+    private const string Choix = "Nom choisi";
+
+    [Fact]
+    public async Task LePreremplissageConserveLeNomEnregistrePendantLaPremiereOuverture()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        var avant = await RelireApresOuvertureAsync(false, ct);
+        Assert.Equal(Choix, avant);
+
+        var pendant = await RelireApresOuvertureAsync(true, ct);
+        Assert.Equal(Choix, pendant);
+    }
+
+    private static async Task<string?> RelireApresOuvertureAsync(bool simultane, CancellationToken ct)
+    {
+        const string adresse = "dr.exemple@exemple.test";
+        var baseTest = Guid.NewGuid().ToString("N");
+        var contexte = new UserContextInfo { Email = adresse, MailboxRole = MailboxRole.Member };
+        var date = DateTimeOffset.UnixEpoch;
+        var compte = new RegistryAccount(Guid.NewGuid(), contexte.AuthenticationSubject, null, null, null, null, date);
+        var membre = new RegistryTenant(Guid.NewGuid(), compte.Id, adresse, baseTest, true,
+            TenantState.Active, null, null, date, null, null)
+        {
+            Role = MailboxRole.Member,
+            AddressType = MailboxAddressType.Organizational,
+            ProfileFetchedAt = date,
+            Practitioner = new DirectoryPractitioner(null, null, null, null, null, "Nom annuaire", null)
+        };
+        var rattachement = new MailboxAttachment(membre, new MailboxCompatibility.Verdict(true, true, MailboxIncompatibility.None));
+        var registre = Substitute.For<ITenantRegistryClient>();
+        registre.GetAccountAsync(contexte.AuthenticationSubject, cancellationToken: ct).Returns(compte);
+        registre.GetMailboxAsync(compte.Id, adresse, null, cancellationToken: ct).Returns(rattachement);
+        registre.TryClaimPrefillAsync(membre.Id, Arg.Any<DateTimeOffset>(), null, ct).Returns(true);
+        var signatures = Substitute.For<IMailSignatureRepository>();
+        signatures.GetAllAsync(ct).Returns(new List<MailSignature> { new() });
+
+        UserSettingsRepository Ouvrir() => new(TestDbContextFactory.Create(baseTest), contexte,
+            NullLogger<UserSettingsRepository>.Instance, Options.Create(new MailOptions()), new FakeCacheService());
+
+        using var depotReglages = Ouvrir();
+        using var depotOuverture = Ouvrir();
+        var reglages = new MailboxSenderIdentityService(depotReglages, registre, contexte);
+        var automatique = new MailboxSenderIdentityService(depotOuverture, registre, contexte);
+        var service = new MailboxPrefillService(registre, Substitute.For<IAnnuaireSanteService>(),
+            automatique, signatures, Substitute.For<IAuditService>(), contexte, TimeProvider.System,
+            NullLogger<MailboxPrefillService>.Instance);
+
+        registre.HasActiveHolderAsync(adresse, cancellationToken: ct).Returns(false);
+        var initial = await reglages.GetAsync(ct);
+        Assert.True(initial.CanEdit);
+        Assert.Null(initial.Identity);
+
+        // Seule la réponse du registre à la première ouverture est différée, après lecture du nom.
+        var reprise = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
+        Task? ouverture = null;
+        if (simultane)
+        {
+            registre.HasActiveHolderAsync(adresse, cancellationToken: ct).Returns(reprise.Task, Task.FromResult(false));
+            ouverture = service.PrefillIfNeededAsync(membre, ct);
+            Assert.False(ouverture.IsCompleted);
+        }
+
+        var choix = new SenderIdentityDto { MailboxType = MailboxType.Organizational, Organization = Choix };
+        var issue = await reglages.SaveAsync(choix, ct);
+        Assert.Equal(SenderIdentityWriteOutcome.Saved, issue);
+        var confirme = await reglages.GetAsync(ct);
+        Assert.Equal(Choix, confirme.Identity?.BuildDisplayName());
+
+        reprise.SetResult(false);
+        await (ouverture ?? service.PrefillIfNeededAsync(membre, ct));
+
+        // Nouvelle lecture de la boîte avec un contexte EF et un cache vierges.
+        using var lecture = Ouvrir();
+        var finale = await lecture.GetMailboxSenderIdentityAsync(ct);
+        Assert.NotNull(finale);
+        return finale.BuildDisplayName();
+    }
+}
```

`dotnet test tests/mss.mail.infrastructure.tests --filter FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterIdentiteExpediteurTests.LePreremplissageConserveLeNomEnregistrePendantLaPremiereOuverture`

Avant correction, deux échecs attendus et observés sur ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f. Assertion relevée « Assert.Equal() Failure: Strings differ
               ↓ (pos 4)
Expected: "Nom choisi"
Actual:   "Nom annuaire"
               ↑ (pos 4) ».

## Analyse technique
Le middleware appelle PrefillIfNeededAsync pour le rattachement. La réservation dans PostgresTenantRegistryClient.cs:887-898 protège uniquement le préremplissage. MailboxSenderIdentityController.cs:53-62 appelle SaveAsync puis GetAsync. Dans MailboxSenderIdentityService.cs:42-47, le contrôle du droit intervient après la lecture. Le test diffère cette réponse, exécute la sauvegarde manuelle et la relecture, puis libère le registre. MailboxPrefillService.cs:192-201 utilise encore le premier résultat et UserSettingsRepository.cs:191-214 remplace la valeur. Les deux services et le dépôt sont réels, EF Core est en mémoire, les caches sont distincts et le registre, les signatures, l’annuaire et l’audit sont simulés. Le test ne traverse ni HTTP ni PostgreSQL. L’effet éventuel sur le From découle de SmtpService.cs:365-366,386-387 et reste à vérifier. La correction orthographique ne déclenche pas le défaut.

Contrat vérifié dans api-mail/src/Application/Services/Mailboxes/MailboxPrefillService.cs:40-41 (garantie de non-écrasement) et api-mail/tests/mss.mail.application.tests/Services/Mailboxes/MailboxPrefillServiceTests.cs:115-127 (AnIdentityAlreadyFilled_IsNeverOverwritten). Invariant — Le préremplissage ne peut renseigner que l’identité encore vide au moment de l’écriture. Toute saisie enregistrée doit rester prioritaire.

## Pistes de correction
Réserver au préremplissage une écriture conditionnelle atomique qui conserve toute identité déjà présente. Maintenir la modification explicite par un membre autorisé.

## Recette après correction
1. La saisie effectuée pendant l’ouverture reste « Nom choisi » après relecture sans cache. 2. La même saisie faite avant l’ouverture reste intacte. 3. Sans aucune saisie, une identité vide reçoit « Nom annuaire ». 4. Une modification manuelle ultérieure par un membre autorisé reste possible et persiste.

## Traçabilité
Finding BH-1bc5e1bd7ee73f13, investigation a5744be32e204592abd53e4d33ea78ae, unité 048d526a009d7c67c96570d8253fe3bc116506954ba84b4cadf3187c52ab1a17, détection 2026-12-23.
Versions {"api-mail": "ef4419c7f4bcfcc8d7b3adad7f10d4d7d1d0652f", "client-angular": "9c4a59cf3737bee26edcfc3a4a60f841a3842c78", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/a5744be32e204592abd53e4d33ea78ae.json.

## Objectif
La boîte conserve « Nom choisi » dans les deux séquences.

## Definition of Done
- [ ] Reprendre mss.mail.infrastructure.tests.BugHunterIdentiteExpediteurTests.LePreremplissageConserveLeNomEnregistrePendantLaPremiereOuverture, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.infrastructure.tests --no-restore && dotnet test tests/mss.mail.infrastructure.tests --no-restore --no-build --filter 'FullyQualifiedName=mss.mail.infrastructure.tests.BugHunterIdentiteExpediteurTests.LePreremplissageConserveLeNomEnregistrePendantLaPremiereOuverture'

Sur un banc isolé, préparer la boîte organisationnelle dr.exemple@exemple.test sans titulaire, avec une identité vide, un membre autorisé et un premier préremplissage à faire. La structure du profil vaut « Nom annuaire ». Prévoir deux fenêtres et un registre simulé dont une réponse peut être suspendue.

1. Ouvrir la boîte dans la première fenêtre et suspendre la réponse de HasActiveHolderAsync après la lecture de l’identité vide par le préremplissage.
2. Dans la seconde fenêtre, ouvrir Paramètres > Identité de l’expéditeur, choisir Organisationnelle et saisir « Nom choisi » dans Organisation.
3. Attendre la sauvegarde et vérifier que le PUT renvoie « Nom choisi ».
4. Libérer la première réponse, attendre la fin de l’ouverture puis rouvrir les paramètres et relire le nom.
5. Pour le témoin, refaire la lecture avec le nom déjà enregistré avant le démarrage du préremplissage.

1. La saisie effectuée pendant l’ouverture reste « Nom choisi » après relecture sans cache. 2. La même saisie faite avant l’ouverture reste intacte. 3. Sans aucune saisie, une identité vide reçoit « Nom annuaire ». 4. Une modification manuelle ultérieure par un membre autorisé reste possible et persiste.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-598.md.

Empreinte BugHunter 1bc5e1bd7ee73f13f15dee68cd07fda8ee0e1b2ae44a372f5632944f8df4da0c

## Timings

*(généré par `tools/timing/report.sh --task task-598 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | skipped | 1 min 15 s | — | — | — | contre-analyse registre : décision humaine requise |
| /contre-analyse | ok | 58 s | — | — | — | registre, mineur, rare |
| **Total cycle** | | **2 min 13 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
