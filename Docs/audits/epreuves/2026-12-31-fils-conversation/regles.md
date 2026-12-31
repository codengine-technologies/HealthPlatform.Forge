# Règles — fils de conversation

Campagne `2026-12-31-fils-conversation`, api-mail `e81b534d`. Statut : `écrite` (déjà énoncée, source citée), `validée`
(confirmée par l'humain), `proposée` (déduite par Claude, à confirmer). **Règles validées par l'humain le 2026-12-31**, avec les
propositions de la section « Questions » : « R1 à R7 validées, propositions retenues ».

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Dans un dossier, un échange tient sur une seule ligne, celle de son message le plus récent dans ce dossier, connecté ou hors ligne | task-494 (« une ligne représente un fil entier »), task-545, points 1 et 3 ; task-268 pour les deux modes de lecture | validée |
| R2 | Le nombre écrit sur la ligne est celui des messages que l'on voit en ouvrant l'échange ; un message présent en plusieurs copies compte une fois et s'affiche une fois | task-494, règle 3 et task-545, point 2 (messages distincts) ; l'égalité avec les messages affichés est déduite par Claude | validée |
| R3 | Ouvrir un échange marque lus tous ses messages reçus, y compris la copie reçue d'un message envoyé à soi-même, et sa ligne n'est plus en gras ; aucun message d'un autre échange ne change | task-494, règle 4 ; task-556, point 1 ; « aucun autre échange » ajouté par Claude | validée |
| R4 | Quel que soit le message par lequel on l'ouvre, un échange montre les mêmes messages : tous ceux qui se répondent, et aucun d'un autre échange | déduite de `ThreadMessageIds.cs` (« de proche en proche ») ; task-268 a laissé la comparaison des identifiants par morceau hors périmètre | validée |
| R5 | « Traité » sur un message traite aussi les messages plus anciens du même échange encore à traiter, et eux seuls : jamais un plus récent, un déjà traité, un message attribué à une autre personne, une biologie à acquitter, un brouillon ou un message en Corbeille | task-493, règles 1 à 6 | validée |
| R6 | « Annuler » remet tous les messages traités par ce geste dans leur état d'avant, et ne touche à aucun autre | task-493, règle 7 ; « aucun autre » ajouté par Claude (écarts déjà connus, voir plus bas) | validée |
| R7 | Une réponse écrite depuis l'échange part à tous ses participants sauf la boîte, à personne d'autre, puis apparaît une seule fois, dans ce même échange | task-487, « Répondre » ; `ConversationParticipants.cs` ; « à personne d'autre » ajouté par Claude | validée |

## Générateur

**Gestes**, sur la vraie base PostgreSQL, le vrai serveur de messagerie du banc et la vraie API : recevoir un message ou une
réponse, répondre depuis l'échange, s'écrire à soi-même, copier ou déplacer un message, enregistrer un brouillon de
réponse, recevoir un accusé, ouvrir l'échange par n'importe lequel de ses messages, traiter (un message ou une sélection),
annuler. Deux personnes sur la même boîte, deux échanges en parallèle. Après chaque geste, relire toutes les lignes (connecté
et hors ligne), l'échange ouvert par chacun de ses messages, et l'état de chaque message. L'attendu vient de l'arbre de
réponses généré, jamais du code.

Une exception : ouvrir l'échange marque lu. Les états « lu » et « traité » se relisent donc avant toute ouverture.

Défauts plausibles, un seul par cas (deux au plus) :

| Défaut | Fréquence à ce stade | Règles |
|---|---|---|
| Accusé de lecture ou de distribution rattaché à l'échange | courant : « comme le posent la plupart des logiciels » (`ConversationEndToEndTests.cs`) | R2, R3 |
| Brouillon de réponse enregistré, ou message de l'échange en Corbeille | courant | R2 |
| Même message dans deux dossiers (à soi-même, copié) | occasionnel | R1, R2, R3 |
| Racine absente de la boîte (échange commencé avant, ou ailleurs) | occasionnel | R1, R4 |
| Réponse qui ne cite que son parent (`In-Reply-To` sans `References`) | inconnue, donc rare | R1, R2 |
| `References` raccourci par un logiciel : le début de l'échange manque | inconnue, donc rare | R1, R2 |
| `References` sans `In-Reply-To` | inconnue, donc rare | R1, R2 |
| Horloge du correspondant décalée : la réponse est datée avant la question | inconnue, donc rare | R1, R5 |
| Deux messages à la même seconde | rare | R1, R5 |
| Identifiant contenu dans un autre (« 12@labo » et « 112@labo ») | inconnue, donc rare | R3, R4, R7 |

## Carte des portes d'entrée

graphify est absent de la VM (code 4) : carte faite par `git grep` et lecture du code, sans Serena.

| Porte | Route (`api/v1/Mail/…`) | Ce qui décide du fil |
|---|---|---|
| Liste, connecté | `GET folders/{dossier}/emails/{ids}` | `OnlineMailDataProvider.EnrichWithThreadCountsAsync` → `MailRepository.GetThreadCountsAsync` et `GetThreadFolderViewsAsync` |
| Liste, hors ligne | même route | `OfflineMailDataProvider` → `MailRepository.GetMailsByUidsAsync` → `ComputeThreadCountsAsync` |
| Fil en en-têtes (lu aussi par api-mcp) | `GET thread/{messageId}` | `MailRepository.GetThreadAsync` → `ThreadMessageIds.CollectAsync` |
| Conversation ouverte | `GET conversation/{messageId}` ; la page 1 marque lu | `ConversationService.GetAsync` → `ConversationRepository.GetThreadAsync` → `ThreadMessageIds.CollectAsync` |
| Répondre depuis la conversation | `POST conversation/{messageId}/reply` | `ConversationService.ReplyAsync`, `ConversationParticipants`, `ConversationReplyComposer` |
| Citation d'une réponse, avec les participants du fil | `GET {messageId}/reply-quote` | `ConversationService.GetReplyQuoteAsync` |
| « Traité » sur un message | `PUT folders/{dossier}/emails/{uid}/status/handled` | `MailHandlingService.MarkHandledAsync` → `MailHandlingRepository.GetThreadsAsync` (`ThreadMessageIds.CollectAsync` puis `Roots`), `MailThreadHandlingRule` |
| « Traité » sur une sélection | `PUT folders/{dossier}/emails/bulk/status/handled?thread=true` | `MarkHandledBulkAsync`, même suite |
| « Annuler » | `PUT emails/status/handled/undo` | `UndoHandledAsync` |

**Autres écritures du même état « traité », volontairement sans effet sur le fil** (task-493, hors périmètre) : répondre,
transférer, ranger, rattacher un document, résoudre une biologie, traiter une vue par étiquette, import Weda.

**Trois définitions du fil coexistent**, c'est la première piste de la campagne :
1. la liste part d'**une racine** par message (le premier de `References`, sinon `In-Reply-To`) et cherche cette racine comme
   un morceau de texte ;
2. le fil et la conversation suivent les liens **de proche en proche**, avec la même recherche par morceau de texte ;
3. « Traité » suit les liens de proche en proche, puis sépare les fils par identifiant **exact**.

**Sans test direct** : `ThreadMessageIds.CollectAsync` et `Roots`, `MailHandlingRepository.GetThreadsAsync` (vus seulement à
travers l'API ou un substitut). `MailThreadHandlingRule` n'a qu'un test direct (même instant).

## Pistes lues dans le code, non exécutées

Lues avant les tirs. Leur verdict est dans `rapport.md` : la Corbeille tient, les trois autres pistes sont devenues E1 à E10.

- Le compteur et la ligne incluent accusés, brouillons et Corbeille. La conversation écarte accusés et brouillons, mais
  garde la Corbeille. Un accusé peut aussi être la ligne affichée de l'échange (R1, R2).
- Un accusé non lu garde la ligne en gras après l'ouverture : signalé par la revue de task-494 (H1), resté à l'arbitrage. La
  copie à soi-même, l'autre moitié de H1, est réglée par task-556 (R3).
- A, puis B qui répond à A, puis C qui répond à B sans `References` : la liste rattache C à B et B à A, la conversation réunit
  les trois (R1, R2).
- « 12@labo » est trouvé dans « 112@labo » : deux échanges sans lien peuvent se réunir à l'ouverture, donc aussi dans les
  destinataires d'une réponse. C'est le cas le plus grave s'il se confirme (R4, R7).

## Formes théoriques, écartées du tirage

- **Identifiant enregistré avec ses chevrons** : la lecture du serveur les retire ; seuls des tests en écrivent.
- **Message sans `Message-ID`** : exigé par MSSanté (va1.08, cité dans `SmtpService.cs`). Déjà couvert par task-545.
- **Message sans date d'envoi** : le code le prévoit (jamais un précédent), aucune source plausible trouvée.
- **Identifiants qui ne diffèrent que par la casse** : la comparaison est exacte, un test le fixe.
- **Boucle de réponses** (A répond à B, B répond à A) : impossible sans en-têtes fabriqués.

## Déjà connus, à ne pas recompter

- « Annuler » efface le traitement posé entre-temps par un collègue : essai 4 du 2026-12-24 (M2), BH-2c9eabbc7767c211 et
  BH-831edfc28ad8c443 (registre, sans task).
- « Annuler » après un déplacement ne fait rien : M3. « Annuler » interrompu par une panne : BH-317da16481dbc416, task-623.
- Ranger un message déjà traité remplace son auteur : M1.
- Texte de l'auteur masqué avec la citation : essai 2, task-610.
- Écrans, signalés par la revue de task-494 : filtre « Non lus » en mode Conversation (H4), « Marquer comme lu » sur la ligne
  (H5), résultats de recherche (H6).

## Questions, et réponses retenues

Décision humaine du 2026-12-31 : « R1 à R7 validées, propositions retenues ». Q2 précisée : un écart entre le nombre et
l'affichage est un défaut. Q4 : l'écart dû à une horloge fausse du correspondant est `voulu`.

1. **Accusés** : un accusé de lecture ou de distribution compte-t-il dans le nombre de messages, et peut-il garder la ligne en
   gras ou devenir la ligne affichée ? Proposition : non aux trois, puisqu'on ne le voit pas dans l'échange.
2. **Brouillons et Corbeille** : un brouillon de réponse compte-t-il ? Un message supprimé reste-t-il compté et affiché dans
   l'échange ? Proposition : brouillon non ; Corbeille au choix, mais le nombre et l'affichage doivent dire la même chose.
3. **R1 et les logiciels qui ne citent que le parent** : l'échange doit-il quand même tenir sur une ligne ? Proposition : oui.
4. **R5, « plus ancien »** : la date d'envoi fait foi (task-493). Si l'horloge du correspondant est fausse, la question à
   laquelle il répond peut rester à traiter. Garder la date seule, ou suivre aussi le lien de réponse ? Proposition : garder la
   date, et classer cet écart `voulu`.
5. **R4** : validez-vous l'énoncé ? Sans validation, deux échanges mélangés resteraient une « question », pas un défaut.

## Ce que ces règles ne couvrent pas

- Le repli du texte cité et de la signature (essai 2, task-610).
- Les écrans : regroupement après rafraîchissement, filtres, pastille « nouveaux messages ».
- L'état « distribué » ou « lu » sous un message envoyé, et l'auteur réel d'une bulle.
- Un correspondant qui répond à un ancien message pour parler d'un autre patient : même échange, par construction.
- Le journal des actes, et les défauts de cache (Redis du banc sans mémoire).
