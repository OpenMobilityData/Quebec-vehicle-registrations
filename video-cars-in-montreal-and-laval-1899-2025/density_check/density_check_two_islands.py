"""Independent check of the dots file of the video « Cars in Montréal and Laval, 1899–2025 »
(dots_two_islands_final.parquet: the island of Montréal and Laval).
Shares no code with the placement program (no script of the placement opened); adapted from the checker's own
scripts of the companion folder (video-cars-in-montreal-1899-2025/density_check/).
Run: python density_check/density_check_two_islands.py
"""
import subprocess, warnings, os
import numpy as np, pandas as pd, geopandas as gpd, shapely, pyogrio
from shapely.ops import unary_union
from scipy.spatial import cKDTree
warnings.filterwarnings("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
# Locations (no private path): environment variables, with the defaults of scripts/paths.py (the checker shares no
# code with the programs of scripts/). Its outputs go to <VLR_OUT>/density_check/; one of its tables holds
# coordinates (the densest 100 m cells) and is not in the repository.
from pathlib import Path as _Path
_F = _Path(__file__).resolve().parents[1]
_I = _F.parent / "video-cars-in-montreal-1899-2025"
def _env(name, default):
    return str(_Path(os.environ[name]).expanduser() if os.environ.get(name) else _Path(default).resolve())
OUT = _env("VLR_OUT", _F / "out") + "/density_check/"; os.makedirs(OUT, exist_ok=True)
C = _env("VLR_CACHE", _I / "cache") + "/"
C2 = _env("VLR_CACHE2", _Path(C) / "two_islands") + "/"
TAB = str(_F / "tables") + "/"
FSA_SHP = _env("VLR_FSA_POLYGONS", _I / "data/ForwardSortationAreasRegion.shp")
DA_SHP = _env("VLR_CENSUS_DA", _I / "data/lda_000a21a_e/lda_000a21a_e.shp")
GPKG = _env("VLR_QC_ROLL", _I / "data/Role_2026_2.gpkg")
LOG = open(OUT + "density_check_two_islands_log.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n"); LOG.flush()
def now(): return subprocess.run(["date"], capture_output=True, text=True).stdout.strip()
P("START", now())

d = pd.read_parquet(C2 + "dots_two_islands_final.parquet")
X = d.x.values.astype("float64"); Y = d.y.values.astype("float64"); B = d.birth.values; D = d.death.values; POOL = d.pool.astype(str).values
KEY = X * 1e8 + Y
P("rows", len(d), dict(pd.Series(POOL).value_counts()), "; dtypes", dict(d.dtypes.astype(str)), "; all y multiples of 0.5:", bool((np.mod(Y, .5) == 0).all()))
tv = pd.read_csv(str(_F / "two_islands_values_by_year_1899-2025.csv")).set_index("year"); bt = pd.read_csv(str(_I / "tables" / "dots_by_year_check.csv")).set_index("year")
def living(Yr): return (B <= Yr + 1) & (D > Yr + 1)

# ------------------------------------------------ (a)
P("\n=== (a) TOTALS ===")
for alt, f in [("birth<=Y+1 & death>Y+1", lambda y: (B <= y + 1) & (D > y + 1)), ("birth<Y+1 & death>Y+1", lambda y: (B < y + 1) & (D > y + 1)),
               ("birth<=Y+1 & death>=Y+1", lambda y: (B <= y + 1) & (D >= y + 1)), ("birth<Y+1 & death>=Y+1", lambda y: (B < y + 1) & (D >= y + 1))]:
    P("  convention", alt, ": years where island (M+R) differs:", sum(int((f(y) & (POOL != "L")).sum()) != int(tv.island[y]) for y in tv.index),
      "; Laval differs:", sum(int((f(y) & (POOL == "L")).sum()) != int(tv.laval[y]) for y in tv.index), "of", len(tv))
rows = []
for Yr in tv.index:
    m = living(Yr); r = dict(year=Yr, island_table=int(tv.island[Yr]), laval_table=int(tv.laval[Yr]), total_table=int(tv.total[Yr]))
    for p in "MRL": r["living_" + p] = int((m & (POOL == p)).sum())
    r.update(M_target=int(bt.M_target[Yr]), R_target=int(bt.R_target[Yr]), island_target_v12=int(bt.total_target[Yr])); rows.append(r)
T = pd.DataFrame(rows); T["island_dots"] = T.living_M + T.living_R; T["total_dots"] = T.island_dots + T.living_L
T["d_island"] = T.island_dots - T.island_table; T["d_laval"] = T.living_L - T.laval_table; T["d_total"] = T.total_dots - T.total_table
T["d_M"] = T.living_M - T.M_target; T["d_R"] = T.living_R - T.R_target; T["table_island_minus_v12_target"] = T.island_table - T.island_target_v12
T.to_csv(OUT + "totals_by_year_two_islands.csv", index=False)
P("years (of %d) where island dots != table: %d ; Laval != table: %d ; total != table: %d ; table total != island+laval: %d" % (len(T), (T.d_island != 0).sum(), (T.d_laval != 0).sum(), (T.d_total != 0).sum(), (tv.total != tv.island + tv.laval).sum()))
P("years where M != M_target or R != R_target (dots_by_year_check.csv):", list(T.year[(T.d_M != 0) | (T.d_R != 0)]))
P(T[(T.d_M != 0) | (T.d_R != 0) | (T.table_island_minus_v12_target != 0)][["year", "island_table", "island_target_v12", "table_island_minus_v12_target", "living_M", "M_target", "d_M", "living_R", "R_target", "d_R"]].to_string(index=False))
P(T[T.year.isin([1899, 1905, 1906, 1914, 1923, 1938, 1942, 1943, 1946, 1947, 1958, 1970, 1988, 2000, 2011, 2021, 2024, 2025])][["year", "island_table", "island_dots", "living_M", "living_R", "laval_table", "living_L", "total_table", "total_dots"]].to_string(index=False))
P("first year with a Laval dot:", int(T.year[T.living_L > 0].min()), "; Laval max", int(T.living_L.max()), "in", int(T.year[T.living_L.idxmax()]))
fin = np.isfinite(D)
P("death <= birth:", {p: int(((D <= B) & (POOL == p)).sum()) for p in "MRL"}, "; birth < 1899.88:", int((B < 1899.88).sum()), "; birth > 2026:", int((B > 2026).sum()), "; L births min %.3f max %.3f ; NaN coords %d" % (B[POOL == "L"].min(), B[POOL == "L"].max(), int(np.isnan(X).sum() + np.isnan(Y).sum())))
ever = np.zeros(len(d), bool)
for Yr in tv.index: ever |= living(Yr)
P("rows never living at any year end, by pool:", {p: int((~ever & (POOL == p)).sum()) for p in "MRL"})
if (~ever).any(): P("   their births:", pd.Series(B[~ever]).describe().round(2).to_dict(), "lifetimes:", pd.Series((D - B)[~ever]).describe().round(3).to_dict())
for p in "MRL":
    sp = d.stack_pos.values[POOL == p]; uniq = ok = 0
    for Yr in tv.index:
        s = sp[living(Yr)[POOL == p]]
        if len(s) == 0: uniq += 1; ok += 1; continue
        u = len(np.unique(s)) == len(s); uniq += u; ok += int(u and s.min() == 0 and s.max() == len(s) - 1)
    P("stack_pos pool", p, ": year ends where living values are distinct:", uniq, "; exactly 0..n-1:", ok)

# ------------------------------------------------ (b)
P("\n=== (b) M AND R ROWS AGAINST dots_v12_final.parquet ===")
f = pd.read_parquet(C + "dots_v12_final.parquet"); f["pool"] = f.pool.astype(str)
t = d[POOL != "L"].copy(); t["pool"] = t.pool.astype(str)
P("rows: v12 final %d (M %d, R %d) ; two-islands M+R %d (M %d, R %d)" % (len(f), (f.pool == "M").sum(), (f.pool == "R").sum(), len(t), (t.pool == "M").sum(), (t.pool == "R").sum()))
cols = ["x", "y", "pool", "birth", "death"]
fa = f[cols].copy(); ta = t[cols].copy()
fa["n"] = fa.groupby(cols).cumcount(); ta["n"] = ta.groupby(cols).cumcount()
mg = fa.merge(ta, on=cols + ["n"], how="outer", indicator=True)
P("identical rows (x, y, pool, birth, death): %d ; only in v12 final: %d ; only in two-islands: %d" % ((mg._merge == "both").sum(), (mg._merge == "left_only").sum(), (mg._merge == "right_only").sum()))
lo = mg[mg._merge == "left_only"]; ro = mg[mg._merge == "right_only"]
P("only in v12 final: by pool", dict(lo.pool.value_counts()), "; birth range %.3f-%.3f ; death: finite %d (range %s), inf %d" % (lo.birth.min(), lo.birth.max(), np.isfinite(lo.death).sum(), (lo.death[np.isfinite(lo.death)].min(), lo.death[np.isfinite(lo.death)].max()) if np.isfinite(lo.death).any() else "", np.isinf(lo.death).sum()))
P("only in two-islands: by pool", dict(ro.pool.value_counts()), "; birth range %.3f-%.3f ; births by integer year %s ; deaths (finite) by integer year %s ; inf deaths %d" %
  (ro.birth.min(), ro.birth.max(), dict(np.floor(ro.birth).astype(int).value_counts().sort_index()), dict(np.floor(ro.death[np.isfinite(ro.death)]).astype(int).value_counts().sort_index()), np.isinf(ro.death).sum()))
kl = set(zip(lo.x, lo.y)); kr = set(zip(ro.x, ro.y))
P("distinct positions: only-in-v12 %d ; only-in-two-islands %d ; common %d ; in v12 not in new %d ; in new not in v12 %d" % (len(kl), len(kr), len(kl & kr), len(kl - kr), len(kr - kl)))
allpos_f = set(zip(f.x, f.y)); allpos_t = set(zip(t.x, t.y))
P("ALL distinct positions: v12 final %d ; two-islands M+R %d ; in new but not in v12 final %d ; in v12 final but not in new %d" % (len(allpos_f), len(allpos_t), len(allpos_t - allpos_f), len(allpos_f - allpos_t)))
# describe the episode: a v12 row (b, d) replaced by (b, d1) and (b2, d)?
lo2 = lo.assign(k=list(zip(lo.x, lo.y))); ro2 = ro.assign(k=list(zip(ro.x, ro.y)))
ex = []
for k_, g in list(lo2.groupby("k"))[:5]: ex.append((g[cols].to_dict("records"), ro2[ro2.k == k_][cols].to_dict("records")))
for a_, b_ in ex: P("   example position: v12 rows", [(r["pool"], round(r["birth"], 3), r["death"]) for r in a_], "-> new rows", [(r["pool"], round(r["birth"], 3), round(r["death"], 3) if np.isfinite(r["death"]) else r["death"]) for r in b_])
# split test
s1 = ro2[np.isfinite(ro2.death)].groupby("k").agg(b1=("birth", "min"), d1=("death", "min"), n=("birth", "size")); s2 = ro2.groupby("k").agg(b2=("birth", "max"), d2=("death", "max"), n2=("birth", "size"))
l1 = lo2.groupby("k").agg(b=("birth", "first"), dd=("death", "first"), nl=("birth", "size"))
j = l1.join(s1, how="left").join(s2, how="left")
P("positions of v12-only rows: %d ; with exactly 1 v12 row and 2 new rows: %d ; of those, first new row keeps the birth and dies in [1943.9, 1947): %d ; second new row keeps the death and is born in [1947, 1948]: %d" %
  (len(j), ((j.nl == 1) & (j.n2 == 2)).sum(), ((j.nl == 1) & (j.n2 == 2) & (j.b1 == j.b) & (j.d1 >= 1943.9) & (j.d1 < 1947)).sum(), ((j.nl == 1) & (j.n2 == 2) & (j.d2 == j.dd) & (j.b2 >= 1947) & (j.b2 <= 1948)).sum()))
P("   deaths of the first halves: by data-time year", dict(np.floor(j.d1.dropna()).astype(int).value_counts().sort_index()), "; births of the second halves: range %.4f-%.4f" % (j.b2.min(), j.b2.max()))
for Yr in range(1941, 1949):
    mf = (f.birth <= Yr + 1) & (f.death > Yr + 1); mt = (t.birth <= Yr + 1) & (t.death > Yr + 1)
    P("   end of %d: v12 final living %d (M %d, R %d) ; two-islands M+R %d (M %d, R %d) ; difference %d" % (Yr, mf.sum(), (mf & (f.pool == "M")).sum(), (mf & (f.pool == "R")).sum(), mt.sum(), (mt & (t.pool == "M")).sum(), (mt & (t.pool == "R")).sum(), mt.sum() - mf.sum()))
P("stack_pos identical on the identical rows: checked on merge with stack_pos:", int(f.merge(t, on=cols + ["stack_pos"], how="inner").shape[0]), "rows match with stack_pos included")
del f, t, mg, fa, ta

# ------------------------------------------------ Laval layers
P("\n=== LAVAL LAYERS ===")
da = gpd.read_file(DA_SHP, where="DAUID LIKE '2465%'"); P("dissemination areas of CD 2465:", len(da), "crs", da.crs.to_epsg() if da.crs else None, "; sum LANDAREA km2", round(float(da.LANDAREA.astype(float).sum()), 2))
da = da.to_crs(32188); lav = unary_union(da.geometry.values); shapely.prepare(lav); P("dissolved polygon km2 (digital boundary, includes water at the shore):", round(lav.area / 1e6, 2))
pts_u = pyogrio.read_dataframe(GPKG, layer="rol_unite_p_2026", where="code_mun = '65005'", columns=["code_mun", "mat18"]); P("roll points Laval:", len(pts_u), "crs", pts_u.crs.to_epsg(), "; distinct mat18", pts_u.mat18.nunique())
att = pyogrio.read_dataframe(GPKG, layer="b05v_unite_evaln_2026", where="code_mun = '65005'", columns=["code_mun", "mat18", "rl0311a", "rl0307a", "rl0105a"], read_geometry=False); P("roll attribute rows Laval:", len(att), "; distinct mat18", att.mat18.nunique())
att["dw"] = pd.to_numeric(att.rl0311a, errors="coerce").fillna(0); att["yr"] = pd.to_numeric(att.rl0307a, errors="coerce")
U = pts_u.to_crs(32188).merge(att.drop_duplicates(["code_mun", "mat18"]), on=["code_mun", "mat18"], how="left")
P("joined units:", len(U), "; no attribute row:", int(U.dw.isna().sum()), "; dwellings total", float(U.dw.sum()), "; units with dwellings", int((U.dw > 0).sum()), "; year known among those", int(((U.dw > 0) & U.yr.notna() & (U.yr > 1600) & (U.yr <= 2026)).sum()),
  "; year values odd:", dict(U.yr[(U.dw > 0) & ~((U.yr > 1600) & (U.yr <= 2026))].value_counts(dropna=False).head(5)))
P("   geometry types:", dict(U.geom_type.value_counts()), "; parts per geometry max:", int(shapely.get_num_geometries(U.geometry.values).max()))
U["dw"] = U.dw.fillna(0); _c = U.geometry.centroid; UX = _c.x.values; UY = _c.y.values; RES = U.dw.values > 0
P("   roll points outside the dissolved Laval polygon:", int((~shapely.contains_xy(lav, UX, UY)).sum()))
fs = gpd.read_file(FSA_SHP); fs = fs[fs.FSA.str.startswith("H")].to_crs(32188).dissolve(by="FSA").reset_index()[["FSA", "geometry"]]; ftree = shapely.STRtree(fs.geometry.values)
def fsa_of(px, py):
    p = shapely.points(px, py); res = np.full(len(p), -1); a, b = ftree.query(p, predicate="within"); res[a] = b
    return np.where(res >= 0, fs.FSA.values[np.clip(res, 0, None)], "")
U_FSA = fsa_of(UX, UY)
sq = pd.read_csv(TAB + "saaq_2024_laval_by_fsa.csv", keep_default_na=False).rename(columns={"FSA": "fsa"})     # the SAAQ's 2024 rows of region 13 by postal area (counts only; the areas with no unit of Laval's roll are one row)
N_AREAS = int(sq.postal_areas.sum()); sq = sq[["fsa", "n"]]
P("SAAQ 2024, region 13: rows %d ; FSAs %d ; in H7 FSAs %d (%d FSAs) ; other or missing FSA %d" % (sq.n.sum(), N_AREAS, sq.n[sq.fsa.fillna("").str.startswith("H7")].sum(), sq.fsa.fillna("").str.startswith("H7").sum(), sq.n[~sq.fsa.fillna("").str.startswith("H7")].sum()))

# ------------------------------------------------ (c)
P("\n=== (c) BUG HUNT, POOL L ===")
L = POOL == "L"; LX, LY, LB, LD, LK = X[L], Y[L], B[L], D[L], KEY[L]
P("L rows", L.sum(), "; finite deaths", int(np.isfinite(LD).sum()), "; death<=birth", int((LD <= LB).sum()), "; births: min %.4f max %.4f ; before 1899.888: %d ; after 2026: %d" % (LB.min(), LB.max(), (LB < 1899.888).sum(), (LB > 2026).sum()))
df = pd.DataFrame(dict(k=LK, b=LB, de=LD)).sort_values(["k", "b"]).reset_index(drop=True); vc = df.k.value_counts()
df["prev"] = df.groupby("k").de.cummax().groupby(df.k).shift(1)
P("distinct positions:", len(vc), "; rows per position:", dict(vc.value_counts().sort_index()), "; rows born where an earlier row at that position is still living:", int((df.b < df.prev).sum()), "at", df.k[df.b < df.prev].nunique(), "positions")
gap = (df.b - df.prev)[df.prev.notna() & (df.b >= df.prev)]; P("   gap between a death and the next birth at one position (years):", gap.describe().round(2).to_dict() if len(gap) else "none")
ins = shapely.contains_xy(lav, LX, LY); dl = shapely.distance(shapely.points(LX[~ins], LY[~ins]), lav) if (~ins).any() else np.array([0.0])
P("L rows outside the dissolved Laval polygon: %d (living end of 2025: %d) ; max distance %.1f m ; > 25 m: %d" % ((~ins).sum(), (~ins & living(2025)[L]).sum(), dl.max(), (dl > 25).sum()))
P("M or R rows inside the Laval polygon:", int(shapely.contains_xy(lav, X[~L], Y[~L]).sum()))
land_i = gpd.read_parquet(C + "land_32188.parquet"); isl = unary_union(land_i.geometry.values); shapely.prepare(isl)
P("L rows inside the island of Montréal's land layer:", int(shapely.contains_xy(isl, LX, LY).sum()), "; M/R rows outside it:", int((~shapely.contains_xy(isl, X[~L], Y[~L])).sum()))
try:
    ll = gpd.read_parquet(C2 + "land_laval_32188.parquet"); llu = unary_union(ll.geometry.values); shapely.prepare(llu)
    P("(the placement's layer land_laval_32188.parquet, read as a data file: %d rows, %.2f km2) L rows outside it: %d" % (len(ll), llu.area / 1e6, (~shapely.contains_xy(llu, LX, LY)).sum()))
except Exception as e: P("land_laval layer not read:", e)
rt = cKDTree(np.c_[UX[RES], UY[RES]]); at = cKDTree(np.c_[UX, UY])
dr, ir = rt.query(np.c_[LX, LY], workers=-1); da_, _ = at.query(np.c_[LX, LY], workers=-1)
P("distance from each L row to the nearest roll POINT with dwellings: median %.1f, p90 %.1f, p99 %.1f, max %.1f ; > 25 m: %d ; > 75 m: %d ; > 150 m: %d" % (np.median(dr), np.percentile(dr, 90), np.percentile(dr, 99), dr.max(), (dr > 25).sum(), (dr > 75).sum(), (dr > 150).sum()))
for Yr in [2024, 2025]:
    m = living(Yr)[L]; P("   living end of %d: %d ; > 75 m from every roll point with dwellings: %d (%.1f %%) ; of those > 75 m from every roll point of any kind: %d" % (Yr, m.sum(), (m & (dr > 75)).sum(), 100 * (m & (dr > 75)).sum() / m.sum(), (m & (dr > 75) & (da_ > 75)).sum()))
FAR = dr > 75
# construction year: nearest residential point's year vs birth (roll is points; the dot is placed near the nearest OSM building, so loose)
yr_n = U.yr.values[RES][ir]; near = dr <= 25; known = near & np.isfinite(yr_n) & (yr_n > 1600) & (yr_n <= 2026)
P("L rows within 25 m of a roll point with dwellings: %d ; with a known year: %d ; of those the nearest point's year <= ceil(birth): %.4f" % (near.sum(), known.sum(), (yr_n[known] <= np.ceil(LB[known])).mean()))
lst = rt.query_ball_point(np.c_[LX[known][:20000], LY[known][:20000]], 60.0); yy = U.yr.values[RES]
okk = np.array([bool(np.nanmin(np.where((yy[l] > 1600) & (yy[l] <= 2026), yy[l], np.inf)) <= np.ceil(b)) if len(l) else False for l, b in zip(lst, LB[known][:20000])])
P("   first 20,000 of those: some roll point with dwellings within 60 m built by ceil(birth): %.4f" % okk.mean())

P("\n--- coincident living dots, by pool ---")
for Yr in [1958, 1988, 2025]:
    for p in "MRL":
        m = living(Yr) & (POOL == p)
        if m.sum() < 2: continue
        xs, ys = X[m], Y[m]; tr = cKDTree(np.c_[xs, ys]); v = pd.Series(KEY[m]).value_counts(); k = pd.Series(KEY[m]).map(v).values - 1
        c05 = tr.query_ball_point(np.c_[xs, ys], 0.5, return_length=True, workers=-1) - 1; c2 = tr.query_ball_point(np.c_[xs, ys], 2.0, return_length=True, workers=-1) - 1
        j = c2.argmax()
        P("  end of %d pool %s n=%d | exact same point: 1 other %d, 2+ others %d, largest group %d | within 0.5 m: 1 other %d, 2 %d, 3+ %d | within 2 m: 1 other %d, 2 %d, 3+ %d, pairs %d | LARGEST number within 2 m of one dot, itself included: %d at (%.1f, %.1f) ; dots with 10+ others: %d" %
          (Yr, p, m.sum(), (k == 1).sum(), (k >= 2).sum(), v.max(), (c05 == 1).sum(), (c05 == 2).sum(), (c05 >= 3).sum(), (c2 == 1).sum(), (c2 == 2).sum(), (c2 >= 3).sum(), c2.sum() // 2, c2.max() + 1, xs[j], ys[j], (c2 >= 10).sum()))
m = living(2025); tr = cKDTree(np.c_[X[m], Y[m]]); c2 = tr.query_ball_point(np.c_[X[m], Y[m]], 2.0, return_length=True, workers=-1)
P("  end of 2025, the three pools together: largest number within 2 m of one dot, itself included:", int(c2.max()))

# ------------------------------------------------ (d)
P("\n=== (d) LAVAL DOTS BY FSA, END OF 2024 ===")
m24 = living(2024)[L]; LF = fsa_of(LX, LY); n24 = int(m24.sum())
c = pd.Series(LF[m24]).value_counts(); P("living L dots end of 2024:", n24, "; in no H polygon:", int(c.get("", 0)), "; in non-H7 polygons:", {k_: int(v_) for k_, v_ in c.items() if k_ and not k_.startswith("H7")})
F = sq[sq.fsa.fillna("").str.startswith("H7")].rename(columns={"fsa": "FSA", "n": "saaq_n"}).merge(c.rename("dots").rename_axis("FSA").reset_index(), on="FSA", how="outer")
F = F[F.FSA.str.startswith("H7")].fillna({"saaq_n": 0, "dots": 0}); F["dots"] = F.dots.astype(int)
kS = n24 / F.saaq_n.sum(); kS2 = n24 / sq.n.sum()
P("SAAQ H7 sum %d ; region total %d ; scaling of H7 counts to Laval's dots: %.6f (to the region's whole count it would be %.6f)" % (F.saaq_n.sum(), sq.n.sum(), kS, kS2))
F["saaq_scaled"] = F.saaq_n * kS; F["ratio_dots_over_saaq"] = F.dots / F.saaq_n; F["ratio_dots_over_scaled"] = F.dots / F.saaq_scaled; F["difference_from_scaled"] = F.dots - F.saaq_scaled
dwf = pd.Series(U.dw.values, index=U_FSA).groupby(level=0).sum(); F["roll_dwellings"] = F.FSA.map(dwf).fillna(0)
F["km2_polygon"] = F.FSA.map(dict(zip(fs.FSA, fs.geometry.area / 1e6)))
F["saaq_n_per_dwelling"] = F.saaq_n / F.roll_dwellings.replace(0, np.nan); F["dots_per_dwelling"] = F.dots / F.roll_dwellings.replace(0, np.nan)
F["dots_far_from_residences_75m"] = F.FSA.map(pd.Series(LF[m24 & FAR]).value_counts()).fillna(0).astype(int)
F = F.sort_values("FSA"); F.round(4).to_csv(OUT + "laval_fsa_dots_vs_saaq_2024.csv", index=False); P(F.round(3).to_string(index=False))
r = F.ratio_dots_over_saaq; rs = F.ratio_dots_over_scaled; mv = 0.5 * F.difference_from_scaled.abs().sum()
P("FSAs %d ; ratio dots/SAAQ n: p10 %.4f median %.4f p90 %.4f min %.4f (%s) max %.4f (%s) ; ratio to scaled: p10 %.4f median %.4f p90 %.4f ; dots to move %.0f = %.3f %% ; Pearson %.5f" %
  (len(F), r.quantile(.1), r.median(), r.quantile(.9), r.min(), F.FSA[r.idxmin()], r.max(), F.FSA[r.idxmax()], rs.quantile(.1), rs.median(), rs.quantile(.9), mv, 100 * mv / n24, np.corrcoef(F.dots, F.saaq_n)[0, 1]))
off = F[((rs - 1).abs() > .05) & (F.difference_from_scaled.abs() > 100)]; P("FSAs off by more than 5 % AND more than 100 dots:", len(off)); P(off.round(3).to_string(index=False) if len(off) else "   none")
P("largest |difference|:", F.assign(a=F.difference_from_scaled.abs()).sort_values("a", ascending=False).head(5)[["FSA", "saaq_n", "saaq_scaled", "dots", "ratio_dots_over_scaled", "difference_from_scaled"]].round(3).to_string(index=False))
tdw = float(U.dw.sum())
for Yr in [2024, 2025]: P("Laval dots per roll dwelling, end of %d: %d / %.0f = %.4f (the placement's log: 1.63 with 190,380 dwellings)" % (Yr, living(Yr)[L].sum(), tdw, living(Yr)[L].sum() / tdw))
P("roll dwellings in no H7 polygon:", float(U.dw.values[~pd.Series(U_FSA).str.startswith("H7").values].sum()))

# ------------------------------------------------ (e)
P("\n=== (e) LAVAL: AGE EFFECT, REMOVALS, DENSEST CELLS ===")
m25 = living(2025)[L]
gi = pd.MultiIndex.from_arrays([np.floor(UX / 500).astype(int), np.floor(UY / 500).astype(int)]); yk = (U.yr.values > 1600) & (U.yr.values <= 2026)
gw = pd.Series(U.dw.values, index=gi).groupby(level=[0, 1]).sum(); gy = pd.Series(np.where(yk, U.yr.values, 0) * U.dw.values, index=gi).groupby(level=[0, 1]).sum(); gk = pd.Series(np.where(yk, U.dw.values, 0), index=gi).groupby(level=[0, 1]).sum()
gd = pd.Series(1, index=pd.MultiIndex.from_arrays([np.floor(LX[m25] / 500).astype(int), np.floor(LY[m25] / 500).astype(int)])).groupby(level=[0, 1]).sum()
gdr = pd.Series(1, index=pd.MultiIndex.from_arrays([np.floor(LX[m25 & ~FAR] / 500).astype(int), np.floor(LY[m25 & ~FAR] / 500).astype(int)])).groupby(level=[0, 1]).sum()
G = pd.DataFrame(dict(dots=gd, dots_near_res=gdr, dw=gw, meanyr=gy / gk)).fillna({"dots": 0, "dots_near_res": 0}); G = G[G.dw >= 200]; G["r"] = G.dots / G.dw; G["r2"] = G.dots_near_res / G.dw
P("500 m cells with >= 200 roll dwellings: n=%d ; dots per dwelling p10 %.2f median %.2f p90 %.2f ; correlation with dwelling-weighted mean construction year: all dots %.3f ; dots within 75 m of a residence only %.3f" % (len(G), G.r.quantile(.1), G.r.median(), G.r.quantile(.9), G[["r", "meanyr"]].corr().iloc[0, 1], G[["r2", "meanyr"]].corr().iloc[0, 1]))
for lo_, hi_ in [(0, 1950), (1950, 1965), (1965, 1975), (1975, 1985), (1985, 1995), (1995, 2005), (2005, 2030)]:
    s = G[(G.meanyr >= lo_) & (G.meanyr < hi_)]
    if len(s): P("   mean construction year %d-%d: cells %d ; dots %d / dwellings %d = %.3f ; dots within 75 m of a residence only: %.3f" % (lo_, hi_, len(s), s.dots.sum(), s.dw.sum(), s.dots.sum() / s.dw.sum(), s.dots_near_res.sum() / s.dw.sum()))
# SAAQ per dwelling by FSA vs the FSA's mean construction year (is the real pattern itself related to age?)
fy = pd.DataFrame(dict(f=U_FSA, dw=U.dw.values, y=np.where(yk, U.yr.values, np.nan))); fy = fy[fy.dw > 0]; my = fy.assign(w=fy.dw * fy.y, k=np.where(fy.y.notna(), fy.dw, 0)).groupby("f").agg(w=("w", "sum"), k=("k", "sum")); my = (my.w / my.k)
F2 = F.assign(meanyr=F.FSA.map(my)); P("by FSA: correlation of SAAQ n per dwelling with mean construction year %.3f ; of dots per dwelling with it %.3f" % (F2[["saaq_n_per_dwelling", "meanyr"]].corr().iloc[0, 1], F2[["dots_per_dwelling", "meanyr"]].corr().iloc[0, 1]))
rowsE = []; liv = {y: int(living(y)[L].sum()) for y in range(1898, 2026)}
for y in range(1899, 2026): rowsE.append(dict(year=y, living_start=liv[y - 1], living_end=liv[y], births=int(((LB > y) & (LB <= y + 1)).sum()), deaths=int(((LD > y) & (LD <= y + 1)).sum()), rises=liv[y] > liv[y - 1]))
E = pd.DataFrame(rowsE); E["decade"] = E.year // 10 * 10; E.to_csv(OUT + "laval_births_deaths_by_year.csv", index=False); o = []
for dec, g in E.groupby("decade"):
    r_ = g[g.rises]; o.append(dict(decade=dec, rising_years=len(r_), deaths_in_rising_years=int(r_.deaths.sum()), share_of_mean_living_pct=round(100 * r_.deaths.sum() / max(g.living_end.mean(), 1), 2), mean_yearly_pct=round(100 * r_.deaths.sum() / max(r_.living_end.sum(), 1), 2),
                                   falling_years=int((~g.rises).sum()), deaths_in_falling_years=int(g[~g.rises].deaths.sum()), net_fall=int((g[~g.rises].living_start - g[~g.rises].living_end).sum())))
P("deaths in year Y = rows with Y < death <= Y+1 ; share = deaths in the decade's rising years / mean living L dots at the decade's year ends"); P(pd.DataFrame(o).to_string(index=False))
P("worst years:", E[E.rises].assign(s=lambda t_: 100 * t_.deaths / t_.living_end).sort_values("s", ascending=False).head(6)[["year", "living_start", "living_end", "births", "deaths", "s"]].round(2).to_string(index=False))
cx = np.floor(LX / 100).astype(int); cy = np.floor(LY / 100).astype(int)
cc = pd.Series(1, index=pd.MultiIndex.from_arrays([cx[m25], cy[m25]])).groupby(level=[0, 1]).sum(); dwc = pd.Series(U.dw.values, index=pd.MultiIndex.from_arrays([np.floor(UX / 100).astype(int), np.floor(UY / 100).astype(int)])).groupby(level=[0, 1]).sum()
P("100 m cells, Laval, end of 2025: occupied %d ; max %d ; p99 %.0f ; p99.9 %.0f ; > 200 dots: %d ; > 500: %d" % (len(cc), cc.max(), cc.quantile(.99), cc.quantile(.999), (cc > 200).sum(), (cc > 500).sum()))
rr = []
for (i, j_), n in cc.sort_values(ascending=False).head(10).items():
    q = m25 & (cx == i) & (cy == j_); ff = pd.Series(LF[q]).value_counts()
    uq = (np.floor(UX / 100).astype(int) == i) & (np.floor(UY / 100).astype(int) == j_)
    rr.append(dict(cell_x0=i * 100, cell_y0=j_ * 100, dots=int(n), roll_dwellings_in_cell=float(dwc.get((i, j_), 0)), roll_points_in_cell=int(uq.sum()), largest_unit_dwellings=float(U.dw.values[uq].max()) if uq.any() else 0, fsa="; ".join("%s %d" % t_ for t_ in ff.items()),
                   dots_over_75m_from_residences=int((q & FAR).sum()), distinct_points=int(len(np.unique(LK[q])))))
TT = pd.DataFrame(rr); TT.to_csv(OUT + "laval_densest_100m_cells_2025.csv", index=False); P(TT.to_string(index=False))
P("\nEND", now()); LOG.close()
