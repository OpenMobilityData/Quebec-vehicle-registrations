"""Vehicles registered on the island of Montréal (the SAAQ's administrative region 06), 1980-2025: all vehicles, and
automobiles and light trucks of every use, with the municipality of Montréal from 2011 for comparison.
Each segment is drawn as what it is: the Régie's report of 1990 (1980-1988, context only, dotted and hollow);
Statistics Canada's automobiles, trucks and buses (1992-1997, its own line); the SAAQ's report for 2003 (1998-1999,
hollow, joined by a chain); the SAAQ's table republished by the Ville de Montréal (2000-2010); the open data
(2011-2022); the SAAQ's tables released under the access Act to another requester (2023-2025, published). The
municipality's automobiles and light trucks of 2023-2024 are inferred (dashed). The island is never the municipality.
Reads derived/tables/history_island_series.csv and history_tests_island.txt (the figures of the tests), and
vehicles_by_municipality.csv for the size of the fleet registered in the town of Mont-Royal in 2021.
Sources, pages and tests: history/README.md.
Run:  ~/.venvs/omd/bin/python derived/figures/island-series/island_series.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import fig_lib  # noqa: E402
from fig_lib import *  # noqa: E402,F403
import history  # noqa: E402

d = history.island()
t = history.tests()
tot, au = d.island_all_vehicles, d.island_automobiles_light_trucks_every_use
mt, ma = d.municipality_all_vehicles.dropna(), d.municipality_automobiles_light_trucks_every_use.dropna()
fw, r3 = d.island_automobiles_trucks_buses_road_network, d.context_regie_promenade_commercial_transport_de_personnes
regie = d.index[d.source.str.startswith("Régie")]                    # 1980-1988
federal = d.index[d.source.str.startswith("Statistics Canada")]       # 1992-1997
chain = d.index[d.source.str.startswith("SAAQ, Bilan 2003")]          # 1998-1999
open_first = d.index[d.status == "anchor"].min()                      # 2011
pub_first = d.index[d.source.str.contains("03.06.35334")].min()       # 2023
gap = (regie.max() + 1, federal.min() - 1)                            # 1989-1991
fy = t["federal_year"]
mr = history.mont_royal()
fleet = 500 * round((mr[2021] - mr[2020]) / 500)                      # the town's count of 2021 less that of 2020, to the nearest 500
fleet2 = 500 * round((mr[2022] - mr[2020]) / 500)                     # and its count of 2022 less that of 2020

T = {
    "en": dict(
        title=f"Vehicles registered on the island of Montréal, {d.index.min()}–{d.index.max()}",
        sub=f"All vehicles, and automobiles and light trucks of every use; the municipality from {open_first} for comparison",
        isl_all="Island, all vehicles", isl_au="Island, automobiles\nand light trucks", mun_all="Municipality, all",
        mun_au="Municipality, automobiles\nand light trucks",
        open=f"open data from {open_first}", before="the SAAQ's published tables",
        regie=f"Régie's 1990 report, {regie.min()}–{regie.max()}\n(context only: other categories,\nno overlap year). Grey: its total.\n"
              "Green: promenade + commercial\n+ passenger transport.",
        gap=f"{gap[0]}–{gap[1]}:\nnothing found",
        fed=f"Automobiles, trucks and buses\n(Statistics Canada, {federal.min()}–{federal.max()};\nthe SAAQ's same categories, {fy})",
        note=["Vehicles authorized to circulate on December 31, by the owner's place of residence (a business: its head office or a branch). "
              f"Island = the SAAQ's region 06. Hollow markers: {chain.min()}–{chain.max()} from an earlier edition (within "
              f"{num(t['chain_total_within'], 'en', 2)} % of the later table in {t['chain_years'][0]}–{t['chain_years'][-1]}). Island, {pub_first}–{d.index.max()}: "
              "the SAAQ's tables released on July 20, 2026 (file 03.06.35334); the municipality's automobiles and light trucks of "
              f"{pub_first}–{mt.index.max()} are inferred (dashed). In 2021–2022 a commercial fleet registered in the town of Mont-Royal adds about "
              f"{num(fleet, 'en')} to {num(fleet2, 'en')} vehicles to the island.",
              f"Also: Régie de l'assurance automobile du Québec, 1990 ({regie.min()}–{regie.max()}); Statistics Canada, 53-219 "
              f"({federal.min()}–{federal.max()}: no motorcycles or off-road vehicles; its total is {t['federal_difference']} vehicles from the SAAQ's figure in {fy}); "
              f"SAAQ, Bilan 2003 ({chain.min()}–{chain.max()}); the SAAQ's table republished by the Ville de Montréal "
              f"({chain.max() + 1}–{open_first - 1}). Pages and tests: history/README.md."]),
    "fr": dict(
        title=f"Véhicules immatriculés sur l’île de Montréal, {d.index.min()}–{d.index.max()}",
        sub=f"Tous les véhicules, et automobiles et camions légers de tout usage ; la municipalité à partir de {open_first} pour comparaison",
        isl_all="Île, tous les véhicules", isl_au="Île, automobiles\net camions légers", mun_all="Municipalité, tous",
        mun_au="Municipalité, automobiles\net camions légers",
        open=f"données ouvertes dès {open_first}", before="tableaux publiés par la SAAQ",
        regie=f"Rapport de la Régie (1990), {regie.min()}–{regie.max()}\n(contexte seulement : autres catégories,\naucune année commune). Gris : son total.\n"
              "Vert : promenade + commercial\n+ transport de personnes.",
        gap=f"{gap[0]}–{gap[1]} :\nrien trouvé",
        fed=f"Automobiles, camions et autobus\n(Statistique Canada, {federal.min()}–{federal.max()} ;\nmêmes catégories de la SAAQ, {fy})",
        note=["Véhicules autorisés à circuler le 31 décembre, selon le lieu de résidence du propriétaire (une entreprise : son siège social ou une succursale). "
              f"Île = la région 06 de la SAAQ. Points creux : {chain.min()}–{chain.max()}, tirés d’une édition antérieure (à moins de "
              f"{num(t['chain_total_within'], 'fr', 2)} % du tableau plus récent en {t['chain_years'][0]}–{t['chain_years'][-1]}). Île, {pub_first}–{d.index.max()} : "
              "tableaux de la SAAQ communiqués le 20 juillet 2026 (dossier 03.06.35334) ; les automobiles et camions légers de la municipalité en "
              f"{pub_first}–{mt.index.max()} sont inférés (tirets). En 2021–2022, un parc commercial immatriculé dans la ville de Mont-Royal ajoute environ "
              f"{num(fleet, 'fr')} à {num(fleet2, 'fr')} véhicules à l’île.",
              f"Aussi : Régie de l’assurance automobile du Québec, 1990 ({regie.min()}–{regie.max()}) ; Statistique Canada, 53-219 "
              f"({federal.min()}–{federal.max()} : sans motocyclettes ni véhicules hors route ; son total est à {t['federal_difference']} véhicules du chiffre de la SAAQ en {fy}) ; "
              f"SAAQ, Bilan 2003 ({chain.min()}–{chain.max()}) ; tableau de la SAAQ repris par la Ville de Montréal "
              f"({chain.max() + 1}–{open_first - 1}). Pages et tests : history/README.md."]),
}

for lang, L in T.items():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    dots = dict(lw=1.6, ls=(0, (1, 1.5)), marker="o", ms=3.5, mfc=SURFACE)
    ax.plot(tot.loc[regie.min():regie.max()], color=MUTED, **dots)                 # the Régie's total: context
    ax.plot(r3.loc[regie.min():regie.max()], color=AQUA, **dots)                   # three of its categories: context
    ax.plot(fw.loc[federal.min():fy], color=AQUA, lw=1.8, marker="o", ms=4)        # automobiles, trucks and buses
    for s, col in ((tot, BLUE), (au, ORANGE)):
        ax.plot(s.loc[chain.min():chain.max() + 1], color=col, lw=1.6, ls="--")
        ax.plot(s.loc[chain.min():chain.max()], color=col, lw=0, marker="o", ms=4.5, mfc=SURFACE)
        ax.plot(s.loc[chain.max() + 1:], color=col, lw=2, marker="o", ms=4)
    ax.plot(mt, color=BLUE, lw=1.1, alpha=0.55)
    ax.plot(ma.loc[:pub_first - 1], color=ORANGE, lw=1.1, alpha=0.55)
    ax.plot(ma.loc[pub_first - 1:], color=ORANGE, lw=1.1, alpha=0.55, ls="--")       # inferred
    ax.axvline(open_first - 0.5, color=AXIS, lw=0.8)
    ax.text(open_first - 0.3, 415_000, L["open"], fontsize=8, color=MUTED)
    ax.text(open_first - 0.7, 415_000, L["before"], fontsize=8, color=MUTED, ha="right")
    ax.text(regie.min() + 0.3, 590_000, L["regie"], fontsize=8, color=MUTED, ha="left", va="top")
    ax.text(sum(gap) / 2, 835_000, L["gap"], fontsize=8, color=MUTED, ha="center", va="center")
    ax.text(federal.min() - 0.3, 703_000, L["fed"], fontsize=8, color=MUTED, ha="left", va="top")
    last = d.index.max()
    ax.text(last + 0.3, tot[last], L["isl_all"], fontsize=8.5, va="center")
    ax.text(last + 0.3, au[last], L["isl_au"], fontsize=8.5, va="center")
    ax.text(last + 0.3, mt.iloc[-1], L["mun_all"], fontsize=8, va="center", color=MUTED)
    ax.text(last + 0.3, ma.iloc[-1], L["mun_au"], fontsize=8, va="center", color=MUTED)
    ax.set_xlim(1979, 2033); ax.set_ylim(400_000, 1_050_000); ax.set_xticks(range(1980, 2025, 4)); thousands(ax, lang)
    history.finish(fig_lib, fig, HERE, "island_series", lang, L["title"], L["sub"], L["note"], SRC_PUBLISHED)
print(d.loc[[1980, 1988, 1992, 1998, 2000, 2010, 2011, 2021, 2022, 2025]].iloc[:, :7].to_string())
