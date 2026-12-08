"""Where the dots of the video are: one dot for every registered motor vehicle of the island of Montréal at each
year end from 1899 to 2025, placed by a model near today's buildings.

The video is an illustration; an interpolated value is a model, not a count and never a forecast. A dot's position is illustrative: it does not show where
any vehicle is kept, driven or parked.

The rule, at the end of 2024
  Household amount of a unit of the assessment roll with dwellings = dwellings x the modelled automobiles per
  household of its dissemination area x its pool's factor. The rate is the household model of the corridor analysis
  (OpenMobilityData/Terrebonne-open-sources, 2026-terrebonne-corridor-vehicles-and-curb, scripts/demand_model.py:
  its point estimate, refitted here by its own functions from its own table); an area with no estimate takes the
  dwelling-weighted mean rate of its postal area (FSA).
  Where the FSA's scaled SAAQ count (tables/final_fsa_choice.csv) exceeds its household amount, the excess goes on
  the FSA's non-residential lots of the roll, weighted by the area available for dots (the smaller of the roll's
  lot area and the building footprints of OpenStreetMap inside the lot; units sharing one polygon split it in
  proportion to their roll area; a unit whose polygon offers under 40 m2 takes none); where the count is below the
  household amount, the residences are scaled down by count / amount.
  The two pool factors (M = municipality of Montréal, R = the fifteen other municipalities) are tied by leaving the
  island's household amount unchanged, and the one free value is found by bisection so that the pools keep the
  published split.
Earlier years
  The weights of 2024 are held fixed. At every year end Y the number living in each pool is the record's
  (tables/dots_by_year_check.csv) and the dots are shared among the units built by Y in proportion to the weights:
  a unit u with weight W_u and a fixed key r_u in [0, 1) holds floor(c x W_u + r_u) dots when the pool's level is
  c; its k-th dot has the threshold (k - r_u) / W_u; the living dots of a pool are the T(Y) dots of smallest
  threshold among the units built by Y. So a dot keeps its position for its life, is born where a unit's share
  rises and removed where it falls. The keys are cumulative-rounding keys within each (FSA, kind, pool) cell at the
  level of 2024, so the dots by FSA at the end of 2024 are within a few dots of the targets.
Positions
  A residence: a uniform random point in the unit's lot, then an offset of up to 25 m. A non-residential lot: a
  uniform point inside the lot and inside a building footprint (the whole lot where it has none), a new point for
  every life. A dot that does not fall on the land layer is drawn again. Seed 20261208.

What it needs (scripts/paths.py): the assessment roll, the dissemination-area boundaries, the FSA polygons, the
OpenStreetMap extract, the corridor model's folder, the land layer (written by render_stills.build_land), and the
tables of this folder. The file tables/dots_by_year_check.csv (the island's total and its split between the two
pools at each year end) is an input: it was written by an earlier placement program that is not in this folder.

Outputs
  <VLR_CACHE>/dots_v12_final.parquet   x, y (float32, EPSG:32188), pool, birth, death, stack_pos  (no identifier;
                                       coordinates: not in the repository)
  <VLR_CACHE>/roll_all_v2_32188.parquet, roll_all_da_fsa.parquet, osm_island_buildings_32188.parquet   caches
  tables/placement_v12_fsa_check.csv   per FSA: figures only
  tables/placement_v12_by_year.csv     per year and pool: level, births, removals
Run:  python scripts/place_dots_v12.py [--out=<dots file>] [--tables=<folder>]
"""
import heapq
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
import shapely

import paths

SEED = 20261208
CACHE = paths.CACHE
ROLL = paths.ROLL
DA_SHP = paths.CENSUS_DA
FSA_SHP = paths.FSA_POLYGONS
CORRIDOR = paths.CORRIDOR_REPO                 # read only
ROLL_CACHE = CACHE / "roll_all_v2_32188.parquet"
JOIN_CACHE = CACHE / "roll_all_da_fsa.parquet"
LAND = paths.LAND
DOTS = Path(next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--out=")), paths.DOTS))
PBF = paths.OSM
BUILDINGS = CACHE / "osm_island_buildings_32188.parquet"
_TABLES = Path(next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--tables=")), paths.TABLES))
AVAIL_MIN_M2 = 40.0        # a non-residential unit whose polygon offers less than this for its dots takes none
FOOT_MIN_M2 = 10.0         # a lot « has a footprint » if OpenStreetMap buildings cover at least this much of it
FSA_CHECK = _TABLES / "placement_v12_fsa_check.csv"
YEAR_CHECK = _TABLES / "placement_v12_by_year.csv"
FIRST_DOT_TIME = 1899.888  # November 21, 1899
MAX_TRIES = 50             # rejection sampling inside a lot
LAND_TRIES = 20
OFFSET_M = 25.0
ISLAND_2024 = 995_777
# non-residential units that are not buildings of their own: condominium parking spaces and storage lockers
NOT_A_BUILDING = {"1921", "1922", "1923", "4631", "4632"}
# open-space uses left out of the non-residential lots (weighted by lot area they would draw the dots of a
# business area onto a golf course, a cemetery, a park, a rail yard or a road)
OPEN_PREFIXES = ("9", "45", "411", "76", "741", "742", "743", "744", "746", "747", "748", "749")
OPEN_CODES = {"6242"}


def load_roll():
    if ROLL_CACHE.exists():
        return gpd.read_parquet(ROLL_CACHE)
    g = pyogrio.read_dataframe(paths.need(ROLL), columns=["MUNICIPALITE", "NOMBRE_LOGEMENT", "ANNEE_CONSTRUCTION",
                                              "NO_ARROND_ILE_CUM", "CODE_UTILISATION", "SUPERFICIE_BATIMENT",
                                              "CATEGORIE_UEF", "SUPERFICIE_TERRAIN", "LIBELLE_UTILISATION"])
    print(f"roll: {len(g):,} units read")
    g = g.to_crs(32188).reset_index(drop=True)
    g.to_parquet(ROLL_CACHE)
    return g


def join_areas(g):
    """Dissemination area (2021) and FSA of each unit, by its representative point; nearest where in none."""
    if JOIN_CACHE.exists():
        j = pd.read_parquet(JOIN_CACHE)
        if len(j) == len(g):
            return j
    pts = gpd.GeoDataFrame(geometry=g.geometry.representative_point(), crs=32188)
    da = gpd.read_file(paths.need(DA_SHP), columns=["DAUID"], where="DAUID LIKE '2466%'").to_crs(32188)
    fp = gpd.read_file(paths.need(FSA_SHP), columns=["FSA"]).to_crs(32188)
    fp = fp[fp.FSA.str.startswith("H")].dissolve("FSA").reset_index()
    out = {}
    for name, poly, col in (("dauid", da, "DAUID"), ("fsa", fp, "FSA")):
        h = gpd.sjoin(pts, poly[[col, "geometry"]], predicate="within", how="left")
        h = h[~h.index.duplicated()]
        v = h[col].reindex(pts.index)
        miss = v.isna()
        if miss.any():
            near = gpd.sjoin_nearest(pts[miss], poly[[col, "geometry"]], how="left")
            near = near[~near.index.duplicated()]
            v[miss] = near[col].reindex(v.index[miss])
        out[name] = v.to_numpy()
        out[name + "_nearest"] = miss.to_numpy()
    j = pd.DataFrame(out)
    j.to_parquet(JOIN_CACHE)
    return j


def modelled_rates():
    """The corridor model's point estimate, refitted with its own functions on its own FSA table; the rate of
    every dissemination area of the island that has the four census variables."""
    sys.path.insert(0, str(paths.need(CORRIDOR) / "scripts"))
    import demand_model as DM                      # read only: nothing is written in that folder
    col = f"automobiles_{DM.YEAR}_inferred"
    allf = pd.read_csv(DM.TABLES / "fsa_model_table.csv", index_col=0)
    f = allf[(allf.households >= DM.MIN_HH) & allf[col].notna()].copy()
    X = DM.features(f)
    lr = np.log(f[col] / f.households)
    cols = DM.SPECS[DM.CHOSEN]
    m = DM.fit(X, lr, cols, f.index)
    pub = pd.read_csv(DM.TABLES / "model_coefficients.csv")
    print(f"corridor model « {DM.CHOSEN} », robust regression (Huber) across {len(f)} FSAs of {DM.MIN_HH:,} "
          f"households or more; log of automobiles and light trucks ({DM.YEAR}, inferred) per household:")
    for name, v, p in zip(m.params.index, m.params.values, pub.coefficient.values):
        print(f"  {DM.LABEL[name]:<34} {v: .6f}   (published table: {p: .4f})")
        assert abs(v - p) < 6e-5, "the refitted coefficient differs from the corridor's published table"
    da = pd.read_csv(DM.TABLES / "da_census.csv", dtype={"dauid": str}).set_index("dauid")
    da = da[da.index.str.startswith("2466")]
    XD = DM.features(da)[cols]
    ok = (da.households.fillna(0) > 0) & np.isfinite(XD).all(axis=1)
    rate = pd.Series(np.nan, index=da.index)
    rate[ok] = np.exp(m.predict(DM.design(XD[ok], cols)).values)
    print(f"dissemination areas of the island (census division 2466) in the corridor's census table: {len(da):,}; with "
          f"an estimate (households and the four variables present): {int(ok.sum()):,}; without: {int((~ok).sum()):,} "
          f"(of which with no household: {int((da.households.fillna(0) <= 0).sum()):,})")
    q = rate[ok].quantile([0, 0.25, 0.5, 0.75, 1]).values
    print(f"modelled automobiles per household by dissemination area (before any scaling): lowest {q[0]:.3f}, "
          f"quartiles {q[1]:.3f}, {q[2]:.3f}, {q[3]:.3f}, highest {q[4]:.3f}")
    return rate


def targets_by_pool():
    chk = pd.read_csv(paths.TABLES / "dots_by_year_check.csv").set_index("year")
    assert list(chk.index) == list(range(1899, 2026))
    iv = pd.read_csv(paths.VALUES, keep_default_na=False).set_index("year")
    assert (chk.total_target == iv.value.astype(int)).all() and (chk.M_target + chk.R_target == chk.total_target).all()
    assert int(chk.total_target[2024]) == ISLAND_2024
    return chk


def sample_points(rng, geoms, bounds, rep, idx):
    """Uniform random point inside each polygon geoms[idx] (rejection in the bounding box)."""
    k = len(idx)
    x = np.empty(k); y = np.empty(k)
    pending = np.arange(k)
    for _ in range(MAX_TRIES):
        if len(pending) == 0:
            break
        b = bounds[idx[pending]]
        px = b[:, 0] + rng.random(len(pending)) * (b[:, 2] - b[:, 0])
        py = b[:, 1] + rng.random(len(pending)) * (b[:, 3] - b[:, 1])
        ok = shapely.contains_xy(geoms[idx[pending]], px, py)
        x[pending[ok]] = px[ok]; y[pending[ok]] = py[ok]
        pending = pending[~ok]
    if len(pending):
        x[pending] = rep[idx[pending], 0]; y[pending] = rep[idx[pending], 1]
    return x, y, len(pending)


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    print(f"seed {SEED}")
    g = load_roll()
    assert g.geometry.notna().all() and (~g.geometry.is_empty).all(), "unit without a lot polygon"
    n_all = len(g)
    dw_all = g["NOMBRE_LOGEMENT"].fillna(0).to_numpy().astype(np.int64)
    yr_all = g["ANNEE_CONSTRUCTION"].fillna(9999).to_numpy().astype(np.int64)
    code = g["CODE_UTILISATION"].astype(str).str.strip().to_numpy()
    bat_all = g["SUPERFICIE_BATIMENT"].fillna(0).to_numpy() > 0
    is_res = dw_all >= 1
    dated = (yr_all != 9999) & (yr_all >= 1700)
    condo_ps = np.isin(code, list(NOT_A_BUILDING))
    open_use = np.array([c_.startswith(OPEN_PREFIXES) or c_ in OPEN_CODES for c_ in code])
    is_nonres = (~is_res) & (dated | bat_all) & ~condo_ps & ~open_use
    nr_ = ~is_res
    print(f"roll: {n_all:,} units; with dwellings {int(is_res.sum()):,} ({int(dw_all.sum()):,} dwellings); without "
          f"dwellings {int(nr_.sum()):,}:")
    print(f"  kept as non-residential lots {int(is_nonres.sum()):,} (a known construction year or a building area, not "
          f"a condominium parking space or storage locker, not an open-space use), of which with no year but a "
          f"building area {int((is_nonres & ~dated).sum()):,}")
    print(f"  left out: no construction year and no building area {int((nr_ & ~dated & ~bat_all).sum()):,}; condominium "
          f"parking or storage with a year or a building {int((nr_ & (dated | bat_all) & condo_ps).sum()):,}; open-space "
          f"uses (vacant land and water 9xxx, roads 45xx, railways 411x, parks 76xx, golf and outdoor recreation 74xx "
          f"except arenas 745x, cemeteries 6242) with a year or a building "
          f"{int((nr_ & (dated | bat_all) & ~condo_ps & open_use).sum()):,}")
    lo = nr_ & ~is_nonres
    top = pd.Series(g["LIBELLE_UTILISATION"].to_numpy()[lo]).value_counts().head(8)
    print("  the left out, by use: " + "; ".join(f"{k_[:48]} {v_:,}" for k_, v_ in top.items())
          + f"; others {int(lo.sum() - top.sum()):,}")
    j = join_areas(g)
    keep = is_res | is_nonres
    lot_field = pd.to_numeric(g["SUPERFICIE_TERRAIN"], errors="coerce").to_numpy()
    lot_poly = g.geometry.area.to_numpy()
    lot_all = np.where(np.isfinite(lot_field) & (lot_field > 0), lot_field, lot_poly)
    n_lot_fb = int((keep & ~is_res & ~(np.isfinite(lot_field) & (lot_field > 0))).sum())
    g = g[keep].reset_index(drop=True)
    j = j[keep].reset_index(drop=True)
    dw = dw_all[keep]; yr = yr_all[keep]; res = is_res[keep]; lot = lot_all[keep]
    area = g["NO_ARROND_ILE_CUM"].fillna("?").to_numpy()
    is_m = (g["MUNICIPALITE"].astype(str).str.strip() == "50").to_numpy()
    n = len(g)
    print(f"units of the placement: {n:,}; dissemination area by point for {int((~j.dauid_nearest).sum()):,}, by the "
          f"nearest area for {int(j.dauid_nearest.sum()):,}; FSA by point for {int((~j.fsa_nearest).sum()):,}, nearest "
          f"for {int(j.fsa_nearest.sum()):,}; lot area of the non-residential lots: the roll's SUPERFICIE_TERRAIN "
          f"(a condominium unit's own share), the polygon's area for {n_lot_fb} with none; total "
          f"{lot[~res].sum()/1e4:,.0f} ha  ({time.time()-t0:.0f} s)")

    # construction year of the residential units of unknown year (9999) or dated before 1700:
    # the year of a dated residential unit of the same area (NO_ARROND_ILE_CUM) drawn with a weight equal to its
    # dwellings (the same pool where the area has none); the recorded years 1900 and 1910 are kept as recorded
    unk = res & ((yr == 9999) | (yr < 1700))
    yr2 = yr.copy()
    n_fb = 0
    for a in sorted(set(area[unk])):
        todo = np.flatnonzero(unk & (area == a))
        src = np.flatnonzero(res & ~unk & (area == a))
        if len(src) == 0:
            src = np.flatnonzero(res & ~unk & (is_m == is_m[todo[0]]))
            n_fb += len(todo)
        yr2[todo] = yr[src[rng.choice(len(src), size=len(todo), p=dw[src] / dw[src].sum())]]
    print(f"construction years drawn for {int(unk.sum()):,} residential units ({int(dw[unk].sum()):,} dwellings); in an "
          f"area with no dated unit: {n_fb}; units recorded 1900: {int((res & (yr == 1900)).sum()):,}, 1910: "
          f"{int((res & (yr == 1910)).sum()):,} (kept)")
    # non-residential lots with a building area and no year: the year of a dated non-residential lot of the same
    # area, each with the same chance (the same pool where the area has none)
    unk_n = ~res & ((yr == 9999) | (yr < 1700))
    for a in sorted(set(area[unk_n])):
        todo = np.flatnonzero(unk_n & (area == a))
        src = np.flatnonzero(~res & ~unk_n & (area == a))
        if len(src) == 0:
            src = np.flatnonzero(~res & ~unk_n & (is_m == is_m[todo[0]]))
        yr2[todo] = yr[src[rng.choice(len(src), size=len(todo))]]
    print(f"construction years drawn for {int(unk_n.sum()):,} non-residential lots")
    assert ((yr2 >= 1700) & (yr2 <= 2026)).all()

    # ---- the rate by dissemination area
    rate_da = modelled_rates()
    r_unit = rate_da.reindex(j.dauid.to_numpy()).to_numpy().copy()
    fsa = j.fsa.to_numpy().astype(str)
    has = np.isfinite(r_unit)
    n_no = int((res & ~has).sum())
    fm = pd.Series(dw[res & has] * r_unit[res & has]).groupby(fsa[res & has]).sum() / \
        pd.Series(dw[res & has]).groupby(fsa[res & has]).sum()
    fill = pd.Series(fsa[res & ~has]).map(fm).to_numpy()
    isl = float((dw[res & has] * r_unit[res & has]).sum() / dw[res & has].sum())
    n_isl = int(np.isnan(fill).sum())
    fill = np.where(np.isnan(fill), isl, fill)
    r_unit[res & ~has] = fill
    print(f"residential units in a dissemination area with no estimate: {n_no:,} ({int(dw[res & ~has].sum()):,} "
          f"dwellings; they take the dwelling-weighted mean rate of their FSA; {n_isl} of them the island's mean "
          f"{isl:.3f}, their FSA having no estimate); dissemination areas holding a residential unit: "
          f"{len(set(j.dauid[res])):,}, of which with an estimate {len(set(j.dauid[res & has])):,}")
    qq = np.quantile(r_unit[res], [0, 0.25, 0.5, 0.75, 1])
    print(f"rate over the residential units: lowest {qq[0]:.3f}, quartiles {qq[1]:.3f}, {qq[2]:.3f}, {qq[3]:.3f}, "
          f"highest {qq[4]:.3f}; dwelling-weighted mean {float((dw[res]*r_unit[res]).sum()/dw[res].sum()):.3f}")
    base = np.where(res, dw * np.where(res, r_unit, 0.0), 0.0)        # the household model's amount, before factors

    geoms = np.asarray(g.geometry.values)
    shapely.prepare(geoms)
    bounds = shapely.bounds(geoms)
    rep = shapely.get_coordinates(shapely.point_on_surface(geoms))
    land = gpd.read_parquet(paths.need(LAND, 'the land layer, written by render_stills.build_land'))
    allland = shapely.union_all(land.geometry.values)
    shapely.prepare(allland)
    # a dot of a non-residential lot falls inside the lot AND inside a building footprint of
    # OpenStreetMap (the extract, read as underlay.py reads it: layer multipolygons, building IS NOT NULL,
    # here for the whole island; cached); a lot with no footprint keeps the whole-lot rule
    if BUILDINGS.exists():
        bld = gpd.read_parquet(BUILDINGS)
    else:
        bb = tuple(gpd.GeoSeries([shapely.box(*land.total_bounds)], crs=32188).buffer(500).to_crs(4326).total_bounds)
        bld = pyogrio.read_dataframe(paths.need(PBF), layer="multipolygons", bbox=bb, where="building IS NOT NULL",
                                     columns=["building"]).to_crs(32188)
        bld["geometry"] = shapely.make_valid(bld.geometry.values)
        bld.to_parquet(BUILDINGS)
    bg = np.asarray(bld.geometry.values)
    tree = shapely.STRtree(bg)
    nr_used = np.flatnonzero(~res)
    fp_has = np.zeros(n, dtype=bool)
    fp_area = np.zeros(n)
    part_geom, part_unit = [], []
    for u in nr_used:
        cand_b = tree.query(geoms[u], predicate="intersects")
        if len(cand_b) == 0:
            continue
        inter = shapely.intersection(geoms[u], shapely.union_all(bg[cand_b]))
        parts = [q for q in shapely.get_parts(inter) if q.geom_type == "Polygon" and q.area >= 1.0]
        tot = sum(q.area for q in parts)
        if tot < FOOT_MIN_M2:
            continue
        fp_has[u] = True; fp_area[u] = tot
        part_geom += parts; part_unit += [u] * len(parts)
    part_geom = np.array(part_geom, dtype=object); part_unit = np.array(part_unit)
    shapely.prepare(part_geom)
    part_bounds = shapely.bounds(part_geom)
    part_rep = shapely.get_coordinates(shapely.point_on_surface(part_geom))
    part_area = shapely.area(part_geom)
    part_cum = np.cumsum(part_area)
    part_start = np.zeros(n); part_start[part_unit[::-1]] = (part_cum - part_area)[::-1]   # cumulative area before the unit's first part
    print(f"OpenStreetMap buildings on the island: {len(bld):,} polygons ({BUILDINGS.name}); non-residential lots with a "
          f"weight: {len(nr_used):,}, of which with a footprint of {FOOT_MIN_M2:g} m2 or more inside the lot "
          f"{int(fp_has.sum()):,} ({len(part_geom):,} parts, {fp_area.sum()/1e4:,.1f} ha of footprint for "
          f"{lot[fp_has].sum()/1e4:,.1f} ha of lot), without {int(len(nr_used) - fp_has.sum()):,} "
          f"({lot[nr_used][~fp_has[nr_used]].sum()/1e4:,.1f} ha of lot)")
    # the weight area of a non-residential unit:
    # (a) a non-residential unit's weight area is the smaller of the roll's area field and the area available for
    #     its dots (the footprint inside its polygon, or the polygon where it has no footprint); units sharing one
    #     polygon (condominium divisions) split the polygon's available area in proportion to their roll area;
    # (b) a unit whose polygon offers under AVAIL_MIN_M2 takes no dot, unless its FSA would be left with none
    poly_area = shapely.area(geoms)
    avail_poly = np.where(fp_has, fp_area, poly_area)
    nr_i = np.flatnonzero(~res)
    cen = shapely.get_coordinates(shapely.centroid(geoms[nr_i]))
    bnd = shapely.bounds(geoms[nr_i])
    pkey = pd.DataFrame(np.round(np.column_stack([cen, bnd, poly_area[nr_i]]), 2)).astype(str).agg("|".join, axis=1)
    grp_lot = pd.Series(lot[nr_i]).groupby(pkey.to_numpy()).transform("sum").to_numpy()
    grp_n = pd.Series(lot[nr_i]).groupby(pkey.to_numpy()).transform("size").to_numpy()
    unit_avail = np.zeros(n)                              # the unit's own share of the available area
    unit_avail[nr_i] = avail_poly[nr_i] * lot[nr_i] / grp_lot
    wlot = np.zeros(n)
    wlot[nr_i] = np.minimum(lot[nr_i], unit_avail[nr_i])
    small = np.zeros(n, dtype=bool)
    small[nr_i] = avail_poly[nr_i] < AVAIL_MIN_M2
    capped = int((wlot[nr_i] < lot[nr_i] - 1e-6).sum())
    print(f"non-residential lots: {len(nr_i):,}; sharing a polygon with another such unit {int((grp_n > 1).sum()):,} "
          f"(in {pkey[grp_n > 1].nunique():,} polygons); weight area below the roll's field (the available area is "
          f"smaller) {capped:,}; roll area {lot[nr_i].sum()/1e4:,.0f} ha, weight area {wlot[nr_i].sum()/1e4:,.0f} ha; "
          f"polygon's available area under {AVAIL_MIN_M2:g} m2: {int(small[nr_i].sum()):,} units")

    # ---- targets at the end of 2024
    chk = targets_by_pool()
    P = {"M": int(chk.M_target[2024]), "R": int(chk.R_target[2024])}
    sa = pd.read_csv(paths.TABLES / "final_fsa_choice.csv").set_index("FSA").n
    print(f"SAAQ 2024 by FSA: {len(sa)} FSAs, sum {int(sa.sum()):,}; the island at the end of 2024: {ISLAND_2024:,}; "
          f"factor {ISLAND_2024 / sa.sum():.6f}; pools: M {P['M']:,}, R {P['R']:,}")
    e24 = yr2 <= 2024
    no_saaq = sorted(set(fsa) - set(sa.index))
    if no_saaq:
        print(f"FSAs holding units but absent from the SAAQ table (target 0; their units receive no dot): {no_saaq}; "
              f"dwellings {int(dw[np.isin(fsa, no_saaq)].sum()):,}")
    no_units = sorted(f for f in sa.index if not ((fsa == f) & e24).any())
    print(f"FSAs of the SAAQ table with no unit of the placement built by 2024 ({len(no_units)}): "
          + ", ".join(f"{f} {int(sa[f]):,}" for f in no_units) + f"; their {int(sa[no_units].sum()):,} vehicles are "
          f"spread over the other FSAs in proportion")
    live = [f for f in sa.index if f not in no_units]
    tF = sa[live] * ISLAND_2024 / sa[live].sum()
    fi = pd.Series(np.arange(len(live)), index=live)
    f_idx = fi.reindex(fsa).fillna(-1).to_numpy().astype(int)
    used = f_idx >= 0
    pool_i = np.where(is_m, 0, 1)
    nF = len(live)
    Acell = np.zeros((nF, 2)); Lcell = np.zeros((nF, 2)); dwF_ = np.zeros(nF); nrN = np.zeros(nF)
    m_ = used & e24 & res
    np.add.at(Acell, (f_idx[m_], pool_i[m_]), base[m_]); np.add.at(dwF_, f_idx[m_], dw[m_])
    m_ = used & e24 & ~res
    # rule (b): the small units take no dot, unless every non-residential unit of the FSA is small
    all_small = pd.Series(small[m_]).groupby(f_idx[m_]).all()
    keep_fsa = set(all_small[all_small].index)
    drop_small = small & ~np.isin(f_idx, list(keep_fsa))
    wlot[drop_small] = 0.0
    print(f"units given weight 0 for an available area under {AVAIL_MIN_M2:g} m2 (in FSAs of the table, built by 2024): "
          f"{int((drop_small & m_).sum()):,}; FSAs whose non-residential units are ALL that small (kept): "
          + (", ".join(live[k_] for k_ in sorted(keep_fsa)) or "none"))
    np.add.at(Lcell, (f_idx[m_], pool_i[m_]), wlot[m_]); np.add.at(nrN, f_idx[m_], (wlot[m_] > 0))
    Lsum = Lcell.sum(axis=1)
    tv = tF.to_numpy()
    Atot = Acell.sum(axis=0)

    def solve(bm, scale=1.0):
        """Pool factors (bm, br) with the island's household amount unchanged: bm*A_M + br*A_R = A_M + A_R.
        Returns br, the factor a_F on residences, the excess E_F and the two pools' totals."""
        br = (Atot.sum() - bm * Atot[0]) / Atot[1]
        Hc = Acell * np.array([bm, br]) * scale               # the household amount by FSA and pool
        HF = Hc.sum(axis=1)
        E = np.maximum(tv - HF, 0.0)
        E = np.where(Lsum > 0, E, 0.0)                         # no non-residential lot: the excess stays on residences
        aF = np.divide(tv - E, HF, out=np.zeros(nF), where=HF > 0)
        lost = np.where(HF > 0, 0.0, tv - E)                   # an FSA with neither residences nor lots (none expected)
        pools = (Hc * aF[:, None]).sum(axis=0) + (np.divide(Lcell, Lsum[:, None], out=np.zeros_like(Lcell),
                                                            where=Lsum[:, None] > 0) * E[:, None]).sum(axis=0)
        return br, aF, E, pools, HF, lost

    lo_, hi_ = 0.05, Atot.sum() / Atot[0] - 1e-6
    f_lo, f_hi = solve(lo_)[3][0] - P["M"], solve(hi_)[3][0] - P["M"]
    print(f"pool factor: pool M's total at b_M = {lo_:g}: {solve(lo_)[3][0]:,.0f}; at b_M = {hi_:.4f}: {solve(hi_)[3][0]:,.0f}; "
          f"wanted {P['M']:,}")
    pool_exact = f_lo < 0 < f_hi
    if pool_exact:
        for _ in range(200):
            mid = (lo_ + hi_) / 2
            if solve(mid)[3][0] < P["M"]:
                lo_ = mid
            else:
                hi_ = mid
        bm = (lo_ + hi_) / 2
    else:
        bm = lo_ if abs(f_lo) < abs(f_hi) else hi_
        print("  THE POOL SPLIT CANNOT BE MET with the FSA margins by a pool factor alone")
    br, aF, E, pools, HF, lost = solve(bm)
    assert lost.sum() == 0
    b = np.array([bm, br])
    stuck = [live[k_] for k_ in range(nF) if aF[k_] > 1 + 1e-12]
    print(f"rule, end of 2024 (stated exactly): household amount of a residence = dwellings x modelled rate x its pool's "
          f"factor; the two factors are tied by leaving the island's household amount unchanged (b_M x {Atot[0]:,.0f} + "
          f"b_R x {Atot[1]:,.0f} = {Atot.sum():,.0f}) and the one free value is found by bisection so that pool M's total "
          f"is the published {P['M']:,}: b_M {bm:.6f}, b_R {br:.6f}; pool totals {pools[0]:,.2f} and {pools[1]:,.2f}. "
          f"Per FSA: where the scaled SAAQ count exceeds the household amount the excess goes on the FSA's "
          f"non-residential lots by lot area; where it is below, the residences are scaled down by count / amount; "
          f"so every FSA's margin is met exactly before rounding.")
    print(f"  household amount of the island {HF.sum():,.0f} against {ISLAND_2024:,} vehicles; FSAs with an excess "
          f"{int((E > 0).sum())} of {nF} (excess {E.sum():,.0f} dots = {100*E.sum()/ISLAND_2024:.2f} % of the island); FSAs "
          f"scaled down {int((aF < 1 - 1e-12).sum())} (factor: lowest {aF[aF > 0].min():.3f}, median {np.median(aF[aF > 0]):.3f})")
    print("  FSAs with an excess and no non-residential lot (the excess stays on residences): "
          + (", ".join(f"{f} factor {aF[fi[f]]:.3f}" for f in stuck) or "none"))
    pers = 789_355
    _, _, E2, _, HF2, _ = solve(bm, scale=pers / HF.sum())
    print(f"  for context only, NOT used: with the household amount scaled to the SAAQ's published personal-use count of "
          f"the island for 2024 ({pers:,}; same pool factors) the excess would be {E2.sum():,.0f} dots "
          f"({100*E2.sum()/ISLAND_2024:.1f} %)")
    W = np.zeros(n)
    m_ = used & res
    W[m_] = base[m_] * b[pool_i[m_]] * aF[f_idx[m_]]
    m_ = used & ~res
    W[m_] = (E / np.where(Lsum > 0, Lsum, 1.0))[f_idx[m_]] * wlot[m_]
    used = used & (W > 0)
    grp = f_idx * 2 + (~res).astype(int)
    print(f"units with a weight: {int(used.sum()):,} (residential {int((used & res).sum()):,}, non-residential lots "
          f"{int((used & ~res).sum()):,}); non-residential lots in FSAs without an excess receive no dot: "
          f"{int((~used & ~res).sum()):,}")
    print("  earlier years: the weights of the end of 2024 are held fixed (a residence: its household amount x its "
          "FSA's scaling; a non-residential lot: its FSA's excess x its share of the FSA's non-residential lot area), "
          "and each year's pool total is shared in proportion among the units existing that year")

    # ---- keys: cumulative rounding inside each (group, pool) cell at the level of 2024, in a random order
    key = rng.random(n)
    order = rng.permutation(n)
    order = order[used[order] & e24[order]]
    cid = grp[order] * 2 + pool_i[order]
    o2 = order[np.argsort(cid, kind="stable")]
    cs = np.cumsum(W[o2])
    cid2 = grp[o2] * 2 + pool_i[o2]
    first = np.r_[True, cid2[1:] != cid2[:-1]]
    start = np.maximum.accumulate(np.where(first, np.r_[0.0, cs[:-1]], 0.0))
    before = np.r_[0.0, cs[:-1]] - start                  # weight before the unit, inside its cell
    offs = rng.random(int(first.sum()))[np.cumsum(first) - 1]
    key[o2] = np.mod(before + offs, 1.0)

    # ---- the dots of each pool
    rep32 = rep.astype(np.float32).astype(np.float64)
    rep_on_land = shapely.contains_xy(allland, rep32[:, 0], rep32[:, 1])

    def draw(ui):
        """One position for each unit index of ui: x, y (float32) and the counts of redraws."""
        x = np.empty(len(ui), dtype=np.float32); yv = np.empty(len(ui), dtype=np.float32)
        pending = np.arange(len(ui))
        redrawn = 0
        fp_fallback = 0
        for attempt in range(LAND_TRIES):
            if len(pending) == 0:
                break
            px, py, _ = sample_points(rng, geoms, bounds, rep, ui[pending])
            fm_ = fp_has[ui[pending]]
            if fm_.any():                                  # inside a footprint: a part drawn by area, a point in it
                uf = ui[pending][fm_]
                pidx = np.searchsorted(part_cum, part_start[uf] + rng.random(len(uf)) * fp_area[uf], side="right")
                pidx = np.minimum(pidx, len(part_geom) - 1)
                bad_ = part_unit[pidx] != uf               # rounding at a unit's last part
                pidx[bad_] -= 1
                assert (part_unit[pidx] == uf).all()
                fx, fy, nfb = sample_points(rng, part_geom, part_bounds, part_rep, pidx)
                px[fm_] = fx; py[fm_] = fy
                fp_fallback += nfb
            rr = OFFSET_M * np.sqrt(rng.random(len(pending))) * res[ui[pending]]      # no offset on a non-residential lot
            th = 2 * np.pi * rng.random(len(pending))
            qx = (px + rr * np.cos(th)).astype(np.float32); qy = (py + rr * np.sin(th)).astype(np.float32)
            ok = shapely.contains_xy(allland, qx.astype(np.float64), qy.astype(np.float64))
            x[pending[ok]] = qx[ok]; yv[pending[ok]] = qy[ok]
            if attempt == 0:
                redrawn = int((~ok).sum())
            pending = pending[~ok]
        n_rep = len(pending)
        n_rep_off = 0
        if n_rep:
            x[pending] = rep[ui[pending], 0].astype(np.float32); yv[pending] = rep[ui[pending], 1].astype(np.float32)
            bad = pending[~rep_on_land[ui[pending]]]
            n_rep_off = len(bad)
            for b_ in bad:                                 # the representative point itself is off the land layer:
                p_ = shapely.Point(rep[ui[b_]])            # the nearest point of the land, moved 1 m inland
                q_ = shapely.ops.nearest_points(allland, p_)[0]
                c_ = shapely.get_coordinates(q_)[0]
                d_ = c_ - rep[ui[b_]]
                nrm = np.hypot(*d_) or 1.0
                c2 = c_ + d_ / nrm * 1.0
                x[b_], yv[b_] = np.float32(c2[0]), np.float32(c2[1])
        return x, yv, redrawn, n_rep, n_rep_off, fp_fallback

    rows_out = []
    yrows = []
    first_pos = None
    for pname, pi in (("M", 0), ("R", 1)):
        uu = np.flatnonzero(used & (pool_i == pi))
        Wp, yp, kp = W[uu], yr2[uu], key[uu]
        T = chk[f"{pname}_target"].to_numpy().astype(np.int64)
        order_y = np.argsort(yp, kind="stable")
        cumW = np.cumsum(Wp[order_y]); ysort = yp[order_y]
        S = np.array([cumW[np.searchsorted(ysort, y, side="right") - 1] if (ysort <= y).any() else 0.0
                      for y in range(1899, 2026)])
        level = np.divide(T, S, out=np.zeros(len(T)), where=S > 0)
        cap = 1.25 * level.max() + 3.0 / Wp.max()
        K = np.floor(cap * Wp + kp).astype(np.int64)
        cu = np.repeat(np.arange(len(uu)), K)             # the candidates: unit (index in the pool), k = 1..K
        ck = np.concatenate([np.arange(1, k_ + 1) for k_ in K[K > 0]]) if K.sum() else np.zeros(0, dtype=np.int64)
        theta = (ck - kp[cu]) / Wp[cu]
        cy = yp[cu]
        if pname == "M":
            # the first automobile: the dot of smallest threshold among the units built by 1899; it is made
            # permanent (threshold 0) so that it is never removed when later units dilute its unit's share
            assert T[0] == 1
            e0 = np.flatnonzero(cy <= 1899)
            i0 = e0[np.argmin(theta[e0])]
            theta[i0] = 0.0
        else:
            assert T[0] == 0
        so = np.argsort(theta, kind="stable")
        theta, cu, cy = theta[so], cu[so], cy[so]
        nc = len(theta)
        prev = np.zeros(nc, dtype=bool)
        row_of = np.full(nc, -1, dtype=np.int64)
        b_list, d_list, c_list = [], [], []               # per row: birth, death, candidate
        nrow = 0
        death = []
        for yi, y in enumerate(range(1899, 2026)):
            el = cy <= y
            if T[yi] == 0:
                alive = np.zeros(nc, dtype=bool); cut = 0.0
            else:
                csum = np.cumsum(el)
                idx = int(np.searchsorted(csum, T[yi]))
                assert idx < nc, f"{y} pool {pname}: not enough candidate dots (raise the cap)"
                alive = el.copy(); alive[idx + 1:] = False
                cut = float(theta[idx])
            assert int(alive.sum()) == T[yi]
            born = np.flatnonzero(alive & ~prev)          # ascending threshold
            died = np.flatnonzero(prev & ~alive)[::-1]    # descending threshold: the least entitled first
            if len(born):
                bt = y + (np.arange(len(born)) + 1) / len(born)
                if y == 1899:
                    assert pname == "M" and len(born) == 1
                    bt = np.array([FIRST_DOT_TIME])
                row_of[born] = nrow + np.arange(len(born))
                b_list.append(bt); c_list.append(born)
                death.extend([np.inf] * len(born))
                nrow += len(born)
            if len(died):
                dt = y + (np.arange(len(died)) + 1) / len(died)
                dr = row_of[died]
                for r_, t_ in zip(dr, dt):
                    death[r_] = t_
            yrows.append(dict(year=y, pool=pname, target=int(T[yi]), eligible_weight=float(S[yi]), level=cut,
                              born=len(born), removed=len(died),
                              removed_not_built_this_year=0))
            prev = alive
        birth = np.concatenate(b_list); cand = np.concatenate(c_list)
        death = np.array(death)
        print(f"pool {pname}: {len(uu):,} units with a weight; candidate dots {nc:,} (cap {cap:.4f}, highest level "
              f"{max(r['level'] for r in yrows if r['pool'] == pname):.4f}); lives {nrow:,}; distinct dots "
              f"{len(np.unique(cand)):,}; dots with more than one life {int((np.bincount(cand, minlength=nc) > 1).sum()):,}")
        # positions: one per distinct candidate dot
        dc = np.unique(cand)
        ui = uu[cu[dc]]                                   # unit (index in g) of each distinct dot
        # on a non-residential lot every LIFE has its own point (a dot born again is drawn anew)
        pos = np.searchsorted(dc, cand)
        firstlife = np.zeros(len(cand), dtype=bool)
        firstlife[np.unique(pos, return_index=True)[1]] = True
        extra = np.flatnonzero(~firstlife & ~res[ui[pos]])
        pos[extra] = len(dc) + np.arange(len(extra))
        ui = np.concatenate([ui, uu[cu[cand[extra]]]])
        x, yv, redrawn, n_rep, n_rep_off, fp_fallback = draw(ui)
        print(f"  positions inside a footprint: {int(fp_has[ui].sum()):,}; on a whole non-residential lot (no "
              f"footprint): {int((~res[ui] & ~fp_has[ui]).sum()):,}; footprint draws that took the part's "
              f"representative point after {MAX_TRIES} tries: {fp_fallback}")
        print(f"  positions: {len(ui):,} ({len(extra):,} of them later lives on non-residential lots); off the land layer at the first draw and drawn again: {redrawn:,}; put on the "
              f"unit's representative point after {LAND_TRIES} tries: {n_rep}; of which the representative point was "
              f"itself off the land layer (moved to the nearest land): {n_rep_off}")
        rows_out.append(pd.DataFrame(dict(x=x[pos], y=yv[pos], pool=pname, birth=birth, death=death,
                                          unit=ui[pos], year0=np.floor(birth - 1e-9).astype(int))))
        if pname == "M":
            first_pos = (float(x[pos][0]), float(yv[pos][0]))
        print(f"  ({time.time()-t0:.0f} s)")

    dots = pd.concat(rows_out, ignore_index=True)
    # no two rows of non-residential lots at the same stored position (stronger than « simultaneously living »)
    nrr = np.flatnonzero(~res[dots.unit.to_numpy()])
    n_dup_first = None
    for it_ in range(50):
        kk = pd.Series(list(zip(dots.x.to_numpy()[nrr], dots.y.to_numpy()[nrr])))
        dup = nrr[kk.duplicated().to_numpy()]
        if n_dup_first is None:
            n_dup_first = len(dup)
        if len(dup) == 0:
            break
        nx, ny, *_ = draw(dots.unit.to_numpy()[dup])
        dots.loc[dup, "x"] = nx; dots.loc[dup, "y"] = ny
    assert len(dup) == 0, f"{len(dup)} rows of non-residential lots still share a stored position"
    print(f"non-residential lots: rows sharing a stored position after the first draw {n_dup_first}; drawn again "
          f"until none ({it_} pass(es)); ASSERT OK: no two rows on non-residential lots at the same stored position")
    # row order: by year of birth, pool M before R, birth time
    dots["pool_o"] = (dots.pool == "R").astype(int)
    dots = dots.sort_values(["year0", "pool_o", "birth"], kind="stable").reset_index(drop=True)
    # stack_pos: a slot per pool; a new dot takes the lowest slot free at the start of its year of birth (the slots
    # freed by that year's removals are given again from the next year on), so no two living dots of a pool ever
    # share a slot. (The living do not always hold exactly the slots 0..n-1: that cannot hold in the years when
    # more dots are removed than born. No drawing code reads this column.)
    sp = np.empty(len(dots), dtype=np.int64)
    contiguous = {"M": 0, "R": 0}
    for pname in ("M", "R"):
        d = dots[dots.pool == pname]
        free, top = [], 0
        by_birth = d.groupby("year0").indices
        dy = np.where(np.isinf(d.death.to_numpy()), 9999, np.ceil(d.death.to_numpy() - 1e-9) - 1).astype(int)
        by_death = pd.Series(np.arange(len(d))).groupby(dy).indices
        loc = d.index.to_numpy()
        slots = np.empty(len(d), dtype=np.int64)
        living = 0
        for y in range(1899, 2026):
            for i in by_birth.get(y, []):
                if free:
                    slots[i] = heapq.heappop(free)
                else:
                    slots[i] = top; top += 1
            for i in by_death.get(y, []):
                heapq.heappush(free, int(slots[i]))
            living += len(by_birth.get(y, [])) - len(by_death.get(y, []))
            contiguous[pname] += int(living == top - 0 and not free)
        sp[loc] = slots
    dots["stack_pos"] = sp
    unit_of = dots.unit.to_numpy()
    out = dots[["x", "y", "pool", "birth", "death", "stack_pos"]].copy()
    out["pool"] = out["pool"].astype("category")
    out["x"] = out.x.astype(np.float32); out["y"] = out.y.astype(np.float32)

    # ---- assertions
    layout = {"x": "float32", "y": "float32", "pool": "category", "birth": "float64", "death": "float64", "stack_pos": "int64"}
    assert {c_: str(out[c_].dtype) for c_ in out.columns} == layout, {c_: str(out[c_].dtype) for c_ in out.columns}
    assert out.pool.cat.categories.tolist() == ["M", "R"]
    bb = out.birth.to_numpy(); dd = out.death.to_numpy(); pm = (out.pool == "M").to_numpy()
    assert (dd > bb).all() and bb.min() == FIRST_DOT_TIME and bb.max() <= 2026.0
    assert out.birth.iloc[0] == FIRST_DOT_TIME and out.pool.iloc[0] == "M"
    for y in range(1899, 2026):
        al = (bb <= y + 1) & (dd > y + 1)
        assert int((al & pm).sum()) == int(chk.M_target[y]) and int((al & ~pm).sum()) == int(chk.R_target[y]), y
        for mk in (pm, ~pm):
            s_ = out.stack_pos.to_numpy()[al & mk]
            assert len(np.unique(s_)) == len(s_), f"{y}: two living dots share a slot"
    al99 = (bb <= 1900.0) & (dd > 1900.0)
    assert int(al99.sum()) == 1 and np.isinf(dd[0]), "the first automobile's dot"
    print(f"ASSERT OK: living dots == the record's value and the pools' split at all 127 year ends; exactly one dot at "
          f"the end of 1899, the first row, never removed; the columns and types of the file's layout; "
          f"no two living dots of a pool share a slot at any year end")
    print(f"  slots: year ends at which a pool's living dots hold exactly 0..n-1: M {contiguous['M']} of 127, R "
          f"{contiguous['R']} of 127")
    X64 = out.x.to_numpy().astype(np.float64); Y64 = out.y.to_numpy().astype(np.float64)
    onl = shapely.contains_xy(allland, X64, Y64)
    assert onl.all(), f"{int((~onl).sum())} dots off the land layer"
    dist = shapely.distance(geoms[unit_of], shapely.points(X64, Y64))
    assert dist.max() <= 30.0, f"a dot {dist.max():.1f} m from its unit's lot"
    nr_rows = ~res[unit_of]
    assert dist[nr_rows].max(initial=0.0) <= 0.6, "a dot of a non-residential lot outside the lot"
    print(f"  rows on non-residential lots: {int(nr_rows.sum()):,}; their largest distance to the lot "
          f"{dist[nr_rows].max(initial=0.0):.2f} m (the stored coordinates are on a 0.5 m grid)")
    print(f"ASSERT OK: all {len(out):,} rows on the land layer; the largest distance from a dot to its unit's lot "
          f"{dist.max():.2f} m (limit 30 m); inside the lot: {100*float((dist == 0).mean()):.1f} %")

    # ---- the end of 2024 by FSA
    al24 = (bb <= 2025.0) & (dd > 2025.0)
    u24 = unit_of[al24]
    by_unit = pd.Series(1, index=fsa[u24]).groupby(level=0).sum()
    on_nr = pd.Series((~res[u24]).astype(int), index=fsa[u24]).groupby(level=0).sum()
    nr_used = pd.Series(fsa[np.unique(u24[~res[u24]])]).value_counts()
    fp = gpd.read_file(paths.need(FSA_SHP), columns=["FSA"]).to_crs(32188)
    fp = fp[fp.FSA.str.startswith("H")].dissolve("FSA").reset_index()

    def by_point(xs, ys):
        pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(xs, ys), crs=32188)
        h = gpd.sjoin(pts, fp[["FSA", "geometry"]], predicate="within", how="left")
        h = h[~h.index.duplicated()]
        return h.FSA.value_counts(), int(h.FSA.isna().sum())
    new_pt, new_none = by_point(X64[al24], Y64[al24])
    scaled_all = sa * ISLAND_2024 / sa.sum()
    tab = pd.DataFrame({"saaq_n": sa, "scaled_target": scaled_all.round(1)})
    tab["target_used"] = tF.reindex(sa.index).round(1)
    tab["dots_v12_by_unit"] = by_unit.reindex(sa.index).fillna(0).astype(int)
    tab["dots_v12_by_point"] = new_pt.reindex(sa.index).fillna(0).astype(int)
    ser = lambda v: pd.Series(v, index=live).reindex(sa.index)
    tab["dwellings_2024"] = ser(dwF_).fillna(0).astype(int)
    tab["household_amount"] = ser(HF).round(1)
    tab["residences_factor"] = ser(aF).round(4)
    tab["excess_to_non_residential"] = ser(E).round(1)
    tab["dots_on_residences"] = (tab.dots_v12_by_unit - on_nr.reindex(sa.index).fillna(0)).astype(int)
    tab["dots_on_non_residential_lots"] = on_nr.reindex(sa.index).fillna(0).astype(int)
    tab["non_residential_lots_in_fsa"] = ser(nrN).fillna(0).astype(int)
    tab["non_residential_lots_used"] = nr_used.reindex(sa.index).fillna(0).astype(int)
    tab["non_residential_lot_area_ha"] = (ser(Lsum) / 1e4).round(2)
    tab["dots_per_ha_of_non_residential_lot"] = (tab.dots_on_non_residential_lots /
                                                 tab.non_residential_lot_area_ha.where(tab.non_residential_lot_area_ha > 0)).round(1)
    tab["difference_by_unit"] = (tab.dots_v12_by_unit - tab.target_used.fillna(0)).round(1)
    tab.index.name = "FSA"
    tab.to_csv(FSA_CHECK)
    dv = (tab.dots_v12_by_unit - tab.target_used).dropna().abs()
    print(f"end of 2024, dots by FSA (by the unit's FSA) against the target used ({len(dv)} FSAs): largest absolute "
          f"difference {dv.max():.1f} dots, median {dv.median():.2f}")
    off = tab[(tab.target_used.notna()) & ((tab.dots_v12_by_unit - tab.target_used).abs() > 20)
              & ((tab.dots_v12_by_unit - tab.target_used).abs() > 0.01 * tab.target_used)]
    print("  FSAs off by more than 1 % and 20 dots: " + (", ".join(f"{f} {int(r.dots_v12_by_unit):,} against "
          f"{r.target_used:,.1f}" for f, r in off.iterrows()) or "none"))
    dvs = (tab.dots_v12_by_unit - tab.scaled_target).abs()
    print(f"  against the plainly scaled SAAQ count (all {len(tab)} FSAs, those with no unit included): largest "
          f"{dvs.max():.1f}, median {dvs.median():.2f}")
    dp = (tab.dots_v12_by_point - tab.target_used).dropna().abs()
    print(f"  by the dot's own point in the FSA polygons (the offset moves some across a limit): largest {dp.max():.0f}, "
          f"median {dp.median():.1f}; dots in no H polygon: {new_none}")
    mv_new = (tab.dots_v12_by_point - tab.scaled_target).clip(lower=0).sum()
    print(f"  dots that would have to change FSA to match the scaled SAAQ counts (by point): "
          f"{mv_new:,.0f} ({100*mv_new/ISLAND_2024:.2f} %)")
    nrd = int(tab.dots_on_non_residential_lots.sum())
    print(f"dots on non-residential lots at the end of 2024: {nrd:,} of {ISLAND_2024:,} = {100*nrd/ISLAND_2024:.2f} % "
          f"(in {int((tab.dots_on_non_residential_lots > 0).sum())} FSAs)")
    ex = tab[tab.dots_on_non_residential_lots > 0].sort_values("dots_on_non_residential_lots", ascending=False)
    print("FSAs with an excess: FSA, target, household amount, dots on residences, dots on non-residential lots, lots "
          "(used), their lot area in ha, dots per ha")
    for f, r in ex.iterrows():
        print(f"  {f}: {r.target_used:>9,.1f} {r.household_amount:>9,.1f} {int(r.dots_on_residences):>7,} "
              f"{int(r.dots_on_non_residential_lots):>7,} {int(r.non_residential_lots_in_fsa):>5,} "
              f"({int(r.non_residential_lots_used):,}) {r.non_residential_lot_area_ha:>8,.1f} {r.dots_per_ha_of_non_residential_lot:>8,.1f}")
    print("the ten FSAs with the most dots per hectare of non-residential lot: " + "; ".join(
        f"{f} {r.dots_per_ha_of_non_residential_lot:,.1f} ({int(r.dots_on_non_residential_lots):,} dots on {r.non_residential_lot_area_ha:,.1f} ha)"
        for f, r in ex.sort_values("dots_per_ha_of_non_residential_lot", ascending=False).head(10).iterrows()))
    u_nr, c_nr = np.unique(u24[~res[u24]], return_counts=True)
    hf = fp_has[u_nr]
    print(f"end of 2024: dots on non-residential lots inside a footprint {int(c_nr[hf].sum()):,} (on {int(hf.sum()):,} "
          f"lots); on a whole lot with no footprint {int(c_nr[~hf].sum()):,} (on {int((~hf).sum()):,} lots)")
    dens_lot = c_nr / (lot[u_nr] / 1e4)
    dens_fp = np.where(hf, c_nr / np.where(hf, fp_area[u_nr], 1.0) * 1e4, np.nan)
    big = c_nr >= 20
    print(f"  dots per hectare, lots with 20 dots or more ({int(big.sum()):,}): by lot area "
          f"median {np.median(dens_lot[big]):,.0f}, largest {dens_lot[big].max():,.0f}; by footprint area (lots with a "
          f"footprint) median {np.nanmedian(dens_fp[big]):,.0f}, largest {np.nanmax(dens_fp[big]):,.0f}; all lots with "
          f"a footprint, any number of dots: largest {np.nanmax(dens_fp):,.0f}")
    o_ = np.argsort(-np.where(big & hf, dens_fp, -1))[:10]
    print("  the ten densest lots (20 dots or more) by footprint: " + "; ".join(
        f"{fsa[u_nr[k_]]} {g['LIBELLE_UTILISATION'].iloc[u_nr[k_]][:32]}: {c_nr[k_]:,} dots on {fp_area[u_nr[k_]]:,.0f} m2 of "
        f"footprint ({dens_fp[k_]:,.0f} a ha; lot {lot[u_nr[k_]]:,.0f} m2, {dens_lot[k_]:,.0f} a ha)" for k_ in o_))
    o_ = np.argsort(-c_nr)[:8]
    print("the non-residential lots with the most dots: " + "; ".join(
        f"{fsa[u_nr[k_]]} {g['LIBELLE_UTILISATION'].iloc[u_nr[k_]][:40]}: {c_nr[k_]:,} dots on {lot[u_nr[k_]]/1e4:,.1f} ha"
        for k_ in o_))

    # ---- piles on non-residential lots, end of 2025
    from scipy.spatial import cKDTree
    al25 = (bb <= 2026.0) & (dd > 2026.0)
    nr25 = al25 & ~res[unit_of]
    pts = np.column_stack([X64[nr25], Y64[nr25]])
    tr = cKDTree(pts)
    cnt2 = tr.query_ball_point(pts, 2.0, return_length=True)
    print(f"end of 2025: {int(nr25.sum()):,} living dots on non-residential lots; the largest number within 2 m of one "
          f"of them (itself included): {int(cnt2.max())}; dots with 10 or more within 2 m: {int((cnt2 >= 10).sum()):,}; "
          f"exact shared stored positions among them: {int(pd.DataFrame(pts).duplicated().sum())}")
    u5, c5 = np.unique(unit_of[nr25], return_counts=True)
    per = unit_avail[u5] / c5
    o_ = np.argsort(per)[:10]
    print("  the ten non-residential units with the least available m2 a dot: " + "; ".join(
        f"{fsa[u5[k_]]}: {c5[k_]:,} dots, {unit_avail[u5[k_]]:,.0f} m2 ({per[k_]:.1f} m2 a dot)" for k_ in o_))
    den = per < 39.4
    kmax = int(np.argmax(np.where(den, c5, -1)))
    print(f"  units with under 39.4 m2 a dot: {int(den.sum()):,}, holding {int(c5[den].sum()):,} dots; the largest: "
          f"{fsa[u5[kmax]]}, {g['LIBELLE_UTILISATION'].iloc[u5[kmax]][:40]}, {c5[kmax]:,} dots on {unit_avail[u5[kmax]]:,.0f} m2")
    assert not small[u5][~np.isin(f_idx[u5], list(keep_fsa))].any(), "a dot on a unit under the minimum available area"

    # ---- removals while the pool's total rises, by decade
    yt = pd.DataFrame(yrows)
    yt["target_change"] = yt.groupby("pool").target.diff().fillna(yt.target)
    yt = yt.drop(columns="removed_not_built_this_year")
    yt.round({"eligible_weight": 1, "level": 6}).to_csv(YEAR_CHECK, index=False)
    yt["decade"] = (yt.year // 10) * 10
    rising = yt[yt.target_change > 0]
    print("removals in years when the pool's total rises (« moves »), by decade:")
    print("  decade: dots removed in such pool-years; living dots at the decade's last year end; share; share a year")
    tot_end = chk.total_target
    for dec, d_ in rising.groupby("decade"):
        last = min(dec + 9, 2025)
        ny = len(set(d_.year))
        print(f"  {dec}s: {int(d_.removed.sum()):>8,}; {int(tot_end[last]):>9,}; {100*d_.removed.sum()/tot_end[last]:6.2f} %; "
              f"{100*d_.removed.sum()/tot_end[last]/max(ny,1):5.2f} % a year over {ny} year(s)")
    worst = rising.sort_values("removed", ascending=False).head(8)
    print("  the largest: " + "; ".join(f"{int(r.year)} pool {r.pool}: {int(r.removed):,} removed, {int(r.born):,} born, "
                                       f"total {int(r.target_change):+,}" for r in worst.itertuples()))
    falling = yt[yt.target_change <= 0]
    print(f"  all years: lives {len(out):,}; removed in a rising pool-year {int(rising.removed.sum()):,}; removed in "
          f"a falling pool-year {int(falling.removed.sum()):,}")
    DOTS.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(DOTS, index=False)
    print(f"files: {DOTS} ({DOTS.stat().st_size/1e6:.1f} MB), {FSA_CHECK}, {YEAR_CHECK}")
    print(f"run time: {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
