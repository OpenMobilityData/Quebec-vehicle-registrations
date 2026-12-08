# supplement to density_check_v12.py: where are the coincident dots of the new file? (my own code; no script of the placement opened)
import numpy as np, pandas as pd, geopandas as gpd, shapely, warnings
from scipy.spatial import cKDTree
warnings.filterwarnings("ignore"); pd.set_option("display.width",250)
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
L=open(OUT+"piles_final_log.txt","w")
def P(*a):
    s=" ".join(str(x) for x in a); print(s); L.write(s+"\n")
d=pd.read_parquet(C+"dots_v12_final.parquet"); X=d.x.values.astype(float); Y=d.y.values.astype(float); B=d.birth.values; D=d.death.values
rall=gpd.read_parquet(C+"roll_all_v2_32188.parquet"); RES=(rall.NOMBRE_LOGEMENT.fillna(0)>0).values; G=rall.geometry.values; AREA=shapely.area(G)
fs=gpd.read_file(FSA_SHP); fs=fs[fs.FSA.str.startswith("H")].to_crs(32188).dissolve(by="FSA").reset_index(); ft=shapely.STRtree(fs.geometry.values)
at=shapely.STRtree(G); rt=shapely.STRtree(G[RES])
for Yr in [2024,2025]:
    m=(B<=Yr+1)&(D>Yr+1); idx=np.where(m)[0]; pts=shapely.points(X[idx],Y[idx])
    for dist in [25.0,30.0]:
        a,b=rt.query(pts,predicate="dwithin",distance=dist); P("end of %d: living dots farther than %.0f m from every unit with dwellings: %d"%(Yr,dist,len(idx)-len(np.unique(a))))
    if Yr==2025:
        t=cKDTree(np.c_[X[idx],Y[idx]]); c2=t.query_ball_point(np.c_[X[idx],Y[idx]],2.0,return_length=True,workers=-1)-1; c05=t.query_ball_point(np.c_[X[idx],Y[idx]],0.5,return_length=True,workers=-1)-1
        key=X[idx]*1e8+Y[idx]; vc=pd.Series(key).value_counts(); k=pd.Series(key).map(vc).values-1
        # smallest non-residential unit containing each dot; else smallest unit containing it
        a,b=at.query(pts,predicate="within"); df=pd.DataFrame(dict(i=a,u=b,area=AREA[b],res=RES[b])).sort_values(["i","res","area"]).drop_duplicates("i")
        unit=np.full(len(idx),-1); unit[df.i.values]=df.u.values; ures=np.zeros(len(idx),bool); ures[df.i.values]=df.res.values
        fa,fb=ft.query(pts,predicate="within"); fsa=np.array([""]*len(idx),dtype=object); fsa[fa]=fs.FSA.values[fb]
        for lab,sel in [("exact same point as >=1 other",k>=1),("exact same point as >=3 others",k>=3),(">=3 others within 0.5 m",c05>=3),(">=10 others within 2 m",c2>=10),(">=50 others within 2 m",c2>=50),("all living dots",np.ones(len(idx),bool))]:
            u=unit[sel]
            P("%s: n=%d ; inside a unit without dwellings %d ; inside only units with dwellings %d ; inside no unit %d ; area of the containing unit (m2): median %.0f, p90 %.0f ; by FSA: %s"%
              (lab,sel.sum(),((u>=0)&~ures[sel]).sum(),((u>=0)&ures[sel]).sum(),(u<0).sum(),np.median(AREA[u[u>=0]]) if (u>=0).any() else -1,np.percentile(AREA[u[u>=0]],90) if (u>=0).any() else -1,dict(pd.Series(fsa[sel]).value_counts().head(8))))
        # per non-residential unit: dots, area, density
        nr=(unit>=0)&~ures; g=pd.DataFrame(dict(u=unit[nr],c2=c2[nr],fsa=fsa[nr])).groupby("u").agg(dots=("c2","size"),max_within_2m=("c2","max"),fsa=("fsa",lambda s:s.value_counts().index[0])).reset_index()
        g["area_m2"]=AREA[g.u.values]; g["m2_per_dot"]=g.area_m2/g.dots; g["use"]=rall.LIBELLE_UTILISATION.values[g.u.values]; g["cx"]=shapely.centroid(G[g.u.values]).__class__ and shapely.get_x(shapely.centroid(G[g.u.values])).round(0); g["cy"]=shapely.get_y(shapely.centroid(G[g.u.values])).round(0)
        P("\nunits without dwellings holding living dots (end of 2025; dot assigned to the smallest such unit containing it): %d units, %d dots"%(len(g),g.dots.sum()))
        P("   m2 of lot per dot: p1 %.1f, p10 %.1f, median %.1f ; units with < 12.6 m2 per dot (a 2 m disc): %d holding %d dots ; with < 39.4 m2 per dot (the drawn disc of r=3.54 m at the close view): %d holding %d dots"%
          (g.m2_per_dot.quantile(.01),g.m2_per_dot.quantile(.1),g.m2_per_dot.median(),(g.m2_per_dot<12.6).sum(),g.dots[g.m2_per_dot<12.6].sum(),(g.m2_per_dot<39.4).sum(),g.dots[g.m2_per_dot<39.4].sum()))
        P("   twenty units with the least area per dot (>= 20 dots):"); P(g[g.dots>=20].sort_values("m2_per_dot").head(20).drop(columns="u").round(1).to_string(index=False))
        P("   twenty units with the most dots:"); P(g.sort_values("dots",ascending=False).head(20).drop(columns="u").round(1).to_string(index=False))
        g.drop(columns="u").sort_values("dots",ascending=False).round(1).to_csv(OUT+"nonresidential_units_with_dots_2025_final.csv",index=False)
# overlapping lives at one position: where?
df=pd.DataFrame(dict(k=X*1e8+Y,x=X,y=Y,b=B,de=D)).sort_values(["k","b"]).reset_index(drop=True)
df["prev"]=df.groupby("k").de.cummax().groupby(df.k).shift(1); ov=df[df.b<df.prev]
pts=shapely.points(ov.x.values,ov.y.values); a,b=at.query(pts,predicate="within"); q=pd.DataFrame(dict(i=a,u=b,area=AREA[b],res=RES[b])).sort_values(["i","res","area"]).drop_duplicates("i")
P("\nrows born at a position where an earlier row is still living: %d at %d positions ; inside a unit without dwellings %d (median area %.0f m2) ; inside only units with dwellings %d (median area %.0f m2) ; inside none %d"%
  (len(ov),ov.k.nunique(),(~q.res).sum(),q.area[~q.res].median(),q.res.sum(),q.area[q.res].median(),len(ov)-len(q)))
P("   by decade of birth:",dict((ov.b//10*10).astype(int).value_counts().sort_index()))
P("   expected by chance alone if positions were independent: the old file, same size, has 103 exact pairs living at the end of 2025")
L.close()
