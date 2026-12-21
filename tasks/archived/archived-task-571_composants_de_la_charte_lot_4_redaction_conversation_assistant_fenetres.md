# todo-task-571.md — Composants de la charte, lot 4 : rédaction, conversation, assistant et fenêtres

**Repos**: client-angular
**Reprises**: 3
**Synchronisations**: 1
**Couloir**: forge-3
**Dependencies**: task-563 (mergée : mesures), task-568 (mergée : garde-fou)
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
  | `features/mail/components/mail-compose/` | 15 | 5 | — | — | 11 |
  | `ui/html-editor/` | 17 | — | — | 1 | — |
  | `features/mail/components/mail-conversation/` | 6 | 1 | — | 1 | 6 |
  | `features/mail/components/ai-chat-panel/` | 4 | — | — | 1 | — |
  | `features/mail/components/duplicate-cleanup-dialog/` | 4 | 1 | — | — | — |
  | `features/mail/components/patient-attachment-dialog/` | 12 | 2 | — | — | — |
  | `features/mail/components/manual-attachment-panel/` | 8 | — | — | — | — |
  | `features/mail/components/mail-assignee-picker/` | — | — | 1 | — | — |
  | `features/mail/components/weda-import/` | 1 | — | — | 1 | 3 |
  | **Total** | **67** | **9** | **1** | **4** | **20** |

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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Rédaction** : destinataires, pièces jointes, envoi, barre de l'éditeur (aussi dans Signatures et Modèles).
2. **Conversation** et **assistant**.
3. **Fenêtres** : doublons, pièce jointe au patient, pièce jointe manuelle, choix d'un destinataire interne.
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

> **Pré-flight**
> api-mail        basculé : fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les (task-581 en archived-) → develop @56088339
> client-angular  basculé : feat/hpf-task-568-composants-de-la-charte-lot-1-liste-et (task-568 en done-) → feature/nova-mss-weda-integration @1b790ec2

- `client-angular` (pushed, TFS) : feat/hpf-task-571-composants-de-la-charte-lot-4-redaction — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-571 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 19 s | — | — | — | — |
| /develop | ok | 4 min 32 s | 11 (3 min 40 s) | 43 (1 h 42 min) | — | client-angular 11B/43T, Synchronisation 1, client-angular b2464733, 13 cibles vertes |
| /review-code | ok | 1 min 39 s | — | — | — | Synchronisation 1 approuvée, S1 résolu |
| /lint-angular | ok | 6 min 55 s | 3 (1 min 19 s) | 3 (8 min 12 s) | — | 1 itération(s), client-angular 3B/3T, Synchronisation 1, 0 erreur, 5 609 tests réussis |
| /lint-mobile | skipped | 0.3 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 32 s | — | — | — | e2e ×7 (10 min 58 s), Socle rejoué sur les deux clients, 3 réussites, parité verte |
| /review | ok | 1 min 10 s | — | — | — | PR Azure #12721 mise à jour après synchronisation, en attente de recette humaine |
| /tech-writer | ok | 40 s | — | — | — | E029 actualisée, 22 tâches liées, 0 règle modifiée, modèle task-driven |
| /merge | ok | 1 min 15 s | — | — | — | Angular PR 12721 squash 3db75cc9, arbre identique au commit valide |
| **Total cycle** | | **21 min 06 s** | **14 (4 min 59 s)** | **46 (1 h 50 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×30 (10 min 39 s)

## Develop log

- Serena : indisponible (connecteur absent), repli git grep.
- frontend-design : appliqué (rédaction, éditeur, conversation, assistant, rattachement, doublons, attribution et import).
- Conserver les groupes de commandes et l’ordre de tabulation. Utiliser les boutons Weda compacts et porter les noms accessibles sur le contrôle intérieur.
- Garder les zones de texte et le choix de fichiers. Utiliser les champs et la liste Weda pour la saisie et l’attribution.
- Préserver les jetons d’espacement et les positions des actions de conversation. Distinguer l’action principale des actions secondaires.
- Seul client-angular change. Aucun DTO, contrat ou paquet publié. Les 49 fichiers couvrent 11 gabarits avec leur composant et leurs styles, les tests du lot, les sélecteurs Playwright et la directive commune de task-568.
- Les 11 gabarits sortent de la liste d’attente. Deux champs de fichiers restent natifs, car ds-input ne propose pas ce type. La carte de pièce jointe conserve son bouton multiligne, qui ne tient pas dans la hauteur fixe du bouton Weda. Les zones de texte restent natives. Pour les commandes de liste numérotée, citation, lien, annulation et rétablissement, ds-button accueille le SVG existant, absent du catalogue de ds-button-icon.
- Preuve rouge avant migration sur 79 tests sur 356. Après branchement, 369 tests verts sur 19 fichiers. En copie isolée, débrancher les clics, les cases, l’attribution et la soumission rend 79 tests rouges dans 11 fichiers. Enlever les liaisons des menus, du clavier, de l’objet et des confirmations en rend 15 rouges dans 5 fichiers. Après restauration, 369/369 verts. Les tests exercent les boutons intérieurs, les états désactivés et les touches Entrée, Espace et Fin.
- Inspection temporaire pendant 367 tests de composants sur la copie finale. Les 63 contrôles observés ont une source de nom et les aria-label des hôtes sont transmis à l’élément qui prend le focus. Les cases conservent leur texte. Noms vérifiés par zone, sans valeurs métier.
  - Rédaction — Plein écran, Quitter le plein écran, Fermer et abandonner le brouillon, Envoyer et variantes de mise de côté et d’envoi en cours, ×, Ajouter un destinataire..., Cc..., Cci..., Objet du message..., Joindre, Modèle, Signature, Corriger l’orthographe IA, Fermer ce message, Abandonner, Ignorer, Fermer, Inclure le message d’origine, Remettre la citation.
  - Éditeur — Gras, Italique, Souligné, Barré, Liste à puces, Liste numérotée, Citation, Aligner à gauche, Centrer, Aligner à droite, Ligne horizontale, Insérer un lien, Insérer une image, Annuler, Rétablir, Code source HTML, Appliquer.
  - Conversation — Messages précédents, compteur de nouveaux messages, Afficher ou Masquer le texte cité et la signature, Lire le message complet, Retirer suivi du nom du fichier, Inclure le message d’origine. Assistant — Fermer l’assistant, Envoyer le message, Confirmer, Annuler.
  - Attribution — À traiter par. Doublons — Fermer, Supprimer cet email et motif d’interdiction sur le message courant, J’ai compris — supprimer définitivement, Supprimer tous les doublons avec variantes selon la présence de l’original.
  - Rattachement et import — Fermer, Retour, Confirmer le rattachement, Réessayer, Rattacher, Nom du patient, Rechercher, Choisir, Ignorer, Changer de patient, Détacher, Annuler, Confirmer le détachement, Importer dans le dossier patient.
- Banc Angular avec serveur weda2 et backend E2E, profil de test. Playwright ciblé, 44/44 verts au premier essai, dont E2E-COMPOSE-002 en quarantaine.
  - E2E-PATIENT-002, E2E-PATIENT-005, E2E-DETAIL-001, E2E-DETAIL-003, E2E-DETAIL-004, E2E-COMPOSE-007.
  - E2E-COMPOSE-001, E2E-DRAFT-001, E2E-DRAFT-002, E2E-COMPOSE-003, E2E-ERROR-001, E2E-COMPOSE-005.
  - E2E-DRAFT-003, E2E-DRAFT-004, E2E-COMPOSE-004, E2E-RECEIPT-001, E2E-SIGNATURE-001, E2E-WEDA-001.
  - E2E-WEDA-002, E2E-WEDA-003, E2E-SHARED-002, E2E-DETAIL-006, E2E-TRIAGE-007, E2E-CONV-001.
  - E2E-SHARED-004, E2E-CONV-002, E2E-CONV-003, E2E-CONV-004, E2E-ASSIGN-001, E2E-RING-003.
  - E2E-RING-005, E2E-RING-006, E2E-SETTINGS-006, E2E-DASH-002, E2E-WEDA-004, E2E-FOLDER-007.
  - E2E-QUOTE-001, E2E-QUOTE-002, E2E-QUOTE-003, E2E-CONV-005, E2E-CONV-006, E2E-AI-001.
  - E2E-COMPOSE-002, E2E-AI-002.
- Après les derniers ajustements visuels et d’imports, quatre des six parcours rejoués sur le même banc passent. E2E-PATIENT-002 et E2E-WEDA-002 échouent sur les préconditions de liste vide et d’ouverture du message. Banc neuf, sans changement de code, 6/6 verts au premier essai sur E2E-PATIENT-002, E2E-COMPOSE-001, E2E-WEDA-002, E2E-CONV-001, E2E-ASSIGN-001, E2E-AI-001. Le banc de développement est distinct du socle obligatoire.
- Commit client-angular 67f11985, feat(mss) adopter les contrôles Weda pour la rédaction, les conversations et les fenêtres. Branche poussée et identique au distant. Aucun changement de manifeste.
- Build weda2 vert, npm test vert sur les 13 projets, dont 9 en cache. Compilation TypeScript des specs E2E et Stylelint mss-lib verts. ESLint sur les 49 fichiers, 0 erreur, 15 avertissements et 35 fichiers ignorés. Contrôle facultatif tsc isolé de tsconfig.spec.json non vert, 257 diagnostics de même répartition par code et fichier que sur la base.
- Passe qualité §Q en lecture directe des quatre axes de /simplify, commande native absente dans Codex. Pas de simplification supplémentaire. Réutilisation de la directive commune pour protéger le focus et du composant Weda pour la liste, options calculées à la demande et présentation limitée aux gabarits. Aucun écart sur les minuteries, clés de messages, recherches de dossiers et fins de ligne.
- Marqueur vert client-angular posé pour 67f11985. Sept critères sur huit vérifiés à cette étape. Socle à jouer après approbation et lint. Comparaison visuelle et vérification manuelle du parcours clavier à la recette humaine.
- Sur les deux arrêts par STOP, le backend a rendu 0. Le parent synchrone a attendu trois minutes sur un processus terminé (état Z), puis annoncé un arrêt forcé. Ports et conteneurs vérifiés libres après les bancs. Suite de la chaîne avec /review task-571 --code.

### Reprise 1 après /review

- B1 corrigé dans client-angular, 4f5b5c5b, fix(mss) conserver l’avertissement de mise de côté sans carte. Le bouton Weda garde les états de la charte. Seule la mise de côté adapte les jetons d’avertissement, la largeur et la hauteur au libellé long.
- Test « distingue la mise de côté uniquement sans carte » rouge dans le cas hors ligne avant correction, puis 43/43 tests verts du composant. Vérification Playwright temporaire sur weda2 avec simulation du signal de session sans carte. À 1440 et 1024 px, avant correction, bouton de 377 et 280 px, fond identique à l’envoi normal. Après correction, 132 × 76 px, fond d’avertissement, libellé contenu et 12 px avant les champs sur les deux fenêtres. Banc démonté, même délai d’attente sur le processus terminé, aucun résidu.
- Serena : indisponible dans Codex, repli git grep. Adaptation limitée à la classe de l’envoi hors ligne, aucun autre appelant, pas de changement de logique. Passe qualité §Q en lecture directe, pas de simplification supplémentaire. Contrôles mécaniques, TypeScript E2E, Stylelint, ESLint (0 erreur, 15 avertissements, 35 fichiers ignorés), build weda2 et suite complète sur 13 projets verts, dont 9 en cache. Branche poussée et marqueur vert renouvelé.

### Reprise 2 après /review

- B1 clavier, liste fermée. Cinq tests rouges avant correction. Les flèches et Fin appliquent une fois le choix sans ouvrir la liste, Début retrouve l’invite sans émettre d’attribution et la liste ouverte conserve le clavier Weda. La valeur affichée reste celle du serveur.
- B2 clavier, Espace maintenu sur l’acquittement des doublons. Le test basculait à nouveau dès le deuxième événement. Seules les répétitions d’Espace sur la case sont filtrées avant la bascule Weda. Les 14 tests des deux composants passent après les six échecs initiaux.
- Serena : indisponible dans Codex, repli git grep. Vérification du détail, de l’attribution groupée et du dialogue de doublons. Abonnements locaux arrêtés à la destruction. Pas de changement de contrat, d’accès, ni de méthode d’envoi. Banc Angular remonté, E2E-DETAIL-004, E2E-ASSIGN-001, E2E-RING-003 et E2E-DASH-002 verts dès le premier essai. Démontage contrôlé.
- Commit client-angular 45e119ab, fix(mss) conserver les gestes clavier pour l’attribution et les doublons. Contrôles mécaniques des 49 fichiers et passe qualité §Q en lecture directe, sans autre simplification. TypeScript E2E, Stylelint, ESLint (0 erreur, 15 avertissements, 35 fichiers ignorés), build weda2 et suite complète sur 13 projets verts, dont 9 en cache. Branche poussée et marqueur vert renouvelé.
- Amélioration continue — preuves de non-régression dans les tests des deux composants, compteurs composant-natif et jsdoc/require-jsdoc actualisés dans conventions/angular.md. La consigne sur la liste fermée et l’appui maintenu est arrivée après le premier commit du lot.

### Reprise 3 après /review

- B3 typage, client-angular ffe0549a, test(mss) vérifier la case de doublons par son état accessible. TypeScript a confirmé TS2445 à la ligne 51 et 258 diagnostics au total. Après lecture de aria-checked sur la case rendue, le test conserve aussi l’assertion du bouton. Les 14 tests passent, le contrôle facultatif de tsconfig.spec.json retrouve exactement la répartition des 257 diagnostics de la base par code et fichier.
- Aucun changement applicatif. Vérifications mécaniques et passe qualité §Q en lecture directe sans simplification supplémentaire. ESLint sur les 49 fichiers sans erreur, build weda2 en cache, npm test vert sur les 13 projets, branche poussée et marqueur vert renouvelé. Serena : indisponible dans Codex, repli git grep.

### Synchronisation 1

- client-angular
  - tête avant fusion : `ffe0549ac0800d905bc32c4536fcea758a673105`
  - base avant fusion : `1b790ec21b66fb12e928434bc6797970361a5fca`
  - fusion : `b2464733847e4a6a41b89ef5958d6fad020a1ef9` avec `origin/feature/nova-mss-weda-integration` à `40d21121`.
- Deux blocs dans `front/libs/mss/src/native-controls.spec.ts`. Les retraits des quatre lots sont conservés. Comparaison exacte des deux parents, huit fichiers encore en attente (55 contrôles), cinq exceptions motivées (six contrôles). Aucun seuil relevé, aucun autre ajustement, aucune reprise supplémentaire.
- Vitest lancé de front a sélectionné zéro test. Depuis `front/libs/mss`, `../../node_modules/.bin/vitest run src/native-controls.spec.ts` a exécuté les deux tests avec succès en 27,942 s, démarrage inclus. Toujours vérifier le nombre de tests car `passWithNoTests` autorise une sélection vide.
- Build weda2 vert en 38,981 s et suite complète npm test verte en 110,399 s (13 cibles dont neuf en cache). Contrôle avant push vert en 3,607 s, build en cache. Branche poussée et marqueur vert vérifié.
- Le pré-flight de la forge a ramené api-mail de la branche propre et publiée de task-582 terminée à develop @56088339 pour le banc. Il a protégé la branche Angular de task-571 en cours. Aucun changement de catalogue.
- Serena : indisponible dans Codex, repli git grep. frontend-design : sans objet pour la résolution du test. Pas de passe qualité en mode synchronisation.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur indépendant reviewer (Opus 5.5) sur le diff client-angular jusqu’à 67f11985. Serena : indisponible (appel refusé dans cette session), repli Grep.
- ✅ Saisie et outils de rédaction, éditeur, assistant, conversation, rattachement, doublons, import, liste d’attribution et directive. Sélecteurs de tests adaptés, exceptions motivées. Aucun problème de sécurité, d’architecture ou de performance relevé.
- Règles 1b et 14 sans objet côté serveur. Aucun endpoint, accès aux boîtes ou parcours modifié. Pas de version de catalogue à ajouter. Preuves rouges de 79 puis 15 tests après débranchement.
- ⚠️ Vérifier à la recette l’attribution groupée via bulk-assignee-select (mail-list.component.html:387), hors des fichiers de ce lot. Indentation sans effet dans patient-attachment-dialog.component.spec.ts:237.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- ❌ B1 — mail-compose.component.html:47-64 et mail-compose.component.scss:186. Préserver la distinction de l’envoi sans carte et contenir le libellé long sans déborder sur les destinataires. Ajouter un test de l’état du bouton rendu, vérifier la mise en page sur le banc.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at `4f5b5c5b594f9733d771d67168281b0ff1568b93`. Relecteur indépendant reviewer (Opus 5.5). B1 corrigé sans récidive. Le relecteur a vérifié les fichiers puis le diff transmis directement après un refus de Bash. La forge a confirmé par git les trois fichiers de rédaction attendus, l’arbre propre et le marqueur vert.
- Serena : utilisé (1 recherche sur les appelants de offline, confirmée au complément de lecture), complété par Grep sur les classes et jetons. Aucun autre appelant affecté. État sans carte vérifié par test rouge puis vert et mesures dans le navigateur.
- ✅ Aucun bloquant ni arbitrage humain. Vérifier en recette le survol, le contraste de l’indicateur de progression et la distinction sans carte quand le bouton est désactivé, à 1024 et 1440 px.
- Règles 1b et 14 sans objet côté serveur. Aucun nouveau parcours ni version de catalogue. Qualité, /sonar skipped — api-mail non touché.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 3 (validation finale) — CHANGES REQUESTED

- Relecteur indépendant reviewer (Opus 5.5). Build + tests : vert de /develop réutilisé (4f5b5c5b). Socle et parité verts, aucun diff après approbation. Vérification du critère clavier à la suite de la mise à jour de la consigne composant-natif par task-572 reçue après la première implémentation.
- Serena : utilisé (1 recherche, mail-detail et mail-list). Après refus de Bash chez le relecteur, la forge a vérifié par git show le select natif et la case native sur la base. Aucun nouvel endpoint ou parcours, aucune modification de trace ou de contrat. B1 du premier passage reste corrigé. Les deux constats suivants sont nouveaux.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- ❌ B1 clavier — mail-assignee-picker.component.html:1. Rétablir Flèche bas puis Tab, Flèche haut, Début et Fin sur la liste fermée. Prouver les émissions et non-émissions, préserver la navigation ouverte.
- ❌ B2 clavier — duplicate-cleanup-dialog.component.html:125. Éviter les bascules répétées sous Espace maintenu. Prouver une seule bascule avec plusieurs keydown.

#### Arbitrage humain

Aucun.

### Passage 4 (revue anticipée) — CHANGES REQUESTED

- Relecteur indépendant reviewer (Opus 5.5) sur le diff de reprise transmis et les fichiers complets. Avis APPROVED sur les deux corrections clavier. Serena : utilisé (2 recherches sur le sélecteur et onChange), complété par Grep. B1 et B2 corrigés. Aucun changement de contrat, d’accès ou de parcours.
- La forge retient comme bloquant le défaut de typage classé en suggestion par le relecteur. L’accès direct au membre protected à la ligne 51 de la spec est nouveau et hors de la classe. La suite Vitest ne le compile pas avec le contrôle des types. La vérification TypeScript de référence ne signalait rien sur ce fichier.
- ⚠️ Vérifier à la recette la navigation par lettre et Page précédente ou suivante dans la liste Weda. La navigation ouverte est vérifiée par Espace, Fin puis Entrée.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- ❌ B3 typage — duplicate-cleanup-dialog.component.spec.ts:51. Remplacer la lecture directe de acknowledged par la vérification de l’état accessible rendu, en conservant la preuve sur le bouton de suppression groupée. Contrôler le diagnostic TS2445 avant et après.

#### Arbitrage humain

Aucun.

### Passage 5 (revue anticipée) — APPROVED

- client-angular approved at `ffe0549ac0800d905bc32c4536fcea758a673105`. Relecteur indépendant reviewer (Opus 5.5) sur le diff de reprise et les fichiers associés. Serena : utilisé (1 recherche sur acknowledged), complété par Grep sur ds-checkbox.
- ✅ B3 corrigé, B1 et B2 clavier et envoi sans carte toujours conformes. Aucune récidive ni nouveau constat. La spec vérifie l’état exposé et la disponibilité de l’action. Aucun arbitrage ouvert. Règle 1b sans objet, aucune modification de contrat, de parcours ni de catalogue. /sonar skipped — api-mail non touché.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 6 (validation finale) — APPROVED

- client-angular, build + tests : vert de /develop réutilisé (ffe0549a). Huit critères vérifiés. Le socle et la parité sont verts, aucun scénario créé ni versionné. La comparaison visuelle et la recette manuelle du clavier restent à l’humain.
- Relecteur indépendant reviewer (Opus 5.5). Serena : utilisé (2 recherches), complété par Grep. L’accès Bash du relecteur était limité. La forge a confirmé par git l’absence de diff depuis ffe0549a, l’absence de fichiers non suivis, la branche poussée à jour et l’intégration à 1b790ec2.
- ✅ Aucun bloquant, aucune récidive, aucun arbitrage. Aucun changement de contrat, d’accès ou d’endpoint. Règle 1b sans objet. /sonar skipped — api-mail non touché.
- Amélioration continue — tests des gestes clavier et de l’avertissement hors ligne. Origines et occurrences consignées dans conventions/angular.md. Hors socle, E2E-COMPOSE-002 demeure en quarantaine au-delà de 14 jours, retrait réservé à l’humain.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 7 (synchronisation avec feature/nova-mss-weda-integration, constatée par `/merge` du 2026-12-21) — CHANGES REQUESTED

L’humain demande la synchronisation sur la tâche 571 après le refus de la PR Azure 12721.
Dans client-angular, la fusion simulée de `ffe0549a` avec `40d21121` confirme deux blocs en conflit dans
`front/libs/mss/src/native-controls.spec.ts`. Seul ce test est en conflit. Depuis la divergence, la branche
d’intégration a reçu la recherche (task-569, `71953529`), le détail du message et la biologie (task-570,
`c77cbb36`), la fiche patient, la biologie et le tableau de bord (task-572, `40d21121`).

#### À corriger par la reprise

- S1 — Synchroniser client-angular avec `origin/feature/nova-mss-weda-integration`. Conserver les retraits
  de la liste d’attente des trois lots intégrés et du lot 571 (rédaction, conversation, assistant, fenêtres
  et éditeur). Garder les exceptions motivées des deux côtés, dont les dates de recherche et la carte
  de pièce jointe. Vérifier les comptes sur les gabarits fusionnés sans relever les seuils.
  Rejouer le test, le build et la suite complète, puis soumettre la résolution à la revue.

#### Arbitrage humain

Aucun nouveau.

### Passage 8 (revue de la synchronisation) — APPROVED

- client-angular approved at `b2464733847e4a6a41b89ef5958d6fad020a1ef9`. Relecteur : reviewer indisponible (quota hebdomadaire atteint), repli indépendant general-purpose. Serena : indisponible (connecteur absent), repli git grep.
- S1 résolu. Le diff de résolution se limite à native-controls.spec.ts. Les 11 retraits du lot et les 30 retraits de l’intégration se cumulent. Huit fichiers restent en attente avec 55 contrôles, plus cinq exceptions pour six contrôles. Détection, motifs et assertions inchangés. Aucun bloquant ni arbitrage.
- Aucun comportement ajouté. Règles 1b et 14 sans objet. /sonar skipped — api-mail non touché.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 9 (validation finale) — APPROVED

- client-angular, build + tests : vert de /develop réutilisé (b2464733). Huit critères vérifiés. Les 44 parcours ciblés, les mutations, les noms accessibles et frontend-design sont documentés avant la synchronisation. Les deux clients ont rejoué le socle sur la version synchronisée. Trois réussites au premier essai, parité verte.
- Relecteur : reviewer indisponible (quota hebdomadaire), repli indépendant general-purpose. Serena : indisponible (connecteur absent), repli git grep. Aucun diff après approbation, aucun fichier local en attente. S1 résolu, aucune récidive ni décision ouverte. Aucun endpoint, accès ni parcours modifié, règles 1b et 14 sans objet. /sonar skipped — api-mail non touché.
- Amélioration continue — Le journal de synchronisation rappelle le lancement ciblé depuis la bibliothèque et la vérification du nombre réel de tests. Hors socle, E2E-COMPOSE-002 reste en quarantaine depuis 73 jours. Comparaison visuelle et clavier à vérifier en recette humaine.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

## Lint log

- Mode A, base origin/feature/nova-mss-weda-integration et lint limité à MSS. Build et tests sur tout le périmètre affecté comme au stage 2 de la CI.
- Nx affected, quatre cibles vertes sans rapport JSON commun. Repli task-367, nx run-many sur mss, mss-lib et mss-e2e, ESLint JSON et correcteur sur les 49 fichiers. Aucun changement de code. Les 50 avertissements incluent 35 fichiers ignorés.
- Deux builds verts dont un en cache. Couverture sans cache, 5 554 tests sans erreur ni échec sur quatre projets. Pas de correction manuelle.

| Itération | Erreurs avant | Erreurs après | Avertissements avant | Après | Build | Tests |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 50 | 50 | ✅ | ✅ |

### Après les reprises 2 et 3

- Même base et périmètre, même repli après quatre cibles Nx sans fichier JSON commun. Les trois projets MSS passent avant et après correction automatique. Aucun fichier changé. 15 avertissements et 35 fichiers ignorés, aucune erreur.
- Deux builds réussis dont un en cache. Couverture sans cache, 5 562 tests verts sans omission sur quatre projets dont 2 870 dans mss-lib.

| Itération | Erreurs avant | Erreurs après | Avertissements avant | Après | Build | Tests |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 50 | 50 | ✅ | ✅ |

### Synchronisation 1

- Mode A, base origin/feature/nova-mss-weda-integration. Quatre cibles Nx sans rapport JSON commun. Repli task-367, trois projets MSS et ESLint sur les 49 fichiers. Les 15 avertissements sont hors des lignes ajoutées, 35 fichiers sont ignorés. ESLint a signalé un cycle de corrections dans mail-compose.component.ts, sans changement sur disque.
- Deux builds verts, dont un en cache. Couverture sans cache sur quatre projets, 5 609 tests réussis dont 2 917 dans mss-lib, aucun échec ni omission.

| Itération | Erreurs avant | Erreurs après | Avertissements avant | Après | Build | Tests |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 50 | 50 | ✅ | ✅ |

## Lint mobile log

- skipped — no mobile change

- Synchronisation 1 — skipped, client-mobile inchangé.

## E2E log

Hors socle, E2E-COMPOSE-002 demeure en quarantaine depuis 73 jours. La tâche de correction task-350 est archivée. Retrait réservé à l’humain.

Synchronisation 1 — Socle + 0 scénarios créés + 0 apportés par la synchronisation. Les deux voies ont été jouées ensemble sur le catalogue api-mail à 56088339, base du dernier vert et version de develop.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular modifié | Verte, jouée | 1 réussi, 0 flaky, 0 rouge, 0 quarantaine | 183,59 s |
| angular | client-angular modifié | Verte, jouée | 2 réussis, 0 flaky, 0 rouge, 0 quarantaine | 181,25 s |

- Mobile, montage 118,33 s, suite 42,67 s, parité 0,62 s, attente Angular 19,70 s, démontage 1,83 s.
- Angular, montage 120,16 s, suite 60,21 s, parité 0,73 s. Port 4200 signalé pendant l’arrêt, libre au contrôle final. Aucun port ni conteneur du banc résiduel.
- Aucune divergence ouverte ni écran touché sans modification de spec. Passages précédents au vert, avec réutilisation mobile au deuxième passage.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12721 [label: awaiting-human-merge]
- devops, psc-proxy-* : managed manually by the human


## Merged

- Le 21 décembre 2026 à 09:24:35 UTC, après attestation humaine, [PR Angular 12721](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12721) fusionnée par squash dans `feature/nova-mss-weda-integration`.
- Commit `3db75cc9ed0f920cc3d03bc1caa4ade1198dd15f`. Arbre Git identique à celui de `b2464733847e4a6a41b89ef5958d6fad020a1ef9` validé sur forge-3.
- Branche source supprimée et dépôt local synchronisé. Aucune staging pour cette tâche.
- Nuit E2E du 21 décembre en cours au contrôle, non bloquante. Aucun dépôt GitHub applicatif concerné. Le pipeline Angular versionné ne se déclenche pas sur les poussées vers cette branche. Aucun statut publié sur le squash, accès à la liste Azure Builds refusé (HTTP 401).
