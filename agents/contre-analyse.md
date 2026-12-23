# Contre-analyse d'une fiche BugHunter

> Décision humaine du 2026-12-23. BugHunter découvre et relit ses défauts avec le même modèle (Codex, sur deux VM).
> Ses défauts de code sont réels, mais ses fiches se trompent souvent sur la probabilité, l'effet pour le médecin ou
> la portée : sur 9 fiches examinées, 3 justes, 5 corrigées (587, 588, 597, 599, 600), 1 doublon (590). L'objectif
> de l'humain : **un défaut qu'un médecin pourrait remonter au support**, pas un cas limite. Claude, un autre modèle,
> relit donc chaque fiche avant qu'elle parte en cycle.

## Quand

- **Automatiquement**, par `/start` (étape 1b), pour toute task dont l'en-tête porte `**Origine**: BugHunter BH-…` et
  qui n'a pas encore de champ `**Contre-analyse**:` (`Tools/contre-analyse/gate.py check` rend 3).
- **À la main** : `/contre-analyse {task-id}`, ou `/contre-analyse --toutes` (toutes les `todo-*` BugHunter sans
  champ, une par une).
- `--refaire` : refait la contre-analyse d'une fiche qui en a déjà une (le champ est remplacé, la section datée ajoutée).

## Principe

La fiche est une **affirmation à réfuter**, pas une conclusion à reformuler. Ne reprends ni la gravité ni l'impact de
Codex sans les avoir vérifiés dans le code. Le défaut de code est presque toujours réel : la question est de savoir
**qui le rencontre, combien de fois, et ce qu'il voit**.

## Étapes

0. `Tools/timing/step.sh start --task {task-id} --step contre-analyse`.
1. Lire la fiche entière, sa preuve automatisée et son `## Analyse technique`. Lire le code cité sur `origin/develop` du
   dépôt (le SHA de la preuve peut être ancien : un correctif peut être passé entre-temps, le dire).
2. **Q1 — Le déclencheur est-il réaliste ?** Nommer la condition exacte (donnée d'entrée, geste, panne, concurrence).
   Remonter le chemin depuis son origine réelle (enveloppe IMAP, action du médecin, service externe) et vérifier qu'il
   existe. Chercher la donnée quand c'est possible : **comptages seulement**, en lecture seule, sur une base de dev
   disponible (MCP `postgresql` sur le poste, base e2e sur une VM). Jamais une ligne copiée, jamais une donnée de santé
   dans la fiche. Sinon, raisonner sur la norme ou le contrat (RFC, ANS) et le dire. Conclure par une **fréquence** :
   - **courant** : parcours nominal, quotidien ;
   - **occasionnel** : panne passagère, session expirée, deux postes, délégation, volumétrie forte ;
   - **rare** : donnée hors norme, course de quelques millisecondes, double panne ;
   - **théorique** : aucune entrée réelle connue ne le déclenche.
3. **Q2 — Quel est l'effet réel à l'écran ?** Lire le code du client qui consomme la route : `client-angular`
   (MCP `serena-angular`), `client-mobile` (`Client/Mobile`). Écrire ce que voit le médecin, fichier et ligne à
   l'appui. Un effet « pourrait » de la fiche qui n'est pas dans le code client est retiré ou noté « non vérifié ».
4. **Q3 — Le même défaut est-il juste à côté ?** Chercher la même cause ailleurs : autres routes, autres appelants,
   autres codes d'erreur, autre client (MCP `serena-apimail`, `find_referencing_symbols` ; sinon `git grep`). Les sites
   de même cause entrent dans le périmètre de la fiche : une task par cause, pas par symptôme (leçon de 600 : EML, PDF
   et impression, en 503, 401 et 403).
5. **Q4 — Le correctif touche-t-il un chemin sensible ?** Contrat d'erreur interprété par les clients (un 401 peut
   déclencher un rafraîchissement ou une déconnexion), SQL optimisé pour la performance (expressions conçues pour une
   jointure, task-499), concurrence et IMAP (UIDPLUS ou non), trace d'audit (règle 14), migration (règle 7c). Écrire la
   précaution dans `## Pistes de correction`.
6. **Q5 — Le test fourni est-il fragile ?** Réflexion sur un champ privé, double de la couche qu'il prétend vérifier,
   données en mémoire seulement. Rappeler dans la fiche que **la preuve BugHunter est une preuve, pas le test de
   non-régression** : `/develop` écrit le sien par la surface publique, et en intégration dès qu'un endpoint est
   atteint (règle 1b).
7. **Gravité, puis issue.** Revoir la gravité avec la grille de BugHunter (critique, majeur, mineur, cosmétique ;
   jamais de surclassement sans preuve). Puis `python Tools/contre-analyse/gate.py matrix {gravité} {fréquence}` :

   | | courant | occasionnel | rare | théorique |
   |---|---|---|---|---|
   | **critique** | task | task | task | humain |
   | **majeur** | task | task | humain | registre |
   | **mineur** | task | task | registre | registre |
   | **cosmétique** | task | registre | registre | registre |

   Vérifier aussi les doublons : tasks `todo`, `wip`, `review`, `done`, `archived`, et le registre
   `Docs/audits/bughunter-registre.md`.
8. **Verdict**, en tête du champ :
   - `développer` : issue « task », fiche juste ;
   - `élargie` : issue « task », fiche corrigée (titre, impact, périmètre, critères, DoD, recette). Un titre changé
     se renomme par `Tools/tasks/task-file.sh name` puis `git mv`, identifiant conservé ;
   - `à trancher` : issue « humain » ;
   - `registre` : issue « registre » ;
   - `doublon de task-NNN` ;
   - `écarter` : le défaut est réfuté sur le code actuel (déjà corrigé, contrat mal lu).
9. **Écrire dans la fiche** (Python, `newline=''` : les task files sont en CRLF ; chaque ancre vérifiée unique) :
   - sous `**Origine**:`, le champ `**Contre-analyse**: {verdict} — {AAAA-MM-JJ} ({gravité}, {fréquence})` ;
   - avant `## Titre`, une section `## Contre-analyse ({AAAA-MM-JJ})` : les cinq réponses avec leurs preuves
     (fichier:ligne, comptages), la gravité, la fréquence, l'issue de la matrice et le verdict ;
   - pour `élargie`, les sections corrigées elles-mêmes.
10. **Verdict qui retient la task** (`à trancher`, `registre`, `doublon`, `écarter`) : écrire `questions/{task-id}.md`
    avec l'outil Write (le hook notifie). Contenu court : verdict, raison en deux phrases, et la décision attendue.
    L'humain ajoute au champ `; décision humaine du {AAAA-MM-JJ} : développer` (la task part en cycle),
    `: registre` ou `: écarter`. Pour `registre` ou `écarter` décidés, à la demande de l'humain : ligne au registre
    `Docs/audits/bughunter-registre.md` (BH, titre, gravité, fréquence, raison, date ; créé s'il manque), puis
    `git rm` du task file. BugHunter ne republie jamais une anomalie déjà publiée.
11. Pousser : `Tools/lanes/lane.sh sync "chore(contre-analyse): {task-id} — {verdict}" {task file} [questions file]`.
12. `Tools/timing/step.sh end --task {task-id} --step contre-analyse --status ok --note "{verdict}, {gravité}, {fréquence}"`.

## Règles

- Lecture seule sur le code. Aucune modification de la preuve automatisée (le diff reste celui que BugHunter a vu
  rouge), aucune de `Tools/bughunter`.
- Données : comptages seulement, jamais une valeur, jamais rien vers un service externe.
- Une contre-analyse n'écrit pas de correctif et ne choisit pas pour l'humain : elle recommande, la porte retient.
- Appelée par `/start` : un verdict `développer` ou `élargie` rend la main à `/start` dans le même tour, sans rapport
  intermédiaire (règle 13). Un verdict qui retient est un arrêt légitime : décision humaine requise.

## Mesure (règle d'or 5)

Le journal porte la note de chaque contre-analyse (verdict, gravité, fréquence). On suit la part des fiches
`développer` sans retouche, la part des fiches retenues, et la part des tasks BugHunter mergées sans changement de
fiche. Le jour où BugHunter fait lui-même cette relecture à la source (V4), la porte se retire si elle ne retient plus
rien (règle d'or 6).
