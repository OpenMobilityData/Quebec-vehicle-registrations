#!/usr/bin/env python3
"""Builder G. Vehicles in the SAAQ's files (all rows = all vehicles authorized on December 31), counted
by administrative region, by MRC as the files code it, and by municipality, for 2011, 2016, 2022 (open
data, municipality and MRC codes in the file) and 2024 (release under the Act: municipality NAME and
region only; matched to a code by Quebec-vehicle-registrations/derived/tables/municipality_match.csv).
The CMM list is isq_units.csv (ISQ, image of 2025-07-31, record type B). Read only.
Run: python counts_2011_2024.py"""
import duckdb, csv, os, collections
H = os.path.dirname(os.path.abspath(__file__))
P = "SAAQ_PARQUET/"   # placeholder SAAQ_PARQUET: the SAAQ's vehicle files as Parquet, one a year (vehicles_<year>.parquet), written by this repository's scripts/ingest.py; not in the repository
MM = os.path.join(H, "..", "..", "derived", "tables", "municipality_match.csv")   # this repository's derived/tables/municipality_match.csv
units = {r["muni_code"]: r for r in csv.DictReader(open(os.path.join(H, "isq_units.csv")))}
cmm = {c for c, r in units.items() if r["met_code"] == "663"}
con = duckdb.connect()
out = open(os.path.join(H, "counts_2011_2024.txt"), "w")
def pr(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
REG = (6, 13, 14, 15, 16)
rows_muni = []; rows_mrc = []
for y in (2011, 2016, 2022):
    f = f"'{P}vehicles_{y}.parquet'"
    pr(f"\n=== {y} (open data; computed from the SAAQ's file) ===")
    pr("regions:", con.sql(f"select region_code, any_value(region_name), count(*) from {f} where region_code in {REG} group by 1 order by 1").fetchall())
    pr("province rows:", con.sql(f"select count(*) from {f}").fetchall()[0][0])
    for rc, mc, mn, n, nm in con.sql(f"select region_code, mrc_code, any_value(mrc_name), count(*), count(distinct muni_code) from {f} where region_code in {REG} group by 1,2 order by 1,2").fetchall():
        rows_mrc.append((y, rc, mc, mn, n, nm))
    for rc, mc, mn, code, n in con.sql(f"select region_code, mrc_code, any_value(mrc_name), muni_code, count(*) from {f} where region_code in {REG} group by 1,2,4").fetchall():
        rows_muni.append((y, rc, mc, mn, code, units.get(code, {}).get("muni_name", "?"), n, "file's municipality code"))
    # codes of the file that the ISQ image of 2025 does not hold
    miss = [(r[4], r[6]) for r in rows_muni if r[0] == y and r[4] not in units]
    pr("municipality codes in regions 06,13-16 absent from the ISQ image of 2025:", miss)
# 2024
mm = {(r["muni_name"], r["region_code"]): r for r in csv.DictReader(open(MM))}
f = f"'{P}vehicles_2024.parquet'"
pr("\n=== 2024 (release under the Act; computed from the SAAQ's file; municipality by NAME) ===")
pr("regions:", con.sql(f"select region_code, count(*) from {f} where region_code in {REG} group by 1 order by 1").fetchall())
pr("province rows:", con.sql(f"select count(*) from {f}").fetchall()[0][0], "| rows with no region:", con.sql(f"select count(*) from {f} where region_code is null").fetchall()[0][0])
un = collections.Counter()
for rc, name, n in con.sql(f"select region_code, muni_name, count(*) from {f} where region_code in {REG} group by 1,2").fetchall():
    m = mm.get((name or "", str(rc)))
    code = m["muni_code"] if m and m["status"] == "matched" else ""
    if not code: un[(rc, name, m["status"] if m else "not in match table")] += n; continue
    u = units.get(code, {})
    rows_muni.append((2024, rc, u.get("mrcg_code", "?"), u.get("mrcg_name", "?"), code, name, n, "matched by name within the region"))
pr("2024 rows in regions 06,13-16 not matched to a code:", dict(un))
agg = collections.defaultdict(lambda: [0, 0])
for r in rows_muni:
    if r[0] == 2024: agg[(r[1], r[2], r[3])][0] += r[6]; agg[(r[1], r[2], r[3])][1] += 1
for k, v in sorted(agg.items()): rows_mrc.append((2024, k[0], k[1], k[2] + " [ISQ 2025 MRC of the matched municipality]", v[0], v[1]))
with open(os.path.join(H, "vehicles_by_mrc.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["year", "region_code", "mrc_code", "mrc_name_as_in_file", "all_vehicles", "municipality_codes", "status"])
    for r in rows_mrc: w.writerow(list(r) + ["computed from the SAAQ's file"])
with open(os.path.join(H, "vehicles_by_municipality_ring.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["year", "region_code", "mrc_code", "mrc_name", "muni_code", "muni_name", "all_vehicles", "in_cmm", "dr1931_old_county", "how_coded", "status"])
    for r in sorted(rows_muni):
        u = units.get(r[4], {})
        w.writerow(list(r[:7]) + ["yes" if r[4] in cmm else "no", u.get("dr1931_name", ""), r[7], "computed from the SAAQ's file"])
# CMM totals
pr("\n=== The 82 municipalities of the CMM (ISQ list), all vehicles, by part ===")
for y in (2011, 2016, 2022, 2024):
    part = collections.Counter(); found = set()
    for r in rows_muni:
        if r[0] != y or r[4] not in cmm: continue
        found.add(r[4]); part["island (region 06)" if r[1] == 6 else "Laval (region 13)" if r[1] == 13 else "rest"] += r[6]
    pr(y, dict(part), "total", sum(part.values()), "| CMM municipalities found:", len(found), "missing:", sorted(units[c]["muni_name"] for c in cmm - found))
# the rest by MRC: inside / outside the CMM
pr("\n=== MRCs holding CMM municipalities: vehicles inside and outside the CMM ===")
cm_mrc = {units[c]["mrcg_code"] for c in cmm}
for y in (2011, 2016, 2022, 2024):
    pr(f"-- {y}")
    tin = tout = tin_partial = 0
    for mc in sorted(cm_mrc):
        if mc in ("66", "65"): continue
        a = sum(r[6] for r in rows_muni if r[0] == y and r[2] == mc and r[4] in cmm)
        b = sum(r[6] for r in rows_muni if r[0] == y and r[2] == mc and r[4] not in cmm)
        name = next(u["mrcg_name"] for u in units.values() if u["mrcg_code"] == mc)
        tin += a; tout += b
        if b: tin_partial += a
        pr(f"   {mc} {name:28s} in CMM {a:8d}  outside {b:8d}  MRC {a+b:8d}  share inside {100*a/(a+b):5.1f} %")
    pr(f"   rest of CMM {tin}; of which in MRCs only partly inside {tin_partial} ({100*tin_partial/tin:.1f} %); those MRCs' parts outside the CMM {tout}; whole-MRC set {tin+tout} (+{100*tout/tin:.1f} % over the CMM's rest)")
# by old county (1931 census division) for the CMM's rest and for whole counties
pr("\n=== 2024 and 2011 by 1931 census division (old county) of today's municipality: CMM part / whole ===")
for y in (2011, 2024):
    c_in = collections.Counter(); c_all = collections.Counter()
    for r in rows_muni:
        if r[0] != y: continue
        d = units.get(r[4], {}).get("dr1931_name", "?"); c_all[d] += r[6]
        if r[4] in cmm: c_in[d] += r[6]
    pr(f"-- {y} (whole = municipalities of regions 06, 13-16 only)")
    for d in sorted(c_in, key=lambda d: -c_in[d]): pr(f"   {d:22s} CMM part {c_in[d]:8d}  whole old county {c_all[d]:8d}  share {100*c_in[d]/c_all[d]:5.1f} %")
out.close()
