"""The map drawn under the dots in the close view: buildings, parks, water, railways, roads by class and the names
of the main streets, from the OpenStreetMap extract (© OpenStreetMap contributors, ODbL). It is today's map in every
year. The layers are read once from the extract and cached in the folder of VLR_CACHE (they are not in the
repository).

The video is an illustration; an interpolated value is a model, not a count and never a forecast.
Needs: the Geofabrik extract for Québec (VLR_OSM); geopandas, pyogrio, shapely, matplotlib."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
import numpy as np
import geopandas as gpd
import pandas as pd
import pyogrio
import shapely
import shapely.affinity
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib import patheffects

import render_stills as A
import video_helpers as B

OSM_LINES = A.CACHE / "osm_close_view_lines_32188.parquet"
OSM_POLYS = A.CACHE / "osm_close_view_polys_32188.parquet"
OSM_HALF_M = 14_000.0            # the box read around the centre of the close view (covers the pan)
CREDIT_MAP = A.CREDIT[:-1] + "; map data © OpenStreetMap contributors."
ROAD_PX = {"motorway": 8.0, "trunk": 7.0, "primary": 6.0, "secondary": 5.0, "tertiary": 4.0, "residential": 2.5,
           "unclassified": 2.5, "living_street": 2.5, "motorway_link": 3.5, "trunk_link": 3.5, "primary_link": 3.0,
           "secondary_link": 3.0, "tertiary_link": 3.0}       # widths at 1080p in the 3.4 km view
NAME_RANK = {"motorway": 0, "trunk": 0, "primary": 1, "secondary": 2, "tertiary": 3}
PARKS = {"leisure": {"park", "garden", "pitch", "playground", "golf_course", "nature_reserve", "dog_park"},
         "landuse": {"cemetery", "grass", "recreation_ground", "forest", "meadow", "village_green"},
         "natural": {"wood", "scrub", "grassland"}}


OSM_WIDE_LINES = A.CACHE / "osm_island_lines_32188.parquet"
OSM_WIDE_POLYS = A.CACHE / "osm_island_parks_water_32188.parquet"
OSM_WIDE_HALF_M = 40_000.0       # roads, railways, parks and water for the whole island (the map fades from the full view)
BUILDINGS_BELOW_M = 12_000.0     # building footprints are drawn only in views narrower than this (read for a 28 km box)


def load_osm(c, cen_turned, verbose=False):
    """Roads, railways, parks and water for the whole island, buildings around the close view; turned metres."""
    real = B.unrot(np.array([cen_turned]), c.centre)[0]
    def box(half):
        return tuple(gpd.GeoSeries([shapely.box(real[0] - half, real[1] - half, real[0] + half, real[1] + half)],
                                   crs=32188).to_crs(4326).total_bounds)
    def kinds(po):
        kind = np.where(po.building.notna(), "building",
                np.where(po["natural"].eq("water"), "water",
                np.where(po.leisure.isin(PARKS["leisure"]) | po.landuse.isin(PARKS["landuse"]) |
                         po["natural"].isin(PARKS["natural"]), "park", "")))
        po = po.assign(kind=kind)[["kind", "geometry"]]
        po = po[po.kind != ""]
        return po.assign(geometry=shapely.make_valid(po.geometry.values))
    if not OSM_POLYS.exists():
        po = pyogrio.read_dataframe(A.PBF, layer="multipolygons", bbox=box(OSM_HALF_M),
                                    where="building IS NOT NULL OR leisure IS NOT NULL OR landuse IS NOT NULL OR "
                                          "\"natural\" IS NOT NULL",
                                    columns=["building", "leisure", "landuse", "natural"]).to_crs(32188)
        kinds(po).to_parquet(OSM_POLYS)
    if not OSM_WIDE_LINES.exists():
        ln = pyogrio.read_dataframe(A.PBF, layer="lines", bbox=box(OSM_WIDE_HALF_M),
                                    where="highway IS NOT NULL OR railway IS NOT NULL",
                                    columns=["name", "highway", "railway"]).to_crs(32188)
        ln[ln.highway.isin(list(ROAD_PX)) | ln.railway.isin(["rail", "subway", "light_rail"])].to_parquet(OSM_WIDE_LINES)
    if not OSM_WIDE_POLYS.exists():
        po = pyogrio.read_dataframe(A.PBF, layer="multipolygons", bbox=box(OSM_WIDE_HALF_M),
                                    where="leisure IS NOT NULL OR landuse IS NOT NULL OR \"natural\" IS NOT NULL",
                                    columns=["building", "leisure", "landuse", "natural"]).to_crs(32188)
        po = kinds(po)
        po[po.kind != "building"].to_parquet(OSM_WIDE_POLYS)
    ln = gpd.read_parquet(OSM_WIDE_LINES)
    bd = gpd.read_parquet(OSM_POLYS); bd = bd[bd.kind == "building"]
    po = pd.concat([gpd.read_parquet(OSM_WIDE_POLYS), bd], ignore_index=True)
    if verbose:
        print(f"OpenStreetMap: {len(ln):,} road and railway lines in a box of {2*OSM_WIDE_HALF_M/1000:g} km "
              f"({int(ln.name.notna().sum()):,} named); polygons: " +
              ", ".join(f"{k} {v:,}" for k, v in po.kind.value_counts().items()) +
              f" (buildings in a box of {2*OSM_HALF_M/1000:g} km)")
    def turned(g):      # geometry in turned metres
        return shapely.transform(g, lambda xy: A.rot(xy, c.centre))
    ln = ln.assign(geometry=[turned(g) for g in ln.geometry.values]).reset_index(drop=True)
    po = po.assign(geometry=[turned(g) for g in po.geometry.values]).reset_index(drop=True)
    return SimpleNamespace(lines=ln, polys=po, lb=shapely.bounds(ln.geometry.values),
                           pb=shapely.bounds(po.geometry.values), patches={})


def _inview(b, xlim, ylim):
    return np.flatnonzero((b[:, 2] >= xlim[0]) & (b[:, 0] <= xlim[1]) & (b[:, 3] >= ylim[0]) & (b[:, 1] <= ylim[1]))


def _patch(geom, **kw):
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath
    verts, codes = [], []
    for p in shapely.get_parts(geom):
        if p.geom_type != "Polygon":
            continue
        for ring in [p.exterior, *p.interiors]:
            xy = np.asarray(ring.coords)[:, :2]
            verts.append(xy)
            codes.append(np.r_[MPath.MOVETO, np.full(len(xy) - 2, MPath.LINETO), MPath.CLOSEPOLY])
    return PathPatch(MPath(np.vstack(verts), np.concatenate(codes)), **kw) if verts else None


def draw_map(ax, osm, xlim, ylim, alpha=1.0):
    """The detailed map in light greys: parks pale green-grey, water white, buildings a shade darker than the
    land, roads white with a thin grey casing (wider for the main ones), railways a thin dashed grey line."""
    scale = (3399.0 / A.W) / ((xlim[1] - xlim[0]) / A.W)       # road widths follow the zoom (1 at the 3.4 km view)
    if alpha <= 0.004:
        return
    import copy
    w = xlim[1] - xlim[0]
    b_alpha = alpha * float(np.clip(np.log(BUILDINGS_BELOW_M / w) / np.log(2.0), 0.0, 1.0))   # full below 6 km
    k = _inview(osm.pb, xlim, ylim)
    kind_k = osm.polys.kind.values[k]
    for kind, colour, z, al in (("park", "#dde5d8", 1.2, alpha), ("water", "#ffffff", 1.3, alpha),
                                ("building", "#d4d4d4", 1.4, b_alpha)):
        if al <= 0.004:
            continue
        ps = []
        for i in k[kind_k == kind]:
            if i not in osm.patches:
                osm.patches[i] = _patch(osm.polys.geometry.values[i])
            if osm.patches[i] is not None:
                ps.append(copy.copy(osm.patches[i]))
        if ps:
            ax.add_collection(PatchCollection(ps, facecolor=colour, edgecolor="none", alpha=al, zorder=z))
    j = _inview(osm.lb, xlim, ylim)
    ln = osm.lines.iloc[j]
    def segs(sub):
        out = []
        for g in sub.geometry.values:
            for part in shapely.get_parts(g):
                out.append(np.asarray(part.coords)[:, :2])
        return out
    rail = ln[ln.railway.notna() & ln.highway.isna()]
    if len(rail):
        ax.add_collection(LineCollection(segs(rail), colors="#9a9a9a", linewidths=0.9, linestyles=(0, (6, 3)),
                                         alpha=alpha, zorder=1.5))
    order = sorted(set(ln.highway.dropna()), key=lambda h: ROAD_PX.get(h, 0))
    for casing in (True, False):
        for h in order:
            sub = ln[ln.highway == h]
            px = ROAD_PX[h] * max(0.25, min(1.0, scale))
            ax.add_collection(LineCollection(segs(sub), colors="#a8a8a8" if casing else "#ffffff",
                                             linewidths=(px + (1.6 if casing else 0)) * 72 / A.DPI, alpha=alpha,
                                             capstyle="round", joinstyle="round", zorder=1.6 if casing else 1.7))


def main_street_names(osm, xlim, ylim, most=12):
    """The names of the main streets in view, chosen by road class, then by length in view; for each: the text,
    a point on its longest piece in view and the direction there."""
    view = shapely.box(xlim[0], ylim[0], xlim[1], ylim[1])
    inner = shapely.box(xlim[0] + 0.04 * (xlim[1] - xlim[0]), ylim[0] + 0.10 * (ylim[1] - ylim[0]),
                        xlim[1] - 0.04 * (xlim[1] - xlim[0]), ylim[1] - 0.10 * (ylim[1] - ylim[0]))
    ln = osm.lines.iloc[_inview(osm.lb, xlim, ylim)]
    ln = ln[ln.name.notna() & ln.highway.isin(list(NAME_RANK))]
    rows = {}
    for name, h, g in zip(ln.name, ln.highway, ln.geometry.values):
        cut = g.intersection(view)
        if cut.is_empty:
            continue
        r = rows.setdefault(name, dict(rank=9, length=0.0, pieces=[]))
        r["rank"] = min(r["rank"], NAME_RANK[h]); r["length"] += cut.length
        r["pieces"].append(g.intersection(inner))
    out = []
    for name, r in sorted(rows.items(), key=lambda kv: (kv[1]["rank"], -kv[1]["length"]))[:most]:
        merged = shapely.line_merge(shapely.union_all([p for p in r["pieces"] if not p.is_empty])) if any(
            not p.is_empty for p in r["pieces"]) else None
        if merged is None or merged.is_empty:
            continue
        piece = max((p for p in shapely.get_parts(merged) if p.geom_type == "LineString"), key=lambda p: p.length,
                    default=None)
        if piece is None or piece.length < 150:
            continue
        a, m, b = (piece.interpolate(f, normalized=True) for f in (0.42, 0.5, 0.58))
        ang = np.degrees(np.arctan2(b.y - a.y, b.x - a.x))
        ang = ang - 180 if ang > 90 else ang + 180 if ang <= -90 else ang
        out.append(dict(name=name, x=m.x, y=m.y, angle=float(ang), rank=r["rank"], length_m=int(r["length"])))
    return out


NAME_PX, NAME_EVERY_M, NAMES_BELOW_M = 17, 2500.0, 8000.0


def _label_box(x, y, angle, name, m, pad=1.0):
    """The label's box in turned metres at m metres a pixel (the text is of constant size on the screen)."""
    hl, hh = 0.5 * 0.62 * NAME_PX * len(name) * m * pad, 0.5 * 1.5 * NAME_PX * m * pad
    return shapely.affinity.rotate(shapely.box(x - hl, y - hh, x + hl, y + hh), angle, origin=(x, y))


def strip_names(osm, strip, m, keep_clear=()):
    """Names of the main streets placed ONCE, in map coordinates, for the whole strip the close view covers (the
    hold and the pan), so that no name moves or changes from frame to frame. Streets of the motorway to tertiary
    classes with a name; a label about every 2.5 km along each street's run in the strip; taken in order of road
    class, then length in the strip; a label that would overlap one already placed, or one of the keep_clear boxes
    (the borough line's), is tried at four nearby places along its street, then dropped."""
    import shapely.affinity
    xa, ya, xb, yb = strip
    area = shapely.box(xa, ya, xb, yb)
    ln = osm.lines.iloc[_inview(osm.lb, (xa, xb), (ya, yb))]
    ln = ln[ln.name.notna() & ln.highway.isin(list(NAME_RANK))]
    rows = {}
    for name, h, g in zip(ln.name, ln.highway, ln.geometry.values):
        cut = g.intersection(area)
        if cut.is_empty:
            continue
        r = rows.setdefault(name, dict(rank=9, length=0.0, pieces=[]))
        r["rank"] = min(r["rank"], NAME_RANK[h]); r["length"] += cut.length; r["pieces"].append(cut)
    placed, boxes, dropped = [], [shapely.box(*b) for b in keep_clear], []
    for name, r in sorted(rows.items(), key=lambda kv: (kv[1]["rank"], -kv[1]["length"], kv[0])):
        merged = shapely.line_merge(shapely.union_all(r["pieces"]))
        for piece in sorted((p for p in shapely.get_parts(merged) if p.geom_type == "LineString"),
                            key=lambda p: -p.length):
            need = 0.62 * NAME_PX * len(name) * m * 1.15
            if piece.length < need:
                continue
            n_lab = max(1, int(round(piece.length / NAME_EVERY_M)))
            for i in range(n_lab):
                ok = False
                for off in (0.0, -0.2, 0.2, -0.35, 0.35):
                    f = float(np.clip((i + 0.5 + off) / n_lab, 0.0, 1.0))
                    d = f * piece.length
                    d = float(np.clip(d, need / 2, piece.length - need / 2))
                    p0, pm, p1 = (piece.interpolate(q) for q in (d - need / 2, d, d + need / 2))
                    ang = np.degrees(np.arctan2(p1.y - p0.y, p1.x - p0.x))
                    ang = ang - 180 if ang > 90 else ang + 180 if ang <= -90 else ang
                    box = _label_box(pm.x, pm.y, ang, name, m, pad=1.12)
                    if not area.contains(box) or any(box.intersects(b) for b in boxes):
                        continue
                    placed.append(dict(name=name, x=pm.x, y=pm.y, angle=float(ang), rank=r["rank"]))
                    boxes.append(box); ok = True
                    break
                if not ok:
                    dropped.append(name)
    return placed, dropped


def draw_names(ax, names, size_px=NAME_PX, alpha=1.0, avoid=None, m=None):
    """avoid: boxes in turned metres (the scale bar's ground) under which no name is drawn in this frame."""
    xl, yl = ax.get_xlim(), ax.get_ylim()
    for n in names:
        if not (xl[0] - 600 <= n["x"] <= xl[1] + 600 and yl[0] - 600 <= n["y"] <= yl[1] + 600):
            continue
        if avoid and m and any(_label_box(n["x"], n["y"], n["angle"], n["name"], m, pad=1.1).intersects(b) for b in avoid):
            continue
        ax.text(n["x"], n["y"], n["name"], rotation=n["angle"], rotation_mode="anchor", ha="center", va="center",
                fontsize=size_px * 72 / A.DPI, color="#222222", zorder=6, clip_on=True, alpha=alpha, gid="mapname",
                path_effects=[patheffects.withStroke(linewidth=3.5, foreground="white", alpha=alpha)])


def warp(arr, x0, y0, px, c, xlim, ylim, nodata=None, ss=3):
    """A north-up raster (upper-left corner x0, y0, pixel px metres) resampled into the turned view by area
    averaging: reduced with a box filter to a third of the frame's pixel, turned with a bicubic affine at three
    times the frame's resolution, then averaged 3 x 3. Returns (values 0..255 float, coverage 0..1), 640 x 1920."""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    w_px, h_px = A.MAP["width"], A.MAP["height"]
    m = (xlim[1] - xlim[0]) / w_px
    corners = B.unrot(np.array([[xlim[0], ylim[0]], [xlim[1], ylim[0]], [xlim[1], ylim[1]], [xlim[0], ylim[1]]]), c.centre)
    c0 = int(max(0, np.floor((corners[:, 0].min() - x0) / px) - 4)); c1 = int(min(arr.shape[1], np.ceil((corners[:, 0].max() - x0) / px) + 4))
    r0 = int(max(0, np.floor((y0 - corners[:, 1].max()) / px) - 4)); r1 = int(min(arr.shape[0], np.ceil((y0 - corners[:, 1].min()) / px) + 4))
    if c1 <= c0 or r1 <= r0:
        return np.zeros((h_px, w_px)), np.zeros((h_px, w_px))
    f = max(1, int(np.floor(m / ss / px)))                       # reduction factor before the turn
    sub = arr[r0:r1, c0:c1]
    ok = np.ones(sub.shape, np.float32) if nodata is None else (sub != nodata).astype(np.float32)
    val = Image.fromarray(sub.astype(np.float32) * ok, mode="F").reduce(f)
    cov = Image.fromarray(ok, mode="F").reduce(f)
    W2, H2 = w_px * ss, h_px * ss
    def src(u, v):                                               # output (supersampled) pixel -> reduced source pixel
        t = np.array([[xlim[0] + (u + 0.5) * m / ss, ylim[1] - (v + 0.5) * m / ss]])
        X, Y = B.unrot(t, c.centre)[0]
        return ((X - x0) / px - c0) / f - 0.5, ((y0 - Y) / px - r0) / f - 0.5
    (a0, b0), (a1, b1), (a2, b2) = src(0, 0), src(1, 0), src(0, 1)
    coef = (a1 - a0, a2 - a0, a0, b1 - b0, b2 - b0, b0)
    val = np.asarray(val.transform((W2, H2), Image.AFFINE, coef, resample=Image.BICUBIC, fillcolor=0).reduce(ss))
    cov = np.asarray(cov.transform((W2, H2), Image.AFFINE, coef, resample=Image.BICUBIC, fillcolor=0).reduce(ss))
    cov = np.clip(cov, 0, 1)
    return np.where(cov > 1e-3, val / np.maximum(cov, 1e-3), 0.0), cov
