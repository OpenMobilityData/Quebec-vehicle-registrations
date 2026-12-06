"""Vehicles registered per 1,000 residents, island of Montréal (the SAAQ's administrative region 06): two figures.
  per_1000_residents_all_ages        residents of all ages, 1986-2025, with the municipality of Montréal as points at the
                                     years for which its population estimate was read (2011, 2016, 2021-2024);
  per_1000_residents_aged_14_and_over  residents aged 14 and over, 1996-2025 (the denominator of the Institut de la
                                     statistique du Québec's own rate; by age from 1996 only).
Vehicles authorized to circulate on December 31 over the Institut's estimate of residents on July 1 of the same year.
These are counts of registered vehicles over a population estimate: not a measure of use. A rate moves with the
population estimate as well as with the vehicles. The island is never the municipality.
Reads derived/tables/history_island_per_1000.csv, history_island_per_1000_aged_14_and_over.csv and
history_municipality_per_1000.csv (and history_island_series.csv for the segments' years; vehicles_by_municipality.csv
for the size of the fleet registered in the town of Mont-Royal in 2021). Sources and pages: history/README.md.
Run:  ~/.venvs/omd/bin/python derived/figures/per-1000-residents/per_1000_residents.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import fig_lib  # noqa: E402
from fig_lib import *  # noqa: E402,F403
import history  # noqa: E402

isl = history.island()
t = history.tests()
chain = isl.index[isl.source.str.startswith("SAAQ, Bilan 2003")]          # 1998-1999
federal = isl.index[isl.source.str.startswith("Statistics Canada")]       # 1992-1997
pub_first = isl.index[isl.source.str.contains("03.06.35334")].min()       # 2023
open_first = isl.index[isl.status == "anchor"].min()                     # 2011
fy = t["federal_year"]
mun = history.municipality_per_1000()
mr = history.mont_royal()
fleet = 500 * round((mr[2021] - mr[2020]) / 500)                      # the town's count of 2021 less that of 2020, to the nearest 500
fleet2 = 500 * round((mr[2022] - mr[2020]) / 500)                     # and its count of 2022 less that of 2020


def years(idx):
    """2011, 2016, 2021-2024 from a list of years."""
    out, run = [], [idx[0]]
    for y in list(idx[1:]) + [None]:
        if y is not None and y == run[-1] + 1:
            run.append(y)
        else:
            out.append(str(run[0]) if len(run) == 1 else f"{run[0]}–{run[-1]}"); run = [y]
    return ", ".join(out)


def texts(kind, p, lang):
    last = p.index.max()
    rise = round(p.residents_july_1[2024] - p.residents_july_1[2022], -3)           # the estimates, 2022 to 2024
    inferred = f"{pub_first}–{mun.index.max()}"
    if lang == "en":
        who = "residents" if kind == "all" else "residents aged 14 and over"
        return dict(
            title=f"Vehicles registered per 1,000 {who}, island of Montréal, {p.index.min()}–{last}",
            sub="Counts of registered vehicles over the yearly population estimate; not a measure of use",
            all="All vehicles", au="Automobiles and light\ntrucks, every use", pers="Automobiles and light\ntrucks, personal use",
            regie="Régie's 1990 report\n(context only)",
            fed=f"Automobiles, trucks and buses\n(Statistics Canada, to {federal.max()};\nthe SAAQ's same categories, {fy})",
            mun=f"Diamonds: the municipality ({years(list(mun.index))};\nautomobiles of {inferred} inferred)",
            note=[("Vehicles authorized to circulate on December 31 per 1,000 residents of all ages on July 1 of the same year. "
                   if kind == "all" else
                   "Vehicles authorized to circulate on December 31 per 1,000 residents aged 14 and over on July 1 of the same year "
                   f"(the Institut's own denominator; by age from {p.index.min()} only). ")
                  + "Island = the SAAQ's region 06. Residents: 2022–2024 revised estimates, 2025 provisional.",
                  "A rate moves with the population estimate as well as with the vehicles: the fall after 2022 comes with a rise of "
                  f"{num(rise, 'en')} {who} in two years in the estimates; in 2021–2022 a commercial fleet registered in the town of Mont-Royal adds about "
                  f"{num(fleet, 'en')} to {num(fleet2, 'en')} vehicles to the island. Hollow markers: {chain.min()}–{chain.max()} from an earlier edition. "
                  f"{pub_first}–{last}: the SAAQ's tables released on July 20, 2026 (file 03.06.35334).",
                  "Population: Institut de la statistique du Québec, estimates of July 1. Vehicles: Régie de l'assurance automobile du Québec, 1990; "
                  f"Statistics Canada, 53-219; SAAQ, Bilan 2003; the SAAQ's table republished by the Ville de Montréal ({chain.max() + 1}–{open_first - 1}). "
                  "Pages and tests: history/README.md."])
    who = "résidents" if kind == "all" else "résidents de 14 ans et plus"
    return dict(
        title=f"Véhicules immatriculés par 1 000 {who}, île de Montréal, {p.index.min()}–{last}".replace("1 000", "1\u202f000"),
        sub="Nombres de véhicules immatriculés rapportés à l’estimation annuelle de la population ; non une mesure de l’usage",
        all="Tous les véhicules", au="Automobiles et camions\nlégers, tout usage", pers="Automobiles et camions\nlégers, promenade",
        regie="Régie, rapport de 1990\n(contexte seulement)",
        fed=f"Automobiles, camions et autobus\n(Statistique Canada, jusqu’en {federal.max()} ;\nmêmes catégories de la SAAQ, {fy})",
        mun=f"Losanges : la municipalité ({years(list(mun.index))} ;\nautomobiles de {inferred} inférées)",
        note=[("Véhicules autorisés à circuler le 31 décembre par 1\u202f000 résidents de tous âges au 1er juillet de la même année. "
               if kind == "all" else
               "Véhicules autorisés à circuler le 31 décembre par 1\u202f000 résidents de 14 ans et plus au 1er juillet de la même année "
               f"(le dénominateur de l’Institut lui-même ; par âge depuis {p.index.min()} seulement). ")
              + "Île = la région 06 de la SAAQ. Résidents : estimations révisées pour 2022–2024, provisoire pour 2025.",
              "Un taux varie avec l’estimation de la population autant qu’avec les véhicules : la baisse après 2022 s’accompagne d’une hausse de "
              f"{num(rise, 'fr')} {who} en deux ans dans les estimations ; en 2021–2022, un parc commercial immatriculé dans la ville de Mont-Royal ajoute environ "
              f"{num(fleet, 'fr')} à {num(fleet2, 'fr')} véhicules à l’île. Points creux : {chain.min()}–{chain.max()}, tirés d’une édition antérieure. "
              f"{pub_first}–{last} : tableaux de la SAAQ communiqués le 20 juillet 2026 (dossier 03.06.35334).",
              "Population : Institut de la statistique du Québec, estimations au 1er juillet. Véhicules : Régie de l’assurance automobile du Québec, 1990 ; "
              f"Statistique Canada, 53-219 ; SAAQ, Bilan 2003 ; tableau de la SAAQ repris par la Ville de Montréal ({chain.max() + 1}–{open_first - 1}). "
              "Pages et tests : history/README.md."])


def chart(kind, stem):
    p = history.per_1000(kind)
    a, u, pe = p.all_vehicles_per_1000, p.automobiles_light_trucks_every_use_per_1000, p.automobiles_light_trucks_personal_use_per_1000
    f = p.automobiles_trucks_buses_per_1000.dropna().loc[:fy]
    for lang in ("en", "fr"):
        L = texts(kind, p, lang)
        fig, ax = plt.subplots(figsize=(11, 6.2))
        series = [a, u, pe, f]
        if kind == "all":                                           # the Régie's years: context, dotted and hollow
            r3, rt = p.context_regie_three_categories_per_1000.dropna(), p.context_regie_total_per_1000.dropna()
            dots = dict(ls=(0, (1, 1.5)), marker="o", ms=3.5, mfc=SURFACE, lw=1.6)
            ax.plot(rt, color=MUTED, **dots); ax.plot(r3, color=AQUA, **dots)
            ax.text(r3.index[0] - 0.4, r3.min() - 6, L["regie"], fontsize=8, color=MUTED, va="top")
            series += [r3, rt]
        ax.plot(f, color=AQUA, lw=1.8, marker="o", ms=4)
        ax.text(f.index[0] - 0.3, f.min() - 6, L["fed"], fontsize=8, color=MUTED, va="top")
        for s, col in ((a, BLUE), (u, ORANGE)):
            ax.plot(s.loc[chain.min():chain.max() + 1], color=col, lw=1.6, ls="--")
            ax.plot(s.loc[chain.min():chain.max()], color=col, lw=0, marker="o", ms=4.5, mfc=SURFACE)
            ax.plot(s.loc[chain.max() + 1:], color=col, lw=2, marker="o", ms=4)
        ax.plot(pe.dropna(), color=VIOLET, lw=2, marker="o", ms=4)
        last = p.index.max()
        ax.text(last + 0.3, a[last], L["all"], fontsize=8.5, va="center")
        ax.text(last + 0.3, u[last], L["au"], fontsize=8.5, va="center")
        ax.text(last + 0.3, pe[last], L["pers"], fontsize=8.5, va="center")
        lo = min(s.min() for s in series)
        if kind == "all":                                           # the municipality, at the years its estimate was read
            ma, mu = mun.all_vehicles_per_1000, mun.automobiles_light_trucks_every_use_per_1000
            for s, col in ((ma, BLUE), (mu, ORANGE)):
                ax.plot(s, color=col, lw=1, ls=":", marker="D", ms=4.5, mfc=SURFACE, alpha=0.9)
            ax.text(2013.5, lo - 12, L["mun"], fontsize=8, color=MUTED, va="top", ha="center")
            series += [ma, mu]
        hi = max(s.max() for s in series)
        ax.set_xlim(p.index[0] - 1, 2032.5)
        ax.set_ylim(50 * (lo // 50) - 50, 50 * (hi // 50) + 70)
        ax.set_xticks(range(p.index[0], 2026, 4))
        history.finish(fig_lib, fig, HERE, stem, lang, L["title"], L["sub"], L["note"], SRC_PUBLISHED)
    print(stem, p.loc[[y for y in (1998, 2000, 2010, 2017, 2021, 2022, 2025) if y in p.index]].iloc[:, :4].to_string(), sep="\n")


chart("all", "per_1000_residents_all_ages")
chart("14", "per_1000_residents_aged_14_and_over")
print(mun.to_string())
