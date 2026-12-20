# todo-task-562.md — Mesures de la charte, lot 1 : liste, dossiers, recherche et ossature — et garde-fou

**Repos**: client-angular
**Couloir**: forge-2
**Dependencies**: task-549 (mergée : couleurs de ces pages)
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
  | `features/mail/` | 8 | 4 | 1 | — |
  | `features/layout/` | — | — | 2 | — |
  | `features/mail/components/mail-list/` | 30 | 7 | 5 | 1 |
  | `features/mail/components/mail-header/` | 36 | 18 | 33 | 11 |
  | `features/mail/components/inbox-biology-ack-chip/` | 1 | 1 | — | — |
  | `features/mail/components/biology-ack-badge/` | — | — | 1 | 1 |
  | `features/mail/components/mail-folder-list/` | 16 | 6 | 2 | — |
  | `ui/mailbox-switcher/` | — | — | 4 | — |
  | `ui/mailbox-list-item/` | — | 2 | 1 | — |
  | `ui/panel-splitter/` | 2 | — | — | — |
  | `ui/mail-undo-toast/` | 3 | 2 | 1 | — |
  | `ui/contact-avatar/` | — | — | 1 | — |
  | `ui/pending-sends-banner/` | — | — | 1 | — |
  | `ui/offline-status-widget/` | — | 1 | 2 | — |
  | `ui/sync-progress-widget/` | — | 1 | 2 | — |
  | `features/mail/components/mail-search/` | 29 | 3 | 6 | — |
  | `features/mail/components/mail-search-bulk/` | 6 | 1 | — | — |
  | `features/mail/components/mail-search-history/` | 6 | — | 2 | — |
  | `features/mail/components/mail-search-results/` | 21 | 6 | 3 | — |
  | **Total** | **158** | **52** | **67** | **13** |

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
5. **Le garde-fou** : cette task ajoute à `Client/Angular/front` une règle stylelint pour `libs/mss` qui refuse
   une valeur fixe en px pour `padding*`, `margin*`, `gap`, `border-radius`, une graisse numérique et un interligne
   fixe (règles `declaration-property-value-disallowed-list` ou équivalent déjà installé, sans dépendance nouvelle).
   Les fichiers des autres lots sont dans une **liste d'attente nommée** (`ignoreFiles` ou surcharge par fichier),
   que chaque lot vide. Un fichier nouveau n'y entre jamais. Une entrée `mesure-hors-charte` est créée dans
   `conventions/angular.md`, qui cite la règle.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [ ] Règle stylelint ajoutée pour `libs/mss`, vue rouge sur un fichier du lot avant migration ; liste d'attente
      nommée des fichiers des autres lots ; entrée `mesure-hors-charte` créée dans `conventions/angular.md`
- [ ] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [ ] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Liste** : hauteur et espacement des lignes, pastilles, filtres.
2. **Dossiers** et **recherche** : marges, arrondis, graisses.
3. **Sélecteur de boîte** et bandeaux (synchronisation, hors ligne, envois en attente).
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

> **Pré-flight** — client-angular  basculé : fix/hpf-task-574-fiabiliser-la-preparation-des-parcours (task-574 en done-) → feature/nova-mss-weda-integration @c36ec06e

- `client-angular` (pushed, TFS) : feat/hpf-task-562-mesures-de-la-charte-lot-1-liste — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-562 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 45 s | 1 (44 s) | — | — | client-angular 1B/0T |
| /develop | ok | 8 min 47 s | 2 (43 s) | 1 (1 min 50 s) | — | client-angular 2B/1T |
| /review-code | ok | 3 min 33 s | — | — | — | — |
| /sonar | skipped | 0.1 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 11 min 00 s | 4 (2 min 38 s) | 1 (7 min 26 s) | — | 1 itération(s), client-angular 4B/1T, Dérogation humaine limitée à prescription:build:production (+395,79 ko identiques), task-576. 12 cibles de tests vertes, ESLint sans erreur. |
| /lint-mobile | skipped | 4.3 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 46 s | — | — | — | e2e ×2 (2 min 23 s), Socle + 0, mobile 1/1, Angular 2/2, parité verte |
| /review | ok | 1 min 19 s | — | — | — | APPROVED, PR client-angular #12707 en attente de recette, dérogation prescription tracée |
| /tech-writer | ok | 54 s | — | — | — | E029, 22 tâches, 0 règle clôturée, modèle task-driven |
| **Total cycle** | | **30 min 12 s** | **7 (4 min 06 s)** | **2 (9 min 17 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×5 (1 min 37 s), lint ×13 (4 min 33 s)

## Develop log

- frontend-design : appliqué (liste, dossiers, recherche, sélecteur de boîte et bandeaux).
- Conserver les panneaux et la hiérarchie visuelle. Remplacer les mesures par les jetons Weda définis dans les primitives de la charte.
- Préserver le centrage des poignées et l'alignement du titre sur son indicateur. Vérifier les débordements sur les mêmes vues avant et après.
- Serena : indisponible (serveur MCP absent), repli git grep.
- client-angular `ca2b4462` feat(mss): aligner les mesures de la liste et de la recherche sur Weda et les contrôler avec Stylelint — task-562. Aucun contrat, DTO, paquet ni parcours modifié.
- Preuve rouge avant migration avec la liste d’attente active, `npx stylelint 'libs/mss/**/*.scss' --quiet` sort en 2 avec 329 écarts sur les 21 feuilles, dont 107 dans mail-header. Après migration, `npx nx run mss-lib:stylelint` passe avec 0 erreur, 30 avertissements de style dont deux blocs multi-déclarations déjà sur une ligne dans mail-header. Liste nominative de 60 fichiers en attente, sans glob. Contrôle grep des mesures du lot, seuls les pourcentages de positionnement restent littéraux.
- Les poignées restent centrées par la moitié du jeton de 6 px. La marge de −16 px utilise l’opposé du jeton positif, le dernier jeton négatif valant −12 px.
- `npm run build` et `npm test` verts, 13 cibles réussies dont 9 en cache. ESLint ciblé, 0 erreur, 22 fichiers SCSS/JSON sans configuration applicable. Marqueur vert posé sur la branche poussée. Passe qualité §Q en session (outil Claude natif absent), réutilisation de SPACING_LITERAL et des jetons existants, pas de simplification appliquée, fins de ligne homogènes, aucun TS.
- Autocontrôle des sept critères locaux effectué. Socle des deux voies à jouer par /e2e.

### Comparaison visuelle

Playwright, Chromium 1440 × 900, racine 16 px, données synthétiques de la pile e2e. Référence SCSS c36ec06e et version ca2b4462, écart calculé dans mail-header de 10 à 12 px. Captures reprises après chargement effectif des résultats. Les états en ligne, hors ligne et en attente sont imposés sur les signaux du navigateur pour les captures seules. Colonnes sans rapport du tableau de bord masquées. Aucun nouveau chevauchement, texte coupé ou conteneur défilant observé à cette taille. L’adresse abrégée dans le bouton et le défilement du formulaire existaient déjà.

| Vue | Avant | Après | Écart visible |
|---|---|---|---|
| Liste et dossiers | [Avant](../Docs/audits/task-562/avant-liste.png) | [Après](../Docs/audits/task-562/apres-liste.png) | Lignes de 1 à 4 px plus hautes, icônes de navigation espacées de 4 px de plus, badges arrondis. |
| Sélecteur de boîte | [Avant](../Docs/audits/task-562/avant-boites.png) | [Après](../Docs/audits/task-562/apres-boites.png) | Menu légèrement moins haut, adresses lisibles. |
| Recherche et historique | [Avant](../Docs/audits/task-562/avant-recherche.png) | [Après](../Docs/audits/task-562/apres-recherche.png) | Pastilles élargies, mêmes champs et pied fixe. |
| Résultats et sélection | [Avant](../Docs/audits/task-562/avant-resultats.png) | [Après](../Docs/audits/task-562/apres-resultats.png) | Lignes de 1 à 4 px plus hautes, colonne inchangée. |
| Envois et synchronisation | [Avant](../Docs/audits/task-562/avant-envois.png) | [Après](../Docs/audits/task-562/apres-envois.png) | Pas de déplacement visible du bandeau. |
| Hors ligne | [Avant](../Docs/audits/task-562/avant-hors-ligne.png) | [Après](../Docs/audits/task-562/apres-hors-ligne.png) | Disposition des deux widgets inchangée. |

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `ca2b446206a36bd7961f3ef915c0ed1235bd615b`. Relecteur indépendant `reviewer` via Claude Opus 5.5. 23 fichiers, aucun blocage ni arbitrage.
- ✅ Jetons définis, arrondis conformes, centrage préservé, liste d’attente explicite et cible Nx raccordée à la CI. Aucun changement de sécurité, de contrat ou de comportement métier.
- Règle 1b sans objet pour les endpoints. Preuve Stylelint de 329 écarts à 0 erreur. Aucun parcours créé ou modifié.
- ⚠️ S1 — mail-header:33,165. L’écart anneau–texte de 13 à 16 px reste supérieur au seuil du test. Libellé à préciser et espacement à contrôler en recette.
- ⚠️ S2 — panel-splitter. Commentaire de centrage possible sur le calcul de la demi-largeur.
- ⚠️ S3 — stylelint.config.mjs. En fin de migration, envisager aussi les rayons par coin, le raccourci font et les replis d’interligne sans unité.
- ⚠️ S4 — layout et dossiers. Les espacements identiques après arrondi peuvent se condenser.
- Serena : indisponible (permission refusée au relecteur), repli git grep.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact
- Lectures tolérantes préexistantes signalées par l’outil (14 mobile, 13 Angular).

### Amélioration continue

La convention `mesure-hors-charte` et la cible Stylelint MSS contrôlent les fichiers nouveaux et migrés. Les captures attendent les lignes réelles des résultats.

### Passage 2 (validation finale) — APPROVED

- client-angular approved at `ca2b446206a36bd7961f3ef915c0ed1235bd615b`. Diff vide depuis la revue indépendante. Base d’intégration déjà incluse. Aucune correction depuis le passage 1, aucun blocage, suggestions S1 à S4 conservées pour la recette et les lots suivants.
- Build + tests : vert de /develop réutilisé (ca2b4462). Douze cibles de tests affectées rejouées avec couverture, 11 473 tests sans échec. Seul échec dérogé au build de prescription, identique sur les deux révisions, voir Lint log et task-576.
- Huit critères vérifiés. Stylelint rejoué hors cache, 0 erreur et 30 avertissements. Grep sur les 21 feuilles, aucun écart de mesure. Les 60 fichiers en attente sont distincts et hors lot. Six paires de captures présentes. Contrôle humain à compléter selon le plan, notamment l’écart anneau–texte.
- Socle mobile 1/1 et Angular 2/2 vérifié sur les deux rapports exécutés. Aucun changement de catalogue ou d’endpoint. Règle 1b sans objet pour le backend. Sonar et lint mobile sans objet.
- Serena : indisponible en revue anticipée, repli git grep. Aucune modification supplémentaire à examiner.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact
- Avertissements de lecture tolérante inchangés (14 mobile, 13 Angular).

## Sonar log

- skipped — api-mail non touché.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, itération 1/5. La première sélection Nx (sortie JSON au lieu de lignes) a lancé une lecture sur 13 projets. Contrôle refait sur les trois projets affectés de `tag:scope:mss` par le repli task-367. MSS, mss-lib et mss-e2e totalisent 0 erreur et 109 avertissements hors diff, dont 17 corrigibles.
- Seul `stylelint.config.mjs` est couvert par ESLint parmi les 23 fichiers. Auto-correction ciblée sans changement. Patch initial vide, arbre propre au commit poussé `ca2b4462`.
- Build affecté sans filtre, weda2 (cache), mss, dmp et ins verts. Échec de prescription en production, 1,40 Mo pour 1 Mo autorisé. Aucun budget modifié. Tests affectés avec couverture et second lint non exécutés. Arrêt à l’étape 2 selon le playbook, voir [question](../questions/task-562.md). Pas de /e2e ni de PR.
- Outillage de capture uniquement, le processus parent de service a terminé en 143 après les prises de vue. Arrêt ciblé du serveur weda2 de la capture et démontage par STOP du backend vérifiés. Pour les captures longues, conserver la session du lanceur active jusqu’au STOP.

### Reprise du 20 décembre 2026 sur forge-2

[Décision humaine](../questions/task-562.md) du 20 décembre 2026. **Échec maintenu et dérogation limitée à `prescription:build:production` pour task-562.** Aucune modification de `apps/prescription/project.json`, aucun projet écarté du build ou des tests. La correction est suivie par task-576, publiée en todo.

Depuis `front`, exécution de `npx nx build prescription --configuration=production --output-style=static` avec Node 24.24.0, les mêmes dépendances (manifestes et verrou identiques), dans deux arbres séparés avec des caches Nx vierges. Les trois fichiers initiaux ont les mêmes noms avec empreinte et les mêmes tailles.

| Révision | Total brut | Transfert estimé | Limite | Dépassement | Sortie |
|---|---|---|---|---|---|
| `origin/feature/nova-mss-weda-integration` seule, copie jetable `c36ec06e` | 1,40 Mo | 270,54 ko | 1 Mo | 395,79 ko | 1 |
| task-562, `ca2b4462` | 1,40 Mo | 270,54 ko | 1 Mo | 395,79 ko | 1 |

> [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 395.79 kB with a total of 1.40 MB.

Le build Nx affected complet, base `origin/feature/nova-mss-weda-integration`, tête `HEAD`, parallélisme 3, confirme cet unique échec. Les quatre autres builds passent sans lecture du cache. Tests affected avec couverture et sortie JUnit sur un cache Nx neuf, sans option de saut. ESLint seul est limité à `tag:scope:mss` par le repli task-367.

| Itération | Avant | Après | Build | Tests |
|---|---|---|---|---|
| 1/5, suite | 0 erreur, 109 avertissements | 0 erreur, 109 avertissements | 4 verts, seul prescription en échec dérogé | 12 cibles vertes sans cache, 11 473 tests JUnit sans échec |

Second lint sur mss, mss-lib et mss-e2e réussi. Respectivement 0, 57 et 52 avertissements hors diff. Aucun correctif supplémentaire, arbre propre et commit inchangé.

## Lint mobile log

- skipped — no mobile change

## E2E log

> Hors socle, quarantaine Angular E2E-COMPOSE-002 depuis 72 jours, task-350 archivée. Retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, jouée avec Angular | 1/1 | 142,10 s |
| angular | client-angular | verte, jouée avec mobile | 2/2 | 139,17 s |

- Montage partagé 89,66 s. Mobile, suite 43,72 s et parité 0,36 s. Angular, attente backend 90,11 s, suite 48,44 s et parité 0,47 s. Démontage commun 1,96 s, ports libres et aucun conteneur résiduel.
- Catalogue api-mail `1f414286`, mobile `6369af5b`, Angular `ca2b4462`. Aucun parcours modifié, aucun flaky, saut, échec, quarantaine ni divergence sur le socle.
- Hors socle, divergences mobiles à retirer pour task-544 en done (BIO-001/003/007/011, DETAIL-006, RING-002). SEARCH-001/004/005/006/007/009 cite task-450, SEARCH-008/010/012 cite task-451. Fiches de ces deux tâches absentes du plan de contrôle.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12707

## Merged

- **Date** : 2026-12-20, par `/merge task-562 --i-tested` (HAG : recette attestée par l'humain)
- **client-angular** : PR 12707 complétée (squash) dans `feature/nova-mss-weda-integration` → `f8779f84` ; branche source `feat/hpf-task-562-mesures-de-la-charte-lot-1-liste` supprimée sur TFS par `pr.sh complete` (aucune branche locale sur le poste : task codée sur forge-2)
- **Nuit e2e** : nuit du 2026-12-20 verte (`nightly.py merge-check`)
- **Dérogation** : échec `prescription:build:production` (budget) toléré pour cette task, décision humaine du 2026-12-20 (`questions/task-562.md`) ; suivi par task-576
- **CI develop** : sans objet (aucun dépôt GitHub dans la task)
- **Staging** : aucune (task lancée par `/pilote`, pas de run `/forge`)
