Résolu — A, test E2E-ATTACH-003 adapté sans fetch dans la page, CSP inchangée (décision humaine du 2026-12-16)

> L'humain choisit l'option A : une reprise limitée au test E2E-ATTACH-003 du client mobile. Le test relit l'aperçu PDF
> côté Playwright, sans `fetch` dans la page, et garde ses deux vérifications (type `application/pdf`, début `%PDF-`).
> La CSP de task-469 reste inchangée. La forge rejoue E2E-ATTACH-003 seul, puis `/e2e` sur les deux clients, la
> validation finale, et ouvre les PR. Rien d'autre n'entre dans cette reprise.

# task-470 — `/e2e` rouge après la synchronisation : la CSP de task-469 bloque le contrôle du test E2E-ATTACH-003 (mobile)

**Étape** : `/e2e task-470`, après la reprise 7 (synchronisation, décision humaine du 2026-12-16).
**Couloir** : forge-3. **Reprises** : 7.
**État** : la task est en `wip-`. Aucune PR n'est ouverte et rien n'est mergé. Les trois branches sont synchronisées
et poussées (api-mail `ffee334f`, client-mobile `7abe9b9d`, client-angular `8b7d894f`).

## Ce qui est fait (reprise 7)
- Fusion des branches d'intégration dans les trois dépôts, avec les deux conflits résolus en gardant les deux comportements.
- Le scénario est renommé `E2E-ATTACH-003` dans le catalogue, les deux clients et `conventions/e2e.md`.
- Les trois suggestions de test de la revue finale sont appliquées. Leurs bornes sont prouvées par mutation.
- Les suites des trois dépôts sont vertes après la fusion. `contract_impact` ne signale aucun impact.
- `/review --code`, passage 9 : **APPROVED**.
- `/sonar` : Quality Gate OK, couverture du nouveau code 97,3 %, aucun nouvel incident.
- `/lint-angular` et `/lint-mobile` : 0 erreur.

## Le blocage
- `/e2e` : la voie Angular est verte. La voie mobile est **rouge** sur `E2E-ATTACH-003`, aux deux essais. La parité
  est verte. Détail dans le `## E2E log` du task file.
- Erreur : `page.evaluate: TypeError: Failed to fetch` (`Client/Mobile/e2e/specs/functional.spec.ts:2491`). Le test
  relit, dans la page, l'URL `blob:` de l'aperçu PDF pour vérifier qu'elle est typée `application/pdf` et commence par
  `%PDF-`.
- Cause : la fusion a apporté la Content-Security-Policy de task-469 (`src/index.html`, commit `4bd51b5`), dont la
  directive `connect-src` n'autorise pas `blob:`. Le navigateur refuse donc ce `fetch`. L'écran, lui, affiche le cadre
  PDF : `frame-src` autorise `blob:`, et l'assertion « le PDF s'affiche » passe juste avant.
- Nature : **régression du test, née de la synchronisation**. La CSP bloque le moyen de contrôle du test, pas le
  parcours du médecin. Ce test était vert avant la fusion.
- `/e2e` est en lecture seule, et la reprise 7 était limitée à la synchronisation : la forge n'a rien corrigé.

## Options
- **A (recommandée)** : une reprise limitée à ce test. Le test mobile lit l'aperçu **sans `fetch` dans la page**, par
  exemple en relisant dans le contexte Playwright le contenu du cadre ou la réponse réseau du PDF. La CSP de task-469
  reste inchangée. La forge rejoue ensuite E2E-ATTACH-003 seul, puis `/e2e` sur les deux clients, la validation
  finale, et ouvre les PR.
- **B** : ajouter `blob:` à la directive `connect-src` des trois variantes de `index*.html` du client mobile. Le test
  reste tel quel, mais la CSP de task-469 s'assouplit pour tout script de l'application : c'est un choix de sécurité,
  qui revient à l'humain.
- **C** : l'humain corrige lui-même le test sur `fix/hpf-task-470-…` (client-mobile), puis relance `/e2e task-470`.

---

Résolu — A, reprise limitée à la synchronisation (décision humaine du 2026-12-16)

> L'humain choisit l'option A. La forge fusionne les branches d'intégration et résout les deux conflits en gardant les
> deux comportements (l'aperçu HPRIM de task-534 et le blob typé de task-470). Elle renomme le scénario de task-470
> en `E2E-ATTACH-003`, et task-535 garde `E2E-ATTACH-002`. Elle applique les trois suggestions de test de la revue
> finale. Elle rejoue ensuite les suites, `/review --code`, `/e2e` et la validation finale, puis ouvre les PR. Rien
> d'autre n'entre dans cette reprise.
