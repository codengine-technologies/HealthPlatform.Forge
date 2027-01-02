# Règles : pièces jointes et lecture MIME (campagne 2026-12-31-pieces-jointes-mime)

Révision d'api-mail : `e81b534d`. Statut : `écrite` (déjà énoncée, source citée), `validée` (confirmée par l'humain),
`proposée` (déduite ou étendue par Claude). **R1 à R7 validées par l'humain le 2026-12-31**, propositions retenues.

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Chaque fichier reçu avec un message est listé dans ses pièces jointes, avec son nom ; un fichier sans nom est listé quand même, avec un nom de remplacement ; un fichier placé dans le corps du message n'est jamais caché sans signal | `MedicalSourceParts.VisibleAttachments` : sans l'ajout du HPRIM intégré au corps, il « disparaîtrait du message, ni corps ni pièce jointe » ; fiche d'aide « erreurs-et-securite » pour l'image placée dans le texte (« cherchez-la dans les pièces jointes ») ; étendue à tout fichier par Claude | validée |
| R2 | Toute pièce listée s'ouvre et se télécharge, et donne exactement le fichier envoyé : jamais une erreur, jamais le contenu d'une autre pièce, même quand deux pièces portent le même nom | task-342 (AUD-41), DOD : « deux pièces homonymes → téléchargeables séparément » ; étendue à tous les noms et à tous les types par Claude | validée |
| R3 | « Tout télécharger » contient toutes les pièces listées, chacune une fois, avec son contenu ; s'il en manque une, le médecin en est averti | task-083 : « contenant toutes les pièces jointes du mail » ; l'avertissement est ajouté par Claude (la fiche d'aide dit aujourd'hui « elle manque dans le ZIP sans avertissement ») | validée |
| R4 | Un message transféré part avec toutes ses pièces, à l'identique, ou ne part pas et dit pourquoi | commentaire d'`OutgoingMailService` : une pièce illisible « refuse l'envoi : elle n'est jamais écartée en silence » ; task-579 ; fiche d'aide « message-lire » | validée |
| R5 | L'export EML rend le message d'origine avec toutes ses pièces à l'identique, et l'export PDF cite chaque pièce listée | fiche d'aide « message-imprimer-exporter » : « le message d'origine complet, avec ses pièces jointes » ; « Le PDF donne seulement leur nom » | validée |
| R6 | Un contenu venu d'un message ne s'exécute jamais et ne charge rien d'internet sans le geste du médecin, même si le type du fichier est mal déclaré | task-470, Objective | validée |
| R7 | Ouvrir, télécharger ou relire un message ne change pas sa liste de pièces : mêmes noms, même nombre, dans la liste, le message et la conversation ; la taille affichée est proche de la taille réelle | déduite ; fiche d'aide « pieces-jointes » pour la taille (« approximative ») | validée |

## Portes d'entrée

Carte faite avec Serena et `git grep` : graphify est absent de la VM. Contrôleur `MailController`, sauf mention.

| Porte | Route (sous `api/v1/mail`) | Chemin dans le code |
|---|---|---|
| Lister, à la réception | synchronisation et ouverture d'un message | `EmailBuildingService` (deux constructions) → `MedicalSourceParts.VisibleAttachments` → `EmailAddressHelper.ExtractAttachments` → `MailRepository` |
| Lister, à la relecture | liste, message, étiquette, conversation, fiche patient | `MailRepository`, `ConversationRepository`, `PatientRepository` : trois lectures de la même table |
| Ouvrir ou télécharger une pièce | `GET …/download/attachment/{nom}?occurrence=` | `ImapService.GetAttachmentStreamAsync` : base d'abord, sinon serveur de messagerie, puis écriture en base |
| Ouvrir le PDF d'un document médical | `GET …/attachments/{id}/download` | `MailRepository.GetAttachmentByIdAsync` |
| Tout télécharger | `GET …/attachments/download/zip` | noms par `ServiceImplementation.GetAttachmentFileNamesAsync`, puis une lecture par pièce |
| Transférer | `sendmail`, brouillon, conversation, annuler et remplacer, envoi mis de côté | `OutgoingMailService.ResolvePartsByReferenceAsync` → `GetAttachmentStreamAsync` |
| Exporter et imprimer | `GET api/v1/mail-export/folders/{f}/emails/{uid}/export/eml`, `…/export/pdf`, `…/print` (`MailExportController`) | `MailExportService` |
| Lire le corps | ouverture d'un message | `HtmlBodySanitizer.Sanitize`, puis le blocage des contenus distants dans chaque client |

Qui écrit la même donnée (`MailAttachments`) : l'enregistrement à la réception, l'ajout des documents médicaux après
analyse, et la mise en base au premier téléchargement (`UpdateAttachmentAsync`, qui ajoute une ligne si le nom relu ne
correspond à aucune).

## Pistes lues dans le code, non exécutées

Ce ne sont pas des défauts : le tir dira si elles tiennent. Elles orientent le générateur.

- **Fichier sans la mention « pièce jointe »** (`inline` ou mention absente) : seul le `.hpm` est rattrapé. Un PDF ou une
  photo envoyés ainsi ne seraient pas listés (R1). La sélection de MailKit 4.18.1 a été vérifiée à part, sur des structures
  fabriquées : ces parties ne sont pas dans ses « Attachments ».
- **Message joint à un message** (`message/rfc822`) : listé s'il est marqué pièce jointe, mais le téléchargement n'accepte
  qu'un `MimePart`, ce que n'est pas un message joint (R2, R3, R4). Deux tests existants fixent cette erreur
  (`…WhenDownloadedEntityIsNotAMimePart_ReturnsError`).
- **Pièce sans nom** : listée avec un nom vide, sans adresse de téléchargement possible, et retirée du ZIP et du PDF par le
  filtre des noms vides ; le transfert la refuse, avec un motif (R1, R2, R3, R5).
- **ZIP** : une pièce illisible est sautée, avec une ligne de journal seulement (`MailController.cs`, « Skipped attachment »).
  Déjà connu : task-606, S5, laissé hors périmètre.
- **Nom qui contient `%20` ou un autre code `%XX`** : décodé deux fois au téléchargement seul (R2).
- **Pièce de même nom qu'un document médical extrait** : le rang d'une homonyme compte toutes les lignes en base, alors que
  des listes n'en montrent qu'une partie, et sans ordre demandé à la base (R2, R7).
- **Taille** : calculée sur l'encodage ; juste à quelques pour cent en base64, surestimée en « quoted-printable » (R7).

## Générateur

« Fichiers » : un message valide au contenu connu (une à cinq pièces aux octets tirés au hasard), puis un défaut plausible
nommé, deux au plus. L'attendu vient du message fabriqué.

- **R1 à R5 et R7** : projet `mss.mail.integration.tests`, et non `mss.mail.application.tests` comme le prévoit le playbook
  pour le MIME. La liste dépend de la structure que rend le serveur de messagerie : on dépose le message sur le vrai
  Dovecot du banc, puis on passe par l'API HTTP et le vrai PostgreSQL. Moins de cas par seconde, mais la vraie porte.
- **R6** : `mss.mail.application.tests` pour l'assainisseur et le type servi, plus un échantillon par l'API.

Formes plausibles tirées : fichier `inline` ou sans mention ; image citée dans le texte (`cid:`) ; message joint ; pièce
sans nom ; nom donné seulement par le type ; nom accentué, encodé de plusieurs façons, long ou coupé en morceaux ; noms en
double, à la casse près ou identiques à celui d'un document médical ; nom avec `%`, `/`, `#`, `+` ou des guillemets ; PDF
déclaré `application/octet-stream`, page HTML déclarée PDF ; pièce vide ; pièces dans des parties imbriquées ; message
signé ; encodages base64, « quoted-printable », 7 bits et 8 bits ; pièce au-dessus de la taille gardée en base.

## Formes théoriques

Tirées à part ou pas du tout, jamais présentées comme un défaut courant :

- taille déclarée fausse par l'expéditeur : elle peut arriver, mais le code l'ignore depuis task-470 ;
- nom fait de caractères de contrôle ou de `../` : message malveillant seulement ; le ZIP le nettoie (task-342) ;
- parties imbriquées sur des dizaines de niveaux, encodage de transfert inconnu, séparateur MIME absent ou coupé ;
- pièce annoncée par le serveur sans aucun contenu ;
- fichier `winmail.dat` d'Outlook et fichier « uuencode » dans le texte : `rare` plutôt que théorique, fréquence inconnue
  sur MSSanté. Le premier serait listé tel quel, sans son contenu.

Aucune fréquence n'a été comptée sur de vrais messages.

## Ce que ces règles ne couvrent pas

- L'analyse des documents médicaux (CDA, HPRIM) contenus dans les pièces, et leur rattachement au patient.
- Le texte perdu d'un message placé dans un formulaire (F4 de l'essai du 2026-12-24) et les plantages sur HTML, HPRIM et
  CDA abîmés : déjà connus.
- Les pannes et coupures de la messagerie : task-600 et task-606. L'épreuve ne coupe pas la session.
- L'ajout de pièces à la rédaction : épreuve « rédaction ». Les fils : épreuve « fils de conversation ».
- Les écrans, dont l'aperçu et le bouton « Afficher les images » : le blocage est fait par chaque client. R6 s'arrête à ce
  que le serveur rend.
- Le journal des actes et la détection de virus.

## Décisions de l'humain (2026-12-31)

1. **R1, images du texte** : tout fichier est listé, sauf une image citée dans le texte **et** affichée.
2. **R1 et R2, message joint** : il se télécharge comme un fichier `.eml`, d'un seul bloc.
3. **R3** : un ZIP refusé ou livré avec un avertissement tient la règle ; un ZIP incomplet livré sans avertissement est un
   défaut.
4. **R7** : l'écart de taille acceptable est de 5 %, ou 1 Ko pour les petits fichiers.
