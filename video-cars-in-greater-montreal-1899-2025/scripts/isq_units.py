#!/usr/bin/env python3
"""Builder G. Parse the ISQ's geographic code file (image of 2025-07-31, fixed-width text, cp1252)
into one row per municipality with: administrative region, 1931 census division (the old county),
geographic MRC, metropolitan community (record type B), census metropolitan area (record type 7).
Positions from the ISQ's own metadata sheet (Tableau 3). Read only; writes isq_units.csv here."""
import csv, os, collections
SRC = "ISQ_BDCG/d001_min.txt"   # placeholder ISQ_BDCG: the Institut de la statistique du Québec's geographic code file, image of July 31, 2025 (d001_min.txt); not redistributed
t = open(SRC, "rb").read().decode("cp1252").splitlines()
def f(l, a, b): return l[a-1:b].strip()
rows = collections.OrderedDict(); met = {}; rmr = {}
types = collections.Counter()
for l in t:
    k = l[0]; types[k] += 1
    code = f(l, 2, 6)
    if k == "1":
        rows[code] = dict(muni_code=code, status=f(l,7,8), muni_name=f(l,9,66), ra_code=f(l,165,166), ra_name=f(l,167,196),
            dr1931_code=f(l,229,231), dr1931_name=f(l,232,261), dr_code=f(l,262,263), dr_name=f(l,264,293),
            mrcg_code=f(l,363,365), mrcg_name=f(l,366,395), mrcj_code=f(l,571,573), mrcj_name=f(l,574,603),
            incorporated=f(l,604,611), population_isq=f(l,495,502))
    elif k == "B": met[code] = (f(l,538,540), f(l,541,595))
    elif k == "7": rmr[code] = (f(l,538,541), f(l,542,571))
for c, r in rows.items():
    r["met_code"], r["met_name"] = met.get(c, ("", ""))
    r["rmr_code"], r["rmr_name"] = rmr.get(c, ("", ""))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "isq_units.csv")
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(next(iter(rows.values())).keys())); w.writeheader(); w.writerows(rows.values())
print("record types", dict(types)); print("municipal records", len(rows))
print("MET", collections.Counter(v for v in met.values())); print("RMR", collections.Counter(v for v in rmr.values()).most_common(8))
