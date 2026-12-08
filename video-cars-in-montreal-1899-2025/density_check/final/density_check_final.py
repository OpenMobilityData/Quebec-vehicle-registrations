#!/usr/bin/env python
"""Second independent check: dots_v12.parquet (new placement), with dots.parquet (old) beside it where asked.
Shares no code with the placement program (no script of the placement opened); adapted from my own density_check.py.
Run: python density_check/final/density_check_final.py
"""
import subprocess, warnings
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
_F = _Path(__file__).resolve().parents[2]
def _env(name, default):
    return str(_Path(_os.environ[name]).expanduser() if _os.environ.get(name) else (_F / default).resolve())
OUT = _env("VLR_OUT", "out") + "/density_check/final/"; _os.makedirs(OUT, exist_ok=True)
C = _env("VLR_CACHE", "cache") + "/"
TAB = str(_F / "tables") + "/"
VALUES = str(_F / "island_values_by_year_1899-2025.csv")
FSA_SHP = _env("VLR_FSA_POLYGONS", "data/ForwardSortationAreasRegion.shp")
LIMADMIN = _env("VLR_LIMADMIN", "data/limadmin.json")
FLEET = ["H2Y", "H2Z", "H3A", "H3B", "H4P", "H9P"]
NAMED = "H4A H4B H3S H3T H3V H3W H3X H4V H3G H3H H3A H3B H2X H2L H3Y H3Z H2Y H2Z H3C H4P H9P H5A".split()
LOG = open(OUT + "density_check_final_log.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n"); LOG.flush()
def now(): return subprocess.run(["date"], capture_output=True, text=True).stdout.strip()
P("START", now())

iv = pd.read_csv(VALUES).set_index("year")
bt = pd.read_csv(TAB + "dots_by_year_check.csv").set_index("year")
fsa_saaq = pd.read_csv(TAB + "final_fsa_choice.csv")
land = gpd.read_parquet(C + "land_32188.parquet"); landu = unary_union(land.geometry.values); shapely.prepare(landu); ctr = landu.centroid
roll = gpd.read_parquet(C + "roll_dwellings_32188.parquet")
rc = roll.geometry.centroid; RX = rc.x.values; RY = rc.y.values; RDW = roll.NOMBRE_LOGEMENT.values; RYR = roll.ANNEE_CONSTRUCTION.values
ROLL_M = roll.MUNICIPALITE.values == "50"
ptree = shapely.STRtree(roll.geometry.values)
rall = gpd.read_parquet(C + "roll_all_v2_32188.parquet")
P("roll_all_v2: rows", len(rall), "crs", rall.crs.to_epsg(), "; with dwellings > 0:", int((rall.NOMBRE_LOGEMENT.fillna(0) > 0).sum()), "; without:", int((~(rall.NOMBRE_LOGEMENT.fillna(0) > 0)).sum()))
RA_RES = (rall.NOMBRE_LOGEMENT.fillna(0) > 0).values
atree = shapely.STRtree(rall.geometry.values)
ltree = shapely.STRtree(land.geometry.values)
fs = gpd.read_file(FSA_SHP); fs = fs[fs.FSA.str.startswith("H")].to_crs(32188).dissolve(by="FSA").reset_index()[["FSA", "geometry"]]
ftree = shapely.STRtree(fs.geometry.values)
def idx_of(tree, px, py, nearest=False):
    p = shapely.points(px, py); res = np.full(len(p), -1)
    a, b = tree.query(p, predicate="within"); res[a] = b
    if nearest:
        miss = np.where(res < 0)[0]
        if len(miss): res[miss] = tree.nearest(p[miss])
    return res
ROLL_FSA = idx_of(ftree, RX, RY); rm = idx_of(ltree, RX, RY, True)
th = np.deg2rad(34.0); co, si = np.cos(th), np.sin(th); cx0, cy0 = ctr.x, ctr.y
def turn(px, py):
    dx = px - cx0; dy = py - cy0; return dx * co + dy * si, -dx * si + dy * co
def unturn(tx, ty): return cx0 + tx * co - ty * si, cy0 + tx * si + ty * co
lim = gpd.read_file(LIMADMIN).to_crs(32188); bo = lim[lim.NOM.str.contains("Notre-Dame-de-Gr")]
bc = bo.geometry.unary_union.intersection(landu).centroid
tcx, tcy = turn(bc.x, bc.y); tcy -= 550.0; W = 3399.0; H = W / 3
RTX, RTY = turn(RX, RY)

class Dots:
    def __init__(s, path, label):
        s.label = label; d = pd.read_parquet(path); s.d = d
        s.X = d.x.values.astype("float64"); s.Y = d.y.values.astype("float64"); s.B = d.birth.values; s.D = d.death.values
        s.POOL = d.pool.astype(str).values; s.pts = shapely.points(s.X, s.Y); s.key = s.X * 1e8 + s.Y
        s.FSA = idx_of(ftree, s.X, s.Y); s.MUNI = idx_of(ltree, s.X, s.Y, True); s.TX, s.TY = turn(s.X, s.Y)
    def living(s, Yr): return (s.B <= Yr + 1) & (s.D > Yr + 1)
OLD = Dots(C + "dots.parquet", "OLD (dots.parquet)"); R19 = Dots(C + "dots_v12.parquet", "R19 (dots_v12.parquet)"); NEW = Dots(C + "dots_v12_final.parquet", "NEW = FINAL (dots_v12_final.parquet)")
P("rows: old", len(OLD.d), "new", len(NEW.d), "; new dtypes", dict(NEW.d.dtypes.astype(str)), "; new pool counts", dict(pd.Series(NEW.POOL).value_counts()))
N = NEW

# ------------------------------------------------ (a)
P("\n=== (a) TOTALS, NEW FILE ===")
for alt, f in [("birth<=Y+1 & death>Y+1", lambda y: (N.B <= y + 1) & (N.D > y + 1)), ("birth<Y+1 & death>Y+1", lambda y: (N.B < y + 1) & (N.D > y + 1)),
               ("birth<=Y+1 & death>=Y+1", lambda y: (N.B <= y + 1) & (N.D >= y + 1)), ("birth<Y+1 & death>=Y+1", lambda y: (N.B < y + 1) & (N.D >= y + 1)), ("birth<=Y & death>Y", lambda y: (N.B <= y) & (N.D > y))]:
    P("  convention", alt, ": years differing from the record:", sum(int(f(y).sum()) != int(iv.value[y]) for y in iv.index), "of", len(iv))
rows = []
for Yr in iv.index:
    m = N.living(Yr)
    rows.append(dict(year=Yr, record_value=int(iv.value[Yr]), living_dots=int(m.sum()), living_M=int((m & (N.POOL == "M")).sum()), living_R=int((m & (N.POOL == "R")).sum()),
                     M_target=int(bt.M_target[Yr]), R_target=int(bt.R_target[Yr])))
T = pd.DataFrame(rows); T["diff_total"] = T.living_dots - T.record_value; T["diff_M"] = T.living_M - T.M_target; T["diff_R"] = T.living_R - T.R_target
T.to_csv(OUT + "totals_by_year_final.csv", index=False)
P("years where living dots != record:", int((T.diff_total != 0).sum()), "; M != M_target:", int((T.diff_M != 0).sum()), "; R != R_target:", int((T.diff_R != 0).sum()))
P(T[(T.diff_total != 0) | (T.diff_M != 0) | (T.diff_R != 0)].to_string())
P(T[T.year.isin([1899, 1906, 1914, 1923, 1938, 1958, 1970, 1988, 2000, 2011, 2021, 2024, 2025])].to_string(index=False))
fin = np.isfinite(N.D)
ev = np.concatenate([np.stack([N.B, np.ones(len(N.B))], 1), np.stack([N.D[fin], -np.ones(fin.sum())], 1)]); ev = ev[np.lexsort((ev[:, 1], ev[:, 0]))]
cs = np.cumsum(ev[:, 1]); P("max simultaneously living at any instant (deaths before births at ties):", int(cs.max()), "at data time", ev[cs.argmax(), 0], "; rows with a finite death:", int(fin.sum()))
P("\n--- stack_pos (observed only) ---")
for p in ["M", "R"]:
    g = N.d[N.POOL == p]; sp = g.stack_pos.values; ok = 0; uniq = 0
    for Yr in iv.index:
        s = sp[N.living(Yr)[N.POOL == p]]
        if len(s) == 0: ok += 1; uniq += 1; continue
        u = len(np.unique(s)) == len(s); uniq += u; ok += int(u and s.min() == 0 and s.max() == len(s) - 1)
    P(p, "rows", len(g), "min", sp.min(), "max", sp.max(), "distinct", len(np.unique(sp)), "; year ends (of 127) where living dots hold exactly 0..n-1:", ok, "; where living positions are all distinct:", uniq,
      "; file sorted by birth:", bool((np.diff(g.birth.values) >= 0).all()))
    kk = pd.DataFrame(dict(k=N.key[N.POOL == p], sp=sp)); a = kk.groupby("k").sp.nunique(); b = kk.groupby("sp").k.nunique()
    P("   positions (x,y) carrying more than one stack_pos:", int((a > 1).sum()), "of", len(a), "; stack_pos values carrying more than one position:", int((b > 1).sum()), "of", len(b))

# ------------------------------------------------ (b)
P("\n=== (b) BUG CHECKS, NEW FILE ===")
P("death <= birth:", int((N.D <= N.B).sum()), "; birth < 1899.88:", int((N.B < 1899.88).sum()), "; birth > 2026:", int((N.B > 2026).sum()), "; min birth", N.B.min(), "max birth", N.B.max(),
  "; max finite death", N.D[fin].max(), "; NaN coords", int(np.isnan(N.X).sum() + np.isnan(N.Y).sum()), "; all y multiples of 0.5:", bool((np.mod(N.Y, .5) == 0).all()))
ever = np.zeros(len(N.d), bool)
for Yr in iv.index: ever |= N.living(Yr)
P("rows never living at any year end:", int((~ever).sum()), "; their lifetimes (years):", pd.Series((N.D - N.B)[~ever]).describe().round(3).to_dict() if (~ever).any() else "")
# rows per position and overlapping lives
df = pd.DataFrame(dict(k=N.key, b=N.B, de=N.D, pool=N.POOL)).sort_values(["k", "b"]).reset_index(drop=True)
vc = df.k.value_counts(); P("distinct positions:", len(vc), "; rows per position:", dict(vc.value_counts().sort_index()))
same = df.k.values[1:] == df.k.values[:-1]
ov = same & (df.b.values[1:] < df.de.values[:-1])
P("consecutive rows at the same position (sorted by birth):", int(same.sum()), "; of which the later is born BEFORE the earlier dies (two rows living at once at one position):", int(ov.sum()),
  "; born exactly at the earlier's death:", int((same & (df.b.values[1:] == df.de.values[:-1])).sum()), "; different pools:", int((same & (df.pool.values[1:] != df.pool.values[:-1])).sum()))
# full check (not only consecutive): running max of death within position
df["cummax_de"] = df.groupby("k").de.cummax().groupby(df.k).shift(1)
ov2 = df.b < df.cummax_de
P("rows born while an earlier row at the same position is still living (any earlier row):", int(ov2.sum()))
if ov2.any():
    kk = df.k[ov2].unique(); P("   positions concerned:", len(kk)); P(df[df.k.isin(kk[:6])].to_string())
gap = (df.b.values[1:] - df.de.values[:-1])[same & ~ov]
P("gap between a death and the next birth at the same position (years): ", pd.Series(gap).describe().round(2).to_dict())
big = vc.index[0]; P("the position with most rows (%d):" % vc.iloc[0]); P(df[df.k == big].drop(columns="cummax_de").to_string())

def near_stats(S, Yr):
    m = S.living(Yr); xs, ys = S.X[m], S.Y[m]; t = cKDTree(np.c_[xs, ys])
    v = pd.Series(S.key[m]).value_counts(); k = pd.Series(S.key[m]).map(v).values - 1
    out = "  %s end of %d n=%d | exact same point: with 1 other %d, 2 others %d, 3+ %d, largest group %d" % (S.label, Yr, m.sum(), (k == 1).sum(), (k == 2).sum(), (k >= 3).sum(), v.max())
    for r in [0.5, 2.0]:
        c = t.query_ball_point(np.c_[xs, ys], r, return_length=True, workers=-1) - 1
        out += " | within %.1f m: 1 other %d, 2 others %d, 3+ %d, pairs %d, max %d" % (r, (c == 1).sum(), (c == 2).sum(), (c >= 3).sum(), c.sum() // 2, c.max())
    P(out)
P("\n--- coincident dots among simultaneously living dots ---")
for Yr in [1938, 1970, 2021, 2025]: near_stats(N, Yr)
near_stats(OLD, 2025); near_stats(R19, 2025)

P("\n--- land ---")
for S in [OLD, R19, N]:
    inl = np.zeros(len(S.d), bool)
    for i in range(0, len(S.d), 100000): inl[i:i + 100000] = shapely.contains(landu, S.pts[i:i + 100000])
    S.OUT = ~inl; dl = shapely.distance(S.pts[S.OUT], landu) if S.OUT.any() else np.array([0.0])
    P(S.label, ": rows not inside a land polygon:", int(S.OUT.sum()), "; living end of 2025:", int((S.OUT & S.living(2025)).sum()), "; max distance to land %.2f m ; >1 m: %d ; >30 m: %d" % (dl.max(), (dl > 1).sum(), (dl > 30).sum()))
    if S is N and S.OUT.any():
        q = np.where(S.OUT)[0]; P("   new file, off-land rows: distance distribution", pd.Series(dl).describe().round(2).to_dict())

P("\n--- dots against roll units ---")
for S in [OLD, R19, N]:
    has = np.zeros(len(S.d), bool)
    for i in range(0, len(S.d), 100000):
        a, b = ptree.query(S.pts[i:i + 100000], predicate="dwithin", distance=30.0); has[i + np.unique(a)] = True
    S.FAR = ~has
    P(S.label, ": rows > 30 m from every roll unit with dwellings:", int(S.FAR.sum()), "; living end of 2024:", int((S.FAR & S.living(2024)).sum()), "; living end of 2025:", int((S.FAR & S.living(2025)).sum()))
# new file: every row against roll_all_v2 polygons
ins_res = np.zeros(len(N.d), bool); ins_non = np.zeros(len(N.d), bool); near_any = np.zeros(len(N.d), bool)
for i in range(0, len(N.d), 100000):
    a, b = atree.query(N.pts[i:i + 100000], predicate="within")
    ins_res[i + np.unique(a[RA_RES[b]])] = True; ins_non[i + np.unique(a[~RA_RES[b]])] = True
    a, b = atree.query(N.pts[i:i + 100000], predicate="dwithin", distance=25.0); near_any[i + np.unique(a)] = True
for Yr in [2024, 2025]:
    m = N.living(Yr)
    P("new file, living end of %d: %d ; inside a roll_all_v2 unit WITH dwellings %d ; inside one WITHOUT dwellings %d (both %d) ; inside none %d, of which within 25 m of some unit %d and farther %d" %
      (Yr, m.sum(), (m & ins_res).sum(), (m & ins_non).sum(), (m & ins_res & ins_non).sum(), (m & ~ins_res & ~ins_non).sum(), (m & ~ins_res & ~ins_non & near_any).sum(), (m & ~near_any).sum()))
    P("   of the %d dots > 30 m from every unit with dwellings: inside a unit without dwellings %d ; not inside any unit %d" % ((m & N.FAR).sum(), (m & N.FAR & ins_non).sum(), (m & N.FAR & ~ins_non & ~ins_res).sum()))
    P("   dots inside a unit without dwellings and NOT inside one with dwellings: %d (of which within 30 m of a unit with dwellings: %d)" % ((m & ins_non & ~ins_res).sum(), (m & ins_non & ~ins_res & ~N.FAR).sum()))
smp = np.random.default_rng(20261208).choice(len(N.d), 20000, replace=False); sp_pts = N.pts[smp]; by = N.B[smp]
ni = ptree.nearest(sp_pts); nd = shapely.distance(sp_pts, roll.geometry.values[ni]); res_s = nd <= 25
P("sample of 20,000 rows (new): inside a unit with dwellings %.3f ; within 25 m of one %.4f ; distance p99 %.1f max %.1f" % ((nd == 0).mean(), res_s.mean(), np.percentile(nd, 99), nd.max()))
a, b = ptree.query(sp_pts, predicate="dwithin", distance=25.0); mn = pd.DataFrame(dict(i=a, yr=RYR[b])).groupby("i").yr.min().reindex(range(len(smp))).values
P("   among the %d within 25 m of a unit with dwellings: a unit there built by ceil(birth): %.4f ; failing %d, of which earliest year unknown (9999) %d" %
  (res_s.sum(), (mn[res_s] <= np.ceil(by[res_s])).mean(), (~(mn[res_s] <= np.ceil(by[res_s]))).sum(), (mn[res_s] == 9999).sum()))
# pools
mtl = land.geometry.values[list(land.muni.values).index("Montréal")]; oth_u = unary_union([g for g, n_ in zip(land.geometry.values, land.muni.values) if n_ != "Montréal"])
DM = land.muni.values[N.MUNI]
qa = np.where((N.POOL == "R") & (DM == "Montréal"))[0]; qb = np.where((N.POOL == "M") & (DM != "Montréal"))[0]
da = shapely.distance(N.pts[qa], oth_u) if len(qa) else np.array([0.]); db = shapely.distance(N.pts[qb], mtl) if len(qb) else np.array([0.])
P("pool R rows in the Montréal polygon: %d (max %.1f m from the others' land; > 25 m: %d) ; pool M rows in another municipality: %d (max %.1f m from Montréal's land; > 25 m: %d)" % (len(qa), da.max(), (da > 25).sum(), len(qb), db.max(), (db > 25).sum()))

# ------------------------------------------------ (c)
P("\n=== (c) DOTS AGAINST DWELLINGS ===")
for S in [OLD, N]:
    m = S.living(2025); rows = []
    for i, nm in enumerate(land.muni.values): rows.append(dict(municipality=nm, land_km2=land.land_km2.values[i], dots=int((m & (S.MUNI == i)).sum()), dwellings=int(RDW[rm == i].sum())))
    Mu = pd.DataFrame(rows); oth = Mu[Mu.municipality != "Montréal"]
    Mu = pd.concat([Mu, pd.DataFrame([dict(municipality="FIFTEEN OTHERS", land_km2=oth.land_km2.sum(), dots=oth.dots.sum(), dwellings=oth.dwellings.sum()),
                                      dict(municipality="ISLAND", land_km2=Mu.land_km2.sum(), dots=Mu.dots.sum(), dwellings=Mu.dwellings.sum())])], ignore_index=True)
    Mu["dots_per_dwelling"] = (Mu.dots / Mu.dwellings).round(3); Mu["dots_per_km2"] = (Mu.dots / Mu.land_km2).round(0); S.Mu = Mu
    P("\n", S.label, "end of 2025; by pool: M %d / %d dwellings = %.3f ; R %d / %d = %.3f" % ((m & (S.POOL == "M")).sum(), RDW[ROLL_M].sum(), (m & (S.POOL == "M")).sum() / RDW[ROLL_M].sum(),
                                                                                         (m & (S.POOL == "R")).sum(), RDW[~ROLL_M].sum(), (m & (S.POOL == "R")).sum() / RDW[~ROLL_M].sum()))
MM = OLD.Mu.merge(N.Mu[["municipality", "dots", "dots_per_dwelling", "dots_per_km2"]], on="municipality", suffixes=("_old", "_new"))
MM.to_csv(OUT + "dots_per_dwelling_by_municipality_2025_old_final.csv", index=False); P(MM.to_string(index=False))
# 500 m cells by construction era
gi = pd.MultiIndex.from_arrays([np.floor(RX / 500).astype(int), np.floor(RY / 500).astype(int)])
gw = pd.Series(RDW, index=gi).groupby(level=[0, 1]).sum(); gyr = pd.Series(np.where(RYR <= 2026, RYR, np.nan) * RDW, index=gi).groupby(level=[0, 1]).sum()
gwk = pd.Series(np.where(RYR <= 2026, RDW, 0), index=gi).groupby(level=[0, 1]).sum(); gm = pd.Series(ROLL_M * RDW, index=gi).groupby(level=[0, 1]).sum()
for S in [OLD, R19, N]:
    m = S.living(2025); gd = pd.Series(1, index=pd.MultiIndex.from_arrays([np.floor(S.X[m] / 500).astype(int), np.floor(S.Y[m] / 500).astype(int)])).groupby(level=[0, 1]).sum()
    G = pd.DataFrame(dict(dots=gd, dw=gw, meanyr=gyr / gwk, shareM=gm / gw)).fillna({"dots": 0}); G = G[(G.dw >= 500) & (G.shareM == 1)]; G["r"] = G.dots / G.dw
    P(S.label, ": 500 m cells wholly in Montréal with >= 500 dwellings (n=%d): dots per dwelling p10 %.2f median %.2f p90 %.2f ; correlation with mean construction year %.2f ; by era:" % (len(G), G.r.quantile(.1), G.r.median(), G.r.quantile(.9), G[["r", "meanyr"]].corr().iloc[0, 1]),
      "; ".join("%d-%d: %.3f" % (lo, hi, G[(G.meanyr >= lo) & (G.meanyr < hi)].dots.sum() / G[(G.meanyr >= lo) & (G.meanyr < hi)].dw.sum()) for lo, hi in [(0, 1930), (1930, 1950), (1950, 1970), (1970, 1990), (1990, 2030)]))

P("\n--- the three views, end of 2025 ---")
vrows = []
for name, shift in [("borough hold", 0.0), ("pan at 5,000 m", 5000.0), ("pan end (7,550 m)", 7550.0)]:
    vx, vy = tcx + shift, tcy; rect = Polygon([unturn(vx + a * W / 2, vy + b * H / 2) for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]); lv = rect.intersection(landu); shapely.prepare(lv)
    rin = (np.abs(RTX - vx) <= W / 2) & (np.abs(RTY - vy) <= H / 2); ndw = float(RDW[rin].sum())
    s = 1920.0 / W; gxx, gyy = np.meshgrid(np.arange(1920) + .5, np.arange(640) + .5); pc = np.c_[gxx.ravel(), gyy.ravel()]
    mx, my = unturn(vx - W / 2 + pc[:, 0] / s, vy - H / 2 + pc[:, 1] / s); lmask = shapely.contains_xy(lv, mx, my)
    row = dict(view=name, land_km2=lv.area / 1e6, roll_dwellings=ndw)
    for S, tag in [(OLD, "old"), (N, "new")]:
        m25 = S.living(2025); inv = (np.abs(S.TX - vx) <= W / 2) & (np.abs(S.TY - vy) <= H / 2) & m25
        edge = (np.abs(S.TX - vx) <= W / 2 + 4) & (np.abs(S.TY - vy) <= H / 2 + 4) & m25
        cov = np.isfinite(cKDTree(np.c_[(S.TX[edge] - (vx - W / 2)) * s, (S.TY[edge] - (vy - H / 2)) * s]).query(pc, distance_upper_bound=2.0, workers=-1)[0])
        row.update({"dots_" + tag: int(inv.sum()), "dots_per_dwelling_" + tag: inv.sum() / ndw, "dots_per_km2_land_" + tag: inv.sum() / (lv.area / 1e6), "land_px_covered_r2_" + tag: float((cov & lmask).sum() / lmask.sum())})
        if S is N:
            row["new_dots_over_30m_from_dwelling_units"] = int((inv & S.FAR).sum())
            row["new_dots_by_fsa"] = "; ".join("%s %d" % (a, b) for a, b in pd.Series(fs.FSA.values[S.FSA[inv & (S.FSA >= 0)]]).value_counts().items())
            row["new_dots_end_of_year"] = ", ".join("%d: %d" % (y, int(((np.abs(S.TX - vx) <= W / 2) & (np.abs(S.TY - vy) <= H / 2) & S.living(y)).sum())) for y in [1914, 1938, 1958, 1970, 1988, 2000, 2011, 2021, 2024, 2025])
    vrows.append(row); P("\n", name); [P("   %s: %s" % (k, round(v, 4) if isinstance(v, float) else v)) for k, v in row.items()]
pd.DataFrame(vrows).to_csv(OUT + "views_2025_old_final.csv", index=False)
m25 = N.living(2025); cnt = [int(((np.abs(N.TX - (tcx + s_)) <= W / 2) & (np.abs(N.TY - tcy) <= H / 2) & m25).sum()) for s_ in np.arange(0, 7550.1, 50)]
P("new file, dots in view along the pan (every 50 m): min %d at %d m ; max %d at %d m" % (min(cnt), 50 * int(np.argmin(cnt)), max(cnt), 50 * int(np.argmax(cnt))), "; placement program reports 11,908; 14,656; 8,609 for the three views")

# ------------------------------------------------ (d)
P("\n=== (d) DOTS PER FSA, END OF 2024 ===")
ISL = int(iv.value[2024]); kS = ISL / fsa_saaq.n.sum()
P("SAAQ table: rows %d, sum n %d ; island total %d ; factor island/sum n = %.6f" % (len(fsa_saaq), fsa_saaq.n.sum(), ISL, kS))
def fsa_table(S):
    m = S.living(2024); c = pd.Series(S.FSA[m]).value_counts()
    F = pd.DataFrame(dict(FSA=fs.FSA.values, dots=[int(c.get(i, 0)) for i in range(len(fs))], roll_dwellings=[float(RDW[ROLL_FSA == i].sum()) for i in range(len(fs))]))
    F = F.merge(fsa_saaq.rename(columns={"n": "saaq_n"})[["FSA", "saaq_n", "km2"]], on="FSA", how="outer")
    P(S.label, ": living end of 2024 %d ; in no H polygon %d ; in H polygons absent from the SAAQ table %d" % (m.sum(), int(c.get(-1, 0)), int(F[F.saaq_n.isna()].dots.fillna(0).sum())))
    F = F[F.saaq_n.notna()].copy(); F["dots"] = F.dots.fillna(0).astype(int); F["roll_dwellings"] = F.roll_dwellings.fillna(0); F["fleet"] = F.FSA.isin(FLEET)
    F["saaq_scaled_to_island"] = F.saaq_n * kS; F["ratio_dots_over_saaq"] = F.dots / F.saaq_n; F["ratio_dots_over_scaled"] = F.dots / F.saaq_scaled_to_island
    F["difference_from_scaled"] = F.dots - F.saaq_scaled_to_island
    F["saaq_n_per_dwelling"] = F.saaq_n / F.roll_dwellings.replace(0, np.nan); F["dots_per_dwelling"] = F.dots / F.roll_dwellings.replace(0, np.nan)
    return F
def summ(G, lab):
    k = G.dots.sum() / G.saaq_n.sum(); sc = G.saaq_n * k; r = G.dots / G.saaq_n; rs = G.dots / sc; move = 0.5 * np.abs(G.dots - sc).sum()
    P("  %s: FSAs %d ; dots %d ; SAAQ n %d ; factor %.4f ; ratio dots/n p10 %.3f median %.3f p90 %.3f min %.3f (%s) max %.3f (%s) ; after scaling within ±10 %%: %d, ±25 %%: %d, beyond ±50 %%: %d ; to move %d = %.2f %% ; Pearson %.4f Spearman %.4f" %
      (lab, len(G), G.dots.sum(), G.saaq_n.sum(), k, r.quantile(.1), r.median(), r.quantile(.9), r.min(), G.FSA[r.idxmin()], r.max(), G.FSA[r.idxmax()],
       (np.abs(rs - 1) <= .10).sum(), (np.abs(rs - 1) <= .25).sum(), (np.abs(rs - 1) > .5).sum(), move, 100 * move / G.dots.sum(), np.corrcoef(G.dots, G.saaq_n)[0, 1], G[["dots", "saaq_n"]].corr("spearman").iloc[0, 1]))
FT = {}
for S in [OLD, R19, N]:
    F = fsa_table(S); FT[S.label] = F
    summ(F, "all FSAs of the table"); summ(F[~F.fleet], "without the six fleet FSAs")
    isl = F[(F.saaq_n >= 1000) & (F.roll_dwellings > 0)]; summ(isl, "saaq_n >= 1000 and a roll dwelling"); summ(isl[~isl.fleet], "the same without fleets")
Fo, Fn = FT[OLD.label], FT[N.label]
FF = Fn.merge(Fo[["FSA", "dots", "ratio_dots_over_saaq", "dots_per_dwelling"]].rename(columns={"dots": "dots_old", "ratio_dots_over_saaq": "ratio_old", "dots_per_dwelling": "dots_per_dwelling_old"}), on="FSA")
cols = ["FSA", "saaq_n", "saaq_scaled_to_island", "dots", "ratio_dots_over_saaq", "ratio_dots_over_scaled", "difference_from_scaled", "roll_dwellings", "saaq_n_per_dwelling", "dots_per_dwelling", "km2", "fleet", "dots_old", "ratio_old", "dots_per_dwelling_old"]
FF[cols].sort_values("FSA").round(4).to_csv(OUT + "fsa_dots_vs_saaq_2024_final.csv", index=False)
off = FF[(np.abs(FF.ratio_dots_over_scaled - 1) > .05) & (np.abs(FF.difference_from_scaled) > 100)]
P("\nNEW: FSAs off by more than 5 % AND more than 100 dots from the SAAQ count scaled to the island's total:", len(off)); P(off[cols[:10]].round(3).sort_values("difference_from_scaled").to_string(index=False))
P("NEW: FSAs off by more than 100 dots (any %):", int((np.abs(FF.difference_from_scaled) > 100).sum()), "; off by more than 5 % (any size):", int((np.abs(FF.ratio_dots_over_scaled - 1) > .05).sum()),
  "; largest |difference| after those listed:", FF[~FF.FSA.isin(off.FSA)].difference_from_scaled.abs().max().round(1), "; sum of |difference|/2:", round(FF.difference_from_scaled.abs().sum() / 2, 1))
P(FF[~FF.FSA.isin(off.FSA)].assign(a=lambda t: t.difference_from_scaled.abs()).sort_values("a", ascending=False).head(12)[cols[:7]].round(3).to_string(index=False))
P("\nnamed FSAs, new beside old:"); P(FF[FF.FSA.isin(NAMED)][["FSA", "saaq_n", "saaq_scaled_to_island", "dots", "ratio_dots_over_saaq", "ratio_dots_over_scaled", "dots_old", "ratio_old", "roll_dwellings", "dots_per_dwelling", "dots_per_dwelling_old", "fleet"]].round(3).to_string(index=False))
P("\nwhole table (new):"); P(FF[cols].sort_values("ratio_dots_over_scaled").round(3).to_string(index=False))
# H5A: where are the missing dots? dots within 300 m of the H5A polygon but outside it, inside a non-residential unit
h5 = fs.geometry.values[list(fs.FSA.values).index("H5A")]; m24 = N.living(2024)
P("\nH5A polygon area m2: %.0f ; new dots inside %d ; scaled SAAQ %.0f" % (h5.area, int((m24 & (N.FSA == list(fs.FSA.values).index("H5A"))).sum()), 2450 * kS))
# units of roll_all_v2 touching H5A and the living dots inside those units
ui = atree.query(h5, predicate="intersects"); P("   roll_all_v2 units intersecting the H5A polygon: %d (with dwellings %d) ; their total area m2 %.0f ; area inside H5A %.0f" % (len(ui), RA_RES[ui].sum(), shapely.area(rall.geometry.values[ui]).sum(), sum(g.intersection(h5).area for g in rall.geometry.values[ui])))
if len(ui):
    uu = unary_union(rall.geometry.values[ui][~RA_RES[ui]]) if (~RA_RES[ui]).any() else None
    if uu is not None:
        near = np.where(m24 & (shapely.distance(N.pts, h5.centroid) < 1500) if False else m24)[0]
        bx = uu.bounds; cand = np.where(m24 & (N.X >= bx[0]) & (N.X <= bx[2]) & (N.Y >= bx[1]) & (N.Y <= bx[3]))[0]
        inu = cand[shapely.contains(uu, N.pts[cand])]
        P("   living dots (end 2024) inside those non-residential units: %d ; of which inside the H5A polygon %d ; in other FSAs: %s" % (len(inu), int((N.FSA[inu] == list(fs.FSA.values).index("H5A")).sum()), dict(pd.Series(fs.FSA.values[N.FSA[inu]]).value_counts())))

# ------------------------------------------------ (e)
P("\n=== (e) DOTS REMOVED IN YEARS WHEN THE POOL'S TOTAL RISES (new file; old beside it) ===")
erows = []
for S in [OLD, N]:
    for p in ["M", "R", "both"]:
        sel = np.ones(len(S.d), bool) if p == "both" else (S.POOL == p)
        liv = {y: int((S.living(y) & sel).sum()) for y in range(1898, 2026)}
        for y in range(1899, 2026):
            de = int((sel & (S.D > y) & (S.D <= y + 1)).sum()); bi = int((sel & (S.B > y) & (S.B <= y + 1)).sum())
            erows.append(dict(file=S.label[:3], pool=p, year=y, living_start=liv[y - 1], living_end=liv[y], births=bi, deaths=de, rises=liv[y] > liv[y - 1]))
E = pd.DataFrame(erows); E["decade"] = E.year // 10 * 10; E.to_csv(OUT + "births_deaths_by_year_old_final.csv", index=False)
P("deaths counted in year Y = rows with Y < death <= Y+1 (data time); 'rises' = the pool's living dots at the end of Y exceed those at the end of Y-1.")
P("share A = deaths in rising years of the decade / sum of the living dots at the end of those same years (a mean yearly rate); share B = the same deaths / mean living dots at the decade's ten year ends (a decade total).")
for p in ["M", "R"]:
    out = []
    for dec, g in E[(E.file == "NEW") & (E.pool == p)].groupby("decade"):
        r = g[g.rises]; a_old = E[(E.file == "OLD") & (E.pool == p) & (E.decade == dec)]; ro = a_old[a_old.rises]
        out.append(dict(decade=dec, rising_years=len(r), deaths_in_rising_years=int(r.deaths.sum()), share_A_pct=round(100 * r.deaths.sum() / max(r.living_end.sum(), 1), 2), share_B_pct=round(100 * r.deaths.sum() / max(g.living_end.mean(), 1), 2),
                        deaths_in_falling_years=int(g[~g.rises].deaths.sum()), net_fall_in_falling_years=int((g[~g.rises].living_start - g[~g.rises].living_end).sum()),
                        OLD_deaths_in_rising_years=int(ro.deaths.sum())))
    P("\npool", p); P(pd.DataFrame(out).to_string(index=False))
g = E[(E.file == "NEW") & (E.pool == "both")]; out = []
for dec, q in g.groupby("decade"):
    # rising defined per pool: sum the two pools' deaths in their own rising years
    r = E[(E.file == "NEW") & (E.pool != "both") & (E.decade == dec) & E.rises]
    out.append(dict(decade=dec, deaths_in_rising_pool_years=int(r.deaths.sum()), share_B_pct=round(100 * r.deaths.sum() / q.living_end.mean(), 2), share_A_pct=round(100 * r.deaths.sum() / max(r.living_end.sum(), 1), 2)))
P("\nboth pools (each pool's own rising years)"); P(pd.DataFrame(out).to_string(index=False))
P("worst single years (new, both pools' deaths in own rising years / living at end):");
w = E[(E.file == "NEW") & (E.pool != "both") & E.rises].assign(s=lambda t: 100 * t.deaths / t.living_end).sort_values("s", ascending=False).head(12); P(w[["pool", "year", "living_start", "living_end", "births", "deaths", "s"]].round(2).to_string(index=False))

# ------------------------------------------------ (f)
P("\n=== (f) 100 m x 100 m CELLS, END OF 2025 ===")
cells = {}
for S in [OLD, R19, N]:
    m = S.living(2025); c = pd.Series(1, index=pd.MultiIndex.from_arrays([np.floor(S.X[m] / 100).astype(int), np.floor(S.Y[m] / 100).astype(int)])).groupby(level=[0, 1]).sum(); cells[S.label] = c
    P(S.label, ": occupied cells %d ; max %d ; p99 %.0f ; p99.9 %.0f ; cells with > 200 dots: %d ; > 500: %d ; > 1000: %d" % (len(c), c.max(), c.quantile(.99), c.quantile(.999), (c > 200).sum(), (c > 500).sum(), (c > 1000).sum()))
rdw_c = pd.Series(RDW, index=pd.MultiIndex.from_arrays([np.floor(RX / 100).astype(int), np.floor(RY / 100).astype(int)])).groupby(level=[0, 1]).sum()
m = N.living(2025); cx = np.floor(N.X / 100).astype(int); cy = np.floor(N.Y / 100).astype(int)
top = cells[N.label].sort_values(ascending=False).head(10); rows = []
for (i, j), n in top.items():
    q = m & (cx == i) & (cy == j); f = pd.Series(fs.FSA.values[N.FSA[q & (N.FSA >= 0)]]).value_counts()
    rows.append(dict(cell_x0=i * 100, cell_y0=j * 100, dots_new=int(n), dots_old=int(cells[OLD.label].get((i, j), 0)), dots_r19=int(cells[R19.label].get((i, j), 0)), fsa="; ".join("%s %d" % t for t in f.items()), roll_dwellings_centroid_in_cell=float(rdw_c.get((i, j), 0)),
                     dots_over_30m_from_dwelling_units=int((q & N.FAR).sum()), dots_inside_unit_without_dwellings=int((q & ins_non & ~ins_res).sum()), distinct_points=int(len(np.unique(N.key[q])))))
TT = pd.DataFrame(rows); TT.to_csv(OUT + "densest_100m_cells_2025_final.csv", index=False); P(TT.to_string(index=False))
top = cells[OLD.label].sort_values(ascending=False).head(5); P("old file, five densest cells:", [(i * 100, j * 100, int(n), int(cells[N.label].get((i, j), 0))) for (i, j), n in top.items()], "(x0, y0, old, new)")

# ------------------------------------------------ the two piles of the previous placement (R19), and rebirth overlap in the three files
P("\n=== PILES OF THE PREVIOUS PLACEMENT (R19), AND OVERLAPPING LIVES, THREE FILES ===")
vc19 = pd.Series(R19.key).value_counts(); k19 = vc19.index[0]; i19 = np.where(R19.key == k19)[0][0]; h1j = (R19.X[i19], R19.Y[i19])
P("the previous placement's (R19) position with most rows (%d rows): x %.2f y %.1f, FSA %s" % (vc19.iloc[0], h1j[0], h1j[1], fs.FSA.values[R19.FSA[i19]]))
for S in [OLD, R19, N]:
    m = S.living(2025)
    for lab, (px, py) in [("H2Y pile (300415, 5040787)", (300415.0, 5040787.0)), ("H1J point", h1j)]:
        dd = np.hypot(S.X - px, S.Y - py)
        P("  %s | %s: living dots end of 2025 within 2 m %d, within 5 m %d, within 25 m %d" % (S.label, lab, (m & (dd <= 2)).sum(), (m & (dd <= 5)).sum(), (m & (dd <= 25)).sum()))
    df_ = pd.DataFrame(dict(k=S.key, b=S.B, de=S.D)).sort_values(["k", "b"]).reset_index(drop=True)
    df_["prev"] = df_.groupby("k").de.cummax().groupby(df_.k).shift(1)
    vv = df_.k.value_counts()
    P("  %s | rows born at a position where an earlier row is still living: %d (positions %d) ; most rows at one position %d" % (S.label, int((df_.b < df_.prev).sum()), df_.k[df_.b < df_.prev].nunique(), vv.iloc[0]))
    xs, ys = S.X[m], S.Y[m]; t = cKDTree(np.c_[xs, ys]); c = t.query_ball_point(np.c_[xs, ys], 2.0, return_length=True, workers=-1)
    j = c.argmax(); P("  %s | largest number of living dots (end of 2025) inside one 2 m disc centred on a dot, the dot included: %d, at x %.1f y %.1f ; dots with 5+ others within 2 m: %d ; 10+: %d" % (S.label, c.max(), xs[j], ys[j], (c >= 6).sum(), (c >= 11).sum()))
P("\nEND", now()); LOG.close()
