# todo-task-557.md — Couleurs de la charte, lot 4 : fiche patient et biologie

**Repos**: client-angular
**Couloir**: forge-4
**Dependencies**: task-549 (mergée : test « jetons définis »)
**Epic**: E029

> **Origine** : demande humaine du 2026-12-19, pendant la recette de task-549 : « crée toutes les tâches manquantes pour
> un alignement avec le design system ». Après les trois lots de `/mail` (task-549 mergée, task-550, task-551), la
> liste d'attente du test `libs/mss/src/design-tokens.spec.ts` gardait les pages hors `/mail`. Cinq tasks la vident :
> task-557 (fiche patient et biologie), task-558 (tableau de bord), task-559 (journal d'audit), task-560 (contacts),
> task-561 (réglages, signatures, modèles, gestion des boîtes, puis retrait de la liste d'attente).
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une taille de texte hors de l'échelle Weda s'arrondit vers le haut, pour la lisibilité.
> - 2026-12-19 : la barre de gauche d'une ligne sélectionnée est verte (`--ds-color-background-success-strong`), le
>   non-lu bleu Weda ; l'anneau de signaux prend les primitifs Weda lisibles (task-551, règle 6).
>
> **Ordre** (décision humaine du 2026-12-19) : task-550, task-551, task-557, task-558, task-559 et task-560 partent
> **en parallèle** ; aucun fichier de code n'est partagé entre elles. Seul partage : la liste `pendingMigration` de
> `libs/mss/src/design-tokens.spec.ts`, dont chacune retire ses lignes. Après chaque merge, les branches restantes y
> sont en conflit : la résolution garde les retraits des deux côtés (synchronisation, `**Synchronisations**`).
> task-561 part seule, après le merge des six autres : elle retire la liste d'attente.

## Objectif

En tant que médecin qui ouvre la fiche d'un patient dans weda2 (synthèse, antécédents, chronologie des documents, biologie), je veux qu'elle ait les couleurs, les tailles de texte et les contours du reste de Weda, **sans qu'aucune valeur anormale ou critique ne devienne moins visible**.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `58f71ae3`)

- **Les fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes | Liste d'attente |
  |---|---|---|---|---|---|---|
  | `features/patient/components/biology-timeline/biology-timeline.component.scss` | 35 | — | 15 | — | 17 | oui |
  | `features/patient/components/clinical-synthesis/clinical-synthesis.component.scss` | 11 | — | 18 | 1 | 7 | oui |
  | `features/patient/components/medical-document-modal/medical-document-modal.component.scss` | 25 | — | 3 | 2 | 9 | oui |
  | `features/patient/components/medical-history/medical-history.component.scss` | 17 | — | 13 | — | 8 | oui |
  | `features/patient/components/patient-card/patient-card.component.scss` | 14 | 1 | 2 | 4 | 8 | oui |
  | `features/patient/components/patient-search/patient-search.component.scss` | 18 | 1 | — | 2 | 8 | oui |
  | `features/patient/components/patient-timeline/patient-timeline.component.scss` | 23 | — | 1 | 3 | 6 | oui |
  | `features/patient/components/timeline-document-group/timeline-document-group.component.scss` | 24 | — | 9 | 2 | 13 | oui |
  | `features/patient/components/timeline-period-separator/timeline-period-separator.component.scss` | 2 | — | — | — | 1 | oui |
  | `features/patient/mss-patient.component.scss` | 3 | 5 | — | — | 2 | oui |
  | `ui/biology/biology.component.scss` | 29 | — | 6 | — | 13 | oui |
  | `ui/biology-value/biology-value.component.scss` | 3 | 1 | 11 | 18 | 5 | oui |
  | **Total (12 fichiers)** | **204** | **8** | **78** | **32** | **97** | |

- `ui/biology-value` porte les trois états d'une valeur de biologie en couleurs Tailwind en dur : vert `#22c55e` / `#16a34a`, ambre `#f59e0b` / `#d97706`, rouge `#ef4444` / `#dc2626`, et une barre de normalité en dégradé. Il est aussi affiché par le widget de biologie anormale du tableau de bord (task-558).
- `ui/biology` sert la fenêtre du document médical de la fiche patient.
- Les jetons inexistants s'affichent avec leur repli Tailwind (`#3b82f6`, `#6b7280`, `#e5e7eb`…) ou sans couleur du
  tout. Le piège est `jeton-ds-inexistant` de `conventions/angular.md`, bloqué depuis task-549 par le test
  « jetons définis », qui tolère encore les fichiers de la liste d'attente.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`, en reprenant celles de task-549 à task-551
   quand le même jeton y a déjà été remplacé. La famille d'état Weda s'appelle `error`, pas `danger`.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** (8, 10, 12, 14, 16, 18, 20, 24, 32, 40 px : `--ds-font-size-2xs` à `-4xl`) :
   chaque taille fixe, en px ou en `rem` (16 px le `rem`), devient un jeton `--ds-font-size-*`. Une taille hors
   échelle prend la valeur la plus proche ; à égale distance, la plus grande (décision humaine du 2026-12-18) :
   9 → 10, 11 → 12, 13 → 14, 15 → 16, 17 → 18, 22 → 24 px.
5. **Rien ne devient invisible** : un texte sur fond coloré (pastilles, compteurs, boutons, badges) garde un contraste
   d'au moins 4,5:1, un trait ou une icône porteuse de sens au moins 3:1. Un élément actif ou sélectionné garde son
   repère coloré.
6. **Signaux de biologie** (extension de la décision humaine du 2026-12-19 sur l'anneau, task-551 règle 6) : une valeur
   normale, anormale et critique restent trois états distincts. Chacun prend, dans sa famille Weda (`success`,
   `warning`, `error`), la nuance **la plus claire qui tient le contraste** sur le fond où elle est affichée (4,5:1 pour
   un texte, 3:1 pour un trait, un point ou une barre). Les jetons sémantiques d'état (`--ds-color-icon-warning`,
   `--ds-color-icon-error`) ne tiennent pas 3:1 sur blanc pour l'ambre : calcul de task-551. Les nuances retenues et
   leur contraste sont écrits dans le `## Develop log`. Un dégradé décoratif (barre de normalité) prend les mêmes
   nuances.
7. **La liste d'attente se vide** : les lignes des fichiers marqués « oui » sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
8. **Hors périmètre** : la mise en page (rien ne bouge de place), les libellés, le clavier, et les fichiers des autres
   tasks de la série.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 12 lignes du lot retirées de `pendingMigration` ; vu rouge sur un
      fichier du lot avant migration
- [ ] Dans les 12 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est trouvé
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la fiche d'un patient (recherche patient, puis ouverture).
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Recherche** : la liste des patients et la carte patient sont aux couleurs Weda.
2. **Chronologie** : groupes de documents, séparateurs de période et document médical ouvert en fenêtre : couleurs Weda.
3. **Biologie** : sur un patient qui a une valeur anormale et une valeur critique, les trois états (normal, anormal, critique) restent nettement distincts dans la chronologie de biologie, la synthèse et la fenêtre du document.
4. **Synthèse clinique et antécédents** : lisibles, mêmes couleurs que le reste de la page.
5. Comparer avec les captures d'avant : rien n'a bougé de place ; les textes de 13 px passent à 14 px.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — couleurs de l'écran, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune donnée affichée ne change.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées — aucun geste nouveau.
- **Interop CI-SIS** : non applicable — aucun document produit ni transformé.
- **Tracé PGSSI-S** : aucun acte nouveau, aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun. La signalisation des anomalies biologiques (HPRIM, CDA) reste portée par les mêmes données ; seule sa couleur change, à visibilité au moins égale (règles 5 et 6).
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.
