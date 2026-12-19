# todo-task-545.md — Conversation : une ligne par fil après rafraîchissement, compteur en messages distincts

**Repos**: api-mail, client-angular, client-mobile
**Reprises**: 1
**Synchronisations**: 1
**Couloir**: forge-1
**Dependencies**: aucune (task-542, en recette, touche aussi `Api/Mail/e2e/scenarios.yml` : simple fusion de registre)

> **Signalé par l'humain le 2026-12-18**, sur le poste, pendant la recette de task-542 (sans lien avec elle). En mode
> Conversation, dans weda2, après une réponse envoyée à soi-même, le rafraîchissement de la liste montre **deux
> lignes** pour la même conversation : « Re: Radiographie thoracique de face - ANDRÉ Karim », compteur 2, et
> « RE: … », compteur 4. Revenir du tableau de bord à la liste rend **une seule ligne**, compteur 4.
>
> **Décision humaine du 2026-12-18** : le compteur d'une conversation compte les **messages distincts**. La copie reçue
> et la copie envoyée d'un même message (même Message-ID) comptent pour **un**.

## Ce qui est établi

Établi le 2026-12-18. Données lues en lecture seule dans la base de dev de la boîte de Virginie
(`u_vmm_c9e6…`), code lu sur `origin/develop` d'api-mail et `origin/feature/nova-mss-weda-integration` de weda2.

- **Les messages de la conversation** :

  | UID | Dossier | Sujet | `InReplyTo` | `References` |
  |---|---|---|---|---|
  | 16291 | INBOX | Radiographie thoracique de face - ANDRÉ Karim | — | — |
  | 16346 | INBOX | Re: … | 16291 | 16291 |
  | 16347 | INBOX | RE: … | 16346 | 16291 16346 |
  | 548 | Sent | RE: … (même Message-ID que 16347) | 16346 | 16291 16346 |

  La copie envoyée du « Re: » (Sent/547, dans `MailReplies`) n'est pas encore en base. **Les en-têtes sont justes** :
  les trois messages remontent à la même racine, 16291. Le serveur rend bien une seule ligne, comme le montre un
  rechargement complet de la liste.

- **Défaut 1 — la ligne en double est faite par weda2, au rafraîchissement.** `refreshSelectedFolder`
  (`front/libs/mss/src/features/mail/mss-mail.component.ts`, vers la ligne 694) relit le dossier, calcule les UID
  nouveaux de la page, ne demande **que ceux-là** (`getEmails(path, newUids)`), puis les **ajoute en tête** de la liste
  (`[...newEmails, ...existing]`). Les lignes déjà chargées ne sont pas relues. Leurs champs de fil sont donc périmés :
  `isThreadRoot`, `threadCount` et `hasUnreadInThread`.
  - L'ancienne ligne affichée du fil (16346, `isThreadRoot: true`, `threadCount: 2`) reste visible.
  - La nouvelle (16347, `isThreadRoot: true`, `threadCount: 4`) s'y ajoute.
  - `displayedMails` (`mail-state.service.ts`, vers la ligne 520) garde les deux, puisqu'il filtre sur
    `isThreadRoot !== false`.
  - **Ce n'est pas propre à l'envoi à soi-même** : toute réponse qui arrive dans un fil déjà affiché, pendant que la
    liste est ouverte, laisse l'ancienne ligne du fil. L'envoi à soi-même n'est que le cas où l'humain l'a vu.
  - **Le client mobile n'est pas touché** : son rafraîchissement (`inbox.page.ts`, `refresh` et `refreshMailList$`)
    recharge la liste entière (`loadEmailsForFolder`).

- **Défaut 2 — le compteur compte les copies, pas les messages.** Trois messages distincts, compteur 4 (5 quand Sent/547
  sera en base). Le serveur déduplique les lignes **physiques** :
  - `GetThreadCountsAsync` (chemin IMAP), par `Id` ;
  - `ComputeThreadCountsAsync` (chemin base, `MailRepository.cs` vers la ligne 2188), par `(FolderPath, Uid)` ;
  - `GET /api/v1/mail/thread/{messageId}` (`MailRepository.cs` vers la ligne 4593), qui sert `ThreadCount =
    threadMails.Count` sur toutes les lignes du Message-ID.

  Un message envoyé à soi-même, ou un message reçu puis copié dans un autre dossier, compte donc deux fois. Le
  commentaire du chemin base le disait : changer ce comptage est « un changement de sémantique […] qui demande un
  arbitrage humain ». **L'arbitrage est rendu** (décision ci-dessus).

- **Le filet n'a pas vu le défaut.** E2E-CONV-001 à 004 déposent leurs fils avant l'ouverture de la liste. Aucun
  scénario ne fait arriver un message dans un fil **déjà affiché**.

## Objectif

En tant que médecin en mode Conversation, je veux qu'une conversation reste **une seule ligne** quand un message y
arrive pendant que la liste est ouverte, et que son compteur dise **combien de messages** elle contient.

1. **Une ligne par fil, après tout rafraîchissement.** Quand un message nouveau rejoint un fil déjà présent dans la
   liste, l'ancienne ligne du fil disparaît et la nouvelle prend sa place. Le résultat est celui d'un rechargement
   complet : même ligne affichée, même compteur, même gras.
   - Le moyen est libre : relire les lignes du même fil, ou relire la page. Il respecte le budget de requêtes de la
     page et `conventions/angular.md` (« liste ordonnée par le serveur », « réponse d'un contexte dépassé »).
   - Une ligne sélectionnée ou ouverte qui cesse d'être la ligne affichée de son fil ne casse pas la lecture en cours.
     La sélection passe à la ligne qui la remplace.
2. **Le compteur compte les messages distincts**, par Message-ID. La copie reçue et la copie envoyée d'un même message
   comptent pour un. La règle vaut partout où le serveur sert un compte de fil, avec la même définition :
   - la liste, sur ses deux chemins (IMAP et base) ;
   - `GET /api/v1/mail/thread/{messageId}` (son `threadCount`, en-tête « N messages »).

   Un message sans Message-ID reste compté pour sa ligne. Les deux clients lisent ce champ sans changement de
   contrat : seule sa valeur change.
3. **Rien d'autre ne bouge** : la ligne affichée du fil reste le plus récent message **du dossier listé** (recette du
   2026-11-20), le gras suit toujours les non-lus du fil (task-494), et le mode Liste est inchangé.

**Hors périmètre** :
- la vue chat (bulles d'une conversation) ;
- la synchronisation tardive de la copie envoyée (Sent/547 absente de la base) : elle ne change plus le compteur une
  fois le point 2 fait.

## Definition of Done

- [ ] Build passes (0 errors) sur api-mail, client-angular et client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] Test d'intégration de bout en bout pour `GET /api/v1/mail/folders/{path}/emails/{ids}` (mode Conversation) : un
      fil racine + réponse envoyée à soi-même (copie INBOX et copie Sent, même Message-ID) + seconde réponse.
      `threadCount` lu à **3** dans la réponse réelle, sur le chemin base et sur le chemin IMAP. Cas d'échec : un
      message sans Message-ID compte pour sa ligne. Vu rouge sur le code d'avant (4) (règle 1b)
- [ ] Test d'intégration de bout en bout pour `GET /api/v1/mail/thread/{messageId}` : `threadCount` lu à 3 sur le même
      fil, vu rouge (règle 1b)
- [ ] Tests unitaires du comptage (dédoublonnage par Message-ID, message sans Message-ID, message reçu puis copié dans
      un autre dossier)
- [ ] Test unitaire weda2 du rafraîchissement : un message nouveau d'un fil déjà affiché. Après le rafraîchissement,
      une seule ligne pour le fil, celle du message nouveau, avec le compteur du serveur. Vu rouge sur le code d'avant
      (deux lignes)
- [ ] Test unitaire weda2 : la ligne ouverte qui cesse d'être la ligne affichée de son fil laisse la sélection sur la
      ligne qui la remplace
- [ ] Scénario E2E-CONV-005 ajouté dans `Api/Mail/e2e/scenarios.yml` (version 1, `clients: mobile requis, angular
      requis`), et implémenté dans chaque client. Attendu : la liste en mode Conversation est ouverte sur un fil de
      deux messages ; le test dépose comme un autre logiciel une réponse du praticien à lui-même (copie reçue et copie
      envoyée) ; après le rafraîchissement (automatique sur le web, geste sur le mobile), la liste montre **une seule
      ligne** pour ce fil, compteur **3**
- [ ] Trou du filet : E2E-CONV-005 prouvé rouge sur weda2 non corrigé (deux lignes), ligne ajoutée dans
      `conventions/e2e.md` : un parcours de liste doit aussi faire arriver un message dans un fil **déjà affiché**,
      pas seulement déposer avant l'ouverture
- [ ] Consigne ajoutée dans `conventions/angular.md` : un rafraîchissement qui ajoute des lignes relit aussi les
      lignes déjà chargées dont il change un champ calculé par le serveur (fil, compteur, ligne affichée)
- [ ] `/e2e` vert : socle + E2E-CONV-005 sur les deux clients
- [ ] Aucune donnée de santé ni Message-ID dans les logs ajoutés
- [ ] `contract_impact.py check` : aucun impact (contrat inchangé, seule la valeur de `threadCount` change)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` ; weda2 : `cd Client/Angular/front && npm run start:weda2`
  (ou `/recette task-545`).
- Boîte : celle du praticien connecté (sur le poste, la boîte de Virginie).

1. Dans weda2, choisir le mode Conversation, ouvrir la boîte de réception.
2. Ouvrir un message reçu, par exemple « Radiographie thoracique de face - ANDRÉ Karim » (UID 16291), et y répondre **à
   soi-même**. Attendre l'arrivée de la réponse dans la boîte de réception.
3. Sans quitter la liste, attendre le rafraîchissement automatique (compte à rebours de la liste) : **une seule ligne**
   pour la conversation, compteur = nombre de messages distincts (2 après une réponse).
4. Répondre de nouveau à soi-même depuis cette ligne, attendre le rafraîchissement : toujours **une seule ligne**,
   compteur 3. Avant le correctif : deux lignes, compteurs 2 et 4.
5. Aller au tableau de bord et revenir : même ligne, même compteur qu'à l'étape 4.
6. Ouvrir la conversation : l'en-tête dit « 3 messages ».
7. Sur le mobile (http://localhost:8100), mode Conversation, tirer pour rafraîchir : une seule ligne, compteur 3.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif d'affichage de la liste de messagerie, sans nouvel échange
- **Vague Ségur** : hors Ségur — correctif, aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucun échange ni document nouveau
- **INS** : non applicable — aucun patient manipulé, seul le regroupement des lignes et leur compteur changent
- **Authentification PS** : inchangée — PSC / e-CPS de la session existante (niveau eIDAS substantiel), aucune route
  nouvelle
- **Habilitations** : inchangées — lecture de la boîte sous le verdict de l'opérateur (règle 14), aucune action nouvelle
- **Interop CI-SIS** : non applicable — en-têtes RFC 5322 (`Message-ID`, `In-Reply-To`, `References`) seulement
- **Tracé PGSSI-S** : inchangé — aucune action nouvelle à imputer : la liste est une lecture déjà tracée, et le
  comptage n'écrit rien (règle 14 : aucun acte nouveau, aucune donnée déplacée)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — environnement existant de la messagerie ; aucune donnée nouvelle stockée
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Retours de recette

### Recette du 2026-12-19 — **ok** (humain, poste)

Commits montés : api-mail `eba4d61a`, client-angular `51684132` puis `37f628f7` (correctifs de recette ci-dessous),
client-mobile `d160ab9` (branches de la task). Boîtes de Virginie et de Cyril, weda2 en mode Conversation.

**Correctifs faits pendant la recette, sur décision de l'humain** (« corrige directement dans le client angular sans
repasser par une boucle de développement ») : commités sur la branche client-angular de la task et poussés sur TFS
(PR 12696), **sans revue `/review` ni `/e2e` rejoués**.
- `ae3efc71` — en mode Conversation, `refreshPage` remplaçait la page deux fois. La lecture d'avant l'enrichissement
  montrait la réponse arrivée hors de son fil, puis la liste se regroupait (« effet de rafraîchissement »). La page
  n'est plus remplacée qu'après l'enrichissement. Test « ne touche pas la liste du fil tant que la nouvelle ligne
  n'est pas enrichie » vu rouge (liste `[3]` au lieu de `[2]`), vert après ; `mss-lib` 2 785 tests verts.
- `37f628f7` — défaut **antérieur à la task** : une ligne non lue ouverte gardait la barre bleue au lieu de la verte
  (un seul `::before`, la règle du non-lu écrite après celle de la sélection). Pas de test : jsdom ne calcule pas les
  styles des pseudo-éléments ; vu à l'écran par l'humain après Ctrl+F5.

**Vérifié conforme par l'humain** : une seule ligne par fil après réponse à soi-même et rafraîchissement, compteur en
messages distincts ; la liste ne saute plus à l'arrivée d'un message dans une conversation ; barre verte sur une ligne
non lue sélectionnée.

**Hors task, notés** :
- task-556 rédigée : une conversation dont un message a été envoyé par la boîte à elle-même reste en gras après
  lecture (la copie INBOX n'est jamais marquée lue, `ConversationService.MarkReadAsync`). Défaut de task-487.
- weda2 : le toast de nouveau message ne s'affiche que sur le tableau de bord (constat de la recette de task-472).

## Timings

*(généré par `tools/timing/report.sh --task task-545 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 4 min 03 s | — | — | — | — |
| /develop | ok | 31 min 19 s | 19 (10 min 19 s) | 43 (2 h 34 min) | — | api-mail 5B/10T, client-angular 10B/22T, client-mobile 4B/11T, synchronisation 1 |
| /review-code | ok | 1 min 39 s | — | — | — | revue de la synchronisation 1 |
| /sonar | skipped | 0.4 s | 1 (1 min 44 s) | 5 (32 min 18 s) | 3 (1 min 46 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | ok | 6 min 28 s | 2 (1 min 10 s) | 2 (5 min 26 s) | — | 1 itération(s), client-angular 2B/2T, synchronisation 1, dérogation MSS 2,36 Mo contre 1 Mo |
| /lint-mobile | ok | 21 s | — | — | — | synchronisation 1 |
| /e2e | ok | 4 min 27 s | — | — | — | e2e ×4 (7 min 43 s), synchronisation 1, socle + 3 scénarios |
| /review | ok | 35 min 23 s | 2 (1 min 26 s) | 1 (29 min 21 s) | — | api-mail 2B/1T |
| /tech-writer | skipped | 0.1 s | — | — | — | aucune EPIC liée |
| /recette | ok | 27 min 31 s | — | — | — | — |
| **Total cycle** | | **1 h 51 min** | **24 (14 min 41 s)** | **51 (3 h 41 min)** | **3 (1 min 46 s)** | |

Autres commandes mesurées : lint ×23 (8 min 57 s), restore ×1 (6.8 s)

## Branches

> **Pré-flight**
> api-mail        basculé : feat/hpf-task-542-vue-email-du-poste-une-information-un (task-542 en done-) → develop @46c8fcb1
> client-angular  basculé : feat/hpf-task-542-vue-email-du-poste-une-information-un (task-542 en done-) → feature/nova-mss-weda-integration @f711f3a4

- `api-mail` (pushed) : fix/hpf-task-545-conversation-une-ligne-par-fil-apres — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-545-conversation-une-ligne-par-fil-apres
- `client-angular` (pushed, TFS) : fix/hpf-task-545-conversation-une-ligne-par-fil-apres — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : fix/hpf-task-545-conversation-une-ligne-par-fil-apres — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-545-conversation-une-ligne-par-fil-apres

## Stitch design log

- Sans écran mobile créé ni modifié, seul le scénario est concerné. Connecteur Stitch indisponible.

## Develop log

Reprise à l'entrée de `/develop` sur forge-1 après arbitrage du 19 décembre. Une seule tâche en cours dans le couloir. Les trois dépôts sont restés sur leur branche de travail lors de la synchronisation.

- Dépôts concernés — api-mail, client-angular et client-mobile. Aucun changement de DTO, SDK ou interop.
- Serena : indisponible (serveurs MCP absents de la session), repli git grep.
- frontend-design : sans objet (aucun gabarit, style ni libellé Angular ou Ionic touché).
- Comptage partagé des identifiants distincts après regroupement par fil. Les lignes sans identifiant sont comptées séparément. La feuille et les non-lus restent propres au dossier. Le détail compte les copies une fois sans les retirer.
- Le rafraîchissement Conversation relit la page dans les deux lectures existantes et enrichit uniquement les arrivées. Les sélections suivent la feuille remplacée, la vue chat garde son ancre. Une page, une vue ou un dossier dépassé ne reçoit pas les résultats.
- Règle 1b, HTTP réel avec stockage PostgreSQL et serveur IMAP de la fixture. `DistinctThread_ListCountsTheReceivedAndSentCopiesOnce` sur la liste en ligne et hors ligne et `DistinctThread_DetailCountsThreeMessagesDespiteFourRows` sur le détail ont rendu 4 au lieu de 3. `DistinctThread_RepliesWithoutMessageIdsCountIndividually` a lu 2 au lieu de 4 sur le détail. Après correction, 40 tests d'intégration ciblés verts, y compris les tests de convergence et de périmètre des requêtes.
- Unitaire `DistinctThread_CountsCopiesOnceAndAnonymousRowsSeparately` — 3 au lieu de 2 pour les copies Envoyés et Archive, puis 4 cas verts. Deux anciennes assertions de comptage physique ont été alignées sur la décision du 18 décembre.
- Composant weda2 — trois rouges avant correction (deux lignes au lieu d'une, ancienne sélection, réponse tardive appliquée à une autre page), puis 10 tests verts. Le premier lancement de Vitest à la racine ne trouvait aucun test, lancement effectif dans libs/mss.
- E2E-CONV-005 v1 ajouté au catalogue avant les tests. Sur le code initial, le rafraîchissement automatique laisse deux lignes au lieu d'une sur weda2 et le geste mobile affiche 4 au lieu de 3. Les erreurs de connexion et de navigation pendant les démarrages de conteneurs ont été écartées des preuves. Les deux vérifications TypeScript des scénarios passent.
- Contrats vérifiés après le correctif. Aucun impact sur api-mcp, client-mobile et client-angular. Avertissements de lecture tolérante sur la base de référence, 14 champs mobiles et 13 champs Angular.
- La première suite complète a détecté une régression dans `GetThreadAsync_ReplyWithoutMessageId_CountsAsARepliedThreadButIsNotListed`. L'assertion HTTP ajoutée à `DistinctThread_RepliesWithoutMessageIdsCountIndividually` montrait quatre éléments au lieu de deux dans les deux modes. Seul le compteur inclut les réponses anonymes. Une fois la liste d'éléments rétablie, les trois cas ciblés puis la suite complète passent.
- Validation locale finale — builds verts sur les trois dépôts. API 9 115 réussites, 19 ignorés, zéro échec. Angular 12 cibles réussies dont 9 en cache Nx, mss-lib exécutée. Mobile 2 503 réussites. ESLint relancé sur les fichiers clients après leur dernière édition, zéro erreur, 12 avertissements Angular dont deux fichiers de tests ignorés.
- E2E-CONV-005 v1 ciblé, avant revue — mutations par retour au comportement initial, ajout en tête sans remplacement sur le web et compteur physique côté API pour le mobile. Les assertions sont rouges sur le défaut d'origine et vertes après correction. L'indicateur mobile disparaissait par intermittence malgré deux réponses HTTP à trois. La trace d'EmailsEnriched a confirmé que la notification sans calcul de fil écrasait la valeur par zéro et la visibilité par vrai. Sur les deux clients, les nouveaux tests de MailStateService ont vu ce double défaut puis passent après correction, 20 tests web et 77 tests mobiles. E2E-CONV-005 a ensuite passé deux fois de suite sur mobile et une fois sur weda2 sans retry. Démontage du banc signalé forcé après trois minutes, ports et conteneurs vérifiés libres.
- Commits poussés
  - api-mail `1f77a7d2` — compter chaque message distinct du fil une seule fois.
  - client-angular `2a103b23` — remplacer les lignes de conversation au rafraîchissement.
  - client-mobile `894a9c39` — vérifier le compteur du fil après actualisation.
- Passe qualité intégrée, relue manuellement selon §Q (commande native simplification indisponible). Aucun changement pour api-mail et client-mobile. Le cast de null dans ExecuteUpdateAsync sert à typer la valeur. Sur client-angular, réemploi de mailKeyString pour la fusion en mode Liste, occurrence consignée, build et suite rejoués, commit `0223067a`.
- Derniers commits après le diagnostic du parcours ciblé, client-angular `7dce9f9d` et client-mobile `d160ab9` — conserver le fil quand l’enrichissement ne le calcule pas. Les deux suites complètes et les contrôles de qualité ont été rejoués. Aucun autre nettoyage.
- Marqueurs verts posés sur les trois têtes poussées. Autocontrôle de la DOD, 12 points sur 13 vérifiés. Le socle et le nouveau scénario restent à valider ensemble à l'étape `/e2e`.
- Suite — `/review task-545 --code`.

### Reprise 1 après /review

- B1 — Le dossier renouvelé par un changement des non-lus créait un autre tableau pour la même page. La garde vérifie désormais chemin, source, index, taille, mode, type de vue et UID ordonnés. La première lecture interrompue rejoue les arrivées encore manquantes dans la page du même dossier.
- Tests rouges avant correction, puis verts. Les non-lus laissaient la ligne 2 au lieu de 3 en Conversation, et les lignes 2 et 1 sans la 3 en Liste. Un passage en Conversation laissait une seule lecture du dossier au lieu du rattrapage. Test supplémentaire sur un autre dossier de mêmes UID, sans report de la première arrivée.
- Autocontrôle des appelants par git grep, Serena indisponible. Le minuteur et les notifications utilisent le même rafraîchissement sérialisé. Une page déjà affichée ne rejoue pas le premier lot si seul l'enrichissement est interrompu. Convention Angular complétée.
- client-angular `e126b500` poussé, marqueur vert renouvelé. La première compilation a signalé la perte du type RxJS à dix opérateurs. Pipeline scindé avant annulation, puis build et 12 cibles de tests verts, ESLint zéro erreur. Passe qualité sans autre changement. API et mobile inchangés, preuves vertes conservées.

### Synchronisation 1

Les trois têtes avant fusion et leurs bases proviennent des branches distantes. Aucun commit local en attente. Aucun changement de comportement ajouté.

- **api-mail** — tête avant fusion : 1f77a7d29714d64a3856a28db97bcf98ca40c504, base avant fusion : 46c8fcb1c583c81a330ba13f3dd85c19d275a490, fusion : ab6f8ea7f33ad8c19d6cf2df806c78907153cdbe.
  Catalogue combiné automatiquement sans conflit, aucun changement C#. 9 115 tests réussis, 19 ignorés. Build vert en 72.5 s et suite complète en 1761.2 s.
- **client-mobile** — tête avant fusion : d160ab93ab63e4ec900fe4f897e6f28727de3360, base avant fusion : 6bae283b495f6f5f11218da1f3283f75b5c2b0f1, fusion : d160ab93ab63e4ec900fe4f897e6f28727de3360.
  Déjà à jour. Aucun conflit ni changement, vert de développement conservé.
- **client-angular** — tête avant fusion : e126b5001fd85947c835197d3a4662babd06f711, base avant fusion : f711f3a4af51d400634b9c07a8242c41c78f6546, fusion : 51684132b3d60d779529ca188494d41c47b5805c.
  Conflit de fin de fichier dans `front/e2e/mss-e2e/specs/functional.e2e.ts`. Fichier complet de la branche d’intégration suivi des 52 lignes de E2E-CONV-005, sans réécriture. TypeScript vert, 12 cibles de tests réussies dont 9 en cache. Build vert en 63.5 s et suite complète en 124.0 s.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur indépendant reviewer, Opus 5.5, lecture seule. Têtes api-mail `1f77a7d2`, client-angular `7dce9f9d`, client-mobile `d160ab93`. Serena indisponible (accès MCP refusé), repli git grep.

- ✅ API, tests, mobile, catalogue et scénarios E2E-CONV-005 v1 requis sur les deux clients. Comptage des copies, feuille, non-lus, enrichissements et sélections conformes. Pas de migration ni de journal sensible.
- ⚠️ MailRepository.cs 4577, le lot des lignes sans identifiant peut entraîner un second balayage. Piste de mesure et d'optimisation hors reprise. Le détail inclut ces lignes dans le total tout en les laissant hors dépliage, à signaler dans la PR.
- ❌ weda2, mss-mail.component.ts 773, perte possible d'une arrivée pendant une mise à jour des non-lus.

| Règle 1b | Test HTTP | Preuve rouge |
|---|---|---|
| Liste, base et IMAP | DistinctThread_ListCountsTheReceivedAndSentCopiesOnce | 4 au lieu de 3 |
| Détail et copies | DistinctThread_DetailCountsThreeMessagesDespiteFourRows | 4 au lieu de 3 |
| Lignes anonymes sur les deux lectures et le détail | DistinctThread_RepliesWithoutMessageIdsCountIndividually | Détail à 2 au lieu de 4 puis 4 éléments au lieu de 2 |

```text
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

#### À corriger par la reprise

- B1 — Comparer la page par son contexte et ses UID, sans utiliser l'identité du tableau. Une simple mise à jour de non-lus pendant getEmails ne doit pas faire perdre la nouvelle ligne dans les deux modes. Prévoir le rattrapage des réponses écartées sans changer de contexte à tort. Ajouter un test vu rouge pendant la première lecture avec une seule ligne pour le fil.

#### Arbitrage humain

Aucun.

### Passage 2 (revue anticipée) — APPROVED

Relecteur indépendant reviewer, Opus 5.5. Serena indisponible (permission MCP refusée), repli Grep du relecteur et git grep de la forge.

- ✅ B1 corrigé sans récidive. Garde par valeur et rattrapage confirmés pour les deux déclencheurs. Tests vérifiés sur les deux modes, le changement de mode et un dossier différent partageant les UID.
- ✅ Règle 1b, même table et mêmes preuves rouges qu'au passage 1, aucun changement API. E2E-CONV-005 v1 déclaré et implémenté sur les deux clients.
- ⚠️ mss-mail.component.ts 796 et 843, un changement de lecture concurrent peut être écrasé par une réponse plus ancienne. Un échec HTTP de la première lecture ne déclenche pas le rattrapage d'une annulation. Suggestions non bloquantes, de même que le second balayage éventuel du passage 1.
- Aucun blocage ni arbitrage humain.

```text
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```
- api-mail approved at `1f77a7d29714d64a3856a28db97bcf98ca40c504`
- client-angular approved at `e126b5001fd85947c835197d3a4662babd06f711`
- client-mobile approved at `d160ab93ab63e4ec900fe4f897e6f28727de3360`

### Passage 3 (synchronisation, conflit à l'étape 8) — CHANGES REQUESTED

- Relecture finale par reviewer Opus 5.5, APPROVED. Aucun changement après le passage 2. Serena indisponible (permission MCP refusée), repli git grep. Table 1b inchangée. Tous les points de la DOD sont vérifiés avec dérogation au seul budget MSS. Parité et deux voies vertes. Les suggestions des passages 1 et 2 restent non bloquantes.
- Build et tests verts réutilisés, api-mail /sonar 1f77a7d2, client-angular /develop e126b500 et client-mobile /develop d160ab93.
- Contrat

```text
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

- client-angular, conflit sur `front/e2e/mss-e2e/specs/functional.e2e.ts`. Fusion locale annulée immédiatement. Autres dépôts non basculés, zéro commit non poussé sur les trois branches.
- Commits d'intégration apportés
  - Client/Angular a5445194 feat(mss): afficher la boîte ouverte en tête des dossiers — task-552
  - Client/Angular a3264a4e feat(mss): biologie — les anomalies comptées une fois — task-543
  - Api/Mail e5dba884 test(e2e): décrire la boîte en tête de la colonne des dossiers — task-552 (#419)
  - Api/Mail c3524480 feat(mss): biologie — les anomalies comptées une fois — task-543 (#417)

### Passage 4 (revue de la synchronisation) — APPROVED

- Relecteur indépendant reviewer Opus 5.5. Serena disponible, zéro recherche, aucun symbole modifié dans la résolution. Inspection des diffs de résolution, du catalogue et des scénarios.
- ✅ Les deux jeux de scénarios sont conservés sans changement de règle. API sans conflit, mobile déjà à jour. Aucun bloquant ni arbitrage.
- Contrat

```text
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```
- api-mail approved at `ab6f8ea7f33ad8c19d6cf2df806c78907153cdbe`
- client-angular approved at `51684132b3d60d779529ca188494d41c47b5805c`
- client-mobile approved at `d160ab93ab63e4ec900fe4f897e6f28727de3360`

### Passage 5 (validation finale) — APPROVED

- Relecture indépendante reviewer Opus 5.5. Serena disponible, zéro recherche, aucun symbole modifié depuis les têtes du passage 4. Aucun bloquant, aucune récidive de B1, aucun arbitrage ouvert. Suggestions antérieures reportées dans les PR.
- ✅ Marqueurs verts de développement réutilisés pour api-mail ab6f8ea7, client-angular 51684132, client-mobile d160ab93. Vérification des 13 points de la DOD avec dérogation humaine sur le seul budget de production MSS. Règle 1b vérifiée comme au premier passage. Les deux voies E2E et la parité sont vertes avant le rattrapage de l'étape 8.
- À l'étape 8, intégration sans conflit du nouveau develop 5d64506c dans la branche API, sans changement des sept fichiers de la tâche ni du catalogue. Build vert et suite complète sur eba4d61a, 9 181 réussites, 19 ignorés, zéro échec. Aucun rejeu des parcours ni de Sonar par la revue. Les deux clients étaient à jour.
- Contrat contrôlé avant et après le rattrapage

```text
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

- Aucune EPIC liée, étape de documentation sans objet.

## Sonar log

- Phase 1 — analyse de `1f77a7d2`, Quality Gate OK, zéro nouvelle anomalie et zéro point de sécurité à examiner. La couverture porte sur les 793 lignes à couvrir de la période Sonar, qui dépasse le diff de la tâche. Seuil de 95 % atteint.
- Phase 2 facultative non engagée. Les 24 anomalies historiques sont hors des fichiers modifiés et la couverture globale dépasse la cible.
- Build Release réussi, cinq suites OpenCover, 9 115 réussites, 19 ignorés, zéro échec. Marqueur vert renouvelé. Sur SonarQube 26.12, la recherche de points de sécurité exige le paramètre project, vérifié après le refus de projectKey.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 100 % | 96,5 % | −3,5 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,3 % | 0,3 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

### Synchronisation 1

Analyse Sonar non rejouée. Entre 1f77a7d2 et ab6f8ea7, seul le catalogue évolue, sans commit propre hors fusion. Le tableau ci-dessus reste celui de l'analyse du code de la tâche.

## Lint log

- Mode affected, base `origin/feature/nova-mss-weda-integration`, périmètre lint `tag:scope:mss`. Builds et tests sur tout le périmètre affecté.
- Nx a contrôlé quatre cibles malgré le filtre et n'a pas rendu le JSON demandé. Repli documenté, contrôle des trois projets MSS par run-many (0 erreur, 109 avertissements), ESLint JSON et correction automatique limitée aux cinq fichiers de la tâche. Aucune modification. Sur les fichiers de la tâche, 10 avertissements sur lignes préexistantes et deux specs ignorées par ESLint, exécutées par Vitest.
- Dérogation humaine du 19/12/2026 — `mss:build:production` échoue avec « bundle initial exceeded maximum budget ». Le paquet initial atteint 2,36 Mo sur la base `f711f3a4` (mesure transmise par le pilote) et 2,36 Mo sur `e126b500` (mesure locale), soit 1,36 Mo au-dessus du budget de 1 Mo, sans écart notable. Budget et project.json inchangés. Le correctif du budget relève d'une tâche séparée.
- Build weda2 vert (cache Nx), trois cibles de tests affectées vertes avec couverture, sans cache. Quatre cibles lint vertes au second passage. Marqueur de la suite complète de développement conservé sur le même commit.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 0 → 0 | 12 → 12 | weda2 vert, MSS dérogation budget | 3/3 |

### Synchronisation 1

Base d'intégration actualisée a5445194. Sur 51684132, même échec de `mss:build:production`, 2,36 Mo pour 1 Mo, sans écart notable avec les 2,36 Mo de f711f3a4. Dérogation humaine du 19 décembre maintenue, budget inchangé. Build weda2 vert (cache), trois cibles de tests affectées vertes avec couverture sans cache. Quatre cibles de lint vertes. Les trois projets MSS présentent toujours 109 avertissements et zéro erreur. Les cinq fichiers conservent leurs 12 avertissements, aucune correction automatique.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1/5 | 0 → 0 | 12 → 12 | weda2 vert, MSS dérogation budget | 3/3 |

## Lint mobile log

- client-mobile, Ionic et Angular CLI. `npm run lint` vert, aucun correctif requis.
- Résultat initial et final, zéro erreur et zéro avertissement. 0/5 itérations. Build et 2 503 tests verts de développement réutilisés sur `d160ab93`.

### Synchronisation 1

Lint mobile à nouveau vert, zéro erreur et zéro avertissement, 0/5 itérations. Code inchangé.

## Premier passage E2E avant synchronisation

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | API et mobile | ✅ jouée avec Angular | 2 verts | 3 min 42 s |
| angular | API et weda2 | ✅ jouée avec mobile | 3 verts | 3 min 39 s |

- Montage partagé 98 s. Mobile, suite 89 s, parité 0,7 s, attente Angular 32 s. Angular, suite 120 s et parité 0,7 s. Démontage commun 2 s, six ports libres et aucun conteneur résiduel.
- Catalogue de la branche, `Api/Mail/e2e/scenarios.yml`. Aucun parcours modifié sans spec, aucune nouvelle tentative, quarantaine ou divergence. Les deux rapports exécutés concordent avec `scope.txt`.

Socle + 1 scénario créé : E2E-CONV-005

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-CONV-005 | 1 | headless | Une réponse à soi-même actualise la seule ligne du fil ouvert dans la liste | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## E2E log

Socle + 1 scénario créé (E2E-CONV-005) + 2 apportés par la synchronisation (E2E-BIO-011 et E2E-MAILBOX-008). Divergence mobile E2E-BIO-011 à retirer du catalogue, task-544 est en done.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | API et mobile | ✅ jouée avec Angular | 2 verts | 3 min 59 s |
| angular | API et weda2 | ✅ jouée avec mobile | 5 verts | 3 min 56 s |

- Montage partagé 93 s. Mobile, suite 89 s, parité 0,7 s, attente 54 s. Angular, suite 141 s et parité 0,7 s. Démontage commun 2 s, six ports libres et aucun conteneur résiduel.
- Catalogue de la branche, `Api/Mail/e2e/scenarios.yml`. Aucun parcours modifié sans spec, aucune nouvelle tentative ni quarantaine. Les deux rapports exécutés concordent avec `scope.txt`.

Socle + 3 scénarios créés : E2E-BIO-011, E2E-CONV-005, E2E-MAILBOX-008

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-011 | 1 | headless | Le filtre « Hors norme » compte les anomalies une fois | ✅ | ⛔ non joué · divergence (task-544) |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-MAILBOX-008 | 1 | headless | L'adresse de la boîte ouverte remplace le titre des dossiers | ✅ | — |
| E2E-CONV-005 | 1 | headless | Une réponse à soi-même actualise la seule ligne du fil ouvert dans la liste | ✅ | ✅ |

**Divergences temporaires ouvertes** (1) :

- E2E-BIO-011 [mobile] — le mobile adopte le bouton « Hors norme · N » avec task-544 — résorbée par task-544

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/422 [label: awaiting-human-merge]
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12696 [label: awaiting-human-merge]
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/161 [label: awaiting-human-merge]

## Merged

- 2026-12-19T21:34Z — `/merge task-545 --i-tested` (humain, après la recette ok du 2026-12-19).
- `api-mail` : PR #422 squash-mergée, commit `53e474df` sur `develop`. CI verte :
  https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50541945724
- `client-mobile` : PR #161 squash-mergée, commit `ad2d91ca` sur `develop`. CI verte :
  https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/50541959377
- `client-angular` : PR 12696 complétée (squash) dans `feature/nova-mss-weda-integration`, commit `65e4cc57`, correctifs
  de recette `ae3efc71` et `37f628f7` compris.
- Branches de la task supprimées (distantes) ; labels `awaiting-human-merge` retirés sur GitHub. Nuit e2e du
  2026-12-19 verte.
