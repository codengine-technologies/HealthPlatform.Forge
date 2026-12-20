# todo-task-567.md — Mesures de la charte, lot 6 : contacts, réglages, signatures, modèles, boîtes — et fin de la liste d'attente

**Repos**: client-angular
**Couloir**: forge-2
**Dependencies**: task-560 et task-561 (mergées : couleurs de ces pages), task-563, task-564, task-565, task-566 (mergées : cette task retire la liste d'attente)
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
  | `features/contacts/` | 125 | 27 | 26 | 3 |
  | `features/settings/` | 39 | 24 | 5 | — |
  | `features/settings/ring-legend/` | 10 | 1 | 4 | — |
  | `ui/mailbox-quota-widget/` | — | 2 | 2 | — |
  | `features/signatures/` | 1 | 1 | 8 | — |
  | `features/templates/` | 1 | 7 | 12 | — |
  | `features/mailbox-management/` | — | — | 1 | — |
  | `features/pending-sends/` | — | — | 3 | — |
  | `ui/error-reference/` | 3 | 1 | — | — |
  | **Total** | **179** | **63** | **61** | **3** |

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
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente, qui est alors **vide** : elle est retirée, et la
   règle s'applique à tout `libs/mss` sans exception. L'entrée `mesure-hors-charte` de `conventions/angular.md` le
   dit. Un fichier oublié par la série est migré ici, pas laissé.
6. **Hors périmètre** : couleurs et tailles de texte (lots de couleurs), composants (task-568 à task-573), libellés,
   clavier, et les fichiers des autres lots.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Lint passes : stylelint sur `libs/mss` (0 erreur)
- [x] Liste d'attente stylelint retirée ; la règle passe sur tout `libs/mss` ; `conventions/angular.md` à jour
- [x] Dans les feuilles de style du lot, vérifiable par `grep` : 0 espacement, arrondi, graisse ou interligne fixe hors
      des exceptions commentées de la règle 3
- [x] Captures avant / après de chaque écran du lot dans le `## Develop log`, avec la liste des décalages visibles
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis les pages Contacts, Réglages, Signatures, Modèles, Gestion des boîtes et Envois en attente.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Contacts** et **Annuaire Santé**.
2. **Réglages**, **Signatures**, **Modèles**.
3. **Boîtes** (sélection, rattachement, gestion) et **Envois en attente**.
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

> **Pré-flight** — client-angular basculé : feat/hpf-task-564-mesures-de-la-charte-lot-3-detail-du (task-564 en done-) → feature/nova-mss-weda-integration @55cefc86
> forge NON MIS À JOUR avant réservation (journal local). Synchronisation réussie par lane.sh claim.

- `client-angular` (pushed, TFS) : feat/hpf-task-567-mesures-de-la-charte-lot-6-contacts — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-567 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 43 s | 1 (43 s) | — | — | client-angular 1B/0T |
| /develop | ok | 15 min 42 s | 4 (2 min 12 s) | 3 (6 min 08 s) | — | client-angular 4B/3T |
| /review-code | ok | 2 min 01 s | — | — | — | — |
| /sonar | skipped | 0.1 s | — | — | — | api-mail non touché |
| /lint-angular | ok | 7 min 46 s | 1 (30 s) | 1 (5 min 30 s) | — | 1 itération(s), client-angular 1B/1T |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 6 min 10 s | — | — | — | e2e ×3 (5 min 43 s) |
| /review | ok | 1 min 22 s | — | — | — | — |
| /tech-writer | ok | 1.0 s | — | — | — | E029, task-567 intégrée |
| **Total cycle** | | **34 min 48 s** | **6 (3 min 27 s)** | **4 (11 min 39 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×11 (18 min 36 s), lint ×14 (2 min 41 s)

## Develop log

- frontend-design : appliqué (contacts, annuaire, réglages, signatures, modèles, boîtes, envois et widgets).
- Conserver les composants, la hiérarchie et le focus, sans toucher aux gabarits.
- Utiliser les jetons de mesure Weda, arrondis au plus proche puis au supérieur en cas d’égalité. Comparer les mêmes vues de test avant et après.
- Serena : indisponible (MCP absent), repli git grep.

- Seul client-angular change. Aucun contrat, endpoint ni parcours modifié. Pas de publication NuGet.
- Retrait de la liste d’attente et de la désactivation de la règle dans `front/stylelint.config.mjs`. Avant migration, Stylelint compte 364 erreurs. Après migration des 11 feuilles, dont le formulaire de rattachement et le widget de notification, 0 erreur et 21 avertissements hors du lot.
- Vérification des propriétés par recherche et comparaison avec `55cefc86` et les définitions de la charte. 546 substitutions, 27 jetons définis, aucune mesure fixe restante sur les propriétés visées. Les dimensions et bordures sont conservées.
- La convention `mesure-hors-charte` couvre désormais tout `libs/mss` et rappelle de mesurer les en-têtes avec actions.
- Nouveau contact, contrôle Playwright sur la carte d’identité. Le dépassement horizontal de 11 px à la base atteignait 15 px après arrondi. Le titre peut maintenant se répartir sur plusieurs lignes et le groupe de boutons se replie si nécessaire. Mesure finale de 0 px de dépassement et 12 px entre titre et groupe à 768, 920, 1 024, 1 280 et 1 920 px de large.

### Comparaisons sous Chromium

Même montage weda2 de test, données synthétiques, 1 920 × 1 080, racine de 16 px. Base `55cefc86` et branche. Pour la gestion et le rattachement, comparaison après chargement de l’annuaire dans la même page avec les styles de base recompilés et encapsulés. Les réglages avaient déjà un défilement vertical, dont l’amplitude augmente de 116 px sur la page entière. Aucun nouveau défilement, chevauchement ni texte coupé observé dans les vues comparées.

| Vue | Avant | Après | Écart visible |
|---|---|---|---|
| Contacts | [Avant](../Docs/audits/task-567/avant-contacts.png) | [Après](../Docs/audits/task-567/apres-contacts.png) | Lignes de navigation plus hautes de 4 px et pastilles plus arrondies. |
| Nouveau contact | [Avant](../Docs/audits/task-567/avant-nouveau.png) | [Après](../Docs/audits/task-567/apres-nouveau.png) | Titre de la carte d’identité sur deux lignes, trois choix alignés à droite. |
| Annuaire Santé | [Avant](../Docs/audits/task-567/avant-annuaire.png) | [Après](../Docs/audits/task-567/apres-annuaire.png) | Champs de recherche plus espacés en hauteur. |
| Réglages | [Avant](../Docs/audits/task-567/avant-settings.png) | [Après](../Docs/audits/task-567/apres-settings.png) | Chaque section gagne 4 px de marge intérieure en haut et en bas. |
| Lecture et densité | [Avant](../Docs/audits/task-567/avant-densite.png) | [Après](../Docs/audits/task-567/apres-densite.png) | Légers décalages des traits dans les aperçus et des sections voisines. |
| Quota de la boîte | [Avant](../Docs/audits/task-567/avant-quota.png) | [Après](../Docs/audits/task-567/apres-quota.png) | Marges de 5,6 à 6 px. Section décalée dans la page. |
| Signatures | [Avant](../Docs/audits/task-567/avant-signatures.png) | [Après](../Docs/audits/task-567/apres-signatures.png) | État vide inchangé à l’œil. |
| Modèles | [Avant](../Docs/audits/task-567/avant-templates.png) | [Après](../Docs/audits/task-567/apres-templates.png) | État vide inchangé. |
| Choix de la boîte | [Avant](../Docs/audits/task-567/avant-select.png) | [Après](../Docs/audits/task-567/apres-select.png) | Pas de changement visible. |
| Rattachement | [Avant](../Docs/audits/task-567/avant-onboarding.png) | [Après](../Docs/audits/task-567/apres-onboarding.png) | Liste des boîtes inchangée. |
| Gestion des boîtes | [Avant](../Docs/audits/task-567/avant-accounts.png) | [Après](../Docs/audits/task-567/apres-accounts.png) | Liste et formulaire inchangés. |
| Envois en attente | [Avant](../Docs/audits/task-567/avant-pending-sends.png) | [Après](../Docs/audits/task-567/apres-pending-sends.png) | État vide inchangé à l’œil. |

- Commit client-angular `ea0eab07 feat(mss): aligner les mesures des formulaires et généraliser le contrôle Stylelint — task-567`. Build weda2 vert après relance (un processus interrompu, code 143). Suite npm test verte, 13 cibles dont 9 en cache. ESLint ciblé sans erreur, 11 SCSS sans configuration ESLint, vérifiés par Stylelint. Marqueur vert posé après envoi.
- Deux démontages de capture signalent un arrêt forcé après trois minutes. Ports et conteneurs vérifiés libres après chaque passage.
- Passe qualité §Q en session (outil natif simplify absent). Réutilisation des jetons, aucune abstraction ajoutée, pas de simplification supplémentaire. Contrôle du diff et fins de ligne verts. Sept critères vérifiés, socle à jouer après approbation.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `ea0eab07c2ccfecd1ef923422e868e7e1464f303`. Relecteur indépendant `reviewer` (Claude Opus 5.5 en lecture seule). 11 feuilles et configuration relues. Jetons, arrondis et retrait de la liste conformes. Aucun bloquant ni arbitrage.
- Règles 1b et 1c sans objet, aucun endpoint ni parcours modifié.
- Serena : indisponible (connexion), repli Grep du relecteur et git grep.
- Suggestions hors diff : harmoniser les zéros sans unité de mailbox-select et attach-confirmation, étendre le contrôle aux décalages et aux graisses en mots. Vérification complémentaire inscrite dans la convention.
- Contrats, avertissements préexistants de lecture tolérante sur 14 champs mobile et 13 Angular.

- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant `reviewer` (Claude Opus 5.5) sur `ea0eab07..HEAD` vide. Serena : indisponible (connexion), repli Grep. Arbre et fichiers non suivis vérifiés par la forge. Aucun bloquant ni arbitrage.
- Huit critères vérifiés. Build et tests verts de /develop réutilisés par empreinte exacte. Stylelint rejoué, zéro erreur et 21 avertissements hors diff. Mesures et définitions des jetons revérifiées, 24 captures présentes. Aucun changement de parcours ni d’endpoint. Socle vert et parité conforme. Intégration déjà à jour.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### Amélioration continue

La conversion des espacements révèle le débordement de l’en-tête du formulaire de contact. Contrôle du débordement à plusieurs largeurs et recherche des valeurs non détectées par Stylelint consignés dans `conventions/angular.md`, entrée `mesure-hors-charte`.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration` à 55cefc86. Repli task-367 pour limiter ESLint à mss, mss-lib et mss-e2e. ESLint ciblé sur le diff, avant, avec --fix puis après, 0 erreur et 11 avertissements pour les SCSS sans configuration ESLint. Stylelint les couvre. Patch initial vide, aucune modification ni correction manuelle.
- Itération 1/5. Projets MSS avant et après, 0 erreur et 109 avertissements hors diff dont 17 corrigibles. Second lint depuis le cache.
- Les cinq builds affectés réussissent, dont trois en cache. Tests avec couverture sans cache sur 12 projets, 11 476 tests JUnit sans échec ni erreur. Marqueur de /develop inchangé.

## Lint mobile log

- skipped — aucun changement mobile.

## E2E log

Hors socle, E2E-COMPOSE-002 reste en quarantaine depuis 72 jours. Task-350 archivée, retrait à décider par l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile | Empreinte identique | Verte réutilisée de task-564 du 20/12/2026 | 1 vert | 0 s |
| Angular | client-angular modifié | Verte jouée sur ea0eab07 | 2 verts | 5 min 43 s |

- Angular, montage 104 s, application 148 ms, suite 57 s, parité 696 ms. Le démontage signale un arrêt forcé après 3 min. Ports libres et aucun conteneur de test résiduel. Durée totale au-dessus de 1,5 fois la médiane des dix passages Angular précédents (200 s).
- Catalogue api-mail e31d4d17, mobile cf4ec4d8. Aucun flaky, aucune quarantaine ni divergence dans le socle. Aucun parcours modifié sans scénario.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12713 (awaiting-human-merge)

## Merged

- 2026-12-20, par l'humain (`/merge task-567 --i-tested`), sans synchronisation (fusion propre).
- `client-angular` : [!12713](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12713) complétée en squash
  `45aede97` sur `feature/nova-mss-weda-integration`. Branche source supprimée ; clone du poste à jour sur
  `feature/nova-mss-weda-integration` (aucune branche locale de la task sur le poste).
- Nuit e2e du 2026-12-20 verte.
