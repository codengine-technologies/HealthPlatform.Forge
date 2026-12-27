# Règles : recherche d'un message et ses critères (campagne 2026-12-27-recherche-filtres)

Révision d'api-mail : `1caffbf1`. Périmètre : la recherche dans un dossier ou une étiquette, avec des mots, des critères
ou les deux. Portes : lancer une recherche et afficher les suivants (`/search/semantic`), « Sélectionner tous les
résultats » (`/search/keys`), relire l'historique (`/search/history`).

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Un message qui contient tous les mots tapés est toujours trouvé, quels que soient les accents, la casse, la ponctuation, l'endroit où sont les mots et l'âge du message | task-439, « Accents, casse et ponctuation sans effet », « Tout l'historique » | écrite |
| R2 | Un critère ajouté aux mots garde tous les messages qui contiennent les mots et respectent le critère, même les plus anciens, et aucun autre | task-443, « Les critères se combinent entre eux et avec le texte (ET) » ; étendue aux plus anciens | proposée |
| R3 | En affichant les suivants jusqu'au bout, chaque résultat apparaît une fois et une seule, et « Sélectionner tous » désigne exactement ces messages | task-439, « page par page » ; task-448, « tous les résultats, y compris ceux qui ne sont pas encore affichés » | écrite |
| R4 | Un critère tapé (De, À ou Cc, Objet) se lit comme les mots de la recherche : accents, casse et espaces en trop sans effet | E022, RG-E022-01, écrite pour les mots ; étendue aux critères | proposée |
| R5 | Une réponse incomplète le dit, et « Aucun résultat » veut dire qu'il n'y en a aucun | commentaire de `SemanticSearchResultSet` : une recherche bornée « must say so » | écrite |
| R6 | Les messages qui contiennent tous les mots passent avant ceux qui n'en ont qu'une partie, et ceux-ci avant les résultats proches par le sens | task-439 et task-440 | écrite |
| R7 | Relancer une recherche depuis l'historique redonne les mêmes critères, et sur une boîte partagée chacun ne voit que ses propres recherches | task-443, « rejoués par l'historique » ; `SearchController`, « historique des recherches de la personne » | proposée |

## Générateur

Gestes, dans `mss.mail.integration.tests` : la vraie route HTTP, le vrai service et le vrai dépôt sur un PostgreSQL
jetable, une base par graine. Une boîte fabriquée de plusieurs centaines de messages au contenu connu, puis des milliers
de recherches tirées au hasard : mots, critères, dossier ou étiquette, pages, sélection complète. L'attendu vient de la
boîte fabriquée, jamais du code testé. L'historique (R7) s'éprouve à part, dans `mss.mail.application.tests`.

## Ce que les règles ne couvrent pas

- Les mots vides et les mots de deux lettres sont ignorés, et une recherche faite de ces seuls mots ne rend rien :
  décidé par task-439. Ce n'est pas compté comme un écart, sauf quand un critère est posé en plus.
- La qualité des résultats « proches » : le moteur de sens est simulé. On éprouve leur place et le respect des critères.
- L'ordre à l'intérieur d'un groupe (début de mot, mots côte à côte, date).
- Les écrans, la recherche de patients, celle de l'annuaire, et les filtres de la liste d'un dossier (non lus, à traiter,
  en retard), qui passent par d'autres routes.
