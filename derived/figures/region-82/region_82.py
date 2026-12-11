"""The 82 municipalities of the Communauté métropolitaine de Montréal, 1899-2025: the values shown each year in the
video « Cars in Greater Montréal, 1899-2025 ». One figure.
  region_82_by_part  the island of Montréal, Laval, « the ring » (the 65 other municipalities) and the total of the 82,
                     each segment drawn as what it is: solid, a published count; long dashes, an estimate from published
                     counts of a larger area; short dashes, interpolated or scaled (a model). For the total a year is
                     solid where every part is a count or the parts that are not counts are under 5 % of the total (the
                     video's rule). Light dotted: the ring's upper end before 2011 (whole counties or whole regional
                     county municipalities, every share taken as 1). Nothing is drawn after 2025.
Like the figures of laval-and-two-islands, and UNLIKE the long record, this figure FILLS the years with no count: an
interpolated value is a model, not a count and never a forecast. Outside the island of Montréal and Laval the
municipalities are counted only from 2011.
Reads video-cars-in-greater-montreal-1899-2025/region_values_by_year_1899-2025.csv and ring_values_by_year_1899-2025.csv
(through scripts/history_region.py, which checks them). Rules and limits: that folder's README.md, sections 2 and 10.
Run:  ~/.venvs/omd/bin/python derived/figures/region-82/region_82.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import fig_lib  # noqa: E402
from fig_lib import *  # noqa: E402,F403
import history  # noqa: E402
import history_region as hr  # noqa: E402

hr.check()
D, R = hr.region(), hr.ring()
K = hr.kinds(D)
S = hr.summary(D)
UP = R.upper_end.dropna()
LAST, FIRST = int(D.index.max()), int(D.index.min())
assert LAST == 2025                                                          # nothing after 2025
CY = S["ring_years"][hr.COUNT]                                               # the ring counted: 2011-2024
EST_Y, MOD_Y = S["ring_years"][hr.EST], S["ring_years"][hr.MOD]
SHOWN = S["shown"]
PEAK = S["counted_peak"]                                                     # the largest total counted
SCALED = [y for y in MOD_Y if y < EST_Y[0]]                                  # 1899-1925: the island's value x the ring's ratio of the first estimate
INTERP = [y for y in MOD_Y if y > EST_Y[0]]                                  # interpolated between the ring's values
assert len(SCALED) + len(INTERP) == len(MOD_Y) and all("island's value" in R.rule[y] for y in SCALED) and all(R.rule[y].startswith("interpolated") for y in INTERP)
LS = {"solid": "-", "long": (0, (8, 3)), "short": (0, (3, 2))}
WIDTH = {"solid": 1.0, "long": 0.85, "short": 0.7}                            # line width, as a fraction of the solid width
WEAKER = lambda a, b: a if hr.rank(a) <= hr.rank(b) else b


def runs(years, lang):
    t = [f"{a}–{b}" if b > a else str(a) for a, b in hr.runs(years)]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + (" and " if lang == "en" else " et ") + t[-1]


def line(ax, s, kind, color, lw):
    """A yearly series; each segment takes the weaker status of its two ends. A year whose status is stronger than both
    of its neighbours' is marked: filled, a count; hollow, an estimate."""
    yrs = list(s.index)
    seg = [WEAKER(kind[a], kind[b]) for a, b in zip(yrs[:-1], yrs[1:])]
    i = 0
    while i < len(seg):                                                      # runs of one style drawn as one line
        j = i
        while j + 1 < len(seg) and seg[j + 1] == seg[i]:
            j += 1
        xs = yrs[i:j + 2]
        ax.plot(xs, [s[y] for y in xs], color=color, lw=lw * WIDTH[seg[i]], ls=LS[seg[i]], solid_capstyle="round", dash_capstyle="butt")
        i = j + 1
    for y in yrs:
        k = yrs.index(y)
        nb = max(hr.rank(kind[yrs[k - 1]]) if k else -1, hr.rank(kind[yrs[k + 1]]) if k + 1 < len(yrs) else -1)
        if hr.rank(kind[y]) > nb:
            full = kind[y] == "solid"
            ax.plot([y], [s[y]], ls="none", marker="o", ms=lw + 1.6, color=color, mfc=color if full else SURFACE, mew=1.2)


def draw(a, scale=1.0):
    a.plot(UP.index, UP.values, color=ORANGE, lw=0.9 * scale, ls=(0, (1, 1.6)), alpha=0.6)     # the ring's upper end, to 2010
    line(a, D.ring, K.ring, ORANGE, 1.6 * scale)
    line(a, D.laval, K.laval, VIOLET, 1.6 * scale)
    line(a, D.island, K.island, BLUE, 1.6 * scale)
    line(a, D.total, K.total, INK, 2.4 * scale)


MODEL = {"en": "An interpolated value is a model, not a count and never a forecast.",
         "fr": "Une valeur interpolée est un modèle, non un dénombrement, et jamais une prévision."}
SRC_REGION = {
    "en": "Sources: as for the island of Montréal and Laval (history/README.md); for the ring, Québec, Annuaire statistique (volumes of 1927 to 1929); Dominion Bureau of "
          "Statistics, catalogues 53-201 and 53-203; Régie de l'assurance automobile du Québec, 1990; SAAQ, Bilan 2003, 2007 and 2011; SAAQ, open data « Véhicules en "
          "circulation », 2011–2022, files released under the access Act, file 03.06.34729, 2023–2024, and tables released to another requester, file 03.06.35334 (July 20, "
          "2026), 2023–2025; the 82: Institut de la statistique du Québec, geographic code of July 31, 2025. Rules, readings and limits: "
          "video-cars-in-greater-montreal-1899-2025/README.md, sections 2 and 10.",
    "fr": "Sources : comme pour l’île de Montréal et Laval (history/README.md) ; pour la couronne, Québec, Annuaire statistique (volumes de 1927 à 1929) ; Bureau fédéral de "
          "la statistique, catalogues 53-201 et 53-203 ; Régie de l’assurance automobile du Québec, 1990 ; SAAQ, Bilan 2003, 2007 et 2011 ; SAAQ, données ouvertes « Véhicules "
          "en circulation », 2011–2022, fichiers communiqués en vertu de la Loi sur l’accès, dossier 03.06.34729, 2023–2024, et tableaux communiqués à une autre personne, "
          "dossier 03.06.35334 (20 juillet 2026), 2023–2025 ; les 82 : Institut de la statistique du Québec, code géographique du 31 juillet 2025. Règles, lectures et limites : "
          "video-cars-in-greater-montreal-1899-2025/README.md, sections 2 et 10.",
}

T = {
    "en": dict(
        title=f"Motor vehicles registered in the 82 municipalities of the Communauté métropolitaine de Montréal, {FIRST}–{LAST}",
        sub="The island of Montréal, Laval, the 65 other municipalities and the total, as shown each year in the video « Cars in Greater Montréal »",
        total="Total: the 82\nmunicipalities", ring="The 65 other\nmunicipalities", island="The island\nof Montréal", laval="Laval",
        leg_solid="published count (for the total: every part a count, or the parts that are not counts under 5 %)",
        leg_long="estimate from published counts of a larger area",
        leg_short="interpolated or scaled: a model (no count found in the sources read)",
        leg_upper=f"the 65 other municipalities, upper end ({UP.index.min()}–{UP.index.max()}): whole counties or MRCs",
        inset=f"{FIRST}–1959, enlarged",
        note=[f"The values shown in the video « Cars in Greater Montréal, {FIRST}–{LAST} », at the end of each year, for the 82 municipalities of the Communauté "
              f"métropolitaine de Montréal: the island of Montréal, Laval and the 65 others (the ring). Outside the island and Laval the municipalities are counted only "
              f"from {CY[0]} ({CY[0]}–{CY[-1]}, the SAAQ's files). Earlier values of the ring are estimates from published counts of old counties or of regions, "
              f"multiplied by the share of the 82 in them in a later year ({runs(EST_Y[:-1], 'en')}); interpolations ({runs(INTERP, 'en')}); or, in "
              f"{runs(SCALED, 'en')}, the island's value multiplied by the ring's ratio to the island in {EST_Y[0]}. {LAST} is the {LAST - 1} count carried forward by the three regions' published growth. "
              f"Dotted: the ring's upper end, the whole counties or regional county municipalities (MRCs) taken in full, to {UP.index.max()}.",
              f"The island's and Laval's parts are those of the video of the island of Montréal and Laval. Total: {SHOWN['published count']} of {len(D)} years are published "
              f"counts, {SHOWN[hr.EST]} estimates and {SHOWN['interpolated value']} interpolated values. A dot marks a year whose status differs from both "
              f"neighbours' (filled: a count; hollow: an estimate). The printed counts are of several kinds (registrations and licences issued, some counted by "
              f"issuing office; vehicles by owner's residence; vehicles in circulation) and are not one series. Nothing is drawn after {LAST}."]),
    "fr": dict(
        title=f"Véhicules à moteur immatriculés dans les 82 municipalités de la Communauté métropolitaine de Montréal, {FIRST}–{LAST}",
        sub="L’île de Montréal, Laval, les 65 autres municipalités et le total, tels que montrés chaque année dans la vidéo « Cars in Greater Montréal »",
        total="Total : les 82\nmunicipalités", ring="Les 65 autres\nmunicipalités", island="L’île\nde Montréal", laval="Laval",
        leg_solid="dénombrement publié (pour le total : chaque partie dénombrée, ou parties non dénombrées de moins de 5 %)",
        leg_long="estimation tirée de dénombrements publiés d’un territoire plus grand",
        leg_short="valeur interpolée ou proportionnelle : un modèle (aucun dénombrement trouvé dans les sources lues)",
        leg_upper=f"les 65 autres municipalités, borne supérieure ({UP.index.min()}–{UP.index.max()}) : comtés ou MRC entiers",
        inset=f"{FIRST}–1959, agrandi",
        note=[f"Les valeurs montrées dans la vidéo « Cars in Greater Montréal, {FIRST}–{LAST} », à la fin de chaque année, pour les 82 municipalités de la Communauté "
              f"métropolitaine de Montréal : l’île de Montréal, Laval et les 65 autres (la couronne). Hors de l’île et de Laval, les municipalités ne sont dénombrées qu’à "
              f"partir de {CY[0]} ({CY[0]}–{CY[-1]}, fichiers de la SAAQ). Les valeurs antérieures de la couronne sont des estimations tirées de dénombrements publiés "
              f"d’anciens comtés ou de régions, multipliés par la part des 82 dans ceux-ci une année ultérieure ({runs(EST_Y[:-1], 'fr')}) ; des interpolations ({runs(INTERP, 'fr')}) ; ou, "
              f"en {runs(SCALED, 'fr')}, la valeur de l’île multipliée par le rapport de la couronne à l’île en {EST_Y[0]}. {LAST} est le dénombrement de {LAST - 1} "
              f"prolongé par la croissance publiée des trois régions. Pointillé : la borne supérieure de la couronne, les comtés ou les municipalités régionales de comté "
              f"(MRC) pris en entier, jusqu’en {UP.index.max()}.",
              f"Les parties de l’île et de Laval sont celles de la vidéo de l’île de Montréal et de Laval. Total : {SHOWN['published count']} années sur {len(D)} sont des "
              f"dénombrements publiés, {SHOWN[hr.EST]} des estimations et {SHOWN['interpolated value']} des valeurs interpolées. Un point marque une année dont le statut "
              f"diffère de celui de ses deux voisines (plein : un dénombrement ; creux : une estimation). Les dénombrements imprimés sont de plusieurs sortes "
              f"(immatriculations et permis délivrés, certains comptés par bureau de délivrance ; véhicules selon la résidence du propriétaire ; véhicules en "
              f"circulation) et ne forment pas une série. Rien n’est tracé après {LAST}."]),
}

for lang in ("en", "fr"):
    L = T[lang]
    fig, ax = plt.subplots(figsize=(11, 6.6))
    draw(ax)
    for col, dy in (("total", 0), ("ring", 0), ("island", 0), ("laval", 0)):
        ax.text(LAST + 0.8, D[col][LAST] + dy, history.typo(L[col], lang), fontsize=8.5, va="center")
    for k in ("solid", "long", "short"):
        ax.plot([], [], color=INK, lw=2.2 * WIDTH[k], ls=LS[k], label=history.typo(L["leg_" + k], lang))
    ax.plot([], [], color=ORANGE, lw=0.9, ls=(0, (1, 1.6)), alpha=0.6, label=history.typo(L["leg_upper"], lang))
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=8.5, handlelength=2.8, labelspacing=0.4, borderaxespad=0.2)
    ax.text(0.012, 0.745, MODEL[lang], transform=ax.transAxes, fontsize=9, fontweight="bold", ha="left", va="top")
    ax.set_xlim(1897, 2045); ax.set_ylim(0, 2_800_000); ax.set_xticks(range(1900, 2021, 10)); thousands(ax, lang)
    ins = ax.inset_axes([0.075, 0.24, 0.34, 0.34])
    ax.add_patch(matplotlib.patches.Rectangle((0.005, 0.175), 0.43, 0.46, transform=ax.transAxes, color=SURFACE, lw=0, zorder=1))   # no grid line behind the enlargement's labels
    draw(ins, 0.8)
    ins.set_xlim(1898, 1960.5); ins.set_ylim(0, 460_000); ins.set_xticks([1900, 1910, 1920, 1930, 1940, 1950, 1959]); ins.tick_params(labelsize=7.5)
    ins.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: num(v, lang)))
    ins.set_title(L["inset"], fontsize=8, loc="left", color=MUTED)
    history.finish(fig_lib, fig, HERE, "region_82_by_part", lang, L["title"], L["sub"], L["note"], SRC_REGION)
print("the 82: total by status", SHOWN, "| ring by status", S["ring"], "| largest total counted", PEAK, int(D.total[PEAK]), "| 2025", int(D.total[LAST]))
