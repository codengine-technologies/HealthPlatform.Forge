# E030 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, responsables du suivi et de la maintenance
> **Vue produit** : [Aide en ligne](E030-aide-en-ligne.md)
> **Dernière mise à jour** : 2026-12-30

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

### v0.2 — task-631 — La forge tient la documentation complète et à jour

[HealthPlatform.Forge #4](https://github.com/codengine-technologies/HealthPlatform.Forge/pull/4), mergée le 2026-12-29 (squash `2c2bb8b7`). Plan de contrôle seul.

#### Implémentation

- `Tools/aide/` : `aide.py` (commandes `check` et `couverture`), `lecture.py`, `inventaire.py`, `fiches.py`, `couverture.json` (domaines, écrans par fiche, mises à l'écart avec raison).
- `check --task` refuse une fiche que la task rend périmée et un scénario ajouté sans fiche. Un retard plus ancien est listé sans bloquer.

#### Preuves et limites

- 25 tests pour l'outil et 54 pour la nuit. 16 défauts plantés : 15 rouges, le 16e rouge après correction de son test.
- Premier état : 210 éléments couverts, 180 écartés, 1 590 manquants.
- « Couvert » veut dire que la fiche nomme l'élément, pas qu'elle l'explique bien. Un comportement changé sans nouvelle version de scénario échappe à l'outil : `/review` (4d) le juge.

### v0.3 — task-633 — Fiches écrire, chercher, boîtes, réglages et sécurité

[api-mail #464](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/464) et [HealthPlatform.Forge #5](https://github.com/codengine-technologies/HealthPlatform.Forge/pull/5) portent le label `awaiting-human-merge`. À merger ensemble.

#### Implémentation

- `Api/Mail/docs/aide/` : 20 fiches ajoutées, `reglages.md` complétée. Aucun code exécutable modifié, aucun impact sur les trois consommateurs du contrat.
- Plan de contrôle : `Tools/aide/couverture.json` (fiches rattachées, une centaine de mises à l'écart avec raison), 7 consignes dans `conventions/aide.md`, 84 questions d'essai dans `Docs/audits/aide-ia/questions-task-633.json`.

#### Preuves et limites

- Build 0 erreur, 26 tests de format sur 26. Suite api-mail complète non jouée : seules des fiches changent (règle R6 de task-631). Sonar, mutation, lint et e2e sautés pour la même raison.
- Couverture des neuf domaines de la task : 954 manques au départ, 0 à la fin, avec les règles de la PR #5.
- Une reprise : la première revue a trouvé 26 affirmations fausses ou trompeuses, toutes corrigées. Deux phrases ont été affinées après la dernière relecture, vérifiées dans le code et signalées dans la PR.
- 35 défauts du produit lus dans le code, non corrigés ici : `Docs/audits/aide-ia/defauts-task-633.md` (PR #5).
- Recoupement avec les fiches de task-632 : traité en v0.5.

### v0.4 — task-632 — Fiches lire, trier, traiter, biologie et patients

[api-mail #466](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/466), mergée le 2026-12-29 (squash `e3ef746c`).

#### Implémentation

- `Api/Mail/docs/aide/` : 22 fiches ajoutées. Aucun code exécutable modifié, aucun impact sur les trois consommateurs du contrat.
- Plan de contrôle, sur `develop` : `Tools/aide/couverture.json` (fiches rattachées, mises à l'écart avec raison), 4 consignes dans `conventions/aide.md`, 66 questions d'essai dans `Docs/audits/aide-ia/questions-task-632.json`.

#### Preuves et limites

- Build 0 erreur, 26 tests de format sur 26. Suite api-mail complète non jouée : seules des fiches changent (règle R6 de task-631). Sonar, mutation, lint et e2e sautés pour la même raison.
- Couverture : 0 manque dans les cinq domaines de la task. La discussion avec l'IA reste hors de cette task.
- Relecture par quatre agents avant la revue : plus de 60 phrases fausses ou imprécises corrigées. Une reprise ensuite, pour deux affirmations fausses sur la réponse en vue conversation et sur l'opposition du patient.
- Défauts du produit lus dans le code, non corrigés ici : `Docs/audits/aide-ia/defauts-task-632.md`, repris dans la PR.

### v0.5 — task-633 — Synchronisation avec develop, une seule fiche par sujet

Mêmes PR que v0.3, label `awaiting-human-merge`. À merger ensemble.

#### Implémentation

- Conflits résolus : `docs/aide/reglages.md` (texte de task-635 et ajouts de task-633) et `conventions/aide.md` (consignes des deux côtés).
- `vue-conversation.md` fondue dans `conversation.md` : task-632 et task-633 couvraient les mêmes six scénarios. `liste-des-messages.md` relue contre E2E-LIVE-001 v2.
- La PR porte 19 fiches ajoutées et 4 complétées, 89 questions d'essai, 9 consignes, 38 défauts listés.

#### Preuves et limites

- Build 0 erreur, 26 tests de format sur 26, 43 fiches à jour, 0 manque dans tous les domaines avec les règles de la PR #5. Suite complète, Sonar, mutation, lint et e2e non joués (règle R6 de task-631).
- Deux reprises : 6 phrases trompeuses corrigées, dont une contradiction entre les deux lots sur les contrôles avant l'envoi à un patient.
- Défaut le plus sérieux, non corrigé ici (n° 36) : une réponse à un patient en conversation part sans contrôle du numéro ni de l'identité, sur les deux clients.

### v0.6 — task-634 — Poser une question et lire la réponse de l'IA

[api-mail #467](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/467), [client-mobile #174](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/174) et [client-angular 13052](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13052) portent le label `awaiting-human-merge`. À merger ensemble, api-mail d'abord. Les PR de task-633 (v0.3 et v0.5) sont mergées depuis le 2026-12-29.

#### Implémentation

- `POST /api/v1/help/questions` (`HelpController`, `HelpService`, `HelpLibrary`) : deux appels à l'IA, choix de 3 à 6 fiches puis réponse. Flag `ai_help`, éteint par défaut, indépendant d'`ai_pipeline` ; éteint : 404 `HELP_DISABLED`. Politique de débit des fonctions sensibles.
- Web : panneau dans `libs/mss/src/features/help/`. Mobile : page `src/app/help/`, ouverte depuis « Paramètres ».
- `help-eval` dans `tests/mss.mail.e2e/Help/` : 209 questions contre le vrai modèle, hors CI, à rejouer quand le modèle, les consignes ou les fiches changent.

#### Preuves et limites

- 9 970 tests api-mail, 18 ignorés ; 2 646 tests mobiles ; suite Angular verte. Sonar : Quality Gate OK, new coverage 96,9 %. Mutation non mesurée, Stryker absent du poste. E2E-HELP-001 à 004 et socle verts sur les deux clients.
- Réponses : 198 sur 209 au contrôle automatique au dernier passage. Au passage précédent, toutes lues : environ 97 % justes, aucune fonction inventée, aucun conseil médical. Médiane 2,5 s, maximum 12,1 s.
- Une reprise : la limite de débit n'avait aucun test. Prévention : `limite-de-debit-prouvee` dans `conventions/csharp.md`.
- Limite connue, web : changer d'écran pendant la lecture du flag, après avoir chargé l'adresse directe, ouvre le panneau à l'entrée suivante.
- À trancher : sur le mobile, l'entrée dans « Paramètres » est inaccessible sans boîte ouverte.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle |
|---|---|
| `Api/Mail/docs/aide/` | Fiches publiées, une par sujet |
| `Api/Mail/tests/mss.mail.api.tests/Documentation/` | Contrôle du format et des scénarios cités |
| `conventions/aide.md` | Guide d'écriture et défauts trouvés |
| `Api/Mail/src/Application/Services/Implementation/Help/` | Choix des fiches et réponse de l'IA |
| `Tools/aide/` | Contrôle des fiches périmées et mesure de couverture |

---

## Annexe B — Inventaire fonctionnel daté (2026-12-30)

Sur `develop` : 43 fiches, 26 tests de format. Avec api-mail #467, non mergée : 44 fiches.

---

## Annexe C — Tâches contribuant à cet EPIC

| Tâche | Contribution | État et références | Règles clôturées |
|---|---|---|---|
| task-630 | Fiches livrées avec api-mail, format contrôlé, guide d'écriture | Mergée, api-mail #462 et HealthPlatform.Forge #3 | Aucune |
| task-631 | Contrôle des fiches périmées, couverture mesurée | Mergée, HealthPlatform.Forge #4 | Aucune |
| task-632 | 22 fiches ajoutées, couverture de cinq domaines | Mergée, api-mail #466 | Aucune |
| task-633 | 19 fiches ajoutées, quatre complétées, couverture des neuf domaines | Mergée, api-mail #464 et HealthPlatform.Forge #5 | Aucune |
| task-634 | Écran d'aide web et mobile, réponse de l'IA sur les fiches | Recette en attente, api-mail #467, client-mobile #174 et client-angular 13052 | Aucune |
