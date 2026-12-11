"""Checker R: an INDEPENDENT RECOUNT of the enhanced region video's fuel classes (2011-2025) and fade-out
retirements (2026-2047), written without opening or importing any code of builders C, F or L.

Run from vehicle-registrations-history/:
    python -B region/enhanced/recount/recount.py

Reads (never modifies): the dots file, the 82 polygons, builder C's events and retirements files (Pegasus), builder
F's class shares, C's island fit (after_*), L's hazards, L's 2025 fleet, L's expected fade-out totals, the region's
values by year, and the SAAQ's published tables (file 03.06.35334). Builder C's check files are read only at the end,
for the comparison. Writes only in this folder.

Every check prints « ASSERT OK: ... » or « FAIL: ... »; a failure does not stop the others. Comparisons with
builder C's own check files print « COMPARE: ... ».
"""
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import geopandas as gpd
import pyarrow.parquet as pq
import shapely

HERE = os.path.dirname(os.path.abspath(__file__))
ENH = os.path.dirname(HERE)                      # region/enhanced
REGION = os.path.dirname(ENH)                    # region
P = "VLR_CACHE"  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
PUB = os.path.join(os.path.dirname(HERE), "..", "saaq-released-tables-03.06.35334/derived/"   # this repository's file (relative to recount/)
                         "published_by_region_use_type_fuel.csv")

CLS = ["other", "hybrid", "bev"]
CIDX = {c: i for i, c in enumerate(CLS)}
GROUPS = ["automobiles and light trucks", "motorcycles and mopeds", "off-road vehicles", "buses, heavy and other"]
GIDX = {g: i for i, g in enumerate(GROUPS)}

LOG = []
N_FAIL = [0]


def now():
    return subprocess.run(["date"], capture_output=True, text=True).stdout.strip()


def log(s=""):
    print(s, flush=True)
    LOG.append(s)


def check(ok, msg_ok, msg_fail=None):
    if ok:
        log("ASSERT OK: " + msg_ok)
    else:
        N_FAIL[0] += 1
        log("FAIL: " + (msg_fail if msg_fail is not None else msg_ok))
    return ok


def fmt(v):
    if isinstance(v, (int, np.integer)):
        return f"{int(v):,}"
    return f"{v:,.3f}"


def largest_remainder(e, n):
    """Round the expected counts e (3 classes, order other, hybrid, bev) to whole numbers adding to n by largest
    remainder; ties in the fractional part go to the class order other, hybrid, bev. Returns (target, r, tie)."""
    fl = np.floor(e).astype(np.int64)
    fr = e - fl
    r = int(n - fl.sum())
    tgt = fl.copy()
    tie = False
    order = np.lexsort((np.arange(3), -fr))      # by fractional part descending, then class order
    if r > 0:
        if r > 3:
            raise ValueError(f"remainder {r} > 3")
        take = order[:r]
        tgt[take] += 1
        if r < 3 and abs(fr[order[r - 1]] - fr[order[r]]) < 1e-12:
            tie = True
    elif r < 0:
        # shares add to more than one: take from the smallest fractional parts
        rev = order[::-1]
        for k in range(-r):
            tgt[rev[k]] -= 1
    return tgt, r, tie


def main():
    t0 = now()
    log(f"Checker R, independent recount. Started: {t0} (read from `date`)")
    log(f"Interpreter: {sys.executable}")
    log("")

    # ------------------------------------------------------------------------------------------------ inputs
    dots = pq.read_table(os.path.join(P, "region/dots_region_r2.parquet")).to_pandas()
    n = len(dots)
    pool = dots["pool"].astype(str).to_numpy()
    birth = dots["birth"].to_numpy(np.float64)
    death = dots["death"].to_numpy(np.float64)
    spos = dots["stack_pos"].to_numpy(np.int64)
    x = dots["x"].to_numpy(np.float64)
    y = dots["y"].to_numpy(np.float64)
    ring_code = dots["muni_code"].to_numpy(object)
    counts = {p: int((pool == p).sum()) for p in "MRLC"}
    check(n == 3102707 and counts == {"M": 1108181, "R": 237921, "L": 343188, "C": 1413417},
          f"dots file: {n:,} rows (M {counts['M']:,}, R {counts['R']:,}, L {counts['L']:,}, C {counts['C']:,})")

    csd = gpd.read_parquet(os.path.join(P, "region/csd_82_32188.parquet"))
    check(len(csd) == 82 and csd["muni_code"].nunique() == 82 and csd.crs is not None and csd.crs.to_epsg() == 32188,
          f"82 polygons, 82 distinct muni_code, CRS EPSG:{csd.crs.to_epsg() if csd.crs else None}")
    csd["code"] = csd["muni_code"].astype(int)
    name_of = dict(zip(csd["code"], csd["muni_name"]))
    part_of = dict(zip(csd["code"], csd["part"]))
    codes = np.array(sorted(csd["code"]))
    cpos = {c: i for i, c in enumerate(codes)}
    island15 = csd[(csd["part"] == "island") & (csd["code"] != 66023)].reset_index(drop=True)
    ring_codes = set(csd.loc[csd["part"] == "ring", "code"])
    check(len(island15) == 15 and len(ring_codes) == 65 and part_of.get(66023) == "island"
          and part_of.get(65005) == "laval",
          f"parts of the polygons: island 16 (66023 + 15 others), laval 65005, ring {len(ring_codes)}")

    # municipality of every row
    muni = np.zeros(n, dtype=np.int64)
    muni[pool == "M"] = 66023
    muni[pool == "L"] = 65005
    mc = pool == "C"
    rc = pd.to_numeric(pd.Series(ring_code[mc]), errors="coerce").to_numpy()
    check(np.isfinite(rc).all() and set(np.unique(rc).astype(int)) <= ring_codes,
          f"every ring row carries a ring code ({len(np.unique(rc))} codes used)",
          f"ring rows without a valid ring code: {int((~np.isfinite(rc)).sum())}")
    muni[mc] = np.nan_to_num(rc).astype(np.int64)
    other_codes = pd.Series(ring_code[~mc]).replace("", np.nan).dropna()
    check(len(other_codes) == 0, "M, R and L rows carry no muni_code",
          f"{len(other_codes)} M/R/L rows carry a muni_code")

    # pool R: my own point-in-polygon against the 15 island polygons other than 66023
    ridx = np.flatnonzero(pool == "R")
    pts = shapely.points(x[ridx], y[ridx])
    polys = island15.geometry.to_numpy()
    tree = shapely.STRtree(polys)
    pi, gi = tree.query(pts, predicate="within")
    nhit = np.bincount(pi, minlength=len(ridx))
    check(nhit.max() <= 1, "no pool R dot falls inside two of the 15 polygons",
          f"{int((nhit > 1).sum())} pool R rows inside two polygons")
    rmun = np.full(len(ridx), -1, dtype=np.int64)
    rmun[pi] = island15["code"].to_numpy()[gi]
    none = np.flatnonzero(nhit == 0)
    dist_none = np.zeros(len(none))
    if len(none):
        dm = np.stack([shapely.distance(pts[none], pg) for pg in polys], axis=1)
        k = dm.argmin(axis=1)
        rmun[none] = island15["code"].to_numpy()[k]
        dist_none = dm[np.arange(len(none)), k]
    in_mtl = shapely.within(pts[none], csd.loc[csd["code"] == 66023].geometry.iloc[0]).sum() if len(none) else 0
    log(f"INFO: pool R rows inside none of the 15 polygons: {len(none):,} (inside Montréal's polygon: {int(in_mtl):,}); "
        f"given to the nearest: median {np.median(dist_none):.1f} m, largest {dist_none.max():.1f} m "
        f"(builder C: 1,118 rows, at most 122 m)")
    check(len(none) == 1118 and abs(dist_none.max() - 122.1) < 0.6,
          f"pool R rows outside the 15 polygons: {len(none):,}, largest distance {dist_none.max():.1f} m, as builder C",
          f"pool R rows outside the 15 polygons: {len(none):,}, largest {dist_none.max():.1f} m, against C's 1,118 / 122 m")
    muni[ridx] = rmun
    mi = pd.Series(muni).map(cpos).to_numpy()
    check(not pd.isna(mi).any(), "every row has one of the 82 municipalities")
    mi = mi.astype(np.int64)
    terr_of_code = {c: ("island" if part_of[c] == "island" else ("laval" if part_of[c] == "laval" else "ring"))
                    for c in codes}

    # region values
    rv = pd.read_csv(os.path.join(REGION, "values/region_values_by_year.csv")).set_index("year")

    # ------------------------------------------------------------------------------------------------ F. nothing living twice
    log("")
    log("== F. Nothing living twice (stack_pos) and living dots by part ==")
    pool_ids = {p: np.flatnonzero(pool == p) for p in "MRLC"}
    bad_years = []
    part_bad = []
    for Y in range(1899, 2026):
        T = Y + 1.0
        live = (birth <= T) & (T < death)
        for p, ix in pool_ids.items():
            s = spos[ix][live[ix]]
            if len(s):
                if s.min() < 0:
                    bad_years.append((Y, p, "negative"))
                    continue
                c = np.bincount(s)
                if c.max() > 1:
                    bad_years.append((Y, p, int((c > 1).sum())))
        isl = int(live[pool_ids["M"]].sum() + live[pool_ids["R"]].sum())
        lav = int(live[pool_ids["L"]].sum())
        rng = int(live[pool_ids["C"]].sum())
        r = rv.loc[Y]
        if (isl, lav, rng) != (int(r["island"]), int(r["laval"]), int(r["ring"])):
            part_bad.append((Y, isl, lav, rng, int(r["island"]), int(r["laval"]), int(r["ring"])))
    check(not bad_years, "at every year end 1899-2025, within each pool, no stack_pos is held by two living rows",
          f"stack_pos held twice: {bad_years[:20]}")
    check(not part_bad, "living dots by part (island = M + R, Laval = L, ring = C) equal region_values_by_year.csv at "
          "every year end 1899-2025", f"living dots by part differ from region values: {part_bad[:10]}")

    # ------------------------------------------------------------------------------------------------ A. events
    log("")
    log("== A. Structure of the events ==")
    ev = pq.read_table(os.path.join(P, "region_enhanced/classes/dot_class_events_v2.parquet")).to_pandas()
    log(f"INFO: events: {len(ev):,} rows (schema claims 302,610)")
    check(len(ev) == 302610, f"events file holds {len(ev):,} rows, as its schema says")
    er = ev["row"].to_numpy(np.int64)
    et = ev["t"].to_numpy(np.float64)
    ec = ev["cls"].astype(str).map(CIDX).to_numpy()
    ep = ev["prev_cls"].astype(str).map(CIDX).to_numpy()
    ey = ev["year_end"].to_numpy(np.int64)
    enb = ev["newborn"].to_numpy(bool)
    check(not (pd.isna(ec).any() or pd.isna(ep).any()), "every cls and prev_cls is other, hybrid or bev")
    ec = ec.astype(np.int64)
    ep = ep.astype(np.int64)
    same = er[1:] == er[:-1]
    check(bool(np.all((er[1:] > er[:-1]) | (same & (et[1:] > et[:-1])))),
          "sorted by (row, t), t strictly increasing within a row",
          f"order broken at {int((~((er[1:] > er[:-1]) | (same & (et[1:] > et[:-1])))).sum())} places "
          f"(equal t within a row: {int((same & (et[1:] == et[:-1])).sum())})")
    check(et.min() >= 2012.0, f"no event before t = 2012.0 (earliest {et.min():.6f})",
          f"{int((et < 2012.0).sum())} events before 2012.0")
    check(er.min() >= 0 and er.max() < n, f"every event row exists (0 to {n - 1:,})")
    erc = np.clip(er, 0, n - 1)
    b_e = birth[erc]
    d_e = death[erc]
    at_death = int((et == d_e).sum())
    check(bool(np.all((b_e <= et) & (et < d_e))), "no event on a dead dot or before birth: birth <= t < death",
          f"{int((et < b_e).sum())} events before birth, {int((et >= d_e).sum())} at or after death")
    log(f"INFO: events with t == death (counted separately): {at_death}")
    # newborn
    nb_true = (ey < b_e) & (b_e <= ey + 1)
    check(bool(np.all(enb == nb_true)), "newborn flag equals « born in (Y, Y+1] » for every event",
          f"newborn flag differs from birth in (Y, Y+1] on {int((enb != nb_true).sum())} events")
    m12 = ey >= 2012
    check(bool(np.all(et[m12 & enb] == b_e[m12 & enb])),
          f"every newborn event of 2012-2025 is at t == birth ({int((m12 & enb).sum()):,} events)",
          f"{int((m12 & enb & (et != b_e)).sum())} newborn events of 2012-2025 not at birth")
    nb11 = (~m12) & enb
    log(f"INFO: newborn events of the onset (year_end 2011, born in (2011, 2012]): {int(nb11.sum()):,}, "
        f"at t == 2012.0: {int((et[nb11] == 2012.0).sum()):,}, at t == birth: {int((et[nb11] == b_e[nb11]).sum()):,}")
    nn = m12 & (~enb)
    log(f"INFO: non-newborn events of 2012-2025 with t == birth: {int((et[nn] == b_e[nn]).sum())}")
    # prev_cls
    prev_expected = np.zeros(len(ev), dtype=np.int64)
    prev_expected[1:][same] = ec[:-1][same]
    check(bool(np.all(ep == prev_expected)), "prev_cls equals the row's previous event's cls (« other » for its first)",
          f"prev_cls wrong on {int((ep != prev_expected).sum())} events")
    check(bool(np.all(ec != ep)), "no event with cls == prev_cls", f"{int((ec == ep).sum())} events with cls == prev_cls")
    # year_end
    ons = ey == 2011
    ok_on = bool(np.all(et[ons] == 2012.0))
    ok_in = bool(np.all((et[~ons] > ey[~ons]) & (et[~ons] <= ey[~ons] + 1)))
    check(ok_on and ok_in and ey.min() >= 2011 and ey.max() <= 2025,
          f"year_end consistent with t: the onset (year_end 2011, {int(ons.sum()):,} events) at t = 2012.0 exactly, "
          f"every other event in (Y, Y+1]; year_end 2011-2025",
          f"year_end inconsistent: onset not at 2012.0: {int((et[ons] != 2012.0).sum())}, "
          f"outside (Y, Y+1]: {int((~((et[~ons] > ey[~ons]) & (et[~ons] <= ey[~ons] + 1))).sum())}")
    dup = pd.Series(1, index=pd.MultiIndex.from_arrays([er, ey])).groupby(level=[0, 1]).size()
    check(int(dup.max()) == 1, "at most one event per row per year end",
          f"{int((dup > 1).sum())} row-years with more than one event")
    intg = (et == np.floor(et)) & (et != 2012.0)
    log(f"INFO: events at the onset t == 2012.0: {int((et == 2012.0).sum()):,}; events with t == an integer year "
        f"other than 2012: {int(intg.sum())} " +
        "; ".join(f"(row {int(r_)}, t {t_:.6f}, year_end {int(y_)}, newborn {bool(b_)})"
                  for r_, t_, y_, b_ in zip(er[intg], et[intg], ey[intg], enb[intg])))

    # class at data time T
    def class_at(T):
        m = et <= T
        r = er[m]
        c = ec[m]
        out = np.zeros(n, dtype=np.int8)
        if len(r):
            last = np.r_[r[1:] != r[:-1], True]
            out[r[last]] = c[last]
        return out

    # ------------------------------------------------------------------------------------------------ targets
    log("")
    log("== B. Classes by municipality and year end 2011-2025, against my own targets ==")
    F = pd.read_csv(os.path.join(ENH, "fuel/fuel_class_by_municipality_2011_2025.csv"))
    F["code"] = F["muni_code"].astype(int)
    check(set(F["code"]) == set(codes) and F["year"].min() == 2011 and F["year"].max() == 2025 and len(F) == 3690,
          f"builder F's table: {len(F):,} rows, the same 82 codes, 2011-2025")
    Fs = F.pivot(index=["year", "code"], columns="cls", values="share")[CLS]
    Fv = F.pivot(index=["year", "code"], columns="cls", values="vehicles")[CLS]
    check(len(Fs) == 82 * 15, f"F's table pivots to {len(Fs):,} municipality-years (82 x 15)")
    blank = Fs.isna().any(axis=1)
    blank_list = sorted(set((int(c), int(yy)) for yy, c in Fs.index[blank]))
    blank_munis = sorted(set(c for c, _ in blank_list))
    log(f"INFO: blank shares in F: {len(blank_list)} municipality-years: " +
        "; ".join(f"{name_of[c]} {min(yy for cc, yy in blank_list if cc == c)}-"
                  f"{max(yy for cc, yy in blank_list if cc == c)}" for c in blank_munis))
    log("INFO: my reading of « its pool's pooled shares »: the sum of builder F's vehicles by class over the other "
        "municipalities of the SAME pool that year with a share (pool R = the 14 other island municipalities apart "
        "from 66023 and the blank one; the ring = the 64 other ring municipalities), divided by their total.")

    def pooled_share(Y, c):
        if part_of[c] == "island":
            members = [k for k in codes if part_of[k] == "island" and k != 66023 and k != c]
        else:
            members = [k for k in codes if part_of[k] == part_of[c] and k != c]
        v = Fv.loc[[(Y, k) for k in members]]
        v = v[~Fs.loc[[(Y, k) for k in members]].isna().any(axis=1).to_numpy()]
        s = v.sum(axis=0).to_numpy(np.float64)
        return s / s.sum()

    def pooled_share_island_all(Y, c):     # alternative reading: the island's 15 others incl. Montréal
        members = [k for k in codes if part_of[k] == "island" and k != c]
        v = Fv.loc[[(Y, k) for k in members]]
        s = v.sum(axis=0).to_numpy(np.float64)
        return s / s.sum()

    fit = pd.read_csv(os.path.join(ENH, "colour/island_fit_2023_2025_v2.csv"))
    fit["code"] = fit["muni_code"].astype(int)
    fit = fit.set_index(["year", "code"])
    pubd = pd.read_csv(PUB)
    pub = {}
    for Y in (2023, 2024, 2025):
        for reg, terr in (("Montréal (06)", "island"), ("Laval (13)", "laval")):
            rr = pubd[(pubd["year"] == Y) & (pubd["region"] == reg) & (pubd["use"] == "(region total)")]
            assert len(rr) == 1, (Y, reg, len(rr))
            rr = rr.iloc[0]
            bev = int(rr["electrique"])
            hyb = int(rr["hybride"]) + int(rr["hybride_branchable"])
            tot = int(rr["total"])
            pub[(Y, terr)] = np.array([tot - bev - hyb, hyb, bev], dtype=np.int64)
            fuel_cols = ["essence", "diesel", "hybride", "hybride_branchable", "electrique", "hydrogene", "methanol",
                         "gaz_naturel", "propane", "ethanol", "autres", "non_propulse", "non_precise"]
            check(int(rr[fuel_cols].sum()) == tot, f"published {reg} {Y}: the fuel columns add to the total {tot:,}")
    for Y in (2023, 2024, 2025):
        for terr, col in (("island", "island"), ("laval", "laval")):
            check(int(pub[(Y, terr)].sum()) == int(rv.loc[Y, col]),
                  f"published total {terr} {Y} = {int(pub[(Y, terr)].sum()):,} equals the dots' living total "
                  f"(so no scaling of the published margins is needed)",
                  f"published total {terr} {Y} = {int(pub[(Y, terr)].sum()):,}, dots {int(rv.loc[Y, col]):,}: "
                  f"published margins scaled to the dots")

    rows_b = []
    live_cls_by_year = {}
    actual = {}
    n_tie = 0
    tie_list = []
    alt_vehicle_diff = []
    alt_norm_diff = []
    alt_pool_diff = []
    myfit_diff = []
    fit_info = []
    island_codes = [c for c in codes if part_of[c] == "island"]
    for Y in range(2011, 2026):
        T = Y + 1.0
        live = (birth <= T) & (T < death)
        cl = class_at(T)
        live_cls_by_year[Y] = (live, cl)
        cnt = np.bincount(mi[live] * 3 + cl[live], minlength=len(codes) * 3).reshape(len(codes), 3)
        actual[Y] = cnt
        nliv = cnt.sum(axis=1)
        # expected counts
        exp = np.zeros((len(codes), 3))
        exp_alt = np.zeros((len(codes), 3))
        exp_norm = np.zeros((len(codes), 3))
        src = {}
        for i, c in enumerate(codes):
            if (Y, c) in Fs.index and not Fs.loc[(Y, c)].isna().any():
                sh = Fs.loc[(Y, c)].to_numpy(np.float64)
                v = Fv.loc[(Y, c)].to_numpy(np.float64)
                exp_alt[i] = v / v.sum() * nliv[i]
                exp_norm[i] = sh / sh.sum() * nliv[i]
                src[c] = "F share"
            else:
                sh = pooled_share(Y, c)
                exp_alt[i] = sh * nliv[i]
                exp_norm[i] = sh * nliv[i]
                src[c] = "pooled (blank in F)"
                if part_of[c] == "island" and Y <= 2022:
                    a2 =largest_remainder(pooled_share_island_all(Y, c) * nliv[i], nliv[i])[0]
                    a1 = largest_remainder(sh * nliv[i], nliv[i])[0]
                    if not np.array_equal(a1, a2):
                        alt_pool_diff.append((Y, c, a1.tolist(), a2.tolist()))
            exp[i] = sh * nliv[i]
        if Y >= 2023:
            # my own two-margin proportional fitting of the island, to compare with C's after_*
            ii = [cpos[c] for c in island_codes]
            before = exp[ii].copy()
            colm = pub[(Y, "island")].astype(np.float64)
            colm = colm * nliv[ii].sum() / colm.sum()
            m = before.copy()
            for it in range(1000):
                m *= (colm / m.sum(axis=0))[None, :]
                m *= (nliv[ii] / m.sum(axis=1))[:, None]
                if np.abs(m.sum(axis=0) - colm).max() < 1e-9:
                    break
            cb = fit.loc[[(Y, c) for c in island_codes], ["before_other", "before_hybrid", "before_bev"]].to_numpy()
            ca = fit.loc[[(Y, c) for c in island_codes], ["after_other", "after_hybrid", "after_bev"]].to_numpy()
            cd = fit.loc[[(Y, c) for c in island_codes], "dots"].to_numpy()
            fit_info.append((Y, it + 1, np.abs(before - cb).max(), np.abs(m - ca).max(),
                             np.abs(ca.sum(axis=1) - cd).max(), np.abs(ca.sum(axis=0) - colm).max(),
                             bool(np.array_equal(cd, nliv[ii]))))
            for k, c in enumerate(island_codes):
                t_c = largest_remainder(ca[k], nliv[cpos[c]])[0]
                t_m = largest_remainder(m[k], nliv[cpos[c]])[0]
                if not np.array_equal(t_c, t_m):
                    myfit_diff.append((Y, c, t_c.tolist(), t_m.tolist()))
                exp[cpos[c]] = ca[k]
                src[c] = "C's island fit (after_*)"
        for i, c in enumerate(codes):
            tgt, r, tie = largest_remainder(exp[i], nliv[i])
            if tie:
                n_tie += 1
                tie_list.append((Y, c))
            tn = tgt
            if src[c] == "F share":
                ta = largest_remainder(exp_alt[i], nliv[i])[0]
                if not np.array_equal(ta, tgt):
                    alt_vehicle_diff.append((Y, c, tgt.tolist(), ta.tolist()))
                tn = largest_remainder(exp_norm[i], nliv[i])[0]
                if not np.array_equal(tn, tgt):
                    alt_norm_diff.append((Y, c, tgt.tolist(), tn.tolist(), exp[i].tolist(), exp_norm[i].tolist(),
                                          exp_alt[i].tolist(), cnt[i].tolist()))
            d = cnt[i] - tgt
            rows_b.append(dict(year=Y, territory=terr_of_code[c], muni_code=c, muni_name=name_of[c],
                               living=int(nliv[i]), dots_other=int(cnt[i, 0]), dots_hybrid=int(cnt[i, 1]),
                               dots_bev=int(cnt[i, 2]), expected_other=exp[i, 0], expected_hybrid=exp[i, 1],
                               expected_bev=exp[i, 2], target_other=int(tgt[0]), target_hybrid=int(tgt[1]),
                               target_bev=int(tgt[2]), diff_other=int(d[0]), diff_hybrid=int(d[1]),
                               diff_bev=int(d[2]), remainder_given=r, tie_at_cut=tie, share_source=src[c],
                               target_other_normalized_shares=int(tn[0]), target_hybrid_normalized_shares=int(tn[1]),
                               target_bev_normalized_shares=int(tn[2])))
    B = pd.DataFrame(rows_b)
    for (Y, its, db, dfit, drow, dcol, dots_eq) in fit_info:
        log(f"INFO: island fit {Y}: my fit converged in {its} iterations; my « before » against C's before_*: "
            f"largest |diff| {db:.4f}; my fitted against C's after_*: largest |diff| {dfit:.4f}; C's after_* rows "
            f"against dots: {drow:.4f}; columns against published: {dcol:.4f}; C's dots column equals my living "
            f"counts: {dots_eq}")
    check(all(fi[6] for fi in fit_info), "island fit file: its dots column equals my living dots by municipality, "
          "2023-2025")
    check(all(fi[4] < 0.01 and fi[5] < 0.02 for fi in fit_info),
          "C's after_* meet both margins (municipality dots; published region 06 classes) to their 3-decimal rounding",
          "C's after_* do not meet the margins: " + str([(fi[0], fi[4], fi[5]) for fi in fit_info]))
    check(not myfit_diff, "targets from my own converged fit equal the targets from C's after_* in every island "
          "municipality, 2023-2025", f"targets differ between my fit and C's after_*: {myfit_diff}")
    log(f"INFO: largest-remainder ties at the cut (where the tie order other, hybrid, bev decides): {n_tie} "
        f"{tie_list[:10]}")
    log(f"INFO: municipality-years where F's vehicles / their sum (instead of F's share column) would give another "
        f"target: {len(alt_vehicle_diff)} " + "; ".join(f"{Y} {name_of[c]} {a}->{b}" for Y, c, a, b in alt_vehicle_diff[:12]))
    log(f"INFO: L'Île-Dorval years where the other reading of « pooled » (the island's 15 others incl. Montréal) "
        f"would give another target: {len(alt_pool_diff)} " +
        "; ".join(f"{Y} {a}->{b}" for Y, c, a, b in alt_pool_diff))
    nd = B[(B.diff_other != 0) | (B.diff_hybrid != 0) | (B.diff_bev != 0)]
    check(len(nd) == 0,
          f"living dots by class equal my targets in every one of the 82 municipalities at every year end 2011-2025 "
          f"({len(B):,} municipality-years; totals 2025: other {int(B[B.year == 2025].dots_other.sum()):,}, hybrid "
          f"{int(B[B.year == 2025].dots_hybrid.sum()):,}, bev {int(B[B.year == 2025].dots_bev.sum()):,})",
          f"{len(nd)} municipality-years differ from my targets: " +
          "; ".join(f"{r.year} {r.muni_name} ({r.diff_other:+d}, {r.diff_hybrid:+d}, {r.diff_bev:+d})"
                    for r in nd.itertuples()))
    log(f"INFO: municipality-years where F's shares NORMALIZED to add to 1 (instead of F's share column as printed) "
        f"would give another target: {len(alt_norm_diff)}")
    for (Y, c, a, b, e1, e2, e3, ac) in alt_norm_diff:
        fr = lambda e: ", ".join(f"{k} {v:.8f}" for k, v in zip(CLS, e))
        log(f"INFO:   {Y} {name_of[c]} ({c}): F's share column x dots gives {a} ({fr(e1)}); normalized shares give "
            f"{b} ({fr(e2)}); F's vehicles / their sum give ({fr(e3)}); the dots hold {ac}")
    nd_n = B[(B.dots_other != B.target_other_normalized_shares) | (B.dots_hybrid != B.target_hybrid_normalized_shares)
             | (B.dots_bev != B.target_bev_normalized_shares)]
    log(f"INFO: under the normalized-share reading the dots differ from the targets in {len(nd_n)} municipality-years")
    B.to_csv(os.path.join(HERE, "classes_by_muni_year_recount.csv"), index=False)

    # ------------------------------------------------------------------------------------------------ B2. fewest changes
    log("")
    log("== B2. A dot keeps its class unless the targets require a change; changes among ALL living dots of the "
        "class in surplus ==")
    tg_tbl = B.set_index(["year", "muni_code"])
    ev_mi = mi[erc]
    bad_min = []
    bad_dir = []
    bad_live = 0
    nb_obs = 0
    nb_exp = 0.0
    nb_var = 0.0
    n_changes_total = 0
    for Y in range(2011, 2026):
        T0, T1 = float(Y), Y + 1.0
        live1 = (birth <= T1) & (T1 < death)
        pre = class_at(T0)
        nbm = live1 & (birth > T0)
        pre_cnt = np.bincount(mi[live1] * 3 + pre[live1], minlength=len(codes) * 3).reshape(len(codes), 3)
        nb_other = np.bincount(mi[nbm & (pre == 0)], minlength=len(codes))
        em = ey == Y
        bad_live += int((~((birth[erc[em]] <= T1) & (T1 < death[erc[em]]))).sum())
        n_changes_total += int(em.sum())
        ch_all = np.bincount(ev_mi[em], minlength=len(codes))
        ch_in = np.bincount(ev_mi[em] * 3 + ec[em], minlength=len(codes) * 3).reshape(len(codes), 3)
        ch_out = np.bincount(ev_mi[em] * 3 + ep[em], minlength=len(codes) * 3).reshape(len(codes), 3)
        nb_out = np.bincount(ev_mi[em & enb & (ep == 0)], minlength=len(codes))
        for i, c in enumerate(codes):
            tg = tg_tbl.loc[(Y, c), ["target_other", "target_hybrid", "target_bev"]].to_numpy(np.int64)
            act = tg_tbl.loc[(Y, c), ["dots_other", "dots_hybrid", "dots_bev"]].to_numpy(np.int64)
            need_vs_act = act - pre_cnt[i]          # the dots' own class counts against the pre-change counts
            needed = int(np.clip(need_vs_act, 0, None).sum())
            if int(ch_all[i]) != needed:
                bad_min.append((Y, c, int(ch_all[i]), needed))
            surplus = np.clip(-need_vs_act, 0, None)
            deficit = np.clip(need_vs_act, 0, None)
            if not (np.array_equal(ch_out[i], surplus) and np.array_equal(ch_in[i], deficit)):
                bad_dir.append((Y, c, ch_out[i].tolist(), surplus.tolist(), ch_in[i].tolist(), deficit.tolist()))
            k = int(ch_out[i, 0])
            N0 = int(pre_cnt[i, 0])
            if k > 0 and N0 > 0:
                p_ = nb_other[i] / N0
                nb_exp += k * p_
                nb_var += k * p_ * (1 - p_) * ((N0 - k) / (N0 - 1) if N0 > 1 else 0)
                nb_obs += int(nb_out[i])
    check(bad_live == 0, "every event of year end Y is on a row living at the end of Y (birth <= Y+1 < death)",
          f"{bad_live} events on rows not living at the end of their year")
    check(not bad_min, f"in every municipality-year 2011-2025 the number of changes equals the fewest the year-end "
          f"class counts require (sum of the classes' growth from the class counts just before the year's changes, "
          f"newborns counted « other »; {n_changes_total:,} changes)",
          f"{len(bad_min)} municipality-years with more changes than needed: {bad_min[:10]}")
    check(not bad_dir, "in every municipality-year, changes leave only classes in surplus (exactly their surplus) and "
          "enter only classes in deficit (exactly their deficit)",
          f"{len(bad_dir)} municipality-years where changes leave or enter the wrong classes: {bad_dir[:5]}")
    z_nb = (nb_obs - nb_exp) / math.sqrt(nb_var) if nb_var > 0 else 0.0
    check(abs(z_nb) <= 3.5, f"newborns are drawn at the same chance as the other « other » dots: changes out of "
          f"« other » taken by dots born that year {nb_obs:,} against {nb_exp:,.1f} expected under a draw among all "
          f"« other » dots (sd {math.sqrt(nb_var):.1f}, z {z_nb:+.2f})",
          f"newborns among the changes out of « other »: {nb_obs:,} against {nb_exp:,.1f} expected (z {z_nb:+.2f})")
    # timing inside the year (not in the brief; information)
    mt = (~enb) & (ey >= 2012)
    u = (ey[mt] + 1) - et[mt]
    dec = np.bincount(np.minimum((u * 10).astype(int), 9), minlength=10)
    chi = float(((dec - dec.mean()) ** 2 / dec.mean()).sum())
    log(f"INFO: non-newborn changes of 2012-2025 ({int(mt.sum()):,}): Y + 1 - t by tenths of the year {dec.tolist()}, "
        f"chi-square {chi:.1f} on 9 df (uniform expected)")

    # ------------------------------------------------------------------------------------------------ C. territory totals
    log("")
    log("== C. Territory totals by year end and class ==")
    terr_of_mi = np.array([terr_of_code[c] for c in codes])
    row_terr = terr_of_mi[mi]
    ev_terr = row_terr[erc]
    rows_c = []
    for Y in range(2011, 2026):
        sub = B[B.year == Y]
        evY = ey == Y
        for terr in ("island", "laval", "ring", "the 82"):
            s = sub if terr == "the 82" else sub[sub.territory == terr]
            em = evY if terr == "the 82" else (evY & (ev_terr == terr))
            for k, c in enumerate(CLS):
                dots_c = int(s[f"dots_{c}"].sum())
                exp_c = float(s[f"expected_{c}"].sum())
                pubv = pub.get((Y, terr))
                rows_c.append(dict(year=Y, territory=terr, cls=c, dots=dots_c, target_sum=int(s[f"target_{c}"].sum()),
                                   expected_sum=exp_c, dots_minus_expected=dots_c - exp_c,
                                   published=(int(pubv[k]) if pubv is not None else None),
                                   dots_minus_published=(dots_c - int(pubv[k]) if pubv is not None else None),
                                   changes_into_cls=int((em & (ec == k)).sum()),
                                   changes_out_of_cls=int((em & (ep == k)).sum()),
                                   n_municipalities=len(s)))
    Ct = pd.DataFrame(rows_c)
    Ct.to_csv(os.path.join(HERE, "territory_class_totals_recount.csv"), index=False)
    for Y in (2023, 2024, 2025):
        for terr in ("island", "laval"):
            s = Ct[(Ct.year == Y) & (Ct.territory == terr)].set_index("cls")
            diffs = {c: int(s.loc[c, "dots_minus_published"]) for c in CLS}
            tot_eq = int(s.dots.sum()) == int(s.published.sum())
            log(f"INFO: {terr} {Y}: dots other {int(s.loc['other','dots']):,} hybrid {int(s.loc['hybrid','dots']):,} "
                f"bev {int(s.loc['bev','dots']):,}; published other {int(s.loc['other','published']):,} hybrid "
                f"{int(s.loc['hybrid','published']):,} bev {int(s.loc['bev','published']):,}; differences "
                f"{diffs['other']:+d} / {diffs['hybrid']:+d} / {diffs['bev']:+d}; totals equal: {tot_eq}")
            nm = int(s["n_municipalities"].iloc[0])
            check(tot_eq and all(abs(v) <= nm for v in diffs.values()),
                  f"{terr} {Y}: the dots' total equals the published total ({int(s.dots.sum()):,}) and each class is "
                  f"within the rounding of its {nm} municipalities of the published count "
                  f"(other {diffs['other']:+d}, hybrid {diffs['hybrid']:+d}, bev {diffs['bev']:+d})",
                  f"{terr} {Y}: dots against published other {diffs['other']:+d}, hybrid {diffs['hybrid']:+d}, "
                  f"bev {diffs['bev']:+d} (total equal: {tot_eq})")
    worst = []
    for Y in range(2011, 2026):
        for terr in ("island", "laval", "ring", "the 82"):
            s = Ct[(Ct.year == Y) & (Ct.territory == terr)]
            worst.append((float(s.dots_minus_expected.abs().max()), Y, terr, int(s.n_municipalities.iloc[0])))
    bad = [w for w in worst if w[0] >= w[3]]
    worst.sort(reverse=True)
    check(not bad, "every territory-year-class total is within the rounding of its municipalities of the summed "
          f"expected counts (F's shares x dots, the island's fit in 2023-2025); largest |dots - expected| "
          f"{worst[0][0]:.3f} ({worst[0][2]} {worst[0][1]})", f"territory totals beyond rounding: {bad}")
    for Y in (2011, 2016, 2020, 2025):
        s = Ct[(Ct.year == Y) & (Ct.territory == "the 82")].set_index("cls")
        log(f"INFO: the 82, end of {Y}: other {int(s.loc['other','dots']):,} (expected {s.loc['other','expected_sum']:,.3f}), "
            f"hybrid {int(s.loc['hybrid','dots']):,} ({s.loc['hybrid','expected_sum']:,.3f}), bev "
            f"{int(s.loc['bev','dots']):,} ({s.loc['bev','expected_sum']:,.3f})")
    rev = ep != 0
    rev_tbl = pd.crosstab(ey[rev], ev_terr[rev])
    log(f"INFO: reversals (changes away from hybrid or bev): {int(rev.sum())} in all (builder C: 510); of which to "
        f"« other » {int((rev & (ec == 0)).sum())}, hybrid->bev {int(((ep == 1) & (ec == 2)).sum())}, "
        f"bev->hybrid {int(((ep == 2) & (ec == 1)).sum())}")
    for Y in rev_tbl.index:
        log("INFO:   reversals " + str(Y) + ": " + ", ".join(f"{k} {int(v)}" for k, v in rev_tbl.loc[Y].items() if v))
    check(int(rev.sum()) == 510, f"reversals {int(rev.sum())}, as builder C reports (510)",
          f"reversals {int(rev.sum())}, builder C reports 510")

    # ------------------------------------------------------------------------------------------------ D. K
    log("")
    log("== D. The pulse ratio K (changes to hybrid or bev with t > 2012.0, 15 frames a year) ==")
    mk = (ec != 0) & (et > 2012.0)
    order = np.lexsort((er[mk], et[mk]))
    tk = et[mk][order]
    NK = len(tk)
    log(f"INFO: changes to hybrid or bev with t > 2012.0: {NK:,} (to hybrid {int((mk & (ec == 1)).sum()):,}, to bev "
        f"{int((mk & (ec == 2)).sum()):,}; of which from another coloured class {int((mk & (ep != 0)).sum())})")
    fr_floor = np.floor((tk - 2012.0) * 15).astype(np.int64)
    fr_ceil = np.ceil((tk - 2012.0) * 15).astype(np.int64) - 1
    log(f"INFO: frame rule floor((t-2012)x15): {int((fr_floor >= 210).sum())} changes fall at frame >= 210 "
        f"(t == 2026.0 exactly: {int((tk == 2026.0).sum())}); changes exactly on a frame boundary: "
        f"{int(((tk - 2012.0) * 15 == np.floor((tk - 2012.0) * 15)).sum())}")

    def pulse_frames(frames, K, nfr):
        f = frames[K - 1::K]
        inside = (f >= 0) & (f < nfr)
        return np.bincount(f[inside], minlength=nfr), int((~inside).sum())

    def smallest_k(frames, nfr, cap=40, kmax=5000):
        for K in range(1, kmax):
            c, _ = pulse_frames(frames, K, nfr)
            if c.max() <= cap:
                return K
        return None

    for label, frs in (("floor((t-2012.0)x15) [the brief's rule]", fr_floor),
                       ("ceil((t-2012.0)x15)-1 [frames as the (Y, Y+1] intervals]", fr_ceil)):
        c121, out121 = pulse_frames(frs, 121, 210)
        c120, _ = pulse_frames(frs, 120, 210)
        ks = smallest_k(frs, 210)
        bf = int(c121.argmax())
        log(f"INFO: K, frame rule {label}: K = 121 gives {int(c121.sum()):,} pulses in frames 0-209 "
            f"({out121} outside), busiest frame {bf} (year {2012 + bf // 15}, frame {bf % 15} of the year) with "
            f"{int(c121.max())}; K = 120 gives a busiest frame of {int(c120.max())}; smallest K with every frame <= 40: {ks}")
        allc = np.bincount(frs[(frs >= 0) & (frs < 210)], minlength=210)
        top = np.flatnonzero(c121 == c121.max())
        log(f"INFO:   frames (0-based) holding {int(c121.max())} pulses at K = 121: " +
            ", ".join(f"{int(f)} (year {2012 + f // 15}, frame {f % 15}; {int(allc[f]):,} changes)" for f in top))
    ks_floor = smallest_k(fr_floor, 210)
    if ks_floor == 121:
        log("ASSERT OK: K = 121 is the smallest K keeping every frame at 40 pulses or fewer (brief's frame rule)")
    else:
        log(f"INFO (reported, not a failure): the brief's frame rule gives a smallest K of {ks_floor}, against the "
            f"builder's 121")
    # pulses by year, with year = Y for t in (Y, Y+1]
    py = pd.Series(np.ceil(tk[120::121]).astype(int) - 1).value_counts().sort_index()
    log("INFO: pulses (K = 121) by year Y (t in (Y, Y+1]): " + ", ".join(f"{k} {v}" for k, v in py.items()))

    # ------------------------------------------------------------------------------------------------ E. retirements
    log("")
    log("== E. Retirements ==")
    ret = pq.read_table(os.path.join(P, "region_enhanced/classes/dot_retirements.parquet")).to_pandas()
    rr_ = ret["row"].to_numpy(np.int64)
    live25, cl25 = live_cls_by_year[2025]
    live_rows = np.flatnonzero(live25)
    check(len(ret) == 2577078 and len(rr_) == len(np.unique(rr_)) and np.array_equal(np.sort(rr_), live_rows),
          f"retirement rows are exactly the {len(live_rows):,} rows living at the end of 2025 (birth <= 2026.0 < "
          f"death), each once" + (", sorted by row" if np.all(np.diff(rr_) > 0) else ""),
          f"retirement rows: {len(ret):,}, unique {len(np.unique(rr_)):,}, living at end 2025 {len(live_rows):,}, "
          f"missing {len(np.setdiff1d(live_rows, rr_)):,}, extra {len(np.setdiff1d(rr_, live_rows)):,}")
    check(bool(np.all(np.isinf(death[rr_]))), "every retirement row has death = inf in the dots file",
          f"{int((~np.isinf(death[rr_])).sum())} retirement rows with a finite death")
    rcls = ret["cls"].astype(str).map(CIDX).to_numpy()
    check(bool(np.all(rcls == cl25[rr_])), "cls equals my class of the row at t = 2026.0",
          f"cls differs from my class at 2026.0 on {int((rcls != cl25[rr_]).sum())} rows")
    rmc = pd.to_numeric(ret["muni_code"], errors="coerce").to_numpy()
    check(bool(np.all(rmc == muni[rr_])), "muni_code equals my municipality of the row",
          f"muni_code differs from mine on {int((rmc != muni[rr_]).sum())} rows: " +
          str(pd.crosstab(rmc[rmc != muni[rr_]], muni[rr_][rmc != muni[rr_]]).stack().loc[lambda s: s > 0].head(10).to_dict()))
    tl = ret["t_leave"].to_numpy(np.float64)
    check(not np.isnan(tl).any() and bool(np.all(tl > 2026.0)),
          f"t_leave > 2026.0 or inf on every row (earliest {np.nanmin(tl):.6f}; inf {int(np.isinf(tl).sum()):,})",
          f"t_leave NaN on {int(np.isnan(tl).sum())}, <= 2026.0 on {int((tl <= 2026.0).sum())}")
    rg = ret["group"].astype(str).map(GIDX).to_numpy()
    check(not pd.isna(rg).any(), "every group is one of the four groups")
    rg = rg.astype(np.int64)
    age = ret["age"].to_numpy(np.int64)
    log(f"INFO: ages {age.min()} to {age.max()}; age -1 (model year 2026): {int((age == -1).sum()):,}")
    never = np.isinf(tl)
    check(bool(np.all(rg[never] == 0)), f"« never leave » rows ({int(never.sum()):,}) are all automobiles and light trucks",
          f"never-leave rows outside the automobiles: {int((rg[never] != 0).sum())}")
    nv_cls = np.bincount(rcls[never].astype(np.int64), minlength=3)
    log(f"INFO: never leave: {int(never.sum()):,} (builder C: 112,294): other {nv_cls[0]:,} "
        f"({100 * nv_cls[0] / max(1, never.sum()):.1f} %), hybrid {nv_cls[1]:,}, bev {nv_cls[2]:,}")

    # age x group drawn per municipality x class against L's fleet
    fl = pd.read_csv(os.path.join(P, "region_enhanced/lifespan/fleet_2025_by_municipality.csv"))
    fl["age"] = 2025 - fl["model_year"]
    fl_c = fl.groupby(["muni_code", "cls", "group", "age"])["vehicles"].sum()
    dr = pd.DataFrame({"muni_code": muni[rr_], "cls": np.array(CLS)[rcls.astype(np.int64)],
                       "group": np.array(GROUPS)[rg], "age": age})
    dr_c = dr.groupby(["muni_code", "cls", "group", "age"]).size()
    cmp = pd.concat([dr_c.rename("dots"), fl_c.rename("fleet")], axis=1).fillna(0).astype(np.int64)
    cmp["diff"] = cmp["dots"] - cmp["fleet"]
    cells = pd.read_csv(os.path.join(ENH, "colour/retirement_drawn_cells.csv"))
    cellset = set(zip(cells["muni_code"].astype(int), cells["cls"]))
    idx_cell = list(zip(cmp.index.get_level_values(0), cmp.index.get_level_values(1)))
    in_cells = np.array([ic in cellset for ic in idx_cell])
    other_diff = cmp[(~in_cells) & (cmp["diff"] != 0)]
    check(len(other_diff) == 0,
          f"age x group of the dots equals L's fleet in every municipality x class cell outside the "
          f"{len(cellset)} cells of retirement_drawn_cells.csv ({int((~in_cells).sum()):,} municipality-class-group-age "
          f"cells compared)",
          f"{len(other_diff)} cells outside the drawn list differ: {other_diff.head(20).to_dict('index')}")
    totals_cell = cmp.groupby(level=[0, 1])[["dots", "fleet"]].sum()
    bad_cells = []
    wr = ret["drawn_with_replacement"].to_numpy(bool)
    wr_cell = pd.Series(wr).groupby([muni[rr_], np.array(CLS)[rcls.astype(np.int64)]]).sum()
    for r_ in cells.itertuples():
        key = (int(r_.muni_code), r_.cls)
        sub = cmp.loc[key[0]].loc[key[1]] if key in totals_cell.index else None
        td = int(totals_cell.loc[key, "dots"]) if key in totals_cell.index else 0
        tf = int(totals_cell.loc[key, "fleet"]) if key in totals_cell.index else 0
        wrc = int(wr_cell.get(key, 0))
        ok = (td == int(r_.dots) and tf == int(r_.fleet_L) and wrc == int(r_.drawn_with_replacement))
        if sub is not None:
            if td > tf:
                ok = ok and bool((sub["diff"] >= 0).all()) and int(sub["diff"].sum()) == wrc
            else:
                ok = ok and bool((sub["diff"] <= 0).all()) and wrc == 0
        if not ok:
            bad_cells.append((key, td, tf, wrc, int(r_.dots), int(r_.fleet_L), int(r_.drawn_with_replacement)))
    check(not bad_cells,
          f"in the {len(cells)} listed cells: dots and L's counts as listed; where dots exceed L's vehicles every "
          f"age-group count is >= L's and the excess equals the dots drawn with replacement "
          f"({int(wr.sum())} in all); where fewer, every count is <= L's and none is drawn with replacement",
          f"listed cells inconsistent: {bad_cells}")
    log(f"INFO: drawn with replacement: {int(wr.sum())} dots (builder C: 52)")

    # own survival
    hz = pd.read_csv(os.path.join(ENH, "lifespan/hazards_by_group_age_2011-2024.csv"))
    H = np.full((4, 42), np.nan)
    for r_ in hz.itertuples():
        H[GIDX[r_.group], int(r_.age) + 1] = float(r_.hazard)
    check(not np.isnan(H).any() and set(hz.loc[hz.age == 40, "age_label"]) == {"40+"},
          "hazards: 4 groups x ages -1 to 39 and « 40+ » (stored as age 40); my reading: a dot of age a at the end of "
          "2025 meets h(group, min(a + j, 40)) in year 2026 + j (age at the start of the year; -1 = model year 2026)")
    log("INFO: hazards at 40+: " + ", ".join(f"{g} {H[GIDX[g], 41]:.6f}" for g in GROUPS) +
        "; at age -1 and 0: " + ", ".join(f"{g} {H[GIDX[g], 0]:.4f}/{H[GIDX[g], 1]:.4f}" for g in GROUPS))
    KMAX = 120
    S = np.ones((4, 42, KMAX + 1))       # S[g, a+1, k]: survival from the end of 2025 to the end of 2025 + k
    for gq in range(4):
        for a in range(-1, 41):
            s = 1.0
            for k in range(1, KMAX + 1):
                j = k - 1
                s *= 1.0 - H[gq, min(a + j, 40) + 1]
                S[gq, a + 1, k] = s
    agec = np.minimum(age, 40) + 1
    ga = np.bincount(rg * 42 + agec, minlength=4 * 42).reshape(4, 42)      # dots by group x age (ages >40 -> 40)
    # dots aged over 40 need their own start: S depends on min(a + j, 40) only, so a > 40 behaves as 40
    fl["g"] = fl["group"].map(GIDX)
    fl["a1"] = np.minimum(fl["age"], 40) + 1
    gaL = np.zeros((4, 42))
    np.add.at(gaL, (fl["g"].to_numpy(), fl["a1"].to_numpy()), fl["vehicles"].to_numpy(np.float64))
    Ltot = pd.read_csv(os.path.join(P, "region_enhanced/lifespan/fadeout_totals_by_year.csv")).set_index("year")
    Ccheck = pd.read_csv(os.path.join(ENH, "colour/retirements_by_year_check.csv")).set_index("year")
    leave_year = np.where(np.isinf(tl), 10 ** 6, np.ceil(tl).astype(np.float64) - 1).astype(np.int64)
    rows_e = []
    zfail = []
    for Y in range(2025, 2061):
        k = Y - 2025
        Sk = S[:, :, k]
        e = float((ga * Sk).sum())
        v = float((ga * Sk * (1 - Sk)).sum())
        sd = math.sqrt(v)
        rem = int((tl > Y + 1).sum())
        z = (rem - e) / sd if sd > 0 else 0.0
        eL = float((gaL * Sk).sum())
        rem_cls = np.bincount(rcls[tl > Y + 1].astype(np.int64), minlength=3)
        row = dict(year=Y, remaining_dots=rem, leaving_in_year=int((leave_year == Y).sum()) if Y >= 2026 else 0,
                   expected_own=e, sampling_sd=sd, z=z,
                   L_expected_pooled=float(Ltot.loc[Y, "pooled"]) if Y in Ltot.index else None,
                   own_expected_from_L_fleet=eL,
                   remaining_other=int(rem_cls[0]), remaining_hybrid=int(rem_cls[1]), remaining_bev=int(rem_cls[2]),
                   C_dots_remaining=int(Ccheck.loc[Y, "dots_remaining"]) if Y in Ccheck.index else None,
                   C_expected_from_these_dots=float(Ccheck.loc[Y, "expected_from_these_dots"]) if Y in Ccheck.index else None)
        row["dots_minus_L_pooled"] = rem - row["L_expected_pooled"] if row["L_expected_pooled"] is not None else None
        row["own_from_L_fleet_minus_L_pooled"] = eL - row["L_expected_pooled"] if row["L_expected_pooled"] is not None else None
        rows_e.append(row)
        if 2026 <= Y <= 2047 and abs(z) > 3.5:
            zfail.append((Y, rem, e, z))
    E = pd.DataFrame(rows_e)
    E.to_csv(os.path.join(HERE, "retirements_by_year_recount.csv"), index=False)
    for r_ in E[(E.year >= 2026) & (E.year <= 2047)].itertuples():
        log(f"INFO: end of {r_.year}: remaining {r_.remaining_dots:,}; my expected {r_.expected_own:,.1f} (sd "
            f"{r_.sampling_sd:,.1f}, z {r_.z:+.2f}); L pooled {r_.L_expected_pooled:,.1f} (dots - L "
            f"{r_.dots_minus_L_pooled:+,.1f}); my expected from L's fleet {r_.own_expected_from_L_fleet:,.1f} "
            f"(- L {r_.own_from_L_fleet_minus_L_pooled:+.4f})")
    # departures year by year (independent bins, unlike the cumulative remaining counts)
    ex_rem = np.array([float((ga * S[:, :, k]).sum()) for k in range(0, 23)])     # end of 2025 ... 2047
    ex_leave = ex_rem[:-1] - ex_rem[1:]
    ob_leave = np.array([int((leave_year == Y).sum()) for Y in range(2026, 2048)])
    ex_after = ex_rem[-1]
    ob_after = int((tl > 2048.0).sum())
    chi_y = float((((ob_leave - ex_leave) ** 2) / ex_leave).sum() + (ob_after - ex_after) ** 2 / ex_after)
    zy = (ob_leave - ex_leave) / np.sqrt(ex_leave * (1 - ex_leave / 2577078))
    log(f"INFO: departures by year 2026-2047 against my expected (multinomial over 22 years + « still there at the "
        f"end of 2047 »): chi-square {chi_y:.1f} on 22 df; yearly z from {zy.min():+.2f} to {zy.max():+.2f}")
    zz = E[(E.year >= 2026) & (E.year <= 2047)]
    check(not zfail, f"remaining dots within 3.5 sd of my own expectation at every year end 2026-2047 (z from "
          f"{zz.z.min():+.2f} to {zz.z.max():+.2f})", f"|z| > 3.5: {zfail}")
    dL = E[(E.year >= 2026) & (E.year <= 2060)].own_from_L_fleet_minus_L_pooled.abs().max()
    check(dL < 1e-3, f"my survival applied to L's 2025 fleet reproduces L's expected pooled totals 2026-2060 "
          f"(largest |diff| {dL:.2e})", f"my survival on L's fleet differs from L's pooled by up to {dL:.4f}")
    r47 = E[E.year == 2047].iloc[0]
    log(f"INFO: remaining at the end of 2047: {r47.remaining_dots:,} ({100 * r47.remaining_dots / 2577078:.2f} %), my "
        f"expected {r47.expected_own:,.1f}, L expected {r47.L_expected_pooled:,.1f} (builder C: 254,353; L: 254,611)")
    check(int(r47.remaining_dots) == 254353, "remaining at the end of 2047: 254,353, as builder C reports",
          f"remaining at the end of 2047: {int(r47.remaining_dots):,}, builder C reports 254,353")
    # never-leave expectation
    Sinf = S[0, :, KMAX]
    e_nv = float((ga[0] * Sinf).sum())
    v_nv = float((ga[0] * Sinf * (1 - Sinf)).sum())
    z_nv = (never.sum() - e_nv) / math.sqrt(v_nv)
    check(abs(z_nv) <= 3.5 and np.all(H[1:, 41] > 0) and H[0, 41] == 0,
          f"« never leave »: {int(never.sum()):,} against my expected {e_nv:,.1f} (sd {math.sqrt(v_nv):.1f}, z "
          f"{z_nv:+.2f}; automobiles' survival constant once every age reaches 40+, whose hazard is 0); the other "
          f"three groups have a positive hazard at 40+, so their survival tends to 0 and none may stay for ever",
          f"never leave {int(never.sum())} against expected {e_nv:.1f}, z {z_nv:+.2f}; hazards at 40+ {H[:, 41]}")
    # no dot leaves in a year whose hazard is 0
    fin = ~np.isinf(tl)
    jj = leave_year[fin] - 2026
    hz_at = H[rg[fin], np.minimum(age[fin] + jj, 40) + 1]
    check(bool(np.all(jj >= 0)) and bool(np.all(hz_at > 0)),
          f"no dot leaves in a year whose hazard is 0 for its group and age ({int(fin.sum()):,} leaving dots checked)",
          f"{int((hz_at <= 0).sum())} dots leave in a year of hazard 0; {int((jj < 0).sum())} before 2026")
    # calibration 2026
    bands = [(-1, -1, "-1 (model year 2026)"), (0, 4, "0-4"), (5, 9, "5-9"), (10, 14, "10-14"), (15, 19, "15-19"),
             (20, 29, "20-29"), (30, 39, "30-39"), (40, 10 ** 6, "40+")]
    h26 = H[rg, np.minimum(age, 40) + 1]
    left26 = (tl > 2026.0) & (tl <= 2027.0)
    rows_cal = []
    calfail = []
    for gq, g in enumerate(GROUPS):
        for lo, hi, lab in bands:
            m = (rg == gq) & (age >= lo) & (age <= hi)
            nn_ = int(m.sum())
            if nn_ == 0:
                continue
            ob = int(left26[m].sum())
            ex = float(h26[m].sum())
            va = float((h26[m] * (1 - h26[m])).sum())
            z = (ob - ex) / math.sqrt(va) if va > 0 else (0.0 if ob == 0 else float("inf"))
            rows_cal.append(dict(group=g, age_band=lab, dots=nn_, left_in_2026=ob, share_left=ob / nn_,
                                 mean_hazard=ex / nn_, expected_left=ex, sd=math.sqrt(va), z=z))
            if abs(z) > 3.5:
                calfail.append((g, lab, ob, ex, z))
    CAL = pd.DataFrame(rows_cal)
    CAL.to_csv(os.path.join(HERE, "calibration_2026.csv"), index=False)
    for r_ in CAL.itertuples():
        log(f"INFO: calibration 2026, {r_.group}, ages {r_.age_band}: {r_.dots:,} dots, left {r_.left_in_2026:,} "
            f"({100 * r_.share_left:.3f} %) against mean hazard {100 * r_.mean_hazard:.3f} % (z {r_.z:+.2f})")
    check(not calfail, f"calibration 2026: every group x age band within 3.5 sd ({len(CAL)} cells; |z| at most "
          f"{CAL.z.abs().max():.2f})", f"calibration cells beyond 3.5 sd: {calfail}")

    fu = tl[fin] - (leave_year[fin])
    decr = np.bincount(np.minimum((fu * 10).astype(int), 9), minlength=10)
    chir = float(((decr - decr.mean()) ** 2 / decr.mean()).sum())
    log(f"INFO: retirement times inside their year, t - Y by tenths: {decr.tolist()}, chi-square {chir:.1f} on 9 df "
        f"(uniform expected)")

    # ------------------------------------------------------------------------------------------------ G. K'
    log("")
    log("== G. The retirement pulse ratio K' (30 frames a year, 2026.0-2048.0) ==")
    o = np.lexsort((rr_[fin], tl[fin]))
    tg = tl[fin][o]
    log(f"INFO: retirements in order (t_leave, row): {len(tg):,}; within 2026.0-2048.0: {int((tg <= 2048.0).sum()):,}; "
        f"t_leave == 2048.0 exactly: {int((tg == 2048.0).sum())}; on a frame boundary: "
        f"{int(((tg - 2026.0) * 30 == np.floor((tg - 2026.0) * 30)).sum())}")
    gf_floor = np.floor((tg - 2026.0) * 30).astype(np.int64)
    gf_ceil = np.ceil((tg - 2026.0) * 30).astype(np.int64) - 1
    for label, frs in (("floor((t-2026.0)x30) [the brief's rule]", gf_floor),
                       ("ceil((t-2026.0)x30)-1 [frames as the (Y, Y+1] intervals]", gf_ceil)):
        c156, _ = pulse_frames(frs, 156, 660)
        c155, _ = pulse_frames(frs, 155, 660)
        ks = smallest_k(frs, 660)
        bf = int(c156.argmax())
        log(f"INFO: K', frame rule {label}: K' = 156 gives {int(c156.sum()):,} pulses in frames 0-659, busiest frame "
            f"{bf} (year {2026 + bf // 30}, frame {bf % 30} of the year) with {int(c156.max())} pulses "
            f"({int(np.bincount(frs[(frs >= 0) & (frs < 660)], minlength=660)[bf]):,} retirements); K' = 155 gives "
            f"{int(c155.max())}; smallest K' with every frame <= 40: {ks}")
        allg = np.bincount(frs[(frs >= 0) & (frs < 660)], minlength=660)
        topg = np.flatnonzero(c156 == c156.max())
        log(f"INFO:   frames (0-based) holding {int(c156.max())} pulses at K' = 156: " +
            ", ".join(f"{int(f)} (year {2026 + f // 30}, frame {f % 30}; {int(allg[f]):,} retirements)" for f in topg) +
            "; retirements in frames 0-9: " + ", ".join(f"{int(v):,}" for v in allg[:10]))
        log(f"INFO:   most retirements in one frame of 2026-2047: {int(allg.max()):,} (frame {int(allg.argmax())}, "
            f"year {2026 + int(allg.argmax()) // 30}, frame {int(allg.argmax()) % 30}), with "
            f"{int(c156[int(allg.argmax())])} pulses")
    ksg = smallest_k(gf_floor, 660)
    if ksg == 156:
        log("ASSERT OK: K' = 156 is the smallest K' keeping every frame of 2026-2047 at 40 pulses or fewer "
            "(brief's frame rule)")
    else:
        log(f"INFO (reported, not a failure): the brief's frame rule gives a smallest K' of {ksg}, against the "
            f"builder's 156")
    pyg = pd.Series(np.ceil(tg[155::156]).astype(int) - 1)
    pyg = pyg[pyg <= 2047].value_counts().sort_index()
    log("INFO: retirement pulses (K' = 156) by year Y (t in (Y, Y+1]), 2026-2047: " +
        ", ".join(f"{k} {v}" for k, v in pyg.items()))
    check(len(rr_) == len(np.unique(rr_)), "in the fade-out every row leaves at most once (rows unique)")

    # ------------------------------------------------------------------------------------------------ comparison with C
    log("")
    log("== Comparison with builder C's own check files (not their method; values only) ==")
    cc = pd.read_csv(os.path.join(ENH, "colour/classes_by_year_check_v2.csv"))
    ccm = cc[cc.level == "municipality"].copy()
    ccm["muni_code"] = ccm["muni_code"].astype(int)
    mm = B.merge(ccm, on=["year", "muni_code"], suffixes=("", "_C"))
    dd = []
    for c in CLS:
        dd.append(int((mm[f"dots_{c}"] != mm[f"dots_{c}_C"]).sum()))
        dd.append(int((mm[f"target_{c}"] != mm[f"target_{c}_C"]).sum()))
    log(f"COMPARE: municipality rows matched: {len(mm):,} of {len(B):,}; rows where my dots differ from C's "
        f"(other, hybrid, bev): {dd[0]}, {dd[2]}, {dd[4]}; where my targets differ from C's: {dd[1]}, {dd[3]}, {dd[5]}; "
        f"living dots differ: {int((mm.living != mm.living_dots).sum())}")
    for lab, msk in (("rows from F's shares or pooled shares", ~mm.share_source.str.startswith("C's")),
                     ("island rows 2023-2025 (fit; after_* printed to 3 decimals)", mm.share_source.str.startswith("C's"))):
        sh_diff = 0
        for c in CLS:
            s_mine = mm.loc[msk, f"expected_{c}"] / mm.loc[msk, "living"].where(mm.loc[msk, "living"] > 0, 1)
            sh_diff = max(sh_diff, float((s_mine - mm.loc[msk, f"share_used_{c}"]).abs().max()))
        log(f"COMPARE: my shares used (expected / living) against C's share_used_*, {lab}: largest |diff| {sh_diff:.2e}")
    tdiff = mm[(mm.target_other != mm.target_other_C) | (mm.target_hybrid != mm.target_hybrid_C) |
               (mm.target_bev != mm.target_bev_C)]
    for r_ in tdiff.itertuples():
        log(f"COMPARE: target differs from C's: {r_.year} {r_.muni_name}: mine ({r_.target_other}, {r_.target_hybrid}, "
            f"{r_.target_bev}), C's ({r_.target_other_C}, {r_.target_hybrid_C}, {r_.target_bev_C}); C's shares "
            f"({r_.share_used_other}, {r_.share_used_hybrid}, {r_.share_used_bev})")
    dor = mm[mm.share_source.str.startswith("pooled")]
    psd = max(float((dor[f"expected_{c}"] / dor["living"] - dor[f"share_used_{c}"]).abs().max()) for c in CLS) if len(dor) else 0
    log(f"COMPARE: blank-share municipality-years: mine {len(B[B.share_source.str.startswith('pooled')])}, C's "
        f"{int(ccm.share_source.str.startswith('pooled').sum())}; my pooled shares against C's share_used: largest "
        f"|diff| {psd:.2e}")
    ccp = cc[cc.level == "part"]
    pdiff = []
    for r_ in ccp.itertuples():
        terr = r_.part
        s = Ct[(Ct.year == r_.year) & (Ct.territory == terr)].set_index("cls")
        for c in CLS:
            if int(s.loc[c, "dots"]) != int(getattr(r_, f"dots_{c}")):
                pdiff.append((r_.year, terr, c, int(s.loc[c, "dots"]), int(getattr(r_, f"dots_{c}"))))
    log(f"COMPARE: part rows (island, laval, ring, the 82) x classes x 15 years: differences {len(pdiff)} {pdiff[:10]}")
    ch = pd.read_csv(os.path.join(ENH, "colour/pulses_by_year_v2.csv")).set_index("year")
    myc = pd.Series(np.ceil(tk).astype(int) - 1).value_counts().sort_index()
    cdiff = [(Y, int(myc.get(Y, 0)), int(ch.loc[Y, "changes_to_hybrid"] + ch.loc[Y, "changes_to_bev"]))
             for Y in ch.index if int(myc.get(Y, 0)) != int(ch.loc[Y, "changes_to_hybrid"] + ch.loc[Y, "changes_to_bev"])]
    pdf = [(Y, int(py.get(Y, 0)), int(ch.loc[Y, "pulses"])) for Y in ch.index if int(py.get(Y, 0)) != int(ch.loc[Y, "pulses"])]
    log(f"COMPARE: changes to hybrid or bev by year (t > 2012.0): C's total {int((ch.changes_to_hybrid + ch.changes_to_bev).sum()):,}, "
        f"mine {NK:,}; years differing {cdiff}; pulses by year (K = 121) differing {pdf}")
    rdiff = E[(E.year >= 2026) & (E.year <= 2060) & E.C_dots_remaining.notna()]
    nrd = int((rdiff.remaining_dots != rdiff.C_dots_remaining).sum())
    ned = float((rdiff.expected_own - rdiff.C_expected_from_these_dots).abs().max())
    log(f"COMPARE: retirements_by_year_check.csv: years {int(rdiff.year.min())}-{int(rdiff.year.max())}; remaining dots "
        f"differ in {nrd} years; my expected against C's expected_from_these_dots: largest |diff| {ned:.2f} "
        f"(C rounds to 0.1)")
    sdd = float((rdiff.sampling_sd - Ccheck.loc[rdiff.year, "sampling_sd"].to_numpy()).abs().max())
    log(f"COMPARE: my sampling sd against C's: largest |diff| {sdd:.2f}")
    rp = pd.read_csv(os.path.join(ENH, "colour/retirement_pulses_by_year.csv")).set_index("year")
    myret = pd.Series(leave_year[fin]).value_counts()
    rpd = [(Y, int(myret.get(Y, 0)), int(rp.loc[Y, "retirements"])) for Y in rp.index if int(myret.get(Y, 0)) != int(rp.loc[Y, "retirements"])]
    ppd = [(Y, int(pyg.get(Y, 0)), int(rp.loc[Y, "pulses"])) for Y in rp.index if int(pyg.get(Y, 0)) != int(rp.loc[Y, "pulses"])]
    log(f"COMPARE: retirement_pulses_by_year.csv: retirements by year differing {rpd}; pulses by year differing {ppd}")

    t1 = now()
    log("")
    log(f"FAILS: {N_FAIL[0]}")
    log(f"Finished: {t1} (read from `date`)")
    with open(os.path.join(HERE, "recount_log.txt"), "w") as fh:
        fh.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
