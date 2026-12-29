# Défauts vus en écrivant les fiches — task-633

Rien n'est corrigé ici (R3). Lecture du code seulement, au 2026-12-29 : à confirmer à l'écran avant d'en faire une task.

Les fiches décrivent le comportement réel. Effet pour le médecin :

1. **Brouillons** (web, mobile) : un brouillon disparaît 7 jours après son dernier enregistrement, sans avertissement. Un message préparé peut être perdu.
2. **Assistant IA** (web) : confirmer « répondre » n'ouvre rien. Les questions de confirmation sont en anglais.
3. **Assistant IA** (mobile) : le destinataire, l'objet et le texte proposés peuvent être perdus ; la réponse s'ouvre sur le premier message choisi, pas forcément sur celui visé ; « Contacter un confrère » n'apparaît jamais.
4. **Journal d'audit** (web) : l'export CSV ne dit pas qui a agi (ni nom, ni RPPS, ni rôle, ni « via l'assistant IA ») ; il ne donne qu'un identifiant technique.
5. **Groupes de contacts** : on ne peut pas écrire à un groupe, alors que le web l'annonce (« pour écrire à plusieurs »). Sur le web, on ne peut pas y ajouter un contact.
6. **Contacts récents** (web, mobile) : la vue « Récents » est toujours vide, et le tri « Dernière utilisation » est sans effet, car la date n'est jamais écrite.
7. **Recherche de contacts** (web) : le champ annonce la spécialité, qui n'est pas cherchée.
8. **Recherche dans le journal** (web) : le champ annonce « erreur », qui n'est pas cherchée.
9. **Contacts** (web) : un enregistrement, un favori ou un import en échec peut ne rien afficher. Le médecin croit la fiche enregistrée.
10. **Signatures et modèles** (web) : sans nom, « Enregistrer » ne fait rien et ne dit rien.
11. **Contacts** : le mobile exige une adresse MSSanté pour enregistrer, le web non.
12. **Import vCard** (web) : un fichier trop gros est dit « invalide ou illisible ».
13. **Recherche** (mobile) : 50 résultats au plus, sans le dire. Un message peut paraître absent.
14. **« Aujourd'hui »** : dernières 24 heures sur le web, depuis minuit sur le mobile.
15. **Recherches récentes** : communes à toutes les personnes de la boîte ; un délégataire voit ce que le titulaire a cherché.
16. **Envois en attente** (web) : « Annuler » est immédiat, sans confirmation.
17. **Envois en attente** (mobile) : une panne de la messagerie est présentée comme une panne d'authentification.
18. **Rédaction** (mobile) : un enregistrement automatique en échec n'est pas signalé ; une adresse mal écrite n'est pas bloquée ; l'opposition venant d'un professionnel n'est qu'un bandeau.
19. **Rédaction** (mobile) : un message envoyé depuis un brouillon ne porte pas le nom affiché à l'envoi.
20. **Messages en anglais** : plusieurs refus du serveur (règles d'envoi, modèles par défaut).
21. **Réglages** (web) : « Densité d'affichage », « Son des notifications » et « Filtre de la boîte de réception » s'enregistrent sans rien changer sur le web (connu à la rédaction de la task).

Ajoutés par la relecture indépendante :

22. **Traçabilité** (web, mobile) : ouvrir un message déjà lu ne laisse aucune trace. Le journal ne dit pas tous ceux qui ont lu (à rapprocher de la règle 14 de `CLAUDE.md`).
23. **Accès suspendu** (mobile) : « Se connecter avec Pro Santé Connect » mène à un écran d'échec d'authentification. Sur le web, un écran intermédiaire dit à tort qu'aucune messagerie n'est rattachée.
24. **Rédaction** (web) : passer à une autre page de l'application perd le texte non enregistré, sans question. La corbeille de la liste supprime un brouillon sans confirmation.
25. **Rédaction** (mobile) : la croix perd destinataires, objet et pièces jointes si aucun texte n'est écrit.
26. **Photos** : la position géographique reste dans une photo jointe par « Choisir un fichier » (mobile) ou « Joindre » (web).
27. **Assistant IA** : le texte du message n'est pas transmis à l'assistant quand un document médical est présent. Une réponse peut omettre ce que le confrère a écrit.
28. **Modèles** (web) : une variable de patient sans patient laisse un blanc, sans avertissement.
29. **Import de contacts** : une adresse partagée fusionne deux personnes (vCard), ou transforme une fiche de cabinet en praticien (annuaire, mobile). L'export vCard contient l'INS des patients, dans leur adresse.
30. **Conversation** : avec plusieurs destinataires, « distribué » et « lu » valent dès qu'un seul a répondu. Une réponse en échec disparaît en quittant la conversation.
31. **Annuler et remplacer** (web) : si la préparation échoue, une simple réponse s'ouvre sans le dire.
32. **Identité du patient** (web, mobile) : si la vérification ne répond pas, l'envoi continue sans prévenir ; le blocage « INS non qualifiée » ne contrôle que la forme du numéro.
33. **Contacts** (mobile) : la recherche ignore le RPPS. **Recherche** (mobile) : une recherche partielle n'est pas signalée.
34. **Images placées dans le texte** d'un message : aucun code trouvé pour les afficher. Lu dans le code, à confirmer à l'écran.
35. **Import Weda** : dans un message reconnu comme biologie, aucun autre document ne peut être importé.
36. **Réponse à un patient en conversation** (web, mobile) : aucun contrôle du numéro ni de l'identité, contrairement à la rédaction. Seule l'opposition vers Mon Espace Santé est vérifiée, par le serveur. Risque d'envoi à la mauvaise personne.
37. **Conversation** (web) : ouvrir « Vue email », « Lire le message complet » ou un document efface la réponse en cours d'écriture, sans prévenir.
38. **Conversation** : quand le message cité n'est pas disponible, le web affiche seulement « Erreur lors de l'envoi du message ». Sur les deux applications, « Réessayer » ignore la case décochée depuis : la réponse échoue encore.
