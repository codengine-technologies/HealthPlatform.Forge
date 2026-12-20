# todo-task-565.md — Mesures de la charte, lot 4 : fiche patient et biologie

**Repos**: client-angular
**Couloir**: forge-3
**Dependencies**: task-557 (mergée : couleurs de ces écrans), task-562 (mergée : garde-fou stylelint)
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
  | `features/patient/` | 5 | — | 1 | — |
  | `features/patient/components/biology-timeline/` | 20 | 6 | 15 | — |
  | `features/patient/components/clinical-synthesis/` | 16 | 4 | 4 | — |
  | `features/patient/components/medical-document-modal/` | 16 | 7 | 2 | 1 |
  | `features/patient/components/medical-history/` | 18 | 5 | 4 | — |
  | `features/patient/components/patient-card/` | 12 | 5 | 4 | — |
  | `features/patient/components/patient-search/` | 12 | 4 | 2 | — |
  | `features/patient/components/patient-timeline/` | 21 | 7 | 3 | — |
  | `features/patient/components/timeline-document-group/` | 21 | 9 | 8 | 2 |
  | `features/patient/components/timeline-period-separator/` | 2 | — | 1 | — |
  | `ui/biology/` | 24 | 8 | 6 | — |
  | `ui/biology-value/` | — | 4 | 4 | — |
  | **Total** | **167** | **59** | **54** | **3** |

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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la fiche d'un patient.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Recherche** et **carte** patient.
2. **Chronologie**, **synthèse**, **antécédents** et fenêtre du document médical.
3. **Biologie** : chronologie et valeurs.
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
- `client-angular` (pushed, TFS) : feat/hpf-task-565-mesures-de-la-charte-lot-4-fiche-patient — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-565 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 37 s | 1 (40 s) | — | — | client-angular 1B/0T |
| /develop | ok | 7 min 48 s | 2 (46 s) | 1 (1 min 56 s) | — | client-angular 2B/1T |
| /review-code | ok | 7 min 38 s | — | — | — | — |
| /sonar | skipped | 0.3 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 8 min 51 s | 3 (1 min 25 s) | 1 (5 min 23 s) | — | 1 itération(s), client-angular 3B/1T, 4/5 builds, exception prescription identique, à revérifier après synchronisation |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile inchangé |
| /e2e | ok | 5 min 50 s | — | — | — | e2e ×5 (8 min 06 s), socle après synchro, Angular rejoué, mobile réutilisé |
| /review | ok | 46 s | 3 (25 s) | 1 (20 s) | — | client-angular 3B/1T, DOD 8/8, PR !12711, HAG |
| /tech-writer | ok | 1.5 s | — | — | — | E029, task-565 intégrée |
| **Total cycle** | | **32 min 35 s** | **9 (3 min 17 s)** | **3 (7 min 40 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×5 (8 min 34 s), lint ×12 (2 min 12 s)

## Develop log

- client-angular, e385cec6 — feat(mss): aligner les mesures de la fiche patient et de la biologie sur Weda — task-565. Branche poussée, arbre propre. Aucun changement de DTO, d’interop, de contrat ou de parcours.
- frontend-design : appliqué (fiche patient, recherche, chronologies, synthèse, antécédents, fenêtre et valeurs de biologie). Structure, couleurs, tailles de texte et interactions préservées.
- Serena : indisponible (MCP absent), repli git grep.
- Rouge au retrait des 12 seules exemptions sur f8779f84, avant modification des feuilles. `npx stylelint 'libs/mss/**/*.scss' --quiet` sort en 2 avec 284 erreurs sur ces 12 fichiers. Après migration, `npx nx run mss-lib:stylelint` rend 0 erreur et 30 avertissements existants (dont 5 du lot, break-word et animation sur une ligne). Grep étendu aux décalages et aux zéros, aucun écart. Le centrage relatif de la jauge reste à 50 % et porte son commentaire.
- `npm run build` et `npm test` réussis, 13 cibles de tests dont 9 réutilisées par Nx. Vert marqué sur e385cec6. ESLint ciblé sans erreur, les 12 SCSS ignorés par ESLint sont contrôlés par Stylelint.
- Passe qualité intégrée selon §Q, inspection directe du diff (commande native /simplify absente de Codex). Jetons partagés, pas de nouveau sélecteur ni de duplication à extraire, aucune retouche. Fins de ligne homogènes. DOD 7/8, socle à jouer après approbation.

### Comparaison visuelle

Chrome 1440 × 900 sur weda2 et données synthétiques e2e. Même jeu avant et après. La recherche a été reprise après stabilisation des résultats, avec la feuille Sass de f8779f84 recompilée dans la page pour l’avant. La synthèse utilise trois exemples injectés dans le signal en mémoire. Le composant d’antécédents sans appelant est monté isolément en Angular avec sa classe, son gabarit et ses styles, sans registre des icônes.

| Vue | Avant | Après | Écarts observés |
|---|---|---|---|
| Recherche | [Avant](../Docs/audits/task-565/avant-recherche.png) | [Après](../Docs/audits/task-565/apres-recherche.png) | Résultat plus haut de 4 px, arrondis de 6 à 8 px. |
| Carte et chronologie | [Avant](../Docs/audits/task-565/avant-fiche.png) | [Après](../Docs/audits/task-565/apres-fiche.png) | Badge élargi de 4 px, marqueur décalé de 1 px à droite, lignes plus espacées. |
| Document déplié et jauges | [Avant](../Docs/audits/task-565/avant-valeurs.png) | [Après](../Docs/audits/task-565/apres-valeurs.png) | Retrait de 46 à 48 px. Défilement vertical existant de 71 à 79 px. |
| Fenêtre de document | [Avant](../Docs/audits/task-565/avant-document.png) | [Après](../Docs/audits/task-565/apres-document.png) | Arrondis des badges, de la fermeture et des sections de 6 à 8 px. Hauteur inchangée. |
| Chronologie de biologie | [Avant](../Docs/audits/task-565/avant-biologie.png) | [Après](../Docs/audits/task-565/apres-biologie.png) | Boutons et cellules légèrement plus espacés. |
| Synthèse clinique | [Avant](../Docs/audits/task-565/avant-synthese.png) | [Après](../Docs/audits/task-565/apres-synthese.png) | Arrondis harmonisés, disposition des cartes conservée. |
| Antécédents | [Avant](../Docs/audits/task-565/avant-antecedents.png) | [Après](../Docs/audits/task-565/apres-antecedents.png) | Filtres plus larges de 4 px, hauteur inchangée. |

Comparaison des boîtes et débordements du DOM, puis lecture des captures. Aucun nouveau défilement, chevauchement ni texte coupé observé à cette taille. Recette humaine à effectuer.

- Démontage des captures par STOP. Avertissement du lanceur à trois minutes, les deux processus enfants étaient déjà terminés (état Z), six ports libres, aucun conteneur e2e résiduel. Ce montage pour captures ne valide pas le socle.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `e385cec6b4721d1c3acc4d6a42f007fd7c6cb564` depuis f8779f84.
- Relecteur : reviewer indisponible (type Claude absent dans Codex), repli généraliste indépendant en lecture seule.
- Serena : indisponible (MCP absent), repli git grep.
- ✅ Fiche, recherche, carte, chronologies, synthèse, antécédents et documents. Les jetons existent, les arrondis respectent la charte. Sept paires de captures sans coupure ni chevauchement nouveau à la taille testée. Antécédents isolés faute d’appelant.
- ✅ Biologie et jauges, centrage relatif commenté, interfaces inchangées. ✅ Stylelint, douze exemptions retirées sans ajout. Aucun bloquant ou arbitrage.
- Règles 1b et 1c, aucun endpoint ni parcours modifié. Stylelint de 284 erreurs à 0. Socle à jouer.
- Contrats 4c (avertissements de lecture tolérante sur 14 champs mobile et 13 Angular).

- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 2 (validation finale avant synchronisation) — APPROVED

- Relecture indépendante généraliste, diff e385cec6..HEAD vide, aucun constat. Serena : indisponible (MCP absent), repli git grep sans objet. Build et suite réutilisés par green.py sur e385cec6. Stylelint et contrats rejoués, mêmes verdicts. DOD 8/8, socle et parité verts, aucun changement de parcours.
- Synchronisation normale, intégration 1cf14369 dans 1152f5a6, sans conflit ni correction. Les deux fichiers de prescription sont identiques à la cible, les 13 fichiers du lot sont identiques au commit approuvé. Build weda2 et suite complète verts après synchronisation, 13 cibles dont 12 en cache. Vert marqué par /review. Nouveau contrôle e2e sur cette empreinte avant PR.

### Passage 3 (validation finale après synchronisation) — APPROVED

- client-angular approved at `1152f5a622ba5b189eb6d754df2666e17e1e70f5`. Relecteur indépendant généraliste, résolution vide vérifiée par remerge-diff, 13 fichiers du lot inchangés. Serena : indisponible (MCP absent), repli git grep sans objet. Aucun bloquant ni suggestion.
- Vert de /review réutilisé sur 1152f5a6. DOD 8/8. Règle 1b sans objet, catalogue inchangé, deux rapports exécutés et porte verte. Contrôle 4c identique.
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact
- Amélioration continue — la règle Stylelint couvre douze feuilles de plus. Pour le démontage, contrôler les ports et conteneurs même quand le lanceur signale un délai (agents/e2e.md, étape 5).

## Sonar log

- Étape sautée, api-mail inchangé.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration` à f8779f84. Repli task-367 pour restreindre le lint aux projets affectés de `tag:scope:mss` (mss, mss-lib et mss-e2e). Build et tests sur tout le périmètre affecté.
- Itération 1/5. Baseline de 0 erreur, 109 avertissements hors diff dont 17 corrigibles. Seul `stylelint.config.mjs` relève d’ESLint dans le diff. Auto-correction ciblée sans changement, patch initial vide. Les feuilles relèvent de Stylelint.
- **Échec de prescription:build:production**. Le build affecté complet sort en 1, weda2 (cache), mss, dmp et ins passent. Rejeu sur forge-3 dans deux copies jetables des arbres Git, mêmes dépendances, caches Nx vierges, `npx nx build prescription --configuration=production --output-style=static`.

| Version | Total initial | Budget | Dépassement | Transfert estimé | Code |
|---|---|---|---|---|---|
| Intégration f8779f84 | 1,40 Mo | 1 Mo | 395,79 ko | 270,54 ko | 1 |
| task-565 e385cec6 | 1,40 Mo | 1 Mo | 395,79 ko | 270,54 ko | 1 |

[Décision humaine du 20/12/2026 transmise par pilote-forge](../questions/task-564.md), pour les lots task-563 à task-566. Dérogation limitée à cet échec identique, budget inchangé. Correction suivie par task-576, [PR !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708) non fusionnée lors du contrôle.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1 | 0 → 0 | 109 → 109 hors diff | 4/5, prescription ci-dessus | 12 cibles, 11 474 tests sans échec, couverture sans cache |

La PR !12708 a été intégrée à 1cf14369 pendant la suite. La dérogation tombe à la synchronisation normale. Contrôler à nouveau les cinq builds avant ouverture de la PR.

Après synchronisation normale avec 1cf14369 (task-576 intégrée), les cinq builds affectés passent, dont quatre en cache. Prescription recompilée à **445,64 ko** pour 1 Mo, budget inchangé. **Aucune dérogation retenue**.

## Lint mobile log

- skipped — no mobile change

## E2E log

Quarantaine hors socle, E2E-COMPOSE-002 Angular depuis 72 jours, task-350 archivée, retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile cf4ec4d | client-angular | Jouée avec Angular puis réutilisée sur la même empreinte (task-565 à 13 h 54) | 1 vert | 161,259 s puis 0 s |
| Angular e385cec6 | client-angular | Jouée avec mobile | 2 verts | 158,477 s |
| Angular 1152f5a6 | synchronisation | Rejouée seule | 2 verts | 142,366 s avant démontage |

- Catalogue api-mail e31d4d17 sur develop. Aucun scénario ajouté ou versionné, aucun gabarit modifié. Aucun flaky, rouge, écart ou quarantaine sur le socle.
- Montage commun 97,045 s. Suites mobile 45,456 s et Angular 59,617 s. Parité 0,550 et 0,597 s. Démontage 1,816 s. Médiane précédente des dix passages communs 182 s.
- Rejeu Angular, montage 88,116 s, suite 53,432 s, parité 0,667 s. Démontage backend 1,967 s, alerte du lanceur après 3 min d’attente. Mesure totale 322,995 s, médiane 330 s. Six ports libres et aucun conteneur résiduel aux deux passages.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12711 — awaiting-human-merge

## Merged

- 2026-12-20, par l'humain (`/merge task-565 --i-tested`), sans synchronisation (fusion propre).
- `client-angular` : [!12711](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12711) complétée en squash
  `f85f7193` sur `feature/nova-mss-weda-integration`. Branche source supprimée ; clone du poste à jour sur
  `feature/nova-mss-weda-integration` (aucune branche locale de la task sur le poste).
- Nuit e2e du 2026-12-20 verte.
