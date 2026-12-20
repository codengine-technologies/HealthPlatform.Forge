# todo-task-563.md — Mesures de la charte, lot 2 : rédaction, conversation, assistant et fenêtres

**Repos**: client-angular
**Couloir**: forge-1
**Dependencies**: task-550 (mergée : couleurs de ces écrans), task-562 (mergée : garde-fou stylelint)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19 : « ajoute des tâches pour finir ce travail d'alignement » avec le design
> system Weda. Les lots de couleurs (task-549 à task-551, task-557 à task-561) alignent les couleurs et les tailles de
> texte. Restent les **mesures** (cette série, task-562 à task-567) et les **composants** (task-568 à task-573).
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une valeur hors de l'échelle Weda s'arrondit à la plus proche ; à égale distance, la plus grande
>   (posée pour les tailles de texte, étendue ici aux mesures, voir la règle 2).
> - 2026-12-19 : les mesures sont alignées par une série à part, après les couleurs : des décalages de quelques
>   pixels sont acceptés, à la différence des lots de couleurs (« rien ne bouge de place »).
>
> **Ordre** : chaque lot part après le merge du lot de couleurs de ses pages (il retouche les mêmes feuilles de style),
> et après task-562, qui pose le garde-fou stylelint et sa liste d'attente. Les lots de cette série partent ensuite en
> parallèle ; seul partage, la liste d'attente du garde-fou, dont chacun retire ses fichiers (conflit mécanique après
> chaque merge : garder les retraits des deux côtés). task-567 part en dernier : elle retire la liste d'attente.

## Objectif

En tant que médecin qui utilise la messagerie dans weda2, je veux que les espacements, les arrondis, les graisses et les interlignes de ces écrans soient ceux de Weda, comme leurs couleurs depuis les lots de couleurs.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les dossiers du lot** (relatifs à `Client/Angular/front/libs/mss/src/`), décompte du 2026-12-19 :

  | Dossier | Espacements | Arrondis | Graisses | Interlignes |
  |---|---|---|---|---|
  | `features/mail/components/mail-compose/` | 63 | 18 | 21 | 6 |
  | `ui/html-editor/` | 2 | 4 | 4 | 3 |
  | `features/mail/components/mail-conversation/` | — | 13 | 9 | 2 |
  | `features/mail/components/ai-chat-panel/` | 25 | 7 | 4 | 2 |
  | `features/mail/components/duplicate-cleanup-dialog/` | 21 | 7 | 4 | — |
  | `features/mail/components/patient-attachment-dialog/` | 25 | 8 | 5 | — |
  | `features/mail/components/manual-attachment-panel/` | 7 | 3 | — | — |
  | `features/mail/components/mail-assignee-picker/` | 1 | 1 | — | — |
  | `features/mail/components/weda-import/` | 4 | 5 | — | — |
  | **Total** | **148** | **66** | **47** | **13** |

## Règles

1. **Une mesure de la charte, par un jeton** : dans les feuilles de style du lot, chaque valeur fixe devient le jeton Weda
   de même nature :
   - espacements (`padding`, `margin`, `gap`, `inset`, `top`/`right`/`bottom`/`left` d'un décalage) :
     `--ds-spacing-*` (0, 1 px, 2, 4, 6, 8, 12, 14, 16, 18, 20, 24, 32, 40, 44, 48, 56, 60, 64, 72, 80, 96 px ; négatifs
     `--ds-spacing-minus-*`) ;
   - arrondis : `--ds-radius-*` (2, 4, 8, 12, 16, 24, 32 px, `full` pour un cercle) ;
   - graisses : `--ds-font-weight-*` (400, 500, 600, 700) ;
   - interlignes : `--ds-line-height-*` (sans unité : 1, 1,2, 1,25, 1,5, 1,6, 2 ; en px : 16, 20, 24, 32…).
2. **Arrondi** : une valeur hors échelle prend le jeton le plus proche ; à égale distance, le plus grand (10 px → 12 px,
   28 px → 32 px). Une graisse 300 devient 400, 800 devient 700.
3. **Ce qui reste en valeur fixe** : une dimension qui n'est pas une mesure de la charte (largeur ou hauteur d'un
   panneau, d'une icône ou d'un avatar, `1px` d'une bordure, pourcentages, `calc()` sur des jetons). Une exception est
   commentée sur sa ligne (`// hors échelle : …`).
4. **Rien ne se chevauche, rien ne se coupe** : un décalage de quelques pixels est accepté ; un texte tronqué, un
   élément qui passe sous un autre ou une barre de défilement nouvelle ne le sont pas.
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente de la règle stylelint posée par task-562. Aucun
   fichier n'y entre.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [ ] Fichiers du lot retirés de la liste d'attente stylelint ; la règle passe sur eux
- [ ] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [ ] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Rédaction**, **Signatures** et **Modèles** (éditeur partagé).
2. **Conversation** et **assistant**.
3. **Fenêtres** : doublons, pièce jointe au patient, pièce jointe manuelle.
4. Comparer avec les captures d'avant : quelques pixels peuvent bouger ; rien ne se chevauche, rien n'est tronqué.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — présentation de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> **Pré-flight** — client-angular  basculé : feat/hpf-task-561-couleurs-de-la-charte-lot-8-reglages (task-561 en archived-) → feature/nova-mss-weda-integration @f8779f84

- `client-angular` (pushed, TFS) : feat/hpf-task-563-mesures-de-la-charte-lot-2-redaction — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-563 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 07 s | — | — | — | — |
| /develop | ok | 10 min 06 s | 2 (1 min 23 s) | 2 (3 min 50 s) | — | client-angular 2B/2T |
| /review-code | ok | 2 min 05 s | — | — | — | — |
| /lint-angular | failed | 2 min 36 s | 1 (41 s) | — | — | 1 itération(s), client-angular 1B/0T, Budget prescription:build:production dépassé de 395,79 ko, arbitrage requis |
| **Total cycle** | | **16 min 56 s** | **3 (2 min 04 s)** | **2 (3 min 50 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×7 (12 min 42 s), lint ×9 (1 min 46 s)

## Develop log

- frontend-design : appliqué (rédaction, éditeur partagé, conversation, assistant, affectation, import et fenêtres).
- Conserver la disposition et la hiérarchie. Utiliser les jetons Weda pour les espacements et arrondis en préservant les dimensions fonctionnelles.
- Aligner les graisses et interlignes. Comparer les contrôles et les zones défilantes dans Chromium avant et après.
- Serena : indisponible (serveur MCP absent), repli git grep.
- Seul `client-angular` change. Aucun contrat, aucun parcours, aucun paquet. Les onze feuilles du lot sont retirées de la liste d’attente, sans ajout (60 → 49).
- Preuve rouge après retrait, avant migration — Stylelint ciblé, code 2, 281 erreurs sur les onze feuilles. Au vert, `npx nx run mss-lib:stylelint --output-style=static` donne 0 erreur et 29 avertissements sur le module. Recherche des mesures fixes sur les onze feuilles sans résultat hors pourcentages commentés. Les dimensions, contours et animations gardent leur rôle.
- Les jetons proviennent de `libs/design-system/src/tokens`. À égale distance, 10 px passent à 12, 36 à 40, les rayons de 6 à 8. La graisse 800 passe à 700.

### Comparaison visuelle

Chromium, 1 440 × 900, racine de 16 px. Même montage local weda2 et données synthétiques e2e, avant sur f8779f84 puis après recompilation. Pour les captures seules, les signaux du navigateur fournissent le dialogue de l’assistant, les deux entrées de doublon et le rattachement manuel. L’import utilise le faux hôte Weda. La lecture des messages et le mode conversation changent les compteurs et l’ordre de la liste en arrière-plan. Aucun parcours n’est validé par ces captures.

| Vue | Référence | Branche | Écart observé |
|---|---|---|---|
| Rédaction | [Avant](../Docs/audits/task-563/avant-redaction.png) | [Après](../Docs/audits/task-563/apres-redaction.png) | Le correcteur couvrait le début de l’accusé de lecture. Les groupes passent à la ligne selon la place, soit 23 px de plus en hauteur ici. Infobulle limitée à la largeur du bouton. |
| Signatures | [Avant](../Docs/audits/task-563/avant-signatures.png) | [Après](../Docs/audits/task-563/apres-signatures.png) | Images identiques. |
| Modèles | [Avant](../Docs/audits/task-563/avant-modeles.png) | [Après](../Docs/audits/task-563/apres-modeles.png) | Images identiques, défilement existant de la liste de variables. |
| Conversation | [Avant](../Docs/audits/task-563/avant-conversation.png) | [Après](../Docs/audits/task-563/apres-conversation.png) | Angles des bulles et du champ ajustés, réponse visible. |
| Assistant | [Avant](../Docs/audits/task-563/avant-assistant.png) | [Après](../Docs/audits/task-563/apres-assistant.png) | Interlignes et coins ajustés, deux interlocuteurs distincts. |
| Affectation | [Avant](../Docs/audits/task-563/avant-affectation.png) | [Après](../Docs/audits/task-563/apres-affectation.png) | Sélecteur et libellé à la même place. |
| Doublons | [Avant](../Docs/audits/task-563/avant-doublons.png) | [Après](../Docs/audits/task-563/apres-doublons.png) | Lignes et boutons légèrement plus espacés. |
| Rattachement | [Avant](../Docs/audits/task-563/avant-patient.png) | [Après](../Docs/audits/task-563/apres-patient.png) | Retraits et angles des contrôles ajustés. |
| Rattachement manuel | [Avant](../Docs/audits/task-563/avant-manuel.png) | [Après](../Docs/audits/task-563/apres-manuel.png) | Carte de 259 × 154 px dans les deux cas, deux commandes visibles. |
| Import Weda | [Avant](../Docs/audits/task-563/avant-import.png) | [Après](../Docs/audits/task-563/apres-import.png) | Angles ajustés, champs et pied de fenêtre stables. |

Contrôle Playwright des rectangles du correcteur et de l’accusé de lecture à 1 366, 1 440 et 1 600 px. Avant, chevauchement de 66 et 8 px aux deux premières largeurs. Après, aucune intersection aux trois largeurs. Aucun nouveau défilement ni texte coupé observé dans les zones modifiées. La première capture à chaud montrait encore l’ancien style. Comparaison refaite après vérification de `flex-wrap: wrap`, du retrait de 12 px et de l’écart vertical de 4 px.

- Après STOP, le lanceur a attendu trois minutes sur un processus enfant déjà terminé (état Z), puis a signalé un arrêt forcé. Vérification par `ss` et `docker ps -a`, les six ports sont libres et aucun conteneur e2e ne reste.
- Commit client-angular `54b7cea0` poussé, feat(mss) aligner les mesures de la rédaction, des conversations et des fenêtres sur Weda. Build weda2 vert, `npm test` vert (13 cibles, 9 en cache) sur le dernier état. Marqueur vert posé.
- Passe qualité §Q en session, outil Claude natif absent. Réutilisation des jetons et de la variable commune de rédaction. Aucune simplification appliquée, fins de ligne homogènes, ni TS ni HTML, ESLint ciblé 0 erreur, 11 SCSS ignorés par ESLint et contrôlés par Stylelint.
- Sept critères vérifiés, socle des deux voies à jouer après revue et lint.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `54b7cea005889ba0cd2e6af2e69e0732b6ad1314`. Relecteur indépendant `reviewer` via Claude Code. Les conversions respectent les valeurs Weda et les arrondis, les onze retraits ciblent le lot, les vingt captures existent. Aucun blocage de sécurité, d’architecture, de performance ni de couverture.
- Règles 1b, 7c, 12 et 14 sans objet, aucun endpoint, accès serveur ni migration. Stylelint de 281 erreurs à 0, chevauchement reproduit puis absent. Le catalogue ne change pas. Socle à jouer.
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact
- Lectures tolérantes signalées par l’outil, 14 champs mobiles et 13 Angular.
- Serena : disponible mais non utilisé (0 recherche de symbole, aucun changement TypeScript), inspection du diff et des feuilles par le relecteur.
- Suggestion non bloquante, `mail-compose.component.scss:122` — réévaluer la largeur locale de l’infobulle si le lot composants remanie cette commande.
- Aucune reprise ni arbitrage. Routage direct vers /lint-angular, api-mail inchangé.

#### Amélioration continue

La comparaison des rectangles à trois largeurs reproduit le recouvrement que masque un contrôle de présence. Le journal de développement conserve le constat et les captures. Vérifier la valeur calculée après recompilation avant de retenir une capture à chaud.

## Lint log

- /lint-angular, mode A, itération 1. Base `origin/feature/nova-mss-weda-integration` à f8779f84. Repli task-367 par intersection des projets touchés avec `tag:scope:mss`, puis `nx run-many`. Aucune erreur. 57 avertissements mss-lib et 52 mss-e2e hors diff. Deux cibles en cache sur trois.
- ESLint ciblé sur les douze fichiers, avant et avec `--fix`, 0 erreur et 11 avertissements pour les SCSS hors configuration ESLint. Aucun changement. Patch initial vide et arbre propre après exécution. Aucun correctif à annuler.
- Build affected sans filtre, code 1. weda2 (cache), mss, dmp et ins passent. Seul `prescription:build:production` dépasse le seuil de 1 Mo de 395,79 ko. Écart déjà documenté pour task-562 et suivi par task-576. Aucune dérogation appliquée.
- Arrêt étape 2, [arbitrage](../questions/task-563.md). Les tests affected avec couverture et le second lint restent à jouer. Pas de /lint-mobile, /e2e, validation finale, PR ou /tech-writer. Les captures en mode service ne constituent pas un verdict E2E.
