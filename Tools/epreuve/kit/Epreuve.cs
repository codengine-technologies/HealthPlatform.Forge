using System.Diagnostics;
using System.Text.Encodings.Web;
using System.Text.Json;

namespace Epreuves;

/// <summary>
/// Joue une règle métier sur des milliers de cas générés, compte où elle est vérifiée et où elle casse, et garde le
/// plus petit exemple de chaque écart. Copié par <c>epreuve.py prepare</c> dans la copie jetable, jamais dans api-mail.
/// </summary>
internal sealed class Epreuve(string nom)
{
    /// <summary>Règle toujours présente : aucun cas ne fait lever une exception inattendue.</summary>
    public const string SansException = "R0";

    private static readonly JsonSerializerOptions Json = new() { WriteIndented = true, Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping };
    private readonly SortedDictionary<string, Bilan> _regles = new(StringComparer.Ordinal);
    private int _cas;

    private static int Entier(string nomVariable, int defaut) =>
        int.TryParse(Environment.GetEnvironmentVariable(nomVariable), out var v) ? v : defaut;

    /// <summary>Le numéro du processus (1, 2, 3…) : sert aussi à prendre un utilisateur de test distinct.</summary>
    public static int Graine => Entier("EPREUVE_GRAINE", 1);

    public void Jouer(Action<Cas> unCas) =>
        JouerAsync(c => { unCas(c); return Task.CompletedTask; }).GetAwaiter().GetResult();

    /// <summary>Joue des cas jusqu'à la fin du temps, ou le seul cas de <c>EPREUVE_REJOUE</c>.</summary>
    public async Task JouerAsync(Func<Cas, Task> unCas)
    {
        var rejoue = Entier("EPREUVE_REJOUE", -1);
        var secondes = Entier("EPREUVE_SECONDES", 40);
        var chrono = Stopwatch.StartNew();
        for (var i = 0; rejoue >= 0 ? i < 1 : chrono.Elapsed.TotalSeconds < secondes; i++)
        {
            var cas = new Cas(this, rejoue >= 0 ? rejoue : (Graine * 10_000_000) + i);
            _cas++;
            try
            {
                await unCas(cas);
                Compter(SansException, true, "", cas, "");
            }
            catch (Exception e)
            {
                Compter(SansException, false, $"{e.GetType().Name} {e.StackTrace?.Split('\n')[0].Trim()}", cas, e.Message);
            }
        }

        Ecrire(chrono.Elapsed.TotalSeconds);
    }

    internal void Compter(string regle, bool tenue, string genre, Cas cas, string constat)
    {
        if (!_regles.TryGetValue(regle, out var b)) { _regles[regle] = b = new Bilan(); }
        b.Verifications++;
        if (tenue) { return; }
        b.Ecarts++;
        var exemple = string.Join('\n', cas.Histoire.Append("=> " + constat));
        if (!b.Genres.TryGetValue(genre, out var g)) { b.Genres[genre] = g = new Genre { Graine = cas.Numero, Exemple = exemple }; }
        g.Nombre++;
        if (exemple.Length < g.Exemple.Length) { (g.Graine, g.Exemple) = (cas.Numero, exemple); }
    }

    private void Ecrire(double duree)
    {
        var dossier = Environment.GetEnvironmentVariable("EPREUVE_SORTIE") ?? Path.GetTempPath();
        File.WriteAllText(Path.Combine(dossier, $"{nom}-{Graine}.json"),
            JsonSerializer.Serialize(new { nom, graine = Graine, cas = _cas, secondes = Math.Round(duree, 1), regles = _regles }, Json));
    }

    public sealed class Bilan
    {
        public int Verifications { get; set; }
        public int Ecarts { get; set; }
        public SortedDictionary<string, Genre> Genres { get; } = new(StringComparer.Ordinal);
    }

    public sealed class Genre
    {
        public int Nombre { get; set; }
        public int Graine { get; set; }
        public string Exemple { get; set; } = "";
    }
}

/// <summary>Un cas : son hasard rejouable, son histoire lisible, et les règles qu'il vérifie.</summary>
internal sealed class Cas(Epreuve epreuve, int numero)
{
    public int Numero { get; } = numero;
    public Random Hasard { get; } = new(numero);
    public List<string> Histoire { get; } = [];

    public void Raconter(string ligne) => Histoire.Add(ligne);

    public T Parmi<T>(params T[] choix) => choix[Hasard.Next(choix.Length)];

    /// <summary>
    /// À appeler <b>seulement</b> quand la règle s'applique au cas : le nombre de vérifications prouve qu'elle a été
    /// éprouvée. <paramref name="genre"/> regroupe les écarts de même cause (type d'entrée ou de geste, jamais une valeur).
    /// </summary>
    public bool Verifier(string regle, bool tenue, string genre, Func<string> constat)
    {
        epreuve.Compter(regle, tenue, genre, this, tenue ? "" : constat());
        return tenue;
    }
}
