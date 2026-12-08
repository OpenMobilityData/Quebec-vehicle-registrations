#!/usr/bin/env python
"""Independent recount of the dots of the vehicles-long-record video.
Shares no code with the placement program: written from the data files and the brief only.
Run: python density_check/density_check.py  (log to density_check_log.txt)
"""
import sys, os, time, warnings, subprocess
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
# Locations (no private path): environment variables, with defaults relative to the folder
# video-cars-in-montreal-1899-2025/ (see scripts/paths.py for the same names). The checker shares no code with the
# programs of scripts/. Its outputs go to <VLR_OUT>/density_check/; two of its tables hold coordinates (the densest
# 100 m cells; the non-residential units with dots) and are not in the repository.
import os as _os
from pathlib import Path as _Path
_F = _Path(__file__).resolve().parents[1]
def _env(name, default):
    return str(_Path(_os.environ[name]).expanduser() if _os.environ.get(name) else (_F / default).resolve())
OUT = _env("VLR_OUT", "out") + "/density_check/"; _os.makedirs(OUT, exist_ok=True)
C = _env("VLR_CACHE", "cache") + "/"
TAB = str(_F / "tables") + "/"
VALUES = str(_F / "island_values_by_year_1899-2025.csv")
FSA_SHP = _env("VLR_FSA_POLYGONS", "data/ForwardSortationAreasRegion.shp")
LIMADMIN = _env("VLR_LIMADMIN", "data/limadmin.json")

FLEET = ["H2Y", "H2Z", "H3A", "H3B", "H4P", "H9P"]
LOG = open(OUT + "density_check_log.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a)
    print(s); LOG.write(s + "\n"); LOG.flush()
def now(): return subprocess.run(["date"], capture_output=True, text=True).stdout.strip()
P("START", now())

# ---------------------------------------------------------------- load
d = pd.read_parquet(C + "dots.parquet")
P("dots rows", len(d), "dtypes", dict(d.dtypes.astype(str)))
X = d.x.values.astype("float64"); Y = d.y.values.astype("float64")
B = d.birth.values; D = d.death.values; POOL = d.pool.astype(str).values
P("float32 spacing at x=295000:", float(np.spacing(np.float32(295000))), " at y=5041700:", float(np.spacing(np.float32(5041700))),
  "(so y is stored on a 0.5 m grid, x on a 0.03 m grid)")
P("share of y values that are multiples of 0.5:", float((np.mod(Y, 0.5) == 0).mean()))
land = gpd.read_parquet(C + "land_32188.parquet"); P("land crs", land.crs.to_epsg(), "rows", len(land), "km2 sum", land.land_km2.sum(), "area/1e6", land.area.sum() / 1e6)
roll = gpd.read_parquet(C + "roll_dwellings_32188.parquet"); P("roll crs", roll.crs.to_epsg(), "rows", len(roll), "dwellings", roll.NOMBRE_LOGEMENT.sum())
iv = pd.read_csv(VALUES).set_index("year")
bt = pd.read_csv(TAB + "dots_by_year_check.csv").set_index("year")
fsa_saaq = pd.read_csv(TAB + "final_fsa_choice.csv")

def living(Yr):  # living at the END of year Yr
    return (B <= Yr + 1) & (D > Yr + 1)

# ---------------------------------------------------------------- (a) totals
P("\n=== (a) TOTALS ===")
rows = []
for Yr in iv.index:
    m = living(Yr)
    rows.append(dict(year=Yr, record_value=int(iv.value[Yr]), living_dots=int(m.sum()),
                     living_M=int((m & (POOL == "M")).sum()), living_R=int((m & (POOL == "R")).sum()),
                     placement_total_target=int(bt.total_target[Yr]), M_target=int(bt.M_target[Yr]), R_target=int(bt.R_target[Yr])))
T = pd.DataFrame(rows)
T["diff_total"] = T.living_dots - T.record_value; T["diff_M"] = T.living_M - T.M_target; T["diff_R"] = T.living_R - T.R_target
T["placement_target_vs_record"] = T.placement_total_target - T.record_value
T.to_csv(OUT + "totals_by_year.csv", index=False)
P("convention tested: living at end of year Y  <=>  birth <= Y+1  and  death > Y+1")
for alt, f in [("birth<Y+1 & death>Y+1", lambda y: (B < y + 1) & (D > y + 1)), ("birth<=Y+1 & death>=Y+1", lambda y: (B <= y + 1) & (D >= y + 1)),
               ("birth<=Y & death>Y", lambda y: (B <= y) & (D > y))]:
    P("  alternative", alt, ": years differing from the record:", sum(int(f(y).sum()) != int(iv.value[y]) for y in iv.index), "of", len(iv))
P("years (of %d) where living dots != record value:" % len(T), int((T.diff_total != 0).sum()))
P("years where M != M_target:", int((T.diff_M != 0).sum()), "; R != R_target:", int((T.diff_R != 0).sum()),
  "; placement program total_target != record:", int((T.placement_target_vs_record != 0).sum()))
P(T[(T.diff_total != 0) | (T.diff_M != 0) | (T.diff_R != 0)].to_string())
P(T[T.year.isin([1899, 1906, 1914, 1923, 1938, 1958, 1970, 1988, 2000, 2011, 2021, 2024, 2025])].to_string(index=False))
P("max living dots over all year ends:", int(T.living_dots.max()), "in", int(T.year[T.living_dots.idxmax()]))
# finer: max simultaneously living at ANY instant (event sweep)
ev = np.concatenate([np.stack([B, np.ones(len(B))], 1), np.stack([D[np.isfinite(D)], -np.ones(np.isfinite(D).sum())], 1)])
ev = ev[np.lexsort((ev[:, 1], ev[:, 0]))]  # deaths before births at equal times
cs = np.cumsum(ev[:, 1]); i = cs.argmax()
P("max simultaneously living at any instant (deaths applied before births at ties):", int(cs.max()), "at data time", ev[i, 0])

# stack_pos
P("\n--- stack_pos ---")
for p in ["M", "R"]:
    g = d[POOL == p]; sp = g.stack_pos.values
    P(p, "rows", len(g), "stack_pos min", sp.min(), "max", sp.max(), "distinct", len(np.unique(sp)), "; file order sorted by birth:", bool((np.diff(g.birth.values) >= 0).all()))
    ok = True
    for Yr in iv.index:
        m = living(Yr)[POOL == p]; s = sp[m]
        if len(s) and not (len(np.unique(s)) == len(s) and s.min() == 0 and s.max() == len(s) - 1): ok = False
    P("   at every year end the living dots of the pool carry exactly the positions 0..n-1, each once:", ok)
    dd = g[np.isfinite(g.death.values)]
    P("   dots that die:", len(dd), "; of all dying dots, share whose stack_pos is >= the pool's living count just after their death is not tested; lifetimes of dying dots (years): median %.2f max %.2f" % ((dd.death - dd.birth).median(), (dd.death - dd.birth).max()))
    # LIFO test: when a dot dies, is it the highest living position?
    # sample of deaths
    smp = dd.sample(min(300, len(dd)), random_state=1)
    lifo = 0
    for _, r in smp.iterrows():
        alive = (g.birth.values <= r.death) & (g.death.values >= r.death)
        lifo += int(r.stack_pos == sp[alive].max())
    P("   in a sample of %d deaths, the dying dot held the highest position among dots living at that instant in %d (last in, first out)" % (len(smp), lifo))

# ---------------------------------------------------------------- (b) bugs
P("\n=== (b) BUG CHECKS ===")
P("death <= birth:", int((D <= B).sum()), "; birth < 1899.88:", int((B < 1899.88).sum()), "; birth > 2026:", int((B > 2026).sum()),
  "; min birth", B.min(), "max birth", B.max(), "; finite deaths", int(np.isfinite(D).sum()), "max finite death", D[np.isfinite(D)].max())
ever = np.zeros(len(d), bool)
for Yr in iv.index: ever |= living(Yr)
P("rows never living at any year end:", int((~ever).sum()), "(born and dead between two year ends)")
nv = d[~ever]
if len(nv): P("   their births by decade:", dict((nv.birth // 10 * 10).astype(int).value_counts().sort_index()), "max lifetime", float((nv.death - nv.birth).max()))
P("NaN coordinates:", int(np.isnan(X).sum() + np.isnan(Y).sum()))

def near_stats(xs, ys, label):
    t = cKDTree(np.c_[xs, ys]); out = {}
    key = pd.Series(list(zip(xs, ys)))
    vc = pd.Series(xs * 1e8 + ys).value_counts()  # exact (x,y) key: y multiple of .5, x<1e6
    k = pd.Series(xs * 1e8 + ys).map(vc).values - 1
    P(" ", label, "n =", len(xs))
    P("    exact same (x, y): dots sharing their point with 0 others %d, 1 other %d, 2 others %d, 3+ others %d ; distinct points %d ; largest group %d" %
      ((k == 0).sum(), (k == 1).sum(), (k == 2).sum(), (k >= 3).sum(), len(vc), vc.max()))
    for r in [0.5, 2.0]:
        c = t.query_ball_point(np.c_[xs, ys], r, return_length=True, workers=-1) - 1
        P("    within %.1f m: dots with 0 others %d, 1 other %d, 2 others %d, 3+ others %d ; pairs %d ; max neighbours %d" %
          (r, (c == 0).sum(), (c == 1).sum(), (c == 2).sum(), (c >= 3).sum(), c.sum() // 2, c.max()))
        out[r] = c
    return k, out

# roll centroids and tree
rc = roll.geometry.centroid; RX = rc.x.values; RY = rc.y.values
RDW = roll.NOMBRE_LOGEMENT.values; RYR = roll.ANNEE_CONSTRUCTION.values
P("roll construction year: min", RYR.min(), "max", RYR.max(), "; ==1900:", int((RYR == 1900).sum()), "; ==1910:", int((RYR == 1910).sum()),
  "; >2026 (unknown code):", int((RYR > 2026).sum()), dict(pd.Series(RYR[RYR > 2026]).value_counts()), "; <1800:", int((RYR < 1800).sum()))
rtree = cKDTree(np.c_[RX, RY])

P("\n--- duplicates and near-coincident dots among dots living at the same time ---")
for Yr in [1938, 1970, 2021, 2025]:
    m = living(Yr); k, nb = near_stats(X[m], Y[m], "living at end of %d" % Yr)
    if Yr == 2025:
        dist, idx = rtree.query(np.c_[X[m], Y[m]])
        dwn = RDW[idx]
        for lab, sel in [("exact-duplicate dots", k >= 1), ("dots with 3+ others within 2 m", nb[2.0] >= 3), ("dots with no other within 2 m", nb[2.0] == 0), ("all living dots", np.ones(m.sum(), bool))]:
            P("    %s (n=%d): dwellings of the roll unit with the nearest centroid: median %.0f, mean %.1f, share with >=50 dwellings %.3f" %
              (lab, sel.sum(), np.median(dwn[sel]) if sel.sum() else np.nan, dwn[sel].mean() if sel.sum() else np.nan, (dwn[sel] >= 50).mean() if sel.sum() else np.nan))
        K2025 = k; NB2025 = nb; M2025 = m

# my own simulation of the stated placement rule, to say what coincidence the rule itself produces
P("\n--- what the stated rule alone would give (my own simulation, end of 2025; NOT the placement program's code) ---")
rng = np.random.default_rng(12345)
n25 = int(M2025.sum()); elig = RYR <= 2025
w = np.where(elig, RDW, 0.0); w = w / w.sum()
pick = rng.choice(len(RDW), size=n25, p=w)
rad = 25 * np.sqrt(rng.random(n25)); ang = 2 * np.pi * rng.random(n25)
sx = (RX[pick] + rad * np.cos(ang)).astype("float32").astype("float64"); sy = (RY[pick] + rad * np.sin(ang)).astype("float32").astype("float64")
P("  simulation: %d dots, unit drawn with weight = dwellings among units with year <= 2025 (unknown-year units left out), uniform in a 25 m disc about the unit's centroid, stored as float32" % n25)
near_stats(sx, sy, "SIMULATED")
P("  (the simulation ignores the two pools' different rates and the births in earlier years on fewer buildings; it shows the order of size only)")

# land / water
P("\n--- dots against land ---")
landu = unary_union(land.geometry.values); shapely.prepare(landu)
ctr = landu.centroid; P("centroid of the union of land:", ctr.x, ctr.y)
pts = shapely.points(X, Y)
inland = np.zeros(len(d), bool)
for i in range(0, len(d), 100000):
    inland[i:i + 100000] = shapely.contains(landu, pts[i:i + 100000])
out = ~inland
dl = shapely.distance(pts[out], landu)
P("dots (all rows) not inside a land polygon:", int(out.sum()), "= %.3f %%" % (100 * out.mean()))
P("   distance to land of those: <=5 m %d, 5-25 m %d, 25-30 m %d, >30 m %d ; max %.1f m" % ((dl <= 5).sum(), ((dl > 5) & (dl <= 25)).sum(), ((dl > 25) & (dl <= 30)).sum(), (dl > 30).sum(), dl.max() if len(dl) else 0))
P("   among dots living at end of 2025: not on land", int((out & M2025).sum()), "= %.3f %%" % (100 * (out & M2025).sum() / M2025.sum()))
DOT_OUT = out; DOT_DL = np.zeros(len(d)); DOT_DL[out] = dl

# distance to roll units
P("\n--- dots against roll units with dwellings ---")
dc, ic = rtree.query(np.c_[X, Y], workers=-1)
P("distance from each dot (all rows) to the nearest unit CENTROID: median %.1f, p90 %.1f, p99 %.1f, max %.1f ; >25 m: %d ; >25.5 m: %d ; >30 m: %d" %
  (np.median(dc), np.percentile(dc, 90), np.percentile(dc, 99), dc.max(), (dc > 25).sum(), (dc > 25.5).sum(), (dc > 30).sum()))
ptree = shapely.STRtree(roll.geometry.values)
haspoly = np.zeros(len(d), bool)
for i in range(0, len(d), 100000):
    a, b = ptree.query(pts[i:i + 100000], predicate="dwithin", distance=30.0)
    haspoly[i + np.unique(a)] = True
P("dots farther than 30 m from every roll unit POLYGON:", int((~haspoly).sum()))
far = np.where(~haspoly)[0]
if len(far):
    P("   their distance to nearest centroid: ", pd.Series(dc[far]).describe().to_dict())

# test of the origin of the offset: is every dot within 25 m of some centroid of a unit built by its birth year?
P("\n--- sample of 20,000 dots: nearest unit and construction year ---")
smp = np.random.default_rng(20261208).choice(len(d), 20000, replace=False)
sp_pts = pts[smp]
ni = ptree.nearest(sp_pts); nd = shapely.distance(sp_pts, roll.geometry.values[ni])
P("distance to nearest unit polygon (0 = inside): share inside %.3f ; median %.1f ; p90 %.1f ; p99 %.1f ; max %.1f" % ((nd == 0).mean(), np.median(nd), np.percentile(nd, 90), np.percentile(nd, 99), nd.max()))
P("distance to nearest unit centroid: median %.1f ; p90 %.1f ; p99 %.1f ; max %.1f" % (np.median(dc[smp]), np.percentile(dc[smp], 90), np.percentile(dc[smp], 99), dc[smp].max()))
by = B[smp]
yr_near_poly = RYR[ni]; yr_near_c = RYR[ic[smp]]
for lab, yr in [("nearest polygon", yr_near_poly), ("nearest centroid", yr_near_c)]:
    known = yr <= 2026
    P("  %s: unit year unknown %d ; default 1900/1910 %d ; among known: built in or before the dot's birth year (year <= floor(birth)) %.4f ; year <= ceil(birth) %.4f" %
      (lab, (~known).sum(), np.isin(yr, [1900, 1910]).sum(), (yr[known] <= np.floor(by[known])).mean(), (yr[known] <= np.ceil(by[known])).mean()))
# any unit with centroid within R m, built by birth
for R in [25.0, 25.5, 30.0]:
    lst = rtree.query_ball_point(np.c_[X[smp], Y[smp]], R)
    anyc = np.array([len(l) > 0 for l in lst])
    ok_fl = np.array([bool(len(l)) and bool((RYR[l] <= np.floor(b)).any()) for l, b in zip(lst, by)])
    ok_ce = np.array([bool(len(l)) and bool((RYR[l] <= np.ceil(b)).any()) for l, b in zip(lst, by)])
    P("  a unit centroid within %.1f m: %.4f of the sample ; one built by floor(birth): %.4f ; by ceil(birth): %.4f" % (R, anyc.mean(), ok_fl.mean(), ok_ce.mean()))
# which eligibility rule? for dots failing floor rule at 25.5, show
lst = rtree.query_ball_point(np.c_[X[smp], Y[smp]], 25.5)
minyr = np.array([RYR[l].min() if len(l) else 99999 for l in lst])
gap = minyr - by
P("  earliest construction year among centroids within 25.5 m minus birth (decimal): share > 0: %.4f ; > 1: %.4f ; max %.2f" % ((gap > 0).mean(), (gap > 1).mean(), gap[minyr < 9999].max()))
bad = smp[(gap > 1) & (minyr < 9999)]
P("  examples where no unit within 25.5 m was built by birth+1:", len(bad)); P(pd.DataFrame(dict(x=X[bad], y=Y[bad], pool=POOL[bad], birth=B[bad], minyr=minyr[(gap > 1) & (minyr < 9999)])).head(10).to_string())

# ---------------------------------------------------------------- municipalities, dots per dwelling
P("\n=== (c) DOTS AGAINST DWELLINGS ===")
ltree = shapely.STRtree(land.geometry.values)
def muni_of(px, py):
    p = shapely.points(px, py); res = np.full(len(p), -1)
    a, b = ltree.query(p, predicate="within"); res[a] = b
    miss = np.where(res < 0)[0]
    if len(miss): res[miss] = ltree.nearest(p[miss])
    return res
rm = muni_of(RX, RY)
P("roll MUNICIPALITE code vs land polygon of the unit's centroid:")
P(pd.crosstab(roll.MUNICIPALITE.values, land.muni.values[rm]).apply(lambda r: "%s:%d" % (r.idxmax(), r.max()) + (" (+%d elsewhere)" % (r.sum() - r.max()) if r.sum() != r.max() else ""), axis=1).to_string())
ROLL_M = (roll.MUNICIPALITE.values == "50")
dm = muni_of(X, Y)
DOT_MUNI = land.muni.values[dm]
P("pool vs land polygon of the dot (all rows): pool M in Montréal polygon %d, elsewhere %d ; pool R in Montréal polygon %d, elsewhere %d" %
  (((POOL == "M") & (DOT_MUNI == "Montréal")).sum(), ((POOL == "M") & (DOT_MUNI != "Montréal")).sum(), ((POOL == "R") & (DOT_MUNI == "Montréal")).sum(), ((POOL == "R") & (DOT_MUNI != "Montréal")).sum()))
P("   (a dot counted in the neighbouring polygon is expected near a boundary, from the 25 m offset)")
for Yr in [2024, 2025]:
    m = living(Yr); elig = RYR <= Yr
    rows = []
    for i, nm in enumerate(land.muni.values):
        rows.append(dict(municipality=nm, land_km2=land.land_km2.values[i], dots=int((m & (dm == i)).sum()), dwellings_all=int(RDW[rm == i].sum()),
                         dwellings_built_by_year=int(RDW[(rm == i) & elig].sum())))
    Mu = pd.DataFrame(rows)
    tot = dict(municipality="ISLAND", land_km2=Mu.land_km2.sum(), dots=Mu.dots.sum(), dwellings_all=Mu.dwellings_all.sum(), dwellings_built_by_year=Mu.dwellings_built_by_year.sum())
    oth = Mu[Mu.municipality != "Montréal"]
    o = dict(municipality="FIFTEEN OTHERS", land_km2=oth.land_km2.sum(), dots=oth.dots.sum(), dwellings_all=oth.dwellings_all.sum(), dwellings_built_by_year=oth.dwellings_built_by_year.sum())
    Mu = pd.concat([Mu, pd.DataFrame([o, tot])], ignore_index=True)
    Mu["dots_per_dwelling"] = (Mu.dots / Mu.dwellings_all).round(3); Mu["dots_per_km2"] = (Mu.dots / Mu.land_km2).round(0)
    Mu.to_csv(OUT + "dots_per_dwelling_by_municipality_%d.csv" % Yr, index=False)
    P("\nend of %d (dots by the land polygon they fall in; dwellings by the unit's centroid):" % Yr); P(Mu.to_string(index=False))
    P("  by POOL: M %d dots / %d dwellings (roll code 50) = %.3f ; R %d / %d = %.3f ; placement program's table: eligible dwellings M %d, R %d" %
      ((m & (POOL == "M")).sum(), RDW[ROLL_M].sum(), (m & (POOL == "M")).sum() / RDW[ROLL_M].sum(), (m & (POOL == "R")).sum(), RDW[~ROLL_M].sum(), (m & (POOL == "R")).sum() / RDW[~ROLL_M].sum(),
       bt.eligible_dwellings_M[Yr], bt.eligible_dwellings_R[Yr]))

# 500 m grid: spread of dots per dwelling within Montréal (old vs new buildings effect)
m = living(2025)
gx = np.floor(X[m] / 500).astype(int); gy = np.floor(Y[m] / 500).astype(int)
gd = pd.Series(1, index=pd.MultiIndex.from_arrays([gx, gy])).groupby(level=[0, 1]).sum()
gw = pd.Series(RDW, index=pd.MultiIndex.from_arrays([np.floor(RX / 500).astype(int), np.floor(RY / 500).astype(int)])).groupby(level=[0, 1]).sum()
gyr = pd.Series(np.where(RYR <= 2026, RYR, np.nan) * RDW, index=gw.index if False else pd.MultiIndex.from_arrays([np.floor(RX / 500).astype(int), np.floor(RY / 500).astype(int)])).groupby(level=[0, 1]).sum()
gwk = pd.Series(np.where(RYR <= 2026, RDW, 0), index=pd.MultiIndex.from_arrays([np.floor(RX / 500).astype(int), np.floor(RY / 500).astype(int)])).groupby(level=[0, 1]).sum()
gm = pd.Series(ROLL_M.astype(float) * RDW, index=pd.MultiIndex.from_arrays([np.floor(RX / 500).astype(int), np.floor(RY / 500).astype(int)])).groupby(level=[0, 1]).sum()
G = pd.DataFrame(dict(dots=gd, dw=gw, meanyr=gyr / gwk, shareM=gm / gw)).fillna({"dots": 0})
G = G[G.dw >= 500]; G["r"] = G.dots / G.dw
for lab, sel in [("cells wholly in Montréal (roll code 50)", G.shareM == 1), ("cells wholly in the fifteen others", G.shareM == 0)]:
    g = G[sel]
    P("500 m cells with >= 500 dwellings, %s: n=%d ; dots per dwelling p10 %.2f, median %.2f, p90 %.2f, min %.2f, max %.2f ; correlation with dwelling-weighted mean construction year %.2f" %
      (lab, len(g), g.r.quantile(.1), g.r.median(), g.r.quantile(.9), g.r.min(), g.r.max(), g[["r", "meanyr"]].corr().iloc[0, 1]))
    for lo, hi in [(0, 1930), (1930, 1950), (1950, 1970), (1970, 1990), (1990, 2030)]:
        s = g[(g.meanyr >= lo) & (g.meanyr < hi)]
        if len(s): P("     mean construction year %d-%d: cells %d, dots %d / dwellings %d = %.3f" % (lo, hi, len(s), s.dots.sum(), s.dw.sum(), s.dots.sum() / s.dw.sum()))

# ---------------------------------------------------------------- views
P("\n--- the three views, end of 2025 ---")
th = np.deg2rad(34.0); co, si = np.cos(th), np.sin(th); cx0, cy0 = ctr.x, ctr.y
def turn(px, py):
    dx = px - cx0; dy = py - cy0
    return dx * co + dy * si, -dx * si + dy * co
def unturn(tx, ty):
    return cx0 + tx * co - ty * si, cy0 + tx * si + ty * co
lim = gpd.read_file(LIMADMIN); P("limadmin crs", lim.crs, "rows", len(lim))
lim = lim.to_crs(32188)
bo = lim[lim.NOM.str.contains("Notre-Dame-de-Gr")]; P("borough rows:", list(bo.NOM))
bgeom = bo.geometry.unary_union.intersection(landu); bc = bgeom.centroid
P("centroid of [borough ∩ land]:", bc.x, bc.y, "; borough∩land km2", bgeom.area / 1e6)
tcx, tcy = turn(bc.x, bc.y); tcy -= 550.0
W = 3399.0; H = W / 3
TX, TY = turn(X, Y); RTX, RTY = turn(RX, RY)
fs = gpd.read_file(FSA_SHP); P("FSA file crs", fs.crs, "rows", len(fs))
fs = fs[fs.FSA.str.startswith("H")].to_crs(32188).dissolve(by="FSA").reset_index()[["FSA", "geometry"]]
P("H FSAs after dissolve:", len(fs))
ftree = shapely.STRtree(fs.geometry.values)
def fsa_of(px, py):
    p = shapely.points(px, py); res = np.full(len(p), -1)
    a, b = ftree.query(p, predicate="within"); res[a] = b
    return res
m25 = living(2025)
DOT_FSA = fsa_of(X, Y); ROLL_FSA = fsa_of(RX, RY)
vrows = []
for name, shift in [("borough hold", 0.0), ("pan at 5,000 m", 5000.0), ("pan end (7,550 m)", 7550.0)]:
    vx, vy = tcx + shift, tcy
    inv = (np.abs(TX - vx) <= W / 2) & (np.abs(TY - vy) <= H / 2)
    rin = (np.abs(RTX - vx) <= W / 2) & (np.abs(RTY - vy) <= H / 2)
    corners = [unturn(vx + a * W / 2, vy + b * H / 2) for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    rect = Polygon(corners); lv = rect.intersection(landu)
    nd_ = int((inv & m25).sum()); ndw = float(RDW[rin].sum())
    # raster coverage 1920 x 640, disc radius 2 px, pixel covered if its centre is within 2 px of a dot
    s = 1920.0 / W
    px = (TX[inv & m25] - (vx - W / 2)) * s; py = (TY[inv & m25] - (vy - H / 2)) * s
    # include dots just outside the view whose disc reaches in
    edge = (np.abs(TX - vx) <= W / 2 + 4) & (np.abs(TY - vy) <= H / 2 + 4) & m25
    ex = (TX[edge] - (vx - W / 2)) * s; ey = (TY[edge] - (vy - H / 2)) * s
    gxx, gyy = np.meshgrid(np.arange(1920) + 0.5, np.arange(640) + 0.5)
    pc = np.c_[gxx.ravel(), gyy.ravel()]
    dd_, _ = cKDTree(np.c_[ex, ey]).query(pc, distance_upper_bound=2.0, workers=-1)
    cov = np.isfinite(dd_)
    mx, my = unturn(vx - W / 2 + pc[:, 0] / s, vy - H / 2 + pc[:, 1] / s)
    shapely.prepare(lv)
    lmask = shapely.contains_xy(lv, mx, my)
    # same with radius 1 px for comparison
    cov1 = np.isfinite(cKDTree(np.c_[ex, ey]).query(pc, distance_upper_bound=1.0, workers=-1)[0])
    # area that carries buildings: pixels within 25 m of a unit polygon is costly; use pixels within 25 m of a unit centroid as a rough "reachable" area
    rr = (np.abs(RTX - vx) <= W / 2 + 30) & (np.abs(RTY - vy) <= H / 2 + 30)
    reach = np.isfinite(cKDTree(np.c_[RX[rr], RY[rr]]).query(np.c_[mx, my], distance_upper_bound=25.0, workers=-1)[0])
    # FSAs under the view
    fa = [(fs.FSA[i], fs.geometry.values[i].intersection(rect).area / rect.area) for i in ftree.query(rect, predicate="intersects")]
    fa = sorted([f for f in fa if f[1] > 0.005], key=lambda t: -t[1])
    dfs = pd.Series(fs.FSA.values[DOT_FSA[inv & m25 & (DOT_FSA >= 0)]]).value_counts()
    row = dict(view=name, centre_x=unturn(vx, vy)[0], centre_y=unturn(vx, vy)[1], width_m=W, height_m=H, view_km2=W * H / 1e6, land_km2=lv.area / 1e6,
               living_dots=nd_, roll_units=int(rin.sum()), roll_dwellings=ndw, dots_per_dwelling=nd_ / ndw, dots_per_km2_land=nd_ / (lv.area / 1e6),
               land_pixels=int(lmask.sum()), share_land_pixels_covered_r2px=float((cov & lmask).sum() / lmask.sum()),
               share_land_pixels_covered_r1px=float((cov1 & lmask).sum() / lmask.sum()),
               share_land_pixels_within_25m_of_a_unit_centroid=float((reach & lmask).sum() / lmask.sum()),
               share_of_those_covered_r2px=float((cov & lmask & reach).sum() / (reach & lmask).sum()),
               sum_disc_area_over_land_area=nd_ * np.pi * 3.54 ** 2 / lv.area,
               fsas_by_share_of_view="; ".join("%s %.0f%%" % (a, 100 * b) for a, b in fa),
               dots_by_fsa="; ".join("%s %d" % (a, b) for a, b in dfs.items()))
    vrows.append(row)
    P("\n", name); [P("   %s: %s" % (k, v if not isinstance(v, float) else round(v, 4))) for k, v in row.items()]
    # dots in the same view at ends of other years
    P("   living dots in this view at the end of: " + ", ".join("%d: %d" % (y, int((inv & living(y)).sum())) for y in [1914, 1938, 1958, 1970, 1988, 2000, 2011, 2021, 2024, 2025]))
pd.DataFrame(vrows).to_csv(OUT + "views_2025.csv", index=False)
# along the pan
cnt = [int(((np.abs(TX - (tcx + s_)) <= W / 2) & (np.abs(TY - tcy) <= H / 2) & m25).sum()) for s_ in np.arange(0, 7550.1, 50)]
P("\nliving dots in view along the pan (every 50 m, end of 2025): min %d at %d m ; max %d at %d m ; at 0 m %d ; at 7,550 m %d" %
  (min(cnt), 50 * int(np.argmin(cnt)), max(cnt), 50 * int(np.argmax(cnt)), cnt[0], cnt[-1]))
P("   the placement program reported: about 22,910 at the hold; 11,263 to 28,784 along the pan")
for dy in [0.0, 550.0]:
    P("   without/with the 550 m move (tcy %+.0f): dots at hold = %d" % (dy, int(((np.abs(TX - tcx) <= W / 2) & (np.abs(TY - (tcy + dy)) <= H / 2) & m25).sum())))

# ---------------------------------------------------------------- (d) FSA
P("\n=== (d) DOTS PER FSA, END OF 2024, AGAINST THE SAAQ'S COUNT ===")
m24 = living(2024)
P("SAAQ table rows:", len(fsa_saaq), "; sum of n:", int(fsa_saaq.n.sum()), "; island record value end of 2024:", int(iv.value[2024]), "; difference:", int(iv.value[2024] - fsa_saaq.n.sum()),
  "; sum km2", round(fsa_saaq.km2.sum(), 2))
dots_f = pd.Series(DOT_FSA[m24]).value_counts()
nof = int(dots_f.get(-1, 0))
P("living dots end of 2024:", int(m24.sum()), "; in no H polygon:", nof)
if nof:
    q = m24 & (DOT_FSA < 0); P("   of those, not on land:", int((q & DOT_OUT).sum()), "; max distance to land %.1f m" % DOT_DL[q].max())
F = pd.DataFrame(dict(FSA=fs.FSA.values))
F["dots"] = [int(dots_f.get(i, 0)) for i in range(len(fs))]
F["dots_pool_M"] = [int(((DOT_FSA == i) & m24 & (POOL == "M")).sum()) for i in range(len(fs))]
F["roll_dwellings"] = [float(RDW[ROLL_FSA == i].sum()) for i in range(len(fs))]
F["poly_km2"] = fs.geometry.area.values / 1e6
F = F.merge(fsa_saaq.rename(columns={"n": "saaq_n"})[["FSA", "saaq_n", "km2", "eligible"]], on="FSA", how="outer")
notin = F[F.saaq_n.isna() & (F.dots.fillna(0) > 0)]
P("H polygons holding dots but absent from the SAAQ table:", len(notin), "with", int(notin.dots.sum()), "dots:", list(zip(notin.FSA, notin.dots.astype(int))))
P("SAAQ table FSAs with no polygon:", list(F[F.poly_km2.isna()].FSA), " ; with a polygon but 0 dots:", list(F[(F.dots == 0) & F.saaq_n.notna()].FSA))
P("roll dwellings in no H polygon:", float(RDW[ROLL_FSA < 0].sum()))
F = F[F.saaq_n.notna()].copy(); F["dots"] = F.dots.fillna(0).astype(int); F["roll_dwellings"] = F.roll_dwellings.fillna(0)
F["fleet"] = F.FSA.isin(FLEET)
F["ratio_dots_over_saaq"] = F.dots / F.saaq_n; F["difference"] = F.dots - F.saaq_n
F["saaq_n_per_dwelling"] = F.saaq_n / F.roll_dwellings.replace(0, np.nan); F["dots_per_dwelling"] = F.dots / F.roll_dwellings.replace(0, np.nan)
k_all = F.dots.sum() / F.saaq_n.sum()
F["saaq_scaled_to_dots"] = F.saaq_n * k_all; F["ratio_after_scaling"] = F.dots / F.saaq_scaled_to_dots
nf = ~F.fleet; k_nf = F.dots[nf].sum() / F.saaq_n[nf].sum()
F["ratio_after_scaling_no_fleet"] = np.where(nf, F.dots / (F.saaq_n * k_nf), np.nan)
F["dots_per_km2"] = F.dots / F.km2; F["saaq_per_km2"] = F.saaq_n / F.km2
cols = ["FSA", "saaq_n", "dots", "ratio_dots_over_saaq", "difference", "roll_dwellings", "saaq_n_per_dwelling", "dots_per_dwelling", "km2", "fleet",
        "saaq_scaled_to_dots", "ratio_after_scaling", "ratio_after_scaling_no_fleet", "dots_per_km2", "saaq_per_km2", "dots_pool_M"]
F[cols].sort_values("FSA").round(4).to_csv(OUT + "fsa_dots_vs_saaq_2024.csv", index=False)
def summ(G, lab):
    k = G.dots.sum() / G.saaq_n.sum(); sc = G.saaq_n * k; r = G.dots / G.saaq_n
    move = 0.5 * np.abs(G.dots - sc).sum()
    P("\n%s: FSAs %d ; sum dots %d ; sum SAAQ n %d ; scaling factor (dots/n) %.4f" % (lab, len(G), G.dots.sum(), G.saaq_n.sum(), k))
    P("   ratio dots/saaq_n: p10 %.3f, median %.3f, p90 %.3f, min %.3f (%s), max %.3f (%s)" % (r.quantile(.1), r.median(), r.quantile(.9), r.min(), G.FSA[r.idxmin()], r.max(), G.FSA[r.idxmax()]))
    rs = G.dots / sc
    P("   ratio after scaling: p10 %.3f, median %.3f, p90 %.3f ; FSAs within ±10 %%: %d, within ±25 %%: %d, beyond ±50 %%: %d" %
      (rs.quantile(.1), rs.median(), rs.quantile(.9), (np.abs(rs - 1) <= .10).sum(), (np.abs(rs - 1) <= .25).sum(), (np.abs(rs - 1) > .5).sum()))
    P("   dots that would have to move between FSAs to match (half the sum of |dots - scaled SAAQ|): %d = %.1f %% of the dots" % (move, 100 * move / G.dots.sum()))
    P("   correlation dots vs saaq_n: %.3f ; Spearman %.3f" % (np.corrcoef(G.dots, G.saaq_n)[0, 1], G[["dots", "saaq_n"]].corr("spearman").iloc[0, 1]))
    return k
summ(F, "ALL FSAs of the SAAQ table"); summ(F[nf], "WITHOUT the six fleet FSAs")
big = F[F.saaq_n >= 1000]
sh = ["FSA", "saaq_n", "dots", "ratio_dots_over_saaq", "ratio_after_scaling", "roll_dwellings", "saaq_n_per_dwelling", "dots_per_dwelling", "km2", "fleet"]
P("\nten most OVER-filled (dots/saaq_n highest; FSAs with saaq_n >= 1000):"); P(big.sort_values("ratio_dots_over_saaq", ascending=False).head(10)[sh].round(3).to_string(index=False))
P("\nten most UNDER-filled (FSAs with saaq_n >= 1000):"); P(big.sort_values("ratio_dots_over_saaq").head(10)[sh].round(3).to_string(index=False))
P("\nFSAs with saaq_n < 1000:"); P(F[F.saaq_n < 1000][sh].round(3).to_string(index=False))
P("\nnamed FSAs:"); P(F[F.FSA.isin("H4A H4B H3S H3T H3V H3W H3X H4V H3G H3H H3A H3B H2X H2L H3Z H3Y H3C H2Y H2Z H3P H4P H9P".split())][sh + ["ratio_after_scaling_no_fleet"]].round(3).to_string(index=False))
P("\nwhole table:"); P(F[cols].sort_values("ratio_dots_over_saaq").round(3).to_string(index=False))
# by pool: SAAQ n in FSAs whose dots are >=95% pool M versus the rest
F["shareM"] = F.dots_pool_M / F.dots.replace(0, np.nan)
for lab, sel in [("FSAs with >= 95 % of dots from pool M", F.shareM >= .95), ("FSAs with <= 5 % from pool M", F.shareM <= .05), ("mixed", (F.shareM > .05) & (F.shareM < .95))]:
    g = F[sel]; P("%s: n=%d, dots %d, SAAQ n %d, ratio %.3f, dwellings %d, SAAQ per dwelling %.3f, dots per dwelling %.3f" % (lab, len(g), g.dots.sum(), g.saaq_n.sum(), g.dots.sum() / g.saaq_n.sum(), g.roll_dwellings.sum(), g.saaq_n.sum() / g.roll_dwellings.sum(), g.dots.sum() / g.roll_dwellings.sum()))

# ---------------------------------------------------------------- supplementary checks (added after the first run)
P("\n=== SUPPLEMENT ===")
# 1. dots more than 30 m off the land polygons: are they inside / near a roll unit polygon (a lot reaching over water)?
q = np.where(DOT_OUT & (DOT_DL > 30))[0]
ni_ = ptree.nearest(pts[q]); nd_ = shapely.distance(pts[q], roll.geometry.values[ni_])
P("dots > 30 m off the land polygons: %d ; inside a roll unit polygon %d ; within 25 m of one %d ; farther %d ; dwellings of those units: median %.0f ; area of those units (m2): median %.0f, max %.0f" %
  (len(q), (nd_ == 0).sum(), (nd_ <= 25).sum(), (nd_ > 25).sum(), np.median(RDW[ni_]), np.median(roll.geometry.values[ni_].__class__ and shapely.area(roll.geometry.values[ni_])), shapely.area(roll.geometry.values[ni_]).max()))
P("   by land polygon nearest:", dict(pd.Series(DOT_MUNI[q]).value_counts()))
# 2. construction year, using unit POLYGONS within 25 m of the dot (the offset is evidently not about the centroid)
a, b = ptree.query(sp_pts, predicate="dwithin", distance=25.0)
df = pd.DataFrame(dict(i=a, yr=RYR[b])); mn = df.groupby("i").yr.min().reindex(range(len(smp)))
P("sample of 20,000: a unit polygon within 25 m: %.4f ; earliest construction year among them <= floor(birth): %.4f ; <= ceil(birth): %.4f ; <= birth+1: %.4f" %
  (mn.notna().mean(), (mn.values <= np.floor(by)).mean(), (mn.values <= np.ceil(by)).mean(), (mn.values <= by + 1).mean()))
viol = np.where(~(mn.values <= np.ceil(by)))[0]
P("   dots with NO unit polygon within 25 m built by ceil(birth): %d of 20,000 ; their earliest year minus birth: " % len(viol), pd.Series(mn.values[viol] - by[viol]).describe().round(1).to_dict())
P("   of those, earliest unit year is 9999 (unknown): %d" % int((mn.values[viol] == 9999).sum()))
P(pd.DataFrame(dict(x=X[smp][viol], y=Y[smp][viol], pool=POOL[smp][viol], birth=by[viol], earliest_unit_year_within_25m=mn.values[viol])).head(12).to_string())
# same share by birth period
bp = pd.cut(by, [1899, 1930, 1950, 1970, 1990, 2011, 2027])
P("   share with a unit polygon within 25 m built by ceil(birth), by birth period:", pd.Series((mn.values <= np.ceil(by))).groupby(bp).mean().round(4).to_dict())
# 3. dots lying in the other pool's territory: distance to their own pool's land
mtl = land.geometry.values[list(land.muni.values).index("Montréal")]; oth_u = unary_union([g for g, n_ in zip(land.geometry.values, land.muni.values) if n_ != "Montréal"])
qa = np.where((POOL == "R") & (DOT_MUNI == "Montréal"))[0]; da = shapely.distance(pts[qa], oth_u)
qb = np.where((POOL == "M") & (DOT_MUNI != "Montréal"))[0]; db = shapely.distance(pts[qb], mtl)
P("pool R dots in/nearest the Montréal polygon: %d ; distance to the fifteen others' land: <=25 m %d, >25 m %d, max %.1f" % (len(qa), (da <= 25).sum(), (da > 25).sum(), da.max()))
P("pool M dots in/nearest another municipality: %d ; distance to Montréal's land: <=25 m %d, >25 m %d, max %.1f" % (len(qb), (db <= 25).sum(), (db > 25).sum(), db.max()))
for lab, qq, dd2 in [("R", qa, da), ("M", qb, db)]:
    f = qq[dd2 > 25]
    if len(f):
        n2 = ptree.nearest(pts[f]); P("   pool %s dots > 25 m inside the other territory: roll MUNICIPALITE code of the nearest unit polygon:" % lab, dict(pd.Series(roll.MUNICIPALITE.values[n2]).value_counts()))
# 4. FSA summary restricted to the island's FSAs with saaq_n >= 1000
isl = F[(F.saaq_n >= 1000) & (F.roll_dwellings > 0)]
summ(isl, "FSAs with saaq_n >= 1000 and at least one roll dwelling")
summ(isl[~isl.fleet], "the same, without the six fleet FSAs")
# 5. what the three views would hold if every FSA's dots were scaled to the SAAQ's share (end of 2024)
ratio = dict(zip(F.FSA, F.ratio_after_scaling))
for name, shift in [("borough hold", 0.0), ("pan at 5,000 m", 5000.0), ("pan end (7,550 m)", 7550.0)]:
    inv = (np.abs(TX - (tcx + shift)) <= W / 2) & (np.abs(TY - tcy) <= H / 2) & m24 & (DOT_FSA >= 0)
    f_ = fs.FSA.values[DOT_FSA[inv]]; r_ = np.array([ratio.get(z, np.nan) for z in f_])
    exp = np.nansum(1.0 / r_[r_ > 0])
    P("%s, end of 2024: dots in view %d ; if each FSA's dots were scaled to the SAAQ's share (uniformly within the FSA): %.0f ; dots are %.2f times that" % (name, inv.sum(), exp, inv.sum() / exp))
P("\nEND", now()); LOG.close()
