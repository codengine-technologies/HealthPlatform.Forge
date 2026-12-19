# todo-task-550.md — Couleurs de la charte, lot 2 : rédaction, conversation, assistant et fenêtres

**Repos**: client-angular
**Couloir**: forge-2
**Dependencies**: task-549 (mergée : elle pose le test « jetons définis » et sa liste d'attente)
**Epic**: E029

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot A, partie 2),
> validée par l'humain le même jour. Partie 1 : task-549 (liste, dossiers, ossature). Partie 3 : task-551 (détail du
> message, biologie, signaux). Rédigée le 2026-12-19 à la demande de l'humain, pendant la recette de task-549 : les
> numéros 550 et 551 étaient cités par task-549 et par `libs/mss/src/design-tokens.spec.ts`, sans task file.
>
> **Décisions humaines reprises** :
> - 2026-12-18 : une taille de texte hors de l'échelle Weda s'arrondit vers le haut (13 px → 14 px, 11 px → 12 px).
> - 2026-12-19 (recette de task-549) : la barre de gauche d'une ligne sélectionnée est verte
>   (`--ds-color-background-success-strong`), non lue comprise ; le non-lu reste bleu Weda. Ce lot ne touche pas la
>   ligne de message, mais ne doit pas réintroduire de vert ou de bleu Tailwind pour ces deux états.
>
> **Ordre** (décision humaine du 2026-12-19) : task-550, task-551, task-557, task-558, task-559 et task-560 partent
> **en parallèle** ; aucun fichier de code n'est partagé entre elles. Seul partage : la liste `pendingMigration` de
> `libs/mss/src/design-tokens.spec.ts`, dont chacune retire ses lignes. Après chaque merge, les branches restantes y
> sont en conflit : la résolution garde les retraits des deux côtés (synchronisation, `**Synchronisations**`).
> task-561 part seule, après le merge des six autres : elle retire la liste d'attente.

## Objectif

En tant que médecin qui rédige, converse avec un confrère ou interroge l'assistant dans la messagerie de weda2, je
veux retrouver les couleurs, les tailles de texte et les contours du reste de Weda. Aujourd'hui, la fenêtre de
rédaction, l'assistant et les fenêtres de la page affichent encore la palette Tailwind (bleu `#3b82f6`, gris
`#6b7280` / `#e5e7eb`…), parce que les jetons qu'ils appellent n'existent pas dans `@weda/design-system`.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-19, branche `feature/nova-mss-weda-integration` @ `a4225678`)

- **Les 13 fichiers du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`), avec leur compte dans
  `pendingMigration` :

  | Fichier | Jetons inexistants | Replis | Hex | `rgba()` | Tailles fixes |
  |---|---|---|---|---|---|
  | `features/mail/components/mail-compose/mail-compose.component.scss` | 46 | 89 | 11 | 11 | 2 |
  | `features/mail/components/mail-compose/mail-compose.component.ts` | 1 | — | — | — | — |
  | `ui/html-editor/html-editor.component.scss` | 9 | 15 | 1 | — | 4 |
  | `features/mail/components/ai-chat-panel/ai-chat-panel.component.scss` | 26 | 3 | 4 | — | 11 |
  | `features/mail/components/mail-conversation/chat-bubble.component.scss` | — | 1 | — | — | — |
  | `features/mail/components/duplicate-cleanup-dialog/duplicate-cleanup-dialog.component.scss` | 3 | 6 | 7 | 15 | 8 |
  | `features/mail/components/patient-attachment-dialog/patient-attachment-dialog.component.scss` | 15 | 6 | — | 2 | 8 |
  | `features/mail/components/manual-attachment-panel/manual-attachment-panel.component.scss` | 8 | — | — | — | 1 |
  | `features/mail/components/mail-assignee-picker/mail-assignee-picker.component.scss` | 1 | 2 | — | — | — |
  | `features/mail/components/weda-import/weda-import.component.scss` | — | 57 | 4 | 1 | — |
  | `features/mail/components/mail-list/mail-list.component.ts` | 1 | — | — | — | — |
  | `features/mail/services/mail-pending-delete.service.ts` | 1 | — | — | — | — |
  | `features/mail/services/mail-state.service.ts` | 2 | — | — | — | — |
  | **Total** | **113** | **179** | **27** | **29** | **34** |

- **Les fichiers `.ts`** portent les couleurs des messages d'erreur (toasts) : `backgroundColor:
  'var(--ds-color-background-danger-strong)'`. Ce jeton n'existe pas : la famille Weda s'appelle `error`
  (`--ds-color-background-error-strong`).
- **Tailles en `rem`** dans `duplicate-cleanup-dialog`, `patient-attachment-dialog`, `manual-attachment-panel` et
  `html-editor` (`0.78rem`, `0.85rem`, `1.05rem`…) : elles relèvent de la règle 4, à 16 px le `rem`.
- **`ui/html-editor` est partagé** : il sert aussi aux pages Signatures et Modèles. Son changement s'y verra.
- `mail-conversation.component.scss` et `chat-composer.component.scss` n'ont plus de dette depuis task-546.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`, en reprenant celle de task-549 quand le
   même jeton y a déjà été remplacé.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** : chaque taille fixe (px ou `rem`, à 16 px le `rem`) devient un jeton
   `--ds-font-size-*`. Une taille hors échelle prend la valeur la plus proche ; à égale distance, la plus grande
   (décision humaine du 2026-12-18) : **13 px → 14 px, 11 px → 12 px, 15 px → 16 px**.
5. **Rien ne devient invisible** : un texte sur fond coloré (bouton « Envoyer », bulles de la conversation, pastilles,
   message d'erreur) garde un contraste d'au moins 4,5:1. Le message de l'assistant et celui du médecin restent
   distincts, comme les bulles envoyées et reçues de la conversation.
6. **La liste d'attente se vide** : les 13 lignes du tableau sont retirées de `pendingMigration`
   (`libs/mss/src/design-tokens.spec.ts`). Aucune ligne n'y est ajoutée, aucun compte n'y augmente.
7. **Hors périmètre** :
   - la mise en page (rien ne bouge de place), les libellés et le clavier ;
   - la liste, les dossiers, la recherche et l'ossature (task-549) ;
   - le détail du message, la biologie, les étiquettes, les dossiers et l'anneau de signaux (task-551) ;
   - les pages hors `/mail` encore dans la liste d'attente (audit, contacts, tableau de bord, patient, réglages,
     signatures, modèles, envois en attente, gestion des boîtes) : aucune task à ce jour.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] `design-tokens.spec.ts` vert, avec les 13 lignes du lot retirées de `pendingMigration` ; vu rouge sur un fichier
      du lot avant migration (la ligne retirée, l'ancien code)
- [ ] Dans les 13 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` : occurrence +1 si un jeton inexistant nouveau est
      trouvé (par exemple `--ds-color-background-danger-strong` au lieu de `error`)
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de chaque écran ci-dessous sur `feature/nova-mss-weda-integration`.

1. **Rédaction** : « Nouveau message ». Le bouton « Envoyer », les champs, les destinataires et la barre de mise en
   forme sont aux couleurs Weda. Les textes de 13 px passent à 14 px.
2. **Signatures et Modèles** : l'éditeur de texte a les mêmes couleurs que dans la rédaction.
3. **Conversation** : ouvrir un fil en mode conversation. Les bulles envoyées et reçues restent distinctes et lisibles.
4. **Assistant** : ouvrir le panneau de l'assistant, poser une question. La question et la réponse restent distinctes.
5. **Fenêtres** : nettoyage des doublons, rattachement d'une pièce jointe à un patient, pièce jointe manuelle,
   choix d'un destinataire interne : mêmes couleurs que le reste de la page.
6. **Message d'erreur** : couper le réseau, supprimer un message. Le toast d'erreur est rouge Weda, texte blanc
   lisible.
7. Comparer avec les captures d'avant : rien n'a bougé de place.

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
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée — même finalité, mêmes données, mêmes destinataires.

## Branches

> api-mail        basculé : feat/hpf-task-544-vue-email-mobile-une-information-un (task-544 en done-) → develop @0b49c09f  
> client-mobile   basculé : feat/hpf-task-544-vue-email-mobile-une-information-un (task-544 en done-) → develop @ad2d91ca

- `client-angular` (pushed, TFS) : feat/hpf-task-550-couleurs-de-la-charte-lot-2-redaction — depuis feature/nova-mss-weda-integration @58f71ae3

## Timings

*(généré par `tools/timing/report.sh --task task-550 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 45 s | — | — | — | — |
| **Total cycle** | | **1 min 45 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
