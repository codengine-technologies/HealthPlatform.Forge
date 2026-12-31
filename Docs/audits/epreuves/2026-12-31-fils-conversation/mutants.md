# Mutants non tués — épreuve « fils de conversation »

Stryker, passe du 2026-12-31. Sur 416 mutants testés, 240 sont tués et 176 ne le sont pas : 70 survivants et 106 sans
couverture. Le détail de chacun (avant / après) est dans `mutation.json`.

## 1. Score et cible

| Tués | Survivants | Sans couverture | Délai dépassé | Score |
|---|---|---|---|---|
| 240 | 70 | 106 | 0 | 57,7 % (77,4 % sans compter les non couverts) |

Stryker 5.2.0, 603 s, **tests unitaires seuls**. Hors score : 271 mutants non compilables et 2 301 ignorés. Pour `Application`, seules 13 classes de tests liées ont été jouées.

73 des 106 « sans couverture » sont dans trois fichiers que seuls les tests d'intégration traversent (`ThreadMessageIds`, `MailHandlingRepository`, `ConversationRepository`). Un mutant non tué ici peut donc être vu en intégration.

Cible, api-mail `e81b534d` :
- `src/Domain/Rules/` : `ConversationParticipants.cs`, `MailThreadHandlingRule.cs`
- `src/Application/Helpers/ConversationReplyComposer.cs:60-112`
- `src/Application/Services/Implementation/` : `OnlineMailDataProvider.cs:139-275`, `ConversationService.cs:71-101, 141-186, 319-346`, `MailHandlingService.cs:84-104, 244-392`
- `src/Infrastructure/Repositories/MailDb/` : `ThreadMessageIds.cs`, `ConversationRepository.cs:30-52`, `MailHandlingRepository.cs:82-128`, `MailRepository.cs:2330-2460, 2513-2680, 2828-2862, 4710-4790, 5372-5500`

## 2. Liste groupée par méthode (176)

La colonne « test joint » parle du test S7-S8 de `FilsTestsVerts.cs.txt`, `BothPathsCountTheThreadOfAReplyWithoutReferences_WhenItsParentIsOutsideThePage`. Il a été **exécuté** seulement contre S7 et S8, qui résument ces mutants. Les « oui » ci-dessous sont **déduits par lecture**, pas joués un par un.

| Méthode | Survivants | Sans couverture | Lignes | Tués par le test joint |
|---|---|---|---|---|
| `ConversationParticipants.Of` | 0 | 1 | 44 | non |
| `MailThreadHandlingRule.IsPredecessor` | 3 | 1 | 21 (2), 23, 26 | non |
| `ConversationReplyComposer.Compose` | 1 | 0 | 62 | non |
| `ConversationReplyComposer.HasText` | 1 | 0 | 89 | non |
| `ConversationReplyComposer.Attribution` | 2 | 0 | 93, 94 | non |
| `ConversationReplyComposer.References` | 1 | 0 | 101 | non |
| `ConversationService.GetAsync` | 0 | 1 | 89 | non |
| `ConversationService.ReplyCheckedAsync` | 4 | 5 | 145 (4), 150, 164, 167 (2), 177 | non |
| `ConversationService.Bubbles` | 3 | 0 | 326, 332 (2) | non |
| `MailHandlingService.UndoHandledAsync` | 0 | 7 | 250, 253, 255, 256, 258 (2), 259 | non |
| `MailHandlingService.EnsureUndoable` | 1 | 0 | 311 | non |
| `MailHandlingService.PlanAsync` | 2 | 0 | 323, 328 | non |
| `MailHandlingService.PredecessorsAsync` | 2 | 0 | 358, 364 | non |
| `OnlineMailDataProvider.EnrichWithThreadCountsAsync` | 23 | 0 | 152, 155 (3), 160 (3), 161, 162 (3), 167 (6), 172 (2), 173 (3), 188 | oui pour 8 : 167 (4), 172 (1), 173 (3) ; non pour 15 |
| `OnlineMailDataProvider.ApplyThreadFlags` | 7 | 0 | 211 (2), 216, 218 (2), 225, 226 | oui pour 2 : 211 (`< 1`), 216 ; non pour 5 |
| `OnlineMailDataProvider.RootOf` | 2 | 0 | 238, 239 | oui pour 238 ; non pour 239 |
| `OnlineMailDataProvider.PageReadState.HasUnread` | 0 | 1 | 259 | non |
| `OnlineMailDataProvider.BelongsToThread` | 2 | 0 | 273, 274 | oui pour 273 ; non pour 274 |
| `ConversationRepository.GetThreadAsync` | 0 | 14 | 35, 37 (7), 42 (4), 44, 45 | non |
| `MailHandlingRepository.GetThreadsAsync` | 0 | 23 | 88, 90 (4), 93, 94, 105 (5), 106 (4), 110 (3), 115, 116 (3) | non |
| `MailRepository.ComputeThreadCountsAsync` | 7 | 0 | 2331 (3), 2337, 2343 (3) | oui pour 2 : 2343 ; non pour 5 |
| `MailRepository.RootOf` | 1 | 0 | 2458 | non |
| `MailRepository.UnreadUidsPerThread` | 2 | 1 | 2524, 2532, 2536 | non |
| `MailRepository.SelectLatestPerThread` | 2 | 1 | 2571, 2585 (2) | non |
| `MailRepository.BuildThreadCountsByRoot` | 2 | 0 | 2668 (2) | non |
| `MailRepository.HasUnreadInThread` | 1 | 0 | 2857 | non |
| `MailRepository.IsXdmContainerPlaceholder` | 1 | 0 | 4778 | non |
| `MailRepository.GetThreadCountsAsync` | 0 | 1 | 5408 | non |
| `MailRepository.GetThreadFolderViewsAsync` | 0 | 14 | 5454, 5455, 5478, 5481, 5482 (2), 5484 (3), 5489, 5493 (4) | oui pour 2 : 5454, 5481 ; non vérifié pour 2 : 5478, 5489 ; non pour 10 |
| `ThreadMessageIds.CollectAsync` | 0 | 11 | 36 (3), 38, 43 (2), 45 (3), 51, 54 | non |
| `ThreadMessageIds.Roots` | 0 | 12 | 74 (3), 75, 85, 86, 93 (3), 95, 99, 102 | non |
| `ThreadMessageIds.Variants` | 0 | 1 | 116 | non |
| `ThreadMessageIds.AddThreadIds` | 0 | 12 | 122 (3), 124, 126 (3), 128, 130 (3), 135 | non |
| **Total** | **70** | **106** | | **16 oui, 2 non vérifiés, 158 non** |

Les deux autres tests de `FilsTestsVerts.cs.txt` ne sont pas comptés dans ce tableau. Le test S3 tue la trace supprimée
(`MailHandlingService.cs:258`, exécuté) et, d'après lecture, la mention « undo » effacée. Le test S5 tue le « ou » de
`ConversationRepository.cs:37` (exécuté) ; les autres mutants de cette ligne ne sont pas vérifiés.

## Les vingt plus intéressants

« Tests existants » : **vu** = rejoué contre eux pendant l'épreuve ; « d'après lecture » = non joué.

| # | Site, méthode | Ce qui a été changé | Test joint | Tests existants |
|---|---|---|---|---|
| 1 | `ConversationService.cs:89`, `GetAsync` | le nom du patient est cherché dans une pièce qui n'en a pas : il disparaît de l'en-tête | non | aucun trouvé |
| 2 | `ConversationService.cs:145`, `ReplyCheckedAsync` (4) | les destinataires choisis par le médecin sont ignorés ou mal filtrés | non | aucun trouvé |
| 3 | `ConversationService.cs:150`, `ReplyCheckedAsync` | une réponse sans destinataire n'est plus refusée | non | aucun trouvé |
| 4 | `ConversationService.cs:164`, `ReplyCheckedAsync` | les pièces jointes de la réponse sont perdues | non | vu (S1) |
| 5 | `ConversationService.cs:167`, `ReplyCheckedAsync` (« toujours ») | le message d'origine est cité même si la case est décochée | non | vu (S2) |
| 6 | `MailHandlingService.cs:259`, `UndoHandledAsync` | « Annuler » ne prévient plus les autres personnes ouvertes sur la boîte | non | aucun trouvé |
| 7 | `MailHandlingService.cs:258`, `UndoHandledAsync` (2) | la trace d'« Annuler » est supprimée, ou perd sa mention « undo » | non | suppression vue (S3), par un test d'architecture seul ; mention : aucun trouvé |
| 8 | `MailHandlingService.cs:256`, `UndoHandledAsync` | « Annuler » ne remet plus « à traiter » | non | vu (S4, variante) |
| 9 | `ConversationReplyComposer.cs:101`, `References` | une réponse à un message sans historique cite des identifiants inventés | non | aucun trouvé |
| 10 | `ConversationReplyComposer.cs:89`, `HasText` | un message seulement en HTML n'est plus cité | non | non vérifié |
| 11 | `ConversationReplyComposer.cs:93`, `Attribution` | citation sans auteur quand le correspondant n'a pas de nom affiché | non | non vérifié |
| 12 | `OnlineMailDataProvider.cs:172` et 167, 173, `EnrichWithThreadCountsAsync` | connecté, l'échange n'est plus compté si le parent est hors de la page | oui | non vu (S7) |
| 13 | `MailRepository.cs:2343`, `ComputeThreadCountsAsync` (2 sur 3) | la même chose hors ligne | oui | non vu (S8) |
| 14 | `MailRepository.cs:2585` (`First`) et 5493 (« toujours », `>= 0`), `SelectLatestPerThread` et `GetThreadFolderViewsAsync` | connecté, la lecture échoue si aucun message de l'échange n'est encore en base | non | non vérifié |
| 15 | `MailRepository.cs:5481`, `GetThreadFolderViewsAsync` | la ligne est choisie dans les autres dossiers | oui | vu (S6, variante) |
| 16 | `MailHandlingRepository.cs:105-106`, `GetThreadsAsync` (9) | brouillons et Corbeille mal reconnus : « Traité » pourrait les toucher | non | aucun trouvé sur la vraie base |
| 17 | `MailHandlingRepository.cs:116`, `GetThreadsAsync` (et au lieu de ou) | les messages plus anciens du même dossier sont oubliés | non | vu (S9) |
| 18 | `ConversationRepository.cs:37`, `GetThreadAsync` (ou au lieu de et) | un brouillon s'affiche comme un message | non | vu (S5) |
| 19 | `OnlineMailDataProvider.cs:226`, `ApplyThreadFlags` | un message seul n'est plus une ligne : invisible en mode Conversation | non | vu d'après lecture (`BothPathsAgreeOnAMonoMessage`) |
| 20 | `MailThreadHandlingRule.cs:21, 26`, `IsPredecessor` (3) | brouillon et Corbeille acceptés ; plus récent au lieu de plus ancien | non | vu d'après lecture, dans les tests d'`Application` |

`OnlineMailDataProvider.cs:273` (ligne en gras à tort) est vu aussi (S10).

## 3. Mon avis

**Méritent un test**, par priorité :
1. **N° 2 et 3** : ils décident à qui part la réponse. Un test avec destinataires choisis, un avec une adresse vide, un sans destinataire.
2. **N° 7** : un acte doit être tracé au nom de la personne (règle 14), et le test d'architecture ne vérifie ni l'auteur ni le nombre. Le test est écrit : S3 dans `FilsTestsVerts.cs.txt`.
3. **N° 16** : « Traité » ne touche ni brouillon ni Corbeille, sur la vraie base. L'épreuve le vérifie, mais elle n'est pas dans api-mail.
4. **N° 12 et 13** : test déjà écrit et joint.
5. **N° 14** : un message qui vient d'arriver ne doit pas faire échouer la liste.
6. **N° 1** : nom du patient en tête de l'échange.
7. **N° 6** : « Annuler » visible par les autres personnes.
8. **N° 9** : répondre au premier message d'un échange est courant.
9. **N° 10 et 11** : citation d'un message HTML seul, et d'un correspondant sans nom.
10. **N° 20** : quelques cas unitaires directs, peu coûteux. `ThreadMessageIds.Roots` (12) s'y prête aussi : c'est une fonction pure sans test direct.

**À vérifier par l'intégration avant d'écrire un test** : le reste de `ThreadMessageIds` (24), `ConversationRepository.cs:37 et 42`, le reste de `MailHandlingRepository`, `MailRepository.cs:5478-5493`. Ces requêtes sont traversées par les tests d'intégration, mais je n'ai rejoué que R4, S5, S6 et S9.

**Équivalents** (aucun effet observable, d'après lecture) :
- `FirstOrDefault` → `First` après un `Split` ou un groupe, qui rendent toujours un élément : `OnlineMailDataProvider.cs:161, 239`, `MailRepository.cs:2337, 2458`, `ConversationService.cs:326`.
- Raccourcis qui évitent seulement un appel : `MailHandlingService.cs:323, 328, 364`, `OnlineMailDataProvider.cs:152`, `MailRepository.cs:2524, 5455`, `ConversationRepository.cs:45`, `MailHandlingRepository.cs:94`.
- `MailRepository.cs:2668` (`Prepend`) : l'ordre ne change pas un compte. `:2532, :2571` : une racine vide n'arrive jamais jusque-là. `OnlineMailDataProvider.cs:211` (`>= 1`) : le compte vaut toujours au moins 2 à cet endroit.
- `MailHandlingService.cs:253` : tout est effacé puis remis, l'état final est le même. `:358` : chaque message a toujours son entrée.
- `ConversationRepository.cs:35` : l'échange est retrié par date ensuite.

**Sans intérêt** :
- Textes et garde-fous techniques : `MailHandlingService.cs:311`, `ConversationService.cs:177`, `ConversationReplyComposer.cs:62, 94`.
- `MailRepository.cs:2585` (`ThenBy`) : départage deux messages de même date, sans bon choix évident.
- `MailRepository.cs:4778` : conteneur IHE_XDM, hors du sujet des échanges.
- `ConversationParticipants.cs:44` : adresse vide, rare.

Les autres mutants du tableau, surtout les contrôles de vide d'`OnlineMailDataProvider.cs:155-167`, n'ont pas d'avis individuel : je les classe « non vérifié », faible priorité.
