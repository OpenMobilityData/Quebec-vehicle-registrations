"""Figure, English: the vehicles of 2025 that remain (the model) and a scenario of vehicles added after 2025.

It reads only two public tables of this folder and computes nothing:
  ../../tables/age40/exits_by_year.csv            column `remaining` (the model: the vehicles of 2025 still registered)
  ../../tables/additions_scenario_2026_2066.csv   the scenario (central, low, high)
and writes ../../figures/additions_scenario_en.png (1600 x 900) and .svg.

The two traces are never added together: no sum is computed or drawn.
Run:  python -B additions_scenario_figure.py   (pandas and matplotlib; versions in ../../requirements.txt)
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

FOLDER = Path(__file__).resolve().parent.parent.parent
OUT = FOLDER / "figures"
GREY, PURPLE, INK, MUTED = "#3a3a3a", "#8a4fbf", "#222222", "#666666"

E = pd.read_csv(FOLDER / "tables" / "age40" / "exits_by_year.csv")
S = pd.read_csv(FOLDER / "tables" / "additions_scenario_2026_2066.csv")
assert list(E.year) == list(range(2025, 2067)) and list(S.year_end) == list(range(2026, 2067))
for col in ("added_each_year_central", "added_each_year_low", "added_each_year_high"):
    assert S[col].nunique() == 1, col
# at the end of 2025 no vehicle has been added after 2025: each trace of the scenario starts from 0 (not a table row)
x2 = [2025] + list(S.year_end)
c = [0.0] + list(S.added_and_still_registered_central)
lo = [0.0] + list(S.added_and_still_registered_low)
hi = [0.0] + list(S.added_and_still_registered_high)
nc, nl, nh = S.added_each_year_central[0], S.added_each_year_low[0], S.added_each_year_high[0]

plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "svg.fonttype": "none"})
fig = plt.figure(figsize=(16, 9), dpi=100)
ax = fig.add_axes([0.075, 0.245, 0.80, 0.60])
ax.fill_between(x2, lo, hi, color=PURPLE, alpha=0.20, linewidth=0)
ax.plot(x2, c, color=PURPLE, linewidth=2.6, solid_capstyle="round")
ax.plot(E.year, E.remaining, color=GREY, linewidth=2.6, solid_capstyle="round")

ax.set_xlim(2025, 2066)
ax.set_ylim(0, 3_100_000)
ax.set_xticks([2025, 2030, 2035, 2040, 2045, 2050, 2055, 2060, 2066])
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1e6:.1f} million" if v else "0"))
ax.set_yticks([0, 500_000, 1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000])
ax.tick_params(colors=MUTED, labelsize=13, length=0, pad=6)
ax.grid(axis="y", color="#e4e4e4", linewidth=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
fig.text(0.075, 0.878, "vehicles at each year end, the 82 municipalities of Greater Montréal together", fontsize=13,
         color=MUTED, ha="left", va="center")

# a few direct labels (in the text ink, never the series colour)
kw = dict(fontsize=12.5, color=INK, clip_on=False, va="center")
ax.annotate(f"{int(E.remaining[0]):,}", (2025, E.remaining[0]), xytext=(8, 12), textcoords="offset points", **kw)
ax.annotate(f"{c[-1]:,.0f}", (2066, c[-1]), xytext=(8, 0), textcoords="offset points", **kw)
ax.annotate(f"{hi[-1]:,.0f}", (2066, hi[-1]), xytext=(8, 0), textcoords="offset points", **{**kw, "color": MUTED})
ax.annotate(f"{lo[-1]:,.0f}", (2066, lo[-1]), xytext=(8, 0), textcoords="offset points", **{**kw, "color": MUTED})
ax.annotate("0", (2066, 0), xytext=(8, 6), textcoords="offset points", **kw)

handles = [Line2D([], [], color=GREY, linewidth=2.6), Line2D([], [], color=PURPLE, linewidth=2.6),
           Patch(facecolor=PURPLE, alpha=0.20, linewidth=0)]
labels = ["vehicles registered at the end of 2025 and still registered (the model)",
          "vehicles added after 2025 and still registered (a scenario)",
          "between the lowest and the highest year counted, 2012–2024"]
ax.legend(handles, labels, loc="center right", bbox_to_anchor=(0.985, 0.47), frameon=True, framealpha=0.92,
          edgecolor="none", fontsize=13, labelcolor=INK, handlelength=2.2, borderpad=0.6, labelspacing=0.7)

fig.text(0.075, 0.925, "After 2025: the vehicles of 2025 that remain, and a scenario of vehicles added", fontsize=22,
         fontweight="bold", color=INK, ha="left", va="center")
y = 0.165
for line in [
    "A model of how long the vehicles registered at the end of 2025 would stay registered if no vehicle were added: "
    "not a forecast of the fleet.",
    "A scenario, not a forecast: vehicles added each year at the average counted in 2012–2024, leaving at the model's "
    "rates.",
    f"Vehicles added each year in the scenario: {nc:,.0f} (the average counted in 2012–2024); "
    f"band: {nl:,.0f} (the lowest year, 2020) to {nh:,.0f} (the highest year, 2015).",
]:
    fig.text(0.075, y, line, fontsize=12.5, color=INK, ha="left", va="center")
    y -= 0.034
fig.text(0.075, y - 0.004, "Both traces follow vehicles under 40 years of age; the two traces are not added together.",
         fontsize=11.5, color=MUTED, ha="left", va="center")
fig.text(0.955, 0.035, "OpenMobilityData MTL", fontsize=13, color=MUTED, ha="right", va="center")
OUT.mkdir(exist_ok=True)
fig.savefig(OUT / "additions_scenario_en.png", dpi=100)
fig.savefig(OUT / "additions_scenario_en.svg", metadata={"Date": None})
print("written", "figures/additions_scenario_en.png", "figures/additions_scenario_en.svg")
