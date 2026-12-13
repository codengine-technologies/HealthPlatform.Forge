# Codex dans HealthPlatform.Forge

## Au début de chaque session

1. Lis intégralement [CLAUDE.md](CLAUDE.md) en UTF-8 avant de travailler.
   C'est la référence commune de la forge. Découpe la lecture en blocs si
   la sortie est tronquée. Un lien Markdown seul ne charge pas son contenu.
2. Relis ce fichier de référence s'il change, notamment après la synchronisation
   du plan de contrôle. Consulte les conventions applicables dans
   `conventions/` avant de coder ou de relire des changements.
3. Réponds en français et respecte les formats de rapport de la forge.
   La lecture des consignes ne déclenche aucune tâche.

## Interpréter une demande

- Pour une commande de forge demandée en conversation, par exemple
  « exécute la commande de forge /status », lis le fichier correspondant
  dans [.claude/commands/](.claude/commands/) puis les documents qu'il
  désigne. Utilise uniquement les commandes présentes dans ce répertoire.
  Les playbooks sont dans [agents/](agents/). Leur nom peut différer de la
  commande, par exemple `/tech-writer` utilise `agents/technical-writer.md`.
- Quand une procédure Claude demande d'appeler une étape de forge via
  `Skill`, lis et applique la procédure de l'étape suivante avec ses
  arguments et son contexte. Respecte les conditions de passage, les
  reprises et les arrêts prévus. N'assimile pas un outil natif de Claude
  à une commande de forge s'il n'existe pas de procédure correspondante.
- Distingue `/start` (une tâche), `/forge` (backlog et E2E par tâche) et
  `/pilote` (uniquement les tâches désignées sur les VM). Ne remplace
  jamais une commande par une autre pour pallier un outil absent.

## Exécution et preuves

- La racine versionne le plan de contrôle. Vérifie la racine Git effective
  de chaque dépôt applicatif avant d'y agir. Utilise les outils de la
  forge pour les fichiers de tâches, les réservations, la synchronisation,
  les mesures et les validations. Préserve les modifications en cours.
- Les hooks de `.claude/settings.json` ne prouvent pas qu'une protection
  fonctionne dans Codex. Avant une opération protégée, vérifie que le
  contrôle correspondant s'applique réellement à l'outil utilisé.
  Respecte les restrictions du poste Orca, les fichiers gelés, les dépôts
  exclus et les branches protégées, y compris dans les dépôts imbriqués.
- Si un outil manque, applique le repli documenté. Si un contrôle obligatoire
  reste impossible, signale le blocage selon la procédure de la forge.
  Distingue toujours les vérifications exécutées, les preuves réutilisées,
  les étapes différées et celles qui restent à faire.
- Le merge des PR appartient à l'humain après validation de la user story
  complète. Ne déclenche jamais de merge de PR autonome. Toute modification
  de la chaîne doit être relue par l'humain avant son envoi.
