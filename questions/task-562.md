> **Résolu le 2026-12-20 par l'humain** — Décision humaine du 20/12/2026 (via pilote-forge) : dérogation limitée si le dépassement est identique, plus une task dédiée. Compare sur forge-2 le build de production de prescription sur la branche d'intégration seule (`origin/feature/nova-mss-weda-integration`, copie jetable) et sur la branche de task-562. Si le dépassement est identique : dérogation tracée pour ce seul échec (`prescription:build:production`), budget inchangé (`apps/prescription/project.json` non modifié), aucun contournement ni `--skip` ; le Lint log et la description de la PR client-angular citent l'échec avec la taille sur la base et sur la branche ; le reste de `/lint-angular` doit être vert, et tous les autres contrôles restent dus, `/e2e` compris. Rédige aussi avec /po une task dédiée au budget de production de prescription sur la branche d'intégration (`**Repos**: client-angular`, cause et remède laissés à /develop, mesure avant/après dans la DoD, changer le budget seulement sur décision humaine), pousse-la avec `lane.sh sync` et donne son numéro dans ton compte rendu ; ne la lance pas. Si la branche aggrave le dépassement : blocage maintenu, arrête-toi et rends compte.

# task-562 — /lint-angular bloqué par le budget de production de prescription

Le 20 décembre 2026 sur forge-2, l’itération 1 de l’étape 2 échoue au build des projets affectés.

## Décision demandée

Faut-il attendre une correction du budget de prescription ou autoriser une dérogation limitée à cet échec si le même dépassement est reproduit sur la branche d’intégration seule ?

Je recommande de comparer d’abord les deux builds de prescription sur la même VM. Si le dépassement est identique, traiter prescription séparément et documenter toute dérogation dans la PR. Si la branche l’aggrave, conserver le blocage. Aucun seuil ni périmètre de build n’a été modifié.

## Preuves

Depuis `Client/Angular/front`, `npx nx affected -t build --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3 --output-style=static` sort en 1. weda2 (cache), mss (758,89 ko), dmp et ins passent. Seule prescription échoue.

```text
> nx run prescription:build:production
Initial total |   1.40 MB |               270.54 kB
✘ [ERROR] bundle initial exceeded maximum budget. Budget 1.00 MB was not met by 395.79 kB with a total of 1.40 MB.
```

Le seuil est défini dans `apps/prescription/project.json:40`. Le graphe Nx de prescription ne contient que prescription, prescription-lib, shared et teleski-lib. Aucun de ces projets ne change. Le diff contient la configuration Stylelint à la racine de front, ce qui élargit la sélection des projets affectés. La taille sur l’intégration seule n’a pas été mesurée.

ESLint sur les trois projets MSS donne les résultats suivants.

```text
mss       ✔ All files pass linting
mss-lib   ✖ 57 problems (0 errors, 57 warnings)
mss-e2e   ✖ 52 problems (0 errors, 52 warnings)
```

La commande ciblée `npx eslint --fix stylelint.config.mjs` sort en 0 sans modifier de fichier. Patch avant lint et diff après lint vides, rien à restaurer. Le build weda2 et les 13 cibles de `npm test` étaient verts dans /develop. Stylelint passe sans erreur. Revue anticipée APPROVED. Tests affectés avec couverture, second lint et /e2e non joués après cet échec.

## État

La tâche reste en wip. Seul client-angular est concerné, branche `feat/hpf-task-562-mesures-de-la-charte-lot-1-liste` poussée à `ca2b4462`, base `c36ec06e`. Aucune PR. Aucun fichier modifié par le lint. Fichiers du commit sous `front/` ci-dessous.

- `libs/mss/project.json`
- `libs/mss/src/features/layout/mss-layout.component.scss`
- `libs/mss/src/features/mail/components/biology-ack-badge/biology-ack-badge.component.scss`
- `libs/mss/src/features/mail/components/inbox-biology-ack-chip/inbox-biology-ack-chip.component.scss`
- `libs/mss/src/features/mail/components/mail-folder-list/mail-folder-list.component.scss`
- `libs/mss/src/features/mail/components/mail-header/mail-header.component.scss`
- `libs/mss/src/features/mail/components/mail-list/mail-list.component.scss`
- `libs/mss/src/features/mail/components/mail-search-bulk/mail-search-bulk.component.scss`
- `libs/mss/src/features/mail/components/mail-search-history/mail-search-history.component.scss`
- `libs/mss/src/features/mail/components/mail-search-results/mail-search-results.component.scss`
- `libs/mss/src/features/mail/components/mail-search/_mail-search-combobox.scss`
- `libs/mss/src/features/mail/components/mail-search/mail-search-picker.scss`
- `libs/mss/src/features/mail/components/mail-search/mail-search.component.scss`
- `libs/mss/src/features/mail/mss-mail.component.scss`
- `libs/mss/src/ui/contact-avatar/contact-avatar.component.scss`
- `libs/mss/src/ui/mail-undo-toast/mail-undo-toast.component.scss`
- `libs/mss/src/ui/mailbox-list-item/mailbox-list-item.component.scss`
- `libs/mss/src/ui/mailbox-switcher/mailbox-switcher.component.scss`
- `libs/mss/src/ui/offline-status-widget/offline-status-widget.component.scss`
- `libs/mss/src/ui/panel-splitter/panel-splitter.component.scss`
- `libs/mss/src/ui/pending-sends-banner/pending-sends-banner.component.scss`
- `libs/mss/src/ui/sync-progress-widget/sync-progress-widget.component.scss`
- `stylelint.config.mjs`
