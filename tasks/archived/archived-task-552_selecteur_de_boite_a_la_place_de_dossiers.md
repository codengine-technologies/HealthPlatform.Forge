# todo-task-552.md — Le sélecteur de boîte prend la place du titre « Dossiers »

**Repos**: client-angular, api-mail
**Couloir**: forge-4
**Reprises**: 2
**Dependencies**: aucune (task-549 recolore `ui/mailbox-switcher/`, `mail-folder-list` et `mss-mail.component.scss` :
conflit probable, à recetter et merger l'une après l'autre)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19, captures de `/mail` sur la boîte de Virginie. L'adresse de la boîte
> ouverte occupe à elle seule une ligne sur toute la largeur, au-dessus des trois colonnes. Elle prend de la hauteur à
> la liste et à la lecture, et ajoute une charge visuelle pour une information qui ne change presque jamais.
> **Décision humaine du 2026-12-19** : option A de l'analyse du PO. Le sélecteur de boîte va en tête de la colonne des
> dossiers, et l'adresse **remplace le titre « Dossiers »**.

## Objectif

En tant que médecin qui ouvre la messagerie dans weda2, je veux que l'adresse de la boîte ouverte soit en tête de la
colonne des dossiers, à la place du titre « Dossiers ». La liste et la lecture récupèrent la ligne perdue, et je vois
toujours dans quelle boîte j'agis.

Les dossiers sont ceux de cette boîte : comme dans les messageries de référence, la boîte est la racine de leur arbre.
L'information reste visible en permanence. Un délégataire travaille dans la boîte d'un autre médecin sous sa propre
identité (règle 14), et agir dans la mauvaise boîte est le risque à éviter. On la déplace, on ne la cache pas.

Seul `client-angular` change. `api-mail` n'est touché que pour le catalogue e2e : aucune route, aucune règle, aucun
contrat ne change.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration`)

Chemins relatifs à `Client/Angular/front/libs/mss/src/`.

- **La ligne à supprimer** : `features/mail/mss-mail.component.html`, `<header class="mail-header"
  data-testid="mail-header">`, qui ne contient que `<mss-mailbox-switcher />`. Ajoutée par task-309, avec
  `justify-content: flex-end` et `padding: 0.25rem 0.75rem` dans `mss-mail.component.scss` (`.mail-header`).
- **Le sélecteur** : `ui/mailbox-switcher/`. Son déclencheur est un `ds-button` (`mailbox-switcher-avatar`) qui montre
  les initiales et `session.currentEmail()` (`mailbox-switcher-current`). Son menu (`role="menu"`) porte l'identité
  (nom, RPPS), les groupes « Mes messageries » et « Délégations », puis « Ajouter une messagerie » et « Gérer mes
  messageries ». L'état « Changement de messagerie… » (`mailbox-switcher-switching`) s'affiche pendant une bascule.
- **Le titre à remplacer** : `features/mail/components/mail-folder-list/mail-folder-list.component.html`,
  `.folder-section-title-row`. On y trouve `<div class="folder-section-title">Dossiers</div>`, puis les boutons
  « Actualiser les dossiers » (`refresh-folders-btn`) et « + » (`new-folder-btn`). Au-dessus : « Nouveau message » et
  le choix des compteurs (`folder-counter-mode`).
- **La colonne des dossiers** se redimensionne entre 240 px et son maximum (`folderPanelMinWidth = 240`,
  `mss-mail.component.ts`). Une adresse MSSanté dépasse souvent 50 caractères
  (`virginie.medecinrpps0062267@medecin.formation.mssante.fr`).
- **Les tests e2e concernés** (`front/e2e/mss-e2e/specs/functional.e2e.ts`) :
  - ils lisent `mailbox-switcher-current` ou cliquent `mailbox-switcher-avatar` : E2E-WEDA-001, E2E-MAILBOX-001,
    E2E-SHARED-002 ;
  - ils attendent `mail-header` comme signe que l'écran est rendu : E2E-SETTINGS-007 et E2E-WEDA-004.
  Aucun de ces scénarios ne décrit l'emplacement du sélecteur dans son « attendu » : leur version ne change pas.

## Règles

1. **La ligne disparaît** : `<header class="mail-header">` et sa règle `.mail-header` sont retirés. Les bandeaux
   conditionnels qui suivent (intention d'envoi, dossiers indisponibles) restent à leur place et ne s'affichent que
   lorsqu'ils ont quelque chose à dire.
2. **L'adresse remplace « Dossiers »** : dans `.folder-section-title-row`, le titre « Dossiers » laisse la place au
   déclencheur du sélecteur. Il affiche l'adresse de la boîte ouverte. « Actualiser les dossiers » et « + » restent sur
   la même ligne, à droite.
3. **L'adresse tient dans la colonne** : à 240 px de colonne, l'adresse est coupée en fin par des points de suspension,
   sans pousser les deux boutons hors de la ligne. L'adresse complète est dans l'infobulle et dans le nom accessible du
   déclencheur. Un chevron dit qu'un menu s'ouvre. `aria-haspopup` et `aria-expanded` sont conservés.
4. **Le menu ne change pas de contenu** : identité, « Mes messageries », « Délégations », « Ajouter une messagerie »,
   « Gérer mes messageries ». Il s'ouvre sous le déclencheur, aligné à gauche, entier dans la fenêtre. Il ne passe sous
   aucune colonne, et ne dépasse pas à gauche.
5. **La bascule reste annoncée** : « Changement de messagerie… » s'affiche sous le déclencheur pendant une bascule.
6. **Repères de test stables** : `mailbox-switcher`, `mailbox-switcher-avatar`, `mailbox-switcher-current` et
   `mailbox-switcher-switching` gardent leur nom. Le titre de la colonne prend un repère `folder-section-mailbox`. Les
   tests qui attendaient `mail-header` attendent désormais la liste des dossiers.
7. **Hors périmètre** :
   - les couleurs du sélecteur et de la colonne (task-549) ;
   - un marqueur « Délégation » ou « Organisation » sur le déclencheur quand la boîte ouverte n'est pas personnelle.
     Il a été proposé le 2026-12-19, sans décision : à reprendre par un `/po` ;
   - l'entrée « Comptes » du rail, l'application mobile (son en-tête est le sien), le client Blazor ;
   - le bandeau bleu de weda2 (nom, rôle, « Se déconnecter ») : il appartient au shell weda2 et porte la personne,
     pas la boîte.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec), et suite api-mail verte
- [x] Spec de `mss-mail` vue rouge sur le code d'avant : aucun `mail-header` rendu, le sélecteur est rendu dans la
      colonne des dossiers
- [x] Spec de `mail-folder-list` vue rouge : le titre de la section affiche l'adresse de la boîte, et non « Dossiers » ;
      « Actualiser les dossiers » et « + » sont toujours là
- [x] Spec de `mailbox-switcher` vue rouge : l'infobulle et le nom accessible du déclencheur portent l'adresse
      complète ; le contenu du menu reste couvert par les tests existants, verts
- [x] Scénario E2E-MAILBOX-008 ajouté / versionné dans Api/Mail/e2e/scenarios.yml, et implémenté dans chaque client où
      il est requis. Version 1, `angular: requis`, `mobile: non-applicable — l'application mobile n'a pas de colonne de
      dossiers à côté de la liste, son sélecteur vit dans sa propre barre`. Il vérifie : rien au-dessus des trois
      colonnes ; l'adresse en tête de la colonne des dossiers, à 240 px, sans débordement des boutons ; le menu ouvert
      liste la boîte courante et reste entier dans la fenêtre. Vu rouge sur le code d'avant.
- [x] Tests e2e de E2E-SETTINGS-007 et E2E-WEDA-004 adaptés au nouveau repère d'écran rendu, sans montée de version
- [x] Mesure (règle d'or 5) au `## Develop log` : à 1 440 px, hauteur de la liste et de la zone de lecture avant et
      après
- [x] `data-testid` sur tout élément interactif ajouté ; aucun libellé en dur hors des conventions du module
- [x] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [x] `/e2e` vert : socle + E2E-MAILBOX-008

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`, fenêtre de 1 440 px de large.
- Données : un compte qui porte au moins deux boîtes (la sienne et une délégation), par exemple Virginie.

1. Au-dessus des trois colonnes, plus de ligne avec l'adresse : la liste et la lecture commencent plus haut.
2. En tête de la colonne des dossiers, sous « Nouveau message » et les compteurs, l'adresse de la boîte ouverte a pris
   la place de « Dossiers ». « Actualiser » et « + » sont à sa droite.
3. Réduire la colonne des dossiers au minimum : l'adresse se termine par « … », les deux boutons restent visibles.
   Survoler l'adresse : l'adresse complète s'affiche.
4. Cliquer l'adresse : le menu s'ouvre sous elle, entier à l'écran, avec « Mes messageries », « Délégations »,
   « Ajouter une messagerie » et « Gérer mes messageries ».
5. Choisir l'autre boîte : « Changement de messagerie… », puis l'en-tête de la colonne affiche la nouvelle adresse et
   les dossiers sont ceux de cette boîte.
6. Au clavier : Tab jusqu'à l'adresse, Entrée ouvre le menu, Échap le ferme.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — ergonomie de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable — aucune fonction nouvelle, l'adresse de la boîte active reste affichée
  en permanence.
- **INS** : non applicable — aucun patient manipulé.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées. La liste des boîtes et la bascule passent par la session et le verdict de l'opérateur,
  comme aujourd'hui (règle 14). Le rôle de titulaire, de délégataire ou de membre ne change pas.
- **Interop CI-SIS** : non applicable — aucun échange.
- **Tracé PGSSI-S** : inchangé — la bascule de boîte garde sa trace actuelle. La task n'ajoute aucun acte.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non applicable — aucune donnée nouvelle. L'adresse MSSanté est déjà affichée.
- **AIPD / impact RGPD** : inchangé — même donnée, même écran, autre emplacement.

## Branches

> Pré-flight
> api-mail        basculé : fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe (task-476 en done-) → develop @46c8fcb1
> client-mobile   basculé : fix/hpf-task-476-mobile-une-liste-montre-ce-qui-existe (task-476 en done-) → develop @6bae283b
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Journal de démarrage synchronisé par lane.sh sync, plan de contrôle à jour avant réservation.

- `api-mail` (pushed) : feat/hpf-task-552-selecteur-de-boite-a-la-place-de — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-552-selecteur-de-boite-a-la-place-de
- `client-angular` (pushed, TFS) : feat/hpf-task-552-selecteur-de-boite-a-la-place-de — depuis feature/nova-mss-weda-integration

## Retours de recette

### Recette du 2026-12-19 — **ok** (humain, poste)

- Montée par `Tools/recette/recette.py` en 121 s, sans fusion locale (branches à jour avec leur intégration) :
  api-mail `955b6567`, client-angular `f1f2aeb8`, client-mobile `6bae283` (`develop`, non touché).
- Comptes à plusieurs boîtes proposés pour la recette (registre local) : georges medecinrpps0088798 (3 boîtes, dont
  une adresse très longue pour les « … ») et cyril toubib0072344 (2 boîtes).
- Vérifié par l'humain : le `## Manual Test Plan`, étapes 1 à 6. Il n'a signalé aucun écart.
- Bases de dev non restaurées (recette ok). Sauvegarde effacée.

## Timings

*(généré par `tools/timing/report.sh --task task-552 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 37 s | — | — | — | — |
| /develop | ok | 10 min 27 s | 15 (5 min 32 s) | 24 (1 h 09 min) | — | api-mail 2B/2T, client-angular 13B/22T, reprise 2, hauteur disponible |
| /review-code | ok | 1 min 12 s | — | — | — | — |
| /sonar | skipped | 0.2 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | ok | 2 min 09 s | — | — | — | — |
| /lint-mobile | skipped | 0.4 s | — | — | — | no mobile change |
| /e2e | ok | 3 min 03 s | — | — | — | e2e ×2 (2 min 40 s) |
| /review | ok | 4 min 51 s | 2 (2 min 22 s) | 3 (2 min 32 s) | — | api-mail 1B/1T, client-angular 1B/2T |
| /tech-writer | ok | 2 min 16 s | — | — | — | E029 initialisé après décision humaine, 3 tâches liées |
| /recette | ok | 9 min 00 s | — | — | — | — |
| **Total cycle** | | **35 min 39 s** | **17 (7 min 55 s)** | **27 (1 h 11 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×15 (4 min 26 s), restore ×1 (8.4 s)

## Develop log

- Serena : indisponible (serveurs MCP absents de la session), repli git grep.
- frontend-design : appliqué (messagerie, liste des dossiers et sélecteur).
- Le sélecteur prend la place du titre, sous les compteurs. La liste et la lecture remontent au bord supérieur.
- Le bouton donne la priorité à l’adresse, avec une ellipse, une infobulle et le chevron du design system. Les deux actions gardent leur largeur.
- La carte ds-card garde son contenu et s’ouvre sous le bouton, au-dessus des colonnes. Le clavier permet de la refermer.
- Une seule tâche en cours sur forge-4. Les deux branches étaient propres et au bon nom.
- Aucun changement de DTO, contrat, interop ou endpoint. api-mail porte seulement le catalogue, relu par PyYAML et les 20 ScenarioCatalogTests. Identifiant vérifié libre sur les branches distantes.
- Vitest avec --root libs/mss, 3 rouges attendus sur la version initiale (en-tête encore rendu, « Dossiers » encore présent, infobulle absente), puis 19 tests verts dans les trois fichiers. La première commande depuis front sans --root n’avait trouvé aucun test et ne compte pas.
- E2E-MAILBOX-008 v1 rouge sur la page initiale, les trois colonnes commencent à 122,69 px au lieu de 88 px. À 1 440 × 900 px, liste et lecture passent chacune de 777,31 à 812 px (+34,69 px). Mutation CSS dans le navigateur, clip au lieu de ellipsis, assertion CSS rouge puis mutation retirée.
- Une coupure du proxy sur la restauration des réglages pendant la recompilation. Essai isolé vert puis 5/5 verts en série sans reprise Playwright sur le banc de développement (E2E-MAIL-002, MAILBOX-001, SETTINGS-007, WEDA-004, MAILBOX-008). TypeScript e2e vert.
- nx build weda2 vert. npm test vert sur 12 cibles, dont 9 réutilisées par Nx et mss-lib exécutée. ESLint des fichiers modifiés, zéro erreur, six avertissements antérieurs dans functional.e2e.ts. Les specs unitaires, HTML et SCSS sont hors configuration ESLint directe.
- Contrôle des consommateurs
  - api-mcp        : aucun impact
  - client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
  - client-mobile  : aucun impact
  - client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
  - client-angular : aucun impact
- client-angular a3c9173a poussé, vert marqué. Passe qualité manuelle selon §Q (/simplify natif absent), aucune retouche. Le bouton natif garde les jetons du bouton stroke et porte directement son nom et ses attributs ARIA. La projection conserve la session de la page et évite de la réinjecter dans la liste.
- Le serveur du banc de développement a signalé un délai de démontage malgré la fin du processus enfant. Les ports sont libres, aucun conteneur du banc ne reste.
- api-mail 33483ace poussé, build sans erreur, suite complète 9 106 réussites, 19 ignorés, 0 échec, dont 1 582 tests d’intégration réussis. Vert marqué. Passe qualité manuelle selon §Q, aucun changement sur le catalogue.
- Autocontrôle des critères de fin, 10 sur 11 vérifiés, porte des deux clients à exécuter après la revue anticipée. Étape suivante /review task-552 --code.

### Reprise 1 après /review

- B1. E2E-MAILBOX-008 renforcé sur le vrai écran avec réponse 503 des dossiers retenue jusqu'à l'ouverture du menu. Rouge sur a3c9173a (haut du menu 208,22 px, bas du bouton 249,22 px). Vert après ancrage CSS, sans mesure figée au clic, après E2E-MAIL-002. L'assertion de déplacement et le contrôle du menu entier préviennent la récidive.
- Seul appel de toggle dans le gabarit, contrôlé par git grep. Le sélecteur conserve l'état du menu et l'accès clavier. Bascule embarquée et SETTINGS-007 vertes. WEDA-004 vert au rejeu isolé après une coupure du proxy sur GET. Aucun contrat touché, mêmes avertissements que précédemment.
- client-angular 0d006bd9 poussé et vert marqué. TypeScript e2e, build et tests verts (12 cibles, 9 en cache), ESLint sans erreur. Passe qualité manuelle sans autre changement. Vert api-mail 33483ace réutilisé après contrôle du marqueur.

### Reprise 2 après /review

- B2. E2E-MAILBOX-008 renforcé à 1 440 × 400 px après bandeau. Rouge sur 0d006bd9 en retirant la règle @supports dans le navigateur (75,39 % de carte visible). Le rendu unique sans position-area suit le flux, mesure la carte ouverte après rendu et borne sa hauteur et sa largeur à la fenêtre. Vert sur la carte entière et le dernier bouton accessible par défilement interne, après E2E-MAIL-002. B1 reste vert.
- MAILBOX-001, SETTINGS-007 et WEDA-004 verts. Un écran d’erreur temporaire Vite pendant la recompilation bloquait MAIL-002, vert au rejeu avec MAILBOX-008. Seul le sélecteur lit la référence menu. Typage de viewChild corrigé après TS2353 en précisant les deux types avec read, sans changement du rendu.
- client-angular 7302e007 poussé et vert marqué. TypeScript e2e, build et tests verts (12 cibles, 9 en cache), ESLint sans erreur après formatage. Passe qualité manuelle sans autre changement. Vert api-mail 33483ace réutilisé après contrôle du marqueur. Contrats inchangés.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (profil Claude absent de Codex), repli généraliste indépendant Orca.
- Serena : indisponible (MCP absent), repli git grep.
- Catalogue et projection conformes. Règle 1b, disposition initiale couverte par E2E-MAILBOX-008 rouge puis vert. Aucun endpoint modifié. Trois consommateurs sans impact, avertissements préexistants identiques au contrôle de développement.

#### À corriger par la reprise

- B1. Les coordonnées relevées au clic dans mailbox-switcher.component.ts, lignes 114 à 118, restent fixes lorsque le bandeau d'échec des dossiers apparaît. Ancrer le menu au bouton et prouver le déplacement avec une réponse tardive des dossiers.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (profil Claude absent de Codex), repli généraliste indépendant Orca.
- Serena : indisponible (MCP absent), repli git grep.
- B1 corrigé et prouvé. Règle 1b inchangée, contrôle des consommateurs identique.

#### À corriger par la reprise

- B2. Le repli sans position-area limite la hauteur à 50dvh. À 400 px de haut, après bandeau, il laisse le menu dépasser la fenêtre de 49 px. Borner la carte à l'espace réellement disponible et prouver le cas sans ancrage CSS.

#### Arbitrage humain

Aucun.

### Passage 3 (revue anticipée) — APPROVED

- Relecteur : reviewer indisponible (profil Claude absent de Codex), repli généraliste indépendant Orca.
- Serena : indisponible (MCP absent), repli git grep.
- api-mail approved at 33483aceff08d699c085e0cecbdcd28d416e9441. Catalogue v1 conforme. Aucun endpoint modifié. Trois consommateurs sans impact et mêmes avertissements que dans le journal de développement.
- client-angular approved at 7302e007. B1 et B2 corrigés. Projection, accessibilité et menu relus. E2E-MAILBOX-008 rouge puis vert sur la disposition initiale, le bandeau tardif et la hauteur de 400 px. Pas de régression identifiée ni d'arbitrage.

### Passage 4 (validation finale) — APPROVED

- Relecteur indépendant Orca, repli généraliste (profil reviewer Claude indisponible). Serena indisponible, aucun symbole à rechercher. Les deux diffs depuis approbation sont vides, B1 et B2 restent corrigés.
- api-mail, build + tests : vert de /develop réutilisé (33483ace). Catalogue seul, aucun comportement d’endpoint modifié.
- client-angular, build + tests : vert de /develop réutilisé (7302e007). Déplacement et menu prouvés par E2E-MAILBOX-008 v1, rouge sur la page initiale, l’arrivée du bandeau et la fenêtre basse avant correction.
- 11 critères de fin vérifiés. Deux voies jouées, socle et nouveau scénario conformes au catalogue, parité verte. Aucun bloquant, aucune suggestion ni arbitrage.
- Contrôle des consommateurs
  - api-mcp        : aucun impact
  - client-mobile  : aucun impact
  - client-angular : aucun impact
- Amélioration continue, exemple du menu déplacé après ouverture et récidive du cas de fenêtre basse consignés dans conventions/e2e.md.
- Étape 8, bases c3524480 et a3264a4e intégrées sans conflit sur les branches de travail. Empreintes git patch-id identiques avant et après. Builds des deux dépôts, 20 tests du catalogue, TypeScript E2E et suite Angular (12 cibles, 9 en cache) verts sur 955b6567 et f1f2aeb8. Passage E2E antérieur à cette synchronisation, sans rejeu.

## Sonar log

Aucun fichier analysé par Sonar. Seul le catalogue e2e change dans api-mail.

## Lint log

- Mode affected, origin/feature/nova-mss-weda-integration...HEAD, filtre tag:scope:mss. Repli task-367 avec nx show projects puis nx run-many pour mss, mss-lib et mss-e2e. Build et suite sans restriction de portée.
- 0 erreur, 109 avertissements sur les trois projets. Première liste de fichiers invalide après avancée de la branche distante, comparaison depuis la base commune rétablie.
- ESLint JSON, 0 erreur et 6 avertissements avant et après, aucun corrigeable ni sur ligne ajoutée (git diff -U0). HTML, SCSS et tests unitaires ignorés par la configuration directe. Aucune itération. Build et suite verts réutilisés, code inchangé.

## Lint mobile log

- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | catalogue API | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 39 s |
| angular | weda2 et catalogue API | ✅ jouée avec mobile | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 37 s |

- Mobile, montage 86,7 s, suite 39,6 s, parité 0,6 s, attente Angular 30 s, démontage commun 1,8 s.
- Angular, attente du montage commun 88,1 s, suite 67,9 s, parité 0,7 s.
- Catalogue Api/Mail/e2e/scenarios.yml sur la branche de task-552 (33483ace). Angular 7302e007, mobile 6bae283b.
- Aucune quarantaine, divergence ouverte ni modification de parcours sans spec. Démontage complet, ports libres et aucun conteneur résiduel.

Socle + 1 scénario créé : E2E-MAILBOX-008

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-MAILBOX-008 | 1 | headless | L'adresse de la boîte ouverte remplace le titre des dossiers | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/419
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12692

Les deux PR portent le label awaiting-human-merge. Recette et intégration séparées de task-549.

## Merged

Mergée le 2026-12-19 par `/merge task-552 --i-tested`, après la recette humaine ok du même jour.

- api-mail : PR #419, squash `e5dba884` sur `develop`. CI `develop` verte (run 50493099931). Branche distante supprimée.
- client-angular : PR 12692 (Azure DevOps), complétée en squash, `a5445194` sur `feature/nova-mss-weda-integration`. Branche source supprimée par Azure.
- Nuit e2e du 2026-12-19 : verte. Aucune branche staging (task lancée par `/pilote` sur forge-4).
