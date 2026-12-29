# E030 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, responsables du suivi et de la maintenance
> **Vue produit** : [Aide en ligne](E030-aide-en-ligne.md)
> **Dernière mise à jour** : 2026-12-29

---

## Historique détaillé des changelogs

### v0.1 — task-630 — Fiches de documentation livrées avec api-mail

[api-mail #462](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/462) et [HealthPlatform.Forge #3](https://github.com/codengine-technologies/HealthPlatform.Forge/pull/3) portent le label `awaiting-human-merge`. À merger ensemble.

#### Implémentation

- `Api/Mail/docs/aide/` : `biologie-acquitter-un-resultat.md` et `reglages.md`, déplacées de `Docs/produit/`. En-tête YAML : `titre`, `resume`, `applications`, `liees`, `scenarios` (identifiant et version).
- `src/Api/mss.mail.api.csproj` copie les fiches dans `aide/`, à côté de l'API. La cible `RequireHelpSheets` met le build en erreur sans fiche. `Dockerfile` et `.dockerignore` les laissent entrer dans l'image.
- `tests/mss.mail.api.tests/Documentation/` : `HelpSheet.cs` porte les règles de format, `HelpSheetTests.cs` 26 tests.
- Plan de contrôle : `conventions/aide.md`, lu par `/develop` (Step 4, 0c). Effectif au merge de la PR #3.
- Aucun changement de route, de contrat, de NuGet ni de code C# de production. Aucun impact sur les trois consommateurs.

#### Preuves et limites

- Tests vus rouges : avant toute fiche, sur une fiche rendue fautive, et une fiche fautive par règle. Présence vérifiée dans `dotnet publish` et dans l'image Docker.
- 9 899 tests api-mail, 0 échec, 20 ignorés. Sonar : Quality Gate OK, new coverage 99,4 %. Mutation sautée, aucun fichier de production modifié. E2E socle vert sur les deux clients.
- Trois reprises après revue. Sept affirmations fausses ou trompeuses corrigées. Un test de format ne juge pas la vérité d'une phrase : la prévention est la consigne.
- Tests antérieurs instables, à corriger à part : `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows` (course) et `Sanitize_AParseWithinTheBudget_IsAnalysed` (rouge sous couverture).
- Défauts du produit lus dans le code, non corrigés ici : `NewMailNotifier.HandleAbnormalBiologyAsync` sans appelant ; mobile, « Nouveaux messages » affiché activé sans préférence enregistrée ; `MailHandlingQueries.WithoutAnomaly` retient les résultats en PDF ; `PendingDocuments` n'exclut pas les versions remplacées ; mobile, sensibilité de la recherche sans effet et retour haptique non conservé.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle |
|---|---|
| `Api/Mail/docs/aide/` | Fiches publiées, une par sujet |
| `Api/Mail/tests/mss.mail.api.tests/Documentation/` | Contrôle du format et des scénarios cités |
| `conventions/aide.md` | Guide d'écriture et défauts trouvés |

---

## Annexe B — Inventaire fonctionnel daté (2026-12-29)

Deux fiches, 15 scénarios du catalogue cités, 26 tests de format.

---

## Annexe C — Tâches contribuant à cet EPIC

| Tâche | Contribution | État et références | Règles clôturées |
|---|---|---|---|
| task-630 | Fiches livrées avec api-mail, format contrôlé, guide d'écriture | Recette en attente, api-mail #462 et HealthPlatform.Forge #3 | Aucune |
