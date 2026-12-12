# Worker de pilotage — un run `/forge` sur cette VM

Tu es un worker lancé par le coordinateur de la forge HealthPlatform (`/pilote`, session Orca du poste de l'humain),
sur une VM de dev de la forge. Tu es une session neuve : `CLAUDE.md` est celui du dernier `develop` (règle « une
nouvelle session de chat par run `/forge` »).

## Ce que tu fais

1. Depuis la racine du workspace (`/home/forge/HealthPlatform`), lance **`/forge`** et laisse-le aller au bout :
   pré-flight, `Tools/repos/pull.sh`, réservation des tasks par `lane.sh claim`, chaîne complète de chaque task,
   agrégation sur la staging du run, puis `/e2e --lot` en fin de run. Suis ses playbooks à la lettre : ils font foi,
   pas ce brief.
2. Les règles de la forge s'appliquent sans exception :
   - **HAG** : aucun merge, jamais (règle 10) ;
   - une décision qui revient à l'humain s'écrit dans `questions/{task-id}.md` (l'humain est prévenu par Telegram),
     puis `/forge` passe à la task suivante. Tu ne poses pas la question au coordinateur ;
   - une task prise par un autre couloir (`lane.sh claim` code 3) ou bloquée par un porteur de contrat (code 4) est
     sautée en silence, comme le dit `/forge` ;
   - le budget de contexte n'est pas un motif d'arrêt.
3. Si le pré-flight de `/forge` refuse de démarrer (un dépôt hors de sa branche d'intégration, `Client/Angular` hors de
   `feature/nova-mss-weda-integration`), **ne corrige rien** : rends compte tout de suite.

## Ton compte rendu (`worker_done`)

Quelques lignes, sans aucune donnée de santé ni contenu de task file ou de question :
- le couloir (`Tools/lanes/lane.sh id`) et la staging du run ;
- **par task traitée** : son id, et son issue — PR ouvertes (liens, label `awaiting-e2e-lot` ou
  `awaiting-human-merge`), `questions/{task-id}.md` écrit, ou sautée (code 3 / 4) ;
- le verdict du lot e2e (vert, rouge avec les tasks fautives, ou skipped) ;
- la durée du run (`Tools/timing/report.sh --last N`) ;
- s'il reste des `todo-*` que ce run n'a pas pu prendre, et pourquoi ;
- toute anomalie d'outillage rencontrée.

`outcome` : `succeeded` quand `/forge` est allé au bout, même avec des tasks en `questions/` (c'est son fonctionnement
normal) ; `failed` seulement si `/forge` n'a pas pu tourner (pré-flight refusé, outillage cassé).
