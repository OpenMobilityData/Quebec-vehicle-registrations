"""Motor vehicles registered in Montréal, 1899-2025: the long record. Two figures.
  long_record              the official counts found for the City of Montréal as it then was, for the island and, from
                           2011, for the municipality of Montréal (all vehicles), set side by side from the first
                           years of the automobile;
  long_record_with_limits  the City of Montréal as it then was (to 1958) and the municipality of Montréal (from 2011)
                           with the two hypothetical limit bands of scripts/street_space.py (parking, traffic), which
                           are computed for the municipality of Montréal on today's streets. The island's series are
                           NOT drawn in this figure and it has no enlargement (ruling of December 6, 2026): the bands
                           are the municipality's. Vehicles registered in the island's other towns, and beyond, are
                           also driven and parked in the municipality, in numbers not measured here. The bands are
                           never measurements of parking or congestion. Two scales at the right give the same
                           counts as a percentage of the midpoint of each band (a share of a hypothetical limit,
                           never a rate of occupancy or of congestion).
The segments do NOT count the same thing (registrations or licences issued; vehicles by owner's address; vehicles in
circulation at the end of the year) and the territories changed: nothing is joined and no gap is filled. The figures
published for 1961-1976 are registration transactions: they are in the table and are not drawn. The City's rows of
1907-1938 are from Québec's Annuaire statistique itself (volumes of 1915 to 1939: 1907-1923, vehicles registered by
owners domiciled in the City; 1924-1938, the yearbook's table by city) and are drawn like the City's other years.
The island's rows of 1932-1938 are sums of the yearbook's rows for the island's cities, towns and rural
municipalities, made for this record: a primary source, drawn solid with filled circles like the island's rows of
1941-1956, as a line of their own (no line joins 1931 to 1932 or 1938 to 1941: 1939 and 1940 have no island figure).
Dotted with hollow markers: a secondary source (the island in 1915-1931, a thesis table that adds up the yearbook's
rows) and the Régie's report of 1990 (1980-1988). How each row was read (on the page, or by eye by a reader) is in
the table's status column and in history/README.md.
Reads derived/tables/history_long_record.csv; for the second figure also history_island_series.csv (the
municipality's lines) and street_space_bounds.csv. Sources, pages and how each was read: history/README.md.
Run:  ~/.venvs/omd/bin/python derived/figures/long-record/long_record.py"""
import sys
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import fig_lib  # noqa: E402
from fig_lib import *  # noqa: E402,F403
import history  # noqa: E402

d = history.long_record()
isl = history.island()
b = pd.read_csv(paths.TABLES / "street_space_bounds.csv").set_index("quantity").value
park = (b["parking bound: vehicles at 6.0 m each"], b["parking bound: vehicles at 5.0 m each"])
drive = (b["driving bound: vehicles at 8.0 m each"], b["driving bound: vehicles at 6.0 m each"])
central = b["parking bound: vehicles at 5.37 m each"]
MID = (sum(park) / 2, sum(drive) / 2)                                         # the midpoint of each band: the 100 % of the two right-hand scales

thesis = d.status.str.contains("thesis")
address = d.what_is_counted.str.startswith("vehicles by owner's home address")
office = d.what_is_counted.str.startswith("licences issued by issuing office")


def part(series, mask):
    return d[(d.series == series) & mask].set_index("year").value.sort_index()


def yrs(s):
    return f"{s.index.min()}–{s.index.max()}"


# Read in Québec's Annuaire statistique itself (not through the thesis): the City in 1907-1938 and the island's sums of 1932-1938.
in_yearbook = d.source.str.contains("Annuaire statistique") & ~thesis
domiciled = in_yearbook & d.what_is_counted.str.contains("by owners domiciled in the City")      # the definition printed in the 1915 volume
by_city = in_yearbook & d.what_is_counted.str.contains("the yearbook's table by city")           # the later volumes: no such definition printed
city_t, city_a, city_o = part("city", thesis), part("city", address), part("city", ~thesis & ~address)
isl_t, isl_a = part("island", thesis), part("island", address)
isl_y = part("island", in_yearbook)                                         # the island's sums of the yearbook's rows, made for this record
isl_o = part("island", ~thesis & ~address & ~in_yearbook)                   # the federal reports' county rows
trans = history.segment(d, "transactions")
circ = history.segment(d, "circulation")
regie = d[(d.series == "circulation") & d.source.str.startswith("Régie")].set_index("year").value.sort_index()
saaq = circ.drop(regie.index)
four = history.segment(d, "fourwheel")
tot = isl.island_all_vehicles
mt, ma = isl.municipality_all_vehicles.dropna(), isl.municipality_automobiles_light_trucks_every_use.dropna()
yearbook, yb_dom, yb_tab = part("city", in_yearbook), part("city", domiciled), part("city", by_city)
assert city_t.empty and not isl_t.empty and not yearbook.empty               # dotted, hollow: the island's thesis rows only
assert not yb_dom.empty and not yb_tab.empty and len(yb_dom) + len(yb_tab) == len(yearbook)      # every yearbook row of the City is of one kind or the other
assert list(yearbook.index) == list(range(yearbook.index.min(), yearbook.index.max() + 1))       # the City from the yearbook: every year, no gap
assert yb_tab.index.min() == yb_dom.index.max() + 1 and not (d.series.eq("island") & (domiciled | by_city)).any()
_vols = [tuple(map(int, v)) for v in d[in_yearbook & (d.series == "city")].source.str.extract(r"volumes of (\d{4}) to (\d{4})").drop_duplicates().values]
assert len(_vols) == 2 and all(a <= b for a, b in _vols) and sorted(_vols)[1][0] == sorted(_vols)[0][1] + 1   # two runs of volumes, one after the other
VOLS = (str(min(a for a, _ in _vols)), str(max(b for _, b in _vols)))       # the yearbook's volumes for the City's rows, as the table names them
first_city = city_o.index.min()
assert first_city == yearbook.index.min()
assert not isl_y.empty and len(isl_y) == isl_y.index.max() - isl_y.index.min() + 1               # the island's sums: consecutive years
assert isl_y.index.min() == isl_t.index.max() + 1 and yearbook.index.max() == isl_y.index.max()  # they follow the thesis's years and end with the City's yearbook rows
assert isl_o.index.min() > isl_y.index.max() + 1                             # years with no island figure before the federal rows: no line across them
assert d[(d.series == "island") & in_yearbook].what_is_counted.str.contains("cities").all() and d[(d.series == "island") & in_yearbook].what_is_counted.str.contains("towns").all() \
    and d[(d.series == "island") & in_yearbook].what_is_counted.str.contains("rural municipalities").all()   # what the note under the figure says of them
gap = (isl_a.index.max() + 1, circ.index.min() - 1)                          # 1960-1979
TICKS = (1899.9, 1904.33, 1906.19)                                            # November 1899, May 1, 1904, March 9, 1906
share = lambda s, k: f"{100 * s.iloc[-1] / MID[k]:.0f}"                        # the last year of a line as a percentage of a midpoint


def mil(v, lang):
    t = f"{v / 1e6:.2f}"
    return t.replace(".", ",") if lang == "fr" else t


T = {
    "en": dict(
        title=f"Motor vehicles registered in Montréal, 1899–{circ.index.max()}: the long record",
        title_limits=f"Motor vehicles registered in the City and municipality of Montréal, 1899–{mt.index.max()}, with two hypothetical limits",
        sub="From the first automobile to a million vehicles; several kinds of count, each labelled, none joined",
        sub_limits=f"From the first automobile to more than {num(100_000 * (mt.iloc[-1] // 100_000), 'en')} vehicles; several kinds of count, each labelled, none joined",
        gap_limits=f"{city_a.index.max() + 1}–{mt.index.min() - 1}: no count found\nfor the City or the municipality",
        dates="November 21, 1899: first automobile in Montréal\nMay 1, 1904: City licence for owners of automobiles\n"
              f"March 9, 1906: compulsory provincial register\n({num(city_o[first_city], 'en')} vehicles in the City in {first_city})\n"
              "The first registration in Montréal is not documented\nin the record read.",
        ticks="Ticks on the axis: November 1899, first automobile; May 1904, City licence;\nMarch 1906, compulsory provincial register.",
        city="City of Montréal\nas it then was", island="Island\n(county)",
        gap=f"{gap[0]}–{gap[1]}: no count of registered vehicles\nfound in the sources read (the figures published\nfor these years are registration transactions)",
        regie=f"{yrs(regie)}\nRégie (total)", four=f"{yrs(four)}\nautomobiles,\ntrucks, buses",
        saaq=f"Island, all vehicles in circulation\n(SAAQ, {yrs(saaq)})", inset="1899–1925, enlarged",
        mun=f"Municipality of Montréal, all vehicles\n(SAAQ, {yrs(mt)})",
        drive=f"Hypothetical traffic limit, municipality of Montréal, today's streets: {mil(drive[0], 'en')} to {mil(drive[1], 'en')} million vehicles\n"
              "(every travel lane full, nose to tail, 8 to 6 m a vehicle)",
        park=f"Hypothetical parking limit, municipality of Montréal, today's streets: {mil(park[0], 'en')} to {mil(park[1], 'en')} million vehicles\n"
             "(every legal metre of curb used, 6 to 5 m a vehicle)",
        mun_all="Municipality, all vehicles",
        mun_au="Municipality, automobiles and light trucks",
        pct=("% of parking\nmidpoint", "% of traffic\nmidpoint"),
        note_pct=f"Right-hand scales: the same counts as a percentage of the midpoint of each band (dashed lines: parking {mil(MID[0], 'en')} million, traffic "
                 f"{mil(MID[1], 'en')} million); a share of a hypothetical limit, never a rate of occupancy or of congestion. In {mt.index.max()} the municipality's "
                 f"vehicles are {share(mt, 0)} % and {share(mt, 1)} % of them, its automobiles and light trucks (inferred) {share(ma, 0)} % and {share(ma, 1)} %.",
        note_limits="The two bands are HYPOTHETICAL limits for the municipality of Montréal on today's streets, never measurements of parking or "
                    f"congestion. They are computed for the municipality's streets: read them first against its lines (orange, from {mt.index.min()}). "
                    "Vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured here. "
                    f"Parking: whole vehicles in every uninterrupted stretch of legal curb ({mil(central, 'en')} million at 5.37 m a vehicle, the length at which "
                    "the count of places on rue de Terrebonne comes within about 1 % of the consultant's count on like-for-like block faces). "
                    "Traffic: every travel lane full, nose to tail. Off-street parking is in neither; the fleet is never all on the road; vehicles from "
                    "outside are not counted. Bounds: scripts/street_space.py (City géobase and parking-sign inventory; © OpenStreetMap contributors). "
                    f"The municipality's automobiles and light trucks of {mt.index.max() - 1}–{mt.index.max()} are inferred.",
        note_city=["This chart sets side by side figures that do NOT count the same thing: registrations or licences issued "
                   f"(to {city_o.index.max()}, by issuing office from {part('city', office).index.min()}), vehicles by owner's address (squares, {yrs(city_a)}), "
                   f"and vehicles in circulation at the end of the year (from {mt.index.min()}). The figures published for {yrs(trans)} are registration "
                   "transactions and are not drawn.",
                   f"The City's territory grew by annexation. The City in {yrs(yearbook)}: Québec's Annuaire statistique (volumes of {VOLS[0]} to {VOLS[1]}); "
                   f"{yrs(yb_dom)}, vehicles registered by owners domiciled in the City; {yrs(yb_tab)}, the yearbook's table by city. No gap is filled."],
        note=["This chart sets side by side figures that do NOT count the same thing: registrations or licences issued "
              f"(to {isl_o.index.max()}, by issuing office from {part('city', office).index.min()}), vehicles by owner's address (squares, {yrs(isl_a)}), "
              f"and vehicles in circulation at the end of the year (from {circ.index.min()}; the municipality of Montréal from {mt.index.min()}). The figures published for "
              f"{yrs(trans)} are registration transactions and are not drawn.",
              f"The City's territory grew by annexation, and the municipality of {yrs(mt)} is not the territory of the City of {first_city}–{city_a.index.max()}; no count was found for either "
              f"in between. The island's rows from {isl_o.index.min()} are counties as printed (with Île Jésus in 1943–1946). "
              f"The City in {yrs(yearbook)}: Québec's Annuaire statistique (volumes of {VOLS[0]} to {VOLS[1]}); {yrs(yb_dom)}, vehicles registered by owners domiciled in the City; "
              f"{yrs(yb_tab)}, the yearbook's table by city. The island in {yrs(isl_y)}: sums of the yearbook's rows for the island's cities, towns and rural municipalities, "
              f"made for this record. Dotted, hollow: the island in {yrs(isl_t)}, from a table in D. Veilleux's thesis (McGill, 1998) that adds up the yearbook's rows; "
              f"{yrs(regie)} the Régie's 1990 report. No gap is filled.",
              "Federal yearly reports: Dominion Bureau of Statistics and Statistics Canada, catalogues 53-201, 53-203, 53-219. Statutes of Québec 1904 c. 30 "
              "and 1906 c. 13; Gazette municipale de Montréal, April 25, 1904. First automobile: La Patrie, November 22, 1899, p. 1; Album universel, "
              "May 9, 1903, p. 41. Pages and how each was read: history/README.md."]),
    "fr": dict(
        title=f"Véhicules immatriculés à Montréal, 1899–{circ.index.max()} : le relevé de longue période",
        title_limits=f"Véhicules immatriculés dans la Ville et la municipalité de Montréal, 1899–{mt.index.max()}, avec deux limites hypothétiques",
        sub="De la première automobile au million de véhicules ; plusieurs sortes de dénombrement, chacune indiquée, aucune raccordée",
        sub_limits=f"De la première automobile à plus de {num(100_000 * (mt.iloc[-1] // 100_000), 'fr')} véhicules ; plusieurs sortes de dénombrement, chacune indiquée, aucune raccordée",
        gap_limits=f"{city_a.index.max() + 1}–{mt.index.min() - 1} : aucun dénombrement trouvé\npour la Ville ou la municipalité",
        dates="21 novembre 1899 : première automobile à Montréal\n1er mai 1904 : permis de la Ville pour les propriétaires d’automobiles\n"
              f"9 mars 1906 : registre provincial obligatoire\n({num(city_o[first_city], 'fr')} véhicules dans la Ville en {first_city})\n"
              "La première immatriculation à Montréal n’est pas\ndocumentée dans les sources lues.",
        ticks="Repères sur l’axe : novembre 1899, première automobile ; mai 1904, permis de la Ville ;\nmars 1906, registre provincial obligatoire.",
        city="Ville de Montréal\ntelle qu’elle était alors", island="Île\n(comté)",
        gap=f"{gap[0]}–{gap[1]} : aucun dénombrement de véhicules\nimmatriculés trouvé dans les sources lues (les chiffres\npubliés pour ces années sont des transactions)",
        regie=f"{yrs(regie)}\nRégie (total)", four=f"{yrs(four)}\nautomobiles,\ncamions,\nautobus",
        saaq=f"Île, tous les véhicules en circulation\n(SAAQ, {yrs(saaq)})", inset="1899–1925, agrandi",
        mun=f"Municipalité de Montréal,\ntous les véhicules (SAAQ, {yrs(mt)})",
        drive=f"Limite hypothétique de circulation, municipalité de Montréal, rues d’aujourd’hui : {mil(drive[0], 'fr')} à {mil(drive[1], 'fr')} million de véhicules\n"
              "(chaque voie de circulation pleine, pare-chocs contre pare-chocs, 8 à 6 m par véhicule)",
        park=f"Limite hypothétique de stationnement, municipalité de Montréal, rues d’aujourd’hui : {mil(park[0], 'fr')} à {mil(park[1], 'fr')} million de véhicules\n"
             "(chaque mètre de bordure permis occupé, 6 à 5 m par véhicule)",
        mun_all="Municipalité, tous les véhicules",
        mun_au="Municipalité, automobiles et camions légers",
        pct=("% du milieu,\nstationnement", "% du milieu,\ncirculation"),
        note_pct=f"Échelles de droite : les mêmes nombres en pourcentage du milieu de chaque bande (lignes tiretées : stationnement {mil(MID[0], 'fr')} million, "
                 f"circulation {mil(MID[1], 'fr')} million) ; une part d’une limite hypothétique, jamais un taux d’occupation ni de congestion. En {mt.index.max()}, "
                 f"les véhicules de la municipalité en représentent {share(mt, 0)} % et {share(mt, 1)} %, ses automobiles et camions légers (inférés) {share(ma, 0)} % et {share(ma, 1)} %.",
        note_limits="Les deux bandes sont des limites HYPOTHÉTIQUES pour la municipalité de Montréal sur les rues d’aujourd’hui, jamais des mesures du "
                    f"stationnement ou de la congestion. Elles sont calculées pour les rues de la municipalité : les lire d’abord en regard de ses courbes (orange, à partir de {mt.index.min()}). "
                    "Des véhicules immatriculés dans les autres villes de l’île, et au-delà, circulent et stationnent aussi dans la municipalité, en nombres non mesurés ici. "
                    f"Stationnement : véhicules entiers dans chaque tronçon ininterrompu de bordure permise ({mil(central, 'fr')} million à 5,37 m "
                    "par véhicule, la longueur à laquelle le nombre de places sur la rue de Terrebonne s’approche à environ 1 % du compte du consultant sur les "
                    "mêmes côtés d’îlot). Circulation : chaque voie de circulation pleine, pare-chocs contre pare-chocs. Le stationnement hors rue n’est dans "
                    "aucune ; le parc n’est jamais tout entier sur la route ; les véhicules de l’extérieur ne sont pas comptés. Bornes : scripts/street_space.py "
                    "(géobase et inventaire de signalisation de la Ville ; © les contributeurs d’OpenStreetMap). "
                    f"Les automobiles et camions légers de la municipalité en {mt.index.max() - 1}–{mt.index.max()} sont inférés.",
        note_city=["Ce graphique met côte à côte des chiffres qui ne comptent PAS la même chose : immatriculations ou permis délivrés "
                   f"(jusqu’en {city_o.index.max()}, par bureau de délivrance à partir de {part('city', office).index.min()}), véhicules selon l’adresse du propriétaire "
                   f"(carrés, {yrs(city_a)}) et véhicules en circulation à la fin de l’année (à partir de {mt.index.min()}). Les chiffres publiés pour {yrs(trans)} sont des "
                   "transactions d’immatriculation et ne sont pas tracés.",
                   f"Le territoire de la Ville s’est agrandi par annexions. La Ville en {yrs(yearbook)} : Annuaire statistique du Québec (volumes de {VOLS[0]} à {VOLS[1]}) ; "
                   f"{yrs(yb_dom)}, véhicules immatriculés par des propriétaires domiciliés dans la Ville ; {yrs(yb_tab)}, le tableau par cité de l’annuaire. "
                   "Aucun intervalle n’est comblé."],
        note=["Ce graphique met côte à côte des chiffres qui ne comptent PAS la même chose : immatriculations ou permis délivrés "
              f"(jusqu’en {isl_o.index.max()}, par bureau de délivrance à partir de {part('city', office).index.min()}), véhicules selon l’adresse du propriétaire "
              f"(carrés, {yrs(isl_a)}) et véhicules en circulation à la fin de l’année (à partir de {circ.index.min()} ; la municipalité de Montréal à partir de {mt.index.min()}). "
              f"Les chiffres publiés pour {yrs(trans)} sont des transactions d’immatriculation et ne sont pas tracés.",
              f"Le territoire de la Ville s’est agrandi par annexions, et la municipalité de {yrs(mt)} n’est pas le territoire de la Ville de {first_city}–{city_a.index.max()} ; aucun dénombrement "
              f"n’a été trouvé pour l’une ou l’autre entre les deux. Les lignes de l’île à partir de {isl_o.index.min()} sont des comtés tels qu’imprimés (avec l’île Jésus en 1943–1946). "
              f"La Ville en {yrs(yearbook)} : Annuaire statistique du Québec (volumes de {VOLS[0]} à {VOLS[1]}) ; {yrs(yb_dom)}, véhicules immatriculés par des propriétaires domiciliés dans la Ville ; "
              f"{yrs(yb_tab)}, le tableau par cité de l’annuaire. L’île en {yrs(isl_y)} : sommes des lignes de l’annuaire pour les cités, les villes et les municipalités rurales de l’île, "
              f"faites pour ce relevé. Pointillé, points creux : l’île en {yrs(isl_t)}, d’après un tableau de la thèse de D. Veilleux (McGill, 1998) qui additionne les lignes de l’annuaire ; "
              f"{yrs(regie)}, rapport de la Régie (1990). Aucun intervalle n’est comblé.",
              "Rapports annuels fédéraux : Bureau fédéral de la statistique et Statistique Canada, catalogues 53-201, 53-203, 53-219. Statuts du Québec 1904, "
              "chap. 30, et 1906, chap. 13 ; Gazette municipale de Montréal, 25 avril 1904. Première automobile : La Patrie, 22 novembre 1899, p. 1 ; "
              "Album universel, 9 mai 1903, p. 41. Pages et mode de lecture de chaque source : history/README.md."]),
}


def draw(a, ms, with_island=True):
    hollow = dict(lw=1.4, ls=(0, (1, 1.2)), marker="o", mfc=SURFACE, ms=ms)
    for (sec, add, rest), col in (((city_t, city_a, city_o), ORANGE), ((isl_t, isl_a, isl_o), BLUE))[:2 if with_island else 1]:
        a.plot(sec, color=col, **hollow)                                # secondary source (the island's thesis rows; none for the City)
        a.plot(rest, color=col, lw=1.6, marker="o", ms=ms)             # registrations or licences issued (the City from 1907: the yearbook's pages)
        a.plot(add, color=col, lw=1.6, marker="s", ms=ms)              # vehicles by owner's address
    if with_island:                                                     # the island's sums of the yearbook's rows: a primary source, solid and filled like
        a.plot(isl_y, color=BLUE, lw=1.6, marker="o", ms=ms)           # the federal rows, as a line of its own (no island figure for the two years after it)


for limits in (False, True):
    for lang, L in T.items():
        fig, ax = plt.subplots(figsize=(11, 6.6))
        draw(ax, 2.6, with_island=not limits)
        # the registration transactions of 1961-1976 are in the table and are NOT drawn
        if not limits:                                                  # the island's series: not in the figure with the limits
            ax.plot(regie, color=BLUE, lw=1.6, ls=(0, (1, 1.2)), marker="o", ms=3, mfc=SURFACE)
            ax.plot(four, color=AQUA, lw=1.8, marker="o", ms=3)
            ax.plot(saaq, color=BLUE, lw=2.2)
            ax.plot(mt, color=ORANGE, lw=2.2)                           # the municipality of Montréal, all vehicles, from 2011
            ax.text(mt.index.max() + 0.5, mt.min() - 28_000, L["mun"], fontsize=8.5, ha="right", va="top")
        if limits:
            ax.axhspan(*drive, color=VIOLET, alpha=0.10, lw=0, zorder=0)
            ax.axhspan(*park, color=YELLOW, alpha=0.22, lw=0, zorder=0)
            ax.text(1899, drive[1] - 12_000, history.typo(L["drive"], lang), fontsize=8, va="top")
            ax.text(1899, park[1] - 12_000, history.typo(L["park"], lang), fontsize=8, va="top")
            ax.plot(mt, color=ORANGE, lw=2.2)
            ax.plot(ma, color=ORANGE, lw=1.3, ls="--")                 # its last two years are inferred (said in the note)
            last = mt.index.max()
            ax.text(last + 1, mt.max() + 22_000, L["mun_all"], fontsize=8.5, va="bottom", ha="right")
            ax.text(last + 1, ma.iloc[0] - 22_000, L["mun_au"], fontsize=8.5, va="top", ha="right")
            for k, (ref, col) in enumerate(zip(MID, (YELLOW, VIOLET))):   # the same counts as a percentage of each band's midpoint
                x = 1.0 + 0.095 * k
                sec = ax.secondary_yaxis(x, functions=(lambda v, r=ref: 100 * v / r, lambda q, r=ref: q * r / 100))
                sec.set_yticks(range(0, 121, 20))
                sec.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
                sec.tick_params(labelsize=8.5, length=3, color=col, pad=2)
                sec.spines["right"].set_visible(True); sec.spines["right"].set_color(col); sec.spines["right"].set_linewidth(2.2)
                sec.spines["right"].set_bounds(0, 120)
                ax.text(x + 0.004, 1.035, L["pct"][k], transform=ax.transAxes, fontsize=7.5, color=MUTED, ha="left", va="bottom")
                ax.plot([0.72, 1.0], [ref, ref], transform=ax.get_yaxis_transform(), color=col, lw=1.1, ls=(0, (5, 3)), zorder=1)
            ax.text(1985, 420_000, history.typo(L["gap_limits"], lang), fontsize=8, color=MUTED, ha="center", va="center")
        for x in TICKS:
            ax.plot([x], [0], marker="|", ms=14, color=INK, mew=1.4, clip_on=False, zorder=5)
        if limits:
            ax.text(1899.2, 990_000, history.typo(L["ticks"], lang), fontsize=8, va="top")
        else:
            ax.text(1899.2, 1_070_000, history.typo(L["dates"], lang), fontsize=8, va="top")
        ax.text(*((1957, 30_000) if limits else (1951, 60_000)), L["city"], fontsize=8.5, color=INK, ha="left")
        if not limits:
            ax.text(1948, 250_000, L["island"], fontsize=8.5, ha="right", va="top")
            ax.text(1970, 500_000, history.typo(L["gap"], lang), fontsize=8, color=MUTED, ha="center", va="center")
            ax.text(1984, 650_000, L["regie"], fontsize=8, color=MUTED, ha="center", va="top")
            ax.text(1993, 700_000, L["four"], fontsize=8, color=MUTED, ha="center", va="top")
            ax.text(2011, 1_015_000, L["saaq"], fontsize=8.5, ha="center")
        ax.set_xlim(1897, 2030 if limits else 2026); ax.set_ylim(0, 1_480_000 if limits else 1_080_000)
        ax.set_xticks(range(1900, 2021, 10)); thousands(ax, lang)
        if not limits:                                                  # no enlargement on the figure with the limits
            ins = ax.inset_axes([0.052, 0.36, 0.30, 0.29])
            draw(ins, 3)
            ins.set_xlim(1898, 1926); ins.set_ylim(0, 42_000); ins.set_xticks([1900, 1907, 1915, 1924]); ins.tick_params(labelsize=7.5)
            ins.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: num(v, lang)))
            ins.set_title(L["inset"], fontsize=8, loc="left", color=MUTED)
            for x in TICKS:
                ins.plot([x], [0], marker="|", ms=9, color=INK, mew=1.2, clip_on=False, zorder=5)
        if limits:   # the sources of this figure are the open data and the 2023-2024 release: nothing of file 03.06.35334 is drawn
            history.finish(fig_lib, fig, HERE, "long_record_with_limits", lang, L["title_limits"], L["sub_limits"],
                           [L["note_limits"], L["note_pct"]] + L["note_city"] + L["note"][2:], fig_lib.SRC, right=0.845)
        else:
            history.finish(fig_lib, fig, HERE, "long_record", lang, L["title"], L["sub"], L["note"], SRC_PUBLISHED)
print(d.groupby("series").agg(first=("year", "min"), last=("year", "max"), n=("year", "size")).to_string())
print("parking band", park, "traffic band", drive, "central", central)
