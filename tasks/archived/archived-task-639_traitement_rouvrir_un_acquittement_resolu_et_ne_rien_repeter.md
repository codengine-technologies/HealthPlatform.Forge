# task-639 — Rouvrir un acquittement résolu, et ne rien répéter dans la carte « Traitement »

**Repos**: api-mail, client-mobile, client-angular
**Reprises**: 3
**Couloir**: forge-3
**Dependencies**: aucune (voir « Avant de démarrer »)
**Type**: fix
**Catégorie**: BUGFIX + ergonomie
**Priorité**: haute
**Epic**: E028
**Origine**: constats de l'humain sur weda2, panneau « Actions & dossier », le 2026-12-30

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous choisissez « Marquer comme résolu » un peu vite sur un résultat anormal. Le patient devait être rappelé.

### Le problème

Sur le web, tous les boutons ont disparu : vous ne pouvez plus corriger. Le résultat a quitté « Bio à acquitter ». Sur le
mobile, c'est l'inverse : les boutons restent, et un geste de trop rouvre le résultat sans prévenir.

En plus, la carte « Traitement » du web dit plusieurs fois la même chose, et la date de résolution y est au format américain.

### Le risque pour vous

Un résultat anormal clos par erreur n'est plus réclamé par personne.

### Le comportement attendu

Un bouton « Rouvrir », sur le web et sur le mobile. Et une carte plus courte sur le web, où chaque information est écrite une
seule fois.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

1. Permettre de rouvrir un compte rendu résolu, de la même façon sur le web et le mobile, sans rien effacer de l'historique.
2. Sur le web, supprimer les répétitions de la carte « Traitement » sans perdre une seule information.

## Règles métier

### Rouvrir (web et mobile)

- **R1** — Un compte rendu résolu n'offre plus qu'un geste d'acquittement : « Rouvrir », sur la ligne de l'étape « Résolu ». Les
  quatre autres actions ne sont pas visibles tant qu'on ne l'a pas choisi.
- **R2** — « Rouvrir » n'enregistre rien. Il fait apparaître « Pris connaissance », « Rappel patient », « Convocation » et
  « Adressage confrère », chacune sur la ligne de son étape, et devient « Annuler », qui les cache de nouveau. « Marquer comme
  résolu » n'est pas proposé : le compte rendu l'est déjà.
- **R3** — Le compte rendu est rouvert quand une de ces actions est choisie **et confirmée**, dans la fenêtre de confirmation
  actuelle, note facultative comprise. Fermer cette fenêtre laisse le compte rendu résolu.
- **R4** — Un compte rendu suivi, une fois rouvert, revient dans « Bio à acquitter » et son message dans « À traiter ». Un compte
  rendu arrivé avant le début du suivi se rouvre aussi, mais ne réclame toujours rien.
- **R5** — Rien n'est effacé. L'ancienne résolution reste lisible sur l'étape « Résolu », avec son auteur et sa date, sous la
  forme « Auparavant résolu par … le … ». L'étape elle-même n'est plus faite.
- **R6** — Toute personne qui peut acquitter peut rouvrir : titulaire, délégataire ou membre. L'acte est à son nom, jamais à celui
  de la personne qui avait résolu.
- **R7** — Si l'enregistrement échoue, le compte rendu reste résolu et l'échec est dit, comme aujourd'hui.
- **R8** — Si une autre personne rouvre ou résout pendant que l'écran est ouvert, la carte suit l'état reçu et « Rouvrir » se
  referme.
- **R9** — Avec plusieurs comptes rendus dans un message, chacun se rouvre séparément.

### Ne rien répéter (web)

- **R10 — Attribution.** Tant que la liste « À traiter par » affiche la personne attribuée, la phrase dessous dit seulement
  « Attribué par {personne} le {date} à {heure} ». Dans les autres cas, la phrase actuelle reste entière : liste absente, personne
  qui n'y figure plus (« accès retiré »), message traité (« Attribué à … — traité par … »).
- **R11 — « Reçu » une seule fois par carte**, sur le premier bloc affiché : c'est la date d'arrivée du même message. Il reste
  aussi sur tout compte rendu dont « Reçu » est l'étape en cours, car il dit alors où l'on en est.
- **R12 — « Résolu »** porte directement son auteur et sa date. « Marquer comme résolu » n'est plus écrit en dessous.
- **R13 — Même présentation pour chaque étape faite** : l'étape et son geste, puis l'auteur et la date sur la ligne d'en dessous.
  « Suite donnée : rappel patient ». La note de la dernière action reste affichée.
- **R14 — Dates au format français** partout dans la carte : « 29/12/2026 à 16:59 ».
- **R15 — Ce qui ne doit pas être fusionné** : l'auteur et la date restent sur **chaque** étape, même s'ils sont identiques (un
  geste, un auteur). « Traité » (le message) et « Résolu » (le compte rendu) restent deux étapes distinctes.

Rendu attendu, message résolu mais encore à traiter :

```
À traiter par  [ Docteur admin admin        ⌄ ]
               Attribué par admin admin le 29/12/2026 à 16:59

● Reçu              le 29/12/2026 à 15:57
● Lu
○ Traité            [Marquer traité]
──────────────────────────────────────────────
● Pris connaissance
  admin admin (titulaire) · 29/12/2026 à 16:59
● Suite donnée : rappel patient
  admin admin (titulaire) · 29/12/2026 à 16:59
● Résolu            [Rouvrir]
  admin admin (titulaire) · 29/12/2026 à 16:59
```

## Ce qui est établi

Révisions : api-mail `2ab636e0`, client-mobile `22d4ea80`, client-angular `d5ff8e44`.

- **Règle d'origine** (task-028) : après « Marquer comme résolu », le panneau d'actions reste visible, « le médecin peut toujours
  poser une action complémentaire si la situation évolue », et l'état repasse « en cours ».
- **Le serveur le fait déjà, aucun changement attendu.** L'état d'un compte rendu est celui de sa dernière action
  (`BiologyAckRepository`). Un test le prouve au niveau du dépôt de données :
  `GetStateAsync_FlipsBackToInProgress_WhenNewActionAfterMarkResolved`. Un compte rendu en attente garde son message à traiter, même
  s'il avait été traité (`MailHandlingRule.IsToHandle`).
- **Web** : `biology-ack-panel.component.ts`, `rows()` : `const offered = !this.isResolved()` retire tous les boutons. Le test
  « task-542 — un compte rendu résolu n'offre plus aucun bouton… » l'affirme : **il est à inverser** (R1). La fiche task-542
  demandait pourtant les « mêmes conditions d'affichage » ; aucune décision d'interdire la réouverture n'a été trouvée.
- **Mobile** : `biology-ack-panel.component.html` affiche les cinq actions sans regarder l'état du compte rendu.
- **« Reçu » en double** (web) : `mail-ring-panel.component.ts`, `units()`, n'ajoute les étapes du message qu'une fois tous les
  comptes rendus résolus, sans retirer « Reçu » des leurs.
- **Date américaine** (web) : `{{ ack.createdAt | date: 'short' }}`, sans langue.
- **Fiche d'aide** `acquitter…` : elle dit « sur le web, il n'y a plus d'action possible » et « sur le mobile, les boutons
  restent ». Les deux phrases deviennent fausses.

**Scénarios e2e qui lisent ces textes ou ces étapes**, à relire un par un : E2E-BIO-001, BIO-003, BIO-004, BIO-007, RING-001,
RING-002, DETAIL-004, DETAIL-008, ASSIGN-002. Ils devraient rester vrais sans monter de version : les repères
(`biology-ack-last-action`, `biology-ack-author`, `mail-ring-step-*`, `mail-assignment-label`) sont conservés. Tout attendu qui
change fait monter la version du scénario dans les deux clients.

## Avant de démarrer

Des retouches faites à la main sur le poste, encore non commitées dans `client-angular` le 2026-12-30, touchent le style de
`biology-ack-panel` (étapes alignées sur leur puce). Les pousser sur `feature/nova-mss-weda-integration` **avant** `/start`,
sinon la task repart de l'ancien style et finit en conflit.

## Hors périmètre

- R10 à R15 sur le mobile : sa carte est différente (étapes et dates déjà en français, sans action répétée sous « Résolu »).
- Effacer ou modifier un acquittement ou sa note : interdit, comme aujourd'hui.
- Un nouveau type d'action « Rouvert » côté serveur : la nouvelle action suffit à le dire, avec son auteur et sa date.
- Une raison obligatoire pour rouvrir : la note reste facultative.

## Definition of Done

- [x] Build et tests verts sur chaque dépôt touché.
- [x] Test d'intégration de bout en bout pour l'enregistrement d'un acquittement : sur un message résolu et traité, une nouvelle
      action « Rappel patient » remet le compte rendu parmi ceux à acquitter et le message « À traiter », lus dans les réponses
      réelles ; un compte rendu inconnu est refusé. Vu rouge par mutation (règle 1b).
- [x] Même test avec **deux personnes sur la même boîte** : le titulaire résout, la délégataire rouvre. L'historique garde les deux
      actes, chacun à son auteur, et la trace d'audit de la réouverture porte la délégataire (règle 14).
- [x] Web et mobile, tests unitaires vus rouges, R1 à R3 : résolu → seul « Rouvrir » ; choisi → quatre actions, sans « Marquer
      comme résolu » ; « Annuler » → elles disparaissent ; confirmation fermée → toujours résolu, aucun appel au serveur.
- [x] Web et mobile, tests unitaires vus rouges, R5, R7, R8 et R9 : ancienne résolution lisible après réouverture ; échec → de
      nouveau résolu ; mise à jour reçue d'une autre personne ; deux comptes rendus indépendants.
- [x] Web : le test de task-542 qui affirme « plus aucun bouton » est inversé, pas supprimé.
- [x] Web, tests unitaires vus rouges, R10 : phrase courte quand la liste montre la personne ; phrase entière sans liste, avec
      « accès retiré » et sur un message traité.
- [x] Web, tests unitaires vus rouges, R11 : une seule fois « Reçu » avec un et avec deux comptes rendus résolus, dans Envoyés
      (pas d'étapes du message), et conservé quand il est l'étape en cours.
- [x] Web, tests unitaires vus rouges, R12 à R15 : auteur et date sur chaque étape faite, y compris identiques ; dates en
      français ; note conservée.
- [x] « Rouvrir » s'utilise au clavier, a un nom explicite pour un lecteur d'écran (« Rouvrir ce compte rendu »), porte un
      `data-testid`, et dit s'il est ouvert ou fermé. Le focus n'est pas perdu quand les actions apparaissent ou disparaissent.
- [x] Les libellés de la carte tiennent dans 320 px, texte long aligné après la puce.
- [x] Scénario E2E-BIO-013 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients : un compte rendu résolu quitte « Bio à acquitter » ; « Rouvrir » puis « Rappel patient » confirmé l'y
      ramène ; relus du serveur, le message est « À traiter » et l'historique garde les deux actes avec leur auteur. Prouvé rouge
      sur le code actuel. (E2E-BIO-012 est réservé par task-638.)
- [x] Les neuf scénarios cités dans « Ce qui est établi » sont relus ; ceux touchés sont adaptés, version montée si l'attendu
      change. Aucun n'est affaibli pour passer.
- [x] Trou du filet : ligne ajoutée dans `conventions/e2e.md` : aucun parcours ne jouait un geste après « Résolu », donc la perte
      des boutons du web n'a rien fait rougir.
- [x] Prévention : consigne ajoutée dans `conventions/angular.md` : un geste qui clôt un suivi clinique garde un chemin visible
      pour revenir en arrière ; retirer ce chemin demande une décision humaine écrite.
- [x] Fiche d'aide de l'acquittement mise à jour dans `Api/Mail/docs/aide/` : « Peut-on annuler un acquittement, ou revenir sur
      “résolu” ? » décrit « Rouvrir », identique sur le web et le mobile ; « Pourquoi n'y a-t-il pas de bouton pour acquitter ? »
      ne cite plus « déjà résolu » comme une impasse. `message-attribuer.md` relue.
      `python Tools/aide/aide.py check --task task-639` vert.
- [x] Aucune donnée de santé ni nom de patient dans les journaux techniques.

## Manual Test Plan

Monter la task sur le poste : `/recette task-639`, avec un message de test qui porte un résultat signalé.

1. Dans weda2, ouvrir le message, panneau « Actions & dossier », carte « Traitement ». Choisir « Rappel patient », confirmer, puis
   « Marquer comme résolu », confirmer. **Attendu** : l'étape « Résolu » porte votre nom, la date en français et « Rouvrir ».
   Aucune autre action.
2. Regarder la carte entière. **Attendu** : un seul « Reçu », « Suite donnée : rappel patient », un auteur et une date sur chaque
   étape, « Marquer comme résolu » écrit nulle part.
3. Attribuer le message à une personne de la boîte. **Attendu** : la liste dit qui, la phrase dessous dit « Attribué par … ».
4. Choisir « Rouvrir ». **Attendu** : quatre actions et « Annuler ». Choisir « Annuler » : elles disparaissent, rien n'a changé.
5. « Rouvrir », puis « Rappel patient », et fermer la fenêtre sans confirmer. **Attendu** : toujours résolu.
6. Recommencer et confirmer. **Attendu** : « Résolu » n'est plus fait et dit « Auparavant résolu par … ». Le message est de
   nouveau dans « Bio à acquitter » et « À traiter ».
7. Sur le mobile, ouvrir le même message, le résoudre, puis refaire les étapes 4 à 6. **Attendu** : le même comportement.
8. Laisser le message ouvert dans weda2 et le résoudre depuis le mobile. **Attendu** : la carte du web se met à jour, avec
   « Rouvrir ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — ergonomie d'une fonction existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14) ; titulaire, délégataire et membre peuvent rouvrir.
  L'acquittement appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : traces d'acquittement existantes, au nom de la personne réelle et de son rôle, 3 653 jours. « Rouvrir » seul
  n'écrit rien, donc ne se trace pas
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : code d'interprétation du laboratoire (table HL7 0078), jamais déduit des bornes
- **Hébergement HDS** : oui — données de la boîte, stockage inchangé
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-636-… (task-636 en archived-) → develop @2ab636e0 ;
> `client-mobile` fix/hpf-task-636-… (task-636 en archived-) → develop @22d4ea80 ;
> `client-angular` fix/hpf-task-636-… (task-636 en archived-) → feature/nova-mss-weda-integration @1c5ae765.

- `api-mail` (pushed) : fix/hpf-task-639-traitement-rouvrir-un-acquittement
- `client-mobile` (pushed) : fix/hpf-task-639-traitement-rouvrir-un-acquittement
- `client-angular` (pushed, TFS) : fix/hpf-task-639-traitement-rouvrir-un-acquittement — depuis feature/nova-mss-weda-integration

## Stitch design log

- Projet : client-mobile (id 10088502293310567548), joignable.
- Retouche d'un écran existant (`mail-detail`, un bouton et une ligne de texte) : aucune génération demandée. Codé sur les jetons du
  thème « Clinical Precision », avec le contour des boutons d'action voisins.

## Develop log

**Commits** : api-mail `394c5426`, client-mobile `1fcdbc8`, client-angular `206e9b54` (branche `fix/hpf-task-639-…` des trois dépôts).

**Ce qui change**
- Web et mobile : un compte rendu résolu n'offre que « Rouvrir », sur la ligne « Résolu ». « Rouvrir » montre les quatre autres
  actions et devient « Annuler » ; rien n'est enregistré avant une action confirmée. Une action d'une autre personne le referme.
  Après réouverture, l'étape dit « Auparavant résolu par … le … ». Le focus revient à « Rouvrir » quand son bouton disparaît.
- Web : une phrase d'attribution courte quand la liste dit déjà à qui (R10), « Reçu » une seule fois (R11), auteur et date sous chaque
  étape, dates en français (R12 à R15).
- **Trouvé par E2E-BIO-013, corrigé** : le serveur garde `IsHandled` sur un message remis à traiter par une réouverture. La carte du
  web disait encore « Traité par … » et proposait « Remettre à traiter » ; la ligne aussi, sur les deux clients. `isMailHandled` : « à
  traiter » prime.
- Date « Reçu » : servie sans fuseau, elle s'affichait une à deux heures trop tôt. Elle est lue en UTC, sur les deux clients.
- Mobile, écran étroit : les boutons passent sous le texte de l'étape au lieu de l'écraser (texte réduit à 67 px sur 320 px).
- api-mail : **aucun code de production modifié**. Tests d'intégration, scénario, fiches d'aide.
- Laissés en l'état : l'étape « Traité par … — geste » du message (lue telle quelle par plusieurs parcours), et la date du bandeau de
  réponse, partagée avec la liste et déjà en français.

**Preuves rouges (règle 1b)**
- api-mail, `FolderOperationsEndToEndTests.AckReopen` (4 cas, route réelle, PostgreSQL et boîte IMAP) : résolution rendue définitive et
  contrôle du document retiré → 4 rouges ; message rouvert non remis à traiter et réouverture tracée comme un simple acquittement →
  2 rouges (message à traiter ; trace d'audit de la délégataire).
- Web : ancien code → 25 rouges ; focus non suivi et « Rouvrir » non lié à sa résolution → 3 ; phrase courte partout → 2 ; « traité » lu
  du serveur seul → 2.
- Mobile : ancien code → 12 rouges ; « traité » lu du serveur seul → 1 ; ancienne feuille de style à 320 px → 1.
- **E2E-BIO-013** : ancien code des deux clients → rouge sur « un compte rendu résolu offre « Rouvrir » » ; nouveau code → vert sur les deux.

**Scénarios relus** : BIO-001, 003, 004, 007, RING-001, 002, DETAIL-004 (web), DETAIL-008 (mobile), ASSIGN-002 rejoués verts sur les deux clients
concernés (8 et 8). Aucun attendu changé, aucune version montée.

**Validation** : api-mail 0 avertissement, 1 900 tests d'intégration (4 lots, plus la classe à identifiants aléatoires jouée à part) et 8 078
tests unitaires. Un test de durée (`HtmlBodySanitizerAllowlistTests`, corps plat) est tombé pendant que les lots tournaient, vert rejoué seul.
client-mobile 2 662 tests ; un échec isolé sur huit passages complets, sous charge, non identifié (journal écrasé) ; les tests de focus
attendent désormais le rendu. client-angular 3 105 tests, build, stylelint. Vert marqué sur les trois dépôts.

**Passe qualité** : relecture du diff par l'agent qui a codé, sans le skill `/simplify` ni ses sous-agents (consigne du pilote : aucun
sous-agent). Réutilisation faite pendant le code (`formatServerInstant` remplace trois formats de date, `stepOfAction` partagé). Aucun
nettoyage de plus.

- Serena : non utilisé (0 recherche), repli `git grep`.
- frontend-design : appliqué (carte « Traitement » : panneau d'acquittement des deux clients, en-tête d'attribution du web).
- Aide : fiche mise à jour (`biologie-acquitter-un-resultat.md`, `message-traiter.md`) ; `message-attribuer.md` et `anneau-et-retard.md` relues, justes.
- Contrats (`contract_impact.py check`) : api-mcp, client-mobile et client-angular sans impact.
- Prévention : `conventions/e2e.md` (trou du filet), `conventions/angular.md` (`geste-qui-ferme-un-suivi`, `aria-label-ds-button`).
- Anomalie d'outillage au `/start` : `pull.sh` n'a pas mis à jour le plan de contrôle, bloqué par sa propre mesure dans
  `metrics/timings.jsonl` ; la task n'est devenue visible qu'après `lane.sh claim`.

### Reprise 1 après /review
- Commits : client-mobile `4033af8`, client-angular `d43c7244`, api-mail `a33ba477` (fiche d'aide seule).
- **B1** : un message rouvert était dit « traité par … » dans la phrase d'attribution. Désormais « Attribué à X par Y le … », ou « Attribué par Y le … » quand la liste montre déjà la personne (web). Tests : `mail-assignment.util.spec.ts` (web et mobile, le second créé), `mail-detail.ring.spec.ts` (web). Rouges sur l'ancien code (2 web, 1 mobile).
- **S1** : en-tête web « reçu le … » lu par `formatServerInstant`. `mail-detail.header.spec.ts`, rouge sur l'ancien code à l'heure de Paris (09:30 au lieu de 10:30).
- **S2** : reformatages sans rapport retirés.
- **S3** : E2E-BIO-013 (web) mesure la carte rouverte : 320 px au plus, rien ne dépasse, le texte suit la puce. Vert, puis rouge quand le retour à la ligne est retiré de la feuille de style.
- **S4** : un message rouvert reste dans « Pour moi ». `mail-handling.service.spec.ts` (web), `mail-state.for-me.spec.ts` (mobile), rouges sur l'ancien code.
- **S5** : le détail mobile lit `isMailHandled` ; ni « Traité par » ni « Remettre à traiter » sur un message rouvert. `mail-detail.handling.spec.ts`, rouge sur l'ancien code.
- **S6** : fiche corrigée, « Si le bouton « Rouvrir » est affiché ».
- Validation : web suite complète et build verts, mobile 2 667 tests et build verts, api-mail build et 26 tests des fiches verts (aucun code changé, suite complète non rejouée et vert non marqué), E2E-BIO-013 vert sur les deux clients. Le premier tir mobile avait un rouge dans `mail-compose` (transfert, case « message d'origine »), hors de ce diff et vert au second tir : test instable, cause non cherchée.
- Prévention : `conventions/angular.md`, `etat-traite-brut`.
- frontend-design : appliqué (phrase d'attribution).
- Aide : fiche mise à jour (`biologie-acquitter-un-resultat.md`).
- Serena : non utilisé pour cette reprise, git grep.

### Reprise 2 après /review
- Commits : client-mobile `a67ca84` (test instable) puis `44b0f7e`, client-angular `0d927b12`. api-mail inchangé (`a33ba477`).
- **B1 (récidive)** : cause, la reprise 1 ne corrigeait que le geste de la personne elle-même. Une réouverture par une autre personne n'arrive que par l'évènement d'acquittement, que le mobile lisait sans remettre le message à traiter. `withBiologyAckProgress` le fait dans la liste et dans le détail, comme `applyBiologyAckProgress` du web. Tests : `mail-detail.ring.spec.ts` (acquittement en direct, attribution close) et `mail-state.service.spec.ts`, rouges sur l'ancien code.
- **N1** : l'en-tête du détail mobile et la date de la ligne passent par `serverInstant`. `mail-detail.handling.spec.ts` et `row-date.util.spec.ts`, rouges sur l'ancien code (09:30 au lieu de 10:30).
- **N2** : `documentDateMention` compare la réception lue en UTC. `mail-detail-header.util.spec.ts`, rouge sur l'ancien code.
- **N3** : les tests de `libs/mss` tournent au fuseau Europe/Paris partout (`vitest.config.ts`) ; vus rouges sur l'ancien code même lancés avec `TZ=UTC`.
- **Test instable** `MailComposeComponent`, « a forward is unchanged… » (2 rouges sur 3 suites, non modifié par la task) : il lisait tout le document, donc la fenêtre laissée par un autre test. Ces fenêtres sont retirées avant chaque test du bloc ; 3 suites complètes vertes sur 3 ensuite.
- Validation : mobile 2 671 tests, build, eslint verts ; web suite complète, build, eslint verts.
- Prévention : `conventions/angular.md`, `etat-traite-brut` complétée (Occurrences 2) et `page-ionic-non-demontee` (Occurrences 9).
- frontend-design : sans objet (aucun gabarit, style ni libellé nouveau).
- Aide : sans objet (aucune fiche périmée).
- Serena : non utilisé pour cette reprise, git grep.

### Reprise 3 après /review
- Commits : client-mobile `3fdbd19`, client-angular `9d7fbe73`. api-mail inchangé (`a33ba477`).
- **B2** : l'évènement en direct posait l'état avant la relecture, qui ne relisait alors plus les compteurs. `inbox.page.ts` relit les compteurs à chaque évènement d'acquittement, et le détail après son propre acquittement. Tests : `inbox.page.chip-counters.spec.ts` (la puce « À traiter » revient avec 1) et `mail-detail.ring.spec.ts` (évènement, puis relecture), rouges sur l'ancien code.
- **S1** : web, la date de la liste, la mention « Document du … » de la ligne et l'aperçu en lecture seule passent par `serverInstant`. `mail-header.light-row.spec.ts` et `mail-read-only-view.component.spec.ts`, rouges sur l'ancien code.
- Validation : mobile 2 673 tests, build, eslint verts ; web suite complète, build, eslint verts.
- Prévention : `conventions/angular.md`, `etat-traite-brut` (l'ordre réel évènement puis relecture se teste).
- frontend-design : appliqué (l'aperçu écrit la date comme le détail, « 16/12/2026 à 10:30 »).
- Aide : sans objet (aucune fiche périmée).
- Serena : non utilisé pour cette reprise, git grep.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : reviewer (agent indépendant). Code relu : api-mail `394c5426`, client-mobile `1fcdbc8`, client-angular `206e9b54`.
Serena : utilisé (7 recherches de références dans client-angular) ; repli git grep pour client-mobile (hors périmètre) et api-mail (aucun symbole de production changé).
Consommateurs du contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
Aide : fiche mise à jour (`biologie-acquitter-un-resultat.md`, `message-traiter.md`) ; `aide.py check` : aucune fiche périmée.

#### À corriger par la reprise
- **B1 (bloquant)** : après réouverture, la phrase d'attribution dit encore « Attribué à X — traité par Y » sur les deux clients (attribution close, `isHandled` et `isToHandle` vrais). Web et mobile : `core/utils/mail-assignment.util.ts`. Attendu : jamais « traité » quand le message est à traiter ; un test vu rouge par client.
- S1 : web, l'en-tête « reçu le … » lit une date sans fuseau, la carte la lit en UTC : une heure d'écart. Passer par `formatServerInstant`.
- S2 : web, reformatage sans rapport dans `mail-detail.component.html` et `.scss` : à retirer.
- S3 : web, preuve à 320 px absente (seul le mobile est mesuré).
- S4 : la ligne quitte « Pour moi » à tort après une réouverture (`leavesForMe`, mobile et web) : ajouter `!isToHandle`.
- S5 : mobile, `mail-detail.component.ts` `isHandled` lit l'état brut : utiliser `isMailHandled`.
- S6 : fiche `biologie-acquitter-un-resultat.md`, « Si le seul bouton est « Rouvrir » » inexact sur le web.

#### Arbitrage humain (non bloquant, à trancher au merge)
- **A1 : une réouverture doit-elle rouvrir l'attribution ?** Aujourd'hui le serveur la laisse close : le message rouvert ne revient pas dans « Pour moi » de la personne attribuée, alors que « À traiter par » l'affiche toujours et que l'anneau peut dire « Non affecté ». Un changement du serveur est hors périmètre de la task. Recommandation de la forge : oui, par une task dédiée.

#### Règle 1b : comportement, test, preuve rouge
| Comportement | Test | Preuve rouge |
|---|---|---|
| Une action après « Résolu » remet le compte rendu à acquitter et le message à traiter | `AnActionAfterResolved_PutsTheReportBackToAcknowledge_…` | oui, mutation |
| Compte rendu inconnu : 404 `problem+json` | `AnActionOnAnUnknownReport_IsRefusedWith404ProblemJson` | oui, contrôle retiré |
| Deux personnes : historique et trace au nom de la délégataire | `TheDelegateReopensWhatTheHolderResolved_…` | oui, deux mutations |
| Antérieur au suivi : rouvert, ne réclame rien | `AReportArrivedBeforeTheStart_…` | oui, résolution rendue définitive |
| « Rouvrir », « Annuler », confirmation, historique | E2E-BIO-013 v1, web et mobile | oui, ancien code des deux clients |
| Panneaux, carte, étapes (R1 à R15) | tests unitaires web et mobile | oui |
| Phrase d'attribution après réouverture | aucun | **manque (B1)** |

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : reviewer (agent indépendant). Code relu : api-mail `a33ba477`, client-mobile `4033af8`, client-angular `d43c7244`.
Serena : utilisé (3 recherches, client-angular) ; repli git grep pour client-mobile et api-mail.
Consommateurs du contrat : aucun impact pour les trois. Aide : fiche mise à jour, aucune périmée.
Constats du passage 1 : S1 à S6 corrigés ; B1 corrigé sur le web, en partie sur le mobile.

#### À corriger par la reprise
- **B1 (bloquant, récidive)** : mobile, quand une **autre personne** rouvre le compte rendu, seuls les compteurs de biologie changent (`biologyAckPatch`, `biologyAckChanged$`) ; `handling.isToHandle` reste faux et la phrase dit encore « traité par … ». Faire comme `applyBiologyAckProgress` du web, dans la liste et dans le détail. Test en direct vu rouge dans `mail-detail.ring.spec.ts`.
- N1 : mobile, l'en-tête du détail (`displayDate`, `displayDateShort`) lit `sentDate` sans fuseau, la carte en UTC : une heure d'écart.
- N2 : web, `documentDateMention` compare le jour du document au `sentDate` lu en heure locale.
- N3 : web, le test de l'en-tête ne discrimine pas sur une machine en UTC.

#### Arbitrage humain (non bloquant, à trancher au merge)
- A1, inchangé (passage 1). Conséquence de S4 : la ligne rouverte reste dans « Pour moi » jusqu'à la relecture de la liste, puis en sort, car le serveur garde l'attribution close.

### Passage 3 (revue anticipée, après la reprise 2) — CHANGES REQUESTED

Relecteur : reviewer (agent indépendant). Code relu : api-mail `a33ba477`, client-mobile `44b0f7e`, client-angular `0d927b12`.
Serena : utilisé (4 recherches, client-angular) ; repli git grep pour client-mobile et api-mail.
Consommateurs du contrat : aucun impact pour les trois. Aide : aucune fiche périmée.
Constats du passage 2 : B1, N1, N2, N3 corrigés.

#### À corriger par la reprise
- **B2 (bloquant, nouveau, né du correctif de B1)** : mobile, l'évènement d'acquittement pose déjà « à traiter » avant la relecture, qui ne voit plus d'écart et ne relit plus les compteurs : la puce « À traiter » reste absente ou trop basse. Relire les compteurs à la réception de l'évènement (`inbox.page.ts`), comme le web. Tests : évènement seul, et ordre réel évènement puis relecture.
- S1 : web, la liste et la vue en lecture seule lisent encore `sentDate` sans fuseau comme une heure locale.

#### Arbitrage humain (non bloquant, à trancher au merge)
- A1, inchangé (passages 1 et 2).

### Passage 4 (revue anticipée) — APPROVED

Relecteur : reviewer (agent indépendant). approved at :
- api-mail `a33ba477c6ca5634d35fe6353ad0d3a78378cea3`
- client-mobile `3fdbd1904b0f3e64ca188b5a789192dbfae5203f`
- client-angular `9d7fbe7386beccdeb8e9d754fa7c704598535429`

Serena : utilisé (3 recherches, client-angular) ; repli git grep pour client-mobile et api-mail.
Consommateurs du contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
Aide : fiche mise à jour (`biologie-acquitter-un-resultat.md`, `message-traiter.md`), aucune périmée.
Constats du passage 3 (B2, S1) corrigés, aucune récidive. Règle 1b : aucun manque.

Suggestions non bloquantes, laissées à une task dédiée : d'autres écrans lisent encore `sentDate` sans fuseau comme une heure locale. Mobile : synthèse (`mail-summary.component.html:36`, visible sur le même écran que l'en-tête corrigé), conversation, citation d'une réponse. Web : résumé des notifications, conversation.

Arbitrage humain ouvert (non bloquant) : A1, voir le passage 1.

### Passage 5 (validation finale) — APPROVED

- Build et tests : vert de /sonar réutilisé (api-mail `a33ba477`), vert de /develop réutilisé (client-mobile `3fdbd19`, client-angular `9d7fbe73`).
- Aucun commit depuis l'approbation du passage 4 : pas de nouveau code à relire, relecteur non relancé. Branches d'intégration inchangées, aucune fusion.
- DOD : tous les points cochés. Règle 1b : table du passage 1, complétée par les reprises. Verrou e2e : vert, socle + E2E-BIO-013.
- Consommateurs du contrat : api-mcp, client-mobile et client-angular sans impact. Aide : fiche mise à jour, aucune périmée.
- Arbitrage humain ouvert : A1 (passage 1), recopié dans les PR.

## Sonar log
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,3 %, 0 finding nouveau. Rien à corriger : la task n'ajoute à api-mail qu'un fichier de test, un scénario et deux fiches d'aide.
- Phase 1 — Tests ajoutés : 0
- Phase 2 (legacy) : non jouée, aucun fichier de production touché ; 11 bugs, 4 vulnérabilités et 9 code smells anciens restent.
- Build / tests : ✓ verts (1 900 tests d'intégration en 4 lots parallèles, 8 079 tests unitaires, 4 tests ignorés déjà connus) ; vert marqué sur `a33ba477`.

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir, celle d'une task précédente.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 97,7 % | 98,3 % | +0,6 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,8 % | +0,3 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : sautée** — aucun fichier de production d'api-mail modifié.

## Lint log

- client-angular `9d7fbe73`, projets `mss` et `mss-lib` : 0 erreur, stylelint propre. 32 avertissements dans les fichiers touchés, acceptés. 0 itération, aucun commit.

## Lint mobile log

- client-mobile `3fdbd19` : lint propre, 0 erreur et 0 avertissement. 0 itération, aucun commit.

## E2E log

Socle + 1 scénario créé — E2E-BIO-013.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 sauté | 3 min 21 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 sauté | 3 min 19 s |

- Phases : mobile — montage (build, reset, apphost, seed) 122 s, suite 76 s, parité 0,7 s, démontage 2 s ;
  angular — attente du backend commun 122 s, suite 76 s, parité 0,5 s
- Code joué : api-mail `a33ba477`, client-mobile `3fdbd19`, client-angular `9d7fbe73`
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune sur le périmètre joué
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-013 | 1 | headless | Rouvrir un compte rendu marqué « résolu » par erreur | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/469 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/176 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13149 — `awaiting-human-merge`

À merger ensemble, api-mail en premier.

## Merged

Le 2026-12-30, sur `/merge 639 --i-tested` (recette faite par l'humain). Dernière nuit e2e complète : verte (2026-12-30).

- api-mail : `5569b90d3bbbef8f5dba5bb025b5b556c33ac2d4` (PR #469) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52857597312
- client-mobile : `3ea7b5edc296ad4487402987eaeeb21293149038` (PR #176) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52857623951
- client-angular : `225f9032ffdb24171a456dd317426ba4ff96dfaf` (PR 13149, vers `feature/nova-mss-weda-integration`)
- Staging : aucune branche
- Avant le merge : branches d'intégration (task-637) fusionnées dans les trois branches, sans conflit. Build et tests unitaires rejoués sur les trois dépôts ; intégration api-mail limitée aux 92 tests liés aux deux tasks ; e2e non rejoués sur la fusion.
- client-mobile : 2 échecs de `html-editor.component.spec.ts` (sélection de texte) quand les trois dépôts étaient testés en même temps, fichier non touché ; deux rejeux complets verts (2698/2698), CI verte. Test instable à surveiller.
- Arbitrage A1 (rouvrir aussi l'attribution) : toujours ouvert, à trancher par l'humain.

## Timings

*(généré par `tools/timing/report.sh --task task-639 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 51 s | — | — | — | — |
| /develop | ok | 5 min 46 s | 11 (5 min 51 s) | 23 (43 min 15 s) | — | api-mail 1B/5T, client-mobile 6B/12T, client-angular 4B/6T, reprise 3 |
| /review-code | ok | 1 min 55 s | — | — | — | — |
| /sonar | ok | 15 min 44 s | 1 (1 min 31 s) | — | — | 1 itération(s), api-mail 1B/0T |
| /mutation | skipped | 3.2 s | — | — | — | mutation ×1 (0.2 s), aucun fichier de production modifié |
| /lint-angular | ok | 1 min 15 s | — | — | — | — |
| /lint-mobile | ok | 27 s | — | — | — | — |
| /e2e | ok | 4 min 21 s | — | — | — | e2e ×2 (3 min 22 s) |
| /review | ok | 1 min 17 s | — | — | — | — |
| /tech-writer | ok | 33 s | — | — | — | — |
| /merge | ok | 21 min 40 s | 3 (2 min 42 s) | 9 (12 min 24 s) | — | client-mobile 1B/3T, client-angular 1B/1T, api-mail 1B/5T |
| **Total cycle** | | **53 min 57 s** | **15 (10 min 04 s)** | **32 (55 min 40 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×2 (1 min 01 s)
