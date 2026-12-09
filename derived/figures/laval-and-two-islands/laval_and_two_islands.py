"""Laval, and the island of Montréal and Laval, 1899-2025: the values shown in the two videos. Two figures.
  laval_values        the figures found for Laval and for the units printed before it (markers, by kind of count) and
                      the value used each year (thin line: solid between counts, dashed where it is a model);
  two_islands_values  the island of Montréal's part, Laval's part and their total, « the island of Montréal and
                      Laval »: solid where the year is a published count, dashed otherwise. For the total a year is a
                      published count where both parts are counts, or where one part is a model and is under 5 % of
                      the total.
UNLIKE the long record (derived/figures/long-record/), these two figures FILL the years with no count: an
interpolated value is a model, not a count and never a forecast, and nothing is drawn after 2025. The markers of the
first figure are of several kinds, for the units the sources print, and are not one series. In 1943-1946 the federal
reports print one row for the two islands: the total is that row, and its split between the two parts is a model.
Reads derived/tables/history_laval_series.csv, history_laval_values_by_year.csv and
history_two_islands_values_by_year.csv (written by scripts/history_laval.py). Sources, pages and tests: history/README.md.
Run:  ~/.venvs/omd/bin/python derived/figures/laval-and-two-islands/laval_and_two_islands.py"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import fig_lib  # noqa: E402
from fig_lib import *  # noqa: E402,F403
import history  # noqa: E402
import history_laval as hl  # noqa: E402

hl.check()
S, V, W = hl.series(), hl.values(), hl.two_islands()
K = lambda k: hl.kind(S, k)
sum_y, sum_f, jesus = K("sum_county_of_laval_and_towns_yearbook_rows"), K("sum_county_of_laval_and_towns_federal_rows"), K("federal_ile_jesus_row")
county = S[S.kind == "federal_county_row"].set_index("year")
office, resid = county[county.note.str.startswith("by issuing office")].value, county[county.note.str.startswith("by residence")].value
regie, saaq, four = K("regie_all_vehicles"), K("saaq_all_vehicles"), K("statcan_road_vehicles_four_wheels")
early = pd.concat([sum_y, sum_f, jesus]).sort_index()                       # circles: sums and the row « Ile-Jésus »
count = V.rule == hl.COUNT
used = pd.concat([early, office, resid, regie, saaq]).sort_index()
assert list(used.index) == list(V.index[count]) and (used == V.value[count]).all()      # the markers are the counts used, and no other
trailers = sorted(int(y) for y in S[S.kind.isin(["sum_county_of_laval_and_towns_federal_rows", "federal_ile_jesus_row"]) & S.what_is_counted.str.contains("railers")].year)
first = int(early.index.min())                                              # 1926
combined = [y for y in W.index if "one row for the two islands" in W.note[y]]            # 1943-1946
interp = [y for y in V.index if not count[y] and y > first]                 # interpolated between counts
SM = hl.summary()
shown = W.status_shown
solid_total = shown == "published count"
named = W[solid_total & W.modelled_part.isin(["Laval", "the island"])]
mixed = W[shown == "published count and interpolated value"]
both = W[shown == "interpolated value"]
LAST = int(W.index.max())
_lr = history.long_record()
isl_office = _lr[(_lr.series == "island") & _lr.what_is_counted.str.startswith("licences issued by issuing office")].year   # the island's rows by issuing office
assert LAST == 2025 and V.index.max() == LAST                               # nothing after 2025
PEAK = int(W.total.idxmax())


def runs(years, lang):
    ys, out = sorted(int(y) for y in years), []
    for y in ys:
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    t = [f"{a}–{b}" if b > a else str(a) for a, b in out]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + (" and " if lang == "en" else " et ") + t[-1]


def line(ax, s, solid, color, lw, lw_dash=None):
    """A yearly series, solid between two years that are both solid, dashed otherwise."""
    lw_dash = lw_dash or max(1.0, lw - 0.5)
    yrs = list(s.index)
    for a, b in zip(yrs[:-1], yrs[1:]):
        ok = bool(solid[a] and solid[b])
        ax.plot([a, b], [s[a], s[b]], color=color, lw=lw if ok else lw_dash, ls="-" if ok else (0, (3, 2)), solid_capstyle="round")
    alone = [y for i, y in enumerate(yrs) if solid[y] and not (i > 0 and solid[yrs[i - 1]]) and not (i + 1 < len(yrs) and solid[yrs[i + 1]])]
    ax.plot(alone, [s[y] for y in alone], ls="none", marker="o", ms=lw + 1.2, color=color)      # a count between two modelled years


MODEL = {"en": "An interpolated value is a model, not a count and never a forecast.",
         "fr": "Une valeur interpolée est un modèle, non un dénombrement, et jamais une prévision."}
SRC_HIST = {
    "en": "Sources for Laval: Québec, Annuaire statistique (volumes of 1927 to 1929); Dominion Bureau of Statistics, catalogues 53-201 and 53-203; Régie de l'assurance "
          "automobile du Québec, 1990; Statistics Canada, catalogue 53-219; SAAQ, Bilan 2003, 2007 and 2011, open data « Véhicules en circulation », 2011–2022, "
          "and tables released under the access Act to another requester, file 03.06.35334 (July 20, 2026), 2023–2025. Pages, how each was read and the tests: history/README.md.",
    "fr": "Sources pour Laval : Québec, Annuaire statistique (volumes de 1927 à 1929) ; Bureau fédéral de la statistique, catalogues 53-201 et 53-203 ; Régie de l’assurance "
          "automobile du Québec, 1990 ; Statistique Canada, catalogue 53-219 ; SAAQ, Bilan 2003, 2007 et 2011, données ouvertes « Véhicules en circulation », 2011–2022, "
          "et tableaux communiqués à une autre personne en vertu de la Loi sur l’accès, dossier 03.06.35334 (20 juillet 2026), 2023–2025. Pages, mode de lecture et tests : history/README.md.",
}

ISLAND_SRC = {
    "en": "The island of Montréal's values: the counts of the long record (history_long_record.csv) and, in the years without one, the interpolated values shown in the "
          "video of the island (video-cars-in-montreal-1899-2025/).",
    "fr": "Valeurs de l’île de Montréal : les dénombrements du relevé de longue période (history_long_record.csv) et, les années qui n’en ont pas, les valeurs interpolées "
          "montrées dans la vidéo de l’île (video-cars-in-montreal-1899-2025/).",
}

T = {
    "en": dict(
        title=f"Motor vehicles registered in Laval, {V.index.min()}–{LAST}: the figures found and the value used each year",
        sub="Figures as printed, of several kinds, and the value shown in the video of the island of Montréal and Laval; gaps filled by a model",
        leg_early=f"county of Laval + towns printed apart ({first}–{sum_f.index.max()}, sums); row « Ile-Jésus » ({runs(jesus.index, 'en')})",
        leg_office=f"county of Laval, licences by issuing office ({runs(office.index, 'en')})",
        leg_resid=f"county of Laval, by owner's residence ({runs(resid.index, 'en')})",
        leg_regie=f"Régie, region of Laval, vehicles in circulation ({runs(regie.index, 'en')})",
        leg_saaq=f"SAAQ, region of Laval (13), vehicles in circulation ({runs(saaq.index, 'en')})",
        leg_four=f"Statistics Canada, automobiles, trucks and buses ({runs(four.index, 'en')}): another measure, not used",
        leg_solid="value used: a figure as printed", leg_dash="value used: a model (no count found in the sources read)",
        inset=f"{V.index.min()}–{resid.index.max()}, enlarged",
        note=[f"Markers: figures as printed, of several kinds, for the units the sources print; they are not one series. {first}–{sum_f.index.max()}: sums made for this record "
              f"of the row of the county of Laval (without its cities and towns) and of the rows of the towns printed apart; that the county was Île Jésus and that those "
              f"towns were on it rests on no document read. Trailers are included in the figures of {runs(trailers, 'en')}. {runs(office.index, 'en')}: licences counted by "
              f"issuing office, not by the owner's residence. From {saaq.index.min()}: the SAAQ's administrative region 13, which is the municipality of Laval in the files from 2011.",
              f"Thin line: the value used each year. Dashed ({SM['laval_models']} of {len(V)} years): no count for Laval was found in the sources read and the value is a model. "
              f"{V.index.min()}–{first - 1}: the island of Montréal's value of the year multiplied by Laval's share of {first}. {runs(interp, 'en')}: an interpolation between the "
              f"neighbouring counts (a shape-preserving cubic on the logarithm). In {runs(combined, 'en')} the federal reports print one row for the two islands; "
              "Laval's value there only splits that row. Nothing is drawn after 2025."]),
    "fr": dict(
        title=f"Véhicules à moteur immatriculés à Laval, {V.index.min()}–{LAST} : les chiffres trouvés et la valeur retenue chaque année",
        sub="Chiffres tels qu’imprimés, de plusieurs sortes, et valeur montrée dans la vidéo de l’île de Montréal et de Laval ; intervalles comblés par un modèle",
        leg_early=f"comté de Laval + villes imprimées à part ({first}–{sum_f.index.max()}, sommes) ; ligne « Ile-Jésus » ({runs(jesus.index, 'fr')})",
        leg_office=f"comté de Laval, permis par bureau de délivrance ({runs(office.index, 'fr')})",
        leg_resid=f"comté de Laval, selon la résidence du propriétaire ({runs(resid.index, 'fr')})",
        leg_regie=f"Régie, région de Laval, véhicules en circulation ({runs(regie.index, 'fr')})",
        leg_saaq=f"SAAQ, région de Laval (13), véhicules en circulation ({runs(saaq.index, 'fr')})",
        leg_four=f"Statistique Canada, automobiles, camions et autobus ({runs(four.index, 'fr')}) : autre mesure, non utilisée",
        leg_solid="valeur retenue : un chiffre tel qu’imprimé", leg_dash="valeur retenue : un modèle (aucun dénombrement trouvé dans les sources lues)",
        inset=f"{V.index.min()}–{resid.index.max()}, agrandi",
        note=[f"Points : chiffres tels qu’imprimés, de plusieurs sortes, pour les unités que les sources impriment ; ils ne forment pas une série. {first}–{sum_f.index.max()} : sommes, "
              f"faites pour ce relevé, de la ligne du comté de Laval (sans ses cités et villes) et des lignes des villes imprimées à part ; que le comté ait été l’île Jésus et que ces "
              f"villes s’y soient trouvées ne repose sur aucun document lu. Les remorques sont comprises dans les chiffres de {runs(trailers, 'fr')}. {runs(office.index, 'fr')} : permis "
              f"comptés par bureau de délivrance, non selon la résidence du propriétaire. À partir de {saaq.index.min()} : la région administrative 13 de la SAAQ, qui est la municipalité "
              "de Laval dans les fichiers depuis 2011.",
              f"Trait fin : la valeur retenue chaque année. Tirets ({SM['laval_models']} années sur {len(V)}) : aucun dénombrement pour Laval n’a été trouvé dans les sources lues et la valeur "
              f"est un modèle. {V.index.min()}–{first - 1} : la valeur de l’île de Montréal pour l’année multipliée par la part de Laval en {first}. {runs(interp, 'fr')} : interpolation entre "
              f"les dénombrements voisins (courbe cubique monotone sur le logarithme). En {runs(combined, 'fr')}, les rapports fédéraux impriment une seule ligne pour les deux îles ; "
              "la valeur de Laval ne fait alors que partager cette ligne. Rien n’est tracé après 2025."]),
}

T2 = {
    "en": dict(
        title=f"Motor vehicles registered on the island of Montréal and in Laval, {W.index.min()}–{LAST}: the values shown each year",
        sub="The two parts and their total; solid where the year is a published count, dashed where a value is a model",
        total="Total: the island\nof Montréal and Laval", island="The island of Montréal\n(its part)", laval="Laval\n(its part)",
        leg_solid="published count (for the total: both parts counts, or the modelled part under 5 %)",
        leg_dash="a model, in whole or in part (no count found in the sources read)",
        note=[f"The values shown in the video of the island of Montréal and Laval, at the end of each year. Total: {SM['shown']['published count']} of {len(W)} years are published "
              f"counts ({len(named)} of them with one part modelled and under 5 % of the total: Laval's in {runs(named.index, 'en')}); in {len(mixed)} years ({runs(mixed.index, 'en')}) one part "
              f"is a count and the other a model of 5 % or more; in {len(both)} years ({runs(both.index, 'en')}) both parts are models. The counts are of several kinds and are not one series.",
              f"In {runs(combined, 'en')} the federal reports print one row for the two islands (« Iles-de-Montréal & Jésus »): the total is that row, and its split between "
              f"the two parts is a model. The island's rows of {runs(isl_office, 'en')} and Laval's of {runs(office.index, 'en')} are licences by issuing office. The highest total is "
              f"{num(W.total[PEAK], 'en')} in {PEAK}; the total of {LAST} is {num(W.total[LAST], 'en')}. Nothing is drawn after 2025."]),
    "fr": dict(
        title=f"Véhicules à moteur immatriculés sur l’île de Montréal et à Laval, {W.index.min()}–{LAST} : les valeurs montrées chaque année",
        sub="Les deux parties et leur total ; trait plein là où l’année est un dénombrement publié, tirets là où une valeur est un modèle",
        total="Total : l’île\nde Montréal et Laval", island="L’île de Montréal\n(sa partie)", laval="Laval\n(sa partie)",
        leg_solid="dénombrement publié (pour le total : deux parties dénombrées, ou partie modélisée de moins de 5 %)",
        leg_dash="un modèle, en tout ou en partie (aucun dénombrement trouvé dans les sources lues)",
        note=[f"Les valeurs montrées dans la vidéo de l’île de Montréal et de Laval, à la fin de chaque année. Total : {SM['shown']['published count']} années sur {len(W)} sont des dénombrements "
              f"publiés (dont {len(named)} où une partie est modélisée et représente moins de 5 % du total : celle de Laval en {runs(named.index, 'fr')}) ; pour {len(mixed)} années "
              f"({runs(mixed.index, 'fr')}), une partie est un dénombrement et l’autre un modèle de 5 % ou plus ; pour {len(both)} années ({runs(both.index, 'fr')}), les deux parties sont des "
              "modèles. Les dénombrements sont de plusieurs sortes et ne forment pas une série.",
              f"En {runs(combined, 'fr')}, les rapports fédéraux impriment une seule ligne pour les deux îles (« Iles-de-Montréal & Jésus ») : le total est cette ligne, et son partage entre "
              f"les deux parties est un modèle. Les lignes de l’île en {runs(isl_office, 'fr')} et celles de Laval en {runs(office.index, 'fr')} sont des permis par bureau de délivrance. Le total le plus élevé "
              f"est de {num(W.total[PEAK], 'fr')} en {PEAK} ; celui de {LAST} est de {num(W.total[LAST], 'fr')}. Rien n’est tracé après 2025."]),
}
assert set(named.modelled_part) == {"Laval"}                                 # what the note says of those years


def draw_laval(a, ms, labels=None):
    L = labels or {}
    line(a, V.value, count, VIOLET, 1.3, 1.1)
    a.plot(early, ls="none", marker="o", ms=ms, color=VIOLET, label=L.get("leg_early"))
    a.plot(office, ls="none", marker="^", ms=ms + 0.8, color=VIOLET, label=L.get("leg_office"))
    a.plot(resid, ls="none", marker="s", ms=ms, color=VIOLET, label=L.get("leg_resid"))
    a.plot(regie, ls="none", marker="o", ms=ms + 0.6, mfc=SURFACE, mec=VIOLET, mew=1.3, label=L.get("leg_regie"))
    a.plot(saaq, color=VIOLET, lw=2.2, label=L.get("leg_saaq"))


for lang in ("en", "fr"):
    L = T[lang]
    fig, ax = plt.subplots(figsize=(11, 6.6))
    draw_laval(ax, 3, L)
    ax.plot(four, color=AQUA, lw=1.6, marker="o", ms=3, label=L["leg_four"])
    ax.plot([], [], color=VIOLET, lw=1.3, label=L["leg_solid"])
    ax.plot([], [], color=VIOLET, lw=1.1, ls=(0, (3, 2)), label=L["leg_dash"])
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=8, handlelength=2.6, labelspacing=0.35, borderaxespad=0.2)
    ax.text(0.995, 0.03, MODEL[lang].replace("model, ", "model,\n").replace("modèle, ", "modèle,\n"), transform=ax.transAxes, fontsize=9, fontweight="bold",
            ha="right", va="bottom", linespacing=1.3)
    ax.set_xlim(1897, 2027); ax.set_ylim(0, 345_000); ax.set_xticks(range(1900, 2021, 10)); thousands(ax, lang)
    ins = ax.inset_axes([0.075, 0.20, 0.36, 0.30])
    draw_laval(ins, 3)
    ins.set_xlim(1898, resid.index.max() + 1.5); ins.set_ylim(0, 24_000); ins.set_xticks([1900, 1910, 1920, 1930, 1940, 1950]); ins.tick_params(labelsize=7.5)
    ins.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: num(v, lang)))
    ins.set_title(L["inset"], fontsize=8, loc="left", color=MUTED)
    history.finish(fig_lib, fig, HERE, "laval_values", lang, L["title"], L["sub"], L["note"], SRC_HIST)

    L = T2[lang]
    fig, ax = plt.subplots(figsize=(11, 6.6))
    isl_solid = W.island_status == hl.COUNT
    lav_solid = W.laval_status.isin(["published count", "sum of published rows"])
    assert list(lav_solid[lav_solid].index) == [y for y in V.index[count] if y not in combined] or lav_solid.sum() == count.sum()
    line(ax, W.island, isl_solid, BLUE, 1.5, 1.1)
    line(ax, W.laval, lav_solid, VIOLET, 1.5, 1.1)
    line(ax, W.total, solid_total, INK, 2.4, 1.3)
    for col in ("total", "island", "laval"):
        ax.text(LAST + 0.8, W[col][LAST], L[col], fontsize=8.5, va="center")
    ax.plot([], [], color=INK, lw=2.2, label=L["leg_solid"])
    ax.plot([], [], color=INK, lw=1.2, ls=(0, (3, 2)), label=L["leg_dash"])
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=8.5, handlelength=2.6, labelspacing=0.4, borderaxespad=0.2)
    ax.text(0.012, 0.80, MODEL[lang], transform=ax.transAxes, fontsize=9, fontweight="bold", ha="left", va="top")
    ax.set_xlim(1897, 2045); ax.set_ylim(0, 1_400_000); ax.set_xticks(range(1900, 2021, 10)); thousands(ax, lang)
    history.finish(fig_lib, fig, HERE, "two_islands_values", lang, L["title"], L["sub"], L["note"] + [ISLAND_SRC[lang]], SRC_HIST)
print("Laval: counts", SM["laval_counts"], "models", SM["laval_models"], "| total, years by status", SM["shown"], "| named", len(named), "| trailers", trailers)
