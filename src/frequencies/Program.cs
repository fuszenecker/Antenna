using System.Globalization;
using Frequencies;

const int MaximumTableDistance = 4000;
const int Step = 100;

if (args.Length != 3
    || !TryParse(args[0], out var f0f2)
    || !TryParse(args[1], out var fmin)
    || !TryParse(args[2], out var height)
    || fmin > f0f2)
{
    Console.Error.WriteLine(
        """
        Usage: Frequencies <f0F2 MHz> <fmin MHz> <height km>
        Example: Frequencies 6.5 2.0 300

        All values must be positive, and fmin must not exceed f0F2.
        """);
    return 1;
}

var path = new SkyWave(f0f2, fmin, height);

Console.WriteLine("| Distance | Elevation |       LUF – MUF |         Optimum |");
Console.WriteLine("| -------: | --------: | --------------: | --------------: |");

for (var distance = 0; distance <= MaximumTableDistance; distance += Step)
{
    if (path.HopTo(distance) is not { } hop)
    {
        break;
    }

    Console.WriteLine(string.Create(
        CultureInfo.InvariantCulture,
        $"| {distance,5} km | {hop.Elevation,8:F0}° | {$"{hop.Luf:F1} – {hop.Muf:F1} MHz",15} | {$"{hop.Muf * 0.8:F1} – {hop.Muf * 0.9:F1} MHz",15} |"));
}

Console.WriteLine();
Console.WriteLine(string.Create(
    CultureInfo.InvariantCulture,
    $"Longest single hop: {path.MaximumDistance:F0} km. The LUF is only a rough estimate."));
return 0;

// Accepts both 6.5 and 6,5, whatever the system language is.
static bool TryParse(string text, out double value) =>
    double.TryParse(text.Replace(',', '.'), NumberStyles.Float, CultureInfo.InvariantCulture, out value)
    && double.IsFinite(value)
    && value > 0;
