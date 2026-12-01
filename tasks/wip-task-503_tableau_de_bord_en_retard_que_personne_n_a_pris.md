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
| **Total cycle** | | **37 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
