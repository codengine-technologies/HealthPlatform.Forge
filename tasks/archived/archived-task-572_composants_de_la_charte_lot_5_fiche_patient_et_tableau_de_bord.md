# todo-task-572.md — Composants de la charte, lot 5 : fiche patient, biologie et tableau de bord

**Repos**: client-angular
**Reprises**: 1
**Synchronisations**: 1
**Couloir**: forge-4
**Dependencies**: task-565 et task-566 (mergées : mesures), task-568 (mergée : garde-fou)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19 : « ajoute des tâches pour finir ce travail d'alignement » avec le design
> system Weda. Après les couleurs et les mesures, il reste les **composants** : les deux tiers des boutons de MSS sont
> des `<button>` stylés à la main (272 `<button>`, 44 `<input>`, 8 `<select>` contre 108 `ds-button` le 2026-12-19). Leurs
> états (survol, focus, désactivé, chargement) et leurs tailles ne suivent donc pas Weda. Série task-568 à task-573.
>
> **Ordre** : chaque lot part après le merge du lot de mesures de ses pages (il retire des styles des mêmes feuilles), et
> après task-568, qui pose le garde-fou des composants et sa liste d'attente. Les lots partent ensuite en parallèle ;
> seul partage, cette liste d'attente (conflit mécanique après chaque merge : garder les retraits des deux côtés).
> task-573 part en dernier : elle retire la liste d'attente.

## Objectif

En tant que médecin qui utilise la messagerie dans weda2, je veux que les boutons, champs et listes de ces écrans soient les composants de Weda : mêmes tailles, mêmes états (survol, focus, désactivé, chargement) que dans le reste de Weda, sans que rien ne change dans ce que fait chaque bouton.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les dossiers du lot** (relatifs à `Client/Angular/front/libs/mss/src/`), décompte du 2026-12-19 :

  | Dossier | `<button>` | `<input>` | `<select>` | `<textarea>` | `ds-button` déjà |
  |---|---|---|---|---|---|
  | `features/patient/components/biology-timeline/` | 2 | 1 | 2 | — | — |
  | `features/patient/components/medical-document-modal/` | 4 | — | — | — | — |
  | `features/patient/components/medical-history/` | 1 | — | — | — | — |
  | `features/patient/components/patient-card/` | 2 | 2 | — | — | — |
  | `features/patient/components/patient-search/` | 1 | 1 | — | — | — |
  | `features/patient/components/patient-timeline/` | 3 | — | — | — | — |
  | `features/patient/components/timeline-document-group/` | 1 | — | — | — | — |
  | `ui/biology/` | 4 | — | — | — | — |
  | `features/dashboard/components/biology-ack-pending-kpi-tile/` | 4 | — | — | — | — |
  | `features/dashboard/components/to-handle-kpi-tile/` | 6 | — | — | — | — |
  | `ui/abnormal-biology-widget/` | 2 | — | — | — | 1 |
  | `ui/patient-widget/` | 6 | — | — | — | — |
  | `ui/mail-widget/` | 1 | — | — | — | — |
  | **Total** | **37** | **4** | **2** | **0** | **1** |

## Règles

1. **Le composant Weda de même rôle** (`@weda/design-system`) :
   - bouton avec texte → `ds-button` (`buttonType`, `variant`, `size` choisis sur le rôle : action principale, action
     secondaire, action destructive, lien) ; bouton fait d'une seule icône → `ds-button-icon` ;
   - champ de saisie → `ds-input` (ou `ds-input-date`, `ds-input-time`) ; liste déroulante → `ds-select` ; case à cocher →
     `ds-checkbox` ; interrupteur → `ds-toggle` ; boutons radio → `ds-radio-group` / `ds-radio-button` ; menu →
     `ds-dropdown-menu` ;
   - `<textarea>` reste natif : Weda n'a pas de composant de zone de texte. Ses styles suivent les jetons.
2. **Le comportement ne change pas** : même action au clic, mêmes raccourcis et même parcours au clavier (task-546),
   même nom accessible (task-548 : le texte de l'infobulle ou de l'action devient `ariaLabel`), même état désactivé, même
   validation de formulaire. Un `data-testid` reste sur l'élément que le test vise.
3. **Les styles locaux du bouton disparaissent** : les règles de la feuille de style qui ne servaient qu'à dessiner le
   bouton ou le champ remplacé sont retirées. Une adaptation qui reste (position, largeur) est commentée.
4. **Exceptions nommées** : un élément natif qui doit le rester (contenu de l'iframe du document médical, cellule d'un
   éditeur de texte riche, cible d'un geste de glisser) est déclaré dans le garde-fou avec sa raison, fichier par
   fichier. Une exception ne se crée que si le composant Weda ne peut pas tenir le rôle : la raison le dit.
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente du test posé par task-568 ; leurs exceptions
   éventuelles (règle 4) entrent dans la liste des exceptions, avec leur raison.
6. **Hors périmètre** : couleurs, tailles et mesures (séries précédentes), libellés, et les fichiers des autres lots.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Fichiers du lot retirés de la liste d'attente du test « composants natifs » ; exceptions éventuelles déclarées
      avec leur raison
- [x] Tests unitaires des composants touchés mis à jour : chaque action rejouée sur le composant Weda (clic, clavier,
      désactivé), vue rouge quand l'action n'est pas branchée
- [x] Specs e2e Angular des écrans du lot rejouées par `/develop` (`node e2e/mss-e2e/run.mjs --serve-only` puis
      `npx playwright test --grep …`), vertes, liste consignée au `## Develop log` ; un sélecteur qui visait le
      `<button>` natif vise désormais le bouton dans le composant (`ds-button` ne recopie pas `data-testid` sur son
      bouton intérieur)
- [x] Noms accessibles conservés (task-548) : vérifiés par les tests ou l'inspecteur d'accessibilité, listés au
      `## Develop log`
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la fiche d'un patient, puis le tableau de bord.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Fiche patient** : recherche, carte, filtres de la chronologie et de la biologie.
2. **Tableau de bord** : tuiles et widgets.
3. Au clavier (Tab, Entrée, Espace), chaque bouton et champ du lot s'atteint et s'active comme avant ; son focus est visible.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — présentation de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau ; chaque action garde ses contrôles.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée ; chaque action garde sa trace (règle 14).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> client-angular  basculé : fix/hpf-task-566-mesures-de-la-charte-lot-5-tableau-de (task-566 en done-) → feature/nova-mss-weda-integration @1b790ec2

- `client-angular` (pushed, TFS) : feat/hpf-task-572-composants-de-la-charte-lot-5-fiche — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-572 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 02 s | — | — | — | — |
| /develop | ok | 3 min 13 s | 6 (3 min 48 s) | 34 (1 h 14 min) | — | client-angular 6B/34T, synchronisation 1 |
| /review-code | ok | 2 min 52 s | — | — | — | revue de la synchronisation 1 |
| /lint-angular | ok | 26 s | 1 (27 s) | 1 (2 min 50 s) | — | client-angular 1B/1T, après synchronisation 1, 0 erreur |
| /lint-mobile | skipped | 0.8 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 23 s | — | — | — | e2e ×5 (3 min 33 s), après synchronisation 1 |
| /review | ok | 16 s | — | — | — | validation finale après synchronisation 1 |
| /tech-writer | ok | 0.9 s | — | — | — | E029, task-572 intégrée |
| /merge | ok | 28 s | — | — | — | — |
| **Total cycle** | | **12 min 46 s** | **7 (4 min 15 s)** | **35 (1 h 17 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×15 (4 min 50 s)

## Develop log

- Serena : indisponible (serveur MCP absent), repli git grep.
- frontend-design : appliqué (fiche patient, biologie, tableau de bord).
- Garder les groupes, compteurs et libellés existants, avec les commandes secondaires Weda compactes.
- Donner aux icônes leur nom sur le bouton intérieur, et préserver le parcours Tab du menu avec les directives MSS.
- Remplacer les champs par les composants du design system et garder les jetons de disposition Weda.
- Dépôt modifié : client-angular. Aucun changement de DTO, d’interop ou d’endpoint. Règle 1b sans objet.
- 2b2c1185 — 13 gabarits sortis du garde-fou, sans exception. La base contient 37 boutons, 4 champs (dont 2 cases) et une seule liste de période, soit 42 contrôles. Le tableau d’origine compte une liste de plus.
- Réemploi de mss-control, mss-menu, du générateur CDK et du panneau Weda. Les deux icônes de biologie anormale déjà sans gestionnaire gardent leur rôle visuel et leur nom. Aucune action métier inventée.
- Rouge avant migration : 21 échecs Vitest sur 135 tests. Deux autres régressions reproduites puis corrigées, les identifiants des icônes dupliqués entre lignes et la case restant cochée après un refus immédiat.
- Débranchements sur copie isolée, sans toucher à la branche (lots de mutations, échecs non cumulables) :
  - 28 échecs avec les commandes de tuiles, les liens d’étiquettes, les cases, l’effacement, les sections, la chronologie, les documents et les actions du menu débranchés.
  - 9 échecs sur légende, hors norme, vue structurée, téléchargement, onglets, filtres et aperçu. 7 sur saisie et édition. Après renforcement du contrôle aria-expanded, 2 sur le menu seul. 3 sur période et fermetures.
  - 142/142 sur 19 fichiers de tests sans mutation. Les tests exercent les contrôles intérieurs, Tab, Espace, les états sélectionnés, les commandes indisponibles et la restauration après erreur.
- Noms vérifiés sur les rendus de tests (66 instantanés ARIA Chromium, libellés dynamiques résumés sans données) :
  - Recherche et fiche — Rechercher un patient par nom, Effacer, Fermer la fiche patient, Modifier l'opposition, Opposition envoi vers Mon Espace Santé, Opposition envoi entre professionnels.
  - Chronologie — libellés et nombres des onglets et filtres, Charger plus de documents, Voir le document, libellé de la section d’antécédents. Document — Fermer, PDF, vue structurée selon le document et Télécharger PDF.
  - Biologie — Anormaux, Filtrer biomarqueur..., Effacer le filtre, Afficher seulement la ou les valeurs hors norme avec leur nombre ou Afficher toutes les valeurs, Tout déplier ou Réduire, titres et compteurs des documents et sections. La période expose la valeur sélectionnée (3 mois, 6 mois, 12 mois, Tout), sans nom distinct comme avant.
  - Tuiles — Réessayer, Voir les comptes rendus à acquitter, libellés et compteurs d’acquittement et de retard, À traiter et nombre, Légende des anneaux, Fermer la légende.
  - Widgets — Étiquette et nombre de non lus, Email à …, Voir les détails, Actions pour …, Voir le dossier patient, Filtrer mails sur ce patient, Voir l'email, Voir plus, Fermer.
- Contrôle Playwright complémentaire dans weda2 : légende ouverte avec Entrée et fermée avec Espace, Tab puis Entrée sur Effacer. Aucun débordement horizontal sur les conteneurs visibles mesurés du tableau de bord et de la recherche à 1 440, 1 280 et 1 024 px.
- Playwright Angular sur run.mjs --serve-only, deux passages sur des jeux neufs à 19/19, aucun flaky. E2E-PATIENT-001 à 006, E2E-DASH-001 et 002, E2E-BIO-001 à 004 et 007 à 011, E2E-MAILBOX-007 et E2E-SHARED-005. Sur le premier jeu déjà consommé, un contrôle supplémentaire avait échoué sur DASH-001 (plus de mail non lu), résolu par le second passage complet. Seuls les sélecteurs changent.
- Démontage par STOP. Les six ports sont libres, aucun conteneur e2e. Le lanceur Linux peut attendre trois minutes avant de signaler un arrêt forcé car le processus fils terminé reste zombie pendant l’attente synchrone.
- Passe qualité (/simplify) — outil natif Claude absent, revue manuelle du diff (réemploi, simplicité, coût, niveau d’abstraction). 598e460f réunit deux règles SCSS identiques dans la tuile À traiter. Aucun ajout de minuterie, de clé UID seule, de recherche limitée à la racine ou de fins de lignes mixtes.
- Avant et après cette passe, npm run build (nx build weda2) et npm test passent (13 cibles, dont 9 en cache sur le dernier passage). Stylelint MSS et TypeScript des specs e2e passent. ESLint sur les 53 fichiers après dernière retouche, 0 erreur. Marqueur vert client-angular posé sur 598e460f, branche poussée.
- DOD vérifiable à ce stade : 7/8. Reste le socle /e2e. Comparaison des captures et parcours clavier complet à la recette humaine.
- Suite : /review task-572 --code.

### Reprise 1 après /review

- B1 — patient-card.component.spec.ts, deux échecs avec deux appels au lieu d’un. Le filtre de répétition Espace en capture sur les cases bloque la seconde bascule, y compris après un enregistrement et une relecture immédiats. Les deux tests passent.
- B2 — Vitest ne charge pas les styles réels. Sonde Playwright temporaire dans weda2 monté sur les vues de DASH-001 et BIO-011. Sur des copies des boutons rendus avec un texte assez long pour dépasser une ligne, le contenu dépassait de 84 px (retard), 96 px (acquittement), 48 px (étiquette) et 48 px (section repliée). Après renforcement de la spécificité des règles de hauteur sous chaque hôte, zéro dépassement sur les quatre mêmes mesures. À 160 px de large, 120 px de contenu dans 122 px de hauteur pour chaque bouton. Aucun changement de parcours ni de version.
- B3 — biology-timeline.component.spec.ts, Flèche bas puis Tab laissait 3 mois au lieu de 6. Les raccourcis sur la liste fermée appliquent la période à la grille, dont le nombre de colonnes est vérifié. Les touches de navigation, la première lettre, les chiffres et la sélection dans la liste ouverte sont vérifiés dans la même spec. Les raccourcis de base ont été vérifiés sur une liste native Chromium.
- Relecture du diff 598e460f..d3690c4a et des usages par git grep. Écoute limitée aux composants et retirée à leur destruction, aucun changement des autres champs, des appels serveur ou du design system. Passe qualité manuelle et vérifications mécaniques sans correction supplémentaire. Prévention dans conventions/angular.md, rubrique composant-natif.
- Commit d3690c4a poussé. Stylelint et ESLint sans erreur, build et npm test verts (13 cibles, dont 9 en cache), 145/145 tests ciblés. Les 19 scénarios Angular du passage initial rejoués après correction sont verts sans nouvel essai. Marqueur vert renouvelé. Suite /review task-572 --code.

### Synchronisation 1

Demandée par l'humain le 2026-12-20 (`/merge 572 --synchro`) : la PR !12720 était en conflit avec task-569 (!12717,
squash `71953529`) et task-570 (!12719, squash `c77cbb36`), fusionnées avant elle.

- client-angular
  - tête avant fusion : `d3690c4a074f896ac6896910fc1111cc7f833d0e`
  - base avant fusion : `1b790ec21b66fb12e928434bc6797970361a5fca`
  - fusion : `a31df03a` (`origin/feature/nova-mss-weda-integration` @ `c77cbb36`, task-569 et task-570)
  - conflit : `front/libs/mss/src/native-controls.spec.ts`, liste d'attente `pending` des gabarits en contrôles
    natifs. Chaque côté ne fait que retirer des entrées, aucune commune : 13 par task-572 (tableau de bord, fiche
    patient, widgets), 17 par task-569 et task-570 (recherche, détail du message, `medical-html-frame`). Résolution :
    la table de base privée des retraits des deux côtés, dernière entrée sans virgule. `exceptions` fusionné
    automatiquement. `front/e2e/mss-e2e/specs/functional.e2e.ts` fusionné automatiquement.
  - recouvrement relu : l'intégration ajoute `aria-controls` aux attributs que `MssControlDirective` recopie de
    l'hôte (défaut B1 de task-570) ; aucun fichier de task-572 ne porte `aria-controls`, effet nul.
  - aucune retouche de code au-delà de la résolution ; `package.json` et `package-lock.json` inchangés depuis la base.
  - `npm run build` (`nx build weda2`) : vert (12 s) ; `nx run-many -t test --skip-nx-cache` : 13 projets verts.
    Vert marqué, poussé.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (type Claude absent de Codex), repli general-purpose indépendant en lecture seule. Serena : indisponible (serveur MCP absent), repli git grep.
- client-angular à 598e460f, 53 fichiers. Autres actions, garde-fou, sélecteurs et appelants vérifiés. Règle 1b sans objet, aucun endpoint changé. Aucun nouveau parcours ni changement du catalogue. Lectures tolérantes signalées sans effet.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- B1 — patient-card.component.html:73-87. Espace maintenu peut inverser le choix après une réponse rapide. Empêcher la répétition avant la bascule Weda et prouver une seule sauvegarde pour chacune des deux cases.
- B2 — biology.component.scss:49, mail-widget.component.scss:142, to-handle-kpi-tile.component.scss:37, biology-ack-pending-kpi-tile.component.scss:67. La hauteur Weda l’emporte sur les adaptations MSS. Rendre prioritaires les règles de disposition des quatre composants et mesurer les longs libellés repliés en navigateur.
- B3 — biology-timeline.component.html:75-83. Rétablir les flèches et Début/Fin sur la liste de période fermée et vérifier la période effectivement appliquée après Tab.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at `d3690c4a074f896ac6896910fc1111cc7f833d0e`. Relecteur : reviewer indisponible (type Claude absent de Codex), repli general-purpose indépendant en lecture seule. Serena : indisponible (serveur MCP absent), repli git grep.
- Diff de reprise et appelants relus. B1, B2 et B3 corrigés sans récidive. Un seul enregistrement sur appui maintenu, hauteur adaptée à la ligne, raccourcis sur la liste fermée et navigation Weda conservée sur la liste ouverte. Preuves du Develop log réutilisées. Aucun nouveau constat ni arbitrage.
- Règle 1b sans objet, catalogue inchangé, aucun parcours créé ni modifié. Lectures tolérantes sans effet. /sonar hors périmètre car api-mail inchangé.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 3 (revue finale) — APPROVED

- client-angular, build + tests : vert de /develop réutilisé (d3690c4a). Aucun diff depuis le passage 2. Branche à jour avec feature/nova-mss-weda-integration à 1b790ec2. Les huit critères sont vérifiés. Comparaison des écrans et parcours clavier complet à la recette humaine.
- Règle 1b sans objet, catalogue inchangé, socle exécuté sur les deux clients et parité verte. /sonar hors périmètre, api-mail non touché. Aucun arbitrage ouvert. Les lectures tolérantes signalées sont sans effet.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 4 (synchronisation, conflit au /merge) — CHANGES REQUESTED

- Demandé par l'humain (`/merge 572 --synchro`, 2026-12-20) : `git merge-tree` sur l'intégration à jour trouve un
  conflit depuis la fusion de task-570 ; PR !12720 non complétée (`--i-tested` absent).
- Dépôt : client-angular. Fichier en conflit : `front/libs/mss/src/native-controls.spec.ts`.
- Apporté par `feature/nova-mss-weda-integration` : `71953529` feat(mss): appliquer les composants Weda à la
  recherche — task-569 ; `c77cbb36` feat(mss): commandes Weda du détail du message et de la biologie — task-570.
- Passage de synchronisation (task-539), pas une reprise : `**Reprises**` inchangé, `**Synchronisations**: 1`.

### Passage 5 (revue de la synchronisation) — APPROVED

- Relecteur : agent `reviewer` (Opus 5.5), sur la résolution (`git show --remerge-diff a31df03a`) et la fusion
  sémantique. Serena : utilisé (3 recherches : `MssControlDirective`, `moreAction`, `openSidePanelSection`), le reste
  en `git grep` / `git diff`.
- client-angular, approved at `a31df03a`.
- `native-controls.spec.ts` : base 49 entrées, résultat 19 = base moins 13 retraits de task-572 et 17 de
  task-569/570, aucune commune ; `exceptions` garde ses deux entrées. Diffs croisés complets (53 fichiers de la task,
  78 de l'intégration), seul le garde-fou retouché par la résolution.
- `mss-control.directive.ts` (`aria-controls` recopié de l'hôte) : aucun composant de task-572 ne porte
  `aria-controls`, `aria-owns` ni `aria-activedescendant` ; les `ds-*` qui posent `aria-controls` ne sont pas visés par
  la directive. Effet nul.
- `weda.ts` (`moreAction`, `openSidePanelSection` cliquent `.locator('button')`) et `functional.e2e.ts` fusionné
  automatiquement : sélecteurs des deux côtés présents, aucun `data-testid` de task-572 cité par l'intégration.
- ⚠️ Suggestion : E2E-DASH-002 (`assignToMyself` → `openSidePanelSection(page, 'ring')`) traverse le panneau latéral
  migré par l'intégration ; à rejouer sur `a31df03a` avec E2E-SHARED-005 (fait à l'étape `/e2e`).
- Règle 1b sans objet. Bloquants : aucun. Arbitrages : aucun.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 6 (validation finale) — APPROVED

- client-angular, build + tests : vert de /develop réutilisé (`a31df03a`). Aucun diff depuis l'approbation du passage
  5, branche à jour avec `feature/nova-mss-weda-integration` (`c77cbb36`), rien à pousser.
- Lint : 0 erreur. E2E : vert (socle ; E2E-DASH-002 et E2E-SHARED-005 rejoués sur le code fusionné). Règle 1b sans
  objet. /sonar hors périmètre, api-mail non touché. Aucun arbitrage ouvert.
- PR !12720 : en-tête de synchronisation ajouté au corps, label `awaiting-human-merge` conservé.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Lint log

- Mode A, base origin/feature/nova-mss-weda-integration et filtre tag:scope:mss. Build et tests sur tout le périmètre affecté, comme en CI. Les deux écarts avec la CI sont la base et la restriction du lint à MSS.
- Quatre cibles nx affected réussies, sans fichier JSON commun. Repli task-367 avec nx run-many pour mss, mss-lib et mss-e2e puis ESLint JSON sur les 53 fichiers du diff.
- Avant et après, zéro erreur et 109 avertissements sur les trois projets dont 17 corrigibles hors lot. Sur le diff, 39 fichiers ignorés, 10 avertissements sur des lignes préexistantes et aucun sur les ajouts. Correcteur limité aux fichiers de la task, aucun changement.
- 1 itération sur 5. Deux builds verts dont un en cache. Tests de quatre projets avec couverture sans cache, 5 530 tests JUnit sans échec, erreur ni omission.

| Itération | Erreurs avant | Erreurs après | Build | Tests |
|---|---|---|---|---|
| 1 | 0 | 0 | ✓ | ✓ |

### Après la synchronisation 1

- `nx affected -t lint --base=origin/feature/nova-mss-weda-integration --projects=tag:scope:mss` sur `a31df03a` :
  0 erreur, 52 avertissements (dette existante, hors périmètre). Aucune itération, aucun commit ; le vert de
  `/develop` (`a31df03a`) reste valable.

## Lint mobile log

- skipped — no mobile change

## E2E log

Hors socle, la quarantaine Angular E2E-COMPOSE-002 a 72 jours. Task-350 est archivée, retrait à décider par l’humain. Les neuf divergences mobile hors socle renvoient à task-450 et task-451, sans fiche retrouvée. Aucun de ces parcours n’est dans le verdict ci-dessous.

Socle + 0 scénarios créés — aucune version augmentée.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | socle commun | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 140,5 s |
| angular | client-angular | ✅ jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 138,5 s |

- Montage commun sur api-mail 56088339, mobile cf4ec4d8 et Angular d3690c4a. Mobile à jour sur develop. Aucun rapport réutilisé.
- Mobile — montage 85,7 s, suite 36,1 s, parité 0,5 s, attente 16,4 s, démontage 1,5 s. Angular — montage 86,2 s, suite 51,6 s et parité 0,7 s. Pas de dépassement de 50 % de la médiane des dix derniers montages communs.
- Catalogue Api/Mail/e2e/scenarios.yml identique à origin/develop. Aucune quarantaine ni divergence dans le socle. Aucun écran touché sans modification de spec. Démontage complet, six ports libres et aucun conteneur e2e résiduel.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Après la synchronisation 1

Joué sur `a31df03a` (client-angular), périmètre socle + 0 scénario créé.

| Voie | Mode | Résultat |
|---|---|---|
| mobile | réutilisée (empreinte `dcff4a4a4bc6a933ee2a`, task-570, api-mail et client-mobile inchangés) | ✅ verte |
| angular | jouée | ✅ 2/2 (E2E-COMPOSE-001, E2E-WEDA-001), parité verte |
| angular, rejeu ciblé (suggestion de la revue de synchronisation) | `--serve-only` + `--grep` | ✅ 2/2 : E2E-SHARED-005, E2E-DASH-002 (traverse `openSidePanelSection` migré par l'intégration) |

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte. Flaky : aucun. Quarantaines : aucune.
Démontage vérifié : ports libres, aucun conteneur e2e résiduel.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12720 — `awaiting-human-merge`, cible `feature/nova-mss-weda-integration`.

## Merged

- 2026-12-20, par l'humain (`/merge task-572 --i-tested`), après la synchronisation 1 (fusion `a31df03a`).
- `client-angular` : [!12720](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12720) complétée en squash
  `40d21121` sur `feature/nova-mss-weda-integration`. Branche source supprimée sur origin et sur le poste ; clone du
  poste à jour sur `feature/nova-mss-weda-integration`.
- Nuit e2e du 2026-12-20 verte.
