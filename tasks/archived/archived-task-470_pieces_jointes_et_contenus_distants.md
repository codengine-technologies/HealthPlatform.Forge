# todo-task-470.md — Pièces jointes et contenus distants : rien ne s'exécute, rien ne se charge à l'insu du médecin

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-3
**Reprises**: 9
**Dependencies**: aucune
**Epic**: E025
**Priorité**: EPIC E025, issue de l'audit du 2026-11-12/13, validée par l'humain le 2026-11-13.

> **Origine.** Audit en lecture seule du 2026-11-12/13 (agents « sécurité Angular », « sécurité mobile », « entrées et
> injections »). Le PDF sans type forcé et l'allocation pilotée par la taille déclarée ont été relus dans le code par
> l'orchestrateur le 2026-11-13. Deux audits indépendants ont relevé le contournement du blocage des images distantes.

## Ce qui est établi

Lecture du code au 2026-11-13 :

- **PDF d'un document médical sans type forcé (web).**
  `libs/mss/src/features/mail/components/mail-body/mail-body.component.ts:542-546` (`loadPdf`) et
  `mail-read-only-view/mail-read-only-view.component.ts:257-284` (`ensurePdfLoaded`) créent l'URL `blob:` avec le
  type rendu par le serveur, puis l'affichent dans une `iframe` sans `sandbox`
  (`mail-body.component.html:115`). `previewBlob(blob, 'pdf')` (`core/utils/attachment-preview.util.ts`, task-368)
  n'est appliqué que par `medical-document-modal` et `mail-detail`.
- **Le serveur rend le type déclaré, et cherche par nom.** `ImapService.cs:3721-3722` reprend
  `mimePart.ContentType.MimeType` ; `MailController.cs:844` le sert tel quel (`File(…, attachment.ContentType, …)`).
  La pièce est cherchée par son nom (`MailRepository.cs:3124-3138`, tri sur un Guid) et le nom du PDF généré est
  prévisible (`PdfFileNameGenerator`) : un expéditeur peut joindre une pièce `text/html` homonyme. L'exploitation
  n'est pas reproduite ; le défaut client est certain.
- **Taille déclarée → allocation.** `EmailAddressHelper.cs:133-137` (`EstimateAttachmentSize`) rend le paramètre
  `size` du `Content-Disposition` quand il existe ; `OutgoingMailService.cs:149` en fait la capacité d'un
  `MemoryStream`. Une pièce de 1 Ko déclarée `size=2000000000`, transférée par le médecin, alloue 2 Go avant tout
  contrôle : la réplique tombe, avec tous les médecins qu'elle sert.
- **Assainisseur serveur par liste noire.** `HtmlBodySanitizer.cs` : seuls `javascript:`, `vbscript:` et `data:` sont
  refusés (`:278-300`) ; un attribut d'URL hors liste blanche est gardé (`background`, `:235-240`) ; `style` est gardé
  sauf six jetons (`url(http…)` et `position:fixed` passent, `:53-56`, `:302-311`) ; le mode document médical procède
  par liste noire et ne traite pas `srcdoc` (`:118-123`, `:189-215`). `IsDetached` remonte tous les parents pour
  chaque élément (`:90-94`, `:250-262`) : coût quadratique sur un HTML très imbriqué, sans borne de profondeur, à
  chaque lecture.
- **Blocage des contenus distants contournable (clients).** Mobile `core/utils/remote-content.util.ts:16` et `:24`
  (`/^\s*(?:https?:)?\/\//i`), web `libs/mss/src/core/utils/remote-content.util.ts:18` : décision sur le texte. Une
  URL `https:\\hôte\p.gif` (le navigateur lit `\` comme `/`), une URL relative, un `<base href>` ou un `srcdoc`
  échappent au blocage ; l'image se charge à l'ouverture.
- **Liens d'un mail (mobile).** `mail-body.component.html:88` rend le corps sans intercepter les clics. L'origine de
  l'application est `https://app.weda.fr` (`capacitor.config.ts:15`) : un lien vers cette origine recharge
  l'application sur une route interne (dont `/authentication?code=…`) ; tout autre schéma part en intention Android.
- **Assistant IA.** Web : `core/utils/ai-markdown.util.ts:31-37` neutralise `html` et `image`, pas `link` ; un lien
  d'hameçonnage produit par une injection dans un mail est cliquable, sans domaine visible. Mobile :
  `features/mail/components/ai-chat/ai-chat.component.ts:412-417` ouvre `${scheme}:${value}` (`tel:`, `sms:`) sans
  valider le numéro ; `:327-345` pré-remplit des destinataires proposés par le modèle.
- **Export CSV du journal d'audit (web).** `features/audit/mss-audit.component.ts:291-296` (`escapeCsv`) ne traite que
  `;`, `"` et le saut de ligne ; l'objet d'un mail reçu (`:261`) commençant par `=` est évalué par le tableur.

## Objective

Une pièce jointe ou un contenu venu d'un mail ne s'exécute jamais dans l'application, ne charge aucune ressource
distante sans le geste du médecin, et ne peut pas faire tomber le serveur.

Règles :

1. **Type des pièces jointes.**
   - Le serveur sert en `application/octet-stream` tout type hors d'une liste blanche (PDF, images matricielles, texte
     brut), avec `Content-Security-Policy: sandbox` sur toute réponse de téléchargement.
   - Les clients forcent le type de tout aperçu (`previewBlob`, web ; équivalent mobile).
   - Le PDF d'un document médical est désigné par son identifiant de pièce, jamais par son nom.
2. **Taille.** Aucun tampon n'est dimensionné sur une taille déclarée par l'expéditeur. La copie est plafonnée à la
   taille maximale de pièce jointe et refusée au-delà (400 `ProblemDetails`).
3. **Assainisseur serveur par liste blanche.**
   - Schémas : `http`, `https`, `mailto`, `cid` ; `data:image/*` sur `img` seulement.
   - CSS : propriétés en liste blanche, sans `url()` ni `position`.
   - Attributs d'URL hors liste retirés ; `srcdoc` retiré, dans le corps comme dans le mode document médical.
   - Profondeur d'imbrication (512) et taille de corps bornées ; au-delà, le contenu est rendu en texte.
4. **Blocage des contenus distants (clients).** Toute décision se prend sur l'URL analysée (`new URL(valeur, base)` :
   protocole et hôte), jamais sur le texte ; une URL relative est traitée comme distante ; `base` et `srcdoc` sont
   retirés. « Afficher les images » reste le seul moyen de charger une ressource distante.
5. **Liens d'un mail (mobile).** Seuls `https:` et `mailto:` s'ouvrent, hors de la WebView, après affichage de l'hôte ;
   un lien vers l'origine de l'application n'est jamais suivi.
6. **Assistant IA.**
   - Web : un lien est rendu avec son domaine visible, et s'ouvre dans un nouvel onglet isolé
     (`rel="noopener noreferrer"`).
   - Mobile : un numéro est validé (forme téléphonique) et affiché avant ouverture ; les destinataires d'une action
     sont pris dans le carnet ou l'Annuaire et confirmés à l'écran.
7. **Export CSV.** Une cellule qui commence par `=`, `+`, `-`, `@`, une tabulation ou un retour chariot est
   neutralisée (préfixe apostrophe) et mise entre guillemets.

### Hors périmètre

- La regex sans délai de `CDAHtmlTransformer` (`interop-cda`) : plausible, à qualifier par un test avant d'ouvrir une
  task sur ce dépôt.
- Le XSS de rédaction et les contenus stockés (brouillons, modèles, signatures) : task-469.

## Definition of Done

- [ ] Tests unitaires : liste blanche des types servis ; assainisseur (schémas, CSS, attributs d'URL, `srcdoc`,
      profondeur) ; estimation de taille sans paramètre déclaré.
- [ ] **Test d'intégration de bout en bout (règle 1b)** : un CDA avec PDF et une pièce `text/html` homonyme du PDF ;
      `GET` de la pièce HTML rend `application/octet-stream` et l'en-tête `Content-Security-Policy: sandbox` ; le PDF
      du document, demandé par son identifiant, rend `application/pdf`. Vu rouge.
- [ ] **Test d'intégration du transfert** : transférer un mail dont la pièce de 1 Ko déclare `size=2000000000` réussit
      (pièce intacte) ; une pièce réellement au-delà du plafond est refusée en 400 `ProblemDetails`. Vu rouge (par
      mutation : capacité rétablie sur la taille déclarée).
- [ ] **Test d'intégration de l'assainisseur** : un corps porteur de `background=`, `style="background:url(…)"`,
      `position:fixed`, `srcdoc` et d'un lien `intent:` est relu par `GET …/emails/content/{uid}` sans eux ; un HTML
      imbriqué 100 000 fois est servi en texte, dans un temps borné. Vu rouge.
- [ ] **Deux personnes sur la même boîte** (règle 14) : le délégataire télécharge une pièce ; la trace
      `AttachmentDownload` porte le délégataire (RPPS, nom, rôle).
- [ ] Tests de composant web et mobile, vus rouges par mutation : aperçu PDF forcé en `application/pdf` (web, deux
      sites) ; blocage de `https:\\…`, d'une URL relative, de `base` et de `srcdoc` ; liens d'un mail filtrés et
      confirmés (mobile) ; lien de l'IA avec domaine visible (web) ; numéro validé (mobile) ; cellule CSV neutralisée.
- [ ] **Scénarios e2e** ajoutés à `Api/Mail/e2e/scenarios.yml`, mobile et angular requis :
      - `E2E-DETAIL-007` v1 : « un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les
        images » » ;
      - `E2E-ATTACH-002` v1 : « le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas ».
- [ ] Trou du filet : `E2E-DETAIL-007` et `E2E-ATTACH-002` prouvés rouges sur le code non corrigé, lignes ajoutées dans
      `conventions/e2e.md`.
- [ ] Prévention (règle d'or) :
      - `conventions/csharp.md` : « liste blanche, jamais liste noire, pour tout contenu servi » ; « jamais de capacité
        ou de tampon tirés d'une taille déclarée par un tiers » ;
      - `conventions/angular.md` : « décider sur `new URL()`, jamais sur une regex de texte » ; « tout aperçu de blob a
        un type forcé ».
- [ ] Aucune donnée de santé dans les logs ; `data-testid` sur chaque élément interactif ajouté.
- [ ] Build et tests verts : `HealthPlatform.Api.Mail.sln`, weda2 (`nx build weda2`, `nx test weda2`,
      `nx test mss-lib`), client-mobile (`npm run build`, `npm test -- --watch=false --browsers=ChromeHeadless`).
- [ ] client-angular : code-only, aucun commit.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`), weda2 (`cd Client/Angular/front && npm start`) et le
   mobile (`cd Client/Mobile && npm start`).
2. Injecter un CDA avec PDF, accompagné d'une pièce `text/html` portant le même nom que le PDF généré et un script.
   Web : ouvrir le mail ; le PDF s'affiche, rien ne s'exécute.
3. Injecter un mail aux images distantes déguisées (`https:\\…`, URL relative, `background=`, `url()` dans un style).
   Web et mobile, onglet réseau ouvert : aucune requête externe avant « Afficher les images ».
4. Mobile : dans un mail, toucher un lien `tel:` puis un lien vers `https://app.weda.fr/…` : le premier demande
   confirmation après validation du numéro, le second n'est pas suivi.
5. Transférer un mail dont une pièce déclare une taille de 2 Go : le transfert aboutit, l'API reste stable.
6. Web : exporter le journal d'audit contenant un mail d'objet `=HYPERLINK("https://exemple";"Ouvrir")` ; l'ouvrir
   dans un tableur : la cellule est du texte.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — sécurité transverse de la lecture des messages
- **Vague Ségur** : hors Ségur — correctif de sécurité
- **Exigences DSR honorées** : non applicable — exigences PGSSI-S (intégrité, confidentialité, disponibilité)
- **INS** : non applicable — aucune identité patient manipulée
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel
- **Habilitations** : personnes de la boîte sous verdict de l'opérateur (règle 14), inchangé
- **Interop CI-SIS** : CDA R2 avec PDF embarqué (`nonXMLBody` ou pièce externe) : désignation du PDF par identifiant ;
  lecture inchangée
- **Tracé PGSSI-S** : inchangé — téléchargement et export déjà tracés au nom de la personne
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base de la boîte
- **AIPD / impact RGPD** : inchangée — la lecture d'un message n'est plus révélée à l'expéditeur à l'insu du médecin

## Retours de recette

### Recette du 2026-12-17 — **ok** (humain, poste)

- **Code monté**, chaque branche fusionnée localement avec son intégration, sans conflit :
  - api-mail : `d22857bb`, avec 4 commits de `develop` ;
  - client-mobile : `d9be224`, avec 3 commits de `develop` ;
  - client-angular : `3c5dff60`, avec 4 commits de `feature/nova-mss-weda-integration`.
- **Montage** : 122 s. Un premier essai a échoué parce que `postgres-pgvector` refusait les connexions : il sortait
  d'un redémarrage, et son fsync a duré ~7 min. Rien n'a été touché.
- **Boîte** : `virginie.medecinrpps0062267@medecin.formation.mssante.fr`.
- **Parcours proposés** :
  - règle 1, avec les CDA, leur PDF et une pièce `DOC00001.html` (`text/html`) :
    - INBOX UID 5118, « Compte-rendu de consultation LOUIS Jayson » ;
    - INBOX UID 5120, « SEYFERT Marie » ;
  - lecture HPRIM après task-535 : INBOX UID 16335 (`resultat.hpm`) ;
  - images distantes collées dans un mail envoyé à soi-même ;
  - liens `tel:` et `app.weda.fr` sur mobile ;
  - export CSV d'un objet `=HYPERLINK(…)` ;
  - liens de l'assistant IA.
- **Verdict humain** : ok. Le détail point par point n'a pas été communiqué.
- **Non montable en recette** :
  - le transfert d'une pièce qui déclare 2 Go, couvert par le test d'intégration de transfert ;
  - les images déguisées (`https:\\`, `<base>`, `srcdoc`), couvertes par E2E-DETAIL-007.

  Les seeds de ces deux cas ne se déposent que dans la boîte IMAP de `/e2e`.
- Bases de dev non restaurées (recette ok).

## Timings

*(généré par `tools/timing/report.sh --task task-470 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 00 s | — | — | — | 3 branches fix/ (api-mail, client-mobile, client-angular) |
| /recette | ok | 34 min 16 s | — | — | — | — |
| /develop | ok | 40 min 07 s | 32 (18 min 35 s) | 42 (4 h 38 min) | — | api-mail 21B/27T, client-angular 5B/7T, client-mobile 6B/8T, e2e ×2 (9 min 22 s), reprise 9, synchronisation, S2 vert |
| /review-code | ok | 1 min 42 s | — | — | — | passage 13 APPROVED |
| /sonar | ok | 32 min 19 s | 5 (6 min 49 s) | 20 (1 h 53 min) | 8 (4 min 49 s) | api-mail 5B/20T, après reprise 9, QG OK, 96,9 % |
| /lint-angular | ok | 37 s | — | — | — | après reprise 9, 0 erreur |
| /lint-mobile | ok | 20 s | — | — | — | après reprise 9, 0 erreur |
| /e2e | ok | 3 min 10 s | — | — | — | e2e ×9 (16 min 07 s), après reprise 9, vert, aucun flaky |
| /review | ok | 39 s | 2 (1 min 31 s) | 2 (27 min 14 s) | — | api-mail 1B/1T, client-mobile 1B/1T, e2e ×1 (0.7 s), PR mises à jour après recette (api-mail #413, mobile #157, angular !12564) |
| /tech-writer | ok | 10 s | — | — | — | E025, v0.10 complétée (reprise 9) |
| /merge | ok | 5 min 50 s | — | — | — | — |
| **Total cycle** | | **2 h 00 min** | **39 (26 min 57 s)** | **64 (6 h 59 min)** | **8 (4 min 49 s)** | |

Autres commandes mesurées : lint ×6 (2 min 35 s), restore ×4 (2 min 34 s)

## Branches

> **Pré-flight** (task-533) : basculé : api-mail, client-mobile depuis `fix/hpf-task-469-redaction-sans-script-citations` (task-469 en done-) → develop ; client-angular depuis la même branche → feature/nova-mss-weda-integration.
> **Note** : la DoD mentionne « client-angular : code-only, aucun commit » ; règle inversée le 2026-12-10 (CLAUDE.md) — client-angular est pushable (branche + PR TFS).

- `api-mail` (pushed) : fix/hpf-task-470-pieces-jointes-et-contenus-distants — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-470-pieces-jointes-et-contenus-distants
- `client-mobile` (pushed) : fix/hpf-task-470-pieces-jointes-et-contenus-distants — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-470-pieces-jointes-et-contenus-distants
- `client-angular` (pushed, TFS) : fix/hpf-task-470-pieces-jointes-et-contenus-distants — depuis feature/nova-mss-weda-integration

## Develop log

**Serena** : non utilisé, repli git grep.

### api-mail — `f6247cd8`
- Type servi en liste blanche (`ServedAttachment`), CSP `sandbox` sur toute réponse de téléchargement (nom, identifiant,
  ZIP), composée avec celle de `SecurityHeadersMiddleware` (elle l'écrasait). Nouvelle route
  `GET …/emails/{uid}/attachments/{attachmentId}/download` : le PDF d'un document se désigne par son identifiant.
- Taille : `EstimateAttachmentSize` ignore le `size` déclaré ; le transfert lit par blocs sous le plafond
  (`ReadBoundedAsync`), 400 `ProblemDetails` au-delà.
- Assainisseur en liste blanche (schémas, attributs d'URL, CSS), `srcdoc` retiré (corps et mode médical), profondeur 512
  estimée linéairement avant l'analyse (AngleSharp est quadratique en profondeur : 76 s → 1 s sur 100 000 niveaux),
  taille 4 Mi, rendu en `<pre>` au-delà.
- Règle 1b — tests d'intégration (vraie pile, PostgreSQL, Dovecot) : `AttachmentsAndRemoteContentEndToEndTests`
  (HTML homonyme servi en octet-stream + `sandbox;`, PDF lu par son identifiant, 404 problem+json, trace du délégataire —
  règle 14, corps hostile relu sans ses vecteurs, 100 000 niveaux servis en `<pre>` en temps borné),
  `SendPathsEndToEndTests` (part déclarée 2 Go livrée intacte sous 1 Go alloué ; part au-delà du plafond → 400, rien ne
  part), `SecurityHeadersIntegrationTests` (politique de l'action gardée).
- **Preuves rouges par mutation** (restaurées, vérifiées) : M1 type déclaré servi → `text/html` au lieu d'octet-stream ;
  M3 taille déclarée et capacité rétablies → 2 018 914 696 octets alloués ; M4 pas de plafond → mauvais message ;
  M5 liste noire d'URL / M5b CSS libre → vecteurs relus ; M6 sans borne linéaire → 1 min 23 s, rouge ; M7 CSP
  remplacée → 2 rouges ; M8 trace sautée → `Assert.Single` vide. Route par identifiant : 404 sur le code d'avant.
- Build vert ; suite complète : 8 745 verts, 19 ignorés, 1 rouge `ThreadCountsScopedLoadTests.AddingForeignMailsDoesNotReadMoreRows`
  (doublon de clé au seed, collision de suffixe), **flaky préexistant**, vert rejoué seul (15/15) ; ne touche pas la task.
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular) — seule une route est ajoutée.
- Contrôles mécaniques §Q 2b : aucun résultat.

### client-angular — `b04a176d`
- `remote-content.util` : décision sur `new URL(valeur, base)` (relative = distante ; locales : cid, data, about, `#`),
  `<base>` et `srcdoc` retirés même après « Afficher les images », `@import` et `image-set()` retirés, échappements CSS
  décodés avant le jugement.
- PDF d'un document (mail-body `loadPdf` et `downloadPdf`, mail-read-only-view `ensurePdfLoaded`, medical-document-modal) :
  `downloadMedicalDocumentPdf(…, pdfAttachmentGuid)` et `previewBlob(blob, 'pdf')`.
- Lien de l'IA (`renderAiLink`) : http(s)/mailto seulement, domaine visible, `target=_blank`, `rel="noopener noreferrer"`.
- Export CSV : cellule commençant par `= + - @ \t \r` → apostrophe et guillemets.
- **Preuves rouges** : W1 ancien util → 13 rouges ; W2/W4 type non forcé (mail-body, read-only) ; W3/W5/W6 PDF par son nom
  (mail-body, read-only, modale) ; W7 sans rendu de lien → 6 rouges ; W8 CSV sans neutralisation → 6 rouges.

### client-mobile — `aa19f6c`, `2e2b6a9`
- Même util (miroir). Liens d'un mail (`onBodyLinkClick`, `external-link.util`) : https/mailto seulement, confirmation qui
  montre l'hôte (ou l'adresse), ouverture hors WebView, jamais l'origine de l'app (`app.weda.fr`, `capacitor.config.ts`).
- Assistant : numéro validé (`normalizePhoneNumber`) puis affiché et confirmé avant `tel:`/`sms:` ; destinataires repris
  seulement s'ils sont dans le carnet (`searchContacts`), listés et confirmés avant la rédaction.
  **Limite** : l'Annuaire ne se cherche pas par adresse (`searchPractitioners` : nom, RPPS…), une adresse hors carnet
  n'est donc pas pré-remplie ; le médecin peut la saisir.
- Modale de document : PDF par son identifiant, `asPdf` à l'aperçu comme au téléchargement.
- **Preuves rouges** : MB1 ancien util → 13 rouges ; MB2 clic non intercepté ; MB3 origine de l'app suivie ; MB4 numéro
  non validé → 4 rouges ; MB5 destinataires non contrôlés ; MB6 PDF par son nom ; MB7 type non forcé.

### Scénarios e2e (règle 1c) — montage `--serve-only` commun, `--grep "E2E-DETAIL-007|E2E-ATTACH-002"`
- **Verts sur le code corrigé** : Angular 2/2 ; mobile 2/2 (E2E-ATTACH-002 fait désormais analyser le message avant
  d'ouvrir la fiche, `2e2b6a9`).
- **Rouges sur le code client d'avant** (`src/` des deux clients remis à leur branche d'intégration, backend corrigé) :
  - E2E-DETAIL-007, les deux clients : « aucune ressource distante demandée avant « Afficher les images » » —
    `https://pixel.e2e-distant.invalid/barre-inversee.gif` chargée à l'ouverture ;
  - E2E-ATTACH-002 mobile : « l'aperçu est le PDF du document, pas la pièce HTML homonyme » — reçu `<html` ;
  - E2E-ATTACH-002 Angular : « l'aperçu est typé application/pdf » — reçu `application/octet-stream` (la pièce
    homonyme, désormais servie en octet-stream par api-mail).
  Code restauré, vérifié (`git status` propre).
- Anomalie d'outillage : au démontage, « le backend ne s'est pas arrêté seul en 3 min : arrêt forcé ». Aucun conteneur
  ni port laissé.

### Builds et suites
- api-mail : build vert, suite complète (voir plus haut). client-angular : `npm run build` vert, `npm test` vert.
  client-mobile : `npm run build` vert, 2 401 tests verts ; `ng lint` propre. ESLint des fichiers touchés : 0 erreur.
- Vert marqué (`green.py mark`) : api-mail `f6247cd8`, client-angular `b04a176d`, client-mobile `2e2b6a9`.

### Passe qualité (§Q)
- Revue faite sans sous-agent (brief du worker) : aucune simplification appliquée, sur les trois dépôts.

### Prévention
- `conventions/csharp.md` : `liste-blanche-contenu-servi`, `taille-declaree-par-un-tiers`.
- `conventions/angular.md` : `decider-sur-l-url-analysee`, `apercu-de-blob-type-force`.
- `conventions/e2e.md` : deux lignes aux « Trous du filet » (E2E-DETAIL-007, E2E-ATTACH-002).

### Reprise 1 après /review

Serena : non utilisé dans la reprise (périmètre connu : appelants listés par le relecteur), repli git grep.

- **B1 — la borne de profondeur se contournait.** `HtmlBodySanitizer.ExceedsDepth` est réécrit pour suivre l'analyseur HTML5 :
  - une pile de noms ouverts : une fermante ne ferme que l'élément de même nom, avec tout ce qui a été ouvert depuis, et une fermante orpheline ne ferme rien ;
  - `<div/>` compte, car la barre est ignorée sur un élément non vide ;
  - la fin de balise est cherchée hors guillemets ;
  - le contenu de `script`, `style`, `textarea`… est sauté.

  Le coût reste linéaire : chaque élément est dépilé une fois. Tests :
  - unitaires : `ExceedsDepth_FormsThatStillOpenAnElement_Count`, pour `<div/>`, `<div></x>`, `<div title="/>">` et `<div title='a>b'>` ;
  - d'intégration : `ABodyNestedAHundredThousandTimes…`, en théorie sur `<div>`, `<div/>` et `<div></x>`.

  Rouges sur le code d'avant :
  - unitaires : 3 formes sur 4 ;
  - intégration `<div/>` : 92 s ; `<div></x>` : rouge sur la borne des 30 s.

  Vert : les 8 tests de la classe passent en 28 s. Deux faux positifs du code d'avant sont corrigés au passage, vus rouges puis verts : `<div><span><em>x</div>` répété, et les balises écrites dans un `<style>` ou un `<script>`.
- **B2a — le mode document médical n'avait pas de test d'intégration (règle 1b).** Nouveau test `ACdaNarrativeLoadingARemoteImage_IsReadWithoutIt`, avec le helper `CdaSampleCorpus.WithNarrative`. Il prend un vrai CDA du corpus, injecte dans la partie narrative `style="background:url(https://…)"` et `image-set("https://…")`, déroule l'enrichissement puis relit `MedicalDocuments[].BodyHtml`.
  - Rouge sur le code d'avant : `image-set` laissé.
  - Mutation **MC** (`HasRemoteCssUrl` retiré du filtre de style médical) : rouge (`url(https://…fond.gif)` trouvé).
  - Écueil : la première version portait `styleCode="Bold"`. La transformation CDA → HTML ne recopie alors pas `style`, et le test restait vert sous MC. `styleCode` est retiré, puis MC est rejouée (voir `conventions/csharp.md`, `vecteur-injecte-doit-atteindre-la-couche`).
- **B2b — aucun test ne lisait la politique sur le ZIP (règle 1b).** Assertion ajoutée dans `AHtmlPartNamedLikeTheDocumentPdf…`, derrière le vrai middleware : `GET …/attachments/download/zip` renvoie 200 `application/zip` avec `Content-Security-Policy` qui commence par `sandbox;`. Mutation **MZ** (`MailController.cs:1025` retirée) : rouge (`Expected start: "sandbox;"`).
- **`image-set(` en mode document médical** : ajouté à `DangerousCssTokens`. Test unitaire `SanitizeMedicalDocument_RemovesARemoteImageSet` et test d'intégration B2a, rouges avant.
- **Mobile, `mailto:%E0`** : `mailLinkTarget` entoure `decodeURIComponent` d'un `try`, et une valeur indécodable donne `null`. Spec `external-link.util`, rouge avant (exception).
- **Mobile, ancre interne** : un lien `#…` du corps est ignoré, sans alerte « Lien non suivi ». Le sanitizer d'Angular retire les `id` du corps : il n'existe pas de cible où défiler. Spec `mail-body.links`, rouge avant (alerte créée).
- **Web et mobile, `CSS_URL`** : l'extraction suit la grammaire CSS, et une chaîne entre guillemets va jusqu'au guillemet fermant. Specs `remote-content.util` (parenthèse, apostrophe), rouges avant sur les deux clients.
  - Écueil de la reprise : une première version excluait les espaces de la forme nue, ce qui cassait le cas déjà prouvé « url() à barre inverse » (`\b` décodé en caractère d'espacement). Corrigé avant le commit, spec vue verte.

Relecture du correctif :
- `ExceedsDepth` a deux appelants, `Sanitize` et `SanitizeMedicalDocument`. Les deux gardent leur repli et ne voient qu'un estimateur plus juste.
- `DangerousCssTokens` n'est lu qu'en mode médical. `image-set` retire aussi un `image-set` en `data:` : c'est accepté.
- `CSS_URL` n'a qu'un site par client.

Commits poussés :
- api-mail : `667fd0d2` ;
- client-mobile : `de69523` ;
- client-angular : `66520f77`, sur TFS.

Suites complètes, toutes vertes et marquées vertes :
- api-mail : 8 756 tests passés, 0 échec, 19 ignorés ;
- client-mobile : build, 2 405 tests et `ng lint` propre ;
- client-angular : build et `npm test`, rejoué après l'auto-fix Prettier du fichier source.

Préventions :
- `conventions/csharp.md` : `garde-avant-analyse-suit-l-analyseur` et `vecteur-injecte-doit-atteindre-la-couche` ;
- `conventions/angular.md` : récidive de `decider-sur-l-url-analysee` (2) et `decode-uri-peut-lever`.

### Reprise 2 après /review

Serena : non utilisé dans la reprise (les appelants de `ExceedsDepth`, `HasRemoteCssUrl` et `blockCss` sont connus et
listés par le relecteur au passage 2). Repli `git grep`.

**B1 (récidive) — la borne de profondeur ne se contourne plus, et le coût est borné quoi qu'elle manque.**

1. **Un estimateur conservateur** : nouvelle classe `HtmlDepthEstimator`. Elle ne doit jamais estimer moins
   que la pile réelle.
   - Un commentaire finit exactement comme pour le tokenizer : `<!-->`, `<!--->`, `-->` ou `--!>`.
   - Une ouvrante écrite dans une valeur d'attribut ou dans un contenu brut (`script`, `style`, `title`…)
     compte. Une fermante qui s'y trouve ne ferme rien.
   - Les fermantes suivent les règles de portée de HTML5 :
     - une fermante ordinaire s'arrête au premier élément spécial ;
     - une fermante spéciale s'arrête à une limite de portée ;
     - les fermantes de tableau suivent la portée de tableau ;
     - `</form>` ne retire que le formulaire ;
     - `</body>` ne dépile rien.
   - Les éléments de mise en forme comptent tant que leur propre fermante ne les retire pas, sous la règle
     de l'« arche de Noé », en comparant les attributs par empreinte.
   - Fermetures implicites modélisées : `p` par les blocs, `li`, `dd`/`dt`, cellules et lignes. Une partie
     de tableau hors tableau est ignorée.
   - Le nom de balise est lu jusqu'à une espace, `/` ou `>`, comme le fait le tokenizer.
2. **Un filet** : `HtmlBodySanitizer.ParseWithinBudget`. L'analyse passe par
   `ParseDocumentAsync(html, jeton)` avec un budget de 2 s. Au-delà, le contenu est rendu en `<pre>`, pour le
   corps comme pour le mode document médical.
   - Sur une chaîne, la tâche est rendue déjà terminée (vérifié : `IsCompleted == true`).
   - L'annulation est honorée en 0,30 s sur 100 000 `<div>`.

Tests unitaires, jeu `NestingForms` (17 formes) :
- `ExceedsDepth_FormsTheParserNestsDespiteAClosingOrASkip_Count` ;
- son contrôle de vérité `TheParser_NestsEachForm_BeyondTheBound` : AngleSharp imbrique réellement chaque forme
  au-delà de 512 ;
- `ExceedsDepth_MessagingMarkupRepeatedThousandsOfTimes_DoesNotCount` (6 balisages de messagerie répétés
  3 000 fois, dont les commentaires conditionnels d'Outlook), avec un contrôle de vérité : profondeur réelle
  inférieure à 64.

Deux attentes que j'avais écrites de tête étaient fausses : `<div><form></div>` et
`<table><tr><td><object></td>`, que l'analyseur referme bel et bien. Elles sont remplacées par
`<form><div></form>`. Le test `ExceedsDepth_TagsInsideAStyleOrAScript_DoNotCount` de la reprise 1 est retiré :
une balise dans un `style` compte désormais, puisque `<svg><style>` imbrique vraiment.

Tests d'intégration : la théorie `ABodyNestedAHundredThousandTimes…` gagne les lignes `<!-->`, `<div a=x="`,
`<svg><title>`, `<span><div></span>` et `<b x="1"><div></b>`.

Rouges sur le code de `667fd0d2` :
- tests unitaires : 16 formes sur 17, et le faux positif `<a href>lien<p>suite` ;
- tests d'intégration :
  - `<!-->` : 92 s ;
  - `<div a=x="` : 83 s ;
  - `<svg><title>` : 84 s, avec un corps vide ;
  - `<span><div></span>` et `<b x="1"><div></b>` : la requête est annulée après 5 à 6 min.

Mutation **MN** (le budget ignoré, `CancellationToken.None`) : `Sanitize_AParseLongerThanTheBudget_IsServedAsText`
devient rouge.

**Limite consignée** : aucun test d'intégration ne force le filet. `ImapService` et l'analyse CDA, qui servent le
message, reçoivent l'assainisseur de la fixture partagée (`ForwardedServices`), et non de l'hôte du test, si bien
qu'un budget minuscule ne peut y être injecté. Aucune forme connue n'échappe à l'estimateur, donc aucune entrée
réelle n'atteint le filet. Il est prouvé par le test unitaire et par MN, et le comportement de bout en bout
(« un message hostile est servi en texte, en temps borné ») par les huit lignes de la théorie d'intégration.

**B3 — mode document médical en temps linéaire.**
- `HasRemoteCssUrl` lit des `ReadOnlySpan` sans copie.
- Tests :
  - unitaire `SanitizeMedicalDocument_AStyleOfManyEmbeddedUrls_IsReadWithoutCopyingIt` : moins de 200 Mo alloués,
    rouge avant (13 s) ;
  - intégration `ACdaNarrativeWithAHugeStyleOfEmbeddedUrls_IsReadInABoundedTime` : un vrai CDA dont le style
    narratif compte 80 000 `url(data:x)` (près de 2 millions de caractères). Rouge avant (83 s), vert en temps
    borné.
- Pas de borne de taille en mode médical, contrairement à la recommandation du relecteur. Un CDA légitime
  embarque son PDF en `data:application/pdf;base64` dans le HTML : à 4 Mi caractères, il serait rendu en texte.
  Ce mode est borné en temps par le filet, et ses lectures sont désormais linéaires.

**Défaut de la même famille, trouvé en relisant** : `CssComment` (`/\*.*?\*/`, délai de 100 ms) levait
`RegexMatchTimeoutException` sur des `/* ` non refermés, et le serveur répondait 503 (« La messagerie est
momentanément indisponible »). Il est remplacé par `WithoutCssComments`, en un passage. Tests :
- unitaire `Sanitize_AStyleOfManyUnclosedCssComments_IsServed` : rouge avant (`RegexMatchTimeoutException`) ;
- intégration `ABodyStyleOfManyUnclosedCssComments_IsServed` : rouge avant (503).

Écueil : la première version du test répétait `/*`, ce qui forme des `*/`. Elle passait sur le code d'avant et a
été corrigée en `/* `.

**B4 — `url()` et `image-set()` lus en temps linéaire sur les deux clients.**
- `replaceRemoteUrls`, `readUrl` et `closingParenthesis` remplacent `CSS_URL` et `CSS_IMAGE_SET`. Une fonction
  non refermée court jusqu'à la fin, et la forme nue garde ses espaces (écueil de la reprise 1).
- Specs : « url( suivi de milliers d'espaces » (moins de 1 s), « image-set( non refermés » et « url() entre
  guillemets non refermé ».
- Rouges avant :
  - web : 70 s, `image-set` laissé, URL non bloquée ;
  - mobile : deux échecs, et le navigateur Karma se déconnecte sur le premier test.

**Annexe** : sur mobile, `href=" #x"` est ignoré comme une ancre, sans alerte. Spec rouge avant.

Commits poussés :
- client-mobile : `0b8f213` ;
- client-angular : `5ba6c316`, sur TFS ;
- api-mail : `9e5ca5d3`.

Suites :
- client-mobile : build et 2 409 tests, `ng lint` propre ;
- client-angular : build et `npm test`, lint du fichier modifié sans erreur ;
- api-mail : suite complète verte, 8 806 tests passés, 0 échec, 19 ignorés. Le vert est marqué sur les trois dépôts.

Préventions :
- `conventions/csharp.md` :
  - `garde-avant-analyse-suit-l-analyseur` passe à 2 occurrences. Une garde estimée ne suffit jamais seule, et
    chaque forme a son contrôle de vérité ;
  - nouvelle entrée `pas-de-retour-arriere-sur-contenu-recu` ;
- `conventions/angular.md` : `pas-de-regex-a-retour-arriere-sur-contenu-recu`.

### Reprise 3 après /review

api-mail `f7508d16`. client-angular et client-mobile ne changent pas.
Serena : non utilisé dans la reprise. Les appelants de `HtmlBodySanitizer` et de `HtmlDepthEstimator` n'ont pas
changé (interface publique identique), et le relecteur les a listés au passage 3. Repli `git grep`.

**B5 — l'estimateur lit le texte une fois.** `CommentEnd` cherche `-->` et `--!>` par `Next`. La position trouvée
est gardée, et la recherche n'est relancée que lorsque le parcours la dépasse. Les positions ne font que croître,
et une marque absente reste absente.

**B6 — l'assainissement ne modifie plus l'arbre.** Mesuré sur AngleSharp 1.8.5 : retirer un nœud, déballer un
élément ou lire `Children[index]` parcourt la liste des frères. Le coût est quadratique même sans déballage
(40 000 retraits de frères : 0,3 s ; 40 000 déballages : 3,9 s ; 20 000 lectures indexées : 23 s pour 50 000).
- `HtmlBodySanitizer.Write` parcourt l'arbre une fois et écrit le résultat à côté. Les enfants sont énumérés une
  seule fois (`ChildNodes.ToArray()`), et l'écriture passe par le formateur d'AngleSharp, `HtmlMarkupFormatter` :
  - un élément gardé : ouvrante, enfants, fermante (rien pour un élément vide) ;
  - un élément déballé : ses enfants seuls ;
  - un élément retiré : rien.
- Le texte est échappé. Seul le mode document médical écrit tel quel le contenu brut gardé (`style`), comme le
  faisait `OuterHtml`. Le saut de ligne initial de `pre`, `textarea` et `listing` est doublé, comme le fait
  AngleSharp. L'équivalence a été vérifiée contre `OuterHtml` sur un banc dans le scratchpad, et par
  `Sanitize_SerializesLikeTheParser` et `SanitizeMedicalDocument_KeepsTheStyleSheetAsWritten`.
- **Le budget de 2 s couvre l'assainissement entier.** Un `Budget` fournit un jeton à l'analyse et une horloge au
  parcours, consultée tous les 1 024 nœuds. Une horloge peut être injectée (`TimeProvider`, constructeur interne).
  Au-delà du budget, le contenu est rendu en `<pre>`, dans les deux modes.

**Faux positif du passage 3** : l'estimateur pose un marqueur à l'ouverture de `td`, `th`, `caption`, `object`,
`applet`, `marquee` et `template`, et retire la mise en forme jusqu'au marqueur quand l'élément sort de la pile.
L'« arche de Noé », l'algorithme d'adoption et le remplacement de `a`/`nobr` s'arrêtent au dernier marqueur, comme
dans l'analyseur.

**`TagName` dans une région opaque** s'arrête aussi au `<` suivant : chaque caractère n'est lu qu'une fois.

Preuves rouges, sur le code d'avant (`9e5ca5d3`) :

| Test | Avant | Après |
|---|---|---|
| `ExceedsDepth_ManyComments_AreReadInLinearTime` (`<!---->` et `<!--x--!>` × 150 000) | 40 s et 37 s, borne 2 s | vert |
| `ExceedsDepth_DistinctFormattingLeftOpenInEachCell_DoesNotCount` (600 lignes, `<font>` distinct ; vérité : profondeur < 64) | faux positif | vert |
| `Sanitize_ABudgetSpentDuringTheWalk_IsServedAsText` (100 000 frères, deux modes, horloge pas à pas) | 3 min 17 s, servi en HTML (vu rouge avec le constructeur d'avant, sans horloge) | vert |
| `Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime` (100 000 frères gardés, déballés ou retirés, deux modes) | non rejoué en entier : la même entrée que la ligne précédente coûte 3 min 17 s | vert, < 10 s |
| `Sanitize_SerializesLikeTheParser` (`<pre>` à saut de ligne doublé) | le saut de ligne perdu | vert |
| intégration `ABodyOfManyComments_IsServedInABoundedTime` 4716 / 4719 | 3 min 39 s / 4 min 24 s, borne 30 s | vert |
| intégration `AFlatBodyOfManySiblings_IsServedInABoundedTime` 4717 (60 000 frères à déballer) | 50 s, borne 30 s | vert |
| intégration `ACdaNarrativeOfManySiblings_IsReadInABoundedTime` 4718 (vrai CDA, 150 000 `<br/>`) | 3 min 35 s, borne 30 s | vert |

Le premier essai de 4717 (300 000 frères) passait sur le code d'avant : l'analyse dépassait le budget de 2 s et
le corps partait en `<pre>` avant le parcours. Le test a été ramené à 60 000 frères pour que le parcours soit en
cause. Son assertion « pas d'`<img>` distant » était fausse sur un corps analysé : l'assainisseur garde une image
`https` (le blocage des contenus distants est côté client). Elle est remplacée par la mise en forme gardée.

Suites :
- api-mail complète : domaine 388, infrastructure 750, api 1 461, application 4 696, tous verts. Intégration :
  1 525 verts, 1 rouge, `AFlatBodyOfManySiblings` (l'assertion fausse ci-dessus).
- Après la correction du test : la classe `AttachmentsAndRemoteContentEndToEndTests`, 19 sur 19 vertes, en 56 s.
- Le vert n'est **pas marqué** : la suite complète n'a pas tourné sur ce code exact.
- Durée de la suite d'intégration : 25 min, comme aux reprises 1 et 2 (24 min).

Prévention : `conventions/csharp.md`, `pas-de-retour-arriere-sur-contenu-recu`, récidive (Occurrences 2).
- Une recherche répétée garde sa position.
- Un arbre AngleSharp ne se modifie pas en boucle, et ses enfants ne se lisent pas par leur rang.
- Le budget couvre tout le traitement.

### Reprise 4 après /review

Décision humaine du 2026-12-15, option A. api-mail `c70d188a`. client-angular et client-mobile ne changent pas.
Serena : non utilisé dans la reprise. Les appelants de `HtmlBodySanitizer` et de `HtmlDepthEstimator` n'ont pas
changé (interface publique identique), et le relecteur les a listés au passage 4. Repli `git grep`.

**B8 — les attributs ne sont plus retirés de l'arbre.** `SanitizeAttributes` et
`SanitizeMedicalDocumentAttributes` disparaissent. Chaque mode porte une `Policy` : le verdict de l'élément, la
valeur gardée d'un attribut (`null` = attribut écarté, `style` filtré par `AllowedCss`) et le mode d'écriture du
texte brut. `WriteOpenTag` écrit l'ouvrante à partir des seuls attributs gardés, échappés comme le fait le
formateur d'AngleSharp (`&`, `"`, espace insécable). Aucun `RemoveAttribute`, donc un coût linéaire.

**B7 — l'estimateur suit l'analyseur, vérifié par fuzzing.** Le correctif nommé au passage 4 (vider la liste au
plus une fois par fermeture, aucun marqueur dans un `svg` ou un `math`) a été fait. Pour ne pas attendre un
cinquième passage, l'estimateur a ensuite été confronté au vrai analyseur par un banc de fuzzing (scratchpad) :
- unités aléatoires de balises, répétées 150 à 700 fois ;
- profondeur réelle de la pile mesurée sur l'arbre d'AngleSharp 1.8.5 (éléments vides HTML exclus) ;
- comparaison avec `ExceedsDepth` à 512 ;
- 3 000 cas par graine.

Le banc a trouvé d'autres sous-estimations, de la même famille que B1. Leurs causes, toutes corrigées :
- **la mise en forme était comptée dans la liste seule.** Or un `<em>` ouvert est aussi dans la pile. Elle est
  désormais dans les deux, et le plafond de l'arche de Noé ne s'applique qu'à la liste ;
- **la reconstruction** se fait aux mêmes points que l'analyseur : sur le texte et sur la plupart des ouvrantes,
  pas sur les blocs, les tableaux ni les éléments de tête. Un `a` ou un `nobr` déjà actif est fermé, puis la
  mise en forme est reconstruite ;
- **`tbody` et `tr` implicites** autour d'une cellule ouverte directement dans un tableau ;
- **le contenu étranger** (`svg`, `math`) : une fermante n'y dépile que l'élément courant de même nom ;
  `style`, `iframe` ou `plaintext` n'y sont pas du texte brut ; `CDATA` n'existe que là ;
- **les attributs** sont lus par les états exacts du tokenizer (`<div a=x=">` ne ferme pas la balise) ;
- **`frameset`** borne une portée ;
- **`li`/`dd`/`dt`** cherchent l'élément à fermer avant de fermer le paragraphe : un élément spécial sous le `p`
  (`noscript`) arrête la recherche.

Résultat final : 24 graines × 3 000 cas, **aucune sous-estimation**. Les faux positifs restent de l'ordre de 27 %
sur ce bruit aléatoire, qui n'est pas du HTML de messagerie. Le HTML de messagerie du test
(`<p title="<div>">x</p>`, qui était un faux positif avant) n'est plus compté.

**Règle 1b et B7** : B7 n'est pas observable par l'endpoint. Que l'estimation l'arrête ou non, le budget de 2 s
rend le contenu en `<pre>` : la réponse est la même. Les deux lignes d'intégration demandées pour B7 ont été écrites
puis retirées, car elles étaient vertes sur le code d'avant. La preuve rouge de B7 est donc au niveau de
l'estimateur : les tests unitaires, chacun doublé de son contrôle de vérité contre le vrai analyseur. B8, lui, est
observable : il est prouvé par un test d'intégration.

Preuves rouges, sur le code d'avant (`f7508d16`) :

| Test | Avant | Après |
|---|---|---|
| `NestingForms` : les deux formes du passage 4 (`<object>` puis `<td>` en cellule, `<td>` dans un `svg`), `<em>`, `<svg></tr><em><nobr></span></svg>`, `</math><frameset><p>`, `<noscript><dt><p>` | sous la borne (ex. `<em>` × 513 estimé 3, `<noscript><dt><p>` × 520 estimé 4) | vert, contrôle de vérité vert |
| `NestingForms` : `<em><g><a>`, `<p><div a=x=">`, `<image><!--><svg><g><plaintext>`, `<math><iframe><image></object>` | déjà comptées (gardes contre la régression des correctifs ci-dessus) | vert |
| `ExceedsDepth_CellsOpenedDirectlyInATable_CountTheirImpliedRowAndBody` (`<table><td>` × 200) | sous la borne | vert |
| HTML de messagerie `<p title="<div>">x</p>` | faux positif (estimé 514) | vert |
| `Sanitize_AnElementOfManyAttributes_IsReadInLinearTime` (300 000 attributs, deux modes, borne 5 s) | 39 s | vert |
| `Sanitize_WritesTheKeptAttributesInPlace` | vert avant aussi (fidélité, pas une preuve rouge) | vert |
| intégration `ABodyElementOfManyAttributes_IsServedInABoundedTime` 4720 (300 000 attributs, borne 10 s) | 26,2 s | vert |

La borne de 4720 était d'abord de 30 s. Le test passait alors sur le code d'avant (29 s) : elle a été ramenée à
10 s, et le test est devenu rouge.

Suites, sur `c70d188a` (build 0 erreur, 0 avertissement) :
- api-mail complète, toute verte : domaine 388, infrastructure 750, api 1 461, application 4 720, intégration 1 527
  (24 min 15 s) ;
- vert marqué (`green.py mark --by develop`).

Prévention : `conventions/csharp.md`, `garde-avant-analyse-suit-l-analyseur`, seconde récidive (Occurrences 3).
Une garde qui reproduit un analyseur est confrontée à lui par fuzzing avant le commit.

### Reprise 5 après /review

Décision humaine du 2026-12-16, option A avec deux exigences. api-mail `344627ca`. client-angular et client-mobile ne
changent pas. Serena : non utilisé dans la reprise (serveur en reconnexion au démarrage de la session). Les
appelants de `Sanitize` et `SanitizeMedicalDocument` sont inchangés (interface identique). Le relecteur les a
listés au passage 5. Repli `git grep`.

**Le budget de 2 s est la seule garantie, et il couvre tout.**
- **S1** : l'estimation de profondeur tourne sous le budget. Elle le consulte toutes les 256 balises, et un budget
  épuisé l'arrête : le contenu est alors rendu en texte. Le budget est créé avant l'estimation, dans les deux modes.
- **S2** : l'écriture des attributs d'un élément consulte le budget tous les 1 024 attributs. `WriteOpenTag` et
  `WriteElement` rendent faux quand il est épuisé.
- **B7** : la doc de `HtmlDepthEstimator` ne promet plus l'invariant « jamais plus bas que la pile réelle ».
  L'estimateur est décrit comme un raccourci qui écarte vite les formes évidentes. `conventions/csharp.md` suit.

**Défaut trouvé par la mesure du surcoût, corrigé dans la même reprise.** Le banc compare la sortie de develop et
celle de la task. Sur les six comptes rendus CDA du corpus, la sortie de la task était plus courte de 6,8 Ko : **la
feuille de style de la transformation CDA était rejetée**, et tout document perdait sa mise en forme.
- Cause (reprise 2) : une feuille qui portait une barre oblique inverse et le mot « url » était rejetée. Celle de la
  transformation porte `content: "\25B6"` et le mot « URLs » dans un commentaire.
- Cette règle laissait passer, à l'inverse, `u\72l(https://…)` et `@\69mport "https://…"`.
- Correctif : en mode document médical, une feuille ou une déclaration de style est lue échappements CSS décodés,
  en un passage (`WithoutCssEscapes`). On y cherche ensuite les vecteurs : `url(` hors `data:`, `@import`,
  `expression`…
- La sortie CDA est de nouveau identique octet pour octet à celle de develop.

**Budget proportionnel à la taille : essayé, puis retiré.** L'exigence 2 demande un mail pathologique servi en texte
au plus tôt. Un budget de 250 ms + 1 µs par caractère, sous le plafond de 2 s, a été essayé. Mesuré à froid, le
premier assainissement d'un processus coûte 300 à 700 ms (compilation à la volée d'AngleSharp). Un mail ordinaire
partait alors en texte : 4 premiers appels sur 6. Le budget reste donc fixe. Un mail pathologique est servi
en texte au plus tôt par l'estimation, qui écarte les formes évidentes en quelques millisecondes. Le plafond de
2 s couvre le reste.

**Exigence 1 — surcoût sur des mails courants** (banc dans le scratchpad, AngleSharp 1.8.5, les trois versions
dans le même processus, 300 tours entrelacés après 20 tours de chauffe, médiane et p90 en ms) :

| Mail | Mode | Taille | develop | `c70d188a` (reprise 4) | reprise 5 |
|---|---|---|---|---|---|
| mail simple (Gmail, citation) | corps | 575 | 0,40 / 0,54 | 0,40 / 0,55 | 0,40 / 0,55 |
| Outlook (Word, commentaires conditionnels, `o:p`) | corps | 5 299 | 0,99 / 2,17 | 1,30 / 2,41 | 1,27 / 2,40 |
| newsletter (tableaux imbriqués, styles en ligne, MSO) | corps | 49 594 | 3,12 / 4,44 | 3,60 / 6,61 | 3,58 / 6,37 |
| CDA cardiologie | document | 36 727 | 1,77 / 1,88 | 1,94 / 3,83 | 1,96 / 4,76 |
| CDA urgences | document | 30 547 | 1,51 / 1,54 | 1,61 / 1,65 | 1,63 / 1,67 |
| CDA biologie niveau 1 | document | 461 197 | 27,6 / 49,9 | 24,7 / 46,9 | 27,0 / 43,3 |
| CDA imagerie | document | 181 900 | 7,87 / 12,0 | 8,39 / 13,0 | 8,00 / 13,9 |
| CDA microbiologie | document | 30 540 | 1,72 / 1,86 | 1,90 / 2,01 | 1,92 / 2,03 |
| CDA HPV | document | 212 512 | 7,47 / 13,3 | 8,86 / 15,6 | 8,44 / 15,7 |

- Surcoût sur un mail courant : **+0,5 ms au plus** (newsletter). Sur un CDA, jusqu'à +13 %, soit +1 ms au plus.
  Imperceptible.
- Sortie identique à develop pour le mail simple, l'Outlook et les six CDA.
- Pour la newsletter, la sortie diffère de develop par la liste blanche CSS de la task (voulu, contenus
  distants). Elle est identique à celle de la reprise 4.

**Exigence 2 — temps jusqu'au texte sur des mails pathologiques** (même banc, un appel chaud) :

| Entrée | Mode | `c70d188a` | reprise 5 |
|---|---|---|---|
| `<div>` × 100 000 (écarté par l'estimation) | corps | 38 ms | 38 ms |
| `<span>` × 505 puis `</tr>` × 690 000 (3,4 Mo) | corps | 5,9 s | 2,0 s |
| `<optgroup>` × 400 000 (forme manquée par l'estimation) | corps | 2,1 s | 1,7 s |
| même forme que la deuxième ligne, 10 Mo | document | 11,1 s | 2,0 s |
| un élément de 1,2 million d'attributs | document | 3,1 s | 1,7 s (servi en HTML, sous le plafond) |

Aucune ouverture ne dépasse le plafond. Par la route, le corps de la deuxième ligne passe de 15,3 s à 2,8 s
(enrichissement et lecture).

Preuves rouges, sur le code d'avant (`c70d188a`) :

| Test | Avant | Après |
|---|---|---|
| `Sanitize_ABudgetSpentDuringTheEstimate_IsServedAsText` (600 fermantes, horloge pas à pas, deux modes) | servi en HTML | vert |
| `Sanitize_AnEstimateOfMillionsOfTags_StaysWithinTheBudget` (borne 3,5 s) | 14 s | vert |
| `Sanitize_ABudgetSpentWhileWritingTheAttributesOfOneElement_IsServedAsText` (3 000 attributs, horloge pas à pas, deux modes) | servi en HTML | vert |
| `SanitizeMedicalDocument_KeepsAStyleSheetWithAnEscapeAndTheWordUrl` | feuille rejetée | vert |
| `SanitizeMedicalDocument_ARemoteLoadSpelledWithEscapes_IsRemoved` (`u\72l(`, `@\69mport`, `\75rl(` en attribut) | 3 rouges : le tiers reste | vert |
| intégration `ACdaDocument_IsServedWithTheStyleSheetOfItsTransformation` 4721 (vrai CDA) | feuille absente | vert |
| intégration `ACdaNarrativeLoadingARemoteImageThroughAnEscape_IsReadWithoutIt` 4722 | le tiers reste | vert |
| intégration `ABodyOfMillionsOfTagsToEstimate_IsServedAsTextWithinTheBudget` 4723 (borne 8 s) | 15,3 s | vert, 2,8 s |

S2 n'est pas observable par la route : un élément aux millions d'attributs reste sous le plafond sur ce poste. Sa
preuve rouge est unitaire, avec une horloge pas à pas, dans les deux modes. Le chemin est le même code que celui du
corps, atteint par la route de 4720.

Suites :
- api-mail complète, toute verte : domaine 388, infrastructure 750, api 1 461, application 4 727, intégration 1 530
  (24 min 48 s). Build : 0 erreur, 0 avertissement.
- Après la suite, deux retouches de forme : une ligne vide retirée, une constante passée en `private`. Build vert,
  et 170 tests de l'assainisseur et de l'estimateur verts sur `344627ca`.
- Le vert n'est **pas marqué** : la suite complète a tourné sur le binaire d'avant ces deux retouches.

Prévention, dans `conventions/csharp.md` :
- `garde-avant-analyse-suit-l-analyseur`, décision du 2026-12-16 : une garde estimée est un raccourci, le budget
  couvre toutes les phases, et un budget ne se resserre pas sans mesurer le premier appel ;
- nouvelle entrée `filtre-css-lit-le-texte-decode` : décoder les échappements avant de chercher les vecteurs, et
  comparer la sortie d'un banc de mails courants avant et après.

### Reprise 6 après /review

Portée : B9 et S3 seulement (décision humaine du 2026-12-16). Commit api-mail `d1b7291d`.

- **B9** : `IsActiveCss` passe d'abord la feuille par `PreprocessedCss`, le prétraitement CSS du navigateur.
  `\r\n`, `\r` et `\f` deviennent `\n`, et NUL devient U+FFFD. Le décodage des échappements vient ensuite.
  `AppendEscape` ne consomme plus qu'un seul blanc CSS (espace, tabulation, `\n`) après les chiffres
  hexadécimaux. La feuille sans `\r`, `\f` ni NUL n'est pas recopiée.
- **S3** : la borne du test d'intégration 4723 passe de 8 s à 4 s. Mesuré : 2,8 s par la route.

Preuves rouges, sur `344627ca` (source remplacée le temps du test, puis restaurée) :

| Test | Avant | Après |
|---|---|---|
| unitaire `SanitizeMedicalDocument_ARemoteLoadSpelledWithEscapes_IsRemoved`, `\75&#13;&#10;rl(` | rouge (le tiers reste) | vert |
| unitaire, même théorie, `\000075&#13;&#10;rl(` | rouge | vert |
| unitaire, même théorie, `u\72&#13;l(` (`\r` seul, garde) | vert | vert |
| intégration `ACdaNarrativeLoadingARemoteImageThroughAnEscape_IsReadWithoutIt` 4724, `u\72&#13;&#10;l(` | rouge (le tiers reste) | vert |
| intégration, même théorie, 4722 (garde) | vert | vert |
| intégration 4723, borne 4 s | vert (S1 était déjà dans `344627ca`) | vert |

- Le cas `@\69` + `\r\n` + `mport` dans une feuille `<style>` ne peut pas s'écrire : l'analyseur HTML ramène
  déjà le CRLF littéral du texte brut à `\n`, avant l'assainisseur. Seules les références de caractère d'un
  attribut (`&#13;&#10;`) gardent le `\r`. C'est le vecteur de B9, et le vecteur que prouvent les tests.
- Serena : indisponible au démarrage de la session de reprise, repli `git grep`. Le seul appelant d'`AppendEscape`
  et de `WithoutCssEscapes` est `IsActiveCss`.

Suites, sur `d1b7291d` :
- build de la solution : 0 erreur, 0 avertissement ;
- assainisseur et estimateur : 173 tests verts ;
- api-mail complète, toute verte : domaine 388, infrastructure 750, api 1 461, application 4 730 (1 test propre à Windows
  sauté), intégration 1 531 (25 min 4 s). Poussé, vert marqué (`green.py mark --by develop`, `d1b7291d`).
- `contract_impact.py check` : 0, aucun impact pour les trois consommateurs.

Prévention, dans `conventions/csharp.md` : `filtre-css-lit-le-texte-decode` passe à 2 occurrences. Décoder comme le
navigateur commence par son prétraitement des fins de ligne, avant les échappements.

### Reprise 7 après /review — synchronisation (décision humaine du 2026-12-16)

Portée : la synchronisation, le renommage du scénario et les trois suggestions de test du passage 8. Rien d'autre.

- **Synchronisation** (fusion, jamais de rebase) :
  - api-mail : `origin/develop`, sans conflit (merge `b5621ea4`).
  - client-mobile : `origin/develop`, conflit dans `e2e/specs/functional.spec.ts`, résolu en gardant les deux tests
    (E2E-COMPOSE-007 de task-469 et le scénario PDF de cette task). Merge `090a3d0`.
  - client-angular : `origin/feature/nova-mss-weda-integration`, conflit d'imports dans
    `medical-document-modal.component.ts`, résolu en gardant `isHprimDocument` de task-534 et l'import `previewBlob`
    de cette task, à la place qu'il occupe sur la branche d'intégration. Merge `152d5e2c`. Le diff contre la branche
    d'intégration ne porte plus que l'aperçu par identifiant et le blob typé de task-470.
- **Renommage** : `E2E-ATTACH-002` devient `E2E-ATTACH-003` dans le catalogue, les seeds hostiles d'api-mail, les
  deux clients (`7abe9b9`, `8b7d894f`, `3e6dbf24`) et `conventions/e2e.md`. Les mentions de task-535 restent.
  `ScenarioCatalogTests` : 19 verts.
- **Suggestions de test** (`ffee334f`) :
  - `HtmlDepthEstimatorTests` : bornes exactes, forme par forme. L'estimation vaut la pile réelle plus les ouvrantes
    d'une région opaque, et deux tests exigent l'égalité. Les deux bornes sont prouvées par mutation de `TooDeep` :
    `> maxDepth + 1` (un cran de moins) donne 24 rouges sur `Exceeds_NeverStaysBelowTheDepthTheParserBuilds`, et
    `>= maxDepth` (un cran de plus) donne 24 rouges sur `Exceeds_CountsNothingBeyondTheStackAndTheOpaqueOpenings`.
    Source restaurée ensuite.
  - Le commentaire du cas `u\&#10;rl(` dit maintenant ce qui se passe : le rejet est plus large que le navigateur,
    voulu par prudence.
- **Suites**, sur le code fusionné :
  - api-mail : build 0 erreur, 0 avertissement. Domaine 388, infrastructure 757, api 1 453, application 4 848
    (1 test propre à Windows sauté), intégration 1 552 (25 min 58 s). Tout est vert, vert marqué (`ffee334f`).
  - client-mobile : `npm ci`, build, 2 447 tests verts, specs e2e compilées. Vert marqué (`7abe9b9`).
  - client-angular : `npm ci`, build, 12 tâches nx de test réussies, specs e2e compilées. Vert marqué (`8b7d894f`).
- `contract_impact.py check` : 0, aucun impact pour les trois consommateurs.
- Serena : non utilisé, la reprise ne modifie aucun appelant (résolution d'imports et de tests).

### Reprise 8 après /e2e — test E2E-ATTACH-003 sans fetch dans la page (décision humaine du 2026-12-16)

- **Constat** (`/e2e` après la reprise 7) : mobile rouge sur E2E-ATTACH-003, aux deux essais. L'erreur est
  `Failed to fetch` : la CSP de task-469 (`connect-src` sans `blob:`) refuse le `fetch` de l'URL `blob:` de l'aperçu
  que le test faisait dans la page.
- **Correctif** (client-mobile `30d4951`, `e2e/specs/functional.spec.ts` seulement) :
  - un script d'amorce Playwright (`page.addInitScript`, injecté hors de la CSP) enveloppe `URL.createObjectURL` et
    note, pour chaque blob, son type et ses cinq premiers octets (`Blob.slice().text()`, aucun accès réseau) ;
  - le test lit la note de l'URL du cadre affiché. Il garde ses deux vérifications : type `application/pdf` et début
    `%PDF-` ;
  - la CSP et le code de l'application sont inchangés.
- **Rouge** : le scénario d'avant le correctif, rouge sur le code fusionné (`/e2e`, deux essais).
- **Vert** : E2E-ATTACH-003 seul (`run.mjs --serve-only` + `playwright --grep @E2E-ATTACH-003`), vert deux fois.
- **Preuve par mutation** (montage `--serve-only`, `ng serve` recompile à chaque changement ; source restaurée après
  chaque mutation) :
  - M0 : `asPdf(blob)` → `blob` reste **vert**. Le serveur d'e2e sert déjà le PDF en `application/pdf`, donc le
    typage côté client n'est pas observable par ce parcours. Il reste prouvé par les tests de composant de la task.
  - M1 : blob retypé `application/octet-stream` → **rouge** sur « l'aperçu est typé application/pdf » (reçu
    `application/octet-stream`).
  - M2 : contenu `<html>` typé PDF → **rouge** sur « l'aperçu est le PDF du document » (reçu `<html`).
  - Après restauration : vert.
- **Suites** : client-mobile build OK, 2 447 tests SUCCESS, `tsc -p e2e` OK. Vert marqué (`30d4951`). api-mail et
  client-angular ne sont pas touchés.
- **Prévention** : `conventions/e2e.md` § `controle-sous-la-csp-de-l-application`, écrite à l'arrêt de `/e2e`. Le
  correctif suit sa consigne.
- **Contrôle du correctif** : seul ce test change. Le script d'amorce ne touche que sa page, et
  `URL.createObjectURL` garde son résultat. La vérification du script hostile (`__e2eHostileExecuted`) est inchangée.

### Reprise 9 après la recette — synchronisation (décision humaine du 2026-12-16)

- **S1, synchronisation** (merge, jamais rebase) :
  - api-mail `75bfde4f` : fusion d'`origin/develop` (task-535). Un seul conflit, textuel, dans `e2e/scenarios.yml`. Les
    deux entrées sont gardées, dans l'ordre des identifiants : `E2E-ATTACH-002` v1 (task-535), puis `E2E-ATTACH-003`
    v1 (task-470). La description du seed `cr-bio-hprim` est reprise telle que task-535 l'a mise à jour, la fusion
    étant sans conflit sur ce point.
  - client-mobile `49a4aa5` (parent `433a8b0`, la fusion de la validation finale) : fusion d'`origin/develop`, sans conflit.
  - client-angular `5049b1f0` : fusion d'`origin/feature/nova-mss-weda-integration`, sans conflit.
- **S2, interaction des deux tasks, sur le code fusionné** :
  - Lecture du code : sur les deux clients, la lecture HPRIM de task-535 lit les octets de la pièce
    (`blob.arrayBuffer()`) et les décode côté client. Elle ne dépend pas du type que le serveur déclare. La
    `Content-Security-Policy: sandbox` de task-470 ne vaut que pour un document rendu en cadre.
  - Suites complètes :
    - api-mail : build sans erreur ; domain 389, infrastructure 757, api 1 485, application 4 864 (1 ignoré),
      integration 1 572 (18 ignorés), tous verts ;
    - client-mobile : build OK, 2 477 tests ;
    - client-angular : build OK, tests nx verts.
  - Un test unitaire mobile a échoué une fois (`MailboxSwitcherComponent … la gestion reste atteignable hors ligne`,
    `TypeError` dans `IonModal.dismiss`, premier test joué), puis il est passé deux fois sur deux rejeux complets
    (2 477). Il vient de `develop` et task-470 n'y touche pas : flaky d'amorçage, non bloquant.
  - e2e, les deux clients sur un montage (`npm run e2e:headless:all`), périmètre
    `socle,E2E-ATTACH-002,E2E-ATTACH-003,E2E-DETAIL-007` : **vert, parité verte, aucun flaky**. La lecture HPRIM
    (`E2E-ATTACH-002`) passe sur les deux clients. La pièce HTML déguisée ne s'exécute pas (`E2E-ATTACH-003`). Le
    périmètre automatique de `/e2e` n'inclut plus `E2E-ATTACH-002`, désormais sur `develop` : ce passage en tient lieu.
  - Aucun correctif nécessaire. La liste blanche n'est pas rouverte.
- **Verts marqués** : api-mail `75bfde4f`, client-mobile `49a4aa53`, client-angular `5049b1f0`. Poussés.

## Sonar log

Serveur 26.12.0 (`sonar.token`). Deux analyses complètes, sur `d1b7291d` puis sur `626734d5` (build Release et cinq
suites avec couverture, toutes vertes).

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,7 %.
- Phase 1, issues corrigées : 2 code smells.
  - `CA1859` : `HtmlDepthEstimator.FindItem` prend un `HashSet<string>`.
  - `S6966` : `OutgoingMailService.ReadBoundedAsync` attend `WriteAsync`.
  - Commit `a1c5d282`.
- Phase 1, tests ajoutés (`626734d5`) : 58 cas.
  - `HtmlDepthEstimatorTests` : 24 formes de lecture, chacune contrôlée contre le vrai analyseur (jamais sous la
    profondeur qu'il construit, et pas de faux positif), plus 2 cas de région opaque.
  - `HtmlBodySanitizerAllowlistTests` : échappements non hexadécimaux, barre suivie d'une fin de ligne,
    échappements sans danger gardés, schéma d'URL invalide.
  - Couverture du nouveau code : de 92,1 % à 96,7 %.
- Phase 2 (dette héritée) : non jouée. Elle est optionnelle, et la reprise 6 est limitée par l'humain.
- Build / tests : ✓ verts. Vert marqué (`green.py mark --by sonar`, `626734d5`).
- Security hotspots du nouveau code : 0.

- **Après la reprise 8** : pas de nouvelle analyse. api-mail est inchangé depuis l'analyse après la reprise 7 (`ffee334f`, marqueur vert de `/sonar` confirmé par `green.py check`), et la reprise 8 ne touche que client-mobile. Les KPIs ci-dessous restent valables.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK (avant l'analyse de cette branche) ; ERROR à la 1re analyse (2 violations) | OK | → |
| New coverage | 92,1 % (1re analyse) | 96,7 % | +4,6 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,4 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | C / D / A | C / D / A | → |

- **Après la reprise 7** (code fusionné, `ffee334f`) : troisième analyse. Quality Gate OK, couverture du nouveau
  code 97,3 %, 0 issue nouvelle, 0 hotspot. Bugs 11, vulnérabilités 4, smells 9, couverture du projet 97,4 % :
  inchangés. Les cinq suites sont vertes. Aucune correction n'a été nécessaire.

- **Après la reprise 9** (code synchronisé avec task-535, `75bfde4f`) : quatrième analyse. Quality Gate OK,
  couverture du nouveau code 96,9 %, 0 issue nouvelle, 0 hotspot. Bugs 11, vulnérabilités 4, smells 9, couverture du
  projet 97,4 %, duplication 0,3 % : inchangés. Les cinq suites sont vertes. Aucune correction n'a été nécessaire.

Prévention, dans `conventions/csharp.md` :
- `CA1859` passe à 20 occurrences.
- `S6966` passe à 2 occurrences. C'est une récidive à l'identique de task-474 : une seconde lecture bornée a été
  écrite sur le même modèle.

## Lint log

### client-angular
- Base `origin/feature/nova-mss-weda-integration`, portée `tag:scope:mss`. 4 tâches nx, toutes réussies.
- Baseline : 0 erreur. Aucune itération, aucun commit.
- Après la reprise 7 (`8b7d894f`) : 0 erreur, 4 tâches nx réussies.
- Après la reprise 8 (`8b7d894f`, inchangé) : 0 erreur, 4 tâches nx réussies.
- Après la reprise 9 (`5049b1f0`, synchronisé) : 0 erreur (57 avertissements), 4 tâches nx réussies.

## Lint mobile log
- Après la reprise 7 (`7abe9b9`) : « All files pass linting ».
- Après la reprise 8 (`30d4951`) : « All files pass linting ». Le commit ne touche que `e2e/specs/`, hors du périmètre de `ng lint` ; `tsc -p e2e` OK.
- Après la reprise 9 (`49a4aa5`, synchronisé) : « All files pass linting ».
- `npm run lint` : « All files pass linting ». Baseline : 0 erreur, 0 avertissement. Aucune itération, aucun
  commit.

## E2E log

Passe après la reprise 9 (synchronisation avec task-535), sur le code approuvé au passage 13. Les deux voies partagent
un montage. Périmètre automatique : `socle,E2E-ATTACH-003,E2E-DETAIL-007`.

| Voie | Mode | Code | Dépôts |
|---|---|---|---|
| mobile | jouée (both) | 0 | api-mail `75bfde4f`, client-mobile `49a4aa53` |
| angular | jouée (both) | 0 | api-mail `75bfde4f`, client-angular `5049b1f0`, client-mobile-e2e `49a4aa53` |

Socle + 2 scénarios créés : E2E-ATTACH-003, E2E-DETAIL-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-007 | 1 | headless | Un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les images » | ✅ | ✅ |
| E2E-ATTACH-003 | 1 | headless | Le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- Flaky : aucun. Quarantaine : aucune. Divergence ouverte : aucune.
- Démontage vérifié : ports e2e libres, aucun conteneur e2e résiduel.

### Interaction avec task-535 (S2 de la reprise 9) — même code, périmètre élargi à `E2E-ATTACH-002`

`E2E-ATTACH-002` (lecture du HPRIM, task-535) est maintenant sur `develop`, donc hors du périmètre automatique. Il a été
joué avec le socle, `E2E-ATTACH-003` et `E2E-DETAIL-007`, sur les deux clients et sur un montage
(`npm run e2e:headless:all`, `E2E_SCOPE` explicite), puis passé à la porte :

Socle + 3 scénarios créés : E2E-ATTACH-002, E2E-ATTACH-003, E2E-DETAIL-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-007 | 1 | headless | Un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les images » | ✅ | ✅ |
| E2E-ATTACH-002 | 1 | headless | Lire le fichier HPRIM joint à un message | ✅ | ✅ |
| E2E-ATTACH-003 | 1 | headless | Le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passe précédente — avant la recette

Passe finale, sur le code synchronisé à la validation finale (fusion d'`origin/develop`, qui apporte task-471 sur
api-mail et client-mobile ; client-angular est inchangé). Les deux voies partagent un montage. Périmètre :
`socle,E2E-ATTACH-003,E2E-DETAIL-007`.

| Voie | Mode | Code | Dépôts |
|---|---|---|---|
| mobile | jouée (both) | 0 | api-mail `cef0cce2`, client-mobile `433a8b0b` |
| angular | jouée (both) | 0 | api-mail `cef0cce2`, client-angular `8b7d894f`, client-mobile-e2e `433a8b0b` |

Socle + 2 scénarios créés : E2E-ATTACH-003, E2E-DETAIL-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-007 | 1 | headless | Un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les images » | ✅ | ✅ |
| E2E-ATTACH-003 | 1 | headless | Le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- Flaky : aucun. Quarantaine : aucune. Divergence ouverte : aucune.
- Démontage vérifié : ports e2e libres, aucun conteneur e2e résiduel.

### Passe après la reprise 8, avant la synchronisation finale — verte

Passe après la reprise 8 (test E2E-ATTACH-003 du mobile adapté sans fetch dans la page), sur le code approuvé au passage 10. Les deux voies partagent un montage. Périmètre : `socle,E2E-ATTACH-003,E2E-DETAIL-007`.

| Voie | Mode | Code | Dépôts |
|---|---|---|---|
| mobile | jouée (both) | 0 | api-mail `ffee334f`, client-mobile `30d49510` |
| angular | jouée (both) | 0 | api-mail `ffee334f`, client-angular `8b7d894f`, client-mobile-e2e `30d49510` |

Socle + 2 scénarios créés : E2E-ATTACH-003, E2E-DETAIL-007

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « pièces jointes — le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas » (E2E-ATTACH-003)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-007 | 1 | headless | Un mail aux images distantes, même déguisées, ne charge rien avant « Afficher les images » | ✅ | ✅ |
| E2E-ATTACH-003 | 1 | headless | Le PDF d'un document médical s'affiche ; une pièce HTML déguisée ne s'exécute pas | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- Le flaky Angular vient du proxy du serveur de dev weda2 (port 4200) : `socket hang up` sur un appel de préparation, avant toute
  assertion, puis vert au second essai. Il est inscrit au registre des flaky de `conventions/e2e.md` (5ᵉ scénario touché par
  cette signature). Quarantaine : aucune. Divergence ouverte : aucune.
- Démontage vérifié : ports e2e libres, aucun conteneur e2e résiduel.

### Passe précédente (après la reprise 7) — rouge, levé par la reprise 8

Le mobile était rouge sur E2E-ATTACH-003 : la CSP de task-469 bloquait le `fetch` de l'URL `blob:` fait par le test.

- Échec identique aux deux essais : `page.evaluate: TypeError: Failed to fetch`, à `e2e/specs/functional.spec.ts:2491`. Le test relit,
  dans la page, l'URL `blob:` de l'aperçu PDF par `fetch` pour en contrôler le type et l'en-tête `%PDF-`.
- Avant la synchronisation, au passage précédent, ce même test était vert (`0b8f2139`).
- Cause : la synchronisation a apporté la Content-Security-Policy de task-469 (`src/index.html`, commit `4bd51b5`).
  Sa directive `connect-src` ne contient pas `blob:`, donc le navigateur refuse le `fetch` de l'URL `blob:`. Le cadre
  de l'aperçu reste autorisé (`frame-src 'self' blob: data:`), et l'écran a bien affiché le cadre PDF : l'assertion
  « le PDF du document s'affiche » est passée juste avant.
- Nature : **régression du test, née de la synchronisation**. C'est le moyen de contrôle du test que la CSP bloque, pas le parcours.
  Le client Angular, qui n'a pas cette CSP, est vert.
- Non corrigé : `/e2e` est en lecture seule, et la reprise 7 était limitée à la synchronisation (décision humaine du 2026-12-16).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relu à : api-mail `f6247cd8`, client-angular `b04a176d`, client-mobile `2e2b6a9`. Relecteur : sous-agent `reviewer`.
Serena : utilisé (6 recherches).

Consommateurs du contrat (`contract_impact.py check`, rc 0) :
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact

Scénarios e2e (règle 1c) : E2E-DETAIL-007 v1 et E2E-ATTACH-002 v1 sont au catalogue. Les deux clients les implémentent à la v1. Preuve rouge puis verte consignée.

Règle 1b, comportement → test → preuve rouge :
| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Pièce hors liste blanche servie en `octet-stream` | `AttachmentsAndRemoteContentEndToEndTests.AHtmlPartNamedLikeTheDocumentPdf…` | M1 |
| `sandbox` sur les téléchargements par nom et par identifiant | idem + `SecurityHeadersIntegrationTests.APolicySetByTheAction…` | M7 |
| `sandbox` sur l'archive ZIP | **aucun** | **manque (B2b)** |
| PDF désigné par son identifiant | `AHtmlPartNamedLikeTheDocumentPdf…` | 404 avant le correctif |
| Identifiant inconnu → 404 problem+json | `AnUnknownAttachmentIdentifier_Is404ProblemJson` | route absente avant |
| Trace au nom du délégataire (règle 14) | `ADelegateDownloadsThePdf_TheTraceNamesTheDelegate` | M8 |
| Taille déclarée ignorée | `SendPathsEndToEndTests.AForwardOfAPartDeclaringTwoGigabytes…` | M3 |
| Pièce au-delà du plafond → 400 | `AForwardOfAPartBeyondTheMaximumSize…` | M4 |
| Corps : chargements distants retirés | `ABodyCarryingRemoteLoadsAndAnIntentLink…` | M5 / M5b |
| Corps imbriqué → `<pre>` en temps borné | `ABodyNestedAHundredThousandTimes…` | M6. La borne se contourne : B1 |
| Mode document médical assaini | **aucun** | **manque (B2a)** |

#### À corriger par la reprise
- **B1 — `HtmlBodySanitizer.ExceedsDepth` se contourne : le déni de service reste ouvert.** Trois formes passent la borne de profondeur sans être comptées :
  - `<div/>` répété : HTML5 ignore la barre auto-fermante sur un élément non vide, donc l'élément s'ouvre quand même ;
  - `<div></x>` répété : une fermante orpheline décrémente la profondeur à tort ;
  - un `/>` placé dans un attribut.

  Avec 100 000 répétitions, `ParseDocument` paie le coût quadratique avant que le corps ne retombe en `<pre>`.

  Correctif :
  - compter toute ouvrante qui n'est pas un élément vide, barre auto-fermante comprise ;
  - ne décrémenter que sur une fermante qui correspond à un élément ouvert (pile de noms) ;
  - ignorer les `>` situés entre guillemets ;
  - ajouter les variantes `<div/>` et `<div></x>` au test d'intégration `ABodyNestedAHundredThousandTimes…`, vues rouges sur le code actuel.
- **B2a — Règle 1b : le mode document médical de l'assainisseur n'a pas de test d'intégration.** Ce mode retire `srcdoc`, les `url()` distants, les attributs d'URL et borne la profondeur. Il est atteint par l'enrichissement CDA, puis relu dans `GET …/emails/content/{uid}` (`MedicalDocuments[].BodyHtml`). Correctif : un test sur la vraie pile, avec un CDA dont la partie narrative porte ces vecteurs, qui relit `BodyHtml` sans eux. Preuve rouge par mutation.
- **B2b — Règle 1b : aucun test ne lit `Content-Security-Policy: sandbox` sur `GET …/attachments/download/zip`** (`MailController.cs:1025`). Correctif : une assertion sur la réponse ZIP, avec le vrai middleware des en-têtes. Preuve rouge par mutation.
- Défauts réels à corriger dans la même passe, suggestions du relecteur :
  - `image-set(` absent de `DangerousCssTokens` en mode document médical (`HtmlBodySanitizer.cs:306-309`) ;
  - mobile : `mailLinkTarget` laisse s'échapper l'exception de `decodeURIComponent` (`mailto:%E0`). La promesse est rejetée sans message au médecin ;
  - mobile : un lien `#ancre` interne affiche « Lien non suivi » ;
  - web et mobile : la regex `CSS_URL` ne reconnaît pas une URL entre guillemets qui contient `)` ou `'`. C'est une défense en profondeur : le serveur retire déjà tout `url(`.

#### Arbitrage humain
- Aucun bloquant. Un point est signalé, sans effet sur le verdict : `MaxBodyLength` vaut 4 Mi caractères, une valeur que le task file ne chiffre pas. Au-delà, le corps est rendu en `<pre>`. Recommandation de la forge : garder cette valeur, et la faire confirmer au merge.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relu à :
- api-mail : `667fd0d2` ;
- client-angular : `66520f77` ;
- client-mobile : `de69523`.

Relecteur : sous-agent `reviewer`. Serena : utilisé (2 recherches), complété par `git grep` côté clients.

Consommateurs du contrat (`contract_impact.py check`, rc 0) :
- api-mcp : aucun impact ;
- client-mobile : aucun impact ;
- client-angular : aucun impact.

Constats du passage 1 :
- B2a, B2b, `image-set` médical, `mailto:%E0`, l'ancre interne et `CSS_URL` entre guillemets sont corrigés.
- B1 revient.

Règle 1b : la table du passage 1 tient, avec deux compléments :
- ZIP → MZ ;
- mode médical → `ACdaNarrativeLoadingARemoteImage…` (code d'avant + MC).

Deux preuves manquent : les formes de B1 ci-dessous, et le mode médical en temps borné (B3).

#### À corriger par la reprise
- **B1 (récidive) — la borne de profondeur se contourne encore.** Les règles de saut de l'estimateur sautent plus de texte que l'analyseur HTML5.
  - Formes trouvées par le relecteur :
    - `<!-->` est un commentaire vide pour HTML5, alors que l'estimateur cherche `-->` plus loin ;
    - `<div a=x="` : dans une valeur sans guillemets, `"` est un caractère ordinaire ;
    - `<svg><title>` et `<svg><style>` ne sont pas du texte brut.
  - Avec 100 000 `<div>` derrière, l'analyse quadratique est payée : de 76 à 92 s par lecture.
  - Les formes de la même famille, trouvées en préparant la reprise, sont à traiter dans la même passe. Une fermante que l'analyseur ignore fait sous-estimer la profondeur :
    - `<div><object></div>` : `object` borne la portée ;
    - `<span><div></span>` : un élément spécial est au-dessus ;
    - `<b><div></b>` : l'algorithme d'adoption garde la `div`.
  - Correctif attendu : l'estimateur ne doit jamais sous-estimer, et un filet doit borner le coût quoi que l'estimateur manque.
  - Tests unitaires et d'intégration attendus sur chaque forme, vus rouges.
- **B3 — `HasRemoteCssUrl` est quadratique, et le mode médical n'a pas de borne de taille.** Pour chaque `url(`, la fonction copie toute la fin de la chaîne. Un style CDA de 1 Mo, fait de `url(data:x);` répétés, fait allouer environ 116 Go.
  - Correctif : lire sur un `ReadOnlySpan` et borner la taille en mode médical (repli `<pre>`).
  - Tests attendus, unitaire et d'intégration, bornés dans le temps et vus rouges.
- **B4 — la regex `CSS_URL` des deux clients rebrousse chemin de façon cubique.** `url(` suivi de n espaces sans `)` coûte 3,8 s pour 2 000 espaces et 24 s pour 4 000. Le serveur garde `url(` + espaces + `data:` en mode médical : l'onglet ou l'application se fige à l'ouverture du document.
  - Correctif : un balayage linéaire, sans exclure les espaces de la forme nue.
  - Specs bornées dans le temps, vues rouges sur les deux clients.
  - À traiter dans la même passe : une chaîne `url("https://…` non fermée en fin de déclaration.
- Défaut annexe : sur mobile, `href=" #x"`, avec une espace devant l'ancre, affiche « Lien non suivi ». C'est cosmétique.

#### Arbitrage humain
- Aucun nouveau point. Le passage 1 signalait déjà `MaxBodyLength` (4 Mi caractères), une valeur à confirmer au merge. La reprise l'étend au mode médical (B3), comme le recommande le relecteur.

### Passage 3 (revue anticipée, après la reprise 2) — CHANGES REQUESTED

Relu sur api-mail `9e5ca5d3`, client-angular `5ba6c316` et client-mobile `0b8f213`.
- Relecteur : sous-agent `reviewer`, avec un banc de mesure en lecture dans le scratchpad.
- Serena : utilisé (4 recherches).
- Consommateurs du contrat (`contract_impact.py check`, rc 0) : aucun impact sur api-mcp, client-mobile et client-angular.

Constats du passage 2 :
- **B1 est corrigé.** Aucune forme connue ne passe l'estimateur, et le filet borne l'analyse à 2 s.
- B3, B4 et le défaut annexe sont corrigés.

Règle 1b :
- La table du passage 2 tient. S'y ajoutent les commentaires CSS (503 avant), le grand style CDA (83 s avant) et huit formes d'imbrication.
- Le filet n'a pas de test d'intégration. C'est une limite consignée, jugée acceptable par le relecteur.
- Deux preuves manquent : B5 et B6, ci-dessous.

Tri de récidive : B5 et B6 sont nouveaux, ce ne sont pas des retours de B1.
- B1 portait sur une profondeur sous-estimée, et il est corrigé.
- B5 vient du coût de l'estimateur.
- B6 vient du parcours de l'arbre, présent depuis `f6247cd8`.
- B5 est né du correctif de B1. Il est noté comme tel, mais ce n'est pas le même défaut.

#### À corriger par la reprise
- **B5 — l'estimateur est quadratique.** `CommentEnd` relance `IndexOf("-->")` et `IndexOf("--!>")` jusqu'à la fin du texte à chaque commentaire.
  - Mesures : `<!---->` répété prend 11,4 s pour 560 Ko, et environ 10 min à 4 Mi caractères. La forme miroir `<!--x--!>` se comporte pareil.
  - Le coût est payé avant le filet, à l'ingestion et à chaque lecture.
  - Correction : mémoriser les prochaines positions des deux marques.
  - Tests : unitaire et d'intégration, bornés dans le temps et vus rouges.
- **B6 — le parcours de l'arbre est quadratique en nombre de frères, hors budget.**
  - `PushChildren` lit `parent.Children[index]`, qui coûte O(index) dans AngleSharp. 50 000 frères prennent 23,6 s, dont 0,7 s d'analyse.
  - `Unwrap` est quadratique lui aussi : 19 s pour 100 000 enfants, et le défaut existe déjà sur `develop`.
  - Scénario : un corps ou un narratif CDA de 4 Mo à plat se parcourt en plusieurs dizaines de minutes.
  - Correction : énumérer les enfants une seule fois, déballer en temps linéaire, et **étendre le filet de temps à tout l'assainissement** (estimation, analyse, parcours, déballage), pour que toute régression de cette famille reste bornée.
  - Tests : d'intégration, sur un corps de centaines de milliers d'éléments à plat, et sur le mode médical, vus rouges.
- Défauts réels à corriger dans la même passe :
  - **Faux positif** : `_formatting` n'est jamais vidé aux marqueurs HTML5 (fermeture de `td`, `th`, `caption`, `object`, `marquee`, `template`). Un tableau de 600 lignes avec un `<font color>` distinct non fermé est servi en `<pre>`, alors que sa profondeur réelle est 7. Ajouter cette forme au jeu « messagerie », avec son contrôle de vérité.
  - `TagName` ne s'arrête pas sur `<` dans une région opaque, et il alloue une sous-chaîne à chaque appel : le coût est linéaire mais amplifié jusqu'à 512 fois.

#### Arbitrage humain
- Aucun nouveau point. `MaxBodyLength` (4 Mi caractères) reste à confirmer au merge.

### Passage 4 (revue anticipée, après la reprise 3) — CHANGES REQUESTED, arrêt (règle 13)

Relecture faite sur api-mail `f7508d16`. client-angular `5ba6c316` et client-mobile `0b8f213` n'ont pas changé.
- Relecteur : sous-agent `reviewer`. Il a fait tourner l'ancien et le nouvel assainisseur côte à côte, sur un banc
  dans le scratchpad.
- Serena : utilisé (6 recherches de références).
- Consommateurs du contrat (`contract_impact.py check`, rc 0) : aucun impact sur api-mcp, client-mobile et
  client-angular.

Constats du passage 3 :
- **B5 est corrigé** : 4 Mo de commentaires sont lus en 159 ms.
- **`TagName` dans une région opaque est corrigé** : 4 Mo de contenu de `script` sont lus en 8 ms.
- **Le faux positif des marqueurs est corrigé**, mais la correction a produit B7.
- **B6 n'est corrigé qu'en partie** (voir B8).

La reprise n'a rien cassé côté sécurité ni fidélité :
- 45 vecteurs XSS ont été rejoués dans les deux modes, sans fuite ;
- sur 4 000 entrées aléatoires, la sortie est la même qu'avant, à un saut de ligne de tête de `listing` près
  (qui est désormais préservé).

#### Bloquants
- **B7 — retour de B1, sa troisième apparition.** `PopTo` vide la liste de mise en forme une fois par élément
  marqueur dépilé, alors que l'analyseur ne la vide qu'une fois par fermeture. Les marqueurs sont aussi posés dans
  un `svg`.
  - Exemple : une cellule fermée par-dessus un `object`, ou un `<td>` dans un `svg`, après 400 `<font>` distincts.
  - L'estimation passe alors sous la pile réelle. Profondeurs réelles mesurées : 546, 706, puis jusqu'à 24 007.
  - Le coût est désormais borné par le filet de 2 s, qui rend le contenu en `<pre>`. Mais l'invariant « jamais plus
    bas que la pile réelle » est violé.
  - Correctif identifié : vider au plus une fois par fermeture, et ne poser aucun marqueur dans un `svg` ou un
    `math`.
- **B8 — retour partiel de B6, sa première récidive.** `RemoveAttribute`, appelé pour chaque attribut, coûte O(n),
  hors budget, dans les deux modes.
  - Mesures : 500 000 attributs prennent 59,5 s pour le corps, et 42,7 s pour le mode médical, qui n'a pas de borne
    de taille.
  - Le défaut existe déjà sur `develop`.
  - Correctif identifié : écrire l'ouvrante à partir des seuls attributs gardés (le formateur le permet), ou
    plafonner le nombre d'attributs.

#### Arrêt de la chaîne
- Selon la règle 13, un constat déjà marqué « (récidive) » qui revient arrête la chaîne. B1 avait été marqué
  récidive au passage 2, et il revient ici sous la forme de B7.
- La question est posée dans `questions/task-470.md`.
- La task reste en `wip-`, avec 3 reprises.

#### Arbitrage humain
- Suite à donner à B7 et B8 : voir `questions/task-470.md`.
- `MaxBodyLength` (4 Mi caractères) reste à confirmer au merge.

#### Décision humaine du 2026-12-15 — option A
- L'humain autorise une **reprise 4**, qui corrige B7 et B8. Chaque correctif doit être vu rouge, puis la task
  repasse par `/review --code`.
- Si l'estimation repasse une quatrième fois sous la pile réelle, la chaîne s'arrête de nouveau.
- La réponse est consignée dans `questions/task-470.md` (« Résolu — A »).

#### À corriger par la reprise 4
- **B7** (retour de B1, autorisé par la décision humaine) : vider la liste de mise en forme au plus une fois par
  fermeture, et ne poser aucun marqueur dans un `svg` ou un `math`. Ajouter les deux formes du passage 4 au jeu
  `NestingForms` (avec leur contrôle de vérité), puis à la théorie d'intégration, toutes vues rouges sur `f7508d16`.
- **B8** (récidive de B6) : écrire l'ouvrante à partir des seuls attributs gardés, sans `RemoveAttribute`, dans les
  deux modes. Tests attendus :
  - un test unitaire de 500 000 attributs, dans les deux modes ;
  - un test d'intégration du corps.

  Chacun borné dans le temps et vu rouge.

### Passage 5 (revue anticipée, après la reprise 4) — CHANGES REQUESTED, arrêt (décision humaine du 2026-12-15)

Relecture faite sur api-mail `c70d188a` (diff de la reprise `f7508d16..c70d188a`). client-angular `5ba6c316` et
client-mobile `0b8f213` n'ont pas changé.
- Relecteur : sous-agent `reviewer`, avec son propre banc qui fait tourner l'ancien et le nouveau code côte à côte.
- Serena : utilisé (4 recherches de références). Aucun appelant ne change.
- Consommateurs du contrat (`contract_impact.py check`, rc 0) : aucun impact sur api-mcp, client-mobile et
  client-angular.

La reprise n'a rien cassé :
- sur 100 000 entrées aléatoires, la sortie est identique à l'ancien assainisseur, dans les deux modes ;
- aucune fuite XSS : valeurs échappées comme le fait AngleSharp, aucune décision qui dépendait d'une mutation ;
- le faux positif `<p title="<div>">` est levé.

Constats :
- **✅ B8 corrigé.** Écriture linéaire : 300 000 attributs en 0,78 s (corps) et 0,34 s (médical). La preuve rouge
  unitaire et la preuve rouge d'intégration (4720) sont consignées.
- **❌ B7 non corrigé, quatrième passage sous la pile réelle.** Le banc du relecteur utilise un vocabulaire plus
  large que celui de la forge. Sur 6 graines × 2 000 cas, il trouve 16 sous-estimations, toutes déjà présentes
  sur `f7508d16`. Recontrôlé par la forge : `<optgroup>` × 600 est estimé à 1 pour une profondeur réelle de 600.
  Causes :
  - `optgroup` dépilé hors d'un `select` ;
  - parties de tableau ignorées dans un `template` ;
  - `<form>` répété qui ferme le `p` (l'analyseur l'ignore) ;
  - points d'intégration SVG et MathML.

  Le filet de 2 s tient : `<optgroup>` × 400 000 est servi en 2,37 s. Mais l'invariant « jamais plus bas que la
  pile réelle » est faux.
- **⚠️ S1** : l'estimateur tourne hors du budget. Exemple : `<span>` × 505 puis `</tr>` × 690 000 prend 4,1 s,
  et 11 s pour 10 Mo en mode médical. Corrigeable : il suffit de le placer sous le même `Budget`.
- **⚠️ S2** : `WriteOpenTag` n'est pas soumis au budget pour un élément seul (1,2 million d'attributs en mode
  médical : 3,4 s). Le coût reste linéaire.

Règle 1b :
- B8 → `ABodyElementOfManyAttributes_IsServedInABoundedTime`, rouge à 26,2 s pour une borne de 10 s ;
- B7 → non observable par l'endpoint (même réponse grâce au budget), preuves unitaires avec contrôle de vérité.
  Argument jugé recevable par le relecteur.

#### Arrêt de la chaîne
- La décision humaine du 2026-12-15 dit : « si l'estimation repasse une quatrième fois sous la pile réelle, la
  chaîne s'arrête de nouveau ». C'est le cas.
- La question est posée dans `questions/task-470.md`.
- La task reste en `wip-`, avec 4 reprises.

#### Arbitrage humain
- Suite à donner à l'estimateur (voir `questions/task-470.md`) :
  - (a) abandonner l'invariant, et faire du budget la garantie, estimateur compris (S1, S2) ;
  - (b) une borne simple et sûre, avec ses faux positifs ;
  - (c) corriger ces familles et poursuivre.
- `MaxBodyLength` (4 Mi caractères) reste à confirmer au merge.


#### Décision humaine du 2026-12-16 — option A, avec deux exigences
- **Option A : le délai devient la seule garantie.**
  - L'estimateur passe sous le même délai que l'analyse et le parcours, puis l'écriture d'un élément aussi.
  - Il ne sert plus qu'à écarter vite les formes évidentes. Sa doc et la convention ne promettent plus
    l'invariant « jamais plus bas que la pile réelle ».
  - Reprise 5, la dernière.
- **Exigence 1 — mesure du surcoût.** Temps de `Sanitize` et de `SanitizeMedicalDocument`, mesuré avant la task
  (`develop`) et après, sur des mails courants : une newsletter, un mail Outlook à commentaires conditionnels, un
  mail simple, un compte rendu CDA. Les chiffres vont dans le `## Develop log`.
- **Exigence 2 — une réponse rapide pour l'utilisateur.**
  - Sur un mail courant, le surcoût est imperceptible.
  - Un mail pathologique est servi en texte au plus tôt : 2 s est un plafond, pas une cible.
  - Aucune ouverture ne dépasse ce plafond, quel que soit le HTML.

#### À corriger par la reprise 5
- **S1** : `ExceedsDepth` tourne hors du budget (4,1 s pour un corps, 11 s pour 10 Mo en mode médical). Il passe
  sous le même `Budget`. Preuve rouge : le délai total, et non plus le seul parcours, est borné.
- **S2** : `WriteOpenTag` n'est pas soumis au budget pour un élément seul (1,2 million d'attributs : 3,4 s).
  Preuve rouge.
- **B7** : l'invariant est retiré de la doc de `HtmlDepthEstimator` et de `conventions/csharp.md`.
- Exigences 1 et 2 de la décision du 2026-12-16.

### Passage 6 (revue anticipée, après la reprise 5) — CHANGES REQUESTED, arrêt (plafond de 5 reprises)

Relecture faite sur api-mail `344627ca` (diff de la reprise `c70d188a..344627ca`). client-angular `5ba6c316` et
client-mobile `0b8f213` n'ont pas changé.
- Relecteur : sous-agent `reviewer`, avec son propre banc et une vérification dans Chromium (Playwright).
- Serena : utilisé (9 recherches de références). Aucun appelant cassé.
- Consommateurs du contrat (`contract_impact.py check`, rc 0) : aucun impact sur api-mcp, client-mobile et
  client-angular.

Constats de la reprise 5 :
- **✅ S1** : l'estimation tourne sous le budget, dans les deux modes.
- **✅ S2** : l'écriture des attributs consulte le budget.
- **✅ B7** : l'invariant est retiré de la doc et de la convention.
- **✅ Exigence 1** : mesure du surcoût consignée. +0,5 à +1 ms sur un mail courant, sortie identique à develop.
- **✅ Exigence 2** : `<div>` × 100 000 est servi en texte en 38 ms. Six formes manquées par l'estimation ont été
  rejouées par le relecteur : toutes entre 1,15 et 2,2 s. Aucun trou hors budget n'a été trouvé.
- **✅ Feuille CDA** : gardée. Le test 4721 la lit sur un vrai CDA.

Constats nouveaux :
- **❌ B9 — un échappement CSS suivi d'un `\r\n` passe le filtre du mode document médical.**
  - Le navigateur ramène `\r\n` à `\n` avant de décoder, alors que `AppendEscape` ne consomme que le `\r`.
  - Le filtre lit donc `u\nrl(`, et le navigateur `url(`.
  - Exemple : `style="background:\75&#13;&#10;rl(https://tiers…)"` est gardé. Dans Chromium, l'image du tiers
    est chargée.
  - Ce défaut existait déjà avant la task, où tout échappement passait. Le correctif de la reprise 5 est
    incomplet.
  - Correctif identifié et court : appliquer le prétraitement CSS (`\r\n`, `\r`, `\f` → `\n`) avant le
    décodage, puis un test unitaire et une variante du test d'intégration 4722, vus rouges.
  - Corrigeable par la forge. C'est un nouveau constat, pas une récidive.
- **⚠️ S3** : le test 4723 borne la route à 8 s. Une borne de 4 s serait plus juste.
- **⚠️ S4** : vert non marqué. La validation finale rejouera la suite.

Règle 1b :

| Comportement | Test | Preuve |
|---|---|---|
| feuille CDA gardée | 4721 | rouge sur `c70d188a` |
| échappement `url(` retiré | 4722 | rouge sur `c70d188a` |
| S1 | 4723 | 15,3 s → 2,8 s |
| S2 | unitaire, horloge pas à pas | rouge |
| B9 | manquant | — |

#### Arrêt de la chaîne
- B9 est corrigeable, mais la task a déjà fait 5 reprises sur 5 (règle 13).
- La question est posée dans `questions/task-470.md`.
- La task reste en `wip-`.

#### Arbitrage humain
- Sixième reprise pour B9, ou correctif humain : voir `questions/task-470.md`.
- `MaxBodyLength` (4 Mi caractères) reste à confirmer au merge.
- Le mode document médical n'a pas de borne de taille. 45 Mo prennent 2,2 s à l'enrichissement, sous le plafond.


#### Décision humaine du 2026-12-16 — sixième reprise, limitée à B9
- L'humain autorise une **sixième reprise, au-delà du plafond de 5** (règle 13), **limitée à B9**.
- Rien d'autre n'entre dans cette reprise. La task repasse ensuite en revue, et la chaîne va au bout : Sonar, lint,
  e2e, PR.

#### À corriger par la reprise 6
- **B9** : appliquer le prétraitement CSS du navigateur avant le décodage des échappements (`\r\n`, `\r` et `\f`
  deviennent `\n`), puis ne consommer qu'un blanc CSS après un échappement hexadécimal. Preuves attendues, vues
  rouges sur `344627ca` :
  - un test unitaire, avec `\75&#13;&#10;rl(` dans un attribut et `@\69` + `\r\n` + `mport` dans une feuille ;
  - une variante du test d'intégration 4722.
- **S3** : resserrer la borne du test 4723 (8 s).

### Passage 7 (revue anticipée, après la reprise 6) — APPROVED

Relecteur : `reviewer`, relecture limitée à la portée fixée par l'humain (B9, S3), sur le diff `344627ca..d1b7291d`.

**Approved at** : api-mail `d1b7291d`, client-angular `5ba6c316`, client-mobile `0b8f213`.

- **Ce que la reprise a pu casser : rien.** `PreprocessedCss`, `WithoutCssEscapes`, `HasDangerousCss` et
  `HasRemoteCssUrl` n'ont qu'un appelant, `IsActiveCss`. Celui-ci n'est appelé qu'en mode document médical (élément
  `<style>` et attribut `style`). Le mode courrier n'est pas concerné. Le prétraitement ne réécrit pas le CSS rendu :
  il ne fait qu'ajouter des détections. La feuille de la transformation CDA reste gardée (test 4721). Le coût est
  nul quand il n'y a ni `\r`, ni `\f`, ni NUL.
- **B9 : corrigé.** Le prétraitement passe avant le décodage, et un seul blanc CSS est consommé après un échappement.
- **S3 : fait.** La borne est de 4 s.
- **Règle 1b, B9** :

  | Comportement | Test | Preuve rouge |
  |---|---|---|
  | Un échappement suivi de CRLF ne fait plus passer un chargement distant | intégration `ACdaNarrativeLoadingARemoteImageThroughAnEscape_IsReadWithoutIt`, cas 4724 | rouge sur `344627ca` |
  | Les branches de l'échappement (`\75` + CRLF, `\000075` + CRLF, `\r` seul) | unitaire `SanitizeMedicalDocument_ARemoteLoadSpelledWithEscapes_IsRemoved` | rouge, rouge, garde verte |

- **Consommateurs** (`contract_impact.py check`, 0) : api-mcp aucun impact ; client-mobile aucun impact ;
  client-angular aucun impact.
- ⚠️ **Suggestion, non bloquante** : le cas `@\69` + CRLF + `mport` dans un `<style>` n'a pas de test. Le relecteur
  partage l'explication du Develop log : l'analyseur HTML normalise ce CRLF avant l'assainisseur, donc ce cas
  n'atteint jamais le filtre.
- **Récidive** : aucune. **Arbitrages humains** : aucun nouveau. Ceux du passage 6 (`MaxBodyLength`, absence de
  borne de taille en mode document médical) restent à trancher au merge.
- Serena : utilisé par le relecteur (6 recherches).

### Passage 8 (validation finale) — revue APPROVED, synchronisation en conflit, arrêt (étape 8)

- **Build + tests** : les verts déjà marqués sont réutilisés, sans nouvelle passe. api-mail `626734d5` (vert de /sonar),
  client-angular `5ba6c316` et client-mobile `0b8f2139` (verts de /develop).
- **DoD** : vérifiée. Scénarios `E2E-DETAIL-007` v1 et `E2E-ATTACH-002` v1 au catalogue et dans les deux clients.
  Entrées présentes dans `conventions/` (liste blanche, taille déclarée, `new URL()`, blob typé). `## E2E log` vert.
  Sonar : Quality Gate OK. La ligne « client-angular : code-only, aucun commit » est périmée depuis la règle du
  2026-12-10 (note de `## Branches`).
- **Revue du diff postérieur à l'approbation** (`d1b7291d..626734d5`, commits de /sonar) : **APPROVED**, aucun
  bloquant. Relecteur : `reviewer`. Serena : utilisé (2 recherches).
  - ⚠️ `HtmlBodySanitizerAllowlistTests` (cas `u\&#10;rl(`) : le commentaire attribue au navigateur une lecture
    `url(` qu'il ne fait pas. Le rejet est plus large que le navigateur, voulu par prudence : c'est ce qu'il faut
    écrire.
  - ⚠️ `HtmlDepthEstimatorTests.Exceeds_NeverStaysBelowTheDepthTheParserBuilds` : la borne `D−4` tolère une
    estimation trop basse d'un cran, et elle est triviale pour les formes de profondeur 3. Il faut exiger `D−3`,
    ou renommer le test.
  - ⚠️ `HtmlDepthEstimatorTests` : la borne `ShortMarkupBound = 32` est triviale pour ces formes courtes. Il faut une
    borne serrée par forme.
- **Consommateurs** : aucun impact (contrat inchangé depuis le passage 7).
- **Étape 8, synchronisation : CONFLITS, arrêt** (règle du playbook : « Conflicts → stop and report »). Les fusions
  ont été annulées et les arbres sont propres. Aucune PR n'est ouverte.
  - client-mobile : `git merge origin/develop`, conflit dans `e2e/specs/functional.spec.ts`. Les tasks fusionnées
    depuis sont task-534, task-532, task-469 et task-468.
  - client-angular : `git merge origin/feature/nova-mss-weda-integration`, conflit dans
    `front/libs/mss/src/features/patient/components/medical-document-modal/medical-document-modal.component.ts`.
    L'aperçu HPRIM de task-534 (`previewBlob`, `isHprimDocument`) rencontre l'aperçu typé de cette task.
  - api-mail : fusion sans conflit (`git merge-tree`).
- **Collision d'identifiant e2e** : `E2E-ATTACH-002` v1 est pris par task-470 depuis le 2026-12-15 (forge-3). task-535
  (forge-2, PR api-mail #410 ouverte) l'a repris le 2026-12-16, pour un autre scénario (fichier HPRIM joint). La
  seconde PR mergée aura deux scénarios sous le même identifiant. Prévention :
  `conventions/e2e.md` § `identifiant-de-scenario-entre-couloirs`.

#### Décision humaine du 2026-12-16 — reprise limitée à la synchronisation
- L'humain choisit l'option A de `questions/task-470.md`. C'est une septième reprise, limitée à la synchronisation.
  - Fusion d'`origin/develop` (api-mail, client-mobile) et d'`origin/feature/nova-mss-weda-integration`
    (client-angular). Les deux conflits sont résolus en gardant l'aperçu HPRIM de task-534 et le blob typé de
    task-470.
  - Le scénario de task-470 est renommé `E2E-ATTACH-003` (catalogue, deux clients, `conventions/e2e.md`). task-535
    garde `E2E-ATTACH-002`.
  - Les trois suggestions de test de la revue finale (passage 8) sont appliquées.
  - Puis : suites, `/review --code`, `/e2e`, validation finale et PR. Rien d'autre n'entre dans cette reprise.

#### À corriger par la reprise 7
- **Sync** : fusionner les branches d'intégration et résoudre les conflits de `client-mobile/e2e/specs/functional.spec.ts`
  et de `medical-document-modal.component.ts`.
- **Identifiant** : renommer le scénario de task-470, d'`E2E-ATTACH-002` en `E2E-ATTACH-003`.
- **Tests** (suggestions du passage 8) :
  - corriger le commentaire du cas `u\&#10;rl(` : un rejet par prudence ;
  - borne `D−3` dans `Exceeds_NeverStaysBelowTheDepthTheParserBuilds` ;
  - borne serrée par forme au lieu de `ShortMarkupBound = 32`.

### Passage 9 (revue anticipée, après la reprise 7) — APPROVED

Relecteur : `reviewer`. Il a relu les diffs de la reprise (fusions, renommage, tests), puis le résultat des fusions
contre les branches d'intégration.

**Approved at** : api-mail `ffee334f`, client-angular `8b7d894f`, client-mobile `7abe9b9d`.

- **Résolutions de conflit** : les deux comportements sont gardés, sans perte ni doublon. Côté Angular, l'aperçu
  HPRIM de task-534 et l'aperçu du PDF par identifiant, typé, de task-470. Côté mobile, les trois scénarios sont
  présents.
- **Fusions sans conflit** (api-mail, `mail-body`, `e2e-backend.ts`) : aucun comportement de task-470 n'est cassé.
- **Renommage `E2E-ATTACH-003`** : complet. Les mentions de task-535 sont intactes, et aucune autre branche ne prend
  l'identifiant.
- **Suggestions du passage 8** : traitées, avec une borne exacte prouvée par mutation et un commentaire corrigé.
- **Consommateurs** (`contract_impact.py check`, 0) : aucun impact pour api-mcp, client-mobile et client-angular.
- ⚠️ Suggestion : la liste `VoidElements` du test ne reprend pas tous les `VoidTags` de l'estimateur (`param`,
  `keygen`, `frame`…). Sans effet sur les formes actuelles.
- **Arbitrage humain, élargi par la fusion** : avec task-469, l'assainisseur de task-470 s'applique aussi, à
  l'écriture, aux brouillons, aux modèles et aux signatures.
  - L'arbitrage `MaxBodyLength` (passage 6) couvre donc aussi le contenu rédigé : un brouillon de plus de 4 Mi
    caractères, ou au-delà du budget, serait enregistré en texte.
  - La liste blanche retire d'une signature ou d'un modèle un lien `tel:`, une URL relative ou un `background`.
  - À trancher au merge, recopié dans la PR.
- **Récidive** : aucune.
- Serena : utilisé par le relecteur (1 recherche), complété par `git grep`.

#### Décision humaine du 2026-12-16 — test E2E-ATTACH-003 adapté, CSP inchangée
- `/e2e` après la reprise 7 était rouge sur le mobile (E2E-ATTACH-003). La CSP de task-469, apportée par la fusion,
  bloque le `fetch` de l'URL `blob:` que le test faisait dans la page.
- L'humain choisit l'option A de `questions/task-470.md`. C'est une huitième reprise, limitée au test E2E-ATTACH-003
  du client mobile.
  - Le test relit l'aperçu PDF côté Playwright, sans `fetch` dans la page.
  - Il garde ses deux vérifications : le type `application/pdf` et le début `%PDF-`.
  - La CSP de task-469 reste inchangée.
- Ensuite, dans l'ordre : E2E-ATTACH-003 rejoué seul, `/e2e` sur les deux clients, puis la validation finale et les
  PR. Rien d'autre n'entre dans cette reprise.

#### À corriger par la reprise 8
- **Test** : `Client/Mobile/e2e/specs/functional.spec.ts`, scénario E2E-ATTACH-003. Contrôler l'aperçu hors de la page
  (`conventions/e2e.md` § `controle-sous-la-csp-de-l-application`).

### Passage 10 (revue anticipée, après la reprise 8) — APPROVED

Relecteur : `reviewer`. Il a relu le diff de la reprise (`7abe9b9..30d4951`, `e2e/specs/functional.spec.ts` seulement),
d'abord comme un correctif.

**Approved at** : api-mail `ffee334f` (inchangé), client-angular `8b7d894f` (inchangé), client-mobile `30d4951`.

- **Ce que le correctif pourrait casser** : rien.
  - Le script d'amorce est posé sur la page de ce test seulement, avant sa navigation complète.
  - Les autres usages de `URL.createObjectURL` dans l'application gardent leur résultat.
  - La vérification du script hostile ne change pas.
  - Une URL révoquée n'a pas d'effet sur la note, qui garde le blob lui-même.
- **Le test lit le blob affiché** : sa note est cherchée par le `src` du cadre. Une note absente donne un rouge explicite.
- **Règle 1b** : E2E-ATTACH-003 (mobile). La forme d'avant était rouge sur le code fusionné. Les mutations M1 (type)
  et M2 (contenu) sont rouges, puis le test est vert après restauration.
- **`contract_impact.py check`** : 0 (api-mcp, client-mobile, client-angular : aucun impact).
- ⚠️ **Suggestion, non bloquante** : la vérification du type `application/pdf` ne voit pas le retrait d'`asPdf()`,
  parce que le serveur d'e2e sert déjà le PDF typé (M0, au Develop log). Le typage côté client reste prouvé par les
  tests de composant. La décision humaine garde cette vérification.
- **Bloquants** : aucun. **Arbitrages** : aucun nouveau. **Récidive** : aucune.
- Serena : non applicable (client-mobile), git grep.

### Passage 11 (validation finale, après la reprise 8) — APPROVED, PR ouvertes

- **Build + tests** :
  - Avant la synchronisation, les verts marqués sont réutilisés : api-mail `ffee334f` (/sonar), client-mobile
    `30d4951` (/develop), client-angular `8b7d894f` (/develop).
  - Après la synchronisation, tout est rejoué. api-mail : build sans erreur, 389 + 757 + 1 485 + 4 864 + 1 572 verts
    (19 ignorés). client-mobile : build OK, 2 467 verts. Les verts sont marqués par review.
  - La suite d'intégration d'api-mail a pris 25 min 41 s, contre ~7 min auparavant. À surveiller.
- **DoD** : vérifiée au passage 8. Le code n'a pas changé depuis, sauf le test E2E-ATTACH-003 et la synchronisation.
  Scénarios `E2E-DETAIL-007` v1 et `E2E-ATTACH-003` v1 : présents au diff du catalogue et dans les deux clients.
- **Règle 1b** : table du passage 6, inchangée, plus E2E-ATTACH-003 (mobile) au passage 10.
- **E2E** : vert sur le code synchronisé (socle + 2 scénarios, deux clients, parité verte, aucun flaky).
- **Consommateurs** : `contract_impact.py check` = 0, aucun impact.
- **Revue du diff postérieur à l'approbation** : aucun commit de code depuis le passage 10, hors les fusions de
  synchronisation.
- **Synchronisation (étape 8)** : sans conflit.
  - api-mail et client-mobile : `origin/develop`, qui apporte task-471.
  - client-angular : déjà à jour avec `origin/feature/nova-mss-weda-integration`.
- **Anomalie d'outil** : `Tools/azdo/pr.sh create` a été refusé (400, description de plus de 4 000 caractères).
  `pr.py` tronque à 4 000 caractères Python, mais Azure DevOps compte en unités UTF-16 : un emoji hors BMP fait
  dépasser d'une unité. Contournement : un corps TFS sans caractère hors BMP. L'outil n'est pas modifié ; le
  correctif revient à l'humain (règle d'or 7).

### Passage 12 (synchronisation avec develop, constatée par la recette du 2026-12-16) — CHANGES REQUESTED

`/recette task-470` a refusé le montage (code 4) : la branche api-mail ne fusionne pas avec `origin/develop`, qui a
reçu task-535 (`e2fad5d2`, PR #410) après la validation finale. Constat par `git merge-tree`, sans rien modifier :
un seul conflit, textuel, dans `e2e/scenarios.yml`. Les deux tasks ajoutent une entrée au même endroit du catalogue :
`E2E-ATTACH-002` (task-535, lire le fichier HPRIM joint) et `E2E-ATTACH-003` (task-470). Les identifiants ne se
télescopent pas. client-mobile (`7a61e395` sur `develop`) et client-angular (`ef8de3a6` sur
`feature/nova-mss-weda-integration`) fusionnent sans conflit, mais sont eux aussi en retard. La recette n'a pas eu
lieu. **Décision humaine du 2026-12-16** : préparer une reprise de synchronisation, la neuvième, au-delà du plafond de
5 (règle 13).

#### À corriger par la reprise

- **S1 — synchroniser les trois dépôts** (merge, jamais rebase : règle 4). Fusionner `origin/develop` dans api-mail et
  client-mobile, et `origin/feature/nova-mss-weda-integration` dans client-angular (jamais `next` ni `master`).
  Dans `e2e/scenarios.yml`, **garder les deux entrées** : `E2E-ATTACH-002` v1 (task-535) et `E2E-ATTACH-003` v1
  (task-470). Garder aussi la description du seed `cr-bio-hprim` mise à jour par task-535 (`resultat.hpm` en
  `application/octet-stream`, windows-1252).
- **S2 — vérifier l'interaction des deux tasks**, sur le code fusionné. task-470 sert tout type hors de sa liste blanche
  en `application/octet-stream` avec `Content-Security-Policy: sandbox`, et force le type des aperçus côté clients.
  task-535 affiche à l'écran le texte d'un `.hpm` déclaré `application/octet-stream`. Il faut vérifier que la lecture
  du fichier HPRIM marche toujours sur les deux clients, et que la pièce HTML déguisée ne s'exécute toujours pas.
  Preuves attendues :
  - la suite complète `HealthPlatform.Api.Mail.sln`, les suites mobile et weda2 ;
  - `/e2e` : le socle, plus `E2E-ATTACH-002`, `E2E-ATTACH-003` et `E2E-DETAIL-007`, sur les deux clients.

  Si la lecture HPRIM rougit, la cause est dans le code fusionné de task-470 : la corriger, test vu rouge, sans
  rouvrir la liste blanche à `text/html`.

#### Arbitrage humain

- Aucun nouveau.

## PRs
- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/413 — label `awaiting-human-merge`
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/157 — label `awaiting-human-merge`
- `client-angular` (TFS, cible `feature/nova-mss-weda-integration`) : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12564 — label `awaiting-human-merge`
- Ordre de merge : api-mail d'abord, puis les deux clients (règle 11).

### Passage 13 (revue anticipée, après la reprise 9) — APPROVED

Relecteur : `reviewer`. Il a d'abord relu les trois fusions de la reprise comme un correctif.

**Approved at** : api-mail `75bfde4f`, client-mobile `49a4aa53`, client-angular `5049b1f0`.

- **S1, catalogue** : les deux entrées sont entières.
  - `E2E-ATTACH-002` v1 (task-535) et `E2E-ATTACH-003` v1 (task-470) apparaissent chacune une fois, sans champ perdu.
  - La description du seed `cr-bio-hprim` est celle de task-535.
  - Côté api-mail, la fusion n'apporte que le catalogue et le seed e2e. task-535 ne touche pas `src/`.
- **S2, interaction** : aucune régression.
  - Les deux clients lisent le HPRIM à partir des octets téléchargés. Le type servi et la CSP `sandbox` de task-470
    n'agissent pas sur ce chemin.
  - La voie ouverte par task-535 (`.hpm` choisi sur le nom de fichier) aboutit toujours à du texte inerte :
    interpolation dans un `<pre>` sur mobile, `<iframe sandbox="">` en `text/plain` sur Angular.
  - Le forçage `asPdf` et `previewBlob` de task-470 sont intacts. Aucun doublon de scénario dans les specs.
- **Règle 1b** : aucun comportement d'endpoint nouveau. Côté clients, E2E-ATTACH-002 et E2E-ATTACH-003 sont rejoués
  verts sur les deux clients (Develop log, reprise 9).
- **`contract_impact.py check`** : 0. Aucun impact pour api-mcp, client-mobile et client-angular, seulement des
  avertissements de lecture tolérante.
- ⚠️ **Constat sur le journal, corrigé** : la fusion mobile a pour parent `433a8b0`, la fusion de la validation finale,
  et non `30d4951`.
- **Bloquants** : aucun. **Arbitrages** : aucun nouveau. **Récidive** : aucune.
- Serena : non utilisé (fusion de 2 fichiers côté api-mail, chemins des clients lus directement), repli git grep.

### Passage 14 (validation finale, après la reprise 9) — APPROVED, PR mises à jour

- **Build + tests** : les verts marqués sont réutilisés (`green.py check`, code identique) :
  - api-mail `75bfde4f`, vert de /sonar : cinq suites ;
  - client-mobile `49a4aa53`, vert de /develop : 2 477 tests ;
  - client-angular `5049b1f0`, vert de /develop.
- **DoD** : inchangée depuis le passage 8. `E2E-DETAIL-007` v1 et `E2E-ATTACH-003` v1 sont au diff du catalogue et dans
  les deux clients. La validation finale vérifie le `## E2E log` : il est vert.
- **Règle 1b** : la table du passage 6 est inchangée. La reprise 9 n'ajoute aucun comportement d'endpoint.
- **E2E** : vert, avec le socle, E2E-ATTACH-003 et E2E-DETAIL-007 sur les deux clients. L'interaction avec task-535 est
  prouvée, E2E-ATTACH-002 compris.
- **Consommateurs** : `contract_impact.py check` = 0.
- **Revue du diff postérieur à l'approbation** : aucun commit depuis le passage 13.
- **Synchronisation (étape 8)** : rien à fusionner. Les trois branches sont à jour avec `origin/develop` et
  `origin/feature/nova-mss-weda-integration`.
- **PR** : déjà ouvertes, leurs corps sont mis à jour avec la mention « Reprise après la recette humaine du
  2026-12-16 ». api-mail #413 et client-mobile #157 sont `MERGEABLE`, et client-angular !12564 est mise à jour
  (`pr.sh` idempotent). Toutes portent le label `awaiting-human-merge`.

## Merged

- **Date** : 2026-12-18, `/merge task-470 --i-tested` (humain, poste), après la recette ok du 2026-12-17
- **api-mail** : PR #413 squash → `b093d4f9` ; CI `develop` verte
  (https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50388053653)
- **client-mobile** : PR #157 squash → `6bae283b` ; CI `develop` verte
  (https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/50388106382)
- **client-angular** : PR !12564 completed (squash) dans `feature/nova-mss-weda-integration` → `53d8f055`
- **Branches** : `fix/hpf-task-470-pieces-jointes-et-contenus-distants` supprimée sur les trois remotes (pas de ref
  locale sur le poste : task faite sur forge-3) ; labels `awaiting-human-merge` retirés des PR GitHub (Azure : sans
  outil de retrait)
- **Gardes** : nuit e2e du 2026-12-18 verte (rejouée sur forge-3 après son interruption du matin) ; PR MERGEABLE /
  CLEAN, aucune revue en attente ; retard des branches = commits déjà fusionnés par la recette, plus `e5cd65be`
  (task-541, harnais e2e seul, joué vert par la nuit)
