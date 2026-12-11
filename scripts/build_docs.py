"""Slide deck (beamer 16:9, English) and written note from derived/tables/ and derived/figures/. DRAFT banner until --final.
Every number on a slide or in the note is read from a table at build time.
Since the revision of December 6, 2026 the figures for Québec for 2023-2025 are the SAAQ's published counts
(published_2023_2025.py); the inferred figures of 2023-2024 remain for the municipalities and the postal areas, and
for Québec only in the comparison table (inference_vs_published.csv). Run published_2023_2025.py and the figure
scripts electric, automobile-fuel, snowmobiles-mopeds and growth-by-city before this one.
The same revision adds the historical series (scripts/history.py, tables history_*): the island of Montréal from 1980,
the same per 1,000 residents, and the long record from 1899; run the figure scripts island-series, per-1000-residents
and long-record before this one. The island (the SAAQ's region 06) is never the municipality of Montréal.
Since the revision of December 9, 2026: Laval, and the island of Montréal and Laval (scripts/history_laval.py, tables
history_laval_*, history_two_islands_values_by_year): the figures found for Laval and the values shown each year in the
two videos, where the years with no count are filled by a model (an interpolated value is a model, not a count and
never a forecast). Run scripts/history_laval.py and the figure script laval-and-two-islands before this one.
Since December 11, 2026: one more slide after the two of Laval, the 82 municipalities of the Communauté métropolitaine de
Montréal (scripts/history_region.py, which reads and checks the two tables of video-cars-in-greater-montreal-1899-2025/;
figure script region-82). Nothing is added to the note. Run the figure script region-82 before this one.
Run:  ~/.venvs/omd/bin/python scripts/build_docs.py [--final]   ->  docs/vehicle_registrations_deck_en.pdf, docs/vehicle_registrations_note_en.pdf
"""
import datetime
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

import history as hist
import history_laval as hl
import history_region as hreg
import paths
import published_2023_2025 as pub

FINAL = "--final" in sys.argv
DOCS = paths.REPO / "docs"
FIG = Path("..") / "derived" / "figures"        # as written into the .tex files: relative to docs/, where pdflatex runs
T = paths.TABLES
now = datetime.datetime.now(ZoneInfo("America/Toronto"))
TAG = now.strftime("v%Y-%m-%d-%H-%M-%S")
n = lambda x, d=0: f"{x:,.{d}f}".replace(",", "{,}")
p = lambda x, d=1: f"{x:.{d}f}".replace("-", "$-$")

ing = pd.read_csv(T / "ingest_summary.csv").set_index("year")
cov = pd.read_csv(T / "vocabulary_coverage.csv")
lvl = cov.groupby(["year", "level"]).pct.sum()
exact = cov[(cov.make_rule == "exact") & (cov.model_rule == "exact")].set_index("year").pct
mm = pd.read_csv(T / "municipality_match.csv")
mm_s = 100 * mm.groupby("status").n_2024.sum() / mm.n_2024.sum()
h = pd.read_csv(T / "holdout_summary.csv")
au = h[(h.target == "vtype") & (h.value == "AU")]
aum, auq = au[au.scope == "Montréal"].pct_error, au[au.scope == "Québec"].pct_error
fq = h[(h.target == "fuel") & (h.scope == "Québec")]
fr = lambda v, lead: (fq[(fq.value == v) & (fq.lead == lead)].pct_error.min(), fq[(fq.value == v) & (fq.lead == lead)].pct_error.max())
hm = pd.read_csv(T / "holdout_municipal.csv"); hm = hm[(hm.year == 2022) & (hm.lead == 1)].set_index("vehicles_registered")
t = pd.read_csv(T / "type_by_municipality.csv", dtype={"muni_code": str}); m = t[t.muni_code == "66023"]
allv = m.groupby("year").n.sum(); mau = m[m.vtype == "AU"].set_index("year").n
age = pd.read_csv(T / "age_bands_montreal.csv").set_index("year")
v = pd.read_csv(T / "fsa_vehicles_census.csv"); v24 = v[v.year == 2024].set_index("fsa")
isl = v24[v24.index.str.startswith("H") & (v24.households >= 1000)]
rank = isl.au_per_household.rank()
il = pd.read_csv(T / "inference_levels.csv"); il = il[il.target == "vtype"].set_index(["year", "level"]).pct
moved = pd.read_csv(T / "vocabulary_codes_reassigned.csv")

rc = pd.read_csv(T / "reproduction_checks.csv")
ma = pd.read_csv(T / "mass_automobiles.csv"); mam = ma[ma.scope == "Montréal"].set_index("year")
mt = pd.read_csv(T / "mass_fourth_power_by_type_montreal.csv"); mt22 = mt[mt.year == 2022].set_index("vtype")
bus = mt[mt.vtype == "AB"].set_index("year").vehicles
cs = pd.read_csv(T / "cohort_survival.csv"); csq = cs[cs.scope == "Québec"].pivot(index="age", columns="period", values="pct_still_registered")
PER = list(csq.columns); half = {c: int(csq.index[(csq[c] <= 50).values.argmax()]) for c in PER}
va = pd.read_csv(T / "vehicle_age_summary.csv"); vam = va[va.scope == "Montréal"].set_index("year")
vl = pd.read_csv(T / "vehicles_per_licence.csv"); vli = vl[vl.scope.str.startswith("Island")].set_index("year"); vlq = vl[vl.scope == "Québec"].set_index("year")
la = pd.read_csv(T / "licence_holders_by_age.csv"); la = la[la.scope.str.startswith("Island")]
lag = la.assign(g=la.age_band.map({"16-19": "y", "20-24": "y", "65 ans ou plus": "o"})).dropna(subset=["g"]).pivot_table(index="year", columns="g", values="car_licence_holders", aggfunc="sum")
sc = pd.read_csv(T / "trend_scenario.csv").set_index("year"); per_year = round((sc.trend_2011_2021[2035] - sc.trend_2011_2021[2011]) / 24)
st = pd.read_csv(T / "storage_equivalents.csv").set_index("case")
pr = pd.read_csv(T / "vehicles_per_1000_residents.csv").set_index("year")
gc = pd.read_csv(T / "growth_by_city.csv").set_index("place")
ev = pd.read_csv(T / "electrified_by_year.csv"); evq = ev[ev.scope == "Québec"].pivot(index="year", columns="fuel", values="vehicles"); evm = ev[ev.scope == "Montréal"].pivot(index="year", columns="fuel", values="vehicles")
af = pd.read_csv(T / "automobile_fuel_by_year.csv"); afq = af[af.scope == "Québec"].pivot(index="year", columns="fuel", values="vehicles"); afm = af[af.scope == "Montréal"].pivot(index="year", columns="fuel", values="vehicles")
hbk = pd.read_csv(T / "holdout_backward.csv"); hbk = hbk[hbk.scope == "Québec"]
sg = lambda v: ("$+$" if v >= 0 else "$-$") + n(abs(v))
br = lambda f: ("$+$" if hbk[hbk.fuel == f].pct_error.min() > 0 else "") + p(hbk[hbk.fuel == f].pct_error.min(), 0) + r"~\% to " + ("$+$" if hbk[hbk.fuel == f].pct_error.max() >= 0 else "") + p(hbk[hbk.fuel == f].pct_error.max(), 0) + r"~\%"
sb = pd.read_csv(T / "street_space_bounds.csv").set_index("quantity").value
fa = pd.read_csv(T / "fsa_vehicle_age.csv").set_index("fsa")
fc = pd.read_csv(T / "fsa_census_comparison.csv").set_index("fsa"); fc = fc[fc.households >= 1000]
qt = pd.read_csv(T / "type_by_year_quebec.csv")
enc = pd.read_csv(T / "vehicles_by_municipality.csv", dtype={"muni_code": str}); enc = enc[enc.muni_code.isin(["66062", "66047", "66058", "66032"])].groupby("year").n.sum()

# The SAAQ's published counts of 2023-2025 (tables released under the access Act to another requester, file 03.06.35334):
# Québec and the Montréal region (06, the island). Nothing is published for a municipality or a postal area.
QC, ISL, AUG, ALLV = "Québec", "Island of Montréal (region 06)", "automobiles and light trucks", "all vehicles"
FIVE = ["E", "D", "H", "W", "L"]
pqa, pqu = pub.series("published_quebec_2023_2025.csv", group=ALLV), pub.series("published_quebec_2023_2025.csv", group=AUG)
pia, piu = pub.series("published_montreal_region_2023_2025.csv", group=ALLV), pub.series("published_montreal_region_2023_2025.csv", group=AUG)
pmn, pcy = pub.series("published_quebec_2023_2025.csv", group="snowmobiles")["all"], pub.series("published_quebec_2023_2025.csv", group="mopeds")["all"]
cmpt = pub.comparison().set_index(["scope", "quantity", "footing", "year"])          # the % recomputed from the two counts
cd = lambda scope, q, foot, y: float(cmpt.loc[(scope, q, foot, y), "difference_pct"])          # inferred against published, in %
sp = lambda x, d=1: ("$+$" if x >= 0 else "$-$") + f"{abs(x):.{d}f}"
ab = lambda x, d=1: f"{abs(x):.{d}f}"
# Québec, automobiles and light trucks by fuel: the published counts replace the inferred ones of 2023-2024, and 2025 is added
afq = pd.concat([afq[FIVE].loc[:2022], pqu[FIVE].astype(float)])
# electrified_by_year.csv and growth_by_city.csv are written by their figure scripts: stop if they were not rerun
assert all(evq[f][y] == pqa[f][y] for f in ("L", "W", "H") for y in (2023, 2024, 2025)), "run derived/figures/electric/electric.py first"
assert gc.vehicles_2024["All of Québec"] == pqu["all"][2024], "run derived/figures/growth-by-city/growth_by_city.py first"
assert all(cd(s_, AUG, AUG, y) > 0 and abs(cd(s_, AUG, AUG, y)) <= 0.3 for s_ in (QC, ISL) for y in (2023, 2024))   # « within 0.3 % », « higher »
assert all(cd(QC, f_, foot, y) < 0 for f_ in ("electric", "plug-in hybrid", "hybrid") for foot in (ALLV, AUG) for y in (2023, 2024))   # « low »
assert all(cd(QC, "gasoline", AUG, y) > 0 for y in (2023, 2024)) and all(cd(ISL, "electric", ALLV, y) < 0 for y in (2023, 2024))   # « high », « low »
au_max = max(abs(cd(s_, AUG, AUG, y)) for s_ in (QC, ISL) for y in (2023, 2024))

# The historical series (stage 13, scripts/history.py; sources and tests in history/README.md): the island of Montréal
# (the SAAQ's region 06) from 1980, the same per 1,000 residents, and the long record from 1899. Read from the tables
# history_*; the figures of the tests are read from history_tests_island.txt. The island is never the municipality.
hist.check()
HI, H1, H14, HMU, HL, HT = hist.island(), hist.per_1000("all"), hist.per_1000("14"), hist.municipality_per_1000(), hist.long_record(), hist.tests()
IA, IU, IP, IF = (HI.island_all_vehicles, HI.island_automobiles_light_trucks_every_use, HI.island_automobiles_light_trucks_personal_use,
                  HI.island_automobiles_trucks_buses_road_network)
rg = lambda idx: f"{min(idx)}--{max(idx)}"
Y_REGIE = HI.index[HI.source.str.startswith("Régie")]; Y_FED = HI.index[HI.source.str.startswith("Statistics Canada")]
Y_CHAIN = HI.index[HI.source.str.startswith("SAAQ, Bilan 2003")]; Y_WB = HI.index[HI.source.str.startswith("SAAQ table republished")]
Y_PUB = HI.index[HI.source.str.contains("03.06.35334")]
I0, I1 = int(Y_CHAIN.min()), int(HI.index.max())                      # first and last year of the SAAQ's series for the island
IPEAK = int(IA.idxmax()); assert IPEAK == 2021 == int(IU.idxmax())
P0 = int(IP.first_valid_index())                                      # first year of the personal-use line
OFFNET = hist.status_number(HI, I0, r"\((\d+) in 2000\)")            # restricted and off-network automobiles left out of 1998-1999
assert HT["chain_years"][0] == P0 == int(Y_WB.min()) and HT["federal_year"] == I0
MR = hist.mont_royal()
PW = pd.read_csv(T / "history_prior_work.csv").set_index("year").value        # figures of an earlier article (Bussière 1989), read on the page
_fn = pd.read_csv(T / "mont_royal_fleet_note.csv").set_index(["group", "quantity", "file_year"]).vehicles   # scripts/fleet_note.py
FN = lambda group, quantity, year: int(_fn.loc[(group, quantity, year)])
FN_B3J = "rows with no Québec region, postal area B3J"
RES, RES14 = H1.residents_july_1, H14.residents_july_1
A1, U1, P1 = H1.all_vehicles_per_1000, H1.automobiles_light_trucks_every_use_per_1000, H1.automobiles_light_trucks_personal_use_per_1000
A14, U14, P14 = H14.all_vehicles_per_1000, H14.automobiles_light_trucks_every_use_per_1000, H14.automobiles_light_trucks_personal_use_per_1000
assert int(A1.idxmax()) == IPEAK == int(A14.idxmax())
PP1, PP14 = int(P1.loc[:2020].idxmax()), int(P14.loc[:2020].idxmax())  # the personal-use rate's highest year before 2021
MA_, MU_ = HMU.all_vehicles_per_1000, HMU.automobiles_light_trucks_every_use_per_1000
LC, LI, LT = hist.segment(HL, "city"), hist.segment(HL, "island"), hist.segment(HL, "transactions")
L_THESIS = HL[HL.status.str.contains("thesis")]; L_ADDR = HL[HL.what_is_counted.str.startswith("vehicles by owner's home address")]
L_OFFICE = HL[(HL.series == "city") & HL.what_is_counted.str.startswith("licences issued by issuing office")]
L_PROV = HL[(HL.series == "city") & HL.what_is_counted.str.startswith("registrations as compiled by the province")]
L_ISLYB = HL[(HL.series == "island") & HL.source.str.contains("Annuaire statistique") & ~HL.status.str.contains("thesis")]   # the island's sums of the yearbook's rows, made for this record
L_COUNTY = HL[(HL.series == "island") & ~HL.status.str.contains("thesis") & ~HL.what_is_counted.str.startswith("vehicles by owner") & ~HL.index.isin(L_ISLYB.index)]   # the federal reports' county rows
LCIRC = hist.segment(HL, "circulation")
# The long record's rows read at their primary source on December 7, 2026 (history/README.md): the City's rows of
# 1907-1923 and of 1924-1938 in Québec's Annuaire statistique itself (volumes of 1915 to 1924, then of 1925 to 1939), the
# island's sums of 1932-1938 made from the same yearbook's tables, and the registration figures of 1965-1971 in the
# registrar's own table. The thesis table remains the source of the island's rows of 1915-1931 only.
assert set(L_THESIS.series) == {"island"}
L_YB = HL[(HL.series == "city") & HL.source.str.contains("Annuaire statistique")]         # the City's rows from the yearbook
L_YB1 = L_YB[L_YB.what_is_counted.str.contains("by owners domiciled in the City")]         # the definition printed in the 1915 volume
L_YB2 = L_YB[L_YB.what_is_counted.str.contains("the yearbook's table by city")]            # the later volumes' table by city: no such definition printed
assert len(L_YB1) and len(L_YB2) and len(L_YB1) + len(L_YB2) == len(L_YB) and set(L_YB1.status) == {"Claude"}
assert L_YB2.year.min() == L_YB1.year.max() + 1 and L_PROV.year.min() == L_YB2.year.max() + 1   # the City's segments follow one another: yearbook, yearbook, federal
assert L_YB2.what_is_counted.nunique() == 1 and L_YB2.source.nunique() == 1 and L_YB1.source.nunique() == 1
_vols = lambda d_: re.search(r"volumes of (\d{4}) to (\d{4})", d_.source.iloc[0]).groups()  # a segment's volumes, as the table names them
YB_VOLS1, YB_VOLS2 = _vols(L_YB1), _vols(L_YB2)
assert int(YB_VOLS2[0]) == int(YB_VOLS1[1]) + 1
YB_VOLS = (YB_VOLS1[0], YB_VOLS2[1])                                                        # all the volumes read for the City
_yb = L_YB1.what_is_counted.iloc[0]
YB_TRACTORS = {int(y): int(k) for k, y in re.findall(r"(\d+) in (\d{4})", _yb)}             # farm tractors in the yearbook's totals, by year
YB_THESIS = dict(zip(sorted(YB_TRACTORS), (int(x.replace(",", "")) for x in re.search(r"except ([\d,]+), ([\d,]+) and ([\d,]+) for those three years", _yb).groups())))
assert len(YB_TRACTORS) == 3 and all(LC[y] - YB_TRACTORS[y] == YB_THESIS[y] for y in YB_TRACTORS)   # the thesis's figure is the yearbook's less the tractors
L_REG = HL[(HL.series == "transactions") & HL.source.str.startswith("Ministère des Transports")]   # the registrar's own table by county
L_TFED = HL[(HL.series == "transactions") & ~HL.source.str.startswith("Ministère des Transports")]  # the federal reports' rows
REG_MAIL = int(re.search(r"from (\d{4}) the plates issued by mail are a separate line", L_REG.what_is_counted.iloc[0]).group(1))   # the first year of that separate line
ISL_READDED = re.search(r"the sums of (\d{4}) and (\d{4}) re-added", L_THESIS.what_is_counted.iloc[0]).groups()   # the island's sums re-added on the yearbook's pages
ISL_READDED2 = re.search(r"those of (\d{4}) to (\d{4}) re-added from the readers' figures: equal, except (\d{4}) by one", L_THESIS.what_is_counted.iloc[0]).groups()   # and those re-added from the readers' figures
assert int(ISL_READDED2[0]) == int(ISL_READDED[1]) + 1 and int(ISL_READDED2[1]) == L_THESIS.year.max() and int(ISL_READDED2[0]) <= int(ISL_READDED2[2]) <= int(ISL_READDED2[1])
# The City's rows of 1924-1938 (the yearbook's table by city): the form of the table, the federal reports' figures and how each year was read.
_y2, _s2 = L_YB2.what_is_counted.iloc[0], L_YB2.source.iloc[0]
YB2_PAGES = {int(v): int(pg) for v, pg in re.findall(r"(\d{4}) p\. (\d+)", _s2)}            # volume -> printed page of the table by city
assert sorted(YB2_PAGES) == [y + 1 for y in sorted(L_YB2.year)] and (min(YB2_PAGES), max(YB2_PAGES)) == tuple(map(int, YB_VOLS2))   # the count of a year is in the next year's volume
YB2_KIND = [int(y) for y in re.search(r"\((\d{4}) and (\d{4}): by kind of vehicle", _y2).groups()]   # the years printed by kind of vehicle
YB2_ONE = int(re.search(r"from (\d{4}) one figure a city", _y2).group(1))                   # the first year printed as one figure a city
YB2_TRACTORS = re.search(r"(\d+) farm tractors in (\d{4}) included", _y2).groups()         # farm tractors in the first year's total
YB2_TRAILERS = int(re.search(r"(\d{4}): the volume says trailers are included", _y2).group(1))
assert YB2_KIND == [L_YB2.year.min(), L_YB2.year.min() + 1] and YB2_ONE == YB2_KIND[1] + 1 and int(YB2_TRACTORS[1]) == YB2_KIND[0]
_fed = _y2[_y2.index("The federal reports (53-201, read by eye) print the same figure for"):]
FED_SAME = [int(y) for y in re.search(r"print the same figure for (\d{4})-(\d{4})", _fed).groups()]   # years in which the federal reports print the yearbook's figure
FED_OTHER = {int(y): int(v.replace(",", "")) for v, y in re.findall(r"([\d,]+) \((\d{4})\)", _fed)}     # the federal reports' figure where it is another
assert sorted(FED_OTHER) == sorted(set(L_YB2.year) - set(range(FED_SAME[0], FED_SAME[1] + 1))) and len(FED_OTHER) == 5
assert all(FED_OTHER[y] != LC[y] for y in FED_OTHER) and YB2_TRAILERS in FED_OTHER
YB2_PAGE, YB2_READER = sorted(L_YB2[L_YB2.status == "Claude"].year), sorted(L_YB2[L_YB2.status == "reader"].year)   # read on the page; read by eye by a reader only
assert YB2_PAGE and YB2_READER and len(YB2_PAGE) + len(YB2_READER) == len(L_YB2)
# The island's sums of 1932-1938, from the yearbook's tables of cities, towns and counties.
_iy, _is = L_ISLYB.what_is_counted.iloc[0], L_ISLYB.source.iloc[0]
assert len(L_ISLYB) and L_ISLYB.what_is_counted.nunique() == 1 and set(L_ISLYB.status) == {"Claude"}
assert L_ISLYB.year.min() == L_THESIS.year.max() + 1 and L_ISLYB.year.max() == L_YB2.year.max() and len(L_ISLYB) == L_ISLYB.year.max() - L_ISLYB.year.min() + 1
assert "five cities" in _iy and "towns as printed" in _iy and "rural municipalities of the counties of Hochelaga and Jacques-Cartier" in _iy and "cities, towns and counties: read by Claude" in _iy
assert all(y in YB2_PAGE for y in L_ISLYB.year)                                           # every year of the island's sums: the City's row read on the page too
assert f"{YB2_TRAILERS}: the volume says trailers are included" in _iy
ISLYB_VOLS = re.search(r"\(volumes of (\d{4}) to (\d{4}): pp\.", _is).groups()
assert (int(ISLYB_VOLS[0]), int(ISLYB_VOLS[1])) == (L_ISLYB.year.min() + 1, L_ISLYB.year.max() + 1)
ISL_NONE = list(range(int(L_ISLYB.year.max()) + 1, int(L_COUNTY.year.min())))             # the years with no island figure between the yearbook's sums and the federal rows
assert len(ISL_NONE) == 2 and not set(ISL_NONE) & set(LI.index)
assert set(pd.concat([L_PROV, L_OFFICE, L_ADDR, L_COUNTY]).status) == {"reader"}           # the federal reports' rows: all read by eye by a reader
REG_READER = sorted(L_REG[L_REG.status == "reader"].year)
assert len(REG_READER) == 2 and set(L_REG[L_REG.status != "reader"].status) == {"Claude"}


def runs(years):
    """Years as runs: 1961--1964 and 1972--1976."""
    ys, out = sorted(int(y) for y in years), []
    for y in ys:
        if out and y == out[-1][1] + 1:
            out[-1][1] = y
        else:
            out.append([y, y])
    t = [f"{a}--{b}" if b > a else str(a) for a, b in out]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1]


lst = lambda xs: ", ".join(str(x) for x in xs[:-1]) + " and " + str(xs[-1])

# Laval, and the island of Montréal and Laval (stage 15, scripts/history_laval.py): the figures found for Laval, the
# value used each year and the total of the two as shown in the two videos. Unlike the long record, the years with no
# count are filled by a model. Read from history_laval_series.csv, history_laval_values_by_year.csv,
# history_two_islands_values_by_year.csv; the figures of the tests from history_tests_laval.txt.
hl.check()
LVS, LV, TW, LVT, LSM = hl.series(), hl.values(), hl.two_islands(), hl.tests(), hl.summary()
LK = lambda k: hl.kind(LVS, k)
LA_SAAQ, LA_REGIE, LA_FOUR, LA_JES = LK("saaq_all_vehicles"), LK("regie_all_vehicles"), LK("statcan_road_vehicles_four_wheels"), LK("federal_ile_jesus_row")
LA_SUMY, LA_SUMF = LK("sum_county_of_laval_and_towns_yearbook_rows"), LK("sum_county_of_laval_and_towns_federal_rows")
_lc = LVS[LVS.kind == "federal_county_row"].set_index("year")
LA_OFFICE, LA_RESID = _lc[_lc.note.str.startswith("by issuing office")].value, _lc[_lc.note.str.startswith("by residence")].value
assert len(LA_OFFICE) + len(LA_RESID) == len(_lc)
LA_COUNT = LV.rule == hl.COUNT                                             # the years whose value is a figure as printed
LA_FIRST = int(LA_SUMY.index.min())                                        # the first year with a figure
LA_BEFORE = [y for y in LV.index if y < LA_FIRST]                          # the island's value x Laval's share of the first year
LA_INTERP = [y for y in LV.index if not LA_COUNT[y] and y > LA_FIRST]      # interpolated between counts
LA_COMBINED = [y for y in TW.index if "one row for the two islands" in TW.note[y]]
assert all(not LA_COUNT[y] for y in range(LA_RESID.index.max() + 1, LA_REGIE.index.min()))     # the longest gap: every year a model
assert set(LA_COMBINED) <= set(LA_INTERP) and len(LA_BEFORE) + len(LA_INTERP) == LSM["laval_models"] and int(LA_COUNT.sum()) == LSM["laval_counts"]
assert all("USED FOR THE DOTS ONLY" in LV.rule[y] for y in LA_COMBINED)
LA_TRAILERS = sorted(int(y) for y in LVS[LVS.kind.isin(["sum_county_of_laval_and_towns_federal_rows", "federal_ile_jesus_row"]) & LVS.what_is_counted.str.contains("railers")].year)
_town = lambda k, name, y: int(LVS[(LVS.kind == k) & LVS.unit_as_printed.str.contains(name) & (LVS.year == y)].value.iloc[0])
LA_ODD_Y, LA_ODD_TOWN, LA_ODD_FED, LA_ODD_YB = LVT["towns_other"][0]         # the one town figure that differs between the two publications
assert len(LVT["towns_other"]) == 1 and _town("yearbook_town", LA_ODD_TOWN, LA_ODD_Y) == LA_ODD_YB and _town("federal_town", LA_ODD_TOWN, LA_ODD_Y) == LA_ODD_FED
assert f"{LA_ODD_TOWN} {LA_ODD_YB}" in LVS[(LVS.kind == "sum_county_of_laval_and_towns_yearbook_rows") & (LVS.year == LA_ODD_Y)].what_is_counted.iloc[0]   # the sum uses the yearbook's figure
LA_PLAGE = int(LVS[(LVS.kind == "federal_town") & LVS.unit_as_printed.str.contains("Plage Laval")].year.min())   # the first year a fourth town is printed
LA_YB_READER = LVS[LVS.kind == "yearbook_county_excluding_towns"]
assert LA_YB_READER.how_read.str.contains("reader only").all()
TW_SHOWN = TW.status_shown
TW_NAMED = TW[(TW_SHOWN == "published count") & TW.modelled_part.isin(["Laval", "the island"])]
TW_MIXED, TW_BOTH = TW[TW_SHOWN == "published count and interpolated value"], TW[TW_SHOWN == "interpolated value"]
assert set(TW_NAMED.modelled_part) == {"Laval"} and len(TW_NAMED) == LSM["named"]
TW_MIX_ISL, TW_MIX_LAV = TW_MIXED[TW_MIXED.modelled_part == "the island"], TW_MIXED[TW_MIXED.modelled_part == "Laval"]
assert len(TW_MIX_ISL) + len(TW_MIX_LAV) == len(TW_MIXED) and len(TW_MIX_LAV) == 1
TW_PEAK, TW_LAST = int(TW.total.idxmax()), int(TW.index.max())
assert TW_LAST == I1 == int(LV.index.max()) == 2025                        # nothing after 2025
L_ISL_OFFICE = HL[(HL.series == "island") & HL.what_is_counted.str.startswith("licences issued by issuing office")].year   # the island's rows by issuing office
_sc = LVT["source_change"]
PARK = (sb["parking bound: vehicles at 6.0 m each"], sb["parking bound: vehicles at 5.0 m each"])
DRIVE = (sb["driving bound: vehicles at 8.0 m each"], sb["driving bound: vehicles at 6.0 m each"])
BENCH = [int(Y_REGIE.min()), int(Y_REGIE.max()), int(Y_FED.min()), int(Y_FED.max()), I0, P0, int(Y_WB.max()), int(Y_WB.max()) + 1, IPEAK, 2022, 2023, 2024, I1]
HSRC = (("Régie", "Régie, 1990 (context)"), ("Statistics Canada", "Statistics Canada, 53-219"), ("SAAQ, Bilan 2003", "SAAQ, Bilan 2003"),
        ("SAAQ table republished", "SAAQ table (Ville de Montréal)"), ("SAAQ open data", "SAAQ, open data"), ("SAAQ, tables by region", "SAAQ, tables 03.06.35334"))


def hrow(y):
    src = next(v for k, v in HSRC if HI.source[y].startswith(k))
    cell = lambda v, it=False: "" if pd.isna(v) else (r"\textit{" + n(v) + "}" if it else n(v))
    return f"{y} & {cell(IA[y], HI.source[y].startswith('Régie'))} & {cell(IU[y])} & {cell(IP[y])} & {cell(IF[y])} & {src} \\\\"


def hslide(title, name, stem, items, h=0.62):
    """A slide of the historical series: one chart and at most three bullets."""
    assert len(items) <= 3
    return ("\\begin{frame}{" + title + "}\n\\begin{center}\\includegraphics[height=" + str(h) + "\\textheight]{" + str(FIG / name / (stem + "_en.png"))
            + "}\\end{center}\n\\vspace{-7pt}\\scriptsize\n\\begin{itemize}\\setlength\\itemsep{0pt}\n" + "\n".join("\\item " + i for i in items) + "\n\\end{itemize}\n\\end{frame}\n")


SL_ISLAND = hslide("The island of Montréal, " + rg(HI.index), "island-series", "island_series", [
    "The island (the SAAQ's region 06): " + n(IA[I0]) + " vehicles in " + str(I0) + ", " + n(IA[IPEAK]) + " in " + str(IPEAK) + " and " + n(IA[I1]) + " in " + str(I1)
    + "; automobiles and light trucks of personal use, " + n(IP[P0]) + " in " + str(P0) + " and " + n(IP[I1]) + " in " + str(I1) + ".",
    "The SAAQ's publications give the same series back to " + str(I0) + " (tested). Statistics Canada's " + rg(Y_FED) + " and the Régie's " + rg(Y_REGIE)
    + " count other things and are not joined. Nothing was found for " + str(Y_REGIE.max() + 1) + "--" + str(Y_FED.min() - 1) + ".",
    "The island is not the municipality, which has no published series before " + str(Y_WB.max() + 1) + ". A commercial fleet registered in the town of Mont-Royal is in the island's count of 2021 and 2022."])
SL_PER1000 = hslide("The island per 1{,}000 residents, " + rg(H1.index), "per-1000-residents", "per_1000_residents_all_ages", [
    "Per 1{,}000 residents of the island: " + p(A1[I0]) + " vehicles in " + str(I0) + ", " + p(A1[IPEAK]) + " in " + str(IPEAK) + " and " + p(A1[I1]) + " in " + str(I1)
    + "; automobiles and light trucks of personal use, " + p(P1[P0]) + " in " + str(P0) + " and " + p(P1[I1]) + " in " + str(I1) + ".",
    "A count of registered vehicles over a population estimate, not a measure of use. The estimate falls by " + n(RES[2020] - RES[2021]) + " residents in 2021 and rises by "
    + n(RES[2024] - RES[2022]) + " from 2022 to 2024.",
    "Diamonds: the municipality of Montréal, at the years for which its estimate was read (automobiles and light trucks of 2023--2024 inferred)."])
SL_PER1000_14 = hslide("The island per 1{,}000 residents aged 14 and over, " + rg(H14.index), "per-1000-residents", "per_1000_residents_aged_14_and_over", [
    "Residents aged 14 and over are the denominator of the Institut de la statistique du Québec's own rate of light personal-use vehicles; its estimates by age begin in " + str(H14.index.min()) + ".",
    "All vehicles: " + p(A14[I0]) + " (" + str(I0) + "), " + p(A14[IPEAK]) + " (" + str(IPEAK) + "), " + p(A14[I1]) + " (" + str(I1) + "). Automobiles and light trucks of personal use: "
    + p(P14[P0]) + " (" + str(P0) + "), " + p(P14[PP14]) + " (" + str(PP14) + "), " + p(P14[I1]) + " (" + str(I1) + ").",
    "The same cautions: the rate moves with the population estimate; the estimates of 2022--2024 are revised ones and that of 2025 is provisional."])
SL_LONG = hslide("The long record, 1899--" + str(I1), "long-record", "long_record", [
    "First automobile, November 21, 1899; City licence, May 1, 1904; compulsory provincial register, March 9, 1906. No date is established for the first registered vehicle in Montréal.",
    "The segments count different things (registrations or licences issued; vehicles by owner's address; vehicles in circulation), for territories that changed. None is joined. "
    + str(L_ADDR.year.max() + 1) + "--" + str(LCIRC.index.min() - 1) + ": no count of registered vehicles was found in the sources read.",
    "City of Montréal: " + n(LC[LC.index.min()]) + " vehicles in " + str(LC.index.min()) + " (Québec's \\emph{Annuaire statistique}, by owner's domicile) and " + n(LC[LC.index.max()]) + " in " + str(LC.index.max())
    + ". Island: " + n(IA[IPEAK]) + " in " + str(IPEAK) + ". Municipality: " + n(HI.municipality_all_vehicles.dropna().iloc[-1]) + " in " + str(int(HI.municipality_all_vehicles.dropna().index.max())) + " (not the City's territory of " + str(LC.index.max()) + ")."], h=0.63)
M_LAST = int(HI.municipality_all_vehicles.dropna().index.max())        # last year of the municipality's lines
MID = (sum(PARK) / 2, sum(DRIVE) / 2)                                  # the midpoint of each band: the 100 % of the figure's right-hand scales
MSH = lambda col, k: p(100 * HI[col][M_LAST] / MID[k], 0)             # a municipal count of the last year as a percentage of a midpoint
SL_LIMITS = hslide("The City and the municipality against two hypothetical limits, 1899--" + str(M_LAST), "long-record", "long_record_with_limits", [
    "The bands are hypothetical limits for the municipality of Montréal on today's streets: " + p(PARK[0] / 1e6, 2) + " to " + p(PARK[1] / 1e6, 2)
    + " million vehicles parked at the curb, " + p(DRIVE[0] / 1e6, 2) + " to " + p(DRIVE[1] / 1e6, 2) + " million in the travel lanes. The scales at the right give the counts as a percentage of each band's midpoint: in " + str(M_LAST) + " the municipality's vehicles are " + MSH("municipality_all_vehicles", 0) + "~\\% and " + MSH("municipality_all_vehicles", 1) + "~\\% of them.",
    "The lines are the City of Montréal as it then was (to " + str(LC.index.max()) + ") and the municipality (from " + str(Y_WB.max() + 1) + "): not the same territory, and no count was found for either in between. The island is not drawn: the bands are the municipality's. Vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured here.",
    "They are never measurements of parking or of congestion: off-street parking is in neither, the fleet is never all on the road, and vehicles from outside are not counted."], h=0.63)

SL_LAVAL = hslide("Laval, " + rg(LV.index) + ": the figures found and the value used each year", "laval-and-two-islands", "laval_values", [
    "Unlike the long record, the gaps are filled here: the thin line is the value shown each year in the video of the island of Montréal and Laval. "
    "Dashed (" + str(LSM["laval_models"]) + " of " + str(len(LV)) + " years): no count was found in the sources read and the value is a model, not a count and never a forecast.",
    "The SAAQ's region of Laval (13): " + n(LA_SAAQ[LA_SAAQ.index.min()]) + " vehicles in " + str(LA_SAAQ.index.min()) + ", " + n(LA_SAAQ[2011]) + " in 2011 and " + n(LA_SAAQ[TW_LAST]) + " in " + str(TW_LAST)
    + " (one tested series). Earlier figures are of other kinds, for the units the sources print: the Régie's region (" + rg(LA_REGIE.index) + "), the county of Laval ("
    + runs(list(LA_OFFICE.index) + list(LA_RESID.index)) + "), the row « Ile-Jésus » (" + runs(LA_JES.index) + ") and sums of the county and of towns printed apart (" + str(LA_FIRST) + "--" + str(LA_SUMF.index.max()) + ").",
    "The rows of " + runs(LA_OFFICE.index) + " are licences by issuing office. That the county of Laval was Île Jésus, and that the towns added to it were on it, rests on no document read."], h=0.60)
SL_TWO = hslide("The island of Montréal and Laval, " + rg(TW.index) + ": the values shown each year", "laval-and-two-islands", "two_islands_values", [
    "The island of Montréal and Laval together: " + n(TW.total[TW_PEAK]) + " vehicles in " + str(TW_PEAK) + ", the highest value, and " + n(TW.total[TW_LAST]) + " in " + str(TW_LAST)
    + " (" + n(TW.island[TW_LAST]) + " and " + n(TW.laval[TW_LAST]) + ").",
    str(TW_SHOWN.eq("published count").sum()) + " of " + str(len(TW)) + " years are published counts (in " + str(len(TW_NAMED)) + " of them Laval's part is a model, under 5~\\% of the total); in "
    + str(len(TW_MIXED)) + " years one part is a count and the other a model; in " + str(len(TW_BOTH)) + " years (" + runs(TW_BOTH.index) + ") both are models. An interpolated value is a model, not a count and never a forecast.",
    "The counts are of several kinds and are not one series. In " + runs(LA_COMBINED) + " the federal reports print one row for the two islands: the total is that row, and its split is a model."], h=0.60)

# The 82 municipalities of the Communauté métropolitaine de Montréal (stage 16, scripts/history_region.py): the island of
# Montréal, Laval and « the ring » (the 65 others), as shown each year in the video « Cars in Greater Montréal »; read from
# the two tables of video-cars-in-greater-montreal-1899-2025/ (its method page: README.md, sections 2 and 10).
hreg.check()
RG_D, RG_R, RG_S = hreg.region(), hreg.ring(), hreg.summary()
RG_CY = RG_S["ring_years"][hreg.COUNT]                                     # the ring counted: 2011-2024
RG_EST, RG_MOD = RG_S["ring_years"][hreg.EST], RG_S["ring_years"][hreg.MOD]
RG_SOLID = RG_S["shown_years"]["published count"]
RG_UP = RG_R.upper_end.dropna()
RG_PEAK, RG_LAST = RG_S["counted_peak"], RG_S["last"]
assert RG_LAST == TW_LAST == 2025 and RG_SOLID == RG_CY and RG_EST[-1] == RG_LAST            # nothing after 2025; the total is a count exactly when the ring is
RG_PAGE = "video-cars-in-greater-montreal-1899-2025/README.md"
SL_REGION = hslide("Greater Montréal, " + rg(RG_D.index) + ": the values shown each year", "region-82", "region_82_by_part", [
    "The 82 municipalities of the Communauté métropolitaine de Montréal: the island of Montréal, Laval and the 65 others («~the ring~»). Together " + n(RG_D.total[RG_CY[0]])
    + " vehicles in " + str(RG_CY[0]) + ", " + n(RG_D.total[RG_PEAK]) + " in " + str(RG_PEAK) + " (the largest total counted) and " + n(RG_D.total[RG_LAST]) + " in " + str(RG_LAST) + ".",
    "Outside the island and Laval the municipalities are counted only in " + rg(RG_CY) + ". Earlier, the ring is an estimate from old counties or regions multiplied by a later share ("
    + str(len(RG_EST) - 1) + " years) or is interpolated or scaled (" + str(len(RG_MOD)) + " years); " + str(RG_LAST) + " is an estimate. Dotted: its upper end, to " + str(int(RG_UP.index.max())) + ".",
    "Solid: a published count (the total: " + rg(RG_SOLID) + "); long dashes: an estimate; short dashes: a model, not a count and never a forecast. The counts are of several kinds and are not one series. "
    "Rules and limits: \\href{https://github.com/OpenMobilityData/Quebec-vehicle-registrations/blob/main/" + RG_PAGE + "}{\\texttt{" + RG_PAGE + "}}."], h=0.58)


def cmprow(label, scope, q, foot):
    r = [cmpt.loc[(scope, q, foot, y)] for y in (2023, 2024)]
    return label + " & " + " & ".join(f"{n(x.published)} & {n(x.inferred)} & {sp(x.difference_pct, 2 if abs(x.difference_pct) < 1 else 1)}" for x in r) + r" \\"


CMPROWS = [("Québec: automobiles and light trucks", QC, AUG, AUG),
           ("Québec: electric, all vehicle types", QC, "electric", ALLV),
           ("Québec: plug-in hybrid, all vehicle types", QC, "plug-in hybrid", ALLV),
           ("Québec: hybrid, all vehicle types", QC, "hybrid", ALLV),
           ("Québec: gasoline, automobiles and light trucks", QC, "gasoline", AUG),
           ("Québec: diesel, automobiles and light trucks", QC, "diesel", AUG),
           ("Québec: electric, automobiles and light trucks", QC, "electric", AUG),
           ("Québec: snowmobiles", QC, "snowmobiles", "snowmobiles"),
           ("Québec: mopeds", QC, "mopeds", "mopeds"),
           ("Island of Montréal (region 06): automobiles and light trucks", ISL, AUG, AUG),
           ("Island of Montréal (region 06): electric, all vehicle types", ISL, "electric", ALLV)]
DECKLAB = {"Québec: automobiles and light trucks": "\\quad Automobiles and light trucks", "Québec: electric, all vehicle types": "\\quad Electric, all vehicle types",
           "Québec: plug-in hybrid, all vehicle types": "\\quad Plug-in hybrid, all vehicle types", "Québec: hybrid, all vehicle types": "\\quad Hybrid, all vehicle types",
           "Québec: gasoline, automobiles and light trucks": "\\quad Gasoline, automobiles and light trucks", "Québec: diesel, automobiles and light trucks": "\\quad Diesel, automobiles and light trucks",
           "Québec: electric, automobiles and light trucks": "\\quad Electric, automobiles and light trucks",
           "Québec: snowmobiles": "\\quad Snowmobiles", "Québec: mopeds": "\\quad Mopeds",
           "Island of Montréal (region 06): automobiles and light trucks": "\\quad Automobiles and light trucks", "Island of Montréal (region 06): electric, all vehicle types": "\\quad Electric, all vehicle types"}
CMPHEAD = r"""\toprule
 & \multicolumn{3}{c}{December 31, 2023} & \multicolumn{3}{c}{December 31, 2024} \\\cmidrule(lr){2-4}\cmidrule(lr){5-7}
 & Published & Inferred & \% & Published & Inferred & \% \\\midrule
"""


def fsarow(f):
    r = v24.loc[f]
    return f"{f} & {n(r.automobiles_light_trucks_inferred)} & {n(r.households)} & {p(r.au_per_household, 2)} & {p(r.pct_commute_car_driver)} & {int(rank[f])} of {len(isl)} \\\\"

BANNER = "" if FINAL else r"\setbeamertemplate{footline}{\hfill{\tiny\textcolor{red!70!black}{DRAFT for the author\textquoteright{}s review, " + TAG + r"}\quad\insertframenumber}\hspace{1em}\vspace{0.4em}}"
fig = lambda name, stem, w=0.98: rf"\begin{{center}}\includegraphics[width={w}\linewidth,height=0.80\textheight,keepaspectratio]{{{FIG / name / (stem + '_en.png')}}}\end{{center}}"

DECK = r"""\documentclass[aspectratio=169,10pt]{beamer}\usetheme{default}\usecolortheme{seahorse}\setbeamertemplate{navigation symbols}{}\setbeamertemplate{footline}[frame number]
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{helvet}\usepackage{booktabs,amsmath}
\setbeamersize{text margin left=0.7cm,text margin right=0.7cm}\setbeamerfont{frametitle}{size=\large,series=\bfseries}
""" + BANNER + r"""
\title{Vehicle registrations in Québec, 2011--2024}
\subtitle{Joining the SAAQ's open data with the files released under the access Act,\\ with the SAAQ's published tables for 2023--2025 and the historical record for Montréal}
\author{Rick Hoge, PhD}\date{""" + ("" if FINAL else r"Draft, ") + now.strftime("%B %-d, %Y") + r""" \quad {\footnotesize """ + TAG + r"""}}
\begin{document}
\begin{frame}\titlepage\end{frame}

\begin{frame}{Overview: the municipality of Montréal, 2011--2024}
""" + fig("montreal-automobiles", "montreal_automobiles") + r"""
\end{frame}

\begin{frame}{Two files of one row per vehicle, and the SAAQ's tables for 2023--2025}
\footnotesize
\begin{tabular}{@{}p{1.6cm}p{5.6cm}p{6.3cm}@{}}\toprule
Years & Source & Columns \\\midrule
2011--2022 & SAAQ open data, « Véhicules en circulation » (CC BY 4.0), files as revised by the SAAQ on December 18, 2023 & class, type, make, model, model year, net mass, cylinders, displacement, axles, colour, fuel (from 2017), region, MRC, municipality code \\[3pt]
2023--2024 & Files released by the SAAQ under the access Act, file 03.06.34729 (decision of September 17, 2025) & year, make, model, model year, municipality name, region, first three characters of the postal code (FSA) \\[3pt]
2023--2025 & Tables released by the SAAQ under the access Act to another requester, file 03.06.35334 (July 20, 2026) & counts, not rows: vehicles in circulation on December 31 by administrative region, type of use, type of vehicle and fuel; no municipality, no FSA \\\bottomrule
\end{tabular}
\medskip
\begin{itemize}\setlength\itemsep{2pt}
\item Rows: """ + n(ing.n_rows[2011]) + r""" in 2011, """ + n(ing.n_rows[2022]) + r""" in 2022, """ + n(ing.n_rows[2023]) + r""" in 2023, """ + n(ing.n_rows[2024]) + r""" in 2024.
\item The SAAQ's tables are the same series: """ + n(pqa["all"][2023]) + r""" vehicles in Québec in 2023 (the number of rows of the released file), """ + n(pqa["all"][2024]) + r""" in 2024 (""" + n(pqa["all"][2024] - ing.n_rows[2024]) + r""" more than the file), """ + n(pqa["all"][2025]) + r""" in 2025.
\item The portal holds no year after 2022. Its note: « Les données ont été révisées pour respecter les nouvelles dispositions de la loi 25 ».
\item The decision on file 03.06.34729 withheld the other columns under section 53 of the Act.
\end{itemize}
\end{frame}

\begin{frame}{What the two sources share, and what is published for 2023--2025}
\begin{itemize}\setlength\itemsep{6pt}
\item \textbf{Shared by the two files:} make, model, model year, and the municipality.
\item \textbf{Only in 2011--2022:} class, type, fuel, net mass.
\item \textbf{Québec and its regions, 2023--2025:} type of use, type and fuel are the SAAQ's \textbf{published} counts (file 03.06.35334).
\item \textbf{Municipalities and FSAs, 2023--2024:} nothing is published. A type or fuel figure is \textbf{inferred}, and is labelled so wherever it appears.
\item \textbf{Only in 2023--2024:} the FSA. A figure by FSA exists for two years only.
\item \textbf{Never inferred:} the class (personal or commercial use). It describes the use made of a vehicle, not the vehicle, so make, model and model year do not settle it.
\end{itemize}
\end{frame}

\begin{frame}{Step 1: one vocabulary of makes and models}
\begin{itemize}\setlength\itemsep{5pt}
\item The open data write makes and models as codes of at most five characters (TOYOT, COROL). The release mixes those with full names, other abbreviations and misspellings: more than 7{,}000 make strings against 418 codes.
\item As released, """ + p(exact[2023]) + r"""~\% of the 2023 vehicles and """ + p(exact[2024]) + r"""~\% of the 2024 vehicles carry a make and model in the open data's own main spelling.
\item Stated rules (first five characters, punctuation, two short alias tables, unambiguous prefixes, trim suffixes) bring this to """ + p(lvl[(2023, "make and model")]) + r"""~\% and """ + p(lvl[(2024, "make and model")]) + r"""~\%. A further """ + p(lvl[(2023, "make only")]) + r"""~\% and """ + p(lvl[(2024, "make only")]) + r"""~\% resolve to the make only; """ + p(lvl[(2023, "unresolved")]) + r"""~\% and """ + p(lvl[(2024, "unresolved")]) + r"""~\% stay unresolved. Nothing is matched by similarity.
\item Some codes mean other vehicles in the release than in the open data (DODGE CARAV, merged into GRAND by the curators). They are detected from vehicles of model year 2021 or earlier, whose number per code cannot grow after 2022; """ + str(len(moved)) + r""" codes (""" + n(moved.vehicles_2023.sum()) + r""" vehicles in 2023) are reassigned by model-year profile.
\item Municipality names are linked to the codes of 2011--2022 for """ + p(mm_s["matched"]) + r"""~\% of the 2024 vehicles (ISQ geographic codes, July 31, 2025).
\end{itemize}
\end{frame}

\begin{frame}{Step 2: type and fuel as expected counts}
\begin{itemize}\setlength\itemsep{5pt}
\item The open data of 2020--2022 give, for each make, model and model year, how many vehicles are of each type and each fuel.
\item A vehicle of 2023--2024 is not given one value. It contributes to each value in the proportions observed for its key.
\item The key is the most specific one found: make, model and model year (""" + p(il[(2023, 1)]) + r"""~\% of the 2023 vehicles, """ + p(il[(2024, 1)]) + r"""~\% of 2024); then make and model on recent model years (""" + p(il[(2023, 2)]) + r"""~\%, """ + p(il[(2024, 2)]) + r"""~\%); then make and model, make and model year, make.
\item Vehicles matching no key stay unassigned: """ + p(il[(2023, 6)]) + r"""~\% in 2023, """ + p(il[(2024, 6)]) + r"""~\% in 2024.
\item \textbf{The method is tested where the answer is known:} each published year is reduced to the release's seven columns, inferred from earlier years, and compared with what the SAAQ published.
\end{itemize}
\end{frame}

\begin{frame}{The test on published years: vehicle type}
""" + fig("holdout-error", "holdout_error") + r"""
\end{frame}

\begin{frame}{The test on published years: what it shows}
\small
\begin{tabular}{@{}lr@{}}\toprule
Quantity inferred & Difference from the published count \\\midrule
Automobiles and light trucks, Montréal (""" + str(len(aum)) + r""" tests) & $+$""" + p(aum.min(), 2) + r"""~\% to $+$""" + p(aum.max(), 2) + r"""~\% \\
Automobiles and light trucks, Québec & """ + p(auq.min(), 2) + r"""~\% to $+$""" + p(auq.max(), 2) + r"""~\% \\
Same, by municipality, 2022: under 1{,}000 vehicles & median """ + p(hm.loc["under 1,000", "median_abs_pct_error"], 2) + r"""~\% \\
Same, by municipality, 2022: 10{,}000 to 99{,}999 & median """ + p(hm.loc["10,000-99,999", "median_abs_pct_error"], 2) + r"""~\% \\\midrule
Gasoline, Québec, one year ahead & """ + p(fr("E", 1)[0], 2) + r"""~\% to """ + p(fr("E", 1)[1], 2) + r"""~\% \\
Electric, Québec, one year ahead & """ + p(fr("L", 1)[0]) + r"""~\% to """ + p(fr("L", 1)[1]) + r"""~\% \\
Electric, Québec, two years ahead & """ + p(fr("L", 2)[0]) + r"""~\% to """ + p(fr("L", 2)[1]) + r"""~\% \\
Plug-in hybrid, Québec, one year ahead & """ + p(fr("W", 1)[0]) + r"""~\% to $+$""" + p(fr("W", 1)[1]) + r"""~\% \\\bottomrule
\end{tabular}
\medskip
\begin{itemize}\setlength\itemsep{3pt}
\item Type is recovered to a fraction of one per cent.
\item Electric vehicles are under-counted, because the newest model years are missing from the reference.
\item The test uses the open data's own codes. It does not measure the effect of the release's unedited codes. The next slide sets the inference of 2023--2024, made on those unedited codes, against the SAAQ's published counts.
\end{itemize}
\end{frame}

\begin{frame}{The inference against the SAAQ's published counts, 2023--2024}
\footnotesize
\setlength{\tabcolsep}{5pt}
\begin{tabular}{@{}lrrrrrr@{}}""" + CMPHEAD + r"\multicolumn{7}{@{}l}{\textbf{Québec}} \\" + "\n" + "\n".join(cmprow(DECKLAB[r[0]], *r[1:]) for r in CMPROWS[:7]) + "\n" + r"\midrule\multicolumn{7}{@{}l}{\textbf{Island of Montréal (the SAAQ's region 06)}} \\" + "\n" + "\n".join(cmprow(DECKLAB[r[0]], *r[1:]) for r in CMPROWS[9:]) + r"""
\bottomrule
\end{tabular}

{\scriptsize \%: inferred against published. Published: SAAQ, tables released under the access Act, file 03.06.35334. Island: the municipalities whose code begins with 66.}
\smallskip
\begin{itemize}\setlength\itemsep{2pt}
\item The comparison was made after the published counts were seen. Nothing in the inference was changed.
\item Type within """ + ab(au_max) + r"""~\%. Electric """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low (2023) and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low (2024). Gasoline automobiles """ + ab(cd(QC, "gasoline", AUG, 2023)) + r"""~\% and """ + ab(cd(QC, "gasoline", AUG, 2024)) + r"""~\% high.
\item From here on, Québec's figures for 2023--2025 are the published ones; municipal and FSA figures stay inferred.
\end{itemize}
\end{frame}

\begin{frame}{Result: Montréal, automobiles and light trucks}
\small
\begin{tabular}{@{}lrrrrr@{}}\toprule
Municipality of Montréal & 2011 & 2021 & 2022 & 2023 & 2024 \\\midrule
All vehicles (released) & """ + " & ".join(n(allv[y]) for y in (2011, 2021, 2022, 2023, 2024)) + r""" \\
Automobiles and light trucks & """ + " & ".join(n(mau[y]) for y in (2011, 2021, 2022)) + r""" & \textit{""" + n(mau[2023]) + r"""} & \textit{""" + n(mau[2024]) + r"""} \\\bottomrule
\end{tabular}

{\footnotesize Italic: inferred. Released: SAAQ open data (files of December 18, 2023) to 2022; access release 03.06.34729 for 2023--2024.}
\medskip
\begin{itemize}\setlength\itemsep{4pt}
\item 2011 to 2021: """ + n(mau[2021] - mau[2011]) + r""" more automobiles and light trucks ($+$""" + p(100 * (mau[2021] / mau[2011] - 1)) + r"""~\%).
\item 2022 is lower than 2021 by """ + n(mau[2021] - mau[2022]) + r""" in the published files; all vehicles fall by """ + n(allv[2021] - allv[2022]) + r""" the same year.
\item 2023 and 2024 (inferred) stand """ + n(mau[2023] - mau[2021]) + r""" and """ + n(mau[2024] - mau[2021]) + r""" above 2021; the two years differ by """ + n(abs(mau[2024] - mau[2023])) + r""".
\item Nothing is published for the municipality after 2022. On the island of Montréal (the SAAQ's region 06) the published count of automobiles and light trucks, """ + n(piu["all"][2023]) + r""" in 2023 and """ + n(piu["all"][2024]) + r""" in 2024, is within """ + ab(au_max) + r"""~\% of the count the same inference gives for the island.
\end{itemize}
\end{frame}

""" + SL_ISLAND + "\n" + SL_PER1000 + "\n" + SL_PER1000_14 + "\n" + SL_LONG + "\n" + SL_LIMITS + "\n" + SL_LAVAL + "\n" + SL_TWO + "\n" + SL_REGION + r"""
\begin{frame}{Vehicles by age: nothing inferred}
""" + fig("age-bands", "age_bands") + r"""
\end{frame}

\begin{frame}{Automobiles per household by FSA, 2024}
""" + fig("fsa-households", "fsa_households") + r"""
\end{frame}

\begin{frame}{The FSAs around rue de Terrebonne}
\small
\begin{tabular}{@{}lrrrrr@{}}\toprule
FSA & Automobiles and light & Households, & Per & Commuters who & Rank from the lowest, \\
 & trucks, 2024 (inferred) & 2021 Census & household & drive (\%) & FSAs in H \\\midrule
""" + "\n".join(fsarow(f) for f in ("H4A", "H4B", "H4V", "H3X")) + r"""
\bottomrule
\end{tabular}
\medskip
\begin{itemize}\setlength\itemsep{3pt}
\item Rue de Terrebonne runs through H4A and H4B. The median of the """ + str(len(isl)) + r""" FSAs is """ + p(isl.au_per_household.median(), 2) + r""" per household.
\item The vehicle count includes vehicles owned by businesses. The ratio is an average: it does not say how many households have no vehicle.
\item Households are those of Statistics Canada's 2021 Census profile by FSA; vehicles are of 2024.
\end{itemize}
\end{frame}

\begin{frame}{Median vehicle age by FSA, 2024}
""" + fig("fsa-maps", "fsa_map_age") + r"""
\end{frame}

\begin{frame}{Automobiles per household by FSA, 2024: the map}
""" + fig("fsa-maps", "fsa_map_households") + r"""
\end{frame}

\begin{frame}{How long vehicles stay registered}
""" + fig("cohort-survival", "cohort_survival") + r"""
\end{frame}

\begin{frame}{An older fleet, kept longer}
\begin{itemize}\setlength\itemsep{6pt}
\item Of the automobiles and light trucks registered in Québec at age 3, half are still registered at """ + str(half[PER[0]]) + r""" years in """ + PER[0].replace(" to ", "--") + r""", at """ + str(half[PER[1]]) + r""" years in """ + PER[1].replace(" to ", "--") + r""" and at """ + str(half[PER[2]]) + r""" years in """ + PER[2].replace(" to ", "--") + r""".
\item At 15 years: """ + p(csq[PER[0]][15], 0) + r"""~\%, """ + p(csq[PER[1]][15], 0) + r"""~\% and """ + p(csq[PER[2]][15], 0) + r"""~\% remain in the three periods.
\item In Montréal the mean age of automobiles and light trucks goes from """ + p(vam.mean_age[2011]) + r""" years in 2011 to """ + p(vam.mean_age[2022]) + r""" in 2022 (published) and """ + p(vam.mean_age[2024]) + r""" in 2024 (inferred); the share aged 10 years or more from """ + p(vam.pct_10_years_or_more[2011], 0) + r"""~\% to """ + p(vam.pct_10_years_or_more[2024], 0) + r"""~\%.
\item The last period includes 2023 and 2024, whose counts by type are inferred. A vehicle that leaves Québec counts as a departure.
\end{itemize}
\end{frame}

\begin{frame}{Net mass, 2011--2022}
""" + fig("mass-automobiles", "mass_automobiles") + r"""
\end{frame}

\begin{frame}{Mass to the fourth power: what the index measures}
\begin{itemize}\setlength\itemsep{5pt}
\item For automobiles and light trucks in Montréal, the sum of net mass to the fourth power is """ + p(mam.fourth_power_total_index[2022], 2) + r""" times its 2011 value in 2022, and the mean per vehicle """ + p(mam.fourth_power_mean_index[2022], 2) + r""" times. These reproduce the 2025 application's chart (1.35 and 1.22).
\item The mean net mass goes from """ + n(mam.mean_kg[2011]) + r"""~kg to """ + n(mam.mean_kg[2022]) + r"""~kg; the share at 2{,}000~kg or more from """ + p(mam.pct_2000kg_or_more[2011]) + r"""~\% to """ + p(mam.pct_2000kg_or_more[2022]) + r"""~\%.
\item Across automobiles, trucks, buses and tool vehicles together, automobiles are """ + p(mt22.pct_of_vehicles["AU"], 0) + r"""~\% of the vehicles and """ + p(mt22.pct_of_fourth_power["AU"]) + r"""~\% of the summed fourth power in 2022. An all-type index follows a few tens of thousands of heavy vehicles.
\item Its one-year drop in 2012 is in the files: """ + n(bus[2011]) + r""" buses registered in Montréal in the 2011 file, """ + n(bus[2012]) + r""" in 2012, """ + n(bus[2013]) + r""" in 2013.
\item The quantity uses the net mass (the vehicle empty) and no distance driven. It describes the registered fleet, not the wear of a street.
\end{itemize}
\end{frame}

\begin{frame}{Electric and hybrid vehicles: Québec to 2025 (published), Montréal to 2024}
""" + fig("electric", "electric") + r"""
\end{frame}

\begin{frame}{Automobiles and light trucks by fuel: Québec (published 2017--2025)}
""" + fig("automobile-fuel", "automobile_fuel_quebec") + r"""
\end{frame}

\begin{frame}{Automobiles and light trucks by fuel: Montréal (2023--2024 inferred)}
""" + fig("automobile-fuel", "automobile_fuel_montreal") + r"""
\end{frame}

\begin{frame}{Automobiles and licence holders, 2011--2022}
""" + fig("licences-vehicles", "licences_vehicles") + r"""
\end{frame}

\begin{frame}{Licence holders by age, island of Montréal}
""" + fig("licences-age", "licences_age") + r"""
\end{frame}

\begin{frame}{Other series checked against the 2025 application}
\small
\begin{itemize}\setlength\itemsep{4pt}
\item """ + str(len(rc)) + r""" legend values of the 2025 charts were recomputed: """ + str(int((rc.difference == 0).sum())) + r""" are identical. The other differs by """ + str(int(abs(rc.difference).max())) + r""" vehicles whose model year is invalid, which the application counted as 16 years or more.
\item Hampstead, Montréal-Ouest, Côte-Saint-Luc and Westmount together: """ + n(enc[2011]) + r""" vehicles in 2011, """ + n(enc.max()) + r""" in """ + str(enc.idxmax()) + r""", """ + n(enc[2024]) + r""" in 2024 (nothing inferred).
\item Snowmobiles in Québec: """ + n(qt[(qt.vtype == "MN") & (qt.year == 2011)].n.sum()) + r""" in 2011, """ + n(qt[(qt.vtype == "MN") & (qt.year == 2022)].n.sum()) + r""" in 2022, """ + n(pmn[2024]) + r""" in 2024 and """ + n(pmn[2025]) + r""" in 2025 (all published; 2023--2025 from the SAAQ's tables).
\item Mopeds in Québec: """ + n(qt[(qt.vtype == "CY") & (qt.year == 2011)].n.sum()) + r""" in 2011, """ + n(qt[(qt.vtype == "CY") & (qt.year == 2022)].n.sum()) + r""" in 2022, """ + n(pcy[2024]) + r""" in 2024 and """ + n(pcy[2025]) + r""" in 2025 (all published; 2023--2025 from the SAAQ's tables).
\end{itemize}
\begin{center}\includegraphics[height=0.42\textheight]{""" + str(FIG / "enclaves" / "enclaves_en.png") + r"""}\end{center}
\end{frame}

\begin{frame}{The 2011--2021 trend carried forward}
""" + fig("trend-scenario", "trend_scenario") + r"""
\end{frame}

\begin{frame}{Slower growth after 2021: Montréal and elsewhere}
""" + fig("growth-by-city", "growth_by_city") + r"""
\end{frame}

\begin{frame}{The same series against two hypothetical bounds}
""" + fig("trend-scenario", "trend_thresholds") + r"""
\end{frame}

\begin{frame}{Vehicles and the space they occupy}
\small
\footnotesize\begin{tabular}{@{}p{7.4cm}rrr@{}}\toprule
 & Vehicles & \multicolumn{2}{r}{Curb, if all on the street} \\
 & & at 5.0 m each & at 6.0 m each \\\midrule
""" + "\n".join(f"{c.replace('Montréal, ', 'Montréal: ')} & {n(r.vehicles)} & {p(r['curb_km_at_5.0_m'])} km & {p(r['curb_km_at_6.0_m'])} km \\\\" for c, r in st.iterrows()) + r"""
\bottomrule
\end{tabular}\small
\medskip
\begin{itemize}\setlength\itemsep{3pt}
\item The length per vehicle is an assumption given as a range, and the files do not say which vehicles are kept on the street. The table converts a number of vehicles into a length; it does not measure parking.
\item Per 1{,}000 residents of the municipality of Montréal: """ + p(pr.per_1000_residents[2016], 0) + r""" automobiles and light trucks at the 2016 Census, """ + p(pr.per_1000_residents[2021], 0) + r""" at the 2021 Census.
\item The line through 2011--2021 adds """ + n(per_year) + r""" a year. The 2024 count (inferred) is """ + n(abs(sc.count_minus_trend[2024])) + r""" below it.
\end{itemize}
\end{frame}

\begin{frame}{Limits, and what is not yet done}
\small
\begin{itemize}\setlength\itemsep{4pt}
\item Québec, 2023--2025: type and fuel are the SAAQ's published counts. Municipalities and FSAs, 2023--2024: type and fuel are inferred, and shown as such; class cannot be inferred. Fuel before 2017 is inferred everywhere.
\item The inference measured against the published counts of 2023 and 2024: type within """ + ab(au_max) + r"""~\% (Québec and the island of Montréal); electric vehicles in Québec """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low one year ahead and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low two years ahead; gasoline automobiles """ + ab(cd(QC, "gasoline", AUG, 2023)) + r"""~\% and """ + ab(cd(QC, "gasoline", AUG, 2024)) + r"""~\% high. The error of a municipal or FSA figure cannot be measured: nothing is published for them.
\item The SAAQ's tables give regions. The island of Montréal (region 06) is not the municipality of Montréal. The island's series is tested back to """ + str(P0) + r""" and joined by a chain for """ + rg(Y_CHAIN) + r"""; earlier figures count other things, and the long record is not one series.
\item Mass and licences stop at 2022. By FSA there are two years, so no local trend.
\item Registrations count vehicles owned, not trips made or distance driven. Vehicles owned by businesses are included everywhere.
\item The reason for the lower published count of 2022 is not established here.
\item Not yet done: the French versions of the note and deck.
\item Code, tables and figures: \texttt{github.com/OpenMobilityData/Quebec-vehicle-registrations}
\end{itemize}
\end{frame}
\end{document}
"""

LAY = (
    "Until 2022 the SAAQ published a yearly file with one line per vehicle registered in Québec. "
    "Its files for 2023 and 2024, released under the access-to-information law, give only make, model, model year and place of registration. "
    "This note joins the two sources.\n\n"
    "Kind of vehicle and fuel are worked out from make, model and model year. "
    "In July 2026 the SAAQ released its own counts for 2023 to 2025 by region, kind of vehicle and fuel. For Québec this note now uses them: "
    f"{n(pqa.L[2025]).replace('{,}', ',')} electric vehicles at the end of 2025. Against them, the worked-out count of automobiles and light trucks was within {ab(au_max)} per cent, for Québec and the island of Montréal; "
    f"that of Québec's electric vehicles was {ab(cd(QC, 'electric', ALLV, 2023), 0)} per cent low for 2023 and {ab(cd(QC, 'electric', ALLV, 2024), 0)} per cent for 2024. "
    "For a municipality or postal area nothing is published: the counts stay worked out.\n\n"
    f"The municipality of Montréal had {n(mau[2011]).replace('{,}', ',')} automobiles and light trucks in 2011, {n(mau[2021]).replace('{,}', ',')} in 2021 and fewer in 2022. "
    f"The counts worked out for 2023 and 2024 are about {n(round(mau[2024], -3)).replace('{,}', ',')}, "
    f"some {n(round(abs(sc.count_minus_trend[2024]), -3)).replace('{,}', ',')} below where the growth of 2011–2021 was heading.\n\n"
    f"On the island of Montréal, a larger territory, the SAAQ's own counts go back to {I0}: {n(round(IA[I0], -3)).replace('{,}', ',')} vehicles then, "
    f"{n(round(IA[IPEAK], -3)).replace('{,}', ',')} in {IPEAK}, {n(round(IA[I1], -3)).replace('{,}', ',')} in {I1}. "
    f"Older official figures, from {LC.index.min()}, count other things and are not joined.\n\n"
    f"Vehicles are kept longer: half of the automobiles registered at age three remained at {half[PER[0]]} years early on, "
    f"{half[PER[2]]} at the end. They are heavier: {n(mam.mean_kg[2011]).replace('{,}', ',')} kilograms on average in Montréal in 2011, {n(mam.mean_kg[2022]).replace('{,}', ',')} in 2022.\n\n"
    f"The two postal areas crossed by rue de Terrebonne have "
    f"{p(v24.loc['H4A'].au_per_household, 2)} and {p(v24.loc['H4B'].au_per_household, 2)} automobiles per household; the middle value for the island and Laval is {p(isl.au_per_household.median(), 2)}.\n\n"
    "The files count vehicles owned, businesses included, with no distance driven or place of parking."
)
WORDS = len(LAY.split())
assert WORDS <= 300, WORDS
if "--figures-only" not in sys.argv:        # that option leaves the documents and their version stamp alone
    (paths.REPO / "derived" / "lay_abstract_en.txt").write_text(LAY + f"\n\n({WORDS} words; {TAG})\n", encoding="utf-8")
tex = lambda t: t.replace("%", r"\%").replace("\n\n", "\n\n")
nfig = lambda name, stem, cap, w=1.0: (rf"\begin{{figure}}[H]\centering\includegraphics[width={w}\linewidth]{{{FIG / name / (stem + '_en.png')}}}"
                                        rf"\caption{{{cap}}}\end{{figure}}")
DRAFT = "" if FINAL else r"\fancyhead[C]{\small\textcolor{red!70!black}{DRAFT for the author\textquoteright{}s review, " + TAG + "}}"
hfig = lambda name, stem, cap, label, w=1.0: (rf"\begin{{figure}}[H]\centering\includegraphics[width={w}\linewidth]{{{FIG / name / (stem + '_en.png')}}}"
                                              rf"\caption{{{cap}}}\label{{{label}}}\end{{figure}}")
yy = lambda d_: rg(d_.year) if hasattr(d_, "year") else rg(d_.index)

NOTE_HIST = (r"""\subsection{The island of Montréal, """ + rg(HI.index) + r"""}\label{sec:island}
For the municipality of Montréal no published count of vehicles earlier than the open data of """ + str(Y_WB.max() + 1) + r""" was found. For the island of Montréal (the SAAQ's administrative region 06: the municipality of Montréal and the fifteen other municipalities of the island) the SAAQ's own publications give the vehicles authorized to circulate on December 31 back to """ + str(I0) + r""", and other official publications give counts of other kinds back to """ + str(Y_REGIE.min()) + r""". Figure~\ref{fig:island} sets them out, each drawn as what it is. The publications, the pages read, the way each was read and the tests are listed in \texttt{history/README.md}; the publications themselves are not reproduced in the repository. The series is in \texttt{history\_island\_series.csv}, with a source and a status for each year. The rule for joining a source was written before any source was read: a difference of 1~\% or less in every year shared with a series already accepted makes it the same series; more than 1~\% and at most 3~\%, a separate, labelled series; with no shared year, context only.

""" + hfig("island-series", "island_series", "Vehicles registered on the island of Montréal (the SAAQ's region 06), " + rg(HI.index) + ", with the municipality of Montréal from " + str(Y_WB.max() + 1) + " for comparison. Hollow or dotted: an earlier edition or context. The municipality's automobiles and light trucks of 2023 and 2024 are inferred.", "fig:island") + r"""

\begin{itemize}
\item \emph{""" + rg(HI.index[HI.status == "anchor"]) + r"""}: the open data, counted for region 06.
\item \emph{""" + rg(Y_PUB) + r"""}: the SAAQ's tables released under the Act (file 03.06.35334, section 1): published counts.
\item \emph{""" + rg(Y_WB) + r"""}: the SAAQ's table of vehicles in circulation by type of use and type of vehicle for the agglomeration of Montréal, republished by the Ville de Montréal (Montréal en statistiques), which runs from """ + str(Y_WB.min()) + r""" to """ + str(max(HT["same_years"])) + r""". In each of the """ + str(len(HT["same_years"])) + r""" years """ + str(min(HT["same_years"])) + r""" to """ + str(max(HT["same_years"])) + r""" its total and its automobiles and light trucks of personal use equal the counts of the open data; its automobiles and light trucks of every use are """ + str(min(HT["autres"])) + r""" to """ + str(max(HT["autres"])) + r""" lower, the automobiles that the open data class under « autres ». It is the same series.
\item \emph{""" + rg(Y_CHAIN) + r"""}: the SAAQ's report for 2003 (\emph{Bilan 2003}, Tableau 86). In the """ + str(len(HT["chain_years"])) + r""" years """ + str(HT["chain_years"][0]) + r""" to """ + str(HT["chain_years"][-1]) + r""" that it shares with the later table, its total is within """ + p(HT["chain_total_within"], 2) + r"""~\% and its automobiles and light trucks on the road network within """ + p(HT["chain_au_within"], 2) + r"""~\%. Its count for personal use alone is """ + p(HT["chain_personal"][0]) + r""" to """ + p(HT["chain_personal"][-1]) + r"""~\% lower, vehicles having been reclassified between editions: it is not joined, and the personal-use line begins in """ + str(P0) + r""". For """ + str(Y_CHAIN.min()) + r""" and """ + str(Y_CHAIN.max()) + r""" the automobiles and light trucks leave out those of restricted and off-network use (""" + n(OFFNET) + r""" in """ + str(P0) + r""").
\item \emph{""" + rg(Y_FED) + r"""}: Statistics Canada's yearly report of registrations (catalogue 53-219), row « Communauté urbaine de Montréal »: automobiles, trucks and buses, without motorcycles, mopeds, tool vehicles or off-road vehicles. In """ + str(HT["federal_year"]) + r""", the one year both give, its total (""" + n(HT["federal_total"]) + r""") is """ + str(HT["federal_difference"]) + r""" vehicles from the sum of the same categories in the SAAQ's report (""" + n(HT["saaq_same_categories"]) + r"""). It is a third measure and is drawn as its own line.
\item \emph{""" + rg(Y_REGIE) + r"""}: the report of the Régie de l'assurance automobile du Québec on the vehicle fleet (1990, Tableau 31). Its categories come from plate prefixes and it shares no year with a source that was tested. It is context: drawn dotted, joined to nothing.
\item \emph{""" + str(Y_REGIE.max() + 1) + "--" + str(Y_FED.min() - 1) + r"""}: nothing was found.
\end{itemize}

\begin{center}\small\begin{tabular}{@{}lrrrrl@{}}\toprule
 & All & Automobiles and light & of which & Automobiles, trucks & \\
Year & vehicles & trucks, every use & personal use & and buses & Source \\\midrule
""" + "\n".join(hrow(y) for y in BENCH) + r"""
\bottomrule\end{tabular}\\[2pt]{\footnotesize Island of Montréal (the SAAQ's region 06), December 31. Italic: the Régie's total, context only. Empty: not given by the source.}\end{center}

On the island, all vehicles go from """ + n(IA[I0]) + r""" in """ + str(I0) + r""" to """ + n(IA[2011]) + r""" in 2011, """ + n(IA[IPEAK]) + r""" in """ + str(IPEAK) + r""", the highest count of the series, and """ + n(IA[I1]) + r""" in """ + str(I1) + r""". Automobiles and light trucks of every use go from """ + n(IU[P0]) + r""" in """ + str(P0) + r""" to """ + n(IU[2011]) + r""" in 2011, """ + n(IU[IPEAK]) + r""" in """ + str(IPEAK) + r""" and """ + n(IU[I1]) + r""" in """ + str(I1) + r"""; those of personal use from """ + n(IP[P0]) + r""" in """ + str(P0) + r""" to """ + n(IP[2011]) + r""" in 2011, """ + n(IP[2022]) + r""" in 2022 and """ + n(IP[I1]) + r""" in """ + str(I1) + r""". The Régie's total, in its own categories, goes from """ + n(IA[Y_REGIE.min()]) + r""" in """ + str(Y_REGIE.min()) + r""" to """ + n(IA[Y_REGIE.max()]) + r""" in """ + str(Y_REGIE.max()) + r""", and Statistics Canada's automobiles, trucks and buses from """ + n(IF[Y_FED.min()]) + r""" in """ + str(Y_FED.min()) + r""" to """ + n(IF[Y_FED.max()]) + r""" in """ + str(Y_FED.max()) + r""".

One movement of the recent years comes from a single town. In this repository's files the town of Mont-Royal has """ + n(MR[2020]) + r""" vehicles in 2020, """ + n(MR[2021]) + r""" in 2021, """ + n(MR[2022]) + r""" in 2022 and """ + n(MR[2023]) + r""" in 2023 (\texttt{vehicles\_by\_municipality.csv}): a fleet of new commercial vehicles registered in the town in 2021 and 2022 (its commercial automobiles and light trucks number """ + n(FN("town of Mont-Royal", "commercial automobiles and light trucks (class CAU)", 2020)) + r""" in 2020 and """ + n(FN("town of Mont-Royal", "commercial automobiles and light trucks (class CAU)", 2022)) + r""" in 2022). The island's rise of """ + n(IA[2021] - IA[2020]) + r""" vehicles in 2021 and its fall of """ + n(IA[2022] - IA[2023]) + r""" in 2023 are in part this fleet. The files carry no owner, so where those vehicles went is not established. One resemblance is noted, and no more is claimed for it: in the files released for 2023 and 2024, """ + n(FN(FN_B3J, "all vehicles", 2023)) + r""" and """ + n(FN(FN_B3J, "all vehicles", 2024)) + r""" vehicles carry no Québec region and the postal area B3J, which is in Halifax, Nova Scotia; in the 2023 file """ + n(FN(FN_B3J, "all vehicles, model year 2021", 2023)) + r""" of them are of model year 2021 and """ + n(FN(FN_B3J, "all vehicles, model year 2022", 2023)) + r""" of model year 2022, beside """ + n(FN("town of Mont-Royal", "commercial automobiles and light trucks, model year 2021", 2022)) + r""" and """ + n(FN("town of Mont-Royal", "commercial automobiles and light trucks, model year 2022", 2022)) + r""" for the town's commercial automobiles and light trucks in the 2022 file (\texttt{mont\_royal\_fleet\_note.csv}). The open data of 2022 carry no postal area, and a resemblance of profiles is not an identification. No adjustment is made to any series; the personal-use count is the one a fleet does not move.

The two thin lines of Figure~\ref{fig:island} are the municipality of Montréal from """ + str(Y_WB.max() + 1) + r""", as in section~\ref{sec:montreal}: all vehicles, and automobiles and light trucks, whose counts of 2023 and 2024 are inferred. In 2022 the municipality has """ + n(HI.municipality_all_vehicles[2022]) + r""" of the island's """ + n(IA[2022]) + r""" vehicles. The island is not used for the municipality anywhere in this note, nor the municipality for the island.

\subsection{Per 1{,}000 residents}\label{sec:per1000}
Figures~\ref{fig:per1000} and~\ref{fig:per1000b} divide the island's counts by the yearly population estimates of the Institut de la statistique du Québec for the administrative region of Montréal: the vehicles of December 31 over the residents of July 1 of the same year. The first figure uses residents of all ages, which the table read gives from """ + str(H1.index.min()) + r"""; the second uses residents aged 14 and over, the denominator of the Institut's own rate of light personal-use vehicles in circulation, estimated by age from """ + str(H14.index.min()) + r""". The estimates are on the boundaries of 2025; those of 2022 to 2024 are marked revised and that of 2025 provisional. These rates are counts of registered vehicles over the yearly population estimate; they are not a measure of use.

""" + hfig("per-1000-residents", "per_1000_residents_all_ages", "Vehicles registered per 1{,}000 residents of all ages, island of Montréal, " + rg(H1.index) + ". Diamonds: the municipality of Montréal at the years for which its population estimate was read.", "fig:per1000")
    + hfig("per-1000-residents", "per_1000_residents_aged_14_and_over", "Vehicles registered per 1{,}000 residents aged 14 and over, island of Montréal, " + rg(H14.index) + ".", "fig:per1000b") + r"""

Per 1{,}000 residents of all ages, all vehicles on the island go from """ + p(A1[I0]) + r""" in """ + str(I0) + r""" to """ + p(A1[2010]) + r""" in 2010, """ + p(A1[IPEAK]) + r""" in """ + str(IPEAK) + r""" and """ + p(A1[I1]) + r""" in """ + str(I1) + r"""; automobiles and light trucks of every use from """ + p(U1[I0]) + r""" to """ + p(U1[2010]) + r""", """ + p(U1[IPEAK]) + r""" and """ + p(U1[I1]) + r"""; those of personal use from """ + p(P1[P0]) + r""" in """ + str(P0) + r""" to """ + p(P1[PP1]) + r""" in """ + str(PP1) + r""" and """ + p(P1[I1]) + r""" in """ + str(I1) + r""". Per 1{,}000 residents aged 14 and over, all vehicles are """ + p(A14[I0]) + r""" in """ + str(I0) + r""", """ + p(A14[IPEAK]) + r""" in """ + str(IPEAK) + r""" and """ + p(A14[I1]) + r""" in """ + str(I1) + r"""; automobiles and light trucks of every use """ + p(U14[I0]) + r""", """ + p(U14[IPEAK]) + r""" and """ + p(U14[I1]) + r"""; those of personal use """ + p(P14[P0]) + r""" in """ + str(P0) + r""", """ + p(P14[PP14]) + r""" in """ + str(PP14) + r""" and """ + p(P14[I1]) + r""" in """ + str(I1) + r""".

A rate moves with the population estimate as much as with the vehicles. The estimate of the island's residents falls by """ + n(RES[2020] - RES[2021]) + r""" in 2021 and rises by """ + n(RES[2024] - RES[2022]) + r""" between 2022 and 2024. The highest rate, in """ + str(IPEAK) + r""", and the fall to 2024 are in large part those movements, and the years 2021 and 2022 carry the fleet registered in Mont-Royal (section~\ref{sec:island}). The estimates of 2022 to 2024 can be revised again.

For the municipality of Montréal the Institut's table of municipalities of 25{,}000 residents and over gives, among the years used here, an estimate for """ + ", ".join(str(y) for y in HMU.index[:2]) + r""" and """ + str(HMU.index[2]) + r""" to """ + str(HMU.index[-1]) + r""". The municipality's rates at those years are the diamonds of Figure~\ref{fig:per1000}: """ + ", ".join(p(x) for x in MA_[:-1]) + r""" and """ + p(MA_.iloc[-1]) + r""" vehicles per 1{,}000 residents, and """ + ", ".join(p(x) for x in MU_[:-3]) + r""" and """ + p(MU_.iloc[-3]) + r""" automobiles and light trucks to 2022, then """ + p(MU_.iloc[-2]) + r""" and """ + p(MU_.iloc[-1]) + r""" with the inferred counts of 2023 and 2024. They differ from the """ + p(pr.per_1000_residents[2016], 0) + r""" and """ + p(pr.per_1000_residents[2021], 0) + r""" of section~\ref{sec:montreal}, which divide the counts of 2016 and 2021 by the census populations (""" + n(pr.population_census[2016]) + r""" and """ + n(pr.population_census[2021]) + r""") where these divide them by the Institut's estimates (""" + n(HMU.residents_july_1[2016]) + r""" and """ + n(HMU.residents_july_1[2021]) + r""").

\subsection{The long record, 1899--""" + str(I1) + r"""}\label{sec:long}
Figure~\ref{fig:long} sets the island's series, and the municipality's count of all vehicles from """ + str(Y_WB.max() + 1) + r""", beside the earlier official counts found for the City of Montréal and for the island, back to the first years of the automobile. The segments count different things, for territories that changed. They are not joined, and no gap is filled: the figure is a record of what was published, not one series. The figures are in \texttt{history\_long\_record.csv}, each with what it counts, its source and how it was read.

""" + hfig("long-record", "long_record", "Motor vehicles registered in Montréal, 1899--" + str(I1) + ": the official counts found for the City as it then was, the island and the municipality, by kind of count. Nothing is joined.", "fig:long") + r"""

Three dates are marked on the axis. \emph{November 1899}: the first automobile in Montréal's streets, on the afternoon of November 21, as \emph{La Patrie} reported the next day (November 22, 1899, p.~1): « Hier après-midi, le premier automobile est passé par nos rues principales »; the machine « n'est pas mue par l'électricité » and « La force motrice est la vapeur générée par la gazoline »: a steam car whose steam was raised with gasoline. The City's history museum (Encyclopédie du MEM) describes a steam car, and an account quoted in an earlier article (Bussière, 1989, from J.-P.~Dagenais, \emph{L'Ironie du char}, 1982) has it « mue par la gazoline »: each gives half of the 1899 report, which names neither the driver nor the make. \emph{Album universel} of May 9, 1903 (p.~41) gives the same day (« C'était le 21 novembre 1899 ») and names U.-H.~Dandurand, accompanied by mayor Préfontaine. \emph{May 1, 1904}: a by-law of the City of Montréal requires a licence of « Proprietors of automobiles or other similar vehicles » (Gazette municipale de Montréal, April 25, 1904); the pages read show a licence and a fee, not a register or a number. \emph{March 9, 1906}: Québec's act respecting motor vehicles (6 Éd.~VII, chap.~13) makes registration compulsory with the provincial treasurer, who is to « enregistrer ce véhicule-moteur dans un livre tenu à cette fin dans le département, et lui assigner un numéro distinct » (s.~3), and annuls municipal by-laws on registration or numbering (s.~31). The act of May 31, 1904 on automobiles (4 Éd.~VII, chap.~30) has no registration provision. \textbf{No date is established for the first registered vehicle in Montréal}: no register entry, certificate or official statement of a first registration was found in what was read.

What each segment counts. \emph{The City of Montréal as it then was.} """ + yy(L_YB1) + r""": motor vehicles registered in the year by owners domiciled in the City (the """ + YB_VOLS1[0] + r""" volume, p.~538: « par des propriétaires ayant leur domicile »), trucks and motorcycles included, from Québec's \emph{Annuaire statistique} (Bureau des statistiques), volumes of """ + YB_VOLS1[0] + r""" to """ + YB_VOLS1[1] + r""", read on the page. A table of a doctoral thesis (D.~Veilleux, McGill University, 1998, Tableau 2.2, p.~120), which cites the yearbook, prints the same figures except for """ + lst(sorted(YB_TRACTORS)) + r""" (""" + lst([n(YB_THESIS[y]) for y in sorted(YB_THESIS)]) + r"""): the yearbook's totals, """ + lst([n(LC[y]) for y in sorted(YB_TRACTORS)]) + r""", include """ + lst([YB_TRACTORS[y] for y in sorted(YB_TRACTORS)]) + r""" farm tractors. """ + yy(L_YB2) + r""": the City's row of the yearbook's table of motor vehicles registered by city, volumes of """ + YB_VOLS2[0] + r""" to """ + YB_VOLS2[1] + r""" (by kind of vehicle in the """ + str(YB2_KIND[0] + 1) + r""" and """ + str(YB2_KIND[1] + 1) + r""" volumes, the total of """ + YB2_TRACTORS[1] + r""" including """ + YB2_TRACTORS[0] + r""" farm tractors; one figure a city from the """ + str(YB2_ONE + 1) + r""" volume). The sentence on the owner's domicile is of the """ + YB_VOLS1[0] + r""" volume: no sentence on the owner's domicile or on the office of issue was found in these volumes (a reader's reading). The years """ + runs(YB2_PAGE) + r""" were read on the page; """ + runs(YB2_READER) + r""" were read by eye by a reader only. The federal reports (Dominion Bureau of Statistics, catalogue 53-201, read by eye by a reader) print the same figure for """ + str(FED_SAME[0]) + "--" + str(FED_SAME[1]) + r""" and other figures for """ + lst([f"{y} ({n(FED_OTHER[y])})" for y in sorted(FED_OTHER)]) + r""", where the yearbook has """ + lst([n(LC[y]) for y in sorted(FED_OTHER)]) + r"""; why they differ in those years is not established. The """ + str(YB2_TRAILERS + 1) + r""" volume says that trailers are included in its figures for """ + str(YB2_TRAILERS) + r""" (a sentence read by a reader only). """ + yy(L_PROV) + r""": registrations as compiled by the province, from the yearly reports of the Dominion Bureau of Statistics (catalogue 53-201), whose headings vary. """ + yy(L_OFFICE) + r""": licences issued, by issuing office (catalogue 53-203). """ + yy(L_ADDR[L_ADDR.series == "city"]) + r""": vehicles by the owner's home address. \emph{The island.} """ + yy(L_THESIS) + r""": the same thesis table, which adds up the yearbook's rows for the cities, towns or counties of the island as the yearbook grouped them; its sums of """ + ISL_READDED[0] + r""" and """ + ISL_READDED[1] + r""" were re-added on the yearbook's pages; those of """ + ISL_READDED2[0] + "--" + ISL_READDED2[1] + r""" were re-added from the yearbook's rows as the readers read them and agree with the thesis's, that of """ + ISL_READDED2[2] + r""" to within one, given three choices set out in \texttt{history/README.md} (farm tractors left out in 1924, one row of the towns counted in 1926 and one left out in 1931); the others were not re-added: a secondary source, drawn dotted. """ + yy(L_ISLYB) + r""": sums made for this record from the yearbook's tables (volumes of """ + ISLYB_VOLS[0] + r""" to """ + ISLYB_VOLS[1] + r""") of the island's five cities, of its towns as printed and of the rural municipalities by county (Hochelaga and Jacques-Cartier), the thesis's construction, except that Île-Dorval is counted where the yearbook prints a figure for it: """ + n(LI[L_ISLYB.year.min()]) + r""" in """ + str(L_ISLYB.year.min()) + r""" and """ + n(LI[L_ISLYB.year.max()]) + r""" in """ + str(L_ISLYB.year.max()) + r""". The cities, the towns and the counties were read on the page. The sum of """ + str(YB2_TRAILERS) + r""" includes trailers, by the volume's sentence. """ + lst(ISL_NONE) + r""" have no island figure. """ + yy(L_COUNTY) + r""": the county rows of the federal reports (with Île Jésus in 1943--1946). """ + yy(L_ADDR[L_ADDR.series == "island"]) + r""": vehicles by the owner's home address. The City's first count in this record is """ + n(LC[LC.index.min()]) + r""" vehicles in """ + str(LC.index.min()) + r""" and its last """ + n(LC[LC.index.max()]) + r""" in """ + str(LC.index.max()) + r"""; the island's rows reach """ + n(LI.max()) + r""" in """ + str(LI.idxmax()) + r""". For """ + yy(LT) + r""" the figures published are registration transactions, in which, by the federal reports' own description of Québec's figures, a vehicle sold within the province counts again, by issuing office from 1964. Those of """ + runs(L_TFED.year) + r""" are the federal reports'. Those of """ + runs(L_REG.year) + r""" are the registrar's own, from the table of registrations by county in the annual reports of Québec's ministry of transport (row « Montréal (l'archipel) », then « Montréal ``Les Iles'' »: a territory the reports do not define; the name, and the absence of any row for Laval or Île Jésus, point to more than the island of Montréal), where the plates issued by mail are a separate line from """ + str(REG_MAIL) + r""", not shared among counties. They are in the table and are not drawn; for """ + str(L_ADDR.year.max() + 1) + "--" + str(LCIRC.index.min() - 1) + r""" no count of registered vehicles was found in the sources read. From """ + str(LCIRC.index.min()) + r""" the counts are of vehicles in circulation at the end of the year: the Régie's total (""" + rg(Y_REGIE) + r"""), Statistics Canada's automobiles, trucks and buses (""" + rg(Y_FED) + r""") and the SAAQ's count of all vehicles on the island (""" + str(I0) + "--" + str(I1) + r""") and in the municipality of Montréal (""" + str(Y_WB.max() + 1) + "--" + str(int(HI.municipality_all_vehicles.dropna().index.max())) + r"""; the municipality of today is not the territory of the City of """ + str(LC.index.max()) + r"""). The federal figures of """ + str(L_PROV.year.min()) + "--" + str(L_TFED.year.max()) + r""" (the City's from """ + str(L_PROV.year.min()) + r""", the island's from """ + str(L_COUNTY.year.min()) + r""") were read by eye on scanned pages, as were the registrar's of """ + lst(REG_READER) + r"""; the registrar's other years were read on the page. The City's territory grew by annexation over these years, and the island's rows of the federal reports are counties as printed.

\emph{Earlier work.} A long-range account of motorization in Montréal was published by Y.~Bussière (« L'automobile et l'expansion des banlieues : le cas de Montréal, 1901-2001 », \emph{Urban History Review / Revue d'histoire urbaine}, vol.~18, no~2, 1989, pp.~159--165). For """ + str(int(PW.index.min())) + r""" to 1951 it gives estimates of the automobiles on the island, obtained by applying Québec's ratio of automobiles per resident to the island's population (« faute de données disponibles »; « une approximation grossière »): """ + n(PW[1921]) + r""" in 1921 and """ + n(PW[1951]) + r""" in 1951. For 1970, 1978 and 1987 it gives the automobiles of the island's households from the origin-destination surveys of the Montréal transit commission (CTCUM, later STCUM): """ + n(PW[1970]) + r""", """ + n(PW[1978]) + r""" and """ + n(PW[1987]) + r""". The record set out here is of another kind: it shows the counts of registrations found in official publications for those early years, which that article did not use, and joins nothing. The survey figures are a household measure, not registrations; they are the published figures nearest to the years for which no count of registered vehicles was found, and they are not drawn. The article was read on the page images, except the publisher's cover page and parts of the text of its last page; its figures are in \texttt{history\_prior\_work.csv}. A later article (Y.~Bussière and Y.~Dallaire, « Étalement urbain et motorisation : où se situe Montréal par rapport à d'autres agglomérations ? », \emph{Cahiers de géographie du Québec}, vol.~38, no~105, 1994, pp.~327--343) gives automobiles per person for the Communauté urbaine de Montréal, 0.22, 0.24 and 0.32 for 1960, 1970 and 1980, citing the 1989 article: rates, with no count of vehicles.

""" + hfig("long-record", "long_record_with_limits", "The City of Montréal as it then was (to " + str(LC.index.max()) + ") and the municipality of Montréal (" + str(Y_WB.max() + 1) + "--" + str(M_LAST) + "), with the two hypothetical limits of section~\\ref{sec:space}, computed for the municipality on today's streets. The island's series are not drawn. Nothing is joined.", "fig:longlimits") + r"""

Figure~\ref{fig:longlimits} sets the counts found for the City of Montréal as it then was (to """ + str(LC.index.max()) + r""") and for the municipality of Montréal (""" + str(Y_WB.max() + 1) + "--" + str(M_LAST) + r""") against the two hypothetical limits of section~\ref{sec:space}, drawn as bands: room at the curb for """ + n(PARK[0]) + r""" to """ + n(PARK[1]) + r""" parked vehicles at 6 to 5~m each, and room in the travel lanes for """ + n(DRIVE[0]) + r""" to """ + n(DRIVE[1]) + r""" vehicles at 8 to 6~m each. The bands are computed for the streets of the municipality of Montréal as they are today. The island's series are therefore left out of this figure, which has no enlargement of the first years. The City of """ + str(LC.index.min()) + "--" + str(LC.index.max()) + r""" and the municipality of """ + str(Y_WB.max() + 1) + "--" + str(M_LAST) + r""" are not the same territory, and no count was found for either in the years between. Vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured here. The two scales at the right of the figure give the same counts as a percentage of the midpoint of each band (""" + p(MID[0] / 1e6, 2) + r""" million vehicles for parking, """ + p(MID[1] / 1e6, 2) + r""" million for traffic): in """ + str(M_LAST) + r""" the municipality's vehicles are """ + MSH("municipality_all_vehicles", 0) + r"""~\% and """ + MSH("municipality_all_vehicles", 1) + r"""~\% of them, and its automobiles and light trucks (inferred) """ + MSH("municipality_automobiles_light_trucks_every_use", 0) + r"""~\% and """ + MSH("municipality_automobiles_light_trucks_every_use", 1) + r"""~\%. These are shares of the midpoints of the bands; the """ + p(sb["the same as a share of the parking bound at 5.37 m (%)"], 0) + r"""~\% and """ + p(sb["the same as a share of the driving bound at 7.0 m (%)"], 0) + r"""~\% of section~\ref{sec:space} are shares of the bounds at 5.37~m and at 7~m a vehicle. The bands are hypothetical limits under stated assumptions, never measurements of parking or of congestion, and a share of one is not a rate of occupancy: vehicles kept off the street are in neither, the registered vehicles are never all on the road at once, and vehicles registered elsewhere are not counted.

""")

NOTE_LAVAL = (r"""\subsection{Laval, and the island of Montréal and Laval, """ + rg(TW.index) + r""": the values shown in two videos}\label{sec:laval}
The long record of section~\ref{sec:long} joins nothing and fills no gap. The two figures of this section are of another kind. They show the value used each year in two videos that draw one dot for every registered motor vehicle, the first for the island of Montréal (folder \texttt{video-cars-in-montreal-1899-2025/} of the repository) and the second for the island of Montréal and Laval; in those videos a year for which no count was found in the sources read is given a value by a model. \textbf{An interpolated value is a model, not a count and never a forecast}, and nothing is computed after """ + str(TW_LAST) + r""". The figures found for Laval are in \texttt{history\_laval\_series.csv}, each with what it counts, the unit as printed, its source and how it was read; the value of each year, with its rule and status, is in \texttt{history\_laval\_values\_by\_year.csv} and \texttt{history\_two\_islands\_values\_by\_year.csv}, written by \texttt{scripts/history\_laval.py}. Sources, pages and tests are in \texttt{history/README.md}.

\emph{Laval's series.} For the administrative region of Laval (the SAAQ's region 13) the SAAQ's count of vehicles authorized to circulate on December 31 runs from """ + str(LA_SAAQ.index.min()) + r""" to """ + str(TW_LAST) + r""": """ + n(LA_SAAQ[LA_SAAQ.index.min()]) + r""" vehicles in """ + str(LA_SAAQ.index.min()) + r""", """ + n(LA_SAAQ[2011]) + r""" in 2011 and """ + n(LA_SAAQ[TW_LAST]) + r""" in """ + str(TW_LAST) + r""". From 2011 it is counted in the open data and, for 2023--""" + str(TW_LAST) + r""", read in the SAAQ's published tables (file 03.06.35334); in each year from 2011 to 2024 it equals this repository's count for the municipality of Laval. The years before 2011 come from three editions of the SAAQ's yearly report (\emph{Bilan 2003}, \emph{Bilan 2007} and \emph{Bilan 2011}), tested by the rule of section~\ref{sec:island}: in the """ + str(LVT["overlap_n"]) + r""" edition-years that the SAAQ's editions share with the open data (""" + str(min(LVT["overlap_years"])) + "--" + str(max(LVT["overlap_years"])) + r""") the total is the same in every one, and in the years common to two successive editions (""" + lst(LVT["chain_years"]) + r""") the totals differ by at most """ + str(LVT["chain_total_max"]) + r""" vehicle. It is one tested series. Before """ + str(LA_SAAQ.index.min()) + r""" the figures found are of other kinds, for the units the sources print, and none shares a year with the tested series:
\begin{itemize}
\item \emph{""" + rg(LA_REGIE.index) + r"""}: the Régie's report of 1990 (Tableau 32), vehicles in circulation by region of residence, « Région de résidence: LAVAL »: """ + n(LA_REGIE.iloc[0]) + r""" to """ + n(LA_REGIE.iloc[-1]) + r""".
\item \emph{""" + runs(LA_RESID.index) + r"""}: the row of the county of Laval in the federal reports (catalogue 53-203), vehicles by the owner's residence: """ + lst([n(x) for x in LA_RESID]) + r""".
\item \emph{""" + runs(LA_OFFICE.index) + r"""}: the same county row, when the reports count licences by issuing office and not by the owner's residence: """ + n(LA_OFFICE.iloc[0]) + r""" in """ + str(LA_OFFICE.index[0]) + r""", """ + n(LA_OFFICE.iloc[-2]) + r""" in """ + str(LA_OFFICE.index[-2]) + r""" and """ + n(LA_OFFICE.iloc[-1]) + r""" in """ + str(LA_OFFICE.index[-1]) + r""".
\item \emph{""" + runs(LA_JES.index) + r"""}: a row « Ile-Jésus » of the federal reports (catalogue 53-201), trailers included: """ + lst([n(x) for x in LA_JES]) + r""".
\item \emph{""" + str(LA_FIRST) + "--" + str(LA_SUMF.index.max()) + r"""}: sums made for this record of the row of the county of Laval, which the yearbook's table gives « à l'exception des cités et villes », and of the rows of the towns printed apart (Laval-des-Rapides, Laval-sur-le-Lac and Sainte-Rose, with Plage Laval from """ + str(LA_PLAGE) + r"""): """ + n(LA_SUMY.iloc[0]) + r""" in """ + str(LA_FIRST) + r""" and """ + n(LA_SUMF.iloc[-1]) + r""" in """ + str(LA_SUMF.index.max()) + r""". For """ + rg(LA_SUMY.index) + r""" the rows are those of Québec's \emph{Annuaire statistique}, read by eye by a reader only; for """ + rg(LA_SUMF.index) + r""" those of the federal reports, read by eye on the scanned pages.
\item \emph{""" + rg(LA_FOUR.index) + r"""}: Statistics Canada's row « Laval » (catalogue 53-219), automobiles, trucks and buses. In """ + str(LVT["federal_year"]) + r""" its total, """ + n(LVT["federal_total"]) + r""", equals the sum of the same categories in the SAAQ's report (""" + n(LVT["saaq_same_categories"]) + r"""), beside """ + n(LVT["saaq_all_that_year"]) + r""" vehicles of all kinds: as for the island, it is another measure. It is drawn and is not used.
\end{itemize}

""" + hfig("laval-and-two-islands", "laval_values", "Motor vehicles registered in Laval, " + rg(LV.index) + ": the figures found, by kind of count, and the value used each year. Dashed: a model. An interpolated value is a model, not a count and never a forecast.", "fig:laval") + r"""

\emph{The value used each year (Figure~\ref{fig:laval}).} In """ + str(LSM["laval_counts"]) + r""" of the """ + str(len(LV)) + r""" years the value is a figure as printed: """ + runs(LV.index[LA_COUNT]) + r""". In the other """ + str(LSM["laval_models"]) + r""" years no count for Laval was found in the sources read and the value is a model. For """ + runs(LA_BEFORE) + r""" (""" + str(len(LA_BEFORE)) + r""" years) it is the island of Montréal's value of the year multiplied by Laval's share of """ + str(LA_FIRST) + r""" (""" + n(LV.value[LA_FIRST]) + r""" against the island's """ + n(TW.island[LA_FIRST]) + r"""). For """ + runs(LA_INTERP) + r""" (""" + str(len(LA_INTERP)) + r""" years) it is an interpolation between the neighbouring counts, a shape-preserving piecewise cubic curve on the logarithm, the rule used for the island. Over """ + str(LA_RESID.index.max() + 1) + "--" + str(LA_REGIE.index.min() - 1) + r""", the longest gap, the curve runs from """ + n(LV.value[LA_RESID.index.max()]) + r""" to """ + n(LV.value[LA_REGIE.index.min()]) + r""" and carries no information on the shape of the growth between them.

""" + hfig("laval-and-two-islands", "two_islands_values", "The island of Montréal and Laval, " + rg(TW.index) + ": each part and the total, as shown each year in the video. Solid: a published count (for the total, both parts counts or the modelled part under 5~\\%). Dashed: a model, in whole or in part.", "fig:twoislands") + r"""

\emph{The island of Montréal and Laval (Figure~\ref{fig:twoislands}).} The island's part is the value shown in the video of the island: a published count in """ + str(int((TW.island_status == hl.COUNT).sum()) + len(LA_COMBINED)) + r""" years and an interpolated value in the others (\texttt{video-cars-in-montreal-1899-2025/README.md}). The total is the sum of the two parts, except in """ + runs(LA_COMBINED) + r""" (below). A year of the total is called a published count where both parts are counts, or where one part is a model and is under 5~\% of the total; the table names that part and its share. By that rule """ + str(int(TW_SHOWN.eq("published count").sum())) + r""" of the """ + str(len(TW)) + r""" years are published counts; in """ + str(len(TW_NAMED)) + r""" of them (""" + runs(TW_NAMED.index) + r""") Laval's part is a model, """ + p(TW_NAMED.modelled_share_pct.max(), 2) + r"""~\% of the total. In """ + str(len(TW_MIXED)) + r""" years one part is a count and the other a model of 5~\% or more: """ + runs(TW_MIX_ISL.index) + r""", where the island's part is the model, and """ + runs(TW_MIX_LAV.index) + r""", where Laval's is (""" + p(TW_MIX_LAV.modelled_share_pct.iloc[0], 2) + r"""~\% of the total). In """ + str(len(TW_BOTH)) + r""" years (""" + runs(TW_BOTH.index) + r""") both parts are models. The value for the island of Montréal and Laval is """ + n(TW.total[LA_FIRST]) + r""" in """ + str(LA_FIRST) + r""", """ + n(TW.total[LA_REGIE.index.min()]) + r""" in """ + str(LA_REGIE.index.min()) + r""", """ + n(TW.total[TW_PEAK]) + r""" in """ + str(TW_PEAK) + r""", the highest, and """ + n(TW.total[TW_LAST]) + r""" in """ + str(TW_LAST) + r""" (the island """ + n(TW.island[TW_LAST]) + r""", Laval """ + n(TW.laval[TW_LAST]) + r"""). The counts behind these values are of several kinds and are not one series; the solid stretches of the figure are not a tested series either, except from """ + str(LA_SAAQ.index.min()) + r""".

\emph{Limits of these two figures.}
\begin{itemize}
\item \emph{One row for the two islands, """ + runs(LA_COMBINED) + r""".} The federal reports print a single row, « Iles-de-Montréal \& Jésus ». The total shown is that row and nothing is added for Laval; the split between the two parts (Laval's part an interpolation between """ + str(min(LA_COMBINED) - 1) + r""" and """ + str(max(LA_COMBINED) + 1) + r""", the island's the row less it) is a model, used only to place the dots of the video.
\item \emph{Rows by issuing office.} Laval's rows of """ + runs(LA_OFFICE.index) + r""" and the island's of """ + runs(L_ISL_OFFICE) + r""" count licences issued at offices, not vehicles by the owner's residence. Laval's row is """ + n(LA_OFFICE.iloc[-2]) + r""" in """ + str(LA_OFFICE.index[-2]) + r""" and """ + n(LA_OFFICE.iloc[-1]) + r""" in """ + str(LA_OFFICE.index[-1]) + r""", then """ + n(LA_RESID.iloc[0]) + r""" in """ + str(LA_RESID.index[0]) + r""", the first year by residence: the rise of """ + str(LA_OFFICE.index[-1]) + r""" is kept as the source prints it.
\item \emph{Trailers.} They are included in Laval's figures of """ + runs(LA_TRAILERS) + r""". The row « Ile-Jésus » is """ + n(LA_JES.iloc[0]) + r""" in """ + str(LA_JES.index[0]) + r""" and """ + n(LA_JES.iloc[1]) + r""" in """ + str(LA_JES.index[1]) + r""", after a sum of """ + n(LA_SUMF.iloc[-1]) + r""" for """ + str(LA_SUMF.index.max()) + r""": whether these are counts of the same kind is not established, and the fall of """ + str(LA_JES.index[1]) + r""" is kept as printed.
\item \emph{The territory before the SAAQ's region.} The sums of """ + str(LA_FIRST) + "--" + str(LA_SUMF.index.max()) + r""" add the towns printed apart to a county row that leaves cities and towns out. That the county of Laval was Île Jésus, and that those towns were on it, rests on no document read; the units are named in the table as the sources print them, and no two of them are said here to be the same territory. A row « Laval-de-Montréal » of the yearbook's table of towns is in no sum.
\item \emph{Two readings of one figure.} For """ + LA_ODD_TOWN + r""" in """ + str(LA_ODD_Y) + r""" the yearbook has """ + str(LA_ODD_YB) + r""" and the federal page """ + str(LA_ODD_FED) + r"""; the other """ + str(LVT["towns_n"] - 1) + r""" town figures of """ + rg(LA_SUMY.index) + r""" are the same in both. The sum uses """ + str(LA_ODD_YB) + r""" (""" + n(LA_SUMY[LA_ODD_Y]) + r"""; """ + n(LA_SUMY[LA_ODD_Y] - LA_ODD_YB + LA_ODD_FED) + r""" with the other). The county rows of the federal reports equal the yearbook's in """ + rg(LVT["county_same"]) + r""" and are higher by """ + lst([f"{v} in {y}" for y, v in sorted(LVT["county_other"].items())]) + r""" (cause not established). The yearbook's county rows were read by eye by a reader only.
\item \emph{Another measure, not used.} Statistics Canada's rows of """ + rg(LA_FOUR.index) + r""" are left out, as for the island, so that """ + runs([y for y in LA_INTERP if y > 1988]) + r""" are interpolated between the Régie's total of """ + str(LA_REGIE.index.max()) + r""" and the SAAQ's of """ + str(LA_SAAQ.index.min()) + r""", two counts of different kinds.
\item \emph{Open points.} No figure for Laval, or for a unit that would stand for it, was found for """ + runs(LA_BEFORE) + r""" or for the interpolated years in the sources read; the SAAQ's yearly reports for the years before """ + str(LA_SAAQ.index.min()) + r""" other than the three editions named were not read. Laval's total rises by """ + n(LA_SAAQ[2010] - LA_SAAQ[2009]) + r""" vehicles in 2010 ($+$""" + p(100 * (LA_SAAQ[2010] / LA_SAAQ[2009] - 1)) + r"""~\%), against """ + n(LA_SAAQ[2009] - LA_SAAQ[2008]) + r""" in 2009 and """ + n(LA_SAAQ[2011] - LA_SAAQ[2010]) + r""" in 2011; what that step is is not established.
\end{itemize}

""")

NOTE = r"""\documentclass[10.5pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[scaled=0.95]{helvet}\renewcommand{\familydefault}{\sfdefault}
\usepackage[a4paper,margin=2.2cm]{geometry}\usepackage{graphicx,booktabs,amsmath,caption,xcolor,enumitem,array,float,fancyhdr}\usepackage[hidelinks]{hyperref}
\captionsetup{font=small,labelfont=bf}\setlength{\parskip}{0.5em}\setlength{\parindent}{0pt}\setlist{itemsep=2pt,topsep=3pt}
\pagestyle{fancy}\fancyhf{}\fancyfoot[C]{\small\thepage}\renewcommand{\headrulewidth}{0pt}""" + DRAFT + r"""
\title{\textbf{Vehicle registrations in Québec, 2011--2024}\\[4pt]\large Joining the SAAQ's open data with the files released under the access Act,\\ with the SAAQ's published tables for 2023--2025 and the historical record for Montréal}
\author{Rick Hoge, PhD}\date{""" + now.strftime("%B %-d, %Y") + r""" \quad {\small """ + TAG + r"""}}
\begin{document}\maketitle\thispagestyle{fancy}

\section*{Summary for a general reader}
""" + tex(LAY) + r"""

""" + nfig("montreal-automobiles", "montreal_automobiles", "Overview: vehicles registered in the municipality of Montréal, 2011--2024. The 2023 and 2024 counts of automobiles and light trucks are inferred.") + r"""
\newpage

\section*{Abstract}
The Société de l'assurance automobile du Québec (SAAQ) published one record per registered vehicle for each year from 2011 to 2022, with the vehicle's class, type, make, model, model year, net mass, fuel and municipality. The files it released for 2023 and 2024 under the access Act carry seven columns: year, make, model, model year, municipality, region and the first three characters of the postal code (FSA). This note describes a pipeline that joins the two sources: the release's make and model strings are mapped by stated rules onto the codes of the open data (""" + p(lvl[(2023, "make and model")]) + r"""~\% of the 2023 vehicles and """ + p(lvl[(2024, "make and model")]) + r"""~\% of the 2024 vehicles resolved to make and model), and the vehicle type is inferred from make, model and model year as an expected count. Applied to each published year from the years before it, the inferred count of automobiles and light trucks in the municipality of Montréal differs from the published count by """ + p(aum.min(), 2) + r"""~\% to """ + p(aum.max(), 2) + r"""~\% (""" + str(len(aum)) + r""" tests); electric vehicles are under-counted by """ + p(abs(fr("L", 1)[1])) + r"""~\% to """ + p(abs(fr("L", 2)[0])) + r"""~\%. On July 20, 2026 the SAAQ released under the Act, to another requester (file 03.06.35334), its own tables of the vehicles in circulation on December 31 of 2023, 2024 and 2025 by administrative region, type of use, type of vehicle and fuel. For Québec this note uses those published counts. Set against them, the inferred count of automobiles and light trucks is """ + ab(cd(QC, AUG, AUG, 2023), 2) + r"""~\% and """ + ab(cd(QC, AUG, AUG, 2024), 2) + r"""~\% high for Québec (2023, 2024) and """ + ab(cd(ISL, AUG, AUG, 2023), 2) + r"""~\% and """ + ab(cd(ISL, AUG, AUG, 2024), 2) + r"""~\% high for the island of Montréal; the inferred count of electric vehicles in Québec is """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low for 2023 and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low for 2024. No count by type or fuel is published for a municipality or a postal area after 2022: those figures remain inferred. Results: the municipality of Montréal had """ + n(mau[2011]) + r""" automobiles and light trucks in 2011, """ + n(mau[2021]) + r""" in 2021, """ + n(mau[2022]) + r""" in 2022 (published), and """ + n(mau[2023]) + r""" and """ + n(mau[2024]) + r""" in 2023 and 2024 (inferred); Québec had """ + n(evq.L[2022]) + r""" electric vehicles in 2022 and """ + n(pqa.L[2023]) + r""", """ + n(pqa.L[2024]) + r""" and """ + n(pqa.L[2025]) + r""" in 2023, 2024 and 2025 (published); half of the automobiles registered in Québec at age 3 remain at """ + str(half[PER[0]]) + r""" years in """ + PER[0].replace(" to ", "--") + r""" and at """ + str(half[PER[2]]) + r""" years in """ + PER[2].replace(" to ", "--") + r"""; the mean net mass of Montréal's automobiles rises from """ + n(mam.mean_kg[2011]) + r""" to """ + n(mam.mean_kg[2022]) + r"""~kg (2011--2022); in the FSAs H4A and H4B there are """ + p(v24.loc["H4A"].au_per_household, 2) + r""" and """ + p(v24.loc["H4B"].au_per_household, 2) + r""" automobiles and light trucks per household in 2024, against a median of """ + p(isl.au_per_household.median(), 2) + r""" for the """ + str(len(isl)) + r""" FSAs beginning with H. For the island of Montréal (the SAAQ's administrative region 06, a larger territory than the municipality) the note also sets out the counts published by the SAAQ back to """ + str(I0) + r""" (""" + n(IA[I0]) + r""" vehicles in """ + str(I0) + r""", """ + n(IA[IPEAK]) + r""" in """ + str(IPEAK) + r""" and """ + n(IA[I1]) + r""" in """ + str(I1) + r"""), the same per 1{,}000 residents, and the official counts of other kinds found back to """ + str(LC.index.min()) + r""", which are shown side by side and not joined. The files count vehicles owned, businesses included; they carry no distance driven and no place of parking.

\tableofcontents

\section{Sources}
\begin{tabular}{@{}p{1.9cm}p{6.2cm}p{7.2cm}@{}}\toprule
Years & Source & Columns \\\midrule
2011--2022 & SAAQ open data, « Véhicules en circulation » (Données Québec, CC BY 4.0), vehicles authorized to circulate on December 31; files as revised by the SAAQ on December 18, 2023 & class, type, make, model, model year, net mass, cylinders, displacement, axles, colour, fuel (from 2017), region, MRC, municipality code \\[4pt]
2023--2024 & Files released by the SAAQ under the access Act, file 03.06.34729 (decision of September 17, 2025) & year, make, model, model year, municipality name, region, FSA \\[4pt]
2023--2025 & Tables released by the SAAQ under the access Act to another requester, file 03.06.35334 (reply of July 20, 2026), posted by the SAAQ on its website & counts, not one row per vehicle: vehicles authorized to circulate on December 31, by administrative region of the owner's residence, type of use, type of vehicle and fuel; no municipality, no FSA, no make, model or model year \\[4pt]
2011--2022 & SAAQ open data, « Permis de conduire » (CC BY 4.0), licence holders on June 1 & age band, sex, MRC, region, licence type and classes, experience \\\bottomrule
\end{tabular}

The vehicle files hold """ + n(ing.n_rows[2011]) + r""" rows for 2011, """ + n(ing.n_rows[2022]) + r""" for 2022, """ + n(ing.n_rows[2023]) + r""" for 2023 and """ + n(ing.n_rows[2024]) + r""" for 2024. The open-data portal holds no vehicle file after 2022; its note reads « Les données ont été révisées pour respecter les nouvelles dispositions de la loi 25 protégeant la vie privée des Québécois ». The request of August 26, 2025 asked for the columns of the 2022 file with the FSA added; the decision cites section 53 of the Act for the columns withheld. Asked by the author why the portal holds nothing after 2022, the SAAQ's open-data team replied on October 22, 2024: « L'équipe est actuellement à définir la nouvelle solution pour produire ces informations à la suite de notre migration de systèmes de 2023 »; on April 2, 2025: « Il y a encore certaines décisions qui doivent être prises sur les règles de nettoyage à appliquer aux données »; and on October 1, 2025: « les versions 2023 et 2024 ne sont pas encore disponibles sur notre site et nous n'avons pas d'échéance quant à leurs disponibilités ». A request for the licence files of 2023 and 2024 (file 03.06.34793) was refused on October 24, 2025 under section 15 of the Act; the note enclosed with the decision states that those data « sont en cours de validation et de correction (redressements) », that « un délai d'au moins trois mois est requis » and that « une publication sur le site web de Données Québec dans un nouveau format est prévue par la suite ». On November 10, 2026 the portal's vehicle and licence datasets still end in 2022.

On July 20, 2026 the SAAQ released under the Act, to another requester (file 03.06.35334), one table for each of 2023, 2024 and 2025: the vehicles authorized to circulate on December 31 by administrative region of the owner's residence, type of use, type of vehicle and fuel. The reply was posted by the SAAQ on its website; it is reproduced unmodified in this repository, with the table read from it, in the folder \texttt{saaq-released-tables-03.06.35334/}. The tables count the same vehicles as the files used here: the total for Québec is """ + n(pqa["all"][2023]) + r""" for 2023, the number of rows of the released file; """ + n(pqa["all"][2024]) + r""" for 2024, """ + n(pqa["all"][2024] - ing.n_rows[2024]) + r""" more than the file; and """ + n(pqa["all"][2025]) + r""" for 2025, a year for which no file is held. The tables give regions, not municipalities or postal areas. In this note a count by type or by fuel for Québec for 2023, 2024 or 2025 is a published count from these tables, with two exceptions that are labelled: the comparison of section 3.2, and the retention of vehicles by model year in section~\ref{sec:age}, which the tables cannot give. A count by type or by fuel for 2023 or 2024 for a municipality or a postal area is inferred (section 2.3). « Automobiles and light trucks » in the tables are the rows « Automobile ou camion léger » of the four types of use; the few automobiles that the open data class under « autres » cannot be separated in the tables and are not in that count.

The historical series of sections~\ref{sec:island} to~\ref{sec:long} were assembled from published sources read on the page, which are named here and are not reproduced in the repository: SAAQ, \emph{Bilan 2003 : accidents, parc automobile et permis de conduire} (Tableau 86); the SAAQ's table « Nombre de véhicules en circulation selon le lieu de résidence du propriétaire, agglomération de Montréal », 2000--2020, republished by the Ville de Montréal (Montréal en statistiques); Régie de l'assurance automobile du Québec, \emph{Statistiques du parc des véhicules routiers au Québec, 1970-1988} (1990, Tableau 31); Statistics Canada and the Dominion Bureau of Statistics, yearly reports of motor vehicle registrations (catalogues 53-201, 53-203 and 53-219); Québec, Bureau des statistiques, \emph{Annuaire statistique}, volumes of """ + YB_VOLS[0] + r""" to """ + YB_VOLS[1] + r""" (the tables of motor vehicles registered in the cities, the towns and the counties; BAnQ numérique); the annual reports of Québec's ministère des Transports et Communications (1964-65 to 1969) and ministère des Transports (1970 and 1971-72), table « Immatriculation (par comté) des véhicules automobiles »; D.~Veilleux, PhD thesis, McGill University, 1998, Tableau 2.2, p.~120 (a secondary source, for the island in """ + yy(L_THESIS) + r"""); Institut de la statistique du Québec, population estimates of July 1 for the administrative regions (all ages from 1986; by age from 1996) and for the municipalities of 25{,}000 residents and over; Statutes of Québec, 4 Éd.~VII, chap.~30 (1904) and 6 Éd.~VII, chap.~13 (1906); Gazette municipale de Montréal, April 25, 1904; Ville de Montréal, Encyclopédie du MEM; \emph{La Patrie} of November 22, 1899 (BAnQ numérique); and \emph{Album universel} of May 9, 1903 (Canadiana). The folder \texttt{history/} of the repository gives, for each, the table and page, a link where one exists, how it was read (on the page; by eye on a scanned page; or through a secondary source) and the tests run before a source was joined to another. The figures for Laval of section~\ref{sec:laval} come from the same federal reports and the same yearbook (volumes of """ + str(LA_SUMY.index.min() + 1) + r""" to """ + str(LA_SUMY.index.max() + 1) + r"""), from the Régie's report of 1990 (Tableau 32), and from the SAAQ's \emph{Bilan 2003}, \emph{Bilan 2007} and \emph{Bilan 2011} (rows « Laval (13) »); they are listed in the same folder.

Other sources: Statistics Canada, 2021 Census profile by forward sortation area (catalogue 98-401-X2021013), by dissemination area (98-401-X2021006) and by census subdivision (98-401-X2021020); Institut de la statistique du Québec, geographic codes (July 31, 2025); postal-code points (Service Objects, March 2024) and FSA polygons (DMTI Spatial, CanMap Postal Code Suite v2024.3), both under licence.

\section{Method}
\subsection{One vocabulary of makes and models}
The open data write makes and models as codes of at most five characters. The release mixes those codes with full names, other abbreviations and misspellings (more than 7{,}000 make strings against 418 codes). As released, """ + p(exact[2023]) + r"""~\% of the 2023 vehicles and """ + p(exact[2024]) + r"""~\% of the 2024 vehicles carry a make and model in the open data's main spelling. The rules, applied in a fixed order, are: the first five characters; punctuation removed; two short alias tables written by hand, each entry with its basis; a prefix that designates one code almost alone; and a trim or variant suffix removed. Nothing is matched by similarity of strings. After the rules, """ + p(lvl[(2023, "make and model")]) + r"""~\% and """ + p(lvl[(2024, "make and model")]) + r"""~\% of vehicles are resolved to make and model, """ + p(lvl[(2023, "make only")]) + r"""~\% and """ + p(lvl[(2024, "make only")]) + r"""~\% to the make only, and """ + p(lvl[(2023, "unresolved")]) + r"""~\% and """ + p(lvl[(2024, "unresolved")]) + r"""~\% stay unresolved.

Two things were found in the course of this step. The open data hold rare variants of their own codes (16 vehicles under HONDA \texttt{CRV} beside 1.1 million under \texttt{CR-V}); codes equal but for punctuation are taken as one model. And some codes designate other vehicles in the release than in the open data: the curators had merged DODGE \texttt{CARAV} into \texttt{GRAND}, for example. These are detected from the vehicles of model year 2021 or earlier, whose number under a code cannot grow after 2022; """ + str(len(moved)) + r""" such codes (""" + n(moved.vehicles_2023.sum()) + r""" vehicles in 2023) are reassigned to the code whose vehicles are missing in the same numbers, model year by model year.

\subsection{Municipalities}
The open data give a municipality code and the release a name with its region. The names are linked to the codes through the ISQ's geographic codes for """ + p(mm_s["matched"]) + r"""~\% of the 2024 vehicles; a name carried by two municipalities of the same region is left unlinked.

\subsection{Type and fuel as expected counts}
The open data of 2020--2022 give, for each make, model and model year, how many vehicles are of each type. A vehicle of 2023--2024 contributes to each type in those proportions. The key is the most specific one found: make, model and model year (""" + p(il[(2023, 1)]) + r"""~\% of the 2023 vehicles, """ + p(il[(2024, 1)]) + r"""~\% of 2024), then make and model on recent model years, make and model, make and model year, and make. Vehicles matching no key stay unassigned (""" + p(il[(2023, 6)]) + r"""~\% and """ + p(il[(2024, 6)]) + r"""~\%). The class (personal or commercial use) is not inferred: it describes the use made of a vehicle. The SAAQ's tables of 2023--2025 give the type of use for Québec and for each region, not for a municipality.

\section{The method tested}
\subsection{On the published years to 2022}
Each published year is reduced to the seven columns of the release, inferred from the three years ending one or two years earlier, and compared with the published type and fuel.

""" + nfig("holdout-error", "holdout_error", "Inferred against published counts of automobiles and light trucks, by year.") + r"""

\begin{center}\begin{tabular}{@{}lr@{}}\toprule
Quantity inferred & Difference from the published count \\\midrule
Automobiles and light trucks, Montréal (""" + str(len(aum)) + r""" tests) & $+$""" + p(aum.min(), 2) + r"""~\% to $+$""" + p(aum.max(), 2) + r"""~\% \\
Automobiles and light trucks, Québec & """ + p(auq.min(), 2) + r"""~\% to $+$""" + p(auq.max(), 2) + r"""~\% \\
Same, by municipality, 2022: under 1{,}000 vehicles & median """ + p(hm.loc["under 1,000", "median_abs_pct_error"], 2) + r"""~\% \\
Same, by municipality, 2022: 10{,}000 to 99{,}999 & median """ + p(hm.loc["10,000-99,999", "median_abs_pct_error"], 2) + r"""~\% \\\midrule
Gasoline, Québec, one year ahead & """ + p(fr("E", 1)[0], 2) + r"""~\% to """ + p(fr("E", 1)[1], 2) + r"""~\% \\
Electric, Québec, one year ahead & """ + p(fr("L", 1)[0]) + r"""~\% to """ + p(fr("L", 1)[1]) + r"""~\% \\
Electric, Québec, two years ahead & """ + p(fr("L", 2)[0]) + r"""~\% to """ + p(fr("L", 2)[1]) + r"""~\% \\
Plug-in hybrid, Québec, one year ahead & """ + p(fr("W", 1)[0]) + r"""~\% to $+$""" + p(fr("W", 1)[1]) + r"""~\% \\\bottomrule
\end{tabular}\end{center}

Type is recovered to a fraction of one per cent. Electric vehicles are under-counted because the newest model years are absent from the reference. The test uses the open data's own codes: it does not measure the effect of the release's unedited codes, which is the subject of the vocabulary step. A second check is the comparison with the 2025 SAAQAnalyzer application: of """ + str(len(rc)) + r""" legend values recomputed here, """ + str(int((rc.difference == 0).sum())) + r""" are identical, and the other differs by """ + str(int(abs(rc.difference).max())) + r""" vehicles with an invalid model year.

\subsection{The inference against the SAAQ's published counts}
The SAAQ's tables for 2023 and 2024 (section 1) give, for Québec and for each administrative region, the counts that the inference was built to estimate. Table~\ref{tab:cmp} sets the published count beside the inferred one, with the same vehicles on both sides. For the island of Montréal (the SAAQ's region 06) the inferred figure is the sum of the municipalities whose code begins with 66.

\begin{table}[!tb]\centering\small\begin{tabular}{@{}lrrrrrr@{}}""" + CMPHEAD + r"\multicolumn{7}{@{}l}{\textbf{Québec}} \\" + "\n" + "\n".join(cmprow(DECKLAB[r[0]], *r[1:]) for r in CMPROWS[:9]) + "\n" + r"\midrule\multicolumn{7}{@{}l}{\textbf{Island of Montréal (the SAAQ's region 06)}} \\" + "\n" + "\n".join(cmprow(DECKLAB[r[0]], *r[1:]) for r in CMPROWS[9:]) + r"""
\bottomrule\end{tabular}
\caption{The SAAQ's published counts of 2023 and 2024 beside the counts inferred from make, model and model year. \%: inferred count against published count. Published: SAAQ, tables released under the access Act to another requester, file 03.06.35334. The whole table is in \texttt{inference\_vs\_published.csv}.}\label{tab:cmp}\end{table}

The inferred count of automobiles and light trucks is within """ + ab(au_max) + r"""~\% of the published count, for Québec and for the island of Montréal, in both years. The inferred count of electric vehicles in Québec is """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low for 2023, one year after the last year of the reference, and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low for 2024, two years after it; the tests of section 3.1 gave """ + p(abs(fr("L", 1)[1]), 0) + r""" to """ + p(abs(fr("L", 1)[0]), 0) + r"""~\% low one year ahead and """ + p(abs(fr("L", 2)[1]), 0) + r""" to """ + p(abs(fr("L", 2)[0]), 0) + r"""~\% low two years ahead. Plug-in hybrids are """ + ab(cd(QC, "plug-in hybrid", ALLV, 2023), 0) + r"""~\% and """ + ab(cd(QC, "plug-in hybrid", ALLV, 2024), 0) + r"""~\% low and hybrids """ + ab(cd(QC, "hybrid", ALLV, 2023), 0) + r"""~\% and """ + ab(cd(QC, "hybrid", ALLV, 2024), 0) + r"""~\% low. Among automobiles and light trucks, the inferred count of gasoline vehicles is """ + ab(cd(QC, "gasoline", AUG, 2023)) + r"""~\% high for 2023 and """ + ab(cd(QC, "gasoline", AUG, 2024)) + r"""~\% high for 2024; for 2024 that excess (""" + n(cmpt.loc[(QC, "gasoline", AUG, 2024), "inferred_minus_published"]) + r""" vehicles) is close to the sum of the shortfalls of the electric, plug-in hybrid, hybrid and diesel counts (""" + n(-sum(cmpt.loc[(QC, f_, AUG, 2024), "inferred_minus_published"] for f_ in ("electric", "plug-in hybrid", "hybrid", "diesel"))) + r"""). On the island of Montréal the inferred count of electric vehicles is """ + ab(cd(ISL, "electric", ALLV, 2023)) + r"""~\% and """ + ab(cd(ISL, "electric", ALLV, 2024)) + r"""~\% low.

\emph{Revision of December 6, 2026.} This comparison was made after the SAAQ's published counts were seen, and nothing in the inference was changed. Until this revision the note gave inferred figures for Québec for 2023 and 2024. They are replaced by the published counts, and 2025 is added: electric vehicles in Québec, 2023, """ + n(cmpt.loc[(QC, "electric", ALLV, 2023), "inferred"]) + r""" inferred, """ + n(pqa.L[2023]) + r""" published; 2024, """ + n(cmpt.loc[(QC, "electric", ALLV, 2024), "inferred"]) + r""" inferred, """ + n(pqa.L[2024]) + r""" published; gasoline automobiles and light trucks in Québec, 2024, """ + n(cmpt.loc[(QC, "gasoline", AUG, 2024), "inferred"]) + r""" inferred, """ + n(pqu.E[2024]) + r""" published; automobiles and light trucks in Québec, 2024, """ + n(cmpt.loc[(QC, AUG, AUG, 2024), "inferred"]) + r""" inferred, """ + n(pqu["all"][2024]) + r""" published. The figures for the municipality of Montréal, the other municipalities and the postal areas for 2023 and 2024 are unchanged and remain inferred, because nothing is published for them: the differences in Table~\ref{tab:cmp} are the measured error of the same method for Québec and for the island, not for a municipality.

\section{Results}
\subsection{Montréal, 2011--2024}\label{sec:montreal}
The counts are shown in Figure~1.
\begin{center}\begin{tabular}{@{}lrrrrr@{}}\toprule
Municipality of Montréal & 2011 & 2021 & 2022 & 2023 & 2024 \\\midrule
All vehicles (released) & """ + " & ".join(n(allv[y]) for y in (2011, 2021, 2022, 2023, 2024)) + r""" \\
Automobiles and light trucks & """ + " & ".join(n(mau[y]) for y in (2011, 2021, 2022)) + r""" & \textit{""" + n(mau[2023]) + r"""} & \textit{""" + n(mau[2024]) + r"""} \\\bottomrule
\end{tabular}\\[2pt]{\footnotesize Italic: inferred.}\end{center}

From 2011 to 2021 the municipality gained """ + n(mau[2021] - mau[2011]) + r""" automobiles and light trucks ($+$""" + p(100 * (mau[2021] / mau[2011] - 1)) + r"""~\%). The published count of 2022 is """ + n(mau[2021] - mau[2022]) + r""" lower than that of 2021, and the count of all vehicles falls by """ + n(allv[2021] - allv[2022]) + r""" the same year; the reason is not established here. The inferred counts of 2023 and 2024 stand """ + n(mau[2023] - mau[2021]) + r""" and """ + n(mau[2024] - mau[2021]) + r""" above 2021. Nothing is published for the municipality after 2022; on the island of Montréal (the SAAQ's region 06, which is the municipality of Montréal and the fifteen other municipalities of the island) the published count of automobiles and light trucks, """ + n(piu["all"][2023]) + r""" in 2023 and """ + n(piu["all"][2024]) + r""" in 2024, is within """ + ab(au_max) + r"""~\% of the count the same inference gives for the island (""" + n(cmpt.loc[(ISL, AUG, AUG, 2023), "inferred"]) + r""" and """ + n(cmpt.loc[(ISL, AUG, AUG, 2024), "inferred"]) + r"""). Per 1{,}000 residents of the municipality, there were """ + p(pr.per_1000_residents[2016], 0) + r""" automobiles and light trucks at the 2016 Census and """ + p(pr.per_1000_residents[2021], 0) + r""" at the 2021 Census.

""" + nfig("trend-scenario", "trend_scenario", "The straight line through the counts of 2011--2021, carried to 2035, and the later counts.", 0.9) + r"""

Growth since 2021 has been slower than in the previous decade, in Montréal and in most of the large cities of Québec (Figure~\ref{fig:growth}). The number of automobiles and light trucks grew by """ + p(gc.pct_per_year_2011_2016["Montréal"], 2) + r"""~\% a year in Montréal from 2011 to 2016, """ + p(gc.pct_per_year_2016_2021["Montréal"], 2) + r"""~\% from 2016 to 2021 and """ + p(gc.pct_per_year_2021_2024["Montréal"], 2) + r"""~\% from 2021 to 2024; in Laval the three rates are """ + ", ".join(p(gc[c]["Laval"], 2) for c in gc.columns[:3]) + r"""~\%, in Longueuil """ + ", ".join(p(gc[c]["Longueuil"], 2) for c in gc.columns[:3]) + r"""~\%, in Gatineau """ + ", ".join(p(gc[c]["Gatineau"], 2) for c in gc.columns[:3]) + r"""~\%, in the city of Québec """ + ", ".join(p(gc[c]["Québec (city)"], 2) for c in gc.columns[:3]) + r"""~\%, and in the rest of Québec """ + ", ".join(p(gc[c]["Rest of Québec"], 2) for c in gc.columns[:3]) + r"""~\%. For the five cities the last period ends with inferred counts; the rate for the rest of Québec uses the published count of the province less those five inferred counts. For Québec as a whole the counts are published throughout, and the three rates are """ + ", ".join(p(gc[c]["All of Québec"], 2) for c in gc.columns[:3]) + r"""~\%: there were """ + n(gc.vehicles_2021["All of Québec"]) + r""" automobiles and light trucks in 2021 and """ + n(pqu["all"][2024]) + r""" in 2024. The published counts of 2023 and 2025 are """ + n(pqu["all"][2023]) + r""" and """ + n(pqu["all"][2025]) + r""". The last period spans the change from one source to the other. The cause of the slower growth is not established here: it appears at the same time in several cities and in the province as a whole.

\begin{figure}[H]\centering\includegraphics[width=0.9\linewidth]{""" + str(FIG / "growth-by-city" / "growth_by_city_en.png") + r"""}\caption{Yearly growth in automobiles and light trucks, by period.}\label{fig:growth}\end{figure}

A straight line through the published counts of 2011--2021 adds """ + n(per_year) + r""" vehicles a year. It is not a forecast. The published count of 2022 is """ + n(abs(sc.count_minus_trend[2022])) + r""" below it, and the inferred count of 2024 is """ + n(abs(sc.count_minus_trend[2024])) + r""" below it.

""" + NOTE_HIST + NOTE_LAVAL + r"""\subsection{Age, and how long vehicles stay registered}\label{sec:age}
""" + nfig("age-bands", "age_bands", "Vehicles registered in the municipality of Montréal by age. Nothing is inferred.", 0.9) + nfig("cohort-survival", "cohort_survival", "Share of the automobiles and light trucks registered at age 3 that remain at each later age, Québec.", 0.9) + r"""

Age needs only the model year, which both sources carry. In Montréal the mean age of automobiles and light trucks goes from """ + p(vam.mean_age[2011]) + r""" years in 2011 to """ + p(vam.mean_age[2022]) + r""" in 2022 and """ + p(vam.mean_age[2024]) + r""" in 2024 (the last inferred as to type), and the share aged 10 years or more from """ + p(vam.pct_10_years_or_more[2011], 0) + r"""~\% to """ + p(vam.pct_10_years_or_more[2024], 0) + r"""~\%. Following each model year from one yearly file to the next for Québec as a whole, half of the automobiles and light trucks registered at age 3 remain at """ + ", ".join(f"{half[c]} years in {c.replace(' to ', '--')}" for c in PER) + r"""; at 15 years, """ + ", ".join(f"{p(csq[c][15], 0)}~\\%" for c in PER) + r""" remain. The last period includes the two inferred years, and a vehicle that leaves Québec counts as a departure.

\subsection{Net mass, 2011--2022}
""" + nfig("mass-automobiles", "mass_automobiles", "Net mass of automobiles and light trucks, municipality of Montréal.", 0.9) + r"""

The mean net mass of Montréal's automobiles and light trucks goes from """ + n(mam.mean_kg[2011]) + r"""~kg in 2011 to """ + n(mam.mean_kg[2022]) + r"""~kg in 2022, and the share at 2{,}000~kg or more from """ + p(mam.pct_2000kg_or_more[2011]) + r"""~\% to """ + p(mam.pct_2000kg_or_more[2022]) + r"""~\%. The sum of net mass to the fourth power, the quantity behind the « Road Wear Index » of the 2025 application, is """ + p(mam.fourth_power_total_index[2022], 2) + r""" times its 2011 value in 2022, and its mean per vehicle """ + p(mam.fourth_power_mean_index[2022], 2) + r""" times. Taken over automobiles, trucks, buses and tool vehicles together, that sum follows the heavy vehicles: automobiles are """ + p(mt22.pct_of_vehicles["AU"], 0) + r"""~\% of those vehicles and """ + p(mt22.pct_of_fourth_power["AU"]) + r"""~\% of the sum in 2022. Its one-year drop in 2012 corresponds to the number of buses registered in Montréal: """ + n(bus[2011]) + r""" in the 2011 file, """ + n(bus[2012]) + r""" in 2012, """ + n(bus[2013]) + r""" in 2013. The quantity uses the net mass and no distance driven: it describes the registered fleet, not the wear of a street. The 2023--2024 files carry no mass.

\subsection{Fuel, 2011--2025}
The fuel column exists in the open data from 2017 to 2022. For Québec the counts of 2023, 2024 and 2025 are the published ones of the SAAQ's tables (section 1). Before 2017 the fuel is inferred from make, model and model year using the files of 2017--2019. For the municipality of Montréal, for which nothing is published after 2022, it is inferred for 2023--2024 using the files of 2020--2022. The inferred stretches are drawn dashed. The backward inference, tested on published years for Québec up to three years back, differs from the published count by """ + br("L") + r""" for electric, """ + br("W") + r""" for plug-in hybrid and """ + br("H") + r""" for hybrid; the years 2011--2016 lie up to six years before the files used, beyond what that test covers. The forward inference, set against the published counts for Québec (section 3.2), is """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low for electric vehicles in 2023 and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low in 2024.

""" + nfig("electric", "electric", "Electric, plug-in hybrid and hybrid vehicles registered, all vehicle types. Québec: published counts from 2017 to 2025. Municipality of Montréal: published from 2017 to 2022, inferred for 2023 and 2024.", 0.95) + r"""

In Québec, electric vehicles go from """ + n(evq.L[2017]) + r""" in 2017 to """ + n(evq.L[2022]) + r""" in 2022, """ + n(evq.L[2023]) + r""" in 2023, """ + n(evq.L[2024]) + r""" in 2024 and """ + n(evq.L[2025]) + r""" in 2025; plug-in hybrids from """ + n(evq.W[2017]) + r""" in 2017 to """ + n(evq.W[2022]) + r""" in 2022 and """ + n(evq.W[2025]) + r""" in 2025; and hybrids from """ + n(evq.H[2017]) + r""" to """ + n(evq.H[2022]) + r""" and """ + n(evq.H[2025]) + r""". All of these are published counts. The inferred count for 2011 is """ + n(evq.L[2011]) + r""" electric vehicles in Québec. In the municipality of Montréal, electric vehicles go from """ + n(evm.L[2017]) + r""" in 2017 to """ + n(evm.L[2022]) + r""" in 2022 (published) and """ + n(evm.L[2024]) + r""" in 2024 (inferred). No published count exists for the municipality in 2024; summed over the island of Montréal, the same inference is """ + ab(cd(ISL, "electric", ALLV, 2024)) + r"""~\% below the published count of electric vehicles for the island in 2024 (""" + n(cmpt.loc[(ISL, "electric", ALLV, 2024), "inferred"]) + r""" inferred, """ + n(pia.L[2024]) + r""" published).

""" + nfig("automobile-fuel", "automobile_fuel_quebec", "Automobiles and light trucks by fuel, Québec: counts, and change since 2017. Published counts from 2017 to 2025.", 0.95) + nfig("automobile-fuel", "automobile_fuel_montreal", "The same for the municipality of Montréal, to 2024. The counts of 2023 and 2024 are inferred.", 0.95) + r"""

Among automobiles and light trucks alone, gasoline remains the largest group: """ + n(afq.E[2025]) + r""" in Québec in 2025 against """ + n(afq.L[2025]) + r""" electric (published). Between 2017 and 2022 (published), the number running on gasoline changed by """ + sg(afq.E[2022] - afq.E[2017]) + r""" in Québec and by """ + sg(afm.E[2022] - afm.E[2017]) + r""" in Montréal, while electric automobiles changed by """ + sg(afq.L[2022] - afq.L[2017]) + r""" and """ + sg(afm.L[2022] - afm.L[2017]) + r""", plug-in hybrids by """ + sg(afq.W[2022] - afq.W[2017]) + r""" and """ + sg(afm.W[2022] - afm.W[2017]) + r""", and hybrids by """ + sg(afq.H[2022] - afq.H[2017]) + r""" and """ + sg(afm.H[2022] - afm.H[2017]) + r""". In Québec the published counts of gasoline automobiles and light trucks are """ + n(afq.E[2022]) + r""" in 2022, """ + n(afq.E[2023]) + r""" in 2023, """ + n(afq.E[2024]) + r""" in 2024 and """ + n(afq.E[2025]) + r""" in 2025: a change of """ + sg(afq.E[2024] - afq.E[2022]) + r""" from 2022 to 2024 and of """ + sg(afq.E[2025] - afq.E[2017]) + r""" from 2017 to 2025, while electric automobiles and light trucks changed by """ + sg(afq.L[2025] - afq.L[2017]) + r""" from 2017 to 2025. For Québec the step between 2022 and 2023 joins the open data and the SAAQ's tables.

For the municipality of Montréal the counts by fuel of 2023 and 2024 are inferred, type and fuel together. With the inferred counts of 2024, the change since 2017 is """ + sg(afm.E[2024] - afm.E[2017]) + r""" for gasoline and """ + sg(afm.L[2024] - afm.L[2017]) + r""" for electric. These two figures rest on the inference. Measured for Québec against the published counts, the same inference overstates gasoline automobiles and light trucks, by """ + ab(cd(QC, "gasoline", AUG, 2023)) + r"""~\% in 2023 and """ + ab(cd(QC, "gasoline", AUG, 2024)) + r"""~\% in 2024, and understates electric ones, by """ + ab(cd(QC, "electric", AUG, 2023)) + r"""~\% and """ + ab(cd(QC, "electric", AUG, 2024)) + r"""~\%. An error of the same direction in the municipal figures would mean a larger fall in gasoline vehicles and a larger rise in electric vehicles than the inferred ones; its size for the municipality cannot be measured.

\subsection{By FSA, 2024}
""" + nfig("fsa-maps", "fsa_map_households", "Automobiles and light trucks per household by FSA.") + nfig("fsa-households", "fsa_households", "The same against the share of commuters who drive (2021 Census).", 0.85) + r"""
\begin{center}\begin{tabular}{@{}lrrrrr@{}}\toprule
FSA & Automobiles and light & Households, & Per & Commuters who & Rank from the lowest, \\
 & trucks, 2024 (inferred) & 2021 Census & household & drive (\%) & FSAs in H \\\midrule
""" + "\n".join(fsarow(f).replace("\\\\", r"\\\\") for f in ("H4A", "H4B", "H4V", "H3X")) + r"""
\bottomrule\end{tabular}\end{center}

Rue de Terrebonne's bike lane lies in H4B west of avenue Royal and in H4A east of it. Households are those of Statistics Canada's 2021 Census profile by FSA. An estimate built from dissemination areas shared among FSAs by postal codes, used before that file was on hand, differs from it by """ + p(fc.households_pct_difference.abs().median()) + r"""~\% at the median and by more than """ + p(fc.households_pct_difference.abs().quantile(0.9), 0) + r"""~\% for one FSA in ten (H4A: $+$""" + p(fc.households_pct_difference["H4A"]) + r"""~\%); it is kept only as a comparison (\texttt{fsa\_census\_comparison.csv}). The vehicle count includes vehicles owned by businesses, so an FSA with fleets or dealers stands high, and the ratio is an average that does not say how many households have no vehicle. The median age of the vehicles registered is """ + p(fa.median_age["H4A"], 0) + r""" years in H4A and """ + p(fa.median_age["H4B"], 0) + r""" years in H4B (Figure~\ref{fig:agemap}).

\begin{figure}[H]\centering\includegraphics[width=\linewidth]{""" + str(FIG / "fsa-maps" / "fsa_map_age_en.png") + r"""}\caption{Median age of registered vehicles by FSA. Nothing is inferred.}\label{fig:agemap}\end{figure}

\subsection{Licence holders, 2011--2022}
""" + nfig("licences-vehicles", "licences_vehicles", "Automobiles and light trucks against holders of a passenger-vehicle licence.", 0.95) + nfig("licences-age", "licences_age", "Licence holders on the island of Montréal by age group.", 0.85) + r"""

The licence files give the MRC, not the municipality, so the comparison is made for the island of Montréal (the City and the fifteen other municipalities). On the island there are """ + p(vli.automobiles_per_100_car_licence_holders[2011]) + r""" automobiles and light trucks per 100 holders of a passenger-vehicle licence in 2011 and """ + p(vli.automobiles_per_100_car_licence_holders[2022]) + r""" in 2022; in Québec, """ + p(vlq.automobiles_per_100_car_licence_holders[2011]) + r""" and """ + p(vlq.automobiles_per_100_car_licence_holders[2022]) + r""". Holders aged 65 and over on the island go from """ + n(lag.o[2011]) + r""" to """ + n(lag.o[2022]) + r""", and holders aged 16 to 24 from """ + n(lag.y[2011]) + r""" to """ + n(lag.y[2022]) + r""". These are counts, not rates: no population by age is used. Probationary licences carry no class in the files and are counted as passenger-vehicle licences.

\subsection{Vehicles and the space they occupy}\label{sec:space}
\begin{center}\begin{tabular}{@{}p{8.4cm}rrr@{}}\toprule
 & Vehicles & \multicolumn{2}{r}{Curb, if all on the street} \\
 & & at 5.0 m each & at 6.0 m each \\\midrule
""" + "\n".join(f"{c} & {n(r.vehicles)} & {p(r['curb_km_at_5.0_m'])} km & {p(r['curb_km_at_6.0_m'])} km \\\\" for c, r in st.iterrows()) + r"""
\bottomrule\end{tabular}\end{center}

A registered vehicle is somewhere when it is not moving. The table converts numbers of vehicles into lengths of curb at 5 to 6~m per vehicle. The length is an assumption given as a range, and the files do not say which vehicles are kept on the street or off it: the table is a conversion, not a measurement of parking.

""" + nfig("trend-scenario", "trend_thresholds", "The Montréal series and two hypothetical bounds computed from the City's street network.", 0.92) + r"""

Two hypothetical bounds can be computed for the municipality. \textbf{Parking.} The City's street file (géobase of October 14, 2026) gives """ + n(sb["curb, both sides (km)"]) + r"""~km of curb once autoroutes, bridges, tunnels, ramps and back lanes are left out. Keeping 5~m clear at each end of each block face (an assumption for intersections) leaves """ + n(sb[[x for x in sb.index if x.startswith("curb after 5 m")][0]]) + r"""~km. The City's parking-sign inventory (October 23, 2026) is complete in eleven of the nineteen boroughs; there, stopping or parking is forbidden at all times on """ + p(sb[[x for x in sb.index if x.startswith("share of that curb")][0]]) + r"""~\% of that curb, and the same share is applied to the other boroughs. Two further deductions are made: 3~m on each side of each of the """ + n(sb["hydrants on a curb of the municipality (number)"]) + r""" fire hydrants (Highway Safety Code, art.~386; City file of November 15, 2026), """ + n(sb["curb deducted for hydrants (km)"]) + r"""~km, and 20~m at each of the """ + n(sb["STM bus stops on a curb of the municipality (number)"]) + r""" bus stops of the STM (the length is an assumption; STM file of November 15, 2026), """ + n(sb["curb deducted for bus stops at 20 m each (km)"]) + r"""~km (""" + n(sb["the same at 15 m each (km)"]) + r""" to """ + n(sb["the same at 30 m each (km)"]) + r"""~km at 15 to 30~m); a metre already forbidden is not counted twice. The legal curb that results, """ + n(sb["legal curb (km)"]) + r"""~km, is not one continuous strip: each uninterrupted stretch holds a whole number of vehicles and what is left over is lost. Counted stretch by stretch in the boroughs with a complete inventory (""" + n(sb["uninterrupted legal stretches, boroughs with a complete sign inventory (number)"]) + r""" stretches; whole vehicles are """ + p(sb["whole vehicles as a share of the plain division at 6.0 m (%)"], 1) + r""" to """ + p(sb["whole vehicles as a share of the plain division at 5.0 m (%)"], 1) + r"""~\% of the plain division, and that ratio is applied to the other boroughs), it would hold """ + n(sb["parking bound: vehicles at 6.0 m each"]) + r""" to """ + n(sb["parking bound: vehicles at 5.0 m each"]) + r""" vehicles at 6 to 5~m each. Restrictions by hour, day or permit are not deducted, so the curb really available is lower. Driveways are not deducted either: each takes about one place at the curb and gives at least one private place, which this bound does not count, so the two partly offset. The larger omission is the garages of large apartment buildings, which hold many vehicles behind a single entrance. \textbf{Driving.} OpenStreetMap (Geofabrik extract of November 11, 2026) gives """ + n(sb["travel lanes in the municipality of Montréal (km)"]) + r"""~km of travel lanes, autoroutes included, with the lane count taken from the map for """ + p(sb[[x for x in sb.index if x.startswith("share of those lane")][0]], 0) + r"""~\% of them and from the median of the same class of street for the rest; lanes of parking lots, driveways and back lanes are left out. Full nose to tail, they would hold """ + n(sb["driving bound: vehicles at 8.0 m each"]) + r""" to """ + n(sb["driving bound: vehicles at 6.0 m each"]) + r""" vehicles at 8 to 6~m each. The automobiles and light trucks of 2024 are """ + p(sb["the same as a share of the parking bound at 5.37 m (%)"], 0) + r"""~\% of the first bound at 5.37~m (""" + p(sb["the same as a share of the parking bound at 5.0 m (%)"], 0) + r""" to """ + p(sb["the same as a share of the parking bound at 6.0 m (%)"], 0) + r"""~\% at 5 to 6~m) and """ + p(sb["the same as a share of the driving bound at 7.0 m (%)"], 0) + r"""~\% of the second at 7~m. The length of 5.37~m is the one at which, on rue de Terrebonne, the count of places net of driveway entrances (4~m each, the median length of the curb cuts detected on the City's 2015 LiDAR) and fire hydrants comes within about 1~\% of the consultant's count on the block faces where the street as built and the design retained in the 2023 study place the parking on the same side (139.5 against 138; EXP 2023, Annexe~C; see the corridor note, \emph{Terrebonne-open-sources}, \texttt{2026-terrebonne-corridor-vehicles-and-curb}). \emph{Revision of November 23, 2026:} this central length replaces 5.5~m; the bound at the central length goes from """ + n(sb["parking bound: vehicles at 5.5 m each"]) + r""" to """ + n(sb["parking bound: vehicles at 5.37 m each"]) + r""" vehicles and the share of the 2024 automobiles from """ + p(sb["the same as a share of the parking bound at 5.5 m (%)"], 0) + r""" to """ + p(sb["the same as a share of the parking bound at 5.37 m (%)"], 0) + r"""~\%; the band at 6 to 5~m, the figure and every other number of this note are unchanged. These are limits under stated assumptions, not measurements: vehicles kept off the street are in neither, the registered vehicles are never all on the road at once, vehicles registered elsewhere are not counted, and traffic stops flowing well before every lane is full.

\section{Limits}
\begin{itemize}
\item For Québec, the counts by type and fuel of 2023, 2024 and 2025 are the SAAQ's published ones (tables released under the Act to another requester, file 03.06.35334). For the municipality of Montréal, the other municipalities and the postal areas, type and fuel for 2023--2024 are inferred, because nothing is published for them. Fuel before 2017 is inferred everywhere. The class is not inferred.
\item The measured error of the inference, against the published counts of 2023 and 2024: automobiles and light trucks within """ + ab(au_max) + r"""~\% (Québec and the island of Montréal); electric vehicles in Québec """ + ab(cd(QC, "electric", ALLV, 2023)) + r"""~\% low one year ahead and """ + ab(cd(QC, "electric", ALLV, 2024)) + r"""~\% low two years ahead; gasoline automobiles and light trucks in Québec """ + ab(cd(QC, "gasoline", AUG, 2023)) + r"""~\% and """ + ab(cd(QC, "gasoline", AUG, 2024)) + r"""~\% high. These are measured for the province and the island. The error of a municipal or postal-area figure cannot be measured.
\item The SAAQ's tables give administrative regions. The island of Montréal (region 06) is not the municipality of Montréal, and no figure of one is used for the other.
\item The published count of automobiles and light trucks leaves out the few automobiles that the open data class under « autres »; the step from 2022 to 2023 in a series for Québec joins the open data and the tables.
\item The historical series (sections~\ref{sec:island} to~\ref{sec:long}) were assembled from published tables read on the page. The island's series is tested back to """ + str(P0) + r""" and joined by a chain for """ + rg(Y_CHAIN) + r"""; the federal series of """ + rg(Y_FED) + r""" rests on one shared year; the Régie's years """ + rg(Y_REGIE) + r""" are context only. Nothing was found for """ + str(Y_REGIE.max() + 1) + "--" + str(Y_FED.min() - 1) + r"""; the municipality of Montréal has no published series before """ + str(Y_WB.max() + 1) + r"""; for """ + str(L_ADDR.year.max() + 1) + "--" + str(LCIRC.index.min() - 1) + r""" no count of registered vehicles was found in the sources read.
\item The long record sets side by side counts of different kinds for territories that changed: it is not one series. Its federal figures of """ + str(L_PROV.year.min()) + "--" + str(L_TFED.year.max()) + r""" and the registrar's of """ + lst(REG_READER) + r""" were read by eye on scanned pages, as were the yearbook's figures for the City in """ + runs(YB2_READER) + r"""; the island's figures of """ + str(L_THESIS.year.min()) + "--" + str(L_THESIS.year.max()) + r""" come from a secondary source. No date is established for the first registered vehicle in Montréal.
\item The two figures of section~\ref{sec:laval} show the values used in two videos, in which the years with no count found in the sources read are filled by a model (""" + str(LSM["laval_models"]) + r""" of """ + str(len(LV)) + r""" years for Laval; """ + str(len(TW_MIXED) + len(TW_BOTH)) + r""" years of the total for the island of Montréal and Laval with a modelled part of 5~\% or more): an interpolated value is a model, not a count and never a forecast. Laval's figures before """ + str(LA_SAAQ.index.min()) + r""" are of several kinds, for the units the sources print, and are not a tested series.
\item A rate per 1{,}000 residents moves with the population estimate as much as with the vehicles; the estimates of 2022 to 2024 are revised ones and that of 2025 is provisional. It is not a measure of use.
\item The island's counts of 2021 and 2022 include a commercial fleet registered in the town of Mont-Royal.
\item The two hypothetical limits are computed for the streets of the municipality of Montréal as they are today; the figure that carries them over the long record draws the City and the municipality only, which are not the same territory. Vehicles registered in the island's other towns, and beyond, are also driven and parked in the municipality, in numbers not measured here. The limits are never measurements of parking or of congestion.
\item Mass and licences stop at 2022. By FSA there are two years, so no local trend.
\item Registrations count vehicles owned on December 31, businesses included. They carry no trips, no distance and no place of parking.
\item The open-data files are those revised by the SAAQ on December 18, 2023; what that revision changed is not documented on the portal.
\item The reason for the lower published count of 2022 is not established here.
\end{itemize}

\section*{Reproducing this note}
Code, tables and figures: \url{https://github.com/OpenMobilityData/Quebec-vehicle-registrations}. Every number in this note is read from a table in \texttt{derived/tables/} when the note is built (\texttt{scripts/build\_docs.py}). The raw files are not in the repository; their sizes and SHA-256 are in \texttt{raw\_manifest.csv}. The historical series are read from the tables \texttt{history\_*}; the publications they come from are listed in \texttt{history/README.md}.
\end{document}
"""

DOCS.mkdir(exist_ok=True)


def deck_figures():
    """The figure of each chart slide, copied to docs/deck_figures_en/NN_<figure>.png (NN = slide number), for use
    outside the deck. The numbers change when slides are added or moved: the folder is emptied and refilled at each build.
    Every frame of the deck is one page (no overlays), so the n-th frame is slide n."""
    import re
    import shutil
    out = DOCS / "deck_figures_en"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    frames = DECK.split(r"\begin{frame}")[1:]
    names = []
    for i, frame in enumerate(frames, 1):
        for path in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", frame):
            src = (DOCS / path).resolve()
            assert src.exists(), src
            name = f"{i:02d}_{src.stem.removesuffix('_en')}.png"
            assert name not in names, name
            shutil.copyfile(src, out / name); names.append(name)
    r = subprocess.run(["pdfinfo", str(DOCS / "vehicle_registrations_deck_en.pdf")], capture_output=True, text=True)
    if r.returncode == 0:                                              # the slide numbers are right only if a frame is a page
        pages = int(re.search(r"Pages:\s+(\d+)", r.stdout).group(1))
        assert pages == len(frames), f"deck: {pages} pages for {len(frames)} frames"
    print(out, len(names), "figures of", len(frames), "slides")


if "--figures-only" in sys.argv:        # refill docs/deck_figures_en/ without rebuilding the note and deck (their version stamp stays)
    deck_figures()
    raise SystemExit
for name, src, passes in (("vehicle_registrations_deck_en", DECK, 2), ("vehicle_registrations_note_en", NOTE, 3)):
    (DOCS / (name + ".tex")).write_text(src, encoding="utf-8")
    for _ in range(passes):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"], cwd=DOCS, capture_output=True, text=True, errors="replace")   # pdflatex prints accented letters of its warnings in the font's encoding
        if r.returncode:
            print(r.stdout[-2500:]); raise SystemExit(f"pdflatex failed on {name}")
    for ext in (".aux", ".log", ".nav", ".snm", ".toc", ".out"):
        (DOCS / (name + ext)).unlink(missing_ok=True)
    print(DOCS / (name + ".pdf"), TAG)
deck_figures()
print("lay summary:", WORDS, "words")
