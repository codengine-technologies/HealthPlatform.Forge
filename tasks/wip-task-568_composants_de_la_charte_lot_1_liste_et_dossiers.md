# todo-task-568.md — Composants de la charte, lot 1 : liste, dossiers et ossature — et garde-fou

**Repos**: client-angular
**Couloir**: forge-3
**Dependencies**: task-562 et task-564 (mergées : mesures de ces pages, `mail-tag` et `mail-folder-item` compris)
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
  | `features/mail/` | 8 | — | — | — | — |
  | `features/layout/` | 1 | — | — | — | — |
  | `features/mail/components/mail-list/` | 27 | — | — | — | 1 |
  | `features/mail/components/mail-header/` | 8 | 1 | — | — | — |
  | `features/mail/components/inbox-biology-ack-chip/` | 2 | — | — | — | — |
  | `features/mail/components/mail-folder-list/` | 8 | 1 | — | — | — |
  | `ui/mailbox-switcher/` | 1 | — | — | — | 2 |
  | `ui/mailbox-list-item/` | 1 | — | — | — | — |
  | `ui/mail-undo-toast/` | 1 | — | — | — | — |
  | `ui/pending-sends-banner/` | — | — | — | — | 1 |
  | `ui/offline-status-widget/` | 1 | — | — | — | — |
  | `ui/sync-progress-widget/` | 2 | — | — | — | — |
  | `features/mail/components/mail-tag/` | 5 | 1 | — | — | — |
  | `features/mail/components/mail-folder-item/` | 6 | — | — | — | — |
  | **Total** | **71** | **3** | **0** | **0** | **4** |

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
5. **Le garde-fou** : cette task ajoute un test dans `libs/mss` (sur le modèle de `design-tokens.spec.ts`) qui refuse
   `<button`, `<input` et `<select` natifs dans les gabarits de `libs/mss/src` (`.html` et gabarits en ligne des
   `.ts`). Les fichiers des autres lots sont dans une **liste d'attente nommée**, avec leur compte, que chaque lot vide ;
   les exceptions de la règle 4 y sont dans une liste à part, avec leur raison. Un fichier nouveau n'entre dans aucune
   des deux. Une entrée `composant-natif` est créée dans `conventions/angular.md`, qui cite le test.
6. **Hors périmètre** : couleurs, tailles et mesures (séries précédentes), libellés, et les fichiers des autres lots.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Test « composants natifs » ajouté dans `libs/mss`, vu rouge sur un fichier du lot avant migration ; liste
      d'attente nommée des fichiers des autres lots ; entrée `composant-natif` créée dans `conventions/angular.md`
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
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Liste** : boutons de la ligne (lu, important, supprimer…), mode sélection, pagination, filtres.
2. **Dossiers** : création, renommage, suppression d'un dossier ; **étiquettes**.
3. **Bandeaux** et sélecteur de boîte.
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
