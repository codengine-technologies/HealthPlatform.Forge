# task-642 — Tests de l'épreuve « rédaction »

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-redaction/` (commit `a9ebf5b6`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

Vous enregistrez un brouillon avec un confrère en copie, vous changez votre signature, vous répondez à un message sans nom
d'expéditeur. Tout cela marche. Mais l'épreuve a montré que l'on pouvait perdre la copie ou garder l'ancienne signature sans
qu'aucun test ne s'en aperçoive. Cette task pose ces garde-fous. Rien ne change à l'écran.

## Objectif

Intégrer les 8 tests verts de l'épreuve, avec leur montage, et couvrir les défauts que `mutants.md` juge dignes d'un test.
Score de départ : 523 mutants vus sur 672 (77,8 %), tests unitaires seuls. Sur les 149 non vus, 76 méritent un test : 10 sont
tués par les tests publiés, **66 restent à couvrir**.

## Partie A — Tests verts à intégrer (8 méthodes, 10 défauts)

`RedactionTestsVerts.cs.txt`, projet `tests/mss.mail.integration.tests` :

| Test publié (`Ajoute_…`) | Défaut |
|---|---|
| `S1_S2_S3_un_brouillon_envoye_garde_sa_copie_son_fil_et_sa_version_texte` | `DraftService.cs:440`, `449`, `445` |
| `S4_un_brouillon_rouvert_garde_ses_destinataires_en_copie` | `DraftService.cs:493` |
| `S5_sans_signature_enregistree_la_signature_d_une_autre_personne_ne_sert_pas` | `MailSignatureRepository.cs:67` (« et » → « ou ») |
| `S6_la_premiere_signature_devient_celle_par_defaut` | `SignatureController.cs:111` |
| `S7_une_signature_modifiee_est_relue_modifiee` | `MailSignatureRepository.cs:116` |
| `S8_une_signature_supprimee_ne_revient_pas` | `SignatureController.cs:175` |
| `S9_la_citation_nomme_un_confrere_sans_nom_affiche_par_son_adresse` | `ConversationReplyComposer.cs:93` |
| `S10_un_modele_garde_son_objet_et_sa_categorie` | `MailTemplateController.cs:124` |

**Montage** : ces tests sont une partie de la classe `EpreuveRedaction` et ne compilent pas seuls. Reprendre
d'`EpreuveRedaction.cs.txt` ce dont ils se servent (démarrage de la boîte, `Boite`, `Personne`, lecture chez le destinataire,
signatures, texte affiché) dans un **montage à part**, réutilisable : task-645 y branchera le générateur. Les deux tirages au hasard
(`Ecrire_enregistrer_envoyer`, `Modeles_et_signatures`), leurs générateurs et le kit `Epreuve` / `Cas` n'entrent pas ici.

## Partie B — Tests à écrire, par priorité (20 prévus)

Q = `src/Domain/Rules/ConversationQuoteSplitter.cs`, T = `src/Application/Helpers/ConversationText.cs`,
C = `src/Application/Helpers/ConversationReplyComposer.cs`. Ces trois fichiers sont des fonctions pures : tests **unitaires**.

| # | Sites | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | Q:206 (3), Q:221 | un message dont la **dernière ligne** commence par « Le » ou « On », ou qui s'arrête sur un bloc « De, Envoyé, À, Objet », se lit sans erreur et garde son texte | 1 (3 cas) |
| 2 | Q:225, Q:246 | l'historique reste reconnu et replié avec un « Cc » en noms seuls au milieu des en-têtes, et avec une ligne vide en tête de citation | 1 (2 cas) |
| 3 | Q:25 (6) | une ligne est visible ou repliée au bon endroit : avant et à la fin du corps, au début, dans et après la signature, et quand rien n'est replié | 1 (6 cas) |
| 4 | T:175 (2) | un texte écrit **sous** une citation n'est pas pris pour du texte cité | 1 |
| 5 | T:109, 151, 152, 153 (2) | la dernière ligne sans balise de paragraphe est gardée ; un message qui commence ou finit par des lignes vides garde tout son texte | 1 (3 cas) |
| 6 | T:118 (2), 119, 121 | deux paragraphes restent séparés par une ligne vide, et plusieurs lignes vides n'en font qu'une | 1 |
| 7 | T:189, 113, 187, 220, 226 | le texte de la signature d'un confrère est gardé ; avec deux signatures, c'est la première qui est repérée, chacune sur ses lignes | 1 (2 cas) |
| 8 | T:168, 171, 177, 200, 209 | retour à la ligne, citation, bloc et en-tête de tableau commencent et finissent sur leur propre ligne ou cellule | 1 (5 cas) |
| 9 | C:160, C:176 | la citation mise en forme est bien fermée, son début est lisible, et les guillemets du médecin sont gardés | 1 |
| 10 | C:89 | un message sans texte, seulement une image, est cité | 1 |
| 11 | Q:241, Q:271 (`+ 1` → `- 1`) | « Date : contrôle le 12 mars » n'est pas un en-tête ; un message qui commence par « De : » se lit sans erreur | 1 (2 cas) |
| 12 | `DraftService.cs:441`, `494` | la copie cachée survit à la réouverture et à l'envoi d'un brouillon | 1 |
| 13 | `DraftService.cs:439`, `443`, `450`, `495` | destinataires, corps, références et version texte aussi | renforcer S1 et S4 |
| 14 | `DraftService.cs:146` | l'enregistrement réussi d'un brouillon est un succès au journal, au nom de son auteur (règle 14) | 1 |
| 15 | `SmtpService.cs:457` | un PDF joint part avec son type | 1 |
| 16 | `SmtpService.cs:412`, `418`, `421`, `431`, `446` | le destinataire voit les noms affichés de l'expéditeur, du destinataire et de la copie, et la version texte est là, avec ou sans pièce jointe | 1 (2 cas) |
| 17 | `MailTemplateRepository.cs:93`, `MailTemplateController.cs:123`, `153`, `154`, `184` | cycle de vie d'un modèle : créé, relu, modifié (objet, catégorie et contenu), supprimé, il ne revient pas | 1 |
| 18 | `MailTemplateController.cs:143` | une modification invalide est refusée (400) et le modèle ne change pas | 1 |
| 19 | `SignatureController.cs:197`, `MailSignatureRepository.cs:163`, `51` | la signature choisie par défaut le devient, elle seule, et elle est en tête de liste | 1 |
| 20 | `MailSignatureRepository.cs:52`, `67` (propriétaire inversé) | une personne ne voit et n'envoie que **ses** signatures, sur une boîte partagée où deux personnes en ont (règle 14) | 1 |
| 21 | `MailSignatureRepository.cs:98`, `130`, `133`, `134` | supprimer une signature parmi deux enlève celle-là et garde l'autre, après relecture en base | 1 |

**Rien à écrire** pour les 73 mutants classés équivalents ou sans intérêt dans `mutants.md` § 3c. Exception : `C:101` y figure,
mais la campagne « fils de conversation » le juge utile ; il est dans task-641.

## Points de vigilance

- **E9 est une course** (deux premières signatures créées en même temps) : ce n'est **pas** un test vert. Ne pas l'intégrer, ne
  pas écrire de test simultané ici.
- **E1 et E2** : `SmtpServiceCoverageTests` affirme aujourd'hui l'ajout automatique de la signature, que leur correctif changera.
  N'ajouter aucun test qui fige cet ajout.
- **E4, E5 et E10** touchent la version texte. Les tests 13 et 16 affirment qu'une version texte donnée arrive, pas ce que le web
  ou le mobile y mettent.
- S5 : le test existant ne rougit que grâce aux lignes laissées par d'autres tests. Utiliser des personnes neuves à chaque test.
- Le montage doit poser les mêmes filtres que l'application : sans eux, l'épreuve a vu une « signature refusée » qui n'existait pas.
- Le stockage des signatures et des modèles : vérifier l'intégration avant d'écrire (règle 3). S2, S5, S8 et S10 y étaient déjà vus.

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

- **Les tests rouges** (`RedactionTestsRouges.cs.txt` : E1, E2, E3, E4, E5 et E9) ne s'intègrent pas ici : ils partent avec la
  task corrective de leur constat.
- **Les constats E1 à E10 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.
- **Le tableau cité qui perd ses cellules sur le web** : défaut de client-angular, signalé dans le rapport, hors d'api-mail.

## Definition of Done

- [x] Partie A : les 8 tests verts et leur montage sont dans `integration.tests`, chacun rejoué sur chacun de ses défauts (S1 à S10)
- [x] Partie B : les 21 lignes sont couvertes ; les 66 mutants listés ont chacun un verdict (tué par {test}, déjà vu par {test}, sans objet)
- [x] Le montage ne contient ni tirage au hasard, ni référence au kit `Epreuve`, et la suite `integration` ne dure pas plus d'une minute de plus
- [x] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [x] La PR api-mail porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y
      compris ceux « déjà vus par {test} » ou « sans objet »
- [x] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`
- [x] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [x] Build sans erreur, et suites existantes entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [x] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [x] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.domain.tests` et `dotnet test tests/mss.mail.application.tests --filter "FullyQualifiedName~Conversation|FullyQualifiedName~ReplyQuotes"` : verts.
2. `dotnet test tests/mss.mail.integration.tests` filtré sur les classes ajoutées (noms dans la PR) : vert.
3. Dans `DraftService.cs`, retirer la copie (`Cc`) du message construit à l'envoi (ligne 440), relancer le premier test de la
   partie A : il échoue sur la copie. Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — un test vérifie que l'enregistrement d'un brouillon est tracé comme un succès, au nom de son auteur.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.

## Branches
- `api-mail` (pushed) : chore/hpf-task-642-tests-de-l-epreuve-redaction — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-642-tests-de-l-epreuve-redaction

## Develop log

- **api-mail** (`chore/hpf-task-642-tests-de-l-epreuve-redaction`) : `9173b1fd` (tests), `b4933ebc` (passe qualité et copie cachée nommée). 6 fichiers, tous sous `tests/`.
- **Montage** : `UseCases/DraftingMailbox.cs`, séparé et réutilisable (task-645). Mêmes filtres MVC que `Program.cs`, sans tirage au hasard ni kit `Epreuve`. L'auteur de chaque requête se choisit par `Current`, un délégataire neuf au départ.
- **Tests d'intégration** : `DraftingEndToEndTests` (6 méthodes, 7 cas), `SignaturesAndTemplatesEndToEndTests` (6), et `AuditImputationIntegrationTests.ADraftUpdatedByTheDelegate_…`. **Tests unitaires** : 5 méthodes dans `ConversationRulesTests`, 7 dans `ConversationHelpersTests`.
- **Méthode de la preuve rouge** : les 76 mutants sont compilés ensemble dans une copie jetable (`git worktree`), chacun activé par une variable d'environnement. `src/` d'api-mail n'a jamais été modifié. Sans mutant actif, les mêmes tests sont verts dans cette copie. Les 37 mutants d'intégration couverts par un test ajouté ont été rejoués après la passe qualité : 37 rouges.
- **Tests existants d'abord (règle 3)** : les 38 mutants hors fonctions pures ont été rejoués contre les tests d'intégration proches (42 tests). 11 y étaient déjà vus. La ligne 18 l'est entièrement : aucun test écrit, le test existant est cité. Les 10 autres sont couverts au passage par un test que la task demande pour un autre défaut.
- **Écart avec la task** : la ligne 20 n'a pas de test à elle. Ses deux mutants étaient déjà vus, et le test de S5 a été renforcé (la liste d'une personne neuve est vide alors qu'une autre a une signature).
- **Constat, pas un test** : `SmtpService.cs:421` porte le nom de la **copie cachée**, invisible du destinataire. Il se lit dans la copie rangée dans « Envoyés », où le test le vérifie.
- **Aucun test ajouté n'échoue sur le code actuel** : rien à signaler au titre de la règle 4.
- **Validation** : build 0 erreur, 0 avertissement. `domain` 446, `application` 5 286 (1 ignoré), `infrastructure` 799, `api` 1 600, `integration` 1 970 (19 ignorés), 0 échec. Les ignorés existaient : aucun `Skip` ajouté. Intégration jouée en 4 lots disjoints.
- **Fragilité vue** : deux tests de durée de `HtmlBodySanitizerAllowlistTests` ont échoué une fois, machine saturée par les preuves en parallèle. Verts en suite complète jouée seule. Non touchés.
- **Durée ajoutée** à la suite `integration` : 15 s cumulées. **Trois passages de suite** des tests ajoutés : verts.
- **Passe qualité** : appliqués, `BenchImap.AppendManyAsync` et `BenchImap.NewMessage` au lieu d'une session IMAP et d'un message composés à la main, démarrage commun dans le montage, membre inutilisé retiré. Non appliqués : la configuration MVC et le provisionnement partagés avec d'autres suites (hors du diff), la fusion des théories (chaque nom dit un comportement).
- Contrat : sans objet (tests seulement). Aide : sans objet. frontend-design : sans objet. Serena : non utilisé (aucun code de production modifié, donc aucun appelant à chercher), git grep.

### Défaut → test → preuve rouge

`S1` à `S10` : partie A. `1` à `21` : lignes de la partie B. Numéros de ligne à `e81b534d`.

| Ligne | Défaut remis | Test | Preuve rouge |
|---|---|---|---|
| S1 | `DraftService.cs:440` copie perdue à l'envoi du brouillon | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | `Assert.Equal()` : liste différente de celle attendue |
| S2 | `DraftService.cs:449` `In-Reply-To` perdu | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | `Assert.Equal()` : attendu `"<origine-t642@essai.test>"`, lu `"<>"` (déjà vu aussi par `AReplySentFromItsDraft_IsRecordedTheSameWay`) |
| S3 | `DraftService.cs:445` version texte perdue | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | `Assert.Equal()` : attendu `"Version texte"`, lu `null` |
| S4 | `DraftService.cs:493` copie perdue à la réouverture | `ReadDraft_WithACopy_RestoresTheRecipientsAndTheTextVersion` | `Assert.Equal()` : liste différente de celle attendue |
| S5 | `MailSignatureRepository.cs:67` « et » → « ou » : signature d'une autre personne | `SendMail_ByAPersonWithoutSignature_NeitherListsNorCarriesTheOneOfAnotherPerson` | `Assert.Equal()` : attendu `"Bonjour"`, lu `"Bonjour Gardée"` (déjà vu aussi par `GetDefaultAsyncShouldReturnDefaultSignature`) |
| S6 | `SignatureController.cs:111` première signature pas par défaut | `CreateSignature_TheFirstOne_BecomesTheDefault` | `Assert.True()` : attendu `True`, lu `False` |
| S7 | `MailSignatureRepository.cs:116` modification non enregistrée | `UpdateSignature_IsReadBackUpdated` | `Assert.Equal()` : attendu `("Après", "<p>Après</p>")`, lu `("Avant", "<p>Avant</p>")` |
| S8 | `SignatureController.cs:175` suppression non faite | `DeleteSignature_AmongTwo_RemovesThatOneAndKeepsTheOther` | `Assert.Equal()` : liste différente de celle attendue |
| S9 | `ConversationReplyComposer.cs:93` adresse absente de la citation | `ReplyInTheThread_ToASenderWithoutName_QuotesTheAddress` | `Assert.Contains()` |
| S10 | `MailTemplateController.cs:124` objet perdu à la création | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.Equal()` : attendu `("Modèle …", "Suivi", "Votre bilan", "<p>Avant</p>")`, lu `("Modèle …", "Suivi", "", "<p>Avant</p>")` (déjà vu aussi par `ATemplateWithoutNameOrBeyondItsColumns_…`) |
| 1 | `ConversationQuoteSplitter.cs:206` `&&` → `\|\|` | `Split_AMessageEndingOnTheStartOfAnIntroduction_KeepsItsText` | `ArgumentOutOfRangeException` à la lecture |
| 1 | `ConversationQuoteSplitter.cs:206` `<` → `<=` | `Split_AMessageEndingOnTheStartOfAnIntroduction_KeepsItsText` | `ArgumentOutOfRangeException` à la lecture |
| 1 | `ConversationQuoteSplitter.cs:206` `index + 1` → `- 1` | `Split_AMessageEndingOnTheStartOfAnIntroduction_KeepsItsText` | `ArgumentOutOfRangeException` à la lecture |
| 1 | `ConversationQuoteSplitter.cs:221` `<` → `<=` | `Split_AMessageEndingOnTheStartOfAnIntroduction_KeepsItsText` | `ArgumentOutOfRangeException` à la lecture |
| 2 | `ConversationQuoteSplitter.cs:225` `&&` → `\|\|` | `Split_AHistoryWithACopyByNameOrALeadingBlankLine_StillFolds` | `Assert.Equal()` : attendu `("Avec plaisir.", True, True)`, lu `("Avec plaisir.\n\nDe : Dr Moreau\nEnvoyé : lundi 16 no"···, False, False)` |
| 2 | `ConversationQuoteSplitter.cs:246` `<` → `>` | `Split_AHistoryWithACopyByNameOrALeadingBlankLine_StillFolds` | `Assert.Equal()` : attendu `("Avec plaisir.", True, True)`, lu `("Avec plaisir.\n\n>\n> Le 16/11/2026 à 09:00, Dr Morea"···, False, False)` |
| 3 | `ConversationQuoteSplitter.cs:25` `!HasFolded` inversé | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `False`, lu `True` |
| 3 | `ConversationQuoteSplitter.cs:25` `line > BodyEnd` | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `True`, lu `False` |
| 3 | `ConversationQuoteSplitter.cs:25` `line <= BodyEnd` | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `False`, lu `True` |
| 3 | `ConversationQuoteSplitter.cs:25` `line < s.Start` | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `False`, lu `True` |
| 3 | `ConversationQuoteSplitter.cs:25` `line > s.End` | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `True`, lu `False` |
| 3 | `ConversationQuoteSplitter.cs:25` `line <= s.End` | `Shows_ALineOfAFoldedMessage_OnlyInTheBodyOutsideTheSignature` | `Assert.Equal()` : attendu `True`, lu `False` |
| 4 | `ConversationText.cs:175` profondeur de citation non rendue | `Text_WrittenUnderAQuote_IsNotQuoted` | `Assert.Equal()` : attendu `"> Le bilan est normal.\nJe la revois en mars."`, lu `"> Le bilan est normal.\n> Je la revois en mars."` |
| 4 | `ConversationText.cs:175` `--` → `++` | `Text_WrittenUnderAQuote_IsNotQuoted` | `Assert.Equal()` : attendu `"> Le bilan est normal.\nJe la revois en mars."`, lu `"> Le bilan est normal.\n> > Je la revois en mars."` |
| 5 | `ConversationText.cs:109` dernière ligne non rendue | `Text_AtTheEdgesOfTheMessage_KeepsEveryWordAndNoBlankLine` | `Assert.Equal()` : attendu `"Bonjour\nà demain"`, lu `"Bonjour"` |
| 5 | `ConversationText.cs:151` `>` → `>=` | `Text_AtTheEdgesOfTheMessage_KeepsEveryWordAndNoBlankLine` | `Assert.Equal()` : attendu `"Bonjour"`, lu `"\nBonjour"` |
| 5 | `ConversationText.cs:152` `>` → `>=` | `Text_AtTheEdgesOfTheMessage_KeepsEveryWordAndNoBlankLine` | `Assert.Equal()` : attendu `"Bonjour"`, lu `"Bonjour\n"` |
| 5 | `ConversationText.cs:153` `first < 0` → `> 0` | `Text_AtTheEdgesOfTheMessage_KeepsEveryWordAndNoBlankLine` | `Assert.Equal()` : attendu `"Bonjour"`, lu `""` |
| 5 | `ConversationText.cs:153` `last - first` → `+` | `Text_AtTheEdgesOfTheMessage_KeepsEveryWordAndNoBlankLine` | `Assert.Equal()` : attendu `"Bonjour\nà demain"`, lu `"Bonjour\nà demain\n"` |
| 6 | `ConversationText.cs:118` ligne vide non comptée | `Text_BlankLinesBetweenParagraphs_AreReducedToOne` | `Assert.Equal()` : attendu `"Un\n\nDeux\n\nTrois"`, lu `"Un\n\nDeux\n\n\n\nTrois"` |
| 6 | `ConversationText.cs:118` `blank + 1` → `- 1` | `Text_BlankLinesBetweenParagraphs_AreReducedToOne` | `Assert.Equal()` : attendu `"Un\n\nDeux\n\nTrois"`, lu `"Un\n\nDeux\n\n\n\nTrois"` |
| 6 | `ConversationText.cs:119` `> 1` → `>= 1` | `Text_BlankLinesBetweenParagraphs_AreReducedToOne` | `Assert.Equal()` : attendu `"Un\n\nDeux\n\nTrois"`, lu `"Un\nDeux\nTrois"` |
| 6 | `ConversationText.cs:121` `continue` retiré | `Text_BlankLinesBetweenParagraphs_AreReducedToOne` | `Assert.Equal()` : attendu `"Un\n\nDeux\n\nTrois"`, lu `"Un\n\nDeux\n\n\n\nTrois"` |
| 7 | `ConversationText.cs:189` texte de la signature non lu | `Text_TwoSignatures_KeepTheirTextOnTheirOwnLines_AndTheFirstIsReported` | `Assert.Equal()` : attendu `("Bien reçu\nDr Martin\nPS : à jeun\nCabinet", SignatureRange { Start = 1, End = 2 })`, lu `("Bien reçu\nPS : à jeun", null)` |
| 7 | `ConversationText.cs:113` `Min()` → `Max()` | `Text_TwoSignatures_KeepTheirTextOnTheirOwnLines_AndTheFirstIsReported` | `Assert.Equal()` : attendu `("Bien reçu\n-- \nDr Martin\nPS : à jeun\n-- \nCabinet", SignatureRange { Start = 1, End =…`, lu `("Bien reçu\n-- \nDr Martin\nPS : à jeun\n-- \nCabinet", Signature` |
| 7 | `ConversationText.cs:187` saut avant la signature retiré | `Text_TwoSignatures_KeepTheirTextOnTheirOwnLines_AndTheFirstIsReported` | `Assert.Equal()` : attendu `("Bien reçu\nDr Martin\nPS : à jeun\nCabinet", SignatureRange { Start = 1, End = 2 })`, lu `("Bien reçuDr Martin\nPS : à jeun\nCabinet", SignatureRange { Start = 0, End` |
| 7 | `ConversationText.cs:220` saut au début de la signature retiré | `Text_TwoSignatures_KeepTheirTextOnTheirOwnLines_AndTheFirstIsReported` | `Assert.Equal()` : attendu `("Bien reçu\n-- \nDr Martin\nPS : à jeun\n-- \nCabinet", SignatureRange { Start = 1, End =…`, lu `("-- \nBien reçuDr Martin\n-- \nPS : à jeunCabinet", SignatureRang` |
| 7 | `ConversationText.cs:226` saut à la fin de la signature retiré | `Text_TwoSignatures_KeepTheirTextOnTheirOwnLines_AndTheFirstIsReported` | `Assert.Equal()` : attendu `("Bien reçu\n-- \nDr Martin\nPS : à jeun\n-- \nCabinet", SignatureRange { Start = 1, End =…`, lu `("Bien reçu\n-- \nDr MartinPS : à jeun\n-- \nCabinet", SignatureRa` |
| 8 | `ConversationText.cs:168` `force: true` → `false` | `Text_EachBreakQuoteBlockAndHeaderCell_StartsAndEndsOnItsOwn` | `Assert.Equal()` : attendu `"Un\n\nDeux"`, lu `"Un\nDeux"` |
| 8 | `ConversationText.cs:171` saut avant la citation retiré | `Text_EachBreakQuoteBlockAndHeaderCell_StartsAndEndsOnItsOwn` | `Assert.Equal()` : attendu `"Voir :\n> cité"`, lu `"> Voir :cité"` |
| 8 | `ConversationText.cs:177` cellule `th` non séparée | `Text_EachBreakQuoteBlockAndHeaderCell_StartsAndEndsOnItsOwn` | `Assert.Equal()` : attendu `"Na K"`, lu `"NaK"` |
| 8 | `ConversationText.cs:200` saut avant le bloc retiré | `Text_EachBreakQuoteBlockAndHeaderCell_StartsAndEndsOnItsOwn` | `Assert.Equal()` : attendu `"Voir :\nparagraphe"`, lu `"Voir :paragraphe"` |
| 8 | `ConversationText.cs:209` saut après le bloc retiré | `Text_EachBreakQuoteBlockAndHeaderCell_StartsAndEndsOnItsOwn` | `Assert.Equal()` : attendu `"paragraphe\nsuite"`, lu `"paragraphesuite"` |
| 9 | `ConversationReplyComposer.cs:160` balise ouvrante non fermée | `Compose_TheFormattedQuote_IsReadableFromItsFirstWord_AndKeepsTheQuotationMarks` | `Assert.Equal()` : attendu `"Le 16/11/2026 à 09:30, Dr Moreau a écrit :Signe "d"···`, lu `null` |
| 9 | `ConversationReplyComposer.cs:176` guillemets effacés | `Compose_TheFormattedQuote_IsReadableFromItsFirstWord_AndKeepsTheQuotationMarks` | `Assert.Equal()` : attendu `"Elle se dit "fatiguée"."`, lu `"Elle se dit fatiguée."` |
| 10 | `ConversationReplyComposer.cs:89` message sans texte non cité | `Compose_AMessageThatIsOnlyAnImage_IsQuoted` | `Assert.NotNull()` |
| 11 | `ConversationQuoteSplitter.cs:241` date non exigée | `Split_LabelledLinesOfTheAuthor_AreNotAHeaderBlock` | `Assert.Equal()` : attendu `("Bonjour,\nDe : 10 mg à 5 mg\nDate : contrôle le 12 m"···, False, False)`, lu `("Bonjour,", True, True)` |
| 11 | `ConversationQuoteSplitter.cs:271` `index + 1` → `- 1` | `Split_LabelledLinesOfTheAuthor_AreNotAHeaderBlock` | `ArgumentOutOfRangeException` à la lecture |
| 12 | `DraftService.cs:441` copie cachée perdue à l'envoi | `BlindCopy_OfADraft_SurvivesReopeningAndSending` | `Assert.Single()` |
| 12 | `DraftService.cs:494` copie cachée perdue à la réouverture | `BlindCopy_OfADraft_SurvivesReopeningAndSending` | `Assert.Equal()` : liste différente de celle attendue |
| 13 | `DraftService.cs:439` destinataires perdus | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | « Attendu 200, reçu 400 » à l'envoi (déjà vu aussi par `ADraftWithAPdf_SentAfterItWasSaved_…`) |
| 13 | `DraftService.cs:443` corps perdu | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | `Assert.Equal()` (deux assertions) : attendu `"Version texte"`, lu `""` |
| 13 | `DraftService.cs:450` références perdues | `SendDraft_WithACopyAndAThread_DeliversEverythingTheDraftHeld` | `Assert.Equal()` : attendu `"<premier-t642@essai.test> <origine-t642@essai.test"···`, lu `""` |
| 13 | `DraftService.cs:495` version texte perdue à la réouverture | `ReadDraft_WithACopy_RestoresTheRecipientsAndTheTextVersion` | `Assert.Equal()` : attendu `"Version texte"`, lu `""` |
| 14 | `DraftService.cs:146` échec écrit au journal | `ADraftUpdatedByTheDelegate_IsASuccessInTheJournal_ImputedToTheDelegate` | `Assert.True()` : attendu `True`, lu `False` |
| 15 | `SmtpService.cs:457` type de la pièce perdu | `SendMail_WithAPdf_DeliversItWithItsType` | `Assert.Equal()` : attendu `"application/pdf"`, lu `"application/octet-stream"` |
| 16 | `SmtpService.cs:412` nom de l'expéditeur perdu | `SendMail_WithNamedPeople_DeliversTheNamesAndTheTextVersion` | `Assert.Equal()` : attendu `"DR_Camille_TITULAIRE"`, lu `""` |
| 16 | `SmtpService.cs:418` nom en copie perdu | `SendMail_WithNamedPeople_DeliversTheNamesAndTheTextVersion` | `Assert.Equal()` : attendu `"Secrétariat, cardiologie"`, lu `""` |
| 16 | `SmtpService.cs:421` nom en copie cachée perdu, lu dans « Envoyés » | `SendMail_WithNamedPeople_DeliversTheNamesAndTheTextVersion` | `Assert.Equal()` : attendu `"Dr Caché"`, lu `""` |
| 16 | `SmtpService.cs:431` version texte perdue | `SendMail_WithNamedPeople_DeliversTheNamesAndTheTextVersion` | `Assert.Equal()` : attendu `"Bonjour"`, lu `null` |
| 16 | `SmtpService.cs:446` version texte jamais posée | `SendMail_WithNamedPeople_DeliversTheNamesAndTheTextVersion` | `Assert.Equal()` : attendu `"Bonjour"`, lu `null` |
| 17 | `MailTemplateRepository.cs:93` modification non enregistrée | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.Equal()` : attendu `("Modèle …", "Contrôle", "Votre contrôle", "<p>Après</p>")`, lu `("Modèle …", "Suivi", "Votre bilan", "<p>` |
| 17 | `MailTemplateController.cs:123` catégorie perdue à la création | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.Equal()` : attendu `("Modèle …", "Suivi", "Votre bilan", "<p>Avant</p>")`, lu `("Modèle …", "", "Votre bilan", "<p>Avant</p>")` |
| 17 | `MailTemplateController.cs:153` catégorie perdue à la modification | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.Equal()` : attendu `("Modèle …", "Contrôle", "Votre contrôle", "<p>Après</p>")`, lu `("Modèle …", "", "Votre contrôle", "<p>Ap` |
| 17 | `MailTemplateController.cs:154` objet perdu à la modification | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.Equal()` : attendu `("Modèle …", "Contrôle", "Votre contrôle", "<p>Après</p>")`, lu `("Modèle …", "Contrôle", "", "<p>Après</p` |
| 17 | `MailTemplateController.cs:184` suppression non faite | `Template_CreatedThenUpdatedThenDeleted_IsReadBackAtEachStep` | `Assert.DoesNotContain()` |
| 18 | `MailTemplateController.cs:143` contrôle de la modification retiré | déjà vu par `ATemplateWithoutNameOrBeyondItsColumns_Is400ProblemJson_AndNothingIsStoredOrChanged` | `Assert.Equal()` : attendu `BadRequest`, lu `OK` |
| 19 | `SignatureController.cs:197` choix non fait | `SetDefaultSignature_MakesItTheOnlyDefault_AndTheFirstOfTheList` | `Assert.Equal()` : liste différente de celle attendue |
| 19 | `MailSignatureRepository.cs:163` choix non enregistré | `SetDefaultSignature_MakesItTheOnlyDefault_AndTheFirstOfTheList` | `Assert.Equal()` : liste différente de celle attendue |
| 19 | `MailSignatureRepository.cs:51` tri inversé | `SetDefaultSignature_MakesItTheOnlyDefault_AndTheFirstOfTheList` | `Assert.Equal()` : liste différente de celle attendue |
| 20 | `MailSignatureRepository.cs:52` propriétaire inversé (liste) | `SendMail_ByAPersonWithoutSignature_NeitherListsNorCarriesTheOneOfAnotherPerson` | `Assert.Empty()` (déjà vu aussi par `TrappedContentAlreadyStored_IsReadBackSanitized_ByEveryRoute`) |
| 20 | `MailSignatureRepository.cs:67` propriétaire inversé (défaut) | `SendMail_ByAPersonWithoutSignature_NeitherListsNorCarriesTheOneOfAnotherPerson` | `Assert.Equal()` : attendu `"Bonjour"`, lu `"Bonjour Gardée"` (déjà vu aussi par `TrappedContentAlreadyStored_IsReadBackSanitized_ByEveryRoute`) |
| 21 | `MailSignatureRepository.cs:98` création non enregistrée | `DeleteSignature_AmongTwo_RemovesThatOneAndKeepsTheOther` | `Assert.Equal()` : attendu `2`, lu `0` (déjà vu aussi par `UpdateAsyncShouldModifySignature`) |
| 21 | `MailSignatureRepository.cs:130` autre signature visée | `DeleteSignature_AmongTwo_RemovesThatOneAndKeepsTheOther` | `Assert.Equal()` : liste différente de celle attendue (déjà vu aussi par `DeleteAsyncShouldRemoveSignature`) |
| 21 | `MailSignatureRepository.cs:133` retrait non fait | `DeleteSignature_AmongTwo_RemovesThatOneAndKeepsTheOther` | `Assert.Equal()` : liste différente de celle attendue (déjà vu aussi par `DeleteAsyncShouldRemoveSignature`) |
| 21 | `MailSignatureRepository.cs:134` suppression non enregistrée | `DeleteSignature_AmongTwo_RemovesThatOneAndKeepsTheOther` | `Assert.Equal()` : liste différente de celle attendue (déjà vu aussi par `DeleteAsyncShouldRemoveSignature`) |

### DOD

- [x] Partie A : 8 tests et montage intégrés, chacun rejoué sur ses défauts S1 à S10
- [x] Partie B : 21 lignes, 66 mutants avec un verdict (65 tués par un test ajouté ou renforcé, 1 déjà vu)
- [x] Montage sans hasard ni kit, moins d'une minute de plus
- [x] Chaque test vert sur le code actuel et vu rouge
- [x] Tableau dans la PR
- [x] Diff sous `tests/` seulement
- [x] Aucun test rouge intégré, aucun `Skip` ajouté
- [x] Build et cinq suites entières vertes
- [x] Trois passages de suite verts, personnes et destinataires neufs à chaque test
- [x] Aucune donnée ni adresse réelle

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- Relecteur : un agent `reviewer`, sur tout le diff (6 fichiers de tests). Aucun bloquant, aucun arbitrage humain.
- approved at : api-mail `b4933ebc1f7f5d33605da917fa5d352e736513e5`.
- Preuves rejouées par le relecteur : les 38 mutants unitaires, et 12 mutants d'intégration. Tous rouges sur le test annoncé.
- Règle 1b : sans objet, aucun comportement de production ne change. Montage : filtres MVC conformes à `Program.cs`.
- 2 suggestions : un commentaire avec « ` ;` » (consigne S125), corrigé avant l'analyse Sonar. La task nomme « destinataire » et « copie » ce qui est, dans le code, la copie (`SmtpService.cs:418`) et la copie cachée (`:421`) : dit dans la PR.
- Contrat : api-mcp, client-mobile, client-angular, aucun impact. Aide : sans objet.
- Serena : utilisé (3 recherches), complété par git grep.

### Passage 2 (validation finale) — APPROVED

- Build + tests : vert de `/sonar` réutilisé (`5ef45865`, même code). DOD : tous les critères cochés.
- Diff depuis l'approbation : une ligne de commentaire (consigne S125), relue par la forge, sans relecteur indépendant.
- approved at : api-mail `5ef45865a0966240336b68beac0df2ebb2b40648`. `origin/develop` n'a pas avancé : rien à fusionner.
- E2E : vert (socle, deux clients). Contrat : aucun impact. Aide : sans objet. Aucun arbitrage humain.

## Sonar log

- Phase 1 (code nouveau) : **0 constat dans les fichiers de cette task**. Aucun correctif d'analyse à faire.
- Quality Gate du projet en `ERROR` : 2 constats CA1859 dans `ImapServiceCoverageTests.cs` (lignes 449 et 470), arrivés sur `develop` avec task-640 (`e81b534d`), depuis la dernière analyse. Fichier non touché ici, laissé tel quel (règle 6).
- new_coverage (99,3 %) mesure le code de `develop` depuis cette même analyse : la task n'ajoute aucune ligne de production.
- Avant l'analyse : un commentaire réécrit (consigne S125, suggestion de la revue).
- Phase 2 (dette ancienne) : non jouée, la task n'autorise que des tests.
- Suites instrumentées : 5 projets, intégration en 4 lots, 16 rapports de couverture. 2 tests à budget de temps de `HtmlBodySanitizerAllowlistTests` rouges sous instrumentation, verts dans la suite complète rejouée sans elle (5 286 verts, 1 ignoré).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | ERROR (2 constats de task-640) | hors de cette task |
| New coverage | 100 % | 99,3 % | -0,7 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 11 | +2 (task-640) |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Timings

*(généré par `tools/timing/report.sh --task task-642 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| /develop | ok | 1 h 10 min | 9 (3 min 47 s) | 9 (51 min 02 s) | — | api-mail 9B/9T |
| /review-code | ok | 18 min 59 s | — | — | — | — |
| /sonar | ok | 23 min 55 s | 1 (1 min 50 s) | 9 (55 min 00 s) | 2 (1 min 37 s) | 1 itération(s), api-mail 1B/9T |
| /mutation | skipped | 5.6 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | skipped | 0.1 s | — | — | — | dépôt non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | dépôt non touché |
| /e2e | ok | 10 min 00 s | — | — | — | e2e ×2 (3 min 16 s) |
| /review | ok | 1 min 20 s | — | — | — | — |
| /merge | ok | 7 min 24 s | — | — | — | — |
| **Total cycle** | | **2 h 13 min** | **10 (5 min 37 s)** | **18 (1 h 46 min)** | **2 (1 min 37 s)** | |

## E2E log

Socle + 0 scénarios créés.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 14 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 12 s |

- Phases : mobile, montage 137 s, suite 46 s, parité 0,4 s, démontage 2 s ; angular, suite 53 s, parité 0,7 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (inchangé).
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun.
- Démontage : complet, ports libres au contrôle final (l'orchestrateur en signalait encore quatre occupés juste après l'arrêt), aucun conteneur e2e résiduel.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/474 — awaiting-human-merge
- EPIC : aucun, `/tech-writer` sans objet.

## Merged

Mergée le 2027-01-01 par l'humain (`/merge task-642 --i-tested`). Nuit e2e du 2027-01-01 : verte.

- api-mail : `4c898ea307d937cabd8b4f4fe584eaeb62e548f5` (PR #474) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53190418541
