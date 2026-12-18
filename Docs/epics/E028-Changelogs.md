# E028 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, backlog, dette
> **Vue produit** : [E028-vue-email-allegee-une-information-un-emp.md](E028-vue-email-allegee-une-information-un-emp.md)
> **Dernière mise à jour** : 2026-12-18

---

## Historique détaillé des changelogs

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
- **Cycle** : 1 h 23 min mesurées, 1 reprise.

---

## Annexe A — Cartographie des briques applicatives

| Brique | Emplacement | Tasks |
|---|---|---|
| Vue Biologie (weda2) | `Client/Angular/front/libs/mss/src/ui/biology/` | task-543 |
| Corps du message, onglets (weda2) | `Client/Angular/front/libs/mss/src/features/mail/components/mail-body/` | task-543 |
| Catalogue e2e | `Api/Mail/e2e/scenarios.yml` | task-543 |

---

## Annexe B — Inventaire fonctionnel daté

*À compléter.*

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | État | Contribution |
|---|---|---|
| task-542 | wip | Vue email du poste : une information, un emplacement |
| task-543 | done | Biologie : le nombre d'anomalies dans le seul bouton « Hors norme · N », sections dépliées sans compteur, pliage conservé |
| task-544 | todo | Vue email mobile : une information, un emplacement ; résorbe la divergence mobile d'E2E-BIO-011 |
