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
