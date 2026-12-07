"""Stage 13: the historical series (the island of Montréal from 1980, per 1,000 residents from 1986, and the long
record from 1899). The tables derived/tables/history_*.csv and history_tests_island.txt were assembled from published
sources read on the page; those sources are named, with table and page, in history/README.md and are not in this
repository. Nothing here reads a source file: this module loads the tables, reads the figures of the match tests
from the tests file, checks the tables against the repository's own tables wherever the two overlap, and holds the
helpers the three figure scripts share (island-series, per-1000-residents, long-record).

The island is the SAAQ's administrative region 06; it is never the municipality of Montréal (code 66023).

Run:  ~/.venvs/omd/bin/python scripts/history.py      (the checks; prints what was compared)
"""
import math
import re
import textwrap

import pandas as pd

import paths

T = paths.TABLES
MUNICIPALITY, MONT_ROYAL = "66023", "66072"


def island():
    """The island (region 06) by year, 1980-2025, with the municipality from 2011; source and status per year."""
    d = pd.read_csv(T / "history_island_series.csv").set_index("year")
    for c in d.columns[:-2]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


def per_1000(kind="all"):
    """Island, vehicles per 1,000 residents: kind 'all' (all ages, 1986-2025) or '14' (aged 14 and over, 1996-2025)."""
    name = "history_island_per_1000.csv" if kind == "all" else "history_island_per_1000_aged_14_and_over.csv"
    return pd.read_csv(T / name).set_index("year")


def municipality_per_1000():
    return pd.read_csv(T / "history_municipality_per_1000.csv").set_index("year")


def long_record():
    return pd.read_csv(T / "history_long_record.csv")


def segment(d, series, a=None, b=None):
    """One series of the long record as a Series by year."""
    return d[d.series == series].set_index("year").value.sort_index().loc[a:b]


def tests():
    """The figures of the match tests, read from history_tests_island.txt (nothing typed here)."""
    txt = (T / "history_tests_island.txt").read_text(encoding="utf-8")
    t2 = re.findall(r"^\s+(\d{4}): total ([+-]\d+); type AU minus rows [\d+]+ ([+-]\d+) .*?; promenade AU ([+-]\d+)$", txt, re.M)
    t3 = re.findall(r"^\s+(\d{4}): total (\d+) vs (\d+) \([+-][\d.]+ %\); AU every use on the road .*? (\d+) vs (\d+) \([+-][\d.]+ %\); "
                    r"promenade AU alone (\d+) vs (\d+) \([+-][\d.]+ %\)$", txt, re.M)
    pc = lambda a, b: 100 * (int(a) / int(b) - 1)          # the percentages are computed here from the two counts: rounded once
    sc = re.search(r"Statistics Canada 53-219 against the SAAQ's 2003 edition, (\d{4}).*?\n\s+total (\d+) vs .*? (\d+) \(([+-]\d+),", txt)
    assert len(t2) == 10 and len(t3) == 4 and sc, "history_tests_island.txt: layout not recognized"
    up = lambda x: math.ceil(100 * x - 1e-9) / 100          # « within » a figure: rounded up to the second decimal
    return dict(
        same_years=[int(r[0]) for r in t2], same_total=[int(r[1]) for r in t2], same_personal=[int(r[3]) for r in t2],
        autres=[int(r[2]) for r in t2],                               # automobiles the open data class under « autres »
        chain_years=[int(r[0]) for r in t3],
        chain_total_within=up(max(abs(pc(r[1], r[2])) for r in t3)), chain_au_within=up(max(abs(pc(r[3], r[4])) for r in t3)),
        chain_total=sorted(pc(r[1], r[2]) for r in t3), chain_au=sorted(pc(r[3], r[4]) for r in t3),
        chain_personal=sorted(-pc(r[5], r[6]) for r in t3),           # the personal-use class of the earlier edition, % below
        federal_year=int(sc.group(1)), federal_total=int(sc.group(2)), saaq_same_categories=int(sc.group(3)),
        federal_difference=abs(int(sc.group(4))))


def status_number(isl, year, pattern):
    """A figure stated in the status text of a year of the island table (for example the 755 of « (755 in 2000) »)."""
    return int(re.search(pattern, isl.status[year]).group(1))


def mont_royal():
    """All vehicles registered in the town of Mont-Royal by year (vehicles_by_municipality.csv, this repository)."""
    v = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    return v[v.muni_code == MONT_ROYAL].set_index("year").n


def check(verbose=False):
    """The history_ tables against the repository's own tables, wherever both give a figure. Stops on a difference."""
    isl, out = island(), []
    v = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str})
    tm = pd.read_csv(T / "type_by_municipality.csv", dtype={"muni_code": str})
    mun = v[v.muni_code == MUNICIPALITY].set_index("year").n
    assert (isl.municipality_all_vehicles.dropna() == mun.loc[2011:2024]).all()
    out.append("municipality, all vehicles, 2011-2024: equal to vehicles_by_municipality.csv (14 years)")
    mau = tm[(tm.muni_code == MUNICIPALITY) & (tm.vtype == "AU")].set_index("year").n.round()
    assert (isl.municipality_automobiles_light_trucks_every_use.dropna() == mau.loc[2011:2024]).all()
    out.append("municipality, automobiles and light trucks, 2011-2024: equal to type_by_municipality.csv (2023-2024 inferred)")
    iau = tm[tm.muni_code.str.startswith("66") & (tm.vtype == "AU")].groupby("year").n.sum().round()
    assert (isl.island_automobiles_light_trucks_every_use.loc[2011:2022] == iau.loc[2011:2022]).all()
    out.append("island, automobiles and light trucks, 2011-2022: equal to the sum of the municipalities 66... in type_by_municipality.csv")
    import published_2023_2025 as pub
    pa = pub.series("published_montreal_region_2023_2025.csv", group="all vehicles")["all"]
    pu = pub.series("published_montreal_region_2023_2025.csv", group="automobiles and light trucks")["all"]
    assert (isl.island_all_vehicles.loc[2023:2025] == pa.loc[2023:2025]).all()
    assert (isl.island_automobiles_light_trucks_every_use.loc[2023:2025] == pu.loc[2023:2025]).all()
    out.append("island, all vehicles and automobiles and light trucks, 2023-2025: equal to published_montreal_region_2023_2025.csv")
    for kind, name in (("all", "all ages"), ("14", "aged 14 and over")):
        p = per_1000(kind)
        pairs = {"island_all_vehicles": "all_vehicles_per_1000",
                 "island_automobiles_light_trucks_every_use": "automobiles_light_trucks_every_use_per_1000",
                 "island_automobiles_light_trucks_personal_use": "automobiles_light_trucks_personal_use_per_1000",
                 "island_automobiles_trucks_buses_road_network": "automobiles_trucks_buses_per_1000"}
        n = 0
        for a, b in pairs.items():
            r = (1000 * isl[a] / p.residents_july_1).round(1).reindex(p.index)
            ok = p[b].notna()
            assert (r[ok] == p[b][ok]).all(), (kind, b)
            n += int(ok.sum())
        if kind == "all":                                   # the Régie's years, context only
            for a, b in (("island_all_vehicles", "context_regie_total_per_1000"),
                         ("context_regie_promenade_commercial_transport_de_personnes", "context_regie_three_categories_per_1000")):
                ok = p[b].notna()
                assert ((1000 * isl[a] / p.residents_july_1).round(1).reindex(p.index)[ok] == p[b][ok]).all(), b
                n += int(ok.sum())
        out.append(f"island per 1,000 residents ({name}): {n} rates recomputed from the island's counts and the residents, all equal")
    m = municipality_per_1000()
    for a, b in (("municipality_all_vehicles", "all_vehicles_per_1000"),
                 ("municipality_automobiles_light_trucks_every_use", "automobiles_light_trucks_every_use_per_1000")):
        assert ((1000 * isl[a] / m.residents_july_1).round(1).reindex(m.index) == m[b]).all()
    out.append(f"municipality per 1,000 residents: {2 * len(m)} rates recomputed, all equal")
    lr = long_record()
    c = segment(lr, "circulation")
    assert (c == isl.island_all_vehicles.reindex(c.index)).all() and len(c) == isl.island_all_vehicles.notna().sum()
    f = segment(lr, "fourwheel")
    assert (f == isl.island_automobiles_trucks_buses_road_network.reindex(f.index)).all()
    out.append(f"long record: its {len(c)} years of vehicles in circulation and {len(f)} federal years equal the island table")
    t = tests()
    assert set(t["same_total"]) == {0} and set(t["same_personal"]) == {0}
    assert t["federal_total"] - t["saaq_same_categories"] == -t["federal_difference"]
    assert isl.island_automobiles_trucks_buses_road_network[t["federal_year"]] == t["saaq_same_categories"]
    out.append("tests file: read; the ten years 2011-2020 show no difference on the total and on personal use")
    if verbose:
        print("\n".join(out))
    return out


# ---- helpers shared by the three figure scripts -----------------------------------------------------------------

def typo(text, lang):
    """The file number stays with the word before it. French: the space before a colon, a semicolon or a per cent
    sign and inside guillemets does not break."""
    text = re.sub(r"(file|dossier) (03\.06\.\d{5})", "\\1\u00a0\\2", text)
    if lang != "fr":
        return text
    text = re.sub(r" ([:;%])", "\u00a0\\1", text)
    return text.replace("« ", "«\u00a0").replace(" »", "\u00a0»")


def wrap(paragraphs, lang, width):
    """Paragraphs to lines of at most `width` characters (the note under a figure), one paragraph after the other."""
    return "\n".join(textwrap.fill(typo(p, lang), width=width, break_long_words=False, break_on_hyphens=False) for p in paragraphs)


def finish(fig_lib, fig, here, stem, lang, title, subtitle, paragraphs, src, width=205, pad=0.085, right=0.97):
    """fig_lib.finish with the note wrapped here (so that no line reaches the edge) and the bottom margin set from the
    number of lines. `src` is one of fig_lib's source dictionaries."""
    note, source = wrap(paragraphs, lang, width), wrap([src[lang]], lang, width)
    lines = note.count("\n") + source.count("\n") + 2
    bottom = pad + lines * (7.5 * 1.22 / 72) / fig.get_figheight()
    fig_lib.finish(fig, here, stem, lang, typo(title, lang), typo(subtitle, lang), note, bottom=bottom, src={lang: source}, right=right)


if __name__ == "__main__":
    check(verbose=True)
    t = tests()
    print({k: v for k, v in t.items()})
