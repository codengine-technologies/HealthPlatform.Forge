# todo-task-580.md — Refus SMTP : l'adresse refusée n'entre jamais dans les journaux techniques

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: — (aucune) ; à jouer **avant** task-579 (voir « Conflit avec task-579 »)
**Epic**: E009
**Priorité**: **1** — finding critique, confirmé par Codex et maintenu à la contre-vérification. Une adresse de
messagerie patient porte l'INS (`{INS}@patient.mssante.fr`). Quand le serveur la répète dans son refus, elle part dans
Seq et dans l'export OTLP, contre CLAUDE.md règle 5 (garde-fous métier) et la consigne
`gabarit-de-journal-sans-adresse`.

> **Origine.** Campagne d'audit de code `audit-2026-12-20-envoi-brouillons`, finding **CODE-047**
> (`Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md`, registre `Docs/audits/code/registre.md`).
> Choisi par l'humain le 2026-12-20, via le coordinateur pilote-forge. Dépôt audité : api-mail au SHA `e31d4d17`.
> Rapproché par l'auditeur de **CODE-005** (« données de santé dans les journaux techniques », audit E025, corrigé
> par task-471 et task-541).

## Ce qui est établi

Lu au SHA `e31d4d17` (`git -C Api/Mail show e31d4d17:<chemin>`).

- `src/Application/Services/Implementation/SmtpService.cs:143-144`, dans le `catch` de la transmission :
  `logger.LogError(ex, "[SendMailAsync] Failed to send email")`. L'exception entière part au journal. Pour un refus de
  destinataire, c'est une `SmtpCommandException` de MailKit dont le **message reprend la réponse du serveur**, et
  cette réponse cite l'adresse refusée.
- `SmtpService.cs:178`, même `catch`, commentaire de task-474 : « la réponse du serveur cite l'adresse refusée
  (journal seulement) ». La réponse HTTP est bien masquée (502 `MAIL_SEND_REFUSED`, `detail` fixe), **pas le journal**.
- Aucun filtre ne masque le contenu des exceptions avant Seq et OTLP (`ConfigureLogging`, relevé à la
  contre-vérification).
- Le test de confidentialité existant, `SendPathsEndToEndTests.ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs`
  (task-471), capture les journaux d'un envoi **réussi** seulement.
- D'autres journaux du chemin d'envoi reçoivent aussi une exception SMTP entière : `MdnService.cs:98` (échec d'envoi
  d'un accusé de lecture) et `DraftService.cs:361` (serveur indisponible pendant l'envoi d'un brouillon). L'audit ne
  les a pas testés. Leur exception peut porter la réponse du serveur.

### Régression, cas oublié ou nouveau chemin ? — **cas oublié** de CODE-005, puis **récidive de lecture**

- **task-471** (CODE-005) citait déjà `SmtpService.cs:144` : la ligne journalisait alors les destinataires par un
  gabarit `{To}`. Elle a retiré le gabarit et posé la consigne `gabarit-de-journal-sans-adresse`
  (`conventions/csharp.md`), qui dit : « un message d'exception qui remonte jusqu'au journal suit la même règle ».
  Ses gardes contrôlent les gabarits (`NoProductionSourceLogsAMailAddressInClear`) et les messages d'exception
  **construits par notre code** (`NoExceptionMessageCarriesASessionOrLockKeyInClear`). Ils ne voient pas une
  exception **tierce** (MailKit) passée en premier argument du journal, et son test d'intégration ne mesure que le
  succès. Le cas du refus a donc été oublié.
- **task-474** (mergée le 2026-12-20, commit `f65d8ad3`) a ensuite écrit dans le même `catch` que l'adresse refusée
  reste « journal seulement ». La consigne existait déjà : c'est du code frais qui la contredit. Selon la règle d'or 3,
  le signal porte sur la **lecture**, pas seulement sur la ligne. La prévention doit donc être un **garde** exécutable,
  et pas une consigne de plus.
- Ce n'est pas une régression de task-471 : la ligne passait déjà `ex` au journal avant elle.

## Preuve de l'auditeur (point de départ de la règle 1b)

Test HTTP de Codex, `RefusJournalise` : il simule un refus de destinataire dont le texte porte le seul marqueur fictif
`patient-test`. Le 502 ne le contient pas, l'exception reçue par le journal le contient. La preuve s'arrête à l'appel
du journal, sans collecteur externe. Le harnais complet (`tests/mss.mail.api.tests/AuditEnvoi.cs`, premier diff du
rapport, sous CODE-042) monte les vrais contrôleurs, filtres, `GlobalExceptionHandler` et services métier. Le
transport SMTP y est simulé, et le journal de `SmtpService` est un substitut.

```csharp
[Fact]
public async Task RefusJournalise()
{
    smtp.Reponse = () => Task.FromException<string>(new SmtpCommandException(
        SmtpErrorCode.RecipientNotAccepted, SmtpStatusCode.MailboxUnavailable, "refus patient-test"));
    var r = await http.PostAsync(Envoi, null, Ct);
    Assert.Equal(502, (int)r.StatusCode);
    Assert.DoesNotContain("patient-test", await r.Content.ReadAsStringAsync(Ct));
    var journal = serveur.Services.GetRequiredService<ILogger<SmtpService>>();
    var erreurs = journal.ReceivedCalls().SelectMany(c => c.GetArguments()).OfType<Exception>();
    Assert.DoesNotContain("patient-test", string.Join(" ", erreurs.Select(e => e.Message)));
}
```

Sortie rouge au SHA `e31d4d17` :

```text
  Failed mss.mail.api.tests.AuditEnvoi.RefusJournalise [600 ms]
   Assert.DoesNotContain() Failure: Sub-string found
String: "refus patient-test"
Found:  "patient-test"
```

La preuve de la règle 1b est à transposer dans le harnais qui capture **toutes les lignes de journal** d'un vrai envoi :
`SendPathsEndToEndTests` (vrai `SmtpService`, GreenMail, capture introduite par task-471). Le refus du destinataire
peut y être provoqué par le serveur de test ou par un transport qui refuse. `/develop` choisit, et dit au
`## Develop log` quelle couche est simulée (règle 1b : jamais celle qu'il modifie). Le marqueur reste fictif : une
adresse `@patient.mssante.fr` construite sur un identifiant manifestement faux, comme dans le test de task-471.

**Contre-vérification (agent `reviewer`)** : *maintenu*. `logger.LogError(ex, …)` transmet la `SmtpCommandException`,
dont le message reprend la réponse du serveur, vers Seq et OTLP sans filtre de masquage des exceptions
(`ConfigureLogging`). Le commentaire de la ligne 178 admet que l'adresse refusée reste dans le journal. Une adresse de
messagerie patient porte l'identifiant national de santé, ce qui contredit la règle 5 visée par
`ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs`.

## Objective

Un refus SMTP n'écrit **jamais** l'adresse refusée, ni la réponse brute du serveur, dans les journaux techniques
(Seq, OTLP, console). Le journal garde ce qui sert à l'exploitation sans donnée personnelle : le stade de l'échec, le
code SMTP, le type d'erreur, le nombre et les domaines des destinataires (consigne existante), et le `traceId`.

Le remède appartient à `/develop` : point de masquage local ou transversal (enrichisseur, filtre de destructuration
des exceptions). Le choix et sa raison vont au `## Develop log`.

**Périmètre** : le `catch` de `SmtpService.SendMailAsync` (le site de l'audit), plus les autres journaux du chemin
d'envoi qui reçoivent une exception SMTP entière : `MdnService.cs:98` et `DraftService.cs:361` au SHA audité. Chacun
est soit corrigé, soit écarté au `## Develop log` avec la preuve que son exception ne peut pas porter la réponse du
serveur.

### Hors périmètre

- **La trace métier d'audit** (`TraceWithoutRequalifying` dans le même `catch` : `ToAddresses`, `ErrorMessage`,
  `ServerResponse`, `ErrorDetails`). C'est le journal d'imputabilité PGSSI-S (règle 14, `HealthDataAccess`, 3 653
  jours), distinct des journaux techniques, et il porte les destinataires par construction. L'audit ne l'a pas
  signalé. Si `/develop` constate que `ErrorDetails` (pile d'appels) est **rendu par l'API** du journal d'audit, il
  ouvre une question au lieu d'élargir la task.
- CODE-053, CODE-054, CODE-056 (même campagne) : non choisis par l'humain.

## Definition of Done

- [ ] Build passes (0 errors) — api-mail
- [ ] Tests pass (0 failures) — api-mail
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/mail/drafts/{id}/send`, refus du destinataire par le
      serveur : réponse 502 `application/problem+json` à `detail` fixe, **et** aucune ligne de journal capturée (gabarit
      rendu, message **et** exception, pile comprise) ne contient l'adresse refusée ni son identifiant fictif. Vu rouge
      sur le code d'avant (règle 1b), au départ du test `RefusJournalise` de l'audit.
- [ ] Même test d'intégration pour `POST /api/v1/Mail/sendmail` (envoi direct), vu rouge.
- [ ] Les journaux de `MdnService.cs:98` et `DraftService.cs:361` : corrigés et couverts par un test (unitaire au
      minimum, d'intégration si le chemin est atteignable par un endpoint, règle 1b), ou écartés avec preuve au
      `## Develop log`.
- [ ] Le journal d'un refus garde le stade, le code SMTP et le type d'erreur (test qui l'affirme : le masquage ne doit
      pas rendre l'incident illisible pour l'exploitation).
- [ ] Le commentaire de `SmtpService.cs:178` (« journal seulement ») est corrigé pour dire ce qui part réellement au
      journal.
- [ ] Prévention (règle d'or 1 et 3) :
  - [ ] `conventions/csharp.md`, entrée `gabarit-de-journal-sans-adresse` : compteur d'occurrences +1 (récidive :
        task-474 a écrit du code contraire à la consigne), et consigne explicite. Une exception **tierce** qui peut
        porter la réponse d'un serveur (SMTP, IMAP, HTTP) ne part jamais entière au journal.
  - [ ] Un **garde exécutable** qui aurait vu ce cas : par exemple un test d'architecture ou une capture de journaux
        sur les chemins d'échec. `/develop` choisit la forme et la prouve rouge sur le code d'avant.
  - [ ] Le test de confidentialité de task-471 couvre désormais un échec, pas seulement le succès.
- [ ] Registre : la ligne CODE-047 reste `task (task-580)` jusqu'au merge.
- [ ] Aucune donnée de santé, ni réelle ni réaliste, dans les tests : marqueur fictif seulement.

**E2E** : pas de scénario. Aucun parcours médecin ne change : la réponse vue par le médecin (502, `detail` fixe) reste
la même. Le socle reste vert.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et Seq (montage habituel du poste).
2. Dans weda2, envoyer un courrier à une adresse que le serveur de messagerie de test refuse (adresse inexistante
   sur le domaine de test, identifiant fictif).
3. Attendu dans weda2 : le refus est affiché comme avant (502, message fixe).
4. Attendu dans Seq : la ligne d'erreur de l'envoi porte le stade, le code SMTP et le type d'erreur, **sans**
   l'adresse refusée ni la réponse du serveur (chercher l'identifiant fictif dans Seq : zéro résultat).
5. Refaire l'essai par un brouillon, puis par un accusé de lecture vers une adresse refusée : même attendu.

Aucune donnée réelle : boîte de test, adresses fictives.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de conformité des journaux d'exploitation
- **Exigences DSR honorées** : non applicable en tant qu'exigence DSR ; exigences PGSSI-S de journalisation et de
  confidentialité (minimisation des données dans les journaux techniques)
- **INS** : jamais dans les journaux techniques. C'est l'objet de la task : une adresse `@patient.mssante.fr` porte
  l'INS et ne doit plus y entrer, même par la réponse d'un serveur
- **Authentification PS** : PSC / e-CPS, inchangé
- **Habilitations** : inchangées (règle 14 non touchée)
- **Interop CI-SIS** : non applicable — aucun échange de document modifié
- **Tracé PGSSI-S** : la trace métier d'imputabilité (`HealthDataAccess`, 3 653 jours, auteur réel) est **inchangée** ;
  les journaux techniques (Seq, OTLP) ne portent plus que stade, code SMTP, type d'erreur, nombre et domaines des
  destinataires, boîte pseudonymisée (`MailboxPseudonym`) et `traceId`
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — api-mail et ses journaux (Seq, collecteur OTLP)
- **AIPD / impact RGPD** : inchangé sur le fond. C'est la mesure de minimisation déjà déclarée par task-471 (retrait de
  l'INS des journaux d'exploitation), étendue au chemin d'échec. Les journaux déjà collectés qui contiendraient des
  adresses refusées relèvent de l'exploitation (purge selon la rétention de Seq) : à signaler à l'humain au HAG, hors
  code

## Conflit avec task-579 — ordre conseillé

task-580 (CODE-047) et task-579 (CODE-045) modifient toutes deux
`src/Application/Services/Implementation/SmtpService.cs` : le `catch` de l'envoi (l. 143) pour l'une, la construction
du corps MIME (l. 450) pour l'autre. Les deux ajoutent des tests à `SendPathsEndToEndTests.cs`, comme task-578. Les
méthodes sont distinctes, mais deux couloirs en parallèle fusionneraient deux passes `/simplify` sur le même fichier.

**Ordre conseillé : task-580 d'abord** (correctif court, conformité PGSSI-S), **puis task-579**. Pour `/pilote`, les
lancer l'une après l'autre. Chacune reste mergeable seule.

## Branches

> client-angular  basculé : feat/hpf-task-570-composants-de-la-charte-lot-3-detail-du (task-570 en done-) → feature/nova-mss-weda-integration @c77cbb36

- `api-mail` (pushed) : fix/hpf-task-580-refus-smtp-pas-d-adresse-refusee-dans — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-580-refus-smtp-pas-d-adresse-refusee-dans

## Timings

*(généré par `tools/timing/report.sh --task task-580 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 47 s | 1 (51 s) | — | — | api-mail 1B/0T |
| /develop | ok | 13 min 21 s | 3 (2 min 04 s) | 5 (51 min 05 s) | — | api-mail 3B/5T, synchronisation 1 |
| /review-code | ok | 2 min 14 s | — | — | — | revue de la synchronisation 1 |
| /sonar | skipped | 7.5 s | 1 (1 min 37 s) | 5 (38 min 20 s) | 3 (1 min 54 s) | api-mail 1B/5T, synchronisation, analyse non rejouée |
| /lint-angular | skipped | 0.9 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.8 s | — | — | — | client-mobile non touché |
| /e2e | ok | 2 min 15 s | — | — | — | e2e ×4 (3 min 47 s), synchronisation 1, socle |
| /review | ok | 49 s | — | — | — | après synchronisation 1 |
| /tech-writer | ok | 19 s | — | — | — | E009 inchangé : entrée v1.123 déjà écrite, synchronisation sans effet produit |
| **Total cycle** | | **20 min 57 s** | **5 (4 min 33 s)** | **10 (1 h 29 min)** | **3 (1 min 54 s)** | |

Autres commandes mesurées : restore ×1 (8.3 s)

## Develop log

- api-mail, c37d33ec. Aucun changement de DTO, SDK, interop ou de parcours médecin.
- Serena : indisponible (MCP absent), repli git grep. frontend-design : sans objet.
- Masquage local à la transmission, avant tous les puits. SmtpFailureLog ne reçoit pour sortie que les diagnostics structurés, le nombre et les domaines des destinataires, le pseudonyme de boîte et la trace courante. Aucun filtre de texte dépendant du fournisseur. Les refus avant et après DATA remontent sans exception interne brute. Le résultat MDN reste fixe parce que deux autres producteurs le journalisent. DraftService journalise le type, sans exception.
- Audit métier inchangé. PostgresAuditReader.Map ne projette pas ErrorDetails. Le registre conserve CODE-047 au statut task jusqu’au merge. Au HAG, vérifier la rétention des anciens journaux dans Seq avec l’exploitation.
- Règle 1b, TestServer et services réels, PostgreSQL, Redis et Dovecot de UseCases. Seul le transport de remise est remplacé par RefusingSmtpClient dans la session, ou fourni par la fabrique substituée pour le MDN. Capture des deux hôtes, rendu, propriétés et exception complète. Pas de collecteur externe dans cette preuve.
- Rouge avant correction sur 56088339, puis vert. RefusedRecipient_Is502WithoutTheServerReplyInAnyLog (direct, brouillon, confirmation et annule-et-remplace) valide le 502, le code et le détail fixe puis échoue sur le marqueur fictif. RefusedReceipt_DoesNotLogTheServerReply (accusé, 500 existant) et UnavailableDraftTransport_DoesNotLogTheNestedSmtpReply (brouillon, 503) échouent sur la même assertion. Quatre échecs unitaires attendus dans les tests des trois services, puis 5/5 verts sur le filtre.
- Mutation isolant les relais, journal primaire déjà corrigé. Restaurer les exceptions internes SMTP rend rouges l’envoi direct, la confirmation, le remplacement et RefusalAfterData_IsUncertainWithoutTheServerReplyInAnyLog (503). Le brouillon refusé reconstruit sa propre exception et reste vert dans cette mutation. Restaurer le message MDN et l’exception de l’indisponibilité du brouillon rend rouges les deux autres tests. Fichiers restaurés et comparés, recompilation, suite complète verte.
- Build 0 erreur, 0 avertissement. 9 339 tests réussis, 19 ignorés, 0 échec. Contrôles de la DoD exécutables satisfaits, vérification Seq en recette humaine.
- Passe qualité §Q sur les 12 fichiers, réutilisation de RecipientDomains et MailboxPseudonym, diagnostics mutualisés, contrôles mécaniques sans résultat. Pas de simplification supplémentaire (lecture directe, commande native Claude absente).
- Prévention dans conventions/csharp.md et garde HTTP des refus. Marqueur vert api-mail posé. Étape suivante /review task-580 --code.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Synchronisation 1

- **api-mail** — sur le poste, à la demande de l'humain (2026-12-21), après les merges de task-578 et task-579.
  - tête avant fusion : `c37d33eccc8d3276fd811397e3d44efdd770f6ce`
  - base avant fusion : `5608833977212b187b49df2ead74129d5a4a725e`
  - fusion : `b5f08aa55b8e6e7924413200fd5844a3368a3278` (`git merge --no-ff origin/develop`, arrivés : `a56cb7ef` task-578, `a6e3e82c` task-579)
  - conflit : `tests/mss.mail.integration.tests/UseCases/SendPathsEndToEndTests.cs`, méthode `SendThroughAsync`. Gardé des deux côtés : le paramètre `to` de task-580 (cas `draft`, `replace`) et le cas `replacement` de task-579 (pièces jointes en annule-et-remplace).
  - retouches pour compiler (point 4) : la variable `original` du cas `replacement` renommée `seeded` (elle doublait celle du cas `replace` dans le même `switch`) ; son destinataire passe par `to` (défaut `Address`, comportement inchangé pour task-579).
  - fusion automatique sans retouche : `SmtpService.cs`, `SmtpServiceCoverageTests.cs`.
  - build : 0 erreur, 0 avertissement (26 s). Suite complète : 9 356 réussis, 17 ignorés, 0 échec, aucun FATAL (intégration 11 min 12 s). Vert marqué sur `b5f08aa5`. Poussé.
  - Serena : non utilisé (résolution limitée à une méthode de test).

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mail approved at c37d33eccc8d3276fd811397e3d44efdd770f6ce. 12 fichiers, aucun bloquant.
- Relecteur : reviewer indisponible (quota hebdomadaire Claude, tentative arrêtée), repli indépendant généraliste Codex. Serena : indisponible (MCP absent), repli git grep.
- Règle 1b. RefusedRecipient_Is502WithoutTheServerReplyInAnyLog sur les quatre routes, RefusedReceipt_DoesNotLogTheServerReply et UnavailableDraftTransport_DoesNotLogTheNestedSmtpReply rouges sur 56088339. RefusalAfterData_IsUncertainWithoutTheServerReplyInAnyLog rouge par mutation. Les deux hôtes capturent les exceptions internes. Journal métier préservé. Aucun parcours modifié.
- Suggestion non bloquante : exiger une valeur non vide de TraceId dans RefusingSmtpClient.AssertSafeLog, qui vérifie la présence de la clé. Vérifier la corrélation et la rétention dans Seq à la recette.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Validation finale — APPROVED

- api-mail approved at c37d33eccc8d3276fd811397e3d44efdd770f6ce. Diff vide depuis la revue indépendante, branche à jour avec origin/develop. 12 fichiers, une suggestion, aucun bloquant.
- Build + tests : vert de /sonar réutilisé (c37d33ec). 9 339 réussites, 19 ignorés, 0 échec. DoD vérifiée, preuves rouges des refus et des relais confirmées ci-dessus. Socle et parité verts sur les deux clients.
- Recette humaine à faire sur Seq, y compris la corrélation des événements et la politique de rétention des anciennes traces.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Passage 2 (synchronisation avec develop, constatée avant la recette du 2026-12-21) — CHANGES REQUESTED

La PR #425 est `CONFLICTING` depuis les merges de task-578 et task-579 sur `develop`.

- **Dépôt** : api-mail.
- **Fichier en conflit** : `tests/mss.mail.integration.tests/UseCases/SendPathsEndToEndTests.cs` (des tests ajoutés des
  deux côtés). `SmtpService.cs` et `SmtpServiceCoverageTests.cs` se fusionnent seuls.
- **Commits arrivés** : `a56cb7ef` (task-578, #426), `a6e3e82c` (task-579, #429).
- **À garder** : les tests de refus de task-580 (journaux sans adresse ni réponse du serveur) et ceux de task-578
  (contenu illisible refusé) et de task-579 (pièce sans nom livrée), ainsi que la configuration MVC du serveur de test.

#### À corriger par la reprise

- S1 — synchroniser `fix/hpf-task-580-…` avec `origin/develop` (`/develop task-580 --synchro`), en gardant les deux côtés.

#### Arbitrage humain

Aucun nouveau.

### Passage 3 (revue de la synchronisation) — APPROVED

- **api-mail** — approved at `b5f08aa55b8e6e7924413200fd5844a3368a3278` (fusion de la Synchronisation 1).
- Résolution relue par `git show --remerge-diff b5f08aa5` et diffs contre les deux parents (`c37d33ec`, `a6e3e82c`). Relecteur : agent `reviewer`.
  - `SendPathsEndToEndTests.SendThroughAsync` : `to` de task-580 gardé sur tous les cas ; cas `replacement` de task-579 intact (vise `AttachmentSubject`), cas `replace` intact (vise `ThreadReplySubject`). Retouches neutres : `original` → `seeded` (portée du `switch`), `Address` → `to` (défaut identique).
  - Fusions automatiques : `SmtpService.cs` (catch de task-580 et `BuildMessageBodyAsync` de task-579 disjoints ; le corps MIME est construit hors du `try` de transmission, `SmtpFailureLog` ne lit que destinataires et domaines), `SmtpServiceCoverageTests.cs` (les deux côtés présents).
  - Aucun test supprimé ni affaibli ; tests de refus de task-580, `DraftSendBody_*` de task-578 et `AnUnnamedAttachment_ArrivesIntact` de task-579 intacts.
- Suggestion non bloquante : le filtre `AddFilter("Microsoft.AspNetCore", LogLevel.Warning)` du serveur de test (apporté par task-578) réduit ce que capture `AllLogCapture` pour toute la classe. Sans effet sur la preuve de task-580 (le `GlobalExceptionHandler` journalise hors de cette catégorie, au seuil de production) ; à savoir pour un futur test d'absence dans un journal ASP.NET Core de bas niveau.
- S1 (synchroniser) : corrigé.
- 4c `contract_impact.py check` (sortie 0) :
  - api-mcp        : aucun impact
  - client-mobile  : aucun impact (avertissement de lecture tolérante inchangé)
  - client-angular : aucun impact (avertissement de lecture tolérante inchangé)
- Serena : utilisé (4 recherches, par le relecteur).

#### À corriger par la reprise

Aucun.

#### Arbitrage humain

Aucun nouveau.

### Validation finale après la synchronisation 1 — APPROVED

- api-mail : HEAD `b5f08aa5` = approved at du passage 3. Diff vide depuis l'approbation : aucun code à relire. Branche à jour avec `origin/develop`, PR #425 `MERGEABLE` / `CLEAN`.
- Build + tests : vert de /develop réutilisé (`b5f08aa5`, synchronisation 1) : 9 356 réussis, 17 ignorés, 0 échec.
- DoD revérifiée sur le code fusionné : tests de refus présents (`RefusedRecipient_Is502WithoutTheServerReplyInAnyLog`, `RefusalAfterData_IsUncertainWithoutTheServerReplyInAnyLog`, `UnavailableDraftTransport_DoesNotLogTheNestedSmtpReply`, `RefusedReceipt_DoesNotLogTheServerReply`), commentaire « journal seulement » retiré, `conventions/csharp.md` à 4 occurrences, registre CODE-047 en `task (task-580)`.
- Règle 1b : correspondances inchangées depuis le passage 1 ; le passage 3 confirme les tests intacts après fusion.
- E2E : vert après la synchronisation (socle, deux clients, parité verte).
- 4c : aucun impact (passage 3).
- Sonar : non rejoué (synchronisation) ; KPIs d'origine dans le corps de la PR.
- Corps de la PR #425 mis à jour : mention de la synchronisation en tête, rejeu e2e.

## Sonar log

- Phase 1 (new code) ✓ Quality Gate OK, new_coverage = 96,8 % sur 13 476 lignes nouvelles de la période du projet (757 en référence). Aucun problème ni hotspot nouveau.
- Phase 1 — 0 correction, 0 test ajouté pendant le scan.
- Phase 2 (legacy) — 0/5 itération, 0 correction, 24 problèmes historiques hors périmètre.
- Build Release réussi (25 avertissements hors diff), 9 339 tests réussis, 19 ignorés, 0 échec. Marqueur vert renouvelé.
- API hotspots interrogée avec project, le paramètre projectKey renvoyait HTTP 400.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 100 % | 96,8 % | −3,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,2 % | −0,1 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

### Synchronisation 1

- Analyse non rejouée : la fusion `b5f08aa5` est le seul code api-mail nouveau depuis `c37d33ec` (`git rev-list --no-merges HEAD ^c37d33ec ^origin/develop` → 0). Les deux côtés ont été analysés dans leur propre task, et la résolution est relue par `/review --code` (passage 3). Le tableau de KPIs ci-dessus reste celui de l'analyse d'origine.

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

### Synchronisation 1 — rejeu après la fusion `b5f08aa5` (2026-12-21, poste)

Socle + 0 scénarios créés + 0 apportés par la synchronisation (`--since-base 56088339` : task-578 et task-579 n'ont pas touché le catalogue).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail changé (fusion) | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 73 s |
| angular | api-mail changé (fusion) | ✅ verte (jouée, montage partagé) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 63 s |

- Phases : mobile — montage 38 s, suite 31 s, parité 0,2 s, démontage 2,8 s ; angular — suite 22 s, parité 0,3 s (montage et démontage partagés).
- Têtes jouées : api-mail `b5f08aa5`, client-mobile `cf4ec4d8` (develop), client-angular `bf95153e` (feature/nova-mss-weda-integration).
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (après fusion).
- Quarantaines : aucune. Divergences ouvertes : aucune. Parcours touchés sans spec e2e modifié : aucun.
- Démontage : complet (ports libres, aucun conteneur e2e résiduel).

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Passage d'origine (avant la synchronisation)

Hors socle, la quarantaine Angular E2E-COMPOSE-002 a 73 jours. La task-350 est archivée, le retrait relève de l’humain.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail modifié | ✅ jouée avec Angular | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 152,8 s |
| angular | api-mail modifié | ✅ jouée avec mobile | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 150,6 s |

- Mobile cf4ec4d8, montage 88,4 s, suite 37,5 s, parité 0,8 s, attente Angular 24,1 s, démontage commun 1,7 s.
- Angular 40d21121 après avance rapide sur sa branche d’intégration, attente du backend 90,1 s, suite 60 s, parité 0,4 s.
- Commande commune 153,3 s pour une médiane des dix précédentes de 147,4 s.
- Catalogue Api/Mail/e2e/scenarios.yml à c37d33ec. Aucun écran modifié ni scénario ajouté ou monté de version.
- Aucune divergence sur le socle. Hors socle, divergences mobiles E2E-SEARCH-001/004/005/006/007/009 pour task-450 et E2E-SEARCH-008/010/012 pour task-451, fiches absentes.
- Démontage complet, ports libres et aucun conteneur E2E résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/425 — `awaiting-human-merge` → `develop`
