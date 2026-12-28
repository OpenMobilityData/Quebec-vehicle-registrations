# The video « Cars in Greater Montréal, 1899–2025 », enhanced version: what it shows and how it was made

This folder documents the enhanced version of the region video (master v4: 5,419 frames, 180.633 s). It holds this
page; the table of the value shown each year,
[`region_values_by_year_1899-2025.csv`](region_values_by_year_1899-2025.csv) (the island, Laval, the ring, the total
and the status shown), and the ring's value with its rule,
[`ring_values_by_year_1899-2025.csv`](ring_values_by_year_1899-2025.csv); the tables of figures behind the other
numbers on this page, in [`tables/`](tables/) (by year, municipality, class, age, leg or frame: no position of a dot,
vehicle, building or lot is in them); the two independent recounts of this version, in [`recount/`](recount/), and the
reports of the independent recount of the posted region video's dots, in [`density_check/`](density_check/); and the
programs, in [`scripts/`](scripts/). The programs are copies of the working programs, laid out as in the working
folder, with their private locations replaced by named placeholders ([`scripts/README.md`](scripts/README.md)); unlike
those of the two earlier video folders, they are not set up to run from this folder. The dots file and every layer of
building or lot coordinates are not in this repository.

A video of 3 minutes 1 second (180.633 s). Like the region video already posted, it shows one dot for every
motor vehicle registered in the 82 municipalities of the Communauté métropolitaine de Montréal, year by year from
1899 to 2025. This version adds four things:

- from the end of 2011, each dot's colour shows its vehicle's fuel (three classes);
- after 2025, a segment in which the map is cleared and the vehicles of the end of 2025 are drawn again one fuel
  class at a time, beside a bar chart;
- a slower, closer path through the region: Autoroute 15 south from Mirabel's limit with Saint-Jérôme, Autoroute
  40, the Décarie expressway, rue Sherbrooke, and avenue du Parc to rue Jean-Talon;
- after a full-frame card, a **model** in which the vehicles registered at the end of 2025 leave the picture as they
  age, until the last of them is gone in 2066. **This last part is not a forecast of how many vehicles there will
  be.** No vehicle is added in it.

English title « Cars in Greater Montréal, 1899–2025 » (unchanged from the posted version). Signed « OpenMobilityData
MTL ».

- Video: https://youtu.be/SVOv3ZPc0j0 (English, « Cars in Greater Montréal, 1899–2025 »); https://youtu.be/BdSiLoHEsLE (French, « L'automobile dans le Grand Montréal, 1899–2025 »), posted December 11, 2026
- The version without these additions (posted December 9, 2026): https://youtu.be/bs-Gr-v9608

**The interactive application.** « Cars in Greater Montréal, 1899–2025 », at https://autos.openmobilitydata.ca
(source: https://github.com/OpenMobilityData/Greater-Montreal-vehicles), shows the same record in the browser, in
English and French, with four tabs: Map, Density, Charts, Method. Its dots are drawn in the browser from counts by
50 m cell: its files hold no position finer than the cell, and each dot is drawn at a random place inside its cell.
It differs from the video in two things: on its chart of the model after 2025, a scenario of vehicles added after
2025 (section 7.8); and it draws the Autoroute Métropolitaine from 1960, the year La Presse of January 25, 1960
(p. 3) reports that the section from boulevard Pie-IX to a point a little west of the Autoroute des Laurentides
opened to traffic (January 24, 1960); the ministry's Répertoire des autoroutes du Québec gives 1959.

**In short: in the years to 2025 the number shown is a published count where one was found, and elsewhere an
estimate from counts of larger areas or an interpolation between counts; the fuel class of a dot is drawn at random
among the dots of its municipality, so that only the counts by class in each municipality at each year end follow
the data; the position of each dot is an illustration, not an observation; everything after 2025 is a model, not a
forecast.**

Wherever figures are given, « the 82 » means the 82 municipalities of the Communauté métropolitaine de Montréal
(the Institut de la statistique du Québec's geographic code of July 31, 2025): the island of Montréal (16
municipalities, the SAAQ's administrative region 06), Laval (13) and the 65 others, called « the ring » below. The
three are never added without being named.

## 1. What the video shows, part by part

At 30 frames a second. Frames 0–1963 are drawn by the program of the posted video; the only change in them is the
place of the « A-15 » label (section 6).

| Part | Frames | Seconds | What is shown |
|---|---|---|---|
| Opening card | 0–179 | 0.000–6.000 | as posted: the title and « One dot for every motor vehicle registered in the 82 municipalities of the Communauté métropolitaine de Montréal » |
| The years 1899–2011 | 180–1963 | 6.000–65.467 | as posted: half a second a year; the first automobile (November 21, 1899) held 3 seconds; every dot in the posted navy |
| Onset hold, end of 2011 | 1964–2023 | 65.467–67.467 | the fuel legend fades in; the hybrid dots, then the battery-electric dots, are shown at full strength for half a second each (section 4.4); the onset line |
| The years 2012–2025 | 2024–2233 | 67.467–74.467 | half a second a year; dots change colour as the counts by class change; the fuel status line |
| Hold, end of 2025 | 2234–2293 | 74.467–76.467 | 2,577,078 vehicles |
| Fuel segment | 2294–2713 | 76.467–90.467 | the map cleared, then the three classes added back one at a time, with a bar chart in place of the strip (section 5) |
| Zoom in | 2714–2893 | 90.467–96.467 | from the whole territory (198.7 km wide) to a view 6.8 km wide at Mirabel's limit with Saint-Jérôme |
| Hold | 2894–2953 | 96.467–98.467 | the pan's starting view, shifted to show a housing development whole (section 6) |
| Pan | 2954–3918 | 98.467–130.633 | five legs, 56.4 km (section 6) |
| Hold | 3919–3948 | 130.633–131.633 | avenue du Parc at rue Jean-Talon |
| Zoom out | 3949–4128 | 131.633–137.633 | to the whole territory, end of 2025 |
| Title card | 4129–4428 | 137.633–147.633 | « How long will today's vehicles remain on the road? » (section 7) |
| Fade-out, opening hold | 4429–4488 | 147.633–149.633 | the vehicles aged 40 or more at the end of 2025 are no longer drawn; 2,562,510 remain |
| Fade-out, 2026–2066 | 4489–5103 | 149.633–170.133 | half a second a year; dots disappear as the model retires them; future milestones « for orientation only » (section 8) |
| Last hold, end of 2066 | 5104–5298 | 170.133–176.633 | an empty map and three lines (section 7.7) |
| Closing card | 5299–5418 | 176.633–180.633 | the posted card with one added paragraph and one added source |

## 2. The number shown each year, 1899–2025

The record is the one of the posted region video, unchanged. The figures are counts of registered motor vehicles
of every kind (automobiles, trucks, motorcycles and others), at the end of the year, for the 82.

The version posted on December 9, 2026 (https://youtu.be/bs-Gr-v9608) has no method page of its own: for its
counts and its dots, this section and section 3 describe it as well.

- **The island of Montréal and Laval:** exactly as in the video of the two islands
  ([its page](../video-cars-in-montreal-and-laval-1899-2025/README.md),
  section 1), which takes the island's values from the video of the island alone
  ([its page](../video-cars-in-montreal-1899-2025/README.md),
  section 1).
- **The ring (the 65 other municipalities): the municipalities themselves are counted only in 2011–2024.** Every
  earlier figure for the ring comes from a larger printed unit cut down by a share, or is interpolated, or is
  scaled from the island's figure:

| Years | The ring's value | Status of the ring's part |
|---|---|---|
| 1899–1925 | the island's value × the ring's share of 1926 | a model |
| 1926–1940 | for each of the eleven old counties: the county's row with its cities and towns, × the county's share inside the 82 | estimate from published counts of a larger area |
| 1941–1953, 1955–1959 | the county's row (cities included) × the county's share inside the 82; the basis of the rows of 1941–1944 is not stated, those of 1945–1956 are licences counted by issuing office (as the island's and Laval's rows of those years), those of 1957–1959 are by owner's residence | estimate from published counts of a larger area |
| 1954 | interpolated | a model |
| 1960–1979 | interpolated between 1959 and 1980 | a model |
| 1980–1988 | the Régie de l'assurance automobile du Québec's totals for the three regions of Montérégie, Lanaudière and Laurentides × the ring's share of the three | estimate from published counts of a larger area |
| 1989–1997 | interpolated between 1988 and 1998 | a model |
| 1998–2010 | the SAAQ's yearly totals for the three regions × the ring's share of them (fixed in 2003, 2007 and 2011 from the SAAQ's annex by regional county municipality, interpolated between, held at its 2003 value in 1998–2002) | estimate from published counts of a larger area |
| 2011–2024 | the sum of the 65 municipalities' rows in the SAAQ's files | a count |
| 2025 | the ring's 2024 count × the growth of the three regions' published totals from 2024 to 2025 | estimate from published counts of a larger area |

The « share inside the 82 » of a county or regional county municipality is its vehicles in the 82 divided by its
vehicles, from the SAAQ's municipal rows of 2011, the earliest year that has them. The interpolation is the
island's rule (a shape-preserving piecewise cubic curve on the logarithm), applied to the ring's own series: **an
interpolated value is a model, not a count and never a forecast.**

**The balance, year by year (127 years).** The ring's part is a count in 14 years, an estimate from counts of a
larger area in 56, and interpolated or scaled in 57. The status line of the video reads « published count » in 14
years (2011–2024), « estimate from published counts of a larger area » in 53 and « interpolated value » in 60.

**Some values.** The ring: 6,097 (1926); 75,843 (1959); 392,598 (1980); 733,854 (1998); 1,050,326 (2011, a count);
1,254,814 (2024, a count); 1,270,937 (2025, an estimate). The 82: 2,220,112 at the end of 2011; 2,564,022 at the
end of 2023, the largest total counted; 2,559,184 at the end of 2024; **2,577,078 at the end of 2025** (the island
995,692 and Laval 310,449, both published counts; the ring an estimate).

The limits of this record are listed in section 10.

## 3. Where the dots are

Each dot stands for one registered vehicle. **Its position is illustrative.** A registration gives a vehicle's
place as its owner's address (for a business, a head office or a branch), not where the vehicle is kept, driven or
parked, and the open data give no address at all.

**The positions are those of the posted region video, unchanged; this version only colours the dots.** They are
placed by a model in four pools: the municipality of Montréal and the fifteen other municipalities of the island
(as in the video of the island alone), Laval (as in the video of the two islands), and the ring. The ring's dots
follow Laval's rules on Québec's georeferenced property assessment roll (ministère des Affaires municipales et de
l'Habitation, CC BY 4.0) for its 65 municipalities: each residence weighted by its dwellings × the modelled
automobiles per household of its census dissemination area; a unit used from its year of construction on; a
residence's dots within 25 metres of its building outline, on land; the business excess inside non-residential
outlines; scaled so that each of the 65 municipalities holds, at the end of 2024, its SAAQ count of that year (the
postal areas beginning with J run far outside the 82, so they are used only inside a municipality). The 292 units
of Oka's roll that lie on Kanesatake's lands, outside the 82, are left out; Oka's count is placed on its other
units.

**Checks** (a separate program sharing no code with the placement): the dots equal the number shown at the 127 year
ends; each of the 65 municipalities equals its SAAQ count of 2024; no dot of the ring in mapped water.

## 4. The fuel colours, 2011–2025

### 4.1 The three classes

The SAAQ's files code each vehicle's fuel (field TYP_CARBU). The classes group the codes as follows (Québec's
counts of 2022, as recorded):

| Class (legend) | Colour | SAAQ codes | Québec, 2022 |
|---|---|---|---|
| **battery-electric** | aqua-green `#00b894` | L Électricité | 105,156 |
| **hybrid (incl. plug-in)** | orange `#f47230` | H Hybride; W Hybride branchable | 96,036; 65,606 |
| **gasoline, diesel and other** | navy `#1b3a6b` (the posted colour) | E Essence; D Diésel; P Propane; N Gaz naturel; M Méthanol; T Éthanol (no row in the files read); A Autre; C Hydrogène; S Non-propulsé; blank, Non précisé | 6,173,818; 587,891; 7,714; 1,045; 1; 0; 271; 68; 33; 20,966 |

The third class is not called « combustion » because it holds hydrogen vehicles (most likely fuel-cell electric;
the files say only « Hydrogène »), vehicles « not propelled » and vehicles whose fuel is « not stated ». Plug-in
hybrids are with the hybrids, not with the battery-electric vehicles.

### 4.2 What the files give on fuel, year by year

**Fuel is recorded vehicle by vehicle only from 2017.** The SAAQ's documentation of its open data, on field
TYP_CARBU: « Cette information n'est pas disponible pour les fichiers sur les véhicules en circulation antérieurs à
l'année 2017. » **No vehicle-by-vehicle file before 2011 was found in the sources read**, so nothing can be
inferred for earlier years.

| Years | What gives each municipality's counts by class | Line on the frame |
|---|---|---|
| 2011–2016 | **inferred** from make, model and model year (which these files carry), using the fuels recorded for the same make, model and model year in the files of 2017–2019 | « fuel: inferred from make, model and model year (not recorded before 2017) » |
| 2017–2022 | **recorded**, vehicle by vehicle | « fuel: as recorded by the SAAQ » |
| 2023–2024 | the SAAQ's **published** counts by region and fuel (tables released under the Act, file 03.06.35334); split among municipalities by **inferred** counts, adjusted so that each region's classes equal the published ones | « fuel: published by region; by municipality inferred, adjusted to the published regional counts » |
| 2025 | the published 2025 counts by region; split by municipality as in 2024, adjusted to each region's published change from 2024 to 2025 | « fuel: published by region; by municipality, the 2024 pattern adjusted to the published 2025 regional counts » |

- **2011–2016.** The inference assigns 99.33 to 99.47 % of the 82's vehicles at its finest level (make, model and
  model year). About 0.5 % a year (11,512 to 11,933 vehicles) are of makes absent from the reference years: the
  inference gives them no fuel, and they are in the third class (« fuel not inferred »). The method was tested for
  Québec up to three years back; 2011 lies six years before its first reference year. Run one year back on 2017 and
  compared with the 2017 record for the 82, it misses by −2.88 % (battery-electric) and −1.97 % (hybrid).
- **2023–2024.** The adjustment is two-margin proportional fitting over all the municipalities of each of the
  regions 06 (the island), 13 (Laval), 14 (Lanaudière), 15 (Laurentides) and 16 (Montérégie): each region's class
  totals and each municipality's total are both met. It raises the inferred counts, region by region: battery-
  electric ×1.03 to ×1.06 in 2023 and ×1.16 to ×1.32 in 2024, hybrids ×1.08 to ×1.15 and ×1.22 to ×1.33; the third
  class ×0.98 to ×1.00. So the inference alone under-counts the published battery-electric vehicles by 2 to 6 %
  (2023) and 14 to 24 % (2024), and the hybrids by 7 to 13 % and 18 to 25 %. The regions 14, 15 and 16 are adjusted
  as wholes; the ring is 52 to 54 % of them.
- **The island, 2023–2025.** On the island the dots are shared among its 16 municipalities by postal area and
  dwellings, not by municipality (for example Dorval has 17,584 dots at the end of 2025 against 24,285 vehicles), so
  the class shares × the dots would miss the island's published counts. The shares were therefore fitted once more,
  to the published classes of region 06 and to the dots of each municipality (factors 0.9994 to 1.0022). Laval, one
  municipality, needs no such step. The ring uses the shares × its dots.
- **The onset.** Hybrids and battery-electric vehicles are both present in the first year to which a fuel can be
  given, so the data hold no separate « first hybrid » or « first battery-electric vehicle » for the 82: there is one
  onset, the end of 2011. At that date the dots of the 82 hold 102 battery-electric vehicles and 6,908 hybrids
  (inferred counts 110.3 and 6,900.5; each of the 82 is rounded to whole dots separately). For information only:
  in the 2017 file, the first that records fuel, the oldest model year among the hybrids registered in the 82 is
  2000 (three vehicles) and among the battery-electric vehicles 1978 (one vehicle of type « véhicule-outil »; 1999
  among automobiles and light trucks). These dates show nothing about when such vehicles arrived.

**At the end of 2025** the dots of the 82 are 151,833 battery-electric (5.9 %), 146,334 hybrid (5.7 %) and
2,278,911 gasoline, diesel and other (88.4 %). On the island they equal the SAAQ's published counts to within one
dot a class (47,315, 60,870 and 887,507 against 47,314, 60,871 and 887,507); in Laval exactly (17,446, 17,710,
275,293).

### 4.3 From counts to dots: which dot carries which class

**Only the counts are fixed by the data: in each municipality, at each year end, the number of dots of each class.**
Within a municipality the files give no geography of fuel at all, so **which dot carries which class is drawn at
random**:

- At each year end from 2011, in each municipality, the target of each class is the class share × the dots living
  there, made whole by largest remainder (ties to the class order: gasoline, diesel and other; hybrid;
  battery-electric).
- A dot keeps its class from one year end to the next unless the targets require a change. When a class must grow,
  the dots that change are drawn at random among all the living dots of the classes in surplus (seed 20261210); a
  dot born in that year has the same chance as any other.
- A change happens at a random moment inside the year; a dot born in the year and drawn to change takes its class
  when it appears.
- The positions do not change.

A re-coloured dot can be read as a household at that address having replaced its vehicle: an illustration, as every
position is. Where a municipality's count of a class falls in the files, dots change back: 510 such changes in all
(none in Laval), the large ones following falls in the counts (Côte-Saint-Luc, 2020; Mont-Royal, 2017 and 2021, the
second with the commercial fleet registered in the town in 2021–2022; Delson, 2024; Dorval, 2014; Bois-des-Filion,
2022). From 2012 to 2025 there are 295,262 changes to hybrid or battery-electric.

### 4.4 The onset, and one meaning for a swelling dot

In the posted videos a dot that briefly swells means one thing: **a vehicle added**, and it is used only in
1899–1914. This version keeps that meaning. No dot swells after 1914:

- **At the onset** (end of 2011, frames 1964–2023), the hybrid dots are drawn at their own size at full opacity for
  half a second (frames 1964–1978), then settle to the wide view's opacity (1979–1985); the battery-electric dots
  the same, one second later (1994–2008, settling 2009–2015). The legend fades in over 1964–1978. The onset line
  reads: « From 2011, colours show each vehicle's fuel. No vehicle-by-vehicle record was found before 2011. »
- **From 2012 to 2025** a change of class shows as a change of colour alone.
- **After 2025** a vehicle leaving shows as a dot disappearing, with no flash.

Before the onset every dot is in the posted navy, which then carries no fuel meaning (there is no legend before
frame 1964).

### 4.5 Colours and mixing

Where dots overlap, a pixel's colour is the mean of its dots' class colours weighted by their number, and its
opacity is the posted rule's; so a dense pixel's tint gives the shares of its dots, whatever the drawing order. In
the wide view the dots are drawn at an opacity near 0.03 at the end of 2025, and 11.6 % of the dots are not navy:
**the tint there is slight**; single coloured dots can be told apart in the close views, where the dots are opaque.
For colour-blind viewers (simulated for deuteranopia and protanopia), the navy stays clearly apart from both other
colours; hybrid and battery-electric remain separable, but weakly (olive against grey-beige). The road followed by
the pan and the A-15 of the wide view are drawn in dark grey (`#3a3a3a`), so that orange means hybrids only.

## 5. The fuel segment and its bar chart (frames 2294–2713, 14 seconds)

After the hold at the end of 2025, on the whole territory, with the year label 2025:

| Step | Frames | Seconds |
|---|---|---|
| The map cleared (dots removed in a random order; the total ink falls evenly to nothing) | 2294–2323 | 1 |
| Battery-electric dots added, in a random order | 2324–2413 | 3 |
| Hold | 2414–2443 | 1 |
| Hybrid dots added, drawn on top of the battery-electric dots | 2444–2533 | 3 |
| Hold | 2534–2563 | 1 |
| Gasoline, diesel and other added; the colours return to the count-weighted mixing as they come in | 2564–2683 | 4 |
| Hold | 2684–2713 | 1 |

- **The map ends exactly as at the end of 2025** (the dot layer of frame 2713 equals that of frame 2293).
- **Opacity.** The posted rule for the number on the map, so the fewer dots of a class are drawn more strongly: 0.23
  with the battery-electric dots alone, 0.14 with the hybrids added, 0.03 with every class.
- **The header** counts up the dots on the map, and its caption names the classes drawn (« battery-electric
  vehicles registered in the 82 municipalities at the end of 2025 », then « battery-electric and hybrid (incl.
  plug-in) vehicles … », then « motor vehicles of every fuel … »).
- **The bar chart** takes the place of the time-series strip: the strip fades out during the clear as the chart
  fades in, and comes back over the first 15 frames of the zoom in (2714–2728). The battery-electric bar grows from
  zero at the left as its dots are added; the hybrid bar grows at its right (146,334 is less than 151,833, so
  nothing moves); when the third class begins, the two bars slide right over 15 frames and its bar grows at the
  left, behind the sliding battery-electric bar (its labels appear once they are clear of it, at frame 2572). The
  final order, left to right, is gasoline, diesel and other; battery-electric; hybrid: largest to smallest.
- **Labels and scale.** Under each bar the class name of the legend; above it its count, rising with the bar, ending
  as « 2,278,911 (88.4 %) », « 151,833 (5.9 %) » and « 146,334 (5.7 %) »; bars in the dots' colours. The vertical
  axis tops near 160,000 during the first two classes, then grows with the large bar (never falling) to 2,301,700,
  so that the two small bars shrink to their true proportion (6.66 % and 6.42 % of the large one). Its ticks are the
  multiples of a round step (1, 2, 2.5 or 5 × a power of ten), the smallest step that keeps them 25 pixels apart; a
  tick value fades in or out over 4 frames, and a value that would stay less than 8 frames (300,000 and 600,000) is
  not shown.

## 6. The path and the views

**The path.** Built from OpenStreetMap (Geofabrik's Québec extract of November 11, 2026) and checked against the
Ville de Montréal's géobase inside the agglomeration:

| Leg | Road | From → to | Length along the camera's path |
|---|---|---|---|
| 1 | Autoroute 15, southbound (« Autoroute des Laurentides ») | Mirabel's limit with Saint-Jérôme (45.75333 N, 74.01504 W) → the A-15 / A-40 interchange (45.52357 N, 73.65274 W) | 39.214 km |
| 2 | Autoroute 40, westbound (one road with the A-15 on this stretch) | → the Décarie interchange (45.50445 N, 73.66532 W) | 2.248 km |
| 3 | Autoroute Décarie, southbound | → rue Sherbrooke (45.47321 N, 73.61069 W) | 5.450 km |
| 4 | rue Sherbrooke, eastbound | → avenue du Parc (45.50836 N, 73.57128 W) | 4.858 km |
| 5 | avenue du Parc, northbound | → rue Jean-Talon (45.53014 N, 73.62236 W) | 4.610 km |
| | **Whole path** | | **56.379 km** |

- **Avenue du Parc does not reach Autoroute 40.** In OpenStreetMap and in the géobase it ends at rue Jean-Talon,
  1.9 km from the nearest point of the A-40; the pan ends there.
- The géobase names the expressway itself « autoroute 15 » (only its service roads are « boulevard Décarie »); the
  frame uses OpenStreetMap's name, « Autoroute Décarie ».
- **Smoothing.** Each road's carriageways are merged into one centre line, then smoothed for the camera's motion: the
  A-15 to within 250 metres of its centre line (largest gap 242 m, in the A-15 / A-40 interchange; this tolerance was
  set after a first run), the other legs to within 60 m. The corners are rounded within 150 m of the intersection.
  The view never turns.

**The views and the pace.** On the A-15 the view is 6.8 km wide and moves at 2.5 km a second; it narrows over 3
seconds (starting just after the crossing of the Rivière des Prairies, 5.29 km before the interchange) to 3.4 km, and
in the city it moves at 1.25 km a second: the view and pace of the close view of the video of the island alone. Both
are about 0.37 view widths a second. The pan starts and ends at rest; it slows to half speed for one second at each
corner. Leg by leg: 17.03, 2.07, 4.60, 4.13 and 4.33 seconds (965 frames). In the posted region video the pan
covered 38.5 km in 181 frames with an 18 km view.

- **Dots in the close views** are opaque, drawn with a radius of 1.6 pixels at 6.8 km and 2 pixels at 3.4 km (1
  pixel in the wide view), over a detailed map
  from OpenStreetMap (buildings, parks, roads, street names); land outside the 82 is tinted and labelled, as posted.
  The street names placed for the A-15 view switch to those placed for the city view at one frame, at the middle of
  the narrowing.
- **The zoom** keeps the pan's starting point moving in a straight line on the screen (a rule different from the
  posted video's, whose rule would have carried that point out of the picture at this narrower view).
- **The hold at Mirabel.** In the starting view a housing development (about rue de la Randonnée and chemin de la
  Rivière-du-Nord; 2,749 dots of the end of 2025 within 60 m of one another) was cut by the top-left edge. The view of
  that hold is shifted by the smallest offset that shows all of it with a margin of 20 pixels, clear of the legend
  and the names: 550 pixels right and 262 pixels down on the screen (the camera 1,948 m left and 928 m up on the
  turned map), eased in over the last 2 seconds of the zoom (frames 2834–2893), held over the hold (2894–2953) and
  eased out over the pan's first 2 seconds (2954–3013). The path itself does not change.
- **Names in the markers' area.** The municipality under the centre of the view (Statistics Canada's census subdivision outlines) and, inside
  the municipality of Montréal, the borough (the City's outlines), with the road followed: Mirabel, Boisbriand,
  Laval, Ahuntsic-Cartierville, Saint-Laurent, Mont-Royal, Côte-des-Neiges–Notre-Dame-de-Grâce, Westmount,
  Ville-Marie, Le Plateau-Mont-Royal, Villeray–Saint-Michel–Parc-Extension; « Autoroute 15 », « Autoroute 40 »,
  « Autoroute Décarie », « rue Sherbrooke », « avenue du Parc ». A place crossed for less than half a second is not
  named (for example Rosemont–La Petite-Patrie, where avenue du Parc runs along its limit); the name before it stays.
- **The « A-15 » label of the wide view** is moved to the left of the line, below its posted place, where it no
  longer covers the northernmost housing development, on every frame from frame 0. Frames 0–1963 were drawn again by
  the posted program; on each of them the difference from the posted frame lies only inside the old and new label
  boxes. The line keeps the posted orange to the end of 2011 and turns dark grey over frames 1964–1978.

## 7. After 2025: a model, not a forecast

**This is not a forecast of how many vehicles there will be.** The video's full-frame card before this part, held
10 seconds, is titled « How long will today's vehicles remain on the road? » and reads: « The next segment shows an
estimate of the attrition over time of vehicles registered in 2025, based on their year of manufacture and a model
derived from the SAAQ's records from 2011 to 2024. The segment is not a prediction of the *total* number of cars in
the region — it just illustrates how the population of vehicles registered in 2025 might thin out over time. The
model is based entirely on historical lifecycle data — it does not consider external factors such as future
increases in vehicle operating costs or new regulatory constraints. »

The card is written for a general viewer; the precise terms are these. « Today's vehicles » and « vehicles registered
in 2025 » are the motor vehicles of every kind registered in the 82 municipalities at the end of 2025 (2,577,078),
of which the model follows the 2,562,510 under 40 years of age (section 7.5); « on the road » means « still
registered »; « year of manufacture » is the model year in the SAAQ's files (age = year − model year). The departure
rates come only from the SAAQ's vehicle-by-vehicle files of 2011 to 2024 (section 7.3), and the 40-year limit was set
on the same files; no other source on vehicle lifespans is used. The SAAQ's last vehicle-by-vehicle file is that of
2024; its published tables run to 2025.

On every frame of this part a fixed line reads: « A model of how long the vehicles under 40 years of age registered
at the end of 2025 would stay registered if none were added, each leaving the picture at 40 at the latest: not a
forecast of the fleet. » The header's caption reads « of the 2,562,510 vehicles under 40 years of age registered at
the end of 2025, still in the picture in the model ».

Every vehicle registered after 2025 is left out: the model shows how long the vehicles already registered at the end
of 2025 would stay, nothing else.

### 7.1 What is modelled

Whether a vehicle stays **registered** in Québec, which is what the files count. A vehicle leaves the count when it
is scrapped, exported, taken off the register or moved out of Québec. The rates are those of Québec as a whole, so
that a move inside Québec is not a departure; they are applied to the vehicles of the 82.

### 7.2 The vehicles of the end of 2025

No vehicle-by-vehicle file for 2025 was found in the sources read: the SAAQ's 2025 tables give counts by region,
use, type and fuel, with no model year and no municipality. The vehicles of the end of 2025 are therefore built
from the 2024 file:

- each municipality's vehicles of 2024, by group, fuel class and model year (type and fuel are not in the files
  released for 2024: both are inferred from make, model and model year), aged one year with one year of the model's
  departure rates;
- plus an intake of model years 2025–2026 that brings each municipality and class to its number of dots at the end
  of 2025 (the class shares of section 4 × the dots), split as that municipality's own vehicles of model years
  2024–2025 were in the 2024 file;
- in four municipality-class cells the survivors outnumber the dots and were scaled down (Montréal-Ouest, Dorval,
  Baie-D'Urfé); L'Île-Dorval has 75 dots but no vehicle in any file, and its 75 are given the island's shares and all
  model years 2025–2026;
- 249 vehicles of the 82 with no valid model year take their municipality's distribution of model years, and the
  9,391 to which the inference gives no type are spread over the groups and classes in proportion to the typed
  vehicles of the same municipality and model year.

The result has 2,577,078 vehicles, part by part and class by class the dots of the end of 2025. By group (sums of
the island's, Laval's and the ring's rows): automobiles and light trucks 2,304,946; motorcycles and mopeds 75,329;
off-road vehicles 71,924; buses, heavy and other vehicles 124,879. Each dot is then given an age and a group drawn
at random from its municipality's table among the vehicles of its class (without replacement, except 52 dots in 21
cells on the island, where the refit of section 4.2 gives more dots than the table: 41 in Montréal's third class,
one or two in each other cell), and a time of
leaving by the model from that age (one random draw per dot; seed 20261210).

### 7.3 The departure rates

For each of four groups and each age (the year of the file minus the model year; ages 40 and over pooled), the
yearly rate of departure is the share of a model year's vehicles in one year-end file that are not in the next,
counted over the thirteen transitions from 2011→2012 to 2023→2024 together (« pooled »). The groups, by the files'
type codes: automobiles and light trucks (AU); motorcycles and mopeds (MC, CY); off-road vehicles (MN, VT, NV);
buses, heavy and other (AB, CA, HM, VO, and SN and AT, which carry no model year and so no rate). The 2023 and 2024
types are inferred.

- The rates are **net**: a vehicle imported, registered late or returned to the register counts against the
  departures. Where a model year's count rises from one file to the next (ages −1 and 0 while a model year fills;
  motorcycles at age 1; automobiles and light trucks at 40 and over), the rate is set to 0: the model adds no
  vehicle.
- Fuel class and make were tested as refinements (section 7.4) and not used; the dots carry no make.
- **What the rates give, for new automobiles and light trucks** (the curve chained from age 0): half have left the
  register by about 13 years of age (13.2) and nine in ten by about 21 (20.7). With the rates of the latest five
  transitions alone (2019→2024): 14.3 and 23.7 years.
- The yearly rate for automobiles and light trucks falls from 16 % at age 23 to 5 % at 30 and about 1 % or less at
  37–39 (0.98 %, 0.17 %, 0.67 %); at 40 and over the count rises, so the rate is 0.

### 7.4 The test made before use, and its failure

**A criterion was fixed before the test:** with rates fitted on the transitions of 2011→2019 only, the automobiles
and light trucks of Québec's 2019 file still registered in 2024 were to be predicted within ±3 %. **The method
failed it.** Predicted 3,403,510, actual 4,175,211 (2024 types inferred): **−18.5 %**. On two narrower definitions
of the 2019 fleet the miss is −13.9 % (model years up to 2019) and −17.1 % (vehicles aged 2 or more in 2019). The
model retired vehicles too fast.

- **The cause found in the files: departures slowed after 2019.** The net yearly departure rate of automobiles and
  light trucks aged 2 or more was 7.55 to 8.71 % in each transition from 2011→2012 to 2018→2019, 5.01 to 6.18 % from
  2019→2020 to 2022→2023, and 7.78 % in 2023→2024 (inferred types). Whether this is the supply shortage of the
  pandemic years, a longer trend or a change in the register, the files do not say.
- Part of the miss is the criterion's own definition: the 2019 file already holds some vehicles of model year 2020,
  registered in large numbers later, which a model that adds no vehicle cannot follow. With the rates of 2019→2024
  themselves (an in-sample check, not a test) the miss is −6.9 % on the criterion as defined and −1.5 % on model
  years up to 2019.
- Rates by fuel class or by make did not bring the test near ±3 % (by make: −17.2 %).
- **The method was used with this failure stated.** The dots follow the pooled rates of 2011→2024. On the strip, a
  fainter second line shows the same model with the rates of 2019→2024 (« fainter: the same model with the 2019–2024
  departure rates »), so that the spread shows: by the end of 2047, 181,215 vehicles remain under the first and
  291,680 under the second; nine in ten have left by the end of 2045 under the first and of 2049 under the second.

### 7.5 Vehicles aged 40 or more

The SAAQ's files carry no class for collector vehicles: their class codes are uses and types. In the record
(Québec, the thirteen transitions of 2011→2024 taken together) automobiles and light trucks of 40 years of age or
more do not decrease (a year later the files hold 2.6 % more of the same model years), so their rate is 0 and under
the rates a vehicle reaching 40 would never leave: in a first run, 112,294 dots never left and the map never emptied. In the 2022 file (Québec), 90,375 of
7.04 million vehicles are aged 40 or more; of the 18,554 automobiles and light trucks among them, 86 % are of use
« promenade », 7 % « circulation restreinte », 5 % commercial and 3 % « hors réseau ». That most of these
automobiles are kept as collector or hobby vehicles is a reading, not something the files state; for the other
groups it is not established.

**So, for this video, a vehicle leaves the picture when the model retires it or when it reaches 40 years of age,
whichever comes first.** The age was set where the record's own departures stop (measurable to about 37–39, net
returns from 40), and was **chosen after the model's first results were seen**. The vehicles already aged 40 or more
at the end of 2025, 14,568 (0.57 % of 2,577,078: 6,883 automobiles and light trucks, 2,415 motorcycles and mopeds,
1,436 off-road vehicles, 3,834 buses, heavy and other), are **left out of the model entirely**: they are not drawn
from frame 4429, and the number shown becomes 2,562,510. The years to 2025 are unchanged: one dot for every
registered vehicle.

Under this rule, of the 2,562,510: 2,380,490 leave when the model retires them and 182,020 at 40 (105,411 of these
are vehicles the model alone would never retire). **The last vehicle of 2025 leaves the picture during 2066:** at the
end of 2065, 996 remain, all of model year 2026; none at the end of 2066.

### 7.6 How the fade-out is drawn

- Half a second a year, 2026 to 2066 (615 frames). Each dot disappears at its time of leaving; nothing flashes.
- **The opacity is held at its value of the end of 2025** (0.03 in the wide view), so the map thins as the vehicles
  leave. (The posted rule raises the opacity as the number falls; with it the built-up areas stayed dark.)
- The number shown equals the dots on the map on every frame.
- The strip at the bottom widens to 2066. Its future part: the dots' own count (« model: the 2025 fleet under 40, no
  vehicle added (not a forecast) ») and the fainter line of section 7.4, both from 2,562,510. The years to 2025 keep
  their styles.
- The grey status line of the past years is not shown in this part.

**What the model gives** (dots in the picture at the end of the year):

| End of | Dots | Share of the 2,577,078 |
|---|---:|---:|
| 2025 (after the 14,568 are left out) | 2,562,510 | 99.4 % |
| 2026 | 2,378,955 | 92.3 % |
| 2030 | 1,684,567 | 65.4 % |
| 2035 | 981,595 | 38.1 % |
| 2040 | 476,353 | 18.5 % |
| 2045 | 231,641 | 9.0 % |
| 2047 | 181,215 | 7.0 % |
| 2050 | 128,568 | 5.0 % |
| 2060 | 33,917 | 1.3 % |
| 2065 | 996 | 0.04 % |
| 2066 | 0 | 0 % |

Each dot's time of leaving is a random draw, so these counts differ slightly from the model's expected values
(2,379,084.7 at the end of 2026; 181,535.6 at the end of 2047): by at most 1.74 standard deviations in any year.

### 7.7 The last frames

From the end of 2066 the map is empty, and three lines are shown:

- « End of 2066: the last vehicle of 2025 has left the picture. »
- « In the record, half of new automobiles and light trucks leave the register by about 13 years of age, nine in ten
  by about 21. » (Section 7.3: the pooled rates of 2011→2024.)
- « At today's death rates, about 90 % of people born in 1969 would no longer be alive. »

**The life-table line.** Statistics Canada, table 13-10-0114-01, « Life expectancy and other elements of the
complete life table, three-year estimates », Québec, both sexes, 2022 to 2024, « Number of survivors at age x (lx) »
(release date 2026-01-13, as shown on the page), read on the page: of 100,000 people, 10,189 reach their 96th
birthday and 7,769 their 97th. At the end of 2066 everyone born in 1969 has had a 97th birthday, so at these rates
about nine in ten of them (92 % before the 97th birthday) would have died. It is a **period** table (the death
rates of 2022–2024), not a cohort table: people born in 1969 will live their later years under rates not yet known,
and lived their earlier ones under higher rates; migration is not in a life table. **The line compares lifespans,
not shares:** at that date the vehicles of 2025 are at zero, and the people born in 1969 at about nine in ten.

### 7.8 A scenario of vehicles added after 2025 (the application's chart only)

**What it is, and where it is shown.** The video adds no vehicle after 2025 (sections 7.1 to 7.7). The application's
chart « After 2025: the vehicles of 2025 that remain, and a scenario of vehicles added » (Charts tab) draws, beside
the trace of the vehicles of 2025 still registered (the table of section 7.6), a second trace: the vehicles added
after 2025 and still registered, under one stated rule. It is on that chart only: not in the video, and not on the
application's map. Wherever its numbers are shown, this fixed line is shown with them: « A scenario, not a forecast:
vehicles added each year at the average counted in 2012–2024, leaving at the model's rates. »

**Why the additions are counted net, by model-year cohort.** The SAAQ's year-end files carry no vehicle identifier:
a vehicle cannot be followed from one file to the next. A cohort can: the vehicles of one model year, counted at
each year end. For each year Y from 2012 to 2024, for the 82 together and every type of vehicle:

- **net additions (Y)** = the sum, over the model-year cohorts that are larger at the end of Y than at the end of
  Y−1, of their growth;
- **net departures (Y)** = the sum, over the cohorts that are smaller, of their fall.

Both are **floors**: inside a cohort, arrivals and departures cancel (a cohort that gained 100 vehicles and lost 30
in a year shows 70 added and none departed). A move into the 82 counts as an addition and a move out of the 82 as a
departure; a move inside the 82 counts as neither. So the additions are not sales and not first registrations: they
include used vehicles arriving and moves into the 82. The rows kept are those with a usable model year (left out: no
model year, or one below 1900; a model year above the file's year + 1): in the 82 the rows left out are 7,200 in
2011, rising to 9,648 in 2022, then 200 in 2023 and 249 in 2024, which is why the totals of the table file are
below those of section 2. A vehicle's municipality is the recorded code in 2011–2022 and the municipality's name in
the files of 2023–2024. **Nothing is counted for 2025:** there is no vehicle-by-vehicle file for that year (section
7.2).

| Year | Net additions | Net departures |
|---|---:|---:|
| 2012 | 186,303 | 158,675 |
| 2013 | 190,127 | 152,203 |
| 2014 | 189,578 | 165,575 |
| 2015 | 198,706 | 167,362 |
| 2016 | 192,278 | 156,525 |
| 2017 | 194,387 | 146,643 |
| 2018 | 195,699 | 177,924 |
| 2019 | 192,529 | 157,428 |
| 2020 | 153,747 | 128,361 |
| 2021 | 183,759 | 135,866 |
| 2022 | 160,780 | 154,328 |
| 2023 | 170,128 | 156,221 |
| 2024 | 183,101 | 187,989 |
| Mean of the thirteen years | 183,932 | |

The table file, [`tables/net_additions_departures_2012-2024.csv`](tables/net_additions_departures_2012-2024.csv),
also gives the totals at both year ends, their change, the number of cohorts that grew and shrank, and the basis of
the municipality in each year.

**The checks made on this table.**

- Net additions − net departures = the change of the total, in each of the 13 years.
- The rows kept plus the rows left out, in the 82, equal to the vehicle the sum over the 82 of this repository's
  municipal table ([`../derived/tables/vehicles_by_municipality.csv`](../derived/tables/vehicles_by_municipality.csv))
  in each of the 14 years 2011–2024. Against the column `total` of
  [`region_values_by_year_1899-2025.csv`](region_values_by_year_1899-2025.csv): equal in 2011–2023; for 2024 that
  table reads 2,559,184 and the municipal rows give 2,559,183 (its island figure is the SAAQ's published regional
  count).
- A second computation that shares no code with the first (one database query straight on the files, with its own
  join and filters): 78 cells (13 years × totals, additions, departures, cohorts that grew, cohorts that shrank)
  equal to the vehicle.
- Three sensitivities, each defined before any number was read:
  - with cohorts cut finer, by model year × vehicle group (the four groups of section 7.3, and a fifth cell for the
    vehicles to which the inference of 2023–2024 gives no type), both floors rise, as finer cells net less: in
    2012–2022 and 2024 the additions are 0.0 to 0.8 % above the table's and the departures 0.0 to 1.1 % above; in
    2023 they are 5.2 % and 5.7 % above, which measures the change of source of the files in that year more than
    vehicles;
  - the cohorts of model year Y−1 or later are 99.76 to 99.99 % of the net additions; older cohorts that grew add
    19 to 412 vehicles a year;
  - without the cohorts aged 40 or more at the end of Y, the additions are 99.77 to 99.99 % of the table's (19 to
    387 vehicles removed) and the departures 99.36 to 99.97 % (47 to 1,203 removed; the 1,203 in 2024).

**The scenario's rule.**

- **How many.** In each year from 2026 to 2066, a constant number of vehicles is added: 183,932, the mean of the
  thirteen years of the table (their sum is 2,391,122; the scenario's table writes 183932.462). A band goes from
  153,747 a year (2020, the lowest year counted) to 198,706 (2015, the highest). The band is the range of the
  counted years only: it carries no uncertainty of the departure rates.
- **Which vehicles.** The split of a year's additions by vehicle group and by age at the year end when they are
  first counted is that of the additions counted in 2012–2024, pooled, in cells of model year × vehicle group, and
  is the same every year: automobiles and light trucks 91.053 %; buses, heavy and other 4.572 %; motorcycles and
  mopeds 2.507 %; off-road vehicles 1.868 %. By age (the year − the model year): −1 (a model year one ahead of the
  year) 20.872 %; 0: 76.403 %; 1: 2.478 %; 2: 0.064 %; 3 to 39: 0.075 %; 40 or more: 0.1078 %.
- **How they leave.** By the same pooled departure rates as the vehicles of 2025 (section 7.3: by group and age,
  the transitions of 2011→2024 together; a rate set to 0 stays 0), and by the same exit at 40 years of age (section
  7.5): a vehicle is in the trace at a year end only while its age there is under 40. The additions already aged 40
  or more when counted (the 0.1078 % above) are never in the trace, so a year's 183,932 put 183,734 vehicles in the
  trace at their own year end.
- **The additions with no vehicle group.** In the files of 2023–2024, 9,852 of the 2,404,660 additions counted by
  model year × group over 2012–2024 (0.41 %: 7,757 in 2023 and 2,095 in 2024) are vehicles to which the inference
  gives no type: they are in no group and have no departure rate. They are left out of the split (the shares of the
  four groups add to 1; the number added each year is not changed). The alternative, spreading them over the four
  groups in proportion to the groups' additions at the same age, moves the trace by at most 1,847 vehicles (0.08 %)
  at any year end at the central rate. (The 2,404,660 is the pooled sum by model year × group, slightly above the
  table's 2,391,122, as finer cells net less; only its shares are used.)
- **The values.** They are computed from the rates directly and carry decimals; they are not draws of whole
  vehicles, as the dots are. At the end of 2025 no vehicle has been added after 2025: each trace starts from 0 at
  that year end, which is not a row of the table.
- **Checks.** With every rate set to zero and no exit at 40, the trace equals the number added × the years elapsed
  at every year end, for the three rates. A second program that shares no code with the first gives the same 123
  values (41 year ends × 3 rates) to within 0.0005 vehicle. For an automobile or light truck added at age 0, the
  share still registered equals that of the departure rates' own table at each age compared (5, 10, 15, 20 and 30).
  Applied to the vehicles of the end of 2025, the same rates and age rule give the model's own yearly values at
  every year end from 2025 to 2066 (2,379,084.7 at the end of 2026, as in section 7.6).

**The result.** The table
[`tables/additions_scenario_2026_2066.csv`](tables/additions_scenario_2026_2066.csv) (a copy, byte for byte, of the
table the application reads, `prep/sources/additions_scenario_2026_2066.csv` in its repository) gives, for each
year end from 2026 to 2066 and for each of the three rates, the vehicles added after 2025 and still registered.

| End of | Central (183,932 a year) | Low (153,747 a year) | High (198,706 a year) |
|---|---:|---:|---:|
| 2030 | 876,912 | 733,001 | 947,346 |
| 2040 | 2,171,201 | 1,814,881 | 2,345,593 |
| 2050 | 2,540,095 | 2,123,236 | 2,744,117 |
| 2066 | 2,677,482 | 2,238,076 | 2,892,539 |

At the central rate the trace crosses that of the vehicles of 2025 still registered between the ends of 2032 and
2033: at the end of 2032, 1,188,598 added and still registered against 1,382,508 vehicles of 2025 remaining; at the
end of 2033, 1,337,585 against 1,242,422. At the high rate the crossing is between the same two year ends; at the
low rate, between the ends of 2033 and 2034. The trace rises at every year end, by 1,624 vehicles in the last year
at the central rate.

![After 2025: the vehicles of 2025 that remain, and a scenario of vehicles added](figures/additions_scenario_en.png)

The figure ([`figures/additions_scenario_en.png`](figures/additions_scenario_en.png), with an SVG copy beside it)
is drawn by [`scripts/scenario/additions_scenario_figure.py`](scripts/scenario/additions_scenario_figure.py), which
reads only two tables of this folder: `tables/additions_scenario_2026_2066.csv` and, for the vehicles of 2025 still
registered, the column `remaining` of `tables/age40/exits_by_year.csv`. Unlike the other programs of this folder, it
runs from it.

**What it is not.**

- **It is not a forecast** of the vehicles that are added after 2025, of their number in any year, or of the size
  of the fleet. It answers one question: if the same number of vehicles were added every year as on average in
  2012–2024, and if they left at the model's rates, how many of them would still be registered at each year end.
- **The two traces are not added together.** Their sum is not drawn in the application and is not given here, in
  any table or figure.
- **The number added is held constant** because nothing in the files supports another choice for the years after
  2025; the band shows only the lowest and the highest year counted.
- **No fuel split** of the added vehicles is made: a split would be a forecast of electrification.
- **The number added is a net number** (a floor, by model-year cohort, moves into the 82 included): it is not a
  count of vehicles registered for the first time.
- **The departure rates are those of the method that failed its test** (section 7.4): fitted on 2011→2019, it
  retired vehicles too fast after 2019. In the table above, the net departures counted in 2019–2023 run from
  128,361 (2020) to 157,428 (2019), below the 183,555 vehicles that leave the model's picture in its first year
  (2026; column `leaving_total` of `tables/age40/exits_by_year.csv`); those of 2024 do not: 187,989, the highest of
  the thirteen years and the only year in which departures exceed additions (a change of the total of −4,888). The
  two are not the same measure: the counted departures are those of all the vehicles of the 82, of every age; the
  model's are those of the 2,562,510 vehicles under 40 of the end of 2025, exits at 40 included. With slower
  departures the added trace would lie higher; that was not computed.
- **2023 and 2024 come from the files released under the Act**, in which a vehicle's municipality is found from
  its name, not a recorded code. In 2023 the rows left out for want of a model year fall from 9,648 to 200: of the
  rise of 13,907 in the total kept that year, 4,459 is the rise of all the rows in the 82 and 9,448 is fewer rows
  left out, which can only raise the additions or lower the departures of 2023. These two years enter the scenario
  through the mean and through the pooled split.

## 8. Milestones « for orientation only »

In the fade-out, the markers' area shows dates set in official texts, as the posted video shows historical events:
« for orientation only », none offered as a cause of anything in the model. Under the first a line reads « The model
adds no vehicle: these dates do not change it. » Each date is shown as the fade-out reaches its year. The quotations
below were read on the official pages on December 10, 2026, as web pages (no PDF was opened). **The apostrophes in
the quotations are as the reading tool returned them and are not reliable: check each on the page.**

**2027: « REM station at Montréal-Trudeau airport expected to open »**
- Prime Minister's Office, « Prime Minister Carney opens the second phase of REM: Québec’s largest public transit
  project in 50 years », November 14, 2025, https://www.pm.gc.ca/en/node/51838 : « The Government of Canada invested
  $1.28 billion into the REM network, and another $400 million to directly connect the airport terminal to the REM
  network, so Montréal residents and visitors can get from downtown to the airport by train in just 25 minutes. » « This station is expected to open in 2027. »
- Réseau express métropolitain, « When will the REM be fully operational? », no page date,
  https://rem.info/en/travelling/travel-faq/when-will-the-rem-be-in-service : « The commissioning of the branch
  towards YUL-Aéroport-Montréal-Trudeau is scheduled in 2027. »
- Status: every official page read gives 2027 (these two and the REM's page on the airport station,
  https://rem.info/en/airport); none gives a month or season.

**2030: « Montréal's target, greenhouse gases −55 % »**
- Ville de Montréal, « Plan climat Montréal : objectif carboneutralité d’ici 2050 », « Mis à jour le 26 août 2026 »,
  https://montreal.ca/articles/plan-climat-montreal-objectif-carboneutralite-dici-2050-7613 : « Pour y arriver, nous
  devons diminuer nos émissions de GES de 55 % d’ici 2030. »
- That page states no reference year, and none is drawn. A City press release of November 16, 2023
  (https://montreal.ca/communiques-de-presse/la-ville-de-montreal-presente-lencourageant-etat-davancement-2022-de-son-plan-climat)
  puts the 55 % in the same sentence as a fall « de 32 % par rapport à 1990 » of the community's 2021 emissions; it does not say « 55 % below 1990 » in so many words.

**2031: « Blue line extension, 5 new metro stations, planned to open »**
- Government of Canada (Logement, Infrastructures et Collectivités), « Le gouvernement fédéral annonce des
  investissements dans deux projets majeurs d’infrastructure de transport en commun au Québec », 2025-03-22,
  https://www.canada.ca/fr/logement-infrastructures-collectivites/nouvelles/2025/03/le-gouvernement-federal-annonce-des-investissements-dans-deux-projets-majeurs-dinfrastructure-de-transport-en-commun-au-quebec.html ,
  under « Prolongement de la ligne bleue du métro de Montréal »: « Ce projet comprend cinq nouvelles stations de
  métro sur environ six kilomètres de tunnel, deux terminus d'autobus, un tunnel piétonnier souterrain, une liaison
  piétonnière en mezzanine, ainsi que divers éléments d'infrastructure opérationnelle. » « La mise en service de ces stations de métro est prévue pour 2031. »
- Ville de Montréal, « Secteur Langelier : un nouveau quartier prend vie », « Mis à jour le 23 octobre 2025 »,
  https://montreal.ca/articles/secteur-langelier-un-nouveau-quartier-prend-vie-99900 : « Le quartier accueillera la
  future station Madeleine-Parent du prolongement de la ligne bleue du métro, dont la mise en service est prévue en
  2031. »
- The STM's project site (https://www.projetlignebleue.info/) gives no year for the opening.

**2035: « Québec's zero-emission target for new light vehicles: 80 % (was 100 %) »**
- Gouvernement du Québec, « Norme sur les véhicules électriques : Québec adopte une approche équilibrée et
  pragmatique », June 11, 2026,
  https://www.quebec.ca/nouvelles/actualites/details/norme-sur-les-vehicules-electriques-quebec-adopte-une-approche-equilibree-et-pragmatique-71040 :
  « L'objectif actuel de 100 % de véhicules zéro émission en 2035 sera remplacé par une cible de 80 %. » and « Par
  conséquent, la vente de véhicules neufs à essence après 2035 sera toujours possible. »
- Ministère de l'Environnement, « The zero-emission vehicle (ZEV) standard », no page date,
  https://www.environnement.gouv.qc.ca/changementsclimatiques/vze/index-en.htm : « The Gouvernement du Québec has
  adopted amendments to the ZEV standard. » « The final texts will be published in the Gazette officielle du Québec on
  August 19, 2026. » (the page's future tense, read on December 10, 2026). The French page
  (https://www.environnement.gouv.qc.ca/changementsclimatiques/vze/index.htm) prints « 2035 : 80,0 % » under
  « Année modèle et pourcentage de crédits exigé ».
- Earlier: on December 16, 2024 Québec announced a regulation prohibiting, in 2035, the sale of all new light
  vehicles with a combustion engine (https://www.quebec.ca/nouvelles/actualites/details/vente-de-vehicules-legers-neufs-zero-emission-en-2035-60240 ,
  « … l'adoption d'un règlement interdisant, en 2035, la vente de tous les véhicules légers neufs à moteur à
  combustion au Québec »); on September 26, 2025: « Le gouvernement
  du Québec annonce qu'il lève l'interdiction de vendre des véhicules à essence neufs en 2035. »
  (https://www.quebec.ca/nouvelles/actualites/details/le-gouvernement-du-quebec-annonce-quil-leve-linterdiction-de-vendre-des-vehicules-a-essence-neufs-en-2035-66056).
- **Status as the official pages read showed it on December 10, 2026:** the 80 % target for 2035 adopted (the
  ministry's English page; the decree's number and date were not seen); the lifting of the 2035 prohibition
  announced, and sales of new gasoline vehicles after 2035 said to remain possible, but the repeal itself not shown
  adopted or in force on any official web page read.
- What « zero-emission » counts: Québec's target counts plug-in hybrids (the September 26, 2025 page: « combinant
  véhicules électriques et véhicules hybrides rechargeables (VHR) »), and the 80 % is a percentage of credits required by model year, not literally a share of sales. In
  the video's own classes plug-in hybrids are with the hybrids (orange), not with the battery-electric vehicles.

**2040: « Montréal's Vision Zero goal: no road deaths or serious injuries » and « Canada's target, 90 % electric
vehicle sales »**
- Ville de Montréal, « Getting around safely on foot, by bike and by car », « Last updated December 9, 2026 »,
  https://montreal.ca/en/articles/vision-zero-zero-deaths-and-serious-injuries-roads-14584 : « To improve road
  safety, Montréal is guided by the internationally recognized Vision Zero approach, which aims to eliminate
  fatalities and serious injuries caused by road collisions. »
  « The City is committed to doing everything it can to achieve this goal by 2040. »
- Government of Canada, « Canada's Net-Zero Action Agenda: Building a stronger future », page date 2026-12-03,
  https://www.canada.ca/en/environment-climate-change/services/climate-change/net-zero-action/agenda.html : « Canada
  will maintain greenhouse gas emissions standards for new light-duty vehicles at 2026 levels through the 2029 model
  year, with annual increases resuming in 2030 which will support Canada's target of achieving 75% new electric
  vehicle sales by 2035 and 90% electric vehicle sales by 2040. »
- Status: Montréal's 2040 is a commitment of the City (« s'engage » on the French page). Canada's 90 % is a policy
  goal (« target » on that page, « goal » in the Canada Gazette, Part I, of August 15, 2026,
  https://www.gazette.gc.ca/rp-pr/p1/2026/2026-08-15/html/reg2-eng.html), not a regulated requirement: the regulated
  zero-emission requirements were proposed for repeal in that Gazette (no final regulation was found in the sources
  read).

## 9. The checks

**Built into the programs** (each run stops on a failure):

- the dots by fuel class equal the targets in every municipality at every year end 2011–2025, the files of changes
  read back; the island's and Laval's class totals equal the SAAQ's published counts of 2023–2025 (the island within
  one dot a class, from rounding its 16 municipalities separately);
- the 2025 fleet equals the dots of the end of 2025, part by part and class by class;
- in the video: the number shown equals the dots drawn at every year end and on every frame of the fuel segment and
  the fade-out; no vehicle aged 40 or more at the end of 2025 is drawn after frame 4428; no dot swells after 1914;
  the map at the end of the fuel segment equals the map before it; frames 0–1963 differ from the posted ones only
  inside the « A-15 » label boxes.

**Two independent recounts**, by a separate program that shares no code with the programs that assign classes and
times of leaving:

1. **Classes and departures: 70 checks pass, one fails.** Among them: no dot living twice; the changes of class are
   the fewest the year-end counts require, they leave only classes in surplus and enter only classes in deficit;
   dots born in a year are drawn at the same chance as the others (3,819 observed against 3,793.8 expected); the times
   of change are spread evenly inside the year; the island's and Laval's totals equal the published counts; the
   times of leaving follow the model (its own expected values reproduced; departures by year against expected:
   chi-square 21.2 on 22 degrees of freedom).

   **The one failure, left as it is and stated here: Mirabel, end of 2021.** The class shares of each municipality
   are printed rounded, and Mirabel's of 2021 add to 0.99999999; the dots follow the shares rescaled to
   add to 1, the recount the shares as printed. On Mirabel's 57,669 dots the two readings give the second-largest
   remainder to different classes (a margin of 0.00054): the dots hold 808 battery-electric and 55,879 gasoline,
   diesel and other, the shares as printed give 809 and 55,878. **One dot of 57,669 is navy instead of aqua-green in
   Mirabel from the end of 2021.** Under the rescaled reading the dots equal the targets in all 1,230
   municipality-years; under the printed reading this is the only one of the 1,230 that differs, and every territory
   total stays within rounding.
2. **The vehicles aged 40 and the fade-out: 35 checks pass, none fails.** Among them: the 14,568 vehicles aged 40 or
   more are exactly those left out; every other vehicle leaves at the earlier of the model's time and its fortieth
   year; the fortieth-year times are spread evenly inside the year; the dots in the picture at every year end
   2025–2066 equal the table above; 996 remain at the end of 2065, none at the end of 2066; both lines of the strip
   reproduced.

## 10. Limits

**The record (as in the posted region video):**
- Outside the island of Montréal and Laval the municipalities themselves are counted only in 2011–2024; before 2011
  the ring's part is an estimate from counts of a larger area (55 years) or interpolated or scaled from the island
  (57 years), and its 2025 figure is an estimate.
- The shares of 2011 are carried back to the old counties of 1926–1959; nothing tests them. The whole-county figure,
  the upper end, is about 40 to 45 % above the value used in 1926–1953 (39.4 to 45.1 % in the table). Counting the towns directly would give 5.6 to 9.8 %
  less in 1926–1940.
- The ring's share of the three regions drifts (52.3 % in 2011, 54.3 % in 2024), so the share of 2003, held back to
  1998 and used for 1980–1988, is uncertain by at least that much; 1980 and 1981 are low (vehicles with no
  region in the Régie's table: 187,753 and 114,989).
- 1960–1979 and 1989–1997 are interpolated: the values carry no information on the shape of the growth in those
  years. 1955 and 1956 are licences counted by issuing office (ring 72,389 and 79,480, against 53,217 by owner's
  residence in 1957), left as printed.

**The dots:**
- One census year (2021) and one year of counts (2024) are carried back over 125 years: the early frames show
  today's geography on the buildings of the time. The split of the ring's dots by municipality equals the SAAQ's in
  2024 only (in 2011, 2016 and 2022 the municipalities differ by 2.5 to 2.8 % of the ring in all). 28 % of the
  ring's dwellings have no building outline on the map. The household model, fitted on the two islands, is
  extrapolated outside them.
- On the island the dots are shared among the 16 municipalities by postal area and dwellings, not by municipality,
  so a municipality's dots can differ from its count (Dorval: 17,584 dots against 24,285 vehicles at the end of
  2025).

**The fuel colours:**
- The files give no geography of fuel within a municipality: which dot carries a class is random; a cluster of one
  colour in a close view means nothing.
- 2011–2016 are inferred, up to six years before the inference's reference years (tested to three); about 0.5 % of
  the vehicles of those years have no inferred fuel and are in the third class.
- 2023–2025: the municipal split is inferred and adjusted to the published regional counts; the regions 14, 15 and
  16 only as wholes.
- The files show steps that are coding, not vehicles: the commercial fleet registered in Mont-Royal in 2021–2022;
  about 7,700 of Notre-Dame-de-l'Île-Perrot's vehicles apparently coded to Pincourt in the 2022 file (cause not
  established). Dots follow the counts, so classes change back there (section 4.3).
- Hydrogen vehicles are in the third class; plug-in hybrids are with the hybrids.
- The Mirabel rounding (section 9): one dot from the end of 2021.
- In the wide view the tint is slight (11.6 % of the dots not navy at the end of 2025, at an opacity near 0.03).

**The fade-out:**
- **A model, not a forecast.** It leaves out every vehicle registered after 2025; it says nothing of the size of the
  future fleet.
- **The method failed the test fixed before its use** (section 7.4): fitted on 2011→2019 it retired vehicles too
  fast after 2019. The pooled rates include those faster years; the fainter line shows the slower rates of
  2019→2024. If departures stay as slow as in 2019–2023, the dots leave earlier than the vehicles would.
- Québec's rates are applied to the 82; four groups by type, with no make, model, use or fuel; 2023–2024 types
  inferred; the rates are net of arrivals.
- The vehicles of the end of 2025 are built from the 2024 file (aged one year, plus an assumed intake), not read
  from a file of 2025.
- The age of 40 is a rule for the picture, chosen after the first results were seen; it is not a finding about the
  register, where such vehicles stay. The 14,568 vehicles aged 40 or more at the end of 2025 are left out.
- Each dot's time of leaving is a random draw (counts within 1.74 standard deviations of the model's expected values).
- The opacity is held at its 2025 value in this part, unlike the years to 2025.

**The scenario of vehicles added after 2025 (the application's chart only; section 7.8):**
- **A scenario, not a forecast.** The number added each year is held constant at the average counted in 2012–2024
  (183,932; band 153,747 to 198,706, the lowest and the highest year counted) because nothing in the files supports
  another choice; it is a net number by model-year cohort (a floor, moves into the 82 included), not a count of
  vehicles registered for the first time. No fuel split is made. The two traces of the chart are not added
  together, and their sum is given nowhere.
- The added vehicles leave at the departure rates of the method that failed its test (section 7.4). The net
  departures counted in 2019–2023 (128,361 to 157,428 a year) ran below the model's first year (183,555); those of
  2024 (187,989) did not. With slower departures the trace would lie higher.
- 2023 and 2024 come from the files released under the Act (municipality from the name; in 2023, 9,448 fewer rows
  left out for want of a model year); 0.41 % of the additions counted by vehicle group, all of 2023–2024, have no
  group and are left out of the split.

**The milestones and the last lines:**
- Dates set in plans, targets and goals, with their status as read on December 10, 2026; they can change, and the
  2035 target has. Québec's « zero-emission » counts plug-in hybrids and is a percentage of credits. Canada's 90 % is
  a goal, not a requirement. Montréal's 55 % is shown with no reference year, as on the City's page.
- The life-table line uses a period table; it compares lifespans, not shares.

## 11. Sound and signature

The video was rendered silent; its soundtrack is the video maker's own and is not described here. The video is
signed « OpenMobilityData MTL ». The closing card is the posted card, with this paragraph added: « From 2011 dot
colours show fuel: inferred from make, model and model year to 2016, recorded from 2017, adjusted to published
regional counts from 2023. After 2025 the video shows a model of how long the vehicles under 40 years of age
registered at the end of 2025 would stay registered if none were added, each leaving the picture at 40 at the
latest; it is not a forecast. », and Statistics Canada's table 13-10-0114-01 (life table, Québec, 2022–2024) added
to its sources.

## 12. Sources and files

**Sources of the figures:**
- Vehicle counts, 1899–2025: as in the posted region video (Québec, *Annuaire statistique*; Dominion Bureau of
  Statistics; Régie de l'assurance automobile du Québec; Société de l'assurance automobile du Québec: open data
  2011–2022, CC BY 4.0, and the tables released under the Act for 2023–2025, file 03.06.35334).
- Fuel: the SAAQ's open data, field TYP_CARBU, and its documentation (`vehicules-circulation-documentation.pdf`);
  the published tables of 2023–2025 (file 03.06.35334).
- The 82: Institut de la statistique du Québec, geographic code of July 31, 2025. Their outlines: Statistics
  Canada, 2021 Census, census subdivision boundary file (`lcsd000a21a_e`), the 82 kept by their codes (corrected
  December 13, 2026: this page first called them « the Institut's outlines »).
- Buildings: Ville de Montréal, property assessment roll (open data); Québec, ministère des Affaires municipales et
  de l'Habitation, « Rôles d'évaluation foncière du Québec géoréférencés », 2026 (Données Québec, CC BY 4.0).
- Households: Statistics Canada, 2021 Census. Postal areas: DMTI Spatial, CanMap Postal Code Suite, under licence,
  not redistributed.
- Path, map and building outlines: © OpenStreetMap contributors (ODbL), Geofabrik's Québec extract of November 11,
  2026; checked against the Ville de Montréal's géobase; borough outlines: Ville de Montréal, « Limites
  administratives de l'agglomération de Montréal ».
- Life table: Statistics Canada, table 13-10-0114-01,
  https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1310011401 (Quebec; Both sexes; Number of survivors at age
  x).
- Milestones: the official pages named in section 8.

**Files of this folder that hold every figure on this page** (paths relative to this folder; the working documents
that are not published are named as such):

| File | What it gives here |
|---|---|
| not published: the protocol of this version (a working document) | the protocol and every ruling (sections 0–29): classes, rules, the fade-out's design, the timeline, the age-40 rule, the 2022 file's figures on vehicles aged 40 or more (section 19), the Mirabel ruling (section 29) |
| not published: the specification of this version (a working document) | the specification of this version |
| [`region_values_by_year_1899-2025.csv`](region_values_by_year_1899-2025.csv), [`ring_values_by_year_1899-2025.csv`](ring_values_by_year_1899-2025.csv), [`tables/values/`](tables/values/), [`tables/readings/`](tables/readings/), [`tables/video/`](tables/video/), [`density_check/`](density_check/); programs `scripts/values/ring_values.py` and `scripts/video/`; not published: the protocol of the posted region video and its working reports | the record of section 2 (rules, statuses, values, limits) and the ring's dots (section 3) |
| not published: the protocol of the video of the island alone (a working document); that video's method page: [`../video-cars-in-montreal-1899-2025/README.md`](../video-cars-in-montreal-1899-2025/README.md) | the posted timeline's pace and the 3-second hold on the first automobile |
| [`tables/fuel/`](tables/fuel/): `fuel_class_by_municipality_2011_2025.csv`, `fuel_class_totals_by_part.csv`, `fuel_fit_by_region_2023_2025.csv`, `fuel_adjustment_factors_2023_2025.csv`; program `scripts/enhanced/fuel/fuel_classes.py`; not published: the working report | the class shares by municipality and year with their status; the inference levels; the adjustments; the join tests; the 2017 file's oldest model years |
| [`tables/colour/`](tables/colour/): `classes_by_year_check_v2.csv`, `changes_by_year_v2.csv`, `island_fit_2023_2025_v2.csv` and the tables of the model's times of leaving; programs in `scripts/enhanced/colour/`; not published: the two working reports | the classes of the dots (version 2), the island's refit, the changes and reversals, the colour-vision simulation, the fade-out stills' figures |
| [`tables/lifespan/`](tables/lifespan/): `holdout_2019_to_2024.csv`, `holdout_diagnostics.csv`, `diagnostic_hazards_by_transition.csv`, `group_mapping.csv`, and `L_report_tables.md` (the tables of the working report); program `scripts/enhanced/lifespan/lifespan_model.py`; not published: the working report | the groups, the test and its failure, the diagnostics |
| `tables/lifespan/hazards_by_group_age_2011-2024.csv`, `tables/lifespan/hazards_by_group_age_2019-2024.csv`, `tables/lifespan/survival_key_ages.csv` | the departure rates used and the 13-year and 21-year figures |
| `tables/lifespan/fleet_2025_by_municipality.csv`, `tables/lifespan/fleet_2025_class_targets.csv`, and `tables/lifespan/L_report_phase2_tables.md` (the tables of the working report); program `scripts/enhanced/lifespan/fleet_2025.py`; not published: the working report | the vehicles of the end of 2025 |
| [`tables/age40/`](tables/age40/): `exits_by_year.csv`, `expected_lines.csv`; program `scripts/enhanced/age40/age40_exits.py`; not published: the working report | the age-40 rule applied; the table of section 7.6; the strip's two lines |
| [`tables/path/`](tables/path/): `path_legs.csv`, `path_corners.csv`, `camera_plan.csv`, `names_along_path.csv`; program `scripts/enhanced/path/build_path.py`; not published: the working report | the path, its legs, the pace and the names |
| [`recount/R_report.md`](recount/R_report.md), [`recount/R_report_age40.md`](recount/R_report_age40.md) (with their CSV files and programs, in [`recount/`](recount/)) | the two independent recounts and the Mirabel finding |
| [`tables/milestones/W2_report.md`](tables/milestones/W2_report.md) | the milestones' quotations, pages, dates and statuses (the « ASSEMBLED » marks) |
| [`tables/milestones/life_table_reading_2026-12-10.md`](tables/milestones/life_table_reading_2026-12-10.md) | the life-table figures |
| `scripts/enhanced/render/strings_enhanced_en.py` | every new text on the frames |
| [`tables/render/`](tables/render/): `frame_plan.csv`, `render_log_master.txt`, `checksums_master_v4.txt` (and the renderer's other tables, with `checksums_master_v3.txt` of the previous master); program `scripts/enhanced/render/build_video_region_enhanced.py`; not published: the working report | the parts and frames, the renderer's checks, the fuel segment, the bar chart, the Mirabel hold's offset, the master v4 (SHA-256 3d5ba273…) |
| [`tables/net_additions_departures_2012-2024.csv`](tables/net_additions_departures_2012-2024.csv); not published: the working report and its programs (they read the SAAQ's vehicle files) | the net additions and departures by model-year cohort, 2012–2024 (section 7.8), their checks and sensitivities |
| [`tables/additions_scenario_2026_2066.csv`](tables/additions_scenario_2026_2066.csv), a copy, byte for byte, of `prep/sources/additions_scenario_2026_2066.csv` in the application's repository (https://github.com/OpenMobilityData/Greater-Montreal-vehicles); not published: the working report and its programs | the scenario of vehicles added after 2025 (section 7.8): the three rates and the vehicles still registered at each year end; the split, the additions with no group, the checks |
| [`figures/additions_scenario_en.png`](figures/additions_scenario_en.png), [`figures/additions_scenario_en.svg`](figures/additions_scenario_en.svg); program [`scripts/scenario/additions_scenario_figure.py`](scripts/scenario/additions_scenario_figure.py), which reads only the table above and `tables/age40/exits_by_year.csv` | the figure of section 7.8 |

Not in any repository: the dots file and every layer of building or lot coordinates, the files of classes and times
of leaving (`dot_class_events_v2.parquet`, `dot_retirements.parquet`, `dot_exits_age40.parquet`), and the SAAQ's
vehicle files (working folders outside the repository).

The video is an illustration; an interpolated value is a model, not a count and never a forecast; the part after
2025 is a model of the vehicles registered at the end of 2025, not a forecast of the fleet.
