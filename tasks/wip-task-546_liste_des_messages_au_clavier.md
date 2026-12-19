# todo-task-546.md — Liste des messages au clavier

**Repos**: client-angular, api-mail
**Couloir**: forge-5
**Dependencies**: aucune (task-545 touche aussi le regroupement par fil de la liste : conflit possible, réglé par la PR)
**Epic**: E029
**EpicTitle**: Vue messagerie de weda2 : charte, clavier et vocabulaire

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot B), demandée
> par l'humain. Découpage en sept US (task-546 à task-552) validé par l'humain le même jour.

## Objectif

En tant que médecin qui trie sa messagerie dans weda2, je veux parcourir, ouvrir et sélectionner mes messages au
clavier, et atteindre chaque commande de la page avec un nom lisible.

`api-mail` n'est touché que par le catalogue e2e. Le seul client est `client-angular` : l'application mobile est
tactile et n'a pas de parcours au clavier.

**Aucune règle du serveur, aucune route, aucun contrat ne change.** Les gestes faits au clavier appellent les mêmes
actions que la souris.

### Ce qui est établi (code relu le 2026-12-18, branche `feature/nova-mss-weda-integration`)

- Une ligne de message (`mss-mail-header`, `mail-header.component.html`) est un `<div (click)>` : ni `tabindex`, ni
  gestion des touches. `mail-list.component.ts` et `mail-header.component.ts` n'ont aucun `HostListener` ni
  `keydown`. La liste n'est pas atteignable au clavier.
- Les actions d'une ligne (`.mail-line-actions`) ont `opacity: 0; pointer-events: none` et n'apparaissent qu'à
  `.mail-header:hover` (`mail-header.component.scss`, vers la ligne 337). Aucun `:focus-within`.
- 25 boutons faits d'une seule icône n'ont ni `aria-label`, ni `title`, ni texte, dans 13 fichiers hors du
  périmètre de task-542 et task-543 : `mail-search` (4), `mail-tag` (4), `mail-folder-list` (3), `mail-list` (3),
  `ai-chat-panel` (2), `mail-search-results` (2), `duplicate-cleanup-dialog`, `mail-conversation`,
  `mail-folder-item`, `mail-search-patient-picker`, `mail-search-sender-picker`, `mail-search-history`,
  `ui/error-reference` (1 chacun). Exemple : le bouton du mode sélection (`mail-list.component.html`, vers la
  ligne 106), qui n'a pas non plus de `data-testid`.
- 6 feuilles de style suppriment le contour de focus (`outline: none` ou `0`) sans `:focus-visible` :
  `ai-chat-panel`, `mail-compose`, `chat-composer`, `mail-folder-list`, `mail-tag`, `ui/html-editor`.

## Règles

1. **Entrer dans la liste** : la touche Tab arrive sur une seule ligne : le message ouvert, sinon le premier de la
   liste. Un second Tab sort de la liste. Une ligne qui a le focus a un contour visible.

   > **Précisé par l'humain le 2026-12-19** (`questions/task-546.md`, option A) : sur une ligne qui a des actions,
   > Tab parcourt les actions de cette seule ligne (règle 5), puis sort de la liste sans traverser les autres
   > lignes ; ↑ et ↓ changent de ligne. Le « second Tab sort de la liste » vaut pour une ligne sans action.
2. **Se déplacer** : ↑ et ↓ passent à la ligne précédente ou suivante, Début et Fin à la première ou la dernière
   ligne affichée. Sur la dernière ligne, ↓ ne fait rien : la page suivante reste un geste explicite, avec les
   boutons de pagination.
3. **Ouvrir** : Entrée ouvre le message de la ligne, comme un clic. Avec le volet de lecture, le focus reste sur la
   ligne, pour continuer à parcourir. Sans volet de lecture, « Retour » rend le focus à la ligne du message qu'on
   vient de quitter.
4. **Sélectionner** : en mode sélection, Espace coche ou décoche la ligne, et le compteur « N sélectionné(s) » se met
   à jour comme au clic. Hors mode sélection, Espace ouvre le message, comme Entrée.
5. **Actions d'une ligne** : elles apparaissent quand la ligne, ou l'une de ses actions, a le focus, exactement comme
   au survol. Elles s'atteignent par Tab depuis la ligne. **Aucun raccourci clavier de suppression** n'est ajouté.
6. **Noms des commandes** : chaque bouton fait d'une seule icône porte un nom accessible, qui est le texte de son
   infobulle ou, à défaut, son action en clair. C'est le cas notamment de :
   - « Mode sélection » (avec un `data-testid` `mail-list-selection-toggle`) ;
   - « Nouveau dossier », « Créer le dossier », « Annuler la création » ;
   - les boutons de la recherche, des étiquettes, de l'assistant et de la conversation.

   La liste complète est relevée dans « Ce qui est établi » : 25 boutons dans 13 fichiers.
7. **Contour de focus** : les 6 feuilles de style qui suppriment le contour affichent à la place un contour
   `:focus-visible`, pris dans les jetons du design system (`--ds-color-border-focus`, voir `conventions/angular.md`,
   `jeton-ds-inexistant`).
8. **Hors périmètre** :
   - les fichiers que réécrivent task-542 et task-543 (détail du message, panneau latéral, biologie, acquittement,
     pièces jointes), repris par task-551 ;
   - l'application mobile, qui est tactile et n'a pas de parcours au clavier ;
   - les raccourcis de commande (répondre, supprimer…) ;
   - le vocabulaire des libellés (task-548) et les couleurs (task-549).

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Tests de composant de `mss-mail-list` / `mss-mail-header` : ↑ / ↓ / Début / Fin déplacent le focus ; Entrée
      ouvre le message ; Espace coche en mode sélection et met à jour le compteur ; une seule ligne atteignable par
      Tab ; actions visibles au focus. Chaque test vu rouge sur le code d'avant.
- [ ] Test de composant qui vérifie qu'aucun bouton fait d'une seule icône n'est sans nom accessible, dans les
      composants du périmètre. Vu rouge sur le code d'avant (25 boutons). C'est la prévention de ce défaut.
- [ ] `:focus-visible` présent dans les 6 feuilles de style qui suppriment le contour (vérifiable par `grep`)
- [ ] `data-testid` sur chaque élément interactif ajouté ou modifié, dont `mail-list-selection-toggle`
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] Scénario E2E-INBOX-002 v1 « Parcourir, ouvrir et sélectionner les messages au clavier » ajouté dans
      `Api/Mail/e2e/scenarios.yml` (`clients` : `mobile: non-applicable` — application tactile, aucun parcours au
      clavier ; `angular: requis`), implémenté dans `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`, vu
      rouge puis vert
- [ ] `/e2e` vert : socle plus E2E-INBOX-002

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Données : une boîte avec au moins 5 messages, dont un non lu.

1. Tab jusqu'à la liste : la première ligne a un contour visible. ↓ deux fois, puis Entrée : le troisième message
   s'ouvre dans le volet, et le focus reste sur sa ligne.
2. Fin, puis Début : le focus va à la dernière ligne, puis à la première.
3. Tab depuis une ligne : ses actions apparaissent (« Marquer lu », « Marquer important », « Supprimer »…) et
   s'atteignent une à une.
4. Activer le mode sélection au clavier (le lecteur d'écran annonce « Mode sélection »). Espace sur deux lignes :
   « 2 sélectionnés ».
5. Avec un lecteur d'écran (NVDA) ou l'inspecteur d'accessibilité du navigateur, parcourir les dossiers, la recherche
   et les étiquettes : aucun bouton n'est annoncé « bouton » sans nom.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — accessibilité de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée nouvelle. Les noms accessibles ne portent jamais d'identité patient en plus
  de ce que l'écran affiche déjà.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau, seulement un autre moyen de faire les mêmes.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau. Ouvrir, sélectionner ou marquer au clavier appelle les mêmes routes, tracées
  au nom de leur auteur réel (règle 14 de `CLAUDE.md`).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> **Pré-flight** — api-mail basculé : feat/hpf-task-472-regle-14-chaque-personne-son-acces (task-472 en done-) → develop @46c8fcb1
> forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé). Journal synchronisé par `lane.sh sync` avant réservation.

- `client-angular` (pushed, TFS) : feat/hpf-task-546-liste-des-messages-au-clavier — depuis feature/nova-mss-weda-integration @f711f3a4
- `api-mail` (pushed) : feat/hpf-task-546-liste-des-messages-au-clavier — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-546-liste-des-messages-au-clavier

## Timings

*(généré par `tools/timing/report.sh --task task-546 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 3 min 13 s | 2 (2 min 06 s) | — | — | client-angular 1B/0T, api-mail 1B/0T |
| /develop | failed | 16 s | — | — | — | Arbitrage humain à l’étape 0 — questions/task-546.md |
| **Total cycle** | | **3 min 30 s** | **2 (2 min 06 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
