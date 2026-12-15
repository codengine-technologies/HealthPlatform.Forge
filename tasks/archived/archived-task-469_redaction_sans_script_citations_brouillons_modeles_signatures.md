# todo-task-469.md — Rédaction sans script : citations, brouillons, modèles, signatures

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-3
**Reprises**: 1
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13. Faille la plus grave
du client mobile : un script dans la WebView lit le jeton et pilote l'API, envoi compris.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « sécurité mobile », « entrées et injections »,
> « bugs mobile »). Chaîne relue dans le code par l'orchestrateur le 2026-11-13.
>
> **client-angular** n'est listé que pour le scénario e2e : l'éditeur web (tiptap) n'exécute pas de script, la
> rédaction web n'est pas modifiée par cette US.

## Ce qui est établi

Lecture du code au 2026-11-13 :

- **Citation mobile non échappée.** `features/mail/components/mail-compose/mail-compose.component.ts:1666-1669`
  (`buildQuote`) interpole `from.name || from.address` et le corps dans du HTML. Le corps vient de
  `content.bodyHtml || content.body` (`:468`) : un mail sans partie HTML fournit son texte brut, que le serveur
  n'assainit pas (`ImapService.cs:3516-3517` n'assainit que `BodyHtml`), pas plus que le nom de l'expéditeur.
- **Éditeur mobile.** `features/mail/components/html-editor/html-editor.component.ts:33-48` écrit la valeur reçue dans
  `el.innerHTML`, hors de l'assainisseur d'Angular ; `replaceRange` (`:95-100`) insère le retour de la correction
  orthographique par un `<template>` sans assainissement. La signature est injectée par le même chemin (`:535`, `:555`).
- **Analyse du corps dans une `div` détachée.** `core/utils/compose-body.util.ts:16` et `:34` font
  `holder.innerHTML = html` sur un élément créé par `document.createElement` : un `<img onerror>` s'y exécute. Appelé
  par l'enregistrement automatique (toutes les 30 s).
- **Serveur : contenus stockés bruts.** `DraftService.cs:405` et `:434` (`BodyHtml = payload.BodyHtml`), brouillons
  rangés par boîte ; `MailTemplateController.cs:108` et `:137` (`Body = dto.Body`), modèles rangés par boîte ;
  `SignatureController.cs:96` et `:130` (`HtmlContent = dto.HtmlContent`). Seuls les envois en attente sont assainis
  à la lecture (`MailController.cs:1643`). `SignatureController` et `MailTemplateController` ne contrôlent pas
  `ModelState` alors que le 400 automatique est désactivé : `[Required]` et `[MaxLength]` sont inopérants,
  `HtmlContent` n'a pas de taille maximale.
- **Aucune CSP mobile.** `src/index.html` n'a pas de `Content-Security-Policy` ; `capacitor.config.ts:24` active
  `CapacitorHttp`, qui lève le CORS pour tout appel du script.
- **Courses dans la rédaction mobile.** `loadDraft` (`mail-compose.component.ts:561-591`) et `loadSignatures`
  (`:521-542`) ne sont pas gardés par `composeSession` : la réponse tardive d'un brouillon A remplace la rédaction du
  brouillon B (destinataires, objet, corps, pièces, identifiant) ; une signature tardive s'injecte dans un brouillon
  rouvert. `favoritesLoaded` (`:808-827`) n'est jamais remis à zéro et le composant n'est pas dans
  `mailbox-scoped-states.ts` : après une bascule, « À » propose les favoris du carnet de la boîte précédente.

## Objective

Aucun contenu venu d'un mail reçu ou d'une autre personne de la boîte ne peut exécuter de script dans la rédaction ;
la rédaction mobile n'applique jamais une réponse qui ne lui appartient plus.

Règles :

1. **Citation** (Répondre, Répondre à tous, Transférer) : le nom de l'expéditeur et un corps en texte brut sont
   échappés ; seul un corps HTML assaini par le serveur est cité comme HTML.
2. **Éditeur mobile** : tout HTML qui entre dans l'éditeur est assaini (valeur reçue, signature, correction
   orthographique). Toute analyse d'un corps se fait dans un document inerte, jamais dans un élément du document de
   l'application.
3. **Serveur** : brouillons, modèles et signatures passent par l'assainisseur HTML **à l'écriture et à la lecture**.
   La lecture couvre les données déjà stockées : aucune reprise n'est nécessaire. Leur saisie est contrôlée (champs
   requis, taille maximale) et un refus sort en 400 `ProblemDetails`.
4. **CSP mobile** : aucun script en ligne ni `eval` ; `object-src 'none'` ; `base-uri 'none'` ; `connect-src` limité
   aux hôtes de l'API et du proxy d'authentification de l'environnement. Les images restent permises : leur blocage
   relève de task-470.
5. **Rédaction mobile** : une réponse (brouillon, signature) qui n'appartient plus à la rédaction ouverte est ignorée ;
   les favoris appartiennent à la boîte ouverte et sont vidés à la bascule.

### Hors périmètre

- Le blocage des images distantes, les liens d'un mail, les pièces jointes : task-470.
- La rédaction web (fiabilité de l'envoi, enregistrement en quittant l'écran) : task-475.

## Definition of Done

- [x] Tests unitaires : citation d'un expéditeur nommé `<img src=x onerror=…>` et d'un corps texte porteur de balises
      (échappés) ; citation d'un corps HTML assaini (gardé) ; assainissement serveur d'un brouillon, d'un modèle et
      d'une signature.
- [x] **Test d'intégration de bout en bout (règle 1b)** : un brouillon, un modèle et une signature enregistrés avec
      `onerror` et `<script>` sont relus sans eux par `GET` de chaque ressource ; une donnée piégée déjà stockée
      (insérée directement dans le stockage) est relue assainie. Cas d'échec : une signature au-delà de la taille
      maximale ou sans nom rend 400 en `ProblemDetails`. Vu rouge.
- [x] **Deux personnes sur la même boîte** (règle 14) : le délégataire enregistre un brouillon piégé ; le titulaire
      le relit assaini ; la trace d'audit de l'enregistrement porte le délégataire (RPPS, nom, rôle).
- [x] Tests de composant mobile, vus rouges par mutation : citation échappée ; éditeur assaini (valeur, signature,
      correction) ; analyse du corps sans exécution ; brouillon et signature tardifs ignorés ; favoris vidés à la
      bascule.
- [x] CSP mobile en place pour chaque environnement de build ; l'application démarre, se connecte et envoie sous CSP
      (vérifié par la voie e2e mobile).
- [x] **Scénario e2e** `E2E-COMPOSE-007` v1 ajouté à `Api/Mail/e2e/scenarios.yml`, mobile et angular requis :
      « répondre à un message dont l'expéditeur et le corps portent du HTML actif n'exécute rien, et la citation montre
      le texte ». Le seed du banc porte ce message.
- [x] Trou du filet : scénario `E2E-COMPOSE-007` prouvé rouge sur le mobile non corrigé, ligne ajoutée dans
      `conventions/e2e.md`.
- [x] Prévention (règle d'or) :
      - `conventions/angular.md` : « jamais d'`innerHTML` sur une valeur non assainie ; jamais d'analyse HTML dans un
        élément créé par `document.createElement` » ;
      - `conventions/csharp.md` : « tout HTML stocké pour être resservi passe par `IHtmlBodySanitizer`, à l'écriture et
        à la lecture ».
- [x] Aucune donnée de santé dans les logs ; `data-testid` sur chaque élément interactif ajouté.
- [x] Build et tests verts : `HealthPlatform.Api.Mail.sln`, client-mobile (`npm run build`,
      `npm test -- --watch=false --browsers=ChromeHeadless`), weda2 (`nx test mss-lib` pour le scénario).
- [x] client-angular : ~~code-only, aucun commit~~ — périmé depuis le 2026-12-10 : le test e2e est commité et poussé (Develop log).

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), le mobile (`cd Client/Mobile && npm start`) et weda2
   (`cd Client/Angular/front && npm start`).
2. Envoyer à la boîte de test un mail **texte** dont le nom d'expéditeur et le corps portent
   `<img src=x onerror=alert(1)>`.
3. Mobile : ouvrir le mail, toucher Répondre, puis Transférer. Aucune alerte ; la citation montre le texte tel quel.
4. Web : enregistrer un modèle et une signature contenant `<img src=x onerror=alert(2)>`. Mobile : les insérer dans une
   rédaction. Aucune alerte.
5. Mobile : ouvrir un brouillon A sur réseau lent (outils du navigateur), fermer, ouvrir un brouillon B : la rédaction
   reste celle de B.
6. Mobile : basculer vers une autre boîte, ouvrir une rédaction : « À » ne propose que les favoris de la nouvelle boîte.
7. APK (CSP sous `CapacitorHttp`, non éprouvée sur appareil par la forge) : installer l'APK de la configuration
   `local`, se connecter, ouvrir la boîte, envoyer un message : tout fonctionne, aucun écran blanc.
8. Mobile : enregistrer une signature avec son seul nom (contenu vide) : elle est enregistrée.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — sécurité transverse du poste de rédaction
- **Vague Ségur** : hors Ségur — correctif de sécurité
- **Exigences DSR honorées** : non applicable — exigence PGSSI-S (intégrité, confidentialité du poste de travail)
- **INS** : non applicable — aucune identité patient manipulée
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel ; l'US protège le jeton de session du
  détournement par un script
- **Habilitations** : personnes de la boîte sous verdict de l'opérateur (règle 14) ; brouillons et modèles à la boîte,
  signatures à la personne (inchangé)
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — enregistrement d'un brouillon, d'un modèle, d'une signature imputé à la personne
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base et cache de la boîte
- **AIPD / impact RGPD** : inchangée — réduction d'un risque de compromission

## Branches
- `api-mail` (pushed) : fix/hpf-task-469-redaction-sans-script-citations — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-469-redaction-sans-script-citations
- `client-mobile` (pushed) : fix/hpf-task-469-redaction-sans-script-citations — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-469-redaction-sans-script-citations
- `client-angular` (pushed, TFS) : fix/hpf-task-469-redaction-sans-script-citations — depuis feature/nova-mss-weda-integration

## Develop log

**Dépôts et commits** (branche `fix/hpf-task-469-redaction-sans-script-citations`) :
- `api-mail` : `c5f41dc6` fix(redaction) — brouillons, modèles et signatures assainis à l'écriture et à la lecture,
  saisie contrôlée ; `a3669bb8` test(e2e) — `E2E-COMPOSE-007` v1 et le message `mail-html-actif` du seed.
- `client-mobile` : `f63249d` fix(compose) — citation échappée, HTML entrant assaini, analyse inerte, réponses
  tardives ignorées, favoris par boîte ; `c85fb17` fix(app) — CSP par environnement de build ; `3a110f5` test(e2e) —
  `E2E-COMPOSE-007`.
- `client-angular` : `9cdc6429` test(mss-e2e) — `E2E-COMPOSE-007`. Aucun code produit modifié : weda2 échappait déjà la
  citation (`quoted-body.util.ts`, `escapeHtml` sur l'adresse et le corps texte). La ligne de DoD « client-angular :
  code-only, aucun commit » est périmée depuis le 2026-12-10 (Angular automatisé avec git) : le test est commité et
  poussé sur TFS.

**Serveur (api-mail)** :
- `SignatureController`, `MailTemplateController` : `IHtmlBodySanitizer` à l'écriture (création, mise à jour) et dans
  `MapToDto` (lecture : un, liste, par catégorie, défaut). Saisie contrôlée dans le code (`EnsureValid`, avant toute
  lecture du dépôt) : nom requis ≤ 200, signature ≤ 512 Kio, modèle : catégorie ≤ 100, objet ≤ 500, corps ≤ 1 Mio ;
  refus en `ValidationException` → 400 `ProblemDetails`.
- `DraftService` : corps assaini à l'enregistrement, à la mise à jour, à l'envoi d'un brouillon (cas d'un brouillon
  rangé avant le correctif) et à la lecture. **Décision** : pas de taille maximale pour les brouillons (le corps d'un
  message n'en a pas ailleurs) ; seul `DraftId` reste contrôlé.

**Mobile (client-mobile)** : `safe-html.util.ts` (`inertBody` par `DOMParser`, `sanitizeHtml`, `escapeHtml`,
`textToHtml`) ; citation (`buildQuote`) : nom échappé, corps HTML assaini, corps texte échappé ; éditeur : valeur
reçue assainie (la frappe qui revient n'est pas réécrite), sélection et correction orthographique dans un document
inerte ; `compose-body.util` et `spelling-correction.util` analysent dans `inertBody` ; `loadDraft` et
`loadSignatures` gardés par `composeSession` ; favoris vidés à chaque changement de `generation()` et réponse d'une
boîte quittée ignorée. **CSP** : une balise par index (`index.html` dev, `index.local.html`, `index.prod.html`), après
`<base>` ; `script-src 'self'`, `object-src 'none'`, `base-uri 'none'`, `connect-src` limité aux hôtes de l'API et du
proxy d'authentification de l'environnement ; images permises (task-470). En production, `inlineCritical: false` :
le CSS critique en ligne s'appuie sur un `onload` en ligne que la CSP bloquerait.

**Preuves rouges (règle 1b)** — mutations réinjectées, restaurées depuis une copie puis `touch` :
| Mutation | Tests rouges |
|---|---|
| M1 lecture des signatures sans assainissement | GetDefault/GetSignature/GetSignatures `_AlreadyStoredTrapped_*` ; intégration `TrappedContentAlreadyStored_IsReadBackSanitized_ByEveryRoute` |
| M2 lecture des modèles sans assainissement | GetTemplate/GetTemplatesByCategory `_AlreadyStoredTrapped_*` ; intégration `TrappedContentAlreadyStored_…` |
| M3 lecture des brouillons sans assainissement | GetDraft/GetDrafts `_AlreadyStoredTrapped_*` ; intégration `TrappedContentAlreadyStored_…` |
| M4 écriture des signatures sans assainissement | `CreateSignature_StoresTheSanitizedHtml` ; intégration `ADraftATemplateAndASignature_SavedWithActiveContent_AreReadBackWithoutIt` |
| M5 écriture des brouillons sans assainissement | `SaveDraft_StoresTheSanitizedBody`, `UpdateDraft_StoresTheSanitizedBody` ; intégration `ADraftATemplate…` |
| M6 nom de signature non contrôlé (`name is null`) | `CreateSignature_WithoutName_IsRefused` (théorie), `CreateSignature_NameBeyondItsColumn_IsRefused` |
| M6b contenu de signature non contrôlé (`htmlContent is null`) | `CreateSignature_ContentBeyondTheMaximum_IsRefused`, `UpdateSignature_WithoutContent_IsRefusedBeforeAnyRead` ; intégration `ASignatureBeyondTheMaximumOrWithoutName_Is400ProblemJson_AndNothingIsStored` |
| MM1 nom d'expéditeur non échappé | reply / forward « le nom de l'expéditeur et un corps texte sont cités échappés » |
| MM2 corps HTML cité brut | « un corps HTML est cité comme HTML, assaini » |
| MM3 signature brute | signature par défaut et signature du sélecteur « entre dans le corps assainie » |
| MM4 brouillon brut | « un brouillon rouvert entre dans le corps assaini, et un brouillon texte échappé » |
| MM5 / MM6 garde de `loadDraft` retirée (réponse / erreur) | « la réponse tardive du brouillon A… », « l'échec tardif du brouillon A… » |
| MM7 garde de `loadSignatures` retirée | « la signature tardive d'une rédaction quittée… » |
| MM8 favoris non oubliés à la bascule | « les favoris appartiennent à la boîte ouverte… » |
| MM9 setter de l'éditeur sans assainissement | « la valeur reçue… est posée assainie », « la valeur reçue avant l'affichage de la vue… » |
| MM10 correction orthographique insérée brute | « la correction orthographique est insérée assainie, et rien ne s'exécute » |
| MM11 analyse dans un `div` du document | `compose-body.util` « normaliser, comparer ou tester un corps piégé n'exécute pas son gestionnaire » |

Le test à deux personnes (`ATrappedDraftSavedByTheDelegate_…`) affirme l'imputation au délégataire (RPPS, nom, rôle)
par le chemin d'audit existant, que la task ne modifie pas : non muté.

**E2E-COMPOSE-007** (banc `--serve-only`, mobile) : vert sur le correctif ; **rouge sur le mobile non corrigé**
(`mail-compose`, `html-editor`, `compose-body`, `spelling-correction` d'`origin/develop`) — la citation est
interprétée (« … a écrit :Message synthétique… », sans le texte `<img src=x onerror=`) ; vert après restauration.
Socle mobile (`@socle`, E2E-COMPOSE-001) vert sous la CSP de dev. Build de production vérifié sous CSP dans Chromium
headless : 0 violation. La voie Angular est jouée par `/e2e`.

**Contrôles** :
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular ; avertissements de lecture
  tolérante préexistants).
- Contrôles mécaniques §Q 2b : un S125 (`… ; …` en commentaire) et trois lignes > 150 colonnes réécrits avant le push.
- ESLint (fichiers mobiles touchés, spec e2e comprise) : 0 erreur ; Prettier : fichiers Angular et mobiles conformes
  (écarts préexistants d'`html-editor` hors diff).
- Passe qualité §Q : `api-mail`, `client-mobile`, `client-angular` : no simplification applied.
- Builds et suites : api-mail 8 642 tests verts (1re passe), suite rejouée sur l'état final ; client-mobile build de
  production + 2 352 tests verts ; client-angular `nx build weda2` + `npm test` (12 projets) verts.
- Serena : non utilisé (localisation par `grep`, périmètre connu par l'audit du task file).

### Reprise 1 après /review

- **B1** — `ADraftSent_LeavesSanitized_AndAFailedSendKeepsItSanitized` (`POST /api/v1/mail/drafts/{id}/send`, vrai
  `DraftService`, Redis réel, SMTP simulé — fournisseur externe) : brouillon rangé piégé, contenu courant piégé, et
  envoi refusé (502) dont le brouillon gardé est relu dans Redis. Le message parti est assaini par `BuildMailDto` ;
  l'assainissement du contenu courant ne se voit que dans ce qui est rangé après un échec.
- **B2** — `ATemplateWithoutNameOrBeyondItsColumns_Is400ProblemJson_AndNothingIsStoredOrChanged` : POST et PUT
  `/api/v1/mailtemplate` (nom vide ou blanc, objet de 501 caractères) → 400 `application/problem+json`, le modèle
  stocké inchangé.
- **B3** — mutation R1 ci-dessous.
- **B4** — `ADraftSignatureAndTemplate_UpdatedWithActiveContent_AreStoredWithoutIt` : PUT de chaque ressource, relu en
  base PostgreSQL et dans Redis ; PUT de signature sans nom ajouté au test 400.
- **Défaut réel** — signature à contenu vide de nouveau permise (les clients l'enregistrent avec son seul nom) ; seule
  la taille est bornée. Vu rouge avant le correctif : `CreateSignature_WithoutContent_IsStoredEmpty` (unitaire) et le
  test d'intégration 400 (création de la signature vide refusée).
- **Harnais aligné sur la production** : `AuditImputationIntegrationTests` montait ses contrôleurs sans
  `SuppressModelStateInvalidFilter` ni les filtres de `Program.cs`. Le 400 automatique des attributs répondait à la
  place du contrôle des contrôleurs : M6 restait verte en intégration au passage 1. Consigne ajoutée :
  `conventions/csharp.md`, `harnais-sans-comportement-api-de-production`.
- Commentaire task-329 replacé au-dessus de `MapToDraftDto` ; Manual Test Plan : APK sous CSP, signature sans contenu.

| Mutation | Tests rouges |
|---|---|
| M6 nom de signature non contrôlé (rejouée) | `CreateSignature_WithoutName_IsRefused`, `CreateSignature_NameBeyondItsColumn_IsRefused` ; intégration `ASignatureBeyondTheMaximumOrWithoutName_…` (verte au passage 1 : harnais) |
| M6b contenu de signature non borné | `CreateSignature_ContentBeyondTheMaximum_IsRefused`, `UpdateSignature_ContentBeyondTheMaximum_IsRefusedBeforeAnyRead` ; intégration `ASignatureBeyondTheMaximumOrWithoutName_…` |
| R1 écriture des modèles (création) sans assainissement | `CreateTemplate_StoresTheSanitizedBody` ; intégration `ADraftATemplateAndASignature_SavedWithActiveContent_…` |
| R2 écriture des modèles (mise à jour) | `UpdateTemplate_StoresTheSanitizedBody` ; intégration `ADraftSignatureAndTemplate_UpdatedWithActiveContent_…` |
| R3 écriture des signatures (mise à jour) | `UpdateSignature_StoresTheSanitizedHtml` ; intégration `ADraftSignatureAndTemplate_Updated…` |
| R4 écriture des brouillons (mise à jour) | `UpdateDraft_StoresTheSanitizedBody` ; intégration `ADraftSignatureAndTemplate_Updated…` |
| R5 contenu courant de l'envoi non assaini | intégration `ADraftSent_LeavesSanitized_AndAFailedSendKeepsItSanitized` |
| R6 message envoyé non assaini (`BuildMailDto`) | intégration `ADraftSent_LeavesSanitized_AndAFailedSendKeepsItSanitized` |
| R7 nom de modèle non contrôlé | `CreateTemplate_WithoutName_IsRefused` ; intégration `ATemplateWithoutNameOrBeyondItsColumns_…` |
| R8 objet de modèle non borné | `CreateTemplate_FieldBeyondItsColumn_IsRefused` ; intégration `ATemplateWithoutNameOrBeyondItsColumns_…` |

## Sonar log

- Serveur SonarQube du couloir forge-3 (26.12.0) : **première analyse du projet** sur cette machine, donc aucune
  baseline ni période de code neuf avant la task. Les constats ont été relevés sur les fichiers du diff de la task.
- Phase 1 (code neuf) : ✓ Quality Gate OK (`new_violations` 0, `new_duplicated_lines_density` 0,0 %) ; aucun bug,
  aucune vulnérabilité, aucun code smell, aucun hotspot dans les fichiers de la task.
- Phase 1 — couverture : 7 conditions non couvertes (branches « champ nul » des `?.`/`??` ajoutés) dans
  `MailTemplateController` et une dans `SignatureController` → 3 tests unitaires ajoutés
  (`test(sonar/new)`, `73b45e5b`) ; `MailTemplateController` et `SignatureController` à 100 %,
  `DraftService` 99,4 % (2 conditions préexistantes, hors diff).
- Phase 2 (dette ancienne) : non jouée — best-effort, optionnelle ; 24 constats préexistants hors du périmètre de la
  task (scripts de banc, `MailClientSession`, `ImapFolderService`…).
- Build / tests : ✓ vert (Release, couverture OpenCover : 8 664 tests, 0 échec).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | — (aucune analyse) | OK | — |
| New coverage | — | — (pas de période de code neuf à la première analyse) | — |
| Bugs | — | 11 (0 dans le diff) | — |
| Vulnerabilities | — | 4 (0 dans le diff) | — |
| Security hotspots | — | 0 | — |
| Code smells | — | 9 (0 dans le diff) | — |
| Coverage (projet) | — | 97,4 % | — |
| Duplication | — | 0,3 % | — |
| Reliability / Security / Maintainability | — | C / D / A | — |

## Lint log

### client-angular (/lint-angular)
- Portée : `nx affected -t lint --projects=tag:scope:mss`, base `origin/feature/nova-mss-weda-integration` (projet
  touché : `mss-e2e`).
- Baseline : 2 erreurs (`jsdoc/require-jsdoc`, `chooseFolderAction` et `depositForFolder` de
  `functional.e2e.ts`, préexistantes — task-524, hors diff de la task), avertissements `jsdoc/require-example` et
  `max-lines` préexistants.
- Itération 1 (`--fix`) : aucun correctif automatique. Itération 2 : JSDoc ajoutée aux deux fonctions → **0 erreur**.
  Avertissements restants acceptés (best-effort). Le test E2E-COMPOSE-007 ajouté par la task : aucun constat.
- Build `nx build weda2` + `npm test` (12 projets) verts. Commit `refactor(angular): eslint cleanup`, poussé.

## Lint mobile log

- `npm run lint` (ng lint) : **0 erreur, 0 avertissement** à la baseline (« All files pass linting ») ; ESLint des
  fichiers touchés, spec e2e comprise, déjà propre au `/develop`. Aucune itération, aucun commit.
- Build + tests : vert de `/develop` réutilisé (`3a110f5`, code inchangé depuis).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`, sur api-mail `a3669bb8`, client-mobile `3a110f5`, client-angular `9cdc6429`.
Serena : utilisé (4 recherches).

**4c — consommateurs du contrat** : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
(avertissements de lecture tolérante préexistants).
**4b, clause DoD** : `E2E-COMPOSE-007` v1 au diff du catalogue, déclaré `scenario('E2E-COMPOSE-007', 1)` dans les deux
clients.

**4a — règle 1b** :
| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Brouillon, modèle, signature POST assainis en stockage et relus | `ADraftATemplateAndASignature_…` | M5, M4 ; modèle : absente (B3) |
| Lecture d'une donnée déjà stockée (un, liste, catégorie, défaut) | `TrappedContentAlreadyStored_…` | M1, M2, M3 |
| Signature trop longue ou sans nom → 400 | `ASignatureBeyondTheMaximumOrWithoutName_…` | M6, M6b |
| Délégataire enregistre, titulaire relit assaini, audit au délégataire | `ATrappedDraftSavedByTheDelegate_…` | M3/M5 ; imputation : chemin inchangé |
| Envoi d'un brouillon, corps assaini | aucun | aucune (B1) |
| Modèle POST/PUT invalide → 400 | aucun | aucune (B2) |
| PUT signature, modèle, brouillon assainis en stockage | aucun | aucune (B4) |

#### À corriger par la reprise
- **B1** — `DraftService` : l'assainissement à l'envoi d'un brouillon (`SendDraftAsync`, `BuildMailDto`) n'a aucun
  test. Test d'intégration sur `POST /api/v1/mail/drafts/{id}/send` (harnais `PendingSendConfirmationIntegrationTests`,
  vrai `DraftService`) : brouillon rangé piégé et contenu courant piégé, le message parti (SMTP simulé ou action en
  attente) sans `onerror` ni `<script>`, contenu bénin gardé ; mutation consignée pour chaque cas.
- **B2** — `MailTemplateController.EnsureValid` : test d'intégration POST et PUT `/api/v1/mailtemplate` (nom vide,
  objet > 500) → 400 `application/problem+json`, rien de stocké ; mutation consignée.
- **B3** — écriture des modèles : jouer et consigner la mutation « écriture des modèles sans assainissement ».
- **B4** — mises à jour : test d'intégration PUT de signature, modèle et brouillon, relu en base et dans Redis
  (assaini en stockage) ; PUT de signature sans nom → 400 ; mutations consignées.
- **Défaut réel, même passe** — `SignatureController.EnsureValid` rend le **contenu** de signature obligatoire, alors
  que les deux clients enregistrent une signature avec son seul nom (mobile `signatures.page.ts` `canSave`) : régression
  d'un parcours qui marchait. L'objectif ne demande que le nom et une taille maximale : accepter un contenu vide
  (assaini en chaîne vide), garder la borne de taille.
- **Suggestions à prendre** : déplacer le commentaire task-329 de `DraftService` au-dessus de `MapToDraftDto` ; ajouter
  au Manual Test Plan un démarrage, une connexion et un envoi sur l'APK (CSP sous `CapacitorHttp`, non éprouvée sur
  appareil).

#### Arbitrage humain
- aucun bloquant. Suggestion à surveiller au banc : la liste `GET /mail/drafts` assainit chaque corps à chaque appel.

### Passage 2 (revue anticipée) — APPROVED

**approved at** : api-mail `296d72d3`, client-mobile `3a110f5`, client-angular `9cdc6429`.
Relecteur : sous-agent `reviewer`, diff de la reprise lu d'abord (harnais aligné, signature vide, commentaire déplacé) :
rien de cassé. B1 à B4, le défaut de la signature vide et les suggestions du passage 1 sont corrigés, chacun avec son
test d'intégration et sa preuve rouge (R1 à R8, M6, M6b). Aucune récidive.
Serena : utilisé (2 recherches).
4c : api-mcp, client-mobile, client-angular — aucun impact.

#### Suggestions (non bloquantes, pour la PR)
- `AuditImputationIntegrationTests.cs:524` : le commentaire « L'envoi n'est pas éprouvé ici. » est périmé depuis le
  test d'envoi.
- Contrat `CreateMailSignatureDto` / `UpdateMailSignatureDto` : `[Required]` sur `HtmlContent` alors que le contenu
  vide est permis ; le filtre de diagnostic journalise un avertissement sans donnée. À traiter dans une task dtos-mss.
- Une vingtaine de harnais d'intégration montent encore leurs contrôleurs sans le comportement d'API de la production
  (`UseCaseHttpHost.cs`, `SharedMailboxIntegrationTests.cs`…) : passe de mise en conformité à ouvrir.
- Le harnais n'a pas l'`AddJsonOptions` de `Program.cs` (antérieur à la task).

### Passage 3 (validation finale) — APPROVED

Build + tests : verts de /sonar (api-mail `73b45e5b`), /develop (client-mobile `3a110f5`), /lint-angular (client-angular
`ac3ee34c`) réutilisés (`green.py check`). Branches à jour avec `origin/develop` et `origin/feature/nova-mss-weda-integration`.
Relecteur : sous-agent `reviewer`, sur le diff postérieur à l'approbation (api-mail `296d72d3..73b45e5b`, client-angular
`9cdc6429..ac3ee34c`, client-mobile : aucun commit) : tests de couverture et JSDoc seulement, aucun code de production.
Serena : non sollicité (aucun symbole de production modifié), repli git grep (3 recherches).
4c : api-mcp, client-mobile, client-angular — aucun impact. 4b : `## E2E log` vert, socle + E2E-COMPOSE-007.
Suggestion ajoutée : « null stocké vide » des modèles et signatures prouvé seulement par tests unitaires.

## E2E log

Périmètre : `socle,E2E-COMPOSE-007` (scénario créé par rapport à `origin/develop`). Deux voies jouées sur un montage commun (`lane_cache.py run`, joué, pas de cache).

| Voie | Code | SHA joués | Durée | Résultat |
|---|---|---|---|---|
| mobile | 0 | api-mail `73b45e5b`, client-mobile `3a110f5` | 3 min 05 | 2 verts, 0 flaky, 0 rouge (E2E-COMPOSE-001 @socle, E2E-COMPOSE-007) |
| angular | 0 | api-mail `73b45e5b`, client-angular `ac3ee34c`, spec mobile `3a110f5` | 3 min 00 | vert (E2E-COMPOSE-001 @socle, E2E-COMPOSE-007, E2E-WEDA-001 @socle) |

Démontage : aucun conteneur e2e résiduel ; les ports 5052, 3993, 3465, 3143 signalés occupés à la fin du démontage étaient libres 5 s plus tard. Écrans modifiés sans spec e2e modifié : aucun (compose mobile couvert par E2E-COMPOSE-007).

Socle + 1 scénario créé : E2E-COMPOSE-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-COMPOSE-007 | 1 | headless | Répondre à un message porteur de HTML actif n'exécute rien, la citation montre le texte | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/403 — label `awaiting-human-merge` (à merger en premier)
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/150 — label `awaiting-human-merge`
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12454 — cible `feature/nova-mss-weda-integration`, label `awaiting-human-merge`

## Timings

*(généré par `tools/timing/report.sh --task task-469 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 48 s | — | — | — | — |
| /develop | ok | 1 h 00 min | 8 (5 min 42 s) | 7 (1 h 20 min) | — | api-mail 4B/3T, client-mobile 3B/3T, client-angular 1B/1T |
| /review-code | ok | 2 min 34 s | — | — | — | — |
| /sonar | ok | 1 h 02 min | 3 (3 min 08 s) | 10 (53 min 28 s) | 4 (2 min 46 s) | 1 itération(s), api-mail 3B/10T |
| /lint-angular | ok | 2 min 31 s | 1 (3.2 s) | 1 (2.9 s) | — | 2 itération(s), client-angular 1B/1T |
| /lint-mobile | ok | 32 s | — | — | — | — |
| /e2e | ok | 3 min 40 s | — | — | — | e2e ×2 (3 min 06 s) |
| /review | ok | 1 min 45 s | — | — | — | — |
| /tech-writer | ok | 48 s | — | — | — | — |
| **Total cycle** | | **2 h 15 min** | **12 (8 min 53 s)** | **18 (2 h 13 min)** | **4 (2 min 46 s)** | |

Autres commandes mesurées : capture ×1 (5 min 43 s), lint ×3 (1 min 12 s)

## Merged

2026-12-15, `/merge task-469 --i-tested`. Garde 2 ter (nuit e2e) **forcée sur décision humaine du 2026-12-15** : nuit du
2026-12-15 rouge sur E2E-FOLDER-005, défaut de task-524 hors périmètre de task-469, correctif en task-532. Toutes les
autres gardes ont passé. Pas de recette humaine sur le poste.

- `api-mail` : `be44d483` (PR #403, squash), CI `develop` verte (run 49594369741)
- `client-mobile` : `4bd51b5` (PR #150, squash), CI `develop` verte (run 49594410085)
- `client-angular` : `87c3993c` (PR 12454 Azure DevOps, squash dans `feature/nova-mss-weda-integration`). La première
  complétion a échoué en conflit, né du merge de task-468 juste avant : `front/e2e/mss-e2e/specs/functional.e2e.ts`,
  deux commentaires JSDoc seulement (code identique), résolus en faveur de la branche d'intégration (avec `@example`).
  Fusion `4218530b` poussée sur la branche de la task après build, `npm test` sans cache (12/12) et `tsc` des specs e2e.
- Branches `fix/hpf-task-469-redaction-sans-script-citations` supprimées sur les trois remotes.
