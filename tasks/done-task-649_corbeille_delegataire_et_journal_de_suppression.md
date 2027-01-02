# task-649 — Corbeille : un délégataire ne détruit plus aucun message, et le journal dit vrai

**Repos**: api-mail, client-angular, client-mobile
**Reprises**: 2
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

- [x] Build et tests verts sur chaque dépôt touché
- [x] Les 2 tests rouges sont intégrés, le second durci, vus rouges puis verts (règle 1b)
- [x] Refus prouvé par rôle : délégataire 403 et messages toujours sur le serveur ; titulaire et membre réussissent
- [x] Un seul message de la Corbeille, par un délégataire : test d'intégration vu rouge sur la route d'un message **et** sur la route
      groupée ; 403, et le message relu sur le serveur y est toujours. Titulaire et membre réussissent
- [x] Geste mis en file hors ligne par un délégataire : test d'intégration vu rouge, rien n'est détruit au retour, la file se vide
- [x] Un délégataire met encore un message à la Corbeille et l'en ressort : test d'intégration
- [x] La liste des portes de la règle 3 est dans le `## Develop log`, chacune avec son test ou son test existant
- [x] Sélection mixte (un message présent, un déjà parti) : une trace de succès, une d'échec, au bon nom ; à la mise à la Corbeille et
      à la suppression définitive
- [x] Web et mobile, tests unitaires vus rouges : action absente et raison dite pour un délégataire, en sélection, sur la ligne et dans le
      message ouvert ; présente pour le titulaire et le membre ; un 403 garde les messages dans la liste
- [x] Scénario **E2E-SHARED-006** ajouté, `mobile: requis`, `angular: requis`, vu rouge : une délégataire sélectionne deux messages de
      la Corbeille, puis en ouvre un seul : la suppression définitive n'est proposée dans aucun cas ; relus du serveur, les deux messages
      y sont
- [x] Fiches d'aide `messages-supprimer-restaurer.md`, `dossiers-traiter-en-une-fois.md` et celle de la boîte partagée à jour ;
      `python Tools/aide/aide.py check --task task-649` vert
- [x] Aucune donnée de santé dans les traces ajoutées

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

## Stitch design log

- Retouche de trois écrans existants (`inbox`, `mail-list`, `mail-detail`) : un bouton retiré et une ligne de texte. Aucune génération
  demandée, Stitch non interrogé. Codé sur les jetons du thème « Clinical Precision ».

## Develop log

- **Repos** : api-mail, client-mobile, client-angular. Aucun DTO, interop ni SDK changé.
- **Commits** : api-mail `11349800`, `c95bbdfb`, client-mobile `4ce87ec`, `da0f2e1`, client-angular `5ffdcbba`.
- **Règle** : `FolderActionPolicy.MayDestroy` (titulaire ou membre ; rôle inconnu : non), lue par « Vider la Corbeille » et par
  `CheckDeletion`, appelée dans `ImapService` avant d'ouvrir le dossier. Refus : 403 `ProblemDetails`, une trace d'échec par message.
- **Portes qui peuvent détruire un message** (tous les `EXPUNGE` d'api-mail relus) :

  | Porte | Refus au délégataire | Test |
  |---|---|---|
  | `DELETE …/emails/{id}` | `ImapService.DeleteEmailAsync` | `ADelegate_CannotDestroyASingleMessageOfTheTrash` |
  | `DELETE …/emails/bulk` | `ImapService.DeleteEmailsAsync` | `ADelegate_CannotDestroyASelectionOfTheTrash` (1 et 2 messages) |
  | action de dossier « Vider » | `FolderActionPolicy.Check` (existant) | `FolderActionTests` et `FolderOperationsEndToEndTests.FolderActionGuards` (existants) |
  | recherche (`bulk-actions`) | écarte déjà un message de la Corbeille ; si la base ignore que le dossier est la Corbeille, `ImapService` refuse | `ADelegate_CannotDestroyFromTheSearch`, `…_WhenTheListingMissedThatTheFolderIsTheTrash` |
  | rejeu hors ligne | refusé sous le rôle de l'auteur, le geste quitte la file | `ADeletionQueuedOfflineByADelegate_DestroysNothingOnReplay_AndLeavesTheQueue` |
  | nettoyage des doublons du web | passe par `DELETE …/emails/{id}` ; bouton inactif | `permanent-deletion.spec.ts`, « nettoyage des doublons » |
  | suppression d'un dossier | n'est pas une destruction : ses messages vont à la Corbeille, et un dossier système est refusé à tous | sans objet |
  | déplacement (repli COPY) | n'est pas une destruction : copie faite avant l'effacement | sans objet |
  | brouillons (remplacer, abandonner) | inchangé, hors périmètre | sans objet |

- **Preuves rouges** :
  - intégration, `FolderOperationsEndToEndTests.TrashDestruction` : 9 rouges sur 14 avant le correctif, 14 verts après ;
  - mobile, `permanent-deletion.spec.ts` : 15 rouges sur 20 par mutation (règle toujours fausse, 403 ignoré) ;
  - web, `permanent-deletion.spec.ts` : 17 rouges sur 21 par la même mutation ;
  - E2E-SHARED-006 : rouge sur chaque client pour la sélection, puis pour le message ouvert (deux mutations), vert sur le code restauré.
    Joué avec les voisins E2E-MAIL-006 (web), E2E-FOLDER-006 et E2E-FOLDER-007 : verts.
- **Ancien test adapté** : `DeletingFromTrash_DestroysOnlyTheTargetedMessage` détruisait sans rôle ; il agit désormais en titulaire.
- **Validation finale** : api-mail unitaires 8 193 verts, intégration 2 024 verts (5 parts) ; mobile 2 724 verts ; web, toutes les
  bibliothèques vertes ; builds verts. Verts marqués sur les trois dépôts. Au premier passage, sous forte charge : 2 rouges de durée
  (`HtmlBodySanitizerAllowlistTests`, verts ensuite) et `MailComposeComponent` task-488 (flaky connu), plus 7 specs mobiles dont la boîte
  factice n'avait pas de rôle (corrigées)
- **Passe qualité (/simplify)** : les quatre angles relus sans agents (consigne du pilotage), rien à appliquer.
- **Contrat** (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Serena : non utilisé, recherches par git grep.
- frontend-design : appliqué (retouche : liste, message ouvert, ligne, sélection, fenêtre des doublons).
- Aide : fiche mise à jour (`messages-supprimer-restaurer`, `dossiers-traiter-en-une-fois`, `boite-partagee-et-acces-suspendu`,
  `documents-doublons-et-versions`). `aide.py check` vert. Deux questions ajoutées au jeu. **Jeu de questions non rejoué** : pas de clé du
  service d'IA sur cette VM.
- **À signaler, non traité** :
  - un brouillon s'efface sans passer par la Corbeille, aussi pour un délégataire ;
  - le web supprime sans confirmation dans la Corbeille ;
  - mobile : depuis la recherche, un message déjà dans la Corbeille est supprimé par le titulaire sans la confirmation
    « irréversible » (existant).
- **Leçons** : `conventions/csharp.md` (`droit-destructeur-a-chaque-porte`, récidive de `verdict-du-serveur-imap`),
  `conventions/angular.md` (`regle-css-inseree-relue-dans-son-voisinage`, dette de `dossier-cherche-dans-l-arbre` soldée).
- Étape suivante : `/review task-649 --code`

### Reprise 1 après /review

- **B1** : test d'intégration `ADelegate_CannotDestroyFromTheSearch_WhenTheListingMissedThatTheFolderIsTheTrash` (vraie pile, PostgreSQL,
  Dovecot). Rouge deux fois par mutation : sans le `catch` de `BulkMailActionService`, 403 pour toute la sélection au lieu de 200 ; sans
  `CheckDeletion`, « le message 1 de la Corbeille a été détruit ». Tableau des portes corrigé.
- **B2** : `messages-selectionner-deplacer.md` réserve « Supprimer définitivement » au titulaire et aux membres. Toutes les fiches relues
  sur « définitivement » et « délégataire ».
- **S1** : le rejeu n'abandonne qu'une **suppression** refusée. `…_AnotherGestureRefused_IsGivenBackToTheQueue`, vu rouge avant.
- **S2** : suppression d'un dossier ajoutée au tableau des portes.
- **S3** : « À requalifier » expliqué dans `messages-supprimer-restaurer.md` et `rattacher-et-changer-de-boite.md`.
- **S4** : pour plusieurs messages, le web dit « La suppression n’a pas abouti pour tous les messages. Actualisez la liste avant de
  recommencer. » Spec vu rouge (1 sur 23), vert ensuite. Fiche mise à jour.
- Aide : fiche mise à jour (les trois ci-dessus), `aide.py check` vert. Contrat : aucun impact sur les trois consommateurs.
- frontend-design : appliqué (un libellé d'erreur). Serena : non utilisé, recherches par git grep.
- **Leçon** : `conventions/aide.md`, `droit-restreint-dans-toutes-les-fiches`.
- **Validation** : api-mail unitaires 8 194 verts, intégration 2 025 verts (5 parts) ; web, build et toutes les bibliothèques verts. Commits : api-mail `582890f4`, client-angular `133b1bae`. client-mobile inchangé (`da0f2e1`).

### Reprise 2 après /review

- **S5** : la fiche de la sélection décrit les gestes réels de la Corbeille sur mobile (ligne, sélection), relus dans les gabarits.
- **S6** : un glisser de plusieurs messages qui échoue en partie affiche le même message que la sélection. Spec vu rouge, vert ensuite.
- **S7** : le libellé du glisser d'un seul message est cité dans la fiche de la suppression.
- Aide : fiche mise à jour (`messages-selectionner-deplacer`, `messages-supprimer-restaurer`), `aide.py check` vert.
- frontend-design : appliqué (un libellé d'erreur). Serena : non utilisé, recherches par git grep.
- **Leçon** : `conventions/aide.md`, `droit-restreint-dans-toutes-les-fiches` (phrase réécrite sans relire le gabarit).
- **Validation** : web, build et toutes les bibliothèques verts. api-mail : fiches seules, build et 26 tests des fiches verts ; la
  suite complète n'a pas été rejouée (pas de marqueur vert), `/sonar` la rejoue. Commits : api-mail `a1d8bae0`, client-angular `8b5edee0`.

## Code Review Summary

### Passage 1 (revue anticipée, 2027-01-02) — CHANGES REQUESTED

Relecteur : `reviewer`. api-mail `c95bbdfb`, client-mobile `da0f2e1`, client-angular `5ffdcbba`.
Le cœur est juste : aucune porte d'api-mail ne détruit plus un message de la Corbeille pour un délégataire.

#### À corriger par la reprise

- **B1** (bloquant, règle 1b) : `BulkMailActionService`, refus depuis la recherche quand le type du dossier en base diffère de celui du
  serveur : couvert seulement par un test unitaire simulé. Écrire le test d'intégration, vu rouge, et corriger la ligne « recherche » des portes.
- **B2** (bloquant, 4d) : `messages-selectionner-deplacer.md:53` annonce « Supprimer définitivement » sur mobile à tous.
- **S1** : le `catch (ForbiddenException)` du rejeu vaut pour toutes les actions ; le borner à la suppression.
- **S2** : la suppression d'un dossier manque au tableau des portes.
- **S3** : le rôle « À requalifier » n'est pas expliqué dans l'aide.
- **S4** : web, « les messages sont conservés » peut être faux sur une sélection de plusieurs dossiers.

#### Arbitrage humain

Aucun.

- Contrat (`contract_impact.py check`) : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : `aide.py check` vert ; B2 et S3 vus à la lecture.
- Serena : utilisé (5 recherches).

### Passage 2 (revue anticipée, 2027-01-02) — CHANGES REQUESTED

Relecteur : `reviewer`, verdict APPROVED sur le code (api-mail `582890f4`, client-angular `133b1bae`, client-mobile `da0f2e1`).
La forge le passe en CHANGES REQUESTED au titre de 4d : une phrase d'aide écrite par la reprise 1 est fausse (S5).
B1, B2, S1 à S4 corrigés, aucune récidive. La reprise 1 n'a rien cassé.

#### À corriger par la reprise

- **S5** (bloquant, 4d) : `messages-selectionner-deplacer.md:53`, « Un délégataire ne voit que « Restaurer » » est faux : la ligne propose aussi
  lu et important, la sélection « Déplacer ».
- **S6** : `mail-pending-delete.service.ts`, `commit()` : même défaut que S4 par glisser-déposer sur deux dossiers.
- **S7** : `messages-supprimer-restaurer.md` ne cite pas ce libellé web.

#### Arbitrage humain

Aucun.

- Règle 1b : huit comportements reliés à leur test d'intégration, aucun manque.
- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : `aide.py check` vert ; S5 et S7 vus à la lecture.
- Serena : utilisé (3 recherches).

### Passage 3 (revue anticipée, 2027-01-02) — APPROVED

Relecteur : `reviewer`. `approved at` : api-mail `a1d8bae0`, client-angular `8b5edee0`, client-mobile `da0f2e1`.

- S5, S6 et S7 corrigés, aucune récidive ; la reprise 2 n'a rien cassé.
- Règle 1b : aucun comportement serveur changé par la reprise 2, la table du passage 2 tient.
- Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact.
- Aide : fiche mise à jour, `aide.py check` vert.
- Serena : non utilisé (un libellé et deux fiches), git grep.

### Passage 4 (validation finale, 2027-01-02) — APPROVED

- Aucun commit depuis l'approbation du passage 3 (api-mail `a1d8bae0`, client-angular `8b5edee0`, client-mobile `da0f2e1`), branches à
  jour de leur intégration.
- Build + tests : verts réutilisés (`/sonar` pour api-mail, `/develop` pour les deux clients). E2E vert sur les deux clients.
- DOD : tous les points tenus. Contrat : aucun impact sur api-mcp, client-mobile et client-angular. Aide : fiche mise à jour.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 99,1 %, aucune issue nouvelle, aucune ligne nouvelle non couverte
- Phase 1 — Issues fixées : 0. Tests ajoutés : 0
- Phase 2 (legacy) : non jouée. Le reste (S8949 et S6966 sur les sessions IMAP, scripts de charge) est hors du périmètre de la task
- Phase 2 — Issues restantes : 24
- Build / tests : verts, 10 rapports de couverture sur 10. Un rouge de durée sous charge,
  `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed` (flaky connu, sans lien), vert sur le projet entier rejoué seul

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 99,0 % | 99,1 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 11 | 9 | -2 |
| Coverage (projet) | 97,6 % | 97,6 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 88,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `a1d8bae0` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 53 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 534 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Application/Services/Implementation/BulkMailActionService.cs` | 4 | 0 | 0 | 100,0 % | 0 |
| `src/Application/Services/Implementation/FolderActionPolicy.cs` | 19 | 1 | 0 | 95,0 % | 0 |
| `src/Application/Services/Implementation/ImapService.cs` | 102 | 16 | 0 | 86,4 % | 4 |
| `src/Application/Services/Implementation/PendingActionService.cs` | 14 | 1 | 1 | 87,5 % | 0 |

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Services/Implementation/FolderActionPolicy.cs` (3), `src/Application/Services/Implementation/ImapService.cs` (1), `src/Application/Services/Implementation/PendingActionService.cs` (5).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Application/Services/Implementation/ImapService.cs:3956` | Survived | Boolean mutation | `false` → `true` |
| `src/Application/Services/Implementation/ImapService.cs:3966` | Survived | Boolean mutation | `true` → `false` |
| `src/Application/Services/Implementation/ImapService.cs:4298` | Survived | Conditional (true) mutation | `verdict.AlreadyGone ? AlreadyGoneMessag…` → `(true?AlreadyGoneMessage :null)` |
| `src/Application/Services/Implementation/ImapService.cs:4316` | Survived | String mutation | `$"(skipped IMAP, permanent deletion of …` → `$""` |

Autres survivants (reste des méthodes touchées) : 15.

## Lint log

- `nx affected -t lint` (base `origin/feature/nova-mss-weda-integration`, `tag:scope:mss`) : 0 erreur. 19 avertissements dans les fichiers
  touchés, aucun sur une ligne de la task. Aucune correction, 0 itération. Vert de `/develop` inchangé (`8b5edee0`).

## Lint mobile log

- `ng lint` : lint propre, 0 erreur, 0 avertissement. Aucune correction. Vert de `/develop` inchangé (`da0f2e1`).

## E2E log

Socle + 1 scénario créé — E2E-SHARED-006.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 8 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 4 min 0 s |

- Phases : mobile — montage 150 s, suite 95 s, parité 1 s, démontage 2 s ; angular — suite 88 s, parité 1 s
- Code joué : api-mail `a1d8bae0`, client-mobile `da0f2e1`, client-angular `8b5edee0`
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune. Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun (specs modifiés sur les deux clients)
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-SHARED-006 | 1 | headless | Le délégataire ne peut pas supprimer définitivement un message de la Corbeille | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/481
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/180
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13215

Label `awaiting-human-merge` sur les trois.

## Timings

*(généré par `tools/timing/report.sh --task task-649 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 37 s | — | — | — | — |
| /develop | ok | 6 min 23 s | 19 (12 min 48 s) | 55 (3 h 14 min) | — | api-mail 15B/45T, client-mobile 1B/6T, client-angular 3B/4T |
| /review-code | ok | 1 min 10 s | — | — | — | — |
| /sonar | ok | 22 min 07 s | 1 (1 min 06 s) | 11 (59 min 17 s) | 2 (1 min 37 s) | 1 itération(s), api-mail 1B/11T |
| /mutation | ok | 9 min 00 s | — | — | — | mutation ×1 (8 min 55 s) |
| /lint-angular | ok | 1 min 21 s | — | — | — | — |
| /lint-mobile | ok | 28 s | — | — | — | — |
| /e2e | ok | 4 min 26 s | — | — | — | e2e ×2 (4 min 09 s) |
| /review | ok | 1 min 07 s | — | — | — | — |
| /tech-writer | ok | 33 s | — | — | — | — |
| **Total cycle** | | **47 min 16 s** | **20 (13 min 54 s)** | **66 (4 h 14 min)** | **2 (1 min 37 s)** | |

Autres commandes mesurées : lint ×2 (1 min 13 s)
