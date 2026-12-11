#!/usr/bin/env python
"""Builder R. The ring's value for every year 1899-2025 (PROTOCOL_region_video.md, sections 2 and 8): the 65
municipalities of the Communauté métropolitaine de Montréal outside the island of Montréal and Laval; then the
region's table (island + Laval + ring). VALUES ONLY: no dot, no frame.
An interpolated value is a model, not a count and never a forecast; nothing after 2025. Before 2011 the ring is
never a count of the territory itself.
No figure is typed here: everything is read from the readings files, the SAAQ's files on the RAID and
regie_three_regions_1980-1988.csv (builder R's own reading of the Régie's Tableau 7).
Run: python ring_values.py      (writes only in this folder)"""
import csv, os, re, sys, unicodedata, collections
from pathlib import Path
import numpy as np
import pandas as pd
import duckdb
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
REG = HERE.parent
RD = REG / "readings"
P = "SAAQ_PARQUET/"   # placeholder SAAQ_PARQUET: the SAAQ's vehicle files as Parquet, one a year (vehicles_<year>.parquet), written by this repository's scripts/ingest.py; not in the repository
MM = str(Path(__file__).resolve().parents[3] / "derived" / "tables" / "municipality_match.csv")   # this repository's derived/tables/municipality_match.csv
COUNTIES = ["Beauharnois", "Chambly", "Châteauguay", "Deux-Montagnes", "L'Assomption", "Laprairie", "Rouville",
            "Soulanges", "Terrebonne", "Vaudreuil", "Verchères"]
ST_COUNT = "count"
ST_EST = "estimate from published counts of a larger area"
ST_MOD = "interpolated or scaled (a model)"
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)


def num(v):
    """A printed figure -> int; leaders and dashes -> 0 (as the readers' own sums do); None if nothing readable."""
    if v is None or (isinstance(v, float) and np.isnan(v)): return None
    s = str(v).strip().replace(",", "").replace(" ", "").replace("?", "")
    if s in ("...", "..", "-", "–", "—"): return 0
    return int(s) if re.fullmatch(r"\d+", s) else None


def norm(s):      # the same normalisation as ../town_list.py (copied: that file runs on import)
    s = unicodedata.normalize("NFD", s); s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = s.replace("—", "-").replace("=", "-")
    s = re.sub(r"\bste?[\.-]\s*", lambda m: "sainte " if m.group(0).startswith("ste") else "saint ", s)
    s = re.sub(r"\bpte\.", "pointe", s)
    s = re.sub(r"[-'’\.]", " ", s); s = re.sub(r"\s+", " ", s).strip()
    return s


def cname(s):     # a printed county name -> one of the eleven, or None
    k = norm(re.sub(r"\(.*", "", s))
    return {"beauharnois": "Beauharnois", "chambly": "Chambly", "chateauguay": "Châteauguay",
            "deux montagnes": "Deux-Montagnes", "two mountains": "Deux-Montagnes", "l assomption": "L'Assomption",
            "laprairie": "Laprairie", "rouville": "Rouville", "soulanges": "Soulanges", "terrebonne": "Terrebonne",
            "vaudreuil": "Vaudreuil", "vaudrueil": "Vaudreuil", "vercheres": "Verchères",
            "napierville": "Napierville"}.get(k)


# =====================================================================================================
# 1. 2011-2024: the SAAQ's files (method of ../counts_2011_2024.py, every year)
# =====================================================================================================
units = {r["muni_code"]: r for r in csv.DictReader(open(REG / "isq_units.csv"))}
cmm = {c for c, r in units.items() if r["met_code"] == "663"}
ring65 = {c for c in cmm if units[c]["ra_code"] not in ("06", "13")}
assert len(cmm) == 82 and len(ring65) == 65, (len(cmm), len(ring65))
MRC12 = sorted({units[c]["mrcg_code"] for c in ring65})
assert len(MRC12) == 12
MRCNAME = {m: next(u["mrcg_name"] for u in units.values() if u["mrcg_code"] == m) for m in MRC12}
# a file code absent from the Institut's image of 2025: its old county is that of its MRC when the MRC lies in one
dr_of_mrc = collections.defaultdict(set)
for u in units.values(): dr_of_mrc[u["mrcg_code"]].add(u["dr1931_name"])
con = duckdb.connect()
mm = {(r["muni_name"], r["region_code"]): r for r in csv.DictReader(open(MM))}
muni = []          # (year, muni_code, mrc_code, n, old county, how the county was given)
unmatched = {}
for y in range(2011, 2025):
    f = f"'{P}vehicles_{y}.parquet'"
    if y <= 2022:
        for code, mrc, n in con.sql(f"select muni_code, mrc_code, count(*) from {f} group by 1,2").fetchall():
            if code in units: dr, how = units[code]["dr1931_name"], "Institut's file"
            elif mrc in dr_of_mrc and len(dr_of_mrc[mrc]) == 1:
                dr, how = next(iter(dr_of_mrc[mrc])), "code absent from the Institut's image of 2025: the one old county of its MRC"
            else: dr, how = "?", "code absent from the Institut's image of 2025"
            muni.append((y, code, mrc, n, dr, how))
    else:
        un = 0
        for rc, name, n in con.sql(f"select region_code, muni_name, count(*) from {f} group by 1,2").fetchall():
            m = mm.get((name or "", str(rc)))
            code = m["muni_code"] if m and m["status"] == "matched" else ""
            if not code or code not in units:
                if rc in (14, 15, 16): unmatched[(y, rc, name)] = n
                continue
            muni.append((y, code, units[code]["mrcg_code"], n, units[code]["dr1931_name"], "matched by name within the region"))
M = pd.DataFrame(muni, columns=["year", "muni_code", "mrc_code", "n", "county", "how"])
M["in82"] = M.muni_code.isin(cmm); M["ring"] = M.muni_code.isin(ring65)
RING_COUNT = M[M.ring].groupby("year").n.sum().astype(int).to_dict()
G_RING = {}
for line in open(REG / "counts_2011_2024.txt"):      # builder G's figures, read from its output (not typed)
    m = re.match(r"(\d{4}) \{.*'rest': (\d+)", line)
    if m: G_RING[int(m.group(1))] = int(m.group(2))
assert sorted(G_RING) == [2011, 2016, 2022, 2024], G_RING
for y, v in G_RING.items(): assert RING_COUNT[y] == v, (y, RING_COUNT[y], v)
assert (RING_COUNT[2011], RING_COUNT[2016], RING_COUNT[2022], RING_COUNT[2024]) == tuple(
    int(x.replace(",", "")) for x in re.search(
        r"rest of the CMM \(65 municipalities off the two islands\)\*\* \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| \*\*([\d,]+)",
        open(REG / "G_report.md").read()).groups())
say("ring counted 2011-2024:", RING_COUNT)
say("rows of regions 14-16 not matched to a municipality, 2023-2024:", unmatched)
say("municipalities of the 65 with a row, by year:", M[M.ring].groupby("year").muni_code.nunique().to_dict())
absent = M[(M.how.str.startswith("code absent"))].groupby(["year", "muni_code", "mrc_code", "county"]).n.sum()
say("codes absent from the Institut's image of 2025 (year, code, MRC, county given, vehicles):",
    [(k, int(v)) for k, v in absent.items() if k[2] in MRC12 or k[3] in COUNTIES])

sh_rows = []
SHARE_C, SHARE_M = {}, {}
for y in (2011, 2016, 2022, 2024):
    d = M[M.year == y]
    for c in COUNTIES:
        a = int(d[(d.county == c) & d.in82].n.sum()); t = int(d[d.county == c].n.sum())
        sh_rows.append(("old county (1931 census division of today's municipality)", c, "", y, a, t, a / t))
        if y == 2011: SHARE_C[c] = a / t
    for m in MRC12:
        a = int(d[(d.mrc_code == m) & d.in82].n.sum()); t = int(d[d.mrc_code == m].n.sum())
        sh_rows.append(("MRC", MRCNAME[m], m, y, a, t, a / t))
        if y == 2011: SHARE_M[m] = a / t
SH = pd.DataFrame(sh_rows, columns=["unit_kind", "unit", "code", "year", "vehicles_inside_the_82", "vehicles_total", "share_inside_the_82"])
SH["used"] = np.where(SH.year == 2011, "yes: the 2011 share is the one used", "no: for comparison")
SH["source"] = "computed from the SAAQ's file of the year (all rows = all vehicles authorized on December 31)"
SH.to_csv(HERE / "shares_2011.csv", index=False, float_format="%.6f")
# the eleven counties and the twelve MRCs hold the ring and nothing else of the 82
d11 = M[M.year == 2011]
assert int(d11[d11.county.isin(COUNTIES) & d11.in82].n.sum()) == RING_COUNT[2011]
assert int(d11[d11.mrc_code.isin(MRC12) & d11.in82].n.sum()) == RING_COUNT[2011]

COMP = []      # components: year, part, name_as_printed, printed_value, value_used, factor, contribution, source, read_status, note


def comp(y, part, name, printed, used, factor, src, read, note=""):
    COMP.append((y, part, name, printed, used, round(factor, 6), used * factor, src, read, note))


# =====================================================================================================
# 2. County rows: 1941-1959 (reader A)
# =====================================================================================================
A = pd.read_csv(RD / "A_county_rows_1941-1959.csv", dtype=str)
A["c"] = A.name_as_printed.map(cname)
county_val = {}     # (year, county) -> value, whole county (cities included)
SRC_A = "readings/A_county_rows_1941-1959.csv"
for (y, name), g in A[A.c.notna()].groupby(["year", "name_as_printed"]):
    y = int(y); c = cname(name)
    heads = {h: v for h, v in zip(g.column_heading_as_printed, g.value)}
    tot = next((num(v) for h, v in heads.items() if h.strip().lower() == "total"), None)
    parts = [num(v) for h, v in heads.items() if h.strip().lower() != "total" and h != "(none)"]
    chk = g.parts_check.iloc[0]; doubt = g.doubt.dropna().iloc[0] if g.doubt.notna().any() else ""
    if all(p is None for p in parts) and tot is None: continue       # « see … »: no figures printed
    note = ""
    if tot is not None and chk.startswith("parts do not add"):
        val = sum(parts); note = f"ruling 2: the sum of the parts ({val:,}) is used, the printed total is {tot:,}"
    elif tot is not None: val = tot
    else:
        val = sum(parts)
        note = "one column printed" if len(parts) == 1 else "no total printed: the sum of the printed parts (trailers included)"
    if doubt: note += ("; " if note else "") + "reader's note: " + doubt
    county_val[(y, c, name)] = (val, tot, note, g.read_how.iloc[0])
# Valleyfield, printed as a row of the county list in 1955 and 1956 (by issuing office): added to Beauharnois
for (y, name), g in A[A.name_as_printed.str.startswith("Valleyfield")].groupby(["year", "name_as_printed"]):
    v = num(g.value.iloc[0])
    county_val[(int(y), "Beauharnois", name)] = (v, None, "builder R's choice: the row « Valleyfield » of the county list "
                                                 "(an issuing office in the county of Beauharnois) is added to the county", g.read_how.iloc[0])
CV = collections.defaultdict(dict)       # year -> county -> list of (name, value, printed total, note, read)
for (y, c, name), (val, tot, note, read) in county_val.items():
    CV[y].setdefault(c, []).append((name, val, tot, note, read))
# 1959: the two combined rows split by the 1958 proportions (ruling 1)
v58 = {c: sum(x[1] for x in CV[1958][c]) for c in CV[1958]}
for comb, (a, b) in (("Napierville", ("Napierville", "Laprairie")), ("Vaudreuil", ("Vaudreuil", "Soulanges"))):
    name, val, tot, note, read = CV[1959].pop(comb)[0]
    assert "includes" in name
    for c in (a, b):
        f = v58[c] / (v58[a] + v58[b])
        if c in COUNTIES:
            CV[1959][c] = [(name, val * f, tot, f"ruling 1: the combined row {val:,} x {c}'s proportion of the two counties "
                            f"in 1958 ({v58[c]:,} / {v58[a] + v58[b]:,} = {f:.4f}): a model inside a printed count", read)]
YEARS_A = sorted(CV)
ring = {}; upper = {}; rule = {}; note_y = collections.defaultdict(list)
for y in YEARS_A:
    missing = [c for c in COUNTIES if c not in CV[y]]
    assert not missing, (y, missing)
    r = u = 0.0
    for c in COUNTIES:
        for name, val, tot, note, read in CV[y][c]:
            comp(y, "county row (cities included)", name, tot if tot is not None else "", val, SHARE_C[c], SRC_A, "reader A; " + read,
                 f"x {c}'s 2011 share inside the 82" + ("; " + note if note else ""))
            r += val * SHARE_C[c]; u += val
    ring[y], upper[y] = r, u
    basis = ("basis not stated; printed total, trailers included" if y <= 1944 else
             "licences by issuing office" if y <= 1956 else "by owner's residence")
    rule[y] = f"eleven county rows, cities included ({basis}), each x the county's 2011 share inside the 82"
assert YEARS_A == [*range(1941, 1954), *range(1955, 1960)], YEARS_A

# =====================================================================================================
# 3. 1926-1940: rural county rows + the county's printed cities and towns, x the county's share
# =====================================================================================================
TL = pd.read_csv(REG / "town_list_1929-1940.csv", dtype=str).fillna("")
TKEY = TL.set_index("key")
LEFT_OUT = {"mercier", "saint marthe"}       # ruling 6
# reader E's spellings of 1926-1928 that the normalisation does not bring to a key of the list (names only)
E_ALIAS = {"greenwald park": "greenfield park", "greenland park": "greenfield park", "green ld park": "greenfield park",
           "isle cadieux": "ile cadieux", "montreal south": "montreal south"}
rows = []       # year, list, name, key, value, doubt, read, src
for f, kind in (("B_cities_1929-1940.csv", "city"), ("B_towns_1929-1940.csv", "town")):
    d = pd.read_csv(RD / f, dtype=str)
    for (y, name), g in d.groupby(["data_year", "name_as_printed"], sort=False):
        if int(y) >= 1939: g = g[g.column_heading_as_printed.str.startswith("Total")]
        assert len(g) == 1, (f, y, name, len(g))
        x = g.iloc[0]
        rows.append((int(y), kind, name, norm(name), x.value, x.doubt if isinstance(x.doubt, str) else "", "reader B; " + x.read_how, "readings/" + f))
Ed = pd.read_csv(RD / "E_cities_towns_1926-1928.csv", dtype=str)
e_map = []
for x in Ed.itertuples():
    k = norm(x.name_as_printed); k2 = E_ALIAS.get(k, k)
    e_map.append((int(x.data_year), x.name_as_printed, k2, "alias (builder R)" if k2 != k else "normalised name", k2 in TKEY.index))
    rows.append((int(x.data_year), "city or town", x.name_as_printed, k2, x.value, x.doubt if isinstance(x.doubt, str) else "",
                 "reader E; " + x.read_how, "readings/E_cities_towns_1926-1928.csv"))
TW = pd.DataFrame(rows, columns=["year", "list", "name", "key", "value", "doubt", "read", "src"])
TW["county"] = TW.key.map(lambda k: TKEY.old_county_1931_division.get(k, ""))
TW["in82"] = TW.key.map(lambda k: TKEY.in_the_82.get(k, ""))
TW["today"] = TW.key.map(lambda k: TKEY.municipality_today.get(k, ""))
EM = pd.DataFrame(e_map, columns=["year", "name_as_printed", "key", "how", "key_in_town_list"]).drop_duplicates()
e_unmapped = sorted(set(EM[~EM.key_in_town_list].name_as_printed))
e_ring = EM[EM.key.map(lambda k: TKEY.old_county_1931_division.get(k, "") in COUNTIES)]
say("reader E's names mapped to a town of a ring county:", sorted(set(zip(e_ring.name_as_printed, e_ring.key, e_ring.how))))
say("reader E's names with no key in the town list (none is used):", e_unmapped)
say("left out by ruling 6:", sorted(set(TW[TW.key.isin(LEFT_OUT)].apply(lambda r: f"{r['name']} {r.year}: {r.value}", axis=1))))

rural = {}      # (year, county) -> (value, name, doubt, read, src)
Bc = pd.read_csv(RD / "B_county_rows_1929-1940.csv", dtype=str)
Bc = Bc[Bc.list == "county"]
for (y, name), g in Bc.groupby(["data_year", "name_as_printed"], sort=False):
    c = cname(name)
    if c not in COUNTIES: continue
    if int(y) >= 1939: g = g[g.column_heading_as_printed.str.startswith("Total")]
    assert len(g) == 1 and (int(y), c) not in rural, (y, name)
    x = g.iloc[0]
    rural[(int(y), c)] = (num(x.value), name, x.doubt if isinstance(x.doubt, str) else "", "reader B; " + x.read_how, "readings/B_county_rows_1929-1940.csv")
Dd = pd.read_csv(RD / "D_yearbook_county_rows_1926-1928.csv", dtype=str)
for x in Dd.itertuples():
    c = cname(x.name_as_printed)
    if c in COUNTIES:
        assert (int(x.data_year), c) not in rural
        rural[(int(x.data_year), c)] = (num(x.value), x.name_as_printed, "", x.read_how, "readings/D_yearbook_county_rows_1926-1928.csv")
# the sensitivity's « rural share »: the county's 2011 share without today's municipalities of its printed towns
today_towns = collections.defaultdict(set)
for k, r in TKEY.iterrows():
    if r.old_county_1931_division in COUNTIES and r.municipality_today:
        today_towns[r.old_county_1931_division].add(r.municipality_today)
name2code = collections.defaultdict(list)
for cde, u in units.items(): name2code[(u["muni_name"], u["dr1931_name"])].append(cde)
RURAL_SHARE = {}; rs_rows = []
for c in COUNTIES:
    codes = set()
    for t in today_towns[c]:
        cc = name2code[(t, c)]; assert len(cc) == 1, (c, t, cc); codes |= set(cc)
    d = d11[(d11.county == c) & ~d11.muni_code.isin(codes)]
    a, t = int(d[d.in82].n.sum()), int(d.n.sum())
    RURAL_SHARE[c] = a / t if t else 0.0
    rs_rows.append(("old county WITHOUT today's municipalities of its printed towns (sensitivity for 1926-1940 only)",
                    c + " less " + ", ".join(sorted(today_towns[c])) if today_towns[c] else c, "", 2011, a, t, RURAL_SHARE[c],
                    "sensitivity only", "computed from the SAAQ's file of 2011"))
pd.concat([SH, pd.DataFrame(rs_rows, columns=SH.columns)]).to_csv(HERE / "shares_2011.csv", index=False, float_format="%.6f")

sens = {}
for y in range(1926, 1941):
    r = u = s = 0.0
    for c in COUNTIES:
        assert (y, c) in rural, (y, c)
        v, name, doubt, read, src = rural[(y, c)]
        comp(y, "county row (rural part: cities and towns printed apart)", name, v, v, SHARE_C[c], src, read,
             f"x {c}'s 2011 share inside the 82" + ("; doubtful digit, the reader's best reading used: " + doubt if doubt else ""))
        r += v * SHARE_C[c]; u += v; s += v * RURAL_SHARE[c]
        for x in TW[(TW.year == y) & (TW.county == c)].itertuples():
            tv = num(x.value)
            if tv is None:
                comp(y, "city or town of the county: no figure printed", x.name, x.value, 0, SHARE_C[c], x.src, x.read, "counted as nothing"); continue
            comp(y, f"{x.list} assigned to the county of {c} (today {x.today}; inside the 82: {x.in82})", x.name, x.value, tv,
                 SHARE_C[c], x.src, x.read, f"x {c}'s 2011 share inside the 82" + ("; doubt: " + x.doubt if x.doubt else ""))
            r += tv * SHARE_C[c]; u += tv; s += tv if x.in82 == "yes" else 0
    ring[y], upper[y], sens[y] = r, u, s
    rule[y] = ("eleven counties: rural county row + the county's printed cities and towns (all of them), each county x its "
               "2011 share inside the 82" + ("; county rows from the yearbook, cities and towns from the federal issue" if y <= 1928 else ""))
    if y >= 1929: note_y[y].append("that the county row leaves out its cities and towns is an inference in 1929-1940 (ruling 7)")

# =====================================================================================================
# 4. 1998-2010 (regions x share), 1980-1988 (Régie x the 2003 share), 2025
# =====================================================================================================
C = pd.read_csv(RD / "C_regions_1998-2011.csv", dtype=str)
C = C[C.heading_as_printed.str.replace(" ", "").isin(["Total(2)"])]
C["code"] = C.region_as_printed.str.extract(r"\((\d+)\)")
C = C[C.code.isin(["14", "15", "16"])].copy(); C["v"] = C.value.map(num); C["year"] = C.year.astype(int); C["edition"] = C.edition.astype(int)
REGS = {}; ed_diff = []
for y in range(1998, 2012):
    d = C[C.year == y]; eds = sorted(d.edition.unique())
    for e in eds: assert len(d[d.edition == e]) == 3, (y, e)
    REGS[y] = {e: int(d[d.edition == e].v.sum()) for e in eds}
    if len(eds) > 1: ed_diff.append((y, eds[0], REGS[y][eds[0]], eds[-1], REGS[y][eds[-1]], REGS[y][eds[-1]] - REGS[y][eds[0]]))
say("three regions, years printed in two editions (year, earlier edition, its total, later edition, its total, later - earlier):", ed_diff)
F = pd.read_csv(RD / "C_annexe_F_mrc_2003_2007_2011.csv", dtype=str)
F = F[F.column_heading_as_printed.isin(["Total", "Total(3)"])].copy(); F["code"] = F.code_as_printed.str.strip()
SHARE3 = {}; SHARE3_UP = {}
for y in (2003, 2007, 2011):
    d = F[F.annex_year.astype(int) == y].set_index("code")
    num_ = up_ = 0.0
    for m in MRC12:
        v = num(d.value[m]); num_ += v * SHARE_M[m]; up_ += v
        comp(y, "MRC annex (Annexe F), used only to fix the ring's share of the three regions", f"{d.name_as_printed[m]} ({m})", v, v,
             SHARE_M[m], "readings/C_annexe_F_mrc_2003_2007_2011.csv", "reader C; " + d.read_how[m], "x the MRC's 2011 share inside the 82")
    den = REGS[y][y]          # the three regions' total as printed in the same edition as the annex
    SHARE3[y], SHARE3_UP[y] = num_ / den, up_ / den
    say(f"{y}: twelve MRCs x 2011 shares = {num_:,.0f}; twelve MRCs whole = {up_:,.0f}; three regions (edition {y}) = {den:,}; "
        f"ring's share {SHARE3[y]:.6f}; whole-MRC share {SHARE3_UP[y]:.6f}")


def share3(y, S):
    if y <= 2003: return S[2003]
    a, b = (2003, 2007) if y <= 2007 else (2007, 2011)
    return S[a] + (S[b] - S[a]) * (y - a) / (b - a)


test2011 = None
for y in range(1998, 2012):
    ed = max(REGS[y]); T = REGS[y][ed]
    v, uv = T * share3(y, SHARE3), T * share3(y, SHARE3_UP)
    if y == 2011: test2011 = (v, T, share3(y, SHARE3)); continue
    ring[y], upper[y] = v, uv
    how = ("fixed from the MRC annex of the year" if y in (2003, 2007) else "held at its 2003 value" if y < 2003 else
           "interpolated linearly between 2003 and 2007" if y < 2007 else "interpolated linearly between 2007 and 2011")
    rule[y] = f"three regions' total (SAAQ, edition {ed}) x the ring's share of the three regions ({how})"
    comp(y, "three regions (Lanaudière, Laurentides, Montérégie), all vehicles", f"Tableau 86/88, edition {ed}", T, T, share3(y, SHARE3),
         "readings/C_regions_1998-2011.csv", "reader C", f"share {how}")
    if len(REGS[y]) > 1:
        note_y[y].append(f"printed in two editions: {REGS[y][min(REGS[y])]:,} ({min(REGS[y])}) and {T:,} ({ed}); the later is used")

RG = pd.read_csv(HERE / "regie_three_regions_1980-1988.csv", dtype=str).set_index("region_as_printed")
for y in range(1980, 1989):
    col = RG[str(y)].map(num)
    assert int(col.drop("Total").sum()) == int(col["Total"]), ("Régie Tableau 7: rows do not add to the printed total", y)
    T = int(col["Montérégie"] + col["Lanaudière"] + col["Laurentides"])
    ring[y], upper[y] = T * SHARE3[2003], T * SHARE3_UP[2003]
    rule[y] = "the Régie's totals for Montérégie, Lanaudière and Laurentides x the ring's share of the three regions held at its 2003 value"
    comp(y, "three regions (Régie, Tableau 7)", "Montérégie + Lanaudière + Laurentides", T, T, SHARE3[2003],
         "values/regie_three_regions_1980-1988.csv", "builder R, by eye; text layer agrees", "share held at its 2003 value")
say("Régie, Tableau 7: the sixteen rows add to the printed Total in each of the nine years")

R3 = pd.read_csv(RD / "C_regions_2023-2025.csv")
R3["code"] = R3.region_as_printed.str.extract(r"\((\d+)\)")
t3 = R3[R3.code.isin(["14", "15", "16"])].groupby("year").total_all_vehicles.sum()
assert R3[R3.code.isin(["14", "15", "16"])].groupby("year").size().eq(3).all()
for y in range(2011, 2025):
    ring[y] = RING_COUNT[y]; rule[y] = "sum of the 65 municipalities' rows in the SAAQ's file of the year"
    comp(y, "65 municipalities (SAAQ's file)", "sum of the municipal rows", RING_COUNT[y], RING_COUNT[y], 1.0,
         f"{P}vehicles_{y}.parquet", "computed" if y <= 2022 else "computed; municipality matched by name within the region")
G25 = t3[2025] / t3[2024]
ring[2025] = RING_COUNT[2024] * G25
rule[2025] = "the ring's 2024 count x the growth of the three regions' published totals, 2024 to 2025"
comp(2025, "ring 2024 x three regions 2025 / 2024", f"{int(t3[2025]):,} / {int(t3[2024]):,}", RING_COUNT[2024], RING_COUNT[2024], G25,
     "readings/C_regions_2023-2025.csv", "reader C", "")
say(f"three regions published: 2023 {int(t3[2023]):,}; 2024 {int(t3[2024]):,}; 2025 {int(t3[2025]):,}; growth 2024-2025 {G25:.6f}; "
    f"ring's count as a share of the three regions' published totals: 2023 {RING_COUNT[2023] / t3[2023]:.4f}, 2024 {RING_COUNT[2024] / t3[2024]:.4f}")

# =====================================================================================================
# 5. the island and Laval (as they are), 1899-1925, the interpolated years
# =====================================================================================================
TI = pd.read_csv(REG.parent / "laval" / "two_islands_values_by_year.csv").set_index("year")
assert list(TI.index) == list(range(1899, 2026))
status = {}
for y in ring:
    status[y] = ST_COUNT if 2011 <= y <= 2024 else ST_EST


def interpolate(series):
    ky = np.array(sorted(series)); kv = np.array([series[y] for y in ky], float)
    pch = PchipInterpolator(ky + 1.0, np.log(kv))            # each value at December 31 of its year
    return lambda y: float(np.exp(pch(y + 1.0)))


GAPS = [1954, *range(1960, 1980), *range(1989, 1998)]
assert sorted(set(range(1926, 2026)) - set(ring)) == GAPS
ip = interpolate({y: ring[y] for y in ring})
ipu = interpolate({y: upper[y] for y in upper if y <= 2010})
ips = interpolate({y: sens[y] for y in sens})        # not used beyond 1926-1940
for y in GAPS:
    ring[y], upper[y], status[y] = ip(y), ipu(y), ST_MOD
    lo, hi = max(k for k in rule if k < y and status.get(k) != ST_MOD), min(k for k in rule if k > y and status.get(k) != ST_MOD)
    rule[y] = f"interpolated between the ring's values of {lo} and {hi} (monotone piecewise cubic on the logarithm, through every value of the series)"
R26, U26, I26 = ring[1926], upper[1926], int(TI.island[1926])
for y in range(1899, 1926):
    ring[y], upper[y], status[y] = TI.island[y] * R26 / I26, TI.island[y] * U26 / I26, ST_MOD
    rule[y] = f"the island's value of the year x (ring 1926 / island 1926 = {R26:,.1f} / {I26:,} = {R26 / I26:.6f})"
say(f"ring 1926 / island 1926 = {R26:,.1f} / {I26:,} = {R26 / I26:.6f}; upper end {U26:,.0f} / {I26:,} = {U26 / I26:.6f}")

rv = []
for y in range(1899, 2026):
    v = int(round(ring[y]))
    if y == 1899 and v == 0: pass
    up = pd.NA if y >= 2011 else int(round(upper[y]))
    se = int(round(sens[y])) if y in sens else pd.NA
    n = list(note_y[y])
    if y == 2011 and test2011: n.append(f"the counted value is shown; the 1998-2010 rule would give {test2011[0]:,.0f}")
    rv.append((y, v, status[y], rule[y], up, se, "; ".join(n)))
RV = pd.DataFrame(rv, columns=["year", "ring_value", "ring_status", "rule", "upper_end", "sensitivity_towns_direct", "note"])
RV["upper_end"] = RV.upper_end.astype("Int64"); RV["sensitivity_towns_direct"] = RV.sensitivity_towns_direct.astype("Int64")
assert len(RV) == 127
for y, v in G_RING.items(): assert int(RV.set_index("year").ring_value[y]) == v
assert set(RV.ring_status) == {ST_COUNT, ST_EST, ST_MOD} and (RV.ring_status == ST_COUNT).sum() == 14
RV.to_csv(HERE / "ring_values_by_year.csv", index=False)

# ---- the region
ISL_COUNT = {"count as printed"}; LAV_COUNT = {"published count", "sum of published rows"}
rr = []
for y in range(1899, 2026):
    isl, lav, rg = int(TI.island[y]), int(TI.laval[y]), int(RV.ring_value[y - 1899])
    tot = isl + lav + rg
    if 1943 <= y <= 1946:         # one printed row for the two islands: together a count; their split is a model for the dots
        parts = [("the two islands (one printed row)", isl + lav, "count")]
    else:
        parts = [("island", isl, "count" if TI.island_status[y] in ISL_COUNT else "interp"),
                 ("laval", lav, "count" if TI.laval_status[y] in LAV_COUNT else "interp")]
        assert TI.island_status[y] in ISL_COUNT | {"a model"} and TI.laval_status[y] in LAV_COUNT | {"a model"}, y
    parts.append(("ring", rg, {ST_COUNT: "count", ST_EST: "est", ST_MOD: "interp"}[status[y]]))
    noncount = sum(v for _, v, k in parts if k != "count")
    big_interp = [n for n, v, k in parts if k == "interp" and tot and 100.0 * v / tot >= 5.0]
    if tot == 0 or 100.0 * noncount / tot < 5.0: shown = "published count"
    elif status[y] == ST_EST and not big_interp: shown = ST_EST
    else: shown = "interpolated value"
    rr.append((y, isl, TI.island_status[y], lav, TI.laval_status[y], rg, status[y], tot, shown, round(100.0 * rg / tot, 2) if tot else 0.0))
RR = pd.DataFrame(rr, columns=["year", "island", "island_status", "laval", "laval_status", "ring", "ring_status", "total", "status_shown", "ring_share_pct"])
assert len(RR) == 127 and (RR.island + RR.laval + RR.ring == RR.total).all()
assert (RR.island + RR.laval == TI.total.values).all(), "the two islands' parts add to the two-island total of every year"
RR.to_csv(HERE / "region_values_by_year.csv", index=False)

CP = pd.DataFrame(COMP, columns=["year", "part", "name_as_printed", "printed_value", "value_used", "factor", "contribution", "source_file", "read_status", "note"])
CP["contribution"] = CP.contribution.round(1)
CP = CP.sort_values(["year"], kind="stable")
CP.to_csv(HERE / "components_by_year.csv", index=False)
# the components reproduce the value in every year that is not interpolated or scaled (the annex rows are not a value)
chk = CP[~CP.part.str.startswith("MRC annex")].groupby("year").contribution.sum()
for y in chk.index: assert abs(chk[y] - ring[y]) < 1.0, (y, chk[y], ring[y])

# =====================================================================================================
# 6. check of shape, 1992-1995 (53-219's rows by MRC as printed in G_report.md, section 5): never joined
# =====================================================================================================
gtxt = open(REG / "G_report.md").read()
sec = gtxt[gtxt.index("## 5. 1992"):gtxt.index("## 6. 1941")]
G_MRC = {"Champlain": "58", "LaJemmerais": "59", "La Vallée-du-Richelieu": "57", "Roussillon": "67", "Rouville": "55",
         "Beauharnois-Salaberry": "70", "Vaudreuil-Soulanges": "71", "Deux-Montagnes": "72", "Thérèse-de-Blainville": "73",
         "Mirabel": "74", "Les Moulins": "64", "L'Assomption": "60"}
assert set(G_MRC.values()) == set(MRC12)
ck = []
for line in sec.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) == 5 and cells[0] in G_MRC:
        m = G_MRC[cells[0]]
        for y, cell in zip((1992, 1993, 1994, 1995), cells[1:]):
            mt = re.match(r"([\d,]+)", cell); v = int(mt.group(1).replace(",", "")) if mt else None
            ck.append((y, cells[0], m, v if v is not None else "", round(SHARE_M[m], 6), round(v * SHARE_M[m], 1) if v is not None else "",
                       "four-wheel measure (53-219, Table 2), as printed in G_report.md section 5" + ("" if v is not None else ": cell not caught there")))
CK = pd.DataFrame(ck, columns=["year", "mrc_row_as_printed", "mrc_code", "four_wheel_vehicles", "share_2011_inside_the_82", "row_x_share", "note"])
assert CK.groupby("year").size().eq(12).all()
tot = []
for y, g in CK.groupby("year"):
    full = (g.four_wheel_vehicles != "").all()
    s = sum(x for x in g.row_x_share if x != "")
    tot.append((y, "SUM of the rows caught" + ("" if full else " (INCOMPLETE: %d of 12 rows)" % (g.four_wheel_vehicles != "").sum()), "", "", "",
                round(s, 1), f"beside it, never joined: the ring's interpolated value of {y} = {int(round(ring[y])):,}"))
pd.concat([CK, pd.DataFrame(tot, columns=CK.columns)]).to_csv(HERE / "check_mrc_1992-1995.csv", index=False)
say("check of shape 1992-1995 (four-wheel measure x 2011 shares; ring's interpolated value):", [(t[0], t[5], t[1][:40], int(round(ring[t[0]]))) for t in tot])

# =====================================================================================================
# 7. what the report needs
# =====================================================================================================
val = RV.set_index("year").ring_value
say("\nSHARES 2011, old counties:", {c: round(SHARE_C[c], 4) for c in COUNTIES})
say("SHARES 2011, MRCs:", {MRCNAME[m]: round(SHARE_M[m], 4) for m in MRC12})
say("RURAL SHARES (sensitivity):", {c: round(RURAL_SHARE[c], 4) for c in COUNTIES})
say(f"2011 test of the 1998-2010 rule: {test2011[1]:,} x {test2011[2]:.6f} = {test2011[0]:,.0f}; counted {RING_COUNT[2011]:,}; "
    f"difference {test2011[0] - RING_COUNT[2011]:+,.0f} ({100 * (test2011[0] / RING_COUNT[2011] - 1):+.3f} %)")
say("\nJOINS (ring; from -> to, change, %):")
for a, b in ((1940, 1941), (1953, 1955), (1956, 1957), (1959, 1960), (1979, 1980), (1988, 1989), (1997, 1998), (2010, 2011), (2024, 2025)):
    say(f"  {a} {val[a]:>9,} -> {b} {val[b]:>9,}  {val[b] - val[a]:+,} ({100 * (val[b] / val[a] - 1):+.1f} %)"
        + (f"   [neighbours: {a - 1}->{a} {100 * (val[a] / val[a - 1] - 1):+.1f} %, {b}->{b + 1} {100 * (val[b + 1] / val[b] - 1):+.1f} %]" if b < 2025 else ""))
say("\nyear-over-year changes of the ring above 15 % from 1927:", [(y, int(val[y]), f"{100 * (val[y] / val[y - 1] - 1):+.1f} %") for y in range(1927, 2026) if abs(val[y] / val[y - 1] - 1) > .15])
say("declines of the ring:", [(y, int(val[y]), int(val[y] - val[y - 1])) for y in range(1900, 2026) if val[y] < val[y - 1]])
say("\nUPPER END over the primary value, by period (min to max of upper/primary - 1):")
for a, b in ((1899, 1925), (1926, 1940), (1941, 1953), (1955, 1959), (1960, 1979), (1980, 1988), (1989, 1997), (1998, 2010)):
    q = [upper[y] / ring[y] - 1 for y in range(a, b + 1) if y in upper and ring[y] > 0]
    say(f"  {a}-{b}: +{100 * min(q):.1f} % to +{100 * max(q):.1f} %")
say("\nSENSITIVITY 1926-1940 (towns counted directly): year, primary, sensitivity, difference %:")
for y in range(1926, 1941): say(f"  {y} {val[y]:>7,} {int(round(sens[y])):>7,} {100 * (sens[y] / ring[y] - 1):+.1f} %")
say("\nring status, years:", RV.ring_status.value_counts().to_dict())
say("status shown, years:", RR.status_shown.value_counts().to_dict())
runs = []
for y, s in zip(RR.year, RR.status_shown):
    if runs and runs[-1][2] == s: runs[-1][1] = y
    else: runs.append([y, y, s])
say("status shown, runs:", [(a, b, s) for a, b, s in runs])
ask = [1899, 1910, 1920, 1925, 1926, 1930, 1940, 1941, 1950, 1953, 1954, 1955, 1956, 1957, 1959, 1960, 1970, 1979, 1980, 1988, 1989, 1997, 1998,
       2003, 2007, 2010, 2011, 2016, 2022, 2024, 2025]
pd.set_option("display.width", 250)
say(RR[RR.year.isin(ask)][["year", "island", "laval", "ring", "total", "ring_share_pct", "status_shown"]].to_string(index=False))
say("\ndoubtful or flagged inputs used (components whose note carries a doubt or a ruling):")
for r in CP[CP.note.str.contains("doubt|ruling|reader's note|choice", na=False)].itertuples():
    say(f"  {r.year} {r.name_as_printed[:45]} | printed {r.printed_value} | used {r.value_used:,.0f} x {r.factor} | {r.note[:230]}")
(HERE / "ring_values_log.txt").write_text("\n".join(LOG) + "\n")

# =====================================================================================================
# 8. the private draft chart
# =====================================================================================================
if "--no-chart" not in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(13, 7.4), dpi=130)
    LS = {"solid": "-", "long": (0, (7, 3)), "short": (0, (2, 2))}
    def seg(x, yv, kinds, color, lw):
        # each yearly segment takes the weaker status of its two ends; runs of one style are drawn as one line
        ks = [kinds[i] if kinds[i] == kinds[i + 1] else ("short" if "short" in (kinds[i], kinds[i + 1]) else "long") for i in range(len(x) - 1)]
        i = 0
        while i < len(ks):
            j = i
            while j + 1 < len(ks) and ks[j + 1] == ks[i]: j += 1
            ax.plot([v + 1 for v in x[i:j + 2]], yv[i:j + 2], color=color, lw=lw, ls=LS[ks[i]], solid_capstyle="butt", dash_capstyle="butt")
            i = j + 1
    yrs = RR.year.values
    k_isl = ["solid" if (s in ISL_COUNT or 1943 <= y <= 1946) else "short" for y, s in zip(yrs, RR.island_status)]
    k_lav = ["solid" if s in LAV_COUNT else "short" for s in RR.laval_status]
    k_rng = [{ST_COUNT: "solid", ST_EST: "long", ST_MOD: "short"}[s] for s in RR.ring_status]
    k_tot = [{"published count": "solid", ST_EST: "long", "interpolated value": "short"}[s] for s in RR.status_shown]
    COL = {"total": "#222222", "island": "#2a78d6", "ring": "#c2410c", "laval": "#1f9e6a"}
    seg(yrs, RR.total.values, k_tot, COL["total"], 2.0)
    seg(yrs, RR.island.values, k_isl, COL["island"], 1.5)
    seg(yrs, RR.ring.values, k_rng, COL["ring"], 1.5)
    seg(yrs, RR.laval.values, k_lav, COL["laval"], 1.5)
    uy = [y for y in range(1899, 2011)]
    ax.plot([y + 1 for y in uy], [upper[y] for y in uy], color=COL["ring"], lw=0.8, ls=(0, (1, 1.6)))
    ax.set_xlim(1897, 2032); ax.set_ylim(0, None)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xticks(range(1900, 2021, 10))
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
    last = RR.iloc[-1]
    for name, v, c in (("the 82 together", last.total, COL["total"]), ("the ring (65)", last.ring, COL["ring"]),
                       ("island of Montréal", last.island, COL["island"]), ("Laval", last.laval, COL["laval"])):
        ax.text(2026.8, v, name, color=c, fontsize=8.5, va="center")
    h = [Line2D([], [], color="#555", lw=1.6, ls="-", label="published count (for the total: every part a count, or the modelled parts under 5 %)"),
         Line2D([], [], color="#555", lw=1.6, ls=LS["long"], label="estimate from published counts of a larger area (the ring before 2011, and 2025)"),
         Line2D([], [], color="#555", lw=1.6, ls=LS["short"], label="interpolated value (or scaled from the island): a model"),
         Line2D([], [], color=COL["ring"], lw=0.9, ls=(0, (1, 1.6)), label="the ring's upper end: whole counties / whole MRCs (every share = 1), to 2010")]
    ax.legend(handles=h, frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0.0, 0.93))
    ax.set_title("Motor vehicles registered in the 82 municipalities of the Communauté métropolitaine de Montréal: the value used each year, 1899–2025\n"
                 "PRIVATE DRAFT. An interpolated value is a model, not a count and never a forecast.", fontsize=10.5, loc="left")
    fig.text(0.01, -0.005,
             "The ring = the 65 municipalities outside the island of Montréal and Laval. It is counted only in 2011–2024 (the SAAQ's municipal rows). Before 2011 it is never a count of the territory itself:\n"
             "1926–1959 old-county rows × each county's 2011 share inside the 82; 1980–1988 and 1998–2010 three regions' totals × the ring's share of them (from the MRC annex of 2003, 2007, 2011);\n"
             "1899–1925 the island's value × the ratio of 1926; 1954, 1960–1979, 1989–1997 interpolated. The printed counts are of several kinds and are not one series. Nothing is drawn after 2025.",
             fontsize=7.8, va="top", color="#555")
    fig.savefig(HERE / "region_values_draft_en.png", bbox_inches="tight"); plt.close(fig)
print("written in", HERE)
