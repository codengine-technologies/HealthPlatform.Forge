> **Résolu le 2026-12-20 par l'humain** (via pilote-forge) : synchronisation anticipée autorisée. Fusionner `origin/feature/nova-mss-weda-integration` (qui contient le correctif de task-555, `9adbb0a0`) dans la branche weda2 de task-556, puis revalider sur le code synchronisé : `/lint-angular` complet (build de production MSS compris), tests affectés, puis la suite du cycle, `/e2e` compris. Budget de 1 Mo inchangé, aucune dérogation. Consigner la synchronisation dans `**Synchronisations**`.

# task-556 — Synchroniser weda2 avant de relancer le build de production MSS

**Étape** : `/lint-angular`, itération 1 du 20 décembre 2026, couloir forge-1.

Autorisez-vous une synchronisation anticipée de la branche weda2 de task-556 avec `origin/feature/nova-mss-weda-integration` pour intégrer le correctif de task-555, puis une nouvelle validation sur le code synchronisé ? Je recommande cette solution en conservant le budget de 1 Mo.

La branche de tâche part de `65e4cc57`. La branche d’intégration a avancé à `58f71ae3` et contient désormais le correctif `9adbb0a0`, absent de la branche de tâche. La synchronisation normale en étape 8 de la revue finale intervient après ce contrôle bloquant. Aucune dérogation appliquée.

Depuis `Client/Angular/front`, sur `cdc59914`, code de sortie 1 :

```text
npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3
 NX   2 tasks: 1 succeeded, 1 cached, 1 failed
✖ nx run mss:build:production
Application bundle generation failed. [26.482 seconds] - 2026-12-19T23:14:44.751Z
▲ [WARNING] bundle initial exceeded maximum budget. Budget 500.00 kB was not met by 1.86 MB with a total of 2.36 MB.
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.36 MB with a total of 2.36 MB.
```

Aucun fichier modifié par le lint, aucun correctif à annuler. Les quatre cibles lint passent. Les tests affectés avec couverture ne sont pas lancés après cet échec. La suite complète de développement et la revue anticipée sont vertes sur le code avant synchronisation. Les deux voies de la porte /e2e restent à jouer.

---

> **Résolu le 2026-12-19 par l'humain** (via pilote-forge) : l'identifiant E2E-CONV-005 est déjà pris par task-545 (mergée le 19/12/2026, « Une réponse à soi-même actualise la seule ligne du fil ouvert dans la liste »). Le scénario demandé par la Definition of Done de task-556 devient **E2E-CONV-006** v1, au prochain identifiant libre, avec le contenu et les clients (mobile `requis`, angular `requis`) décrits dans la task. E2E-CONV-005 ne change pas.

# task-556 — Identifiant du scénario e2e

**Étape** : avant `/start`, relevé par le pilote le 19/12/2026.

La Definition of Done demande d'ajouter E2E-CONV-005 v1 dans `Api/Mail/e2e/scenarios.yml`, mais task-545 a déjà créé ce scénario sous cet identifiant.
