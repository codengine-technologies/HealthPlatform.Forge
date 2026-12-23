# todo-task-601 — Mobile et catalogue e2e : traiter la liste et « Tout marquer comme traité » comme weda2

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-4
**Reprises**: 2
**Dependencies**: aucune
**Type**: fix
**Epic**: E024

> Demande humaine du 2026-12-23 : aligner `client-mobile` et le catalogue e2e sur les correctifs poussés le même jour
> dans `client-angular`, hors chaîne, sur décision humaine (commits `9997c95e..9ebb7631` de
> `feature/nova-mss-weda-integration`).
>
> Arbitrages de l'humain, le même jour :
> - **« Tout marquer comme traité » à zéro** (option A) : la confirmation dit pourquoi aucun message ne peut être
>   marqué, au lieu de « Marquer 0 messages comme traités ». Elle mène aux résultats à acquitter quand c'en est la
>   raison. L'acquittement reste un acte par résultat : pas d'acquittement groupé (décisions de task-448 et task-524).
> - **Bouton de la vue par étiquette** : il ne dit plus « Traiter les 33 messages affichés » sous une page de 25. La
>   vue d'une seule étiquette se traite par l'action de dossier, avec les mêmes exclusions et le même avis.
> - **Menu « ⋯ » sur le mobile** : les **traitements seuls** y passent. La puce « Bio à acquitter » garde sa ligne :
>   sur le mobile, elle ne charge pas la rangée des filtres.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Sur votre téléphone, l'étiquette Biologie affiche 34 messages à traiter. Vous choisissez « Tout marquer comme
traité » dans son menu.

### Le problème

L'application vous demande « Marquer 0 messages comme traités ? ». Vous pensez à une panne : le compteur dit 34.
En réalité, 30 de ces messages portent un résultat à acquitter et 4 sont attribués à une autre personne. Aucun ne
peut être traité en masse, mais personne ne vous le dit.

Dans la vue de l'étiquette, le bouton « Traiter les 33 messages affichés » s'affiche sous une page de 25. On croit
qu'il traite la page. Il traite en réalité toute la vue, y compris les messages attribués à une autre personne.

Sur weda2, ces deux défauts sont corrigés depuis le 2026-12-23. Le mobile les a encore, et les deux clients ne
disent plus la même chose pour le même geste.

### Le comportement attendu

- La confirmation dit combien de messages seront marqués, et pourquoi les autres restent à traiter.
- Quand aucun message ne peut être marqué, elle le dit, propose « Fermer », et « Voir les résultats à acquitter »
  quand c'est la raison.
- La vue d'une étiquette se traite comme le dossier de cette étiquette : mêmes messages, même avis.
- Les boutons de traitement de la liste sont rangés dans un menu « ⋯ », pour ne plus charger l'écran.

## Objectif

Le mobile reprend les comportements de weda2 du 2026-12-23. Le catalogue e2e est mis à jour pour décrire ce que les
deux clients font.

### Ce qui est établi (lu le 2026-12-23)

- **Catalogue** (`Api/Mail/e2e/scenarios.yml`, `origin/develop` `a0d42a62`) : **E2E-TRIAGE-002** v1 décrit
  « Traiter les 2 messages affichés » et l'avis « 1 compte rendu de biologie reste à acquitter ». weda2 ne fait plus
  ni l'un ni l'autre. Son test (`Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`) affirme déjà le
  nouveau déroulé, mais reste marqué `scenario('E2E-TRIAGE-002', 1)`.
- **Aucun scénario** ne couvre « Tout marquer comme traité » quand aucun message ne peut être marqué. Seuls des tests
  de composant weda2 le prouvent.
- **Mobile** (`Client/Mobile`, `origin/develop` `cf4ec4d`) :
  - `features/mail/services/folder-actions.ts` : `question(2, n)` rend « Marquer n messages comme traités ? »,
    sans raison, donc « Marquer 0 messages » à zéro. L'entrée « Voir les résultats à acquitter » ne dit pas leur
    nombre.
  - `features/mail/components/mail-list/` : « Traiter les N messages affichés » appelle `handleTagView` pour toute
    vue par étiquette. Ce traitement ne tient pas compte des messages attribués à une autre personne, contrairement
    à l'action de dossier. Les deux boutons sont posés au-dessus de la liste.
- **Référence weda2** (`Client/Angular/front/libs/mss/src`) :
  - `features/mail/services/folder-actions.ts` : `question()`, `folderChoices()`, `isEmptyPreview()` ;
  - `features/mail/services/folder-action.service.ts` : confirmation `empty` / `toAcknowledge`, `showPending()` ;
  - `features/mail/components/mail-list/` : `handleDisplayed()`, `handleDisplayedLabel()`, menu `#handlingMenu`.

### Règles (identiques sur les deux clients)

| Situation | Texte attendu |
|---|---|
| Menu du dossier, un seul résultat à acquitter | « Voir le résultat à acquitter » |
| Menu du dossier, N résultats à acquitter | « Voir les N résultats à acquitter » |
| Ordre du menu, compteur « À traiter » | « Voir les … résultats à acquitter » passe en tête quand ils font au moins la moitié du compteur |
| Confirmation, N marquables, d'autres restent | « Marquer N message(s) comme traité(s) ? Restent à traiter : X a/ont un résultat à acquitter, Y est/sont attribué(s) à une autre personne. » |
| Confirmation, aucun marquable | « Aucun message ne peut être marqué comme traité : {raisons}. » ; boutons « Fermer » et, si des résultats sont à acquitter, « Voir les résultats à acquitter ». Rien n'est appliqué. |
| « Tout marquer comme lu » / « Vider » à zéro | « Aucun message non lu. » / « Aucun message à supprimer. » |
| Vue d'**une** étiquette, liste « À traiter » | Entrée « Traiter les messages de la vue », qui ouvre l'action de dossier de l'étiquette (`tag:{CODE}`) : même confirmation, même avis, même trace. |
| Vue d'une **combinaison** d'étiquettes | « Traiter les N messages de la vue » (N = total de la vue au serveur), confirmé, puis traitement de vue au serveur, comme aujourd'hui. |
| Dossier, liste « À traiter » | « Traiter les N messages affichés », inchangé. |
| Disposition (mobile) | Les entrées de traitement de la liste sont dans un menu « ⋯ » au bout de la rangée des filtres, absent quand il n'a rien à proposer. Choisir une entrée ferme le menu. La puce « Bio à acquitter » ne bouge pas. |

### Hors périmètre

- **Combinaison d'étiquettes** : elle traite encore les messages attribués à une autre personne, puisque le traitement
  de vue d'api-mail ne les exclut pas. Il faut une task api-mail à part, sur les deux clients.
- **Avis après l'action** : il dit encore « 1 traités, 1 restent à traiter » (accord au singulier). Le corriger
  touche l'assertion d'E2E-FOLDER-006 : c'est une task à part.
- **Annulation d'un lot de 2 001 messages** : task-595, côté api-mail.
- **Aucun changement d'api-mail en dehors du catalogue** : aucune route, aucun contrat.

## Definition of Done

- [ ] Build passes : client-mobile (`npm run build`), `client-angular` (`nx build weda2`), 0 erreur.
- [ ] Tests pass : client-mobile (`npm test -- --watch=false --browsers=ChromeHeadless`), `nx test mss-lib`, 0 échec.
- [ ] Tests unitaires mobile de `folder-actions.ts`, vus rouges : libellés du menu (singulier, pluriel, ordre),
      `question()` à zéro avec et sans raison, avec raisons, lu et vider à zéro.
- [ ] Tests de composant mobile, vus rouges :
  - la confirmation à zéro affiche « Fermer » et « Voir les résultats à acquitter », et n'applique rien ;
  - « Voir les résultats à acquitter » ouvre la file des résultats du dossier ;
  - la vue d'une étiquette passe par l'action de dossier, sans confirmation propre ni traitement de vue ;
  - une combinaison dit « de la vue » et garde le traitement de vue ;
  - le menu « ⋯ » est dans la rangée des filtres, fermé par défaut, absent sans traitement proposé, et il ne
    reste plus de bouton au-dessus de la liste.
- [ ] `data-testid` repris de weda2 sur les éléments ajoutés : `mail-handling-menu-btn`, `mail-handle-view-btn`,
      `mail-handle-without-anomaly-btn`, `folder-question`, `folder-close`, `folder-show-pending`, `folder-confirm`.
- [ ] Scénario **E2E-TRIAGE-002** passé en **version 2** dans `Api/Mail/e2e/scenarios.yml` (`mobile: requis`,
      `angular: requis`), et implémenté en v2 dans les deux clients. Côté weda2, le test change seulement de marque
      de version. Attendu :
      dans la vue du tag de l'essai, filtre « À traiter », menu des traitements de la liste, « Traiter les messages
      de la vue ». La question dit « Marquer 1 message comme traité ? Restent à traiter : 1 a un résultat à
      acquitter. » Après confirmation, le message du confrère est traité, le compte rendu reste à traiter, et l'avis
      dit « restent à traiter : compte rendu à acquitter ». Relu du serveur, le compte rendu est toujours en attente
      d'acquittement : aucun acquittement n'a été écrit.
- [ ] Scénario **E2E-FOLDER-009** ajouté (version 1, `mobile: requis`, `angular: requis`) et implémenté dans les deux
      clients. Attendu : le test dépose un compte rendu HPRIM dont un résultat est signalé par le laboratoire, avec un
      objet unique, et pose dessus un tag propre à l'essai. Depuis le menu de ce tag, « Tout marquer comme traité » :
      la confirmation dit « Aucun message ne peut être marqué comme traité : 1 a un résultat à acquitter. » et ne
      propose pas « Confirmer ». « Voir les résultats à acquitter » ouvre la file des résultats, qui liste le compte
      rendu. Relu du serveur, le compte rendu est toujours à traiter et en attente d'acquittement.
- [ ] E2E-TRIAGE-006 reste en version 1. Le déroulé mobile ouvre le menu « ⋯ » avant de choisir, ce qui ne change pas
      le comportement attendu.
- [ ] Trou du filet : « Marquer 0 messages comme traités » était visible du médecin, et aucun scénario ne l'a attrapé.
      E2E-FOLDER-009 est prouvé rouge sur le mobile non corrigé, et une ligne est ajoutée dans `conventions/e2e.md`.
- [ ] `/e2e` vert : le socle, puis E2E-TRIAGE-002 v2 et E2E-FOLDER-009 sur les deux clients, avec la parité.
- [ ] Référence Stitch du menu « ⋯ » de la liste mobile, créée ou réutilisée par `/stitch-design`, consignée au task
      file.
- [ ] Aucune donnée de santé dans les confirmations, les avis ni les journaux : des nombres et des raisons seulement.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- Mobile : `cd Client/Mobile && npm start`, ouvrir la boîte.
- weda2, pour comparer : `cd Client/Angular/front && npm run start:weda2`, ouvrir la messagerie.
- Données : une boîte dont l'étiquette Biologie porte des comptes rendus à acquitter. Pour le cas à zéro, il faut
  que tous les messages « À traiter » de l'étiquette soient des résultats à acquitter ou soient attribués à une autre
  personne. Pour le cas mixte, ajouter un message d'un confrère avec un tag de test.

1. Mobile, menu de l'étiquette Biologie, compteur « À traiter » : l'entrée dit « Voir les N résultats à acquitter » et
   passe en tête quand ces résultats font la majorité du compteur.
2. « Tout marquer comme traité » quand rien n'est marquable : on lit « Aucun message ne peut être marqué comme
   traité : N ont un résultat à acquitter, … ». Seuls « Fermer » et « Voir les résultats à acquitter » sont
   proposés. Le second ouvre la file des résultats, et rien n'a changé dans la liste.
3. Ouvrir la vue de l'étiquette Biologie, filtre « À traiter » : aucun bouton au-dessus de la liste. Le « ⋯ » au bout
   de la rangée des filtres propose « Traiter les messages de la vue » et « Traiter les résultats sans anomalie ».
4. « Traiter les messages de la vue » ouvre la même confirmation qu'à l'étape 2, ou qu'au cas mixte : « Marquer 1
   message comme traité ? Restent à traiter : … ».
5. Combiner deux étiquettes : l'entrée dit « Traiter les N messages de la vue », N étant le total annoncé de la vue.
6. Réception, filtre « À traiter » : « Traiter les N messages affichés » est dans le « ⋯ », inchangé. La puce « Bio à
   acquitter » reste sur sa ligne.
7. Refaire les étapes 1 à 5 sur weda2 : mêmes textes, mêmes nombres.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur. Ergonomie de gestes existants sur des messages déjà reçus, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable, aucun échange ni document nouveau.
- **INS** : non applicable, aucun patient manipulé ni identifié.
- **Authentification PS** : inchangée. Session PSC (e-CPS) de la messagerie ; les actions exigent la session en ligne.
- **Habilitations** : inchangées. Toute personne rattachée avec un verdict récent de l'opérateur (règle 14). Les
  messages attribués à une autre personne ne sont pas traités par l'action de dossier. La vue d'une étiquette s'y
  aligne désormais sur le mobile.
- **Interop CI-SIS** : non applicable, aucun document produit. Les comptes rendus de biologie restent acquittés un
  par un.
- **Tracé PGSSI-S** : inchangé. L'action de dossier écrit sa ligne d'audit au nom de la personne réelle (RPPS, nom
  PSC, rôle), avec la liste des messages traités (task-524). Une confirmation fermée sans action n'écrit rien.
  Conservation : famille `HealthDataAccess`, 3 653 jours.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui. Aucune donnée nouvelle, aucun stockage nouveau.
- **AIPD / impact RGPD** : inchangée, même traitement.

## Branches
- `api-mail` (pushed) : fix/hpf-task-601-mobile-et-catalogue-e2e-traiter-la-liste — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-601-mobile-et-catalogue-e2e-traiter-la-liste
- `client-mobile` (pushed) : fix/hpf-task-601-mobile-et-catalogue-e2e-traiter-la-liste — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-601-mobile-et-catalogue-e2e-traiter-la-liste
- `client-angular` (pushed, TFS) : fix/hpf-task-601-mobile-et-catalogue-e2e-traiter-la-liste — depuis feature/nova-mss-weda-integration

## Stitch design log
- Projet `client-mobile` (10088502293310567548), écran cible `mail-handling-menu` (menu « ⋯ » de la rangée des filtres et sa feuille « Traiter la liste »). Aucun écran de ce nom n'existait. Les écrans `mail-list` et `mail-folder-list` restent la référence de la liste et du menu de dossier.
- `generate_screen_from_text` appelé **une fois** (MOBILE, design system `assets/9aca84edc31f42798fd98bd24e151040`) : timeout MCP attendu, pas de nouvelle génération (règle anti-doublon).
- Deux relectures espacées de `get_project` : aucune instance nommée `mail-handling-menu`. La génération ne s'est pas matérialisée.
- **Repli** : le menu reprend la grammaire Ionic déjà présente (bouton icône `ellipsis-horizontal` de la rangée des filtres, `ion-action-sheet` comme le menu de dossier `mail-folder-list`, alerte de confirmation existante). Prompt à rejouer à la main dans l'interface Stitch, si l'humain veut la référence : « Écran mobile `mail-handling-menu` : boîte de réception, rangée des filtres avec un bouton icône ⋯ à droite (« Plus d'actions sur la liste ») ; feuille d'actions « Traiter la liste » avec « Traiter les messages de la vue », « Traiter les résultats sans anomalie », « Annuler ». Thème Clinical Precision. »

## Develop log

### Dépôts et commits
- `api-mail` : `e2e/scenarios.yml`, E2E-TRIAGE-002 v2 (titre et attendu de la DoD), E2E-FOLDER-009 v1 (mobile requis, angular requis). 152a7417, poussé. Identifiant vérifié libre sur les branches distantes ouvertes. `ScenarioCatalogTests` : 181 réussis.
- `client-mobile` : 458fe72 (fix), 3afe5af (tests e2e), c8a4475 (passe qualité). Poussé.
  - `folder-actions.ts` porté de weda2 : libellé « Voir le(s) N résultat(s) à acquitter », placé en tête quand les résultats à acquitter font au moins la moitié du compteur « À traiter » ; `question()` à zéro avec et sans raisons, lu et vider à zéro, identiques à weda2.
  - `FolderActionService` (nouveau, extrait de `MailFolderListComponent`) : aperçu, confirmation (« Fermer » et « Voir les résultats à acquitter » sans cible, sans « Confirmer »), file des résultats, application et annulation.
  - `MailHandlingMenuComponent` (nouveau, `mss-mail-handling-menu`) dans la rangée des filtres de la boîte : « Traiter les messages de la vue » (la vue d'une seule étiquette passe par l'action de dossier), « Traiter les résultats sans anomalie ». Les boutons au-dessus de la liste sont retirés de `mail-list`.
- `client-angular` : f2189c48, `functional.e2e.ts` seulement (E2E-TRIAGE-002 marqué v2, nouveau test E2E-FOLDER-009). Poussé. Le comportement weda2 existait déjà (commits de la branche d'intégration du 2026-12-23).
- `conventions/e2e.md` : ligne « Trous du filet » de task-601 (un geste groupé se joue aussi quand rien n'est éligible).

### Points d'entrée
- `handleDisplayed` / `handleWithoutAnomaly` n'existaient que dans `mail-list` (mobile) : déplacés dans le menu, plus aucun appelant ailleurs.
- `folderChoices` et `question` n'étaient appelés que par `mail-folder-list` (mobile) ; le menu « ⋯ » passe par le même service.
- Serena : non utilisé (dépôt mobile hors périmètre Serena), recherches par git grep.

### Preuves rouges
- Tests unitaires et de composant mobile, preuve par mutation (arbre restauré après chacune) :
  M1 texte « Marquer 0 » : 5 rouges ; M2 jamais en tête : 3 ; M2b libellé sans nombre : 2 ; M3 aperçu vide traité comme un autre : 3 ; M4 pas de navigation vers la file : 2 ; M5 étiquette seule par le traitement de vue : 2 ; M6 combinaison dite « affichés » : 2 ; M7 menu toujours présent : 1 ; M8 menu retiré de la rangée : 2 ; M9 anciens boutons remis au-dessus de la liste : 1.
- E2E-FOLDER-009 mobile : **rouge sur le mobile non corrigé** (sources de 458fe72 remises à l'état d'avant, banc `--serve-only`), à l'assertion « la fenêtre dit pourquoi rien ne peut être marqué » ; puis vert, avec E2E-TRIAGE-002 v2 et E2E-TRIAGE-006 (3 réussis, 1,1 min).
- E2E-FOLDER-009 weda2 : preuve par mutation (raisons retirées de `question()` dans `libs/mss/…/folder-actions.ts`) : rouge, attendu « … : 1 a un résultat à acquitter. », reçu « Aucun message ne peut être marqué comme traité. » ; source restaurée. Vert avec E2E-TRIAGE-002 (2 réussis).

### Passe qualité (§Q)
- `client-mobile` : appliqué — `pendingUids()` partagé par le menu de dossier et la file (une seule règle « file muette = vide »), les uids déjà lus passés à `choose()` (plus de second appel de la file), `activeTagFolders` réutilisé, branche morte et double test retirés dans le menu. Ignorés : l'attribut `folder-question` posé après `present()` (exigé par la DoD, sélecteur commun avec weda2), le paramètre `toHandle` de `folderChoices` (calqué sur weda2), le getter `busy`, le toast d'erreur dupliqué (pas d'utilitaire partagé). Re-validation : build vert ; suite complète 2602 réussis au second passage (premier passage : 1 échec flaky `MailComposeComponent … a forward is unchanged`, hors diff, vert 3/3 isolé).
- `client-angular` et `api-mail` : sans objet (diff limité au test e2e et au catalogue).

### Vérifications
- Build mobile vert ; suite mobile 2602 réussis ; ESLint propre sur les fichiers touchés.
- `nx build weda2` : vert.
- `nx test mss-lib` : **2 échecs hors task**, 2961 réussis : `design-tokens.spec.ts` (couleur `#151b6c` dans `mail-conversation/chat-bubble.component.scss`, commit 4bcf114a) et `mail-button-names.spec.ts` (`mail-list showPendingBiology()` sans nom accessible, commit 9ebb7631). Les deux viennent de la branche d'intégration `feature/nova-mss-weda-integration` du 2026-12-23 ; la branche de la task n'y ajoute que le test e2e. Non corrigés ici (hors périmètre), vert **non** marqué pour client-angular.
- `contract_impact.py check` : aucun impact (avertissements de lecture tolérante préexistants).
- frontend-design : appliqué (mss-mail-handling-menu, confirmation de l'action de dossier). Plan : un bouton icône de la rangée des filtres, nom accessible « Plus d'actions sur la liste » ; feuille d'actions Ionic comme le menu de dossier, entrées nommées par ce qu'elles font ; confirmation qui dit ce qui reste et mène à la file, sans « Confirmer » quand rien ne peut être marqué ; aucune nouvelle couleur ni police.
- Aucune donnée de santé dans les textes : des nombres et des raisons seulement.

### Vert marqué
- `client-mobile` c8a44759 (develop).
- `api-mail` 152a7417 (develop) : build vert, suite complète verte (intégration 1709 réussis, 18 ignorés).
- `client-angular` : non marqué (2 échecs de la branche d'intégration, ci-dessus).

### Étape suivante
- `/review task-601 --code`.

### Reprise 1 après /review
- **B1** corrigé sur les deux clients (client-mobile 6a324ff, client-angular 0ce8dc60, poussés) : E2E-FOLDER-009 dépose aussi un message de confrère, hors de la file des résultats. Avant le geste, la Réception le liste (`waitForRowByUid` mobile, `openInboxUntilRow` weda2). Après « Voir les résultats à acquitter », il n'est plus listé (`toHaveCount(0)`), et le compte rendu l'est. Nettoyage du message dans le `finally`.
- Preuve rouge par mutation (handler neutralisé, puis restauré) :
  - mobile : handler de `folder-show-pending` dans `folder-action.service.ts` remplacé par `() => undefined` → rouge à « la file des résultats à acquitter ne liste plus le message du confrère » (attendu 0, reçu 1) ; restauré → vert (33 s) ;
  - weda2 : `this.pendingView.next(value.folder)` de `FolderActionService.showPending` retiré → même rouge ; restauré → vert (34 s).
- Ce que la reprise a pu casser : seul le test e2e change (aucun code de production). Code de production identique au passage 1.
- Vert marqué : non renouvelé pour client-mobile (le fichier e2e change l'empreinte ; aucun code de production touché, la validation finale rejouera la suite). api-mail inchangé (vert 152a7417 toujours valable).
- Anomalie d'outillage : `mss-e2e/run.mjs --serve-only` ne démonte pas le backend seul dans les 3 min après STOP (arrêt forcé, aucun conteneur résiduel), deux fois.
- Étape suivante : `/review task-601 --code`.

### Reprise 2 après /review
- **B1 (récidive)** corrigé (client-mobile bd17876, client-angular 5db06b05, poussés) : après « Voir les résultats à acquitter », E2E-FOLDER-009 attend d'abord la liste chargée (compte rendu listé), puis la puce « Bio à acquitter » active (`biology-ack-chip` `aria-pressed="true"` sur mobile, `inbox-filter-pending-bio-ack.active` sur weda2), puis l'absence du message du confrère. Même ordre sur les deux clients.
- Preuve rouge par mutation du filtre de la file (Réception ouverte sans filtre), puis restauration :
  - mobile : `if (pending)` de `InboxPage.loadEmailsForFolder` rendu faux → rouge à « la file est filtrée « Bio à acquitter » » (attendu "true", reçu "false") ; restauré → vert (33 s) ;
  - weda2 : `this.state.biologyAckFilterActive.set(true)` du flux `pendingView` de `mss-mail.component.ts` neutralisé → même rouge (puce active introuvable) ; restauré → vert, avec E2E-TRIAGE-002 (2 réussis).
- La mutation de la reprise 1 (geste neutralisé) reste couverte : la première assertion après le clic (compte rendu listé) puis la puce active ne passent pas sans navigation.
- Ce que la reprise a pu casser : seul le test e2e change, aucun code de production.
- Étape suivante : `/review task-601 --code`.

## Sonar log
- Sonar : skipped — aucun fichier analysé par Sonar (la seule modification d'api-mail est `e2e/scenarios.yml`, décision humaine du 2026-11-19, task-485). Aucune table de KPIs : la dette n'a pas bougé sur du code analysé.

## Lint log
### client-angular
- Seul `front/e2e/mss-e2e/specs/functional.e2e.ts` change (hors projets `tag:scope:mss`). `npx eslint` sur ce fichier : 0 erreur, 8 avertissements, tous sur des lignes antérieures à la task (aucun sur les lignes 8714-8715 et 13194-13271 du diff). Rien à corriger, aucun commit.
- Vert non marqué : suite `mss-lib` rouge de la branche d'intégration (voir `## Develop log`).

## Lint mobile log
- `npm run lint` : « All files pass linting. » ; ESLint sur les fichiers du diff : 0 erreur, 0 avertissement. Aucune itération, aucun commit.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
Relecteur : agent `reviewer`. Commits relus : api-mail 152a7417, client-mobile c8a4475, client-angular f2189c48.
Serena : indisponible (client-mobile hors périmètre Serena ; api-mail et client-angular limités au catalogue et à un test e2e), repli git grep.

Contrats (4c, `contract_impact.py check`, code 0) :
- api-mcp : aucun impact
- client-mobile : aucun impact (avertissements de lecture tolérante préexistants)
- client-angular : aucun impact (avertissements de lecture tolérante préexistants)

Règle 1b : api-mail ne change aucun comportement atteignable par un endpoint (catalogue seulement). Côté clients :
| Comportement | Test | Preuve rouge |
|---|---|---|
| Confirmation à zéro (raison, sans « Confirmer », « Fermer ») | E2E-FOLDER-009 mobile + weda2 | mobile rouge sur le code non corrigé ; weda2 par mutation de `question()` |
| « Voir les résultats à acquitter » ouvre la file | E2E-FOLDER-009 | **manquante, assertion vraie sans le geste** |
| Rien n'est appliqué ni acquitté | E2E-FOLDER-009 relit le serveur | couvert par le rouge de la question |
| Vue d'une étiquette par l'action de dossier | E2E-TRIAGE-002 v2 | mutation M5 |
| Combinaison « de la vue » | tests de composant | mutation M6 |

4b (clause DoD) : E2E-TRIAGE-002 v2 et E2E-FOLDER-009 v1 au catalogue, aux versions que déclarent les deux clients.

#### À corriger par la reprise
- **B1** — E2E-FOLDER-009 (`Client/Mobile/e2e/specs/functional.spec.ts` ~7308-7312, `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts` ~13235-13239) : après « Voir les résultats à acquitter », le test n'affirme que la ligne du compte rendu, déjà présente dans la Réception avant le geste (masquée par le menu latéral ou la fenêtre, ce que `toBeVisible` ignore). Un `showPending` neutralisé laisse le test vert. Affirmer un état propre à la file (puce « Bio à acquitter » active, ou un message non éligible visible avant le geste et absent après), l'état d'avant affirmé d'abord (consigne `conventions/e2e.md`, revue de task-499), puis preuve par mutation (handler de `folder-show-pending` neutralisé) sur les deux clients, consignée au `## Develop log`.

#### Suggestions (non bloquantes)
- `mail-handling-menu.component.ts` ~145 : hors ligne, l'entrée de la vue d'une étiquette ne fait rien et ne dit rien (weda2 identique).
- `mail-handling-menu.component.ts` ~68 : dossiers d'étiquettes pas encore chargés → repli sur le traitement de vue (weda2 identique).
- `folder-action.service.ts` : la branche `known ?? await this.pendingUids(folder)` (menu « ⋯ » sans uids connus) n'a pas de test de service.

#### Arbitrage humain
- aucun.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED
Relecteur : agent `reviewer`. Diff relu en premier : client-mobile c8a4475..6a324ff, client-angular f2189c48..0ce8dc60 (test e2e seulement, aucun code de production). Rien de cassé ailleurs.
Serena : indisponible (client-mobile hors périmètre ; client-angular limité à un test e2e), repli git grep.
Contrats (4c) : aucun impact pour api-mcp, client-mobile, client-angular (code 0).

#### À corriger par la reprise
- **B1 (récidive)** — `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts` ~13242-13249 : `toHaveCount(0)` sur le message du confrère passe pendant le spinner de chargement (`prepareFolderSwitch` → `isLoading`, les lignes sont remplacées). Une Réception ouverte sans le filtre de la file (`biologyAckFilterActive` perdu) laisserait le test vert. Affirmer d'abord le compte rendu visible (liste chargée), puis l'absence du confrère, et la puce « Bio à acquitter » active ; preuve par mutation `biologyAckFilterActive.set(true)` neutralisé → rouge, consignée.
- Même ordre d'assertions côté mobile (`Client/Mobile/e2e/specs/functional.spec.ts` ~7318-7325), par cohérence : compte rendu visible d'abord, puis confrère absent ; preuve par mutation du filtre de la file côté mobile.

#### Suggestions (non bloquantes)
- L'état d'avant est affirmé sur un chargement antérieur à celui de `chooseFolderAction` (la fenêtre recouvre ensuite la liste) : accepté, la mutation a rougi.

#### Arbitrage humain
- aucun.

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED
Relecteur : agent `reviewer`. Diff de la reprise relu en premier (client-mobile 6a324ff..bd17876, client-angular 0ce8dc60..5db06b05) : test e2e seulement, rien de cassé.
Approved at : api-mail 152a7417, client-mobile bd17876, client-angular 5db06b05.
Serena : indisponible (client-mobile hors périmètre ; client-angular limité à un test e2e), repli git grep (6 recherches).
Contrats (4c) : aucun impact pour api-mcp, client-mobile, client-angular (code 0).
B1 (récidive au passage 2) : corrigé, pas revenu. Règle 1b : « Voir les résultats à acquitter » ouvre la file filtrée, prouvé rouge par les mutations des reprises 1 et 2 sur les deux clients.

#### Suggestions (non bloquantes)
- `Client/Mobile/e2e/specs/functional.spec.ts` ~7320 : affirmer la puce active avant le compte rendu listé (le compte rendu est déjà dans la Réception avant le geste) ; l'absence du confrère peut se lire sur la liste vidée par `paginate`. Les deux défauts visés rougissent déjà.

#### Arbitrage humain
- aucun.

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## E2E log

Socle + 2 scénarios créés — E2E-FOLDER-009 (v1), E2E-TRIAGE-002 (v2).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-mobile et api-mail touchés | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 8 s |
| angular | client-angular et api-mail touchés | ✅ verte (jouée, montage commun) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 6 s |

- Phases : mobile — montage 83 s (build 13 + reset 1 + apphost 30 + seed 39), suite 97 s, parité 0,4 s, démontage 2 s ; angular — backend 84 s, suite 101 s, parité 0,6 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

Socle + 2 scénarios créés : E2E-FOLDER-009, E2E-TRIAGE-002

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-FOLDER-009 | 1 | headless | « Tout marquer comme traité » dit pourquoi aucun message ne peut être marqué | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-TRIAGE-002 | 2 | headless | Traiter les messages de la vue d'un tag laisse le compte rendu de biologie à acquitter | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage 4 (validation finale) — ARRÊT, décision humaine (`questions/task-601.md`)
- Build + tests : api-mail vert de /develop réutilisé (152a7417) ; client-mobile rejoué, build vert, 2602 tests verts (vert marqué) ; client-angular `npm run build` vert, `npm test` **rouge** : `mss-lib` 2 échecs (`design-tokens.spec.ts`, `mail-button-names.spec.ts`), venus de la branche d'intégration (4bcf114a, 9ebb7631), hors diff de la task.
- `npm ci` non rejoué sur client-angular (dépendances déjà installées, build vert).
- Aucune PR ouverte, task laissée en `wip-`.

### Passage 5 (validation finale, reprise après la décision humaine du 2026-12-23) — APPROVED
- Décision humaine (`questions/task-601.md`, option 1) : tests `mss-lib` corrigés sur la branche d'intégration (e0909e7b).
- client-angular synchronisé avec `origin/feature/nova-mss-weda-integration` (fusion 80c7d772, sans conflit) : `npm run build` vert, `npm test` vert (13 projets), vert marqué.
- api-mail : vert de /develop réutilisé (152a7417), puis fusion de `origin/develop` à l'étape 8 (28610694, task-594, sans conflit). client-mobile : vert de /review réutilisé (bd17876), déjà à jour.
- Revue du diff depuis l'approbation : aucun code de la task ajouté après le passage 3 ; seules les fusions de l'intégration (code relu dans son propre cycle).
- DoD : vérifiée (build, tests, tests unitaires et de composant vus rouges, data-testid, catalogue, e2e vert, trou du filet consigné, Stitch consigné avec repli). Règle 1b : sans objet côté api-mail (catalogue seul) ; parcours prouvés par E2E-FOLDER-009 et E2E-TRIAGE-002.

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/441 [awaiting-human-merge]
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/163 [awaiting-human-merge]
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12857 (cible feature/nova-mss-weda-integration) [awaiting-human-merge]

## Timings

*(généré par `tools/timing/report.sh --task task-601 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 52 s | — | — | — | — |
| /develop | ok | 12 min 39 s | 4 (2 min 25 s) | 6 (38 min 58 s) | — | client-mobile 2B/3T, api-mail 1B/2T, client-angular 1B/1T, reprise 2 |
| /review-code | ok | 2 min 13 s | — | — | — | — |
| /sonar | skipped | 0.3 s | — | — | — | aucun fichier analysé par Sonar |
| /mutation | skipped | 4.6 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | ok | 41 s | — | — | — | lint clean, aucune erreur sur le diff |
| /lint-mobile | ok | 31 s | — | — | — | lint clean |
| /e2e | ok | 3 min 39 s | — | — | — | e2e ×2 (3 min 09 s) |
| /review | ok | 3 min 57 s | 3 (1 min 04 s) | 3 (5 min 01 s) | — | client-mobile 1B/1T, client-angular 2B/2T |
| /tech-writer | ok | 46 s | — | — | — | — |
| **Total cycle** | | **25 min 27 s** | **7 (3 min 30 s)** | **9 (44 min 00 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : capture ×6 (38 min 53 s), lint ×2 (33 s)

## Merged
- Date : 2026-12-23 (`/merge task-601 --i-tested`, humain)
- `api-mail` : PR #441 squash-mergée → `7047686868f29136097d94c79ce1f6eed249e89e` ; branche distante supprimée. En retard de 3 commits (task-594, 595, 597) au merge, fusion sans conflit ; CI `develop` ✓ https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51453355571
- `client-mobile` : PR #163 squash-mergée → `647253e789e84e2e7d467d2c2877b461cb6d9571` ; branche distante supprimée ; CI `develop` ✓ https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/51453385710
- `client-angular` : PR 12857 complétée (squash) dans `feature/nova-mss-weda-integration` → `170fa89a` ; branche source supprimée sur TFS ; clone local synchronisé
- Nuit e2e : nuit du 2026-12-23 verte
