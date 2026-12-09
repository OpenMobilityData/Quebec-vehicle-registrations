# The video « Cars in Montréal, 1899–2025 »: what it shows and how it was made

A video of 1 minute 42 seconds: one dot for every motor vehicle registered on the island of Montréal, year by
year from 1899 to 2025, followed by a closer view of the borough of Côte-des-Neiges–Notre-Dame-de-Grâce and a pan
toward downtown.

- English: https://youtu.be/Vk04KqN-v5g (posted December 8, 2026 as « Mapping Montreal Vehicle Registrations from 1899 to 2025 »)
- French (« L'automobile à Montréal, 1899–2025 »): https://youtu.be/F7ctqrdCb18 (posted December 8, 2026 as « Cartographie de la répartition des immatriculations d'autos à Montréal, de 1899 à 2025 »)

This page describes the number shown each year and the placement of the dots. The counts themselves, their
sources and the tests made on them are documented in [`history/README.md`](../history/README.md); the table of
the value shown each year is [`island_values_by_year_1899-2025.csv`](island_values_by_year_1899-2025.csv).

**In short: the number is a published count where one was found and an interpolation between counts elsewhere;
the position of each dot is an illustration, not an observation.**

## 1. The number shown each year

The figures are counts of registered motor vehicles of every kind (automobiles, trucks, motorcycles and others)
for the island of Montréal, at the end of the year.

**Published counts: 78 of the 127 years.** They are of several kinds and are not one continuous series; the
column `kind_of_count` of the table names the kind for each year.

| Years | Kind of count (as named in the table) | Years with a count |
|---|---|---:|
| 1915–1938 | registrations by owner's place | 24 |
| 1941–1956 (none for 1942 and 1954) | county rows | 14 |
| 1957–1959 | by owner's address | 3 |
| 1980–1988 | Régie, vehicles in circulation (the Régie de l'assurance automobile du Québec) | 9 |
| 1998–2025 | SAAQ, vehicles in circulation | 28 |

The largest count is 1,007,274 (end of 2021); the count at the end of 2025 is 995,692.

Two things to know about the middle of the record, both stated row by row in the table of the long record
([`history_long_record.csv`](../derived/tables/history_long_record.csv)): the figures of 1943–1946 are a row the
federal reports print for the two islands together (« Iles-de-Montréal & Jésus »), so they include Île Jésus
(Laval); and the figures of 1947–1956 are licences counted by issuing office in the counties of the island, not by
the owner's residence.

**Interpolated values: the other 49 years.** For these years no count of registered vehicles for the island was
found in the sources read (which is not a statement that none exists). The value shown is a model, not a count:

- 1939–1940, 1942, 1954, 1960–1979 and 1989–1997 (33 years): an interpolation between the neighbouring counts (a
  shape-preserving piecewise cubic curve on the logarithm of the count). For some of these years a figure of
  another kind exists (for example registrations issued during the year); it is not used.
- 1907–1914 (8 years): the City of Montréal's own count of the year multiplied by the ratio of the island to the
  City in 1915.
- 1899–1906 (8 years): a straight line on the logarithm from one automobile on November 21, 1899 to the value of
  1907. The starting point is a newspaper report, not a registration: *La Patrie* of November 22, 1899 reported
  that « le premier automobile » had passed through the main streets the day before. No date is given here for a
  first registered vehicle.

**What the interpolation is not.** It is not a count, and nothing is drawn after 2025: it is never a forecast. It
was chosen after two fits of a logistic growth curve had been run and set aside (the counts do not follow one).
Where the gap is long the choice of curve matters: in 1960–1979 five candidate forms differed by up to about 350,000
vehicles (in 1970), and the one used is the lowest of them (that comparison is not reproduced by the programs
here, which hold only the form used). The small decline shown in 1989–1997 is the difference
between two kinds of count (the Régie's total of 1988 and the SAAQ's of 1998), not a measured fall.

In the video a solid line marks the years with a published count and a dashed line the interpolated years, and
the line of text under the number says which it is.

## 2. Where the dots are

Each dot stands for one registered vehicle. **Its position is illustrative.** A registration gives a vehicle's
place as its owner's address (for a business, a head office or a branch), not where the vehicle is kept, driven
or parked, and the open data give no address at all. The dots are placed by a model:

1. **Buildings.** Dots are placed at random near today's buildings: for residences, within 25 metres of a unit of
   the Ville de Montréal's property assessment roll that holds dwellings, among the units whose year of
   construction is not later than the year shown. Buildings since demolished are absent, and a rebuilt lot carries
   its newer year.
2. **How many dots a building receives.** Each residence is weighted by its number of dwellings multiplied by a
   modelled number of automobiles per household for its census dissemination area (a regression across postal
   areas on the share of renters, the share of commuters who drive, persons per household and median income, 2021
   Census; the model of the
   [corridor analysis](https://github.com/OpenMobilityData/Terrebonne-open-sources/tree/main/2026-terrebonne-corridor-vehicles-and-curb)).
3. **Postal areas.** The weights are scaled so that, at the end of 2024, the dots in each postal area (the first
   three characters of the postal code) are in proportion to the SAAQ's count of vehicles registered there, and so
   that the split between the municipality of Montréal and the fifteen other municipalities of the island equals
   the published split.
4. **Business vehicles.** Where a postal area has more registrations than its households account for, the excess
   is placed inside the outlines of that area's non-residential buildings, or anywhere on the lot where the
   map has no outline for it (about 7 % of the dots at the end of 2024).
5. **Earlier years.** The pattern of 2024 is carried back through the years among the buildings that existed in
   each year: the total and the split between Montréal and the other municipalities follow the record (before 2011
   the split is itself a model, the relation of 2011 carried back), and the dots are shared in proportion to the
   same weights. A dot keeps its position while it exists; as the island is built up, a share of the dots in older
   districts is removed and new ones appear elsewhere.

**Checks.** A recount by a separate program that shares no code with the one that places the dots found, on the
file the video is drawn from: the number of dots equal to the number shown at every one of the 127 year ends; no
dot outside the land; at the end of 2024, 0.49 % of the dots in a postal area other than the one the SAAQ's counts
would give (the differences are in four downtown areas where large lots cross postal boundaries).

**Limits.** One census year (2021) and one year of counts by postal area (2024) are carried back over 125 years:
the early frames show today's geography of car ownership on the buildings of the time, not the geography of the
time. The household model predicts registered automobiles, not vehicles in use. Within a postal area the placement
follows a model, not data. The close views show a density of dots, never a count of parked cars.

## 3. The rest of the picture

- **Historical events** (33, from the start of vehicle registration in Québec in 1906 to the opening of the REM in 2023) are shown for orientation only;
  none is offered as a cause of anything in the curve. Their dates were checked against the English Wikipedia on
  December 8, 2026.
- **The close view** is 3.4 km wide. Its map is drawn from OpenStreetMap; it is today's map in every year.
- **Opacity.** One dot is one vehicle throughout; above 20,000 vehicles the dots are drawn progressively more
  transparent so that change stays visible, and fully opaque again in the close view.

## 4. Sources and credits

- Vehicle counts: Québec, *Annuaire statistique*; Dominion Bureau of Statistics; Régie de l'assurance automobile du
  Québec; Société de l'assurance automobile du Québec (open data, CC BY 4.0, and tables released under the Act);
  see [`history/README.md`](../history/README.md).
- Buildings: Ville de Montréal, property assessment roll (open data).
- Households: Statistics Canada, 2021 Census of Population.
- Postal areas: boundaries from DMTI Spatial's CanMap Postal Code Suite, used under licence and not redistributed.
- Map and building outlines: © OpenStreetMap contributors (ODbL).

## 5. Programs

The programs that compute the numbers, place the dots, draw the video and write its draft music are in
[`scripts/`](scripts/); the independent recount is in [`density_check/`](density_check/). **The dots file and every
layer derived from building or lot coordinates are not in this repository:** the programs write them into a
working folder outside it (`VLR_CACHE`).

| Program | What it does | Inputs | Run |
|---|---|---|---|
| `scripts/paths.py` | Names every location the programs use: environment variables with defaults relative to this folder; a missing input stops the run naming the variable to set. | — | (imported) |
| `scripts/interpolate_island.py` | The number shown each year: published counts, and the interpolation in the other years. Reproduces `island_values_by_year_1899-2025.csv`. | `../derived/tables/history_long_record.csv` | `python scripts/interpolate_island.py` |
| `scripts/render_stills.py` | Draws one frame (map, dots, header, label, strip) and checks that every text is drawn inside the picture; builds the land layer (municipal limits less water). | dots file, table of values, `tables/dots_by_year_check.csv`, `VLR_LIMADMIN`, `VLR_OSM` | (imported) |
| `scripts/place_dots_v12.py` | Places the dots (section 2): weights by household model and postal area, business excess on non-residential buildings, one position for a dot's life; writes the dots file and two tables of figures. | `VLR_ROLL`, `VLR_CENSUS_DA`, `VLR_FSA_POLYGONS`, `VLR_OSM`, `VLR_CORRIDOR_REPO`, the land layer, `tables/final_fsa_choice.csv`, `tables/dots_by_year_check.csv`, table of values | `python scripts/place_dots_v12.py` |
| `scripts/underlay.py` | The map under the dots in the close view (OpenStreetMap: buildings, parks, water, roads, street names). | `VLR_OSM` | (imported) |
| `scripts/strings_fr.py` | The French texts and French number format. | — | (imported) |
| `scripts/video_helpers.py` | View window, pool of processes drawing frames, encoding with ffmpeg. | ffmpeg, ffprobe | (imported) |
| `scripts/build_video_A3.py` | Draws the 3,075 frames and encodes the video (English, or French with `--lang=fr`; 960 × 540, or 1920 × 1080 with `--master`); stills with `--marker-stills`, `--opening-stills`, `--placement-stills`, `--ref-set=<folder>`. | dots file, table of values, `VLR_LIMADMIN`, `VLR_OSM`, ffmpeg | `python scripts/build_video_A3.py [--lang=fr] [--master]` |
| `scripts/music/backing_tracks.py` | Three draft MIDI backing tracks paced to the video's timeline, with a cue sheet. Drafts: nobody had listened to them when they were written. | table of values | `python scripts/music/backing_tracks.py` |
| `scripts/music/plain_copies.py` | Copies of the backing tracks without controller or program events. | the backing tracks | `python scripts/music/plain_copies.py` |
| `scripts/music/rain_track.py` | Rules of the « rain » track (a note for each new dot, 1899–1914); used by the next program. | dots file | (imported) |
| `scripts/music/rain_track_v12.py` | The rain tracks in two variants, each as seven tracks by the dot's horizontal position and as one track. | dots file, land layer | `python scripts/music/rain_track_v12.py` |
| `density_check/density_check.py`, `density_check/v12/…`, `density_check/final/…` | The independent recount (three runs, on three successive dots files; it shares no code with `scripts/`), with its reports `D_report*.md` and tables of figures. Only `final/` concerns the file the video is drawn from; the first two runs compare earlier placements whose files this folder does not rebuild. | dots files, roll caches, `VLR_FSA_POLYGONS`, `VLR_LIMADMIN`, `tables/` | `python density_check/final/density_check_final.py` |

**Tables** ([`tables/`](tables/)): `strings_en_fr.csv` (every text drawn, in English and French);
`final_fsa_choice.csv` (the SAAQ's 2024 count and the land area of each postal area: figures only);
`dots_by_year_check.csv` (the island's total and its split between the municipality of Montréal and the fifteen
other municipalities at each year end; an input, written by an earlier placement program that is not in this
folder); `placement_v12_fsa_check.csv` and `placement_v12_by_year.csv` (written by `place_dots_v12.py`).

**External inputs** (none is in this repository; set the variable or put the file at its default place, see
`scripts/paths.py`):

| Variable | Input | Source |
|---|---|---|
| `VLR_ROLL` | « Unités d'évaluation foncière » (GeoJSON) | Ville de Montréal, open data |
| `VLR_LIMADMIN` | « Limites administratives de l'agglomération de Montréal » (`limadmin.json`) | Ville de Montréal, open data |
| `VLR_CENSUS_DA` | Dissemination-area boundary file, 2021 (`lda_000a21a_e.shp`) | Statistics Canada |
| `VLR_FSA_POLYGONS` | Forward sortation area polygons (`ForwardSortationAreasRegion.shp`) | DMTI Spatial, CanMap Postal Code Suite: licensed, not redistributed |
| `VLR_OSM` | OpenStreetMap extract for Québec (`quebec-latest.osm.pbf`) | Geofabrik; © OpenStreetMap contributors (ODbL) |
| `VLR_CORRIDOR_REPO` | The household model and its tables (2021 Census profile by dissemination area and by postal area, already tabulated there) | [OpenMobilityData/Terrebonne-open-sources](https://github.com/OpenMobilityData/Terrebonne-open-sources/tree/main/2026-terrebonne-corridor-vehicles-and-curb) |
| — | The SAAQ's vehicle files behind `tables/final_fsa_choice.csv` and the long record | described in this repository's main [`README.md`](../README.md) and in [`history/README.md`](../history/README.md) |
| `VLR_CACHE`, `VLR_OUT` | Working folders written by the programs (layers and the dots file; frames, videos, stills, MIDI files) | — |

Python packages and their versions: [`requirements.txt`](requirements.txt). The video is encoded with **ffmpeg**
(`ffmpeg` and `ffprobe` on the PATH).

**Run order.** (1) `interpolate_island.py` (optional: the table is in this folder); (2) the land layer, once:
`python -c "import sys; sys.path.insert(0, 'scripts'); import render_stills; render_stills.build_land()"`; (3)
`place_dots_v12.py` needs that layer and writes the dots file (seed 20261208: the same inputs give the same file);
(4) `build_video_A3.py`, in each language and size; (5) `music/backing_tracks.py`, `music/plain_copies.py`,
`music/rain_track_v12.py`; (6) `density_check/final/density_check_final.py` and `piles_final.py`.

The video is an illustration; an interpolated value is a model, not a count and never a forecast.
