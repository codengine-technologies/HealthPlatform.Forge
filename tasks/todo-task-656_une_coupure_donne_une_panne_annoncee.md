# task-656 — Une coupure de la messagerie ou de la base est annoncée comme une panne

**Repos**: api-mail
**Dependencies**: task-649
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décision humaine du 2026-12-31 : rangement, corbeille, suppression, dossiers et actions groupées répondent **503 avec la bonne cause**
> (messagerie ou base), jamais 500. Une base qui redémarre ou refuse la connexion est une base coupée.
> Constats **E1 et E2** de l'épreuve « pannes et coupures », et **E5** de l'épreuve « actions groupées ».
> **Source** : `Docs/audits/epreuves/2026-12-31-pannes-coupures/` (commit `11deea6a`) et `Docs/audits/epreuves/2026-12-31-actions-groupees/` (commit `ff60c719`), `rapport.md`, sur api-mail `e81b534d`.
> **Dépendance** : task-649 change les mêmes méthodes de suppression. À démarrer après son merge.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous rangez un message. À cet instant, la messagerie coupe quelques secondes.

### Le problème

L'application répond « erreur inattendue », parfois en anglais. Elle ne dit ni que la panne est passagère, ni d'où elle vient.

### Le risque pour vous

Vous croyez à un défaut de l'application, ou vous recommencez sans fin au lieu d'attendre une minute.

### Le comportement attendu

L'application dit que la messagerie, ou l'application elle-même, est momentanément indisponible, et qu'il faut réessayer.

## Constats à corriger

| Constat | Règle | Sites (api-mail `e81b534d`) | Graines |
|---|---|---|---|
| **Pannes E1**, mineur, occasionnel | R2 : une coupure se lit comme une panne passagère, avec la bonne cause | IFS:702 (déplacer), IFS:423, 507 et 581 (créer, renommer, supprimer un dossier), IS:3923 (corbeille, suppression définitive), `ImapMoveHelper.cs:96` (503 sans son code) | 10000005, 20000002, 10000129, 30000303, 20000311, 10000234, 20000455, 30000249 |
| **Pannes E2**, mineur, rare | R2 | `src/Application/Errors/DatabaseAvailability.cs:43` ; étiquettes IS:4888 ; rangement et dossiers | 20000057, 30000007, 30000081, 10000345, 10000295 |
| **Actions groupées E5**, mineur, rare | règle 12 du projet : une panne donne 503 | `ImapService.FolderActions.cs:61` ; IS:4199 (supprimer) ; IFS:866 (déplacer) | 10000017, 20000044, 20000020, 10000029, 30000008, 10000057, 20000061, 10000001, 10000047, 30000057 |

IFS = `ImapFolderService.cs`, IS = `ImapService.cs`, dans `src/Application/Services/Implementation/`.
E2 et E5 étaient classés au registre : l'humain les a retenus ici.

## Règles

1. Messagerie coupée pendant un de ces gestes : 503, code `MAIL_SERVER_UNAVAILABLE`, texte fixe.
2. Base coupée : 503, code `DATABASE_UNAVAILABLE`. Compte comme base coupée : arrêt, démarrage, connexion refusée ou rompue, en plus
   des quatre refus déjà reconnus (08P01, 08006, 57014, 53300).
3. La cause est la bonne : une base coupée n'est jamais annoncée comme une panne de messagerie, ni l'inverse.
4. Un vrai refus garde sa réponse : dossier absent (404), nom invalide (400), droit manquant (403). Une vraie erreur du code reste 500.
5. Le classement se fait par type d'erreur, jamais par son texte (règle 12). Réutiliser `MailServerOutage`, `ReadFailure` et
   `DatabaseAvailability`, sans nouvelle liste ailleurs.
6. Une annulation par le client reste 499. Aucun message technique ne sort dans la réponse : aujourd'hui, `Failed to move email: …` contient
   celui de l'exception.
7. Le journal d'audit garde sa trace d'échec, au nom de la personne.
8. Dire « panne » ne dit pas « rien n'a été fait » : un geste peut avoir abouti avant la coupure. Ne rien promettre dans le texte.

## Tests rouges

- **À intégrer (1 test)** : `Rouge_E5_AFolderAction_WhileTheMailServerIsCut_Is503`, dans `ActionsGroupeesTestsRouges.cs.txt`. Il ne joue que
  l'action de dossier : compléter par la suppression et le déplacement d'une sélection.
- **À écrire** : la campagne « pannes » n'a **aucun** test rouge pour E1 et E2. Partir des graines, avec le montage publié
  (`Coupure.cs.txt`, `harnais.diff.txt`, `EpreuvePannes.cs.txt`). `PannesTestsRouges.cs.txt` prouve une autre observation, non retenue.

## Points de vigilance

- task-644 intègre les tests verts de l'épreuve « pannes » et peut déjà avoir posé le montage de coupure : le reprendre.
- **Ce que voit le médecin** : les clients lisent déjà ces codes à certains endroits (web : `move-error.util.ts`). Le rapport note que
  l'écran web des dossiers ne traite pas l'erreur. Relire les écrans concernés des deux clients et **lister dans la PR** ceux qui
  n'annoncent rien. Ne pas les modifier ici : l'humain décide de la suite.
- Élargir la définition d'une base coupée agit sur **toute** l'application : relire les endroits qui l'utilisent, dont les reprises
  automatiques.

## Hors périmètre

- E3 à E14 de l'épreuve « pannes », dont le geste réussi mais annoncé raté (E5, E7, E8) : au registre.
- **Non retenus par l'humain** : E15 et E16 (copie dans « Envoyés »).
- Réessayer automatiquement à la place de la personne.

## Definition of Done

- [ ] Build sans erreur, suites entières vertes
- [ ] Le test rouge E5 est intégré, complété pour la sélection supprimée et déplacée, vu rouge, puis vert (règle 1b)
- [ ] Messagerie coupée **pendant** le geste, test d'intégration vu rouge pour chacun : déplacer, corbeille, suppression définitive, créer,
      renommer et supprimer un dossier, action de dossier. Statut et code lus dans la vraie réponse
- [ ] Serveur sans MOVE : la réponse porte aussi le code
- [ ] Base coupée, test d'intégration vu rouge : arrêt, démarrage et connexion refusée, sur une lecture, un déplacement, « lu » et une étiquette
- [ ] Tests unitaires de `DatabaseAvailability` pour chaque refus ajouté, et pour un refus qui n'est **pas** une panne
- [ ] Les refus de la règle 4 sont inchangés : un test par famille
- [ ] Aucune réponse ne contient un message d'exception, un nom de dossier ou une adresse
- [ ] Liste des écrans qui n'annoncent pas la panne, dans la PR
- [ ] Fiche d'aide `erreurs-et-securite.md` relue ; `python Tools/aide/aide.py check --task task-656` vert

Pas de scénario e2e : le banc e2e ne sait pas couper la messagerie au milieu d'un geste. La preuve est l'intégration.

## Manual Test Plan

1. Depuis `Api/Mail`, Docker démarré : `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR).
2. Lancer l'application comme d'habitude, sur une boîte de test.
3. Avec l'équipe de test, couper la messagerie de test, puis déplacer un message : l'écran dit que la messagerie ne répond pas.
4. La rétablir, arrêter la base de test, puis déplacer un message : l'écran n'accuse pas la messagerie.
5. Tout rétablir : le déplacement réussit.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle
