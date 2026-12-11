"""Builder F. Registered vehicles of the 82 municipalities of the Communauté métropolitaine de Montréal (CMM) in three
fuel classes, by municipality and year end, 2011-2025, with the status of each figure.

Classes (ruled, from the SAAQ fuel code TYP_CARBU):
  bev     L
  hybrid  H, W
  other   every other code (E, D, P, N, M, T, A, C, S) and blank (not stated); in the inferred years also the
          vehicles the inference could not assign (level 6 of infer.py), which the existing tables of
          Quebec-vehicle-registrations write with a blank fuel.

Status per row:
  2011-2016  inferred_backward               infer.py's method (reference files 2017-2019, backward=True), run for every
                                             municipality; reproduces fuel_inferred_before_2017.csv (asserted)
  2017-2022  recorded                        fuel_by_municipality.csv, rows « released »
  2023-2024  published_region_inferred_split fuel_by_municipality.csv, rows « inferred », fitted by two-margin
                                             proportional fitting to each region's published class totals (file
                                             03.06.35334) and each municipality's vehicle total, over ALL municipalities
                                             of regions 06, 13, 14, 15, 16
  2025       published_region_2024_pattern   the fitted 2024 counts x the region's published class change 2024->2025,
                                             then fitted to municipality totals = 2024 total x the region's published
                                             growth and the region's published 2025 class totals

Reads only (nothing written outside this folder; Quebec-vehicle-registrations imported without writing bytecode).
Run:  python fuel_classes.py
"""
import sys
sys.dont_write_bytecode = True          # importing infer.py must not write a .pyc into Quebec-vehicle-registrations

import re
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

QVR = Path(__file__).resolve().parents[4]   # this repository (Quebec-vehicle-registrations)
sys.path.insert(0, str(QVR / "scripts"))
import paths                                    # noqa: E402  (Quebec-vehicle-registrations/scripts/paths.py)
import infer as qvr_infer                       # noqa: E402  (Quebec-vehicle-registrations/scripts/infer.py, unchanged)

HERE = Path(__file__).resolve().parent
CSD82 = Path("VLR_CACHE/region/csd_82_32188.parquet")   # placeholder VLR_CACHE: the 82 municipalities' polygons, written by scripts/video/prep_layers.py into the working folder
ISQ_UNITS = HERE.parent.parent / "isq_units.csv"
T = paths.TABLES
PUB = QVR / "saaq-released-tables-03.06.35334" / "derived" / "published_by_region_use_type_fuel.csv"
REGIONS = ["06", "13", "14", "15", "16"]
CLASSES = ["bev", "hybrid", "other"]
CLS_OF_CODE = {"L": "bev", "H": "hybrid", "W": "hybrid"}       # anything else -> other
PUB_FUELS = ["essence", "diesel", "hybride", "hybride_branchable", "electrique", "hydrogene", "methanol", "gaz_naturel",
             "propane", "ethanol", "autres", "non_propulse", "non_precise"]
PUB_CLS = {"electrique": "bev", "hybride": "hybrid", "hybride_branchable": "hybrid"}   # anything else -> other
STATUS = {**{y: "inferred_backward" for y in range(2011, 2017)}, **{y: "recorded" for y in range(2017, 2023)},
          2023: "published_region_inferred_split", 2024: "published_region_inferred_split",
          2025: "published_region_2024_pattern"}


def ok(msg):
    print("ASSERT OK:", msg, flush=True)


def cls_of(code):
    return CLS_OF_CODE.get(code if isinstance(code, str) else "", "other")


# ---------------------------------------------------------------- the 82
def the_82():
    d = pd.read_parquet(CSD82, columns=["muni_code", "muni_name", "part", "ra_code"])
    assert len(d) == 82 and d.muni_code.nunique() == 82
    vc = d.part.value_counts().to_dict()
    assert vc == {"island": 16, "laval": 1, "ring": 65}, vc
    assert set(d[d.part == "island"].ra_code) == {"06"} and set(d[d.part == "laval"].ra_code) == {"13"}
    assert set(d[d.part == "ring"].ra_code) <= {"14", "15", "16"}
    u = pd.read_csv(ISQ_UNITS, dtype=str, keep_default_na=False)
    cmm = u[u.met_code == "663"]
    assert set(cmm.muni_code) == set(d.muni_code), "csd_82 and the ISQ list (met_code 663) differ"
    assert (cmm.set_index("muni_code").ra_code.reindex(d.muni_code).values == d.ra_code.values).all()
    ok(f"82 municipalities (island 16, laval 1, ring 65), the same codes and regions as isq_units.csv met_code 663")
    return d.rename(columns={"ra_code": "region"}).sort_values("muni_code").reset_index(drop=True)


# ---------------------------------------------------------------- published tables
def published():
    p = pd.read_csv(PUB, dtype={"region": str})
    p["rcode"] = p.region.str.extract(r"\((\d\d)\)$")[0]
    p.loc[p.region == "Ensemble du Québec", "rcode"] = "QC"
    tot = p[p.use == "(region total)"].copy()
    assert (tot[PUB_FUELS].sum(axis=1) == tot.total).all()
    t = tot.set_index(["year", "rcode"]).total
    want = {(2023, "06"): 998639, (2024, "06"): 995777, (2025, "06"): 995692,
            (2023, "QC"): 7169989, (2024, "QC"): 7189595, (2025, "QC"): 7280404}
    for k, v in want.items():
        assert t[k] == v, (k, t[k], v)
    ok("published totals: region 06 998,639 / 995,777 / 995,692; Québec 7,169,989 / 7,189,595 / 7,280,404 (2023/2024/2025)")
    # each region of the CMM read whole: the four use blocks add up to the region's total line, every fuel
    rows = []
    for (y, rc), g in p[p.rcode.isin(REGIONS)].groupby(["year", "rcode"]):
        rt = g[g.use == "(region total)"][PUB_FUELS].sum()
        bt = g[g.vehicle == "(block total)"][PUB_FUELS].sum()
        assert (rt == bt).all() and (g.vehicle == "(block total)").sum() == 4, (y, rc)
        assert (g.region_label_read == "yes").all(), (y, rc)
        c = {k: 0 for k in CLASSES}
        for f in PUB_FUELS:
            c[PUB_CLS.get(f, "other")] += int(rt[f])
        for k in CLASSES:
            rows.append({"year": y, "region": rc, "cls": k, "published": c[k]})
        assert sum(c.values()) == int(g[g.use == "(region total)"].total.iloc[0])
    ok("regions 06, 13, 14, 15, 16 in 2023-2025: read whole, the four uses add up to the region's total in every fuel")
    pc = pd.DataFrame(rows)
    return pc, t


# ---------------------------------------------------------------- 2011-2016: backward inference by municipality
def backward_by_municipality(con):
    qvr_infer.setup(con)
    out = []
    for y in range(2011, 2017):
        qvr_infer.infer(con, "fuel", y, [2017, 2018, 2019], f"bw_{y}", backward=True)
        d = con.execute(f"SELECT {y} AS year, muni_code, value AS fuel, level, sum(n) AS n FROM bw_{y} GROUP BY ALL").df()
        out.append(d)
        print("backward inference done for", y, flush=True)
    bw = pd.concat(out, ignore_index=True)
    # reproduce fuel_inferred_before_2017.csv (Québec and the municipality of Montréal), to its rounding of 0.1
    ex = pd.read_csv(T / "fuel_inferred_before_2017.csv", dtype={"fuel": str}, keep_default_na=False)
    mine_q = bw.groupby(["year", "fuel"], dropna=False).n.sum().reset_index().assign(scope="Québec")
    mine_m = bw[bw.muni_code == "66023"].groupby(["year", "fuel"], dropna=False).n.sum().reset_index().assign(scope="Montréal")
    mine = pd.concat([mine_q, mine_m])
    mine["fuel"] = mine.fuel.fillna("")
    j = ex.merge(mine, on=["year", "scope", "fuel"], how="outer", suffixes=("_existing", "_run"))
    assert j.n_existing.notna().all() and j.n_run.notna().all(), j[j.isna().any(axis=1)]
    dmax = (j.n_existing - j.n_run.round(1)).abs().max()
    assert dmax <= 0.1 + 1e-9, dmax
    ok(f"backward run reproduces fuel_inferred_before_2017.csv: {len(j)} rows (Québec and Montréal, 2011-2016, every fuel), "
       f"max |existing - run rounded to 0.1| = {dmax:.3f}")
    # every vehicle of the file is in the run once (expected counts add up to the file's count by municipality)
    vbm = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    vbm = vbm[vbm.year.between(2011, 2016)]
    s = bw.groupby(["year", "muni_code"]).n.sum().reset_index().merge(vbm, on=["year", "muni_code"], how="outer",
                                                                        suffixes=("_run", "_file"))
    s = s[s.muni_code.notna()]
    assert s.n_run.notna().all() and s.n_file.notna().all() and (s.n_run - s.n_file).abs().max() < 1e-6
    ok("2011-2016: the run's expected counts add up, municipality by municipality, to vehicles_by_municipality.csv")
    return bw


# ---------------------------------------------------------------- 2023-2025 helpers
def ipf(seed, rows, cols, tol=1e-12, it=10000):
    """Two-margin proportional fitting of the (m x k) seed to row sums `rows` and column sums `cols` (same grand total)."""
    x = seed.astype(float).copy()
    for i in range(it):
        cs = x.sum(axis=0)
        x = x * np.where(cs > 0, cols / np.where(cs > 0, cs, 1), 0)
        rs = x.sum(axis=1)
        x = x * np.where(rs > 0, rows / np.where(rs > 0, rs, 1), 0)[:, None]
        if np.abs(x.sum(axis=0) - cols).max() / cols.sum() < tol and np.abs(x.sum(axis=1) - rows).max() < 1e-6:
            return x, i + 1
    raise RuntimeError("fitting did not converge")


def access_muni_totals(con):
    """Vehicles by region and matched municipality in the 2023 and 2024 files (the join infer.py uses)."""
    P = paths.PARQUET_DIR.parent
    d = con.execute(f"""
        SELECT a.year, lpad(CAST(a.region_code AS VARCHAR), 2, '0') AS region, m.muni_code, count(*) AS n
        FROM read_parquet('{paths.PARQUET_DIR}/vehicles_202[34].parquet') a
        LEFT JOIN read_parquet('{P}/municipality_match.parquet') m
          ON m.muni_name IS NOT DISTINCT FROM a.muni_name AND m.region_code IS NOT DISTINCT FROM a.region_code
        WHERE a.region_code IN (6, 13, 14, 15, 16) GROUP BY ALL""").df()
    return d


def main():
    pd.set_option("display.width", 240); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
    m82 = the_82()
    codes82 = set(m82.muni_code)
    pc, ptot = published()
    con = duckdb.connect(); con.execute("SET threads=16")

    # ---------------- 2011-2016
    bw = backward_by_municipality(con)
    bw["cls"] = bw.fuel.map(cls_of)
    unassigned82 = bw[bw.muni_code.isin(codes82) & (bw.level == 6)].groupby("year").n.sum()
    print("2011-2016, the 82: vehicles left unassigned by the inference (level 6, put in « other »):")
    print(unassigned82.round(0).to_string())
    lev82 = bw[bw.muni_code.isin(codes82)].groupby(["year", "level"]).n.sum().unstack().fillna(0)
    print("2011-2016, the 82: vehicles by inference level (1 make-model-model year ... 5 make, 6 none):")
    print((100 * lev82.div(lev82.sum(axis=1), axis=0)).round(2).to_string())
    hw = bw[bw.muni_code.isin(codes82) & bw.fuel.isin(["H", "W", "L"])].merge(m82[["muni_code", "part"]], on="muni_code")
    print("2011-2016, the 82, inferred H, W and L by part:")
    print(hw.groupby(["year", "part", "fuel"]).n.sum().unstack().round(1).to_string())
    a = bw[bw.muni_code.isin(codes82)].groupby(["year", "muni_code", "cls"]).n.sum().reset_index()
    a = a.rename(columns={"n": "vehicles"})

    # ---------------- 2017-2024 from fuel_by_municipality.csv
    fm = pd.read_csv(T / "fuel_by_municipality.csv", dtype={"muni_code": str, "fuel": str}, keep_default_na=False)
    fm["cls"] = fm.fuel.map(cls_of)
    rec = fm[(fm.basis == "released") & fm.year.between(2017, 2022)]
    assert set(rec.year) == set(range(2017, 2023))
    b = rec[rec.muni_code.isin(codes82)].groupby(["year", "muni_code", "cls"]).n.sum().reset_index().rename(columns={"n": "vehicles"})
    inf = fm[(fm.basis == "inferred") & fm.year.isin([2023, 2024])]
    assert set(inf.year) == {2023, 2024}

    # municipality totals 2023-2024, by region, from the files with the match infer.py uses
    at = access_muni_totals(con)
    vbm = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    chk = at[at.muni_code.notna()].merge(vbm, on=["year", "muni_code"], how="left", suffixes=("", "_vbm"))
    assert (chk.n == chk.n_vbm).all()
    assert not at[at.muni_code.notna()].duplicated(["year", "muni_code"]).any(), "a municipality code in two regions"
    ok("2023-2024: each matched municipality's count in the files = vehicles_by_municipality.csv; no code in two regions")
    seedsum = inf.groupby(["year", "muni_code"]).n.sum()
    chk = chk.set_index(["year", "muni_code"])
    dd = (seedsum.reindex(chk.index) - chk.n).abs().max()
    assert dd < 1.0, dd
    ok(f"2023-2024: the inferred fuel rows add up to each municipality's count (max difference {dd:.2f}, the table's rounding)")

    # ---------------- 2023-2024 fitting, region by region, every municipality of the region
    fits, adj_rows, region_rows = [], [], []
    fitted = {}
    for y in (2023, 2024):
        for rc in REGIONS:
            mt = at[(at.year == y) & (at.region == rc) & at.muni_code.notna()].set_index("muni_code").n.astype(float)
            no_muni = int(at[(at.year == y) & (at.region == rc) & at.muni_code.isna()].n.sum())
            seed = (inf[(inf.year == y) & inf.muni_code.isin(mt.index)].groupby(["muni_code", "cls"]).n.sum()
                    .unstack().reindex(index=mt.index, columns=CLASSES).fillna(0.0))
            assert (seed.sum(axis=1)[mt > 0] > 0).all()
            pub = pc[(pc.year == y) & (pc.region == rc)].set_index("cls").published.reindex(CLASSES).astype(float)
            pub_tot = float(ptot[(y, rc)]); assert pub.sum() == pub_tot
            file_tot = int(at[(at.year == y) & (at.region == rc)].n.sum())
            cols = pub.values * mt.sum() / pub_tot
            x, nit = ipf(seed.values, mt.values, cols)
            X = pd.DataFrame(x, index=mt.index, columns=CLASSES)
            fitted[(y, rc)] = X
            fac = X / seed.where(seed > 0)
            for c in CLASSES:
                region_rows.append({"year": y, "region": rc, "cls": c, "published": int(pub[c]), "published_total": int(pub_tot),
                                    "file_total": file_tot, "municipal_sum": int(mt.sum()), "no_municipality": no_muni,
                                    "class_margin_scaled": cols[CLASSES.index(c)], "inferred_sum": seed[c].sum(),
                                    "region_factor": cols[CLASSES.index(c)] / seed[c].sum(), "iterations": nit})
                f = fac[c].dropna()
                f82 = fac[c][fac.index.isin(codes82)].dropna()
                adj_rows.append({"year": y, "region": rc, "cls": c, "munis": len(f), "min": f.min(), "median": f.median(),
                                 "max": f.max(), "munis_82": len(f82), "min_82": f82.min() if len(f82) else np.nan,
                                 "median_82": f82.median() if len(f82) else np.nan, "max_82": f82.max() if len(f82) else np.nan})
            long = X.stack().rename("vehicles").reset_index().rename(columns={"level_1": "cls"})
            long = long.merge(fac.stack().rename("adj_factor").reset_index().rename(columns={"level_1": "cls"}),
                              on=["muni_code", "cls"], how="left")
            fits.append(long.assign(year=y))
    reg = pd.DataFrame(region_rows)
    # asserts on the fit: region class totals = published x municipal share; municipality totals kept
    for (y, rc), X in fitted.items():
        r = reg[(reg.year == y) & (reg.region == rc)].set_index("cls")
        assert np.allclose(X.sum(axis=0).values, r.class_margin_scaled.reindex(CLASSES).values, rtol=1e-9)
        mt = at[(at.year == y) & (at.region == rc) & at.muni_code.notna()].set_index("muni_code").n
        assert np.allclose(X.sum(axis=1).values, mt.reindex(X.index).values, atol=1e-6)
    ok("2023-2024 fit: in each region the classes equal the published counts scaled to the municipal sum, "
       "and every municipality keeps its file total")
    c = pd.concat(fits, ignore_index=True)

    # ---------------- 2025
    fits25, adj25 = [], []
    for rc in REGIONS:
        X24 = fitted[(2024, rc)]
        p24 = pc[(pc.year == 2024) & (pc.region == rc)].set_index("cls").published.reindex(CLASSES).astype(float)
        p25 = pc[(pc.year == 2025) & (pc.region == rc)].set_index("cls").published.reindex(CLASSES).astype(float)
        g_cls = p25 / p24
        g_tot = float(ptot[(2025, rc)]) / float(ptot[(2024, rc)])
        seed = X24 * g_cls.values
        rows = X24.sum(axis=1).values * g_tot
        cols = p25.values * rows.sum() / float(ptot[(2025, rc)])
        x, nit = ipf(seed.values, rows, cols)
        X = pd.DataFrame(x, index=X24.index, columns=CLASSES)
        fitted[(2025, rc)] = X
        fac = X / seed.where(seed > 0)
        for cl in CLASSES:
            f = fac[cl].dropna(); f82 = fac[cl][fac.index.isin(codes82)].dropna()
            region_rows.append({"year": 2025, "region": rc, "cls": cl, "published": int(p25[cl]),
                                "published_total": int(ptot[(2025, rc)]), "file_total": np.nan,
                                "municipal_sum": rows.sum(), "no_municipality": np.nan,
                                "class_margin_scaled": cols[CLASSES.index(cl)], "inferred_sum": seed[cl].sum(),
                                "region_factor": cols[CLASSES.index(cl)] / seed[cl].sum(), "iterations": nit,
                                "class_change_2024_2025": g_cls[cl], "total_growth_2024_2025": g_tot})
            adj25.append({"year": 2025, "region": rc, "cls": cl, "munis": len(f), "min": f.min(), "median": f.median(),
                          "max": f.max(), "munis_82": len(f82), "min_82": f82.min() if len(f82) else np.nan,
                          "median_82": f82.median() if len(f82) else np.nan, "max_82": f82.max() if len(f82) else np.nan})
        assert np.allclose(X.sum(axis=0).values, cols, rtol=1e-9) and np.allclose(X.sum(axis=1).values, rows, atol=1e-6)
        long = X.stack().rename("vehicles").reset_index().rename(columns={"level_1": "cls"})
        long = long.merge(fac.stack().rename("adj_factor").reset_index().rename(columns={"level_1": "cls"}),
                          on=["muni_code", "cls"], how="left")
        fits25.append(long.assign(year=2025))
    ok("2025 fit: in each region the classes equal the published 2025 counts scaled to the municipal sum, "
       "and every municipality's total = its 2024 total x the region's published growth")
    reg = pd.DataFrame(region_rows)
    adj = pd.concat([pd.DataFrame(adj_rows), pd.DataFrame(adj25)], ignore_index=True)
    c25 = pd.concat(fits25, ignore_index=True)

    # ---------------- assemble the table of the 82
    a["adj_factor"] = np.nan; b["adj_factor"] = np.nan
    allrows = pd.concat([a, b, c, c25], ignore_index=True)
    allrows = allrows[allrows.muni_code.isin(codes82)]
    grid = pd.MultiIndex.from_product([range(2011, 2026), sorted(codes82), CLASSES], names=["year", "muni_code", "cls"])
    tab = allrows.groupby(["year", "muni_code", "cls"]).agg(vehicles=("vehicles", "sum"), adj_factor=("adj_factor", "first"))
    assert not allrows.duplicated(["year", "muni_code", "cls"]).any()
    tab = tab.reindex(grid).reset_index()
    tab["vehicles"] = tab.vehicles.fillna(0.0)
    tab = tab.merge(m82, on="muni_code", how="left")
    tot = tab.groupby(["year", "muni_code"]).vehicles.transform("sum")
    tab["share"] = np.where(tot > 0, tab.vehicles / tot.where(tot > 0, 1), np.nan)
    tab["status"] = tab.year.map(STATUS)
    tab = tab[["year", "muni_code", "muni_name", "part", "region", "cls", "vehicles", "share", "status", "adj_factor"]]
    tab = tab.sort_values(["year", "muni_code", "cls"]).reset_index(drop=True)
    assert len(tab) == 15 * 82 * 3
    # municipality totals against the files (2011-2024) and against the 2025 rule
    mt = tab.groupby(["year", "muni_code"]).vehicles.sum()
    v82 = vbm[vbm.muni_code.isin(codes82)].set_index(["year", "muni_code"]).n
    j = pd.concat([mt.rename("table"), v82.rename("file")], axis=1).fillna(0)
    j = j[j.index.get_level_values(0) <= 2024]
    dmax = (j.table - j.file).abs().max()
    assert dmax < 1e-6, dmax
    ok(f"every municipality-year 2011-2024 of the 82: the classes add up to vehicles_by_municipality.csv (max diff {dmax:.1e})")
    zero = j[j.file == 0]
    print("municipality-years of the 82 with no vehicle in the file (share left blank):",
          sorted({(int(y), m82.set_index('muni_code').muni_name[mc]) for y, mc in zero.index}))
    out = tab.copy()
    out["vehicles"] = out.vehicles.round(4); out["share"] = out.share.round(8); out["adj_factor"] = out.adj_factor.round(6)
    out.to_csv(HERE / "fuel_class_by_municipality_2011_2025.csv", index=False)

    # parts
    parts = []
    for part, g in [("island", tab[tab.part == "island"]), ("laval", tab[tab.part == "laval"]), ("ring", tab[tab.part == "ring"]), ("all82", tab)]:
        s = g.groupby(["year", "cls"]).vehicles.sum().reset_index()
        s["share"] = s.vehicles / s.groupby("year").vehicles.transform("sum")
        parts.append(s.assign(part=part))
    pt = pd.concat(parts, ignore_index=True)[["year", "part", "cls", "vehicles", "share"]]
    pto = pt.copy(); pto["vehicles"] = pto.vehicles.round(3); pto["share"] = pto.share.round(8)
    pto.to_csv(HERE / "fuel_class_totals_by_part.csv", index=False)
    # Laval: region 13 is one municipality, so its classes equal the published counts where the file total = published
    for y in (2023, 2024, 2025):
        lv = pt[(pt.year == y) & (pt.part == "laval")].set_index("cls").vehicles
        pb = pc[(pc.year == y) & (pc.region == "13")].set_index("cls").published
        print(f"Laval {y}: table", lv.round(1).to_dict(), "published", pb.to_dict())

    # ---------------- statistics for the report
    print("\n=== REGION-LEVEL FIT, 2023-2025 ===")
    print(reg.round(4).to_string(index=False))
    print("\n=== ADJUSTMENT FACTORS (fitted / seed) BY REGION, CLASS, YEAR: all municipalities of the region, then the 82 only ===")
    print(adj.round(4).to_string(index=False))
    print("\n=== ONSET: the 82 at the end of 2011 (inferred backward) ===")
    o = pt[(pt.year == 2011)].pivot(index="part", columns="cls", values="vehicles")
    print(o.round(1).to_string())
    print("\n=== PARTS: vehicles by class and year ===")
    pv = pt.pivot_table(index=["part", "year"], columns="cls", values="vehicles")
    pv["total"] = pv.sum(axis=1)
    pv["bev_share_pct"] = 100 * pv.bev / pv.total; pv["hybrid_share_pct"] = 100 * pv.hybrid / pv.total
    print(pv.round(2).to_string())
    print("\n=== FALLS: part-years in which a class's count falls from the previous year end ===")
    pv2 = pt.pivot_table(index=["part", "cls"], columns="year", values="vehicles")
    falls = []
    for (part, cl), r in pv2.iterrows():
        for y in range(2012, 2026):
            if r[y] < r[y - 1]:
                falls.append({"part": part, "cls": cl, "year": y, "prev": r[y - 1], "this": r[y], "change": r[y] - r[y - 1],
                              "pct": 100 * (r[y] / r[y - 1] - 1)})
    print(pd.DataFrame(falls).round(2).to_string(index=False))
    print("\n=== FALLS: municipality-years (of the 82) in which a class's SHARE falls from the previous year end ===")
    sh = tab.pivot_table(index=["muni_code", "cls"], columns="year", values="share")
    fl = []
    for (mc, cl), r in sh.iterrows():
        for y in range(2012, 2026):
            if pd.notna(r.get(y)) and pd.notna(r.get(y - 1)) and r[y] < r[y - 1] - 1e-12:
                fl.append({"muni_code": mc, "cls": cl, "year": y})
    fl = pd.DataFrame(fl)
    print(fl.groupby(["cls", "year"]).size().unstack(0).fillna(0).astype(int).to_string())
    nb = int((sh.loc[pd.IndexSlice[:, "bev"], :].iloc[:, 1:].notna().values & sh.loc[pd.IndexSlice[:, "bev"], :].iloc[:, :-1].notna().values).sum())
    print("totals by class:", fl.groupby("cls").size().to_dict(), "of", nb,
          "municipality-year transitions per class with both shares defined (2011->2012 ... 2024->2025)")
    print("\n=== FALLS: municipality-years (of the 82) in which a class's COUNT falls (hybrid, bev) ===")
    cnt = tab.pivot_table(index=["muni_code", "cls"], columns="year", values="vehicles")
    fc = []
    for (mc, cl), r in cnt.iterrows():
        if cl == "other":
            continue
        for y in range(2012, 2026):
            if r[y] < r[y - 1] - 0.01:
                fc.append({"muni_code": mc, "cls": cl, "year": y, "prev": r[y - 1], "this": r[y], "drop": r[y - 1] - r[y]})
    fc = pd.DataFrame(fc)
    if len(fc):
        print(fc.groupby(["cls", "year"]).agg(munis=("drop", "size"), vehicles_lost=("drop", "sum")).round(1).to_string())
        big = fc[fc["drop"] >= 10].merge(m82[["muni_code", "muni_name", "part"]], on="muni_code")
        print("falls of 10 vehicles or more:")
        print(big.round(1).sort_values(["year", "cls"]).to_string(index=False))
    print("\nMont-Royal (66072), vehicles in the files (vehicles_by_municipality.csv), 2020-2024:",
          vbm[(vbm.muni_code == "66072") & vbm.year.between(2020, 2024)].set_index("year").n.to_dict())
    print("Mont-Royal in this table, by class:")
    print(tab[(tab.muni_code == "66072") & tab.year.between(2020, 2025)].pivot(index="year", columns="cls", values="vehicles").round(1).to_string())

    # the backward step applied to 2017 (reference 2018-2020, one year back), the 82 by part, against the record
    print("\n=== JOIN 2016->2017: the backward method applied to 2017 from 2018-2020, the 82, against the 2017 record ===")
    qvr_infer.infer(con, "fuel", 2017, [2018, 2019, 2020], "hb17", backward=True)
    h = con.execute("SELECT muni_code, value, truth, sum(n) AS n FROM hb17 GROUP BY ALL").df()
    h = h[h.muni_code.isin(codes82)].merge(m82[["muni_code", "part"]], on="muni_code")
    h["cls_inf"] = h.value.map(cls_of); h["cls_true"] = h.truth.map(cls_of)
    rows = []
    for part, g in list(h.groupby("part")) + [("all82", h)]:
        ii = g.groupby("cls_inf").n.sum(); tt = g.groupby("cls_true").n.sum()
        for cl in CLASSES:
            rows.append({"part": part, "cls": cl, "recorded_2017": tt.get(cl, 0), "inferred_2017_from_2018_2020": ii.get(cl, 0),
                         "pct_error": 100 * (ii.get(cl, 0) / tt.get(cl, 0) - 1)})
    print(pd.DataFrame(rows).round(2).to_string(index=False))

    # joins
    print("\n=== JOINS 2016->2017 and 2022->2023, by part (vehicles; change from the previous year end) ===")
    for part in ["island", "laval", "ring", "all82"]:
        r = pv.loc[part]
        print(part)
        print(pd.DataFrame({y: r.loc[y, ["bev", "hybrid", "other", "total"]] for y in range(2014, 2026)}).round(0).to_string())
    # 2023: inferred split against fitted, the 82
    inf82 = inf[inf.muni_code.isin(codes82)].groupby(["year", "cls"]).n.sum().unstack()
    print("\nthe 82, inferred (before fitting) against fitted, 2023-2024:")
    fit82 = tab[tab.year.isin([2023, 2024])].groupby(["year", "cls"]).vehicles.sum().unstack()
    print(pd.concat({"inferred": inf82, "fitted": fit82}, axis=1).round(1).to_string())
    # the backward step's own hold-out, Québec, for reference
    hb = pd.read_csv(T / "holdout_backward.csv")
    print("\nholdout_backward.csv (existing; Québec and Montréal, H, W, L):")
    print(hb[hb.fuel.isin(["H", "W", "L"])].to_string(index=False))

    # ---------------- oldest model year among hybrid and bev in the 82, 2017 file
    print("\n=== 2017 FILE (first file recording fuel): oldest model years, the 82 ===")
    lst = ",".join(f"'{x}'" for x in sorted(codes82))
    for lab, fu in (("hybrid (H, W)", "('H','W')"), ("bev (L)", "('L')")):
        q = con.execute(f"""SELECT model_year, fuel, upper(make_raw) make, upper(coalesce(model_raw,'')) model, count(*) n
                            FROM read_parquet('{paths.parquet(2017)}') WHERE muni_code IN ({lst}) AND fuel IN {fu}
                            GROUP BY ALL ORDER BY model_year NULLS LAST, n DESC""").df()
        tot_n = q.n.sum(); nul = q[q.model_year.isna()].n.sum()
        print(f"{lab}: {tot_n} vehicles, {nul} with no model year; oldest model year {q.model_year.min():.0f}")
        print(q.head(15).to_string(index=False))
        byy = q.groupby("model_year").n.sum()
        print("vehicles by model year, first ten model years:", {int(k): int(v) for k, v in byy.head(10).items()})
        qa = con.execute(f"""SELECT model_year, fuel, upper(make_raw) make, upper(coalesce(model_raw,'')) model, count(*) n
                             FROM read_parquet('{paths.parquet(2017)}') WHERE muni_code IN ({lst}) AND fuel IN {fu} AND vtype = 'AU'
                             GROUP BY ALL ORDER BY model_year NULLS LAST, n DESC""").df()
        print(f"  of which automobiles and light trucks (vtype AU): {qa.n.sum()}; oldest model year {qa.model_year.min():.0f}")
        print(qa.head(8).to_string(index=False))
        print("  by vehicle type:", con.execute(f"SELECT vtype, count(*), min(model_year) FROM read_parquet('{paths.parquet(2017)}') "
                                               f"WHERE muni_code IN ({lst}) AND fuel IN {fu} GROUP BY 1 ORDER BY 2 DESC").fetchall())
    # the same, file counts of hybrid and bev in the 82 in 2017 (recorded)
    print("\nthe 82 in the 2017 file, by fuel code:",
          con.execute(f"SELECT fuel, count(*) FROM read_parquet('{paths.parquet(2017)}') WHERE muni_code IN ({lst}) "
                      f"AND fuel IN ('H','W','L') GROUP BY 1 ORDER BY 1").fetchall())
    reg.round(6).to_csv(HERE / "fuel_fit_by_region_2023_2025.csv", index=False)
    adj.round(6).to_csv(HERE / "fuel_adjustment_factors_2023_2025.csv", index=False)


if __name__ == "__main__":
    main()
