# task-641 — Tests de l'épreuve « fils de conversation »

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-fils-conversation/` (commit `99efbf4a`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

Vous répondez à un échange : la réponse doit partir aux personnes que vous avez choisies, et à elles seules. Vous annulez un
« Traité » : votre secrétaire doit le voir, et le journal doit porter votre nom. L'application le fait aujourd'hui. Mais si une
modification future cassait ces points, aucun test ne le dirait. Cette task pose ces tests. Rien ne change à l'écran.

## Objectif

Intégrer les 3 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 240
mutants vus sur 416 (57,7 %), tests unitaires seuls.

## Partie A — Tests verts à intégrer (3 méthodes, 4 cas)

`FilsTestsVerts.cs.txt` : chaque bloc nomme la classe où il se colle. Aucun montage nouveau.

| Test publié | Classe d'accueil (`tests/mss.mail.integration.tests/`) | Défaut |
|---|---|---|
| `UndoingTheThread_IsTracedOncePerMessage_InTheNameOfThePersonWhoUndoes` | `UseCases/FolderOperationsEndToEndTests.ThreadHandling.cs` | S3, `MailHandlingService.cs:258` : trace d'« Annuler » supprimée |
| `ADraftKnownByItsFolderAloneOrItsFlagAlone_IsNotABubble` (2 cas) | `UseCases/ConversationEndToEndTests.cs` | S5, `ConversationRepository.cs:37` : un brouillon s'affiche comme un message |
| `BothPathsCountTheThreadOfAReplyWithoutReferences_WhenItsParentIsOutsideThePage` | `Repository/ThreadCountConvergenceTests.cs` | S7, `OnlineMailDataProvider.cs:172`, et S8, `MailRepository.cs:2343`, l'un **puis** l'autre |

## Partie B — Tests à écrire, par priorité (11 prévus)

| # | Site | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | `ConversationService.cs:145` (4 mutants) | la réponse part aux destinataires **choisis** par le médecin, pas à tous les participants | 1 |
| 2 | `ConversationService.cs:145` | une adresse vide dans la liste choisie est ignorée, les autres reçoivent la réponse | 1 |
| 3 | `ConversationService.cs:150` | sans aucun destinataire, la réponse est refusée (400) et rien ne part | 1 |
| 4 | `MailHandlingRepository.cs:105-106` (9 mutants) | « Traité » ne touche ni un brouillon (reconnu par son drapeau, ou par son dossier) ni un message en Corbeille, sur la vraie base. Règle 3 d'abord | 1 (3 cas) |
| 5 | `MailRepository.cs:2585` (`FirstOrDefault` → `First`) et `5493` (« toujours », `>= 0`) | connecté, la liste se lit même si aucun message de l'échange n'est encore en base | 1 |
| 6 | `ConversationService.cs:89` | le nom du patient est en tête de l'échange quand la dernière pièce jointe n'en porte pas mais qu'une autre en porte un | 1 |
| 7 | `MailHandlingService.cs:259` | « Annuler » prévient les autres personnes ouvertes sur la boîte | 1 |
| 8 | `ConversationReplyComposer.cs:101` | répondre au premier message d'un échange ne cite que ce message, sans identifiant inventé | 1 |
| 9 | `MailThreadHandlingRule.cs:21` (2), `23`, `26` | un brouillon et un message en Corbeille ne sont pas des précédents ; un message plus ancien l'est, un plus récent ne l'est pas. À ajouter à `MailThreadHandlingRuleTests` | 1 (4 cas) |
| 10 | `ThreadMessageIds.cs`, `Roots` (12 mutants : 74 à 102) | fonction pure sans test direct : deux messages liés de proche en proche ont la même racine, deux échanges sans lien en ont deux, avec ou sans chevrons, un identifiant inconnu est sa propre racine | 2 |

**À vérifier en intégration, test seulement si rien ne le voit** : le reste de `ThreadMessageIds` (24),
`ConversationRepository.cs:37` et `42`, le reste de `MailHandlingRepository`, `MailRepository.cs:5478-5493`.

**Traité ailleurs** : `ConversationReplyComposer.cs:89` et `93` (message sans texte, correspondant sans nom) sont dans task-642.
**Rien à écrire** pour les mutants classés équivalents ou sans intérêt dans `mutants.md` § 3.

## Points de vigilance

- `ThreadMessageIds` est interne : `InternalsVisibleTo` le rend déjà visible d'`infrastructure.tests` et d'`integration.tests`.
- Un sabotage se tire sur la même durée et avec les mêmes tests que le tir sain.
- Le constat E1 (identifiant contenu dans un autre) touche la même recherche que la ligne 10. Le cas « 12@labo » dans
  « 112@labo » est un défaut connu de `CollectAsync` : ne pas l'affirmer ici, dans un sens ni dans l'autre.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans
   `src/`, le test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les
   mutations exactes (avant, après) sont dans `mutation.json`. Pour les tests unitaires, une passe Stryker ciblée sur les
   lignes et les classes de tests liées vaut preuve, si elle nomme le mutant comme tué.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Avant d'écrire un test pour un mutant d'une
   requête en base, le rejouer contre les tests d'intégration proches. S'il y est déjà vu, ne rien écrire et citer le test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas, ne se contourne pas et ne
   s'ajuste pas au défaut : il est signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation, pas par
   la ligne. Un mutant dont le code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom de test en anglais `Méthode_Contexte_Résultat`, pas de `S3`, `Ajout_` ni `Ajoute_` dans les
   noms, espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test peut couvrir plusieurs mutants, et un test existant peut être renforcé plutôt que doublé. Le nombre de tests
   ci-dessous est une prévision ; la liste des **défauts à couvrir**, elle, est ferme.

## Hors périmètre

- **Les tests rouges** (`*TestsRouges.cs.txt`) ne s'intègrent pas ici : ils partent avec la task corrective de leur constat. Cette
  campagne n'en a publié aucun, E1 à E10 sont prouvés par leurs graines.
- **Les constats E1 à E10 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.

## Definition of Done

- [ ] Partie A : les 3 tests verts sont dans leur classe, chacun rejoué sur son défaut (S3, S5, S7, S8)
- [ ] Partie B : les 10 lignes sont couvertes, dans l'ordre du tableau
- [ ] Les mutants « à vérifier en intégration » ont chacun un verdict : vu par {test}, test ajouté, ou sans objet
- [ ] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [ ] La PR api-mail porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y
      compris ceux « déjà vus par {test} » ou « sans objet »
- [ ] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`
- [ ] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [ ] Build sans erreur, et suites existantes entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [ ] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [ ] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.domain.tests --filter "FullyQualifiedName~MailThreadHandlingRuleTests"` : vert.
2. `dotnet test tests/mss.mail.integration.tests --filter "FullyQualifiedName~ThreadCountConvergenceTests|FullyQualifiedName~UndoingTheThread|FullyQualifiedName~ADraftKnownByItsFolderAlone"` : vert.
3. Dans `MailHandlingService.cs`, retirer l'appel qui prévient les autres personnes à l'annulation (ligne 259), relancer le
   test de la ligne 7 : il échoue. Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — un test vérifie que la trace d'« Annuler » porte la personne réelle (règle 14).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.
