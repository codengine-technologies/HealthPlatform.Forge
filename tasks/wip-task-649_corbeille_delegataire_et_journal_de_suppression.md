# task-649 — Corbeille : un délégataire ne détruit plus aucun message, et le journal dit vrai

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E020

> Décisions humaines du 2026-12-31, constats **E1 et E2** de l'épreuve « actions groupées » :
> 1. un délégataire ne supprime définitivement **aucun message, par aucune porte** : ni une sélection, ni un seul message ouvert
>    (étendu au message seul par l'owner le 2027-01-01) ;
> 2. un message déjà parti : la suppression groupée trace un **échec**, comme le déplacement groupé depuis task-597.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-actions-groupees/` (commit `ff60c719`), `rapport.md`, sur api-mail `e81b534d`.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Votre secrétaire, délégataire de votre boîte, range la Corbeille. Elle coche des messages, ou en ouvre
un seul, et choisit « Supprimer ».

### Le problème

Les messages disparaissent pour toujours de votre boîte. Sur le web, aucune confirmation n'est demandée. « Vider la Corbeille » lui
est pourtant interdit. Par ailleurs, le journal peut dire « supprimé » pour un message qui est toujours dans la boîte.

### Le risque pour vous

Des messages perdus sans retour possible, et un journal qui attribue à quelqu'un un geste qui n'a pas eu lieu.

### Le comportement attendu

Seuls le titulaire et les membres suppriment définitivement un message, seul ou en sélection. L'écran l'explique. Votre secrétaire
peut toujours mettre un message à la Corbeille et l'en ressortir. Le journal écrit un échec quand le message était déjà parti.

## Constats à corriger

| Constat | Règle | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|
| **E1**, majeur, occasionnel | R7 : un délégataire ne détruit pas plusieurs messages d'un coup | `ImapService.cs:4225` ; route `MailController.cs:1584` (`DELETE …/emails/bulk`) | 30000002 |
| **E2**, majeur, rare | R5 : le journal dit ce qui a été fait, par qui, et rien de plus | `ImapService.cs:4316` (`TraceBulkDeleteAudits`) | 10000008, 10000019, 10000003, 10000018 |

**Ajout du 2027-01-01, hors de l'épreuve (lu dans le code, pas joué)** : la suppression d'un seul message déjà dans la Corbeille le
détruit aussi sans regarder le rôle. Route `MailController.cs:1365` (`DELETE …/emails/{emailid}`), puis `DeletePermanentlyAsync`
(`ImapService.cs:3942`). Hors ligne, la même route met le geste en file, rejoué par `PendingActionService.cs:316`.

`ImapService.cs` est dans `src/Application/Services/Implementation/`. E2 était noté « reste connu » par task-621.

## Règles

1. Dans la Corbeille, toute suppression par un **délégataire** est refusée, d'une sélection comme d'un seul message : 403,
   `ProblemDetails`, aucun message touché. Même règle de rôle que « Vider la Corbeille » (`FolderActionPolicy`), sans la recopier.
2. Même refus par la route d'un message et par la route groupée, même avec un seul message dans la sélection. Un geste mis en file hors
   ligne est refusé aussi, au plus tard à son rejeu : il ne détruit rien et n'est pas rejoué sans fin.
3. « Aucune porte » : `/develop` liste les routes qui peuvent détruire un ou plusieurs messages (suppression d'un message, suppression
   groupée, action de dossier, recherche, rejeu hors ligne, nettoyage des doublons du web) et prouve chaque refus.
4. Le titulaire et les membres gardent leur droit. Mettre à la Corbeille et en ressortir un message restent permis à tous.
5. Le refus est vérifié par le serveur **avant** toute action sur la messagerie. Masquer le bouton ne suffit pas.
6. Un message absent du dossier au moment d'agir donne une trace d'**échec**, au nom de la personne. Les autres messages de la sélection
   gardent leur trace de succès. Vaut pour la mise à la Corbeille et la suppression définitive.
7. Écrans : pour un délégataire, dans la Corbeille, la suppression n'est proposée nulle part : sélection, ligne (bouton ou glissement),
   message ouvert. L'écran dit que seuls le titulaire et les membres peuvent le faire. Un refus reçu quand même s'affiche en
   clair, et la liste garde les messages.

## À signaler, sans le traiter

- Suppression définitive d'**un** message ouvert par un délégataire : **tranché par l'owner le 2027-01-01**, refusée (règles 1 et 2).
- Un brouillon s'efface sans passer par la Corbeille : inchangé, y compris pour un délégataire, qui doit pouvoir abandonner le sien.
- Le web supprime sans confirmation dans la Corbeille, pour le titulaire aussi : inchangé, à signaler.

## Tests rouges à intégrer (2 tests)

`ActionsGroupeesTestsRouges.cs.txt` : `Rouge_E1_ADelegate_CannotDestroyASelectionOfTheTrash` et
`Rouge_E2_BulkTrash_DoesNotTraceAsDeletedAMessageAlreadyGone`.
Le second accepte aussi l'absence de trace : le **durcir**, la décision veut une trace d'échec. Les renommer sans `Rouge_`.

**À écrire, à voir rouge** : aucun test publié ne joue la suppression d'**un seul** message de la Corbeille par un délégataire, ni son
rejeu après un passage hors ligne.

## Hors périmètre

- E3 et E4 (« lu », « suivi », « traité » sur un message déjà parti), E6 à E8 : au registre. E8 (M1) est non retenu.
- E5, la coupure pendant une action : task-656, qui suit celle-ci dans les mêmes méthodes.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Les 2 tests rouges sont intégrés, le second durci, vus rouges puis verts (règle 1b)
- [ ] Refus prouvé par rôle : délégataire 403 et messages toujours sur le serveur ; titulaire et membre réussissent
- [ ] Un seul message de la Corbeille, par un délégataire : test d'intégration vu rouge sur la route d'un message **et** sur la route
      groupée ; 403, et le message relu sur le serveur y est toujours. Titulaire et membre réussissent
- [ ] Geste mis en file hors ligne par un délégataire : test d'intégration vu rouge, rien n'est détruit au retour, la file se vide
- [ ] Un délégataire met encore un message à la Corbeille et l'en ressort : test d'intégration
- [ ] La liste des portes de la règle 3 est dans le `## Develop log`, chacune avec son test ou son test existant
- [ ] Sélection mixte (un message présent, un déjà parti) : une trace de succès, une d'échec, au bon nom ; à la mise à la Corbeille et
      à la suppression définitive
- [ ] Web et mobile, tests unitaires vus rouges : action absente et raison dite pour un délégataire, en sélection, sur la ligne et dans le
      message ouvert ; présente pour le titulaire et le membre ; un 403 garde les messages dans la liste
- [ ] Scénario **E2E-SHARED-006** ajouté, `mobile: requis`, `angular: requis`, vu rouge : une délégataire sélectionne deux messages de
      la Corbeille, puis en ouvre un seul : la suppression définitive n'est proposée dans aucun cas ; relus du serveur, les deux messages
      y sont
- [ ] Fiches d'aide `messages-supprimer-restaurer.md`, `dossiers-traiter-en-une-fois.md` et celle de la boîte partagée à jour ;
      `python Tools/aide/aide.py check --task task-649` vert
- [ ] Aucune donnée de santé dans les traces ajoutées

## Manual Test Plan

1. Lancer l'application comme d'habitude, avec une boîte de test qui a un titulaire et une délégataire.
2. Comme délégataire, sur le web puis le mobile, ouvrir la Corbeille et cocher deux messages : la suppression n'est pas proposée, et
   l'écran dit pourquoi. Ouvrir un seul message de la Corbeille : même chose. Le remettre dans la boîte de réception : permis.
3. Comme titulaire, faire la même chose : les messages sont supprimés.
4. Avec l'équipe de test, retirer un message par un autre logiciel, puis le supprimer en groupe avec un autre avant l'actualisation.
5. Ouvrir le journal : un échec pour le message déjà parti, un succès pour l'autre, au nom de la personne.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : renforcées — un délégataire ne détruit plus aucun message ; titulaire et membre inchangés (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : corrigé — un message déjà parti est tracé en échec, au nom de la personne qui a agi (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-646-fils-ne-plus-reunir-deux-echanges-sans (task-646 en archived-) → develop @643dc4df.

- `api-mail` (pushed) : fix/hpf-task-649-corbeille-delegataire-et-journal-de — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-649-corbeille-delegataire-et-journal-de
- `client-mobile` (pushed) : fix/hpf-task-649-corbeille-delegataire-et-journal-de — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-649-corbeille-delegataire-et-journal-de
- `client-angular` (pushed, TFS) : fix/hpf-task-649-corbeille-delegataire-et-journal-de — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-649 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 37 s | — | — | — | — |
| **Total cycle** | | **37 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
