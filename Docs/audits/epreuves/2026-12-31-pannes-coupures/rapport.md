# Épreuve « pannes et coupures de la messagerie ou de la base pendant un geste »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain, sur la vraie API, une vraie base PostgreSQL,
Dovecot pour la lecture et GreenMail pour l'envoi. Tir final : trois graines de 8 minutes, 1 484 cas. Aucun correctif, aucune
task rédigée : l'humain choisit.

## Résultat des règles

Aucune règle ne tient en entier. La dernière colonne montre que l'épreuve voit aussi casser la partie qui tient.

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Une action annoncée réussie a eu lieu, ou reste en attente et arrive au retour | 950 | 22 | E9, E10, E15 | action en attente effacée malgré l'échec |
| R2 | Une coupure se lit comme une panne passagère, avec la bonne cause | 1 005 | 749 | E1, E2, E3, E4 | session coupée non reconnue comme une panne |
| R3 | Une coupure ne fait jamais dire « introuvable » | 1 951 | 29 | E5, E6 | toute panne dite « introuvable » |
| R4 | Au retour, rien n'est perdu ni fait deux fois | 1 104 | 15 | E11, E14, E16 | envoi incertain annoncé « rien n'est parti » : remis deux fois |
| R5 | Après le retour, l'application et le serveur disent la même chose | 1 914 | 18 | E9, E10 | messages disparus du serveur gardés dans l'application |
| R6 | Une liste incomplète le dit, et se complète ensuite | 1 621 | 25 | E12, E13 | dossier rendu vide pendant une panne |
| R7 | Un geste qui a eu lieu n'est jamais annoncé raté | 743 | 129 | E5, E7, E8, E14 | même défaut que R4 : envoi parti, annoncé raté |

Le nombre d'écarts mesure le générateur, pas la vie réelle. Sur les 22 écarts de R1, 11 relèvent de la seule question E15 ; sur
les 15 de R4, 3 relèvent de la question E16.

**Ce qui tient dans ces règles** :
- aucun message perdu, ni au rangement, ni à la corbeille, ni à l'envoi (R4) ;
- aucun envoi ordinaire remis deux fois, et un envoi au résultat inconnu est annoncé « incertain » (R4, R7) ;
- un « lu » ou un « suivi » posé pendant une panne de la messagerie arrive au retour, sauf le cas E10 (R1, R5) ;
- la lecture d'un message, d'une pièce jointe ou d'un export pendant une panne n'est jamais dite « introuvable » (R3) ;
- un message manquant pendant la panne, ou arrivé ensuite, est là quand l'écran relit le dossier au retour (R5, R6).

## Constats

### E1 — La messagerie coupe pendant un rangement : « erreur inattendue » au lieu d'une panne passagère
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapFolderService.cs:702`
- **Cause** : tout incident est rendu comme une erreur 500 sans code, coupure comprise. Même geste pour la corbeille et la suppression définitive (`ImapService.cs:3923`), la création (`ImapFolderService.cs:423`), le renommage (`:507`) et la suppression de dossier (`:581`). Seule une coupure à la connexion est bien dite.
- **Effet pour le médecin** : sur le web, « Le déplacement a échoué. Veuillez réessayer. », sans dire que la messagerie ne répond pas ; pour un dossier, l'écran ne traite pas l'erreur. Sur mobile, un texte anglais général pour le déplacement et les dossiers.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000005

Occasionnel : le serveur ferme des sessions en cours d'échange, c'est le motif de task-277 et task-425. Autres rejeux :
déplacement 20000002, suppression définitive 10000129, dossiers 30000303, 20000311 et 10000234. Sur un serveur sans MOVE, la
réponse est une panne, mais sans le code de la messagerie (`ImapMoveHelper.cs:96`, 20000455 et 30000249).

### E2 — La base redémarre ou refuse la connexion : « erreur inattendue » presque partout
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Errors/DatabaseAvailability.cs:43`
- **Cause** : quatre refus seulement sont reconnus comme une base indisponible. L'arrêt, le démarrage et la connexion refusée n'y sont pas. En plus, les étiquettes (`ImapService.cs:4888`), le rangement et les dossiers transforment même les refus reconnus en erreur 500.
- **Effet pour le médecin** : lire, ranger, marquer ou étiqueter donne une erreur générale, qui ne dit ni que la panne est passagère, ni qu'il suffit d'attendre.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000057

Rare : un redémarrage de la base est une maintenance ou un incident, et dure peu. Fréquence réelle non mesurée. Autres rejeux :
lecture des en-têtes 30000007, lu ou suivi 30000081, étiquette 10000345, déplacement 10000295.

### E3 — Base coupée pendant l'analyse d'un message : l'application accuse la messagerie
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:1823`
- **Cause** : un message lu mais non enregistré est compté avec les messages que la messagerie n'a pas rendus. La réponse porte donc le code et le texte de la messagerie.
- **Effet pour le médecin** : « La messagerie est momentanément indisponible » alors qu'elle répond. Le message reste à analyser, rien n'est perdu.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000160

Rare : comme E2. Compter ces messages comme « à reprendre » est voulu (AUD-31) ; seule la cause annoncée est fausse.

### E4 — Messagerie coupée à l'ouverture du dossier : la liste des messages tombe en erreur inattendue
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:3258`
- **Cause** : l'ouverture ne traite qu'un type de coupure. Une session fermée par le serveur remonte telle quelle, en erreur 500.
- **Effet pour le médecin** : une erreur générale à la place de la liste, y compris pour les messages déjà connus de l'application.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000479

Rare : il faut un message encore inconnu dans la page, et une coupure à l'ouverture exactement. Voisin d'E12, déjà connu : un
correctif de l'un doit traiter l'autre. L'accusé de lecture passe par la même porte (30000129).

### E5 — Un déplacement coupé puis refait répond que le message est introuvable
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapFolderService.cs:656`
- **Cause** : le premier essai a déplacé le message, mais a été annoncé raté (E7). Au second, le serveur ne le trouve plus dans le dossier de départ, et l'application répond « introuvable » sans regarder le dossier d'arrivée. Un renommage refait fait de même avec le dossier (`:503`).
- **Effet pour le médecin** : « le message ou le dossier est introuvable » sur le web, « Email not found. » sur mobile, alors que le message est là où il voulait le mettre.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000002

Rare : la coupure doit tomber entre l'exécution par le serveur et la fin du geste. Autres rejeux : sans MOVE 20000030, renommage
30000238 (base) et 10000176 (messagerie), suppression de dossier refaite 10000458.

### E6 — Messagerie coupée en répondant à une demande d'accusé : « message introuvable »
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/MailController.cs:1194`
- **Cause** : une lecture qui a échoué et une lecture vide sont traitées pareil : « introuvable ».
- **Effet pour le médecin** : l'accusé ne part pas, et l'application dit que le message ouvert à l'écran n'existe pas. La proposition d'accusé reste, un nouvel essai réussit.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000479

Rare : il faut que le message ne soit pas encore dans la base de l'application.

### E7 — Un message déplacé ou supprimé est annoncé comme non traité
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapFolderService.cs:647`
- **Cause** : le serveur a fait le geste, puis sa réponse se perd ou la fermeture du dossier échoue. L'application ne distingue pas « pas fait » de « résultat inconnu ». Même suite pour la corbeille et la suppression définitive (`ImapService.cs:3959`).
- **Effet pour le médecin** : sur mobile, « La suppression n'a pas pu aboutir : le message est conservé. », et le message revient à l'écran ; sur le web, « les messages ont été remis en place ». C'est faux : il est à la corbeille, ou supprimé pour de bon.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000183

Rare : même fenêtre qu'E5. Mineur : le médecin avait demandé ce geste, et rien d'autre n'est touché. Décision de l'humain du
2026-12-31 : « résultat incertain, vérifiez » convient ici. Autres rejeux : suppression définitive 10000375, déplacement 20000002,
base coupée après le geste 10000087 et 10000455.

### E8 — Un dossier créé, renommé ou supprimé est annoncé comme raté quand la suite coupe
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapFolderService.cs:410`
- **Cause** : le serveur a fait le geste, puis l'écriture dans la base de l'application échoue, et tout est rendu en erreur. Même suite au renommage (`:491`) et à la suppression (`:558`). Une réponse perdue de la messagerie donne le même résultat.
- **Effet pour le médecin** : une erreur, ou rien sur le web, alors que le dossier existe sous son nouveau nom, ou n'existe plus. Le refaire donne parfois « introuvable » (E5).
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000229

Autres rejeux : renommage 10000145, suppression 10000086, messagerie coupée 10000231, 10000176 et 10000054. Une étiquette posée
ou retirée fait de même quand la réponse de la base se perd (30000200).

### E9 — « Lu », « non lu » ou « suivi » annoncé réussi, mais jamais envoyé à la messagerie
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/FlagPropagationService.cs:104`
- **Cause** : l'état est écrit dans l'application, puis la mise en file vers la messagerie échoue. L'échec est seulement journalisé, et la réponse dit que c'est réussi. Rien ne reprend le geste ensuite. Le code le dit lui-même (`:107`).
- **Effet pour le médecin** : l'application et la messagerie se contredisent durablement (R5, 20000070) : un message remis en non lu reste lu dans un autre logiciel.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000478

Rare : la base doit tomber entre deux écritures du même geste. BH-87d3d899f468b902 décrit le même endroit, mais pour la trace.

### E10 — Deux gestes de suite pendant une panne : le dernier n'atteint jamais la messagerie
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/PendingActionService.cs:88`
- **Cause** : un geste en attente et son contraire s'annulent, sans rien envoyer. C'est juste si le premier changeait quelque chose, faux s'il répétait l'état du serveur.
- **Effet pour le médecin** : « non lu » sur un message déjà non lu, puis « lu » : l'application le montre lu, la messagerie le garde non lu.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000325

Rare, voire moins : il faut une panne et un premier geste inutile, par exemple depuis un écran resté ouvert. Même cas avec « suivi » :
20000338.

### E11 — Sur un serveur sans MOVE, une coupure laisse le message en deux exemplaires
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Helpers/ImapMoveHelper.cs:89`
- **Cause** : le message est copié, puis effacé du dossier de départ. Une coupure entre les deux est annoncée comme un échec, et le nouvel essai copie une seconde fois.
- **Effet pour le médecin** : deux exemplaires à la corbeille ou dans le dossier d'arrivée. Rien n'est perdu.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000061

Rare : seules quelques boîtes refusent MOVE (task-158). Autres rejeux : déplacement 30000190 et 10000466, sans second essai 20000215.

### E12 — Liste de messages incomplète pendant une panne, sans le dire
- **Règle** : R6
- **Verdict** : déjà connu
- **Site** : `src/Application/Services/Implementation/ImapService.cs:3230`
- **Cause** : BH-8930b566e6730f5b (task-604) : les messages encore inconnus que la messagerie ne rend pas sont omis, et la réponse est un succès.
- **Effet pour le médecin** : un nouveau message manque dans la liste, et revient à la lecture suivante.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000226

L'humain l'avait laissé au registre le 2026-12-24. Le 2026-12-31, il a gardé la règle « une liste incomplète le dit » : la forme
notée au registre, réponse partielle signalée, est celle qui la respecte.

### E13 — Analyse d'un message coupée pendant sa lecture : rien ne le signale
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:1768`
- **Cause** : une coupure pendant la lecture du corps n'est pas comptée comme une panne. La réponse est un succès où aucun message n'est ni analysé ni manquant.
- **Effet pour le médecin** : l'analyse attendue n'apparaît pas, sans explication. Sur le web, un bandeau de panne déjà affiché s'efface même. Le message reste à analyser et l'est au passage suivant.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000003

Rare : la coupure doit tomber pendant la lecture du corps d'un message pas encore analysé. L'écran ne lit pas le détail de la réponse,
il ne se fie qu'à une réponse en panne (code des deux clients).

### E14 — Un accusé de lecture peut partir deux fois
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/MdnService.cs:96`
- **Cause** : quand la réponse du serveur se perd après l'envoi, l'accusé est annoncé raté et la proposition reste à l'écran. Un envoi ordinaire, lui, est annoncé « incertain ».
- **Effet pour le médecin** : il recommence, et le confrère reçoit deux accusés. La trace du premier dit « échec », alors qu'il est parti.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000050

Annoncé raté alors qu'il est parti (R7) : 20000271.

### E15 — Après un envoi, la copie peut manquer pour toujours dans « Envoyés »
- **Règle** : R1
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/SentArchiveService.cs:95`
- **Cause** : trois essais en 12 secondes environ, puis l'application abandonne. Seul le journal technique le sait.
- **Effet pour le médecin** : le message est bien arrivé, mais il n'en a pas de copie, et rien ne le lui dit.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 20000138

Autre rejeu : 30000272. Rare : la messagerie doit accepter l'envoi, puis ne plus répondre pendant 12 secondes. **À trancher** : faut-il reprendre la copie au
retour de la messagerie, ou au moins le dire au médecin ?

### E16 — Après un envoi, la copie peut être en double dans « Envoyés »
- **Règle** : R4
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/SentArchiveService.cs:59`
- **Cause** : la copie est déposée, mais la réponse se perd ; l'essai suivant en dépose une seconde.
- **Effet pour le médecin** : deux lignes pour un seul envoi. Le destinataire n'a reçu qu'un message.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000232

**À trancher** avec E15 : une reprise plus longue rendrait ce doublon plus fréquent si elle ne vérifie pas d'abord le dossier.

## Observation hors règles

Vu **sans aucune panne** : après certains gestes qui laissent le dossier ouvert, comme le téléchargement d'une pièce jointe, un
message qui vient d'arriver manque à la première lecture directe de ses en-têtes. La réponse est un succès vide ; la seconde
lecture le rend. Relire d'abord le dossier, comme le font les écrans, évite le cas. Cause probable : un dossier déjà ouvert n'est
pas rouvert (`ImapService.cs:3190`). Témoin : `PannesTestsRouges.cs.txt`. Le mobile lit directement un message annoncé par une
notification : il pourrait être touché, ce qui n'a **pas** été vérifié.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 24 min, méthodes du périmètre, tests unitaires seuls, 76,8 % au total) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `DatabaseAvailability.cs` | 6 | 0 | 100 % |
| `MailServerOutage.cs` | 2 | 0 | 100 % |
| `FlagPropagationService.cs` | 15 | 1 | 93,8 % |
| `PendingActionService.cs` | 25 | 3 | 89,3 % |
| `MdnService.cs` | 19 | 3 | 86,4 % |
| `ImapMoveHelper.cs` | 6 | 1 | 85,7 % |
| `ImapFolderService.cs` | 94 | 29 | 76,4 % |
| `ImapService.cs` (suppression) | 54 | 21 | 72,0 % |
| `SmtpService.cs` | 5 | 4 | 55,6 % |
| `SentArchiveService.cs` | 12 | 10 | 54,5 % |

Sept erreurs non vues ont été retenues pour leur effet métier et jouées avec les sept sabotages contre les tests existants. Sur
ces 14 défauts, 9 sont vus : les sept sabotages, S2 (fermeture qui efface les messages marqués ailleurs) et S3 (listes gardées
après une mise à la corbeille). Les cinq autres ne font rougir aucun des tests joués :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **S1** | supprimer un message quand la connexion à la messagerie est refusée reste une panne passagère (`ImapService.cs:3888`) | « erreur inattendue » au lieu de la panne |
| **S4** | un dossier supprimé quitte l'arbre gardé en mémoire (`ImapFolderService.cs:562`) | le dossier supprimé reste à l'écran |
| **S5** | les reprises de la copie « Envoyés » sont espacées (`SentArchiveService.cs:89`) | trois essais dans la même coupure, copie perdue plus souvent (E15) |
| **S6** | une mise à la corbeille réussie est tracée comme réussie (`ImapService.cs:4049`) | le journal des actes dit « échec » pour un acte fait |
| **S7** | supprimer un message déjà parti ailleurs fait relire les compteurs (`ImapService.cs:4027`) | un compteur de non lus faux |

Les tests, unitaires, sont dans `PannesTestsVerts.cs.txt` : verts sur le code sain, chacun rouge sur son défaut. Ceux de S2 et S3
y sont aussi, mais un test existant garde déjà ces deux points. Aucun n'est dans api-mail. Liste complète des
erreurs non vues, avec le tri : `mutants.md` ; résumé de Stryker : `mutation.json`.

Contrôle, défauts R3, R6 et S1 à S6 posés ensemble : `application` (5 271 tests), `domain` (432) et `infrastructure` (799) restent
verts ; `api` a 2 rouges (S2, S3) et `integration` 3 (1 pour R3, 2 pour R6), sur 1 953 passés et 19 ignorés. S7 a été joué à part :
quatre suites entières, puis les 37 tests d'intégration les plus proches de la suppression, tous verts.

E1 à E14 auront aussi besoin de leur test permanent : la règle, sur des cas réduits et une graine fixe. Aucun test rouge dédié
n'est écrit pour eux : leur preuve est la graine citée. Le seul test rouge joint prouve l'observation hors règles.

## Limites

- Les actions groupées et sur tout un dossier ne sont pas éprouvées (décision de l'humain, épreuve « actions groupées »). Les
  brouillons et les envois à confirmer ne le sont pas non plus.
- Redis est le plus souvent un substitut. Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients.
- L'attente entre les essais de copie dans « Envoyés » est réduite à 1 ms : la fréquence de E15 et E16 n'est pas mesurée.
- Une coupure de la base ou une reprise en tâche de fond dépend du moment. Les graines citées ont été rejouées seules et montrent
  leur écart ; d'autres écarts du tir, non cités, ne se rejouent pas seuls (dont 10000085 pour E15 et 20000452 pour R7).
- Le générateur produit des gestes inutiles, comme « non lu » sur un message non lu : E10 en dépend.
- R4 et R7 sont prouvées par le même défaut volontaire. Les sabotages (60 s, trois graines) ont été jugés avec le générateur
  d'avant son dernier ajout, l'arrivée d'un message en fin de cas.
- S7 n'a pas été joué sur toute la suite d'intégration. Les autres erreurs non vues par Stryker n'ont pas été rejouées.
- Pas de carte graphify, absent de la VM : portes d'entrée trouvées par recherche de texte.

## Ce que la campagne apprend sur la méthode

- **Un écart du témoin qui se rejoue n'est pas du bruit.** Un écart hors panne semblait venir de connexions périmées ; il cachait
  l'observation ci-dessus.
- **Un test instable peut « garder » un défaut à tort.** `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`
  a rougi une fois sur le code intact. Sans contrôle, il aurait couvert quatre défauts qu'il ne voit pas.
- **Vérifier que chaque défaut est bien posé.** S7 touchait les mêmes lignes que S2 et n'était pas dans le tir groupé.
- **La suite d'intégration entière dure 46 min.** Poser ensemble les défauts non vus, une seule fois, puis départager les rouges.
- **Rejouer seule chaque graine citée.** Deux sur 46 ne montraient pas l'écart annoncé et ont été remplacées.
