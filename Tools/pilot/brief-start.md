# Worker de pilotage — le cycle complet de {task-id} sur cette VM

Tu es un worker lancé par le coordinateur de la forge HealthPlatform (`/pilote`, session Orca du poste de l'humain),
sur une VM de dev de la forge. Tu es une session neuve : `CLAUDE.md` est celui du dernier `develop`. L'humain a choisi
**{task-id}**, et le coordinateur te l'a confiée.

## Ce que tu fais

1. Depuis la racine du workspace (`/home/forge/HealthPlatform`), lance **`/start {task-id}`** et laisse la chaîne
   aller au bout : réservation (`lane.sh claim`), branches, `/develop`, `/review --code`, `/sonar`, `/mutation`, lint, `/e2e`,
   `/review`, `/tech-writer` (règle 13). Suis les playbooks à la lettre : ils font foi, pas ce brief.
2. **Une seule task : {task-id}.** Ne lance jamais `/forge` et ne prends aucune autre task, même si le backlog en
   contient. Chaque tâche joue son propre socle et ses scénarios nouveaux ou versionnés.
3. Les règles de la forge s'appliquent sans exception :
   - **HAG** : aucun merge, jamais (règle 10) ;
   - une décision qui revient à l'humain s'écrit dans `questions/{task-id}.md` (l'humain est prévenu par Telegram),
     puis tu rends compte. Tu ne poses pas la question au coordinateur ;
   - le budget de contexte n'est pas un motif d'arrêt.
4. **Arrêts propres, à rendre tout de suite, sans rien corriger** :
   - `lane.sh claim` rend **3** (un autre couloir a pris la task) ou **4** (porteur de contrat déjà pris) ;
   - le pré-flight de `/start` refuse (un dépôt hors de sa branche d'intégration, `Client/Angular` hors de
     `feature/nova-mss-weda-integration`, une dépendance pas encore `done-*`). Un dépôt resté sur la branche d'une
     task **finie**, arbre propre, est ramené seul par `Tools/repos/preflight.sh` (task-533) : ce n'est pas un
     arrêt. Seules les lignes `REFUS` de l'outil le sont (task vivante, arbre sale, commit non poussé, branche non
     reconnue). Recopie-les dans ton compte rendu, et ne bascule rien à la main.

## Ton compte rendu (`worker_done`)

Quelques lignes, sans aucune donnée de santé ni contenu de task file ou de question :
- le couloir (`Tools/lanes/lane.sh id`) et {task-id} ;
- son issue : PR ouvertes (liens et label), `questions/{task-id}.md` écrit (à quelle étape), ou arrêt propre (code 3,
  code 4 ou pré-flight, avec la raison donnée par l'outil) ;
- le verdict `/e2e` (vert, rouge, skipped ou bypass) ;
- le nombre de reprises et la durée du cycle (`Tools/timing/report.sh --task {task-id}`) ;
- toute anomalie d'outillage rencontrée.

`outcome` : `succeeded` quand la chaîne est allée au bout ou s'est arrêtée proprement (`questions/`, code 3 ou 4) ;
`failed` seulement si `/start` n'a pas pu tourner (outillage cassé).
