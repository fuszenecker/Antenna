# 📡 Antenna

**Rádióamatőr jegyzetek és eszközök:** hol sugároz a dipól, melyik frekvencia nyitott egy adott
távolságra, és ki hallotta valójában a jelemet.

| Kérdés | Eszköz |
| --- | --- |
| A dipól melyik része számít a legtöbbet? | [Árameloszlás és kisugárzott energia](#dipólantenna-árameloszlás-és-kisugárzott-energia) |
| Milyen magasra tegyem a dipólt? | [NEC-szimuláció](#milyen-magasra-tedd-nec-szimuláció) |
| Hogyan illesszem az antennát? | [Smith-diagram és L-tag](#smith-diagram-és-antennaillesztés) |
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

> A modell az áram négyzetével súlyoz, és nem számol a szakaszok kölcsönhatásával, ezért szemléltetésre és
> telepítési döntésekhez való. A koszinuszos árameloszlás viszont jó közelítés: a NEC-szimulációval kapott
> áramokból számolva a középső 50%-ra 80,6% jön ki 81,8% helyett.

## Milyen magasra tedd? NEC-szimuláció

A [`nec/dipole.py`](nec/dipole.py) a `nec2c` programmal szimulál egy 10,26 m hosszú, 14,175 MHz-es dipólt
átlagos föld felett (εr = 13, σ = 0,005 S/m). A nyereség a huzalra merőleges irányra vonatkozik:

| Magasság | Impedancia | SWR (50 Ω) | Legerősebb irány | 10°-on | 20°-on | 30°-on | 60°-on | 90°-on |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0,15 λ = 3,2 m | 62 + j19 Ω | 1,5 | 88° | −6,4 dBi | −1,0 dBi | 1,7 dBi | 5,0 dBi | 5,5 dBi |
| 0,25 λ = 5,3 m | 82 + j14 Ω | 1,7 | 59° | −3,7 dBi | 1,5 dBi | 3,9 dBi | 5,8 dBi | 5,7 dBi |
| 0,35 λ = 7,4 m | 86 − j3 Ω | 1,7 | 40° | −1,3 dBi | 3,6 dBi | 5,5 dBi | 5,0 dBi | 3,4 dBi |
| 0,50 λ = 10,6 m | 67 − j9 Ω | 1,4 | 27° | 2,5 dBi | 6,7 dBi | 7,4 dBi | −1,0 dBi | −5,2 dBi |
| 0,75 λ = 15,9 m | 75 + j7 Ω | 1,5 | 19° | 5,0 dBi | 7,3 dBi | 3,7 dBi | 4,8 dBi | 6,0 dBi |
| 1,00 λ = 21,1 m | 70 − j5 Ω | 1,4 | 14° | 6,9 dBi | 5,8 dBi | −10,2 dBi | 3,7 dBi | −5,3 dBi |

![A dipól függőleges iránykarakterisztikája 0,25, 0,5 és 1 hullámhossz magasan](nec/dipole_pattern.svg)

**Mit jelent ez a gyakorlatban?**

- **Belföldre és a közeli országokba** a meredek szög kell: 0,15–0,25 λ magasan a dipól főleg fölfelé sugároz.
- **DX-re** a magasság számít. Ha 0,25 λ-ról 0,5 λ-ra emeled, 10°-on 6,2 dB-t nyersz, vagyis mintha négyszeres
  teljesítménnyel adnál.
- **1 λ magasan 30° körül mély lyuk van**, ezért a közepes távolságok gyengülhetnek.
- Az SWR mindegyik magasságban 2 alatt marad, tehát a jó SWR semmit nem árul el a kilövési szögről.

Hogy melyik távolsághoz milyen szög kell, azt a következő szakasz kalkulátora mutatja meg.

```bash
sudo apt install nec2c python3-numpy python3-matplotlib
python3 nec/dipole.py      # kiírja a táblázatokat, és újrarajzolja az ábrát
```

Más sávhoz a szkript elején írd át a `FREQUENCY` értékét. A hullámhosszban megadott magasságokra az
eredmény nagyjából minden sávon hasonló, de a talaj hatása változik a frekvenciával.

## Smith-diagram és antennaillesztés

A [`smith_diagram.pdf`](Smith%20diagram/smith_diagram.pdf) nyomtatható, A4-es, angol feliratú Smith-diagram. Egyszerre
mutatja az impedanciát (folytonos vonal) és az admittanciát (szaggatott vonal), ezért a soros és a párhuzamos
elemek hatása ugyanazon a lapon követhető.

- **A körskálák** belülről kifelé: normált reaktancia, normált szuszceptancia, a tápvonal normált hossza
  (l/λ, az antennától az adó felé), a reflexiós tényező szöge.
- **Az alsó skálák** a középponttól mért távolságból adják meg a |Γ|, az SWR, a visszavert teljesítmény és a
  reflexiós csillapítás értékét. Körzővel közvetlenül átmérhetők a diagramról.

Nyomtasd **100%-os méretben** (ne „laphoz igazítva”). A diagram sugara ekkor 76 mm.

A PDF-et a [`smith_diagram.py`](Smith%20diagram/smith_diagram.py) rajzolja; a vonalak, a színek és a
feliratok a szkript elején állíthatók:

```bash
sudo apt install python3-numpy python3-matplotlib fonts-crosextra-carlito
python3 "Smith diagram/smith_diagram.py"      # újrarajzolja a PDF-et
```

A címek betűtípusa, a [Crimson Text](https://fonts.google.com/specimen/Crimson+Text) a repóban van
([OFL licenc](Smith%20diagram/fonts/OFL.txt)), nem kell telepíteni.

Az illesztéshez átkapcsolható L-tag használható: a kondenzátor az adó oldalára kerül, ha az antenna
ellenállása 50 Ω-nál kisebb, különben az antenna oldalára.

![Átkapcsolható L-tag kapcsolási rajza](Antenna%20tuner/atkapcsolhato_l_tag_kapcsolasi_rajz.png)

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
| 300 km | 62° | 2,2 – 7,3 MHz | 5,8 – 6,5 MHz |
| 500 km | 48° | 2,6 – 8,4 MHz | 6,7 – 7,6 MHz |
| 1000 km | 28° | 3,7 – 12,1 MHz | 9,6 – 10,9 MHz |
| 2000 km | 12° | 5,6 – 18,3 MHz | 14,6 – 16,5 MHz |
| 3000 km | 4° | 6,6 – 21,3 MHz | 17,1 – 19,2 MHz |

A program 100 km-es lépésekben számol az egy ugrással elérhető legnagyobb távolságig (itt 3836 km),
legfeljebb 4000 km-ig. A kimenete kész Markdown-táblázat. Tizedesvesszőt és tizedespontot is elfogad.

### Hogyan számol?

A Föld gömb, a réteg pedig tükör $h$ magasságban. $R$ = 6371 km, $d$ a távolság, $\theta$ ennek a fele a Föld
középpontjából nézve, $\beta$ a kilövési szög, $\varphi$ pedig a beesési szög a rétegnél:

$$
\theta = \frac{d}{2R}, \qquad
\tan\beta = \frac{\cos\theta - \frac{R}{R+h}}{\sin\theta}, \qquad
\varphi = 90^\circ - \beta - \theta
$$

$$
\mathrm{MUF} = \frac{f_0F_2}{\cos\varphi}, \qquad
\mathrm{LUF} \approx \frac{f_{min}}{\cos\varphi}, \qquad
f_{opt} = 0{,}8 \ldots 0{,}9 \cdot \mathrm{MUF}
$$

A görbület nagy távolságon sokat számít: sík Földdel 3000 km-re 33,1 MHz jönne ki 21,3 MHz helyett.

> A valódi ionoszféra nem tükör, a magassága és az f0F2 az út mentén is változik. A MUF-hoz az ugrás
> felezőpontja feletti ionogram való. A LUF csak durva becslés, mert a D-réteg csillapításától, a
> teljesítménytől és a zajtól is függ.

[.NET 10 SDK](https://dotnet.microsoft.com/download) szükséges hozzá. Tesztek: `dotnet test` a repó gyökerében.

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
| [`src/frequencies`](src/frequencies), [`tests`](tests) | MUF-LUF kalkulátor (C#) és a tesztjei |
| [`nec/dipole.py`](nec/dipole.py) | A dipól NEC-szimulációja (Python, `nec2c`) |
| [`Smith diagram`](Smith%20diagram) | Nyomtatható Smith-diagram és a generátora (Python) |
| [`Antenna tuner`](Antenna%20tuner) | Az átkapcsolható L-tag kapcsolási rajza |

## Licenc

[MIT](LICENSE) · 73 de HA8LHS
