# task-658 — Les images d'un message s'affichent à leur place dans le texte

**Repos**: api-mail, dtos-mss, client-mobile, client-angular
**Reprises**: 1
**Couloir**: forge-6
**Dependencies**: task-647
**Type**: feat
**Catégorie**: FONCTIONNEL
**Priorité**: normale
**Epic**: E009

> Demande humaine du 2027-01-01, en relisant task-647. task-647 liste tous les fichiers reçus, logos de signature compris. Celle-ci
> affiche les images à leur place et les retire alors de la liste, comme le font les logiciels de messagerie courants.
> **Source** : constat **E2** de `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/rapport.md`.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un confrère vous écrit « regardez la lésion ci-dessous » et colle une photo dans son texte. Sa signature porte le logo de son cabinet.

### Le problème

À la place de la photo, vous voyez un cadre vide. Après task-647, la photo est dans les pièces jointes, mêlée aux logos.

### Le comportement attendu

La photo et le logo s'affichent là où le confrère les a mis. Les pièces jointes ne montrent que les vrais documents.

## Objectif

Afficher dans le texte les images **embarquées dans le message et citées par son texte** (`cid:`), sur le web et le mobile.

## Ce qui est établi (code lu le 2027-01-01)

- `HtmlBodySanitizer.cs:97` garde déjà l'adresse `cid:` dans le corps.
- Les deux clients la traitent comme locale (`remote-content.util.ts`), mais aucun ne la remplace par l'image.
- `AttachmentDto` ne porte pas l'identifiant de l'image (`Content-ID`) : un client ne peut pas relier le repère au fichier.
- Le web affiche le corps dans un cadre isolé (`medical-html-frame`). Le mobile a une politique de sécurité de contenu (`src/index*.html`).

## Règles

1. Une image est affichée à sa place si le texte la cite, si elle est dans le message, et si son format est affichable : PNG, JPEG, GIF ou WebP.
   Le type est vérifié sur le contenu, pas sur la seule déclaration de l'expéditeur. Le SVG n'est jamais affiché : il peut porter du script.
2. **Un fichier est toujours visible quelque part.** Une image affichée quitte la liste des pièces jointes. Une image non affichée y
   reste : non citée, format non affichable, trop lourde, illisible, ou message montré en texte brut.
3. Le serveur garde la liste **complète** et signale les images citées. C'est le client qui les masque, une fois affichées. api-mcp
   continue ainsi de voir toutes les pièces.
4. **Un transfert emporte toutes les images**, même masquées de la liste. Sinon le défaut E8, corrigé par task-647, reviendrait.
5. Le texte s'affiche **sans attendre** les images. Elles sont chargées à l'ouverture du message, jamais à l'affichage de la liste.
   Limites proposées : 5 Mo par image et 15 Mo par message ; au-delà, l'image reste dans les pièces jointes.
6. Les images **distantes** restent bloquées jusqu'à « Afficher les images ». Une image embarquée ne contacte aucun site : elle
   s'affiche sans ce bouton.
7. Le chargement automatique d'une image n'est pas un téléchargement fait par le médecin : il n'ajoute pas de ligne « pièce jointe
   téléchargée » au journal. L'ouverture du message reste tracée au nom de la personne, comme aujourd'hui (règle 14).
8. Le trombone et le nombre de pièces ne comptent pas les images citées et affichables. Un message qui n'a qu'un logo n'a pas de trombone.

## Points de vigilance

- **Cadre isolé du web** : ne pas assouplir son attribut `sandbox`. Vérifier d'abord quelle forme d'adresse d'image il accepte. Même
  prudence pour la politique de sécurité du mobile.
- **Contrat** : champ ajouté, jamais retiré ni renommé. `contract_impact.py check` rend 0. Colonne ajoutée en base : relire la migration
  (règle 7c).
- **Nombre de pièces** : à la réception, l'en-tête arrive avant le texte. Le nombre doit se corriger quand le texte est connu.
- **Même image citée deux fois** : chargée une seule fois. Identifiant écrit avec ou sans chevrons, ou encodé dans l'adresse : reconnu.
- **Tous les écrans de lecture** : message, conversation, fenêtre de lecture seule du web. Un écran oublié garderait le cadre vide.

## Hors périmètre

- Messages déjà reçus : bases de test, même décision humaine que pour task-647 (2027-01-01).
- Images citées dans le texte repris par une **réponse** : inchangé.
- Images dans l'impression et l'export PDF.
- Aperçu d'un PDF au milieu du texte : il reste dans les pièces jointes.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Test d'intégration de bout en bout pour l'ouverture d'un message : l'image citée est signalée avec son identifiant, l'image non citée
      et le PDF ne le sont pas, lus dans la vraie réponse, vu rouge (règle 1b)
- [ ] Test d'intégration : l'image citée se charge octet pour octet ; un SVG, ou un fichier qui se dit PNG sans l'être, n'est pas
      affichable ; vu rouge
- [ ] Test d'intégration : le nombre de pièces d'un message qui n'a qu'un logo est 0 dans la liste ; vu rouge
- [ ] Test d'intégration : un transfert emporte l'image affichée, lue dans le message réellement envoyé ; vu rouge
- [ ] Test d'intégration : ouvrir le message n'ajoute aucune ligne de téléchargement au journal, et trace la lecture à son auteur réel,
      avec **deux personnes** sur la même boîte
- [ ] Tests de composant, web et mobile : image affichée et masquée de la liste ; chargement en échec, l'image revient dans la liste
- [ ] Le texte s'affiche avant la fin du chargement des images ; l'affichage de la liste ne charge aucune image
- [ ] Le `sandbox` du cadre web et la règle de script du mobile sont inchangés ; les images distantes restent bloquées
- [ ] Migration relue, sans opération inattendue
- [ ] Scénario **E2E-ATTACH-006** ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients, vu rouge : un message porte une photo citée et un PDF ; la photo est dans le texte, seul le PDF est listé
- [ ] Fiches d'aide `message-lire.md`, `pieces-jointes.md` et `erreurs-et-securite.md` mises à jour ;
      `python Tools/aide/aide.py check --task task-658` vert
- [ ] Aucune donnée de santé ni nom de fichier dans les journaux techniques

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web puis sur le mobile.
2. Depuis Outlook ou Apple Mail, envoyer un **nouveau** message fictif : une photo collée au milieu du texte, un logo en signature, un PDF
   joint.
3. Ouvrir le message : la photo et le logo sont à leur place. Seul le PDF est dans les pièces jointes.
4. Passer en texte brut : la photo et le logo reviennent dans les pièces jointes.
5. Transférer le message à une autre boîte de test : la photo, le logo et le PDF arrivent.
6. Ouvrir un message avec des images venues d'internet : elles restent bloquées jusqu'à « Afficher les images ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — confort de lecture d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : non applicable — les documents CDA, HPRIM et XDM ne changent pas
- **Tracé PGSSI-S** : ouverture du message tracée au nom de la personne qui l'a faite, conservation inchangée
- **Consentement patient** : non applicable — aucun partage nouveau
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — les images restent sur le serveur de messagerie et dans la base de la boîte
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle, aucun appel à un site extérieur

## Branches
- `api-mail` (pushed) : feat/hpf-task-658-messages-afficher-les-images-a-leur — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-658-messages-afficher-les-images-a-leur
- `dtos-mss` (pushed) : feat/hpf-task-658-messages-afficher-les-images-a-leur
- `client-mobile` (pushed) : feat/hpf-task-658-messages-afficher-les-images-a-leur
- `client-angular` (pushed, TFS) : feat/hpf-task-658-messages-afficher-les-images-a-leur — depuis feature/nova-mss-weda-integration

## Develop log

**Fait**
- `dtos-mss` (paquet `692.0.0`) : `AttachmentDto` et `ConversationAttachmentDto` portent `ContentId` et `IsInlineImage` ; `MailContentDto`
  porte `InlineImageContentIds`, connu dès la première ouverture, avant l'analyse.
- `api-mail` : les images citées par le texte assaini sont signalées (`InlineImages`), la liste reste complète, le nombre les ignore. Route
  `GET …/emails/{id}/inline-image?contentId=` : type lu dans les octets, CSP `sandbox`, `TraceExempt` avec raison. Migration : deux colonnes.
- `client-angular`, `client-mobile` : chargement à l'ouverture, après le texte ; image affichée retirée de la liste, remise en cas d'échec ou
  en texte brut. URL `data:` sur le web (cadre isolé), `blob:` sur le mobile. `sandbox` et CSP inchangés.

**Décisions à dire dans la PR**
- La conversation ne montre que le texte : les images y restent listées (règle 2), aucun écran changé.
- Une image déclarée `application/octet-stream` n'est pas affichée. Un faux PNG n'est découvert qu'à la première ouverture : il redevient alors
  une pièce jointe, et le nombre est corrigé.
- Une seconde pièce de même identifiant reste listée. Le filtre « avec pièce jointe » ignore les images affichées.
- Un message pas encore analysé : la route sert aussi une image non citée (le texte n'est pas connu). Après l'analyse, 404.
- `client-blazor` n'est pas passé au paquet 692 (hors `**Repos**`).

**Rouges vus (preuve par mutation, copies `git worktree` jetables)**
- (a) citation ignorée : `["photo1…", "autre…"]` au lieu de `["photo1…"]` ; image non citée servie ; SVG admis : signalé.
- (b) dernier octet retiré : octets différents, avant et après l'analyse ; contrôle des octets retiré : faux PNG servi.
- (c) images comptées : 1 au lieu de 0. (d) images retirées de la liste : transfert reçu sans `photo.png`.
- (e) ligne de téléchargement ajoutée : vue ; auteur figé : le délégataire tracé au nom du titulaire.
- Recherche, avec et sans pièce jointe : rouge chacun sous sa mutation.
- `E2E-ATTACH-006`, images non posées dans le texte : rouge sur les deux clients (« ses octets sont ceux du message », largeur 0 au lieu de 120) ;
  vert sans la mutation.

**Suites complètes** (0 échec) : api-mail 8 372 unitaires et 2 082 d'intégration ; `mss-lib` et 12 autres projets Nx ; mobile 2 761 (une première
passe, lancée avec deux autres suites, avait perdu le navigateur ; rejouée seule, verte).

**Contrôles** : `contract_impact.py check` 0 impact (3 consommateurs). Aide : fiche mise à jour (`message-lire`, `pieces-jointes`,
`erreurs-et-securite`). Migration relue : deux `AddColumn`, aucune opération inattendue, aucune donnée supprimée.
Serena : utilisé (1 recherche). frontend-design : sans objet (branchements seulement, ni libellé ni style). Référence Stitch : sans objet.
Passe qualité `/simplify`, faite en ligne (le brief interdit les sous-agents) : lecture base64 reprise de `readFileAsBase64`, commentaire périmé de
`MessageBodyFiles` corrigé.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer`. Serena : utilisé (7 recherches). Contrat : aucun impact (api-mcp, client-mobile, client-angular).
Aide : fiche mise à jour (`message-lire`, `pieces-jointes`, `erreurs-et-securite`).

#### À corriger par la reprise
- **B1** Transférer un message dont l'image citée n'a pas de nom de fichier est refusé (règle 4) : `OutgoingMailService.ResolvePartsByReferenceAsync`,
  `ImapService.FindAttachmentPartAsync`. Même cause : le ZIP omet les pièces sans nom.
- **B2** Règle 1b : filtre « avec pièce jointe » prouvé au dépôt seulement ; `ConversationAttachmentDto.ContentId` / `IsInlineImage` sans test.
- **S1** La route sert, après l'analyse, une image non citée quand la ligne n'est pas retrouvée (message d'avant la migration, autre écriture).
- **S2** Ordre des pièces non garanti par les lectures sans `OrderBy` ; `withoutDisplayedImages` doit retirer d'abord la pièce signalée.
- **S3** Course entre le refus d'un faux PNG et l'analyse : pièce sans identifiant mais encore signalée.
- **S4** Limite de 5 Mo prouvée en test unitaire seulement.

#### À dire dans la PR
- Avant l'analyse, la route sert aussi une image non citée. Web : le cadre se recharge à l'arrivée des images (S5), à regarder en recette.

## Timings

*(généré par `tools/timing/report.sh --task task-658 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 56 s | — | — | — | — |
| /develop | ok | 1 h 12 min | 10 (3 min 56 s) | 9 (54 min 39 s) | — | dtos-mss 2B/0T, api-mail 6B/5T, client-angular 1B/2T, client-mobile 1B/2T |
| /review-code | changes | 4 min 59 s | — | — | — | reprise 1 |
| **Total cycle** | | **1 h 19 min** | **10 (3 min 56 s)** | **9 (54 min 39 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : nuget-wait ×2 (41 s), restore ×1 (14 s)
