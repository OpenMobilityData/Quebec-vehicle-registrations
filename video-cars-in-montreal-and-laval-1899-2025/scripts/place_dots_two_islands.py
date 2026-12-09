"""The dots of the video « Cars in Montréal and Laval, 1899–2025 » (README, section 2). A MODEL, labelled so: the
position of a dot is an illustration, not an observation.

Three pools: M (municipality of Montréal), R (the fifteen other municipalities of the island), L (Laval).

THE ISLAND (pools M and R): the dots file of the video of the island alone (the companion folder's
place_dots_v12.py writes it) is READ and kept row for row. The island's yearly totals are unchanged except at the
ends of 1943-1946, where the number shown is one printed row for the two islands and Laval's part (an
interpolation, a model) is taken out of the island's dots. Instead of running the island's placement again with
four changed targets (its positions are drawn from one random stream in the order of the dots that ever live, so
any change of target would move dots in every later year), a random subset of the island's dots is taken out
during 1943-1946 and put back during 1947, at the same positions:
  - candidates: rows living without a break from the end of 1942 to the end of 1947 (the first automobile's dot
    excluded); pool by pool, in proportion to the pools' targets of each year end;
  - a row taken out in year Y dies at Y + (j+1)/k (the j-th of k that pool-year, as the placement spreads its own
    removals) and a second row at the same position is born at 1947 + (j+1)/k (or in an earlier year, if a pool's
    number taken out had to fall), keeping the first row's slot;
  so at every year end except 1943-1946 the living island dots are exactly those of the island's file.

LAVAL (pool L): the scheme of the island's place_dots_v12.py (same functions of thresholds and keys, one pool, no
pool factor), on the units of Québec's georeferenced assessment roll of 2026, municipality 65005 (a POINT a unit):
  residence = a unit with one dwelling or more; household amount = dwellings x the corridor model's rate for its
  2021 dissemination area (census division 2465; an area with no estimate takes the dwelling-weighted mean of its
  postal area); per postal area (FSA) at the end of 2024 the dots are in proportion to the SAAQ's 2024 count
  (region 13 by FSA: tables/saaq_2024_laval_by_fsa.csv) and the pool's total is Laval's value; where the FSA's
  scaled count exceeds its household amount the excess goes on non-residential units, weighted by lot area
  (rl0302a) capped by the area available for the dots: the OpenStreetMap building outline nearest the unit's point
  within 50 m (shared among the units that have the same nearest outline in proportion to their lot area), or a
  disc of 15 m around the point where there is none; a unit with under 40 m2 available takes none.
  Positions: a residence's dots within 25 m of the OpenStreetMap building outline nearest its point (within 50 m;
  the outline buffered by 25 m, as the island's dots lie within 25 m of the lot), or within 25 m of the point where
  there is no outline; a non-residential unit's inside its outline, or within 15 m of its point; on Laval's land
  layer (drawn again up to 20 times, then the point itself); a dot keeps its position for its life; no two rows of
  the pool share a stored position.
  Two earlier rules for the residences, tried and set aside, can be run for comparison (they write other files and
  leave the final ones alone): --rule-point-disc (every residence's dots within 25 m of the unit's point) and
  --rule-inside-outline (inside the building outline itself).
Seed 20261208 (two separate streams: [seed, 1] the island's subset, [seed, 2] Laval).

Inputs: see scripts/paths.py (VLR_CACHE for the island's dots file and land layer, VLR_QC_ROLL, VLR_CENSUS_DA,
VLR_FSA_POLYGONS, VLR_OSM, VLR_CORRIDOR_REPO) and the tables of this folder and of the companion folder.
Outputs (the coordinates only in the folder of VLR_CACHE2, never in the repository):
  dots_two_islands_final.parquet   x, y (float32, EPSG:32188), pool (M, R, L), birth, death, stack_pos
  land_laval_32188.parquet         Laval's land (census boundary of division 2465 less OpenStreetMap water)
  laval_units_32188.parquet        the roll's units of Laval (point and seven fields, no identifier)
  osm_laval_buildings_32188.parquet
  tables/dots_by_year_check_two_islands.csv  targets and living dots by pool, 127 year ends
  tables/placement_laval_fsa_check.csv       per FSA: figures only
  tables/placement_laval_by_year.csv         per year: level, births, removals
  tables/crowded_outlines_ten_worst.csv      the ten buffered outlines with the least area a dot (figures only)
Run: python scripts/place_dots_two_islands.py
"""
import heapq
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
from scipy.spatial import cKDTree

SEED = 20261208
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths                                                  # noqa: E402

CACHE = paths.CACHE2
GPKG = paths.QC_ROLL
DA_SHP = paths.CENSUS_DA
FSA_SHP = paths.FSA_POLYGONS
CORRIDOR = paths.CORRIDOR_REPO                      # read only
PBF = paths.OSM
POSTED = paths.ISLAND_DOTS                          # the island's dots file: read only
ISLAND_LAND = paths.LAND                            # read only
LAND_L = paths.LAND_LAVAL
UNITS = paths.LAVAL_UNITS
BUILDINGS = paths.LAVAL_BUILDINGS
# The rule for a residence's dots: placed uniformly inside its building outline BUFFERED BY 25 m (within 25 m of the
# outline, as the island's dots lie within 25 m of the lot), on land; within 25 m of the unit's point where there
# is no outline within 50 m; non-residential dots stay inside the outline. This is the file the video is drawn from.
# Two earlier rules, tried and set aside: --rule-point-disc (every residence within 25 m of its point) and
# --rule-inside-outline (inside the outline itself); each writes its own dots file and its own tables in VLR_OUT.
RULE_DISC = "--rule-point-disc" in sys.argv
RULE_INSIDE = "--rule-inside-outline" in sys.argv
DOTS = (CACHE / "dots_two_islands_point_disc.parquet" if RULE_DISC else CACHE / "dots_two_islands_inside_outline.parquet"
        if RULE_INSIDE else paths.DOTS)
SFX = "_point_disc" if RULE_DISC else "_inside_outline" if RULE_INSIDE else ""
TABLES_OUT = paths.out_dir("tables" + SFX) if SFX else paths.TABLES      # the final rule's tables are this folder's
BUFFER_M = 0.0 if (RULE_DISC or RULE_INSIDE) else 25.0
CROWDED_M2 = 10.0           # an outline with less than this for each of its dots is reported (the rule is not changed)
WATER_MIN_M2 = 20_000       # as render_stills.build_land
LAVAL_2024 = 308_593
OFFSET_M = 25.0
NO_OUTLINE_M = 15.0
OUTLINE_WITHIN_M = 50.0
AVAIL_MIN_M2 = 40.0
LAND_TRIES = 20
MAX_TRIES = 50
# use codes (CUBF) left out of the non-residential units. As the island's place_dots_v12.py: condominium parking and
# storage (1921, 1922, 1923, 4631, 4632), vacant land and water (9xxx), roads (45xx), railways (411x), parks
# (76xx), golf and outdoor recreation (74xx except arenas 745x), cemeteries (6242). Added here:
# every parking use (46xx).
OPEN_PREFIXES = ("9", "45", "46", "411", "76", "741", "742", "743", "744", "746", "747", "748", "749")
OPEN_CODES = {"6242", "1921", "1922", "1923"}


def laval_land():
    """Laval's land: the 2021 dissemination areas of census division 2465 dissolved, less OpenStreetMap water
    bodies of 20,000 m2 or more (the rule of render_stills.build_land, the same extract)."""
    if LAND_L.exists():
        return gpd.read_parquet(LAND_L)
    da = gpd.read_file(paths.need(DA_SHP), columns=["DAUID"], where="DAUID LIKE '2465%'").to_crs(32188)
    out = shapely.make_valid(shapely.union_all(da.geometry.values))
    b = da.to_crs(4326).total_bounds
    wat = pyogrio.read_dataframe(paths.need(PBF), layer="multipolygons", bbox=(b[0] - 0.02, b[1] - 0.02, b[2] + 0.02, b[3] + 0.02),
                                 where="\"natural\"='water'", columns=["natural"]).to_crs(32188)
    wat["geometry"] = shapely.make_valid(wat.geometry.values)
    wat = wat[wat.area >= WATER_MIN_M2]
    land = out.difference(shapely.union_all(wat.geometry.values))
    g = gpd.GeoDataFrame(dict(muni=["Laval"], boundary_km2=[out.area / 1e6], land_km2=[land.area / 1e6],
                              n_da=[len(da)], n_water=[len(wat)]), geometry=[land], crs=32188)
    g.to_parquet(LAND_L)
    return g


def load_units():
    if UNITS.exists():
        return gpd.read_parquet(UNITS)
    con = sqlite3.connect(f"file:{paths.need(GPKG)}?mode=ro", uri=True)
    a = pd.read_sql("select mat18, rl0105a, rl0302a, rl0307a, rl0307b, rl0308a, rl0311a from b05v_unite_evaln_2026 "
                    "where code_mun = '65005'", con)
    con.close()
    p = pyogrio.read_dataframe(GPKG, layer="rol_unite_p_2026", where="code_mun = '65005'", columns=["mat18"])
    assert len(p) == len(a) == 154_876 and p.mat18.is_unique and a.mat18.is_unique
    p = p.to_crs(32188)
    xy = np.array([shapely.get_coordinates(g_)[0][:2] for g_ in p.geometry.values])
    assert all(len(shapely.get_coordinates(g_)) == 1 for g_ in p.geometry.values), "a unit with more than one point"
    m = a.merge(pd.DataFrame(dict(mat18=p.mat18.values, x=xy[:, 0], y=xy[:, 1])), on="mat18", how="left")
    assert m.x.notna().all()
    m = m.sample(frac=1.0, random_state=SEED).reset_index(drop=True)        # no trace of the roll's order
    g = gpd.GeoDataFrame(m.drop(columns=["mat18", "x", "y"]), geometry=gpd.points_from_xy(m.x, m.y), crs=32188)
    g.to_parquet(UNITS)
    return g


def modelled_rates():
    """As place_dots_v12.modelled_rates, for the dissemination areas of census division 2465. The model is the
    corridor analysis's, fitted across 114 postal areas beginning with H, of which 18 begin H7 (printed below)."""
    sys.path.insert(0, str(paths.need(CORRIDOR) / "scripts"))
    import demand_model as DM                      # read only
    col = f"automobiles_{DM.YEAR}_inferred"
    allf = pd.read_csv(DM.TABLES / "fsa_model_table.csv", index_col=0)
    f = allf[(allf.households >= DM.MIN_HH) & allf[col].notna()].copy()
    X = DM.features(f)
    lr = np.log(f[col] / f.households)
    cols = DM.SPECS[DM.CHOSEN]
    m = DM.fit(X, lr, cols, f.index)
    pub = pd.read_csv(DM.TABLES / "model_coefficients.csv")
    for name, v, p in zip(m.params.index, m.params.values, pub.coefficient.values):
        assert abs(v - p) < 6e-5, "the refitted coefficient differs from the corridor's published table"
    print(f"corridor model « {DM.CHOSEN} » refitted on {len(f)} FSAs (coefficients equal to the published table, asserted); "
          f"FSAs of the fit beginning H7: {int(pd.Index(f.index).astype(str).str.startswith('H7').sum())}")
    da = pd.read_csv(DM.TABLES / "da_census.csv", dtype={"dauid": str}).set_index("dauid")
    da = da[da.index.str.startswith("2465")]
    XD = DM.features(da)[cols]
    ok = (da.households.fillna(0) > 0) & np.isfinite(XD).all(axis=1)
    rate = pd.Series(np.nan, index=da.index)
    rate[ok] = np.exp(m.predict(DM.design(XD[ok], cols)).values)
    q = rate[ok].quantile([0, 0.25, 0.5, 0.75, 1]).values
    print(f"dissemination areas of Laval (census division 2465) in the corridor's census table: {len(da):,}; with an "
          f"estimate {int(ok.sum()):,}; without {int((~ok).sum()):,} (no household: "
          f"{int((da.households.fillna(0) <= 0).sum()):,}); modelled automobiles per household: lowest {q[0]:.3f}, "
          f"quartiles {q[1]:.3f}, {q[2]:.3f}, {q[3]:.3f}, highest {q[4]:.3f}; census households {int(da.households.sum()):,}")
    return rate


def slots_for(d):
    """stack_pos as place_dots_v12.py: a new dot takes the lowest slot free at the start of its year of birth."""
    free, top = [], 0
    year0 = np.floor(d.birth.to_numpy() - 1e-9).astype(int)
    by_birth = pd.Series(np.arange(len(d))).groupby(year0).indices
    dy = np.where(np.isinf(d.death.to_numpy()), 9999, np.ceil(d.death.to_numpy() - 1e-9) - 1).astype(int)
    by_death = pd.Series(np.arange(len(d))).groupby(dy).indices
    slots = np.empty(len(d), dtype=np.int64)
    for y in range(1899, 2026):
        for i in by_birth.get(y, []):
            if free:
                slots[i] = heapq.heappop(free)
            else:
                slots[i] = top; top += 1
        for i in by_death.get(y, []):
            heapq.heappush(free, int(slots[i]))
    return slots


def island_dots(T):
    """The island's file (the posted video's) with a random subset taken out during 1943-1946 and put back during 1947."""
    rng = np.random.default_rng([SEED, 1])
    old = pd.read_parquet(paths.need(POSTED, "the island's dots file, written by the companion folder's place_dots_v12.py"))
    chk = pd.read_csv(paths.ISLAND_CHECK).set_index("year")
    b, d = old.birth.to_numpy(), old.death.to_numpy()
    pool = old.pool.astype(str).to_numpy()
    for y in range(1899, 2026):                                   # the posted file is what the record says
        al = (b <= y + 1) & (d > y + 1)
        assert int((al & (pool == "M")).sum()) == int(chk.M_target[y]) and int((al & (pool == "R")).sum()) == int(chk.R_target[y])
    targ = pd.DataFrame(dict(M=chk.M_target, R=chk.R_target)).astype(int)
    out_n = {}
    for y in range(1943, 1947):
        lav = int(T.laval[y])
        assert int(T.total[y]) == int(chk.total_target[y]) and int(T.island[y]) == int(chk.total_target[y]) - lav
        m_out = int(round(lav * chk.M_target[y] / chk.total_target[y]))
        out_n[y] = dict(M=m_out, R=lav - m_out)
        targ.loc[y, "M"] -= m_out; targ.loc[y, "R"] -= lav - m_out
    print("island, 1943-1946: dots taken out at each year end (Laval's part of the combined row), by pool: "
          + "; ".join(f"{y}: M {v['M']:,}, R {v['R']:,}" for y, v in out_n.items()))
    cand_all = (b <= 1943.0) & (d > 1948.0)
    cand_all[0] = False                                           # the first automobile's dot stays
    new_death = d.copy()
    add = []
    for p in ("M", "R"):
        cand = np.flatnonzero(cand_all & (pool == p))
        order = cand[rng.permutation(len(cand))]                  # the order in which rows are taken out
        n_prev, taken_year = 0, {}
        restore = []                                              # (row, time of the second birth)
        for y in range(1943, 1947):
            n = out_n[y][p]
            if n > n_prev:
                rows = order[n_prev:n]
                for j, r in enumerate(rows):
                    new_death[r] = y + (j + 1) / len(rows)
                    taken_year[r] = y
            elif n < n_prev:                                      # a pool's number falls: the last taken come back
                rows = order[n:n_prev][::-1]
                for j, r in enumerate(rows):
                    restore.append((r, y + (j + 1) / len(rows)))
            n_prev = n
        back = [r for r in order[:n_prev] if r not in {q for q, _ in restore}]
        for j, r in enumerate(back):
            restore.append((r, 1947 + (j + 1) / len(back)))
        assert len(restore) == len(taken_year) and len(cand) >= len(taken_year)
        print(f"  pool {p}: candidates (rows living without a break from the end of 1942 to the end of 1947) {len(cand):,}; "
              f"taken out {len(taken_year):,}; put back before 1947: {sum(1 for _, t in restore if t <= 1947.0)}")
        for r, t in restore:
            add.append(dict(x=old.x.iloc[r], y=old.y.iloc[r], pool=p, birth=t, death=d[r], stack_pos=old.stack_pos.iloc[r]))
    isl = old.copy()
    isl["pool"] = isl.pool.astype(str)
    isl["death"] = new_death
    isl["posted_row"] = np.arange(len(old))
    extra = pd.DataFrame(add)
    extra["posted_row"] = -1
    isl = pd.concat([isl, extra], ignore_index=True)
    isl["x"] = isl.x.astype(np.float32); isl["y"] = isl.y.astype(np.float32)
    return isl, targ, old


def laval_dots(T, land_l):
    t0 = time.time()
    rng = np.random.default_rng([SEED, 2])
    g = load_units()
    n_all = len(g)
    dw_all = g.rl0311a.fillna(0).to_numpy().astype(np.int64)
    yr_all = pd.to_numeric(g.rl0307a, errors="coerce").fillna(9999).to_numpy().astype(np.int64)
    code = g.rl0105a.astype(str).str.strip().to_numpy()
    floor_all = g.rl0308a.fillna(0).to_numpy() > 0
    is_res = dw_all >= 1
    dated = (yr_all != 9999) & (yr_all >= 1700) & (yr_all <= 2026)
    open_use = np.array([c_.startswith(OPEN_PREFIXES) or c_ in OPEN_CODES for c_ in code])
    nr_ = ~is_res
    is_nonres = nr_ & ~open_use & (dated | floor_all)
    print(f"roll of Laval (65005): {n_all:,} units, each a point; with dwellings {int(is_res.sum()):,} "
          f"({int(dw_all.sum()):,} dwellings); without {int(nr_.sum()):,}:")
    print(f"  kept as non-residential units {int(is_nonres.sum()):,} (use code not left out; a year of construction or "
          f"a floor area, as place_dots_v12.py asks a year or a building area), of which with a floor area and no year "
          f"{int((is_nonres & ~dated).sum()):,}")
    lo_code = nr_ & open_use
    print(f"  left out by use code {int(lo_code.sum()):,}: " + "; ".join(
        f"{lab} {int((lo_code & np.array([c_.startswith(pref) or c_ in codes for c_ in code])).sum()):,}"
        for lab, pref, codes in (("vacant land and water 9xxx", ("9",), set()), ("roads 45xx", ("45",), set()),
                                 ("parking 46xx", ("46",), set()), ("railways 411x", ("411",), set()),
                                 ("parks 76xx", ("76",), set()),
                                 ("golf and outdoor recreation 74xx except 745x", ("741", "742", "743", "744", "746", "747", "748", "749"), set()),
                                 ("cemeteries 6242", (), {"6242"}),
                                 ("condominium parking and storage 1921-1923", (), {"1921", "1922", "1923"}))))
    lo2 = nr_ & ~open_use & ~(dated | floor_all)
    top = pd.Series(code[lo2]).value_counts().head(8)
    print(f"  left out for having neither a year of construction nor a floor area {int(lo2.sum()):,}; by use code: "
          + "; ".join(f"{k_} {v_:,}" for k_, v_ in top.items()))
    print(f"  year of construction (rl0307a): present for {int((yr_all != 9999).sum()):,} units; marked real (rl0307b = R) "
          f"{int((g.rl0307b == 'R').sum()):,}; residences without a year {int((is_res & (yr_all == 9999)).sum()):,}; "
          f"residences with a year before 1700 or after 2026: {int((is_res & (yr_all != 9999) & ~dated).sum()):,}; earliest "
          f"year of a residence {int(yr_all[is_res & dated].min())}; residences recorded 1900: "
          f"{int((is_res & (yr_all == 1900)).sum()):,}, 1910: {int((is_res & (yr_all == 1910)).sum()):,}")

    # ---- dissemination area and FSA of each unit, by its point
    pts = gpd.GeoDataFrame(geometry=g.geometry.values, crs=32188)
    da = gpd.read_file(paths.need(DA_SHP), columns=["DAUID"], where="DAUID LIKE '2465%'").to_crs(32188)
    fp = gpd.read_file(paths.need(FSA_SHP), columns=["FSA"]).to_crs(32188)
    lb = shapely.box(*land_l.total_bounds).buffer(3000)
    fp = fp[fp.intersects(lb)].dissolve("FSA").reset_index()
    j = {}
    for name, poly, col in (("dauid", da, "DAUID"), ("fsa", fp, "FSA")):
        h = gpd.sjoin(pts, poly[[col, "geometry"]], predicate="within", how="left")
        h = h[~h.index.duplicated()]
        v = h[col].reindex(pts.index)
        miss = v.isna()
        if miss.any():
            near = gpd.sjoin_nearest(pts[miss], poly[[col, "geometry"]], how="left")
            near = near[~near.index.duplicated()]
            v[miss] = near[col].reindex(v.index[miss])
        j[name] = v.to_numpy().astype(str); j[name + "_nearest"] = miss.to_numpy()
    keep = is_res | is_nonres
    print(f"  dissemination area by point for {int((~j['dauid_nearest'][keep]).sum()):,} of the {int(keep.sum()):,} units "
          f"of the placement, by the nearest area for {int(j['dauid_nearest'][keep].sum()):,}; FSA by point for "
          f"{int((~j['fsa_nearest'][keep]).sum()):,}, nearest for {int(j['fsa_nearest'][keep].sum()):,}; FSAs holding a "
          f"unit: {sorted(set(j['fsa'][keep]))}")
    g = g[keep].reset_index(drop=True)
    dauid = j["dauid"][keep]; fsa = j["fsa"][keep]
    dw = dw_all[keep]; yr = yr_all[keep]; res = is_res[keep]
    ok_year = dated[keep]
    lot = g.rl0302a.to_numpy().astype(float)
    P = shapely.get_coordinates(g.geometry.values)
    n = len(g)

    # ---- construction year of the units without one (or with an implausible one): as place_dots_v12.py, the year
    # of a dated unit of the same area drawn with a weight equal to its dwellings (residences) or with the same
    # chance (non-residential); the « area » here is the unit's FSA (Laval's roll has no borough), Laval where the
    # FSA has no dated unit
    yr2 = yr.copy()
    for kind, mask in (("residential", res), ("non-residential", ~res)):
        unk = mask & ~ok_year
        n_fb = 0
        for a in sorted(set(fsa[unk])):
            todo = np.flatnonzero(unk & (fsa == a))
            src = np.flatnonzero(mask & ok_year & (fsa == a))
            if len(src) == 0:
                src = np.flatnonzero(mask & ok_year); n_fb += len(todo)
            pr = dw[src] / dw[src].sum() if kind == "residential" else None
            yr2[todo] = yr[src[rng.choice(len(src), size=len(todo), p=pr)]]
        print(f"construction years drawn for {int(unk.sum()):,} {kind} units ({int(dw[unk].sum()):,} dwellings); in an FSA "
              f"with no dated unit of the kind: {n_fb}")
    assert ((yr2 >= 1700) & (yr2 <= 2026)).all()

    # ---- the rate by dissemination area
    rate_da = modelled_rates()
    r_unit = rate_da.reindex(dauid).to_numpy().copy()
    has = np.isfinite(r_unit)
    fm = pd.Series(dw[res & has] * r_unit[res & has]).groupby(fsa[res & has]).sum() / \
        pd.Series(dw[res & has]).groupby(fsa[res & has]).sum()
    fill = pd.Series(fsa[res & ~has]).map(fm).to_numpy()
    lav_mean = float((dw[res & has] * r_unit[res & has]).sum() / dw[res & has].sum())
    n_lm = int(np.isnan(fill).sum())
    r_unit[res & ~has] = np.where(np.isnan(fill), lav_mean, fill)
    print(f"residential units in a dissemination area with no estimate: {int((res & ~has).sum()):,} "
          f"({int(dw[res & ~has].sum()):,} dwellings; they take the dwelling-weighted mean rate of their FSA; {n_lm} of "
          f"them Laval's mean {lav_mean:.3f}); dwelling-weighted mean rate over the residences "
          f"{float((dw[res]*r_unit[res]).sum()/dw[res].sum()):.3f}")
    base = np.where(res, dw * np.where(res, r_unit, 0.0), 0.0)

    # ---- OpenStreetMap building outlines; the outline nearest each non-residential unit's point within 50 m
    if BUILDINGS.exists():
        bld = gpd.read_parquet(BUILDINGS)
    else:
        bb = tuple(gpd.GeoSeries([shapely.box(*land_l.total_bounds)], crs=32188).buffer(500).to_crs(4326).total_bounds)
        bld = pyogrio.read_dataframe(paths.need(PBF), layer="multipolygons", bbox=bb, where="building IS NOT NULL",
                                     columns=["building"]).to_crs(32188)
        bld["geometry"] = shapely.make_valid(bld.geometry.values)
        bld = bld[bld.geometry.intersects(shapely.box(*land_l.total_bounds).buffer(500))].reset_index(drop=True)
        bld.to_parquet(BUILDINGS)
    bg = np.asarray(bld.geometry.values)
    tree = shapely.STRtree(bg)
    nr_i = np.flatnonzero(~res)
    upts = shapely.points(P[nr_i])
    qi, bi = tree.query_nearest(upts, max_distance=OUTLINE_WITHIN_M, all_matches=False)
    outline = np.full(n, -1, dtype=np.int64)
    outline[nr_i[qi]] = bi
    has_out = outline >= 0                                       # non-residential units only (their weights)
    # the outline nearest each RESIDENCE's point within 50 m (units sharing a point get the same one)
    r_i = np.flatnonzero(res)
    rq, rb = tree.query_nearest(shapely.points(P[r_i]), max_distance=OUTLINE_WITHIN_M, all_matches=False)
    r_out = np.full(n, -1, dtype=np.int64)
    if not RULE_DISC:
        r_out[r_i[rq]] = rb
    in_out = np.zeros(len(r_i), dtype=bool)
    in_out[rq] = shapely.distance(shapely.points(P[r_i[rq]]), bg[rb]) == 0
    hasr = np.zeros(len(r_i), dtype=bool); hasr[rq] = True
    print(f"residences and outlines: of the {len(r_i):,} residential units ({int(dw[res].sum()):,} dwellings), "
          f"{int(hasr.sum()):,} ({int(dw[r_i][hasr].sum()):,} dwellings) have an OpenStreetMap outline within "
          f"{OUTLINE_WITHIN_M:g} m of their point (the point inside it for {int(in_out.sum()):,}); {int((~hasr).sum()):,} "
          f"({int(dw[r_i][~hasr].sum()):,} dwellings) have none and keep the {OFFSET_M:g} m disc"
          + (" [--rule-point-disc: the outlines are not used for residences]" if RULE_DISC else ""))
    draw_out = np.where(res, r_out, outline)                     # the outline in which a unit's dots are drawn
    # the polygon in which a unit's dots are drawn: the outline (non-residential; residences under --rule-inside-outline) or the
    # outline buffered by 25 m (residences, final rule); one polygon per distinct (outline, kind)
    uniq_r = np.unique(r_out[r_out >= 0])
    area_g = bg.copy()                                            # by outline index: the non-residential polygon
    res_g = np.empty(len(bg), dtype=object)                       # by outline index: the residences' polygon
    res_g[uniq_r] = shapely.buffer(bg[uniq_r], BUFFER_M, quad_segs=8) if BUFFER_M > 0 else bg[uniq_r]
    shapely.prepare(res_g[uniq_r])
    res_bounds = np.zeros((len(bg), 4)); res_bounds[uniq_r] = shapely.bounds(res_g[uniq_r])
    res_area = np.zeros(len(bg)); res_area[uniq_r] = shapely.area(res_g[uniq_r])
    print(f"  polygons for the residences' dots: {len(uniq_r):,} distinct outlines" + (f", each buffered by {BUFFER_M:g} m: "
          f"area median {np.median(res_area[uniq_r]):,.0f} m2 (the outlines themselves: {np.median(shapely.area(bg[uniq_r])):,.0f} m2)" if BUFFER_M > 0 else ""))
    barea = np.zeros(n); barea[has_out] = shapely.area(bg[outline[has_out]])
    disc = np.pi * NO_OUTLINE_M ** 2
    lot_nr = np.where(np.isfinite(lot) & (lot > 0), lot, np.where(has_out, barea, disc))
    grp_lot = np.ones(n)
    grp_lot[has_out] = pd.Series(lot_nr[has_out]).groupby(outline[has_out]).transform("sum").to_numpy()
    grp_n = np.ones(n, dtype=np.int64)
    grp_n[has_out] = pd.Series(lot_nr[has_out]).groupby(outline[has_out]).transform("size").to_numpy()
    avail_poly = np.where(has_out, barea, disc)                    # the area in which the unit's dots are drawn
    unit_avail = np.where(has_out, barea * lot_nr / grp_lot, disc)  # the unit's own share of it
    wlot = np.zeros(n)
    wlot[nr_i] = np.minimum(lot_nr[nr_i], unit_avail[nr_i])
    small = np.zeros(n, dtype=bool); small[nr_i] = avail_poly[nr_i] < AVAIL_MIN_M2
    print(f"OpenStreetMap buildings around Laval: {len(bld):,} polygons; non-residential units {len(nr_i):,}: with an "
          f"outline within {OUTLINE_WITHIN_M:g} m of the point {int(has_out[nr_i].sum()):,} (the point inside it: "
          f"{int((shapely.distance(upts[qi], bg[bi]) == 0).sum()):,}), without "
          f"{int((~has_out[nr_i]).sum()):,} (their dots within {NO_OUTLINE_M:g} m of the point; available area taken as the "
          f"disc's {disc:.0f} m2); sharing their outline with another such unit {int((grp_n[nr_i] > 1).sum()):,}; no lot "
          f"area in the roll {int((~(np.isfinite(lot[nr_i]) & (lot[nr_i] > 0))).sum()):,}; lot area {lot_nr[nr_i].sum()/1e4:,.0f} ha, "
          f"weight area {wlot[nr_i].sum()/1e4:,.0f} ha; outline under {AVAIL_MIN_M2:g} m2: {int(small[nr_i].sum()):,} units")

    # ---- targets at the end of 2024: the SAAQ's rows of region 13 by FSA
    # (tables/saaq_2024_laval_by_fsa.csv: counts only; the areas that hold no unit of Laval's roll are one row,
    # « other », with the number of areas it stands for; nothing else of the SAAQ's vehicle file is needed here)
    st = pd.read_csv(paths.SAAQ_FSA, keep_default_na=False)
    sa = st.set_index("FSA").n.astype(int)
    n_areas = int(st.postal_areas.sum())
    assert int(sa.sum()) == LAVAL_2024, int(sa.sum())
    e24 = yr2 <= 2024
    assert int(T.laval[2024]) == LAVAL_2024
    live = [f for f in sa.index if ((fsa == f) & e24).any()]
    gone = [f for f in sa.index if f not in live]
    print(f"SAAQ 2024, region 13: {int(sa.sum()):,} rows in {n_areas} postal areas; beginning H7: {int(sa[sa.index.str.startswith('H7')].sum()):,} "
          f"in {int(sa.index.str.startswith('H7').sum())}; postal areas with "
          f"no unit of the placement built by 2024: {int(st.set_index('FSA').postal_areas[gone].sum())} holding {int(sa[gone].sum()):,} rows (" +
          ", ".join(f"{f} {int(sa[f]):,}" for f in gone if f.startswith('H7')) + f"; the others outside H7 or none: "
          f"{int(sa[[f for f in gone if not f.startswith('H7')]].sum()):,}); they are spread over the {len(live)} others in proportion")
    no_saaq = sorted(set(fsa) - set(sa.index))
    if no_saaq:
        print(f"  FSAs holding units but absent from the SAAQ's rows (target 0; no dot): {no_saaq}; dwellings "
              f"{int(dw[np.isin(fsa, no_saaq)].sum()):,}")
    tF = sa[live] * LAVAL_2024 / sa[live].sum()
    fi = pd.Series(np.arange(len(live)), index=live)
    f_idx = fi.reindex(fsa).fillna(-1).to_numpy().astype(int)
    used = f_idx >= 0
    nF = len(live)
    HF = np.zeros(nF); Lsum = np.zeros(nF); dwF = np.zeros(nF); nrN = np.zeros(nF)
    m_ = used & e24 & res
    np.add.at(HF, f_idx[m_], base[m_]); np.add.at(dwF, f_idx[m_], dw[m_])
    m_ = used & e24 & ~res
    all_small = pd.Series(small[m_]).groupby(f_idx[m_]).all()
    keep_fsa = set(all_small[all_small].index)
    drop_small = small & ~np.isin(f_idx, list(keep_fsa))
    wlot[drop_small] = 0.0
    np.add.at(Lsum, f_idx[m_], wlot[m_]); np.add.at(nrN, f_idx[m_], wlot[m_] > 0)
    tv = tF.to_numpy()
    E = np.where(Lsum > 0, np.maximum(tv - HF, 0.0), 0.0)
    aF = np.divide(tv - E, HF, out=np.zeros(nF), where=HF > 0)
    assert np.where(HF > 0, 0.0, tv - E).sum() == 0, "an FSA with a target and neither residences nor units"
    stuck = [live[k_] for k_ in range(nF) if aF[k_] > 1 + 1e-12]
    print(f"rule, end of 2024: household amount of Laval {HF.sum():,.0f} against {LAVAL_2024:,} vehicles (no pool factor: "
          f"one pool); FSAs with an excess {int((E > 0).sum())} of {nF} (excess {E.sum():,.0f} dots = "
          f"{100*E.sum()/LAVAL_2024:.2f} % of Laval); FSAs scaled down {int((aF < 1 - 1e-12).sum())} (factor: lowest "
          f"{aF[aF > 0].min():.3f}, median {np.median(aF[aF > 0]):.3f}, highest {aF.max():.3f}); FSAs with an excess and no "
          f"non-residential unit (the excess stays on residences): " + (", ".join(stuck) or "none")
          + f"; units given weight 0 for under {AVAIL_MIN_M2:g} m2 available: {int((drop_small & m_).sum()):,}")
    W = np.zeros(n)
    m_ = used & res
    W[m_] = base[m_] * aF[f_idx[m_]]
    m_ = used & ~res
    W[m_] = (E / np.where(Lsum > 0, Lsum, 1.0))[f_idx[m_]] * wlot[m_]
    used = used & (W > 0)
    grp = f_idx * 2 + (~res).astype(int)
    print(f"units with a weight: {int(used.sum()):,} (residential {int((used & res).sum()):,}, non-residential "
          f"{int((used & ~res).sum()):,})")

    # ---- keys: cumulative rounding inside each (FSA, kind) cell at the level of 2024, in a random order
    key = rng.random(n)
    order = rng.permutation(n)
    order = order[used[order] & e24[order]]
    o2 = order[np.argsort(grp[order], kind="stable")]
    cs = np.cumsum(W[o2])
    first = np.r_[True, grp[o2][1:] != grp[o2][:-1]]
    start = np.maximum.accumulate(np.where(first, np.r_[0.0, cs[:-1]], 0.0))
    before = np.r_[0.0, cs[:-1]] - start
    offs = rng.random(int(first.sum()))[np.cumsum(first) - 1]
    key[o2] = np.mod(before + offs, 1.0)

    landg = land_l.geometry.iloc[0]
    shapely.prepare(landg)
    shapely.prepare(bg)
    bbounds = shapely.bounds(bg)
    on_land_pt = shapely.contains_xy(landg, P[:, 0], P[:, 1])

    def draw(ui):
        x = np.empty(len(ui), dtype=np.float32); yv = np.empty(len(ui), dtype=np.float32)
        pending = np.arange(len(ui))
        redrawn = 0
        for attempt in range(LAND_TRIES):
            if len(pending) == 0:
                break
            u = ui[pending]
            rad = np.where(res[u], OFFSET_M, NO_OUTLINE_M)
            rr = rad * np.sqrt(rng.random(len(u))); th = 2 * np.pi * rng.random(len(u))
            px = P[u, 0] + rr * np.cos(th); py = P[u, 1] + rr * np.sin(th)
            inb = np.flatnonzero(draw_out[u] >= 0)                # inside the outline: rejection in its bounding box
            todo = inb.copy()
            for _ in range(MAX_TRIES):
                if len(todo) == 0:
                    break
                isr = res[u[todo]]
                b_ = np.where(isr[:, None], res_bounds[draw_out[u[todo]]], bbounds[draw_out[u[todo]]])
                qx = b_[:, 0] + rng.random(len(todo)) * (b_[:, 2] - b_[:, 0])
                qy = b_[:, 1] + rng.random(len(todo)) * (b_[:, 3] - b_[:, 1])
                gg = bg[draw_out[u[todo]]].copy(); gg[isr] = res_g[draw_out[u[todo]]][isr]
                ok_ = shapely.contains_xy(gg, qx, qy)
                px[todo[ok_]] = qx[ok_]; py[todo[ok_]] = qy[ok_]
                todo = todo[~ok_]
            if len(todo):
                rp = shapely.get_coordinates(shapely.point_on_surface(bg[draw_out[u[todo]]]))
                px[todo] = rp[:, 0]; py[todo] = rp[:, 1]
            qx32 = px.astype(np.float32); qy32 = py.astype(np.float32)
            ok = shapely.contains_xy(landg, qx32.astype(np.float64), qy32.astype(np.float64))
            x[pending[ok]] = qx32[ok]; yv[pending[ok]] = qy32[ok]
            if attempt == 0:
                redrawn = int((~ok).sum())
            pending = pending[~ok]
        n_pt = len(pending); n_off = 0
        if n_pt:
            x[pending] = P[ui[pending], 0].astype(np.float32); yv[pending] = P[ui[pending], 1].astype(np.float32)
            bad = pending[~shapely.contains_xy(landg, x[pending].astype(np.float64), yv[pending].astype(np.float64))]
            n_off = len(bad)
            for b_ in bad:                                         # the point itself is off the land layer
                p_ = shapely.Point(P[ui[b_]])
                c_ = shapely.get_coordinates(shapely.ops.nearest_points(landg, p_)[0])[0]
                d_ = c_ - P[ui[b_]]
                c2 = c_ + d_ / (np.hypot(*d_) or 1.0) * 1.0
                x[b_], yv[b_] = np.float32(c2[0]), np.float32(c2[1])
        return x, yv, redrawn, n_pt, n_off

    # ---- the pool, year by year (as place_dots_v12.py)
    uu = np.flatnonzero(used)
    Wp, yp, kp = W[uu], yr2[uu], key[uu]
    Tt = T.laval.to_numpy().astype(np.int64)
    order_y = np.argsort(yp, kind="stable")
    cumW = np.cumsum(Wp[order_y]); ysort = yp[order_y]
    S = np.array([cumW[np.searchsorted(ysort, y, side="right") - 1] if (ysort <= y).any() else 0.0
                  for y in range(1899, 2026)])
    assert all(S[i] > 0 for i in range(127) if Tt[i] > 0), "a year with vehicles and no unit built"
    level = np.divide(Tt, S, out=np.zeros(len(Tt)), where=S > 0)
    cap = 1.25 * level.max() + 3.0 / Wp.max()
    K = np.floor(cap * Wp + kp).astype(np.int64)
    cu = np.repeat(np.arange(len(uu)), K)
    ck = np.concatenate([np.arange(1, k_ + 1) for k_ in K[K > 0]])
    theta = (ck - kp[cu]) / Wp[cu]
    cy = yp[cu]
    so = np.argsort(theta, kind="stable")
    theta, cu, cy = theta[so], cu[so], cy[so]
    nc = len(theta)
    prev = np.zeros(nc, dtype=bool)
    row_of = np.full(nc, -1, dtype=np.int64)
    b_list, c_list, death, yrows = [], [], [], []
    nrow = 0
    for yi, y in enumerate(range(1899, 2026)):
        el = cy <= y
        if Tt[yi] == 0:
            alive = np.zeros(nc, dtype=bool); cut = 0.0
        else:
            csum = np.cumsum(el)
            idx = int(np.searchsorted(csum, Tt[yi]))
            assert idx < nc, f"{y}: not enough candidate dots (raise the cap)"
            alive = el.copy(); alive[idx + 1:] = False
            cut = float(theta[idx])
        assert int(alive.sum()) == Tt[yi]
        born = np.flatnonzero(alive & ~prev)
        died = np.flatnonzero(prev & ~alive)[::-1]
        if len(born):
            row_of[born] = nrow + np.arange(len(born))
            b_list.append(y + (np.arange(len(born)) + 1) / len(born)); c_list.append(born)
            death.extend([np.inf] * len(born)); nrow += len(born)
        if len(died):
            for r_, t_ in zip(row_of[died], y + (np.arange(len(died)) + 1) / len(died)):
                death[r_] = t_
        yrows.append(dict(year=y, pool="L", target=int(Tt[yi]), eligible_weight=float(S[yi]), level=cut,
                          born=len(born), removed=len(died),
                          eligible_dwellings=int(dw[uu][(yp <= y) & res[uu]].sum())))
        prev = alive
    birth = np.concatenate(b_list); cand = np.concatenate(c_list); death = np.array(death)
    dc = np.unique(cand)
    ui = uu[cu[dc]]
    pos = np.searchsorted(dc, cand)
    firstlife = np.zeros(len(cand), dtype=bool)
    firstlife[np.unique(pos, return_index=True)[1]] = True
    extra = np.flatnonzero(~firstlife & ~res[ui[pos]])            # on a non-residential unit every life its own point
    pos[extra] = len(dc) + np.arange(len(extra))
    ui = np.concatenate([ui, uu[cu[cand[extra]]]])
    x, yv, redrawn, n_pt, n_off = draw(ui)
    print(f"pool L: {len(uu):,} units with a weight; candidate dots {nc:,} (cap {cap:.4f}, highest level {max(r['level'] for r in yrows):.4f}); "
          f"lives {nrow:,}; distinct dots {len(dc):,}; dots with more than one life {int((np.bincount(cand, minlength=nc) > 1).sum()):,}")
    print(f"  positions: {len(ui):,} ({len(extra):,} of them later lives on non-residential units); off Laval's land layer at "
          f"the first draw and drawn again: {redrawn:,}; put on the unit's own point after {LAND_TRIES} tries: {n_pt}; of "
          f"which the point itself was off the land layer (moved to the nearest land): {n_off}; units of the placement "
          f"whose point is off the land layer: {int((~on_land_pt[uu]).sum()):,}")
    dots = pd.DataFrame(dict(x=x[pos], y=yv[pos], pool="L", birth=birth, death=death, unit=ui[pos]))
    nrr = np.flatnonzero(~res[dots.unit.to_numpy()]) if RULE_DISC else np.arange(len(dots))   # every row of the pool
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
    assert len(dup) == 0
    print(f"  rows {'on non-residential units ' if RULE_DISC else 'of pool L '}sharing a stored position after the first draw: "
          f"{n_dup_first}; drawn again until none ({it_} pass(es))" + ("" if RULE_DISC else "; ASSERT OK: no two rows of pool L "
          "at one stored position (stronger than « no two living dots »)"))
    dots["year0"] = np.floor(dots.birth - 1e-9).astype(int)
    dots = dots.sort_values(["year0", "birth"], kind="stable").reset_index(drop=True)
    dots["stack_pos"] = slots_for(dots)
    unit_of = dots.unit.to_numpy()
    X64 = dots.x.to_numpy().astype(np.float64); Y64 = dots.y.to_numpy().astype(np.float64)
    bb_, dd_ = dots.birth.to_numpy(), dots.death.to_numpy()
    # distances: a residence's dot within 25 m of its point; a non-residential dot inside its outline or within 15 m
    dist = np.hypot(X64 - P[unit_of, 0], Y64 - P[unit_of, 1])
    r_rows = res[unit_of]
    rd_rows = r_rows & (draw_out[unit_of] < 0)                   # residences drawn in the 25 m disc
    assert dist[rd_rows].max(initial=0.0) <= OFFSET_M + 0.6, dist[rd_rows].max()
    o_rows = draw_out[unit_of] >= 0
    d_out = shapely.distance(bg[draw_out[unit_of[o_rows]]], shapely.points(X64[o_rows], Y64[o_rows]))
    assert d_out[~r_rows[o_rows]].max(initial=0.0) <= 0.6 and d_out.max(initial=0.0) <= BUFFER_M + 0.6, d_out.max()
    n_rows = ~r_rows & ~has_out[unit_of]
    assert dist[n_rows].max(initial=0.0) <= NO_OUTLINE_M + 0.6
    print(f"ASSERT OK (Laval): {int(r_rows.sum()):,} rows on residences: {int((r_rows & o_rows).sum()):,} inside an outline, "
          f"{int(rd_rows.sum()):,} within {OFFSET_M:g} m of a point with no outline (farthest {dist[rd_rows].max(initial=0.0):.2f} m; "
          f"stored on a 0.5 m grid at these coordinates); rows on non-residential units inside an outline "
          f"{int((~r_rows & o_rows).sum()):,}, within {NO_OUTLINE_M:g} m of a point with no outline {int(n_rows.sum()):,} (farthest "
          f"{dist[n_rows].max(initial=0.0):.2f} m); the farthest a non-residential row lies outside its outline {d_out[~r_rows[o_rows]].max(initial=0.0):.2f} m, a residence's row "
          f"{d_out[r_rows[o_rows]].max(initial=0.0):.2f} m (limit {BUFFER_M:g} m); residences' rows inside the outline itself "
          f"{int((d_out[r_rows[o_rows]] == 0).sum()):,} of {int(r_rows[o_rows].sum()):,}; "
          f"the farthest a residence's dot lies from its unit's point {dist[r_rows].max():.1f} m")

    # ---- outlines that receive more dots than they can show (end of 2025): reported, the rule is not changed
    a25_ = (bb_ <= 2026.0) & (dd_ > 2026.0) & o_rows
    oc = pd.Series(1, index=draw_out[unit_of[a25_]]).groupby(level=0).sum()
    if BUFFER_M > 0:                                             # the final rule: residences' dots against the buffered outline
        a25_ = a25_ & r_rows
        oc = pd.Series(1, index=draw_out[unit_of[a25_]]).groupby(level=0).sum()
    oa = pd.Series((res_area if BUFFER_M > 0 else shapely.area(bg))[oc.index.to_numpy()], index=oc.index)
    per = oa / oc
    ures = pd.Series(draw_out[res & (draw_out >= 0)]).value_counts()
    udw = pd.Series(dw[res & (draw_out >= 0)]).groupby(draw_out[res & (draw_out >= 0)]).sum()
    crowd = per[per < CROWDED_M2]
    print(("BUFFERED outlines (residences' dots; m2 of the buffered outline a dot). " if BUFFER_M > 0 else "") + f"outlines holding a living dot at the end of 2025: {len(oc):,} ({int(oc.sum()):,} dots); m2 of outline a dot: "
          f"median {per.median():.0f}, lowest {per.min():.2f}; outlines with under {CROWDED_M2:g} m2 a dot: {len(crowd):,}, "
          f"holding {int(oc[crowd.index].sum()):,} dots ({100*oc[crowd.index].sum()/max(int(((bb_ <= 2026.0) & (dd_ > 2026.0)).sum()),1):.1f} % of "
          f"Laval's); under 5 m2: {int((per < 5).sum()):,} ({int(oc[per < 5].sum()):,} dots); under 2 m2: {int((per < 2).sum()):,} "
          f"({int(oc[per < 2].sum()):,} dots)")
    rows_c = []
    for k_ in per.sort_values().index[:10]:
        rows_c.append(dict(m2_a_dot=round(float(per[k_]), 2), dots=int(oc[k_]), outline_m2=round(float(oa[k_]), 1),
                           residential_units=int(ures.get(k_, 0)), dwellings=int(udw.get(k_, 0))))
        print(f"  {rows_c[-1]['m2_a_dot']:>5.2f} m2 a dot: {rows_c[-1]['dots']:,} dots in an outline of {rows_c[-1]['outline_m2']:,.0f} m2; "
              f"{rows_c[-1]['residential_units']:,} residential units, {rows_c[-1]['dwellings']:,} dwellings")
    pd.DataFrame(rows_c).to_csv(TABLES_OUT / "crowded_outlines_ten_worst.csv", index=False)

    # ---- the end of 2024 by FSA
    al24 = (bb_ <= 2025.0) & (dd_ > 2025.0)
    u24 = unit_of[al24]
    by_unit = pd.Series(1, index=fsa[u24]).groupby(level=0).sum()
    on_nr = pd.Series((~res[u24]).astype(int), index=fsa[u24]).groupby(level=0).sum()
    scaled_all = sa * LAVAL_2024 / sa.sum()
    tab = pd.DataFrame({"saaq_n": sa, "scaled_count": scaled_all.round(1)})
    tab["target_used"] = tF.reindex(sa.index).round(1)
    tab["dots_by_unit"] = by_unit.reindex(sa.index).fillna(0).astype(int)
    ser = lambda v: pd.Series(v, index=live).reindex(sa.index)
    tab["dwellings_2024"] = ser(dwF).fillna(0).astype(int)
    tab["household_amount"] = ser(HF).round(1)
    tab["residences_factor"] = ser(aF).round(4)
    tab["excess_to_non_residential"] = ser(E).round(1)
    tab["dots_on_non_residential_units"] = on_nr.reindex(sa.index).fillna(0).astype(int)
    tab["dots_on_residences"] = tab.dots_by_unit - tab.dots_on_non_residential_units
    tab["non_residential_units_with_weight"] = ser(nrN).fillna(0).astype(int)
    tab["non_residential_weight_area_ha"] = (ser(Lsum) / 1e4).round(2)
    tab["difference"] = (tab.dots_by_unit - tab.target_used.fillna(0)).round(1)
    tab.index.name = "FSA"
    tab.to_csv(TABLES_OUT / "placement_laval_fsa_check.csv")
    dv = (tab.dots_by_unit - tab.target_used).dropna().abs()
    dvs = (tab.dots_by_unit - tab.scaled_count)[tab.index.str.startswith("H7")].abs()
    print(f"end of 2024, Laval's dots by FSA (by the unit's FSA) against the target used ({len(dv)} FSAs): largest absolute "
          f"difference {dv.max():.1f} dots ({dv.idxmax()}), median {dv.median():.2f}; against the plainly scaled SAAQ count "
          f"over the H7 areas: largest {dvs.max():.1f} ({dvs.idxmax()})")
    nrd = int(tab.dots_on_non_residential_units.sum())
    print(f"dots on non-residential units at the end of 2024: {nrd:,} of {LAVAL_2024:,} = {100*nrd/LAVAL_2024:.2f} % (in "
          f"{int((tab.dots_on_non_residential_units > 0).sum())} FSAs)")
    for f, r in tab[tab.target_used.notna()].sort_values("target_used", ascending=False).iterrows():
        print(f"  {f}: SAAQ {int(r.saaq_n):>7,}; target {r.target_used:>9,.1f}; dwellings {int(r.dwellings_2024):>6,}; household "
              f"amount {r.household_amount:>9,.1f}; factor {r.residences_factor:.3f}; dots {int(r.dots_by_unit):>7,} "
              f"(non-residential {int(r.dots_on_non_residential_units):>6,} on {int(r.non_residential_units_with_weight):,} units, "
              f"{r.non_residential_weight_area_ha:,.1f} ha)")
    al25 = (bb_ <= 2026.0) & (dd_ > 2026.0)
    dw25 = int(dw[res & (yr2 <= 2025)].sum())
    print(f"end of 2025: Laval's dots {int(al25.sum()):,}; dwellings in the roll {int(dw[res].sum()):,} (built by 2025: "
          f"{dw25:,}); dots per dwelling {al25.sum()/dw[res].sum():.3f}; dots on non-residential units "
          f"{int((al25 & ~r_rows).sum()):,}")
    yt = pd.DataFrame(yrows)
    yt["target_change"] = yt.target.diff().fillna(yt.target)
    yt.round({"eligible_weight": 1, "level": 6}).to_csv(TABLES_OUT / "placement_laval_by_year.csv", index=False)
    yt["decade"] = (yt.year // 10) * 10
    rising = yt[yt.target_change > 0]
    print("Laval: dots removed in years when Laval's total rises, by decade (removed; living at the decade's last year "
          "end; share):")
    for dec, d_ in rising.groupby("decade"):
        last = min(dec + 9, 2025)
        print(f"  {dec}s: {int(d_.removed.sum()):>7,}; {int(T.laval[last]):>8,}; {100*d_.removed.sum()/max(int(T.laval[last]),1):6.2f} %")
    worst = rising.sort_values("removed", ascending=False).head(5)
    print("  the largest: " + "; ".join(f"{int(r.year)}: {int(r.removed):,} removed, {int(r.born):,} born, total "
                                       f"{int(r.target_change):+,}" for r in worst.itertuples()))
    print(f"  removed in a falling year: {int(yt[yt.target_change <= 0].removed.sum()):,}; lives {len(dots):,}")
    print(f"  earliest units: residences built by 1899: {int((res[uu] & (yp <= 1899)).sum()):,}, by 1909: "
          f"{int((res[uu] & (yp <= 1909)).sum()):,}, by 1926: {int((res[uu] & (yp <= 1926)).sum()):,}  ({time.time()-t0:.0f} s)")
    info = dict(on_nonres_row=~r_rows, dwellings=int(dw[res].sum()))
    return dots[["x", "y", "pool", "birth", "death", "stack_pos"]], info


def main():
    t0 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    T = pd.read_csv(paths.VALUES).set_index("year")
    assert list(T.index) == list(range(1899, 2026))
    land_l = laval_land()
    r = land_l.iloc[0]
    print(f"Laval's land layer: {int(r.n_da)} dissemination areas of census division 2465 dissolved ({r.boundary_km2:.2f} km2) "
          f"less {int(r.n_water)} OpenStreetMap water bodies of {WATER_MIN_M2:,} m2 or more in the box read: {r.land_km2:.2f} km2")
    isl, targ, old = island_dots(T)
    lav, info = laval_dots(T, land_l)
    lav["posted_row"] = -2
    lav["x"] = lav.x.astype(np.float32); lav["y"] = lav.y.astype(np.float32)
    dots = pd.concat([isl, lav], ignore_index=True)
    dots["year0"] = np.floor(dots.birth - 1e-9).astype(int)
    dots["pool_o"] = dots.pool.map({"M": 0, "R": 1, "L": 2})
    dots = dots.sort_values(["year0", "pool_o", "birth"], kind="stable").reset_index(drop=True)
    out = dots[["x", "y", "pool", "birth", "death", "stack_pos"]].copy()
    out["pool"] = pd.Categorical(out.pool, categories=["M", "R", "L"])
    out["stack_pos"] = out.stack_pos.astype(np.int64)
    assert str(out.x.dtype) == str(old.x.dtype) == "float32" and str(out.birth.dtype) == str(old.birth.dtype)
    assert list(out.columns) == list(old.columns)

    # ---- assertions on the whole file
    bb, dd = out.birth.to_numpy(), out.death.to_numpy()
    pl = out.pool.astype(str).to_numpy()
    assert (dd > bb).all() and out.birth.iloc[0] == 1899.888 and pl[0] == "M" and np.isinf(dd[0])
    rows = []
    for y in range(1899, 2026):
        al = (bb <= y + 1) & (dd > y + 1)
        nM, nR, nL = (int((al & (pl == p)).sum()) for p in "MRL")
        assert nM == int(targ.M[y]) and nR == int(targ.R[y]) and nL == int(T.laval[y]), (y, nM, nR, nL)
        assert nM + nR == int(T.island[y]) and nM + nR + nL == int(T.total[y]), y
        for p in "MRL":
            s_ = out.stack_pos.to_numpy()[al & (pl == p)]
            assert len(np.unique(s_)) == len(s_), f"{y}: two living dots of pool {p} share a slot"
        rows.append(dict(year=y, total=int(T.total[y]), island=int(T.island[y]), M_target=int(targ.M[y]),
                         R_target=int(targ.R[y]), L_target=int(T.laval[y]), living_M=nM, living_R=nR, living_L=nL,
                         status_shown=T.status_shown[y]))
    pd.DataFrame(rows).to_csv(TABLES_OUT / "dots_by_year_check_two_islands.csv", index=False)
    print(f"ASSERT OK: living dots == the value at all 127 year ends for each of the three pools (M, R, L), the island's "
          f"two pools add to the island's part and the three to the total shown; the first row is the first automobile's "
          f"dot, never removed; no two living dots of a pool share a slot at a year end")
    # the island's dots against the posted file
    ob, od = old.birth.to_numpy(), old.death.to_numpy()
    isl_rows = dots.posted_row.to_numpy()
    X = out.x.to_numpy(); Y = out.y.to_numpy()
    okey = lambda m: pd.MultiIndex.from_arrays([old.x.to_numpy()[m], old.y.to_numpy()[m], old.pool.astype(str).to_numpy()[m]])
    nkey = lambda m: pd.MultiIndex.from_arrays([X[m], Y[m], pl[m]])
    differ = {}
    for y in range(1899, 2026):
        a_old = (ob <= y + 1) & (od > y + 1)
        a_new = (bb <= y + 1) & (dd > y + 1) & (pl != "L")
        ko, kn = okey(a_old).sort_values(), nkey(a_new).sort_values()
        if len(ko) == len(kn) and ko.equals(kn):
            continue
        differ[y] = (int(a_old.sum()), int(a_new.sum()), int(len(ko.difference(kn))))
    assert sorted(differ) == [1943, 1944, 1945, 1946], differ
    print("ASSERT OK: at every year end except 1943, 1944, 1945 and 1946 the living island dots (pools M and R) are the "
          "posted file's, position for position and pool for pool (compared as sorted lists of x, y, pool). At those four: "
          + "; ".join(f"{y}: posted {v[0]:,}, here {v[1]:,} ({v[0]-v[1]:,} fewer; none moved)" for y, v in differ.items()))
    kept = isl_rows >= 0
    same = (X[kept] == old.x.to_numpy()[isl_rows[kept]]).all() and (bb[kept] == ob[isl_rows[kept]]).all()
    print(f"  rows: posted file {len(old):,}; island rows here {int((pl != 'L').sum()):,} = the posted rows (positions and "
          f"births unchanged: {bool(same)}) + {int((isl_rows == -1).sum()):,} second lives; posted rows whose death was "
          f"changed: {int((dd[kept] != od[isl_rows[kept]]).sum()):,}; Laval rows {int((pl == 'L').sum()):,}; all rows {len(out):,}")
    for y in (1942, 1946, 1950, 1970, 2025):
        a_old = (ob <= y + 1) & (od > y + 1)
        a_new = (bb <= y + 1) & (dd > y + 1) & (pl != "L")
        print(f"  end of {y}: living island dots posted {int(a_old.sum()):,}, here {int(a_new.sum()):,}; positions of the "
              f"posted file absent here {len(okey(a_old).difference(nkey(a_new))):,}; positions here absent from the posted "
              f"file {len(nkey(a_new).difference(okey(a_old))):,}")

    # ---- land
    X64, Y64 = X.astype(np.float64), Y.astype(np.float64)
    il = shapely.union_all(gpd.read_parquet(ISLAND_LAND).geometry.values); shapely.prepare(il)
    ll = land_l.geometry.iloc[0]; shapely.prepare(ll)
    isl_m = pl != "L"
    on_i = shapely.contains_xy(il, X64[isl_m], Y64[isl_m]); on_l = shapely.contains_xy(ll, X64[~isl_m], Y64[~isl_m])
    assert on_i.all() and on_l.all(), (int((~on_i).sum()), int((~on_l).sum()))
    print(f"ASSERT OK: no dot off land: all {int(isl_m.sum()):,} island rows on the island's land layer, all "
          f"{int((~isl_m).sum()):,} Laval rows on Laval's land layer")

    # ---- piles and densities, end of 2025
    al25 = (bb <= 2026.0) & (dd > 2026.0)
    for p in "MRL":
        m = al25 & (pl == p)
        pts = np.column_stack([X64[m], Y64[m]])
        cnt = cKDTree(pts).query_ball_point(pts, 2.0, return_length=True)
        print(f"end of 2025, pool {p}: {int(m.sum()):,} living dots; the largest number within 2 m of one of them (itself "
              f"included) {int(cnt.max())}; dots with 10 or more within 2 m: {int((cnt >= 10).sum()):,}; exact shared stored "
              f"positions {int(pd.DataFrame(pts).duplicated().sum()):,}")
        if p == "L" and not RULE_DISC:
            assert int(pd.DataFrame(pts).duplicated().sum()) == 0, "two living dots of pool L at one stored position"
    chk = pd.read_csv(paths.ISLAND_CHECK).set_index("year")
    print(f"dots per dwelling at the end of 2025: Laval {int((al25 & (pl == 'L')).sum()) / info['dwellings']:.2f} "
          f"({int((al25 & (pl == 'L')).sum()):,} dots, {info['dwellings']:,} dwellings in the roll); beside it, the island's "
          f"record: M {chk.M_target[2025] / chk.eligible_dwellings_M[2025]:.2f}, R {chk.R_target[2025] / chk.eligible_dwellings_R[2025]:.2f} "
          f"(targets over the dwellings of dots_by_year_check.csv)")
    out.to_parquet(DOTS, index=False)
    print(f"written: {DOTS} ({DOTS.stat().st_size/1e6:.1f} MB), {len(out):,} rows; run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
