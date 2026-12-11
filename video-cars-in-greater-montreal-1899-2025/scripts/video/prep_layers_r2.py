#!/usr/bin/env python
"""Builder S, round two, step A (region/PROTOCOL_region_video.md, section 10): the ring's land less EVERY
OpenStreetMap water polygon (natural=water of any size, waterway=riverbank or dock, landuse=reservoir or basin).
Written on the Pegasus: osm_region_water_all_32188.parquet, land_ring_r2_32188.parquet. The first layers are kept.
Run: python region/video/prep_layers_r2.py"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
import geopandas as gpd, pyogrio, shapely
CACHE = Path("VLR_CACHE/region")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
PBF = Path("VLR_OSM")   # placeholder VLR_OSM: Geofabrik's OpenStreetMap extract for Québec of November 11, 2026 (quebec-latest.osm.pbf; © OpenStreetMap contributors, ODbL)
t = time.time()
csd = gpd.read_parquet(CACHE / "csd_82_32188.parquet")
b = tuple(gpd.GeoSeries([shapely.box(*csd.total_bounds).buffer(1000)], crs=32188).to_crs(4326).total_bounds)
w = pyogrio.read_dataframe(PBF, layer="multipolygons", bbox=b, columns=["natural", "landuse", "other_tags"],
                           where="\"natural\"='water' OR landuse IN ('reservoir','basin') OR other_tags LIKE '%\"waterway\"=>\"riverbank\"%' "
                                 "OR other_tags LIKE '%\"waterway\"=>\"dock\"%'").to_crs(32188)
w["geometry"] = shapely.make_valid(w.geometry.values)
kind = w["natural"].where(w["natural"].eq("water")).fillna(w.landuse.where(w.landuse.isin(["reservoir", "basin"]))).fillna("waterway")
print(f"OpenStreetMap water polygons in the box of the 82: {len(w):,} ({w.area.sum()/1e6:,.0f} km2): " + ", ".join(f"{k} {v:,}" for k, v in kind.value_counts().items()) + f" ({time.time()-t:.0f} s)")
w[["geometry"]].assign(kind=kind.values).to_parquet(CACHE / "osm_region_water_all_32188.parquet")
ring = csd[csd.part == "ring"]
tree = shapely.STRtree(w.geometry.values)
old = gpd.read_parquet(CACHE / "land_ring_32188.parquet").set_index("muni_code")
rows = []
for r in ring.itertuples():
    idx = tree.query(r.geometry, predicate="intersects")
    land = r.geometry.difference(shapely.union_all(w.geometry.values[idx])) if len(idx) else r.geometry
    rows.append(dict(muni_code=r.muni_code, muni=r.muni_name, boundary_km2=r.geometry.area / 1e6, land_km2=land.area / 1e6, n_water=len(idx), geometry=land))
g = gpd.GeoDataFrame(rows, crs=32188); g.to_parquet(CACHE / "land_ring_r2_32188.parquet")
print(f"ring land, round two: {g.land_km2.sum():,.1f} km2 (round one {old.land_km2.sum():,.1f} km2; {old.land_km2.sum()-g.land_km2.sum():,.1f} km2 of small water taken out); {time.time()-t:.0f} s")
