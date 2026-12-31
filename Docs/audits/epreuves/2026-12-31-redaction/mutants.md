# Mutants survivants — rédaction

Campagne `2026-12-31-redaction`. 149 erreurs volontaires de Stryker non vues par les tests unitaires : 76 méritent un test, 73 non.
10 sont tuées à coup sûr par `RedactionTestsVerts.cs.txt` ; les 139 autres n'ont pas été rejouées une par une.

## 1. Score et cible

| Tués | Délai dépassé | Survivants | Sans couverture | Score |
|---|---|---|---|---|
| 520 | 3 | 130 | 19 | 77,8 % (523 / 672) |

Hors score : 63 mutants qui ne compilent pas, 555 ignorés (hors des lignes visées ou filtrés) et 29 mutants statiques. Stryker 5.2.0, tests **unitaires seuls** : « non vu » ne veut pas dire que l'intégration ne le voit pas.

Cible, api-mail `e81b534d` : `SmtpService.cs` lignes 409-464, `DraftService.cs` lignes 124-160 et 409-532, et en entier `ConversationReplyComposer.cs`, `ReplyQuotes.cs`, `ConversationText.cs`, `ConversationQuoteSplitter.cs`, `MailSignatureRepository.cs`, `MailTemplateRepository.cs`, `SignatureController.cs`, `MailTemplateController.cs`.

## 2. Les 149 mutants, par méthode

« SC » : sans couverture. « Tué » : **oui** = vu rouge, défaut posé seul ; **probable** = déduit de la lecture du test joint, non vérifié ; tout le reste est **non vérifié**, et aucun test ajouté ne le vise.

| Fichier, méthode | Nombre | Lignes et mutations | Tué par un test joint |
|---|---|---|---|
| ConversationQuoteSplitter, HasFolded | 1 | 19 `>= 0` → `> 0` | non vérifié |
| … Shows | 6 SC | 25 : condition inversée, bornes `<` et `>=` déplacées ou retournées | non vérifié |
| … Split | 3 | 111 (×2), 117 : bornes décalées d'un cran | non vérifié |
| … IsTwoLineAttribution | 3 | 206 : « et » → « ou », `<` → `<=`, `index + 1` → `index - 1` | non vérifié |
| … HeaderBlockEnd | 4 | 215 retour retiré ; 221 `<` → `<=` ; 225 « et » → « ou » ; 231 ajout → bascule | non vérifié |
| … LabelOf | 1 | 241 contrôle de la date retiré | non vérifié |
| … SkipBlanks | 1 | 246 lignes vides plus jamais sautées | non vérifié |
| … LooksLikeHeaderBlock | 3 | 270, 271 `+ 1` → `- 1` ; 271 « et » → « ou » | non vérifié |
| … Comparable, NormalizeLines | 2 (1 SC) | 297 espace → rien ; 315 SC texte par défaut | non vérifié |
| ConversationReplyComposer, ThreadSubject, Compose, References, QuotableHtml | 4 (1 SC) | 55 SC, 101 texte par défaut ; 62, 119 contrôle de null retiré | non vérifié |
| … HasText | 1 | 89 « vide ou blanc » → comparaison à null | non vérifié |
| … Attribution | 2 | 93 repli sur l'adresse retiré ; 94 texte par défaut de la date | 93 **oui** (S9) ; 94 non vérifié |
| … HtmlBody, Encode | 2 | 160 fin de balise `">` retirée ; 176 guillemets supprimés | non vérifié |
| ConversationText, Read, Visit | 3 (2 SC) | 49 SC, 55 valeur par défaut ; 102 SC visite retirée | non vérifié |
| … Build | 6 | 109 dernière ligne non écrite ; 113 première → dernière signature ; 118 (×2), 119, 121 lignes vides | non vérifié |
| … TrimBlankEdges | 5 | 151, 152 `> 0` → `>= 0` ; 153 (×3) test et calcul des bords | non vérifié |
| … Element | 10 (1 SC) | 161 SC retour retiré ; 168 `<br>` ne force plus la ligne ; 171, 187, 200, 209 coupure retirée ; 175 (×2) fin de citation ; 177 `th` oublié ; 189 contenu de la signature perdu | 175 probable (propriété `EpreuveCitation`) ; le reste non vérifié |
| … Comment, Append | 4 | 220, 226 coupure retirée ; 248 début de ligne ; 253 `> 0` → `>= 0` | non vérifié |
| ReplyQuotes, Of | 1 | 30 contrôle de null retiré | non vérifié |
| DraftService, UpdateDraftInternalAsync | 3 | 146 succès → échec dans le journal ; 149 séparateur ; 150 libellé vide | non vérifié |
| … RequireUserEmail | 1 | 426 message d'exception vide | non vérifié |
| … BuildMailDto (envoi) | 9 | destinataires (439), copie (440), copie cachée (441), corps entier (443), texte (445), fil (449), références (450) perdus ; 453 liste vide → null ; 458 `IsDraft` faux → vrai | 440 (S1), 445 (S3), 449 (S2) **oui** ; 439, 443 probable ; le reste non vérifié |
| … MapToDraftDto (réouverture) | 6 | copie (493), copie cachée (494), texte (495) perdus ; 497 liste vide → null ; 503, 504 null → vide | 493 (S4) **oui** ; le reste non vérifié |
| SmtpService, SetMessageRecipients | 7 (1 SC) | nom de l'expéditeur (412), du destinataire (418), de la copie (421) perdu ; 412 SC, 415, 418, 421 texte par défaut | non vérifié |
| … BuildMessageBodyAsync | 3 | 431, 446 version texte perdue ; 457 type de pièce toujours générique | 431, 446 probable (S3) ; 457 non vérifié |
| MailSignatureRepository, GetAllAsync | 3 SC | 51 (×2) ordre inversé ; 52 signatures des **autres** personnes | 52 probable (S6, S7) ; 51 non vérifié |
| … GetDefaultAsync | 2 SC | 67 « et » → « ou » ; 67 propriétaire inversé | « ou » **oui** (S5) ; l'autre probable (S5) |
| … CreateAsync | 1 | 98 enregistrement retiré | probable (S6, S7) |
| … UpdateAsync | 2 | 115 `Update` retiré ; 116 enregistrement retiré | 116 **oui** (S7) ; 115 non vérifié |
| … DeleteAsync | 3 (2 SC) | 130 mauvaise signature visée ; 133 SC, 134 SC suppression sans effet | probable (S8) |
| … SetDefaultAsync | 2 | 162 `UpdateRange` retiré ; 163 enregistrement retiré | non vérifié |
| MailTemplateRepository, UpdateAsync | 2 | 80 message vide ; 93 enregistrement retiré | non vérifié |
| MailTemplateController, lectures | 5 | 50, 66, 81, 96 nom d'opération ; 101 message | non vérifié |
| … CreateAsync | 3 | 115 nom d'opération ; catégorie (123), objet (124) perdus | 124 **oui** (S10) ; 123 probable (S10) |
| … UpdateAsync | 5 | 141 nom ; 143 contrôle de saisie retiré ; 147 message ; catégorie (153), objet (154) perdus | non vérifié |
| … DeleteAsync | 4 | 170 nom ; 175, 180 messages ; 184 suppression sans effet | non vérifié |
| … EnsureValid | 8 | 195, 200, 205, 210 `>` → `>=` ; 197, 202, 207, 212 messages vides | non vérifié |
| SignatureController, lectures | 4 | 46, 61, 80 nom d'opération ; 66 message | non vérifié |
| … CreateAsync | 2 | 99 nom ; 111 « ou » → « et » | 111 **oui** (S6) |
| … UpdateAsync | 2 | 133 nom ; 139 message | non vérifié |
| … DeleteAsync | 3 | 166 nom ; 171 message ; 175 suppression sans effet | 175 **oui** (S8) |
| … SetDefaultAsync | 3 | 188 nom ; 193 message ; 197 changement sans effet | non vérifié |
| … EnsureValid | 4 | 209, 215 `>` → `>=` ; 211, 217 messages vides | non vérifié |

Les suites existantes voient déjà, en intégration, quatre des dix « oui » : S2, S5, S8 et S10.

## 3a. Les vingt plus intéressants (au-delà des dix déjà tués)

Effets lus dans le code, non exécutés.

1. `ConversationQuoteSplitter.cs:206` (×3) : un message dont la dernière ligne commence par « Le » ou « On » (« On reste à disposition ») provoquerait une erreur. Phrase courante, un seul test suffit. Le plus utile de la liste.
2. `ConversationQuoteSplitter.cs:221` : même erreur quand le message s'arrête sur un bloc « De, Envoyé, À, Objet ».
3. `ConversationQuoteSplitter.cs:225` : un « Cc » en noms seuls, sans adresse, au milieu des en-têtes : l'historique n'est plus reconnu.
4. `ConversationQuoteSplitter.cs:246` : une ligne vide en tête de citation : l'historique n'est plus replié.
5. `ConversationQuoteSplitter.cs:25` (×6) : tableau visible ou replié mal distingué, donc mauvais choix entre citer le texte et citer le message entier.
6. `ConversationText.cs:175` (×2) : tout texte écrit sous une citation passe pour cité.
7. `ConversationText.cs:109` : un message qui finit sans balise de paragraphe perd sa dernière ligne.
8. `ConversationText.cs:153` (`< 0` → `> 0`) : un message qui commence par une ligne vide devient vide.
9. `ConversationText.cs:189` : la signature d'un confrère (Gmail, Thunderbird) disparaît du texte.
10. `ConversationText.cs:119` : toutes les lignes vides disparaissent, les paragraphes se collent.
11. `ConversationText.cs:171` : la citation se colle à la phrase qui la précède.
12. `ConversationReplyComposer.cs:160` : balise de citation mal fermée, début de la citation avalé dans la version mise en forme.
13. `ConversationReplyComposer.cs:176` : les guillemets écrits par le médecin disparaissent de la version mise en forme.
14. `DraftService.cs:441` et `:494` : copie cachée perdue à l'envoi d'un brouillon, ou à sa réouverture.
15. `DraftService.cs:146` : le journal note en échec un enregistrement réussi (règle 14).
16. `SmtpService.cs:457` : une pièce jointe part sans son type, un PDF peut ne plus s'ouvrir directement.
17. `MailTemplateRepository.cs:93` et `MailTemplateController.cs:153`, `:154` : un modèle modifié garde l'ancien contenu, ou perd sa catégorie ou son objet.
18. `MailTemplateController.cs:184` : un modèle supprimé revient.
19. `SignatureController.cs:197` et `MailSignatureRepository.cs:163` : « signature par défaut » choisie, sans effet.
20. `MailSignatureRepository.cs:52` et `:67` (propriétaire inversé) : signatures d'une autre personne listées ou envoyées (règle 14). Probablement tués par S5, S6 et S7.

## 3b. Les autres qui méritent un test (complètent les 76)

- `ConversationQuoteSplitter.cs:241` et `:271` (`+ 1` → `- 1`) : « Date : contrôle » pris pour un en-tête, et message commençant par « De : ».
- `ConversationText.cs:113`, `:118` (×2), `:121`, `:151`, `:152`, `:153` (calcul), `:168`, `:177`, `:187`, `:200`, `:209`, `:220`, `:226` : lignes vides, retours à la ligne, en-têtes de tableau, deux signatures. Un test groupé sur la mise en lignes en couvre la plupart.
- `ConversationReplyComposer.cs:89` : un message sans texte, seulement une image, n'est plus cité.
- `DraftService.cs:439`, `:443`, `:450`, `:495` : à ajouter aux tests S1 à S4 (tous les champs, à l'envoi et à la réouverture).
- `SmtpService.cs:412`, `:418`, `:421` (nom perdu), `:431`, `:446` : noms affichés et version texte.
- `MailSignatureRepository.cs:51` (défaut en tête), `:98`, `:130`, `:133`, `:134` ; `MailTemplateController.cs:123`, `:143` : cycle de vie complet d'une signature et d'un modèle, et saisie refusée à la modification.

Une quinzaine de tests, à mon estimation, suffirait pour l'ensemble. Les dix « oui » font partie des 76.

## 3c. Équivalents ou sans intérêt (73)

- **Sans effet, ou presque** : splitter 111 (×2), 215, 231, 297 ; ConversationText 55, 153 (premier test), 248 ; DraftService 453 ; MailSignatureRepository 115, 162. Le code autour donne le même résultat, par exemple l'objet est déjà suivi par la base.
- **Noms d'opération pour les journaux techniques** : 14 (7 par contrôleur). Aucun effet pour le médecin.
- **Messages d'erreur vidés** : 80 du dépôt des modèles, DraftService 426, et 14 dans les contrôleurs (8 modèles, 6 signatures). Vérifier un texte mot à mot fige le libellé ; le code de refus compte davantage.
- **Bornes de longueur exactes** : 6 (`>` → `>=`). Un caractère d'écart sur une limite.
- **Contrôles de null et textes par défaut** : splitter 315 ; composer 55, 62, 94, 101, 119 ; ConversationText 49, 102, 161 ; ReplyQuotes 30 ; SmtpService 412 SC, 415, 418, 421. Entrées que les appelants ne produisent pas, ou déjà assainies.
- **Cas trop rares ou simple confort** : splitter 19, 117, 270, 271 (« ou ») ; ConversationText 253 ; DraftService 149, 150, 497, 503, 504 ; MailSignatureRepository 51 (ordre des noms).
- **Effet non établi** : DraftService 458 (`IsDraft`). Je n'ai pas trouvé d'effet à l'envoi, sans l'avoir cherché à fond.

## Remarque sur le rapport

Mes dix défauts rejoués pendant la campagne n'étaient pas tous les plus utiles : les points 1, 6 et 7 ci-dessus auraient mérité d'en être. Le rapport le dit seulement en général (« les autres erreurs non vues restent sans verdict »).

Source : `mutation.json`, dans ce dossier.
