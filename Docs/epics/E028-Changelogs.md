# E028 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, backlog, dette
> **Vue produit** : [E028-vue-email-allegee-une-information-un-emp.md](E028-vue-email-allegee-une-information-un-emp.md)
> **Dernière mise à jour** : 2026-12-30

---

## Historique détaillé des changelogs

### v0.4 — task-639 — Rouvrir un acquittement résolu, carte « Traitement » sans répétition

- **PR** : [API Mail #469](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/469), [Mobile #176](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/176), client-angular (Azure DevOps) [#13149](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13149), cible `feature/nova-mss-weda-integration`. Label `awaiting-human-merge` ; à merger ensemble, api-mail en premier.
- **api-mail** (`a33ba477`) : aucun code de production, aucune publication NuGet. `FolderOperationsEndToEndTests.AckReopen.cs` (4 cas sur la vraie route, vus rouges par mutation, dont la réouverture par la délégataire tracée à son nom), `e2e/scenarios.yml` (E2E-BIO-013 v1), fiches `biologie-acquitter-un-resultat.md` et `message-traiter.md`.
- **client-angular** (`9d7fbe73`) : `biology-ack-panel` (« Rouvrir » / « Annuler », focus), `mail-ring-panel` (« Reçu » une fois), `mail-assignment.util.ts` (phrase courte), `mail-handling.util.ts` (`isMailHandled` : « à traiter » prime sur `isHandled`), `server-date.util.ts` (`serverInstant`, dates sans fuseau lues en UTC). `libs/mss/vitest.config.ts` fixe Europe/Paris.
- **client-mobile** (`3fdbd19`) : `biology-ack-panel`, `mail-state.service.ts`, `mail-detail.component.ts` et `inbox.page.ts` (l'évènement d'acquittement remet le message à traiter et relit les compteurs), `row-date.util.ts`. Test instable de `mail-compose` stabilisé.
- **Tests** : api-mail 1 900 intégration et 8 079 unitaires (4 ignorés déjà connus), mobile 2 673, web suite complète. `/e2e` socle + E2E-BIO-013 vert sur les deux voies, parité verte.
- **Sonar** : Quality Gate OK, new coverage 98,3 %, 0 finding nouveau. **Mutation** : sautée, aucun fichier de production. **Contrats** : aucun impact.
- **Revue** : 3 reprises, APPROVED au passage 4. B1 (message rouvert encore dit « traité », récidive sur le mobile quand une autre personne rouvre), B2 (puce « À traiter » non relue, née du correctif de B1).
- **Arbitrage ouvert** : le serveur laisse l'attribution close après une réouverture ; le message ne revient pas dans « Pour moi ». Recommandation : task dédiée.
- **Reste** : d'autres écrans lisent `sentDate` sans fuseau en heure locale (mobile : synthèse, conversation, citation ; web : résumé des notifications, conversation).
- **Conventions apprises** : `conventions/angular.md` (`geste-qui-ferme-un-suivi`, `aria-label-ds-button`, `etat-traite-brut`, `page-ionic-non-demontee`), `conventions/e2e.md` (trou du filet : aucun geste joué après « Résolu »).

### v0.3 — task-544 — Lecture et traitement sur mobile

- [API Mail #421](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/421) et [Mobile #160](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/160) en attente de recette commune, label `awaiting-human-merge`.
- Mobile — `mail-detail` place les métadonnées en premier. `treatment-choices.ts` mémorise le dépliage par session, boîte, dossier et UID. `treatment-ring-steps`, `biology-ack-panel`, `reply-banner` et `mail-handling-toast` regroupent les gestes. `biology` et `mail-body` portent le compteur à un seul endroit.
- Sur 390 × 844, l’objet passe de 1 015 à 72 px du haut. Le corps passe de 1 352 à 726 px bloc replié ou 1 078 px déplié. Les trois emplacements de traitement sont réunis. Pas de référence Stitch disponible.
- API Mail — seul `e2e/scenarios.yml` change. E2E-DETAIL-008 v1 est le premier identifiant libre après le scénario d’images distantes. Divergences mobiles levées sur BIO-001, BIO-003, BIO-007, BIO-011, RING-002 et DETAIL-006. Aucune publication NuGet, aucun impact de contrat, Sonar sans fichier à analyser.
- Tests — mobile 2 512 réussites, lint propre. API Mail 9 106 réussites, 19 ignorés. Sur les bancs de développement, 23 parcours mobiles validés au fil des passes. Porte verte sur le socle et DETAIL-008, deux tests par voie, parité verte. Les six retraits de divergence à version constante ont été vérifiés en développement. Après synchronisation avec develop, build API et 20 tests du catalogue verts.
- Une reprise puis approbation. Preuves par mutation sur les sous-dossiers, la gravité, le dépliage depuis la liste et le texte du filtre. Voir `conventions/angular.md` et `conventions/e2e.md`. La recette doit notamment confirmer la présentation de l’historique en présence d’un acquittement en attente.

### v0.2 — task-542 : Vue email du poste, une information, un emplacement

- **Repos** : api-mail (catalogue e2e seul), client-angular (weda2).
- **PR** : api-mail #418 ; client-angular (Azure DevOps) #12648, cible `feature/nova-mss-weda-integration`. Label
  `awaiting-human-merge` sur les deux ; elles se mergent ensemble (règle 11).
- **client-angular** (`Client/Angular/front/libs/mss/src/`) :
  - `features/mail/components/mail-detail/` : en-tête recomposé (objet, étiquettes avec « + », patient, expéditeur et
    destinataires repliables, dates, pièces jointes) ; utilitaire `mail-detail-header.util.ts` (hors `core/`, gelé) ;
    flèche « à » en `aria-hidden`.
  - `mail-side-panel` : cartes Traitement / Patient / Doublon, titres `h3` qui portent leur bouton, `aria-expanded` ;
    règle d'ouverture (geste attendu, choix manuel retenu par message, rail sous 1 000 px de lecture et rejouée au
    franchissement du seuil — `lastNarrow`), `show()` compté comme choix manuel.
  - `mail-ring-panel`, `biology-ack-panel` : étapes porteuses de leurs gestes, auteur et date ; grand anneau, titre et
    pastille de statut retirés. `mail-summary`, `reply-banner`, `weda-patient-panel`, `mail-attachment`, `mail-tag`,
    `mail-body`, `ui/biology` adaptés.
  - Défaut trouvé en cours de route : NG0950 (entrée `mail` du panneau projeté lue avant d'être posée) — entrée
    optionnelle avec gardes.
  - Tests : mss-lib 222 fichiers / 2 718 tests, weda2 107 / 2 686 ; 20 preuves par mutation (M1 à M20) + reprises.
- **api-mail** : `e2e/scenarios.yml` — E2E-DETAIL-004 v3, E2E-WEDA-002 v3, E2E-BIO-001 v5, E2E-BIO-003 v3,
  E2E-BIO-007 v3, E2E-RING-002 v2, E2E-DETAIL-006 v2 ; divergence temporaire `mobile` → task-544 sur les cinq derniers
  (décision humaine du 2026-12-18). Suite complète verte à la validation finale (8 859 tests).
- **e2e** : `front/e2e/mss-e2e/specs/functional.e2e.ts`, `support/weda.ts` (`openSidePanelSection` déplie la carte).
  DETAIL-004 v3 étape 3 vue rouge par mutation servie. `/e2e` vert : socle + 7 scénarios, deux voies, parité verte,
  5 divergences listées.
- **Revue** : passage 1 CHANGES REQUESTED (B1 rail sous 1 000 px), passage 2 CHANGES REQUESTED (B2 preuve de parcours
  du rail), passage 3 APPROVED, validation finale APPROVED. Arbitrage humain ouvert : hauteur de l'en-tête.
- **Mesure (règle d'or 5)**, compte rendu de référence à 1 440 px : commandes de l'en-tête 8 → 3 ; endroits de l'état
  de traitement 5 → 1 ; hauteur de l'en-tête 102 → 194 px ; corps visible 663 → 576 px.
- **Sonar** : non joué, aucun fichier analysé. **Contrats** (`contract_impact.py`) : aucun impact.
- **Conventions apprises** : `conventions/e2e.md` (`etat-manuel-ne-prouve-pas-la-regle`).
- **Recette humaine du 2026-12-18 (ko), reprise 3** : R1 titre « Pièces jointes (N) » retiré (`mail-attachment`,
  `role="group"` + `aria-label` avec le nombre, bouton ZIP en fin de rangée) ; R2 liste de suggestions de `mail-tag` en
  `position: absolute` ; R3 `mail-assignee-picker` rétrécissable dans la carte, infobulle `assigneeTitle()` ; R4
  `mail-folder-item` : case réservée de 24 px quand il n'y a pas de menu, compteur poussé à droite, marge des tags
  d'urgence retirée (défaut antérieur, inclus par décision humaine). Catalogue : E2E-DETAIL-004 v4, **E2E-FOLDER-008 v1**
  (angular requis, mobile non applicable). RING-005 adapté sans montée de version. Preuves rouges : specs (R1, R3),
  e2e (R2 26,9 px par mutation, R3, R4 4 px). Revue anticipée passage 6 APPROVED ; `/e2e` vert, socle + 8, 1 flaky
  (DETAIL-004, proxy de dev). PR #418 et 12648 mises à jour.
- **Conventions apprises (reprise 3)** : `conventions/angular.md` (`style-de-composant-absent-sous-vitest`),
  `conventions/e2e.md` (trois trous du filet R2–R4, registre des flaky).
- **Synchronisation 1 du 2026-12-19 (poste)** : la recette du 2026-12-19 s'est arrêtée en code 4, la branche
  client-angular étant en conflit avec task-470, mergée entre-temps. Fusion de `feature/nova-mss-weda-integration`
  (`a108e69f`). Un seul conflit, dans `mail-body.component.html`, sur l'`<iframe>` du PDF d'origine : la mise en forme
  de task-542 est gardée, avec le `data-testid="medical-doc-pdf-frame"` de task-470. Fusion de `develop` dans api-mail
  (`d1c0fa55`), sans conflit, catalogue compris.
  - Build et suites rejoués, au vert : 9 108 tests api-mail, 12 projets de tests côté angular.
  - Revue de la résolution : APPROVED (passage 9).
  - `/sonar` non rejoué.
  - `/e2e` vert : socle + 8 scénarios + 2 apportés par task-470 (DETAIL-007, ATTACH-003).
  - Validation finale (passage 10) APPROVED, puis PR #418 et 12648 mises à jour.
  - `**Reprises**` reste à 3 (`**Synchronisations**: 1`).
- **Cycle** : 3 h 09 min mesurées au total jusqu'à la reprise 3 (`report.sh`, recette comprise), 3 reprises. La
  synchronisation 1 est mesurée à part dans le journal.
- **Mergée le 2026-12-19** après la recette humaine ok : api-mail `46c8fcb1` (PR #418), client-angular `f711f3a4`
  (PR 12648). CI d'api-mail verte sur `develop`, task archivée.

### v0.1 — task-543 : Biologie, les anomalies comptées une fois

- **Repos** : api-mail (catalogue e2e seul), client-angular (weda2).
- **PR** : api-mail #417 ; client-angular (Azure DevOps) #12645, cible `feature/nova-mss-weda-integration`. Label
  `awaiting-human-merge` sur les deux ; elles se mergent ensemble (règle 11).
- **client-angular** (`Client/Angular/front/libs/mss/src/`) :
  - `ui/biology/biology.component.{html,ts,scss}` : pastilles `biology-stat-total` et `biology-stat-abnormal`
    retirées, `totalValues` retiré ; bouton `biology-toggle-abnormal` « Hors norme · N » avec nom accessible calculé
    (`abnormalToggleLabel`) ; compteur d'anomalies de section (`biology-section-abnormal-count`) seulement si la
    section est pliée.
  - `features/mail/components/mail-body/mail-body.component.{html,ts}` : pastille de l'onglet Biologie seulement hors
    de l'onglet Biologie ; `medicalDocumentsWithBiology` mémoïsé par `WeakMap` sur le tableau source.
  - **Défaut antérieur corrigé** (trouvé par la preuve par mutation) : le getter recréait la liste à chaque détection
    de changements, ce qui réinitialisait le `linkedSignal` de pliage du composant enfant ; une section pliée se
    redépliait aussitôt. Test de composant vu rouge, puis correctif.
  - Tests : `biology.component.anomalies.spec.ts` (nouveau), `mail-body.component.spec.ts` (onglet, pliage conservé,
    barre PDF). Vitest mail-body + biology : 90/90 ; `npm test` : 12 projets verts ; `nx build weda2` vert ; ESLint
    0 erreur.
- **api-mail** : `e2e/scenarios.yml`, **E2E-BIO-011 v1** (seed `cr-bio-hprim`, mobile et angular requis), divergence
  temporaire `mobile` → task-544 (décision humaine du 2026-12-17). `ScenarioCatalogTests` 20/20. Suite complète
  verte à la validation finale (8 878 tests, 19 ignorés).
- **e2e** : E2E-BIO-011 (`front/e2e/mss-e2e/specs/functional.e2e.ts`) vu rouge sur le code d'avant et par mutation
  (B1 : section dépliée ; B2 : « Télécharger » de la barre PDF) ; `/e2e` vert, socle + E2E-BIO-011 sur les deux voies,
  parité verte, divergence listée.
- **Revue** : passage 1 CHANGES REQUESTED (B1 négatif sans précondition, B2 barre PDF non testée), reprise 1 ; passage 2
  APPROVED. Arbitrage humain non bloquant ouvert dans les PR : sur un HPRIM, la vue du document porte la même barre et
  le nombre y apparaît deux fois (recommandation : garder).
- **Sonar** : non joué, aucun fichier analysé par Sonar. **Contrats** (`contract_impact.py`) : aucun impact.
- **Conventions apprises** : `conventions/e2e.md` (`filtre-has-relatif`, trou du filet « pliage de l'onglet
  Biologie ») ; `conventions/angular.md` (`liste-recreee-par-un-getter`).
- **Synchronisation 1 du 2026-12-19 (poste)**, après le refus de `/merge` (client-angular en conflit avec task-542) :
  - fusion d'`origin/develop` dans api-mail (`95a65645`, sans conflit) et d'`origin/feature/nova-mss-weda-integration`
    dans client-angular (`556bc23c`). Conflits dans `mail-body.component.html` et `biology.component.html`, résolus en
    gardant les règles de task-543 et la vue de task-542 (`patientInHeader`, mise en forme) ;
  - conflit sémantique avec task-470 : « Télécharger » demande le PDF par l'identifiant de sa pièce. Le test de
    conservation de la barre PDF est adapté (`8938f983`), mutation vue rouge ;
  - api-mail 9 108 tests verts (17 ignorés), client-angular 12 projets verts ; revue de la résolution (passage 4)
    APPROVED ; Sonar non rejoué ; ESLint 0 erreur ; `/e2e` socle + 11 scénarios verts sur les deux voies ;
  - validation finale (passage 5) APPROVED, PR #417 et 12645 mises à jour. `**Reprises**` reste à 1
    (`**Synchronisations**: 1`). Recette à refaire avant le merge.
- **Cycle** : 1 h 23 min mesurées jusqu'à la reprise 1, 1 reprise. La synchronisation 1 est mesurée à part dans le
  journal.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Emplacement | Tasks |
|---|---|---|
| Vue Biologie (weda2) | `Client/Angular/front/libs/mss/src/ui/biology/` | task-543 |
| Corps du message, onglets (weda2) | `Client/Angular/front/libs/mss/src/features/mail/components/mail-body/` | task-542, task-543 |
| Détail d'un message, en-tête (weda2) | `Client/Angular/front/libs/mss/src/features/mail/components/mail-detail/`, `mail-attachment/`, `mail-tag/`, `mail-assignee-picker/` | task-542 |
| Colonne des dossiers et étiquettes (weda2) | `Client/Angular/front/libs/mss/src/features/mail/components/mail-folder-item/` | task-542 |
| Panneau latéral et cartes (weda2) | `Client/Angular/front/libs/mss/src/features/mail/components/mail-side-panel/`, `mail-ring-panel/`, `biology-ack-panel/` | task-542, task-639 |
| Lecture et biologie mobiles | `Client/Mobile/src/app/features/mail/components/`, `Client/Mobile/e2e/specs/functional.spec.ts` | task-544, task-639 |
| Catalogue e2e | `Api/Mail/e2e/scenarios.yml` | task-542, task-543, task-544, task-639 |

---

## Annexe B — Inventaire fonctionnel daté

Au 2026-12-30, quatre fonctionnalités sur deux clients, avec un catalogue commun. Trois sont livrées et la réouverture d'un compte rendu résolu attend la recette.

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | État | Contribution |
|---|---|---|
| task-542 | archived (2026-12-19) | Lecture et panneau de traitement du poste |
| task-543 | archived (2026-12-19) | Compteur et filtrage des anomalies sur le poste |
| task-544 | archived (2026-12-20) | Lecture mobile et levée de six divergences du catalogue |
| task-639 | done | Réouverture d'un acquittement résolu, carte « Traitement » du poste sans répétition |
