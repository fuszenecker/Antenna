namespace Frequencies;

/// <summary>
/// Geometry and frequency limits of a single-hop path over a spherical Earth, with the ionosphere
/// simplified to a mirror at a fixed (virtual) height.
/// </summary>
/// <param name="CriticalFrequency">f0F2: the highest frequency reflected at vertical incidence, MHz.</param>
/// <param name="MinimumFrequency">fmin: the lowest frequency visible on the ionogram, MHz.</param>
/// <param name="Height">Virtual height of the reflecting layer, km.</param>
public sealed record SkyWave(double CriticalFrequency, double MinimumFrequency, double Height)
{
    /// <summary>Mean radius of the Earth, km.</summary>
    public const double EarthRadius = 6371;

    /// <summary>
    /// The longest hop, km: the wave leaves and arrives horizontally. Farther away the layer is below
    /// the horizon at the midpoint.
    /// </summary>
    public double MaximumDistance => 2 * EarthRadius * Math.Acos(EarthRadius / (EarthRadius + Height));

    /// <summary>The path to <paramref name="distance"/> km, or null if one hop cannot reach it.</summary>
    public Hop? HopTo(double distance)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(distance);

        if (distance > MaximumDistance)
        {
            return null;
        }

        // The triangle of the Earth's centre, the station and the reflection point: the angle at the
        // centre is half the distance, and the two sides next to it are known.
        var half = distance / (2 * EarthRadius);
        var layer = EarthRadius + Height;

        var horizontal = layer * Math.Sin(half);
        var vertical = layer * Math.Cos(half) - EarthRadius;
        var elevation = Math.Atan2(vertical, horizontal);

        // Secant law, with the angle of incidence measured at the layer. Over a flat Earth it would be
        // 90° - elevation; the curvature makes it smaller, and so the MUF lower.
        var incidence = Math.PI / 2 - elevation - half;
        var secant = 1 / Math.Cos(incidence);

        return new Hop(
            distance,
            double.RadiansToDegrees(elevation),
            MinimumFrequency * secant,
            CriticalFrequency * secant);
    }
}

/// <param name="Distance">Ground distance, km.</param>
/// <param name="Elevation">Take-off angle above the horizon, degrees.</param>
/// <param name="Luf">Rough estimate of the lowest usable frequency, MHz.</param>
/// <param name="Muf">Maximum usable frequency, MHz.</param>
public sealed record Hop(double Distance, double Elevation, double Luf, double Muf);
