"""Lifespan model, phase 1: how long registered vehicles stay registered in Québec, by vehicle group and age.

Builder « L », December 10, 2026. Protocol: ../../PROTOCOL_region_video_enhanced.md, section 5 (5.2 the model, 5.4 the
hold-out fixed in advance, 5.5 the hazards for later use). Phase 1 stops after the hold-out and the curves: no 2025 fleet
is built here and no video file is touched.

Data: the SAAQ's files, one row per vehicle registered on December 31 (Parquet copies made by
this repository's scripts/ingest.py). 2011-2022 open data (type, class, make, model year, fuel from
2017, municipality). 2023-2024 released files (make, model, model year, municipality, region; NO type, NO fuel): type is
taken as EXPECTED counts by the pipeline's own inference (scripts/infer.py, imported, not modified: setup() and infer()
are called exactly as infer.py's final() calls them, reference years 2020-2022).

Method (fixed by the brief):
  groups      every TYP_VEH_CATEG_USA code mapped to four groups (group_mapping.csv)
  unit        Québec as a whole; age = file year - model year; rows with no model year (or a model year below 1900: the
              released files' « 0 » and other impossible values) or a model year above file year + 1 are left out,
              counted by year (excluded_rows_by_year.csv)
  hazard      h(g, a) = max(0, 1 - SUM N(t+1, a+1) / SUM N(t, a)) over a window's transitions (pooled, then capped);
              ages 40 and over pooled into one cell (age 40 = « 40+ »)
  hold-out    fitted on 2011->2012 ... 2018->2019; each (group, model year) cohort of the 2019 file carried to 2020-2024
  criterion   (fixed in advance) the automobiles and light trucks of the 2019 fleet still registered in 2024 predicted
              within +-3 % for Québec
  refinements (i) fuel class x age, (ii) make x age band: tested and reported, not adopted here
  fitted      hazards 2019->2024 (latest five) and 2011->2024 (all); survival curves, ages 0-60; the tail

Run:  python lifespan_model.py      (about a minute; prints « ASSERT OK: ... » lines)
Writes, in this folder: group_mapping.csv, excluded_rows_by_year.csv, hazards_by_group_age_<window>.csv (2011-2019,
2017-2019, 2019-2024, 2011-2024, and a sensitivity), capped_cells.csv, holdout_2019_to_2024.csv,
holdout_refinements.csv, hazards_refinement_fuel_2017-2019.csv, survival_curves.csv, survival_key_ages.csv,
survival_curves.png, tail_tables.csv, diagnostic_hazards_by_transition.csv and holdout_diagnostics.csv (diagnostics
not in the brief), L_report_tables.md (every table quoted in L_report.md, generated).
"""
import math
import subprocess
import sys

sys.dont_write_bytecode = True          # nothing written into the pipeline repository (no __pycache__)
from pathlib import Path                 # noqa: E402

REPO = Path(__file__).resolve().parents[4]   # this repository (Quebec-vehicle-registrations)
sys.path.insert(0, str(REPO / "scripts"))

import duckdb                            # noqa: E402
import numpy as np                       # noqa: E402
import pandas as pd                      # noqa: E402

import infer as INF                      # noqa: E402  (the pipeline's own inference, imported unchanged)
import paths                             # noqa: E402

OUT = Path(__file__).resolve().parent
CMM_FILE = Path("VLR_CACHE/region/csd_82_32188.parquet")   # placeholder VLR_CACHE: the 82 municipalities' polygons, written by scripts/video/prep_layers.py into the working folder
DOC_PDF = Path("SAAQ_DOC/vehicules-circulation-documentation.pdf")   # placeholder SAAQ_DOC: the SAAQ's documentation of its open data on vehicles in circulation (Données Québec); not redistributed
TABLES = REPO / "derived" / "tables"

POOL = 40                                # ages 40 and over: one cell
BASE = 2019                              # the hold-out's base file
TEST_YEARS = [2020, 2021, 2022, 2023, 2024]
CRIT_TOL = 3.0                           # per cent, fixed in advance
AU = "automobiles and light trucks"
G2, G3, G4 = "motorcycles and mopeds", "off-road vehicles", "buses, heavy and other"
GROUP_ORDER = [AU, G2, G3, G4]
UNASSIGNED = "unassigned (2023-2024 inference, no type)"
ALLC = "all cohorts present in the 2019 file (model years <= 2020)"
MAIN = "group x age, fitted 2011-2019"

# Type codes: the meaning as printed in the SAAQ's documentation (version of 2023-11-30, variable TYP_VEH_CATEG_USA) and
# the group. The group follows the KIND of vehicle the code names, as the SAAQ's own published tables group them (file
# 03.06.35334: « tool vehicles » is a group of its own, by type, not by class). No code is split between two groups, so
# class is not needed (see the note on VO).
CODES = [
    ("AU", "Automobile ou camion léger", AU, "all classes (PAU, CAU, RAU, HAU, COT; taxis are AU)"),
    ("MC", "Motocyclette", G2, ""),
    ("CY", "Cyclomoteur", G2, ""),
    ("MN", "Motoneige", G3, ""),
    ("VT", "Véhicule tout-terrain", G3, ""),
    ("NV", "Autres véhicules hors route", G3, "printed: « Pour usage hors route seulement et qui n'est pas du type MN, VT ou VO »"),
    ("AB", "Autobus", G4, "includes school buses (class TAS)"),
    ("CA", "Camion ou tracteur routier", G4, ""),
    ("HM", "Habitation motorisée", G4, "motorhomes: a type of its own, not AU"),
    ("VO", "Véhicule-outil", G4, "tool vehicles (tractors, loaders): 82 % class HVO (off the road network) and 18 % CVO in 2022, "
     "the same makes in both classes (JOHND, KUBOT, CATER, CASE ...); kept whole by type, as the SAAQ's « tool vehicles » "
     "group; moving it to « off-road vehicles » is the owner's call"),
    ("SN", "Souffleuse à neige", G4, "no model year in any row: always left out"),
    ("AT", "Aucun type spécifique", G4, "removable plates (prefix X; make AMOVI): no model year in any row: always left out"),
]
GROUP_OF = {c: g for c, _, g, _ in CODES}
FUEL_CLASS_SQL = "CASE WHEN fuel = 'L' THEN 'bev' WHEN fuel IN ('H', 'W') THEN 'hybrid' ELSE 'other' END"
BANDS = [(-1, -1, "-1 (next model year)"), (0, 4, "0-4"), (5, 9, "5-9"), (10, 14, "10-14"), (15, 19, "15-19"),
         (20, 29, "20-29"), (30, 99999, "30+")]

MD = []                                  # the generated tables (L_report_tables.md)
INFO = {}


def ok(msg):
    print("ASSERT OK: " + msg, flush=True)


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)
    ok(msg)


def band_of(a):
    for lo, hi, lab in BANDS:
        if lo <= a <= hi:
            return lab
    raise ValueError(a)


def to_md(df):
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in df.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |")
    return "\n".join(out)


def md_table(title, df, floatfmt=None):
    d = df.copy()
    for c, f in (floatfmt or {}).items():
        if c in d:
            d[c] = d[c].map(lambda v, f=f: "" if pd.isna(v) else f.format(v))
    MD.extend([f"\n### {title}\n", to_md(d), ""])


# ----------------------------------------------------------------------------------------------------------------------
# 1. Data: cohorts by year, type, fuel class, make, model year and membership of the 82 municipalities
# ----------------------------------------------------------------------------------------------------------------------
def load():
    pdf = subprocess.run(["pdftotext", "-layout", str(DOC_PDF), "-"], capture_output=True, text=True).stdout
    for c, m, g, _ in CODES:
        assert m in pdf, (c, m)
    ok(f"every meaning in group_mapping.csv is found as printed in {DOC_PDF.name}")

    con = duckdb.connect()
    con.execute("SET threads=16")
    INF.setup(con)                                       # the pipeline's cells table (both sources, curated vocabulary)
    cmm = pd.read_parquet(CMM_FILE, columns=["muni_code", "muni_name", "part"])
    check(len(cmm) == 82 and cmm.muni_code.is_unique, f"the CMM file lists 82 distinct municipality codes ({CMM_FILE.name})")
    con.register("cmm_codes", cmm[["muni_code"]])
    con.execute("CREATE TABLE cmm AS SELECT DISTINCT muni_code FROM cmm_codes")
    rows = dict(con.execute("SELECT year, sum(n) FROM cells GROUP BY 1").fetchall())
    summ = pd.read_csv(TABLES / "ingest_summary.csv")
    for r in summ.itertuples():
        assert rows[r.year] == r.n_rows, (r.year, rows[r.year], r.n_rows)
    ok("cells table: rows per year equal the files' row counts in ingest_summary.csv, 2011-2024 "
       f"(2019: {rows[2019]:,}; 2024: {rows[2024]:,})")

    parts = [f"""SELECT year, vtype, CASE WHEN year >= 2017 THEN {FUEL_CLASS_SQL} END AS fclass,
                 CASE WHEN vtype = 'AU' THEN make END AS make, model_year,
                 coalesce(muni_code IN (SELECT muni_code FROM cmm), false) AS cmm, sum(n) AS n
                 FROM cells WHERE source = 'open' GROUP BY ALL"""]
    inferred = {}
    for T in paths.ACCESS_YEARS:
        INF.infer(con, "vtype", T, [2020, 2021, 2022], f"inf_{T}")        # as infer.py final() does
        con.execute(f"CREATE TABLE tgt_{T} AS SELECT id, make FROM tgt")
        inferred[T] = con.execute(f"SELECT muni_code, value, sum(n) AS n FROM inf_{T} GROUP BY ALL").df()
        parts.append(f"""SELECT {T} AS year, i.value AS vtype, CAST(NULL AS VARCHAR) AS fclass,
                         CASE WHEN i.value = 'AU' THEN t.make END AS make, i.model_year,
                         coalesce(i.muni_code IN (SELECT muni_code FROM cmm), false) AS cmm, sum(i.n) AS n
                         FROM inf_{T} i JOIN tgt_{T} t USING (id) GROUP BY ALL""")
    N = con.execute(" UNION ALL ".join(parts)).df()
    con.close()
    N["n"] = N.n.astype(float)
    N["model_year"] = N.model_year.astype(float)
    INFO["type_all_rows"] = {T: {("" if k is None else k): v for k, v in d.groupby(d.value.fillna("")).n.sum().items()}
                             for T, d in inferred.items()}

    # --- asserts on the inferred years: rows, and the existing inferred type totals (type_by_year_quebec.csv)
    tq = pd.read_csv(TABLES / "type_by_year_quebec.csv", dtype={"vtype": str}, keep_default_na=False)
    for T in paths.ACCESS_YEARS:
        s = N[N.year == T].n.sum()
        check(abs(s - rows[T]) < 1e-3, f"{T}: expected type counts add to the file's {rows[T]:,} rows (sum {s:,.3f})")
        m = inferred[T].copy()            # reproduce series.py: by (municipality, type) rounded to 0.1, summed, rounded
        m["n"] = m.n.round(1)
        mine = m.assign(value=m.value.fillna("")).groupby("value").n.sum().round(0)
        theirs = tq[(tq.year == T) & (tq.basis == "inferred")].set_index("vtype").n
        d = (mine.reindex(theirs.index) - theirs).abs()
        check(set(mine.index) == set(theirs.index) and d.max() <= 1,
              f"{T}: inferred totals by type equal type_by_year_quebec.csv for all {len(theirs)} types incl. unassigned "
              f"(largest difference {d.max():.0f}; AU {mine['AU']:,.0f})")
    for T in range(2011, 2023):
        mine = N[N.year == T].groupby("vtype").n.sum()
        theirs = tq[(tq.year == T)].set_index("vtype").n
        assert (mine.reindex(theirs.index) - theirs).abs().max() < 0.5, T
    ok("2011-2022: the files' totals by type equal type_by_year_quebec.csv in every year and type")

    N["vtype"] = N.vtype.fillna("")
    unknown = set(N.vtype.unique()) - set(GROUP_OF) - {""}
    check(not unknown, "every type code in the files is in the mapping (no unknown code)")
    N["grp"] = N.vtype.map(GROUP_OF).fillna(UNASSIGNED)
    tot = N.groupby("year").n.sum()
    check(all(abs(tot[y] - rows[y]) < 1e-3 for y in rows), "groups (incl. unassigned) add to the row count of every file")
    for T in paths.ACCESS_YEARS:
        g = N[N.year == T].groupby("grp").n.sum()
        t = INFO["type_all_rows"][T]
        assert abs(g[AU] - t["AU"]) < 1e-3 and abs(g[G2] - t["MC"] - t["CY"]) < 1e-3
    ok("2023-2024: group sums by model year add back to the inferred type totals (AU; MC + CY)")

    # --- exclusions
    my = N.model_year
    N["excl"] = np.where(my.isna() | (my < 1900), "no model year (missing, or below 1900)",
                         np.where(my > N.year + 1, "model year above file year + 1", ""))
    ex = N[N.excl != ""].groupby(["year", "excl"]).n.sum().unstack(fill_value=0)
    ex["all rows"] = tot
    ex = ex.reset_index()
    ex.to_csv(OUT / "excluded_rows_by_year.csv", index=False)
    exg = N[N.excl != ""].groupby(["year", "grp"]).n.sum().unstack(fill_value=0).reset_index()
    md_table("Rows left out, by year (all groups)", ex, {c: "{:,.0f}" for c in ex.columns if c != "year"})
    md_table("Rows left out, by year and group", exg, {c: "{:,.0f}" for c in exg.columns if c != "year"})
    # the released files' model years below 1900, as found
    INFO["odd"] = N[(N.year >= 2023) & (N.model_year < 1900)].groupby("year").n.sum()

    t22 = N[N.year == 2022].groupby("vtype").n.sum()
    gm = pd.DataFrame([{"code": c, "meaning_as_printed": m, "group": g, "vehicles_2022": int(t22.get(c, 0)), "note": nt}
                       for c, m, g, nt in CODES])
    gm.to_csv(OUT / "group_mapping.csv", index=False)
    check(gm.vehicles_2022.sum() == rows[2022], f"group_mapping.csv: the 2022 counts add to the 2022 file ({rows[2022]:,})")

    INFO["unassigned"] = N[N.grp == UNASSIGNED].groupby("year").n.sum()
    INFO["rows"] = rows
    N = N[N.excl == ""].drop(columns="excl")
    N["model_year"] = N.model_year.astype(int)
    N["age"] = N.year - N.model_year
    check(N.age.min() == -1, "after the exclusions the youngest age is -1 (model year = file year + 1)")
    return N, gm


# ----------------------------------------------------------------------------------------------------------------------
# 2. Hazards and the chained survival
# ----------------------------------------------------------------------------------------------------------------------
def bandmap(a):
    return pd.Series(np.asarray(a)).map(band_of).values


def cell(age, agemap):
    a = np.minimum(np.asarray(age), POOL)
    return agemap(a) if agemap else a


def fit(N, keys, t0, t1, agemap=None):
    """Hazards over the transitions t -> t+1 for t0 <= t < t1: by keys and age cell (the age, 40+ pooled, or a band)."""
    a = N[(N.year >= t0) & (N.year < t1)]
    b = N[(N.year > t0) & (N.year <= t1) & (N.age >= 0)]
    D = a.assign(cellage=cell(a.age, agemap)).groupby(keys + ["cellage"]).n.sum()
    U = b.assign(cellage=cell(b.age - 1, agemap)).groupby(keys + ["cellage"]).n.sum()
    H = pd.concat({"n_start": D, "n_next": U}, axis=1).fillna(0).reset_index()
    with np.errstate(divide="ignore", invalid="ignore"):
        H["ratio"] = np.where(H.n_start > 0, H.n_next / H.n_start, np.nan)
    H["hazard"] = (1 - H.ratio).clip(lower=0)
    H["capped"] = H.ratio > 1
    H["no_start"] = H.n_start == 0
    return H


def carry(C0, H, keys, base, years, fallback=None, agemap=None):
    """Carry the base-year cohorts (C0: identifying columns + model_year + n) forward with the hazards H (keys + cellage).
    fallback: (H2, keys2) where H has no cell. A cell missing in both: no departure, counted in no_hazard."""
    ids = [c for c in C0.columns if c != "n"]
    s = C0.copy().reset_index(drop=True)
    s["pred"] = s.n.astype(float)
    s["no_hazard"] = 0.0
    out = []
    h = H[keys + ["cellage", "hazard"]]
    for k, Y in enumerate(years):
        s["cellage"] = cell(base - s.model_year.values + k, agemap)
        m = s.merge(h, on=keys + ["cellage"], how="left")
        if fallback is not None:
            H2, k2 = fallback
            f = s.merge(H2[k2 + ["cellage", "hazard"]], on=k2 + ["cellage"], how="left").hazard.values
            m["hazard"] = m.hazard.fillna(pd.Series(f, index=m.index))
        miss = m.hazard.isna().values
        s["no_hazard"] = s.no_hazard + np.where(miss, s.pred, 0)
        s["pred"] = s.pred * (1 - m.hazard.fillna(0).values)
        out.append(s.assign(year=Y)[ids + ["year", "pred", "no_hazard"]].copy())
    return pd.concat(out, ignore_index=True)


def survival(H, version, agemax=60):
    rows = []
    for g in GROUP_ORDER:
        h = H[H.grp == g].set_index("cellage").hazard
        S = 1.0
        for a in range(0, agemax + 1):
            ha = float(h.get(min(a, POOL), 0.0))
            rows.append({"version": version, "group": g, "age": a, "survival": S, "hazard_at_age": ha})
            S *= 1 - ha
    return pd.DataFrame(rows)


def key_ages(S, thresholds=(0.5, 0.1, 0.05, 0.01)):
    out = []
    for (v, g), d in S.groupby(["version", "group"], sort=False):
        d = d.sort_values("age")
        r = {"version": v, "group": g}
        for th in thresholds:
            tag = f"{th * 100:g}pct"
            below = d[d.survival <= th]
            if below.empty:                   # past 60 the pooled 40+ hazard is constant: S(a) = S(40) (1 - h40)^(a - 40)
                s40 = float(d[d.age == POOL].survival.iloc[0])
                h40 = float(d[d.age == POOL].hazard_at_age.iloc[0])
                if h40 <= 0:
                    r[f"age_{tag}_first_at_or_below"] = "never (40+ hazard is 0)"
                    r[f"age_{tag}_interpolated"] = np.nan
                else:
                    x = POOL + math.log(th / s40) / math.log(1 - h40)
                    r[f"age_{tag}_first_at_or_below"] = f"{math.ceil(x)} (past 60, by the 40+ hazard)"
                    r[f"age_{tag}_interpolated"] = round(x, 2)
                continue
            a = int(below.age.iloc[0])
            s1 = float(below.survival.iloc[0])
            s0 = float(d[d.age == a - 1].survival.iloc[0]) if a > 0 else 1.0
            frac = (math.log(s0) - math.log(th)) / (math.log(s0) - math.log(s1)) if s0 > s1 else 0.0
            r[f"age_{tag}_first_at_or_below"] = a
            r[f"age_{tag}_interpolated"] = round(a - 1 + frac, 2)
        out.append(r)
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------------------------------------------------
# 3. The hold-out
# ----------------------------------------------------------------------------------------------------------------------
def compare(pred, N, keys, mask, base=BASE):
    """Predicted against actual for the base year's cohorts (keys + model_year present in the base file)."""
    C0 = N[mask & (N.year == base)].groupby(keys + ["model_year"]).n.sum().reset_index()
    act = N[mask & N.year.isin(TEST_YEARS)].groupby(keys + ["model_year", "year"]).n.sum().rename("actual").reset_index()
    j = pred.merge(act, on=keys + ["model_year", "year"], how="left").fillna({"actual": 0})
    j = j.merge(C0.rename(columns={"n": "n_base"}), on=keys + ["model_year"])
    j["age_in_base"] = base - j.model_year
    j["band"] = j.age_in_base.map(band_of)
    present = C0.set_index(keys + ["model_year"]).index
    a2 = act[act.model_year <= base + 1]
    absent = a2[~a2.set_index(keys + ["model_year"]).index.isin(present)].groupby(keys + ["year"]).actual.sum()
    return j, absent


def summarise(j, keys, scope, model, single=()):
    rows = []

    def add(d, breakdown, value):
        g = d.groupby(keys + ["year"])[["n_base", "pred", "actual", "no_hazard"]].sum().reset_index()
        for r in g.to_dict("records"):
            rows.append({**{k: r[k] for k in keys}, "scope": scope, "model": model, "year": r["year"], "breakdown": breakdown,
                         "value": value, "n_2019": r["n_base"], "predicted": r["pred"], "actual": r["actual"],
                         "pred_minus_actual": r["pred"] - r["actual"],
                         "pct_error": 100 * (r["pred"] - r["actual"]) / r["actual"] if r["actual"] else np.nan,
                         "vehicles_without_hazard_cell": r["no_hazard"],
                         "actual_basis": "types recorded" if r["year"] <= 2022 else "types inferred (expected counts)"})
    add(j, ALLC, "all")
    add(j[j.model_year <= BASE], "model years <= 2019", "all")
    add(j[j.age_in_base >= 2], "cohorts aged 2 or more in 2019 (model years <= 2017)", "all")
    for _, _, lab in BANDS:
        add(j[j.band == lab], "age band in 2019", lab)
    for my in single:
        add(j[j.model_year == my], "single model year", str(my))
    return pd.DataFrame(rows)


def published_scale():
    """Factors bringing each group's inferred 2023-2024 total (all rows) to the SAAQ's published group totals."""
    pub = pd.read_csv(TABLES / "published_quebec_2023_2025.csv")
    pub = pub[(pub.use == "all uses") & (pub.fuel == "all")].set_index(["year", "vehicle_group"]).vehicles
    scale, cmp_ = {}, []
    for T in paths.ACCESS_YEARS:
        t = INFO["type_all_rows"][T]
        au_p = pub[(T, "automobiles and light trucks")]
        g2_p = pub[(T, "motorcycles")] + pub[(T, "mopeds")]
        g3_p = pub[(T, "snowmobiles")] + pub[(T, "all-terrain vehicles")] + t.get("NV", 0)
        g4_p = pub[(T, "all vehicles")] - au_p - g2_p - g3_p
        inf = {AU: t["AU"], G2: t["MC"] + t["CY"], G3: t["MN"] + t["VT"] + t.get("NV", 0),
               G4: sum(t.get(c, 0) for c in ("AB", "CA", "HM", "VO", "SN", "AT"))}
        pubg = {AU: au_p, G2: g2_p, G3: g3_p, G4: g4_p}
        scale[T] = {g: pubg[g] / inf[g] for g in GROUP_ORDER}
        for g in GROUP_ORDER:
            cmp_.append({"year": T, "group": g, "inferred_all_rows": inf[g], "published": pubg[g], "factor": scale[T][g]})
        cmp_.append({"year": T, "group": "unassigned", "inferred_all_rows": t.get("", 0), "published": np.nan, "factor": np.nan})
    c = pd.DataFrame(cmp_)
    c["inferred_minus_published"] = c.inferred_all_rows - c.published
    c["pct"] = 100 * c.inferred_minus_published / c.published
    return scale, c


# ----------------------------------------------------------------------------------------------------------------------
def main():
    N, gm = load()
    rows = INFO["rows"]
    G = N[N.grp.isin(GROUP_ORDER)].copy()
    md_table("Group mapping (group_mapping.csv)", gm.drop(columns="note"), {"vehicles_2022": "{:,}"})
    un = INFO["unassigned"]
    md_table("Vehicles the 2023-2024 inference leaves without a type (« unassigned »; in no group)",
             pd.DataFrame({"year": un.index, "unassigned_rows": un.values, "pct_of_file": [100 * un[y] / rows[y] for y in un.index]}),
             {"unassigned_rows": "{:,.0f}", "pct_of_file": "{:.2f}"})

    # ---- cohorts.py reproduced (same logic: automobiles and light trucks, ages 3-25, three periods)
    cr = pd.read_csv(TABLES / "cohort_retention.csv")
    cr = cr[cr.scope == "Québec"]
    for name, (t0, t1) in {"2011 to 2016": (2011, 2016), "2016 to 2021": (2016, 2021), "2021 to 2024": (2021, 2024)}.items():
        h = fit(G[G.grp == AU], ["grp"], t0, t1).set_index("cellage")
        c = cr[cr.period == name].set_index("age_at_start")
        d = (h.loc[c.index, "ratio"] - c.retention).abs().max()
        check(d < 1.5e-4, f"cohorts.py reproduced: AU retention ages 3-25, {name}, within 0.00015 of cohort_retention.csv "
              f"(largest difference {d:.6f})")

    # ---- hazards for four windows
    WIN = {"2011-2019": (2011, 2019), "2017-2019": (2017, 2019), "2019-2024": (2019, 2024), "2011-2024": (2011, 2024)}
    order = {g: i for i, g in enumerate(GROUP_ORDER)}
    H, caps = {}, []
    for w, (t0, t1) in WIN.items():
        h = fit(G, ["grp"], t0, t1)
        h["window"] = f"transitions {t0}->{t0 + 1} ... {t1 - 1}->{t1}"
        h["age_label"] = h.cellage.map(lambda a: "40+" if a == POOL else str(a))
        h["basis"] = "includes inferred types (2023-2024)" if t1 > 2022 else "types recorded"
        h = h.assign(_o=h.grp.map(order)).sort_values(["_o", "cellage"]).drop(columns="_o").reset_index(drop=True)
        h.rename(columns={"grp": "group", "cellage": "age"})[
            ["group", "age", "age_label", "n_start", "n_next", "ratio", "hazard", "capped", "no_start", "window", "basis"]
        ].to_csv(OUT / f"hazards_by_group_age_{w}.csv", index=False)
        H[w] = h
        check(h.hazard.dropna().between(0, 1).all() and (h.cellage.max() == POOL),
              f"window {w}: {len(h)} cells, every hazard between 0 and 1, ages -1 to 40+")
        for r in h[h.capped | h.no_start].itertuples():
            caps.append({"window": w, "group": r.grp, "age": r.age_label, "n_start": r.n_start, "n_next": r.n_next,
                         "ratio": r.ratio, "note": "no vehicle at the start" if r.no_start else "ratio > 1: hazard set to 0"})
    caps = pd.DataFrame(caps)
    caps.to_csv(OUT / "capped_cells.csv", index=False)
    INFO["caps"] = caps
    md_table("Every cell where the cap applied (ratio > 1, hazard set to 0), group x age, the four windows", caps,
             {"n_start": "{:,.0f}", "n_next": "{:,.0f}", "ratio": "{:.4f}"})
    for w in WIN:
        hz = H[w].pivot_table(index="cellage", columns="grp", values="hazard")[GROUP_ORDER].reset_index()
        hz["cellage"] = hz.cellage.map(lambda a: "40+" if a == POOL else str(a))
        md_table(f"Hazards by group and age, window {w}", hz.rename(columns={"cellage": "age"}), {g: "{:.4f}" for g in GROUP_ORDER})

    # ---- the hold-out: hazards 2011-2019, the 2019 cohorts carried to 2020-2024
    H0 = H["2011-2019"]
    C0 = G[G.year == BASE].groupby(["grp", "model_year"]).n.sum().reset_index()
    pred = carry(C0, H0, ["grp"], BASE, TEST_YEARS)
    check((pred.pred >= 0).all() and pred.no_hazard.sum() == 0, "predictions never negative; every cohort found its hazard cell")
    p1 = pred[pred.year == BASE + 1].merge(C0, on=["grp", "model_year"])
    check((p1.pred <= p1.n + 1e-9).all(), "no cohort grows in the model (every 2020 prediction <= its 2019 count)")
    allmask = pd.Series(True, index=G.index)
    j, absent = compare(pred, G, ["grp"], allmask)
    HO = summarise(j, ["grp"], "Québec", MAIN, single=range(2010, 2021))
    cm = G.cmm
    C0c = G[cm & (G.year == BASE)].groupby(["grp", "model_year"]).n.sum().reset_index()
    jc, absentc = compare(carry(C0c, H0, ["grp"], BASE, TEST_YEARS), G, ["grp"], cm)
    HOc = summarise(jc, ["grp"], "CMM, 82 municipalities (context)", MAIN + " on Québec")
    scale, pc = published_scale()
    md_table("Inferred group totals of 2023-2024 (all rows; unassigned apart) against the SAAQ's published counts "
             "(published_quebec_2023_2025.csv; off-road = snowmobiles + all-terrain as published + NV as inferred; "
             "buses, heavy and other = the rest of the published total)", pc,
             {"inferred_all_rows": "{:,.0f}", "published": "{:,.0f}", "inferred_minus_published": "{:+,.0f}",
              "pct": "{:+.2f}", "factor": "{:.4f}"})
    sc = j.copy()
    sc["actual"] = sc.actual * np.array([scale.get(y, {}).get(g, 1.0) for y, g in zip(sc.year, sc.grp)])
    HOs = summarise(sc, ["grp"], "Québec", MAIN + "; actual 2023-2024 scaled to the published group totals (sensitivity)")
    ho = pd.concat([HO, HOc, HOs], ignore_index=True).rename(columns={"grp": "group"})
    ho.to_csv(OUT / "holdout_2019_to_2024.csv", index=False)

    crit = ho[(ho.group == AU) & (ho.scope == "Québec") & (ho.model == MAIN) & (ho.year == 2024) & (ho.breakdown == ALLC)].iloc[0]
    INFO["crit"] = crit
    print(f"\nCRITERION: AU, Québec, 2024, cohorts present in 2019: predicted {crit.predicted:,.0f}, actual {crit.actual:,.0f}, "
          f"error {crit.pct_error:+.2f} % -> {'WITHIN' if abs(crit.pct_error) <= CRIT_TOL else 'OUTSIDE'} +-3 %\n", flush=True)
    fmt = {"n_2019": "{:,.0f}", "predicted": "{:,.0f}", "actual": "{:,.0f}", "pred_minus_actual": "{:+,.0f}", "pct_error": "{:+.2f}"}
    cols = ["group", "year", "n_2019", "predicted", "actual", "pred_minus_actual", "pct_error", "actual_basis"]
    for scope, model in (("Québec", MAIN), ("CMM, 82 municipalities (context)", MAIN + " on Québec")):
        for bd in (ALLC, "model years <= 2019", "cohorts aged 2 or more in 2019 (model years <= 2017)"):
            d = ho[(ho.scope == scope) & (ho.model == model) & (ho.breakdown == bd)]
            md_table(f"Hold-out, {scope}, {bd}: by group and year", d[cols], fmt)
    d = ho[(ho.scope == "Québec") & (ho.model == MAIN) & (ho.breakdown == "age band in 2019")]
    for yr in (2022, 2024):
        md_table(f"Hold-out, Québec, by group and age band in 2019, year {yr}",
                 d[d.year == yr][["group", "value"] + cols[2:]].rename(columns={"value": "age band in 2019"}), fmt)
    d = ho[(ho.scope == "Québec") & (ho.model == MAIN) & (ho.breakdown == "single model year") & (ho.group == AU)]
    md_table("Hold-out, Québec, automobiles and light trucks, single model years 2010-2020, year 2024",
             d[d.year == 2024][["value"] + cols[2:]].rename(columns={"value": "model year"}), fmt)
    d = ho[ho.model.str.contains("scaled") & (ho.breakdown == ALLC) & ho.year.isin([2023, 2024])]
    md_table("Sensitivity: 2023-2024 actuals scaled to the SAAQ's published group totals", d[cols], fmt)
    absent_tab = []
    for scope_, ab in (("Québec", absent), ("CMM", absentc)):
        for (g, y), v in ab.items():
            absent_tab.append({"scope": scope_, "group": g, "year": y, "vehicles": v})
    md_table("Vehicles of (group, model year) cohorts absent from the 2019 file but present later (model years <= 2020; "
             "not in the comparison)", pd.DataFrame(absent_tab) if absent_tab else pd.DataFrame({"none": []}), {"vehicles": "{:,.1f}"})

    # ---- refinement (i): fuel class x age, fitted 2017->2018 and 2018->2019, tested 2020-2022
    REF = []
    F = G[(G.year >= 2017) & (G.year <= 2022)]
    check(F.fclass.notna().all(), "fuel class set on every row of 2017-2022")
    Hf = fit(F, ["grp", "fclass"], 2017, 2019)
    Hg1719 = H["2017-2019"]
    small = Hf.n_start < 1000
    Hf_used = Hf.copy()
    Hf_used.loc[small, "hazard"] = np.nan                     # such cells fall back to the group x age hazard, 2017-2019
    C0f = F[F.year == BASE].groupby(["grp", "fclass", "model_year"]).n.sum().reset_index()
    years3 = [2020, 2021, 2022]
    FV = {
        "base A: group x age, fitted 2011-2019 (the hold-out model)": carry(C0f, H0, ["grp"], BASE, years3),
        "base B: group x age, fitted 2017-2019": carry(C0f, Hg1719, ["grp"], BASE, years3),
        "(i): group x fuel class x age, fitted 2017-2019 (cells of >= 1,000; others as base B)":
            carry(C0f, Hf_used, ["grp", "fclass"], BASE, years3, fallback=(Hg1719, ["grp"])),
    }
    actf = F[F.year.isin(years3)].groupby(["grp", "fclass", "model_year", "year"]).n.sum().rename("actual").reset_index()
    for name, p in FV.items():
        jj = p.merge(actf, on=["grp", "fclass", "model_year", "year"], how="left").fillna({"actual": 0})
        for keys, sub in ((["grp"], "group total"), (["grp", "fclass"], "fuel class")):
            g = jj.groupby(keys + ["year"])[["pred", "actual"]].sum().reset_index()
            for r in g.to_dict("records"):
                REF.append({"refinement": "(i) fuel class", "model": name, "scope": "Québec", "group": r["grp"], "year": r["year"],
                            "subset": sub, "value": r.get("fclass", "all"), "predicted": r["pred"], "actual": r["actual"],
                            "pct_error": 100 * (r["pred"] - r["actual"]) / r["actual"] if r["actual"] else np.nan})
    INFO["fuel"] = {"cells": len(Hf), "cells_ge_1000": int((~small).sum()), "capped_used": Hf[(~small) & Hf.capped],
                    "Hf": Hf}
    Hf.to_csv(OUT / "hazards_refinement_fuel_2017-2019.csv", index=False)

    # ---- refinement (ii): make x age band, automobiles and light trucks, fitted 2011-2019, tested on the criterion
    A = G[G.grp == AU].copy()
    m19 = A[A.year == BASE].groupby(A.make.fillna("")).n.sum()
    big = sorted(m for m, v in m19.items() if v >= 10000 and m != "")
    A["make2"] = A.make.where(A.make.isin(big), "OTHER (pooled)")
    A["one"] = "AU"
    A19 = A[A.year <= BASE]
    Hm_band = fit(A19, ["make2"], 2011, 2019, agemap=bandmap)
    Hau_band = fit(A19, ["one"], 2011, 2019, agemap=bandmap)
    # (ii-b): each make's ratio of observed to expected departures by age band, over the ages where the group's
    # single-age hazard is above 0, applied to the group's single-age hazards (indirect standardisation)
    Hm_age = fit(A19, ["make2"], 2011, 2019)
    hau = H0[H0.grp == AU].set_index("cellage").hazard
    Hm_age["h_au"] = Hm_age.cellage.map(hau)
    Hm_age["band"] = Hm_age.cellage.map(band_of)
    Hm_age["E"] = Hm_age.n_start * Hm_age.h_au
    Hm_age["O"] = Hm_age.n_start - Hm_age.n_next
    R = Hm_age[Hm_age.h_au > 0].groupby(["make2", "band"])[["O", "E"]].sum()
    R["R"] = np.where(R.E > 0, R.O / R.E, 1.0)
    Hm_age = Hm_age.drop(columns="hazard").merge(R.R.reset_index(), on=["make2", "band"], how="left").fillna({"R": 1.0})
    Hm_age["hazard"] = (Hm_age.h_au * Hm_age.R).clip(0, 1)
    C0m = A[A.year == BASE].groupby(["one", "make2", "model_year"]).n.sum().reset_index()
    HauA = H0[H0.grp == AU].assign(one="AU")
    MV = {
        "main: group x age, fitted 2011-2019": carry(C0m, HauA, ["one"], BASE, TEST_YEARS),
        "(ii-a0): age band only, no make (the coarsening alone)": carry(C0m, Hau_band, ["one"], BASE, TEST_YEARS, agemap=bandmap),
        "(ii-a): make x age band, as specified": carry(C0m, Hm_band, ["make2"], BASE, TEST_YEARS, agemap=bandmap),
        "(ii-b): make x age-band ratio on the single-age hazards (builder's variant)":
            carry(C0m, Hm_age, ["make2"], BASE, TEST_YEARS, fallback=(HauA, ["one"])),
    }
    act_au = j[j.grp == AU].groupby("year").actual.sum()      # the criterion's actual (the same cohorts)
    actm = A[A.year.isin(TEST_YEARS)].groupby(["make2", "model_year", "year"]).n.sum().rename("actual").reset_index()
    for name, p in MV.items():
        tot = p.groupby("year").pred.sum()
        check(abs(p[p.year == 2020].pred.sum() - tot[2020]) < 1e-6 and abs(C0m.n.sum() - C0[C0.grp == AU].n.sum()) < 1e-6,
              f"make cohorts of 2019 add to the group's 2019 cohorts ({name[:40]})")
        for Y in TEST_YEARS:
            REF.append({"refinement": "(ii) make", "model": name, "scope": "Québec", "group": AU, "year": Y,
                        "subset": "criterion cohorts (all present in 2019)", "value": "all", "predicted": tot[Y],
                        "actual": act_au[Y], "pct_error": 100 * (tot[Y] - act_au[Y]) / act_au[Y]})
        jj = p.merge(actm, on=["make2", "model_year", "year"], how="left").fillna({"actual": 0})
        g = jj[jj.year == 2022].groupby("make2")[["pred", "actual"]].sum().reset_index()
        for r in g.to_dict("records"):
            REF.append({"refinement": "(ii) make", "model": name, "scope": "Québec", "group": AU, "year": 2022,
                        "subset": "make (2022, types recorded)", "value": r["make2"], "predicted": r["pred"], "actual": r["actual"],
                        "pct_error": 100 * (r["pred"] - r["actual"]) / r["actual"] if r["actual"] else np.nan})
    INFO["make"] = {"makes": big, "band_capped": Hm_band[Hm_band.capped], "au_band": Hau_band, "R": R.reset_index(),
                    "makes_share": A[(A.year == BASE) & (A.make2 != "OTHER (pooled)")].n.sum() / A[A.year == BASE].n.sum()}
    ref = pd.DataFrame(REF)
    ref.to_csv(OUT / "holdout_refinements.csv", index=False)
    rfmt = {"predicted": "{:,.0f}", "actual": "{:,.0f}", "pct_error": "{:+.2f}"}
    md_table("Refinement (i), fuel class: group totals, 2020-2022",
             ref[(ref.refinement == "(i) fuel class") & (ref.subset == "group total")][["model", "group", "year", "predicted", "actual", "pct_error"]], rfmt)
    for yr in (2020, 2022):
        d = ref[(ref.refinement == "(i) fuel class") & (ref.subset == "fuel class") & (ref.year == yr)]
        md_table(f"Refinement (i), fuel class: by group and fuel class, {yr}", d[["model", "group", "value", "predicted", "actual", "pct_error"]], rfmt)
    md_table("Refinement (ii), make: the criterion cohorts, automobiles and light trucks, 2020-2024",
             ref[(ref.refinement == "(ii) make") & ref.subset.str.startswith("criterion")][["model", "year", "predicted", "actual", "pct_error"]], rfmt)
    d = ref[(ref.refinement == "(ii) make") & ref.subset.str.startswith("make")].pivot_table(
        index="value", columns="model", values="pct_error").round(2).reset_index()
    md_table("Refinement (ii), make: per cent error by make, 2022 (types recorded)", d)

    # ---- fitted versions for later use; survival curves
    S = pd.concat([survival(H["2019-2024"], "latest five, 2019->2024"), survival(H["2011-2024"], "all transitions, 2011->2024")])
    Gs = G.copy()
    Gs["n"] = Gs.n * np.array([scale.get(y, {}).get(g, 1.0) for y, g in zip(Gs.year, Gs.grp)])
    Hs = fit(Gs, ["grp"], 2019, 2024)
    Hs["age_label"] = Hs.cellage.map(lambda a: "40+" if a == POOL else str(a))
    Hs.rename(columns={"grp": "group", "cellage": "age"})[["group", "age", "age_label", "n_start", "n_next", "ratio", "hazard", "capped"]].to_csv(
        OUT / "hazards_by_group_age_2019-2024_sensitivity_scaled_to_published.csv", index=False)
    S = pd.concat([S, survival(Hs, "sensitivity: latest five, 2023-2024 group counts scaled to published totals")])
    for (v, g), d in S.groupby(["version", "group"]):
        assert (np.diff(d.sort_values("age").survival.values) <= 1e-12).all(), (v, g)
    ok("every survival curve is non-increasing with age, ages 0-60")
    S.to_csv(OUT / "survival_curves.csv", index=False)
    K = key_ages(S)
    K.to_csv(OUT / "survival_key_ages.csv", index=False)
    md_table("Survival from age 0: first age at or below 50 %, 10 %, 5 %, 1 % of a new cohort (and interpolated on the logarithm)", K)
    sel = S[S.age.isin([0, 2, 3, 5, 10, 15, 20, 25, 30, 40, 50, 60])].pivot_table(
        index=["version", "age"], columns="group", values="survival").reset_index()
    md_table("Survival S(age), selected ages", sel[["version", "age"] + GROUP_ORDER], {g: "{:.4f}" for g in GROUP_ORDER})
    plot(S)

    tail(H, G)
    diagnostics(G, C0, H)

    # ---- notes
    MD.insert(0, "# Generated tables, lifespan model phase 1 (written by lifespan_model.py; do not edit)\n")
    fi = INFO["fuel"]
    MD.append("\n### Refinement (i): cells\n")
    MD.append(f"group x fuel class x age cells fitted: {fi['cells']}; with >= 1,000 vehicles at the start: {fi['cells_ge_1000']}; "
              f"capped among those: {len(fi['capped_used'])}\n")
    if len(fi["capped_used"]):
        MD.append(to_md(fi["capped_used"][["grp", "fclass", "cellage", "n_start", "ratio"]].round(4)))
    mk = INFO["make"]
    MD.append(f"\n### Refinement (ii): {len(mk['makes'])} makes with >= 10,000 automobiles and light trucks in the 2019 file "
              f"({100 * mk['makes_share']:.1f} % of them; others pooled)\n")
    MD.append(", ".join(mk["makes"]))
    MD.append("\nCapped make x age-band cells (ratio > 1, hazard 0):\n")
    MD.append(to_md(mk["band_capped"][["make2", "cellage", "n_start", "ratio"]].round(4)) if len(mk["band_capped"]) else "none")
    MD.append("\nAge-band hazards, all makes together (variant ii-a0):\n")
    MD.append(to_md(mk["au_band"][["cellage", "n_start", "n_next", "ratio", "hazard"]].round(4)))
    MD.append("\nVariant (ii-b): observed / expected departures by make and band (R), first rows:\n")
    MD.append(to_md(mk["R"].round(3).head(60)))
    (OUT / "L_report_tables.md").write_text("\n".join(MD) + "\n")
    ok("all outputs written to " + str(OUT))


def tail(H, G):
    """The tail of the model (coordinator's addition): numbers only, no rule chosen."""
    rows = []
    for w in ("2019-2024", "2011-2024"):
        h = H[w]
        for g in GROUP_ORDER:
            for r in h[(h.grp == g) & (h.cellage >= 25)].itertuples():
                rows.append({"part": "1-2", "window": w, "group": g, "age": r.age_label, "n_start": r.n_start,
                             "n_next": r.n_next, "hazard": r.hazard, "capped": bool(r.capped)})
    T1 = pd.DataFrame(rows)
    for w in ("2019-2024", "2011-2024"):
        x = T1[T1.window == w]
        piv = x.pivot_table(index="age", columns="group", values="hazard", sort=False)
        nv = x.pivot_table(index="age", columns="group", values="n_start", sort=False)
        tab = pd.DataFrame({"age": piv.index})
        for g in GROUP_ORDER:
            tab[g + ": hazard"] = piv[g].values
            tab[g + ": vehicles"] = nv[g].values
        md_table(f"The tail (1): hazard by single age 25-39 and pooled 40+, window {w} (vehicles = at the start of the "
                 "transitions, summed over the window)", tab,
                 {c: ("{:.4f}" if "hazard" in c else "{:,.0f}") for c in tab.columns if c != "age"})
    T2 = T1[T1.capped]
    md_table("The tail (2): cells at ages 25+ where the cap at 0 applied (both fitted versions)",
             T2[["window", "group", "age", "n_start", "n_next"]] if len(T2) else pd.DataFrame({"none": []}),
             {"n_start": "{:,.0f}", "n_next": "{:,.0f}"})
    d = G[(G.year == 2024) & (G.age >= 40)].copy()
    d["dec"] = (d.age // 10 * 10).astype(int)
    t3 = d.pivot_table(index="dec", columns="grp", values="n", aggfunc="sum", fill_value=0).sort_index()
    t3 = t3.reindex(columns=GROUP_ORDER, fill_value=0)
    t3.index = [f"{a}-{a + 9}" for a in t3.index]
    t3.loc["all 40+"] = t3.sum()
    t3 = t3.rename_axis("decade of age").reset_index()
    md_table("The tail (3a): the 2024 file, vehicles aged 40 and over by decade of age (types inferred: expected counts)",
             t3, {g: "{:,.1f}" for g in GROUP_ORDER})
    oldest = []
    for g in GROUP_ORDER:
        x = G[(G.year == 2024) & (G.grp == g)].groupby("model_year").n.sum()
        x = x[x >= 0.5].sort_index().head(8)
        oldest.append({"group": g, "oldest model years present in 2024 (expected count)": "; ".join(f"{m}: {v:.1f}" for m, v in x.items())})
    md_table("The tail (3b): the 2024 file, the eight oldest model years present (1900 or later; expected count of 0.5 or more), "
             "by group", pd.DataFrame(oldest))
    res = []
    for w in ("2019-2024", "2011-2024"):
        h = H[w]
        for g in GROUP_ORDER:
            hz = h[h.grp == g].set_index("cellage").hazard.fillna(0)
            n40 = 2_600_000.0 * float(np.prod([1 - hz.get(a, 0.0) for a in range(0, POOL)]))
            mean3039 = float(np.mean([hz.get(a, 0.0) for a in range(30, 40)]))
            for variant, h40 in (("as fitted (pooled 40+ hazard)", float(hz.get(POOL, 0.0))),
                                 ("variant: 40+ replaced by the unweighted mean hazard of ages 30-39", mean3039)):
                if n40 < 1:                                    # falls below 1 before 40
                    n, age = 2_600_000.0, None
                    for a in range(0, POOL):
                        if n < 1:
                            age = a
                            break
                        n *= 1 - hz.get(a, 0.0)
                    first = age if age is not None else POOL
                elif h40 <= 0:
                    first = "never"
                else:                                          # n40 (1 - h40)^k < 1  <=>  k > ln(n40) / -ln(1 - h40)
                    k = math.floor(math.log(n40) / -math.log(1 - h40)) + 1
                    first = POOL + k
                res.append({"part": "4-5", "window": w, "group": g, "variant": variant, "hazard_40plus_used": h40,
                            "vehicles_left_at_age_40": n40, "first_age_with_fewer_than_1": first})
    T4 = pd.DataFrame(res)
    md_table("The tail (4)-(5): a cohort of 2,600,000 new vehicles under the chained survival: first age at which fewer than "
             "1 vehicle remains", T4.drop(columns="part"), {"hazard_40plus_used": "{:.5f}", "vehicles_left_at_age_40": "{:,.0f}"})
    pd.concat([T1, T4], ignore_index=True).to_csv(OUT / "tail_tables.csv", index=False)
    INFO["tail"] = T4


def diagnostics(G, C0, H):
    """Not in the brief: why the hold-out misses. (a) hazards transition by transition; (b) the same hold-out with
    shorter fitting windows ending in 2019 (still hold-outs); (c) the 2019->2024 hazards applied to the 2019 cohorts
    (IN-SAMPLE, not a hold-out: what the model's form can reach at best on this definition). Nothing adopted."""
    rows = []
    for t in range(2011, 2024):
        h = fit(G, ["grp"], t, t + 1)
        h["transition"] = f"{t}->{t + 1}"
        rows.append(h)
    Y = pd.concat(rows)
    Y["age_label"] = Y.cellage.map(lambda a: "40+" if a == POOL else str(a))
    Y.rename(columns={"grp": "group", "cellage": "age"})[["transition", "group", "age", "age_label", "n_start", "n_next", "ratio",
                                                          "hazard", "capped"]].to_csv(OUT / "diagnostic_hazards_by_transition.csv", index=False)
    a = Y[Y.grp == AU].pivot_table(index="transition", columns="cellage", values="hazard")
    sel = [1, 3, 5, 8, 10, 12, 15, 18, 20, 25, 30, 35, POOL]
    t = a[sel].reset_index()
    t.columns = ["transition"] + [("40+" if c == POOL else f"age {c}") for c in sel]
    md_table("Diagnostic (not in the brief): automobiles and light trucks, hazard at selected ages, each transition "
             "(2022->2023 and 2023->2024 use inferred types)", t, {c: "{:.4f}" for c in t.columns if c != "transition"})
    w = Y[Y.cellage >= 2].groupby(["transition", "grp"])[["n_start", "n_next"]].sum()
    w["net departures, ages 2+"] = 1 - w.n_next / w.n_start
    w = w["net departures, ages 2+"].unstack()[GROUP_ORDER].reset_index()
    md_table("Diagnostic: net departure rate of all cohorts aged 2 or more, each transition and group "
             "(1 - SUM N(t+1, a+1) / SUM N(t, a), a >= 2, uncapped)", w, {g: "{:.4f}" for g in GROUP_ORDER})
    out = []
    allmask = pd.Series(True, index=G.index)
    for label, (t0, t1), kind in (("fitted 2014->2019 (five transitions before the base)", (2014, 2019), "hold-out"),
                                  ("fitted 2016->2019 (three transitions)", (2016, 2019), "hold-out"),
                                  ("fitted 2018->2019 (one transition)", (2018, 2019), "hold-out"),
                                  ("fitted 2019->2024 (IN-SAMPLE: the test years themselves)", (2019, 2024), "in-sample")):
        Hx = fit(G, ["grp"], t0, t1)
        jx, _ = compare(carry(C0, Hx, ["grp"], BASE, TEST_YEARS), G, ["grp"], allmask)
        for bd, m in ((ALLC, jx.model_year <= BASE + 1), ("model years <= 2019", jx.model_year <= BASE),
                      ("cohorts aged 2 or more in 2019 (model years <= 2017)", jx.age_in_base >= 2)):
            s = jx[m].groupby(["grp", "year"])[["pred", "actual"]].sum().reset_index()
            for r in s.to_dict("records"):
                out.append({"diagnostic": label, "kind": kind, "breakdown": bd, "group": r["grp"], "year": r["year"],
                            "predicted": r["pred"], "actual": r["actual"], "pct_error": 100 * (r["pred"] - r["actual"]) / r["actual"]})
    D = pd.DataFrame(out)
    D.to_csv(OUT / "holdout_diagnostics.csv", index=False)
    d = D[(D.group == AU) & (D.year == 2024)].pivot_table(index="diagnostic", columns="breakdown", values="pct_error", sort=False).reset_index()
    md_table("Diagnostic: automobiles and light trucks, 2024, per cent error by fitting window", d,
             {c: "{:+.2f}" for c in d.columns if c != "diagnostic"})
    d = D[(D.year == 2024) & (D.breakdown == ALLC)].pivot_table(index="diagnostic", columns="group", values="pct_error", sort=False)
    d = d[GROUP_ORDER].reset_index()
    md_table("Diagnostic: all groups, 2024, all cohorts present in 2019, per cent error by fitting window", d,
             {g: "{:+.2f}" for g in GROUP_ORDER})
    INFO["diag"] = D


def plot(S):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    COL = {"latest five, 2019->2024": ("#257de0", "-", "2019–2024"), "all transitions, 2011->2024": ("#f47230", "--", "2011–2024")}
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6), sharex=True, sharey=True)
    for ax, g in zip(axes.flat, GROUP_ORDER):
        for i, (v, (c, ls, lab)) in enumerate(COL.items()):
            d = S[(S.version == v) & (S.group == g)]
            ax.plot(d.age, 100 * d.survival, color=c, ls=ls, lw=2)
            a50 = d[d.survival <= 0.5].age.min()
            if pd.notna(a50):
                ax.annotate(lab, xy=(a50, 50), xytext=(8 if i == 0 else -8, 10 if i == 0 else -12), textcoords="offset points",
                            ha="left" if i == 0 else "right", fontsize=8, color="#333")
        for th in (50, 10, 5, 1):
            ax.axhline(th, color="#c8c8c8", lw=0.6, zorder=0)
            if th != 1:
                ax.text(60.6, th, f"{th} %", fontsize=7, color="#666", va="bottom" if th == 10 else ("top" if th == 5 else "center"))
        ax.set_title(g, fontsize=11, loc="left")
        ax.grid(axis="x", color="#eeeeee", lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.set_xlim(0, 64)
        ax.set_ylim(0, 102)
    for ax in axes[1]:
        ax.set_xlabel("age (file year minus model year)")
    fig.supylabel("share of a new cohort still registered (%)", fontsize=10)
    fig.legend([Line2D([], [], color=c, ls=ls, lw=2) for c, ls, _ in COL.values()],
               ["hazards of the latest five transitions, 2019→2024", "hazards of all transitions, 2011→2024"],
               loc="upper right", fontsize=9, frameon=False, ncol=2, bbox_to_anchor=(0.99, 0.955))
    fig.suptitle("Québec: share of a new vehicle cohort still registered, by age and vehicle group", x=0.06, ha="left", fontsize=12)
    fig.text(0.06, 0.008, "A model, not a count: chained net yearly departures from the register (scrapped, exported, moved out of "
             "Québec, less returns and used imports).\nHazard 0 where a cohort grew; ages 40 and over pooled; 2023–2024 types "
             "inferred. Grey lines at 50, 10, 5 and 1 %. The hold-out of the method missed its criterion (see L_report.md).\n"
             "DRAFT for review (builder L, December 10, 2026).", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0.02, 0.07, 1, 0.93))
    fig.savefig(OUT / "survival_curves.png", dpi=150)
    plt.close(fig)
    ok("survival_curves.png written")


if __name__ == "__main__":
    main()
