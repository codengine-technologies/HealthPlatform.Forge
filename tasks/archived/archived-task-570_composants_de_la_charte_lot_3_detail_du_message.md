# todo-task-570.md — Composants de la charte, lot 3 : détail du message et biologie

**Repos**: client-angular
**Reprises**: 2
**Synchronisations**: 1
**Couloir**: forge-2
**Dependencies**: task-564 (mergée : mesures), task-568 (mergée : garde-fou)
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
  | `features/mail/components/mail-detail/` | 32 | — | — | — | — |
  | `features/mail/components/mail-body/` | 4 | — | — | — | — |
  | `features/mail/components/mail-attachment/` | 3 | — | — | — | — |
  | `features/mail/components/medical-html-frame/` | 1 | — | — | — | — |
  | `features/mail/components/mail-summary/` | 1 | — | — | — | — |
  | `ui/mail-summary/` | 1 | — | — | — | — |
  | `features/mail/components/mail-side-panel/` | 6 | — | — | — | — |
  | `features/mail/components/weda-patient-panel/` | 2 | — | — | — | — |
  | `features/mail/components/biology-ack-panel/` | 2 | — | — | — | — |
  | `features/mail/components/biology-ack-confirm-dialog/` | — | — | — | 1 | 2 |
  | `features/mail/components/mail-ring-panel/` | 2 | — | — | — | — |
  | `features/mail/components/reply-banner/` | 2 | — | — | — | — |
  | **Total** | **56** | **0** | **0** | **1** | **2** |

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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`, un message ouvert.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Détail** : répondre, transférer, imprimer, déplacer, pièces jointes, panneau latéral.
2. **Biologie** : acquittement depuis le panneau et la fenêtre.
3. **Anneau** : panneau et bandeau de réponse.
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
> client-angular  basculé : feat/hpf-task-567-mesures-de-la-charte-lot-6-contacts (task-567 en done-) → feature/nova-mss-weda-integration @1b790ec2
- `client-angular` (pushed, TFS) : feat/hpf-task-570-composants-de-la-charte-lot-3-detail-du — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-570 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 52 s | 1 (48 s) | — | — | client-angular 1B/0T |
| /develop | ok | 3 min 57 s | 10 (3 min 40 s) | 29 (1 h 15 min) | — | client-angular 10B/29T, reprise 2 |
| /review-code | ok | 2 min 06 s | — | — | — | — |
| /lint-angular | ok | 35 s | 1 (28 s) | 1 (3 min 01 s) | — | client-angular 1B/1T, 0 erreur après synchro + reprise 2 |
| /lint-mobile | skipped | 0.9 s | — | — | — | client-mobile non touché |
| /e2e | ok | 1 min 42 s | — | — | — | e2e ×4 (3 min 45 s) |
| /review | ok | 24 s | — | — | — | — |
| /tech-writer | ok | 0.9 s | — | — | — | E029, task-570 intégrée |
| /merge | ok | 28 s | — | — | — | — |
| **Total cycle** | | **11 min 09 s** | **12 (4 min 56 s)** | **30 (1 h 18 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×15 (5 min 10 s)

## Develop log
- Serena : indisponible (MCP absent), repli git grep.
- frontend-design : appliqué (commandes Weda compactes, barre de lecture et menu secondaire, cartes latérales et onglets aux mêmes emplacements, focus sur le bouton intérieur, sans animation ajoutée).
- Dépôt touché : client-angular seul. Aucun changement de DTO, d’interopérabilité, de contrat ou de comportement d’endpoint (règle 1b sans objet). Aucune nouvelle exigence de parcours, catalogue et versions inchangés.
- Commit client-angular : `d0e1738d` feat(mss): adopter les commandes Weda du détail et de la biologie — task-570. Les 55 fichiers couvrent les 11 composants, leurs styles et tests, la transmission de aria-controls, le garde-fou et les sélecteurs des parcours.
- 56 boutons remplacés par des commandes Weda. 11 sorties de la liste d’attente, aucune exception ajoutée. La note reste une zone de texte native. Menu CDK, retour de focus sous Échap, Tab, Entrée sur le téléchargement, désactivation pendant le chargement, identifiants distincts pour les comptes rendus multiples.
- Rouge avant migration : 20 tests échouent sur les anciennes commandes. Les contrôles supplémentaires de nom pendant le chargement et d’unicité des identifiants ont d’abord échoué (2/47). En copie isolée, neutraliser les 55 liaisons de clic fait échouer 88 tests sur 393, avec une promesse de la passerelle simulée non consommée. En laissant accessibles les sous-menus, neutraliser les deux exports, le déplacement et la nouvelle tentative fait échouer les 4 tests correspondants. Bouton de menu vérifié par ouverture réelle et navigation clavier. Après correction, 393/393 sur 31 fichiers.
- Accessibilité vérifiée par les tests sur les contrôles intérieurs et comparaison avec les gabarits initiaux. Noms explicites des boutons à icône, texte projeté des autres commandes, libellé conservé pendant l’attente.
  - Lecture et menu — Retour, Version … ouvrir la version précédente, Doublon, consulter et nettoyer les doublons, Répondre, Répondre à tous, Transférer, Voir en conversation, Plus d’actions, Annuler et remplacer, Imprimer, Synthèse IA, Exporter, PDF, EML, Déplacer vers, nom du dossier, Signaler ou Retirer le signalement, Afficher le HTML ou Afficher le texte brut, Supprimer, résumé des destinataires, Envoyer l’accusé, Ne pas envoyer, Accepter, Refuser.
  - Documents — nom de l’onglet et ses indicateurs, PDF, nom de la vue structurée, Télécharger, Télécharger suivi du nom du fichier, Afficher les N pièces jointes, Tout télécharger (ZIP), Afficher ou Quitter le plein écran, Retour au message, Afficher les images, Revenir au message, Retirer de la liste (ancienne infobulle).
  - Panneau — Afficher ou Masquer le panneau, nom et résumé des sections dans le rail, Traitement, Doublon potentiel, Patient, Masquer, Consulter et nettoyer les doublons, Confirmer, Rejeter, Changer de patient, Rattacher pour … ou Ouvrir la comparaison visuelle, Ouvrir le dossier, Ouvrir.
  - Biologie et traitement — Pris connaissance, Rappel patient, Convocation, Adressage confrère, Marquer comme résolu, Réessayer, Remettre à traiter, Marquer traité, Voir la réponse.
- Playwright Angular sur `--serve-only`, sans retry automatique : 46/47, puis 7/7 après correction de la cible intérieure de E2E-DETAIL-003, dont un scénario complémentaire. 48 scénarios distincts verts — E2E-ASSIGN-001, E2E-ASSIGN-002, E2E-ASSIGN-003, E2E-ATTACH-001, E2E-ATTACH-002, E2E-ATTACH-003, E2E-BIO-001, E2E-BIO-002, E2E-BIO-003, E2E-BIO-004, E2E-BIO-007, E2E-BIO-008, E2E-BIO-009, E2E-BIO-010, E2E-BIO-011, E2E-COMPOSE-001, E2E-COMPOSE-002, E2E-CONV-002, E2E-DASH-002, E2E-DETAIL-001, E2E-DETAIL-002, E2E-DETAIL-003, E2E-DETAIL-004, E2E-DETAIL-005, E2E-DETAIL-006, E2E-DETAIL-007, E2E-INBOX-002, E2E-MAIL-004, E2E-PATIENT-002, E2E-PATIENT-005, E2E-QUOTE-001, E2E-QUOTE-002, E2E-QUOTE-003, E2E-RECEIPT-001, E2E-RECEIPT-002, E2E-RECEIPT-003, E2E-RING-001, E2E-RING-002, E2E-RING-003, E2E-RING-004, E2E-RING-005, E2E-RING-006, E2E-SECURITY-001, E2E-SHARED-001, E2E-SHARED-002, E2E-SHARED-003, E2E-TRIAGE-007, E2E-WEDA-002.
- Validation locale : `npm run build` (nx build weda2) et `npm test` réussis (13/13 projets, 9 résultats Nx en cache et 4 exécutés dont mss-lib). Stylelint mss-lib et vérification TypeScript e2e réussis. ESLint sur les 55 fichiers après dernière édition, 0 erreur, 40 fichiers ignorés, 26 avertissements hors lignes ajoutées. Le contrôle complémentaire tsc isolé de tsconfig.spec.json reste rouge, mêmes 258 diagnostics via l’API du compilateur sur la base et la branche, hors détail des chaînes d’import.
- Passe qualité (/simplify) : outil natif Claude absent, revue directe du diff (réutilisation, simplicité, coût et niveau d’abstraction). Contrôles mécaniques sans écart. Aucune simplification supplémentaire.
- DOD vérifiée 7/8, socle à jouer par /e2e. Comparaison visuelle et essai manuel complet au clavier réservés au HAG.
- Vert marqué par Tools/green/green.py pour client-angular. Étape suivante /review task-570 --code.
- Démontage du banc ciblé : délai de 3 min signalé par le lanceur, code 0, six ports libres et aucun conteneur e2e résiduel.


### Reprise 1 après /review

- B1 — Le menu CDK et ses sous-menus se ferment lorsque le focus quitte le couple panneau et déclencheur. Le gestionnaire n’existe que lorsque le panneau est monté. Le test de composant de l’en-tête échouait (1/34, menu toujours ouvert), E2E-DETAIL-002 échouait également (menu visible à la sortie par Maj+Tab). Vérifiés dans Chrome après correction, Entrée et Espace ouvrent le menu, Tab depuis Supprimer atteint les destinataires, Maj+Tab permet de revenir, les deux sorties ferment le menu.
- B2 — La classe cible le texte projeté, sa largeur tient compte de la largeur réelle du bouton et des jetons Weda. E2E-PATIENT-005 échouait sur `clip` au lieu de `ellipsis`. Il vérifie sur deux libellés contigus le nom accessible complet, le texte sur une seule ligne et les quatre limites du bouton.
- Playwright sans retry : les deux scénarios renforcés échouent à `d0e1738d`, puis passent. Contrôle complémentaire de E2E-PATIENT-002, E2E-DETAIL-003 et E2E-MAIL-004. Pas de nouveau parcours ou changement de version.
- Recherche des appelants par git grep : changement limité au détail, sans modifier la directive de menu partagée. Les deux pièges sont consignés dans conventions/e2e.md.
- Commit client-angular `c869ee05` fix(mss): fermer le menu à la sortie du focus et borner les libellés de rattachement — task-570. Build weda2 et suite complète npm test réussis (13 projets). ESLint des 55 fichiers après dernière édition sans erreur, Stylelint et tsc e2e verts. Passe qualité directe du diff et contrôles mécaniques sans modification supplémentaire. Vert marqué pour ce commit.
- Banc ciblé démonté, six ports libres et aucun conteneur e2e résiduel. DOD 7/8, socle à jouer. Étape suivante /review task-570 --code.

### Synchronisation 1

Demandée par l'humain le 2026-12-20, après l'arrêt de `/merge task-570 --i-tested` : la PR !12719 était en conflit
avec task-569 (!12717, squash `71953529`), fusionnée juste avant (`questions/merge-task-570.md`).

- client-angular
  - tête avant fusion : `c869ee05406be00e545834993ec306abad6500f8`
  - base avant fusion : `1b790ec21b66fb12e928434bc6797970361a5fca`
  - fusion : `51e5f0e639108b287067f0e7de424e667bf8d1bf` (`origin/feature/nova-mss-weda-integration` @ `71953529`, task-569)
  - conflit : `front/libs/mss/src/native-controls.spec.ts`, liste d'attente des gabarits en contrôles natifs. Chaque
    côté ne fait que retirer des entrées : 6 de la recherche par task-569, 12 du détail du message par task-570 (dont
    `medical-html-frame.component.ts`), aucune commune. Résolution : les deux retraits, bloc en conflit supprimé.
    L'entrée motivée de task-569 (`mail-search.component.html`, Du et Au) est gardée dans `exceptions`. Diff contre la
    branche d'intégration : les seuls 12 retraits de task-570. `front/e2e/mss-e2e/specs/functional.e2e.ts` fusionné
    automatiquement.
  - aucune retouche de code au-delà de la résolution ; `package.json` et `package-lock.json` inchangés depuis la base.
  - `npm run build` (`nx build weda2`) : vert (11 s) ; `npm test` : 13 projets verts, `mss-lib:test` rejoué (53 s),
    les 12 autres inchangés depuis le cache Nx. Marqueur vert posé sur `51e5f0e6` après le push.
  - PR !12719 de nouveau fusionnable (`mergeStatus=succeeded`).

### Reprise 2 après /review (revue de la synchronisation 1)

- **B1** — `aria-controls` retiré des listes Patient, Expéditeurs et De après la saisie (fusion sémantique
  task-569 × task-570). Correctif : `SearchFieldDirective` porte `aria-controls` sur l'hôte
  (`host: { '[attr.aria-controls]': 'suggestionsId() ?? null' }`), que `MssControlDirective` recopie de façon stable ;
  la pose directe sur l'`<input>` reste pour `mail-search-input`, qui n'a pas `mss-control`. Test
  `mail-search.component.spec.ts` « garde chaque champ relié à sa liste de suggestions après la saisie » : saisie dans
  les trois champs puis seconde détection. **Vu rouge** à `51e5f0e6` (`patient: expected null to be
  'mail-search-patient-suggestions'`), vert après le correctif. Aucune autre directive ne pose un attribut de la liste
  de `MssControlDirective` sur le contrôle intérieur (`git grep setAttribute('aria-`).
- Prévention (règle d'or 1) : `conventions/angular.md`, entrée `mss-control-recopie-l-hote`.
- Commit `c1b44354`, poussé. ESLint du fichier : 0. `npm run build` vert ; suite complète sans cache Nx
  (`nx run-many -t test --skip-nx-cache`) : 13 projets, 13 458 tests, 0 échec (105 s). Marqueur vert posé sur `c1b44354`.
- Passe qualité §Q : sans objet (correctif de deux lignes, aucun nettoyage à appliquer).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- client-angular à `d0e1738d`. Commandes, états, contrôle des gabarits et absence d’impact serveur vérifiés. Les 48 scénarios verts ne couvraient pas les deux situations ci-dessous.
- Relecteur : reviewer indisponible (type Claude absent), repli general-purpose indépendant en lecture seule.
- Serena : indisponible (MCP absent), repli git grep.
- Règle 1b : aucun comportement d’endpoint modifié, test HTTP et preuve rouge sans objet. Règle 4b : parcours existants rejoués, pas de création ni de version demandée au catalogue.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- B1 — mail-detail.component.html:185–211,375–390. Le menu CDK reste accessible en fin de page après Tab depuis Supprimer. Le fermer quand le focus quitte le déclencheur et son panneau. Vérifier la sortie par Tab et Maj+Tab avec de vraies frappes.
- B2 — mail-detail.component.scss:476–484 et mail-detail.component.html:977–988. Le sélecteur enfant direct du bouton ne cible pas le texte projeté. Le borner à la largeur disponible et vérifier au navigateur plusieurs libellés longs contigus avec le nom accessible complet.

#### Arbitrage humain

Aucun. Première revue, aucune récidive.

### Passage 2 (revue anticipée) — APPROVED

- client-angular approved at `c869ee05406be00e545834993ec306abad6500f8`. Reprise relue en premier. B1 et B2 corrigés, sans récidive. Le gestionnaire reste local au menu ouvert. Les autres appelants de la directive partagée restent inchangés.
- Preuves rouges puis vertes — sortie clavier dans mail-detail.header.spec.ts et E2E-DETAIL-002, limites et nom accessible du libellé dans E2E-PATIENT-005.
- Suggestion non bloquante — functional.e2e.ts:666–680, vérifier à l’avenir qu’au moins un libellé a une largeur de défilement supérieure à sa largeur visible si le jeu de test évolue.
- Aucun blocage ni arbitrage humain. Qualité : /sonar skipped — api-mail non touché.
- Relecteur : reviewer indisponible (type Claude absent), repli general-purpose indépendant en lecture seule.
- Serena : indisponible (MCP absent), repli git grep.
- Règle 1b : aucun comportement d’endpoint modifié, test HTTP et preuve rouge sans objet. Règle 4b : parcours existants rejoués, pas de création ni de version demandée au catalogue.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 3 (validation finale) — APPROVED

- client-angular : build + tests, vert de /develop réutilisé (`c869ee05`). Aucun diff postérieur à l’approbation, pas de nouvelle relecture de code. DOD 8/8, socle et parité vérifiés sur les deux rapports. Essais visuels et manuels au HAG.
- Aucune modification serveur ni changement de version au catalogue. Contrôle du contrat sans impact pour api-mcp, client-mobile et client-angular.
- Base `origin/feature/nova-mss-weda-integration` déjà incluse. Aucune reprise de synchronisation. Ni blocage ni arbitrage humain.

### Passage 4 (synchronisation, conflit au /merge) — CHANGES REQUESTED

- Écrit par `/merge task-570 --i-tested` (2026-12-20) : `git merge-tree` sur l'intégration à jour trouve un conflit
  (Azure affichait encore `mergeStatus=succeeded`, calculé avant la fusion de task-569) ; PR !12719 non complétée.
- Dépôt : client-angular. Fichier en conflit : `front/libs/mss/src/native-controls.spec.ts`.
- Apporté par `feature/nova-mss-weda-integration` : `71953529` feat(mss): appliquer les composants Weda à la
  recherche — task-569.
- Passage de synchronisation (task-539), pas une reprise : `**Reprises**` inchangé, `**Synchronisations**: 1`
  (demandée par l'humain le 2026-12-20, `questions/merge-task-570.md`).

### Passage 5 (revue de la synchronisation) — CHANGES REQUESTED

- Relecteur : agent `reviewer` (Opus 5.5), sur la résolution (`git show --remerge-diff 51e5f0e6`) et les fichiers
  fusionnés automatiquement des deux côtés.
- ✅ `front/libs/mss/src/native-controls.spec.ts` : les deux retraits gardés, l'exception motivée de task-569 gardée.
  Recomptage des contrôles natifs à `51e5f0e6` : 34 gabarits = 32 entrées de `pending` + 2 exceptions, nombres
  identiques ; aucun gabarit retiré ne garde de contrôle natif.
- ✅ `front/e2e/mss-e2e/specs/functional.e2e.ts` (fusion automatique) : blocs disjoints, aucun sélecteur oublié.
- ❌ **B1 — fusion sémantique : `aria-controls` retiré des trois listes déroulantes de la recherche.** task-570
  (`d0e1738d`) ajoute `aria-controls` aux attributs que `MssControlDirective` recopie de l'hôte
  (`front/libs/mss/src/ui/mss-control.directive.ts:14`) et le **retire** du contrôle intérieur quand l'hôte ne le
  porte pas (`:72-75`, à chaque `ngAfterViewChecked`). task-569 pose `aria-controls` sur l'`<input>` intérieur, une
  seule fois, dans `SearchFieldDirective.ngAfterViewInit` (`mail-search/search-field.directive.ts:24`). Les champs
  Patient, Expéditeurs et De portent les deux directives (`mail-search-patient-picker.component.html:21-25`,
  `mail-search-sender-picker.component.html:20-24`, `mail-search.component.html:150-154`) : à la saisie suivante,
  l'attribut disparaît et le lecteur d'écran ne relie plus le champ à ses suggestions. Le test
  `mail-search.component.spec.ts:808-823` ne lit l'attribut qu'au premier rendu (vert qui ment).
- Règle 1b : aucun endpoint touché ; la liaison des listes (parcours médecin) n'est prouvée qu'au premier rendu (B1).
- 4c : `contract_impact.py check` — api-mcp, client-mobile, client-angular : aucun impact.
- Serena : non sollicité (attributs HTML et gabarits), repli git grep.

#### À corriger par la reprise

- **B1** — faire porter `aria-controls` par l'hôte quand le champ a une liste (`SearchFieldDirective` : binding
  d'hôte `[attr.aria-controls]`), pour que `MssControlDirective` le recopie de façon stable ; garder la pose directe
  sur l'`<input>` pour `mail-search-input`, qui n'a pas `mss-control`. Renforcer le test : après une saisie (ou une
  seconde détection), `aria-controls` toujours présent sur les trois champs ; vu rouge à `51e5f0e6`, puis vert.
  Prévention (règle d'or 1) : consigne dans `conventions/angular.md` — un attribut ajouté à la liste recopiée par
  `MssControlDirective` est retiré du contrôle intérieur quand l'hôte ne le porte pas ; chercher d'abord les
  directives qui le posent directement sur le contrôle intérieur.

#### Arbitrage humain

- Aucun.

Résolution refusée par la revue : elle repasse en reprise ordinaire (task-539), `**Reprises**: 2`. PR !12719 reste
ouverte et sera mise à jour par la validation finale.

### Passage 6 (revue anticipée après la reprise 2) — APPROVED

- **approved at** : client-angular `c1b44354` (reprise 2, sur la fusion `51e5f0e6`).
- Relecteur : agent `reviewer` (Opus 5.5), diff `51e5f0e6..c1b44354` lu d'abord pour ce qu'il casse.
- ✅ Les sept champs `mss-search-field` : les trois avec liste (`patient`, `senders`, `from`, `mss-control`) portent
  `aria-controls` sur l'hôte, recopié de façon stable ; les quatre sans liste rendent `null`, donc aucun attribut.
- ✅ `ds-input` ne pose `aria-controls` ni sur l'hôte ni sur l'`<input>` : pas de conflit d'écriture. `aria-controls`
  est une propriété ARIA globale, même schéma que `aria-expanded` sur ces hôtes.
- ✅ B1 corrigé ; le test « garde chaque champ relié à sa liste de suggestions après la saisie »
  (`mail-search.component.spec.ts:827-842`) monte les vrais composants, saisit, fait deux détections et lit la valeur
  exacte sur l'`<input>` : pas un vert qui ment. Rouge consigné à `51e5f0e6`. Prévention
  `mss-control-recopie-l-hote` présente.
- ⚠️ S1 — `search-field.directive.ts:30` : la pose directe de `aria-controls` sur l'`<input>` ne sert plus aucun champ
  (`mail-search-input` n'a pas de `suggestionsId`, contrairement à ce que dit le Develop log de la reprise 2). Sans
  effet aujourd'hui ; à retirer ou à documenter dans une task ultérieure.
- Règle 1b : aucun endpoint ; liaison prouvée par le test de composant, vue rouge. Règles 12, 14, 7c sans objet.
- 4c : `contract_impact.py check` — api-mcp, client-mobile, client-angular : aucun impact.
- Récidive : aucune (B1 du passage 5 corrigé ; B1 et B2 du passage 1 non revenus).
- Serena : utilisé (3 recherches : `SearchFieldDirective`, `suggestionsId`, `MssControlDirective`), plus `git grep`.

### Passage 7 (validation finale après la synchronisation 1 et la reprise 2) — APPROVED

- Build et suite complète : vert de `/develop` réutilisé (`c1b44354`, `green.py check` = 0 ; 13 458 tests, 0 échec).
- Branche à jour avec `origin/feature/nova-mss-weda-integration` (0 commit de retard) ; aucune fusion à l'étape 8.
- Diff depuis l'approbation (`c1b44354..HEAD`) : vide (`/lint-angular` sans correction, `/lint-mobile` sauté).
- 4a : aucun endpoint. 4b : `## E2E log` vert (socle sur les deux clients, parité verte). 4c : aucun impact.
- PR !12719 mise à jour (en-tête « Synchronisation … »), label `awaiting-human-merge`, `mergeStatus=succeeded`.

## Lint log

- Mode A, base `origin/feature/nova-mss-weda-integration`, périmètre lint `tag:scope:mss`. Build et tests sur tout le périmètre affecté comme en CI.
- Nx affected a couvert 4 projets et préfixé le chemin JSON absolu par le workspace. Rapport partiel limité à un seul projet. Repli du playbook, lint des trois projets mss, mss-lib et mss-e2e puis ESLint JSON et correction automatique limités aux 55 fichiers de la task.
- Bilan initial puis final sur les projets MSS : 0 erreur, 109 avertissements. Sur les fichiers de la tâche, 40 fichiers ignorés, 26 avertissements hors lignes ajoutées et aucune correction automatique disponible. Aucun fichier modifié.
- Build et tests des projets affectés réussis. 5 548 tests avec couverture, sans cache. La suite intégrale marquée verte par /develop reste valable sur ce même commit.

| Itération | Erreurs avant | Erreurs après | Avertissements avant | Avertissements après | Build | Tests |
|---|---|---|---|---|---|---|
| 1/5 | 0 | 0 | 109 | 109 | ✓ | ✓ |

### Après la synchronisation 1 et la reprise 2 (2026-12-20)

- `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --head=HEAD --projects=tag:scope:mss` :
  0 erreur, 57 avertissements, tous sur du code existant ; aucun sur `search-field.directive.ts` ni sur le test ajouté.
- `nx run mss-lib:stylelint` : vert.
- Aucune correction, aucun commit (0 itération). Build et suite complète déjà verts sur `c1b44354` (marqueur de
  `/develop`, reprise 2).

## Lint mobile log
- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular touché | ✅ jouée avec angular | 1 vert | 2 min 32 s |
| angular | client-angular touché | ✅ jouée avec mobile | 2 verts | 2 min 29 s |

- Montage partagé 93,4 s, dont 19,2 s de build. Mobile, suite 42,4 s, parité 0,7 s, attente 12,9 s, démontage 1,9 s. Angular, attente du backend 94,1 s, suite 54,4 s, parité 0,8 s. Durée commune comparable à la médiane des dix derniers montages (152 s).
- Catalogue `Api/Mail/e2e/scenarios.yml` à origin/develop `56088339`. Périmètre socle confirmé par les deux rapports et scope.txt.
- Aucun test instable, aucune quarantaine ni divergence dans ce périmètre. Hors socle, E2E-COMPOSE-002 demeure en quarantaine depuis le 9 octobre (task-350, plus de 14 jours).
- Parcours touchés sans spec e2e modifiée : aucun.
- Démontage complet. Alerte initiale sur quatre ports, deux contrôles directs confirment les six ports libres et aucun conteneur e2e résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Après la synchronisation 1 et la reprise 2

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular | verte, jouée avec Angular (api-mail `56088339`, client-mobile `cf4ec4d8`) | 1 vert, 0 flaky | 71,3 s (suite 25,5 s, parité 0,2 s) |
| angular | client-angular | verte, jouée sur `c1b44354` | 2 verts, 0 flaky | 65,5 s (backend 44,1 s, suite 21,0 s, parité 0,2 s) |

- api-mail non fusionné par la synchronisation : `--since-base` sans objet, aucun scénario apporté. Porte `gate` : 0.
- Démontage complet : aucun conteneur e2e résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12719 [label: awaiting-human-merge]
- devops, psc-proxy-* : managed manually by the human.

## Merged

- 2026-12-20, par l'humain (`/merge task-570 --i-tested`), après la synchronisation 1 (fusion `51e5f0e6`) et la
  reprise 2 (`c1b44354`).
- `client-angular` : [!12719](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12719) complétée en squash
  `c77cbb36` sur `feature/nova-mss-weda-integration`. Branche source supprimée sur origin et sur le poste ; clone du
  poste à jour sur `feature/nova-mss-weda-integration`.
- Nuit e2e du 2026-12-20 verte.
