# task-653 — Un échec de distribution doit-il garder sa propre ligne en mode Conversation ?

**Étape** : `/develop`, le 2027-01-02. C'est le point de vigilance de la task : « vérifier que l'avis d'échec reste visible sur le message
envoyé, sinon écrire la question avant de le retirer de la ligne ». Vérification faite : **il ne l'est pas assez**.

## La situation

Vous écrivez à un confrère, et l'adresse est fausse. Le serveur renvoie un avis d'échec dans votre boîte de réception.

- **Aujourd'hui**, en mode Conversation, cet avis a sa ligne en gras. Vous la voyez en arrivant.
- **Avec la règle 2 appliquée à la lettre** (« un accusé ne fait pas de ligne à part quand son message d'origine est connu »), cette ligne
  disparaît. Il ne reste que la mention « non distribué » sous votre message envoyé, et elle ne s'affiche **que dans la vue chat**.

Or votre message est seul dans son échange : il s'ouvre dans la vue habituelle, qui ne montre aucun état. Pour voir l'échec, il faudrait
aller dans Envoyés, ouvrir le message, puis choisir « Voir en conversation ». Rien ne vous y invite. Un compte rendu non remis peut donc
passer inaperçu. Dans un échange de plusieurs messages, la ligne reste, mais elle n'est plus en gras.

Sont concernés les avis qui citent le message d'origine dans leurs en-têtes. Ceux qui ne le citent pas gardent leur ligne de toute façon.

## Ce qui complique le choix

À l'arrivée, l'application sait qu'un message est un accusé, mais **pas lequel** : lecture, distribution ou échec. Elle ne le lit qu'à
l'ouverture d'un échange. Garder les seuls échecs visibles demande de le savoir dès la réception.

Sites : `EmailBuildingService.cs` (`IsReport`), `ConversationService.ReadUnreadReportsAsync`, colonne `Mails.ReportKind`. Affichage de l'état :
`mail-conversation` (web) et `conversation-chat.page` (mobile) seulement.

## Ce qui est déjà fait

Accusés et brouillons ne comptent plus, ne mettent plus l'échange en gras et ne sont plus sa ligne. En attendant votre réponse, rien n'est
caché par précaution : un accusé garde sa ligne tant que l'application n'a pas lu qu'il dit « lu » ou « distribué », et un échec la garde toujours.

## Décision attendue

1. **Garder une ligne à part pour les avis de distribution qui peuvent être un échec** (recommandé). Les accusés de **lecture**, eux,
   disparaissent de la liste dès leur arrivée. Coût : noter le type d'accusé à la réception, donc une colonne de plus en base et un champ de
   plus dans `dtos-mss`. Un accusé « distribué » garde aussi sa ligne tant qu'il n'a pas été lu par l'application.
2. **Retirer tous les accusés, échecs compris**, comme la règle 2 l'écrit. Aucun coût de plus, mais le risque ci-dessus est accepté.
3. **Retirer tous les accusés, et signaler l'échec autrement** (par exemple sur la ligne du message envoyé, dans les deux clients). Plus
   complet, mais c'est un écran nouveau : plutôt une US à part, et l'option 1 ou 2 en attendant.

Écrire ici : « Décision humaine du {date} : option N ». Relance : `/pilote --reprendre task-653`, ou `/develop task-653`.
