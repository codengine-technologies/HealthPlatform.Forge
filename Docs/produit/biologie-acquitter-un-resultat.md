---
titre: Acquitter un résultat de biologie
resume: Acquitter un compte rendu de biologie signalé par le laboratoire, le résoudre, retrouver ceux qui restent (« Bio à acquitter »), comprendre le retard, les notes et les messages d'erreur.
applications: [web, mobile]
liees: [reglages]
scenarios: {E2E-BIO-001: 5, E2E-BIO-002: 2, E2E-BIO-003: 3, E2E-BIO-004: 1, E2E-BIO-007: 3, E2E-BIO-008: 2, E2E-BIO-009: 1, E2E-RING-002: 2, E2E-TRIAGE-002: 2, E2E-TRIAGE-006: 1, E2E-FOLDER-006: 1, E2E-FOLDER-009: 1, E2E-DETAIL-004: 4, E2E-DETAIL-008: 1, E2E-PATIENT-004: 2}
---

# Acquitter un résultat de biologie

## À quoi sert l'acquittement ?

Quand le laboratoire signale une valeur anormale, la messagerie demande d'acquitter le compte rendu : dire que vous l'avez vu, ce que vous en avez fait, puis que le sujet est clos. Tant qu'il n'est pas résolu, il reste dans « Bio à acquitter ».

## Comment acquitter un compte rendu ?

1. Ouvrez le message. Dans la liste, il porte un badge ⚠.
2. Allez au bloc « Traitement ». Sur le web, il est à droite du message. Sur le mobile, il est sous l'objet et le patient.
3. Choisissez une action.
4. Ajoutez une note clinique si vous le souhaitez (500 caractères au plus), puis choisissez « Confirmer ».

Les actions possibles :

- « Pris connaissance » : vous avez vu le résultat.
- « Rappel patient » : vous rappelez le patient.
- « Convocation » : vous convoquez le patient.
- « Adressage confrère » : vous adressez le patient à un confrère.
- « Marquer comme résolu » : il n'y a plus rien à faire.

Ces actions notent votre décision. Elles n'appellent pas le patient et n'envoient aucun message.

Les étapes ne sont pas obligatoires : vous pouvez choisir directement « Marquer comme résolu ».

## Quand un compte rendu quitte-t-il « Bio à acquitter » ?

Seulement après « Marquer comme résolu ». Les quatre autres actions le laissent en attente.

## Quels comptes rendus faut-il acquitter ?

Ceux dont au moins une valeur est signalée par le laboratoire, dans un message arrivé depuis la date de début du suivi de la boîte.

- Une valeur hors des bornes, mais non signalée par le laboratoire, n'est pas à acquitter.
- Une valeur est critique seulement si le laboratoire l'indique. L'écart avec les bornes ne compte pas.
- Un compte rendu plus ancien que le début du suivi ne réclame rien, mais peut être acquitté.

## Pourquoi n'y a-t-il pas de bouton pour acquitter ?

Le laboratoire n'a signalé aucune valeur dans ce compte rendu : il n'y a rien à acquitter. Sur le web, les boutons disparaissent aussi quand le compte rendu est résolu.

## Où retrouver les résultats qui restent à acquitter ?

- Sur le tableau de bord (« Accueil » sur le mobile), la tuile de biologie donne le nombre de comptes rendus en attente et en retard.
- Dans un dossier, le filtre « Bio à acquitter » montre tous les messages concernés du dossier. Sur le web, il est dans le menu « ⋯ », au bout des filtres. Sur le mobile, il est au-dessus de la liste ; il est masqué quand le filtre « À traiter » est actif.

Sur le web, la tuile et le filtre n'apparaissent pas s'il n'y a rien à acquitter.

## Peut-on annuler ou modifier un acquittement ?

Non. Un acquittement ne s'efface pas et ne se modifie pas. Sa note non plus.

Tant que le compte rendu n'est pas résolu, vous pouvez choisir une autre action : la dernière compte, les précédentes restent dans l'historique.

Après « Marquer comme résolu » :

- sur le web, il n'y a plus d'action possible ;
- sur le mobile, les boutons restent : une nouvelle action remet le compte rendu dans « Bio à acquitter ».

## Et si le message contient plusieurs comptes rendus ?

Chaque compte rendu s'acquitte séparément. Quand le dernier est résolu, le message est aussi marqué comme traité.

## Quelle différence entre « traité » et « acquitté » ?

« Traité » concerne le message, « acquitté » concerne le compte rendu de biologie. Un message ne peut pas être marqué comme traité tant qu'un compte rendu reste à acquitter.

Les traitements groupés, comme « Tout marquer comme traité » ou « Traiter les résultats sans anomalie », n'acquittent jamais rien. Il n'est pas possible d'acquitter plusieurs comptes rendus en une fois.

## Qui peut acquitter ?

Toute personne qui a accès à la boîte. L'acquittement porte le nom de la personne qui l'a fait, et il est inscrit au journal d'audit. Les autres personnes de la boîte le voient.

## Où relire une note clinique ?

- Sur le web, la note de la dernière action s'affiche sous cette action, dans « Traitement ».
- Sur le mobile, la note est enregistrée, mais elle ne s'affiche pas.

## Quand un compte rendu est-il en retard ?

Par défaut, au bout de 72 heures avec une valeur critique, et de 7 jours sinon. Ces seuils se changent dans « Paramètres », « Seuils d'ancienneté ».

## Que faire si l'acquittement échoue ?

Rien n'a été enregistré.

- Sur le web, le message « L'acquittement … n'a pas été enregistré » s'affiche. Choisissez « Réessayer » : la note est gardée.
- Sur le mobile, le message « L'acquittement n'a pas pu être enregistré. » s'affiche. Refaites l'action et ressaisissez la note.

Sans connexion, l'acquittement n'est pas mis en attente : refaites-le une fois la connexion revenue.

## Que veut dire « Bio à acquitter : indisponible » ?

Le nombre de résultats en attente n'a pas pu être lu. Il peut en rester. Choisissez « Réessayer ».

## Que veut dire « Ce compte rendu de biologie reste à acquitter. » ?

Vous avez voulu marquer comme traité un message dont un compte rendu n'est pas résolu. Résolvez d'abord ce compte rendu.
