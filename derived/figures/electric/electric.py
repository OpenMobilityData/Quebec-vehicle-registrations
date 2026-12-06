"""Electric, plug-in hybrid and hybrid vehicles registered: Québec, 2011-2025, and the municipality of Montréal, 2011-2024.
Québec: published counts for 2017-2025 (the open data's fuel column for 2017-2022; the SAAQ's tables released under the
access Act to another requester, file 03.06.35334, for 2023-2025), inferred before 2017. Municipality of Montréal:
published for 2017-2022, inferred from make, model and model year before 2017 (from the files of 2017-2019) and for
2023-2024 (from those of 2020-2022): nothing is published for a municipality after 2022.
Reads fuel_by_municipality.csv, fuel_inferred_before_2017.csv, holdout_backward.csv, published_quebec_2023_2025.csv,
inference_vs_published.csv; writes derived/tables/electrified_by_year.csv (all vehicle types).
Run:  ~/.venvs/omd/bin/python scripts/published_2023_2025.py   (once, before)
      ~/.venvs/omd/bin/python derived/figures/electric/electric.py"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from fig_lib import *  # noqa: E402,F403
import published_2023_2025 as published  # noqa: E402

OPEN, TABLES, INFER = "SAAQ open data", "SAAQ tables, access release 03.06.35334", "inferred from make, model and model year"
f = pd.read_csv(paths.TABLES / "fuel_by_municipality.csv", dtype={"muni_code": str})
bw = pd.read_csv(paths.TABLES / "fuel_inferred_before_2017.csv")
pq = published.series("published_quebec_2023_2025.csv", group="all vehicles")          # all vehicle types, as f and bw
rows = []
for scope, d in (("Québec", f), ("Montréal", f[f.muni_code == "66023"])):
    for code in ("L", "W", "H"):
        s = d[d.fuel == code].groupby(["year", "basis"]).n.sum().reset_index()
        if scope == "Québec":                                # the province's 2023-2024 are published: the inferred counts are left to inference_vs_published.csv
            s = s[s.basis == "released"]
            rows += [{"scope": scope, "year": y, "fuel": code, "vehicles": int(pq[code][y]), "basis": "published", "source": TABLES} for y in pq.index]
        rows += [{"scope": scope, "year": r.year, "fuel": code, "vehicles": round(r.n), "basis": "published" if r.basis == "released" else "inferred",
                  "source": OPEN if r.basis == "released" else INFER} for r in s.itertuples()]
        b = bw[(bw.scope == scope) & (bw.fuel == code)]
        rows += [{"scope": scope, "year": r.year, "fuel": code, "vehicles": round(r.n), "basis": "inferred", "source": INFER} for r in b.itertuples()]
t = pd.DataFrame(rows).sort_values(["scope", "fuel", "year"]); t.to_csv(paths.TABLES / "electrified_by_year.csv", index=False)
assert not ((t.scope == "Québec") & (t.year >= 2017) & (t.basis != "published")).any()
hb = pd.read_csv(paths.TABLES / "holdout_backward.csv"); hb = hb[hb.scope == "Québec"]
cmp_ = published.comparison(); cmp_ = cmp_[(cmp_.scope == "Québec") & (cmp_.footing == "all vehicles")].set_index(["quantity", "year"]).difference_pct


def rng(d, v, lang):
    e = d[d.fuel == v].pct_error
    return f"{pct(e.min(), lang, 0)} {'to' if lang == 'en' else 'à'} {pct(e.max(), lang, 0)}"


def two(q, lang):
    return f"{pct(cmp_[(q, 2023)], lang, 0)} (2023) {'and' if lang == 'en' else 'et'} {pct(cmp_[(q, 2024)], lang, 0)} (2024)"


NAMES = {"en": {"L": "Electric", "W": "Plug-in hybrid", "H": "Hybrid"}, "fr": {"L": "Électrique", "W": "Hybride branchable", "H": "Hybride"}}
COL = {"L": BLUE, "W": ORANGE, "H": AQUA}
LAST_PUBLISHED = {"Québec": 2025, "Montréal": 2022}
T = {
    "en": dict(title="Electric and hybrid vehicles registered: Québec, 2011–2025, and Montréal, 2011–2024",
               sub="Solid: published counts (Québec 2017–2025; Montréal 2017–2022). Dashed with hollow points: inferred from make, model and model year.",
               scopes={"Québec": "Québec (published to 2025)", "Montréal": "Municipality of Montréal (2023–2024 inferred)"},
               note="All vehicle types. The fuel column of the open data begins in 2017. Québec, 2023–2025: counts published by the SAAQ in tables released under the access Act (file 03.06.35334). "
                    "Nothing is published for a municipality after 2022: Montréal's 2023–2024 points are inferred. Set against the published counts for Québec, the same inference differed by "
                    f"{two('electric', 'en')} for electric, {two('plug-in hybrid', 'en')} for plug-in hybrid and {two('hybrid', 'en')} for hybrid. "
                    f"Backward (before 2017), tested up to three years back, it differs by {rng(hb, 'L', 'en')}, {rng(hb, 'W', 'en')} and {rng(hb, 'H', 'en')}; "
                    "2011–2016 lie up to six years before the files used, beyond what the test covers. Each panel has its own scale, from zero."),
    "fr": dict(title="Véhicules électriques et hybrides immatriculés : Québec, 2011–2025, et Montréal, 2011–2024",
               sub="Trait plein : nombres publiés (Québec 2017–2025 ; Montréal 2017–2022). Tirets et points creux : inférés de la marque, du modèle et de l’année du modèle.",
               scopes={"Québec": "Québec (publié jusqu’en 2025)", "Montréal": "Municipalité de Montréal (2023–2024 inférés)"},
               note="Tous types de véhicules. La colonne du carburant des données ouvertes commence en 2017. Québec, 2023–2025 : nombres publiés par la SAAQ, tableaux communiqués en vertu de la Loi sur l’accès (dossier 03.06.35334). "
                    "Rien n’est publié pour une municipalité après 2022 : les points de 2023–2024 pour Montréal sont inférés. Comparée aux nombres publiés pour le Québec, la même inférence donnait "
                    f"{two('electric', 'fr')} pour l’électrique, {two('plug-in hybrid', 'fr')} pour l’hybride branchable et {two('hybrid', 'fr')} pour l’hybride. "
                    f"Vers l’arrière (avant 2017), jusqu’à trois ans en arrière, elle s’écarte de {rng(hb, 'L', 'fr')}, {rng(hb, 'W', 'fr')} et {rng(hb, 'H', 'fr')} ; "
                    "les années 2011–2016 précèdent de jusqu’à six ans les fichiers utilisés, au-delà de ce que l’essai couvre. Chaque panneau a sa propre échelle, à partir de zéro."),
}
for lang, L in T.items():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    for ax, scope in zip(axes, ("Québec", "Montréal")):
        d = t[t.scope == scope]; last_pub = LAST_PUBLISHED[scope]
        ax.axvspan(2016.5, last_pub + 0.5, color="#f3f5f6", lw=0, zorder=0)
        for code in ("L", "W", "H"):
            s = d[d.fuel == code].set_index("year").vehicles; last = s.index.max()
            ax.plot(s.loc[2017:last_pub].index, s.loc[2017:last_pub].values, color=COL[code], lw=2, marker="o", ms=4.5)
            for seg in (s.loc[:2017], s.loc[last_pub:]):
                if len(seg) > 1:
                    ax.plot(seg.index, seg.values, color=COL[code], lw=1.6, ls=(0, (3, 2)))
            hol = pd.concat([s.loc[:2016], s.loc[last_pub + 1:]])
            ax.plot(hol.index, hol.values, ls="none", marker="o", ms=5.5, mfc=SURFACE, mec=COL[code], mew=1.6)
            ax.annotate(f"{NAMES[lang][code]}\n{num(s[last], lang)} ({last})", (last, s[last]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
        e = d[d.fuel == "L"].set_index("year").vehicles
        ax.text(2011, d.vehicles.max() * 1.1, f"{NAMES[lang]['L']}: {num(e[2011], lang)} (2011), {num(e[2017], lang)} (2017), {num(e[2022], lang)} (2022)", fontsize=8.5, color=INK, va="top")
        ax.set_ylim(0, d.vehicles.max() * 1.12); ax.set_xlim(2010.5, 2029.6); ax.set_xticks(range(2011, 2026, 2)); thousands(ax, lang)
        ax.set_title(L["scopes"][scope], fontsize=10.5, color=INK, loc="left")
    finish(fig, HERE, "electric", lang, L["title"], L["sub"], L["note"], bottom=0.235, src=SRC_PUBLISHED)
print(t[t.scope == "Québec"].pivot(index="year", columns="fuel", values="vehicles").to_string())
print(t[t.scope == "Montréal"].pivot(index="year", columns="fuel", values="vehicles").loc[[2011, 2016, 2017, 2022, 2023, 2024]].to_string())
