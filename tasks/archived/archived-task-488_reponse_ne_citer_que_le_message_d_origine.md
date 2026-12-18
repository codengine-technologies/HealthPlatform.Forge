# todo-task-488.md — Réponse : ne citer que le message d'origine

**Repos**: api-mail, dtos-mss, client-mobile, client-angular, api-mcp
**Couloir**: forge-1
**Reprises**: 5
**Dependencies**: task-487
**Epic**: E024
**Priorité**: EPIC E024, demandée par l'humain le 2026-11-18, pendant la recette de task-487. Une réponse recopie
aujourd'hui tout l'historique du fil, données de santé comprises, à chaque échange et vers chaque destinataire, y
compris un confrère qui n'était pas dans l'échange. Ce n'est pas conforme à la minimisation (RGPD art. 5.1.c) ni au
secret partagé (CSP L.1110-4 : seulement les informations strictement nécessaires, aux professionnels qui prennent en
charge le patient).

## Décisions humaines (2026-11-18)

1. **Une réponse ne cite que le texte propre du message auquel on répond**, sans l'historique que ce message citait
   lui-même. S'applique à la réponse classique (weda2, mobile : Répondre, Répondre à tous) et à la réponse de la vue
   chat (task-487).
2. **Au moindre doute du découpage, la citation reprend tout le message** (comportement d'aujourd'hui, dans ce seul
   cas). Même règle que l'affichage de la vue chat (task-487) : rien ne manque au destinataire.
3. **Vers un destinataire qui n'était pas dans l'échange, la citation est retirée et le médecin en est averti** :
   « Citation retirée : {nom} ne faisait pas partie de l'échange. » Un bouton « Remettre la citation » la rétablit :
   le médecin garde la décision.
4. **Une case « Inclure le message d'origine », cochée par défaut, dans chaque saisie de réponse** (weda2, mobile, vue
   chat). Pas de réglage persistant.
5. **Le transfert est inchangé** : il envoie le message entier, par un acte volontaire, sans avertissement.

## Ajout du 2026-12-11 (décision humaine, task-514)

- **api-mcp** : l'outil `reply_to_message` (task-514) cite aujourd'hui tout le texte du message d'origine. Il doit
  passer par la route `reply-quote` de cette task (texte propre, règle de doute, `includeQuote`), sans aucune règle de
  découpage propre à api-mcp. DoD : test d'intégration d'api-mcp où la citation d'un message qui cite lui-même un
  historique ne reprend que son propre texte, vu rouge. La route rejoint le catalogue d'`ApiMailRoutes`.

## Ce qui est établi

- **weda2** : `buildQuotedBody` (`libs/mss/src/core/utils/quoted-body.util.ts:245`) place après le repère
  `<!-- quote -->` l'en-tête « Le …, {expéditeur} a écrit : » puis, dans un `<blockquote>`, les mentions de pièces
  jointes et `originalBodyHtml(content)` : **le corps entier**, historique imbriqué compris. Le transfert passe par la
  même fonction (`kind: 'forward'`) avec l'en-tête « Message transféré ».
- **Mobile** : `buildQuote(orig.from, orig.sentDate, quotedBody)` (`mail-compose.component.ts:475-497`, `:1700`) cite
  `bodyHtml || body` : le corps entier.
- **Vue chat** : `ConversationReplyComposer` (api-mail, task-487) cite le dernier message du fil de la même façon
  (`blockquote`, « Le …, {nom} a écrit : »).
- **Le découpage existe côté serveur** : `ConversationQuoteSplitter` (task-487) sépare le texte propre d'un message de
  l'historique qu'il cite, en ne repliant que le texte retrouvé dans son parent, avec un indicateur « découpage sûr ».
  La vue chat le rend déjà par message (`NewText`, `IsSplitSafe`, `HasRichContent`). C'est la règle à réutiliser :
  **une seule règle, côté serveur**, jamais une seconde heuristique dans chaque client.
- **Les participants du fil sont connus côté serveur** : `ConversationParticipants.Of` (task-487, corrigé en recette
  pour la note à soi-même). La rédaction classique ne connaît que le message d'origine (De, À, Cc).
- **La signature** s'insère avant le repère de citation (weda2) : inchangé.
- **Les pièces jointes d'origine ne sont jamais renvoyées** par une réponse, seulement mentionnées (« [Pièce jointe :
  …] ») : inchangé.
- **api-mcp** : l'US ajoute une route et un champ de requête optionnel ; elle ne retire rien. À confirmer par
  `python Tools/contracts/mcp_impact.py check` au `/develop`.

## Objective

Quand le médecin répond, la citation ne reprend que ce que son correspondant vient d'écrire : le texte propre du
message auquel il répond. Le fil reste relié par les en-têtes `In-Reply-To` et `References`, et le logiciel du
correspondant le regroupe. Quand un destinataire nouveau entre dans l'échange, la citation n'y part pas sans que le
médecin l'ait voulu.

### Règles

- **Texte propre** : le texte du message auquel on répond, sans la citation qu'il porte, tel que le rend le découpage
  serveur. Sa mise en forme est celle du texte (paragraphes et retours à la ligne).
- **Doute** : découpage non sûr, ou texte propre porteur d'une mise en forme riche (un tableau, par exemple des
  résultats) → la citation reprend **tout le message**, en HTML, comme aujourd'hui.
- **Message sans parent dans le fil** (premier message) : son texte propre est son corps entier.
- **Destinataire nouveau** : une adresse (À, Cc) absente des participants du fil, la boîte exclue. Le contrôle se fait
  à chaque changement de destinataires et juste avant l'envoi. Retirer le destinataire nouveau rétablit la citation,
  sauf si le médecin a décoché la case.
- **Case « Inclure le message d'origine »** : la décocher retire le bloc cité (en-tête « a écrit » compris), la
  recocher le remet. Le texte saisi par le médecin et sa signature ne sont jamais touchés.
- **Transfert** : inchangé (message entier, en-tête « Message transféré »).
- **Vue chat** : la réponse cite le texte propre du dernier message du fil (règle de doute incluse) ; la case est
  sous la saisie. Les destinataires de la vue chat sont les participants du fil : aucun destinataire nouveau possible.

### Contrat (proposé, à confirmer au `/develop`)

- `GET api/v1/mail/{messageId}/reply-quote` → `ReplyQuoteDto` : expéditeur, date, `Text` (texte propre),
  `IsWholeMessage` (vrai = doute, citer `Html`), `Html` (corps entier, rempli seulement quand `IsWholeMessage`),
  `Participants` (participants du fil, boîte exclue). Erreurs en `ProblemDetails` (règle 12) : 404 message inconnu.
- `ConversationReplyRequestDto.IncludeOriginal` (booléen, vrai par défaut) : faux → aucune citation dans la réponse
  composée par le serveur.

## Definition of Done

- [ ] Build passes on every listed repo (0 errors).
- [ ] Tests pass on every listed repo (0 failures).
- [ ] **dtos-mss** : `ReplyQuoteDto`, `ConversationReplyRequestDto.IncludeOriginal` ; paquet publié, consommateurs
      .NET montés ; miroirs TypeScript sur les deux clients.
- [ ] **api-mail** : route de citation de réponse ; `ConversationReplyComposer` cite le texte propre et respecte
      `IncludeOriginal`. Le découpage réutilise `ConversationQuoteSplitter` (aucune règle dupliquée).
- [ ] Tests unitaires : texte propre d'une réponse Thunderbird, Outlook, Mailiz et plateforme (corpus anonymisé de
      task-487) ; doute → message entier ; tableau dans le texte propre → message entier ; premier message du fil →
      corps entier ; `IncludeOriginal` faux → aucune citation.
- [ ] **Test d'intégration de bout en bout (règle 1b)** pour `GET api/v1/mail/{messageId}/reply-quote` : un fil de
      trois messages déposé dans GreenMail ; pour la dernière réponse du confrère, qui cite l'historique,
      `Text` ne contient que son texte propre (aucune ligne de l'historique) et `IsWholeMessage` est faux ;
      `Participants` porte les participants du fil sans la boîte ; un message dont la citation n'est pas retrouvée
      rend `IsWholeMessage` vrai et `Html` complet. Cas d'échec : identifiant inconnu → 404 en `ProblemDetails`.
      Vu rouge.
- [ ] **Test d'intégration de bout en bout (règle 1b)** pour `POST …/conversation/{messageId}/reply` : le message reçu
      par GreenMail cite le texte propre du dernier message et **aucune ligne de l'historique imbriqué** ; avec
      `IncludeOriginal` faux, il ne porte ni en-tête « a écrit » ni `blockquote`, et garde `In-Reply-To` et
      `References`. Vu rouge.
- [ ] **weda2 (`client-angular`)** : Répondre / Répondre à tous citent le texte propre (ou le message entier en cas de
      doute) ; case « Inclure le message d'origine » ; retrait de la citation vers un destinataire nouveau, message
      « Citation retirée : … » et « Remettre la citation » ; transfert inchangé ; vue chat : case sous la saisie.
      Tests de composant : citation du texte propre, doute, case décochée puis recochée sans toucher au texte saisi ni
      à la signature, destinataire nouveau ajouté puis retiré, « Remettre la citation », transfert intact.
- [ ] **Mobile (`client-mobile`)** : même comportement dans la rédaction et dans la vue chat. Tests de composant
      équivalents.
- [ ] Scénario **E2E-QUOTE-001** ajouté dans `Api/Mail/e2e/scenarios.yml` (version 1, mobile : requis, angular :
      requis) et implémenté dans les deux clients : répondre à un message qui cite un historique ; la réponse relue du
      serveur ne contient que le texte propre du message d'origine.
- [ ] Scénario **E2E-QUOTE-002** ajouté (version 1, mobile : requis, angular : requis) et implémenté dans les deux
      clients : ajouter en copie un confrère absent de l'échange ; « Citation retirée » s'affiche ; la réponse relue
      du serveur ne porte aucune citation ; puis « Remettre la citation » la rétablit.
- [ ] Scénario **E2E-QUOTE-003** ajouté (version 1, mobile : requis, angular : requis) et implémenté dans les deux
      clients : dans la vue chat, décocher « Inclure le message d'origine » ; la réponse relue du serveur ne porte
      aucune citation.
- [ ] Libellés en français ; `data-testid` sur la case, le message de retrait et « Remettre la citation ».
- [ ] Aucune donnée de santé en clair dans les logs : ni corps, ni citation, ni texte saisi.

## Manual Test Plan

1. Backend : `cd Api/Mail && dotnet run` (ou l'AppHost). weda2 : `cd Client/Angular/front && npm run start:weda2`.
   Mobile : `cd Client/Mobile && npm start`.
2. Préparer un fil avec un confrère : un message reçu, votre réponse, puis sa réponse depuis Thunderbird ou Outlook,
   qui cite tout l'historique.
3. weda2, ouvrir la dernière réponse du confrère, « Répondre » : la citation ne contient que ce qu'il vient d'écrire,
   pas votre message précédent ni le premier. Envoyer ; dans la boîte du confrère, la réponse est rangée dans le fil.
4. « Répondre à tous », ajouter en copie un confrère qui n'était pas dans l'échange : « Citation retirée : … ne faisait
   pas partie de l'échange » s'affiche et la citation disparaît. Retirer ce destinataire : la citation revient.
   Le rajouter, puis « Remettre la citation » : elle revient malgré lui.
5. Décocher « Inclure le message d'origine » : la citation disparaît, votre texte et votre signature restent.
   Recocher : elle revient.
6. Répondre à un message dont le logiciel cite l'historique d'une façon inconnue (ou mal formée) : la citation reprend
   tout le message.
7. « Transférer » : le message entier part, comme avant.
8. Vue chat (weda2 et mobile) : répondre, puis dans la boîte du confrère, la citation ne reprend que son dernier
   message. Décocher la case sous la saisie, répondre : aucune citation.
9. Mobile : refaire 3 à 5 dans la rédaction.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — minimisation des données échangées, sans exigence DSR nouvelle
- **Exigences DSR honorées** : non applicable — la réponse reste un message MSSanté ordinaire, déjà conforme
- **INS** : non applicable — aucune identité patient manipulée
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel ; hors ligne sans carte, l'envoi attend la
  confirmation par la carte (task-320)
- **Habilitations** : personnes rattachées à la boîte sous verdict récent de l'opérateur (règle 14) ; la route de
  citation lit la boîte de la personne, comme la lecture d'un message
- **Interop CI-SIS** : non applicable pour le contenu ; transport inchangé (`In-Reply-To`, `References`, RFC 5322)
- **Tracé PGSSI-S** : aucun acte nouveau — le choix de citer n'est pas tracé ; l'envoi reste tracé au nom de la
  personne réelle (trace `MailReply`, famille `HealthDataAccess`, 3 653 jours)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base de la boîte ; aucune donnée nouvelle stockée
- **AIPD / impact RGPD** : à mettre à jour — mesure de minimisation (RGPD art. 5.1.c) et de secret partagé (CSP
  L.1110-4) : moins de données de santé recopiées, aucune vers un destinataire nouveau sans choix du médecin

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et (task-530 en done-) → develop @be44d483 ;
> `dtos-mss` fix/hpf-task-530-supprimer-les-routes-de-diagnostic-ia-et (task-530 en done-) → develop @4beaef6d.

- `api-mail` (pushed) : feat/hpf-task-488-reponse-ne-citer-que-le-message-d — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-488-reponse-ne-citer-que-le-message-d
- `client-mobile` (pushed) : feat/hpf-task-488-reponse-ne-citer-que-le-message-d — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-488-reponse-ne-citer-que-le-message-d
- `api-mcp` (pushed) : feat/hpf-task-488-reponse-ne-citer-que-le-message-d — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/hpf-task-488-reponse-ne-citer-que-le-message-d
- `client-angular` (pushed, TFS) : feat/hpf-task-488-reponse-ne-citer-que-le-message-d — depuis feature/nova-mss-weda-integration
- `dtos-mss` (paresseuse) : feat/hpf-task-488-reponse-ne-citer-que-le-message-d — créée par /develop au premier contrat touché

## Develop log

**Serena** : non utilisé, repli git grep (localisation par lecture ciblée et `git grep`).

### Ordre et commits
- `dtos-mss` : `6926f18` — `ReplyQuoteDto`, `ConversationReplyRequestDto.IncludeOriginal`. Publié en **667.0.0** (CI GitHub).
- `api-mail` : `0cde1bf3` (bump 667.0.0), `bc88cee2` (feature), `a88a9b65` (passe qualité). Poussé.
- `api-mcp` : `5141389` (feature), `1470842` (passe qualité). Poussé.
- `client-mobile` : `8e10968` (feature), `3cc2b88d` (passe qualité). Poussé.
- `client-angular` : `c9fe1f4e` (feature), `d21de989` (passe qualité), sur la branche `feat/*` tirée de
  `feature/nova-mss-weda-integration`. `front/.claude/compact-log.txt` (modifié par un hook) n'est pas commité.

### Ce qui est fait
- **api-mail** : `GET api/v1/Mail/{messageId}/reply-quote` (`ConversationController`, gabarit absolu `~/`) rend
  `ReplyQuoteDto`. Le texte propre est découpé par `ReplyQuotes.Of`, qui réutilise `ConversationQuoteSplitter`
  (aucune règle dupliquée). En cas de doute (découpage non sûr ou tableau dans le texte propre), le message entier.
  `ConversationReplyComposer` cite ce texte propre et respecte `IncludeOriginal` ; `In-Reply-To`/`References` gardés.
  Le log ne porte que le genre de citation (« message entier » / « texte propre »), jamais le texte.
- **api-mcp** : `reply_to_message` lit d'abord le message par la route de l'assistant (lecture tracée), puis la
  citation par `reply-quote` ; repli sur le texte entier sans Message-ID, sur 404, ou en cas de doute.
- **client-mobile / client-angular** : rédaction (Répondre / Répondre à tous) avec citation du texte propre,
  case « Inclure le message d'origine », retrait vers un destinataire nouveau (« Citation retirée : … »,
  « Remettre la citation »), contrôle juste avant l'envoi (adresse tapée sans Entrée), transfert inchangé ; vue chat :
  case sous la saisie, portée par la soumission et gardée par « Réessayer ».
- **Catalogue e2e** : E2E-QUOTE-001, -002, -003 (version 1, mobile et angular requis) dans `Api/Mail/e2e/scenarios.yml`,
  implémentés dans `Client/Mobile/e2e/specs/functional.spec.ts` et `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`.

### Règle 1b — preuves rouges (mutation, puis restauration)
- **api-mail**, 5 tests d'intégration dans `ConversationEndToEndTests` (GreenMail + PostgreSQL du fixture, boîtes
  4883-4887) : texte propre d'une réponse qui cite l'historique (`Text` sans ligne de l'historique, `IsWholeMessage`
  faux, `Participants` sans la boîte) ; doute → message entier avec `Html` ; identifiant inconnu → 404 ProblemDetails ;
  réponse de conversation relue dans GreenMail sans l'historique imbriqué ; `IncludeOriginal` faux → ni en-tête
  « a écrit » ni `blockquote`, `In-Reply-To`/`References` présents.
  Mutations, toutes rouges : A citer tout le texte (comportement d'avant) ; B la case ignorée ; C jamais de doute ;
  D rouge également (détail de la mutation non conservé). Les tests de la route **nouvelle** `reply-quote` (404 en
  ProblemDetails, `Participants` sans la boîte) sont de plus rouges sur le code d'avant : la route absente rend un 404
  vide, sans `problem+json` (constat du relecteur, revue anticipée passage 1).
- **api-mcp** : `ReplyToMessage_ToAMessageQuotingItsHistory_QuotesOnlyItsOwnText` et
  `ReplyToMessage_WhenApiMailDoubtsTheSplit_QuotesTheWholeMessage` (vraie pile HTTP MCP, api-mail simulé). Mutation
  `quote.IsWholeMessage` → `!quote.IsWholeMessage` : rouge (DoesNotContain), restaurée.
- **client-mobile** (tests de composant) : M1 citation entière → 4 rouges ; M2 destinataire nouveau ignoré → 2 rouges ;
  M3 contrôle avant envoi retiré → 1 rouge ; M4 case du chat ignorée → 1 rouge. Fichiers restaurés à l'identique (cmp).
- **client-angular** (tests de composant) : M1 citation entière → 6 rouges ; M2 destinataire nouveau ignoré → 2 ;
  M3 `settleQuoteBeforeSend` retiré → 1 ; M4 case du chat forcée à vrai → 1. Restaurés.
- **e2e** : les scénarios E2E-QUOTE-001/002/003 compilent (`tsc --noEmit` sur les deux projets e2e) mais n'ont **pas**
  été joués en `--serve-only` dans `/develop` : `/e2e` les jouera (scénarios créés) sur les deux clients, avec le socle.

### Contrat (Step 4c)
`python3 Tools/contracts/contract_impact.py check` : **aucun impact** pour api-mcp, client-mobile et client-angular
(seuls des avertissements de lecture tolérante préexistants). Premier passage en code 2 (« surface introuvable »,
route reply-quote) : l'analyseur ignorait les gabarits d'action absolus `~/…` d'ASP.NET. Corrigé dans le plan de
contrôle (`controller_routes` lit un gabarit `~/` sans le préfixe du contrôleur), avec un test vu rouge par mutation ;
banc de `test_mcp_impact.py` étendu (`ReplyQuoteDto`, `ConversationController`, fichiers lus sur la branche) ;
55/55 tests de l'outil verts.

### Passe qualité (§Q, /simplify)
- **api-mail** : un commentaire reformulé (motif S125 du contrôle 2b). Écartés : HTML de citation porté par
  `ConversationQuote` (gain minime), tracé de la lecture par `reply-quote` (changement de comportement d'audit, à voir
  en revue), chargement allégé du fil (hors diff).
- **api-mcp** : la citation est tronquée par `MessageText.OfAsync` (comme toute citation), gabarit de route journalisé
  écrit en ligne. Écartés : appels en parallèle (comportement), stub allégé (il reflète le contrat réel).
- **client-mobile / client-angular** : `newcomers` réutilise `normalizeAddress` avec un seul `Set` ; message de retrait
  en une forme ; mobile : locator e2e `editor-area` existant. Écartés : contrôleur de citation extrait, liste des
  adresses connues servie par api-mail, annulation de la requête en vol, regex d'en-tête partagée avec la correction
  orthographique, boucle de sondage e2e factorisée.
- Contrôles 2b : propres sur les quatre dépôts après correction.
- **Piège relevé** : `mail-compose.component.scss` (mobile) est à la limite de son budget d'erreur (8 kB). Le style
  ajouté le dépassait de 196 octets et cassait `npm run build` ; remplacé par les utilitaires Ionic
  (`ion-margin-top`, `ion-display-block`) et un `ion-note color="warning"`, sans SCSS.

### Vérification
- api-mail : build 0 erreur, 0 avertissement ; suite complète verte (domain 388, infrastructure 752, api 1483,
  application 4633, intégration 1529), marqué vert @a88a9b65.
- api-mcp : build 0 avertissement ; 793/793, marqué vert @1470842.
- client-mobile : build OK ; 2389/2389 ; `tsc` e2e OK ; marqué vert @3cc2b88d.
- client-angular : `npm run build` OK ; `npm test` complet (`nx run-many -t test`) vert ; poussé, marqué vert @d21de989
  (l'empreinte inclut `front/.claude/compact-log.txt`, modifié par un hook et jamais commité).

### DOD — auto-contrôle
Contrat dtos-mss publié et miroirs TS ; route de citation et composeur ; tests unitaires (corpus de task-487 :
Thunderbird, Outlook, Mailiz, plateforme ; doute ; tableau ; premier message ; `IncludeOriginal` faux) ; deux
tests d'intégration 1b vus rouges ; weda2 et mobile (rédaction + vue chat, tests de composant) ; E2E-QUOTE-001/002/003
au catalogue et dans les deux clients (jeu par `/e2e`) ; libellés français et `data-testid` ; aucune donnée de santé
dans les logs.

### Reprise 1 après /e2e (décision humaine du 2026-12-15)
- **E1** — E2E-QUOTE-002 : la seconde réponse reprenait l'adresse que la première avait fait entrer dans l'échange.
  Correctif : une seconde adresse nouvelle (`secondNewcomer`), distincte, dans les deux clients (mobile `e583930`,
  Angular `d07d4bee`). Code applicatif inchangé. **Rouge** : `/e2e` du 2026-12-15, deux clients, après `retries: 1`.
  **Vert seul** : `run.mjs --serve-only` (Angular, backend commun), puis `--grep "E2E-QUOTE"` : 3/3 verts sur weda2
  et 3/3 sur mobile ; rejoué derrière un parcours qui consomme le seed (`--grep "E2E-MAIL-002|E2E-QUOTE-002"`, mobile) :
  vert. Démontage complet.
- Prévention : `conventions/e2e.md`, entrée « scenario-qui-se-rejoue-lui-meme » (écrite à l'arrêt).
- Vérification : `tsc` e2e des deux clients OK. Mobile : build OK, suite 2389/2389 (un échec isolé au premier passage,
  non reproduit sur trois passes suivantes, nom non capturé : flaky noté), marqué vert @e583930. Angular : build et
  `npm test` verts, marqué vert @d07d4bee.
- Serena : non utilisé (correctif limité aux deux specs e2e), repli git grep.

### Reprise 2 après /review --code (passage 3)
- **C1** — `scenarios.yml`, E2E-QUOTE-002 `attendu` : « un second confrère absent de l'échange en copie (le premier en
  fait désormais partie) ». Version inchangée (1). `yaml.safe_load` OK. api-mail `9c7b2a86`.
- **C2** — seconde réponse d'E2E-QUOTE-002, deux clients : `not.toContainText(original)` sur l'éditeur avant
  « Remettre la citation ». **Rouge** par mutation (`--serve-only`, `--retries=0`) : assertion retournée en
  `toContainText(original)`, échec vu sur weda2 et sur mobile (« Received string: "" », l'éditeur est bien vidé de la
  citation), spec restauré par `git checkout`. L'assertion est donc évaluée à cet endroit du parcours. Mobile `c1a6980`, Angular `08834497`.
- **C3** — commentaire `ConversationEndToEndTests.cs:35` : cite `ReplyQuoteController` pour la citation. api-mail `9c7b2a86`.
- **D1** (défaut réel trouvé à l'auto-contrôle, même reprise) — au rejeu `--serve-only` de C2, E2E-QUOTE-001 Angular
  est tombé 2 fois sur 4 : l'éditeur ne portait que l'en-tête « Le … a écrit : », sans texte cité. Cause : le serveur
  peut rendre un texte propre vide (corps pas encore analysé), et les deux clients bâtissaient alors une citation
  réduite à son en-tête. Correctif : sans texte, et sans HTML pour un message entier, la réponse cite le message
  ouvert (même repli qu'en cas d'erreur du serveur). **Rouge** avant le correctif : mobile, 2 tests Karma
  (`mail-compose.component.spec.ts`, 2 FAILED / 145 SUCCESS) ; Angular, 2 tests vitest
  (`mail-compose-reply-quote.component.spec.ts`, 2 failed / 9 passed). **Vert** après : 147/147 et 11/11.
  e2e `--serve-only` : Angular `E2E-QUOTE` ×3 (`--repeat-each=3`) 9/9 verts, mobile ×2 6/6 verts. Démontage complet
  (ports et conteneurs libres). Côté serveur, rien n'est changé : la question de marquer un texte propre vide comme
  un doute reste ouverte (suggestion).
- Prévention D1 : `conventions/angular.md`, entrée « citation-serveur-vide » (un client ne bâtit jamais de citation
  sur un texte serveur vide).
- Vérification : api-mail build 0 erreur (suite complète rejouée par `/sonar`, qui pose le vert). Mobile : build OK,
  2391/2391, marqué vert @c1a6980. Angular : build et `npm test` verts, marqué vert @08834497.
- Serena : non utilisé (correctifs localisés dans `loadReplyQuote`, un seul appelant connu), repli git grep.

### Reprise 3 après /review --code (passage 4)
- **B1, cause établie** : l'ouverture du message lance son analyse et tient sa revendication (`MailPromotionClaim`).
  La demande de citation, partie aussitôt, voit le message « en cours d'analyse ailleurs » (`EnrichmentOutcome.InProgressElsewhere`)
  et le laisse à l'autre requête. `ConversationService.AnalyseMissingAsync` relisait alors le fil sans attendre, et
  le message revenait sans contenu. `ReplyQuotes.Of` rendait ensuite un texte propre vide présenté comme sûr.
- **Correctif serveur** (api-mail `55ee7e90`) :
  - `AnalyseMissingAsync` lit `InProgressElsewhere` et attend, au plus 8 s (relecture toutes les 250 ms), que le
    contenu soit écrit (`AwaitAnalysedElsewhereAsync`).
  - Si le message cité n'a toujours pas de texte : 503 `UnavailableException`, pour la citation (`GET …/reply-quote`)
    comme pour la réponse de la vue chat avec citation.
  - `ReplyQuotes.Of` : un corps sans texte n'est jamais un découpage sûr (doute).
  - `ConversationReplyComposer` : jamais d'en-tête de citation sans texte.
- **Preuves rouges**, vues avant le correctif :
  - intégration `TheReplyQuote_OfAMessageAnalysedElsewhere_WaitsForItsText_NeverAnEmptyOwnText` (revendication tenue
    par la doublure de verrou, puis rendue et le message analysé une seconde plus tard) : rouge, `Expected "Oui, je la
    vois jeudi." Actual ""`. C'est le défaut exact de l'e2e.
  - intégration `TheChatReply_ToAMessageWhoseTextNeverArrives_Is503_AndNothingLeaves` (503 problem+json, rien dans
    GreenMail) : rouge, la réponse partait en 200 avec un en-tête vide.
  - unitaires `ReplyQuotesTests.Of_ABodyWithoutText_IsNeverASafeEmptyOwnText` (×2) et
    `ConversationHelpersTests.Compose_AQuoteWithoutText_AddsNoQuoteHeader` (×2) : rouges.
- **Vert** : application `Conversation` 136/136 ; intégration `ConversationEndToEndTests` 24/24.
- **S1** (mobile `4fa7ec7`, Angular `5dc9092d`) : le repli sur citation vide garde les participants du fil rendus par
  le serveur. Rouge vu : mobile, 1 test Karma (la citation est retirée pour un participant plus ancien) ; Angular,
  1 test vitest. Vert : 148/148 et 193/193 (dossier mail-compose).
- **S2** : `conventions/csharp.md`, entrée « `EnrichEmailsAsync` : un message analysé ailleurs n'est pas encore en
  base ». L'entrée `conventions/angular.md` « citation-serveur-vide » renvoie à la cause serveur.
- **e2e `--serve-only`**, backend corrigé, `--retries=0` : Angular `E2E-QUOTE` ×3, 9/9 ; mobile ×2, 6/6. Démontage
  complet.
- **Vérification** :
  - api-mail : build 0 erreur, 0 avertissement. La suite complète est rejouée par `/sonar`, qui pose le vert.
  - Mobile : build OK, suite 2392/2392, marqué vert @4fa7ec7. Un premier passage, lancé en même temps que le build
    Angular, a eu un échec isolé hors périmètre (`ContactsPage`, timeout Jasmine de 5 s) ; il n'est pas reproduit seul.
  - Angular : build et `npm test` verts, marqué vert @5dc9092d.
- Serena : non utilisé (appelants de `AnalyseMissingAsync`, `ReplyQuotes.Of` et `Compose` lus dans
  `ConversationService`, un seul fichier), repli git grep.

### Reprise 4 après /review --code (passage 5)
- **B2** (api-mail `67630029`) — hors ligne, un message connu par ses seuls en-têtes ne peut pas être cité : `RequireContent` rend le 503 avec
  `QuotedMessageOffline` (« … pas disponible hors ligne : décochez « Inclure le message d'origine » pour répondre sans
  citation »), sans promettre d'attente ; même message pour `GET …/reply-quote` hors ligne. Sans citation, la réponse
  part en file comme avant. **Rouge** : `ConversationServiceTests.Reply_Offline_QuotingAMessageWithoutContent_IsRefusedWithTheWayOut`
  et `ReplyQuote_Offline_OfAMessageWithoutContent_SaysItIsUnavailableOffline` (message « Réessayez dans un instant »
  rendu), puis verts.
- **S3** — l'attente ne vise que les messages laissés à l'autre requête : elle cesse dès qu'il ne reste sans contenu
  que ce que l'enrichissement n'a pu lire (`Requested − AlreadyAnalysed − Analysed − InProgressElsewhere`).
  **Rouge** : `Load_WaitsOnlyForTheMessagesAnalysedElsewhere_NeverForAnUnreachableOne`, deux cas (34 relectures en 8 s
  au lieu de 3, puis au lieu de 2 quand l'autre requête a fini avant la première relecture), puis vert.
- **S4** (api-mcp `6672f3d`) — `ReplyTools` se replie sur le texte entier sur 503 comme sur 404. **Rouge** :
  `ReplyToMessage_WhenTheQuoteIsUnavailable_QuotesTheWholeMessage` (stub WireMock 503 problem+json), puis vert.
- **S5** — `…AnalysedElsewhere` se synchronise sur la demande de revendication reçue (`Claim.AskedAsync`) au lieu
  d'une seconde d'attente ; `…NeverArrives` relit GreenMail jusqu'à 5 s avant d'affirmer l'absence. **Mutation** :
  `ElsewhereWait` mis à zéro → `…AnalysedElsewhere` rouge, puis restauré.
- Incident de session : le `git checkout` qui défaisait cette mutation a aussi effacé les correctifs non commités du
  fichier ; ils ont été réappliqués à l'identique et rejoués (application 140/140, intégration 24/24). Prévention :
  mémoire de session (une mutation se défait par la mutation inverse, jamais par `git checkout` d'un fichier modifié).
- Prévention B2 : `conventions/csharp.md` (entrée `EnrichEmailsAsync`) dit qu'hors ligne on ne promet pas d'attente.
- Vérification :
  - api-mail : build 0 erreur et 0 avertissement ; application `Conversation` 140/140 ; intégration
    `ConversationEndToEndTests` 24/24. La suite complète est rejouée par `/sonar`.
  - api-mcp : build 0/0, suite 794/794, marqué vert @6672f3d.
  - Clients inchangés.
- Serena : non utilisé (`RequireContent` et `AwaitAnalysedElsewhereAsync` sont privés à `ConversationService` ;
  l'appelant api-mcp est lu directement), repli git grep.

### Reprise 5 après /review --code (passage 6)
- **B2 (récidive), preuve d'intégration** : `ConversationEndToEndTests.Offline_AMessageKnownByItsHeaders_CannotBeQuoted_TheRefusalSaysSo_AndTheBareReplyIsQueued`.
  Hors ligne (`box.Online = false`), pour un message connu par ses seuls en-têtes :
  - `GET …/reply-quote` et `POST …/conversation/{id}/reply` avec citation rendent 503 `application/problem+json`, avec
    `detail` = `QuotedMessageOffline` ;
  - aucun envoi n'est mis en file (compte des envois en attente inchangé) ;
  - `POST` sans citation rend 202 avec `queued: true`, et le compte augmente de 1.

  `QuotedMessageOffline` devient `public`, comme `EmptyText`, pour que le test d'intégration le lise. **Rouge par
  mutation** : `RequireContent` rendait toujours `QuotedMessagePending`, et le test a échoué (« Expected … pas
  disponible hors ligne, Actual … encore en cours de lecture »). La mutation a été défaite par la modification
  inverse, puis contrôlée.
- **S6** (api-mail `2fcaa810`) — les messages du fil sont enrichis d'abord, et leur seul compte rendu fixe l'attente.
  Les copies de réponses non synchronisées sont enrichies à part (`EnrichAsync`), et leur déficit n'abaisse plus la
  cible. **Rouge** : `ConversationServiceTests.Load_AnUnreadableReplyCopy_DoesNotCancelTheWaitForAMessageAnalysedElsewhere`
  (503 « Réessayez » au lieu d'attendre), puis vert.
- Prévention : `conventions/csharp.md` (entrée `EnrichEmailsAsync`) précise que l'attente ne vise que les messages du
  fil laissés à l'autre requête.
- Vérification : api-mail build 0 erreur et 0 avertissement ; application `Conversation` 141/141 ; intégration
  `ConversationEndToEndTests` 25/25. La suite complète est rejouée par `/sonar`. Clients et api-mcp inchangés.
- Serena : non utilisé (méthodes privées de `ConversationService`, appelants relevés par le relecteur au passage 6),
  repli git grep.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

Relecteur : sous-agent `reviewer` (indépendant). Serena : utilisé (5 recherches : appelants de
`ConversationReplyInput`, `QuotableHtml`, implémentations d'`IConversationService` ; `buildQuotedBody` / `quoteBlock`
côté client-angular), repli git grep pour client-mobile et api-mcp.

**Approved at** : dtos-mss `6926f18` · api-mail `a88a9b65` · api-mcp `1470842` · client-mobile `3cc2b88d` ·
client-angular `d21de989`.

**Contrat (4c)** — `contract_impact.py check`, code 0 :
- api-mcp : aucun impact
- client-mobile : aucun impact
- client-angular : aucun impact

**Règle 1b** — comportement → test d'intégration → preuve rouge :

| Comportement | Test (`ConversationEndToEndTests`, GreenMail + PostgreSQL) | Preuve rouge |
|---|---|---|
| reply-quote : texte propre, `IsWholeMessage` faux, participants sans la boîte | `TheReplyQuote_OfAReplyThatQuotesTheHistory_IsOnlyItsOwnText_WithTheThreadParticipants` | mutation A ; route absente avant |
| reply-quote : doute → message entier, `Html` complet | `TheReplyQuote_OfAMessageWhoseQuoteIsNotFound_IsTheWholeMessage` | mutation C |
| reply-quote : inconnu → 404 ProblemDetails | `TheReplyQuote_OfAnUnknownMessage_Is404_InProblemDetails` | route absente avant |
| réponse de conversation : texte propre, sans historique imbriqué | `TheChatReply_QuotesOnlyTheOwnTextOfTheLastMessage_NeverTheNestedHistory` | mutation A |
| réponse de conversation, `IncludeOriginal` faux : ni en-tête ni blockquote, fil gardé | `TheChatReply_WithoutTheOriginal_HasNoQuote_ButStaysInTheThread` | mutation B |
| api-mcp `reply_to_message` : texte propre / doute | `ReplyToMessage_ToAMessageQuotingItsHistory_QuotesOnlyItsOwnText`, `ReplyToMessage_WhenApiMailDoubtsTheSplit_QuotesTheWholeMessage` | mutation `IsWholeMessage` inversée |
| clients : citation, case, destinataire nouveau, remise | E2E-QUOTE-001/002/003 | à jouer par `/e2e` |

**Règle 14** : `[TraceExempt]` sur reply-quote conforme à la route de contenu voisine (lecture tracée au passage à
« lu ») ; aucun acte nouveau ; accès par le verdict de l'opérateur (`UserContextEnricherMiddleware`). Logs sans texte.

#### Suggestions (non bloquantes)
- api-mcp `ReplyTools.cs:144` : seul le 404 se replie sur le texte entier ; un 5xx de reply-quote fait échouer l'outil
  alors que le texte entier est déjà lu.
- client-angular `reply-quote.util.ts:17-31` : `stripQuote` coupe à la **première** occurrence de l'en-tête
  « Le … a écrit : » ; un paragraphe saisi qui en a la forme serait pris pour la citation. Même heuristique que
  `spelling-correction.util.ts` (task-376) ; cas rare.

#### Arbitrage humain (non bloquant, à trancher au merge)
- Un **brouillon de réponse rouvert** n'a pas de citation pilotée : un destinataire nouveau ajouté ensuite ne retire
  pas la citation enregistrée. Hors du périmètre strict de la DoD. Recommandation de la forge : task de suivi.

### Passage 2 (/e2e rouge, décision humaine du 2026-12-15) — reprise

#### À corriger par la reprise
- **E1** — E2E-QUOTE-002 rouge sur les deux clients : la seconde réponse remet en copie l'adresse que la première a
  fait entrer dans l'échange. Donner à la seconde réponse une **seconde adresse nouvelle**, distincte de la première,
  dans `Client/Mobile/e2e/specs/functional.spec.ts` et `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`.
  Code applicatif inchangé. Rejouer les seuls E2E-QUOTE en `--serve-only`, puis `/e2e` et `/review`.


### Passage 3 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : non utilisé, repli git grep. Contrat : aucun impact × 3 (code 0).
E1 corrigé dans les deux specs (adresse distincte, assertions et préconditions intactes, parité). Passe Sonar
`1aea5337` (route déplacée dans `ReplyQuoteController`) : route identique, règles 12 et 14 respectées, aucun conflit
de route, test d'intégration HTTP inchangé.

#### À corriger par la reprise
- **C1** — `Api/Mail/e2e/scenarios.yml` (E2E-QUOTE-002, `attendu`) décrit encore « une seconde réponse au même
  message, avec le même confrère en copie » : le déroulé faux d'E1. Écrire « avec un second confrère absent de
  l'échange en copie », version inchangée (1), puis relire le YAML (`yaml.safe_load`).
- **C2** (défaut réel, même passe) — seconde réponse d'E2E-QUOTE-002 : vérifier que la citation a disparu **avant** le
  clic sur « Remettre la citation » (`not.toContainText(original)`), dans les deux clients.
- **C3** (défaut réel, même passe) — commentaire périmé `ConversationEndToEndTests.cs:35` : la route reply-quote est
  servie par `ReplyQuoteController`.

#### Arbitrage humain
- Inchangé (passage 1) : brouillon de réponse rouvert, à trancher au merge.

### Passage 4 (revue anticipée, après la reprise 2) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : non sollicité (correctif limité à une méthode privée par client), repli
git grep (4 recherches). Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact
(code 0). C1, C2 (preuve par mutation, deux clients) et C3 corrigés. Garde client D1 : aucune régression sur les cas
existants (texte propre, doute HTML, doute texte, erreur serveur, session changée).

#### À corriger par la reprise
- **B1** (nouveau, né du correctif D1) — le texte propre vide vient du serveur : `ReplyQuotes.Of`
  (`Api/Mail/src/Application/Helpers/ReplyQuotes.cs`) rend `("", IsWholeMessage: false)` quand le corps lu est vide.
  La garde client masque le symptôme, mais E2E-QUOTE-001 casserait quand même (le repli cite l'historique), et la
  réponse de la vue chat (`POST …/conversation/{id}/reply`, `ConversationReplyComposer`) peut envoyer un en-tête
  « … a écrit : » sans texte. À faire : établir pourquoi le corps arrive vide ; côté serveur, ne jamais rendre un texte
  propre vide présenté comme sûr (analyser ou traiter comme doute) ; ne jamais composer d'en-tête de citation sans
  texte ; deux tests d'intégration vus rouges (reply-quote, et réponse chat relue dans GreenMail) ; rejeu
  `--serve-only` d'E2E-QUOTE-001 sur les deux clients.
- **S1** (défaut réel, même passe) — dans le repli client sur texte vide, garder `quote.participants` rendus par le
  serveur au lieu des seules adresses du message ouvert (mobile et Angular).
- **S2** (même passe) — compléter la prévention : `conventions/angular.md` « citation-serveur-vide » renvoie au défaut
  serveur, et une consigne côté C# (`conventions/csharp.md`) ou le test d'intégration le verrouille.

#### Arbitrage humain
- Inchangé (passage 1) : brouillon de réponse rouvert, à trancher au merge.

### Passage 5 (revue anticipée, après la reprise 3) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : indisponible (session non ouverte par le relecteur), repli git grep
(5 recherches). Contrat : api-mcp aucun impact ; client-mobile aucun impact ; client-angular aucun impact (code 0).
B1 corrigé à la source : la cause `InProgressElsewhere` est établie, deux tests d'intégration ont été vus rouges et
E2E-QUOTE a été rejoué. S1 et S2 sont corrigés. Les règles 12 et 14 sont respectées.

#### À corriger par la reprise
- **B2** (nouveau, né de la reprise 3) — hors ligne, `ReplyCheckedAsync` refuse en 503 une réponse avec citation dont
  le dernier message n'est connu que par ses en-têtes, avec « Réessayez dans un instant ». Réessayer n'aboutira jamais :
  avant la reprise, la réponse partait en file. Correction : hors ligne, un refus qui dit vrai, en `ProblemDetails`
  (« le message cité n'est pas disponible hors ligne : décochez « Inclure le message d'origine » pour répondre sans
  citation »). Même message exact pour `GET …/reply-quote` hors ligne. Tests unitaires hors ligne avec
  `HasContent: false`, vus rouges : la réponse avec citation est refusée avec ce message, la réponse sans citation est
  mise en file.
- **S3** (défaut réel, même passe) — `AwaitAnalysedElsewhereAsync` attend tant qu'un message **quelconque** du fil
  n'a pas de contenu. Il ne doit attendre que les messages laissés à l'autre requête, sinon un message injoignable
  coûte 8 s à chaque ouverture.
- **S4** (même passe) — api-mcp `ReplyTools` : se replier aussi sur le texte entier quand `reply-quote` rend 503, et
  pas seulement sur 404.
- **S5** (même passe) — tests d'intégration de la reprise 3 :
  - `…NeverArrives` : attendre GreenMail avec une borne avant d'affirmer l'absence de message ;
  - `…AnalysedElsewhere` : se synchroniser sur l'appel de revendication reçu, plutôt que sur `Task.Delay(1 s)`.
- Prévention : `conventions/csharp.md` (entrée `EnrichEmailsAsync`) dit aussi qu'hors ligne on ne promet pas
  d'attente.

#### Arbitrage humain
- Hors ligne, faut-il envoyer la réponse sans citation au lieu de la refuser ? C'est un choix produit. La forge refuse
  avec un message explicite, et le médecin garde la décision.
- Toujours ouvert depuis le passage 1 : la citation d'un brouillon de réponse rouvert, à trancher au merge.

### Passage 6 (revue anticipée, après la reprise 4) — CHANGES REQUESTED

Relecteur : sous-agent `reviewer`. Serena : utilisé (3 recherches : `AwaitAnalysedElsewhereAsync`, `RequireContent`,
`GetUnsyncedReplyCopiesAsync`), complété par git grep. Contrat : api-mcp aucun impact ; client-mobile aucun impact ;
client-angular aucun impact (code 0). Le code de B2 est juste. S3, S4 et S5 sont corrigés. Les règles 12 et 14 sont
respectées.

#### À corriger par la reprise
- **B2 (récidive)** — preuve d'intégration manquante (règle 1b) pour le refus hors ligne. Un test d'intégration
  (`box.Online = false`, message connu par ses en-têtes) doit vérifier trois choses :
  - `GET reply-quote` rend 503 problem+json, avec un `detail` égal à `QuotedMessageOffline` ;
  - `POST reply` avec citation rend le même 503 et ne met rien en file ;
  - `POST reply` sans citation rend `Queued = true`.

  Le test doit être vu rouge (mutation de la condition `IsOnlineMode` dans `RequireContent`).
- **S6** (défaut réel, même passe) — `leftWithout` compte aussi les copies de réponses non synchronisées, qui
  n'entrent jamais dans le fil. Une copie illisible abaisse donc à tort la cible de l'attente. Ne compter que les
  messages du fil, avec un test unitaire vu rouge (une copie illisible et un message laissé à l'autre requête :
  l'attente doit avoir lieu).
- Prévention : `conventions/csharp.md` dit que l'attente ne vise que les messages du fil laissés à l'autre requête.

#### Arbitrage humain
- Inchangés : hors ligne, faut-il refuser ou envoyer sans citation ? Et la citation d'un brouillon de réponse rouvert.
  Les deux se tranchent au merge.

### Passage 7 (revue anticipée, après la reprise 5) — APPROVED

Relecteur : sous-agent `reviewer`. Serena : utilisé (3 recherches : `QuotedMessageOffline`, `GetUnsyncedReplyCopiesAsync`,
`GetPendingSendsCountAsync`), complété par git grep. Contrat : api-mcp aucun impact ; client-mobile aucun impact ;
client-angular aucun impact (code 0). B2 est prouvé de bout en bout (mutation vue rouge). S6 est corrigé (unitaire vu
rouge). Aucun constat des passages 1 à 6 n'est revenu. Les règles 12 et 14 sont respectées.

**approved at** : api-mail `2fcaa810` · api-mcp `6672f3da` · client-mobile `4fa7ec7a` · client-angular `5dc9092d` ·
dtos-mss `6926f18a`.

#### Suggestions (non bloquantes)
- Un message du fil et une copie dans le même dossier coûtent deux appels `EnrichEmailsAsync` (cas rare).
- Le résumé XML de `QuotedMessageOffline` (« la réponse part sans citation ») est à reformuler : la réponse est
  refusée, et le médecin peut répondre sans citation.
- « Rien en file » est lu par `GetPendingSendsCountAsync`, qui ne compte que les envois en attente de confirmation.

#### Arbitrage humain (non bloquant, à trancher au merge)
- Hors ligne : faut-il refuser la réponse avec citation (choix actuel, avec un message qui donne la sortie) ou
  l'envoyer sans citation ?
- La citation d'un brouillon de réponse rouvert (passage 1).

### Validation finale (/review, 2026-12-16) — APPROVED
- Synchronisation : `origin/develop` fusionné dans api-mail (`be8332c3`, conflit des verrous NuGet résolu sur Dtos 667.0.0), dtos-mss et client-mobile ; `origin/feature/nova-mss-weda-integration` dans client-angular ; api-mcp déjà à jour.
- Build + suites complètes rejoués après fusion, verts : api-mail (domain 388, application 4 649, infrastructure 757, api 1 453, intégration 1 533 / 18 ignorés), client-mobile 2 400, client-angular (12 tâches Nx), dtos-mss build 0 erreur ; api-mcp : vert de /develop réutilisé (6672f3da, 794).
- DOD vérifiée ; verrous 1b et e2e (E2E : vert, socle + 3 scénarios) ; contrat : aucun impact × 3. Aucun diff de code postérieur à l'approbation, hors fusions.

## Sonar log
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,9 %
- Phase 1 — Issues fixées : 1 (smell `external_roslyn:ASP0018`, paramètre de route `version` inutilisé : la route
  reply-quote passe dans `ReplyQuoteController`, sous le préfixe partagé `api/v{version}/Mail` — commit `1aea5337`)
- Phase 1 — Tests ajoutés : 0 (couverture du nouveau code déjà à 98,9 %)
- Phase 2 (legacy) : non jouée (best-effort ; la dette restante est antérieure à la task)
- Build / tests : ✓ green (Release, cinq suites avec couverture, deux passes)
- Analyses : 2 · `conventions/csharp.md` : entrée ASP0018 créée
- **Ré-analyse après les reprises 2 à 5** (api-mail `2fcaa810`, 2026-12-15) :
  - build Release vert ;
  - suites avec couverture : domain 388, application 4 642 (1 ignoré), infrastructure 752, api 1 483,
    intégration 1 532 (18 ignorés), 0 échec ;
  - Quality Gate OK, new coverage 99,1 %, nouveau code sans constat, d'où 0 correction et 0 itération de nettoyage ;
  - vert marqué @2fcaa810.
- Outil de contrat : banc `test_mcp_impact.py` suivi (`ReplyQuoteController.cs`), `check` : aucun impact × 3

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK (fenêtre précédente) | OK | → |
| New coverage | — | 99,1 % (98,9 % avant les reprises) | — |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Lint log

### client-angular (`/lint-angular`)
- Commande : `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --head=HEAD --parallel=3
  --projects=tag:scope:mss` (sans cache).
- Baseline : **0 erreur** sur les 4 projets touchés (avertissements préexistants : 51, 6, 52). Itérations : 0.
- Aucun correctif, aucun commit. Build + tests : vert de `/develop` (d21de989) inchangé.
- **Après les reprises** (Angular `5dc9092d`, 2026-12-15) : même commande, code 0, **0 erreur**, 0 itération, aucun
  commit. Build + tests : vert de `/develop` (@5dc9092d) inchangé.

## Lint mobile log
- `npm run lint` : **All files pass linting** (0 erreur, 0 avertissement). Itérations : 0, aucun commit.
- Build + tests : vert de `/develop` (3cc2b88d) inchangé.
- **Après les reprises** (mobile `4fa7ec7a`, 2026-12-15) : `npm run lint`, All files pass linting. 0 itération,
  aucun commit. Build + tests : vert de `/develop` (@4fa7ec7a) inchangé.

## E2E log

Passage du 2026-12-15, sur le code approuvé au passage 7 (api-mail `2fcaa810`, client-mobile `4fa7ec7a`,
client-angular `5dc9092d`). Les deux voies tournent sur un montage commun (`lane_cache.py run`), et les deux voies
ont été jouées.

| Voie | Périmètre | Résultat | Flaky | Durée |
|---|---|---|---|---|
| mobile | socle + E2E-QUOTE-001/002/003 | 4 verts, 0 rouge | 0 | 269 s |
| angular | socle + E2E-QUOTE-001/002/003 | 5 verts, 0 rouge | 0 | 266 s |

Socle + 3 scénarios créés : E2E-QUOTE-001, E2E-QUOTE-002, E2E-QUOTE-003

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-QUOTE-001 | 1 | headless | Une réponse ne cite que le texte propre du message auquel on répond | ✅ | ✅ |
| E2E-QUOTE-002 | 1 | headless | Vers un confrère absent de l'échange, la citation est retirée, puis remise à la demande | ✅ | ✅ |
| E2E-QUOTE-003 | 1 | headless | Dans la vue chat, décocher « Inclure le message d'origine » envoie une réponse sans citation | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

- Quarantaines : aucune. Divergences ouvertes : aucune. Rouges hors quarantaine : aucun.
- Démontage : aucun conteneur e2e résiduel, ports 5052/8100/4200/3993/3465/3143 libres. Le premier contrôle de fin de
  voie a vu des ports encore pris, puis libérés quelques secondes plus tard : c'est transitoire.
- Historique : le premier `/e2e` (2026-12-15) était rouge sur E2E-QUOTE-002, déroulé du scénario corrigé par la
  reprise 1 sur décision humaine. Voir `questions/task-488.md`, résolu.

## PRs
- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/84
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/407
- api-mcp : https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/pull/17
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/153
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12529

Label `awaiting-human-merge`. Ordre de merge : dtos-mss, api-mail, puis api-mcp, client-mobile, client-angular (règle 11).

## Retours de recette

### Recette du 2026-12-16 — **ok** (humain, poste)

Montage `/recette` (135 s), branches de la task fusionnées localement avec leur intégration, sans conflit :
api-mail `c1d97ef3`, client-mobile `ed5f526`, client-angular `c8ccd7be`. Non lancés : api-mcp, dtos-mss (paquet NuGet
consommé par api-mail). Boîte de recette : Virginie (formation), fil « RE: test » avec Cyril (INBOX, UID 16312 à
16314) et « RE: Avis - adaptation de la lévothyroxine - GAUTHIER » (UID 15281) pour la règle de doute.

- **Verdict humain : ok.** Les détails de chaque étape n'ont pas été rapportés.
- **Point à creuser (hors task-488, vue chat de task-487)** : la bulle d'UID 16314 (« Si tu peux dis moi ») s'affiche
  en entier, sans repli, alors que son historique, comparé en texte brut, figure bien dans son parent (UID 16313, dont
  la bulle se replie). Le découpage échoue peut-être sur le texte tiré du HTML (`ConversationText.Read`). Par la
  règle de doute, une réponse à ce message cite tout le message, ce qui est conforme à la décision 2. À instruire par
  un `/po` si l'humain le souhaite.
- **Arbitrages restés ouverts** (passage 7, non tranchés pendant la recette) : réponse avec citation hors ligne
  (refus actuel avec sortie proposée), citation d'un brouillon de réponse rouvert (recommandation : task de suivi).

## Timings

*(généré par `tools/timing/report.sh --task task-488 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | — |
| /develop | ok | 8 min 42 s | 24 (11 min 11 s) | 31 (1 h 31 min) | — | dtos-mss 1B/0T, api-mail 9B/13T, client-mobile 6B/8T, api-mcp 3B/5T, client-angular 5B/5T, reprise 5 |
| /review-code | ok | 1 min 47 s | — | — | — | — |
| /sonar | ok | 32 min 07 s | 4 (3 min 35 s) | 15 (1 h 27 min) | 6 (3 min 36 s) | api-mail 4B/15T, ré-analyse après reprises, QG OK |
| /lint-angular | ok | 45 s | — | — | — | — |
| /lint-mobile | ok | 26 s | — | — | — | — |
| /e2e | ok | 4 min 56 s | — | — | — | e2e ×4 (10 min 25 s) |
| /review | ok | 29 min 01 s | 5 (2 min 04 s) | 3 (29 min 55 s) | — | dtos-mss 2B/0T, api-mail 1B/1T, client-mobile 1B/1T, client-angular 1B/1T |
| /tech-writer | ok | 50 s | — | — | — | — |
| /recette | ok | 13 min 58 s | — | — | — | — |
| **Total cycle** | | **1 h 33 min** | **33 (16 min 52 s)** | **49 (3 h 28 min)** | **6 (3 min 36 s)** | |

Autres commandes mesurées : lint ×6 (2 min 48 s), nuget-wait ×1 (23 s), restore ×1 (9.0 s)

## Merged

Merge du 2026-12-16, **forcé par l'humain** malgré la nuit e2e rouge du 2026-12-16 (E2E-BIO-002, E2E-BIO-008 —
`nightly.py merge-check` code 1), après la recette humaine ok du même jour. Cette task ne porte pas
`**Corrige la nuit**`. Arbitrages du passage 7 non tranchés au merge : comportement actuel conservé (refus hors ligne
avec sortie proposée ; brouillon rouvert sans citation pilotée).

Ordre : dtos-mss, api-mail, api-mcp, client-mobile, client-angular (règle 11).

- `dtos-mss` #84 → squash `db403b16` (CI develop verte)
- `api-mail` #407 → squash `23b8a5ce` (catalogue fusionné avec develop vérifié sans clé en double)
- `api-mcp` #17 → squash `16e22646` (aucune CI sur develop pour ce dépôt)
- `client-mobile` #153 → squash `2c1bc227`
- `client-angular` PR 12529 → squash `caa9946e` sur `feature/nova-mss-weda-integration`
- Branches distantes supprimées sur les cinq dépôts ; pas de branche locale sur le poste (task codée sur forge-1).
