# Mutants non vus — épreuve « reglages-flags »

Passe Stryker.NET 5.2.0 du 2026-12-31 sur api-mail `e81b534d`, 1002 s, lue dans `mutation.json` sans rien relancer. Tests **unitaires**
seuls. Pour Application, seules les 20 classes de tests liées aux fichiers visés ont été jouées.

**Score : 167 vus sur 297, soit 56,2 %.** Non vus : 130, dont 18 survivants (un test passe sur la ligne sans rien remarquer) et
112 sans test unitaire. 35 mutants non compilables et 238 ignorés par Stryker sont hors score.

Les 112 « sans test » viennent surtout de dépôts et de contrôleurs que seule l'intégration joue. Un mutant non vu ici n'est donc
pas forcément non gardé : la colonne « Intégration » ci-dessous le dit pour ceux qui ont été rejoués.

## Les vingt plus intéressants

| | Site | Changement | Effet si le code casse | Intégration | Tri |
|---|---|---|---|---|---|
| 1 | `UserSettingsRepository.cs:144` | `??=` → `=` sur les choix d'avis lus en base | les choix d'avis de la personne sont ignorés | S1, vu | gardé |
| 2 | `UserSettingsRepository.cs:111` | `??=` → `=` sur les choix d'avis lus du cache | ses choix disparaissent à la seconde lecture | S2, **non vu** | test vert ajouté |
| 3 | `UserSettingsRepository.cs:142` | `??=` → `=` sur l'affichage de l'anneau | ses choix d'anneau sont ignorés | S3, vu | gardé |
| 4 | `MailboxSenderIdentityService.cs:74` | condition « pas de titulaire » retirée | dans une boîte sans titulaire, plus personne ne règle l'identité | S4, **non vu** | test vert ajouté |
| 5 | `AssistantAccessRepository.cs:78` | cache non vidé après un changement de niveau | l'accès retiré à l'assistant dure encore 30 s | S5, **non vu** | test vert ajouté |
| 6 | `UserSettingsRepository.cs:220` | cache de l'identité non vidé | l'ancien nom part encore pendant 5 min | S6, **non vu** | test vert ajouté |
| 7 | `MailboxTrackingRepository.cs:56` | date d'arrivée ignorée | la date de suivi rafraîchit les mauvais messages | S7, vu | gardé |
| 8 | `OverdueRule.cs:125` | envoi préféré à l'arrivée | un message arrivé tard paraît en retard trop tôt | S8, vu | gardé |
| 9 | `AssistantAccessRepository.cs:23` | clé du cache vidée | un seul niveau d'assistant pour tout le monde | proche du sabotage R5, **non vu** | test vert ajouté (R5) |
| 10 | `AssistantAccessRepository.cs:38` | `==` → `!=` sur la personne | la personne lit le niveau d'une autre | non rejoué | le test vert R5 le vise |
| 11 | `AssistantAccessRepository.cs:76` | transaction non validée | le niveau choisi n'est pas enregistré | non rejoué | à vérifier |
| 12 | `AssistantController.cs:84` | refus du canal inversé | l'assistant change son propre niveau | non rejoué | l'épreuve éprouve cette règle (R2) |
| 13 | `AssistantController.cs:89` | contrôle du niveau affaibli | un niveau inconnu est enregistré | non rejoué | l'épreuve éprouve cette règle (R3) |
| 14 | `MailboxSenderIdentityService.cs:57` | contrôle du titulaire inversé | un délégataire change l'identité du titulaire | non rejoué | l'épreuve éprouve cette règle (R5) |
| 15 | `UserSettingsRepository.cs:158` | clé du cache de l'identité vidée | l'identité d'une boîte servie à une autre | non rejoué | à vérifier, même famille que S6 |
| 16 | `UserSettingsRepository.cs:173` | `==` → `!=` sur la boîte | l'identité lue est celle d'une autre ligne | non rejoué | à vérifier |
| 17 | `UserSettingsRepository.cs:214` | mise à jour de l'identité retirée | la seconde identité enregistrée est perdue | non rejoué | le test vert S6 le vise |
| 18 | `MailboxAgingThresholdsRepository.cs:60` | copie des seuils retirée | les seuils enregistrés ne changent pas | non rejoué | l'épreuve éprouve cette règle (R3) |
| 19 | `MailboxTrackingService.cs:56` | `>` → `>=` sur la date du jour | une date de suivi égale à l'instant présent est refusée | non rejoué | sans effet pratique |
| 20 | `NotificationPreferencesFilter.cs:35` | urgents seulement : `false` → `true` par défaut | aucun tant que les nouveaux messages sont coupés ; ensuite, seuls les urgents préviennent | non rejoué | à vérifier |

« Vu » ou « non vu » : rejoué avec `epreuve.py filet`, intégration comprise. « Non rejoué » : sans verdict. « L'épreuve éprouve cette
règle » : le générateur la vérifie, mais ce mutant précis n'a pas été posé.

## Tri de l'ensemble

- **Huit retenus et rejoués** (S1 à S8) : quatre gardés par l'intégration (S1, S3, S7, S8), quatre non gardés (S2, S4, S5, S6), chacun avec son test
  dans `ReglagesTestsVerts.cs.txt`.
- **Écartés, sans effet visible** : textes de journal, de trace ou de motif (« GetSettings », « OK aging thresholds changed »), noms de portée,
  contrôles d'argument nul.
- **Non rejoués** : le reste des dépôts et des contrôleurs. Sans verdict.

## Liste groupée

| Fichier | Vus | Survivants | Sans test | Score |
|---|---|---|---|---|
| `src/Api/Controllers/V1/AssistantController.cs` | 0 | 0 | 21 | 0,0 % |
| `src/Api/Controllers/V1/MailboxSenderIdentityController.cs` | 0 | 0 | 11 | 0,0 % |
| `src/Api/Controllers/V1/SettingsController.cs` | 7 | 2 | 0 | 77,8 % |
| `src/Api/Helpers/SseSubscriberPreferences.cs` | 13 | 0 | 0 | 100,0 % |
| `src/Application/Services/Implementation/AiTaggingRecoveryService.cs` | 18 | 0 | 0 | 100,0 % |
| `src/Application/Services/Implementation/NotificationPreferencesFilter.cs` | 16 | 5 | 0 | 76,2 % |
| `src/Application/Services/Mailboxes/AssistantAccessRule.cs` | 7 | 1 | 0 | 87,5 % |
| `src/Application/Services/Mailboxes/AssistantAccessService.cs` | 5 | 1 | 1 | 71,4 % |
| `src/Application/Services/Mailboxes/MailboxAgingThresholdsRule.cs` | 31 | 2 | 1 | 91,2 % |
| `src/Application/Services/Mailboxes/MailboxAgingThresholdsService.cs` | 5 | 1 | 0 | 83,3 % |
| `src/Application/Services/Mailboxes/MailboxSenderIdentityService.cs` | 0 | 0 | 10 | 0,0 % |
| `src/Application/Services/Mailboxes/MailboxTrackingService.cs` | 20 | 2 | 0 | 90,9 % |
| `src/Application/Services/Mailboxes/OverdueRule.cs` | 17 | 1 | 0 | 94,4 % |
| `src/Domain/Rules/MessageTracking.cs` | 13 | 0 | 0 | 100,0 % |
| `src/Infrastructure/Repositories/MailDb/AssistantAccessRepository.cs` | 0 | 0 | 11 | 0,0 % |
| `src/Infrastructure/Repositories/MailDb/MailboxAgingThresholdsRepository.cs` | 0 | 0 | 11 | 0,0 % |
| `src/Infrastructure/Repositories/MailDb/MailboxTrackingRepository.cs` | 0 | 0 | 26 | 0,0 % |
| `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs` | 15 | 3 | 20 | 39,5 % |

### `AssistantController.cs` (21)

| Ligne | Statut | Avant → après |
|---|---|---|
| 58 | sans test | `"Assistant.GetAccess"` → `""` |
| 61 | sans test | `clientEmail is not null && !string.IsNullOrWhiteSpace(userContext.Ema…` → `clientEmail is not null \|\| !string.IsNullOrWhiteSpace(userContext.E…` |
| 61 | sans test | `clientEmail is not null` → `clientEmail is null` |
| 61 | sans test | `!string.IsNullOrWhiteSpace(userContext.Email)` → `string.IsNullOrWhiteSpace(userContext.Email)` |
| 61 | sans test | `string.IsNullOrWhiteSpace(userContext.Email)` → `(userContext.Email!=null)` |
| 61 | sans test | `string.IsNullOrWhiteSpace(userContext.Email)` → `(userContext.Email!="")` |
| 61 | sans test | `string.IsNullOrWhiteSpace(userContext.Email)` → `(userContext.Email.Trim()!="")` |
| 62 | sans test | `mailboxOpen ? await accessService.GetLevelAsync(cancellationToken) : …` → `(true?await accessService.GetLevelAsync(cancellationToken) :null)` |
| 62 | sans test | `mailboxOpen ? await accessService.GetLevelAsync(cancellationToken) : …` → `(false?await accessService.GetLevelAsync(cancellationToken) :null)` |
| 63 | sans test | `new AssistantAccessDto { Enabled = enabled, Level = level }` → `new AssistantAccessDto {}` |
| 82 | sans test | `"Assistant.PutAccess"` → `""` |
| 84 | sans test | `channel.IsPresentedBy(Request)` → `!(channel.IsPresentedBy(Request))` |
| 86 | sans test | `throw new AssistantChannelRefusedException("L'assistant IA ne peut pa…` → `;` |
| 86 | sans test | `"L'assistant IA ne peut pas changer son propre accès."` → `""` |
| 89 | sans test | `request is null \|\| !Enum.IsDefined(request.Level)` → `request is null && !Enum.IsDefined(request.Level)` |
| 89 | sans test | `request is null \|\| !Enum.IsDefined(request.Level)` → `!(request is null \|\| !Enum.IsDefined(request.Level))` |
| 89 | sans test | `request is null` → `request is not null` |
| 89 | sans test | `!Enum.IsDefined(request.Level)` → `Enum.IsDefined(request.Level)` |
| 91 | sans test | `throw new ValidationException("Le niveau d'accès demandé n'existe pas…` → `;` |
| 91 | sans test | `"Le niveau d'accès demandé n'existe pas."` → `""` |
| 95 | sans test | `new AssistantAccessDto { Enabled = await accessService.IsEnabledAsync…` → `new AssistantAccessDto {}` |

### `MailboxSenderIdentityController.cs` (11)

| Ligne | Statut | Avant → après |
|---|---|---|
| 30 | sans test | `"GetMailboxSenderIdentity"` → `""` |
| 31 | sans test | `{ return Ok(await senderIdentity.GetAsync(cancellationToken)); }` → `{}` |
| 46 | sans test | `"PutMailboxSenderIdentity"` → `""` |
| 48 | sans test | `identity is null` → `identity is not null` |
| 50 | sans test | `throw new ValidationException("Le corps de la requête est requis.");` → `;` |
| 50 | sans test | `"Le corps de la requête est requis."` → `""` |
| 53 | sans test | `await senderIdentity.SaveAsync(identity, cancellationToken) == Sender…` → `await senderIdentity.SaveAsync(identity, cancellationToken) != Sender…` |
| 57 | sans test | `"Identité d'expéditeur"` → `""` |
| 58 | sans test | `"Seul le titulaire de cette boîte modifie son identité d'expéditeur."` → `""` |
| 59 | sans test | `new Dictionary<string, object?> { ["code"] = MailboxErrorCodes.Sender…` → `new Dictionary<string, object?> {}` |
| 59 | sans test | `"code"` → `""` |

### `SettingsController.cs` (2)

| Ligne | Statut | Avant → après |
|---|---|---|
| 41 | survivant | `"GetSettings"` → `""` |
| 63 | survivant | `"SaveSettings"` → `""` |

### `NotificationPreferencesFilter.cs` (5)

| Ligne | Statut | Avant → après |
|---|---|---|
| 35 | survivant | `false` → `true` |
| 51 | survivant | `ArgumentNullException.ThrowIfNull(payload);` → `;` |
| 57 | survivant | `"not governed by preferences"` → `""` |
| 74 | survivant | `"EnableAbnormalBiology=false"` → `""` |
| 89 | survivant | `"EnableUrgentOnly + mail not urgent"` → `""` |

### `AssistantAccessRule.cs` (1)

| Ligne | Statut | Avant → après |
|---|---|---|
| 37 | survivant | `string.Empty` → `"Stryker was here!"` |

### `AssistantAccessService.cs` (2)

| Ligne | Statut | Avant → après |
|---|---|---|
| 51 | survivant | `"OK assistant access changed"` → `""` |
| 60 | sans test | `"none"` → `""` |

### `MailboxAgingThresholdsRule.cs` (3)

| Ligne | Statut | Avant → après |
|---|---|---|
| 39 | survivant | `"Les seuils d'ancienneté sont requis."` → `""` |
| 77 | survivant | `values is null ? "none" : string.Create(CultureInfo.InvariantCulture,…` → `(false?"none" :string.Create(CultureInfo.InvariantCulture, $"{values.…` |
| 78 | sans test | `"none"` → `""` |

### `MailboxAgingThresholdsService.cs` (1)

| Ligne | Statut | Avant → après |
|---|---|---|
| 57 | survivant | `"OK aging thresholds changed"` → `""` |

### `MailboxSenderIdentityService.cs` (10)

| Ligne | Statut | Avant → après |
|---|---|---|
| 51 | sans test | `ArgumentNullException.ThrowIfNull(identity);` → `;` |
| 57 | sans test | `!await CanEditAsync(cancellationToken)` → `await CanEditAsync(cancellationToken)` |
| 58 | sans test | `{ return SenderIdentityWriteOutcome.HolderOnly; }` → `{}` |
| 62 | sans test | `await settings.SaveMailboxSenderIdentityAsync(identity, cancellationT…` → `;` |
| 69 | sans test | `account is null ? null : await registry.GetMailboxAsync( account.Id, …` → `(true?null :await registry.GetMailboxAsync( account.Id, userContext.E…` |
| 69 | sans test | `account is null ? null : await registry.GetMailboxAsync( account.Id, …` → `(false?null :await registry.GetMailboxAsync( account.Id, userContext.…` |
| 69 | sans test | `account is null` → `account is not null` |
| 74 | sans test | `attachment?.Tenant.Role == MailboxRole.Holder \|\| !await registry.Ha…` → `attachment?.Tenant.Role == MailboxRole.Holder && !await registry.HasA…` |
| 74 | sans test | `attachment?.Tenant.Role == MailboxRole.Holder` → `attachment?.Tenant.Role != MailboxRole.Holder` |
| 75 | sans test | `!await registry.HasActiveHolderAsync(userContext.Email, cancellationT…` → `await registry.HasActiveHolderAsync(userContext.Email, cancellationTo…` |

### `MailboxTrackingService.cs` (2)

| Ligne | Statut | Avant → après |
|---|---|---|
| 56 | survivant | `requested > timeProvider.GetUtcNow().UtcDateTime` → `requested >= timeProvider.GetUtcNow().UtcDateTime` |
| 69 | survivant | `"OK tracking start changed"` → `""` |

### `OverdueRule.cs` (1)

| Ligne | Statut | Avant → après |
|---|---|---|
| 125 | survivant | `arrivalDate ?? sentDate` → `sentDate?? arrivalDate` |

### `AssistantAccessRepository.cs` (11)

| Ligne | Statut | Avant → après |
|---|---|---|
| 23 | sans test | `$"assistant-access:{userId:N}"` → `$""` |
| 30 | sans test | `cached is not null` → `cached is null` |
| 31 | sans test | `{ return cached.Level; }` → `{}` |
| 38 | sans test | `a.UserId == userId` → `a.UserId != userId` |
| 43 | sans test | `new AssistantAccessCacheEntry { Level = level }` → `new AssistantAccessCacheEntry {}` |
| 59 | sans test | `await db.Database.ExecuteSqlInterpolatedAsync( $""" INSERT INTO "Assi…` → `;` |
| 60 | sans test | `$""" INSERT INTO "AssistantAccess" ("UserId", "Level", "UpdatedAt") V…` → `$""` |
| 68 | sans test | `$"""SELECT * FROM "AssistantAccess" WHERE "UserId" = {userId} FOR UPD…` → `$""` |
| 75 | sans test | `await db.SaveChangesAsync(cancellationToken);` → `;` |
| 76 | sans test | `await transaction.CommitAsync(cancellationToken);` → `;` |
| 78 | sans test | `await CacheService.RemoveAsync(CacheKey(userId), cancellationToken);` → `;` |

### `MailboxAgingThresholdsRepository.cs` (11)

| Ligne | Statut | Avant → après |
|---|---|---|
| 25 | sans test | `t.Id == MailboxAgingThresholds.SingleRowId` → `t.Id != MailboxAgingThresholds.SingleRowId` |
| 26 | sans test | `row is null ? null : ToDto(row)` → `(true?null :ToDto(row))` |
| 26 | sans test | `row is null ? null : ToDto(row)` → `(false?null :ToDto(row))` |
| 26 | sans test | `row is null` → `row is not null` |
| 39 | sans test | `await db.Database.ExecuteSqlInterpolatedAsync( $""" INSERT INTO "Mail…` → `;` |
| 40 | sans test | `$""" INSERT INTO "MailboxAgingThresholds" ("Id", "CriticalBiologyHour…` → `$""` |
| 55 | sans test | `$"""SELECT * FROM "MailboxAgingThresholds" WHERE "Id" = {id} FOR UPDA…` → `$""` |
| 60 | sans test | `Copy(thresholds, row);` → `;` |
| 61 | sans test | `await db.SaveChangesAsync(cancellationToken);` → `;` |
| 62 | sans test | `await transaction.CommitAsync(cancellationToken);` → `;` |
| 67 | sans test | `{ (to.CriticalBiologyHoursFirst, to.CriticalBiologyHoursSecond, to.Cr…` → `{}` |

### `MailboxTrackingRepository.cs` (26)

| Ligne | Statut | Avant → après |
|---|---|---|
| 19 | sans test | `{ var db = await GetDataContextAsync(); return await GetTrackingStart…` → `{}` |
| 30 | sans test | `t.Id == MailboxTrackingStart.SingleRowId` → `t.Id != MailboxTrackingStart.SingleRowId` |
| 32 | sans test | `updated > 0` → `updated < 0` |
| 32 | sans test | `updated > 0` → `updated >= 0` |
| 32 | sans test | `updated > 0` → `!(updated > 0)` |
| 34 | sans test | `return;` → `;` |
| 38 | sans test | `new MailboxTrackingStart { Id = MailboxTrackingStart.SingleRowId, Tra…` → `new MailboxTrackingStart {}` |
| 39 | sans test | `await db.SaveChangesAsync(cancellationToken);` → `;` |
| 53 | sans test | `before < current ? before : current` → `(true?before :current)` |
| 53 | sans test | `before < current ? before : current` → `(false?before :current)` |
| 53 | sans test | `before < current` → `before > current` |
| 53 | sans test | `before < current` → `before <= current` |
| 54 | sans test | `before < current ? current : before` → `(true?current :before)` |
| 54 | sans test | `before < current ? current : before` → `(false?current :before)` |
| 54 | sans test | `before < current` → `before > current` |
| 54 | sans test | `before < current` → `before <= current` |
| 56 | sans test | `(m.ArrivalDate ?? m.SentDate) >= from` → `(m.ArrivalDate ?? m.SentDate) < from` |
| 56 | sans test | `(m.ArrivalDate ?? m.SentDate) >= from` → `(m.ArrivalDate ?? m.SentDate) > from` |
| 56 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.SentDate?? m.ArrivalDate` |
| 56 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.SentDate` |
| 56 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.ArrivalDate` |
| 57 | sans test | `(m.ArrivalDate ?? m.SentDate) < to` → `(m.ArrivalDate ?? m.SentDate) > to` |
| 57 | sans test | `(m.ArrivalDate ?? m.SentDate) < to` → `(m.ArrivalDate ?? m.SentDate) <= to` |
| 57 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.SentDate?? m.ArrivalDate` |
| 57 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.SentDate` |
| 57 | sans test | `m.ArrivalDate ?? m.SentDate` → `m.ArrivalDate` |

### `UserSettingsRepository.cs` (23)

| Ligne | Statut | Avant → après |
|---|---|---|
| 111 | survivant | `cached.NotificationPreferences ??= NotificationPreferencesFilter.Neve…` → `cached.NotificationPreferences = NotificationPreferencesFilter.NeverC…` |
| 142 | survivant | `settings.RingDisplay ??= new RingDisplayPreferencesDto()` → `settings.RingDisplay = new RingDisplayPreferencesDto()` |
| 144 | survivant | `settings.NotificationPreferences ??= NotificationPreferencesFilter.Ne…` → `settings.NotificationPreferences = NotificationPreferencesFilter.Neve…` |
| 158 | sans test | `$"mailbox-sender:{mailboxUserId:N}"` → `$""` |
| 165 | sans test | `cached != null` → `cached == null` |
| 166 | sans test | `{ return cached; }` → `{}` |
| 173 | sans test | `s.UserId == mailboxUserId` → `s.UserId != mailboxUserId` |
| 177 | sans test | `json is null ? null : JsonNode.Parse(json)?[SenderIdentityProperty]` → `(true?null :JsonNode.Parse(json)?[SenderIdentityProperty])` |
| 177 | sans test | `json is null ? null : JsonNode.Parse(json)?[SenderIdentityProperty]` → `(false?null :JsonNode.Parse(json)?[SenderIdentityProperty])` |
| 177 | sans test | `json is null` → `json is not null` |
| 179 | sans test | `identity != null` → `identity == null` |
| 181 | sans test | `await CacheService.SetAsync(cacheKey, identity, SettingsCacheTtl, can…` → `;` |
| 189 | sans test | `ArgumentNullException.ThrowIfNull(identity);` → `;` |
| 197 | sans test | `s.UserId == mailboxUserId` → `s.UserId != mailboxUserId` |
| 200 | sans test | `(entity is null ? null : JsonNode.Parse(entity.SettingsJson) as JsonO…` → `new JsonObject()` |
| 200 | sans test | `entity is null ? null : JsonNode.Parse(entity.SettingsJson) as JsonOb…` → `(true?null :JsonNode.Parse(entity.SettingsJson) as JsonObject)` |
| 200 | sans test | `entity is null ? null : JsonNode.Parse(entity.SettingsJson) as JsonOb…` → `(false?null :JsonNode.Parse(entity.SettingsJson) as JsonObject)` |
| 200 | sans test | `entity is null` → `entity is not null` |
| 203 | sans test | `entity is null` → `entity is not null` |
| 205 | sans test | `new UserSetting { UserId = mailboxUserId, SettingsJson = document.ToJ…` → `new UserSetting {}` |
| 214 | sans test | `{ entity.SettingsJson = document.ToJsonString(); entity.UpdatedAt = n…` → `{}` |
| 219 | sans test | `await db.SaveChangesAsync(cancellationToken);` → `;` |
| 220 | sans test | `await CacheService.RemoveAsync(MailboxSenderIdentityCacheKey(mailboxU…` → `;` |
