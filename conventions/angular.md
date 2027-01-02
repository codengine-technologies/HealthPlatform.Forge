# conventions/angular.md — Conventions de code Angular apprises par la forge

> **Portée** : `client-angular` (Client/Angular/front) et `client-mobile`
> (Client/Mobile) — tout code TypeScript/Angular écrit par la forge.
> **Lu par** : `/develop` (avant d'écrire du code Angular/Ionic).
> **Alimenté par** : `/lint-angular` et `/lint-mobile` (voir protocole).
> **Jamais édité à la main** sauf pour retirer une convention devenue fausse.

## Protocole d'alimentation (agents lint)

À la fin d'un run (Mode A ou B), pour **chaque règle ESLint corrigée
manuellement** (itérations 2..5 — les fixes de l'auto-fixer `--fix` ne
comptent pas : ils sont gratuits) sur du code écrit par `/develop` :

1. Si une entrée existe pour cette règle → incrémenter **Occurrences**,
   ajouter la task à **Origine**.
2. Sinon → créer l'entrée avec le format ci-dessous, `Occurrences : 1`.
3. Une entrée existe dès la **première** correction manuelle : la
   prévention est immédiate, pas de seuil.

`/develop` lit ce fichier avant d'écrire du code Angular : chaque
« Consigne » est un pattern à appliquer d'emblée — une récidive signalée
par lint sur du code frais est un échec de lecture de ce fichier.

## Format d'entrée

```markdown
### {règle-eslint-ou-slug} — {titre court}
- **Règle** : {id ESLint exact, ou "convention projet"}
- **Repos** : {client-mobile | client-angular | les deux}
- **Consigne** : {ce que /develop doit faire d'emblée}
- **Origine** : task-NNN (/lint-mobile ou /lint-angular, N erreurs corrigées)
- **Occurrences** : {n}
```

---

## Conventions actives

### citation-serveur-vide — Ne jamais bâtir une citation sur un texte serveur vide
- **Règle** : convention projet
- **Repos** : les deux
- **Consigne** : quand le serveur rend un texte à citer (ou tout contenu dérivé d'une analyse asynchrone du corps), traiter un texte vide comme « pas encore prêt » et revenir au repli local (le message ouvert), jamais afficher un bloc réduit à son en-tête. Le repli garde ce que le serveur a rendu d'utile (les participants du fil). Un test unitaire couvre la réponse vide. Ce repli n'est qu'un filet : un texte vide est un défaut du serveur, corrigé à la source (`conventions/csharp.md`, « un message analysé ailleurs n'est pas encore en base »).
- **Origine** : task-488 (reprise 2, rejeu e2e : E2E-QUOTE-001 Angular rouge 2 fois sur 4, citation « Le … a écrit : » sans texte)
- **Occurrences** : 1

### prefer-control-flow — Control flow natif `@if` / `@for` / `@switch`
- **Règle** : `@angular-eslint/template/prefer-control-flow`
- **Repos** : les deux
- **Consigne** : ne jamais écrire `*ngIf` / `*ngFor` / `*ngSwitch` dans un
  template neuf — utiliser directement `@if (...) { }`,
  `@for (x of xs; track x.key) { } @empty { }`, `@switch`. La règle n'a pas
  d'auto-fixer : chaque oubli coûte une itération manuelle de lint. Bonus :
  le control flow natif ne requiert pas `CommonModule` dans les specs.
- **Origine** : task-140 (/lint-mobile, 5 erreurs corrigées manuellement)
- **Occurrences** : 1

### component-selector — Préfixes de sélecteur `app` / `mss`
- **Règle** : `@angular-eslint/component-selector`
- **Repos** : les deux
- **Consigne** : sélecteurs de composants préfixés `mss-` (composants
  miroir MSS) ou `app-` (pages/coquille). Tout autre préfixe est rejeté
  par la config ESLint (alignée sur client-angular).
- **Origine** : task-095 (/lint-mobile, 4 erreurs — résolues par alignement
  de la config, préfixes désormais imposés)
- **Occurrences** : 1

### fr-hardcode — Libellés FR en dur, pas de ngx-translate
- **Règle** : convention projet (pas de règle lint — mais récurrente en review)
- **Repos** : les deux
- **Consigne** : tous les libellés UI en français en dur dans les templates.
  Aucun pipe/service i18n (le module MSS n'utilise pas ngx-translate ;
  Blazor garde son Localizer, pas Angular). Cf. mémoire
  `project_angular_mss_no_ngx_translate`.
- **Origine** : convention gravée avant la création de ce fichier
- **Occurrences** : n/a (préventif)

### data-testid — Attribut de test sur chaque élément interactif
- **Règle** : convention projet (vérifiée par /review via la DOD)
- **Repos** : les deux
- **Consigne** : chaque élément interactif (bouton, input, toggle, segment,
  item cliquable) et chaque région d'état notable (empty state, erreur)
  porte un `data-testid` kebab-case préfixé par l'écran
  (`settings-logout-btn`, `draft-list-empty`).
- **Origine** : convention gravée avant la création de ce fichier
- **Occurrences** : n/a (préventif)

### jsdoc/require-jsdoc — JSDoc complet sur chaque méthode (client-angular)
- **Règle** : `jsdoc/require-jsdoc`, `jsdoc/require-returns`, `jsdoc/require-param`
- **Repos** : `client-angular` uniquement (la config ESLint de `client-mobile`
  ne porte pas ces règles)
- **Consigne** : écrire le JSDoc **en même temps que la méthode**, jamais après.
  Toute méthode — y compris `protected`, y compris un one-liner comme
  `toggle()` ou un `private baseUrl()` — porte une description, un `@param` par
  paramètre, un `@returns` si elle rend autre chose que `void`, et un
  `@example`. Voir le `CLAUDE.md` de `Client/Angular`, section « JSDoc
  Requirements ».
  **Pourquoi ne pas s'en remettre à `--fix`** : l'auto-fixer *satisfait* la
  règle en insérant un squelette vide (`/** \n * \n * @example \n */`). Le lint
  passe alors au vert sur une documentation qui ne dit rien — pire qu'une
  absence, puisqu'elle fait croire que la méthode est documentée. Et le
  squelette ne couvre pas `@returns`, qui reste en **erreur**. Sur task-304 :
  23 squelettes creux à remplir à la main, dont 2 erreurs résiduelles.
  **Récidive task-308 — et elle est instructive.** Deux erreurs
  `jsdoc/require-param` sur des méthodes dont le JSDoc existait déjà et était
  soigné : en changeant la signature (`Event` → `boolean`, après le passage de
  `<input type="checkbox">` à `ds-checkbox`), le bloc a été conservé tel quel.
  **Modifier une signature, c'est modifier son JSDoc** — le lint ne distingue
  pas un bloc absent d'un bloc périmé, et un `@param` qui ne correspond plus au
  paramètre est un contresens, pas une omission.
  **Récidive task-310 — la troisième, et le même geste.** Un paramètre optionnel
  ajouté à `switchTo(mailbox, options?)` : le JSDoc existant n'a pas suivi, d'où
  3 erreurs d'un coup (`@param mailbox`, `@param options.outgoingAlreadyClosed`,
  `@returns`) puis 2 warnings `require-example`. **Le détail qui manquait à
  cette fiche** : un paramètre objet exige un `@param` par **sous-propriété
  documentée**, noté `@param options.maPropriete` — `@param options` seul ne
  suffit pas, et c'est ce que la rédaction naturelle produit spontanément. Poser
  la règle à l'écriture coûte trois lignes ; la découvrir au lint coûte un
  aller-retour complet build + test.
  **Récidive task-352 (extension) — la quatrième, et un piège neuf.** Le paramètre
  `refresh` ajouté à `getFolders()` sans toucher son JSDoc (`require-param`), comme
  sur task-310. Le piège neuf : une méthode **insérée juste avant une autre**, en
  ancrant l'insertion sur la ligne `private refreshFolders(): void {`. Le JSDoc de
  `refreshFolders` se retrouve au-dessus de la nouvelle méthode, fusionné avec le
  sien, et `refreshFolders` n'a plus de bloc (`require-jsdoc`). `--fix` a
  « réparé » les deux erreurs avec des squelettes creux, exactement comme décrit
  plus haut. **Insérer une méthode, c'est l'ancrer avant le JSDoc de la suivante**,
  jamais sur sa signature.
  **Récidive task-353 — la cinquième, et hors de portée du lint.** Le même ancrage sur une
  signature avait déjà orphelin le JSDoc de `deleteFolderElsewhere` dans le support e2e
  **mobile** (extension de task-352), où aucune règle `jsdoc/*` ne tourne : rien ne l'a signalé,
  c'est une relecture qui l'a vu. Et dans `problem-details.utils.ts`, le piège a été reproduit
  puis rattrapé avant le lint. **La consigne vaut partout, lint ou pas** : avant d'insérer, lire
  les lignes qui précèdent l'ancre ; si c'est un `*/`, l'ancre est le `/**` du bloc.
  **Récidive task-367 — la sixième : le `@example` vide recopié du voisinage.** Cinq fonctions neuves
  du support e2e Angular (`weda-host.ts`, `e2e-backend.ts`) portaient un `@example` **sans contenu**,
  comme leurs voisines antérieures : 5 warnings `jsdoc/require-example` (« Missing JSDoc @example
  description »). Un `@example` vide n'est pas un exemple, et le style du fichier n'est pas une
  excuse. **Consigne** : le `@example` porte au moins une ligne d'appel, avec le résultat attendu en
  commentaire (`fakeIntentTitle('a1b2') // → '…'`).
- **Origine** : task-304 (/lint-angular, 57 erreurs — 55 auto-fixées, 2
  `require-returns` + 23 squelettes creux repris manuellement) ;
  task-308 (/review, 2 `require-param` sur signatures modifiées) ;
  task-310 (/develop, 3 erreurs + 2 warnings sur un paramètre objet ajouté) ;
  task-352 (/lint-angular, 1 `require-param` + 1 `require-jsdoc` par JSDoc déplacé) ;
  task-353 (/simplify : JSDoc orphelin dans le support e2e mobile, hors lint) ;
  task-367 (/lint-angular, 5 `require-example` sur des `@example` vides) ;
  task-365 (/lint-angular, 1 `require-param` : paramètre `session` ajouté à `fakeAuthProxy`
  du support e2e sans toucher son JSDoc — le même geste que task-308 et task-310) ;
  task-454 (/lint-angular, 8 `require-jsdoc` + 1 `require-returns` repris à la main)
  et task-528 (/lint-angular, 1 `require-param` pour `...extraTags` ajouté à `scenario()` dans le support
  e2e sans mise à jour du JSDoc, même omission que task-308, task-310 et task-365)
  et task-468 (/lint-angular, 1 `require-jsdoc` + `require-returns` : la méthode privée `attachmentText` de
  `OtherDevice` (support e2e Angular) écrite sans bloc, transposée du support e2e mobile ; le lint ciblé n'avait pas
  été joué sur le support e2e par /develop. Deux helpers d'une autre task, dans le même fichier touché, repris au
  même geste)
  et task-568 (paramètre open et documentation de la directive)
  et task-571 (/develop, constructeur du sélecteur d’attribution sans JSDoc, reprise 2).
- **Occurrences** : 20 (task-469 — deux helpers e2e de `functional.e2e.ts` laissés sans JSDoc par task-524 : le lint du projet `mss-e2e` n'avait pas été rejoué après leur ajout. task-468 — même cause que task-528 : un helper transposé du mobile, qui n'impose pas la JSDoc.
  **Après tout code du support e2e Angular, jouer `nx lint mss-e2e` avant le commit**) ; 16 (task-528 — la signature de `scenario()` a été transposée du support e2e mobile,
  qui n’impose pas la JSDoc, sans relire le bloc Angular. Un paramètre rest `...extraTags` prend
  son `@param extraTags`. Lors du passage du mobile vers Angular, comparer chaque paramètre avec
  le bloc Angular. Le lint ciblé de /develop §Q a été omis après la dernière modification.
  Rejouer `npx eslint` sur chaque fichier touché, utilitaires et tests e2e compris, avant le push.
  Ni le typage ni les tests ne détectent un paramètre absent de la documentation.
  task-454 — trois gestes déjà décrits ici, dans le même diff. (1) `markHandled` inséré
  dans `mail-detail.component.ts` en ancrant sur la signature `openSidePanel(key…)` : le JSDoc d'`openSidePanel`
  est resté au-dessus du bloc neuf, et `openSidePanel` sans bloc — le piège de task-352, la **cinquième** fois ;
  (2) six méthodes **privées** du service neuf `mail-handling.service.ts` (`handleBulk`, `apply`,
  `showsToHandleList`, `refused`, `offerUndo`, `clearUndo`) et le `private load()` de la tuile
  `to-handle-kpi-tile` écrits sans JSDoc : `private` n'exempte pas ; (3) le getter `canHandle` documenté par un
  `/** … */` d'une ligne, sans `@returns` : un getter qui rend une valeur est une méthode qui rend une valeur.
  `/lint-angular` a écrit les blocs à la main au lieu de laisser `--fix` poser des squelettes. Récidive sur la
  lecture : le lint ciblé de /develop n'a pas été rejoué sur tous les fichiers touchés après la dernière
  modification (la passe qualité rapportait 4 erreurs prettier sur un seul fichier ; il y en avait 107 sur 11) ;
  task-404 — `setupSenderIdentity` insérée dans `mss-settings.component.ts` par un script ancré sur `private setupAutoSave(): void {` : le JSDoc de `setupAutoSave` est resté orphelin au-dessus du bloc neuf, et la méthode sans bloc (`require-jsdoc`). L'auto-fixer a posé un squelette vide, en LF dans un fichier CRLF, et prettier a tourné en rond (« Circular fixes »). Vu par `/lint-angular`, pas par le lint ciblé de /develop, qui n'a pas été joué. Le piège de task-378 dans un script d'édition, encore : **lire la ligne qui précède l'ancre avant d'écrire le script** ; task-402 — deux fonctions neuves du support e2e (`openAs`, `mailboxRow`) et un constructeur Angular écrits sans JSDoc : l'auto-fixer a posé des squelettes **vides** (`require-returns` resté en erreur), et **en fins de ligne LF dans des fichiers CRLF** (prettier `Insert ␍`, réglé par un second `--fix`). Un helper de test e2e est une fonction comme une autre : son bloc complet (`@param`, `@returns`, `@example`) s'écrit au premier jet ; task-399 — `chooseSender(scope, sender = { address, delegated })` du support e2e Angular : un paramètre **objet à valeur par défaut** documenté par un seul `@param sender` ; 2 `require-param` (`sender.address`, `sender.delegated`). C'est exactement le détail de task-310, sur une fonction neuve cette fois ; task-375 — `runE2eTool` du support e2e Angular passé de `void` à `string` sans `@returns` (`require-returns`), et deux fonctions neuves (`createMessageElsewhereIn`, `deleteMessageElsewhereIn`) écrites sans leur JSDoc complet au premier jet. Attrapé par le lint ciblé de /develop. **Changer le type de retour, c'est modifier la signature** : le `@returns` suit au même geste ; task-378 — une constante insérée en ancrant sur `function toError<T>(` : le JSDoc de `toError` est passé au-dessus de la constante, la fonction sans bloc. Vu à la relecture du diff avant tout lint ; la consigne de task-352 (« si la ligne précédente est `*/`, l'ancre est le `/**` ») s'applique aussi aux scripts d'édition ; task-379 — une fonction privée à `@example` vide rendue `export` pour être réutilisée : la règle s'applique dès l'export, compléter l'exemple au même geste ; task-374 — un `@example` vide sur un helper e2e, et un `@param` ajouté sans description par l'auto-fixer : le fixer pose la balise, pas son texte ; task-376 — des constantes exportées insérées en ancrant sur `@Component({` : le JSDoc de la classe, juste au-dessus du décorateur, est passé sur les constantes, et la classe s'est retrouvée sans bloc (`require-jsdoc`, deux composants). Attrapé par le lint ciblé de /develop avant tout rendu. **Un décorateur est une signature** : l'ancre est le `/**` qui le précède)

### mail-content-body — `content.body` n'est pas le texte du mail
- **Règle** : convention projet (défaut fonctionnel, invisible au lint)
- **Repos** : les deux
- **Consigne** : ne jamais citer, afficher ni renvoyer `MailContentDto.body`
  comme texte du message. Une fois le mail enrichi, le backend y concatène le
  `body` de chaque document CDA, qui est une conversion **Markdown pour la
  recherche** (`## [Document: …]`, images en `data:image/…;base64`). Pour une
  citation (réponse, transfert) : `bodyHtml` s'il existe, sinon le texte sans
  les documents, **échappé** avec ses sauts de ligne. Sur `client-angular`,
  passer par `originalBodyHtml` / `buildQuotedBody`
  (`libs/mss/src/core/utils/quoted-body.util.ts`).
  **Réponse et transfert suivent les messageries classiques** (Outlook,
  Gmail, Thunderbird), décision humaine du 2026-09-30 :
  - répondre : « À » = `Reply-To` sinon l'expéditeur ; citation « Le {date},
    {expéditeur} a écrit : » + `<blockquote>` ; **aucune pièce jointe reprise** ;
  - transférer : « À » vide ; en-tête « Message transféré » avec De / Date /
    Objet / À / Cc ; **pièces jointes d'origine reprises** (dont
    l'IHE_XDM.ZIP, seul porteur du document médical) ;
  - la signature se place **au-dessus** de la citation, repérée par
    `QUOTE_MARKER`, jamais par le balisage de la citation ;
  - le curseur s'ouvre **en tête**, au-dessus de la citation : tout contenu
    chargé de l'extérieur passe par `loadContent` de `mss-html-editor`, car
    un `setContent` tiptap nu laisse la sélection en fin de document, donc
    dans la citation ;
  - une réponse ne reprend pas les pièces jointes mais les **mentionne**, à la
    manière d'Outlook : une ligne par fichier en tête de la citation,
    « [Pièce jointe : IHE_XDM.ZIP — {titres des documents}] ». Titres seuls,
    aucune donnée patient ; pas de mention dans un transfert, qui emporte les
    fichiers (décision humaine du 2026-09-30). Sans texte ni pièce jointe, pas
    de `<blockquote>` vide ;
  - objet : « Re: » / « Fwd: » + l'objet **que le praticien voit**, soit le
    titre du document médical quand il remplace l'objet technique
    (« IHE_XDM.ZIP file detected »). Le préfixe n'est jamais empilé
    (`prefixedSubject`). Le fil ne dépend pas de l'objet, il repose sur
    `In-Reply-To` et `References`.
  Le rendu HTML d'un CDA (`medicalDocuments[i].bodyHtml`) est une fonction de
  l'écran de lecture, comme l'aperçu de pièce jointe d'Outlook : il n'entre ni
  dans la citation, ni dans un aperçu de rédaction. (Un aperçu sous l'éditeur a
  été essayé puis retiré le jour même, car aucune messagerie ne fait ça.) Il
  s'afficherait mal de toute façon : tiptap ne garde que les tableaux
  (`QuotedTables`, task-657), retire `<div>`, `<details>` et `<style>`, et le serveur retire `<style>`.
- **Origine** : correctif direct `client-angular` du 2026-09-30, sur la
  branche `feature/nova-rewriting-mss`, hors chaîne. Constat humain : un
  transfert citait le Markdown base64 du CDA et partait sans l'IHE_XDM.ZIP.
  **Même motif encore présent sur `client-mobile`** :
  `mail-compose.component.ts:314` (`req.content?.bodyHtml || req.content?.body`).
- **Occurrences** : 1

### prettier-fichier-existant — Ne jamais reformater tout un fichier existant
- **Règle** : `prettier/prettier` (client-angular)
- **Repos** : client-angular (code-only : l'humain relit le diff avant TFS)
- **Consigne** : `prettier --write` seulement sur les fichiers **créés** par la task. Sur un
  fichier existant, vérifier d'abord `git diff --stat` après coup : un template ou un SCSS
  qui n'était pas propre en HEAD est reformaté **en entier**. Sur task-349, un template de
  419 lignes est passé à 932 lignes de diff, pour 78 lignes réellement ajoutées. Le diff noie
  le changement pour la relecture humaine. Remède : restaurer depuis HEAD
  (`git show HEAD:…`, lecture seule) et réappliquer les seuls ajouts.
  **Revers** : sans `--write`, les lignes **ajoutées** à un fichier existant ne sont formatées
  par personne. Écrire ces lignes à la main au format Prettier du repo (**80 colonnes**, tab,
  sans point-virgule ; `.prettierrc` ne fixe pas `printWidth`, c'est le défaut de Prettier, et
  le vérifier par `node -e "require('prettier').resolveConfig('<f>').then(c=>console.log(c.printWidth))"`),
  puis lire la sortie du lint sur les fichiers touchés et corriger à la
  main **seulement** les erreurs situées dans les hunks de la task. Ne jamais lancer
  `--fix` sur un fichier qui porte du WIP humain. **Avant de déclarer un repo vert**, lancer
  `npx eslint <fichiers touchés>` (e2e compris) : le vert de la suite ne dit rien du format.
  Sur `client-mobile`, la configuration est encore au format `.eslintrc.json` : sans
  `ESLINT_USE_FLAT_CONFIG=false`, ESLint 9 sort en erreur (« couldn't find an eslint.config »)
  et **ne lint rien**. Constaté le 2026-10-02 (task-329).
- **Origine** : task-349 (/develop, passe qualité ; puis /lint-angular : un `http.get<…>(\`${…}\`)`
  ajouté à `mss-api.service.ts` dépassait la largeur ; puis la reprise B1-B6 : `html-editor.component.ts` et `live-ai.e2e.ts`) ;
  task-329 (/develop : 4 lignes ajoutées à `mail-compose.component.ts` au-delà de 100 colonnes,
  attrapées par le lint ciblé **avant** tout commit. Le contrôle imposé ici a fonctionné ;
  reste à écrire au format : couper une ligne dès qu'elle approche 75 colonnes. Puis
  récidive le même jour sur `functional.e2e.ts`, d'où le remède mécanique ci-dessous)
- **Correction 2026-11-01** : la consigne donnait 100 colonnes (et « couper vers 90 »). C'est
  faux : le `printWidth` effectif de `client-angular` est **80**. Constaté sur le retrait des
  pages de 50 (Paramètres MSS) : deux lignes de 84 et 85 colonnes, écrites « sous 100 », rejetées
  par `prettier/prettier`. Une consigne fausse fabrique les récidives qu'elle doit prévenir.
- **Remède mécanique** (task-329) : avant de formater à la main, tester si le fichier était
  propre en HEAD : `git show HEAD:front/<f> | npx prettier --check --stdin-filepath <f>`.
  S'il l'était, `npx prettier --write <f>` ne touche **que** les lignes de la task. Le vérifier
  par `git diff --stat` : les insertions grossissent, aucune suppression n'apparaît hors des
  hunks. Sinon, seulement, formater à la main.
- **Récidive task-459** (/lint-angular, 92 erreurs) : 91 lignes du scénario `E2E-DETAIL-006`
  ajoutées en **LF** à `functional.e2e.ts`, fichier **CRLF** (`Insert ␍` sur chaque ligne ajoutée),
  et une signature de 92 colonnes dans `e2e-backend.ts`. Deux specs ignorées par ESLint portaient
  le même mélange (160 lignes). /develop avait consigné « ESLint 0 erreur » **avant** ces ajouts.
  **Consigne** : une ligne ajoutée prend la fin de ligne du fichier ; le lint des fichiers touchés se
  rejoue après la **dernière** modification de l'étape. Contrôle mécanique : `agents/develop.md`
  §Q 2b (fins de ligne mêlées).
- **Récidive task-331** (/develop, extension 2) : `prettier --write` lancé d'un bloc sur une liste de fichiers dont `audit.model.spec.ts`, qui n'était pas propre en HEAD (47 lignes de diff pour 2 ajoutées). Attrapé par le `git diff --stat` d'après coup, restauré depuis HEAD avant tout commit. Le réflexe à prendre : tester chaque fichier **existant** avec le remède mécanique **avant** de le mettre dans la commande `--write`, jamais après.
- **Occurrences** : 7

### tiptap-conteneur-capte-le-curseur — Un nœud conteneur en tête de document capte la frappe
- **Règle** : comportement tiptap / ProseMirror (pas une règle lint)
- **Repos** : client-angular
- **Consigne** : un nœud conteneur (`content: 'block+'`) qui marque un contenu **qui n'est pas au
  praticien** (signature, citation) ne doit jamais ouvrir le document. `Selection.atStart` y pose
  le curseur, et ce que le praticien tape devient du contenu du conteneur. Toujours le faire
  précéder d'un paragraphe au praticien. Tester **les deux** cas : texte + conteneur, et conteneur
  seul (nouveau message avec signature par défaut).
- **Origine** : task-349 (/review, 2^e^ passe : le correctif B2 a cassé la correction de tout
  nouveau message signé)
- **Occurrences** : 1

### tiptap-balise-sans-noeud — Une balise que l'éditeur ne connaît pas perd sa structure sans un mot
- **Règle** : comportement tiptap / ProseMirror (défaut fonctionnel, invisible au lint)
- **Repos** : client-angular (`mss-html-editor`) ; le `contenteditable` de client-mobile garde les balises
- **Piège** : sans nœud `table`, tiptap garde le texte et jette les cellules. Un tableau de biologie cité partait chez le confrère en
  « Potassium4,1mmol/LSodium138 ». Aucune erreur, aucun avertissement.
- **Consigne** : tout contenu **reçu** qui entre dans l'éditeur (citation, brouillon, modèle, signature) se teste avec le **vrai** éditeur,
  cellule par cellule, pas par `toContain` du texte. Pour un tableau, passer par `QuotedTables` et `prepareReceivedTable` : la réparation
  automatique de prosemirror-tables (`fixTables`) peut compléter une ligne courte **à gauche** et décaler les valeurs sous le mauvais
  en-tête. La grille est donc complétée à droite avant qu'elle n'agisse.
- **Consigne** : une image distante reçue ne se charge pas dans l'éditeur ; le HTML envoyé garde son adresse.
- **Consigne** : un contenu reçu se borne sur son **total**, pas élément par élément : `colspan` limité à 100 par cellule laissait 20 lignes de
  fusions qui se chevauchent produire 4 559 cellules et figer l'onglet (revue de task-657). Le test compte les cellules émises, pas une durée.
- **Consigne** : une protection contre un contenu hostile se teste aussi sur le contenu **légitime** qui lui ressemble. La première borne empilait les
  tableaux réguliers à grands `colspan` (reprise 2). Juger ce que la réparation ajouterait, pas la taille déclarée.
- **Origine** : task-657
- **Occurrences** : 1

### vitest-ne-type-pas — Des tests verts sur du code qui ne compile pas
- **Règle** : outillage (erreur TypeScript invisible à Vitest et à ESLint)
- **Repos** : client-angular
- **Piège** : 60 tests verts, ESLint vert, et weda2 affichait l'écran d'erreur de Vite (TS2322 dans une extension tiptap). Vitest retire
  les types sans les vérifier, et `weda2.log` reste vide.
- **Consigne** : après chaque modification, et avant un parcours e2e, jouer depuis `front/`
  `npx tsc --noEmit --rootDir . -p libs/mss/tsconfig.lib.json` (et `tsconfig.spec.json` filtré sur les fichiers touchés).
- **Origine** : task-657
- **Occurrences** : 1

### tiptap-commentaires-perdus — Tiptap retire commentaires et `<div>` dès la première frappe
- **Règle** : convention projet (défaut fonctionnel, invisible au lint)
- **Repos** : client-angular (`mss-html-editor`, Tiptap) ; client-mobile n'est pas concerné
  (son `contenteditable` garde les commentaires)
- **Consigne** : ne jamais repérer un bloc du corps (signature, citation) par un commentaire HTML
  (`<!-- signature -->`, `QUOTE_MARKER`) une fois l'éditeur monté : ils disparaissent au
  premier `onUpdate`. Poser un attribut `data-mss-role` (conservé par l'extension
  `MssRole`), ou repérer la structure (en-tête de citation généré). Et lire un texte de bloc
  **décodé** : une adresse `Dr A <a@…>` y figure en clair, sans `&lt;`.
- **Origine** : task-349 (revue : un en-tête avec adresse n'était pas reconnu)
- **Occurrences** : 1

### service-propre-au-composant — Une promesse ne livre rien à un composant détruit, ni par un chemin partagé
- **Règle** : convention projet (défaut fonctionnel, invisible au lint et aux tests unitaires)
- **Repos** : client-angular (et tout composant qui fournit ses propres services)
- **Piège** : `mss-mail` fournit lui-même `MailEventService` (portée du composant). Il demandait
  l'intention d'envoi de Weda (task-367), puis émettait `openCompose$` à la réponse. Deux défauts,
  vus par l'e2e E2E-WEDA-003 (vert 1 fois sur 3), jamais par les tests unitaires :
  1. la messagerie détruite puis remontée pendant l'attente : l'intention partait dans le service
     de l'instance morte, perdue ;
  2. le chargement du **premier** dossier émet `folderChanged$`, que la messagerie traitait comme
     « le praticien quitte un dossier » : elle demandait la fermeture de la rédaction ouverte.
- **Consigne** :
  - une donnée attendue au-delà de la vie d'un composant vit dans un service **racine** qui la
    garde jusqu'à ce qu'une instance **vivante** la prenne (`take()` mis en cache, `claim()` une
    fois, garde `destroyRef.destroyed`) ;
  - une réaction à un événement partagé (`folderChanged$`, sélection) distingue l'action du
    praticien du chargement initial, **à la source** : ne pas ajouter d'exception dans le
    consommateur (« fermer, sauf si… ») ;
  - un parcours asynchrone d'entrée se rejoue plusieurs fois en e2e avant d'être déclaré vert.
- **Preuve** : tests unitaires `mss-mail.component.compose-intent.spec.ts` (instance détruite pendant
  la préparation ; premier dossier puis dossier suivant), rouges sous mutation du correctif.
- **Origine** : task-367 (/develop, e2e et passe qualité)
- **Occurrences** : 2 (task-492, revue anticipée S2 : la mémoire « puce active vue non nulle » vivait dans
  `MailListComponent`, démonté quand un message occupe l'écran ; un compteur relu pendant ce temps renvoyait la liste
  sur « Tous ». Déplacée dans `MailStateService`, prouvée par un spec qui démonte et remonte la liste.)

### garde-sur-point-d-entree-commun — recenser tous les appelants avant de durcir une entrée partagée
- **Piège** : task-350 ajoute une défense en profondeur à l'ouverture de la rédaction : une réponse
  ou un transfert sans le message d'origine est refusé. Le chemin visé (Répondre / Transférer
  depuis la lecture) est corrigé et testé, mais l'assistant IA mobile (`ai-chat` › `replyToCited`)
  ouvrait lui aussi une réponse, **sans contenu**. La garde l'a transformée en refus systématique.
  Son test ne vérifiait que l'événement émis (`openCompose$.next`), pas l'ouverture : il est resté vert.
- **Consigne** : avant d'ajouter une garde à une entrée partagée (`openCompose$`, un service, un
  guard de route), lister **tous** ses appelants
  (`grep -rn "openCompose\$\.next" src libs`), et pour chacun dire s'il satisfait la nouvelle
  précondition. Un appelant qui ne la satisfait pas est corrigé dans la même task, avec un test
  qui vérifie la donnée transmise, pas seulement l'émission.
- **Preuve** : revue de task-350, CHANGES REQUESTED, puis correctif `d198e10` (client-mobile). Le
  test de l'assistant exige désormais `content` dans la demande d'ouverture. Rouge avant le
  correctif, vert après.
- **Origine** : task-350 (revue)
- **Occurrences** : 1


---

### pdf-en-cadre-sandboxe — Chrome n'affiche pas un PDF dans un cadre sandboxé
- **Piège** : pour cloisonner un HTML reçu (corps de mail, document CDA), on pose `sandbox` sur
  l'`iframe` qui le rend. Un PDF **imbriqué** dans ce cadre (le CDA embarque ses PDF) ne s'affiche
  plus : icône de document cassé avec `allow-same-origin`, cadre blanc sans. Retirer `sandbox` pour
  le garder visible rouvre l'exécution du HTML reçu à l'origine de l'application.
- **Consigne** : le HTML reçu va dans un cadre `sandbox="allow-popups allow-popups-to-escape-sandbox"`
  (jamais `allow-scripts`, jamais `allow-same-origin`) ; ses PDF embarqués en sont **sortis** et
  rendus par le composant hôte, chacun dans son cadre, depuis un blob typé `application/pdf` (un
  blob PDF ne lance que la visionneuse). Tout blob affiché en `iframe` est retypé côté client :
  le type servi pour une pièce vient de l'expéditeur.
- **Preuve** : sonde Chrome de task-368 (cadre sans sandbox : gestionnaire exécuté, PDF visible ;
  sandbox avec et sans `allow-same-origin` : rien d'exécuté, PDF non affiché). Specs
  `medical-html-frame.component.spec.ts` (weda2 et mobile).
- **Origine** : task-368
- **Occurrences** : 1

---

### double-incomplet-erreur-non-geree — Tous les tests verts, mais `npm test` rouge : un double sans la méthode appelée
- **Piège** : un code modifié appelle une méthode d'un service (`login()` sur l'échec d'un échange) que le double d'un spec EXISTANT n'expose pas. L'appel part dans un callback RxJS : l'exception n'échoue aucun test, Vitest la compte en « Unhandled Errors » et la cible `test` sort en échec — vu seulement au `npm test` complet.
- **Consigne** : quand une dépendance gagne un nouvel appel, chercher ses doubles (`grep -rn "provide: {Service}" --include=*.spec.ts`) et les compléter ; lire la ligne `Errors` de Vitest, pas seulement `Tests`.
- **Preuve** : task-370, `/review` : 2 723 verts, 1 erreur non gérée (`this.authenticationService.login is not a function`), cible `weda2:test` en échec ; double complété → vert.
- **Origine** : task-370 ; task-376 (/develop : le double de `MailboxSessionStore` du spec des envois en attente n'exposait pas `failedActionsCount`, lu par le template — 23 rouges d'un coup, vu et complété avant tout commit)
- **Occurrences** : 3 (… ; task-417 — `isSentFolder` lit `state.folders()`, et le double de `MailStateService` de `mail-detail.read-receipt.spec.ts` rendait une liste vide : 1 rouge au `nx affected -t test`, vu par `/lint-angular`. Même cas sur mobile, les 5 doubles de `DashboardRefreshService` à compléter de `forCurrentMailbox`, trouvés au premier passage complet)

---

### identifiant-adopte-avant-creation — Un identifiant n'est adopté qu'une fois l'objet créé par le serveur
- **Piège** : la rédaction posait l'identifiant de son brouillon (GUID client) dès le premier enregistrement,
  avant la réponse. Un `POST` raté laissait un identifiant que le serveur n'avait jamais vu : tous les
  enregistrements suivants partaient en `PUT` (404), la fermeture perdait le contenu, l'envoi échouait.
- **Consigne** : un identifiant proposé par le client vit à part (`proposedDraftId`) jusqu'au succès de la
  création ; seul le succès l'adopte. Un nouvel essai repropose le même (création idempotente). Une
  fermeture qui enregistre **attend** le résultat, et reste ouverte sur un échec, message affiché.
- **Preuve** : `mail-compose-safety.component.spec.ts` (weda2), rouges sous la mutation « PUT sur un id
  jamais créé » ; même correctif et mêmes tests sur le mobile.
- **Revers (revue de task-376)** : adopter l'identifiant au retour seulement ouvre une course avec
  l'envoi. Un enregistrement en vol au moment d'« Envoyer » fait partir le message par la route d'envoi,
  puis le POST revient et adopte un brouillon **du message déjà parti** (double envoi possible). Toute
  écriture de brouillon en vol est donc neutralisée une fois l'envoi engagé : réponse ignorée, aucune
  recréation `404 → POST`, ou brouillon créé aussitôt retiré. Le test laisse le POST en vol, envoie,
  puis le termine.
- **Origine** : task-376 (audit ANG-16, weda2 et mobile ; course relevée en revue)
- **Occurrences** : 1

### contexte-pose-a-cote — Un contexte posé à côté d'un événement est hérité par l'événement suivant
- **Piège** : « Annuler et remplacer » posait l'original à annuler dans un signal partagé
  (`cancelAndReplaceContext`), puis émettait l'ouverture de la rédaction. Seule la fermeture le vidait :
  un « Nouveau message » ouvert sans fermer partait par `cancel-and-replace` et marquait l'original
  « [ANNULÉ] ».
- **Consigne** : ce qui qualifie une ouverture voyage **dans** l'événement (`ComposePrefill.cancelAndReplace`)
  et vit dans l'état de la rédaction, remis à zéro à chaque ouverture. Jamais un signal partagé « à côté ».
- **Preuve** : test « Annuler et remplacer puis Nouveau message », rouge sous la mutation qui ne remet pas
  le contexte à zéro.
- **Origine** : task-376 (audit ANG-15)
- **Occurrences** : 1

### reponse-sur-instantane — Une réponse asynchrone appliquée sur un instantané écrase la frappe
- **Piège** : l'assistance IA des modèles (générer, améliorer, détecter les champs) et « par défaut » des
  signatures appliquaient leur réponse sur l'objet lu **avant** la requête (`{ ...template, body }`) :
  ce que le praticien avait tapé pendant la demande était écrasé, sans un mot.
- **Consigne** : à la réponse, vérifier que l'objet édité est toujours celui de la demande ; sinon écarter la
  réponse et le dire. Une mise à jour d'un seul champ s'applique sur l'état **courant** (`update`), jamais
  sur l'instantané.
- **Preuve** : `mss-templates.component.spec.ts` / `mss-signatures.component.spec.ts`, rouges sous mutation.
- **Origine** : task-376 (audit ANG-75)
- **Occurrences** : 1

### desabonnement-annule-un-envoi — `takeUntilDestroyed` annule la requête, pas seulement l'écoute
- **Piège** : se désabonner d'un `HttpClient` **annule** la requête. La confirmation d'un envoi mis de côté
  portait `takeUntilDestroyed` : quitter la page en pleine transmission SMTP coupait la confirmation, et
  le message restait peut-être parti.
- **Consigne** : une requête à effet externe irréversible (envoi, confirmation) est souscrite
  indépendamment de la vie du composant (`ReplaySubject` abonné à la requête) ; seule l'écoute de son
  résultat suit le composant.
- **Preuve** : `leavingThePage_DuringAConfirmation_DoesNotCancelIt`, rouge sous la mutation qui rend la
  requête annulable.
- **Origine** : task-376 (audit ANG-26) ; récidive task-476 (mobile : marquage lu, accusé de lecture et étiquettes du
  détail portaient `takeUntilDestroyed`, quitter l'écran annulait l'écriture sans retour arrière). Toute écriture,
  même réversible, passe par `MailActionsService.runDetached` : requête souscrite en racine, échec dit par le
  service, retour arrière par l'écran s'il est encore là.
- **Occurrences** : 2

---

### tester-a-travers-le-parent — Un correctif d'affichage se teste par la liste que l'écran rend vraiment
- **Piège** : sur le mobile, la lecture d'une pièce homonyme a été corrigée dans `mail-attachment` (rang
  transmis), et testée en donnant au composant les deux pièces directement. Or le parent
  (`mail-detail.mergedAttachments`) dédoublonne sur `guid || fileName`, et le backend ne renseigne pas le
  `guid` des pièces MIME : la seconde pièce n'atteint jamais l'enfant. Correctif mort, tests verts.
- **Consigne** : un comportement d'affichage se prouve depuis la donnée du serveur jusqu'aux lignes rendues
  (le parent qui fusionne, filtre ou dédoublonne compris), pas en alimentant l'enfant à la main. Avant de
  corriger un enfant, lire ce que le parent lui passe.
- **Preuve** : revue de task-376 (CHANGES REQUESTED, B2) ; test à écrire par la reprise, rouge sur le code
  revu.
- **Origine** : task-376 (/review)
- **Occurrences** : 1

---

### reponse-d-un-contexte-depasse — Une réponse ne s'applique qu'au contexte pour lequel elle est partie
- **Piège** : un composant réutilisé pour une autre fiche, un autre document, une autre boîte, reçoit la réponse
  d'une requête partie pour le précédent. Rien n'annule cette requête, et le résultat est appliqué à l'écran
  courant. Constaté sur task-373 : les candidats d'un document A affichés sous les traits du document B (« Rattacher »
  rattache alors B au patient de A, ANG-54) ; la chronologie et l'opposition d'une fiche remplacées par celles de la
  fiche précédente quand elle répondait en dernier.
- **Consigne** : toute requête dont la réponse alimente un état lié à une sélection (`patientId`, document, boîte)
  emporte l'identifiant de cette sélection, et la réponse est ignorée si la sélection a changé
  (`if (this.patient()?.id !== patientId) return`, ou un numéro de chargement). Abandonner la requête précédente
  (`unsubscribe`, `switchMap`) en plus. Les deux protections se testent : la réponse ancienne arrive APRÈS le
  changement de sélection, et l'écran ne bouge pas.
- **Preuve** : `patient-timeline.component.spec.ts` (« ignores the answer of a record that is no longer the one
  shown »), `patient-card.component.spec.ts`, `patient-attachment-dialog.component.spec.ts` (ANG-54), rouges sous
  mutation (M3, M9b).
- **Origine** : task-373 (audit ANG-50, ANG-54)
- **Occurrences** : 1

### chainage-optionnel-qui-ment — `a?.b` suivi de `not.toBeNull()` passe quand `a` est absent
- **Règle** : convention projet
- **Repos** : les deux
- **Piège** : `expect(column?.querySelector('#champ')).not.toBeNull()` passe quand `column` n'existe pas, car le
  chaînage optionnel rend `undefined`, qui n'est pas `null`. Constaté sur task-388 : le test « la fiche tient sur deux
  colonnes » passait avant que les colonnes existent.
- **Consigne** : un test qui cherche dans un conteneur exige d'abord ce conteneur (`expect(column).toBeTruthy()`),
  puis utilise `toBeTruthy()` pour l'élément cherché. Ne jamais combiner `?.` et `not.toBeNull()` sur un élément
  attendu. Voir le test rouge avant de le croire vert.
- **Preuve** : `mss-contacts-render.component.spec.ts` (j), vert sans les colonnes avec l'ancienne assertion, rouge
  avec la nouvelle, vert une fois les colonnes posées.
- **Variante — champ omis par le serveur** (task-499) : api-mail sérialise avec `WhenWritingNull`, donc un champ nul
  du contrat est **absent** du JSON, pas `null`. `x.field !== null` et `expect(x.field).not.toBeNull()` sont vrais
  pour un champ absent. Tester `!= null` (ou `toBeTruthy()`), typer le champ `field?: T | null` dans le modèle
  TypeScript, et poser au moins une fixture où la clé est **absente**, la seule forme que le serveur sert.
- **Origine** : task-388 (/develop) ; task-393 (/develop, weda2) ; task-499 (/review --code, mobile et weda2)
- **Occurrences** : 3 (task-393 — variante Vitest : `expect(undefined).toContain(x)` passe aussi. Le test « la route
  `contacts` porte la garde de sortie » était vert sans la garde, parce qu'il lisait `route?.canDeactivate`. Exiger
  la route, puis `Array.isArray(route.canDeactivate)`, avant `toContain`. task-499 — variante « champ omis » : les
  gardes d'E2E-DASH-002 attendaient `unassigned !== null` dans les deux clients, vraies sur un champ absent ; toutes
  les fixtures de tuile posaient `unassigned: null`, une forme que le serveur ne sert jamais.)

### ds-button-id-requis — `ds-button` sans `id` fait tomber tous les tests de rendu du composant
- **Règle** : convention projet (contrat du design system weda2)
- **Repos** : client-angular
- **Piège** : `ds-button` déclare `id` en `input.required`. Un seul bouton ajouté sans `id` lève NG0950 au rendu, et
  **tous** les tests de rendu du composant tombent, anciens compris. Le message ne pointe pas le bouton fautif.
- **Consigne** : tout `ds-button` ajouté porte un `id` unique dès l'écriture (le même que celui que vise un test e2e
  quand il y en a un). Devant une cascade NG0950, chercher d'abord le dernier `ds-button` ajouté.
- **Origine** : task-393 (/develop, weda2)
- **Occurrences** : 1

### action-a-deux-entrees — Une action offerte à deux endroits a un test par point d'entrée
- **Règle** : convention projet
- **Repos** : les deux
- **Piège** : sur task-393, « Écrire » existe sur la ligne du carnet (au survol) et dans l'aperçu. Le choix d'adresse
  n'était rendu que dans l'aperçu du contact sélectionné, et le bouton de la ligne ne sélectionnait pas. Depuis la
  ligne, rien ne s'affichait, ou le choix apparaissait sous un autre contact. Les tests ne passaient que par l'aperçu :
  tout était vert.
- **Consigne** : quand une action est offerte à plusieurs endroits (ligne, aperçu, menu, raccourci), écrire un test par
  point d'entrée, avec l'état de départ de ce point (aucune sélection, autre élément sélectionné). Un état affiché à un
  seul endroit (dialogue, sélecteur) ne dépend jamais d'une sélection que l'autre point d'entrée ne pose pas.
- **Récidive (task-493, revue anticipée, B1)** : « Traité » sur une sélection devait traiter le fil dans les deux clients.
  weda2 a été adapté (`mail-list.component.ts`), le mobile non : son point d'entrée vit dans `inbox.page.ts`
  (`bulkHandle()`), hors du dossier `features/mail`, et le recensement des appelants avait été lu à travers un `| head`
  qui l'a coupé. **Consigne ajoutée** : recenser les points d'entrée d'une action sur **tout** `src/` de **chaque**
  client (`grep -rn "{méthode}(" src --include=*.ts --include=*.html`, sans `head` ni filtre de dossier), et écrire leur
  liste au `## Develop log` avant le code ; un point d'entrée trouvé dans un client se cherche aussitôt dans l'autre.
- **Origine** : task-393 (/review, CHANGES REQUESTED), task-493 (/review --code, CHANGES REQUESTED)
- **Occurrences** : 2

### page-ionic-non-demontee — Une page Ionic rendue en test retombe sur les tests de rendu suivants
- **Règle** : convention projet (instabilité Karma, invisible au lint)
- **Repos** : client-mobile
- **Piège** : sur task-393, un test qui rendait la page du carnet, puis un test qui rendait une fenêtre Ionic
  (`ion-modal`), faisaient tomber d'autres suites une fois sur trois : rendu de la rédaction, sélecteur de messagerie,
  erreurs `onAriaChanged`. Leurs éléments restaient attachés au document après la fin du test.
- **Consigne** : un test Karma qui rend une page Ionic la démonte lui-même (`fixture.destroy()`, puis une courte
  attente). Les libellés d'une fenêtre (`aria-label`, textes) se testent par les méthodes que le gabarit lie, pas en
  rendant la fenêtre. Pour croire une suite stable, la rejouer plusieurs fois (la passe de task-393 : 0 échec sur 6
  après correction, contre 2 sur 6 avant).
- **Origine** : task-393 (/develop, reprise mobile)
- **Occurrences** : 9 (task-639, 2026-12-30 — `MailComposeComponent` « a forward is unchanged… » lisait `document` entier et trouvait la case d'une fenêtre laissée par un autre test : retirer les `ion-modal` étrangers avant le test, sauf celui du composant testé ; 2 rouges sur 3 avant, 0 sur 3 après ; task-613, 2026-12-25 — `MailboxSwitcherComponent`, 6 rouges `onAriaChanged` au 1er passage sous forte charge, vert aux deux suivants (2612/2612), aucun fichier `src/` modifié ; task-462, 2026-11-20 — `MailboxSwitcherComponent` « la notion de défaut n'apparaît qu'au pluriel… », `Uncaught TypeError … 'onAriaChanged'`, rouge au 1er passage de la suite mobile, vert au 2e (1702/1702), sur une task dont les nouvelles specs démontent leur rendu. **Septième occurrence : la task de stabilisation est due** ; task-454, 2026-11-17 — `MailboxSwitcherComponent` « expose l'adresse ouverte… », `Uncaught TypeError … 'onAriaChanged'`, rouge au 1er passage de la passe qualité, vert au 2e (1580/1580) ; et deux fois, en specs ciblées, « suggestions de destinataires (task-388) ». **Sixième occurrence : la task de stabilisation est due** ; task-456 reprise 5, 2026-11-17 — `MailboxSwitcherComponent` « shows the switching indicator while a switch is in flight », `Uncaught TypeError … 'onAriaChanged'`, rouge au 1er passage, vert au 2e (1506/1506), sur une reprise qui ne change que des commentaires côté mobile. **Cinquième occurrence : la task de stabilisation est toujours due** ; task-421 — en /review, 7 passages complets de la suite mobile sur la branche : 4 verts, 3 rouges sur des ensembles qui changent (« suggestions de destinataires (task-388) » ×4 tests deux fois, puis « HtmlEditorComponent » sélection ×3), tous hors du code de la task. Le témoin `develop` en worktree n'a pas pu tourner (jonction `node_modules` : polices résolues hors du projet). **Quatrième occurrence : la task de stabilisation est due, la suite mobile n'est plus un verdict fiable au premier passage** ; task-417 — `MailboxSwitcherComponent` tombe, sur un test différent à chaque passage, sur `Uncaught TypeError … 'onAriaChanged'` (watcher `aria-label` d'`ion-button`, chargé paresseusement par `IonicModule`) : 3 suites complètes rouges sur 8 sur la branche, 0 sur 4 sur `develop`. **Prise reproductible** : la spec du sélecteur, jouée SEULE (`--include=src/app/mailbox/switcher/mailbox-switcher.component.spec.ts`), est rouge sur `develop` à chaque passage (2/2). Deux corrections tentées dans la spec n'ont pas suffi (attendre `componentOnReady()` puis `fixture.destroy()` en `afterEach` : 2 échecs → 1 ; précharger `ion-button` en `beforeAll` : toujours 1) — piste suivante : composants Ionic autonomes (`@ionic/angular/standalone`, non paresseux) dans le sélecteur. La CI mobile ne joue pas Karma : pas de blocage au merge. **Troisième occurrence : la task de stabilisation est due.** ; task-375 — après la synchronisation avec `develop`, `MailComposeComponent` a échoué deux passages sur trois, sur deux ensembles différents : suggestions de destinataires de task-388, puis « frappe dans le vrai éditeur » de task-394 ; vert au troisième (1289/1289), sur une task qui ne touche pas la rédaction. Même famille, suite de rédaction non encore démontée proprement : **task de stabilisation à ouvrir**)

### focus-de-test-vole-par-une-modale — Une modale laissée par une autre spec prend le focus
- **Règle** : convention projet (rouge seulement en suite complète)
- **Repos** : client-mobile
- **Piège** : sur task-634, un test lisait `document.activeElement` après un `focus()`. Vert seul, rouge en suite complète : un `ion-modal`
  resté au document retient le focus pour lui.
- **Consigne** : un test Karma qui affirme où est le focus retire d'abord les `ion-modal` du document, puis attend
  `componentOnReady()` d'`ion-content`. Le jouer au moins une fois en suite complète.
- **Origine** : task-634 (/develop)
- **Occurrences** : 1

### annulation-qui-vide-l-etat-d-un-autre — Une annulation asynchrone ne vide que sa propre donnée
- **Règle** : convention projet (défaut de course, invisible aux tests à un seul appel)
- **Repos** : les deux
- **Piège** : sur task-393, `composeTo` confiait le destinataire à un service racine, puis, si la navigation était
  refusée, vidait le service (`take()`). Sur un double-clic, la première navigation, remplacée par la seconde, se
  résolvait à `false` après le second `offer`, et vidait le destinataire du second clic. La messagerie s'ouvrait sans
  rédaction. Les tests ne faisaient qu'un appel à la fois.
- **Consigne** : un retour asynchrone qui annule ou nettoie un état partagé vérifie que l'état est encore le sien
  (jeton rendu par `offer`, identifiant, numéro de génération) avant de le vider. Le test lance deux appels, puis
  résout le premier après le second.
- **Voir aussi** : `reponse-d-un-contexte-depasse`, `service-propre-au-composant`.
- **Origine** : task-393 (/review, seconde passe)
- **Occurrences** : 1

### complexity — une branche ajoutée à une méthode déjà chargée la fait déborder
- **Règle** : `complexity` (seuil 20, avertissement)
- **Repos** : `client-angular`
- **Consigne** : avant d'ajouter une branche (`if`, `??`, `?.`) à une méthode d'aiguillage comme
  `initializeFromPrefill`, compter ce qu'elle porte déjà. Près du seuil, sortir d'abord un bloc
  existant dans une méthode nommée et documentée (`applyPrefillRecipients`, `resumeDraft`), puis y
  ajouter la branche. Un avertissement n'arrête pas le pipeline : c'est pour ça qu'il s'accumule.
- **Origine** : task-399 (/lint-angular, 1 avertissement neuf : `initializeFromPrefill` de 20 à 24
  par la reprise de brouillon délégué et la base de « Répondre à tous » ; corrigé par extraction.
  `replacePlaceholders`, déjà à 44 avant la task, passe à 45 : dette antérieure, laissée) ;
  task-454 (/lint-angular, 1 avertissement neuf, **la même méthode** : `initializeFromPrefill` de 20 à 21 par
  le `if (prefill.forwardedMessageId)` du transfert « traité ». Corrigé par extraction de
  `applyPrefillThreading` (In-Reply-To, message transféré, message répondu, References), ordre des
  affectations inchangé. L'avertissement se signale sur la ligne de la **signature**, pas sur la ligne
  ajoutée : un filtre « warnings des lignes ajoutées » ne le voit pas. Comparer le nombre d'avertissements
  `complexity` avant / après, pas seulement ceux des hunks)
- **Occurrences** : 2

### lecture-decidee-a-l-init-sur-un-etat-de-session — une lecture conditionnée à la session part au passage en ligne
- **Règle** : convention projet (défaut fonctionnel trouvé par `/develop` au banc e2e, E2E-MAILBOX-003)
- **Repos** : les deux
- **Consigne** : une lecture qui dépend d'un état de session (en ligne / hors ligne, boîte courante) ne se décide
  **pas** dans `ngOnInit` ou le constructeur sur la valeur du moment : à l'arrivée directe sur un écran (rechargement,
  lien profond), cet état n'est pas encore résolu. La déclencher dans un `effect` qui observe l'état, une seule fois
  (drapeau), l'appel lui-même dans `untracked`. Le test de composant couvre l'état d'abord défavorable puis favorable.
- **Origine** : task-402 (`/develop`, banc e2e : « Mes boîtes » restait « en chargement » sur la gestion des
  messageries, mobile et weda2)
- **Occurrences** : 1

### filtre-prouve-jusqu-a-la-requete — Un filtre d'écran se prouve jusqu'à la requête HTTP

- **Repos** : `client-angular`, `client-mobile`
- **Consigne** : un champ de filtre ajouté à un écran se teste **jusqu'à la requête envoyée**. Il faut un spec du service API sur `HttpTestingController`, qui lit le paramètre dans `request.params`, et pas seulement un spec du composant qui vérifie que le filtre est émis. Les services qui construisent leurs `HttpParams` champ par champ (`getAuditTraces`) ignorent en silence un champ ajouté au modèle.
- **Origine** : task-405. Le filtre par personne de l'écran Audit était émis par le composant (spec vert, mutation vue rouge), mais `MssApiService.getAuditTraces` n'envoyait jamais `actorRpps`. L'écran filtrait en apparence, et le serveur rendait les actes de tout le monde. Attrapé par E2E-AUDIT-001 au passage `/e2e`, pas par les specs.
- **Occurrences** : 1 (task-405)

### ligne-a-adresse-longue — Une ligne qui porte une adresse MSSanté se coupe au lieu de déborder
- **Règle** : convention projet (défaut d'affichage vu par l'humain en recette, aucun outil ne le lève)
- **Repos** : les deux
- **Consigne** : dans une ligne en `display: flex` qui affiche une adresse MSSanté (souvent plus de
  50 caractères sans espace) à côté d'une action, la partie texte prend `flex: 1 1 auto; min-width: 0;
  overflow-wrap: anywhere`, et l'action `flex-shrink: 0`. Une case à cocher qui sélectionne la ligne
  porte l'adresse elle-même (`label` = l'adresse, `hint` = le type), à gauche : pas de libellé générique
  (« À rattacher ») qui s'ajoute à côté. Vérifier l'écran avec la plus longue adresse du jeu de test.
- **Origine** : task-409 (recette humaine, weda2 : case « À rattacher » rejetée hors du cadre par
  `virginie.medecinrpps0062267@medecin.formation.mssante.fr`)
- **Occurrences** : 1

### adresse-de-la-boite-ouverte — Dans une boîte, « moi » est la boîte ouverte, pas le compte
- **Règle** : convention projet (trou du filet trouvé par `/e2e`, E2E-SHARED-002)
- **Repos** : les deux
- **Consigne** : toute adresse qui représente « la boîte d'où j'agis » se lit dans l'état de la boîte
  ouverte :
  - client-mobile : `MailboxSessionService.currentEmail()` ;
  - weda2 : `MailboxSessionStore.currentEmail()`, que `MSS_USER_EMAIL` fournit déjà.

  Elle ne se lit jamais dans le compte authentifié (`AuthSessionService.session.userEmail`). C'est
  vrai pour le `From` d'un envoi, pour l'adresse « à soi » retirée d'un « Répondre à tous », et pour
  tout filtre « mes messages ». Un délégataire n'ouvre pas sa boîte mais celle du titulaire : le
  compte et la boîte diffèrent. Le compte ne sert qu'en repli, quand aucune boîte n'est encore
  ouverte.
- **Origine** : task-407. Le mobile envoyait avec le `From` du compte du délégataire, et
  « Répondre à tous » ne retirait pas l'adresse de la boîte. Le défaut était invisible tant que le
  serveur acceptait n'importe quel `From`. Le refus `MAIL_FROM_NOT_MAILBOX` (ANS ECO.1.2.11) l'a fait
  apparaître au premier passage d'E2E-SHARED-002.
- **Occurrences** : 1

### jeton-ds-inexistant — Un `var(--ds-…)` sans repli qui ne correspond à aucun jeton n'affiche rien
- **Règle** : convention projet (invisible au lint et au build)
- **Repos** : client-angular
- **Piège** : `--ds-color-primary` n'existe pas dans `@weda/design-system` (seuls `--ds-color-primary-a-10`,
  `--ds-color-primary-600`… existent). Les usages historiques du module MSS passaient grâce à un repli
  (`var(--ds-color-primary, #…)`). Sans repli, la propriété tombe : le fond devient transparent, la
  bordure et la couleur disparaissent. Le texte blanc d'un avatar devient invisible sur fond blanc. Le build et ESLint ne le voient pas.
- **Consigne** : pour une couleur de marque, prendre un jeton **sémantique** qui existe
  (`libs/design-system/src/tokens/variables/semantic/_colors.scss`) :
  - fond : `--ds-color-background-brand-strong` ;
  - texte : `--ds-color-text-brand`, `--ds-color-text-inverse` ;
  - bordure : `--ds-color-border-brand-strong` ;
  - icône : `--ds-color-icon-brand` ;
  - focus : `--ds-color-border-focus`.

  Avant d'écrire un `var(--ds-…)`, vérifier qu'il est défini (`grep -rn -- "--ds-color-xxx:"` dans
  `libs/design-system/src/tokens`). Ne pas poser de repli.
  Dans MSS, `libs/mss/src/design-tokens.spec.ts` refuse tout jeton inconnu, même avec repli.
  Il n’y a plus de liste d’attente. Un second test refuse les couleurs hexadécimales et les appels
  à `rgba()` dans toutes les feuilles SCSS du module. Utiliser les jetons Weda pour les ombres aussi.
  Pour un état désactivé, comparer dans le navigateur les couleurs calculées avec le fond du parent et
  l’état disponible. Si les fonds sont identiques, distinguer la commande par un contour sans changer
  ses dimensions. Vérifier aussi les états actifs sur les barres d’outils (task-550).
- **Origine** : refonte du sélecteur de messagerie weda2 d'après Stitch (2026-10-30), constatée par
  l'humain sur capture. L'avatar d'initiales était invisible, la boîte ouverte n'avait ni barre ni
  coche colorées. task-549 (108 usages de 32 jetons absents dans la vue mail, test vu rouge).
  task-550 (113 usages, dont cinq toasts avec `--ds-color-background-danger-strong`). Avec un texte blanc,
  vérifier le contraste du fond dans le navigateur. Le rouge `--ds-color-background-error-strong` donne 3,84:1,
  le rouge `--ds-color-action-destructive-hover` donne 7,46:1.
  task-558 (31 usages, dont `--ds-spacing-md` et `--ds-space-sm`). Pour préserver les espacements,
  vérifier la valeur en pixels de chaque jeton de marge ou de grille. Contrôler aussi les traits de signal
  au survol et au minimum d’opacité d’une animation. Ambre 700 sur fond de survol gris donne 2,95:1.
  task-551 (170 usages de 28 noms, dont `--ds-color-primary-contrast`). Mesurer chaque signal sur
  les quatre fonds de ligne avec les couleurs compilées. Sur la sélection, warning-600 donne 1,33:1
  et error-600 donne 2,58:1, sous le seuil de 3:1. L’anneau emploie warning-800 et error-700 opaques.
  task-560 (72 usages, dont `--ds-color-bg-primary`, `--ds-color-primary-border` et
  `--ds-color-primary-light-hover`). Pour une barre de sélection vert clair, mesurer aussi le contraste
  avec son bord. Dans Contacts, le liseré `--ds-color-text-success` donne 8,72:1 contre le vert.
  task-559 (89 usages dans le journal, dont `--ds-danger`, `--ds-success` et `--ds-primary-hover`).
  Vérifier aussi un bouton actif sous le pointeur. Le sélecteur `:hover` seul peut prendre le pas sur
  le texte inversé et donner la même couleur au texte et au fond. Réserver ce survol aux boutons
  inactifs ou prévoir le couple de couleurs pour les deux états réunis.
  task-561 (67 usages, dont `--ds-color-accent-subtle`, `--ds-color-bg-tertiary` et
  `--ds-color-success-light`). Comparer le remplissage d’une jauge à sa piste, y compris au seuil
  critique. Sur `background-muted`, `error-700` atteint 4,07:1 pour le trait. Pour le texte,
  employer `text-error`.
- **Occurrences** : 8

### fuseau-fige-sous-vmthreads — `process.env.TZ` ne change pas le fuseau d'un test weda2
- **Règle** : convention projet (piège d'outillage, invisible au lint)
- **Repos** : `client-angular`
- **Piège** : le plugin Analog impose le pool Vitest `vmThreads`. Le fuseau du worker y est figé au
  démarrage : affecter `process.env.TZ = 'America/New_York'` dans un test n'a **aucun effet**
  (`new Date(2026, 9, 1)` reste minuit de Paris), alors que la même affectation fonctionne dans un
  `node -e`. Sur task-380, un test « en UTC−4 » était rouge sur le bug… parce que son résultat ne
  dépendait pas du fuseau ; une fois le correctif posé, il restait rouge sur le code juste.
- **Consigne** : un test de dates « en heure locale » juge la journée **du poste qui le joue** :
  bornes attendues construites par `new Date(a, m, j)` / `new Date(a, m, j, 23, 59, 59, 999)`, et
  pour « aujourd'hui », un instant proche de minuit local choisi selon le signe de
  `getTimezoneOffset()`. Il est rouge sur un calcul en UTC dès que le poste n'est pas en UTC (Paris :
  oui ; agent CI en UTC : non — la preuve se fait sur le poste). Ne jamais écrire un test qui
  dépend d'un `process.env.TZ` posé en cours de route.
- **Origine** : task-380 (/develop, ANG-61)
- **Occurrences** : 1

### url-d-api-jugee-par-son-extension — Une route d'API qui finit par un nom de fichier n'est pas un fichier statique
- **Règle** : convention projet (sécurité / authentification, invisible au lint)
- **Repos** : `client-angular` (le mobile n'a pas de filtre par extension)
- **Piège** : l'intercepteur d'authentification de weda2 ne posait pas le Bearer sur une URL dont le
  chemin finit par `.png`, `.jpg`, `.json`, `.mp3`… (`isAssetRequest`), même vers une origine de
  confiance. La route de téléchargement d'api-mail finit par le nom de la pièce, choisi par
  l'expéditeur : toute pièce jointe image partait sans jeton, 401, aperçu vide.
- **Consigne** : une requête vers une API de confiance se juge par son **origine et son chemin**,
  jamais par l'extension de son dernier segment. Toute route qui embarque une donnée de l'utilisateur
  (nom de fichier, objet, adresse) en fin de chemin doit être testée avec une valeur qui « ressemble »
  à un fichier statique (`scan.png`, `export.json`). Seuls `blob:`, `data:` et `file:` échappent
  toujours au jeton (`isBrowserLocalUrl`).
- **Second piège, dans le correctif lui-même** : `isApiRequest` compare une URL **relative** au seul
  chemin de l'origine de confiance. Avec api-mail à la racine (`https://localhost:7012`), **toute**
  URL relative en `/` « vise » api-mail. Le premier correctif, qui dispensait api-mail du test
  d'extension, l'a donc retiré aussi aux fichiers de l'application (`/assets/i18n/fr.json`) : weda2
  cassé dès l'authentification. **Une dérogation pour une origine se réserve aux URL absolues** de
  cette origine, et se teste avec la configuration réelle (origine à la racine), pas avec une
  origine fictive à chemin.
- **Preuve** : `auth-interceptor.utils.spec.ts` (« api-mail (trustedEndpoints) ») et
  `auth.interceptor.spec.ts` (« should add Bearer token to an api-mail image attachment ») : 6 rouges
  sur le code d'avant, verts après ; 2 681 tests weda2 verts.
- **Origine** : correction directe du 2026-11-09 (Seq, UID 15515, jeu `EmlFactory`)
- **Occurrences** : 1

### texte-recu-force-en-utf8 — Un texte reçu se décode dans son encodage réel avant d'être affiché
- **Règle** : convention projet (affichage, invisible au lint)
- **Repos** : les deux (weda2 : `decodeText` d'`attachment-preview.util.ts` ; mobile : `text-decoding.util.ts`, depuis task-535)
- **Piège** : l'aperçu d'une pièce `text/plain` relabellisait le blob en `text/plain;charset=utf-8`
  sans toucher aux octets. Un HPRIM de laboratoire, presque toujours en windows-1252, s'affichait
  avec un « � » à chaque accent. Forcer le **type** est une mesure de sécurité (task-368) ; forcer
  le **charset** sans décoder est un contresens.
- **Consigne** : un texte venu de l'extérieur se décode dans son encodage réel avant d'être affiché
  ou réencodé : `decodeText` (`attachment-preview.util.ts`), mêmes règles que `HprimReader`
  d'api-mail (préambule UTF-16 ou UTF-8, UTF-16 sans préambule, UTF-8 strict, sinon la page de codes
  où « é » domine : windows-1252, Mac Roman ou DOS 850). Jamais `blob.text()` sur un texte reçu : il
  lit en UTF-8 seul (récidive task-535, sur le mobile). Un HPRIM se reconnaît à l'extension `.hpm`,
  jamais à son type déclaré (`isHprimFileName`). Tout test d'affichage d'un texte reçu porte au moins
  une donnée **accentuée en windows-1252**.
  **Côté test** : un aperçu devenu asynchrone est refermé par l'effet de chargement du message si
  le test sélectionne le message et clique dans le même tick ; ouvrir le message d'abord
  (`TestBed.tick()`, requête de contenu soldée), comme l'interface.
- **Preuve** : `mail-detail.component.spec.ts` (« previews a windows-1252 HPRIM with its accents »),
  rouge sous mutation (`Pr�l�vement`), vert après ; `attachment-preview.util.spec.ts`
  (`decodeText`, `previewTextBlob`).
- **Origine** : correction directe du 2026-11-09 (capture humaine, `261109954185.hpm`, jeu `EmlFactory`) ; task-535 (mobile)
- **Occurrences** : 2

### formulaire-qui-lance-avant-son-bouton — Un formulaire de critères ne déclenche rien avant son bouton d'action
- **Règle** : convention projet (comportement, invisible au lint)
- **Repos** : les deux
- **Piège** : la barre de recherche de weda2 lançait une recherche à chaque puce cochée, puis
  offrait un second niveau « Recherche avancée » avec son propre bouton. Le médecin qui cochait
  « Non lus » puis « Pièces jointes » obtenait deux recherches et deux listes successives, dont une
  partielle, et ne savait plus quel bouton lançait quoi.
- **Consigne** : un formulaire qui compose des critères ne lance **rien** avant son bouton d'action
  (et Entrée, qui lui équivaut). Les puces, cases et champs ne font que remplir le brouillon.
  Fermer sans lancer (Échap, clic en dehors) **abandonne** le brouillon : le formulaire revient à
  l'instantané des critères de la recherche affichée, et rouvrir les montre. « Réinitialiser » vide
  le formulaire sans le fermer ni lancer. Les boutons d'action sont des `ds-button` du design
  system (avec `id`, cf. `ds-button-id-requis`), jamais des boutons stylés localement.
  **Côté test** : un test par entrée (puce, champ, Entrée, bouton) qui prouve qu'aucune requête
  ne part avant le bouton ; en e2e, compter les requêtes émises sur tout le parcours
  (`page.on('request')`) et exiger exactement une après « Lancer ».
  **Un champ qui désigne une personne** (« De », un destinataire) se **choisit parmi les
  contacts**, comme à la rédaction (`contactRecipientSuggestions`, favoris à l'entrée, recherche
  à partir de deux lettres dans un `switchMap`) : seule une adresse choisie, ou tapée en entier
  (`isWellFormedMailAddress`) puis Entrée, devient un critère. Le texte tapé sans choix n'est
  jamais envoyé, et un message invite à choisir. Demande humaine du 2026-11-11 (task-442).
- **Preuve** : `mail-search.component.spec.ts` (18 tests), 7 mutations rouges (un filtre lance,
  Lancer ne ferme pas, Entrée ne lance pas, Lancer toujours actif, Réinitialiser efface les
  résultats, fermer garde le brouillon, rouvrir vide le formulaire) ; `E2E-SEARCH-001` v2.
- **Origine** : task-442 (/develop, demande produit E023)
- **Occurrences** : 1

### Rafraîchissement des champs calculés par le serveur

- **Piège** — Ajouter seulement les nouveaux messages conserve l'ancienne ligne du fil avec son ancien compteur et son ancien état de lecture.
- **Consigne** — Quand une arrivée change un champ calculé par le serveur, relire aussi les lignes déjà chargées qu'elle affecte. En mode Conversation, relire la page dans le même budget de requêtes, respecter son ordre et transférer la sélection à la nouvelle ligne du fil. Vérifier le contexte à chaque réponse, y compris après enrichissement. Comparer les UID de la page par valeur. Un changement du nombre de non-lus recrée le tableau sans changer la page. Si la première lecture est annulée, les UID déjà reçus dans les métadonnées et encore absents de la page restent à charger.
- **Preuve** — Une réponse arrive dans un fil affiché. La liste montre une seule ligne, avec le compteur et le gras du serveur. Une réponse tardive ne remplace jamais une autre page. La lecture aboutit si seuls les non-lus changent et reprend après un changement de mode.
- **Origine** — task-545, revue anticipée B1
- **Occurrences** — 2

### liste-ordonnee-par-le-serveur — Un client affiche la réponse du serveur telle quelle, et en lit tous les signaux
- **Règle** : convention projet (fidélité au serveur, invisible au lint)
- **Repos** : les deux
- **Piège** : la recherche de weda2 ne gardait de la réponse que les `uids`. Elle rattachait chaque
  résultat par son UID **dans le dossier affiché** (un message d'Envoyés de même numéro devenait celui
  de la boîte), les affichait sous le titre du dossier, avec ses filtres Tous / Lus / Non lus qui
  **refiltraient** localement la réponse, paginait côté client les 50 premiers, et ignorait
  `isTruncated` (« il y en a d'autres »), `isDegraded` (« un moteur n'a pas répondu ») et le groupe de
  chaque résultat. Sur une erreur, l'ancienne liste restait à l'écran comme résultat de la nouvelle.
- **Consigne** :
  - une liste **ordonnée par le serveur** (résultats de recherche, pages servies) s'affiche dans son
    ordre : aucun tri, aucun filtre local ; un filtre d'écran devient un critère de la requête ;
  - chaque élément se rattache par **tout** son identifiant rendu (dossier **et** UID, `hits`), jamais
    par la partie qui suffit dans le cas courant ;
  - **tous** les signaux de la réponse sont lus et dits à l'écran : `isTruncated` (« N+ », « Voir
    plus », qui demande la page suivante au serveur), `isDegraded` (bandeau), le groupe de chaque
    résultat (parties titrées) ;
  - une erreur se dit, et vide la liste : jamais l'ancienne liste sous une nouvelle requête ;
  - côté test : un double de réponse porte ces signaux, et un test par signal le lit à l'écran ;
  - une page de clés **sur plusieurs dossiers**, relue dossier par dossier, se remet dans l'ordre
    des clés. Son test **entrelace** les dossiers (`INBOX`, `Patients`, `INBOX`). Si l'ordre de la
    réponse coïncide avec celui des lectures par dossier, une page non réordonnée reste verte
    (task-457, mutant WM4 d'abord survivant).
- **Preuve** : `mail-search-session.spec.ts`, `mail-list.search-mode.spec.ts` (task-445), rouges sous
  mutation (tri local, rattachement par le dossier affiché, panne non lue, « Voir plus » sur la
  première page, erreur qui garde la liste) ; `E2E-SEARCH-004` à `007`. « Pour moi » :
  `mail-state.service.handling.spec.ts` (weda2), `mail-state.for-me.spec.ts` (mobile), task-457.
- **Origine** : task-445 (campagne recherche du 2026-11-09, reprise de task-441)
- **Occurrences** : 2

### retrait-optimiste-dans-chaque-liste — Un « Annuler » remet l'élément dans chaque liste dont il l'a retiré
- **Règle** : convention projet (régression silencieuse, invisible au lint)
- **Repos** : les deux
- **Piège** : task-445 a ajouté une seconde liste (les résultats de recherche, `MailSearchSession`) à côté de la
  liste du dossier. `removeMailFromList` retire désormais le message des deux, mais `restoreMailsToList` (l'« Annuler »
  d'un glisser vers la Corbeille) ne le remet que dans la liste du dossier : en mode recherche, le message revient sur
  le serveur et reste absent des résultats jusqu'à la relance. Vu par la revue, pas par les tests (aucun ne passait
  par l'annulation en mode recherche).
- **Consigne** : quand une opération optimiste gagne une liste de plus (retrait, déplacement, marquage), son inverse
  (annulation, échec serveur, retour arrière) la gagne au même geste. Lister les paires `remove…`/`restore…`,
  `apply…`/`rollback…` du service avant d'ajouter une liste, et écrire un test par paire et par liste.
- **Origine** : task-445 (/review, suggestion non bloquante — correctif à porter par une task de suivi)
- **Occurrences** : 1

### surlignage-par-positions — Un surlignage se construit à partir de positions et de texte échappé
- **Règle** : convention projet (sécurité — injection, invisible au lint)
- **Repos** : les deux
- **Piège** : un extrait de recherche, un objet ou un corps de message vient d'un expéditeur externe. Le surligner en
  fabriquant une chaîne `…<mark>mot</mark>…` puis en la rendant par `[innerHTML]` réinterprète tout balisage qu'il
  contient : l'assainisseur d'Angular retire les gestionnaires (`onerror`) mais garde `<img>`, `<b>`, `<a>`. Le médecin
  voit alors un message déformé, et un contenu piégé franchit une étape de plus.
- **Consigne** :
  - un texte surligné se découpe en **segments** (`highlightSegments`, `core/utils/text-highlight.util.ts`) à partir
    de **positions** (celles du serveur, ou `findTermRanges` qui replie accents et casse), et le gabarit rend chaque
    segment comme du texte (`{{ }}`) dans un `<mark>` ou un `<span>` — jamais `[innerHTML]`, jamais
    `bypassSecurityTrustHtml` ;
  - dans un corps **HTML** reçu, seuls les **nœuds de texte** sont découpés, par les API du DOM d'un document inerte
    (`highlightHtml` : `DOMParser`, `createTreeWalker`, `createElement('mark')`), hors `script` / `style` ; le balisage
    reçu n'est jamais réécrit par expression régulière ;
  - le test d'un surlignage porte toujours un texte qui contient du balisage (`<img onerror>`, `<b>`) et exige qu'il
    s'affiche comme du texte.
  - un HTML repassé par `DOMParser` se rend **dans sa forme d'origine** : un document complet reste un document (son
    doctype d'origine, jamais un doctype ajouté, qui changerait le mode de rendu) ; un fragment reste un fragment
    (`head.innerHTML` remis devant, `body.outerHTML` si le fragment portait un `<body>` à attributs), car c'est son
    hôte qui l'enveloppe (doctype, `charset`, `<base target="_blank">`). `body.innerHTML` seul perd un `<style>` placé en
    tête du fragment ; `documentElement.outerHTML` sur un fragment perd l'enveloppe de l'hôte. Le test met le `<style>`
    **en tête** du fragment (revue de task-446, CHANGES REQUESTED, puis reprise). **Le test de forme est celui de
    l'hôte, au caractère près** (une seule définition partagée) : sinon un `<html><body>` sans `<head>` sort de
    l'enveloppe de l'hôte dès qu'on le retravaille (2ᵉ revue de task-446).
    Piège connu, antérieur : le test de l'hôte `/<head[^>]*>/i` reconnaît aussi `<header>` (un fragment qui en contient
    n'est jamais enveloppé) — à resserrer en `/<head[\s>]/i` par une task de suivi, aux deux endroits à la fois.
- **Preuve** : `text-highlight.util.spec.ts`, `mail-list.search-mode.spec.ts` (« un extrait qui contient du balisage
  s'affiche comme du texte »), `mail-detail.search-highlight.spec.ts`, `mail-body.component.spec.ts` ; rouges sous la
  mutation `[innerHTML]` (N7).
- **Origine** : task-446 (/develop, prévention demandée par la DOD)
- **Occurrences** : 1 (préventif)

### suggestions-de-saisie-choisies-visibles — Une suggestion ne se choisit que visible, et pour le texte qui l'a demandée
- **Règle** : convention projet (identito-vigilance, traçabilité) ; invisible au lint.
- **Repos** : client-angular, client-mobile
- **Piège** (revue de task-449, CHANGES REQUESTED) : la barre de recherche désignait une suggestion au clavier ;
  Échap fermait la liste sans effacer la désignation, et Entrée — pour lancer une recherche ordinaire — **ouvrait le
  patient désigné**, consultation tracée au journal. Même famille : pendant la pause de frappe, la réponse du texte
  précédent restait affichée et désignable (`bern` pendant qu'on tape `bernx`).
- **Consigne** :
  - **une seule règle, portée par l'état des suggestions** (3ᵉ revue de task-449) : liste **fermée** = aucune
    demande au serveur (une réponse qui nomme un patient est tracée), rien d'affiché, rien de désigné, rien de
    choisissable ; tous les chemins de fermeture passent par la même méthode. Les correctifs chemin par chemin (Échap,
    champs du formulaire, retour d'un mail) ont produit un défaut nouveau à chaque revue ;
  - seul un **clic principal sans touche de modification** choisit, **au `click`** (le `mousedown` ne fait que
    `preventDefault()` pour garder le focus de la barre) : un clic droit ou molette n'ouvre rien, un Ctrl+clic ou Cmd+clic
    sur macOS (menu contextuel, `button === 0` avec `ctrlKey`) non plus, et appuyer puis glisser hors de l'entrée renonce
    (4ᵉ revue de task-449, B2 — le seul filtre `button !== 0` au `mousedown` laissait passer les deux) ;
  - flèches et Entrée-sur-désignation n'agissent que **liste ouverte** ; fermer la liste (Échap, clic ailleurs, choix)
    remet la désignation à « aucune » ;
  - une réponse asynchrone porte le **texte qui l'a demandée**, et ne s'affiche (ni ne se désigne) que si c'est encore
    le texte de la barre ;
  - les **autres champs** d'un formulaire qui héberge la liste ont leur propre gestionnaire de touches (Entrée =
    lancer) : ils ne choisissent jamais la suggestion de la barre (2ᵉ revue de task-449, B2) ;
  - tout chemin qui **remet** le texte de la barre (Échap, « Fermer la recherche », rejeu) remet les suggestions au
    même texte (B3) ;
  - pas de `distinctUntilChanged` après un `debounceTime` quand la réponse est effacée de façon synchrone : le même
    texte retapé ne redemanderait rien ;
  - le test joue la séquence du médecin (↓, Échap, Entrée ; taper, retaper) et affirme qu'**aucun** choix n'a eu lieu
    (ni navigation ni recherche lancée) ;
  - quand Entrée choisit la **première** ligne (liste de choix d'une saisie : tags), l'élément qui porte **exactement**
    le texte tapé (même clé : casse, accents, espaces) est cette première ligne. Sinon Entrée pose un autre élément que
    celui tapé (« imp » → « Important » posé alors que « Imp » existe ; revue de task-486, B2) ;
  - et quand le texte tapé désigne un élément **exclu** de la liste (déjà posé, déjà choisi), **aucune** ligne n'est
    désignée d'office : Entrée referme sans rien poser. Sinon la première ligne restante — un autre élément — est posée
    (message portant « Urgent », « urgent » + Entrée → « Très urgent » posé ; 2ᵉ revue de task-486, B2 revenu). Le
    test met dans la liste un élément qui **contient** le texte, pas seulement l'élément exclu ;
  - depuis « aucune ligne désignée » (index −1), la flèche haut désigne la **dernière** ligne : `(−1 − 1 + n) % n`
    désigne l'avant-dernière (task-486, S1) ;
  - une saisie qui envoie au serveur **montre son refus** (le `detail` du ProblemDetails, `mapProblemDetailsToMessage`)
    sous le champ, ignore un second envoi pendant le premier, et n'envoie rien pour un élément déjà présent (puce en
    double sinon) — task-486, B3 (weda2 : refus jamais affiché).
- **Preuve** : `mail-search.suggestions.spec.ts` (« après Échap… », « pendant la frappe… », « retaper le même
  texte… »), rouges sur le code d'avant ; `mail-tag.component.spec.ts` et `mail-detail.component.spec.ts` (task-486,
  « Entrée pose le tag qui porte exactement le nom saisi », « la flèche haut… », « affiche le refus du serveur… »),
  rouges sous mutation.
- **Origine** : task-449 (/review, B1, S2, S3 ; 2ᵉ revue B2, B3 ; 3ᵉ revue B4, B5) ; task-486 (revue anticipée, B2, B3,
  S1 ; 2ᵉ revue, B2 revenu : l'élément exclu)
- **Occurrences** : 5

### etat-asynchrone-onpush-en-signal — Un état posé après un `await` dans un composant OnPush est un signal
- **Règle** : convention projet (invisible au lint et au build)
- **Repos** : les deux
- **Piège** : sur task-459, « Voir la réponse » (mobile, `OnPush`) passait `opening = true` au clic, puis
  `opening = false` dans le `finally`, après des `await`. Aucun événement ne suit cette fin : la vue n'est jamais
  revérifiée, et le bouton reste désactivé alors que l'avis dit « Réessayez dans un instant ». Le test passait : il ne
  rendait pas la page entre le clic et la fin, donc ne voyait jamais l'état intermédiaire.
- **Consigne** : dans un composant `OnPush`, tout état modifié après un `await` (chargement, ouverture, avis) est un
  `signal()` (ou `markForCheck()`), jamais un champ simple. Le test rend la vue **juste après le geste** (état
  intermédiaire constaté), puis après la fin.
- **Preuve** : `mail-detail.reply-banner.spec.ts` (« rend « Voir la réponse » de nouveau actif… »), rouge sur le champ
  simple, vert avec le signal.
- **Origine** : task-459 (revue anticipée, S4)
- **Occurrences** : 1

### spec-qui-lit-une-ligne-de-liste-cible-l-objet — Un spec lit l'élément visé, jamais une ligne entière dont le rendu dépend de la date
- **Règle** : convention projet (rouge différé, invisible le jour de l'écriture)
- **Repos** : les deux
- **Piège** : sur task-456 (reprise 1), 9 specs de `mail-list` (`tag-view`, et `search-mode` de task-445) sont passés au
  rouge sans changement de code. Les données de test portaient une date d'envoi figée (2026-11-10). Une semaine plus
  tard, la ligne affichait « 10/11/26 » dans le même élément que l'objet, et l'expression régulière qui lisait la ligne
  entière trouvait « INBOX 910 » au lieu de « INBOX 9 ».
- **Consigne** : un helper de spec qui lit une ligne de liste cible l'élément voulu (`.mail-subject-text`,
  `data-testid`), jamais le texte complet de la ligne. Une date d'envoi de jeu de test est relative à l'horloge (ou
  l'horloge est figée), jamais un littéral qui vieillit.
- **Preuve** : les 9 specs, rouges le 2026-11-17 sur la ligne entière, verts en ciblant `.mail-subject-text`.
- **Récidive (task-498, revue anticipée B5)** : l'anneau calcule désormais l'ancienneté à partir de l'horloge
  (`MSS_CLOCK` weda2, `CLOCK` mobile). Deux specs existants (`mail-ring-panel`, `mail-detail.ring`) montaient le
  composant avec `arrivalDate: '2026-11-26…'` sans figer l'horloge : verts le jour de l'écriture, rouges à partir du
  2026-12-10 (la boucle passe « en retard » et le libellé change). **Corollaire** : quand un composant se met à lire
  l'horloge, chercher (`grep` sur son sélecteur et ses hôtes) **tous** les specs qui le rendent, y compris les specs
  d'autres composants qui l'embarquent, et figer l'horloge dans chacun ; le prouver en avançant l'horloge de
  quelques semaines dans un essai jetable.
- **Origine** : task-456 (reprise 1, weda2) ; task-498 (revue anticipée, weda2)
- **Occurrences** : 2

### liste-multi-dossiers-cle-dossier-uid — Une liste qui mêle les dossiers se fusionne, se suit et se dédoublonne par (dossier, UID)
- **Règle** : convention projet (défaut latent, invisible tant qu'une liste ne montre qu'un dossier)
- **Repos** : les deux
- **Piège** : sur task-462, « À traiter » montre en tête les envois revenus (« Sans réponse ») : Envoyés/1 côtoie Boîte
  de réception/1. weda2 refusionnait la page relue après enrichissement **par UID seul** (`enrichedMap.get(m.uid)`) :
  l'envoi était écrasé par le message reçu de même UID, et la clé de suivi `@for` (dossier + UID) se retrouvait dupliquée
  (`NG0955`). Même fusion dans le rafraîchissement du dossier, et un dédoublonnage par UID seul dans la restauration
  après « Annuler ». « Pour moi » (task-457), qui mêle aussi les dossiers, y était déjà exposé. Ensuite, la ligne de
  l'envoi restait un squelette « en cours d'analyse » : un envoi n'est jamais enrichi dans la Boîte de réception.
- **Consigne** : toute `Map`, tout `Set`, toute fusion ou tout dédoublonnage de messages se clé par
  `mailKeyString` (weda2) ou `isSameMail` / `mailKey` (mobile), jamais par `uid` seul (task-371 : les UID repartent à 1
  dans chaque dossier). Une ligne venue d'un autre dossier que celui de la liste ne dépend pas d'un état calculé pour
  ce dossier (enrichissement, compteurs). Un spec de liste mélange au moins deux messages de même UID dans deux dossiers.
- **Preuve** : E2E-FOLLOWUP-001 weda2 rouge (marque absente), vert après correction ; specs `mail-list` (fusion) et
  `mail-header.follow-up` (squelette) vus rouges par mutation (W13, W14). Ces preuves sont parties avec task-462,
  annulée le 2026-11-21. Les preuves actuelles sont deux specs vus rouges sur `develop`, le 2026-11-21 :
  `mail-list.component.spec.ts` « l'analyse d'un dossier ne remplace jamais la ligne d'un autre dossier de même UID »
  et `mail-state.service.spec.ts` « restoreMailsToList remet le message même si un autre dossier a un message de même
  UID ».
- **Contrôle mécanique** (agents/develop.md, §Q 2b) : une `Map`, un `Set`, un `.has(…)` ou un `.get(…)` ajouté sur
  `.uid` seul est relevé, et réécrit avec `mailKeyString`.
- **Piège de test** : dans `mail-list.component.spec.ts`, l'état est un double dont `pagedUids()` rend `[]`. L'analyse
  y filtre tout, et un test de fusion passe sans rien fusionner. Un test de fusion donne d'abord au double les UID de
  la page.
- **Origine** : task-462 (/develop, banc e2e weda2 ; revue anticipée, passage 1)
- **Occurrences** : 2 (task-462, revue anticipée — la liste mobile suivait encore ses lignes et la ligne ouverte par
  `mail.uid` ; et la relecture après une relance n'appliquait pas le rappel relu à la ligne, ni sur mobile ni sur weda2.
  La consigne avait été écrite pour weda2 seul, le jour même : un défaut trouvé dans un client se cherche aussitôt dans
  l'autre)
  — puis 3 (2026-11-21, correction directe demandée par l'humain : l'annulation de task-462 avait retiré les
  correctifs de weda2. « Pour moi » (task-457) remplaçait Patients/1 par INBOX/1 quand une analyse d'INBOX finissait
  après le passage à « Pour moi », et « Annuler » une suppression ne remettait pas INBOX/7 si Patients/7 était listé.
  Un correctif retiré avec une task annulée laisse revenir le défaut : il faut le relever avant l'annulation)
  — puis 4 (task-545, passe qualité du 19 décembre 2026). Une fusion déplacée avec le rafraîchissement du mode Liste
  utilisait encore l'UID seul. Le contrôle mécanique porte aussi sur les lignes déplacées.

### abonnement-resilie-a-la-desactivation — Un abonnement lancé à chaque activation est résilié à chaque désactivation
- **Règle** : convention projet (défaut invisible au lint et aux tests de rendu)
- **Repos** : les deux
- **Piège** : constat humain du 2026-11-21 : la jauge d'actualisation de weda2 annonçait 30 s et passait à 0 en 5 s.
  `mail-folder-item` lançait un `interval(1000)` à chaque sélection du dossier, et sa « désactivation » ne faisait que
  lever un drapeau (`timerRunning = false`). L'abonnement ne tombait qu'à la destruction de la ligne, qui n'arrive pas :
  à chaque retour sur le dossier, une minuterie de plus, et les anciennes repartaient avec le drapeau. Après 5 retours,
  6 décomptes par seconde.
- **Consigne** :
  - un `interval(` / `timer(` / `fromEvent(` souscrit **ailleurs qu'à l'initialisation** (sélection, `ngOnChanges`,
    clic) garde sa `Subscription` et la résilie à la désactivation. Un drapeau qui fait « ignorer » les ticks ne suffit
    jamais ;
  - mieux : une seule horloge par écran, tenue par l'écran (ou son état), que les lignes **lisent**. Une ligne de liste
    n'arme pas de minuterie ;
  - un indicateur qui annonce une échéance (« dans 30 s ») lit l'échéance de l'action réelle, pas une copie de son
    intervalle.
- **Contrôle mécanique** (agents/develop.md, §Q 2b) : chaque `interval(` / `timer(` ajouté est relu. Il est soit appelé
  une fois à l'initialisation avec `takeUntilDestroyed`, soit gardé et résilié à la désactivation.
- **Preuve** : `mail-folder-item.component.spec.ts`, « après cinq allers-retours sur le dossier, la jauge perd une
  seconde par seconde » : rouge sur le code d'avant (24 au lieu de 29), vert après.
- **Origine** : task-491 (/develop, constat humain)
- **Occurrences** : 1

### dossier-cherche-dans-l-arbre — Un dossier se cherche dans l'arbre, jamais au seul premier niveau
- **Règle** : convention projet (défaut invisible au lint, et aux tests dont les dossiers sont à plat)
- **Repos** : les deux
- **Piège** : le serveur rend les dossiers en **arbre** (`folder.folders`, `ImapHelper.BuildFolderHierarchy`) et pose
  ses compteurs sur chaque nœud. task-492 cherchait le dossier affiché par `folders().find((f) => f.path === path)` :
  dans un sous-dossier (« Patients/Dupont »), rien n'était trouvé, la puce « À traiter » n'avait pas de nombre et n'était
  jamais masquée. Tous les specs étaient verts : leurs dossiers étaient au premier niveau.
- **Consigne** :
  - chercher un dossier par son chemin avec `findFolderByPath` (`core/utils/folder-tree.util.ts`, dans chaque client),
    jamais `folders().find` sur un chemin quelconque. `find` au premier niveau ne vaut que pour la Boîte de réception ;
  - un spec qui lit une donnée d'un dossier a au moins un cas de **sous-dossier**.
- **Dette soldée par task-649** : les deux derniers sites (dossier source d'un glisser dans weda2, Corbeille du message ouvert
  sur mobile) passent par `findFolderByPath`.
- **Geste « Traité » sur mobile** — `ringFolderType` conserve le type du parent exclu quand le serveur classe son
  enfant comme personnel. Tester aussi un sous-dossier ordinaire où le geste reste disponible.
- **Contrôle mécanique** : `git diff … -- '*.ts' ':!*.spec.ts' | grep -nE "^\+.*folders\(\)\.find\(\(f\) => f\.path ==="`.
- **Preuve** : `mail-list.chip-counters.spec.ts` (weda2) et `inbox.page.chip-counters.spec.ts` (mobile), cas « B1 —
  sous-dossier » : rouges sur le code revu, verts avec `findFolderByPath`. Dans `mail-detail.ring.spec.ts`,
  l'ancienne recherche rend le geste à tort dans Sent/X, Drafts/X et Trash/X. Patients/X vérifie le cas autorisé.
- **Origine** : task-492 (/review --code, B1), task-544 (/review --code, B1)
- **Occurrences** : 2

### icone-a-sa-taille-native — Une icône s'affiche à la taille de sa grille, sinon elle est floue
- **Règle** : convention projet (défaut visuel, invisible au lint et aux tests)
- **Repos** : client-angular
- **Piège** : les SVG de weda2 (`apps/weda2/src/assets/icons/lib/…`) sont dessinés sur une grille de 24 px, traits de
  2 px calés sur le pixel. Les filtres de la liste (2026-11-22) les affichaient en `ds-icon size="sm"` (20 px) : réduction
  à 83 %, traits de 1,67 px, bords entre deux pixels, rendu flou. Constaté par l'humain sur capture.
- **Consigne** : `ds-icon` en `size="md"` (24 px) ou `xl` (48 px), les seules tailles entières de la grille. Pour une
  rangée compacte, réduire la marge du conteneur, pas l'icône. `xs` (16) et `sm` (20) ne valent que pour une icône
  dessinée sur cette grille-là.
- **Preuve** : `mail-list.chip-counters.spec.ts`, « les filtres … sont des icônes » : la taille `md` y est vérifiée.
- **Origine** : filtres en icônes de la liste (2026-11-22, demande directe de l'humain)
- **Occurrences** : 1

### actions-au-survol-masquent-ce-qu-elles-recouvrent — Des actions posées en absolu au survol masquent ce qu'elles recouvrent
- **Règle** : convention projet (défaut visuel, invisible au lint et aux tests jsdom)
- **Repos** : client-angular, client-mobile
- **Piège** : dans une ligne de la liste (weda2, `mail-header`), les actions du survol (répondre, traité, supprimer,
  lu/non lu, signaler) sont posées en `position: absolute` sur la fin de la ligne, avec 2 px entre deux boutons. Seule la
  date était effacée au survol : la pastille d'initiales de la personne attribuée (task-457) et la pastille « Traité »
  (task-454), ajoutées plus tard dans cette zone, restaient dessous et se voyaient entre « Supprimer » et « Lu / non
  lu ». Constaté par l'humain sur capture, le 2026-11-22.
- **Consigne** : tout élément ajouté dans la zone que recouvrent des actions au survol rejoint la règle qui l'efface
  (`.mail-header:hover …` : `opacity: 0`, `pointer-events: none`). Ne pas rendre la barre opaque : les lignes
  sélectionnées ou non lues ont un fond translucide qui remplace celui du survol, une barre opaque y ferait une tache.
- **Preuve** : aucune automatique (style au survol, hors de portée de jsdom) ; vérification à l'écran par l'humain.
- **Origine** : recette de task-492 (2026-11-22, demande directe de l'humain)
- **Occurrences** : 1

### filtre-retenu-jamais-sur-une-vue-vide-muette — Un filtre retenu ne mène jamais à une liste vide sans repli
- **Règle** : convention projet (défaut fonctionnel, invisible au lint)
- **Repos** : les deux
- **Piège** : task-492 ramenait une vue sur « Tous » quand sa puce « À traiter » comptait 0, mais laissait sans repli
  une vue dont le compteur était « inconnu » (combinaison de tags). L'humain a combiné « Important » + « Biologie » :
  la vue est partie sur le filtre retenu « À traiter », sans aucun message à traiter, et a affiché une liste vide alors
  que 18 messages portaient les deux tags.
- **Consigne** : quand un filtre est réappliqué d'un réglage ou d'une session précédente, son nombre doit être connu
  avant de décider ; s'il n'est pas dans la liste des dossiers, le total que le serveur rend avec la page filtrée en
  tient lieu. « Inconnu » ne vaut jamais « on garde le filtre ».
- **Preuve** : `mail-list.chip-counters.spec.ts` (weda2) et `inbox.page.chip-counters.spec.ts` (mobile), « combinaison
  sur « À traiter » … rien à traiter » : rouges sur le code de task-492, verts après.
- **Origine** : retouche de task-492 (2026-11-22, constat de l'humain en recette)
- **Occurrences** : 1

### drapeaux-serveur-combinables — Deux drapeaux d'état que le serveur peut servir ensemble se testent ensemble
- **Règle** : convention projet (défaut fonctionnel, invisible au lint)
- **Repos** : les deux
- **Piège** : task-497, l'anneau mobile testait `handling.isHandled` avant `handling.isToHandle`. Le serveur sert
  `{ isToHandle: true, isHandled: true }` quand un compte rendu à acquitter garde le message « à traiter » après un
  « Traité » (analyse tardive, action posée après « Résolu ») : l'anneau restait fermé sur un message à traiter. weda2,
  qui testait l'autre drapeau d'abord, était juste.
- **Consigne** : avant de brancher sur un drapeau du contrat, lire la règle serveur qui le calcule (`MailHandlingRule`
  pour « traité / à traiter ») et écrire le test de la combinaison des deux drapeaux à vrai. Ne pas déduire côté client
  ce que le contrat sert déjà (ex. `isTracked` d'un document, plutôt qu'une heuristique sur les compteurs).
  Pour les styles, vérifier aussi les classes cumulées. Une mention de suivi neutre ne doit pas
  effacer la gravité sur les puces. Monter le panneau et sa confirmation avec chaque gravité.
  Dans Vitest, injecter les feuilles Sass compilées pour lire les propriétés personnalisées
  de ces états et retirer la feuille après le test.
- **Preuve** : `treatment-ring.util.spec.ts` (mobile), cas « à traiter et traité » : rouge sur le code d'avant la reprise.
- **Origine** : task-497, revue anticipée passage 1 (B1, S2), task-551, revue anticipée passage 1 (B1, B2)
- **Occurrences** : 2

### page-hote-ne-renvoie-pas-sa-copie — Une page hôte ne renvoie jamais au composant sa copie périmée d'un objet
- **Règle** : convention projet (défaut fonctionnel, invisible au lint)
- **Repos** : les deux
- **Piège** : task-497, la page de détail mobile fusionnait le patch d'un évènement en direct dans **sa** copie du
  message, jamais mise à jour par le traitement, l'attribution ni la lecture faits dans le composant, et la renvoyait
  au composant : le détail revenait à l'ancien « traité », à l'ancien « À traiter par » et à « non lu ».
- **Consigne** : un évènement qui modifie un objet tenu par un composant se fusionne **dans ce composant**, sur son
  état courant ; la page hôte se limite à recharger ce que le composant ne tient pas (le contenu). Même règle pour tout
  nouvel abonnement d'une page à un flux en direct.
- **Preuve** : `mail-detail.ring.spec.ts` et `mail-detail.page.spec.ts` (mobile) : mutations rouges de la reprise 1.
- **Origine** : task-497, revue anticipée passage 1 (B3)
- **Occurrences** : 1

### bloc-en-tete-de-lecture — Un nouveau bloc d'action ne s'ajoute pas en tête de la lecture d'un message (weda2)
- **Règle** : convention projet (décision d'ergonomie, invisible au lint)
- **Repos** : client-angular
- **Piège** : task-497 a posé le bloc de l'anneau (anneau, étapes, boutons d'acquittement) en tête de la zone de
  lecture, et en a retiré la section d'acquittement du panneau « Actions & dossier ». La revue de design avait jugé le
  bloc seul ; l'humain, sur la lecture assemblée, l'a trouvé trop lourd : le contenu du message descendait d'autant.
- **Consigne** : sur weda2, ce qui sert à **agir** sur un message (acquitter, traiter, rattacher, étiqueter) va dans
  une section du panneau « Actions & dossier » (`SidePanelSectionKey`), avec son icône de rail, sa pastille quand une
  action est attendue et, au besoin, une puce de l'en-tête qui ouvre la section. La zone de lecture ne porte que le
  contenu et les alertes sur le message lui-même. Un bloc en tête de lecture demande une décision humaine écrite dans
  la task.
- **Preuve** : `mail-detail.side-panel.spec.ts` (section « Traitement » en premier, bloc absent de la lecture) et
  E2E-DETAIL-004 v2.
- **Origine** : task-497, décision humaine au HAG (reprise 2)
- **Occurrences** : 1

### demande-d-ouverture-liee-a-son-objet — Une demande « ouvre X au prochain affichage » désigne son objet et attend qu'il soit prêt
- **Règle** : convention projet (course entre effets Angular, invisible au lint)
- **Repos** : les deux
- **Piège** : task-497, l'avis « reste à acquitter » posait `requestedSidePanel = 'ring'` puis sélectionnait un autre
  message dans le même tour. L'effet du détail consommait la demande et dépliait le panneau ; le `resetKey` du nouveau
  message, appliqué ensuite (effets de la vue parente avant ceux du composant enfant), le repliait en lecture étroite.
  La demande était perdue. Le test unitaire posait la demande sur le message déjà affiché : vert qui ment.
- **Consigne** : une demande d'ouverture différée (section, pièce, onglet) porte la **clé de l'objet** visé, et n'est
  consommée que quand cet objet est affiché **et** chargé — jamais dans le tour qui change d'objet. Son test joue le vrai
  enchaînement : demande et changement d'objet dans le même tour.
- **Preuve** : `mail-detail.side-panel.spec.ts` (B5) ; mutations B5a à B5c de la reprise 3.
- **Origine** : task-497, revue anticipée passage 4 (B5)
- **Occurrences** : 1

### mesure-composant-ionic-apres-hydratation — Un test qui mesure un composant Ionic attend son hydratation
- **Règle** : convention projet (test instable selon l'ordre de la suite, invisible au lint)
- **Repos** : client-mobile
- **Piège** : task-500, `mail-header.ring-badges.spec.ts` mesurait `ion-badge` (`getBoundingClientRect`) juste après
  le rendu : vert seul (25/25, deux fois), rouge en suite complète (largeur 0) — l'hydratation du composant Ionic est
  asynchrone et dépend de ce qui a tourné avant.
- **Consigne** : avant de mesurer un composant `ion-*`, attendre `customElements.whenDefined('ion-…')` puis
  `el.componentOnReady?.()`, **chacun borné** (`Promise.race` avec ~1 s : un sous-ensemble de specs peut ne jamais
  définir le composant, et l'attente ne se résoudrait pas — constaté à la reprise 1), puis une frame. Un test de mise
  en page se juge sur la suite complète **et** en ciblé.
- **Preuve** : `mail-header.ring-badges.spec.ts` (« ne masquent pas le badge ⚠ ») vert sur deux suites complètes.
- **Origine** : task-500, /develop
- **Occurrences** : 1

### glyphe-de-tete-cale-sur-le-titre — Retirer un élément d'une ligne de liste oblige à revoir l'alignement de ce qui la borde
- **Règle** : convention projet (mise en page, invisible au lint et aux tests jsdom)
- **Repos** : client-angular (weda2) ; vaut pour toute ligne de liste
- **Piège** : task-500 a retiré « MESSAGE » / « COURRIER » et l'uid de la ligne 1 de weda2. Celle-ci est restée, vide à
  gauche, avec la date à droite. L'anneau, calé en dur sur cette ligne (`margin-top: 2px`), flottait 13 px au-dessus du
  titre. Revue et e2e n'ont rien vu : aucun test ne mesurait la géométrie. Constaté par l'humain en recette.
- **Consigne** : quand une US vide ou retire un élément d'une ligne de liste, relire ce qui se cale dessus (anneau,
  initiale, case, chevron). Exprimer le calage en variables CSS qui nomment la relation (hauteur de ligne, écart,
  demi-ligne de titre), jamais en décalage magique. Prouver l'alignement par une **mesure e2e**
  (`getBoundingClientRect`, tolérance de quelques px) : jsdom ne calcule aucune mise en page.
- **Preuve** : RING-005 (weda2) affirme « le centre de l'anneau est sur l'axe de la première ligne du titre (± 3 px) ».
- **Corollaire (R2)** : une ligne qui n'a plus rien à porter ne se rend pas ; ce qu'elle portait à droite (date, actions)
  remonte sur la ligne suivante sans recouvrir ses contrôles (le chevron reste hors de la zone des actions).
- **Origine** : recette task-500 (2026-11-27)
- **Occurrences** : 1

### date-serveur-sans-fuseau — Une date servie par api-mail se lit par `serverInstant`, jamais par `new Date(chaîne)`
- **Règle** : convention projet (calcul de date, invisible au lint et aux tests à dates en `Z`)
- **Repos** : client-angular (weda2), client-mobile ; vaut pour les helpers e2e des deux clients
- **Piège** : api-mail stocke `ArrivalDate` / `SentDate` en `timestamp without time zone` (instant UTC) et les sert
  **sans `Z`** (`"2026-11-19T23:50:00"`). `new Date(chaîne)` lit une date-heure sans fuseau en **heure locale** : à
  Paris, une à deux heures trop tôt. Sur task-498, le compteur « J+N » avait un jour de trop entre minuit local et
  minuit UTC, et « H+N » une heure de trop à toute heure. Les tests unitaires étaient verts : leurs jeux d'essai
  portaient des dates `toISOString()`, avec `Z`. Seul `/e2e`, joué à 00 h 50, l'a vu.
- **Consigne** : un calcul sur une date du serveur la lit par `serverInstant()` (`core/utils/server-date.util.ts`,
  dans chaque client : chaîne sans fuseau lue en UTC, `Z` ou décalage inchangés). Un test de ce calcul sert au moins
  une date **sous la forme qu'api-mail rend** (`instant.toISOString().slice(0, 19)`), construite depuis une heure
  locale proche de minuit : rouge sur un poste hors UTC (`fuseau-fige-sous-vmthreads`). Un helper e2e qui recalcule
  une prémisse depuis une date servie applique la même lecture.
- **Origine** : `/e2e` task-498 (E2E-RING-004 mobile, 2026-11-28), reprise 2 B-E1
- **Occurrences** : 1

### copies-d-un-message — Un état écrit par Message-ID se reporte sur toutes les copies affichées, et rien de plus
- **Règle** : convention projet (état local des listes, invisible au lint)
- **Repos** : client-angular (weda2), client-mobile
- **Piège** (task-501, revue anticipée B1 et B2) : un message que la boîte s'adresse existe en Boîte de réception et dans
  Envoyés, sous le même Message-ID. L'état de traitement s'écrit côté serveur pour le Message-ID.
  - Ne corriger que la copie visée laissait la ligne de la Boîte de réception périmée : c'est le bug de recette.
  - Le premier correctif posait aussi `isRead: true` sur toutes les copies, alors que le serveur ne marquait lue que
    la copie visée : l'écran mentait au rechargement suivant.
  - Les copies se cherchaient dans la liste, la recherche et le message ouvert. Aucun test ne plaçait une copie dans
    la recherche : retirer cette source laissait tout vert.
- **Consigne** :
  - Un geste dont l'effet serveur porte sur le Message-ID met à jour **toutes** les copies affichées (`copiesOf`). Le
    correctif local porte exactement ce que le serveur écrit pour chaque copie, ni plus ni moins. Si le serveur ne le
    fait pas pour toutes, on change le serveur ou on restreint le correctif.
  - Une fonction qui réunit plusieurs sources (liste, recherche, message ouvert) a un test par source, chacun prouvé
    par la mutation qui retire cette source.
- **Origine** : task-501 (/review --code, passage 1)
- **Occurrences** : 1

### animation-depend-du-poste — Un test qui affirme une animation ne dépend pas du réglage « animations réduites » du poste
- **Règle** : convention projet
- **Repos** : client-mobile (même risque sur weda2)
- **Piège** : trois specs de l'anneau (task-497) affirment qu'un segment gagné « se remplit par une transition »
  (`getComputedStyle(…).animationName` différent de `'none'`). Le composant coupe ses animations sous
  `prefersReducedMotion()`, et la feuille de style sous `@media (prefers-reduced-motion: reduce)`. Le 2026-11-30, après
  un redémarrage du poste, ces trois specs sont devenues rouges **sur `origin/develop` comme sur la branche de
  task-499**, qui ne touche pas ces composants. Elles étaient vertes le matin même. Cause la plus probable : le poste
  signalait désormais « animations réduites ». Le contrôle direct par `matchMedia` n'a pas pu être fait.
- **Consigne** : un test qui affirme une animation fixe lui-même la préférence. Il remplace `prefersReducedMotion` (fonction
  injectable ou espionnée) et n'affirme jamais une propriété calculée qui dépend d'une media query du poste. Le cas
  « animations réduites » se teste à part, la préférence forcée à vrai.
- **Preuve** : `TOTAL: 3 FAILED, 276 SUCCESS` sur `treatment-ring`, `mail-header` et `mail-detail`, à l'identique sur
  `origin/develop` (worktree) et sur la branche de task-499. Les specs sont à corriger dans une task dédiée.
- **Origine** : task-499 (/review, validation finale)
- **Occurrences** : 1

### erreur-rxjs-non-geree-test-vert — Une erreur RxJS non gérée ne fait pas rougir le test qui l'attend
- **Règle** : convention projet (Vitest, weda2)
- **Repos** : client-angular
- **Piège** : un spec de task-494 affirmait qu'une relecture du serveur en échec « laisse la ligne telle quelle, sans
  erreur ». Sous la mutation qui relance l'erreur, le test restait **vert** : l'erreur part dans un callback RxJS, hors
  de la pile du test. Seule la ligne `Errors 1 error` de Vitest la montrait, et un tir ciblé qui ne lit que `Tests`
  ne la voit pas.
- **Consigne** : un test « l'échec est silencieux » capte lui-même l'erreur non gérée (`config.onUnhandledError` de
  RxJS, minuteries factices), et affirme que le capteur n'a pas été appelé. Il se prouve par la mutation qui relance
  l'erreur. Voir aussi `double-incomplet-erreur-non-geree` (lire la ligne `Errors`).
- **Preuve** : `mail-list.thread-indicator.spec.ts`, « la relecture du serveur en échec laisse la ligne telle quelle,
  sans erreur » : vert sous mutation avant le capteur, rouge par assertion après.
- **Origine** : task-494 (/develop, preuve par mutation)
- **Occurrences** : 1

### style-calcule-vide-sous-ionic — Un style calculé lu trop tôt dans un composant Ionic est vide, et « pas en gras » passe à tort
- **Règle** : convention projet (Karma, invisible au lint)
- **Repos** : client-mobile
- **Piège** : en suite complète, les composants Ionic distribuent leur `slot` de façon asynchrone. Une ligne de liste
  pas encore distribuée rend `getComputedStyle(…).fontWeight === ''`. Sur task-494, 7 specs neufs étaient rouges en
  suite complète et verts seuls ; à l'inverse, une assertion « la ligne n'est pas en gras » lue sur une chaîne vide
  passerait sans rien prouver.
- **Consigne** : avant d'affirmer un style calculé, attendre (attente bornée) qu'il soit **non vide**, et l'affirmer
  comme prémisse. Préférer, quand elle existe, la classe d'état posée par le composant (`mail-row--unread`) au style
  calculé. Un spec de rendu Ionic se juge en suite complète, pas seulement en tir ciblé.
- **Preuve** : `mail-list.thread-row.spec.ts` et `inbox.page.thread-unread.spec.ts`, 7 rouges au premier passage
  complet (2188 / 2195), verts après l'attente bornée et la prémisse (2195 / 2195).
- **Origine** : task-494 (/develop)
- **Occurrences** : 1

### flux-sse-suit-le-jeton — Un flux SSE qui porte le jeton dans son URL se rouvre avec le jeton frais
- **Règle** : convention projet (invisible au lint et aux tests de rendu)
- **Repos** : les deux
- **Piège** : task-471. api-mail ferme un flux SSE à l'échéance du jeton qui l'a ouvert. Le client mobile bâtissait
  l'URL `?token=` une seule fois, et ne la recalculait qu'au changement de boîte ou de dossier. EventSource se
  reconnectait seul avec la même URL, donc le jeton expiré : 401, et plus aucun évènement jusqu'au rechargement, sans
  rien à l'écran. Le jeton mobile n'est rafraîchi qu'à la demande (intercepteur HTTP), jamais avant son échéance.
- **Consigne** : un flux qui porte le jeton dans son URL lit le jeton dans son déclencheur de réouverture (signal du
  jeton, ou `SessionRefreshService.lastRefreshedToken` côté mobile) ; il branche `onerror` sur la relance
  (`SessionRefreshService.bindStream`) : jeton expiré, ou reconnexion abandonnée après un flux servi → fermer,
  rafraîchir (mutualisé avec l'intercepteur), rouvrir. Un flux jamais servi avec un jeton valide ne relance rien
  (pas de boucle de refresh).
- **Preuve** : `notification-stream.service.spec.ts` et `mail-events-stream.service.spec.ts` (mobile), describe
  « task-471 — le flux suit le jeton de la session » : 10 rouges sur le code d'avant.
- **Origine** : task-471 (/review --code, passage 1, arbitrage humain A du 2026-12-15)
- **Occurrences** : 1

### echo-temps-reel-compte-ses-requetes — Une requête déclenchée par un évènement temps réel se compte par évènement, écho de son propre geste compris
- **Règle** : convention projet (invisible au lint)
- **Repos** : les deux
- **Piège** : le serveur publie un évènement par message et par copie, à toute la boîte, auteur du geste compris.
  Chaque évènement arrive dans une tâche à part : un regroupement par microtâche ne les réunit pas. Sur task-494, le
  correctif de la reprise 1 relisait le fil (`GET emails/{ids}`) à chaque `MailHandlingChanged` : un « Traité » sur un
  fil de 3 messages coûtait 4 requêtes au lieu de 1, chaque « Traité » en vue « À traiter » relisait tous les fils en
  gras du dossier, et le lot de 30 messages d'un collègue donnait 30 requêtes identiques sur chaque poste. L'écran
  restait juste : aucun test d'affichage ne le voyait.
- **Consigne** : tout abonnement temps réel qui déclenche une requête a trois tests de **nombre de requêtes** :
  l'écho de son propre geste n'en coûte aucune de plus, dans les deux ordres d'arrivée (avant et après la réponse
  HTTP) ; un évènement qui ne change rien n'en coûte aucune ; une rafale de N évènements en donne une, ou une en vol
  et un rattrapage. Le regroupement ne survit ni au rechargement de la liste ni à la bascule de boîte.
- **Preuve** : `mail-actions.thread-unread.spec.ts` (mobile, « évènements temps réel ») et
  `mail-list.thread-indicator.spec.ts` (weda2), rouges sur le code de la reprise 1 (« called 4 times », « got 30
  times »).
- **Origine** : task-494 (/review --code, passage 2 : bloquant né du correctif de la reprise 1)
- **Occurrences** : 1

### spec-vert-grace-a-un-autre-spec — Un spec qui lit un composant Ionic démarre Ionic lui-même
- **Règle** : convention projet (Karma, invisible au lint)
- **Repos** : client-mobile
- **Piège** : `mail-compose.component.spec.ts` lisait le contenu d'un `ion-modal` présenté, sans démarrer Ionic dans son
  banc. L'élément n'était défini que si un autre spec (`IonicModule.forRoot()`) avait tourné avant, et Jasmine tire
  l'ordre au hasard. Les 4 tests « suggestions de destinataires » étaient donc toujours rouges seuls, et rouges en
  suite complète selon le tirage. Pris à tort pour un flaky de charge sur task-493 et task-500, puis sur task-494.
- **Consigne** : un spec qui affirme le rendu d'un composant Ionic paresseux (`ion-modal`, `ion-popover`…) pose sa
  prémisse : `IonicModule.forRoot()` dans son banc, ou `defineCustomElements(window)` de `@ionic/core/loader` en
  `beforeAll`. Un rouge « flaky » se rejoue d'abord **seul** (`--include`) : rouge seul et vert en suite veut dire
  que le spec dépend d'un autre, pas de la charge du poste.
- **Preuve** : le spec seul, 4 FAILED sur 124 avant (trois tirs, dont un sur le commit d'avant la reprise, poste à
  4 % de CPU, `customElements.get('ion-modal')` indéfini), 124 SUCCESS après ; suite complète 2 291 / 2 291.
- **Origine** : task-494 (/develop --reprise 2)
- **Occurrences** : 1

### reglage-de-boite-lu-boite-ouverte — Un réglage de boîte ne se lit qu'une fois la boîte ouverte
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular
- **Piège** : l'écran « messagerie indisponible » relisait la liste des boîtes (`MailboxSessionStore.initialize()`),
  puis lisait la page d'arrivée de la personne pour y naviguer. Relire la liste n'ouvre aucune boîte : c'est
  `mailboxGuard` qui l'ouvre, à la navigation suivante. La lecture partait donc sans boîte ouverte, et le serveur
  répondait pour la boîte par défaut. Quand la garde ouvrait ensuite une autre boîte (boîte désignée par Weda), la
  page ouverte était celle d'une autre boîte. Le test unitaire affirmait l'ordre « liste relue, puis réglage lu »,
  qui ne prouvait rien sur l'ouverture.
- **Consigne** : un écran sans boîte ouverte (panne, « Pro Santé Connect requis », rattachement avant ouverture) ne
  lit aucune donnée de boîte, réglages compris. Il navigue vers l'entrée du module (`[prefix]`), dont les gardes
  ouvrent la boîte puis lisent. Avant de lire un réglage hors d'une garde, vérifier dans le code qui a appelé
  `open` ou `switchTo` : `initialize()` ne compte pas.
- **Preuve** : `mss-mailbox-unavailable.component.spec.ts`, « Réessayer — l'API répond », rouge sur le code d'avant
  (navigation vers `['/mss', 'mail']` au lieu de `['/mss']`).
- **Origine** : task-504 (/review --code, passage 1, bloquant B1)
- **Occurrences** : 1

---

### enregistrement-immediat-serialise — Un réglage enregistré à chaque geste part un `PUT` à la fois

- **Piège** : task-508 (/review --code, passage 1) : la section « Assistant IA » enregistrait chaque choix par un `PUT`
  indépendant, et restaurait « le niveau d'avant » à l'échec. A → B → C rapidement : le `PUT` de B échoue après le
  choix de C, l'erreur remet A à l'écran alors que C est enregistré ; des réponses dans le désordre laissent le serveur
  sur B et l'écran sur C. Pour un réglage d'accès, l'écran ment sur ce que le serveur applique.
- **Consigne** : un réglage enregistré immédiatement (sans bouton « Enregistrer ») passe par un `Subject` et un
  `concatMap` (l'échec traité DANS le `concatMap`). L'écran suit le dernier choix, et ne revient en arrière que
  lorsque plus rien n'est en attente, vers le **dernier niveau confirmé par le serveur** (pas « la valeur d'avant le
  geste »). Un test à deux gestes rapides, dont le premier échoue, est obligatoire.
- **Preuve** : `mss-settings.assistant-access.spec.ts`, « serialise les enregistrements… », rouge sur le code d'avant
  (deux `PUT` partis sans attendre) ; mutations `mergeMap` et restauration sans garde de file rouges.
- **Occurrences** : 1

---

### reponse-verifiee-contre-l-objet-affiche — Une réponse asynchrone se vérifie contre l'objet encore affiché avant d'être appliquée

- **Règle** : convention projet
- **Repos** : les deux
- **Piège** : task-468. La dialog de rattachement d'un patient est unique dans le détail du mail (mobile). Ouverte
  pour un document, fermée, puis rouverte pour un autre : la réponse tardive des candidats ou de la recherche du premier
  document remplaçait la liste du second. Un toucher rattachait alors le document à la fiche d'un autre patient.
- **Consigne** : une requête lancée pour un objet affiché (document, mail, fiche) garde sa `Subscription`. Elle est
  annulée quand l'objet change ou que la vue se ferme. Chaque `next` et chaque `error` vérifie, avant d'écrire un
  signal, que l'objet visé est **encore** celui affiché (`visible() && document()?.id === cible.id`). Test obligatoire
  avec un `Subject` : la réponse arrive après le changement d'objet, puis après la fermeture.
- **Preuve** : `patient-attachment-dialog.component.spec.ts`, trois tests « ignores a late … response », rouges sur
  l'ancien composant.
- **Alias** : le code cite aussi cette entrée sous `reponse-d-un-contexte-depasse` (même consigne).
- **Récidive** (task-476, mobile) : la même course partout où une réponse arrive après un changement de contexte.
  Une page d'un dossier quitté s'ajoutait à la liste du suivant, deux recherches rendaient la plus lente en dernier,
  la conversation IA d'un autre mail recevait les questions, une suppression annulée revenait dans un autre dossier.
  Corrigés par une séquence de chargement périmée dès le départ de la requête suivante (`outdatePaging`),
  `switchMap`, la création IA en vol annulée à chaque changement de mail, une réinsertion réservée à la liste d'où
  le message est sorti (`Set` vidé quand la liste est remplacée). Preuve : mutations M1, M3, M4, M9b et M13d du
  `## Develop log` de task-476.
- **Occurrences** : 2

### date-sans-heure-sans-new-date — Une date sans heure ne passe jamais par `new Date(chaîne)`

- **Règle** : convention projet
- **Repos** : les deux
- **Piège** : task-468. `new Date('1984-03-12')` est minuit UTC, et `toLocaleDateString` ou le pipe `date` l'affichent
  le 11 mars dans un fuseau négatif (Antilles, Guyane). La date de naissance de la confirmation d'identité reculait
  d'un jour.
- **Consigne** : une date de calendrier (naissance, échéance) s'affiche par `formatCalendarDate`
  (`core/utils/local-date.util.ts`, sur les deux clients), qui lit le préfixe `AAAA-MM-JJ` sans conversion de fuseau.
  Jamais `new Date(chaîne)`, ni le pipe `date` sur une chaîne. La spec du formateur se rejoue en
  `TZ=America/New_York`.
- **Preuve** : `local-date.util.spec.ts` (mobile et web), rouge en `TZ=America/New_York` sur `new Date(...)`.
- **Occurrences** : 1

---

### panne-jamais-rendue-comme-vide — Une panne n'est jamais rendue comme un état vide
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-467. Le widget « biologie anormale », la tuile et la puce « Bio à acquitter » rendaient une erreur
  de chargement comme « aucun résultat » : le médecin lisait « rien d'anormal » quand le serveur n'avait pas répondu.
  Un acquittement refusé disparaissait aussi sans un mot.
- **Consigne** : chaque lecture d'un écran ou d'une tuile distingue trois états, chargé, vide et **indisponible**.
  L'état indisponible dit « Indisponible » et offre « Réessayer » (`data-testid` dédié) ; il ne montre jamais le
  libellé de l'état vide. Une écriture refusée restaure l'état d'avant et affiche le message du `ProblemDetails`, en
  gardant ce que la personne avait saisi.
- **Preuve** : specs des widgets et panneaux d'acquittement de task-467, rouges par mutation (erreur rendue comme vide).
- **Origine** : task-467 ; récidive task-476 (recherche de patients et fiche patient du mobile : « Aucun document »
  pendant une coupure, page en échec sautée). Une page n'avance que sur succès. Récidive task-600 : l'export EML/PDF et
  l'impression du détail (`error: () => busy.set(false)`) échouaient sans un mot ; le médecin attendait un fichier.
  Une action qui n'aboutit pas le dit, sous l'objet visé, avec `mss-error-reference`.
  Récidive task-605 : l'encart de la synthèse IA affichait `error.message` brut (« Http failure response … »). Tant
  qu'api-mail rendait un 500, le toast de l'intercepteur de weda2 masquait le défaut. Le 503 typé
  `MAIL_SERVER_UNAVAILABLE` fait taire l'intercepteur (code non technique), et l'écran restait seul face à la panne.
  **Un correctif d'api-mail qui type une erreur rend son écran responsable du message** : lister l'écran qui consomme
  la route dans les `**Repos**`, lire l'erreur par `isMailServerUnavailable`, et ne jamais afficher `error.message`.
  Task-606 : même effet sur l'envoi. `sendErrorMessage` rendait « Erreur lors de l'envoi du message » sur le 503 typé ;
  il dit désormais que rien n'est parti et que le message est conservé. Une requête en `blob` échappe à ce piège : son
  code est illisible pour l'intercepteur, qui notifie toujours.
  Task-616 (S1) : l'inverse, deux messages. Un écran de `client-angular` qui affiche **toutes** les causes d'échec
  d'une requête la marque `MSS_SILENT_READ`, sinon l'intercepteur ajoute sa notification générique sur un 500 ou un 502.
  Vu en revue de task-606 : « Messages prêts à partir » affichait « service d'authentification indisponible » pour tout
  503, par une table `{ 503: '…' }`. **Quand une route rend un nouveau code, chercher tous les écrans qui l'appellent, et
  leurs tables de messages par statut** (`grep -rnE "\b503\s*:|status === 503"`) : un même statut porte plusieurs causes,
  le `code` se lit avant lui.
  Récidive task-616 : un déplacement refusé, par le menu de la lecture ou d'une sélection, n'affichait rien
  (`.subscribe(() => …)` sans `error`), alors que le glisser-déposer du même geste le disait : deux copies du même appel
  avaient divergé. **Une écriture s'abonne toujours avec un `error` qui parle au médecin**, et deux entrées d'un même
  geste passent par la même méthode (`moveMails`). À chercher sur le diff : `grep -nE "\.subscribe\(\(\w*\) =>"`.
- **Occurrences** : 6

### problemdetails-d-une-requete-blob — L'erreur d'une requête en `blob` arrive en Blob : la décoder avant de lire son code
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-600. Une requête `responseType: 'blob'` (export, impression, pièce jointe) reçoit aussi son
  `ProblemDetails` en Blob : `error.error.code` est `undefined`, `isProblemDetails` le rejette, et la panne typée
  (503 `MAIL_SERVER_UNAVAILABLE`) se lit comme une erreur quelconque, sans référence.
- **Consigne** : dans le `error` d'une requête en `blob`, passer d'abord l'erreur par `withReadableProblem`
  (`core/utils/problem-details.utils.ts`), puis la lire avec les prédicats habituels (`isMailServerUnavailable`…). Le
  spec sert l'erreur en Blob `application/problem+json` (`req.flush(new Blob([…]), { status: 503 })`), jamais en objet.
- **Preuve** : specs task-600 de `mail-detail` rouges par mutation (décodage retiré : message générique au lieu de
  « messagerie injoignable »).
- **Origine** : task-600
- **Occurrences** : 1

### html-non-assaini-et-analyse-inerte — Jamais d'`innerHTML` sur une valeur non assainie, jamais d'analyse HTML dans le document

- **Règle** : convention projet (sécurité)
- **Repos** : les deux
- **Piège** : task-469 (audit de sécurité de la rédaction mobile) : l'éditeur posait la valeur reçue (citation,
  signature, brouillon, retour de la correction orthographique) par `el.innerHTML`, hors de l'assainisseur d'Angular ;
  la citation interpolait le nom de l'expéditeur et un corps texte dans du HTML ; et l'analyse d'un corps se faisait
  dans un élément créé par `document.createElement('div')`, où un `<img onerror>` s'exécute dès l'affectation.
- **Consigne** :
  - **jamais d'`innerHTML`** (ni `insertAdjacentHTML`, ni `<template>`) sur une valeur qui n'est pas passée par
    l'assainisseur (`sanitizeHtml` côté mobile, `DomSanitizer` d'Angular ailleurs) ; un texte (nom, corps brut, objet)
    entre dans du HTML par `escapeHtml`, jamais interpolé tel quel ;
  - **jamais d'analyse HTML dans un élément créé par `document.createElement`** : on analyse dans un document inerte
    (`new DOMParser().parseFromString(…, 'text/html')`, `inertBody` côté mobile), où rien ne s'exécute ni ne se charge ;
  - le test rouge d'abord pose un `<img src=x onerror=…>` qui lève un drapeau, et affirme que le drapeau reste bas.
- **Preuve** : `safe-html.util.spec.ts`, `compose-body.util.spec.ts` (« analyse sans exécution »),
  `html-editor.component.spec.ts` (« HTML entrant assaini »), `mail-compose.component.spec.ts` (« rédaction sans
  script ») ; 11 mutations rouges consignées au `## Develop log` de task-469.
- **Origine** : task-469 (/develop, audit)
- **Occurrences** : 1

### signalement-lu-du-serveur — Le client lit le signalement du serveur, il ne le recalcule pas
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-467, reprise 1. Les frises web et mobile marquaient une valeur par `isFlagged || codeDeLaTable0078(code)`.
  Sur une ligne ancienne (« h » stocké avec `isFlagged=false`), la cellule était marquée alors que le filtre
  « signalés seulement » de la même frise l'écartait. Deux règles dans un même écran, et une troisième copie de la
  liste des codes dans chaque client.
- **Consigne** : « anormal » se lit dans le champ rendu par le serveur (`isFlagged`, ou une entrée que le serveur
  ne liste que signalée). Le code d'interprétation ne donne que le **sens** (bas / haut) et la **gravité**
  (`LL`, `HH`, `AA`). Jamais de liste de codes « anormaux » côté client.
- **Preuve** : specs `biology-value`, `biology-timeline` (web et mobile) et `abnormal-biology-widget`, rouges sur le
  code d'avant la reprise (code « H » non signalé par le serveur, mais marqué).
- **Récidive task-467, reprise 2** : le tableau mobile (`biology.component.ts` `level()`) rendait « normal » une
  ligne `isFlagged` dont le code n'était pas dans sa liste `['L','H','A']`. La reprise 1 n'avait corrigé que les
  frises. **Consigne** : avant de clore, chercher **tous** les endroits qui décident d'un niveau d'après le code
  (`grep "'LL'\|'HH'\|\['L'"` dans les deux clients), pas seulement ceux que la revue a nommés.
- **Récidive task-467, reprise 3 (recette humaine du 2026-12-15)** : weda2 `biology-value` `valueClass` lisait la
  gravité du code **dans** les bornes seulement. Hors bornes, il ne reconnaissait que `HH` et `LL`, puis
  déduisait la gravité de l'écart aux bornes (`deviation > 0.5`). Un `AA` hors bornes s'affichait donc orange, et
  un `H` très hors bornes rouge. Les deux reprises précédentes avaient lu ce composant sans voir sa branche hors
  bornes. **Consigne** : la **gravité** d'une valeur signalée vient du **seul** code du laboratoire (`flagSeverity`),
  dans les bornes comme hors bornes. Les bornes ne servent qu'à placer la valeur sur la jauge, jamais à la
  colorer (décision humaine du 2026-12-15, après task-392). Avant de clore, chercher aussi les calculs d'écart
  (`grep "deviation\|/ range"`) dans les deux clients.
- **Origine** : task-467 (reprise 1)
- **Occurrences** : 3

### decider-sur-l-url-analysee — Décider sur `new URL()`, jamais sur une regex de texte
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-470. Le blocage des images distantes testait `/^\s*(?:https?:)?\/\//` sur la valeur : le
  navigateur lit `https:\\hôte\p.gif` comme `https://hôte/p.gif`, résout une URL relative contre l'origine (ou
  contre un `<base href>` du mail), et `\75 rl(` vaut `url(` en CSS. Toutes ces images se chargeaient à
  l'ouverture.
- **Consigne** : une URL venue d'un contenu reçu se juge sur `new URL(valeur, base)` (protocole, hôte, origine),
  jamais sur son texte. Une URL relative est distante. `<base>` et `srcdoc` se retirent toujours. Un lien ne
  s'ouvre que pour un protocole **listé** (https, mailto), jamais vers l'origine de l'application.
- **Preuve** : specs `remote-content.util`, `external-link.util`, `mail-body.links` et `ai-markdown.util`, rouges sur
  le code d'avant (mutations W1, W7, MB1 à MB3 de task-470).
- **Récidive** (task-470, revue passage 1) : l'URL d'un `url()` CSS était encore **extraite** par une regex qui
  s'arrêtait au premier `)` ou `'` : `url("https://hôte/a)b.png")` échappait au blocage. L'extraction suit la
  grammaire CSS : une chaîne entre guillemets va jusqu'au guillemet fermant. Ensuite seulement, la cible se juge
  sur `new URL`.
- **Origine** : task-470
- **Occurrences** : 2

### decode-uri-peut-lever — `decodeURIComponent` lève sur un contenu reçu
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-470, revue passage 1. `mailLinkTarget` décodait l'adresse d'un `mailto:` reçu dans un mail.
  `mailto:%E0` levait une `URIError` après le `preventDefault()`. La promesse du clic était rejetée, et le médecin
  ne voyait rien.
- **Consigne** : `decodeURIComponent` (et `decodeURI`) sur une valeur venue d'un mail, d'une URL ou de l'assistant
  s'entoure d'un `try` : une valeur indécodable est refusée (ou gardée brute), jamais propagée en exception.
- **Preuve** : spec `external-link.util` « refuses a mailto link whose address is not decodable », rouge sur le code
  d'avant.
- **Origine** : task-470
- **Occurrences** : 1

### pas-de-regex-a-retour-arriere-sur-contenu-recu — Lire le CSS ou le HTML reçu en un passage, pas par une regex qui rebrousse chemin
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-470, revue passage 2. `CSS_URL` (`url\(\s*(…|([^'")]*))\s*\)`) rebroussait chemin de façon cubique
  sur `url(` suivi d'espaces sans `)`. Il fallait 24 s pour 4 000 espaces, et 70 s dans la spec. `CSS_IMAGE_SET`
  laissait passer les `image-set(` non refermés. Le serveur garde ces formes en mode document médical, donc
  l'onglet ou l'application se figeait à l'ouverture du document.
- **Consigne** : une fonction CSS (`url(`, `image-set(`…) ou une construction HTML d'un contenu reçu se lit par
  `indexOf` et un balayage linéaire (`replaceRemoteUrls`, `closingParenthesis`). Une fonction non refermée court
  jusqu'à la fin, comme pour le navigateur. Une regex sur ce contenu n'a ni quantificateurs adjacents qui se
  recouvrent (`\s*` puis `[^)]*` qui accepte aussi les espaces), ni groupes répétés imbriqués. Chaque lecture a
  une spec bornée dans le temps à grande échelle, vue rouge.
- **Preuve** : specs `remote-content.util` « url( suivi de milliers d'espaces » et « image-set( non refermés »,
  rouges sur le code d'avant des deux clients (70 s sur le web ; navigateur déconnecté sur le mobile).
- **Origine** : task-470
- **Occurrences** : 1

### apercu-de-blob-type-force — Tout aperçu de blob a un type forcé, et désigne la pièce par son identifiant
- **Règle** : convention projet (invisible au lint)
- **Repos** : client-angular, client-mobile
- **Piège** : task-470. Le PDF d'un document médical était demandé **par son nom** : une pièce `text/html` jointe
  sous le même nom prenait sa place, et deux sites web (`mail-body` `loadPdf`, `mail-read-only-view`
  `ensurePdfLoaded`) affichaient le blob sous le type servi.
- **Consigne** : un aperçu (`iframe`, `img`) reçoit `previewBlob(blob, kind)` (web) ou `asPdf(blob)` (mobile),
  jamais le blob tel que servi. Une pièce connue par son identifiant (`pdfAttachmentGuid`) se télécharge par
  `downloadMedicalDocumentPdf`, jamais par son nom.
- **Preuve** : specs `mail-body`, `mail-read-only-view` et `medical-document-modal` (web et mobile), rouges sur
  les mutations W2 à W6, MB6 et MB7 de task-470.
- **Origine** : task-470
- **Occurrences** : 1

### onglet-ionic-au-retour-d-une-page-poussee — Une page d'onglet ne compte jamais sur `ionViewWillEnter` au retour d'une page poussée

- **Règle** : convention projet (invisible au lint et aux tests unitaires qui appellent le hook à la main)
- **Repos** : client-mobile
- **Piège** : task-476. Une page poussée dans l'outlet racine (`/mail-search`, `/mail/…`) recouvre les onglets. À son
  retour, Ionic ne rejoue pas `ionViewWillEnter` sur la page d'onglet. La recherche écrivait ses résultats dans la
  liste de la boîte de réception, comptant sur ce hook pour la remettre en état : la boîte restait sur les
  résultats, pagination suspendue. L'accueil, lui, ne se relisait pas au retour d'un mail ouvert depuis une tuile.
- **Consigne** : une page poussée n'écrit jamais dans l'état d'une page d'onglet ; elle a son propre état
  (`MailStateService.searchResults`), oublié à sa destruction. Une page d'onglet qui doit se relire au retour écoute
  la navigation (`tabReturns$`, `core/utils/tab-return.util.ts`), pas le hook. Le parcours e2e passe par les boutons
  de l'application, jamais par `page.goto` : une navigation complète recharge l'état et masque le défaut.
- **Preuve** : E2E-SEARCH-016 (mobile), et la mutation M18 de task-476 (accueil non relu).
- **Origine** : task-476
- **Occurrences** : 1

### catcherror-dans-le-switchmap — Une erreur ne termine jamais un flux de saisie

- **Règle** : convention projet
- **Repos** : les deux
- **Piège** : task-476. La recherche de patients du mobile plaçait `catchError` après le `switchMap` du flux de
  saisie : une seule panne terminait le flux, et plus aucune frappe ne cherchait rien jusqu'à la sortie de l'écran.
  La recherche de mails, elle, souscrivait chaque requête sans `switchMap` : les réponses arrivaient dans le désordre.
- **Consigne** : un flux d'entrée (saisie, clic, `Subject` de requêtes) passe par `switchMap`, et l'erreur se rend
  **dans** le `switchMap`, sur la requête (`catchError(() => of(état indisponible))`), jamais après lui. Un test fait
  échouer une requête, puis vérifie que la frappe suivante cherche encore.
- **Preuve** : mutations M1 et M10 de task-476 (`mergeMap`, `catchError` retiré de la requête).
- **Origine** : task-476 ; task-538 (même recherche de patients du mobile, sur `develop` tant que la PR de task-476
  n'est pas mergée : task-472 rend 400 sous deux caractères, et le premier refus terminait le flux. Corrigé de la même
  façon, avec le seuil `MIN_SEARCH_LENGTH` appliqué avant la requête). **Dans un flux de recherche, l'erreur se traite
  dans le `switchMap`** ; placée après, le premier échec termine la recherche.
- **Occurrences** : 2

### liste-recreee-par-un-getter — Un getter qui rebâtit la liste passée à un `input()` réinitialise l'enfant
- **Piège** : `[medicalDocuments]="medicalDocumentsWithBiology"`, un getter qui rend `this.medicalDocuments.filter(…)`,
  donne un **nouveau tableau** à chaque détection de changements. L'enfant voit son `input()` changer, et tout
  `linkedSignal` / `computed` qui en dépend repart de zéro : la section que le médecin vient de plier se redéplie
  aussitôt, « Réduire » n'a aucun effet. Les tests du composant enfant, qui posent l'entrée une seule fois, restent verts.
- **Consigne** : une liste passée à un `input()` est stable tant que sa source ne change pas : un `computed()`, ou
  un cache `WeakMap` indexé par la source (`biologyDocumentLists`, `singleDocumentLists` de `mail-body`). Un geste de
  l'enfant (plier, filtrer) se teste **depuis le parent**, avec un `detectChanges()` après le geste.
- **Preuve** : test « plie une section de l'onglet Biologie, qui reste pliée » de `mail-body.component.spec.ts` rouge
  (`aria-expanded` resté à `true`) avant le cache, vert après ; E2E-BIO-011 rouge au pliage sur weda2 avant le cache.
- **Origine** : task-543 (reprise 1)
- **Occurrences** : 1

### style-de-composant-absent-sous-vitest — Le SCSS d'un composant n'est pas appliqué dans les tests Vitest de weda2
- **Règle** : convention projet (outillage de test, invisible au lint)
- **Repos** : client-angular
- **Piège** : dans `mss-lib` (Vitest + jsdom, plugin Angular), les styles d'un composant ne sont pas appliqués :
  `getComputedStyle(…).position` rend `''`, même pour un `position: relative` écrit dans son `.scss`. Un test de
  composant qui affirmerait « la liste est en `position: absolute` » ne peut ni rougir ni verdir pour une bonne raison.
  Constaté sur la reprise de recette de task-542 (R2), où la recette demandait un test de composant.
- **Consigne** : un correctif de mise en page (surimpression, débordement, alignement) se prouve par une **mesure e2e**
  sur la pile montée (`boundingBox`, tolérance d'un pixel), vue rouge sur le code d'avant, avec une prémisse qui dit
  que l'élément mesuré est là. Un test de composant ne garde que ce que jsdom voit : attributs, texte, nom accessible.
  Dire dans le `## Develop log` pourquoi la preuve demandée devient un scénario e2e.
- **Preuve** : E2E-DETAIL-004 v4 (R2, R3) et E2E-FOLDER-008 (R4), rouges sur le code d'avant, verts après.
- **Origine** : task-542 (/develop, reprise de recette)
- **Occurrences** : 1


### budget-initial-mss — Les écrans différés restent hors du point d’entrée
- **Règle** : convention projet
- **Repos** : client-angular
- **Consigne** : ne pas réexporter les écrans de `loadComponent` ni leur éditeur Tiptap depuis
  `@weda/mss`, même indirectement par `ui/index.ts`. Un import de jeton ou de service au démarrage
  suivrait ces exports statiques. Les écrans de rédaction importent directement leur éditeur.
  Le layout autonome utilise le registre SVG et les icônes de `apps/weda2/src/assets/icons/lib`.
  En cas de déplacement, vérifier la copie et le rendu dans MSS autonome en plus du socle weda2.
  Après modification des exports, lancer `npx nx build mss --configuration=production --output-style=static`
  et `npx nx build weda2` depuis `Client/Angular/front`. Vérifier les deux totaux initiaux, la présence
  des écrans dans les fichiers différés et le rendu avec les fournisseurs de l’application autonome.
- **Origine** : task-555 (2,36 Mo avant, 751,01 ko après, seuil d’erreur inchangé à 1 Mo)
- **Occurrences** : 1

### repere-non-lu — Le bleu Weda désigne les messages non lus jusque dans les compteurs
- **Règle** : convention projet
- **Repos** : client-angular
- **Consigne** : vérifier le rôle du repère dans le gabarit avant de reprendre une couleur existante.
  Pour « Non lus », comparer dans le navigateur le trait au bleu Weda résolu
  (`--ds-color-background-brand-strong`), compteur vide et renseigné. Un ambre assez contrasté
  reste un mauvais repère. La barre de sélection garde son vert.
- **Origine** : task-558, B1 (trait ambre du tableau de bord vu rouge sur les deux fonds).
- **Occurrences** : 1

### mesure-hors-charte — Utiliser les mesures Weda dans les feuilles de style MSS
- **Règle** : Stylelint `declaration-property-value-disallowed-list`
- **Repos** : client-angular
- **Consigne** : dans `libs/mss`, prendre les jetons définis `--ds-spacing-*` pour les espacements
  et décalages, `--ds-radius-*` pour les arrondis, `--ds-font-weight-*` pour les graisses et
  `--ds-line-height-*` pour les interlignes. Arrondir au plus proche, vers le haut en cas
  d’égalité. Distinguer une dimension de panneau ou d’icône d’un espacement.
  Depuis task-567, Stylelint contrôle toutes les feuilles SCSS de `libs/mss` sans exception.
  Vérifier aussi les décalages et les graisses en toutes lettres par recherche dans le diff,
  car cette règle ne les détecte pas. Pour un espacement nul, utiliser `--ds-spacing-0`.
  Ne pas réintroduire de liste d’attente. Lancer `npx nx run mss-lib:stylelint` depuis `front`,
  puis comparer les vues sur les mêmes données, après chargement des résultats.
  Quand un espacement augmente, contrôler aussi le débordement des en-têtes avec actions
  à plusieurs largeurs (task-567). Un titre forcé sur une ligne peut repousser les boutons
  dans la marge de la carte. Vérifier `scrollWidth <= clientWidth` dans le navigateur.
- **Origine** : task-562 (329 écarts sur les 21 feuilles du premier lot avant migration)
- **Occurrences** : 1

### composant-natif — Utiliser les contrôles Weda dans MSS
- **Règle** : convention projet
- **Repos** : client-angular
- **Consigne** : utiliser les composants Weda dès la création du gabarit. Le test `libs/mss/src/native-controls.spec.ts` vérifie les fichiers HTML et les gabarits en ligne. Depuis la task-573, la liste d’attente est supprimée. Seules les exceptions indispensables restent autorisées, avec le fichier, le nombre exact et la limite du composant Weda. Importer `ButtonIconComponent` depuis `@lib/design-system/atoms/button-icon` (absent de l’export général). Vérifier le nom accessible, la tabulation et la désactivation sur le contrôle intérieur.
- **Clavier** — Après remplacement d’une case, maintenir Espace jusqu’après la réponse de sauvegarde
  et vérifier qu’une seule modification part. Sur une liste fermée, vérifier la valeur appliquée après
  Flèche bas puis Tab, Début et Fin, puis une initiale suivie de Tab. Vérifier le filtre émis et la liste ouverte.
- **Bouton sélectionné** — Le texte projeté sans fond propre hérite de la couleur du bouton.
  Comparer les couleurs calculées du texte et du bouton dans le navigateur une fois la fiche sélectionnée.
- **Choix unique** — Deux lignes modifiables peuvent contenir le même texte. Repérer le choix par
  sa ligne et vérifier un seul `aria-checked="true"` après duplication, modification et suppression.
- **Libellé long** — Forcer un retour à la ligne en navigateur avec les styles Weda chargés. Mesurer
  que le contenu reste entre le haut et le bas du bouton. Vérifier la priorité du sélecteur compilé
  face aux règles de hauteur de Weda. La largeur seule ne détecte pas un débordement vertical.
- **Origine** : task-568, task-572 (revue, reprise 1), task-571 (libellé sans carte, liste fermée et Espace maintenu), task-573 (revue, reprise 1)
- **Occurrences** : 4

### mss-control-recopie-l-hote — Un attribut recopié par `MssControlDirective` se pose sur l'hôte
- **Règle** : convention projet
- **Repos** : client-angular
- **Consigne** : `MssControlDirective` (`libs/mss/src/ui/mss-control.directive.ts`) recopie sa liste d'attributs
  (`aria-*`, `title`) de l'hôte Weda vers le contrôle intérieur à chaque détection, et **retire** du contrôle intérieur
  tout attribut de la liste que l'hôte ne porte pas. Un attribut de cette liste se pose donc sur l'hôte (binding d'hôte
  ou de gabarit), jamais directement sur le `<input>` ou le `<button>` intérieur. Avant d'ajouter un attribut à la liste,
  chercher (`git grep "setAttribute('<attribut>'"`) les directives qui le posent sur le contrôle intérieur et les
  passer sur l'hôte. Le test lit l'attribut **après une saisie** ou une seconde détection, pas seulement au premier
  rendu : au premier rendu, la directive passe avant la pose et ne voit rien.
- **Origine** : task-570 (synchronisation 1 avec task-569, revue : `aria-controls` retiré des listes de la recherche)
- **Occurrences** : 1

### directive-selector — Nommer les attributs de directive en kebab-case
- **Règle** : `@angular-eslint/directive-selector`
- **Repos** : client-angular
- **Consigne** : écrire le sélecteur d’attribut et son usage en kebab-case, par exemple `[mss-control]`. Le nom d’export reste indépendant.
- **Origine** : task-568
- **Occurrences** : 1

### import/no-duplicates — Regrouper les imports du design system
- **Règle** : `import/no-duplicates`
- **Repos** : client-angular
- **Consigne** : avant d’ajouter un composant Weda, chercher l’import existant dans tout le fichier. Un commentaire entre les imports peut empêcher leur regroupement automatique.
- **Origine** : task-568
- **Occurrences** : 1

### entree-par-l-adresse-jamais-jouee — une adresse prévue pour ouvrir un message ne l'ouvrait pas toujours
- **Piège** : `/messagerie/mail?folder=…&uid=…` existait, sans appelant ni test. Le message arrivait avant les dossiers, puis le
  dossier par défaut s'ouvrait et le refermait. Et il restait non lu : seul le clic dans la liste marquait lu.
- **Consigne** : avant de s'appuyer sur une adresse existante, chercher qui l'utilise (`git grep queryParams`) et son test. Sans test,
  l'éprouver avec un dossier par défaut différent et les dossiers qui répondent en dernier. Une seconde porte vers la même vue refait
  tout ce que fait la première.
- **Une adresse qui agit (ouvre, marque lu) ne sert qu'une fois** : la nettoyer dès sa lecture (`replaceUrl`). Un changement de boîte
  recrée l'écran sur la même adresse, et le même numéro désigne un autre message. Spec avec le vrai routeur : écran recréé, rien ne s'ouvre.
- **Origine** : task-638, reprise 1. **Occurrences** : 1

### alerte-qui-disparait-en-s-ouvrant — un aperçu qui marque lu doit suffire à agir
- **Piège** : « Voir les détails » ouvrait un aperçu sans biologie ni rattachement, et le marquait lu : l'alerte quittait la liste avant
  que le médecin ait pu lire le résultat.
- **Consigne** : ce qui retire une entrée d'une liste d'alertes ouvre un écran où le résultat se lit et où l'action attendue se fait.
  Réutiliser un aperçu voisin demande de vérifier ce qu'il montre, pas seulement qu'il s'ouvre.
- **Origine** : task-638, reprise 1 (`/review --code`). **Occurrences** : 1

### geste-qui-ferme-un-suivi — Un geste qui clôt un suivi clinique garde un retour visible
- **Règle** : convention projet
- **Repos** : client-angular, client-mobile
- **Consigne** : un geste qui sort un élément d'un suivi clinique (« Marquer comme résolu », « Traité », suppression) laisse à
  l'écran un moyen de revenir dessus, nommé par ce qu'il fait (« Rouvrir », « Remettre à traiter »). Rouvrir n'enregistre rien
  avant l'action confirmée, et l'acte passé reste lisible avec son auteur et sa date. Retirer ce retour, même pour alléger une
  carte, demande une **décision humaine écrite dans le task file** ; un test affirme le bouton **après** la clôture, pas
  seulement avant.
- **Origine** : task-639 (la refonte de la carte « Traitement » retirait tous les boutons d'un compte rendu résolu sur weda2)
- **Occurrences** : 1

### etat-traite-brut — « Traité » se lit par `isMailHandled`, jamais par `handling.isHandled` seul
- **Règle** : convention projet
- **Repos** : client-angular, client-mobile
- **Consigne** : le serveur garde `isHandled: true` (la trace) sur un message rouvert, avec `isToHandle: true`. « À traiter » prime.
  Tout libellé, bouton ou filtre qui dit « traité » passe par `isMailHandled(mail)`, ou teste aussi `!handling.isToHandle`.
  En corrigeant un endroit, chercher tous les autres (`git grep isHandled`) : phrase d'attribution, liste, « Pour moi », détail.
  Une réouverture par une **autre personne** n'arrive que par l'évènement d'acquittement (`MailBiologyAckChanged`) : il doit
  aussi poser `isToHandle`, dans la liste et dans le détail, sur les deux clients.
  Un état posé par l'évènement efface l'écart que la relecture guettait : relire les compteurs à l'évènement, sans condition,
  et tester l'**ordre réel** (l'évènement arrive à son auteur aussi, avant la réponse de la relecture).
- **Origine** : task-639, reprise 1 (la carte était corrigée, la phrase d'attribution disait encore « traité par … ») ; reprise 2 (le mobile, quand une autre personne rouvre) ; reprise 3 (compteurs)
- **Occurrences** : 3

### aria-label-ds-button — Le nom accessible d'un `ds-button` passe par son entrée `ariaLabel`
- **Règle** : convention projet
- **Repos** : client-angular
- **Consigne** : `ds-button` pose lui-même `aria-label` sur l'hôte depuis son entrée `ariaLabel`. Un `[attr.aria-label]` du gabarit
  est écrasé, et le contrôle intérieur reste sans nom. Écrire `[ariaLabel]="…"` ; le test lit l'attribut sur le `<button>`
  intérieur.
- **Origine** : task-639
- **Occurrences** : 1

### bloc-pose-par-l-application — Un bloc que l'application pose dans le corps n'appartient pas qu'à elle
- **Règle** : convention projet
- **Repos** : client-angular, client-mobile
- **Consigne** : la personne peut taper **dans** le bloc de signature (le curseur s'y pose). Avant de remplacer ou de retirer un
  tel bloc, en sortir le texte tapé (`withTypedTextReleased`), **au début, à la fin et entre deux lignes** : une signature de
  l'Annuaire a cinq lignes, et un clic au centre tombe au milieu. Tester avec un bloc de plusieurs lignes. Trois pièges de même cause :
  tiptap recopie l'attribut de rôle sur chaque paragraphe du bloc, donc le texte sorti le perd explicitement ;
  le même repère existe dans le message **cité**, qu'on exclut toujours ; un choix de la personne (« Aucune signature ») se
  **transmet** au serveur, retirer le bloc ne dit rien. Un test passe par l'éditeur réel, pas seulement par du HTML écrit à la main.
  Le même repère est donc **imbriqué** : ne traiter que le bloc extérieur, et tester avec le rôle sur chaque paragraphe (N2).
  Ce qui n'est **pas reconnu** comme signature est du texte de la personne : il sort, il n'est jamais jeté. Tester avec **deux retouches
  à la fois** (un message tapé en tête, un caractère corrigé dans la signature). Un brouillon rouvert peut porter le bloc sans dire
  lequel a été choisi : l'effacer reste un choix à transmettre.
- **Origine** : task-648 (récidive dans sa première revue : B2, B4)
- **Occurrences** : 2

### regle-css-inseree-relue-dans-son-voisinage — Une règle ajoutée peut casser la précédente, ou en doubler une autre
- **Règle** : convention projet (stylelint `no-duplicate-selectors` n'est qu'un avertissement ; aucun test ne le voit)
- **Repos** : les deux
- **Piège** : une règle insérée au milieu d'une liste de sélecteurs (`.mail-list-loading,` puis `.mail-list-empty {`) a coupé la
  liste : `.mail-list-loading` prenait le style de la note. Dans la même task, `.mail-detail-notice` existait 400 lignes plus bas, pour
  un autre bandeau : la note prenait sa bordure et son fond.
- **Consigne** : avant de nommer une classe, la chercher dans la feuille. Après l'insertion, relire le diff avec trois lignes de
  contexte, et jouer stylelint sur la feuille touchée en lisant aussi ses avertissements.
- **Origine** : task-649 (/develop, relecture du diff)
- **Occurrences** : 1
