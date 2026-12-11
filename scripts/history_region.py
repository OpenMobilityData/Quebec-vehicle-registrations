"""Stage 16: the 82 municipalities of the Communauté métropolitaine de Montréal, 1899-2025: the island of Montréal, Laval
and « the ring » (the 65 other municipalities), and their total, as shown each year in the video « Cars in Greater
Montréal, 1899-2025 ».

Like stage 15, and UNLIKE the long record (stage 13), the values read here FILL the years with no count: an
interpolated value is a model, not a count and never a forecast, and nothing is drawn after 2025. Outside the island
of Montréal and Laval the municipalities themselves are counted only in 2011-2024; every earlier value of the ring is
an estimate from counts of a larger area (old counties, regions) multiplied by a share of a later year, or is
interpolated, or is scaled from the island; its 2025 value is an estimate. The three parts are never added without
being named.

Reads (nothing is written: the two tables are those of the video's folder, made by its own programs)
  video-cars-in-greater-montreal-1899-2025/region_values_by_year_1899-2025.csv   the island, Laval, the ring, the total,
        the status of each part and the status shown, by year (the record of the video's method page, section 2).
  video-cars-in-greater-montreal-1899-2025/ring_values_by_year_1899-2025.csv     the ring's value, its status, its rule
        and, before 2011, its upper end (whole counties or whole regional county municipalities: every share taken as 1).
  video-cars-in-greater-montreal-1899-2025/tables/values/vehicles_by_municipality_ring.csv   which municipalities are
        inside the 82 (for the check of 2011-2024 only).
  and, for the checks, this repository's own tables: history_two_islands_values_by_year.csv (stage 15),
  vehicles_by_municipality.csv (stage 6) and the SAAQ's published tables (stage 12).
Styles of a part by year (as the video's status line): « solid » a published count (the island's « count as printed »,
Laval's « published count » and « sum of published rows », the ring's « count »); « long » an estimate from published
counts of a larger area; « short » interpolated or scaled (a model). The total takes the status shown in the video: a
published count where every part is a count, or where the parts that are not counts are under 5 % of the total (in
1943-1946 the two islands are one printed row, a count together); an estimate where the ring's part is an estimate and
no interpolated part is 5 % or more; an interpolated value otherwise. The rule is recomputed here and checked against
the table.
Method page: video-cars-in-greater-montreal-1899-2025/README.md (sections 2 and 10: rules and limits).

Run:  ~/.venvs/omd/bin/python scripts/history_region.py      (the checks; prints what was compared and the counts by status)
"""
import pandas as pd

import paths

T = paths.TABLES
FOLDER = paths.REPO / "video-cars-in-greater-montreal-1899-2025"
REGION_VALUES = FOLDER / "region_values_by_year_1899-2025.csv"
RING_VALUES = FOLDER / "ring_values_by_year_1899-2025.csv"
RING_MUNICIPALITIES = FOLDER / "tables" / "values" / "vehicles_by_municipality_ring.csv"
PUBLISHED = paths.REPO / "saaq-released-tables-03.06.35334" / "derived" / "published_by_region_use_type_fuel.csv"
YEARS = range(1899, 2026)
THRESHOLD_PCT = 5.0
THREE_REGIONS = ["Lanaudière (14)", "Laurentides (15)", "Montérégie (16)"]
COUNT, EST, MOD = "count", "estimate from published counts of a larger area", "interpolated or scaled (a model)"
SHOWN = {"published count": "solid", EST: "long", "interpolated value": "short"}
ISLAND_COUNT, LAVAL_COUNT = {"count as printed"}, {"published count", "sum of published rows"}
COMBINED = range(1943, 1947)            # one printed row for the two islands (stage 15)


def region():
    """The 82 by year, 1899-2025: island, Laval, ring, total, the status of each part and the status shown."""
    d = pd.read_csv(REGION_VALUES, keep_default_na=False).set_index("year")
    assert list(d.index) == list(YEARS)                          # nothing after 2025
    return d


def ring():
    """The ring by year: its value, status, rule and, to 2010, its upper end (whole counties or MRCs)."""
    d = pd.read_csv(RING_VALUES, keep_default_na=False).set_index("year")
    d["upper_end"] = pd.to_numeric(d.upper_end, errors="coerce")
    assert list(d.index) == list(YEARS)
    return d


def kinds(d=None):
    """The style of each part and of the total, by year: « solid », « long » or « short »."""
    d = region() if d is None else d
    return pd.DataFrame({
        "island": d.island_status.map(lambda s: "solid" if s in ISLAND_COUNT else "short"),
        "laval": d.laval_status.map(lambda s: "solid" if s in LAVAL_COUNT else "short"),
        "ring": d.ring_status.map({COUNT: "solid", EST: "long", MOD: "short"}),
        "total": d.status_shown.map(SHOWN)}, index=d.index)


def shown_by_rule(d):
    """The status of the total recomputed by the video's rule (protocol of the region video; ring_values.py)."""
    out = {}
    for y in d.index:
        isl, lav, rg, tot = (int(d.at[y, c]) for c in ("island", "laval", "ring", "total"))
        if y in COMBINED:
            parts = [(isl + lav, "count")]
        else:
            parts = [(isl, "count" if d.at[y, "island_status"] in ISLAND_COUNT else "interp"),
                     (lav, "count" if d.at[y, "laval_status"] in LAVAL_COUNT else "interp")]
        parts.append((rg, {COUNT: "count", EST: "est", MOD: "interp"}[d.at[y, "ring_status"]]))
        noncount = sum(v for v, k in parts if k != "count")
        big_interp = [v for v, k in parts if k == "interp" and tot and 100.0 * v / tot >= THRESHOLD_PCT]
        if tot == 0 or 100.0 * noncount / tot < THRESHOLD_PCT:
            out[y] = "published count"
        elif d.at[y, "ring_status"] == EST and not big_interp:
            out[y] = EST
        else:
            out[y] = "interpolated value"
    return pd.Series(out)


def check(verbose=False):
    """The two tables against each other and against this repository's own tables. Stops on a difference."""
    d, r, out = region(), ring(), []
    assert (d.island + d.laval + d.ring == d.total).all()
    out.append("each year's total is the island's part + Laval's part + the ring's part (127 years, 1899-2025)")
    assert (r.ring_value == d.ring).all() and (r.ring_status == d.ring_status).all()
    out.append("the ring's value and status are the same in the two tables")
    tw = pd.read_csv(T / "history_two_islands_values_by_year.csv", keep_default_na=False).set_index("year")
    for c in ("island", "island_status", "laval", "laval_status"):
        assert (tw[c].astype(str) == d[c].astype(str)).all(), c
    out.append("the island's and Laval's parts, with their statuses, equal history_two_islands_values_by_year.csv (stage 15)")
    m = pd.read_csv(RING_MUNICIPALITIES, dtype={"muni_code": str})
    codes = set(m[(m.in_cmm == "yes") & ~m.region_code.isin([6, 13])].muni_code)
    assert len(codes) == 65
    v = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    s = v[v.muni_code.isin(codes)].groupby("year").n.sum()
    cy = list(r.index[r.ring_status == COUNT])
    assert cy == list(range(2011, 2025)) and list(s.index) == cy and (s == d.ring.loc[cy]).all()
    out.append(f"the ring, {cy[0]}-{cy[-1]}: equal to the sum of the 65 municipalities in vehicles_by_municipality.csv (14 years)")
    p = pd.read_csv(PUBLISHED)
    three = p[p.region.isin(THREE_REGIONS) & (p.vehicle == "(block total)")].groupby("year").total.sum()
    assert r.ring_status[2025] == EST and d.ring[2025] == round(d.ring[2024] * three[2025] / three[2024])
    out.append("the ring, 2025: its 2024 count x the growth of the three regions' published totals (file 03.06.35334), as the method page says")
    up = r.upper_end.dropna()
    assert list(up.index) == list(range(1899, 2011)) and (up >= r.ring_value.loc[up.index]).all()
    out.append("the upper end is given for 1899-2010 only, and is never below the ring's value")
    rule = shown_by_rule(d)
    assert (rule == d.status_shown).all(), list(d.index[rule != d.status_shown])
    out.append("the status of the total, recomputed by the video's rule (5 % threshold), equals the table in every year")
    k = kinds(d)
    assert not k.isna().any().any()
    if verbose:
        print("\n".join(out))
    return out


def runs(years):
    """Years as runs of consecutive years: [(1960, 1979), (1989, 1997)]."""
    out = []
    for y in sorted(int(y) for y in years):
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    return [tuple(x) for x in out]


def summary(d=None):
    """Counts of years by status and the years of each, for the texts (nothing typed there)."""
    d = region() if d is None else d
    k = kinds(d)
    counted = d.total[d.status_shown == "published count"]
    return dict(
        ring=d.ring_status.value_counts().to_dict(), shown=d.status_shown.value_counts().to_dict(),
        ring_years={s: list(d.index[d.ring_status == s]) for s in (COUNT, EST, MOD)},
        shown_years={s: list(d.index[d.status_shown == s]) for s in SHOWN},
        counted_peak=int(counted.idxmax()), first_count=int(counted.index.min()), last=int(d.index.max()),
        alone={c: [y for i, y in enumerate(k.index) if rank(k[c].iloc[i]) > max(rank(k[c].iloc[i - 1]) if i else -1,
                                                                             rank(k[c].iloc[i + 1]) if i + 1 < len(k) else -1)]
               for c in k.columns})


def rank(style):
    return {"solid": 2, "long": 1, "short": 0}[style]


if __name__ == "__main__":
    check(verbose=True)
    S = summary()
    print({k: v for k, v in S.items() if not k.endswith("_years")})
    print({s: runs(ys) for s, ys in S["ring_years"].items()})
    print({s: runs(ys) for s, ys in S["shown_years"].items()})
