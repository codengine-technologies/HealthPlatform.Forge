# todo-task-534.md — HPRIM : afficher le patient et le contenu dans weda2 et le mobile

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-4
**Dependencies**: task-468 (mergée d'abord : elle apporte le seed e2e `hprim-deux-patients`)
**Epic**: E009

> Décision humaine du 2026-12-15, prise pendant la recette de task-468 sur le poste : les écarts d'affichage HPRIM
> constatés ne bloquent pas task-468 (ils lui sont antérieurs, commit `20363c73` de l'intégration weda2) et font
> l'objet de cette US. Arbitrages du même jour :
> - la vue du document HPRIM montre **le texte du laboratoire et les résultats décodés** (libellé, valeur, unité,
>   bornes, indicateur du biologiste), pas le fichier brut ;
> - l'US couvre **weda2 et le mobile**.

## Objectif

Un mail de laboratoire peut porter plusieurs comptes rendus, un par patient. Le médecin doit savoir, sans ouvrir
chaque document, **de quel patient il s'agit**. Et quand il ouvre un compte rendu HPRIM, il doit le voir **comme un
HPRIM** : son texte et ses résultats, sans libellé « CDA ».

### Ce que la recette de task-468 a vu (mail UID 16330 de la boîte de test de Virginie, weda2)

Le mail portait un fichier HPRIM à deux résultats, GIRAUD Eric puis ROUX Arthur, et un PDF par patient. Le serveur
est juste : chaque document a son patient, ses résultats et son PDF (vérifié en base).

1. **Onglets du mail** : les deux onglets s'intitulent « Résultats de biologie », sans nom de patient
   (`mail-body.component.ts`, `tabs` : `label = doc.documentTitle`). En plus, l'onglet de ROUX (résultat 2 sur 2) est
   **avant** celui de GIRAUD (résultat 1). L'ordre suit `medicalDocuments` tel que le serveur le rend. La cause n'est
   pas établie.
2. **Vue Biologie** : chaque bloc n'affiche que le titre du document et sa date, jamais le patient
   (`libs/mss/src/ui/biology/biology.component.html:58`). Deux blocs « Résultats de biologie » du même jour ne se
   distinguent pas.
3. **Bouton « CDA structuré »** : il est écrit en dur pour tout document médical, HPRIM compris
   (`mail-body.component.html:97`, titre « Voir le document structuré (CDA) » ; idem
   `features/patient/components/medical-document-modal/medical-document-modal.component.html:54`). Pourtant, le
   serveur envoie `format = HPRIM`.
4. **Contenu de la vue HPRIM** : elle n'affiche que le texte lisible. Les lignes `****LAB****`, `RES|` et `TEX|` sont
   retirées à l'arrivée (`HprimStructuredResults.WithoutTechnicalLines`, task-392), et les valeurs ne se voient que
   dans l'onglet Biologie. Le médecin qui ouvre le document ne voit donc pas le résultat.

### Ce qui est déjà juste sur le mobile

Le mobile affiche déjà un document HPRIM comme l'humain l'a choisi : son tableau de résultats, puis son texte
(`Client/Mobile/.../mail-body.component.html`, bloc `isHprimDocument`, task-392). Il n'a pas de bouton « CDA ». En
revanche, il ne nomme pas non plus le patient : ni l'en-tête du document (`doc-pane-title`), ni l'en-tête des blocs
de la vue Biologie (`biology.component.html:27`).

### Attendu

- **Patient nommé**, pour tout document médical (HPRIM et CDA) d'un mail qui en porte plusieurs, et aussi quand il
  n'y en a qu'un :
  - weda2 : l'onglet du document porte le patient (« Résultats de biologie — GIRAUD Eric ») ;
  - mobile : l'en-tête du document porte le patient (les onglets du mobile restent courts) ;
  - les deux clients : chaque bloc de la vue Biologie porte le patient et sa date de naissance, à côté du titre et
    de la date du document.

  Le patient affiché est **celui qu'écrit le document** (nom, prénom, date de naissance lus dans le HPRIM ou le CDA),
  pas la fiche rattachée : le médecin compare ce qu'a écrit le laboratoire à sa fiche. Un document sans nom de
  patient garde l'affichage actuel.
- **Ordre des documents** : celui du fichier reçu (résultat 1, puis résultat 2), sur les deux clients.
- **Libellé selon le format** (weda2, message et fiche patient) : « HPRIM » pour un document HPRIM, avec le titre
  « Voir le compte rendu HPRIM » ; « CDA structuré » reste pour un CDA.
- **Contenu de la vue HPRIM** (weda2, message et fiche patient) : le tableau des résultats du document, avec le
  même rendu que la vue Biologie (indicateur du biologiste mis en évidence, bornes à côté de la valeur, jamais
  d'anomalie déduite des bornes : garde-fou de task-392), puis le texte du laboratoire. C'est le comportement du
  mobile. Aucune ligne technique (`RES|`, `TEX|`, `****LAB****`) n'est affichée.
- L'onglet Biologie et l'acquittement ne changent pas.

## Definition of Done

- [ ] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] Ordre des documents : cause établie et consignée dans le `## Develop log`. Si elle est côté serveur, test
      d'intégration de bout en bout pour le contenu d'un mail HPRIM à deux résultats : `medicalDocuments` est dans
      l'ordre du fichier (résultat 1 puis 2), lu dans la réponse réelle (cas nominal + un mail à un seul document),
      vu rouge (règle 1b). Si elle est côté client, test de composant vu rouge sur les deux clients.
- [ ] weda2, tests de composant : libellé de l'onglet avec patient ; libellé « HPRIM » / « CDA structuré » selon le
      format (message et fiche patient) ; vue HPRIM = tableau des résultats puis texte ; en-tête de bloc Biologie avec
      patient et date de naissance ; document sans nom de patient inchangé
- [ ] Mobile, tests de composant : en-tête du document avec patient ; en-tête de bloc Biologie avec patient et date de
      naissance
- [ ] Scénario **E2E-BIO-010** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client requis :
  - titre : « Un mail de laboratoire à deux patients se lit patient par patient » ;
  - attendu : deux comptes rendus HPRIM d'un même mail se distinguent par leur patient (onglet ou en-tête du document,
    blocs de la vue Biologie), dans l'ordre du fichier ; sur weda2, le bouton du document s'intitule « HPRIM » et sa
    vue montre les résultats du patient, sans ligne technique ;
  - seed : `hprim-deux-patients` enrichi de résultats structurés différents par patient, ou un seed dédié (choix de
    `/develop`, sans casser E2E-PATIENT-005) ;
  - clients : mobile requis, angular requis.
- [ ] Trou du filet : E2E-BIO-010 prouvé rouge sur le code d'avant (au moins le patient absent des blocs Biologie,
      voie Angular), puis vert. Une ligne est ajoutée dans `conventions/e2e.md` : un mail à plusieurs patients doit
      affirmer quel patient chaque document affiche, pas seulement le nombre de documents.
- [ ] `/e2e` vert sur les deux clients : socle et scénario ajouté
- [ ] Aucune donnée de santé dans les logs ajoutés ; aucun NIR, INS ou NIA affiché dans les libellés ajoutés
- [ ] Textes de l'interface en français, sans texte en dur hors du mécanisme de libellés de chaque client ;
      `data-testid` sur tout élément ajouté

## Manual Test Plan

- Montage : `/recette task-534` sur le poste (weda2 https://localhost:4200, mobile http://localhost:8100).
- Données : le dossier `C:\temp\recette-468\1-hprim-deux-patients\` (généré pour la recette de task-468, patients
  de test existants de la boîte de Virginie). S'envoyer un mail avec `resultat.hpm`, `GIRAUD_Eric.pdf` et
  `ROUX_Arthur.pdf` en pièces jointes. Si le dossier a disparu, prendre deux patients de test existants et deux
  résultats différents (dont un signalé `H` ou `L`).

1. weda2, ouvrir le mail. Les onglets s'intitulent « Résultats de biologie — GIRAUD Eric » puis
   « Résultats de biologie — ROUX Arthur », dans cet ordre.
2. Onglet Biologie : deux blocs, chacun avec son patient et sa date de naissance ; l'hémoglobine basse de GIRAUD
   est sous GIRAUD, les plaquettes de ROUX sous ROUX.
3. Onglet de GIRAUD : le bouton s'intitule « HPRIM ». Cliqué, il montre le tableau des résultats de GIRAUD
   (hémoglobine signalée `L` mise en évidence), puis le texte du laboratoire. Aucune ligne `RES|`.
4. Rattacher le document de GIRAUD, ouvrir sa fiche patient, puis le document : même libellé « HPRIM », même
   contenu.
5. Un mail avec un CDA (par exemple `C:\temp\recette-468\3-ins-corse\IHE_XDM.ZIP`) : le bouton s'intitule toujours
   « CDA structuré ».
6. Mobile, même mail : l'en-tête de chaque document et les blocs de la vue Biologie nomment le patient, dans l'ordre
   GIRAUD puis ROUX.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet), réception de comptes rendus de biologie.
- **Vague Ségur** : hors Ségur. Amélioration de l'affichage, sans exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable. L'US sert l'identito-vigilance à l'affichage (le médecin voit à quel
  patient appartient chaque compte rendu avant de le rattacher), sans changer le rattachement.
- **INS** : non applicable. L'INS n'est ni lu ni affiché par cette US ; les traits affichés sont ceux qu'écrit le
  document (nom, prénom, date de naissance), déjà présents dans le contrat (`patientLastName`, `patientFirstName`,
  `patientBirthDate`).
- **Authentification PS** : inchangée (session PSC / e-CPS de la messagerie).
- **Habilitations** : inchangées. Lire un document de la boîte suppose le verdict de l'opérateur (règle 14).
- **Interop CI-SIS** : HPRIM Santé (lignes `RES|`, déjà décodées par task-392) et CDA r2 ; aucun format nouveau.
- **Tracé PGSSI-S** : inchangé. L'ouverture d'un document est déjà tracée au nom de son auteur réel ; un changement
  d'affichage n'ajoute aucun acte.
- **Suppression de données vues par le médecin (règle 7c, point 5)** : aucune.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun nouveau (codes d'analyse HPRIM du laboratoire, inchangés).
- **Hébergement HDS** : oui, environnement existant. Aucune donnée de santé nouvelle.
- **AIPD / impact RGPD** : inchangée.

## Branches
> Pré-flight : aucun dépôt basculé (tous sur leur branche d'intégration).

- `api-mail` (pushed) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu
- `client-angular` (pushed, TFS) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-534-hprim-afficher-le-patient-et-le-contenu

## Timings

*(généré par `tools/timing/report.sh --task task-534 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 49 s | — | — | — | — |
| **Total cycle** | | **49 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
