# task-652 — Une pièce jointe listée s'ouvre, et le ZIP n'est jamais incomplet en silence

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-4
**Reprises**: 1
**Dependencies**: task-647
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E3, E4, E6 et E7** de l'épreuve « pièces jointes » :
> 1. un message joint se télécharge en `.eml`, **d'un bloc** ;
> 2. une pièce sans nom est listée et s'ouvre avec un **nom de remplacement** ;
> 3. un ZIP incomplet est **refusé, ou livré avec un avertissement**, jamais incomplet en silence.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), `rapport.md`, sur api-mail `e81b534d`.
> **Dépendance** : task-647 change la liste des pièces, dans le même code. À démarrer après son merge.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un confrère vous transfère un message en pièce jointe, avec deux comptes rendus. Vous choisissez de tout télécharger.

### Le problème

Le message joint est dans la liste, mais ne s'ouvre jamais. Le ZIP s'enregistre normalement, avec une pièce de moins.

### Le risque pour vous

Vous croyez avoir tout archivé, et il manque un document.

### Le comportement attendu

Chaque pièce de la liste s'ouvre. Si une pièce ne peut pas être lue, l'application vous le dit au lieu de l'oublier.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E3**, majeur, occasionnel | R2 : toute pièce listée s'ouvre et donne le fichier envoyé | un message joint ne s'ouvre jamais : rien sur le mobile, erreur générale sur le web ; le transfert est refusé | `ImapService.cs:3838` et `:3757` | 40000055 |
| **E7**, majeur, occasionnel | R3 : « Tout télécharger » contient tout, ou prévient | le ZIP a une pièce de moins, parfois aucune, sans avertir | `src/Api/Controllers/V1/MailController.cs:1076` ; `src/Application/ServiceImplementation.cs:210` | 40000055, 40000011, 20000087 |
| **E4**, majeur, rare | R1 : chaque fichier reçu est listé, avec son nom | une ligne sans nom, impossible à ouvrir | `src/Application/Helpers/EmailAddressHelper.cs:111` | 20000014 |
| **E6**, mineur, rare | R2 | une pièce vide donne une erreur ; le médecin réessaie sans fin | `ImapService.cs:3757` | 40000011 |

`ImapService.cs` est dans `src/Application/Services/Implementation/`.

## Règles

1. Un message joint se télécharge entier, en un seul fichier `.eml`, avec ses propres pièces. Son nom vient de la pièce, ou à défaut d'un
   nom de remplacement. Il n'est pas ouvert dans l'application.
2. Une pièce sans nom reçoit un nom de remplacement stable, le même dans la liste, le téléchargement, le ZIP et le transfert. Reprendre
   celui de l'envoi depuis task-579 (« piece-jointe »), avec l'extension du type quand il est connu.
3. Plusieurs pièces sans nom s'ouvrent chacune avec leur contenu.
4. Une pièce de 0 octet est un fichier vide, pas une erreur. Une lecture ratée reste une erreur.
5. **ZIP** : si une pièce ne peut pas être lue, soit le téléchargement est refusé avec un motif lisible, soit il est livré et l'**écran**
   dit quelle pièce manque. Un simple fichier d'avertissement dans le ZIP ne suffit pas.
6. Pièce illisible parce que la messagerie est coupée : la réponse dit que la messagerie ne répond pas (503), pas « erreur inattendue ».
7. Un transfert accepte les messages joints, les pièces sans nom et les pièces vides.

**Piste pour le ZIP** : aujourd'hui, les en-têtes partent avant la lecture des pièces, donc l'erreur ne peut plus être dite. Le ZIP est
pourtant déjà préparé en entier avant d'être envoyé (`FileBufferingWriteStream`). Le préparer avant de répondre permet de refuser,
sans tout garder en mémoire. `/develop` choisit entre refus et avertissement, et l'écrit dans la PR.

## Tests rouges à intégrer (4 tests)

`PiecesJointesTestsRouges.cs.txt` : `Constat_E3_…`, `Constat_E4_…`, `Constat_E6_…`, `Constat_E7_…`. Ils utilisent les aides de
`PiecesJointesTestsVerts.cs.txt`.
- Deux tests existants fixent l'erreur d'E3 (`…WhenDownloadedEntityIsNotAMimePart_ReturnsError`) : à adapter.
- `Constat_E10` (le PDF ne cite pas une pièce sans nom) a la même origine qu'E4 et passera sans doute au vert. Il est au registre :
  l'intégrer s'il passe, ne rien élargir sinon.

## Hors périmètre

- **Non retenus par l'humain** : E5 (nom avec « %20 ») et E12 (homonymes dans la conversation).
- Au registre : E9 (nom avec une barre), E11, E13, E14.
- Lire un message joint dans l'application.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Les 4 tests rouges sont intégrés, vus rouges, puis verts (règle 1b)
- [ ] Le `.eml` téléchargé se relit comme un message : objet, texte et pièces d'origine
- [ ] Deux pièces sans nom dans le même message : deux noms affichés, deux contenus justes, ZIP compris
- [ ] ZIP avec une pièce illisible : refus ou avertissement lu dans la vraie réponse ; messagerie coupée : 503 et son code
- [ ] ZIP complet : même contenu qu'avant, pièces de même nom comprises ; mémoire bornée sur de grosses pièces
- [ ] Transfert d'un message joint, d'une pièce sans nom et d'une pièce vide : reçus par le destinataire
- [ ] Web et mobile, tests unitaires vus rouges : un `.eml` se télécharge, et un ZIP refusé ou incomplet s'annonce en clair
- [ ] Scénario **E2E-ATTACH-005** ajouté, `mobile: requis`, `angular: requis`, vu rouge : un message porte un message joint et un PDF ; le
      `.eml` se télécharge, et le ZIP contient les deux
- [ ] Fiche d'aide `pieces-jointes.md` : la phrase « elle manque dans le ZIP sans avertissement » est remplacée ;
      `python Tools/aide/aide.py check --task task-652` vert
- [ ] Aucun nom de fichier ni donnée de santé dans les journaux

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web puis sur le mobile.
2. Depuis un autre logiciel, envoyer un message fictif avec un message transféré « en pièce jointe » et un PDF.
3. Télécharger le message joint : un fichier `.eml` arrive et s'ouvre dans un logiciel de messagerie.
4. Choisir « Tout télécharger (ZIP) » : les deux fichiers y sont.
5. Avec l'équipe de test, recevoir une pièce sans nom et une pièce vide : les deux ont un nom et s'ouvrent.
6. Avec l'équipe de test, couper la messagerie puis demander le ZIP : l'écran dit que la messagerie ne répond pas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : lecture inchangée des documents CDA, HPRIM et XDM
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-643-tests-de-l-epreuve-actions-groupees (task-643 en archived-) → develop @0b3ce618.
- `api-mail` (pushed) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et
- `client-mobile` (pushed) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et
- `client-angular` (pushed, TFS) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touchés : api-mail, client-mobile, client-angular
- DTOs, interop, SDK : aucun changement. `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular)
- Commits : api-mail 719e2c56 ; client-mobile c017647 ; client-angular bcb47cfd
- **Correctif**
  - `AttachmentContent` : un message joint est lu d'un bloc en `.eml` ; une pièce que le serveur annonce vide est un contenu vide ; toute autre
    absence de contenu reste une erreur.
  - `AttachmentNames.Listed` : un seul nom de remplacement (`piece-jointe` + extension du type), calculé à la lecture. Liste, téléchargement,
    ZIP, transfert, vues patient, étiquette et conversation, et PDF exporté s'accordent. Les lignes déjà en base marchent sans migration.
  - ZIP préparé **avant** la réponse, dans un tampon qui passe sur disque au-delà d'un seuil : complet, ou refusé.
  - Web et mobile : un téléchargement ou un ZIP en échec s'annonce sous les pièces jointes (avant : rien à l'écran).
- **Choix de `/develop` (règle 5), à relire dans la PR** : le ZIP incomplet est **refusé**, pas livré avec un avertissement. Un ZIP livré
  quitte l'écran, et l'avertissement ne le suit pas. Réponse 409 `ATTACHMENT_UNREADABLE` ; messagerie coupée : 503 `MAIL_SERVER_UNAVAILABLE`.
- **E10** (nom vide dans le PDF exporté) intégré : même règle de nom.
- **Preuves rouges**
  - Intégration (`AttachmentsThatOpenEndToEndTests`, 15 cas ; vraie pile HTTP, PostgreSQL et IMAP), 13 cas joués sur le code d'avant : **11 rouges**,
    et 2 témoins verts (téléchargement seul messagerie coupée, ZIP d'un message analysé). Après : verts.
  - Les 2 cas ajoutés ensuite (noms dans les vues, PDF exporté) vus rouges par mutation. 10 mutations en 3 lots, toutes vues : nom dans le
    journal, pièce vide, ligne ancienne, vues étiquette, patient et conversation, PDF, message joint réduit à ses en-têtes, rang ignoré dans le
    ZIP, 503 rendu en 409. Restauré, recompilé.
  - **E2E-ATTACH-005** vu rouge sur **les deux clients** avec le code d'avant d'api-mail (« le message joint se télécharge sous son nom » : rien
    reçu), vert sur les deux après.
  - Composant des pièces jointes : 3 tests rouges sur le code d'avant du web ; 3 rouges par mutation sur le mobile.
- Passe qualité (/simplify), faite sur le diff avant le commit :
  - Appliqué : api-mail (nom qualifié inutile)
  - Sans changement : client-mobile, client-angular
  - Écarté : factoriser la fonction de lecture du ZIP des deux suites e2e (deux dépôts, copie voulue)
- frontend-design : appliqué (mail-attachment web et mobile : message d'échec sous la liste, `role="alert"`, même phrase, référence d'erreur)
- Stitch : aucun écran nouveau, un état d'erreur sur `mail-attachment` (référence existante)
- Aide : fiche mise à jour (pieces-jointes, message-lire) ; `aide.py check --task task-652` : aucune fiche périmée. Jeu de questions
  `help-eval` non rejoué : pas de clé d'IA sur ce couloir
- Serena : utilisé (2 recherches, appelants de `GetAttachmentFileNamesAsync` et `ExtractAttachments`)
- Trou du filet : ligne ajoutée dans `conventions/e2e.md`
- `mss.mail.integration.tests.csproj` et son verrou ajoutent PdfPig, à l'identique de la PR de task-654 : pas de conflit au merge
- Build et suites complètes : api-mail 10 432 tests verts (20 ignorés), dont 2 086 d'intégration ; client-mobile 2 743 ; client-angular build et suite verts
  - Deux tests de durée de `HtmlBodySanitizerAllowlistTests` (temps linéaire) rouges dans le passage complet, joué en même temps que les
    builds et suites des deux clients ; la suite `application` rejouée seule sur le même code : 5 468 verts. Sans rapport avec la task.
  - `MailClientSessionManagerCoverageTests.LockImapClientAsync_WhenCancelledAsTheLockIsGranted_…` : rouge une fois en cours de
    développement, vert ensuite. Instable, antérieur à la task.
- Vert marqué : api-mail, client-mobile, client-angular (`Tools/green/green.py`)
- Étape suivante : /review task-652 --code

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur : agent `reviewer`. Serena : utilisé (4 recherches, api-mail) ; git grep pour les clients
- contract_impact : api-mcp, client-mobile, client-angular, aucun impact
- Aide : fiche mise à jour (pieces-jointes, message-lire)

#### À corriger par la reprise

- **B1 (bloquant)** — `AttachmentsThatOpenEndToEndTests.TheArchive_WhenAPartIsUnreadable_…` annonce « rien n'est tracé comme sorti » sans lire
  de trace. Prouver sur le canal réel : ZIP refusé (409, 503), aucune trace `AttachmentsDownloadZip` ; ZIP complet, une seule, au nom de
  la personne, avec le bon nombre de pièces. Rouge par mutation.
- **A1** — un PDF ou une image de 0 octet ouvre un aperçu cassé sur les deux clients, alors que la fiche dit qu'il se télécharge vide.
- **A2** — un aperçu en échec se referme sans rien dire.
- **A3** — un document extrait et vide (0 octet, connu de la base seule) fait refuser le ZIP à chaque essai.
- **A4** — « .eml » ajouté à un nom de 253 à 256 caractères dépasse la colonne (256).
- **A5** — pas de cas au-delà de 5 Mo pour un message joint (téléchargement et ZIP).

Non repris : A6 (message supprimé du serveur : le conseil « une par une » aide peu), jugé acceptable par la revue.

#### Arbitrage humain

- Aucun. Le refus du ZIP, plutôt qu'un avertissement, est un choix permis par la règle 5 : à lire dans la PR.

## Timings

*(généré par `tools/timing/report.sh --task task-652 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 57 s | — | — | — | — |
| /develop | ok | 1 h 30 min | 14 (6 min 56 s) | 19 (1 h 13 min) | — | api-mail 12B/15T, client-mobile 1B/3T, client-angular 1B/1T |
| /review-code | changes | 5 min 35 s | — | — | — | reprise 1 |
| **Total cycle** | | **1 h 37 min** | **14 (6 min 56 s)** | **19 (1 h 13 min)** | **0 (0.0 s)** | |
