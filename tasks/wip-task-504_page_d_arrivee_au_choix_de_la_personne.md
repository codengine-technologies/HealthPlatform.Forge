# todo-task-504.md — Réglages : la page d'arrivée au choix de la personne

**Repos**: api-mail, dtos-mss, client-angular, client-mobile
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
- `dtos-mss` (branche paresseuse) : aucune branche au `/start` — `/develop` la crée depuis `origin/develop` au moment où il touche le contrat (`UserSettingsDto.LandingPage`)
- `client-angular` (code-only) : la forge écrit sur la branche extraite dans `Client/Angular/` — `feature/nova-mss-weda-integration` au moment du `/start` ; l'humain gère branche, commit, push et PR TFS

## Timings

*(généré par `tools/timing/report.sh --task task-504 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| **Total cycle** | | **31 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
