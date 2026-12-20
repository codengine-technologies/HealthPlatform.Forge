# todo-task-568.md — Composants de la charte, lot 1 : liste, dossiers et ossature — et garde-fou

**Repos**: client-angular
**Couloir**: forge-3
**Dependencies**: task-562 et task-564 (mergées : mesures de ces pages, `mail-tag` et `mail-folder-item` compris)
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
  | `features/mail/` | 8 | — | — | — | — |
  | `features/layout/` | 1 | — | — | — | — |
  | `features/mail/components/mail-list/` | 27 | — | — | — | 1 |
  | `features/mail/components/mail-header/` | 8 | 1 | — | — | — |
  | `features/mail/components/inbox-biology-ack-chip/` | 2 | — | — | — | — |
  | `features/mail/components/mail-folder-list/` | 8 | 1 | — | — | — |
  | `ui/mailbox-switcher/` | 1 | — | — | — | 2 |
  | `ui/mailbox-list-item/` | 1 | — | — | — | — |
  | `ui/mail-undo-toast/` | 1 | — | — | — | — |
  | `ui/pending-sends-banner/` | — | — | — | — | 1 |
  | `ui/offline-status-widget/` | 1 | — | — | — | — |
  | `ui/sync-progress-widget/` | 2 | — | — | — | — |
  | `features/mail/components/mail-tag/` | 5 | 1 | — | — | — |
  | `features/mail/components/mail-folder-item/` | 6 | — | — | — | — |
  | **Total** | **71** | **3** | **0** | **0** | **4** |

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
5. **Le garde-fou** : cette task ajoute un test dans `libs/mss` (sur le modèle de `design-tokens.spec.ts`) qui refuse
   `<button`, `<input` et `<select` natifs dans les gabarits de `libs/mss/src` (`.html` et gabarits en ligne des
   `.ts`). Les fichiers des autres lots sont dans une **liste d'attente nommée**, avec leur compte, que chaque lot vide ;
   les exceptions de la règle 4 y sont dans une liste à part, avec leur raison. Un fichier nouveau n'entre dans aucune
   des deux. Une entrée `composant-natif` est créée dans `conventions/angular.md`, qui cite le test.
6. **Hors périmètre** : couleurs, tailles et mesures (séries précédentes), libellés, et les fichiers des autres lots.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Test « composants natifs » ajouté dans `libs/mss`, vu rouge sur un fichier du lot avant migration ; liste
      d'attente nommée des fichiers des autres lots ; entrée `composant-natif` créée dans `conventions/angular.md`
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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Liste** : boutons de la ligne (lu, important, supprimer…), mode sélection, pagination, filtres.
2. **Dossiers** : création, renommage, suppression d'un dossier ; **étiquettes**.
3. **Bandeaux** et sélecteur de boîte.
4. Au clavier (Tab, Entrée, Espace), chaque bouton et champ du lot s'atteint et s'active comme avant ; son focus est visible.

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

> client-angular  basculé : feat/hpf-task-565-mesures-de-la-charte-lot-4-fiche-patient (task-565 en done-) → feature/nova-mss-weda-integration @55cefc86
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Journal de mesure conservé et synchronisation réalisée par lane.sh claim.

- `client-angular` (pushed, TFS) : feat/hpf-task-568-composants-de-la-charte-lot-1-liste-et — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-568 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 02 s | — | — | — | — |
| /develop | ok | 7 min 16 s | 12 (5 min 12 s) | 25 (1 h 31 min) | — | client-angular 12B/23T, client-mobile 0B/2T, Reprise après arbitrage, quatre contrôles IA verts avec la PR #424 |
| /review-code | ok | 6 min 27 s | — | — | — | APPROVED, 6 suggestions |
| /lint-angular | ok | 7 min 29 s | 1 (28 s) | 1 (2 min 38 s) | — | 1 itération(s), client-angular 1B/1T, 0 erreur, aucun avertissement sur les lignes ajoutées |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 43 s | — | — | — | e2e ×2 (2 min 19 s), Socle + 0 scénarios créés, parité verte sur la branche de la PR #424 à 301ef3ae |
| /review | ok | 2 min 49 s | 2 (40 s) | 1 (1 min 41 s) | — | client-angular 2B/1T, APPROVED, 8 critères vérifiés, PR #12715 en attente de recette humaine |
| /tech-writer | ok | 36 s | — | — | — | E029, 22 tâches liées, 0 règle modifiée, task-driven |
| **Total cycle** | | **29 min 26 s** | **15 (6 min 21 s)** | **27 (1 h 35 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×19 (6 min 51 s)

## Develop log

- Serena : indisponible (MCP absent), repli git grep.
- frontend-design : appliqué (liste, dossiers, étiquettes, bandeaux et ossature).
- Conserver les lignes denses et le point de tabulation de la liste. Reporter les noms sur les contrôles qui reçoivent le focus.
- Donner la priorité au nouveau message et aux confirmations avec ds-button. Utiliser ds-button-icon pour les gestes de ligne et ds-input pour la saisie.
- Garder les jetons de disposition Weda et confier les états interactifs aux composants.
- Écart au décompte du 19 décembre sur 55cefc86. La liste de dossiers contient 7 boutons natifs au lieu de 8. Sur les 70 boutons natifs du lot, 69 passent à Weda, ainsi que deux saisies et une case. Les trois menus passent à ds-dropdown-menu. Seule la ligne de boîte conserve son bouton multiligne, dont le motif de refus doit rester lisible malgré la hauteur maximale des boutons Weda. La bannière des envois en attente employait déjà ds-button.
- Le composant ds-button-icon est importé depuis le point d’entrée de l’atome Weda, absent de l’export global. Les attributs accessibles suivent le bouton ou le champ intérieur. Les menus CDK conservent le trajet depuis leur déclencheur.
- Preuve rouge du garde-fou avant migration dans 13 gabarits, dont mail-list, mail-header et mail-tag. La liste d’attente distingue les fichiers des lots suivants de l’exception motivée.
- Tests des actions sur contrôles intérieurs avant migration, 33 échecs. Mutation de la lecture des gabarits par mail-button-names.spec.ts, événements de clic et de menu débranchés, 12 gabarits rouges et 72 liaisons signalées, puis retrait de la mutation. Le test de tabulation a aussi détecté le tabindex 0 imposé par la case Weda.
- Noms vérifiés par les tests de gabarits et de composants et les parcours clavier. Liste et lignes — Rechercher, Mode sélection, Sélectionner le message, Page précédente et Page suivante, Marquer lu ou non lu, Marquer important ou Retirer le drapeau, Supprimer, Ouvrir en conversation, Marquer traité ou Remettre à traiter, À traiter, Pour moi, retrait des deux filtres et Déplacer vers le dossier choisi.
- Dossiers et étiquettes — Actualiser les dossiers, Nouveau dossier, Nom du dossier, Créer le dossier, Annuler la création, Options du dossier, Réduire ou Développer, chaque libellé de menu, Ajouter une étiquette, Nom du tag..., Annuler l’ajout, nom du choix ou de la création et Retirer l’étiquette suivie du nom.
- Ossature et bandeaux — adresse courante comme nom du sélecteur, Réduire / Agrandir, Fermer l’avis, Synchro à la demande et Arrêter la synchronisation. Les commandes à texte conservent leur texte visible.
- Dépôt applicatif touché — client-angular seul. Aucun contrat, DTO ni paquet publié. Aucun changement de catalogue ou de parcours attendu.
- Build weda2 et suite npm test verts sur 13 projets, dont 2 827 tests de mss-lib dans 229 fichiers. TypeScript e2e sans erreur. ESLint sur les fichiers modifiés, nx lint mss-e2e et nx run mss-lib:stylelint sans erreur. Stylelint relève 25 avertissements dont quatre nouvelles déclarations multiples sur une ligne à reformater. Aucun lint de chaîne à ce stade.
- Banc Angular de /develop monté avec node e2e/mss-e2e/run.mjs --serve-only, puis npx playwright test --grep, sans retry. 53 scénarios distincts, bilan du dernier passage de chacun après corrections et remontage.
- Verts (51) — E2E-ASSIGN-001, E2E-ASSIGN-003, E2E-BIO-001, E2E-BIO-002, E2E-BIO-007, E2E-BIO-008, E2E-CONV-002, E2E-CONV-003, E2E-CONV-004, E2E-DASH-002, E2E-DETAIL-002, E2E-DETAIL-004, E2E-FOLDER-001, E2E-FOLDER-002, E2E-FOLDER-003, E2E-FOLDER-004, E2E-FOLDER-005, E2E-FOLDER-006, E2E-FOLDER-007, E2E-FOLDER-008, E2E-INBOX-001, E2E-INBOX-002, E2E-MAIL-001, E2E-MAIL-002, E2E-MAIL-006, E2E-MAILBOX-001, E2E-MAILBOX-002, E2E-MAILBOX-003, E2E-MAILBOX-004, E2E-MAILBOX-005, E2E-MAILBOX-006, E2E-MAILBOX-007, E2E-MAILBOX-008, E2E-RING-001, E2E-RING-005, E2E-RING-006, E2E-SEARCH-009, E2E-SEARCH-010, E2E-SEARCH-012, E2E-SEARCH-015, E2E-SHARED-002, E2E-TAG-001, E2E-TAG-002, E2E-TAG-003, E2E-TAG-004, E2E-TRIAGE-001, E2E-TRIAGE-002, E2E-TRIAGE-006, E2E-TRIAGE-007, E2E-TRIAGE-008, E2E-WEDA-001.
- E2E-INBOX-002 vérifie le clavier après correction de la case. E2E-MAILBOX-008 reproduisait un décalage de 72 px dû au repère du panneau CDK, corrigé et rejoué au vert. E2E-DETAIL-004 mesurait un déplacement de 6,78 px à la saisie, corrigé en réservant la hauteur du champ. E2E-INBOX-001, E2E-DETAIL-004 et E2E-CONV-002 verts sur le second montage.
- Rouges sur deux montages indépendants — E2E-AI-001 et E2E-AI-002 dans live-ai.e2e.ts. La sélection des lignes, l’ouverture du panneau et le résumé aboutissent. La première réponse du fournisseur scripté porte le numéro 2 au lieu de 1. Les assertions sont inchangées. Le contexte est compté comme une question côté banc api-mail. Voir questions/task-568.md.
- Arrêt /develop, étape 5b, règles 6 et 7. Le correctif nécessaire est hors du dépôt autorisé. Branche distante au point de départ 55cefc86, 57 fichiers applicatifs locaux, aucun commit applicatif. Passe qualité, marqueur vert, revue, lint de chaîne, socle /e2e, PR et documentation non exécutés. Recette visuelle différée à la validation humaine.
- Démontage des deux bancs de /develop par STOP. Les deux lanceurs ont signalé un arrêt forcé après trois minutes. Ports 5052, 8100, 4200, 3993, 3465 et 3143 libres, aucun conteneur e2e-dovecot ou e2e-greenmail résiduel. Signalements STOP vides retirés.

### Retour à l’étape 5b après décision humaine du 20 décembre

- Couloir forge-3, tâche seule en cours sur la VM. Tools/repos/pull.sh a préservé les 57 fichiers Angular de la précédente exécution sur la branche de task-568. Aucun changement étranger au lot, confirmation par comparaison avec la liste ESLint du premier passage.
- Banc partagé sur la branche api-mail de la [PR #424](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424), fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les à 301ef3ae, non fusionnée. Seuls le faux fournisseur et ses tests diffèrent de develop. Aucun commit ni push sur api-mail.
- E2E-AI-001 et E2E-AI-002 v1 rejoués avant la reprise des travaux, sur mobile et Angular. Montage partagé --serve-only, Playwright --grep 'E2E-AI-00[12]' --retries=0. Deux réussites par client au premier essai, aucune attente modifiée. Rapports locaux /tmp/568r-ai-a.json et /tmp/568r-ai-m.json. Le lanceur a signalé le port 4200 occupé à l’arrêt. Les six ports étaient libres après démontage des deux clients, sans conteneur résiduel.
- Total ciblé Angular de /develop, 53 scénarios verts. Les 51 parcours déjà verts sont repris du passage précédent sur develop, les deux parcours IA ont été exécutés à nouveau sur 301ef3ae. Les versions et le catalogue sont inchangés.
- Seul client-angular est modifié. Aucun contrat, DTO ni paquet publié. Commit 1e10089b après preuve du build et des tests du premier passage et levée des deux échecs ciblés.
- Passe qualité §Q sur le diff Angular, lecture directe des axes de /simplify (commande native absente dans Codex). Les directives communes évitent de recopier la gestion du clavier et des noms. Reformatage limité aux quatre règles SCSS qui introduisaient des avertissements, commit 35dd56b0. Vérifications mécaniques sur 57 fichiers sans écart. Le volume vient des gabarits, styles, imports et tests associés aux composants du lot.
- Validation finale de /develop sur le code poussé. ESLint ciblé sans erreur, 14 avertissements et 41 fichiers ignorés par la configuration. Stylelint sans erreur, 21 avertissements au lieu de 25. Build weda2 réussi et npm test vert sur les 13 projets, dont 2 827 tests de mss-lib. Neuf cibles de tests réutilisées par Nx. Marqueur vert client-angular posé. Deux commits poussés sur la branche de task-568, 1e10089b et 35dd56b0.
- DOD vérifiable à ce stade, 7 points sur 7. Le socle attend la revue du code. Recette visuelle et validation humaine après ouverture de la PR.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `35dd56b0d3f037a723c84b88cb247e0c73dc2083`. Relecteur indépendant reviewer, 57 fichiers, zéro bloquant, aucun arbitrage. Serena : utilisé (9 recherches), complété par recherche dans les gabarits HTML.
- Garde-fou, actions, désactivation, clavier et sélecteurs validés. Aucun appelant oublié des anciens gestes de menu. Aucune modification des habilitations, des accès aux boîtes ou des traces.
- Règle 1b sans objet pour les endpoints, aucun comportement serveur touché. Les preuves UI couvrent les 53 scénarios ciblés, dont E2E-MAILBOX-008 et E2E-DETAIL-004 vus rouges avant correction. Catalogue inchangé, aucun nouveau parcours.
- Suggestions non bloquantes à suivre — préciser les rôles des options dans les menus dossiers et déplacement, surveiller le coût de ngAfterViewChecked, la compatibilité de _IdGenerator avec les prochaines versions CDK, les espaces dans les identifiants dérivés de chemins ou de codes, le nom sur l’hôte générique de ds-input et la dépendance au conteneur CDK pour l’alignement de la carte.
- Contrats vérifiés par contract_impact.py check. Lectures tolérantes signalées sans effet.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 2 (revue finale) — APPROVED

- Build + tests : vert de /develop réutilisé (35dd56b0). Aucun diff depuis la revue indépendante. Les huit critères objectifs sont vérifiés. La comparaison visuelle des écrans et la recette clavier restent à l’humain.
- Aucun endpoint modifié. Deux fichiers de scénarios Angular adaptés aux contrôles. Catalogue inchangé, socle des deux clients et parité verts sur la branche de la PR api-mail #424.
- /sonar hors périmètre, seul client-angular change. Aucun arbitrage ouvert. Les six suggestions du premier passage sont reprises dans la PR.
- Synchronisation de la branche de travail avec feature/nova-mss-weda-integration à 45aede97, sans conflit. Diff des 57 fichiers identique octet pour octet après synchronisation à 59293a53. Build et suite Angular validés sur ce dernier commit, 13 projets verts dont 9 en cache.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Lint log

- Mode A, nx affected, base origin/feature/nova-mss-weda-integration. Périmètre tag:scope:mss, projets mss, mss-lib et mss-e2e. Build et tests sur tout le périmètre affecté comme au stage 2 de la CI. Seuls la base et le périmètre du lint diffèrent de la CI.
- Nx a réussi les quatre cibles sans produire le rapport JSON commun. Repli documenté de task-367, nx run-many sur les trois projets et ESLint JSON sur les 57 fichiers du diff. Correcteur limité aux fichiers du lot, aucun changement.
- Avant et après, 0 erreur et 109 avertissements sur les trois projets, dont 17 corrigibles hors lot. Sur le diff, 14 avertissements préexistants, 41 fichiers ignorés, aucun avertissement sur les lignes ajoutées et aucune correction automatique possible.
- Itérations 1/5. Deux builds réussis dont un en cache. Tests avec couverture sans cache sur quatre projets, 5 519 tests JUnit sans échec, erreur ni omission. Second lint Nx des trois projets depuis le cache.

| Itération | Erreurs avant | Erreurs après | Build | Tests |
|---|---|---|---|---|
| 1 | 0 | 0 | ✓ | ✓ |

## Lint mobile log

- skipped — no mobile change

## E2E log

Hors socle, E2E-COMPOSE-002 reste en quarantaine depuis 72 jours. Task-350 archivée, retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile | Nouveau backend de test, mobile cf4ec4d8 | Verte, jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 18 s |
| Angular | client-angular modifié, 35dd56b0 | Verte, jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 16 s |

- Mobile, montage 82,90 s, application 0,08 s, suite 37,94 s, parité 0,77 s, attente Angular 14,52 s et démontage partagé 1,67 s.
- Angular, montage partagé disponible en 84,10 s, application 0,14 s, suite 51,17 s, parité 0,62 s. Démontage commun complet, ports libres et aucun conteneur résiduel.
- Backend et catalogue api-mail sur la branche fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les de la [PR #424](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424) à 301ef3ae, hors develop. La PR a été intégrée sur le serveur après les contrôles IA ciblés. Le banc a gardé le commit demandé.
- Aucun scénario ajouté ni versionné. Aucune divergence ouverte ni quarantaine dans le socle. Aucun parcours touché sans modification de spec e2e.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12715 (awaiting-human-merge)

## Merged

- **Date** : 2026-12-20, par `/merge task-568 --i-tested` (HAG : recette attestée par l'humain)
- **client-angular** : PR 12715 complétée (squash) dans `feature/nova-mss-weda-integration` → `1b790ec2` ; branche source `feat/hpf-task-568-composants-de-la-charte-lot-1-liste-et` supprimée sur TFS par `pr.sh complete` (aucune branche locale sur le poste : task codée sur forge-3)
- **Prérequis banc** : le faux fournisseur IA corrigé par task-581 (PR api-mail #424) est mergé depuis le 2026-12-20 17:30 UTC ; `develop` d'api-mail porte donc le banc sur lequel l'e2e de cette task a été joué (`questions/task-568.md`)
- **Nuit e2e** : nuit du 2026-12-20 verte (`nightly.py merge-check`)
- **CI develop** : sans objet (aucun dépôt GitHub dans la task)
- **Staging** : aucune (task lancée par `/pilote`, pas de run `/forge`)
