# Québec vehicle registrations, 2011–2024

A reproducible pipeline that joins two sources of vehicle-registration records
for Québec, one row per registered vehicle, and the tables computed from them.
Since December 6, 2026 it also holds the SAAQ's own tables of vehicles in
circulation for 2023, 2024 and 2025 by region, type of use, type of vehicle and
fuel, which give the published counts for Québec and for the island of Montréal,
and historical series assembled from published sources: the island of Montréal
from 1980, the same per 1,000 residents, and the official counts found for
Montréal back to 1907 ([`history/`](history/README.md)). Since December 9, 2026
it also holds the figures found for Laval and the value shown each year, from
1899 to 2025, in two videos (the island of Montréal; the island of Montréal and
Laval), in which the years with no count are filled by a model: an interpolated
value is a model, not a count and never a forecast.

**Version of November 11, 2026.** The pipeline, its tests, the figures, a written
note and a slide deck. Reviewed by the author only; not peer reviewed.

## Sources

| Years | Source | Columns | Licence or basis |
|---|---|---|---|
| 2011–2022 | SAAQ, open data « [Véhicules en circulation](https://www.donneesquebec.ca/recherche/dataset/vehicules-en-circulation) » (Données Québec) | class, type, make, model, model year, net mass, cylinders, displacement, axles, colour, fuel (from 2017), region, MRC, municipality code | CC BY 4.0 |
| 2011–2022 | SAAQ, open data « [Permis de conduire](https://www.donneesquebec.ca/recherche/dataset/permis-de-conduire) »: licence holders on June 1 | age band, sex, MRC, region, licence type and classes, experience | CC BY 4.0 |
| 2023–2024 | SAAQ, files released under the Act respecting access to documents held by public bodies (file 03.06.34729, decision of September 17, 2025) | year, make, model, model year, municipality name, region code, first three characters of the postal code (FSA) | released under the Act |
| 2023–2025 | SAAQ, tables released under the Act to another requester (file 03.06.35334, reply of July 20, 2026) and posted by the SAAQ on its website; reproduced in [`saaq-released-tables-03.06.35334/`](saaq-released-tables-03.06.35334/README.md) | counts, not one row per vehicle: vehicles authorized to circulate on December 31, by administrative region of the owner's residence, type of use, type of vehicle and fuel; no municipality, no FSA, no make, model or model year | released under the Act; posted by the SAAQ |

- The open-data files used are those on the portal on November 10, 2026. The
  SAAQ replaced them on December 18, 2023; the dataset's note reads « Les
  données ont été révisées pour respecter les nouvelles dispositions de la loi
  25 protégeant la vie privée des Québécois ». The portal holds no year after 2022.
- In July 2026 the SAAQ released regional tables for 2023, 2024 and 2025 under
  the Act, in reply to another person's request (file 03.06.35334; the request
  is cited by its file number, the SAAQ having blacked out the requester's
  name). They count the same vehicles as the files used here: 7,169,989 in
  Québec for 2023, the number of rows of the released file; 7,189,595 for 2024,
  one more than the file; 7,280,404 for 2025.
- The raw files are not in this repository (0.7 to 0.9 GB each).
  `derived/tables/raw_manifest.csv` gives each file's size and SHA-256, and the
  download address of each open-data file.
- Census: Statistics Canada, 2021 Census profile by forward sortation area
  (catalogue 98-401-X2021013, downloaded November 11, 2026). The profile by
  dissemination area (98-401-X2021006) serves only for a comparison estimate.
  FSA polygons for the maps: DMTI Spatial, CanMap Postal Code Suite v2024.3,
  under licence and not redistributed; postal-code points: Service Objects (March 2024).
- Municipality codes and names: Institut de la statistique du Québec, « Banque
  de données des codes géographiques », image of July 31, 2025 (CC BY 4.0).
- The historical series (the tables `history_*`) were assembled from published
  sources read on the page: the SAAQ's « Bilan 2003 », the SAAQ's table of
  vehicles in circulation republished by the Ville de Montréal (2000–2020), the
  Régie de l'assurance automobile du Québec's report of 1990, the yearly
  reports of Statistics Canada and the Dominion Bureau of Statistics
  (catalogues 53-201, 53-203, 53-219), Québec's « Annuaire statistique »
  (volumes of 1915 to 1939), the annual reports of Québec's ministry of
  transport (1964-65 to 1971-72), a table of a doctoral thesis (a secondary
  source, for the island in 1915–1931), and the population estimates of the
  Institut de la statistique du Québec. Each is named in [`history/README.md`](history/README.md)
  with its table and page, a link where one exists, how it was read and the
  tests run; none of those documents is reproduced here. The figures for Laval
  (`history_laval_series.csv`) come from the same federal reports and the same
  yearbook (volumes of 1927 to 1929), from the Régie's report of 1990 and from
  the SAAQ's « Bilan 2003 », « Bilan 2007 » and « Bilan 2011 ».

## What the two sources share

Make, model and model year, and the municipality. The 2023–2024 files carry no
class, type, fuel or mass; the 2011–2022 files carry no FSA. Any figure by FSA
exists for 2023 and 2024 only.

**Published or inferred, 2023–2025.** For Québec as a whole, and for the island
of Montréal (the SAAQ's administrative region 06), the counts by type and fuel
of 2023, 2024 and 2025 are the SAAQ's **published** ones (file 03.06.35334).
For a municipality or an FSA nothing is published after 2022: any type or fuel
figure for 2023–2024 is **inferred** and labelled so. The island is never used
for the municipality of Montréal (code 66023), nor the municipality for the
island. In the note, the deck and the figures, the inferred figures for Québec
appear only in the comparison (`derived/tables/inference_vs_published.csv`,
beside the published ones). The tables written by steps 4 and 6
(`type_by_municipality.csv`, `fuel_by_municipality.csv`,
`automobile_fuel_by_year.csv`, `type_by_year_quebec.csv`) are left as they
were: their rows for 2023–2024 are inferred and marked so in their `basis`
column, and the comparison is computed from them.

## Pipeline

Run with a Python that has `duckdb`, `pyarrow` and `pandas`, in this order.
`scripts/paths.py` says where the large files are expected. Step 12 needs only
the PDF in this repository and `pdftotext` (poppler); the figure scripts
`electric`, `automobile-fuel`, `snowmobiles-mopeds` and `growth-by-city` and
`scripts/build_docs.py` read its tables, so it runs before them. Step 13 needs
only the tables of this repository; the figure scripts `island-series`,
`per-1000-residents` and `long-record` and `scripts/build_docs.py` use it.
Step 15 needs only the tables of this repository and the table of the island's
values in `video-cars-in-montreal-1899-2025/`, and a Python with `scipy`; the
figure script `laval-and-two-islands` and `scripts/build_docs.py` use it.
Step 16 needs only the two tables of values in `video-cars-in-greater-montreal-1899-2025/` and, for its checks,
this repository's tables; the figure script `region-82` and `scripts/build_docs.py` use it.

| Step | Script | What it does | Tables written (`derived/tables/`) |
|---|---|---|---|
| 1 | `scripts/ingest.py` | The 14 yearly files to one Parquet file per year, one schema; nothing inferred; counts checked | `raw_manifest`, `ingest_summary`, `ingest_checks` |
| 2 | `scripts/vocabulary.py` | The make and model strings of 2023–2024 mapped by stated rules onto the codes of the open data | `vocabulary_map`, `vocabulary_coverage`, `vocabulary_review` |
| 3 | `scripts/geography.py` | Municipality names of 2023–2024 linked to the codes of 2011–2022 | `municipalities`, `municipality_match` |
| 4 | `scripts/infer.py` | Type and fuel for 2023–2024 as expected counts; the same method applied to each published year and compared with what was published | `holdout_summary`, `holdout_levels`, `holdout_municipal`, `type_by_municipality`, `fuel_by_municipality`, `type_by_fsa`, `fuel_by_fsa`, `type_by_fsa_municipality` (the type table by FSA and municipality: an FSA can lie in several municipalities; added November 14, 2026), `inference_levels` |
| 5 | `scripts/census_fsa.py` | 2021 Census counts by FSA (Statistics Canada's profile by FSA; an estimate from dissemination areas is kept as a comparison); joined to the vehicles of 2023–2024 | `fsa_census_2021`, `fsa_census_comparison`, `fsa_vehicles_census` |
| 6 | `scripts/series.py` | Yearly series for every municipality (all vehicles, age bands), Québec by type, and the check against twelve legend values of the 2025 SAAQAnalyzer charts | `vehicles_by_municipality`, `age_bands_by_municipality`, `type_by_year_quebec`, `reproduction_checks` |
| 7 | `scripts/mass.py` | Net mass 2011–2022 and the fourth power of mass | `mass_automobiles`, `mass_fourth_power_by_type_montreal` |
| 8 | `scripts/cohorts.py` | Retention of each model year from one file to the next; age summaries | `cohort_retention`, `cohort_survival`, `vehicle_age_summary` |
| 9 | `scripts/licences.py` | Driver's licence holders 2011–2022 (open data « Permis de conduire », June 1) and automobiles per licence holder | `licence_holders_by_mrc`, `licence_holders_by_age`, `vehicles_per_licence` |
| 10 | `scripts/scenarios.py` | The 2011–2021 line carried forward, storage equivalents, vehicles per 1,000 residents at two censuses | `trend_scenario`, `storage_equivalents`, `vehicles_per_1000_residents` |
| 11 | `scripts/street_space.py` | Two hypothetical bounds for the municipality of Montréal: legal curb (City géobase, parking-sign inventory and hydrant file, CC BY 4.0; STM bus stops; hydrant clearances and bus-stop zones deducted since November 15, 2026) and travel lanes (OpenStreetMap, ODbL, autoroutes included), as numbers of vehicles under stated spacings (parked vehicles at 5 to 6 m each; central length 5.37 m since November 23, 2026, 5.5 m before: see the revision under « Documents ») | `street_space_bounds`, `street_lanes_by_class`, `street_curb_by_borough` |
| 12 | `scripts/published_2023_2025.py` | The SAAQ's tables for 2023–2025 (file 03.06.35334) read from the text layer of the PDF, with checks (the province's totals; every row and every block adds up); the province and the Montréal region by vehicle group, type of use and fuel; the counts inferred in step 4 for 2023 and 2024 set beside the published ones, same vehicles on both sides | `published_quebec_2023_2025`, `published_montreal_region_2023_2025`, `inference_vs_published`; and `saaq-released-tables-03.06.35334/derived/published_by_region_use_type_fuel.csv` |
| 13 | `scripts/history.py` | The historical series: loads the tables `history_*`, reads the figures of the match tests from `history_tests_island.txt`, and checks the tables against this repository's own tables wherever both give a figure (the municipality's two columns, the island's automobiles and light trucks of 2011–2022, the island's published counts of 2023–2025, every rate per 1,000 residents, the long record against the island table). It writes nothing: the six tables were assembled from published sources ([`history/README.md`](history/README.md)) | reads `history_island_series`, `history_island_per_1000`, `history_island_per_1000_aged_14_and_over`, `history_municipality_per_1000`, `history_long_record` (CSV) and `history_tests_island.txt` |
| 14 | `scripts/fleet_note.py` | A note on the fleet registered in the town of Mont-Royal in 2021 and 2022: the town's commercial automobiles and light trucks by model year (2022 file) beside the rows of the 2023 and 2024 files that carry no Québec region and the postal area B3J (Halifax, Nova Scotia). Counts only; the files carry no owner, and a resemblance of profiles is not an identification | `mont_royal_fleet_note` (CSV) |
| 15 | `scripts/history_laval.py` | Laval, and the island of Montréal and Laval: from the figures found for Laval and for the units printed before it (`history_laval_series.csv`, assembled from published sources: [`history/README.md`](history/README.md)) and from the island's value of each year (`video-cars-in-montreal-1899-2025/island_values_by_year_1899-2025.csv`), the value used for Laval each year from 1899 to 2025 (a figure as printed in 65 years; in the other 62 a model: the island's value × Laval's share of 1926 before 1926, an interpolation between the neighbouring counts after) and the total of the two with the status shown each year. Unlike step 13, the gaps are filled: an interpolated value is a model, not a count and never a forecast; nothing after 2025. It checks the tables against this repository's own (the SAAQ's region 13 against the municipality of Laval, 2011–2024, and against the published tables, 2023–2025; each sum against its parts) and reads the figures of the match tests from `history_tests_laval.txt` | `history_laval_values_by_year`, `history_two_islands_values_by_year` (CSV); reads `history_laval_series` (CSV) and `history_tests_laval.txt` |
| 16 | `scripts/history_region.py` | The 82 municipalities of the Communauté métropolitaine de Montréal: the island of Montréal, Laval and the 65 other municipalities (« the ring »), and their total, as shown each year from 1899 to 2025 in the video « Cars in Greater Montréal » ([its method page](video-cars-in-greater-montreal-1899-2025/README.md), sections 2 and 10). Outside the island and Laval the municipalities are counted only in 2011–2024; earlier values of the ring are estimates from counts of a larger area (old counties, regions) multiplied by the share of a later year, or are interpolated or scaled from the island, and its 2025 value is an estimate: an interpolated value is a model, not a count and never a forecast; nothing after 2025. It reads the two tables of the video's folder and checks them: each total against its three parts; the island's and Laval's parts against step 15's table; the ring of 2011–2024 against the sum of its 65 municipalities in `vehicles_by_municipality.csv`; the ring of 2025 against the published regional totals (file 03.06.35334); the status of each year of the total, recomputed by the video's rule (5 % threshold). It writes nothing | none; reads `video-cars-in-greater-montreal-1899-2025/region_values_by_year_1899-2025.csv` and `ring_values_by_year_1899-2025.csv`, and `history_two_islands_values_by_year`, `vehicles_by_municipality` (CSV) |

## Measurements so far

- **Ingestion.** Row counts: 7,058,605 (2022), 7,169,989 (2023), 7,189,594
  (2024). All vehicles in the municipality of Montréal: 817,880 (2022), 832,054
  (2023), 831,205 (2024). Ten counts are checked at each run (`ingest_checks.csv`).
- **Vocabulary.** The open data hold 418 make codes; the release holds more
  than 7,000 make strings. Written as released, 87.4 % (2023) and 82.0 % (2024)
  of vehicles match a make and model of the open data. After the rules: 97.1 %
  and 96.8 % at make and model, 2.4 % and 2.7 % at make only, 0.4 % and 0.5 %
  unresolved. No string is matched by similarity.
- **Municipalities.** 98.3 % of the vehicles of 2023–2024 are linked to a
  municipality code; 0.7 % carry a name shared by two municipalities of the same
  region; 1.0 % carry no municipality.
- **Type, measured on published years.** Inferring each year 2012–2022 from the
  years before it (21 tests), the count of automobiles and light trucks in
  Montréal comes out 0.05 % to 0.13 % above the published count, and for Québec
  between 0.14 % below and 0.05 % above. For 2022, the median error by
  municipality is 0.6 % under 1,000 registered vehicles and 0.1 % from 10,000.
- **Fuel, measured on published years.** Gasoline is within 0.5 %. Electric
  vehicles are under-counted: by 4 % to 8 % one year ahead and 12 % to 19 % two
  years ahead (2018–2022), because the newest model years are not in the
  reference. Plug-in hybrids range from 44 % under to 11 % over.
- **The inference against the SAAQ's published counts of 2023 and 2024**
  (`inference_vs_published.csv`; inferred against published). Automobiles and
  light trucks: +0.07 % and +0.02 % for Québec, +0.29 % and +0.21 % for the
  island of Montréal. Electric vehicles in Québec, all vehicle types: −1.3 %
  one year ahead (2023) and −17.8 % two years ahead (2024); plug-in hybrids
  −10.1 % and −22.1 %; hybrids −8.3 % and −18.9 %. Among Québec's automobiles
  and light trucks: gasoline +0.6 % and +2.1 %, diesel −2.7 % and −5.2 %,
  electric −1.0 % and −17.4 %. Electric vehicles on the island: −2.7 % and
  −13.9 %. Snowmobiles −0.7 % and −0.7 %, mopeds −1.6 % and −2.1 %. No such
  measure exists for a municipality or an FSA.
- **The historical series, tested** (`history_tests_island.txt`;
  [`history/README.md`](history/README.md)). The island of Montréal is the SAAQ's
  region 06. The SAAQ's table republished by the Ville de Montréal equals the
  open data in every one of the 320 cells compared for 2011–2020, so its years
  2000–2010 are the same series. The SAAQ's 2003 edition is within 0.01 % of
  that table on the total and within 0.03 % on automobiles and light trucks on
  the road network in 2000–2003, and gives 1998–1999. Statistics Canada's
  total of automobiles, trucks and buses for 1998 is within 12 vehicles of the
  SAAQ's same categories; its years 1992–1997 are a third measure, drawn as its
  own line. The Régie's years 1980–1988 are context only. Nothing was found
  for 1989–1991; the municipality has no published series before 2011; for
  1960–1979 no count of registered vehicles was found in the sources read.
- **Laval, tested from 1998** (`history_tests_laval.txt`;
  [`history/README.md`](history/README.md)). The SAAQ's count of vehicles in
  circulation for its region 13 runs from 1998 (197,492) to 2025 (310,449). In
  the thirteen edition-years that the SAAQ's editions of 2011, 2017 and 2019
  share with the open data (2011–2019) the total is the same in every one; the
  editions of 2003, 2007 and 2011 differ by at most one vehicle in their common
  years; in 2011–2024 the region's count equals the municipality of Laval's.
  Statistics Canada's total for 1998 (185,169) equals the SAAQ's same
  categories: another measure, not used. The earlier figures (the Régie's
  region, 1980–1988; the county of Laval, 1947–1953, 1955 and 1957–1959; a row
  « Ile-Jésus », 1941–1942; sums of the county and of towns printed apart,
  1926–1940) are of other kinds, for the units the sources print, and share no
  year with the tested series.
- **These tests use the curated strings of the open data.** They do not measure
  the effect of the unedited strings of 2023–2024. Two effects were found and
  handled in the vocabulary step: rare variants inside the open data's own
  codes (16 vehicles under HONDA `CRV` beside 1.1 million under `CR-V`), and
  codes the release uses for other vehicles than the open data do (DODGE
  `CARAV`, merged into `GRAND` by the curators; FORD `VAN`). The second kind is
  detected from vehicles of model year 2021 or earlier, whose number per code
  cannot grow after 2022, and reassigned by model-year profile
  (`vocabulary_codes_used_differently.csv`, `vocabulary_codes_reassigned.csv`).
  Check: motorhomes in Montréal, 723 published for 2022, 747 inferred for 2023.

## Documents (`docs/`)

- [`vehicle_registrations_note_en.pdf`](docs/vehicle_registrations_note_en.pdf): the written note (English), with a summary for a general reader ([`derived/lay_abstract_en.txt`](derived/lay_abstract_en.txt)).
- [`vehicle_registrations_deck_en.pdf`](docs/vehicle_registrations_deck_en.pdf): slide deck (English). The figure of each chart slide is copied to [`docs/deck_figures_en/`](docs/deck_figures_en/) as `NN_<figure>.png` (NN = slide number), for use outside the deck; the folder is refilled at each build (`scripts/build_docs.py --final --figures-only` refills it without rebuilding the documents), and the numbers change when slides are added or moved.

Both are built by `scripts/build_docs.py`; every number is read from the tables at build time. They are built with `--final`; without it the pages carry a draft marking.

**Revision of December 11, 2026 (v2026-12-11-15-28-00).** *Added: the 82 municipalities of the Communauté métropolitaine de Montréal.* One chart (figure type `region-82`) and `scripts/history_region.py` (step 16), which reads and checks the two tables of values of the video « Cars in Greater Montréal » ([`video-cars-in-greater-montreal-1899-2025/`](video-cars-in-greater-montreal-1899-2025/README.md)). The deck has one more slide, 18, after the two slides of Laval (the slides after it move down by one, and so do the numbers of their images in `docs/deck_figures_en/`: `18_age_bands.png` is now `19_age_bands.png`, and so on to `36_trend_thresholds.png`); the note is unchanged but for its version stamp. **This is an addition: no earlier figure, table or slide text changes.** What the chart holds: the island of Montréal, Laval, the 65 other municipalities and their total, each year from 1899 to 2025, as shown in the video (2,220,112 vehicles in 2011; 2,564,022 in 2023, the largest total counted; 2,577,078 in 2025). Outside the island and Laval the municipalities are counted only in 2011–2024; earlier values of the 65 are estimates from published counts of old counties or of regions multiplied by the share of a later year, interpolations, or the island's value scaled; their 2025 value is the 2024 count carried forward by the three regions' published growth. An interpolated value is a model, not a count and never a forecast, and nothing is drawn after 2025. The rules and limits are those of the video's method page (sections 2 and 10).

**Revision of December 9, 2026 (v2026-12-09-10-20-15).** *Added: Laval, and the island of Montréal and Laval.* Two charts (figure type `laval-and-two-islands`), four tables (`history_laval_series.csv`, `history_tests_laval.txt`, `history_laval_values_by_year.csv`, `history_two_islands_values_by_year.csv`), `scripts/history_laval.py` (step 15) and a section of [`history/README.md`](history/README.md). The note has a new subsection after « The long record, 1899–2025 »: 4.5 « Laval, and the island of Montréal and Laval, 1899–2025: the values shown in two videos » (the later subsections move down by one), and an item in its limits; the deck has two more slides (16 and 17; the chart slides after them move down by two, and so do the numbers of their images in `docs/deck_figures_en/`). **These are additions: no earlier figure moves because of them.** What they hold: (1) the figures found for Laval: the SAAQ's count for its region 13, 197,492 vehicles in 1998, 270,565 in 2011 and 310,449 in 2025, one tested series; before it, figures of other kinds for the units the sources print (the Régie's region of Laval, 1980–1988; the county of Laval by owner's residence, 1957–1959, and by issuing office, 1947–1953 and 1955; a row « Ile-Jésus », 1941–1942; sums made for this record of the county's row and of the rows of towns printed apart, 1926–1940); (2) the value used for Laval each year in the video of the island of Montréal and Laval: a figure as printed in 65 of the 127 years, a model in the other 62 (1899–1925, the island's value multiplied by Laval's share of 1926; 1943–1946, 1954, 1956, 1960–1979 and 1989–1997, an interpolation between the neighbouring counts); (3) the island of Montréal and Laval together: 1,315,523 in 2022, the highest value, and 1,306,141 in 2025; 77 of the 127 years are published counts (in 11 of them, 1915–1925, Laval's part is a model under 5 % of the total), 4 have one part counted and the other modelled (1939, 1940, 1942, 1956) and 46 have both parts modelled. **Unlike the long record, which joins nothing and fills no gap, these two charts fill the years for which no count was found in the sources read: an interpolated value is a model, not a count and never a forecast, and nothing is drawn after 2025.** Limits stated in the note: in 1943–1946 the federal reports print one row for the two islands, and its split is a model; the rows of 1947–1953 and 1955 are licences by issuing office; trailers are included in Laval's figures of 1936 and 1939–1942; that the county of Laval was Île Jésus, and that the towns added to its row were on it, rests on no document read; for Laval-des-Rapides in 1928 the yearbook has 273 and the federal page 271; Statistics Canada's rows of 1992–1998 are another measure and are not used.

**Revision of December 6, 2026 (v2026-12-06-17-51-40; the limits chart redrawn the same evening with two percentage scales, v2026-12-06-18-41-45; the municipality's count of all vehicles from 2011 added to the long-record chart on December 7, with an earlier article cited and the wording of the 1960–1979 gap corrected, v2026-12-07-07-24-38; the same day, the City's rows of 1907–1923 taken from Québec's « Annuaire statistique » itself (three values change: 11,256 in 1919, 21,764 in 1922, 25,997 in 1923) and the registration figures of 1965–1971, which are in the table and not drawn, from the registrar's own table; the report of the first automobile read in *La Patrie* of November 22, 1899, and a second earlier article cited, v2026-12-07-10-04-57; the same day, the City's rows of 1924–1938 taken from the yearbook's own tables, volumes of 1925 to 1939 (five values change: 31,742 in 1924, 36,222 in 1925, 66,164 in 1936, 68,725 in 1937, 69,338 in 1938; six of the fifteen years read by eye by a reader only), and the island for 1932–1938 added, in the table and drawn, as sums of the yearbook's rows made for this record (its cities, towns and counties read on the page), v2026-12-07-13-31-23).** On July 20, 2026 the SAAQ released to another requester (file 03.06.35334) its own tables of the vehicles in circulation on December 31 of 2023, 2024 and 2025 by administrative region, type of use, type of vehicle and fuel ([`saaq-released-tables-03.06.35334/`](saaq-released-tables-03.06.35334/README.md)). **This revision was made after those published counts were seen.** Nothing in the inference (`scripts/infer.py`) was changed and no figure for 2011–2022 moves. What changes: wherever the note, the deck or a figure gave an inferred count by type or fuel for Québec as a whole for 2023 or 2024, the SAAQ's published count replaces it, and 2025 is added; the inferred counts for Québec are kept only in the comparison table (`inference_vs_published.csv`; note section 3.2, one slide). Which way each figure moved (inferred → published):

| Québec | 2023 | 2024 | 2025 (added, published) |
|---|---|---|---|
| Electric vehicles, all vehicle types | 160,332 → 162,487 (up) | 218,962 → 266,528 (up) | 310,974 |
| Plug-in hybrids, all vehicle types | 74,298 → 82,626 (up) | 85,607 → 109,943 (up) | 129,814 |
| Hybrids, all vehicle types | 110,060 → 120,022 (up) | 117,858 → 145,402 (up) | 193,292 |
| Automobiles and light trucks | 5,613,821 → 5,610,044 (down) | 5,630,431 → 5,629,065 (down) | 5,705,481 |
| of which gasoline | 5,166,667 → 5,137,624 (down) | 5,108,664 → 5,003,940 (down) | 4,967,773 |
| of which diesel | 102,979 → 105,856 (up) | 100,672 → 106,212 (up) | 108,710 |
| of which hybrid | 108,956 → 119,003 (up) | 116,751 → 144,306 (up) | 192,131 |
| of which plug-in hybrid | 74,283 → 82,601 (up) | 85,592 → 109,919 (up) | 129,785 |
| of which electric | 157,070 → 158,577 (up) | 215,006 → 260,163 (up) | 302,550 |
| Snowmobiles | 236,584 → 238,267 (up) | 229,497 → 231,134 (up) | 229,864 |
| Mopeds | 37,810 → 38,415 (up) | 36,831 → 37,632 (up) | 36,392 |

Derived figures that move with them: the change in Québec's gasoline automobiles and light trucks since 2017, +39,634 with the inferred count of 2024 → −65,090 with the published count of 2024 (−101,257 in 2025); the same for electric, +205,236 → +250,393 (+292,780 in 2025); the yearly growth of automobiles and light trucks from 2021 to 2024, all of Québec 0.82 % → 0.81 %, and « rest of Québec » 1.00 % → 0.99 % (the published count of the province less the inferred counts of the five cities shown). Unchanged, and still inferred because nothing is published for them: every 2023–2024 figure by type or fuel for the municipality of Montréal (about 757,000 automobiles and light trucks, some 18,000 below the 2011–2021 line; 27,615 electric vehicles in 2024; gasoline automobiles 15,725 fewer in 2024 than in 2017), for the other municipalities and for the FSAs. Added beside them: on the island of Montréal the published count of automobiles and light trucks (907,668 in 2023, 905,854 in 2024) is within 0.3 % of the count the same inference gives for the island; at province level the inference overstates gasoline automobiles (0.6 % in 2023, 2.1 % in 2024) and understates electric vehicles (1.3 % and 17.8 %), so the municipal gasoline figure, if its error runs the same way, understates the fall. The statements that the inferred electric counts « are likely low » are replaced by these measured differences. The note has a new section 3.2 and a rewritten fuel section (4.7, after the three subsections added below); the deck has one more slide for the comparison (slide 9). The figures `electric`, `automobile-fuel`, `snowmobiles-mopeds` and `growth-by-city` were redrawn; `electrified_by_year.csv` and `growth_by_city.csv` now hold the published counts for Québec.

*Added in the same revision: the historical series.* Five charts, three figure types (`island-series`, `per-1000-residents`, `long-record`), six tables (`history_*`), a provenance file ([`history/README.md`](history/README.md)) and `scripts/history.py`. The note has three new subsections after « Montréal, 2011–2024 »: 4.2 « The island of Montréal, 1980–2025 », 4.3 « Per 1,000 residents » and 4.4 « The long record, 1899–2025 » (the later subsections move down by three); the deck has five more slides (11 to 15); the lay summary has one more paragraph. **These are additions: no earlier figure moves because of them.** What they hold: (1) the island of Montréal (the SAAQ's region 06, never the municipality), vehicles authorized to circulate on December 31: 767,325 in 1998, 899,221 in 2011, 1,007,274 in 2021 and 995,692 in 2025; automobiles and light trucks of personal use 628,780 in 2000 and 791,600 in 2025; the years 2023–2025 are the SAAQ's published counts (file 03.06.35334), and the municipality's lines, from 2011, keep their inferred automobiles and light trucks for 2023–2024; (2) the same per 1,000 residents of all ages (425.9 vehicles in 1998, 499.7 in 2021, 458.4 in 2025) and per 1,000 residents aged 14 and over (502.6, 580.9, 527.4), counts of registered vehicles over the yearly population estimate, not a measure of use, with the municipality as points at the years its estimate was read; a rate moves with the population estimate as much as with the vehicles; (3) the long record: the official counts found for the City of Montréal (162 vehicles in 1907, from Québec's « Annuaire statistique », by owner's domicile; 311,199 in 1958) and for the island, set side by side from the first automobile (November 21, 1899), the City's licence (May 1, 1904) and the compulsory provincial register (March 9, 1906). The segments count different things and are not joined; no date is established for the first registered vehicle in Montréal; (4) the City of Montréal as it then was (to 1958) and the municipality (2011–2024) against the two hypothetical limit bands of step 11, which are computed for the municipality's streets as they are today; the island's series are not drawn in that chart (vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured here); they are never measurements of parking or of congestion. In 2021 and 2022 the island's count includes a commercial fleet registered in the town of Mont-Royal (20,442 vehicles in the town in 2020, 32,364 in 2021, 33,991 in 2022, 14,892 in 2023). Where those vehicles went is not established. In the files released for 2023 and 2024, 21,813 and 19,843 vehicles carry no Québec region and the postal area B3J, which is in Halifax, Nova Scotia; in the 2023 file 5,986 of them are of model year 2021 and 6,836 of model year 2022, beside 8,773 and 7,612 for the town's commercial automobiles and light trucks in the 2022 file (`derived/tables/mont_royal_fleet_note.csv`, written by `scripts/fleet_note.py`). The files carry no owner and the open data of 2022 carry no postal area: the resemblance is noted, and it is not an identification. A wording correction was made in the same build: the SAAQ's reply 03.06.35334 is described as « posted by the SAAQ on its website ».

**Revision of November 23, 2026 (v2026-11-23-09-18-41).** The central length of a parked vehicle in the hypothetical parking bound (`scripts/street_space.py`) is 5.37 m in place of 5.5 m: the length at which, on rue de Terrebonne, the count of places net of driveway entrances (4 m each, the median length of the curb cuts detected on the City's 2015 LiDAR) and fire hydrants comes within about 1 % of the consultant's count on the block faces where the street as built and the design retained in the 2023 study place the parking on the same side (139.5 against 138; EXP 2023, Annexe C; see the [corridor note](https://github.com/OpenMobilityData/Terrebonne-open-sources/blob/main/2026-terrebonne-corridor-vehicles-and-curb/README.md)). No driveway is deducted here, so the bound remains an upper one. What changes: the bound at the central length, 1,133,268 → 1,161,644 vehicles, and the 2024 automobiles and light trucks (inferred) as a share of it, 67 % → 65 % (60 to 73 % at 5 to 6 m). Unchanged: the band at 6 to 5 m (1,034,690 to 1,251,233 vehicles), the figure `trend_thresholds`, the driving bound and every other number. `street_space_bounds.csv` keeps the 5.5 m rows beside the new ones; `storage_equivalents.csv` and `street_curb_by_borough.csv` gain a 5.37 m column. These remain hypothetical bounds under stated assumptions, never measurements of parking or of congestion.

## Figures (`derived/figures/<type>/`, script beside its PNG and SVG, English and French)

| Figure | What it shows |
|---|---|
| [`montreal-automobiles`](derived/figures/montreal-automobiles/montreal_automobiles_en.png) | Municipality of Montréal, 2011–2024: all vehicles, and automobiles and light trucks (published to 2022, inferred for 2023–2024) |
| [`holdout-error`](derived/figures/holdout-error/holdout_error_en.png) | The inference applied to each published year, against the published count |
| [`trend-scenario`](derived/figures/trend-scenario/trend_scenario_en.png) | The straight line through 2011–2021 carried to 2035, beside the later counts; and [the same against two hypothetical bounds](derived/figures/trend-scenario/trend_thresholds_en.png) of the street network (every curb used for parking; every lane full) |
| [`growth-by-city`](derived/figures/growth-by-city/growth_by_city_en.png) | Yearly growth in automobiles and light trucks in three periods: Montréal, Laval, Longueuil, Gatineau, the city of Québec and the rest of Québec (2024: inferred for the five cities, published for Québec as a whole) |
| [`age-bands`](derived/figures/age-bands/age_bands_en.png) | Municipality of Montréal by vehicle age, 2011–2024 (nothing inferred) |
| [`cohort-survival`](derived/figures/cohort-survival/cohort_survival_en.png) | Share of the automobiles registered at age 3 that remain at each later age, Québec, three periods |
| [`mass-automobiles`](derived/figures/mass-automobiles/mass_automobiles_en.png) | Net mass of Montréal's automobiles and light trucks, 2011–2022 |
| [`fsa-households`](derived/figures/fsa-households/fsa_households_en.png) | Automobiles and light trucks per household by FSA, 2024, against the share of commuters who drive |
| [`fsa-maps`](derived/figures/fsa-maps/fsa_map_households_en.png) | Maps by FSA, 2024: automobiles per household, and [median vehicle age](derived/figures/fsa-maps/fsa_map_age_en.png) |
| [`electric`](derived/figures/electric/electric_en.png) | Electric, plug-in hybrid and hybrid vehicles: Québec, 2011–2025, published from 2017 to 2025; municipality of Montréal, 2011–2024, published for 2017–2022 and inferred for 2023–2024 (dashed); inferred before 2017 in both; with the measured error of each direction |
| [`automobile-fuel`](derived/figures/automobile-fuel/automobile_fuel_quebec_en.png) | Automobiles and light trucks by fuel (gasoline, diesel, hybrid, plug-in hybrid, electric), counts and change since 2017: Québec, 2011–2025 (published from 2017 to 2025), and [the municipality of Montréal](derived/figures/automobile-fuel/automobile_fuel_montreal_en.png), 2011–2024 (2023–2024 inferred) |
| [`licences-vehicles`](derived/figures/licences-vehicles/licences_vehicles_en.png) | Automobiles against holders of a passenger-vehicle licence, island of Montréal and Québec, 2011–2022 |
| [`licences-age`](derived/figures/licences-age/licences_age_en.png) | Licence holders on the island of Montréal by age group, 2011–2022 |
| [`enclaves`](derived/figures/enclaves/enclaves_en.png) | All vehicles in Côte-Saint-Luc, Westmount, Hampstead and Montréal-Ouest, 2011–2024 |
| [`snowmobiles-mopeds`](derived/figures/snowmobiles-mopeds/snowmobiles_mopeds_en.png) | Snowmobiles and mopeds in Québec, 2011–2025 (published counts throughout) |
| [`island-series`](derived/figures/island-series/island_series_en.png) | Island of Montréal (the SAAQ's region 06), 1980–2025: all vehicles, and automobiles and light trucks of every use, each segment drawn as what it is (the SAAQ's series from 1998; Statistics Canada's automobiles, trucks and buses, 1992–1997; the Régie's report, 1980–1988, context only); the municipality from 2011 for comparison (its automobiles and light trucks of 2023–2024 inferred) |
| [`per-1000-residents`](derived/figures/per-1000-residents/per_1000_residents_all_ages_en.png) | The island's vehicles per 1,000 residents of all ages, 1986–2025, with the municipality as points at the years its population estimate was read; and [per 1,000 residents aged 14 and over](derived/figures/per-1000-residents/per_1000_residents_aged_14_and_over_en.png), 1996–2025. Counts of registered vehicles over the yearly population estimate; not a measure of use |
| [`long-record`](derived/figures/long-record/long_record_en.png) | The long record, 1899–2025: the official counts found for the City of Montréal as it then was, for the island and, from 2011, for the municipality (all vehicles), by kind of count, none joined; and [the City and the municipality against the two hypothetical limit bands](derived/figures/long-record/long_record_with_limits_en.png) of the municipality's streets (the City as it then was to 1958, the municipality from 2011, the island not drawn; two scales at the right give the counts as a percentage of each band's midpoint; vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured; the bands are never measurements of parking or congestion) |
| [`laval-and-two-islands`](derived/figures/laval-and-two-islands/laval_values_en.png) | Laval, 1899–2025: the figures found, by kind of count (sums of the county of Laval and of towns printed apart; a row « Ile-Jésus »; the county by issuing office and by owner's residence; the Régie's region; the SAAQ's region 13; Statistics Canada's row, another measure, not used), and the value used each year, dashed where it is a model; and [the island of Montréal and Laval](derived/figures/laval-and-two-islands/two_islands_values_en.png): each part and the total as shown each year in the video, solid where the year is a published count (for the total: both parts counts, or the modelled part under 5 %), dashed otherwise. Unlike the long record, these two figures fill the years with no count: an interpolated value is a model, not a count and never a forecast; nothing is drawn after 2025 |
| [`region-82`](derived/figures/region-82/region_82_by_part_en.png) | The 82 municipalities of the Communauté métropolitaine de Montréal, 1899–2025: the island of Montréal, Laval, the 65 other municipalities and the total, as shown each year in the video « Cars in Greater Montréal »; each segment drawn as what it is (solid, a published count; long dashes, an estimate from published counts of a larger area; short dashes, interpolated or scaled: a model), the total solid where every part is a count or the parts that are not counts are under 5 % (2011–2024); the upper end of the 65 other municipalities before 2011 (whole counties or regional county municipalities) dotted. Outside the island and Laval the municipalities are counted only from 2011; an interpolated value is a model, not a count and never a forecast; nothing is drawn after 2025 |

## Layout

- `scripts/`: the pipeline; `aliases_make.csv` and `aliases_model.csv` are the
  only hand-written mappings, each with its basis.
- `derived/tables/`: the tables above (CSV), and the six tables of the historical series (`history_island_series.csv`, `history_island_per_1000.csv`, `history_island_per_1000_aged_14_and_over.csv`, `history_municipality_per_1000.csv`, `history_long_record.csv`, `history_tests_island.txt`), each year with its source and status; and the four tables for Laval and for the island of Montréal and Laval (`history_laval_series.csv`, the figures found, each with what it counts, the unit as printed, its source and how it was read; `history_tests_laval.txt`; `history_laval_values_by_year.csv` and `history_two_islands_values_by_year.csv`, the value of each year with its rule and status, written by step 15).
- `history/`: the provenance of the historical series: every source with its table and page, how it was read, the tests and their results, the gaps and the scope.
- [`video-cars-in-montreal-1899-2025/`](video-cars-in-montreal-1899-2025/README.md): the video « Cars in Montréal, 1899–2025 » (one dot for every motor vehicle registered on the island, year by year): the method page, the table of the value shown each year (a published count in 78 years, an interpolation between counts in the other 49: a model, not a count and never a forecast), the programs that place the dots and draw the frames, and an independent recount of the dots. The dots' positions are an illustration, not an observation.
- [`video-cars-in-montreal-and-laval-1899-2025/`](video-cars-in-montreal-and-laval-1899-2025/README.md): the video « Cars in Montréal and Laval, 1899–2025 » (one dot for every motor vehicle registered on the island of Montréal and in Laval, year by year), the companion of the one above: the method page, Laval's value each year (a count as printed in 65 years, a model in the other 62) and the total of the island of Montréal and Laval with the status of each year, every figure found for Laval by kind and source, the programs, and an independent recount of the dots. An interpolated value is a model, not a count and never a forecast; the dots' positions are an illustration, not an observation.
- [`video-cars-in-greater-montreal-1899-2025/`](video-cars-in-greater-montreal-1899-2025/README.md): the video « Cars in Greater Montréal, 1899–2025 », enhanced version (one dot for every motor vehicle registered in the 82 municipalities of the Communauté métropolitaine de Montréal, year by year; each vehicle's fuel from 2011; then a model, not a forecast, of how long the vehicles registered at the end of 2025 would stay registered): the method page, the table of the value shown each year, the tables behind the page's figures (by year, municipality, class, age or frame; no position of any dot, vehicle, building or lot), the two independent recounts, and the programs with their private locations replaced by placeholders.
- The interactive application « Cars in Greater Montréal, 1899–2025 »: https://autos.openmobilitydata.ca (source and data files: [OpenMobilityData/Greater-Montreal-vehicles](https://github.com/OpenMobilityData/Greater-Montreal-vehicles)). It shows the same record in the browser, in English and French; its method is the method page above, whose section 7.8 describes the one thing the application adds, a scenario of vehicles added after 2025 (a scenario, not a forecast).
- `access-request-03.06.34729/`: the request for the vehicle files of 2023–2024, the acknowledgment and the decision.
- `saaq-released-tables-03.06.35334/`: the SAAQ's reply to another requester (July 20, 2026) with its tables of vehicles in circulation for 2023–2025, as posted by the SAAQ (`raw/`), and the rows read from it (`derived/`).
- `access-request-03.06.34793/`: the SAAQ's letters on the request for the licence files of 2023–2024, refused on October 24, 2025, with the internal note enclosed.

## Author

Rick Hoge, a researcher in the Faculty of Medicine at McGill University. The views expressed here are the author's own and do not reflect the position of any institution or organization. Unless otherwise indicated, analyses presented here should be considered preliminary pre-peer-review drafts - feedback from other researchers and members of the public is welcome in the GitHub 'Issues' board. Commits are co-authored with Claude (Anthropic), which wrote the
code under the author's direction.

Nothing in this repository should be considered an engineering opinion or legal advice.
