# Périmètre `envoi-brouillons` — l'envoi d'un courrier et ses brouillons (api-mail)

**Dépôts**: api-mail

Première campagne (task-577, décision humaine du 2026-12-20) : là où un défaut coûte le plus au médecin. Un courrier
médical qui part deux fois, qui ne part pas alors que l'écran dit le contraire, ou qui part sans sa pièce jointe, engage
sa responsabilité.

## Ce qui est dans le périmètre

Dans `Api/Mail`, au commit audité :

- **Routes** :
  - `api/v1/mail/drafts` : enregistrer, relire, supprimer et envoyer un brouillon (`DraftController`) ;
  - `api/v1/Mail/sendmail` : l'envoi direct (`MailController`) ;
  - `api/v1/Mail/folders/{dossier}/emails/{id}/cancel-and-replace-draft` : annuler et remplacer ;
  - `api/v1/Mail/pending-emails/{id}/send` : la confirmation d'un envoi en attente ;
  - `api/v1/Mail/folders/{dossier}/emails/{id}/sendreadreceipt` : l'accusé de lecture.
- **Services** : `DraftService`, `DraftCacheRepository`, `SmtpService`, `SmtpConnectionFactory`, `OutgoingMailService`,
  `PendingActionService`, `SentArchiveService`, `SentArchiveDispatcher`, `MdnService`, `SendConfirmationGate`,
  `MailSendRules`, et ce qu'ils appellent pour choisir la boîte et tracer
  l'auteur (règle 14).
- **Tests existants** qui couvrent ces routes et services, sous `tests/` : à lire pour savoir ce qui est déjà affirmé.

## Questions de fiabilité

1. **Une seule fois** : un envoi peut-il partir deux fois (double appel, rejeu, reprise après une panne SMTP ou après
   l'archivage dans « Envoyés ») ? Un envoi peut-il être dit réussi alors qu'il n'est pas parti, ou l'inverse ?
2. **Rien de perdu** : un brouillon, son contenu ou ses pièces jointes peuvent-ils être perdus entre le cache et la base,
   lors d'un enregistrement concurrent, d'une annulation ou d'un remplacement ?
3. **La bonne cible** : l'envoi part-il toujours de la boîte choisie, vers les destinataires saisis, avec les pièces
   jointes du brouillon envoyé (pas celles d'un autre) ?
4. **Règle 14** : chaque envoi, enregistrement ou suppression de brouillon passe-t-il par le verdict de l'opérateur, et
   est-il tracé au nom de la personne qui l'a fait, y compris dans une boîte partagée ?
5. **Règle 12** : chaque échec (SMTP refusé, connexion refusée, destinataire invalide, pièce trop lourde) sort-il en
   `ProblemDetails` typé, sans détail technique ni donnée de santé ?
6. **Bornes** : taille et nombre des pièces jointes, nombre de destinataires, longueur des champs, retours à la ligne dans un
   champ qui devient un en-tête.

## Hors périmètre

La réception, la synchronisation IMAP, la recherche, l'IA, les clients (mobile, Angular) et le banc de charge. Un
défaut vu en passant hors du périmètre se note en une ligne dans « Zones examinées », sans finding.
