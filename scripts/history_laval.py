"""Stage 15: Laval, and the island of Montréal and Laval: the counts found for Laval, the value used each year
(1899-2025) and the total of the two, as shown in the two videos.

UNLIKE the long record (stage 13, where nothing is joined and no gap is filled), the two tables written here FILL
the years with no count by a model. An interpolated value is a model, not a count and never a forecast; nothing is
computed after 2025. Laval and the island of Montréal are separate columns, and their sum is always labelled
« the island of Montréal and Laval ».

Reads
  derived/tables/history_laval_series.csv   the figures found for Laval (the SAAQ's region 13 from 1998) and, before
        it, for the units the sources print: the county of Laval and towns printed apart, the row « Ile-Jésus », the
        county by issuing office and by owner's residence, the Régie's region, Statistics Canada's row « Laval ».
        Assembled from published sources read on the page (history/README.md); not reproduced from a file here.
  derived/tables/history_tests_laval.txt    the match tests for Laval (the figures quoted in the note are read from it).
  video-cars-in-montreal-1899-2025/island_values_by_year_1899-2025.csv   the island's value of each year (a published
        count in 78 years, an interpolated value in 49), as shown in the video of the island.
Writes
  derived/tables/history_laval_values_by_year.csv        Laval's value of each year, with its rule and status.
  derived/tables/history_two_islands_values_by_year.csv  the island's part, Laval's part, their total, the status
        shown and the modelled share, by year.

Laval's value, by year:
  1899-1925          the island's value of the year x Laval's share of 1926 (a model);
  1926-1940          the sum of the county of Laval and the towns printed apart (1926-1928 the yearbook's rows, with 273
                     for Laval-des-Rapides in 1928; 1929-1940 the federal reports' rows);
  1941-1942          the row « Ile-Jésus »;
  1943-1946          the federal reports print ONE row for the two islands (« Iles-de-Montréal & Jésus »): the total
                     shown is that row and nothing is added for Laval. Laval's value of these years (an interpolation)
                     only splits the row in two, for the dots of the video;
  1947-1953, 1955    the county row by issuing office;       1954, 1956   interpolated (a model);
  1957-1959          the county row by owner's residence;    1960-1979    interpolated (a model);
  1980-1988          the Régie's regional total;             1989-1997    interpolated (a model; Statistics Canada's
                     rows of 1992-1998 are another measure and are not used);
  1998-2025          the SAAQ's vehicles in circulation, region 13.
Interpolation: a monotone piecewise cubic (PCHIP) on the logarithm between the neighbouring counts, each count placed
at December 31 of its year: the rule used for the island.
Status of a year of the total: « published count » where both parts are counts, or where one part is a model and is
under 5 % of the total (the table names that part and its share); « published count and interpolated value » where
one part is a model of 5 % or more; « interpolated value » where both are.

Run:  ~/.venvs/omd/bin/python scripts/history_laval.py      (writes the two tables; prints the checks)
"""
import re

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

import paths

T = paths.TABLES
ISLAND_VALUES = paths.REPO / "video-cars-in-montreal-1899-2025" / "island_values_by_year_1899-2025.csv"
YEARS = range(1899, 2026)
THRESHOLD_PCT = 5.0
LAVAL_MUNICIPALITY = "65005"
COUNT, MODEL = "count as printed", "a model"
# The counts used: (kind in history_laval_series.csv, years, kind as written in the output, status)
USE = [
    ("sum_county_of_laval_and_towns_yearbook_rows", range(1926, 1929),
     "sum of the county of Laval and the towns printed apart (yearbook's rows)", "sum of published rows"),
    ("sum_county_of_laval_and_towns_federal_rows", range(1929, 1941),
     "sum of the county of Laval and the towns printed apart (federal pages' rows)", "sum of published rows"),
    ("federal_ile_jesus_row", range(1941, 1943), "row « Ile-Jésus »", "published count"),
    ("federal_county_row", [*range(1947, 1954), 1955], "county row by issuing office", "published count"),
    ("federal_county_row", range(1957, 1960), "county row by owner's residence", "published count"),
    ("regie_all_vehicles", range(1980, 1989), "Régie, vehicles in circulation (regional total)", "published count"),
    ("saaq_all_vehicles", range(1998, 2026), "SAAQ, vehicles in circulation, region 13", "published count"),
]
COMBINED = range(1943, 1947)            # one printed row for the two islands
OTHER_MEASURE = range(1992, 1998)       # a federal row of another kind exists and is not used


def series():
    """The figures found for Laval and for the units printed before it, one row a figure."""
    return pd.read_csv(T / "history_laval_series.csv", keep_default_na=False)


def kind(s, k):
    """One kind of the series as values by year (a kind with one row a year)."""
    d = s[s.kind == k]
    assert d.year.is_unique, k
    return d.set_index("year").value.sort_index()


def island_values():
    """The island's value of each year, 1899-2025, and whether it is a published count."""
    d = pd.read_csv(ISLAND_VALUES).set_index("year")
    assert list(d.index) == list(YEARS)
    return d.value.astype(int), d.status.eq("published count")


def knots(s):
    """The 65 counts of Laval used: year -> (value, kind as written, status)."""
    out = {}
    for k, years, label, status in USE:
        v = kind(s, k)
        for y in years:
            assert y in v.index and y not in out, (k, y)
            out[y] = (int(v[y]), label, status)
    return out


def compute():
    """The two tables, from the series and the island's values."""
    s = series()
    isl, isl_count = island_values()
    kn = knots(s)
    ky = np.array(sorted(kn))
    pch = PchipInterpolator(ky + 1.0, np.log(np.array([kn[y][0] for y in ky], dtype=float)))   # each count at December 31
    first = int(ky.min())
    share = kn[first][0] / isl[first]
    rows = []
    for y in YEARS:
        if y in kn:
            v, label, status = kn[y]
            rows.append((y, v, COUNT, status, label))
        elif y < first:
            rows.append((y, int(round(isl[y] * share)),
                         f"the island's value of the year x Laval's share of {first} ({kn[first][0]:,} / {int(isl[first]):,})", MODEL, ""))
        else:
            rule = "interpolation between the neighbouring counts (monotone piecewise cubic on the logarithm)"
            if y in COMBINED:
                rule += ("; USED FOR THE DOTS ONLY: the total shown is the row « Iles-de-Montréal & Jésus », which is the "
                         "island's value of the posted video, and nothing is added for Laval")
            if y in OTHER_MEASURE:
                rule += "; a figure of another kind (the federal row) exists and is not used"
            rows.append((y, int(round(float(np.exp(pch(y + 1.0))))), rule, MODEL, ""))
    V = pd.DataFrame(rows, columns=["year", "value", "rule", "status", "kind"])
    lv = V.set_index("year")
    rows = []
    for y in YEARS:
        i_count, l_count = bool(isl_count[y]), lv.rule[y] == COUNT
        i, la = int(isl[y]), int(lv.value[y])
        note, mpart, mshare = "", "", np.nan
        if y in COMBINED:
            total, island_part, shown = i, i - la, "published count"       # the combined row: nothing added for Laval
            i_status, l_status = "the total less Laval's part (a model): for the dots only", "a model: for the dots only"
            note = ("the total shown is the row « Iles-de-Montréal & Jésus » (one row for the two islands); "
                    "the split between them is a model and is used for the dots only")
        else:
            total, island_part = i + la, i
            shown = ("published count" if i_count and l_count else
                     "interpolated value" if not i_count and not l_count else "published count and interpolated value")
            if i_count != l_count:
                mpart = "Laval" if i_count else "the island"
                mshare = 100.0 * (la if i_count else i) / total
                if mshare < THRESHOLD_PCT:
                    shown = "published count"
                note = "the island's part is a count, Laval's a model" if i_count else "Laval's part is a count, the island's a model"
            elif not i_count:
                mpart, mshare = "both", 100.0
            i_status, l_status = (COUNT if i_count else MODEL), lv.status[y]
        rows.append((y, island_part, i_status, la, l_status, total, shown, mpart, "" if np.isnan(mshare) else round(mshare, 2), note))
    W = pd.DataFrame(rows, columns=["year", "island", "island_status", "laval", "laval_status", "total", "status_shown",
                                    "modelled_part", "modelled_share_pct", "note"])
    assert (W.island + W.laval == W.total).all()
    return V, W


def values():
    """Laval's value of each year (history_laval_values_by_year.csv), indexed by year."""
    return pd.read_csv(T / "history_laval_values_by_year.csv", keep_default_na=False).set_index("year")


def two_islands():
    """The island of Montréal and Laval by year (history_two_islands_values_by_year.csv), indexed by year."""
    d = pd.read_csv(T / "history_two_islands_values_by_year.csv", keep_default_na=False).set_index("year")
    d["modelled_share_pct"] = pd.to_numeric(d.modelled_share_pct, errors="coerce")
    return d


def tests():
    """The figures of the match tests, read from history_tests_laval.txt (nothing typed here)."""
    txt = (T / "history_tests_laval.txt").read_text(encoding="utf-8")
    t1 = re.findall(r"^  edition (\d{4}), (\d{4}): total (\d+) vs open data (\d+) ", txt, re.M)
    t2 = re.findall(r"^  (\d{4}) against (\d{4}), (\d{4}): total (\d+) vs (\d+) .*?\(promenade \+ institutional \+ taxi\) (\d+) vs (\d+) .*?"
                    r"promenade automobiles and light trucks alone (\d+) vs (\d+) ", txt, re.M)
    t5 = re.search(r"^  (\d{4}): 53-219 total (\d+) vs the SAAQ's Bilan 2003, Laval \(13\): .*? = (\d+) \(", txt, re.M)
    t5b = re.search(r"Against the SAAQ's ALL vehicles in \d{4} \((\d+)\)", txt)
    t6 = re.findall(r"^  (\d{4}): federal (\d+) vs yearbook (\d+) \(", txt, re.M)
    t3 = re.search(r"Continuity across the change of source: (\d{4}) open data (\d+) all, (\d+) type AU, (\d+) PAU; (\d{4}) published (\d+), (\d+), (\d+)\.", txt)
    t6b = re.findall(r"^    (\d{4}) ([^:]+): federal (\d+) vs yearbook (\d+) \(", txt, re.M)
    assert len(t1) == 13 and len(t2) == 8 and t3 and t5 and t5b and len(t6) == 10 and len(t6b) == 9, "history_tests_laval.txt: layout not recognized"
    pc = lambda a, b: 100 * (int(a) / int(b) - 1)                 # percentages computed here from the two counts: rounded once
    up = lambda x: np.ceil(100 * x - 1e-9) / 100                  # « within » a figure: rounded up to the second decimal
    chain = [r for r in t2 if int(r[1]) <= 2011]                  # the editions that carry the series back from the open data
    return dict(
        overlap_years=sorted({int(r[1]) for r in t1}), overlap_n=len(t1), overlap_equal=all(r[2] == r[3] for r in t1),
        chain_years=sorted({int(r[2]) for r in chain}),
        chain_total_max=max(abs(int(r[3]) - int(r[4])) for r in chain),                       # in vehicles
        chain_road_within=up(max(abs(pc(r[5], r[6])) for r in chain)),
        chain_personal=sorted(-pc(r[7], r[8]) for r in chain if r[7] != r[8]),                # % below, where it differs
        federal_year=int(t5.group(1)), federal_total=int(t5.group(2)), saaq_same_categories=int(t5.group(3)),
        saaq_all_that_year=int(t5b.group(1)),
        source_change=dict(years=(int(t3.group(1)), int(t3.group(5))), total=(int(t3.group(2)), int(t3.group(6))),
                           personal=(int(t3.group(4)), int(t3.group(8)))),         # open data of 2022, published tables of 2023
        county_same=[int(y) for y, a, b in t6 if a == b], county_other={int(y): int(a) - int(b) for y, a, b in t6 if a != b},
        towns_n=len(t6b), towns_other=[(int(y), name, int(a), int(b)) for y, name, a, b in t6b if a != b])


def check(verbose=False):
    """The Laval tables against one another and against this repository's own tables. Stops on a difference."""
    s, out = series(), []
    V, W = compute()
    for name, d in (("history_laval_values_by_year.csv", V), ("history_two_islands_values_by_year.csv", W)):
        on_disk = pd.read_csv(T / name, keep_default_na=False)
        assert on_disk.astype(str).equals(pd.read_csv(pd.io.common.StringIO(d.to_csv(index=False)), keep_default_na=False).astype(str)), name + ": rerun scripts/history_laval.py"
    out.append("the two tables of values on disk equal the values recomputed from the series and the island's values")
    saaq = kind(s, "saaq_all_vehicles")
    v = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    mun = v[v.muni_code == LAVAL_MUNICIPALITY].set_index("year").n
    assert len(mun) == 14 and (saaq.reindex(mun.index) == mun).all()
    out.append(f"SAAQ, region 13, all vehicles, {mun.index.min()}-{mun.index.max()}: equal to the municipality of Laval in vehicles_by_municipality.csv (14 years)")
    p = pd.read_csv(paths.REPO / "saaq-released-tables-03.06.35334" / "derived" / "published_by_region_use_type_fuel.csv")
    pub = p[(p.region == "Laval (13)") & (p.vehicle == "(block total)")].groupby("year").total.sum()
    assert len(pub) == 3 and (saaq.reindex(pub.index) == pub).all()
    out.append(f"SAAQ, region 13, all vehicles, {pub.index.min()}-{pub.index.max()}: equal to the block totals of the published tables (file 03.06.35334)")
    for k_sum, k_county, k_town in (("sum_county_of_laval_and_towns_yearbook_rows", "yearbook_county_excluding_towns", "yearbook_town"),
                                    ("sum_county_of_laval_and_towns_federal_rows", "federal_county_excluding_towns", "federal_town")):
        sm, county = kind(s, k_sum), kind(s, k_county)
        towns = s[(s.kind == k_town) & ~s.unit_as_printed.str.contains("Montréal")].groupby("year").value.sum()   # « Laval-de-Montréal » is in no sum
        assert (sm == (county + towns).reindex(sm.index)).all(), k_sum
        out.append(f"{k_sum}, {sm.index.min()}-{sm.index.max()}: each sum equals the county row plus the towns' rows of the same source ({len(sm)} years)")
    lv = V.set_index("year")
    kn = knots(s)
    ky = sorted(kn)
    assert all(min(kn[a][0], kn[b][0]) <= lv.value[y] <= max(kn[a][0], kn[b][0]) for a, b in zip(ky[:-1], ky[1:]) for y in range(a + 1, b))
    out.append("every interpolated value lies between its two neighbouring counts")
    isl, isl_count = island_values()
    w = W.set_index("year")
    assert (w.total.loc[list(COMBINED)] == isl.loc[list(COMBINED)]).all() and (w.total.drop(list(COMBINED)) == (isl + lv.value).drop(list(COMBINED))).all()
    out.append("the total is the island's value plus Laval's, except 1943-1946, where it is the island's value (one printed row for the two islands)")
    t = tests()
    assert t["overlap_equal"] and t["federal_total"] == t["saaq_same_categories"] == int(kind(s, "statcan_road_vehicles_four_wheels")[t["federal_year"]])
    assert t["saaq_all_that_year"] == saaq[t["federal_year"]]
    sc = t["source_change"]
    assert sc["total"] == (saaq[sc["years"][0]], saaq[sc["years"][1]])
    out.append("tests file: read; the editions equal the open data's total in every overlap year; the federal row of 1998 equals the SAAQ's same categories")
    if verbose:
        print("\n".join(out))
    return out


def summary(W=None):
    """Counts of years by status, for the texts (nothing typed there)."""
    W = two_islands() if W is None else W
    V = values()
    return dict(
        laval_counts=int((V.rule == COUNT).sum()), laval_models=int((V.rule != COUNT).sum()),
        shown=W.status_shown.value_counts().to_dict(),
        named=int(((W.status_shown == "published count") & W.modelled_part.isin(["Laval", "the island"])).sum()))


if __name__ == "__main__":
    V, W = compute()
    V.to_csv(T / "history_laval_values_by_year.csv", index=False)
    W.to_csv(T / "history_two_islands_values_by_year.csv", index=False)
    print("written:", T / "history_laval_values_by_year.csv", T / "history_two_islands_values_by_year.csv")
    check(verbose=True)
    print(summary(), tests())
