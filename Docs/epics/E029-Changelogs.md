# E029 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, responsables du suivi et de la maintenance
> **Vue produit** : [Vue messagerie de weda2](E029-vue-messagerie-de-weda2-charte-clavier.md)
> **Dernière mise à jour** : 2026-12-19

---

## Historique détaillé des changelogs

### v0.1 — task-552 — Sélecteur de boîte en tête des dossiers

[api-mail #419](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/419) et [client-angular #12692](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12692) portent le label `awaiting-human-merge`. Recetter séparément de task-549, qui intervient sur les mêmes styles.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/features/mail/`, `mss-mail.component.html` projette le sélecteur dans `mail-folder-list`. Suppression de l’en-tête et de sa règle de style. À 1 440 × 900 px, la hauteur utile de chaque panneau de liste et de lecture passe de 777,31 à 812 px.
- Dans `ui/mailbox-switcher/`, le bouton natif affiche l’adresse et le chevron. Le titre et le nom accessible conservent l’adresse complète à 240 px de largeur de colonne. Les boutons d’actualisation et de création restent visibles.
- La carte suit le bouton quand un bandeau apparaît. Après rendu, `afterEveryRender` mesure la carte ouverte pour limiter ses dimensions à l’espace restant. Le défilement interne donne accès à la dernière action.
- Seul `Api/Mail/e2e/scenarios.yml` change côté API. Aucun changement de contrat, de dépendance NuGet, de route ou d’habilitation. Contrôle sans impact sur les trois consommateurs.

#### Preuves et limites

- Trois tests de composant rouges avant modification, puis 19 tests ciblés réussis. Build weda2 et suite Angular verts sur 12 cibles, dont 9 en cache. ESLint sans erreur ni nouvel avertissement sur les lignes ajoutées.
- Côté API, 9 106 tests réussis, dont 1 582 d’intégration, 19 ignorés. Sonar ignoré car seul le catalogue YAML change.
- `front/e2e/mss-e2e/specs/functional.e2e.ts` adapte le repère d’écran de `E2E-SETTINGS-007` et `E2E-WEDA-004`. Le nouveau scénario `E2E-MAILBOX-008` v1 est requis sur Angular. La présentation mobile ne comporte pas cette colonne.
- Deux reprises après revue. Sur la première version, un bandeau tardif décale le bouton de 41 px. Avec le premier correctif privé de la règle `@supports`, seuls 75,39 % de la carte restent visibles à 400 px de haut. Les deux contrôles passent sur la version corrigée. Prévention consignée dans `conventions/e2e.md`.
- Socle et nouveau scénario exécutés sur api-mail `33483ace`, Angular `7302e007` et mobile `6bae283b`. Trois tests Angular et un test mobile réussis au premier essai, parité verte et aucune quarantaine.
- Après synchronisation sans conflit, empreintes des correctifs identiques. Builds, 20 tests du catalogue, TypeScript E2E et suite Angular vérifiés sur `955b6567` et `f1f2aeb8`. Les parcours E2E n’ont pas été rejoués après cette synchronisation.

---

## Annexe A — Cartographie des briques applicatives

*À compléter.*

---

## Annexe B — Inventaire fonctionnel

*À compléter.*

---

## Annexe C — Tâches contribuant à cet EPIC

| Tâche | Contribution | État et références | Règles clôturées |
|---|---|---|---|
| task-546 | Navigation, ouverture et sélection au clavier, noms accessibles et focus visible | En cours | Aucune |
| task-549 | Charte Weda pour la liste, les dossiers et la structure de page, contrôle des jetons | En cours | Aucune |
| task-552 | Sélecteur en tête des dossiers et scénario E2E-MAILBOX-008 v1 | Recette humaine, api-mail #419 et client-angular #12692 | Aucune |
