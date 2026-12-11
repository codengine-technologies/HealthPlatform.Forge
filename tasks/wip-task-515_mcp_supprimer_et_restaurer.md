# todo-task-515 — Serveur MCP messagerie : mettre à la corbeille, restaurer

**Repos**: api-mcp
**Couloir**: forge-3
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Demande humaine du 2026-12-10 (« le supprimer »). Analyse
> `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§§ 3.2, 4, C5, A4). Besoin B8.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/TrashTools.cs`,
> `Tools/Views/TrashViews.cs`, `Integration/TrashToolsTests.cs`, `Infrastructure/Stubs.Trash.cs`.

## Objectif

« Supprime ces publicités » : l'assistant met les messages désignés à la Corbeille, dit lesquels, et sait les
restaurer. Rien n'est jamais effacé définitivement par l'assistant.

## Décision prise par défaut (analyse § 9, à confirmer avant `/start`)

- **A4** : la Corbeille seulement. Pas d'effacement définitif, pas de vidage de la Corbeille.

## Règles métier

1. **`delete_messages(mailbox, folder, uids[])`** met à la Corbeille de 1 à 50 messages d'un dossier
   (`DELETE api/v1/Mail/folders/{f}/emails/bulk`).
2. **Refus dans la Corbeille** : api-mail **efface définitivement** un message supprimé depuis la Corbeille. Un
   `folder` qui est la Corbeille de la boîte est donc refusé (`already_in_trash`), sans appel à api-mail. La
   Corbeille se reconnaît à son **rôle** rendu par api-mail (`\Trash`), jamais à son nom.
3. **`restore_messages(mailbox, uids[], targetFolder = INBOX)`** ramène de 1 à 50 messages de la Corbeille vers un
   dossier existant (déplacement).
4. **Le résultat dit ce qui a été fait et comment le défaire** :
   - `done` (les uids traités), `failed` (uid + raison) ;
   - `undo` : l'appel exact de `restore_messages` quand api-mail rend les nouveaux `uid` dans la Corbeille. Sinon,
     la marche à suivre (lister la Corbeille, puis restaurer), avec les objets des messages pour les retrouver.
5. **Annotations** :
   - `delete_messages` : `Destructive`, `Idempotent`, non `OpenWorld` ;
   - `restore_messages` : non `Destructive`, `Idempotent`.

   Niveau « lecture et écriture » exigé.
6. **Description** : annoncer au médecin la liste exacte (objet, expéditeur, date) et attendre son accord ; rappeler
   le plafond de 50 et l'absence d'effacement définitif.
7. **Boîte partagée** : la suppression vaut pour toutes les personnes de la boîte, et elle est tracée au nom de
   l'auteur réel (règle 14). La description le dit.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `delete_messages` depuis la boîte de réception : api-mail simulé reçoit
      `DELETE …/emails/bulk` avec les uids ; `done` et `undo` sont lus dans la sortie. Vu rouge (règle 1b) *(règles 1, 4)*
- [ ] Test d'intégration : `folder` = Corbeille (rôle `\Trash`, nom quelconque) → `already_in_trash`, **aucune**
      requête de suppression dans les journaux du WireMock. Vu rouge *(règle 2)*
- [ ] Test d'intégration : 51 uids → `too_many_messages`, aucun appel *(règle 1)*
- [ ] Test d'intégration de bout en bout de `restore_messages` : déplacement de la Corbeille vers la boîte de
      réception, `done` lu. Vu rouge *(règle 3)*
- [ ] Test d'intégration : api-mail rend un échec partiel → `failed` porte les uids et leur raison *(règle 4)*
- [ ] Test d'intégration : en niveau `read`, `delete_messages` rend `write_not_granted` *(règle 5)*
- [ ] Tests unitaires : reconnaissance de la Corbeille par son rôle, construction de `undo`
- [ ] README d'api-mcp : les deux outils marqués « livré », avec l'absence d'effacement définitif

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Supprime les deux derniers messages de test » : l'assistant annonce lesquels, le client demande l'accord, puis
   ils sont dans la Corbeille de l'application.
2. « Restaure-les » : ils reviennent dans la boîte de réception.
3. Ouvrir la Corbeille dans l'assistant et demander de supprimer un message qui s'y trouve : refus, le message est
   toujours là.
4. Journal de la boîte : suppression et restauration à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `MailDelete` et `MailMove` au nom de l'auteur réel, via l'assistant IA (task-508),
  `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508. Aucune donnée n'est effacée définitivement par l'assistant
  (règle 7c point 5 : pas de suppression sans décision humaine)

## Notes techniques (orientations pour /develop, non contractuelles)

- Le rôle de la Corbeille : vérifier ce que `ApiFolder` porte (attribut spécial IMAP, type). Si api-mail ne le rend
  pas, écrire `questions/task-515.md` plutôt que de se fier au nom (« Trash », « Corbeille », « Éléments
  supprimés » varient selon l'opérateur).
- Un déplacement IMAP donne de nouveaux `uid` dans le dossier d'arrivée. Lire ce que rend la route de suppression
  groupée avant de construire `undo`.

## Branches

> **Décision A4** : la Corbeille seulement (pas d'effacement définitif, pas de vidage). C'est la décision par défaut, « à
> confirmer avant `/start` ». Le `/start` de l'humain du 2026-12-11 la confirme.

- `api-mcp` (pushed) : feat/task-515-mcp-supprimer-et-restaurer — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-515-mcp-supprimer-et-restaurer

## Timings

*(généré par `tools/timing/report.sh --task task-515 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 7.8 s | — | — | — | branche api-mcp |
| **Total cycle** | | **7.8 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
