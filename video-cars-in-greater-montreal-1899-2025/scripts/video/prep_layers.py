#!/usr/bin/env python
"""Builder S, step 1: the layers of the region video (region/PROTOCOL_region_video.md, sections 4 and 5).
Everything with coordinates is written on the Pegasus (cache/region/); nothing in the repository but this
program and its log. Read only everywhere else. No network.

Written (EPSG:32188, as the two earlier videos):
  csd_82_32188.parquet            the 82 municipalities: 2021 census subdivision polygons (digital boundary, water
                                  included), muni_code, name, part (island / laval / ring)
  land_ring_32188.parquet         the ring's land, one row a municipality: its polygon less OpenStreetMap water
                                  bodies of 20,000 m2 or more (the rule of the island's and Laval's layers), and less
                                  the island's and Laval's own land layers nowhere (they do not overlap: asserted loosely)
  osm_region_buildings_32188.parquet   OpenStreetMap building outlines within 500 m of the ring's municipalities
  ring_units_32188.parquet        the roll's units of the 65 municipalities (point and eight fields, no identifier,
                                  shuffled)
  a15_32188.parquet               Autoroute 15 north of Autoroute 40 (motorway ways with ref 15 and not 40, north of
                                  the meeting point), as region/a15_refine.py took it
Run: python region/video/prep_layers.py
"""
import re
import sqlite3
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
import shapely

SEED = 20261209
HERE = Path(__file__).resolve().parent
REG = HERE.parent
CACHE0 = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
CACHE = CACHE0 / "region"
TP = Path("THIRD_PARTY")   # placeholder THIRD_PARTY: the folder of third-party inputs (Statistics Canada boundary files, the OpenStreetMap extract ...); none is redistributed
GPKG = Path("VLR_QC_ROLL")   # placeholder VLR_QC_ROLL: Québec's georeferenced property assessment roll, 2026, the GeoPackage Role_2026_2.gpkg (Données Québec, CC BY 4.0)
CSD_SHP = TP / "statcan-census-2021/boundaries/lcsd000a21a_e/lcsd000a21a_e.shp"
PBF = TP / "osm/quebec-geofabrik-2026-11-11/quebec-latest.osm.pbf"
WATER_MIN_M2 = 20_000


def the82():
    u = pd.read_csv(REG / "isq_units.csv", dtype=str)
    c = u[u.met_code == "663"].copy()
    assert len(c) == 82
    c["part"] = np.where(c.ra_code == "06", "island", np.where(c.ra_code == "13", "laval", "ring"))
    assert (c.part == "ring").sum() == 65 and (c.part == "island").sum() == 16
    return c[["muni_code", "muni_name", "part", "ra_code", "mrcg_name"]]


def main():
    t0 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    c = the82()
    f = CACHE / "csd_82_32188.parquet"
    if not f.exists():
        g = gpd.read_file(CSD_SHP, where="PRUID = '24'").to_crs(32188)
        g["muni_code"] = g.CSDUID.str[2:]
        g = g.merge(c, on="muni_code", how="inner")
        assert len(g) == 82, (len(g), sorted(set(c.muni_code) - set(g.muni_code)))
        g["geometry"] = shapely.make_valid(g.geometry.values)
        g[["muni_code", "muni_name", "CSDNAME", "part", "ra_code", "mrcg_name", "geometry"]].to_parquet(f)
    csd = gpd.read_parquet(f)
    ring = csd[csd.part == "ring"].reset_index(drop=True)
    print(f"the 82: {len(csd)} census subdivisions matched by code (24 + the municipal code); ring {len(ring)}; "
          f"area of the 82 (digital boundaries, water included) {csd.area.sum()/1e6:,.0f} km2, ring {ring.area.sum()/1e6:,.0f} km2")
    b = tuple(gpd.GeoSeries([shapely.box(*csd.total_bounds).buffer(1000)], crs=32188).to_crs(4326).total_bounds)

    fb, fl = CACHE / "osm_region_buildings_32188.parquet", CACHE / "land_ring_32188.parquet"
    fw = CACHE / "osm_region_water_32188.parquet"
    if not (fb.exists() and fw.exists()):
        t = time.time()
        po = pyogrio.read_dataframe(PBF, layer="multipolygons", bbox=b,
                                    where="building IS NOT NULL OR \"natural\"='water'",
                                    columns=["building", "natural"]).to_crs(32188)
        print(f"OpenStreetMap multipolygons read in the box of the 82: {len(po):,} ({time.time()-t:.0f} s)")
        po["geometry"] = shapely.make_valid(po.geometry.values)
        wat = po[po["natural"].eq("water") & po.building.isna()]
        wat = wat[wat.area >= WATER_MIN_M2][["geometry"]].reset_index(drop=True)
        wat.to_parquet(fw)
        bd = po[po.building.notna()][["building", "geometry"]].reset_index(drop=True)
        zone = shapely.union_all(shapely.buffer(ring.geometry.values, 500))
        shapely.prepare(zone)
        cen = shapely.centroid(bd.geometry.values)
        keep = shapely.contains(zone, cen)
        print(f"  buildings in the box {len(bd):,}; with their centroid within 500 m of a ring municipality {int(keep.sum()):,}; "
              f"water bodies of {WATER_MIN_M2:,} m2 or more {len(wat):,}")
        bd[keep].reset_index(drop=True).to_parquet(fb)
        # the buildings of the whole box, for the close views' map (island and Laval included)
        bd[["geometry"]].to_parquet(CACHE / "osm_box_buildings_all_32188.parquet")
    if not fl.exists():
        wat = gpd.read_parquet(fw)
        tree = shapely.STRtree(wat.geometry.values)
        rows = []
        for r in ring.itertuples():
            idx = tree.query(r.geometry, predicate="intersects")
            w = shapely.union_all(wat.geometry.values[idx]) if len(idx) else None
            land = r.geometry.difference(w) if w is not None else r.geometry
            rows.append(dict(muni_code=r.muni_code, muni=r.muni_name, boundary_km2=r.geometry.area / 1e6,
                             land_km2=land.area / 1e6, n_water=len(idx), geometry=land))
        gpd.GeoDataFrame(rows, crs=32188).to_parquet(fl)
    land = gpd.read_parquet(fl)
    print(f"ring land: {land.boundary_km2.sum():,.0f} km2 of boundary, {land.land_km2.sum():,.0f} km2 of land "
          f"(less OpenStreetMap water bodies of {WATER_MIN_M2:,} m2 or more)")

    fu = CACHE / "ring_units_32188.parquet"
    if not fu.exists():
        t = time.time()
        codes = ",".join(f"'{x}'" for x in ring.muni_code)
        con = sqlite3.connect(f"file:{GPKG}?mode=ro", uri=True)
        a = pd.read_sql("select mat18, code_mun, rl0105a, rl0302a, rl0307a, rl0307b, rl0308a, rl0311a from "
                        f"b05v_unite_evaln_2026 where code_mun in ({codes})", con)
        con.close()
        p = pyogrio.read_dataframe(GPKG, layer="rol_unite_p_2026", where=f"code_mun in ({codes})", columns=["mat18", "code_mun"])
        print(f"roll: {len(a):,} units in the table, {len(p):,} points, for the 65 codes ({time.time()-t:.0f} s); "
              f"municipalities with a unit: {a.code_mun.nunique()}")
        a["k"] = a.code_mun + "|" + a.mat18; p["k"] = p.code_mun + "|" + p.mat18
        print(f"  identifiers (municipality + matricule) repeated: table {int(a.k.duplicated().sum()):,}, points {int(p.k.duplicated().sum()):,}")
        a = a.drop_duplicates("k"); p = p.drop_duplicates("k")
        p = p.to_crs(32188)
        npt = shapely.get_num_coordinates(p.geometry.values)
        print(f"  points with more than one coordinate: {int((npt != 1).sum())}")
        xy = shapely.get_coordinates(shapely.centroid(p.geometry.values))
        m = a.merge(pd.DataFrame(dict(k=p.k.values, x=xy[:, 0], y=xy[:, 1])), on="k", how="left")
        print(f"  units of the table with no point: {int(m.x.isna().sum()):,} (dwellings {int(m.rl0311a.fillna(0)[m.x.isna()].sum()):,}); left out")
        m = m[m.x.notna()]
        m = m.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
        g = gpd.GeoDataFrame(m.drop(columns=["mat18", "k", "x", "y"]), geometry=gpd.points_from_xy(m.x, m.y), crs=32188)
        g.to_parquet(fu)
    g = gpd.read_parquet(fu)
    print(f"ring units cached: {len(g):,}; with dwellings {int((g.rl0311a.fillna(0) >= 1).sum()):,} "
          f"({int(g.rl0311a.fillna(0).sum()):,} dwellings)")

    fa = CACHE / "a15_32188.parquet"
    if not fa.exists():
        t = time.time()
        ab = (-74.40, 45.45, -73.55, 46.10)
        ln = pyogrio.read_dataframe(PBF, layer="lines", bbox=ab, where="highway = 'motorway'",
                                    columns=["name", "highway", "other_tags"]).to_crs(32188)
        tag = lambda s, k: (re.search(r'"%s"=>"([^"]*)"' % k, s or "") or [None, ""])[1]
        ln["ref"] = ln.other_tags.map(lambda s: tag(s, "ref"))
        refs = ln.ref.map(lambda r: {x.strip() for x in re.split(r"[;,]", r)})
        only15 = ln[refs.map(lambda s: "15" in s and "40" not in s)]
        a40 = ln[refs.map(lambda s: "40" in s)]
        u40 = shapely.union_all(a40.geometry.values)
        touch = only15[only15.distance(u40) < 30]
        north = touch[touch.geometry.bounds.maxy >= touch.geometry.bounds.maxy.max() - 1500]
        ycut = north.geometry.bounds.miny.min()
        lb = only15[only15.geometry.bounds.miny >= ycut - 1]
        print(f"Autoroute 15 north of Autoroute 40: {len(lb)} ways, half the sum of the carriageways {lb.length.sum()/2000:.1f} km "
              f"(region/G_report.md: 89.4 km) ({time.time()-t:.0f} s)")
        lb[["name", "ref", "geometry"]].reset_index(drop=True).to_parquet(fa)
    print(f"done in {time.time()-t0:.0f} s")
    for q in sorted(CACHE.glob("*.parquet")):
        print(f"  {q.name}: {q.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    sys.exit(main())
