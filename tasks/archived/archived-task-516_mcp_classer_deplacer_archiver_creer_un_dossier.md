# todo-task-516 — Serveur MCP messagerie : classer (déplacer, archiver, créer un dossier)

**Repos**: api-mcp
**Couloir**: forge-1
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true
**Statut**: annulée — décision humaine du 2026-12-11

> **Annulée le 2026-12-11, décision humaine.** `/develop` s'est arrêté sur `questions/task-516.md` : api-mail ne rend pas
> le rôle `\Archive` (`FolderType` de dtos-mss sans valeur `Archive`), que la règle 2 exige. L'humain a annulé la task
> entière : `move_messages`, `archive_messages` et `create_folder` ne sont plus planifiés. La branche api-mcp, sans
> commit, a été supprimée. Aucun code n'a été écrit.

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4). Besoin B8 (ranger).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/FilingTools.cs`,
> `Tools/Views/FilingViews.cs`, `Integration/FilingToolsTests.cs`, `Infrastructure/Stubs.Filing.cs`.

## Objectif

« Range les comptes rendus de Mme Y dans son dossier », « archive les messages traités de la semaine » : l'assistant
déplace les messages désignés, crée le dossier s'il le faut, et dit comment revenir en arrière.

## Règles métier

1. **`move_messages(mailbox, folder, uids[], targetFolder)`** déplace de 1 à 50 messages d'un dossier vers un
   dossier **existant** (`PUT api/v1/Mail/folders/{f}/emails/bulk/move`).
   - Un dossier cible inexistant est refusé : l'outil propose `create_folder`.
   - La Corbeille comme cible est refusée : l'outil renvoie à `delete_messages` (task-515), qui garde ses règles.
2. **`archive_messages(mailbox, folder, uids[])`** déplace vers le dossier d'archives de la boîte, reconnu à son
   **rôle** (`\Archive`). Une boîte sans dossier d'archives → erreur claire, qui propose de créer un dossier puis de
   déplacer.
3. **Effet de bord annoncé** : sortir un message de la boîte de réception le marque « traité » dans l'application.
   La description et le résultat le disent.
4. **`create_folder(mailbox, name, parentPath?)`** crée un dossier (`POST api/v1/Mail/folders`), 100 caractères au
   plus, sans `/` ni caractère de contrôle. Un dossier qui existe déjà n'est pas une erreur : l'outil le rend
   (idempotent).
5. **Résultat** :
   - `done` (les uids traités), `failed` (uid + raison) ;
   - `undo` : `move_messages` vers le dossier d'origine, avec les nouveaux `uid` quand api-mail les rend. Sinon, la
     marche à suivre avec les objets.
6. **Annotations** : les trois outils sont non `ReadOnly`, non `Destructive`, `Idempotent`. Niveau « lecture et
   écriture » exigé.
7. **Hors périmètre** : supprimer et renommer un dossier (refusés par la liste blanche de task-507).

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `move_messages` : api-mail simulé reçoit le déplacement groupé
      (`Uids`, `TargetFolderPath`) ; `done`, `undo` et l'effet « marqué traité » (départ de la boîte de réception)
      sont lus dans la sortie. Vu rouge (règle 1b) *(règles 1, 3, 5)*
- [ ] Test d'intégration : cible inexistante → refus qui propose `create_folder`, aucun déplacement ; cible
      Corbeille → refus qui renvoie à `delete_messages` *(règle 1)*
- [ ] Test d'intégration de bout en bout de `archive_messages` : la cible est le dossier de rôle `\Archive`, quel
      que soit son nom ; sans dossier d'archives → erreur claire. Vu rouge *(règle 2)*
- [ ] Test d'intégration de bout en bout de `create_folder` : création sous un parent ; un dossier déjà existant est
      rendu sans erreur ; un nom avec `/` est refusé sans appel. Vu rouge *(règle 4)*
- [ ] Test d'intégration : 51 uids → `too_many_messages` ; en niveau `read` → `write_not_granted` *(règles 1, 6)*
- [ ] Tests unitaires : validation du nom de dossier, reconnaissance des rôles, construction de `undo`
- [ ] README d'api-mcp : les trois outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Crée un dossier Essais assistant » : il apparaît dans l'application.
2. « Déplace les deux derniers messages de test dans Essais assistant » : accord demandé, puis les messages y sont.
   L'assistant précise qu'ils sont marqués traités.
3. « Remets-les dans la boîte de réception » : ils reviennent.
4. « Archive-les » : ils sont dans le dossier d'archives.
5. Journal de la boîte : déplacements et création de dossier à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14 (le classement vaut pour toute la
  boîte partagée et reste imputé à son auteur)
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `MailMove`, `FolderCreated` au nom de l'auteur réel, via l'assistant IA (task-508),
  `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508

## Notes techniques (orientations pour /develop, non contractuelles)

- Rôles de dossier : comme pour task-515, vérifier ce que porte `ApiFolder`. Sans rôle rendu par api-mail, écrire
  `questions/task-516.md`.
- Existence du dossier cible : `GET api/v1/Mail/folders` (le cache de l'arbre est acceptable ; une course de
  création reste rendue par l'erreur d'api-mail).

## Timings

*(généré par `tools/timing/report.sh --task task-516 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 42 s | — | — | — | — |
| /develop | failed | 53 s | — | — | — | questions/task-516.md : api-mail ne rend pas le rôle \Archive |
| **Total cycle** | | **1 min 36 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Branches
- `api-mcp` (supprimée le 2026-12-11, task annulée, aucun commit) : feat/task-516-mcp-classer-deplacer-archiver-creer-un — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-516-mcp-classer-deplacer-archiver-creer-un
