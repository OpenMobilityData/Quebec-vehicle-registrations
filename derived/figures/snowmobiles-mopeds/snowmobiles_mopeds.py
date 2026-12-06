"""Snowmobiles and mopeds registered in Québec, 2011-2025, all published counts: the open data (types MN and CY) to
2022; for 2023-2025 the rows « Motoneige » and « Cyclomoteur » of the SAAQ's tables released under the access Act to
another requester (file 03.06.35334), every type of use. The counts inferred for 2023-2024 are kept only in
inference_vs_published.csv.
Reads type_by_year_quebec.csv, published_quebec_2023_2025.csv and inference_vs_published.csv.
Run:  ~/.venvs/omd/bin/python scripts/published_2023_2025.py   (once, before)
      ~/.venvs/omd/bin/python derived/figures/snowmobiles-mopeds/snowmobiles_mopeds.py"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from fig_lib import *  # noqa: E402,F403
import published_2023_2025 as published  # noqa: E402

q = pd.read_csv(paths.TABLES / "type_by_year_quebec.csv"); q = q[q.basis == "released"]
GROUP = {"MN": "snowmobiles", "CY": "mopeds"}
cmp_ = published.comparison(); cmp_ = cmp_[cmp_.scope == "Québec"].set_index(["quantity", "year"]).difference_pct
e = lambda g, lang: f"{pct(cmp_[(g, 2023)], lang, 1)} (2023) {'and' if lang == 'en' else 'et'} {pct(cmp_[(g, 2024)], lang, 1)} (2024)"
T = {
    "en": dict(title="Snowmobiles and mopeds registered in Québec, 2011–2025", sub="Published counts: the open data to 2022; the SAAQ's tables released under the access Act for 2023–2025",
               names={"MN": "Snowmobiles", "CY": "Mopeds"},
               note="2023–2025: rows « Motoneige » and « Cyclomoteur » of the SAAQ's tables (file 03.06.35334), every type of use. The counts inferred earlier from make, model and model year "
                    f"differed from these published counts by {e('snowmobiles', 'en')} for snowmobiles and {e('mopeds', 'en')} for mopeds. The dotted line marks the change of source. Each panel has its own scale, from zero."),
    "fr": dict(title="Motoneiges et cyclomoteurs immatriculés au Québec, 2011–2025", sub="Nombres publiés : données ouvertes jusqu’en 2022 ; tableaux de la SAAQ communiqués en vertu de la Loi sur l’accès pour 2023–2025",
               names={"MN": "Motoneiges", "CY": "Cyclomoteurs"},
               note="2023–2025 : lignes « Motoneige » et « Cyclomoteur » des tableaux de la SAAQ (dossier 03.06.35334), tous types d’utilisation. Les nombres inférés auparavant de la marque, du modèle et de l’année du modèle "
                    f"s’écartaient de ces nombres publiés de {e('snowmobiles', 'fr')} pour les motoneiges et de {e('mopeds', 'fr')} pour les cyclomoteurs. Le pointillé marque le changement de source. Chaque panneau a sa propre échelle, à partir de zéro."),
}
for lang, L in T.items():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for ax, vt, col in zip(axes, ("MN", "CY"), (BLUE, ORANGE)):
        s = pd.concat([q[q.vtype == vt].set_index("year").n, published.series("published_quebec_2023_2025.csv", group=GROUP[vt])["all"].astype(float)])
        assert list(s.index) == list(range(2011, 2026))
        released_inferred(ax, s, col, last_released=2025)      # every point is a published count
        ax.axvline(2022.5, color=AXIS, lw=0.8, ls=(0, (2, 2)))
        ax.set_ylim(0, s.max() * 1.18); ax.set_xticks(range(2011, 2026, 2)); thousands(ax, lang)
        ax.set_title(L["names"][vt], fontsize=10.5, color=INK, loc="left")
        for yr, dy in ((2011, 9), (2022, 9), (2025, -15)):
            ax.annotate(num(s[yr], lang), (yr, s[yr]), xytext=(0, dy), textcoords="offset points", ha="center", fontsize=8.5, color=INK)
        lo = s.loc[:2022].idxmin()
        if lo not in (2011, 2022):
            ax.annotate(f"{num(s[lo], lang)} ({lo})", (lo, s[lo]), xytext=(0, -15), textcoords="offset points", ha="center", fontsize=8.5, color=INK)
    finish(fig, HERE, "snowmobiles_mopeds", lang, L["title"], L["sub"], L["note"], bottom=0.23, src=SRC_PUBLISHED)
