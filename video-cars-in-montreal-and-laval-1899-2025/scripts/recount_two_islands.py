"""A recount of the dots file the video is drawn from, by a program that shares no code with the placement: it
reads ONLY the dots file, the tables of values, the two land layers, the postal polygons and the table of the
SAAQ's 2024 counts by postal area. (The fuller independent recount is in ../density_check/.)
Run: python scripts/recount_two_islands.py      Writes tables/recount_laval_fsa_by_point.csv."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths

d = pd.read_parquet(paths.need(paths.DOTS, "the dots file, written by place_dots_two_islands.py"))
print("file:", paths.DOTS.name)
T = pd.read_csv(paths.VALUES).set_index("year")
I = pd.read_csv(paths.ISLAND_VALUES).set_index("year")
b, e, p = d.birth.to_numpy(), d.death.to_numpy(), d.pool.astype(str).to_numpy()
bad = []
for y in range(1899, 2026):
    al = (b <= y + 1) & (e > y + 1)
    isl, lav = int((al & (p != "L")).sum()), int((al & (p == "L")).sum())
    want_i = int(I.value[y]) - (int(T.laval[y]) if 1943 <= y <= 1946 else 0)
    if isl != want_i or lav != int(T.laval[y]) or isl + lav != int(T.total[y]):
        bad.append(y)
print(f"rows {len(d):,}; pools {d.pool.value_counts().to_dict()}; year ends at which the living dots differ from the tables: {bad or 'none'} "
      f"(island = the island video's value, less Laval's part in 1943-1946; Laval = its value; sum = the total shown)")
# the largest gap between living dots and the number shown on the video's 1,905 year frames (15 a year)
Tt = {y: int(v) for y, v in T.total.items()}; Tt[1898] = 0
gap = 0
for y in range(1900, 2026):
    for i in range(15):
        f = (i + 1) / 15; t = y + f
        n = int(round(Tt[y - 1] + f * (Tt[y] - Tt[y - 1])))
        g = abs(int(((b <= t) & (e > t)).sum()) - n)
        if g > gap:
            gap, at = g, t
print(f"largest gap between living dots and the number shown over the year frames of 1900-2025: {gap} (at data time {at:.3f})")
xy = d[["x", "y"]].to_numpy(np.float64)
il = shapely.union_all(gpd.read_parquet(paths.need(paths.LAND)).geometry.values)
ll = gpd.read_parquet(paths.need(paths.LAND_LAVAL)).geometry.iloc[0]
L = p == "L"
print(f"island rows off the island's land layer: {int((~shapely.contains_xy(il, xy[~L, 0], xy[~L, 1])).sum())}; Laval rows off "
      f"Laval's land layer: {int((~shapely.contains_xy(ll, xy[L, 0], xy[L, 1])).sum())}; Laval rows on the island's layer: "
      f"{int(shapely.contains_xy(il, xy[L, 0], xy[L, 1]).sum())}; island rows on Laval's layer: {int(shapely.contains_xy(ll, xy[~L, 0], xy[~L, 1]).sum())}")
# Laval's dots at the end of 2024 by the dot's OWN point in the postal polygons, against the SAAQ's rows
al = (b <= 2025.0) & (e > 2025.0) & L
fp = gpd.read_file(paths.need(paths.FSA_POLYGONS), columns=["FSA"]).to_crs(32188)
fp = fp[fp.intersects(shapely.box(*ll.bounds).buffer(3000))].dissolve("FSA").reset_index()
h = gpd.sjoin(gpd.GeoDataFrame(geometry=gpd.points_from_xy(xy[al, 0], xy[al, 1]), crs=32188), fp, predicate="within", how="left")
h = h[~h.index.duplicated()]
got = h.FSA.value_counts()
sa = pd.read_csv(paths.SAAQ_FSA, keep_default_na=False).set_index("FSA").n.astype(int)     # the SAAQ's 2024 rows of region 13
h7 = sa[sa.index.str.startswith("H7")]
tab = pd.DataFrame(dict(saaq=h7, scaled=(h7 * 308_593 / h7.sum()).round(1), dots_by_point=got.reindex(h7.index).fillna(0).astype(int)))
tab["difference"] = (tab.dots_by_point - tab.scaled).round(1)
tab["pct"] = (100 * tab.difference / tab.scaled).round(2)
tab.rename_axis("fsa").to_csv(paths.TABLES / "recount_laval_fsa_by_point.csv")
print(f"end of 2024, Laval: {int(al.sum()):,} dots; SAAQ rows of region 13: {int(sa.sum()):,}, of which H7 {int(h7.sum()):,} in {len(h7)} areas; "
      f"dots in no polygon {int(h.FSA.isna().sum())}, in a polygon that is not H7: {int(got[~got.index.str.startswith('H7')].sum())}")
print(f"  by the dot's own point against the H7 counts scaled to 308,593: largest difference {tab.difference.abs().max():.1f} dots "
      f"({tab.difference.abs().idxmax()}, {tab.pct[tab.difference.abs().idxmax()]:+.2f} %); largest in per cent {tab.pct.abs().max():.2f} % "
      f"({tab.pct.abs().idxmax()}); median {tab.difference.abs().median():.1f}; dots that would have to change area "
      f"{tab.difference.clip(lower=0).sum():,.0f} ({100*tab.difference.clip(lower=0).sum()/308_593:.2f} %)")
# piles at the end of 2025, Laval
a5 = (b <= 2026.0) & (e > 2026.0) & L
pts = xy[a5]
tr = cKDTree(pts)
c2 = tr.query_ball_point(pts, 2.0, return_length=True)
c25 = tr.query_ball_point(pts, 25.0, return_length=True)
print(f"  living dots of pool L at one stored position: {int(pd.DataFrame(pts).duplicated().sum())}; all rows of pool L at one stored position: {int(d[L].duplicated(['x', 'y']).sum())}")
print(f"end of 2025, Laval's {int(a5.sum()):,} dots: within 2 m of a dot (itself included): largest {int(c2.max())}, 10 or more "
      f"around {int((c2 >= 10).sum()):,} dots; within 25 m: median {int(np.median(c25))}, 50 or more around {int((c25 >= 50).sum()):,} dots "
      f"({100*float((c25 >= 50).mean()):.1f} %), 200 or more around {int((c25 >= 200).sum()):,} ({100*float((c25 >= 200).mean()):.1f} %), largest {int(c25.max())}")
