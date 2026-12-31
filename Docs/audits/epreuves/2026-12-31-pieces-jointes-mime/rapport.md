# Épreuve « pièces jointes et lecture MIME »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain. Un message au contenu connu est déposé sur
un vrai serveur de messagerie (Dovecot), puis lu par les vraies routes et une vraie base PostgreSQL : 516 messages, quatre
graines, 100 s chacune. Le corps des messages est éprouvé à part, en volume : 304 545 corps piégés. Aucun correctif, aucune
task rédigée : l'humain choisit.

## Résultat des règles

R6 tient en entier. Les six autres ont des écarts ; la dernière colonne montre que l'épreuve voit aussi casser la partie
qui tient.

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R0 | Aucun plantage inattendu | 305 061 | 2 | E14 | sans objet |
| R1 | Chaque fichier reçu est listé, avec son nom | 1 347 | 131 | E1, E2, E4 | une seule des deux pièces de même nom listée |
| R2 | Toute pièce listée s'ouvre et donne le fichier envoyé | 5 663 | 247 | E3, E4, E5, E6 | la seconde homonyme rend la première |
| R3 | « Tout télécharger » contient tout, ou prévient | 1 722 | 77 | E7 | la première homonyme deux fois dans le ZIP |
| R4 | Un transfert part avec toutes ses pièces, ou dit pourquoi | 559 | 30 | E8, E9 | pièce illisible écartée en silence |
| R5 | L'export EML rend tout, l'export PDF cite chaque pièce | 1 171 | 5 | E10 | PDF limité à trois noms |
| R6 | Rien ne s'exécute ni ne se charge sans geste | 611 484 | 0 | aucun | lien « javascript » gardé ; pièce servie sous son type déclaré |
| R7 | La liste et les tailles ne changent pas | 3 209 | 37 | E11, E12, E13 | une ligne ajoutée à chaque ouverture |

Le nombre d'écarts mesure le générateur, pas la vie réelle : cinq messages sur six portent un défaut exprès.

Chaque sabotage est jugé au **genre** d'écart qu'il fait apparaître, absent du tir normal. L'outil, lui, compare des totaux :
il a dit « VU » pour R5, R6 et R7, et « PAS VU » pour R1 à R4, parce que ces tirs de 30 à 40 s ont moins d'écarts au total que
le tir normal. Leurs genres nouveaux sont nets : « homonyme exacte » (R1), « contenu d'une homonyme déjà servie » (R2),
« absente du ZIP, homonyme exacte » (R3), « message joint » et « pièce vide » absents du courrier transféré (R4).

**Ce qui tient dans ces règles** :
- noms accentués, longs ou coupés en morceaux, avec `/`, `#`, `+`, `;` ou guillemets : listés et téléchargés (R1, R2) ;
- deux ou trois pièces de même nom : listées, téléchargées, zippées et transférées chacune avec son contenu, même quand une
  seule a été ouverte avant (R1 à R4) ;
- base64, quoted-printable, 7 et 8 bits, pièces de plus de 5 Mio, parties imbriquées, sceau d'un message signé (R2) ;
- le second téléchargement, servi par la base, est identique au premier (R2) ;
- une pièce illisible bloque le transfert, avec un motif (R4) ;
- l'export EML rend toutes les pièces, même celles que la liste ne montre pas (R5) ;
- aucun corps rendu ne s'exécute ni ne charge autre chose qu'une image, que chaque client bloque. 4 500 corps rendus ont été
  relus dans un vrai Chromium : aucun script, aucun autre chargement (R6) ;
- une page HTML ou un SVG joint est toujours servi comme fichier à enregistrer, jamais comme page (R6).

## Constats

### E1 — Un PDF, une photo ou un message placés dans le corps du message sont invisibles
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/MedicalSourceParts.cs:144`
- **Cause** : seules les parties marquées « pièce jointe » par l'expéditeur sont listées. Une partie `inline`, ou sans mention, est écartée ; seul le fichier de laboratoire `.hpm` est rattrapé (task-389).
- **Effet pour le médecin** : le message s'ouvre sans aucune pièce ni signal, sur le web comme sur le mobile. Il ne sait pas qu'un compte rendu ou une photo lui a été envoyé. Seul l'export EML contient encore le fichier.
- **Gravité** : critique
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 30000063 (PDF `inline`), 10000022 (PDF sans mention), 30000090 (photo), 40000032 (message joint sans mention)

Fréquence : certains logiciels, dont ceux d'Apple, placent PDF et photos dans le corps. Le code dit lui-même que des laboratoires
le font pour leurs `.hpm`. La part de ces envois sur MSSanté n'a pas été mesurée.

### E2 — Une image collée dans le texte n'est ni affichée ni listée
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/MedicalSourceParts.cs:144`
- **Cause** : même filtre qu'E1. L'adresse `cid:` de l'image est gardée dans le corps, mais aucun des deux clients ne la remplace par l'image.
- **Effet pour le médecin** : une image vide à la place de la photo collée. La fiche d'aide lui dit de la chercher dans les pièces jointes : elle n'y est pas.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000069

Fréquence : le plus souvent, c'est un logo de signature, sans conséquence. Une photo collée par un confrère est plus rare. Non
mesuré.

### E3 — Un message joint à un message est listé, mais ne s'ouvre jamais
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:3838`
- **Cause** : le téléchargement n'accepte qu'un fichier ordinaire ; un message joint est d'un autre type, rendu « sans contenu » (`:3757`), donc en erreur 500. Deux tests existants fixent ce comportement (`…WhenDownloadedEntityIsNotAMimePart_ReturnsError`).
- **Effet pour le médecin** : sur le mobile, toucher la pièce ne fait rien. Sur le web, une erreur générale. Le ZIP l'omet (E7), et un transfert est refusé : il doit retirer la pièce pour envoyer. Reste l'export EML.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000055

Fréquence : « transférer en pièce jointe » est un geste ordinaire des logiciels de messagerie. Non mesuré sur MSSanté.

### E4 — Une pièce sans nom est listée avec un nom vide et ne peut pas être ouverte
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/EmailAddressHelper.cs:111`
- **Cause** : un nom absent devient un nom vide, sans nom de remplacement. Or le nom fait partie de l'adresse de téléchargement : l'adresse sans nom n'existe pas (404).
- **Effet pour le médecin** : une ligne sans nom, avec une taille. L'aperçu se referme, et sur le mobile le téléchargement ne fait rien. La pièce manque au ZIP (E7) et au PDF (E10), et le transfert est refusé.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 20000014

Fréquence inconnue : des numériseurs et des envois automatiques le font. task-579 a corrigé le même oubli à l'envoi (CODE-045).

### E5 — Une pièce dont le nom contient « %20 » ne se télécharge pas
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/MailController.cs:847`
- **Cause** : le nom reçu est décodé deux fois. « Compte%20rendu.pdf » devient « Compte rendu.pdf », introuvable (404).
- **Effet pour le médecin** : sur le mobile, rien ne se passe ; sur le web, l'aperçu se referme ou une erreur générale s'affiche. Le ZIP, proposé à partir de deux pièces, et le transfert marchent.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000083

Fréquence inconnue : ces noms viennent de fichiers enregistrés depuis un site, puis joints tels quels.

### E6 — Une pièce vide donne une erreur au lieu d'un fichier vide
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:3757`
- **Cause** : une pièce de 0 octet est prise pour une lecture ratée (erreur 500). Elle manque au ZIP et bloque un transfert.
- **Effet pour le médecin** : il ne sait pas que le fichier reçu est vide, et peut réessayer sans fin au lieu de demander un nouvel envoi.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 40000011

### E7 — Le ZIP omet une pièce sans prévenir
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/MailController.cs:1076`
- **Cause** : une pièce illisible est sautée, avec une ligne de journal technique seulement. Une pièce sans nom est retirée avant (`src/Application/ServiceImplementation.cs:210`).
- **Effet pour le médecin** : le ZIP s'enregistre normalement, avec une pièce de moins, parfois vide. Il croit avoir tout archivé.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000055 (message joint), 40000011 (pièce vide), 20000087 (sans nom)

Déjà vu en revue de task-606 (constat S5, coupure réseau) et laissé hors périmètre ; la fiche d'aide le dit. Fréquence : celle
d'E3, plus les coupures.

### E8 — Un transfert part sans les fichiers placés dans le corps, et personne ne le sait
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/MedicalSourceParts.cs:144`
- **Cause** : la même qu'E1 et E2. Le client transfère les pièces qu'il voit ; le fichier absent de la liste ne part pas.
- **Effet pour le médecin** : le confrère reçoit un message sans le compte rendu, l'envoi est annoncé réussi. Ni l'un ni l'autre n'est averti.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 40000124 (PDF), 20000083 (image du texte), 10000112 (message joint)

Corriger E1 devrait corriger E8.

### E9 — « Bilan 12/03/2026.pdf » est transféré sous le nom « 2026.pdf »
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SmtpService.cs:458`
- **Cause** : la bibliothèque prend le nom pour un chemin et n'en garde que la fin. Le nettoyage des noms du ZIP fait de même, volontairement (task-342).
- **Effet pour le médecin** : le contenu est intact, mais le confrère reçoit un fichier au nom tronqué.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000094

Un seul cas tiré. Un ordinateur interdit « / » dans un nom : il ne vient que d'un logiciel qui fabrique le nom.

### E10 — Le PDF d'un message ne cite pas une pièce sans nom
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/MailExportService.cs:127`
- **Cause** : les noms vides sont retirés de la liste imprimée. Même origine qu'E4.
- **Effet pour le médecin** : le PDF archivé ne dit pas que le message avait une pièce.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000121

### E11 — La taille d'un fichier texte accentué est surestimée jusqu'à moitié
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/EmailAddressHelper.cs:145`
- **Cause** : la taille est juste en base64, mais le « quoted-printable » compte trois caractères par octet accentué.
- **Effet pour le médecin** : « 43 199 o » pour un fichier de 28 093 o, corrigé après la première ouverture. Sans conséquence sur le contenu.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000096

### E12 — Dans la conversation, deux pièces de même nom peuvent s'ouvrir l'une à la place de l'autre
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ConversationRepository.cs:65`
- **Cause** : la conversation lit les pièces sans ordre demandé, alors que le téléchargement compte les homonymes dans l'ordre d'enregistrement (`src/Infrastructure/Repositories/MailDb/MailRepository.cs:3460`). Ouvrir une pièce met son contenu en base ; si la page de la table est pleine, sa ligne change de place, et les rangs ne se correspondent plus.
- **Effet pour le médecin** : il touche un fichier et obtient l'autre, sous le même nom. Dans le message lui-même, chacun est juste.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 20000048

Fréquence inconnue : il faut deux pièces de même nom, l'une ouverte avant la conversation, et une page pleine au même moment. L'épreuve ne
l'a tiré qu'entre une pièce et le PDF d'un document médical. Le test joint le montre aussi entre deux « scan.pdf » ordinaires. Trier
la lecture suffit à rendre les deux tests verts (essayé dans la copie jetable, puis retiré).

### E13 — La conversation montre en plus le PDF extrait d'un document médical
- **Règle** : R7
- **Verdict** : voulu
- **Site** : `src/Infrastructure/Repositories/MailDb/ConversationRepository.cs:65`
- **Cause** : le PDF tiré d'une archive médicale compte parmi les fichiers montrés au médecin (commentaire de `MailRepository.ApplyBulkAttachments`). Dans le message, les clients l'ajoutent depuis le document ; dans la conversation, le serveur l'ajoute lui-même.
- **Effet pour le médecin** : aucun fichier perdu. Il voit le document et son PDF, comme dans le message.
- **Gravité** : mineur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 30000054

L'issue est celle de la matrice ; le verdict « voulu » n'appelle aucune correction.

### E14 — Un corps HTML fait de listes déroulantes imbriquées empêche d'ouvrir le message
- **Règle** : R0
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/HtmlBodySanitizer.cs:160`
- **Cause** : la bibliothèque de lecture HTML (AngleSharp 1.8.5) plante sur `<p><select><xmp></xmp><select>>` ; le plantage n'est pas rattrapé.
- **Effet pour le médecin** : ce message ne s'ouvre pas (erreur 500) et n'est jamais analysé. Les autres messages du même lot le sont : vérifié.
- **Gravité** : majeur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 30009572 (classe `EpreuveCorps`)

Deux cas sur 304 545 corps piégés exprès. Aucun logiciel connu n'écrit cela. L'essai du 2026-12-24 (60 000 corps) ne l'avait pas vu.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 12 min 32, méthodes du périmètre, tests unitaires liés seulement) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `ServedAttachment.cs` | 11 | 0 | 100 % |
| `AttachmentZipNameDisambiguator.cs` | 17 | 2 | 89,5 % |
| `OutgoingMailService.cs` | 34 | 7 | 82,9 % |
| `MailExportService.cs` | 21 | 5 | 80,8 % |
| `EmailAddressHelper.cs` | 16 | 8 | 66,7 % |
| `ServiceImplementation.cs` | 6 | 3 | 66,7 % |
| `MailController.cs` | 29 | 21 | 58,0 % |
| `MedicalSourceParts.cs` | 4 | 3 | 57,1 % |
| `ImapService.cs` | 27 | 24 | 52,9 % |

La plupart des non vues portent sur la mesure, les journaux et les textes techniques. Huit ont été retenues pour leur effet
métier (S2 à S8, S10), avec un second sabotage de R6 (S1). Rejouées avec les sept sabotages contre les tests existants,
**intégration comprise** : 12 défauts sur 16 sont vus. Les quatre autres ne font rougir aucun test :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **R1** | deux pièces de même nom sont listées toutes les deux (`EmailAddressHelper.cs:109`) | un des deux comptes rendus « scan.pdf » disparaît |
| **R5** | l'export PDF cite chaque pièce, au-delà de trois (`MailExportService.cs:127`) | l'archive papier oublie des pièces |
| **S5** | un fichier `.hpm` placé dans le corps se télécharge (`ImapService.cs:3813`) | le résultat de laboratoire est listé mais ne s'ouvre pas |
| **S7** | ouvrir la seconde homonyme ne change pas la première (`ImapService.cs:3824`) | la première pièce rend ensuite le contenu de la seconde |

Les quatre tests, tous d'intégration, sont dans `PiecesJointesTestsVerts.cs.txt` : verts sur le code sain, chacun rouge sur
son défaut. Ils ne sont **pas** dans api-mail. Celui de R5 demande `PdfPig` au projet d'intégration ; il est déjà utilisé par
les tests unitaires.

**Contrôle sur toutes les suites.** Le filet ne rejoue que les tests liés à chaque défaut. Les quatre défauts non vus ont donc été
posés ensemble et rejoués contre les cinq projets de tests : 8 103 tests unitaires et 1 975 d'intégration, dont 20 ignorés.
Deux ont rougi, sur une limite de temps, pendant que neuf lots tournaient à la fois : le nettoyage d'un grand corps HTML (13,5 s)
et une réponse du registre des boîtes (3 s). Rejoués seuls, défauts toujours posés, ils sont verts trois fois sur trois : aucun
ne voit ces défauts. Trois cas d'intégration, au nom changeant, échappent au filtre et n'ont pas été joués.

**Constats** : `PiecesJointesTestsRouges.cs.txt` porte au moins un test pour chacun des 13 défauts (E1 à E12 et E14), 14 tests en tout, soit
16 cas : tous rouges sur le code actuel, chacun sur l'assertion de son constat. Ils passeront au vert avec les correctifs. E13, voulu, n'en a
pas. Ce fichier utilise les aides de `PiecesJointesTestsVerts.cs.txt` : les deux se compilent ensemble. Deux tests existants devront changer
avec E3, puisqu'ils fixent l'erreur.

La liste des 73 mutants non tués, triée, est dans `mutants.md` (données : `mutation.json`).

## Limites

- **516 messages, pas des milliers.** Chaque message passe par la vraie messagerie et une vingtaine de requêtes, environ une
  seconde. Les vérifications se comptent en milliers, mais les formes rares ont peu de cas : un seul pour E9.
- Un transfert n'est joué que pour un message sur trois, de même que les exports et la conversation.
- Le sceau d'un message signé est fabriqué : sa validité après export n'est pas vérifiée.
- L'export EML change les fins de ligne des textes (CRLF en LF). Le texte est le même ; l'épreuve l'accepte.
- R6 s'arrête à ce que le serveur rend. Le blocage des images distantes est fait par chaque client, pas éprouvé ici.
- Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients.
- `winmail.dat`, « uuencode » et les formes théoriques listées dans `regles.md` n'ont pas été tirés.
- Aucune fréquence n'a été comptée sur de vrais messages.

## Ce que la campagne apprend sur la méthode

- **Écrire le test rouge de chaque constat fait partie de l'enquête.** Celui d'E12 n'échouait pas d'abord : en cherchant pourquoi, la cause
  exacte est apparue, et le constat s'est révélé plus large que ce que l'épreuve avait tiré.
- **Lire le dossier avant le message.** Le premier tir lisait un message par son numéro sans ouvrir le dossier, ce qu'aucun client
  ne fait : listes vides et erreurs 500 imputées à tort à l'application.
- **Donner aux pièces à défaut un nom à elles.** Quand un fichier caché portait le nom d'un fichier visible, l'écart était attribué au
  mauvais.
- **Relire dans un vrai navigateur ce qu'un assainisseur rend.** L'oracle et le code partageaient la même bibliothèque HTML.
- **Un sabotage doit viser un geste fréquent du générateur.** Un premier sabotage de R4, sur les homonymes, n'a rien montré en 40 s :
  le cas n'avait pas été tiré. Il a été remplacé.
- **Stryker : le filtre des tests liés manque à `epreuve.py mutation`.** Sans lui, la seule préparation sur 5 261 tests dépassait dix
  minutes. `/mutation` l'applique déjà.
