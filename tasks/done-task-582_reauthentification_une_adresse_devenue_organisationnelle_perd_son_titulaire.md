# todo-task-582.md — Réauthentification : une adresse devenue organisationnelle perd son titulaire

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: — (aucune) ; indépendante de task-578, task-579, task-580 et task-583 (voir « Conflits avec les tasks
ouvertes »)
**Epic**: E020
**Priorité**: **1** — finding critique, confirmé par Codex et maintenu à la contre-vérification. Une adresse que
l'Annuaire Santé publie désormais comme organisationnelle garde un titulaire. Ce rôle ouvre l'accès à la base de la
boîte **sans verdict récent de l'opérateur**, hors ligne compris, contre CLAUDE.md règle 14.

> **Origine.** Campagne d'audit de code `audit-2026-12-20-boite-partagee`, finding **CODE-057**
> (`Docs/audits/code/audit-2026-12-20-boite-partagee/rapport.md`, registre `Docs/audits/code/registre.md`).
> Choisi par l'humain le 2026-12-20, via le coordinateur pilote-forge. Dépôt audité : api-mail au SHA `e31d4d17`.
> Déjà connu : non (nouveau).

## Règle visée — CLAUDE.md règle 14

« **Le rôle se décide au rattachement, par l'Annuaire Santé.** […] Une BAL personnelle en fait le **titulaire** ; une
BAL organisationnelle de son activité en fait un **membre**. Une adresse organisationnelle n'a pas de titulaire. […]
Le rôle est **requalifié à chaque ré-authentification**. »

« **L'opérateur ouvre l'accès.** […] Seule exception, le hors-ligne du titulaire : sur son adresse personnelle, le
titulaire garde la lecture hors ligne. »

`/review` refuse la PR dans quatre cas, dont celui-ci : « un rôle de titulaire ouvert autrement que par la liste de
l'Annuaire Santé ». Une adresse organisationnelle qui garde un titulaire en est un.

## Ce qui est établi

Lu au SHA `e31d4d17` (`git -C Api/Mail show e31d4d17:<chemin>`).

- `src/Application/Services/Mailboxes/MailboxManagementService.cs:459-463`, dans `RequalifyOnReauthenticationAsync`
  (appelée par `ReauthenticateAsync` après une sonde IMAP réussie, l. 413-415) :

  ```csharp
  if (tenant.Role is not (MailboxRole.Holder or MailboxRole.Member)
      || profile.Mailboxes.Any(m => m.Address == tenant.MailboxAddress))
  {
      return tenant.Role;
  }
  ```

  La requalification compare la **seule présence** de l'adresse dans le profil publié pour le RPPS. Le **type** publié
  (`DirectoryMailbox.Type`) n'entre pas dans la décision. Le type enregistré sur le rattachement
  (`tenant.AddressType`) n'est pas non plus mis à jour.
- Au rattachement, `src/Domain/Entities/TenantDb/MailboxQualification.cs:60-61` (`FromDirectory`) réserve le titulaire
  aux adresses personnelles : `type == Personal ? Holder : Member`. La réauthentification ne refait pas ce calcul.
- `src/Domain/Entities/TenantDb/MailboxAccessPolicy.cs:43-49` : `Holder => MailboxAccessRequirement.Open`, avant même
  le test de session en ligne. Le titulaire conservé ouvre donc la base **sans verdict de l'opérateur**, et
  **hors ligne**.
- `RequalifyFromDirectoryAsync` (l. 225-247) ne requalifie depuis « Mes boîtes » qu'un rattachement `Delegate` ou
  `ToRequalify`. Un titulaire est traité comme « déjà rattaché » : l'ancien titulaire n'a donc **aucune voie** pour
  repasser membre, et le rôle n'est jamais corrigé (relevé de la contre-vérification).
- Le rôle `ToRequalify` existe déjà pour le cas voisin, « un titulaire ou un membre dont l'adresse n'est plus publiée
  pour son RPPS » (`MailboxQualification.cs:27-32`). Il garde l'accès en ligne avec les droits d'un délégataire, sans
  hors-ligne, jusqu'à un nouveau rattachement depuis « Mes boîtes ».
- Endpoint atteint : `POST api/v1/account/mailboxes/{tenantId}/reauthenticate` (`AccountController.cs:273`,
  `[TracedInCode(MailServerAuthRetry)]`). La trace de la réauthentification porte le rôle retenu (`Describe(…, role,
  sessionIdentity)`, l. 423-424).
- Harnais d'intégration existant : `tests/mss.mail.integration.tests/Api/MailboxReauthenticationIntegrationTests.cs`
  (task-378). Il monte le schéma Bearer, le middleware d'enrichissement, le gestionnaire RFC 7807, le vrai
  `AccountController`, le vrai `MailboxManagementService` et le vrai registre PostgreSQL. Seuls la sonde de l'opérateur
  et le proxy PSC y sont simulés. Voisins : `MailboxAttachRoleIntegrationTests.cs` (rôle au rattachement) et
  `MailboxAccessLockIntegrationTests.cs` (verrou de l'opérateur).

### Régression, cas oublié ou nouveau chemin ? — **cas oublié** de task-402

task-402 a posé la requalification à la réauthentification pour la disparition d'une adresse du profil. Le changement
de **type** d'une adresse restée publiée n'a pas été envisagé. Ce n'est pas une régression : la condition est la même
depuis task-402.

## Preuve de l'auditeur (point de départ de la règle 1b)

Test unitaire de Codex (`MailboxManagementServiceRoleTests.CampagneBoite_ChangementDeType_RetireLeRoleTitulaire`,
diff complet dans le rapport et dans `Docs/audits/code/audit-2026-12-20-boite-partagee/tests-api-mail.diff`). Une
boîte est rattachée en titulaire. L'Annuaire publie ensuite la **même adresse** en organisationnelle. Le registre
simulé répercute toute requalification demandée, et le test lit le rôle rendu par `ReauthenticateAsync` :

```csharp
[Fact]
public async Task CampagneBoite_ChangementDeType_RetireLeRoleTitulaire()
{
    var compte = GivenAccount();
    var boite = GivenAttachedMailbox(compte, MailboxRole.Holder);
    GivenPublished(new DirectoryMailbox(Address, MailboxAddressType.Organizational));
    var role = boite.Role;
    _registry.RequalifyMailboxAsync(compte.Id, Address, Arg.Any<MailboxQualification>(), null, Ct)
        .Returns(appel => boite with { Role = role = appel.Arg<MailboxQualification>().Role });
    _registry.GetMailboxAsync(compte.Id, Address, Session, null, Ct)
        .Returns(_ => new MailboxAttachment(boite with { Role = role }, default));

    var resultat = await Sut.ReauthenticateAsync(Subject, boite.Id, Session, PscToken, Ct);

    Assert.Equal(ReauthenticateMailboxStatus.Reauthenticated, resultat.Status);
    Assert.NotEqual(MailboxRoles.Holder, resultat.Mailbox!.Role);
}
```

Sortie rouge au SHA `e31d4d17` :

```text
  Failed mss.mail.application.tests.Services.Mailboxes.MailboxManagementServiceRoleTests.CampagneBoite_ChangementDeType_RetireLeRoleTitulaire [694 ms]
  Error Message:
   Assert.NotEqual() Failure: Strings are equal
Expected: Not "Holder"
Actual:       "Holder"
```

Ce test unitaire reste un point de départ. La règle 1b exige la preuve par la **vraie pile** : la route de
réauthentification, le vrai service et le **vrai registre PostgreSQL**. Seuls l'Annuaire Santé, la sonde de l'opérateur
et le proxy PSC peuvent être simulés. Le rôle se lit dans la **réponse réelle** (`MailboxDto.Role`), puis dans
l'**effet** : le verrou d'accès. La preuve est consignée au `## Develop log`.

**Prévention proposée par l'auditeur** : « Vérifier après chaque réauthentification la cohérence du rôle avec le type
publié, y compris quand seule la nature de l'adresse change. »

**Contre-vérification (agent `reviewer`)** : *maintenu*. « Au SHA, `RequalifyOnReauthenticationAsync` ne regarde que
la présence de l'adresse dans le profil, jamais son type publié. Une adresse devenue organisationnelle garde le rôle de
titulaire, qui ouvre l'accès sans verdict de l'opérateur (`MailboxAccessPolicy.Evaluate`, Holder → Open), et aucune
voie ne corrige ce rôle, contrairement à la règle 14 qui le veut requalifié à chaque réauthentification. »

## Objective

À chaque réauthentification réussie, le rôle d'une personne sur une boîte est **cohérent avec le type que l'Annuaire
Santé publie** pour cette adresse, et pas seulement avec sa présence dans le profil. Une adresse organisationnelle n'a
jamais de titulaire. Dès sa réauthentification, l'ancien titulaire perd l'ouverture sans verdict et la lecture hors
ligne.

**Rôle retenu — décision de l'humain du 20/12/2026 : membre d'office.** À la réauthentification, un titulaire dont
l'adresse est désormais publiée en organisationnelle devient directement **membre** (`Member`), sans passer par « à
requalifier » ni par « Mes boîtes ». Il perd l'ouverture sans verdict et la lecture hors ligne, et son accès suit le
verdict de l'opérateur. Le type d'adresse enregistré sur le rattachement est mis à jour avec le type publié.

Cette décision s'écarte de la règle de task-402 (« jamais rétrogradé en délégataire, jamais promu : la promotion passe
par « Mes boîtes » ») **pour ce cas seulement**. Un titulaire devenu membre perd des droits, il n'en gagne pas.

**Cas symétrique, non tranché par l'humain** : un membre dont l'adresse est publiée en personnelle passe **« à
requalifier »** (`ToRequalify`), jamais titulaire d'office. La règle de task-402 s'applique : la promotion passe par
« Mes boîtes », qui requalifie déjà `ToRequalify` (`RequalifyFromDirectoryAsync`). `/develop` le vérifie par le test du
parcours de retour.

Le remède appartient à `/develop` : où comparer le type, comment le registre enregistre le nouveau type, et comment la
requalification est tracée. Le choix et sa raison vont au `## Develop log`.

### Hors périmètre

- **Annuaire injoignable à la réauthentification** : le rôle enregistré est gardé (comportement existant, l. 472-476).
  Inchangé ici. Si `/develop` juge que ce repli rouvre le même trou, il ouvre une question au lieu d'élargir la task.
- Les autres findings de la campagne (CODE-059 à CODE-069), dont CODE-059 et CODE-067 sur la même méthode
  `ReauthenticateAsync` : non choisis par l'humain, ils restent ouverts au registre.

## Definition of Done

- [ ] Build passes (0 errors) — api-mail
- [ ] Tests pass (0 failures) — api-mail
- [ ] Test d'intégration de bout en bout pour `POST api/v1/account/mailboxes/{tenantId}/reauthenticate` (vraie pile,
      vrai registre PostgreSQL ; Annuaire, sonde de l'opérateur et proxy PSC simulés). Une boîte rattachée en
      titulaire, puis publiée par l'Annuaire en organisationnelle : la réponse 200 porte `Role` = `Member` (pas
      `Holder`, ni `ToRequalify`), et le registre relu porte `Member` et le type d'adresse organisationnel. Vu rouge sur le code d'avant
      (règle 1b), au départ du test `CampagneBoite_ChangementDeType_RetireLeRoleTitulaire` de l'audit.
- [ ] Même harnais, cas symétrique : un membre dont l'adresse est publiée en personnelle n'est **pas** promu titulaire
      (`Role` = `ToRequalify`), vu rouge si le code le promeut.
- [ ] Même harnais, cas nominal inchangé : un titulaire dont l'adresse reste publiée en personnelle reste titulaire ; un
      membre d'une adresse restée organisationnelle reste membre.
- [ ] Test d'intégration de l'**effet** (règle 14) : après la réauthentification, une session de l'ancien titulaire
      **sans verdict récent de l'opérateur** et **sans identité PSC en ligne** est refusée sur une route qui exige la
      boîte. Sur le code d'avant, l'accès est ouvert : vu rouge.
- [ ] Test d'intégration du **parcours de retour**, cas symétrique seulement : après le passage d'un membre en
      `ToRequalify` (adresse devenue personnelle), le rattachement de la même adresse depuis « Mes boîtes » la
      requalifie selon le type publié (réponse réelle).
- [ ] Imputation (règle 14, deux personnes sur la même boîte) : l'ancien titulaire et un membre sont rattachés à la
      même adresse devenue organisationnelle. Après la réauthentification de l'ancien titulaire, la trace
      `MailServerAuthRetry` porte **son** RPPS, son nom PSC et le rôle retenu (`Member`). La trace est lue dans le
      journal par l'autre personne (`GET api/v1/audit/traces`), et la boîte n'a plus aucun titulaire.
- [ ] Tests unitaires de `RequalifyOnReauthenticationAsync` : une branche par couple (rôle enregistré, type publié),
      plus l'adresse absente du profil (comportement de task-402 inchangé).
- [ ] Prévention (règle d'or 1) :
  - [ ] Un **garde exécutable** : pour un titulaire dont l'adresse est publiée en organisationnelle, la qualification
        calculée à la réauthentification égale celle que donne `MailboxQualification.FromDirectory` sur le type publié
        (`Member`, type organisationnel). Le cas symétrique reste `ToRequalify` (décision ci-dessus). `/develop` choisit la
        forme (test paramétré sur tous les couples, ou réemploi de la fonction de qualification par les deux chemins) et
        la prouve rouge sur le code d'avant.
  - [ ] `conventions/csharp.md` : consigne « un rôle dérivé d'une source externe se recalcule **en entier** à chaque
        relecture (tous les attributs qui le fondent, pas seulement la présence) », avec CODE-057 en exemple.
- [ ] Registre : la ligne CODE-057 reste `task (task-582)` jusqu'au merge.
- [ ] Aucune donnée de santé, ni réelle ni réaliste, dans les tests. Adresses et RPPS fictifs, sur le domaine de test
      des harnais existants.

**E2E** : pas de scénario. Le parcours médecin ne change pas à l'écran : la réauthentification et « Mes boîtes » gardent
leurs gestes, et seul le rôle rendu change dans ce cas rare. Les rôles `Member` et `ToRequalify` sont déjà décodés par
les clients (task-402). Le socle reste vert. Si `/develop` constate qu'un client n'affiche pas l'invitation à rechoisir
la boîte pour `ToRequalify` (cas symétrique), il ouvre une question.

## Manual Test Plan

1. Lancer le backend (`cd Api/Mail/src/AppHost && dotnet run`) et weda2, sur le poste, avec une boîte de test.
2. Rattacher la boîte de test depuis « Mes boîtes » en titulaire (adresse personnelle publiée pour le RPPS de test).
3. Faire publier la même adresse en **organisationnelle** par l'Annuaire de test (bouchon ou jeu de l'Annuaire de
   formation, selon l'environnement du poste).
4. Dans weda2, « Ré-essayer l'authentification » sur la boîte. Attendu : la boîte n'est plus présentée comme celle du
   titulaire ; le rôle rendu est **membre**, sans passer par « Mes boîtes ».
5. Couper la session PSC (hors ligne) et rouvrir la boîte. Attendu : accès refusé (plus de hors-ligne).
6. Revenir en ligne et rouvrir la boîte. Attendu : l'accès suit le verdict de l'opérateur.
7. Cas symétrique : rattacher une boîte organisationnelle en membre, faire publier l'adresse en personnelle, puis
   « Ré-essayer l'authentification ». Attendu : rôle « à requalifier », jamais titulaire ; rechoisir l'adresse dans
   « Mes boîtes » la requalifie.
8. Ouvrir le journal d'audit de la boîte. Attendu : la réauthentification est imputée à la personne réelle, avec le
   rôle retenu.

Aucune donnée réelle : boîte et identités de test.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville
- **Vague Ségur** : hors Ségur — correctif de contrôle d'accès (règle 14)
- **Exigences DSR honorées** : non applicable en tant qu'exigence DSR. Exigences MSSanté de l'Annuaire Santé (type de
  BAL `TRE_R257-TypeBAL` : une BAL organisationnelle n'a pas de titulaire) et PGSSI-S (habilitations, imputabilité)
- **INS** : non applicable — aucun patient manipulé
- **Authentification PS** : PSC / e-CPS (jeton de la personne pour la sonde IMAP XOAUTH2), niveau eIDAS substantiel,
  inchangé
- **Habilitations** : c'est l'objet de la task. Le rôle (titulaire, membre, délégataire, à requalifier) est recalculé
  depuis l'Annuaire Santé pour le RPPS du jeton PSC, **type d'adresse compris**. Le titulaire n'existe que pour une
  adresse publiée en personnelle
- **Interop CI-SIS** : non applicable — aucun échange de document
- **Tracé PGSSI-S** : la réauthentification (`MailServerAuthRetry`) est tracée au nom de la personne réelle (RPPS, nom
  PSC), avec le rôle retenu, la boîte, l'instant et l'issue. Famille `HealthDataAccess`, conservation 3 653 jours,
  lisible par toute personne rattachée à la boîte
- **Consentement patient** : non applicable
- **Référentiels métier** : TRE_R257-TypeBAL (type de BAL de l'Annuaire Santé)
- **Hébergement HDS** : oui — api-mail, registre et bases de boîtes
- **AIPD / impact RGPD** : inchangé — la task réduit un accès indu, elle n'ouvre aucun traitement nouveau

## Conflits avec les tasks ouvertes — ordre conseillé

- **task-578, task-579, task-580** (CODE-042, 045, 047) : elles touchent `DraftController`, `DraftService`,
  `SmtpService`, `MdnService` et les tests `SendPathsEndToEndTests.cs` et `AuditEnvoi.cs`. task-582 touche
  `MailboxManagementService`, `MailboxQualification` et éventuellement le registre, avec leurs tests. **Aucun fichier en
  commun** : elles peuvent tourner en parallèle sur deux couloirs.
- **task-583** (CODE-058, journal d'audit) : aucun fichier en commun, parallèle possible.
- Seul point commun possible : `conventions/csharp.md` (plan de contrôle, fusion ordinaire).

## Branches

> **Pré-flight** — client-angular  basculé : feat/hpf-task-571-composants-de-la-charte-lot-4-redaction (task-571 en done-) → feature/nova-mss-weda-integration @c77cbb36
> forge           NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)
> Synchronisé par la réservation, mesure conservée.

- `api-mail` (pushed) : fix/hpf-task-582-reauthentification-une-adresse-devenue — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-582-reauthentification-une-adresse-devenue

## Timings

*(généré par `tools/timing/report.sh --task task-582 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 50 s | 1 (51 s) | — | — | api-mail 1B/0T |
| /develop | ok | 41 min 32 s | 2 (1 min 36 s) | 4 (36 min 58 s) | — | api-mail 2B/4T |
| /review-code | ok | 2 min 48 s | — | — | — | — |
| /sonar | ok | 46 min 23 s | 1 (1 min 30 s) | 5 (35 min 42 s) | 3 (8 min 05 s) | api-mail 1B/5T |
| /lint-angular | skipped | 1.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.2 s | — | — | — | client-mobile non touché |
| /e2e | ok | 4 min 32 s | — | — | — | e2e ×2 (3 min 30 s) |
| /review | ok | 1 min 46 s | — | — | — | — |
| /tech-writer | ok | 3 min 04 s | — | — | — | — |
| **Total cycle** | | **1 h 41 min** | **4 (3 min 59 s)** | **9 (1 h 12 min)** | **3 (8 min 05 s)** | |

Autres commandes mesurées : restore ×1 (6.6 s)

## Develop log

- api-mail, 7f752e06, sans changement de DTO ni d’interop. Le registre existant écrit déjà le rôle, le type du rattachement et celui de la boîte. On réutilise FromDirectory avec une seule restriction de promotion. Un membre doit rechoisir l’adresse devenue personnelle. Si l’annuaire ne répond pas, la règle existante reste inchangée. Aucun nouveau type n’est alors connu.
- La trace désigne la boîte visée et le rôle après décision. La sélection initiale porte encore l’ancien rôle, voire aucune boîte en cas d’échec antérieur. Le résolveur PSC existant complète le nom si nécessaire.
- Serena : indisponible (MCP absent dans Codex), repli git grep. frontend-design : sans objet. Invitation à rattacher depuis « Mes boîtes » présente dans les deux clients. Aucun geste nouveau.
- Rouge au 56088339, puis vert ciblé (30 unitaires, 8 intégrations), puis suite complète sur la version finale. Harnais AuditImputationIntegrationTests avec vrai registre PostgreSQL, sélection et verrou réels, Redis, service de nom, puits et lecture du journal réels. Annuaire, opérateur et proxy PSC simulés.
  - Reauthenticate_ChangedType_AppliesDirectoryQualificationWithoutPromotion — trois appels attendus absents, dont la qualification de FromDirectory pour une organisation.
  - POST reauthenticate, Reauthenticate_TypePublished_DeterminesResponseAndStoredQualification — Holder au lieu de Member et Member au lieu de ToRequalify. Les deux couples stables étaient verts. Mutation supplémentaire dans OnReauthentication en retirant la garde de promotion du membre, Holder au lieu de ToRequalify dans la réponse. Mutation restaurée et code recompilé. Vérifications du rôle et du type en réponse et en base.
  - GET contact, Reauthenticate_BecomingOrganizational_ClosesOfflineAccessWithoutVerdict — 200 au lieu de 403 après la réauthentification, accès initial prouvé et absence de verdict vérifiée.
  - POST account/mailboxes, Reauthenticate_BecomingPersonal_RequiresExplicitDirectoryAttachmentToGainHolder — 409 au lieu du rattachement sur le même identifiant.
  - GET audit/traces, Reauthenticate_BecomingOrganizational_OtherMemberReadsActualActorAndNewRole — rôle Holder au lieu de Member ou adresse absente si boîte en échec. Contrôle du nom, du RPPS et des deux membres sur la même boîte.
- Build sans erreur ni avertissement, suite complète 9 348 succès, 19 ignorés, 0 échec, aucun crash. Marqueur vert api-mail posé. DoD vérifiable couverte, consigne dans conventions/csharp.md, CODE-057 reste task (task-582). Socle à jouer et recette manuelle au HAG.
- Passe qualité §Q effectuée directement sur le diff (outil Claude natif /simplify absent dans Codex). Réemploi du registre, du résolveur et du harnais, aucune simplification supplémentaire. Neuf contrôles mécaniques C# sans résultat.
- Impact consommateur
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- api-mail approved at `7f752e06`. Relecteur indépendant `reviewer` lancé par Claude Code en lecture seule. Serena : indisponible (permission MCP absente), repli git grep.
- Qualification, service de gestion, journal et trois fichiers de tests approuvés. Aucun bloquant ni arbitrage. Le type partagé suit l’Annuaire, chaque autre rôle sera relu à sa réauthentification.
- Suggestions sans blocage — expliciter les dépendances de nom facultatives des harnais (présentes en production) et la priorité du rôle posé par l’appelant dans Impute.
- Règle 1b vérifiée dans AuditImputationIntegrationTests, routes réelles, PostgreSQL, Redis et journal. TypePublished lit rôle et type (anciens rôles conservés à tort, mutation promue à tort). ClosesOfflineAccessWithoutVerdict lit le 403 (ancien 200). RequiresExplicitDirectoryAttachmentToGainHolder lit le retour en titulaire (ancien 409). OtherMemberReadsActualActorAndNewRole lit la trace (ancien rôle ou adresse absente). Aucun changement de geste ni de catalogue.
api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

### Passage 2 (validation finale) — APPROVED

- Relecteur : reviewer indisponible (quota hebdomadaire Claude), repli généraliste indépendant Codex. Serena : indisponible (MCP absent), repli git grep.
- Diff 7f752e06..HEAD vide. Build + tests : vert de /sonar réutilisé (7f752e06), vérifié par green.py. Aucun changement de code depuis les preuves du passage 1.
- DoD validée. Les tests de rôle, la mutation, les deux transitions et cas stables, le registre relu, le refus hors ligne, le retour par choix explicite et le journal lu par l’autre membre sont couverts (table de preuves au Develop log). Données fictives. Consigne C# et statut du registre vérifiés. Socle vert sur les deux clients, parité verte et aucun changement de catalogue. Recette manuelle en attente au HAG.

api-mcp        : aucun impact
client-mobile  : avertissement — 14 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, ContactDto.iscomplete, ContactDto.primarymssaddress, PagedResultDto.hasmore, PatientAbnormalBiologyDto.emailfolderpath, … (+8)
client-mobile  : aucun impact
client-angular : avertissement — 13 champ(s) lu(s) absent(s) de origin/develop (lecture tolérante, sans effet) : AbnormalBiologyValueDto.iscritical, AttachmentDto.ismedical, AuditTraceFilterDto.sortby, AuditTraceFilterDto.sortdirection, ContactDto.iscomplete, ContactDto.primarymssaddress, … (+7)
client-angular : aucun impact

## Sonar log

- Phase 1 verte au 7f752e06, aucune nouvelle issue ni hotspot à revoir, aucune correction ni test ajouté. Phase 2 facultative hors périmètre, 0/5, 24 issues historiques inchangées.
- Build Release réussi (25 avertissements, aucun sur les fichiers modifiés). Couverture OpenCover sur les cinq suites, 9 344 succès, 23 ignorés dont quatre PgBouncer passés en Debug, aucun échec.
- Traitement 7102ffc7-37fb-4cef-97b6-3b1b512664bc confirmé SUCCESS et file vide. La boucle d’attente a expiré car current reste renseigné après succès. Sur ce serveur 26.12, la recherche des hotspots utilise project et non projectKey.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 96,9 % | 97,3 % | +0,4 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,4 % | 97,5 % | +0,1 pt |
| Duplication | 0,3 % | 0,2 % | −0,1 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Lint log
- skipped — no angular change

## Lint mobile log
- skipped — no mobile change

## E2E log

**Flaky récurrent à stabiliser** — E2E-COMPOSE-001 sur Angular, 11ᵉ occurrence. Le clic de suppression a dépassé 15 s, puis le scénario a réussi au second essai. Hors socle, la quarantaine Angular E2E-COMPOSE-002 a 73 jours et task-350 est archivée. Retrait réservé à l’humain.

Socle + 0 scénarios créés — aucune nouvelle version.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile cf4ec4d8 | api-mail 7f752e06 | verte, jouée avec Angular | 1 vert | 209,023 s |
| angular 40d21121 | api-mail 7f752e06 | verte, jouée avec mobile | 1 vert, 1 flaky | 206,427 s |

- Montage partagé mesuré en secondes. Build 18,902, reset 1,157, AppHost 34,433, seed 40,331. Mobile, application 0,084, suite 43,747, parité 0,576, attente Angular 67,376, démontage 2,048. Angular, backend 96,105, application 0,136, suite 109,432, parité 0,730.
- Catalogue de la branche api-mail au 7f752e06. Aucun parcours modifié, aucune quarantaine jouée, aucune divergence sur le périmètre. Rapports exécutés et périmètre socle vérifiés. Démontage complet, six ports libres et aucun conteneur résiduel.
Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

**Flaky (vert au second essai, non bloquant)** (1) :

- [angular] « rédaction — envoyer, recevoir, lire, supprimer » (E2E-COMPOSE-001)

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ⚠️ flaky | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/427 — `awaiting-human-merge`
