# Épreuve « rattachement d'un document au bon patient »

Campagne du 2026-12-24, api-mail `c878088b`. Huit règles, 1 293 suites de gestes sur la vraie API et une vraie base
PostgreSQL, trois graines, 60 secondes. Aucun correctif, aucune task rédigée : l'humain choisit.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Preuve que l'épreuve sait la voir casser |
|---|---|---|---|---|
| R1 | Nom ou date de naissance contraires : jamais rangé seul (INS, identité provisoire) | 430 | 0 | sabotage vu : contrôle retiré pour l'identité provisoire |
| R2 | Même règle pour un numéro sans type connu | 187 | 124 | écarts : E1 |
| R3 | Sans INS : ni rangé seul, ni fiche créée | 358 | 0 | sabotage vu : INS vide acceptée |
| R4 | Le classement ne dépend pas de l'ordre d'arrivée | 431 | 135 | écarts : E3, E4, E5 |
| R5 | Un geste à la main survit au déplacement et à la relecture | 153 | 0 | sabotage vu : auteur oublié au retour du document |
| R6 | Un document est dans un dossier ou « à intégrer », jamais nulle part | 6 740 | 0 | sabotage vu : INS refusée absente du compteur |
| R7 | Un geste périmé est refusé, un geste accepté porte son auteur | 2 018 | 165 | écarts : E6, E7 |
| R8 | Prénom contraire : jamais rangé seul | 231 | 147 | écarts : E2 |

Le nombre d'écarts mesure le générateur, pas la vie réelle. Tous les écarts de R7 viennent des gestes simultanés : les
écrans périmés, eux, sont toujours refusés.

## Constats

### E1 — Un numéro d'un type non contrôlé range le document sans regarder le nom
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:532`
- **Cause** : le nom et la date ne sont comparés que pour l'INS et l'identité provisoire (`RequiresSafeIdentity`). Pour tout autre type, seul le numéro compte.
- **Effet pour le médecin** : le document d'une personne apparaît dans le dossier d'une autre, sans alerte.
- **Gravité** : critique
- **Fréquence** : théorique
- **Issue** : humain
- **Rejeu** : graine 10000017

Pourquoi théorique : le lecteur CDA (`CDAParser.cs`, dépôt interop) ne garde un numéro que s'il porte l'un des quatre
types officiels, et HPRIM n'en transmet aucun. Restent les deux types **de test**, qui échappent eux aussi au contrôle
(lu dans `InsIdentityDomain`, non tiré) : cela concerne la formation, pas la production.

### E2 — Le prénom n'est jamais comparé : un jumeau est rangé chez l'autre
- **Règle** : R8
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/PatientIdentityCheck.cs:50`
- **Cause** : le contrôle compare le nom de naissance et la date de naissance, pas le prénom.
- **Effet pour le médecin** : si un émetteur met l'INS d'un jumeau sur le document de l'autre, ou l'INS d'un proche de même nom sur un document sans date de naissance, le document entre dans le mauvais dossier sans alerte. L'écran ne propose alors ni « Changer de patient » ni « Détacher » (voir O1).
- **Gravité** : critique
- **Fréquence** : rare
- **Issue** : task
- **Rejeu** : graine 30000348

Rare : il faut une erreur de l'émetteur, et deux personnes de même nom avec la même date ou une date absente.
**Précaution pour le correctif** : le lecteur CDA garde le dernier prénom du document, qui peut être le prénom utilisé et
non le prénom de naissance. Une comparaison brute enverrait des documents justes dans « à intégrer ».

### E3 — Un patient au nom en deux mots, connu d'abord par son message, bloque ses documents suivants
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/PatientMessageHelper.cs:44`
- **Cause** : la fiche créée depuis un message de Mon Espace Santé ne garde que le dernier mot du nom : « Marie LE GALL » devient « GALL ». Le compte rendu suivant, au nom de « LE GALL », est alors jugé contraire à la fiche.
- **Effet pour le médecin** : la fiche porte un nom tronqué, et chaque compte rendu suivant de ce patient reste « à intégrer » au lieu d'être rangé. Rien n'est perdu.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 20000215

Occasionnel : les noms en plusieurs mots (LE, DE LA, doubles noms) sont ordinaires, mais il faut que le patient écrive
avant l'arrivée de son premier compte rendu. À confirmer : la forme réelle du nom d'expéditeur de Mon Espace Santé. Le
code suppose « Prénom Nom », et les bases de dev n'ont plus aucun message de patient pour le vérifier.

### E4 — Le premier document fixe le nom de la fiche, même s'il est faux
- **Règle** : R4
- **Verdict** : question
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:547`
- **Cause** : un émetteur qui met le nom d'usage à la place du nom de naissance crée la fiche sous ce nom. Les documents justes contredisent ensuite la fiche.
- **Effet pour le médecin** : les documents justes restent « à intégrer », alors que le document fautif est rangé.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000418

R1 et R4 s'opposent ici : refuser est prudent, mais donne raison au premier arrivé. Rare : le lecteur ne prend que le nom
déclaré « de naissance », il faut donc que l'émetteur se trompe de case.

### E5 — Deux fiches pour un même numéro : un document sans type choisit selon l'ordre
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/MailRepository.cs:598`
- **Cause** : quand un numéro existe sous deux types, un document sans type prend la première fiche venue.
- **Effet pour le médecin** : le message du patient peut se retrouver dans l'une ou l'autre de ses deux fiches.
- **Gravité** : mineur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 20000146

Théorique : il faudrait le même numéro sous deux types différents pour une même personne.

### E6 — Deux changements de patient simultanés : la fiche de l'un, le nom de l'autre
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:999`
- **Cause** : le patient attendu est lu puis comparé, sans verrou jusqu'à l'écriture. Les deux gestes passent. Chacun n'écrit que les champs qu'il change : quand B était déjà l'auteur, son nom n'est pas réécrit, et le document finit dans la fiche choisie par B au nom de A.
- **Effet pour le médecin** : les deux personnes voient « rattaché », une seule a raison. L'écran « rattaché par » peut nommer la mauvaise personne, contre la règle 14. Le journal d'audit, lui, garde les deux gestes.
- **Gravité** : critique
- **Fréquence** : théorique
- **Issue** : humain
- **Rejeu** : graine 20000331

Théorique : les deux clics doivent tomber dans la même fraction de seconde. Le geste simultané dépend du système : la
graine rejoue la suite de gestes, pas toujours l'entrelacement.

### E7 — Deux premiers rattachements simultanés : une erreur technique au lieu d'un refus
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/PatientRepository.cs:1041`
- **Cause** : même course qu'E6. Ici l'unicité en base arrête le second geste, mais l'erreur remonte en 500 au lieu d'un 409.
- **Effet pour le médecin** : un message d'échec générique au lieu de « le rattachement a changé entre-temps ». Le premier geste est bien gardé, et un nouvel essai donne le bon message.
- **Gravité** : mineur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 20000285

Un même correctif, une écriture conditionnée au patient attendu, réglerait E6 et E7.

## Observation hors règles

**O1 — Un document porteur d'une INS ne se corrige pas à l'écran** (lu dans le code, non joué). Les deux clients ne
montrent « Changer de patient » et « Détacher » que pour un document **sans** INS (`isAttachedByHand`, dans
`manual-attachment-panel.component.ts` de client-mobile et de client-angular). Or, depuis task-468, un document dont
l'INS est refusée se range à la main, et le serveur prévoit que ce choix se corrige à la main. Si le médecin se trompe
de patient à ce moment-là, aucun bouton ne lui permet de revenir en arrière. De plus, un document rangé dans la fiche de
son propre numéro est verrouillé par le serveur lui-même, même si le nom la contredit (vu pendant les tirs : 409).
C'est un choix écrit et testé pour une INS juste ; la question se pose pour une INS fautive.

## Tests à ajouter

Complément du 2026-12-25 (demande humaine) : l'épreuve juge l'application, cette partie juge les **tests existants**.

**Stryker** (5.2.0, 5 min 33, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `PatientIdentityCheck.cs` | 24 | 2 | 92,3 % |
| `PatientMessageHelper.cs` | 15 | 0 | 100 % |
| `InsIdentityDomain.cs` | 13 | 0 | 100 % |
| `DocumentWorkStateRelinker.cs` | 26 | 6 | 81,2 % |
| `MailRepository.cs` (rangement) | 62 | 5 | 92,5 % |
| `PatientRepository.cs` (rattachement manuel) | 30 | 39 | 43,5 % |

Sur les 52 erreurs non vues, dix ont été retenues pour leur effet métier. Elles ont été rejouées avec les quatre sabotages
contre les tests existants, **intégration comprise** : 11 défauts sur 14 sont vus. Le 43,5 % du rattachement manuel est donc
trompeur : les tests d'intégration en gardent les effets essentiels (auteur, geste conservé, geste oublié, doublons).

Trois défauts ne font rougir aucun des tests joués (suites `application`, `infrastructure`, `api` et `integration`) ;
`domain.tests` n'a pas été rejoué, aucun de ces défauts n'est dans `Domain` :

| Défaut | Test à ajouter | Niveau | Effet si le code casse |
|---|---|---|---|
| **R6** | un document dont l'INS a été refusée compte « à intégrer » quand le message est lu seul (`MailRepository.cs:1354`) | intégration, avec un test de dépôt | le document n'est dans aucune fiche et rien ne le signale. Ce compteur est calculé à deux endroits ; un seul est gardé (`:2867`) |
| **S1** | une clé d'INS faite d'un chiffre et d'une lettre est refusée (`PatientIdentityCheck.cs:36`) | unitaire | une exception au lieu d'un refus |
| **S10** | le message d'un patient complète l'adresse absente de sa fiche, sans remplacer celle qui y est (`MailRepository.cs:671`) | dépôt ou intégration | l'adresse connue du patient est écrasée |

Les trois tests sont écrits dans `RattachementTestsAjoutes.cs.txt` : verts sur le code sain (6 cas), rouges avec les
défauts (5 cas sur 6). Ils ne sont **pas** dans api-mail. En **tests de propriété** permanents, la comparaison des identités et la
lecture du nom sont déjà demandées par task-612 et task-613.

**Précision du 2026-12-25, portée de R6** : la lecture courante d'un message passe par l'autre calcul, déjà gardé. Celui-ci
n'atteint l'écran que lorsque le message d'origine est renvoyé après une nouvelle version ou une demande de suppression.
L'effet est donc une pastille « à rattacher » absente jusqu'au rechargement, plus limité que ce que dit le tableau.
Tests demandés par task-614.

## Limites

- 42 survivants de Stryker n'ont pas été rejoués contre les tests d'intégration : plusieurs touchent les mêmes lignes que
  les dix retenus, les autres restent sans verdict.

- Les écrans ne sont pas joués : les effets affichés sont lus dans le code des clients.
- L'extraction de l'identité depuis le fichier n'est pas éprouvée : le générateur part de l'identité déjà lue.
- « Numéro sans type » et « type inconnu » sont des formes que le lecteur CDA ne produit pas (E1).
- Le nombre de vérifications de R5 (153) est le plus faible ; il couvre le rattachement et le détachement.

## Ce que la campagne apprend sur la méthode

- **Vérifier qu'une forme peut arriver avant de la tirer.** Le numéro sans type a produit le plus grand nombre d'écarts
  de R2, et le lecteur l'écarte en amont. Le lire d'abord aurait évité de poser à l'humain une question théorique.
- **Tirer le geste simultané depuis chaque état.** Limité aux documents sans fiche, le premier générateur ne montrait
  qu'une erreur 500. Étendu aux documents déjà rattachés, il a trouvé l'auteur erroné (E6).
- **Un défaut trouvé fait lire l'écran d'à côté.** O1 vient de la question « comment le médecin corrige-t-il ? ».
- **Un défaut non vu se rejoue sur la suite entière.** S6 semblait non gardé avec les classes proches ; un test, ailleurs,
  le voyait. Poser ensemble tous les défauts non vus coûte une seule passe (12 min) au lieu d'une par défaut.
- Trois tours d'ajustement : couverture du prénom et des retours, gestes simultanés, un faux écart retiré.
