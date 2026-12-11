#!/usr/bin/env python
"""Builder C, phase 2: a RETIREMENT TIME for every dot living at the end of 2025 (region/PROTOCOL_region_video_enhanced.md,
sections 5.3, 6, 13 and 14). The dots file is read, never written; the classes are those of dot_class_events_v2.parquet
(the owner's ruling of section 14). Output: dot_retirements.parquet beside the classes on the Pegasus, its SCHEMA, the
checks and the pulse ratio K' (retirements_by_year_check.csv, retirements_by_class_part.csv,
retirement_pulses_by_year.csv, retirement_drawn_cells.csv, retirements_log.txt).

1. Municipality of each row as in assign_classes_v2.py (and builder L's fleet_2025.py): ring muni_code; pool L = 65005;
   pool M = 66023; pool R by point-in-polygon among the island's 15 other municipalities, the nearest where none.
2. Class of each dot at the end of 2025 (data time 2026.0) from the events of version 2.
3. Age (2025 - model year) and group: within each municipality and class, the dots (in row order) are given the
   items of builder L's fleet_2025_by_municipality.csv (one item a vehicle: group and model year) in a random order,
   WITHOUT replacement. Where the dots of a cell outnumber L's vehicles (the island refit of the classes; L used F's
   shares x dots without it), the extra dots are drawn WITH replacement from the same cell's items; where L's cell is
   empty, from the part's items of that class (reported; none expected). Every cell that differs is reported.
4. Retirement, the POOLED hazards (hazards_by_group_age_2011-2024.csv, the ruled version; ages 40 and over pooled):
   the survival from the end of 2025 to the end of year 2025 + k is S_k = prod_{j=0}^{k-1} (1 - h(group, min(age + j, 40)))
   (builder L's reading: a year's departures use the age at its start, age = year at the start - model year;
   reproduced against L's expected totals, asserted). One uniform draw u in (0, 1] per dot: the dot leaves in the
   first year Y = 2025 + k whose S_k < u, at t uniform in (Y, Y + 1]; past k = 60 every dot is 40 or older, so
   S_{60+m} = S_60 (1 - h40)^m and the year is solved in closed form; where h40 = 0 (automobiles and light trucks) and
   S never falls below u, the dot never leaves: t_leave = inf.
5. Checks and reports: the dots remaining at each year end 2026-2060 against builder L's expected pooled totals
   (fadeout_totals_by_year.csv) and against the expectation of the dots' own draws (the difference = sampling noise,
   with its standard deviation); the year by which nine in ten have left; class and part at 2030, 2035, 2040, 2047;
   the pulse ratio K' (retirements sorted by (t, row); a pulse on the K'-th, 2K'-th, ...; K' the smallest whole number
   such that no frame of 2026-2047 holds more than 40, at 30 frames a year: frame j of year Y = t in (Y + j/30, Y + (j+1)/30]).
Seed 20261210 (a generator of its own, used in a fixed order: the cells in order of (municipality code, class), then u,
then the times).
Run: python region/enhanced/colour/retirements.py     (seconds)
"""
import sys
sys.dont_write_bytecode = True
import time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

HERE = Path(__file__).resolve().parent
REG = HERE.parents[1]
LIFE = REG / "enhanced" / "lifespan"
VALUES = REG / "values" / "region_values_by_year.csv"
CACHE = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
DOTS = CACHE / "region" / "dots_region_r2.parquet"
CSD = CACHE / "region" / "csd_82_32188.parquet"
EVDIR = CACHE / "region_enhanced" / "classes"
EVENTS = EVDIR / "dot_class_events_v2.parquet"
OUTP = EVDIR / "dot_retirements.parquet"
SEED = 20261210
CLS = ["other", "hybrid", "bev"]
GROUPS = ["automobiles and light trucks", "motorcycles and mopeds", "off-road vehicles", "buses, heavy and other"]
MONTREAL, LAVAL = "66023", "65005"
KMAX, POOL = 60, 40
FPS_FADE, MAX_PULSES = 30, 40
TOTAL = 2_577_078
LOG = []


def say(s=""):
    print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    assert cond, msg
    say(f"ASSERT OK: {msg}")


def municipalities(dots, csd):
    codes = sorted(csd.muni_code.astype(str))
    part_of = dict(zip(csd.muni_code.astype(str), csd.part))
    geo = dict(zip(csd.muni_code.astype(str), csd.geometry.values))
    pool = dots.pool.astype(str).to_numpy()
    x, y = dots.x.to_numpy(np.float64), dots.y.to_numpy(np.float64)
    muni = np.where(pool == "C", dots.muni_code.astype(str).to_numpy(), np.where(pool == "M", MONTREAL, np.where(pool == "L", LAVAL, "")))
    r15 = [c for c in codes if part_of[c] == "island" and c != MONTREAL]
    selR = np.flatnonzero(pool == "R")
    lab = np.full(len(selR), -1)
    for i, c in enumerate(r15):
        g = geo[c]; shapely.prepare(g)
        inside = shapely.contains_xy(g, x[selR], y[selR])
        assert not (inside & (lab >= 0)).any()
        lab[inside] = i
    none = lab < 0
    pts = shapely.points(x[selR][none], y[selR][none])
    lab[none] = np.vstack([shapely.distance(geo[c], pts) for c in r15]).argmin(0)
    muni[selR] = np.array(r15)[lab]
    return muni, codes, part_of


def main():
    t0 = time.time()
    say(f"Builder C, retirements.py; seed {SEED}")
    dots = pd.read_parquet(DOTS)
    N = len(dots)
    birth, death = dots.birth.to_numpy(), dots.death.to_numpy()
    csd = gpd.read_parquet(CSD)
    name = dict(zip(csd.muni_code.astype(str), csd.muni_name))
    muni, codes, part_of = municipalities(dots, csd)
    alive = (birth <= 2026.0) & (death > 2026.0)
    ok(int(alive.sum()) == TOTAL and np.isinf(death[alive]).all(),
       f"{TOTAL:,} dots living at the end of 2025, every one with death = inf (still living)")
    # classes at the end of 2025, version 2
    E = pd.read_parquet(EVENTS)
    er, et = E.row.to_numpy(), E.t.to_numpy()
    ec = E.cls.cat.codes.to_numpy().astype(np.int8)
    assert list(E.cls.cat.categories) == CLS and (np.diff(er) >= 0).all()
    sel = et <= 2026.0
    r_, c_ = er[sel], ec[sel]
    last = np.r_[r_[1:] != r_[:-1], True]
    cls = np.zeros(N, dtype=np.int8)
    cls[r_[last]] = c_[last]
    ok(True, f"classes at the end of 2025 from {EVENTS.name}: bev {int((alive & (cls == 2)).sum()):,}, hybrid {int((alive & (cls == 1)).sum()):,}, "
       f"other {int((alive & (cls == 0)).sum()):,}")

    # ---------------- builder L's fleet and hazards
    F = pd.read_csv(LIFE / "fleet_2025_by_municipality.csv", dtype={"muni_code": str})
    ok(int(F.vehicles.sum()) == TOTAL and set(F.group) == set(GROUPS) and set(F.cls) == set(CLS),
       f"fleet_2025_by_municipality.csv: {len(F):,} cells, {int(F.vehicles.sum()):,} vehicles, model years {F.model_year.min()} to {F.model_year.max()}")
    Lm = F.groupby("muni_code").vehicles.sum()
    mine = pd.Series(muni[alive]).value_counts()
    ok(all(int(Lm.get(c, 0)) == int(mine.get(c, 0)) for c in codes),
       "the dots living at the end of 2025 by municipality (this script's assignment) equal builder L's fleet totals by municipality, all 82")
    Hz = pd.read_csv(LIFE / "hazards_by_group_age_2011-2024.csv")
    hz = np.zeros((4, POOL + 2))                      # index age + 1, ages -1 .. 40 (40 = 40+)
    for r in Hz.itertuples():
        hz[GROUPS.index(r.group), int(r.age) + 1] = float(r.hazard)
    ok(len(Hz) == 4 * 42, "hazards_by_group_age_2011-2024.csv: 4 groups x ages -1 to 39 and 40+ (pooled transitions 2011->2024)")
    say("   hazard at 40+: " + ", ".join(f"{g} {hz[i, POOL + 1]:.6f}" for i, g in enumerate(GROUPS)))

    def surv(gi, a25):
        """S_1 .. S_KMAX for a group index and an age at the end of 2025 (vectorized over arrays of equal length)."""
        ages = np.minimum(a25[:, None] + np.arange(KMAX)[None, :], POOL) + 1
        return np.cumprod(1.0 - hz[gi[:, None], ages], axis=1)

    # L's expected totals reproduced from L's own fleet with this reading of the hazards
    Fg = np.array([GROUPS.index(g) for g in F.group]); Fa = 2025 - F.model_year.to_numpy()
    SF = surv(Fg, Fa)
    expL = (F.vehicles.to_numpy()[:, None] * SF).sum(0)
    tot = pd.read_csv(LIFE / "fadeout_totals_by_year.csv").set_index("year")
    yrs = np.arange(2026, 2061)
    dmax = float(np.abs(expL[:len(yrs)] - tot.pooled.loc[yrs].to_numpy()).max())
    ok(dmax < 1e-6, f"this reading of the hazards reproduces builder L's expected pooled totals 2026-2060 from L's fleet (largest difference {dmax:.1e})")

    # ---------------- ages and groups, by municipality and class
    rng = np.random.default_rng(SEED)
    age = np.full(N, -99, dtype=np.int16)
    grp = np.full(N, -1, dtype=np.int8)
    wrep = np.zeros(N, dtype=bool)
    cells = []
    Fk = F.assign(gi=Fg).sort_values(["muni_code", "cls", "gi", "model_year"], kind="stable")
    byc = {k: v for k, v in Fk.groupby(["muni_code", "cls"], sort=False)}
    byp = {k: v for k, v in Fk.assign(part=Fk.muni_code.map(part_of)).groupby(["part", "cls"], sort=False)}
    for c in codes:
        for q, k in enumerate(CLS):
            rows = np.flatnonzero(alive & (muni == c) & (cls == q))
            v = byc.get((c, k))
            nL = 0 if v is None else int(v.vehicles.sum())
            n = len(rows)
            src = "municipality"
            if nL == 0 and n > 0:
                v = byp[(part_of[c], k)]; src = "part (L's cell empty)"
            if v is None or n == 0:
                if nL != n:
                    cells.append(dict(muni_code=c, muni_name=name[c], part=part_of[c], cls=k, dots=n, fleet_L=nL, drawn_with_replacement=0, source=src))
                continue
            items_g = np.repeat(v.gi.to_numpy(), v.vehicles.to_numpy())
            items_a = np.repeat(2025 - v.model_year.to_numpy(), v.vehicles.to_numpy())
            if src == "municipality":
                perm = rng.permutation(len(items_g))
                take = perm[:min(n, len(perm))]
                extra = rng.choice(len(items_g), n - len(take), replace=True) if n > len(take) else np.zeros(0, dtype=np.int64)
            else:
                take = np.zeros(0, dtype=np.int64)
                extra = rng.choice(len(items_g), n, replace=True)
            pick = np.concatenate([take, extra])
            grp[rows] = items_g[pick]; age[rows] = items_a[pick]
            wrep[rows[len(take):]] = True
            if nL != n or src != "municipality":
                cells.append(dict(muni_code=c, muni_name=name[c], part=part_of[c], cls=k, dots=n, fleet_L=nL, drawn_with_replacement=len(extra),
                                  source=src))
    ok((grp[alive] >= 0).all() and (age[alive] >= -1).all() and (grp[~alive] == -1).all(),
       "every dot living at the end of 2025 has a group and an age (-1 or more); no other row has one")
    CD = pd.DataFrame(cells)
    CD.to_csv(HERE / "retirement_drawn_cells.csv", index=False)
    say(f"   cells where the dots differ from builder L's fleet: {len(CD)}; dots drawn with replacement: {int(wrep.sum()):,}; "
        f"L's vehicles not used: {int((CD.fleet_L - CD.dots).clip(lower=0).sum()):,}")
    for r in CD.itertuples():
        say(f"     {r.muni_name} ({r.muni_code}, {r.part}) {r.cls}: dots {r.dots:,}, L's fleet {r.fleet_L:,}, drawn with replacement "
            f"{r.drawn_with_replacement:,}; source {r.source}")
    for gi, g in enumerate(GROUPS):
        assert int((alive & (grp == gi)).sum()) > 0
    say("   the dots by group: " + ", ".join(f"{g} {int((alive & (grp == gi)).sum()):,} (L {int(F[F.group == g].vehicles.sum()):,})"
                                            for gi, g in enumerate(GROUPS)))

    # ---------------- retirement times
    idx = np.flatnonzero(alive)
    u = 1.0 - rng.random(len(idx))                       # (0, 1]
    gI, aI = grp[idx].astype(np.int64), age[idx].astype(np.int64)
    combo = gI * 1000 + (aI + 1)
    uc, inv = np.unique(combo, return_inverse=True)
    Sc = surv(uc // 1000, uc % 1000 - 1)                 # survival curves by (group, age): len(uc) x KMAX
    k = np.zeros(len(idx))
    for j in range(len(uc)):
        w = np.flatnonzero(inv == j)
        first = np.searchsorted(-Sc[j], -u[w], side="right")    # entries with S >= u; the first with S < u is this index
        k[w] = np.where(first < KMAX, first + 1, 0)
    has = k > 0
    h40 = hz[gI, POOL + 1]
    late = ~has
    S60 = Sc[inv, -1]
    m = np.full(len(idx), np.inf)
    pos = late & (h40 > 0)
    m[pos] = np.floor(np.log(u[pos] / S60[pos]) / np.log1p(-h40[pos])) + 1
    k[late] = KMAX + m[late]
    Y = 2025.0 + k
    v = rng.random(len(idx))
    tl = np.where(np.isfinite(Y), Y + 1.0 - v, np.inf)
    t_leave = np.full(N, np.nan)
    t_leave[idx] = tl
    # check the solved years against the survival directly where k <= KMAX, and the closed form beyond
    kk = k[has].astype(int)
    ih = inv[has]
    ok((Sc[ih, kk - 1] < u[has]).all() and ((kk == 1) | (Sc[ih, np.maximum(kk - 2, 0)] >= u[has])).all(),
       f"{int(has.sum()):,} dots leave by 2085 (k <= {KMAX}): in each, the survival falls below u in the year found and not before")
    mm = m[pos]
    ok((S60[pos] * (1 - h40[pos]) ** mm < u[pos]).all() and (S60[pos] * (1 - h40[pos]) ** (mm - 1) >= u[pos]).all(),
       f"{int(pos.sum()):,} dots leave after 2085 (closed form, hazard at 40+ above 0); the year found is the first")
    never = late & (h40 == 0)
    ok(np.isinf(tl[never]).all() and np.isfinite(tl[~never]).all() and ((tl[~never] > Y[~never]) & (tl[~never] <= Y[~never] + 1)).all(),
       f"{int(never.sum()):,} dots never leave (hazard 0 at 40+, survival never below u); every other dot leaves at t in (Y, Y+1] of its year")
    R = pd.DataFrame(dict(row=idx.astype(np.int64), age=age[idx].astype(np.int16),
                          group=pd.Categorical.from_codes(grp[idx], GROUPS), t_leave=tl,
                          cls=pd.Categorical.from_codes(cls[idx], CLS), muni_code=muni[idx], drawn_with_replacement=wrep[idx]))
    R.to_parquet(OUTP, index=False)
    R2 = pd.read_parquet(OUTP)
    ok(len(R2) == TOTAL and (R2.row.to_numpy() == idx).all() and np.array_equal(R2.t_leave.to_numpy(), tl, equal_nan=False),
       f"written and read back: {OUTP} ({len(R2):,} rows, {OUTP.stat().st_size/2**20:.1f} MiB)")
    ok(((R2.t_leave > 2026.0)).all(), "no dot leaves before 2026 (t_leave > 2026.0 for every dot)")

    # ---------------- by year
    yrs = np.arange(2026, 2061)
    rem = np.array([(tl > y + 1.0).sum() for y in yrs])
    cnt = np.bincount(inv, minlength=len(uc)).astype(np.float64)
    expD = (cnt[:, None] * Sc[:, :len(yrs)]).sum(0)
    sd = np.sqrt((cnt[:, None] * Sc[:, :len(yrs)] * (1 - Sc[:, :len(yrs)])).sum(0))
    expL = tot.pooled.loc[yrs].to_numpy()
    ok((np.diff(np.r_[TOTAL, rem]) <= 0).all(), "the dots remaining never rise, 2025-2060")
    YB = pd.DataFrame(dict(year=yrs, dots_remaining=rem, L_expected_pooled=np.round(expL, 1), diff_vs_L=np.round(rem - expL, 1),
                           expected_from_these_dots=np.round(expD, 1), diff_vs_own_expectation=np.round(rem - expD, 1),
                           sampling_sd=np.round(sd, 1), z=np.round((rem - expD) / sd, 2), L_expected_latest5=np.round(tot.latest5.loc[yrs].to_numpy(), 1),
                           pct_of_2025=np.round(100 * rem / TOTAL, 2)))
    YB.to_csv(HERE / "retirements_by_year_check.csv", index=False)
    say("   year end: dots remaining | L's expected (pooled) | difference | expected from these dots' draws | difference (sd)")
    for r in YB.itertuples():
        say(f"     {r.year}: {r.dots_remaining:,} | {r.L_expected_pooled:,.1f} | {r.diff_vs_L:+,.1f} | {r.expected_from_these_dots:,.1f} | "
            f"{r.diff_vs_own_expectation:+,.1f} ({r.sampling_sd:,.1f}; z {r.z:+.2f}) | {r.pct_of_2025} % of 2025")
    nine = int(yrs[np.argmax(rem <= 0.1 * TOTAL)])
    nineL = int(yrs[np.argmax(expL <= 0.1 * TOTAL)])
    say(f"   nine in ten have left by the end of {nine} (dots: {int(rem[yrs == nine][0]):,} remaining, {100*rem[yrs == nine][0]/TOTAL:.2f} %; "
        f"the end of {nine-1}: {int(rem[yrs == nine-1][0]):,}); builder L's expected value: {nineL} ({expL[yrs == nineL][0]:,.1f})")
    ok(nineL == 2047, "builder L's expected values: nine in ten have left by the end of 2047")
    say(f"   (the dots: by the end of {nine}{', the same year' if nine == nineL else ', NOT the same year as L'})")
    say(f"   never leave: {int(never.sum()):,} dots ({100*never.sum()/TOTAL:.2f} %), all automobiles and light trucks; "
        f"leave after 2060: {int((tl > 2061.0).sum()):,} (the never included)")

    # by class and part
    part = np.array([part_of[c] for c in muni[idx]])
    rows = []
    for yy in (2030, 2035, 2040, 2047):
        live = tl > yy + 1.0
        for p in ("island", "laval", "ring", "the 82"):
            mp = np.ones(len(idx), bool) if p == "the 82" else (part == p)
            for q, k_ in enumerate(CLS):
                base = int((mp & (cls[idx] == q)).sum())
                now = int((mp & live & (cls[idx] == q)).sum())
                rows.append(dict(year_end=yy, part=p, cls=k_, dots_2025=base, remaining=now, remaining_pct_of_2025=round(100 * now / max(base, 1), 2),
                                 share_of_part_remaining_pct=round(100 * now / max(int((mp & live).sum()), 1), 2)))
    BC = pd.DataFrame(rows)
    BC.to_csv(HERE / "retirements_by_class_part.csv", index=False)
    say("   remaining by class (% of the 2025 class; share of the remaining), the 82:")
    for yy in (2025, 2030, 2035, 2040, 2047):
        if yy == 2025:
            say(f"     2025: bev {int((cls[idx] == 2).sum()):,}, hybrid {int((cls[idx] == 1).sum()):,}, other {int((cls[idx] == 0).sum()):,} "
                f"(not navy {100*(cls[idx] > 0).mean():.2f} %)")
            continue
        b = BC[(BC.year_end == yy) & (BC.part == "the 82")].set_index("cls")
        say(f"     {yy}: " + "; ".join(f"{k_} {b.remaining[k_]:,} ({b.remaining_pct_of_2025[k_]} %; {b.share_of_part_remaining_pct[k_]} %)" for k_ in CLS))
    for yy in (2030, 2035, 2040, 2047):
        b = BC[(BC.year_end == yy) & (BC.part != "the 82")]
        say(f"     {yy} by part: " + "; ".join(f"{p} " + "/".join(f"{int(b[(b.part == p) & (b.cls == k_)].remaining.iloc[0]):,}" for k_ in ("bev", "hybrid", "other"))
                                             for p in ("island", "laval", "ring")) + " (bev/hybrid/other)")

    # ---------------- K' for the retirements, 30 frames a year
    fin = np.isfinite(tl)
    order = np.lexsort((idx[fin], tl[fin]))
    tz, cz = tl[fin][order], cls[idx][fin][order]
    fr = np.ceil(tz * FPS_FADE - 1e-9).astype(np.int64)
    lo, hi = 2026 * FPS_FADE + 1, 2048 * FPS_FADE           # frames of 2026-2047
    infr = (fr >= lo) & (fr <= hi)
    rank = np.arange(1, len(tz) + 1)
    Kp = 1
    while True:
        p_ = (rank % Kp) == 0
        per = np.bincount(fr[p_ & infr] - lo, minlength=hi - lo + 1)
        if per.max() <= MAX_PULSES:
            break
        Kp += 1
    p_ = (rank % Kp) == 0
    per = np.bincount(fr[p_ & infr] - lo, minlength=hi - lo + 1)
    perm1 = np.bincount(fr[((rank % max(Kp - 1, 1)) == 0) & infr] - lo, minlength=hi - lo + 1)
    bf = int(np.argmax(per))
    say(f"   K' = {Kp}: one pulse for every {Kp} retirements (the {Kp}-th, {2*Kp}-th, ... in order of (t, row)); busiest frame of 2026-2047: "
        f"{per.max()} pulses (frame {bf % FPS_FADE + 1} of {2026 + bf // FPS_FADE}); with K' - 1 = {Kp-1}: {perm1.max()}; "
        f"retirements in the busiest frame: {int(np.bincount(fr[infr] - lo).max()):,}")
    pr = []
    for yy in range(2026, 2048):
        m_ = (fr - 1) // FPS_FADE == yy
        pf = per[(yy - 2026) * FPS_FADE:(yy - 2025) * FPS_FADE]
        pr.append(dict(year=yy, retirements=int(m_.sum()), pulses=int((m_ & p_).sum()),
                       **{f"pulses_{k_}": int((m_ & p_ & (cz == q)).sum()) for q, k_ in enumerate(CLS)},
                       pulses_min_frame=int(pf.min()), pulses_max_frame=int(pf.max()), pulses_mean_frame=round(float(pf.mean()), 2), K_prime=Kp))
        r = pr[-1]
        say(f"     {yy}: retirements {r['retirements']:,}; pulses {r['pulses']:,} (other {r['pulses_other']}, hybrid {r['pulses_hybrid']}, bev {r['pulses_bev']}); "
            f"a frame {r['pulses_min_frame']}-{r['pulses_max_frame']}, mean {r['pulses_mean_frame']}")
    pd.DataFrame(pr).to_csv(HERE / "retirement_pulses_by_year.csv", index=False)

    sch = EVDIR / "dot_retirements_SCHEMA.txt"
    sch.write_text(f"""dot_retirements.parquet (builder C, phase 2, December 10, 2026; region/enhanced/colour/retirements.py; seed {SEED})
A MODEL of the fade-out (protocol sections 5.3, 6, 13 and 14): for each dot of dots_region_r2.parquet (never modified)
living at the end of 2025 (birth <= 2026.0 < death; all have death = inf there), an age and a group drawn from builder
L's fleet_2025_by_municipality.csv within its municipality and its class (class: dot_class_events_v2.parquet at
t = 2026.0), without replacement ({int(wrep.sum()):,} dots, where the cell's dots outnumber L's vehicles, with replacement:
retirement_drawn_cells.csv), and a time of leaving the register from the POOLED hazards
(enhanced/lifespan/hazards_by_group_age_2011-2024.csv; ages 40+ pooled). Not a forecast of the fleet: a model of how long
the vehicles registered at the end of 2025 would stay registered if no vehicle were added.
row        int64, the 0-based position of the life in dots_region_r2.parquet ({TOTAL:,} rows, sorted by row)
age        int16, 2025 - model year (-1 = model year 2026)
group      category: {", ".join(GROUPS)}
t_leave    float64, the time the dot leaves, in years (the dots' time scale): leaving in year Y means t in (Y, Y+1], so the dot
           is gone at the end of Y (data time Y + 1); inf = never leaves (automobiles and light trucks whose survival from
           2025 never falls below their draw: the hazard at 40+ is 0). A dot is living at the end of year Y >= 2025 when
           t_leave > Y + 1. No dot leaves before 2026.0.
cls        category (other, hybrid, bev), auxiliary: the dot's class at the end of 2025 (version 2), kept through the fade-out
muni_code  str, auxiliary: the municipality used for the draw
drawn_with_replacement  bool, auxiliary: the dot's age and group were drawn with replacement (see above)
Survival from the end of 2025 to the end of 2025 + k: prod over j < k of (1 - h(group, min(age + j, 40))); one uniform
draw u in (0, 1] per dot; the dot leaves in the first year whose survival falls below u, at a uniform time inside it.
Remaining at the end of 2047: {int(rem[yrs == 2047][0]):,} (nine in ten have left); never leave: {int(never.sum()):,}.
K' = {Kp}: one retirement pulse for every {Kp} retirements in order of (t_leave, row) (30 frames a year; at most 40 a frame
in 2026-2047).
""")
    say(f"   written: {sch}")
    (HERE / "retirements_log.txt").write_text("\n".join(LOG) + "\n")
    print(f"run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
