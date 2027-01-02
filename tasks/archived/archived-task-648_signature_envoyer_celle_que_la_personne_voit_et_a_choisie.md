# task-648 — La signature envoyée est celle que la personne voit et a choisie

**Repos**: dtos-mss, api-mail, client-angular, client-mobile
**Reprises**: 3
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E1, E2 et E3** de l'épreuve « rédaction » :
> 1. « Aucune signature » empêche **toute** signature : le choix doit arriver au serveur ;
> 2. une signature placée sous le message cité est un défaut ;
> 3. part la signature de **la personne qui envoie**.
>
> Décisions humaines du 2027-01-01, sur Q1, Q2 et Q3 : voir « Questions tranchées ». Q2 ajoute le constat **E10** à la task.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-redaction/` (commit `a9ebf5b6`), `rapport.md`, sur api-mail `e81b534d`.
> **Porteur de contrat** : `dtos-mss`. Le choix de signature est un champ nouveau : jamais en même temps qu'une autre task de contrat.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Votre secrétaire prépare un courrier. Vous le relisez et vous l'envoyez. Un autre jour, vous choisissez « Aucune signature » pour
un mot rapide.

### Le problème

Le courrier part signé de votre secrétaire. Le mot rapide part quand même avec votre signature, alors que l'écran n'en montrait
pas. Et sur le web, vos messages partent souvent avec deux signatures, la seconde sous le texte de votre confrère.

### Le risque pour vous

Le destinataire se trompe sur l'auteur du message. Votre signature semble approuver un texte que vous n'avez pas écrit.

### Le comportement attendu

Une seule signature, la vôtre, au-dessus du message cité, telle que l'écran la montre. Ou aucune, si vous l'avez choisi.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E1**, mineur, courant | R2 : la signature vue à l'écran, une fois, au-dessus de la citation | sur le web, deux signatures, la seconde sous le message cité | `src/Application/Services/Implementation/SmtpService.cs:437` | 40000189, 10000124, 40000004 |
| **E2**, majeur, occasionnel | R2 | « Aucune signature » choisi, le message part signé, web et mobile | même site | 40000142, 40000184, 30000167 |
| **E3**, majeur, occasionnel | R7 : la signature de la personne qui envoie | un brouillon repris part signé de la personne qui l'a commencé | `src/Application/Services/Implementation/DraftService.cs:446` | 30000025 |

**Causes** :
- E1 : l'éditeur web retire le commentaire `<!-- signature -->` et ne garde que `data-mss-role="signature"`, que le serveur ne
  cherche pas ;
- E2 : le choix n'est qu'un effacement à l'écran, le serveur croit à un oubli ;
- E3 : la signature est du simple texte dans le brouillon.

## Règles

1. Le client transmet le choix de signature avec le message et avec le brouillon : une signature, ou aucune. Le brouillon rouvert
   retrouve ce choix.
2. « Aucune signature » : le serveur n'en ajoute jamais.
3. Le serveur reconnaît la signature déjà présente, avec les deux repères (commentaire et `data-mss-role`). Il n'en ajoute pas une
   seconde.
4. Quand le serveur ajoute une signature, elle se place **au-dessus** du message cité.
5. Un brouillon repris par une autre personne : la signature de la première est remplacée par la signature par défaut de celle
   qui envoie. Si elle n'en a pas, il n'y en a aucune. L'écran la montre **avant** l'envoi.
6. La règle 5 vaut aussi pour un brouillon envoyé sans être rouvert.
7. Les règles valent pour **toutes les portes d'envoi** : envoi direct, brouillon, annule et remplace, envoi en attente, réponse dans
   la conversation.
8. La signature ajoutée par le serveur figure aussi dans la version en texte simple, au-dessus du message cité, sans balise (Q2).
9. Un brouillon marqué « Aucune signature » reste sans signature quelle que soit la personne qui l'envoie : la règle 2 l'emporte
   sur la règle 5 (Q3).
10. Seul le bloc de signature est remplacé. Le texte écrit et le message cité ne changent pas.

## Questions tranchées — décisions humaines du 2027-01-01

- **Q1** — Un message arrive sans signature **ni** choix (autre logiciel, écran pas encore chargé) : le serveur ajoute la **signature par
  défaut** de la personne qui envoie, comme aujourd'hui.
- **Q2** — La signature ajoutée par le serveur figure dans les **deux versions** du message, mise en forme et texte simple (constat E10).
- **Q3** — La première personne avait choisi « Aucune signature », une autre envoie : le choix « **Aucune** » est **gardé**. L'écran le
  montre, et la personne qui envoie peut remettre sa signature.

## Tests rouges à intégrer (3 tests)

`RedactionTestsRouges.cs.txt` : `Constat_E1_…`, `Constat_E2_…`, `Constat_E3_…`. Ils se compilent avec `EpreuveRedaction.cs.txt`.
- E2 n'envoie aujourd'hui aucun choix : il doit **porter le choix transmis**, sinon il tomberait dans le cas Q1.
- Le test de `SmtpServiceCoverageTests` qui affirme l'ajout automatique est à adapter, pas à supprimer.
- `Constat_E4`, `E5` et `E9` restent hors de cette task.

## Points de vigilance

- **Ordre de livraison** : `dtos-mss`, puis api-mail, puis les clients. Le champ est facultatif : un client plus ancien envoie sans lui.
- **client-blazor** utilise `dtos-mss` mais n'a pas de choix « Aucune signature », et garde le commentaire. Seule sa version de paquet
  monte, si `/develop` le demande.
- **api-mcp** ajoute déjà la signature avec les commentaires : ses brouillons ne doivent pas en recevoir une seconde.
- Web : `mail-compose.component.ts` et `mss-role.extension.ts`. Mobile : `mail-compose.component.ts` (`injectSignature`,
  `stripSignature`).
- La trace d'envoi reste au nom de la personne qui envoie (règle 14).
- task-642 intègre les tests verts de la même épreuve : ne pas les refaire.

## Hors périmètre

- E4 à E9 de la même campagne, et l'effacement du texte collé depuis un formulaire.
- Des signatures communes à une boîte : elles restent personnelles.

## Definition of Done

- [x] Build et tests verts sur chaque dépôt touché ; `contract_impact.py check` lu, son verdict noté
- [x] Les 3 tests rouges sont intégrés, vus rouges, puis verts ; le message **reçu** est relu (règle 1b)
- [x] « Aucune signature » : test d'intégration pour chaque porte d'envoi de la règle 7
- [x] Le choix est gardé dans un brouillon enregistré puis rouvert : test d'intégration
- [x] Une autre signature que celle par défaut est choisie : elle seule part, au-dessus de la citation
- [x] Brouillon repris : titulaire vers délégataire, délégataire vers titulaire, et personne sans signature
- [x] Sans choix transmis : la signature par défaut part, une seule fois, au-dessus de la citation (Q1)
- [x] La signature ajoutée par le serveur est dans la version en texte simple du message **reçu**, une seule fois : test
      d'intégration vu rouge (Q2, E10)
- [x] Brouillon « Aucune signature » envoyé par une autre personne : aucune signature, rouvert ou non : test d'intégration (Q3)
- [x] Web et mobile, tests unitaires vus rouges : le choix part avec le message et le brouillon ; un brouillon d'une autre personne
      s'ouvre avec la signature de la personne connectée
- [x] Scénario **E2E-SIGNATURE-002** : « Aucune signature » choisi, le message reçu n'en porte pas. Scénario **E2E-SIGNATURE-003** : un
      brouillon préparé par une délégataire et envoyé par le titulaire porte la seule signature du titulaire. `mobile: requis`,
      `angular: requis`, vus rouges
- [x] Fiches d'aide `signatures.md` et `brouillons.md` à jour ; `python Tools/aide/aide.py check --task task-648` vert
- [x] La PR api-mail rappelle les décisions Q1, Q2 et Q3

## Manual Test Plan

1. Lancer l'application comme d'habitude, avec une boîte de test partagée entre deux personnes, chacune avec sa signature.
2. Sur le web, répondre à un message en tapant du texte : le message reçu porte une signature, au-dessus de la citation.
3. Écrire un message, choisir « Aucune signature », envoyer : le message reçu n'en porte aucune. Refaire sur le mobile.
4. La première personne prépare un brouillon. La seconde l'ouvre : l'écran montre **sa** signature. Elle envoie : le message reçu porte
   la même, et elle seule.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — titulaire, délégataire et membre envoient comme aujourd'hui (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — l'envoi est tracé au nom de la personne qui envoie ; la signature visible dit désormais la même chose
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
- `dtos-mss` (pushed) : fix/hpf-task-648-signature-envoyer-celle-que-la-personne — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/fix/hpf-task-648-signature-envoyer-celle-que-la-personne
- `api-mail` (pushed) : fix/hpf-task-648-signature-envoyer-celle-que-la-personne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-648-signature-envoyer-celle-que-la-personne
- `client-mobile` (pushed) : fix/hpf-task-648-signature-envoyer-celle-que-la-personne — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-648-signature-envoyer-celle-que-la-personne
- `client-angular` (pushed, TFS) : fix/hpf-task-648-signature-envoyer-celle-que-la-personne — depuis feature/nova-mss-weda-integration

## Develop log

- **Dépôts** : dtos-mss `0013506` (paquet **687.0.0** : `NoSignature`, `SignatureId` sur `SaveDraftDto`, `DraftDto`, `MailDto`,
  `ConversationReplyRequestDto`), api-mail, client-mobile, client-angular. `client-blazor` reste sur le paquet 533 : hors `**Repos**`,
  les champs ajoutés sont optionnels.
- **Choix de conception** :
  - Un brouillon rouvert sans signature ni choix montre désormais la signature par défaut, que le serveur ajouterait à l'envoi (Q1).
  - Le brouillon d'une autre personne est lu avec la signature de la personne connectée. Rien n'est réécrit à la lecture.
  - Le texte tapé **dans** le bloc de signature en sort (règle 10) : au début, à la fin, ou entre deux lignes. Une retouche d'un seul
    tenant au milieu de la signature suit la même règle : elle passe dans le message, rien ne se perd.
- **contract_impact** : `api-mcp : aucun impact` ; `client-mobile : aucun impact` ; `client-angular : aucun impact`.
- `Aide : fiche mise à jour` (`signatures.md`, `brouillons.md`), `aide.py check` à 0.
- `frontend-design : sans objet` (ni gabarit, ni style, ni libellé).
- `Serena : utilisé (1 recherches)`.
- **Passe qualité** : relecture en ligne des trois diffs, contrôles mécaniques (minuteries, clés d'UID, arbre des dossiers, fins de ligne,
  C#) sans constat.

### Preuves rouges

- **Serveur** : `SentSignatureEndToEndTests` 31 rouges sur 34 sur le code d'origine. Texte tapé dans le bloc et commentaire de tête :
  rouges par mutation. Texte entre deux lignes : `SignedBodyTests` 4 rouges avant le correctif.
- **Web** 22 rouges et **mobile** 17 rouges avant l'implémentation.
- **e2e**, banc monté sur `origin/develop` (serveur et clients), puis sur le correctif :
  - E2E-SIGNATURE-002 : web rouge sur « le message reçu ne porte aucune signature ». Mobile rouge sur « le texte tapé reste » (le choix
    effaçait le texte), et rouge sur « le message reçu ne porte aucune signature » quand le client ne transmet plus le choix.
  - E2E-SIGNATURE-003 : web et mobile rouges sur « le titulaire voit sa signature ».
  - Verts sur le correctif, rejoués avec E2E-SIGNATURE-001, E2E-MAIL-002, E2E-DRAFT-003, E2E-SHARED-001 et 002.
- **Trouvé par E2E-SIGNATURE-003** : le texte tapé entre deux lignes de la signature disparaissait à la reprise du brouillon. Corrigé.

### Validation

- **api-mail** `549777e6` : build 0 erreur. Suite complète : 10 259 tests, **1 rouge préexistant, hors task** :
  `AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge aussi sur `origin/develop` (3 essais sur 3), déjà relevé par
  task-457, 459, 468 et 499. Un test chronométré (`Sanitize_AFlatBodyOfManySiblings_IsReadInLinearTime`) a rougi sous la charge des
  lots parallèles, vert quatre fois ensuite, dont une fois dans sa suite entière. **Vert non marqué** à cause du rouge préexistant :
  `/review` rejouera la suite.
- **client-mobile** `9e1d9e3` : build et 2 728 tests verts, vert marqué.
- **client-angular** `26bba475` : build et suite complète verts, vert marqué.

### Auto-contrôle DOD

Chaque critère est couvert. Restent à `/review` : le rappel de Q1, Q2 et Q3 dans la PR api-mail ; les voies e2e complètes du périmètre à `/e2e`.

### Reprise 1 après /review

- **B1** — Version texte : le texte tapé est coupé aux mêmes caractères que dans le HTML (`SignedBody.WithTypedTextOut`). Test
  `ADraftTakenOver_FromTheMobile_KeepsTheTypedText_AndOneSignature_InBothVersions` (HTML **et** texte du message reçu), rouge par mutation.
- **B2** — Plusieurs retouches : chaque ligne du bloc est une ligne de signature, presque identique comprise, ou du texte, qui sort. Même
  règle sur le serveur, le web et le mobile. Rouge par mutation (serveur, 2 cas) ; rouges sur l'ancien code : web 6, mobile 5.
- **B3** — Blocs refermés en nombre : signatures distinctes, 10 au plus. Motifs refermés ajoutés à `AHostileBody_IsReadInLinearTime`.
- **B4** — Le brouillon ouvert signé sans choix connu : effacer la signature transmet « Aucune signature ». Tests du composant et de
  l'utilitaire, rouges sur l'ancien code (web 2, mobile 2).
- **S1** — « le patient m'a écrit : » n'est plus un en-tête de citation : un espace précède « a écrit ». Rouge web et mobile.
- **S3** — Web : un bloc repéré par ses seuls commentaires reçoit son conteneur, comme sur le mobile. Rouge sur l'ancien code.
- **S4** — Les 3 tests déjà verts du premier rouge (31 sur 34) : `WithoutAnyChoice_EverySendDoor_SignsOnce_InBothVersions` pour
  `ConversationReply` et `ConversationReplySetAside`, et `ADraftMarkedWithoutSignature_IsSigned_WhenTheSenderChoosesHerSignature`. Ces trois
  comportements étaient déjà justes : ils sont gardés contre une régression.
- **Tests changés** : « Dr Retouché » (aucune ligne reconnue) restait dans le bloc, ce qui était le défaut B2. Le cas est devenu une vraie
  retouche (« Dr Mo »).
- **Validation** : client-mobile 2 736 tests et client-angular verts, marqués. api-mail : build 0 erreur, suite complète rejouée en
  5 lots. Trois rouges pendant les lots, machine chargée : deux tests de temps (verts rejoués seuls, suite application 5 391 verte ; la
  marge de `AHostileBody_IsReadInLinearTime` est élargie, son coût est linéaire : 1,1 s pour 1 Mo) et `EnsureAccountAsync_UnderConcurrency…`
  (budget de 3 s dépassé, vert rejoué). `AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge aussi sur `develop`, a été
  **vert** dans la suite et rouge rejoué seul : il dépend de l'ordonnancement. api-mail n'est **pas** marqué vert.


### Reprise 2 après /review

- **N1** — À l'écriture, le bloc de signature ne change plus : l'auteur envoie ce qu'il voit. Ses signatures, passées comprises et sans
  leurs images, sont gardées avec le brouillon (`DraftEntry.AuthorSignatures`, jamais rendues à un client), et le texte tapé sort du bloc
  quand une **autre** personne reprend le brouillon. Tests d'intégration sur le message reçu, HTML et texte :
  `ADraftWhoseSignatureIsNoLongerTheSavedOne_LeavesAsItsAuthorSeesIt` (3 cas) et
  `ADraftTakenOver_AfterItsAuthorChangedHerSignature_CarriesTheSenderSignatureOnly`, **4 rouges** sur le code d'avant.
  `ADraftTakenOver_WhoseSignatureWasRewritten_KeepsThatText_AndTheSenderSignatureOnce` garde le cas indécidable : une signature réécrite en
  entier ne se distingue pas d'un texte tapé à sa place. Elle reste visible au-dessus de la nouvelle signature, rien n'est perdu
  (règle 10). Même choix sur les écrans quand la personne change de signature.
- **N2** — Web et mobile : seul le bloc de signature extérieur compte. Test au rôle recopié sur chaque paragraphe, rouge sur les deux.
- **N3** — Une ligne de plus de 200 caractères n'est jamais rapprochée. Serveur, web, mobile ; rouge sans la borne (6 s pour 50 lignes).
- **N4** — Web : `REPLY_HEADER` exige l'espace avant « a écrit ». Test rouge : la phrase du médecin et sa suite étaient retirées.
- **Preuves ajoutées** — B3 : sans la borne des signatures distinctes, les motifs refermés dépassent 280 s. S1 serveur : sans `IsElided`,
  `Sign_APhraseOfTheDoctor_IsNotAQuoteHeader` est rouge (2 cas).
- **Validation** : api-mail `ab88faa2`, suite complète verte. Un test de temps sans lien (`HtmlBodySanitizerAllowlistTests`) est tombé
  pendant les lots parallèles ; suite application rejouée seule : 5 393 verts. Le test concurrent du registre, rouge aussi sur `develop`,
  est vert cette fois : il dépend de l'ordonnancement, donc api-mail n'est pas marqué. client-angular vert. client-mobile : un délai
  dépassé sur `ContactsPage` (hors task), puis 2 738 verts au second passage. Les deux clients sont marqués.

### Après l'approbation du passage 3

- **S5, S6** — Les signatures gardées avec le brouillon partent quand l'auteur change, et suivent un second POST. Deux tests rouges sur le
  code d'avant : `Write_KeepsThePastSignaturesOfItsAuthor…` et `ADraftTakenOver_AfterItsAuthorChangedHerSignature…(savedAgainByPost: True)`.
- **S8** — Seuil du test de N3 ramené à 1 s (39 ms mesurés, 6 s sans la borne). **S10** — Fiche `signatures.md` complétée.

### Reprise 3 (constat du passage 4)

- **F1** — test d'intégration `ADraftWhoseSendByAnotherPersonFailed_ComesBackToItsAuthor_WithHerSignatureOnly` (formes web et mobile) : A prépare, l'envoi de B
  est refusé (aucun destinataire), A rouvre, ajoute le destinataire et envoie. Le message **reçu** porte une fois la signature de A et jamais celle de B,
  dans les deux versions. **Preuve rouge par mutation** : `entry.AuthorSignatures = null` retiré de `TakeOverAsync` → 2 échecs sur 2, la signature de B
  reste (attendu 0, obtenu 1) dans les deux versions. Ligne restaurée, 2 verts.
- **S-a** — 4 motifs d'une seule balise de 200 000 caractères : 27 à 329 ms.
- **S-b** — seuil gardé à 5 s : le pire motif prend 0,6 s au repos, mais le test a déjà dépassé la limite sous la mesure de couverture en
  parallèle. Le baisser à 2 s rendrait le test instable.
- Suggestions du passage 5 corrigées aussitôt : le refus d'envoi est affirmé (400 et erreur rangée sur le brouillon), et le motif de balise
  géante se referme vraiment.
- Aucun code de production changé. Commits `9f91e966`, puis celui des suggestions. Serena : sans objet (aucun symbole modifié).
- Suite complète sur `b7d2d40a` : intégration 2 058 verts + 9 cas à identifiant joués à part, **1 rouge**
  (`AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge aussi sur `develop`, hors du diff) ; api 1 600, domain 473, infrastructure 801 ;
  application 5 424 verts rejouée seule (2 tests de délai rouges pendant les 5 lots d'intégration, verts ensuite).
  **Api-mail n'est pas marqué vert** : la validation finale rejoue build et suite complète.

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, new_coverage = 97,8 %. Deux analyses.
- Phase 1 — Constats corrigés : 4 `INFO`. 2 de la task (`SYSLIB1044`, `CA1859`) ; 2 `CA1859` de task-640 repris par la fusion de `develop`
  (task-644). La fusion, sans conflit, apporte task-643, 644 et 646 (`20eb9c53`).
- Phase 2 (dette existante) : non jouée (facultative).
- Build vert. Suite complète en lots avec couverture sur l'état fusionné : intégration 2 057 verts. Trois tests de temps rouges **sous
  couverture**, dont un de la task : son entrée est réduite à 200 ko, puis suite application rejouée sans couverture, 5 420 verts.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 98,3 % | 97,8 % | −0,5 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,8 % | 97,6 % | −0,2 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

### Après la reprise 3 (`b7d2d40a`, tests seuls)

Une analyse complète : Quality Gate OK, new_coverage 97,8 %, 0 violation nouvelle, tous les indicateurs inchangés par rapport à la colonne
« Final ». Aucune correction. Build et suite complète **tout verts** pendant cette analyse : intégration 2 059 verts et 3 ignorés, application 5 424, api 1 600,
domain 473, infrastructure 801 ; les 9 cas à identifiant, joués à part sur ce code, verts. Api-mail est marqué vert à ce titre.
`AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant`, rouge une demi-heure plus tôt sur le même code et rouge aussi sur `develop`, est vert ici :
il dépend de l'ordonnancement. À dire dans la PR.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

`approved at` : aucun. Relu : dtos-mss `0013506`, api-mail `549777e6`, client-mobile `9e1d9e3`, client-angular `26bba475`.
Relecteur : agent `reviewer`. `Serena : utilisé (3 recherches)`, `git grep` côté client-angular.
contract_impact : `api-mcp`, `client-mobile`, `client-angular` : aucun impact. `Aide : fiche mise à jour (signatures, brouillons)`.
Règle 1b : chaque comportement a son test d'intégration vu rouge, sauf les manques B1 et B2.

#### À corriger par la reprise

- **B1** — Texte tapé entre deux lignes de la signature (mobile) : la version **texte simple** garde la signature de la première personne
  en plus de la seconde. Lire `TextBody` dans le test d'intégration.
- **B2** — Deux retouches dans le bloc de signature : le bloc entier est pris pour la signature, le texte tapé est perdu à la reprise ou
  au changement de signature. Serveur, web et mobile.
- **B3** — Temps non linéaire de `SignedBody.Replace` sur de nombreux blocs de signature refermés (15 s pour 76 ko).
- **B4** — Brouillon signé sans `signatureId` (assistant, brouillon ancien) : signature effacée à l'écran, le message part signé. Web, mobile.
- **S1** — « Le 12 mars, le patient m'a écrit : » pris pour un en-tête de citation.
- **S3** — Web : un bloc de signature qui n'a que ses commentaires ne libère pas le texte tapé.
- **S4** — Nommer les 3 tests déjà verts au premier rouge.

#### Arbitrage humain

- **A1** — Un brouillon marqué « Aucune signature » dont **l'assistant réécrit le texte en y posant une signature** redevient signé.
  Recommandation de la forge : garder ce comportement, la signature est visible à l'écran avant l'envoi.

#### À rappeler dans la PR

- **S2** — Les brouillons enregistrés avant la livraison (7 jours au plus) n'ont pas d'auteur connu : ils gardent leur signature d'origine.

### Passage 2 (revue anticipée) — CHANGES REQUESTED

`approved at` : dtos-mss `0013506`. Relu (diff de la reprise 1) : api-mail `549777e6..d591ccb0`, client-mobile `9e1d9e3..1c6c776`,
client-angular `26bba475..1fc34b7a`. Relecteur : agent `reviewer`. `Serena : utilisé (3 recherches)`, `git grep` côté clients.
contract_impact : aucun impact sur les trois consommateurs. `Aide : fiche mise à jour (signatures, brouillons)`.
B1, B2, B3, B4, S1, S3 et S4 sont corrigés. Aucune récidive : N1 et N2 sont nés du correctif de B2.

#### À corriger par la reprise

- **N1** (bloquant) — Signature réécrite à la main, ou changée dans les réglages après le brouillon : aucune ligne n'est reconnue, le bloc
  perd son repère à l'écriture, et le serveur ajoute une seconde signature. Une ligne remplacée change aussi de place. L'envoi par
  l'auteur ne démonte pas le bloc qu'il voit. Test d'intégration sur le message reçu.
- **N2** (bloquant) — Web et mobile : le rôle recopié sur chaque paragraphe du bloc fait traiter deux fois le texte sorti. Deux
  paragraphes tapés sont collés.
- **N3** — Borner la longueur des lignes rapprochées (37 s pour 50 lignes de 1 000 caractères).
- **N4** — Web : `REPLY_HEADER` (`reply-quote.util.ts`) garde le motif corrigé par S1.
- **Preuves** — Consigner le rouge des motifs refermés de B3 et celui de S1 côté serveur.

#### Arbitrage humain

- **A1** reste ouvert (passage 1), à trancher au merge.

### Passage 3 (revue anticipée) — APPROVED

`approved at` : dtos-mss `0013506`, api-mail `ab88faa2`, client-mobile `92bf3a7`, client-angular `627e2a01`.
Relecteur : agent `reviewer`. `Serena : utilisé (3 recherches)` sur api-mail, `git grep` côté clients.
contract_impact : aucun impact sur les trois consommateurs. `Aide : fiche mise à jour (signatures, brouillons)`.
Règle 1b : chaque comportement de la reprise a son test sur le message reçu, vu rouge. N1 à N4 et les deux preuves sont corrigés.

Suggestions : **S5** (signatures d'une autre personne gardées avec le brouillon), **S6** (perdues sur un second POST), **S8** (seuil du test
de N3), **S10** (fiches d'aide) : corrigées avant `/sonar`, relues en validation finale. **S7** (texte tapé dans le bloc, replié dans la vue
chat du destinataire : comportement d'avant la task) et **S9** (« le patient a écrit : » pris pour la citation d'une réponse web, défaut
de task-488) : hors de cette task, à porter dans la PR.

#### Arbitrage humain

- **A1** — Un brouillon « Aucune signature » dont l'assistant réécrit le texte avec une signature redevient signé. Recommandation : garder.
- **A2** — Une signature réécrite en entier à la main, ou changée dans les réglages puis remplacée à l'écran, reste comme texte au-dessus de
  la nouvelle : les règles 5 et 10 se contredisent. Recommandation : garder, rien n'est perdu et l'écran le montre, sauf pour un brouillon
  envoyé sans être rouvert.

### Passage 4 (validation finale, relecture du diff depuis l'approbation) — CHANGES REQUESTED

Relecteur : `reviewer`, commits `60e9c3c5`, `ece05758`, `dee7ccc6` et fusion `20eb9c53`. Code de production jugé correct ; un test manque.
Serena : utilisé (3 recherches). Constat rendu pendant `/e2e` : les voies en cours, que le correctif aurait invalidées, ont été arrêtées et
démontées ; elles seront rejouées sur le code final.

#### À corriger par la reprise
- **F1** (bloquant, règle 1b) — l'effacement des signatures de l'auteur précédent à la reprise d'un brouillon (`DraftSignatures.TakeOverAsync`) n'est
  lu par aucun test. Cas réel : A prépare, l'envoi de B échoue, A rouvre et envoie : sans cette ligne, deux signatures partent.
- **S-a** — un cas hostile avec une seule balise géante pour l'expression du repère de rôle.
- **S-b** — le test de temps linéaire est moins sensible depuis la réduction de l'entrée : baisser le seuil si la mesure le permet.

#### Arbitrage humain
- Rien de nouveau : A1 et A2 (passage 3) restent à trancher au merge.

### Passage 5 (revue anticipée, reprise 3) — APPROVED

Relecteur : `reviewer`, commit `9f91e966` (tests seuls). F1 et S-a corrigés, S-b écarté avec mesure. Serena : utilisé (2 recherches).
Deux suggestions de test (refus d'envoi non qualifié, motif qui ne se referme pas), corrigées dans le commit suivant, à relire en validation
finale. Aide : sans objet depuis le passage 3 (aucune fiche périmée). Contrats : aucun impact pour api-mcp, client-mobile et client-angular.

- `approved at` : dtos-mss `0013506`, api-mail `9f91e966`, client-mobile `92bf3a7`, client-angular `627e2a01`

| Comportement | Test d'intégration | Preuve rouge |
|---|---|---|
| Envoi de B refusé, brouillon rouvert et envoyé par A : seule la signature de A, deux versions | `ADraftWhoseSendByAnotherPersonFailed_ComesBackToItsAuthor_WithHerSignatureOnly` (web, mobile) | mutation de `TakeOverAsync`, 2 rouges sur 2 |

### Passage 6 (validation finale) — APPROVED

Relecteur : `reviewer`, diff `9f91e966..b7d2d40a` (un commit de tests). Serena : utilisé (1 recherche), complété par `git grep`.
Build et tests : vert de /sonar réutilisé (api-mail `b7d2d40a`), vert de /develop réutilisé (client-mobile `92bf3a7`, client-angular `627e2a01`) ;
dtos-mss `0013506` reconstruit, 0 erreur. Aucun retard sur les branches d'intégration.
E2E : vert, les 2 scénarios du catalogue joués sur les deux clients. `api-mcp`, `client-mobile`, `client-angular` : aucun impact.
Aide : fiche mise à jour (signatures, brouillons).

Suggestion non retenue : préciser un commentaire de test (`SentSignatureEndToEndTests.cs:420`), à faire quand le fichier sera retouché.

- `approved at` : dtos-mss `0013506`, api-mail `b7d2d40a`, client-mobile `92bf3a7`, client-angular `627e2a01`

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Helpers/HtmlMarkup.cs`, `src/Application/Helpers/QuoteHeader.cs`, `src/Application/Helpers/SignatureBlockText.cs`, `src/Application/Helpers/SignatureChoice.cs`, `src/Application/Helpers/SignatureLayout.cs`, `src/Application/Helpers/SignatureMarkers.cs`, `src/Application/Helpers/SignedBody.cs`, `src/Application/Services/Implementation/ConversationService.cs`, `src/Application/Services/Implementation/DraftService.cs`, `src/Application/Services/Implementation/DraftSignatures.cs`, `src/Application/Services/Implementation/HtmlBodySanitizer.cs`, `src/Application/Services/Implementation/SmtpService.cs`, `src/Domain/Entities/MailDb/DraftEntry.cs`.

SHA muté : `b7d2d40a` (base `origin/develop`).

Non mutés (borne de durée) : `src/Application/Helpers/HtmlMarkup.cs`, `src/Application/Helpers/QuoteHeader.cs`, `src/Application/Helpers/SignatureBlockText.cs`, `src/Application/Helpers/SignatureLayout.cs`, `src/Application/Helpers/SignatureMarkers.cs`, `src/Application/Helpers/SignedBody.cs`, `src/Application/Services/Implementation/ConversationService.cs`, `src/Application/Services/Implementation/DraftService.cs`, `src/Application/Services/Implementation/DraftSignatures.cs`, `src/Application/Services/Implementation/HtmlBodySanitizer.cs`, `src/Application/Services/Implementation/SmtpService.cs`.

## E2E log

Socle + 2 scénarios créés — E2E-SIGNATURE-002, E2E-SIGNATURE-003.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail, dtos-mss, client-mobile | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 59 s |
| angular | api-mail, dtos-mss, client-angular | ✅ verte (jouée, avec mobile) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 56 s |

- Phases : montage commun 117 s, suite mobile 92 s, suite angular 117 s, démontage 2 s
- Code joué : api-mail `b7d2d40a`, client-mobile `92bf3a7`, client-angular `627e2a01`
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune. Divergences ouvertes : aucune sur ce périmètre
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-SIGNATURE-002 | 1 | headless | Choisir « Aucune signature » envoie le message sans signature | ✅ | ✅ |
| E2E-SIGNATURE-003 | 1 | headless | Un brouillon préparé par la délégataire part avec la seule signature du titulaire | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/89 — `awaiting-human-merge`
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/478 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/179 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13199 — `awaiting-human-merge`

Ordre de merge : dtos-mss, api-mail, puis les deux clients, ensemble. Arbitrages A1 et A2 à trancher au merge.

## Timings

*(généré par `tools/timing/report.sh --task task-648 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 35 s | — | — | — | — |
| /develop | ok | 23 min 21 s | 20 (11 min 34 s) | 21 (1 h 29 min) | — | dtos-mss 2B/0T, api-mail 9B/11T, client-mobile 4B/6T, client-angular 5B/4T |
| /review-code | ok | 0.1 s | — | — | — | passage 5, relecture menée pendant la suite |
| /sonar | ok | 20 min 56 s | 4 (3 min 54 s) | 13 (12 min 45 s) | 7 (3 min 53 s) | api-mail 4B/13T |
| /mutation | skipped | 20 min 19 s | — | — | — | mutation ×2 (40 min 04 s), outillage en échec |
| /lint-angular | skipped | 0.1 s | — | — | — | client inchangé depuis le lint sans erreur |
| /lint-mobile | skipped | 0.1 s | — | — | — | client inchangé depuis le lint sans erreur |
| /e2e | ok | 4 min 47 s | — | — | — | e2e ×3 (7 min 07 s) |
| /review | ok | 1 min 16 s | 1 (5.1 s) | — | — | dtos-mss 1B/0T |
| /tech-writer | ok | 28 s | — | — | — | — |
| **Total cycle** | | **1 h 11 min** | **25 (15 min 33 s)** | **34 (1 h 42 min)** | **7 (3 min 53 s)** | |

Autres commandes mesurées : lint ×2 (59 s)

## Lint log

- Mode : affected, `--base=origin/feature/nova-mss-weda-integration --head=HEAD --projects=tag:scope:mss`
- Baseline : 0 erreur (code de sortie 0), 19 avertissements sur les 11 fichiers de la task
- Final : 0 erreur, aucune correction, code inchangé (`627e2a01`) : build et suite déjà verts sur ce code (marqueur de /develop)
- Itérations : 0 / 5

## Lint mobile log

- `npm run lint` : « All files pass linting » (0 erreur, 0 avertissement) → rien à corriger, code inchangé (`92bf3a7`)

## Merged

2027-01-02, `/merge task-648 --i-tested` (humain).

| Dépôt | PR | Squash | CI après merge |
|---|---|---|---|
| dtos-mss | #89 | `32e9bfd6` | [verte](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/53311006601) |
| api-mail | #478 | `f1b3279f` | [verte](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53311026124) (compilation seule) |
| client-mobile | #179 | `86595f1b` | [verte](https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/53311047946) |
| client-angular | 13199 | `9fe2542c` | non suivie (Azure DevOps) |

Arbitrages A1 et A2 : mergés tels quels, donc comportement livré = recommandation de la forge (garder).
Nuit e2e du 2027-01-02 : verte. Branches supprimées, distantes et locales. Aucune branche staging.
