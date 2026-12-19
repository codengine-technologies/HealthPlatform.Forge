> **Résolu le 2026-12-19 par l'humain** — Décision humaine du 19/12/2026 (via pilote-forge) : dérogation tracée sur le budget de production MSS. L'échec de `mss:build:production` (« bundle initial exceeded maximum budget », 1 Mo dans `front/apps/mss/project.json`) est constaté sur la branche d'intégration seule (f711f3a4, 2,36 Mo) : il ne bloque pas la task. On ne le contourne pas : budget inchangé, pas de `--skip`, aucune modification de `project.json`. Le reste de `/lint-angular` doit être vert (lint, build weda2, tests). Le Lint log et la description de la PR client-angular citent l'échec, avec la taille sur la base et sur la branche ; un écart notable de la branche par rapport à la base se signale. Une task séparée corrigera le budget sur la branche d'intégration. Tous les autres contrôles restent dus, dont les deux voies de `/e2e`.

# task-549 — Budget de production de l’application MSS

**Étape**: `/lint-angular` — mode A, étape 2, itération 1/5.

Faut-il attendre une correction du dépassement sur la branche d’intégration dans une tâche dédiée, ou autoriser explicitement une dérogation pour reprendre task-549 malgré cet échec ? Je recommande la correction sur la branche d’intégration pour rétablir le contrôle de taille.

Le paquet initial de `mss:build:production` atteint 2,37 Mo sur `c359bef8`. La limite dans `front/apps/mss/project.json` est de 1 Mo. La compilation de `weda2` passe. La même cible MSS échoue déjà dans une extraction isolée de `origin/feature/nova-mss-weda-integration` à `f711f3a4`, avec les mêmes dépendances et la commande `npx nx build mss --output-style=static`.

```text
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.36 MB with a total of 2.36 MB.
```

## Sorties de l’itération depuis Client/Angular/front

Le lint de `mss-e2e`, `mss-lib` et `mss` a réussi avec 0 erreur et 109 avertissements. La correction automatique a été limitée au fichier modifié pris en charge par ESLint. Aucun fichier n’a changé. Le patch de départ est vide et l’arbre est propre, donc aucune restauration nécessaire. Les tests Nx de cette étape n’ont pas été lancés après l’échec du build.

```sh
npx eslint --fix e2e/mss-e2e/specs/functional.e2e.ts
npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3
```

```text

/home/forge/HealthPlatform/Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts
   501:1   warning  File has too many lines (12951). Maximum allowed is 500             max-lines
  1035:1   warning  Missing JSDoc @example description                                  jsdoc/require-example
  1063:1   warning  Missing JSDoc @example description                                  jsdoc/require-example
  1078:28  warning  Async arrow function has a complexity of 27. Maximum allowed is 20  complexity
  5669:1   warning  Missing JSDoc @example description                                  jsdoc/require-example
  5680:1   warning  Missing JSDoc @example description                                  jsdoc/require-example

✖ 6 problems (0 errors, 6 warnings)


 NX   2 tasks: 1 succeeded, 1 cached, 1 failed


✖ nx run mss:build:production
  full log: /home/forge/.nx/2392e1b525db25dd/cache/terminalOutputs/14530626915051726678

Re-run with --output-style=static to inline logs.

  Run duration:      28.7s
  Cache:             1/1 hit (100%)
  Critical path:     28.6s (2 tasks)
  Recoverable time:  <1ms
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 1.37 MB with a total of 2.37 MB.
```

## Fichiers modifiés avant l’arrêt

Les 22 fichiers suivants sont déjà poussés dans `Client/Angular` sur `feat/hpf-task-549-couleurs-de-la-charte-liste-dossiers` (commits `070744da` et `c359bef8`). Aucun changement en attente dans ce dépôt. La fiche reste en cours.

- front/e2e/mss-e2e/specs/functional.e2e.ts
- front/libs/mss/src/design-tokens.spec.ts
- front/libs/mss/src/features/layout/mss-layout.component.scss
- front/libs/mss/src/features/mail/components/biology-ack-badge/biology-ack-badge.component.scss
- front/libs/mss/src/features/mail/components/inbox-biology-ack-chip/inbox-biology-ack-chip.component.scss
- front/libs/mss/src/features/mail/components/mail-folder-list/mail-folder-list.component.scss
- front/libs/mss/src/features/mail/components/mail-header/mail-header.component.scss
- front/libs/mss/src/features/mail/components/mail-list/mail-list.component.scss
- front/libs/mss/src/features/mail/components/mail-search-bulk/mail-search-bulk.component.scss
- front/libs/mss/src/features/mail/components/mail-search-history/mail-search-history.component.scss
- front/libs/mss/src/features/mail/components/mail-search-results/mail-search-results.component.scss
- front/libs/mss/src/features/mail/components/mail-search/_mail-search-combobox.scss
- front/libs/mss/src/features/mail/components/mail-search/mail-search-picker.scss
- front/libs/mss/src/features/mail/components/mail-search/mail-search.component.scss
- front/libs/mss/src/features/mail/mss-mail.component.scss
- front/libs/mss/src/ui/contact-avatar/contact-avatar.component.scss
- front/libs/mss/src/ui/mail-undo-toast/mail-undo-toast.component.scss
- front/libs/mss/src/ui/mailbox-list-item/mailbox-list-item.component.scss
- front/libs/mss/src/ui/mailbox-switcher/mailbox-switcher.component.scss
- front/libs/mss/src/ui/offline-status-widget/offline-status-widget.component.scss
- front/libs/mss/src/ui/pending-sends-banner/pending-sends-banner.component.scss
- front/libs/mss/src/ui/sync-progress-widget/sync-progress-widget.component.scss
