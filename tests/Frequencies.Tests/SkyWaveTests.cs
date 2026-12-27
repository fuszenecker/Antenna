namespace Frequencies.Tests;

public class SkyWaveTests
{
    private static readonly SkyWave Path = new(CriticalFrequency: 6.5, MinimumFrequency: 2.0, Height: 300);

    [Theory]
    [InlineData(500, 48.4, 8.4)]
    [InlineData(1000, 28.1, 12.1)]
    [InlineData(2000, 11.8, 18.3)]
    [InlineData(3000, 4.3, 21.3)]
    public void Matches_values_calculated_independently(double distance, double elevation, double muf)
    {
        // From tan β = (cos θ − R/(R+h)) / sin θ and sin φ = R cos β / (R+h): other formulas than the code's.
        var hop = Path.HopTo(distance)!;

        Assert.Equal(elevation, hop.Elevation, 0.05);
        Assert.Equal(muf, hop.Muf, 0.05);
    }

    [Fact]
    public void Straight_up_the_limits_are_the_values_read_from_the_ionogram()
    {
        var hop = Path.HopTo(0)!;

        Assert.Equal(90, hop.Elevation, 1e-9);
        Assert.Equal(6.5, hop.Muf, 1e-9);
        Assert.Equal(2.0, hop.Luf, 1e-9);
    }

    [Fact]
    public void Nearby_the_earth_is_as_good_as_flat()
    {
        var hop = Path.HopTo(100)!;

        Assert.Equal(double.RadiansToDegrees(Math.Atan(300 / 50d)), hop.Elevation, 0.5);
        Assert.Equal(6.5 / Math.Sin(Math.Atan(300 / 50d)), hop.Muf, 0.01);
    }

    [Fact]
    public void The_longest_hop_leaves_horizontally_and_there_is_none_beyond_it()
    {
        Assert.InRange(Path.MaximumDistance, 3830, 3842);
        Assert.Equal(0, Path.HopTo(Path.MaximumDistance)!.Elevation, 1e-6);
        Assert.Null(Path.HopTo(Path.MaximumDistance + 1));
    }

    [Fact]
    public void Farther_means_a_lower_angle_and_a_higher_muf()
    {
        var hops = Enumerable.Range(0, 39).Select(i => Path.HopTo(i * 100)!).ToArray();

        Assert.All(hops.Zip(hops.Skip(1)), pair =>
        {
            Assert.True(pair.Second.Elevation < pair.First.Elevation);
            Assert.True(pair.Second.Muf > pair.First.Muf);
        });
    }
}
