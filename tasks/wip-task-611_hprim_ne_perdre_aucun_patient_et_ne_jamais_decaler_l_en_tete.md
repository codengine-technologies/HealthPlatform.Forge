# task-611 — HPRIM : ne perdre aucun patient et ne jamais décaler l'en-tête

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: E009
**Type**: fix

> Demande humaine du 2026-12-24. Défauts trouvés par l'essai de fichiers abîmés :
> `Docs/audits/tests/essais-2026-12-24/rapport.md`, cas F1, F2 et F3.

## Constat

Rejoué sur `HprimReader` et `HprimMedicalDocuments` (`67267b03`), avec deux patients fictifs, DUPONT (potassium 4,1) et
MARTIN (potassium 6,8) :

| Cas | Fichier reçu | Ce que l'application lit |
|---|---|---|
| F1 | Deux patients, le fichier finit par `****FIN****`, sans `****FINFICHIER****` | DUPONT seul. **MARTIN et son 6,8 manquent** ; seul le compteur technique `trailing_data_ignored` le dit |
| F2 | `****FINFICHIER****` après chaque patient (deux fichiers mis bout à bout) | DUPONT seul, **sans aucun signal** |
| F3 | Une ligne vide en tête du fichier, ou entre deux patients | Patient « LABO DU CENTRE Dupont », sans date de naissance : tout l'en-tête est décalé d'une ligne |

**Causes** (`src/Application/Hprim/HprimReader.cs`) :

- F1 : la dernière ligne du fichier n'est jamais lue comme fin de résultat (`HasEndOfResultFrom`, règle reprise de Weda).
- F2 : la boucle de `Read` s'arrête au premier `****FINFICHIER****`, quoi qu'il suive.
- F3 : l'en-tête est lu à positions fixes depuis la première ligne, vide ou non.

**Ce qui limite l'effet** : le fichier `.hpm` reste en pièce jointe, lisible tel quel (task-535). Rien ne dit pourtant au
médecin qu'il doit l'ouvrir.

**Fréquence : inconnue.** Les fichiers de l'essai sont fabriqués. Si l'humain indique un dossier de vrais fichiers de
laboratoire avant `/start`, compter les trois cas et noter ici **les seuls nombres** : aucun nom, aucun extrait, aucun
fichier copié. Sans dossier, la task se fait quand même.

## Objectif

Chaque patient d'un fichier HPRIM donne son compte rendu, sous sa propre identité, même quand le fichier finit mal ou
contient des lignes vides en trop.

## Règles

1. **F1** — une fin de résultat (`****FIN****` ou `***FIN***`) placée sur la dernière ligne du fichier est lue. Le dernier
   patient donne son compte rendu.
2. **F2** — après `****FINFICHIER****`, la lecture reprend si la suite est un résultat complet : douze lignes d'en-tête
   plausibles, puis une fin de résultat.
3. **F3** — les lignes vides placées avant un en-tête sont ignorées quand l'en-tête devient ainsi plausible. Une ligne vide
   à l'intérieur de l'en-tête (adresse absente) garde sa place : elle est normale.
4. **En-tête plausible** : la date de naissance (7e ligne) ou la date du résultat (10e ligne) se lit comme une date. Un
   en-tête qui n'est plausible nulle part se lit comme aujourd'hui.
5. **Au doute, ne rien inventer** : une suite sans résultat complet reste ignorée, comme aujourd'hui. Elle est comptée par
   `trailing_data_ignored`, y compris après `****FINFICHIER****`.
6. **Jamais un résultat sous le nom d'un autre patient** (task-468).
7. Un fichier bien formé donne exactement le même résultat qu'avant.

**Hors périmètre** : F8, le `****FIN****` du premier patient absent ou mal écrit (ses résultats et ceux du suivant se
mélangent). Le corriger demande de reconnaître un en-tête au milieu d'un texte : décision humaine à part. Weda n'est pas
modifié.

## Definition of Done

- [ ] Tests unitaires de `HprimReader`, **vus rouges** puis verts : F1, F2, F3 en tête et F3 entre deux patients ; chaque
      patient a son nom, sa date de naissance et son résultat
- [ ] Mêmes tests avec `***FIN***`, et avec les fins de ligne `\n`, `\r\n` et `\r`
- [ ] Tests de non-régression : données parasites après le dernier résultat (test existant inchangé), ligne d'adresse
      vide dans l'en-tête, limite de 100 résultats, en-tête sans aucune date
- [ ] Données parasites après `****FINFICHIER****` : ignorées et comptées, vu rouge
- [ ] Test d'intégration de bout en bout (règle 1b), **vu rouge** : un message reçu avec le fichier du cas F1 rend, par la
      route de lecture du message, deux comptes rendus, chacun avec son patient et son potassium ; même preuve pour F3
- [ ] `EssaiFuzz-HprimFuzz.cs.txt` rejoué dans une copie jetable : plus aucun résultat perdu quand le seul défaut est
      « sans FINFICHIER » ou « FINFICHIER entre deux patients », plus aucune identité fausse quand le seul défaut est « ligne
      vide en tête ». Avant → après au `## Develop log`
- [ ] Aucune ligne de journal ne contient un nom, un résultat ou un extrait du fichier
- [ ] Aucun changement de contrat ; `contract_impact.py check` sans impact
- [ ] Build et suite complète d'api-mail verts

## Manual Test Plan

- Lancer l'application comme d'habitude sur le poste, avec une boîte de test.
- Préparer un fichier `essai.hpm` avec deux patients fictifs, finissant par `****FIN****`, sans `****FINFICHIER****`.
- L'envoyer en pièce jointe à la boîte, puis ouvrir le message : **les deux comptes rendus sont là**, chacun au bon nom,
  avec sa date de naissance et ses résultats.
- Recommencer avec une ligne vide ajoutée tout en haut du fichier : même affichage.
- Ouvrir un ancien message HPRIM : son compte rendu n'a pas changé.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Le HPRIM n'est pas un document du Ségur.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable.
- **INS** : le HPRIM ne porte pas d'INS. L'identité lue reste non qualifiée ; les règles de rattachement de task-468 ne
  changent pas.
- **Authentification PS** : inchangée.
- **Habilitations** : inchangées (règle 14).
- **Interop CI-SIS** : non applicable (format HPRIM Santé, hors CI-SIS).
- **Tracé PGSSI-S** : inchangé. Compteurs techniques seulement, sans donnée de santé.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun changement.
- **Hébergement HDS** : inchangé. Données de test fictives.
- **AIPD / impact RGPD** : inchangé. Aucune donnée nouvelle ; les données déjà reçues sont lues en entier.

## Notes pour la chaîne

- Les messages déjà analysés ne sont pas relus : la correction vaut pour les fichiers lus après elle. Une reprise de
  l'existant serait une autre task.
- Pas de nouveau scénario e2e : le parcours de lecture ne change pas.
