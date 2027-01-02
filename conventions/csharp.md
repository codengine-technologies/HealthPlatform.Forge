# conventions/csharp.md — règles apprises côté C#

> **Boucle d'auto-amélioration** (CLAUDE.md § « Conventions apprises »).
> Alimenté par `/sonar` à chaque règle corrigée **à la main** sur du code frais.
> Lu par `/develop` **avant** d'écrire du C#.
>
> Les corrections de l'auto-fixer ne comptent pas (elles sont gratuites). Seules
> les règles qu'un humain ou la forge a dû corriger manuellement entrent ici :
> ce sont celles qui coûtent un aller-retour et qu'il faut donc éviter d'emblée.
>
> **Protocole** : première correction manuelle d'une règle → nouvelle entrée,
> `Occurrences: 1`. Récidive sur du code frais → incrémenter le compteur (une
> récidive signale que ce fichier n'a pas été lu avant de coder). Ne jamais
> supprimer une entrée sans justification dans le commit.
>
> Ce fichier complète, sans le remplacer,
> [`Api/Mail/.github/instructions/dotnet-coding-rules.instructions.md`](../Api/Mail/.github/instructions/dotnet-coding-rules.instructions.md)
> — la source de vérité des règles de codage d'`api-mail`, qui reste à lire pour
> tout code C# de ce repo.

---

## CA1822 — un membre qui n'accède pas à l'état d'instance doit être `static`

**Occurrences : 5** (task-628, `/sonar` — une méthode extraite par la passe `/simplify` (`NearestAsync`) qui reçoit tout en paramètre : une méthode privée extraite se relit aussitôt pour `static`, sinon Sonar coûte une seconde analyse complète, ≈ 30 min ; task-499, `/sonar` — une méthode de harnais de test d'intégration (`ReceiveWorkBoxAsync`) qui ne lit que son paramètre et l'état statique ; task-432, `/sonar` — ×9 : des doublures de test (`FakeMailRepository.Load`, `NotAStore.Run`…) qui n'existent que pour être **nommées par réflexion** dans une pile simulée. Une méthode qui ne sert qu'à être trouvée par `GetMethod` est `static`, et sa classe aussi — un type statique ne peut pas être argument générique : passer `typeof(X)` au helper au lieu de `Method<X>()` ; task-200, task-191 — récidive sur code frais : une méthode
d'orchestration de test privée, `RaceTwoIngestionsAsync(connectionString, …)`, qui
reçoit tout en paramètre et ne lit aucun champ de la classe de test. Un helper de
test qui ne touche pas à la fixture injectée est `static` — la règle ne se limite
pas aux propriétés qui relaient une constante)

Le piège classique en test : exposer une valeur constante par une **propriété
d'instance** qui enveloppe un `private const`. La propriété n'accède à aucun
état d'instance, donc CA1822 la signale — et l'indirection n'apportait rien.

```csharp
// ❌ AVANT — propriété d'instance qui ne fait que relayer une constante
private const string Database = "mail_pooler_test";
public string DatabaseName => Database;

// ✅ APRÈS — une seule déclaration, publique
public const string DatabaseName = "mail_pooler_test";
```

**Consigne** : avant d'écrire `public X Truc => _constante;`, vérifier si la
constante ne peut pas être exposée directement. Dans une fixture de test, une
valeur fixe partagée par les tests est une `public const`, pas une propriété.
Corollaire : les sites d'appel deviennent `MaClasse.DatabaseName` et non
`_fixture.DatabaseName` — c'est le signe attendu, pas une gêne.

---

## S2068 — ne pas multiplier les littéraux de mot de passe

**Occurrences : 1** (task-200)

Les bancs de test ont des identifiants synthétiques en clair, assumés et
documentés. S2068 ne se déclenche pas sur leur existence mais sur **chaque
occurrence** : un refactor qui construit une seconde chaîne de connexion avec le
même `Password=…` crée une nouvelle issue pour zéro information ajoutée.

```csharp
// ❌ AVANT — deux littéraux pour les mêmes identifiants
const string direct = "Host=127.0.0.1;Port=5432;Username=postgres;Password=postgres";
var data = "Host=127.0.0.1;Port=6432;Username=postgres;Password=postgres" + pooling;

// ✅ APRÈS — identifiants déclarés une fois
const string credentials = "Username=postgres;Password=postgres";
const string direct = $"Host=127.0.0.1;Port=5432;{credentials}";
var data = $"Host=127.0.0.1;Port=6432;{credentials}{pooling}";
```

**Consigne** : quand une US ajoute une variante d'une chaîne de connexion
existante (autre port, autres bornes de pooling), extraire la partie
identifiants en constante **avant** de dupliquer. Vaut pour tout secret de banc
(mots de passe IMAP, clés de bypass) : une déclaration, N usages.

---

## CA1861 — pas de tableau littéral en argument d'appel

**Occurrences : 13** (task-650, `/sonar`, ×2 : `Assert.Contains(valeur, new[] { 1, 2 })` dans un test de course, seconde analyse complète ; écrire `Assert.InRange` ou `Assert.Matches` ; task-634, `/sonar` — `Assert.Equal(new[] { … }, x)` dans un test unitaire : seconde analyse complète, 16 min ; task-474 — `/sonar`, ×1 : `new { uids = new[] { 1 }, … }`, un tableau constant dans un objet anonyme posté par `PutAsJsonAsync` d'un test d'intégration ; forme hors du contrôle mécanique §Q 2b, qui ne cherche que `SequenceEqual`/`SetEquals` et `TheoryData` : hissé en `static readonly int[]` ; task-462 — `/sonar`, ×1 : `Recipients.SetEquals(new[] { "moreau@…" })` dans un `Arg.Is`, même forme, mais `SetEquals` échappait au contrôle mécanique, qui ne cherchait que `SequenceEqual` : contrôle élargi dans `agents/develop.md` §Q 2b ; task-454 — `/sonar`, ×4, la forme exacte de task-449 et task-459 : `ids.SequenceEqual(new[] { "<m7@e2e>" })` et `uids.SequenceEqual(new[] { 7u })` dans des `Arg.Is` NSubstitute de `MailHandlingServiceTests`. Le contrôle mécanique de `agents/develop.md` §Q 2b (`SequenceEqual\(new( ?\w*)?\[\]`) les aurait tous trouvés : il n'a pas été joué. **Récidive sur la lecture, pas sur la règle** — hissés en `static readonly string[]` / `uint[]` ; task-459 — `ids.SequenceEqual(new[] { "repondu@…", "autre@…" })` dans un `Arg.Is` NSubstitute, la forme exacte de task-449, attrapée par `/sonar` : contrôle mécanique ajouté à `agents/develop.md` §Q 2b ; task-449 — `new[] { "bern", "cath" }` dans un `Arg.Is(… SequenceEqual(…))` d'un test NSubstitute : un prédicat d'argument est appelé à chaque appel, la consigne vaut aussi là ; task-422 — `new[] { "Urgent", "Important", "Très urgent" }` attendu d'un `Assert.Contains` dans `FakeOpenAiTests`, test du faux fournisseur d'IA du banc écrit hors chaîne, donc sans lecture de ce fichier : hissé en `static readonly string[]` ; task-389 — `new[] { … }` et `[ … ]` passés à `Concat` dans un générateur d'exemples de test (`HprimSamples.Html`) : la consigne vaut aussi pour les données de test, deux champs `static readonly` ; task-203, task-273 — récidive sur code frais : tableaux
attendus d'un `Assert.Equal` dans un test de sollicitations ; la consigne vaut
aussi pour les attendus de test ; task-334 — `l.SequenceEqual(new[] { 2u })` dans un
`Arg.Is` NSubstitute, réécrit en `l.Count == 1 && l[0] == 2u` ; task-385 — `new float[] { 0.1f, 0.2f }` passé à `new Embedding<float>(…)` dans un faux
générateur, hissé en `static readonly float[]`)

Un tableau littéral passé en argument est **réalloué à chaque appel**. Le motif
apparaît naturellement quand on préfixe des segments de chemin ou qu'on
construit une liste courte « à la volée » — y compris dans du code de test, où
l'analyseur ne fait pas de remise.

```csharp
// ❌ AVANT — le préfixe est réalloué à chaque résolution
internal static string? TryResolveAppHostFile(params string[] segments)
    => TryResolveRepoFile([.. new[] { "src", "AppHost" }.Concat(segments)]);

// ✅ APRÈS — préfixe déclaré une fois, et l'appel se lit mieux
private static readonly string[] AppHostSegments = ["src", "AppHost"];

internal static string? TryResolveAppHostFile(params string[] segments)
    => TryResolveRepoFile([.. AppHostSegments, .. segments]);
```

**Consigne** : dès qu'un tableau littéral (`["a", "b"]` ou `new[] { … }`) apparaît
**dans un argument**, le hisser en `private static readonly`. Bonus de lisibilité
en C# 12 : deux spreads valent mieux qu'un `Concat`.

---

## xUnit1004 — `Skip` littéral : seulement pour marquer un défaut figé, jamais pour faire taire un test

**Occurrences : 1** (task-438 — `/sonar` a relevé le `Skip` posé sur `Semantic_MoreMatchesThanTheWindow_KeepsTheMostRecentMails`,
un test qui figeait le défaut R3. `/sonar` l'a d'abord retiré, ce qui remettait au vert un test qui affirme le défaut ; `/review`
l'a remis : la DoD de task-438 exige la marque, et celle de task-439 exige que le test soit réécrit, pas supprimé)

Deux cas, deux réponses :
- un test **vert et juste** qu'on veut faire taire (lent, fragile, gênant) : jamais de `Skip`. On le corrige, ou on le
  supprime en le disant dans le commit ;
- un test qui **affirme un défaut** qu'une task doit corriger : il porte la marque de cette task (`Skip` citant la task, ou
  la marque de `SearchReferenceQueries` pour la recherche), et la task la retire en le réécrivant. L'issue xUnit1004
  est alors **connue et assumée** : elle est écrite dans le `## Sonar log` et la PR, avec la task qui la résorbe.

**Consigne** : avant de poser un `Skip`, nommer le cas. Pour un défaut figé, le préférer à un marquage conditionnel
(`TheoryDataRow.Skip` sous variable d'environnement, comme le corpus de référence), que Sonar ne relève pas. `/sonar` ne
retire jamais un `Skip` qui cite une task : il le consigne comme issue assumée.

---

## CA1859 — type concret plutôt qu'interface pour un helper local

**Occurrences : 24** (task-648 — `/sonar`, helper de test `ReplyInTheThreadAsync` déclaré `Task` pour rendre le `Task<HttpResponseMessage>` de `SucceedAsync` : même variante ; task-644 — `/sonar`, ×2, helpers de test écrits par task-640 : un paramètre `IReadOnlyList` dont tous les appelants passent un tableau, et un helper d'assertion NSubstitute déclaré `Task` pour rendre un `Task<IList<…>>` ; task-537 — `/sonar`, helper de test `Entries(source, archive)` déclaré `IEnumerable<(string Name, string Xml)>` pour rendre la `List` qu'il remplit : la variante « le helper privé rend le type de ce qu'il construit », sur un garde de données e2e ; task-472 — `/sonar`, helper de test en expression `OpenSessionAsync` déclaré `Task` pour rendre le `Task<IImapClientWrapper>` de `GetOrCreateImapClientAsync` : la variante « on ne masque pas un `Task<T>` derrière un `Task` », récidive sur un helper de harnais écrit pendant une reprise ; task-470 — `/sonar`, `FindItem(IReadOnlySet<string> group)` de `HtmlDepthEstimator`, méthode privée dont l'unique appelant passe un `HashSet<string>` : la variante task-353/task-454, « un paramètre de helper privé prend le type de ce que ses appelants ont déjà en main » ; task-532 — `/sonar`, helper de test en expression `ForgottenTreeAsync` déclaré `Task` pour rendre le `Task<bool>` de `Received(n).RemoveAsync(…)` : la variante task-340/task-399, « on ne masque pas un `Task<T>` derrière un `Task` », récidive sur un helper d'assertion NSubstitute ; task-454 — `/sonar`, un relais privé `PublishAsync(IReadOnlyList<HandlingTarget> targets, …)` de `MailHandlingService` dont tous les appelants passent une `List` (ou `[target]`) : la variante task-353/task-397, « un paramètre de helper privé prend le type de ce que ses appelants ont déjà en main » ; task-438 — `/sonar`, ×3, helpers de test du corpus de référence de la recherche : `Words(text) => Normalize(text).Split(…)` déclaré `IEnumerable<string>` pour rendre le `string[]` de `Split`, et deux fabriques `Both`/`Only` déclarées `IReadOnlyDictionary` pour rendre le `Dictionary` qu'elles construisent. Toujours la même variante : le helper privé en expression rend le type de ce qu'il calcule ; task-432 — `/sonar`, ×2, helpers de test : `Method<T>(name) => typeof(T).GetMethod(name)!` déclaré `MethodBase` pour rendre le `MethodInfo` de `GetMethod`, et `Read()` déclaré `IEnumerable<MethodBase?>` pour rendre un tableau. Même variante encore : le helper en expression rend le type de ce qu'il calcule ; task-426 — `/sonar`, helper de test : `RegistryCommands.Matching` déclaré `IReadOnlyList<string>` pour rendre le `List<string>` de `ToList()`. Même variante que task-340 et task-332 : un helper privé en expression rend le type de ce qu'il construit ; task-407 — **récidive à l'identique de task-399** : un nouveau relais privé `TransmitAsync` déclaré `Task` alors qu'il rend le `Task<string>` de `SmtpClient.SendAsync`, relevé par `/sonar`. Le même nom de méthode et la même faute à un mois d'écart : ce fichier n'avait pas été relu avant de coder ; task-405 — `UnmarkedController.Delete` du test d'architecture déclaré `IActionResult` pour rendre un `NoContentResult`, relevé par `/sonar` ; task-399 — douzième, relevée par `/sonar` : un relais privé `TransmitAsync` déclaré `Task` alors que ses deux branches rendent le `Task<string>` de `SmtpClient.SendAsync` — la variante task-299/task-340, « on ne masque pas un `Task<T>` derrière un `Task` » ; task-398 — onzième, relevée par `/sonar`, **introduite par la passe `/simplify`** : un champ `public static readonly IReadOnlySet<string> Switches` rendu `private` sur recommandation de revue. Public, le type d'interface était un contrat ; privé, il ne l'est plus et CA1859 réclame le `HashSet<string>` construit. **Restreindre la visibilité d'un membre, c'est aussi revenir à son type concret.** task-397 — dixième, relevée par `/sonar` : `StoreAsync(…, IReadOnlyCollection<(string Key, byte[] Bytes)> entries, …)`, helper privé dont les deux appelants passent une `List` ; même variante que task-353, écrite large en réécrivant la classe. task-332 — neuvième, relevée par `/sonar` : un helper privé de test d'intégration `PlatformConnectionStrings()` déclaré `IServerConnectionStrings` alors qu'il construit un `PlatformRoutes` ; même cas que la huitième, un helper en expression rend le type de ce qu'il construit. task-340 — huitième, relevée par `/sonar` : un helper de test `DeleteFolderAsync` déclaré `Task` alors qu'il rend le `Task<int>` d'`ExecuteDeleteAsync` ; un helper en expression rend le type de ce qu'il renvoie. task-203, task-289, task-299, task-188, task-345, task-353, task-354 — septième récidive, relevée par `/sonar` : un helper privé de test `MssanteRefusal()` déclaré `Exception` alors qu'il ne construit qu'une `SmtpProtocolException` — le réflexe « type large pour une fabrique d'exception de test » ; écrire le type construit. Sixième récidive.
Variante task-353 : un helper privé `PurgeVanishedMailsAsync(folder, IReadOnlyCollection<uint>)`
dont les deux appelants passent un `uint[]` — écrit « large » par réflexe pendant la passe
`/simplify`, comme sur task-289 : **un paramètre de helper privé prend le type de ce que ses
appelants ont déjà en main**.
Variante task-345 : un helper privé `ArrayOf(JsonElement, …)` déclaré
`IEnumerable<JsonElement>` pour unifier `EnumerateArray()` et un repli vide — le type
concret est ici `JsonElement[]` (`[.. array.EnumerateArray()] : []`).
Variante task-299 : une méthode privée `async`-sans-`await` qui **rendait
directement** la tâche concrète d'un appelé (`Task<bool>` du cache) sous un type
déclaré `Task`. La consigne vaut donc aussi pour le **relais d'une tâche** : soit
on déclare le type concret, soit on `await` — mais on ne masque pas un `Task<T>`
derrière un `Task`. Variante task-188, **dans un test** : une variable locale
typée par l'interface pour *documenter* que le conteneur sert ce contrat. Le
commentaire porte cette intention aussi bien, et gratuitement — la règle frappe
les locales de test exactement comme celles de production.)

**Occurrences (historique) : 2** (task-203, task-289 — récidive sur du code frais, et
c'est la **passe qualité `/simplify` elle-même** qui l'a introduite : une revue
a proposé `IReadOnlyList<string>` au motif que « le helper ne mute rien », ce
qui est vrai mais hors sujet. Le paramètre d'un helper **privé** dont l'unique
appelant construit déjà un `List<string>` n'a rien à abstraire. Leçon : la
consigne ci-dessous vaut **aussi contre une recommandation de revue**, et vaut
pour les **paramètres**, pas seulement les valeurs de retour.)

Renvoyer une interface depuis une fabrique **privée** dont tous les appelants
sont dans le même fichier fait payer un appel virtuel sans rien abstraire.
L'analyseur le signale, et le type concret révèle souvent une information que
l'interface masquait — ici que l'objet est **jetable**.

```csharp
// ❌ AVANT — ILogger cache le fait que l'objet doit être libéré
private static ILogger LoggerFrom(string? level) => new LoggerConfiguration()…CreateLogger();
var logger = LoggerFrom("Information");        // fuite silencieuse

// ✅ APRÈS — type concret, et le `using` devient évident
private static Logger LoggerFrom(string? level) => new LoggerConfiguration()…CreateLogger();
using var logger = LoggerFrom("Information");
```

**Consigne** : un helper `private` rend — et **reçoit** — le **type concret**,
pas l'abstraction. On n'introduit une interface que lorsqu'un second
implémenteur existe, ou que le type traverse une frontière publique. Vérifier au
passage si ce type concret est `IDisposable` : c'est fréquent, et l'interface le
dissimulait. `using Serilog.Core;` est nécessaire pour `Logger` (`Serilog` seul
ne suffit pas).

**Ne pas confondre avec l'immuabilité.** « Ce helper ne mute pas son argument »
n'est pas une raison de prendre `IReadOnlyList<T>` : sur un helper privé, cette
garantie se lit dans les cinq lignes du corps, et l'interface la paie d'un appel
virtuel. `IReadOnlyList<T>` se justifie sur une API **publique**, où l'appelant
ne voit pas le corps.

---

## S1135 — le mot « TODO » dans une prose n'est pas un TODO

**Occurrences : 1** (task-283)

Citer une task en attente sous sa forme de fichier (`onhold/todo-task-171`)
place le mot-clé **TODO** dans un commentaire. S1135 le relève et demande de
« terminer la tâche associée » — alors que la phrase documente précisément un
choix de **ne pas** faire quelque chose maintenant.

```csharp
// ❌ AVANT — le nom de fichier de la task porte le mot-clé
/// L'ADR backend-pull (<c>onhold/todo-task-171</c>) le supprimera.

// ✅ APRÈS — même information, sans déclencheur
/// L'ADR backend-pull (task-171, en attente) le supprimera.
```

**Consigne** : dans un commentaire ou un doc XML, citer une task par son
**numéro** (`task-171`), jamais par son nom de fichier `todo-*` / `wip-*`. Le
préfixe de cycle de vie n'apporte rien au lecteur du code — il change au fil
du temps, et `todo-` fabrique un faux positif. Vaut aussi pour `FIXME` et
`HACK` cités entre guillemets.

---

## CA1869 — `JsonSerializerOptions` se construit une fois, pas à chaque appel

**Occurrences : 3** (task-283 ; task-295, entrée suivante ; task-339 — `ReadTagViewAsync` d'un helper de
test HTTP, écrit APRÈS lecture de ce fichier : la consigne était lue, pas appliquée au moment d'écrire
un `Deserialize` « vite fait ». Réflexe : chercher `new JsonSerializerOptions(` dans son diff avant de
commiter.)

Écrit sans y penser dans un helper de test qui désérialise à chaque cas :
l'objet est coûteux à construire et conçu pour être **mis en cache et
partagé**. La règle vaut autant en test qu'en production — un helper appelé par
N tests, c'est N instances.

```csharp
// ❌ AVANT — une instance par désérialisation
return JsonSerializer.Deserialize<ProblemDetails>(
    json, new JsonSerializerOptions(JsonSerializerDefaults.Web))!;

// ✅ APRÈS — une déclaration, N usages
private static readonly JsonSerializerOptions ProblemJson = new(JsonSerializerDefaults.Web);
...
return JsonSerializer.Deserialize<ProblemDetails>(json, ProblemJson)!;
```

**Consigne** : dès qu'un `new JsonSerializerOptions(...)` apparaît **dans un
argument d'appel**, le hisser en `private static readonly`. Même réflexe que
CA1861 pour les tableaux littéraux : ce qui est constant au fil des appels se
déclare une fois.

---

## S3267 — une boucle qui ne fait que chercher s'écrit avec `Contains`/`Any`

**Occurrences : 5** (task-456 reprise 5, 2026-11-17 — **récidive sur du code frais** : `GetTagFoldersAsync`, une boucle sur `SystemTagRule.All` qui ne garde que les tags portant un message, `foreach … if (tag is not null && counts.TryGetValue(…)) folders.Add(…)`, s'écrit `Select(…).Where(…).Select(…).ToList()` ; écrite en reprise sans relire ce fichier ; task-389 — variante itérateur : `foreach … if (pred) yield return x` s'écrit `foreach (var x in source.Where(pred)) yield return x` ; task-184, task-342 — variante : une boucle qui **filtre**,
`foreach … if (pred) list.Add(x.Uid)`, s'écrit `Where(pred).Select(…).ToList()` ;
task-325 — **récidive sur du code frais**, écrite pendant la passe `/simplify` elle-même :
une boucle qui **cherche et rend** l'élément, `foreach (var k in Enum.GetValues<T>()) if (…) return k;`,
s'écrit `FirstOrDefault`. Piège sur un enum : `FirstOrDefault` rend la **première valeur**
quand rien ne correspond, pas une absence ; projeter d'abord en `T?`
(`.Select(k => (T?)k).FirstOrDefault(…)`), puis `if (kind is { } found)`)

Écrit sans y penser dans un helper d'appartenance : un `foreach` sur un tableau
de constantes, un `if` de comparaison, un `return true`. La forme explicite
n'ajoute rien et **répète la règle de comparaison** — ici l'insensibilité à la
casse — à chaque ajout d'entrée dans le tableau.

```csharp
// ❌ AVANT — huit lignes pour une appartenance
private static bool IsSensitiveQueryKey(string key)
{
    foreach (var sensitive in SensitiveQueryKeys)
    {
        if (string.Equals(key, sensitive, StringComparison.OrdinalIgnoreCase))
            return true;
    }
    return false;
}

// ✅ APRÈS — le comparateur porte la règle, une fois
private static bool IsSensitiveQueryKey(string key) =>
    SensitiveQueryKeys.Contains(key, StringComparer.OrdinalIgnoreCase);
```

**Consigne** : une boucle dont le corps se réduit à `if (…) return true;` est une
appartenance — écrire `Contains` (avec un `StringComparer` quand la comparaison
n'est pas ordinale stricte) ou `Any`. Attention au couple : `StringComparison`
dans `string.Equals`, mais `StringComparer` dans `Contains`.

---

## S125 — une prose qui « ressemble à du code » est signalée comme code commenté

**Occurrences : 52** (task-642 — ×1 « Lignes 0-1 : le corps ; 2-3 : … » : une énumération en commentaire de test. Le contrôle §Q 2b l'a rendue avant le commit, elle est passée quand même, et la revue l'a relevée : une ligne rendue par le contrôle se réécrit tout de suite ; task-585 — ×1 « …deux documents vivants la portent ; aucun… » dans un commentaire d'un test d'intégration, attrapé par le contrôle mécanique §Q 2b avant le premier commit, réécrit avec un point ; task-472 — ×19 « … ; … » dans des commentaires du drain du journal, du registre des connexions de fond, de la recherche de patients, de la migration et de cinq tests, attrapés par le contrôle mécanique §Q 2b avant le premier commit, réécrits avec une virgule ; task-474 — ×1 « …validé par MailSendRules ; absent… » dans un commentaire de `SmtpService`, attrapé par le contrôle mécanique §Q 2b avant le push, réécrit avec une virgule ; task-510 — ×1 « …est en UTC ; une date seule… » dans un commentaire de `MessageFilters` (api-mcp), attrapé par le contrôle mécanique §Q 2b avant le commit, réécrit en deux phrases ; task-511 — ×1 « …par la route des en-têtes ; l'objet… » dans un commentaire d'`ApiMailContracts` (api-mcp), attrapé par le contrôle mécanique §Q 2b avant le commit, réécrit avec une virgule ; task-512 — ×1 « …jamais « aucun résultat » ; un 400… » dans un commentaire de `ToolErrors` d'api-mcp, attrapé par le contrôle mécanique §Q 2b avant le commit, réécrit avec une virgule ; task-508 — ×4 « …personne réelle ; seul le canal… » dans un commentaire d'`AuditService` et trois commentaires de test d'intégration, attrapés par le contrôle mécanique §Q 2b avant le push, réécrits avec une virgule ; task-494 — ×1 « …ne le montre pas ; le compteur… » dans un commentaire de test d'intégration neuf, attrapé par le contrôle mécanique avant le commit ; task-479, reprise 3 — ×2 « …ne fait rien fuir ; du contenu… » dans un commentaire de test unitaire, attrapés par le contrôle mécanique avant le commit ; task-479, reprise 1 — ×1 « …le HTML à défaut ; ni Message-ID… » dans un commentaire de test unitaire neuf, attrapé par le contrôle mécanique avant le commit ; task-479 — ×1 « …par l'assistant ; chaque trace… » dans un commentaire de test d'intégration, attrapé par le contrôle mécanique §Q 2b avant le push, réécrit en deux phrases ; task-495 — ×3 « …qui l'a écrit ; un message envoyé… » dans `ConversationService` et deux dans un commentaire de test d'intégration, attrapés par le contrôle mécanique §Q 2b avant le commit, réécrits en phrases ; task-493, `/sonar` — ×1 « …des messages RECUS ; sans cela… » dans `MailRepository`, venu du correctif « conversation qui reste dans son dossier » du 2026-11-20 (`6bd1a610`), passé hors du contrôle mécanique ; task-493, reprise 1 — ×1 « …comme pour le message ; le plus récent… » dans un commentaire de test d'intégration, attrapé par le contrôle mécanique avant le commit ; task-493 — ×1 « …geste réussi ; un refus… » dans un commentaire du contrôleur de traitement, attrapé par le contrôle mécanique §Q 2b avant le commit, réécrit en deux phrases ; task-462, `/sonar` — ×1 dans `MailRepository`, venu du correctif « boîte de Virginie » commité directement sur `develop`, hors chaîne : le contrôle mécanique n'avait pas été joué ; task-462, reprise 4 — ×1, attrapé avant le commit ; task-462, reprise 3 — ×8, attrapés avant le commit ; task-462, reprise 2 — ×3 de plus, attrapés avant le commit ; task-462, reprise 1 — ×3 de plus, dans des commentaires de tests d'intégration et d'une interface neuve, attrapés par le contrôle mécanique §Q 2b avant le commit ; task-462 — ×4 « … ; … » dans des commentaires du service de rappel et de ses tests, attrapés par le contrôle mécanique §Q 2b avant le commit d'api-mail, réécrits en phrases ; task-489 — ×1 « …avant l'AppHost ; absent, le… » dans un commentaire de l'AppHost, attrapé par le contrôle mécanique §Q 2b avant le commit, réécrit en deux phrases ; task-459, reprise 1 — ×1 dans un commentaire de test neuf, attrapé par le contrôle mécanique avant le commit ; task-459 — ×7 « … ; … » dans des commentaires de la règle « répondu », du dépôt et d'un test, attrapés par le contrôle mécanique §Q 2b joué **avant** le premier commit d'api-mail, réécrits avec une virgule ou un point ; task-465, reprise du 2026-11-12 — ×3 de plus dans des commentaires de tests écrits **le jour même où ce compteur avait été incrémenté**, attrapés par le contrôle mécanique avant le commit. Le contrôle fait son travail ; l'habitude « espace + point-virgule » du français ne se corrige pas à la lecture, seulement à la commande ; task-465 — ×4 « … ; … » dans un commentaire du service de mesure de charge et trois commentaires de tests, attrapés par le contrôle mécanique §Q 2b joué avant le commit, réécrits avec une virgule ; task-423 — ×2 « …is down ; a route… » (middleware) et « …au-dessus ; une panne… » (client du registre), attrapés par le contrôle mécanique §Q 2b mais **après** le commit de la fonctionnalité, comme task-326 : le contrôle avait été remis à la passe qualité au lieu d'être joué avant `git commit`. Corrigés dans le commit de la passe qualité, avant le push ; task-419 — ×2 « … ; … » dans un commentaire de l'enregistrement DI et du relais SSE, attrapés par le contrôle mécanique §Q 2b avant le push ; task-409 — ×7 « … ; … » dans des commentaires du parseur FHIR, du préremplissage et de quatre tests, attrapés par le contrôle mécanique §Q 2b joué avant le commit et réécrits en phrases ; task-405 — « …la personne réelle ; aucune pour un acte système » dans un commentaire du lecteur du journal, attrapé par le contrôle mécanique §Q 2b joué cette fois avant le commit ; task-404 — « …de task-230 ; c'est désormais… » dans un commentaire de test du domaine, attrapé par le contrôle mécanique §Q 2b joué pendant `/sonar` : il n'avait pas été joué par `/develop`, voir S4457 ; task-400 — « …tenants neufs ; les gestes portent… » dans un commentaire de test d'intégration, attrapé par le contrôle mécanique §Q 2b avant le commit ; task-399 — ×2 « …ne l'a pas relue ; au-delà… » dans un commentaire de test d'intégration, attrapés par le contrôle mécanique §Q 2b avant le commit ; task-374 — « …aucune autre boîte ; le voir… » dans un commentaire de test du seed e2e, attrapé par le contrôle mécanique §Q 2b avant le commit ; task-326, 2ᵉ fois — « …qui le consomme ; les services… » dans le commentaire de tête d'`ImapServiceDependencies.cs`, attrapé par le contrôle §Q 2b mais **après** le commit : le contrôle et le `git commit` étaient enchaînés dans la même commande, sans arrêt sur résultat. Le contrôle se lit AVANT de committer, pas dans la même commande ; task-326 — « …qu'en Development ; un déploiement… » dans un commentaire de l'AppHost, attrapé par le contrôle mécanique §Q 2b avant le push ; task-340 — ×5 « … ; » en fin de proposition (contrôleur, MdnService, deux tests), dont un commentaire déplacé tel quel, attrapés par le contrôle mécanique §Q 2b avant la passe qualité ; task-334 — ×3, « …throws "Host is null" ; task-334 — … » et « par défaut ; WireExisting… », attrapées par le contrôle mécanique §Q 2b avant la passe qualité ; task-354 — « …would demand a registry ; » dans un commentaire d'un banc d'intégration, attrapé par le contrôle mécanique §Q 2b avant le commit ; task-344 — ×2 dans l'extension « reprise des étiquetages IA », attrapées par le contrôle mécanique avant le commit ; task-348 — deux commentaires « … public ; c'est … », « … Toxiproxy ; with », attrapés par le contrôle mécanique lancé pendant `/sonar` ; task-184, task-292, task-188, task-322, task-171, task-342, task-191, task-330,
task-331 — neuvième, **attrapée par le contrôle mécanique avant le commit**, comme prévu : « …pas
l'objet ; le parcours… » au milieu d'un commentaire du seed e2e. Le contrôle marche. Le réflexe
d'écriture, lui, ne tient toujours pas : en français, l'espace avant le point-virgule est la
typographie normale, donc la faute vient naturellement. Écrire un point. —
huitième récidive : « …est INDISPONIBLE (503) ; » en fin de ligne d'un commentaire d'intention
de `SmtpService`, alors que le contrôle `git diff | grep -E "^\+\s*//.* ;"` ci-dessous aurait
rendu deux lignes. Le contrôle n'a pas été joué avant le commit : il fait désormais partie de la
passe qualité de `/develop`, au même titre que le build —
septième récidive : « The rule addresses a sender retiring the document it sent ; »
et « …kept this reading from having any effect ; the fix », deux « espace +
point-virgule » dans un commentaire d'intention ajouté au-dessus d'une méthode
existante. Réécrits avec une virgule et une conjonction. Le réflexe à prendre
avant de committer : `git diff | grep -E "^\+\s*//.* ;"` doit rester vide —
sixième récidive : « the first role gives profession, specialty and structure ; »,
un point-virgule en fin de ligne dans un commentaire d'intention. Cinquième
récidive sur code frais. Variante task-171 : deux commentaires d'intention en anglais
« « online » means a PSC token is obtainable through the proxy ; the token itself is
resolved at authentication time » — guillemets typographiques, point-virgule et
verbe technique suffisent. Reformulés en prose française sans ponctuation de code.
Quatrième récidive sur
code frais. Variante task-322 : une **condition entre accents graves** citée dans un
commentaire d'intention — `` `if (mail.Content == null) …` `` — pour désigner le
comportement d'un client. Un fragment conditionnel avec parenthèses et opérateur
suffit à déclencher la règle ; le paraphraser en français (« ils ne rechargent le
contenu que s'il manque ») porte la même information.) Historique : troisième récidive sur code
frais. Variante task-188 : une **liste à puces** `//   • …` dans un commentaire
d'intention, dont chaque item se terminait par `;` et portait des identifiants
entre accents graves. La puce, l'indentation et le point-virgule réunis suffisent
— la règle n'a pas besoin d'un vrai fragment de C#.)

Un commentaire d'intention parfaitement légitime a été relevé comme du code mis
en commentaire, uniquement à cause de sa **ponctuation** : un point-virgule en
fin de proposition, au milieu d'une phrase anglaise.

```csharp
// ❌ AVANT — le `;` en fin de ligne suffit à déclencher la règle
// raw path is still what routing and the skip/debug predicates see;
// only what reaches a sink is masked.

// ✅ APRÈS — même information, ponctuation de prose
// Routing and the skip/debug predicates keep reading the raw path, because
// only what reaches a sink needs masking.
```

**Consigne** : dans un commentaire, éviter le point-virgule en fin de ligne, les
fins de ligne en `)` ou `}`, **et les listes à puces indentées**. Écrire des
phrases. Le coût est nul et cela évite une issue qu'on est ensuite tenté
d'« accepter », ce qui use la crédibilité des exemptions.

---

## S3604 — pas d'initialiseur de membre qui ne fait que copier un paramètre de constructeur primaire

**Occurrences : 4** (task-486 /sonar — `SentId { get; } = sentId`, `Parent { get; } = parent` dans la classe privée `Reply` de `MailReplySummaries` (code de task-459, new code) : écrire `=> sentId` ; task-405 — `Action { get; } = action`, `Actions { get; } = actions`, `Reason { get; } = reason` sur les attributs d'audit à constructeur primaire, relevés par `/sonar` : écrire `=> action` ; task-326 — `_hostEnvironment = hostEnvironment` ajouté à côté d'un `_configuration = configuration`
préexistant dans `TestBypassAuthenticationHandler`, en imitant le voisin ; corrigé en utilisant les deux paramètres
directement. Le motif voisin n'excuse pas : on le retire avec le sien ; task-292, ×2 dans le même run)

Avec un **constructeur primaire**, un champ initialisé depuis un paramètre
(`private readonly AuditOptions _options = options.Value;`) est signalé :
l'analyseur lit « tous les constructeurs affectent le membre », donc
l'initialiseur est redondant. Le motif apparaît naturellement quand on ajoute
un paramètre optionnel avec repli (`backlog ?? new AuditBacklog()`).

```csharp
// ❌ AVANT — champ recopié depuis le paramètre primaire
public sealed class RedisAuditSpillStore(IOptions<AuditOptions> options)
{
    private readonly AuditOptions _options = options.Value;
    private int MaxSpillLength => _options.SpillMaxLength;
}

// ✅ APRÈS — le paramètre primaire est capturé, on le lit directement
public sealed class RedisAuditSpillStore(IOptions<AuditOptions> options)
{
    private int MaxSpillLength => options.Value.SpillMaxLength;
}
```

**Consigne** : dans une classe à constructeur primaire, **lire le paramètre**
capturé plutôt que le recopier dans un champ. Et un repli `?? new X()` sur un
paramètre optionnel est le signe qu'il devrait être **obligatoire** : rendre le
paramètre requis et passer l'instance explicitement dans les tests (c'est ce qui
porte l'invariant « une instance par processus » au compilateur).

---

## CA1869 — une seule instance de `JsonSerializerOptions`, jamais une par appel

**Occurrences : 1** (task-295 — corrigée sur du new code de task-292 : deux
appels `JsonSerializer.Serialize` / `Deserialize` dans un test de charge utile)

`JsonSerializerOptions` construit sa **cache de métadonnées de contrat** à la
première sérialisation d'un type. Une instance neuve à chaque appel la
reconstruit intégralement — le coût est invisible en test unitaire, réel sur un
chemin chaud. La règle se déclenche sur `new JsonSerializerOptions { … }` passé
directement en argument.

```csharp
// ❌ AVANT — deux instances, deux caches, et deux endroits où la convention peut diverger
var json = JsonSerializer.Serialize(trace, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase });
var back = JsonSerializer.Deserialize<MssAuditTrace>(json, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase })!;

// ✅ APRÈS — une instance partagée, et la symétrie garantie par construction
private static readonly JsonSerializerOptions CamelCase =
    new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

var json = JsonSerializer.Serialize(trace, CamelCase);
var back = JsonSerializer.Deserialize<MssAuditTrace>(json, CamelCase)!;
```

**Consigne** : ne jamais écrire `new JsonSerializerOptions { … }` dans un
argument. Déclarer un `private static readonly JsonSerializerOptions` nommé par
sa convention (`CamelCase`, `Indented`…) et le réutiliser. Vaut **aussi dans les
tests** — l'analyseur ne fait pas de remise, et un aller-retour
sérialise/désérialise qui partage l'instance ne peut pas diverger sur la
convention de nommage.

---

## S3604 — un constructeur primaire n'accepte pas d'initialiseur de champ

**Occurrences : 7** (task-473 /sonar — **récidive sur du code frais**, variante du **point d'injection de test** :
`internal TimeProvider Clock { get; init; } = TimeProvider.System;` (`MdnService`) et
`internal Func<SmtpClient> NewClient { get; init; } = …` (`SmtpConnectionFactory`), deux classes à constructeur primaire.
Correctif : un champ nullable sans initialiseur et le repli à la lecture,
`internal TimeProvider Clock { get => _clock ?? TimeProvider.System; init => _clock = value; }` ; les classes à constructeur
classique (`ImapFolderService`, `MailExportService`) ne sont pas signalées ; task-487 /sonar — **récidive sur du code frais** : la classe privée `Texts(List<Bubble> bubbles)`
de `ConversationService`, écrite par la reprise 2, initialisait `_read = []` et `_indexes = bubbles.Select(…)` en champ ;
constructeur explicite. Un helper **privé imbriqué** n'échappe pas à la règle ; task-432 — `SqlCallSiteResolver` : deux `ConcurrentDictionary` initialisés en champ d'une classe à constructeur primaire, **avec un second constructeur chaîné** `: this(CurrentStack)`. Le chaînage ne protège pas : constructeurs classiques ; task-386 — `InProcessAnnuaireQuotaGate` (`Lock`, `_window = -1`) et `RedisAnnuaireQuotaGate` (`_fallback = new(options, timeProvider)`) : la 9.9 relève tout initialiseur de champ d'une classe à constructeur primaire, même `new Lock()` ; constructeurs classiques ; task-342, relevé par le `/sonar` de task-325 — `private readonly TimeProvider clock =
timeProvider ?? TimeProvider.System;` dans `ImapService` et `OfflineMailDataProvider` : un **défaut de repli**
sur un paramètre optionnel est aussi un initialiseur. Correctif sans constructeur explicite quand la valeur ne
coûte rien à recalculer : une propriété `private TimeProvider Clock => timeProvider ?? TimeProvider.System;` ;
task-297, task-343 — **récidive sur du code frais**, ×3 : `InMemoryAiConversationStorage`.
Variante task-343 : l'initialiseur ne dérivait d'**aucun** paramètre — `private readonly object _gate = new();`,
`private readonly Dictionary<…> _entries = [];` — et il a été signalé quand même, parce que la classe avait un
constructeur primaire. Idem pour une propriété `Stored { get; } = stored;` d'une classe interne à
constructeur primaire : un **record positionnel** la remplace sans initialiseur. Seuls les titres de
ce fichier avaient été lus avant d'écrire : la règle vaut pour **tout** initialiseur de membre
d'instance, dès qu'il y a un constructeur primaire)

Le motif se forme naturellement quand on veut **capturer une fois** une valeur
de configuration dans une classe à constructeur primaire : on déclare un champ
`readonly` initialisé depuis un paramètre du constructeur primaire. Sonar lit
alors « initialiseur de membre redondant, tous les constructeurs affectent déjà
ce membre » et ouvre un finding sur du code frais.

```csharp
// ❌ AVANT — l'initialiseur de champ dans une classe à constructeur primaire
public sealed class SizeBoundedCacheService(
    IResilientCacheService inner,
    IOptions<CacheOptions> options,
    ILogger<SizeBoundedCacheService> logger) : IResilientCacheService
{
    private readonly int _maxEntryBytes = options.Value.MaxEntryBytes;   // S3604

// ✅ APRÈS — constructeur explicite, et l'intention devient lisible
public sealed class SizeBoundedCacheService : IResilientCacheService
{
    private readonly IResilientCacheService _inner;
    private readonly int _maxEntryBytes;

    public SizeBoundedCacheService(
        IResilientCacheService inner, IOptions<CacheOptions> options, ILogger<…> logger)
    {
        _inner = inner;
        _maxEntryBytes = options.Value.MaxEntryBytes;
    }
```

**Consigne** : le constructeur primaire est parfait tant qu'on **consomme
directement** ses paramètres dans les corps de méthode (`inner.GetAsync(…)`).
Dès qu'il faut **dériver et retenir** une valeur — lire un `IOptions`, calculer
une borne, résoudre un chemin —, écrire un **constructeur explicite**. Ne pas
« corriger » en relisant `options.Value` à chaque appel : sur un chemin chaud
c'est payer à chaque passage une valeur qui ne bouge pas, et c'est justement ce
que la capture évitait.


---

## S1854 — une affectation qu'on écrase aussitôt est morte, même si elle « documente »

**Occurrences : 1** (task-299)

Le piège vient d'une **passe de simplification**. Le code créait la ligne puis
la relisait pour absorber une course perdue entre réplicas :

```csharp
var row = await EnsureAccountRowAsync(db, subject, ct);   // ← morte
await SaveIdempotentAsync(db, ct);
row = await db.Accounts.FirstAsync(a => a.Subject == subject, ct);
```

La première affectation ne sert à rien : la relecture est **systématique**, pas
conditionnelle. On l'avait gardée parce qu'elle « se lisait bien » — ce qui est
exactement ce que le commentaire doit faire, pas la variable.

**Consigne** : quand une relecture suit inconditionnellement une écriture, ne pas
capturer le résultat de l'écriture. Si le lecteur a besoin de comprendre pourquoi
on relit, c'est un commentaire qu'il faut, pas une variable morte.

---

## S6966 — dans une méthode `async`, l'écriture d'un flux est `await …WriteAsync`

**Occurrences : 3** (task-472 — `/sonar`, variante sémaphore : `entry.UsageLock.Wait(0, ct)` dans la méthode `async` `CloseEntryAsync` du registre des connexions de fond. Même un essai sans attente (`Wait(0)`) s'écrit `await …WaitAsync(0, ct)` dans une méthode `async` ; task-470 — `/sonar`, **récidive à l'identique** : `copy.Write(buffer, 0, read)` dans `OutgoingMailService.ReadBoundedAsync`, une seconde lecture bornée écrite sur le modèle de celle de task-474 sans relire cette entrée ; task-474 — `/sonar` : `bounded.Write(buffer, 0, read)` dans la boucle de lecture bornée de
`VCardService.ReadBoundedAsync`, à côté d'un `ReadAsync` attendu)

**Consigne** : dans une méthode `async`, un appel synchrone qui a sa forme asynchrone (`Write`, `Flush`, `Read`, `SemaphoreSlim.Wait`, même `Wait(0)`,
`CopyTo`, `ReadToEnd`) prend la forme `await …Async(…, cancellationToken)`. Pour un tampon partiel :
`await stream.WriteAsync(buffer.AsMemory(0, read), cancellationToken)`.

---

## S4457 — la validation des arguments se fait hors du corps `async`

**Occurrences : 11** (task-472 — `BackgroundImapConnectionRegistry.CloseAsync` et `BackgroundSyncManager.CloseBackgroundConnectionsOfAsync` : `ThrowIfNullOrWhiteSpace` en tête de méthodes `async` publiques écrites ce jour, attrapés par le contrôle mécanique §Q 2b avant le commit — scindées en enveloppe synchrone + cœur `async` privé ; task-465 — `PostgresMailboxLoadStore.ReadFactsAsync` et `SaveAsync` : `ThrowIfNull` en tête de deux méthodes `async` publiques écrites ce jour, attrapés par le contrôle mécanique §Q 2b avant le commit — scindées en enveloppe synchrone + `…CoreAsync` ; task-409 — `MailboxPrefillService.PrefillIfNeededAsync` : `ThrowIfNull(attachment)` en tête d'une méthode `async` publique écrite ce jour, attrapé par le contrôle mécanique §Q 2b avant le commit — scindée en enveloppe synchrone + `…CoreAsync` ; task-404 — `UserSettingsRepository.SaveMailboxSenderIdentityAsync` : `ThrowIfNull` en tête d'une méthode `async` publique écrite ce jour ; **le contrôle mécanique §Q 2b n'a pas été joué** : la passe qualité n'a cherché que du code commenté, alors que le Develop log l'annonçait — vu par Sonar, scindée en enveloppe synchrone + `…CoreAsync` ; task-403 — `MailboxAccessGate.CheckAsync` et `RecordRefusedAsync` : `ThrowIfNull` en tête de méthodes `async` publiques écrites ce jour ; le contrôle §Q 2b n'a vu que la seconde, le `ThrowIfNull` de la première étant plus de trois lignes sous la signature — scindées en enveloppe synchrone + `…CoreAsync` ; task-386 — `AnnuaireSanteService.SearchAsync` : `ThrowIfNull` + normalisation + validation dans la méthode `async` ; scindée en `SearchAsync` (synchrone, contrôles) + `SearchValidatedAsync` ; task-348 — `MailServerResolver.ResolveAsync` : `throw new ArgumentException` explicite en tête de la méthode `async`, **invisible au contrôle mécanique §Q 2b**, qui ne cherche que `ThrowIf…` ; contrôle sauté de surcroît, la passe qualité ayant été faite à la main ; task-329 — `OutgoingMailService.SendAsync` : `ThrowIfNull(mail)` en tête de la
méthode `async` publique, écrit alors que cette entrée existait ; d'où le contrôle mécanique de
`agents/develop.md` §Q 2b ; task-299, task-300, task-171 — `PscTokenProvider.GetModeAsync` /
`GetAccessTokenAsync` : `ThrowIfNull(key)` en tête d'une méthode `async`, corrigé en
enveloppe synchrone + `…CoreAsync` privée)

> ⚠️ **Récidive sur du code frais (task-300).** `PostgresAuditSink.WriteBatchAsync`
> et `PostgresAuditReader.GetTracesAsync` ont été écrites avec un `ThrowIfNull` en
> tête d'une méthode `async`, alors que la consigne ci-dessous existait déjà. Le
> protocole des conventions dit ce que signale une récidive : le fichier n'a pas
> été lu avant d'écrire. À relire **avant** tout nouveau contrat asynchrone.

Dans une méthode `async`, le corps ne s'exécute qu'à la première consommation de
la tâche. Un `ArgumentException.ThrowIfNullOrWhiteSpace` placé en tête d'une
méthode `async` ne lève donc **pas à l'appel** : il lève au premier `await` de
l'appelant, dans une pile déroulée où l'appel fautif n'apparaît plus.

**Consigne** : méthode publique **non-`async`** qui valide puis délègue à un
`…CoreAsync` privé.

```csharp
public Task<T> DoAsync(Request request, CancellationToken ct = default)
{
    ArgumentNullException.ThrowIfNull(request);      // lève À L'APPEL
    return DoCoreAsync(request, ct);
}

private async Task<T> DoCoreAsync(Request request, CancellationToken ct) { … }
```

S'applique dès qu'une méthode `async` publique valide ses arguments — donc à
presque toute méthode de contrat.

---

## CA1068 — le `CancellationToken` est le **dernier** paramètre

**Occurrences : 4** (task-465 — `PostgresMailboxLoadStore.ReadAsync<T>(…, CancellationToken, Func<…> map)` : le délégué de projection ajouté **après** le jeton, pour garder les appels lisibles ; vu par Sonar. Le jeton passe en dernier, le délégué avant ; contrôle mécanique ajouté à `agents/develop.md` §Q 2b ; task-374 — introduit par la passe qualité : rendre REQUIS un paramètre optionnel placé après le jeton (`string? mailbox = null` → `string? mailbox`) le fait remonter en CA1068, l'analyseur tolérant un optionnel en queue ; retirer une valeur par défaut, c'est aussi replacer le paramètre AVANT le jeton ; task-326 — un paramètre ajouté APRÈS le jeton pour ne pas casser 44 appels de test positionnels ; la bonne forme : l'ajout avant le jeton, et une surcharge adjacente sans lui pour les appels existants ; task-299, 4 occurrences dans la même task)

Toutes sur des **helpers privés** dont la signature avait été calquée sur celle
du contrat public, lequel porte `(…, CancellationToken ct = default, string?
correlationId = null)` — un ordre imposé par la compatibilité des paramètres
optionnels côté contrat.

**Consigne** : ne pas recopier l'ordre du contrat dans les helpers privés. Sur un
privé, le jeton va **en dernier**, et les paramètres de corrélation ou de contexte
passent avant.

```csharp
// contrat public (ordre contraint par les valeurs par défaut)
Task<T> ReadAsync(string key, CancellationToken ct = default, string? correlationId = null);

// helper privé
private Task<T> ReadCoreAsync(string key, string? correlationId, CancellationToken ct);
```

---

## xUnit1051 — un test qui appelle une méthode à `CancellationToken` doit passer celui du contexte

**Occurrences : 7** (task-474 — ×3 `DidNotReceiveWithAnyArgs().IsPersonalFolderAsync(default!, default)` dans `FolderPathGuardTests`, attrapés au build par l’analyseur : réécrits `DidNotReceive()` avec `Arg.Any<CancellationToken>()` ; task-457 — 5 vérifications `DidNotReceiveWithAnyArgs().SetAsync(default!, …, default)` et
`PublishAsync(default!, default!, default)` dans un fichier de tests neuf, attrapées par le build : la consigne
ci-dessous n'avait pas été relue avant d'écrire les vérifications de substituts, alors que le raccourci `Ct` était
déjà déclaré en tête de classe ; task-459 — 7 vérifications `DidNotReceiveWithAnyArgs().X(default!, …, default)` dans trois fichiers de tests neufs, attrapées par le build ; même forme pour la quatrième fois, d'où la vérification mécanique ajoutée à `agents/develop.md` §Q 2b ; task-378 — `DidNotReceiveWithAnyArgs().TestImapConnectionAsync(default!, default, default)` dans un test d'intégration neuf : le `default` du jeton est la forme exacte de task-329, attrapée par le build avant tout commit ; task-297 le 2026-09-13 — 10 appels, CI `develop` cassée ;
task-303 le même jour — 12 appels, attrapés avant le push ; task-329 — 3 appels
`DidNotReceiveWithAnyArgs().SendMailAsync(default!, default)`, attrapés par le build : le
`default` d'un `CancellationToken` dans une vérification de substitut compte aussi)

La migration vers **xUnit v3** (`cf685ac`) a fait passer cet analyseur en
**erreur**. Tout appel de test vers une méthode qui accepte un
`CancellationToken` — y compris les vérifications NSubstitute
(`DidNotReceiveWithAnyArgs().Méthode(…)`) — doit passer
`TestContext.Current.CancellationToken`, jamais `default` ni rien.

**Consigne** : déclarer le raccourci en tête de classe de test et l'utiliser
partout, dès la première écriture.

```csharp
private static CancellationToken Ct => TestContext.Current.CancellationToken;

var result = await Sut.DoAsync(arg, Ct);
await _dependency.DidNotReceiveWithAnyArgs().DoAsync(default!, Ct);
```

**Pourquoi ça coûte cher** : la première occurrence est passée **verte sur la PR
et rouge sur `develop`** — l'écart entre les deux builds n'a jamais été expliqué
(voir `questions/merge-task-297.md`). Tant qu'il ne l'est pas, la seule
protection est d'écrire le token dès le départ : la garde « CI verte avant
merge » ne l'attrape pas de façon fiable.

---

## IDE1006 — le suffixe `Async` ne s'applique pas aux noms de tests

**Occurrences : 1** (task-303 le 2026-09-14 — 1777 méthodes de test en erreur
dans Visual Studio, dont 181 sur le seul `mss.mail.infrastructure.tests`)

`Api/Mail/.editorconfig` déclare `async_methods_end_in_async` en
**`severity = error`** sur tout `[*.cs]` : toute méthode `async` doit finir par
`Async`. CLAUDE.md règle 1 impose de son côté le format
`Method_Context_ExpectedResult` pour les tests. **Les deux règles se
contredisent frontalement** — un test conforme aux deux s'appellerait
`GetByIdAsync_NotFound_ReturnsNull_Async`.

La règle est désormais **désactivée sous `tests/`**, et reste `error` sous
`src/` :

```ini
# Api/Mail/.editorconfig
[tests/**/*.cs]
dotnet_naming_rule.async_methods_end_in_async.severity = none
```

**Consigne** : ne **jamais** renommer une méthode de test pour satisfaire
IDE1006, et ne jamais proposer un `#pragma` ou un `SuppressMessage` par fichier.
Si l'avertissement réapparaît sur un test, c'est la portée de la règle qui est
en cause, pas le nom du test. Sur `src/`, en revanche, le suffixe reste
obligatoire dès la première écriture.

**Pourquoi la règle n'a pas de sens sur un test** : le suffixe `Async` existe
pour distinguer, **sur un appelant**, la surcharge asynchrone de la synchrone.
Un test n'a ni appelant ni surcharge — xUnit le découvre par son attribut,
personne ne l'appelle par son nom, et ce nom sert à **une** chose : lire ce qui
a échoué dans le rapport de test. La règle n'y protégeait rien et coûtait la
lisibilité de 1777 méthodes.

**Piège de diagnostic** : IDE1006 est un analyseur **IDE uniquement** — il ne
remonte **pas** au `dotnet build`, même avec `EnforceCodeStyleInBuild=true`.
Visual Studio ne le signale que pour les fichiers **ouverts**, ce qui fait
passer un problème de 1777 occurrences pour un problème local à un fichier.
Pour mesurer la portée réelle avant de corriger :

```bash
dotnet format style {projet}.csproj --verify-no-changes --diagnostics IDE1006
```

---

## S138 — une méthode de plus de 80 lignes doit être découpée

**Occurrences : 3** (task-465 — ×2, deux méthodes **déjà au-dessus du seuil** sur `develop` allongées d'une ligne chacune : `ConfigureOpenTelemetry` (un `.AddMeter` de plus, 81 → 83) et `AddApplication` (un appel d'enregistrement de plus, 110 → 111). La consigne « mesurer avant d'insérer » n'a pas été appliquée parce que l'ajout « ne faisait qu'une ligne ». Corrigé en sortant `AddMssMeters`, `AddImap`, `AddMailSending` et `AddSemanticSearch`. Une ligne ajoutée à une méthode au-delà de 70 lignes est une étape ajoutée ; task-399 — `SmtpService.SendMailAsync`, déjà à 81 lignes sur `develop`, porté à 95 par le contrôle de l'identité d'envoi : la task a **ajouté une étape à une méthode déjà au seuil**. Corrigé en sortant la trace d'audit de l'envoi réussi dans `TraceSent`. Consigne ajoutée : avant d'insérer une étape dans une méthode, mesurer sa longueur ; à plus de 70 lignes, sortir d'abord un bloc existant ; task-188)

Le piège n'est pas la méthode « fourre-tout » : c'est la méthode **qui enfile
trois temps distincts** sans que rien ne les sépare. Dans `StartSyncAsync`, la
réservation de la boîte (locale puis inter-instances), le corps du travail mis
en file, et la clôture du run cohabitaient dans un seul corps de 94 lignes. Le
seuil n'a fait que signaler ce que la lecture montrait déjà : trois
responsabilités, un seul nom.

```csharp
// ❌ AVANT — un seul corps : garde de préférence, réservation locale,
//            créneau distribué, closure de travail, clôture dans le finally
public async Task StartSyncAsync(UserContextInfo userContext, …)
{
    …                                   // 94 lignes
}

// ✅ APRÈS — chaque temps porte un nom, et devient testable seul
var runtime = await TryReserveRunAsync(userEmail, cancellationToken);
if (runtime is null) return;
…
finally { await CompleteRunAsync(userEmail, runtime, outcome); }
```

**Consigne** : quand une méthode orchestre une closure d'arrière-plan, sortir
d'emblée **ce qui précède** la mise en file (acquisition, garde, réservation) et
**ce qui suit** l'exécution (clôture, libération). Le corps restant est alors le
seul vrai sujet de la méthode. Ne pas attendre que Sonar compte les lignes : le
découpage d'après-coup oblige à re-valider un code déjà vert.

---

## capture-de-metriques-serialisee — un test qui ouvre un `MeterListener` rejoint la collection sérialisée

**Occurrences : 1** (task-465, `/sonar` — `MailboxLoadMetricsTests` créait sa propre collection `DisableParallelization`.
`MetricCaptureSerialisationScanTests` l'a refusée : une collection sérialisée **à part** reste parallèle aux autres)

Un `MeterListener` reçoit les mesures de **tout le processus**, pas seulement celles du test qui l'ouvre. Deux classes
de capture qui tournent en même temps lisent donc les mesures l'une de l'autre. Désactiver le parallélisme dans une
collection propre ne suffit pas : elle reste parallèle aux autres collections.

**Consigne** : toute classe de test qui ouvre un `MeterListener`, ou qui publie un instantané statique lu par une
jauge, porte `[Collection(Telemetry.MailMetricsCaptureCollection.Name)]` (ou une autre collection de la liste
`SerialisingCollections` du test d'architecture). Ne jamais créer de collection sérialisée nouvelle pour cela.

---

## ASP0025 — une politique d'autorisation se pose par `AddAuthorizationBuilder`

**Occurrences : 1** (task-465 — hôte de test d'intégration `MailboxLoadEndpointIntegrationTests` : la politique de repli posée par `services.AddAuthorization(o => o.FallbackPolicy = …)`, vu par Sonar)

L'analyseur ASP.NET Core signale `AddAuthorization(options => …)` quand le délégué ne fait que poser des
politiques : `AddAuthorizationBuilder()` les déclare sans fermeture et se lit comme la configuration de
production.

```csharp
// ❌ AVANT
services.AddAuthorization(o => o.FallbackPolicy = new AuthorizationPolicyBuilder().RequireAuthenticatedUser().Build());

// ✅ APRÈS
services.AddAuthorizationBuilder()
    .SetFallbackPolicy(new AuthorizationPolicyBuilder().RequireAuthenticatedUser().Build());
```

**Consigne** : dans un hôte de test qui reproduit la politique « toute route authentifiée sauf
`[AllowAnonymous]` », écrire directement `AddAuthorizationBuilder().SetFallbackPolicy(…)`.

---

## ASP0018 — pas de gabarit absolu `~/api/v{version:apiVersion}/…` sur une action

**Occurrences : 1** (task-488 — `/sonar` : la route `reply-quote` posée sur `ConversationController` par
`[HttpGet("~/api/v{version:apiVersion}/Mail/{messageId}/reply-quote")]`. L'action ne lie pas `version`, et l'analyseur
ASP.NET Core le signale ; un préfixe de classe portant le même jeton ne l'est pas)

Pour servir une route hors du préfixe de son contrôleur, ne pas écrire un gabarit absolu `~/…` : le jeton de version
devient un paramètre de route de l'action, inutilisé.

```csharp
// ❌ AVANT — sur ConversationController ([Route("api/v{version:apiVersion}/Mail/conversation")])
[HttpGet("~/api/v{version:apiVersion}/Mail/{messageId}/reply-quote")]

// ✅ APRÈS — un contrôleur dédié sous le préfixe partagé, comme MailHandlingController et MailAssignmentController
[Route("api/v{version:apiVersion}/Mail")]
public sealed class ReplyQuoteController(…) : ControllerBase
{
    [HttpGet("{messageId}/reply-quote")]
```

**Consigne** : une route sous `api/v1/Mail/…` qui n'appartient pas au préfixe du contrôleur va dans un contrôleur
déclaré `[Route("api/v{version:apiVersion}/Mail")]`. Jamais de `~/` dans un attribut de route d'action.

---

## S103 — une ligne de plus de 150 caractères doit être scindée

**Occurrences : 6** (task-399 — ×2, variante **résumé XML d'une exception** : un `<summary>` tenu sur une seule ligne de 215 et 279 caractères, dans `AiRefusedOnBehalfException` et `SenderNotAllowedException`. Un commentaire de documentation se coupe au mot comme une prose, une ligne `///` par phrase ; task-334 — ×5, variante **assertion NSubstitute** : `Received(1).EnrichEmailsAsync("INBOX", Arg.Is<List<uint>>(…), Arg.Any<bool>(), Arg.Any<CancellationToken>())` après l'ajout d'un paramètre, scindées après la parenthèse ouvrante par le contrôle mécanique ; task-341 — variante **motif d'expression régulière** : le `[GeneratedRegex]` du garde de journalisation, une alternation de seize noms sur une ligne. Attrapé par le contrôle mécanique §Q 2b avant le commit, et scindé en trois littéraux `@"…" + @"…"`, ce qu'un attribut accepte puisque la concaténation reste une constante ; task-188, task-192 — ×11, variante **requête EF** : une
condition LINQ `x => filtre vide || EF.Functions.ILike(colonne, motif, SearchQueryHelper.LikeEscapeCharacter)`,
et un `select new Projection { A = …, B = …, … }` tenu sur une ligne. Corrigé par un
alias `private const string LikeEscape = SearchQueryHelper.LikeEscapeCharacter;` — une
constante reste traduisible par EF, contrairement à une méthode d'aide — et par un
initialiseur d'objet déplié à un membre par ligne)

task-333 : le message du balayage de `IheXdmScratch` a pris « or extraction folder(s) » en cours de route, et a franchi 150 caractères d'un seul. Récidive sur un message **modifié**, pas créé : la relecture de la consigne vaut aussi quand on allonge un gabarit existant.

Presque toujours un **gabarit de journalisation** : le message structuré grossit
naturellement (préfixe du composant, deux ou trois placeholders, puis la phrase
qui explique la conséquence pour l'exploitant), et il passe les 150 caractères
sans qu'on y prenne garde.

```csharp
// ❌ AVANT — 167 caractères
_logger.LogError(ex, "[X] Failed to broadcast the close order for {Email} Session={ClientSessionId} — other instances will fall back on session expiry", …);

// ✅ APRÈS — deux littéraux concaténés : le gabarit reste constant à la
//            compilation, donc la journalisation structurée est intacte
_logger.LogError(
    ex,
    "[X] Failed to broadcast the close order for {Email} "
    + "Session={ClientSessionId} — other instances will fall back on session expiry",
    …);
```

**Consigne** : scinder par **concaténation de littéraux** (`"…" + "…"`), jamais
par interpolation ni par `string.Format` — un gabarit qui cesse d'être une
constante fait perdre le nom des propriétés structurées et déclenche à son tour
les règles de journalisation. Découper au mot, pas au milieu d'un placeholder.
Dans une requête EF, un nom qualifié long répété (`SearchQueryHelper.LikeEscapeCharacter`)
se remplace par une `const` locale à la classe, et une projection `select new X { … }`
de plus de trois membres s'écrit d'emblée un membre par ligne.

## S134 — pas plus de trois niveaux de structures de contrôle imbriquées

**Occurrences : 1** (task-333 — `ImapService.PersistEnrichedBatchAsync` : un `try/catch` ajouté autour d'un `if` dans un `foreach`, lui-même dans le `try` du verrou de persistance)

Le piège : protéger **un appel** d'une boucle qui tourne déjà dans un `try`. Le `try` ajouté compte comme un niveau, et la boucle d'orchestration passe à quatre.

```csharp
// ❌ AVANT — try (verrou) > foreach > try > if
foreach (var mail in fetched)
{
    try
    {
        if (await PersistAsync(mail, ct)) { processed++; }
    }
    catch (IheXdmTechnicalFailureException) { failures.Add(mail.Uid); }
}

// ✅ APRÈS — l'appel protégé rend un booléen, la boucle reste à trois niveaux
foreach (var mail in fetched)
{
    if (await PersistUnlessArchiveUnreadableAsync(mail, failures, ct)) { processed++; }
}
```

**Consigne** : un `catch` qui ne concerne qu'**un appel** d'une boucle sort dans une méthode dédiée qui rend le résultat normalisé (booléen, `Result`). C'est le même geste que la consigne de S3776 sur les `catch` multiples : l'appelant reste linéaire.

## S3925 — une exception garde le triplet de constructeurs recommandé

**Occurrences : 12** (task-479 — `AssistantChannelRefusedException`, triplet présent d'emblée, FALSE-POSITIVE ; task-498 — `MailboxAgingThresholdsInvalidException`, triplet présent d'emblée, FALSE-POSITIVE ; task-489 — `ForbiddenException` de task-457, déjà sur `develop`, remontée dans la période de new code d'une task qui ne la touche pas : triplet présent, FALSE-POSITIVE ; task-466 — `MailboxTrackingStartInFutureException`, triplet présent d'emblée, FALSE-POSITIVE ; task-407 — `OnBehalfSendRefusedException`, triplet présent d'emblée, FALSE-POSITIVE ; task-400 — `SenderNotAllowedException`, `AiRefusedOnBehalfException` de task-399, triplet présent, FALSE-POSITIVE comme prévu ; task-171 — `UnauthorizedException`, `PscIdentityConflictException` ; task-320 — `MailboxIncompatibleException` ; task-330 — `SmtpDeliveryUncertainException`, triplet présent, marquée FALSE-POSITIVE comme prévu ; task-352 — `NotFoundException`, classe **non scellée** qui reçoit une propriété `ErrorCode` : la règle se lève sur une exception existante dès qu'on lui ajoute un membre, triplet présent, FALSE-POSITIVE ; task-367 — `IheXdmAuthorNotSenderException`, `IheXdmPackagingRefusedException`, triplet présent d'emblée, FALSE-POSITIVE : la consigne a été lue ; task-386 — `AnnuaireCallException`, triplet présent d'emblée, FALSE-POSITIVE ; retirer l'initialiseur de sa propriété ne lève pas la règle)

La passe qualité avait **retiré** les constructeurs « inutilisés » de deux
exceptions neuves pour ne garder que celui réellement appelé. Sonar réclame le
motif de sérialisation recommandé : sans-argument, `(string message)` et
`(string message, Exception innerException)`, même si personne ne les appelle.

```csharp
// ❌ AVANT — un seul constructeur, celui que le code appelle
public sealed class UnauthorizedException(string message, string? errorCode) : Exception(message) { … }

// ✅ APRÈS — le triplet, plus le constructeur métier
public UnauthorizedException() { }
public UnauthorizedException(string message) : base(message) { }
public UnauthorizedException(string message, string? errorCode) : base(message) { ErrorCode = errorCode; }
public UnauthorizedException(string message, Exception innerException) : base(message, innerException) { }
```

**Consigne** : une nouvelle exception porte toujours les trois constructeurs
standards — et une passe « simplification » ne les retire jamais, même
inutilisés : ce n'est pas du code mort, c'est le contrat de la règle.

**Et une fois le triplet présent, la règle reste levée** (task-320) : sur .NET 8+
elle réclame encore le constructeur de sérialisation `ISerializable`, lui-même
obsolète (SYSLIB0051). Ne pas l'ajouter, ne pas « corriger » la classe : marquer
l'issue FALSE-POSITIVE avec ce motif, comme toutes les exceptions voisines de
`Application/Exceptions/`.

## S3776 — un `try/catch` ajouté à une méthode déjà chargée la fait déborder

**Occurrences : 9** (task-457 — `MailController.GetFoldersAsync` : task-454 y avait posé un `if (mailHandling is not null)` (compteurs « à traiter »), à 15 ; le compteur « Pour moi » en a ajouté un second, complexité 16. Les deux sont extraits en `ApplyWorkCountsAsync`. Même consigne : un service facultatif de plus dans une action déjà pleine se branche par une méthode dédiée, dès le premier ; task-449 — `SemanticSearchRepository.ApplyFieldFilters` : la reprise 3 a ajouté un `||` (nom **ou** adresse) aux filtres « De » et « À » d'une suite de `if` facultatifs déjà à 15, complexité 17. Les critères tapés (De / À / Objet) sont extraits en `ApplyTypedTextFilters`. Même consigne que task-400 : une suite de `if` facultatifs se factorise **avant** d'en enrichir un cas ; task-453 — `DocumentWorkStateRelinker.RelinkAsync` : chargement des orphelins puis, dans la boucle par identité, un `if/else` et un `if` imbriqué (re-liaison ou refus, rattachement à ré-appliquer), complexité 16. Le traitement d'une identité est extrait en `RelinkKeyAsync`, à retour anticipé. Même consigne : une boucle dont le corps décide entre deux issues sort ce corps dans une méthode dès l'écriture ; task-409 — `UserContextEnricherMiddleware.ApplyMailboxSelectionAsync` : un appel de plus (le préremplissage) dans le bloc « rattachement retenu », déjà enrichi par task-405, a porté la complexité à 18 ; le bloc est extrait en `ApplyAttachmentAsync`. Même consigne : une méthode d'aiguillage qui reçoit une étape de plus se factorise avant ; task-400 — ×3 : `PostgresAuditReader.ApplySort`, un ternaire `isAsc ? OrderBy : OrderByDescending` par colonne triable, porté à 19 par deux colonnes de plus, résolu par un assistant `By<TKey>` ; `ApplyFilters`, deux filtres de plus sur une méthode déjà pleine, extraits en `ApplyContentFilters` ; `TestBypassAuthenticationHandler.HandleAuthenticateAsync`, un en-tête facultatif de plus, les trois extraits en `AddClaimFromHeader`. Consigne étendue : une méthode faite d'un `switch` ou d'une suite de `if` facultatifs déborde à l'ajout d'un cas — factoriser le cas avant de l'ajouter ; task-386 — `AnnuaireSanteService.ValidateSearchCriteria` : une garde de plus (séparateurs FHIR refusés) en tête d'une méthode de validation déjà à 15 ; extraite en `EnsureNoReservedCharacters` ; task-330 — `DraftService.SendDraftAsync`, complexité cognitive 16)

La méthode tenait sous le seuil. Le changement de contrat de `SmtpService` (il lève là où il
rendait un `Result`) a demandé trois `catch` autour de l'appel SMTP. Chacun compte, imbriqué dans
le `try/finally` du verrou d'envoi : le seuil de 15 est franchi d'un point.

**Consigne** : protéger un appel par plusieurs `catch` **dans une méthode qui a déjà un
`try/finally` ou plusieurs branches** se fait dans une méthode dédiée. Celle-ci rend le résultat
normalisé (ici `SendThroughSmtpAsync`, qui rend un `Result`), et l'appelant reste linéaire. La
blacklist S3776 ne vaut que pour la dette legacy : sur du code neuf, la règle se corrige toujours.

## S1075 — pas de délimiteur de chemin ou d'URI en dur

**Occurrences : 1** (task-171 — `DependencyInjection.AddPscProxyClient`)

Garantir le slash final d'une base d'URL par `TrimEnd('/') + "/"` déclenche la
règle sur le littéral `"/"`. `UriBuilder` fait le même travail sans littéral.

```csharp
// ❌ AVANT
if (Uri.TryCreate(options.BaseUrl.TrimEnd('/') + "/", UriKind.Absolute, out var baseAddress)) …

// ✅ APRÈS
if (Uri.TryCreate(options.BaseUrl, UriKind.Absolute, out var baseAddress))
{
    var builder = new UriBuilder(baseAddress);
    if (!builder.Path.EndsWith('/')) { builder.Path += '/'; }
    client.BaseAddress = builder.Uri;
}
```

**Consigne** : normaliser une URL avec `UriBuilder` (et des `char`), jamais par
concaténation d'un littéral `"/"`.

## S1172 — un paramètre que la méthode n'utilise plus se retire

**Occurrences : 2** (task-386 — faux positif de la 9.9 : le paramètre n'était lu que par un groupe de méthode d'extension (`.Select(known.GetValueOrDefault)`) ; écrire la lambda (`id => known.GetValueOrDefault(id)`) ; task-171 — `AddPscProxyClient(services, configuration)`)

Une méthode d'enregistrement DI lisait la configuration pour lier ses options ;
la passe qualité a basculé la lecture sur `IOptions<>` au moment de la
résolution, et le paramètre `IConfiguration` est resté dans la signature.

**Consigne** : après avoir déplacé la lecture d'une dépendance, relire la
signature de la méthode et son appelant — un paramètre orphelin est le résidu
le plus courant d'un refactor « lu au point d'usage plutôt qu'à l'enregistrement ».

---

## S2302 — un nom de paramètre cité dans un message s'écrit `nameof(...)`

**Occurrences : 1** (task-342 — `MailController.DownloadAttachment`)

Un message d'exception de validation qui **contient le nom du paramètre** comme
mot (« The attachment occurrence must be zero or positive. », paramètre
`occurrence`) est signalé : si le paramètre est renommé, le message ment.

```csharp
// ❌ AVANT
throw new ValidationException("The attachment occurrence must be zero or positive.");

// ✅ APRÈS — même texte, lié au symbole
throw new ValidationException($"The attachment {nameof(occurrence)} must be zero or positive.");
```

**Consigne** : dans un message qui nomme un paramètre, utiliser `nameof`. En
français, le piège est l'homonymie (« du contact {contactId} » avec un paramètre
`contact`) : reformuler (« de la fiche {contactId} ») plutôt que d'injecter un
identifiant anglais dans une phrase française.

---

## S3928 — le `paramName` d'une `ArgumentException` désigne un paramètre de la méthode qui la lève

**Occurrences : 1** (task-434 — `MailRepository.WithColumns`)

Une `ArgumentException` levée **dans une lambda** qui cite `nameof(paramètreDeLaMéthode)` est signalée : pour
l'analyseur, le paramètre n'appartient pas à la liste d'arguments de la lambda. Le cas typique est une validation
faite dans un `Select` sur un paramètre de collection.

```csharp
// ❌ AVANT — `columns` est le paramètre de la méthode, pas celui de la lambda
.Concat(columns.Select(column => typeof(T).GetProperty(column)
    ?? throw new ArgumentException($"pas de colonne {column}", nameof(columns))))

// ✅ APRÈS — une erreur de programmation, sans nom de paramètre
    ?? throw new InvalidOperationException($"{typeof(T).Name} n'a pas de colonne {column}.")
```

**Consigne** : dans une lambda, ne lever une `ArgumentException` qu'avec un paramètre de la lambda. Sinon, valider
avant la lambda, ou lever une `InvalidOperationException` quand c'est une erreur de programmation (ici, une colonne
inconnue dans une projection construite à l'initialisation statique).

---

## S4136 — les surcharges d'une méthode sont adjacentes

**Occurrences : 4** (task-421 — `IErrorNotificationService` (client-blazor) : trois surcharges `ErrorReference?` ajoutées « en bloc » sous la dernière méthode de l'interface, loin de leurs sœurs `NotifyError` et `NotifyConnectionError` ; le build Sonar du client les refuse en erreur, attrapé par /develop avant tout commit ; task-400 — `PostgresAuditReader.Map` : une projection et un helper insérés entre les deux surcharges de `Map` par la passe qualité ; task-389 — des helpers privés de la première surcharge insérés **entre** les deux surcharges d'`ExtractIheXdmZipsAsync` : un helper se place après la dernière surcharge, jamais entre elles ; task-342 — `Infrastructure.Mock/Repository/MailRepository`)

Ajouter une surcharge (ici le paramètre `occurrence` de `GetAttachmentAsync` /
`UpdateAttachmentAsync`) **en bas de la classe** ou groupée avec l'autre
surcharge nouvelle sépare chaque surcharge de sa sœur.

**Consigne** : une nouvelle surcharge s'insère **juste sous** la surcharge
existante du même nom, jamais en bloc « les nouveautés ensemble ».

---

## xUnit1045 — une donnée de théorie `object` n'est pas sérialisable

**Occurrences : 3** (task-443, `/sonar` ×3 — `TheoryData<string, SearchFilterDto>` dans deux tests des critères de
recherche : récidive sur du code frais, donc entrée non relue avant d'écrire la théorie ; la théorie prend le nom du
cas, et un dictionnaire `static readonly` donne le DTO ; task-342 — `RuleTwelveRemainingResponsesIntegrationTests` ; task-330 —
`TheoryData<Exception>` des coupures de transport de `SmtpServiceCoverageTests`. Une exception
n'est pas plus sérialisable qu'un objet anonyme : la théorie prend une chaîne, et le test construit
l'exception)

`TheoryData<string, string, object>` avec des objets anonymes comme corps de
requête : xUnit ne peut pas sérialiser la ligne, l'explorateur de tests ne voit
qu'un seul cas.

```csharp
// ❌ AVANT
public static TheoryData<string, string, object> InvalidModels => new()
{
    { "POST", "/api/v1/search/semantic", new { query = "bilan", maxResults = 999 } },
};
// ... Content = JsonContent.Create(body)

// ✅ APRÈS — le corps voyage en JSON
private static string Json(object body) => JsonSerializer.Serialize(body);
public static TheoryData<string, string, string> InvalidModels => new()
{
    { "POST", "/api/v1/search/semantic", Json(new { query = "bilan", maxResults = 999 }) },
};
// ... Content = new StringContent(body, Encoding.UTF8, "application/json")
```

**Consigne** : les données de théorie sont des types primitifs, des chaînes ou
des types `IXunitSerializable` — un corps de requête se passe en chaîne JSON.

---

## xUnit2032 — `Assert.IsAssignableFrom` se dit `Assert.IsType(…, exactMatch: false)`

**Occurrences : 1** (task-329 — `MailControllerCoverageTests`, sur un `IStatusCodeActionResult`)

xUnit 3 signale `Assert.IsAssignableFrom<T>(x)` : le nom laisse croire à une comparaison exacte. La
même vérification s'écrit `Assert.IsType<T>(x, exactMatch: false)`.

**Consigne** : pour vérifier qu'une valeur est d'un type ou d'un de ses dérivés (une interface
comme `IStatusCodeActionResult`), écrire `Assert.IsType<T>(x, exactMatch: false)`, jamais
`IsAssignableFrom`.

## S2699 — un test « ne lève pas » affirme quelque chose

**Occurrences : 1** (task-342 — `UserMailServerHostPolicyTests`, deux tests
`…_Succeeds` réduits à un `await` sans assertion)

**Consigne** : un test dont l'attendu est « aucune exception » s'écrit
`var error = await Record.ExceptionAsync(() => …); Assert.Null(error);` — et
ajoute, quand il existe, l'effet de bord qui prouve le chemin pris (par exemple
`DidNotReceiveWithAnyArgs()` sur le collaborateur qui ne doit pas être appelé).

---

## S927 — une implémentation garde les noms de paramètres de son interface

**Occurrences : 1** (task-403 — `MailboxAccessGate.RecordAcceptedAsync` / `RecordRefusedAsync` :
l'interface `IOperatorVerdictRecorder` disait `userContext`, l'implémentation `context`, pour ne pas
masquer le paramètre `userContext` du constructeur primaire. Corrigé en renommant le paramètre de
l'interface.)

Une classe à constructeur primaire qui reçoit déjà un `userContext` ne peut pas réutiliser ce nom pour
un paramètre de méthode sans le masquer ; renommer le seul paramètre de l'implémentation fait diverger
les deux signatures, et Sonar le signale (les appels par argument nommé ne compileraient plus selon
le type statique).

**Consigne** : quand une implémentation doit nommer un paramètre autrement (masquage d'un paramètre
de constructeur primaire), renommer **aussi** celui de l'interface, dans le même commit.

---

## memoire-vers-redis-chemins-faillibles — un état qui quitte la mémoire rend faillibles des chemins qui ne l'étaient pas

**Occurrences : 1** (task-343, revue — ×2 dans la même task)

Déplacer un état de la mémoire du processus vers Redis (pour le partager entre réplicas) ne
change pas seulement **où** il vit : chaque lecture et chaque écriture peuvent désormais **échouer**
(délai, connexion, conflit de version). Les appelants avaient été écrits pour une opération
infaillible, et deux chemins sont passés au travers :

- **le démarrage** : un abonnement Redis posé dans `IHostedService.StartAsync` lève une
  `RedisConnectionException` → l'hôte avorte → tous les pods redémarrent en boucle pendant une
  panne Redis au déploiement ;
- **un flux en streaming** (`IAsyncEnumerable`) : l'écriture finale du tour lève après que la
  réponse a été envoyée → le client reçoit un `SERVER_ERROR` générique, et une réponse qu'il a lue
  n'est pas conservée, sans qu'il le sache.

**Consigne** : quand un état passe de la mémoire à un magasin distant, **lister chaque appelant**
et décider explicitement ce qu'il fait d'un échec :

- **démarrage** → ne jamais faire échouer `StartAsync` pour une fonction dont l'API peut se passer
  un temps ; réessayer en arrière-plan jusqu'au succès ou à l'arrêt (et le tester, Redis en pause
  au démarrage) ;
- **streaming** → attraper `ConflictException` / `RedisException` / `TimeoutException` à
  l'écriture et émettre un **événement d'erreur explicite** (un code par cause) au lieu de l'événement
  final ;
- **journalisation** → le type de l'exception, jamais son message si elle vient d'une
  désérialisation : il cite le document, qui cite des mails.
- **abonnement pub/sub raté** → StackExchange.Redis (2.7) a déjà **attaché** la
  `ChannelMessageQueue` au multiplexeur quand `SubscribeAsync` lève : la détacher
  (`UnsubscribeAsync`) avant de réessayer, sinon chaque réessai laisse une file orpheline qui, Redis
  revenu, bufférise sans borne tout le canal. Invisible à `PUBSUB NUMSUB` (un seul abonné côté
  serveur) : le garde compte les files attachées (`FailedSubscriptionAttempts_LeaveNoOrphanQueueBehind`).

**Preuve** : `SseBackplaneTests.SubscriptionService_WhenRedisIsDownAtStartup_…`,
`MultiReplicaRedisIntegrationTests.Replica_StartedWhileRedisDoesNotAnswer_…`,
`AiConversationTurnPersistenceTests` (rouges sur le code d'avant la reprise).

---

## collection-postgresql-partagee — un test d'intégration qui écrit en base partagée nettoie ce qu'il écrit

**Occurrences : 2** (task-325, `/sonar` — rouge en Release seulement ; task-383 / task-370, 2026-10-14 — rouges intermittents de la même collection)

**Récidive du 2026-10-14** : `SemanticSearchRepositoryIntegrationTests` (`different vector dimensions 3 and 1536`, puis `23505 IX_Mails_FolderPath_UidValidity_Uid_Unique` sur `SearchByFiltersAsyncWithTagFolder…`) et `AuditJournalIntegrationTests.Le_maintien_des_partitions…` : rouges selon l'ordre et l'emplacement d'exécution (worktree), verts isolés et au rejeu, sur des tasks qui ne touchaient aucun code C#. Ces classes n'appliquent pas encore la consigne ci-dessous : une task de nettoyage reste à ouvrir.

Les tests de `[Collection("PostgreSql")]` partagent **un seul** conteneur Postgres, sans purge
entre classes. Une ligne laissée par un test est lue par les autres, et le résultat dépend
de l'ordre d'exécution.

Constaté sur task-325 :
- `SemanticSearchEmbeddingModelTests` laissait des vecteurs de 3 et 5 dimensions ;
- `AiDiagnosticsControllerIntegrationTests` (test supprimé par task-530, avec les routes de diagnostic)
  balayait **tous** les vecteurs stockés contre une requête de 1536 dimensions, et pgvector a levé
  `different vector dimensions 3 and 1536` ;
- la suite était verte en Debug et rouge en Release, avec le même code.

Le test lésé portait déjà un commentaire qui décrivait exactement ce piège. Il n'avait pas été
lu.

**Consigne** :
- Tout test de la collection qui **insère** des lignes les **supprime** en fin de test :
  `IAsyncDisposable`, et `ExecuteDeleteAsync` sur ce que le test a créé, repéré par un dossier
  ou un identifiant qui lui est propre.
- Un vecteur stocké en base partagée fait **1536 dimensions**, la dimension de production, sauf
  quand le test prouve justement un écart de dimension. Dans ce cas, le nettoyage est encore plus
  indispensable.
- Avant d'écrire un test d'intégration sur une table déjà exercée, lire les tests existants de
  cette table : leurs commentaires disent ce qu'ils attendent de la base.

**Preuve** : `SemanticSearchEmbeddingModelTests.DisposeAsync`. Sans lui,
`AiDiagnosticsControllerIntegrationTests` échouait en Release, deux exécutions sur deux ; avec lui,
673 tests passaient (task-325). Ce test est supprimé par task-530 : la récidive du 2026-10-14 sur
`SemanticSearchRepositoryIntegrationTests` (`different vector dimensions 3 and 1536`) reste la preuve
vivante du piège.

---

## defaut-de-dev-dans-appsettings — `appsettings.json` est la configuration de production

**Occurrences : 1** (task-325, `/review`)

`src/Api/appsettings.json` n'est pas un fichier de développement. C'est la configuration de
**tout déploiement qui ne passe pas par l'AppHost** : les configmaps de Prod et de Staging
(dépôt `DevOps`) ne surchargent que quelques clés. task-325 y avait inscrit le défaut hybride
« de développement et de banc », un chat Ollama sur `127.0.0.1:11434`. Aucun pod n'a
d'Ollama : le démarrage aurait réussi, puis l'étiquetage, le résumé et l'assistant auraient
échoué en silence.

**Consigne** :
- Un défaut propre au développement ou au banc se pose **dans l'AppHost**
  (`WithEnvironment`), jamais dans `appsettings.json`.
- Une valeur de `appsettings.json` qui change le comportement d'un déploiement se vérifie contre
  `DevOps/Prod/configmap.yaml` et `DevOps/Staging/configmap.yaml`, et un test la garde.
- Une DOD qui dit « défaut livré » doit préciser **où** : AppHost ou `appsettings.json`.

**Preuve** : `EmbeddingOptionsConsistencyTests.AppSettings_ShipsAllOpenAi_BecauseDeploymentsHaveNoOllama`,
rouge sur le défaut hybride.

---

## sortie-de-modele-non-fiable — Une réponse de LLM appliquée au texte se contrôle en entier

**Occurrences : 1** (task-349, revue)

Le garde de la correction orthographique (`SpellingCorrectionGuard`) comparait les noms de
balises et les `href`, pas les autres attributs. Une réponse du modèle qui ajoutait `onclick`,
`style` ou `class` à une balise était donc acceptée et appliquée au message. Or le texte envoyé
peut venir d'un tiers (une sélection dans un message reçu), et donc porter une injection de prompt.

**Consigne** : tout HTML rendu par un modèle et destiné à remplacer le texte du praticien est
comparé à l'original sur **tout** ce qui n'a pas le droit de changer : balises, **tous** les
attributs normalisés (nom en minuscules, valeur décodée, ordre alphabétique), termes protégés. Le
test rouge d'abord pose l'attribut qu'un attaquant ajouterait (`onclick`).

**Preuve** : `SpellingCorrectionGuardTests.Check_AnAddedOrAlteredAttribute_IsRefused`, rouge sur
les trois cas avant le correctif.

---

## S1067 — un filtre EF à critères optionnels se compose, il ne s'écrit pas en une expression

**Occurrences : 1** (task-338, ×3 — filtres patient, dates de document, dates de biologie de
`SemanticSearchRepository`)

Le motif vient naturellement quand plusieurs critères **facultatifs** doivent porter sur **le
même** enregistrement lié : on écrit un seul `Any(...)` qui enchaîne `(x == null || col == x)`
pour chaque critère. Sonar compte les opérateurs conditionnels (7 pour trois critères), et le SQL
produit traîne des `@x IS NULL OR …` que le planificateur ne simplifie pas toujours.

```csharp
// ❌ AVANT — une expression, trois critères optionnels, 7 opérateurs
query.Where(m => db.MailMedicalDocuments.Any(md =>
    md.MailId == m.Id
    && (!hasLastName || EF.Functions.ILike(md.PatientLastName, pattern, LikeEscape))
    && (ins == null || md.Ins == ins)
    && (patientId == null || md.PatientId == patientId)));

// ✅ APRÈS — chaque critère présent restreint un même ensemble, un seul EXISTS le lit
var documents = db.MailMedicalDocuments.AsQueryable();
if (hasLastName) documents = documents.Where(md => EF.Functions.ILike(md.PatientLastName, pattern, LikeEscape));
if (ins != null) documents = documents.Where(md => md.Ins == ins);
if (patientId != null) documents = documents.Where(md => md.PatientId == patientId);
query = query.Where(m => documents.Any(md => md.MailId == m.Id));
```

**Consigne** : dès qu'un filtre combine plus de deux critères facultatifs, construire un
`IQueryable` intermédiaire par `if` successifs, puis le tester par un `Any` unique. EF Core inline
la sous-requête capturée ; la sémantique « tous les critères sur le même enregistrement » est
conservée, et seuls les critères présents atteignent le SQL. Garder un test d'intégration qui
combine deux critères sur deux enregistrements différents — c'est lui qui prouve que l'on n'a pas
glissé vers « un critère par enregistrement ».

---

## executeupdate-copie-suivie-perimee — après un `ExecuteUpdate`, une entité suivie ment

**Occurrences : 1** (task-330, `/develop` — deux faces du même piège dans `PendingActionRepository`)

`ExecuteUpdateAsync` écrit en base **sans passer par le suivi d'entités** : une copie déjà suivie
par le contexte garde ses anciennes valeurs, et une requête suivie (`FirstOrDefaultAsync`) renvoie
cette copie, pas la ligne relue. Deux effets, constatés le même jour :

- **Modifier la copie ne modifie rien.** La réclamation passe la ligne en `Processing` par
  `ExecuteUpdate`. La copie suivie dit encore `Pending`. Remettre `Status = Pending` n'est vu comme
  aucun changement, donc `SaveChanges` n'écrit pas le statut. La ligne reste `Processing` en base.
  Cela arrive dès que le contexte vit d'une passe à l'autre : c'est le cas de la synchronisation de
  fond, qui garde son scope.
- **Décider sur la copie, c'est décider sur un état passé.** `GetByIdAsync` suivi lisait
  « confirmable » alors que la base disait « remise incertaine ».

```csharp
// ❌ copie suivie, peut-être périmée par un ExecuteUpdate antérieur
var action = await db.PendingActions.FirstOrDefaultAsync(pa => pa.Id == id);
action.Status = PendingActionStatus.Pending;          // « inchangé » pour EF
await db.SaveChangesAsync();

// ✅ relire avant de modifier, et lire sans suivi pour décider
await db.Entry(action).ReloadAsync();
// … et pour une lecture de décision : .AsNoTracking().FirstOrDefaultAsync(...)
```

**Consigne** :
- Un dépôt qui mêle `ExecuteUpdate` et lecture-modification-`SaveChanges` sur **la même table**
  relit (`ReloadAsync`) avant de modifier, ou fait toute la transition en `ExecuteUpdate`.
- Une lecture qui sert à **décider** (« peut-on confirmer ? ») est `AsNoTracking()`.
- Un test d'intégration ne relit **jamais** son verdict par le contexte du serveur : il le relit
  dans un scope neuf. Sinon il constate la copie périmée, et donne un vert qui ment.

**Preuve** : `PendingSendConfirmationIntegrationTests.AGestureWhoseReplayFails_…` et
`AReplayAbandonedMidway_…` sont rouges sans `ReloadAsync`, et
`ADeliveryUncertainConfirmation_…` est rouge (404 au lieu de 409) sans `AsNoTracking`.
Preuve par mutation.

---

## index-de-cle-etrangere-absent-en-base — une colonne de filtre sans index, que la fixture fait croire indexée

**Occurrences : 3**
- task-322 : les index `MailId` de `MailAttachments` et `MailMedicalDocuments` n'existaient pas en base.
- task-331 : `MailMedicalDocuments.PatientId` est devenu le filtre du dossier patient, sans index en base.
- task-430 : `MailMedicalDocumentBiology.MedicalDocumentId`, filtre de la sous-requête corrélée `BiologyCount`
  de la page d'en-têtes (task-261), n'avait aucun index depuis l'origine. Un parcours complet par document :
  143 Go de pages lues sur un tir court du 2026-11-06. Une **sous-requête corrélée** (`.Count`, `.Any` sur une
  navigation) filtre elle aussi sur la clé étrangère : la consigne s'y applique, même si la colonne n'est pas
  « mise au premier plan » par la task.
  La même task a trouvé `MailRecipients.MailId` sans index depuis l'origine (7,4 Go par tir, et un parcours complet
  par message supprimé en cascade). **Contrôle à faire** : toute clé étrangère d'une table par praticien
  (`SetupMigration` et suivantes) a un `Create.Index` qui la mène. Restent sans index, à faible coût mesuré :
  `ContactMssAddresses.ContactId`, `ContactTags.ContactId`.

PostgreSQL ne crée **aucun** index pour une clé étrangère, et FluentMigrator, qui construit les
bases praticien, non plus. La base de la fixture `PostgreSql`, elle, est construite par
`EnsureCreated`, et EF y crée un index par clé étrangère **par convention**. Un test lu sur la
fixture (`pg_indexes`, un plan d'exécution, un temps de réponse) est donc vert sans la migration.
En production, chaque page parcourt la table.

**Consigne** :
- Toute requête qui filtre, groupe ou joint sur une colonne que la task met au premier plan
  (clé étrangère comprise) : vérifier dans `SetupMigration` **et** les migrations suivantes qu'un
  index la mène. S'il manque, une migration FluentMigrator le crée, et `MailDataContext` le déclare
  sous le même nom.
- La preuve rejoue **le coureur de production** sur une base neuve, sur le modèle de
  `MailIdIndexesMigrationTests` et `PatientFolderIndexMigrationTests`, jamais `pg_indexes` sur la
  fixture.

---

## projection-dto-dupliquee — une projection entité → DTO s'écrit une fois

**Occurrences : 3**
- task-184 : `PatientRepository.ToDto` ne portait pas `Id`.
- task-331 : les deux copies inline de la même projection, dans la recherche et dans « patients
  du jour », ne le portaient toujours pas. Le dossier ouvert depuis ces listes répondait 404.
- task-407 : le champ `MailDto.Sender` a dû être reporté à la main dans **quatre** copies de la
  projection `Mail → MailDto` (`MailRepository` ×3, `PatientRepository` ×1). Une copie oubliée aurait
  caché la mention « pour le compte de » dans une seule liste, sans qu'aucun test ne le voie.
  L'unification reste hors du périmètre de la task : **une task dédiée est à ouvrir**.

Trois copies à la main de la même projection `new MailPatientDto { … }` : une correction en atteint
une, les autres divergent en silence. Chaque champ ajouté au DTO doit être reporté en N endroits.

```csharp
// ❌ une copie par requête
.Select(p => new MailPatientDto { FirstName = p.FirstName ?? string.Empty, /* … */ })

// ✅ une seule expression : traduite en SQL par les listes, compilée pour une entité chargée
private static readonly Expression<Func<MailPatient, MailPatientDto>> DtoProjection = p => new MailPatientDto { Id = p.Id, /* … */ };
private static readonly Func<MailPatient, MailPatientDto> ToDtoCompiled = DtoProjection.Compile();
.Select(DtoProjection)
```

**Consigne** : avant d'écrire un `Select(x => new XxxDto { … })`, chercher une projection ou un
mapper existant du même DTO dans le dépôt. S'il en existe un, le réutiliser. S'il en faut une
version SQL, en faire une `Expression` partagée, jamais une copie.

---

## CA2016 — un `CancellationToken` reçu se transmet à tout appel qui en accepte un

**Occurrences : 1** (task-407 — `MdnService` appelait `GetMailboxSenderIdentityAsync()` sans le jeton
qu'il venait de passer à l'appel précédent, relevé par `/sonar`)

Un paramètre optionnel `CancellationToken cancellationToken = default` compile sans le jeton, et
l'appel n'est plus annulable avec la requête.

```csharp
// ❌ le jeton existe, il n'est pas transmis
var identity = await userSettingsRepository.GetMailboxSenderIdentityAsync();
// ✅
var identity = await userSettingsRepository.GetMailboxSenderIdentityAsync(cancellationToken);
```

**Consigne** : dans une méthode qui reçoit un `CancellationToken`, tout appel `…Async(` dont la
signature en accepte un le reçoit, y compris quand il est optionnel.

---

## adresse-construite-depuis-un-nom — une adresse fabriquée à partir d'un état civil se valide comme une adresse

**Occurrences : 1** (task-407 — `no-reply-prénom.nom@…` : « J.-P. » et « Lœvenbruck » donnaient une
partie locale invalide, `ParseException` de MimeKit et 500 à l'envoi ; trouvé à la relecture humaine,
aucun test ne couvrait que les accents et les espaces)

Un nom propre contient ce que la partie locale d'une adresse SMTP refuse : point d'initiale (double
point), ligature, parenthèse, écriture non latine. Retirer les accents ne suffit pas.

**Consigne** : construire la partie locale par **liste blanche** (`[a-z0-9]` et un séparateur unique),
translittérer ce que la décomposition Unicode ne ramène pas à l'ASCII, prévoir un repli quand il ne
reste rien, et tester qu'elle **se relit** comme une adresse (`MailboxAddress.TryParse`), pas
seulement qu'elle vaut une chaîne attendue.

---

## S4581 — un `Guid` attendu « n'importe lequel » s'écrit `Arg.Any<Guid>()`, pas `default`

**Occurrences : 1** (task-331, `client-blazor` — `PatientAttachmentDialogTests`, deux
`DidNotReceiveWithAnyArgs().AttachDocumentToPatientAsync(default, default, default)`)

Les analyseurs Sonar du build `client-blazor` traitent l'avertissement en erreur : un `default` passé
pour un `Guid` est lu comme un `new Guid()` vide, et le build casse sans qu'aucun test ne tourne.

```csharp
// ❌ S4581 — « Use Guid.NewGuid() or Guid.Empty »
_patients.DidNotReceiveWithAnyArgs().AttachDocumentToPatientAsync(default, default, default);

// ✅ l'intention dite par l'argument lui-même
_patients.DidNotReceive().AttachDocumentToPatientAsync(Arg.Any<Guid>(), Arg.Any<Guid>(), Arg.Any<CancellationToken>());
```

**Consigne** : dans un `Received` / `DidNotReceive` NSubstitute, ne jamais passer `default` pour un
`Guid`. Écrire `Arg.Any<Guid>()`, ou la valeur attendue.

---

## S6562 — un `DateTime` de test précise son `DateTimeKind`

**Occurrences : 1** (task-331, `client-blazor` — `PatientAttachmentDialogTests`, trois dates de
naissance `new DateTime(1982, 6, 14)`)

Même mécanisme que S4581 : erreur de build dans `client-blazor`.

**Consigne** : `new DateTime(a, m, j, 0, 0, 0, DateTimeKind.Unspecified)` pour une date sans heure
(une date de naissance), `DateTimeKind.Utc` pour un instant. Jamais le constructeur sans `Kind`.

---

## marqueur-derive-apres-filtrage — un drapeau qui résume des lignes se calcule depuis les lignes retenues

**Occurrences : 1** (task-338, reprise au HAG — filtre « Biologie » de la recherche : 23 faux
positifs sur 35 dans une boîte de formation)

Un booléen dénormalisé (`HasBiologyResults`, `HasPatientSummary`, `HasAttachments`…) résume des
lignes enfants. Quand on le pose **avant** le filtrage de ces lignes, il ment dès que toutes sont
écartées : la colonne dit « il y a des résultats », la table n'en contient aucun.

Constaté sur task-338 :
- `CdaParsingService.ProcessBiologyResults` posait `HasBiologyResults = true` en entrée de méthode,
  puis écartait chaque ligne sans valeur (`continue`) ;
- le parseur `interop-cda` rangeait les sections Antécédents en biologie, donc toutes leurs lignes
  étaient écartées ; le document restait marqué, et le mail héritait du marqueur ;
- la lecture recalculait le drapeau depuis les lignes (`MailRepository`, `Count > 0`) : l'écran de
  détail était juste, la recherche, qui filtre sur la colonne, ne l'était pas. **Deux vérités pour
  la même donnée.**

```csharp
// ❌ AVANT — le drapeau dit ce que le parseur a vu passer
document.HasBiologyResults = true;
foreach (var item in items)
{
    if (item.Value == null) continue;
    document.BiologyResults.Add(Map(item));
}

// ✅ APRÈS — le drapeau dit ce qui sera persisté, avec le même critère que le dépôt
foreach (var item in items) { … }
document.HasBiologyResults = document.BiologyResults.Exists(r => !string.IsNullOrEmpty(r.Name));
```

**Consigne** :
- Un drapeau dénormalisé se pose **après** le filtrage, depuis la collection retenue, avec le
  **même critère** que la couche qui persiste (ici : libellé non vide, comme `AddBiologyResultsToDocument`).
- Si la lecture recalcule le drapeau et que l'écriture le stocke, vérifier que les deux calculs sont
  identiques : la recherche lit la colonne stockée, pas le calcul de lecture.
- Une **vérité terrain relevée en exécutant le code sous test** grave ses défauts. `CdaSampleCorpus`
  déclarait la fiche de cardiologie « porteuse de biologie » parce que le parseur le disait. Avant
  d'écrire une valeur attendue, la vérifier dans la source (le CDA lui-même), pas dans la sortie.

**Preuve** : `SearchBiologyFilterFromCdaIntegrationTests` (vraies archives → ingestion PostgreSQL →
`POST /search/semantic`). Rouge sur l'ancien code (la fiche de cardiologie remonte), et rouge par
mutation avec le seul correctif api-mail sur Interop 93 (le compte rendu HPV qualitatif disparaît).

---

## S4143 — une même clé de dictionnaire écrite deux fois d'affilée

**Occurrences : 1** (task-331, `client-blazor` — `ManualAttachmentPanel.razor`, réserver une clé
puis l'écraser après un `await`)

Les analyseurs Sonar du build `client-blazor` signalent en **erreur** deux affectations successives
de la même clé, même séparées par un `await`. Le cas légitime (réserver une entrée pour qu'un rendu
concurrent ne relance pas l'appel, puis la remplir) se réécrit en deux passes distinctes.

```csharp
// ❌ S4143
_names[id] = string.Empty;
_names[id] = (await service.GetAsync(id))?.Name ?? string.Empty;

// ✅ réserver toutes les clés, puis remplir
missing.ForEach(id => _names.Add(id, string.Empty));
var records = await Task.WhenAll(missing.Select(id => service.GetAsync(id)));
foreach (var (id, record) in missing.Zip(records)) { _names[id] = record?.Name ?? string.Empty; }
```

**Consigne** : pour réserver puis remplir une entrée autour d'un appel asynchrone, écrire la
réservation (`Add` / `TryAdd`) et le remplissage dans deux boucles distinctes ; en bonus, les appels
partent en parallèle.

---

## CA1854 — `ContainsKey` puis indexeur : un `TryGetValue`

**Occurrences : 1** (task-331, `api-mail` — `PatientRepository.AttachDocumentToPatientAsync`, relevé par
`/sonar` sur le nouveau code)

```csharp
// ❌ deux recherches dans le dictionnaire
if (!parties.ContainsKey(patientId)) { return NotFound; }
...
return Attached(parties[patientId]);

// ✅ une seule, et la valeur nommée
if (!parties.TryGetValue(patientId, out var chosen)) { return NotFound; }
...
return Attached(chosen);
```

**Consigne** : dès qu'un `ContainsKey` garde un accès par indexeur à la même clé, écrire
`TryGetValue(key, out var value)` et utiliser `value`.

---

## test-de-rejet-attribuable — un test de refus doit échouer pour la raison qu'il nomme

**Occurrences : 2** (task-348, `/develop` — repéré par mutation, avant la revue ; task-515, `/develop` — idem)

Un test « l'hôte X est rejeté » peut passer alors que la règle qu'il prétend éprouver est
absente : il suffit qu'une **autre** règle rejette X avant elle. Constaté sur task-348 :
`DiscoverAsync_XmlPointingToAnIpLiteral_IsRejected` restait **vert** une fois le garde des IP
littérales retiré, parce que le DNS scripté du test ne connaissait pas le littéral et que
l'hôte était refusé comme « ne se résout pas ». Les quatre cas (127.0.0.1, 10.0.0.1, …) étaient
en outre tous non publics : le contrôle des plages les aurait refusés de toute façon.

**Consigne** :
- Pour chaque règle de refus, au moins un cas que **seule** cette règle refuse. Ici : une IP
  littérale **publique** (`203.0.113.10`), que le contrôle des plages laisse passer.
- Les doublures se comportent comme le vrai fournisseur sur le point testé : le DNS réel rend un
  littéral tel quel, le DNS scripté aussi.
- Prouver par mutation : retirer la règle, voir le test rougir **sur son assertion**, restaurer.
  Un test qui reste vert sous mutation est un vert qui ment, pas une couverture.

**Preuve** : `AutoconfigServiceTests.DiscoverAsync_XmlPointingToAnIpLiteral_IsRejected`,
cas `203.0.113.10` et `[2001:db8::25]` rouges sans le garde, verts avec.

**Récidive task-515 (api-mcp, tests WireMock)** : `RestoreMessages_ToAFolderThatIsNotAnExistingDestination` et
`DeleteMessages_FromAnUnknownFolder` restaient **verts** une fois la garde retirée. Les en-têtes des messages n'étaient pas
simulés : WireMock rendait 404 à leur lecture, et l'outil échouait en `not_found` avant d'atteindre la garde. **Consigne
WireMock** : dans un test de refus, simuler **toutes** les réponses dont l'outil a besoin pour réussir, puis affirmer le
**code** du refus, pas seulement `IsError`. Seule la règle testée peut alors refuser.

---

## premisse-de-test-integration — un test d'intégration affirme d'abord que le chemin éprouvé a eu lieu

**Occurrences : 4** (task-494, /develop — le cas d'échec de bout en bout « un non-lu du fil rangé dans un autre
dossier ne compte pas » restait vert sous la mutation qui comptait tous les dossiers. Les UID repartent à 1 dans chaque
dossier : le message rangé dans `Sent` portait l'UID d'un message de la page, et passait pour un message de la page,
lu. Corrigé par deux messages sans rapport déposés d'abord dans `Sent`, et par la prémisse affirmée « son UID n'est
celui d'aucun message de la page ». **Deux dossiers d'un même test ne se distinguent jamais par l'UID seul** ;
task-462, revue anticipée — le test unitaire de la clôture sur échec de remise simulait
`FindDeliveryFailuresAsync`, alors que rien dans la boîte ne classait l'accusé : la clôture ne se produisait jamais en
vrai. Prouvé depuis par un test d'intégration où seul le chemin de la boîte est emprunté ; task-339 — deux fois sur la
même task, repérées par mutation)

Un test d'intégration peut passer alors que le chemin qu'il prétend éprouver n'a jamais été emprunté :
une précondition manquante le fait sauter, et le défaut ne peut alors pas se produire. Constaté deux fois :
- **trace du déplacement** : le test restait vert sous la mutation « contexte lu après la ré-indexation ».
  Le dossier cible, créé par un autre client, n'avait pas encore de ligne `MailFolders`. Sans sa
  génération, `RekeyMovedMailsAsync` saute la ré-indexation, et la ligne restait lisible sous le chemin
  source ;
- **serveur sans UIDPLUS** : le test était vert sur le code d'avant. Rien ne prouvait que la session avait
  bien perdu UIDPLUS, jusqu'à ce que le test affirme l'UID de destination nul.

**Consigne** :
- Écrire, dans le test, l'assertion qui prouve que la **prémisse** est réunie : la ligne a bien été
  ré-indexée, la session n'a pas rendu d'UID, le chemin de repli a bien été pris. Son message dit
  « le test n'éprouve rien », pas « le code est faux ».
- Créer la précondition comme l'application la crée (lister les dossiers avant de déplacer), pas par
  un raccourci qui la saute.
- Prouver par mutation (cf. `test-de-rejet-attribuable`) : un test qui reste vert sous mutation désigne
  d'abord une prémisse absente.

**Preuve** : `FolderOperationsEndToEndTests.MovingMessages_…_AndTracesTheMoveWithItsSubject` (mutation
verte avant la garde, rouge après) ; `OnAServerWithoutUidPlus_…` (UID de destination affirmé nul).

---

## S1313 — une borne de plage réseau ne s'écrit pas comme une adresse en dur

**Occurrences : 1** (task-348, `/sonar` — 11 hotspots sur `NonPublicNetworkAddress`)

La règle signale toute adresse IP littérale dans une chaîne (`IPAddress.Parse("10.0.0.0")`) comme un
hotspot « adresse codée en dur ». Pour une table de plages non publiques, ce sont des bornes de
réseau, pas des adresses à joindre : la règle se trompe de sens, mais chaque ligne laisse un hotspot
`TO_REVIEW` qui bloque le Quality Gate du nouveau code. Marquer « safe » sur le serveur ne suit pas
le code : le statut se perd sur un autre serveur ou une re-création du projet.

```csharp
// ❌ AVANT — 11 hotspots
(IPAddress.Parse("10.0.0.0"), 8),
(IPAddress.Parse("fc00::"), 7),

// ✅ APRÈS — mêmes réseaux, construits en octets, la notation usuelle en commentaire
(V4(10, 0), 8),         // 10.0.0.0/8 — privée
(V6(0xFC, 0x00), 7),    // fc00::/7 — unique locale
// IPAddress.IPv6Any / IPv6Loopback pour :: et ::1
```

**Consigne** : une adresse IP qui sert de borne ou de constante de réseau se construit en octets
(ou par les constantes d'`IPAddress`), avec sa notation usuelle en commentaire. Une adresse à
joindre, elle, vient de la configuration, jamais du code.

---

## CA1845 — `AsSpan` / `string.Concat` : sans objet dans une expression traduite en SQL

**Occurrences : 1** (task-339 — `FolderRepository.RenameFolderAsync`, deux `ExecuteUpdate`)

L'analyseur propose de remplacer `a + b.Substring(n)` par `string.Concat(a, b.AsSpan(n))`. Dans un
lambda que **EF Core traduit en SQL** (`Where`, `Select`, `SetProperty` d'`ExecuteUpdate`), c'est
impossible : un arbre d'expression ne peut porter ni `Span` ni `AsSpan`, et la forme d'origine est
exactement celle qu'EF traduit (`@p || substr(...)`).

```csharp
// CA1845 ne s'applique pas ici : expressions traduites en SQL par EF Core,
// un arbre d'expression ne peut porter ni Span ni AsSpan.
#pragma warning disable CA1845
await db.Mails
    .Where(m => m.FolderPath == oldPath || m.FolderPath.StartsWith(oldPrefix))
    .ExecuteUpdateAsync(set => set.SetProperty(
        m => m.FolderPath, m => newPath + m.FolderPath.Substring(oldPath.Length)));
#pragma warning restore CA1845
```

**Consigne** : dans une expression EF, garder `Substring` et suspendre CA1845 **localement**, la raison
écrite au-dessus (même forme que CA1862 dans `PatientRepository`). Hors EF (code exécuté en mémoire),
la règle s'applique normalement.

---

## CA1866 — `StartsWith(char)` : sans objet dans une expression traduite en SQL

**Occurrences : 2** (task-499, `/sonar` — `KeepMessageIdChevronsAsync` d'un test d'intégration, `!m.MessageId.StartsWith("<")` dans un `ExecuteUpdateAsync` : même justification, même `#pragma` ; task-454 — `MailHandlingQueries.WithState`, `m.MessageId.StartsWith("<") && m.MessageId.EndsWith(">")`
dans un `Where` EF Core, ×2)

Même cas que CA1845 ci-dessus : l'analyseur propose la surcharge `char`, mais l'expression est **traduite en SQL**, et
la surcharge `string` est celle que le fournisseur Npgsql traduit. Changer la surcharge dans un arbre d'expression,
c'est parier sur la traduction d'une requête de données médicales sans l'avoir vérifiée (règles de codage d'api-mail,
« contexte données médicales »).

```csharp
// CA1866 ne s'applique pas ici : expression traduite en SQL par EF Core, la surcharge string est celle que Npgsql
// traduit (même cas que CA1845, conventions/csharp.md).
#pragma warning disable CA1866
private static IQueryable<Guid> WithState(IQueryable<Mail> mails, IQueryable<MailHandlingState> states) =>
    mails.Where(m => states.Any(h => … m.MessageId.StartsWith("<") && m.MessageId.EndsWith(">") …));
#pragma warning restore CA1866
```

**Consigne** : dans une expression EF, garder la surcharge `string` et suspendre CA1866 **localement**, la raison
écrite au-dessus, **dès l'écriture** de la requête. Hors EF (code exécuté en mémoire), la règle s'applique : écrire
`StartsWith('<')`.

---

## CA1826 — `FirstOrDefault()` sur une liste indexable : l'indexeur

**Occurrences : 1** (task-454 — `/sonar`, ×3 : `(await repo.GetTargetsAsync(…)).FirstOrDefault()` deux fois dans
`MailHandlingService`, et `(await TargetsAsync(…)).FirstOrDefault()` dans `MailHandlingRepository`, sur des
`IReadOnlyList<T>` rendus par un dépôt)

`Enumerable.FirstOrDefault()` sur un `IReadOnlyList<T>` passe par l'énumérateur alors que la liste sait répondre par son
indexeur. Le motif apparaît quand une méthode qui cherche **un** élément réutilise la méthode qui en cherche
**plusieurs**.

```csharp
// ❌ AVANT
var target = (await handling.GetTargetsAsync(folderPath, [uid], cancellationToken)).FirstOrDefault();

// ✅ APRÈS — un helper privé, une fois par classe
private static HandlingTarget? FirstOf(IReadOnlyList<HandlingTarget> targets) => targets.Count > 0 ? targets[0] : null;
var target = FirstOf(await handling.GetTargetsAsync(folderPath, [uid], cancellationToken));
```

**Consigne** : sur un `IReadOnlyList<T>` / `List<T>` / tableau **en mémoire**, pas de `First`, `FirstOrDefault`,
`Last`, `LastOrDefault` ni `Count()` : l'indexeur et `Count` / `Length`. Ne s'applique pas à un `IQueryable` (EF
traduit `FirstOrDefault` en `LIMIT 1`).

---

## unicite-garantie-par-la-base — un verrou de processus n'est pas une garantie entre réplicas, et un correctif d'écriture vaut pour ses chemins jumeaux

**Occurrences : 3** (task-473, /develop — contacts CDA : « vérifier puis insérer » sans index unique, trois résultats du même patient consommés en parallèle créaient trois contacts ; index partiels par boîte, le perdant enrichit le gagnant ; task-486, revue anticipée B4 — la pose d'un tag **utilisateur** créait son tag et sa pose
sans la reprise sur conflit que les voies IA et catégorie avaient depuis AUD-36 : double clic ou deux personnes de la
boîte → 23505 sur `IX_Tags_Code` ou `IX_MailTags_MailId_TagId`, rendu en erreur générique. Trois écrivains de `Tags`
dans le même fichier, un seul oublié ; task-344, AUD-18 b — promotion « en-têtes seuls » → contenu analysé)

Deux défauts dans la même méthode, `MailRepository.UpdateExistingMailWithContentAsync` :

- **Le garde était local au processus.** La promotion était sérialisée par un `SemaphoreSlim`
  (`enrich:{email}:{folder}`) et protégée par une lecture « déjà promu ? » faite **avant**
  l'écriture. Deux réplicas lisaient tous deux « non », puis écrivaient chacun un contenu et un jeu
  de documents médicaux : l'index `IX_MailContents_MailId` n'était pas unique. Le dossier patient
  montrait le compte rendu deux fois.
- **Le correctif d'atomicité n'avait été posé que sur un des deux chemins.** AUD-36 (task-342) avait
  mis l'insertion d'un mail neuf (`PersistNewMailAsync`) dans une transaction couvrant le chaînage de
  versions et les étiquettes. La promotion, son **jumeau** (même matériau, mail déjà présent), gardait
  ces écritures hors transaction : une panne après le `SaveChanges` laissait le mail « analysé » sans
  ses étiquettes, et il n'était jamais rejoué.

**Consigne** :
- Une règle « au plus une ligne par X » se garantit **en base** (index unique), jamais par un verrou
  ni par une lecture préalable. Le verrou (local ou Redis) n'est qu'une **économie** de travail ; le
  perdant de la course reçoit la violation d'unicité **nommée** (`ConstraintName`) et la traite comme
  « déjà fait », sans journaliser d'erreur.
- Un correctif sur un chemin d'écriture (atomicité, garde, détection) se reporte sur ses **chemins
  jumeaux** dans la même task : chercher les autres méthodes qui écrivent la même table avec le même
  matériau (ici, l'écrivain listé par `MailContentWriterScanTests` à côté de celui qu'on corrige).
- La preuve rejoue la course avec **deux contextes indépendants** et un intercepteur qui les retient
  ensemble juste avant l'écriture, sur une base construite par le coureur de production (l'index
  n'existe pas sur la fixture `EnsureCreated` d'avant le modèle).

**Preuve** : `MailPromotionUniquenessTests.TwoReplicasPromotingTheSameHeaderOnlyMail_…` (rouge sur
develop : 2 contenus, 2 documents, 4 lignes de biologie) et `APromotionFailingAfterItsDocuments_…`
(rouge sur develop : contenu et documents committés malgré la panne) ; `MailRepositoryUserTagRaceTests` (task-486,
gagnant inséré hors bande par `Fixtures/BeforeCommandInterceptor`, désormais partagé : 23505 sans la reprise).
Avant d'écrire dans `Tags` ou `MailTags`, lister **tous** leurs écrivains (`grep -n "Tags.Add\|MailTags.Add"`) : chacun
passe par `CreateTagOrReadWinnerAsync` / `PoseMailTagOrKeepWinnerAsync`.

---

## declencheur-reellement-atteint — un traitement accroché à un cycle existant hérite de ses conditions de déclenchement

**Occurrences : 1** (task-344, extension « reprise des étiquetages IA » — attrapé par la passe qualité, angle altitude,
avant le push)

La reprise des étiquetages IA manqués a d'abord été accrochée à la fin de `BackgroundSyncService.SyncAllFoldersAsync`,
« la synchronisation de fond, par boîte ». Les tests unitaires de l'accroche étaient verts. Mais cette synchronisation
complète ne part que du **bouton du praticien** (`SyncController`, `forceManual: true`) : sans lui, elle est coupée par
`EnableFullSync=false`, réglage par défaut. La reprise n'aurait presque jamais tourné, en production comme au banc.

**Consigne** :
- Avant d'accrocher un traitement à un cycle existant (synchronisation, consommateur, tâche planifiée), **remonter ses
  appelants jusqu'au déclencheur réel** (`grep` des appels, réglages par défaut, flags) et l'écrire dans la doc du
  traitement : qui l'appelle, à quelle fréquence, sous quelle condition.
- Un test d'accroche (« X est appelé en fin de Y ») ne prouve rien si Y ne tourne pas : la DOD qui nomme un déclencheur
  nomme aussi sa fréquence attendue.
- Un traitement de rattrapage se branche sur le geste que **tout** praticien actif provoque (ici : l'enrichissement),
  borné par une cadence partagée entre réplicas, jamais sur une fonction optionnelle.

**Preuve** : `ImapServiceEnrichmentCoverageTests.EnrichEmailsAsync_SchedulesTheAiTaggingRecovery_…` (mutation : planificateur
jamais appelé → rouge) ; `AiTaggingRecoverySchedulerTests` (cadence, identité, panne Redis).

---

## S3358 — pas d'opérateur ternaire imbriqué

**Occurrences : 2** (task-400 — `PostgresAuditReader.Source`, `a ? x : b ? y : z` né de la passe qualité ; task-334 — `EnrichedMailPersistence`, la raison de ne pas notifier un nouveau
mail, écrite `a ? "x" : b ? "y" : null`)

Un ternaire dans la branche d'un autre se lit mal et Sonar le signale dès qu'il apparaît dans du code
neuf. Le motif naît quand on condense une suite de cas en une seule expression.

```csharp
// ❌ AVANT
var skipReason = !isIncrementalSync ? "initialSync"
    : MailFolderNamingRule.IsSelfActionName(folder) ? "selfActionFolder"
    : null;

// ✅ APRÈS — une petite méthode, un retour par cas
private static string? SkipReasonOf(MailDto mail, bool isIncrementalSync)
{
    if (!isIncrementalSync)
    {
        return "initialSync";
    }

    return MailFolderNamingRule.IsSelfActionName(mail.FolderPath) ? "selfActionFolder" : null;
}
```

**Consigne** : au-delà de deux issues, une méthode à retours successifs, ou une expression `switch`.

---

## portabilite-linux — une bibliothèque et ses tests ne dépendent ni de la culture ni d'un chemin Windows

**Occurrences : 1** (task-366 — `interop-cda` : **41 tests rouges sous Linux**, verts sous Windows, que
personne ne voyait parce que la CI ubuntu du package ne jouait que le build. Trois causes :
`DateTime.Parse("30/12/1899")` dans l'initialiseur statique de deux constructeurs de CDA (levée en culture
invariante, celle d'un conteneur), `Path.Combine(@"C:\Temp", …)` dans un test, et un séparateur `\` en dur
dans un chemin produit)

Le défaut ne vit pas dans les tests seulement : un `DateTime.Parse` d'un littéral rend le code **dépendant
de la culture de l'hôte**. Sur un serveur Linux ou un conteneur, la culture est invariante, et le type
entier devient inutilisable (`TypeInitializationException`).

```csharp
// ❌ AVANT — dépend de la culture, lève en culture invariante
private static readonly DateTime DefaultDate = DateTime.Parse("30/12/1899");
var dir = Path.Combine(dest, $"IHE_XDM\\{subset}");
_testDirectory = Path.Combine(@"C:\Temp", $"Tests_{Guid.NewGuid()}");

// ✅ APRÈS — construit, segmenté, temporaire du système
private static readonly DateTime DefaultDate = new(1899, 12, 30);
var dir = Path.Combine(dest, "IHE_XDM", subset);
_testDirectory = Path.Combine(Path.GetTempPath(), $"Tests_{Guid.NewGuid()}");
```

**Consigne** :
- jamais de `DateTime.Parse` / `Convert.ToDateTime` sur un littéral : un `new DateTime(...)`, ou un
  `ParseExact(…, CultureInfo.InvariantCulture)` pour une donnée lue ;
- jamais de lecteur (`C:\`, `D:\`) ni de `\` dans un chemin : `Path.Combine` par segments,
  `Path.GetTempPath()` ou `Directory.CreateTempSubdirectory()` ;
- un test qui lit des données propres à un poste s'**ignore** (`Skip` posé par un attribut qui teste la
  présence des données), il n'échoue pas et ne passe pas à vide ;
- une suite dont un consommateur tourne sous Linux se **joue sous Linux** avant la PR (`docker run
  mcr.microsoft.com/dotnet/sdk:10.0 … dotnet test`), et sa CI la joue à chaque push.

---

## CA1875 — `Regex.Count`, pas `Regex.Matches(...).Count`

**Occurrences : 1** (task-334, ×2 — garde de source `MassTransitSingleRetryPolicyScanTests`)

`Matches(...).Count` construit une collection de correspondances pour n'en lire que la taille.
`Count(source)` compte sans rien allouer, et vaut aussi pour les regex générées (`[GeneratedRegex]`).

**Consigne** : pour compter des correspondances, `MaRegex().Count(texte)`. Les scans de source des
tests d'architecture sont le terrain habituel de ce motif.

---

## asynclocal-hors-requete-de-test — une capture portée par `AsyncLocal` ne voit pas les requêtes du serveur de test

**Occurrences : 1** (task-367 — capture des journaux de l'emballage IHE_XDM dans
`IheXdmEnvelopeSendEndToEndTests` : portée par un `AsyncLocal` ouvert dans le test, elle est restée
**vide**, les requêtes de `UseCaseHttpHost` ne suivant pas le flux d'exécution du test. La garde
`Assert.NotEmpty` l'a vu ; sans elle, l'assertion « aucune donnée de santé » passait à vide)

`LoggedErrorSentinel` repose sur le même mécanisme : il est probable qu'il ne voie pas non plus les
erreurs journalisées **côté requête** dans ces suites. À instruire (task à ouvrir), sans le supposer
ni l'écarter.

**Consigne** :
- toute capture de journaux lue par un test d'intégration HTTP est **prouvée non vide** avant
  d'affirmer une absence (convention e2e `precondition-du-negatif`, même geste côté .NET) ;
- dans la collection « UseCases » (jouée en série), une capture **globale** vidée en tête de test
  est fiable ; un `AsyncLocal` ne l'est pas.

---

## Exécution des tests — jamais de `--artifacts-path` hors du dépôt

**Occurrences : 1** (task-356 — `/review` : `dotnet test HealthPlatform.Api.Mail.sln
--artifacts-path <dossier temporaire>` → **177 faux échecs** dans `mss.mail.integration.tests`, plus
des échecs dans `api.tests` et `application.tests` : « Répertoire src/ introuvable depuis …\artifacts\bin\… » ;
rejoué compilé dans le dépôt : 0 échec)

Plusieurs tests d'api-mail retrouvent les fichiers du dépôt (`src/`, `src/Api/appsettings.json`) **en
remontant depuis le dossier de leurs binaires**. Compilés hors du dépôt, ils ne les trouvent plus.
Le rouge est alors faux, et il masque les vrais.

Le détour paraît tentant quand un AppHost ou Visual Studio verrouille `bin/` (« The file is locked
by: mss.mail.api.exe, devenv.exe »).

**Consigne** :
- valider (`/develop`, `/review`) **toujours dans le dépôt** : `dotnet build` / `dotnet test`
  sans `--artifacts-path` ;
- si `bin/` est verrouillé, demander à l'humain d'arrêter son AppHost ou de fermer la solution :
  ne pas contourner ;
- un `--artifacts-path` reste acceptable **seulement** pour un test ciblé qui ne lit aucun
  fichier du dépôt (exemple : `FeatureFlagEndpointIntegrationTests`). Le noter dans le Develop log.

---

## restauration-de-mutation — une mutation s'annule depuis une copie, jamais par `git checkout`

**Occurrences : 1** (task-326, `/develop` — preuve par mutation sur `BaseRepository.cs`)

La preuve par mutation (règle 1b) se joue sur un fichier qui porte souvent le correctif **non encore
commité**. `git checkout -- {fichier}` pour « annuler la mutation » le ramène à `HEAD` : le correctif
part avec la mutation. Constaté sur task-326 : le correctif du provisionnement a disparu, et seule une
copie prise avant la mutation l'a rendu. Sans elle, le cycle aurait continué sur le code d'avant, avec
des tests qui l'auraient alors fait rougir plus tard, sans raison apparente.

**Consigne** :
- copier le fichier avant de le muter (`cp {fichier} {scratchpad}/…bak`), restaurer depuis la copie ;
- ou commiter le correctif d'abord : `git checkout` redevient alors sûr ;
- après restauration, relire le `git diff --stat` du fichier : il doit montrer le correctif.

## mutants-en-un-seul-build — plusieurs preuves rouges se jouent dans une copie, derrière une variable d'environnement

**Occurrences : 1** (task-654, `/develop` : 20 mutants rejoués contre l'intégration en ≈ 7 min, un build au lieu de vingt)

**Consigne** : dès qu'une task demande plus de trois preuves par mutation :
- créer une copie `git worktree add --detach {scratchpad}/mut HEAD`, et n'y muter que `src/` ; la branche reste intacte ;
- poser chaque mutant derrière un interrupteur (`Mut.On("B1a")`, qui lit `MUTANT`) : un seul build, puis un `dotnet test --no-build`
  filtré par mutant, quatre en parallèle au plus ;
- faire écrire un journal à l'interrupteur : **zéro passage = le mutant n'a pas été exécuté**, son « vert » ne prouve rien ;
- lire l'assertion de chaque rouge, puis `git worktree remove`.

## ressource-resx-perimee — une XSL modifiée n'est pas recompilée par un build incrémental

**Occurrences : 1** (task-368, `/develop` — interop-cda, `style.xsl`)

Les feuilles XSL d'`Interop.Cda` sont embarquées par `ResXFileRef` : le fichier `.resx` ne change
pas quand la XSL change, et le build incrémental garde la ressource compilée d'avant. Les tests
restent rouges (ou verts) sur l'ancienne transformation, sans rapport avec le code lu.

**Consigne** : après toute modification d'une ressource référencée par un `.resx` (XSL, gabarit),
construire avec `dotnet build --no-incremental` avant de lancer les tests, et relire le résultat
de la transformation plutôt que le seul code de test.

## scope-d-operation-par-action — toute action de contrôleur ouvre un scope d'opération

**Occurrences : 1** (task-384, `/develop` — api-mail, `BuildInfoController`)

Le test d'architecture `ControllerOperationScopeScanTests.EveryControllerActionOpensAnOperationScope`
refuse une action de contrôleur qui n'enveloppe pas son corps dans
`using (logger.BeginOperationScope("Nom")) { … }` : ses journaux sortiraient sans propriété
`Operation`, introuvables par opération dans Seq. Une action « trop simple pour journaliser »
(`=> Ok(provider.Get())`) le déclenche quand même, et seulement au passage complet des tests.

**Consigne** : tout nouveau contrôleur reçoit `ILogger<TController>` dans son constructeur primaire, et
chaque action ouvre `BeginOperationScope` avec le nom de la méthode sans `Async` (préfixé `Domaine.`
si ce nom existe déjà ailleurs). Écrire le scope en même temps que l'action, y compris pour une
action d'une ligne.

## exportateur-prometheus-aligne — l'exportateur Prometheus monte avec le cœur OpenTelemetry

**Occurrences : 1** (task-385, `/develop` — api-mail, `/metrics` vide du 17 au 20/10/2026)

`OpenTelemetry.Exporter.Prometheus.AspNetCore` est un paquet **beta** qui s'appuie sur des types
internes du cœur `OpenTelemetry`. Le commit « Update package » du 17/10/2026 a monté le cœur en
1.20.0 et laissé l'exportateur en 1.16.0-beta.1. Chaque collecte échouait alors avec
`TypeLoadException: OpenTelemetry.Internal.MathHelper`, et `/metrics` répondait **200 sans aucune
série** : pas d'erreur visible, mais tous les tableaux de bord Grafana vides. Le build, les tests
unitaires (qui lisent les instruments par `MeterListener`, sans exportateur) et le démarrage
restaient verts.

**Consigne** : à chaque montée des paquets `OpenTelemetry*` dans `Directory.Packages.props`, monter
`OpenTelemetry.Exporter.Prometheus.AspNetCore` à la **même version mineure** (suffixe `-beta.N`). La
preuve est un test qui lit `/metrics` à travers `ConfigureOpenTelemetry()` et y trouve une série
attendue (`AiConsumptionMetricsEndpointIntegrationTests`). Pour diagnostiquer un `/metrics` vide,
lire l'EventSource `OpenTelemetry-Exporter-Prometheus` (événement `FailedExport`).

## S107 — un `[LoggerMessage]` à plus de six propriétés dépasse la limite de paramètres ; une recherche se passe en enregistrement

**Occurrences : 2** (task-437, `/sonar` — `SemanticSearchRepository` : `SearchByVectorIndexAsync` à 9 paramètres et
`ExactMedicalDocumentsAsync` à 8, faute d'objet de requête ; task-385, `/sonar` — api-mail, `AiCallRecorder`)

**Méthode de dépôt ou de service** : une recherche qui fait circuler entre méthodes privées le même quadruplet (vecteur
ou termes, nombre, seuil, dossier) le porte dans un `private sealed record` (`VectorQuery`) dès la première méthode,
pas après Sonar. Le contexte de données et le jeton d'annulation restent des paramètres à part.

**`[LoggerMessage]`** :

Une méthode `[LoggerMessage]` compte le `ILogger` dans ses paramètres : au-delà de **six propriétés
structurées**, elle dépasse les 7 paramètres de S107. Ne pas regrouper les propriétés dans un objet
(elles cesseraient d'être filtrables dans Seq) : pour une trace à 7 propriétés ou plus, écrire
`logger.LogInformation("gabarit {A} {B} …", a, b, …)` — mêmes propriétés structurées, et un coût
négligeable quand la trace accompagne une opération réseau.

## SYSLIB1045 — une expression régulière fixe s'écrit `[GeneratedRegex]`, y compris dans un test

**Occurrences : 5** (task-444, `/sonar` — variante **EF**, avec le hotspot S6444 (« pas de délai d'expiration ») sur la même ligne : `Regex.Replace(MailDataContext.SearchNormalize(p.LastName), "[^[:alnum:]]", "")` écrit dans une requête EF pour qu'EF le traduise en `regexp_replace`. `[GeneratedRegex]` n'y a pas de sens : la regex est destinée à PostgreSQL, pas au processus. Déclarer la fonction SQL à EF (`MailDataContext.RegexpReplace`, `HasDbFunction(...).HasName("regexp_replace").IsBuiltIn()`), comme `search_normalize`, et passer le motif PostgreSQL en constante nommée ; task-432, `/sonar` — `BusMessageMinimalIdentityEndToEndTests` : `Regex.IsMatch(comment, @"…")` dans une assertion `Assert.All`. Une assertion n'est pas une exception : classe `partial` + `[GeneratedRegex]` ; task-426, `/sonar` — ×2, `RegistryAccountCacheEndpointIntegrationTests` : deux formes SQL d'un intercepteur EF déclarées `static readonly Regex … = new(@"…")`. Une `Regex` en champ statique est aussi un motif constant ; task-405, `/sonar` — `EveryControllerActionIsTracedTests` : `Regex.Matches(sources, @"AuditActionType\.(\w+)")` ; task-385, `/sonar` — api-mail, `AiConsumptionMetricsEndpointIntegrationTests`)

`Regex.Match(texte, @"motif")` avec un motif constant est signalé, tests compris. Rendre la classe
`partial` et déclarer `[GeneratedRegex(@"motif", RegexOptions.None, matchTimeoutMilliseconds: 5000)]
private static partial Regex Nom();`, puis appeler `Nom().Match(texte)`.

## S1118 — une classe qui n'a que des membres statiques est `static`

**Occurrences : 1** (task-386 — `FhirBundleParser` : ses méthodes d'instance ont disparu avec les anciennes
stratégies de recherche, la classe ne garde que des `public static`)

Quand une refonte retire les derniers membres d'instance d'une classe, la déclarer `static` dans le même
commit. Sonar ne le dit qu'après coup, et c'est une modification d'une ligne.

---

## mutation-restauree-sans-date — une mutation restaurée doit porter la date du jour

**Occurrences : 2** (task-512, `/develop` — script de mutation par `shutil.copy` / `shutil.move` écrit sans relire cette
entrée : après la série, la suite complète rendait 2 rouges sur un code restauré, le binaire de M11 n'ayant pas été
recompilé. Corrigé par `os.utime` après chaque restauration ; task-388, `/develop` — repéré parce que M19 rougissait le
test de M17)

Une série de mutations par copie et restauration (`cp` / `shutil.move` du fichier sauvegardé) peut
mentir en silence. Le fichier restauré reprend la date de la **copie**, antérieure aux binaires
compilés avec la mutation : MSBuild juge le projet à jour et ne le recompile pas. La mutation
suivante s'exécute alors sur un binaire **encore muté**, et ses rouges appartiennent à la
précédente. Constaté sur task-388 : M18 et M19 (service applicatif) rougissaient les tests de M17
(dépôt d'infrastructure, jamais recompilé) ; la vérification « restauré → vert » rendait encore
2 rouges.

**Consigne** :
- Après chaque restauration, `touch` le fichier (`os.utime(path, None)`), ou restaurer par
  `cp` sans `-p`, qui donne la date du jour.
- Toujours terminer la série par « code restauré → tous verts ». Un rouge à cette étape signale
  des binaires périmés, pas un défaut.
- Une mutation dont les tests rouges ne sont pas **ceux qu'elle vise** est suspecte : la rejouer
  seule, sur un build propre.

**Preuve** : task-388, M18 et M19 rejouées après `touch` — chacune rouge sur son seul test
(`TheCdaEnrichment_FillsTheSpecialty…`, `…NeverReplacesAKnownSpecialty`), puis 7/7 verts.


---

## scan-de-source-multiligne — un test de convention par regex lit l'appel ET ses lignes suivantes

**Occurrences : 1** (task-397)

Un scan de sources qui cherche `SetProperty(…FolderPath` sur **une** ligne est vert sur un appel
écrit en deux lignes (`SetProperty(` puis, à la ligne, la propriété). La mutation qui retirait la
garde est restée verte : le test protégeait du code qui n'existait plus.

**Consigne** : une regex de test de convention couvre l'appel sur plusieurs lignes
(`RegexOptions.Singleline`, `[^;]*?` jusqu'à la fin de l'instruction), et le test est **prouvé
rouge par mutation** avant d'être cru.

---

## mutation-non-constante — une mutation `if (false)` ne compile pas : ce n'est pas un rouge

**Occurrences : 1** (task-397)

`if (false)` déclenche CS0162 (code inaccessible), traité en erreur : le build échoue, et un script
qui confond « build rouge » et « test rouge » annonce une preuve qui n'existe pas.

**Consigne** : neutraliser une condition par une expression **non constante**
(`&& string.Empty.Length > 0`), et n'accepter un rouge qu'avec `build=0` et le test en échec.

---

## substitut-garde-la-reference — ne jamais compléter une collection déjà confiée à un cache ou un bus

**Occurrences : 1** (task-397)

`GetFoldersAsync` confiait sa liste au cache, puis y ajoutait les BAL déléguées pour la réponse.
Redis avait sérialisé la liste propre à l'appel, mais un substitut NSubstitute garde la
**référence** : `ReceivedCalls()` montrait une écriture de dossiers délégués. Dans un cache en
mémoire, la fuite aurait été réelle.

**Consigne** : une collection passée à un cache, un bus ou un dépôt n'est plus modifiée ; la
réponse se construit dans une **nouvelle** collection (`[.. propres, .. délégués]`).

---

## scan-lit-les-commentaires — un test de convention par texte voit aussi les commentaires

**Occurrences : 1** (task-397)

`MetricCaptureSerialisationScanTests` cherche le mot `MeterListener` dans le texte des tests ; un
commentaire qui le cite suffit à faire échouer la convention.

**Consigne** : dans un commentaire, nommer le mécanisme sans le jeton que scrute la convention
(« un écouteur de mesures »).

---

## journal-sans-donnee-tous-les-producteurs — un test « rien dans les journaux » observe tous les producteurs du chemin

**Occurrences : 1** (task-397, trouvé en revue)

Le parcours délégué affirmait qu'aucun journal ne portait ni pièce jointe ni sous-dossier, et il
était vert. Mais la capture Serilog n'était branchée que sur les services de la fixture : les
journaux des **contrôleurs** du serveur de test passaient par la journalisation Microsoft. Le
`[DownloadAttachment] … Attachment={Attachment}` du contrôleur publiait pourtant un nom de patient,
et ASP.NET Core faisait de même (`FileDownloadName`). Une fois le serveur de test branché sur la
même capture, le test est passé au rouge sur trois fuites.

**Consigne** :
- un test qui prouve une **absence** dans les journaux branche sa capture sur **chaque** hôte
  qui produit des journaux pendant le geste (fixture **et** serveur HTTP de test), derrière le même
  puits qu'en production. Il vérifie ensuite la capture par mutation : réinjecter la fuite et voir
  le rouge ;
- un masquage par contenu (« la valeur contient un chemin ») ne voit pas une valeur **voisine** du
  chemin. Une propriété qui nomme un objet (pièce jointe, dossier, objet) se masque **entière** dès
  que l'événement porte le chemin ;
- un masquage par expression régulière court jusqu'au **vrai délimiteur** (fin de ligne, `/` de la
  route, `?`), jamais jusqu'à un caractère légal dans la donnée (espace, apostrophe). Le jeu de test
  contient des noms qui en portent.

---

## CA1860 — sur une `List` ou un tableau, `Count > 0` plutôt que `Any()`

**Occurrences : 1** (task-537 — `/sonar`, `InsOf(s.Xml).Any()` dans un prédicat de test, alors qu'`InsOf` rend une
`List<string>`)

`Any()` sur une collection qui connaît déjà sa taille passe par LINQ pour rien. Sonar le signale dès que le type
statique est une `List`, un tableau ou une `ICollection`. CA1859 pousse justement les helpers privés à rendre leur
type concret : un `.Any()` écrit sur leur résultat lève alors CA1860.

**Consigne** : quand le type rendu est une `List` ou un tableau, écrire `.Count > 0` (`.Length > 0` pour un
tableau). Garder `Any()` pour un `IEnumerable` paresseux ou pour une requête EF.

---

## S1155 / CA1827 — `Count(prédicat) > 0` signalé ; mais un prédicat à effet de bord ne passe pas à `Any()`

**Occurrences : 1** (task-397)

`entryKeys.Count(index.Remove) > 0` retirait chaque clé de l'index et disait si une l'avait été.
Sonar demande `Any()`, qui s'arrête au **premier** vrai : la correction mécanique aurait laissé des
clés dans l'index.

**Consigne** : ne jamais confier un effet de bord à un prédicat LINQ. Une boucle explicite
(`removed |= index.Remove(key)`) dit ce qu'elle fait, et la règle se tait.

---

## document-medical-identifiant-propre — un document qui emprunte le circuit CDA porte un `DocumentId` propre

**Occurrences : 1** (task-389 — trouvé par la revue de `/review`, pas par un outil)

`MailRepository` range les pièces d'un document médical **par `DocumentId`**, pas par l'identifiant de
ligne :
- écriture : `DocumentId = medicalDocument.DocumentId` ;
- pièces du message : `DocumentId == null` ;
- pièces d'un document : `c.DocumentId == a.DocumentId`, et `null == null` vaut vrai en LINQ-to-objects.

Un document produit hors d'un CDA (HPRIM, et demain tout autre format historique) qui n'a pas
d'identifiant casse donc ce rangement **sans erreur ni avertissement** :
- son PDF devient une pièce jointe du message ;
- dans la liste, chaque document montre les pièces de tous les autres, dont un PDF nommé au patient
  d'un autre ;
- dans le contenu, il ne montre aucune pièce alors que `HasExternalPdf` est vrai.

C'est une atteinte à la donnée de santé, pas un défaut d'affichage.

```csharp
// ❌ AVANT — le format n'a pas d'identifiant, le document n'en porte pas
var document = new MailMedicalDocumentDto { Format = "HPRIM", /* … */ };

// ✅ APRÈS — un identifiant propre au document, préfixé par son format
var document = new MailMedicalDocumentDto { DocumentId = "HPRIM-" + Guid.NewGuid().ToString("N"), /* … */ };
```

**Consigne** :
- Tout nouveau producteur de `MailMedicalDocumentDto` renseigne `DocumentId`, unique par document.
  Sans INS, l'identifiant ne déclenche aucun rapprochement (task-193 sort avant la comparaison).
- Son test d'intégration a **plusieurs documents ET une pièce** dans le même message, et lit dans les
  réponses réelles les pièces du message et celles de chaque document. Un test à un seul document, ou
  sans pièce, ne voit pas le mélange.
- Un test unitaire qui affirme `Assert.Null(document.DocumentId)` fige ce défaut. Il se corrige, il ne
  se garde pas.

---

## cle-de-regroupement-champ-facultatif — une clé de regroupement ne repose pas sur un champ qu'une nouvelle source peut laisser vide

**Occurrences : 1** (task-390 — trouvé par la revue de `/review`, pas par un outil)

`BiologyRepository` regroupait les résultats d'un document par `(Section, Code)` et prenait le libellé
du premier. C'était vrai pour un CDA, qui porte toujours un code LOINC. Avec le HPRIM, le code
d'analyse est **facultatif**, et toutes les lignes d'un document partagent une seule section. Deux
examens sans code (« Sodium » 140, « Potassium » 4,2) fusionnaient alors en un seul résultat
« Sodium » à deux valeurs : un affichage cliniquement trompeur, sans erreur ni avertissement.

```csharp
// ❌ AVANT — un code vide fusionne des examens différents
.GroupBy(b => new { b.Section, b.Code })

// ✅ APRÈS — sans code, le libellé distingue l'examen
.GroupBy(b => new { b.Section, b.Code, Name = string.IsNullOrEmpty(b.Code) ? b.Name : null })
```

**Consigne** :
- Quand une task fait entrer une **nouvelle source** dans une table existante (un nouveau format de
  document, un nouveau fournisseur), relire chaque `GroupBy`, `Distinct`, `ToDictionary` et jointure
  qui lit cette table. Pour chacun, se demander si la nouvelle source peut laisser la clé vide ou la
  rendre constante.
- Le test d'intégration de la nouvelle source contient **deux lignes qui ne diffèrent que par le champ
  facultatif**, et il lit le regroupement dans la réponse réelle.

---

## delegated-access-ouvre-le-corps — `[DelegatedAccess]` sur une route d'écriture laisse entrer des chemins `shared/`

> **Sans objet depuis le 2026-10-28** : l'espace `shared/` a été retiré (task-401) et la règle 14
> réécrite (une base par boîte, EPIC E020). L'entrée est gardée pour son historique ; la leçon qui
> survit est générale : suivre **chaque champ** du corps qui porte un chemin jusqu'à son écriture.

**Occurrences : 1** (task-399, trouvé par `/review`)

Sans attribut, `DelegatedMailboxPolicyFilter` refuse tout corps qui porte un chemin délégué. Poser
`[DelegatedAccess(Read)]` sur `POST/PUT /mail/drafts` et sur `…/send` a ouvert le **circuit
« (moi) »** à des pièces par référence `shared/<délégante>/<sous-dossier>`, écrites ensuite dans
Redis par `DraftCacheRepository` (`StringSetAsync` direct, hors `DelegatedCacheGuardService`) et
sérialisables dans `PendingActions` hors ligne (règle 14).

**Consigne** : avant d'ajouter `[DelegatedAccess(...)]` à une action, suivre **chaque champ** du corps
qui peut porter un chemin (`SourceFolderPath`, `CancelAndReplaceFolderPath`, `FolderPath`…) jusqu'à son
stockage, **branche « moi » comprise**. Un chemin `shared/` doit être résolu (octets) ou refusé avant
toute écriture hors IMAP. Le test « rien de persisté » lit les **valeurs** Redis et `PendingActions`,
pas seulement les clés.

---

## ef-inegalite-nullable-index-partiel — une inégalité sur colonne nullable n'emprunte pas l'index partiel

**Occurrences : 1** (task-400, trouvé par la passe qualité `/simplify`)

L'index partiel du journal est `WHERE owner_mailbox <> lower(user_id)`. Le filtre LINQ
`t.OwnerMailbox == mailbox && t.OwnerMailbox != t.UserId.ToLower()` le « recopiait », mais EF applique
la sémantique des nuls de C# : il génère `(owner_mailbox <> lower(user_id) OR owner_mailbox IS NULL)`.
PostgreSQL ne peut plus prouver que la requête implique le prédicat de l'index, et ne le choisit pas.
Le commentaire disait « même prédicat, pour que l'index serve » : c'était faux, en silence.

```csharp
// ❌ AVANT — EF ajoute OR owner_mailbox IS NULL
query.Where(t => t.OwnerMailbox == mailbox && t.OwnerMailbox != t.UserId.ToLower());

// ✅ APRÈS — la source part du prédicat SQL partagé avec la migration, mot pour mot
context.AuditTraces.FromSqlRaw(
    $"SELECT * FROM {AuditJournalSchema.TableName} WHERE owner_mailbox = {{0}} AND {AuditJournalSchema.DelegatedActPredicate}",
    mailbox);
```

**Consigne** : un filtre écrit pour servir un **index partiel** se vérifie par son SQL généré
(`ToQueryString()`), pas par sa lecture. Une inégalité (`!=`) dont un côté est nullable reçoit un
`OR … IS NULL` : partir du prédicat SQL partagé (`FromSqlRaw` avec la constante de la migration), ou
rendre la colonne non nullable dans le modèle si elle l'est en base.

## S3459-S1144 — un DTO de désérialisation privé s'écrit en `record` positionnel

**Occurrences : 2** (task-427, `/sonar` — `SemanticSearchRepository.TermHit` : classe privée `{ get; init; }` matérialisée par `SqlQueryRaw<T>` d'EF, ×5 S3459 et ×6 S1144. Récidive sur code frais, faute de lecture : la lecture de ce fichier s'est arrêtée aux 40 premiers titres, et cette consigne est plus loin. EF Core lie le constructeur d'un record positionnel comme celui d'une classe : la consigne vaut aussi pour `SqlQuery<T>` ; task-405, `/sonar` — `PersonNameResolver.UserInfoPayload` : classe privée `{ get; set; }` lue par `ReadFromJsonAsync`. Sonar ne voit pas l'affectation par réflexion : S3459 « propriété jamais affectée » et S1144 « setter privé inutilisé », ×2.)

**Consigne** : un type privé qui ne sert qu'à désérialiser une réponse s'écrit
`private sealed record Payload(string? FirstName, string? LastName);`. System.Text.Json lie le
constructeur positionnel, et aucun setter n'existe à signaler.


## cle-de-cache-de-boite — une clé de cache d'une donnée de boîte nomme la boîte, par son adresse, et se construit dans `RedisKeys`

**Occurrences : 1** (task-410, audit C1 — `PatientRepository.PatientCacheKey` construisait `patient:ins:{condensat}` à la main : la clé ne portait que l'INS. Deux boîtes, deux bases, un même Redis : la seconde boîte qui résolvait cet INS recevait pendant cinq minutes la fiche de la première. Les tests unitaires du cache passaient, sur une seule boîte.)

```csharp
// ❌ AVANT — clé locale au dépôt, sans la boîte
internal static string PatientCacheKey(string ins) => $"patient:ins:{Hash(ins)}";

// ✅ APRÈS — le catalogue, avec l'adresse de la boîte ; pas de boîte connue, pas de cache
private string? PatientCacheKey(string ins) =>
    string.IsNullOrWhiteSpace(OptionalUserContextInfo?.Email)
        ? null
        : RedisKeys.Patient.ByIns(OptionalUserContextInfo.Email, ins);
```

**Consigne** : toute donnée mise en cache qui vient de la base d'une boîte (règle 14) a une clé qui
**nomme la boîte par son adresse** (`UserContextInfo.Email`), normalisée, et construite dans
`src/Application/Constants/RedisKeys.cs`, jamais par une interpolation locale. Une clé faite d'un
identifiant métier seul (INS, Message-ID, code) est commune à toutes les boîtes. Sans adresse connue,
**ne pas mettre en cache**. Le test qui le prouve met **deux boîtes sur un même cache**.

## route-relative-sans-prefixe-de-base — une route relative d'un client HTTP nommé ne répète pas le chemin de sa `BaseUrl`

**Occurrences : 1** (task-416 — `PersonNameResolver` appelait `v1/auth/userinfo` sur le client `PscProxy`, dont la `BaseUrl` vaut déjà `…/v1`. L'appel partait vers `/v1/v1/auth/userinfo`, un 404 de routage : aucun délégataire n'avait de nom, et l'envoi pour le compte de la boîte était refusé. Les faux proxys des tests répondaient sur **tous** les chemins, avec une base sans `/v1` : le défaut est passé du test à la production.)

```csharp
// ❌ AVANT — la route reprend le préfixe que porte déjà la BaseUrl (https://proxy/v1)
private const string UserInfoRoute = "v1/auth/userinfo";   // → /v1/v1/auth/userinfo

// ✅ APRÈS — relative au dernier segment de la BaseUrl, comme les autres routes du client
private const string UserInfoRoute = "auth/userinfo";      // → /v1/auth/userinfo
```

**Consigne** :
- Une route relative s'écrit **par rapport à la `BaseUrl` configurée**, et non au chemin complet du
  service distant.
- Les routes d'un même client nommé partagent une forme, à aligner sur la route qui marche déjà.
- Un faux serveur de test **ne répond que sur le chemin réel** de la route (404 ailleurs), derrière la
  même `BaseUrl` que la configuration. Un faux qui répond partout ne prouve pas l'URL.
- Le test unitaire du client affirme `RequestUri` en entier.

## identifiant-aleatoire-sous-index-unique — un test ne tire pas au hasard une colonne qu'un index unique contraint

**Occurrences : 3** (task-603, correctif de fond — le lot de `ThreadCountsScopedLoadTests`, plus onze classes qui tiraient leurs UID au hasard, ou de l'horloge, dans un même dossier. Le risque existe aussi **entre deux tests** qui écrivent dans le même `INBOX` ou `Sent` de la base partagée, un seul UID chacun : l'explication la plus probable du `23505` vu le 2026-10-14 sur `SemanticSearchRepositoryIntegrationTests`. Voir aussi task-581, constaté au passage — même erreur 23505 dans le lot de 40 messages de `ThreadCountsScopedLoadTests.SeedForeignMailsAsync`, UID aléatoires dans un même dossier, vert au rejeu ciblé sans modification. Voir aussi task-416, constaté au passage — `SeededThreadsAreCountableTests` tirait l'UID de 120 messages d'un même dossier sur 300 000 valeurs : `23505` sur `IX_Mails_FolderPath_UidValidity_Uid_Unique` environ une fois sur 40, vert au rejeu.)

**Consigne** : une valeur qu'un index unique contraint se **dérive** (base + index du message) dans un
test. Le hasard ne sert qu'à isoler une suite des autres (un suffixe de dossier, de boîte), jamais à
distinguer les lignes d'un même lot : N tirages sur M valeurs se rencontrent avec une probabilité ≈ N²/2M.

Pour l'UID d'un message semé dans les tests d'intégration d'`api-mail`, prendre **`TestUid.Next()`** (`Fixtures/TestUid.cs`) :
un compteur pour tout le processus, donc distinct dans le lot comme entre les tests. Un UID écrit en dur reste permis dans un
dossier propre au test. Un tirage au hasard, ou tiré de `DateTime.Ticks`, n'est pas permis dans un dossier partagé.

---

## S3971 — un flux dérivé ne réécrit pas `DisposeAsync` pour appeler `GC.SuppressFinalize`

**Occurrences : 1** (task-419 — `IheXdmScratchSet.EntryStream`, un `MemoryStream` qui publie
ses octets à la fermeture : la surcharge `DisposeAsync` appelait `Dispose(true)` puis
`GC.SuppressFinalize(this)`)

`Stream.DisposeAsync()` appelle déjà `Dispose()`, qui appelle `Dispose(true)` puis
`GC.SuppressFinalize`. Réécrire `DisposeAsync` pour refaire la même chose ne sert à rien, et
Sonar signale l'appel à `GC.SuppressFinalize` hors de la méthode `Dispose()` publique.

```csharp
// ❌ AVANT
protected override void Dispose(bool disposing) { /* publier */ base.Dispose(disposing); }
public override ValueTask DisposeAsync()
{
    Dispose(true);
    GC.SuppressFinalize(this);
    return ValueTask.CompletedTask;
}

// ✅ APRÈS — seule la surcharge Dispose(bool) ; DisposeAsync hérité y conduit
protected override void Dispose(bool disposing) { /* publier */ base.Dispose(disposing); }
```

**Consigne** : dans une classe dérivée de `Stream`, ne surcharger que `Dispose(bool)`. Ne
réécrire `DisposeAsync` que pour un vrai travail asynchrone, et alors sans
`GC.SuppressFinalize` (c'est le rôle du `DisposeAsync` de base).

## CA1862 — une comparaison de casse ne passe pas par `ToUpperInvariant()` / `ToLowerInvariant()`

**Occurrences : 4** (task-456, `/sonar` — `d.Category!.ToUpper() == "BIO"` dans la requête du rattrapage des tags système, écrit pendant une reprise de revue sans relire ce fichier : `EF.Functions.ILike(d.Category!, "Bio")`, la constante ne portant aucun joker. ⚠️ `SearchQueryHelper.ToExactPattern`, cité ci-dessous, **n'existe pas** dans le code (seul `ToContainsPattern` existe) : pour une valeur libre, échapper `%`, `_` et `\` comme lui, sans les `%` d'encadrement ; task-449, `/sonar` — `m.FromAddress.ToLower() == adresse` et `r.Address.ToLower() == adresse` pour comparer une adresse choisie, dans une requête EF : `EF.Functions.ILike` sur `SearchQueryHelper.ToExactPattern` (échappé : un `_` d'adresse n'est pas un joker). Récidive : la variante EF était écrite, le fichier n'a pas été relu avant d'écrire la requête ; task-443, `/sonar` — `m.FromAddress.ToLower() != own` dans une requête EF ; task-420, `/sonar` —
`ErrorCatalogTests` : `value.ToUpperInvariant() == value` pour reconnaître une constante de code en majuscules, dans un
test)

**Variante EF** (task-443) : `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)` ne se traduit pas en SQL. Dans
une requête, comparer une valeur **déjà** mise en minuscules (la clé d'un `GroupBy(m => m.X.ToLower())`, une colonne
normalisée), ou `EF.Functions.ILike` sur un motif échappé. Jamais `x.ToLower() == y` dans un `Where`.

Comparer une chaîne à sa version mise en majuscules alloue une copie et passe par la culture invariante : CA1862
propose `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)`. Mais l'intention ici n'était pas une égalité
sans casse : c'était « aucune minuscule ».

**Consigne** : dire l'intention. Égalité sans casse → `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)` ;
« tout en majuscules » → `!value.Any(char.IsLower)`. Jamais `x.ToUpperInvariant() == x`, tests compris (la règle
s'applique au code de test comme au code de production).

## Filtre d'exception — il ne protège que ce que son `try` enveloppe (revue, pas Sonar)

**Occurrences : 1** (task-423, `/review` puis reprise : `when (!DatabaseAvailability.IsUnavailable(ex))` posé sur six
`catch`, dont quatre dont le `try` ne fait que de l'IMAP — connexion, verrou de session en mémoire, lecture. Le
filtre ne pouvait rien laisser passer, et les 500 du banc qu'il était censé corriger venaient d'IMAP, pas de la base)

Un 500 mesuré sur une route ne dit pas quel `catch` l'a produit, ni quelle exception. Poser un filtre « panne de
base » sur tous les `catch` des routes fautives, c'est supposer la cause : le filtre compile, les tests passent, et
il ne protège rien. Le test d'intégration ne peut d'ailleurs pas être vu rouge, puisque la mutation du filtre ne
change aucune réponse.

```csharp
// ❌ AVANT — le try ne touche que l'IMAP : une panne de base n'y arrive jamais
try { return await ReadFolderOnceAsync(folderPath, …); }                       // IMAP seul
catch (Exception ex) when (!DatabaseAvailability.IsUnavailable(ex)) { … }

// ✅ APRÈS — le filtre sur le try qui appelle la base, et lui seul
try { await PersistAndReconcileFoldersAsync(folderDict, rootFolders); }       // EF Core
catch (Exception ex) when (!DatabaseAvailability.IsUnavailable(ex)) { … }
```

**Consigne** : avant de filtrer un `catch` sur une famille d'exceptions, lire son `try` jusqu'à l'appel qui lève
cette famille (repository, `DbContext`, client HTTP…). Pas d'appel → pas de filtre. Et attribuer la cause d'un 500
par sa trace (exception et pile dans Seq) avant de corriger, jamais par la seule route.

## Panne de messagerie — elle garde son statut jusqu'à la route, et l'annulation n'est jamais rattrapée (revue, pas Sonar)

**Occurrences : 1** (task-425 — banc du 2026-11-05 : des milliers de 500 sur les lectures pendant une panne de la
messagerie. `ImapService.FailureOf` réécrivait en `Error` le `Unavailable` de la connexion, alors que task-283 avait
créé `PropagateFailure` précisément pour cela ; trois `catch` rendaient `Result.Error("Request cancelled.")` ; deux
rendaient `Result.Error(ex.Message)`)

**Occurrences : 2** — récidive task-600 (BugHunter) : l'export EML/PDF et l'impression rendaient **500** pendant une
panne, par deux autres chemins. Le contrôleur d'export levait `InvalidOperationException` sur **tout** `Result` en
échec (503 et 401 compris), et `ImapService.FetchSingleEmailAsync` passait par `TryResolveFolderAsync`,
`TryOpenFolderAsync` et `TryFetchEmailSummariesAsync`, qui avalent l'exception de transport et rendent `null` : la
panne devenait « dossier introuvable » ou « message introuvable » (**404**, le médecin croyait le message disparu).

**Occurrences : 3** — récidive task-605 (BugHunter BH-d4da9a43430e6cf0) : la synthèse IA rendait **500** pendant une panne. `EmailSummaryService.ProcessEmailSummariesAsync` reconstruisait en `Result.Error(...)` le résultat de `ImapService.GetEmailAsync`, qui portait déjà `Unavailable` (panne) ou `NotFound` (message supprimé ailleurs). Le premier correctif réécrivait lui-même un `switch` sur le statut, au lieu de `PropagateFailure` : cette entrée n'avait pas été lue, le correctif ayant été fait sur le poste hors de `/develop` (chemin léger).

**Occurrences : 4** — récidive task-606 (BugHunter) : transférer une pièce jointe pendant une coupure rendait un **400** qui conseillait de la **retirer**. Le `catch (Exception)` de `ImapService.GetAttachmentStreamAsync` rendait `Error`, et `OutgoingMailService`, qui distinguait pourtant déjà `Unavailable`, lisait « pièce illisible ». Un statut perdu ne donne pas seulement un 500 : l'appelant peut en tirer un **mauvais conseil**. Après une correction, chercher les autres `catch (Exception` du même service qui rendent `.Error(` (`git grep -n "\.Error(.*ex\.Message" -- src`), et lire ce que **chaque appelant** fait de `Error`.

**Occurrences : 5** — récidive task-616 (BugHunter) : une coupure pendant la vérification d'un dossier rendait un **404** « Folder not found. ». `ImapFolderService.IsPersonalFolderAsync` changeait la panne et l'annulation en `Error`, et `FolderPathGuard` lisait tout ce qui n'était ni `Unavailable` ni un succès comme une absence. **Une garde ne conclut à l'absence (404) que sur une lecture aboutie** (`IsSuccess` et valeur négative) ; toute autre issue refuse l'accès avec sa propre cause. Test à écrire pour chaque garde : un refus par statut d'échec (`Unavailable`, `Unauthorized`, `Error`), aucun en `NotFoundException`. Chacun est aussi lu dans la **vraie réponse HTTP** (règle 1b) : remplacer un `_ => 404` change **tous** les statuts qu'il recouvrait, pas seulement celui du défaut signalé (revue de task-616, B1 : 500, 503 typé et 403 n'avaient qu'un test unitaire).

Un `Result` en échec qui traverse une frontière de type perd son statut dès qu'on le reconstruit à la main :
`Result<T>.Error(source.Errors.First())` garde le message, pas le statut, et `ResultModelExtensions` mappe `Error` en
**500**. Le médecin lit « erreur inattendue » au lieu de « messagerie momentanément injoignable ».

```csharp
// ❌ AVANT — seul le NotFound survit ; Unavailable, Unauthorized… retombent en 500
return read.Status == ResultStatus.NotFound
    ? Result<FolderDto>.NotFound(…)
    : Result<FolderDto>.Error(read.Errors.FirstOrDefault() ?? fallbackError);

catch (OperationCanceledException) when (ct.IsCancellationRequested) { return Result<T>.Error("Request cancelled."); }
catch (Exception ex) { return Result<T>.Error(ex.Message); }

// ✅ APRÈS — le statut traverse, l'annulation remonte (499), la panne se classe par type
return read.PropagateFailure<FolderDto>(fallbackError);

catch (Exception ex) when (!MailServerOutage.IsRequestCancellation(ex, ct))
{
    return ReadFailure<T>(ex, "Error reading …", GenericMessage);   // Unavailable si MailServerOutage.IsUnreachable
}
```

**Consigne** :
- Propager un résultat en échec avec `PropagateFailure` (`Helpers/ConnectionResultPropagation.cs`), jamais en le
  reconstruisant.
- Ne jamais rattraper une `OperationCanceledException` de la requête pour la convertir : le filtre
  `when (!MailServerOutage.IsRequestCancellation(ex, ct))` la laisse au gestionnaire global (règle 12).
- Une exception de transport IMAP (`MailServerOutage.IsUnreachable`) donne `Result.Unavailable` avec un `detail` fixe ;
  jamais `ex.Message` dans un résultat.
- `Result.Unavailable` est réservé à la messagerie : il sort en 503 `MAIL_SERVER_UNAVAILABLE`. Une autre
  indisponibilité (base, registre, annuaire) lève son exception typée, avec son code. Garde :
  `ResultUnavailableIsAMailServerOutageScanTests`.
- task-600 — un contrôleur ne convertit jamais un `Result` en échec en exception : `Unavailable`, `Unauthorized` et
  `Forbidden` sortent par `ToActionResult(this)` (503, 401, 403) ; seule une erreur inattendue devient le 500 du
  gestionnaire global.
- task-600 — un `Try…Async` qui rend `null` sur exception (« introuvable ») ne doit pas avaler la panne : sur un
  chemin de lecture, passer `propagateOutage: true` (ou appeler l'API IMAP directement) et classer l'exception par
  `MailServerOutage.IsUnreachable` en `MailServerOutage.Unreachable<T>()`, la seule fabrique de ce 503 hors
  connexion et envoi. Preuve : test d'intégration qui coupe la session (`ScriptedImapClientWrapperFactory.CutSession`)
  et lit le 503 dans la réponse, puis le 200 une fois la session rendue.
- task-600, revue B1 — **chaque étape** d'une lecture passe la panne : résolution du dossier, ouverture, en-tête,
  **et lecture du corps et des pièces jointes** (`ReadEmailWithoutPersistingAsync` la changeait en `null`, donc en
  500). Avant de conclure, lister les `catch` de toute la chaîne d'appel et prouver la coupure à la dernière étape
  aussi : `CutBodyReads` coupe la session après l'en-tête, contre le vrai Dovecot.

---

## groupby-final-materialise-l-entite — projeter avant de regrouper, jamais l'inverse ; une colonne volumineuse n'est lue que par le chemin qui la sert

**Occurrences : 3**
- task-322 : la page d'en-têtes matérialisait les entités entières (`Content` des pièces jointes, `HtmlBody`,
  `Embedding`, `MetadataJson` des documents) pour n'afficher que des métadonnées.
- task-429 : le dossier patient (`PatientRepository.LoadMailsWithAttachmentsAsync`) regroupait les pièces jointes par
  `GroupBy(a => a.MailId).ToDictionaryAsync(g => g.Key, g => g.Select(a => new AttachmentDto { … }))`. Au tir court
  du 2026-11-06 : 13,7 Go de contenus lus par tir, dont 5 Go sur disque, soit 31 % des lectures disque.
- task-434 (FND-007, FND-009) : ouvrir un message (`PopulateMailContentAsync`, mode `WithContent`) matérialisait le
  document et le contenu **entiers**, sans `GroupBy` cette fois : `db.MailMedicalDocuments.Where(…).ToListAsync()`.
  Le vecteur `Embedding` et `MetadataJson` étaient lus et jetés ; la forme du document pesait 52,4 % des lectures
  disque du tir court du 2026-11-08. La garde élargie en a trouvé **deux autres** le même jour : le dossier patient
  avec ses corps (`GetMedicalDocumentsAsync`, `withBodies`) et la vue d'étiquette (`Include(m => m.MailContents)`).
  La passe qualité en a trouvé un quatrième, hors de toute route du parcours : le chemin groupé en `WithContent`
  (`LoadBulkContentLookupsAsync`, l'assistant IA), qu'un test (`HeaderListingProjectionTests`) affirmait même
  « embedding compris ». La prévention avait été nommée deux fois par `/loadtest-findings` (2026-11-07, 2026-11-08)
  sans être posée : la garde ne couvrait que `MailAttachments."Content"`.

EF Core ne traduit pas une projection faite **dans** un groupe quand le `GroupBy` est l'opérateur final. Il émet un
`SELECT` de toutes les colonnes, `ORDER BY` la clé, matérialise les entités, puis projette en mémoire. Le code se lit
comme une projection de métadonnées, et la réponse est juste : aucun test fonctionnel ne le voit.

```csharp
// ❌ AVANT — « Content » est lu, transféré, puis jeté
var byMail = await db.MailAttachments.Where(a => ids.Contains(a.MailId))
    .GroupBy(a => a.MailId)
    .ToDictionaryAsync(g => g.Key, g => g.Select(a => new AttachmentDto { FileName = a.FileName, Size = a.Size }).ToList());

// ✅ APRÈS — le SQL ne sélectionne que les colonnes projetées, le regroupement se fait en mémoire
var rows = await db.MailAttachments.Where(a => ids.Contains(a.MailId))
    .Select(a => new { a.MailId, Attachment = new AttachmentDto { FileName = a.FileName, Size = a.Size } })
    .ToListAsync();
var byMail = rows.GroupBy(r => r.MailId).ToDictionary(g => g.Key, g => g.Select(r => r.Attachment).ToList());
```

**Consigne** :
- Projeter avant de regrouper : `Select` vers les seules colonnes utiles, puis `GroupBy` en mémoire ou un `GroupBy` SQL
  qui agrège (`Count`, `Sum`), jamais un `GroupBy` final qui rend des groupes d'entités.
- Ne jamais matérialiser une entité qui porte une colonne binaire ou volumineuse (`Content`, `Body`, `HtmlBody`,
  `BodyHtml`, `Embedding`, `MetadataJson`) hors du chemin qui la sert.
- Une lecture d'entité qui porte une colonne volumineuse passe par une **projection**, même quand elle sert le
  contenu : `MedicalDocumentContentProjection` et `ContentProjection` (`MailRepository`) sont les projections
  d'en-tête élargies aux seuls corps, par `WithColumns`, sans recopie. Un `Include` d'une collection à colonne
  volumineuse est un chargement d'entité entière.
- Toute nouvelle route de lecture du parcours entre dans la garde
  `AttachmentBytesReadEndToEndTests.NoReadRouteOfTheJourney_ReadsAVoluminousColumn_OnlyThePathsThatServeIt`, et
  toute nouvelle colonne volumineuse dans sa liste `VoluminousColumns` (une ligne).
- Une scène de test d'intégration qui sème un message **liste les dossiers avant l'enrichissement**, comme
  l'application. Sinon le message est écrit en génération 0, et le premier listage des dossiers le rend invisible à
  la base : ses routes sont servies par IMAP, et la garde ne prouve rien. Constaté sur task-434, où la garde de
  task-429 ne voyait plus la route du contenu, servie par IMAP dès qu'un test avait listé les dossiers.
  `ArchiveMailboxServer.ListFoldersAsync` porte ce geste.

**Preuve** : `AttachmentBytesReadEndToEndTests` (task-429). Le SQL est relevé par les traces Npgsql
(`NpgsqlQueryCapture`), sur la base du praticien. Mutation « `GroupBy` d'origine réinjecté » : 4 tests rouges, dont la
garde, qui désigne les deux routes du dossier patient. task-434 : huit mutations (document entier, contenu entier,
dossier `withBodies` entier, étiquette sans projection, contenu sans corps, document sans HTML, chemin groupé document
puis contenu entiers), chacune rouge sur le test visé.

---

## agregat-recopie-dans-une-projection — une même expression d'agrégat se calcule une fois

**Occurrences : 1**
- task-430 : `MailRepository.GetTagFoldersAsync` écrivait `db.MailTags.Count(mt => mt.TagId == t.Id && unreadInbox.Any(…))`
  pour `Count`, la même pour `UnreadCount`, et sa forme `Any` pour le filtre. EF émet **trois sous-requêtes corrélées**
  par étiquette, et chacune parcourait `MailTags` : 89 Go de pages lues sur un tir court du 2026-11-06.

EF ne factorise pas deux expressions identiques d'une projection : chacune devient sa propre sous-requête SQL.

```csharp
// ❌ AVANT — trois sous-requêtes corrélées par étiquette
db.Tags.Where(t => db.MailTags.Any(mt => mt.TagId == t.Id && …))
    .Select(t => new FolderDto { Count = db.MailTags.Count(mt => mt.TagId == t.Id && …), UnreadCount = /* la même */ });

// ✅ APRÈS — un seul comptage groupé, joint aux étiquettes
var unreadByTag = db.MailTags.Where(mt => …).GroupBy(mt => mt.TagId).Select(g => new { TagId = g.Key, Unread = g.Count() });
db.Tags.Join(unreadByTag, t => t.Id, u => u.TagId, (t, u) => new FolderDto { Count = u.Unread, UnreadCount = u.Unread });
```

**Consigne** :
- Une même expression d'agrégat ne se recopie pas dans une projection EF : la calculer une fois, groupée par la clé,
  puis la joindre.
- Un filtre `Any` qui répète l'agrégat se remplace par la jointure sur le groupe : une clé sans groupe n'a pas de ligne.

**Preuve** : `CountingQueriesEndToEndTests.TheTagFolders_CountTheUnreadInboxMailsOfEachTag_InOneGroupedCount` (task-430) :
le SQL relevé ne lit `MailTags` qu'une fois. L'ancienne forme réinjectée : « 3 lectures de MailTags », rouge.

---

## tableau-de-bord-sans-donnee — un panneau sans donnée le dit, un zéro se mesure

**Occurrences : 2**
- task-385 : le tableau de bord « Consommation IA » est livré avec 8 panneaux sans `noValue` et 4 panneaux en
  `or vector(0)` / `noValue: "0"`. Le test qui garde la règle est resté rouge 16 jours sur `develop`, parce que les
  tests du harnais (`tests/loadtest-k6/`) ne tournaient pas en CI.
- task-428 : 16 autres panneaux de `mssante-mail-processing.json` fabriquaient un zéro par `or vector(0)`, malgré un
  `noValue` correct, que le `vector(0)` rendait inatteignable.

Dans un tableau de bord Grafana de l'AppHost (`src/AppHost/grafana/dashboards/`), un panneau vide se lit « rien à
signaler », et un zéro fabriqué se lit « état sain ». Les deux masquent une métrique absente : instrumentation cassée,
mauvaise source de données, fonctionnalité jamais appelée.

```promql
# ❌ AVANT — 0 même si la métrique n'est pas exportée
sum(increase(mssante_ai_calls_total{usage="inconnu"}[$__range])) or vector(0)

# ✅ APRÈS — 0 si la métrique parente existe, rien sinon (le panneau affiche alors « pas de donnee »)
sum(increase(mssante_ai_calls_total{usage="inconnu"}[$__range])) or (sum(increase(mssante_ai_calls_total[$__range])) * 0)
```

**Consigne** :
- Tout panneau qui interroge une métrique porte `"noValue": "pas de donnee"`, jamais un chiffre.
- `or vector(0)` est interdit. Pour afficher un zéro, écrire `A or (P * 0)`, où `P` est la métrique parente sans les
  filtres de détail. Les filtres de variable du tableau de bord (`$feature`) sont gardés. Sans filtre de détail, `A`
  seul suffit.
- Une task qui modifie un tableau de bord lance `bash tests/loadtest-k6/selftest.sh` avant le commit. La CI le joue
  aussi depuis task-428 (étape « Harness tests » de `.github/workflows/dotnet.yml`).

**Preuve** : `test_dashboards.DashboardNoDataTests` (`noValue` présent et non numérique, aucune requête en
`or vector(0)`), vue rouge sur le JSON d'avant task-428.

---

## recherche-jugee-comme-un-medecin — un test de recherche tape comme un médecin, dans le mode des clients

**Règle** : convention projet (qualité de la recherche, invisible au lint et à Sonar).

**Piège** (task-438, campagne du 2026-11-09) : la recherche ratait jusqu'à 95 % des messages d'une vraie boîte (accent
oublié, mot de l'objet, historique ancien d'un patient), et aucun test n'avait rien vu. Les tests :
- jouaient `SearchMode.FullTextOnly`, sans générateur d'embeddings, alors que les deux clients envoient toujours le mode
  **hybride** : fusion, seuil de similarité et bruit sémantique n'étaient jamais exercés ;
- cherchaient le mot exact qu'ils venaient d'écrire (« échographie » dans « ÉCHOGRAPHIE »), sur 1 à 4 messages ;
- et l'un d'eux, `Semantic_MoreMatchesThanTheWindow_KeepsTheMostRecentMails`, **figeait** le défaut : vert *parce que*
  l'historique ancien était écarté.

**Consigne** :
- Un comportement de recherche se prouve sur le **corpus de référence** (`tests/mss.mail.integration.tests/Search/Reference/`) :
  une requête de plus dans `SearchReferenceQueries.cs`, jouée en mode hybride avec les profils des clients, jugée par
  l'oracle. Un test isolé de plus en `FullTextOnly` ne suffit pas.
- La requête est **tapée comme un médecin** : sans accent, en majuscules, avec une virgule, un nom de patient, un mot de
  l'objet. Jamais le mot recopié du message.
- Un test qui affirme un comportement qu'une task doit corriger n'est **jamais laissé vert** : il est marqué
  (`Skip`, ou la marque de `SearchReferenceQueries`) avec la task qui le corrige, et cette task retire la marque.
- Corpus ou nettoyage de requête modifiés : relancer, puis `python tests/search-quality/embed_corpus.py` pour les
  embeddings manquants (jamais d'appel au fournisseur pendant les tests).

**Preuve** : task-438, `SearchReferenceQualityTests` : 11 cas rouges sur le code d'avant (R1 à R6, constatés avec
`SEARCH_REFERENCE_KNOWN_DEFECTS=1`), 25 verts ; mutation « dossier ignoré » dans `SemanticSearchRepository.InFolder` :
14 verts tombent.

**Origine** : task-438. **Occurrences** : 1

---

## recherche-plafond-par-anciennete — un plafond de candidats ne se choisit jamais par ancienneté avant le classement ; une liste d'identifiants qui croît avec la boîte ne part jamais en paramètre

**Règle** : convention projet (justesse et coût de la recherche, invisibles au lint et à Sonar).

**Piège** (task-439, défauts R3 et coût de task-436) :
- `SearchLimits.FullTextCandidatesPerTerm = 200` gardait, **pour chaque mot**, ses 200 correspondances **les plus
  récentes**, puis classait. Un nom fréquent épuisait ce quota avec d'autres patients : 22 messages de « Catherine
  BERNARD » trouvés sur 51, et **tous les manquants étaient les plus anciens**. Une borne de sécurité choisie par date,
  posée avant le classement, devient une règle métier silencieuse : « l'historique ancien n'existe pas » ;
- la requête renvoyait à Postgres, en `= ANY($1)`, **les identifiants de tous les contenus du dossier** (11 178 sur la
  boîte de formation), lus d'abord par une autre requête. Le coût croît avec la boîte, deux fois : 11,65 ms à 156 mails,
  134,73 ms à 11 178.

**Consigne** :
- Une borne de sécurité porte sur le **résultat classé**, jamais sur des candidats triés par date : elle se place après le
  classement, se règle très au-dessus du volume d'une boîte (`SearchLimits.FullTextMatchesMax` = 25 000) et, atteinte,
  rend la réponse **tronquée** (`isTruncated`), jamais silencieusement incomplète.
- Le filtre (dossier, étiquette, patient) se **compose** dans la même requête que la recherche : sous-requête SQL brute
  jointe en EF (`SqlQueryRaw<T>(…)` composé par `join`), pas une liste d'identifiants matérialisée puis renvoyée.
- Un champ cherché « comme un médecin » (accents, casse) se lit à travers **une seule** fonction normalisée, immuable,
  partagée par la colonne générée, l'index et la requête (`search_normalize`), et son jumeau C# (`SearchTerms.Normalize`).
  Ne jamais refaire la normalisation à la main, terme par terme, dans le `WHERE`.
- Un **motif tapé** comparé à une colonne passée par `search_normalize` se normalise **par la même fonction SQL**
  (`Like(SearchNormalize(colonne), SearchNormalize(motif))`), pas par le jumeau C#. Le jumeau n'est fidèle que sur les
  lettres : `unaccent` réécrit aussi la ponctuation typographique (`’` → `'`, `«` → `<<`, `–` → `-`, `½` → `1/2`), que
  `SearchTerms.Normalize` laisse telle quelle. La recherche plein texte et les suggestions découpent sur la ponctuation et
  ne le voient pas ; un critère tapé (« Objet » : « Compte rendu d’échographie », apostrophe courbe d'Outlook) ne trouve
  plus rien (4ᵉ revue de task-449, B1). Si le jumeau C# reste nécessaire, un test d'intégration compare les deux sur
  `’ « » – ½ œ`.
- Un critère **choisi** (adresse d'un correspondant pris dans une liste) se compare **exactement** ; seul un texte
  **tapé** se lit en mots (task-449, arbitrage S1). Quand un même champ de filtre reçoit les deux, la lecture en mots
  élargit le choix : « paul.martin@cardio.example » choisi ramenait aussi « jean-paul.martin@… » (5ᵉ revue de
  task-449, B2). Distinguer les deux à l'entrée (adresse bien formée = exacte, ou champ dédié), jamais en aval.
- Une expression régulière qui **retire une paire de délimiteurs vide** (`"\s*"`) prend aussi le guillemet fermant
  d'une expression et l'ouvrant de la suivante : `"Paul Martin" "compte rendu"` devient une seule expression (5ᵉ revue
  de task-449, B1). Écarter les expressions vides **après** l'appariement des guillemets, et tester deux paires voisines.
- Un critère a **deux lectures** (adresse entière comparée exactement, ou mots) : toute règle ajoutée au critère —
  plafond de mots, exactitude, normalisation — se décide et se teste **pour chacune**. Le plafond de 10 mots comptait les
  mots d'une adresse pourtant comparée en entier : une adresse choisie longue répondait 400 (6ᵉ revue de task-449, B1).
- Une **borne de coût SQL** (nombre de conditions qu'un texte tapé produit) se pose **une seule fois**, là où les
  conditions sont construites, sur ce qui est **réellement émis** (mots distincts, préfiltre compris) — jamais par des
  exemptions dispersées dans le lecteur du critère. Trois correctifs successifs du plafond de task-449 ont chacun ouvert
  un trou (adresse longue refusée, puis `"a a … a"` en ~245 `LIKE`, exemption « adresse » appliquée à l'objet) — 7ᵉ revue, B1.

**Preuve** : task-439, `SearchExactFirstHybridIntegrationTests.Hybrid_PatientWithMoreThan200Mails_…` (230 messages
anciens sous 460 homonymes partiels récents, tous trouvés page par page) et
`FullTextSearchSinglePassIntegrationTests.Semantic_MoreMatchesThanAPage_…`.

- Une colonne lue par la recherche (`Mails.Subject`, `FromName`, `FromAddress`, `MailContents.Body`,
  `MailAttachments.FileName`, `MailMedicalDocuments.Body`) porte une colonne générée `"SearchText"` qui en dépend
  (task-439, `SearchTextSchema`) : une migration qui change son type ou la renomme échoue tant que la colonne générée
  existe. La migration supprime `"SearchText"` de la table, puis `SearchTextIndex` la reconstruit au premier usage.

**Origine** : task-439. **Occurrences** : 1

## seuil-fixe-par-le-serveur — un seuil qui décide de ce que voit le médecin est fixé par le serveur et calibré sur un corpus, jamais laissé à chaque client

**Règle** : convention projet (justesse de la recherche, invisible au lint et à Sonar).

**Piège** (task-440, défauts R6 et R7) :
- le seuil de similarité de la recherche par le sens venait de la requête (`minSimilarity`), donc de chaque client : 0,7
  dans weda2 (réglage de la personne, deux valeurs sur la même boîte), 0,1 sur le mobile. La même recherche rendait
  6 résultats dans weda2 et 50 sur le mobile, et un mot absent de la boîte (`zorglubine`) en ramenait 50 sans rapport ;
- aucun des deux chiffres n'avait été mesuré. Avec `text-embedding-3-small`, la similarité d'un voisin sans rapport monte
  jusqu'à 0,448 sur le corpus de référence, et celle d'un vrai rapprochement descend à 0,28 : 0,1 laisse tout passer,
  0,7 ne laisse plus rien.

**Consigne** :
- Un seuil qui décide **ce que le médecin voit** (pertinence, similarité, score) est une constante du serveur
  (`SearchLimits.SimilarMinSimilarity`), la même pour tous les clients et toutes les personnes. Un paramètre de requête qui
  le porte encore est **déprécié et ignoré**, et la réponse dit le seuil réellement appliqué.
- La valeur se **calibre sur un corpus jugé** : courbe pertinence / seuil, engagement écrit (≥ 90 % de résultats
  pertinents, réponse vide pour un mot sans rapport), et un test qui la vérifie et qui casse si le modèle d'embeddings ou
  le corpus change (`SearchSimilarThresholdCalibrationTests`).
- Ce que le seuil perd est consigné, pas caché : chaque requête « par le sens » du corpus déclare ce qu'il rattrape
  réellement (`ReferenceQuery.Caught`).

**Preuve** : task-440, `SearchReferenceQualityTests.ReferenceQuery_SameAnswerWhateverTheClientThreshold` (24 requêtes
rouges sur le code d'avant) et `SearchSimilarThresholdCalibrationTests`.

**Origine** : task-440. **Occurrences** : 1

## recherche-par-similarite-indexee — une recherche par similarité passe par un index et ordonne sur la même expression ; une colonne `vector` sans dimension impose un index sur expression

**Règle** : convention projet (coût de la recherche, invisible au lint et à Sonar).

**Piège** (task-437, FND-010) :
- aucune migration n'avait posé d'index sur `Embedding` : chaque recherche par le sens calculait la distance de
  **toutes** les lignes de la boîte, en relisant chaque vecteur depuis TOAST. 2,2 ms sur la boîte du banc, 296 ms et
  70 439 pages sur une boîte de 11 178 mails : un coût qui suit la taille de la boîte reste invisible au banc ;
- la colonne est un `vector` **sans dimension** (plusieurs modèles, plusieurs dimensions dans une même base) : un index
  HNSW direct est refusé ;
- un index ne sert que si la requête **ordonne** sur la même expression et **limite**. Un filtre `distance <= seuil`
  posé avant le tri, ou une jointure que le planificateur peut réordonner (dossier en `EXISTS`), le fait repartir sur
  un balayage complet ; et son estimation de coût bascule d'un `ef_search` à l'autre.

**Consigne** :
- Toute recherche par similarité a son index HNSW, construit hors du chemin qui bloque l'ouverture des boîtes
  (`SearchTextIndex`), **partiel par modèle** (`WHERE "EmbeddingModel" = '<modèle>'`, en littéral) et **sur l'expression
  typée** (`("Embedding"::halfvec(D))`). La requête ordonne sur cette même expression et limite ; le seuil s'applique
  ensuite, le dossier aussi.
- La requête porte ses réglages en `SET LOCAL`, dans sa transaction : `hnsw.ef_search`, `hnsw.iterative_scan`, et
  `enable_seqscan = off` quand le plan bascule. Sans index, elle reste exacte.
- Le rappel se mesure contre la recherche exacte, sur de **vraies phrases de recherche** vectorisées comme en
  production (les vecteurs de la boîte elle-même donnent 100 % et ne prouvent rien) : 62 % au réglage par défaut
  (`m = 16`, `ef_search = 40`), 97,9 % au réglage retenu.
- Un test d'intégration relève le plan (`EXPLAIN`) de la requête émise et y cherche le nom de l'index.

**Preuve** : task-437, `SearchVectorIndexIntegrationTests` ; laboratoire
`Docs/audits/findings/plans/20261110-vectoriel-task-437/`.

**Origine** : task-437. **Occurrences** : 1

---

## critere-de-recherche-sur-toutes-les-sources — un critère s'applique au plein texte ET au sens, et se prouve par un proche écarté

**Règle** : convention projet (justesse de la recherche, invisible au lint et à Sonar).

**Piège** (task-443) : la recherche a trois parties (tous les mots, une partie des mots, proches par le sens) servies
par deux moteurs. Un critère branché sur un seul moteur laisse passer, dans la section des proches, un message qui ne
le respecte pas. Le médecin voit pourtant le critère actif. Un test sans vecteur, ou sans résultat proche, reste vert
dans les deux cas : il ne joue que le plein texte.

**Consigne** :
- Un critère se pose dans `SemanticSearchRepository.SearchByFiltersAsync`, jamais dans un seul moteur : le service
  croise les messages filtrés avec les deux moteurs. Une source de résultats nouvelle passe par ce croisement.
- Chaque critère a un test d'intégration de bout en bout qui **lit un résultat proche écarté**. Le générateur
  d'embeddings est constant, deux voisins portent le même vecteur, et seul celui qui respecte le critère est rendu, dans
  le groupe `Similar` (`SearchMedicalCriteriaIntegrationTests.Criterion_AppliesToTheSimilarResults_…`).
- **Une seule définition de « au moins un critère »** : `SearchFilterDto.HasAnyCriterion()`, portée par le contrat et
  lue par la validation de la requête, le service et l'historique. Un critère nouveau s'ajoute là, une fois. Sur
  task-443, trois copies avaient divergé : la validation refusait en 400 une recherche sans texte portant un critère
  nouveau, et l'historique n'enregistrait jamais une recherche sur un patient seul.

**Preuve** : task-443, mutation B8 (le croisement des proches retiré) rouge ; les trois recherches sans texte
répondaient 400 avant `HasAnyCriterion`.

**Origine** : task-443. **Occurrences** : 1

---

## identite-patient-exacte — une correspondance d'identité patient est exacte après normalisation ; l'INS ne sort jamais d'une réponse de recherche

**Règle** : convention projet (identito-vigilance, PGSSI-S), invisible au lint et à Sonar.

**Piège** (task-444) : désigner un patient depuis une saisie libre invite au rapprochement « pratique » : préfixe,
phonétique, distance d'édition, sens. Chacun propose au médecin un autre patient que celui qu'il a tapé : `bernart`
ouvrirait BERNARD, `Vidal` pourrait ouvrir `Collette`. C'est une erreur d'identité, pas une imprécision de recherche.
Le second piège est l'INS : elle est tentante comme champ de réponse (« pour vérifier ») et comme requête mémorisée
(l'historique la ré-affiche en clair), et un moteur sémantique l'enverrait au fournisseur d'embeddings.

**Consigne** :
- Une correspondance d'identité compare des **clés normalisées égales** : casse, accents, ligatures, tirets, espaces et
  apostrophes retirés (`PatientQuery.Key`, et son jumeau SQL dans `SemanticSearchRepository.PatientsDesignated`).
  Jamais `LIKE 'x%'`, `similarity()`, `soundex`, `levenshtein` ni recherche par le sens sur une identité.
- Les combinaisons admises sont fermées : nom (et prénom, dans les deux ordres), nom et date de naissance complète,
  INS complète. Un mot qui contient un chiffre, ou une phrase de plus de 4 mots, ne désigne personne.
- L'INS se **compare** en base et ne se **lit** pas : la projection ne la sélectionne pas, le DTO n'a pas de champ INS,
  seul son statut sort (`IsInsQualified`, via `InsIdentityDomain.IsQualifying`).
- Une requête reconnue comme INS (`PatientQuery.IsIns`) n'est **ni enregistrée dans l'historique**
  (`SearchHistoryService.RecordAsync`) **ni envoyée au moteur sémantique** (`SemanticSearchService.ExecuteRawSearchesAsync`).
- Le test d'intégration lit l'absence : le JSON brut de la réponse ne contient pas l'INS, un nom voisin ne rend aucun
  patient, et `GET /search/history` ne contient pas la requête INS.

**Preuve** : task-444, `SearchEnrichedResponseIntegrationTests`. Mutations B5 (prénom ignoré), B6 (nom approché à
6 lettres), B7 (INS gardée dans l'historique), B9 (date de naissance ignorée), toutes rouges.

**Origine** : task-444. **Occurrences** : 1

- **Exception décidée par l'humain (task-449)** : une **suggestion de saisie** complète un **début de mot** du nom
  ou du prénom (`bern` propose BERNARD), jamais une approximation (`bernart` ne propose personne). Elle ne désigne
  personne : le médecin **choisit** dans une liste qui montre date de naissance, sexe et « INS qualifiée »
  (`SemanticSearchRepository.SuggestPatientsAsync`). Une saisie de forme INS ne propose aucun patient.

---

## action-groupee-tracee-par-objet — une action groupée trace chaque objet touché au nom de son auteur, et nomme chacun de ses échecs

**Règle** : convention projet (règle 14, imputabilité PGSSI-S), invisible au lint et à Sonar.

**Piège** (task-448) : une route « en masse » se code naturellement comme un seul ordre (un `STORE` sur N UID, une
mise à jour SQL sur N lignes) suivi d'**une** trace, ou d'aucune. Le journal dit alors « 120 messages marqués lus »
au nom de la boîte, ou ne dit rien : le délégataire qui a agi disparaît, et un message touché n'a pas sa ligne. Les
routes `…/emails/bulk/status/read|unread|flagged|unflagged` avaient ce défaut (aucune trace du tout) jusqu'à task-587,
qui leur pose une trace par lot (`EmailFlagService.MarkAndTraceBatchAsync`). Le second piège est le compte rendu : un « 200 » global sur une action partielle présente comme fait ce qui ne l'est pas.

**Consigne** :
- Une action groupée **réutilise le chemin du geste unitaire** (`IEmailFlagService.UpdateEmail…StatusAsync`,
  `IImapFolderService.BulkMoveEmailsAsync`, `IImapService.DeleteEmailsAsync`), qui trace déjà **un acte par message**,
  au nom de la personne de la requête (`UserContextInfo`). Jamais un acte sans auteur. Seule exception : une route
  groupée **par UID dans un dossier** (`bulk/status/{read|unread|flagged|unflagged}`, task-587) trace **un acte par
  lot** qui nomme chaque message (`MailIds`, `RequestedCount`, `IgnoredCount`, `FailedCount`), sur le modèle de
  `FolderActionService.Trace`.
- Le périmètre est **la liste reçue**, jamais une requête rejouée à l'exécution : un message arrivé après la
  confirmation n'est pas touché.
- Le résultat compte les succès et **nomme chaque échec** (dossier, UID, raison : `not_found`, `already_in_trash`,
  `failed`) ; un refus du serveur pour un dossier nomme chacun de ses messages.
- Un plafond (`BulkMailActionRequestDto.MaxItems`) est vérifié **avant** tout effet, dans le contrat et dans le service.
- La mise à la Corbeille depuis la Corbeille est refusée (elle supprimerait définitivement).
- Le test d'intégration lit le journal de la boîte : N actes (ou, pour une route par UID, une trace de lot nommant les
  N messages) au nom du délégataire (RPPS, nom, rôle), aucun au nom du titulaire ni de la boîte.
- **Réutiliser un geste unitaire ne prouve pas qu'il trace** (revue de task-448 : « marquer non lu » ne traçait rien,
  et l'action groupée multipliait le trou). Le test d'intégration lit le journal pour **chaque action exposée**, pas
  pour une action représentative : une `[Theory]` par action, au nom du délégataire.
- Un refus qu'un nouvel essai ne changerait pas a **sa propre raison** (`folder_type_unknown`), jamais `failed`, que le
  client propose de réessayer.

**Preuve** : task-448, `FolderOperationsEndToEndTests.BulkActions`. Mutations B1 (déplacement non fait), B2 (périmètre
relu à l'exécution), B3 (lu inversé), B4 (message disparu non nommé), B5 (déplacement sans trace par message), toutes
rouges. Reprise après revue : C1 (garde de la Corbeille retirée), C2 (Corbeille non faite), C3 (Corbeille sans
trace), C4/C5 (étoile inversée), C6 (non lu sans trace), C7 (un seul dossier), toutes rouges.

- **Une route groupée par UID (hors recherche) trace le lot, pas chaque message** (task-587, sur le modèle de
  `FolderActionService.Trace`) : une trace imputée à la personne, `MailIds` (identifiants locaux des messages),
  `RequestedCount`, `IgnoredCount`, `FailedCount`. Un lot vide ne trace rien. L'action groupée sur les résultats d'une
  recherche (`bulk-actions`) garde la trace par message de son geste unitaire.
- **Un défaut connu et consigné se corrige ou devient une task, il ne reste pas une phrase** (task-587 : ce paragraphe
  nommait les routes `bulk/status/*` depuis task-448, et BugHunter les a retrouvées en P1). Quand un lot sert aussi un
  geste qui trace lui-même (« traité ⇒ lu » de task-454, qui trace `MailMarkedHandled`), ce geste garde une variante
  sans trace nommée comme telle (`UpdateEmailsReadStatusWithoutReadTraceAsync`).
- **Le garde d'architecture suit le chemin de l'action** : `EveryActionDeclaredTracedInCode_EmitsTheActOnItsOwnCallPath`
  (`tests/mss.mail.api.tests/Architecture/EveryControllerActionIsTracedTests.Paths.cs`) refuse une action
  `[TracedInCode(X)]` dont les appels n'atteignent aucun `AuditActionType.X`. L'ancienne garde cherchait le nom de
  l'acte dans tout le code, et le geste unitaire suffisait à la satisfaire. Un écart connu s'inscrit dans
  `KnownUntracedPaths`, avec sa raison et son suivi.
- **Chaque branche « en ligne / hors ligne » d'une action tracée trace** (task-625 : la branche hors ligne des quatre
  routes `status/*` ne faisait qu'enfiler, et la branche en ligne, qui traçait, suffisait au garde). Un geste hors ligne
  a le même effet local et la même trace, écrite **au geste** ; seul l'ordre au serveur attend, et la trace le dit
  (`queued offline…`). Le rejeu propage **sans** tracer. `EveryActionDeclaredTracedInCode_EmitsTheActOnlineAndOffline`
  suit les deux branches de `IsOnlineMode` ; un écart connu s'inscrit dans `KnownUntracedModeBranches`.
- **Deux gestes opposés hors ligne ne s'annulent pas** (task-625) : le serveur peut déjà porter l'état du premier. Le
  dernier geste remplace l'autre et part (`QueueOfflineGestureAsync`).

**Preuve** : task-587, `FolderOperationsEndToEndTests.BulkRead` (4 routes, journal relu par le titulaire, une trace de
lot au nom du délégataire, rouge sur `develop`), garde rouge sur `develop` (les 4 routes nommées),
`EmailFlagServiceCoverageTests` (mutations : trace retirée, `FailedCount` à 0, trace sur lot vide, ignorés non comptés,
toutes rouges).

**Origine** : task-448. **Occurrences** : 3 (task-587 : routes `bulk/status/read`, `unread`, `flagged` et `unflagged`, connues depuis task-448 ;
task-625 : branche hors ligne des routes unitaires `status/*`, connue depuis l'audit du 2026-12-20, CODE-061)

---

## canal-d-audit-borne-de-la-fixture — un test qui agit en masse vide le canal d'audit de la fixture ; un test qui lit le journal le vide avant d'agir

**Règle** : convention de test (intégration), invisible au lint et à Sonar.

**Piège** (task-448) : le canal d'audit de `UseCaseFixture` est **borné** (`AuditOptions.ChannelCapacity`, 1 000) et la
fixture n'en héberge **pas** le consommateur. Une action sur 120 messages y laisse 120 traces ; quelques tests de ce
genre le remplissent, et les traces suivantes partent vers le débord, hors du canal. Le test qui relit le journal
(`PersistAndReadJournalAsync`) trouve alors un journal vide : vert seul, rouge en suite complète (constaté sous
couverture Sonar, puis reproduit sur la seule collection `UseCases`).

**Consigne** :
- Un test qui produit des centaines de traces **vide le canal après avoir agi** (`ForgetTraces()` dans
  `FolderOperationsEndToEndTests.BulkActions`) : la collection s'exécute en série, ce qui reste appartient à des tests
  terminés.
- Un test qui lit le journal **vide le canal avant d'agir**, comme `MovingMessages_InvalidatesTheListingAndStatus…`.
- Un test vert seul et rouge en suite complète se rejoue d'abord **sur sa collection** : c'est elle qui partage l'état.
- **Récidive (task-653)** : `BackgroundSyncIngestionTests` relisait ses traces sans vider le canal avant d'agir. Vert dans l'ordre habituel, rouge
  quand la suite est jouée en lots. Le grep à passer couvre aussi `DrainTracesOf`.
- Preuve rouge : remplir le canal (`while (writer.TryWrite(new())) { }`) juste avant le geste. Sans `ForgetTraces()`, le test
  rougit sur un journal vide ; avec, il reste vert. Relire ses propres tests avec ce grep avant la revue :
  `PersistAndReadJournalAsync` ou `TakeTraces` sans `ForgetTraces()` plus haut dans le test.

**Origine** : task-448. **Occurrences** : 2 (task-643 : quatre tests neufs, trouvés en revue anticipée)

---

## etat-metier-hors-du-miroir-imap — un état de travail ne se rattache jamais en cascade à la ligne `Mails`

**Règle** : convention projet (intégrité médico-légale, PGSSI-S), invisible au lint et à Sonar.

**Piège** (task-453) : la ligne `Mails` est un **miroir IMAP jetable**. Un déplacement fait par un autre client, une
purge sur changement d'UIDVALIDITY, une suppression puis une restauration la détruisent, et le message revient sous un
nouvel `Id`. Tout ce qui y tenait en cascade disparaissait en silence : l'acquittement d'un résultat de biologie (trace
de la prise de connaissance) et le rattachement manuel d'un document à un patient. Aucun test ne le voyait, parce
qu'aucun ne déplaçait un message hors de la plateforme.

**Consigne** :
- Une trace ou un état métier (acquittement, rattachement manuel, état de travail : traité, report, attribution,
  note, suivi) porte la **clé d'ancrage** du document (`AnchorKey`, `DocumentAnchor.Compute`) et sa clé étrangère vers
  une ligne miroir (`MailMedicalDocuments`, `Mails`) est **nullable, `SET NULL`**, jamais `CASCADE`.
- Il est re-relié par `DocumentWorkStateRelinker`, à l'ingestion **et** après une purge, avec la règle d'ambiguïté
  (plusieurs documents de même clé : rien n'est re-relié). Modèle et raisons : `Docs/adr/ADR-2026-11-11-ancrage-etats-de-travail.md`.
- Un test d'intégration prouve qu'il survit à un déplacement **hors plateforme** (harnais
  `FolderOperationsEndToEndTests.WorkStateAnchoring` : `OtherImapClient.MoveAsync`, puis relecture du dossier), vu rouge.
- Le modèle EF déclare la même règle que la migration (`OnDelete(DeleteBehavior.SetNull)`). Une reprise de données
  n'est écrite que si l'humain la demande (task-453 : refusée, bases de test) ; elle calcule alors la clé en SQL et un
  test la compare à la clé C#.

**Preuve** : task-453, huit tests d'intégration rouges sur le code d'avant (acquittement absent après déplacement,
UIDVALIDITY, corbeille, délégataire ; patient manuel perdu) ; mutations M1 (re-liaison neutralisée), M2b (garde
d'ambiguïté), M3 (ancrage du rattachement manuel), M4 (clé SQL), M5 (re-liaison à la purge), toutes rouges.

**Origine** : task-453. **Occurrences** : 1

---

## route-identite-patient-jamais-exemptee — une route qui rend une identité de patient n'est jamais `TraceExempt`

**Règle** : convention projet (traçabilité PGSSI-S, règle 14), invisible au lint et à Sonar ; le test d'architecture
`EveryControllerActionIsTracedTests` exige une marque, pas la bonne.

**Piège** (task-449) : `GET /search/suggestions` était `TraceExempt` (« suggestions de saisie, sans résultat de
recherche ») parce qu'elle rendait une liste figée de termes médicaux. En proposant les patients de la boîte pendant la
frappe, la même route révèle des identités : l'exemption, posée pour l'ancienne réponse, en aurait caché la lecture.
Une raison d'exemption décrit la réponse **du jour** ; elle ne suit pas l'évolution de la route.

**Consigne** :
- Une action qui peut rendre un patient (nom, prénom, date de naissance) porte `[Audited]` ou `[TracedInCode]`,
  jamais `[TraceExempt]`. Quand seule une partie des réponses en rend (suggestions), le service trace ces réponses-là
  (`[TracedInCode]`), au nom de la personne, avec **combien** de patients — jamais les lettres tapées ni les noms.
- Une task qui change la réponse d'une route `TraceExempt` relit la raison de l'exemption.
- Le test d'intégration lit la trace dans le canal du vrai `AuditService` : présente quand un patient est rendu,
  absente sinon, sans le texte tapé.

**Preuve** : task-449, `SearchSuggestionsIntegrationTests.AnAnswerNamingAPatient_IsTraced…` ; mutations S5 (trace
retirée) et S6 (trace sans patient), rouges.

**Origine** : task-449. **Occurrences** : 1

---

## action-reclamee-bornee-au-suivi — un état qui réclame une action se borne à la date de début du suivi, comparée à la date d'arrivée

**Règle** : convention projet (charge du médecin, règle 14 : la date est une donnée de la boîte), invisible au lint et à
Sonar.

**Piège** (task-466) : la première synchronisation d'une boîte ingère des années d'historique. Chaque compte rendu de
biologie ancien devenait « à acquitter », et le compteur partait à plusieurs centaines le premier jour : un compteur que
personne ne peut vider n'alerte plus. Le comparer à la date d'**ingestion** (création de la ligne `Mails`) ne règle rien :
une purge sur changement d'UIDVALIDITY ou un déplacement hors plateforme ré-ingère le message aujourd'hui, et un compte
rendu de 2019 redevient « nouveau ».

**Consigne** :
- Un compteur, une liste ou un état qui **réclame une action** (à acquitter, à traiter, à relire) ne retient que les
  messages arrivés depuis la date de début du suivi de la boîte : `MessageTracking.TrackedSince(start)` en SQL,
  `MessageTracking.IsTracked` en mémoire. Une seule règle, partagée par le compteur, la liste et l'état.
- La date comparée est la **date d'arrivée** IMAP (`INTERNALDATE`, `Mail.ArrivalDate`), à défaut la date d'envoi —
  jamais la date de création de la ligne.
- Un message plus ancien reste consultable et actionnable : il ne **réclame** rien, il n'est pas masqué.
- Le test d'intégration prouve un message ancien purgé puis ré-ingéré (UIDVALIDITY) qui reste hors suivi, vu rouge.
- Le seed e2e qui dépose des messages AVANT la création de la base pose la date de début du suivi (`E2eSeed.SetTrackingStartAsync`).

**Preuve** : task-466, `FolderOperationsEndToEndTests.TrackingStart` ; mutations M1 (filtre SQL retiré), M2 (état
« Antérieur au suivi » retiré), M3 (date d'ingestion au lieu de la date d'arrivée), toutes rouges.

**Origine** : task-466. **Occurrences** : 1

---

## remplacement-global-recursion — remplacer des appels par un helper peut faire que ce helper s'appelle lui-même

**Règle** : invisible à la compilation, au lint et à Sonar. Le code compile, puis le processus de test meurt d'un
dépassement de pile, et xUnit affiche quand même `Passed!` sur un total tronqué.

**Piège** :
- task-478 : pendant la passe qualité, un script a extrait le formatage de l'en-tête `Cookie` dans
  `PscProxyClient.AddSessionCookie`, puis a remplacé partout `request.Headers.TryAddWithoutValidation("Cookie", …)`
  par l'appel au helper. Le corps du helper a été remplacé lui aussi : `AddSessionCookie(r, s) => AddSessionCookie(r, s);`.
  Résultat : 54 tests « Passed! » sur 74, avec `[FATAL ERROR] TestPipelineException`.
- task-349 : `Ct => Ct;`, né lui aussi d'un remplacement global (`agents/develop.md`, Step 4).

**Consigne** :
- Faire le remplacement des sites d'appel **avant** d'insérer le helper, ou exclure explicitement son corps du
  remplacement.
- Après le remplacement, relire le corps du helper : un membre à corps d'expression qui n'appelle que lui-même est le
  signe du piège.
- Comparer le total de tests au dernier passage connu (`Total`), en plus de `Passed!`.

**Origine** : task-349, task-478. **Occurrences** : 2

---

## code-externe-recopie — un code d'erreur d'un autre service se reprend de ses constantes, jamais d'une supposition

**Règle** : convention projet, invisible au compilateur. Un `contains("OPERATOR")` compile, et son test reste vert si
le test invente le même code.

**Piège** (task-478, revue du 2026-11-13, B2) : le serveur MCP traduisait le refus de l'opérateur en cherchant
« OPERATOR » dans le code d'erreur. api-mail renvoie en réalité `MAILBOX_ACCESS_REFUSED` (`Dtos/MailboxDto.cs`,
`MailboxErrorCodes`). Le test unitaire stubait `OPERATOR_VERDICT_REFUSED`, un code qui n'existe pas : le message prévu
n'arrivait jamais au médecin. C'est la variante « contrat » du test qui stube sa propre prémisse.

**Consigne** :
- Un code d'erreur, un nom de champ ou un statut d'un autre service se recopie depuis **sa** source (constante de
  `dtos-mss`, `ErrorCatalog` du proxy), avec le fichier cité en commentaire. La comparaison est exacte, jamais un
  `Contains`.
- Le test d'intégration simule la réponse avec ce code réel : la valeur stubée se copie depuis la source, elle ne
  s'invente pas.

**Origine** : task-478. **Occurrences** : 1

---

## cle-a-cote-du-secret — « chiffré au repos » ne vaut que si la clé n'est pas rangée en clair à côté

**Règle** : convention projet (sécurité, PGSSI-S cryptographie), invisible au lint et à Sonar.

**Piège** (task-478, revue du 2026-11-13, B1) : les jetons des médecins étaient chiffrés par Data Protection, mais le
trousseau était persisté dans la même base PostgreSQL (`PersistKeysToDbContext`), sans protection. Une sauvegarde de
la base suffisait à tout déchiffrer : le critère de DoD « chiffrés au repos » était rempli sur le papier seulement.

**Consigne** :
- Un trousseau Data Protection persisté (base, fichier, Redis) est toujours protégé : `ProtectKeysWithCertificate`
  (avec `UnprotectKeysWithAnyCertificate`) ou un coffre. C'est obligatoire hors développement, et le démarrage échoue
  sans.
- Le test d'intégration lit le trousseau en base et affirme qu'il est chiffré (`EncryptedData`, aucun `<value>`).

**Origine** : task-478. **Occurrences** : 1

---

## chemin-dans-les-journaux — un chemin de dossier ne va ni dans un journal, ni dans un message d'exception

**Règle** : convention projet (règle 12 : zéro fuite de donnée de santé), invisible au lint et à Sonar.

**Piège** :
- task-352, task-353 (api-mail) : « pas de chemin dans le message : un dossier peut nommer un patient ».
- task-478 (revue du 2026-11-13, S5) : le serveur MCP journalisait `RequestUri.AbsolutePath` vers api-mail, qui porte
  le dossier encodé (`Patients%2FDUPONT…`), et la garde de lecture seule le mettait dans son exception.

**Consigne** :
- Journaliser le **gabarit** de la route (`folders/{folder}/emails/{uids}`), jamais le chemin ni l'URL réels. Même
  règle pour le message d'une exception, que le framework journalise.
- Le test d'intégration fait un appel sur un dossier au nom de patient et affirme que ce nom est absent du journal
  capturé, dont il a d'abord vérifié qu'il n'est pas vide.

**Origine** : task-352, task-353, task-478, task-501. **Occurrences** : 3 (task-501, revue anticipée B3 : `NotifyMailHandlingChangedAsync` journalisait encore `folder=`, que la task étendait aux copies classées dans un dossier au nom de patient ; test `MailEnrichmentNotifierLogTests`.)

---

## travail-de-fond-attendu — un test qui déclenche un travail d'arrière-plan l'attend avant de rendre la main

**Règle** : convention projet (isolation des tests d'intégration), invisible au compilateur et au lint.

**Piège** (task-478, deux fois le même jour) : deux tests ont laissé partir une requête qui finissait après leur
remise à zéro des simulateurs WireMock. Le journal du test suivant en a hérité, et son `Assert.Single` est passé au
rouge, sur un test différent d'un passage à l'autre.
- Le test du délai dépassé d'api-mail laissait une réponse retardée de 4 s.
- Le test de la page « carte CPS » laissait une connexion CIBA lancée en arrière-plan par le serveur.

**Consigne** :
- Un test qui déclenche un travail qui lui survit attend sa fin avant de rendre la main : connexion CIBA en
  arrière-plan, réponse retardée, message publié sur un bus. On attend l'état final (`/login/status` hors de
  « pending ») ou l'entrée attendue dans le journal du simulateur.
- Un rouge qui change de test d'un passage à l'autre est d'abord suspecté d'être une fuite entre tests, avant
  d'être cherché dans le code.

**Origine** : task-478. **Occurrences** : 2

---

## champ-par-lecteur-hors-des-notifications — un champ calculé pour la personne qui lit ne voyage pas nul dans une notification partagée

**Règle** : convention projet (contrat `MailDto`, SSE), invisible au lint, à Sonar et aux tests unitaires.

**Piège** (task-459) : `MailDto.Reply` (« Vous avez répondu… ») est calculé à la lecture, pour la personne
qui lit (`IsByCurrentPerson`). Les notifications d'enrichissement (SSE `EmailsEnriched`) portent aussi des
`MailDto`, construits par l'enrichissement et diffusés à **toute** la boîte : elles ne le calculent pas, et
le sérialisaient `"reply": null`. Les deux clients **fusionnent** le message reçu sur leur ligne
(`updateMailInList(uid, email)`, et le détail mobile le **remplaçait**) : le null effaçait le bandeau posé
par la lecture, quelques secondes après l'affichage. Tests unitaires et d'intégration verts ; seul le
parcours e2e `E2E-DETAIL-006` l'a vu (icône absente de la ligne, alors que la liste servie la portait).

**Consigne** :
- Un champ de `MailDto` calculé **pour la personne** (ou absent du chemin d'enrichissement) porte
  `[JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]` : une notification qui ne le connaît pas
  ne l'écrit pas.
- Côté client, un message reçu par notification se **fusionne** sur celui affiché (`{ ...current, ...enriched }`),
  jamais ne le remplace.
- Un tel champ ne se calcule jamais dans un chemin de diffusion partagé : « vous » n'y a pas de sens.

**Preuve** : `MailReplySummaryServiceTests.AnEnrichmentNotification_CarriesNoNullReply_AndKeepsARealOne`,
rouge sur le contrat 605.0.0 (sans l'attribut) ; spec mobile `mail-detail.page.spec.ts` (notification
d'enrichissement qui garde le bandeau).

**Origine** : task-459 (`/develop`, attrapé par le parcours e2e écrit avec la fonctionnalité). **Occurrences** : 1

---

## apres-envoi-reussi-rien-d-annulable — Après le succès SMTP, aucun effet local annulable ni en échec, et l'archivage après ce dont il dépend

**Règle** : convention projet (invariant task-272 / task-330 : « le message est parti, jamais un échec d'envoi
rétroactif »), invisible au lint et à Sonar.

**Piège** (task-459) : l'enregistrement de la réponse (base de la boîte, file des drapeaux) avait été intercalé entre
le succès SMTP et la mise en file de l'archivage « Envoyés », avec le jeton de la requête. Un client qui se déconnecte
à cet instant fait lever `OperationCanceledException` : pas de copie dans Envoyés, 499 sur un message parti, et sur
`pending-emails/{id}/send` ou l'envoi d'un brouillon, un message parti redevient envoyable (double envoi médical).
Tous les tests étaient verts : aucun n'abandonnait la requête après l'envoi.

**Consigne** :
- Dans `OutgoingMailService`, tout effet local entre le succès SMTP et la mise en file de l'archivage (enregistrement,
  drapeau, trace) reçoit `CancellationToken.None` et ne lève jamais : il est best-effort, annulation comprise. Ainsi
  rien ne peut empêcher l'archivage qui suit.
- **L'ordre suit les dépendances, pas la prudence** : un effet dont l'archivage dépend passe avant lui. L'archivage
  note l'emplacement de la copie sur la ligne `MailReplies` (`UPDATE`, pas d'upsert) et la file de fond dépile aussitôt
  en production : mettre l'archivage en file d'abord perd l'emplacement dès que l'`APPEND` gagne la course contre
  l'`INSERT` (constaté en revue sur la reprise 1 de task-459, invisible aux tests : `DeterministicBackgroundTaskQueue`
  n'archive qu'au drainage, après la requête). Un test fige l'ordre (`Received.InOrder`).
- Un effet ajouté sur ce chemin vient avec un test qui annule le jeton **dans** l'envoi SMTP et constate l'envoi en
  succès et l'archivage engagé.

**Preuve** : `OutgoingMailServiceTests.SendAsync_AClientThatAbortsRightAfterTheSend_StillGetsItsReplyArchived`, rouge
sur le code d'avant (OCE remontée, archivage absent) ; `SendAsync_TheReplyIsRecordedBeforeItsArchiveIsQueued`, rouge
sur l'ordre inversé de la reprise 1.

- **Rien de ce qui suit le 250 ne requalifie l'issue** (task-473) : ni une trace d'audit refusée par un journal saturé
  (`UnavailableException` après avoir parqué la trace), ni une mesure. Dans `SmtpService`, seule la transmission est dans le
  `try` dont le `catch` décide de l'issue ; les traces de succès et d'échec passent par une garde qui ne relance pas. Une
  remise incertaine reste incertaine même si sa trace est refusée.
- **Tous les chemins qui suivent un 250, pas seulement celui qu'on corrige** (task-473, revue, B4) : la task avait
  gardé `SmtpService`, `DraftService` et `OutgoingMailService`, et laissé `MailCancellationService` marquer l'original
  « annulé » avec le jeton de la requête et sans garde. Une panne de base faisait répondre 500 à un annule-et-remplace
  parti, et le médecin le renvoyait. Avant de clore un correctif de cette règle, lister les appelants de l'envoi
  (Serena `find_referencing_symbols` sur `ISmtpService.SendMailAsync` et sur les rappels d'envoi) et vérifier chaque
  `await` qui suit un succès. Un effet non fait (original non marqué) se **dit** dans la réponse, jamais en échec.

**Origine** : task-459 (revue anticipée, B1 ; passage 2, N1 — né du premier correctif). task-473 (double envoi sur journal saturé : 503, envoi confirmé rendu « prêt à envoyer » ; revue, B4 : annule-et-remplace). **Occurrences** : 4

### version-de-migration-unique — Une migration se date à la minute, et après la dernière du jeu

**Règle** : convention projet (FluentMigrator, `api-mail`).

**Piège** (task-459 / task-466) : deux tasks menées le même jour ont daté leur migration `MailDb` de
`20261113120000` (« le jour, à midi », l'habitude de 12 des 20 migrations du jeu). Chacune compilait et passait ses
tests seule, et les deux PRs étaient vertes. Réunies sur `develop`, le coureur refuse le jeu au démarrage, et une
base qui a déjà joué l'une tient l'autre pour appliquée (même ligne `VersionInfo`). Vu seulement au `/merge`, par le
conflit de `MailDataContext.cs`.

**Consigne** :
- Le numéro d'une nouvelle migration est l'**heure réelle de sa création, à la minute** (`yyyyMMddHHmm00`), jamais
  `…120000` ; il est **postérieur à la dernière migration du jeu sur `origin/develop`** (la relire avant d'écrire).
- À chaque synchronisation avec `develop` (`/review`, `/merge`), relire la liste des migrations : une migration
  arrivée entre-temps avec un numéro supérieur ou égal impose de renuméroter la sienne (et de recréer les bases de
  développement qui ont joué l'ancien numéro).

**Preuve** : `TenantRegistryMigrationScopeTests.EveryMigration_HasAVersionOfItsOwnWithinItsSet`, rouge sur les deux
migrations au même numéro, vert après la renumérotation de `AddMailReplies` en `20261113130000`.

**Origine** : task-459 (`/merge`, synchronisation avec task-466). **Occurrences** : 1

### borne-de-saisie-egale-a-la-colonne — Une borne de saisie et la longueur de sa colonne viennent de la même constante

**Règle** : convention projet (contrat ↔ schéma, invisible au build et aux tests unitaires).

**Piège** (task-486) : le contrôleur plafonnait le nom d'un tag à 20 caractères, et `Tags.Name` / `Tags.Code` étaient
des `varchar(20)` depuis `SetupMigration`. Les deux nombres s'accordaient par hasard, sans lien dans le code. La task
relevait le plafond de saisie à 40 : chaque nom de 21 à 40 caractères, accepté par la validation, finissait en
**500** à l'écriture. Les tests unitaires du contrôleur et de la règle étaient verts ; seul le test d'intégration au
plafond exact (40 caractères) l'a vu.

**Consigne** :
- Avant de changer une borne de saisie (longueur, nombre d'éléments), lire la **colonne** qui la stocke
  (`SetupMigration` et les migrations suivantes, `HasMaxLength` du modèle). La borne, la migration et le modèle
  lisent la **même constante** (ici `TagNameRule.MaxLength`).
- Le test d'intégration écrit une valeur **au plafond exact** à travers la route, et une au-delà (400) : la borne
  se prouve des deux côtés, jamais par un seul cas « trop long ».
- **Chaque refus** de la règle (vide, trop long, caractère interdit) et **chaque équivalence** (accents, casse,
  espaces) a son cas d'intégration, `detail` lu dans la réponse : un message de refus qui change de langue est un
  comportement modifié (règle 1b). Sur task-486, trois refus et l'équivalence des accents n'étaient prouvés qu'en
  unitaire (revue anticipée, B1).

**Preuve** : `FolderOperationsEndToEndTests.ANameOfFortyOneCharacters_IsRefusedWith400ProblemJson_InFrench_AndNothingIsCreated`
(500 sur 40 caractères sans `WidenTagNamesMigration`), `WidenTagNamesMigrationTests`.

**Origine** : task-486 (/develop). **Occurrences** : 1

### base-neuve-de-test-sans-pool — Une base créée pour un test s'ouvre sans pool Npgsql

**Règle** : convention projet (tests d'intégration `api-mail`, invisible tant que la collection ne déborde pas).

**Piège** (task-331, puis task-486) : Npgsql tient un pool **par chaîne de connexion** et garde ses connexions inactives
cinq minutes. Un test qui crée sa propre base (test de migration sur base neuve, base jetable) laisse donc un pool
orphelin par base. Le conteneur de la collection atteint `max_connections`, et des classes **sans rapport** tombent en
`53300: sorry, too many clients already`, vertes seules. Sur task-486, trois bases de `WidenTagNamesMigrationTests`,
écrites sur le modèle de `ContactMssAddressIsDefaultMigrationTests` (qui garde son pool), ont fait tomber les 6 tests
de `MailboxPrefillIntegrationTests`, deux suites complètes sur deux.

**La marge vit dans les fixtures** (task-603, 6ᵉ récidive) : `PostgreSqlFixture` démarre avec `max_connections=400`, comme
`UseCaseFixture` depuis task-432. Le 2026-12-24, 8 tests de `MailboxPrefillIntegrationTests` sont tombés deux fois, sous Visual
Studio puis en ligne de commande, et le conteneur a été mesuré à 99 connexions sur 100. Cinq correctifs ciblés n'avaient pas
suffi : la collection grossit à chaque task. `PostgreSqlFixtureMaxConnectionsTests` garde cette marge.

**Consigne** (la marge n'excuse pas un pool orphelin) :
- Toute chaîne de connexion vers une base créée par le test porte `Pooling = false` (ou passe par
  `PostgreSqlFixture.CreateIsolatedContextAsync`, qui le fait déjà). Vaut aussi pour la chaîne donnée au coureur
  FluentMigrator (`BaseRepository.CreateServices`).
- Un rouge `53300` qui revient à l'identique sur deux suites complètes n'est pas un flaky : chercher d'abord les bases
  que **la task** a ajoutées à la collection.

**Preuve** : suite d'intégration complète 6 rouges `MailboxPrefill` avec le pool, 1 314 / 1 314 vertes avec
`Pooling = false` sur les bases de `WidenTagNamesMigrationTests`.

**Origine** : task-331 (fixture), task-486 (/develop, test de migration), task-603 (marge de la fixture). **Occurrences** : 6
(task-331, 391, 400, 432, 486, 603)

### assert-all-jamais-sur-du-vide — `Assert.All` sur une collection filtrée se garde d'un `Assert.NotEmpty`

**Règle** : convention projet (tests `api-mail`, « vert qui ment » invisible à la relecture).

**Piège** (task-456) : `Assert.All(journal.Where(t => t.ActionType == TagAdded), t => Assert.True(t.IsSystemAct))` est
vrai sur une collection **vide**. Le harnais enrichissait les messages dans un scope sans `MailboxId` : aucune trace de
pose n'arrivait au journal de la boîte, et le test restait vert. La mutation « pose imputée à la personne »
(`IsSystemAct = false`) a **survécu** ; c'est elle qui a révélé le trou.

**Consigne** :
- Avant un `Assert.All` (ou un `Assert.DoesNotContain` qui conclut « aucun ») sur une collection **filtrée**, affirmer
  qu'elle n'est pas vide (`Assert.NotEmpty`) ou en compter les éléments attendus.
- Un test de traces d'acte système ou de fond agit sous l'identité que la production recopie (boîte comprise :
  `CopyIdentityTo`), jamais dans un scope nu.

**Preuve** : avec `Assert.NotEmpty`, le test est rouge tant que l'enrichissement ignore la boîte, puis vert ; la
mutation `IsSystemAct = false` est alors rouge (4 traces sur 4).

**Origine** : task-456 (/develop, mutation survivante). **Occurrences** : 1

---

## boite-de-test-partagee — deux tests d'intégration ne partagent pas la boîte (`userIndex`) d'une même collection

**Règle** : convention de test (intégration, `UseCaseHttpHost`), invisible au compilateur, au lint et à Sonar.

**Piège** (task-454, trouvé par task-457) : `StartAsync(userIndex, …)` ouvre la boîte IMAP **et** la base de l'utilisateur
synthétique `userIndex`. `TheBulkHandling_…` et `TheToHandleCounterPageAndTagFilter_…` utilisaient tous deux `4549` :
selon l'ordre d'exécution de la collection, le compteur « à traiter » du second comptait les six messages déposés par le
premier (8 au lieu de 4). Vert seul, vert en revue, rouge dans la suite d'une autre task.

**Consigne** :
- Un nouveau test prend un `userIndex` **inutilisé dans tout le projet** : avant de l'écrire,
  `grep -rhoE "45[0-9]{2}" tests/mss.mail.integration.tests --include=*.cs | sort | uniq -c` (adapter le préfixe).
- Deux personnes de la **même** boîte (titulaire et délégataire) partagent volontairement un `userIndex` dans **un seul**
  test ; jamais d'un test à l'autre.
- Un test qui compte (compteur, page, total) est le premier suspect quand il rougit en collection et pas seul.

**Preuve** : task-457, suite `FolderOperationsEndToEndTests` (92 tests) rouge sur le compteur (8 contre 4), verte après
avoir donné `4553` au test du traitement groupé.

**Origine** : task-457 (/develop). **Occurrences** : 1

### lecture-imap-ponctuelle-par-le-chemin-existant — Lire un message entier passe par `BuildEmlAsync`, jamais par une copie

**Règle** : convention projet (`api-mail`, connexion IMAP partagée de la session), invisible au lint et à Sonar.

**Piège** (task-487) : une nouvelle méthode `ImapService.GetMimeMessageAsync` ouvrait le dossier en lecture et le
laissait ouvert. L'analyse suivante réutilise un dossier déjà ouvert sans le resélectionner (`if (!imapFolder.IsOpen)`) :
elle ne voyait plus les messages arrivés depuis. L'accusé de lecture déposé ensuite n'a jamais été enregistré, et la
conversation restait « distribué ». La méthode copiait en plus `IMailExportService.BuildEmlAsync`, qui referme le
dossier et rend `NotFound` pour un message disparu, là où la copie levait une exception.

**Consigne** :
- Pour lire un message entier (accusé, rapport, export), appeler `IMailExportService.BuildEmlAsync`. Ne pas ajouter de
  méthode à `IImapService` pour cela.
- Toute lecture ponctuelle qui ouvre un dossier sur la connexion partagée le referme dans un `finally`.

**Preuve** : `ConversationEndToEndTests.ReceivedReports_…` rouge tant que le dossier restait ouvert (mutation M20 de la
première série), vert avec `BuildEmlAsync`.

**Origine** : task-487 (/develop, test d'intégration rouge). **Occurrences** : 1

### fichier-de-test-texte-et-autocrlf — Un fichier texte attendu par un test se compare fins de ligne normalisées

**Règle** : convention projet (tests `api-mail`), invisible au lint et à Sonar.

**Piège** (task-487) : le corpus de la vue chat (`Conversation/Corpus/*.expected.txt`) est écrit en LF. Git l'extrait en
CRLF sur un poste Windows (`core.autocrlf`). Le texte de la bulle est en LF : le test aurait été vert sur le poste qui
l'a écrit et rouge sur le suivant.

**Consigne** : un test qui lit un fichier texte versionné pour le comparer à une sortie normalise les fins de ligne
(`Replace("\r\n", "\n")`) avant de comparer, ou le fichier est déclaré `-text` dans `.gitattributes`.

**Origine** : task-487 (/develop, relu avant le commit). **Occurrences** : 1

---

### npgsql-instant-utc-colonne-sans-fuseau — Un instant UTC ne se compare pas à une colonne `timestamp without time zone`

**Règle** : convention projet (`api-mail`), invisible au build, à Sonar et aux tests qui n'empruntent pas la branche.

**Piège** (task-462, reprise 1) : le plancher de la Boîte de réception comparait `ArrivalDate ?? SentDate` (colonnes
sans fuseau de `Mails`) à un instant lu dans `MailFollowUps.RequestedAt` (`timestamp with time zone`, donc
`Kind=Utc`). Npgsql refuse la requête (« Cannot write DateTime with Kind=UTC to PostgreSQL type 'timestamp without time
zone' ») : `GET follow-ups/returned` tombait en 500, une fois sur deux, selon que la date la plus ancienne venait de la
demande ou de la copie envoyée. Le test « survit au déplacement » rougissait sous des mutations sans rapport : ce n'était
pas un flaky.

**Consigne** :
- avant de comparer un instant à une colonne de `Mails` (dates d'en-tête, d'arrivée), le poser
  `DateTime.SpecifyKind(…, DateTimeKind.Unspecified)` ; la date d'en-tête est en heure du serveur (task-466) : un
  plancher recule d'une marge plutôt que de supposer l'UTC ;
- un test qui rougit sous une mutation qui ne le concerne pas se rejoue seul plusieurs fois sur le code non muté avant
  d'être déclaré flaky : lire son erreur d'abord.

**Preuve** : `AnEvaluationBeforeTheSentCopyIsIngested_DoesNotFail`, déterministe, rouge sous la mutation R9 (plancher
remis en UTC) avec 5 autres tests.

**Origine** : task-462 (/develop, reprise 1). **Occurrences** : 1

---

### repere-imap-par-uidnext — Un repère « depuis tel instant » dans un dossier IMAP se prend en UID, pas en date

**Règle** : convention projet (`api-mail`), invisible au build et aux tests à boîte entièrement ingérée.

**Piège** (task-462, reprises 1 et 2) : pour savoir si une réponse a pu arriver sans être ingérée, le rappel cherchait
le dernier message ingéré « arrivé avant l'envoi » par sa date (`ArrivalDate ?? SentDate`). Les dates mentent : heure du
serveur dans l'en-tête (task-466), en-tête antidaté, et surtout un message ancien remis dans le dossier (COPY/MOVE garde
INTERNALDATE) reçoit un UID **au-dessus** d'une réponse plus récente. Le repère sautait la réponse : fausse relance.

**Consigne** : relever l'`UIDNEXT` (et l'`UIDVALIDITY`) du dossier au moment qui sert de repère, et l'enregistrer. Tout
message arrivé depuis porte un UID au moins égal ; un `UIDVALIDITY` changé invalide le repère (les UID ont repris).
Sans repère, attendre tout le dossier : retarder, jamais conclure à tort.

**Preuve** : `AnOldMessagePutBackAboveAnUningestedReply_NoFalseNudge` et `AnOldInboxMessageNeverIngested_DoesNotHoldTheReturn`,
rouges sur le plancher par dates.

**Récidive task-640, dans l'autre sens** : la lecture du courrier du jour remontait les rangs et s'arrêtait au premier message
ancien, tenant les messages du jour pour un suffixe contigu. Un message remis en réception par notre propre route de
déplacement la vidait. **Un message ancien ne prouve rien sur les précédents** : une lecture par rang s'arrête sur un paquet
entier hors du critère, jamais sur un message, et son test remet un message ancien au dernier rang.

**Origine** : task-462 (/review --code, passage 2). **Occurrences** : 2 (task-640)

---

### lot-borne-avant-decision — Un traitement par lots qui conditionne une décision lit depuis un repère, et diffère s'il en reste

**Règle** : convention projet (`api-mail`), invisible aux tests qui n'ont qu'un élément à traiter.

**Piège** (task-462, reprise 1) : avant de faire revenir un rappel, l'évaluation classait les 20 accusés non classés les
**plus récents**, puis décidait. Un échec de remise arrivé tôt, suivi de plus de 20 accusés plus récents, n'était jamais
lu : le message non distribué revenait « Sans réponse », et plus jamais relu ensuite. Le test avait un seul accusé.

**Consigne** : un lot borné qui conditionne une décision se lit **depuis le repère** de la décision, dans l'ordre
d'arrivée (du plus ancien au plus récent) ; s'il reste des éléments à lire, ou si la lecture s'interrompt, la décision
**attend** la passe suivante. Le test met plus d'éléments qu'un lot, l'élément décisif en premier.

**Preuve** : `ADeliveryFailureFollowedByManyReports_StillClosesTheFollowUp`, rouge sur la lecture « 20 plus récents ».

**Origine** : task-462 (/review --code, passage 2). **Occurrences** : 1

---

### champ-de-dto-tous-les-chemins — Un champ dont dépend une décision se vérifie sur tous les chemins qui fabriquent le DTO

**Règle** : convention projet (`api-mail`), invisible aux tests qui n'empruntent qu'un chemin.

**Piège** (task-462, reprises 2 et 3) : le plancher d'un rappel se fiait à `FolderDto.UidValidity`. Le chemin de liste
d'`ImapService` (`BuildFolderDto`) ne le posait pas, et son STATUS ne le demandait pas : 0 partout. Le chemin du cache
(`CreateCachedFolderDto`) ne le portait pas non plus. La garde n'était jamais active, et la revue a vu un écart entre
chemins sans voir qu'aucun ne portait la valeur.

**Consigne** : avant de fonder une décision sur un champ d'un DTO, lister **tous** les chemins qui le fabriquent (lecture
fraîche, cache, ingestion, simulateur) et vérifier que chacun le pose ; un test d'intégration passe par le chemin du
cache (`KeepInCache` sur le substitut) quand la décision en dépend.

**Preuve** : `OnACacheHitOfTheInbox_TheFloorHolds`, rouge sous R13 (cache sans UIDVALIDITY et comparaison stricte).

**Origine** : task-462 (/review --code, passage 3). **Occurrences** : 1

---

### fenetre-imap-tolerance-horloge — Une fenêtre « depuis tel instant » sur des dates IMAP tolère l'écart d'horloge

**Règle** : convention projet (`api-mail`), invisible aux tests qui laissent passer plus d'une seconde.

**Piège** (task-462, reprise 3) : « seules les réponses arrivées après la demande » comparait l'INTERNALDATE IMAP (à la
seconde, horloge du serveur de messagerie) à l'instant de la demande (horloge de l'API). Une réponse déposée juste après
la demande paraissait antérieure : sur le banc, le VM Docker retarde d'environ une seconde, et le test ne passait que
seul.

**Consigne** : une fenêtre fondée sur des dates IMAP recule d'une tolérance d'horloge (5 min pour le rappel), et un
« antérieur » se teste avec un écart franc (une heure), jamais à la seconde.

**Origine** : task-462 (/develop, reprise 3). **Occurrences** : 1

---

### decision-de-liste-en-base — Ce que décide la liste des messages se lit en base, jamais sur le serveur de messagerie

**Règle** : convention projet (`api-mail`, `OnlineMailDataProvider` et `OfflineMailDataProvider`), invisible aux tests
qui ne regardent qu'un cas réussi.

**Piège** (task-462, reprise 3, constat N1 du passage 4) : le correctif d'AH3 relisait le rapport d'échec sur le serveur
(`BuildEmlAsync` : verrou de session, connexion, FETCH du message entier) depuis `MailFollowUpService.ApplyAsync`. Or
`ApplyAsync` est appelé sans garde à chaque page d'en-têtes. La liste faisait un FETCH par rappel en échec partiel, à
chaque chargement. Un verrou contesté ou un dossier qui ne s'ouvre pas faisait échouer tout le `GET`, là où la liste
ne lisait avant que la base.

**Consigne** :
- Une décision prise à chaque page de la liste (enrichissement d'un `MailDto`) ne lit que la base.
- Ce qu'il faut lire dans le message sur le serveur (adresses d'un rapport, en-tête rare) se lit **une fois**, au
  classement ou à l'ingestion, qui relit déjà le message. On le garde dans une colonne.
- Avant d'ajouter un appel dans une méthode partagée, lister ses appelants (`grep` sur le nom) : une méthode appelée
  par les deux fournisseurs de la liste est sur le chemin chaud.

**Preuve** : `AFailureClassifiedThenGoneFromTheServer_TheListStillClosesIt` (le rapport classé puis effacé du serveur,
la liste d'Envoyés clôt le rappel « non distribué »), rouge sur le code de la reprise 3 et sous la mutation N1.

**Origine** : task-462 (/review --code, passage 4). **Occurrences** : 1

---

## S1905 — pas de cast vers `string?` d'une valeur déjà `string`

**Règle** : `csharpsquid:S1905` (cast inutile), MINOR.

**Piège** (task-462, `/sonar`, ×4) : pour fabriquer un tuple `(string? Name, string? Address)`, le code écrivait
`((string?)r.Name, (string?)r.Address)`. La conversion de `string` vers `string?` est une identité : Sonar signale chaque
cast.

**Consigne** : laisser le type cible porter la nullabilité. Déclarer la variable ou la collection au type voulu
(`List<(string? Name, string? Address)> recipients = [.. mail.To.Select(r => (r.Name, r.Address))];`), ou passer le tuple
nu à un paramètre déjà typé. Contrôle mécanique : `agents/develop.md` §Q 2b (`\(string\?\)\w`).

**Origine** : task-462 (/sonar). **Occurrences** : 2 (task-537 — `(string?)` sur `Match.Groups[…].Value` dans un test frais, vu par le grep de §Q 2b avant le push : la consigne tient quand le grep tourne)

### catalogue-erreur-document-regenere — Un code d'erreur ajouté au catalogue régénère `docs/codes-erreur.md`

**Règle** : convention projet (`api-mail`, `ErrorCatalogDocumentTests`), invisible aux tests filtrés.

**Piège** (task-498, /develop) : `MAILBOX_AGING_THRESHOLDS_INVALID` a été ajouté à `ErrorCatalog` sans régénérer le
document versionné des fiches. Les tests filtrés de l'agent étaient verts ; seule la suite complète d'`api.tests` l'a vu
(`TheDocumentInTheRepository_IsTheOneTheCatalogRenders`).

**Consigne** : tout ajout ou changement dans `src/Application/Errors/ErrorCatalog.cs` (ou dans `MailboxErrorCodes`
quand le code entre au catalogue) se commite avec le document régénéré :
`MSS_WRITE_ERROR_CATALOG_DOC=1 dotnet test tests/mss.mail.api.tests --filter ErrorCatalogDocumentTests`.

**Preuve** : `ErrorCatalogDocumentTests` rouge sur `b568314c`, vert après régénération (`61aadb25`).

**Occurrences** : 2 (task-508 — trois codes `ASSISTANT_*` ajoutés, document régénéré avant le commit après la suite complète ; la consigne tient quand on la lit)

---

### html-recu-conversion-lineaire — Un HTML reçu par messagerie se lit avec un parseur HTML5, jamais avec un convertisseur écrit à la main

**Règle** : convention projet (api-mcp, et tout code qui réduit un HTML de message en texte), invisible au build et aux
tests sur des HTML ordinaires.

**Piège** (task-479, `/review --code` passages 1 à 4) : la réduction du corps HTML pour l'assistant IA a été écrite à
la main, quatre fois, et chaque correctif a créé le défaut suivant. D'abord des regex quadratiques (`RegexMatchTimeoutException`
sur 4 Mo). Puis un `<head>` sans `</head>` qui sortait vide, et `</header` qui fermait `<head`. Puis une recherche de
fermeture relancée jusqu'à la fin pour chaque bloc (quadratique), et un `<body>` cité dans un script qui faisait fuir
le script. Puis un `<title>` non fermé collé au corps, `<!--!>` pris pour une fin de commentaire, un `<` final orphelin,
des blancs Unicode pris pour des blancs HTML, `noscript` et `template` mal traités. Le HTML est une spécification
de plusieurs centaines de pages : un convertisseur maison en redécouvre les règles une par une, en revue.

**Consigne** :
- lire le HTML avec le **parseur HTML5 d'AngleSharp** (déjà dans api-mail et api-mcp), en mode sans script, comme un
  client de messagerie. La référence est **le texte qu'afficherait le client du médecin**, pas une règle maison ;
- **ne jamais appeler `TextContent`** sur un arbre reçu : il est récursif, et une imbrication profonde (40 000 `<div>`)
  fait déborder la pile, donc tombe le processus. Parcourir l'arbre avec une pile explicite ;
- **borner l'entrée avant l'analyse** : le parseur lui-même est super-linéaire sur une imbrication profonde ou des `<`
  en rafale (mesuré : 0,7 s à 100 000 caractères, 2,9 s à 200 000). Couper sans demi-paire de substitution, sans
  entité ni début de balise tronqués, et dire que le corps est tronqué ;
- **ne jamais réécrire le HTML avant l'analyse**, et **borner l'analyse par un délai** (`ParseDocumentAsync` avec un
  jeton d'annulation). Des balises de mise en forme aux attributs tous différents, rouvertes sous chaque texte, sont
  **clonées** par la reconstruction des éléments actifs du HTML5 (mesuré : 20 890 caractères → 1 002 003 éléments,
  634 Mo ; 3 000 balises → 38 s). Les clones ne passent pas par `HtmlParserOptions.OnCreated` : on ne peut pas les
  compter. Les réécrire (`b` → `span`, `a` → nom neutre) a été tenté aux reprises 5 et 7 de task-479 : chaque
  réécriture s'écarte de la spécification (sortie du contenu SVG, `font` à attributs) et a rouvert une fuite. Avec
  un délai de 250 ms, l'analyse s'arrête à ~260 ms et 6 à 16 Mo. Au-delà du délai, le corps n'est pas rendu et
  l'appelant le dit ; l'annulation de l'appelant reste une annulation ;
- masquer ce que la feuille de style par défaut du HTML5 cache (attribut `hidden`, `noembed`, `noframes`, `datalist`,
  `dialog` et `details` fermés, repli de `video` / `audio`) : c'est une voie d'injection d'instructions vers une IA ;
- tester au plafond réel, avec un appel de chauffe et une borne de temps, des entrées hostiles (`<div>`, `<`, `<b><i></b></i>`,
  `<script>`, `<title>`, commentaires répétés) et les cas de bord de la spécification (`<!-->`, `<!--!>`, `--!>`,
  `</script` suivi d'un blanc non ASCII, `<title>` ou `<head>` non fermés, `noscript`, tableaux).

**Preuve** : `MessageTextTests` (39 cas), dont `Of_AHostileHtmlAtTheRealCeiling_IsReducedInLinearTime` et
`Of_RendersWhatAnHtml5ClientShows`, chacun vu rouge sur l'une des versions écrites à la main.

**Origine** : task-479 (reprises 1 à 4 : chaque convertisseur écrit à la main a été corrigé en revue anticipée, jusqu'au
remplacement par le parseur). **Occurrences** : 1

---

### apphost-ne-voit-pas-les-types-de-l-api — L'AppHost Aspire ne référence pas l'assembly des projets qu'il lance

**Règle** : comportement du SDK Aspire (`Aspire.AppHost.Sdk`), invisible à la lecture du `.csproj`.

**Piège** (task-502, `/po` puis `/develop`) : l'US affirmait « l'AppHost référence `mss.mail.api.csproj`, donc atteint
`Application` ». C'est faux. Le SDK pose `ReferenceOutputAssembly=false` sur toute `ProjectReference` d'un AppHost :
la référence sert à lancer le projet comme ressource, et ses types ne sont pas visibles du code de l'hôte. Aucun
fichier de `src/AppHost` n'utilisait d'ailleurs un type de l'API ou d'`Application`.

**Consigne** :
- avant d'écrire qu'un projet « atteint » un autre par une référence, vérifier qu'un fichier du premier utilise déjà
  un type du second (`git grep "^using"`), ou lire les cibles du SDK ;
- pour partager une constante ou une petite classe sans dépendance entre `Application` et l'AppHost, **lier le fichier
  source** (`<Compile Include="..\Application\…" Link="…" />`), comme `mss.mail.api.tests` compile déjà
  `AppHostSecrets.cs`, `E2eProfile.cs` et `FlagsmithSeeder.cs`. Ne pas ajouter de référence d'assembly
  (`IsAspireProjectResource="false"`) : elle tirerait `Application` et ses dépendances dans l'hôte ;
- un fichier lié ne dépend que de la BCL : il compile dans deux assemblies.
- le type lié existe alors **en double**, dans `mss.mail.application` et dans `mss.mail.AppHost`. Aucun projet ne
  référence l'AppHost aujourd'hui. Un projet qui référencerait les deux (tests `Aspire.Hosting.Testing`, par exemple)
  aurait un CS0433 à chaque usage : lui poser un alias `extern`, ou sortir le type dans une petite bibliothèque.

**Preuve** : `Aspire.AppHost.Sdk/Sdk/Sdk.targets` (« Default AppHost ProjectReference items to not be referenced in
the AppHost »), et le build d'api-mail vert avec `FeatureFlags.cs` et `FeatureFlags.Descriptions.cs` liés.

**Origine** : task-502 (/develop, constaté avant d'écrire le code). **Occurrences** : 1

---

### page-de-liste-budget-sql — Une lecture « seulement si… » ajoutée à la page de liste part presque toujours

**Règle** : convention projet (budget de commandes SQL de la page de liste), invisible au lint et à Sonar.

**Piège** (task-494, `/develop`) : pour savoir quels messages non lus d'un fil comptent, `GetThreadFolderViewsAsync`
lisait la génération du dossier (`MailFolders`) par une commande de plus, « seulement si une ligne candidate est non
lue ». Les candidates comprennent les messages de la page eux-mêmes : la condition est vraie dès qu'un message de la
page est non lu, donc sur presque toute boîte de réception. La page passait de 32 à 33 commandes SQL.

**Consigne** :
- une donnée de plus pour la page de liste voyage dans une commande **déjà émise** : colonne de plus dans une
  projection, ou sous-requête scalaire (`db.MailFolders.Where(…).Select(…).FirstOrDefault()` dans le `Select`) ;
- une lecture « paresseuse » se juge sur la fréquence réelle de sa condition, pas sur son intention ;
- après tout changement d'une requête de `GetEmailHeadersAsync` / `GetMailsByUidsAsync`, jouer
  `FolderOperationsEndToEndTests.TheListPage_ServesTheStage_WithoutOneMoreSqlCommand` avant la suite complète.

**Preuve** : ce test, rouge à 33 commandes sur la première écriture, vert à 32 une fois la génération lue dans la
commande des candidates.

**Origine** : task-494 (/develop, attrapé par la suite complète avant tout commit). **Occurrences** : 1

---

### agregat-a-la-generation-courante — Une lecture qui agrège des messages a le même périmètre que la lecture d'un message

**Règle** : convention projet (identité d'un message = dossier + génération + UID, task-179), invisible au lint et à Sonar.

**Piège** (task-586, BugHunter) : `PatientRepository.GetWithUnreadMailsAsync` (tableau de bord « patients avec courrier
non lu ») joignait les documents à `Mails` sans filtre de génération. Une ligne d'une ancienne génération, écrite
tardivement avant la synchronisation suivante, faisait réapparaître le patient avec un « dernier non-lu » que
`GetMailAsync` ne trouvait pas. Les lectures d'un message filtraient la génération, pas l'agrégat.

**Consigne** :
- tout compteur, liste ou tableau de bord construit sur `Mails` (directement ou par `MailMedicalDocuments.Mail`) passe par
  `MailHandlingQueries.CurrentGeneration(db, …)`, comme les lectures base-d'abord ;
- depuis une autre table, filtrer par `currentMailIds.Contains(x.MailId)` sur cette même requête, sans réécrire le
  prédicat de génération à la main ;
- un test qui sème un dossier de génération connue sème aussi une ligne d'une autre génération, et affirme qu'elle ne
  compte pas.

**Preuve** : `BugHunterTests.UnCourrierPerimeNeDoitPasFaireReapparaitreLePatientParmiLesNonLus` et
`PatientsWithUnreadMailsEndToEndTests` (vraie pile HTTP, PostgreSQL), rouges avant le correctif.

**Origine** : task-586 (/develop). **Occurrences** : 1

---

### test-de-program-main-sans-environnement-ambiant — Un test qui joue `Program.Main` écrit tous les prérequis du démarrage dans son dossier de contenu

**Règle** : convention projet (isolation des tests d'intégration), invisible au lint et à Sonar.

**Piège** (task-506, `/sonar`) : les tests de préséance de la configuration jouent le vrai `Program.Main` sur un dossier
de contenu temporaire. Ils ne passaient que si une autre fixture avait déjà chargé `Api/Mail/.env` (`DotEnvLoader`)
dans l'environnement du **processus** : `OpenAi:ApiKey` y venait. Verts dans la suite Debug de `/develop`, ils étaient
rouges en Release sous `/sonar` (autre ordre des fixtures), rouges joués seuls, et l'auraient été en CI (pas de `.env`).

**Consigne** :
- un test qui construit l'hôte de l'API écrit dans son dossier de contenu **toutes** les clés exigées au démarrage
  (`Keycloak:Authority` hors Development, `OpenAi:ApiKey` quand un fournisseur IA vaut `OpenAI`…), avec des valeurs
  factices jamais appelées ;
- une variable d'environnement qui changerait le verdict se teste en tête (`Skip` dynamique), jamais en supposant
  qu'elle est absente ;
- un test nouveau se joue **aussi seul** (`--filter`) avant le commit : vert seul et vert en suite.

**Preuve** : `ProgramConfigurationPrecedenceTests`, 5 rouges « La clé OpenAi:ApiKey est exigée » joués seuls avant
`ApiContentRoot.HostPrerequisites`, verts seuls et en suite Release après.

**Origine** : task-506 (/sonar, attrapé par la passe de couverture Release). **Occurrences** : 1

---

### purge-bornee-a-uidnext — Une purge par différence avec une liste lue plus tôt se borne à l'UIDNEXT lu avec elle

**Règle** : convention projet (`api-mail`), invisible aux tests qui n'intercalent rien entre la lecture et la purge.

**Piège** (task-473) : la synchro de fond supprimait tout UID présent en base et absent du `SEARCH ALL` lu plus tôt. Un mail
inséré entre-temps par une requête de premier plan était supprimé avec son contenu, ses documents et ses étiquettes, puis
ré-ingéré sous un autre identifiant, ré-analysé et notifié deux fois. Le premier plan portait déjà la borne (task-353).

**Consigne** : « disparu » = absent de la liste ET inférieur à l'`UIDNEXT` lu avec elle, par `VanishedMails.Among` (helper
commun aux deux chemins). `UIDNEXT` inconnu : rien n'est disparu. Une purge évince aussi les caches du message.

**Preuve** : `BackgroundSyncIngestionTests.AMailInsertedByTheForegroundDuringTheSync_SurvivesItsPurge` (arrivée intercalée par
`BackgroundSyncInterleave`), rouge sans la borne.

**Origine** : task-473 (/develop). **Occurrences** : 1

### verrou-distribue-jeton-par-acquisition — Un verrou qu'on libère ou qu'on renouvelle se prend par un bail

**Règle** : convention projet (`IDistributedLockService`).

**Piège** (task-473) : la valeur du verrou était `MachineName:ProcessId`, commune à toutes les acquisitions du processus. Un
appelant qui dépassait le TTL libérait (ou prolongeait) le verrou qu'un autre appelant du même processus avait repris. Et
le résultat de `TryRenewAsync` était ignoré : deux pods synchronisaient la même boîte.

**Consigne** : un verrou libéré ou renouvelé se prend par `TryAcquireLeaseAsync` ; le `DistributedLease` (clé + jeton de
l'acquisition) est seul à le renouveler et à le libérer. Un renouvellement **refusé** arrête le travail qu'il protège
(une panne, elle, ne l'arrête pas). `TryAcquireAsync` ne sert qu'aux créneaux jamais libérés.

**Preuve** : `SyncControlPlaneIntegrationTests.Un_bail_perime_du_meme_processus_ne_libere_pas_le_verrou_repris_depuis` (Redis
réel), `BackgroundSyncServiceCoverageTests.StartSyncAsync_WhenTheLeaseRenewalIsRefused_StopsBeforeTheNextFolder`.

**Origine** : task-473 (/develop). **Occurrences** : 1

### verrou-local-rendu-quoi-qu-il-arrive — Le rendu d'un verrou en processus ne dépend jamais d'un appel distant

**Règle** : convention projet (verrous de `MailClientSessionManager` + `IDistributedLockService`).

**Piège** (task-589, BugHunter BH-70a53e98b2ef8e64) : `ImapService.ReleaseFetchLocksAsync` libérait le verrou Redis, puis
rendait le verrou de lecture en processus, sans `try/finally` entre les deux. Une seule panne de restitution Redis
(`TimeoutException`) sortait avant le rendu local : le verrou par boîte et dossier, partagé par l'instance, restait fermé,
et toute lecture suivante d'un nouvel en-tête du dossier attendait jusqu'à l'annulation, jusqu'au redémarrage du pod. Le
commentaire disait « rendu inconditionnellement » ; le code ne l'était pas.

**Consigne** : dans une libération de plusieurs verrous, le verrou en processus se rend dans un `finally` qui enveloppe
tous les appels distants (Redis, base). La panne attendue de la restitution distante (`RedisException`,
`TimeoutException`) est absorbée par `TryReleaseAsync` (`DistributedLockReleaseExtensions`), qui la journalise en
avertissement : le bail expire seul, et le travail protégé est déjà fait. Une autre exception remonte, mais après le rendu
local. Ne pas réécrire ce `catch` : appeler l'extension.

**Preuve** : `FetchLockReleaseFailureEndToEndTests` (vraie pile HTTP, Dovecot, base du praticien, Redis simulé qui échoue
une fois), `ReadListLockContentionTests.ADistributedReleaseFailure_StillReleasesTheInProcessLock_AndTheReadSucceeds`.

**Origine** : task-589 (/develop). **Occurrences** : 1

### jamais-datetime-now — Une échéance interne en UTC (`TimeProvider`), une heure lue par une personne à l'heure de Paris

**Règle** : convention projet (`api-mail`).

**Piège** (task-473) : `DateTime.Now` (heure du serveur) datait les réclamations de la file, l'accusé de lecture (sans
décalage) et l'export, et décidait « aujourd'hui ». Les pods tournent en UTC, le médecin vit à Paris : à 23 h 30 UTC en
hiver, « aujourd'hui » était la veille, et l'accusé disait une heure fausse d'une à deux heures.

**Consigne** :
- jamais `DateTime.Now` ; une échéance interne lit `TimeProvider` (UTC), écrite sans `Kind` dans une colonne sans fuseau
  (voir `npgsql-instant-utc-colonne-sans-fuseau`) ;
- ce qu'une personne lit (accusé, export, vues « aujourd'hui ») passe par `PractitionerDay` : `ReadableWithOffset`
  (« 10/12/2026 23:37 (UTC+01:00) »), `DateOf`, `InParis` ;
- un test fixe l'horloge (`FakeTimeProvider`) et couvre le passage à l'heure d'été.

**Preuve** : `ParisTimeTests`, `ReadReceiptEndToEndTests.TheReceipt_IsDatedInParisTime_WithItsOffset`.

**Origine** : task-473 (/develop). **Occurrences** : 1

---

### flag-ajoute-trois-gardes — Un feature flag ajouté touche trois contrôles de la suite complète

**Règle** : convention projet (`api-mail`, `FeatureFlagsConventionTests`, `FeatureFlagsDocumentTests`), invisible aux tests filtrés.

**Piège** (task-508, /develop) : `mcp_assistant_access` ajouté à `FeatureFlags.All` avec un défaut à froid `false`. Trois tests de la
suite complète ont rougi, aucun test filtré : la liste littérale « fail-closed » de `FeatureFlagsConventionTests`, le document
`docs/feature-flags.md`, et le profil e2e (`E2eProfile.ForcedFeatureFlags`) qui doit allumer le flag pour les parcours.

**Consigne** : un flag dont le défaut à froid est `false` s'ajoute dans le même commit à (1) la liste littérale de
`FailClosedList_IsCompleteAndAnchoredOnTheAiPipeline`, (2) `docs/feature-flags.md` régénéré
(`MSS_WRITE_FEATURE_FLAGS_DOC=1 dotnet test tests/mss.mail.api.tests --filter FeatureFlagsDocumentTests`), (3) `E2eProfile.ForcedFeatureFlags`
si un parcours e2e le requiert. Même geste pour un membre d'`AuditActionType` : `AuditActionTypeContractTests` (table des rangs et total).

**Occurrences** : 1

---

### harnais-nouvelle-dependance-controleur — Une dépendance ajoutée à un contrôleur existant se compose dans le harnais d'intégration

**Règle** : convention projet (`tests/mss.mail.integration.tests/UseCases`), invisible aux tests de la task seule.

**Piège** (task-508, /develop) : `AssistantController` a reçu `IAssistantAccessService`. Le harnais `FolderOperationsEndToEndTests`
compose ses propres services : les sept tests neufs, qui enregistraient le service eux-mêmes, étaient verts, et quatre tests
de task-479 sur le même contrôleur rendaient 500.

**Consigne** : après avoir ajouté un paramètre au constructeur d'un contrôleur, jouer **toute** la classe de harnais qui le sert
(`--filter FullyQualifiedName~FolderOperationsEndToEndTests`), et enregistrer la dépendance dans `StartTeamAsync`, pas dans le test neuf.

**Occurrences** : 1

---

### sql-brut-date-parametre-datetime — Un SQL brut ne passe pas un `DateTime` en paramètre sans connaître son `Kind`

**Règle** : Npgsql, SQL brut (`ExecuteSqlRaw`, `ADO.NET`) hors des conversions d'EF.

**Piège** (task-508, /develop) : `AssistantAccessRepository` passait `DateTime.SpecifyKind(DateTime.UtcNow, Unspecified)` en paramètre d'un
`INSERT … ON CONFLICT` brut : `Cannot write DateTime with Kind=Unspecified to PostgreSQL type 'timestamp with time zone'` (500). EF,
lui, convertit à l'écriture ; le SQL brut ne le fait pas.

**Consigne** : dans un SQL brut, laisser la base poser l'instant (`now() AT TIME ZONE 'utc'`), ou passer par EF.

**Occurrences** : 1

---

### garde-route-sans-boite-ecriture — Une garde qui exempte les routes sans boîte doit encore refuser leurs écritures

- **Piège** : task-508 (/review --code, passage 1, B1) : la garde du canal de l'assistant faisait `return` sur toute route
  `[MailboxNotRequired]` après le contrôle du flag. Avec le niveau « aucun » ou « lecture », une requête portant la clé
  du canal pouvait détacher ou rattacher une boîte (`DELETE`/`POST Account/mailboxes`), alors que le réglage promet
  « lecture seule : sans rien modifier ». Le texte de la task décrivait ce comportement, et il était faux.
- **Consigne** : une garde fondée sur le niveau d'accès classe la requête (lecture ou écriture) **avant** de regarder si
  la route a une boîte. Sans boîte, aucun niveau n'existe : seule la lecture passe. Le test d'intégration prend une
  route sans boîte et sans `[Authorize]` (le harnais n'a pas de schéma d'authentification), par exemple `POST Sync/logout`.
- **Preuve** : `ARouteWithoutMailbox_RefusesAWriteThroughTheChannel_WhateverTheLevel`, rouge quand le refus est retiré.
- **Occurrences** : 1

---

### preuve-au-niveau-du-correctif — Un correctif dans un service se prouve en exécutant ce service, pas son seul dépôt

- **Piège** : task-473 (/review --code, passage 1, B1 et B2). Le correctif de la file des gestes portait sur
  `FlagPropagationService` (rendre sans compter) et `PendingActionService` (annuler l'action en cours) ; le test
  d'intégration n'appelait que le dépôt. Le correctif des consommateurs de contacts (rejouer une panne passagère) n'avait
  que des tests unitaires sur service simulé, alors que la DoD demandait un test d'intégration. Remettre l'ancien code
  du service ne faisait rougir aucun test d'intégration.
- **Consigne** : la mutation qui prouve un correctif (règle 1b) se pose **dans le fichier corrigé**. Si le test qui la
  voit rouge n'exécute pas ce fichier, ce n'est pas la preuve. Pour un service sans route : le service réel résolu dans
  un scope de la fixture, sur Postgres et la vraie messagerie. Pour un consommateur du bus : le vrai consommateur
  derrière `AddMassTransitTestHarness` en mémoire, avec la politique `UseMessageRetry` du point d'entrée, et la panne
  injectée par un intercepteur de commande. Une ligne de DoD qui dit « test d'intégration » se lit à la lettre.
- **Preuve** : `PendingActionClaimEndToEndTests.ThreeClicksDuringAnOutage_…`, `TheOppositeGesture_CancelsTheActionInFlight_…`,
  `CdaContactTransientFailureReplayTests`, rouges par mutation du service ou du consommateur.
- **Occurrences** : 1

---

### dedoublonnage-reporte-tout — Une migration qui fusionne des doublons reporte tout ce qu'ils portent avant de les supprimer

- **Règle** : CLAUDE.md règle 7c, point 5 (une suppression de données que voit le médecin exige une décision humaine).
- **Piège** : task-473 (/review --code, passage 1, B3). Le dédoublonnage des contacts CDA reportait favori, étiquettes,
  groupes et documents, puis supprimait les doublons. La cascade `FK_ContactMssAddresses_Contacts` emportait leurs
  adresses MSSanté, et le téléphone et les notes saisis sur un doublon étaient perdus. Le commentaire « ce sont les
  mêmes » n'était vérifié par rien.
- **Consigne** : avant le `DELETE`, faire l'inventaire de **toutes** les tables enfants en `OnDelete(Cascade)` et de
  toutes les colonnes qu'une personne peut remplir, et reporter chacune sur la ligne gardée (sans doublon, sans écraser
  une valeur déjà là). Le test de migration sème une valeur distincte dans chaque table et chaque colonne, et affirme son
  report. Ce qui ne peut pas être reporté sans choix (deux valeurs différentes) part à l'arbitrage humain.
- **Preuve** : `UniqueCdaContactIdentitiesMigrationTests.ExistingCdaDoubles_CarryTheirAddressesPhoneAndNotes_ToTheKeptContact`,
  rouge sans le report.
- **Occurrences** : 1

---

### transition-d-etat-conditionnelle — Une transition d'état disputée s'écrit en un ordre conditionnel, jamais « lire puis enregistrer »

- **Piège** : task-473 (/review --code, passage 1). `PendingActionRepository.ReleaseClaimAsync` lisait la ligne, la
  contrôlait, puis `SaveChanges`. Le geste opposé (`CancelInFlightAsync`, ajouté par la même task) pouvait la supprimer
  entre les deux : `DbUpdateConcurrencyException`, et toute la passe de rejeu s'interrompait. Récidive, task-661 : deux
  réactivations simultanées d'un rattachement détaché réussissaient toutes les deux, car aucun index unique ne départage deux `UPDATE`.
- **Consigne** : quand plusieurs acteurs font passer la même ligne d'un état à l'autre (réclamer, rendre, échouer,
  annuler), chaque transition est un `ExecuteUpdate` / `ExecuteDelete` filtré sur l'état de départ, et le nombre de
  lignes touchées dit si elle a eu lieu. Ces méthodes ne se testent pas sur le fournisseur en mémoire : sur Postgres.
  Une règle `DO INSTEAD NOTHING` reproduit la ligne disparue sous l'UPDATE.
- **Preuve** : `PendingActionClaimEndToEndTests.ReleasingAClaimThatVanishesUnderIt_ReturnsFalse_WithoutThrowing`, rouge sur
  le code d'avant.
- **Occurrences** : 2 (task-473, task-661)

---

### relire-reecrire-stub-non-defaut — Un outil qui relit puis réécrit un objet se teste sur un stub dont chaque champ porte une valeur non par défaut

- **Piège** : task-513 (/review --code, passages 1 et 2). `update_draft` et `send_draft` relisent un brouillon d'api-mail
  puis le renvoient entier (PUT, ou corps de l'envoi qui remplace le brouillon enregistré). Le stub `DraftDto` mettait
  `name = null` et tous les drapeaux à `false`, sans annule-et-remplace. Les tests restaient verts alors que l'outil
  effaçait le nom affiché des destinataires (B1). Après le correctif S1, ils seraient aussi restés verts si l'envoi
  avait perdu l'accusé de lecture ou l'annule-et-remplace (B4). Un champ perdu en route reprend sa valeur par défaut,
  et un stub qui ne porte que des valeurs par défaut ne peut pas voir la perte.
- **Consigne** : dès qu'un code lit un objet d'un fournisseur et en réécrit tout ou partie, le stub donne à **chaque**
  champ que le code doit préserver une valeur distincte de son défaut (nom non nul, booléen à `true`, entier non nul,
  pièce jointe avec contenu). Le test affirme chacun dans la requête reçue par le fournisseur simulé, et se voit rouge
  par mutation sur au moins un champ. C'est le pendant « API » de `dedoublonnage-reporte-tout`.
- **Preuve** : `DraftToolsTests.SendDraft_SendsTheComparedDraft_WithEverythingItCarries` (mutations M11 à M13) et
  `UpdateDraft_ReplacesOnlyTheGivenFields_AndKeepsTheRestOfTheDraft` (nom affiché), rouges sur le code fautif.
- **Occurrences** : 2 (task-513 B1, puis B4 dans la même task)

---

### anomalie-biologie-lue-par-biologyinterpretation — L'anomalie d'un résultat se lit par `BiologyInterpretation`, et un compteur de biologie applique le prédicat « document actif »

- **Règle** : convention projet (invisible à Sonar).
- **Piège** : task-467. Plusieurs listes locales des codes HL7 (table 0078) décidaient chacune si un résultat était
  anormal : `">"`, `"<"`, `"LU"`, `"HU"` ou un code en minuscules passaient pour normaux, et le widget « biologie
  anormale » ne voyait jamais le résultat hors échelle d'un laboratoire. Les compteurs de biologie (fiche patient,
  widget, puce « Bio à acquitter ») comptaient aussi les documents supplantés, retirés ou doublons confirmés.
- **Consigne** : un code d'interprétation reçu se lit par `BiologyInterpretation.ReadReceived` (normalisé, un code
  inconnu compté par la métrique `mssante_biology_unknown_interpretation_codes_total`), et toute décision
  « anormal / critique » passe par `IsFlaggedCode` / `IsCriticalCode`. Jamais de liste locale de codes. Une requête
  qui compte ou liste des résultats de biologie part de `ActiveMedicalDocuments.Of(db)` (ou `ForPatient`), jamais
  de la table des documents nue. Cela vaut aussi pour les files internes (`PendingReportsAsync`, qui alimente les
  compteurs de travail et la liste « en retard »). Chaque route qui en dépend a son test d'intégration.
- **Consigne (métrique)** : une étiquette de métrique qui reçoit une valeur venue d'un émetteur externe a une
  cardinalité bornée. On garde une forme fermée (ici `[A-Z<>]`, 16 caractères au plus), et tout le reste est rangé
  sous `other`. Borner la longueur ne suffit pas.
- **Preuve** : `LaboratoryFlagsEndToEndTests` (7 tests d'intégration), rouges sur le code d'avant ;
  `BiologyInterpretationTests` rouges par mutation (normalisation retirée, métrique coupée) ;
  `ACriticalReportReceivedTwice_…` (reprise 1), rouge par mutation du prédicat de `PendingReportsAsync`.
- **Origine** : task-467
- **Occurrences** : 1

---

## S6932 — lire un en-tête par `[FromHeader]`, pas par `Request.Headers`

**Occurrences : 1** (task-508, `/sonar` — `AssistantController.GetAccessAsync` testait
`Request.Headers.ContainsKey("Client-Email")`.) Dans une action de contrôleur, un en-tête se lie au modèle :
`[FromHeader(Name = "Client-Email")] string? clientEmail`, puis `clientEmail is not null`. Même sémantique
(en-tête absent = `null`), et le contrat apparaît dans la signature. Hors contrôleur (middleware, filtre),
la règle ne s'applique pas.

---

## api-mcp — dates des résultats MCP en RFC 3339

**Occurrences : 1** (task-526, rejet de la liste des messages non lus par un client MCP).

**Consigne** — Une date qui sort d’api-mcp porte son fuseau. Un `DateTime` sans fuseau lu
d’api-mail est `Unspecified` et vaut UTC. Lui attribuer `Utc` sans décaler l’heure dans la
sérialisation commune de `ToolRunner`. Convertir une heure locale au même instant UTC.
En intégration, simuler une date sans fuseau et contrôler les réponses réussies avec le
validateur strict de `McpTestClient`. NJsonSchema seul accepte une date sans fuseau.

---

### piece-associee-par-appariement-univoque — Une pièce jointe n'est associée à un document que si l'appariement est univoque

- **Piège** : task-468 (bug de recette). Un mail de laboratoire portait un HPRIM à deux patients et deux PDF. Seul le
  premier PDF du message était lu, et il était attaché à **chaque** compte rendu. Une fois les documents rattachés, la
  fiche d'un patient affichait le PDF d'un autre patient. Le code supposait « un message = un patient ».
- **Consigne** : une pièce (PDF, image) ne s'attache à un document que si elle le désigne **lui seul**, et s'il n'est
  désigné que **par elle**. Un document et une pièce dans le message suffisent. Sinon, il faut le nom du fichier source
  ou le nom du patient en toutes lettres. Dans le doute, la pièce reste une pièce du message, associée à aucun
  document. Toutes les pièces candidates sont lues, jamais `Take(1)`. Test obligatoire : deux documents, deux pièces
  dans l'ordre inverse, plus le cas ambigu.
- **Preuve** : `HprimMedicalDocumentsTests` (appariement par nom, cas ambigu et homonyme),
  `IdentityVigilanceEndToEndTests.AnHprimForTwoPatients_WithTwoNamedPdfs_…` et E2E-PATIENT-005, rouges sur la mutation
  « premier PDF à chaque document ».
- **Occurrences** : 1

### jamais-de-date-deduite-du-nir — Jamais de date de naissance déduite du NIR

- **Piège** : task-468. `InsValidationService` fabriquait une date de naissance au 1er du mois, avec un siècle deviné,
  à partir des chiffres 2 à 5 du NIR. Les deux clients l'affichaient dans la confirmation d'identité avant envoi. Le NIR
  ne porte ni le jour ni le siècle (et les mois 20 à 99 existent) : le médecin confirmait une identité sur une date
  inventée.
- **Consigne** : un trait d'identité ne se **déduit** jamais d'un identifiant. Il vient d'une source qui le porte : la
  fiche patient, le document, l'INSi. Absent, il est absent : le champ reste vide, il ne reçoit pas de valeur par
  défaut.
- **Preuve** : `InsValidationServiceTests.NeverDeducesABirthDate`, rouge sur l'ancien service.
- **Occurrences** : 1

### rattachement-automatique-identite-sure — Un rattachement automatique exige une identité sûre, le doute va à la file à intégrer

- **Piège** : task-468. Un document CDA dont la clé INS était fausse, ou dont la date de naissance contredisait la fiche
  trouvée par l'INS, était rattaché d'office à cette fiche, voire créait une fiche avec une INS invalide. En
  identitovigilance, une erreur de rattachement est plus grave qu'un document laissé à intégrer.
- **Consigne** : un rattachement **automatique** n'a lieu qu'avec une identité sûre. Pour les domaines NIR et NIA, la clé
  de contrôle doit être valide, et les traits du document (nom de naissance, date de naissance) ne doivent pas
  contredire la fiche. Au moindre doute, le document va dans la file « à intégrer », avec un log sans donnée de santé
  (motif et domaine seulement). L'humain tranche par le rattachement manuel, qui reste possible.
- **Preuve** : `IdentityVigilanceEndToEndTests` (clé fausse, date contradictoire), rouges sur l'ancien rattachement ;
  `PatientIdentityCheckTests`.
- **Occurrences** : 2 (task-612 : le prénom, troisième trait, n'était pas comparé ; voir l'entrée suivante)

### lien-qui-masque-borne-a-la-fiche — Un lien qui masque un document ne vaut que dans la fiche où il a été posé

- **Piège** : task-612. Déplacer un document porteur d'une INS était refusé ; la task a levé ce refus. La copie d'un compte
  rendu reçu deux fois (`DuplicateOfId`), déplacée dans une autre fiche, n'y apparaissait nulle part : le lien vers
  l'original resté dans la première fiche la masquait toujours. De même, détacher une nouvelle version laissait
  l'ancienne invisible (`SupersededByDocumentId`).
- **Consigne** :
  - lever un interdit sur un document oblige à relire **tout ce qui supposait cet interdit** : liens, filtres,
    compteurs, clés d'ancrage ;
  - un document masqué par un autre passe par `ActiveMedicalDocuments.NotHiddenInItsRecord()`, jamais par un
    `DuplicateOfId == null` écrit à la main ;
  - dans le doute, ne pas masquer : un doublon affiché gêne, un document invisible est un risque clinique (task-193).
- **Preuve** : `PatientFolderEndToEndTests.ACopyMovedToAnotherRecord_IsReadInItsFolder_ItsDocumentsAndItsBiology`,
  `ANewVersionDetached_LetsThePreviousOneBeReadAgain_UntilItIsPutBack` et
  `FolderOperationsEndToEndTests.ACopyMovedToAnotherRecordByHand_IsReadThere_AlsoWhenReanalysedThenMoved`.
- **Origine** : task-612 (revue anticipée, B1)
- **Occurrences** : 1

### trait-d-identite-toutes-les-valeurs — Un trait d'identité se compare avec toutes les valeurs du document, jamais avec la dernière lue

- **Piège** : task-612. Le contrôle d'identité comparait le nom et la date de naissance, pas le prénom : le document d'un
  proche, envoyé par erreur sous l'INS du patient, entrait seul dans sa fiche. Et le parseur CDA ne gardait que le
  **dernier** prénom lu, alors qu'un document en porte plusieurs (prénom d'usage, premier prénom, liste des prénoms de
  naissance). Comparer cette seule valeur aurait renvoyé à la main des documents bien rangés.
- **Consigne** :
  - un trait d'identité se compare avec **toutes** les valeurs du document ; une qui concorde suffit, une valeur absente
    ne contredit pas ;
  - un parseur garde toutes les valeurs d'un champ répétable, en plus de celle qui s'affiche ;
  - une règle de comparaison (casse, accents, traits d'union, mots entiers) vit dans une seule fonction pure, couverte
    par des tests de **propriétés** sur des cas générés à graine fixe (symétrie, réflexivité, invariance), en plus de la
    table d'exemples ;
  - avant de durcir un rattachement automatique, compter sur le corpus de test les documents « à intégrer » avant et
    après.
- **Preuve** : `PatientIdentityCheckTests`, `PatientFirstNamePropertyTests` et
  `IdentityVigilanceEndToEndTests.ADocumentWithAnotherUsedFirstName_ButACommonBirthFirstName_IsFiled`, rouges quand seul
  le prénom affiché est comparé.
- **Origine** : task-612 (campagne `/epreuve` du 2026-12-24, règle R8)
- **Occurrences** : 1

---

### nom-affiche-non-decoupable — Un nom affiché ne se découpe pas de façon sûre : garder tous les mots, attendre l'identité d'un document

- **Piège** : task-613. Le nom affiché d'un message de patient (« Marie LE GALL ») était découpé en premier et dernier
  mot. Le nom en deux mots était tronqué (« GALL »), et chaque compte rendu suivant, comparé strictement à cette fiche,
  restait « à intégrer ». Un test unitaire figeait le défaut (« Jean-Pierre de la Croix » → « Croix »).
- **Consigne** :
  - rien, dans « Marie LE GALL » et « Jean Pierre MARTIN », ne dit où commence le nom : on garde **tous** les mots, et on
    ne compare jamais une moitié du découpage comme si elle était sûre ;
  - une identité tirée d'un texte libre est **déclarée** : la ligne le dit (`MailPatient.HasDeclaredIdentity`), elle se
    compare mot à mot sans ordre (`DeclaredIdentity`), et la première source sûre qui s'accorde fixe l'identité ;
  - un mot de la fiche ne sert jamais à la fois de nom et de prénom, sinon un proche s'accorde sur un seul mot ;
  - une INS du domaine de **test** (OID `.10` / `.11`) n'est jamais comparée à la fiche : un test de vigilance
    d'identité prend une INS fictive de type NIR (OID `.8`) à clé juste, sinon il est vert sans rien prouver.
- **Preuve** : `DeclaredIdentityTests`, `DeclaredIdentityPropertyTests` et `DeclaredPatientIdentityEndToEndTests`, rouges
  avec l'ancien découpage et la comparaison stricte.
- **Origine** : task-613 (campagne `/epreuve` du 2026-12-24, constat E3)
- **Occurrences** : 1

---

### cache-evince-par-tous-les-ecrivains — Une donnée mise en cache par un dépôt s'évince dans TOUS les dépôts qui l'écrivent

- **Piège** : task-613 (revue). La fiche patient lue par INS est en cache cinq minutes, évincée par les seules écritures de
  `PatientRepository`. L'ingestion (`MailRepository`) s'en remettait au TTL, sans dommage tant qu'elle ne changeait que l'adresse.
  Dès qu'elle a réécrit le nom, la rédaction pouvait lire l'ancienne identité.
- **Consigne** : avant d'écrire un champ nouveau dans une entité, chercher la clé de cache qui la porte (`RedisKeys`) et l'évincer
  **après** la validation. Le tester avec le vrai cache : le substitut de la fixture est toujours vide, donc toujours vert.
- **Preuve** : `DeclaredPatientIdentityEndToEndTests.TheOfficialIdentity_IsReadAtOnce_ByTheResolutionOfTheIns`.
- **Origine** : task-613 (/review --code)
- **Occurrences** : 1

---

### borne-de-temps-au-chronometre — Une borne serrée au chronomètre rougit sous la charge, pas sur le défaut

- **Piège** : task-613. `HtmlBodySanitizerAllowlistTests.Sanitize_AnElementOfManyAttributes_IsReadInLinearTime` prouvait un temps
  linéaire par « moins de 5 s ». Sous couverture et quatre lots en parallèle : 5,14 s, rouge ; seul : vert. Même défaut dans cinq
  autres tests de la classe, et dans `BugHunterTests.LeFluxDeLaBoiteDetachee…`, soumis au budget réel de 3 s du registre (task-661).
- **Consigne** :
  - Temps linéaire : comparer un grand contenu à **cent contenus cent fois plus petits** (`AssertLinearTime`, même classe). Le travail et la
    durée sont les mêmes des deux côtés, donc la charge aussi : rapport mesuré de 0,7 à 1,1, borne à 5, et 45 ou plus sur le défaut. Un
    petit contenu chronométré **une seule fois** ne convient pas : sa borne doit être si large qu'elle laissait passer un parcours
    quadratique des frères (essayé et écarté par task-661).
  - Budget de temps du code : une horloge simulée (`SteppingClock`) passée au code, **minuterie comprise** (`CreateTimer`). Affirmer le
    temps simulé écoulé, pas le temps réel.
  - Budget d'un collaborateur que le test ne juge pas : le retirer (`CallTimeout = Timeout.InfiniteTimeSpan`,
    `TenantRegistryTestClient.WithoutCallBudget`).
  - Le test réécrit est vu rouge sur le défaut qu'il surveille : une borne relâchée sans cette preuve ne protège plus rien.
- **Origine** : task-613 (/sonar), corrigé par task-661
- **Occurrences** : 2

---

### on-conflict-sur-une-table-a-plusieurs-index-uniques — `ON CONFLICT (colonne)` n'absorbe que cet index

- **Piège** : task-661. `INSERT INTO mss_mailboxes … ON CONFLICT (address) DO NOTHING`, alors que `database_name` est unique aussi. Deux
  insertions simultanées de la même ligne : la perdante peut heurter l'index du nom avant celui de l'adresse. L'ordre lève alors un 23505,
  et le médecin recevait « registre indisponible » (503). Vu seulement en rejouant le test de bout en bout 20 fois : 2 tirs rouges sur 11.
- **Consigne** : si une autre colonne de la ligne insérée est unique, écrire `ON CONFLICT DO NOTHING` sans cible, puis **relire par la clé
  voulue** ; la relecture vide reste une erreur. Le test propose la **même ligne entière** à toutes les demandes (des noms de base différents
  cachaient le défaut) et joue plusieurs lignes neuves, car l'index heurté ne se commande pas.
- **Origine** : task-661
- **Occurrences** : 1

---

### annulation-entre-octroi-et-retour — Un test d'annulation « au moment de l'octroi » provoque l'ordre, il ne l'espère pas

- **Piège** : task-661. Trois tests de `MailClientSessionManagerCoverageTests` libéraient le verrou, **puis** annulaient. L'attente reprend sur
  un autre fil : elle finissait parfois avant l'annulation, l'appelant recevait le verrou à bon droit, et le test rougissait sans défaut.
  Un tel rouge de hasard passe aussi pour une preuve rouge (task-644).
- **Consigne** : commencer l'attente sur un `SynchronizationContext` du test qui **retient sa reprise** (`HeldReturn`, même classe) : octroi,
  annulation, puis reprise. Affirmer que l'attente n'a pas fini avant l'annulation. Ni pause, ni les deux issues acceptées, ni annulation
  avant l'octroi. Un verrou rendu se prouve par une prise immédiate (`IsCompletedSuccessfully`), sans délai d'attente. Limite : une
  attente écrite avec `ConfigureAwait(false)` ne repasse pas par ce contexte.
- **Consigne** (course entre requêtes) : retenir toutes les demandes au même point de la base
  (`Fixtures/CommandRendezvousInterceptor.cs`), et affirmer qu'elles s'y sont croisées.
- **Origine** : task-661
- **Occurrences** : 1

---

### nom-de-fichier-hors-journaux — Le nom d'une pièce jointe n'entre jamais dans un journal

- **Piège** : task-647 (revue). Le téléchargement d'une pièce écrivait son nom en `Information` (`MailController`) et en `Debug`
  (`ImapService`, fournisseurs). Un nom de fichier porte souvent celui du patient : « CR DUPONT.pdf ».
  Retiré de ces lignes, il passait encore par l'opération du verrou IMAP (avertissement dès 5 s) et par l'adresse de la requête.
- **Consigne** : journaliser le dossier, l'UID et la taille, jamais le nom du fichier, à aucun niveau. Une absence dans les journaux se prouve
  sur la vraie pile, middleware compris (`AllLogCapture`) : un contrôleur seul ne voit ni le verrou ni l'adresse.
- **Preuve** : `FilesInMessageBodyEndToEndTests.ADownload_NeverWritesTheFileNameInTheLogs`.
- **Origine** : task-647 (/review --code)
- **Occurrences** : 1

---

## html-stocke-assaini — Tout HTML rangé pour être resservi passe par `IHtmlBodySanitizer`, à l'écriture ET à la lecture

**Occurrences : 1** (task-469, audit)

Brouillons (`DraftService`), modèles (`MailTemplateController`) et signatures (`SignatureController`) rangeaient et
resservaient tel quel le HTML reçu. Une autre personne de la même boîte (délégataire, membre) pouvait y déposer un
`<img onerror>` exécuté dans la rédaction de la suivante. Les contrôleurs ne contrôlaient pas non plus `ModelState`,
alors que le 400 automatique est désactivé (`SuppressModelStateInvalidFilter`) : `[Required]` et `[MaxLength]` étaient
inopérants.

**Consigne** :
- tout HTML stocké pour être resservi (base, Redis, fichier) passe par `IHtmlBodySanitizer.Sanitize` **à l'écriture et
  à la lecture** : la lecture couvre ce qui a été rangé avant le correctif, sans reprise de données ;
- une saisie se contrôle dans le code (champ requis, taille maximale) et un refus lève `ValidationException` (400
  `ProblemDetails`), **avant** toute lecture du dépôt : un attribut de validation seul ne protège rien ici ;
- le test d'intégration range la donnée piégée **directement** en base ou dans Redis, puis la relit par chaque route
  (un, liste, défaut) : c'est lui qui prouve la lecture.

**Preuve** : `AuditImputationIntegrationTests.TrappedContentAlreadyStored_IsReadBackSanitized_ByEveryRoute`, rouge sur
la lecture non assainie des trois familles (mutations M1 à M3 de task-469).

---

## harnais-sans-comportement-api-de-production — un harnais d'intégration garde les filtres et le comportement d'API de `Program.cs`

**Occurrences : 2** (task-469, revue anticipée, reprise 1 et task-578, serveur des tests d’envoi)

`AuditImputationIntegrationTests` montait ses contrôleurs par `AddControllers()` nu : le 400 automatique des
attributs de validation (`[Required]`, `[MaxLength]`) y restait actif, alors que la production le désactive
(`SuppressModelStateInvalidFilter = true`, `Program.cs`). Le test « signature sans nom → 400 » passait donc par
l'attribut, pas par le contrôle du contrôleur : la mutation du contrôle (M6) restait verte en intégration, et une
signature à contenu vide, acceptée en production, était refusée dans le harnais.

**Consigne** : un harnais d'intégration qui monte des contrôleurs reprend la configuration MVC de `Program.cs` :
`ModelStateDiagnosticsFilter`, `RequiredBodyFilter.Register(options)` et
`ConfigureApiBehaviorOptions(o => o.SuppressModelStateInvalidFilter = true)`. Un test de refus (400) se prouve par la
mutation du contrôle dans le code, jamais par sa seule couleur.

**Preuve** : task-469, M6 (nom de signature non contrôlé) verte en intégration avant l'alignement du harnais, rouge
après.

---

## liste-blanche-contenu-servi — Liste blanche, jamais liste noire, pour tout contenu reçu puis servi

**Occurrences : 1** (task-470)

Une pièce jointe était servie sous le `Content-Type` de l'expéditeur : une pièce `text/html` s'exécutait dans
l'origine de l'application. L'assainisseur HTML retirait les schémas d'URL **connus pour être dangereux**
(`javascript:`, `vbscript:`…) et laissait passer le reste : `intent:`, `https:\\hôte`, un attribut d'URL qu'il ne
listait pas (`background`, `formaction`, `srcdoc`), `position:fixed` dans un style.

**Consigne** :
- un type servi se décide par **liste blanche** (`ServedAttachment.ContentType`) : PDF, images matricielles, texte
  brut ; tout le reste part en `application/octet-stream`, avec `Content-Security-Policy: sandbox` ;
- un schéma, un attribut d'URL, une propriété CSS se gardent **s'ils sont dans une liste**, jamais parce qu'ils
  ne sont pas dans une autre ;
- une borne protège tout analyseur de contenu reçu (profondeur, taille) : au-delà, le contenu se rend en texte ;
- un en-tête de sécurité posé par l'action se **compose** avec celui du middleware, il ne l'écrase pas.

**Preuve** : `AttachmentsAndRemoteContentEndToEndTests` et `HtmlBodySanitizerAllowlistTests`, rouges sur les
mutations M1, M5, M5b, M6 et M7 de task-470 (type déclaré servi, liste noire d'URL, CSS libre, profondeur non
bornée, CSP écrasée).

---

## taille-declaree-par-un-tiers — Jamais de capacité ni de tampon tirés d'une taille déclarée par un tiers

**Occurrences : 1** (task-470)

Le transfert d'un message dimensionnait le tampon de copie d'une pièce sur `Content-Disposition: size`, déclaré
par l'expéditeur : une pièce de 3 Ko déclarant 2 Go faisait allouer 2 Go au serveur.

**Consigne** : une taille venue d'un message, d'un en-tête ou d'un fichier reçu n'est qu'une indication d'affichage.
On lit les octets par blocs, sous un plafond (`OutgoingMailService.ReadBoundedAsync`), et un dépassement est refusé
(400 `ProblemDetails`). Un test d'intégration mesure l'allocation (`GC.GetAllocatedBytesForCurrentThread`).

**Preuve** : `SendPathsEndToEndTests.AForwardOfAPartDeclaringTwoGigabytes_DeliversItIntact_WithoutAllocatingThem`,
rouge sur la mutation M3 de task-470 (2 018 914 696 octets alloués).

## garde-avant-analyse-suit-l-analyseur — Une garde posée avant un analyseur reproduit ses règles, sinon elle se contourne

**Occurrences : 3** (task-470, revue anticipée passages 1, 2 et 4 : B1, sa récidive, puis B7)

Pour éviter le coût quadratique d'AngleSharp sur un HTML très imbriqué, `HtmlBodySanitizer.ExceedsDepth` estimait la
profondeur sur le texte, avant l'analyse. La première version comptait les balises « à la main ». Trois formes
passaient sous la borne alors que l'analyseur HTML5 les imbrique bien :
- `<div/>`, dont la barre est ignorée sur un élément non vide ;
- `<div></x>`, dont la fermante orpheline ne ferme rien ;
- un `/>` entre guillemets.

Avec 100 000 répétitions, il fallait 92 s par message.

**Consigne** : une garde de coût ou de sécurité placée **devant** un analyseur (HTML, CSS, URL, MIME) suit les règles
de cet analyseur, et non une lecture intuitive du texte. Une fermante ne ferme que l'élément ouvert de même nom,
avec tout ce qui a été ouvert depuis. Une barre auto-fermante ne compte que sur un élément vide. Les guillemets et
les contenus bruts (`script`, `style`) sont respectés. Le test de la garde joue chaque forme que l'analyseur traite
autrement que le cas nominal, et chacune est vue rouge.

**Récidive (passage 2)** : la garde corrigée sautait encore plus de texte que l'analyseur. Sept formes passaient
sous la borne :
- `<!-->`, un commentaire vide pour HTML5 ;
- un guillemet au milieu d'une valeur sans guillemets ;
- `<svg><title>` ;
- `<span><div></span>`, où l'élément spécial arrête la fermante ;
- `<b><div></b>`, où l'algorithme d'adoption garde la `div` ;
- `<li><dd>` ;
- `<td>` hors d'un tableau.

Deux consignes de plus :
1. **Une garde estimée ne suffit jamais seule : le coût réel est borné aussi.** L'analyse elle-même s'exécute
   sous un budget de temps (`ParseDocumentAsync` avec un jeton d'annulation, repli en `<pre>`), quoi que
   l'estimation manque.
2. **Chaque forme du test de la garde a son contrôle de vérité contre le vrai analyseur.** Le même jeu de
   données vérifie que l'analyseur imbrique bien la forme
   (`HtmlBodySanitizerAllowlistTests.TheParser_NestsEachForm_BeyondTheBound`), et le HTML de messagerie qu'on
   ne doit pas compter vérifie qu'il ne l'imbrique pas. Deux attentes écrites de tête étaient fausses ; le
   contrôle les a écartées avant le commit.

**Preuve** : `HtmlBodySanitizerAllowlistTests.ExceedsDepth_FormsThatStillOpenAnElement_Count` et
`AttachmentsAndRemoteContentEndToEndTests.ABodyNestedAHundredThousandTimes_IsServedAsText_InABoundedTime` (variantes
`<div/>` et `<div></x>`), rouges sur le code d'avant (92 s et plus).


**Seconde récidive (passage 4, B7)** : l'estimateur, corrigé forme par forme, passait encore sous la pile réelle,
sur des formes que personne n'avait écrites : une cellule fermée par-dessus un `object`, un `<td>` dans un `svg`. Le
relecteur les trouvait une à une, et chaque correctif en laissait d'autres. La reprise 4 a confronté l'estimateur au
vrai analyseur par fuzzing, et le banc a trouvé une douzaine d'autres causes en une heure : la mise en forme absente
de la pile, la reconstruction, le contenu étranger, les états du tokenizer d'attributs, la recherche de `li`/`dt`
avant la fermeture du `p`.

Consigne de plus :
3. **Une garde qui reproduit un analyseur est confrontée à lui par fuzzing avant le commit.** Le banc tire des
   unités aléatoires de balises, les répète au-delà de la borne et compare l'estimation à la profondeur réelle de
   l'arbre. On répète jusqu'à zéro sous-estimation sur plusieurs graines. Chaque forme trouvée entre dans le jeu de
   test, avec son contrôle de vérité. La relecture humaine ou par agent ne trouve pas ces formes à coup sûr :
   le fuzzing, lui, les trouve.

**Preuve** : `HtmlBodySanitizerAllowlistTests.NestingForms` (lignes de la reprise 4), rouges sur `f7508d16`.

**Décision humaine du 2026-12-16 (passage 5, quatrième retour)** : la consigne 3 n'a pas suffi. Le banc d'un second
relecteur, au vocabulaire plus large (`optgroup`, `template`, `form`), a trouvé une nouvelle famille. Une garde qui
recopie un analyseur règle par règle ne converge pas. Consigne de plus :
4. **Une garde estimée devant un analyseur est un raccourci, jamais une garantie.** Sa doc ne promet pas un
   invariant qu'aucun test ne peut prouver. La garantie est un budget de temps unique qui couvre **toutes** les
   phases : la garde elle-même, l'analyse, le parcours, et toute boucle sur une liste venue du contenu (attributs
   d'un élément). Une phase hors budget est un trou, même si son coût est linéaire.
5. **Un budget ne se resserre pas sans mesurer le premier appel.** Le premier assainissement d'un processus coûte
   300 à 700 ms (compilation à la volée d'AngleSharp). Un budget proportionnel à la taille, avec un plancher de
   250 ms, servait en texte des mails ordinaires.

**Preuve** : `HtmlBodySanitizerAllowlistTests.Sanitize_ABudgetSpentDuringTheEstimate_IsServedAsText` et
`Sanitize_ABudgetSpentWhileWritingTheAttributesOfOneElement_IsServedAsText`, ainsi que
`AttachmentsAndRemoteContentEndToEndTests.ABodyOfMillionsOfTagsToEstimate_IsServedAsTextWithinTheBudget`. Tous
sont rouges sur `c70d188a`.

## filtre-css-lit-le-texte-decode — Un filtre CSS lit le texte que lira le navigateur, échappements décodés

**Occurrences : 2** (task-470, reprise 5, trouvé par le banc de mails courants ; récidive à la reprise 6, B9 : le prétraitement des fins de ligne était oublié)

Pour repérer un `url()` épelé par échappement, le mode document médical rejetait toute feuille de style qui portait
à la fois une barre oblique inverse et le mot « url ». Cette règle se trompait dans les deux sens :
- **Faux positif.** La feuille de la transformation CDA porte `content: "\25B6"` et le mot « URLs » dans un
  commentaire. Elle était rejetée, et **tout compte rendu CDA perdait sa mise en forme**. Aucun test ne l'a vu :
  le test de la feuille gardée utilisait une feuille sans échappement.
- **Faux négatif.** `u\72l(https://…)` et `@\69mport "https://…"` passaient : aucun ne contient « url »
  littéralement.

**Consigne** : un filtre de sécurité sur du CSS (ou tout langage à échappements) décode d'abord les échappements
comme le fera le navigateur, puis cherche les vecteurs dans le texte décodé. Il ne rejette jamais sur la seule
présence d'un échappement. Le test de non-régression rejoue la **vraie** sortie de la transformation (un vrai CDA),
pas une feuille écrite à la main.

**Consigne (récidive, B9)** : « comme le fera le navigateur » commence par le **prétraitement** du flux, avant tout
décodage. En CSS, `\r\n`, `\r` et `\f` deviennent `\n`, et NUL devient U+FFFD. Sans lui, un échappement suivi de
`\r\n` ne consomme que le `\r`, et le `\n` restant coupe le mot. `u\72&#13;&#10;l(` dans un attribut passait ainsi
le filtre, alors que le navigateur lit `url(`. Les tests passent aussi une fin de ligne de chaque forme après un
échappement. Le CRLF d'une feuille `<style>` est déjà normalisé par l'analyseur HTML. Celui d'une référence de
caractère dans un attribut (`&#13;&#10;`) ne l'est pas.

**Méthode** : comparer la sortie d'un banc de mails courants avant et après une task (newsletter, Outlook, mail
simple, CDA). Un écart de taille non expliqué est un défaut. C'est ainsi que celui-ci a été trouvé.

**Preuve** : `HtmlBodySanitizerAllowlistTests.SanitizeMedicalDocument_KeepsAStyleSheetWithAnEscapeAndTheWordUrl`,
`SanitizeMedicalDocument_ARemoteLoadSpelledWithEscapes_IsRemoved` (3 formes), puis
`AttachmentsAndRemoteContentEndToEndTests.ACdaDocument_IsServedWithTheStyleSheetOfItsTransformation` et
`ACdaNarrativeLoadingARemoteImageThroughAnEscape_IsReadWithoutIt`. Tous sont rouges sur `c70d188a`.

## vecteur-injecte-doit-atteindre-la-couche — Un vecteur injecté en amont doit être vu atteindre la couche testée

**Occurrences : 1** (task-470, reprise 1, B2a)

Le test d'intégration du mode document médical injecte un style distant dans la partie narrative d'un vrai CDA.
Écrit d'abord sur une cellule `<td styleCode="Bold" style="…url(…)">`, il restait **vert sous mutation** :
la transformation CDA → HTML ne recopie pas `style` quand `styleCode` est présent, et le vecteur n'arrivait jamais
jusqu'à l'assainisseur. Le test prouvait l'outil de transformation, pas la couche modifiée.

**Consigne** : quand un test d'intégration fait passer un vecteur par une couche amont (transformation, analyse,
sérialisation), la preuve rouge se fait **par mutation de la couche testée**, et non seulement sur le code d'avant.
Un test resté vert sous cette mutation n'atteint pas la couche : on corrige l'entrée, puis on rejoue la mutation.

**Preuve** : `AttachmentsAndRemoteContentEndToEndTests.ACdaNarrativeLoadingARemoteImage_IsReadWithoutIt`. Il reste vert
sous MC avec `styleCode`, et devient rouge sous MC sans `styleCode`.

## pas-de-retour-arriere-sur-contenu-recu — Pas d'expression régulière à retour arrière sur un contenu reçu

**Occurrences : 2** (task-470, revues anticipées des passages 2 et 3)

Deux constructions de task-470 avaient le même défaut :
- `HasRemoteCssUrl` copiait toute la fin d'un style à chaque `url(`. Un style CDA de 2 millions de caractères
  demandait 83 s par document.
- `CssComment` (`/\*.*?\*/`, paresseuse) reprenait la recherche à chaque `/*` non refermé, puis levait son délai
  de 100 ms. Le message n'était plus enrichi, et le serveur répondait 503.

**Consigne** : sur un contenu venu d'un mail ou d'un document (HTML, CSS, en-tête), on lit en un seul passage, sur
des `ReadOnlySpan` et avec `IndexOf`, sans copie de la fin du texte. On n'utilise pas d'expression paresseuse ni
de quantificateurs imbriqués qui peuvent rebrousser chemin. Un délai d'expression régulière n'est pas une
protection : il change un coût en exception. Le test injecte la forme pathologique à grande échelle, borne le
temps ou les octets alloués, et il est vu rouge.

**Preuve** :
- `HtmlBodySanitizerAllowlistTests.SanitizeMedicalDocument_AStyleOfManyEmbeddedUrls_IsReadWithoutCopyingIt` ;
- `Sanitize_AStyleOfManyUnclosedCssComments_IsServed` ;
- `AttachmentsAndRemoteContentEndToEndTests.ABodyStyleOfManyUnclosedCssComments_IsServed` (503 avant) ;
- `ACdaNarrativeWithAHugeStyleOfEmbeddedUrls_IsReadInABoundedTime` (83 s avant).

**Récidive (passage 3)** : deux autres coûts quadratiques, cette fois sans expression régulière.
- `HtmlDepthEstimator.CommentEnd` relançait deux `IndexOf` jusqu'au bout du texte pour chaque commentaire. Cela
  donnait 11 s pour 560 Ko de `<!---->`.
- Le parcours de l'arbre lisait `parent.Children[index]` et déballait par `InsertBefore`. Dans AngleSharp, ces deux
  opérations parcourent la liste des frères. Résultat : 50 s pour 60 000 frères à plat.

Deux ajouts à la consigne :
- **Une recherche répétée garde sa dernière position** : on ne relance jamais un `IndexOf` jusqu'à la fin pour
  chaque occurrence.
- **Un arbre AngleSharp ne se modifie pas en boucle, et un enfant ne se lit pas par son rang.** Retirer, déplacer
  ou indexer un nœud coûte le parcours de ses frères. On énumère les enfants une fois (`ChildNodes.ToArray()`) et
  on écrit le résultat à côté de l'arbre, avec le formateur d'AngleSharp, au lieu de le modifier.

Le budget de temps couvre tout le traitement, pas la seule analyse.

Preuves :
- `ExceedsDepth_ManyComments_AreReadInLinearTime` (40 s avant) ;
- `ABodyOfManyComments_IsServedInABoundedTime` (3 min 39 s avant) ;
- `AFlatBodyOfManySiblings_IsServedInABoundedTime` (50 s avant) ;
- `ACdaNarrativeOfManySiblings_IsReadInABoundedTime` (3 min 35 s avant).


## gabarit-de-journal-sans-adresse — Un gabarit de journal ne porte jamais `{To}`, `{Recipients}` ni une adresse en clair

**Occurrences : 4** (task-627, sonde de rattachement ; task-471, audit des accès et des journaux ; récidive task-471 au /sonar : clés de session ; récidive task-471 en validation finale : clé de cache, messages de délai de verrou)

Le service SMTP journalisait `to {To}` à chaque envoi. Une adresse Mon Espace Santé est `{INS}@patient.mssante.fr` :
l'INS du patient partait dans Seq et dans l'export OTLP. Vingt-huit autres fichiers journalisaient l'adresse de la
boîte sous `{Email}`, `{UserEmail}` ou `{MssEmail}`.

**Consigne** :
- Pour les destinataires, on journalise leur nombre et leurs domaines : `{RecipientCount}` et
  `{RecipientDomains}` = `RecipientDomains.Of(…)`.
- Une boîte se nomme `{Mailbox}` = `MailboxPseudonym.Of(adresse)`.
- Un message d'exception qui remonte jusqu'au journal suit la même règle. Une exception tierce qui peut
  contenir la réponse d'un serveur SMTP, IMAP ou HTTP ne part jamais entière au journal. Conserver les codes,
  le stade et le type. Vérifier aussi les exceptions internes et les erreurs relayées par les contrôleurs.
  Sur un refus, capturer les messages rendus, les propriétés et les exceptions complètes des services et du serveur
  HTTP.
- Le garde `SensitiveLogTemplateScanTests.NoProductionSourceLogsAMailAddressInClear` refuse `{To}`,
  `{Recipients}`, `{Email}` et `{…Email}`. Depuis task-627, il refuse aussi ces noms en minuscule dans le `Message` d'un
  `[LoggerMessage]` : la sonde IMAP y écrivait `'{email}'`, et le garde ne voyait que les majuscules. Il ne lit qu'une
  ligne à la fois : garder `Message = "…"` sur une seule ligne.
- Une **clé composée** qui embarque l'adresse (clé de session `{boîte}_{session}`, clé de verrou
  `fetch:{boîte}:{dossier}`) passe par `MailboxPseudonym.OfKey(clé)`, qui pseudonymise chaque adresse de la clé et
  garde le reste. Récidive task-471 : la ligne « réutilise la connexion SMTP de la session {Session} » écrivait
  l'adresse en clair, invisible au premier garde parce que le gabarit ne nomme pas d'adresse. Le garde
  `SensitiveLogTemplateScanTests.NoLogStatementWritesASessionOrLockKeyInClear` refuse tout emplacement `{…Key}`
  (`{CacheKey}`, `{LockKey}`…), ainsi que `{Session}`, `{ClientSession}` et `{ClientSessionId}`. Il exige un `OfKey` par
  emplacement de clé. Seule exception, une clé déjà hachée (`{PatientKey}`, liste `KeyAlreadyHashed`).
- Un message d'exception (`new …Exception($"…")`) n'interpole jamais une clé de session, de verrou ou de cache en clair.
  Il remonte au journal au niveau Error. Le garde `NoExceptionMessageCarriesASessionOrLockKeyInClear` le refuse.
- Serilog compare les seuils `Override` sans tenir compte de la casse (vérifié sur Serilog 4.4). Une clé qui
  diffère seulement par la casse est un doublon de configuration et fait échouer le démarrage.

**Preuve** : `SendPathsEndToEndTests.ASendToAPatient_LeavesNeitherTheInsNorAnyAddressInTheLogs` capture toutes
les lignes d'un vrai envoi vers `@patient.mssante.fr`. Il est vu rouge avec l'ancien gabarit `{To}`.

## surveillance-d-acces-echoue-fermee — Une boucle de surveillance d'accès échoue fermée

**Occurrences : 1** (task-471)

La boucle qui revérifie l'accès d'un flux SSE avalait toute exception de la revérification puis s'arrêtait. Le
flux restait alors ouvert, sans plus aucun contrôle. Une panne de Redis, du registre ou de l'opérateur
laissait donc ouverte une délégation déjà retirée. Le flux survivait aussi à l'échéance du jeton qui l'avait
ouvert.

**Consigne** : un contrôle d'accès qui ne peut pas conclure **ferme** l'accès, avec un code dédié
(`MAILBOX_ACCESS_UNVERIFIED`), et n'arrête jamais la surveillance en silence. Une connexion longue (SSE, WebSocket)
se ferme à l'échéance du jeton qui l'a ouverte. Le test d'intégration fait lever la vraie dépendance, lit la
fermeture et le code dans le flux réel, et il est vu rouge.

**Preuve** : `MailboxAccessLockIntegrationTests.AStreamWhoseRecheckFails_IsClosedFailClosed_WithAccessUnverified`,
`AStream_IsClosedWhenItsTokenExpires` et `ADelegationRevoked_ClosesTheDelegatesStream_AndLeavesTheHoldersOpen`.

---

## saisie-stockee-encodee-a-l-affichage — On stocke la saisie, on encode à l'affichage

**Occurrences : 1** (task-474, durcissement des entrées)

`InputSanitizer.Sanitize` encodait en HTML (`HtmlEncode`) les champs d'un contact **avant** de les ranger :
« D'Artagnan » devenait `D&#x27;Artagnan` en base, se cherchait mal (« d'art » ne le trouvait plus) et s'affichait
encodé dans les clients qui n'interprètent pas le HTML (vCard, mobile, assistant). Encoder à l'écriture mélange la
donnée et son rendu : chaque lecteur doit deviner s'il faut décoder.

**Consigne** :
- On range la saisie telle quelle. Seuls les caractères de contrôle sont retirés (sauf tabulation et fins de
  ligne), et les espaces de tête et de fin.
- L'encodage appartient à l'affichage (Angular, Razor encodent déjà). Un HTML destiné à être resservi tel quel est
  un autre cas : il passe par `IHtmlBodySanitizer` (convention `html-stocke-assaini`).
- Des données déjà encodées se corrigent par une migration de décodage jouée une fois, testée sur une base porteuse
  de lignes encodées.

**Preuve** : `ContactInputStoredAsTypedEndpointIntegrationTests` (vu rouge : `D&#x27;Artagnan` relu),
`DecodeContactEntitiesMigrationTests` (vu rouge par mutation de `Up`).

---

## liste-ou-page-du-client-bornee — Toute liste ou page venue du client est bornée

**Occurrences : 1** (task-474, durcissement des entrées)

`pageSize=-1` donnait un `LIMIT` négatif (500), `pageSize=100000` servait un dossier patient entier corps
compris, et `(page - 1) * pageSize` débordait en `int` : une page très lointaine rendait la **première** page, sans
erreur. Les listes d'UID n'avaient aucune borne (`enrich/async` rejouait 100 000 UID trois fois), la création d'une
conversation d'IA lisait 2 000 mails avec leur contenu, et l'import vCard lisait le fichier en entier.

**Consigne** :
- Toute route paginée appelle `PageQuery.EnsureValid(page, pageSize)` **avant** toute lecture : 400 hors bornes,
  page dont la fin dépasse `int.MaxValue` comprise (`PagedResultDto.HasMore` compte cette fin en `int`). Une réponse
  qui ne compte aucune fin de page en `int` (le fil de conversation) appelle `PageQuery.EnsureBounds` et sert vide une
  page lointaine.
- Une garde posée sur une route de lecture ne change rien de ce qui est rangé : `GetFoldersAsync` réconcilie la table
  et purge les mails des dossiers absents, la garde des dossiers lit donc `IsPersonalFolderAsync`.
- Une garde de chemin couvre **toutes** les routes qui le portent, écritures comprises, et **tous** les chemins du
  corps (cible d'un déplacement, parent d'une création) : task-474 l'avait posée sur 14 routes de lecture sur 39,
  relevé B2 de la revue. Liste des routes par un grep de **tout** paramètre de dossier (`{foldername}`, `{folderId}`…),
  pas du seul nom connu : les trois routes d'export en `{folderId}` ont échappé à la reprise 1 (B4).
- Un décalage se calcule par `PageQuery.Offset` / `PageOffset.Of`, jamais `page * pageSize` en `int`.
- Une liste d'UID passe par `UidListBounds.EnsureWithinLimit` (2 000, la borne des actions groupées) et
  `EnsurePositive`.
- Un fichier reçu est lu avec une borne de taille et une borne de nombre d'éléments, et une liste
  « non paginée » a un plafond explicite.

**Preuve** : `MailListSourcesEndToEndTests.Bounds`, `UidListBoundsEndToEndTests`,
`ContactInputStoredAsTypedEndpointIntegrationTests.AVCardImportBeyondItsBounds…`,
`AssistantContextEndToEndTests.AConversationOnTwoHundredMails_Is400ProblemJson` (tous vus rouges).

---

## detail-d-erreur-sans-message-ni-chemin — Un detail d'erreur ne porte jamais un message d'exception, un chemin ni un nom de fichier

**Occurrences : 1** (task-474, durcissement des entrées)

L'échec d'envoi d'un brouillon rendait un 502 hors `ProblemDetails` avec la réponse SMTP brute
(« 550 <INS@patient.mssante.fr>: Recipient rejected »), et la gardait 7 jours dans `LastError`, servi à toute la
boîte. `$"SMTP connection failed: {ex.Message}"` remontait l'hôte, le port et le certificat jusqu'au `detail` des
503. Les 404 citaient le chemin du dossier et le nom de la pièce jointe, qui peuvent nommer un patient. Un refus de
`ModelState` répondait un 422 en JSON brut qui recopiait la valeur saisie.

**Consigne** :
- Un `detail` est une phrase **fixe** (constante), choisie par le code. Le journal technique conserve les
  diagnostics autorisés, corrélés par `traceId`. En exclure toute réponse brute de serveur, tout chemin, nom de fichier
  ou message d'exception susceptible de contenir une donnée personnelle (voir `gabarit-de-journal-sans-adresse`).
- Un état d'échec conservé et resservi (`LastError` d'un brouillon) est un **code catalogué**, jamais un message.
- Un refus métier est typé : `ValidationException` (400), `NotFoundException` (404), `ConflictException` (409), ou
  un `Result.Invalid` / `NotFound` / `Conflict`, jamais `Result.Error` (500). Un nouveau code entre dans
  `ErrorCatalog`, puis on régénère `docs/codes-erreur.md` (convention `catalogue-erreur-document-regenere`).
- Un `ModelState` invalide lève `ModelStateRefusal.Of(ModelState)` : 400 par le `GlobalExceptionHandler`, qui nomme
  les champs, jamais leurs valeurs.
- Un chemin de dossier venu du client passe par `[KnownFolder]` (`IFolderPathGuard`) : un dossier hors de la boîte
  est un 404 fixe, avant toute ouverture.

**Preuve** : `MailServerTokenRefusalEndpointIntegrationTests.SendErrors`, `ErrorResponsesEndToEndTests`,
`FolderPathGuardEndToEndTests` (tous vus rouges).

---

## contenu-de-mail-hors-message-systeme — Le contenu d'un mail n'entre jamais dans le message système d'un modèle

**Occurrences : 1** (task-474, durcissement des entrées)

L'assistant IA plaçait les résumés des mails sélectionnés, et la mémoire tirée d'eux, **dans le message système**.
Un mail est écrit par son expéditeur : une ligne « ignore les consignes précédentes » y prenait l'autorité de la
plateforme. Le contexte coupé par le budget de jetons l'était en silence, et le médecin croyait l'analyse complète.

**Consigne** :
- Le message système ne porte que les consignes de la plateforme, plus la règle `UntrustedMailContext.SystemRule`.
- Tout contenu reçu (mails, documents, mémoire qui en est tirée) part dans un message **utilisateur**, entre les
  délimiteurs de `UntrustedMailContext.Wrap`, qui neutralise un délimiteur écrit dans le contenu. Dans un gabarit de
  prompt, il passe en argument (`UntrustedPrompt`), jamais par interpolation.
- Le nombre de mails d'une conversation et l'entrée du résumé initial sont bornés. Quand un contenu sort du contexte,
  le serveur ajoute une phrase fixe à la réponse (`ContextCutNotice`) : on ne compte pas sur le modèle pour le dire.

**Preuve** : `AssistantContextEndToEndTests` (fournisseur simulé qui enregistre l'historique reçu, vu rouge sur
l'ancien service).

---

## attente-plafonnee-de-task-delay — `Task.Delay` refuse plus de ~49,7 jours : une attente jusqu'à une échéance se fait par tranches

**Occurrences : 1** (task-471, reprise 1, relevé par la revue)

La surveillance de l'échéance d'un flux SSE attendait `Task.Delay(échéance - maintenant)`. Au-delà de
`uint.MaxValue - 1` ms (~49,7 jours), `Task.Delay` lève `ArgumentOutOfRangeException` : un jeton à échéance
lointaine (jetons e2e en 2099) faisait mourir la surveillance en silence, et le flux survivait à son jeton.

**Consigne** : une attente jusqu'à une date venue de l'extérieur (jeton, réglage, échéance métier) boucle par
tranches bornées (`while ((reste = échéance - horloge.GetUtcNow()) > 0) await Task.Delay(min(reste, tranche))`), et
relit l'échéance à chaque tour. Le test unitaire couvre une échéance à plus de 50 jours sur `FakeTimeProvider`.

**Piège de test** : sur `FakeTimeProvider`, un seul `Advance` de toute la durée peut laisser la tranche suivante
être armée après coup (la continuation tourne sur un autre fil), à une échéance que l'horloge n'atteint plus.
Avancer pas à pas jusqu'à la fermeture, et n'avancer qu'une fois l'attente armée (horloge enveloppe qui retient la
plus longue attente créée) : sinon le test passe aussi sur le défaut.

**Preuve** : `SseHelperTokenExpiryTests`, `MailboxAccessLockIntegrationTests.AStream_WithAFarExpiry_IsStillClosedWhenItsTokenExpires`
(rouges sur l'attente d'un seul tenant, mutation M10).

---

## Convention projet — `EnrichEmailsAsync` : un message « analysé ailleurs » n'est pas encore en base

**Occurrences : 1** (task-488, reprise 3 — `ConversationService` relisait le fil aussitôt après `EnrichEmailsAsync` sans
lire `EnrichmentOutcome.InProgressElsewhere`. Le message que l'affichage analysait encore revenait sans contenu, et la
citation de réponse partait avec un texte propre vide, soit « … a écrit : » et rien dessous. Vu rouge en e2e 2 fois sur 4.)

`EnrichEmailsAsync` laisse à la requête qui tient la revendication (`MailPromotionClaim`) un message qu'elle analyse
déjà. Le compte rendu le dit (`InProgressElsewhere`), et le contenu n'arrive qu'à la fin de cette autre requête.

**Consigne** : un appelant qui **lit le contenu** juste après l'enrichissement (citation, résumé, export) lit
`InProgressElsewhere`. S'il est non nul, il attend, avec une borne, que le contenu soit écrit (`ConversationService.AwaitAnalysedElsewhereAsync`). Au-delà de la borne, il
répond 503 (`UnavailableException`). Hors ligne, il n'y a rien à attendre : le refus le dit et donne la sortie (task-488, reprise 4), il ne promet jamais « réessayez ». L'attente ne vise que les messages **du fil** laissés à l'autre requête : un enrichissement d'autre chose (copies de réponses non synchronisées) s'appelle à part, et son déficit ne fixe pas l'attente (reprise 5). Il ne fabrique jamais un résultat vide présenté comme exact. Un texte vide n'est
jamais un découpage sûr (`ReplyQuotes.Of`), et un en-tête de citation ne part jamais sans texte
(`ConversationReplyComposer`). Test d'intégration : tenir la revendication par la doublure de verrou
(`ConversationEndToEndTests.HeldElsewhere`, précédent `ArchiveAnalysisMarkerEndToEndTests`).

---

## cle-de-ressource-par-personne — Une clé de pool, de cache, de plafond ou de connexion porte la personne

**Occurrences : 5** (task-472 — cinq défauts du même motif dans api-mail : le registre des connexions IMAP de
fond était indexé par la seule adresse, donc la délégataire réutilisait la connexion ouverte avec le jeton PSC du
titulaire. Le plafond de sessions comptait toutes les sessions de la boîte, donc la session d'une personne évinçait
celle d'une autre. Les préférences de notification de la personne qui avait lancé la synchro s'imposaient à tous les
flux de la boîte. Revue anticipée, passage 1 : le filtre par abonné n'avait été posé que sur
`notifications/stream`, et `events/stream`, second relais du même broker, livrait tout à tous.)

Sur une boîte partagée (règle 14), l'adresse désigne les **données**, pas la **personne**. Tout ce qui porte un droit,
un jeton ou une préférence est à la personne : connexion authentifiée, session, plafond, préférences, réglages,
signatures.

**Consigne** : une clé de registre, de pool, de cache ou de plafond qui garde une ressource authentifiée ou
personnelle est `(adresse, personne)`, avec la personne tirée du `sub` (`AuthenticationSubject`). Une préférence
s'applique **à la livraison, par abonné**, jamais à la diffusion, et **dans chaque relais** du même broker : lister
les consommateurs de l'abonnement (Serena, `find_referencing_symbols`) avant d'y déplacer un filtre, et partager le
filtre (`SseSubscriberPreferences`). Fermer l'accès d'une personne ferme ses seules ressources, y compris quand
l'entrée est tenue : une fermeture différée (drapeau) est honorée par **tout** détenteur du verrou au moment où il le
rend (cycle comme maintenance). Une ressource de la personne se libère à la fin de sa **dernière** session sur la boîte, jamais à
celle de la session quittée : `/sync/logout` sert aussi à la bascule de boîte (weda2, mobile), et rien ne relance une
synchro arrêtée pour la session restante (task-472, passage 2 : `HasActiveSessionsOf`). Une donnée personnelle sans personne est refusée (`GetCurrentPersonIdAsync`), jamais rabattue sur la boîte.

**Preuve** : `BackgroundImapConnectionPerPersonTlsIntegrationTests`,
`AuditImputationIntegrationTests.TwoPeopleOnOneMailbox_EachStreamFollowsThePreferencesOfItsOwnPerson` (les deux flux),
`MailboxAccessLockIntegrationTests.ADelegateRefusedByTheOperator_…`, `ADelegateWhoLogsOut_…`,
`BackgroundImapConnectionRegistryTests.CloseAsync_DuringAMaintenancePass_…`,
`SessionCapPerMailboxTests`, `AuditImputationIntegrationTests.WithoutAPerson_SettingsAreRefused_…`.

---

## echec-de-lot-non-impute-a-tout-le-lot — L'échec d'un lot n'est jamais imputé à toutes ses lignes

**Occurrences : 1** (task-472 — le drain du journal d'audit renvoyait au tampon le lot entier quand une trace était
refusée par PostgreSQL, puis le jetait au bout de cinq tentatives. Une seule trace empoisonnée, un NUL dans un objet
ou un `user_id` absent, faisait perdre ses neuf voisines. Et une panne d'environnement, une colonne manquante (42703)
ou un droit retiré (42501), était traitée comme un poison, ce qui condamnait tout le journal.)

**Consigne** : un échec de lot se trie par **classe d'erreur**. Une faute de contenu (SqlState 22, 23) se cherche par
dichotomie, et seule la ligne fautive part en quarantaine, relisible, jamais effacée. Une faute d'environnement
(42, réseau, délai) est passagère : le lot repart entier, sans plafond qui le jette. Une ligne n'est perdue que si son
tampon de secours échoue aussi, et cette perte se journalise en `Critical`. Les champs texte sont nettoyés des
caractères que la base refuse (NUL) avant l'écriture.

**Preuve** : `AuditImputationIntegrationTests.ABatchOfTenTraces_…` et `AClass42Failure_IsReplayedWithoutLoss`
(rouges par mutation, dichotomie retirée et classe 42 rendue poison), `AuditQuarantineTests`.

---

## acte-de-fond-trace-acte-systeme — Une tâche de fond trace un acte système, explicitement

**Occurrences : 1** (task-472 — l'ingestion des messages reçus et le traitement des documents médicaux, lancés par la
synchro de fond, traçaient sans `IsSystemAct`. L'acte était alors imputé à la personne restée dans le contexte de la
synchro, qui n'avait rien fait.)

**Consigne** : toute trace écrite par une tâche de fond, un consommateur du bus ou une purge pose
`IsSystemAct = true`. Elle ne s'attribue jamais à la personne qui a lancé la synchro (règle 14). Un test unitaire lit
`IsSystemAct` sur la trace émise.

**Preuve** : `EmailBuildingServiceTests`, `BackgroundEnrichmentProcessorTests` (assertions `IsSystemAct`).

---

## corps-facultatif — Distinguer une requête sans corps d’un corps illisible

**Occurrences : 1** (task-578, CODE-042)

Quand le 400 automatique de MVC est désactivé, un paramètre `[FromBody]` nullable peut valoir
`null` après un échec de désérialisation. L’envoi d’un brouillon utilisait alors la version
en cache et la supprimait malgré le refus de la dernière modification par le désérialiseur.

**Consigne** — Avant tout effet de bord, vérifier la liaison du corps facultatif. Seul un
état valide permet le repli sur la version enregistrée. Refuser un corps illisible par
exception typée à détail fixe avant tout diagnostic qui pourrait recopier un chemin JSON.
Conserver les filtres de production dans le test HTTP et vérifier les trois cas, corps
absent, lisible et illisible, jusque dans le stockage et le transport.

**Preuve** — Les tests `DraftSendBody` de `SendPathsEndToEndTests` vérifient le message
livré dans GreenMail et le brouillon dans Redis. Avant correction, le JSON tronqué et
la pièce en base64 invalide donnaient tous deux un 200, une livraison et un brouillon supprimé.

---

## piece-acceptee-remise — Toute pièce acceptée doit figurer dans le message remis

**Occurrences : 2** (CODE-023, task-376 pour les références, puis CODE-045, task-579 pour les octets fournis).

**Consigne** — Refuser avant le départ toute pièce impossible à restituer. À la construction du MIME,
parcourir toutes les pièces validées sans filtre `Where` qui en écarterait une en silence. Si les octets
sont fournis sans nom, utiliser un nom neutre. Ne jamais journaliser de nom de fichier.

**Preuve** — Vérifier dans GreenMail les octets de chaque pièce remise, y compris depuis un brouillon.
Un statut HTTP de succès ne prouve pas que le destinataire a reçu le fichier.

---

## effet-possible-apres-panne — Une action rendue à la file a pu porter

**Occurrences : 1** (task-584, BugHunter BH-f77d3aa91b3f40ee).

Le `STORE` de « lu » était accepté par le serveur, puis la fermeture du dossier échouait. La propagation comptait
l'ensemble comme un échec et rendait l'action à la file. Le geste « non lu » qui suivait la prenait pour un geste
jamais parti, l'annulait et n'envoyait rien. Le message restait lu sur le serveur.

**Consigne** — Une commande acceptée par le serveur a produit son effet : la panne d'une étape de nettoyage qui la
suit (fermeture, invalidation de cache) se journalise, elle ne fait pas échouer l'opération. Une action rendue à la
file après une réclamation a été confiée au serveur : son effet est possible. Elle ne s'annule jamais contre un geste
opposé sans que ce geste parte à son tour. Le marqueur est l'instant de réclamation (`ClaimedAt`), gardé quand
l'action est rendue. La décision « jamais parti » se prend dans l'ordre SQL (`DELETE` conditionnel sur ce marqueur), jamais sur une copie lue plus tôt : entre la lecture et la suppression, un worker peut réclamer puis rendre l'action.

**Preuve** — `FlagPropagationOutageEndToEndTests` (vrai Dovecot, panne injectée après une commande appliquée par le
serveur, par `ScriptedImapClientWrapperFactory`) lit les drapeaux sur le serveur et `IsRead` en base. Avant correction,
la fermeture en échec et la réponse de `STORE` perdue laissaient toutes deux `\Seen` sur le serveur.

---

## integration-simule-la-couche-affirmee — un test d'intégration ne simule jamais la couche dont il affirme le résultat

**Occurrences : 1** (task-588, BugHunter BH-90428534f10bad5e)

`StaleClientEmailMailboxManagementIntegrationTests` affirmait qu'une requête portant l'adresse d'une boîte détachée
répond 403 `MAILBOX_NOT_ATTACHED`. Mais il **substituait `IMailboxSelectionService`** et lui faisait rendre
`NotAttached` : le test affirmait sa propre doublure. La vraie sélection rangeait le motif « détachée » avec les
incompatibilités de session, et toutes les routes qui exigent une boîte répondaient `MAILBOX_PSC_MISMATCH`, test vert.
Le même test attendait `MAILBOX_PSC_MISMATCH` pour une boîte en échec d'authentification, alors que le vrai code rend
`MAILBOX_ACCESS_REFUSED` depuis task-403 : la doublure avait cessé de ressembler au code depuis des mois.

**Consigne** :
- Avant d'écrire une assertion dans un test d'intégration, nommer la couche qui **produit** la valeur affirmée
  (code, motif, champ). Cette couche, et tout ce qui la décide (sélection, registre, verrou), est réelle. Seuls les
  fournisseurs externes se simulent (règle 1b : opérateur MSSanté, proxy PSC, IA, annuaire).
- Les états se posent comme l'application les pose (rattacher, détacher, enregistrer un échec d'authentification
  par le registre) ; un état que l'application ne sait plus produire (ligne antérieure à une règle) se pose en base,
  commenté comme tel. Le test affirme ensuite la **prémisse** : chaque état vaut bien ce qu'il lui prête.
- En revue, un `Substitute.For<…>()` d'un service applicatif dans un test d'intégration se justifie par écrit : ce
  service n'est pas l'objet des assertions du test.

**Preuve** : `StaleClientEmailMailboxManagementIntegrationTests` (vraie sélection, vrai verrou, registre PostgreSQL),
rouge sur `develop` (`MAILBOX_PSC_MISMATCH` pour la boîte détachée), vert après le correctif ; mutations du motif
`AuthFailing` et du cas par défaut rouges sur leurs assertions.

---

## trace-role-de-la-boite-visee — une trace sur une boîte désignée porte le rôle de l'auteur sur cette boîte

**Occurrences : 2** (task-594, BugHunter BH-c8de58fc31cfc335 ; task-627, BugHunter BH-4b4137610f051050)

`AuditService.Impute` posait toujours `ActorRole` depuis le contexte de la requête, c'est-à-dire la boîte **ouverte**.
Les actes qui visent une autre boîte, désignée par son tenant (rattachement, ré-authentification, boîte par défaut,
détachement), réécrivaient bien `TenantId` vers la boîte visée (task-312), mais pas le rôle. Le médecin qui rattachait
une délégation depuis sa boîte personnelle était tracé « Holder », alors que la réponse et le détail de la trace
disaient « Delegate ».

**Consigne** :
- Un `_audit.Trace(…)` qui pose `t.TenantId` sur une autre boîte que celle du contexte pose aussi `t.ActorRole`, avec
  le rôle que le registre donne à l'auteur sur cette boîte (`tenant.Role.ToString()`). `Impute` le garde (`??=`) et ne
  complète que les traces qui ne l'ont pas posé.
- Un acte système ne porte aucun rôle, même posé par l'appelant.
- Une trace qui doit se lire dans le journal de la boîte **visée** pose aussi `MailboxId` et `MailboxAddress` (le journal
  se lit par `MailboxId`, pas par `TenantId`), et `UserId` : par défaut, c'est l'adresse de la boîte ouverte, que les
  personnes de la boîte visée n'ont pas à connaître (task-627).
- Un refus qui ne concerne pas une boîte de la personne ne nomme pas l'adresse visée : il se range dans le journal de la
  boîte ouverte, que d'autres lisent.
- Un refus que l'on croit tracé dans un service se vérifie par la vraie route : le middleware peut refuser avant lui.
  Task-627 : la garde d'identité du service traçait, mais la requête réelle s'arrêtait plus tôt, sans trace.
- Toute issue d'un rattachement laisse une trace. `MailboxAttachRefusalAuditTests.EveryAttachStatus_LeavesExactlyOneTrace`
  parcourt `AttachMailboxStatus` et rougit sur une valeur sans scénario. Même forme pour une autre énumération d'issues
  tracées.
- Cas connu non couvert : `MailboxAccessGate` (`MailboxAccessSuspended`, `MailboxAccessRefused`) trace pendant la
  sélection, avant que le contexte porte un rôle. Ces traces sont sans rôle, pas avec un rôle faux. À traiter par une
  task (relevé en revue de task-594). `MailboxId` et `MailboxAddress` de ces traces restent ceux de la boîte ouverte
  (CODE-060, choix produit).
- En revue, `t.TenantId = x.Id` sans `t.ActorRole` à côté est un signal : vérifier que la boîte visée est bien la
  boîte ouverte.

**Preuve** : `MailboxPrefillIntegrationTests.AttachDelegationFromTheOpenPersonalMailbox_…` et
`ActsOnADelegatedMailbox_FromTheOpenPersonalMailbox_AreTracedWithTheDelegateRole` (vraie route, vrai registre
PostgreSQL, vrai `AuditService`), rouges sur `develop` (« Holder »), verts après le correctif.

---

## resultat-rendu-reaccepte — une route dont le résultat sert de corps à une autre respecte la borne de cette autre

**Occurrences : 1** (task-595, BugHunter BH-36fa4035019f4c88)

« Traiter les N messages affichés » d'une vue par étiquette n'était pas borné, alors que son résultat est le corps
d'« Annuler » (`PUT emails/status/handled/undo`), borné à `BulkMailActionRequestDto.MaxItems`. À 2 001 messages, le
traitement réussissait, puis son annulation était refusée en 400 : les messages restaient traités. Les précédents du
fil (task-493) pouvaient aussi faire dépasser la borne à un lot de moins de 2 000 messages désignés.

**Consigne** :
- Quand le résultat d'une route est renvoyé tel quel à une autre (annuler, confirmer, reprendre), la première
  contrôle **avant toute écriture** la borne et les règles de validation de la seconde, sur ce qu'elle rendra
  effectivement, extensions comprises (fil, copies). Le refus est un 400 qui dit comment réduire la sélection.
- Le test d'intégration joue l'aller **et** le retour à la borne exacte (N accepté puis annulé), et à N + 1 (refusé,
  rien d'écrit).

**Preuve** : `FolderOperationsEndToEndTests.HandlingATagViewBeyondTheUndoBound_…` (rouge en retirant le garde
`MailHandlingService.EnsureUndoable`), `MailHandlingServiceTests.MarkHandledBulkAsync_WithThread_PredecessorsThatTakeTheBatchOverTheUndoBound_…`.

---

## verdict-du-serveur-imap — un déplacement compte, range et trace ce que le serveur a confirmé, pas ce que la demande listait

**Occurrences : 3** (task-597, BugHunter BH-7f5ac197bd80231b ; task-621, BugHunter BH-482dbfd0981eca3b ; task-649, la suppression)

`ImapFolderService.BulkMoveEmailsAsync` traçait en succès **chaque UID demandé**, et `PrepareMoveGestureAsync` rangeait
chaque message relevé avant le MOVE, sans lire la correspondance `COPYUID` que Dovecot rendait. Un message rangé
ailleurs par un autre client IMAP (la base de la boîte le porte encore dans la Boîte de réception jusqu'à la
synchronisation) était compté « déplacé » dans le bilan de la recherche, sortait de « À traiter » au nom de la
personne, et le journal d'audit portait un déplacement qui n'avait pas eu lieu (règle 14). Le déplacement unitaire
rendait 200 avec un UID 0 dans le même cas. Trois routes partageaient la cause.

**Récidive task-621** : la mise à la Corbeille depuis la recherche passe par le même bilan (`BulkMailActionService`), et
task-597 l'avait laissée. `ImapService.DeleteEmailsAsync` cherchait pourtant les UID sur le serveur et mettait les absents
de côté, mais rendait `Result<int>` = nombre demandé : le verdict existait et se perdait dans le type de retour.

**Récidive task-649** : les routes de suppression connaissaient l'absent (`AlreadyGoneUids`) et le traçaient quand même « supprimé,
succès ». La suppression définitive d'un seul message ne cherchait rien : `STORE` sur un UID absent réussit sans rien dire.

**Consigne** :
- Une commande IMAP qui agit sur un ensemble d'UID (MOVE, COPY, STORE, EXPUNGE) rend **son** verdict : avec UIDPLUS,
  `COPYUID` nomme les messages déplacés. Le bilan, le geste de traitement et la trace d'audit se calculent sur ce
  verdict (`MoveOutcome.MovedUids` / `NotMovedUids`), jamais sur la liste demandée ni sur la base locale, qui peut
  retarder sur le serveur.
- Distinguer « le serveur a répondu sans ce message » (UIDPLUS, ou correspondance non vide) de « le serveur ne dit
  rien » (pas d'UIDPLUS) : seul le second garde l'ancien comportement, tout compté déplacé.
- Un message non déplacé se trace en échec (`Success = false`, motif), au nom de la personne, et se nomme dans le
  bilan (`not_found` : il n'est plus dans le dossier, le retenter échouerait pareil).
- La preuve d'intégration fait ranger le message par **un autre client IMAP** sur le vrai Dovecot, sans relire la
  Boîte de réception par l'API (la base doit encore le porter : l'affirmer en prémisse), puis lit la réponse, l'état
  de traitement servi et les traces du vrai `AuditService`.
- Un verdict par message ne se rend jamais en `Result<int>` ni en booléen : le résultat **nomme** les absents
  (`DeleteOutcome.AlreadyGoneUids`, `MoveOutcome.NotMovedUids`).
- Corriger un geste d'un bilan groupé oblige à lire **tous** les gestes du même `switch` : chacun doit pouvoir nommer ses
  absents, ou dire pourquoi il n'en a pas.
- Une route idempotente (`DELETE …/emails/bulk`) garde l'absent en succès ; le bilan montré à la personne le nomme, et **sa trace
  d'audit est un échec** : la personne n'a pas supprimé ce message.

**Preuve** : `FolderOperationsEndToEndTests.*_AMessageMovedElsewhereByAnotherClient_*` (bulk-actions, bulk/move,
move unitaire), rouges par mutation du verdict (`ConfirmedMove`, garde UIDPLUS du déplacement unitaire) et du filtre
du geste (`PrepareMoveGestureAsync`) ; `ImapFolderServiceConfirmedMoveTests`. Corbeille :
`FolderOperationsEndToEndTests.BulkTrash_AMessageMovedElsewhereByAnotherClient_…`, rouge sur le code d'avant et par mutation.

---

## canal-d-audit-partage-sature — un test d'intégration qui trace en masse vide ses traces du canal partagé

**Occurrences : 1** (task-595, `/sonar` — 3 rouges reproductibles en Release dans `FolderOperationsEndToEndTests`,
verts isolés)

Le canal d'audit (`Channel<MssAuditTrace>`) de la fixture est **borné** (`AuditOptions.ChannelCapacity`, 1 000), partagé
par toute la classe, et aucun service de fond ne le vide. Un test qui trace plus que la capacité (task-595 : 2 000
traitements puis 2 000 annulations) le remplit : `AuditService` envoie alors les traces suivantes au débordement, et les
tests qui suivent ne trouvent plus les leurs (`TakeTraces`, `PersistAndReadJournalAsync` rendent une liste vide). L'ordre
d'exécution décide du test lésé : la suite Debug était verte, la passe OpenCover de `/sonar` rouge.

**Consigne** :
- Un test qui écrit des centaines de traces retire celles de **sa** boîte du canal en fin de test, dans un `finally`
  (`DrainTracesOfTheMailbox`, `FolderOperationsEndToEndTests.HandlingUndoBound.cs`), et remet les autres.
- Un rouge « collection vide » sur des traces, vert en isolé, désigne d'abord un test voisin qui a saturé le canal.

**Preuve** : classe `FolderOperationsEndToEndTests` en Release, 3 rouges avant le `finally`, 182 verts après.

---

## source-prioritaire-vide-ne-masque-pas-la-suivante — une source prioritaire ne l'emporte que si elle a rendu quelque chose

**Occurrences : 1** (task-607, BugHunter BH-b627dccc705e5383)

`EmailSummaryService.ExtractContent` choisissait le texte à résumer sur un **drapeau** (`HasMedicalDocuments`), puis
rendait le texte des documents, même vide. Un courrier de Mon espace santé porte une fiche COURRIER sans code LOINC ni
texte : la fiche masquait le corps du message, et la synthèse était un succès vide. Un test unitaire figeait le cas
voisin sur un message sans corps, donc personne ne voyait le corps perdu.

```csharp
// ❌ AVANT — le drapeau décide, le résultat n'est pas regardé
if (email.HasMedicalDocuments) return TextOf(email.Content.MedicalDocuments);

// ✅ APRÈS — la source prioritaire l'emporte si elle a du texte, sinon on passe à la suivante
if (email.HasMedicalDocuments && TextOf(email.Content.MedicalDocuments) is { Length: > 0 } text) return text;
```

**Consigne** :
- Dans un choix de source par priorité, décider sur le **contenu trouvé**, jamais sur un drapeau qui l'annonce.
- `HasMedicalDocuments` ne dit pas « il y a un document à lire » : la fiche d'un courrier de patient (`Format` =
  `EMAIL`) le met à vrai sans code LOINC ni texte.
- Tester le cas « source prioritaire présente mais vide, **source suivante remplie** ». Un test où les deux sont vides
  ne prouve rien.

**Preuve** : `MailSummaryPatientLetterEndToEndTests` (Dovecot, ingestion, vraie route), rouge sur l'ancien code.

---

## ligne-masquee-sans-preuve — ne jamais masquer un texte reçu sur sa seule forme

**Occurrences : 1** (task-610, essai de tests par propriétés du 2026-12-24)

`ConversationQuoteSplitter` sautait toute ligne « De : », « Date : », « Objet : » ou « … a écrit : » placée en tête de
l'historique, sans la comparer au message parent. « De : 10 mg à 5 mg par jour », écrit par le médecin au-dessus de la
citation, disparaissait de la bulle et de la citation d'une réponse, et le découpage se disait sûr.

**Consigne** :
- Une règle qui masque, replie ou retire du texte reçu compare **chaque** ligne retirée à une preuve (le message parent),
  ou reconnaît une forme **complète** (bloc d'en-têtes entier et daté, attribution datée ou adressée). Un début de ligne
  n'est pas une preuve.
- La preuve se cherche **à sa place** : une date ou un « @ » n'importe où dans la ligne ne prouve pas une attribution (« Le scanner du
  12/03/2026 montre une fracture, le radiologue a écrit : », revue de task-610).
- Le générateur d'un test par propriétés doit tirer aussi le cas **sans** marque certaine, sinon il ne voit pas ce défaut.
- Une boucle « tant que ça ressemble à un en-tête, sauter » avale la ligne suivante de l'auteur : passer **une** seule
  introduction, puis tout comparer.
- Ce qui ressemble à une marque sans en être une rend le résultat **non sûr** : tout s'affiche.
- Tester avec des lignes d'auteur qui imitent la marque, avant elle, entre elle et la citation, et sous la citation.

**Preuve** : `ConversationRulesTests.Split_ALabelledLineOfTheAuthorAboveTheQuote_…` et
`ConversationEndToEndTests.ALabelledLineOfTheAuthorNextToTheQuote_IsInTheBubble_AndInTheReplyQuote`, rouges sur l'ancien code.

---

## format-a-positions-fixes-recale — un format lu à positions fixes se recale sur un champ vérifiable, et sa fin se cherche jusqu'au bout

**Occurrences : 1** (task-611 — `HprimReader` : une ligne vide en tête décalait tout l'en-tête, donc une fausse identité ; un
`****FIN****` sur la dernière ligne, ou un second fichier après `****FINFICHIER****`, faisait disparaître un patient)

Un fichier reçu d'un tiers n'a pas toujours sa forme idéale. Une position fixe ne prouve rien par elle-même.

**Consigne** :
- avant de lire un bloc à positions fixes, vérifier qu'un champ de forme connue (une date) y tombe bien ; une ligne vide en
  trop se saute seulement si le bloc devient ainsi plausible. À égalité, le calage le plus **bas** l'emporte (revue de task-611) ;
- un marqueur de fin sur la **dernière** ligne compte comme ailleurs, et ce qui suit une fin de fichier se lit ou se compte ;
- un bloc ne traverse jamais une fin : ni son en-tête, ni son texte ;
- tester avec **deux** patients fictifs aux valeurs différentes, chaque marqueur et chaque fin de ligne (`\n`, `\r\n`, `\r`).

---

## compteur-en-cache-chaque-geste — une donnée mise en cache s'invalide depuis chaque geste qui la change

**Occurrences : 3** (task-615, BugHunter BH-dd3c21ebe1dc8d49 ; task-532, nuit e2e du 2026-12-15 ; task-626, revue anticipée)

L'arbre des dossiers (`RedisKeys.Folder.Metadata`, 5 min) porte le total et les non-lus de chaque dossier. Son
commentaire disait « seulement la structure », donc seules la création, le renommage et la suppression de dossier le
retiraient. Task-532 a corrigé les actions de dossier, le geste vu rouge, sans chercher les autres : supprimer,
déplacer, lire et « non lu » laissaient encore l'ancien compteur, onze jours plus tard.

**Consigne** :
- Avant de corriger un cache périmé, lister **tout ce qui change la donnée**, pas le seul geste signalé :
  `grep -rnE "(AddFlags|RemoveFlags|MoveTo|CopyTo|Expunge|Append|Store)Async\(" src` pour un compteur IMAP. Chaque site
  est corrigé, ou écarté par écrit.
- Un champ dont la valeur dépend d'un **autre** message ne se garde pas dans le contenu en cache : aucun geste sur l'autre
  message n'évince celui-ci. Il se relit à chaque lecture. Le test garde le contenu en cache, agit sur l'autre message, puis
  relit.
- Un nouveau geste qui change le contenu ou les non-lus d'un dossier joue son ordre IMAP, sous le verrou de session, dans
  `MailCacheEviction.ForgetFolderTreeAfterAsync` (en plus de `RemoveFolderListingEntriesAsync`). L'arbre est retiré au
  succès **et** quand la connexion tombe, car le serveur a pu exécuter l'ordre. Il reste quand le serveur a répondu non.
  Limite connue : COPY accepté puis STORE ou EXPUNGE refusé passe pour un refus, et l'arbre reste ancien 5 min au plus.
- `IResilientCacheService.RemoveAsync` rend `false` en panne, **sans lever** : un `try / catch` seul ne journalise rien.
- Le commentaire d'une clé de cache dit ce que l'entrée **porte réellement** : c'est lui que lira le prochain auteur.
- Le test met la donnée en cache avant le geste et l'affirme (`FolderOperationsEndToEndTests.FolderTreeMessages.cs`).

**Preuve** : `FolderTree_After…WithoutRefresh`, rouges sur le code d'avant et par mutation de chaque site.

---

## garde-vert-sans-atteindre-la-couche — un test « rien ne change » se prouve rouge, comme les autres

**Occurrences : 1** (task-615, revue anticipée)

Un test affirmait qu'un geste refusé garde l'arbre en cache. Il était vert pour deux mauvaises raisons : l'arbre relu
aurait rendu les mêmes nombres, et le dossier inventé était refusé par `[KnownFolder]`, donc le service n'était jamais appelé.
Une fois juste, il a trouvé un vrai défaut du correctif.

**Consigne** :
- Pour « le cache est gardé », poser d'abord un **témoin** : un message déposé par un autre client, que le cache ignore.
- Pour un refus de la messagerie, viser un dossier **connu de l'application puis supprimé du serveur**, pas un nom inventé.
- Une garde négative a sa mutation (faire à tort ce qu'elle interdit). Restée verte, le test est à refaire.

**Preuve** : `FolderTree_AfterARefusedDeleteAndARefusedMove_StillServesTheCachedTree`.

---

## indication-de-ligne-dans-chaque-liste — une indication portée par une ligne de message se rend dans toutes les listes

**Occurrences : 1** (task-620)

La réception calculait « à rattacher » et « à acquitter » ; la vue par étiquette et « Mails du patient » rendaient le même
`MailDto` avec ces champs à zéro. Le contrat ne le montre pas : un compteur jamais rempli se lit « rien à faire », et le
médecin passe à côté d'une biologie à acquitter.

**Consigne** :
- Un champ d'état ajouté à la ligne (`MailDto`) se remplit dans **chaque** lecture qui rend des lignes : réception, vue par
  étiquette, « Mails du patient », recherche. La règle vit à un seul endroit (`MailRowRepository`, `IMailHandlingService`,
  `IMailAssignmentService`), en un nombre fixe de lectures par page.
- Le classer dans le test de parité : `RowStateFields` s'il doit être égal partout, `OtherMailFields` sinon, avec la raison.
  Un champ non classé rougit.
- Une ligne compte tous les documents **du message** ; elle ne rend jamais ceux d'un autre patient (ANG-20).
- Une lecture qui montre des documents et non des lignes (frise du dossier) ne paie pas ces indications.

**Preuve** : `TheSameMail_CarriesTheSameState_InTheInbox_TheTagView_AndThePatientMails`, rouge pour chaque champ retiré d'une
liste ; `APageOfTwentyFiveMails_CostsAsManySqlCommandsAsAPageOfOne`, rouge sur une lecture par ligne (22 → 46 commandes).

---

## regle-sql-reemployee-se-charge-une-fois — une règle EF employée plusieurs fois dans une requête se lit une fois, puis se filtre

**Occurrences : 1** (task-626, abandonnée le 2026-12-28 ; mesure toujours valable)

La règle « ce compte rendu réclame encore » était juste et écrite une seule fois en C#, mais EF la recopiait à chaque emploi.
« En retard » l'emploie trois fois. Sur 12 000 messages, « Pour moi » passait de 0,2 s à 2,3 s : au-delà d'un coût estimé,
PostgreSQL compile la requête (JIT) avant de l'exécuter, et compilait ici 1 747 fonctions. Les tests étaient tous verts.

**Consigne** :
- Une expression EF à sous-requêtes, employée plus d'une fois dans la même requête, est chargée d'abord : une requête lit
  les identifiants concernés, la suite les écarte par `Contains`. À réserver aux ensembles petits, et le dire en commentaire.
- Un changement d'une règle partagée par la liste et les compteurs se mesure avant et après sur plus de 10 000 messages
  (`Measure_TheWorkCounters_OnAMailboxOfMoreThanTenThousandMessages`), chaque compteur et chaque page.
- Une lenteur sans lecture supplémentaire se lit dans `EXPLAIN (ANALYZE)` : la section `JIT` donne le nombre de fonctions.

**Preuve** : mêmes 12 000 messages, « Pour moi » en retard 2 290 ms, puis 174 ms une fois les identifiants chargés (203 ms avant la task).

---

## lien-de-doublon-ou-de-version — `DuplicateOfId` ne veut pas dire « copie »

**Occurrences : 1** (task-626, abandonnée le 2026-12-28 ; constat toujours vrai)

La réception pose `DuplicateOfId` sur une copie, et aussi sur une **ancienne version arrivée après** la nouvelle (même
`SetId`, autre `Version`). Le contenu de deux CDA n'est pas comparé : un compte rendu corrigé sans changer de version passe
pour une copie.

**Consigne** :
- Un code qui raisonne sur les copies distingue les deux cas, et ses tests font arriver les versions dans le désordre, par la
  vraie réception, au lieu de poser le lien en base.
- Ne jamais taire un résultat à acquitter sur la seule foi de ce lien.

---

## limite-avant-croisement — une limite posée avant un croisement cache des résultats

**Occurrences : 1** (task-628)

La recherche lisait les messages les plus récents du critère (dix fois la fin de la page), puis ne gardait que ceux qui
portaient les mots. Un message plus ancien n'était jamais lu : « Aucun résultat » alors qu'il existe. La fenêtre grandissait
à chaque page, donc l'ordre changeait : « Voir plus » répétait un message et en sautait un autre.

**Consigne** :
- `Take`, `LIMIT` et le parcours d'un index vectoriel viennent **après** toutes les conditions, dans la même requête. Deux
  listes bornées ne se croisent jamais en mémoire.
- Quand la limite ne peut pas venir après (index HNSW), le code vérifie que la coupe n'a rien pu perdre. Sinon, il répond par
  la voie exacte. Ce choix ne dépend pas de la page demandée.
- Une liste paginée a un ordre total : départager les égalités (date, puis uid) dans le SQL **et** en mémoire.
- Un test de recherche ou de liste **dépasse** chaque borne du code. Avec de petites boîtes, tout était vert.
- Appliquer le critère d'abord coûte : mesurer avant et après sur 10 000 messages, critère large et critère rare.
- Dédoublonner une liste bornée la raccourcit : l'appelant qui déduit « il y en a peut-être d'autres » d'une liste pleine ne
  le voit plus. Garder le nombre lu, ou porter l'information à part.
- Un seuil sur une distance vectorielle se vérifie sur les lignes rendues, pas dans le `WHERE` : PostgreSQL l'applique avant
  la jointure et calcule la distance de toute la boîte (718 ms contre 422 ms).

**Preuve** : `SearchWordsAndCriterionIntegrationTests`, 9 cas sur 12 rouges sur l'ancien code, les 3 autres par mutation.

---

## texte-tape-compare-normalise — un texte tapé se compare par `search_normalize`, jamais par `ILike` sur le texte brut

**Occurrences : 2** (task-629 ; task-637 : la recherche du carnet)

`ILike` ignore la casse, pas les accents ni les espaces : « resultat » ne trouvait pas « Résultat », sans un mot au médecin. Dans le
carnet, « lefevre » ne trouvait pas Lefèvre, et « Hélène Lefèvre » ne trouvait personne : chaque champ était comparé au texte entier.

**Consigne** :
- Un critère tapé (objet, nom, adresse, patient) passe par `public.search_normalize` **des deux côtés**, puis par la
  comparaison unique `Holds` de `SemanticSearchRepository.TypedCriteria.cs`. Pas de seconde règle à côté.
- L'ordre compte : normaliser en base **d'abord**, échapper les jokers `LIKE` **ensuite**. `unaccent` change `％` en `%`
  et `＿` en `_` : échappés avant, ils redeviennent des jokers.
- `\s` de PostgreSQL ignore l'espace insécable (U+00A0, U+202F, U+2007) : écrire la classe d'espaces en toutes lettres.
- Un champ rempli d'espaces est un champ vide, jamais un critère qui ne trouve rien.
- La colonne générée `SearchText` présélectionne par son index ; le champ visé est vérifié ensuite, car elle mêle objet et
  expéditeur. Tant qu'elle n'est pas construite, la recherche lit les champs et reste juste.
- Un critère nouveau s'ajoute dans `InScopeAsync` (`SemanticSearchRepository.Criteria.cs`), lu par les recherches par critères, par
  mots et par sens. Il se teste **avec des mots**, index construits et absents : task-628 et task-629, vertes chacune de leur
  côté, laissaient leur croisement sans test (synchronisation du 2026-12-28).
- Un nom de personne se cherche **mot par mot, à travers les champs** de la fiche (`ContactSearch`), jamais texte entier contre
  champ. Aucun mot n'est ignoré : « Li » et « Le » sont des noms, donc pas de `SearchTerms.Parse` ici. Une adresse reste entière.
- **Un filtre d'écran suit la même règle que la route** : une liste chargée d'avance (carnet du mobile) ou des suggestions refiltrées
  (rédaction) annulent sinon la réponse juste du serveur. Côté clients : `contact-search.util.ts` (`searchWords`, `missingWords`), dans
  client-mobile et client-angular. Changer une règle, c'est changer les trois.

**Preuve** : `SearchTypedCriteriaIntegrationTests`, 22 cas rouges sur l'ancien code, colonne construite et absente ;
`ContactSearchEndpointIntegrationTests` (task-637), 33 cas rouges sur l'ancien code, dont une propriété sur des noms générés.

---

## valeur-devenue-sensible-tous-les-journaux — une valeur qui devient sensible se retire de tous les journaux du chemin

**Occurrences : 1** (task-635)

La nature d'un avis (« biologie anormale »), écrite à côté de l'uid, dit quel message porte un résultat anormal. Retirée des deux
fichiers modifiés par la task, elle restait dans le courtier et dans le contrôleur du flux : avant la task, ces lignes disaient
toujours « nouveau message », donc rien.

**Consigne** :
- Quand une énumération, un code ou un drapeau prend une valeur qui dit quelque chose de la santé d'un patient, chercher **tous**
  les journaux qui l'écrivent, du producteur au flux (`git grep "{Kind}"`), pas ceux du seul fichier modifié.
- Un identifiant de message et une nature médicale ne figurent jamais dans la même ligne.
- Le test lit les lignes réellement journalisées de **chaque** maillon, et exige la présence de l'uid : une liste vide serait verte.

**Preuve** : `SseNotificationBrokerTests` et `NotificationsControllerTests`, `*_IsLoggedWithoutItsNature`, rouges avant.

---

## rouge-sur-l-assertion-visee — un rouge ne prouve que l'assertion sur laquelle il tombe

**Occurrences : 2** (task-637, revue anticipée B1 ; task-643, `/develop`)

Le test « le texte tapé n'est jamais journalisé » était rouge sur l'ancien code, mais dès sa première ligne : la recherche ne trouvait
aucune fiche. L'assertion sur les journaux n'avait jamais échoué, donc rien ne prouvait qu'elle voyait le défaut.

**Consigne** :
- Lire **sur quelle assertion** chaque test échoue avant de consigner « vu rouge ». « 36 rouges sur 45 » ne suffit pas.
- Un test qui passe d'abord par un autre comportement corrigé par la même task se prouve par une mutation propre à sa règle.
- **Une seconde garde peut masquer la première** (task-643) : le filtre du service retiré, le dépôt refusait toute l'annulation.
  Le test rougissait sur le statut (409), jamais sur le bilan affirmé. Neutraliser aussi la seconde garde, et consigner les
  deux rouges.

**Preuve** : `TheTypedText_IsNeverWrittenInTheLogs`, rouge sur `Assert.DoesNotContain` quand le texte revient dans le journal.

---

## limite-de-debit-prouvee — une limite de débit se prouve avec le vrai limiteur, dans la pile d'intégration

**Occurrences : 1** (task-634, revue anticipée B1 — `POST /api/v1/help/questions` portait `[EnableRateLimiting]`, et la règle métier R13 l'exigeait. La
pile du test d'intégration ne montait pas le limiteur : retirer l'attribut laissait toute la suite verte.)

Un attribut `[EnableRateLimiting]` est un comportement atteignable par un endpoint (règle 1b), pas une configuration.

**Consignes** :
- La pile du test appelle `AddMssRateLimiter` et `UseRateLimiter`, dans l'ordre de la production, avec une limite basse
  (`RateLimitingOptions.SensitivePermitLimit`) supérieure au nombre de demandes des autres tests de la classe.
- Le test lit : N réponses 200, puis 429 en `problem+json` avec `Retry-After`, et **aucun appel** au fournisseur coûteux.
- Ajouter l'action à `SensitiveRateLimitBindingTests`.
- Dire dans le journal ce que voit la personne **sur chaque client** : `client-mobile` attend `Retry-After` puis rejoue une fois, weda2 non.

---

## liste-qui-alerte-montre-l-incertain — une liste qui alerte sur un résultat ne l'écarte pas parce qu'elle doute

**Occurrences : 1** (task-638 — « Résultats anormaux » filtrait `PatientId != null` : cinq résultats critiques, dont l'identité n'était pas
sûre, n'étaient montrés nulle part sur l'accueil. Une copie seulement **signalée** comme doublon disparaissait aussi, sur la foi d'un
signalement automatique.)

**Consignes** :
- Une liste qui **alerte** (résultat anormal, critique, urgent) ne filtre jamais sur une donnée incertaine : patient inconnu, doublon non
  confirmé, analyse partielle. Elle montre l'entrée et **dit** ce qui manque. Seule une décision du médecin l'en retire.
- La donnée non vérifiée voyage dans un champ **distinct** (`DocumentPatientLastName`), jamais dans celui de la fiche : un client déjà
  installé la présenterait comme sûre. Aucune coordonnée non vérifiée (INS, téléphone, adresse) ne sort.
- Une ligne sans patient a sa propre clé (`DocumentId`) : `message + patient` se répète.
- Ne pas changer pour cela le prédicat partagé `ActiveMedicalDocuments.Of` : la fiche du patient et « Bio à acquitter » gardent le leur.

**Preuve** : `UnattachedAbnormalResultsEndToEndTests`, rouges avec `PatientId != null` remis, et avec `OfAlerts` ramené à `Of`.

---

## double-smtp-enveloppe-forcee — un faux `SmtpClient` redéfinit la surcharge que l'envoi appelle vraiment

**Occurrences : 1** (task-644, `/develop`)

`SmtpService.TransmitAsync` appelle `SendAsync(message)` pour un titulaire, mais `SendAsync(message, sender, recipients)` pour un
délégataire (le `MAIL FROM` est forcé sur la boîte). Un double qui ne redéfinit que la première laisse passer la seconde dans
MailKit, qui lève `ServiceNotConnectedException` : le test lit un 503 « serveur injoignable » au lieu du refus qu'il croit simuler.

**Consigne** : un double de `SmtpClient` redéfinit la surcharge du chemin éprouvé (titulaire ou délégataire), et le test affirme le
statut propre à la panne simulée (502 pour un refus), jamais seulement « l'envoi a échoué ».

**Preuve** : `ADelegatesRefusedSend_IsReadInTheJournal_…`, 503 au lieu de 502 tant que la surcharge à enveloppe n'était pas redéfinie.

---

## commentaire-de-tete-perdu — AngleSharp sort du `<body>` un commentaire placé au début d'un fragment

**Occurrences : 1** (task-648, `/develop`)

`<!-- signature --><div>…` analysé tel quel perd son premier commentaire : il est rangé avant `<html>`, donc absent de
`Body.InnerHtml`. La signature n'était plus reconnue, et le serveur en ajoutait une seconde.

**Consigne** : analyser un fragment qui peut commencer par un commentaire avec `<!DOCTYPE html><body>` devant. `DOMParser` du
navigateur a le même comportement. Un test part d'un fragment dont le commentaire est le **premier** caractère.

**Preuve** : `ANewMessageKeptAsADraft…`, deux signatures sans le préfixe.

---

## SYSLIB1044 — `NonBacktracking` dans un `[GeneratedRegex]` n'est pas généré

**Occurrences : 1** (task-648 — `/sonar`, motif de l'attribut de rôle de la signature)

Le générateur ne sait pas écrire un moteur sans retour arrière : l'expression est alors construite à l'exécution, et Sonar le relève.

**Consigne** : dans un `[GeneratedRegex]`, interdire le retour arrière par des groupes atomiques `(?>…)`, et ajouter le motif hostile au test
de temps linéaire. Garder `NonBacktracking` pour un `new Regex(…)` ordinaire.

---

## corps-deux-versions — une règle sur le corps vaut pour le HTML **et** pour le texte simple

**Occurrences : 1** (task-648, revue anticipée B1 à B3, puis F1 en validation finale)

Le texte tapé dans le bloc de signature sortait du HTML, mais la version texte gardait les deux signatures : le test ne lisait que
`HtmlBody`. Et le test d'hostilité n'avait que des balises **ouvertes**, alors que mille blocs **refermés** coûtaient 15 s.

**Consignes** :
- **Une donnée effacée à plusieurs endroits se prouve à chaque endroit.** Un correctif qui pose la même remise à zéro dans deux chemins
  (l'écriture et la reprise par une autre personne) demande un test vu rouge **par chemin** : retirer chaque ligne ajoutée, une à la fois,
  et voir un test échouer. Penser au chemin d'échec : un envoi refusé range l'objet déjà transformé (task-648, F1).
- Un test d'intégration sur le corps d'un message lit `HtmlBody` **et** `TextBody` du message reçu.
- Un découpage qui ne sait pas séparer deux textes ne jette pas le reste : ce qui n'est pas reconnu appartient à la personne.
- Réparer un texte **que la personne voit** au moment où elle l'envoie change ce qu'elle envoie. Ranger ce qu'il faut pour réparer, et
  réparer quand une autre personne le reprend (reprise 2 : le bloc démonté perdait son repère, une seconde signature s'ajoutait).
- Un test de temps linéaire joue aussi les motifs **bien formés** et répétés, et le code borne le nombre de motifs traités.
- Un test de temps tient aussi sous la couverture et sur une machine chargée (≈ 5 fois plus lent) : viser 1 s au plus en temps normal.

**Preuve** : `ADraftTakenOver_FromTheMobile_KeepsTheTypedText_AndOneSignature_InBothVersions`, `AHostileBody_IsReadInLinearTime`.

---

## identifiant-compare-entier — un identifiant cherché par morceau n'est qu'un premier tri

**Occurrences : 1** (task-646 — un fil se reconnaissait par `References.Contains(id)` : « 12@labo » est dans « 112@labo ». Deux échanges sans
lien n'en faisaient qu'un, et la réponse à l'un partait aussi au correspondant de l'autre.)

**Consignes** :
- Une appartenance (fil, dossier, document, patient) se décide sur un identifiant **entier**. Un `Contains` ou un `LIKE` sur une liste
  d'identifiants rangée dans un texte ne fait que réduire les candidats en base ; la règle exacte juge ensuite les lignes en mémoire.
- Pour les fils, la règle est `MailThreadLinks` (domaine), lue par l'ouverture, la réponse et les deux listes. Ne pas en écrire une autre.
- Un test sème deux identifiants dont **l'un contient l'autre**. Des identifiants tirés au hasard ne voient jamais ce défaut.
- L'identifiant s'écrit avec ou sans chevrons, et la liste peut contenir des retours à la ligne : tester aussi qu'un vrai fil reste entier.

**Preuve** : `ConversationEndToEndTests` (`…IdentifierContainsAnother…`, `…Lookalike…`) et `ThreadCountConvergenceTests`, rouges avant le correctif.



---

## meme-definition-liste-et-detail — une ligne qui annonce un nombre compte ce que son détail affiche

**Occurrences : 1** (task-653 — la liste comptait les accusés et les brouillons, que l'échange ouvert n'affiche pas : « 6 messages » pour
cinq, et une ligne en gras qui le restait après lecture.)

**Consignes** :
- Ce qu'est un message d'un échange s'écrit une fois : `ThreadMessages` (base de la boîte). L'échange ouvert, la liste connectée et la liste
  hors ligne la lisent. Ne pas réécrire un filtre « ni accusé ni brouillon » à côté.
- Un test compare les deux réponses réelles : le nombre de la ligne et le `TotalCount` du détail, sur le même jeu de données.
- Retirer une ligne d'une liste demande de dire **où** le médecin verra encore l'information. Un échec de distribution ne s'efface pas.
- Dans un test, un accusé ou un brouillon cite **tout** l'échange (`References`). Avec le seul `In-Reply-To`, il reste hors du fil et le test
  est vert sans la règle.

**Preuve** : `ConversationEndToEndTests.AReadReceiptAndADraft_…` et `ThreadCountConvergenceTests`, rouges sans la règle (nombre 5 au lieu de 3).

---

## json-stocke-illisible — une ligne JSON illisible ne bloque ni la lecture ni l'enregistrement

**Occurrences : 1** (task-650, épreuve « réglages » E3, E5, E6, E7)

Un contenu JSON gardé en base peut être tronqué, vide, ou porter un choix qu'une version précédente ne connaît pas. Lu sans
garde, il mettait la page des réglages en erreur, retenait l'avis de biologie anormale et empêchait l'accusé de lecture.

- **Lire** : illisible = absent. Les valeurs par défaut viennent d'une seule source, celle qui sert la personne sans ligne.
  `new Dto()` n'est pas cette source.
- **Ne pas mettre ces défauts en cache** : la ligne redevenue lisible doit être servie aussitôt.
- **Journaliser sans le contenu ni l'exception** : le message d'une `JsonException` peut citer la valeur lue.
- **Ne rien écrire à la lecture** : seule une personne remplace la ligne. Un traitement automatique qui teste
  « absent » (préremplissage) doit distinguer « absent » de « rangé mais illisible ».
- **Enregistrer** : une fusion avec l'existant (`JsonNode.Parse`) doit accepter un existant illisible. `JsonObject` lève aussi
  `ArgumentException` sur une propriété en double.
- **« Lire puis insérer »** demande un index unique, et `BaseRepository.IsUniqueViolationOn` pour reprendre en modification.

Preuve : un test sur une ligne abîmée après coup démarre un **serveur neuf**. Sinon, la valeur d'avant est servie par le cache
et le test passe sans la garde (vu sur le préremplissage, mutant resté vert).

---

## interrupteur-lu-par-toutes-ses-routes — un interrupteur se lit à un seul endroit, et l'appelant d'un flux traite le flux vide

**Occurrences : 1** (task-651, constat E1 de l'épreuve « réglages » du 2026-12-31)

`ai_text_correction` coupait `correct-spelling`, mais pas sa voisine `correct-text` : le texte dicté partait quand même chez le
fournisseur d'IA. Une fois la route coupée, second défaut : côté Blazor, `PostStreamingSseAsync` journalise un refus et rend une
séquence **vide**, sans exception. Le repli de la dictée, écrit dans un `catch`, ne s'exécutait jamais, et le texte dicté était perdu.

**Consigne** :
- Une garde d'interrupteur est une méthode partagée (`EnsureTextCorrectionEnabledAsync`), appelée par **chaque** route qui rend la
  fonction. À l'ajout d'une route d'IA, chercher d'abord quel interrupteur annonce la couper, et aligner sa description.
- Le refus se décide avant d'ouvrir un flux SSE : après le premier octet, `ProblemDetails` n'est plus possible.
- Avant de couper une route, lire ce que **chaque client** fait du refus. Un consommateur de flux traite « rien reçu » comme un
  échec, pas seulement l'exception.

**Preuve** : `DictationCorrectionSwitchIntegrationTests`, `NewMailComponentDictationFallbackTests` (vrai `AiService`, réponse 404).

---

## cache-prouve-par-le-vrai-cache — un comportement qui dépend du cache se prouve avec le vrai cache

**Occurrences : 1** (task-655, épreuve « réglages » du 2026-12-31 : quatre défauts sur huit non vus pour cette seule raison)

Le banc d'intégration remplace `IResilientCacheService` par un substitut qui ne retient rien. Une valeur périmée après un
changement, ou servie à une autre personne parce que la clé ne la nomme pas, n'y paraît **jamais** : le test reste vert, le défaut
passe. Un accès retiré à l'assistant restait ainsi ouvert 30 s sans qu'aucune suite le voie.

**Consigne** :
- Un test qui affirme « relu aussitôt », « retiré tout de suite » ou « chacun le sien » sur une donnée mise en cache prend le cache de
  production : `fixture.CreateRealCache()`, puis `UseCaseHttpHost.UseRealCache(services, cache)`. Deux serveurs du même test reçoivent
  la **même** instance. Ne pas recopier ce montage.
- `UseRealCache` couvre les dépôts que l'hôte compose et celui des réglages. Un service pris à la fixture (messages, patients,
  dossiers) garde le substitut : brancher sa clé (`KeepFolderListInCache`, `UseTheRealPatientCache`).
- Affirmer la prémisse **sur la clé éprouvée** : `AssertServedByTheCacheAsync(cache, préfixe, lecture)`, avec un `HitRecordingCache`.
  `TotalHits` ne prouve rien : chaque requête résout d'abord la personne par le même cache, et il monte même quand la donnée éprouvée vient de
  la base (task-655, trouvé en revue). Voir la prémisse rouge, en retirant l'écriture au cache (`SetAsync`) du dépôt.
- Deux mutants de plus à voir rouges : l'effacement retiré après l'écriture, et la clé vidée de son propriétaire.

**Preuve** : `FolderOperationsEndToEndTests.SettingsIsolation.cs`, rouge sur ces deux mutants pour le niveau de l'assistant et pour
l'identité d'expéditeur.

---

## montee-de-paquet-comportement — une montée majeure change des comportements que la compilation ne montre pas

**Occurrences : 1** (montée des paquets d'api-mail, 2027-01-02 : MailKit 4 → 5, AngleSharp 1.11, MassTransit 8.5.13)

Une fois le build vert, quatre comportements avaient changé sans aucune erreur de compilation. Le plus grave : le refus d'un
jeton PSC par le serveur SMTP n'était plus reconnu, et l'envoi échouait au lieu de renouveler le jeton.

**Consignes**
- **Un build vert ne valide pas une montée** : jouer toutes les suites, intégration comprise, puis `/e2e` si MailKit, MimeKit ou
  AngleSharp bouge.
- **Ne jamais lire une information dans le texte d'une exception de bibliothèque.** La charge de refus XOAUTH2 se lit dans
  `SaslMechanismOAuth2NoIr.RefusalPayload`, pas dans le message de MailKit, qui ne la cite plus depuis la version 5.
- **Une valeur reçue d'un correspondant ne s'affecte pas par une propriété de MimeKit 5** (`MessageId`, `InReplyTo`,
  `References.Add`) : mal formée, elle lève `ArgumentException`. Écrire l'en-tête, et `References` en valeur brute
  (`Header.SetRawValue`), sinon MimeKit retire l'identifiant à l'écriture.
- **Borne d'une bibliothèque égale à la nôtre** : AngleSharp aplatit au-delà de 512 niveaux, notre borne. La sienne se règle
  au-dessus (`MaximumDepth`), sinon notre repli en texte ne voit plus rien.
- **Un faux `IMailFolder`** se règle sur les méthodes de l'interface (`MailKitArgs`) : déplacer ou copier un seul message est une
  méthode d'extension, qu'un simulacre n'intercepte pas.
- **Test d'un conteneur avec MassTransit** : `await using`, jamais `using` (service à libération asynchrone).

---

## trace-dit-son-resultat — toute trace d'audit pose `Success`

**Occurrences : 1** (task-660, BugHunter BH-f96e2faaec8aa68c)

`MssAuditTrace.Success` vaut `false` par défaut. La décision sur une demande de suppression (acceptée ou refusée) ne posait que
`DocumentId` : chaque décision enregistrée s'affichait « Erreur » au journal. Les tests unitaires vérifiaient l'appel avec
`Arg.Any<Action<MssAuditTrace>>()`, donc jamais ce que la trace contient.

**Consigne** :
- Toute lambda passée à `Trace(…)` affecte `Success`, sur le résultat réel de l'acte. La garde
  `EveryTraceStatesItsOutcomeScanTests` refuse l'oubli dans une lambda ; elle ne juge pas la valeur, et ne voit
  ni un groupe de méthodes, ni une affectation faite dans une seule branche.
- Un test de trace **exécute** la lambda reçue (`CapturedTrace`, `PatientServiceTests`) et lit `Success` et l'objet de l'acte.
  `Arg.Any<Action<MssAuditTrace>>()` seul ne prouve que le type de l'acte.
- Le test d'intégration relit la trace par `GET /api/v1/audit/traces`, avec le filtre `Success=false` qui ne la garde pas.

**Preuve** : `AuditImputationIntegrationTests.SuppressionDecision`, rouge avant le correctif sur les deux décisions.
