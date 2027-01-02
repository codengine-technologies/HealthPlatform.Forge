# task-657 — Répondre à un message avec un tableau garde ses cellules sur le web

**Repos**: client-angular, api-mail, client-mobile
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décision humaine du 2026-12-31, sur l'observation « hors règles » de l'épreuve « rédaction » : **confirmer d'abord** dans l'application
> entière, puis corriger. Les résultats de biologie en tableau doivent rester lisibles.
> **Source** : `Docs/audits/epreuves/2026-12-31-redaction/` (commit `a9ebf5b6`), `rapport.md`, section « Observation hors règles ».
> Le défaut est dans `client-angular`. `api-mail` porte le catalogue e2e et l'aide. `client-mobile` n'a que le scénario e2e à jouer.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un laboratoire vous envoie des résultats en tableau, dans le texte du message. Vous répondez depuis le web, message d'origine inclus.

### Le problème

Dès la première lettre tapée, le tableau perd ses cellules : « Potassium 4,1 » et « Sodium 138 » deviennent « Potassium4,1Sodium138 ».

### Le risque pour vous

Votre correspondant reçoit des résultats collés les uns aux autres. Une valeur peut être lue pour une autre.

### Le comportement attendu

Le tableau cité reste un tableau, à l'écran et chez le destinataire.

## Ce qui est établi, et ce qui ne l'est pas

- **Constaté** en exécutant l'éditeur du client seul, avec les mêmes paquets et des réglages réduits.
- **Pas encore constaté** dans l'application entière. Aucun test rouge publié, aucune graine : ce n'est pas un constat de règle.
- **Site** : `Client/Angular/front/libs/mss/src/ui/html-editor/html-editor.component.ts:116` (client-angular `8691cb8e`). La liste des
  extensions de l'éditeur (Tiptap 3.22) n'a pas de tableau : il jette ce qu'il ne connaît pas.

## Étape 1 — Confirmer (avant tout correctif)

Dans l'application réelle, répondre à un message fictif qui contient un tableau, taper du texte, envoyer, et relire le message **reçu**.

- **Confirmé** : écrire le scénario e2e, le voir rouge, puis corriger.
- **Non confirmé** : ne rien corriger. Écrire `questions/task-657.md` avec ce qui a été joué, et s'arrêter.

## Règles

1. Un tableau cité garde ses lignes, ses colonnes et le texte de chaque cellule, en-têtes et cellules fusionnées compris.
2. Cela vaut pour répondre, répondre à tous, transférer et rouvrir un brouillon, avant et après la première frappe.
3. Deux cellules voisines ne sont jamais collées, y compris dans la version en texte simple si elle est produite par l'éditeur.
4. Le tableau est lisible dans l'éditeur : bordures visibles, défilement horizontal s'il est large.
5. Aucun bouton « insérer un tableau » n'est ajouté. Le but est de garder, pas de créer.
6. Le nettoyage de sécurité du HTML ne s'affaiblit pas : ni script, ni style dangereux, ni image distante chargée.
7. La signature et la citation gardent leurs repères (`data-mss-role`).

**Piste** : l'extension de tableau de Tiptap, dans la même version que les autres paquets. C'est une **nouvelle dépendance** : vérifier sa
licence et la signaler dans la PR. Si elle modifie trop un tableau reçu, garder la citation telle quelle hors de la zone modifiable est
l'autre voie.

## Points de vigilance

- Beaucoup de messages utilisent des tableaux **pour la mise en page** (signatures, lettres d'information) : ils ne doivent pas devenir
  illisibles ni montrer des bordures partout chez le destinataire.
- Le HTML des laboratoires est irrégulier : cellules vides, tableaux imbriqués, largeurs fixes.
- task-648 modifie aussi la rédaction web. Les deux sont indépendantes : la seconde se synchronise.
- Charger `frontend-design` avant de toucher au style (charte `@weda/design-system`).

## Hors périmètre

- Les autres mises en forme perdues par l'éditeur : les **lister** dans la PR si l'étape 1 en montre, sans les corriger.
- La version texte qui contient des balises (E4 de la campagne) : au registre.
- Tout changement de code dans api-mail et client-mobile hors du scénario, sauf si celui-ci y rougit : le signaler alors.

## Definition of Done

- [ ] Étape 1 faite dans l'application entière, résultat et message reçu décrits au `## Develop log`
- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Tests unitaires de l'éditeur, vus rouges : tableau simple, avec en-têtes, cellules fusionnées, cellule vide, tableau imbriqué ; après une
      frappe, chaque cellule est retrouvée à sa place
- [ ] Même preuve pour répondre, transférer et rouvrir un brouillon
- [ ] Un script ou une image distante placés dans une cellule sont toujours neutralisés
- [ ] Scénario **E2E-QUOTE-004** ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, vu rouge sur le web : répondre
      à un message qui porte un tableau de résultats fictifs, taper une ligne, envoyer ; relu du serveur, le message garde le tableau et
      chaque valeur dans sa cellule
- [ ] Trou du filet noté dans `conventions/e2e.md` : aucun scénario ne citait de tableau
- [ ] Nouvelle dépendance, si elle existe : version, licence et poids dans la PR
- [ ] Fiche d'aide sur la réponse relue ; `python Tools/aide/aide.py check --task task-657` vert
- [ ] Aucune donnée de santé réelle dans les tests : résultats fictifs

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web.
2. Recevoir un message fictif avec un tableau de résultats de cinq lignes.
3. Choisir « Répondre », taper une phrase : le tableau reste lisible dans l'éditeur.
4. Envoyer, puis ouvrir le message reçu dans l'autre boîte : chaque valeur est en face de son analyse.
5. Recommencer avec « Transférer », puis en rouvrant un brouillon.
6. Refaire l'étape 3 et 4 sur le mobile.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé — seul le texte du message est concerné, pas les documents joints
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle
