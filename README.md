# 📡 Antenna

**Rádióamatőr jegyzetek és eszközök:** hol sugároz a dipól, melyik frekvencia nyitott egy adott
távolságra, és ki hallotta valójában a jelemet.

| Kérdés | Eszköz |
| --- | --- |
| A dipól melyik része számít a legtöbbet? | [Árameloszlás és kisugárzott energia](#dipólantenna-árameloszlás-és-kisugárzott-energia) |
| Milyen frekvencián érek el egy adott távolságot? | [`src/frequencies`](#muf-luf-kalkulátor) |
| Mely kontinenseken és milyen jelszinttel vettek? | [RBN-statisztikák](#rbn-statisztikák-ki-hallott-engem) |

## Dipólantenna: árameloszlás és kisugárzott energia

A vékony, félhullámú dipól árameloszlása jó közelítéssel koszinuszos:

$$
I(z) = I_0 \cos\left(\frac{\pi z}{L}\right), \qquad |z| \le \frac{L}{2}
$$

Az egyszerűsített modellben a lokális járulék az áram négyzetével arányos:

$$
P(z) \propto I(z)^2 = I_0^2 \cos^2\left(\frac{\pi z}{L}\right)
$$

A teljesítményt **normalizáljuk**, így a középen 1, a végeken 0. A középponttól mért relatív távolság:

$$
s = \frac{z}{L/2}, \qquad 0 \le s \le 1
$$

A járulék a $-z \ldots +z$ szakaszra integrálva, a teljeshez viszonyítva:

$$
F(s) =
\frac{\displaystyle \int_{-z}^{+z} \cos^2\left(\frac{\pi u}{L}\right)\,du}
{\displaystyle \int_{-L/2}^{+L/2} \cos^2\left(\frac{\pi u}{L}\right)\,du}
= s + \frac{1}{\pi}\sin(\pi s)
$$

![A dipól felhalmozott energiája a középtől mért távolság függvényében](dipole_cumulative_energy.svg)

| Távolság a középtől | Kisugárzott energia | | Távolság a középtől | Kisugárzott energia |
| ---: | ---: | --- | ---: | ---: |
| 0% | 0,0% | | 55% | 86,5% |
| 5% | 10,0% | | 60% | 90,3% |
| 10% | 19,8% | | 65% | 93,4% |
| 15% | 29,5% | | 70% | 95,8% |
| 20% | 38,8% | | 75% | 97,5% |
| 25% | 47,5% | | 80% | 98,8% |
| 30% | 55,8% | | 85% | 99,5% |
| 35% | 63,4% | | 90% | 99,8% |
| 40% | 70,3% | | 95% | 100,0% |
| 45% | 76,5% | | 100% | 100,0% |
| 50% | 81,8% | | | |

**Mit jelent ez a gyakorlatban?**

- A járulék **mintegy 82%-a** a dipól **középső felében** keletkezik.
- A legkülső szakaszok (90–100%) hozzájárulása szinte elhanyagolható.
- Ezért a dipól közepét érdemes a legmagasabbra és a vezető tárgyaktól a legtávolabbra tenni. A végek
  lehajtása (például inverted V-nél) ehhez képest keveset ront.

> A modell az áram négyzetével súlyoz, és nem számol a szakaszok kölcsönhatásával. Szemléltetésre és
> telepítési döntésekhez jó; pontos sugárzási képhez NEC-alapú szimuláció kell.

## MUF-LUF kalkulátor

Az [`src/frequencies`](src/frequencies) egy ionogramról leolvasott három értékből kiszámolja, hogy egy
adott távolságra milyen frekvenciatartomány használható:

```bash
cd src/frequencies
dotnet run -- <f0F2 MHz> <fmin MHz> <magasság km>
```

Példa: f0F2 = 6,5 MHz, fmin = 2,0 MHz, a réteg magassága 300 km (`dotnet run -- 6.5 2.0 300`):

| Távolság | Kilövési szög | LUF – MUF | Optimális |
| ---: | ---: | ---: | ---: |
| 0 km | 90° | 2,0 – 6,5 MHz | 5,2 – 5,9 MHz |
| 300 km | 63° | 2,2 – 7,3 MHz | 5,8 – 6,5 MHz |
| 500 km | 50° | 2,6 – 8,5 MHz | 6,8 – 7,6 MHz |
| 1000 km | 31° | 3,9 – 12,6 MHz | 10,1 – 11,4 MHz |

A program 3000 km-ig, 100 km-es lépésekben számol, a kimenete kész Markdown-táblázat. A képletek:

$$
\alpha = \arctan\frac{h}{d/2}, \qquad
\mathrm{MUF} = \frac{f_0F_2}{\sin\alpha}, \qquad
\mathrm{LUF} \approx \frac{f_{min}}{\sin\alpha}, \qquad
f_{opt} = 0{,}8 \ldots 0{,}9 \cdot \mathrm{MUF}
$$

> A számítás sík Földdel és egyetlen ugrással dolgozik, így nagy távolságon optimista, a LUF pedig
> csak közelítés. [.NET 10 SDK](https://dotnet.microsoft.com/download) szükséges hozzá.

## RBN-statisztikák: ki hallott engem?

A [Reverse Beacon Network](https://www.reversebeacon.net/) vevői folyamatosan naplózzák a hallott CW-
és RTTY-jeleket. A napi adatokat adatbázisba töltve sávonként és kontinensenként látszik, hányan és
milyen jel/zaj viszonnyal vették a saját adást.

```mermaid
flowchart LR
    R[RBN napi ZIP] --> D[Letöltés] --> U[Kicsomagolás] --> T[Tisztítás] --> P[(PostgreSQL<br/>rbn_stats)] --> Q[rbn_stats_summary]
```

1. Hozd létre a táblát és a függvényt az [`RBN_stats_pg.md`](RBN_stats_pg.md) alapján.
2. Töltsd be a kívánt napokat (`curl`, `unzip` és `psql` kell hozzá; a tisztított CSV-t PostgreSQL 17
   vagy újabb olvassa be, az `ON_ERROR` és a `LOG_VERBOSITY` miatt):

   ```bash
   PG_HOST=localhost PG_DB=rbn ./import_rbn.sh 2026-07-01 2026-07-16
   ```

3. Kérdezd le:

   ```sql
   SELECT * FROM rbn_stats_summary(ARRAY['HA8LHS', 'HA8LHS/P'], '2026-07-22', '2026-07-24');
   ```

Az import újrafuttatható: a már letöltött fájlokat nem tölti le újra, a már betöltött napot pedig
előbb törli, így nem keletkezik duplikátum. A napló a `rbn_import/logs` mappába kerül. Jelszóhoz
használj `.pgpass` fájlt.

Szerver nélkül, SQLite-tal is megy: [`RBN_stats.md`](RBN_stats.md).

## Tartalom

| Fájl | Mire való |
| --- | --- |
| [`import_rbn.sh`](import_rbn.sh) | RBN-előzmények letöltése és betöltése PostgreSQL-be |
| [`RBN_stats_pg.md`](RBN_stats_pg.md) | PostgreSQL-séma, indexek, import, lekérdezések |
| [`RBN_stats.md`](RBN_stats.md) | Ugyanez SQLite-ra |
| [`src/frequencies`](src/frequencies) | MUF-LUF kalkulátor (C#) |

## Licenc

[MIT](LICENSE) · 73 de HA8LHS
