# conventions/aide.md — Écrire une fiche d'aide

> **Portée** : les fiches `Api/Mail/docs/aide/*.md`, livrées avec api-mail. Une IA répond au médecin avec elles seules.
> **Lu par** : `/develop`, avant de créer ou de modifier une fiche.
> **Alimenté par** : toute task ou revue qui trouve un défaut dans une fiche (règle d'or).
> **Origine** : task-630, et l'essai du 2026-12-29 (`Docs/audits/aide-ia/essai-2026-12-29/rapport.md`).

## Règles

1. **Un sujet du médecin par fiche**, pas un écran ni une task. Chaque sous-titre `##` est une question qu'il poserait, et
   finit par « ? ».
2. **L'état actuel seulement.** Ni historique, ni « désormais », ni numéro de task ou d'EPIC, ni terme de code (route, base,
   nom de composant).
3. **La vérité, même gênante** : une limite, un réglage sans effet, une différence entre web et mobile s'écrivent.
4. **Les libellés entre « guillemets », recopiés du code du client**, au caractère près. Un libellé composé à l'affichage se
   cite par sa partie fixe : l'acquittement « n'a pas été enregistré », jamais « L'acquittement … n'a pas été enregistré ».
5. **« Sur le web », « Sur le mobile »** dès que le geste, le chemin ou le nom diffère. Un nom propre à une application lui est
   toujours rattaché : « Sur le tableau de bord (« Accueil » sur le mobile) ».
6. **Ni image, ni donnée de santé, ni conseil médical, ni secret.** Les exemples sont fictifs.
7. **Documentation publiée** = les fiches de la version d'api-mail en service. Le merge humain vaut validation.
8. **Les vérifications de la QA restent dans `Docs/qa/`**, jamais dans une fiche (décision humaine du 2026-12-29).

## Format

```markdown
---
titre: Acquitter un résultat de biologie
resume: Une phrase, avec les mots que le médecin emploierait pour chercher.
applications: [web, mobile]
liees: [reglages]
scenarios: {E2E-BIO-001: 5}
---

# Acquitter un résultat de biologie

## Comment acquitter un compte rendu ?
```

- Nom de fichier : le sujet, en minuscules sans accent, mots séparés par `-`. Pas de sous-dossier.
- `applications` : `web`, `mobile` ou les deux. `liees` : noms de fichier sans extension, `[]` si aucune.
- `scenarios` : les scénarios que la fiche décrit, avec la version **lue au catalogue** (`Api/Mail/e2e/scenarios.yml`) ;
  `{}` si aucun.
- Le titre `#` reprend `titre` mot pour mot.
- Le test `HelpSheetTests` (api-mail) contrôle ce format, les fiches liées, les scénarios, et l'absence d'image et de numéro de
  task ou d'EPIC. Il ne contrôle ni la vérité ni les libellés.

## Avant de commiter

- Chaque affirmation est vérifiée **dans le code des deux clients**, sur leur branche d'intégration à jour
  (`origin/develop`, `origin/feature/nova-mss-weda-integration`), et dans api-mail pour une valeur par défaut ou une borne.
- Chaque libellé entre guillemets est cherché dans les deux clients. Absent du web, il est rattaché au mobile, et inversement.
- Pour un élément masqué, lire **toute** la condition d'affichage.

## Défauts trouvés

### condition-d-affichage-lue-en-entier — un élément masqué dans deux cas, décrit pour un seul
- **Piège** : la fiche disait le filtre « Bio à acquitter » masqué sur le mobile quand « À traiter » est actif. Le code le
  masque aussi avec « Pour moi » (`isServerFilteredInbox`).
- **Consigne** : suivre la condition jusqu'à sa définition, et citer tous ses cas.
- **Origine** : task-630. **Occurrences** : 1

### chemin-d-un-reglage-par-application — un même réglage, deux emplacements
- **Piège** : « Affichage de la liste » et « Seuils d'ancienneté » étaient cités sans dire où ils sont. Leur section n'est pas
  la même sur le web et sur le mobile.
- **Consigne** : donner la section de chaque application.
- **Origine** : task-630. **Occurrences** : 1
