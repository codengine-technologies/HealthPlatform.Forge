**Résolu (2026-12-23, décision humaine) : option 1.** Les deux tests `mss-lib` sont corrigés sur la branche d'intégration `feature/nova-mss-weda-integration` (commit `e0909e7b`, diff relu par l'humain avant push : nom du jeton à la place de `#151b6c` dans le commentaire de `chat-bubble.component.scss`, `[ariaLabel]` sur l'entrée « Bio à acquitter » de `mail-list` ; suite `mss-lib` 2963 verts). Reprendre `/review task-601` : synchroniser avec l'intégration, rejouer build + tests, puis ouvrir les PR.

# Question — task-601 : suite `mss-lib` rouge sur la branche d'intégration de client-angular

**Étape** : `/review task-601` (validation finale), étape 3 — `npm test` dans `Client/Angular/front`.
**Couloir** : forge-4. **Date** : 2026-12-23.

## Constat

`nx run-many -t test` : 12 projets verts, **`mss-lib` rouge** — 2 échecs, 2961 réussis.

1. `libs/mss/src/design-tokens.spec.ts` — « refuse les couleurs hexadécimales et rgba dans les feuilles SCSS » :
   `features/mail/components/mail-conversation/chat-bubble.component.scss:63 #151b6c`.
2. `libs/mss/src/features/mail/mail-button-names.spec.ts` — « les commandes sans texte fixe ont un nom accessible
   explicite » : `mail-list showPendingBiology()`.

## Résultat sur la branche d'intégration

Les deux échecs viennent de `origin/feature/nova-mss-weda-integration` (tête `9ebb7631`), pas de la task :

- la branche de la task n'y ajoute qu'un fichier, `front/e2e/mss-e2e/specs/functional.e2e.ts` (scénarios e2e) ;
- `chat-bubble.component.scss` vient de `4bcf114a` (« conversation — bulle de l'interlocuteur aux couleurs du
  design system ») ; le bouton `showPendingBiology()` sans nom accessible vient de `9ebb7631` (« traitements de la
  liste et « Bio à acquitter » dans un menu « ⋯ » »), commits du 2026-12-23 ;
- les deux tests lisent ces fichiers, identiques sur la branche d'intégration et sur la branche de la task : ils y
  échouent donc de la même façon.

La règle de `/review` (étape 3) interdit d'ouvrir les PR sur une suite rouge, même rouge sur la branche
d'intégration. Aucune PR n'est ouverte ; la task reste en `wip-`.

## État du reste de la task

- api-mail : build + suite complète verts (vert marqué). client-mobile : build vert, 2602 tests verts (vert marqué).
- weda2 : `nx build weda2` vert.
- Revue de code : APPROVED (passage 3, après 2 reprises sur la solidité d'E2E-FOLDER-009).
- `/e2e` : vert sur les deux clients (socle + E2E-FOLDER-009, E2E-TRIAGE-002), parité verte.

## Décision demandée

1. **Corriger ces deux tests sur la branche d'intégration** (hors task), puis relancer `/review task-601` : la
   branche de la task rattrapera l'intégration à l'étape 8. *Recommandation de la forge.*
2. **Les corriger dans task-601** (couleur par jeton du design system, nom accessible du bouton) : la forge élargit le
   périmètre et relance `/develop task-601 --reprise`.
3. **Ouvrir les PR malgré la suite rouge**, sur décision humaine écrite dans le task file.
