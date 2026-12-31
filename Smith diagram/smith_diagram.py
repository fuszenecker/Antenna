#!/usr/bin/env python3
"""Nyomtatható, angol feliratú A4-es Smith-diagram (impedancia és admittancia).

Használat:   python3 smith_diagram.py [kimenet.pdf]
             Kimenet nélkül a szkript melletti smith_diagram.pdf-et írja felül.
Függőségek:  pip install numpy matplotlib
Betűtípusok: a Crimson Text a fonts mappából jön; a Carlitót telepíteni kell, különben
             figyelmeztet, és DejaVu Sansszal helyettesíti.

Minden hossz mm-ben értendő, az origó a lap bal alsó sarka.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Circle

# ------------------------------------------------------------------ beállítások
PAGE_W, PAGE_H = 210, 297
X0, Y0, R = 105, 167, 76          # a diagram középpontja és sugara
MARGIN_L, MARGIN_R = 12, 198      # a tartalom bal és jobb széle
R_B = 80.2                        # a b-skála alapköre
R_LAMBDA, R_ANGLE = 85.6, 91      # a két körskála sugara

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "smith_diagram.pdf"

MAIN = (0.2, 0.5, 1, 2, 5)        # végighúzott vonalak (z: folytonos, y: szaggatott)
AXIS_LABELS = (.1, .2, .3, .4, .5, .6, .7, .8, .9, 1, 1.2, 1.4, 1.6, 1.8, 2, 3, 4, 5, 10, 20)

LW_Z = 0.09                       # impedancia, fő vonalak
LW_Y = 0.1215                     # admittancia
LW_R1 = 0.28                      # az r = 1 kör
LW_G1 = 0.35                      # a g = 1 kör: vastagabb, mert a szaggatás halványítja
LW_GRID = 0.0675                  # finom rács
LW_RIM = 0.18                     # külső kör
LW_RING = 0.08                    # körskálák, fejlécvonalak
LW_TICK = 0.072                   # körskálák osztásai
LW_SCALE = 0.10                   # alsó skálák
DASH = (4.8, 6.2)                 # vonalka, hézag (a vonalvastagság többszörösében)
DASH_G1 = (3.0, 2.1)              # ugyanez a g = 1 körre: hosszabb vonalka, kisebb hézag

BLACK, TEXT, LABEL_Y, HEAD, GRID = "k", "#1a1a1a", "#2e2e2e", "#444", "#cdcdcd"

for _file in sorted((HERE / "fonts").glob("*.ttf")):
    font_manager.fontManager.addfont(_file)
_have = {f.name for f in font_manager.fontManager.ttflist}
SANS = [n for n in ("Carlito", "DejaVu Sans") if n in _have]
SERIF = ["Crimson Text"]
if "Carlito" not in _have:
    print("Figyelem: a Carlito betűtípus nincs telepítve, a kimenet eltér a repóban lévőtől.", file=sys.stderr)
plt.rcParams.update({"pdf.fonttype": 42, "font.family": SANS, "text.color": TEXT})

# --------------------------------------------------------------- segédfüggvények
fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, PAGE_W)
ax.set_ylim(0, PAGE_H)
ax.axis("off")


def pt(mm):
    """Vonalvastagság: mm -> pont."""
    return mm * 72 / 25.4


def num(v):
    """Szám tizedesponttal és valódi mínuszjellel."""
    return f"{v:g}".replace("-", "−")


def gamma(z):
    """Normált impedancia -> reflexiós tényező. Admittanciára: -gamma(y)."""
    return (z - 1) / (z + 1)


def to_page(g):
    return np.c_[X0 + R * g.real, Y0 + R * g.imag]


def line(xs, ys, lw, color=BLACK, **kw):
    ax.plot(xs, ys, color=color, lw=pt(lw), solid_capstyle="butt", dash_capstyle="butt", **kw)


def curve(g, lw, color=BLACK, **kw):
    line(*to_page(g).T, lw, color, **kw)


def ring_text(radius, deg, s, size=6, **kw):
    """Felirat a kör mentén, érintő irányban, mindig olvasható állásban."""
    a = np.radians(deg)
    if abs(np.sin(a)) < 1e-6:
        rot = 90 if np.cos(a) < 0 else -90
    else:
        rot = deg - 90 + (180 if np.sin(a) < 0 else 0)
    ax.text(X0 + radius * np.cos(a), Y0 + radius * np.sin(a), s, fontsize=size,
            rotation=rot, rotation_mode="anchor", ha="center", va="center", zorder=5, **kw)


# --------------------------------------------------------------------- vonalháló
FULL = np.tan(np.linspace(-np.pi / 2 + 1e-6, np.pi / 2 - 1e-6, 3000))   # -végtelen..+végtelen
HALF = np.tan(np.linspace(0, np.pi / 2 - 1e-6, 1500))                   # 0..+végtelen


def grid_limit(v):
    """Meddig fusson a finom rács egy vonala, hogy a szélek felé ne sűrűsödjön össze."""
    n = round(v * 100)
    if n <= 20 and n % 10:
        return .5
    if n < 100:
        return 1 if n % 10 else (5 if n % 20 == 0 else 2)
    if n < 200:
        return 5 if n % 20 == 0 else 2
    if n < 500 and n % 100:
        return 5
    if n < 1000:
        return 10
    return 20 if n == 1000 else 50


GRID_VALUES = sorted({round(float(v), 2) for v in (
    *np.arange(.02, .2, .02), *np.arange(.1, 1.001, .05), *np.arange(1.1, 2.01, .1),
    *np.arange(2.5, 5.1, .5), 6, 7, 8, 9, 10, 20, 50)} - {.15} - set(MAIN))


def draw_chart():
    for v in GRID_VALUES:                                   # finom rács
        t = np.tan(np.linspace(0, np.arctan(grid_limit(v)), 900))
        for s in (1, -1):
            curve(gamma(v + 1j * s * t), LW_GRID, GRID, zorder=1.5)
            curve(gamma(t + 1j * s * v), LW_GRID, GRID, zorder=1.5)
    for v in MAIN:
        dashed = dict(ls=(0, DASH), zorder=1.8)
        lw_r, lw_g, dash_g = (LW_R1, LW_G1, DASH_G1) if v == 1 else (LW_Z, LW_Y, DASH)
        curve(-gamma(v + 1j * FULL), lw_g, ls=(0, dash_g), zorder=1.8)   # állandó g
        curve(gamma(v + 1j * FULL), lw_r, zorder=2)         # állandó r
        for s in (1, -1):
            curve(-gamma(HALF + 1j * s * v), LW_Y, **dashed)   # állandó b
            curve(gamma(HALF + 1j * s * v), LW_Z, zorder=2)    # állandó x
    line([X0 - R, X0 + R], [Y0, Y0], LW_Z, zorder=2)
    ax.add_patch(Circle((X0, Y0), R, fill=False, ec=BLACK, lw=pt(LW_RIM), zorder=3))
    ax.plot(X0, Y0, "ko", ms=1.6, zorder=4)


# --------------------------------------------------------------------- feliratok
def draw_impedance_labels():
    for v in AXIS_LABELS:
        w = "bold" if v in MAIN else "normal"
        for s in (1, -1):
            ring_text(R + 2.3, np.degrees(np.angle(gamma(1j * s * v))), num(s * v), 6.8, weight=w)
        line([X0 + R * gamma(v)] * 2, [Y0, Y0 + .9], LW_Z, zorder=6)
        ax.text(X0 + R * gamma(v) - .9, Y0 + .8, num(v), fontsize=6.2, weight=w, rotation=90,
                ha="center", va="bottom", zorder=5, bbox=dict(fc="w", ec="none", pad=.35))
    ax.text(X0 - R - 2.4, Y0, "0", fontsize=8.5, weight="bold", ha="center", va="center")
    ax.text(X0 + R + 2.4, Y0, "∞", fontsize=11, weight="bold", ha="center", va="center")


def draw_admittance_scales():
    """Az admittancia saját skálái: g a vízszintes tengely alatt, b a külső kör mentén."""
    ax.add_patch(Circle((X0, Y0), R_B, fill=False, ec=BLACK, lw=pt(LW_RING)))
    for v in AXIS_LABELS:
        kw = dict(style="italic", weight="bold" if v in MAIN else "normal")
        for s in (1, -1):
            g = -gamma(1j * s * v)
            line(X0 + g.real * np.array([R_B, R_B + 1]), Y0 + g.imag * np.array([R_B, R_B + 1]), LW_TICK)
            ring_text(R_B + 2.9, np.degrees(np.angle(g)), num(s * v), 6.8, **kw)
        line([X0 - R * gamma(v)] * 2, [Y0, Y0 - .9], LW_Z, zorder=6)
        ax.text(X0 - R * gamma(v) - .9, Y0 - .7, num(v), fontsize=6.2, rotation=90, ha="center", va="top",
                zorder=5, bbox=dict(fc="w", ec="none", pad=.35), **kw)
    for x, s in ((-1, "∞"), (1, "0")):
        ax.text(X0 + x * (R_B + 2.6), Y0, s, fontsize=8 if s == "0" else 10, style="italic", weight="bold", ha="center", va="center")


def draw_axis_names():
    """r és g a vízszintes tengely jobb végén, a 20 és a ∞ között."""
    kw = dict(fontsize=8.5, weight="bold", ha="center", zorder=6, bbox=dict(fc="w", ec="none", pad=.5))
    ax.text(X0 + .952 * R, Y0 + .25, "r", va="bottom", **kw)
    ax.text(X0 + .952 * R, Y0 - .25, "g", va="top", style="italic", **kw)


# --------------------------------------------------------------------- körskálák
def draw_ring(radius, count, angle, label, major=5):
    ax.add_patch(Circle((X0, Y0), radius, fill=False, ec=BLACK, lw=pt(LW_RING)))
    for k in range(count):
        a = np.radians(angle(k))
        r2 = radius + (1.3 if k % major == 0 else .7)
        line(X0 + np.cos(a) * np.array([radius, r2]), Y0 + np.sin(a) * np.array([radius, r2]), LW_TICK)
        if k % major == 0:
            ring_text(radius + 2.9, angle(k), label(k))


# ---------------------------------------------------- sugárirányú skálák a lap alján
def draw_radial_scale(y, side, title, ticks, labels):
    """|Γ| = 0..1 a diagram középpontja alól kifelé, 1:1-ben; side: +1 jobbra, -1 balra."""
    pos = lambda q: X0 + side * R * q
    line([X0, pos(1)], [y, y], LW_SCALE)
    for q in ticks:
        line([pos(q)] * 2, [y, y + 1.2], LW_Z)
    for q, s in labels:
        line([pos(q)] * 2, [y, y + 2], LW_SCALE)
        ax.text(pos(q), y + 2.4, s, fontsize=6.8, ha="center", va="bottom")
    ax.text(pos(1), y + 8.4, title, fontsize=8.5, weight="bold",
            ha="right" if side > 0 else "left", va="center")


def draw_radial_scales():
    from_swr = lambda s: (s - 1) / (s + 1)
    from_rl = lambda db: 10 ** (-db / 20)
    from_pct = lambda p: np.sqrt(p / 100)
    top, bottom = 53, 36.5
    draw_radial_scale(top, -1, "reflection coefficient, |Γ|",
                      np.arange(0, 1, .02),
                      [(k / 10, num(k / 10)) for k in range(1, 11)])
    draw_radial_scale(top, +1, "SWR",
                      [from_swr(s) for s in (*np.arange(1.1, 3, .1), *np.arange(3, 5, .5), *range(5, 10))],
                      [(from_swr(s), num(s)) for s in
                       (1.2, 1.4, 1.6, 1.8, 2, 2.5, 3, 4, 5, 10, 20)] + [(1, "∞")])
    draw_radial_scale(bottom, -1, "reflected power, %",
                      [from_pct(p) for p in range(5, 100, 5)],
                      [(from_pct(p), num(p)) for p in (1, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)])
    draw_radial_scale(bottom, +1, "return loss, RL (dB)",
                      [from_rl(d) for d in np.arange(.5, 10, .5)],
                      [(from_rl(d), num(d)) for d in (25, 20, 15, 12, 10, 8, 6, 5, 4, 3, 2, 1, 0)])
    line([X0, X0], [bottom - 1.5, top + 9.7], LW_SCALE)      # a középpont vonala


# ---------------------------------------------------------- fejléc és jelmagyarázat
def draw_texts():
    ax.text(12, 284, "Smith chart", fontsize=21, weight="bold", family=SERIF, va="center")
    ax.text(12, 277.5, "impedance and admittance",
            fontsize=9.5, style="italic", family=SERIF, va="center")
    y = 284
    for x, label, x1, x2, unit in ((80, "f:", 84, 107, "MHz"), (120, "Z₀:", 126, 146, "Ω"),
                                   (155, "Date:", 164, MARGIN_R, "")):
        ax.text(x, y + .3, label, fontsize=8.5, color=HEAD, va="bottom")
        line([x1, x2], [y, y], LW_RING)
        ax.text(x2 + 1.2, y + .3, unit, fontsize=8.5, color=HEAD, va="bottom")
    x_list = 159.9
    ax.text(x_list, 275.6, "scales, from the inside out", fontsize=8.5, weight="bold", style="italic", family=SERIF)
    for k, name in enumerate(("normalized reactance (x)", "normalized susceptance (b)",
                              "normalized length (l/λ)", "angle of reflection coefficient (Γ)")):
        ax.text(x_list, 272 - 3.5 * k, f"{k + 1}.", fontsize=7.5)
        ax.text(x_list + 3.5, 272 - 3.5 * k, name, fontsize=7.5)
    values = " / ".join(num(v) for v in MAIN)
    line([12, 24], [16, 16], LW_Z)
    ax.text(26, 16, f"z = r + jx, solid: {values}", fontsize=8, va="center")
    line([141.8, 153.8], [16, 16], LW_Y, ls=(0, DASH))
    ax.text(MARGIN_R, 16, f"y = g + jb, dashed: {values}", fontsize=8, color=LABEL_Y, ha="right", va="center")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUTPUT
    draw_chart()
    draw_impedance_labels()
    draw_admittance_scales()
    draw_axis_names()
    # λ az adó felé: 0 a bal szélen, óramutató járásával egyezően, teljes kör = 0,5 λ
    draw_ring(R_LAMBDA, 250, lambda k: 180 - 1.44 * k, lambda k: f"{k * .002:.2f}")
    draw_ring(R_ANGLE, 180, lambda k: 2 * k, lambda k: num(2 * k if k <= 90 else 2 * k - 360) + "°")
    draw_radial_scales()
    draw_texts()
    # dátum nélkül az újragenerálás nem okoz fölösleges változást a gitben
    fig.savefig(out, metadata={"Title": "Smith chart", "CreationDate": None})
    print("Kész:", out)


if __name__ == "__main__":
    main()
