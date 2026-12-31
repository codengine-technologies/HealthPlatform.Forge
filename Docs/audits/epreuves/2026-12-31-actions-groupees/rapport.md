# Épreuve « actions groupées et actions de dossier »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain (`regles.md`), éprouvées par des suites de
gestes sur la vraie API, la vraie base PostgreSQL, un vrai serveur IMAP et le vrai cache Redis : 181 suites, trois graines de
4 minutes en parallèle. Titulaire et délégataire sur une même boîte, plus un autre logiciel de messagerie. Aucun
correctif, aucune task rédigée : l'humain choisit.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Seuls les messages désignés changent, rien n'est perdu ni en double | 2 164 | 0 | aucun | oui, au second essai (voir Limites) |
| R2 | Le bilan compte juste et nomme ce qui est laissé de côté | 860 | 19 | E3, E5 | non joué, la règle a des écarts |
| R3 | Les compteurs du dossier sont justes aussitôt après | 4 115 | 0 | aucun | oui |
| R4 | « Annuler » rend l'état d'avant et rien d'autre | 656 | 23 | E6, E7 (déjà connus) | non joué, la règle a des écarts |
| R5 | Le journal dit ce qui a été fait, par qui, et rien de plus | 2 011 | 36 | E2, E4 | non joué, la règle a des écarts |
| R6 | La biologie à acquitter reste, l'auteur d'un « traité » aussi | 926 | 22 | E8 (déjà connu) | non joué, la règle a des écarts |
| R7 | Un délégataire ne détruit pas plusieurs messages d'un coup | 40 | 9 | E1 | non joué, la règle a des écarts |

Le nombre d'écarts mesure le générateur, pas la vie réelle.

**Ce qui tient** :
- aucun message perdu, en double, ni touché sans avoir été désigné, même pendant une coupure de la messagerie (R1) ;
- le total, les non lus et les « à traiter » d'un dossier sont justes dès la lecture suivante, après l'action comme après
  « Annuler » (R3) ;
- aucun compte rendu de biologie à acquitter n'est sorti de « À traiter », aucun acquittement n'est écrit (R6) ;
- « Vider la Corbeille » refuse un délégataire, et la recherche refuse à tous la suppression définitive (R7) ;
- un second « Annuler » d'une action de dossier est refusé.

## Constats

### E1 — Un délégataire peut supprimer définitivement une sélection de la Corbeille
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:4225`
- **Cause** : la suppression d'une sélection dans la Corbeille détruit les messages sur le serveur sans regarder le rôle de la personne. La route ne le regarde pas non plus (`MailController.cs:1584`). « Vider la Corbeille » refuse un délégataire (403), et la recherche refuse à tout le monde de détruire.
- **Effet pour le médecin** : sa délégataire coche des messages dans la Corbeille, « Supprimer », et ils disparaissent pour toujours de la boîte. Sur mobile, une confirmation prévient. Sur le web, le bouton agit sans confirmation. Aucun des deux écrans ne regarde le rôle.
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 30000002

Occasionnel : le bouton est proposé, et ranger la Corbeille est un geste ordinaire de secrétariat, mais pas quotidien.
Fréquence estimée, sans comptage. Le journal porte bien le nom de la délégataire. La suppression définitive d'un **seul**
message par un délégataire n'est pas dans la règle et n'a pas été jouée.

### E2 — Le journal dit « supprimé » pour un message qui ne l'a pas été
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/ImapService.cs:4316`
- **Cause** : la suppression groupée écrit une trace réussie pour chaque message demandé, même celui que le serveur n'a pas trouvé dans le dossier. Seul le détail technique dit « already deleted ».
- **Effet pour le médecin** : un message rangé ailleurs par un autre logiciel est toujours dans la boîte, mais le journal affiche « Suppression », « Succès », au nom de la personne. Dans la recherche, le bilan à l'écran est juste (« en échec ») et le journal dit le contraire.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000008

Rare : il faut qu'un message parte par un autre logiciel avant que l'écran ne se mette à jour ; task-621 en a compté 0 sur 86
suppressions. Majeur, parce que le journal attribue à une personne un acte qu'elle n'a pas fait (règle 14). task-621 avait noté
cette trace comme « reste connu », sans task. Autres rejeux : recherche 10000019, sélection 10000003 et 10000018. Choisir
entre une trace d'échec et aucune trace reste une question (voir plus bas) ; le déplacement groupé, lui, écrit un échec.

### E3 — La recherche compte comme réussi un message déjà parti, quand elle marque « lu » ou « suivi »
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/BulkMailActionService.cs:116`
- **Cause** : pour lu, non lu et étoile, l'action se fie à la base de la boîte et ne demande rien au serveur. Déplacer et mettre à la Corbeille ont été corrigés (task-597, task-621), pas le marquage. Même cause pour « Traité » sur une vue par étiquette (`MailHandlingService.cs:271`).
- **Effet pour le médecin** : « 2 messages marqués comme lus », alors qu'un seul l'est. L'autre, rangé ailleurs, reste non lu dans son nouveau dossier.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000029

Rare, même condition qu'E2. Mineur : le message reste visible et non lu. Autres rejeux : étoile 30000016, vue par étiquette
30000043.

### E4 — Le journal dit « lu », « suivi » ou « traité » pour un message déjà parti
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/EmailFlagService.cs:292`
- **Cause** : même cause qu'E3. Le marquage d'une sélection cite dans sa trace tous les messages que la base connaît encore. « Traité » écrit une trace par message, présent ou non.
- **Effet pour le médecin** : le journal montre une lecture ou un traitement au nom de la personne, pour un message supprimé ou rangé ailleurs par un autre logiciel. À l'écran, rien d'autre ne change.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000046

Rare, même condition qu'E2. Mineur : la personne a bien fait le geste, c'est son résultat qui manque ; pour lu et étoile, la
trace dit « mis en file ». Autres rejeux : sélection 20000061, 20000052, 20000033, 30000032 ; recherche 30000029, 30000016 ;
« Traité » sur une sélection 10000039, sur une vue par étiquette 30000043.

### E5 — Pendant une coupure de la messagerie, l'action groupée répond « erreur inattendue »
- **Règle** : R2
- **Verdict** : question
- **Site** : `src/Application/Services/Implementation/ImapService.FolderActions.cs:61`
- **Cause** : la coupure en cours d'action n'est pas traduite en « messagerie injoignable » : réponse 500 au lieu de 503. La lecture des messages, elle, la traduit depuis task-425. Même chose pour supprimer (`ImapService.cs:4199`) et déplacer une sélection.
- **Effet pour le médecin** : pour une action de dossier, le même avis d'échec général dans les deux cas. Pour supprimer ou déplacer une sélection sur mobile, un message en anglais, « An unexpected error occurred », au lieu de « messagerie indisponible ».
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000017

Question, parce que R2 parle du bilan : ici il n'y en a pas, et aucun nombre faux n'est annoncé. C'est la règle 12 du projet
(une panne donne 503) qui est en cause, et task-425 ne visait que la lecture. Rare : la coupure doit tomber pendant l'action.
Autres rejeux : dossier 20000044, 20000020, 10000029 ; sélection supprimée 30000008, 10000057, 20000061, déplacée 10000001 ;
réponse du serveur perdue 10000047, 30000057.

### E6 — « Annuler » défait aussi ce qu'une autre personne a fait entre-temps (M2)
- **Règle** : R4
- **Verdict** : déjà connu (M2, essai du 2026-12-24)
- **Site** : `src/Application/Services/Implementation/MailHandlingService.cs:255`
- **Cause** : l'annulation d'un « Traité » efface l'état du message sans vérifier qui l'a posé ni quand. L'annulation d'une action de dossier vérifie l'heure et n'a pas ce défaut.
- **Effet pour le médecin** : sa collègue traite un message, il annule son propre lot, et le message revient « À traiter ». Si elle l'avait remis à traiter, c'est son nom à lui qui s'affiche, et le journal lui attribue une remise à traiter qui n'a rien changé.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 20000004

Rare : « Annuler » reste six secondes à l'écran. Autres rejeux : vue par étiquette 30000019, remis à traiter 10000045, trace en
trop (R5) 30000050.

### E7 — « Annuler » ne rend rien si le message a été rangé ailleurs, et ne le dit pas toujours (M3)
- **Règle** : R4
- **Verdict** : déjà connu (M3, essai du 2026-12-24)
- **Site** : `src/Application/Services/Implementation/MailHandlingService.cs:249`
- **Cause** : l'annulation retrouve le message par son dossier et son numéro, alors que l'état « traité » le suit partout. Un message rangé, ou dont la copie désignée a disparu, n'est plus retrouvé.
- **Effet pour le médecin** : il annule, aucun message d'erreur, mais le message reste « traité » et ne revient pas dans « À traiter ».
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 30000012

Rare : il faut un rangement par un autre logiciel pendant les six secondes. Nouveau par rapport à l'essai : la même chose
arrive par l'action de dossier (`FolderActionService.cs:169`), mais l'écran l'y annonce (« 0 messages rétablis »). Autres
rejeux : vue par étiquette 20000014, dossier « traité » 20000052, dossier « lu » 30000006, message en deux exemplaires
20000038 et 10000036.

### E8 — Ranger un message déjà traité remplace le nom de la personne qui l'avait traité (M1)
- **Règle** : R6
- **Verdict** : déjà connu (M1, essai du 2026-12-24)
- **Site** : `src/Application/Services/Implementation/MailHandlingService.cs:169`
- **Cause** : ranger un message hors de la Réception le marque « traité » sans regarder s'il l'est déjà.
- **Effet pour le médecin** : l'écran dit « Traité par » la personne qui a rangé, plus celle qui a traité. Le journal garde les deux gestes.
- **Gravité** : mineur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 20000011

Courant : ranger ce qui est traité est un geste quotidien. Vu en rangeant une sélection et depuis la recherche (10000011,
10000043, 20000008, 30000041, 20000033, 20000009), et quand deux personnes agissent en même temps (30000053, 30000005).

## Questions à trancher

- **Trace d'une suppression groupée d'un message déjà parti** (E2) : un échec, comme pour le déplacement, ou aucune trace ?
- **Messages attribués à une autre personne** : « Tout marquer comme traité » les laisse et les compte, « Traité » sur une
  sélection et sur une vue par étiquettes les traite. Lu dans le code (`FolderActionService.cs:129`,
  `MailHandlingService.cs:271`). Est-ce voulu ?
- **Écran d'un collègue** : après une action de dossier « traité », aucun évènement n'est envoyé aux autres écrans, alors
  que les autres traitements en envoient un. Lu dans le code, non joué. L'écran du collègue doit-il suivre aussitôt ?
- **Coupure pendant une action groupée** (E5) : étendre la réponse « messagerie injoignable » aux actions groupées ?

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 22 min 30, méthodes du périmètre, tests unitaires seuls) : 220 erreurs vues sur 391, soit **56,3 %**
(104 survivants, 67 sans couverture). Liste complète et tri dans `mutants.md`, résumé brut dans `mutation.json`.

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `EmailFlagService.cs` | 29 | 1 | 96,7 % |
| `BulkMailActionService.cs` | 36 | 3 | 92,3 % |
| `FolderActionPolicy.cs` | 28 | 3 | 90,3 % |
| `ImapService.cs` (suppression groupée) | 42 | 8 | 84,0 % |
| `MailHandlingService.cs` | 31 | 13 | 70,5 % |
| `FolderActionService.cs` | 45 | 96 | 31,9 % |
| `ImapService.FolderActions.cs` | 9 | 47 | 16,1 % |

Les deux derniers sont surtout gardés par des tests d'intégration, que Stryker ne joue pas. Neuf défauts ont été
retenus pour leur effet métier (S2 à S10) : sept sont des mutants de Stryker, S5 et S10 des variantes écrites sur la même
ligne. Avec les sabotages R1 et R3, et S1 (le défaut de R1 que l'épreuve n'a pas vu),
elles ont été rejouées contre les tests existants, **intégration comprise**. R3, S1, S8 (« Annuler » un traitement sans trace) et
S9 (annulation d'une action de dossier inscrite « traité ») sont vus. Les huit autres ne font rougir aucun test :

| Défaut | Test à ajouter | Niveau | Effet si le code casse |
|---|---|---|---|
| **R1** | un message arrivé sur le serveur après l'aperçu n'est ni lu ni détruit (`ImapService.FolderActions.cs:58`) | intégration | « Vider la Corbeille » détruit un message que personne n'a vu |
| **S2** | un compte rendu devenu « à acquitter » après l'aperçu s'ajoute au bilan (`FolderActionService.cs:158`) | unitaire | le bilan annonce moins de résultats à acquitter qu'il n'en reste |
| **S3** | un message attribué à la personne qui agit est traité (`FolderActionService.cs:129`) | unitaire | ses propres messages restent « à traiter », annoncés comme attribués à une autre |
| **S4** | « Tout marquer comme lu » demande confirmation quand la boîte est partagée (`FolderActionService.cs:96`) | intégration | tout passe en lu pour tout le monde, sans avertissement |
| **S5** | annuler une action de dossier laisse de côté, et ne trace pas, un message traité depuis par une autre personne (`FolderActionService.cs:176`) | intégration | bilan et journal disent que ce message a été remis à traiter |
| **S6** | traiter une vue par étiquettes ne traite pas les messages de l'échange absents de la vue (`MailHandlingService.cs:156`) | intégration | des messages jamais affichés sortent de « À traiter » |
| **S7** | une suppression groupée réussie est un succès au journal (`ImapService.cs:4316`) | intégration | le journal présente comme des erreurs des suppressions faites |
| **S10** | une action de dossier incomplète n'est pas inscrite comme un succès (`FolderActionService.cs:266`) | intégration | le journal cache les messages laissés de côté |

Les huit tests sont dans `ActionsGroupeesTestsVerts.cs.txt` (six, d'intégration) et
`ActionsGroupeesUnitairesTestsVerts.cs.txt` (deux) : verts sur le code sain, chacun rouge sur son défaut. Ils ne sont **pas**
dans api-mail.

Contrôle sur les suites entières, les dix défauts d'abord non vus posés ensemble : `application` (5 271 tests), `domain` (432),
`infrastructure` (799) et `integration` (1 956 passés, 19 ignorés) restent verts. `api` a un rouge sur 1 600, le test
d'architecture `EveryActionDeclaredTracedInCode_EmitsTheActOnItsOwnCallPath` : il garde S8 et S9, vérifiés ensuite un par un.

**Tests des constats** : `ActionsGroupeesTestsRouges.cs.txt` porte huit tests d'intégration, un par constat (E1 à E8). Chacun
échoue sur le code actuel, à l'assertion qui dit la règle. Chacun est à reprendre **avec** le correctif de son constat, jamais
seul. Aucun correctif n'existant, leur passage au vert n'a pas été vu. E5 suppose que la réponse attendue soit 503 : il se
retire si l'humain tranche autrement. E2 accepte une trace d'échec comme l'absence de trace. Seule la voie principale de
chaque constat est jouée, pas les autres rejeux cités.

## Limites

- **R1 a demandé deux sabotages.** Le premier (la confirmation applique tout ce que l'application connaît alors du dossier,
  sans recouper avec l'aperçu) n'a **pas** été vu : le générateur ne joue jamais un message arrivé puis déjà affiché avant la
  confirmation. Le second (le même oubli, sur le serveur de messagerie) a été vu. Les trois tours d'ajustement étaient
  épuisés, le générateur n'a pas été retouché. Ce cas précis est gardé par des tests existants (S1).
- R7 n'a eu que 40 vérifications, toutes avec un délégataire ; le membre d'une adresse organisationnelle n'a pas été joué.
- R2 n'est pas vérifiée pour « Traité » sur une sélection. Le journal est lu à la sortie du service, pas à l'écran.
- Les gestes simultanés dépendent de la machine : leur rejeu par graine n'est pas garanti.
- Les écrans ne sont pas joués : leurs effets sont lus dans le code des deux clients.
- Les autres erreurs non vues par Stryker n'ont pas été rejouées contre l'intégration. Elles restent sans verdict.
- graphify est absent de la VM : la carte des portes d'entrée vient d'une recherche dans le code.

## Ce que la campagne apprend sur la méthode

- **Un sabotage peut montrer un trou du générateur alors que des milliers de vérifications sont vertes.** Essayer le premier
  sabotage dès la mise au point, avant d'épuiser les tours d'ajustement.
- **Un message « arrivé entre-temps » a deux formes** : inconnu de l'application, ou déjà affiché chez un collègue. Les tirer
  toutes les deux.
- **Stryker sur `Application` dépasse 20 minutes sur une VM** : l'outil de l'épreuve joue toute la suite, celui de
  `/mutation` seulement les classes liées. Un premier passage a été arrêté pour cette raison.
- **La classe `FolderOperationsEndToEndTests` prend plus de dix minutes** : au filet, viser les tests par leur nom, puis finir
  par les suites entières.
