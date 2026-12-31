# Épreuve « réglages et fonctions coupables par la plateforme »

Campagne du 2026-12-31, api-mail `e81b534d`. Sept règles validées par l'humain, sur la vraie API, de vraies bases PostgreSQL et le
cache de production sur Redis. Trois graines, 60 s chacune : 837 664 cas, dont 161 suites de gestes (deux boîtes, quatre
personnes) et le reste en calculs purs. Aucun correctif, aucune task rédigée : l'humain choisit.

## Résultat des règles

| Règle | En clair | Vérifications | Écarts | Constats | Sabotage vu |
|---|---|---|---|---|---|
| R1 | Une fonction coupée ne rend plus rien de ce qu'elle couvre | 749 | 17 | E1 | reprise des étiquettes malgré `ai_pipeline` coupé |
| R2 | L'assistant ne dépasse jamais le niveau choisi | 696 | 44 | E2 | en lecture seule, seules les suppressions sont refusées |
| R3 | Un réglage enregistré est relu ; une valeur impossible est refusée | 908 | 71 | E3, E4 | cache non vidé après l'enregistrement |
| R4 | Changer un réglage n'en modifie aucun autre | 4 483 | 0 | aucun | le mode conversation retombe à son défaut |
| R5 | Chacun ses réglages ; ceux de la boîte sont communs et tracés | 17 725 | 0 | aucun | niveau de l'assistant partagé entre deux personnes |
| R6 | Un réglage illisible redonne les valeurs par défaut | 11 110 | 90 | E5, E6, E7 | un niveau inconnu en base ouvre un accès |
| R7 | Suivi, seuils et avis donnent le même résultat partout | 2 513 897 | 0 | aucun | retard compté un jour trop tard |

R4, R5 et R7 tiennent. Pour les autres, la dernière colonne montre que l'épreuve voit aussi casser la partie qui tient. Le nombre
d'écarts mesure le générateur, pas la vie réelle. R0 (aucune erreur du générateur) : 837 664 vérifications, 0 écart.

**Ce qui tient dans R1, R2, R3 et R6** :
- `ai_pipeline`, `ai_embedding`, `ai_auto_tagging`, `ai_help` et l'assistant relié suivent leur interrupteur : routes, message reçu,
  reprise de fond. La conversation IA, l'aide à la rédaction et la recherche marchent `ai_pipeline` coupé (décision Q1) ;
- l'assistant ne change jamais son niveau, et aucune route d'écriture tirée au hasard ne s'ouvre au-delà ;
- les seuils, la date de suivi, la page d'arrivée et le niveau de l'assistant refusent une valeur impossible et gardent l'ancienne ;
- un niveau absent ou inconnu vaut toujours « Désactivé », et un réglage jamais choisi a la valeur annoncée.

Deux écrans ouverts en même temps, le dernier remplace tout : `voulu` (décision Q3), non compté.

## Constats

### E1 — `ai_text_correction` coupé, `Ai/correct-text` envoie encore le texte à l'IA
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/AiController.cs:52`
- **Cause** : la route ne lit pas l'interrupteur. `correct-spelling`, sa voisine, le lit.
- **Effet pour le médecin** : la fonction paraît coupée, mais le texte dicté dans le client Blazor part quand même chez le fournisseur d'IA. Aucun signal.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 30000019

Majeur : un texte médical sort alors que la plateforme a coupé la fonction. Rare : le seul appelant est la dictée vocale du client Blazor
(`NewMailComponent.razor:906`), dont l'usage réel n'est pas mesuré. weda2 et le mobile n'appellent que `correct-spelling`. Si la
route est refusée, la dictée insère le texte brut : rien n'est perdu. Décision Q2 : la route doit être coupée.

### E2 — En « Lecture seule », l'assistant peut marquer lue une conversation
- **Règle** : R2
- **Verdict** : défaut
- **Site** : `src/Application/Services/Mailboxes/AssistantAccessRule.cs:27`
- **Cause** : toute requête GET est tenue pour une lecture. Or `GET Mail/conversation/{id}` marque lus les messages reçus à la page 1.
- **Effet pour le médecin** : un message non lu pourrait passer lu sans qu'il l'ait ouvert. La trace le dit, l'écran non.
- **Gravité** : mineur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 10000024

Théorique : le serveur MCP n'appelle jamais cette route, sa liste de routes l'exclut. L'épreuve prouve que la garde laisse passer la
requête ; le service de conversation y est simulé. Le marquage lui-même est prouvé par un test existant
(`ConversationEndToEndTests`, « SelfCopy_OnlyPageOneReadsInbox »).

### E3 — Deux premiers réglages enregistrés en même temps : les choix suivants ne tiennent plus
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:223`
- **Cause** : sans ligne en base, chaque enregistrement crée la sienne. L'index sur la personne n'est pas unique. Ensuite la lecture et l'écriture prennent « la première » ligne, sans ordre : pas toujours la même.
- **Effet pour le médecin** : il change un réglage, l'enregistrement réussit, et l'ancienne valeur revient à la réouverture. Cela dure : rien ne supprime la seconde ligne. Ses choix d'avis de biologie sont dans la même ligne.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 10000033

Rare : cela ne peut arriver qu'au tout premier réglage d'une personne dans une boîte. Il faut deux appareils, ou un serveur assez
lent : les clients attendent 300 ms, puis un second changement abandonne la première requête, que le serveur peut finir quand même.
Geste simultané : le rejeu l'a reproduit du premier coup, sans garantie. Les seuils et le niveau de l'assistant sont déjà protégés de ce cas. Lu
dans le code, non exécuté : l'identité de la boîte s'enregistre de la même façon (`:193`). Les doubles déjà en base ne sont pas mesurés.

### E4 — Une valeur hors liste est enregistrée
- **Règle** : R3
- **Verdict** : défaut
- **Site** : `src/Api/Controllers/V1/SettingsController.cs:73`
- **Cause** : seule la page d'arrivée est contrôlée. Taille de page, thème, densité, langue, filtres, mode conversation, sensibilité : tout passe. Même manque pour le type de boîte de l'identité (`MailboxSenderIdentityController.cs:48`).
- **Effet pour le médecin** : aucun aujourd'hui, les écrans ne proposent que des choix valides. Une valeur fausse venue d'un autre logiciel serait gardée et relue.
- **Gravité** : mineur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 10000043

Décision Q4 : refuser avec un motif, comme la page d'arrivée. Autres rejeux : densité 10000050, filtre 10000004, langue 10000021,
sensibilité 10000007, type de boîte 30000029.

### E5 — Une ligne de réglages illisible bloque les réglages et retient les avis de biologie anormale
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:137`
- **Cause** : la lecture du texte enregistré n'attrape aucune erreur. Un seul choix inconnu suffit à tout refuser. Le flux d'avis, lui, attrape l'erreur et retient les avis (`SseSubscriberPreferences.cs:33`).
- **Effet pour le médecin** : la page des réglages est en erreur et ne se modifie plus, ni sur weda2 ni sur le mobile. L'avis de biologie anormale n'arrive plus, sans signal. Il ne peut pas réparer lui-même.
- **Gravité** : majeur
- **Fréquence** : rare
- **Issue** : humain
- **Rejeu** : graine 30000032

Rare : aucun chemin du code n'écrit une ligne abîmée. Le cas plausible est un retour à une version précédente, qui ne connaît pas un
choix enregistré par la plus récente : toutes les personnes qui l'ont choisi sont alors touchées. Autres rejeux : choix inconnu
20000005, ligne vide 20000041, avis perdu 20000039. Décision Q5 : redonner les valeurs par défaut.

### E6 — Une ligne de réglages sans contenu donne d'autres valeurs que celles annoncées
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:138`
- **Cause** : le repli prend les valeurs initiales du contrat, pas celles servies à une personne sans réglage. Dossier par défaut vide au lieu d'« INBOX », volet de lecture à droite au lieu de masqué.
- **Effet pour le médecin** : un écran disposé autrement que l'aide ne le dit. Un réglage le corrige.
- **Gravité** : mineur
- **Fréquence** : théorique
- **Issue** : registre
- **Rejeu** : graine 10000023

Théorique : aucun chemin du code n'écrit un contenu vide. À corriger avec E5, au même endroit.

### E7 — Une identité de boîte illisible ne se lit plus et fait échouer l'accusé de lecture
- **Règle** : R6
- **Verdict** : défaut
- **Site** : `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs:177`
- **Cause** : même cause qu'E5, pour l'identité d'expéditeur. L'enregistrement relit aussi l'ancienne valeur (`:200`) : un texte abîmé empêche donc de la remplacer.
- **Effet pour le médecin** : la page de l'identité est en erreur. L'accusé de lecture ne part pas (`MdnService.cs:80`). Les messages partent avec la seule adresse, sans le nom.
- **Gravité** : mineur
- **Fréquence** : rare
- **Issue** : registre
- **Rejeu** : graine 30000021

Rare pour la même raison qu'E5. Choix inconnu : 30000039. L'erreur de lecture et le remplacement impossible sont exécutés ;
l'accusé et l'envoi sont lus dans le code.

## Observation hors règles

**Texte faux** (décision Q1). La description de `ai_pipeline` dit : « Éteint, le résumé est indisponible et aucun traitement IA n'a
lieu. » C'est inexact : la conversation IA, l'aide à la rédaction et la recherche sémantique marchent toujours. Sites :
`src/Application/Constants/FeatureFlags.Descriptions.cs:34` et `docs/feature-flags.md:16`. Effet : la personne qui coupe la fonction
croit avoir arrêté toute l'IA. Aucune fiche d'aide ne le dit.

## Tests à ajouter

L'épreuve juge l'application ; cette partie juge les **tests existants**.

**Stryker** (5.2.0, 16 min 42, méthodes du périmètre, tests unitaires seuls) :

| Fichier | Erreurs vues | Non vues | Score |
|---|---|---|---|
| `SseSubscriberPreferences.cs` | 13 | 0 | 100 % |
| `AiTaggingRecoveryService.cs` | 18 | 0 | 100 % |
| `MessageTracking.cs` | 13 | 0 | 100 % |
| `OverdueRule.cs` | 17 | 1 | 94,4 % |
| `MailboxAgingThresholdsRule.cs` | 31 | 3 | 91,2 % |
| `MailboxTrackingService.cs` | 20 | 2 | 90,9 % |
| `AssistantAccessRule.cs` | 7 | 1 | 87,5 % |
| `MailboxAgingThresholdsService.cs` | 5 | 1 | 83,3 % |
| `SettingsController.cs` | 7 | 2 | 77,8 % |
| `NotificationPreferencesFilter.cs` | 16 | 5 | 76,2 % |
| `AssistantAccessService.cs` | 5 | 2 | 71,4 % |
| `UserSettingsRepository.cs` | 15 | 23 | 39,5 % |
| `AssistantController.cs`, `MailboxSenderIdentityController.cs`, `MailboxSenderIdentityService.cs`, `AssistantAccessRepository.cs`, `MailboxAgingThresholdsRepository.cs`, `MailboxTrackingRepository.cs` | 0 | 90 | 0 % |

Le 0 % ne dit rien : ces fichiers n'ont pas de test unitaire, seule l'intégration les joue, et Stryker ne la joue pas.

Huit erreurs non vues ont été retenues pour leur effet métier et rejouées avec les sept sabotages contre les tests existants,
**intégration comprise** : 7 défauts sur 15 sont vus. Les huit autres ne font rougir aucun test :

| Défaut | Test à ajouter | Effet si le code casse |
|---|---|---|
| **R2** | en « Lecture seule », un POST par l'assistant est refusé et rien ne change (`AssistantAccessGuardMiddleware.cs`) | l'assistant modifie des données ; le test existant n'essaie qu'une suppression |
| **R4** | tous les réglages posés hors de leur défaut, un seul changé : les autres restent (`UserSettingsRepository.cs:223`) | un choix retombe à son défaut sans signal |
| **R5** | le niveau de l'un n'est jamais servi à l'autre, cache compris (`AssistantAccessRepository.cs:23`) | l'assistant d'un délégataire hérite de l'accès du titulaire |
| **R6** | un niveau inconnu en base vaut « Désactivé » (`AssistantAccessRepository.cs:83`) | une valeur future ouvre un accès |
| **S2** | les choix d'avis relus du cache sont ceux de la personne (`UserSettingsRepository.cs:111`) | ses choix d'avis disparaissent à la seconde lecture |
| **S4** | dans une boîte sans titulaire, un membre règle l'identité (`MailboxSenderIdentityService.cs:74`) | plus personne ne peut la changer |
| **S5** | un accès retiré à l'assistant est refusé dès la requête suivante, cache compris (`AssistantAccessRepository.cs:78`) | l'assistant garde l'accès 30 s |
| **S6** | une identité changée est relue aussitôt, cache compris (`UserSettingsRepository.cs:220`) | l'ancien nom part encore pendant 5 min |

Les huit tests, tous d'intégration (10 cas), sont dans `ReglagesTestsVerts.cs.txt` : verts sur le code sain, chacun rouge sur son
défaut (le défaut S4 fait aussi rougir le test S6). La liste complète des erreurs non vues est dans `mutants.md`.

Contrôle sur les suites entières, les défauts restants posés ensemble : aucun rouge sur `domain` (432 tests), `application` (5 271),
`infrastructure` (799) et `api` (1 600). L'intégration (1 951 passés, 19 ignorés) a 5 rouges, tous dus à S3, S7 ou S8.

**Cause commune de quatre manques (R5, S2, S5, S6)** : le banc d'intégration remplace le cache par un substitut sans mémoire. Un réglage
périmé ou partagé par le cache n'y paraît jamais.

**Tests des constats** : `ReglagesTestsRouges.cs.txt`, huit tests d'intégration (20 cas), tous rouges sur le code actuel. Chacun porte le
numéro du constat qu'il prouve, de E1 à E7, et passera au vert avec son correctif. L'avis de biologie retenu (E5) et l'accusé de
lecture (E7) n'y ont pas de test propre. Le fichier se compile avec celui des tests verts. Aucun des deux n'est dans api-mail.

## Limites

- Les sept graines « Rejeu » et 30000029 ont été rejouées : même écart à chaque fois. Les autres graines citées ne l'ont pas été.
- Les écrans ne sont pas joués : leurs effets sont lus dans le code des clients.
- Le cache réel ne sert que les réglages, l'identité et le niveau de l'assistant. Le reste du banc garde un substitut.
- Flagsmith, le fournisseur d'IA, le registre commun et le service de conversation sont simulés. La mise à jour des interrupteurs par
  Flagsmith n'est pas éprouvée.
- R7 : la bascule d'un jour de retard n'a été vue que par les calculs purs ; les gestes tombent rarement sur la limite d'un jour.
- Le client Blazor n'a été lu que pour l'appel d'E1 et ses choix de réglages.
- Les autres erreurs non vues par Stryker n'ont pas été rejouées. Elles restent sans verdict (`mutants.md`).
- graphify est absent de cette machine : la carte a été faite par lecture du code.

## Ce que la campagne apprend sur la méthode

- **L'outil dit « PAS VU » à tort quand la règle a déjà des écarts.** R1, R3 et R6 : il compare deux totaux sur 60 s et 40 s. Le genre
  nouveau est pourtant là. Comparer les genres dans `epreuve.py` éviterait cette lecture à la main.
- **Un sabotage qui ne compile pas reste dans `src/`** et fausse les suivants. Vérifier la compilation avant le tir.
- **Un vert peut venir d'un état trop rare.** Le premier sabotage de R2 n'a pas été vu : l'assistant était presque toujours
  « Désactivé ». Faire choisir le niveau juste avant l'acte a suffi, et a rendu E2 régulier.
- **Mutation d'`Application`** : `epreuve.py` joue la suite entière et a dépassé 25 min. Un lanceur local ne joue que les classes liées,
  comme `/mutation`, et passe en moins de 17 min. L'outil gagnerait à faire de même.
- **Filet** : l'intégration proche coûte 8 min par défaut. Poser d'abord tous les défauts ensemble sur les suites entières (19 min, trois
  lots en parallèle), puis ne rejouer un par un que les rouges, aurait coûté bien moins.
