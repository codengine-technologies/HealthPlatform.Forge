# todo-task-517 — Serveur MCP messagerie : marquer (lu, important, à traiter)

**Repos**: api-mcp
**Couloir**: forge-2
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4, A9). Besoins B5 et B9.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/MarkTools.cs`,
> `Tools/Views/MarkViews.cs`, `Integration/MarkToolsTests.cs`, `Infrastructure/Stubs.Mark.cs`.

## Objectif

« Marque ces trois comptes rendus comme lus », « mets celui-ci en important », « celui-là est traité » : l'assistant
fait le geste du tri sur les messages désignés, et sait le défaire.

## Décision prise par défaut (analyse § 9, à confirmer avant `/start`)

- **A9** : marquer « lu » est permis comme **acte explicite** demandé par le médecin. La lecture par `read_message`
  ne marque toujours rien (RG-E026-06 inchangée).

## Règles métier

1. **`mark_messages(mailbox, folder, uids[], state)`**, de 1 à 50 messages d'un dossier. Les états :
   - `read`, `unread` ;
   - `important`, `notImportant` (drapeau IMAP `\Flagged`) ;
   - `toHandle`, `handled` (« à traiter », « traité »).
2. **Un état par appel**, pour que la demande d'accord du client soit lisible.
3. **Résultat** : `done`, `failed` (uid + raison), et `undo` = le même appel avec l'état opposé.
4. **Boîte partagée** : « à traiter » et « traité » sont visibles de toutes les personnes de la boîte, et imputés à
   l'auteur réel (règle 14). La description le dit.
5. **Description** : rappeler que marquer « lu » un message que le médecin n'a pas lu peut lui faire manquer une
   information (biologie anormale). Le modèle ne propose `read` que sur demande explicite.
6. **Annotations** : non `ReadOnly`, non `Destructive`, `Idempotent`. Niveau « lecture et écriture » exigé.
7. **Hors périmètre** : accusés de lecture (envoi ou refus), assignation à une personne de la boîte.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout pour **chaque** état : la route d'api-mail attendue est appelée avec les
      uids (versions groupées pour lu, non lu, important, non important et traité ; un appel par uid pour « à
      traiter » si aucune route groupée n'existe), et `done` et `undo` sont lus dans la sortie. Vu rouge (règle 1b)
      *(règles 1, 3)*
- [ ] Test d'intégration : `undo` rejoué rend l'état d'origine (l'appel inverse est celui attendu) *(règle 3)*
- [ ] Test d'intégration : état inconnu ou 51 uids → erreur claire sans appel ; niveau `read` →
      `write_not_granted` *(règles 1, 6)*
- [ ] Test d'intégration : échec partiel d'api-mail → `failed` porte les uids et leur raison *(règle 3)*
- [ ] Tests unitaires : table état → route, état opposé de chaque état
- [ ] README d'api-mcp : l'outil marqué « livré », avec la mise en garde sur « lu »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », `mail.write`, boîte de test.

1. « Marque les deux derniers messages comme importants » : accord demandé, puis le drapeau apparaît dans
   l'application.
2. « Annule » : l'assistant rejoue l'état opposé, et le drapeau disparaît.
3. « Ce message est traité » : il sort de la vue « À traiter » de l'application.
4. « Marque-le comme lu » : il est lu dans toutes les applications.
5. Journal de la boîte : chaque changement à votre nom, via l'assistant IA.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture et écriture », scope `mail.write`, règle 14
- **Interop CI-SIS** : non applicable
- **Tracé PGSSI-S** : `MailRead`, `MailFlagChange`, `MailMarkedHandled`, `MailMarkedToHandle` au nom de l'auteur
  réel, via l'assistant IA (task-508), `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : à mettre à jour avec task-508

## Notes techniques (orientations pour /develop, non contractuelles)

- Routes : `PUT folders/{f}/emails/bulk/status/read|unread|flagged|unflagged` (corps : liste d'uids),
  `PUT folders/{f}/emails/bulk/status/handled`, `PUT folders/{f}/emails/{uid}/status/to-handle`. Vérifier le
  paramètre `thread` de la version groupée de « traité » : par défaut, ne marquer que les messages désignés, pas
  leur fil.

## Branches
- `api-mcp` (pushed) : feat/task-517-mcp-marquer-lu-important-a-traiter — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-517-mcp-marquer-lu-important-a-traiter

## Timings

*(généré par `tools/timing/report.sh --task task-517 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 33 s | — | — | — | — |
| **Total cycle** | | **33 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
