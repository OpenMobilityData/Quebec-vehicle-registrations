#!/usr/bin/env python
"""Builder C, phase 2 (VERSION 2 of the classes; assign_classes.py, version 1, is kept): the fuel class of every dot
of the region video, 2011-2025, by the ruled RE-COLOUR-IN-PLACE
rule (region/PROTOCOL_region_video_enhanced.md, sections 2 and 12; seed 20261210). The dots file is read, never
written. Output: an events table on the Pegasus (one row = one change of class of one life of one dot), its SCHEMA
text, the checks (classes_by_year_check_v2.csv), the changes by year (changes_by_year_v2.csv) and the pulse ratio K with
the pulses by year (pulses_by_year_v2.csv). The ONLY change from version 1 is the owner's ruling of protocol section 14
(point 4): the dots that change are drawn at random among ALL living dots of the class in surplus, the dots born in the
year at the same chance as any other (section 2's « first among the dots born in that year » is withdrawn).

1. Municipality of each row: ring rows (pool C) carry muni_code; pool L = Laval (65005); pool M = the municipality of
   Montréal (66023); pool R = the island's 15 other municipalities, by point-in-polygon with csd_82_32188.parquet;
   an R dot inside none of the 15 (all of them inside Montréal's polygon, at its boundary) goes to the nearest of the
   15 (distance reported).
2. Targets at each year end Y = 2011..2025, by municipality and class: shares x living dots, largest remainder
   (summing exactly; ties to the class order other, hybrid, bev). Shares: fuel_class_by_municipality_2011_2025.csv
   (builder F). Where a municipality's share is blank (no vehicle in the files: L'Ile-Dorval every year,
   L'Ile-Cadieux 2011-2022) its dots take the pooled shares of its pool that year (the island's 15 other
   municipalities, or the ring), weighted by F's vehicles. Island, 2023-2025: the shares are refitted by two-margin
   proportional fitting to the island's PUBLISHED class totals (region 06, fuel_fit_by_region_2023_2025.csv) and each
   municipality's DOT total (the protocol, section 1: « each region's class totals (published) and each
   municipality's dot total (the video's own value) are both met »), because the dots' split among the island's
   municipalities is not F's (the R pool was placed by postal area and dwellings); shares x dots alone miss the
   published island counts by up to 61 vehicles a class. Laval is one municipality: its shares x dots already meet
   them. The ring: F's shares x dots (its published margins are of regions 14-16 as wholes, which the dots do not hold).
3. The rule: every dot is « other » before the onset. At each year end a dot keeps its class unless the targets
   require a change. A class in surplus loses its excess, drawn at random among ALL its living dots (newborns, still
   « other » until they take a class, at the same chance as any other dot: no priority; protocol section 14); the
   leavers, in random order, fill the classes in deficit. Time of a change: the onset (Y =
   2011) at t = 2012.0 exactly; for Y >= 2012 a dot born in that year takes its class at birth (t = birth), any other
   dot at t uniform in (Y, Y+1].
4. Checks (« ASSERT OK »), read back from the events file as written.
5. The pulse ratio K (section 3): changes to hybrid or bev with t in (2012, 2026] (the onset's changes, at t = 2012.0
   exactly, are pulsed by the onset hold and not counted), 15 frames a year (frame j of year Y = t in
   (Y + j/15, Y + (j+1)/15]); sorted by (t, row); a pulse on the K-th, 2K-th, ... change; K = the smallest whole
   number such that no frame of 2012-2025 holds more than 40 pulses.

Run: python region/enhanced/colour/assign_classes_v2.py     (a few seconds)
"""
import sys
sys.dont_write_bytecode = True
import time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1]                                  # vehicle-registrations-history/region
FUEL = REG / "enhanced" / "fuel"
VALUES = REG / "values" / "region_values_by_year.csv"
CACHE = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
DOTS = CACHE / "region" / "dots_region_r2.parquet"
CSD = CACHE / "region" / "csd_82_32188.parquet"
EVDIR = CACHE / "region_enhanced" / "classes"
EVENTS = EVDIR / "dot_class_events_v2.parquet"
SEED = 20261210
CLS = ["other", "hybrid", "bev"]                       # codes 0, 1, 2
YEARS = list(range(2011, 2026))
PER_YEAR, MAX_PULSES = 15, 40
MONTREAL, LAVAL = "66023", "65005"
LOG = []


def say(s=""):
    print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    assert cond, msg
    say(f"ASSERT OK: {msg}")


def largest_remainder(shares, n):
    q = np.asarray(shares, dtype=np.float64) * n
    fl = np.floor(q + 1e-9).astype(np.int64)
    r = int(n - fl.sum())
    assert 0 <= r <= len(q), (shares, n, r)
    order = np.argsort(-(q - fl), kind="stable")
    fl[order[:r]] += 1
    assert fl.sum() == n and (fl >= 0).all()
    return fl


def class_state(n_rows, er, et, ec, T):
    sel = et <= T
    r_, c_ = er[sel], ec[sel]
    last = np.r_[r_[1:] != r_[:-1], True]
    state = np.zeros(n_rows, dtype=np.int8)
    state[r_[last]] = c_[last]
    return state


def ipf(seed, rows, cols, tol=1e-10, it_max=200):
    x = seed.astype(np.float64).copy()
    for it in range(1, it_max + 1):
        rs = x.sum(1)
        x *= np.where(rs > 0, rows / np.where(rs > 0, rs, 1), 0)[:, None]
        cs = x.sum(0)
        x *= np.where(cs > 0, cols / np.where(cs > 0, cs, 1), 0)[None, :]
        if np.abs(x.sum(1) - rows).max() < tol * rows.sum() and np.abs(x.sum(0) - cols).max() < tol * cols.sum():
            return x, it
    raise RuntimeError("the fit did not converge")


def main():
    t0 = time.time()
    say(f"Builder C, assign_classes_v2.py (no newborn priority, protocol section 14); seed {SEED}")
    dots = pd.read_parquet(DOTS)
    N = len(dots)
    birth, death = dots.birth.to_numpy(), dots.death.to_numpy()
    pool = dots.pool.astype(str).to_numpy()
    x, y = dots.x.to_numpy(np.float64), dots.y.to_numpy(np.float64)
    ok(N == 3_102_707, f"dots_region_r2.parquet read: {N:,} rows (M {(pool=='M').sum():,}, R {(pool=='R').sum():,}, "
       f"L {(pool=='L').sum():,}, C {(pool=='C').sum():,})")

    # ---------------- 1. municipality of each row
    csd = gpd.read_parquet(CSD)
    codes = sorted(csd.muni_code.astype(str))
    ok(len(codes) == 82, "82 municipalities in csd_82_32188.parquet")
    cix = {c: i for i, c in enumerate(codes)}
    name = dict(zip(csd.muni_code.astype(str), csd.muni_name))
    part_of = dict(zip(csd.muni_code.astype(str), csd.part))
    muni = np.full(N, -1, dtype=np.int16)
    mc = dots.muni_code.astype(str).to_numpy()
    isC = pool == "C"
    ok(set(mc[isC]) <= set(codes) and all(part_of[c] == "ring" for c in set(mc[isC])) and (mc[~isC] == "").all(),
       f"every ring row carries one of the 65 ring codes ({len(set(mc[isC]))} codes used); M, R, L rows carry none")
    muni[isC] = np.array([cix[c] for c in mc[isC]], dtype=np.int16)
    muni[pool == "M"] = cix[MONTREAL]
    muni[pool == "L"] = cix[LAVAL]
    # ring rows: do they lie in their own polygon? (information only)
    geo = dict(zip(csd.muni_code.astype(str), csd.geometry.values))
    inown = np.zeros(N, dtype=bool)
    for c in set(mc[isC]):
        sel = np.flatnonzero(isC & (mc == c))
        g = geo[c]; shapely.prepare(g)
        inown[sel] = shapely.contains_xy(g, x[sel], y[sel])
    say(f"   (information) ring rows inside their own municipality's polygon: {inown[isC].sum():,} of {isC.sum():,} "
        f"({100*inown[isC].mean():.3f} %)")
    selM = np.flatnonzero(pool == "M"); gM = geo[MONTREAL]; shapely.prepare(gM)
    say(f"   (information) pool M rows inside Montréal's polygon: {shapely.contains_xy(gM, x[selM], y[selM]).sum():,} of {len(selM):,}")
    selL = np.flatnonzero(pool == "L"); gL = geo[LAVAL]; shapely.prepare(gL)
    say(f"   (information) pool L rows inside Laval's polygon: {shapely.contains_xy(gL, x[selL], y[selL]).sum():,} of {len(selL):,}")
    r15 = [c for c in codes if part_of[c] == "island" and c != MONTREAL]
    ok(len(r15) == 15, "the island's 15 other municipalities: " + ", ".join(f"{c} {name[c]}" for c in r15))
    selR = np.flatnonzero(pool == "R")
    labR = np.full(len(selR), -1)
    for i, c in enumerate(r15):
        g = geo[c]; shapely.prepare(g)
        inside = shapely.contains_xy(g, x[selR], y[selR])
        assert not (inside & (labR >= 0)).any(), "a point in two municipalities"
        labR[inside] = i
    none = labR < 0
    inMtl = shapely.contains_xy(gM, x[selR][none], y[selR][none])
    pts = shapely.points(x[selR][none], y[selR][none])
    dist = np.vstack([shapely.distance(geo[c], pts) for c in r15])
    labR[none] = dist.argmin(0)
    dmin = dist.min(0)
    say(f"   pool R: {int((~none).sum()):,} of {len(selR):,} rows inside one of the 15 polygons; {int(none.sum()):,} inside none "
        f"({int(inMtl.sum()):,} of them inside Montréal's polygon), given to the nearest of the 15: distance median "
        f"{np.median(dmin):.1f} m, 95th percentile {np.percentile(dmin, 95):.1f} m, largest {dmin.max():.1f} m; by municipality: "
        + ", ".join(f"{name[r15[i]]} {int((labR[none] == i).sum())}" for i in range(15) if (labR[none] == i).any()))
    muni[selR] = np.array([cix[r15[i]] for i in labR], dtype=np.int16)
    ok((muni >= 0).all(), "every row has a municipality")
    mpart = np.array([part_of[c] for c in codes])
    rpart = mpart[muni]

    T = pd.read_csv(VALUES).set_index("year")
    for Y in YEARS:
        a = (birth <= Y + 1) & (death > Y + 1)
        got = {p: int((a & (rpart == p)).sum()) for p in ("island", "laval", "ring")}
        assert got == {"island": int(T.island[Y]), "laval": int(T.laval[Y]), "ring": int(T.ring[Y])}, (Y, got)
    ok(True, "living dots by part (island = M + R, Laval = L, ring = C) equal region_values_by_year.csv at every year end 2011-2025 "
       f"(2011: {int(T.island[2011]):,} / {int(T.laval[2011]):,} / {int(T.ring[2011]):,}; 2025: {int(T.island[2025]):,} / "
       f"{int(T.laval[2025]):,} / {int(T.ring[2025]):,})")

    # ---------------- 2. shares and targets
    F = pd.read_csv(FUEL / "fuel_class_by_municipality_2011_2025.csv", dtype={"muni_code": str})
    ok(set(F.muni_code) == set(codes) and set(F.year) == set(YEARS) and len(F) == 3690,
       "fuel_class_by_municipality_2011_2025.csv: 3,690 rows, the same 82 codes, 2011-2025")
    S = F.pivot(index=["year", "muni_code"], columns="cls", values="share")[CLS]
    V = F.pivot(index=["year", "muni_code"], columns="cls", values="vehicles")[CLS]
    pub = pd.read_csv(FUEL / "fuel_fit_by_region_2023_2025.csv", dtype={"region": str})
    pubI = {Y: np.array([int(pub[(pub.year == Y) & (pub.region == "06") & (pub.cls == k)].published.iloc[0]) for k in CLS]) for Y in (2023, 2024, 2025)}
    pubL = {Y: np.array([int(pub[(pub.year == Y) & (pub.region == "13") & (pub.cls == k)].published.iloc[0]) for k in CLS]) for Y in (2023, 2024, 2025)}
    for Y in (2023, 2024, 2025):
        assert pubI[Y].sum() == int(T.island[Y]) and pubL[Y].sum() == int(T.laval[Y]), Y
    ok(True, "published class totals of region 06 (the island) and 13 (Laval) add up to the video's island and Laval values, 2023-2025 "
       f"(island 2025: bev {pubI[2025][2]:,}, hybrid {pubI[2025][1]:,}, other {pubI[2025][0]:,}; Laval 2025: bev {pubL[2025][2]:,}, "
       f"hybrid {pubL[2025][1]:,}, other {pubL[2025][0]:,})")
    pooled = {}
    for Y in YEARS:
        for pl, members in (("R", r15), ("C", [c for c in codes if part_of[c] == "ring"])):
            v = V.loc[Y].loc[members]
            v = v[S.loc[Y].loc[members].notna().all(axis=1)]
            pooled[(Y, pl)] = (v.sum() / v.sum().sum()).to_numpy()

    living = {}
    shares_used, source = {}, {}
    fit_rows = []
    for Y in YEARS:
        a = (birth <= Y + 1) & (death > Y + 1)
        living[Y] = np.bincount(muni[a], minlength=82)
        for i, c in enumerate(codes):
            s = S.loc[(Y, c)].to_numpy(dtype=np.float64)
            if np.isnan(s).any():
                assert V.loc[(Y, c)].sum() == 0
                s = pooled[(Y, "R" if part_of[c] == "island" else "C")]
                source[(Y, c)] = "pooled shares of its pool (blank in F)"
            else:
                source[(Y, c)] = "F"
            shares_used[(Y, c)] = s / s.sum()
        if Y >= 2023:
            isl = [c for c in codes if part_of[c] == "island"]
            rows = np.array([living[Y][cix[c]] for c in isl], dtype=np.float64)
            seed = np.array([shares_used[(Y, c)] * living[Y][cix[c]] for c in isl])
            fit, it = ipf(seed, rows, pubI[Y].astype(np.float64))
            fac = np.where(seed > 0, fit / np.where(seed > 0, seed, 1), np.nan)
            say(f"   island {Y}: two-margin fit to the published classes (bev {pubI[Y][2]:,}, hybrid {pubI[Y][1]:,}) and the dots' municipal "
                f"totals, {it} iterations; before the fit shares x dots gave bev {seed[:, 2].sum():,.1f} ({seed[:, 2].sum()-pubI[Y][2]:+.1f}), "
                f"hybrid {seed[:, 1].sum():,.1f} ({seed[:, 1].sum()-pubI[Y][1]:+.1f}); factors bev {np.nanmin(fac[:, 2]):.4f}-{np.nanmax(fac[:, 2]):.4f}, "
                f"hybrid {np.nanmin(fac[:, 1]):.4f}-{np.nanmax(fac[:, 1]):.4f}, other {np.nanmin(fac[:, 0]):.5f}-{np.nanmax(fac[:, 0]):.5f}")
            for j, c in enumerate(isl):
                if rows[j] > 0:
                    shares_used[(Y, c)] = fit[j] / rows[j]
                    source[(Y, c)] = source[(Y, c)] + "; refitted to published island classes and dot totals"
                fit_rows.append(dict(year=Y, muni_code=c, dots=int(rows[j]), **{f"before_{k}": round(seed[j, q], 3) for q, k in enumerate(CLS)},
                                     **{f"after_{k}": round(fit[j, q], 3) for q, k in enumerate(CLS)}))
    nfb = {k: v for k, v in source.items() if v.startswith("pooled")}
    say(f"   blank shares replaced by the pool's: " + "; ".join(f"{name[c]} {Y} ({living[Y][cix[c]]} dots)" for (Y, c) in sorted(nfb)
                                                                if Y in (2011, 2016, 2022, 2023, 2025)) + f" ... ({len(nfb)} municipality-years, "
        f"{sum(living[Y][cix[c]] for (Y, c) in nfb):,} dot-years)")
    pd.DataFrame(fit_rows).to_csv(HERE / "island_fit_2023_2025_v2.csv", index=False)
    target = {}
    for Y in YEARS:
        for i, c in enumerate(codes):
            target[(Y, c)] = largest_remainder(shares_used[(Y, c)], int(living[Y][i]))

    # ---------------- 3. the rule
    rng = np.random.default_rng(SEED)
    cls = np.zeros(N, dtype=np.int8)
    ev_row, ev_t, ev_cls, ev_prev, ev_year, ev_nb = [], [], [], [], [], []
    for Y in YEARS:
        t1 = time.time()
        a = (birth <= Y + 1) & (death > Y + 1)
        newborn = a & (birth > Y)
        assert (cls[newborn] == 0).all()
        idx = np.flatnonzero(a)
        order = np.argsort(muni[idx], kind="stable")
        idx = idx[order]
        bounds = np.r_[0, np.cumsum(np.bincount(muni[idx], minlength=82))]
        nchg = 0
        for i, c in enumerate(codes):
            rows = idx[bounds[i]:bounds[i + 1]]
            if len(rows) == 0:
                assert target[(Y, c)].sum() == 0
                continue
            cur = cls[rows]
            cnt = np.bincount(cur, minlength=3)
            tgt = target[(Y, c)]
            diff = tgt - cnt
            if not diff.any():
                continue
            picks, prevs = [], []
            for s in range(3):
                e = int(cnt[s] - tgt[s])
                if e <= 0:
                    continue
                members = rows[cur == s]
                pick = rng.choice(members, e, replace=False)          # ALL living dots of the class, no priority
                picks.append(pick); prevs.append(np.full(len(pick), s, dtype=np.int8))
            pick = np.concatenate(picks); prev = np.concatenate(prevs)
            perm = rng.permutation(len(pick))
            pick, prev = pick[perm], prev[perm]
            dest = np.concatenate([np.full(int(diff[k]), k, dtype=np.int8) for k in range(3) if diff[k] > 0])
            assert len(dest) == len(pick) and (dest != prev).all()
            nb = newborn[pick]
            if Y == 2011:
                t = np.full(len(pick), 2012.0)
            else:
                t = np.where(nb, birth[pick], Y + 1.0 - rng.random(len(pick)))
            cls[pick] = dest
            ev_row.append(pick); ev_t.append(t); ev_cls.append(dest); ev_prev.append(prev); ev_year.append(np.full(len(pick), Y, dtype=np.int16))
            ev_nb.append(nb)
            nchg += len(pick)
        say(f"   year end {Y}: {a.sum():,} living dots, {newborn.sum():,} born in the year, {nchg:,} changes ({time.time()-t1:.1f} s)")

    E = pd.DataFrame(dict(row=np.concatenate(ev_row).astype(np.int64), t=np.concatenate(ev_t).astype(np.float64),
                          cls=pd.Categorical.from_codes(np.concatenate(ev_cls), CLS),
                          prev_cls=pd.Categorical.from_codes(np.concatenate(ev_prev), CLS),
                          year_end=np.concatenate(ev_year).astype(np.int16)))
    newb = np.concatenate(ev_nb)
    E["newborn"] = newb
    E = E.sort_values(["row", "t"], kind="stable").reset_index(drop=True)
    EVDIR.mkdir(parents=True, exist_ok=True)
    E.to_parquet(EVENTS, index=False)
    say(f"   written: {EVENTS} ({len(E):,} events, {EVENTS.stat().st_size/2**20:.1f} MiB)")

    # ---------------- 4. checks, from the file as written
    E2 = pd.read_parquet(EVENTS)
    er, et = E2.row.to_numpy(), E2.t.to_numpy()
    ec = E2.cls.cat.codes.to_numpy().astype(np.int8)
    ep = E2.prev_cls.cat.codes.to_numpy().astype(np.int8)
    ok(list(E2.cls.cat.categories) == CLS and len(E2) == len(E), f"events file read back: {len(E2):,} rows")
    ok(((birth[er] <= et) & (et < death[er])).all(), "no event on a dead dot: birth <= t < death for every event")
    same = er[1:] == er[:-1]
    ok((et[1:][same] > et[:-1][same]).all(), "within a row the events' times increase strictly")
    first = np.r_[True, ~same]
    ok((ep[first] == 0).all() and (ep[1:][same] == ec[:-1][same]).all() and (ec != ep).all(),
       "each row's first event leaves « other », each later one leaves the class the row last took, and every event changes the class")
    ok(((et == 2012.0) == (E2.year_end.to_numpy() == 2011)).all() and
       ((et > E2.year_end.to_numpy()) & (et <= E2.year_end.to_numpy() + 1.0)).all(),
       "the onset's changes are all at t = 2012.0 exactly; every later change falls inside its year (Y, Y+1]")
    nbm = E2.newborn.to_numpy() & (E2.year_end.to_numpy() >= 2012)
    ok((et[nbm] == birth[er[nbm]]).all(), f"the {int(nbm.sum()):,} dots born in a year 2012-2025 that take a class take it at birth")
    rows_chk = []
    for Y in YEARS:
        Tt = Y + 1.0
        sel = et <= Tt
        r_, c_ = er[sel], ec[sel]
        last = np.r_[r_[1:] != r_[:-1], True]
        state = np.zeros(N, dtype=np.int8)
        state[r_[last]] = c_[last]
        a = (birth <= Tt) & (death > Tt)
        cnt = np.bincount(muni[a].astype(np.int64) * 3 + state[a], minlength=82 * 3).reshape(82, 3)
        for i, c in enumerate(codes):
            assert (cnt[i] == target[(Y, c)]).all(), (Y, c, cnt[i], target[(Y, c)])
            fv = V.loc[(Y, c)].to_numpy()
            rows_chk.append(dict(level="municipality", year=Y, part=part_of[c], muni_code=c, muni_name=name[c], living_dots=int(cnt[i].sum()),
                                 **{f"dots_{k}": int(cnt[i][q]) for q, k in enumerate(CLS)},
                                 **{f"target_{k}": int(target[(Y, c)][q]) for q, k in enumerate(CLS)},
                                 **{f"share_used_{k}": round(float(shares_used[(Y, c)][q]), 8) for q, k in enumerate(CLS)},
                                 **{f"F_vehicles_{k}": round(float(fv[q]), 3) for q, k in enumerate(CLS)},
                                 share_source=source[(Y, c)]))
        for p in ("island", "laval", "ring", "the 82"):
            m_ = np.ones(82, bool) if p == "the 82" else (mpart == p)
            tot = cnt[m_].sum(0)
            fv = V.loc[Y].loc[[c for c, mm in zip(codes, m_) if mm]].sum().to_numpy()
            d = dict(level="part", year=Y, part=p, muni_code="", muni_name=p, living_dots=int(tot.sum()),
                     **{f"dots_{k}": int(tot[q]) for q, k in enumerate(CLS)}, **{f"target_{k}": int(tot[q]) for q, k in enumerate(CLS)},
                     **{f"F_vehicles_{k}": round(float(fv[q]), 3) for q, k in enumerate(CLS)}, share_source="")
            if p in ("island", "laval") and Y >= 2023:
                pb = (pubI if p == "island" else pubL)[Y]
                d.update({f"published_{k}": int(pb[q]) for q, k in enumerate(CLS)})
            rows_chk.append(d)
    ok(True, "at every year end 2011-2025 and in every one of the 82 municipalities, living dots by class (rebuilt from the events file) equal the targets")
    CK = pd.DataFrame(rows_chk)
    CK.to_csv(HERE / "classes_by_year_check_v2.csv", index=False)
    P = CK[CK.level == "part"].set_index(["year", "part"])
    for p, pb, nm in (("island", pubI, 16), ("laval", pubL, 1)):
        diffs = {Y: P.loc[(Y, p), ["dots_other", "dots_hybrid", "dots_bev"]].to_numpy().astype(int) - pb[Y] for Y in (2023, 2024, 2025)}
        assert all(np.abs(d_).max() <= nm for d_ in diffs.values()), (p, diffs)
        ok(True, f"{p}: class totals of the dots at the ends of 2023, 2024, 2025 equal the published counts within rounding of the dots "
           f"(at most {nm} a class, one per municipality): " + "; ".join(
               f"{Y} bev {P.loc[(Y, p), 'dots_bev']:,} ({diffs[Y][2]:+d}), hybrid {P.loc[(Y, p), 'dots_hybrid']:,} ({diffs[Y][1]:+d}), "
               f"other {P.loc[(Y, p), 'dots_other']:,} ({diffs[Y][0]:+d})" for Y in (2023, 2024, 2025)))
    say("   the 82 by year end (dots: bev / hybrid / other; F's vehicles bev / hybrid):")
    for Y in YEARS:
        r = P.loc[(Y, "the 82")]
        say(f"     {Y}: {r.dots_bev:,} / {r.dots_hybrid:,} / {r.dots_other:,} of {r.living_dots:,}; F {r.F_vehicles_bev:,.1f} / {r.F_vehicles_hybrid:,.1f}")

    # changes and reversals
    E2["part"] = mpart[muni[er]]
    ch = (E2.groupby(["year_end", "part", "prev_cls", "cls", "newborn"], observed=True).size().rename("changes").reset_index())
    ch.to_csv(HERE / "changes_by_year_v2.csv", index=False)
    rev = E2[E2.prev_cls.isin(["hybrid", "bev"])]
    say(f"   reversals (changes away from hybrid or bev): {len(rev):,} in all")
    rv = rev.groupby(["year_end", "part", "prev_cls", "cls"], observed=True).size()
    for (Y, p, a_, b_), n in rv.items():
        say(f"     {Y} {p}: {a_} -> {b_} {n:,}")
    rev = rev.assign(muni_code=np.array(codes)[muni[rev.row.to_numpy()]])
    say("   reversals by municipality (year: municipality, from -> to, count; the municipality's dots and F's vehicles of that class, year before -> year):")
    for (Y, c, a_, b_), n in rev.groupby(["year_end", "muni_code", "prev_cls", "cls"], observed=True).size().items():
        k = CLS.index(a_)
        say(f"     {Y}: {name[c]}, {a_} -> {b_} {n:,}; dots {living[Y-1][cix[c]]:,} -> {living[Y][cix[c]]:,}, {a_} targets "
            f"{int(target[(Y-1, c)][k]):,} -> {int(target[(Y, c)][k]):,}; F's {a_} {V.loc[(Y-1, c)].iloc[k]:,.1f} -> {V.loc[(Y, c)].iloc[k]:,.1f} "
            f"of {V.loc[(Y-1, c)].sum():,.0f} -> {V.loc[(Y, c)].sum():,.0f}")
    say("   changes by year end (all parts): to hybrid / to bev / to other; of which by dots born in the year")
    for Y in YEARS:
        e = E2[E2.year_end == Y]
        say(f"     {Y}: {int((e.cls == 'hybrid').sum()):,} / {int((e.cls == 'bev').sum()):,} / {int((e.cls == 'other').sum()):,}; "
            f"born in the year {int(e.newborn.sum()):,} of {len(e):,}")

    # ---------------- 5. the pulse ratio K
    pz = E2[E2.cls.isin(["hybrid", "bev"]) & (E2.t > 2012.0)].sort_values(["t", "row"], kind="stable")
    tz = pz.t.to_numpy()
    fr = np.ceil(tz * PER_YEAR - 1e-9).astype(np.int64)               # frame id: t in ((f-1)/15, f/15]
    ok(((fr - 1) // PER_YEAR >= 2012).all() and ((fr - 1) // PER_YEAR <= 2025).all(), f"{len(pz):,} changes to hybrid or bev in 2012-2025, all inside frames of 2012-2025")
    allfr = np.arange(2012 * PER_YEAR + 1, 2026 * PER_YEAR + 1)
    K = 1
    while True:
        pulse = (np.arange(1, len(tz) + 1) % K) == 0
        per = np.bincount(fr[pulse] - allfr[0], minlength=len(allfr))
        if per.max() <= MAX_PULSES:
            break
        K += 1
    pulse = (np.arange(1, len(tz) + 1) % K) == 0
    per = np.bincount(fr[pulse] - allfr[0], minlength=len(allfr))
    perK1 = np.bincount(fr - allfr[0], minlength=len(allfr))
    bf = int(np.argmax(per))
    say(f"   K = {K}: one pulse for every {K} changes to hybrid or bev (the {K}-th, {2*K}-th, ... in time order, ties by row); busiest frame "
        f"{per.max()} pulses (frame {bf % PER_YEAR + 1} of {2012 + bf // PER_YEAR}); with K - 1 = {K-1} the busiest frame would hold "
        f"{int(np.bincount(fr[(np.arange(1, len(tz) + 1) % max(K-1, 1)) == 0] - allfr[0], minlength=len(allfr)).max())}; changes in the busiest "
        f"frame of all: {perK1.max():,}")
    pz = pz.assign(pulse=pulse, frame=fr)
    prow = []
    for Y in range(2012, 2026):
        e = pz[(pz.frame - 1) // PER_YEAR == Y]
        pf = per[(Y - 2012) * PER_YEAR:(Y - 2011) * PER_YEAR]
        prow.append(dict(year=Y, changes_to_hybrid=int((e.cls == "hybrid").sum()), changes_to_bev=int((e.cls == "bev").sum()),
                         pulses=int(e.pulse.sum()), pulses_hybrid=int((e.pulse & (e.cls == "hybrid")).sum()),
                         pulses_bev=int((e.pulse & (e.cls == "bev")).sum()), pulses_min_frame=int(pf.min()), pulses_max_frame=int(pf.max()),
                         pulses_mean_frame=round(float(pf.mean()), 2), K=K))
    PY = pd.DataFrame(prow)
    PY.to_csv(HERE / "pulses_by_year_v2.csv", index=False)
    for r in prow:
        say(f"     {r['year']}: changes to hybrid {r['changes_to_hybrid']:,}, to bev {r['changes_to_bev']:,}; pulses {r['pulses']:,} "
            f"(hybrid {r['pulses_hybrid']:,}, bev {r['pulses_bev']:,}); a frame {r['pulses_min_frame']}-{r['pulses_max_frame']}, mean {r['pulses_mean_frame']}")
    # coloured dots by birth period at the end of 2025 (to show whether colours sit on recent births)
    st25 = class_state(N, er, et, ec, 2026.0)
    a25 = (birth <= 2026.0) & (death > 2026.0)
    bp_rows = []
    for lab, lo, hi in (("born to 2011.0 (before 2011)", -np.inf, 2011.0), ("born 2011-2016", 2011.0, 2017.0), ("born 2017-2022", 2017.0, 2023.0),
                        ("born 2023-2025", 2023.0, 2026.0), ("born 2011-2025", 2011.0, 2026.0), ("all", -np.inf, 2026.0)):
        m_ = a25 & (birth > lo) & (birth <= hi)
        col = m_ & (st25 > 0)
        bp_rows.append(dict(birth_period=lab, living_dots=int(m_.sum()), share_of_living_pct=round(100 * m_.sum() / a25.sum(), 2),
                            coloured=int(col.sum()), share_of_coloured_pct=round(100 * col.sum() / (a25 & (st25 > 0)).sum(), 2),
                            coloured_within_pct=round(100 * col.sum() / max(m_.sum(), 1), 2),
                            hybrid=int((m_ & (st25 == 1)).sum()), bev=int((m_ & (st25 == 2)).sum())))
        r = bp_rows[-1]
        say(f"   end of 2025, {lab}: {r['living_dots']:,} living dots ({r['share_of_living_pct']} % of all), {r['coloured']:,} coloured "
            f"({r['share_of_coloured_pct']} % of the coloured; {r['coloured_within_pct']} % of the period's dots)")
    pd.DataFrame(bp_rows).to_csv(HERE / "coloured_by_birth_period_2025_v2.csv", index=False)
    onset = E2[E2.year_end == 2011]
    say(f"   the onset (t = 2012.0): {int((onset.cls == 'hybrid').sum()):,} hybrid and {int((onset.cls == 'bev').sum()):,} bev dots, pulsed by the hold (not by K)")

    sch = EVDIR / "dot_class_events_v2_SCHEMA.txt"
    sch.write_text(f"""dot_class_events_v2.parquet (builder C, phase 2, December 10, 2026; region/enhanced/colour/assign_classes_v2.py;
seed {SEED}). VERSION 2: the dots that change are drawn among ALL living dots of the class in surplus (protocol section
14, point 4); version 1 (dot_class_events.parquet, newborns first) is kept.
The fuel class of the dots of dots_region_r2.parquet (never modified), 2011-2025, by the re-colour-in-place rule of
region/PROTOCOL_region_video_enhanced.md, section 2 (ruled December 10, 2026). A MODEL: which dot carries which class
is drawn at random; only the counts by municipality and year end are fixed: builder F's shares x living dots,
largest remainder (region/enhanced/fuel/fuel_class_by_municipality_2011_2025.csv); a blank share (L'Ile-Dorval every
year, L'Ile-Cadieux 2011-2022) replaced by its pool's pooled shares that year; the island's shares in 2023-2025 refitted
to the published class totals of region 06 and each municipality's dot total (two-margin proportional fitting,
protocol section 1). Municipality of a row: muni_code (ring); 65005 (pool L); 66023 (pool M); pool R by point-in-polygon
with csd_82_32188.parquet, the 1,118 rows inside none of the 15 polygons given to the nearest (at most 122 m).
One row = one change of class of one row (one life of one dot) of dots_region_r2.parquet.
row        int64, the 0-based position of the life in dots_region_r2.parquet
t          float64, the time of the change, in years (the same scale as birth and death); the row has the new class
           from t on (a frame at data time T shows the class of the row's last event with t <= T)
cls        category (other, hybrid, bev): the class taken at t
           other = gasoline, diesel and other (SAAQ codes E, D, P, N, M, T, A, C, S, blank, and fuel not inferred)
           hybrid = hybrid incl. plug-in (H, W); bev = battery-electric (L)
prev_cls   category: the class left at t (auxiliary; « other » for a row's first event)
year_end   int16: the year end Y whose targets called for the change (t in (Y, Y+1]; the onset Y = 2011 at t = 2012.0)
newborn    bool: the row was born in (Y, Y+1] (auxiliary); from 2012 such a row takes its class at birth (t = birth)
A row with no event is « other » all its life; every row is « other » before its first event (no event before
t = 2012.0). Sorted by row, then t. {len(E2):,} events; K = {K} (the pulse ratio of protocol section 3: one pulse for
every K changes to hybrid or bev with t > 2012.0, the K-th, 2K-th, ... in order of (t, row)).
""")
    say(f"   written: {sch}")
    (HERE / "assign_classes_v2_log.txt").write_text("\n".join(LOG) + "\n")
    print(f"run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
