"""Where the programs of this folder find their inputs and write their outputs.

Nothing outside this folder is hard-coded. Every external location is read from an environment variable; each has
a default relative to this folder (`video-cars-in-montreal-1899-2025/`). A missing input stops the program with a
message naming the variable to set.

    VLR_CACHE         folder of intermediate layers and of the dots file (written by the programs; large; holds
                      coordinates, so it is never in the repository)          default: ./cache
    VLR_OUT           folder of outputs (frames, videos, stills, MIDI files)   default: ./out
    VLR_ROLL          Ville de Montréal, « Unités d'évaluation foncière », the GeoJSON file
                                                                               default: ./data/uniteevaluationfonciere.geojson
    VLR_LIMADMIN      Ville de Montréal, « Limites administratives de l'agglomération », limadmin.json
                                                                               default: ./data/limadmin.json
    VLR_CENSUS_DA     Statistics Canada, 2021 dissemination-area boundary file (lda_000a21a_e.shp)
                                                                               default: ./data/lda_000a21a_e/lda_000a21a_e.shp
    VLR_FSA_POLYGONS  forward sortation areas, a polygon file with a column FSA (DMTI Spatial, CanMap Postal Code
                      Suite, ForwardSortationAreasRegion.shp: licensed, not redistributed)
                                                                               default: ./data/ForwardSortationAreasRegion.shp
    VLR_OSM           Geofabrik's OpenStreetMap extract for Québec (quebec-latest.osm.pbf)
                                                                               default: ./data/quebec-latest.osm.pbf
    VLR_CORRIDOR_REPO the folder `2026-terrebonne-corridor-vehicles-and-curb` of a clone of
                      OpenMobilityData/Terrebonne-open-sources (the household model and its tables; read only)
                                                                               default: ../../Terrebonne-open-sources/2026-terrebonne-corridor-vehicles-and-curb

Tables that are part of this folder (`tables/`) and of the repository (`derived/tables/`) are read by paths relative
to the scripts."""
import os
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
FOLDER = SCRIPTS.parent                      # video-cars-in-montreal-1899-2025/
REPO = FOLDER.parent                         # the repository
TABLES = FOLDER / "tables"
LONG_RECORD = REPO / "derived" / "tables" / "history_long_record.csv"
VALUES = FOLDER / "island_values_by_year_1899-2025.csv"       # the value shown each year (year, value, status, kind)


def _env(name, default):
    return Path(os.environ[name]).expanduser() if os.environ.get(name) else (FOLDER / default).resolve()


CACHE = _env("VLR_CACHE", "cache")
OUT = _env("VLR_OUT", "out")
ROLL = _env("VLR_ROLL", "data/uniteevaluationfonciere.geojson")
LIMADMIN = _env("VLR_LIMADMIN", "data/limadmin.json")
CENSUS_DA = _env("VLR_CENSUS_DA", "data/lda_000a21a_e/lda_000a21a_e.shp")
FSA_POLYGONS = _env("VLR_FSA_POLYGONS", "data/ForwardSortationAreasRegion.shp")
OSM = _env("VLR_OSM", "data/quebec-latest.osm.pbf")
CORRIDOR_REPO = _env("VLR_CORRIDOR_REPO", "../../Terrebonne-open-sources/2026-terrebonne-corridor-vehicles-and-curb")
DOTS = CACHE / "dots_v12_final.parquet"      # one row per dot: x, y (EPSG:32188), pool, birth, death, stack_pos
LAND = CACHE / "land_32188.parquet"

_VAR = {ROLL: "VLR_ROLL", LIMADMIN: "VLR_LIMADMIN", CENSUS_DA: "VLR_CENSUS_DA", FSA_POLYGONS: "VLR_FSA_POLYGONS",
        OSM: "VLR_OSM", CORRIDOR_REPO: "VLR_CORRIDOR_REPO"}


def need(path, what=""):
    """The path if it exists; otherwise stop, naming the environment variable to set (or the program to run first)."""
    path = Path(path)
    if path.exists():
        return path
    var = _VAR.get(path)
    if var is None and CACHE in path.parents:
        raise SystemExit(f"missing: {path}\n  {what or 'an intermediate file'}: it is written into the folder of "
                         f"VLR_CACHE by an earlier program of the run order (see the README, section 5)")
    raise SystemExit(f"missing: {path}\n  {what or 'an external input'}: set the environment variable "
                     f"{var or 'VLR_...'} to its location (see scripts/paths.py)")


def out_dir(*parts):
    d = OUT.joinpath(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d
