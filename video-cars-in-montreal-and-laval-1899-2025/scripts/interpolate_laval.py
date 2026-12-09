"""Laval's value for every year 1899-2025 and the total « the island of Montréal and Laval »: the number shown each
year in the video « Cars in Montréal and Laval, 1899–2025 » (README, section 1).

An interpolated value is a model, not a count and never a forecast; nothing after 2025. Laval and the island are
separate columns; the counts are of several kinds and are not one series.

The island's value is the posted video's (the companion folder's island_values_by_year_1899-2025.csv). Laval's is
the count as printed in the years that have one of the kinds listed in USE below (tables/laval_counts_by_kind.csv),
and in the other years a model: from 1926, the island's own rule (a monotone piecewise cubic, PCHIP, on the
logarithm, each count placed at December 31 of its year) applied to Laval's own counts; before 1926, the island's
value multiplied by Laval's share of 1926.

Run:  python scripts/interpolate_laval.py
Writes laval_values_by_year_1899-2025.csv and two_islands_values_by_year_1899-2025.csv in this folder, and three
charts (PNG) in the folder of VLR_OUT."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths                                                  # noqa: E402

S = pd.read_csv(paths.LAVAL_COUNTS, keep_default_na=False)
ISL = pd.read_csv(paths.ISLAND_VALUES, keep_default_na=False).set_index("year")
assert list(ISL.index) == list(range(1899, 2026))
ISLAND_COUNT = "published count"                              # the island table's status of a year with a count

# the counts used: (kind in tables/laval_counts_by_kind.csv, years, kind as written in the output, status)
USE = [
    ("ile_jesus_sum_county_and_towns_yearbook_rows", range(1926, 1929),
     "sum of the county of Laval and the towns printed apart (yearbook's rows)", "sum of published rows"),
    ("ile_jesus_sum_county_and_towns_federal_rows", range(1929, 1941),
     "sum of the county of Laval and the towns printed apart (federal pages' rows)", "sum of published rows"),
    ("federal_ile_jesus_total", range(1941, 1943), "row « Ile-Jésus »", "published count"),
    ("federal_county_total", [*range(1947, 1954), 1955], "county row by issuing office", "published count"),
    ("federal_county_total", range(1957, 1960), "county row by owner's residence", "published count"),
    ("regie_all_vehicles", range(1980, 1989), "Régie, vehicles in circulation (regional total)", "published count"),
    ("all_vehicles", range(1998, 2026), "SAAQ, vehicles in circulation, region 13", "published count"),
]
knots = {}
for kind, years, label, status in USE:
    s = S[S.kind == kind].set_index("year")
    for y in years:
        assert y in s.index and y not in knots, (kind, y)
        knots[y] = (int(s.value[y]), label, status, s.source[y])
assert len(knots) == 65, len(knots)
assert knots[1928][0] == 1853, "1928: the sum with 273 for Laval-des-Rapides (the yearbook's figure; the federal page prints 271)"
ky = np.array(sorted(knots)); kv = np.array([knots[y][0] for y in ky], dtype=float)
pch = PchipInterpolator(ky + 1.0, np.log(kv))            # each count at December 31 of its year
SHARE_1926 = knots[1926][0] / ISL.value[1926]

rows = []
for y in range(1899, 2026):
    if y in knots:
        v, label, status, source = knots[y]
        rows.append((y, v, "count as printed", status, label, source))
    elif y < 1926:
        rows.append((y, int(round(ISL.value[y] * SHARE_1926)),
                     f"the island's value of the year x Laval's share of 1926 ({knots[1926][0]:,} / {int(ISL.value[1926]):,})",
                     "a model", "", ""))
    else:
        rule = "interpolation between the neighbouring counts (monotone piecewise cubic on the logarithm)"
        if 1943 <= y <= 1946:
            rule += ("; USED FOR THE DOTS ONLY: the total shown is the row « Iles-de-Montréal & Jésus », which is the "
                     "island's value of the posted video, and nothing is added for Laval")
        if 1992 <= y <= 1997:
            rule += "; a figure of another kind (the federal row) exists and is not used"
        rows.append((y, int(round(float(np.exp(pch(y + 1.0))))), rule, "a model", "", ""))
V = pd.DataFrame(rows, columns=["year", "value", "rule", "status", "kind", "source"])
assert (V.rule == "count as printed").sum() == 65
V.to_csv(paths.LAVAL_VALUES, index=False)

# ---- the two islands
THRESHOLD_PCT = 5.0
lv = V.set_index("year")
rows = []
for y in range(1899, 2026):
    i_count = ISL.status[y] == ISLAND_COUNT
    l_count = lv.rule[y] == "count as printed"
    isl, lav = int(ISL.value[y]), int(lv.value[y])
    note = ""
    if 1943 <= y <= 1946:
        total = isl                              # the combined row: nothing added for Laval
        island_part = isl - lav                  # for the dots only
        shown = "published count"
        i_status = "the total less Laval's part (a model): for the dots only"
        l_status = "a model: for the dots only"
        note = ("the total shown is the row « Iles-de-Montréal & Jésus » (one row for the two islands); "
                "the split between them is a model and is used for the dots only")
    else:
        total = isl + lav
        island_part = isl
        shown1 = ("published count" if i_count and l_count else
                  "interpolated value" if not i_count and not l_count else "published count and interpolated value")
        # where one part is a model and it is under 5 % of the total shown, the year is a published count (solid
        # on the strip) and the status line names the modelled part and its share
        shown = shown1
        if i_count != l_count:
            mpart = "Laval" if i_count else "the island"
            mshare = 100.0 * (lav if i_count else isl) / total
            if mshare < THRESHOLD_PCT:
                shown = "published count"
        i_status = "count as printed" if i_count else "a model"
        l_status = lv.status[y]
        if i_count != l_count:
            note = ("the island's part is a count, Laval's a model" if i_count else
                    "Laval's part is a count, the island's a model")
    if 1943 <= y <= 1946:
        shown1, mpart, mshare = shown, "", np.nan       # one printed row for the two islands: no modelled part shown
    elif i_count == l_count:
        mpart, mshare = ("" if i_count else "both"), (np.nan if i_count else 100.0)
    rows.append((y, island_part, i_status, lav, l_status, total, shown, mpart,
                 "" if np.isnan(mshare) else round(mshare, 2), shown1, note))
T = pd.DataFrame(rows, columns=["year", "island", "island_status", "laval", "laval_status", "total", "status_shown",
                                "modelled_part", "modelled_share_pct", "status_before_the_5_percent_rule", "note"])
assert (T.island + T.laval == T.total).all()
T.to_csv(paths.VALUES, index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
print(f"knots (65): " + "; ".join(f"{y} {int(v):,}" for y, v in zip(ky, kv)))
print(f"Laval's share of 1926: {knots[1926][0]:,} / {int(ISL.value[1926]):,} = {SHARE_1926:.6f}")
ask = sorted(set(list(range(1899, 2026, 10)) + list(range(1900, 2026, 10)) +
                 [1925, 1926, 1942, 1943, 1946, 1947, 1959, 1960, 1979, 1980, 1988, 1997, 1998, 2025]))
print(T[T.year.isin(ask)][["year", "island", "laval", "laval_status", "total", "status_shown"]].to_string(index=False))
print("all model years of Laval from 1926:", {int(r.year): int(r.value) for r in V[(V.status == "a model") & (V.year >= 1926)].itertuples()})
print("status shown, years:", T.status_shown.value_counts().to_dict(), "| before the 5 % rule:", T.status_before_the_5_percent_rule.value_counts().to_dict())
ch = T[T.status_shown != T.status_before_the_5_percent_rule]
print("years whose status the 5 % rule changes:", [(int(r.year), r.modelled_part, r.modelled_share_pct) for r in ch.itertuples()])
mx = T[(T.modelled_part.isin(["Laval", "the island"]))]
print("years with one modelled part:", [(int(r.year), r.modelled_part, r.modelled_share_pct, r.status_shown) for r in mx.itertuples()])
d = V.value.diff()
print("declines of Laval's value (year, value, change):", [(int(r.year), int(r.value), int(dd)) for r, dd in zip(V.itertuples(), d) if dd < 0])
print("declines of the total:", [(int(y), int(v), int(dd)) for y, v, dd in zip(T.year, T.total, T.total.diff()) if dd < 0])
big = V[(V.value.pct_change().abs() > 0.2) & (V.year > 1926)]
print("year-over-year changes of Laval above 20 %, from 1927:", [(int(r.year), int(r.value), f"{100*(r.value/lv.value[r.year-1]-1):+.1f} %") for r in big.itertuples()])
print("largest total:", int(T.total.max()), "in", int(T.year[T.total.idxmax()]), "| largest island value:", int(ISL.value.max()))
print("monotone check, model years between counts stay within their neighbours:",
      all(min(knots[a][0], knots[b][0]) <= lv.value[y] <= max(knots[a][0], knots[b][0])
          for a, b in zip(ky[:-1], ky[1:]) for y in range(a + 1, b)))

# ---- charts
OUT = paths.out_dir("charts")
tt = np.linspace(1927.0, 2026.0, 1500)
for name, logy in (("laval_series_chart.png", False), ("laval_series_chart_log.png", True)):
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=130)
    ax.plot(V.year + 1, V.value, color="#9a3412", lw=1.2, ls=(0, (3, 2)), label="interpolated or modelled value (a model, not a count)")
    c = V[V.rule == "count as printed"]
    ax.plot(c.year + 1, c.value, ls="", marker="o", ms=4, color="#1b3a6b", label="count as printed (several kinds; not one series)")
    if logy:
        ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlim(1897, 2028)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title("Laval (Île Jésus): the value used each year, 1899–2025 — counts and interpolation\n"
                 "An interpolated value is a model, not a count and never a forecast."
                 + (" Logarithmic scale." if logy else ""), fontsize=10.5, loc="left")
    fig.text(0.01, 0.005, "1899–1925: the island's value × Laval's share of 1926. 1943–1946: interpolated for the dots only "
             "(one printed row for the two islands). 1947–1953 and 1955: county rows by issuing office.", fontsize=7.8, color="#555")
    fig.savefig(OUT / name, bbox_inches="tight"); plt.close(fig)
fig, ax = plt.subplots(figsize=(11, 5.6), dpi=130)
solid = T.status_shown == "published count"
for i in range(len(T) - 1):
    both = solid.iloc[i] and solid.iloc[i + 1]
    ax.plot([T.year.iloc[i] + 1, T.year.iloc[i + 1] + 1], [T.total.iloc[i], T.total.iloc[i + 1]],
            color="#1b3a6b" if both else "#9a3412", lw=1.8 if both else 1.2, ls="-" if both else (0, (3, 2)))
ax.plot(T.year[solid] + 1, T.total[solid], ls="", marker=".", ms=4, color="#1b3a6b")
ax.plot(T.year + 1, T.island, color="#888", lw=0.9, label="the island of Montréal alone (its part)")
ax.plot(T.year + 1, T.laval, color="#c4871b", lw=0.9, label="Laval alone (its part)")
ax.plot([], [], color="#1b3a6b", lw=1.8, label="total, the island of Montréal and Laval: both parts are counts")
ax.plot([], [], color="#9a3412", lw=1.2, ls=(0, (3, 2)), label="total: one part or both interpolated (a model)")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.set_xlim(1897, 2028); ax.set_ylim(0, None)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=9, loc="upper left")
ax.set_title("The island of Montréal and Laval: the number shown each year, 1899–2025\n"
             "An interpolated value is a model, not a count and never a forecast.", fontsize=10.5, loc="left")
fig.savefig(OUT / "two_islands_total_chart.png", bbox_inches="tight"); plt.close(fig)
print("written:", paths.LAVAL_VALUES.name, paths.VALUES.name, "and three charts in", OUT)
