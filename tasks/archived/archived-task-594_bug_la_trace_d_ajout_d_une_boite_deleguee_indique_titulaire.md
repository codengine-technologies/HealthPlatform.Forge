# task-594 — [BUG] La trace d’ajout d’une boîte déléguée indique « titulaire »

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-c8de58fc31cfc335 (P2)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous remplacez un confrère. Depuis votre messagerie personnelle, vous ajoutez sa boîte avec son autorisation.

### Le problème

Le journal peut vous désigner comme titulaire de cette boîte alors que vous intervenez par délégation.

### Le risque pour vous

En relisant le journal, votre confrère pourrait se méprendre sur votre rôle au moment de l’ajout.

### Le comportement attendu

Le journal doit indiquer que vous avez ajouté la boîte en tant que délégataire.

### Comment vérifier la correction

1. Dans « Mes messageries MSSanté », choisissez « Ajouter une BAL déléguée ».
2. Saisissez une autre adresse de test autorisée et choisissez « Rattacher la BAL déléguée ».
3. Retrouvez cet ajout dans le journal. Vérifiez votre nom et votre rôle de délégataire.

### Niveau de preuve

Dans le test, le nom de l’auteur était correct. Seul son rôle était contradictoire. L’enregistrement dans le journal reste à contrôler. Défaut reproduit lors de deux essais automatisés. Le résultat à l’écran reste à vérifier.

## Périmètre du correctif

Correctif limité au dépôt api-mail, un seul défaut (BugHunter BH-c8de58fc31cfc335).

## Titre
[BUG] La trace d’ajout d’une boîte déléguée indique « titulaire »

## Sévérité
MINOR — Le test démontre une contradiction sur le rôle dans la trace émise. L’auteur reste le bon. Le journal Angular pourrait présenter le médecin comme titulaire lors de cet ajout. La persistance et l’affichage n’ont pas été exécutés.

## Fonctionnalité concernée
Ajout d’une boîte déléguée par saisie et rôle inscrit au journal (api-mail)

## Description du problème
Depuis sa boîte personnelle ouverte comme titulaire, le médecin saisit une autre adresse absente de sa liste personnelle. La sonde accepte et le registre renvoie un rattachement en délégation.

La réponse de création et le détail de la trace indiquent Delegate. Le champ ActorRole de la même trace indique Holder.

## Impact utilisateur et métier
Le test démontre une contradiction sur le rôle dans la trace émise. L’auteur reste le bon. Le journal Angular pourrait présenter le médecin comme titulaire lors de cet ajout. La persistance et l’affichage n’ont pas été exécutés.

## Prérequis de reproduction
Banc de recette avec annuaire, opérateur et registre simulés. Le médecin est titulaire de dr.exemple@exemple.test, sa boîte ouverte. Seule cette adresse figure à son nom. La boîte delegation@exemple.test peut être rattachée en délégation. Prévoir la capture des traces émises.

## Étapes de reproduction manuelle
Procédure proposée. Seule la preuve automatisée a été exécutée.

1. Dans « Mes messageries MSSanté », ouvrir « Ajouter une BAL déléguée ».
2. Saisir dr.exemple@exemple.test et valider. Vérifier le refus avant toute sonde.
3. Sans changer de boîte, saisir delegation@exemple.test et choisir « Rattacher la BAL déléguée ».
4. Comparer le rôle du résultat de création et celui de l’auteur dans la trace de succès MailboxAttached.
5. À la relecture du journal, contrôler le libellé du rôle sur cette ligne.

## Résultat observé
La réponse de création et le détail de la trace indiquent Delegate. Le champ ActorRole de la même trace indique Holder.

## Résultat attendu
Le refus de l’adresse personnelle reste tracé. Pour l’autre adresse, le rôle de l’auteur dans la trace est Delegate, comme dans la réponse de création.

## Critères d'acceptation
La saisie de sa propre adresse produit un refus 400 avec le code ListedUseDirectory et aucune sonde. La saisie autorisée produit une création en délégation et une trace de succès au nom de la même personne avec ActorRole égal à Delegate.

## Preuve automatisée
Test mss.mail.api.tests.BugHunterTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire dans tests/mss.mail.api.tests/BugHunterTests.cs, à ajouter tel quel au dépôt api-mail (données synthétiques) :

```diff
diff --git a/tests/mss.mail.api.tests/BugHunterTests.cs b/tests/mss.mail.api.tests/BugHunterTests.cs
new file mode 100644
index 00000000..568b7537
--- /dev/null
+++ b/tests/mss.mail.api.tests/BugHunterTests.cs
@@ -0,0 +1,94 @@
+using System.Threading.Channels;
+using HealthPlatform.Dtos.Mss;
+using Microsoft.AspNetCore.Http;
+using Microsoft.AspNetCore.Mvc;
+using Microsoft.Extensions.Logging.Abstractions;
+using mss.mail.Api.Controllers.V1;
+using mss.mail.application.Services.Implementation;
+using mss.mail.application.Services.Interfaces;
+using mss.mail.application.Services.Mailboxes;
+using mss.mail.application.Services.Psc;
+using mss.mail.application.Services.Repository.TenantDb;
+using mss.mail.Domain.Entities.MailDb;
+using mss.mail.Domain.Entities.TenantDb;
+using NSubstitute;
+
+namespace mss.mail.api.tests;
+
+public class BugHunterTests
+{
+    [Fact]
+    public async Task RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire()
+    {
+        var ct = TestContext.Current.CancellationToken;
+        const string personnelle = "dr.exemple@exemple.test";
+        const string deleguee = "delegation@exemple.test";
+        var personne = new PscIdentity(nameof(PscIdentity), nameof(BugHunterTests));
+        var compte = new RegistryAccount(new Guid(1, 0, 0, new byte[8]), nameof(BugHunterTests),
+            null, null, null, null, DateTimeOffset.UnixEpoch, personne);
+        var contexte = new UserContextInfo
+        {
+            AuthenticationSubject = compte.AuthenticationSubject,
+            IsOnlineMode = true,
+            SessionPscIdentity = personne,
+            Email = personnelle,
+            TenantId = new Guid(2, 0, 0, new byte[8]),
+            MailboxId = new Guid(3, 0, 0, new byte[8]),
+            MailboxRole = MailboxRole.Holder,
+        };
+        var cible = new RegistryTenant(new Guid(4, 0, 0, new byte[8]), compte.Id, deleguee,
+            UserContextInfo.ProposeDatabaseName(deleguee), false, TenantState.Active,
+            personne.Subject, personne.Rpps, DateTimeOffset.UnixEpoch, null, DateTimeOffset.UnixEpoch)
+        {
+            MailboxId = new Guid(5, 0, 0, new byte[8]),
+            Role = MailboxRole.Delegate,
+        };
+        var registre = Substitute.For<ITenantRegistryClient>();
+        registre.EnsureAccountAsync(compte.AuthenticationSubject, cancellationToken: ct).Returns(compte);
+        registre.AttachMailboxAsync(compte.Id, deleguee, cible.DatabaseName, personne,
+            MailboxQualification.Delegation, cancellationToken: ct).Returns(cible);
+        var annuaire = Substitute.For<IAnnuaireSanteService>();
+        annuaire.GetPractitionerMailboxesAsync(personne.Rpps, ct)
+            .Returns(new[] { new DirectoryMailbox(personnelle, MailboxAddressType.Personal) });
+        var sonde = Substitute.For<IMssAccountOnboardingService>();
+        sonde.TestImapConnectionAsync(deleguee, Arg.Any<string?>(), ct).Returns(Ardalis.Result.Result.Success());
+
+        var journal = Channel.CreateUnbounded<MssAuditTrace>();
+        var audit = new AuditService(contexte, Substitute.For<IHttpContextAccessor>(), journal,
+            Substitute.For<IAuditSpillStore>(), NullLogger<AuditService>.Instance);
+        var gestion = new MailboxManagementService(registre, sonde, annuaire, audit, TimeProvider.System,
+            NullLogger<MailboxManagementService>.Instance);
+        var controleur = new AccountController(Substitute.For<IMailboxQuotaService>(), gestion, contexte,
+            Substitute.For<IPscTokenProvider>(), NullLogger<AccountController>.Instance)
+        {
+            ControllerContext = new ControllerContext { HttpContext = new DefaultHttpContext() },
+        };
+
+        Assert.NotEqual(contexte.MailboxId, cible.MailboxId);
+        Assert.Equal(MailboxRole.Holder, contexte.MailboxRole);
+        var refus = await controleur.AttachMailboxAsync(new AttachMailboxRequest { Email = personnelle }, ct);
+        var reponse = Assert.IsType<ObjectResult>(refus);
+        var probleme = Assert.IsType<ProblemDetails>(reponse.Value);
+        Assert.Equal(400, probleme.Status);
+        Assert.Equal(MailboxErrorCodes.ListedUseDirectory, probleme.Extensions["code"]);
+        await sonde.DidNotReceiveWithAnyArgs().TestImapConnectionAsync(default!, default, ct);
+        Assert.True(journal.Reader.TryRead(out var rejet));
+        Assert.NotNull(rejet);
+        Assert.False(rejet.Success);
+        Assert.Equal(MailboxErrorCodes.ListedUseDirectory, rejet.ErrorMessage);
+
+        var ajout = await controleur.AttachMailboxAsync(new AttachMailboxRequest { Email = deleguee }, ct);
+        var creation = Assert.IsType<CreatedResult>(ajout);
+        var boite = Assert.IsType<MailboxDto>(creation.Value);
+        Assert.Equal(cible.Id, boite.Id);
+        Assert.Equal(MailboxRoles.Delegate, boite.Role);
+        Assert.True(journal.Reader.TryRead(out var trace));
+        Assert.NotNull(trace);
+        Assert.Equal(nameof(AuditActionType.MailboxAttached), trace.ActionType);
+        Assert.True(trace.Success);
+        Assert.Equal(cible.Id, trace.TenantId);
+        Assert.Equal(compte.AuthenticationSubject, trace.ActorSubject);
+        Assert.Contains("role=Delegate", trace.ServerRequest);
+        Assert.Equal(MailboxRoles.Delegate, trace.ActorRole);
+    }
+}
```

`dotnet test tests/mss.mail.api.tests --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire`

Avant correction, deux échecs attendus et observés sur 1544221797a4f1dab4c92f4785e7c77ae0ec4a4f. Assertion relevée « Assert.Equal() Failure: Strings differ
           ↓ (pos 0)
Expected: "Delegate"
Actual:   "Holder"
           ↑ (pos 0) ».

## Analyse technique
Le formulaire Angular transmet le mode Delegation à POST /api/v1/account/mailboxes. UserContextEnricherMiddleware.cs:491-493 reprend le rôle de la boîte sélectionnée. L’essai part de ce contexte construit en mémoire et appelle AccountController.cs:135-157, MailboxManagementService.cs:124-157 et 254-266, puis AuditService.cs:99-103 et 140. Le contrôleur, le service de rattachement et le service d’audit sont réels. L’annuaire, la sonde et le registre sont simulés. Le canal en mémoire reçoit la trace avant persistance. Le rôle du détail provient du registre, le rôle structuré du contexte. AuditBackgroundService.cs:443 et PostgresAuditReader.cs:294 conservent ce champ à la lecture du code. Le rendu par audit-list.component.ts:103-104 reste une hypothèse à vérifier. CODE-060 concerne le classement d’un changement de boîte par défaut. Ici la contradiction entre les deux rôles existe avant tout classement, même si la clé de lecture du journal est corrigée.

Contrat vérifié dans api-mail/src/Domain/Entities/MailDb/MssAuditTrace.cs:161-162 (ActorRole), dtos-mss/ActorDto.cs:22-23 (Role), dtos-mss/MailboxDto.cs:127-128 (Delegate) et api-mail/src/Domain/Entities/TenantDb/MailboxQualification.cs:15-16 (Delegate). Invariant — La trace d’un rattachement réussi doit indiquer le rôle de l’auteur sur la boîte qu’il vient de rattacher. Pour une saisie en délégation, ce rôle est délégataire.

## Pistes de correction
Comparer le rôle structuré au rôle attribué par le registre lors de chaque rattachement. Contrôler séparément que la trace d’un réglage sur la boîte courante garde le rôle de cette boîte.

## Recette après correction
1. Le Fact passe, y compris le refus de l’adresse personnelle sans sonde. 2. Pour une délégation ajoutée depuis une boîte personnelle, la réponse, le détail et le champ ActorRole concordent sur Delegate et l’auteur est inchangé. 3. À la relecture, le journal affiche « délégataire » pour cet ajout. 4. En non-régression, un réglage des seuils sur la boîte personnelle ouverte reste tracé comme effectué par le titulaire.

## Traçabilité
Finding BH-c8de58fc31cfc335, investigation 69527474b00a445791c1acfef50bb383, unité 02cbb5df942d6e48c7a87083c716aeabbbccebb2d802812bfc0f4ba57e436464, détection 2026-12-23.
Versions {"api-mail": "1544221797a4f1dab4c92f4785e7c77ae0ec4a4f", "client-angular": "bf95153e899be2bfd1f00583d7d93ce53c0dc7c1", "client-mobile": "cf4ec4d8302cd66939acf994dfd564c69ba9dcd7", "dtos-mss": "db403b16d2e909bc90514bd27e454fa231537e4d"}. Diff et sorties des deux essais dans state/proofs/69527474b00a445791c1acfef50bb383.json.

## Objectif
Le refus de l’adresse personnelle reste tracé. Pour l’autre adresse, le rôle de l’auteur dans la trace est Delegate, comme dans la réponse de création.

## Definition of Done
- [ ] Reprendre mss.mail.api.tests.BugHunterTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire, prouver le rouge initial et le vert après correction.
- [ ] Couvrir les branches modifiées par tests unitaires. Build et suite complète verts.
- [ ] Pour chaque endpoint affecté, prouver le comportement réel en intégration, succès et échec, rouge puis vert.
- [ ] Pour tout parcours médecin modifié, versionner le scénario E2E et le vérifier sur chaque client requis.
- [ ] Vérifier les critères ci-dessus et consigner la prévention.

## Manual Test Plan
cd Api/Mail && dotnet build tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj --no-restore --no-build --filter FullyQualifiedName=mss.mail.api.tests.BugHunterTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire

Banc de recette avec annuaire, opérateur et registre simulés. Le médecin est titulaire de dr.exemple@exemple.test, sa boîte ouverte. Seule cette adresse figure à son nom. La boîte delegation@exemple.test peut être rattachée en délégation. Prévoir la capture des traces émises.

1. Dans « Mes messageries MSSanté », ouvrir « Ajouter une BAL déléguée ».
2. Saisir dr.exemple@exemple.test et valider. Vérifier le refus avant toute sonde.
3. Sans changer de boîte, saisir delegation@exemple.test et choisir « Rattacher la BAL déléguée ».
4. Comparer le rôle du résultat de création et celui de l’auteur dans la trace de succès MailboxAttached.
5. À la relecture du journal, contrôler le libellé du rôle sur cette ligne.

1. Le Fact passe, y compris le refus de l’adresse personnelle sans sonde. 2. Pour une délégation ajoutée depuis une boîte personnelle, la réponse, le détail et le champ ActorRole concordent sur Delegate et l’auteur est inchangé. 3. À la relecture, le journal affiche « délégataire » pour cet ajout. 4. En non-régression, un réglage des seuils sur la boîte personnelle ouverte reste tracé comme effectué par le titulaire.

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

Fiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/task-594.md.

Empreinte BugHunter c8de58fc31cfc3359a43afbccc44e6eb5f9d3ec6b62a1256c7c7f0980da97e3f

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-588-bug-la-boite-detachee-est-signalee-comme (task-588 en done-) → develop @a0d42a62.

- `api-mail` (pushed) : fix/hpf-task-594-bug-la-trace-d-ajout-d-une-boite — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-594-bug-la-trace-d-ajout-d-une-boite

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Services/Implementation/AuditService.cs`, `src/Application/Services/Mailboxes/MailboxManagementService.cs`.

Constat d'outillage (journal Stryker du run) : 21 749 mutants créés pour le projet `mss.mail.application`, puis la capture de couverture par test (5 002 tests, mode `CoverageBasedTest`, runner MTP) n'avait pas fini à la borne de 20 min. Aucun mutant n'a été joué. À examiner côté `Tools/mutation/` : périmètre des mutants (les deux fichiers visés seulement ?) ou capture de couverture sur un gros projet de tests.

## Timings

*(généré par `tools/timing/report.sh --task task-594 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| /develop | ok | 43 min 35 s | 4 (1 min 43 s) | 7 (33 min 54 s) | — | api-mail 4B/7T |
| /review-code | ok | 10 min 27 s | — | — | — | — |
| /sonar | ok | 42 min 43 s | 1 (1 min 31 s) | 5 (33 min 54 s) | 1 (1 min 07 s) | 1 itération(s), api-mail 1B/5T |
| /mutation | skipped | 26 min 36 s | — | — | — | mutation ×1 (20 min 01 s), outillage en échec |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 10 min 19 s | — | — | — | e2e ×2 (2 min 54 s) |
| /review | ok | 37 s | — | — | — | — |
| **Total cycle** | | **2 h 14 min** | **5 (3 min 14 s)** | **12 (1 h 07 min)** | **1 (1 min 07 s)** | |

## Develop log

- Repos touched : api-mail
- DTOs published : no DTO change
- Interop published : no interop change
- Serena : non utilisé (serveur encore en connexion au démarrage), repli git grep (appelants de `Impute`, de `ActorRole` et des `t.TenantId = …` des traces)
- Preuve déplacée : tasks/wip-task-594_….md (`tests/mss.mail.api.tests/BugHunterTests.cs`) → `tests/mss.mail.api.tests/Controllers/V1/MailboxAttachTraceRoleTests.cs` (`mss.mail.api.tests.Controllers.V1.MailboxAttachTraceRoleTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire`)
- Cause : `AuditService.Impute` écrasait toujours `ActorRole` avec le rôle de la boîte **ouverte** (contexte). Les actes qui visent une autre boîte par son tenant (rattachement, ré-authentification, boîte par défaut, détachement) réécrivaient `TenantId` (task-312) mais pas le rôle.
- Correctif :
  - `AuditService.Impute` : `ActorRole ??= context.MailboxRole` (le rôle posé par l'appelant est gardé) ; un acte système n'a aucun rôle.
  - `MailboxManagementService` : `Attached`, `DetachAsync`, `ReauthenticateCoreAsync`, `SetDefaultAsync` posent `t.ActorRole` avec le rôle que le registre donne sur la boîte visée.
  - Élargissement aux trois actes voisins : même défaut, même invariant (« Pistes de correction » de la fiche : comparer le rôle structuré au rôle du registre). Le réglage sur la boîte ouverte garde le rôle de cette boîte (test unitaire `Trace_NoRoleSetByTheCaller_TakesTheRoleOfTheOpenMailbox`).
- Endpoints dont la réponse ou la trace change (diff) : `POST /api/v1/account/mailboxes`, `POST /api/v1/account/mailboxes/{id}/reauthenticate`, `PUT /api/v1/account/mailboxes/{id}/default`, `DELETE /api/v1/account/mailboxes/{id}`. Aucune réponse HTTP ne change, seule la trace d'audit.
- Tests (règle 1b) — vrais routes, middleware, registre PostgreSQL, `MailboxManagementService` et `AuditService` réels ; annuaire FHIR simulé, sonde et proxy PSC simulés :
  - `MailboxPrefillIntegrationTests.AttachDelegationFromTheOpenPersonalMailbox_TracesTheActorAsDelegate_AndTheOwnAddressIsRefusedBeforeTheProbe` : échec (400 `ListedUseDirectory`, aucune sonde, refus tracé) puis succès (201, `Role` Delegate, trace `ActorRole` Delegate, auteur et RPPS inchangés). **Vu rouge** sur le code d'avant : `Expected "Delegate" / Actual "Holder"`.
  - `MailboxPrefillIntegrationTests.ActsOnADelegatedMailbox_FromTheOpenPersonalMailbox_AreTracedWithTheDelegateRole` : ré-authentification (200), boîte par défaut (204), détachement (204), chaque trace sur le tenant délégué avec `ActorRole` Delegate. **Vu rouge** après le correctif du seul rattachement : trois fois `Actual … "Holder"`.
  - Preuve de la fiche `MailboxAttachTraceRoleTests.RattacherUneBoiteDelegueeDepuisSaBoitePersonnelleTraceLeRoleDeDelegataire` : **vue rouge** (`Expected "Delegate" / Actual "Holder"`), verte après.
  - Unitaires `AuditServiceActorRoleTests` (3) : rôle posé gardé, rôle du contexte par défaut, acte système sans rôle. **Vus rouges** : 2 sur 3 (le cas par défaut était déjà vrai, c'est la non-régression).
- Contract impact (`contract_impact.py check`, rc 0) : api-mcp aucun impact ; client-mobile aucun impact (avertissement 14 champs lus absents, lecture tolérante) ; client-angular aucun impact (avertissement 13 champs, lecture tolérante).
- Commits :
  - api-mail : 0ccdf5c2 fix(audit): le rôle de l'auteur d'un acte sur une boîte désignée est celui de cette boîte — task-594
- Local build / test : ✓ api-mail — build 0 erreur ; suite complète 9 425 tests verts (domain 389, infrastructure 765, api 1 538, application 5 012 + 1 ignoré, integration 1 711 + 18 ignorés), sans crash. Après la suite, seule une ligne de commentaire a changé (point-virgule retiré, S125) avant le commit.
- Passe qualité (/simplify) :
  - No change : api-mail (réutilisation, simplification, efficacité, altitude : rien à appliquer). Revue faite dans la session, sans sous-agents (consigne du worker Orca).
  - Contrôles mécaniques 2b : 1 occurrence S125 (commentaire « ; ») corrigée avant le commit, entrée existante non incrémentée (corrigée avant `/sonar`).
- Prévention : `conventions/csharp.md` — nouvelle entrée `trace-role-de-la-boite-visee`.
- Piste hors périmètre, pour la revue : `MailboxAccessGate` (`MailboxAccessSuspended`, `MailboxAccessRefused`) trace sur `tenant.Id` pendant la sélection, avant que le contexte porte le rôle de la boîte. Ces traces ne portent donc aucun rôle. Pas de mauvais rôle, mais un rôle absent. Non modifié.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular / Ionic touché)
- Parcours e2e : aucun parcours médecin modifié (aucune réponse HTTP ne change, seule la trace d'audit), donc aucun scénario à versionner
- DOD self-check : 4/5 vérifiables par commande, tous vérifiés (preuve rouge/vert, unitaires, build + suite, intégration succès + échec vus rouges). Le 5e (« consigner la prévention ») est fait ci-dessus.
- Green marked : api-mail (`Tools/green/green.py`)
- Next step : /review task-594 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail `0ccdf5c29d4954f47469a48afd912975d74c616a`
- Relecteur : agent `reviewer` indépendant. Serena : utilisé (6 recherches, références de `Impute`, `ActorRole`, `IMailboxAccessGate.CheckAsync`, `RecordRefusedAsync`), complété par git grep.
- 4a bis : aucun fichier ni classe `BugHunterTests` ajouté (preuve déplacée dans `MailboxAttachTraceRoleTests`).
- 4c : `contract_impact.py check` rc 0. api-mcp aucun impact ; client-mobile aucun impact (avertissement lecture tolérante) ; client-angular aucun impact (avertissement lecture tolérante).
- 4b (clause DOD) : aucun parcours médecin modifié, aucune réponse HTTP changée. Aucun scénario à versionner.
- Règle 1b — comportement → test → preuve rouge :
  | Comportement | Test d'intégration | Preuve rouge |
  |---|---|---|
  | `POST /account/mailboxes` délégation depuis la boîte personnelle : 201, `Role` Delegate, trace `ActorRole` Delegate | `AttachDelegationFromTheOpenPersonalMailbox_…` | Expected Delegate / Actual Holder |
  | Échec : sa propre adresse en délégation → 400 `ListedUseDirectory`, sans sonde, refus tracé | même test | non-régression (préexistant) |
  | `POST …/{id}/reauthenticate`, `PUT …/{id}/default`, `DELETE …/{id}` : trace `ActorRole` Delegate | `ActsOnADelegatedMailbox_FromTheOpenPersonalMailbox_AreTracedWithTheDelegateRole` | 3 × Actual Holder |
- Bloquants : aucun.
- Suggestions (non bloquantes) :
  - ⚠️ `MailboxManagementService.cs:262/356/425/506` : `MailboxId` et `MailboxAddress` de ces traces restent ceux de la boîte **ouverte**. Le journal où l'acte paraît est donc celui de la boîte ouverte (CODE-060, déjà au registre, élargi au rattachement, au détachement et à la ré-authentification). C'est un choix produit, hors périmètre de la fiche.
  - ⚠️ `MailboxAccessGate.cs:209/223` (hors diff) : ces traces sont sans rôle, car elles sont écrites pendant la sélection. Le cas est noté comme exception connue dans la consigne `trace-role-de-la-boite-visee`.
  - ⚠️ Les tests lisent la trace dans le canal, pas en base. C'est le modèle de tous les harnais d'audit, et le passage en base n'a pas changé.

#### Arbitrage humain
- (non bloquant) Où doit paraître un acte fait depuis la boîte ouverte sur une autre boîte : dans le journal de la boîte visée ou dans celui de la boîte ouverte ? Cela élargirait CODE-060. Recommandation de la forge : une fiche `/po` dédiée, qui pose `MailboxId`/`MailboxAddress` de la boîte visée.

## Sonar log
- Serveur 26.12.0 (`sonar.token`). Analyse complète sur api-mail `0ccdf5c2` : build Release, cinq suites avec couverture OpenCover (domain 389, application 5 012, infrastructure 765, api 1 538, integration 1 711, toutes vertes).
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 97,3 %. Aucune issue sur la période de code nouveau, aucun hotspot à revoir, aucune issue ouverte sur les 5 fichiers de la task.
- Phase 1 — Issues fixées : 0 — Tests ajoutés : 0
- Phase 2 (legacy) : non jouée. Best-effort, et la dette restante est antérieure à la task et inchangée.
- Build / tests : ✓ green

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,3 % | 97,3 % | 0 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## E2E log

Socle + 0 scénarios créés — aucun identifiant ajouté ni monté de version (le catalogue est inchangé).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 54 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | socle vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 51 s |

- Phases : mobile — montage 121 s (build 48, reset 1, apphost 30, seed 42), suite 41 s, parité 0,3 s, démontage 2 s ; angular — backend partagé 122 s, suite 48 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (identique à origin/develop)
- api-mail 0ccdf5c2, client-mobile cf4ec4d8 (develop), client-angular 9c4a59cf (feature/nova-mss-weda-integration)
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun (aucun client touché)
- Démontage : complet (aucun conteneur e2e résiduel). L'orchestrateur a signalé les ports 5052, 3993, 3465 et 3143 encore occupés juste après le démontage. Ils étaient libres au contrôle suivant.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/437 — label `awaiting-human-merge`

### Passage 2 (validation finale) — APPROVED
- Build + tests : vert de /sonar réutilisé (api-mail 0ccdf5c2, `green.py check` 0). Aucun commit depuis l'approbation, donc aucun diff à relire.
- `develop` n'a pas bougé depuis la branche (synchronisation sans objet).
- DOD : preuve de la fiche rouge puis verte ✓ ; unitaires des branches ✓ ; build + suite complète ✓ ; intégration succès + échec vus rouges ✓ (4 routes) ; aucun parcours e2e modifié ; prévention consignée (`conventions/csharp.md#trace-role-de-la-boite-visee`) ✓.
- 4b : `## E2E log` vert (socle, deux voies). 4c : aucun impact.

## Merged
- Date : 2026-12-23 (`/merge task-594 --i-tested`, humain)
- `api-mail` : PR #437 squash-mergée → `0de9556ac72dbd25769049ba3f2f1eab77251caf` ; branche `fix/hpf-task-594-bug-la-trace-d-ajout-d-une-boite` supprimée (distante)
- CI `develop` : ✓ https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51385286767
- Nuit e2e : nuit du 2026-12-23 verte
