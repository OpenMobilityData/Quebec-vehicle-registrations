#!/usr/bin/env python
"""Builder S, step 2: the dots of the region video (region/PROTOCOL_region_video.md, section 4). A MODEL, labelled so.

Four pools: M (municipality of Montréal), R (the fifteen other municipalities of the island), L (Laval), and
C (« couronne »: the ring, the 65 municipalities of the Communauté métropolitaine outside the island and Laval).

M, R, L: the two-island video's final file (dots_two_islands_final.parquet) is READ and copied row for row; nothing
of it is changed (asserted: positions, births, deaths, pools, slots).

C, the scheme of laval/video/place_dots_two_islands.py (Laval, final rule), with the MUNICIPALITY in the place of
the postal area:
  units = the units of Québec's georeferenced assessment roll of 2026 in the 65 municipalities (a POINT a unit);
  residence = a unit with one dwelling or more; household amount = dwellings x the corridor model's rate for the
  2021 dissemination area holding the point (an area with no estimate: the dwelling-weighted mean rate of the
  unit's municipality; the ring's mean if the municipality has none);
  per municipality, at the end of 2024, the dots equal the SAAQ's 2024 count of vehicles registered there (all
  vehicles; region/vehicles_by_municipality_ring.csv), EXACTLY, so the pool's total is the ring's value;
  « what households account for » in a municipality = its household amount on the model's own scale (dwellings
  built by 2024 x the modelled rate, no factor); where the SAAQ's count is above it, the excess (rounded to a whole
  number) goes on non-residential units, weighted by lot area capped by the area available (the OpenStreetMap
  building outline nearest the point within 50 m, shared among units with the same outline; a disc of 15 m where
  none; under 40 m2 none); where the count is below it, the residences are scaled down; a municipality with an
  excess and no non-residential unit keeps it on its residences (reported);
  positions: a residence's dots uniformly inside the OpenStreetMap building outline nearest its point (within
  50 m) BUFFERED BY 25 m; within 25 m of the point where there is no outline; a non-residential unit's dots inside
  its outline, or within 15 m of its point; always on the land of the unit's OWN municipality (2021 census
  subdivision polygon less OpenStreetMap water bodies of 20,000 m2 or more), drawn again up to 20 times, then the
  point itself (moved to the nearest land if it is off it); a dot keeps its position for its life; on a
  non-residential unit every life has its own point;
  time: a unit is used from its year of construction (missing or implausible years: drawn from the dated units of
  the same kind in the same municipality, residences by dwellings; the roll's stated years, real or estimated,
  are used as they are); each year end the living dots equal the ring's value; the 2024 pattern carried back among
  the units existing each year (one level for the pool); births and removals spread through the year.
Seed 20261209.

Outputs (coordinates only on the Pegasus):
  <cache>/region/dots_region.parquet        x, y (float32, EPSG:32188), pool (M, R, L, C), birth, death, stack_pos,
                                            muni_code (ring rows; empty otherwise)
  region/video/dots_by_year_check_region.csv     targets and living dots by pool, 127 year ends
  region/video/placement_ring_by_municipality.csv   65 rows: SAAQ count, dots, difference, shares
  region/video/placement_ring_by_year.csv        per year: level, births, removals
  region/video/crowded_outlines_ten_worst_ring.csv  figures only
  region/video/replaced_by_decade_ring.csv
Run: python region/video/place_dots_region.py
"""
import heapq
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import duckdb
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from scipy.spatial import cKDTree

SEED = 20261209
HERE = Path(__file__).resolve().parent
REG = HERE.parent
REC = REG.parent
CACHE0 = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
CACHE = CACHE0 / "region"
TP = Path("THIRD_PARTY")   # placeholder THIRD_PARTY: the folder of third-party inputs (Statistics Canada boundary files, the OpenStreetMap extract ...); none is redistributed
DA_SHP = TP / "statcan-census-2021/boundaries/lda_000a21a_e/lda_000a21a_e.shp"
CORRIDOR = Path("VLR_CORRIDOR_REPO")   # READ ONLY; placeholder VLR_CORRIDOR_REPO: the folder 2026-terrebonne-corridor-vehicles-and-curb of a clone of OpenMobilityData/Terrebonne-open-sources (the household model)
TWO = CACHE0 / "two_islands" / "dots_two_islands_final.parquet"      # READ ONLY
ISLAND_LAND = CACHE0 / "land_32188.parquet"                          # READ ONLY
LAVAL_LAND = CACHE0 / "two_islands" / "land_laval_32188.parquet"     # READ ONLY
# ROUND TWO (protocol section 10, after the independent recount): --r2 runs the same placement (same seed, same
# draws: the rows are the first file's), then re-places ONLY the ring rows that fall in an OpenStreetMap water polygon
# (the ring's land less every water polygon: prep_layers_r2.py), by the same rule near the same unit, with a separate
# random stream [seed, 3]; births, deaths, slots and every other row unchanged (asserted against the first file).
R2 = "--r2" in sys.argv
SFX = "_r2" if R2 else ""
DOTS = CACHE / f"dots_region{SFX}.parquet"
FIRST = CACHE / "dots_region.parquet"
LAND_RING = CACHE / ("land_ring_r2_32188.parquet" if R2 else "land_ring_32188.parquet")
RING_2024 = 1_254_814
OFFSET_M, NO_OUTLINE_M, OUTLINE_WITHIN_M, AVAIL_MIN_M2 = 25.0, 15.0, 50.0, 40.0
BUFFER_M = 25.0
LAND_TRIES, MAX_TRIES = 20, 50
CROWDED_M2 = 10.0
OPEN_PREFIXES = ("9", "45", "46", "411", "76", "741", "742", "743", "744", "746", "747", "748", "749")
OPEN_CODES = {"6242", "1921", "1922", "1923"}


def census_da():
    """The 2021 Census profile by dissemination area, Québec, the corridor model's characteristics (cached on the
    Pegasus; no coordinates)."""
    sys.path.insert(0, str(CORRIDOR / "scripts"))
    import corridor_lib as CL                       # read only
    cache = CACHE / "census_da_quebec_model_characteristics.parquet"
    if not cache.exists():
        ids = ",".join(f"'{i}'" for i in CL.CHAR)
        duckdb.connect().execute(f"""
            COPY (SELECT ALT_GEO_CODE AS geo, CAST(CHARACTERISTIC_ID AS INTEGER) AS id, TRY_CAST(C1_COUNT_TOTAL AS DOUBLE) AS v
                  FROM read_csv('{CL.DA_CSV}', all_varchar=true, encoding='latin-1', header=true)
                  WHERE GEO_LEVEL = 'Dissemination area' AND CHARACTERISTIC_ID IN ({ids}))
            TO '{cache}' (FORMAT parquet)""")
    d = pd.read_parquet(cache)
    return d.pivot(index="geo", columns="id", values="v").rename(columns=CL.CHAR)[list(CL.CHAR.values())]


def modelled_rates(dauids):
    """The corridor model (fitted across 114 postal areas beginning with H: the island and Laval) applied to the
    dissemination areas of the ring: an EXTRAPOLATION outside the area of the fit, used only to split a
    municipality's count among its residences (the level is set by the SAAQ's count) and to say what its
    households account for."""
    sys.path.insert(0, str(CORRIDOR / "scripts"))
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
    da = census_da()
    da = da[da.index.isin(dauids)]
    XD = DM.features(da)[cols]
    ok = (da.households.fillna(0) > 0) & np.isfinite(XD).all(axis=1)
    rate = pd.Series(np.nan, index=da.index)
    rate[ok] = np.exp(m.predict(DM.design(XD[ok], cols)).values)
    q = rate[ok].quantile([0, 0.25, 0.5, 0.75, 1]).values
    rng_fit = {c_: (float(X[c_].min()), float(X[c_].max())) for c_ in cols}
    outside = np.zeros(int(ok.sum()), dtype=bool)
    for c_ in cols:
        outside |= (XD[ok][c_].to_numpy() < rng_fit[c_][0]) | (XD[ok][c_].to_numpy() > rng_fit[c_][1])
    print(f"corridor model « {DM.CHOSEN} » refitted on {len(f)} FSAs beginning with H (coefficients equal to the published "
          f"table, asserted); dissemination areas holding a ring unit: {len(set(dauids)):,}, in the census profile "
          f"{len(da):,}; with an estimate {int(ok.sum()):,}; without {len(set(dauids)) - int(ok.sum()):,}; modelled "
          f"automobiles per household: lowest {q[0]:.3f}, quartiles {q[1]:.3f}, {q[2]:.3f}, {q[3]:.3f}, highest {q[4]:.3f}; "
          f"areas with at least one explanatory variable outside the range of the 114 FSAs of the fit: {int(outside.sum()):,} "
          f"({100*outside.mean():.0f} %; the model is extrapolated there); census households {int(da.households.sum()):,}")
    return rate


def slots_for(d):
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


def ring_dots(T):
    t0 = time.time()
    rng = np.random.default_rng([SEED, 1])
    g = gpd.read_parquet(CACHE / "ring_units_32188.parquet")
    land = gpd.read_parquet(CACHE / "land_ring_32188.parquet").set_index("muni_code")   # round one's land: the first draws are the first file's
    names = land.muni.to_dict()
    codes = list(land.index)
    ci = {c_: i for i, c_ in enumerate(codes)}
    n_all = len(g)
    mun_all = g.code_mun.map(ci).to_numpy()
    dw_all = g.rl0311a.fillna(0).to_numpy().astype(np.int64)
    yr_all = pd.to_numeric(g.rl0307a, errors="coerce").fillna(9999).to_numpy().astype(np.int64)
    code = g.rl0105a.astype(str).str.strip().to_numpy()
    floor_all = g.rl0308a.fillna(0).to_numpy() > 0
    is_res = dw_all >= 1
    dated = (yr_all != 9999) & (yr_all >= 1700) & (yr_all <= 2026)
    open_use = np.array([c_.startswith(OPEN_PREFIXES) or c_ in OPEN_CODES for c_ in code])
    nr_ = ~is_res
    is_nonres = nr_ & ~open_use & (dated | floor_all)
    print(f"roll of the 65 municipalities: {n_all:,} units, each a point; with dwellings {int(is_res.sum()):,} "
          f"({int(dw_all.sum()):,} dwellings); without {int(nr_.sum()):,}: kept as non-residential units "
          f"{int(is_nonres.sum()):,} (use code not left out; a year of construction or a floor area); left out by use "
          f"code (vacant land, roads, parking, railways, parks, outdoor recreation, cemeteries, condominium parking) "
          f"{int((nr_ & open_use).sum()):,}; left out for having neither a year nor a floor area {int((nr_ & ~open_use & ~(dated | floor_all)).sum()):,}")
    print(f"  year of construction (rl0307a): present for {int((yr_all != 9999).sum()):,} units; marked real (rl0307b = R) "
          f"{int((g.rl0307b == 'R').sum()):,}, estimated (E) {int((g.rl0307b == 'E').sum()):,}; residences without a year "
          f"{int((is_res & (yr_all == 9999)).sum()):,} ({int(dw_all[is_res & (yr_all == 9999)].sum()):,} dwellings); residences "
          f"with a year before 1700 or after 2026: {int((is_res & (yr_all != 9999) & ~dated).sum()):,}; earliest year of a "
          f"residence {int(yr_all[is_res & dated].min())}; residences recorded 1900: {int((is_res & (yr_all == 1900)).sum()):,}, "
          f"1910: {int((is_res & (yr_all == 1910)).sum()):,}, 1950: {int((is_res & (yr_all == 1950)).sum()):,}")

    # units whose point lies outside every polygon of the 82 and more than 100 m from their own municipality's land:
    # left out (found: units of Oka's roll on Kanesatake's lands, a separate census subdivision that is not among
    # the 82); the municipality's count is placed on its other units
    csd82 = gpd.read_parquet(CACHE / "csd_82_32188.parquet")
    u82 = shapely.union_all(csd82.geometry.values); shapely.prepare(u82)
    P0 = shapely.get_coordinates(g.geometry.values)
    lg0 = np.asarray(land.geometry.reindex(codes).values)
    far = ~shapely.contains_xy(u82, P0[:, 0], P0[:, 1])
    far[far] = shapely.distance(lg0[mun_all[far]], shapely.points(P0[far])) > 100.0
    lo = pd.DataFrame(dict(m=mun_all[far & (is_res | is_nonres)], dw=dw_all[far & (is_res | is_nonres)])).groupby("m").dw.agg(["size", "sum"])
    print(f"LEFT OUT: units whose point is outside the outline of the 82 and more than 100 m from their municipality's land: "
          f"{int((far & (is_res | is_nonres)).sum()):,} ({int(dw_all[far & is_res].sum()):,} dwellings): "
          + "; ".join(f"{names[codes[k_]]} {int(r_['size']):,} units, {int(r_['sum']):,} dwellings" for k_, r_ in lo.iterrows()))
    is_res = is_res & ~far; is_nonres = is_nonres & ~far
    keep = is_res | is_nonres
    g = g[keep].reset_index(drop=True)
    mun = mun_all[keep]; dw = dw_all[keep]; yr = yr_all[keep]; res = is_res[keep]; ok_year = dated[keep]
    lot = pd.to_numeric(g.rl0302a, errors="coerce").to_numpy().astype(float)
    P = shapely.get_coordinates(g.geometry.values)
    n = len(g)
    nM = len(codes)

    # ---- dissemination area of each unit, by its point
    b = tuple(gpd.GeoSeries([shapely.box(*land.total_bounds).buffer(2000)], crs=32188).to_crs(3347).total_bounds)
    da = gpd.read_file(DA_SHP, columns=["DAUID"], bbox=b).to_crs(32188)
    pts = gpd.GeoDataFrame(geometry=g.geometry.values, crs=32188)
    h = gpd.sjoin(pts, da[["DAUID", "geometry"]], predicate="within", how="left")
    h = h[~h.index.duplicated()]
    v = h["DAUID"].reindex(pts.index)
    miss = v.isna()
    if miss.any():
        near = gpd.sjoin_nearest(pts[miss], da[["DAUID", "geometry"]], how="left")
        near = near[~near.index.duplicated()]
        v[miss] = near["DAUID"].reindex(v.index[miss])
    dauid = v.to_numpy().astype(str)
    print(f"  dissemination area by point for {int((~miss).sum()):,} of the {n:,} units of the placement, by the nearest area for "
          f"{int(miss.sum()):,}; areas holding a unit {len(set(dauid)):,}  ({time.time()-t0:.0f} s)")

    # ---- construction years of the units without one
    yr2 = yr.copy()
    for kind, mask in (("residential", res), ("non-residential", ~res)):
        unk = mask & ~ok_year
        n_fb = 0
        for a in np.unique(mun[unk]):
            todo = np.flatnonzero(unk & (mun == a))
            src = np.flatnonzero(mask & ok_year & (mun == a))
            if len(src) == 0:
                src = np.flatnonzero(mask & ok_year); n_fb += len(todo)
            pr = dw[src] / dw[src].sum() if kind == "residential" else None
            yr2[todo] = yr[src[rng.choice(len(src), size=len(todo), p=pr)]]
        print(f"construction years drawn for {int(unk.sum()):,} {kind} units ({int(dw[unk].sum()):,} dwellings) from the dated "
              f"units of the kind in the same municipality; in a municipality with no dated unit of the kind: {n_fb}")
    assert ((yr2 >= 1700) & (yr2 <= 2026)).all()

    # ---- the rate by dissemination area
    rate_da = modelled_rates(dauid)
    r_unit = rate_da.reindex(dauid).to_numpy().copy()
    has = np.isfinite(r_unit)
    mm = pd.Series(dw[res & has] * r_unit[res & has]).groupby(mun[res & has]).sum() / \
        pd.Series(dw[res & has]).groupby(mun[res & has]).sum()
    ring_mean = float((dw[res & has] * r_unit[res & has]).sum() / dw[res & has].sum())
    fill = pd.Series(mun[res & ~has]).map(mm).to_numpy()
    n_rm = int(np.isnan(fill).sum())
    r_unit[res & ~has] = np.where(np.isnan(fill), ring_mean, fill)
    norate_dw = pd.Series(dw[res & ~has]).groupby(mun[res & ~has]).sum()
    print(f"FALLBACK: residential units in a dissemination area with no estimate: {int((res & ~has).sum()):,} "
          f"({int(dw[res & ~has].sum()):,} dwellings = {100*dw[res & ~has].sum()/dw[res].sum():.2f} % of the ring's); they take "
          f"the dwelling-weighted mean rate of their municipality ({n_rm} of them the ring's mean {ring_mean:.3f}); "
          f"dwelling-weighted mean rate over the residences {float((dw[res]*r_unit[res]).sum()/dw[res].sum()):.3f}; largest: "
          + "; ".join(f"{names[codes[k_]]} {int(v_):,}" for k_, v_ in norate_dw.sort_values(ascending=False).head(5).items()))
    base = np.where(res, dw * np.where(res, r_unit, 0.0), 0.0)

    # ---- OpenStreetMap building outlines
    bld = gpd.read_parquet(CACHE / "osm_region_buildings_32188.parquet")
    bg = np.asarray(bld.geometry.values)
    tree = shapely.STRtree(bg)
    allp = shapely.points(P)
    qi, bi = tree.query_nearest(allp, max_distance=OUTLINE_WITHIN_M, all_matches=False)
    _, first_ = np.unique(qi, return_index=True)          # one outline a unit (ties: the first returned)
    qi, bi = qi[first_], bi[first_]
    near_out = np.full(n, -1, dtype=np.int64)
    near_out[qi] = bi
    inside = np.zeros(n, dtype=bool)
    inside[qi] = shapely.distance(allp[qi], bg[bi]) == 0
    draw_out = near_out.copy()
    has_out = (near_out >= 0) & ~res                      # non-residential units only (their weights)
    hasr = (near_out >= 0) & res
    print(f"OpenStreetMap buildings within 500 m of the ring's municipalities: {len(bld):,} outlines. Residences: of the "
          f"{int(res.sum()):,} residential units ({int(dw[res].sum()):,} dwellings), {int(hasr.sum()):,} "
          f"({int(dw[hasr].sum()):,} dwellings) have an outline within {OUTLINE_WITHIN_M:g} m of their point (the point inside "
          f"it for {int((inside & res).sum()):,}); {int((res & ~hasr).sum()):,} units ({int(dw[res & ~hasr].sum()):,} dwellings = "
          f"{100*dw[res & ~hasr].sum()/dw[res].sum():.1f} %) have NONE and keep the {OFFSET_M:g} m disc around the point")
    no_out_m = pd.DataFrame(dict(m=mun[res], none=(~hasr[res]).astype(int), dw=dw[res], dwn=dw[res] * (~hasr[res]))).groupby("m").sum()
    uniq_r = np.unique(near_out[hasr])
    res_g = np.empty(len(bg), dtype=object)
    res_g[uniq_r] = shapely.buffer(bg[uniq_r], BUFFER_M, quad_segs=8)
    shapely.prepare(res_g[uniq_r])
    res_bounds = np.zeros((len(bg), 4)); res_bounds[uniq_r] = shapely.bounds(res_g[uniq_r])
    res_area = np.zeros(len(bg)); res_area[uniq_r] = shapely.area(res_g[uniq_r])
    print(f"  polygons for the residences' dots: {len(uniq_r):,} distinct outlines, each buffered by {BUFFER_M:g} m: area median "
          f"{np.median(res_area[uniq_r]):,.0f} m2 (the outlines themselves: {np.median(shapely.area(bg[uniq_r])):,.0f} m2)  ({time.time()-t0:.0f} s)")
    nr_i = np.flatnonzero(~res)
    barea = np.zeros(n); barea[has_out] = shapely.area(bg[near_out[has_out]])
    disc = np.pi * NO_OUTLINE_M ** 2
    lot_nr = np.where(np.isfinite(lot) & (lot > 0), lot, np.where(has_out, barea, disc))
    grp_lot = np.ones(n)
    grp_lot[has_out] = pd.Series(lot_nr[has_out]).groupby(near_out[has_out]).transform("sum").to_numpy()
    avail_poly = np.where(has_out, barea, disc)
    unit_avail = np.where(has_out, barea * lot_nr / grp_lot, disc)
    wlot = np.zeros(n)
    wlot[nr_i] = np.minimum(lot_nr[nr_i], unit_avail[nr_i])
    small = np.zeros(n, dtype=bool); small[nr_i] = avail_poly[nr_i] < AVAIL_MIN_M2
    print(f"  non-residential units {len(nr_i):,}: with an outline within {OUTLINE_WITHIN_M:g} m {int(has_out.sum()):,}, without "
          f"{int((~has_out[nr_i]).sum()):,} (their dots within {NO_OUTLINE_M:g} m of the point); no lot area in the roll "
          f"{int((~(np.isfinite(lot[nr_i]) & (lot[nr_i] > 0))).sum()):,}; outline under {AVAIL_MIN_M2:g} m2: {int(small[nr_i].sum()):,}")

    # ---- targets at the end of 2024: the SAAQ's count by municipality
    sa = pd.read_csv(REG / "vehicles_by_municipality_ring.csv", dtype={"muni_code": str})
    sa = sa[(sa.year == 2024) & (sa.in_cmm == "yes") & ~sa.region_code.isin([6, 13])].set_index("muni_code").all_vehicles
    assert len(sa) == 65 and set(sa.index) == set(codes) and int(sa.sum()) == RING_2024 == int(T.ring[2024])
    tv = sa.reindex(codes).to_numpy().astype(np.int64)
    e24 = yr2 <= 2024
    HF = np.zeros(nM); Lsum = np.zeros(nM); dwF = np.zeros(nM); nrN = np.zeros(nM)
    m_ = e24 & res
    np.add.at(HF, mun[m_], base[m_]); np.add.at(dwF, mun[m_], dw[m_])
    m_ = e24 & ~res
    all_small = pd.Series(small[m_]).groupby(mun[m_]).all()
    keep_m = set(all_small[all_small].index)
    drop_small = small & ~np.isin(mun, list(keep_m))
    wlot[drop_small] = 0.0
    np.add.at(Lsum, mun[m_], wlot[m_]); np.add.at(nrN, mun[m_], wlot[m_] > 0)
    assert (HF > 0).all(), "a municipality with no residence built by 2024"
    E = np.where(Lsum > 0, np.maximum(tv - HF, 0.0), 0.0)
    E = np.minimum(np.round(E), tv).astype(np.int64)      # whole dots, so each municipality's two cells are whole numbers
    aF = (tv - E) / HF
    stuck = [names[codes[k_]] for k_ in range(nM) if tv[k_] - HF[k_] > 0.5 and Lsum[k_] == 0]
    print(f"rule, end of 2024: household amount of the ring (dwellings built by 2024 x modelled rate, the model's own "
          f"scale) {HF.sum():,.0f} against {RING_2024:,} vehicles; municipalities with an excess {int((E > 0).sum())} of {nM} "
          f"(excess {E.sum():,} dots = {100*E.sum()/RING_2024:.2f} % of the ring's, on non-residential units); "
          f"municipalities whose residences are scaled down {int((aF < 1 - 1e-9).sum())} (factor: lowest {aF.min():.3f}, "
          f"median {np.median(aF):.3f}, highest {aF.max():.3f}); with an excess and no non-residential unit (it stays on "
          f"the residences): " + (", ".join(stuck) or "none"))
    W = np.zeros(n)
    W[res] = base[res] * aF[mun[res]]
    W[~res] = (E / np.where(Lsum > 0, Lsum, 1.0))[mun[~res]] * wlot[~res]
    used = W > 0
    grp = mun * 2 + (~res).astype(int)

    # ---- keys: cumulative rounding inside each (municipality, kind) cell at the level of 2024, in a random order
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

    landg = np.asarray(land.geometry.reindex(codes).values)
    shapely.prepare(landg)
    shapely.prepare(bg)
    bbounds = shapely.bounds(bg)
    on_land_pt = shapely.contains_xy(landg[mun], P[:, 0], P[:, 1])

    fb_poly = {}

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
            todo = np.flatnonzero(draw_out[u] >= 0)
            for _ in range(MAX_TRIES):
                if len(todo) == 0:
                    break
                isr = res[u[todo]]
                oo = draw_out[u[todo]]
                b_ = np.where(isr[:, None], res_bounds[oo], bbounds[oo])
                qx = b_[:, 0] + rng.random(len(todo)) * (b_[:, 2] - b_[:, 0])
                qy = b_[:, 1] + rng.random(len(todo)) * (b_[:, 3] - b_[:, 1])
                gg = bg[oo].copy(); gg[isr] = res_g[oo][isr]
                ok_ = shapely.contains_xy(gg, qx, qy)
                px[todo[ok_]] = qx[ok_]; py[todo[ok_]] = qy[ok_]
                todo = todo[~ok_]
            if len(todo):
                rp = shapely.get_coordinates(shapely.point_on_surface(bg[draw_out[u[todo]]]))
                px[todo] = rp[:, 0]; py[todo] = rp[:, 1]
            qx32 = px.astype(np.float32); qy32 = py.astype(np.float32)
            ok = shapely.contains_xy(landg[mun[u]], qx32.astype(np.float64), qy32.astype(np.float64))
            x[pending[ok]] = qx32[ok]; yv[pending[ok]] = qy32[ok]
            if attempt == 0:
                redrawn = int((~ok).sum())
            pending = pending[~ok]
        n_pt = len(pending); n_off = 0
        if n_pt:
            # the fallback (not in the two-island rule, where it concerned no row that mattered): the dot is drawn
            # uniformly in the part of the municipality's land within (d + 25) m of the unit's point, d being the
            # point's distance to that land (0 for a point on land); drawn again until the stored float32 is on land
            for b_ in pending:
                u_ = int(ui[b_])
                if u_ not in fb_poly:
                    lg = landg[mun[u_]]
                    p_ = shapely.Point(P[u_])
                    d0 = float(shapely.distance(lg, p_))
                    fp_ = shapely.intersection(lg, shapely.buffer(p_, d0 + OFFSET_M))
                    fb_poly[u_] = (fp_, shapely.bounds(fp_), d0)
                fp_, bd_, d0 = fb_poly[u_]
                n_off += d0 > 0
                for _ in range(2000):
                    qx = np.float32(bd_[0] + rng.random() * (bd_[2] - bd_[0])); qy = np.float32(bd_[1] + rng.random() * (bd_[3] - bd_[1]))
                    if shapely.contains_xy(fp_, float(qx), float(qy)) and shapely.contains_xy(landg[mun[u_]], float(qx), float(qy)):
                        break
                else:
                    raise AssertionError("no land found near a unit")
                x[b_], yv[b_] = qx, qy
        return x, yv, redrawn, n_pt, n_off

    # ---- the pool, year by year
    uu = np.flatnonzero(used)
    Wp, yp, kp = W[uu], yr2[uu], key[uu]
    Tt = T.ring.to_numpy().astype(np.int64)
    order_y = np.argsort(yp, kind="stable")
    cumW = np.cumsum(Wp[order_y]); ysort = yp[order_y]
    S = np.array([cumW[np.searchsorted(ysort, y, side="right") - 1] if (ysort <= y).any() else 0.0
                  for y in range(1899, 2026)])
    assert all(S[i] > 0 for i in range(127) if Tt[i] > 0), "a year with vehicles and no unit built"
    level = np.divide(Tt, S, out=np.zeros(len(Tt)), where=S > 0)
    print(f"level (the ring's value over the weight of the units built by the year): 1926 {level[27]:.3f}, 1959 {level[60]:.3f}, "
          f"1980 {level[81]:.3f}, 2000 {level[101]:.3f}, 2024 {level[125]:.6f}, 2025 {level[126]:.4f}; highest {level.max():.3f} "
          f"in {1899 + int(level.argmax())}")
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
        yrows.append(dict(year=y, pool="C", target=int(Tt[yi]), eligible_weight=float(S[yi]), level=cut,
                          born=len(born), removed=len(died), living_before=int(prev.sum()),
                          eligible_dwellings=int(dw[uu][(yp <= y) & res[uu]].sum())))
        prev = alive
    birth = np.concatenate(b_list); cand = np.concatenate(c_list); death = np.array(death)
    dc = np.unique(cand)
    ui = uu[cu[dc]]
    pos = np.searchsorted(dc, cand)
    firstlife = np.zeros(len(cand), dtype=bool)
    firstlife[np.unique(pos, return_index=True)[1]] = True
    extra = np.flatnonzero(~firstlife & ~res[ui[pos]])
    pos[extra] = len(dc) + np.arange(len(extra))
    ui = np.concatenate([ui, uu[cu[cand[extra]]]])
    print(f"pool C: {len(uu):,} units with a weight (residential {int(res[uu].sum()):,}, non-residential {int((~res[uu]).sum()):,}); "
          f"candidate dots {nc:,} (cap {cap:.4f}); lives {nrow:,}; distinct dots {len(dc):,}; dots with more than one life "
          f"{int((np.bincount(cand, minlength=nc) > 1).sum()):,}  ({time.time()-t0:.0f} s)")
    x, yv, redrawn, n_pt, n_off = draw(ui)
    print(f"  positions: {len(ui):,} ({len(extra):,} of them later lives on non-residential units); off the municipality's land "
          f"at the first draw and drawn again: {redrawn:,}; after {LAND_TRIES} tries drawn by the fallback (the municipality's land within 25 m of the point, or within d + 25 m when the point is d m off the land): {n_pt}; of "
          f"which the point itself was off its municipality's land layer: {n_off}; units of the "
          f"placement whose point is off their municipality's land layer: {int((~on_land_pt[uu]).sum()):,}  ({time.time()-t0:.0f} s)")
    dots = pd.DataFrame(dict(x=x[pos], y=yv[pos], pool="C", birth=birth, death=death, unit=ui[pos]))
    n_dup_first = None
    for it_ in range(60):
        dup = np.flatnonzero(dots[["x", "y"]].duplicated().to_numpy())
        if n_dup_first is None:
            n_dup_first = len(dup)
        if len(dup) == 0:
            break
        nx, ny, *_ = draw(dots.unit.to_numpy()[dup])
        dots.loc[dup, "x"] = nx; dots.loc[dup, "y"] = ny
    assert len(dup) == 0, len(dup)
    print(f"  rows of pool C sharing a stored position after the first draw: {n_dup_first:,}; drawn again until none "
          f"({it_} pass(es)); ASSERT OK: no two rows of pool C at one stored position (stronger than « no two living dots »)")
    dots["year0"] = np.floor(dots.birth - 1e-9).astype(int)
    dots = dots.sort_values(["year0", "birth"], kind="stable").reset_index(drop=True)
    dots["stack_pos"] = slots_for(dots)
    unit_of = dots.unit.to_numpy()
    n_r2 = 0
    if R2:
        land2 = gpd.read_parquet(LAND_RING).set_index("muni_code")
        landg = np.asarray(land2.geometry.reindex(codes).values)      # draw() now tests this land
        shapely.prepare(landg)
        rng = np.random.default_rng([SEED, 3])
        fb_poly.clear()
        wet = np.flatnonzero(~shapely.contains_xy(landg[mun[unit_of]], dots.x.to_numpy().astype(np.float64), dots.y.to_numpy().astype(np.float64)))
        n_r2 = len(wet)
        al24_ = (dots.birth.to_numpy() <= 2025.0) & (dots.death.to_numpy() > 2025.0)
        print(f"ROUND TWO: ring rows (lives of any year) in an OpenStreetMap water polygon: {n_r2:,} of {len(dots):,} (living at the "
              f"end of 2024: {int(al24_[wet].sum()):,}); on {len(np.unique(unit_of[wet])):,} units; re-placed near the same unit")
        todo = wet
        for it2 in range(60):
            nx, ny, rd_, np_, no_ = draw(unit_of[todo])
            dots.loc[todo, "x"] = nx; dots.loc[todo, "y"] = ny
            dupm = dots[["x", "y"]].duplicated(keep=False).to_numpy()
            todo = wet[dupm[wet]]
            if it2 == 0:
                print(f"  drawn again at the first try because off land: {rd_:,}; by the fallback (land within d + 25 m of the point): {np_:,}")
            if len(todo) == 0:
                break
        assert len(todo) == 0 and not dots[["x", "y"]].duplicated().any()
        on_land_pt = shapely.contains_xy(landg[mun], P[:, 0], P[:, 1])
    X64 = dots.x.to_numpy().astype(np.float64); Y64 = dots.y.to_numpy().astype(np.float64)
    bb_, dd_ = dots.birth.to_numpy(), dots.death.to_numpy()
    onl = shapely.contains_xy(landg[mun[unit_of]], X64, Y64)
    assert onl.all(), int((~onl).sum())
    dist = np.hypot(X64 - P[unit_of, 0], Y64 - P[unit_of, 1])
    r_rows = res[unit_of]
    o_rows = draw_out[unit_of] >= 0
    moved = np.zeros(len(dots), dtype=bool)                      # rows put on (or beside) the unit's own point: outside the rule's distances
    d_out = np.zeros(len(dots)); d_out[o_rows] = shapely.distance(bg[draw_out[unit_of[o_rows]]], shapely.points(X64[o_rows], Y64[o_rows]))
    lim = np.where(o_rows, np.where(r_rows, BUFFER_M, 0.0), np.where(r_rows, OFFSET_M, NO_OUTLINE_M)) + 0.6
    meas = np.where(o_rows, d_out, dist)
    moved = meas > lim
    print(f"ASSERT OK (ring): all {len(dots):,} rows on the land layer of their unit's own municipality. Rows on residences "
          f"{int(r_rows.sum()):,}: {int((r_rows & o_rows).sum()):,} within {BUFFER_M:g} m of an outline, {int((r_rows & ~o_rows).sum()):,} "
          f"within {OFFSET_M:g} m of a point with no outline; rows on non-residential units {int((~r_rows).sum()):,} "
          f"({int((~r_rows & o_rows).sum()):,} inside an outline, {int((~r_rows & ~o_rows).sum()):,} within {NO_OUTLINE_M:g} m of a "
          f"point). Rows outside these distances (the fallback: land within d + 25 m of a point d m off its municipality's land, or a point whose outline lies off that land): "
          f"{int(moved.sum()):,}, the farthest {meas[moved].max(initial=0.0):.1f} m from the outline or point")
    dpt = shapely.distance(landg[mun[uu]], shapely.points(P[uu]))
    print(f"  units of the placement whose point is off their municipality's land layer: {int((dpt > 0).sum()):,}; distance to it: median {np.median(dpt[dpt > 0]):.0f} m, 90th percentile {np.quantile(dpt[dpt > 0], 0.9):.0f} m, largest {dpt.max():.0f} m; farther than 100 m: {int((dpt > 100).sum()):,}")

    # ---- crowded outlines (end of 2025): figures only
    a25 = (bb_ <= 2026.0) & (dd_ > 2026.0)
    m25 = a25 & o_rows & r_rows
    oc = pd.Series(1, index=draw_out[unit_of[m25]]).groupby(level=0).sum()
    oa = pd.Series(res_area[oc.index.to_numpy()], index=oc.index)
    per = oa / oc
    rmask = res & (draw_out >= 0)
    ures = pd.Series(draw_out[rmask]).value_counts()
    udw = pd.Series(dw[rmask]).groupby(draw_out[rmask]).sum()
    umun = pd.Series(mun[rmask]).groupby(draw_out[rmask]).first()
    crowd = per[per < CROWDED_M2]
    print(f"BUFFERED outlines holding a living residential dot at the end of 2025: {len(oc):,} ({int(oc.sum()):,} dots); m2 of "
          f"buffered outline a dot: median {per.median():.0f}, lowest {per.min():.2f}; under {CROWDED_M2:g} m2 a dot: {len(crowd):,} "
          f"outlines holding {int(oc[crowd.index].sum()):,} dots ({100*oc[crowd.index].sum()/a25.sum():.2f} % of the ring's); under "
          f"5 m2: {int((per < 5).sum()):,} ({int(oc[per < 5].sum()):,} dots); under 2 m2: {int((per < 2).sum()):,} ({int(oc[per < 2].sum()):,} dots)")
    rows_c = []
    for k_ in per.sort_values().index[:10]:
        rows_c.append(dict(m2_a_dot=round(float(per[k_]), 2), dots=int(oc[k_]), buffered_outline_m2=round(float(oa[k_]), 1),
                           residential_units=int(ures.get(k_, 0)), dwellings=int(udw.get(k_, 0)),
                           municipality=names[codes[int(umun[k_])]]))
        print("  " + "; ".join(f"{a_}: {b__}" for a_, b__ in rows_c[-1].items()))
    pd.DataFrame(rows_c).to_csv(HERE / f"crowded_outlines_ten_worst_ring{SFX}.csv", index=False)
    # the 25 m discs of residences with no outline: units sharing a point share the disc (figures only)
    md = a25 & r_rows & ~o_rows
    pk = pd.MultiIndex.from_arrays([np.round(P[unit_of[md], 0], 1), np.round(P[unit_of[md], 1], 1)])
    dk = pd.Series(1, index=pk).groupby(level=[0, 1]).sum()
    rk = pd.MultiIndex.from_arrays([np.round(P[res & (draw_out < 0), 0], 1), np.round(P[res & (draw_out < 0), 1], 1)])
    ddw = pd.Series(dw[res & (draw_out < 0)], index=rk).groupby(level=[0, 1]).sum()
    dmu = pd.Series(mun[res & (draw_out < 0)], index=rk).groupby(level=[0, 1]).first()
    dsc = np.pi * OFFSET_M ** 2
    print(f"DISCS (residences with no outline; {dsc:,.0f} m2 each): {len(dk):,} points hold a living dot at the end of 2025 "
          f"({int(dk.sum()):,} dots); under {CROWDED_M2:g} m2 a dot: {int((dsc / dk < CROWDED_M2).sum()):,} discs holding "
          f"{int(dk[dsc / dk < CROWDED_M2].sum()):,} dots ({100*dk[dsc / dk < CROWDED_M2].sum()/a25.sum():.2f} % of the ring's); under 5 m2: "
          f"{int((dsc / dk < 5).sum()):,} ({int(dk[dsc / dk < 5].sum()):,} dots)")
    rows_k = []
    for k_ in dk.sort_values(ascending=False).index[:10]:
        rows_k.append(dict(m2_a_dot=round(dsc / int(dk[k_]), 2), dots=int(dk[k_]), disc_m2=round(dsc, 1), dwellings=int(ddw[k_]),
                           municipality=names[codes[int(dmu[k_])]]))
        print("  " + "; ".join(f"{a_}: {b__}" for a_, b__ in rows_k[-1].items()))
    pd.DataFrame(rows_k).to_csv(HERE / f"crowded_discs_ten_worst_ring{SFX}.csv", index=False)

    # ---- the end of 2024 by municipality
    al24 = (bb_ <= 2025.0) & (dd_ > 2025.0)
    u24 = unit_of[al24]
    cnt = np.bincount(mun[u24], minlength=nM)
    cnt_nr = np.bincount(mun[u24], weights=(~res[u24]).astype(float), minlength=nM).astype(int)
    tab = pd.DataFrame(dict(muni_code=codes, municipality=[names[c_] for c_ in codes], saaq_2024=tv, dots_end_2024=cnt,
                            difference=cnt - tv, dwellings_built_by_2024=dwF.astype(int), household_amount=HF.round(1),
                            residences_factor=aF.round(4), excess_to_non_residential=E,
                            excess_share_pct=(100 * E / tv).round(2), dots_on_non_residential_units=cnt_nr,
                            non_residential_units_with_weight=nrN.astype(int),
                            residential_units=np.bincount(mun[res], minlength=nM),
                            residential_units_with_no_outline=no_out_m.reindex(range(nM)).none.astype(int).to_numpy(),
                            dwellings_with_no_outline_pct=(100 * no_out_m.reindex(range(nM)).dwn / no_out_m.reindex(range(nM)).dw).round(1).to_numpy(),
                            dwellings_in_area_with_no_rate=norate_dw.reindex(range(nM)).fillna(0).astype(int).to_numpy(),
                            dots_per_dwelling=(cnt / dwF).round(3)))
    tab.to_csv(HERE / f"placement_ring_by_municipality{SFX}.csv", index=False)
    print(f"end of 2024, the ring's dots by municipality (by the unit's municipality) against the SAAQ's count, 65 rows: "
          f"largest absolute difference {int(np.abs(cnt - tv).max())}; sum {int(cnt.sum()):,}")
    assert (cnt == tv).all(), tab[tab.difference != 0][["municipality", "saaq_2024", "dots_end_2024"]]
    print("ASSERT OK: the ring's dots in each of the 65 municipalities at the end of 2024 equal the SAAQ's 2024 count")
    nrd = int(cnt_nr.sum())
    print(f"dots on non-residential units at the end of 2024: {nrd:,} of {RING_2024:,} = {100*nrd/RING_2024:.2f} %")
    w_ = tab.sort_values("excess_share_pct", ascending=False).head(8)
    print("  largest shares of excess: " + "; ".join(f"{r.municipality} {r.excess_share_pct:.1f} % ({r.excess_to_non_residential:,} of {r.saaq_2024:,}; "
                                                     f"{r.non_residential_units_with_weight:,} units)" for r in w_.itertuples()))
    w_ = tab.sort_values("dwellings_with_no_outline_pct", ascending=False).head(8)
    print("  largest shares of dwellings with no outline: " + "; ".join(f"{r.municipality} {r.dwellings_with_no_outline_pct:.1f} %" for r in w_.itertuples()))
    yt = pd.DataFrame(yrows)
    yt["target_change"] = yt.target.diff().fillna(yt.target)
    yt.round({"eligible_weight": 1, "level": 6}).to_csv(HERE / f"placement_ring_by_year{SFX}.csv", index=False)
    yt["decade"] = (yt.year // 10) * 10
    rows_d = []
    for dec, d_ in yt.groupby("decade"):
        last = min(dec + 9, 2025)
        rz = d_[d_.target_change > 0]
        rows_d.append(dict(decade=f"{dec}s", removed_and_replaced_in_rising_years=int(rz.removed.sum()),
                           removed_in_falling_years=int(d_[d_.target_change <= 0].removed.sum()), born=int(d_.born.sum()),
                           living_at_last_year_end=int(T.ring[last]),
                           replaced_share_pct=round(100 * rz.removed.sum() / max(int(T.ring[last]), 1), 2)))
    pd.DataFrame(rows_d).to_csv(HERE / f"replaced_by_decade_ring{SFX}.csv", index=False)
    print("ring: dots removed in years when the ring's value rises (each replaced by a dot elsewhere), by decade "
          "(removed; living at the decade's last year end; share): " + "; ".join(
              f"{r['decade']} {r['removed_and_replaced_in_rising_years']:,} / {r['living_at_last_year_end']:,} = {r['replaced_share_pct']} %" for r in rows_d))
    print(f"  earliest units: residences built by 1899: {int((res[uu] & (yp <= 1899)).sum()):,}, by 1926: "
          f"{int((res[uu] & (yp <= 1926)).sum()):,}, by 1959: {int((res[uu] & (yp <= 1959)).sum()):,}  ({time.time()-t0:.0f} s)")
    dots["muni_code"] = np.array(codes)[mun[unit_of]]
    info = dict(dwellings=int(dw[res].sum()), land=landg, mun_row=mun[unit_of])
    return dots[["x", "y", "pool", "birth", "death", "stack_pos", "muni_code"]], info


def main():
    t0 = time.time()
    T = pd.read_csv(REG / "values" / "region_values_by_year.csv").set_index("year")
    assert list(T.index) == list(range(1899, 2026))
    assert (T.island + T.laval + T.ring == T.total).all()
    old = pd.read_parquet(TWO)
    chk2 = pd.read_csv(REC / "laval" / "video" / "dots_by_year_check_two_islands.csv").set_index("year")
    ob, od = old.birth.to_numpy(), old.death.to_numpy()
    opl = old.pool.astype(str).to_numpy()
    for y in range(1899, 2026):
        al = (ob <= y + 1) & (od > y + 1)
        nM_, nR_, nL_ = (int((al & (opl == p)).sum()) for p in "MRL")
        assert nM_ + nR_ == int(T.island[y]) and nL_ == int(T.laval[y]), (y, nM_ + nR_, int(T.island[y]), nL_, int(T.laval[y]))
        assert nM_ == int(chk2.living_M[y]) and nR_ == int(chk2.living_R[y])
    print(f"two-island file read: {len(old):,} rows; its living dots equal the region table's island and Laval columns at "
          f"all 127 year ends (asserted)")
    ring, info = ring_dots(T)
    isl = old.copy()
    isl["pool"] = isl.pool.astype(str)
    isl["muni_code"] = ""
    isl["src"] = np.arange(len(old))
    ring["src"] = -1
    ring["x"] = ring.x.astype(np.float32); ring["y"] = ring.y.astype(np.float32)
    dots = pd.concat([isl, ring], ignore_index=True)
    dots["year0"] = np.floor(dots.birth - 1e-9).astype(int)
    dots["pool_o"] = dots.pool.map({"M": 0, "R": 1, "L": 2, "C": 3})
    dots = dots.sort_values(["year0", "pool_o", "birth"], kind="stable").reset_index(drop=True)
    out = dots[["x", "y", "pool", "birth", "death", "stack_pos", "muni_code"]].copy()
    out["pool"] = pd.Categorical(out.pool, categories=["M", "R", "L", "C"])
    out["stack_pos"] = out.stack_pos.astype(np.int64)
    assert str(out.x.dtype) == "float32"
    bb, dd = out.birth.to_numpy(), out.death.to_numpy()
    pl = out.pool.astype(str).to_numpy()
    X = out.x.to_numpy(); Y = out.y.to_numpy()
    # the island's and Laval's rows are the two-island file's, unchanged
    k = dots.src.to_numpy()
    s = k >= 0
    assert (np.diff(k[s]) > 0).all() and s.sum() == len(old), "the two-island rows are not in their order"
    assert (X[s] == old.x.to_numpy()).all() and (Y[s] == old.y.to_numpy()).all() and (bb[s] == ob).all() \
        and (dd[s] == od).all() and (pl[s] == opl).all() and (out.stack_pos.to_numpy()[s] == old.stack_pos.to_numpy()).all()
    print(f"ASSERT OK: the {int(s.sum()):,} rows of pools M, R and L are the two-island file's rows, in their order, with the "
          f"same x, y, pool, birth, death and slot (compared value for value)")
    rows = []
    for y in range(1899, 2026):
        al = (bb <= y + 1) & (dd > y + 1)
        nm, nr, nl, ncc = (int((al & (pl == p)).sum()) for p in "MRLC")
        assert nm + nr == int(T.island[y]) and nl == int(T.laval[y]) and ncc == int(T.ring[y]) and nm + nr + nl + ncc == int(T.total[y]), y
        assert nm == int(chk2.living_M[y]) and nr == int(chk2.living_R[y])
        s_ = out.stack_pos.to_numpy()[al & (pl == "C")]
        assert len(np.unique(s_)) == len(s_)
        rows.append(dict(year=y, total=int(T.total[y]), island=int(T.island[y]), laval=int(T.laval[y]), ring=int(T.ring[y]),
                         living_M=nm, living_R=nr, living_L=nl, living_C=ncc, living_total=nm + nr + nl + ncc,
                         status_shown=T.status_shown[y]))
    pd.DataFrame(rows).to_csv(HERE / f"dots_by_year_check_region{SFX}.csv", index=False)
    print("ASSERT OK: living dots == the value at all 127 year ends for each of the four pools (M and R against the "
          "two-island record, M + R against the island's value, L against Laval's, C against the ring's) and for the total")

    # ---- land and outline
    X64, Y64 = X.astype(np.float64), Y.astype(np.float64)
    il = shapely.union_all(gpd.read_parquet(ISLAND_LAND).geometry.values); shapely.prepare(il)
    ll = gpd.read_parquet(LAVAL_LAND).geometry.iloc[0]; shapely.prepare(ll)
    mi = (pl == "M") | (pl == "R"); ml = pl == "L"; mc = pl == "C"
    on_i = shapely.contains_xy(il, X64[mi], Y64[mi]); on_l = shapely.contains_xy(ll, X64[ml], Y64[ml])
    assert on_i.all() and on_l.all()
    csd = gpd.read_parquet(CACHE / "csd_82_32188.parquet")
    # ring rows: each on its own municipality's land (asserted in ring_dots on the float64 of the stored float32);
    # here again from the file's own columns, and against the municipality's census polygon
    cg = csd.set_index("muni_code").geometry
    codes_c = out.muni_code.to_numpy()[mc]
    ok_c = np.zeros(int(mc.sum()), dtype=bool)
    lr = gpd.read_parquet(LAND_RING).set_index("muni_code").geometry
    for c_ in np.unique(codes_c):
        m_ = codes_c == c_
        g_ = lr[c_]; shapely.prepare(g_)
        ok_c[m_] = shapely.contains_xy(g_, X64[mc][m_], Y64[mc][m_])
    assert ok_c.all(), int((~ok_c).sum())
    out82 = shapely.union_all(csd.geometry.values); shapely.prepare(out82)
    in82 = shapely.contains_xy(out82, X64, Y64)
    print(f"ASSERT OK: no dot off land: all {int(mi.sum()):,} island rows on the island's land layer, all {int(ml.sum()):,} "
          f"Laval rows on Laval's, all {int(mc.sum()):,} ring rows on the land layer of the municipality they are counted in "
          f"(so the count by position equals the count by unit)")
    print(f"outline of the 82 (the union of their 2021 census subdivision polygons): rows outside it {int((~in82).sum()):,} "
          f"(island {int((~in82 & mi).sum())}, Laval {int((~in82 & ml).sum())}, ring {int((~in82 & mc).sum())})")
    assert in82[mc].all()
    n_out_old = int((~in82 & ~mc).sum())

    al25 = (bb <= 2026.0) & (dd > 2026.0)
    for p in "MRLC":
        m = al25 & (pl == p)
        pts = np.column_stack([X64[m], Y64[m]])
        cnt = cKDTree(pts).query_ball_point(pts, 2.0, return_length=True)
        dupn = int(pd.DataFrame(pts).duplicated().sum())
        print(f"end of 2025, pool {p}: {int(m.sum()):,} living dots; the largest number within 2 m of one of them (itself "
              f"included) {int(cnt.max())}; dots with 10 or more within 2 m: {int((cnt >= 10).sum()):,}; exact shared stored positions {dupn:,}")
        if p == "C":
            assert dupn == 0
    for y in range(1899, 2026):                                    # no two LIVING ring dots at one stored position, every year end
        m = (bb <= y + 1) & (dd > y + 1) & mc
        assert not pd.DataFrame(dict(x=X[m], y=Y[m])).duplicated().any(), y
    print("ASSERT OK: no two living ring dots at one stored position at any of the 127 year ends")
    print(f"dots per dwelling at the end of 2025: ring {int((al25 & mc).sum()) / info['dwellings']:.2f} "
          f"({int((al25 & mc).sum()):,} dots, {info['dwellings']:,} dwellings in the roll)")
    if R2:
        f1 = pd.read_parquet(FIRST)
        assert len(f1) == len(out) and list(f1.columns) == list(out.columns)
        same_other = all((f1[c_].to_numpy() == out[c_].to_numpy()).all() for c_ in ("birth", "death", "stack_pos")) \
            and (f1.pool.astype(str).to_numpy() == pl).all() and (f1.muni_code.to_numpy() == out.muni_code.to_numpy()).all()
        assert same_other, "a column other than x, y differs from the first file"
        ch = (f1.x.to_numpy() != X) | (f1.y.to_numpy() != Y)
        assert not ch[~mc].any(), "a row of the island or Laval moved"
        al24 = (bb <= 2025.0) & (dd > 2025.0)
        mv = np.hypot(f1.x.to_numpy()[ch].astype(float) - X64[ch], f1.y.to_numpy()[ch].astype(float) - Y64[ch])
        print(f"ASSERT OK against the first file ({len(f1):,} rows): pool, birth, death, slot and municipality equal in every row; "
              f"x or y changed in {int(ch.sum()):,} rows, all of pool C ({int((ch & al24).sum()):,} living at the end of 2024); every "
              f"other row value for value identical; the re-placed rows moved by a median of {np.median(mv):.0f} m, at most {mv.max():.0f} m")
        wa = gpd.read_parquet(CACHE / "osm_region_water_all_32188.parquet")
        wt = shapely.STRtree(wa.geometry.values)
        hit = wt.query(shapely.points(X64[mc], Y64[mc]), predicate="within")
        assert hit.shape[1] == 0, hit.shape
        print(f"ASSERT OK: no ring row inside any of the {len(wa):,} OpenStreetMap water polygons (tested directly, point in polygon)")
    out.to_parquet(DOTS, index=False)
    (CACHE / f"dots_region{SFX}_SCHEMA.txt").write_text(
        f"dots_region{SFX}.parquet (builder S, December 9, 2026; region/video/place_dots_region.py; seed 20261209)\n"
        "One row = one life of one dot (one registered motor vehicle of the picture; a MODEL of where, not a record).\n"
        "x, y       float32, EPSG:32188 (NAD83 / MTM zone 8, metres)\n"
        "pool       M = municipality of Montréal, R = the fifteen other municipalities of the island, L = Laval\n"
        "           (these three: the rows of two_islands/dots_two_islands_final.parquet, unchanged, in their order),\n"
        "           C = the ring (the 65 municipalities of the Communauté métropolitaine outside the island and Laval)\n"
        "birth, death  float64, in years (1899.888 = November 21, 1899); a dot lives at the end of year Y when\n"
        "           birth <= Y + 1 < death; death = inf for a dot still living at the end of 2025\n"
        "stack_pos  int64, a slot number unique among the living dots of a pool (as in the earlier files)\n"
        "muni_code  the Institut's municipal code of the unit a ring dot stands on; empty for M, R, L\n"
        f"rows {len(out):,}: M {int((pl=='M').sum()):,}, R {int((pl=='R').sum()):,}, L {int(ml.sum()):,}, C {int(mc.sum()):,}\n"
        "Living dots at each year end = region/values/region_values_by_year.csv (island, laval, ring, total).\n")
    print(f"written: {DOTS} ({DOTS.stat().st_size/1e6:.1f} MB), {len(out):,} rows; rows of the two-island pools outside the "
          f"82's census outline: {n_out_old}; run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
