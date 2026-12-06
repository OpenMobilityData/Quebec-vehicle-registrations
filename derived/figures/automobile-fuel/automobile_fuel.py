"""Automobiles and light trucks by fuel: gasoline and diesel beside hybrid, plug-in hybrid and electric.
Left: counts from zero. Right: change in the number of vehicles since 2017, the first published year with fuel.
One figure for Québec, 2011-2025: published for 2017-2025 (open data, type AU, for 2017-2022; for 2023-2025 the rows
« Automobile ou camion léger » of the SAAQ's tables released under the access Act to another requester, file
03.06.35334), fuel inferred before 2017. One for the municipality of Montréal, 2011-2024: published for 2017-2022,
inferred before 2017 and for 2023-2024 (nothing is published for a municipality after 2022).
Reads automobile_fuel_by_year.csv (infer.py), published_quebec_2023_2025.csv and inference_vs_published.csv.
Run:  ~/.venvs/omd/bin/python scripts/published_2023_2025.py   (once, before)
      ~/.venvs/omd/bin/python derived/figures/automobile-fuel/automobile_fuel.py"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from fig_lib import *  # noqa: E402,F403
import published_2023_2025 as published  # noqa: E402

t = pd.read_csv(paths.TABLES / "automobile_fuel_by_year.csv")
pq = published.series("published_quebec_2023_2025.csv", group="automobiles and light trucks")
cmp_ = published.comparison()
cmp_ = cmp_[(cmp_.scope == "Québec") & (cmp_.footing == "automobiles and light trucks")].set_index(["quantity", "year"]).difference_pct
ORDER = ["E", "D", "H", "W", "L"]
COL = {"E": VIOLET, "D": YELLOW, "H": AQUA, "W": ORANGE, "L": BLUE}
NAMES = {"en": {"E": "Gasoline", "D": "Diesel", "H": "Hybrid", "W": "Plug-in hybrid", "L": "Electric"},
         "fr": {"E": "Essence", "D": "Diesel", "H": "Hybride", "W": "Hybride branchable", "L": "Électrique"}}
SC = {"Québec": ("quebec", {"en": "Québec", "fr": "Québec"}, 2025), "Montréal": ("montreal", {"en": "municipality of Montréal", "fr": "municipalité de Montréal"}, 2022)}
e = lambda q, y, lang: pct(cmp_[(q, y)], lang, 1)
T = {
    "en": dict(title="Automobiles and light trucks by fuel, {s}, 2011–{y}", l="Vehicles registered", r="Change in the number of vehicles since 2017",
               sub={"Québec": "Solid: published counts, 2017–2025. Dashed with hollow points: fuel inferred from make, model and model year (before 2017).",
                    "Montréal": "Solid: published counts, 2017–2022. Dashed with hollow points: inferred from make, model and model year."},
               note={"Québec": "Automobiles and light trucks, businesses included. 2017–2022: open data (type AU). 2023–2025: counts published by the SAAQ in tables released under the access Act (file 03.06.35334), "
                               "rows « Automobile ou camion léger » of the four types of use. Before 2017 the type is published and the fuel inferred; on published years the backward inference is within 6 %. "
                               "Other fuels (propane, natural gas, not stated) are left out.",
                     "Montréal": "Type AU only (automobiles and light trucks), businesses included. Before 2017 the type is published and the fuel inferred; for 2023–2024 both are inferred: nothing is published for a municipality after 2022. "
                                 f"Set against the SAAQ's published counts for Québec, the same inference differed by {e('gasoline', 2023, 'en')} (2023) and {e('gasoline', 2024, 'en')} (2024) for gasoline and by "
                                 f"{e('electric', 2023, 'en')} and {e('electric', 2024, 'en')} for electric: it overstated gasoline and understated electric. Other fuels (propane, natural gas, not stated) are left out."}),
    "fr": dict(title="Automobiles et camions légers selon le carburant, {s}, 2011–{y}", l="Véhicules immatriculés", r="Variation du nombre de véhicules depuis 2017",
               sub={"Québec": "Trait plein : nombres publiés, 2017–2025. Tirets et points creux : carburant inféré de la marque, du modèle et de l’année du modèle (avant 2017).",
                    "Montréal": "Trait plein : nombres publiés, 2017–2022. Tirets et points creux : inférés de la marque, du modèle et de l’année du modèle."},
               note={"Québec": "Automobiles et camions légers, entreprises comprises. 2017–2022 : données ouvertes (type AU). 2023–2025 : nombres publiés par la SAAQ dans des tableaux communiqués en vertu de la Loi sur l’accès (dossier 03.06.35334), "
                               "lignes « Automobile ou camion léger » des quatre types d’utilisation. Avant 2017, le type est publié et le carburant inféré ; sur les années publiées, l’inférence vers l’arrière est à 6 % près. "
                               "Les autres carburants (propane, gaz naturel, non précisé) sont exclus.",
                     "Montréal": "Type AU seulement (automobiles et camions légers), entreprises comprises. Avant 2017, le type est publié et le carburant inféré ; pour 2023–2024, les deux sont inférés : rien n’est publié pour une municipalité après 2022. "
                                 f"Comparée aux nombres publiés par la SAAQ pour le Québec, la même inférence s’écartait de {e('gasoline', 2023, 'fr')} (2023) et {e('gasoline', 2024, 'fr')} (2024) pour l’essence et de "
                                 f"{e('electric', 2023, 'fr')} et {e('electric', 2024, 'fr')} pour l’électrique : elle surestimait l’essence et sous-estimait l’électrique. Les autres carburants (propane, gaz naturel, non précisé) sont exclus."}),
}


def draw(ax, s, c, last_pub):
    ax.plot(s.loc[2017:last_pub].index, s.loc[2017:last_pub].values, color=c, lw=2, marker="o", ms=4)
    for seg in (s.loc[:2017], s.loc[last_pub:]):
        if len(seg) > 1:
            ax.plot(seg.index, seg.values, color=c, lw=1.6, ls=(0, (3, 2)))
    hol = pd.concat([s.loc[:2016], s.loc[last_pub + 1:]])
    ax.plot(hol.index, hol.values, ls="none", marker="o", ms=5, mfc=SURFACE, mec=c, mew=1.5)


def spread(vals, gap):
    """Label positions kept at least `gap` apart, in the order of the values."""
    o = sorted(vals, key=vals.get); y = {}
    for i, k in enumerate(o):
        y[k] = vals[k] if i == 0 else max(vals[k], y[o[i - 1]] + gap)
    return y


for scope, (slug, sname, last_pub) in SC.items():
    w = t[t.scope == scope].pivot(index="year", columns="fuel", values="vehicles")[ORDER]
    if scope == "Québec":                                    # the province's 2023-2025 are published; the inferred counts stay in inference_vs_published.csv
        w = pd.concat([w.loc[:2022], pq[ORDER].astype(float)])
    last = int(w.index.max())
    d = (w - w.loc[2017]).loc[2017:]
    for lang, L in T.items():
        fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 5.4))
        ax.axvspan(2016.5, last_pub + 0.5, color="#f3f5f6", lw=0, zorder=0); bx.axvspan(2016.5, last_pub + 0.5, color="#f3f5f6", lw=0, zorder=0)
        ya = spread({f: w[f][last] for f in ORDER}, w.values.max() * 0.055); yb = spread({f: d[f][last] for f in ORDER}, (d.values.max() - d.values.min()) * 0.065)
        for f in ORDER:
            draw(ax, w[f], COL[f], last_pub); draw(bx, d[f], COL[f], last_pub)
            ax.annotate(f"{NAMES[lang][f]}  {num(w[f][last], lang)}", (last, w[f][last]), xytext=(last + 0.5, ya[f]), textcoords="data", va="center", fontsize=8.5, color=INK,
                        arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.6))
            v = d[f][last]
            bx.annotate(f"{NAMES[lang][f]}  {'+' if v >= 0 else '−'}{num(abs(v), lang)}", (last, v), xytext=(last + 0.5, yb[f]), textcoords="data", va="center", fontsize=8.5, color=INK,
                        arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.6))
        bx.axhline(0, color=INK, lw=0.9)
        ax.set_ylim(0, w.values.max() * 1.1); ax.set_title(L["l"], fontsize=10, color=MUTED, loc="left")
        bx.set_title(L["r"], fontsize=10, color=MUTED, loc="left")
        ax.set_xlim(2010.5, last + 6.5); ax.set_xticks(range(2011, last + 1, 2)); thousands(ax, lang)
        bx.set_xlim(2016.7, last + 4.2); bx.set_xticks(range(2017, last + 1))
        bx.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v_, _: ("+" if v_ > 0 else ("−" if v_ < 0 else "")) + num(abs(v_), lang)))
        finish(fig, HERE, f"automobile_fuel_{slug}", lang, L["title"].format(s=sname[lang], y=last), L["sub"][scope], L["note"][scope],
               bottom=0.2 if scope == "Québec" else 0.18, src=SRC_PUBLISHED if scope == "Québec" else None)
    print(scope, d.loc[[2021, 2022, last]].astype(int).to_string())
