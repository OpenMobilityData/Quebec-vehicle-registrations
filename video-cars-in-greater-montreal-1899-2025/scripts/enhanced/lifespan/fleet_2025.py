"""Lifespan model, phase 2: the 2025 fleet of the 82 municipalities and the model's totals by year from 2026.

Builder « L », December 10, 2026. Protocol: ../../PROTOCOL_region_video_enhanced.md, section 5.3 (the 2025 fleet) and
section 13 (the owner's second ruling: the method is used with the hold-out failure stated; the hazards are those of ALL
transitions 2011->2024, pooled; the 2019->2024 version is a second line only; the fade-out ends at the first year end at
which the model's yearly departures fall below 1 % of the vehicles remaining).

1. The fleet. For each of the 82: the 2024 file's vehicles by group, fuel class and model year, as EXPECTED counts from
   the pipeline's own inference (infer.py, imported unchanged), run on the composite target « type|fuel » with the
   reference years 2020-2022 (the method infer.py's automobile_fuel() uses for type and fuel together; its marginal over
   fuel equals the type inference of phase 1 exactly, asserted). Vehicles the inference leaves without a type are spread
   over group x class within their municipality and model year; vehicles with no valid model year (missing, below 1900,
   or above 2025) over the model years of their municipality, group and class (both counted and reported). Each cell is
   aged one year with one year of the pooled hazard (group, age at the end of 2024). Then, class by class: the target is
   the 2025 class share of builder F's file x the dots living at the end of 2025 in the municipality (largest remainder
   inside the municipality); survivors plus an intake of model years 2025-2026 make up the target; the intake's split by
   group and model year follows the municipality's class composition at ages 0 and -1 in the 2024 file (model years
   2024 and 2025, moved one year on); a class whose survivors exceed its target is scaled down (reported). Integer
   counts by largest remainder inside each municipality x class (ties in a random order, seed 20261210).
2. The model's totals by year for the 82, 2026 on, expected values from the fleet table: pooled hazards (2011->2024) and,
   as a second line, the 2019->2024 hazards. End year: the first year end at which the pooled model's departures in that
   year are below 1 % of the vehicles remaining at its start.

Nothing is assigned to individual dots (another builder does that).

Run:  python fleet_2025.py
Writes, in this folder: fleet_2025_by_municipality.csv, fadeout_totals_by_year.csv, fadeout_remaining_end_year.csv,
fleet_2025_class_targets.csv, L_report_phase2_tables.md (generated); copies of the first two in
VLR_CACHE/region_enhanced/lifespan/ (the working folder).
"""
import math
import shutil
import sys

sys.dont_write_bytecode = True
from pathlib import Path                         # noqa: E402

import numpy as np                               # noqa: E402
import pandas as pd                              # noqa: E402
import pyarrow.parquet as pq                     # noqa: E402
import shapely                                   # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lifespan_model as L                       # noqa: E402  (phase 1: groups, the pipeline's infer and paths)

INF, paths = L.INF, L.paths
REGION = HERE.parent.parent
CACHE = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
DOTS = CACHE / "region" / "dots_region_r2.parquet"
CSD = CACHE / "region" / "csd_82_32188.parquet"
OUTCACHE = CACHE / "region_enhanced" / "lifespan"
FUEL = REGION / "enhanced" / "fuel" / "fuel_class_by_municipality_2011_2025.csv"
VALUES = REGION / "values" / "region_values_by_year.csv"
SEED = 20261210
CLASSES = ["bev", "hybrid", "other"]
GROUPS = L.GROUP_ORDER
POOL = L.POOL
MONTREAL, LAVAL = "66023", "65005"
MD = []
INFO = {}
ok, check, md_table, to_md = L.ok, L.check, L.md_table, L.to_md
L.MD = MD                                        # the phase-1 helper writes into this report's list


def fuel_class(code):
    return "bev" if code == "L" else ("hybrid" if code in ("H", "W") else "other")


# ----------------------------------------------------------------------------------------------------------------------
def dots_by_municipality():
    """Dots living at the end of 2025 (birth <= 2026 < death), by municipality of the 82."""
    csd = pq.read_table(CSD).to_pandas()
    check(len(csd) == 82 and csd.muni_code.is_unique, "csd_82_32188.parquet: 82 distinct municipalities")
    d = pq.read_table(DOTS, columns=["x", "y", "pool", "birth", "death", "muni_code"]).to_pandas()
    d["pool"] = d.pool.astype(str)
    check(len(d) == 3_102_707, f"dots file: {len(d):,} rows, as its schema file says")
    live = d[(d.birth <= 2026) & (2026 < d.death)].copy()
    vals = pd.read_csv(VALUES).set_index("year").loc[2025]
    n = live.pool.value_counts()
    check(n.get("M", 0) + n.get("R", 0) == vals.island and n.get("L", 0) == vals.laval and n.get("C", 0) == vals.ring,
          f"dots living at the end of 2025 by part equal region_values_by_year.csv: island {vals.island:,} "
          f"(M {n['M']:,} + R {n['R']:,}), Laval {vals.laval:,}, ring {vals.ring:,}; total {vals.total:,}")
    live["muni"] = np.where(live.pool == "M", MONTREAL, np.where(live.pool == "L", LAVAL, live.muni_code.fillna("")))
    # pool R: point in polygon among the island's 15 other municipalities
    others = csd[(csd.part == "island") & (csd.muni_code != MONTREAL)].reset_index(drop=True)
    check(len(others) == 15, "the island's other municipalities: 15 polygons")
    geoms = shapely.from_wkb(others.geometry.values)
    r = live[live.pool == "R"]
    x, y = r.x.values.astype(float), r.y.values.astype(float)
    hit = np.zeros((len(r), len(others)), dtype=bool)
    for i, g in enumerate(geoms):
        hit[:, i] = shapely.contains_xy(g, x, y)
    nh = hit.sum(axis=1)
    check((nh <= 1).all(), "no R dot falls in two polygons")
    assign = np.where(nh == 1, hit.argmax(axis=1), -1)
    out = np.where(nh == 0)[0]
    INFO["r_outside"] = len(out)
    if len(out):                                   # on a boundary or outside every polygon: the nearest of the 15
        pts = shapely.points(x[out], y[out])
        dist = np.vstack([shapely.distance(g, pts) for g in geoms]).T
        assign[out] = dist.argmin(axis=1)
        INFO["r_outside_maxdist"] = float(dist.min(axis=1).max())
        mtl = shapely.from_wkb(csd[csd.muni_code == MONTREAL].geometry.values[0])
        INFO["r_outside_in_montreal"] = int(shapely.contains_xy(mtl, x[out], y[out]).sum())
    live.loc[r.index, "muni"] = others.muni_code.values[assign]
    ring_bad = live[(live.pool == "C") & ~live.muni.isin(csd.muni_code)]
    check(len(ring_bad) == 0, "every ring dot's muni_code is one of the 82")
    cnt = live.groupby("muni").size()
    dots = csd[["muni_code", "muni_name", "part"]].merge(cnt.rename("dots").reset_index().rename(columns={"muni": "muni_code"}),
                                                       on="muni_code", how="left").fillna({"dots": 0})
    dots["dots"] = dots.dots.astype(int)
    check(dots.dots.sum() == vals.total, f"the 82 municipalities' dots add to {vals.total:,}")
    return dots


# ----------------------------------------------------------------------------------------------------------------------
def fleet_2024(codes):
    """The 2024 file's vehicles of the 82 by group, fuel class and model year (expected counts)."""
    import duckdb
    con = duckdb.connect()
    con.execute("SET threads=16")
    INF.setup(con)
    con.execute("ALTER TABLE cells ADD COLUMN tf VARCHAR")
    con.execute("UPDATE cells SET tf = vtype || '|' || coalesce(fuel, '') WHERE vtype IS NOT NULL")
    INF.infer(con, "tf", 2024, [2020, 2021, 2022], "inf_tf")
    INF.infer(con, "vtype", 2024, [2020, 2021, 2022], "inf_vt")
    INF.infer(con, "fuel", 2024, [2020, 2021, 2022], "inf_fu")
    rows = con.execute("SELECT sum(n) FROM cells WHERE year = 2024").fetchone()[0]
    a = con.execute("SELECT muni_code, model_year, value, sum(n) AS n FROM inf_tf GROUP BY ALL").df()
    vt = con.execute("SELECT muni_code, model_year, value AS vtype, sum(n) AS n FROM inf_vt GROUP BY ALL").df()
    fu = con.execute("SELECT muni_code, value AS fuel, sum(n) AS n FROM inf_fu GROUP BY ALL").df()
    con.close()
    check(abs(a.n.sum() - rows) < 1e-3, f"2024: the type|fuel expected counts add to the file's {rows:,} rows")
    a["vtype"] = a.value.str.split("|").str[0]
    a["fuel"] = a.value.str.split("|").str[1]
    m = a.groupby(["muni_code", "model_year", "vtype"], dropna=False).n.sum()
    v = vt.groupby(["muni_code", "model_year", "vtype"], dropna=False).n.sum()
    d = (m.reindex(v.index.union(m.index)).fillna(0) - v.reindex(v.index.union(m.index)).fillna(0)).abs().max()
    check(d < 1e-6, f"the type|fuel inference summed over fuel equals the type inference (phase 1) in every municipality, "
          f"model year and type (largest difference {d:.2e})")
    a = a[a.muni_code.isin(codes)].copy()
    a["group"] = a.vtype.map(L.GROUP_OF)
    a["cls"] = np.where(a.vtype.isna(), None, a.fuel.map(lambda f: fuel_class(f) if isinstance(f, str) else None))
    a.loc[a.vtype.isna(), "group"] = None
    # the separate fuel inference, for the report
    fu = fu[fu.muni_code.isin(codes)]
    fu["cls"] = fu.fuel.map(lambda f: fuel_class(f) if isinstance(f, str) else "unassigned")
    INFO["fuel_only"] = fu.groupby("cls").n.sum()
    INFO["tf_raw"] = a.groupby(a.cls.fillna("unassigned")).n.sum()
    dd = (INFO["tf_raw"] - INFO["fuel_only"]).abs().max()
    check(dd < 0.5, f"the 82 in 2024: class totals of the type|fuel inference equal those of infer.py's fuel inference "
          f"(largest difference {dd:.3f}; bev {INFO['tf_raw']['bev']:,.1f}, hybrid {INFO['tf_raw']['hybrid']:,.1f})")
    return a[["muni_code", "model_year", "group", "cls", "n"]]


def spread(base, codes):
    """Unassigned vehicles over group x class (same municipality and model year); no valid model year over the model
    years of the municipality's group x class. Returns muni_code, group, cls, model_year, n (model years 1900-2025)."""
    b = base.copy()
    b["model_year"] = b.model_year.astype(float)
    valid = b.model_year.notna() & (b.model_year >= 1900) & (b.model_year <= 2025)
    una = b.group.isna()
    INFO["unassigned_82"] = b[una].n.sum()
    INFO["nomy_82"] = b[~valid].n.sum()
    INFO["nomy_82_by_reason"] = {
        "missing or below 1900": b[(b.model_year.isna() | (b.model_year < 1900))].n.sum(),
        "above 2025": b[b.model_year > 2025].n.sum()}
    tot = b.n.sum()
    # step A: unassigned -> group x class within (municipality, model year); else within the municipality
    asg = b[~una]
    share_my = asg.groupby(["muni_code", "model_year", "group", "cls"], dropna=False).n.sum()
    share_my = share_my / share_my.groupby(level=[0, 1], dropna=False).transform("sum")
    share_m = asg.groupby(["muni_code", "group", "cls"]).n.sum()
    share_m = share_m / share_m.groupby(level=0).transform("sum")
    parts, fb = [asg], 0.0
    keys_my = set(share_my.index.droplevel([2, 3]))
    for (mc, my), n in b[una].groupby(["muni_code", "model_year"], dropna=False).n.sum().items():
        key = (mc, my)
        if not (isinstance(my, float) and math.isnan(my)) and key in keys_my:
            s = share_my.loc[key].reset_index()
            parts.append(pd.DataFrame({"muni_code": mc, "model_year": my, "group": s.group, "cls": s.cls, "n": n * s.n.values}))
        else:
            fb += n
            s = share_m.loc[mc].reset_index()
            parts.append(pd.DataFrame({"muni_code": mc, "model_year": my, "group": s.group, "cls": s.cls, "n": n * s.n.values}))
    INFO["unassigned_fallback_muni"] = fb
    b = pd.concat(parts, ignore_index=True)
    check(abs(b.n.sum() - tot) < 1e-6 and b.group.notna().all(), "step A: every unassigned vehicle spread, total unchanged")
    # step B: no valid model year -> the model years of the municipality's group x class
    valid = b.model_year.notna() & (b.model_year >= 1900) & (b.model_year <= 2025)
    good = b[valid].groupby(["muni_code", "group", "cls", "model_year"]).n.sum()
    gshare = good / good.groupby(level=[0, 1, 2]).transform("sum")
    mshare = good.groupby(level=[0, 3]).sum()
    mshare = mshare / mshare.groupby(level=0).transform("sum")
    parts, fb = [good.reset_index()], 0.0
    keys_g = set(gshare.index.droplevel(3))
    for (mc, g, c), n in b[~valid].groupby(["muni_code", "group", "cls"]).n.sum().items():
        if (mc, g, c) in keys_g:
            s = gshare.loc[(mc, g, c)]
        else:
            fb += n
            s = mshare.loc[mc]
        parts.append(pd.DataFrame({"muni_code": mc, "group": g, "cls": c, "model_year": s.index.values, "n": n * s.values}))
    INFO["nomy_fallback_muni"] = fb
    b = pd.concat(parts, ignore_index=True).groupby(["muni_code", "group", "cls", "model_year"]).n.sum().reset_index()
    b["model_year"] = b.model_year.astype(int)
    check(abs(b.n.sum() - tot) < 1e-6, f"step B: vehicles with no valid model year spread, total unchanged ({tot:,.1f} in the 82)")
    return b


def largest_remainder(values, total, rng):
    """Integers summing to total, from non-negative reals summing to total (within rounding); ties in a random order."""
    v = np.asarray(values, dtype=float)
    if total == 0 or v.sum() == 0:
        return np.zeros(len(v), dtype=int)
    v = v * (total / v.sum())
    f = np.floor(v).astype(int)
    k = total - f.sum()
    rem = v - f
    order = np.lexsort((rng.random(len(v)), -rem))   # largest remainder first, ties at random
    f[order[:k]] += 1
    return f


# ----------------------------------------------------------------------------------------------------------------------
def main():
    rng = np.random.default_rng(SEED)
    dots = dots_by_municipality()
    codes = set(dots.muni_code)
    md_table("Dots living at the end of 2025, by part (dots_region_r2.parquet)",
             dots.groupby("part").dots.sum().reset_index(), {"dots": "{:,}"})
    INFO["dots"] = dots

    # --- class targets: F's 2025 shares x the dots, largest remainder inside each municipality
    f = pd.read_csv(FUEL, dtype={"muni_code": str})
    f25 = f[f.year == 2025]
    check(len(f25) == 246 and set(f25.muni_code) == codes, "F's file: 2025 rows for the 82 municipalities x 3 classes")
    sh = f25.pivot(index="muni_code", columns="cls", values="share")[CLASSES]
    blank = sh[sh.isna().any(axis=1)].index.tolist()
    part_of = dots.set_index("muni_code").part
    # a municipality with no share (no vehicle in the files): the shares of its part
    pv = f25.merge(dots[["muni_code"]], on="muni_code").groupby(["part", "cls"]).vehicles.sum().unstack()[CLASSES]
    pshare = pv.div(pv.sum(axis=1), axis=0)
    for mc in blank:
        sh.loc[mc] = pshare.loc[part_of[mc]].values
    INFO["blank_share"] = [(mc, int(dots.set_index("muni_code").dots[mc])) for mc in blank]
    T = []
    for mc, r in dots.set_index("muni_code").iterrows():
        t = largest_remainder(sh.loc[mc].values * r.dots, int(r.dots), rng)
        for c, v in zip(CLASSES, t):
            T.append({"muni_code": mc, "muni_name": r.muni_name, "part": r.part, "cls": c, "dots": int(r.dots),
                      "share_2025": sh.loc[mc, c], "target": int(v),
                      "F_vehicles_2025": float(f25[(f25.muni_code == mc) & (f25.cls == c)].vehicles.iloc[0])})
    T = pd.DataFrame(T)
    check((T.groupby("muni_code").target.sum().sort_index() == dots.set_index("muni_code").dots.sort_index()).all(),
          "class targets: integers, adding to each municipality's dots")

    # --- the 2024 base, spread, aged one year with the pooled hazard
    base = spread(fleet_2024(codes), codes)
    H = {"pooled": pd.read_csv(HERE / "hazards_by_group_age_2011-2024.csv"),
         "latest5": pd.read_csv(HERE / "hazards_by_group_age_2019-2024.csv")}
    hz = {k: {(r.group, int(r.age)): float(r.hazard) for r in v.itertuples()} for k, v in H.items()}
    check(all(len(v) == 4 * 42 for v in hz.values()), "hazard tables: 4 groups x ages -1 to 39 and 40+, both versions")

    def h(ver, g, age):
        return hz[ver][(g, min(int(age), POOL))]

    base["age_2024"] = 2024 - base.model_year
    base["surv"] = base.n * (1 - np.array([h("pooled", g, a) for g, a in zip(base.group, base.age_2024)]))
    check((base.surv <= base.n + 1e-12).all() and base.age_2024.min() == -1, "aging: no cell grows; youngest age -1 in 2024")
    INFO["base_total"] = base.n.sum()
    INFO["surv_total"] = base.surv.sum()

    # --- intake template: the municipality x class composition at ages 0 and -1 in 2024, one model year on
    tpl = base[base.age_2024 <= 0].copy()
    tpl["model_year"] = tpl.model_year + 1                 # 2024 -> 2025, 2025 -> 2026
    tpl_m = tpl.groupby(["muni_code", "cls", "group", "model_year"]).n.sum()
    tpl_p = tpl.assign(part=tpl.muni_code.map(part_of)).groupby(["part", "cls", "group", "model_year"]).n.sum()
    tpl_a = tpl.groupby(["cls", "group", "model_year"]).n.sum()

    out, notes = [], []
    for mc in sorted(codes):
        for c in CLASSES:
            tgt = int(T[(T.muni_code == mc) & (T.cls == c)].target.iloc[0])
            s = base[(base.muni_code == mc) & (base.cls == c)][["group", "model_year", "surv"]]
            S = s.surv.sum()
            note = ""
            if S > tgt:
                cells = s.assign(v=s.surv * (tgt / S) if S > 0 else 0.0)[["group", "model_year", "v"]]
                note = "survivors above target: scaled down"
                intake = 0.0
            else:
                intake = tgt - S
                cells = s.rename(columns={"surv": "v"})[["group", "model_year", "v"]]
                if intake > 0:
                    if (mc, c) in tpl_m.index.droplevel([2, 3]) and tpl_m.loc[(mc, c)].sum() > 0:
                        t, src = tpl_m.loc[(mc, c)], "municipality"
                    elif (part_of[mc], c) in tpl_p.index.droplevel([2, 3]) and tpl_p.loc[(part_of[mc], c)].sum() > 0:
                        t, src = tpl_p.loc[(part_of[mc], c)], "part"
                    else:
                        t, src = tpl_a.loc[c], "the 82"
                    t = t / t.sum() * intake
                    cells = pd.concat([cells, t.rename("v").reset_index()], ignore_index=True)
                    if src != "municipality":
                        note = f"intake split by the {src}'s template"
            cells = cells.groupby(["group", "model_year"]).v.sum().reset_index()
            cells["vehicles"] = largest_remainder(cells.v.values, tgt, rng)
            notes.append({"muni_code": mc, "cls": c, "target": tgt, "survivors": S, "intake": intake, "note": note,
                          "base_2024": base[(base.muni_code == mc) & (base.cls == c)].n.sum()})
            cells["muni_code"], cells["cls"] = mc, c
            out.append(cells[cells.vehicles > 0])
    F = pd.concat(out, ignore_index=True)
    F["part"] = F.muni_code.map(part_of)
    F = F[["muni_code", "part", "cls", "group", "model_year", "vehicles"]].sort_values(
        ["muni_code", "cls", "group", "model_year"]).reset_index(drop=True)
    notes = pd.DataFrame(notes)
    check((F.groupby(["muni_code", "cls"]).vehicles.sum().reindex(T.set_index(["muni_code", "cls"]).index, fill_value=0)
           == T.set_index(["muni_code", "cls"]).target).all(), "fleet: integer counts add to every municipality x class target")
    check(F.vehicles.sum() == dots.dots.sum() and {k: int(v) for k, v in F.groupby("part").vehicles.sum().items()} == {k: int(v) for k, v in dots.groupby("part").dots.sum().items()},
          f"fleet: {F.vehicles.sum():,} vehicles = the dots living at the end of 2025, part by part")
    check(F.model_year.max() == 2026 and F.model_year.min() >= 1900, "fleet: model years 1900 to 2026")
    F.to_csv(HERE / "fleet_2025_by_municipality.csv", index=False)
    T.merge(notes, on=["muni_code", "cls", "target"]).to_csv(HERE / "fleet_2025_class_targets.csv", index=False)

    # --- report tables for the fleet
    pt = T.groupby(["part", "cls"])[["target", "F_vehicles_2025"]].sum().reset_index()
    pt["fleet"] = [F[(F.part == p) & (F.cls == c)].vehicles.sum() for p, c in zip(pt.part, pt.cls)]
    md_table("2025 fleet by part and class: targets (F's shares x dots), F's own 2025 counts, and the fleet", pt,
             {"target": "{:,}", "F_vehicles_2025": "{:,.1f}", "fleet": "{:,}"})
    nt = notes.assign(part=notes.muni_code.map(part_of)).groupby(["part", "cls"])[["base_2024", "survivors", "intake", "target"]].sum().reset_index()
    md_table("Survivors of the aged 2024 fleet and intake of model years 2025-2026, by part and class", nt,
             {c: "{:,.1f}" for c in ("base_2024", "survivors", "intake")} | {"target": "{:,}"})
    sc = notes[notes.note != ""].merge(dots[["muni_code", "muni_name", "part", "dots"]], on="muni_code")
    md_table("Municipality x class cells with a note (survivors scaled down, or the intake split by a wider template)",
             sc[["muni_code", "muni_name", "part", "cls", "base_2024", "survivors", "target", "intake", "note"]] if len(sc) else pd.DataFrame({"none": []}),
             {"base_2024": "{:,.1f}", "survivors": "{:,.1f}", "intake": "{:,.1f}", "target": "{:,}"})
    gp = F.pivot_table(index="part", columns="group", values="vehicles", aggfunc="sum", fill_value=0)[GROUPS].reset_index()
    md_table("2025 fleet by part and group", gp, {g: "{:,}" for g in GROUPS})
    F["age_2025"] = 2025 - F.model_year
    F["band"] = pd.cut(F.age_2025, [-2, 4, 9, 14, 19, 29, 34, 39, 9999], labels=["-1 to 4", "5-9", "10-14", "15-19", "20-29", "30-34", "35-39", "40+"])
    ab = F.pivot_table(index="band", columns="group", values="vehicles", aggfunc="sum", fill_value=0, observed=False)[GROUPS]
    ab["all"] = ab.sum(axis=1)
    md_table("2025 fleet of the 82 by age at the end of 2025 and group", ab.reset_index(), {c: "{:,}" for c in GROUPS + ["all"]})
    INFO["F"] = F
    INFO["T"] = T
    INFO["notes"] = notes

    # --- 2. the model's totals by year
    F = F.copy()
    res = {}
    for ver in ("pooled", "latest5"):
        n = F.vehicles.astype(float).values
        g = F.group.values
        my = F.model_year.values
        rows, Y = [{"year": 2025, "remaining": n.sum(), "departures": np.nan}], 2025
        states = {2025: n.copy()}
        while Y < 3000:
            hzv = np.array([h(ver, gg, Y - m) for gg, m in zip(g, my)])
            nn = n * (1 - hzv)
            Y += 1
            rows.append({"year": Y, "remaining": nn.sum(), "departures": n.sum() - nn.sum()})
            n = nn
            states[Y] = n.copy()
            if ver == "pooled" and rows[-1]["departures"] < 0.01 * rows[-2]["remaining"] and "end" not in INFO:
                INFO["end"] = Y
            if Y >= INFO.get("end", 9999) and Y >= 2026:
                break
        res[ver] = (pd.DataFrame(rows), states)
    end = INFO["end"]
    tot = pd.DataFrame({"year": res["pooled"][0].year, "pooled": res["pooled"][0].remaining.values})
    tot = tot.merge(res["latest5"][0][["year", "remaining"]].rename(columns={"remaining": "latest5"}), on="year", how="left")
    tot = tot[tot.year <= end]
    tot.to_csv(HERE / "fadeout_totals_by_year.csv", index=False)
    check(tot.year.min() == 2025 and tot.year.max() == end and (np.diff(tot.pooled) <= 1e-9).all() and (np.diff(tot.latest5) <= 1e-9).all(),
          f"fade-out totals: 2025 to the end year {end}, never rising, both versions")
    p = res["pooled"][0]
    d_end = p[p.year == end].iloc[0]
    d_prev = p[p.year == end - 1].iloc[0]
    check(d_end.departures < 0.01 * d_prev.remaining and all(
        p[(p.year > 2025) & (p.year < end)].departures.values >= 0.01 * p[(p.year >= 2025) & (p.year < end - 1)].remaining.values),
        f"end year {end}: the first year end with the pooled model's departures below 1 % of the vehicles remaining at its start "
        f"({d_end.departures:,.1f} of {d_prev.remaining:,.1f} = {100 * d_end.departures / d_prev.remaining:.3f} %)")
    p["pct_of_start"] = 100 * p.departures / p.remaining.shift(1)
    l5 = res["latest5"][0]
    l5["pct_of_start"] = 100 * l5.departures / l5.remaining.shift(1)
    yt = p[["year", "remaining", "departures", "pct_of_start"]].merge(
        l5[["year", "remaining", "departures", "pct_of_start"]], on="year", suffixes=("_pooled", "_latest5"))
    yt = yt[yt.year <= end]
    md_table(f"The model's totals by year for the 82, 2025 to the end year {end} (expected values)", yt,
             {c: ("{:,.1f}" if "pct" not in c else "{:.3f}") for c in yt.columns if c != "year"})
    rem = []
    for ver in ("pooled", "latest5"):
        st = res[ver][1][end]
        R = F.assign(remaining=st, age_end=end - F.model_year)
        R["band"] = pd.cut(R.age_end, [-1, 9, 19, 29, 34, 39, 49, 59, 9999],
                           labels=["0-9", "10-19", "20-29", "30-34", "35-39", "40-49", "50-59", "60+"])
        for gname, d in list(R.groupby("group")) + [("all groups", R)]:
            for b, v in d.groupby("band", observed=False).remaining.sum().items():
                rem.append({"version": ver, "group": gname, "band": str(b), "remaining": v})
            rem.append({"version": ver, "group": gname, "band": "all ages", "remaining": d.remaining.sum()})
            rem.append({"version": ver, "group": gname, "band": "share aged 35+ (%)",
                        "remaining": 100 * d[d.age_end >= 35].remaining.sum() / d.remaining.sum()})
    rem = pd.DataFrame(rem)
    rem.to_csv(HERE / "fadeout_remaining_end_year.csv", index=False)
    for ver in ("pooled", "latest5"):
        x = rem[rem.version == ver].pivot_table(index="band", columns="group", values="remaining", sort=False)[GROUPS + ["all groups"]]
        md_table(f"Remaining at the end of {end}, {ver} hazards, by group and age band at the end of {end} (expected values)",
                 x.reset_index(), {c: "{:,.1f}" for c in GROUPS + ["all groups"]})
    INFO["tot"] = tot
    INFO["rem"] = rem
    for y in (2026, 2030, 2035, 2040, 2050):
        if y <= end:
            INFO[f"t{y}"] = tot[tot.year == y].iloc[0]

    MD.insert(0, "# Generated tables, lifespan model phase 2 (written by fleet_2025.py; do not edit)\n")
    MD.append("\n### Notes\n")
    MD.append(f"- dots of pool R outside the 15 polygons (assigned to the nearest): {INFO['r_outside']:,}"
              + (f" (largest distance {INFO['r_outside_maxdist']:.1f} m; inside Montréal's polygon: {INFO['r_outside_in_montreal']:,})" if INFO["r_outside"] else ""))
    MD.append(f"- municipalities with dots but no 2025 share in F's file (given their part's shares): {INFO['blank_share']}")
    MD.append(f"- 2024 vehicles of the 82 left without a type by the inference, spread over group x class: {INFO['unassigned_82']:,.1f} "
              f"(of which spread municipality-wide for want of the same model year: {INFO['unassigned_fallback_muni']:,.1f})")
    MD.append(f"- 2024 vehicles of the 82 with no valid model year, given their municipality's age distribution: {INFO['nomy_82']:,.1f} "
              f"({', '.join(f'{k}: {v:,.1f}' for k, v in INFO['nomy_82_by_reason'].items())}; spread by the whole municipality's "
              f"model years for want of the same group x class: {INFO['nomy_fallback_muni']:,.1f})")
    MD.append(f"- the 82's 2024 base {INFO['base_total']:,.1f}; survivors after one year of the pooled hazard {INFO['surv_total']:,.1f}")
    MD.append("- class totals of the 82 in 2024, type|fuel inference (unassigned before spreading): "
              + "; ".join(f"{k} {v:,.1f}" for k, v in INFO["tf_raw"].items())
              + "; the fuel inference alone: " + "; ".join(f"{k} {v:,.1f}" for k, v in INFO["fuel_only"].items()))
    (HERE / "L_report_phase2_tables.md").write_text("\n".join(MD) + "\n")
    OUTCACHE.mkdir(parents=True, exist_ok=True)
    for fn in ("fleet_2025_by_municipality.csv", "fadeout_totals_by_year.csv"):
        shutil.copyfile(HERE / fn, OUTCACHE / fn)
    ok(f"outputs written; copies of the fleet and the totals in {OUTCACHE}")
    print(f"END YEAR {end}; remaining pooled {tot.pooled.iloc[-1]:,.1f}; latest5 {tot.latest5.iloc[-1]:,.1f}")


if __name__ == "__main__":
    main()
