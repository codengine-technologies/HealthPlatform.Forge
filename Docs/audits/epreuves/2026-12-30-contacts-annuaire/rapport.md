# Épreuve « contacts, annuaire santé, ajout et modification d'un contact »

Campagne du 2026-12-30, api-mail `2ab636e0`. Sept règles validées par l'humain, sur la vraie API et une vraie base
PostgreSQL, trois graines : 9 399 cas sur le carnet, 1 296 mondes d'annuaire simulé (huit recherches chacun). Aucun
correctif, aucune task rédigée : l'humain choisit.

## Résultat des règles

Aucune règle ne tient en entier. La dernière colonne montre que l'épreuve voit aussi casser la partie qui tient.

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Ce qui est saisi est gardé, ou refusé avec un motif | 2 149 | 765 | E1, E2 | notes oubliées à la création |
| R2 | Une modification du médecin n'est jamais effacée sans signal | 3 524 | 840 | E3, E4 | un document remplace le téléphone |
| R3 | Une personne, une fiche | 984 | 436 | E5 | fiche importée de l'annuaire non reconnue |
| R4 | Deux RPPS différents, deux fiches | 979 | 482 | E6 | document rattaché par l'adresse partagée |
| R5 | Refaire ne change rien | 981 | 353 | E7, E8 | adresse ajoutée à chaque import |
| R6 | Le carnet se cherche par nom, prénom ou les deux, sans accents | 30 372 | 16 469 | E9 | prénom retiré de la recherche |
| R7 | Dans l'annuaire, chaque critère compte, rien ne manque en silence | 42 161 | 2 898 | E10, E11 | panne partielle tue |

Le nombre d'écarts mesure le générateur, pas la vie réelle.

**Ce qui tient dans ces règles** :
- notes sur plusieurs lignes, guillemets et chevrons dans un nom, RPPS avec espaces, adresse par défaut (R1) ;
- le nom, le téléphone, la spécialité et les notes corrigés par le médecin ne sont pas remplacés par un document (R2) ;
- plusieurs documents du même patient ou du même praticien, même reçus ensemble, donnent une seule fiche si le numéro est
  écrit pareil (R3) ;
- deux praticiens d'un même secrétariat restent séparés par les documents et la création à la main (R4) ;
- un nom ou un prénom seul, écrit avec ses accents, est trouvé (R6) ;
- une recherche d'annuaire par nom bien écrit trouve le praticien avec toutes ses adresses, et une panne partielle est
  annoncée (R7).

## Constats

### E1 — Un téléphone, un RPPS ou une adresse refusés sont effacés, et l'enregistrement réussit
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/InputSanitizer.cs:79`
- **Cause** : une valeur qui n'a pas la forme attendue est remplacée par du vide, sans erreur. Même geste pour l'adresse (`:69`) et le RPPS (`:89`). Une spécialité perd ce qui est entre chevrons (`:58`).
- **Effet pour le médecin** : « 01 02 03 04 05 poste 12 » ou deux numéros séparés par « / » disparaissent, et l'ancien numéro avec. L'enregistrement réussit, et le mobile affiche « Contact mis à jour. ».
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10002127

Occasionnel : un poste ou un second numéro est ordinaire pour un secrétariat. Autres rejeux : deux téléphones 10002148,
numéro ADELI 20000607, RPPS incomplet 20000471, adresse avec apostrophe 10000542 ou accent 10000209, chevrons 10000441. Les
deux écrans acceptent ces adresses avant l'envoi, et aucun ne contrôle la forme du téléphone.

### E2 — Saisir un RPPS déjà porté par une autre fiche donne une erreur sans explication
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ContactRepository.cs:285`
- **Cause** : la base refuse le doublon, mais seul un autre type de conflit est traduit. La réponse est une erreur 500. La création, elle, traduit ce refus.
- **Effet pour le médecin** : sur le web, rien ne s'affiche et la fiche reste ouverte. Sur mobile, un message d'erreur général. Rien n'est enregistré.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000234

Rare : il faut deux fiches créées par des documents, et corriger à la main le numéro de l'une.

### E3 — Deux personnes modifient la même fiche : la seconde efface la première sans le dire
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ContactRepository.cs:179`
- **Cause** : l'enregistrement remplace toute la fiche par l'écran de celui qui enregistre, favori compris (`:191`). Rien ne vérifie que la fiche a changé depuis son ouverture.
- **Effet pour le médecin** : la secrétaire corrige le téléphone, le médecin enregistre une note depuis un écran ouvert avant : l'ancien téléphone revient. Les deux ont vu un enregistrement réussi.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000445

Occasionnel : il faut une boîte à plusieurs et un écran resté ouvert. La même personne sur deux appareils suffit aussi.
Autres rejeux : même champ 10000288, favori perdu 10000156, en même temps 30000008. task-379 avait laissé ce point hors de
son périmètre ; la règle validée le demande maintenant.

### E4 — Une adresse ou un téléphone retiré par le médecin revient avec le document suivant
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/PractitionerContactService.cs:144`
- **Cause** : un document complète tout ce qui manque. Le code ne distingue pas « jamais renseigné » de « retiré exprès ».
- **Effet pour le médecin** : une adresse périmée, remplacée à la main, revient à côté de la bonne et se propose de nouveau à la rédaction.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000405

Compléter une fiche est voulu (commentaire `:124`) ; ce qui ne l'est pas, c'est d'annuler un choix. Il faut que le confrère
envoie encore des documents portant l'ancienne adresse. Autres rejeux : téléphone vidé 10000009, spécialité vidée 10000049.

### E5 — Un confrère importé de l'annuaire a une seconde fiche dès son premier document
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/PractitionerContactService.cs:96`
- **Cause** : l'annuaire donne le RPPS sur 11 chiffres, un document peut l'écrire sur 12, avec un « 8 » devant. Les deux écritures sont comparées telles quelles. Le générateur de documents d'api-mail connaît déjà cette différence (`IheXdmEnvelopeService.cs:119`).
- **Effet pour le médecin** : deux fiches pour le même confrère. Les notes et le favori sont sur l'une, les coordonnées des documents arrivent sur l'autre.
- **Gravité** : mineur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 10000032

Courant : les 8 documents de test sur 8 écrivent l'auteur sur 12 chiffres. La part dans les vrais documents n'est pas
mesurée. Avec des documents seuls, les deux écritures font aussi deux fiches (10000076). Les doublons déjà créés resteront :
leur fusion est un choix de l'humain.

### E6 — Importer un carnet remplace un confrère par un autre qui partage son adresse
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/VCardService.cs:145`
- **Cause** : sans fiche au même RPPS, l'import prend la première qui partage une adresse, même si son RPPS est différent. Le nom et le RPPS du fichier remplacent les siens (`:155` à `:159`).
- **Effet pour le médecin** : le Dr Alpha disparaît, sa fiche porte le nom et le RPPS du Dr Bravo, et garde les notes d'Alpha. Le compte rendu annonce une simple mise à jour. Aucun retour possible.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 30000028

Rare : il faut un fichier qui porte les RPPS, donc exporté d'une autre boîte de l'application, et un secrétariat partagé. Les
deux dans le même fichier : 20000032. La fiche d'aide « contacts » décrit la reconnaissance par l'adresse : à corriger avec le code.

### E7 — Une adresse en majuscules s'ajoute de nouveau à chaque document
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/PractitionerContactService.cs:144`
- **Cause** : l'adresse du document est comparée telle quelle à celle de la fiche, déjà passée en minuscules et sans espaces. Elle paraît toujours nouvelle.
- **Effet pour le médecin** : la même adresse deux fois, puis trois, puis dix dans la fiche.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30001397

Fréquence inconnue, donc « rare » : la casse des adresses dans les vrais documents n'est pas mesurée. Avec des espaces :
10002253. Même ligne qu'E4 : à corriger dans la même task si E4 est retenu.

### E8 — Réimporter son propre carnet peut fusionner deux contacts
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/VCardService.cs:145`
- **Cause** : même cause qu'E6. Deux contacts sans RPPS qui partagent une adresse sont pris pour la même personne, alors que leurs noms diffèrent.
- **Effet pour le médecin** : l'un des deux prend le nom et le téléphone de l'autre. Son vrai nom est perdu.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 30001307

Rare : il faut deux contacts sans RPPS sur la même adresse, puis un réimport. Deux autres effets du réimport, plus légers :
un contact sans adresse ni RPPS est créé en double (10001162, rien ne permet de le reconnaître sauf son nom), et un nom de
structure qui contient « ; » est coupé (10001053, `VCardSerializer.cs:151`).

### E9 — « Prénom Nom » ne trouve personne dans le carnet
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/ContactRepository.cs:329`
- **Cause** : le texte entier est cherché dans chaque champ séparément. Aucun champ ne contient à la fois le prénom et le nom. Les accents comptent.
- **Effet pour le médecin** : « Marie Durand » ou « Durand Marie » ne trouve rien, « Lefevre » ne trouve pas « Lefèvre ». Il croit le contact absent. La rédaction d'un message utilise la même recherche, sur le web et sur mobile.
- **Gravité** : majeur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 10000011

Courant : taper le nom complet est le geste naturel. Autres rejeux : nom puis prénom 10000070, sans accents 10000594, accents
écrits par un Mac 10000013. La fiche d'aide conseille un seul mot : elle décrit la limite, à corriger avec le code. La
liste des contacts du mobile a son propre filtre, non éprouvé ici.

### E10 — Une recherche d'annuaire par lieu oublie des confrères et des adresses, et se dit complète
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/AnnuaireSante/DirectorySearchEngine.cs:193`
- **Cause** : la recherche par lieu ou structure ne lit que les activités de ce lieu. L'adresse MSSanté portée par une activité ailleurs n'est pas vue, et le filtre « avec BAL » écarte alors le praticien.
- **Effet pour le médecin** : un cardiologue de la ville, joignable par l'adresse de son autre lieu d'exercice, n'apparaît pas. Sans le filtre, il apparaît sans cette adresse. Cherché par son nom, il est trouvé.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000080

Occasionnel : il faut un praticien à plusieurs lieux dont l'adresse n'est que sur l'un d'eux. « Avec BAL » est coché par
défaut sur les deux écrans. Adresses manquantes : 10000174. Les 7 absences vues pendant une panne partielle (30000040)
viennent de cette cause, pas de la panne.

### E11 — Un RPPS ou un code postal mal écrit est coupé ou ignoré sans le dire
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/AnnuaireSante/AnnuaireSanteService.cs:439`
- **Cause** : le RPPS est coupé à 11 chiffres, ce qui fausse un numéro sur 12. S'il contient un espace ou un point, il est ignoré. Le code postal avec un espace est transmis tel quel (`:445`), et « F-18200 » est ignoré.
- **Effet pour le médecin** : « aucun résultat » pour un numéro recopié d'une fiche venue d'un document, ou une liste trop longue parce qu'un critère n'a pas compté. Aucun message.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000057

Occasionnel à cause d'E5 : les fiches venues des documents montrent un RPPS sur 12 chiffres. Autres rejeux : RPPS avec
espaces 10000347, avec point 10000161, code postal avec espace 10000188, « F- » 10000011. Un RPPS seul mal écrit est arrêté par
l'écran ; accompagné d'un nom, non.

## Observation hors règles

Lu dans le code, **non exécuté** : quand un document porte plusieurs téléphones ou plusieurs adresses, ils sont réunis avec
« ; ». Le nettoyage d'E1 les efface alors tous : la fiche créée n'a ni téléphone ni adresse.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 5 min 05, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `InputSanitizer.cs` | 18 | 0 | 100 % |
| `PatientContactService.cs` | 52 | 10 | 83,9 % |
| `PractitionerContactService.cs` | 46 | 11 | 80,7 % |
| `AnnuaireSanteService.cs` (critères) | 31 | 12 | 72,1 % |
| `VCardService.cs` | 30 | 15 | 66,7 % |
| `ContactRepository.cs` | 52 | 34 | 60,5 % |
| `DirectorySearchEngine.cs` | 13 | 69 | 15,9 % |

Le dernier score ne dit rien : ce moteur est gardé par les tests d'intégration, que Stryker ne joue pas.

Dix erreurs non vues ont été retenues pour leur effet métier et rejouées avec les sept sabotages contre les tests existants,
**intégration comprise** : 10 défauts sur 17 sont vus. Les sept autres ne font rougir aucun test :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **R5** | réimporter deux fois son carnet n'ajoute aucune adresse (`VCardService.cs:165`) | la même adresse s'empile à chaque import |
| **R6** | un contact se trouve par son prénom seul (`ContactRepository.cs:329`) | « aucun contact » pour un confrère présent |
| **S2** | une carte dont une seule adresse est connue complète la fiche (`VCardService.cs:150`) | un doublon à chaque import |
| **S3** | un contact ajouté après une lecture du carnet apparaît à la suivante (`ContactRepository.cs:153`) | le contact créé n'apparaît pas, il est recréé |
| **S8** | le téléphone d'un patient corrigé par le médecin résiste au fixe d'un document (`PatientContactService.cs:82`) | le bon numéro du patient est remplacé |
| **S9** | une modification suit les mêmes contrôles qu'une création (`ContactRepository.cs:162`) | adresses mal formées, adresse par défaut étrangère à la fiche |
| **S10** | un patient venu d'un document est dans le groupe des patients (`PatientContactService.cs:127`) | le groupe « Patients CDA » reste vide |

Les sept tests, tous d'intégration, sont dans `ContactsTestsAjoutes.cs.txt` : verts sur le code sain, chacun rouge sur son
défaut (le défaut R5 fait aussi rougir le test S2). Ils ne sont **pas** dans api-mail.

Contrôle sur les suites entières, les sept défauts posés ensemble : aucun rouge sur `application` (5 267 tests), `domain` (432),
`infrastructure` (780), `api` (1 600) et `integration` (1 891 passés, 18 ignorés).

E1 à E11 auront aussi besoin de leur test permanent : la règle, sur des cas réduits et une graine fixe.

## Limites

- L'annuaire est simulé. Son comportement sur un code postal avec espace est supposé, pas mesuré sur l'annuaire réel.
- Les documents sont joués à l'entrée du service de contacts, sans leur lecture ni le bus de messages.
- Le cache est neutralisé pendant l'épreuve ; seul le test S3 l'exerce.
- Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients.
- L'import depuis l'annuaire vers le carnet, les groupes et le journal des actes ne sont pas éprouvés.
- Les autres erreurs non vues par Stryker n'ont pas été rejouées contre l'intégration. Elles restent sans verdict.

## Ce que la campagne apprend sur la méthode

- **Un sabotage se juge au genre d'écart, pas au total.** Quand une règle a déjà des écarts, un total plus haut peut être du
  bruit (R3 : 436 puis 457). Le genre nouveau, lui, ne trompe pas.
- **Rejouer les genres rares avant d'écrire « tient ».** Sept écarts « panne partielle » semblaient accuser l'annonce des
  pannes ; ils venaient d'E10.
- **Réutiliser les connexions à la base.** Sans réserve, 23 000 connexions en attente ont épuisé les ports du poste et produit
  518 fausses erreurs. La campagne a été rejouée.
- **Vérifier Stryker avant de commencer.** Il manquait sur le poste, ce qui n'a été vu qu'à l'étape 4 bis.
