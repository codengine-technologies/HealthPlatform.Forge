# todo-task-504.md — Réglages : la page d'arrivée au choix de la personne

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
**Reprises**: 2
**Dependencies**: aucune
**Epic**: E024

> **Origine.** Demande humaine du 2026-12-08 : « dans les paramétrages utilisateur, je souhaite pouvoir choisir la
> page par défaut d'arrivée, soit dashboard, soit email, avec un aspect graphique tel que la Position du volet de
> lecture ».

## Décisions humaines (2026-12-08)

1. **Les deux clients** : le réglage existe sur weda2 et sur le mobile, avec le même effet.
2. **Le choix s'applique partout, Weda compris.** Tant que la personne n'a rien choisi, rien ne change. Dès qu'elle
   choisit, son choix vaut aussi quand la messagerie est embarquée dans Weda.
3. **EPIC E024.**

## Objectif

Dans ses réglages, la personne choisit la page sur laquelle la messagerie s'ouvre : le **tableau de bord** ou la
**messagerie** (la liste des messages). Le choix se fait par deux cartes illustrées, du même aspect que « Position
du volet de lecture ». Il est retenu pour la personne et vaut sur weda2 comme sur le mobile.

Un médecin qui vient d'abord lire ses messages n'a plus à traverser le tableau de bord à chaque entrée. Celui qui
pilote sa journée par le tableau de bord le retrouve partout, y compris dans Weda.

### Ce qui est établi

Lecture du code au 2026-12-08 :

- **weda2 décide la page d'arrivée par un jeton**, `MSS_HOME_PAGE`
  (`libs/mss/src/core/tokens/mss-home-page.token.ts`, valeurs `'dashboard' | 'mail'`). L'hôte le fournit dans
  `apps/weda2/src/app/app.config.ts` : `'mail'` quand weda2 est embarqué dans Weda, `'dashboard'` sinon.
- **Ce jeton sert à deux endroits** : la redirection d'entrée du module (`libs/mss/src/index.ts`, route `''`), et le
  retour après avoir rattaché, choisi ou changé de boîte, ou quitté un écran de boîte indisponible ou d'accès
  suspendu (`mailbox-onboarding`, `mailbox-select`, `mailbox-management`, `mailbox-switcher`,
  `mailbox-unavailable`, `mailbox-access-suspended`).
- **Le mobile ouvre toujours l'onglet Accueil** : `login.page.ts` (connexion e-CPS) et `auth.service.ts` (retour de
  Pro Santé Connect, à défaut d'adresse mémorisée) naviguent vers `/tabs/home` ; `tabs-routing.module.ts` redirige
  `''` vers `home` ; `/home` est un alias de `/tabs/home`. Après un changement de boîte, le mobile ouvre déjà
  l'onglet Messages.
- **Les réglages de la personne** sont un seul objet, `UserSettingsDto` (`Dtos/UserSettingsDto.cs`), lu par
  `GET api/v1/Settings/getsettings` et enregistré en entier par `POST api/v1/Settings`. Il est stocké dans la base
  de la boîte, une ligne par personne (`UserSettingsRepository`, table `UserSettings`) : un réglage vaut donc **pour
  la personne, dans la boîte ouverte**, comme « Position du volet de lecture » ou « Affichage de la liste ».
- **L'enregistrement des réglages est déjà tracé** au nom de la personne (`[Audited(AuditActionType.SettingsChanged)]`
  sur `SettingsController.SaveSettingsAsync`).
- **Le mobile ne transpose qu'une partie de l'objet** et enregistre toujours à partir de l'objet lu du serveur
  (`core/models/user-settings.model.ts`) : un champ qu'il ne connaît pas transite tel quel.
- **Les cartes illustrées de weda2** : `mss-settings.component.html`, section « Lecture », champ « Position du volet
  de lecture » (`.mss-settings__visual-cards`, `.mss-settings__visual-card`, miniature `.layout-preview`). Le mobile
  n'a pas de cartes illustrées dans ses réglages ; sa section « Organisation » porte le filtre, la vue et
  l'affichage de la liste.
- **Libellés de navigation** : « Tableau de bord » et « Messagerie » sur weda2 (`mss-layout.component.ts`) ;
  « Accueil » et « Messages » sur le mobile (`tabs.page.html`).
- **Catalogue e2e** : `E2E-SETTINGS-001` à `006` existent ; `E2E-WEDA-001` à `003` jouent weda2 embarqué par un faux
  hôte. Aucun scénario n'a la page d'arrivée pour objet.
- **api-mcp** ne lit pas les réglages de la personne. Ajouter un champ n'est jamais un impact de contrat.

### Règles

1. **Le réglage.** « Page d'arrivée », deux valeurs : **tableau de bord** ou **messagerie**. C'est un réglage de la
   personne, rangé avec les autres : il vaut pour elle, dans la boîte ouverte, et ne change rien pour les autres
   personnes de la boîte.
2. **Jamais choisi : rien ne change.**
   - weda2 autonome : tableau de bord ;
   - weda2 embarqué dans Weda : messagerie (boîte de réception) ;
   - mobile : onglet Accueil.
3. **Choisi : le choix vaut partout**, weda2 autonome, weda2 embarqué dans Weda et mobile. Sur le mobile,
   « tableau de bord » est l'onglet Accueil et « messagerie » l'onglet Messages.
4. **Où la page d'arrivée s'applique.**
   - weda2 : à l'entrée dans la messagerie sans destination, et à tous les retours qui lisent aujourd'hui
     `MSS_HOME_PAGE` (après avoir rattaché, choisi ou changé de boîte, ou quitté un écran de boîte indisponible).
     Le réglage lu est celui de la boîte qui vient de s'ouvrir.
   - mobile : après la connexion (e-CPS et Pro Santé Connect) et à l'entrée sans destination (`/tabs`, `/home`).
     Après un changement de boîte, le mobile ouvre l'onglet Messages, comme aujourd'hui.
5. **Une entrée qui porte une destination l'emporte toujours** : lien direct vers un message ou un écran, adresse
   mémorisée avant la connexion, et, dans Weda, l'intention d'envoi d'un document, qui ouvre la rédaction.
6. **Réglage illisible à l'entrée** (panne, délai dépassé, hors ligne) : l'entrée se fait comme à la règle 2, sans
   message d'erreur. L'entrée n'est jamais bloquée par ce réglage.
7. **Pas de page fantôme.** La page non retenue n'est jamais affichée, même brièvement, et ses données ne sont pas
   demandées au serveur pour cette entrée.
8. **L'écran des réglages, weda2.** Section « Organisation », premier champ, « Page d'arrivée » : deux cartes
   illustrées, du même aspect que « Position du volet de lecture ».
   - carte « Tableau de bord » : miniature de tuiles ;
   - carte « Messagerie » : miniature d'une liste de messages.

   Un clic enregistre aussitôt, comme les autres réglages (« Enregistrement… », « Enregistré »). Un échec
   d'enregistrement affiche le message existant des réglages.
9. **L'écran des réglages, mobile.** Section « Organisation », « Page d'arrivée » : les deux mêmes cartes
   illustrées, libellées comme les onglets, « Accueil » et « Messages ».
10. **Carte sélectionnée tant que rien n'est choisi** : celle de la page réellement ouverte dans le contexte
    courant (règle 2). Dans Weda, c'est « Messagerie » ; ailleurs, « Tableau de bord » ou « Accueil ».
11. **Le changement vaut à la prochaine entrée.** Choisir une carte ne déplace pas la personne.
12. **Un autre réglage enregistré ne perd pas la page d'arrivée**, sur weda2 comme sur le mobile : l'objet enregistré
    part toujours de l'objet lu du serveur.
13. **Accessibilité.** Les deux cartes forment un groupe de boutons radio : atteignables et sélectionnables au
    clavier sur weda2, état sélectionné annoncé, et la sélection ne repose pas sur la seule couleur.

### Contrat (proposé, à confirmer au `/develop`)

- `UserSettingsDto.LandingPage` : énumération `LandingPageType { Dashboard, Mail }`, **absente ou nulle tant que la
  personne n'a rien choisi**. Le serveur ne la remplace jamais par une valeur par défaut : c'est le client qui
  applique la règle 2, selon son contexte.
- Miroirs TypeScript sur les deux clients (`landingPage?: … | null`).
- Aucune route nouvelle, aucune migration : le réglage vit dans le JSON existant de la ligne de la personne.

### Hors périmètre

- D'autres pages d'arrivée (Contacts, Patients, un dossier précis). Le dossier ouvert dans la messagerie reste
  réglé par « Dossier par défaut ».
- Une valeur par défaut posée par un administrateur ou par boîte.
- Le retour du mobile après un changement de boîte (onglet Messages, inchangé).
- Les cartes existantes « Position du volet de lecture » et « Densité d'affichage » : ni déplacées ni modifiées.
- `client-blazor` : non concerné, comme les autres US d'E024.

## Definition of Done

- [ ] Build passes on every listed repo (0 errors).
- [ ] Tests pass on every listed repo (0 failures).
- [ ] **dtos-mss** : champ de la page d'arrivée ajouté à `UserSettingsDto`, absent tant que rien n'est choisi ;
      paquet publié, api-mail monté ; miroirs TypeScript sur les deux clients.
- [ ] **Test d'intégration de bout en bout (règle 1b)** pour `POST api/v1/Settings` puis
      `GET api/v1/Settings/getsettings`, lus dans la réponse réelle :
      - une personne qui n'a rien choisi : la page d'arrivée est absente ou nulle, jamais une valeur par défaut ;
      - elle choisit « messagerie » : la relecture rend « messagerie » ; puis « tableau de bord » : la relecture le rend ;
      - **deux personnes de la même boîte** choisissent chacune une page différente : chacune relit la sienne, et la
        trace `SettingsChanged` de chaque enregistrement porte la personne réelle (règle 14) ;
      - un enregistrement qui ne change qu'un autre réglage, parti de l'objet relu, garde la page d'arrivée ;
      - cas d'échec : une valeur hors énumération est refusée en `ProblemDetails`, et le réglage précédent est intact.

      Vu rouge (règle 1b).
- [ ] **weda2 (`client-angular`)** : les deux cartes dans « Organisation » ; la page d'arrivée suit les règles 2 à 7
      à l'entrée et aux retours qui lisent `MSS_HOME_PAGE`. Tests unitaires :
      - jamais choisi, autonome → tableau de bord ; jamais choisi, embarqué → messagerie ;
      - choisi → la page choisie, autonome comme embarqué ;
      - réglage illisible → règle 2, sans erreur affichée ;
      - entrée « messagerie » : aucune requête du tableau de bord (règle 7) ;
      - une intention d'envoi de Weda ouvre la rédaction quel que soit le choix (règle 5) ;
      - cartes : sélection par défaut selon le contexte (règle 10), clic → enregistrement avec la bonne valeur,
        autre réglage modifié → la page d'arrivée part toujours dans l'objet enregistré (règle 12), groupe radio
        utilisable au clavier (règle 13).
- [ ] **Mobile (`client-mobile`)** : les deux cartes dans « Organisation » ; après connexion (e-CPS et Pro Santé
      Connect) et à l'entrée sans destination, l'onglet ouvert suit les règles 2 à 7. Tests unitaires équivalents,
      dont : adresse mémorisée avant la connexion → elle l'emporte ; changement de boîte → onglet Messages.
- [ ] Scénario **E2E-SETTINGS-007** ajouté dans `Api/Mail/e2e/scenarios.yml` (version 1, mobile : requis, angular :
      requis) et implémenté dans les deux clients : sans choix, l'entrée ouvre le tableau de bord (l'onglet Accueil
      sur mobile) ; le praticien choisit « Messagerie » (« Messages ») dans les réglages ; à l'entrée suivante, la
      messagerie s'ouvre et le réglage relu du serveur est « messagerie » ; il revient à « Tableau de bord » : l'entrée
      suivante ouvre le tableau de bord.
- [ ] Scénario **E2E-WEDA-004** ajouté (version 1, angular : requis, mobile : non-applicable — le mobile n'est jamais
      embarqué dans Weda) : embarqué par le faux hôte, sans choix, weda2 s'ouvre sur la boîte de réception ; avec
      « Tableau de bord » choisi, il s'ouvre sur le tableau de bord.
- [ ] `E2E-WEDA-001`, `E2E-WEDA-003` et `E2E-DASH-001` restent verts sans changement de version : leur comportement
      attendu ne change pas.
- [ ] **client-angular** : fichiers listés pour le commit TFS, avec la raison de chacun, dans le `## Develop log`.
- [ ] Libellés en français ; `data-testid` sur le champ et sur chaque carte, dans les deux clients
      (`settings-landing-page`, `settings-landing-page-dashboard`, `settings-landing-page-mail`).
- [ ] Aucune donnée de santé en clair dans les logs.

Référence de design du mobile : `/stitch-design` pour l'écran `settings` (best-effort, non bloquant).

## Manual Test Plan

1. Backend : `cd Api/Mail && dotnet run` (ou l'AppHost). weda2 : `cd Client/Angular/front && npm run start:weda2`.
   Mobile : `cd Client/Mobile && npm start`.
2. weda2 autonome, avec une personne qui n'a jamais touché ce réglage : la messagerie s'ouvre sur le tableau de
   bord. Dans Paramètres, « Organisation », « Page d'arrivée » : deux cartes illustrées, comme « Position du volet de
   lecture » ; « Tableau de bord » est sélectionnée.
3. Cliquer « Messagerie » : « Enregistré » s'affiche, et la page ne change pas. Recharger l'application : elle
   s'ouvre sur la liste des messages, sans passer par le tableau de bord.
4. Changer de boîte par le sélecteur : weda2 revient sur la page choisie pour cette boîte.
5. Modifier un autre réglage (densité, taille de page), recharger : la page d'arrivée est toujours « Messagerie ».
6. Mobile, même personne, même boîte : se connecter. L'onglet Messages s'ouvre. Dans Paramètres, « Organisation »,
   « Page d'arrivée » : « Messages » est sélectionnée. Choisir « Accueil », se déconnecter, se reconnecter :
   l'onglet Accueil s'ouvre. Sur weda2, recharger : le tableau de bord s'ouvre.
7. Dans Weda (messagerie embarquée), avec une personne qui n'a rien choisi : la boîte de réception s'ouvre, comme
   avant, et la carte « Messagerie » est sélectionnée. Choisir « Tableau de bord », rouvrir la messagerie depuis
   Weda : le tableau de bord s'ouvre.
8. Dans Weda, envoyer un document depuis un dossier patient : la rédaction s'ouvre, quel que soit le choix.
9. Une seconde personne rattachée à la même boîte : son réglage est indépendant du premier.
10. Clavier (weda2) : atteindre les cartes avec Tab, changer avec les flèches ou Espace.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet).
- **Vague Ségur** : hors Ségur — préférence d'affichage, aucune exigence DSR.
- **Exigences DSR honorées** : non applicable — aucun échange ni document.
- **INS** : non applicable — aucun patient manipulé.
- **Authentification PS** : inchangée — session Pro Santé Connect (e-CPS) de la messagerie. La page d'arrivée ne
  s'applique qu'après une connexion réussie.
- **Habilitations** : inchangées. Titulaire, délégataire et membre règlent chacun leur page d'arrivée. Le réglage
  n'ouvre aucun accès : un délégataire ou un membre sans verdict récent de l'opérateur ne voit rien, quelle que soit
  la page choisie (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : aucun acte nouveau. L'enregistrement des réglages est déjà tracé au nom de la personne réelle
  (`SettingsChanged`), conservation inchangée. Ouvrir une page plutôt qu'une autre n'est pas un acte.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : oui — le réglage est stocké avec ceux de la personne, dans la base de la boîte,
  environnement HDS existant ; ce n'est pas une donnée de santé.
- **AIPD / impact RGPD** : inchangée — préférence d'affichage, sans donnée de santé nouvelle.

## Branches
- `api-mail` (pushed) : feat/task-504-page-d-arrivee-au-choix-de-la-personne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/task-504-page-d-arrivee-au-choix-de-la-personne
- `client-mobile` (pushed) : feat/task-504-page-d-arrivee-au-choix-de-la-personne — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/task-504-page-d-arrivee-au-choix-de-la-personne
- `dtos-mss` (pushed, branche paresseuse créée par `/develop`) : feat/task-504-page-d-arrivee-au-choix-de-la-personne — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/feat/task-504-page-d-arrivee-au-choix-de-la-personne
- `client-angular` (code-only) : la forge écrit sur la branche extraite dans `Client/Angular/` — `feature/nova-mss-weda-integration` au moment du `/start` ; l'humain gère branche, commit, push et PR TFS

## Stitch design log

- Projet Stitch `client-mobile` (id `10088502293310567548`). Écran visé : `settings`.
- `settings` : **réutilisé** (instance `34d145c4e04d48ebab80ff05afb709af`, titre `settings`). Capture
  `projects/10088502293310567548/files/9236e00c390a4175931000f0ec4b7b74`, HTML
  `projects/10088502293310567548/files/00db0533d359454eb3f5301692aa2d7e`.
- Aucune génération ni modification : l'écran existant donne le cadre (sections en cartes, rangées denses). Les deux
  cartes « Page d'arrivée » reprennent l'aspect de « Position du volet de lecture » de weda2, comme l'US le demande ;
  elles ne figurent pas encore sur l'écran Stitch. **À faire par l'humain dans Stitch, s'il le souhaite** : ajouter les
  deux cartes à `settings`.

## Develop log

- Repos touchés : `dtos-mss` (poussé), `api-mail` (poussé), `client-mobile` (poussé), `client-angular` (code seul,
  non commité, branche `feature/nova-mss-weda-integration`).
- DTOs publiés : `HealthPlatform.Dtos.Mss` 651.0.0 → **654.0.0** (`UserSettingsDto.LandingPage`, commit `cabda1a`).
  api-mail est monté à 654.0.0 (`63e0966c`). Interop : aucun changement.
- Serena : utilisé (1 recherche, `serena-angular` : les lecteurs de `MSS_HOME_PAGE`). api-mail et mobile : `git grep`
  (diff api-mail de 7 lignes de code ; pas de serveur Serena pour le mobile).
- Consommateurs du contrat (`contract_impact.py check`, sortie 0) :
  - api-mcp : aucun impact
  - client-mobile : aucun impact (avertissement de lecture tolérante, 14 champs, antérieur à la task)
  - client-angular : aucun impact (avertissement de lecture tolérante, 13 champs, antérieur à la task)
- Verts marqués (`green.py mark --by develop`) : api-mail `ba23f1dd`, client-angular `cff2d4a2` + arbre modifié,
  client-mobile `9c07a0a4`. dtos-mss n'a pas de suite.

### Ce qui change

**Contrat** — `UserSettingsDto.LandingPage` (`LandingPageType?`, `Dashboard = 0`, `Mail = 1`), absent du JSON tant que
la personne n'a rien choisi. Le serveur ne pose jamais de valeur par défaut : chaque client applique la règle 2.
Aucune route nouvelle, aucune migration.

**api-mail** (`ba23f1dd`)
- `POST api/v1/Settings` refuse une page d'arrivée hors de l'énumération : 400 `application/problem+json`
  (`ValidationException`, règle 12), et les réglages précédents sont conservés. Le reste passe par le stockage
  existant du JSON des réglages de la personne.
- Catalogue `e2e/scenarios.yml` : E2E-SETTINGS-007 v1 (mobile requis, angular requis), E2E-WEDA-004 v1 (angular
  requis, mobile non-applicable).

**client-angular** (code seul)
- `LandingPageService.resolve()` : la page choisie par la personne dans la boîte ouverte, sinon celle de l'hôte
  (`MSS_HOME_PAGE`). Lecture silencieuse (`MSS_SILENT_READ`), bornée à 3 s ; illisible : la page de l'hôte, sans
  erreur. Une intention d'envoi de Weda l'emporte sur le tableau de bord.
- `landingPageGuard` sur l'entrée sans destination du module, après `mailboxGuard`. Elle redirige toujours : la page
  non retenue n'est jamais créée.
- Les six retours qui lisaient `MSS_HOME_PAGE` (sélecteur de boîte, rattachement, choix, gestion, boîte indisponible,
  accès suspendu) passent par `resolve()`.
- Réglages, « Organisation », premier champ « Page d'arrivée » : deux cartes illustrées (`settings-landing-page`,
  `-dashboard`, `-mail`, `-check`), groupe radio, flèches, Espace et Entrée au clavier, coche sur la carte choisie.
- `error.interceptor` de weda2 : une lecture marquée `MSS_SILENT_READ` n'affiche plus de notification d'erreur.

**client-mobile** (`9c07a0a`)
- `landingPageGuard` sur l'enfant `''` de la coquille à onglets : onglet Messages si « messagerie » est choisie,
  Accueil sinon. Réglage illisible ou plus lent que 3 s : Accueil, sans erreur. `/home` renvoie vers `/tabs`.
- La connexion e-CPS et le retour de Pro Santé Connect entrent par `/tabs` (`LANDING_ENTRY_URL`). Une adresse
  mémorisée avant la connexion l'emporte toujours.
- Réglages, « Organisation », premier champ : deux cartes « Accueil » et « Messages », mêmes `data-testid` que weda2.
  `UserSettingsService.updateLandingPage` enregistre à partir de l'objet lu du serveur.
- Inchangé, comme l'US le demande : après un changement, un choix ou un rattachement de boîte, le mobile ouvre
  l'onglet Messages (`/tabs/messages` en dur dans les six écrans de boîte, tests existants inchangés).

### Tests et preuves rouges

**api-mail — intégration de bout en bout (règle 1b)**, `FolderOperationsEndToEndTests.LandingPage.cs`, vraie pile
HTTP et PostgreSQL du fixture :
- `TheLandingPage_IsAbsentUntilChosen_IsKeptForEachPersonOfTheBox_AndEachSaveIsTracedToItsAuthor` : absente tant
  que rien n'est choisi, lue dans la réponse réelle après enregistrement, propre à chaque personne de la boîte, et
  chaque trace `SettingsChanged` porte la personne réelle (règle 14).
- `ALandingPageOutsideTheEnumeration_IsRefusedAsProblemJson_AndThePreviousSettingsAreKept` (2 valeurs).
- Rouge avant le correctif : « Attendu 400, reçu 200 ». Mutations, chacune rouge puis restaurée et recompilée :
  M1 (`LandingPage` annulée avant l'écriture dans `UserSettingsRepository.SaveSettingsAsync`), M2 (valeur par défaut
  `Dashboard` posée à la lecture), M3 (`[Audited]` remplacé par `[TraceExempt]`).
- Suite complète : domaine 388, infrastructure 756, application 4 458, API 1 436, intégration 1 429 réussis et
  17 ignorés, 0 échec.

**client-angular — unitaires (Vitest)** : lib MSS 210 fichiers / 2 545 tests, weda2 107 fichiers / 2 686 tests, build
`weda2` vert, sur l'arbre final.
- Intercepteur : rouge avant le correctif (notification envoyée pour une lecture marquée silencieuse), 24/24 après.
- Mutations, chacune rouge sur les tests visés puis restaurée :
  - service : W1 le choix ignoré (5 tests), W2 pas de délai (1), W3 lecture non silencieuse (1), W4 intention
    d'envoi ignorée (2), W4b intention en échec lue comme absente (1) ;
  - garde et route : W5 page fixe (3), W5b route sans la garde (1) ;
  - retours : W6a à W6f, un par écran, `'dashboard'` en dur (1 chacun) ;
  - réglages : S1 carte par défaut sans l'hôte (2), S2 clic non enregistré (10), S3 réglage perdu au chargement (4),
    S4 choix fabriqué au chargement (2), S5 clavier neutralisé (6), S5b focus qui ne suit pas (4), S6 coche partout
    (1), S7 carte déjà choisie réenregistrée (1), S8 `tabindex` toujours 0 (1) ;
  - règle 12 (`mail-state.service`) : MS1 et MS3 page d'arrivée perdue par un autre enregistrement (2 chacun), MS2
    et MS4 page fabriquée (2 et 1).

**client-angular — e2e**, banc `--serve-only`, marqueur de la mutation présent dans le bundle servi pendant le jeu,
absent après restauration :
- E1 (le service ignore le choix) : E2E-SETTINGS-007 rouge sur « l'entrée suivante ouvre la liste des messages »,
  E2E-WEDA-004 rouge sur « embarqué, « Tableau de bord » choisi : le tableau de bord ».
- E2 (la carte par défaut ignore l'hôte) : E2E-WEDA-004 rouge sur « embarqué, sans choix : la carte « Messagerie »
  est sélectionnée » ; E2E-SETTINGS-007 reste vert, comme attendu.
- E3 (le clic n'enregistre pas) : E2E-SETTINGS-007 rouge sur « le serveur enregistre la page choisie ».
- Rejeu sur le code restauré : E2E-SETTINGS-007, E2E-WEDA-004, E2E-WEDA-001, E2E-DASH-001, E2E-MAILBOX-001, 5 verts.

**client-mobile — unitaires (Karma)** : 2 323 tests verts, build de production vert, sur `9c07a0a`.
- Nouveaux : `landing-page.guard.spec.ts` (garde seule, puis routage réel de l'application avec pages vides),
  `authentication.page.spec.ts` ; complétés : magasin des réglages, écran Paramètres, connexion, `AuthService`.
- Mutations, chacune rouge sur les tests visés puis restaurée :
  - garde : G1 le choix ignoré (4 tests), G2 pas de délai (1), G3 échec de lecture non rattrapé (1), G6 Messages
    par défaut (9) ;
  - routage : G4 enfant `''` sans la garde (2), G5 `/home` vers `/tabs/home` (1) ;
  - connexion : L1 e-CPS vers `/tabs/home` (1), L2 entrée par défaut `/tabs/home` (5), L3 adresse mémorisée
    ignorée (2) ;
  - réglages : U1 choix non enregistré (4), P1 carte « Messages » par défaut (1), P2 valeur courante réenregistrée
    (1), P3 carte déjà choisie réenregistrée (1), P4 coche sur les deux cartes (1), P5 page d'arrivée perdue par un
    autre enregistrement (2), P6 page fabriquée par un autre enregistrement (1).
- Changement de boîte → onglet Messages : comportement inchangé, tenu par les tests existants
  (`mailbox-switcher.component.spec.ts`, `mailbox-unavailable.page.spec.ts`,
  `mailbox-access-suspended.page.spec.ts`).

**client-mobile — e2e**, E2E-SETTINGS-007, banc `--serve-only`, recompilation prouvée dans `ngserve.log` (un
« Application bundle generation complete » de plus après chaque mutation et après chaque restauration, aucun échec) :
- ME1 (la garde ignore le choix) : rouge sur « l'entrée suivante ouvre l'onglet Messages ».
- ME2 (le toucher n'enregistre pas) : rouge sur « le serveur enregistre la page choisie ».
- ME3 (`/home` vers `/tabs/home`) : rouge sur « « /home » suit le choix du praticien ».
- ME4 (carte « Messages » par défaut) : rouge sur « sans choix : la carte « Accueil » est sélectionnée ».
- ME5 (Messages par défaut à l'entrée) : rouge sur « sans choix : l'entrée ouvre l'onglet Accueil ».
- Rejeu sur le code restauré : E2E-SETTINGS-007, E2E-SETTINGS-001, E2E-SETTINGS-005, E2E-MAILBOX-001,
  E2E-DASH-001, 5 verts. Banc démonté par STOP, fichiers STOP retirés, ports libres, aucun conteneur e2e.

### Passe qualité (`/simplify`)

- api-mail : rien à appliquer (diff de 7 lignes de code).
- client-angular : mise en forme seule (Prettier sur mes fichiers). Les six appels
  `navigate([prefix, await resolve()])` restent tels quels : une aide commune ferait réécrire six specs.
- client-mobile : rien à appliquer.
- dtos-mss : hors passe (porteur de contrat).

### client-angular — fichiers à commiter sur TFS

Arbre non commité de `Client/Angular/front`, branche `feature/nova-mss-weda-integration`. **L'arbre porte aussi les
fichiers de task-494, non commités par l'humain** : deux fichiers ci-dessous les mêlent, signalés.

| Fichier | Raison |
|---|---|
| `libs/mss/src/core/models/user-settings.model.ts` | miroir du contrat : `LandingPage`, `landingPage` |
| `libs/mss/src/core/tokens/mss-silent-read.token.ts` (nouveau) | marqueur d'une lecture qui n'affiche pas d'erreur |
| `libs/mss/src/core/index.ts` | exports du marqueur, du service et de la garde |
| `libs/mss/src/core/services/mss-api.service.ts` | `getUserSettings(context?)` — **porte aussi un bloc de task-494** |
| `libs/mss/src/core/services/landing-page.service.ts` + `.spec.ts` (nouveaux) | résolution de la page d'arrivée |
| `libs/mss/src/core/utils/module-url.util.ts` (nouveau) | `moduleUrlTree`, extrait de `mailbox.guard` |
| `libs/mss/src/core/guards/mailbox.guard.ts` | utilise `moduleUrlTree` |
| `libs/mss/src/core/guards/landing-page.guard.ts` + `.spec.ts` (nouveaux) | garde de l'entrée sans destination |
| `libs/mss/src/index.ts` | route d'entrée `''` gardée |
| `libs/mss/src/ui/mailbox-switcher/mailbox-switcher.component.ts` + `.spec.ts` | retour après changement de boîte |
| `libs/mss/src/features/mailbox-onboarding/mss-mailbox-onboarding.component.ts`, `mss-mailbox-onboarding.landing-page.spec.ts` (nouveau) | retour après rattachement |
| `libs/mss/src/features/mailbox-select/mss-mailbox-select.component.ts`, `mss-mailbox-select.landing-page.spec.ts` (nouveau) | retour après choix de boîte |
| `libs/mss/src/features/mailbox-management/mss-mailbox-management.component.ts` + `.spec.ts`, `mss-mailbox-management.landing-page.spec.ts` (nouveau) | retour depuis la gestion des boîtes |
| `libs/mss/src/features/mailbox-unavailable/mss-mailbox-unavailable.component.ts` + `.spec.ts` | retour depuis « boîte indisponible » |
| `libs/mss/src/features/mailbox-access-suspended/mss-mailbox-access-suspended.component.ts` + `.spec.ts` | retour depuis « accès suspendu » |
| `libs/mss/src/features/settings/mss-settings.component.ts`, `.html`, `.scss`, `mss-settings.landing-page.spec.ts` (nouveau) | les deux cartes « Page d'arrivée » |
| `libs/mss/src/features/mail/services/mail-state.service.tag-view.spec.ts`, `mail-state.service.handling.spec.ts` | règle 12 : un autre réglage enregistré garde la page d'arrivée |
| `apps/weda2/src/app/core/interceptors/error.interceptor.ts` + `.spec.ts` | pas de notification pour une lecture silencieuse |
| `e2e/mss-e2e/specs/functional.e2e.ts` | E2E-SETTINGS-007 et E2E-WEDA-004 (bloc final « task-504 ») — **porte aussi des changements de task-494** |

Les deux scénarios e2e sont requis côté Angular par le catalogue : **à commiter sur TFS avant de merger la PR
api-mail**, sinon la voie Angular d'un autre poste décroche du catalogue.

### DOD — auto-contrôle

- Builds et suites : verts sur les quatre dépôts (détail ci-dessus).
- Test d'intégration de bout en bout de `POST api/v1/Settings` puis `GET …/getsettings`, vu rouge : fait.
- weda2 et mobile : cartes, règles 2 à 7, 10 à 13 couvertes par les tests listés, vus rouges.
- E2E-SETTINGS-007 (deux clients) et E2E-WEDA-004 (Angular) : au catalogue en version 1, implémentés, vus rouges.
- Reste à `/e2e` : les voies complètes mobile et Angular.

### Observations

- Jeton `--ds-color-brand` : défini nulle part dans `Client/Angular/front`, alors que les cartes existantes
  « Position du volet de lecture » s'en servent. Antérieur à la task, hors périmètre ; mes styles n'utilisent que
  des jetons définis.
- Mobile : après la connexion d'un compte à plusieurs boîtes sans boîte par défaut, l'écran de choix ouvre
  l'onglet Messages, quel que soit le réglage. C'est le comportement d'aujourd'hui, laissé tel quel par l'US
  (« après un changement de boîte… comme aujourd'hui ») : à confirmer par l'humain s'il attendait autre chose.
- `settings.page.scss` du mobile dépasse le budget d'avertissement de 2 kB (4,12 kB) ; il le dépassait déjà avant
  la task. Le budget d'erreur est à 8 kB.

### Amélioration continue

- `conventions/e2e.md`, nouvelle entrée `banniere-d-erreur-en-attente` : un build raté pendant l'écriture du code
  ressort en bannière sur la première page chargée et fait échouer un clic.
- `conventions/e2e.md`, nouvelle entrée `attente-de-reponse-qui-masque-l-assertion` : un `waitForResponse` qui
  expire parle à la place de l'assertion ; repli `catch(() => null)`.
- `conventions/e2e.md`, `mutation-non-servie` : récidive notée (Occurrences 9 → 10), membre privé laissé sans usage
  par une mutation weda2.
- Un test du chemin d'échec de la garde mobile passait en attendant le vrai délai de 3 s : la mutation G3 l'a
  montré vert. Réécrit sous `fakeAsync` (« aussitôt, sans attendre le délai »), puis vu rouge.

### Reprise 1 après /review

Périmètre : la liste « À corriger par la reprise » du passage 1 (B1, R2). Les arbitrages A1 et A2 ne sont pas
touchés.

- **B1 (weda2) — l'écran « messagerie indisponible » lisait le réglage avant qu'une boîte soit ouverte.**
  - Ce qui n'allait pas : `retry()` relisait la liste, puis lisait la page d'arrivée et y naviguait. Relire la
    liste n'ouvre aucune boîte : le serveur répondait pour la boîte par défaut, pas pour celle que la garde ouvre
    ensuite.
  - Correctif : `mss-mailbox-unavailable.component.ts` navigue vers l'entrée du module (`[prefix]`). La garde
    de boîte ouvre la boîte, puis `landingPageGuard` lit la page d'arrivée de cette boîte. L'injection de
    `LandingPageService` est retirée et le commentaire corrigé.
  - Test : `mss-mailbox-unavailable.component.spec.ts`, « Réessayer — l'API répond : relit la liste puis rend la
    main à l'entrée de la messagerie, sans lire le réglage ».
  - Preuve rouge : sur le code d'avant le correctif, « expected "vi.fn()" to be called with arguments:
    [ [ '/mss' ] ] ». Vert après (les deux specs, écran et garde : 9 tests).
- **R2 (mobile) — négatif sans présence d'avant dans E2E-SETTINGS-007.**
  - Ce qui n'allait pas : « aucun passage par l'Accueil, même bref » lisait un journal armé à l'étape 3, qui
    n'avait jamais vu `/tabs/home`.
  - Correctif : `e2e/specs/functional.spec.ts`. Le journal est armé avant la première entrée et l'étape 1 affirme
    qu'il relève le passage par `/tabs/home`. L'étape 3 affirme que le journal relève l'entrée vers Messages, puis
    qu'aucun nouveau passage par l'Accueil n'y figure. Cette assertion passe avant celle sur `app-home`.
  - Preuve rouge : mutation ME6 (la garde envoie d'abord vers `/tabs/home`, puis navigue vers `/tabs/messages`),
    recompilation prouvée (builds 1 → 2, aucun échec). Rouge sur « aucun passage par l'Accueil, même bref ».
    Restaurée, recompilée (2 → 3), scénario vert.
  - Scénario rejoué seul sur un banc `--serve-only` : vert avant et après la mutation. Banc arrêté, ports libres,
    aucun conteneur e2e. Version du scénario inchangée (1) : l'attendu du catalogue ne change pas.

**Relecture du correctif comme correctif** (ce qu'il casse ailleurs) :

- `navigate([prefix])` : l'enfant `''` de `MSS_ROUTES` porte `landingPageGuard`, sous `canActivateChild:
  [mailboxGuard]`. Le chemin est celui de l'entrée sans destination, déjà couvert par `landing-page.guard.spec.ts`
  (routage réel). Seul weda2 fournit `MSS_MODULE_PREFIX` (`/messagerie`).
- Le parcours e2e Angular qui joue « Réessayer » (panne de la liste des messageries) attend seulement que l'écran
  de panne disparaisse, puis navigue lui-même : il ne dépend pas de l'adresse d'arrivée. Il sera rejoué par `/e2e`.
- Les cinq autres retours lisent le réglage après `open` ou `switchTo`, ou avec la boîte restée ouverte
  (accès suspendu) : inchangés.
- Mobile : seul le test e2e change. Aucun fichier de `src/`.

**Validation** :

- client-angular : suites complètes sur l'arbre final — mss-lib 210 fichiers, 2 545 tests ; weda2 107 fichiers,
  2 686 tests ; build weda2 vert. ESLint propre sur le composant. Vert marqué (`cff2d4a2` + arbre modifié).
- client-mobile : commit `d08020d` poussé (test e2e seul, aucun fichier de `src/`). Specs e2e compilées
  (`tsc -p e2e/tsconfig.json`), ESLint propre, build vert au push. Suite unitaire complète non rejouée, donc vert
  **non marqué** : la suite sera rejouée par la chaîne (`/lint-mobile` ou `/review`).
- api-mail et dtos-mss : non touchés par la reprise.

**Fichiers à commiter sur TFS (client-angular), en plus de la liste ci-dessus** : aucun nouveau fichier. Les deux
fichiers `libs/mss/src/features/mailbox-unavailable/mss-mailbox-unavailable.component.ts` et `.spec.ts` figuraient
déjà dans la liste ; leur contenu a changé.

**Amélioration continue** :

- `conventions/angular.md`, nouvelle entrée `reglage-de-boite-lu-boite-ouverte` : un écran sans boîte ouverte ne
  lit aucune donnée de boîte ; il rend la main à l'entrée du module.
- `conventions/e2e.md`, `precondition-du-negatif` : récidive notée par la revue (Occurrences 3 → 4), avec la
  consigne pour un journal qui sert à prouver une absence.

Serena : non utilisé — le correctif retire un appel dans un composant, sans changer de signature ; les appelants de
`LandingPageService.resolve` étaient déjà listés par la revue (Grep : 6 sites).

### Reprise 2 après /e2e

Lancée par l'humain (`/develop task-504 --reprise`) après l'arrêt de `/e2e` : 3 parcours rouges sur la voie Angular
(`questions/task-504.md`, résolue). Périmètre : les correctifs 1 à 3 de la question. Seul le fichier de specs e2e
Angular change ; aucun code d'application, aucun autre dépôt.

- **E1 — E2E-SETTINGS-007 et E2E-WEDA-004 : l'ancre « le tableau de bord est rendu » dépendait des données.**
  - Ce qui n'allait pas : les deux tests reconnaissaient le tableau de bord à `patient-widget`, rendu seulement s'il
    reste des patients avec mails non lus. Dans la voie complète, les parcours précédents ont tout lu : le widget
    affiche son état vide, et l'assertion tombe alors que l'écran est le bon.
  - Correctif : `e2e/mss-e2e/specs/functional.e2e.ts`, constante `DASHBOARD = 'mss-dashboard .mss-dashboard'` (la
    racine de l'écran), aux trois assertions. C'est la même racine que celle dont le parcours lit l'absence (« le
    tableau de bord n'est pas monté »).
  - Preuve rouge : sur un banc `--serve-only` neuf, `--grep "E2E-MAIL-002|E2E-SETTINGS-007|E2E-WEDA-004"` avec le
    test d'avant : 2 rouges sur « le tableau de bord est rendu » (`patient-widget` introuvable), « tout marquer lu »
    étant passé avant. Avec le test corrigé, même séquence : verts.
  - Les tests attrapent toujours leur défaut : mutation E1 (le service ignore le choix) rejouée, bundle muté servi
    (`T504_E1` présent), E2E-SETTINGS-007 rouge sur « l'entrée suivante ouvre la liste des messages » et
    E2E-WEDA-004 rouge sur « embarqué, « Tableau de bord » choisi : le tableau de bord ». Restaurée, bundle relu
    (`T504_E1` absent).
- **E2 — E2E-MAILBOX-007 : course entre la navigation du test et celle de la bascule de boîte.**
  - Ce qui n'allait pas : le sélecteur de boîte lit désormais la page d'arrivée (`landingPage.resolve()`, appel
    HTTP) avant de naviguer. Le test naviguait vers la liste aussitôt après le clic ; la navigation de la bascule
    arrivait après et ramenait au tableau de bord.
  - Correctif : le test attend la page d'arrivée (`toHaveURL(/\/messagerie\/dashboard$/)`, « la bascule rend la
    main à la page d'arrivée ») avant sa propre navigation. Ses assertions ne changent pas, la version du scénario
    non plus (1).
  - Preuve rouge : test d'avant joué seul sur le banc, rouge sur le clic du dossier INBOX (introuvable, 15 s), comme
    aux deux essais de la voie. Test corrigé : vert.
  - Le code du sélecteur n'est pas modifié : c'est l'option A de la question, recommandée. Le point reste ouvert
    pour l'humain (A3, ci-dessous).

**Relecture du correctif comme correctif** (ce qu'il casse ailleurs) :

- Autres usages de `patient-widget` dans la suite Angular : E2E-DASH-001 (« le widget patients est rendu ») et le
  parcours du widget lui-même. Ils jugent le widget, pas l'écran, et déposent ou supposent les non lus du seed :
  inchangés.
- Autre test qui change de boîte (`button.mailbox-item`, embarqué, ligne 4627) : il attend « la boîte courante est
  la seconde boîte » avant de juger, et ne navigue pas lui-même. Vert dans la voie et au rejeu.
- Suite mobile : aucun changement, et la voie mobile est verte sur ce code (91 verts).
- Rejeu sur le banc, code restauré : E2E-MAIL-002, E2E-MAILBOX-001 à 007, E2E-SETTINGS-007, E2E-WEDA-001 à 004 :
  13 verts. E2E-DASH-001, ajouté au rejeu, est rouge sur « le widget patients est rendu » : le banc avait déjà joué
  deux fois « tout marquer lu », il ne restait aucun non lu du seed. C'est un effet du rejeu, pas du correctif
  (vert dans la voie complète du même code) ; la voie complète de `/e2e` le rejuge sur un banc neuf.

**A3 — arbitrage humain ouvert (ne bloque pas)** : entre le clic sur une boîte et la navigation, l'écran de
l'ancienne boîte reste affiché le temps de lire le réglage (3 s au plus si la lecture traîne), et une navigation
faite par la personne pendant ce délai est écrasée. Option A, appliquée : garder ce comportement. Option B :
naviguer aussitôt vers la page de l'hôte puis corriger, au prix d'un passage visible par le tableau de bord.

**Validation** :

- client-angular : specs e2e compilées (`npx tsc -p e2e/mss-e2e/tsconfig.json`), ESLint sans erreur sur le spec.
  Suites complètes rejouées sur l'arbre final, après la dernière retouche de mise en forme : mss-lib 210 fichiers,
  2 545 tests ; weda2 107 fichiers, 2 686 tests ; build weda2 vert. Vert marqué (`cff2d4a2` + arbre modifié).
- Banc `--serve-only` arrêté par le fichier STOP, ports libres, aucun conteneur e2e ; les deux fichiers STOP retirés.
- api-mail, dtos-mss et client-mobile : non touchés par la reprise (verts marqués toujours valides).

**Fichiers à commiter sur TFS (client-angular)** : aucun nouveau fichier. `e2e/mss-e2e/specs/functional.e2e.ts`
figurait déjà dans la liste ; son contenu a changé (bloc « task-504 » et E2E-MAILBOX-007).

**Amélioration continue** :

- `conventions/e2e.md`, `ancre-conditionnelle` : récidive (Occurrences 1 → 2), avec la consigne d'ouvrir le
  template du composant avant de choisir une ancre.
- `conventions/e2e.md`, `accueil-selon-l-hote` : récidive (Occurrences 1 → 2), avec la consigne de chercher les
  tests qui font le geste puis naviguent quand une task ajoute une attente avant une navigation du produit.
- `conventions/e2e.md`, nouvelle entrée `scenario-neuf-vu-vert-seul` : un scénario neuf se rejoue au moins une fois
  après un parcours qui consomme les données du seed (`--grep "E2E-MAIL-002|E2E-…"`).

Serena : non utilisé — la reprise ne touche qu'un fichier de specs e2e, hors des projets indexés par le serveur de
langage ; les autres usages de `patient-widget` et de `mailbox-item` ont été cherchés par Grep.

## Sonar log

Analyse complète d'api-mail sur `ba23f1dd` (serveur SonarQube 9.9.8, propriété `sonar.login`), 2026-12-09.

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,1 %
- Phase 1 — Issues fixées : 0 (aucune issue ni hotspot sur le nouveau code)
- Phase 1 — Tests ajoutés : 0. Les lignes ajoutées par la task dans `SettingsController.cs` sont couvertes
  (2 lignes à couvrir, 0 non couverte, 0 condition non couverte).
- Phase 2 (legacy) : non jouée, les cibles du projet sont déjà tenues (0 issue ouverte sur le projet)
- Phase 2 — Issues fixées : 0
- Phase 2 — Issues restantes : 0
- Build / tests : ✓ build Release vert ; domaine 388, application 4 458, infrastructure 756, API 1 436,
  intégration 1 429 (17 ignorés). Aucun commit : le code d'api-mail n'a pas changé depuis `/develop`.

**Incident d'outillage, sans lien avec la task** : la première passe d'intégration, jouée entre 00:00 et 01:00,
a rendu trois rouges, les trois tests « du jour » connus pour échouer dans cette fenêtre (message daté en heure
locale, recherche `SINCE` évaluée en UTC par Dovecot) : `FilterTodayEmailsShouldReturnOnlyTodayAsyncAsync`,
`GetFolderTodayAsync_Inbox_ShouldReturnTheMessageOfTheDayAsync` et
`GetFolderNotSeenTodayAsync_Inbox_ShouldReturnTheUnreadMessageOfTheDayAsync`. L'analyse n'a pas été envoyée sur
cette passe. Rejouée à 01:01, la passe est verte (1 429 / 1 429), puis l'analyse a été envoyée.

**Second passage, après la reprise 2 (2026-12-09)** : analyse **non rejouée**, réutilisée. La reprise n'a touché que
le fichier de specs e2e de client-angular ; api-mail est au même commit. Vérifié sur le serveur : la dernière analyse
du projet porte la révision `ba23f1dd`, le HEAD courant ; Quality Gate OK (new_coverage 96,1 %), 0 issue ouverte.
Les KPIs ci-dessous valent donc pour le code qui part en PR.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,1 % | 96,1 % | 0 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 0 | 0 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

`conventions/csharp.md` : rien à ajouter, aucune règle corrigée à la main.

## Lint log

ESLint sur les 17 fichiers source écrits par la task dans `Client/Angular/front` (16 de `libs/mss`, plus
l'intercepteur d'erreurs de weda2), arbre non commité sur `cff2d4a2`, branche `feature/nova-mss-weda-integration`.
Les specs et les gabarits HTML sont hors du périmètre d'ESLint sur ce dépôt. Lint ciblé par fichier, comme depuis
task-367 : `nx affected --projects=tag:scope:mss` ne restreint pas le périmètre sur ce workspace, et l'arbre porte
aussi les fichiers de task-494 de l'humain, que la forge ne corrige pas.

| Iter | Errors before | Errors after | Δ | Warnings before | Warnings after | Build | Tests |
|------|---------------|--------------|---|-----------------|----------------|-------|-------|
| 0 (baseline) | 0 | 0 | 0 | 7 | 7 | non rejoué | non rejoué |

- **Lint propre : 0 erreur, aucune correction.** Aucun fichier modifié par cette étape : le vert de `/develop`
  (reprise 1) tient pour l'arbre (`green.py check` : vert), build et suites non rejoués.
- Les 7 avertissements sont antérieurs à la task, sur des lignes qu'elle n'a pas écrites (`git diff -U0 HEAD`) :
  `max-lines` sur `mss-api.service.ts` et `mss-settings.component.ts`, déjà au-delà de 500 lignes avant la task, et
  5 `jsdoc/require-example` (4 dans `mss-api.service.ts`, 1 dans `mss-settings.component.ts`, `loadMailServer`).
- `conventions/angular.md` : rien à ajouter, aucune règle corrigée à la main.

**Second passage, après la reprise 2 (2026-12-09)** : mêmes 17 fichiers source, plus le fichier de specs e2e que la
reprise a retouché (`e2e/mss-e2e/specs/functional.e2e.ts`, lu par ESLint à la différence des `*.spec.ts`).
**0 erreur, aucune correction.** 12 avertissements : les 7 déjà relevés, et 5 dans le fichier e2e (`max-lines`,
4 `jsdoc/require-example`), sur des lignes que la task n'a pas écrites. Aucun fichier modifié par cette étape :
le vert de `/develop` (reprise 2) tient pour l'arbre.

## Lint mobile log

- **Périmètre** : `client-mobile`, branche `feat/task-504-page-d-arrivee-au-choix-de-la-personne`, HEAD `d08020d6` (18 fichiers touchés par la task depuis `origin/develop`).
- **Baseline** (`npm run lint`, `ng lint`) : **0 erreur, 0 avertissement** — « All files pass linting ».
- **Itérations** : 0 sur 5. Aucune correction, ni automatique ni manuelle. Aucun commit de cette étape.
- **Consignes** : `conventions/angular.md` inchangé (aucune règle corrigée à la main).
- **Filet de non-régression, sur le code final** : `npm run build` vert ; `npm test -- --watch=false --browsers=ChromeHeadless` vert, **2 323 tests, 0 échec**.
- **Marqueur vert** : `client-mobile d08020d6` marqué par `/lint-mobile`. Le vert de `/develop` ne tenait plus depuis le commit de la reprise 1 (`9c07a0a4` → `d08020d6`, test e2e seul) : la suite complète a été rejouée ici, `/review` n'aura pas à la rejouer.

**Second passage, après la reprise 2 (2026-12-09)** : client-mobile n'a pas changé (HEAD `d08020d6`, arbre propre).
`npm run lint` rejoué : **0 erreur, 0 avertissement**. Build et suite non rejoués : le vert marqué par le premier
passage tient pour ce commit (`green.py check` : vert).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED (2026-12-09)

Code relu : api-mail `ba23f1dd`, dtos-mss `cabda1a6`, client-mobile `9c07a0a4`, client-angular arbre non commité
sur `cff2d4a2` (fichiers de la task seulement). Ni build, ni test, ni PR dans ce mode.

Le relecteur indépendant rend APPROVED avec sept suggestions (S1 à S7). Le verdict est relevé à CHANGES REQUESTED
après vérification dans le code de S4 : c'est un écart réel à la règle 4 de l'US, corrigeable en quelques lignes,
et il coûte le moins cher maintenant. Un seul bloquant, corrigeable : reprise 1.

Serena : utilisé (4 recherches) — `serena-apimail` 1 (appelants de `IUserSettingsRepository.SaveSettingsAsync`),
`serena-angular` 3 (appelants de `ComposeIntentLauncherService.take`, de `MSS_HOME_PAGE`, de
`MssApiService.getUserSettings`). Mobile : Grep.

#### Consommateurs du contrat (`contract_impact.py check`, sortie 0)

- `api-mcp : aucun impact`
- `client-mobile : aucun impact` (avertissement : 14 champs lus absents de `origin/develop`, lecture tolérante)
- `client-angular : aucun impact` (avertissement : 13 champs lus absents de `origin/develop`, lecture tolérante)

#### Règle 1b — comportement → test d'intégration → preuve rouge

Tests : `tests/mss.mail.integration.tests/UseCases/FolderOperationsEndToEndTests.LandingPage.cs`, vraie pile HTTP,
PostgreSQL du fixture, vrai journal d'audit. Seul `IMailServerResolver` est simulé, et la task ne le touche pas.

| Comportement atteignable par endpoint | Test d'intégration | Preuve rouge |
|---|---|---|
| Jamais choisi : `landingPage` absent ou nul, jamais une valeur par défaut (`GET getsettings`) | `TheLandingPage_IsAbsentUntilChosen_IsKeptForEachPersonOfTheBox_AndEachSaveIsTracedToItsAuthor` | M2 (défaut `Dashboard` posé à la lecture) |
| Choix « messagerie » puis « tableau de bord » relus (`POST` puis `GET`) | même test | M1 (champ annulé avant l'écriture) |
| Deux personnes de la même boîte, chacune son choix | même test (titulaire et délégataire) | M1 |
| Chaque enregistrement tracé au nom de la personne réelle (règle 14) | même test : 5 traces `SettingsChanged`, 4 du titulaire et 1 du délégataire, aucune en acte système | M3 (`[Audited]` remplacé par `[TraceExempt]`) |
| Un autre réglage enregistré garde la page d'arrivée | même test (`PageSize = 25`) | M1 |
| Valeur hors énumération : 400 `problem+json`, réglage précédent intact | `ALandingPageOutsideTheEnumeration_IsRefusedAsProblemJson_AndThePreviousSettingsAreKept` (2, -1, 99) | Rouge avant le correctif : « Attendu 400, reçu 200 » |

Verrou 1b tenu. Côté clients, le test d'intégration est le scénario e2e : E2E-SETTINGS-007 (mobile et Angular) et
E2E-WEDA-004 (Angular), au catalogue en version 1, déclarés en version 1 dans les tests, vus rouges (E1 à E3,
ME1 à ME5).

#### Verdict par dépôt

- **dtos-mss** — ✅ `UserSettingsDto.LandingPage` nullable, sans valeur par défaut. Ajout de champ seul.
- **api-mail** — ✅ `SettingsController` : valeur hors énumération refusée avant toute écriture, 400 `problem+json`
  par le `GlobalExceptionHandler` (règle 12), `[Audited(SettingsChanged)]` inchangé (règle 14). Le contrôleur est
  le seul appelant de production de `SaveSettingsAsync`. Catalogue e2e conforme.
- **client-mobile** — ✅ garde, routage, entrée par `/tabs` après e-CPS et Pro Santé Connect, adresse mémorisée
  prioritaire, cartes des réglages, tests unitaires. ⚠️ le test e2e porte un négatif non prouvé (R2 ci-dessous).
- **client-angular** — ✅ service, garde, cinq des six retours, intercepteur silencieux, cartes des réglages,
  tests unitaires et e2e. ❌ `mss-mailbox-unavailable.component.ts` (B1 ci-dessous).

#### À corriger par la reprise

- **B1 (bloquant, weda2) — l'écran « messagerie indisponible » lit le réglage avant qu'une boîte soit ouverte.**
  - Fichier : `libs/mss/src/features/mailbox-unavailable/mss-mailbox-unavailable.component.ts`, `retry()`.
  - Constat : `session.initialize()` relit la liste et n'ouvre aucune boîte (c'est `mailboxGuard` qui ouvre, à la
    navigation suivante). `landingPage.resolve()` part donc sans boîte ouverte, et le serveur répond pour la boîte
    par défaut. Quand la garde ouvre ensuite une autre boîte (boîte désignée par Weda), la page ouverte est celle
    d'une autre boîte. La règle 4 dit : « le réglage lu est celui de la boîte qui vient de s'ouvrir ». Le
    commentaire du fichier affirme la même chose, à tort.
  - S'y ajoutent une lecture inutile quand la garde mène au choix ou au rattachement, et, dans Weda avec
    « Tableau de bord », l'attente de l'intention d'envoi avant même la navigation.
  - Correctif attendu : naviguer vers le préfixe seul et laisser `landingPageGuard` résoudre la page, après
    `mailboxGuard`. Retirer l'injection devenue inutile et corriger le commentaire.
  - Test attendu, vu rouge : après un « Réessayer » réussi, le composant navigue vers le préfixe seul et ne lit
    pas le réglage lui-même.
  - Prévention (règle d'or) : une consigne dans `conventions/angular.md` — un réglage de boîte ne se lit qu'une
    fois la boîte ouverte ; un écran sans boîte ouverte rend la main à la garde d'entrée.
- **R2 (à corriger dans la même passe, mobile) — négatif sans présence d'avant dans E2E-SETTINGS-007.**
  - Fichier : `Client/Mobile/e2e/specs/functional.spec.ts`, étape 3.
  - Constat : « aucun passage par l'Accueil, même bref » lit un journal armé à l'étape 3, qui n'a jamais vu
    `/tabs/home`. Rien ne prouve que le journal relève une navigation du routeur, et aucune mutation n'a fait
    tomber cette assertion. Consigne `precondition-du-negatif` de `conventions/e2e.md`, que la version Angular du
    même scénario applique.
  - Correctif attendu : armer le journal avant l'étape 1 et y affirmer `/tabs/home`, puis affirmer à l'étape 3
    qu'aucun nouveau passage n'y figure.
  - Preuve attendue : une mutation qui fait passer l'entrée par l'Accueil avant Messages tombe sur cette
    assertion, recompilation prouvée (`mutation-non-servie`). Le scénario est rejoué seul, sur un banc
    `--serve-only`.

#### Arbitrage humain

Ces points ne bloquent pas. Ils vont dans la PR, à trancher au merge.

- **A1 (weda2 dans Weda) — attente sans écran quand « Tableau de bord » est choisi.**
  - Pour savoir si une intention d'envoi doit ouvrir la rédaction (règle 5), l'entrée attend la réponse de l'hôte
    avant d'activer une page. L'hôte peut mettre du temps (conversion d'un document), et le cadre reste vide
    pendant ce temps, sans le message de préparation que la messagerie affichait.
  - Sans choix, ou avec « Messagerie », rien ne change. Le résultat est juste, c'est l'attente qui se dégrade.
  - Recommandation de la forge : accepter pour cette US, et ouvrir une task de suivi pour que l'hôte expose un
    signal immédiat « une rédaction est demandée ».
- **A2 (mobile) — choix de boîte à la connexion.** Un compte à plusieurs boîtes sans boîte par défaut passe par
  l'écran de choix, qui ouvre toujours l'onglet Messages. L'US dit « après un changement de boîte, comme
  aujourd'hui » et ne tranche pas ce cas. Recommandation : laisser tel quel, sauf avis contraire.

#### Suggestions (non bloquantes)

- S2 (weda2) : le réglage est lu une fois à l'entrée, puis relu par la page ouverte. Coût faible (cache serveur),
  absence de cache client justifiée dans le service.
- S3 (weda2) : l'entrée par le préfixe nu ne garde plus les paramètres de requête ni le fragment. Aucun appelant
  trouvé qui en dépende.
- S5 (weda2) : le cadre de la carte sélectionnée repose sur le jeton `--ds-color-brand`, défini nulle part.
  Antérieur à la task, hérité par les nouvelles cartes ; la coche distingue la sélection. Task de suivi à ouvrir.
- S6 (weda2) : les retours de la règle 4 (après changement de boîte, par exemple) ne sont couverts qu'en
  unitaire. Le catalogue n'exige pas de parcours.

### Passage 2 (revue anticipée) — APPROVED (2026-12-09)

**approved at** : api-mail `ba23f1dd`, dtos-mss `cabda1a6`, client-mobile `d08020d6`, client-angular arbre non
commité sur `cff2d4a2`.

Le diff de la reprise 1 a été relu en premier, pour ce qu'il casse : client-mobile `9c07a0a..d08020d` (le test
e2e seul) et, sur weda2, les deux fichiers de l'écran « messagerie indisponible ». Ni build, ni test, ni PR dans
ce mode.

Serena : utilisé (3 recherches) — `serena-angular` : références de `LandingPageService.resolve`, de
`MssMailboxUnavailableComponent`, de `MailboxSessionStore.initialize`. Mobile : Read et Grep.

#### Consommateurs du contrat (`contract_impact.py check`, sortie 0)

- `api-mcp : aucun impact`
- `client-mobile : aucun impact` (avertissement : 14 champs lus absents de `origin/develop`, lecture tolérante)
- `client-angular : aucun impact` (avertissement : 13 champs lus absents de `origin/develop`, lecture tolérante)

#### Règle 1b et scénarios

api-mail et dtos-mss ne sont pas touchés par la reprise : la table du passage 1 tient. E2E-SETTINGS-007 reste en
version 1 au catalogue et dans les deux clients (l'attendu n'a pas changé, seule sa preuve est renforcée).

#### Ce que la reprise casse : rien de trouvé

- La navigation vers le préfixe seul aboutit dans chaque cas de décision de la garde de boîte : boîte ouverte
  directement, boîte désignée par l'hôte, écran de choix, rattachement, Pro Santé Connect requis. L'adresse est
  absolue et diffère de l'adresse courante, donc les gardes se déclenchent. Ni boucle ni page blanche :
  `landingPageGuard` rend toujours une adresse, et la lecture du réglage ne rejette jamais.
- `MssMailboxUnavailableComponent` n'est référencé que par sa route et son spec. Plus aucune lecture du réglage
  hors d'une boîte ouverte : restent la garde et cinq écrans, chacun après `open` ou `switchTo`, ou avec la boîte
  restée ouverte.
- Le seul parcours e2e qui joue « Réessayer » (E2E-MAILBOX-002, Angular) attend la disparition de l'écran de
  panne puis navigue lui-même : il ne dépend pas de l'adresse d'arrivée. `/e2e` le rejouera.

#### Constats du passage 1

- **B1 — corrigé.** L'écran ne lit plus le réglage. La lecture part de `landingPageGuard`, après l'ouverture de la
  boîte par `mailboxGuard` : l'en-tête de boîte est celui de la boîte qui vient de s'ouvrir, boîte désignée
  comprise (règle 4). Le test modifié est une égalité stricte sur la destination et tombe sur l'ancien code.
  Consigne `reglage-de-boite-lu-boite-ouverte` ajoutée à `conventions/angular.md`.
- **R2 — corrigé.** Le journal est armé avant la première entrée et l'étape 1 y affirme `/tabs/home`. L'étape 3
  affirme que le journal relève l'entrée vers Messages, puis l'absence de l'Accueil. Mutation ME6 rouge sur
  « aucun passage par l'Accueil, même bref », recompilation prouvée, puis vert après restauration.

#### Suggestions (non bloquantes)

- S8 (weda2, antérieur à la task) : sur l'écran de panne, « Réessayer » redevient actif avant la fin de la
  navigation. Si la liste retombe en panne entre la relecture de l'écran et celle de la garde, l'écran reste sans
  dire « toujours indisponible ». Défaut de task-378, non aggravé par la reprise. Task de suivi possible.
- S9 (weda2) : la règle 4 sur le chemin « Réessayer » tient par composition (composant, ordre des gardes, table
  des routes), pas par un test qui joint la vraie garde de boîte et la garde d'arrivée. Renfort peu coûteux : une
  assertion d'adresse d'arrivée dans E2E-MAILBOX-002.
- S10 (mobile, à surveiller à `/e2e`) : l'étape 3 d'E2E-SETTINGS-007 suppose le réglage lu en moins de 3 s au
  rechargement. Sur un poste chargé, un dépassement ferait un rouge sur « l'entrée suivante ouvre l'onglet
  Messages ».
- Observation (antérieure) : l'application autonome `apps/mss` monte les routes à la racine sans fournir le
  préfixe du module ; les retours vers `/mss/…` n'y correspondent à aucune route, pour les six écrans.

Les arbitrages A1 et A2 du passage 1 restent ouverts : ils vont dans la PR.

### Passage 3 (revue anticipée) — APPROVED (2026-12-09)

Après la reprise 2, lancée par l'humain à la suite de `/e2e` rouge. Le diff de la reprise est lu en premier : un seul
fichier, `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts` (arbre non commité), 4 retouches. Aucun code
d'application, aucun autre dépôt : api-mail, dtos-mss et client-mobile sont aux SHA approuvés au passage 2.

**Ce que le correctif aurait pu casser — rien trouvé** (relecteur indépendant, code en main) :

- L'attente ajoutée à E2E-MAILBOX-007 ne peut pas passer à tort : l'adresse est `/messagerie/mail` avant le clic, donc
  `/messagerie/dashboard` ne peut pas correspondre d'avance, et un clic sans effet tombe en délai. Il ne reste pas de
  course après elle : la navigation du sélecteur (`mailbox-switcher.component.ts`) est la seule navigation tardive.
- Elle n'est pas polluée par E2E-SETTINGS-007 ni E2E-WEDA-004 : ces deux parcours n'écrivent le réglage que dans la
  boîte praticien, et la bascule lit celui de la seconde boîte.
- La nouvelle ancre du tableau de bord est la racine dont l'étape 3 du parcours lit l'absence (« le tableau de bord
  n'est pas monté ») : la présence d'avant et l'absence d'après se lisent sur le même élément
  (`precondition-du-negatif`). Les assertions qui attrapent le défaut (adresses, relectures du serveur, journal des
  pages) sont inchangées.
- Les six appelants de `LandingPageService.resolve` : la garde d'entrée (une navigation plus récente l'annule,
  E2E-MAILBOX-002 la traverse), le sélecteur, et quatre écrans de retour qu'aucun test e2e Angular ne clique.
  E2E-MAILBOX-001 (embarqué) ne navigue pas lui-même. Le mobile ne lit pas la page d'arrivée à la bascule.

**Constats de `/e2e` corrigés** :

| Constat | État | Preuve |
|---|---|---|
| E2E-SETTINGS-007 et E2E-WEDA-004 : ancre `patient-widget` dépendante des données | corrigé | rouge reproduit avec l'ancien test après « tout marquer lu », vert avec le test corrigé ; mutation E1 rejouée, rouge sur les assertions attendues |
| E2E-MAILBOX-007 : course avec la navigation de la bascule | corrigé | ancien test rouge joué seul, test corrigé vert |

Les trois tests prouvent toujours leur scénario du catalogue (avis du relecteur : oui pour les trois).

**Règle 1b** : inchangée depuis le passage 1 (aucun code backend dans la reprise).

**Contrat lu par les consommateurs** (`contract_impact.py check`, sortie 0) :

- `api-mcp        : aucun impact`
- `client-mobile  : aucun impact`
- `client-angular : aucun impact`

**Clause de DOD sur les parcours** : E2E-SETTINGS-007 et E2E-WEDA-004 sont au catalogue en version 1, la version que
les tests déclarent ; E2E-MAILBOX-007 reste en version 1, son attendu ne change pas.

#### Arbitrage humain

- **A3 — le délai de la bascule de boîte.** Après le clic sur une autre boîte, l'écran en cours est reconstruit pour
  la nouvelle boîte et reste utilisable le temps de lire le réglage (un aller-retour, 3 s au plus), puis l'écran
  saute à la page d'arrivée. Aucune donnée de l'ancienne boîte n'est affichée, et les actions portent sur la boîte
  ouverte. Le coût : un clic fait pendant ce délai est écrasé par la navigation tardive. C'est nouveau avec la task.
  Recommandation de la forge : garder (option A). L'alternative, naviguer aussitôt puis corriger, fait passer par le
  tableau de bord une personne qui a choisi la messagerie.
- **A4 — dans Weda, « Tableau de bord » choisi : l'entrée attend la réponse de l'hôte sur l'intention d'envoi.**
  `resolve()` demande à l'hôte s'il a une rédaction à ouvrir avant d'ouvrir le tableau de bord. Si Weda accepte
  l'intégration mais ne répond pas, l'entrée attend jusqu'au délai du pont (`GET_COMPOSE_INTENT_TIMEOUT_MS`, 120 s),
  puis ouvre la messagerie. Avant la task, l'écran de la messagerie s'affichait pendant cette attente. Cas rare
  (hôte défaillant), borné, sans perte de données. Recommandation de la forge : accepter pour cette task, et ouvrir
  une task si le cas se présente en recette (borner l'attente côté `resolve()` est un choix produit : une intention
  arrivée après le délai n'ouvrirait plus la rédaction).

#### Suggestions (non bloquantes)

- **S11** — E2E-MAILBOX-007 suppose « rien de choisi dans la seconde boîte » sans le poser. Vrai aujourd'hui (aucun
  test n'y écrit le réglage) ; s'il casse, c'est un rouge franc, jamais un faux vert. Durcissement : remettre le
  réglage à « rien de choisi » dans la seconde boîte avant la bascule.
- **S12** — l'ancre `mss-dashboard .mss-dashboard` prouve « monté », pas « rempli ». Suffisant pour un parcours de
  page d'arrivée (un tableau de bord vide est l'affaire d'E2E-DASH-001). Plus strict, toujours indépendant des
  données : le premier titre de section (`.mss-dashboard__section-title`).
- **S13** — commentaires périmés dans le code d'application : `mailbox-switcher.component.ts` (« la nouvelle boîte
  s'ouvre sur sa boîte de réception ») et `mss-mailbox-management.component.ts`, qui ne disent pas la page d'arrivée.
- **S14** — E2E-DASH-001 exige `patient-widget`, donc des non lus du seed : vert en tête de voie, rouge sur un banc
  déjà consommé. À durcir dans une task de suivi (accepter l'état vide, ou déposer son propre non lu).
- **S15** — « le choix s'applique après un changement de boîte » n'a pas de preuve e2e côté Angular, seulement des
  tests unitaires. La DOD ne la demande pas.

Serena : utilisé (1 recherche — `find_referencing_symbols` sur `LandingPageService/resolve`, 6 appelants, concordant
avec Grep).

**approved at** : api-mail `ba23f1dd`, dtos-mss `cabda1a6`, client-mobile `d08020d6`, client-angular arbre non commité
sur `cff2d4a2` (vert marqué par `/develop`, reprise 2).

### Validation finale — APPROVED

Jouée le 2026-12-09, après `/sonar`, `/lint-angular`, `/lint-mobile` et `/e2e` (second passage, vert).

| Contrôle | Résultat |
|---|---|
| Build + tests api-mail | vert de `/develop` réutilisé (`ba23f1dd`, marqueur vérifié) ; suite complète rejouée sous couverture par `/sonar` sur le même commit |
| Build + tests client-mobile | vert de `/lint-mobile` réutilisé (`d08020d6`) : build de production vert, Karma 2 323 sur 2 323 |
| Build + tests client-angular | vert de `/develop` (reprise 2) réutilisé (`cff2d4a2` + arbre de travail, empreinte inchangée) : `nx test mss-lib` 2 545, `nx test weda2` 2 686, `nx build weda2` vert |
| Build dtos-mss | rejoué par `/review` (aucun marqueur) : 0 erreur, 0 avertissement. Vert marqué (`cabda1a6`) |
| Règle 1b (4a) | inchangée depuis le passage 1 : deux tests de bout en bout lisent le champ dans la réponse réelle, vus rouges (avant correctif et trois mutations) |
| Verrou e2e (4b) | `## E2E log` présent, **E2E : vert** : voie mobile réutilisée (91 verts, même empreinte), voie Angular jouée sur le code approuvé (115 verts) |
| Contrat (4c) | `contract_impact.py check`, sortie 0 : `api-mcp : aucun impact`, `client-mobile : aucun impact`, `client-angular : aucun impact` |
| Diff depuis l'approbation | vide : `/sonar` a réutilisé son analyse, les deux lints n'ont modifié aucun fichier, les trois HEAD et l'arbre weda2 sont ceux du passage 3 |
| Synchronisation avec `develop` | rien à fusionner : les trois branches contiennent `origin/develop` |

- Serena : non utilisé à ce passage (aucun diff à relire depuis l'approbation).

**Definition of Done**

| Ligne | État |
|---|---|
| Build et tests des quatre dépôts | ✓ |
| dtos-mss : champ ajouté, absent tant que rien n'est choisi ; paquet publié, api-mail monté ; miroirs TypeScript | ✓ 654.0.0 ; `landingPage` dans les modèles des deux clients |
| Test d'intégration de bout en bout de `POST api/v1/Settings` puis `GET …/getsettings`, vu rouge | ✓ `FolderOperationsEndToEndTests.LandingPage.cs` (2 tests, les cinq cas de la DOD) |
| weda2 : cartes dans « Organisation », règles 2 à 7, tests unitaires | ✓ vus rouges par mutation (W1 à W6f, S1 à S8, MS1 à MS4) |
| Mobile : cartes dans « Organisation », règles 2 à 7, tests unitaires | ✓ vus rouges par mutation (G1 à G6, L1 à L3, U1, P1 à P6) |
| E2E-SETTINGS-007 v1 au catalogue et dans les deux clients | ✓ vert sur les deux voies |
| E2E-WEDA-004 v1 (angular requis, mobile non applicable) | ✓ vert |
| E2E-WEDA-001, E2E-WEDA-003 et E2E-DASH-001 verts sans changement de version | ✓ verts dans la voie Angular, versions inchangées |
| client-angular : fichiers listés pour le commit TFS, avec la raison de chacun | ✓ `## Develop log`, repris dans `## PRs` |
| Libellés en français, `data-testid` sur le champ et sur chaque carte | ✓ `settings-landing-page`, `-dashboard`, `-mail` dans les deux clients |
| Aucune donnée de santé en clair dans les logs | ✓ le code ajouté n'écrit aucun journal |
| Référence Stitch (best-effort) | écran `settings` réutilisé ; les deux cartes restent à ajouter par l'humain |

**Verdict : APPROVED.** Les arbitrages A1 à A4 sont portés en tête de la revue de code de chaque PR, avec la
recommandation de la forge.

## E2E log

> ⚠️ **Quarantaine de plus de 14 jours** : E2E-COMPOSE-002 (angular, `live-ai.e2e.ts`), posée le 2026-10-09 (61 jours), task de correction task-350 **archivée**. Un test en quarantaine ne protège rien : sa correction, ou la levée de la quarantaine, est due.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail, dtos-mss et client-mobile touchés ; inchangés depuis le passage vert | ♻️ réutilisée (verte task-504, 2026-12-09 01:28) | 91 verts, 0 flaky, 0 rouge, 0 quarantaine | 0 s (14 min 04 s au passage joué) |
| angular | api-mail, dtos-mss et client-angular touchés | ✅ verte (jouée) | 115 verts, 0 flaky, 0 rouge, 1 quarantaine (verte) | 16 min 59 s |

- Code joué : api-mail `ba23f1dd`, client-mobile `d08020d6`, client-angular arbre non commité sur `cff2d4a2` (après la reprise 2).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (`feat/task-504-page-d-arrivee-au-choix-de-la-personne`).
- Quarantaines : E2E-COMPOSE-002 [angular] — verte à ce run — task-350 (voir l'alerte en tête).
- Divergences ouvertes : 9, toutes côté mobile (E2E-SEARCH-001, 004 à 010, 012 — tasks de résorption task-450 et task-451, non commencées).
- Parcours touchés sans spec e2e modifié : aucun (les deux clients modifient leurs specs).
- Durées : dans la norme (médiane des 10 derniers runs : mobile 15 min 07 s, angular 17 min 16 s).
- Démontage : complet (ports 5052, 4200, 8100, 47399, 3993, 3465, 3143 libres ; aucun conteneur e2e créé par ce run ne reste — les quatre conteneurs `e2e-*` arrêtés depuis 3 jours et 8 semaines sont antérieurs).
- **Premier passage (2026-12-09 01:46), rouge** : voie Angular 112 verts, 3 rouges aux deux essais — E2E-SETTINGS-007 et E2E-WEDA-004 (ancre `patient-widget` dépendante des données de la boîte), E2E-MAILBOX-007 (course avec la navigation de la bascule de boîte). Chaîne arrêtée (`questions/task-504.md`, résolue), tests corrigés par la reprise 2, approuvée au passage 3 de la revue. Les trois parcours sont verts au premier essai à ce passage.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**En quarantaine (posée par l'humain, non bloquant)** (1) :

- [angular] « rédaction — corriger l’orthographe, appliquer, envoyer : le texte corrigé arrive, la citation intacte » (E2E-COMPOSE-002) — Passed — correction : task-350

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-001 | 1 | headless | Filtrer la boîte de réception, basculer liste / conversation, ouvrir la recherche | ✅ | ✅ |
| E2E-FOLDER-001 | 1 | headless | Naviguer vers les dossiers Archive et Corbeille | ✅ | ✅ |
| E2E-PATIENT-001 | 1 | headless | Afficher la vue patients | ✅ | ✅ |
| E2E-PATIENT-002 | 2 | headless | Rattacher à la main un document sans INS à un patient choisi par recherche, puis le détacher | ✅ | ✅ |
| E2E-PATIENT-003 | 1 | headless | La fiche d'un patient ne montre pas les documents d'un autre patient du même mail | ✅ | ✅ |
| E2E-PATIENT-004 | 1 | headless | La vue « Mails du patient » reste ouverte et ses pages viennent du serveur | ✅ | — |
| E2E-CONTACT-001 | 2 | humain | Rechercher dans le carnet et interroger l'annuaire national | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-SETTINGS-001 | 1 | headless | Changer le filtre par défaut et le retrouver après rechargement | ✅ | ✅ |
| E2E-MAIL-001 | 1 | headless | Marquer un message lu puis non lu | ✅ | ✅ |
| E2E-MAIL-002 | 1 | headless | Tout sélectionner et marquer lu en masse | ✅ | ✅ |
| E2E-DETAIL-001 | 3 | headless | Répondre et transférer depuis la lecture d'un message | ✅ | ✅ |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-002 | 1 | headless | Faire corriger l'orthographe de son texte, appliquer la correction, puis envoyer | ✅ | ✅ |
| E2E-COMPOSE-003 | 1 | headless | Un envoi refusé par la messagerie laisse le brouillon intact et peut être renvoyé | ✅ | ✅ |
| E2E-COMPOSE-004 | 1 | headless | Écrire à l'adresse choisie d'un contact à plusieurs adresses, ou à son adresse par défaut | ✅ | ✅ |
| E2E-COMPOSE-005 | 1 | headless | Une remise incertaine n'est jamais présentée comme un échec à renvoyer | ✅ | ✅ |
| E2E-MAIL-003 | 1 | headless | Signaler puis ne plus signaler un message | ✅ | ✅ |
| E2E-MAIL-004 | 1 | headless | Déplacer un message vers Archive puis le ramener | ✅ | ✅ |
| E2E-MAIL-005 | 1 | headless | Un message supprimé depuis un autre logiciel quitte la liste et ne s'ouvre jamais vide | ✅ | ✅ |
| E2E-MAIL-006 | 2 | headless | Glisser sur la Corbeille un message d'un fil supprime ce message, et lui seul | ✅ | — |
| E2E-DRAFT-001 | 1 | headless | Créer un brouillon, le reprendre, le supprimer | ✅ | ✅ |
| E2E-DRAFT-002 | 1 | headless | Envoyer un message à pièce jointe après l'enregistrement automatique du brouillon | ✅ | ✅ |
| E2E-DRAFT-003 | 1 | headless | Quitter une rédaction récente ne perd rien | ✅ | ✅ |
| E2E-DRAFT-004 | 1 | headless | Une rédaction sans texte dans le corps ne laisse ni brouillon ni question | ✅ | ✅ |
| E2E-BIO-001 | 3 | headless | Acquitter un compte rendu de biologie, à son nom | ✅ | ✅ |
| E2E-BIO-002 | 1 | headless | La puce « Bio à acquitter » montre tous les résultats en attente, sur toutes les pages | ✅ | ✅ |
| E2E-BIO-003 | 2 | headless | Lire un résultat HPRIM puis l'acquitter | ✅ | ✅ |
| E2E-BIO-004 | 1 | headless | Un compte rendu acquitté puis déplacé depuis un autre client garde son acquittement | ✅ | ✅ |
| E2E-BIO-007 | 2 | headless | Un compte rendu arrivé avant la date de début du suivi ne réclame rien, et s'acquitte quand même | ✅ | ✅ |
| E2E-DASH-001 | 1 | headless | Afficher les widgets du tableau de bord | ✅ | ✅ |
| E2E-DASH-002 | 2 | headless | Le tableau de bord dit ce qui traîne, signale le retard que personne n'a pris, et ouvre la liste filtrée | ✅ | ✅ |
| E2E-DETAIL-002 | 1 | headless | Basculer entre texte brut et HTML à la lecture | ✅ | ✅ |
| E2E-DETAIL-003 | 1 | headless | Répondre à tous depuis la lecture d'un message | ✅ | ✅ |
| E2E-DETAIL-004 | 2 | headless | Lire un message avec le panneau d'actions, le masquer puis le retrouver au message suivant | ✅ | — |
| E2E-DETAIL-005 | 1 | headless | Passer rapidement d'un mail à l'autre n'affiche jamais le contenu du précédent | ✅ | ✅ |
| E2E-DETAIL-006 | 1 | headless | Après une réponse, le message d'origine dit « Vous avez répondu à ce message le… » | ✅ | ✅ |
| E2E-SETTINGS-002 | 1 | headless | Changer la vue par défaut et la retrouver après rechargement | ✅ | ✅ |
| E2E-SETTINGS-003 | 1 | headless | Lire la version du serveur de messagerie dans les Paramètres | ✅ | ✅ |
| E2E-SETTINGS-004 | 1 | headless | Paramètres indisponibles : rien n'est écrasé | ✅ | — |
| E2E-SEARCH-001 | 2 | headless | Composer ses critères puis lancer la recherche | ✅ | ✅ (v1) · divergence (task-450) |
| E2E-SEARCH-002 | 1 | headless | Un mot rare et accentué trouve le message qui le contient | ✅ | ✅ |
| E2E-SEARCH-003 | 1 | headless | Un numéro de dossier trouve son message, et un seul | ✅ | ✅ |
| E2E-SEARCH-004 | 1 | headless | Un nom de patient tapé sans accent ni majuscule trouve ses messages, puis les messages partiels | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-005 | 1 | headless | Un mot absent de la boîte affiche « Aucun résultat » | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-006 | 1 | headless | Plus de résultats qu'une page — « Voir plus » affiche la suite, jusqu'au dernier | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-007 | 1 | headless | Une recherche en échec affiche un message, et l'ancienne liste n'est plus affichée | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-009 | 1 | headless | Fermer la recherche rend le dossier à la même position ; retirer une étiquette relance sans elle | ✅ | ⛔ non joué · divergence (task-450) |
| E2E-SEARCH-010 | 1 | headless | Reconnaître un résultat et ouvrir le dossier du patient | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-012 | 1 | headless | Traiter tous les résultats d'une recherche | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-SEARCH-015 | 2 | headless | Le détail surligne ce qui a été cherché | ✅ | — |
| E2E-SEARCH-008 | 1 | headless | Restreindre la recherche à un patient et à ses biologies anormales | ✅ | ⛔ non joué · divergence (task-451) |
| E2E-ATTACH-001 | 1 | headless | Voir les pièces jointes d'un message | ✅ | ✅ |
| E2E-CONTACT-002 | 2 | headless | Créer un contact à deux adresses, le modifier sans les perdre, puis le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-001 | 1 | headless | Créer puis supprimer une signature | ✅ | ✅ |
| E2E-CONTACT-003 | 1 | headless | Créer puis supprimer un groupe de contacts | ✅ | ✅ |
| E2E-CONTACT-004 | 1 | headless | Consulter un contact depuis le carnet et lui écrire | ✅ | ✅ |
| E2E-CONTACT-005 | 1 | headless | Une fiche modifiée ne se perd pas sans confirmation, une adresse mal formée est refusée | ✅ | ✅ |
| E2E-FOLDER-002 | 1 | headless | Créer puis supprimer un dossier | ✅ | ✅ |
| E2E-FOLDER-003 | 1 | headless | Ouvrir un dossier supprimé depuis un autre logiciel | ✅ | ✅ |
| E2E-FOLDER-004 | 1 | headless | Actualiser la liste des dossiers après un changement fait dans un autre logiciel | ✅ | ✅ |
| E2E-AUTH-001 | 1 | humain | Rester connecté quand le jeton d'accès expire | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-AUTH-002 | 1 | humain | Se déconnecter | 👤 non joué (humain) | 👤 non joué (humain) |
| E2E-LIVE-001 | 1 | headless | Recevoir un nouveau message en temps réel, sans recharger | ✅ | ✅ |
| E2E-AI-001 | 1 | headless | Interroger l'assistant sur des messages sélectionnés et poser des questions de suite | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-WEDA-002 | 2 | headless | Voir le dossier Weda du patient d'un document reçu, l'ouvrir, puis importer des documents dans un dossier | ✅ | — |
| E2E-WEDA-003 | 2 | headless | Envoyer un document du dossier patient Weda par la nouvelle messagerie | ✅ | — |
| E2E-RECEIPT-001 | 1 | headless | Demander un accusé de lecture à l'envoi | ✅ | ✅ |
| E2E-RECEIPT-002 | 1 | headless | Envoyer l'accusé de lecture d'un message reçu, une seule fois | ✅ | ✅ |
| E2E-RECEIPT-003 | 1 | headless | Refuser l'accusé de lecture d'un message reçu | ✅ | ✅ |
| E2E-SECURITY-001 | 1 | headless | Un contenu reçu piégé ne s'exécute pas | ✅ | ✅ |
| E2E-MAILBOX-001 | 1 | headless | Changer de messagerie depuis l'écran mail | ✅ | ✅ |
| E2E-MAILBOX-002 | 1 | headless | api-mail indisponible à l'entrée — écran de panne puis réessai | ✅ | ✅ |
| E2E-MAILBOX-003 | 2 | headless | Rattacher ses boîtes depuis « Mes boîtes » en un geste — titulaire et membre | ✅ | ✅ |
| E2E-MAILBOX-006 | 1 | headless | Après le rattachement, l'identité d'expéditeur et la signature sont déjà là | ✅ | ✅ |
| E2E-MAILBOX-004 | 1 | headless | Ajouter une BAL déléguée par saisie — et refus de sa propre adresse | ✅ | ✅ |
| E2E-MAILBOX-005 | 1 | headless | Le délégataire refusé par l'opérateur perd l'accès, en ligne puis hors ligne ; le titulaire garde le sien | ✅ | ✅ |
| E2E-AUDIT-001 | 1 | headless | Le titulaire lit au journal le message supprimé par son délégataire, au nom du délégataire | ✅ | — |
| E2E-AUDIT-002 | 1 | headless | Le journal d'audit montre chaque action sur un mail | ✅ | — |
| E2E-SHARED-001 | 1 | headless | Une boîte partagée, une base — le patient rattaché par le titulaire est vu du délégataire, la signature reste à chacun | ✅ | ✅ |
| E2E-SHARED-002 | 1 | headless | Le délégataire écrit pour le compte du titulaire — le destinataire voit qui a écrit, sa réponse revient à la boîte | ✅ | ✅ |
| E2E-SHARED-004 | 1 | headless | Dans la conversation, un message écrit par un délégataire pour le compte de son expéditeur le dit | ✅ | ✅ |
| E2E-SHARED-005 | 1 | headless | Dans la fiche patient, l'aperçu d'un message écrit par un délégataire le dit sous « De » | ✅ | — |
| E2E-SESSION-001 | 1 | headless | Naviguer dans Weda ne multiplie pas les sessions de messagerie | ✅ | — |
| E2E-SESSION-002 | 2 | headless | Quitter weda2 autonome ne ferme pas la session partagée | ✅ | — |
| E2E-SESSION-003 | 2 | headless | La session fermée par Weda fait quitter weda2 | ✅ | — |
| E2E-SESSION-004 | 1 | headless | Sur un appareil partagé, la personne suivante n'arrive jamais dans la boîte de la précédente | ✅ | ✅ |
| E2E-AI-002 | 1 | headless | Un délégataire interroge l'assistant dans la boîte qu'il a ouverte | ✅ | ✅ |
| E2E-MAILBOX-007 | 1 | headless | Après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente | ✅ | ✅ |
| E2E-ERROR-001 | 1 | headless | Une erreur affiche un code et une référence à transmettre au support | ✅ | ✅ |
| E2E-TAG-001 | 1 | headless | Choisir un tag de la boîte dans la liste, créer un tag de plusieurs mots | ✅ | ✅ |
| E2E-TAG-002 | 2 | headless | Les tags système classent la Boîte de réception : Biologie, Patient, Pour info | ✅ | ✅ |
| E2E-TAG-003 | 1 | headless | Combiner deux tags et retrouver le filtre « Non lus » | ✅ | ✅ |
| E2E-TAG-004 | 1 | headless | Une combinaison de tags où rien n'est à traiter s'ouvre sur « Tous », le réglage reste « À traiter » | ✅ | ✅ |
| E2E-TRIAGE-001 | 2 | headless | Traiter un message le retire de « À traiter », le compteur baisse, « Annuler » le remet | ✅ | ✅ |
| E2E-TRIAGE-002 | 1 | headless | Traiter les messages affichés laisse le compte rendu de biologie à acquitter | ✅ | ✅ |
| E2E-TRIAGE-006 | 1 | headless | Dans la vue « Biologie », « Traiter les résultats sans anomalie » laisse le résultat anormal à traiter | ✅ | ✅ |
| E2E-TRIAGE-007 | 1 | headless | Répondre à un message le fait sortir de « À traiter », libellé « — répondu » | ✅ | ✅ |
| E2E-TRIAGE-008 | 1 | headless | « Traité » sur un message d'un fil traite aussi ses précédents, jamais le plus récent ; « Annuler » les remet | ✅ | ✅ |
| E2E-SHARED-003 | 1 | headless | Le délégataire traite un message, le titulaire le voit traité « par » le délégataire | ✅ | ✅ |
| E2E-ASSIGN-001 | 3 | headless | Le titulaire attribue un message à la secrétaire délégataire, qui le trouve dans « Pour moi » | ✅ | ✅ |
| E2E-ASSIGN-002 | 1 | headless | Traiter un message attribué le retire de « Pour moi », et le détail dit « traité par » | ✅ | ✅ |
| E2E-ASSIGN-003 | 1 | headless | La puce « Pour moi » porte son compteur, n'apparaît pas à zéro et reste affichée quand on traite le dernier | ✅ | ✅ |
| E2E-CONV-001 | 1 | headless | Lire un fil en vue chat et y répondre en une ligne, à tous les participants | ✅ | ✅ |
| E2E-CONV-002 | 1 | headless | Joindre un fichier depuis la vue chat | ✅ | ✅ |
| E2E-CONV-003 | 1 | headless | La vue chat s'ouvre d'elle-même sur un fil engagé, et n'existe qu'en mode Conversation | ✅ | ✅ |
| E2E-CONV-004 | 1 | headless | En mode Conversation, la ligne d'un fil ne se déplie plus et dit qu'un message y est non lu | ✅ | ✅ |
| E2E-RING-001 | 1 | headless | L'anneau d'un courrier se remplit de « reçu » à « lu » puis se ferme à « traité » | ✅ | ✅ |
| E2E-RING-002 | 1 | headless | L'anneau d'un compte rendu de biologie à acquitter suit ses acquittements, jusqu'à « résolu » | ✅ | ✅ |
| E2E-RING-003 | 2 | headless | En boîte partagée, « Non affecté » puis les initiales de la personne attribuée dans l'anneau | ✅ | ✅ |
| E2E-RING-004 | 1 | headless | Une boucle ouverte porte son ancienneté « J+N », en fond plein et « en retard » au dernier seuil de la boîte | ✅ | ✅ |
| E2E-RING-005 | 2 | headless | La ligne dit le nombre de messages de la conversation, et l'anneau porte l'icône d'une réponse envoyée | ✅ | ✅ |
| E2E-RING-006 | 1 | headless | « Traité » ferme l'anneau de la ligne, même fait sur la copie d'Envoyés ou depuis « Vue email » | ✅ | ✅ |
| E2E-SETTINGS-005 | 1 | headless | Choisir « Icône classique » pour la liste, le retrouver après rechargement, revenir à l'anneau | ✅ | ✅ |
| E2E-SETTINGS-006 | 1 | headless | La légende des anneaux cite les seuils de la boîte ; masquer l'ancienneté est retenu pour la personne | ✅ | ✅ |
| E2E-SETTINGS-007 | 1 | headless | Choisir la page d'arrivée, la retrouver à l'entrée suivante, revenir au tableau de bord | ✅ | ✅ |
| E2E-WEDA-004 | 1 | headless | Dans Weda, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien | ✅ | — |

**Divergences temporaires ouvertes** (9) :

- E2E-SEARCH-001 [mobile] — le mobile adopte le formulaire à un seul niveau avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-004 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-005 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-006 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-007 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-009 [mobile] — le mobile adopte le mode résultats avec la refonte mobile de la recherche — résorbée par task-450
- E2E-SEARCH-010 [mobile] — la lecture enrichie arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-012 [mobile] — la sélection de tous les résultats arrive sur le mobile avec la refonte mobile — résorbée par task-451
- E2E-SEARCH-008 [mobile] — les critères médicaux arrivent sur le mobile avec la refonte mobile — résorbée par task-451

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

US complète (règle 11) : les trois PR et le commit TFS de weda2 se testent et se mergent ensemble, dans cet ordre.

| Ordre | Dépôt | PR | Label |
|---|---|---|---|
| 1 | dtos-mss | https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/80 | `awaiting-human-merge` |
| 2 | api-mail | https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/392 | `awaiting-human-merge` |
| 3 | client-mobile | https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/144 | `awaiting-human-merge` |

**client-angular** : code-only — l'humain gère le commit, le push TFS et l'ouverture de la PR. Branche
`feature/nova-mss-weda-integration`, `cff2d4a2`. L'arbre porte aussi le travail en cours de l'humain (70 chemins
modifiés ou nouveaux, dont ceux de task-494 et de task-503) ; les 33 fichiers de la forge pour task-504, tous sous
`Client/Angular/front/`, sont :

- `e2e/mss-e2e/specs/functional.e2e.ts` (**partagé avec le travail de l'humain** : pour task-504, le bloc final
  « task-504 » avec E2E-SETTINGS-007 et E2E-WEDA-004, et l'attente ajoutée à E2E-MAILBOX-007)
- `apps/weda2/src/app/core/interceptors/error.interceptor.ts`, `.spec.ts`
- `libs/mss/src/index.ts`
- `libs/mss/src/core/index.ts`
- `libs/mss/src/core/models/user-settings.model.ts`
- `libs/mss/src/core/services/mss-api.service.ts` (**partagé avec le travail de l'humain** : pour task-504,
  `getUserSettings(context?)`)
- `libs/mss/src/core/services/landing-page.service.ts`, `.spec.ts` (**nouveaux**, non suivis)
- `libs/mss/src/core/guards/landing-page.guard.ts`, `.spec.ts` (**nouveaux**, non suivis)
- `libs/mss/src/core/guards/mailbox.guard.ts`
- `libs/mss/src/core/tokens/mss-silent-read.token.ts` (**nouveau**, non suivi)
- `libs/mss/src/core/utils/module-url.util.ts` (**nouveau**, non suivi)
- `libs/mss/src/ui/mailbox-switcher/mailbox-switcher.component.ts`, `.spec.ts`
- `libs/mss/src/features/mailbox-onboarding/mss-mailbox-onboarding.component.ts`,
  `mss-mailbox-onboarding.landing-page.spec.ts` (**nouveau**, non suivi)
- `libs/mss/src/features/mailbox-select/mss-mailbox-select.component.ts`,
  `mss-mailbox-select.landing-page.spec.ts` (**nouveau**, non suivi)
- `libs/mss/src/features/mailbox-management/mss-mailbox-management.component.ts`, `.spec.ts`,
  `mss-mailbox-management.landing-page.spec.ts` (**nouveau**, non suivi)
- `libs/mss/src/features/mailbox-unavailable/mss-mailbox-unavailable.component.ts`, `.spec.ts`
- `libs/mss/src/features/mailbox-access-suspended/mss-mailbox-access-suspended.component.ts`, `.spec.ts`
- `libs/mss/src/features/settings/mss-settings.component.ts`, `.html`, `.scss`,
  `mss-settings.landing-page.spec.ts` (**nouveau**, non suivi)
- `libs/mss/src/features/mail/services/mail-state.service.tag-view.spec.ts`,
  `mail-state.service.handling.spec.ts`

La raison de chaque fichier est au `## Develop log` (« client-angular — fichiers à commiter sur TFS »).

**Avant de merger la PR api-mail** : commiter sur TFS les tests Angular d'E2E-SETTINGS-007 et d'E2E-WEDA-004. Le
catalogue de la PR api-mail les exige côté Angular ; sans eux, la voie Angular d'un autre poste décroche du
catalogue.

## Merged

Mergée par l'humain le 2026-12-10 (`/merge task-504 --i-tested`), en squash, dans l'ordre dtos-mss, api-mail, client-mobile.

| Dépôt | PR | Commit de squash sur `develop` | Mergée (UTC) | CI `develop` |
|---|---|---|---|---|
| dtos-mss | [#80](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/80) | `505d7814db5444fa97ff0c860f07dffb3a61f44f` | 2026-12-10 13:12:41 | [verte](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/48553756748) |
| api-mail | [#392](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/392) | `d146cc0bbba737176cf35db604dfbd9fd9108a35` | 2026-12-10 13:13:00 | [verte](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/48553814675) |
| client-mobile | [#144](https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/144) | `02b52baf9cd4155af59cbb9b4feb5b9ef230a0ad` | 2026-12-10 13:13:13 | [verte](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/48553852741) |

- Label `awaiting-human-merge` retiré des trois PR après le merge.
- Branche `feat/task-504-page-d-arrivee-au-choix-de-la-personne` supprimée sur les trois dépôts, distante et locale ;
  les trois clones sont revenus sur `develop`.
- Aucune branche staging : la task n'est pas passée par `/forge`.
- client-angular : géré par l'humain (TFS).

## Timings

*(généré par `tools/timing/report.sh --task task-504 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| /develop | ok | 13 min 23 s | 7 (1 min 10 s) | 20 (16 min 30 s) | — | dtos-mss 1B/0T, api-mail 1B/9T, client-angular 4B/10T, client-mobile 1B/1T, reprise 2 (après /e2e rouge) |
| /review-code | ok | 6 min 25 s | — | — | — | passage 3, après reprise 2 |
| /sonar | skipped | 53 s | 1 (49 s) | 6 (16 min 35 s) | 2 (48 s) | api-mail 1B/6T, analyse réutilisée : api-mail inchangé (ba23f1dd), dernière analyse du serveur sur cette révision, QG OK |
| /lint-angular | ok | 1 min 04 s | — | — | — | — |
| /lint-mobile | ok | 40 s | 1 (7.6 s) | 1 (35 s) | — | client-mobile 1B/1T |
| /e2e | ok | 17 min 42 s | — | — | — | e2e ×6 (48 min 57 s), mobile réutilisée, angular jouée : 115 verts, parité verte |
| /review | ok | 3 min 58 s | 1 (2.5 s) | — | — | dtos-mss 1B/0T, validation finale : APPROVED, 3 PR ouvertes |
| /tech-writer | ok | 1 min 58 s | — | — | — | — |
| /merge | ok | 6 min 40 s | — | — | — | 3 PR squash-mergées, CI develop verte |
| **Total cycle** | | **53 min 19 s** | **10 (2 min 10 s)** | **27 (33 min 41 s)** | **2 (48 s)** | |

Autres commandes mesurées : lint ×3 (1 min 21 s), nuget-wait ×1 (27 s), restore ×1 (3.6 s)
