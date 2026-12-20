# todo-task-569.md — Composants de la charte, lot 2 : recherche

**Repos**: client-angular
**Couloir**: forge-1
**Dependencies**: task-562 (mergée : mesures), task-568 (mergée : garde-fou)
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
  | `features/mail/components/mail-search/` | 5 | 7 | 1 | — | 2 |
  | `features/mail/components/mail-search-bulk/` | 3 | 1 | — | — | 2 |
  | `features/mail/components/mail-search-history/` | 2 | — | — | — | — |
  | `features/mail/components/mail-search-results/` | 4 | — | — | — | 1 |
  | `features/mail/components/mail-search/mail-search-patient-picker/` | 2 | 1 | — | — | — |
  | `features/mail/components/mail-search/mail-search-sender-picker/` | 2 | 1 | — | — | — |
  | **Total** | **18** | **10** | **1** | **0** | **5** |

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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`, la recherche.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Recherche** : champ, critères (patient, expéditeur, dates), historique.
2. **Résultats** et **actions en masse**.
3. Au clavier (Tab, Entrée, Espace), chaque bouton et champ du lot s'atteint et s'active comme avant ; son focus est visible.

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

> api-mail        basculé : fix/hpf-task-581-faux-fournisseur-ia-e2e-compter-les (task-581 en done-) → develop @56088339
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Journal de début préservé et fusionné par lane.sh claim. Dépendances archivées.

- `client-angular` (pushed, TFS) : feat/hpf-task-569-composants-de-la-charte-lot-2-recherche — depuis feature/nova-mss-weda-integration @1b790ec2

## Timings

*(généré par `tools/timing/report.sh --task task-569 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 03 s | — | — | — | — |
| /develop | ok | 18 min 10 s | 7 (3 min 08 s) | 16 (28 min 51 s) | — | client-angular 7B/16T |
| /review-code | ok | 6 min 18 s | — | — | — | — |
| /lint-angular | ok | 6 min 19 s | 1 (28 s) | 1 (3 min 03 s) | — | 1 itération(s), client-angular 1B/1T, 0 erreur, aucun avertissement sur les lignes ajoutées |
| /lint-mobile | skipped | 0.4 s | — | — | — | aucun changement mobile |
| /e2e | ok | 3 min 00 s | — | — | — | e2e ×2 (2 min 36 s), socle joué, mobile 1/1, angular 2/2, parité verte |
| /review | ok | 31 s | — | — | — | APPROVED, client-angular #12717 awaiting-human-merge |
| /tech-writer | ok | 0.8 s | — | — | — | E029, task-569 intégrée |
| /merge | ok | 4.4 s | — | — | — | — |
| **Total cycle** | | **36 min 28 s** | **8 (3 min 36 s)** | **17 (31 min 54 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×11 (4 min 05 s)

## Develop log

- Serena : indisponible (serveur MCP absent), repli git grep.
- frontend-design : appliqué (recherche, sélecteurs, historique, résultats, actions groupées).
- Conserver la barre, le panneau de critères et le pied d’action dans leur ordre actuel. Utiliser ds-input et ds-select pour les critères, ds-checkbox pour la sélection.
- Distinguer les filtres actifs par la variante Weda et la coche. Réserver ds-button-icon aux retraits et garder les noms accessibles sur les boutons intérieurs.
- Garder les jetons d’espacement du panneau et les contraintes de largeur des textes longs. Vérifier les dates et le focus clavier.
- Périmètre client-angular uniquement. Aucun DTO, paquet, endpoint ou parcours métier modifié. Six gabarits sortis de la liste d’attente. Seules exceptions, les deux dates Du et Au. Les masques texte de ds-input-date et ds-input-date-calendar ne reproduisent pas les flèches par segment et gardent la dernière date complète en cas de saisie partielle.
- Test-first. Le premier appel Vitest depuis front n’a trouvé aucun test et ne compte pas. Avec --root libs/mss, 41 échecs sur 166 avant migration, dont le garde-fou, le clavier de la case et les boutons de l’historique. Puis 166 réussites. Échap dans ds-select fermait les critères en même temps que les options, constaté en ajoutant un test dédié avant correction.
- Mutations temporaires des liaisons, retirées avant validation. Retrait des actions de filtre, choix, historique, affinage, relance, patient et proposition groupée, 33 échecs. Retrait des liaisons de saisie et de retrait, des critères avancés et de la sélection globale, 35 échecs dont Échap. Retrait de la saisie principale et des sélecteurs, 54 échecs. Retrait isolé de la période, des retraits d’expéditeurs, de la relance des échecs et de la fermeture du bilan, 8 échecs. Les tests de la liste traversent les vrais composants de résultats et d’actions groupées.
- Contrôle Playwright complémentaire sous Chrome sur le banc. Noms vérifiés sur les contrôles intérieurs : « Rechercher dans les messages… », Patient, Expéditeurs, De, À ou Cc, Objet, Type de document, Nom de pièce jointe, Du, Au. Chaque filtre a un nom, Non lus change d’état avec Espace et Entrée. Focus de la loupe sur la saisie, choix dans le panneau CDK sans fermeture, Échap ferme les options puis les critères. Aucun débordement horizontal du corps, des rangées, de la grille ni du pied à 1440, 1024 et 768 px.
- Noms vérifiés aussi par les gabarits et les tests. Filtres Non lus, Importants, Pièces jointes, Documents médicaux, Biologie, Biologie anormale. Périodes Aujourd’hui, 7 derniers jours, 30 derniers jours, 3 derniers mois. Historique Effacer et libellé avec heure relative. Suggestions par libellé, détails et adresse selon le rôle. Retirer le patient, Retirer l’expéditeur, Retirer suivi du nom, Retirer le critère suivi du libellé. Résultats avec libellé de filtre, patient et détails, Réessayer. Tout sélectionner, Confirmer, Annuler, Réessayer les échecs, Fermer le compte rendu.
- Playwright Angular sur le banc --serve-only, sans retries. E2E-INBOX-001, E2E-SEARCH-001, 002, 003, 004, 005, 006, 007, 008, 009, 010, 012 et 015 verts au dernier passage. Premier passage à 12/13, attente de réponse de SEARCH-002 expirée à 20 s, rejeu isolé vert sans changement. SEARCH-012 vu rouge après débranchement de checkedChange sur la sélection globale (proposition de sélection de tous les résultats absente), puis vert après restauration. Adaptation de sélecteurs uniquement, aucun parcours créé ou versionné.
- 27 contrôles remplacés sur 29, dont 18 boutons, sept champs texte, une case et une liste. Les identifiants de champ ciblent les vrais éléments input. Dépendances inchangées. Aucun changement de DTO ni d’interop.
- Commits client-angular poussés. 3e2140bb pour les composants de recherche, 119b444b pour la passe qualité (/simplify, revue manuelle dans Codex, retrait d’un import inutilisé du sélecteur d’expéditeurs).
- Build weda2 et npm test réussis avant et après cette passe. Dernière suite sur 13 projets dont 9 en cache Nx, 2 833 tests MSS verts. Compilation TypeScript e2e réussie, ESLint ciblé et Stylelint MSS sans erreur. Vérification du push réussie. Le démontage du banc interactif a signalé un délai de 3 min sur un processus déjà terminé, ports libres et aucun conteneur de messagerie résiduel.
- DoD vérifiée à 7/8, socle à jouer. Marqueur vert client-angular 119b444b par Tools/green/green.py. Suite /review task-569 --code.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at 119b444b. 25 fichiers, 0 bloquant, aucune reprise ni décision humaine requise.
- Relecteur indépendant reviewer (claude-opus-5-5 via Claude Code en lecture seule). Premier examen incomplet, commande Bash composée refusée. Seconde lecture sur le diff Git intégral et les références, sans refus. Serena : indisponible (outils MCP serena-angular non chargés dans cette session de relecture), repli git grep.
- ✅ Recherche, sélecteurs, historique, résultats, actions groupées, styles et garde-fou. Appelant de la loupe préservé. Tests sur les vrais contrôles, preuves rouges par débranchement dont SEARCH-012. Règle 1b sans objet côté API. Aucun changement de parcours ni de catalogue. Socle à jouer.
- ⚠️ Suggestions non bloquantes. Contrôler la largeur des entrées longues dans l’historique à la recette. Couvrir le double clic extérieur successif quand la liste des types est ouverte. Signaler dans la PR le texte d’attente utilisé si le libellé d’une suggestion de patient est nul. Les états ARIA restent sur les hôtes et sur les contrôles selon la convention de task-568.
- Contrats vérifiés par contract_impact.py (code 0, avertissements de lecture tolérante sans effet).
    api-mcp        : aucun impact
    client-mobile  : aucun impact
    client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- client-angular, build et tests verts de /develop réutilisés à 119b444b. Aucun diff depuis la revue indépendante, arbre propre et branche à jour sur la base de la forge. Serena indisponible, repli git grep au passage 1.
- DoD 8/8. Règle 1b sans objet côté API. Les deux rapports du socle ont été exécutés, parité verte et aucun scénario créé ou versionné. Tests manuels dans la PR. Sonar hors périmètre, api-mail inchangé.
- Contrats vérifiés à nouveau (code 0).
    api-mcp        : aucun impact
    client-mobile  : aucun impact
    client-angular : aucun impact

## Lint log

- Mode A, nx affected sur origin/feature/nova-mss-weda-integration. Comme à l’étape 2 de la CI, les builds et les tests couvrent tous les projets affectés. Seuls changent la base d’intégration et le périmètre du lint, limité à tag:scope:mss.
- Les quatre cibles Nx ont réussi sans rapport JSON commun. Repli de task-367 avec run-many sur mss, mss-lib et mss-e2e puis ESLint JSON sur les 25 fichiers du diff. Avant et après, 7 avertissements sur des lignes préexistantes, 17 fichiers ignorés, 0 correction automatique possible sur le lot. Correcteur limité aux fichiers de la tâche, aucun changement.
- Sur les trois projets, 17 avertissements corrigibles hors lot. Arrêt après 1 itération sur 5, sans erreur. Deux builds verts dont un en cache. Tests avec couverture sans cache sur quatre projets, 5 525 réussites.

| Itération | Erreurs avant | Erreurs après | Δ | Avertissements avant | Avertissements après | Build | Tests |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 109 | 109 | ✓ | ✓ |

## Lint mobile log

- skipped — no mobile change

## E2E log

Hors socle, E2E-COMPOSE-002 reste en quarantaine depuis 72 jours. Task-350 archivée, retrait réservé à l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| Mobile | Socle commun, cf4ec4d | Verte, jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 2 min 36 s |
| Angular | client-angular modifié, 119b444b | Verte, jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 2 min 33 s |

- Mobile, montage 101,00 s, application 0,10 s, suite 41,45 s, parité 0,56 s, attente Angular 9,65 s, démontage partagé 1,97 s.
- Angular, montage partagé disponible en 102,12 s, application 0,12 s, suite 49,68 s, parité 0,63 s. Démontage complet, ports libres, aucun conteneur résiduel.
- Catalogue Api/Mail/e2e/scenarios.yml sur develop à 56088339. Aucune divergence ouverte ni quarantaine dans le socle. Aucun parcours modifié sans spec. Seuls les sélecteurs Angular ont changé.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12717 — awaiting-human-merge

## Merged

- 2026-12-20, par l'humain (`/merge task-569 --i-tested`), sans synchronisation (fusion propre).
- `client-angular` : [!12717](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12717) complétée en squash
  `71953529` sur `feature/nova-mss-weda-integration`. Branche source supprimée ; clone du poste à jour sur
  `feature/nova-mss-weda-integration` (aucune branche locale de la task sur le poste).
- Nuit e2e du 2026-12-20 verte.
