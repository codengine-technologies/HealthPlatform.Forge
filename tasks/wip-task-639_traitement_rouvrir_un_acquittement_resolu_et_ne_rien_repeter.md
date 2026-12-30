# task-639 — Rouvrir un acquittement résolu, et ne rien répéter dans la carte « Traitement »

**Repos**: api-mail, client-mobile, client-angular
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

- [ ] Build et tests verts sur chaque dépôt touché.
- [ ] Test d'intégration de bout en bout pour l'enregistrement d'un acquittement : sur un message résolu et traité, une nouvelle
      action « Rappel patient » remet le compte rendu parmi ceux à acquitter et le message « À traiter », lus dans les réponses
      réelles ; un compte rendu inconnu est refusé. Vu rouge par mutation (règle 1b).
- [ ] Même test avec **deux personnes sur la même boîte** : le titulaire résout, la délégataire rouvre. L'historique garde les deux
      actes, chacun à son auteur, et la trace d'audit de la réouverture porte la délégataire (règle 14).
- [ ] Web et mobile, tests unitaires vus rouges, R1 à R3 : résolu → seul « Rouvrir » ; choisi → quatre actions, sans « Marquer
      comme résolu » ; « Annuler » → elles disparaissent ; confirmation fermée → toujours résolu, aucun appel au serveur.
- [ ] Web et mobile, tests unitaires vus rouges, R5, R7, R8 et R9 : ancienne résolution lisible après réouverture ; échec → de
      nouveau résolu ; mise à jour reçue d'une autre personne ; deux comptes rendus indépendants.
- [ ] Web : le test de task-542 qui affirme « plus aucun bouton » est inversé, pas supprimé.
- [ ] Web, tests unitaires vus rouges, R10 : phrase courte quand la liste montre la personne ; phrase entière sans liste, avec
      « accès retiré » et sur un message traité.
- [ ] Web, tests unitaires vus rouges, R11 : une seule fois « Reçu » avec un et avec deux comptes rendus résolus, dans Envoyés
      (pas d'étapes du message), et conservé quand il est l'étape en cours.
- [ ] Web, tests unitaires vus rouges, R12 à R15 : auteur et date sur chaque étape faite, y compris identiques ; dates en
      français ; note conservée.
- [ ] « Rouvrir » s'utilise au clavier, a un nom explicite pour un lecteur d'écran (« Rouvrir ce compte rendu »), porte un
      `data-testid`, et dit s'il est ouvert ou fermé. Le focus n'est pas perdu quand les actions apparaissent ou disparaissent.
- [ ] Les libellés de la carte tiennent dans 320 px, texte long aligné après la puce.
- [ ] Scénario E2E-BIO-013 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients : un compte rendu résolu quitte « Bio à acquitter » ; « Rouvrir » puis « Rappel patient » confirmé l'y
      ramène ; relus du serveur, le message est « À traiter » et l'historique garde les deux actes avec leur auteur. Prouvé rouge
      sur le code actuel. (E2E-BIO-012 est réservé par task-638.)
- [ ] Les neuf scénarios cités dans « Ce qui est établi » sont relus ; ceux touchés sont adaptés, version montée si l'attendu
      change. Aucun n'est affaibli pour passer.
- [ ] Trou du filet : ligne ajoutée dans `conventions/e2e.md` : aucun parcours ne jouait un geste après « Résolu », donc la perte
      des boutons du web n'a rien fait rougir.
- [ ] Prévention : consigne ajoutée dans `conventions/angular.md` : un geste qui clôt un suivi clinique garde un chemin visible
      pour revenir en arrière ; retirer ce chemin demande une décision humaine écrite.
- [ ] Fiche d'aide de l'acquittement mise à jour dans `Api/Mail/docs/aide/` : « Peut-on annuler un acquittement, ou revenir sur
      “résolu” ? » décrit « Rouvrir », identique sur le web et le mobile ; « Pourquoi n'y a-t-il pas de bouton pour acquitter ? »
      ne cite plus « déjà résolu » comme une impasse. `message-attribuer.md` relue.
      `python Tools/aide/aide.py check --task task-639` vert.
- [ ] Aucune donnée de santé ni nom de patient dans les journaux techniques.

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

## Timings

*(généré par `tools/timing/report.sh --task task-639 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 51 s | — | — | — | — |
| **Total cycle** | | **51 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
