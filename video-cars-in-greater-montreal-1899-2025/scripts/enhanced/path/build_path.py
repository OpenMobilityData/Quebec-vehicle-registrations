#!/usr/bin/env python
"""Builder P, December 10, 2026: the PATH of the enhanced region video's pan (region/PROTOCOL_region_video_enhanced.md,
section 7; the owner's ruling of section 12). Builds and measures the path from the OpenStreetMap extract on disk,
computes the camera plan under the ruled pace, lists the names along the path, and draws stills. NO video is rendered.

Ruled path: (1) Autoroute 15 southbound from 45.75333 N, 74.01504 W (Mirabel's limit with Saint-Jérôme) to its junction
with Autoroute 40; (2) west on the A-40 to the Décarie interchange (the map shows the two meeting the 40 at different
points: see the report); (3) the Autoroute Décarie southbound to rue Sherbrooke; (4) rue Sherbrooke eastbound to avenue
du Parc; (5) avenue du Parc northbound to the A-40 -- ON THE MAP avenue du Parc ends at rue Jean-Talon Ouest, about
1.9 km short of the A-40: leg 5 ends there (stated at the top of P_report.md; nothing is invented beyond it).
Ruled view and pace: leg 1 6.8 km wide at 2.5 km/s; legs 2-5 3.399 km wide at 1.25 km/s; a 3-second narrowing (6.8 to
3.399 km, 2.5 to 1.25 km/s) ending at the A-15/A-40 junction; at each corner the speed eases to half over one second
(0.5 s each side); 30 frames a second; zoom in 180, hold 60, PAN (computed), hold 30, zoom out 180.
Builder's choices (not ruled; stated in the report): the pan starts from rest and ends at rest, easing over 1 s at each
end; the narrowing interpolates width and speed on the logarithm with the smoothstep ease; the zoom keeps the target
point moving in a straight line on the screen (the posted rule moves the centre in a straight line on the ground; see
the report for why); corner rounding by a quintic curve within 150 m of the corner point, its curvature zero at both ends.

Run:  python region/enhanced/path/build_path.py [--no-stills]
The OpenStreetMap roads are read once from the .pbf with pyogrio under /opt/local/bin/python3.13 (this file, run with
--extract, is called for that if the cache is missing) and cached on the Pegasus as a GeoPackage.
"""
import sys
sys.dont_write_bytecode = True           # nothing is written into the existing video folders on import
import math
import re
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REC = HERE.parents[2]                                      # vehicle-registrations-history
CACHE0 = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
CACHE_R = CACHE0 / "region"                                 # read only
CACHE = CACHE0 / "region_enhanced"                          # this builder's caches
ROADS = CACHE / "osm_path_roads_32188.gpkg"
PBF = Path("VLR_OSM")   # placeholder VLR_OSM: Geofabrik's OpenStreetMap extract for Québec of November 11, 2026 (quebec-latest.osm.pbf; © OpenStreetMap contributors, ODbL)
GEOBASE = Path("VLR_GEOBASE")   # placeholder VLR_GEOBASE: the Ville de Montréal's géobase (open data), file of October 14, 2026 (GeoJSON)
LIMADMIN = Path("VLR_LIMADMIN")   # placeholder VLR_LIMADMIN: Ville de Montréal, « Limites administratives de l'agglomération de Montréal » (limadmin.json)
STILLS = Path("VLR_OUT/region_enhanced/path")   # placeholder VLR_OUT: the folder of outputs (stills)
BBOX = (-74.10, 45.44, -73.54, 45.80)
CLASSES = ("motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link",
           "tertiary")


def extract():
    """Run under /opt/local/bin/python3.13: the main roads of the box, EPSG:32188, to a GeoPackage."""
    import pyogrio
    t = time.time()
    g = pyogrio.read_dataframe(str(PBF), layer="lines", bbox=BBOX,
                               where="highway IN (" + ",".join(f"'{c}'" for c in CLASSES) + ")",
                               columns=["osm_id", "name", "highway", "other_tags"])
    g.to_crs(32188).to_file(str(ROADS), driver="GPKG")
    print(f"extract: {len(g):,} ways of the classes {CLASSES} in the box {BBOX} in {time.time()-t:.0f} s -> {ROADS}")


if "--extract" in sys.argv:
    extract()
    sys.exit(0)

import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
import shapely
import shapely.ops
from scipy.ndimage import gaussian_filter1d

# ---------------------------------------------------------------- ruled values
START_LL = (45.75333, -74.01504)
FPS = 30
W1, W2 = 6800.0, 3399.0              # view widths (m): leg 1; legs 2-5
V1, V2 = 2.5, 1.25                   # ground speeds (km/s)
T_NARROW, T_CORNER_HALF = 3.0, 0.5   # s
CORNER_FACTOR = 0.5
ZOOM_IN, HOLD_IN, HOLD_OUT, ZOOM_OUT = 180, 60, 30, 180
# ---------------------------------------------------------------- builder's choices (stated in the report)
T_IN, T_OUT = 1.0, 1.0               # s: the pan starts and ends at rest
SIGMA = {1: 600.0, 2: 150.0, 3: 150.0, 4: 150.0, 5: 150.0}       # Gaussian smoothing of each leg's centre line (m)
BIN = {1: 100.0, 2: 25.0, 3: 25.0, 4: 25.0, 5: 25.0}               # bins along each leg's straight axis (m)
BAND = {1: 3000.0, 2: 500.0, 3: 800.0, 4: 1500.0, 5: 800.0}        # samples kept within this lateral distance (m)
TAU = 150.0                          # corner rounding: the rounded path passes within this distance of the corner point
DEV_MAX = {1: 250.0, 2: 60.0, 3: 60.0, 4: 60.0, 5: 60.0}          # asserted: smoothed line within this of the centre line
RESAMPLE = 10.0                      # m between points of the smoothed lines
ROAD = {1: "Autoroute 15", 2: "Autoroute 40", 3: "Autoroute Décarie", 4: "rue Sherbrooke", 5: "avenue du Parc"}
# map box of the posted region video (render_region_stills_r2.py): 1920 x 754 px
MAP_W, MAP_H = 1920, 886 - 132
ROT_DEG = 34.0
DASH = {'Côte-des-Neiges-Notre-Dame-de-Grâce': 'Côte-des-Neiges–Notre-Dame-de-Grâce',
        'Rosemont-La Petite-Patrie': 'Rosemont–La Petite-Patrie',
        'Villeray-Saint-Michel-Parc-Extension': 'Villeray–Saint-Michel–Parc-Extension',
        'Mercier-Hochelaga-Maisonneuve': 'Mercier–Hochelaga-Maisonneuve',
        'Rivière-des-Prairies-Pointe-aux-Trembles': 'Rivière-des-Prairies–Pointe-aux-Trembles',
        "L'Île-Bizard-Sainte-Geneviève": 'L’Île-Bizard–Sainte-Geneviève'}   # as Montreal-collisions/scripts/areas.py
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    assert cond, msg
    say("ASSERT OK: " + msg)


def ease(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def to_xy(lat, lon):
    return np.array(gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(32188).get_coordinates().iloc[0])


def to_ll(xy):
    xy = np.atleast_2d(xy)
    p = gpd.GeoSeries(gpd.points_from_xy(xy[:, 0], xy[:, 1]), crs=32188).to_crs(4326)
    return np.column_stack([p.y.to_numpy(), p.x.to_numpy()])


def bearing(a, b):
    """True bearing (degrees from north, clockwise) from a to b, both EPSG:32188 (grid convergence < 1 degree here)."""
    la = to_ll(np.vstack([a, b]))
    lat1, lon1, lat2, lon2 = map(np.radians, (la[0, 0], la[0, 1], la[1, 0], la[1, 1]))
    y = np.sin(lon2 - lon1) * np.cos(lat2)
    x = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(lon2 - lon1)
    return float(np.degrees(np.arctan2(y, x)) % 360)


def rot(xy, c):
    th = np.radians(ROT_DEG)
    d = np.atleast_2d(xy) - c
    return np.column_stack([d[:, 0] * np.cos(th) + d[:, 1] * np.sin(th), -d[:, 0] * np.sin(th) + d[:, 1] * np.cos(th)])


def unrot(xy, c):
    th = np.radians(ROT_DEG)
    xy = np.atleast_2d(xy)
    return np.column_stack([xy[:, 0] * np.cos(th) - xy[:, 1] * np.sin(th), xy[:, 0] * np.sin(th) + xy[:, 1] * np.cos(th)]) + c


def tag(s, k):
    if not isinstance(s, str):
        return ""
    m = re.search(r'"%s"=>"([^"]*)"' % k, s)
    return m.group(1) if m else ""


def sample_lines(geoms, ds):
    out = []
    for g in geoms:
        for p in shapely.get_parts(g):
            if p.geom_type != "LineString" or p.length == 0:
                continue
            d = np.append(np.arange(0, p.length, ds), p.length)
            out.append(shapely.get_coordinates(shapely.line_interpolate_point(p, d)))
    return np.vstack(out)


def centreline(geoms, ps, pe, step, band, ds=5.0):
    """One centre line from ps to pe: the road's ways (every carriageway) sampled every ds m; each sample gets its
    distance t along the straight axis ps->pe and its lateral offset; samples with 0 <= t <= L and |offset| <= band are
    averaged in bins of about `step` m of t (two carriageways -> their middle; the road must not turn back along the axis,
    checked by the spread in a bin); empty bins interpolated; the line runs ps, bin centres, pe."""
    sam = sample_lines(geoms, ds)
    L = float(np.hypot(*(pe - ps)))
    ax = (pe - ps) / L
    nr = np.array([-ax[1], ax[0]])
    t = (sam - ps) @ ax
    lat = (sam - ps) @ nr
    keep = (t >= 0) & (t <= L) & (np.abs(lat) <= band)
    nb = int(np.ceil(L / step))
    step = L / nb                                   # equal bins that divide the axis exactly (no bin centre beyond an end)
    k = np.minimum((t[keep] / step).astype(int), nb - 1)
    cnt = np.bincount(k, minlength=nb)
    s1 = np.bincount(k, weights=lat[keep], minlength=nb)
    s2 = np.bincount(k, weights=lat[keep] ** 2, minlength=nb)
    mlat = s1 / np.maximum(cnt, 1)
    sd = np.sqrt(np.maximum(s2 / np.maximum(cnt, 1) - mlat ** 2, 0.0))
    mn = np.full(nb, np.inf); mx = np.full(nb, -np.inf)
    np.minimum.at(mn, k, lat[keep]); np.maximum.at(mx, k, lat[keep])
    rng = np.where(cnt > 0, mx - mn, 0.0)
    tc = (np.arange(nb) + 0.5) * step
    good = cnt > 0
    mlat_i = np.interp(tc, tc[good], mlat[good])
    raw = ps + np.outer(tc, ax) + np.outer(mlat_i, nr)
    raw = np.vstack([ps, raw, pe])
    i_sd = int(np.argmax(sd))
    stats = dict(samples=int(keep.sum()), bins=nb, empty_bins=int((~good).sum()), max_sd_m=float(sd.max()),
                 at_km=float(tc[i_sd] / 1000), median_range_m=float(np.median(rng[good])), max_range_m=float(rng.max()),
                 lat_max_m=float(np.abs(mlat_i).max()))
    return shapely.LineString(raw), stats


def resample(line, step):
    n = max(2, int(np.ceil(line.length / step)) + 1)
    return shapely.get_coordinates(shapely.line_interpolate_point(line, np.linspace(0, line.length, n)))


def smooth_pinned(line, sigma, step=RESAMPLE):
    """Gaussian moving average (standard deviation sigma, in metres along the line) with both ends held: the line is
    extended past each end by its point reflection through that end, so the smoothed line passes exactly through
    both ends and a straight end stays straight."""
    pts = resample(line, step)
    n = len(pts)
    h = line.length / (n - 1)
    r = int(4.0 * sigma / h + 0.5) + 1
    r = min(r, n - 1)
    pre = 2 * pts[0] - pts[1:r + 1][::-1]
    post = 2 * pts[-1] - pts[-r - 1:-1][::-1]
    ext = np.vstack([pre, pts, post])
    sm = gaussian_filter1d(ext, sigma / h, axis=0, mode="nearest", truncate=4.0)[r:r + n]
    assert np.allclose(sm[0], pts[0], atol=0.5) and np.allclose(sm[-1], pts[-1], atol=0.5)
    sm[0], sm[-1] = pts[0], pts[-1]
    return shapely.LineString(sm)


def unit(v):
    return v / np.hypot(*v)


def tangent(line, d):
    a = np.asarray(line.interpolate(max(d - 15.0, 0.0)).coords[0])
    b = np.asarray(line.interpolate(min(d + 15.0, line.length)).coords[0])
    return unit(b - a)


def substring(line, d0, d1):
    return shapely.ops.substring(line, d0, d1)


def bezier(P, n=801):
    u = np.linspace(0, 1, n)[:, None]
    m = len(P) - 1
    return sum(math.comb(m, i) * (1 - u) ** (m - i) * u ** i * P[i] for i in range(m + 1))


def fillet(A, B, V, tau):
    """Round the corner V where line A ends and line B begins: cut each back by the same distance d and join the cut
    points with a quintic Bézier curve whose first three and last three control points lie on the two lines' tangents
    (at d/3 spacing): the curve leaves each line along it with zero curvature, so the turning starts and ends gently
    (no step in the rate of turn, as a circular arc would give). d is the largest value (bisection) for which the
    curve passes within tau of V."""
    LA, LB = A.length, B.length

    def build(d):
        q1, q2 = np.asarray(A.interpolate(LA - d).coords[0]), np.asarray(B.interpolate(d).coords[0])
        t1, t2 = tangent(A, LA - d), tangent(B, d)
        bz = bezier(np.array([q1, q1 + d / 3 * t1, q1 + 2 * d / 3 * t1, q2 - 2 * d / 3 * t2, q2 - d / 3 * t2, q2]))
        cut = float(np.min(np.hypot(*(bz - V).T)))
        return bz, cut, None
    lo, hi = 5.0, min(0.4 * LA, 0.4 * LB, 2000.0)
    if build(hi)[1] <= tau:
        lo = hi
    else:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if build(mid)[1] <= tau:
                lo = mid
            else:
                hi = mid
    bz, cut, R = build(lo)
    seg = np.diff(bz, axis=0)
    # smallest radius of curvature along the curve (from three successive points)
    a, b, c = bz[:-2], bz[1:-1], bz[2:]
    ab, bc, ca = np.hypot(*(b - a).T), np.hypot(*(c - b).T), np.hypot(*(a - c).T)
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    rad = np.where(cross > 1e-9, ab * bc * ca / (2 * np.maximum(cross, 1e-12)), np.inf)
    return dict(d=lo, curve=bz, cut=cut, R_min=float(rad.min()), R_end=float(min(rad[0], rad[-1])), length=float(np.hypot(*seg.T).sum()))


# ---------------------------------------------------------------- the roads
def load_roads():
    if not ROADS.exists():
        say(f"no cache {ROADS}: reading the .pbf with /opt/local/bin/python3.13 (about two minutes)")
        subprocess.run(["/opt/local/bin/python3.13", str(Path(__file__).resolve()), "--extract"], check=True)
    g = pyogrio.read_dataframe(str(ROADS))
    g["ref"] = g.other_tags.map(lambda s: tag(s, "ref"))
    g["oneway"] = g.other_tags.map(lambda s: tag(s, "oneway"))
    g["name"] = g.name.fillna("")
    say(f"OpenStreetMap (Geofabrik Québec extract of November 11, 2026; ODbL): {len(g):,} ways of the classes "
        f"{', '.join(CLASSES)} in the box {BBOX}, read with pyogrio under /opt/local/bin/python3.13, cached as {ROADS.name}")
    return g


def shared_points(a, b):
    """Points where ways of a and ways of b meet (shared vertices, or crossings in plan)."""
    ua, ub = shapely.union_all(a.geometry.values), shapely.union_all(b.geometry.values)
    x = shapely.intersection(ua, ub)
    pts = shapely.get_coordinates(x)
    return pts


def build_legs(g):
    mw = g[g.highway == "motorway"]
    lau = mw[(mw.name == "Autoroute des Laurentides") & mw.ref.map(lambda r: "15" in re.split(r"[;,]\s*", r))]
    conc = mw[(mw.name == "Autoroute Métropolitaine") & (mw.ref == "15;40")]
    a40 = mw[(mw.name == "Autoroute Métropolitaine")]
    dec = mw[(mw.name == "Autoroute Décarie")]
    sher = g[g.name == "Rue Sherbrooke Ouest"]
    parc = g[(g.name == "Avenue du Parc") & (g.highway == "secondary")]
    parc_all = g[g.name == "Avenue du Parc"]
    jt = g[g.name == "Rue Jean-Talon Ouest"]
    say(f"ways used: A-15 « Autoroute des Laurentides » ref 15, motorway {len(lau)}; A-40 « Autoroute Métropolitaine » "
        f"ref « 15;40 » (the A-15 and A-40 together), motorway {len(conc)}; « Autoroute Décarie », motorway {len(dec)}; "
        f"« Rue Sherbrooke Ouest » {len(sher)} ({', '.join(f'{k} {v}' for k, v in sher.highway.value_counts().items())}); "
        f"« Avenue du Parc », secondary {len(parc)} (the name also on {len(parc_all) - len(parc)} tertiary ways of another "
        f"street of that name in Ahuntsic-Cartierville, not connected, left out)")
    ps = to_xy(*START_LL)
    # J1: where the A-15's ways meet the ways of the A-15/A-40 concurrency
    p1 = shared_points(lau, conc)
    # J2: where the concurrency's ways meet the Décarie's ways
    p2 = shared_points(conc, dec)
    # J3: where rue Sherbrooke Ouest crosses the Autoroute Décarie (in plan: the street passes over the trench)
    p3 = shared_points(sher, dec)
    # J4: where avenue du Parc meets rue Sherbrooke Ouest
    p4 = shared_points(sher, parc)
    # J5: avenue du Parc's northern end, at rue Jean-Talon Ouest
    p5 = shared_points(parc, jt)
    J = {}
    for k, p, what in ((1, p1, "A-15 meets the A-15/A-40 concurrency (Laurentides interchange)"),
                       (2, p2, "the concurrency meets the Autoroute Décarie (Décarie interchange)"),
                       (3, p3, "rue Sherbrooke Ouest crosses the Autoroute Décarie"),
                       (4, p4, "avenue du Parc meets rue Sherbrooke Ouest"),
                       (5, p5, "avenue du Parc meets rue Jean-Talon Ouest (its northern end)")):
        assert len(p) >= 1, what
        J[k] = p.mean(axis=0)
        ll = to_ll(J[k])[0]
        say(f"J{k}: {what}: {len(p)} meeting point(s), spread {np.ptp(p, axis=0).max() if len(p) > 1 else 0:.0f} m; "
            f"mean {ll[0]:.5f} N, {-ll[1]:.5f} W")
    # Parc against the A-40: does avenue du Parc reach the A-40?
    d40 = a40.distance(shapely.Point(J[5]))
    i40 = d40.idxmin()
    n40 = shapely.ops.nearest_points(a40.loc[i40].geometry, shapely.Point(J[5]))[0]
    ll40 = to_ll(np.array(n40.coords[0]))[0]
    say(f"avenue du Parc's northern end (J5) is {d40.min():.0f} m from the nearest way of the A-40 (« Autoroute "
        f"Métropolitaine », ref {a40.loc[i40, 'ref']}, at {ll40[0]:.5f} N, {-ll40[1]:.5f} W, the A-40 at boulevard de "
        f"l'Acadie); no way named avenue du Parc continues north of rue Jean-Talon Ouest in the extract")
    ways = {1: lau, 2: conc, 3: dec, 4: sher, 5: parc}
    ends = {1: (ps, J[1]), 2: (J[1], J[2]), 3: (J[2], J[3]), 4: (J[3], J[4]), 5: (J[4], J[5])}
    d0 = min(shapely.distance(gg, shapely.Point(ps)) for gg in lau.geometry.values)
    say(f"the ruled start ({START_LL[0]} N, {-START_LL[1]} W) is {d0:.0f} m from the A-15's nearest way")
    return ways, ends, J, dict(a40=a40, dec=dec, sher=sher, parc=parc, lau=lau, conc=conc, jt=jt, gap_parc_a40_m=float(d40.min()),
                               a40_near=np.array(n40.coords[0]))


# ---------------------------------------------------------------- the timeline of the pan
def corner_f(dt):
    a = np.abs(dt)
    return np.where(a < T_CORNER_HALF, CORNER_FACTOR + (1 - CORNER_FACTOR) * ease(a / T_CORNER_HALF), 1.0)


def make_schedule(S):
    """S: the five legs' lengths along the camera path (km), from corner point to corner point. Returns the times."""
    # leg 1: ease-in (V1 * T_IN / 2), cruise, the 3 s narrowing, whose last half-second carries corner 1's easing
    tt = np.linspace(0, T_NARROW, 300001)
    vb = V1 * (V2 / V1) ** ease(tt / T_NARROW)
    n3 = float(np.trapezoid(vb * corner_f(tt - T_NARROW), tt))
    tn = T_IN + (S[1] - V1 * T_IN / 2 - n3) / V1
    assert tn >= T_IN, "leg 1 is too short for its ease-in and narrowing"
    tc = {1: tn + T_NARROW}
    for k in (2, 3, 4):
        gap = S[k] / V2 + 2 * T_CORNER_HALF * (1 - 0.75)     # = S/V2 + 0.25 s: each half-window covers 0.375 V2 in 0.5 s
        assert gap >= 2 * T_CORNER_HALF, f"leg {k} is too short for its two corners"
        tc[k] = tc[k - 1] + gap
    te = tc[4] + (S[5] - 0.375 * V2 - V2 * T_OUT / 2) / V2 + T_CORNER_HALF
    assert te >= tc[4] + T_CORNER_HALF, "leg 5 is too short"
    T = te + T_OUT
    return dict(tn=tn, tc=tc, te=te, T=T, n3=n3)


def v_of(t, sc):
    t = np.asarray(t, dtype=float)
    v = np.where(t < T_IN, V1 * ease(t / T_IN), V1)
    v = np.where(t >= sc["tn"], V1 * (V2 / V1) ** ease((t - sc["tn"]) / T_NARROW), v)
    v = np.where(t >= sc["tc"][1], V2, v)
    v = np.where(t >= sc["te"], V2 * (1 - ease((t - sc["te"]) / T_OUT)), v)
    for k in (1, 2, 3, 4):
        v = v * corner_f(t - sc["tc"][k])
    return v


def w_of(t, sc):
    t = np.asarray(t, dtype=float)
    w = np.where(t < sc["tn"], W1, W1 * (W2 / W1) ** ease((t - sc["tn"]) / T_NARROW))
    return np.where(t >= sc["tc"][1], W2, w)


def zoom(c_from, w_from, c_to, w_to, n, target, rule):
    """n frames; the width on the logarithm with the smoothstep ease. rule 'posted': the centre moves in a straight
    line on the ground at the eased fraction (build_video_region.camera); rule 'screen': the target point (the end of
    the zoom in, the start of the zoom out) moves in a straight line on the screen."""
    out = []
    for j in range(n):
        s = float(ease((j + 1) / n))
        w = float(np.exp(np.log(w_from) + s * (np.log(w_to) - np.log(w_from))))
        if rule == "posted":
            c = c_from + s * (c_to - c_from)
        else:
            if np.allclose(target, c_to):          # zoom in: the target's offset shrinks with the eased fraction
                o0 = (target - c_from) / w_from
                c = target - (1 - s) * o0 * w
            else:                                  # zoom out: the target leaves the centre
                o1 = (target - c_to) / w_to
                c = target - s * o1 * w
        out.append((c, w))
    out[-1] = (c_to.copy(), float(w_to))
    return out


def max_offset(frames, target, centre):
    """Largest offset of the target from the view's centre, in half-widths and half-heights of the map box (turned)."""
    worst = 0.0
    for c, w in frames:
        o = rot(target, centre)[0] - rot(c, centre)[0]
        h = w * MAP_H / MAP_W
        worst = max(worst, abs(o[0]) / (w / 2), abs(o[1]) / (h / 2))
    return worst


# ---------------------------------------------------------------- main
def main():
    t00 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    STILLS.mkdir(parents=True, exist_ok=True)
    g = load_roads()
    ways, ends, J, ex = build_legs(g)

    # --- centre lines, smoothing
    raw, smo, rows = {}, {}, []
    for k in range(1, 6):
        ps, pe = ends[k]
        raw[k], st = centreline(ways[k].geometry.values, ps, pe, BIN[k], BAND[k])
        smo[k] = smooth_pinned(raw[k], SIGMA[k])
        dev = shapely.distance(shapely.points(resample(raw[k], 10.0)), smo[k])
        dev2 = shapely.distance(shapely.points(resample(smo[k], 10.0)), raw[k])
        dmax = float(max(dev.max(), dev2.max()))
        qd = resample(raw[k], 10.0)[int(np.argmax(dev))]
        at_km = raw[k].project(shapely.Point(qd)) / 1000
        lld = to_ll(qd)[0]
        say(f"leg {k} ({ROAD[k]}): straight {np.hypot(*(pe-ps))/1000:.3f} km, bearing {bearing(ps, pe):.0f} degrees; centre "
            f"line {raw[k].length/1000:.3f} km from {st['samples']:,} samples in {st['bins']} bins of {BIN[k]:g} m "
            f"({st['empty_bins']} empty, interpolated); across a bin the samples spread at most {st['max_sd_m']:.0f} m (sd, "
            f"at km {st['at_km']:.2f}), median range {st['median_range_m']:.0f} m; smoothed (sigma {SIGMA[k]:g} m, ends held) "
            f"{smo[k].length/1000:.3f} km, at most {dmax:.0f} m from the centre line (median {np.median(dev):.1f} m; largest at km {at_km:.2f} of the centre line, {lld[0]:.5f} N, {-lld[1]:.5f} W)")
        ok(dmax <= DEV_MAX[k], f"leg {k}: the smoothed line stays within {DEV_MAX[k]:g} m of the centre line ({dmax:.0f} m)")
        rows.append(dict(leg=k, road=ROAD[k], straight_km=round(np.hypot(*(pe - ps)) / 1000, 3), bearing_deg=round(bearing(ps, pe)),
                         centreline_km=round(raw[k].length / 1000, 3), smoothed_km=round(smo[k].length / 1000, 3),
                         bin_m=BIN[k], sigma_m=SIGMA[k], max_dev_m=round(dmax, 1), max_sd_in_bin_m=round(st["max_sd_m"], 1),
                         empty_bins=st["empty_bins"]))
    for k in range(1, 5):
        ok(np.allclose(np.asarray(raw[k].coords[-1]), np.asarray(raw[k + 1].coords[0])) and
           np.allclose(np.asarray(smo[k].coords[-1]), np.asarray(smo[k + 1].coords[0])),
           f"legs {k} and {k+1} meet at J{k} (centre lines and smoothed lines)")

    # --- corners
    fil = {}
    for k in range(1, 5):
        V = J[k]
        f = fillet(smo[k], smo[k + 1], V, TAU)
        tin, tout = tangent(smo[k], smo[k].length - f["d"]), tangent(smo[k + 1], f["d"])
        b_in = bearing(V - 300 * tin, V); b_out = bearing(V, V + 300 * tout)
        defl = (b_out - b_in + 540) % 360 - 180
        f.update(b_in=b_in, b_out=b_out, defl=defl)
        fil[k] = f
        ll = to_ll(V)[0]
        say(f"corner {k} (leg {k} -> leg {k+1}) at {ll[0]:.5f} N, {-ll[1]:.5f} W: heading {b_in:.0f} -> {b_out:.0f} degrees, "
            f"a turn of {abs(defl):.0f} degrees to the {'right' if defl > 0 else 'left'}; rounded by a quintic curve from {f['d']:.0f} m "
            f"before to {f['d']:.0f} m after (curve {f['length']:.0f} m, smallest radius {f['R_min']:.0f} m at its middle, "
            f"{f['R_end']/1000:.0f} km or more at its ends), passing "
            f"{f['cut']:.0f} m from the corner point")
        ok(f["cut"] <= TAU + 0.5, f"corner {k}: the rounded path passes within {TAU:g} m of the corner point ({f['cut']:.0f} m)")

    # --- the camera path
    pieces, leg_of_piece = [], []
    for k in range(1, 6):
        d0 = fil[k - 1]["d"] if k > 1 else 0.0
        d1 = fil[k]["d"] if k < 5 else 0.0
        assert d0 + d1 < smo[k].length - 50, f"leg {k}: the two corner roundings overlap"
        mid = substring(smo[k], d0, smo[k].length - d1)
        pieces.append(resample(mid, RESAMPLE)); leg_of_piece.append(k)
        if k < 5:
            pieces.append(fil[k]["curve"]); leg_of_piece.append(k + 0.5)
    jumps = [float(np.hypot(*(pieces[i][-1] - pieces[i + 1][0]))) for i in range(len(pieces) - 1)]
    ok(max(jumps) < 1e-6, f"path continuous: the {len(pieces)} pieces join exactly (largest gap {max(jumps):.1e} m)")
    xy = np.vstack([pieces[0]] + [p[1:] for p in pieces[1:]])
    path = shapely.LineString(xy)
    seg = np.hypot(*np.diff(xy, axis=0).T)
    ok(seg.max() <= RESAMPLE + 1.0, f"path continuous: {len(xy):,} points, at most {seg.max():.1f} m apart")
    ok(np.hypot(*(xy[0] - ends[1][0])) < 1e-6 and np.hypot(*(xy[-1] - J[5])) < 1e-6,
       "the path starts at the ruled point and ends at avenue du Parc's northern end (J5)")
    # corner points along the path: the point of each rounding nearest its corner
    s_c = {}
    for k in range(1, 5):
        p = shapely.ops.nearest_points(shapely.LineString(fil[k]["curve"]), shapely.Point(J[k]))[0]
        s_c[k] = float(path.project(p))
    Ltot = path.length
    bounds = [0.0, s_c[1], s_c[2], s_c[3], s_c[4], Ltot]
    S = {k: (bounds[k] - bounds[k - 1]) / 1000 for k in range(1, 6)}
    for k in range(1, 6):
        say(f"leg {k} along the camera path (corner point to corner point): {S[k]:.3f} km")
        rows[k - 1]["camera_path_km"] = round(S[k], 3)
    say(f"camera path: {Ltot/1000:.3f} km in all")
    # every leg's ends where ruled: J1 on both the A-15 and A-40 ways, J2 on the A-40 and Décarie ways, ...
    dd = lambda df, p: float(df.distance(shapely.Point(p)).min())
    checks = [(1, "start", ends[1][0], [("A-15", ex["lau"])], 60), (1, "end J1", J[1], [("A-15", ex["lau"]), ("A-40", ex["conc"])], 5),
              (2, "end J2", J[2], [("A-40", ex["conc"]), ("Décarie", ex["dec"])], 5),
              (3, "end J3", J[3], [("Décarie", ex["dec"]), ("Sherbrooke", ex["sher"])], 30),
              (4, "end J4", J[4], [("Sherbrooke", ex["sher"]), ("Parc", ex["parc"])], 5),
              (5, "end J5", J[5], [("Parc", ex["parc"]), ("Jean-Talon", ex["jt"])], 15)]
    for k, what, p, dfs, lim in checks:
        ds_ = [dd(df, p) for _, df in dfs]
        ok(max(ds_) <= lim, f"leg {k} {what}: " + ", ".join(f"{n} {d:.0f} m" for (n, _), d in zip(dfs, ds_)) + f" (limit {lim} m)")

    # --- the timeline
    sc = make_schedule(S)
    T = sc["T"]
    N = int(round(FPS * T))
    r = N / (FPS * T)
    tj = (np.arange(N) + 1) * T / N
    tf = np.linspace(0, T, int(T * 20000) + 1)
    vf = v_of(tf, sc)
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (vf[1:] + vf[:-1]) * np.diff(tf))])     # km
    err = {k: abs(np.interp(sc["tc"][k], tf, sf) - bounds[k] / 1000) for k in range(1, 5)}
    err[5] = abs(sf[-1] - Ltot / 1000)
    ok(max(err.values()) < 1e-4, f"the speed profile covers each leg exactly (largest error {max(err.values())*1e6:.2f} mm)")
    sj = np.interp(tj, tf, sf) * 1000 * (Ltot / 1000 / sf[-1])
    wj = w_of(tj, sc)
    say(f"pan: {T:.4f} s of motion -> {N} frames at {FPS} a second ({N/FPS:.3f} s); every speed is multiplied by "
        f"{1/r:.5f} so that the pan fills a whole number of frames")
    cxy = shapely.get_coordinates(shapely.line_interpolate_point(path, sj))
    spd = np.diff(np.concatenate([[0.0], sj])) * FPS / 1000.0
    leg_j = np.searchsorted(np.array(bounds[1:5]), sj, side="left") + 1
    # speeds and widths as ruled
    cr1 = (tj > T_IN + 0.1) & (tj < sc["tn"] - 0.1) & (np.abs(tj - sc["tc"][1]) > 0.6)
    ok(np.all(np.abs(spd[cr1] / V1 - 1) < 0.01) and np.all(np.abs(wj[cr1] / W1 - 1) < 0.01),
       f"leg 1 cruise ({cr1.sum()} frames): speed {spd[cr1].min():.4f}-{spd[cr1].max():.4f} km/s (ruled {V1}), width {wj[cr1].min():.0f}-{wj[cr1].max():.0f} m (ruled {W1:g})")
    far = np.min(np.abs(tj[:, None] - np.array([sc["tc"][k] for k in range(1, 5)])[None, :]), axis=1) > 0.6
    cr2 = (tj > sc["tc"][1] + 0.6) & (tj < sc["te"] - 0.1) & far
    ok(np.all(np.abs(spd[cr2] / V2 - 1) < 0.01) and np.all(np.abs(wj[cr2] / W2 - 1) < 0.01),
       f"legs 2-5 cruise ({cr2.sum()} frames): speed {spd[cr2].min():.4f}-{spd[cr2].max():.4f} km/s (ruled {V2}), width {wj[cr2].min():.0f}-{wj[cr2].max():.0f} m (ruled {W2:g})")
    nar = (tj >= sc["tn"]) & (tj <= sc["tc"][1])
    ok(abs(nar.sum() - T_NARROW * FPS) <= 1 and abs(wj[nar][0] / W1 - 1) < 0.01 and abs(w_of(sc["tc"][1], sc) / W2 - 1) < 1e-9,
       f"the narrowing: {nar.sum()} frames ({nar.sum()/FPS:.2f} s), width {W1:g} -> {W2:g} m, ending at corner 1 (the A-15/A-40 junction)")
    for k in range(1, 5):
        win = np.abs(tj - sc["tc"][k]) <= T_CORNER_HALF
        j = int(np.flatnonzero(win)[np.argmin(spd[win])])
        base = V1 * (V2 / V1) ** ease((sc["tc"][k] - sc["tn"]) / T_NARROW) if k == 1 else V2
        ok(abs(spd[j] / (CORNER_FACTOR * base / r) - 1) < 0.01 and win.sum() >= 29,
           f"corner {k}: the speed eases to half over one second ({win.sum()} frames), slowest at pan frame {j} ({spd[j]:.4f} km/s; ruled {CORNER_FACTOR*base:.3f})")
    ok(spd[0] < 0.05 and spd[-1] < 0.05 and abs(sj[-1] - Ltot) < 1e-6, f"the pan starts and ends at rest ({spd[0]*1000:.1f} and {spd[-1]*1000:.1f} m/s on its first and last frame)")
    acc = np.diff(spd) * FPS
    say(f"largest change of speed between two frames: {np.abs(acc).max():.2f} km/s a second (at pan frame {int(np.argmax(np.abs(acc)))+1})")
    # rate of turn of the camera's direction of travel (degrees a second), where it moves faster than 50 m/s
    dxy = np.diff(np.vstack([np.asarray(path.coords[0]), cxy]), axis=0)
    hd = np.unwrap(np.arctan2(dxy[:, 1], dxy[:, 0]))
    rot_ = np.r_[0.0, np.degrees(np.diff(hd)) * FPS]
    rot_[spd < 0.05] = 0.0
    corner_win = {k: np.abs(tj - sc["tc"][k]) <= 1.0 for k in range(1, 5)}
    in_corner = np.any(np.vstack(list(corner_win.values())), axis=0)
    turn_rate = {k: float(np.abs(rot_[corner_win[k]]).max()) for k in range(1, 5)}
    leg_rate = {k: float(np.abs(rot_[(leg_j == k) & ~in_corner]).max()) for k in range(1, 6)}
    say("rate of turn of the direction of travel, largest: corners (within 1 s) " + ", ".join(f"{k}: {v:.0f}" for k, v in turn_rate.items()) +
        " degrees a second; legs outside the corners " + ", ".join(f"{k}: {v:.0f}" for k, v in leg_rate.items()) + " degrees a second")

    # --- the whole-territory view, as posted (render_region_stills_r2.full_view)
    island = gpd.read_parquet(CACHE0 / "land_32188.parquet")
    centre = np.array(shapely.get_coordinates(shapely.union_all(island.geometry.values).centroid)[0])
    csd = gpd.read_parquet(CACHE_R / "csd_82_32188.parquet")
    outline_t = shapely.transform(shapely.union_all(csd.geometry.values), lambda q: rot(q, centre))
    x0, y0, x1, y1 = shapely.bounds(outline_t)
    m = max((x1 - x0) / (MAP_W - 24), (y1 - y0) / (MAP_H - 24))
    c0_t = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    w_full = MAP_W * m
    c0 = unrot(c0_t, centre)[0]
    say(f"whole-territory view (as posted): {w_full/1000:.1f} km wide, {m:.1f} m a pixel")
    p_start, p_end = np.asarray(path.coords[0]), np.asarray(path.coords[-1])
    zi = {rule: zoom(c0, w_full, p_start, W1, ZOOM_IN, p_start, rule) for rule in ("posted", "screen")}
    zo = {rule: zoom(p_end, W2, c0, w_full, ZOOM_OUT, p_end, rule) for rule in ("posted", "screen")}
    off = {rule: (max_offset(zi[rule], p_start, centre), max_offset(zo[rule], p_end, centre)) for rule in zi}
    for rule in ("posted", "screen"):
        say(f"zoom rule « {rule} »: the pan's first point lies at most {off[rule][0]:.2f} of the half-frame from the centre during "
            f"the zoom in, the pan's last point at most {off[rule][1]:.2f} during the zoom out (above 1.00 = outside the picture)")
    rule = "screen" if max(off["posted"]) > 1.0 else "posted"
    say(f"zoom rule used: « {rule} »")
    ok(max(off[rule]) <= 1.0, "the zoom keeps the pan's end points inside the picture")

    # --- the camera plan
    rows_cp = []
    fr = 0
    for c, w in zi[rule]:
        rows_cp.append(dict(frame=fr, part="zoom in", leg="", cx=c[0], cy=c[1], width_m=w, s_m=np.nan)); fr += 1
    for _ in range(HOLD_IN):
        rows_cp.append(dict(frame=fr, part="hold", leg=1, cx=p_start[0], cy=p_start[1], width_m=W1, s_m=0.0)); fr += 1
    pan0 = fr
    for j in range(N):
        rows_cp.append(dict(frame=fr, part="pan", leg=int(leg_j[j]), cx=cxy[j, 0], cy=cxy[j, 1], width_m=float(wj[j]), s_m=float(sj[j]))); fr += 1
    for _ in range(HOLD_OUT):
        rows_cp.append(dict(frame=fr, part="hold", leg=5, cx=p_end[0], cy=p_end[1], width_m=W2, s_m=Ltot)); fr += 1
    for c, w in zo[rule]:
        rows_cp.append(dict(frame=fr, part="zoom out", leg="", cx=c[0], cy=c[1], width_m=w, s_m=np.nan)); fr += 1
    cp = pd.DataFrame(rows_cp)
    cc = cp[["cx", "cy"]].to_numpy()
    sp = np.r_[0.0, np.hypot(*np.diff(cc, axis=0).T)] * FPS / 1000
    sp[pan0:pan0 + N] = spd
    cp["speed_kmps"] = sp
    tc_ = rot(cc, centre)
    cp["cx_turned"], cp["cy_turned"] = tc_[:, 0], tc_[:, 1]
    ll = to_ll(cc)
    cp["lat"], cp["lon"] = ll[:, 0], ll[:, 1]
    ok(len(cp) == ZOOM_IN + HOLD_IN + N + HOLD_OUT + ZOOM_OUT,
       f"frame counts add up: zoom in {ZOOM_IN} + hold {HOLD_IN} + pan {N} + hold {HOLD_OUT} + zoom out {ZOOM_OUT} = {len(cp)} frames ({len(cp)/FPS:.2f} s)")
    per_leg = cp[cp.part == "pan"].groupby("leg").size()
    ok(int(per_leg.sum()) == N, "the pan's frames by leg add up: " + ", ".join(f"leg {k} {v} ({v/FPS:.2f} s)" for k, v in per_leg.items()))
    ok(abs(cp.width_m.iloc[-1] - w_full) < 1e-6 and np.allclose(cc[-1], c0), "the zoom out ends on the whole-territory view")
    for k in range(1, 6):
        rows[k - 1]["pan_frames"] = int(per_leg.get(k, 0)); rows[k - 1]["pan_seconds"] = round(per_leg.get(k, 0) / FPS, 2)
    out = cp[["frame", "part", "leg", "cx", "cy", "width_m", "speed_kmps", "s_m", "cx_turned", "cy_turned", "lat", "lon"]].copy()
    for col, nd in (("cx", 2), ("cy", 2), ("width_m", 2), ("speed_kmps", 5), ("s_m", 2), ("cx_turned", 2), ("cy_turned", 2), ("lat", 6), ("lon", 6)):
        out[col] = out[col].round(nd)
    out.to_csv(HERE / "camera_plan.csv", index=False)

    # --- names along the path (holds and pan)
    lim = pyogrio.read_dataframe(str(LIMADMIN)).to_crs(32188)
    boro = lim[lim.TYPE == "Arrondissement"]
    vw = cp[~cp.part.isin(["zoom in", "zoom out"])].copy()
    pts = gpd.GeoDataFrame(vw[["frame", "part", "leg"]], geometry=gpd.points_from_xy(vw.cx, vw.cy), crs=32188)
    j1 = gpd.sjoin(pts, csd[["muni_name", "geometry"]], how="left", predicate="within")
    j1 = j1[~j1.index.duplicated()]
    j2 = gpd.sjoin(pts, boro[["NOM", "geometry"]], how="left", predicate="within")
    j2 = j2[~j2.index.duplicated()]
    vw["municipality"] = j1.muni_name.fillna("(outside the 82)")
    nb = j2.NOM.copy()
    gap_ = (vw.municipality == "Montréal") & nb.isna()
    for i_ in vw.index[gap_]:                      # a sliver between the two files' outlines: the nearest borough (within 50 m)
        d_ = boro.distance(pts.geometry[i_])
        if d_.min() <= 50.0:
            nb[i_] = boro.NOM.iloc[int(np.argmin(d_.to_numpy()))]
    filled = int(gap_.sum())
    vw["borough_as_in_file"] = np.where(vw.municipality == "Montréal", nb.fillna("(none)"), "")
    vw["borough"] = vw.borough_as_in_file.map(lambda s: DASH.get(s, s))
    vw["road"] = vw.leg.map(lambda k: ROAD[int(k)])
    inconsistent = vw[(vw.municipality == "Montréal") & (vw.borough_as_in_file == "(none)")]
    key = vw.municipality + "|" + vw.borough + "|" + vw.road
    chg = vw[key.ne(key.shift())].copy()
    chg["pan_frame"] = chg.frame - pan0
    chg["seconds_from_pan_start"] = (chg.pan_frame / FPS).round(2)
    nxt = list(chg.frame.iloc[1:]) + [int(vw.frame.iloc[-1]) + 1]
    chg["frames_until_next_change"] = np.array(nxt) - chg.frame.to_numpy()
    chg["lat"], chg["lon"] = cp.lat.iloc[chg.frame].round(5).to_numpy(), cp.lon.iloc[chg.frame].round(5).to_numpy()
    chg["under_half_second"] = np.where(chg.frames_until_next_change < 15, "yes", "")
    # a PROPOSAL, not the ruled rule: a municipality or borough shown for less than half a second is not shown (the name
    # before it stays); the road changes are kept as they are
    keep_ = []
    for i_, r_ in enumerate(chg.itertuples()):
        if i_ > 0 and r_.frames_until_next_change < 15 and r_.road == chg.road.iloc[i_ - 1]:
            continue
        keep_.append(i_)
    deb = chg.iloc[keep_].copy()
    pm, pb = None, None
    rows_d = []
    for r_ in deb.itertuples():
        mun, bor = r_.municipality, r_.borough
        if r_.frames_until_next_change < 15 and pm is not None:      # a brief stay at a road change: keep the place before
            mun, bor = pm, pb
        rows_d.append((r_.frame, mun, bor, r_.road)); pm, pb = mun, bor
    deb_rows = [x for i_, x in enumerate(rows_d) if i_ == 0 or x[1:] != rows_d[i_ - 1][1:]]
    chg["kept_by_half_second_proposal"] = np.where(chg.frame.isin([x[0] for x in deb_rows]), "yes", "")
    chg = chg[["frame", "pan_frame", "seconds_from_pan_start", "part", "municipality", "borough", "road", "borough_as_in_file",
               "frames_until_next_change", "under_half_second", "kept_by_half_second_proposal", "lat", "lon"]]
    chg.to_csv(HERE / "names_along_path.csv", index=False)
    say("names with the half-second proposal (" + str(len(deb_rows)) + " rows): " + "; ".join(
        f"frame {f_} {m_}" + (f" / {b_}" if b_ else "") + f" / {r_}" for f_, m_, b_, r_ in deb_rows))
    say(f"names along the path: {len(chg)} rows (a row each time the municipality, the borough or the road changes, from the first "
        f"hold to the last); frames whose centre is in Montréal by the census outline but under no borough outline of the City's file "
        f"(a sliver between the two files), given the nearest borough within 50 m: {filled}; left without one: {len(inconsistent)}")
    for r_ in chg.itertuples():
        say(f"   frame {r_.frame} (pan {r_.pan_frame:+d}, {r_.seconds_from_pan_start:+.2f} s): {r_.municipality}"
            + (f" / {r_.borough}" if r_.borough else "") + f" / {r_.road}  [{r_.frames_until_next_change} frames]")
    brief = chg[(chg.frames_until_next_change < 15)]
    say(f"names shown for less than half a second: {len(brief)}" + ("" if brief.empty else ": " + "; ".join(
        f"frame {r_.frame} {r_.municipality}{(' / ' + r_.borough) if r_.borough else ''} ({r_.frames_until_next_change} frames)" for r_ in brief.itertuples())))

    # --- the City's géobase: the Montréal legs' roads by their names there
    gb = pyogrio.read_dataframe(str(GEOBASE)).to_crs(32188)
    gb["label"] = (gb.TYP_VOIE.fillna("") + " " + gb.LIE_VOIE.fillna("") + " " + gb.NOM_VOIE.fillna("") + " " + gb.DIR_VOIE.fillna("")).str.split().str.join(" ")
    agglo = shapely.union_all(lim.geometry.values)
    want = {1: ["autoroute 15"], 2: ["autoroute 40", "autoroute 15"], 3: ["autoroute 15"], 4: ["rue Sherbrooke Ouest"], 5: ["avenue du Parc"]}
    tree = shapely.STRtree(gb.geometry.values)
    for k in range(1, 6):
        q = resample(raw[k], 25.0)
        inside = shapely.contains_xy(agglo, q[:, 0], q[:, 1])
        q = q[inside]
        if len(q) == 0:
            rows[k - 1]["geobase_check"] = "outside the agglomeration"; continue
        hits, names_near = 0, {}
        for p in q:
            idx = tree.query(shapely.Point(p), predicate="dwithin", distance=75.0)
            labs = set(gb.label.values[idx])
            for l_ in labs:
                names_near[l_] = names_near.get(l_, 0) + 1
            if labs & set(want[k]):
                hits += 1
        top = sorted(names_near.items(), key=lambda kv: -kv[1])[:4]
        pct = 100 * hits / len(q)
        miss = [(raw[k].project(shapely.Point(p)) / 1000, sorted(set(gb.label.values[tree.query(shapely.Point(p), predicate="dwithin", distance=40.0)])))
                for p in q if not (set(gb.label.values[tree.query(shapely.Point(p), predicate="dwithin", distance=75.0)]) & set(want[k]))]
        if miss:
            runs_, cur = [], [miss[0]]
            for a_ in miss[1:]:
                if a_[0] - cur[-1][0] < 0.05:
                    cur.append(a_)
                else:
                    runs_.append(cur); cur = [a_]
            runs_.append(cur)
            say(f"   leg {k}: the {len(miss)} points not within 75 m, by stretch: " + "; ".join(
                f"km {r_[0][0]:.2f}-{r_[-1][0]:.2f} ({len(r_)} points), géobase names within 40 m: " +
                ", ".join(sorted(set(n_ for x in r_ for n_ in x[1]))) for r_ in runs_))
        rows[k - 1]["geobase_check"] = f"{pct:.0f} % of {len(q)} points within 75 m of « {' or '.join(want[k])} »"
        say(f"géobase, leg {k}: {len(q)} points of the centre line inside the agglomeration (every 25 m); {pct:.1f} % within 75 m of a "
            f"segment named « {' or '.join(want[k])} »; names most often within 75 m: " + "; ".join(f"{a} {b}" for a, b in top))
        if pct < 95.0:
            say(f"   FLAG: under 95 % for leg {k}")

    # --- tables
    legs = pd.DataFrame(rows)
    for k in range(1, 6):
        a, b = ends[k]
        la, lb = to_ll(a)[0], to_ll(b)[0]
        legs.loc[k - 1, ["start_lat", "start_lon", "end_lat", "end_lon"]] = [round(la[0], 5), round(la[1], 5), round(lb[0], 5), round(lb[1], 5)]
    legs["peak_turn_rate_deg_s_outside_corners"] = [round(leg_rate[k]) for k in range(1, 6)]
    legs["width_m"] = [W1, W2, W2, W2, W2]
    legs["speed_kmps"] = [V1, V2, V2, V2, V2]
    legs.to_csv(HERE / "path_legs.csv", index=False)
    corners = pd.DataFrame([dict(corner=k, between=f"leg {k} -> leg {k+1}", lat=round(to_ll(J[k])[0][0], 5), lon=round(to_ll(J[k])[0][1], 5),
                                 heading_in_deg=round(fil[k]["b_in"]), heading_out_deg=round(fil[k]["b_out"]), turn_deg=round(abs(fil[k]["defl"])),
                                 turn_side="right" if fil[k]["defl"] > 0 else "left", rounding_from_m=round(fil[k]["d"]),
                                 rounded_curve_m=round(fil[k]["length"]), smallest_radius_m=round(fil[k]["R_min"]),
                                 passes_corner_at_m=round(fil[k]["cut"], 1), peak_turn_rate_deg_s=round(turn_rate[k]), pan_frame=int(np.argmin(np.abs(tj - sc["tc"][k]))),
                                 camera_plan_frame=pan0 + int(np.argmin(np.abs(tj - sc["tc"][k]))))
                            for k in range(1, 5)])
    corners.to_csv(HERE / "path_corners.csv", index=False)
    # geometry for the renderer (Pegasus)
    gpd.GeoDataFrame(dict(leg=list(range(1, 6)), road=[ROAD[k] for k in range(1, 6)], kind="centre line"),
                     geometry=[raw[k] for k in range(1, 6)], crs=32188).to_parquet(CACHE / "legs_centreline_32188.parquet")
    gpd.GeoDataFrame(dict(leg=list(range(1, 6)), road=[ROAD[k] for k in range(1, 6)], kind="smoothed"),
                     geometry=[smo[k] for k in range(1, 6)], crs=32188).to_parquet(CACHE / "legs_smoothed_32188.parquet")
    gpd.GeoDataFrame(dict(kind=["camera path"]), geometry=[path], crs=32188).to_parquet(CACHE / "camera_path_32188.parquet")
    # each leg's ways (every carriageway) cut to the leg: within 200 m of its centre line, square-ended at its two ends
    roads_u = {k: shapely.intersection(shapely.union_all(ways[k].geometry.values), shapely.buffer(raw[k], 200.0, cap_style="flat"))
               for k in range(1, 6)}
    gpd.GeoDataFrame(dict(leg=list(range(1, 6)), road=[ROAD[k] for k in range(1, 6)],
                          km_of_carriageway=[round(roads_u[k].length / 1000, 2) for k in range(1, 6)]),
                     geometry=[roads_u[k] for k in range(1, 6)], crs=32188).to_parquet(CACHE / "legs_ways_32188.parquet")
    say(f"written: {HERE/'path_legs.csv'}, {HERE/'path_corners.csv'}, {HERE/'camera_plan.csv'}, {HERE/'names_along_path.csv'}; "
        f"caches legs_centreline, legs_smoothed, legs_ways, camera_path (EPSG:32188) in {CACHE}")
    say(f"schedule: narrowing from {sc['tn']:.3f} s to {sc['tc'][1]:.3f} s of the pan; corners at " +
        ", ".join(f"{sc['tc'][k]:.3f}" for k in range(1, 5)) + f" s; ease-out from {sc['te']:.3f} s; end {T:.3f} s")
    state = dict(path=path, raw=raw, smo=smo, J=J, ways=ways, cp=cp, pan0=pan0, N=N, sc=sc, tj=tj, sj=sj, wj=wj, cxy=cxy, bounds=bounds,
                 centre=centre, c0=c0, w_full=w_full, S=S, ex=ex, corners=corners)
    if "--no-stills" not in sys.argv:
        import stills_path
        stills_path.render(state, say, ok)
    (HERE / "build_path_log.txt").write_text("\n".join(LOG) + f"\nrun time {time.time()-t00:.0f} s\n")
    say(f"run time {time.time()-t00:.0f} s")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.exit(main())
