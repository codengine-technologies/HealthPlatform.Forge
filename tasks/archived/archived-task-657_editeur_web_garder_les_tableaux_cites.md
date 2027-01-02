# task-657 — Répondre à un message avec un tableau garde ses cellules sur le web

**Repos**: client-angular, api-mail, client-mobile
**Couloir**: forge-3
**Reprises**: 2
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

- [x] Étape 1 faite dans l'application entière, résultat et message reçu décrits au `## Develop log`
- [x] Build et tests verts sur chaque dépôt touché
- [x] Tests unitaires de l'éditeur, vus rouges : tableau simple, avec en-têtes, cellules fusionnées, cellule vide, tableau imbriqué ; après une
      frappe, chaque cellule est retrouvée à sa place
- [x] Même preuve pour répondre, transférer et rouvrir un brouillon
- [x] Un script ou une image distante placés dans une cellule sont toujours neutralisés
- [x] Scénario **E2E-QUOTE-004** ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, vu rouge sur le web : répondre
      à un message qui porte un tableau de résultats fictifs, taper une ligne, envoyer ; relu du serveur, le message garde le tableau et
      chaque valeur dans sa cellule
- [x] Trou du filet noté dans `conventions/e2e.md` : aucun scénario ne citait de tableau
- [x] Nouvelle dépendance, si elle existe : version, licence et poids dans la PR
- [x] Fiche d'aide sur la réponse relue ; `python Tools/aide/aide.py check --task task-657` vert
- [x] Aucune donnée de santé réelle dans les tests : résultats fictifs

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

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-651-ia-couper-correct-text-et-corriger-le (task-651 en done-) → develop @9404dfa2 ;
> `client-blazor` fix/hpf-task-651-ia-couper-correct-text-et-corriger-le (task-651 en done-) → develop @702ceecb.

- `client-angular` (pushed, TFS) : fix/hpf-task-657-editeur-web-garder-les-tableaux-cites — depuis feature/nova-mss-weda-integration
- `api-mail` (pushed) : fix/hpf-task-657-editeur-web-garder-les-tableaux-cites
- `client-mobile` (pushed) : fix/hpf-task-657-editeur-web-garder-les-tableaux-cites

## Develop log

**Étape 1 — confirmé dans l'application entière** (weda2 et backend e2e réels, code d'avant) : réponse à un message fictif portant un tableau,
une ligne tapée, envoi, relecture du message reçu. À l'écran comme chez le destinataire, plus aucune cellule :
`<blockquote>…<p>AnalyseRésultatUnitéPotassium4,1mmol/LSodium138mmol/L…</p></blockquote>`.

**Fait**
- `client-angular` : l'éditeur garde les tableaux reçus (`quoted-table.extension.ts`, `received-table.util.ts`). Lignes courtes complétées à
  droite, fusions ramenées à la taille du tableau, légende en première ligne. Le HTML envoyé ne reçoit ni bordure, ni largeur ajoutées. Bordures et
  défilement à l'écran seulement. Aucun bouton d'insertion ; Tab n'ajoute pas de ligne.
- Sécurité : liste fermée de styles, `url(…)` retiré ; une image distante d'une cellule n'est pas chargée dans l'éditeur (vérifié au navigateur :
  aucune requête), son adresse reste dans le message envoyé.
- `api-mail` : scénario `E2E-QUOTE-004` v1, dépôt `--kind results-table`, fiche `repondre-et-transferer`, deux questions d'aide. Aucun code de
  production : `ReplyQuotes` et `HtmlBodySanitizer` gardaient déjà le tableau.
- `client-mobile` : scénario seul, vert sans correctif.

**Rouges vus**
- `E2E-QUOTE-004` web, code d'avant : « à l'écran, après la frappe, chaque valeur est dans sa cellule », reçu `[]` ; message reçu rouge aussi.
- `E2E-QUOTE-004` mobile, par mutation (balises de tableau retirées à l'affichage) : même assertion.
- Éditeur : 18 rouges sur 21 avant le branchement. Répondre, transférer, brouillon : 3 rouges sur 3 sans `QuotedTables`.
- Après correctif : `E2E-QUOTE-001` à `004` verts sur les deux clients.

**Dépendance** : `@tiptap/extension-table` 3.32.2, licence MIT, 770 Ko décompressé ; `prosemirror-tables` était déjà installé par `@tiptap/pm`.

**À dire dans la PR, non corrigé** : hors d'une cellule, une image distante citée est toujours chargée par l'éditeur web (existant) ; les largeurs de
`<col>` et la mise en forme d'une légende ne sont pas gardées. Les questions d'aide n'ont pas été rejouées : pas de clé du fournisseur sur cette VM.

**Suites complètes** (0 échec) : `mss-lib` 3 168 et 12 autres projets Nx ; mobile 2 704 ; api-mail 8 215 unitaires et 2 044 d'intégration en 5 lots.
Un premier passage des lots avait rendu 0 test joué, code 0 (`-class` et `-method` mêlés) : vu, rejoué.

- Passe qualité `/simplify` : relue sans sous-agent (consigne du lancement), aucune simplification.
- Serena : non utilisé (aucun symbole partagé modifié), git grep
- frontend-design : appliqué (html-editor, tableau cité)
- Aide : fiche mise à jour (`repondre-et-transferer`)
- contract_impact : api-mcp, client-mobile, client-angular sans impact
- Prévention : `conventions/angular.md` (`tiptap-balise-sans-noeud`, `vitest-ne-type-pas`), `conventions/e2e.md` (trou du filet)

### Reprise 1 après /review

- **B1** : la largeur et la grille totales n'étaient pas bornées. Un tableau dont la grille est sans rapport avec son contenu (plus de 1 000 colonnes, ou
  plus de 5 000 cases et 10 cases par cellule) est empilé : une valeur par ligne, dans l'ordre, jamais collées. Trois tests sur le **nombre de cellules
  émises**, vus rouges : 4 559 et 20 040 cellules pour 40 reçues, 750 pour 600. Un tableau régulier de 60 × 12 reste intact. Coût redevenu
  proportionnel au message (300 lignes hostiles : 1,4 s sous jsdom, contre plus de 30 s au navigateur pour 100 lignes avant).
- **S1** : réglage `ownContent` sur les écrans Signatures et Modèles, dont les images distantes s'affichent de nouveau. Test d'éditeur et un test par
  écran, vus rouges. En rédaction, le blocage reste, même pour sa propre signature en tableau : un message reçu peut porter `data-mss-role`
  (l'assainisseur garde `data-*`), donc ce repère ne peut pas l'ouvrir. À dire dans la PR ; le message envoyé garde l'image.
- **S2** : les quatre marges sont comparées. Test vu rouge.
- **S3** : fiche d'aide précisée.
- Prévention : `conventions/angular.md`, `tiptap-balise-sans-noeud` (borne de grille).

### Reprise 2 après /review

- **B2** : le critère jugeait la largeur des fusions. La réparation place désormais chaque cellule sur la grille, ne touche pas un tableau régulier, retire
  sinon les colonnes où rien ne commence, puis comble chaque trou à droite. L'empilement ne sert plus que si les trous dépassent le contenu (ou au-delà de
  1 000 colonnes utiles). Vus rouges sur `c5fcf1de` : 90 lignes en `colspan=15`, 110 lignes en `colspan=60`, « Conclusion » en `colspan=100`.
- **S5** : marge infime d'Outlook tenue pour nulle, vu rouge ; `0.5cm` reste une marge.
- **S6** : même correctif, vu rouge (7 970 cellules pour 200 reçues).
- Essai jetable : 2 009 tableaux au hasard. Aucune valeur perdue ni changée de ligne, aucun trou, et l'éditeur n'ajoute rien (102 relus dans l'éditeur). 116
  écarts de colonne ; les exemples examinés ont tous des fusions qui se chevauchent, HTML invalide.

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, aucun problème nouveau. C# touché : l'outil e2e seulement (`tests/mss.mail.e2e`), aucun code de production.
- Phase 2 (dette ancienne) : non jouée (best-effort), aucun fichier de la task concerné. Correctifs : 0. Analyses : 1.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (code nouveau) | OK | OK | = |
| New coverage | 97,9 % | 97,9 % | = |
| Problèmes nouveaux | 0 | 0 | = |
| Bugs / Vulnérabilités / Smells | 11 / 4 / 9 | 11 / 4 / 9 | = |
| Hotspots à revoir | 0 | 0 | = |
| Coverage projet | 97,6 % | 97,6 % | = |
| Duplication | 0,2 % | 0,2 % | = |
| Fiabilité / Sécurité / Maintenabilité | C / D / A | C / D / A | = |

La baseline est la dernière analyse présente sur ce serveur, celle d'une task précédente.

**Deux rouges pendant la passe instrumentée, hors du diff**, verts ensuite dans la suite complète rejouée sur `31570234` (8 215 unitaires, 2 044 d'intégration, 0 échec) :
- `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed` : budget de temps, quatre suites avec couverture jouées ensemble ;
- `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` : instable connu (tasks 457, 648, 650). Une task dédiée reste à ouvrir.

## Lint log

- ESLint `mss`, `mss-lib`, `mss-e2e` : 0 erreur, aucun avertissement sur les lignes de la task (`max-lines` de l'éditeur est antérieur). Stylelint : 0. Itérations : 0.

## Lint mobile log

- `ng lint` : tous les fichiers passent. Les fichiers e2e touchés sont hors de la configuration ESLint ; `tsc` e2e : 0 erreur. Itérations : 0.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : agent `reviewer`. Serena : utilisé (2 recherches, serena-angular), git grep pour le reste.
- Relu : client-angular `c8fc2454`, api-mail `a1a4e977`, client-mobile `458ebdde`.
- contract_impact : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : fiche mise à jour (`repondre-et-transferer`). Règle 1b : aucun comportement d'endpoint changé ; parcours prouvé par E2E-QUOTE-004, rouges vus.

#### À corriger par la reprise
- **B1 (bloquant)** : `received-table.util.ts`, la largeur totale du tableau n'est pas bornée. Des fusions qui se chevauchent (`colspan=100 rowspan=2000`
  répété) donnent des milliers de colonnes : 50 lignes = 7 s de chargement, 100 lignes = plus de 30 s. Borner la grille, tests rouges sur les deux formes.
- **S1** : le logo distant d'une signature ou d'un modèle en tableau n'est plus affiché ; limiter le blocage au contenu cité.
- **S2** : `margin: 0 0 10px` lu comme une marge nulle ; comparer les quatre marges.
- **S3** : fiche d'aide, « il est cité en entier » ambigu.

#### Arbitrage humain
- Aucun. À dire dans la PR (S4) : 30 à 80 ms par frappe sur un tableau cité de 100 à 300 lignes.

### Passage 2 (revue anticipée, reprise 1) — CHANGES REQUESTED

- Relecteur : agent `reviewer`. Serena : utilisé (3 recherches, serena-angular). Relu : client-angular `c5fcf1de`, api-mail `31570234`.
- B1, S1, S2, S3 corrigés. contract_impact : aucun impact pour les trois consommateurs. Aide : fiche mise à jour (`repondre-et-transferer`).

#### À corriger par la reprise
- **B2 (bloquant, né du correctif de B1)** : `received-table.util.ts`, `isOutOfScale` empile des tableaux réguliers à grands `colspan` (90 lignes de 4 cellules
  `colspan=15` ; 59 lignes de 4 colonnes et une « Conclusion » `colspan=100`). Juger sur ce que l'éditeur devrait ajouter, tests vus rouges.
- **S5** : la marge Outlook `0cm 0cm 0.0001pt` n'est plus tenue pour nulle.
- **S6** : beaucoup de petits tableaux à fusions chevauchées multiplient encore les cellules.

#### Arbitrage humain
- Aucun. À dire dans la PR : lenteur sur un très long tableau légitime.

### Passage 3 (revue anticipée, reprise 2) — APPROVED

- `approved at` : client-angular `d0ef2143eed0b55339459aedfbe0ac74e9e7b2f5`, api-mail `315702348f211c2c33160879555d76b8386e7348`, client-mobile `458ebdde0e7ba754a53b9b6c31a956ba171d8433`.
- Relecteur : agent `reviewer`. Serena : utilisé (2 recherches, serena-angular), git grep pour le reste.
- B2, S5, S6 corrigés, B1 reste corrigé. 1 464 tableaux au hasard comparés par le relecteur : aucune valeur perdue ni déplacée hors HTML invalide.
- contract_impact : aucun impact ×3. Aide : fiche mise à jour (`repondre-et-transferer`).
- Suggestion S7, non corrigée : au-delà de 100 colonnes, un brouillon rouvert peut gagner quelques cellules vides à droite, puis se stabilise.

#### Arbitrage humain
- Aucun.

### Passage 4 (validation finale) — APPROVED

- Build et tests : verts marqués sur les trois dépôts avant le rattrapage. Aucun commit depuis l'approbation du passage 3 : pas de diff à relire.
- Rattrapage sans conflit : api-mail `289b68b3`, client-mobile `3b1ff13e`, client-angular `5cca2a52`. Il apporte task-648 (signature), qui touche aussi la
  rédaction web. Tout a donc été rejoué sur le code fusionné : builds 0 erreur ; web 13 projets Nx ; mobile 2 738 tests ; api-mail 8 326 unitaires et
  2 093 d'intégration, 0 échec (20 ignorés : IA sans fournisseur, mesures, un test CDA ; 3 explicites non joués).
- Essai jetable, signature en tableau dans l'éditeur : reconnue, intacte, remplaçable ; un texte tapé dans une de ses cellules est gardé hors du bloc,
  dans un petit tableau d'une cellule.
- E2E rejoué sur le code fusionné, avec les scénarios apportés par task-648 : vert.
- contract_impact : aucun impact ×3. Aide : fiche mise à jour (`repondre-et-transferer`). DOD : complète. Règle 1b : aucun comportement d'endpoint changé.

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## E2E log

Socle + 1 scénario créé + 2 apportés par le rattrapage de `develop` (task-648) — E2E-QUOTE-004 ; E2E-SIGNATURE-002, E2E-SIGNATURE-003.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 43 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 5 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 41 s |

- Code joué : api-mail 289b68b3, client-mobile 3b1ff13e, client-angular 5cca2a52 (fusionnés). Un premier passage, avant le rattrapage, était vert aussi
  (socle + E2E-QUOTE-004, 2 min 34 s).
- Phases (mobile) : montage 85 s, suite 98 s, parité 0,4 s, démontage 2 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune. Divergences ouvertes sur ce périmètre : aucune. Parcours touchés sans spec e2e modifié : aucun
- Démontage : ports 5052, 3993, 3465 et 3143 signalés occupés juste après l'arrêt, libres au contrôle suivant ; aucun conteneur e2e résiduel
- `E2E-QUOTE-001` à `003` sont hors de ce périmètre : verts sur les deux clients avant les reprises 1 et 2, non rejoués depuis. La nuit les rejoue.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-002 | 1 | headless | Choisir « Aucune signature » envoie le message sans signature | ✅ | ✅ |
| E2E-SIGNATURE-003 | 1 | headless | Un brouillon préparé par la délégataire part avec la seule signature du titulaire | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-QUOTE-004 | 1 | headless | Répondre à un message qui porte un tableau de résultats garde chaque valeur dans sa cellule | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/483 — `awaiting-human-merge`, à merger d'abord
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/181 — `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13218 — `awaiting-human-merge`, cible feature/nova-mss-weda-integration

## Retours de recette

### Recette du 2027-01-02 — **ok** (humain, poste)

- **Commits montés** : api-mail `b896fd50` (branche de la task fusionnée localement avec `develop`, paquets NuGet et Aspire 17 compris),
  client-mobile `3b1ff13`, client-angular `5cca2a52`.
- **Verdict** : ok donné par l'humain, aucun écart signalé. Le détail des étapes jouées n'a pas été rapporté.
- **Données proposées** : message fictif « Test task 657 : tableaux de résultats à citer » (résultats avec case vide et ligne fusionnée, tableau
  de 13 colonnes, signature en tableau sans bordures), boîte de test de Virginie.
- **À noter** : recette montée deux fois. L'environnement de dev, lancé pendant la première, avait fait tomber l'application. Première
  recette montée avec Aspire 17 : outil inchangé, 124 s puis 121 s.

## Timings

*(généré par `tools/timing/report.sh --task task-657 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 37 s | — | — | — | — |
| /develop | ok | 10 min 17 s | 6 (4 min 25 s) | 16 (31 min 24 s) | — | client-angular 4B/8T, client-mobile 1B/5T, api-mail 1B/3T |
| /review-code | ok | 7 min 59 s | — | — | — | — |
| /sonar | ok | 33 min 48 s | 2 (2 min 05 s) | 9 (18 min 38 s) | 2 (1 min 21 s) | 1 itération(s), api-mail 2B/9T |
| /mutation | skipped | 1.1 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | ok | 46 s | — | — | — | — |
| /lint-mobile | ok | 33 s | — | — | — | — |
| /e2e | ok | 2 min 57 s | — | — | — | e2e ×3 (6 min 19 s) |
| /review | ok | 23 min 25 s | 3 (2 min 24 s) | 4 (16 min 10 s) | — | client-mobile 1B/1T, client-angular 1B/1T, api-mail 1B/2T, e2e ×1 (0.4 s) |
| /tech-writer | ok | 20 s | — | — | — | — |
| /recette | ok | 1 h 05 min | — | — | — | — |
| **Total cycle** | | **2 h 26 min** | **11 (8 min 55 s)** | **29 (1 h 06 min)** | **2 (1 min 21 s)** | |

Autres commandes mesurées : lint ×2 (1 min 02 s)

## Merged

- **Date** : 2027-01-02, demandé par l'humain (`/merge task-657 --i-tested`), après recette ok.
- `api-mail` : `4cb4007c` (#483) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53348130625
- `client-mobile` : `0c64c05c` (#181) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/53348143247
- `client-angular` : `f6585405` (PR 13218, squash dans feature/nova-mss-weda-integration)
- Branche api-mail remise à jour avec `develop` (paquets NuGet, Aspire 17) avant le merge : 10 402 tests verts, 0 échec, 18 ignorés.
