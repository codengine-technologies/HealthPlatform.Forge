# Règles — rédaction : réponse, transfert, signature, modèles, brouillons, message envoyé

Campagne `2026-12-31-redaction`, api-mail `e81b534d`. Statut : `écrite` (déjà énoncée, source citée), `validée`
(confirmée par l'humain), `proposée` (déduite par Claude). R1 à R7 validées par l'humain le 2026-12-31, telles qu'écrites.

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Le message reçu par le destinataire porte tout ce que le médecin a écrit et cité, avec ses destinataires, son objet et ses pièces jointes, quel que soit le chemin : envoi direct, brouillon, confirmation avec la carte, annule et remplace | `DraftService.cs:452` pour le brouillon (« rien de ce que le praticien a mis dans le brouillon ne se perd ») ; étendue aux autres chemins par Claude | validée |
| R2 | Le message envoyé porte la signature que le médecin voyait à l'écran, une seule fois, au-dessus du message cité ; s'il a choisi « Aucune signature », il n'en porte aucune | task-376, ANG-43, pour l'écran web (une seule signature, au-dessus de la citation) et fiche d'aide « signatures » (choix « Aucune signature ») ; étendue au message envoyé par Claude | validée |
| R3 | Une réponse cite tout le texte propre du message d'origine et rien de l'historique qu'il citait ; en cas de doute elle cite le message entier ; citation décochée, rien du message d'origine ne part | task-488, décisions humaines 1, 2 et 4 ; task-610 | validée |
| R4 | Un brouillon rouvert est celui qui a été laissé : texte, destinataires, objet, pièces jointes et choix ; l'enregistrer de nouveau sans rien changer ne change rien | fiche d'aide « brouillons » (« le texte, les destinataires et les pièces jointes sont repris ») et `DraftService.cs:452` ; second membre ajouté par Claude | validée |
| R5 | Le destinataire lit le même message, que son logiciel affiche la version mise en forme ou la version texte simple | déduite ; CODE-053 en est un cas déjà connu | validée |
| R6 | Un modèle ou une signature enregistrés sont rendus avec tout leur texte, ou refusés avec un motif ; il n'y a jamais deux signatures par défaut | déduite ; task-469 pour les refus motivés, fiche d'aide « signatures » pour la signature par défaut unique (« Il n'y en a qu'une ») | validée |
| R7 | Sur une boîte partagée, le message part avec la signature de la personne qui l'envoie, jamais avec la signature par défaut d'une autre ; les modèles et les brouillons sont les mêmes pour tous | `CLAUDE.md`, règle 14 (« ce qui appartient à la personne : ses réglages et ses signatures ») ; fiches d'aide « modèles » et « brouillons » ; « la personne qui l'envoie » précisé par Claude | validée |

## Portes d'entrée

Carte faite avec Serena et `git grep` : graphify n'est pas installé sur cette VM.

| Porte | Route | Service |
|---|---|---|
| Envoi direct | `POST mail/sendmail` | `OutgoingMailService` |
| Brouillon : enregistrer, relire, envoyer | `POST`, `PUT`, `GET mail/drafts`, `POST mail/drafts/{id}/send` | `DraftService`, puis `OutgoingMailService` |
| Mis de côté sans la carte, puis confirmé | `sendmail`, brouillon, réponse ou remplacement hors ligne, puis `POST mail/pending-emails/{id}/send` | `PendingActionService`, puis `OutgoingMailService` |
| Annule et remplace | `GET …/cancel-and-replace-draft`, `POST …/cancel-and-replace` | `MailCancellationService`, `OutgoingMailService` |
| Réponse de la vue conversation | `POST mail/conversation/{messageId}/reply` | `ConversationService`, `ConversationReplyComposer` |
| Citation d'une réponse classique | `GET mail/{messageId}/reply-quote` | `ConversationService`, `ReplyQuotes`, `ConversationQuoteSplitter` |
| Signatures | `SignatureController` ; première signature créée par `MailboxPrefillService` | `MailSignatureRepository`, par personne |
| Modèles | `MailTemplateController` | `MailTemplateRepository`, par boîte |

- Tous les envois convergent vers `OutgoingMailService.SendAsync`, puis `SmtpService.SendMailAsync`, qui construit le
  message et ajoute la signature par défaut (`SmtpService.cs:423-462`).
- Deux endroits posent une signature côté serveur : `SmtpService` (à la fin du corps) et `ConversationReplyComposer`
  (au-dessus de la citation). Les deux clients et le serveur MCP posent aussi la leur avant l'envoi.
- Le serveur n'a pas de route de transfert : le client compose la citation, le serveur relit les pièces par référence.
- Assainissement du corps : brouillon à l'écriture, à la lecture et à l'envoi ; modèle et signature à l'écriture et à la
  lecture ; envoi direct, jamais.

## Lu dans le code, à éprouver (aucun tir, aucun verdict)

- **R2, web** : le serveur reconnaît une signature déjà posée au seul commentaire `<!-- signature -->`
  (`SmtpService.cs:437`). L'éditeur web retire ce commentaire à la première frappe et garde un autre repère
  (`data-mss-role`), que le serveur ne lit pas. Une seconde signature serait ajoutée sous la citation.
- **R2, « Aucune signature »** : ce choix n'est pas transmis au serveur, qui ajouterait alors la signature par défaut.
- **R2, transfert** : l'assainisseur garde les commentaires. Transférer un message déjà signé par la plateforme pourrait
  faire croire que la signature du médecin est présente.
- **R5, web** : l'écran envoie le corps HTML, balises comprises, comme version texte simple. La signature ajoutée par le
  serveur n'entre que dans la version mise en forme.

## Générateurs

- **Gestes** (R1, R2, R4, R5, R7), projet `mss.mail.integration.tests`, vraie API, vraie base, vrai Redis, vrai serveur de
  messagerie, sur le montage de `SendPathsEndToEndTests` : écrire, choisir ou retirer la signature, enregistrer, rouvrir,
  envoyer par chaque chemin, puis relire le message reçu. Deux personnes sur la même boîte pour R7.
- **Textes** (R3), projet `mss.mail.application.tests` : fils de messages composés, passés aux vrais `ConversationText`,
  `ReplyQuotes` et `ConversationReplyComposer`. La réponse par la route est rejouée sur quelques cas.
- **Valeurs** (R6), par l'API et la vraie base.

Le corps généré imite celui de chaque client : web avant et après la première frappe, mobile, serveur MCP. Un corps que
seul le générateur saurait produire ne compte pas.

Défauts plausibles : texte écrit sous la signature ou dans la citation, « < 12 » dans une phrase, tableau de résultats,
image collée, retours à la ligne, message d'origine déjà signé, message d'origine en texte simple, deux pièces de même nom,
adresse en copie cachée, signature vide, brouillon repris par l'autre personne.

## Formes théoriques, écartées du tir

- Corps de plus de 4 millions de caractères de texte (CODE-046) ou de plus de 512 niveaux d'imbrication.
- Message avec un texte simple et sans version mise en forme (CODE-053) : les deux clients et le serveur MCP envoient
  toujours les deux.
- Formulaire ou bouton dans un texte écrit sur le web : l'éditeur ne les garde pas. Par collage sur le mobile, la forme
  est possible mais rare : elle reste dans le tir.

## Ce que ces règles ne couvrent pas

- Déjà connus, cités et non recomptés : CODE-042 à CODE-056 (envoi et brouillons), dont la modification enregistrée pendant
  l'envoi (CODE-044) et le double envoi (CODE-048 à CODE-050) ; task-610 ; signature d'annuaire qui revient
  (BH-af8d7558ec066881) ; original non marqué « transféré » quand le transfert part d'un brouillon (task-514).
- Les écrans : remplissage des variables d'un modèle, retrait de la citation vers un nouveau destinataire, case « Inclure le
  message d'origine » de la rédaction classique. Le serveur n'en voit que le résultat.
- L'affichage des fils (campagne « fils de conversation »), l'orthographe, l'assistant IA.
- La disparition d'un brouillon après 7 jours : décrite dans l'aide.
- La mise en forme retirée par sécurité : R1, R4 et R6 comparent le texte, les images et les tableaux, pas le style.

## Questions posées à l'humain avant validation

1. **R2** : le serveur ajoute aujourd'hui la signature par défaut quand il n'en trouve pas. Confirmez-vous que « Aucune
   signature » doit l'en empêcher ? Et pour un message arrivé sans signature ni choix (autre logiciel, écran pas encore
   chargé), faut-il la signature par défaut ou rien ?
2. **R2** : dans une réponse ou un transfert, une signature placée sous le message cité est-elle un défaut, ou acceptable ?
3. **R5** : la version texte simple doit-elle porter aussi la signature et la citation, ou seulement ce que le médecin a
   écrit ?
4. **R7** : un brouillon écrit et signé par le titulaire, puis envoyé par le délégataire : quelle signature doit partir,
   celle du brouillon ou celle de la personne qui envoie ? La règle est écrite ici avec la seconde réponse.
5. **R1** : quand la sécurité retire un contenu collé (formulaire, bouton), le texte qu'il contenait doit-il rester ?

## Décisions de l'humain (2026-12-31)

« R1 à R7 validées, propositions retenues ».

1. **R2** : oui, « Aucune signature » doit empêcher le serveur d'ajouter la signature par défaut. Un message arrivé sans
   signature ni choix (autre logiciel, écran pas encore chargé) n'est **pas tranché** : un écart sur ce seul point est une question.
2. **R2** : une signature placée sous le message cité est un défaut.
3. **R5** : la signature et la citation dans la version texte simple : **pas tranché**, donc une question.
4. **R7** : part la signature de la personne qui envoie, pas celle du brouillon.
5. **R1** : le texte d'un contenu collé retiré par la sécurité : **pas tranché**, donc une question.
