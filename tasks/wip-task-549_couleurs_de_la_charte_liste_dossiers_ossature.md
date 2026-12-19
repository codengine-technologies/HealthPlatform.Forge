# todo-task-549.md — Couleurs de la charte, lot 1 : liste, dossiers et ossature de la page

**Repos**: client-angular
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: E029

> **Origine** : revue de design de la vue `/mail` de weda2 du 2026-12-18 (skill `frontend-design`, lot A, partie 1),
> validée par l'humain le même jour. Les deux autres parties sont task-550 (rédaction, conversation, assistant,
> fenêtres, widgets) et task-551 (détail du message, biologie, plus `mail-tag`, `mail-folder-item` et `ui/mail-ring`,
> après task-542).
>
> **Décision humaine du 2026-12-18** : une taille de texte hors de l'échelle Weda s'arrondit vers le haut, pour la
> lisibilité (13 px → 14 px, 11 px → 12 px), même si la ligne de message grandit un peu.

## Objectif

En tant que médecin qui ouvre la messagerie dans weda2, je veux qu'elle ait les couleurs, les tailles de texte et les
contours du reste de Weda. Aujourd'hui, une grande partie de la page affiche la palette Tailwind (bleu `#3b82f6` au
lieu du bleu Weda `#303ef5`, gris Tailwind au lieu des neutres Weda), parce que les jetons qu'elle appelle n'existent
pas dans `@weda/design-system`.

Seul `client-angular` change : aucun écran, aucune règle ni aucun contrat d'`api-mail`.

### Ce qui est établi (code relu le 2026-12-18, branche `feature/nova-mss-weda-integration`)

- **Les 21 feuilles de style du lot** (chemins relatifs à `Client/Angular/front/libs/mss/src/`) :
  - ossature et mise en page : `features/mail/mss-mail.component.scss`, `features/layout/mss-layout.component.scss` ;
  - liste et ligne de message : `features/mail/components/mail-list/`, `mail-header/`, `inbox-biology-ack-chip/`,
    `biology-ack-badge/` ;
  - dossiers : `features/mail/components/mail-folder-list/` ;
  - recherche : `features/mail/components/mail-search/` (dont `mail-search-picker.scss` et
    `_mail-search-combobox.scss`), `mail-search-results/`, `mail-search-history/`, `mail-search-bulk/` ;
  - widgets de la page : `ui/mailbox-switcher/`, `ui/mailbox-list-item/`, `ui/panel-splitter/`, `ui/mail-undo-toast/`,
    `ui/contact-avatar/`, `ui/pending-sends-banner/`, `ui/offline-status-widget/`, `ui/sync-progress-widget/`.
- **108 usages de 32 jetons qui n'existent pas** dans `libs/design-system/src/tokens` (comparaison des `var(--ds-…)`
  du lot aux jetons définis) : `--ds-color-border` (20), `--ds-color-primary` (18), `--ds-color-bg-hover` (11),
  `--ds-color-text` (10), `--ds-color-bg-secondary` (5), `--ds-color-warning`, `--ds-color-danger`,
  `--ds-color-bg-tertiary` (4 chacun), et 24 autres. Le navigateur affiche leur repli, pris dans la palette Tailwind
  (`#3b82f6`, `#6b7280`, `#e5e7eb`, `#f3f4f6`…). La marque Weda est `--ds-color-background-brand-strong`
  (`#303ef5`).
- **61 couleurs hexadécimales en dur** hors repli, **41 `rgba()`** et **99 tailles de police en valeur fixe**. L'échelle
  Weda : `--ds-font-size-xs` 10 px, `-sm` 12 px, `-md` 14 px, `-base` 16 px, `-lg` 18 px. Le module utilise aussi
  13 px et 11 px, hors échelle.
- Le piège est décrit dans `conventions/angular.md` (`jeton-ds-inexistant`, 1 occurrence), mais aucun outil ne le
  bloque : ni ESLint, ni le build, ni les tests.

## Règles

1. **Un jeton qui existe, de même rôle** : chaque jeton inexistant est remplacé par le jeton sémantique de
   `libs/design-system/src/tokens/variables/semantic/` qui porte le même rôle (texte, bordure, fond, survol, marque,
   état). La table « ancien → nouveau » est écrite dans le `## Develop log`.
2. **Plus de repli sur un jeton existant** : `var(--ds-…, #xxx)` devient `var(--ds-…)`. Un repli masquerait la
   prochaine faute de frappe.
3. **Plus de couleur en dur** : les hexadécimales et `rgba()` deviennent des jetons. Une ombre prend un jeton
   `--ds-shadow-*`.
4. **Tailles de texte sur l'échelle Weda** : chaque taille fixe devient un jeton `--ds-font-size-*`. Une taille hors
   échelle prend la valeur la plus proche ; à égale distance, la plus grande (décision humaine du 2026-12-18) :
   **13 px → 14 px, 11 px → 12 px**.
5. **Rien ne devient invisible** : un texte sur fond coloré (initiales d'avatar, pastilles, compteurs) garde un
   contraste d'au moins 4,5:1. La ligne ouverte et la boîte active gardent leur repère coloré (le défaut d'origine
   de `jeton-ds-inexistant` : un avatar d'initiales blanc sur blanc).
6. **La prévention** : un test du module refuse tout `var(--ds-…)` non défini dans le design system.
   - Les fichiers que task-550 et task-551 n'ont pas encore migrés sont dans une **liste d'attente nommée**, fichier par
     fichier. Ces tasks la vident.
   - Un fichier nouveau n'y entre jamais.
   - L'entrée `jeton-ds-inexistant` de `conventions/angular.md` cite ce test.
7. **Hors périmètre** :
   - la mise en page (rien ne bouge de place), les libellés (task-548) et le clavier (task-546) ;
   - `mail-tag` et `mail-folder-item`, en cours de correction par la reprise de task-542 (R2, R4), et `ui/mail-ring`,
     dont les couleurs portent des signaux : task-551 ;
   - la rédaction, la conversation, l'assistant, les fenêtres et les autres widgets : task-550.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur)
- [ ] Tests pass : `npm test` dans `Client/Angular/front` (0 échec)
- [ ] Test « jetons définis » ajouté dans `libs/mss`, vu rouge sur le code d'avant (108 usages listés), vert après,
      avec sa liste d'attente nommée des fichiers de task-550 et task-551
- [ ] Dans les 21 fichiers du lot, vérifiable par `grep` : 0 jeton inexistant, 0 repli sur un jeton existant,
      0 hexadécimale ni `rgba()` en dur, 0 taille de police fixe
- [ ] Table « ancien jeton → nouveau jeton » dans le `## Develop log`
- [ ] Entrée `jeton-ds-inexistant` de `conventions/angular.md` complétée : occurrence +1, renvoi au test
- [ ] Ligne `frontend-design : appliqué (…)` dans le `## Develop log`
- [ ] `/e2e` vert : socle (aucun parcours ne change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`, puis la page `/mail`.
- Avant de monter la branche, faire une capture de `/mail` sur `feature/nova-mss-weda-integration`, avec un message
  ouvert.

1. Le bouton « Nouveau message », la ligne ouverte et le filtre actif sont dans le bleu Weda, comme les boutons du
   reste de Weda.
2. Initiales des avatars, compteurs des dossiers et pastilles de la ligne : tous lisibles.
3. Survol d'une ligne, d'un dossier, d'un filtre : le fond de survol est le gris Weda.
4. Comparer avec la capture d'avant : rien n'a bougé de place. Les textes de 13 px passent à 14 px.
5. Sélecteur de boîte, bandeau de synchronisation, bandeau hors ligne : mêmes couleurs que le reste de la page.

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
