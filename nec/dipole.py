#!/usr/bin/env python3
"""Félhullámú vízszintes dipól szimulációja nec2c-vel.

Kiírja a README táblázatait, és elkészíti az ábrákat a szkript mappájába.
Kell hozzá: nec2c, python3-numpy, python3-matplotlib.
"""

import re
import subprocess
import tempfile
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402

FREQUENCY = 14.175  # MHz
WAVELENGTH = 299.792458 / FREQUENCY  # m
RADIUS = 0.001  # huzalsugár, m
SEGMENTS = 81  # páratlan, hogy a táppont középre essen
GROUND = "GN 2 0 0 0 13 0.005"  # átlagos föld, Sommerfeld-modell
HEIGHTS = [0.15, 0.25, 0.35, 0.5, 0.75, 1.0]  # hullámhosszban
ELEVATIONS = [10, 20, 30, 60, 90]  # fok
HERE = Path(__file__).resolve().parent


def simulate(length, height=None):
    """Talppontimpedancia, szegmensáramok, és nyereség (dBi) 0..90° emelkedési szögnél, a huzalra merőlegesen."""
    z = height if height is not None else 0
    deck = "\n".join([
        "CM Felhullamu dipol",
        "CE",
        f"GW 1 {SEGMENTS} {-length / 2:.5f} 0 {z:.5f} {length / 2:.5f} 0 {z:.5f} {RADIUS}",
        "GE 0",
        *([GROUND] if height is not None else []),
        f"EX 0 1 {SEGMENTS // 2 + 1} 0 1 0",
        f"FR 0 1 0 0 {FREQUENCY} 0",
        "RP 0 91 1 1000 0 90 1 0",
        "EN",
        "",
    ])

    with tempfile.TemporaryDirectory() as folder:
        source, result = Path(folder, "dipole.nec"), Path(folder, "dipole.out")
        source.write_text(deck)
        subprocess.run(["nec2c", "-i", source, "-o", result], check=True, capture_output=True)
        text = result.read_text()

    number = r"\s+(-?[\d.]+(?:E[+-]\d+)?)"
    row = re.search(r"ANTENNA INPUT PARAMETERS.*?\n.*?\n.*?\n(.*)", text)[1].split()
    impedance = complex(float(row[6]), float(row[7]))

    currents = text.split("CURRENTS AND LOCATION")[1].split("RADIATION PATTERNS")[0]
    rows = re.findall(r"^\s+\d+\s+1" + number * 8 + r"\s*$", currents, re.M)
    current = np.array([float(r[6]) for r in rows])

    pattern = text.split("RADIATION PATTERNS")[1]
    rows = re.findall(r"^" + number * 5, pattern, re.M)
    gain = {round(90 - float(r[0])): float(r[4]) for r in rows}

    assert len(current) == SEGMENTS and len(gain) == 91, "Váratlan nec2c-kimenet"
    return impedance, current, np.array([gain[e] for e in range(91)])


def resonant_length():
    """Az a hossz szabad térben, ahol a reaktancia nulla."""
    low, high = 0.45 * WAVELENGTH, 0.5 * WAVELENGTH
    for _ in range(25):
        middle = (low + high) / 2
        if simulate(middle)[0].imag < 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def swr(impedance, reference=50):
    reflection = abs((impedance - reference) / (impedance + reference))
    return (1 + reflection) / (1 - reflection)


def hungarian(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",").replace("-", "−")


def cumulative(current):
    """Az áramnégyzet hányada a középső s részen, a szegmenshatárokon."""
    half = SEGMENTS // 2
    power = current**2
    parts = [power[half] / 2] + [(power[half + i] + power[half - i]) / 2 for i in range(1, half + 1)]
    edges = (np.arange(half + 2) - 0.5) / (SEGMENTS / 2)
    edges[0] = 0
    return edges, np.concatenate([[0], np.cumsum(parts) / np.sum(parts)])


def main():
    length = resonant_length()
    free, current, free_gain = simulate(length)
    print(f"Rezonáns hossz szabad térben: {hungarian(length, 2)} m = {hungarian(length / WAVELENGTH, 3)} λ")
    print(f"Szabad tér: Z = {hungarian(free.real)} Ω, nyereség {hungarian(free_gain.max(), 2)} dBi\n")

    edges, share = cumulative(current)
    print("| Középső rész | cos²-modell | NEC |\n| ---: | ---: | ---: |")
    for s in (0.25, 0.5, 0.75, 0.9):
        model = s + np.sin(np.pi * s) / np.pi
        print(f"| {s * 100:.0f}% | {hungarian(model * 100)}% | {hungarian(np.interp(s, edges, share) * 100)}% |")

    print("\n| Magasság | Impedancia | SWR (50 Ω) | Legerősebb irány | Nyereség ott | "
          + " | ".join(f"{e}°-on" for e in ELEVATIONS) + " |")
    print("| ---: |" + " ---: |" * (4 + len(ELEVATIONS)))

    figure, axes = plt.subplots(figsize=(7, 4.2), subplot_kw={"projection": "polar"})
    for height in HEIGHTS:
        impedance, _, gain = simulate(length, height * WAVELENGTH)
        sign = "+" if impedance.imag >= 0 else "−"
        best = int(np.argmax(gain))
        cells = [
            f"{hungarian(height, 2)} λ = {hungarian(height * WAVELENGTH)} m",
            f"{impedance.real:.0f} {sign} j{abs(impedance.imag):.0f} Ω",
            hungarian(swr(impedance)),
            f"{best}°",
            f"{hungarian(gain[best])} dBi",
            *(f"{hungarian(gain[e])} dBi" for e in ELEVATIONS),
        ]
        print("| " + " | ".join(cells) + " |")

        if height in (0.25, 0.5, 1.0):
            # A minta a huzalra merőleges síkban szimmetrikus, ezért a 90..180° a 0..90° tükörképe.
            angles = np.radians(np.arange(181))
            both = np.concatenate([gain, gain[-2::-1]])
            axes.plot(angles, np.maximum(both, -20), label=f"{hungarian(height, 2)} λ")

    axes.set_thetamin(0)
    axes.set_thetamax(180)
    axes.set_rlim(-20, 10)
    axes.set_rticks([-20, -10, 0, 10], ["−20", "−10", "0", "10 dBi"])
    axes.set_title("Félhullámú dipól függőleges iránykarakterisztikája, átlagos föld felett")
    axes.legend(title="Magasság", loc="lower center", bbox_to_anchor=(0.5, -0.12), ncols=3)
    figure.savefig(HERE / "dipole_pattern.svg", bbox_inches="tight", metadata={"Date": None})


if __name__ == "__main__":
    matplotlib.rcParams["svg.hashsalt"] = "antenna"
    main()
