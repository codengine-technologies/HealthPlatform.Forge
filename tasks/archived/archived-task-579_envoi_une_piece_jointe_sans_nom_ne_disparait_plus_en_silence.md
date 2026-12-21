# todo-task-579.md — Envoi : une pièce jointe sans nom ne disparaît plus en silence du courrier

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: — (aucune) ; à jouer **après** task-580 (voir « Conflit avec task-580 »)
**Epic**: E009
**Priorité**: **1** — finding critique, confirmé par Codex et maintenu à la contre-vérification : le destinataire reçoit
le courrier sans le fichier, l'envoi est annoncé réussi et le brouillon qui contenait les octets est supprimé.

> **Origine.** Campagne d'audit de code `audit-2026-12-20-envoi-brouillons`, finding **CODE-045**
> (`Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md`, registre `Docs/audits/code/registre.md`).
> Choisi par l'humain le 2026-12-20, via le coordinateur pilote-forge. Dépôt audité : api-mail au SHA `e31d4d17`.
> Rapproché par l'auditeur de **CODE-023** (« pièces jointes perdues sans le dire », audit client-angular du
> 2026-10-13, corrigé par task-376).

## Ce qui est établi

Lu au SHA `e31d4d17` (`git -C Api/Mail show e31d4d17:<chemin>`).

- `src/Application/Services/Implementation/SmtpService.cs:450-456` (construction du corps MIME) :
  `mailDto.Attachments.Where(a => a?.Content != null && !string.IsNullOrEmpty(a.FileName))`. Une pièce dont les
  octets sont fournis mais dont le nom est vide ou absent est **écartée sans rien signaler**.
- En amont, rien ne la refuse :
  - `OutgoingMailService.ResolvePartsByReferenceAsync` (`OutgoingMailService.cs:166`) ne contrôle que les pièces
    **sans** octets (par référence). Une pièce qui a des octets passe (`continue`) ;
  - `MailSendRules.CheckAttachments` (`MailSendRules.cs:150`) compte ses octets dans le plafond, puis refuse seulement
    une pièce sans contenu. Le nom n'est pas contrôlé.
- Le chemin est commun à l'envoi depuis un brouillon (`POST /api/v1/mail/drafts/{id}/send`) et à l'envoi direct
  (`POST /api/v1/Mail/sendmail`), qui construisent tous deux le MIME par `SmtpService`.

### Régression, cas oublié ou nouveau chemin ? — **cas oublié** de CODE-023

- Le filtre sur le nom date du commit `9b73e84a` du 2026-03-14 (« Fix sonar and test coverage »,
  `git log -S'!string.IsNullOrEmpty(a.FileName)'`). Il est antérieur à l'audit d'octobre et à task-376. Ce n'est donc
  pas une régression.
- task-376 (archivée, CODE-023) a corrigé les pertes de pièces **côté client** : homonymes au transfert (ANG-18),
  Envoyer actif avant la fin des téléchargements (ANG-19). Côté serveur, elle a posé le principe de
  `ResolvePartsByReferenceAsync` : « une pièce qui ne peut pas être relue refuse l'envoi : elle n'est jamais écartée
  en silence ». Elle l'a appliqué aux seules pièces **par référence**. Le même invariant n'a pas été étendu aux pièces
  dont les **octets sont dans la requête**. Le filtre de `SmtpService`, plus loin sur le chemin, en écarte une
  autre famille, les pièces sans nom.
- Même invariant que CODE-023 (une pièce acceptée part, ou l'envoi est refusé), sur un chemin que task-376 n'a pas
  couvert.

## Preuve de l'auditeur (point de départ de la règle 1b)

Test HTTP de Codex, `PieceSansNom` : il transmet deux octets avec un nom vide, atteint la branche de succès, vérifie
la suppression du brouillon et trouve zéro pièce dans l'unique MIME. Le harnais complet
(`tests/mss.mail.api.tests/AuditEnvoi.cs`, premier diff du rapport, sous CODE-042) monte les vrais contrôleurs,
filtres, `GlobalExceptionHandler` et services métier. Dépôts, trace, archivage et transport SMTP y sont simulés.

```csharp
[Fact]
public async Task PieceSansNom()
{
    var b = Version(id);
    b.Attachments = [new AttachmentDto { FileName = "", Content = [1, 2] }];
    var r = await http.PostAsJsonAsync(Envoi, b, Ct);
    if (r.IsSuccessStatusCode)
    {
        Assert.Null(Lire());
        Assert.Single(Assert.Single(smtp.Messages).Attachments);
    }
    else Assert.Empty(smtp.Messages);
}
```

Sortie rouge au SHA `e31d4d17` :

```text
  Failed mss.mail.api.tests.AuditEnvoi.PieceSansNom [541 ms]
   Assert.Single() Failure: The collection was empty
```

Le test accepte les deux remèdes : la pièce figure dans le MIME, ou l'envoi est refusé sans rien transmettre. La preuve
de la règle 1b est à transposer dans `tests/mss.mail.integration.tests/UseCases/SendPathsEndToEndTests.cs`, avec le
vrai `DraftService`, Redis réel, le vrai `SmtpService`, le puits GreenMail, et le message lu à l'arrivée. Ce harnais a
déjà un voisin : `AMessageWithAnAttachmentWithoutContent_Is400ProblemJson_AndNothingLeaves`.

**Contre-vérification (agent `reviewer`)** : *maintenu*. `ResolvePartsByReferenceAsync` laisse passer toute pièce qui
a des octets, `MailSendRules` ne contrôle pas le nom, puis `SmtpService.cs:452` écarte sans rien signaler une pièce au
nom vide. Le test suit ce chemin réel jusqu'au MIME : succès, brouillon supprimé et zéro pièce. C'est une perte
silencieuse du même ordre que CODE-023.

## Objective

**Toute pièce acceptée figure dans le courrier remis.** Sinon, l'envoi est refusé avant tout départ, avec un motif
clair pour le médecin, et le brouillon reste intact. Cela vaut pour les noms vides **et** absents, en envoi depuis un
brouillon comme en envoi direct.

Le remède appartient à `/develop`, qui écrit son choix et sa raison au `## Develop log`. Deux voies sont ouvertes :
refuser la pièce avant le départ (400 typé, règle 12), ou lui donner un nom par défaut qui ne porte aucune donnée.
Dans les deux cas, **aucun filtre ne retire plus une pièce en silence** à la construction du MIME.

### Hors périmètre

- CODE-053 (signature seule en mode HTML, même méthode `SmtpService` de construction du corps) : non choisi par
  l'humain.
- Les clients : ils ne produisent pas de pièce sans nom par un geste connu (sélecteur de fichiers, transfert par
  référence qui exige le nom). Si `/develop` trouve un chemin client qui en produit, il l'écrit au `## Develop log` et
  ouvre une question.

## Definition of Done

- [ ] Build passes (0 errors) — api-mail
- [ ] Tests pass (0 failures) — api-mail
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/mail/drafts/{id}/send` avec une pièce aux octets fournis
      et au nom **vide** : soit la pièce est dans le message remis à GreenMail (lu à l'arrivée, octets identiques),
      soit la réponse est 4xx `application/problem+json`, aucun message n'est remis et le brouillon reste dans Redis
      avec sa pièce. Vu rouge sur le code d'avant (règle 1b), au départ du test `PieceSansNom` de l'audit.
- [ ] Même test d'intégration pour un nom **absent** (`null`).
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/Mail/sendmail` avec une pièce sans nom : même attendu,
      vu rouge.
- [ ] Non-régression : une pièce nommée part toujours (test existant cité au `## Develop log`).
- [ ] Tests unitaires de la règle ou de la branche ajoutée.
- [ ] Erreur, s'il y en a une, rendue par le `GlobalExceptionHandler` (règle 12), avec un `detail` fixe.
- [ ] Aucun nom de fichier dans les journaux (un nom de fichier médical peut porter l'identité du patient, consigne
      déjà posée dans `ResolvePartsByReferenceAsync`).
- [ ] `contract_impact.py check` : aucun impact non adapté. Un nouveau code d'erreur passe par le chemin générique
      d'affichage des clients.
- [ ] Prévention (règle d'or 1) : consigne dans `conventions/csharp.md`. Une pièce acceptée par les règles d'envoi
      figure dans le MIME, sinon l'envoi est refusé. Aucun `Where` ne retire une pièce en silence à la construction
      du message. Rappeler que CODE-023 / task-376 posait le même invariant pour les pièces par référence (récidive
      de l'invariant).
- [ ] Registre : la ligne CODE-045 reste `task (task-579)` jusqu'au merge.
- [ ] Aucune donnée de santé dans les tests : octets arbitraires, noms neutres.

**E2E** : pas de scénario. Aucun parcours médecin ne change, et aucun geste des clients actuels ne produit une pièce
sans nom. Le scénario E2E-DRAFT-002 (envoi d'un brouillon à pièce jointe) et le socle restent verts.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et weda2 (`cd Client/Angular/front && npm start`).
2. Avec un client HTTP authentifié (session de test), poster sur `POST /api/v1/Mail/sendmail` un message à soi-même
   portant une pièce `{"fileName":"","content":"AQI="}`.
3. Attendu : soit le courrier reçu porte la pièce (deux octets), soit la réponse est 4xx `application/problem+json`
   et rien n'arrive.
4. Même essai par un brouillon (`PUT` puis `POST …/send`) : si l'envoi est refusé, le brouillon reste visible dans
   weda2 avec sa pièce.
5. Dans weda2, envoyer normalement un courrier avec un PDF : il arrive avec sa pièce.

Aucune donnée réelle : boîte de test, octets arbitraires.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de fiabilité de l'envoi MSSanté
- **Exigences DSR honorées** : non applicable — rétablit l'intégrité du courrier envoyé (aucune pièce perdue en silence)
- **INS** : non applicable — les pièces transmises gardent leur contenu à l'identique ; aucune identité manipulée
- **Authentification PS** : PSC / e-CPS, inchangé
- **Habilitations** : inchangées (règle 14 non touchée)
- **Interop CI-SIS** : une pièce IHE_XDM ou un CDA joint suit le même invariant : il part entier ou l'envoi est
  refusé. Aucun changement de format.
- **Tracé PGSSI-S** : inchangé — un envoi refusé avant transmission ne produit pas de trace d'envoi réussi
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — api-mail
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Conflit avec task-580 — ordre conseillé

task-579 (CODE-045) et task-580 (CODE-047) modifient toutes deux
`src/Application/Services/Implementation/SmtpService.cs` : la construction du corps MIME (l. 450) pour l'une, le
`catch` de l'envoi (l. 143) pour l'autre. Les deux ajoutent aussi des tests à `SendPathsEndToEndTests.cs`, comme
task-578. Les méthodes sont distinctes, donc un conflit textuel reste peu probable. Mais deux couloirs en parallèle
fusionneraient deux passes `/simplify` sur le même fichier.

**Ordre conseillé : task-580 d'abord** (correctif court, conformité PGSSI-S), **puis task-579**, dans le même couloir
ou après la PR de task-580. Pour `/pilote`, les lancer l'une après l'autre. Chacune reste mergeable seule : ce n'est
pas une dépendance de merge.

## Branches

> **Pré-flight** — api-mail basculé : fix/hpf-task-580-refus-smtp-pas-d-adresse-refusee-dans (task-580 en done-) → develop @56088339
> forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé). Mesure de début intégrée par lane.sh claim.

- `api-mail` (pushed) : fix/hpf-task-579-envoi-une-piece-jointe-sans-nom-ne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-579-envoi-une-piece-jointe-sans-nom-ne

## Timings

*(généré par `tools/timing/report.sh --task task-579 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 14 s | — | — | — | — |
| /develop | ok | 38 min 35 s | 1 (1 min 16 s) | 3 (34 min 39 s) | — | api-mail 1B/3T |
| /review-code | ok | 2 min 18 s | — | — | — | — |
| /sonar | ok | 41 min 26 s | 1 (1 min 36 s) | 5 (37 min 07 s) | 3 (1 min 42 s) | api-mail 1B/5T |
| /lint-angular | skipped | 0.8 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 6 min 49 s | — | — | — | e2e ×4 (6 min 04 s) |
| /review | ok | 1 min 29 s | — | — | — | — |
| /tech-writer | ok | 36 s | — | — | — | — |
| **Total cycle** | | **1 h 33 min** | **2 (2 min 53 s)** | **8 (1 h 11 min)** | **3 (1 min 42 s)** | |

Autres commandes mesurées : restore ×1 (7.1 s)

## Develop log

- api-mail seul, `14e100a8`. Aucun changement DTO, SDK, interop ou client. frontend-design : sans objet.
- Nom de secours `piece-jointe.bin` si nul, vide ou blanc. Le contenu a déjà été validé par MailSendRules. Le livrer conserve les octets sans inventer de type, divulguer de donnée ou imposer de ressaisie. Le type et les noms fournis restent inchangés. Aucun chemin client identifié produisant ces pièces par un geste habituel.
- Serena : indisponible (MCP absent), repli git grep. Chemin commun via OutgoingMailService, SmtpService et BuildMessageBodyAsync. Les filtres MVC du serveur d’envoi suivent Program.cs comme dans la PR #426, afin de ne pas substituer un 400 automatique à la liaison réelle.
- Rouge sur 56088339, puis vert dans la suite complète. `SendMailAsync_UnnamedAttachment_KeepsBothPartsWithANeutralFallback` échouait trois fois (null, vide, blanc), première pièce absente ou sans nom utile. Une pièce nommée côtoie la pièce sans nom.
- Règle 1b, `SendPathsEndToEndTests.AnUnnamedAttachment_ArrivesIntact` : cinq échecs sur `Assert.Single(delivered.Attachments)` (collection vide après HTTP 200). POST drafts/{id}/send après sauvegarde Redis (vide et null), sendmail (vide), pending-emails/{id}/send (vide) et cancel-and-replace (vide). Vraie pile HTTP, PostgreSQL, Redis, SMTP et lecture du nom et des octets décodés dans GreenMail.
- Non-régression nommée : `ADraftWithAPdf_SentAfterItWasSaved_ArrivesWithItsAttachmentAndReadReceipt_AndIsArchived`. Refus sans contenu : `AMessageWithAnAttachmentWithoutContent_Is400ProblemJson_AndNothingLeaves`.
- Build 0 erreur, 0 avertissement. 9 340 réussites, 19 ignorés, 0 échec. Marqueur vert api-mail. Passe qualité §Q effectuée sur le diff (outil natif /simplify absent dans Codex), réutilisation de SendThroughAsync, contrôles mécaniques sans résultat, aucune simplification supplémentaire.
- DoD : 13/13 critères exécutables satisfaits, CODE-045 reste au statut task, prévention dans conventions/csharp.md. Recette manuelle au HAG. Suite : /review task-579 --code.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mail approved at `14e100a85ff6c0bde0b53719bb2ad17a2e0dec4d`. Relecteur indépendant `reviewer` (Claude CLI, agent projet). Serena : indisponible (initialisation refusée), repli Grep/Read et git grep.
- ✅ SmtpService.cs, validation du contenu avant construction MIME, ni nouvelle erreur ni journal ni accès à la base. ✅ SmtpServiceCoverageTests.cs et SendPathsEndToEndTests.cs, tests unitaires et vraie remise, filtres MVC alignés. Aucun parcours client modifié. Aucun bloquant ni arbitrage.
- ⚠️ Suggestions sans blocage. SmtpService.cs:455, l’extension générique peut imposer un choix manuel de logiciel et plusieurs pièces sans nom sont homonymes. Examiner un suffixe distinct et une extension adaptée si le besoin se présente. SendPathsEndToEndTests.cs:862, isoler la source du remplacement si la lecture par référence dépend un jour du statut annulé.

| Règle 1b | AnUnnamedAttachment_ArrivesIntact | Rouge sur 56088339 |
|---|---|---|
| drafts/{id}/send | draft, vide et null | 2 collections vides après 200 |
| sendmail | sendmail | collection vide après 200 |
| pending-emails/{id}/send | confirmed | collection vide après 200 |
| cancel-and-replace | replacement | collection vide après 200 |

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact


### Passage 2 (validation finale) — APPROVED

- Relecteur indépendant reviewer. Diff depuis 14e100a8 vide, aucun nouveau bloquant. Serena indisponible, repli git grep.
- Build + tests : vert de /sonar réutilisé (14e100a8). 13 critères de DoD vérifiés, preuves rouges du premier passage confirmées, aucune adaptation de contrat. Socle et contrôle complémentaire E2E-DRAFT-002 v1 verts des deux côtés. Recette manuelle au HAG.
- Amélioration continue — règle piece-acceptee-remise dans conventions/csharp.md et huit cas de test sur la perte silencieuse.
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

## Sonar log

- Phase 1 verte (14e100a8). Aucun problème nouveau ou point sensible à revoir. Aucune correction, aucun test ajouté.
- Phase 2 facultative, 0/5 itération. 24 problèmes historiques hors périmètre, aucun corrigé.
- Release, 25 avertissements hors diff, 0 erreur. 9 336 réussites, 23 ignorés dont quatre tests PgBouncer passés en Debug, 0 échec. Les cinq rapports OpenCover ont été produits malgré l’avertissement VSTest sur le répertoire temporaire absent. Marqueur vert renouvelé.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,8 % | 100 % | +3,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |


## Lint log
- skipped — no angular change


## Lint mobile log
- skipped — no mobile change


## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail | ✅ jouée | 1 vert | 161,530 s |
| angular | api-mail | ✅ jouée | 2 verts | 158,858 s |
| mobile | complément brouillon | ✅ jouée | 2 verts | 200,661 s |
| angular | complément brouillon | ✅ jouée | 3 verts | 198,104 s |

- Socle, montage partagé 96,246 s, suites mobile et Angular 42,709 et 59,905 s, parité 0,668 et 0,684 s, démontage 2,142 s.
- Complément demandé dans la fiche via lane_cache.play_both, socle et E2E-DRAFT-002 v1 existant, porte verte sur les deux clients. Montage partagé 98,118 s, suites 86,917 et 99,136 s, parité 0,559 et 0,691 s, démontage 1,991 s.
- Catalogue Api/Mail/e2e/scenarios.yml inchangé à 14e100a8. Aucun écran modifié, aucun flaky, aucune quarantaine ni divergence sur le périmètre joué. Quatre rapports exécutés sous /tmp/forge-e2e/task-579 et draft/. Démontages complets, ports libres, aucun conteneur résiduel.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/429 — mergée.


## Merged

- **Date** : 2026-12-21, `/merge task-579 --i-tested` (validation humaine attestée). Comportement retenu par l'humain : nom de secours `piece-jointe.bin`, pièce livrée.
- **api-mail** : PR #429 squash-mergée sur `develop` → `a6e3e82c`. Label `awaiting-human-merge` retiré, branche distante supprimée (pas de branche locale sur le poste).
- **Garde-fous** : nuit e2e du 2026-12-21 verte ; CI de la PR verte ; `mergeStateStatus=CLEAN` ; aucune revue en attente. Fusion simulée avec `develop` après task-578 (même fichier `SendPathsEndToEndTests.cs`) : sans conflit ni doublon.
- **CI `develop`** : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50830015902 — build vert, publish en cours au moment de l'archivage.
- **Staging** : aucune branche staging sur api-mail.
