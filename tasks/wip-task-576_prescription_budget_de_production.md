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
