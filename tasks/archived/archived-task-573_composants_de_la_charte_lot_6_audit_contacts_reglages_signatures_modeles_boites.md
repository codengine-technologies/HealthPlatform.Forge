# todo-task-573.md — Composants de la charte, lot 6 : journal d'audit, contacts, réglages, signatures, modèles, boîtes — et fin de la liste d'attente

**Repos**: client-angular
**Reprises**: 1
**Couloir**: forge-1
**Dependencies**: task-566 et task-567 (mergées : mesures), task-569, task-570, task-571, task-572 (mergées : cette task retire la liste d'attente)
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
  | `features/audit/components/audit-filter/` | 2 | 5 | 3 | — | — |
  | `features/audit/components/audit-list/` | 7 | — | — | — | — |
  | `features/audit/components/audit-timeline/` | 3 | — | — | — | — |
  | `features/contacts/` | 14 | 4 | — | 1 | 22 |
  | `features/settings/` | — | 10 | — | — | 4 |
  | `features/signatures/` | 1 | — | — | — | 7 |
  | `features/templates/` | 5 | — | — | 1 | 12 |
  | `features/mailbox-management/` | — | 1 | — | — | 7 |
  | `features/mailbox-select/` | — | 1 | — | — | 2 |
  | `features/pending-sends/` | — | — | — | — | 7 |
  | `ui/error-reference/` | 1 | — | — | — | — |
  | `core/utils/` | — | 3 | — | — | — |
  | **Total** | **33** | **24** | **3** | **2** | **61** |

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
5. **Le garde-fou** : les fichiers du lot sortent de la liste d'attente, qui est alors **vide** et retirée. Seule la
   liste des exceptions reste, chacune avec sa raison. L'entrée `composant-natif` de `conventions/angular.md` le dit.
6. **Hors périmètre** : couleurs, tailles et mesures (séries précédentes), libellés, et les fichiers des autres lots.

## Definition of Done

- [x] Build passes : `nx build weda2` (0 erreur)
- [x] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [x] Liste d'attente du test « composants natifs » retirée ; seules restent les exceptions, chacune avec sa raison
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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis les pages Journal d'audit, Contacts, Réglages, Signatures, Modèles et Gestion des boîtes.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Journal d'audit** : filtres (champs, listes, dates).
2. **Contacts** : formulaire, import, Annuaire Santé.
3. **Réglages**, **Signatures**, **Modèles**, **Boîtes**.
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

> api-mail        basculé : fix/hpf-task-578-envoi-de-brouillon-un-corps-illisible-ne (task-578 en done-) → develop @56088339

- `client-angular` (pushed, TFS) : feat/hpf-task-573-composants-de-la-charte-lot-6-audit — depuis feature/nova-mss-weda-integration @3db75cc9

## Timings

*(généré par `tools/timing/report.sh --task task-573 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 44 s | — | — | — | — |
| /develop | ok | 8 min 32 s | 5 (3 min 03 s) | 26 (1 h 09 min) | — | client-angular 5B/26T |
| /review-code | ok | 54 s | — | — | — | — |
| /lint-angular | ok | 6 min 53 s | 1 (31 s) | 1 (3 min 23 s) | — | 1 itération(s), client-angular 1B/1T |
| /lint-mobile | skipped | 0.4 s | — | — | — | aucun changement mobile |
| /e2e | ok | 3 min 08 s | — | — | — | e2e ×2 (2 min 30 s) |
| /review | ok | 40 s | — | — | — | — |
| /tech-writer | ok | 1 min 01 s | — | — | — | — |
| **Total cycle** | | **22 min 55 s** | **6 (3 min 34 s)** | **27 (1 h 13 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×13 (5 min 08 s)

## Develop log

- Serena : indisponible (serveur absent de la session), repli git grep.
- frontend-design : appliqué (audit, contacts, réglages, signatures, modèles et référence d’erreur).
- Garder la disposition et les libellés. Distinguer recherche principale, actions secondaires et suppression avec les variantes Weda.
- Conserver les groupes de réglages et d’adresses, le trajet Tab et les flèches. Transmettre les noms aux contrôles intérieurs.
- Garder les sélecteurs de fichier et de date quand Weda ne couvre pas le clavier ou la validation.
- Périmètre vérifié sur la base intégrée, 55 contrôles dans 8 gabarits. Les mentions dans `core/utils` et dans les deux écrans de boîtes sont des commentaires. Aucun fichier gelé touché. Aucun contrat, DTO ou interop modifié.
- Garde-fou sans liste d’attente. 51 contrôles remplacés, 4 exceptions du lot (dates du journal et du début du suivi, sélection vCard). Les deux zones de texte restent natives.
- Tests avant migration, 21 échecs sur 245, dont le garde-fou, l’ouverture des signatures et des modèles, le journal et le bouton Copier. Le premier montage du test Contacts cliquait aussi sur le favori au lieu de sa ligne, corrigé en ciblant les seuls hôtes Weda. Les commandes Vitest parties de front sans découvrir de specs ne servent pas de preuve. Le ciblage correct est `npx vitest run --root libs/mss`.
- Premier build refusé sur l’import de ButtonIconComponent, corrigé avec le chemin des autres écrans MSS puis build vert. Prévention dans `conventions/angular.md`.
- Les tests de refus immédiat et de deux réponses rapprochées ont montré une double sélection sur l’accès assistant. Le rendu applique désormais le niveau retenu par le parent. Les 248 tests ciblés sont passés après correction, avant ajout des derniers cas.
- Playwright a détecté le sélecteur natif du filtre de réception. Remplacé par le groupe nommé et ses radios, y compris dans le test de panne avec vérification positive au réessai.
- Preuve unitaire par mutation groupée sur les huit gabarits. Les liaisons de clic, sélection et saisie débranchées ont provoqué 38 échecs dans 10 fichiers de tests (250 tests lancés), dont les boutons de pagination, l’export, la fermeture et la copie, les adresses, les réglages et l’ouverture de fiches. Diff restauré à l’identique puis suite verte.
- Noms vérifiés sur les contrôles rendus ou leurs attributs transmis. Journal — Recherche, Message-ID, Personne (RPPS), Période, Action, Statut, Rechercher, Réinitialiser, Première page, Page précédente, Page suivante, Dernière page, Fermer, Copier cette trace. Contacts — Importer ou exporter le carnet, Plus d’actions, Retirer l’étiquette suivie du nom, Copier l’adresse suivie de l’adresse, Adresse par défaut, Étiquettes. Réglages — Filtre de réception (Tous, Lus, Non lus), Anneau de traitement, Icône classique, niveaux d’accès de l’assistant, seuils par ligne et colonne. Signatures et modèles — intitulé de fiche, Générer avec l’IA, exemples, catégories et champs. Erreur — Copier puis Copié.
- Playwright Angular, montage `node e2e/mss-e2e/run.mjs --serve-only`, ciblage par `npx playwright test --grep` sans retry. 26 scénarios verts après rejeu ciblé. E2E-AUDIT-001 à 002, E2E-CONTACT-002 à 005, E2E-COMPOSE-004, E2E-SETTINGS-001 à 008, E2E-RING-004, E2E-SIGNATURE-001, E2E-MAILBOX-001 à 008, E2E-ERROR-001. Pas de scénario autonome de modèles au catalogue Angular, couverture par tests de composants.
- Premier passage 24/26. Outre le sélecteur SETTINGS-001, MAILBOX-008 a mesuré 195,82 px pour 196 attendus. Les 11 scénarios rejoués ont réussi sans modifier ce seuil ni le menu des boîtes. Le premier démontage a signalé un délai de 3 min, les six ports étaient libres et les conteneurs de test absents.
- Mutations Playwright suivies d’un rejeu des cinq tests après restauration. AUDIT-002 sans sélection clavier échoue sur « 3 jours ». SETTINGS-005 sans clic sur la flèche et SETTINGS-008 sans appel de changement du niveau échouent sur la réponse d’enregistrement. La première mutation de CONTACT-004 échouait trop tard (aperçu) et SETTINGS-004 était encore vert. Reprise isolée après recompilation, sans lien du menu puis sans nom du groupe. CONTACT-004 ne trouve plus le focus sur Exporter après Tab, SETTINGS-004 lit zéro choix au lieu de trois après réessai.
- Repos touchés — client-angular. Aucun changement de DTO ou d’interop, aucune publication. 37 fichiers dont les tests, les feuilles de style et la directive radio partagée par Contacts et Réglages.
- Commit Angular poussé sur TFS — `9a31c7ef` feat(mss) commandes Weda du journal, des contacts et des réglages — task-573.
- Build weda2 et suite complète verts. 13 cibles Nx, 13 524 tests réussis, zéro échec. Dernière passe, 2 929 tests mss-lib exécutés et 12 cibles en cache, dont ins sans fichier de test. Vérification TypeScript e2e et stylelint mss-lib verts. ESLint relancé sur les 37 fichiers, 0 erreur, 37 avertissements dont 27 fichiers ignorés.
- Passe qualité (/simplify) — outil natif Claude absent. Relecture manuelle du réemploi, de la simplicité, du coût et du niveau d’abstraction. Réemploi de MssControlDirective et MssMenuDirective, gestion clavier radio commune, traitement des listes limité au journal. Aucun nettoyage supplémentaire. Contrôles mécaniques des minuteries, UID, dossiers et fins de lignes sans résultat.
- DOD vérifiée sur 7/8 points, socle réservé à /e2e. Vert marqué par Tools/green/green.py. Étape suivante /review task-573 --code.

### Reprise 1 après /review

- B1. Essai Playwright local sur les vrais composants avec fiches de test. Avant, noms rgb(14,14,14) et objet rgb(53,53,53) sur rgb(54,65,92). L’assertion de couleur échoue dans les deux écrans. Après retrait des trois couleurs imposées, les trois textes héritent du blanc calculé du bouton sélectionné. Les deux vérifications passent. Sonde temporaire retirée.
- B2. Le test unitaire « retient Erreur après E puis Tab sur Statut fermé » recevait undefined au lieu de false au clic sur Rechercher. Le sélecteur fermé applique la frappe par préfixe et les flèches, Weda garde la main une fois ouvert. Test vert et contrôle Playwright du statut et des noms des champs vert.
- B3. Le test « une adresse répétée ne coche qu’une ligne » trouvait deux radios cochées. Le rang désigne désormais la ligne et l’adresse envoyée est calculée depuis cette ligne. Sélection de la copie, modification, suppression avant cette ligne et retrait de la ligne choisie vérifiés, un seul choix actif à chaque étape.
- B4. Les deux tests Contacts passent. Débranchement isolé de la suppression, la confirmation ne reçoit aucun appel. Débranchement isolé d’Annuler, le choix reste affiché. Après restauration, le test vérifie la suppression confirmée par identifiant et l’autre la fermeture sans navigation.
- Relecture des appelants par git grep, notamment création, édition, comparaison des modifications et sauvegarde des adresses. Prévention ajoutée à `composant-natif` dans conventions/angular.md. Passe qualité manuelle et vérifications mécaniques, aucun autre changement.
- Commit client-angular poussé `4a8fdc8e`. 135 tests ciblés, puis 9 parcours sans nouvel essai (E2E-COMPOSE-004, CONTACT-002 à 005, AUDIT-001 et 002, SIGNATURE-001, MAILBOX-006). Build weda2 vert, suite complète verte, 13 527 tests dont 2 932 mss-lib, 4 projets exécutés et 9 en cache. ESLint sur les 37 fichiers, 0 erreur, 37 avertissements dont 27 ignorés. Stylelint mss-lib vert. Vert marqué sur le commit poussé.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : reviewer indisponible (type Claude absent dans Codex), repli agent généraliste indépendant. 37 fichiers relus à 9a31c7ef. Serena : indisponible, repli git grep.
- Règle 1b sans objet, aucun endpoint changé. Parcours inchangés au catalogue. Preuves rouges de la période (AUDIT-002), du menu (CONTACT-004) et des réglages (SETTINGS-004, 005 et 008) au Develop log.
- Pagination, chronologie, réglages, menus, référence d’erreur et garde-fou conformes. Analyse des contrats, lectures tolérantes préexistantes sans effet.
```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

#### À corriger par la reprise

- B1. Signatures et modèles, texte projeté trop sombre sur la fiche sélectionnée (rapports 1,90 et 1,21). Hériter de la couleur du bouton et vérifier les couleurs calculées dans le navigateur.
- B2. Journal, Statut fermé. E puis Tab abandonne Erreur. Rétablir la sélection par frappe, vérifier le filtre émis après Rechercher.
- B3. Contacts, la même adresse recopiée coche deux radios. Une seule ligne par défaut doit rester cochée après saisie, sélection et suppression.
- B4. Contacts, tester la suppression confirmée et l’annulation du choix d’adresse sans navigation. Débrancher séparément les deux actions pour prouver le rouge.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

- client-angular : approved at 4a8fdc8e22d69255a6dc94769ae1177dc55c75a8
- Relecteur : reviewer indisponible (type Claude absent dans Codex), repli agent généraliste indépendant. Serena : indisponible (serveur serena-angular absent), repli git grep.
- Sept fichiers et appelants relus depuis 9a31c7ef. B1 à B4 corrigés, aucune récidive, aucun bloquant ni arbitrage humain. Vérification du statut false jusqu’au service et du rang de l’adresse de l’ouverture à l’enregistrement.
- Règle 1b sans objet, aucun endpoint changé. Catalogue inchangé, tests renforcés sur les mêmes parcours. Preuves rouges relues au Develop log.
```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```
- Les trois montages de développement ont signalé le délai de démontage à 3 minutes. Contrôles effectués après arrêt, les six ports sont libres, aucun conteneur de test résiduel.

### Passage 3 (validation finale) — APPROVED

- client-angular : approved at 4a8fdc8e22d69255a6dc94769ae1177dc55c75a8. Aucun diff depuis la revue anticipée. Branche et base d’intégration à jour.
- Build + tests : vert de /develop réutilisé (4a8fdc8e), marqueur vérifié. DOD 8/8. Règle 1b sans objet. Socle et parité vérifiés sur les deux rapports exécutés. Contrats, aucun impact pour api-mcp, client-mobile ni client-angular.
- Sonar sans objet, api-mail inchangée. Recette des écrans et fusion réservées à l’humain.

## Lint log

- Mode A. Base origin/feature/nova-mss-weda-integration à 3db75cc9, périmètre lint MSS. Nx affected a contrôlé quatre projets malgré le filtre, donc repli task-367 avec nx run-many sur mss, mss-lib et mss-e2e. ESLint JSON et correcteur sur les 37 fichiers de la tâche. Aucun changement de code.
- Les 37 avertissements sont identiques avant et après. 27 fichiers ignorés, 4 longueurs de fichier, 5 exemples JSDoc manquants, 1 complexité hors des lignes ajoutées. Aucun correctif manuel.
- Deux builds affectés verts dont weda2 en cache, sans restriction de périmètre. Tests avec couverture sans cache, 5 624 tests dans quatre projets, zéro échec, zéro omission. Vert complet de /develop inchangé.

| Itération | Erreurs avant | Après | Avertissements avant | Après | Build | Tests |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 37 | 37 | ✅ | ✅ |

## Lint mobile log

- skipped — no mobile change

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-angular touché | ✅ jouée avec angular | 1 vert | 2 min 30 s |
| angular | client-angular touché | ✅ jouée avec mobile | 2 verts | 2 min 27 s |

- Montage partagé 94 s. Suites mobile 43 s et Angular 52 s, parité 0,7 s chacune, démontage commun 1,9 s.
- Catalogue `Api/Mail/e2e/scenarios.yml` sur develop à 56088339, identique à origin/develop. Mobile cf4ec4d8, Angular 4a8fdc8e.
- Aucun test instable, aucune quarantaine, aucune divergence ouverte sur le socle. Aucun nouveau parcours. Écran Modèles couvert par tests de composants et sonde de rendu.
- Démontage complet. Le lanceur Angular signalait le port 4200 occupé à sa sortie. Après arrêt commun, les six ports sont libres et aucun conteneur e2e ne subsiste.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12731 [completed]

## Merged

- **Date** : 2026-12-21, `/merge task-573 --i-tested` (validation humaine attestée).
- **client-angular** : PR 12731 complétée (squash) sur `feature/nova-mss-weda-integration` → `bf95153e`. Branche source supprimée sur TFS.
- **Garde-fous** : nuit e2e du 2026-12-21 verte ; PR `active`, `mergeStatus=succeeded`, label `awaiting-human-merge`.
- **CI `develop`** : sans objet (aucun dépôt GitHub dans la task).
- **Staging** : aucune branche staging sur `client-angular`.
