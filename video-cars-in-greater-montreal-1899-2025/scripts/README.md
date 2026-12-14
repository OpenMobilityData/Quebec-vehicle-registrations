# Programs

Copies of the working programs of the region video and of its enhanced version, laid out as in the working folder
(the three programs at the top, `values/`, `video/` and `enhanced/<step>/`), so that the references between them
hold. Every location outside this repository is replaced by a named placeholder (below), and a location inside it by
a path relative to the program; nothing else in them was changed. They are published to be read and are **not set up
to run from this folder**: each wrote its tables into its own folder of the working layout, where the copies in
[`../tables/`](../tables/) come from, and the programs of the posted region video also import the two-island video's
modules `render_stills` and `underlay`, published in their ported form in
[`../../video-cars-in-montreal-and-laval-1899-2025/scripts/`](../../video-cars-in-montreal-and-laval-1899-2025/scripts/).
The programs of the two independent recounts are in [`../recount/`](../recount/). The programs that wrote the
soundtrack's draft tracks and the French texts are not published (the page describes neither).

| Program | What it writes (copies in this folder) |
|---|---|
| `isq_units.py` | the 82 municipalities with their region, old county and regional county municipality, from the Institut de la statistique du Québec's geographic code (`isq_units.csv`: not published, see `ISQ_BDCG` below) |
| `counts_2011_2024.py` | the SAAQ's counts by region, regional county municipality and municipality, 2011–2024 (`../tables/values/counts_2011_2024.txt`, `vehicles_by_mrc.csv`, `vehicles_by_municipality_ring.csv`) |
| `town_list.py` | the cities and towns printed in 1929–1940, with their old county (`../tables/readings/town_list_1929-1940.csv`) |
| `values/ring_values.py` | the ring's value each year and the region's table (`../ring_values_by_year_1899-2025.csv`, `../region_values_by_year_1899-2025.csv`, `../tables/values/shares_2011.csv`, `check_mrc_1992-1995.csv`), from the readings in `../tables/readings/` and `../tables/values/regie_three_regions_1980-1988.csv` |
| `video/prep_layers.py`, `video/prep_layers_r2.py` | the posted region video's layers (the 82 municipalities' polygons, land, water, the roll's units): coordinates, written into `VLR_CACHE` only |
| `video/place_dots_region.py` | the posted region video's dots (into `VLR_CACHE`) and its tables of figures (`../tables/video/`; the `_r2` files are those of the posted dots) |
| `video/render_region_stills.py`, `video/render_region_stills_r2.py`, `video/build_video_region.py` | the posted region video's frames and video (`../tables/video/status_wording_by_year.csv`); the enhanced renderer imports them and draws frames 0–1963 with them |
| `enhanced/fuel/fuel_classes.py` | the fuel class shares by municipality and year (`../tables/fuel/`; it imports this repository's `scripts/paths.py` and `scripts/infer.py`) |
| `enhanced/colour/assign_classes_v2.py` | the class of each dot (into `VLR_CACHE`) and the version-2 tables of `../tables/colour/` (`pulses_by_year_v2.csv` is a table of pulses that are not drawn; the renderer reads it for a check) |
| `enhanced/colour/retirements.py` | each dot's time of leaving under the model (into `VLR_CACHE`) and the `retirement*` tables of `../tables/colour/` |
| `enhanced/colour/stills_colour.py` | the colour layer, imported by the renderer |
| `enhanced/lifespan/lifespan_model.py` | the groups, the departure rates, the hold-out test and its diagnostics (`../tables/lifespan/`; it imports this repository's `scripts/paths.py` and `scripts/infer.py`) |
| `enhanced/lifespan/fleet_2025.py` | the vehicles of the end of 2025 and the model's expected totals (`../tables/lifespan/fleet_2025_*.csv`, `fadeout_*.csv`, `L_report_phase2_tables.md`) |
| `enhanced/age40/age40_exits.py` | the age-40 rule applied to each dot (into `VLR_CACHE`) and `../tables/age40/` |
| `enhanced/path/build_path.py`, `enhanced/path/stills_path.py` | the path, its corners, the camera plan and the names along it (`../tables/path/`) |
| `enhanced/render/build_video_region_enhanced.py`, `enhanced/render/strings_enhanced_en.py` | the frame plan, the frames and the video (`../tables/render/`); every new text on the frames |
| `scenario/additions_scenario_figure.py` | the figure of the scenario of vehicles added after 2025 (`../figures/additions_scenario_en.png` and `.svg`), from `../tables/additions_scenario_2026_2066.csv` and `../tables/age40/exits_by_year.csv`; unlike the others, this program reads only tables of this folder and runs from it |

**Placeholders** (none of these inputs or working folders is in this repository):

| Placeholder | What it stands for | Source |
|---|---|---|
| `VLR_CACHE` | the working folder of layers, dots files, class events and times of leaving: everything with coordinates, and every file per dot | written by the programs |
| `VLR_OUT` | the folder of outputs: stills, frames, videos | written by the programs |
| `VLR_VIDEO_ARCHIVE` | the archive folder that receives a copy of each master | written by the programs |
| `SAAQ_PARQUET` | the SAAQ's vehicle files, one Parquet file a year (`vehicles_<year>.parquet`) | written by this repository's [`scripts/ingest.py`](../../scripts/ingest.py) from the SAAQ's files (described in the main [`README.md`](../../README.md)) |
| `SAAQ_DOC` | the SAAQ's documentation of its open data on vehicles in circulation (`vehicules-circulation-documentation.pdf`) | Société de l'assurance automobile du Québec, Données Québec |
| `ISQ_BDCG` | the geographic code file, image of July 31, 2025 (`d001_min.txt`) | Institut de la statistique du Québec |
| `VLR_QC_ROLL` | « Rôles d'évaluation foncière du Québec géoréférencés », 2026, the GeoPackage (`Role_2026_2.gpkg`) | Québec, ministère des Affaires municipales et de l'Habitation; Données Québec, CC BY 4.0 |
| `THIRD_PARTY` | a folder of third-party files: Statistics Canada's 2021 boundary files (census subdivisions, dissemination areas) and the OpenStreetMap extract | Statistics Canada; Geofabrik, © OpenStreetMap contributors (ODbL) |
| `VLR_OSM` | Geofabrik's OpenStreetMap extract for Québec of November 11, 2026 (`quebec-latest.osm.pbf`) | Geofabrik; © OpenStreetMap contributors (ODbL) |
| `VLR_GEOBASE` | the géobase, file of October 14, 2026 (GeoJSON) | Ville de Montréal, open data |
| `VLR_LIMADMIN` | « Limites administratives de l'agglomération de Montréal » (`limadmin.json`) | Ville de Montréal, open data |
| `VLR_CORRIDOR_REPO` | the household model and its tables | [OpenMobilityData/Terrebonne-open-sources](https://github.com/OpenMobilityData/Terrebonne-open-sources/tree/main/2026-terrebonne-corridor-vehicles-and-curb) |

Python packages and their versions: [`../requirements.txt`](../requirements.txt).
