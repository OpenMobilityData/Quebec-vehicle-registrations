#!/usr/bin/env python
"""Builder E: the owner's AGE-40 RULE applied to the fade-out of the enhanced region video
(region/PROTOCOL_region_video_enhanced.md, section 18, « Let's go with the age limit of 40 »).

A MODEL of how long the vehicles registered at the end of 2025 would stay registered if no vehicle were added, with
vehicles leaving the picture at 40 years of age: not a forecast of the fleet.

Inputs (read, never written):
  - dot_retirements.parquet (builder C, phase 2): one row per dot living at the end of 2025 (2,577,078), with age
    (2025 - model year; -1 = model year 2026), group, t_leave (leaving in year Y means t in (Y, Y+1]; inf = never), cls,
    muni_code. t_leave is used UNCHANGED.
  - builder L's fleet_2025_by_municipality.csv (Pegasus copy; identical to the copy in enhanced/lifespan/),
    hazards_by_group_age_2011-2024.csv (pooled) and hazards_by_group_age_2019-2024.csv (latest5),
    fadeout_totals_by_year.csv (L's expected totals WITHOUT the age rule, 2025-2060).

The rule. A dot of age a at the end of 2025 is in the picture at the end of year Y (data time Y + 1) when
t_leave > Y + 1 AND a + (Y - 2025) < 40.
  - a <= 39: the dot reaches 40 during year Y40 = 2065 - a (gone at the end of Y40). Its age-40 time t_age40 is drawn
    uniformly in (Y40, Y40 + 1]: one generator np.random.default_rng(20261210), ONE draw v = rng.random() in [0, 1) for
    EVERY dot with a <= 39, in row order (whether or not the model retires the dot earlier, so the draws do not depend
    on t_leave), t_age40 = Y40 + 1 - v. t_exit = min(t_leave, t_age40); reason = "model" where t_leave <= t_age40
    (t_exit = t_leave, unchanged), else "age40".
  - a >= 40: t_exit = 2026.0 exactly, reason = "age40_at_start" (the renderer spreads them over the fade-out's opening
    hold). By the convention above they leave « in year 2025 » (2026.0 lies in (2025, 2026]): they are not in the
    picture at the end of 2025 under the rule.

Outputs:
  - Pegasus: classes/dot_exits_age40.parquet (+ dot_exits_age40_SCHEMA.txt): row, t_exit, reason, cls, age, group,
    muni_code; 2,577,078 rows sorted by row.
  - here: exits_by_year.csv, expected_lines.csv, pulse_ratio.csv, age40_log.txt, E_report.md (written by hand from
    the log).
Run: python region/enhanced/age40/age40_exits.py     (seconds)
"""
import sys
sys.dont_write_bytecode = True
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIFE = HERE.parent / "lifespan"
CACHE = Path("VLR_CACHE/region_enhanced")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
RETIRE = CACHE / "classes" / "dot_retirements.parquet"
FLEET = CACHE / "lifespan" / "fleet_2025_by_municipality.csv"
FLEET_REPO = LIFE / "fleet_2025_by_municipality.csv"
TOTALS = LIFE / "fadeout_totals_by_year.csv"
HAZ = {"pooled": LIFE / "hazards_by_group_age_2011-2024.csv", "latest5": LIFE / "hazards_by_group_age_2019-2024.csv"}
OUTP = CACHE / "classes" / "dot_exits_age40.parquet"
OUTS = CACHE / "classes" / "dot_exits_age40_SCHEMA.txt"
SEED = 20261210
TOTAL = 2_577_078
AGE_LIMIT = 40
POOL = 40                      # hazard tables: ages -1 to 39 and 40+ (age 40 = 40 and over)
START = 2026.0                 # data time of the end of 2025 = start of the fade-out
YEARS = np.arange(2025, 2067)  # year ends 2025 ... 2066
MAX_PULSES = 40
PACES = {"a_30fps": 30, "b_15fps": 15}
GROUPS = ["automobiles and light trucks", "motorcycles and mopeds", "off-road vehicles", "buses, heavy and other"]
CLS = ["other", "hybrid", "bev"]
REASONS = ["model", "age40", "age40_at_start"]
LOG = []


def say(s=""):
    print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    if not cond:
        say(f"ASSERT FAIL: {msg}")
        (HERE / "age40_log.txt").write_text("\n".join(LOG) + "\n")
        raise SystemExit(1)
    say(f"ASSERT OK: {msg}")


def now():
    return subprocess.run(["date"], capture_output=True, text=True).stdout.strip()


def hazard_array(path):
    """(4 groups) x (ages -1..40) array of hazards; index age + 1."""
    H = pd.read_csv(path)
    arr = np.full((len(GROUPS), POOL + 2), np.nan)
    for r in H.itertuples():
        arr[GROUPS.index(r.group), int(r.age) + 1] = float(r.hazard)
    ok(np.isfinite(arr).all() and len(H) == len(GROUPS) * (POOL + 2),
       f"{path.name}: 4 groups x ages -1 to 39 and 40+ ({len(H)} rows), every hazard present")
    return arr


def survival(hz, g, a, nk, rule):
    """S[i, k] = survival from the end of 2025 to the end of 2025 + k, k = 0 .. nk-1, for groups g and ages a (arrays).
    S_k = prod_{j<k} (1 - h(g, min(a + j, 40))); with rule, multiplied by the indicator a + k < 40."""
    g = np.asarray(g, dtype=np.int64)
    a = np.asarray(a, dtype=np.int64)
    S = np.ones((len(g), nk))
    for k in range(1, nk):
        ages = np.minimum(a + (k - 1), POOL)
        S[:, k] = S[:, k - 1] * (1.0 - hz[g, ages + 1])
    if rule:
        S = S * ((a[:, None] + np.arange(nk)[None, :]) < AGE_LIMIT)
    return S


def main():
    say(f"Builder E, age-40 rule (protocol section 18). Started: {now()}")
    say(f"python {sys.version.split()[0]}, numpy {np.__version__}, pandas {pd.__version__}")

    # ---------------- inputs
    R = pd.read_parquet(RETIRE)
    N = len(R)
    ok(N == TOTAL, f"dot_retirements.parquet: {N:,} rows (the dots living at the end of 2025)")
    ok(R.row.is_monotonic_increasing and R.row.is_unique, "dot_retirements rows sorted by row, no row twice")
    row = R.row.to_numpy()
    a = R.age.to_numpy().astype(np.int64)
    tl = R.t_leave.to_numpy()
    ok(np.all(tl > START) and not np.isnan(tl).any(), "every t_leave > 2026.0 (no dot leaves before the fade-out), none missing")
    gi = R.group.cat.codes.to_numpy().astype(np.int64)
    ok(list(R.group.cat.categories) == GROUPS and list(R.cls.cat.categories) == CLS and (gi >= 0).all(),
       "groups and classes as in builder C's schema")
    ci = R.cls.cat.codes.to_numpy().astype(np.int64)
    say(f"   ages at the end of 2025: {a.min()} to {a.max()}; aged 40 or more: {(a >= 40).sum():,}; aged -1: {(a == -1).sum():,}; "
        f"never retired by the model (t_leave = inf): {np.isinf(tl).sum():,}")

    # ---------------- the rule: t_exit and reason
    n40 = int((a >= AGE_LIMIT).sum())
    young = a <= AGE_LIMIT - 1
    Y40 = np.where(young, 2065 - a, -1)
    rng = np.random.default_rng(SEED)
    v = rng.random(int(young.sum()))                      # [0, 1), one per dot with a <= 39, in row order
    t_age40 = np.full(N, np.nan)
    t_age40[young] = Y40[young] + 1.0 - v                 # (Y40, Y40 + 1]
    say(f"   draws: np.random.default_rng({SEED}).random({int(young.sum()):,}), one for each dot aged 39 or less at the end of 2025, "
        f"in row order; t_age40 = Y40 + 1 - v, Y40 = 2065 - age")
    ok(((t_age40[young] > Y40[young]) & (t_age40[young] <= Y40[young] + 1)).all(),
       "every age-40 time lies in (Y40, Y40 + 1], Y40 = 2065 - age")

    t_exit = np.empty(N)
    reason = np.empty(N, dtype=np.int8)
    old = ~young
    t_exit[old] = START
    reason[old] = 2
    by_model = young & (tl <= t_age40)
    by_age = young & ~by_model
    t_exit[by_model] = tl[by_model]
    reason[by_model] = 0
    t_exit[by_age] = t_age40[by_age]
    reason[by_age] = 1
    ok(int((reason == 2).sum()) == n40, f"age40_at_start count = dots aged 40 or more at the end of 2025 = {n40:,}"
       + (" (14,568, as expected)" if n40 == 14_568 else f" (NOT the expected 14,568)"))
    ok(np.all(t_exit <= tl), "t_exit <= t_leave for every dot (the model's time is never delayed)")
    ok(np.all(t_exit[reason != 2] > START) and np.all(t_exit[reason == 2] == START),
       "t_exit > 2026.0 for every dot except reason age40_at_start, whose t_exit = 2026.0 exactly")
    ok(np.all(np.isfinite(t_exit)) and t_exit.max() <= 2067.0, f"every t_exit finite, the latest {t_exit.max():.6f} <= 2067.0")
    ok(np.array_equal(t_exit[by_model], tl[by_model]), "reason model: t_exit = t_leave (unchanged)")
    ok(np.all(tl[by_age] > Y40[by_age]) and np.all(t_exit[by_age] < tl[by_age]),
       "reason age40: the model had not retired the dot by the end of Y40 - 1 (t_leave > Y40) and retires it later or never")
    same_year = young & np.isfinite(tl) & (np.ceil(tl) - 1 == Y40)    # t_leave in (Y40, Y40 + 1]
    say(f"   dots whose model year of leaving IS their age-40 year (t_leave in (Y40, Y40+1]): {int(same_year.sum()):,}; "
        f"of them reason model (t_leave earlier) {int((same_year & by_model).sum()):,}, age40 {int((same_year & by_age).sum()):,}")
    say(f"   reasons: model {int(by_model.sum()):,}; age40 {int(by_age.sum()):,}; age40_at_start {n40:,}")
    say(f"   dots the model never retires (t_leave = inf), now leaving by age: {int((np.isinf(tl) & by_age).sum()):,} "
        f"(+ {int((np.isinf(tl) & old).sum()):,} of them aged 40+ at the start)")

    # ---------------- remaining by year: from t_exit, and directly from the rule
    say("")
    say("Remaining in the picture at each year end (t_exit > Y + 1) against the rule as written (t_leave > Y + 1 and a + (Y - 2025) < 40):")
    rem = np.array([(t_exit > y + 1.0).sum() for y in YEARS])
    direct = np.array([((tl > y + 1.0) & (a + (y - 2025) < AGE_LIMIT)).sum() for y in YEARS])
    ok(np.array_equal(rem, direct), "remaining from t_exit = remaining from the rule as written, every year end 2025-2066")
    ok((np.diff(np.r_[TOTAL, rem]) <= 0).all(), "remaining never rises")
    ok(rem[YEARS == 2066][0] == 0, "no dot in the picture at the end of 2066")
    r65 = (t_exit > 2066.0)
    a1 = int(((a == -1) & (tl > 2066.0)).sum())
    ok(int(r65.sum()) == a1 and np.all(a[r65] == -1),
       f"at the end of 2065 the remaining are exactly the dots aged -1 not yet retired by the model: {a1:,}"
       + (" (996, as expected)" if a1 == 996 else " (NOT the expected 996)"))
    proto = {2030: 1_684_567, 2040: 476_353, 2047: 181_215, 2060: 33_917}
    ok(all(int(rem[YEARS == y][0]) == n for y, n in proto.items()),
       "remaining at the ends of 2030, 2040, 2047, 2060 = the figures of protocol section 18 (1,684,567; 476,353; 181,215; 33,917)")

    # ---------------- exits_by_year.csv
    rows = []
    prev = TOTAL
    for y, r_ in zip(YEARS, rem):
        m = (t_exit > y) & (t_exit <= y + 1.0)
        live = t_exit > y + 1.0
        d = dict(year=int(y), remaining_at_start=int(prev),
                 leaving_model=int((m & (reason == 0)).sum()), leaving_age40=int((m & (reason == 1)).sum()),
                 leaving_age40_at_start=int((m & (reason == 2)).sum()))
        d["leaving_total"] = d["leaving_model"] + d["leaving_age40"] + d["leaving_age40_at_start"]
        d["remaining"] = int(r_)
        for q, c in enumerate(CLS):
            d[f"remaining_{c}"] = int((live & (ci == q)).sum())
        d["share_remaining_pct"] = round(100.0 * r_ / TOTAL, 4)
        d["share_left_pct"] = round(100.0 * (TOTAL - r_) / TOTAL, 4)
        rows.append(d)
        prev = int(r_)
    EB = pd.DataFrame(rows)
    ok(((EB.remaining_at_start - EB.leaving_total) == EB.remaining).all()
       and (EB.remaining_other + EB.remaining_hybrid + EB.remaining_bev == EB.remaining).all()
       and EB.leaving_total.sum() == TOTAL,
       "exits by year: start - leaving = remaining every year; classes add to the remaining; all 2,577,078 leave by the end of 2066")
    ok(int(EB.leaving_age40_at_start.sum()) == n40 and int(EB[EB.year == 2025].leaving_age40_at_start.iloc[0]) == n40
       and int(EB[EB.year == 2025].leaving_age40.iloc[0]) == 0 and int(EB[EB.year == 2025].leaving_model.iloc[0]) == 0,
       "year 2025 row: only the age40_at_start dots leave (at t = 2026.0)")
    EB.to_csv(HERE / "exits_by_year.csv", index=False)
    say("   year | at start | model | age 40 | 40+ at start | remaining | other / hybrid / bev | % of 2,577,078")
    for r in EB.itertuples():
        say(f"     {r.year}: {r.remaining_at_start:,} | {r.leaving_model:,} | {r.leaving_age40:,} | {r.leaving_age40_at_start:,} | "
            f"{r.remaining:,} | {r.remaining_other:,} / {r.remaining_hybrid:,} / {r.remaining_bev:,} | {r.share_remaining_pct:.2f} %")
    nine = int(EB.year[EB.remaining <= 0.1 * TOTAL].iloc[0])
    say(f"   nine in ten of the 2,577,078 have left (dots) by the end of {nine} "
        f"({int(EB[EB.year == nine].remaining.iloc[0]):,} remaining; end of {nine - 1}: {int(EB[EB.year == nine - 1].remaining.iloc[0]):,})")
    say(f"   the 40+ at the start by class: " + ", ".join(f"{c} {int(((reason == 2) & (ci == q)).sum()):,}" for q, c in enumerate(CLS))
        + "; by group: " + ", ".join(f"{g} {int(((reason == 2) & (gi == q)).sum()):,}" for q, g in enumerate(GROUPS)))

    # ---------------- parquet
    out = pd.DataFrame(dict(row=row, t_exit=t_exit,
                            reason=pd.Categorical.from_codes(reason, REASONS),
                            cls=R.cls.values, age=R.age.values, group=R.group.values, muni_code=R.muni_code.values))
    out.to_parquet(OUTP, index=False)
    B = pd.read_parquet(OUTP)
    ok(len(B) == TOTAL and np.array_equal(B.row.to_numpy(), row) and np.array_equal(B.t_exit.to_numpy(), t_exit)
       and np.array_equal(B.reason.cat.codes.to_numpy(), reason) and list(B.reason.cat.categories) == REASONS
       and B.cls.equals(R.cls) and B.age.equals(R.age) and B.group.equals(R.group)
       and np.array_equal(B.muni_code.to_numpy(), R.muni_code.to_numpy()),
       f"written and read back: {OUTP} ({len(B):,} rows, {OUTP.stat().st_size / 2**20:.1f} MiB); columns as in dot_retirements")
    OUTS.write_text(f"""dot_exits_age40.parquet (builder E, December 10, 2026; region/enhanced/age40/age40_exits.py; seed {SEED})
The fade-out under the owner's AGE-40 RULE (region/PROTOCOL_region_video_enhanced.md, section 18: « Let's go with the
age limit of 40 »). A MODEL of how long the vehicles registered at the end of 2025 would stay registered if no vehicle
were added, vehicles leaving the picture at 40 years of age: not a forecast of the fleet.
Built from dot_retirements.parquet (builder C, phase 2; read, never written): t_leave is used UNCHANGED.
A dot of age a at the end of 2025 is in the picture at the end of year Y (data time Y + 1) when t_leave > Y + 1 AND
a + (Y - 2025) < 40; equivalently when t_exit > Y + 1 (asserted for every year end 2025-2066).
row        int64, the 0-based position of the life in dots_region_r2.parquet (as in dot_retirements; {TOTAL:,} rows, sorted by row)
t_exit     float64, the time the dot leaves the PICTURE, in years (the dots' time scale): leaving in year Y means t in
           (Y, Y+1], gone at the end of Y (data time Y + 1). t_exit = min(t_leave, t_age40) for a <= 39, where t_age40 is
           drawn uniformly in (Y40, Y40 + 1], Y40 = 2065 - a (np.random.default_rng({SEED}).random(n), one draw for every
           dot with a <= 39, in row order, t_age40 = Y40 + 1 - v); t_exit = 2026.0 exactly for a >= 40. Never inf;
           t_exit <= t_leave; the latest is in (2066, 2067]: no dot is in the picture at the end of 2066.
reason     category (model, age40, age40_at_start): model = the model retires the dot first (t_exit = t_leave);
           age40 = the dot reaches 40 years of age first (age = year - model year); age40_at_start = aged 40 or more at
           the end of 2025 ({n40:,} dots): t_exit = 2026.0 exactly, to be spread by the renderer over the fade-out's opening
           hold (by the time convention they leave « in year 2025 », so they are not counted in the picture at the end of
           2025 under the rule).
cls        category (other, hybrid, bev): as in dot_retirements (the class at the end of 2025, version 2, kept through the fade-out)
age        int16: as in dot_retirements (2025 - model year; -1 = model year 2026)
group      category: as in dot_retirements
muni_code  str: as in dot_retirements
Counts: model {int(by_model.sum()):,}; age40 {int(by_age.sum()):,}; age40_at_start {n40:,}. Remaining at the end of 2047:
{int(rem[YEARS == 2047][0]):,}; at the end of 2065: {int(rem[YEARS == 2065][0]):,} (all aged -1 at the end of 2025); at the end of 2066: 0.
Pulse ratios (in order of (t_exit, row), age40_at_start left out): see region/enhanced/age40/pulse_ratio.csv.
""")
    say(f"   schema written: {OUTS}")

    # ---------------- expected lines (builder L's fleet table)
    say("")
    say("Expected lines from builder L's 2025 fleet table:")
    F = pd.read_csv(FLEET, dtype={"muni_code": str})
    ok(FLEET.read_bytes() == FLEET_REPO.read_bytes(), "the Pegasus fleet table is byte-identical to enhanced/lifespan/fleet_2025_by_municipality.csv")
    ok(int(F.vehicles.sum()) == TOTAL, f"fleet table: {int(F.vehicles.sum()):,} vehicles")
    F["age"] = 2025 - F.model_year
    F["g"] = F.group.map({g: q for q, g in enumerate(GROUPS)})
    ok(F.g.notna().all(), "every fleet group is one of the four")
    FA = F.groupby(["g", "age"]).vehicles.sum().reset_index()
    ok(int(F[F.age >= AGE_LIMIT].vehicles.sum()) == n40, f"fleet table: aged 40 or more = {int(F[F.age >= AGE_LIMIT].vehicles.sum()):,} = the dots' count")
    nk = len(YEARS)
    hz = {ver: hazard_array(p) for ver, p in HAZ.items()}
    E = {"year": YEARS}
    for ver in ("pooled", "latest5"):
        for rule in (True, False):
            S = survival(hz[ver], FA.g.to_numpy(), FA.age.to_numpy(), nk, rule)
            E[f"{ver}_{'age40' if rule else 'no_rule'}"] = (FA.vehicles.to_numpy()[:, None] * S).sum(0)
    EL = pd.DataFrame(E)
    Lt = pd.read_csv(TOTALS)
    cmp = EL.merge(Lt, on="year", how="inner")
    ok(len(cmp) == 36 and cmp.year.min() == 2025 and cmp.year.max() == 2060, "L's totals cover the year ends 2025-2060")
    rp = (np.abs(cmp.pooled_no_rule - cmp.pooled) / cmp.pooled).max()
    rl = (np.abs(cmp.latest5_no_rule - cmp.latest5) / cmp.latest5).max()
    ok(rp <= 1e-6 and rl <= 1e-6,
       f"WITHOUT the indicator the expected values reproduce L's fadeout_totals_by_year.csv, 2025-2060: max relative difference "
       f"pooled {rp:.2e}, latest5 {rl:.2e} (<= 1e-6)")
    # the dots, by their own age and group
    DA = pd.DataFrame(dict(g=gi, age=a)).value_counts().rename("n").reset_index()
    Sd = survival(hz["pooled"], DA.g.to_numpy(), DA.age.to_numpy(), nk, True)
    nd = DA.n.to_numpy()[:, None]
    exp_d = (nd * Sd).sum(0)
    sd = np.sqrt((nd * Sd * (1.0 - Sd)).sum(0))
    diff = rem - EL.pooled_age40.to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(sd > 0, diff / sd, np.nan)
        z_own = np.where(sd > 0, (rem - exp_d) / sd, np.nan)
    zero_sd = sd == 0
    ok(np.all(np.abs(diff[zero_sd]) < 1e-6),
       f"where the sd is 0 (year ends {', '.join(str(y) for y in YEARS[zero_sd])}: nothing random) the dots equal the expected value exactly")
    ok(np.all(np.abs(z[~zero_sd]) <= 3.5),
       f"the dots remaining under the rule lie within 3.5 sd of the pooled expected under the rule, every year end 2026-2065 "
       f"(largest |z| {np.nanmax(np.abs(z)):.2f} at the end of {int(YEARS[np.nanargmax(np.abs(z))])})")
    EL["dots_remaining"] = rem
    EL["dots_minus_pooled_age40"] = np.round(diff, 3)
    EL["sampling_sd"] = np.round(sd, 3)
    EL["z"] = np.round(z, 3)
    EL["expected_from_these_dots_pooled_age40"] = np.round(exp_d, 3)
    EL["z_vs_own_expectation"] = np.round(z_own, 3)
    EL = EL.merge(Lt.rename(columns={"pooled": "L_pooled_no_rule", "latest5": "L_latest5_no_rule"}), on="year", how="left")
    for c in ("pooled_age40", "latest5_age40", "pooled_no_rule", "latest5_no_rule"):
        EL[f"{c}_pct"] = np.round(100.0 * EL[c] / TOTAL, 4)
    EL = EL[["year", "pooled_age40", "latest5_age40", "pooled_age40_pct", "latest5_age40_pct",
             "pooled_no_rule", "latest5_no_rule", "pooled_no_rule_pct", "latest5_no_rule_pct", "L_pooled_no_rule", "L_latest5_no_rule",
             "dots_remaining", "dots_minus_pooled_age40", "sampling_sd", "z", "expected_from_these_dots_pooled_age40", "z_vs_own_expectation"]]
    EL.to_csv(HERE / "expected_lines.csv", index=False, float_format="%.6f")
    say("   year | pooled, age rule | latest5, age rule | dots | z | (pooled, no rule)")
    for r in EL.itertuples():
        say(f"     {r.year}: {r.pooled_age40:,.1f} | {r.latest5_age40:,.1f} | {r.dots_remaining:,} | "
            f"{'—' if np.isnan(r.z) else f'{r.z:+.2f}'} | ({r.pooled_no_rule:,.1f})")
    nineE = int(EL.year[EL.pooled_age40 <= 0.1 * TOTAL].iloc[0])
    nineE5 = int(EL.year[EL.latest5_age40 <= 0.1 * TOTAL].iloc[0])
    say(f"   nine in ten have left (expected, pooled, age rule) by the end of {nineE} "
        f"({EL[EL.year == nineE].pooled_age40.iloc[0]:,.1f}; end of {nineE - 1}: {EL[EL.year == nineE - 1].pooled_age40.iloc[0]:,.1f}); "
        f"latest5: by the end of {nineE5} ({EL[EL.year == nineE5].latest5_age40.iloc[0]:,.1f})")
    ok(nine <= 2047 and nineE <= 2047, f"nine in ten have left by 2047 or earlier: dots {nine}, expected pooled {nineE}")
    ok(abs(EL[EL.year == 2066].pooled_age40.iloc[0]) < 1e-9 and abs(EL[EL.year == 2066].latest5_age40.iloc[0]) < 1e-9,
       "both expected lines are 0 at the end of 2066")

    # ---------------- pulse ratio K'
    say("")
    say("Pulse ratio K' (exits in order of (t_exit, row), age40_at_start left out; a pulse on the K'-th, 2K'-th, ... exit):")
    keep = reason != 2
    order = np.lexsort((row[keep], t_exit[keep]))
    te = t_exit[keep][order]
    re_ = reason[keep][order]
    ce = ci[keep][order]
    rank = np.arange(1, len(te) + 1)
    ok(len(te) == TOTAL - n40, f"{len(te):,} exits after the start (2,577,078 - {n40:,})")
    nyears = 2067 - 2026
    PR = []
    summ = {}
    for pace, fps in PACES.items():
        fr = np.ceil((te - START) * fps).astype(np.int64) - 1
        fr = np.maximum(fr, 0)
        nfr = nyears * fps
        ok(fr.min() >= 0 and fr.max() <= nfr - 1, f"pace {pace}: frames 0 to {fr.max()} within the fade-out's {nfr} frames (2026.0 to 2067.0)")
        eps = np.abs((te - START) * fps - np.round((te - START) * fps))
        say(f"   pace {pace}: exits within 1e-9 of a frame boundary: {int((eps < 1e-9).sum())}")
        ex_fr = np.bincount(fr, minlength=nfr)
        Kp = 1
        while True:
            per = np.bincount(fr[(rank % Kp) == 0], minlength=nfr)
            if per.max() <= MAX_PULSES:
                break
            Kp += 1
        per = np.bincount(fr[(rank % Kp) == 0], minlength=nfr)
        prev = np.bincount(fr[(rank % (Kp - 1)) == 0], minlength=nfr) if Kp > 1 else per
        ok(per.max() <= MAX_PULSES and (Kp == 1 or prev.max() > MAX_PULSES),
           f"pace {pace} ({fps} frames a year): K' = {Kp} is the smallest whole number keeping every frame at {MAX_PULSES} pulses or fewer "
           f"(busiest {per.max()}; with K' - 1 = {Kp - 1}: {prev.max()})")
        later = [k for k in range(Kp, Kp + 201) if np.bincount(fr[(rank % k) == 0], minlength=nfr).max() > MAX_PULSES]
        say(f"   pace {pace}: every K' from {Kp} to {Kp + 200} also keeps every frame at {MAX_PULSES} or fewer: {'yes' if not later else 'NO: ' + str(later[:10])}")
        p_ = (rank % Kp) == 0
        summ[pace] = dict(fps=fps, K=Kp, busiest=int(per.max()), prevmax=int(prev.max()), pulses=int(p_.sum()),
                          ex_max=int(ex_fr.max()), later_ok=not later)
        PR.append(dict(kind="summary", pace=pace, frames_per_year=fps, K_prime=Kp, frames=nfr, exits=int(len(te)),
                       pulses=int(p_.sum()), pulses_max_frame=int(per.max()), pulses_max_frame_with_K_prime_minus_1=int(prev.max()),
                       exits_max_frame=int(ex_fr.max()), every_larger_K_prime_to_plus_200_ok=not later))
        top = np.argsort(-per, kind="stable")[:10]
        for i, f in enumerate(top, 1):
            PR.append(dict(kind="busiest_frame", pace=pace, frames_per_year=fps, K_prime=Kp, rank=i, frame=int(f),
                           year=2026 + int(f) // fps, frame_in_year=int(f) % fps + 1, exits=int(ex_fr[f]),
                           exits_model=int(((fr == f) & (re_ == 0)).sum()), exits_age40=int(((fr == f) & (re_ == 1)).sum()),
                           pulses=int(per[f])))
        say(f"   pace {pace}: K' = {Kp}; pulses {int(p_.sum()):,}; busiest frames (frame, year, frame in year, exits, pulses):")
        for f in top[:5]:
            say(f"     {int(f)}, {2026 + int(f) // fps}, {int(f) % fps + 1}, {int(ex_fr[f]):,}, {int(per[f])}")
        for y in range(2026, 2067):
            m = (te > y) & (te <= y + 1.0)
            pf = per[(y - 2026) * fps:(y - 2025) * fps]
            PR.append(dict(kind="year", pace=pace, frames_per_year=fps, K_prime=Kp, year=y, exits=int(m.sum()),
                           exits_model=int((m & (re_ == 0)).sum()), exits_age40=int((m & (re_ == 1)).sum()),
                           pulses=int((m & p_).sum()),
                           **{f"pulses_{c}": int((m & p_ & (ce == q)).sum()) for q, c in enumerate(CLS)},
                           pulses_min_frame=int(pf.min()), pulses_max_frame=int(pf.max()), pulses_mean_frame=round(float(pf.mean()), 2)))
        yrs = [d for d in PR if d["kind"] == "year" and d["pace"] == pace]
        ok(sum(d["pulses"] for d in yrs) == int(p_.sum()) and sum(d["exits"] for d in yrs) == len(te),
           f"pace {pace}: pulses and exits by year add to the totals")
        say(f"   pace {pace}, by year (exits: model + age 40 | pulses | a frame min-max, mean):")
        for d in yrs:
            say(f"     {d['year']}: {d['exits']:,} ({d['exits_model']:,} + {d['exits_age40']:,}) | {d['pulses']:,} | "
                f"{d['pulses_min_frame']}-{d['pulses_max_frame']}, {d['pulses_mean_frame']}")
    cols = ["kind", "pace", "frames_per_year", "K_prime", "frames", "exits", "pulses", "pulses_max_frame",
            "pulses_max_frame_with_K_prime_minus_1", "exits_max_frame", "every_larger_K_prime_to_plus_200_ok",
            "rank", "frame", "year", "frame_in_year", "exits_model", "exits_age40", "pulses_other", "pulses_hybrid", "pulses_bev",
            "pulses_min_frame", "pulses_mean_frame"]
    PRd = pd.DataFrame(PR)
    PRd = PRd[[c for c in cols if c in PRd.columns]]
    for c in ("frames", "rank", "frame", "year", "frame_in_year", "exits_model", "exits_age40", "pulses_other", "pulses_hybrid",
              "pulses_bev", "pulses_min_frame", "pulses_max_frame", "pulses_max_frame_with_K_prime_minus_1", "exits_max_frame"):
        if c in PRd.columns:
            PRd[c] = PRd[c].astype("Int64")
    PRd.to_csv(HERE / "pulse_ratio.csv", index=False)

    # ---------------- key numbers
    say("")
    say("Key numbers (dots; expected pooled and latest5 under the rule):")
    for y in (2026, 2030, 2035, 2040, 2047, 2050, 2055, 2060, 2065, 2066):
        r = EB[EB.year == y].iloc[0]
        e = EL[EL.year == y].iloc[0]
        say(f"   end of {y}: {int(r.remaining):,} ({r.share_remaining_pct:.2f} %); leaving that year: model {int(r.leaving_model):,}, "
            f"age 40 {int(r.leaving_age40):,}; expected pooled {e.pooled_age40:,.1f}, latest5 {e.latest5_age40:,.1f}")
    say(f"Finished: {now()}")
    (HERE / "age40_log.txt").write_text("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
