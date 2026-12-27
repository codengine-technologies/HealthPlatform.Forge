# Épreuve « recherche d'un message et filtres »

Campagne du 2026-12-27, api-mail `1caffbf1`. Huit règles, sur la vraie API et une vraie base PostgreSQL, trois graines :
1 296 recherches, 229 suites de gestes sur l'historique, 517 boîtes pour les filtres de travail. Aucun correctif, aucune
task rédigée : l'humain choisit.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Preuve que l'épreuve sait la voir casser |
|---|---|---|---|---|
| R1 | Un message qui contient tous les mots est toujours trouvé | 414 | 0 | sabotage vu : nom des pièces jointes retiré de la recherche |
| R2 | Un critère ajouté aux mots garde tous les bons messages, même anciens, et aucun autre | 1 554 | 13 | écarts : E1, E5 |
| R3 | De page en page, chaque résultat une fois ; « Sélectionner tous » prend les mêmes | 3 373 | 40 | écarts : E5, E7 |
| R4 | De, À ou Cc, Objet se lisent comme les mots | 353 | 105 | écarts : E2, E3 |
| R5 | Une réponse incomplète le dit ; « Aucun résultat » est vrai | 2 681 | 95 | écarts : E1, E4 |
| R6 | Tous les mots, puis une partie, puis les résultats proches | 1 816 | 0 | sabotage vu : tout classé par proximité de sens |
| R7 | Chacun ses recherches récentes, critères gardés | 1 249 | 645 | écarts : E6 |
| R8 | Filtres de travail et étiquettes : tous les messages annoncés, eux seuls, une fois | 15 977 | 0 | sabotage vu : « En retard » décalé d'un jour |

Le nombre d'écarts mesure le générateur, pas la vie réelle.

## Constats

### E1 — Mots et critère ensemble : seuls les messages les plus récents du critère sont regardés
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SemanticSearchService.cs:95`
- **Cause** : le critère est appliqué d'abord, et ne garde que les messages les plus récents : dix fois la fin de la page demandée. Les mots ne sont cherchés que parmi eux.
- **Effet pour le médecin** : un nom de patient avec « Non lus », « Avec pièce jointe » ou une période répond « Aucun résultat » alors que le message existe, dès que plus de 150 messages respectent le critère (pages de 15 ; 250 en pages de 25 ; 500 sur mobile).
- **Gravité** : majeur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 20000127

Courant : la boîte cible compte environ 10 000 messages, et un critère comme « Avec pièce jointe » en retient bien plus de
150. Sans critère, la même recherche trouve le message (R1 tient).

La même cause fait dire « complète » à une réponse où il manque un message (R5, graine 10000276), et dérègle « Voir plus »
et « Sélectionner tous » (E7).

Sur weda2, « Voir plus » reste proposé sous « Aucun résultat » et peut finir par montrer le message ; pas toujours. Sur
mobile, rien ne signale que la réponse est incomplète.

### E2 — De et Objet tiennent compte des accents et des espaces en trop
- **Règle** : R4
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:853`
- **Cause** : le critère est comparé au texte brut. Seule la casse est ignorée, alors que les mots de la recherche ignorent aussi accents et espaces. Même comparaison pour De (`:840`) et l'adresse d'À ou Cc (`:859`).
- **Effet pour le médecin** : « resultat » dans Objet ne trouve pas « Résultat », et « Lefevre » dans De ne trouve pas « Lefèvre ». L'écran répond « Aucun résultat ».
- **Gravité** : majeur
- **Fréquence** : courant
- **Issue** : task
- **Rejeu** : graine 20000219

Autres rejeux : De sans accent 30000042, accents écrits autrement (Mac, iPhone) 20000287 et 10000251, texte reçu dans cette
forme 30000189, espaces en trop 10000273, 10000219 et 20000312.
Portée selon l'écran : dans weda2, « De » se choisit parmi les contacts, donc seul Objet est touché par les accents ; sur
mobile, De et Objet le sont. Les espaces en trop ne concernent que weda2, mobile les enlève.

### E3 — « À ou Cc » ne cherche pas le nom du destinataire
- **Règle** : R4
- **Verdict** : question
- **Site** : `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:859`
- **Cause** : seule l'adresse est lue. Le nom du destinataire est pourtant enregistré, et « De » cherche bien dans les deux.
- **Effet pour le médecin** : taper le nom d'un confrère dans « À ou Cc », dont l'indication à l'écran est « Destinataire », ne trouve rien. Il faut connaître son adresse.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000012

Question : la règle validée porte sur la façon de lire le critère, pas sur ce qu'il parcourt. « À ou Cc » doit-il chercher
le nom comme « De » ?

### E4 — Un critère avec un mot ignoré répond « Aucun résultat » sans le dire
- **Règle** : R5
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SemanticSearchService.cs:633`
- **Cause** : quand tous les mots tapés sont ignorés (« de », « rapport », « T4 »), la recherche par mots ne rend rien, et le croisement avec le critère est vide. Un commentaire du code dit pourtant que les messages filtrés répondent encore.
- **Effet pour le médecin** : « T4 » avec le filtre biologie répond « Aucun résultat » alors que des messages respectent le filtre. Rien n'explique que le mot n'a pas été cherché.
- **Gravité** : mineur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000450

Occasionnel : les abréviations de deux signes sont ordinaires en médecine. Ignorer ces mots est une décision de task-439 ;
le défaut est le silence, pas la règle.

### E5 — Un message d'une ancienne numérotation du dossier reste dans les résultats
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.cs:160`
- **Cause** : la liste et les filtres de travail écartent ces restes, pas la recherche.
- **Effet pour le médecin** : un message affiché en trop (graine 10000420) ou deux fois (R3, graine 10000193).
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 10000420

Rare : ces restes supposent que le serveur a renuméroté le dossier, et la synchronisation suivante les supprime
(`FolderRepository.cs`, `ReconcileForeignGenerationMailsAsync`).

### E6 — Sur une boîte partagée, les recherches récentes sont communes
- **Règle** : R7
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/SearchController.cs:114`
- **Cause** : l'historique est rangé sous l'adresse de la boîte, pas sous la personne. Les commentaires du contrôleur le disent pourtant « propre à la personne ».
- **Effet pour le médecin** : chacun voit ce que l'autre a cherché, noms de patients compris, et effacer son historique efface celui de l'autre (graine 10000121).
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000072

Occasionnel : il faut une boîte ouverte par deux personnes. Seul weda2 affiche l'historique, mobile ne le montre pas. Le
défaut était connu : task-410 le renvoyait à task-413, et task-449 le corrigeait avant d'être abandonnée pour une autre
raison. Rien ne le suit aujourd'hui. Aucun critère n'est perdu au rejeu côté serveur.

### E7 — Avec un critère, « Voir plus » et « Sélectionner tous » ne désignent pas les mêmes messages
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Application/Services/Implementation/SemanticSearchService.cs:95`
- **Cause** : même cause qu'E1. La fenêtre grandit à chaque page : le classement change entre deux pages, et la sélection complète regarde plus loin que la liste.
- **Effet pour le médecin** : dans weda2, « Sélectionner tous » prend des messages jamais montrés, donc une action groupée peut porter sur un message qu'il n'a pas vu. « Voir plus » peut aussi en sauter un autre (graine 20000127).
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 30000190

Occasionnel : il faut plus de 150 messages sous le critère, puis une page suivante ou une sélection complète. Un même
correctif réglerait E1 et E7.

## Observation hors règles

Lu dans le code des clients, **non exécuté**.

- **O1 — « Non lus » et « Lus » ne filtrent que les messages déjà chargés** (`mail-state.service.ts` des deux clients).
  Décision de l'humain du 2026-12-27 : ces boutons doivent porter sur tout le dossier. C'est donc un défaut : un message
  non lu plus ancien n'apparaît pas tant que sa page n'est pas chargée.
- **O2 — Mobile s'arrête à 50 résultats sans le dire** : ni page suivante, ni signal, alors que le serveur l'indique.
- **O3 — Une recherche de l'historique peut changer de période** : weda2 garde la date de départ, puis la ramène à la
  période connue la plus proche. « 7 derniers jours » relancé quinze jours plus tard devient « 30 derniers jours »
  (`mail-search-tags.ts`).
- **O4 — Au-delà de dix mots**, le serveur signale que les suivants sont ignorés, aucun écran ne l'affiche.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 6 min 18, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `SearchTerms.cs` | 37 | 0 | 100 % |
| `MailHandlingRule.cs` | 9 | 0 | 100 % |
| `OverdueRule.cs` | 17 | 1 | 94,4 % |
| `SearchHistoryService.cs` | 46 | 3 | 93,9 % |
| `SemanticSearchService.cs` | 62 | 23 | 72,9 % |
| `MailHandlingQueries.cs` | 5 | 55 | 8,3 % |
| `SemanticSearchRepository.cs` (critères) | 0 | 12 | 0 % |

Les deux derniers fichiers sont des requêtes en base : seuls les tests d'intégration les couvrent, et Stryker ne les joue
pas. Leur score ne dit donc rien.

Sur les 94 erreurs non vues, dix ont été retenues pour leur effet métier et rejouées avec les trois sabotages contre les
tests existants, **intégration comprise** : 8 défauts sur 13 sont vus. Les cinq autres ne font rougir aucun test :

| Défaut | Test à ajouter | Niveau | Effet si le code casse |
|---|---|---|---|
| **S1** | des mots avec un critère retrouvent les messages plus anciens que de nombreux messages qui portent le mot sans respecter le critère (`SemanticSearchService.cs:123`) | intégration | « Aucun résultat » pour un message qui existe |
| **S4** | des résultats proches coupés avant le critère sont signalés incomplets (`SemanticSearchService.cs:565`) | intégration | « Voir plus » absent : le médecin croit avoir tout vu |
| **S6** | une biologie attribuée puis traitée n'a plus de responsable, traitée puis attribuée elle en a un (`MailHandlingQueries.cs:107`) | intégration | la liste « Non affecté » cache un résultat sans responsable |
| **S9** | un dossier déclaré « Envoyés » par le serveur sous un autre nom n'a rien « À traiter » (`MailHandlingQueries.cs:195`) | intégration | le médecin voit ses propres envois « À traiter » |
| **S10** | un critère seul rend les plus récents d'abord (`SemanticSearchRepository.cs:815`) | intégration | la première page montre les plus vieux messages |

Les cinq tests sont écrits dans `RechercheTestsAjoutes.cs.txt` et `FiltresTestsAjoutes.cs.txt` : verts sur le code sain,
chacun rouge sur son seul défaut. Ils ne sont **pas** dans api-mail.

Contrôle sur les suites entières : S1, S4 et S10 posés ensemble, puis S6 et S9 ensemble. Aucun rouge sur `api` (1 557 tests),
`infrastructure` (773) et `integration` (1 801 passés, 17 ignorés). `application` (5 197) et `domain` (432) ont été joués avec le premier groupe
seulement ; S6 et S9 sont dans une couche que ces deux suites n'exécutent pas.

E1 à E7 auront aussi besoin de leur test permanent : la règle, sur des cas réduits et une graine fixe.

## Limites

- Le moteur de sens est simulé : la place des résultats proches est éprouvée, pas leur pertinence.
- Le titre d'un document, le nom du patient et les destinataires ne sont pas cherchés par les mots tapés ; ce n'est pas une
  règle de la campagne.
- Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients.
- La vitesse n'est pas mesurée. Le correctif d'E1 devra l'être sur une grosse boîte : la fenêtre actuelle borne le coût.
- 84 erreurs de Stryker n'ont pas été rejouées contre les tests d'intégration. Elles restent sans verdict.
- L'épreuve ne tire pas les dossiers d'envoi au nom inhabituel : S9 vient de Stryker, pas d'elle.

## Ce que la campagne apprend sur la méthode

- **Dépasser les bornes du code.** E1 n'apparaît qu'au-delà de 150 messages par critère. Avec de petites boîtes, tout était
  vert. Lire d'abord les plafonds du code, puis fabriquer des boîtes qui les dépassent.
- **Tirer des mots rares.** Un mot fréquent trouve toujours un message récent et cache la fenêtre.
- **Rejouer les défauts par voies parallèles.** Les filtres de travail (4 min par défaut) freinaient la recherche (1 min).
  Trois copies séparées ont joué douze défauts en 17 min, contre environ une heure à la suite. L'outil `filet` ne sait pas
  encore le faire.
- **Un score nul sur une requête en base n'est pas un trou.** Le filet d'intégration en garde l'essentiel ; il faut le jouer
  avant de conclure.
