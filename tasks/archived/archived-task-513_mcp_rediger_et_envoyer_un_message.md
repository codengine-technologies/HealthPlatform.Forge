# todo-task-513 — Serveur MCP messagerie : rédiger et envoyer un message

**Repos**: api-mcp
**Couloir**: forge-1
**Reprises**: 2
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Demande humaine du 2026-12-10 (« envoyer un email »). Analyse
> `Docs/analyse-mcp-messagerie-ecriture-2026-12.md`, §§ 3.2 (confirmation), 4, 7 (C5) et 9 (A5 à A8). Besoin B3.
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/DraftTools.cs`,
> `Tools/Views/DraftViews.cs`, `Integration/DraftToolsTests.cs`, `Infrastructure/Stubs.Drafts.cs`. task-514
> (répondre, transférer) crée aussi des brouillons, mais par ses propres outils et ses propres fichiers.

## Objectif

Le médecin dicte « écris au Dr X que… » : l'assistant prépare un **brouillon**, visible et modifiable dans
l'application, le lui montre, et ne l'envoie qu'avec son accord. L'envoi ne part que si les destinataires et
l'objet confirmés sont exactement ceux du brouillon.

## Décisions prises par défaut (analyse § 9, à confirmer avant `/start`)

- **A5** : tout envoi passe par un brouillon, avec l'écho des destinataires et de l'objet.
- **A6** : aucun envoi à une adresse de patient (Mon Espace Santé).
- **A7** : aucune pièce jointe fournie par l'assistant.
- **A8** : pas d'accusé de lecture par défaut.

## Règles métier

1. **`create_draft(mailbox, to[], cc[]?, subject, body, requestReadReceipt = false)`** écrit un brouillon de la boîte
   (`POST api/v1/mail/drafts`).
   - `body` est du texte. L'outil en fait le HTML échappé (retours à la ligne).
   - La signature par défaut de la personne est ajoutée quand elle existe : le modèle n'en écrit pas.
   - 20 destinataires au plus, 200 caractères d'objet, 20 000 caractères de texte. Les adresses sont validées.
   - Rend `draftId`, le récapitulatif (destinataires, objet, début du texte) et `undo` (`delete_draft`).
2. **`update_draft(mailbox, draftId, …)`** remplace les seuls champs donnés. **`get_draft`** et **`list_drafts`**
   rendent les brouillons de la boîte (lecture). **`delete_draft`** supprime un brouillon.
3. **`send_draft(mailbox, draftId, expectedRecipients[], expectedSubject)`** envoie
   (`POST api/v1/mail/drafts/{id}/send`) **seulement si** l'ensemble des destinataires (à, cc, cci), sans tenir
   compte de la casse, et l'objet, aux espaces de début et de fin près, sont **exactement** ceux du brouillon
   enregistré. Sinon `confirmation_mismatch`, et rien ne part. La description dit que ces deux valeurs doivent être
   celles que le médecin a vues et approuvées.
4. **Pas d'envoi à un patient** : un brouillon qui vise une adresse patient MSSanté (Mon Espace Santé) est refusé à
   `create_draft`, à `update_draft` et à `send_draft`, avec un message qui renvoie à l'application.
5. **Issues de l'envoi** (C5), chacune avec sa phrase :
   - 200 → envoyé ;
   - 202 → `awaiting_validation` (« à valider dans l'application avec votre carte ») ;
   - 409 opposition → `patient_opposition` ; 409 verrou → `draft_locked` ;
   - 502 → `send_failed` (brouillon conservé) ;
   - 503 → `send_uncertain`, avec **« ne pas renvoyer, vérifier Envoyés »** (task-473) ;
   - 404 → brouillon introuvable ou expiré, à recréer.
6. **Annotations** :
   - `send_draft` : `Destructive`, `OpenWorld`, non `Idempotent` ;
   - `create_draft` : non `ReadOnly`, non `Destructive` ;
   - `update_draft` : non `ReadOnly`, `Idempotent` ;
   - `delete_draft` : `Destructive`, `Idempotent` ;
   - `get_draft`, `list_drafts` : `ReadOnly`.

   Les outils d'écriture exigent le niveau « lecture et écriture » (garde de task-507).
7. **Aucun contenu dans les journaux d'api-mcp** : ni destinataires, ni objet, ni texte ; seulement l'identifiant du
   brouillon et l'issue.

## Definition of Done

- [x] Build et tests d'api-mcp verts
- [x] Test d'intégration de bout en bout de `create_draft` : le corps envoyé à api-mail simulé porte les
      destinataires, l'objet, le texte et le HTML échappé (un `<script>` du texte arrive échappé) ; `draftId` et
      `undo` sont lus dans la sortie. Vu rouge (règle 1b) *(règle 1)*
- [x] Test d'intégration de `send_draft` :
  - écho exact → `POST …/drafts/{id}/send` appelé, « envoyé » rendu ;
  - un destinataire de plus, en moins, ou un objet différent → `confirmation_mismatch`, et **aucun** appel d'envoi
    dans les journaux du WireMock.

  Vu rouge *(règle 3)*
- [x] Test d'intégration : une adresse patient MSSanté est refusée à la création et à l'envoi, sans appel d'envoi.
      Vu rouge *(règle 4)*
- [x] Test d'intégration, une issue par cas : 202, 409 opposition, 409 verrou, 502, 503 (le message contient « ne
      pas renvoyer »), 404 — chacun lu avec son `code` *(règle 5)*
- [x] Test d'intégration : en niveau `read`, `create_draft` et `send_draft` sont refusés (`write_not_granted`) et
      `list_drafts` répond *(règle 6)*
- [x] Tests unitaires : validation des adresses, plafonds, conversion texte → HTML échappé, comparaison de l'écho
      (casse, ordre, espaces)
- [x] Les journaux ajoutés ne contiennent ni adresse, ni objet, ni texte (test sur le journal capturé) *(règle 7)*
- [x] README d'api-mcp : les six outils marqués « livré », avec la règle de l'écho

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture et écriture », client connecté avec `mail.write`,
boîte de test du bac à sable, et une adresse de test comme destinataire (jamais un vrai confrère).

1. « Écris à {adresse de test} : objet "Essai assistant", texte "Bonjour, ceci est un essai." » : l'assistant crée
   le brouillon et le montre. Dans l'application, le brouillon apparaît dans « Brouillons ».
2. Modifier le texte dans l'assistant : le brouillon de l'application suit.
3. « Envoie-le » : le client demande votre accord en affichant les destinataires et l'objet. Accepter : le message
   part, il apparaît dans « Envoyés », et le journal de la boîte porte l'envoi à votre nom, via l'assistant IA.
4. Demander l'envoi d'un brouillon en annonçant un autre objet : refus, rien ne part.
5. Repasser le réglage sur « Lecture seule » : la demande d'envoi est refusée, avec un message qui renvoie aux
   Paramètres.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville — envoi MSSanté entre professionnels
- **Vague Ségur** : hors Ségur — canal d'accès, la fonction d'envoi référencée est celle d'api-mail, inchangée
- **Exigences DSR honorées** : non applicable — l'envoi MSSanté reste celui d'api-mail (en-têtes, certificat,
  passerelle inchangés)
- **INS** : non applicable — l'envoi au patient est exclu (A6) ; aucun INS dans l'objet
- **Authentification PS** : PSC / e-CPS. L'envoi garde l'exigence d'api-mail : sans session de carte valide, le
  message attend la validation dans l'application (202)
- **Habilitations** : niveau « lecture et écriture » de la personne sur la boîte, scope `mail.write`, règle 14
  (l'envoi pour le compte d'une boîte par un délégataire est présenté comme tel, task-496)
- **Interop CI-SIS** : MSSanté — transport inchangé, aucune pièce jointe créée (A7)
- **Tracé PGSSI-S** : `DraftSave`, `DraftSend`, `DraftDelete`, puis `MailSend`, au nom de la personne réelle, avec le
  marqueur « via l'assistant IA » (task-508) ; `HealthDataAccess` 3 653 jours
- **Consentement patient** : non applicable — aucun envoi au patient
- **Référentiels métier** : aucun
- **Hébergement HDS** : api-mcp dans l'environnement HDS ; le texte rédigé par l'assistant transite par l'éditeur du
  client IA (arbitrage DPO / RSSI de l'EPIC)
- **AIPD / impact RGPD** : à mettre à jour avec task-508 (action d'envoi par l'assistant)

## Notes techniques (orientations pour /develop, non contractuelles)

- `DraftId` est généré par le client (GUID) : `create_draft` le crée.
- Brouillons en Redis, rangés par boîte, durée de vie glissante (`DraftCacheRepository`) : le 404 d'un brouillon
  expiré est un cas réel.
- Adresse patient : reprendre la règle qu'applique api-mail pour reconnaître une adresse de patient (opposition,
  `IsFromPatient`). Ne pas inventer un domaine.
- Signature : `GET api/v1/Signature/default`. Si la route manque à la liste blanche de task-507, l'ajouter : c'est
  le seul ajout toléré dans `ApiMailRoutes.cs`.

## Branches

> Décisions A5 à A8 (analyse § 9) : tenues pour confirmées par le lancement de `/start` par l'humain le 2026-12-11.

- `api-mcp` (pushed) : feat/task-513-mcp-rediger-et-envoyer-un-message — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-513-mcp-rediger-et-envoyer-un-message

## Develop log

**Passage 1 — /develop (2026-12-11, couloir forge-1)**

Commits `api-mcp` (`feat/task-513-mcp-rediger-et-envoyer-un-message`, poussée) :
- `a682ead` feat(mcp) : les six outils, contrats et routes, tests ;
- `eb32032` refactor(mcp) : passe qualité `/simplify`.

Vert marqué : `api-mcp eb320322 (develop)`. Build 0 avertissement, 0 erreur ; `dotnet test` 617/617.

### Ce qui est livré
- `Tools/DraftTools.cs` : `create_draft`, `update_draft`, `get_draft`, `list_drafts`, `delete_draft`, `send_draft`, avec
  les annotations de la règle 6 et un schéma de sortie (`Tools/Views/DraftViews.cs`).
- `Tools/DraftRules.cs` : adresses seules, plafonds (20 destinataires, objet 200, texte 20 000), texte → HTML échappé
  (`<br/>`), signature par défaut entre les marqueurs `<!-- signature -->` de l'application, écho (ensemble casse
  ignorée, objet aux espaces près), adresse de patient.
- `ToolErrors` : `draft_not_found` (404 sur une route de brouillon) et `patient_recipient_refused` ;
  `send_uncertain` dit « ne pas renvoyer ».
- Contrats locaux `ApiSaveDraft`, `ApiDraft`, `ApiSignature` ; route `GET api/v1/Signature/default` ajoutée au
  catalogue de la liste blanche (lecture seule).
- README : six outils « livré », section « Rédiger et envoyer : tout passe par un brouillon » (règle de l'écho).

### Règle 1b — comportement → test → preuve rouge
Tous dans `tests/.../Integration/DraftToolsTests.cs` (vraie pile HTTP MCP, api-mail simulé par WireMock, fournisseur
externe). Preuve 1 : les 29 cas écrits avant le code, **29 rouges / 0 vert** (outils inconnus). Preuve 2 : mutations,
chacune réinjectée, vue rouge, restaurée, puis recompilation :

| Mutation | Test vu rouge |
|---|---|
| M1 écho ignoré | `SendDraft_WithAWrongEcho_…` (4 variantes : plus, moins, objet, cci) |
| M2 contrôle patient retiré à l'envoi | `SendDraft_OfADraftToAPatient_IsRefused_AndNothingIsSent` |
| M3 texte non échappé | `CreateDraft_SendsRecipientsSubjectTextAndEscapedHtml_…` |
| M4 `update_draft` perd les pièces jointes | `UpdateDraft_ReplacesOnlyTheGivenFields_…` |
| M5 202 lu comme « envoyé » | `SendDraft_EachOutcomeOfApiMail_IsReadWithItsCode(202)` |
| M6 l'objet dans le journal | `TheLogs_CarryNeitherAddressNorSubjectNorText_ButTheDraftId` |
| M7 contrôle patient retiré à la création | `CreateDraft_ToAPatientAddress_IsRefused_AndNoDraftIsWritten` |

(M2 et M5 rejouées avec une condition fausse à l'exécution : `if (false)` ne compile pas, avertissements en erreurs.)

Tests unitaires : `Unit/DraftRulesTests.cs` (32 cas). `MailToolsTests.EveryTool_Succeeds_…` adapté : `get_draft` et
`list_drafts` sont en lecture seule, donc listés sans `mail.write`, et leurs routes GET entrent dans la liste attendue.

### Contrat (Step 4c)
`contract_impact.py check` : api-mcp, client-mobile, client-angular **aucun impact**. Déclarations ajoutées :
`RECORD_TO_DTO` (`ApiSaveDraft`→`SaveDraftDto`, `ApiDraft`→`DraftDto`, `ApiSignature`→`MailSignatureDto`) et
`DRAFT_ROUTES_IF_PRESENT` (routes des brouillons et de la signature, plusieurs verbes ; à remonter dans `BUILT_ROUTES`
au merge). Banc `test_mcp_impact.py` : DTO et contrôleurs des brouillons et de la signature ajoutés, deux tests
(route d'envoi retirée, `DraftDto.Bcc` retiré = impact). Mutation : entrée `DraftSend` retirée → test rouge.
41/41 verts.

### Écart de contrat relevé (non bloquant, à suivre côté api-mail)
L'opposition du patient sort d'api-mail en 409 **sans `code`** (`PatientOppositionGuard` → `ConflictException`) :
api-mcp la lirait `draft_locked`. Inatteignable depuis api-mcp, qui refuse toute adresse de patient en amont (A6).
Suite proposée : un code `PATIENT_OPPOSITION` dans le ProblemDetails d'api-mail.

**Reprise 1 — /develop --reprise (2026-12-11)**

Commit `api-mcp` `a908306` (poussé). Vert marqué : `api-mcp a908306c (develop)`. Build 0 avertissement, 0 erreur ;
`dotnet test` 622/622.

| Constat | Correctif | Test d'intégration | Preuve rouge |
|---|---|---|---|
| B1 noms affichés perdus | champ absent renvoyé tel quel (`current.To`, `current.Cc`) | `UpdateDraft_ReplacesOnlyTheGivenFields_…` (stub avec noms, `put.to[0].name` affirmé) | rouge sur le code d'avant (`null`) |
| B2 patient gardé non refusé | à, cc et cci réunis contrôlés | `UpdateDraft_OfADraftToAPatient_IsRefused_AndNothingIsWritten` | rouge sur le code d'avant, puis mutation M9 |
| B3 verrou | (garde existante) | `UpdateDraft_OfADraftBeingSent_IsDraftLocked_AndNothingIsWritten` | mutation M8 (garde retirée) → rouge |
| B3 nouveau texte | — | `UpdateDraft_WithANewText_EscapesItAndAddsTheSignatureAgain` | rouge sur le code d'avant (voir ci-dessous) |
| S1 fenêtre relecture → envoi | le brouillon relu et comparé est le corps de `POST …/send` | `SendDraft_WithTheExactEcho_…` (corps reçu par api-mail affirmé) | rouge sur le code d'avant, puis mutation M10 (`null`) |
| S2 bcc revalidé | bcc gardé sans revalidation de format | `UpdateDraft_KeepsAStoredBlindCopy_WithoutRevalidatingIt` | rouge sur le code d'avant |
| S3 rang de `DraftStatusDto` | `ENUMS_BY_RANK` complété | `test_reordering_the_draft_status_is_an_impact` | entrée retirée → rouge |
| S4 stubs | signature absente en 204 ; commentaire sur le 409 d'opposition | — | — |

Défaut trouvé par le nouveau test du texte : `WebUtility.HtmlEncode` changeait chaque lettre accentuée en entité
(`R&#233;sultat`). `ToHtml` n'échappe plus que `& < > " '`. Test unitaire `ToHtml_KeepsAccentedLettersAsTheyAre`.
Passe qualité : non rejouée en reprise (déjà faite sur ce dépôt, diff de reprise étroit).

**Reprise 2 — /develop --reprise (2026-12-11)**

Commit `api-mcp` `64d6c62` (poussé). Vert marqué : `api-mcp 64d6c624 (develop)`. Build 0 avertissement, 0 erreur ;
`dotnet test` 625/625.

| Constat | Correctif | Test d'intégration | Preuve rouge |
|---|---|---|---|
| B4 corps de l'envoi non prouvé | (code déjà fidèle) stub `DraftFlags` : accusé de lecture, `blockPatientReply`, `references`, annule-et-remplace | `SendDraft_SendsTheComparedDraft_WithEverythingItCarries` (cci avec nom, pièce jointe avec contenu, fil, drapeaux) | mutations M11 (accusé à `false`), M12 (`CancelAndReplaceUid` à `null`), M13 (cci vidée) → rouge |
| S5 plafond sur les destinataires gardés | `EnsureRecipientCount` seulement si `to` ou `cc` donné | `UpdateDraft_OfAStoredDraftOverTheRecipientCap_StillChangesItsSubject` | rouge sur le code d'avant |
| S6 nom perdu d'une adresse redonnée | `DraftRules.ToApi(adresses, connues)` reprend le nom, casse ignorée | `UpdateDraft_WithARecipientGivenAgain_KeepsItsDisplayName` | rouge sur le code d'avant |

Plan de contrôle : `skip_unless_mcp_has` dans `test_mcp_impact.py`. Un test qui affirme la surface d'une task en cours
(513, 514, 515) se saute dans un couloir qui n'a pas son api-mcp. Les deux tests de task-515 échouaient sur
`origin/develop` dans tout autre couloir, et ceux de task-513 l'auraient fait aussi.

### Recouvrement avec task-514 (couloir forge-2, PR api-mcp ouverte, non mergée)
task-514 (répondre, transférer) a été développée en parallèle sur le même dépôt, depuis le même `develop`. Une fusion
d'essai (`git merge-tree`) des deux branches donne :
- des conflits textuels dans `README.md`, `Tools/DirectoryTools.cs` et `Tools/ToolErrors.cs` ;
- un conflit de sens dans `ApiMailContracts.cs`, fusionné sans conflit textuel mais qui ne compilera pas : deux
  `record ApiSaveDraft`. Celui de task-514 est réduit et porte des pièces jointes par référence (`ApiDraftAttachment`).
  Celui de task-513 est complet, pour garder intact un brouillon modifié ;
- deux aides pour la même règle : `PatientAddress.Is` (task-514) et `DraftRules.IsPatientAddress` (task-513) ;
- deux codes pour le même refus : `patient_recipient` (task-514) et `patient_recipient_refused` (task-513).

Conduite (corrigée en validation finale, alignée sur task-514) : la PR de task-513 se merge **avant** celle de
task-514, dont l'`undo` désigne `delete_draft`. La branche de task-514 se synchronise ensuite
(`git merge origin/develop`, règle 4). Il faut alors un seul `ApiSaveDraft`, le complet, dont les pièces jointes
acceptent la forme par référence, et une seule aide d'adresse de patient (`PatientAddress`). Le choix d'un code
unique (`patient_recipient` ou `patient_recipient_refused`) est un **arbitrage humain** : il touche le contrat des deux
US. Côté plan de contrôle, les déclarations de `contract_impact.py` des deux tasks sont déjà réunies. Le test de surface
de task-514 ne se saute plus que sans `ApiDraftAttachment`, car `ApiSaveDraft` existe désormais aussi dans task-513.

### Passe qualité `/simplify`
Appliqué : chemin de signature unique (`SignedBodyAsync`), règle d'adresse de patient unique (`DirectoryTools` reprend
`DraftRules.IsPatientAddress`), `MailTools.MailboxArgument` et `MessageText.CleanCut` réutilisés, gabarits
`DraftsRoute` / `SignatureRoute` en constantes, refus journalisés par `ToolRunner` seulement, `AllRecipients` par
`FromApi`, stubs `Draft`/`Drafts` par `ApiMailStub.Get`. Écarté : lectures parallèles brouillon + signature (gain
faible), champs constants des vues (au schéma de sortie), stubs d'erreur par `Problem` (qui répond à tout verbe).
Re-validation : build vert, 617/617.

Serena : non utilisé (api-mcp hors périmètre Serena), recherches par Grep.

## PRs

- `api-mcp` : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/13 — label `awaiting-human-merge`
  - **Ordre de merge** : #13 d'abord, puis #11 (task-514), dont l'`undo` désigne `delete_draft`. La branche de #11 se
    synchronise ensuite : `ApiSaveDraft` en double, codes de refus d'une adresse de patient à unifier (arbitrage humain).

### Validation finale (2026-12-11)
- Build + tests : vert de /develop réutilisé (`64d6c624`, 625/625), aucun commit depuis l'approbation.
- `develop` d'api-mcp inchangé depuis la création de la branche : pas de synchronisation.
- DoD : tous les points cochés. 4a (règle 1b) : prouvée, voir le Develop log. 4b : E2E skipped (aucune voie).
  4c : aucun impact pour les trois consommateurs.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sub-agent `reviewer` (Opus 5.5). Diff `api-mcp` `origin/develop...eb32032`, plus `Tools/contracts`.
Serena : non utilisé (api-mcp hors périmètre Serena ; côté api-mail, contrôleurs, service et DTO lus directement), repli git grep.

Contrat (4c) : api-mcp **aucun impact** · client-mobile **aucun impact** · client-angular **aucun impact**.
Scénario e2e (4b, DoD) : sans objet (aucun parcours médecin client-mobile ou client-angular).

#### À corriger par la reprise
- **B1** `update_draft` efface le nom affiché des destinataires « à » et « cc » qu'il ne change pas : `FromApi` puis
  `ToApi(…, null)`. Le stub `DraftDto` n'a jamais de nom, donc le test ne le voit pas. Garder `current.To` et `current.Cc`
  tels quels quand le champ est absent, donner un nom au stub, affirmer `put.to[0].name`, et le voir rouge.
- **B2** `update_draft` ne refuse pas un brouillon dont un destinataire « à » ou « cc » gardé est un patient (règle 4 :
  refus à la modification). Contrôler à, cc et cci réunis. Test d'intégration avec zéro PUT, vu rouge.
- **B3** (règle 1b) `update_draft` n'a pas de test d'intégration pour trois cas : le verrou `draft_locked` d'un brouillon
  en cours d'envoi, que rien ne protège côté api-mail (PUT avec 0 appel, vu rouge) ; le chemin « nouveau texte » (HTML
  échappé et signature ajoutée de nouveau, vu rouge) ; le refus d'un patient (B2).
- **S1** (défaut réel, même passe) : entre la relecture et l'envoi, une modification faite dans l'application partirait
  sans accord. Envoyer comme corps de `POST …/send` le brouillon relu et comparé, et le prouver par un test.
- **S2** (même passe) : `update_draft` revalide le format des copies cachées gardées, et rend `invalid_argument` sur un
  argument « bcc » que l'outil n'a pas. Sur les champs gardés, ne contrôler que le patient.
- **S3** (même passe) : `IsSending` décode `DraftStatusDto` par son rang. Ajouter `DraftStatusDto` à `ENUMS_BY_RANK` de
  `contract_impact.py`.
- **S4** (même passe) : sans signature par défaut, le stub rend 200 `null`, mais api-mail rend 204. Pour le 409
  d'opposition, commenter dans le test que le code `PATIENT_OPPOSITION` n'est pas encore émis par api-mail.

#### Arbitrage humain
- Code unique pour le refus d'une adresse de patient : `patient_recipient` (task-514) ou `patient_recipient_refused`
  (task-513). À trancher à la synchronisation après le merge de task-514 (voir le Develop log).

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : sub-agent `reviewer`. Diff de reprise `eb32032..a908306` lu d'abord, puis `origin/develop...a908306`.
Serena : indisponible (api-mcp hors périmètre ; api-mail `DraftController` et `DraftService` lus directement), repli git grep.
Contrat (4c) : api-mcp **aucun impact** · client-mobile **aucun impact** · client-angular **aucun impact**.
Constats du passage 1 : B1, B2, B3, S1, S2, S3, S4 corrigés, aucune récidive.

#### À corriger par la reprise
- **B4** (nouveau, né du correctif S1) : depuis S1, le corps de `POST …/send` remplace le brouillon d'api-mail et c'est
  lui qui part. Or le test d'envoi n'en lit que quatre champs. Si l'on perdait l'accusé de lecture, la copie cachée,
  les pièces jointes, `references`, `blockPatientReply` ou l'annule-et-remplace, tous les tests resteraient verts.
  À faire : donner ces champs au brouillon relu (stub), les affirmer dans le corps reçu par api-mail, et voir le test
  rouge par mutation (accusé de lecture à `false`, `CancelAndReplaceUid` à `null`).
- **S5** (même passe) : `update_draft` compte les destinataires gardés. Il ne doit contrôler le nombre que si `to` ou
  `cc` est donné. Sinon, un brouillon de l'application à plus de 20 destinataires ne peut plus changer d'objet.
- **S6** (même passe) : un `to` ou un `cc` redonné perd le nom affiché d'une adresse déjà présente. Reprendre ce nom,
  casse ignorée.

#### Arbitrage humain
- Inchangé : code unique pour le refus d'une adresse de patient, à trancher avec task-514.

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

**approved at** : `api-mcp` `64d6c62` (feat/task-513-mcp-rediger-et-envoyer-un-message).
Relecteur : sub-agent `reviewer`. Diff de reprise `a908306..64d6c62` lu d'abord, puis `origin/develop...64d6c62`.
Serena : indisponible (api-mcp hors périmètre ; `DraftController`, `DraftService` et DTO d'api-mail lus directement), repli git grep.
Contrat (4c) : api-mcp **aucun impact** · client-mobile **aucun impact** · client-angular **aucun impact**.
Scénario e2e (4b, DoD) : sans objet (aucun parcours médecin client-mobile ou client-angular).
Constats : B1 à B4 et S1 à S6 corrigés, aucune récidive.

Règle 1b, de bout en bout (comportement → test d'intégration `DraftToolsTests` → preuve rouge) : voir les tables du
passage 1 et des reprises 1 et 2 du `## Develop log`. Aucun comportement atteignable par un outil sans test vu rouge.

#### Suggestions (non bloquantes)
- `ApiMailRoutes.cs:64` : le résumé de `DraftSend` dit encore qu'aucun contenu n'accompagne l'envoi. C'est faux depuis
  S1, et un lecteur qui le croirait pourrait retirer le corps, ce qui rouvrirait S1. À corriger.
- `oppositionAcknowledged` n'est affirmé par aucun test (cas inatteignable, A6) : l'ajouter à `DraftFlags`.
- Pas de test unitaire pour `DraftRules.ToApi(adresses, connues)` (le comportement est couvert en intégration).
- Les pièces jointes d'un brouillon passent deux fois par la mémoire d'api-mcp, à la relecture puis à l'envoi
  (conséquence de S1). À surveiller sur les gros brouillons.
- Traçabilité : `skip_unless_mcp_has` est arrivé dans la résolution de fusion `4cd574c` du plan de contrôle, pas
  dans le commit de la reprise 2.

#### Arbitrage humain
- Code unique pour le refus d'une adresse de patient : `patient_recipient` (task-514) ou `patient_recipient_refused`
  (task-513), à trancher à la synchronisation après le merge de task-514. Recommandation de la forge :
  `patient_recipient_refused`, qui dit le refus, avec l'aide unique `PatientAddress` de task-514.

## E2E log

**E2E : skipped** — aucune voie touchée (repos touchés : `api-mcp`). `/e2e` n'a pas de voie `api-mcp` : le filet de
la règle 1b passe par les tests d'intégration d'api-mcp, sur la vraie pile HTTP MCP. `/sonar`, `/lint-angular` et
`/lint-mobile` ont aussi sauté : `api-mail`, `client-angular` et `client-mobile` ne sont pas touchés.

## Timings

*(généré par `tools/timing/report.sh --task task-513 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 44 s | — | — | — | — |
| /develop | ok | 6 min 33 s | 5 (37 s) | 6 (9 min 44 s) | — | api-mcp 5B/6T, reprise 2 |
| /review-code | ok | 1 min 59 s | — | — | — | — |
| /e2e | skipped | 0.2 s | — | — | — | aucune voie touchée (api-mcp) |
| /review | ok | 50 s | — | — | — | — |
| /tech-writer | ok | 1 min 02 s | — | — | — | — |
| **Total cycle** | | **11 min 11 s** | **5 (37 s)** | **6 (9 min 44 s)** | **0 (0.0 s)** | |

## Merged

- **Date** : 2026-12-11 (`/merge task-513 --i-tested`, déclenché par l'humain)
- `api-mcp` : PR [#13](https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/13) squash-mergée → `643986a` sur `develop` ; label `awaiting-human-merge` retiré ; branche `feat/task-513-…` supprimée (distante ; aucune branche locale sur ce couloir)
- CI `develop` : aucun workflow GitHub Actions sur api-mcp (aucun run à vérifier)
- Staging : aucune branche `forge/staging-*`
