# task-655 — Tests de l'épreuve « réglages et fonctions coupables par la plateforme »

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), api-mail `e81b534d` : `rapport.md`, `mutants.md`, `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

L'assistant IA d'une personne n'hérite pas de l'accès d'une autre, et un accès retiré l'est tout de suite. C'est le cas aujourd'hui. Mais
si une modification future le cassait, aucun test ne l'arrêterait. Cette task pose ces tests. Rien ne change à l'écran.

## Objectif

Intégrer les 8 tests verts de l'épreuve et couvrir les défauts que `mutants.md` laisse à vérifier. Score de départ : 167 mutants vus sur
297 (56,2 %), tests unitaires seuls : 18 survivants et 112 sans test unitaire.

URS = `UserSettingsRepository.cs`, AAR = `AssistantAccessRepository.cs`, dans `src/Infrastructure/Repositories/MailDb/`.

## Partie A — Tests verts à intégrer (8 méthodes, 10 cas, d'intégration)

`ReglagesTestsVerts.cs.txt`, nouveau fichier partiel de `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests` :

| Test publié (`AjoutReglages_…`) | Défaut | Effet si le code casse |
|---|---|---|
| `R2_EnLectureSeule_UnPostParLAssistantEstRefuse_EtRienNeChange` | R2, `AssistantAccessGuardMiddleware.cs` | l'assistant modifie des données |
| `R4_ChangerUnSeulReglage_NEnModifieAucunAutre` | R4, URS:223 | un choix retombe à son défaut sans signal |
| `R5_LeNiveauResteACelleQuiLAChoisi_CacheCompris` | R5, AAR:23 | l'assistant d'un délégataire hérite de l'accès du titulaire |
| `R6_UnNiveauInconnuEnBaseVautDesactive` (3 cas) | R6, AAR:83 | une valeur future ouvre un accès |
| `S2_LesChoixDAvisRelusDuCacheSontCeuxDeLaPersonne` | S2, URS:111 | ses choix d'avis disparaissent à la seconde lecture |
| `S4_SansTitulaire_UnMembreRegleLIdentiteDeLaBoite` | S4, `MailboxSenderIdentityService.cs:74` | plus personne ne peut changer l'identité |
| `S5_UnAccesRetireEstRefuseDesLaRequeteSuivante_CacheCompris` | S5, AAR:78 | l'assistant garde l'accès 30 s |
| `S6_UneIdentiteChangeeEstRelueAussitot_CacheCompris` | S6, URS:220 | l'ancien nom part encore pendant 5 min |

## Cause commune de quatre manques : le cache du banc n'a pas de mémoire

Le banc d'intégration remplace le cache par un substitut qui ne retient rien. Un réglage périmé, ou partagé entre deux personnes par le
cache, n'y paraît **jamais**. R5, S2, S5 et S6 en viennent.

- Les tests publiés utilisent un montage avec le vrai cache sur Redis (`WithRealCache`). Il est intégré comme aide **réutilisable** du
  banc, pas recopié dans chaque test.
- Le substitut du banc ordinaire ne change pas ici : le remplacer partout toucherait près de 2 000 tests.
- **Prévention** (règle d'or 1) : une consigne dans `conventions/csharp.md` : un comportement qui dépend du cache se prouve avec le vrai
  cache. Ce fichier est dans le plan de contrôle : le pousser par `lane.sh sync`, comme les autres consignes apprises.

## Partie B — À rejouer contre l'intégration, test seulement si rien ne les voit

| Site | Changement | Effet si le code casse |
|---|---|---|
| AAR:76 | transaction non validée | le niveau choisi n'est pas enregistré |
| URS:158 | clé du cache de l'identité vidée | l'identité d'une boîte servie à une autre |
| URS:173 | `==` → `!=` sur la boîte | l'identité lue est celle d'une autre ligne |
| `NotificationPreferencesFilter.cs:35` | `false` → `true` | seuls les messages urgents préviennent |
| `AssistantController.cs:84` | refus du canal inversé | l'assistant change son propre niveau |
| `AssistantController.cs:89` | contrôle du niveau affaibli | un niveau inconnu est enregistré |
| `MailboxSenderIdentityService.cs:57` | contrôle du titulaire inversé | un délégataire change l'identité du titulaire |
| `MailboxAgingThresholdsRepository.cs:60` | copie des seuils retirée | les seuils enregistrés ne changent pas |

AAR:38 et URS:214 sont visés par les tests verts R5 et S6 : confirmer qu'ils les voient.

Les autres dépôts et contrôleurs de la liste n'ont pas été rejoués : la PR le dit. **Rien à écrire** pour les textes de journal, les noms de
portée et les contrôles de null.

## Points de vigilance

- Le défaut S4 fait aussi rougir le test S6 : prouver chaque test sur **son** défaut.
- task-650 change `UserSettingsRepository.cs`. Aucun test ajouté ici ne doit affirmer ce qu'elle corrige : ligne en double, illisible ou
  vide. Si elle est mergée avant, rejouer les défauts sur le nouveau code.
- E2 et E4 sont des défauts ouverts au registre : aucun test ne doit affirmer que c'est permis.
- `FolderOperationsEndToEndTests` entière prend plus de dix minutes : viser les tests par leur nom, puis finir par la suite.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans `src/`, le
   test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les mutations exactes sont
   dans `mutation.json`.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Si un test d'intégration voit déjà le défaut, ne rien
   écrire et citer ce test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas et ne s'ajuste pas au défaut : il est
   signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation. Un mutant dont le
   code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom en anglais `Méthode_Contexte_Résultat`, sans identifiant de campagne (`R1_`, `S5_`, `AjoutReglages_`),
   espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test existant peut être renforcé plutôt que doublé. Le nombre de tests est une prévision ; la liste des **défauts à couvrir** est
   ferme.

## Hors périmètre

- **Les tests rouges** (`ReglagesTestsRouges.cs.txt`) : ceux de E3, E5, E6 et E7 partent avec task-650, celui de E1 avec task-651. Ceux de E2 et
  E4 restent dans le dossier de campagne.
- **Le générateur** : task-645.
- **Aucun code de production** : rien ne change sous `src/`.

## Definition of Done

- [ ] Partie A : les 8 tests verts (10 cas) sont intégrés, chacun rejoué sur son défaut (R2, R4, R5, R6, S2, S4, S5, S6)
- [ ] Le montage avec le vrai cache est une aide du banc, réutilisable, et n'altère pas les tests existants
- [ ] Partie B : les 8 lignes ont chacune un verdict, ainsi que AAR:38 et URS:214
- [ ] Consigne sur le cache ajoutée dans `conventions/csharp.md`
- [ ] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [ ] La PR porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y compris ceux « déjà vus
      par {test} » ou « sans objet »
- [ ] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/` (dépôt api-mail)
- [ ] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [ ] Build sans erreur, et suites entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [ ] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [ ] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR) : vert.
2. Dans `AssistantAccessRepository.cs`, retirer l'effacement du cache après un changement de niveau, relancer le test de l'accès retiré :
   il échoue. Restaurer.
3. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — qualité interne
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — patients et messages synthétiques seulement
- **Authentification PS** : non applicable — identités fictives du banc
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test
- **Interop CI-SIS** : non applicable — aucun échange réel
- **Tracé PGSSI-S** : inchangé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-650-reglages-fiables-ligne-illisible-et (task-650 en done-) → develop @9404dfa2.

- `api-mail` (pushed) : chore/hpf-task-655-tests-de-l-epreuve-reglages — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-655-tests-de-l-epreuve-reglages

## Timings

*(généré par `tools/timing/report.sh --task task-655 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 56 s | — | — | — | — |
| **Total cycle** | | **56 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
