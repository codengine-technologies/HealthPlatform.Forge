# Épreuve « rédaction : réponse, transfert, signature, modèles, brouillons, message envoyé »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain. Vraies routes, vraie base, vrai Redis, vrai
serveur de messagerie, et chaque message relu chez son destinataire. Aucun correctif, aucune task rédigée : l'humain choisit.

- **Gestes** : 783 parcours (écrire, enregistrer, rouvrir, reprendre à plusieurs, envoyer par quatre chemins), quatre graines.
- **Valeurs** : 146 séries de gestes sur les signatures et les modèles, trois graines.
- **Textes** : 133 482 réponses de confrères, dans la forme de sept logiciels, trois graines.

Le corps des messages imite celui que chaque client envoie. Ce que l'éditeur web garde du corps a été vérifié en
l'exécutant, pas seulement lu.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Tout ce qui est écrit et cité arrive | 6 926 | 3 | E6 | deux pièces de même nom, une seule part |
| R2 | La signature vue à l'écran, une fois, au-dessus de la citation | 841 | 222 | E1, E2 | signature ajoutée même si elle est là |
| R3 | Une réponse cite le texte propre, sans l'historique | 240 565 | 0 | aucun | citation repliée sans la vérifier |
| R4 | Un brouillon rouvert est celui qui a été laissé | 6 857 | 9 | E7 | accusé de lecture oublié à la réouverture |
| R5 | Version mise en forme et version texte disent la même chose | 2 579 | 606 | E4, E5, E10 | signature absente du texte de la réponse du fil |
| R6 | Modèles et signatures gardés en entier, une seule par défaut | 4 077 | 52 | E8, E9 | l'ancienne signature par défaut le reste |
| R7 | La signature de la personne qui envoie | 1 724 | 32 | E3 | modèles rangés par personne |

Le nombre d'écarts mesure le générateur, pas la vie réelle. Aucune exception inattendue (R0) sur 134 411 cas.

**Ce qui tient** :
- le texte, l'objet, les destinataires, les copies cachées et les pièces jointes arrivent entiers par l'envoi direct, le
  brouillon, la confirmation avec la carte et l'annule et remplace ; « < 0,4 », « & », émojis, tableaux, listes, images collées
  et texte venu de Word compris (R1) ;
- un brouillon rouvert, réenregistré sans changement ou complété reste le même, choix et pièces compris (R4) ;
- la citation ne perd jamais le texte du confrère, même écrit sous la citation, et ne reprend jamais l'historique (R3) ;
- la réponse depuis la vue conversation porte une seule signature, bien placée, dans les deux versions (R2, R5) ;
- les modèles et les brouillons sont les mêmes pour toutes les personnes de la boîte (R7).

## Constats

### E1 — Sur le web, le destinataire reçoit deux signatures, la seconde sous le message cité
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:437`
- **Cause** : le serveur ajoute la signature par défaut quand il ne trouve pas le commentaire `<!-- signature -->`. L'éditeur web retire ce commentaire dès la première frappe et ne garde que `data-mss-role="signature"`, que le serveur ne cherche pas.
- **Effet pour le médecin** : à l'écran, une signature. Chez le destinataire, deux. Avec une autre signature choisie, la signature par défaut part en plus. Dans une réponse ou un transfert, elle se place sous le message cité, comme si elle signait le texte du confrère.
- **Gravité** : mineur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 40000189

Courant : tout message tapé sur le web par une personne qui a une signature par défaut. Autres rejeux : autre signature
choisie 10000124, sous la citation 40000004. Le mobile, l'assistant et la vue conversation gardent le commentaire : pas de double.

### E2 — « Aucune signature » n'est pas respecté : le message part signé
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:437`
- **Cause** : le choix « Aucune signature » retire seulement le texte à l'écran. Il n'est pas transmis au serveur, qui croit à un oubli et ajoute la signature par défaut.
- **Effet pour le médecin** : il a retiré sa signature, l'écran n'en montre pas, et le destinataire la reçoit. Rien ne le lui dit avant l'envoi. Web et mobile.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000142

Occasionnel : l'usage du choix n'est pas mesuré, mais il est offert à chaque message et décrit dans l'aide. Autres rejeux : web avant la
première frappe 40000184, après 30000167. Le test `SmtpServiceCoverageTests` affirme l'ajout automatique : il changera avec le
code. Même ligne qu'E1, une seule task peut porter les deux. L'humain a tranché : « Aucune signature » doit empêcher l'ajout.
**Question ouverte** : que faire d'un message arrivé sans signature ni choix (autre logiciel, écran pas encore chargé) ?

### E3 — Un brouillon repris par une autre personne part avec la signature de celle qui l'a commencé
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/DraftService.cs:446`
- **Cause** : la signature est du texte dans le brouillon. Ni l'ouverture ni l'envoi par une autre personne ne la remplacent.
- **Effet pour le médecin** : la secrétaire prépare un courrier, le médecin l'envoie, et il part signé de la secrétaire. À l'inverse, un délégataire peut envoyer un message signé du médecin.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 30000025

Occasionnel : il faut une boîte à plusieurs et un brouillon repris, geste décrit dans l'aide ; sa part réelle n'est pas mesurée. La
personne qui envoie voit cette signature à l'écran et peut la changer. L'humain a tranché : part la signature de la personne qui
envoie. Comme R2 veut « celle vue à l'écran », un correctif doit montrer la nouvelle signature avant l'envoi.

### E4 — La version texte d'un message écrit sur le web contient le code de la page
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:447`
- **Cause** : le web envoie le même HTML pour les deux versions, et le serveur le transmet tel quel comme texte simple.
- **Effet pour le médecin** : un confrère dont le logiciel affiche le texte simple lit `<p>Bonjour</p><p><br/></p>` au lieu du message.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 40000184

Tous les messages du web sont touchés, mais seul un lecteur en texte simple le voit. Leur part n'est pas mesurée, donc « rare ». Si
des établissements destinataires lisent en texte simple, la fréquence monte et ce constat devient une task.

### E5 — Sur mobile, « < » et « & » deviennent « &lt; » et « &amp; » dans la version texte
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:447`
- **Cause** : le mobile fabrique la version texte en retirant les balises, sans décoder les caractères réservés (`mail-compose.component.ts:1896`). Il perd aussi tous les retours à la ligne.
- **Effet pour le médecin** : un lecteur en texte simple voit « TSH &lt; 0,4 », sur une seule ligne avec tout le reste.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000030

Même raison qu'E4 pour la fréquence. Les retours à la ligne perdus sont lus dans le code : l'épreuve compare les mots, pas la mise en page.

### E6 — Un texte collé depuis un formulaire disparaît du message envoyé par brouillon
- **Règle** : R1
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/HtmlBodySanitizer.cs:69`
- **Cause** : la sécurité retire un formulaire avec tout ce qu'il contient, texte compris. L'envoi direct ne passe pas par elle.
- **Effet pour le médecin** : un passage collé d'une page web manque chez le destinataire, sans message.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000086

Question : le texte d'un élément retiré doit-il rester ? Rare, et supposé : que le mobile garde un `<form>` au collage n'a pas été
exécuté. Le web ne le garde pas.

### E7 — Le même texte manque déjà dans le brouillon rouvert
- **Règle** : R4
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/DraftService.cs:480`
- **Cause** : celle d'E6, appliquée à chaque enregistrement.
- **Effet pour le médecin** : en rouvrant son brouillon, il ne retrouve pas le passage collé.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000086

### E8 — Une signature ou un modèle collé depuis un formulaire perd ce passage, et l'enregistrement réussit
- **Règle** : R6
- **Verdict** : question
- **Site** : `src/Api/Controllers/V1/SignatureController.cs:110`
- **Cause** : celle d'E6, à l'enregistrement d'une signature ou d'un modèle.
- **Effet pour le médecin** : « Signature enregistrée », mais un passage manque.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000019

Pour un modèle : 30000034.

### E9 — Deux premières signatures créées en même temps sont toutes deux par défaut
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/SignatureController.cs:111`
- **Cause** : chaque demande constate qu'aucune signature n'existe et se déclare par défaut. Rien, dans la base, n'interdit deux signatures par défaut.
- **Effet pour le médecin** : deux signatures « par défaut » dans la liste, et l'une ou l'autre part. En choisir une remet tout en ordre.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000008

Rare : les deux écrans bloquent le double clic. Il faut deux appareils au même instant, ou le remplissage automatique de la boîte
(`MailboxPrefillService.cs`) pendant la création. Les gestes l'un après l'autre ne donnent jamais deux signatures par défaut.

### E10 — La signature ajoutée par le serveur n'est que dans la version mise en forme
- **Règle** : R5
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:439`
- **Cause** : le serveur complète la version mise en forme, jamais la version texte.
- **Effet pour le médecin** : un lecteur en texte simple ne voit pas la signature ajoutée.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000009

Le texte simple doit-il porter la signature ? L'humain ne l'a pas tranché. Si E1 et E2 suppriment l'ajout
automatique, ce constat disparaît.

## Observation hors règles

**Sur le web, un tableau cité perd ses cellules.** L'éditeur n'a pas de tableau : un tableau de résultats dans le message d'origine
devient « Potassium4,1Sodium138 » dès la première frappe. Constaté en exécutant l'éditeur du client (mêmes paquets, réglages
réduits), pas dans l'application entière. C'est un défaut du client web, pas d'api-mail, et il touche des résultats de biologie : à vérifier en priorité.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 17 min 45, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `MailTemplateRepository.cs` | 27 | 2 | 93,1 % |
| `ReplyQuotes.cs` | 13 | 1 | 92,9 % |
| `ConversationReplyComposer.cs` | 73 | 9 | 89,0 % |
| `ConversationQuoteSplitter.cs` | 119 | 24 | 83,2 % |
| `SmtpService.cs` (corps du message) | 49 | 10 | 83,1 % |
| `ConversationText.cs` | 106 | 28 | 79,1 % |
| `DraftService.cs` (enregistrer, rouvrir, envoyer) | 53 | 19 | 73,6 % |
| `SignatureController.cs` | 34 | 18 | 65,4 % |
| `MailTemplateController.cs` | 36 | 25 | 59,0 % |
| `MailSignatureRepository.cs` | 13 | 13 | 50,0 % |

Dix erreurs non vues, choisies pour leur effet métier, ont été rejouées avec les sept sabotages contre les tests existants,
**intégration comprise** : 11 défauts sur 17 sont vus. Les six autres ne font rougir aucun test :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **S1** | un brouillon envoyé garde ses destinataires en copie (`DraftService.cs:440`) | le confrère en copie ne reçoit rien, sans message |
| **S3** | un brouillon envoyé garde sa version texte (`DraftService.cs:445`) | un lecteur en texte simple reçoit un message vide |
| **S4** | un brouillon rouvert garde ses destinataires en copie (`DraftService.cs:493`) | la copie disparaît à la réouverture, puis à l'envoi |
| **S6** | la première signature devient celle par défaut (`SignatureController.cs:111`) | le médecin crée sa signature, elle ne part jamais seule |
| **S7** | une signature modifiée est relue modifiée (`MailSignatureRepository.cs:116`) | « enregistré », mais l'ancienne signature continue de partir |
| **S9** | la citation nomme par son adresse un confrère sans nom affiché (`ConversationReplyComposer.cs:93`) | la citation commence par « a écrit : », sans dire qui |

Tous sont des tests d'**intégration**, écrits dans `RedactionTestsVerts.cs.txt` : verts sur le code sain, chacun vu rouge sur
son défaut. Ils ne sont **pas** dans api-mail. Le fichier couvre aussi quatre défauts déjà vus, en renfort :
- S2, le fil de la réponse envoyée depuis un brouillon, dans le même test que S1 et S3 ;
- S5, la signature d'une autre personne. Le test existant qui le voit ne crée qu'une signature, et ne rougit que grâce aux
  lignes laissées dans la base par d'autres tests ;
- S8, la suppression d'une signature, vue seulement au détour du test de remplissage automatique de la boîte ;
- S10, l'objet d'un modèle, vu seulement au détour d'un test sur les modèles refusés.

**R3 se prête à un test de propriété** : `EpreuveCitation.cs.txt` compare des textes sans base ni serveur, et tient en quelques secondes.

Contrôle sur les suites entières, les défauts posés ensemble (les dix pour les tests unitaires, huit pour l'intégration, sans S2
et S5 déjà vus) : aucun rouge sur `application` (5 272 tests), `infrastructure` (799) et `api` (1 600) ; `domain` entier joué
défaut par défaut. `integration` : 1 954 passés, 19 ignorés, 2 rouges, qui sont les tests voyant S8 et S10. S10 avait échappé au
filet ciblé : seule la suite entière l'a montré.

La liste complète des 149 erreurs non vues par Stryker, triée, est dans `mutants.md` (données : `mutation.json`).

**Constats** : `RedactionTestsRouges.cs.txt` porte un test par défaut confirmé (E1, E2, E3, E4, E5, E9), tous rouges sur le code
actuel. Ils passeront au vert avec le correctif. E2 devra porter le choix « Aucune signature » que le correctif transmettra, et
E5 l'entrée du mobile corrigé. E6, E7, E8 et E10 sont des questions : pas de test tant que l'attendu n'est pas tranché. Les deux
fichiers se compilent avec `EpreuveRedaction.cs.txt`, qui porte le montage.

## Limites

- Les écrans ne sont pas joués. Les corps imitent ce que chaque client envoie, d'après son code ; seul l'éditeur web a été exécuté.
- La messagerie est celle du banc, pas l'opérateur MSSanté. La carte du médecin est simulée à la confirmation d'envoi.
- Un transfert est éprouvé sur son texte cité, pas sur la reprise des pièces jointes du message d'origine.
- La mise en page de la version texte n'est pas comparée, seulement ses mots.
- Les autres erreurs non vues par Stryker n'ont pas été rejouées contre l'intégration. Elles restent sans verdict.
- Aucune fréquence n'est mesurée en usage réel : « courant », « occasionnel » et « rare » sont estimés d'après le code et l'aide.

## Ce que la campagne apprend sur la méthode

- **Un sabotage se juge au genre d'écart, pas au total.** Pour R2 et R5, l'outil a répondu « pas vu », car il compare un tir
  court au total d'un tir long. Les écarts nouveaux étaient pourtant là : signature en double dans la réponse du fil (R2) et
  absente de sa version texte (R5). C'est une récidive (campagne « contacts et annuaire ») : l'outil est à corriger.
- **`epreuve.py mutation` joue toute la suite `application`** (5 200 tests), et la borne se vide avant la première erreur
  mesurée. `/mutation` sait déjà choisir les classes liées. La campagne a emprunté ce choix dans un script à part ; l'outil devrait le reprendre.
- **Le filet en deux temps.** Toute l'intégration liée coûte environ 7 min par défaut. Les tests unitaires d'abord, puis l'intégration
  ciblée sur les seuls défauts restants, puis une suite entière avec ces défauts posés ensemble. Cette dernière est nécessaire : elle a rattrapé S10.
- **Le banc doit poser les mêmes filtres que l'application.** Sans eux, l'épreuve a vu une « signature refusée » qui n'existait pas.
- **graphify absent de la VM** : la carte a été faite avec Serena et `git grep`.
