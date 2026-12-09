"""Where the programs of this folder find their inputs and write their outputs.

Nothing outside the repository is hard-coded. Every external location is read from an environment variable; the
variables and their defaults are those of the companion folder `video-cars-in-montreal-1899-2025/` (the video of
the island of Montréal alone), so that one set of inputs and one working folder serve both videos. A missing input
stops the program with a message naming the variable to set.

    VLR_CACHE         the working folder of the island's video: it holds the island's dots file and land layer,
                      which the programs here READ and never write                default: ../video-cars-in-montreal-1899-2025/cache
    VLR_CACHE2        folder of this video's intermediate layers and dots file (written by the programs; large;
                      holds coordinates, so it is never in the repository)        default: <VLR_CACHE>/two_islands
    VLR_OUT           folder of outputs (frames, videos, stills, charts, MIDI files)   default: ./out
    VLR_QC_ROLL       Québec, ministère des Affaires municipales et de l'Habitation, « Rôles d'évaluation foncière
                      du Québec géoréférencés », 2026, the GeoPackage (Role_2026_2.gpkg; CC BY 4.0)
                                                                                  default: ../video-cars-in-montreal-1899-2025/data/Role_2026_2.gpkg
    VLR_LIMADMIN      Ville de Montréal, « Limites administratives de l'agglomération », limadmin.json
    VLR_CENSUS_DA     Statistics Canada, 2021 dissemination-area boundary file (lda_000a21a_e.shp)
    VLR_FSA_POLYGONS  forward sortation areas, a polygon file with a column FSA (DMTI Spatial, CanMap Postal Code
                      Suite, ForwardSortationAreasRegion.shp: licensed, not redistributed)
    VLR_OSM           Geofabrik's OpenStreetMap extract for Québec (quebec-latest.osm.pbf)
    VLR_CORRIDOR_REPO the folder `2026-terrebonne-corridor-vehicles-and-curb` of a clone of
                      OpenMobilityData/Terrebonne-open-sources (the household model and its tables; read only)
                      (the last five: defaults as in the companion folder's scripts/paths.py)

Tables that are part of this folder (`tables/`), of the companion folder and of the repository are read by paths
relative to the scripts."""
import os
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
FOLDER = SCRIPTS.parent                      # video-cars-in-montreal-and-laval-1899-2025/
REPO = FOLDER.parent                         # the repository
ISLAND = REPO / "video-cars-in-montreal-1899-2025"            # the companion folder (the island's video)
ISLAND_SCRIPTS = ISLAND / "scripts"
TABLES = FOLDER / "tables"
ISLAND_VALUES = ISLAND / "island_values_by_year_1899-2025.csv"     # the island's value each year (the posted video's)
ISLAND_CHECK = ISLAND / "tables" / "dots_by_year_check.csv"        # the island's dots by pool at each year end
LAVAL_COUNTS = TABLES / "laval_counts_by_kind.csv"                 # every figure found for Laval, by kind and source
LAVAL_VALUES = FOLDER / "laval_values_by_year_1899-2025.csv"       # Laval's value each year
VALUES = FOLDER / "two_islands_values_by_year_1899-2025.csv"       # the island, Laval, the total shown and its status
SAAQ_FSA = TABLES / "saaq_2024_laval_by_fsa.csv"                   # the SAAQ's 2024 rows of region 13 by postal area


def _env(name, default):
    return Path(os.environ[name]).expanduser() if os.environ.get(name) else Path(default).resolve()


CACHE = _env("VLR_CACHE", ISLAND / "cache")
CACHE2 = _env("VLR_CACHE2", CACHE / "two_islands")
OUT = _env("VLR_OUT", FOLDER / "out")
QC_ROLL = _env("VLR_QC_ROLL", ISLAND / "data/Role_2026_2.gpkg")
LIMADMIN = _env("VLR_LIMADMIN", ISLAND / "data/limadmin.json")
CENSUS_DA = _env("VLR_CENSUS_DA", ISLAND / "data/lda_000a21a_e/lda_000a21a_e.shp")
FSA_POLYGONS = _env("VLR_FSA_POLYGONS", ISLAND / "data/ForwardSortationAreasRegion.shp")
OSM = _env("VLR_OSM", ISLAND / "data/quebec-latest.osm.pbf")
CORRIDOR_REPO = _env("VLR_CORRIDOR_REPO", REPO.parent / "Terrebonne-open-sources/2026-terrebonne-corridor-vehicles-and-curb")
ISLAND_DOTS = CACHE / "dots_v12_final.parquet"       # the island's dots, as in the posted video (read only)
LAND = CACHE / "land_32188.parquet"                  # the island's land layer (read only)
DOTS = CACHE2 / "dots_two_islands_final.parquet"     # one row per dot: x, y (EPSG:32188), pool (M, R, L), birth, death, stack_pos
LAND_LAVAL = CACHE2 / "land_laval_32188.parquet"     # Laval's land layer
LAVAL_UNITS = CACHE2 / "laval_units_32188.parquet"   # the roll's units of Laval (a point and seven fields, no identifier)
LAVAL_BUILDINGS = CACHE2 / "osm_laval_buildings_32188.parquet"

_VAR = {QC_ROLL: "VLR_QC_ROLL", LIMADMIN: "VLR_LIMADMIN", CENSUS_DA: "VLR_CENSUS_DA", FSA_POLYGONS: "VLR_FSA_POLYGONS",
        OSM: "VLR_OSM", CORRIDOR_REPO: "VLR_CORRIDOR_REPO"}


def need(path, what=""):
    """The path if it exists; otherwise stop, naming the environment variable to set (or the program to run first)."""
    path = Path(path)
    if path.exists():
        return path
    var = _VAR.get(path)
    if var is None and (CACHE in path.parents or CACHE2 in path.parents):
        raise SystemExit(f"missing: {path}\n  {what or 'an intermediate file'}: it is written into the folder of "
                         f"VLR_CACHE (the island's files, by the companion folder's programs) or of VLR_CACHE2 (this "
                         f"video's) by an earlier program of the run order (see the README, section 5)")
    raise SystemExit(f"missing: {path}\n  {what or 'an external input'}: set the environment variable "
                     f"{var or 'VLR_...'} to its location (see scripts/paths.py)")


def out_dir(*parts):
    d = OUT.joinpath(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d
