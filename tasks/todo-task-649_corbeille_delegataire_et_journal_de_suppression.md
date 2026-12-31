# task-649 — Corbeille : un délégataire ne détruit plus une sélection, et le journal dit vrai

**Repos**: api-mail, client-angular, client-mobile
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E020

> Décisions humaines du 2026-12-31, constats **E1 et E2** de l'épreuve « actions groupées » :
> 1. un délégataire ne supprime définitivement une sélection **par aucune porte** ;
> 2. un message déjà parti : la suppression groupée trace un **échec**, comme le déplacement groupé depuis task-597.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-actions-groupees/` (commit `ff60c719`), `rapport.md`, sur api-mail `e81b534d`.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Votre secrétaire, délégataire de votre boîte, range la Corbeille. Elle coche des messages et choisit « Supprimer ».

### Le problème

Les messages disparaissent pour toujours de votre boîte. Sur le web, aucune confirmation n'est demandée. « Vider la Corbeille » lui
est pourtant interdit. Par ailleurs, le journal peut dire « supprimé » pour un message qui est toujours dans la boîte.

### Le risque pour vous

Des messages perdus sans retour possible, et un journal qui attribue à quelqu'un un geste qui n'a pas eu lieu.

### Le comportement attendu

Seuls le titulaire et les membres détruisent une sélection de la Corbeille. L'écran l'explique. Le journal écrit un échec quand le
message était déjà parti.

## Constats à corriger

| Constat | Règle | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|
| **E1**, majeur, occasionnel | R7 : un délégataire ne détruit pas plusieurs messages d'un coup | `ImapService.cs:4225` ; route `MailController.cs:1584` (`DELETE …/emails/bulk`) | 30000002 |
| **E2**, majeur, rare | R5 : le journal dit ce qui a été fait, par qui, et rien de plus | `ImapService.cs:4316` (`TraceBulkDeleteAudits`) | 10000008, 10000019, 10000003, 10000018 |

`ImapService.cs` est dans `src/Application/Services/Implementation/`. E2 était noté « reste connu » par task-621.

## Règles

1. Dans la Corbeille, la suppression d'une sélection par un **délégataire** est refusée : 403, `ProblemDetails`, aucun message touché.
   Même règle de rôle que « Vider la Corbeille » (`FolderActionPolicy`), sans la recopier.
2. Une sélection d'**un seul** message reste une sélection : même refus par cette route.
3. « Aucune porte » : `/develop` liste les routes qui peuvent détruire plusieurs messages (suppression groupée, action de dossier,
   recherche, et tout appel répété que ferait un client pour une sélection) et prouve chaque refus.
4. Le titulaire et les membres gardent leur droit. Mettre à la Corbeille reste permis à tous.
5. Le refus est vérifié par le serveur **avant** toute action sur la messagerie. Masquer le bouton ne suffit pas.
6. Un message absent du dossier au moment d'agir donne une trace d'**échec**, au nom de la personne. Les autres messages de la sélection
   gardent leur trace de succès. Vaut pour la mise à la Corbeille et la suppression définitive.
7. Écrans : pour un délégataire, dans la Corbeille, l'action sur une sélection n'est pas proposée, et l'écran dit que seuls le
   titulaire et les membres peuvent le faire. Un refus reçu quand même s'affiche en clair, et la liste garde les messages.

## À signaler, sans le traiter

- La suppression définitive d'**un** message ouvert, par un délégataire, n'est pas dans la règle et n'a pas été jouée. Elle reste
  permise ; la PR pose la question à l'humain.
- Un brouillon s'efface sans passer par la Corbeille : inchangé.
- Le web supprime sans confirmation dans la Corbeille, pour le titulaire aussi : inchangé, à signaler.

## Tests rouges à intégrer (2 tests)

`ActionsGroupeesTestsRouges.cs.txt` : `Rouge_E1_ADelegate_CannotDestroyASelectionOfTheTrash` et
`Rouge_E2_BulkTrash_DoesNotTraceAsDeletedAMessageAlreadyGone`.
Le second accepte aussi l'absence de trace : le **durcir**, la décision veut une trace d'échec. Les renommer sans `Rouge_`.

## Hors périmètre

- E3 et E4 (« lu », « suivi », « traité » sur un message déjà parti), E6 à E8 : au registre. E8 (M1) est non retenu.
- E5, la coupure pendant une action : task-656, qui suit celle-ci dans les mêmes méthodes.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Les 2 tests rouges sont intégrés, le second durci, vus rouges puis verts (règle 1b)
- [ ] Refus prouvé par rôle : délégataire 403 et messages toujours sur le serveur ; titulaire et membre réussissent
- [ ] Sélection d'un seul message par un délégataire : refusée
- [ ] La liste des portes de la règle 3 est dans le `## Develop log`, chacune avec son test ou son test existant
- [ ] Sélection mixte (un message présent, un déjà parti) : une trace de succès, une d'échec, au bon nom ; à la mise à la Corbeille et
      à la suppression définitive
- [ ] Web et mobile, tests unitaires vus rouges : action absente et raison dite pour un délégataire ; présente pour le titulaire et le
      membre ; un 403 garde les messages dans la liste
- [ ] Scénario **E2E-SHARED-006** ajouté, `mobile: requis`, `angular: requis`, vu rouge : une délégataire sélectionne deux messages de
      la Corbeille, la suppression définitive n'est pas proposée ; relus du serveur, les deux messages y sont
- [ ] Fiches d'aide `messages-supprimer-restaurer.md`, `dossiers-traiter-en-une-fois.md` et celle de la boîte partagée à jour ;
      `python Tools/aide/aide.py check --task task-649` vert
- [ ] Aucune donnée de santé dans les traces ajoutées

## Manual Test Plan

1. Lancer l'application comme d'habitude, avec une boîte de test qui a un titulaire et une délégataire.
2. Comme délégataire, sur le web puis le mobile, ouvrir la Corbeille et cocher deux messages : la suppression n'est pas proposée, et
   l'écran dit pourquoi.
3. Comme titulaire, faire la même chose : les messages sont supprimés.
4. Avec l'équipe de test, retirer un message par un autre logiciel, puis le supprimer en groupe avec un autre avant l'actualisation.
5. Ouvrir le journal : un échec pour le message déjà parti, un succès pour l'autre, au nom de la personne.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : renforcées — un délégataire ne détruit plus une sélection ; titulaire et membre inchangés (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : corrigé — un message déjà parti est tracé en échec, au nom de la personne qui a agi (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle
