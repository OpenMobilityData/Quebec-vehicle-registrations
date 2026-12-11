"""Checker R, second recount: the fade-out under the owner's AGE-40 RULE (protocol sections 18-20), checked with my own
code against builder E's dot_exits_age40.parquet and its tables, without opening or importing any code of builders
C, E, F or L.

Run from vehicle-registrations-history/:
    python -B region/enhanced/recount/recount_age40.py

Reads (never modifies): dot_retirements.parquet and dot_exits_age40.parquet (Pegasus), the pooled (2011-2024) and
latest5 (2019-2024) hazards, builder L's 2025 fleet and expected totals, and E's tables exits_by_year.csv,
expected_lines.csv and pulse_ratio.csv (values to check against only). Writes only in this folder, files *_age40*.

The rule (section 18): a dot of age a at the end of 2025 is in the picture at the end of year Y when t_leave > Y + 1
AND a + (Y - 2025) < 40; dots aged 40 or more at the end of 2025 are left out of the fade-out (section 19).
"""
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ENH = os.path.dirname(HERE)
PC = "VLR_CACHE/region_enhanced"  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
CLS = ["other", "hybrid", "bev"]
CIDX = {c: i for i, c in enumerate(CLS)}
GROUPS = ["automobiles and light trucks", "motorcycles and mopeds", "off-road vehicles", "buses, heavy and other"]
GIDX = {g: i for i, g in enumerate(GROUPS)}
N_ALL = 2577078
N_U40 = 2562510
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


def survival_table(path, kmax):
    """S[g, a+1, k], a = -1..40 (40 = 40+): survival from the end of 2025 to the end of 2025 + k, with
    h(group, min(a + j, 40)) in year 2026 + j."""
    hz = pd.read_csv(path)
    H = np.full((4, 42), np.nan)
    for r in hz.itertuples():
        H[GIDX[r.group], int(r.age) + 1] = float(r.hazard)
    assert not np.isnan(H).any(), path
    S = np.ones((4, 42, kmax + 1))
    for g in range(4):
        for a in range(-1, 41):
            s = 1.0
            for k in range(1, kmax + 1):
                s *= 1.0 - H[g, min(a + k - 1, 40) + 1]
                S[g, a + 1, k] = s
    return H, S


def main():
    log(f"Checker R, second recount (age-40 rule). Started: {now()} (read from `date`)")
    log(f"Interpreter: {sys.executable}")
    log("")

    # ------------------------------------------------------------------------------------------------ inputs
    ret = pq.read_table(os.path.join(PC, "classes/dot_retirements.parquet")).to_pandas()
    ex = pq.read_table(os.path.join(PC, "classes/dot_exits_age40.parquet")).to_pandas()
    log("== 1. Rows and columns against dot_retirements.parquet ==")
    check(len(ex) == len(ret) == N_ALL and np.array_equal(ex["row"].to_numpy(), ret["row"].to_numpy()),
          f"dot_exits_age40 rows are the dot_retirements rows, in the same order ({len(ex):,})",
          f"rows differ: exits {len(ex):,}, retirements {len(ret):,}")
    for col in ("cls", "group", "muni_code"):
        check(bool((ex[col].astype(str).to_numpy() == ret[col].astype(str).to_numpy()).all()),
              f"column {col} equals dot_retirements on every row")
    check(bool((ex["age"].to_numpy() == ret["age"].to_numpy()).all()), "column age equals dot_retirements on every row")
    age = ret["age"].to_numpy(np.int64)
    tl = ret["t_leave"].to_numpy(np.float64)
    te = ex["t_exit"].to_numpy(np.float64)
    reason = ex["reason"].astype(str).to_numpy()
    rcls = ret["cls"].astype(str).map(CIDX).to_numpy().astype(np.int64)
    rg = ret["group"].astype(str).map(GIDX).to_numpy().astype(np.int64)
    rows = ret["row"].to_numpy(np.int64)
    check(set(np.unique(reason)) <= {"model", "age40", "age40_at_start"},
          "reason takes only the values model, age40, age40_at_start")
    nr = {k: int((reason == k).sum()) for k in ("model", "age40", "age40_at_start")}
    log(f"INFO: reasons: model {nr['model']:,}, age40 {nr['age40']:,}, age40_at_start {nr['age40_at_start']:,} "
        f"(schema: 2,380,490; 182,020; 14,568)")
    check(nr == {"model": 2380490, "age40": 182020, "age40_at_start": 14568},
          "reason counts as the schema states (model 2,380,490; age40 182,020; age40_at_start 14,568)",
          f"reason counts {nr} differ from the schema")

    # ------------------------------------------------------------------------------------------------ 2. t_exit and reason
    log("")
    log("== 2. t_exit = min(t_leave, age-40 time), the reason ==")
    old = age >= 40
    young = ~old
    check(bool(np.all((reason == "age40_at_start") == old)),
          f"reason age40_at_start exactly for the {int(old.sum()):,} dots aged 40 or more at the end of 2025",
          f"age40_at_start on {int(((reason == 'age40_at_start') & ~old).sum())} dots under 40; "
          f"{int((old & (reason != 'age40_at_start')).sum())} dots of 40+ with another reason")
    check(bool(np.all(te[old] == 2026.0)), "t_exit == 2026.0 exactly for every dot aged 40 or more",
          f"{int((te[old] != 2026.0).sum())} dots of 40+ with t_exit != 2026.0")
    oc = np.bincount(rcls[old], minlength=3)
    og = np.bincount(rg[old], minlength=4)
    log(f"INFO: aged 40 or more at the end of 2025: {int(old.sum()):,} = other {oc[0]:,}, hybrid {oc[1]:,}, bev "
        f"{oc[2]:,}; " + ", ".join(f"{g} {og[GIDX[g]]:,}" for g in GROUPS) +
        f"; ages {age[old].min()} to {age[old].max()}")
    check(int(old.sum()) == 14568 and oc.tolist() == [14559, 2, 7] and og.tolist() == [6883, 2415, 1436, 3834],
          "the 14,568 dots aged 40 or more split as protocol section 19 states (other 14,559, hybrid 2, bev 7; "
          "automobiles 6,883, motorcycles 2,415, off-road 1,436, buses and heavy 3,834)")
    check(bool(np.all(np.isfinite(te))) and te.max() <= 2067.0,
          f"t_exit finite on every row; latest {te.max():.6f} (<= 2067)",
          f"t_exit not finite on {int((~np.isfinite(te)).sum())} rows; latest {np.nanmax(te)}")
    lo = (2065 - age).astype(np.float64)          # the age-40 time lies in (lo, lo + 1]
    hi = lo + 1.0
    y_ = young
    check(bool(np.all(te[y_] <= tl[y_])), "t_exit <= t_leave for every dot under 40",
          f"t_exit > t_leave on {int((te[y_] > tl[y_]).sum())} dots")
    m_model = y_ & (reason == "model")
    m_age = y_ & (reason == "age40")
    check(bool(np.all(te[m_model] == tl[m_model])), f"reason model: t_exit == t_leave ({int(m_model.sum()):,} dots)",
          f"reason model with t_exit != t_leave: {int((te[m_model] != tl[m_model]).sum())}")
    check(bool(np.all(tl[m_model] <= hi[m_model])),
          "reason model: t_leave <= 2066 - age (the model's time is not after the age-40 interval)",
          f"reason model with t_leave > 2066 - age: {int((tl[m_model] > hi[m_model]).sum())}")
    check(bool(np.all((te[m_age] > lo[m_age]) & (te[m_age] <= hi[m_age]))),
          f"reason age40: t_exit in (2065 - age, 2066 - age] ({int(m_age.sum()):,} dots)",
          f"reason age40 outside its interval: {int((~((te[m_age] > lo[m_age]) & (te[m_age] <= hi[m_age]))).sum())}")
    check(bool(np.all(te[m_age] < tl[m_age])), "reason age40: t_exit < t_leave (the age-40 time comes first)",
          f"reason age40 with t_exit >= t_leave: {int((te[m_age] >= tl[m_age]).sum())}")
    early = y_ & (tl <= lo)
    check(bool(np.all(reason[early] == "model")),
          f"every dot under 40 whose t_leave <= 2065 - age has reason model ({int(early.sum()):,} dots)",
          f"{int((reason[early] != 'model').sum())} such dots with another reason")
    late = y_ & (tl > hi)
    check(bool(np.all(reason[late] == "age40")),
          f"every dot under 40 whose t_leave > 2066 - age (inf included) has reason age40 ({int(late.sum()):,} dots)",
          f"{int((reason[late] != 'age40').sum())} such dots with another reason")
    # the shared year: both times in (lo, hi]; model first with chance (hi - t_leave) under a uniform age-40 time
    both = y_ & (tl > lo) & (tl <= hi)
    p = hi[both] - tl[both]
    obs = int((reason[both] == "model").sum())
    e_ = float(p.sum())
    sd = math.sqrt(float((p * (1 - p)).sum()))
    z = (obs - e_) / sd if sd > 0 else 0.0
    check(abs(z) <= 3.5, f"dots whose t_leave falls in their age-40 year ({int(both.sum()):,}): reason model on "
          f"{obs:,} against {e_:,.1f} expected under a uniform age-40 time (sd {sd:.1f}, z {z:+.2f})",
          f"shared-year reasons: model {obs:,} against {e_:,.1f} expected (z {z:+.2f})")
    # uniformity of the age-40 times where the model's time is later than the whole interval
    v = hi[late] - te[late]
    dec = np.bincount(np.minimum((v * 10).astype(int), 9), minlength=10)
    chi = float(((dec - dec.mean()) ** 2 / dec.mean()).sum())
    check(chi < 27.88, f"age-40 times uniform inside their year ({int(late.sum()):,} dots; (2066 - age) - t_exit by "
          f"tenths {dec.tolist()}; chi-square {chi:.1f} on 9 df, below 27.88, the 0.1 % point)",
          f"age-40 times not uniform: chi-square {chi:.1f} on 9 df, tenths {dec.tolist()}")
    ages_m1 = y_ & (age == -1)
    log(f"INFO: dots aged -1 (model year 2026): {int(ages_m1.sum()):,}; their age-40 interval is (2066, 2067]")

    # ------------------------------------------------------------------------------------------------ 3. remaining
    log("")
    log("== 3. Remaining in the picture at each year end 2025-2066 ==")
    xb = pd.read_csv(os.path.join(ENH, "age40/exits_by_year.csv")).set_index("year")
    leave_year = (np.ceil(te) - 1).astype(np.int64)
    rows_out = []
    bad_rule = []
    bad_E = []
    prev = N_ALL
    for Y in range(2025, 2067):
        rule = (tl > Y + 1) & (age + (Y - 2025) < 40)
        by_exit = te > Y + 1
        n_rule = int(rule.sum())
        n_exit = int(by_exit.sum())
        if n_rule != n_exit or not np.array_equal(rule, by_exit):
            bad_rule.append((Y, n_rule, n_exit, int((rule != by_exit).sum())))
        rc = np.bincount(rcls[rule], minlength=3)
        ly = leave_year == Y
        lm = int((ly & (reason == "model")).sum())
        la = int((ly & (reason == "age40")).sum())
        ls = int((ly & (reason == "age40_at_start")).sum())
        r = dict(year=Y, remaining_at_start=prev, leaving_model=lm, leaving_age40=la, leaving_age40_at_start=ls,
                 leaving_total=lm + la + ls, remaining=n_rule, remaining_other=int(rc[0]),
                 remaining_hybrid=int(rc[1]), remaining_bev=int(rc[2]),
                 share_remaining_pct_of_2577078=100 * n_rule / N_ALL,
                 share_left_pct_of_2577078=100 * (N_ALL - n_rule) / N_ALL,
                 share_left_pct_of_2562510=100 * (N_U40 - n_rule) / N_U40)
        if prev - (lm + la + ls) != n_rule:
            bad_rule.append((Y, "flow", prev, lm + la + ls, n_rule))
        rows_out.append(r)
        if Y in xb.index:
            e = xb.loc[Y]
            for c in ("remaining_at_start", "leaving_model", "leaving_age40", "leaving_age40_at_start",
                      "leaving_total", "remaining", "remaining_other", "remaining_hybrid", "remaining_bev"):
                if int(e[c]) != r[c]:
                    bad_E.append((Y, c, r[c], int(e[c])))
            if abs(float(e["share_remaining_pct"]) - r["share_remaining_pct_of_2577078"]) > 6e-5 or \
               abs(float(e["share_left_pct"]) - r["share_left_pct_of_2577078"]) > 6e-5:
                bad_E.append((Y, "shares", r["share_remaining_pct_of_2577078"], float(e["share_remaining_pct"])))
        else:
            bad_E.append((Y, "year missing in exits_by_year.csv"))
        prev = n_rule
    R = pd.DataFrame(rows_out)
    check(not bad_rule, "at every year end 2025-2066 my rule (t_leave > Y+1 and age + (Y-2025) < 40) selects exactly "
          "the dots with t_exit > Y + 1, and remaining = remaining at start - those leaving in the year",
          f"rule and t_exit disagree: {bad_rule[:10]}")
    check(not bad_E and len(xb) == 42, "exits_by_year.csv equals my counts in every year 2025-2066: remaining, "
          "remaining by class, leaving by reason, remaining at start and the shares",
          f"exits_by_year.csv differs from mine: {bad_E[:20]}")
    r65 = R.set_index("year")
    check(int(r65.loc[2065, "remaining"]) == 996 and int(r65.loc[2066, "remaining"]) == 0,
          f"996 remain at the end of 2065 (other {int(r65.loc[2065, 'remaining_other'])}, hybrid "
          f"{int(r65.loc[2065, 'remaining_hybrid'])}, bev {int(r65.loc[2065, 'remaining_bev'])}), none at the end of 2066",
          f"end of 2065: {int(r65.loc[2065, 'remaining'])}, end of 2066: {int(r65.loc[2066, 'remaining'])}")
    in65 = te > 2066.0
    check(bool(np.all(age[in65] == -1)), f"the {int(in65.sum())} dots left at the end of 2065 are all aged -1 at the "
          f"end of 2025", f"ages of the dots left at the end of 2065: {np.unique(age[in65]).tolist()}")
    check(int(r65.loc[2025, "remaining"]) == N_U40, f"remaining in the picture at the end of 2025: {N_U40:,} (the "
          f"14,568 aged 40 or more excluded)")
    R.to_csv(os.path.join(HERE, "exits_by_year_recount_age40.csv"), index=False)

    # ------------------------------------------------------------------------------------------------ 4. expected lines
    log("")
    log("== 4. Expected lines under the rule (survival x indicator), pooled and latest5 ==")
    H_p, S_p = survival_table(os.path.join(ENH, "lifespan/hazards_by_group_age_2011-2024.csv"), 45)
    H_l, S_l = survival_table(os.path.join(ENH, "lifespan/hazards_by_group_age_2019-2024.csv"), 45)
    log("INFO: hazards read as before: a dot of age a at the end of 2025 meets h(group, min(a + j, 40)) in year 2026 + j; "
        "latest5 = hazards_by_group_age_2019-2024.csv, pooled = hazards_by_group_age_2011-2024.csv")
    fl = pd.read_csv(os.path.join(PC, "lifespan/fleet_2025_by_municipality.csv"))
    fl["age"] = 2025 - fl["model_year"]
    fl_u40 = int(fl.loc[fl.age <= 39, "vehicles"].sum())
    log(f"INFO: L's fleet: {int(fl.vehicles.sum()):,} vehicles, {fl_u40:,} under 40 at the end of 2025, "
        f"{int(fl.loc[fl.age >= 40, 'vehicles'].sum()):,} aged 40 or more")

    def cells(ages, groups, weights):
        """counts by group x age (-1..39 kept apart; 40+ in column 41 with the age itself kept for the rule)."""
        return pd.DataFrame({"g": groups, "a": ages, "w": weights}).groupby(["g", "a"])["w"].sum()

    cL = cells(fl["age"].to_numpy(), fl["group"].map(GIDX).to_numpy(), fl["vehicles"].to_numpy(np.float64))
    cD = cells(age, rg, np.ones(len(age)))

    def expected(cc, S, Y, rule):
        k = Y - 2025
        e = 0.0
        var = 0.0
        for (g, a), w in cc.items():
            if rule and not (a <= 39 and a + k < 40):
                continue
            s = S[g, min(a, 40) + 1, k]
            e += w * s
            var += w * s * (1 - s)
        return e, var

    el = pd.read_csv(os.path.join(ENH, "age40/expected_lines.csv")).set_index("year")
    lt = pd.read_csv(os.path.join(PC, "lifespan/fadeout_totals_by_year.csv")).set_index("year")
    rows_e = []
    for Y in range(2025, 2067):
        pa, _ = expected(cL, S_p, Y, True)
        la_, _ = expected(cL, S_l, Y, True)
        pn, _ = expected(cL, S_p, Y, False)
        ln, _ = expected(cL, S_l, Y, False)
        pd_, vd = expected(cD, S_p, Y, True)
        rem = int(r65.loc[Y, "remaining"])
        sdv = math.sqrt(vd)
        rows_e.append(dict(year=Y, pooled_age40=pa, latest5_age40=la_, pooled_no_rule=pn, latest5_no_rule=ln,
                           expected_from_these_dots_pooled_age40=pd_, sampling_sd=sdv, dots_remaining=rem,
                           z_vs_own_expectation=(rem - pd_) / sdv if sdv > 0 else float("nan"),
                           pooled_age40_pct_of_2577078=100 * pa / N_ALL, latest5_age40_pct_of_2577078=100 * la_ / N_ALL,
                           E_pooled_age40=float(el.loc[Y, "pooled_age40"]),
                           E_latest5_age40=float(el.loc[Y, "latest5_age40"]),
                           E_expected_from_these_dots=float(el.loc[Y, "expected_from_these_dots_pooled_age40"])))
    X = pd.DataFrame(rows_e)
    X.to_csv(os.path.join(HERE, "expected_lines_recount_age40.csv"), index=False)
    d_pa = float((X.pooled_age40 - X.E_pooled_age40).abs().max())
    d_la = float((X.latest5_age40 - X.E_latest5_age40).abs().max())
    d_pn = float((X.pooled_no_rule - el.loc[X.year, "pooled_no_rule"].to_numpy()).abs().max())
    d_ln = float((X.latest5_no_rule - el.loc[X.year, "latest5_no_rule"].to_numpy()).abs().max())
    yy = [Y for Y in X.year if Y in lt.index]
    d_Lp = float(np.abs(X.set_index("year").loc[yy, "pooled_no_rule"].to_numpy() - lt.loc[yy, "pooled"].to_numpy()).max())
    d_Ll = float(np.abs(X.set_index("year").loc[yy, "latest5_no_rule"].to_numpy() - lt.loc[yy, "latest5"].to_numpy()).max())
    check(d_Lp < 1e-3 and d_Ll < 1e-3, f"my survival on L's fleet reproduces L's own expected totals without the rule, "
          f"2025-{max(yy)} (pooled largest |diff| {d_Lp:.2e}, latest5 {d_Ll:.2e}): my reading of both hazard files holds",
          f"my no-rule lines differ from L's fadeout totals: pooled {d_Lp:.4f}, latest5 {d_Ll:.4f}")
    check(d_pn < 1e-3 and d_ln < 1e-3, f"expected_lines.csv no-rule columns equal mine (pooled {d_pn:.2e}, latest5 "
          f"{d_ln:.2e})", f"expected_lines.csv no-rule columns differ: pooled {d_pn:.4f}, latest5 {d_ln:.4f}")
    check(d_pa < 1e-3 and d_la < 1e-3,
          f"expected_lines.csv pooled_age40 and latest5_age40 equal my lines under the rule from L's fleet, 2025-2066 "
          f"(largest |diff| {d_pa:.2e} and {d_la:.2e})",
          f"expected lines under the rule differ from mine: pooled up to {d_pa:.4f}, latest5 up to {d_la:.4f}")
    d_own = float((X.expected_from_these_dots_pooled_age40 - X.E_expected_from_these_dots).abs().max())
    check(d_own < 0.0006, f"expected_from_these_dots_pooled_age40 equals my expectation from the dots' own ages "
          f"(largest |diff| {d_own:.4f}; E prints 3 decimals)",
          f"expected from the dots' own ages differs by up to {d_own:.4f}")
    zz = X[(X.year >= 2026) & (X.year <= 2065)]
    check(bool((zz.z_vs_own_expectation.abs() <= 3.5).all()),
          f"remaining dots within 3.5 sd of my own expectation under the rule at every year end 2026-2065 (z from "
          f"{zz.z_vs_own_expectation.min():+.2f} to {zz.z_vs_own_expectation.max():+.2f})",
          f"|z| > 3.5 in: {zz[zz.z_vs_own_expectation.abs() > 3.5][['year', 'z_vs_own_expectation']].values.tolist()}")
    check(abs(X.set_index("year").loc[2025, "pooled_age40"] - N_U40) < 1e-6 and fl_u40 == N_U40,
          f"both expected lines start from {N_U40:,} at the end of 2025 (L's fleet under 40 = {fl_u40:,})",
          f"L's fleet under 40 = {fl_u40:,}; pooled_age40 at 2025 = {X.set_index('year').loc[2025, 'pooled_age40']:,.3f}")
    for Y in (2026, 2030, 2035, 2040, 2045, 2047, 2050, 2060, 2065, 2066):
        r = X.set_index("year").loc[Y]
        log(f"INFO: end of {Y}: dots {int(r.dots_remaining):,}; my pooled line {r.pooled_age40:,.1f} (E "
            f"{r.E_pooled_age40:,.1f}); my latest5 line {r.latest5_age40:,.1f} (E {r.E_latest5_age40:,.1f}); own "
            f"expectation {r.expected_from_these_dots_pooled_age40:,.1f} (sd {r.sampling_sd:,.1f}, z "
            f"{r.z_vs_own_expectation:+.2f})")

    # ------------------------------------------------------------------------------------------------ 5. milestones
    log("")
    log("== 5. The end of 2047 and the year nine in ten have left ==")
    r47 = R.set_index("year").loc[2047]
    x47 = X.set_index("year").loc[2047]
    log(f"INFO: end of 2047: {int(r47.remaining):,} dots remain in the picture. Left: "
        f"{N_ALL - int(r47.remaining):,} of 2,577,078 = {r47.share_left_pct_of_2577078:.3f} % (the 14,568 aged 40+ "
        f"counted as gone); {N_U40 - int(r47.remaining):,} of 2,562,510 = {r47.share_left_pct_of_2562510:.3f} %")
    log(f"INFO: end of 2047, expected lines: pooled {x47.pooled_age40:,.1f} remaining = "
        f"{100 * (1 - x47.pooled_age40 / N_ALL):.3f} % gone of 2,577,078, "
        f"{100 * (1 - x47.pooled_age40 / N_U40):.3f} % of 2,562,510; latest5 {x47.latest5_age40:,.1f} = "
        f"{100 * (1 - x47.latest5_age40 / N_ALL):.3f} % / {100 * (1 - x47.latest5_age40 / N_U40):.3f} %")
    check(int(r47.remaining) == 181215 and round(r47.share_left_pct_of_2577078) == 93,
          f"end of 2047: 181,215 remain, {r47.share_left_pct_of_2577078:.2f} % of 2,577,078 gone (« about 93 % »)",
          f"end of 2047: {int(r47.remaining):,} remain, {r47.share_left_pct_of_2577078:.2f} % gone")

    def first_year(series, base):
        s = series[series <= 0.1 * base]
        return int(s.index.min()) if len(s) else None

    Ri = R.set_index("year")["remaining"]
    Xi = X.set_index("year")
    ny = {("dots", "2,577,078"): first_year(Ri, N_ALL), ("dots", "2,562,510"): first_year(Ri, N_U40),
          ("pooled line", "2,577,078"): first_year(Xi.pooled_age40, N_ALL),
          ("pooled line", "2,562,510"): first_year(Xi.pooled_age40, N_U40),
          ("latest5 line", "2,577,078"): first_year(Xi.latest5_age40, N_ALL),
          ("latest5 line", "2,562,510"): first_year(Xi.latest5_age40, N_U40)}
    for (src, base), Yn in ny.items():
        before = Yn - 1
        v_b = (Ri if src == "dots" else (Xi.pooled_age40 if src == "pooled line" else Xi.latest5_age40)).loc[before]
        v_n = (Ri if src == "dots" else (Xi.pooled_age40 if src == "pooled line" else Xi.latest5_age40)).loc[Yn]
        log(f"INFO: nine in ten of {base} gone ({src}): end of {Yn} ({v_n:,.1f} remaining; end of {before}: {v_b:,.1f})")
    check(ny[("dots", "2,577,078")] == 2045 and ny[("dots", "2,562,510")] == 2045,
          "nine in ten have left by the end of 2045 in the dots, against either base (as builder E and section 19)",
          f"nine in ten in the dots: {ny[('dots', '2,577,078')]} / {ny[('dots', '2,562,510')]}")

    # ------------------------------------------------------------------------------------------------ 6. pulse ratio (sound)
    log("")
    log("== 6. The pulse ratio K' under the rule (section 20 withdrew the fade-out flashes; the rain may use it) ==")
    keep = reason != "age40_at_start"
    o = np.lexsort((rows[keep], te[keep]))
    tk = te[keep][o]
    pr = pd.read_csv(os.path.join(ENH, "age40/pulse_ratio.csv"))

    def pulses(frames, K, nfr):
        f = frames[K - 1::K]
        f = f[(f >= 0) & (f < nfr)]
        return np.bincount(f, minlength=nfr)

    def smallest(frames, nfr):
        for K in range(1, 5000):
            if pulses(frames, K, nfr).max() <= 40:
                return K
        return None

    for fps, label in ((30, "a_30fps"), (15, "b_15fps")):
        nfr = 41 * fps
        fr = np.floor((tk - 2026.0) * fps).astype(np.int64)
        ks = smallest(fr, nfr)
        sm = pr[(pr.kind == "summary") & (pr.pace == label)].iloc[0]
        Kc = int(sm.K_prime)
        c = pulses(fr, Kc, nfr)
        cm = pulses(fr, Kc - 1, nfr)
        allc = np.bincount(fr[(fr >= 0) & (fr < nfr)], minlength=nfr)
        log(f"INFO: {fps} frames a year ({nfr} frames, 2026-2066, frame floor((t - 2026) x {fps})): {len(tk):,} exits; "
            f"K' = {Kc} gives {int(c.sum()):,} pulses, busiest frame {int(c.max())}; K' = {Kc - 1} gives {int(cm.max())}; "
            f"smallest K' with every frame <= 40: {ks}; most exits in a frame {int(allc.max()):,} (E: pulses "
            f"{int(sm.pulses):,}, exits_max_frame {int(sm.exits_max_frame):,})")
        check(ks == Kc and int(c.sum()) == int(sm.pulses) and int(allc.max()) == int(sm.exits_max_frame) and
              len(tk) == int(sm.exits),
              f"pulse_ratio.csv at {fps} frames a year: K' = {Kc} is the smallest keeping every frame at 40 or fewer; "
              f"{int(c.sum()):,} pulses; {len(tk):,} exits; most exits in a frame {int(allc.max()):,}",
              f"pulse_ratio.csv at {fps} frames a year differs: smallest {ks} against {Kc}; pulses {int(c.sum())} "
              f"against {int(sm.pulses)}; most exits {int(allc.max())} against {int(sm.exits_max_frame)}")

    log("")
    log(f"FAILS: {N_FAIL[0]}")
    log(f"Finished: {now()} (read from `date`)")
    with open(os.path.join(HERE, "recount_age40_log.txt"), "w") as fh:
        fh.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
