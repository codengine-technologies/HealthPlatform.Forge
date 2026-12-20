# todo-task-556.md — Conversation : la copie reçue d'un message envoyé à soi-même passe lue à l'ouverture

**Repos**: api-mail, client-angular, client-mobile
**Reprises**: 2
**Synchronisations**: 2
**Couloir**: forge-1
**Dependencies**: aucune (task-545, en recette, touche `mail-state.service.ts` des deux clients et
`Api/Mail/e2e/scenarios.yml` : à reprendre après son merge pour éviter une synchronisation)
**Epic**: E024

> **Constaté par l'humain le 2026-12-19**, sur le poste, pendant la recette de task-545 (sans lien avec elle). En mode
> Conversation, dans weda2, boîte de Cyril (cyril.toubib0072344@medecin.formation.mssante.fr), le fil « test CDA »
> reste en gras, barre bleue à gauche, **après lecture de sa conversation**. La ligne ne quitte jamais le gras.

## Ce qui est établi

- **En base de la boîte de Cyril** (`u_ctm_4a6b…`), le fil « test CDA » compte trois messages : INBOX 18 « test CDA »
  (lu), Envoyés 15 « RE: test CDA » (lu) et INBOX 26 « RE: test CDA » (**non lu**). Les copies 15 et 26 portent le
  **même Message-ID** (`d5901d28…`) : c'est une réponse que la boîte s'est envoyée à elle-même.
- **L'ouverture de la conversation est bien passée** : Seq montre `GET /api/v1/Mail/conversation/d5901d28…?page=1`
  à 21:22:38 UTC, statut 200. INBOX 26 est resté non lu après cet appel.
- **Côté serveur** (`ConversationService`, api-mail à `eba4d61a`) :
  - `Bubbles` garde **une bulle par Message-ID**. Pour un message dont l'expéditeur est la boîte, elle choisit la
    copie d'Envoyés (ligne ~324 : `OrderByDescending(m => m.InSentFolder == IsBox(m.From.Address))`). La bulle est
    donc **envoyée** ;
  - `MarkReadAsync` (ligne ~336) ne marque lues que les bulles **reçues** (`!b.IsSent && !b.Mail.IsRead`). La copie
    de la boîte de réception (26) n'est jamais marquée lue.
- **Côté clients**, l'ouverture marque aussi lus, dans la liste, les seuls messages de direction `Received` :
  - weda2 : `mail-conversation.component.ts`, `loadRecent$` → `state.markListedRead(page.messages.filter(Received))` ;
  - mobile : `conversation-chat.page.ts:416`, même filtre.

  La ligne du fil affiche souvent la copie 26 elle-même, puisque c'est le message le plus récent du dossier listé :
  elle reste non lue dans la liste, d'où le gras et la barre bleue.
- **Origine** : task-487 (vue chat), règle « une copie par message » ; task-494 a ensuite fait suivre au gras les
  non-lus du fil (`hasUnreadInThread`), ce qui rend le défaut visible sur la ligne. task-545 n'a pas touché
  `ConversationService`.
- **Le filet ne l'a pas vu** : E2E-CONV-001 et E2E-CONV-004 déposent des messages **d'un confrère**, jamais un message
  que la boîte s'envoie. C'est un trou du filet.
- **Quand cela arrive** : une boîte qui s'écrit à elle-même. C'est courant en recette, et possible en exploitation :
  une copie à soi-même, ou un membre d'une boîte organisationnelle qui écrit à la même boîte.

## Objectif

En tant que médecin en mode Conversation, je veux qu'**ouvrir la conversation d'un fil le marque entièrement lu**, y
compris quand l'un de ses messages est un message que ma boîte s'est envoyé à elle-même, pour que la ligne du fil
quitte le gras dès que j'ai lu le fil.

1. **Serveur.** À l'ouverture d'une conversation (page 1), toute copie **reçue** non lue d'un message du fil est
   marquée lue, même quand la bulle affiche la copie d'Envoyés de ce message. La règle « une bulle par Message-ID »
   ne change pas : la vue chat montre toujours une seule bulle, envoyée.
2. **Clients.** De retour à la liste, la ligne du fil n'est plus en gras ni marquée d'une barre bleue, **sans
   recharger la liste**, et le compteur de non-lus du dossier baisse d'autant. Cela vaut aussi quand la ligne affiche
   la copie reçue d'un message à soi-même. Le moyen est libre : le serveur rend les copies qu'il a lues, ou le client
   relit les lignes du fil. Ajouter un champ au contrat n'est pas un impact (`contract_impact.py`).
3. **Rien d'autre ne bouge** :
   - un message arrivé **pendant** que la conversation est ouverte reste non lu jusqu'au clic sur la pastille
     « nouveaux messages » (task-487) ;
   - la route de fil (`GET /api/v1/mail/thread/{messageId}`) ne marque toujours rien lu ;
   - le mode Liste ne change pas.

**Hors périmètre** : la liste qui n'affiche le toast de nouveau message que sur le tableau de bord de weda2, constatée
le même jour (sans lien).

## Definition of Done

- [ ] Build passes on every listed repo (0 errors)
- [ ] Tests pass (0 failures) on every listed repo
- [ ] Tests unitaires du marquage lu à l'ouverture d'une conversation : copie reçue d'un message à soi-même marquée
  lue ; copie d'Envoyés jamais touchée ; message d'un confrère inchangé (déjà marqué lu)
- [ ] Test d'intégration de bout en bout pour `GET /api/v1/Mail/conversation/{messageId}` (page 1) : un fil dont un
  message existe en copie Envoyés et en copie INBOX non lue (même Message-ID) ; après l'appel, la copie INBOX est
  **lue en base** et une bulle unique, envoyée, est servie (cas nominal). Cas d'échec : page 2 ne marque rien lu.
  Vu rouge (règle 1b)
- [ ] La trace `MailRead` de la copie reçue marquée lue porte la **personne réelle** qui ouvre la conversation, avec
  son rôle (règle 14) ; test d'intégration avec deux personnes rattachées à la même boîte, qui lit l'auteur dans la
  trace
- [ ] weda2 : spec du retour à la liste. La ligne du fil (dont la ligne qui affiche la copie reçue d'un message à
  soi-même) n'est plus en gras, sans relecture de la liste ; compteur de non-lus du dossier mis à jour. Vu rouge
- [ ] Mobile : même spec, sur `conversation-chat.page` et `mail-state.service`. Vu rouge
- [ ] Trou du filet : scénario **E2E-CONV-005** v1 ajouté dans `Api/Mail/e2e/scenarios.yml` (clients : mobile
  `requis`, angular `requis`), implémenté dans les deux clients, prouvé rouge sur le bug non corrigé ; ligne ajoutée
  dans `conventions/e2e.md` (« un fil e2e qui ne contient que des messages de confrères ne prouve pas la lecture d'un
  message à soi-même »). Attendu du scénario : le test dépose un message d'un confrère, puis la boîte y répond **à
  elle-même** (copie Envoyés et copie INBOX non lue, même Message-ID). En mode Conversation, la ligne du fil est en
  gras ; le praticien ouvre la vue chat, puis revient à la liste : la ligne n'est plus en gras, et relus du serveur,
  tous les messages du fil sont lus
- [ ] `/e2e` vert : socle + E2E-CONV-005 sur les deux clients
- [ ] Aucune donnée de santé en clair dans les logs (objet, contenu, adresse en clair)

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` ; weda2 : `cd Client/Angular/front && npm run start:weda2` ;
  mobile : `cd Client/Mobile && npm start` (ou `/recette task-556`).
- Boîte : celle du praticien connecté (sur le poste, la boîte de Cyril ou de Virginie).

1. Dans weda2, mode **Conversation**, boîte de réception. Prendre un message d'un confrère sans réponse.
2. Y répondre **à soi-même** (l'adresse de la boîte en destinataire). Attendre que la réponse arrive dans la boîte de
   réception : la ligne du fil est en gras, barre bleue.
3. Ouvrir la ligne : la vue chat montre le fil, la réponse en bulle envoyée, une seule fois.
4. Revenir à la liste **sans recharger** : la ligne n'est plus en gras, plus de barre bleue ; le compteur de non-lus de
   la boîte de réception a baissé.
5. Recharger la page (Ctrl+F5) : la ligne reste lue.
6. Cas déjà en base sur le poste : boîte de Cyril, fil « test CDA » (INBOX 26 non lu). Ouvrir sa conversation, revenir
   à la liste : la ligne quitte le gras.
7. Mobile (http://localhost:8100), mode Conversation : même parcours (étapes 2 à 4), après « tirer pour rafraîchir ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de l'état de lecture d'une vue existante, sans exigence DSR nouvelle
- **Exigences DSR honorées** : non applicable — aucun échange MSSanté nouveau ; le message reste un message ordinaire
- **INS** : non applicable — aucune identité patient manipulée
- **Authentification PS** : inchangée — PSC (e-CPS), eIDAS substantiel
- **Habilitations** : personnes rattachées à la boîte sous verdict récent de l'opérateur (règle 14) ; titulaire,
  délégataire et membre lisent le fil de la même façon
- **Interop CI-SIS** : non applicable — en-têtes RFC 5322 (`Message-ID`, `In-Reply-To`) déjà lus, inchangés
- **Tracé PGSSI-S** : la lecture de la copie reçue à l'ouverture est tracée `MailRead` au nom de la personne réelle
  avec son rôle (trace existante de `EmailFlagService`) ; famille `HealthDataAccess`, conservation 3 653 jours
  (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — base de la boîte (état de lecture des messages déjà conservés)
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle, seul l'état lu d'un message existant change

## Branches
> **Pré-flight**
> api-mail basculé : fix/hpf-task-545-conversation-une-ligne-par-fil-apres (task-545 en done-) → develop @53e474df
> client-mobile basculé : fix/hpf-task-545-conversation-une-ligne-par-fil-apres (task-545 en done-) → develop @ad2d91ca
> client-angular basculé : fix/hpf-task-545-conversation-une-ligne-par-fil-apres (task-545 en done-) → feature/nova-mss-weda-integration @65e4cc57

- `api-mail` (pushed) : fix/hpf-task-556-conversation-la-copie-recue-d-un-message — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-556-conversation-la-copie-recue-d-un-message
- `client-angular` (pushed, TFS) : fix/hpf-task-556-conversation-la-copie-recue-d-un-message — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : fix/hpf-task-556-conversation-la-copie-recue-d-un-message — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-556-conversation-la-copie-recue-d-un-message

## Timings

*(généré par `tools/timing/report.sh --task task-556 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 3 min 38 s | — | — | — | — |
| /develop | ok | 2 min 56 s | 19 (9 min 53 s) | 27 (1 h 30 min) | — | api-mail 7B/6T, client-angular 8B/13T, client-mobile 4B/8T, synchronisation 2 |
| /review-code | ok | 1 min 13 s | — | — | — | — |
| /sonar | skipped | 0.3 s | 1 (1 min 30 s) | 5 (31 min 20 s) | 3 (1 min 40 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | ok | 6 min 15 s | 5 (2 min 11 s) | 4 (9 min 49 s) | — | 1 itération(s), client-angular 5B/4T |
| /lint-mobile | ok | 24 s | — | — | — | — |
| /e2e | ok | 6 min 54 s | — | — | — | e2e ×5 (9 min 31 s), socle + E2E-CONV-006 et E2E-INBOX-002, mobile réutilisé, weda2 joué |
| /review | ok | 3 min 17 s | — | — | — | — |
| /tech-writer | ok | 1 min 34 s | — | — | — | E024, 16 tâches liées, modèle task-driven |
| **Total cycle** | | **26 min 15 s** | **25 (13 min 35 s)** | **36 (2 h 11 min)** | **3 (1 min 40 s)** | |

Autres commandes mesurées : lint ×28 (12 min 21 s), restore ×1 (7.7 s)

## Stitch design log
- Stitch indisponible (MCP absent). Aucun écran créé ou remanié, seul l’état de lecture change.

## Develop log

- Arbitrage du 19 décembre dans `questions/task-556.md` appliqué. E2E-CONV-006 v1 remplace l’identifiant demandé dans la DoD, E2E-CONV-005 reste inchangé.
- Serena : indisponible (MCP absent), repli git grep. frontend-design : sans objet (aucun gabarit, style ou libellé).
- /start : `forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)`. Seul ajout local, la mesure de départ. Rattrapage par lane.sh sync avant réservation. Hooks exécutés explicitement sous Codex, 17 contrôles réussis.
- Preuve sur le code initial, GET conversation uniquement. Get_SelfCopy_ReadsEveryReceivedCopyButNeverSentOrReports échoue car le service ne reçoit pas la lecture INBOX. SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate échoue sur IsRead faux dans la relecture PostgreSQL par GET thread après la page 1. La page 2 ne change rien.
- weda2 : 1 rouge sur 43 (isRead faux). Mobile : 1 rouge sur 48 (isRead faux et compteur 3 au lieu de 2), 1 rouge sur 78 sur le fil mixte (compteur 3 au lieu de 4). La première commande Vitest à la racine ne trouvait aucun test, preuve obtenue depuis libs/mss.
- Playwright avant correction : filtre initial sans socle refusé, relance socle + E2E-CONV-006. Socle vert, nouvelle épreuve rouge deux fois par client sur la classe de non-lecture. Mobile confirme aussi isRead faux côté serveur. Les deux tsc sont verts. Prévention dans conventions/e2e.md, « Trous du filet ».
- Correction : le marquage parcourt les copies reçues avant pagination, en conservant la projection d’une bulle par identifiant. Les deux clients exploitent les clés dossier + UID de la relecture du fil. Le compteur ne baisse qu’à la transition d’une ligne non lue vers l’état lu.
- Build des trois dépôts réussi. weda2 : Nx 12/12, 9 en cache, plus les 43 tests du composant rejoués directement. Mobile : 2 505 réussites. ESLint mobile avec ESLINT_USE_FLAT_CONFIG=false pour .eslintrc.json. TypeScript e2e vérifié après les corrections de format.
- Avant revue, socle + E2E-CONV-006 v1 : mobile 2/2, angular 3/3, parité verte, aucun flaky. Port 4200 signalé au démontage, libre au contrôle ss. Le premier rejeu ciblé .NET a perdu deux processus MSBuild (MSB4166), relancé avec -m:1. Les deux échecs attendus ont été reproduits avant correction.
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

- api-mail af9311af, client-angular abe8a124, client-mobile 6f9cff3e. Aucun changement de DTO ni d’interop.
- API : 9 183 réussites, 19 ignorés, 0 échec. Intégration 1 603 réussites, 18 ignorés. Aucun crash.
- Passe qualité §Q appliquée directement au diff de chaque dépôt, sans commande native /simplify sous Codex. Réutilisation des services de lecture et contrôles mécaniques, aucune retouche. Le Set mobile emploie bien dossier et UID. Lint des fichiers modifiés sans erreur, avertissements weda2 de taille et de documentation, spec ignorée par sa configuration.
- DoD : 9/10 vérifiés, porte /e2e à rejouer après nettoyage. Les trois empreintes sont marquées après vérification des branches poussées. Suite /review --code.

### Reprise 1 après /review --code

- B1 et S1 weda2 : retrait temporaire du filtre isRead et de la garde de page, deux tests rouges sur une lecture indue. Après restauration, pastille encore absente. La référence des messages connus ne retient désormais que les éléments lus. Les 45 tests ciblés passent.
- S2 mobile : deux tests rouges en retirant temporairement les gardes de génération de boîte et de page. Gardes restaurées et tests verts.
- §Q et auto-relecture des diffs de reprise, git diff --check et lint ciblé sans erreur. Temporisation dans la spec weda2 calée sur le délai du composant. Aucun changement de contrat.
- Builds et suites complets verts, weda2 12/12 cibles dont 9 en cache, mobile 2 507 réussites. Commits poussés et verts marqués sur client-angular 61780ae1 et client-mobile e116139d. Vert api-mail af9311af réutilisé. Porte /e2e encore à jouer.

### Reprise 2 après /review

- B2 : sur 61780ae1, la spec d’un élément non lu déjà présent hors des bulles échoue seule sur les 46, avec une pastille à tort. La référence du fil est initialisée une seule fois à l’ouverture, indépendamment du filtre des copies lues. Les relectures ne la remplacent plus. B1 et B2 passent ensemble, 46/46.
- Lint ciblé sans erreur, build et suite weda2 verts (12/12 dont 9 en cache). §Q sur le diff d’intégration, garde de page et abonnements conservés, temporisations de test uniquement, aucune retouche. Vert marqué sur cdc59914 après push. Verts api-mail et client-mobile vérifiés par empreinte.
- Commits weda2 : abe8a124 reporter la lecture de la copie reçue dans la liste, 61780ae1 conserver la pastille pour une arrivée pendant la lecture, cdc59914 conserver les éléments du fil connus à l’ouverture.

### Synchronisation 1

Décision humaine du 20 décembre, synchronisation anticipée pour intégrer 9adbb0a0 dans weda2. Aucun conflit ni ajustement manuel. Les deux diffs de résolution sont vides. Les deux branches synchronisées sont poussées et leurs verts marqués.

- **api-mail** — tête avant fusion : af9311af627238ebb00e98a50960870ab02b2544, base avant fusion : 53e474df144e0553fdb088fd7e59ebd584a75a6b, fusion : 056bf7ae28035b8a4efdd5925b68040713eff7f9.
  Seul le catalogue a reçu E2E-INBOX-002 v1, conservé avec E2E-CONV-006 v1. Build 94 s, suite 29 min 36 s, 9 183 réussites, 19 ignorés, 0 échec.
- **client-mobile** — tête avant fusion : e116139d43b49108a5751c37550f5fb2cc7d7b26, base avant fusion : ad2d91ca8f12c09ac4e2f2be2acd1c6f9fccff87, fusion : e116139d43b49108a5751c37550f5fb2cc7d7b26.
  Déjà à jour, empreinte verte de /develop vérifiée.
- **client-angular** — tête avant fusion : cdc599149c0d290c59cdb6e974ff710f6f821ac6, base avant fusion : 65e4cc5742c76afd7ae5e953a77c6324327a7357, fusion : 9e2220867cc0b90c293f42179315eaaaf9b7eded.
  Build 41 s, suite 2 min 42 s, 12/12 cibles dont 9 en cache. Build de production MSS supplémentaire en 32 s, 753,80 ko pour 1 Mo, sans dérogation.

### Synchronisation 2

Décision humaine du 20 décembre après le premier passage /e2e. Six commits reçus par weda2. Aucun conflit ni ajustement manuel. Le diff de résolution est vide.

- **api-mail** — tête avant fusion : 056bf7ae28035b8a4efdd5925b68040713eff7f9, base avant fusion : 0b49c09f148cc555eb48a4c67c7e95d17d7168fa, fusion : 056bf7ae28035b8a4efdd5925b68040713eff7f9.
  Déjà à jour, empreinte verte de /develop vérifiée.
- **client-mobile** — tête avant fusion : e116139d43b49108a5751c37550f5fb2cc7d7b26, base avant fusion : ad2d91ca8f12c09ac4e2f2be2acd1c6f9fccff87, fusion : e116139d43b49108a5751c37550f5fb2cc7d7b26.
  Déjà à jour, empreinte verte de /develop vérifiée.
- **client-angular** — tête avant fusion : 74566d32a6e13d73aa43e393b83d5980b8e54ac2, base avant fusion : 58f71ae373f5d4550f2b2bb7658834c27ff24bf6, fusion : 332be1fa3afe5383b3a4a65ecabc0b76c899b8dc.
  Build 37 s, suite 103 s, 12/12 cibles dont 9 en cache. Branche poussée et vert marqué.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED
- Relecteur indépendant reviewer, Serena : indisponible (connexion MCP), repli git grep.
- Règle 1b : GET conversation → SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate, rouge sur la relecture INBOX avant correctif, contrôle aussi page 2 et imputation. Parcours → E2E-CONV-006 v1 rouge puis vert sur les deux clients. API et mobile approuvés.
- Contrats :
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

#### À corriger par la reprise
- B1 weda2 : prouver par mutation du filtre isRead qu’une arrivée entre page 1 et relecture du fil reste non lue et ne baisse pas le compteur.
- S1 weda2 : préserver la pastille pour cette arrivée lors d’une relecture avec une bulle envoyée. Vérifier la garde contre une réponse périmée.
- S2 mobile : prouver les gardes de changement de boîte et de page pendant la relecture.

#### Arbitrage humain
Aucun.

### Passage 2 (revue anticipée) — CHANGES REQUESTED
- Relecteur indépendant reviewer, Serena : indisponible (permissions MCP), repli git grep. B1, S1 et S2 corrigés. Contrats inchangés, règle 1b vérifiée comme au passage 1.
- B2 introduit en reprise 1, distinct de B1. Un élément non lu déjà présent et exclu des bulles peut déclencher une pastille à chaque synchronisation.

#### À corriger par la reprise
- B2 weda2 : voir rouge puis vert un élément du fil non lu absent des bulles dès l’ouverture, sans fausse pastille après synchronisation. Préserver la preuve de B1.

#### Arbitrage humain
Aucun.

### Passage 3 (revue anticipée) — APPROVED
- Relecteur indépendant reviewer, Serena : indisponible (permissions MCP), repli git grep. B2 corrigé sans récidive de B1, S1 et S2. Aucun arbitrage.
- api-mail approved at af9311af627238ebb00e98a50960870ab02b2544
- client-angular approved at cdc599149c0d290c59cdb6e974ff710f6f821ac6
- client-mobile approved at e116139d43b49108a5751c37550f5fb2cc7d7b26
- Règle 1b : GET conversation → SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate, rouge sur INBOX avant correction. Parcours → E2E-CONV-006 v1 rouge puis vert sur les deux clients.
- Point non bloquant weda2 : si une confirmation remplace la page avant la toute première réponse du fil, la pastille peut attendre la prochaine relecture contenant la bulle envoyée. La fenêtre entre première page et première réponse du fil préexistait à la tâche.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
- Point non bloquant mobile antérieur à la tâche, la relecture peut inclure dans la référence une arrivée entre la page et le fil, sans la signaler dans la pastille.

### Passage 4 (synchronisation anticipée, décision humaine du 20 décembre)

Intégration de la correction du budget de production MSS et du scénario au clavier associé au catalogue. Les deux reprises précédentes restent inchangées.

### Passage 5 (revue de la synchronisation) — APPROVED
- Relecteur indépendant reviewer, Serena : indisponible, repli git grep et git show --remerge-diff. Les deux fusions préservent les deux côtés sans résolution manuelle.
- api-mail approved at 056bf7ae28035b8a4efdd5925b68040713eff7f9
- client-angular approved at 9e2220867cc0b90c293f42179315eaaaf9b7eded
- client-mobile approved at e116139d43b49108a5751c37550f5fb2cc7d7b26
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

### Passage 6 (synchronisation après décision humaine du 20 décembre)

La reprise du parcours clavier demande de synchroniser les trois branches avant le rejeu. Aucun changement de scénario ni de montage reçu dans la fusion.

### Passage 7 (revue de la synchronisation) — APPROVED
- Relecteur indépendant reviewer, Serena : disponible, aucune recherche de symbole requise. git show --remerge-diff et git diff confirment les deux côtés de la fusion sans résolution manuelle.
- api-mail approved at 056bf7ae28035b8a4efdd5925b68040713eff7f9
- client-angular approved at 332be1fa3afe5383b3a4a65ecabc0b76c899b8dc
- client-mobile approved at e116139d43b49108a5751c37550f5fb2cc7d7b26
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

### Passage 8 (revue finale) — APPROVED

- Relecteur indépendant reviewer, Serena : aucune recherche, aucun symbole modifié depuis les approbations. Bash indisponible pour le relecteur. Vérifications directes complémentaires de git diff, git status et des empreintes sur les trois dépôts, aucun écart.
- Build et tests verts de /develop réutilisés pour api-mail 056bf7ae, client-mobile e116139d et client-angular 332be1fa. Aucune modification après validation. Les trois branches d’intégration sont déjà incluses. 12 fichiers applicatifs au total.
- DoD 10/10 vérifiée. Le test d’intégration HTTP SelfCopy_OnlyPageOneReadsInbox_AndTracesTheDelegate est passé du rouge au vert sur la lecture de la copie reçue. Il contrôle la page suivante, la bulle unique, le délégataire et son rôle. Tests unitaires et composants rouges puis verts, aucun ajout de journalisation sensible.
- E2E-CONV-006 v1 selon arbitrage, présent au catalogue et dans les deux clients. Socle et scénario clavier de synchronisation verts. Prévention dans conventions/e2e.md. Suivi d’outillage task-574. Recette humaine à faire, plan en cases à cocher dans les trois PR sans identifiant personnel. Aucun arbitrage ouvert.
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact

## Sonar log

- Phase 1 sur af9311af, Quality Gate OK. Zéro nouvelle anomalie et zéro point de sécurité à examiner. Aucune correction ni test supplémentaire à cette étape.
- Phase 2 facultative, 0/5 itérations. Les 24 anomalies historiques restent hors périmètre. SonarQube 26.12 utilise le paramètre project pour les points de sécurité.
- Build Release et cinq suites OpenCover réussis, 9 183 réussites, 19 ignorés, zéro échec. Vert renouvelé.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 96,5 % | 97,6 % | +1,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,4 % | −0,1 pt |
| Duplication | 0,3 % | 0,2 % | −0,1 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

### Synchronisation 1

Analyse non rejouée. Aucun nouveau commit hors fusion et aucun changement C# depuis af9311af. Les mesures initiales ci-dessus sont conservées.

### Synchronisation 2

Analyse non rejouée. Tête api-mail inchangée depuis la synchronisation 1. Aucun changement C# depuis af9311af. Mesures conservées.

## Lint log

- Mode affected, base `origin/feature/nova-mss-weda-integration` actualisée à 58f71ae3. Lint limité au périmètre MSS, build sur toutes les cibles affectées.
- Nx a contrôlé quatre cibles malgré le filtre tag:scope:mss, sans produire le JSON demandé. Repli documenté, les trois projets MSS ont zéro erreur et 109 avertissements. ESLint sur les trois fichiers de la tâche donne zéro erreur et huit avertissements dont une spec ignorée. Sortie JSON identique avant et après correction automatique. Aucun fichier changé.
- Arrêt sur mss:build:production, 2,36 Mo pour 1 Mo sur cdc59914. La branche de tâche ne contient pas encore le correctif 9adbb0a0 intégré après son départ. Aucun budget modifié. Arbitrage demandé dans questions/task-556.md le 20 décembre. La tâche reste en cours.
- Tests affectés avec couverture, lint mobile, porte /e2e, revue finale et rédaction différés. Les parcours verts de développement précèdent la revue et ne remplacent pas la porte.

| Itération | Erreurs avant → après | Avertissements avant → après (fichiers de la tâche) | Build | Tests affectés |
|---|---|---|---|---|
| 1/5 | 0 → 0 | 8 → 8 | weda2 en cache, MSS en échec | non joués |

### Synchronisation 1

- Reprise autorisée le 20 décembre. Base de lint actualisée à 253f6f42, périmètre tag:scope:mss, build et tests sans restriction de projet. Le format JSON manquant de Nx a nécessité le repli run-many et ESLint JSON.
- Le build de production MSS passe à 753,80 ko, limite de 1 Mo inchangée et sans dérogation. Avertissement à 500 ko. Le build weda2 passe à 901,50 ko.
- Les trois fichiers de la tâche conservent huit avertissements, aucune erreur. Après synchronisation, deux imports de mail-key.util dans mss-mail.component.ts déclenchaient import/no-duplicates. Correction automatique ESLint, résultat identique au fichier de la branche d’intégration 253f6f42, commit 74566d32 poussé. Aucun autre fichier modifié.
- Build et suite complète weda2 verts sur le code final, 12/12 cibles, marqueur renouvelé. Les quatre cibles lint passent et les trois projets MSS ont zéro erreur.

| Itération | Erreurs MSS avant → après | Avertissements MSS | Build | Tests affectés sans cache avec couverture |
|---|---|---|---|---|
| 1/5 | 2 → 2 | 109 | 2/2 | 3/3 |
| 2/5 | 2 → 0 | 109 | 2/2 | 3/3 |

### Synchronisation 2

- Base 54f54a75, périmètre tag:scope:mss, quatre cibles lint vertes. Repli run-many et ESLint JSON, rapport absent sur Nx. Les trois fichiers de la tâche restent à zéro erreur et huit avertissements. Aucune modification par ESLint.
- Build MSS 757,86 ko sous la limite inchangée de 1 Mo, weda2 905,55 ko en cache. Tests affectés sans cache avec couverture, vert de la suite complète conservé.

| Itération | Erreurs MSS avant → après | Avertissements MSS | Build | Tests affectés |
|---|---|---|---|---|
| 1/5 | 0 → 0 | 109 | 2/2 | 3/3 |

## Lint mobile log

- client-mobile, npm run lint avec ESLINT_USE_FLAT_CONFIG=false. Zéro erreur, zéro avertissement, zéro correction possible. Aucune itération sur cinq. Vert de /develop réutilisé sur e116139d.

### Synchronisation 2

Nouveau passage npm run lint vert sans erreur ni avertissement, zéro correction, même empreinte e116139d.

## Historique du premier passage e2e (avant synchronisation 2)

Socle + 1 scénario créé (E2E-CONV-006 v1) + 1 apporté par la synchronisation (E2E-INBOX-002 v1). Les deux rapports exécutés portent le même périmètre que scope.txt. Le scénario créé est vert sur les deux clients.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile | verte, jouée avec angular | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 17 s |
| angular | api-mail et client-angular | rouge, jouée avec mobile | 3 verts, 0 flaky, 1 rouge, 0 quarantaine | 3 min 15 s |

- Montage commun 91 s, suites mobile 73 s et angular 102 s, parité 1 s par voie, démontage commun 2 s. Durée commune sous 150 % de la médiane des dix derniers passages.
- Catalogue de la branche de tâche, api-mail 056bf7ae. Aucune quarantaine, aucune divergence ouverte, aucun parcours modifié sans spec. Ports libres et aucun conteneur résiduel.
- E2E-INBOX-002 échoue deux fois à la lecture des réglages, avant la navigation au clavier. Code 1 pour la voie et la porte. La cause de la déconnexion reste à établir.

**E2E : ROUGE** — 1 motif(s) de blocage.

**Bloquant** (1) :

- [angular] rouge : « inbox — parcourir, ouvrir et sélectionner les messages au clavier » (E2E-INBOX-002)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-002 | 1 | headless | Parcourir, ouvrir et sélectionner les messages au clavier | ❌ | — |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-CONV-006 | 1 | headless | Ouvrir le fil lit la copie reçue d’une réponse à soi-même | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Diagnostic du 20 décembre

Les deux traces Playwright indiquent une rupture de connexion avant toute réponse HTTP à OtherDevice.userSettings. L’appel aux réglages passe par le proxy local 4200 vers 5052 et précède la première action clavier. Le montage commun attend le signal du backend et la racine de weda2. AppHost est démarré, sans arrêt observé. Son journal signale des rejets de création de drapeaux Flagsmith, sans lien établi avec la coupure. Le journal du serveur web est vide. Les autres parcours sont passés. La cause exacte reste ouverte. La tâche d’outillage task-574 a été rédigée et transmise au pilote pour ce défaut récurrent.

## E2E log

Socle + 1 scénario créé (E2E-CONV-006 v1) + 1 apporté par la synchronisation (E2E-INBOX-002 v1). Les deux rapports exécutés et les empreintes concordent avec scope.txt.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | API et mobile inchangés | vert réutilisé de task-556 du 20 décembre à 08 h 05 | 2 verts | 0 s |
| angular | weda2 synchronisé | verte, jouée seule | 4 verts, 0 flaky, 0 rouge | 3 min 12 s hors démontage |

- Montage 86 s, suite 105 s, parité 1 s. Durée totale mesurée de la commande 6 min 13 s avec démontage. Ports libres et aucun conteneur résiduel.
- Catalogue api-mail 056bf7ae. Aucune quarantaine, divergence ou dérogation. Aucun parcours modifié sans spec. Après la coupure du premier montage, le parcours clavier a réussi dès le premier essai du rejeu.

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-INBOX-002 | 1 | headless | Parcourir, ouvrir et sélectionner les messages au clavier | ✅ | — |
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |
| E2E-CONV-006 | 1 | headless | Ouvrir le fil lit la copie reçue d’une réponse à soi-même | ✅ | ✅ |

**Parité : verte** — aucun écart entre le catalogue et les suites.


## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/423 [label: awaiting-human-merge]
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12704 [label: awaiting-human-merge]
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/162 [label: awaiting-human-merge]

## Merged

Mergée le 2026-12-20 par l'humain (`/merge task-556 --i-tested`), nuit e2e du 2026-12-20 verte.

- `api-mail` : PR #423 squashée en `1f414286`, CI develop verte (run 50604586810)
- `client-mobile` : PR #162 squashée en `6369af5b`, CI develop verte (run 50604599875)
- `client-angular` : PR 12704 complétée (squash) en `c36ec06e` sur `feature/nova-mss-weda-integration`
- Branches `fix/hpf-task-556-conversation-la-copie-recue-d-un-message` supprimées (distantes et locales)
