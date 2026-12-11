"""Reading 3's list: each city and town printed in the Québec lists of 1929-1940 (reader B's files), matched BY NAME
against the Institut de la statistique's file of today's municipalities (isq_units.csv: old county = 1931 census
division; met_code 663 = Communauté métropolitaine de Montréal). A name match is a proposal, not a finding: the
status column says how each row was assigned. No row is assigned from memory here: unmatched names stay unmatched.
Output: town_list_1929-1940.csv, town_list_summary.txt."""
import csv, re, unicodedata, collections
RING = {"Beauharnois","Chambly","Châteauguay","Deux-Montagnes","L'Assomption","Laprairie","Rouville","Soulanges",
        "Terrebonne","Vaudreuil","Verchères"}
def norm(s):
    s = unicodedata.normalize("NFD", s); s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = s.replace("—", "-").replace("=", "-")
    s = re.sub(r"\bste?[\.-]\s*", lambda m: "sainte " if m.group(0).startswith("ste") else "saint ", s)
    s = re.sub(r"\bpte\.", "pointe", s)
    s = re.sub(r"[-'’\.]", " ", s); s = re.sub(r"\s+", " ", s).strip()
    return s
isq = list(csv.DictReader(open("isq_units.csv")))
ASSIGN = {r["key"]: r for r in csv.DictReader(open("town_assignments_toponymie.csv"))}
# A name match set aside: the Commission's record of Mercier (Ville) says the town of Sainte-Philomène took the name
# Mercier on February 3, 1968; which place the « Mercier » printed among the towns of the 1930s is, is not settled.
REJECT = {"mercier"}
by = collections.defaultdict(list)
for m in isq: by[norm(m["muni_name"])].append(m)
rows = []
for f, kind in (("B_cities_1929-1940.csv", "city"), ("B_towns_1929-1940.csv", "town")):
    for x in csv.DictReader(open("readings/" + f)):
        rows.append((kind, x["name_as_printed"], x["data_year"]))
groups = collections.defaultdict(lambda: {"names": set(), "years": set(), "kinds": set()})
for kind, name, y in rows:
    g = groups[norm(name)]; g["names"].add(name); g["years"].add(int(y)); g["kinds"].add(kind)
out = []
for k in sorted(groups):
    g = groups[k]; ms = by.get(k, [])
    a = ASSIGN.get(k)
    if k in REJECT:
        ms = []
    if a:
        want = a["municipality_today"].split("|")
        cand = [m for m in isq if m["muni_name"] == want[0] and (len(want) == 1 or want[1] in m["mrcg_name"] or want[1] in m["dr_name"])]
        assert len(cand) == 1, (k, want, [(m["muni_name"], m["mrcg_name"]) for m in cand])
        m = cand[0]; status = "assigned from a record: " + a["basis"] + " [" + a["read_status"] + "]"
        county, cmm, today, region = m["dr1931_name"], "yes" if m["met_code"] == "663" else "no", m["muni_name"], m["ra_name"]
    elif len(ms) == 1:
        m = ms[0]; status = "name equals one municipality of today (Institut's file)"
        county, cmm, today, region = m["dr1931_name"], "yes" if m["met_code"] == "663" else "no", m["muni_name"], m["ra_name"]
    elif len(ms) > 1:
        status = "name equals %d municipalities of today: not assigned" % len(ms)
        county = " | ".join(sorted({m["dr1931_name"] for m in ms})); cmm = " | ".join(sorted({"yes" if m["met_code"] == "663" else "no" for m in ms}))
        today = " | ".join(m["muni_name"] + " (" + m["mrcg_name"] + ")" for m in ms); region = ""
    else:
        status = "no municipality of today has this name: not assigned"; county = cmm = today = region = ""
    ys = sorted(g["years"])
    out.append([k, "; ".join(sorted(g["names"])), "+".join(sorted(g["kinds"])), "%d-%d (%d years)" % (ys[0], ys[-1], len(ys)),
                today, county, "ring county" if county in RING else "", cmm, status])
w = csv.writer(open("town_list_1929-1940.csv", "w"))
w.writerow(["key", "names_as_printed", "list", "years_printed", "municipality_today", "old_county_1931_division",
            "ring", "in_the_82", "status"])
w.writerows(out)
c = collections.Counter(r[8].split(":")[0][:40] for r in out)
for r in out:
    if r[0] in REJECT: r[8] = "name equals today's Mercier, which took that name in 1968 (Commission de toponymie): not assigned"
with open("town_list_summary.txt", "w") as fh:
    print("distinct places:", len(out), file=fh)
    for k, v in c.items(): print(v, k, file=fh)
    print("\nmatched to a ring county:", file=fh)
    for r in out:
        if r[6]: print("  %-28s %-14s in the 82: %-3s %s" % (r[1][:28], r[5], r[7], r[3]), file=fh)
    print("\nnot assigned, possibly in the ring (the other unassigned names are elsewhere in Québec or on the two islands; see the CSV):", file=fh)
    for r in out:
        if "not assigned" in r[8] and r[0] in ("mercier", "saint marthe"): print("  %-45s %s | %s" % (r[1][:45], r[3], r[4][:110]), file=fh)
print(open("town_list_summary.txt").read())
