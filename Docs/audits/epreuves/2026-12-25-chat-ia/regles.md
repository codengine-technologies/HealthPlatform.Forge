# Règles : assistant IA sur une sélection de messages (campagne 2026-12-25-chat-ia)

Révision d'api-mail : `451113a3`. Périmètre : du choix d'un ou de plusieurs messages jusqu'à la réponse et aux actions
proposées. Portes : créer une conversation, poser une question, relire, lister, fermer (`AiChatController`).

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Chaque message sélectionné est lu par l'assistant, sinon le médecin est prévenu, dès le résumé d'ouverture | task-474, règle 6 (messages coupés dans une réponse) ; étendue au résumé d'ouverture et au message introuvable | proposée |
| R2 | D'un message lu, rien n'est écarté sans que le médecin le sache : ni le texte du message, ni un document, ni la conclusion d'une biologie | lecture du code | proposée |
| R3 | Chaque information transmise à l'assistant reste attachée à son message et à son patient, avec sa valeur, son unité et son signalement d'anomalie | consigne « citer l'email source » de `AiConversationService` ; task-467 pour l'anomalie | proposée |
| R4 | Chaque action préparée par l'assistant parvient au médecin, même quand il en demande plusieurs à la fois | lecture du code | proposée |
| R5 | Une réponse proposée par l'assistant ne vise qu'un message de la sélection | description de `reply_to_email` : « an email from the context » | proposée |
| R6 | Chaque question et chaque réponse affichées sont gardées une seule fois, dans l'ordre, y compris avec deux onglets ou après une réponse interrompue | task-343, règle 2 (deux onglets) ; étendue à la réponse interrompue | proposée |
| R7 | Sur une boîte partagée, chacun ne voit, ne poursuit et ne ferme que ses propres conversations | task-343 : « jamais partagés entre praticiens », écrite avant les boîtes partagées | proposée |

## Générateur

Valeurs et gestes, dans `mss.mail.application.tests`, sans Docker : le vrai `AiConversationService` et le vrai
`AiConversationStateManager`, un modèle simulé qui enregistre ce qu'il reçoit et déclenche les actions, des messages
fabriqués (1 à 50, courts ou longs, avec ou sans document, biologie, pièce jointe, message absent de la base).

## Ce que les règles ne couvrent pas

- La justesse de ce que le modèle écrit : il est simulé. On éprouve ce qu'il reçoit et ce que le médecin récupère.
- Les écrans, le quota du fournisseur d'IA, et Redis (stockage en mémoire, même contrat).
- La vue par étiquette (`TAG/…`) : les deux clients envoient le dossier réel du message, cette porte semble théorique.
