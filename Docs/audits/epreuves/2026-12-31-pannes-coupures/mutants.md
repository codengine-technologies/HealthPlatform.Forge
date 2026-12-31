# Mutants non tués — campagne `2026-12-31-pannes-coupures`

api-mail `e81b534d`. Données : `mutation.json`. Rapport : `rapport.md`.

72 mutants ne sont pas tués : 68 survivants et 4 sans couverture. Les tests joints au rapport en tuent 10 (8 vus rouges, 2 par lecture). Selon moi, 27 méritent un test et 45 non.

« Survivant » veut dire « non vu par les tests unitaires d'application » : Stryker ne joue ni l'intégration ni les tests d'api. Sauf mention contraire, je n'ai pas vérifié si ces suites voient le mutant.

## 1. Score et cible

Stryker 5.2.0, 1 440 s (24 min).

| Tués | Survivants | Sans couverture | Délai dépassé | Score |
|---|---|---|---|---|
| 238 | 68 | 4 | 0 | 76,8 % (238 / 310) |

Hors score : 100 mutants qui ne compilent pas, et les mutants ignorés (hors plages visées ou filtrés, journalisation comprise).

| Fichier (src/Application/…) | Lignes visées | Tués | Survivants | Sans couverture | Score |
|---|---|---|---|---|---|
| Errors/DatabaseAvailability.cs | 36-53 | 6 | 0 | 0 | 100 % |
| Session/MailServerOutage.cs | 20-63 | 2 | 0 | 0 | 100 % |
| Services/Implementation/FlagPropagationService.cs | 89-160, 210-263 | 15 | 1 | 0 | 93,8 % |
| Services/Implementation/PendingActionService.cs | 68-155 | 25 | 3 | 0 | 89,3 % |
| Services/Implementation/MdnService.cs | 58-122 | 19 | 3 | 0 | 86,4 % |
| Helpers/ImapMoveHelper.cs | 66-98 | 6 | 1 | 0 | 85,7 % |
| Services/Implementation/ImapFolderService.cs | 354-590, 618-745 | 94 | 28 | 1 | 76,4 % |
| Services/Implementation/ImapService.cs | 3877-4110 | 54 | 18 | 3 | 72,0 % |
| Services/Implementation/SmtpService.cs | 131-198 | 5 | 4 | 0 | 55,6 % |
| Services/Implementation/SentArchiveService.cs | 48-101 | 12 | 10 | 0 | 54,5 % |

## 2. Les 72 mutants, groupés par méthode

La liste dépasse cinquante lignes, elle est donc groupée. Un numéro de ligne répété (×2, ×3) porte plusieurs mutants. « Tués » compte ceux que les tests joints (PannesTestsVerts.cs.txt) tuent désormais.

| Méthode | Mutants | Lignes | Tués |
|---|---|---|---|
| ImapMoveHelper.MoveOrCopyFallbackAsync (un message) | 1 | 90 | 0 |
| FlagPropagationService, mise en file de la propagation | 1 | 143 | 0 |
| ImapFolderService.CreateFolderAsync | 6 | 357 (sans couverture), 361, 362, 365, 401, 405 | 0 |
| ImapFolderService.RenameFolderAsync | 6 | 437, 438, 441, 481, 482, 485 | 0 |
| ImapFolderService.DeleteFolderAsync | 10 | 516, 517, 520, 544, 555 ×2, 562, 565, 573, 579 | 1 (562) |
| ImapFolderService.MoveEmailAsync | 5 | 620, 621, 624, 636, 709 | 0 |
| ImapFolderService.ConfirmedMove | 2 | 724, 725 | 0 |
| ImapService.DeleteEmailAsync | 2 | 3880, 3888 | 1 (3888) |
| ImapService.DeletePermanentlyAsync | 5 | 3955, 3968 ×3, 3972 | 0 |
| ImapService.MoveToTrashAsync | 10 | 4012, 4027, 4028 ×3, 4041, 4042, 4049, 4055 ×2 (dont 1 sans couverture) | 5 (4027, 4028 un sur trois, 4041, 4042, 4049) |
| ImapService.BuildDeleteServerRequest | 3 | 4093 (sans couverture), 4096, 4098 | 0 |
| ImapService.BuildDeleteServerResponse | 1 | 4110 (sans couverture) | 0 |
| MdnService.SendReadReceiptAsync | 3 | 93, 107, 117 | 0 |
| PendingActionService.CancelOppositeNeverSentAsync | 3 | 148 ×3 | 0 |
| SentArchiveService.ArchiveCoreAsync | 10 | 60, 71 ×2, 79 ×3, 83, 89, 95 ×2 | 3 (89 ; 79 deux sur trois, par lecture) |
| SmtpService.SendMailAsync | 4 | 154 ×3, 192 | 0 |

### Les vingt plus intéressants

« oui » : le test a été vu rouge sur ce défaut pendant la campagne. « non vérifié, oui par lecture » : ce mutant n'a pas été rejoué contre le test. « non » : par lecture, aucun test joint ne l'affirme.

| # | Fichier:ligne | Méthode | Ce qui a été changé | Tué par un test joint |
|---|---|---|---|---|
| 1 | ImapService.cs:3888 | DeleteEmailAsync | l'échec de connexion n'est plus rendu, la suppression continue | oui (S1) |
| 2 | ImapService.cs:4027 | MoveToTrashAsync | message déjà parti : l'arbre des dossiers n'est plus oublié | oui (S7) |
| 3 | ImapService.cs:4028 | MoveToTrashAsync | fermeture qui efface tous les messages marqués | oui (S2), et déjà par un test d'architecture d'api.tests |
| 4 | ImapService.cs:4041 | MoveToTrashAsync | la liste du dossier de départ n'est plus oubliée | oui (S3, posé avec 4042), et déjà par un test d'api.tests |
| 5 | ImapService.cs:4042 | MoveToTrashAsync | la liste de la corbeille n'est plus oubliée | oui (S3, posé avec 4041) ; seul : non vérifié, oui par lecture |
| 6 | ImapService.cs:4049 | MoveToTrashAsync | mise à la corbeille réussie tracée en échec | oui (S6) |
| 7 | ImapFolderService.cs:562 | DeleteFolderAsync | l'arbre des dossiers n'est plus oublié | oui (S4) |
| 8 | SentArchiveService.cs:89 | ArchiveCoreAsync | plus d'attente entre les essais de copie | oui (S5) |
| 9 | SentArchiveService.cs:79 | ArchiveCoreAsync | « essai < maximum » devient « essai > maximum » : jamais d'attente | non vérifié, oui par lecture (S5) |
| 10 | SentArchiveService.cs:79 | ArchiveCoreAsync | condition inversée : attente après le dernier essai seulement | non vérifié, oui par lecture (S5) |
| 11 | SentArchiveService.cs:83 | ArchiveCoreAsync | Min devient Max : 10 s d'attente dès le premier échec, au lieu de 2 s | non |
| 12 | SentArchiveService.cs:95 | ArchiveCoreAsync | l'abandon de la copie n'est plus compté (second mutant : compté sous un nom vide) | non |
| 13 | SentArchiveService.cs:71 | ArchiveCoreAsync | une copie réussie du premier coup est comptée « retried » (second mutant : nom vide) | non |
| 14 | SmtpService.cs:154 | SendMailAsync | envoi en échec : la trace perd ses destinataires | non |
| 15 | ImapService.cs:4055 | MoveToTrashAsync | la trace de mise à la corbeille perd les destinataires | non |
| 16 | ImapService.cs:4096 | BuildDeleteServerRequest | la trace dit toujours « copie de repli », même après un MOVE | non |
| 17 | ImapService.cs:4098 | BuildDeleteServerRequest | la commande envoyée au serveur est vide dans la trace | non |
| 18 | ImapFolderService.cs:709 | MoveEmailAsync | déplacement en échec : la trace ne dit plus d'où vers où | non |
| 19 | ImapFolderService.cs:725 | ConfirmedMove | la liste des messages déplacés, rendue par un serveur qui n'annonce pas UIDPLUS, est ignorée : tout est compté déplacé | non |
| 20 | ImapFolderService.cs:357 | CreateFolderAsync | un nom de dossier invalide n'est plus refusé (sans couverture) | non |

## 3. Mon tri

### Méritent un test : 27

- **8 déjà couverts par les tests joints** : n° 1 à 8. Pour 4028, 4041 et 4042, un test existant d'api.tests voit déjà le défaut (4041 et 4042 posés ensemble).
- **SentArchiveService:79 (×3) et 83** : renforcer S5 avec deux délais différents et une borne haute. Le troisième mutant de 79 attend une fois de trop après le dernier essai.
- **SentArchiveService:95 (×2) et 71 (×2)** : ce compteur est, avec le journal technique, le seul signe d'une copie manquante dans « Envoyés » (constat E15).
- **SmtpService:154 (×3)** : le journal des actes doit garder les destinataires d'un envoi en échec. Le troisième mutant fait échouer l'écriture de la trace quand la liste est absente.
- **ImapService:4055 (×2), 4096 et 4098** : même journal, pour la mise à la corbeille. Un seul test, S6 étendu, suffit.
- **ImapFolderService:709** : même raison, pour un déplacement en échec.
- **ImapFolderService:725** : un message non déplacé serait annoncé déplacé. Cas rare.
- **ImapFolderService:724** : sans liste du serveur, la réponse contiendrait « rien » au lieu d'une liste vide. Intérêt faible, test très court.
- **ImapFolderService:357** : seul refus d'un nom avec caractère de contrôle ou « / ». Le contrôle en entrée ne vérifie que la présence et la longueur.

Priorité, hors tests déjà écrits : 95, puis les traces (154, 4055, 4096, 4098, 709), puis 357.

### Équivalents ou sans intérêt : 45

| Mutants | Nombre | Raison |
|---|---|---|
| ImapFolderService:361, 362, 437, 438, 516, 517, 620, 621 | 8 | télémétrie : nom d'activité, adresse de l'utilisateur |
| ImapFolderService:365, 441, 520, 624 ; ImapService:3880 ; FlagPropagationService:143 | 6 | libellé de diagnostic d'un verrou ou d'une tâche de fond |
| PendingActionService:148 (×3) | 3 | la condition ne commande qu'une ligne de journal ; l'annulation est faite avant |
| MdnService:107 ; SentArchiveService:60 ; SmtpService:192 | 3 | arrêt d'un chronomètre, écart de durée négligeable |
| MdnService:117 | 1 | texte fixe de la trace ; le succès est porté par un autre champ |
| MdnService:93 | 1 | First devient FirstOrDefault : équivalent, l'expéditeur existe toujours |
| ImapMoveHelper:90 ; ImapService:3955 | 2 | mode silencieux du marquage : le serveur répond plus, l'effet est le même |
| ImapService:3968 (×2) et 4028 (×2), fermeture supprimée ou condition inversée | 4 | la vérification qui suit referme le dossier : même résultat |
| ImapService:3972 | 1 | vérification qui ne fait qu'écrire au journal |
| ImapService:3968 et ImapFolderService:555, fermeture avec effacement | 2 | grave pour 3968, mais le test d'architecture d'api.tests interdit cette écriture partout (par lecture, non rejoué) |
| ImapFolderService:544, 636 ; ImapService:4012, ouverture du dossier supprimée | 3 | un vrai serveur refuse la suite ; l'intégration devrait le voir (non vérifié) |
| ImapFolderService:555, fermeture supprimée avant la suppression du dossier | 1 | dépend du serveur ; un test unitaire simulé ne prouverait rien |
| ImapFolderService:565, 573, 579 | 3 | valeur rendue que les deux écrans ignorent ; 565 est aussi lue par un test d'intégration |
| ImapFolderService:401, 405, 481, 482, 485 | 5 | champs de la réponse ; les deux écrans relisent toute la liste ensuite. 405 est aussi écrit en base, à regarder si un écart de rattachement apparaît |
| ImapService:4093, 4110 (sans couverture) | 2 | code mort : les deux appels passent toujours « false ». À retirer plutôt qu'à tester |
