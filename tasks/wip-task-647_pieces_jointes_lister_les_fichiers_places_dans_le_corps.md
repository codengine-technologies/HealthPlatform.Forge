# task-647 — Tout fichier reçu est listé, même placé dans le corps du message

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E009

> Décision humaine du 2026-12-31 (R1, question Q1) : lister **tout fichier**, sauf une image citée dans le texte **et** affichée.
> Constats **E1, E2 et E8** de l'épreuve « pièces jointes ».
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), `rapport.md`, sur api-mail `e81b534d`.
> Le correctif est dans api-mail. Les deux clients sont listés pour leur scénario e2e, obligatoire des deux côtés.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un confrère vous envoie un compte rendu en PDF. Son logiciel le place dans le texte du message, et non en pièce jointe.

### Le problème

Le message s'ouvre sans aucune pièce, et rien ne le signale. Une photo collée dans le texte laisse un cadre vide.

### Le risque pour vous

Vous ne savez pas qu'un document vous a été envoyé. Si vous transférez le message, le confrère suivant ne le reçoit pas non plus,
et l'envoi est annoncé réussi.

### Le comportement attendu

Tout fichier reçu apparaît dans les pièces jointes, s'ouvre, et part avec un transfert.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Graines |
|---|---|---|---|
| **E1**, critique, occasionnel | R1 : chaque fichier reçu est listé, avec son nom | un PDF, une photo ou un message placés dans le corps sont invisibles | 30000063 (PDF `inline`), 10000022 (PDF sans mention), 30000090 (photo), 40000032 (message joint) |
| **E2**, majeur, occasionnel | R1 | une image collée dans le texte n'est ni affichée ni listée | 40000069 |
| **E8**, majeur, occasionnel | R4 : un transfert part avec toutes ses pièces, ou dit pourquoi | un transfert part sans ces fichiers, sans avertir personne | 40000124, 20000083, 10000112 |

**Site commun** : `src/Application/Helpers/MedicalSourceParts.cs:144` (`VisibleAttachments`), appelé par
`EmailBuildingService.cs:52` et `:139`. Seules les parties marquées « pièce jointe » sont listées, plus les fichiers `.hpm` depuis
task-389.

## Règles

1. Toute partie qui est un fichier est listée : `inline`, sans mention, image, PDF ou message joint.
2. **Exception décidée** : une image citée dans le texte **et** réellement affichée n'est pas listée. Aujourd'hui, aucun des deux
   clients n'affiche ces images (`cid:`) : elles sont donc **toutes** listées.
3. Le texte du message, en version simple ou mise en forme, n'est jamais listé comme un fichier.
4. Une pièce listée s'ouvre et rend le fichier envoyé. Deux pièces de même nom gardent chacune leur contenu : l'ordre de la liste
   et celui du téléchargement restent les mêmes.
5. Un document médical n'apparaît pas deux fois. Le traitement des CDA, `.hpm` et `IHE_XDM.ZIP` ne change pas.

**Conséquence à montrer à l'humain dans la PR** : les logos de signature de confrères apparaîtront aussi dans les pièces jointes. C'est
l'application de la décision. Afficher les images dans le texte les en retirerait : c'est task-658, qui suit celle-ci.

## Messages déjà reçus

**Hors périmètre, décision humaine du 2027-01-01** : les messages déjà enregistrés sont dans des bases de test. Le correctif vaut
pour les messages reçus après lui. Ni migration, ni relecture de la boîte, ni complément à l'ouverture, ni test sur ce cas.

## Tests rouges à intégrer (3 tests, 5 cas)

`PiecesJointesTestsRouges.cs.txt` : `Constat_E1_…` (3 cas), `Constat_E2_…`, `Constat_E8_…`. Ils utilisent les aides de
`PiecesJointesTestsVerts.cs.txt`. Les renommer selon `conventions/csharp.md`. Ils passent au vert avec le correctif.

## Hors périmètre

- L'**ouverture** d'un message joint, d'une pièce sans nom ou vide, et le ZIP incomplet : task-652. Ici, le message joint est
  seulement listé.
- L'affichage des images à leur place dans le texte : task-658.
- E5 (« %20 ») et E12 (homonymes dans la conversation) : non retenus. E9 à E11, E13 et E14 : au registre.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Les 3 tests rouges sont intégrés, vus rouges sur le code actuel, puis verts (règle 1b)
- [ ] Le PDF et la photo placés dans le corps se **téléchargent** octet pour octet, lus dans la vraie réponse
- [ ] Deux fichiers de même nom, l'un joint, l'autre dans le corps : chacun rend son contenu
- [ ] Le texte du message n'est jamais listé ; un message médical (CDA, `.hpm`, XDM) garde la même liste qu'avant
- [ ] Scénario **E2E-ATTACH-004** ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients, vu rouge : un message porte un PDF placé dans le corps ; la pièce est listée et s'ouvre
- [ ] Fiches d'aide `pieces-jointes.md`, `erreurs-et-securite.md` et `message-lire.md` relues et mises à jour ;
      `python Tools/aide/aide.py check --task task-647` vert
- [ ] Trou du filet noté dans `conventions/e2e.md` : aucun scénario n'avait de fichier placé dans le corps
- [ ] Aucune donnée de santé ni nom de fichier dans les journaux

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web puis sur le mobile.
2. Depuis Apple Mail, ou avec l'équipe de test, envoyer un **nouveau** message fictif avec un PDF et une photo placés dans le texte.
3. Ouvrir le message : le PDF et la photo sont dans les pièces jointes. Les ouvrir.
4. Transférer ce message à une autre boîte de test : le PDF et la photo arrivent.
5. Ouvrir un message médical de test : ses documents apparaissent une seule fois.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : lecture inchangée des documents CDA, HPRIM et XDM
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — les fichiers restent où ils sont aujourd'hui
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-642-tests-de-l-epreuve-redaction (task-642 en done-) → develop @4c898ea3.
- `api-mail` (pushed) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers
- `client-mobile` (pushed) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers
- `client-angular` (pushed, TFS) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-647 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| **Total cycle** | | **34 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
