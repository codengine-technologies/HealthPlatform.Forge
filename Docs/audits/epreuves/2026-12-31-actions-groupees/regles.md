# Règles — actions groupées et actions de dossier

Campagne `2026-12-31-actions-groupees`, api-mail `e81b534d`. Statut : `écrite` (déjà énoncée, source citée), `validée`
(confirmée par l'humain), `proposée` (déduite par Claude, à confirmer).

**R1 à R7 validées par l'humain le 2026-12-31.**

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Une action groupée ne touche que les messages présents et désignés au moment où la personne confirme : un message arrivé après ne change pas, aucun message n'est perdu ni en double | task-448 (périmètre figé), task-524 règle 2 | validée |
| R2 | Le bilan d'une action de dossier ou de recherche dit le nombre exact de messages changés, et compte ou nomme ceux laissés de côté ; un message déjà parti ailleurs n'est jamais compté comme réussi | task-448, task-524 règles 4 et 9, task-597, task-621 | validée |
| R3 | Juste après une action groupée ou son annulation, les compteurs du dossier (non lus, à traiter, total) sont ceux qu'on obtient en comptant ses messages un par un | task-532, task-615 | validée |
| R4 | « Annuler » rend à chaque message changé par l'action son état d'avant, et ne défait rien d'autre : un message qu'une personne a traité entre-temps reste traité à son nom | task-454, task-493 règle 7, task-524 règle 3, aide « Traiter ou vider un dossier en une fois » | validée |
| R5 | Chaque message changé se retrouve au journal, au nom de la personne qui a agi ; un message non changé n'y figure jamais comme changé ; « Annuler » a sa propre trace, au nom de la personne qui annule | CLAUDE.md règle 14, task-524 règle 7, task-587, task-597 | validée |
| R6 | Par toutes les portes, une action groupée laisse à traiter un compte rendu de biologie à acquitter, n'acquitte rien, et garde le nom de la personne qui avait déjà traité un message | task-454, task-493 règle 3, task-524 règles 4 et 5 | validée |
| R7 | Un délégataire ne supprime définitivement plusieurs messages d'un coup par aucune porte, « Vider » comme sélection dans la Corbeille | task-524 règle 6 pour « Vider » seulement ; étendue à la sélection par Claude | validée |

## Précisions

- **R1** : « Traité » sur une sélection traite aussi les messages plus anciens du même échange (task-493), et l'état
  « traité » vaut pour toutes les copies d'un message (task-501). C'est voulu : l'attendu en tient compte.
- **R2** : hors sélection simple. Les routes `bulk/status/*` et `DELETE …/bulk` rendent le nombre demandé, absents
  compris ; aucun des deux clients n'affiche ce nombre.
- **R3** : « lu » et « non lu » sur une sélection partent vers le serveur de messagerie en arrière-plan ; le compteur se
  compare une fois cet envoi fini. Les actions de dossier se comparent aussitôt.
- **R4** : après « Traité », les messages restent lus même annulés ; l'aide le dit, ce n'est pas un écart.
- **R5** : une seule ligne de journal par action de dossier ou marquage groupé, avec la liste des messages ; une ligne par
  message pour les autres gestes.
- **R6** : un message attribué à une autre personne n'est pas dans la règle, parce que les portes diffèrent (question 2).

Précisé en écrivant le générateur :

- **R2** : le bilan est vérifié pour les actions de dossier, la recherche et la vue par étiquettes, pas pour « Traité » sur
  une sélection.
- **R5** : un message déjà dans l'état demandé (lu, non lu, étoile) et cité dans la trace n'est pas compté comme écart.
- **R1** : l'état « traité » suit le message par son identifiant, même rangé ailleurs ; ce n'est pas un écart.
- **R4** : après « Annuler », un message « remis à traiter » porte le nom de la personne qui annule ; ce n'est un écart que
  si une autre personne avait agi entre-temps.

## Portes d'entrée

Lues dans le code (graphify absent de la VM : `git grep`, pas de graphe).

| Porte | Route | Service |
|---|---|---|
| Dossier ou étiquette entière : lu, traité, vider | `POST mail/folder-actions/preview`, puis `POST mail/folder-actions` | `FolderActionService`, `ImapService.ApplyFolderFlagsAsync` |
| Annuler une action de dossier | `POST mail/folder-actions/{id}/undo` | `FolderActionService.UndoAsync` |
| Résultats de recherche : lu, non lu, étoile, déplacer, Corbeille | `POST mail/bulk-actions` (aussi utilisée par api-mcp) | `BulkMailActionService` |
| Sélection : lu, non lu, étoile | `PUT mail/folders/{f}/emails/bulk/status/{read,unread,flagged,unflagged}` | `EmailFlagService` |
| Sélection : traité | `PUT mail/folders/{f}/emails/bulk/status/handled` | `MailHandlingService.MarkHandledBulkAsync` |
| Vue par étiquettes : traité, « sans anomalie » | `PUT mail/tags/emails/status/handled` | `MailHandlingService.MarkTagViewHandledAsync` |
| Annuler un traitement | `PUT mail/emails/status/handled/undo` | `MailHandlingService.UndoHandledAsync` |
| Sélection : déplacer | `PUT mail/folders/{f}/emails/bulk/move` | `ImapFolderService.BulkMoveEmailsAsync` |
| Sélection : supprimer (définitif depuis la Corbeille) | `DELETE mail/folders/{f}/emails/bulk` | `ImapService.DeleteEmailsAsync` |

Écrivent aussi l'état « traité », et peuvent donc croiser un lot : bouton « Traité » et « Remettre à traiter » d'un
message, réponse, transfert, rangement hors de la Réception, rattachement patient, acquittement « Résolu ». Attribuer
une sélection (`…/bulk/assignee`) sert à préparer les cas ; ses propres règles ne sont pas éprouvées ici.

## Générateur

**Gestes**, sur la vraie API, la vraie base et le vrai serveur IMAP du banc d'intégration. Titulaire et délégataire sur
une boîte personnelle, et un autre logiciel de messagerie. Le membre d'une adresse organisationnelle, prévu pour R7, n'a
pas été joué. Suites
d'actions groupées par toutes les portes, mêlées à :

- un message qui arrive, part ou est supprimé entre l'aperçu et la confirmation ;
- une personne qui traite, attribue, remet à traiter ou déplace un message du lot avant « Annuler » ;
- deux actions groupées simultanées sur des lots qui se recouvrent, sur des messages jamais traités puis déjà traités ;
- la même action refaite, le même « Annuler » rejoué ;
- la messagerie coupée, ou sa réponse perdue, pendant l'action (outillage déjà présent dans le banc) ;
- des messages de toutes sortes : lu, non lu, remis à traiter, traité par l'autre, attribué, étiqueté, compte rendu à
  acquitter, échange de plusieurs messages, message présent dans deux dossiers.

Après chaque geste, tous les messages, les compteurs et le journal sont relus, par l'une ou l'autre personne tirée au sort. Le
journal est lu à la sortie du vrai service d'audit, pas par son écran. Pour R3, la liste
des dossiers passe par le vrai cache Redis du banc (`KeepFolderListInCache`, task-615) et elle est chargée avant le geste.

## Formes jugées théoriques

- Même message deux fois dans une liste, liste vide, identifiant 0 : aucun client n'en envoie.
- Plus de 2 000 messages : la recherche découpe, les autres routes refusent ; déjà couvert par task-448 et task-595.
- Message sans identifiant (`Message-ID`) : « Traité » sur une sélection l'écarterait sans le compter. Fréquence non
  mesurée ; un message MSSanté normal en porte un.
- Dossier recréé sur le serveur entre l'aperçu et la confirmation : refusé par le code.
- Serveur qui ne dit pas quels messages il a déplacés (sans UIDPLUS) : task-597 garde alors tout comme déplacé.
- Dossier d'origine égal au dossier d'arrivée : comptés sans être touchés ; voulu, un test l'affirme
  (`Move_WithinTheSameFolder_TouchesNothing_AndCountsTheMessages`).

## Déjà connus, à ne pas recompter

- Essai du 2026-12-24 (`Docs/audits/tests/essais-2026-12-24/rapport.md`), aucune task trouvée, code inchangé à la lecture :
  - **M1** : ranger un message déjà traité remplace le nom de la personne qui l'avait traité (touche R6) ;
  - **M2** : « Annuler » un traitement efface aussi le « traité » posé par une autre personne (touche R4) ;
  - **M3** : « Annuler » après un déplacement répond oui sans rien annuler (touche R4) ;
  - **M4** : supprimer un message déjà parti répond oui.
- Le registre des audits de code n'a aucun constat ouvert propre aux actions groupées d'api-mail ; CODE-022 (mauvais
  messages touchés, côté web) est corrigé.

## Pistes lues dans le code, non exécutées

- `DELETE …/emails/bulk` depuis la Corbeille ne contrôle aucun rôle, alors que « Vider » refuse un délégataire (R7).
- La suppression groupée trace un succès pour un message déjà parti, avec la mention « already deleted » (R5).
- Une action de dossier « traité » n'émet pas l'évènement temps réel que les autres traitements envoient : l'écran d'un
  collègue pourrait rester en retard jusqu'à sa prochaine lecture (hors des règles, question 4).

## Ce que ces règles ne couvrent pas

- Les écrans, leurs avis et les compteurs que les clients corrigent eux-mêmes.
- Le hors-ligne, la durée d'une action sur un gros dossier.
- Le choix des messages par la recherche, et le critère « sans anomalie » (task-636).

## Décisions de l'humain (2026-12-31)

1. R7 vaut telle qu'énoncée : un délégataire ne supprime définitivement une sélection de la Corbeille par aucune porte. Un
   écart est un défaut.
2. Messages attribués à une autre personne, laissés par « Tout marquer comme traité » et traités par « Traité » sur une
   sélection : **non tranché**, reste une question.
3. Suppression groupée d'un message déjà parti : R5 s'applique telle qu'énoncée. Trace d'échec ou aucune trace : **non
   tranché**, reste une question.
4. Mise à jour aussitôt de l'écran d'un collègue après une action de dossier : **non tranché**, hors des règles.
5. M1, M2 et M3 restent « déjà connus » : cités, pas recomptés.
