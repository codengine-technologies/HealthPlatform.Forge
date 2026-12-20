# todo-task-564.md — Mesures de la charte, lot 3 : détail du message, biologie, étiquettes et signaux

**Repos**: client-angular
**Couloir**: forge-2
**Synchronisations**: 1
**Dependencies**: task-551 (mergée : couleurs de ces écrans), task-562 (mergée : garde-fou stylelint)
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
  | `features/mail/components/mail-detail/` | 68 | 21 | 14 | 2 |
  | `features/mail/components/mail-body/` | 25 | 10 | 11 | 2 |
  | `features/mail/components/mail-attachment/` | 8 | 5 | 1 | — |
  | `features/mail/components/mail-read-only-view/` | 12 | 2 | 2 | 1 |
  | `features/mail/components/mail-summary/` | 14 | 1 | 2 | 1 |
  | `ui/mail-summary/` | 1 | 4 | 9 | 5 |
  | `features/mail/components/mail-side-panel/` | 13 | 4 | 2 | 1 |
  | `features/mail/components/weda-patient-panel/` | 14 | 5 | — | — |
  | `features/mail/components/biology-ack-panel/` | 11 | 1 | 2 | 1 |
  | `features/mail/components/biology-ack-confirm-dialog/` | — | 1 | 3 | — |
  | `features/mail/components/mail-ring-panel/` | 10 | 1 | 4 | — |
  | `ui/mail-ring/` | — | — | 1 | 1 |
  | `features/mail/components/reply-banner/` | — | 2 | — | — |
  | `features/mail/components/mail-tag/` | 11 | 3 | 1 | — |
  | `features/mail/components/mail-folder-item/` | 7 | 6 | 3 | — |
  | **Total** | **194** | **66** | **55** | **14** |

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

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [x] Fichiers du lot retirés de la liste d'attente stylelint ; la règle passe sur eux
- [x] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [x] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`, un message ouvert.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Détail** : en-tête, corps, pièces jointes, résumé, panneau latéral, panneau patient.
2. **Biologie** : panneau et fenêtre d'acquittement.
3. **Étiquettes**, **dossiers** et **anneau** de signaux.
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

> **Pré-flight** client-angular  basculé : feat/hpf-task-562-mesures-de-la-charte-lot-1-liste (task-562 en archived-) → feature/nova-mss-weda-integration @f8779f84

- `client-angular` (pushed, TFS) : feat/hpf-task-564-mesures-de-la-charte-lot-3-detail-du — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-564 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 53 s | — | — | — | — |
| /develop | ok | 6 min 13 s | 2 (55 s) | 2 (3 min 26 s) | — | client-angular 2B/2T, synchronisation 1 |
| /review-code | ok | 1 min 23 s | — | — | — | synchronisation 1 approuvée |
| /sonar | skipped | 0.2 s | — | — | — | api-mail inchangé |
| /lint-angular | ok | 1 min 03 s | 6 (3 min 12 s) | 3 (6 min 27 s) | — | 1 itération(s), client-angular 6B/3T, 0 erreur, aucun changement |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 10 s | — | — | — | e2e ×4 (3 min 47 s), socle, deux voies, vert |
| /review | ok | 29 s | — | — | — | après synchronisation 1 |
| /tech-writer | ok | 1.5 s | — | — | — | E029, task-564 intégrée |
| **Total cycle** | | **13 min 16 s** | **8 (4 min 08 s)** | **5 (9 min 54 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×7 (13 min 24 s), lint ×13 (3 min 30 s)

## Develop log

- frontend-design : appliqué (lecture, panneaux patient et biologie, acquittement, dossiers, étiquettes et anneau).
- Conserver les composants et la hiérarchie du détail, avec les jetons de mesure de Weda.
- Respecter la géométrie des icônes et les dimensions des panneaux.
- Comparer les mêmes vues synthétiques et contrôler les débordements.
- Serena : indisponible (MCP absent), repli git grep.

- client-angular `e80d3f7f` — feat(mss): aligner les mesures du détail, de la biologie et des signaux sur Weda — task-564. Aucun changement de contrat, de paquet, de parcours ou de gabarit.
- Preuve rouge avant migration après retrait des 15 feuilles de la liste d’attente, `npx stylelint 'libs/mss/**/*.scss' --quiet` sort en 2 avec 355 erreurs sur ces feuilles. Après migration, `npx nx run mss-lib:stylelint` réussit. La liste perd exactement ces 15 entrées. Aucun jeton ajouté sans définition. Grep des mesures sur les 16 feuilles du lot, y compris le partiel inchangé, seuls trois positionnements relatifs `top: 100%` restent littéraux.
- Les espacements de 10 et 17 px passent à 12 et 18 px. Les décalages de 5 px passent à 6 px. Les pastilles prennent le rayon plein et les arrondis de 6 px passent à 8 px. L’interligne de 14 px passe à 16 px. Le conteneur SVG utilise l’interligne unitaire.
- `npm run build` et `npm test` réussis, 13 cibles sur 13 dont 9 en cache. ESLint ciblé sans erreur, 15 avertissements de fichiers SCSS sans configuration ESLint. Marqueur vert posé sur la branche poussée. Passe qualité §Q en session, outil Claude natif /simplify absent. Jetons existants et raccourcis CSS réutilisés, fins de ligne homogènes, aucune retouche supplémentaire.
- Sept critères locaux vérifiés. Socle des deux voies à jouer après approbation.

### Comparaison visuelle

Chromium, 1 920 × 1 080, racine 16 px, données synthétiques du banc e2e. Styles de référence f8779f84 puis styles de la branche. La synthèse utilise un texte de démonstration servi par Playwright. Le panneau patient utilise le faux hôte Weda. La lecture d’un message change les lignes du tableau de bord. Pour les deux dernières paires, les styles de référence des composants ont donc été recompilés et appliqués puis retirés dans la même page, sans rouvrir le message.

| Vue | Avant | Après | Écart visible |
|---|---|---|---|
| Détail, pièce jointe, dossiers, biologie et anneau | [Avant](../Docs/audits/task-564/avant-detail.png) | [Après](../Docs/audits/task-564/apres-detail.png) | Pastilles arrondies, panneau de traitement et boutons alignés. |
| Ajout d’étiquette | [Avant](../Docs/audits/task-564/avant-etiquettes.png) | [Après](../Docs/audits/task-564/apres-etiquettes.png) | Liste toujours superposée, hauteur du titre inchangée. |
| Confirmation de l’acquittement | [Avant](../Docs/audits/task-564/avant-confirmation.png) | [Après](../Docs/audits/task-564/apres-confirmation.png) | Coins plus arrondis, actions au même endroit. |
| Panneau patient | [Avant](../Docs/audits/task-564/avant-patient.png) | [Après](../Docs/audits/task-564/apres-patient.png) | Légers décalages dans la carte de rattachement. |
| Synthèse du message | [Avant](../Docs/audits/task-564/avant-resume.png) | [Après](../Docs/audits/task-564/apres-resume.png) | Texte légèrement resserré, même retour au message. |
| Résumés du tableau de bord | [Avant](../Docs/audits/task-564/avant-widget.png) | [Après](../Docs/audits/task-564/apres-widget.png) | Rayon supérieur mesuré de 10 à 12 px. |
| Lecture seule | [Avant](../Docs/audits/task-564/avant-lecture.png) | [Après](../Docs/audits/task-564/apres-lecture.png) | Identique, corps défilant avec 883 px de contenu au-delà de la zone visible dans les deux cas. |

Aucun nouveau chevauchement, texte coupé ou défilement observé à cette taille. Mesures de débordement identiques dans les composants contrôlés. Le montage de capture signale un arrêt forcé après trois minutes d’attente sur un processus enfant déjà terminé (état zombie sous Linux). Ports et conteneurs vérifiés séparément.

### Synchronisation 1

Demandée par l'humain le 2026-12-20, après l'arrêt de `/merge task-564 --i-tested` : la PR !12710 était en conflit
avec task-563 (!12712, squash `37816018`), fusionnée juste avant (`questions/merge-task-564.md`).

- client-angular
  - tête avant fusion : `02ca410907657e3dfc8220be3b8c9484dcd91659`
  - base avant fusion : `1cf14369f79761432abce4e14d52cbd5e5191a44`
  - fusion : `8a92a04047a753db578d2a350f43f82eff2cf66b` (`origin/feature/nova-mss-weda-integration` @ `37816018`, task-563)
  - conflit : `front/stylelint.config.mjs`, liste `mssPendingMeasures`. Chaque côté ne fait que retirer des entrées :
    15 par task-564, 11 par task-563, aucune commune. Résolution : les deux retraits (510 → 484 lignes). Diff contre
    la branche d'intégration : les seuls 15 retraits de task-564.
  - aucune retouche de code au-delà de la résolution ; dépendances inchangées depuis la base.
  - `npx nx run mss-lib:stylelint` : 0 erreur (11 s) ; `npm run build` (`nx build weda2`) : vert (10 s) ;
    `npm test` : 13 projets, 13 401 tests, 0 échec (76 s). Marqueur vert posé sur `8a92a040` après le push.
  - PR !12710 de nouveau fusionnable (`mergeStatus=succeeded`).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `e80d3f7fe0154db55076c3ee098f131db56b33d4`. Relecteur indépendant `reviewer` via Claude Opus 5.5. Aucun blocage ni arbitrage.
- ✅ Les jetons sont définis et les arrondis respectent l’échelle. Le retrait des 15 entrées correspond aux feuilles du lot. Les deux tests qui lisent le SCSS portent sur des propriétés intactes. Sept paires de captures contrôlées.
- Règle 1b sans objet, aucun endpoint ni parcours modifié. Stylelint rouge à 355 erreurs puis vert. Aucun changement de sécurité, migration, contrat ni code exécuté.
- ⚠️ S1 — mail-ring.component.scss:22. L’interligne passe de 0 à 1. La taille explicite et le conteneur inline-flex préservent le SVG. Un commentaire pourrait l’expliquer.
- ⚠️ S2 — mail-body.component.scss:209 et weda-patient-panel.component.scss:30. Vérifier en recette la barre d’outils plus haute de 4 px et la marge accrue de 2 px.
- Serena : indisponible (SCSS hors du serveur TypeScript), repli git grep.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact
- Lectures tolérantes préexistantes, 14 champs mobiles et 13 Angular absents de la référence.

#### Amélioration continue

- Les feuilles migrées sont désormais contrôlées par Stylelint à chaque passage. Pour une comparaison depuis les messages non lus, conserver le même message ouvert entre les deux styles. La méthode et le piège du démontage Linux sont consignés dans le journal de développement.


### Passage 2 (validation finale) — APPROVED

- client-angular `02ca410907657e3dfc8220be3b8c9484dcd91659`. Relecteur indépendant `reviewer` via Claude Opus 5.5. Depuis `e80d3f7f`, seule l’intégration de task-576 a apporté deux fichiers. Résolution vide au contrôle `git show --remerge-diff`. Diff du lot intact. Aucun bloquant ni arbitrage.
- Huit critères vérifiés. Build et suite complète réutilisés par marqueur vert de /lint-angular. Stylelint rejoué, 0 erreur et 22 avertissements hors diff. Grep, liste d’attente et 14 captures vérifiés. Socle joué sur les deux voies, 3 verts, parité verte. Aucun changement de parcours ou d’endpoint, règle 1b sans objet.
- Serena : indisponible (MCP absent), repli git grep. Points S1 et S2 à regarder en recette.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### Amélioration continue

La comparaison au même chemin de compilation permet de vérifier les empreintes des fichiers initiaux sans faire varier l’estimation de transfert. Méthode consignée dans le journal du lint.

### Passage 3 (synchronisation, conflit au /merge) — CHANGES REQUESTED

- Écrit par `/merge task-564 --i-tested` (2026-12-20) : Azure DevOps a refusé la fusion de !12710, `mergeStatus=conflicts`.
- Dépôt : client-angular. Fichier en conflit : `front/stylelint.config.mjs`.
- Apporté par `feature/nova-mss-weda-integration` : `37816018` feat(mss): aligner les mesures de la rédaction, des
  conversations et des fenêtres sur Weda — task-563.
- Passage de synchronisation (task-539), pas une reprise : `**Reprises**` inchangé, `**Synchronisations**: 1`.

### Passage 4 (revue de la synchronisation) — APPROVED

- **approved at** : client-angular `8a92a04047a753db578d2a350f43f82eff2cf66b` (la fusion de la synchronisation 1).
- Relecteur : agent `reviewer` (Opus 5.5), sur la seule résolution (`git show --remerge-diff 8a92a040`).
- ✅ `front/stylelint.config.mjs` : les deux côtés du bloc en conflit sont retirés. Liste `mssPendingMeasures` fusionnée
  = intersection des deux côtés (15 retraits de task-564, 11 de task-563, aucun commun). Chaque entrée retirée
  correspond à une feuille migrée par sa task ; aucune feuille migrée ne reste dans la liste. Override
  `files: mssPendingMeasures` inchangé, `node --check` vert.
- ✅ Reste de l'arbre : octet pour octet le patch de chaque task (15 et 11 feuilles SCSS). Aucun test ni scénario touché.
- 4c `contract_impact.py check` : api-mcp aucun impact ; client-mobile aucun impact (avertissement de lecture tolérante,
  préexistant) ; client-angular aucun impact (idem).
- 4a / 4b : sans objet (aucun comportement nouveau).
- Serena : indisponible (`.mjs` et SCSS hors symboles de `serena-angular`), repli `git grep` / `git diff`.
- Bloquants : aucun. Arbitrages : aucun.

### Passage 5 (validation finale après la synchronisation 1) — APPROVED

- Build + tests : vert de /develop réutilisé (`8a92a040`, `green.py check`).
- Diff depuis le dernier `approved at` (`8a92a040`) : vide. Aucun nettoyage commité (lint : 0 erreur, aucun changement).
- Branche à jour avec `origin/feature/nova-mss-weda-integration` (`37816018`).
- DOD : build, tests, stylelint et retrait des feuilles de la liste d'attente revérifiés après la fusion.
- E2E : vert (socle, deux voies). 4c : aucun impact. Qualité : /sonar skipped — api-mail non touché.
- PR !12710 : corps mis à jour (synchronisation en tête), label `awaiting-human-merge`, fusionnable.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, itération 1/5. Repli task-367 pour limiter le lint aux projets affectés de `tag:scope:mss` (mss-lib, mss-e2e, mss). 0 erreur, 109 avertissements hors diff dont 17 corrigibles. ESLint ciblé sur le diff, 0 erreur et 15 feuilles SCSS sans configuration ESLint. Auto-correction de stylelint.config.mjs sans changement. Patch initial vide, arbre propre.
- Build affecté sans filtre en échec sur prescription:build:production, 1,40 Mo pour 1 Mo autorisé (+395,79 kB). weda2, dmp et ins verts en cache, mss vert exécuté. Aucun budget modifié. Tests affectés avec couverture et second lint non exécutés. Arrêt avant le lint mobile et le socle E2E. [Arbitrage demandé](../questions/task-564.md).

### Reprise du 20 décembre 2026 sur forge-2

[Décision humaine](../questions/task-564.md) du 20 décembre. La correction de task-576 a rejoint l’intégration pendant la validation. **Dérogation devenue sans objet.** Aucun budget, filtre de build ou périmètre de tests modifié.

Avant synchronisation, `npx nx build prescription --configuration=production --output-style=static` sort en 1 sur les deux révisions avec Node 24.24.0, les mêmes dépendances et des caches Nx vierges. La différence de transfert estimé disparaît lorsque la branche est reconstruite au même chemin jetable que la référence. Les trois fichiers initiaux ont alors les mêmes empreintes.

| Révision | Taille brute | Limite | Dépassement | Transfert estimé |
|---|---|---|---|---|
| Intégration seule `f8779f84` en copie jetable | 1,40 Mo | 1 Mo | 395,79 ko | 270,52 ko |
| Branche `e80d3f7f` | 1,40 Mo | 1 Mo | 395,79 ko | 270,54 ko dans le clone, 270,52 ko au même chemin |
| Après intégration de [task-576, !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708), `02ca4109` | 445,64 ko | 1 Mo | Aucun | 113,17 ko |

- Avant synchronisation, quatre builds affectés réussis sur cinq. Douze cibles de tests avec couverture réussies sans cache (11 474 tests JUnit). ESLint sur les trois projets MSS sans erreur.
- Synchronisation normale avec `origin/feature/nova-mss-weda-integration` à `1cf14369`, sans conflit. Seuls les deux fichiers de routage de prescription et de test associés arrivent de l’intégration. Diff du lot identique octet pour octet au diff approuvé. Aucun correctif de revue.
- Après synchronisation, les cinq builds réussissent (quatre en cache). `npm test` réussit sur 13 cibles dont 12 en cache. Couverture sur 12 cibles dont 11 en cache, 11 476 tests JUnit, aucun échec. Marqueur vert posé après envoi. ESLint relu du cache sur les trois projets, 0 erreur, 109 avertissements hors diff. Aucune correction manuelle.

| Itération | Erreurs avant et après | Avertissements avant et après | Builds | Tests avec couverture |
|---|---|---|---|---|
| 1/5, suite | 0 → 0 | 109 → 109 | 5/5 | 12/12 |

### Après la synchronisation 1 (2026-12-20, poste)

- Mode A, base `origin/feature/nova-mss-weda-integration`, itération 1/5, `--projects=tag:scope:mss`, `--fix`.
- 0 erreur ; 52 avertissements hors diff (préexistants), aucun introduit par la fusion. Arbre inchangé après
  l'auto-correction : aucun commit. Marqueur vert de `/develop` (`8a92a040`) toujours valable.

## Lint mobile log

- skipped — no mobile change

## E2E log

### Après la synchronisation 1 (2026-12-20, poste)

| Voie | Jouée / réutilisée | Code | Durée | Dépôts couverts |
|---|---|---|---|---|
| mobile | jouée (montage commun) | 0 | 80 s | api-mail `e31d4d17`, client-mobile `cf4ec4d8` |
| angular | jouée (montage commun) | 0 | 67 s | api-mail `e31d4d17`, client-angular `8a92a040`, client-mobile/e2e `cf4ec4d8` |

- Périmètre : socle + 0 scénario créé. `--since-base` non utilisé : la synchronisation ne touche pas api-mail (le
  catalogue est inchangé), seule la configuration stylelint de client-angular a été fusionnée.
- Porte (`gate`) : code 0. Démontage complet, aucun conteneur e2e résiduel.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

- Flaky : aucun. Quarantaines : aucune. Divergences ouvertes : aucune.

### Passage initial (forge-2)

> Hors socle, quarantaine Angular E2E-COMPOSE-002 depuis 72 jours, task-350 archivée. Retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, jouée avec Angular | 1 vert | 146,15 s |
| angular | client-angular | verte, jouée avec mobile | 2 verts | 143,43 s |

- Montage commun 88,92 s. Mobile, suite 43,48 s et parité 0,72 s. Angular, attente backend 90,10 s, suite 52,43 s et parité 0,77 s. Démontage 1,96 s, ports libres et aucun conteneur résiduel.
- Catalogue api-mail `e31d4d17`, mobile `cf4ec4d8`, Angular `02ca4109`. Aucun parcours modifié, aucun saut, rouge, flaky, écart ou quarantaine sur le socle.
- Hors socle, divergences mobiles SEARCH-001/004/005/006/007/009 pour task-450 et SEARCH-008/010/012 pour task-451.


Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12710 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`. Recette et fusion humaines.
- Synchronisation 1 (2026-12-20) : corps mis à jour, PR de nouveau fusionnable (`8a92a040`).

## Merged

- 2026-12-20, par l'humain (`/merge task-564 --i-tested`), après la synchronisation 1.
- `client-angular` : [!12710](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12710) complétée en squash
  `1f9d490e` sur `feature/nova-mss-weda-integration`. Branche source supprimée (distante et locale) ; clone local
  revenu sur `feature/nova-mss-weda-integration`.
- Nuit e2e du 2026-12-20 verte.
