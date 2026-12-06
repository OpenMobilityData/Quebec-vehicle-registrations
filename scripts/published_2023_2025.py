"""Stage 12: the SAAQ's own tables of vehicles in circulation on December 31 of 2023, 2024 and 2025, and the
inference of stage 4 set against them.

Source. A PDF the SAAQ released on July 20, 2026 to another requester under the access Act (file 03.06.35334) and
posted on its website; kept unmodified in saaq-released-tables-03.06.35334/raw/. One table a
year: vehicles authorized to circulate on December 31 by administrative region of the owner's residence, type of
use, type of vehicle and fuel. The script reads the PDF's text layer (pdftotext -layout). Five pages are images
with no text layer (the internal note, p. 3, and pp. 4, 23, 42 and 57): region 01 is absent from all three years,
region 02 is partial, and in 2025 region 17 is absent and the rows « Hors Québec ou non précisée » are partial.
The province's rows (the table's « Total ») and those of the Montréal region (06) are read whole in all three years.

Checks made at each run (the script stops if one fails):
  - the province's totals are 7,169,989 (2023), 7,189,595 (2024) and 7,280,404 (2025), the figures of the SAAQ's
    covering note; the Montréal region's total of 2023 is 998,639;
  - in every row read, the thirteen fuel columns add up to the row's total;
  - in every region read whole, the rows of each type of use add up to its line, and the four uses to the region's total.

Which rows are « automobiles and light trucks ». The open data's type AU is, in the 2022 file, the classes PAU, CAU,
RAU and HAU (the four rows « Automobile ou camion léger » of the published table, one per type of use) plus 215
vehicles of class COT (« autres »), which the published table does not separate from its row « Autres ». The
published count used here is the four rows « Automobile ou camion léger » plus the row « Taxi » (zero in these
years: the table's note 3 says vehicles qualified for paid passenger transport are counted under « Automobile ou
camion léger » since October 10, 2020). The few automobiles the open data class under « autres » are not separable.

The inferred figures compared are those of infer.py, untouched: type_by_municipality.csv, fuel_by_municipality.csv
(all vehicle types) and automobile_fuel_by_year.csv (automobiles and light trucks). For the island of Montréal (the
SAAQ's region 06) the inferred figure is the sum of the municipalities whose code begins with 66. The island is
never the municipality of Montréal (code 66023), for which nothing is published after 2022.

Outputs:
  saaq-released-tables-03.06.35334/derived/published_by_region_use_type_fuel.csv   every row read, as printed
  derived/tables/published_quebec_2023_2025.csv            the province, by vehicle group, use and fuel
  derived/tables/published_montreal_region_2023_2025.csv   the same for the Montréal region (06), the island
  derived/tables/inference_vs_published.csv                2023 and 2024: published, inferred, difference in %
                                                           (the footing column says which vehicles are counted on both sides)
Run:  ~/.venvs/omd/bin/python scripts/published_2023_2025.py
"""
import csv
import re
import subprocess

import pandas as pd

import paths

FOLDER = paths.REPO / "saaq-released-tables-03.06.35334"
PDF = FOLDER / "raw" / "demande-acces-03.06.35334-statistiques-immatriculation.pdf"
SOURCE = "SAAQ, tables released under the access Act to another requester, file 03.06.35334 (July 20, 2026)"
YEARS = (2023, 2024, 2025)
FUELS = ["essence", "diesel", "hybride", "hybride_branchable", "electrique", "hydrogene", "methanol", "gaz_naturel",
         "propane", "ethanol", "autres", "non_propulse", "non_precise", "total"]
# Codes of the open data's fuel column. E, D, H, W and L are the five used in this repository; C, M, N and P were
# matched by their counts in the 2022 file (68, 1, 1,045, 7,714 against 65, 1, 1,032, 7,867 published for 2023).
FUEL_CODE = {"essence": "E", "diesel": "D", "hybride": "H", "hybride_branchable": "W", "electrique": "L", "hydrogene": "C",
             "methanol": "M", "gaz_naturel": "N", "propane": "P", "ethanol": "", "autres": "", "non_propulse": "", "non_precise": "",
             "total": "all"}
FUEL_NAME = {"essence": "gasoline", "diesel": "diesel", "hybride": "hybrid", "hybride_branchable": "plug-in hybrid",
             "electrique": "electric", "hydrogene": "hydrogen", "methanol": "methanol", "gaz_naturel": "natural gas",
             "propane": "propane", "ethanol": "ethanol", "autres": "other", "non_propulse": "not propelled",
             "non_precise": "not stated", "total": "all fuels"}
USES = {"Promenade": "personal (promenade)",
        "Utilisation institutionnelle, professionnelle ou commerciale": "institutional, professional or commercial",
        "Circulation restreinte": "restricted circulation", "Hors réseau": "off the road network"}
# Rows of the published table -> vehicle group, and the open data's type code where the classes of the 2022 file
# correspond one to one (checked on the 2022 file by class and type; no code where they do not).
GROUPS = {"Automobile ou camion léger": ("automobiles and light trucks", "AU"), "Taxi": ("automobiles and light trucks", "AU"),
          "Motocyclette": ("motorcycles", "MC"), "Cyclomoteur": ("mopeds", "CY"), "Habitation motorisée": ("motorhomes", "HM"),
          "Autobus": ("buses", ""), "Autobus scolaire": ("school buses", ""), "Camion ou tracteur routier": ("trucks and road tractors", ""),
          "Véhicule-outil": ("tool vehicles", ""), "Motoneige": ("snowmobiles", "MN"), "Véhicule tout-terrain": ("all-terrain vehicles", "VT"),
          "Autres": ("other vehicles", "")}
PROVINCE, ISLAND, NOREGION = "Ensemble du Québec", "Montréal (06)", "Hors Québec ou non précisée"
EXPECTED_TOTALS = {(PROVINCE, 2023): 7169989, (PROVINCE, 2024): 7189595, (PROVINCE, 2025): 7280404, (ISLAND, 2023): 998639}
ROWS_PER_REGION = 45          # 44 lines and the region's total


def parse():
    """Every numeric row of the text layer: year, page, region, type of use, parent row, vehicle row, fourteen counts."""
    text = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    rows, year, region, use, parent, read = [], None, None, None, None, True
    for pno, page in enumerate(text.split("\f"), 1):
        m = re.search(r"type de carburant, (20\d\d)", page)
        if m and int(m.group(1)) != year:
            year, region, use, parent = int(m.group(1)), None, None, None
        for line in page.splitlines():
            cells = [c for c in re.split(r"\s{2,}", line.strip()) if c]
            if len(cells) < 15 or not all(re.fullmatch(r"\d[\d ]*", c) for c in cells[-14:]):
                continue
            vals = [int(c.replace(" ", "")) for c in cells[-14:]]
            label = re.sub(r"(?<=[a-zé])\d$", "", " ".join(cells[:-14]).strip())          # footnote marks
            m2 = re.match(r"^(.+?)\s+(Promenade)$", label)
            if m2:                                                                      # a region begins
                region, label, read = (PROVINCE if m2.group(1) == "Total" else m2.group(1)), "Promenade", True
            elif region is None:
                # the region's first lines are on a page without text layer; the tables follow one order, so the
                # region is known: 02 after the first page of each year, and in 2025 the rows with no region after p. 57
                region, read = ("Saguenay–Lac-Saint-Jean (02)" if pno < 57 else NOREGION), False
            if label == "Total":
                rows.append([year, pno, region, "(region total)", "", "Total"] + vals + ["yes" if read else "no"])
                region = use = parent = None
            elif label in USES:
                use, parent = label, None
                rows.append([year, pno, region, use, "", "(block total)"] + vals + ["yes" if read else "no"])
            elif label.startswith("- "):
                rows.append([year, pno, region, use or "", parent or "", label[2:]] + vals + ["yes" if read else "no"])
            else:
                parent = label
                rows.append([year, pno, region, use or "", "", label] + vals + ["yes" if read else "no"])
    return pd.DataFrame(rows, columns=["year", "pdf_page", "region", "use", "parent", "vehicle"] + FUELS + ["region_label_read"])


def check(d):
    assert (d[FUELS[:-1]].sum(axis=1) == d.total).all(), "a row's fuel columns do not add up to its total"
    whole = []
    for (y, r), g in d.groupby(["year", "region"]):
        if len(g) != ROWS_PER_REGION or (g.region_label_read != "yes").any():
            continue
        whole.append((y, r))
        tot = g[g.use == "(region total)"].iloc[0]
        blocks = g[g.vehicle == "(block total)"]
        types = g[(g.vehicle != "(block total)") & (g.parent == "") & (g.use != "(region total)")]
        subs = g[g.parent != ""]
        au = types[types.vehicle == "Automobile ou camion léger"]
        for c in FUELS:
            assert blocks[c].sum() == tot[c], (y, r, c, "uses do not add up to the region's total")
            assert types.groupby("use")[c].sum().to_dict() == blocks.set_index("use")[c].to_dict(), (y, r, c, "rows do not add up to their use")
            assert subs.groupby("use")[c].sum().to_dict() == au.set_index("use")[c].to_dict(), (y, r, c, "automobiles, light trucks and not stated do not add up")
    for (r, y), v in EXPECTED_TOTALS.items():
        got = int(d[(d.region == r) & (d.year == y) & (d.use == "(region total)")].total.iloc[0])
        assert got == v, (r, y, got, v)
        assert (y, r) in whole, (y, r, "not read whole")
    for y in YEARS:
        assert (y, PROVINCE) in whole and (y, ISLAND) in whole, y
    return whole


def tidy(d, region, scope):
    """One region's rows as a long table: year, scope, vehicle group, type code, use, fuel, vehicles. Every row is a
    count published by the SAAQ (SOURCE); `vtype` and `fuel` are the open data's codes where one corresponds."""
    g = d[d.region == region]
    out = []
    for y in YEARS:
        gy = g[g.year == y]
        lines = gy[(gy.parent == "") & (gy.use != "(region total)") & (gy.vehicle != "(block total)")]
        parts = [("all vehicles", "", "all uses", gy[gy.use == "(region total)"][FUELS].sum())]
        parts += [("all vehicles", "", USES[u], r[FUELS]) for u, r in gy[gy.vehicle == "(block total)"].set_index("use").iterrows()]
        lab = lines.assign(group=lines.vehicle.map(lambda v: GROUPS[v][0]), code=lines.vehicle.map(lambda v: GROUPS[v][1]))
        for (grp, code), s in lab.groupby(["group", "code"], sort=False):
            parts.append((grp, code, "all uses", s[FUELS].sum()))
            parts += [(grp, code, USES[u], s2[FUELS].sum()) for u, s2 in s.groupby("use", sort=False)]
        for grp, code, use, vals in parts:
            out += [{"year": y, "scope": scope, "vehicle_group": grp, "vtype": code, "use": use, "fuel": FUEL_CODE[f],
                     "fuel_name": FUEL_NAME[f], "vehicles": int(vals[f]), "basis": "published"} for f in FUELS]
    t = pd.DataFrame(out)
    order = {g_: i for i, g_ in enumerate(["all vehicles"] + list(dict.fromkeys(v[0] for v in GROUPS.values())))}
    uo = {u: i for i, u in enumerate(["all uses"] + list(USES.values()))}
    return t.assign(_g=t.vehicle_group.map(order), _u=t.use.map(uo), _f=t.fuel_name.map({v: i for i, v in enumerate(FUEL_NAME.values())})
                    ).sort_values(["year", "_g", "_u", "_f"]).drop(columns=["_g", "_u", "_f"])


def series(table, group="automobiles and light trucks", use="all uses"):
    """Published counts by year (rows) and fuel code (columns: E, D, H, W, L, all), for build_docs.py and the figures."""
    t = pd.read_csv(paths.TABLES / table, keep_default_na=False)
    t = t[(t.vehicle_group == group) & (t.use == use) & t.fuel.isin(["E", "D", "H", "W", "L", "all"])]
    return t.pivot(index="year", columns="fuel", values="vehicles")


def comparison():
    """inference_vs_published.csv with the difference in % recomputed from the two counts. The CSV's column is rounded
    to three decimals; a percentage shown with fewer decimals in a document or a figure is rounded once, from the counts."""
    c = pd.read_csv(paths.TABLES / "inference_vs_published.csv")
    c["difference_pct"] = 100 * (c.inferred - c.published) / c.published
    return c


def compare(q, i):
    """2023 and 2024: the SAAQ's published count beside the count inferred by infer.py, same footing on both sides."""
    tm = pd.read_csv(paths.TABLES / "type_by_municipality.csv", dtype={"muni_code": str})
    fm = pd.read_csv(paths.TABLES / "fuel_by_municipality.csv", dtype={"muni_code": str})
    af = pd.read_csv(paths.TABLES / "automobile_fuel_by_year.csv"); af = af[af.scope == "Québec"]
    isl_t, isl_f = tm[tm.muni_code.str.startswith("66", na=False)], fm[fm.muni_code.str.startswith("66", na=False)]
    pub = lambda t, grp, fuel: t[(t.vehicle_group == grp) & (t.use == "all uses") & (t.fuel == fuel)].set_index("year").vehicles
    names = {"L": "electric", "W": "plug-in hybrid", "H": "hybrid", "E": "gasoline", "D": "diesel"}
    rows = []

    def add(scope, quantity, footing, published, inferred, inferred_from):
        for y in (2023, 2024):
            assert set(inferred_from[inferred_from.year == y].basis) == {"inferred"}, (quantity, y)
            p_, n_ = int(published[y]), float(inferred[y])
            rows.append({"year": y, "scope": scope, "quantity": quantity, "footing": footing, "published": p_, "inferred": round(n_),
                         "inferred_minus_published": round(n_) - p_, "difference_pct": round(100 * (round(n_) - p_) / p_, 3)})

    A, V = "automobiles and light trucks", "all vehicles"
    au = tm[tm.vtype == "AU"]
    add("Québec", "automobiles and light trucks", A, pub(q, A, "all"), au.groupby("year").n.sum(), au)
    for f in ("L", "W", "H", "E", "D"):                      # all vehicle types: the footing of electrified_by_year.csv
        s = fm[fm.fuel == f]
        add("Québec", names[f], V, pub(q, V, f), s.groupby("year").n.sum(), s)
    for f in ("L", "W", "H", "E", "D"):                      # automobiles and light trucks: the footing of automobile_fuel_by_year.csv
        s = af[af.fuel == f]
        add("Québec", names[f], A, pub(q, A, f), s.set_index("year").vehicles, s)
    for code, grp in (("MN", "snowmobiles"), ("CY", "mopeds")):   # rows « Motoneige » and « Cyclomoteur », every type of use
        s = tm[tm.vtype == code]
        add("Québec", grp, grp, pub(q, grp, "all"), s.groupby("year").n.sum(), s)
    ia = isl_t[isl_t.vtype == "AU"]
    add("Island of Montréal (region 06)", "automobiles and light trucks", A, pub(i, A, "all"), ia.groupby("year").n.sum(), ia)
    il = isl_f[isl_f.fuel == "L"]
    add("Island of Montréal (region 06)", "electric", V, pub(i, V, "L"), il.groupby("year").n.sum(), il)
    return pd.DataFrame(rows)


def main():
    d = parse()
    whole = check(d)
    (FOLDER / "derived").mkdir(exist_ok=True)
    d.to_csv(FOLDER / "derived" / "published_by_region_use_type_fuel.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    q, i = tidy(d, PROVINCE, "Québec"), tidy(d, ISLAND, "Island of Montréal (region 06)")
    q.to_csv(paths.TABLES / "published_quebec_2023_2025.csv", index=False)
    i.to_csv(paths.TABLES / "published_montreal_region_2023_2025.csv", index=False)
    c = compare(q, i)
    c.to_csv(paths.TABLES / "inference_vs_published.csv", index=False)

    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
    n = d.groupby(["region", "year"]).size().unstack("year")
    print(f"{len(d)} rows read; regions read whole in all three years: {sum(all((y, r) in whole for y in YEARS) for r in n.index)} of {len(n)}")
    print(n.to_string())
    ing = pd.read_csv(paths.TABLES / "ingest_summary.csv").set_index("year").n_rows
    for y in YEARS:
        t = int(d[(d.region == PROVINCE) & (d.year == y) & (d.use == "(region total)")].total.iloc[0])
        print(y, "province, published:", t, "| rows of the released file:", int(ing[y]) if y in ing.index else "none")
    for name, t in (("Québec", q), ("Island", i)):
        s = t[(t.use == "all uses") & t.vehicle_group.isin(["all vehicles", "automobiles and light trucks"]) & t.fuel.isin(["all", "E", "D", "H", "W", "L"])]
        print(name); print(s.pivot_table(index=["vehicle_group", "fuel_name"], columns="year", values="vehicles", sort=False).to_string())
    print(c.to_string(index=False))


if __name__ == "__main__":
    main()
