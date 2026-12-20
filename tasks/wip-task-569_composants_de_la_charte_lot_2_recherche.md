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

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Fichiers du lot retirés de la liste d'attente du test « composants natifs » ; exceptions éventuelles déclarées
      avec leur raison
- [ ] Tests unitaires des composants touchés mis à jour : chaque action rejouée sur le composant Weda (clic, clavier,
      désactivé), vue rouge quand l'action n'est pas branchée
- [ ] Specs e2e Angular des écrans du lot rejouées par `/develop` (`node e2e/mss-e2e/run.mjs --serve-only` puis
      `npx playwright test --grep …`), vertes, liste consignée au `## Develop log` ; un sélecteur qui visait le
      `<button>` natif vise désormais le bouton dans le composant (`ds-button` ne recopie pas `data-testid` sur son
      bouton intérieur)
- [ ] Noms accessibles conservés (task-548) : vérifiés par les tests ou l'inspecteur d'accessibilité, listés au
      `## Develop log`
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle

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
| **Total cycle** | | **2 min 03 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Develop log

- Serena : indisponible (serveur MCP absent), repli git grep.
- frontend-design : appliqué (recherche, sélecteurs, historique, résultats, actions groupées).
- Conserver la barre, le panneau de critères et le pied d’action dans leur ordre actuel. Utiliser ds-input et ds-select pour les critères, ds-checkbox pour la sélection.
- Distinguer les filtres actifs par la variante Weda et la coche. Réserver ds-button-icon aux retraits et garder les noms accessibles sur les boutons intérieurs.
- Garder les jetons d’espacement du panneau et les contraintes de largeur des textes longs. Vérifier les dates et le focus clavier.
