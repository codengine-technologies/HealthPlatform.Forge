# todo-task-503.md — Tableau de bord : en retard que personne n'a pris

**Repos**: api-mail, client-angular, client-mobile
**Dependencies**: aucune
**Epic**: E027

> **Origine.** Demande humaine du 2026-12-01 : « le widget "Non affectées" ne me semble pas pertinent, car un médecin
> qui travaille seul sur sa messagerie ne va pas passer son temps à s'affecter ses propres messages », puis « le
> logiciel doit être intelligent, le but c'est de permettre à l'utilisateur d'avoir des outils de pilotage de sa
> messagerie ». Trois solutions ont été présentées (supprimer, signal d'exception, vue d'équipe) ; l'humain a retenu
> la **solution B, le signal d'exception**.
>
> **Ajout du même jour**, sur capture d'écran de la tuile « Bio en attente d'acquittement » de weda2 (« 10 critiques
> dont 31 en retard · 10 critiques ») : « cette répétition est inutile, ajoute le correctif à la task ». Règle 9.
>
> **Pas de `dtos-mss`, justifié** : le contrat ne change pas. Le champ `Unassigned` de `DashboardWorkCountersDto`
> reste, avec ses deux nombres ; seule sa condition de présence se resserre. Le champ `CriticalOverdue` reste servi,
> mais plus aucun client ne l'affiche.
>
> **Choix de la forge, à confirmer avant `/start`** :
> - le drapeau `dashboard_widget_unassigned` est **gardé, sous le même nom** : il coupe désormais la ligne ;
> - la fenêtre de 30 jours est celle proposée à l'humain avec la solution B ;
> - sur weda2, la ligne de la tuile de biologie devient « 10 critiques · 31 en retard », sans « dont » : placé après
>   les critiques, « dont 31 en retard » se lisait comme une part des 10.

## Objectif

La tuile « Non affectées » disparaît du tableau de bord, sur weda2 et sur mobile. À sa place, la tuile « À traiter »
porte une ligne **« dont N en retard que personne n'a pris »**, qui n'apparaît que lorsqu'elle signale une exception :
dans une équipe qui se répartit le travail, un message a dépassé son dernier seuil sans que personne ne l'ait pris.

Un médecin seul ne la voit jamais. Une équipe qui n'attribue pas ses messages non plus. À zéro, rien ne s'affiche.

La tuile de biologie à acquitter, elle, ne dit plus deux fois le nombre de critiques : chaque nombre y figure une
seule fois.

### Pourquoi

Un indicateur de pilotage montre une exception et mène à un geste. « Non affectées » comptait un état normal : tout
message arrive sans attribution. Dans une boîte où personne n'attribue, son nombre était celui de « À traiter ». Le
seul cas qui mérite un signal est le courrier tombé entre deux chaises, que la revue de design nomme « l'état le plus
risqué d'une boîte partagée » (`Docs/specs/anneau-de-traitement/revue-design.md`, ligne 25).

### Ce qui est établi

Lecture du code au 2026-12-01 :

- **Condition actuelle de la tuile.** `MailboxWorkCountersService.IsSharedAsync`
  (`Api/Mail/src/Application/Services/Mailboxes/MailboxWorkCountersService.cs`) sert `Unassigned` dès que le registre
  rend au moins deux rattachements à l'état `Active` pour la boîte (`ListActivePeopleOfMailboxAsync`). Cet état ne
  dit pas qui travaille : un délégataire rattaché un jour et jamais révoqué suffit.
- **Le nombre voulu existe déjà.** `GET api/v1/dashboard/work-counters` rend `unassigned.count` et
  `unassigned.overdue`. La ligne affiche `unassigned.overdue`.
- **La liste filtrée existe déjà.** `GET …/folders/{foldername}/emails/to-handle/page` accepte `overdue` et
  `unassigned`, qui se cumulent. Les deux clients savent afficher et retirer les filtres actifs « En retard » et
  « Non affecté » en tête de liste.
- **Attributions.** `MailAssignment` (`Api/Mail/src/Domain/Entities/MailDb/MailAssignment.cs`) : une ligne par
  message, datée (`At`). Traiter le message clôt l'attribution sans retirer la ligne. Retirer l'attribution supprime
  la ligne (`MailAssignmentService.UnassignAsync`) ; il n'en reste que la trace au journal.
- **Tuiles à retirer.**
  - weda2 : `libs/mss/src/features/dashboard/components/unassigned-kpi-tile/`, montée par
    `mss-dashboard.component.html` sous `dashboard_widget_unassigned`.
  - Mobile : `src/app/features/dashboard/components/unassigned-tile/`, montée par `src/app/home/home.page.html` sous
    le même drapeau.
- **Scénario e2e.** E2E-DASH-002 (version 1, task-499) affirme la tuile « Non affectées » et son nombre.
- **api-mcp** ne lit ni la route ni le champ.
- **Tuile de biologie : deux nombres de critiques sur la même ligne.** Le serveur rend `critical` (comptes rendus
  critiques à acquitter) et `criticalOverdue` (ceux d'entre eux qui sont en retard). Les deux clients affichent les
  deux, avec le même mot « critiques » :
  - weda2 (`biology-ack-pending-kpi-tile.component.html`) : « {critical} critiques », puis « dont {overdue} en
    retard », puis « · {criticalOverdue} critiques ». Quand tous les critiques sont en retard, le même nombre est
    écrit deux fois ;
  - mobile (`biology-ack-pending-tile.component.html`) : « {critical} critiques » dans la tuile, puis « dont
    {overdue} en retard · {criticalOverdue} critiques » dessous.
- Aucun scénario e2e n'affirme le second nombre de critiques (`dashboard-biology-critical-overdue`) ; seuls des
  tests de composant le lisent.

### Règles

1. **La tuile « Non affectées » est retirée** des deux clients. Aucun écran n'affiche plus le nombre total de
   messages sans attribution.
2. **La boîte pratique l'attribution** quand elle réunit deux conditions :
   - au moins **deux personnes actives** (règle de task-499, inchangée) ;
   - au moins **une attribution posée dans les 30 derniers jours** et non retirée, qu'elle soit encore ouverte ou
     close par un traitement. S'attribuer un message à soi-même compte.
3. **Le serveur ne rend le compteur des non-attribués que dans une boîte qui pratique l'attribution.** Ailleurs, il
   est absent de la réponse, comme aujourd'hui dans une boîte à une personne. Registre injoignable : absent aussi, le
   reste de la réponse est rendu.
4. **La ligne.** Sous « dont N en retard » de la tuile « À traiter », la ligne « dont N en retard que personne n'a
   pris » s'affiche quand le compteur est rendu **et** que N est supérieur à zéro. N est le nombre de messages à
   traiter de la Boîte de réception, en retard (règle de task-498) et sans attribution ouverte.
5. **Un clic sur la ligne** ouvre la vue « À traiter » réduite aux messages en retard **et** sans attribution. Les
   deux filtres actifs, « En retard » et « Non affecté », sont visibles en tête de liste et se retirent chacun d'un
   geste. Le nombre de lignes est celui de la tuile.
6. **Drapeau.** `dashboard_widget_unassigned` éteint : pas de ligne. Son commentaire dans `FeatureFlags.cs` et dans
   le seeder dit qu'il commande la ligne, plus une tuile.
7. **En direct** : la ligne suit les évènements existants (message traité, attribué, attribution retirée), comme les
   autres nombres de la tuile.
8. **Performance** (règle d'or 5) : le coût de l'appel des compteurs est mesuré avant et après sur une boîte d'au
   moins 10 000 messages, et consigné. Le chemin de la liste des messages et celui de la liste des dossiers ne
   changent pas.
9. **Tuile de biologie à acquitter : chaque nombre une seule fois.** Le nombre de critiques s'affiche une fois, mis
   en avant comme aujourd'hui. Le nombre de critiques en retard n'est plus affiché : un compte rendu critique
   demande un geste immédiat, en retard ou non.
   - weda2 : « 10 critiques · 31 en retard ». Sans critique : « 31 en retard ». Sans retard : « 10 critiques ».
   - Mobile : « 10 critiques » dans la tuile, « dont 31 en retard » dessous, sans rien après.
   - Le clic sur « en retard » ouvre la même liste qu'aujourd'hui. Rien ne s'affiche à zéro.

### Hors périmètre

- Le retrait du champ `CriticalOverdue` du contrat : il demanderait une publication de `dtos-mss`. Il reste servi.

- La phrase « Non affecté. » de l'état en clair de l'anneau (infobulle de la liste, détail du message) : inchangée.
  Elle n'est plus écrite sur les lignes depuis task-500. Elle reste dite dès que la boîte a deux personnes actives,
  parce que les clients ne connaissent que le nombre de personnes : la conditionner à la pratique de l'attribution
  demanderait de leur servir une information nouvelle.
- Une vue d'équipe « Qui a quoi » (solution C) : à décider plus tard, sur le nombre d'attributions tracées au journal
  (`MailAssigned`) par boîte après quelques semaines de recette.
- La définition de « personne active » dans le registre.
- La tuile « Pour moi » : inchangée.

## Definition of Done

- [ ] Build passes : api-mail, `nx build weda2`, client-mobile (0 erreur).
- [ ] Tests pass : api-mail, `nx test mss-lib`, `nx test weda2`, client-mobile (0 échec).
- [ ] Tests unitaires (api-mail) de la règle « la boîte pratique l'attribution » : deux personnes et une attribution
      de moins de 30 jours ; deux personnes et une attribution de plus de 30 jours ; deux personnes sans attribution ;
      une seule personne avec une attribution récente ; attribution récente close par un traitement (compte) ;
      registre injoignable. Chacun vu rouge.
- [ ] Test d'intégration de bout en bout pour `GET api/v1/dashboard/work-counters`, en boîte partagée (règle 14) : le
      délégataire s'attribue un message du jour ; le titulaire relit les compteurs ; sur une boîte portant un courrier
      à traiter au-delà du dernier seuil sans attribution, la réponse réelle rend `unassigned.overdue` à 1. La trace
      de l'attribution porte le délégataire. Vu rouge (règle 1b).
- [ ] Test d'intégration, cas d'échec, sur la même route : `unassigned` est absent de la réponse réelle dans une
      boîte de deux personnes dont la seule attribution date de plus de 30 jours, dans une boîte de deux personnes
      dont la seule attribution a été retirée, et dans une boîte à une seule personne active. « À traiter », « Pour
      moi » et « Bio à acquitter » sont rendus dans les trois cas. Vu rouge.
- [ ] Test d'intégration de la liste filtrée `overdue=true&unassigned=true` : les messages rendus sont exactement
      ceux que compte `unassigned.overdue`, relus dans la réponse réelle (existant ou ajouté ; vu rouge s'il est
      ajouté).
- [ ] **Mesure** consignée dans le `## Develop log` : coût de l'appel des compteurs avant et après, sur une boîte
      d'au moins 10 000 messages.
- [ ] Aucune migration qui modifie ou supprime des données ; si un index est ajouté, il est relu (règle 7c).
- [ ] Tuiles « Non affectées » supprimées des deux clients, avec leurs tests ; aucune référence morte
      (`mss-unassigned-kpi-tile`, `mss-unassigned-tile`, `dashboard-unassigned-tile`).
- [ ] Tests de composant de la tuile « À traiter », weda2 et mobile, vus rouges : ligne affichée avec le nombre du
      serveur ; absente à zéro ; absente quand `unassigned` n'est pas servi ; absente quand le drapeau est éteint ;
      le clic ouvre la vue « À traiter » avec les deux filtres ; « dont N en retard » inchangé.
- [ ] Tests de composant de la tuile de biologie à acquitter, weda2 et mobile, vus rouges : avec 10 critiques tous en
      retard et 31 en retard, le mot « critiques » n'apparaît qu'une fois dans la tuile ; l'élément
      `dashboard-biology-critical-overdue` n'existe plus ; weda2 affiche « 10 critiques · 31 en retard » ; sans
      critique, « 31 en retard » seul ; sans retard, « 10 critiques » seul ; le clic sur « en retard » ouvre la liste
      d'aujourd'hui.
- [ ] `data-testid` sur la ligne (`dashboard-to-handle-overdue-unassigned`) ; aucun texte en dur hors de la convention
      de chaque client.
- [ ] `python Tools/contracts/contract_impact.py check` : aucun impact (contrat inchangé).
- [ ] client-angular : fichiers listés pour le commit TFS dans le `## Develop log`.
- [ ] Mobile : référence Stitch de l'écran `home` mise à jour (`/stitch-design`, best-effort).
- [ ] Scénario **E2E-DASH-002** passé en **version 2** dans `Api/Mail/e2e/scenarios.yml` (`mobile: requis`,
      `angular: requis`) et implémenté dans les deux clients : en boîte partagée, le test dépose un courrier à
      traiter arrivé au-delà du dernier seuil et un autre arrivé aujourd'hui, tous deux sans attribution. Le
      praticien s'attribue celui du jour. Les compteurs relus du serveur rendent `unassigned.overdue` augmenté de
      un. Le tableau de bord n'a plus de tuile « Non affectées » ; la tuile « À traiter » affiche « dont N en
      retard » et « dont N en retard que personne n'a pris », comme le serveur les compte. Le praticien touche cette
      ligne : la liste montre le courrier ancien et pas celui du jour, filtres « En retard » et « Non affecté »
      visibles. Il le marque « Traité » ; de retour au tableau de bord, le nombre a baissé de un.
- [ ] E2E-DASH-001 rejoué vert, attendu inchangé.
- [ ] `Docs/specs/anneau-de-traitement/specification.md` : § 10 « Tableau de bord » et décision 7 annotés de la
      décision du 2026-12-01 (tuile retirée, ligne d'exception).
- [ ] Aucune donnée de santé dans les journaux ni dans la réponse des compteurs (des nombres seulement).

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, ouvrir « Tableau de bord ».
- Mobile : `cd Client/Mobile && npm start`, onglet « Accueil ».
- Données : une boîte partagée avec un délégataire ; plusieurs courriers à traiter dont un arrivé il y a plus de 14
  jours, sans attribution ; un compte rendu de biologie critique à acquitter depuis plus de 72 heures ; une boîte à
  une seule personne.

1. Boîte partagée où personne n'a rien attribué depuis 30 jours : pas de tuile « Non affectées », pas de ligne « que
   personne n'a pris ». « À traiter » affiche son nombre et « dont N en retard ».
2. S'attribuer un message récent, revenir au tableau de bord : la ligne « dont N en retard que personne n'a pris »
   apparaît sous « À traiter », sans rechargement.
3. Cliquer la ligne : la liste ne montre que les messages en retard sans attribution, filtres « En retard » et « Non
   affecté » visibles. Retirer « Non affecté » : tous les messages en retard reviennent.
4. Attribuer le courrier en retard à un collègue : de retour au tableau de bord, le nombre a baissé. À zéro, la ligne
   a disparu.
5. Depuis un second poste (délégataire), traiter un courrier en retard sans attribution : le tableau de bord du
   titulaire se met à jour sans rechargement.
6. Ouvrir la boîte à une seule personne : ni tuile ni ligne.
7. Éteindre `dashboard_widget_unassigned` dans Flagsmith : la ligne disparaît de la boîte partagée.
8. Tuile de biologie à acquitter, sur une boîte portant des comptes rendus critiques en retard : le nombre de
   critiques n'est écrit qu'une fois. weda2 affiche « N critiques · N en retard ».
9. Refaire 1 à 8 sur le mobile. Sa tuile de biologie affiche « N critiques », puis « dont N en retard » seul.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — aide à l'organisation du cabinet, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable — aucune exigence DSR ne porte sur le tableau de bord.
- **INS** : non applicable — les compteurs ne portent aucun patient.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées. Le compteur est celui de la boîte, vu de toute personne rattachée et active. Sans
  verdict récent de l'opérateur, aucun compteur n'est rendu (règle 14).
- **Interop CI-SIS** : non applicable — aucun échange métier.
- **Tracé PGSSI-S** : aucun acte nouveau. Lire des compteurs n'ouvre aucune donnée de santé. L'attribution, son
  retrait et le traitement restent tracés comme aujourd'hui, au nom de la personne réelle.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui — compteurs calculés dans la base de la boîte, environnement HDS existant ; aucune donnée
  de santé nouvelle.
- **AIPD / impact RGPD** : inchangée — des nombres, aucune donnée de santé ni décision automatisée.

## Branches
- `api-mail` (pushed) : feat/task-503-tableau-de-bord-en-retard-que-personne-n — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-503-tableau-de-bord-en-retard-que-personne-n
- `client-mobile` (pushed) : feat/task-503-tableau-de-bord-en-retard-que-personne-n — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/task-503-tableau-de-bord-en-retard-que-personne-n
- `client-angular` (code-only) : la forge écrit sur la branche extraite dans `Client/Angular/` — au /start : `feature/nova-mss-weda-integration` ; l'humain gère branche, commit, push, PR TFS

## Timings

*(généré par `tools/timing/report.sh --task task-503 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 37 s | — | — | — | — |
| /develop | ok | 1 h 16 min | 62 (4 min 16 s) | 129 (43 min 23 s) | — | api-mail 57B/66T, client-angular 4B/48T, client-mobile 1B/15T, api-mail 6bde80fc, client-mobile 3dfc2ff, client-angular code seul ; E2E-DASH-002 v2 joué seul et vu rouge |
| /review-code | ok | 10 min 36 s | — | — | — | passage 1 APPROVED |
| /sonar | ok | 12 min 48 s | 1 (52 s) | 5 (9 min 17 s) | 2 (50 s) | 1 itération(s), api-mail 1B/5T, QG OK, 0 issue nouveau code, new_coverage 96,2 % |
| /lint-angular | ok | 53 s | — | — | — | 0 erreur |
| /lint-mobile | ok | 26 s | — | — | — | 0 erreur |
| /e2e | ok | 32 min 48 s | — | — | — | e2e ×3 (31 min 27 s), vert (mobile 89, angular 112, 0 flaky) |
| /review | ok | 1 min 06 s | — | — | — | APPROVED, PRs api-mail#388, client-mobile#142 |
| /tech-writer | ok | 16 min 26 s | — | — | — | E027 v0.6 |
| /merge | ok | 6 min 29 s | — | — | — | PRs #388, #142 mergées |
| **Total cycle** | | **2 h 39 min** | **63 (5 min 08 s)** | **134 (52 min 40 s)** | **2 (50 s)** | |

Autres commandes mesurées : lint ×10 (1 min 57 s)

## Develop log

Contrat commun fixé par l'orchestrateur avant le code (règle serveur « la boîte pratique l'attribution », libellés,
`data-testid`, entrée `showUnassignedOverdue`, texte d'E2E-DASH-002 v2) : `scratchpad/t503/contract.md`. Puis trois
agents en parallèle (api-mail, weda2, mobile), chacun dans son sous-dossier de scratchpad, tests ciblés seulement.
L'orchestrateur a ensuite joué la validation complète, une suite à la fois, puis le scénario e2e seul sur chaque
client.

- Repos touchés : api-mail, client-mobile, client-angular (code seul).
- DTOs publiés : aucun changement de DTO (`dtos-mss` non touché, aucune branche créée).
- Interop : aucun changement.
- Commits (poussés) :
  - api-mail : `1d4b29b0` feat(dashboard): le compteur des non-attribués n'est servi que dans une boîte qui pratique
    l'attribution ; `6bde80fc` test(e2e): E2E-DASH-002 version 2.
  - client-mobile : `f9c66ce` feat(mobile): tableau de bord — « en retard que personne n'a pris », biologie sans
    répétition ; `3dfc2ff` test(mobile): E2E-DASH-002 en version 2.
  - client-angular : rien de commité (code seul), 18 fichiers dans l'arbre de `feature/nova-mss-weda-integration`.
- Serena : api-mail utilisé (11 recherches) ; weda2 utilisé (3 recherches, complété par `git grep` pour les
  gabarits et les specs) ; client-mobile : pas de serveur Serena, `git grep`.
- Aucune migration, aucun index (règle 7c sans objet).

### Validation complète (orchestrateur, une suite à la fois)

- **api-mail** `6bde80fc` : build 0 erreur, 0 avertissement ; domain 388, infrastructure 749, api 1 419, application
  4 449, intégration 1 415 (+17 ignorés, dont le harnais de mesure), tous verts ; aucun `FATAL`.
- **client-mobile** `3dfc2ff` : `npm run build` OK ; suite complète 2 183 verts.
- **client-angular** (arbre, non commité) : `nx build weda2` OK ; `mss-lib` 2 415 verts (203 fichiers, `npx vitest run
  --pool=forks` depuis `libs/mss`) ; `nx test weda2` 2 684 verts (107 fichiers, relancé avec `--output-style=static`
  pour lire le nombre de tests, que la sortie par défaut de Nx masque).
- `python Tools/contracts/contract_impact.py check` : sortie 0, aucun impact (api-mcp, client-mobile, client-angular ;
  avertissements de lecture tolérante antérieurs à la task).
- Vert marqué (`Tools/green/green.py`) : api-mail `6bde80fc`, client-mobile `3dfc2ff0`, client-angular `cff2d4a2` +
  arbre modifié.

### E2E-DASH-002 v2 joué seul, avec preuve par mutation (orchestrateur, bancs `--serve-only`)

| Client | Jeu | Résultat |
|---|---|---|
| mobile | E2E-DASH-002 | vert (39,5 s) |
| mobile | mutation ME1 : la ligne n'est jamais affichée (`showUnassignedOverdue() && Date.now() < 0` dans `to-handle-tile.component.ts`), recompilation prouvée (`ngserve.log` : 1 → 2 bundles) | **rouge** sur « après les dépôts et l'attribution — « dont N en retard que personne n'a pris » » (`Expected: "dont 1 en retard que personne n'a pris"`, élément absent) |
| mobile | fichier restauré (3e bundle), E2E-DASH-002 et E2E-DASH-001 | 2 verts |
| weda2 | E2E-DASH-002 | vert (25,0 s) |
| weda2 | mutation E1 : `@if (unassignedOverdue() > 503503)` dans `to-handle-kpi-tile.component.html` | **rouge** sur « « dont N en retard que personne n'a pris » : le nombre est celui du serveur » (élément absent) |
| weda2 | fichier restauré (identique à l'octet), E2E-DASH-002 et E2E-DASH-001 | 2 verts |

Les autres mutations prévues par les agents (ME2 à ME4, E2 à E5) ne sont pas jouées. Les voies complètes restent à
`/e2e`.

### client-angular — fichiers à commiter sur TFS

Liste régénérée par `git -C Client/Angular status --short -uall` après la dernière modification (18 entrées, branche
`feature/nova-mss-weda-integration`). Les raisons par fichier sont dans la section weda2 ci-dessous ; s'y ajoute
`front/libs/mss/src/core/services/mss-api.service.ts` (commentaire de `getDashboardWorkCounters` mis à jour par
l'orchestrateur : la condition de présence de `unassigned`).

```
 M front/e2e/mss-e2e/specs/functional.e2e.ts
 M front/e2e/mss-e2e/support/e2e-backend.ts
 M front/libs/mss/src/core/models/dashboard-work-counters.model.ts
 M front/libs/mss/src/core/services/mss-api.service.ts
 M front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.html
 M front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.scss
 M front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.spec.ts
 M front/libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.ts
 M front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.html
 M front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.spec.ts
 M front/libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.ts
 D front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.html
 D front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.scss
 D front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.spec.ts
 D front/libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.ts
 M front/libs/mss/src/features/dashboard/mss-dashboard.component.html
 M front/libs/mss/src/features/dashboard/mss-dashboard.component.spec.ts
 M front/libs/mss/src/features/dashboard/mss-dashboard.component.ts
```

### Passe qualité (/simplify)

- Appliquée par chaque agent sur son diff avant le commit (réutilisation, simplification), tests ciblés rejoués
  verts ; la validation complète ci-dessus porte sur le code après la passe. Aucun commit séparé.
- api-mail : le test du médecin seul réutilise l'outil de lecture JSON ; une assertion commune pour les cas d'échec.
  Contrôles mécaniques (S125, xUnit1045, xUnit2032, CA1068, CA1861, CA1826) : 0 ligne (3 commentaires avec « ; »
  réécrits avant le commit).
- client-mobile : aucune entrée dupliquée ; forme d'entrée reprise de `work-filter-bar`.
- client-angular (code seul, non commité) : la ligne d'exception réutilise la classe `to-handle-kpi-tile__overdue`,
  aucune règle SCSS ajoutée.
- Sautés (porteurs de contrat ou hors périmètre) : dtos-mss, interop-cda, sdk, devops, psc-proxy-*.

### DOD self-check

- Faits et vérifiés par commande : builds et suites des trois dépôts ; tests unitaires de la règle ; tests
  d'intégration de `GET dashboard/work-counters` (boîte partagée, trois cas d'échec, trace au nom de la délégataire) ;
  liste filtrée `overdue=true&unassigned=true` (test de task-499, et la même affirmation sur la boîte 5031) ; mesure
  avant / après ; aucune migration ; tuiles supprimées sans référence morte ; tests de composant des deux clients ;
  `data-testid` ; `contract_impact` ; liste TFS ; E2E-DASH-002 v2 au catalogue et dans les deux clients, vu rouge ;
  E2E-DASH-001 vert sur les deux clients ; spécification annotée (`a60e5fa`) ; aucune donnée de santé dans les
  journaux ni dans la réponse.
- **Stitch `home` (best-effort)** : `edit_screens` lancé une fois sur l'écran `8c3d240e346f42f8a4bbd55c57f98a70`,
  expiré ; contrôlé plus de 15 minutes après, la capture est la même (`files/17443358210974610944`). L'édition n'a
  pas pris : la maquette reste à mettre à jour par l'humain dans l'interface Stitch.
- Différés : voies e2e complètes (`/e2e`) ; observation manuelle (HAG).

### Points ouverts relevés par les agents

1. **Mesure de l'appel entier** : l'effet de la lecture ajoutée est sous le bruit entre tirs (± 6 ms). Seule la
   lecture mesurée seule est sûre (0,7 ms, 0,5 % de l'appel). La cause des deux groupes de médianes (vers 160 ms et
   vers 171 ms) n'est pas établie ; les deux autres agents compilaient sur le poste pendant les tirs.
2. **Le parcours e2e ne prouve pas que le serveur retire `unassigned`** : sur le banc, des attributions laissées par
   d'autres scénarios font déjà une boîte qui pratique l'attribution. Cette preuve repose sur les tests d'intégration
   d'api-mail.
3. **Absence dans le JSON** : les tests d'intégration affirment l'absence de l'objet (`"unassigned":{`), forme
   reprise de task-499 ; ils toléreraient `"unassigned":null`. En production le champ est omis (`WhenWritingNull`).
4. **weda2, Prettier** : rouge sur 5 fichiers qui l'étaient déjà avant la task (3 gabarits, 1 SCSS, 1 spec), non
   reformatés (consigne « prettier-fichier-existant »).
5. **Commentaire de `dtos-mss`** : celui de `DashboardWorkCountersDto.Unassigned` décrit encore l'ancienne condition
   (deux personnes actives). Dépôt hors périmètre, pas de republication pour un commentaire.
6. **Mobile** : `text-align: start` ajouté au mixin partagé `_work-overdue.scss` (trois tuiles), sans effet sur une
   ligne unique.

### Journal de l'agent api-mail

Branche `feat/task-503-tableau-de-bord-en-retard-que-personne-n`, deux commits **locaux**, rien de poussé.
La suite complète n'a pas été jouée (consigne) : seuls des tests ciblés l'ont été.

#### Commits

| SHA | Message |
|---|---|
| `1d4b29b0` | `feat(dashboard): le compteur des non-attribués n'est servi que dans une boîte qui pratique l'attribution (task-503)` |
| `6bde80fc` | `test(e2e): E2E-DASH-002 version 2, le retard que personne n'a pris (task-503)` |

12 fichiers, +416 / −48 par rapport à `origin/develop`. Aucune migration, aucun index, `dtos-mss` non touché.

#### Ce qui change

`GET api/v1/dashboard/work-counters` ne rend `unassigned` que si la boîte pratique l'attribution : au moins 2
personnes actives **et** une ligne `MailAssignments` avec `At >= maintenant − 30 jours` (UTC, `TimeProvider`, borne
incluse). Sinon le champ est `null`, donc omis du JSON en production (`Program.cs`, `WhenWritingNull`, inchangé).
`toHandle`, `forMe`, `biologyPending` sont toujours rendus. La liste `to-handle/page` n'est pas touchée.

Le registre est interrogé d'abord : une boîte à une personne ne fait aucune lecture de plus qu'avant. Seule une boîte
d'au moins deux personnes paie la lecture ajoutée (un `EXISTS`).

#### Fichiers par rôle

Code de production :
- `src/Application/Services/Mailboxes/MailboxWorkCountersService.cs` : règle `PractisesAssignmentAsync`, constante
  `AssignmentPracticeDays = 30`, `TimeProvider` injecté, message de journal reformulé (aucune donnée de santé).
- `src/Application/Services/Repository/IMailAssignmentRepository.cs` : `AnyAssignedSinceAsync(DateTime since, …)`.
- `src/Infrastructure/Repositories/MailDb/MailAssignmentRepository.cs` : son implémentation
  (`AnyAsync(a => a.At >= since)`).

Commentaires seulement :
- `src/Application/Constants/FeatureFlags.cs`, `src/AppHost/FlagsmithSeeder.cs` : `dashboard_widget_unassigned`
  commande la ligne « dont N en retard que personne n'a pris », plus une tuile. Nom gardé.
- `src/Api/Controllers/V1/DashboardController.cs` : documentation de la route.

Catalogue e2e :
- `e2e/scenarios.yml` : E2E-DASH-002 en `version: 2`, titre et attendu du § 3 du contrat, mot pour mot. `seed`,
  `clients`, `mode`, `origine` inchangés.

Tests :
- `tests/mss.mail.application.tests/Services/Mailboxes/MailboxWorkCountersServiceTests.cs` : tests unitaires de la règle.
- `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.AssignmentPractice.cs` (nouveau) : trois
  tests de bout en bout, boîtes 5031, 5032, 5033 (inutilisées ailleurs).
- `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.WorkCounters.cs` : test du médecin seul
  durci, deux tests de task-499 adaptés, horloge réglable.
- `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.WorkCountersCost.cs` : le harnais de mesure
  chronomètre la lecture ajoutée et relit son plan.
- `tests/mss.mail.integration.tests/UseCases/UseCaseHttpHost.cs` : l'hôte de test passe l'horloge au service.

#### Comportement → test → preuve rouge

Deux sortes de preuve. « Avant le code » : test écrit d'abord et joué sur le code de `develop`. « Mutation Mn » : défaut
réinjecté, compilation prouvée (`build=0` pour les deux projets de test), rouge sur l'assertion prévue, restauration
par copie, recompilation, vert. Les dix mutations ont été rejouées sur le code final, juste avant le commit.

| Mutation | Défaut réinjecté |
|---|---|
| M1 | la fenêtre de 30 jours est ignorée (deux personnes suffisent, règle de task-499) |
| M2 | le nombre de personnes est ignoré (une suffit) |
| M3 | fenêtre de 31 jours |
| M4 | fenêtre de 29 jours |
| M5 | registre injoignable : la boîte est tenue pour partagée |
| M6 | le compteur n'est jamais servi |
| M7 | borne des 30 jours exclue (`>` au lieu de `>=`, dans le dépôt) |
| M8 | seules les attributions encore ouvertes comptent (dans le dépôt) |
| M9 | l'attribution est tracée sous un autre acte (`MailAssignmentService`) |
| M10 | mutation du test : le titulaire, pas la délégataire, pose l'attribution |

##### Tests unitaires (`MailboxWorkCountersServiceTests`)

| Comportement | Test | Preuve rouge |
|---|---|---|
| 2 personnes, attribution de moins de 30 jours : servi, tous les compteurs rendus | `AMailboxOfTwoPeople_WithAnAssignmentOfLessThanThirtyDays_GetsEveryCounter_WithItsOverdue` | M6 |
| Borne incluse : 0 jour, 29 j 23 h 59 min 59 s, 30 jours exactement | `AnAssignmentOfThirtyDaysOrLess_MakesAMailboxThatAssigns` (3 cas) | M4 (2 cas), M6 (3 cas) |
| 2 personnes, seule attribution de plus de 30 jours : absent, non compté | `AMailboxOfTwoPeople_WhoseOnlyAssignmentIsOlderThanThirtyDays_HasNoUnassignedCounter_AndDoesNotCountIt` (30 j + 1 s, 31 j, 400 j) | M1 (3 cas), M3 (2 cas) |
| 2 personnes sans attribution : absent | `AMailboxOfTwoPeople_WithoutAnyAssignment_HasNoUnassignedCounter_AndDoesNotCountIt` | M1 |
| 1 personne, attribution récente : absent, aucune attribution lue | `AMailboxOfASinglePerson_WithARecentAssignment_HasNoUnassignedCounter_AndDoesNotCountIt` | M2 |
| Attribution récente close par un traitement : servi | `ARecentAssignmentClosedByATreatment_StillMakesAMailboxThatAssigns` | M6 (voir la réserve 2) |
| Registre injoignable : absent, le reste rendu | `AnUnreachableRegistry_DropsTheUnassignedCounter_AndServesTheRest` | M5 |

##### Tests d'intégration (`GET api/v1/dashboard/work-counters`, vraie pile HTTP, PostgreSQL du fixture, Dovecot, vrai client du registre)

| Comportement | Test | Preuve rouge |
|---|---|---|
| Boîte partagée : absent tant que personne n'a rien attribué ; la délégataire s'attribue le courrier du jour ; le titulaire lit `unassigned` = (2, 1), dont le courrier de 20 jours en retard | `OnceTheDelegateAssignsALetterToHerself_TheHolderReadsTheOverdueNobodyTook_AndTheJournalNamesTheDelegate` | avant le code (absent avant l'attribution) ; M1 ; M6 (servi après) |
| La trace `MailAssigned` porte la délégataire (RPPS, rôle `Delegate`, UID), lue dans le journal | même test | M9 (trace absente), M10 (la trace porte le titulaire) |
| Registre injoignable dans une boîte qui pratique l'attribution : absent, le reste rendu | même test, dernier bloc | M5 |
| Échec (a) : seule attribution de plus de 30 jours. À 30 jours exactement elle compte, une seconde plus tard `unassigned` est absent ; `toHandle` (3, 3), `forMe` (1, 1), `biologyPending` (1, 1) rendus | `AnAssignmentOlderThanThirtyDays_NoLongerMakesAMailboxThatAssigns_AndTheRestIsServed` | avant le code ; M1, M3 (absent) ; M4, M7 (borne incluse) |
| Échec (b) : seule attribution retirée : absent ; les trois autres compteurs rendus | `ARemovedAssignment_NoLongerMakesAMailboxThatAssigns_AndTheRestIsServed` | avant le code ; M1 |
| Échec (c) : boîte à une personne qui s'attribue un message : absent ; le reste rendu ; registre injoignable : absent | `Unassigned_IsAbsentForASinglePersonMailbox_EvenWhenSheAssignsToHerself_AndWhenTheRegistryIsUnreachable` (durci) | M2, M5 |
| Une attribution close par un traitement compte encore | `AMessageWithoutMessageId_IsToHandle_Overdue_AndUnassigned_InTheCountersAndTheFilteredList` et `AMailboxWithoutAnyOpenLoop_ServesEveryTileAtZero` (adaptés) | rouges après le code tant qu'ils n'avaient pas d'attribution ; M8 |

Pour dater une attribution à plus de 30 jours, **aucune écriture en base** : l'attribution est posée par la vraie route,
son instant est relu en base, puis l'horloge du test (`TimeProvider` de l'hôte, celle des compteurs) est avancée à
`At + 30 jours`, puis `At + 30 jours + 1 seconde`.

##### Liste filtrée `to-handle/page?overdue=true&unassigned=true`

Le test existant `TheOverdueAndUnassignedLists_ServePageByPage_ExactlyWhatTheTilesCount` (task-499, non modifié)
l'affirme déjà : les messages rendus sont `[CriticalReport]` et le total vaut `unassigned.overdue`. Il reste vert.
Le test 5031 ajoute la même affirmation sur sa boîte (`[OldLetter]`, total = `unassigned.overdue`). Cette assertion
ajoutée n'a pas de preuve rouge propre : le code de la liste n'a pas changé.

#### Tests ciblés joués (verdict complet lu : aucun `FATAL`, aucun `Test Run Failed`)

| Tir | Résultat |
|---|---|
| 3 tests neufs sur le code de `develop` | 0 / 3, rouges sur `Assert.DoesNotContain("unassigned")` |
| Après le code, tests de task-499 non adaptés | 7 / 9, les 2 rouges attendus (4997, 4999) |
| Dix mutations sur le code final | toutes rouges, `build=0`, sur les tests du tableau |
| Code restauré après mutations | unitaires 15 / 15, intégration 9 / 9 |
| Classe `FolderOperationsEndToEndTests` (code final) | 135 verts, 1 sauté (le harnais de mesure), total 136, 1 min 33 |
| Unitaires `MailboxWorkCountersServiceTests`, `MailAssignmentServiceTests`, `MailHandlingServiceTests` | 63 / 63 |
| `mss.mail.api.tests` : catalogue e2e (`ScenarioCatalogTests`, parité, porte), tableau de bord, drapeaux | 185 / 185 |
| `dotnet build HealthPlatform.Api.Mail.sln` | 0 erreur, 0 avertissement |
| `python Tools/contracts/contract_impact.py check` | sortie 0, aucun impact (api-mcp, client-mobile, client-angular) |

#### Mesure (règle 8)

Harnais de task-499 (`MSS_MEASURE_WORK_COUNTERS=1`) : boîte de 12 000 messages (9 000 en Boîte de réception), 400
attributions sur 60 jours, deux personnes actives. Médiane / p95 de 25 appels après 3 tours de chauffe.

`GET dashboard/work-counters`, l'appel entier :

| Tir | Médiane (ms) | p95 (ms) |
|---|---|---|
| Avant, tir 1 (code de `develop`) | 162,1 | 176,1 |
| Avant, tir 2 | 163,8 | 175,3 |
| Après, tir 1 | 173,3 | 179,9 |
| Après, tir 2 | 171,6 | 178,4 |
| Alterné, sans la lecture ajoutée (témoin), 3 tirs | 170,7 / 170,6 / 161,5 | 179,1 / 178,4 / 172,8 |
| Alterné, code de la branche, 3 tirs | 159,1 / 171,7 / 160,8 | 163,5 / 181,3 / 167,4 |

Lecture : les deux premiers « après » sont 9 ms au-dessus des « avant ». Le tir alterné, joué dans la même fenêtre de
temps, montre que cet écart ne vient pas de la lecture ajoutée : le témoin sans la lecture rend les mêmes valeurs
(161 à 171 ms) que la branche (159 à 172 ms). Les dix médianes se rangent en deux groupes, vers 160 ms et vers
171 ms, sans lien avec la variante. **La cause de ces deux groupes n'est pas établie** (le poste jouait aussi les
builds des deux autres agents).

La lecture ajoutée, mesurée seule :

| Mesure | Résultat |
|---|---|
| `AnyAssignedSinceAsync` par le dépôt, 400 attributions | 0,7 ms médiane, 0,9 ms p95 |
| Plan, pire cas (aucune ligne dans la fenêtre, table lue en entier), 400 lignes | `Seq Scan`, 6 pages, 0,04 ms |
| Même pire cas à 12 400 lignes toutes hors fenêtre (base jetable du harnais) | `Seq Scan`, 263 pages, 0,80 ms ; 1,3 ms par le dépôt |

**Index : non nécessaire.** La table porte au plus une ligne par message attribué. Lue en entier à 12 400 lignes, plus
que la boîte n'a de messages, elle coûte 0,8 ms, soit 0,5 % de l'appel. Aucune migration.

Le chemin de la liste des messages et celui de la liste des dossiers ne sont pas touchés. Les mesures ont été prises
avant le renommage d'une variable locale par la passe qualité ; le code de production est sinon identique.

#### Contrôles mécaniques

Les six expressions du brief, jouées sur `git diff origin/develop -- '*.cs'` : **0 ligne** chacune. La première en
avait trouvé trois (commentaires avec « ; »), corrigées avant le commit. En plus : fins de ligne CRLF conservées sur
les 12 fichiers, aucun octet suspect, aucune ligne ajoutée de plus de 150 caractères.

Passe qualité avant commit : le test du médecin seul réutilise l'outil de lecture JSON, et l'assertion commune des cas
d'échec affirme la présence de `toHandle`, `forMe` et `biologyPending` dans le JSON réel.

#### Serena

Serena : utilisé (11 recherches, en lecture seule : `find_symbol`, `find_referencing_symbols`, `find_implementations`).
Il a confirmé les trois sites de construction du service et l'unique implémentation du dépôt.

#### Ouvert ou douteux

1. **Mesure de l'appel entier** : l'effet de la lecture ajoutée est sous le bruit entre tirs (environ ± 6 ms). Seule
   la lecture mesurée seule (0,7 ms) est sûre. La cause des deux groupes de médianes n'est pas établie.
2. **Test unitaire « close par un traitement »** : au niveau du service, le dépôt est simulé, donc ce test ne peut pas
   distinguer une attribution ouverte d'une close. La vraie preuve est en intégration (M8, tests 4997 et 4999).
3. **Catalogue en version 2 commité** : la porte de parité sera rouge tant que les deux clients n'implémentent pas
   `scenario('E2E-DASH-002', 2)`.
4. **Absence dans le JSON** : les tests affirment l'absence de l'objet (`"unassigned":{`), forme reprise de task-499.
   Ils toléreraient `"unassigned":null`. En production le champ est omis.
5. **Pour les agents des clients** : dans le banc e2e, une attribution laissée par un autre scénario (E2E-RING-003
   attribue un message à la délégataire) fait déjà une boîte qui pratique l'attribution. `unassigned` peut donc être
   servi avant le geste du scénario. Non vérifié de mon côté.
6. `Dtos` : le commentaire de `DashboardWorkCountersDto.Unassigned` décrit encore l'ancienne condition. Non touché
   (dtos-mss hors périmètre).
7. Non fait, à la charge de l'orchestrateur : suite complète d'api-mail, push, `Docs/specs/…`, voies e2e.
   `metrics/timings.jsonl` (plan de contrôle) a été complété par `measure.sh` et n'est pas commité.

Journaux et scripts : ce dossier (`mutations/`, `mutations-final.log`, `mutations-final-failures.txt`, `ab/`,
`measure-*.md`, `mutate.py`, `run_mutations.sh`, `run_ab_measure.sh`, `run_worst_case.sh`).

### Journal de l'agent client-mobile

Dépôt `D:/TechWatch/HealthPlatform/Client/Mobile`, branche `feat/task-503-tableau-de-bord-en-retard-que-personne-n`.
Deux commits **locaux**, rien de poussé. Arbre de travail propre.

#### Commits

| SHA | Message |
|---|---|
| `f9c66ce` | `feat(mobile): tableau de bord — « en retard que personne n'a pris », biologie sans répétition (task-503)` |
| `3dfc2ff` | `test(mobile): E2E-DASH-002 en version 2 — le retard que personne n'a pris (task-503)` |

#### Fichiers

**Supprimés** (`git rm`) : `src/app/features/dashboard/components/unassigned-tile/unassigned-tile.component.{ts,html,scss,spec.ts}`.

**Modifiés, code** :
- `src/app/features/dashboard/components/to-handle-tile/to-handle-tile.component.{ts,html}` : entrée
  `showUnassignedOverdue = input(true)`, calcul `unassignedOverdue`, `openUnassignedOverdue()`, bouton
  `dashboard-to-handle-overdue-unassigned`.
- `src/app/features/dashboard/components/_work-overdue.scss` : `text-align: start` (ligne longue qui passe à la ligne).
- `src/app/features/dashboard/components/biology-ack-pending-tile/biology-ack-pending-tile.component.{html,scss,ts}` :
  `dashboard-biology-critical-overdue` et son style retirés.
- `src/app/home/home.page.html`, `src/app/home/home.module.ts` : tuile démontée, entrée liée à
  `isWidgetVisible('dashboard_widget_unassigned')`.
- Commentaires seuls (la tuile « Non affectées » y était nommée) : `core/models/dashboard.model.ts` (champ `unassigned`
  **gardé**), `core/services/mss-api.service.ts`, `features/dashboard/services/dashboard-work-counters.service.ts`,
  `features/mail/components/work-filter-bar/work-filter-bar.component.ts`, `features/mail/services/mail-state.service.ts`,
  `inbox/inbox.page.ts`.

**Modifiés, tests** : `to-handle-tile.component.spec.ts`, `biology-ack-pending-tile.component.spec.ts`,
`home/home.page.spec.ts`, `inbox/inbox.page.spec.ts`, `dashboard-work-counters.service.spec.ts` (commentaire),
`e2e/specs/functional.spec.ts`, `e2e/support/e2e-backend.ts` (`OtherDevice.unassign`).

**Ajoutés** : aucun. `src/app/features/dashboard/testing/dashboard-testing.ts` : inchangé (aucune référence à la tuile).

Références mortes : `git grep "mss-unassigned-tile|dashboard-unassigned|UnassignedTile|critical-overdue"` ne rend plus
que trois assertions d'absence (spec d'accueil, spec de biologie, E2E-DASH-002).

#### Choix à connaître

- **Forme de l'entrée** : aucun composant du tableau de bord n'avait d'entrée. J'ai repris la forme du voisin le plus
  proche, `work-filter-bar` (task-499) : entrée signal `input(true)`.
- **Condition d'affichage** : `showUnassignedOverdue()` **et** `unassigned?.overdue > 0`, indépendante de
  « dont N en retard » (le contrat ne lie pas les deux lignes).
- **Entrée de la boîte** : l'intention `{ filter: ToHandle, unassigned: true, overdue: true }` existait déjà (elle était
  posée par « dont N en retard » de l'ancienne tuile). Recensement des points d'entrée de `requestInboxIntent` sur tout
  `src/` : `to-handle-tile` (3), `for-me-tile` (2), `biology-ack-pending-tile` (2), `messaging-counters-widget` (2).
  Plus aucun ne pose `unassigned` seul.
- **E2E-DASH-002** : l'écart « +2 non affectées » lu au dépôt (version 1) est retiré, parce que `unassigned` peut être
  absent avant le geste d'attribution. À la place, après l'attribution : `unassigned` servi et stable, la liste
  `to-handle/page?overdue=true&unassigned=true` (toutes pages) porte le courrier ancien, et `unassigned.overdue` vaut
  la longueur de cette liste. La DoD dit « augmenté de un » ; le contrat (§ 3) dit « compte le courrier ancien » : j'ai
  suivi le contrat. L'écart de −1 après « Traité » est, lui, mesuré depuis ce relevé stable.

#### Comportement → test → preuve rouge

Preuves par mutation : `mutate_unit.py` (même dossier). Chaque tour applique la mutation (ancre trouvée une fois,
marqueur recompté), joue les specs ciblées, restaure à l'octet près. **Compilation prouvée** par la ligne `TOTAL` de
Karma sous mutation (les tests ont tourné : 113 puis 112 tests, comme sans mutation). Détail : `mutations-unit.md`.

| Comportement | Test | Preuve rouge |
|---|---|---|
| Ligne affichée avec le nombre du serveur, bouton, même classe que « dont N en retard », placée dessous | to-handle spec, « shows the line with the number the server counts… » | Rouge avant le code. MT1 (affiche le retard de « À traiter ») : `'dont 4…' to be 'dont 3…'`. MT9 (ordre inversé) : rouge sur l'ordre |
| Absente à zéro | « shows no line when no unassigned loop is overdue… » | MT2 (`>= 0`) : rouge, bouton présent |
| Absente quand `unassigned` vaut `null` | « shows no line when the server sends `unassigned: null` » | MT3 (`?? 1`) : rouge |
| Absente quand la clé est omise (forme réelle, `WhenWritingNull`) | « shows no line when the server omits `unassigned`… » | MT3 : rouge |
| Absente quand `showUnassignedOverdue` est faux, le reste de la tuile inchangé | « shows no line when `showUnassignedOverdue` is false… » | MT4 (drapeau ignoré) : seul ce test rouge |
| Affichée par défaut (fail-open) et à vrai | « shows the line by default, and when … is true » | Rouge avant le code. MT5 (`input(false)`) : « entrée non liée » rouge |
| Le toucher pose `{ ToHandle, unassigned, overdue }` et navigue vers `/tabs/messages` | « a touch opens « À traiter » reduced to the overdue loops nobody took » | Rouge avant le code. MT6 (sans `unassigned`) : rouge sur l'intention. MT7 (sans navigation) : rouge sur `navigateByUrl` |
| Suit les compteurs (apparaît, disparaît à zéro) | « follows the counters… » | Rouge avant le code. MT1, MT2 : rouge |
| Ne déborde pas d'une tuile de 358 px (téléphone de 390 px) ni de 220 px (retour à la ligne) | « the line stays inside a tile of 358 px », « … 220 px, wrapping » | Rouges avant le code. MT8 (`white-space: nowrap`) : 220 px rouge, `263,3 ≤ 204,5` attendu |
| « dont N en retard » inchangé | tests existants + assertion dans le premier test | Tests de task-499, non rejoués en mutation (code non touché) |
| Accueil : plus de tuile « Non affectées » | home spec, « has no « Non affectées » tile any more… » | Rouge avant le code. MH3 (tuile remontée) : rouge |
| Accueil : l'entrée de la tuile suit `dashboard_widget_unassigned` | « flag … ON », « flag … OFF » | Rouges avant le code (`undefined`). MH1 (toujours vrai) : OFF rouge. MH2 (inversé) : les deux rouges |
| Biologie : 10 critiques tous en retard, 31 en retard → « critiques » une fois, « dont 31 en retard » seul, plus de `dashboard-biology-critical-overdue` | bio spec, « says each number once… » | Rouge avant le code (`'dont 31 en retard · 10 critiques'`). MB1 (code de task-499 remis) : rouge |
| Biologie : « dont N en retard » seul quand une partie des critiques est en retard | « says « dont N en retard » alone when only some… » | MB1 rejoué : `'dont 3 en retard · 1 critique' to be 'dont 3 en retard'` |
| Biologie : le toucher de « en retard » ouvre la même liste qu'avant | test existant « « dont N en retard » opens the bio-ack filter… » | MB2 (sans `overdue`) : rouge |
| Boîte : l'entrée par la ligne demande la page `overdue` **et** `unassigned`, deux filtres visibles | inbox spec, « « dont N en retard que personne n'a pris » : la page du serveur… » (nouveau) | MI1 (l'intention perd `unassigned`) : rouge sur la requête |
| Boîte : retirer « En retard » garde « Non affecté » | inbox spec, « retirer « En retard » garde « Non affecté »… » (nouveau) | MI2 (les deux retirés) : rouge sur la requête |

Deux tests écrits puis **retirés**, parce que la mutation a montré qu'ils ne pouvaient pas rougir :
- biologie, une boucle sur trois valeurs de `criticalOverdue` dans un seul test : le service des compteurs, fourni au
  niveau du `TestBed`, ne relit pas entre deux rendus, donc les tours 2 et 3 relisaient le premier relevé. Remplacé par
  un test simple, vu rouge (MB1 rejoué).
- tuile « À traiter », « absente en panne » : en panne le bloc entier n'est pas rendu, aucune mutation ne l'affiche.

#### Tests ciblés joués (tous par `Tools/timing/measure.sh`, `--kind test`)

| Passage | Specs | Résultat |
|---|---|---|
| Avant le code | to-handle, biologie, accueil | **10 FAILED, 40 SUCCESS** (les 10 rouges attendus) |
| Après le code | + boîte, service des compteurs | 118 SUCCESS |
| Mutations, tours 1 à 9 | to-handle, biologie, accueil, boîte (113 tests) | 7, 10, 3, 1, 6, 1, 1, 1, 1 FAILED — chacun sur l'assertion visée |
| Mutation, tour 1 rejoué | les mêmes (112 tests) | 8 FAILED |
| Final (après la dernière modification) | to-handle, biologie, accueil, boîte, service des compteurs, for-me, work-filter-bar, `mss-api.work-counters`, `mail-state.work-filters` | **142 SUCCESS, 0 FAILED** |

Non joués, comme demandé : suite complète, `npm run build`, voie e2e.

#### ESLint, type-check, fins de ligne (après la dernière modification)

- `ESLINT_USE_FLAT_CONFIG=false npx eslint` sur les 19 fichiers `.ts` et `.html` touchés, e2e compris : **0 erreur,
  0 avertissement**. Sans la variable, ESLint 9 sort en erreur et ne lint rien (conventions/angular.md).
- `npx tsc --noEmit -p e2e/tsconfig.json` : **0 erreur**.
- `npx ngc -p tsconfig.app.json --noEmit` (gabarits en mode strict, sans rien émettre) : **code 0**, aucun diagnostic
  sur les fichiers de la task. Il prouve ce que le spec d'accueil ne voit pas (`CUSTOM_ELEMENTS_SCHEMA`) :
  `showUnassignedOverdue` est bien une entrée de `mss-to-handle-tile`, et plus rien n'importe la tuile supprimée.
  Joué deux fois, la seconde hors du harnais de mesure (relecture de la sortie).
- Fins de ligne : les 21 fichiers touchés sont entièrement en CRLF (lignes CRLF = lignes), aucun mélange, aucun
  octet de contrôle.

#### Largeur de 390 px

Vérifié par test, pas à l'œil : dans une tuile de 358 px (390 − 2 × 16 px de marge de page), « dont 1234 en retard que
personne n'a pris » tient sur **une** ligne (le bouton mesure environ 247 px pour 326 px disponibles). À 220 px, il passe
à la ligne et reste dans la tuile. **Non vérifié** : le rendu dans l'application servie (aucune capture).

#### E2E-DASH-002 version 2 — mutations prévues pour la preuve rouge (à jouer par l'orchestrateur)

Le test est écrit et compile ; **il n'a jamais été joué**. Banc `--serve-only`, puis
`playwright --grep E2E-DASH-002`. Avant chaque jeu : compter « Application bundle generation complete » dans
`e2e/headless/out/logs/ngserve.log` (doit monter, sans `[ERROR]`), attendre ~15 s, et rejouer le témoin restauré.

| Mutation (toutes compilent) | Fichier | Rouge attendu |
|---|---|---|
| ME1 — ligne jamais affichée : `this.showUnassignedOverdue() ? (` → `this.showUnassignedOverdue() && Date.now() < 0 ? (` | `to-handle-tile.component.ts` | étape 4, « après les dépôts et l'attribution — « dont N en retard que personne n'a pris » » |
| ME2 — le toucher perd « Non affecté » : retirer `unassigned: true, ` de `openUnassignedOverdue()` | `to-handle-tile.component.ts` | étape 5, « la page demandée est réduite aux messages sans attribution » (`null` au lieu de `'true'`) |
| ME3 — la tuile revient : ajouter `<section data-testid="dashboard-unassigned-tile"></section>` après le `@if` de « À traiter » | `home.page.html` | étape 4, « plus de tuile « Non affectées » » |
| ME4 — nombre faux : `{{ unassignedOverdue() }}` → `{{ unassignedOverdue() + 1 }}` | `to-handle-tile.component.html` | étape 4, texte de la ligne |

Ne pas choisir « afficher le retard de « À traiter » à la place » (MT1 des specs) : sur le banc, les deux nombres
peuvent être égaux, et la mutation resterait verte.

#### Ouvert ou douteux

1. **E2E-DASH-002 non joué.** Trois sélecteurs n'ont été vérifiés que par lecture du code : l'option
   `getByRole('radio', { name: /\(moi\)/ })` de « À traiter par » (libellé `… (moi)` de `personText`),
   `list-filter-unassigned`, et `DELETE …/emails/{uid}/assignee` pour `OtherDevice.unassign` (route de
   `MssApiService.unassignMail`).
2. **Le parcours dépend du serveur de task-503** : sans la règle « la boîte pratique l'attribution », il passe quand
   même (`unassigned` déjà servi). Il ne prouve donc pas que le serveur **retire** le compteur ; ce sont les tests
   d'intégration d'api-mail qui le prouvent. Il n'affirme pas non plus « absent avant l'attribution » : des attributions
   laissées par d'autres scénarios (E2E-ASSIGN-00x, E2E-RING-003, E2E-SETTINGS-005) rendraient cette prémisse instable.
3. **DoD contre contrat** sur « `unassigned.overdue` augmenté de un » : voir « Choix à connaître ». À aligner avec la
   version weda2 du scénario.
4. **`text-align: start`** ajouté au mixin partagé `_work-overdue.scss` (trois tuiles) : sans effet sur une ligne,
   aucun test ne le couvre.
5. **Stitch** : la référence de l'écran `home` n'a pas été mise à jour (hors de ce brief ; DoD, best-effort).
6. `metrics/timings.jsonl` (plan de contrôle) porte les mesures de mes commandes ; je ne l'ai ni stagé ni commité.

### Journal de l'agent client-angular (weda2)

Dépôt `D:/TechWatch/HealthPlatform/Client/Angular`, branche extraite par l'humain `feature/nova-mss-weda-integration`.
**Code seul : rien n'est commité, aucune commande git qui écrit n'a été jouée.** L'arbre était propre avant ce travail.

#### 1. Fichiers à commiter sur TFS

Liste tirée de `git -C D:/TechWatch/HealthPlatform/Client/Angular status --short -uall` : 17 entrées (13 modifiés, 4 supprimés,
aucun ajouté). `git diff --stat` : 644 insertions, 518 suppressions.

| État | Fichier (sous `front/`) | Raison |
|---|---|---|
| D | `libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.ts` | Tuile « Non affectées » retirée (règle 1). |
| D | `libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.html` | Idem, gabarit. |
| D | `libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.scss` | Idem, styles. |
| D | `libs/mss/src/features/dashboard/components/unassigned-kpi-tile/unassigned-kpi-tile.component.spec.ts` | Idem, tests de la tuile retirée. |
| M | `libs/mss/src/features/dashboard/mss-dashboard.component.ts` | Import et montage de la tuile retirés. |
| M | `libs/mss/src/features/dashboard/mss-dashboard.component.html` | Tuile démontée ; `[showUnassignedOverdue]="isWidgetVisible('dashboard_widget_unassigned')"` lié à la tuile « À traiter » (règle 6). |
| M | `libs/mss/src/features/dashboard/mss-dashboard.component.spec.ts` | Tests : plus de tuile « Non affectées », l'entrée suit le drapeau, et le drapeau jusqu'à la ligne rendue à travers la vraie tuile. |
| M | `libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.ts` | Entrée `showUnassignedOverdue` (défaut `true`), `unassignedOverdue`, `openUnassignedOverdue()` (règles 4, 5, 6). |
| M | `libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.html` | Bouton `dashboard-to-handle-overdue-unassigned`, « dont N en retard que personne n'a pris », sous « dont N en retard », même classe. |
| M | `libs/mss/src/features/dashboard/components/to-handle-kpi-tile/to-handle-kpi-tile.component.spec.ts` | 7 tests de la ligne d'exception ; fixture de base sans la clé `unassigned` (la forme que sert le serveur). |
| M | `libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.ts` | `computed` `criticalOverdue` supprimé (règle 9). |
| M | `libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.html` | « 10 critiques · 31 en retard » : séparateur décoratif, bouton sans « dont », `dashboard-biology-critical-overdue` supprimé. |
| M | `libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.scss` | Un commentaire mis à jour (« N en retard »). Aucune règle changée. |
| M | `libs/mss/src/features/dashboard/components/biology-ack-pending-kpi-tile/biology-ack-pending-kpi-tile.component.spec.ts` | Tests de la règle 9 ; les 2 tests du second nombre de critiques retirés. |
| M | `libs/mss/src/core/models/dashboard-work-counters.model.ts` | Commentaires seulement : condition de présence de `unassigned`, `criticalOverdue` servi mais plus affiché. Les deux champs restent. |
| M | `e2e/mss-e2e/specs/functional.e2e.ts` | **E2E-DASH-002 en version 2** (`scenario('E2E-DASH-002', 2)`) et ses aides. Seul le bloc de fin de fichier change (à partir de la ligne 10336). |
| M | `e2e/mss-e2e/support/e2e-backend.ts` | `OtherDevice.unassign(uid)` (remise en état du parcours) ; commentaire de `unassigned`. |

À commiter sur TFS **avant** le merge de la PR api-mail : `functional.e2e.ts` porte le test du scénario requis E2E-DASH-002 v2
(conventions/e2e.md, test-angular-non-commite).

#### 2. Comportement → test → preuve rouge

Deux preuves : « avant le code » (specs écrits d'abord, journal `rouge-avant-code.log`, 12 rouges) et « mutation » (`mutate.py` :
défaut réinjecté, spec rejoué, rouge relevé sur l'assertion, fichier restauré et comparé à l'octet ; `mutations.json`,
`mutations.txt`, un journal `mutation-M*.log` par mutation). Vitest compile gabarit et classe à chaque lancement : un rouge
sur une assertion prouve que la mutation a compilé. Les 18 mutations ont été jouées sur la version finale du code.

Tuile « À traiter » — `to-handle-kpi-tile.component.spec.ts` (15 tests)

| Comportement | Test | Preuve rouge |
|---|---|---|
| Ligne affichée avec le nombre du serveur, bouton, sous « dont N en retard » | « affiche « dont N en retard que personne n'a pris », avec le nombre du serveur… » | Avant le code (`expected null to be truthy`). M3 (`count` au lieu de `overdue`) : `'dont 5…' to be 'dont 2…'`. M6b (bloc déplacé au-dessus) : rouge sur `nextElementSibling`. |
| Absente à zéro | « rien à zéro en retard que personne n'a pris » | M1 (`> 0` → `>= 0`) : `expected <button> to be null`. |
| Absente quand `unassigned` n'est pas servi (clé absente, puis `null`) | « pas de ligne quand le serveur ne sert pas `unassigned` » | M1 : idem. |
| Absente quand `showUnassignedOverdue` est faux ; revient quand il repasse à vrai | « drapeau éteint (`showUnassignedOverdue` faux), pas de ligne… » | Avant le code. M2 (drapeau ignoré) : `expected <button> to be null`. |
| Le clic navigue avec `toHandle`, `unassigned`, `overdue` | « la ligne ouvre « À traiter » réduite aux messages en retard et sans attribution » | Avant le code. M4 (sans `unassigned`) et M4b (sans `overdue`) : rouge sur `toHaveBeenCalledWith`. |
| « dont N en retard » inchangé (texte et clic) | « affiche « dont N en retard » sous le nombre », « « dont N en retard » ouvre toujours la vue des boucles en retard, sans le filtre « Non affecté » » | M5 (clic qui ajoute `unassigned`) : 2 rouges. M6 (testid échangés) : rouge sur les textes. |
| En direct : une attribution relit les compteurs, la ligne disparaît à zéro (règle 7) | « en direct, une attribution relit les compteurs ; à zéro, la ligne disparaît » | Avant le code. M1 : rouge sur l'absence finale. |

Tableau de bord — `mss-dashboard.component.spec.ts` (9 tests)

| Comportement | Test | Preuve rouge |
|---|---|---|
| Plus de tuile « Non affectées » : la colonne porte exactement 4 widgets | « plus de tuile « Non affectées » — la colonne de travail porte quatre widgets… » | Avant le code (forme précédente du test). M15 (tuile remontée) : rouge sur la liste des widgets. |
| L'entrée de la tuile suit `dashboard_widget_unassigned` | « drapeau … allumé, la tuile « À traiter » reçoit `showUnassignedOverdue` vrai », « … éteint, … faux » | Avant le code (`undefined`). M7 (`true` en dur), M8 (autre drapeau), M16 (`false` en dur). |
| Du drapeau à la ligne rendue, à travers la vraie tuile | « drapeau … allumé : la tuile « À traiter » affiche la ligne… », « drapeau … éteint : pas de ligne… » | M16 : `expected null to be 'dont 2…'`. M7 et M8 : `expected 'dont 2…' to be null`. |

Tuile de biologie — `biology-ack-pending-kpi-tile.component.spec.ts` (17 tests)

| Comportement | Test | Preuve rouge |
|---|---|---|
| 10 critiques tous en retard, 31 en retard : « 10 critiques · 31 en retard » | « 10 critiques tous en retard et 31 en retard → … » | Avant le code (`'10 critiquesdont 31 en retard· 10 cri…'`). |
| « critiques » une seule fois dans la tuile | même test, `toHaveLength(1)` | M10 (second « critiques » hors de la ligne) : `to have a length of 1 but got 2`. |
| `dashboard-biology-critical-overdue` n'existe plus | même test, `toBeNull()` | M11 (testid reposé) : `expected <span> to be null`. |
| Sans critique : « 31 en retard » seul | « sans critique, « 31 en retard » seul » | Avant le code (`'dont 31 en retard'`). M9 (`&&` → `||`) : `'· 31 en retard'`. |
| Sans retard : « 10 critiques » seul | « sans retard, « 10 critiques » seul » | M9 : `'10 critiques ·'`. M14 (pluriel perdu). |
| Séparateur décoratif (`aria-hidden`), entre les deux seulement | « le séparateur « · » est décoratif… » | Avant le code. M13 (`aria-hidden` retiré). |
| Singulier : « 1 critique · 1 en retard » | « au singulier… » | Avant le code. |
| Le clic sur « en retard » ouvre la même liste qu'avant | « « N en retard » ouvre la même liste qu'avant… » | Avant le code (texte). M12 (sans `overdue`) : rouge sur `toHaveBeenCalledWith`. |

#### 3. Tests ciblés joués

Tous par `Tools/timing/measure.sh --task task-503 --step develop --repo client-angular --cwd Client/Angular/front/libs/mss --kind test -- npx vitest run <specs> --pool=forks`.

| Passe | Périmètre | Résultat |
|---|---|---|
| Référence, avant toute modification | `src/features/dashboard` | 6 fichiers, 50 tests verts |
| Avant le code | les 3 specs modifiés | 12 rouges, 27 verts |
| **Finale, après la dernière modification** | `src/features/dashboard` + `src/core/services/mss-api.work-counters.service.spec.ts` | **6 fichiers, 61 tests verts** (tuile « À traiter » 15, biologie 17, tableau de bord 9, store et service 20) |
| Mutations | un spec par mutation, 18 mutations | 18 rouges sur l'assertion visée, 18 restaurations contrôlées |

`--cwd` vaut `Client/Angular/front/libs/mss` et non `Client/Angular/front` : Vitest ne trouve aucun spec depuis `front/`.
Aucun rouge « en bloc » n'a été vu depuis Git Bash pendant cette session.

**Non joué** (réservé à l'orchestrateur) : `nx test mss-lib` complet, `nx test weda2`, `nx build weda2`, la voie e2e.

#### 4. Lint, format, types, fins de ligne

- **ESLint** (`--kind lint`), après la dernière modification, sur les 4 `.ts` touchés hors specs et les 2 fichiers e2e :
  **0 erreur**, 19 avertissements, tous hors des lignes de la task (`max-lines`, `@example` vides de fonctions antérieures).
- **Prettier `--check`** : vert sur les 8 fichiers qui étaient propres en HEAD (4 `.ts`, 2 specs, 2 fichiers e2e).
  **Rouge sur 5 fichiers, déjà rouges en HEAD** : les 3 gabarits `.html`, le `.scss` de biologie et
  `mss-dashboard.component.spec.ts`. Ils n'ont pas été reformatés (conventions/angular.md, prettier-fichier-existant).
  Contrôle fait à la place : les lignes ajoutées au spec et au `.scss` sont toutes au format Prettier ; celles des gabarits
  suivent le style du fichier (`>texte</button>` sur une ligne, comme les boutons voisins).
- **Type-check e2e** (`--kind build`) : `npx tsc --noEmit -p e2e/mss-e2e/tsconfig.json`, exit 0, aucune sortie. Témoin
  négatif : une méthode inconnue injectée dans le scénario sort bien en TS2551, puis fichier restauré à l'octet.
- **Fins de ligne** : les 13 fichiers modifiés sont entièrement en CRLF, aucun mélange, aucun octet de contrôle
  (`eol.py`, `eol-after.txt`). Le BOM de `biology-ack-pending-kpi-tile.component.ts` est conservé.
- **Références mortes** : `git grep` de `mss-unassigned-kpi-tile`, `mss-unassigned-tile`, `dashboard-unassigned-`,
  `UnassignedKpiTile` : 0. `dashboard-biology-critical-overdue` : 1, l'assertion d'absence exigée par la DoD.

#### 5. E2E-DASH-002 version 2 — écrit, type-checké, **non joué**

Parcours écrit selon le § 3 du contrat. Points de conception :

- Le départ n'exige plus que `unassigned` soit servi (la boîte peut ne pas pratiquer l'attribution). Le retard que personne
  n'a pris part du compteur s'il est servi, sinon de la liste filtrée `to-handle/page?overdue=true&unassigned=true`.
- « Le praticien s'attribue le courrier du jour » : geste d'E2E-ASSIGN-001 et d'E2E-RING-003 (`mail-assignee-select` du
  détail), sur l'option « … (moi) » ; relu du serveur (RPPS du praticien, attribution ouverte).
- `waitForOverdueCounters` juge trois lectures du serveur : `toHandle.overdue`, `unassigned.overdue` (un champ absent rend
  `null`, jamais zéro) et la longueur de la liste filtrée.
- Le `finally` restaure la date de début du suivi, retire l'attribution posée (`OtherDevice.unassign`), supprime les deux
  courriers et détache la délégataire.

Mutations prévues pour la preuve rouge, à jouer par l'orchestrateur sur le banc `--serve-only`. Chacune compile ; la
recompilation se prouve par le marqueur cherché dans le bundle servi (https://localhost:4200), présent pendant le jeu,
absent après restauration.

| # | Fichier (sous `front/libs/mss/src/features/dashboard/`) | Mutation | Marqueur | Rouge attendu |
|---|---|---|---|---|
| E1 | `components/to-handle-kpi-tile/to-handle-kpi-tile.component.html` | `@if (unassignedOverdue() > 0)` → `@if (unassignedOverdue() > 503503)` | `503503` | Étape 3, « dont N en retard que personne n'a pris » : le nombre est celui du serveur (ligne absente). |
| E2 | `components/to-handle-kpi-tile/to-handle-kpi-tile.component.ts` | `(this.store.counters()?.unassigned?.overdue ?? 0)` → `(this.store.counters()?.unassigned?.overdue ?? 0) + 503503` | `503503` | Étape 3, même assertion (nombre faux). |
| E3 | `components/to-handle-kpi-tile/to-handle-kpi-tile.component.ts`, `openUnassignedOverdue` | `{ toHandle: 'true', unassigned: '1', overdue: '1' }` → `{ toHandle: 'true', overdue: '1', e2eMutation: 'E3' }` | `e2eMutation` | Étape 4 : la requête `to-handle/page` avec `unassigned=true` n'arrive pas (`waitForRequest`, 30 s). |
| E4 | même méthode | → `{ toHandle: 'true', unassigned: '1', e2eMutation: 'E4' }` | `e2eMutation` | Étape 4 : la requête avec `overdue=true` n'arrive pas. |
| E5 | `mss-dashboard.component.html` | ajouter `<span data-e2e-mutation="E5">Non affectées</span>` dans `.mss-dashboard__col--biology` | `data-e2e-mutation` | Étape 3 : « le tableau de bord n'a plus de tuile « Non affectées » ». |
| E6 (serveur, facultatif) | api-mail, règle « la boîte pratique l'attribution » rendue toujours fausse | — | — | Étape 2 : « relu du serveur : … le retard que personne n'a pris, servi, +1 » (`unassigned: null`). |

#### 6. Serena

Serena : utilisé (3 recherches) — `find_referencing_symbols` sur `UnassignedKpiTileComponent`, sur
`BiologyAckPendingKpiTileComponent/criticalOverdue` et sur `ToHandleKpiTileComponent`. Il ne voit ni les gabarits ni les
specs : les références de gabarit, de spec et d'e2e ont été cherchées par `git grep`. Lecture seule ; ni édition, ni shell,
ni mémoire, ni « onboarding ».

#### 7. Ouvert ou douteux

1. **E2E-DASH-002 v2 n'a pas été joué.** Il compile, rien de plus. Points à surveiller au premier passage : l'option
   « (moi) » du sélecteur ; le délai avant que le serveur serve `unassigned` après l'attribution (attente de 90 s) ; le
   repli sur la longueur de la liste filtrée quand `unassigned` n'est pas servi au départ, qui suppose que le serveur
   compte dans `unassigned.overdue` exactement les messages de cette liste.
2. **Règle 5, « le nombre de lignes est celui de la tuile »** : le parcours ne compare pas la longueur de la liste au nombre de
   la tuile. Compteur et liste ont chacun leur point de départ et doivent bouger ensemble de +1 puis de −1. L'égalité stricte
   est laissée au test d'intégration d'api-mail.
3. **Contrôle de types des gabarits non fait.** Vitest ne type-checke pas. Un essai `npx ngc -p libs/mss/tsconfig.lib.json
   --noEmit` s'arrête sur 180 erreurs TS6059 de configuration (rootDir) avant les gabarits : son témoin négatif reste muet,
   il ne prouve rien. **Il a laissé une mesure `kind=build`, `exit_code=1` au journal** (`client-angular`, 4,9 s) : ce n'est
   pas un build rouge de la task. La liaison `[showUnassignedOverdue]` est prouvée à l'exécution par les deux tests
   « à travers la vraie tuile » ; le verdict de compilation revient à `nx build weda2`.
4. **Rendu non vu dans un navigateur.** Le séparateur « · » n'a pas de classe : il est espacé par le `gap` de la ligne
   (0,5 rem de chaque côté). La ligne d'exception réutilise la classe `to-handle-kpi-tile__overdue` : aucune règle SCSS
   ajoutée. Cette classe porte une couleur littérale (`#1e293b`) antérieure à la task, non touchée.
5. **Commentaires laissés en l'état** hors des fichiers touchés : le JSDoc de `getDashboardWorkCounters`
   (`core/services/mss-api.service.ts`) et l'en-tête de `dashboard-work-counters.store.ts` disent encore « Non affectées »
   et « `null` dans une boîte à une seule personne active ». Sans effet sur le comportement.
6. **Lanceur de tests** : la forme PowerShell recommandée par la mémoire de poste a été refusée par le classifieur de
   permissions de la session. Vitest a été lancé depuis Git Bash, par le harnais : vert stable sur toutes les passes.
7. **Commandes hors harnais** : les deux témoins négatifs (`tsc`, `ngc`) et les `prettier --check` n'ont pas de mesure.

- Next step : `/review task-503 --code`

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

Relecteur indépendant (sous-agent à qui le code a été remis, sans le journal de développement), sur les trois
diffs. Ni build ni test dans cette étape. **0 bloquant, 6 suggestions.**

- **approved at** : api-mail `6bde80fc` ; client-mobile `3dfc2ff` ; client-angular : arbre non commité sur
  `cff2d4a2` (18 fichiers, vert marqué par `/develop`).
- Serena : utilisé (13 recherches : 9 sur `serena-apimail`, 4 sur `serena-angular`, en lecture seule) ; pas de
  serveur Serena pour client-mobile, `grep`.
- Impact de contrat (`python Tools/contracts/contract_impact.py check`, sortie 0) :
  - `api-mcp        : aucun impact`
  - `client-mobile  : aucun impact`
  - `client-angular : aucun impact`
- Scénario de la DoD : E2E-DASH-002 est en `version: 2` dans le diff du catalogue (`Api/Mail/e2e/scenarios.yml`), et
  les deux clients déclarent `scenario('E2E-DASH-002', 2)`.

#### Verrou de la règle 1b — comportement → test d'intégration → preuve rouge

Un seul endpoint voit sa réponse changer : `GET api/v1/dashboard/work-counters`. Tests dans
`FolderOperationsEndToEndTests.AssignmentPractice.cs` et `.WorkCounters.cs` (vraie pile HTTP, PostgreSQL du fixture,
vrai client du registre). Preuves consignées au `## Develop log` (journal de l'agent api-mail, mutations M1 à M10,
compilation prouvée).

| Comportement | Test | Preuve rouge |
|---|---|---|
| `unassigned` absent tant que personne n'a rien attribué, servi à (2, 1) après l'attribution de la délégataire | `OnceTheDelegateAssignsALetterToHerself_TheHolderReadsTheOverdueNobodyTook_AndTheJournalNamesTheDelegate` | rouge avant le code ; M1, M6 |
| La trace `MailAssigned` porte la délégataire (règle 14) | même test | M9, M10 |
| Attribution de plus de 30 jours : absent ; à 30 jours exactement : servi | `AnAssignmentOlderThanThirtyDays_NoLongerMakesAMailboxThatAssigns_AndTheRestIsServed` | rouge avant le code ; M1, M3, M4, M7 |
| Attribution retirée : absent, le reste rendu | `ARemovedAssignment_NoLongerMakesAMailboxThatAssigns_AndTheRestIsServed` | rouge avant le code ; M1 |
| Boîte à une personne qui s'attribue un message : absent ; registre injoignable : absent | `Unassigned_IsAbsentForASinglePersonMailbox_EvenWhenSheAssignsToHerself_AndWhenTheRegistryIsUnreachable` | M2, M5 |
| Une attribution close par un traitement compte encore | `AMessageWithoutMessageId_…`, `AMailboxWithoutAnyOpenLoop_ServesEveryTileAtZero` | M8 |
| Liste `to-handle/page?overdue=true&unassigned=true` = `unassigned.overdue` | `TheOverdueAndUnassignedLists_ServePageByPage_ExactlyWhatTheTilesCount` (task-499, code de la liste inchangé) | preuves de task-499 (I5, I6, I11, I15) |

Parcours médecin : E2E-DASH-002 v2 joué seul sur les deux clients et vu rouge par mutation (`## Develop log`).

#### Détail par dépôt

- **api-mail** — ✅ règle au bon endroit (`MailboxWorkCountersService.PractisesAssignmentAsync`), registre d'abord,
  borne incluse prouvée sur le vrai SQL, `TimeProvider` déjà enregistré en production, aucune autre écriture
  d'attribution, aucune migration.
- **client-mobile** — ✅ ligne en `computed` qui couvre l'absence du champ, le `null`, le zéro et le drapeau ; tuile
  retirée sans référence morte ; biologie « critiques » une seule fois.
- **client-angular** — ✅ même logique et mêmes `data-testid` ; drapeau testé jusqu'à la ligne rendue ; biologie
  « 10 critiques · 31 en retard ».

#### Suggestions (non bloquantes)

- **S2** — le parcours mobile n'affirme pas « augmenté de un » mais « égal à la longueur de la liste filtrée » ;
  conforme à l'attendu du catalogue, pas à la lettre de la DoD. weda2 mesure le +1.
- **S3** — dans les deux parcours e2e, le retrait de l'attribution du `finally` avale toute erreur. Un retrait en
  échec laisserait la boîte du banc pratiquer l'attribution 30 jours, sans trace.
- **S5** — pas d'index sur `MailAssignments.At` : rien à faire maintenant (0,8 ms à 12 400 lignes), à surveiller sur
  la mesure.
- **S6** — mentions périmées de la tuile dans des fichiers hors diff : en-tête de `dashboard-work-counters.store.ts`,
  `e2e-backend.ts:734` et deux titres de specs (weda2) ; deux commentaires de tests d'api-mail ; doc XML de
  `DashboardWorkCountersDto.Unassigned` (dtos-mss, hors périmètre).

#### Arbitrage humain

- **A1 (ex-S1)** — plus aucun parcours e2e ne **clique** « dont N en retard » : la version 1 d'E2E-DASH-002 le
  faisait, la version 2 touche la nouvelle ligne et ne fait que lire le texte de l'ancienne. Le clic reste couvert
  par les tests de composant des deux clients. Recommandation de la forge : accepter pour cette task ; si le clic
  doit rester prouvé de bout en bout, l'ajouter au scénario par une version 3 du catalogue.
- **A2 (ex-S4)** — deux bords de la règle 2, conformes à sa lettre : une boîte dont toutes les attributions
  ouvertes ont plus de 30 jours perd la ligne alors que « Pour moi » les compte encore ; l'attribution d'un message
  supprimé depuis compte encore 30 jours. Recommandation : laisser en l'état, à revoir avec la mesure d'usage.

### Passage 2 (validation finale) — APPROVED

- Build et tests : vert de `/sonar` réutilisé pour api-mail (`6bde80fc`) ; vert de `/develop` réutilisé pour
  client-mobile (`3dfc2ff0`) et client-angular (`cff2d4a2` + arbre non commité). `green.py check` rend 0 sur les
  trois : aucun build ni test rejoué.
- Diff depuis l'approbation de la revue anticipée : **aucun**. `/sonar`, `/lint-angular` et `/lint-mobile` n'ont rien
  modifié. Rien de nouveau à relire.
- Verrou 1b : inchangé (table du passage 1). Verrou e2e : `## E2E log` vert (mobile 89, angular 112, parité verte),
  E2E-DASH-002 v2 au catalogue et dans les deux clients.
- Impact de contrat (`contract_impact.py check`, sortie 0) : `api-mcp : aucun impact`, `client-mobile : aucun impact`,
  `client-angular : aucun impact`.
- DOD : tous les points vérifiables par commande sont faits. Restent à l'humain : la référence Stitch de l'écran
  `home` (l'édition lancée par la forge n'a pas pris) et l'observation du Manual Test Plan (HAG).
- Branches à jour avec `origin/develop` (0 commit de retard) : aucun merge de synchronisation.

## Sonar log

Analysé à api-mail `6bde80fc` (2026-12-01, SonarQube 9.9.8, projet `healthplatform-api-mail`), avec la propriété
`sonar.login` (serveur < 10.0). Une analyse complète : begin, build Release, cinq suites avec couverture OpenCover, end.

- Phase 1 (nouveau code) : ✓ Quality Gate OK, new_coverage = 96,2 % (lignes 98,3 %, branches 91,0 %).
- Phase 1, issues : 0 sur le nouveau code (bugs, vulnérabilités, code smells) ; 0 hotspot à revoir.
- Phase 1, tests ajoutés : 0 (cible de couverture du nouveau code atteinte).
- Phase 2 (dette existante) : 0 itération sur 5, non jouée. Toutes les cibles du projet sont tenues : 0 bug, 0
  vulnérabilité, maintenabilité A, couverture 97,5 % ≥ 95 %.
- Aucun commit : HEAD inchangé (`6bde80fc`).
- Build et tests (Release, couverture) :
  - domain 388 ; application 4 449 ; infrastructure 749 ; api 1 419 ;
  - integration 1 415, plus 17 ignorés ;
  - 0 rouge.
- Vert marqué par /sonar (`6bde80fc`).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,1 % | 96,2 % | +0,1 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

La baseline est la dernière analyse du serveur avant ce run (`ad8b2c12`, 2026-11-30).

## Lint log

- Commande : `npx nx affected -t lint --base=origin/next --head=HEAD --parallel=3 --projects=tag:scope:mss`.
- Arbre lu : `feature/nova-mss-weda-integration` (`cff2d4a2`) plus les 18 fichiers non commités de la task.
- Résultat : **0 erreur**, 13 cibles réussies ; les avertissements sont préexistants et hors des lignes de la task
  (`max-lines`, `@example` vides de fonctions antérieures).
- Aucune itération de correction, aucun fichier modifié. Le vert de `/develop` tient (`nx build weda2` vert,
  mss-lib 2 415 tests verts, weda2 2 684 tests verts) : `green.py check` rend 0.

## Lint mobile log

- Commande : `npm run lint` (`ng lint`) dans `Client/Mobile`, à `3dfc2ff`.
- Résultat : **0 erreur, 0 avertissement** (« All files pass linting. »).
- Aucune itération de correction, aucun fichier modifié, aucun commit. Le vert de `/develop` tient (`npm run build`
  OK, suite complète 2 183 verts) : `green.py check` rend 0.

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 (angular) est en quarantaine depuis le 2026-10-09
> (task-350). Elle dure depuis 53 jours, et sa task de correction est archivée : la quarantaine est à retirer par
> l'humain. Le test est passé vert dans ce run.

| Voie | Jouée / réutilisée | Dépôts (HEAD) | Résultat | Durée |
|---|---|---|---|---|
| mobile | jouée | api-mail `6bde80fc`, client-mobile `3dfc2ff0` | ✅ 89 verts, 0 flaky, 0 rouge, parité verte | 14 min 52 s |
| angular | jouée | api-mail `6bde80fc`, client-angular `cff2d4a2` + arbre non commité, orchestrateur mobile `3dfc2ff0` | ✅ 112 verts, 0 flaky, 0 rouge, parité verte | 16 min 35 s |

- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`6bde80fc`).
- Porte (`mss.mail.e2e gate`) : code 0.
- Le scénario de la task, E2E-DASH-002 v2, est vert sur les deux clients (catalogue et suites à la même version).
  E2E-DASH-001 est rejoué vert.
- Quarantaines : 1 (E2E-COMPOSE-002, angular, task-350), voir l'encadré.
- Divergences ouvertes : 9 (mobile, recherche : task-450 et task-451), inchangées. **Signal** : ni task-450 ni
  task-451 n'ont de task file dans le backlog (`Tools/tasks/task-file.sh path` : introuvables) ; les tasks de
  résorption sont à rédiger, ou les divergences à réattribuer.
- Flaky : aucun dans ce run ; registre de `conventions/e2e.md` inchangé.
- Parcours touchés sans spec e2e modifié : aucun (les deux fichiers de specs sont modifiés).
- Démontage : complet. Les ports 5052, 8100, 4200, 3993, 3465 et 3143 sont libres. Deux conteneurs
  `e2e-greenmail-gcgjbrzp` et `e2e-dovecot-kgrndjwd`, arrêtés, datent du 2026-10-14 : ils ne viennent pas de ce run.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 1 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 1 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 1 | headless | L'anneau porte le nombre de messages de la conversation et l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/388 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/142 — label `awaiting-human-merge`
- `client-angular` : code seul — l'humain gère commit, push TFS et ouverture de la PR. 18 fichiers non commités sur
  `feature/nova-mss-weda-integration`, listés dans le `## Develop log` (« client-angular — fichiers à commiter sur
  TFS »).

Ordre de merge : api-mail, puis client-mobile ; le commit TFS de weda2 part avec elles (une seule US, règle 11).

## Merged

Mergé le 2026-12-01 par `/merge task-503 --i-tested` (attestation humaine du test de bout en bout, HAG).

- `api-mail` : PR #388, squash `8ec25222` — CI `develop` verte (build et publish) :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/46660381298
- `client-mobile` : PR #142, squash `5ec5247f` — CI `develop` verte (Android Build) :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/46660439540
- `client-angular` : géré à la main par l'humain (TFS).
- Branches `feat/task-503-tableau-de-bord-en-retard-que-personne-n` supprimées, refs distantes et locales ; les deux
  clones sont revenus sur `develop`.
- Branche staging : aucune (task lancée par `/start`, hors run `/forge`).
