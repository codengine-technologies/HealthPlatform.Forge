# todo-task-576.md — Respecter le budget de production de prescription

**Repos**: client-angular
**Couloir**: forge-5
**Single frontend**: true
**Dependencies**: aucune

## Objectif

L’équipe doit pouvoir produire la version de production de prescription depuis la branche d’intégration `feature/nova-mss-weda-integration` sans dérogation au contrôle de taille. Seul le client Angular est concerné. Le comportement de prescription et les parcours du médecin doivent rester inchangés.

### Ce qui est établi

Le 20 décembre 2026 sur forge-2, la commande du plan de test échoue sur une copie isolée de `origin/feature/nova-mss-weda-integration` à `c36ec06e` et sur task-562 à `ca2b4462`. Dans les deux cas, le total initial brut est de 1,40 Mo, soit 395,79 ko de trop pour la limite de 1 Mo. Le contrôle porte sur la taille brute. La taille de transfert estimée de 270,54 ko ne détermine pas le verdict.

La décision humaine du 20 décembre ne déroge à cet échec que pour task-562. Cette nouvelle tâche est indépendante. L’analyse de la cause et le choix du remède reviennent à /develop. Toute modification du budget requiert une décision humaine explicite et tracée.

## Definition of Done

- [ ] Reproduire le défaut sur l’intégration avant correction et consigner le diagnostic étayé par des mesures.
- [ ] Consigner dans la fiche et la PR les mesures avant et après correction dans des conditions comparables. Pour chaque exécution, relever la révision, la commande, la taille initiale brute, la limite, le dépassement ou la marge et le code de sortie.
- [ ] `prescription:build:production` passe avec le contrôle de taille actif et sans contournement. Le budget reste inchangé sauf décision humaine explicite référencée dans la fiche et la PR.
- [ ] Le build Angular, les tests et les contrôles des projets affectés passent. Le parcours de prescription existant reste utilisable à l’identique.
- [ ] Les preuves et journaux ne contiennent aucune donnée de santé.

## Manual Test Plan

1. Dans une copie propre de la branche d’intégration puis dans une copie de la branche corrigée, ouvrir `Client/Angular/front` et exécuter `npm ci` avec la même version de Node.
2. Exécuter `npx nx build prescription --configuration=production --output-style=static`. Comparer la ligne « Initial total » et le code de sortie aux valeurs publiées. Après correction, la commande doit réussir et la taille respecter la limite.
3. Depuis le même répertoire, lancer `npx nx serve prescription --port=4200`, ouvrir `http://localhost:4200/` et vérifier que l’écran initial se charge comme avant, sans erreur de chargement des ressources. Utiliser uniquement des données fictives si nécessaire.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — contrôle de fabrication du client.
- **Vague Ségur** : hors Ségur — aucune évolution fonctionnelle.
- **Exigences DSR honorées** : non applicable — aucune exigence métier modifiée.
- **INS** : non applicable — aucune identité patient traitée par le build.
- **Authentification PS** : non applicable — aucun changement de connexion.
- **Habilitations** : non applicable — aucun droit modifié.
- **Interop CI-SIS** : non applicable — aucun échange ajouté ou modifié.
- **Tracé PGSSI-S** : non applicable — aucun nouvel acte métier ni changement de rétention.
- **Consentement patient** : non applicable — aucun partage ni accès supplémentaire.
- **Référentiels métier** : aucun changement de terminologie.
- **Hébergement HDS** : non applicable — aucune donnée de santé nécessaire à la mesure.
- **AIPD / impact RGPD** : inchangé — aucun traitement supplémentaire.
- **MSSanté** : non applicable — aucun flux de messagerie.
- **Sécurité et confidentialité** : données fictives uniquement, preuves limitées aux mesures techniques. Aucun changement de chiffrement.

## Branches

> client-angular  basculé : feat/hpf-task-560-couleurs-de-la-charte-lot-7-contacts (task-560 en archived-) → feature/nova-mss-weda-integration @f8779f84

- `client-angular` (pushed, TFS) : fix/hpf-task-576-prescription-budget-de-production — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-576 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 54 s | 1 (52 s) | — | — | client-angular 1B/0T |
| /develop | ok | 7 min 46 s | 6 (1 min 13 s) | 9 (6 min 01 s) | — | client-angular 6B/9T |
| /review-code | ok | 1 min 09 s | — | — | — | — |
| **Total cycle** | | **10 min 50 s** | **7 (2 min 05 s)** | **9 (6 min 01 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×6 (1 min 03 s), restore ×1 (2 min 21 s)

## Develop log

- client-angular seul, aucun contrat DTO ou interop modifié. Commit `7d004a21 fix(prescription): load standalone screens on demand — task-576`.
- Serena : indisponible (MCP absent), repli git grep. frontend-design : sans objet (routes et test uniquement).
- Les imports statiques de l’accueil et de /dev dans app.routes.ts entraînaient les widgets et le point d’entrée @lib/prescription dans le graphe initial (bloc partagé de 1,26 Mo, index différé de 534 octets). loadComponent conserve les mêmes chemins et composants. Les deux écrans deviennent des blocs différés de 11,08 et 5,54 ko. main.ts conserve l’import dynamique de la bibliothèque avant bootstrap pour configurer et enregistrer les widgets. Les blocs communs de 680,11 et 273,78 ko sont donc encore demandés au démarrage. La mesure concerne le budget Angular, sans promesse de gain réseau équivalent.
- Preuve rouge avant correction sur f8779f84 avec app.routes.spec.ts ajouté, npx nx test prescription --output-style=static, 2 échecs attendus sur les composants statiques et 29 succès. Après correction, 31/31 dont résolution des deux vrais composants.
- npm run build vert (weda2 en cache après build du hook), npm test 13/13 cibles (8 en cache puis 12 après formatage). Nx affected sur prescription, build et lint verts en cache après exécution directe, aucune cible stylelint applicable, tests avec couverture verts hors cache. ESLint ciblé vert après autoformatage, spec ignoré par configuration et vérifié par Prettier. tsc --noEmit exige --rootDir . pour inclure les bibliothèques (TS6059 sans cette option), vert avec cette racine.
- Chromium sur la production et sur npx nx serve prescription --port=4200, requêtes métier simulées. Accueil, lien Perfadom, navigation /dev et retour vérifiés sans erreur de script ni de style. Recette métier complète au HAG.
- Passe qualité §Q relue sur le diff (outil natif /simplify absent), aucune simplification appliquée. Contrôles TS et fins de lignes OK. Vert marqué par green.py. DOD vérifiée pour les contrôles exécutables. Suite /review --code.

### Mesures de production

Dans Client/Angular/front, Node 24.24.0, même installation npm ci, même configuration de production, deux builds sans cache Nx. Commande commune `npx nx build prescription --configuration=production --output-style=static`. Budget initial inchangé (alerte à 500 ko).

| Révision | Initial brut | Limite | Écart | Sortie |
|---|---:|---:|---|---:|
| f8779f84 (intégration) | 1,40 Mo | 1 Mo | dépassement 395,79 ko | 1 |
| 7d004a21 (correctif) | 445,64 ko | 1 Mo | marge 554,36 ko | 0 |

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `7d004a21`. Relecteur : reviewer indisponible (outil Claude Agent absent), repli généraliste indépendant Codex via Orca. Serena : indisponible (MCP absent), repli git grep.
- ✅ app.routes.ts (5.1–5.5) conserve chemins, composants, fournisseur et outlet, sans changement de droits, code mort ou nouveau couplage. Seuil conservé, blocs communs toujours demandés avant bootstrap.
- ✅ app.routes.spec.ts (5.6) résout les deux vrais composants. Deux rouges avant puis 31/31. Budget de production vu rouge puis vert. Aucun bloquant, suggestion ou arbitrage.
- Règles 1b et 1c sans objet, aucun endpoint ni parcours médecin modifié. Pas de changement du catalogue.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
