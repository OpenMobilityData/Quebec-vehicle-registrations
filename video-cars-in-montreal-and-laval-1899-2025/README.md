# The video « Cars in Montréal and Laval, 1899–2025 »: what it shows and how it was made

A video of 1 minute 42 seconds: one dot for every motor vehicle registered on the island of Montréal and in Laval,
year by year from 1899 to 2025, in one fixed view that holds both islands, followed by the closer view of the
video of the island alone (the borough of Côte-des-Neiges–Notre-Dame-de-Grâce and a pan toward downtown).
English title « Cars in Montréal and Laval, 1899–2025 »; French title « L'automobile à Montréal et à Laval,
1899–2025 ».

- Video links: to be added when posted

This page describes the number shown each year and the placement of the dots. It is the companion of the page of
the video of the island alone,
[`video-cars-in-montreal-1899-2025/`](../video-cars-in-montreal-1899-2025/README.md), which this video extends:
what is not restated here is as there. The island's counts, their sources and the tests made on them are
documented in [`history/README.md`](../history/README.md). The tables of the value shown each year are
[`two_islands_values_by_year_1899-2025.csv`](two_islands_values_by_year_1899-2025.csv) (the island, Laval, the
total and its status) and [`laval_values_by_year_1899-2025.csv`](laval_values_by_year_1899-2025.csv) (Laval, with
the rule, the status and the source of each year); every figure found for Laval, by kind and source, is in
[`tables/laval_counts_by_kind.csv`](tables/laval_counts_by_kind.csv). That table is the full one (292 rows); the
note of this repository draws its two charts of Laval and of the island of Montréal and Laval from a subset of it
(157 rows, the totals of all vehicles and the rows they are made from:
[`derived/tables/history_laval_series.csv`](../derived/tables/history_laval_series.csv), described in
[`history/README.md`](../history/README.md)); the values are the same in both.

**In short: the number is a published count where one was found and an interpolation between counts elsewhere,
for each of the two parts; the position of each dot is an illustration, not an observation.**

Wherever the two are added, the figure is labelled « the island of Montréal and Laval ». They are separate
columns in every table.

## 1. The number shown each year

The figures are counts of registered motor vehicles of every kind, at the end of the year. The number shown is
the island's value plus Laval's value, except in 1943–1946 (below). The largest total is 1,315,523 (end of 2022);
the total at the end of 2025 is 1,306,141 (the island 995,692, Laval 310,449).

**The island's part** is the value of the video of the island alone, year for year
([its page](../video-cars-in-montreal-1899-2025/README.md), section 1): a published count in 78 of the 127 years,
an interpolated value in the other 49.

**Laval's part.** A count as printed in 65 of the 127 years, a model in the other 62. The counts are of several
kinds, on territories that the sources name differently, and are not one continuous series:

| Years | Laval's value | Status | Years |
|---|---|---|---:|
| 1899–1925 | the island's value of the year × Laval's share of 1926 (1,307 ÷ 46,812), rounded (0 until 1903, 1,136 in 1925) | a model | 27 |
| 1926–1928 | the sum of the row of the **county of Laval** and of the towns printed apart, in Québec's *Annuaire statistique* (1,307; 1,380; 1,853) | sum of published rows | 3 |
| 1929–1940 | the same sum, from the rows of the federal reports (1,756 in 1929; 2,701 in 1940) | sum of published rows | 12 |
| 1941–1942 | the row « **Ile-Jésus** » of the federal reports (3,267; 2,515) | published count | 2 |
| 1943–1946 | **the total shown is the row « Iles-de-Montréal & Jésus »**, one printed row for the two islands (the island's value in the video of the island alone is that row): nothing is added for Laval. For the dots only, Laval's part is an interpolation between 1942 and 1947 (2,533; 2,587; 2,680; 2,818) and the island's part is the total less it | published count (the two islands together); the split is a model | 4 |
| 1947–1953, 1955 | the row of the **county of Laval**, licences counted by issuing office (3,007 in 1947; 7,381 in 1953; 15,246 in 1955); the island's rows of those years are of the same kind | published count | 8 |
| 1954, 1956 | interpolated (10,886; 14,980) | a model | 2 |
| 1957–1959 | the row of the **county of Laval**, by owner's residence (14,719; 18,873; 22,226) | published count | 3 |
| 1960–1979 | interpolated (24,882 in 1960; 102,082 in 1979) | a model | 20 |
| 1980–1988 | the Régie de l'assurance automobile du Québec's total of vehicles in circulation, « Région de résidence : LAVAL » (112,119 in 1980; 172,194 in 1988) | published count | 9 |
| 1989–1997 | interpolated between 1988 and 1998 (175,784 in 1989; 194,389 in 1997); the federal rows of 1992–1998 are another measure and are not used | a model | 9 |
| 1998–2025 | the SAAQ's vehicles in circulation, **administrative region of Laval (13)** (197,492 in 1998; 310,449 in 2025) | published count | 28 |

For the years marked « a model » no count of registered vehicles for Laval, of a kind used here, was found in the
sources read (which is not a statement that none exists). From 1926 the interpolation is the island's rule applied
to Laval's own counts: a shape-preserving piecewise cubic curve on the logarithm between the neighbouring counts.
Before 1926 no figure for Laval was found in the sources read, and the island's own value is multiplied by Laval's
share of 1926; no date is given for a first automobile or a first registered vehicle in Laval.

**The territory, as each source names it.** The yearbook and the federal reports print a *county of Laval* (the
yearbook's county table is « à l'exception des cités et villes », so the towns are printed apart and added here);
the federal reports of 1941–1942 print a row « Ile-Jésus »; the Régie prints a region of residence, Laval; the
SAAQ prints the administrative region of Laval (13). Only for the SAAQ's files of 2011–2024 do the files show that
the units are the same rows (the region, the regional county municipality and the municipality of Laval:
[`tables/laval_territory_check.txt`](tables/laval_territory_check.txt)). That the county of Laval was Île Jésus,
and that the towns added to it (Laval-des-Rapides, Laval-sur-le-Lac, Sainte-Rose; Plage Laval in 1939 and 1940)
are on Île Jésus, is taken from general knowledge and was not verified against a document.

**The status of a year in the video.** The line of text under the number says one of three things:

- « published count »: both parts are counts (or the one printed row of 1943–1946), or one part is a model that
  is under 5 % of the total shown; the text then names it (« published count; Laval's part (3 %) is a model »);
- « published count and interpolated value »: one part is a count and the other a model of 5 % of the total or more;
- « interpolated value (no count found in the sources read) »: both parts are models.

By this rule 77 years are « published count » (in 11 of them, 1915–1925, Laval's part is the model: 2.7 % of the
total, shown as 3 %), 4 are « published count and interpolated value » (1939, 1940 and 1942, where the island's
part is the model, about 97 % of the total; 1956, where Laval's part is the model, 5.21 % of the total) and 46
are « interpolated value » (1899–1914, 1954, 1960–1979, 1989–1997). On the strip at the bottom of the frame the
line is solid in the 77 years and dashed in the 50 others (legend: « dashed: interpolated value, in whole or in
part »). The share is computed for each year and is in the table (`modelled_part`, `modelled_share_pct`).

**What the interpolation is not.** It is a model, not a count, and nothing is drawn after 2025: it is never a
forecast. In 1960–1979 twenty modelled years lie between 22,226 (1959) and 112,119 (1980), the years of Laval's
fastest growth: the values carry no information on the shape of that growth. The rise from 172,194 (1988, the
Régie) to 197,492 (1998, the SAAQ) joins two totals that are not of the same kind.

**Left as the sources print them.** Laval's value falls from 3,267 (1941) to 2,515 (1942); it doubles between
1953 (7,381) and 1955 (15,246), rows by issuing office, and the row by owner's residence of 1957 is lower
(14,719). Neither is smoothed.

## 2. Where the dots are

Each dot stands for one registered vehicle. **Its position is illustrative.** A registration gives a vehicle's
place as its owner's address (for a business, a head office or a branch), not where the vehicle is kept, driven
or parked, and the open data give no address at all. The dots are placed by a model, in three pools: the
municipality of Montréal, the fifteen other municipalities of the island, and Laval.

**The island's dots are those of the video of the island alone**, position for position
([its page](../video-cars-in-montreal-1899-2025/README.md), section 2), with one difference: at the ends of
1943–1946, where the number shown is one row for the two islands, Laval's modelled part (2,533; 2,587; 2,680;
2,818 dots) is taken out of the island's dots, at random among the dots living from the end of 1942 to the end of
1947, and put back during 1947 at the same positions. At every other year end the island's living dots are
exactly those of that video.

**Laval's dots** follow the same scheme on another source of buildings:

1. **Buildings.** The units of Québec's georeferenced property assessment roll of 2026 for the municipality of
   Laval (ministère des Affaires municipales et de l'Habitation, CC BY 4.0): 154,876 units, each recorded as one
   point; 130,482 of them hold dwellings (190,380 dwellings). A unit is used from its year of construction on.
   Buildings since demolished are absent, and a rebuilt lot carries its newer year.
2. **How many dots a residence receives.** Its number of dwellings multiplied by the modelled number of
   automobiles per household of its census dissemination area: the model of the island's video (18 of the 114
   postal areas it is fitted on are in Laval).
3. **Postal areas.** The weights are scaled so that, at the end of 2024, the dots in each postal area are in
   proportion to the SAAQ's count of vehicles registered in Laval with that postal area, and Laval's total equals
   its count (308,593; 307,303 of them in the 19 postal areas beginning H7:
   [`tables/saaq_2024_laval_by_fsa.csv`](tables/saaq_2024_laval_by_fsa.csv)).
4. **Business vehicles.** Where a postal area has more registrations than its households account for, the excess
   is placed on non-residential units, inside the outline of the nearest building of the map (3.02 % of Laval's
   dots at the end of 2024).
5. **Position.** A residence's dots are placed at random within 25 metres of the outline of the building of the
   map nearest the unit's point (the island's dots lie within 25 metres of a lot), on land; within 25 metres of
   the point itself for the 349 residential units with no outline within 50 metres. A dot keeps its position while
   it exists. Two other rules were tried first and set aside: every dot within 25 metres of the unit's point
   (condominium buildings recorded on one point became solid discs: up to 29 living dots within 2 metres of one
   another) and every dot inside the outline itself (up to 64); with the rule used the largest number is 13.
6. **Earlier years.** As for the island: the pattern of 2024 is carried back among the buildings that existed in
   each year, and Laval's total follows Laval's own value of the year.

**Checks.** The placement program asserts, on the file the video is drawn from: for each of the three pools, the
number of living dots equal to the value at every one of the 127 year ends; no dot outside the land; no two of
Laval's dots at one stored position. A recount by a separate program that shares no code with the one that
places the dots ([`density_check/`](density_check/D_report_two_islands.md)) found: the totals equal at the 127
year ends; the island's dots identical to those of the video of the island alone except the 2,818 dots absent at
the year ends of 1943–1946 and back in 1947 at the same positions; at the end of 2024, Laval's dots within 0.5 %
of the SAAQ's count in each of its 19 postal areas (237 dots, 0.08 %, would have to change area); no dot of Laval
outside Laval's census outline; at most 13 of Laval's living dots within 2 metres of one another. Not checked by
that recount: the building outlines, the frames, Laval's shoreline.

**Limits.** One census year (2021) and one year of counts by postal area (2024) are carried back over 125 years:
the early frames show today's geography of car ownership on the buildings of the time, not the geography of the
time. The provincial roll records a building as one point, so the dots of a large apartment or condominium
complex stay a dense patch (seven building outlines, with their 25 metres, hold 1.9 % of Laval's dots at under 10 m² a dot; the densest cell of
100 metres holds 1,245 dots). In the 1930s and 1940s, when Laval has a few thousand dots, a sixth to a quarter of
them are removed and placed again in a decade as the buildings in use change. The household model predicts
registered automobiles, not vehicles in use. Within a postal area the placement follows a model, not data. The
close view shows a density of dots, never a count of parked cars.

## 3. The rest of the picture

- **The fixed view** is 93.4 km wide and holds both islands; the map is turned 34° as in the video of the island
  alone, whose view was 71.4 km wide, so the island of Montréal is drawn smaller here. Laval is drawn with its
  outline only; the island keeps its municipal limits.
- **Historical events** (the 33 of the video of the island alone, mostly Montréal's) are shown for orientation
  only; none is offered as a cause of anything in the curve. The line on the first automobile (November 21, 1899)
  is Montréal's.
- **The close view** is the island video's (3.4 km wide, the same map, dots and names); no dot of Laval is in
  it. There is no close view of Laval in the video.
- **Opacity.** One dot is one vehicle throughout; above 20,000 vehicles the dots are drawn progressively more
  transparent (to 0.12 at the largest total, 1,315,523), and fully opaque again in the close view.
- **Length.** 3,075 frames in the eleven parts of the video of the island alone (the same timeline), silent.

## 4. Limits and open points of Laval's record

- **1943–1946:** the federal reports print one row for the two islands; no separate figure for either was found
  in the sources read. The split used for the dots is a model.
- **1947–1953 and 1955:** the rows are licences counted by issuing office, not vehicles by their owner's
  residence. They are used as the island's rows of the same years are; for Laval the effect is visible (15,246 in
  1955, 14,719 by residence in 1957).
- **1926–1940:** the value is a sum made here of a county row and of towns printed apart; that these towns are on
  Île Jésus, and that the county of Laval was Île Jésus, was not verified against a document. A row
  « Laval-de-Montréal » of the same tables is in no sum for Laval.
- **Trailers** are included in some early rows and are not removed: the federal column of 1936 is headed « Motor
  Vehicles and Trailers », the totals of 1939 and 1940 include trailers, and so do the rows « Ile-Jésus » of 1941
  (127 trailers) and 1942 (78).
- **1928, Laval-des-Rapides:** the yearbook prints 273 and the federal page of the same year 271. The sum used
  (1,853) takes the yearbook's figure; with the other it would be 1,851.
- **Readings.** The yearbook's rows of the towns of 1926–1928 and the federal rows of 1996–1998 were read on the
  page image in one reading pass and not read a second time independently; the yearbook's row of the county of
  Laval for 1926, 1927 and 1928 (1,114; 1,153; 1,324) was read a second time, independently, on December 9, 2026,
  and is the same; the yearbook's county rows of 1929–1936 equal the
  federal pages' (those of 1937 and 1938 are lower by 60 and 68). The status of each reading is in the column
  `how_read` of [`tables/laval_counts_by_kind.csv`](tables/laval_counts_by_kind.csv), and the tests are in
  [`tables/laval_tests.txt`](tables/laval_tests.txt).
- **Nothing found in the sources read** for Laval, of any kind: 1899–1925, 1954, 1956, 1960–1979 (for 1977 only a
  row of registrations issued at an office in an electoral county of that name) and 1989–1991. For 1992–1997 the
  federal rows exist but are another measure (road vehicles of four wheels or more: in 1998 the federal row,
  185,169, equals the same sum made from the SAAQ's table, against 197,492 for all vehicles) and are not used.
  The year-by-year list is [`tables/laval_coverage_by_year.csv`](tables/laval_coverage_by_year.csv).

## 5. Sources and credits

- Vehicle counts, the island: as in the video of the island alone; see [`history/README.md`](../history/README.md).
- Vehicle counts, Laval: Québec, *Annuaire statistique* (data of 1926–1928); Dominion Bureau of Statistics, *The
  Highway and the Motor Vehicle in Canada* (1929–1942) and *The Motor Vehicle* (1947–1959); Régie de l'assurance
  automobile du Québec, *Statistiques du parc des véhicules routiers au Québec, 1970-1988* (1990), Tableau 32;
  Société de l'assurance automobile du Québec, the yearly « Bilan » (editions of 2003, 2007 and 2011, for
  1998–2010), open data (2011–2022, CC BY 4.0) and tables released under the Act (2023–2025; this repository's
  [`saaq-released-tables-03.06.35334/`](../saaq-released-tables-03.06.35334/README.md)). Not used for the value
  but in the table: Statistics Canada, *Road Motor Vehicles, Registrations* (1992–1998). Table, page and how each
  figure was read: [`tables/laval_counts_by_kind.csv`](tables/laval_counts_by_kind.csv).
- Buildings, the island: Ville de Montréal, property assessment roll (open data).
- Buildings, Laval: Québec, ministère des Affaires municipales et de l'Habitation, « Rôles d'évaluation foncière
  du Québec géoréférencés », 2026 (Données Québec, CC BY 4.0).
- Households and Laval's outline: Statistics Canada, 2021 Census of Population (profile and boundary files).
- Postal areas: boundaries from DMTI Spatial's CanMap Postal Code Suite, used under licence and not redistributed.
- Map, building outlines and shoreline: © OpenStreetMap contributors (ODbL).

## 6. Programs

The programs that compute the numbers, place the dots, draw the video and write its draft « rain » tracks are in
[`scripts/`](scripts/); the independent recount is in [`density_check/`](density_check/). **The dots file and every
layer derived from building or lot coordinates are not in this repository:** the programs write them into a
working folder outside it (`VLR_CACHE2`). The programs read the tables and some modules of the companion folder,
and the island's dots file and land layer, which the companion folder's programs write (`VLR_CACHE`).

| Program | What it does | Inputs | Run |
|---|---|---|---|
| `scripts/paths.py` | Names every location the programs use: environment variables with defaults relative to the repository; a missing input stops the run naming the variable to set. | — | (imported) |
| `scripts/interpolate_laval.py` | Laval's value each year and the total of the island of Montréal and Laval, with the status of each part. Reproduces the two tables of values; draws three charts. | `tables/laval_counts_by_kind.csv`, the companion folder's `island_values_by_year_1899-2025.csv` | `python scripts/interpolate_laval.py` |
| `scripts/place_dots_two_islands.py` | Places the dots (section 2): the island's dots read from the island's file, with the subset of 1943–1946; Laval's dots on the provincial roll; writes the dots file, Laval's land layer and four tables of figures. `--rule-point-disc` and `--rule-inside-outline` run the two rules set aside (other files). | `VLR_CACHE` (the island's dots file and land layer), `VLR_QC_ROLL`, `VLR_CENSUS_DA`, `VLR_FSA_POLYGONS`, `VLR_OSM`, `VLR_CORRIDOR_REPO`, the table of values, `tables/saaq_2024_laval_by_fsa.csv`, the companion folder's `tables/dots_by_year_check.csv` | `python scripts/place_dots_two_islands.py` |
| `scripts/recount_two_islands.py` | A short recount of the dots file (totals, land, Laval by postal area, piles) that shares no code with the placement; writes `tables/recount_laval_fsa_by_point.csv`. | dots file, land layers, `VLR_FSA_POLYGONS`, tables | `python scripts/recount_two_islands.py` |
| `scripts/render_stills.py` | Draws one frame (map, dots, header, label, strip) and checks that every text is drawn inside the picture and that the header's texts do not overlap. | dots file, land layers, table of values, `tables/dots_by_year_check_two_islands.csv`, `VLR_LIMADMIN`, `VLR_OSM` | (imported) |
| `scripts/underlay.py`, `scripts/video_helpers.py` | The map under the dots in the close view; view window, pool of processes drawing frames, encoding with ffmpeg. Copies of the companion folder's files, unchanged. | `VLR_OSM`; ffmpeg, ffprobe | (imported) |
| `scripts/strings_fr.py` | The French texts and French number format. | — | (imported) |
| `scripts/build_video_A3.py` | Draws the 3,075 frames and encodes the video (English, or French with `--lang=fr`; 960 × 540, or 1920 × 1080 with `--master`); stills with `--marker-stills`, `--opening-stills`, `--ref-set=<folder>`. Asserts at each run: the eleven parts; living dots = number shown at the 127 year ends; every text inside the picture; no dot of Laval in the close view; and, if the island video's reference frames are in `<VLR_OUT>/island_ref_en` (or `_fr`), the close view's map equal to them. | dots file, table of values, `VLR_LIMADMIN`, `VLR_OSM`, ffmpeg | `python scripts/build_video_A3.py [--lang=fr] [--master]` |
| `scripts/music/rain_track_two_islands.py` | The « rain » tracks (a note for each new dot, 1899–1914), by the rules of the companion folder's programs, in D minor pentatonic, each variant as seven tracks by the dot's horizontal position and as one track. Drafts: nobody had listened to them when they were written. | dots file, land layers, the companion folder's `scripts/music/` | `python scripts/music/rain_track_two_islands.py` |
| `density_check/density_check_two_islands.py` | The independent recount (it shares no code with `scripts/`), with its report `D_report_two_islands.md` and three tables of figures. | dots files, `VLR_QC_ROLL`, `VLR_CENSUS_DA`, `VLR_FSA_POLYGONS`, tables | `python density_check/density_check_two_islands.py` |

**Tables** ([`tables/`](tables/)):

- `laval_counts_by_kind.csv`: every figure found for Laval (292 rows: year, kind, value, what is counted, the
  territory as printed, source, how read, note). It was assembled from published sources read on the page, in the
  text layer of the publications or computed from the SAAQ's files; those sources are not in this repository and
  no program here reads them. `laval_tests.txt` and `laval_territory_check.txt` were written when it was
  assembled; `laval_coverage_by_year.csv` lists, year by year, the kinds with a figure and the kind used.
- `saaq_2024_laval_by_fsa.csv`: the SAAQ's 2024 count of vehicles registered in Laval by postal area (figures
  only; the 127 postal areas that hold no unit of Laval's roll are one row, 1,276 vehicles).
- Written by `place_dots_two_islands.py`: `dots_by_year_check_two_islands.csv` (targets and living dots of the
  three pools at each year end), `placement_laval_fsa_check.csv`, `placement_laval_by_year.csv`,
  `crowded_outlines_ten_worst.csv` (figures only, no position). Written by `recount_two_islands.py`:
  `recount_laval_fsa_by_point.csv`.
- `strings_two_islands_en_fr.csv`: the texts that differ from the video of the island alone, in English and
  French (the others are in the companion folder's `tables/strings_en_fr.csv`).

**External inputs** (none is in this repository; set the variable or put the file at its default place, see
`scripts/paths.py`; the defaults are those of the companion folder):

| Variable | Input | Source |
|---|---|---|
| `VLR_QC_ROLL` | « Rôles d'évaluation foncière du Québec géoréférencés », 2026, the GeoPackage (`Role_2026_2.gpkg`) | Québec, ministère des Affaires municipales et de l'Habitation; Données Québec, CC BY 4.0 |
| `VLR_LIMADMIN` | « Limites administratives de l'agglomération de Montréal » (`limadmin.json`) | Ville de Montréal, open data |
| `VLR_CENSUS_DA` | Dissemination-area boundary file, 2021 (`lda_000a21a_e.shp`) | Statistics Canada |
| `VLR_FSA_POLYGONS` | Forward sortation area polygons (`ForwardSortationAreasRegion.shp`) | DMTI Spatial, CanMap Postal Code Suite: licensed, not redistributed |
| `VLR_OSM` | OpenStreetMap extract for Québec (`quebec-latest.osm.pbf`) | Geofabrik; © OpenStreetMap contributors (ODbL) |
| `VLR_CORRIDOR_REPO` | The household model and its tables | [OpenMobilityData/Terrebonne-open-sources](https://github.com/OpenMobilityData/Terrebonne-open-sources/tree/main/2026-terrebonne-corridor-vehicles-and-curb) |
| `VLR_CACHE` | The working folder of the companion folder's programs: the island's dots file and land layer (read here, never written) | written by [`../video-cars-in-montreal-1899-2025/scripts/`](../video-cars-in-montreal-1899-2025/scripts/) |
| — | The SAAQ's vehicle files behind `tables/saaq_2024_laval_by_fsa.csv` and Laval's counts of 2011–2024 | described in this repository's main [`README.md`](../README.md) |
| `VLR_CACHE2`, `VLR_OUT` | Working folders written by the programs (layers and the dots file; frames, videos, stills, charts, MIDI files) | — |

Python packages and their versions: [`requirements.txt`](requirements.txt). The video is encoded with **ffmpeg**
(`ffmpeg` and `ffprobe` on the PATH).

**Run order.** (1) The companion folder's programs, to its dots file (its run order, steps 1 to 3). (2)
`interpolate_laval.py` (optional: the tables are in this folder). (3) `place_dots_two_islands.py` (seed 20261208:
the same inputs give the same file). (4) `recount_two_islands.py`. (5) `build_video_A3.py`, in each language and
size. (6) `music/rain_track_two_islands.py`. (7) `density_check/density_check_two_islands.py`.

**Reproduction (December 9, 2026).** Run from this folder against the external inputs, the programs gave: the two
tables of values as they are here; a dots file identical, byte for byte, to the one the video is drawn from (the
roll's units, Laval's land layer and the building outlines rebuilt from their sources), and the same tables; the
same tables from the two recounts; the same four MIDI files; full-size frames (the opening, the closing card, two
year frames and the borough hold in English; the opening, the closing card and the borough hold in French)
identical, pixel for pixel, to frames kept from the run that produced the video. The encoded video is not the same
file from one run to the next: of the 3,075 frames of a 960 × 540 English run, the first 2,239 (the opening and
all the years) and the last 120 (the closing card) decode to the same pictures as the video's file, and the
frames of the zoom, the pan and the holds between them differ slightly; two runs of the same program differ from
each other in the same frames and by the same amount.

The video is an illustration; an interpolated value is a model, not a count and never a forecast.
