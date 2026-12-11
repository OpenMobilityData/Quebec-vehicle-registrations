#!/usr/bin/env python
"""Builder S, ROUND TWO stills of the region video (region/PROTOCOL_region_video.md, section 10, the owner's five
rulings). PROPOSALS; no video is rendered. Dots: dots_region_r2.parquet.

Changes from render_region_stills.py:
  - a TALLER MAP BOX: the two label paragraphs are off the frame (they go to the opening and closing cards); the
    map box runs from under the header (y 132) to just above the strip (y 886): 1920 x 754 px;
  - wide frame: opacity floors 0.02, 0.03, 0.04; year ends 1930, 1958, 1975, 2000, 2024; 1910 and 1945 at 0.03;
  - close views: 18 km wide, dots opaque at a radius of 1.0 px; land OUTSIDE the 82 tinted and hatched, labelled
    « outside the territory (no dots drawn) »; Autoroute 15 emphasized; five views along the motorway's own line
    (smoothed) from Mirabel's limit with Saint-Jérôme to the junction with Autoroute 40.
Run: python region/video/render_region_stills_r2.py [--only=wide|close]
"""
import copy
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_region_stills as R1            # round one's module: texts, load helpers (it puts laval/video on the path)
import render_stills as A
import underlay as U

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import FancyArrowPatch, Rectangle
from scipy.ndimage import gaussian_filter1d

CACHE = R1.CACHE
OUT = R1.OUT / "round2"
W, H, DPI = A.W, A.H, A.DPI
MAP = A.MAP                                   # the shared dict: A.dot_cover reads it
MAP_TOP, MAP_BOTTOM = 132, 886
MAP["top"], MAP["height"] = MAP_TOP, MAP_BOTTOM - MAP_TOP
ASPECT = MAP["width"] / MAP["height"]
INK, GREY, DOT_COLOUR, RUST, TEAL, A15_COLOUR = R1.INK, R1.GREY, R1.DOT_COLOUR, R1.RUST, R1.TEAL, R1.A15_COLOUR
FLOORS = [0.02, 0.03, 0.04]
WIDE_YEARS = [1930, 1958, 1975, 2000, 2024]
EARLY = [1910, 1945]
RADIUS, ALT_RADIUS = 1.0, 0.7
CLOSE_W = 18_000.0
CLOSE_RADIUS = 1.0
OUTSIDE_LABEL = "outside the territory (no dots drawn)"
OUTSIDE_TINT, OUTSIDE_HATCH = "#f4ecdc", "#d8c9a6"
SMOOTH_SIGMA_M, STEP_M = 1500.0, 100.0
START = (45.75333, -74.01504)
END = (45.5258, -73.6522)


def load():
    c = R1.load.__globals__["SimpleNamespace"]()
    T = pd.read_csv(R1.REG / "values" / "region_values_by_year.csv").set_index("year")
    c.T = T
    c.chk = pd.read_csv(HERE / "dots_by_year_check_region_r2.csv").set_index("year")
    assert (c.chk.living_total == T.total).all()
    dots = pd.read_parquet(CACHE / "dots_region_r2.parquet")
    island = gpd.read_parquet(R1.CACHE0 / "land_32188.parquet")[["muni", "geometry"]]
    laval = gpd.read_parquet(R1.CACHE0 / "two_islands" / "land_laval_32188.parquet")[["muni", "geometry"]]
    ring = gpd.read_parquet(CACHE / "land_ring_32188.parquet")[["muni", "geometry"]]   # drawn land: large water only (as the islands' layers)
    c.land = pd.concat([island, laval, ring], ignore_index=True)
    c.centre = np.array(shapely.get_coordinates(shapely.union_all(island.geometry.values).centroid)[0])
    csd = gpd.read_parquet(CACHE / "csd_82_32188.parquet")
    c.union82 = shapely.union_all(csd.geometry.values)
    c.outline = R1.turned(c.union82, c.centre)
    c.bounds = tuple(shapely.bounds(c.outline))
    c.dxy = A.rot(dots[["x", "y"]].to_numpy(dtype=np.float64), c.centre)
    c.birth = dots.birth.to_numpy(); c.death = dots.death.to_numpy()
    c.pool = dots.pool.astype(str).to_numpy()
    a15 = gpd.read_parquet(CACHE / "a15_32188.parquet")
    c.a15_real = shapely.line_merge(shapely.union_all(a15.geometry.values))
    c.a15 = R1.turned(c.a15_real, c.centre)
    c.yrs = T.index.to_numpy(); c.vals = T.total.to_numpy(); c.st = T.status_shown.to_numpy()
    c._land_cache = {}
    return c


def full_view(c):
    x0, y0, x1, y1 = c.bounds
    m = max((x1 - x0) / (MAP["width"] - 24), (y1 - y0) / (MAP["height"] - 24))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ((cx - MAP["width"] / 2 * m, cx + MAP["width"] / 2 * m), (cy - MAP["height"] / 2 * m, cy + MAP["height"] / 2 * m), m)


def draw_frame(c, year, n_shown, xlim, ylim, right_lines, layer, out, credit, wide, underlay=None, extra=None, a15_label=None):
    m = (xlim[1] - xlim[0]) / MAP["width"]
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor="white")
    figtexts = []

    def put(x, y, text, size, **kw):
        kw.setdefault("color", INK); kw.setdefault("va", "top")
        a_ = fig.text(x / W, 1 - y / H, text, fontsize=size * 72 / DPI, **kw)
        figtexts.append(a_)
        return a_

    ax = fig.add_axes([0, 1 - MAP_BOTTOM / H, 1, MAP["height"] / H])
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect("equal"); ax.axis("off")
    tol = round(min(40.0, m / 3), 1)
    if tol not in c._land_cache:
        c._land_cache[tol] = [A.geom_patch(g, c.centre) for g in c.land.geometry.simplify(tol).values]
    ax.add_collection(PatchCollection([copy.copy(p) for p in c._land_cache[tol]], facecolor="#eeeeee",
                                      edgecolor="#a6a6a6", linewidth=0.45 if wide else 0.6, zorder=1))
    if underlay is not None:
        underlay(ax, xlim, ylim)
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    ax.add_collection(LineCollection(R1.lines_of(shapely.boundary(c.outline.simplify(tol))) or [], colors="#6a6a6a",
                                     linewidths=0.9 if wide else 1.3, zorder=2))
    if not wide:  # Autoroute 15, emphasized, under the dots
        ax.add_collection(LineCollection(R1.lines_of(c.a15), colors=A15_COLOUR, linewidths=2.6, alpha=0.85, zorder=2.5,
                                         capstyle="round"))
    ax.imshow(layer, extent=(xlim[0], xlim[1], ylim[0], ylim[1]), interpolation="nearest", zorder=3, aspect="auto")
    ax.set_xlim(xlim); ax.set_ylim(ylim)
    if wide:
        ax.add_collection(LineCollection(R1.lines_of(c.a15.simplify(m / 2)), colors=A15_COLOUR, linewidths=1.1, zorder=4))
    if a15_label is not None:
        lx, ly, ha = a15_label
        ax.text(lx, ly, "A-15", fontsize=16 * 72 / DPI, color=A15_COLOUR, ha=ha, va="center", weight="bold", zorder=7,
                path_effects=[patheffects.withStroke(linewidth=3, foreground="white")])
    th = np.radians(A.ROT_DEG)
    bar = A.nice_bar(xlim[1] - xlim[0])
    hpx = MAP["height"]
    if not wide:
        px0, py0, pw, ph = 1880 - bar / m - 14, hpx - 66, bar / m + 28, 50
        ax.add_patch(Rectangle((xlim[0] + px0 * m, ylim[1] - (py0 + ph) * m), pw * m, ph * m, facecolor="white",
                               edgecolor="none", zorder=5.5))
    sx, sy = xlim[0] + (1880 - bar / m) * m, ylim[1] - (hpx - 30) * m
    ax.plot([sx, sx + bar], [sy, sy], color=GREY, lw=1.6, solid_capstyle="butt", zorder=6)
    ax.text(sx + bar / 2, sy + 9 * m, f"{bar/1000:g} km", fontsize=15 * 72 / DPI, color=GREY, ha="center", va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=1.5), zorder=6)
    hx, hy, hl = 1215.0, 128.0, 30.0
    fig.add_artist(FancyArrowPatch((hx / W, 1 - hy / H), ((hx + hl * np.sin(th)) / W, 1 - (hy - hl * np.cos(th)) / H),
                                   transform=fig.transFigure, arrowstyle="-|>", mutation_scale=11, color=GREY, lw=1.4))
    fig.text((hx + (hl + 13) * np.sin(th)) / W, 1 - (hy - (hl + 13) * np.cos(th)) / H, "N", fontsize=15 * 72 / DPI,
             color=GREY, ha="center", va="center")
    r = fig.canvas.get_renderer()
    put(28, 14, str(year), 96, weight="bold")
    a = put(322, 22, f"{n_shown:,}", 54, weight="bold")
    put(a.get_window_extent(r).x1 + 16, 52, R1.CAPTION, 21)
    stxt, scol = R1.STATUS[c.T.status_shown[year]]
    put(324, 92, stxt, 22, color=scol)
    put(W - 28, 16, right_lines[0], 20, ha="right", weight="bold")
    for i, line in enumerate(right_lines[1:]):
        put(W - 28, 96 + 26 * i, line, 18, ha="right", color=GREY)
    head = list(figtexts)
    if extra is not None:
        extra(ax, fig)

    sax = fig.add_axes([112 / W, 1 - 1012 / H, (W - 142) / W, 112 / H])
    seg = {"s": [], "l": [], "d": []}
    code = {"published count": "s", "estimate from published counts of a larger area": "l", "interpolated value": "d"}
    for i in range(len(c.yrs) - 1):
        a_, b_ = code[c.st[i]], code[c.st[i + 1]]
        k = "d" if "d" in (a_, b_) else "l" if "l" in (a_, b_) else "s"
        seg[k].append([(c.yrs[i], c.vals[i]), (c.yrs[i + 1], c.vals[i + 1])])
    sax.add_collection(LineCollection(seg["s"], colors=DOT_COLOUR, linewidths=2.0))
    sax.add_collection(LineCollection(seg["l"], colors=TEAL, linewidths=1.6, linestyles=(0, (7, 2.5))))
    sax.add_collection(LineCollection(seg["d"], colors=RUST, linewidths=1.4, linestyles=(0, (2, 2))))
    iso = [i for i in range(len(c.yrs)) if c.st[i] == "published count"]
    sax.plot(c.yrs[iso], c.vals[iso], ".", ms=3.5, color=DOT_COLOUR)
    sax.plot([year, year], [0, n_shown], color=INK, lw=1.0)
    sax.plot([year], [n_shown], "o", ms=9, mfc="white", mec=INK, mew=1.8, zorder=5)
    sax.set_xlim(1897, 2027); sax.set_ylim(0, R1.STRIP_YMAX)
    sax.set_xticks(range(1900, 2021, 10))
    sax.set_yticks([0, 1_000_000, 2_000_000]); sax.set_yticklabels(["0", "1,000,000", "2,000,000"])
    sax.tick_params(labelsize=15 * 72 / DPI, colors=GREY, length=3)
    for sp_ in ("top", "right"):
        sax.spines[sp_].set_visible(False)
    for sp_ in ("left", "bottom"):
        sax.spines[sp_].set_color("#999999")
    leg = [sax.text(1900, R1.STRIP_YMAX * (0.97 - 0.21 * i), txt, fontsize=15 * 72 / DPI, color=col, va="top")
           for i, (txt, col) in enumerate(R1.LEGEND)]
    assert c.vals[c.yrs <= 1962].max() < R1.STRIP_YMAX * 0.33, "the curve reaches the legend"

    sg_ = put(28, 1050, R1.SIGNATURE, 16, weight="bold")
    s1_ = put(W - 28, 1040, R1.SOURCE, 15, ha="right", color=GREY)
    s2_ = put(W - 28, 1059, credit, 15, ha="right", color=GREY)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    assert min(s1_.get_window_extent(r).x0, s2_.get_window_extent(r).x0) >= sg_.get_window_extent(r).x1 + 12
    # no figure text (header, signature, sources) nor the strip's texts in the map box; none on another
    allt = [(a_.get_text()[:30], a_.get_window_extent(r)) for a_ in figtexts + leg + list(sax.get_xticklabels()) + list(sax.get_yticklabels()) if a_.get_text()]
    for n1, e1 in allt:
        top, bot = H - e1.y1, H - e1.y0
        assert bot <= MAP_TOP + 1 or top >= MAP_BOTTOM - 1, ("a text overlaps the map box", n1, top, bot)
        assert e1.x0 >= 0 and e1.x1 <= W and e1.y0 >= 0 and e1.y1 <= H, ("a text leaves the frame", n1)
    for i_, (n1, e1) in enumerate(allt):
        for n2, e2 in allt[i_ + 1:]:
            assert e1.x1 + 4 <= e2.x0 or e2.x1 + 4 <= e1.x0 or e1.y1 <= e2.y0 or e2.y1 <= e1.y0, ("texts overlap", n1, n2)
    for n1, e1 in [(a_.get_text()[:30], a_.get_window_extent(r)) for a_ in head]:
        assert not (e1.x1 > 1203 and e1.x0 < 1262 and H - e1.y0 > 84), ("header text on the north arrow", n1)
    for a_ in fig.findobj(matplotlib.text.Text):
        if a_.get_text().strip() and a_.get_visible() and a_.get_gid() != "mapname":
            assert a_.get_fontsize() * DPI / 72 >= 15 - 1e-6, a_.get_text()[:40]
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)


def alive_at(c, year):
    t = year + 1.0
    alive = (c.birth <= t) & (c.death > t)
    n = int(c.T.total[year])
    assert int(alive.sum()) == n == int(c.chk.living_total[year])
    return alive, n


def wide_stills(c):
    xlim, ylim, m = full_view(c)
    x0, y0, x1, y1 = c.bounds
    wkm = (xlim[1] - xlim[0]) / 1000
    print(f"frame W, round two: map box {MAP['width']} x {MAP['height']} px (y {MAP_TOP} to {MAP_BOTTOM}); {m:.1f} m a pixel (round one 122.7); "
          f"view {wkm:.1f} x {(ylim[1]-ylim[0])/1000:.1f} km; the 82's outline {(x1-x0)/m:.0f} x {(y1-y0)/m:.0f} px; scale bar {A.nice_bar(xlim[1]-xlim[0])/1000:g} km")
    right = [R1.SCALE_TEXT, f"the view is {wkm:.0f} km wide"]
    p = gpd.GeoSeries(gpd.points_from_xy([START[1]], [START[0]]), crs=4326).to_crs(32188).iloc[0]
    lab = A.rot(np.array([[p.x, p.y]]), c.centre)[0]
    a15_label = (lab[0] - 9 * m, lab[1], "right")
    yy, xx = np.mgrid[0:MAP["height"], 0:MAP["width"]]
    real = R1.unrot(np.column_stack([xlim[0] + (xx.ravel() + 0.5) * m, ylim[1] - (yy.ravel() + 0.5) * m]), c.centre)
    allland = shapely.union_all(c.land.geometry.simplify(20).values); shapely.prepare(allland)
    land_px = shapely.contains_xy(allland, real[:, 0], real[:, 1]).reshape(MAP["height"], MAP["width"])
    jobs = [(y, fl, RADIUS) for y in WIDE_YEARS for fl in FLOORS] + [(2024, fl, ALT_RADIUS) for fl in FLOORS] + [(y, 0.03, RADIUS) for y in EARLY]
    rows = []
    for year, fl, rad in jobs:
        alive, n = alive_at(c, year)
        cover = A.dot_cover(c, alive, xlim, ylim, rad)
        a = R1.opacity_for(n, fl)
        layer = A.dot_layer(cover, a, edge="linear")
        f = OUT / (f"W2_{year}_floor{fl:.2f}" + ("" if rad == RADIUS else f"_radius{rad:.1f}") + ".png")
        draw_frame(c, year, n, xlim, ylim, right, layer, f, R1.CREDIT, wide=True, a15_label=a15_label)
        op = layer[..., 3]; carry = cover >= 1.0
        rows.append(dict(file=f.name, year=year, number=n, floor=fl, radius_px=rad, opacity=round(a, 4), status=c.T.status_shown[year],
                         land_pixels=int(land_px.sum()),
                         land_pixels_opacity_above_010_pct=round(100 * float((op[land_px] > 0.10).mean()), 1),
                         land_pixels_opacity_above_050_pct=round(100 * float((op[land_px] > 0.5).mean()), 1),
                         land_pixels_opacity_above_095_pct=round(100 * float((op[land_px] > 0.95).mean()), 1),
                         lone_dot_opacity=round(float(min(1.0, a * A.disc_kernel(rad).max())), 3),
                         dots_on_a_pixel_median=round(float(np.median(cover[carry])), 1) if carry.any() else 0.0,
                         dots_on_a_pixel_max=round(float(cover.max()), 0)))
        print("  " + "; ".join(f"{k}: {v}" for k, v in rows[-1].items()))
    pd.DataFrame(rows).to_csv(HERE / "stills_r2_wide_opacity_check.csv", index=False)
    R1.OUT = OUT
    R1.sheet([f"W2_{y}_floor{fl:.2f}.png" for fl in FLOORS for y in WIDE_YEARS], 5, "contact_sheet_wide_fifteen.png",
             "Frame W, round two: rows = floors 0.02, 0.03, 0.04; columns = 1930, 1958, 1975, 2000, 2024 (proposals)")


def motorway_path(c):
    """One line along Autoroute 15 from the start point to the end point: the motorway's ways (both carriageways)
    are sampled every 20 m; each sample is given its distance along the straight axis from start to end; the
    samples are averaged in bins of 100 m of that distance (so the two carriageways give one centre line; the road
    never turns back along the axis here, checked by the spread within a bin); that centre line is then smoothed
    with a Gaussian moving average (standard deviation 1.5 km) and its ends pinned on the two given points."""
    p = gpd.GeoSeries(gpd.points_from_xy([START[1], END[1]], [START[0], END[0]]), crs=4326).to_crs(32188)
    ps, pe = np.array([p.iloc[0].x, p.iloc[0].y]), np.array([p.iloc[1].x, p.iloc[1].y])
    pieces = [g for g in shapely.get_parts(c.a15_real) if g.geom_type == "LineString"]
    sam = np.vstack([np.array([np.asarray(g.interpolate(d).coords[0])[:2] for d in np.arange(0, g.length, 20.0)]) for g in pieces if g.length > 20])
    ax_ = (pe - ps) / np.hypot(*(pe - ps)); L = float(np.hypot(*(pe - ps)))
    t = (sam - ps) @ ax_
    lat = (sam - ps) @ np.array([-ax_[1], ax_[0]])
    ok = (t >= 0) & (t <= L)
    nb = int(np.ceil(L / STEP_M))
    k = np.minimum((t[ok] / STEP_M).astype(int), nb - 1)
    cnt = np.bincount(k, minlength=nb)
    mlat = np.bincount(k, weights=lat[ok], minlength=nb) / np.maximum(cnt, 1)
    spread = np.sqrt(np.maximum(np.bincount(k, weights=lat[ok] ** 2, minlength=nb) / np.maximum(cnt, 1) - mlat ** 2, 0))
    tc = (np.arange(nb) + 0.5) * STEP_M
    mlat = np.interp(tc, tc[cnt > 0], mlat[cnt > 0])
    raw = ps + np.outer(tc, ax_) + np.outer(mlat, np.array([-ax_[1], ax_[0]]))
    raw = np.vstack([ps, raw, pe])
    rawl = shapely.LineString(raw)
    n = int(np.ceil(rawl.length / STEP_M)) + 1
    pts = np.array([np.asarray(rawl.interpolate(f, normalized=True).coords[0]) for f in np.linspace(0, 1, n)])
    sm = np.column_stack([gaussian_filter1d(pts[:, j], SMOOTH_SIGMA_M / STEP_M, mode="nearest") for j in (0, 1)])
    sm[0], sm[-1] = ps, pe
    smooth = shapely.LineString(sm)
    dev = shapely.distance(shapely.points(pts), smooth)
    d0 = min(g.distance(shapely.Point(ps)) for g in pieces); d1 = min(g.distance(shapely.Point(pe)) for g in pieces)
    print(f"Autoroute 15, start to end: {len(pieces)} merged pieces; the start point is {d0:.0f} m and the end point {d1:.0f} m from "
          f"the motorway's ways; straight line {L/1000:.2f} km; centre line of the two carriageways (bins of {STEP_M:g} m along the "
          f"straight axis; bins with no sample {int((cnt == 0).sum())}; largest spread of the samples across a bin {spread.max():.0f} m) "
          f"{rawl.length/1000:.2f} km (builder G: 40.1 km, half the sum of both carriageways); smoothed (Gaussian moving average, "
          f"standard deviation {SMOOTH_SIGMA_M/1000:g} km, ends pinned) {smooth.length/1000:.2f} km = THE PATH USED; the centre line lies "
          f"at most {dev.max():.0f} m from the smoothed path (median {np.median(dev):.0f} m)")
    return smooth


def outside_patches(c, xlim, ylim, water_t):
    view = shapely.box(xlim[0], ylim[0], xlim[1], ylim[1])
    out = view.difference(c.outline)
    if out.is_empty:
        return [], out
    idx = water_t.tree.query(out, predicate="intersects")
    if len(idx):
        out = out.difference(shapely.union_all(water_t.geoms[idx]))
    parts = [g for g in shapely.get_parts(out) if g.geom_type == "Polygon" and g.area > 0]
    return parts, out


def close_stills(c):
    w_full = full_view(c)[0][1] - full_view(c)[0][0]
    alive, n = alive_at(c, 2025)
    path = motorway_path(c)
    fr = [0.0, 0.25, 0.5, 0.75, 1.0]
    tags = ["1_start_mirabel_limit", "2_quarter", "3_half", "4_three_quarters", "5_end_a40"]
    cen_real = np.array([np.asarray(path.interpolate(f, normalized=True).coords[0]) for f in fr])
    ll = gpd.GeoSeries(gpd.points_from_xy(cen_real[:, 0], cen_real[:, 1]), crs=32188).to_crs(4326)
    cens = A.rot(cen_real, c.centre)
    h = CLOSE_W / ASPECT
    m = CLOSE_W / MAP["width"]
    views, boxes = [], []
    for ct in cens:
        xlim, ylim = (ct[0] - CLOSE_W / 2, ct[0] + CLOSE_W / 2), (ct[1] - h / 2, ct[1] + h / 2)
        views.append((xlim, ylim))
        cr = R1.unrot(np.array([[xlim[0], ylim[0]], [xlim[1], ylim[0]], [xlim[1], ylim[1]], [xlim[0], ylim[1]]]), c.centre)
        boxes.append((cr[:, 0].min() - 300, cr[:, 1].min() - 300, cr[:, 0].max() + 300, cr[:, 1].max() + 300))
    t = time.time()
    osm = R1.load_osm(c, boxes)
    wa = gpd.read_parquet(CACHE / "osm_region_water_all_32188.parquet")
    need = shapely.union_all([shapely.box(*b) for b in boxes])
    wg = np.array([R1.turned(g, c.centre) for g in wa.geometry.values[wa.intersects(need).to_numpy()]], dtype=object)
    water_t = SimpleNamespace(geoms=wg, tree=shapely.STRtree(wg))
    print(f"detailed map for the five views: {len(osm.lines):,} lines, " + ", ".join(f"{k} {v:,}" for k, v in osm.polys.kind.value_counts().items()) + f" ({time.time()-t:.0f} s)")
    U.BUILDINGS_BELOW_M = 1e9
    a15t = c.a15
    rows, files = [], []
    for tag, f_, (xlim, ylim), p_ll in zip(tags, fr, views, ll):
        t = time.time()
        inview = alive & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
        bar = A.nice_bar(CLOSE_W)
        bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - (MAP["height"] - 16) * m, xlim[0] + 1894 * m, ylim[1] - (MAP["height"] - 66) * m)
        parts, outside = outside_patches(c, xlim, ylim, water_t)
        # the label: in each outside area large enough to hold it, at the centre of its largest inscribed circle
        lw, lh = 0.60 * 17 * len(OUTSIDE_LABEL) * m, 1.7 * 17 * m
        # candidates on a grid inside each outside area; the box must lie inside the area, clear of the motorway
        # (300 m) and of the scale bar; the candidate farthest from the area's edge first, then others 7 km apart
        # (at most three an area)
        labels, keep = [], [bar_box.bounds]
        road = shapely.buffer(a15t.intersection(shapely.box(xlim[0], ylim[0], xlim[1], ylim[1])), 300.0)
        for g in sorted(parts, key=lambda g: -g.area):
            if g.area < 3 * lw * lh:
                continue
            shapely.prepare(g)
            gb = g.bounds
            gx, gy = np.meshgrid(np.arange(gb[0] + lw / 2, gb[2] - lw / 2, lw / 4), np.arange(gb[1] + lh, gb[3] - lh, lh))
            if gx.size == 0:
                continue
            bx = shapely.box(gx.ravel() - lw / 2 - 40, gy.ravel() - lh / 2 - 40, gx.ravel() + lw / 2 + 40, gy.ravel() + lh / 2 + 40)
            ok = shapely.contains(g, bx) & ~shapely.intersects(bx, road) & ~shapely.intersects(bx, bar_box)
            cand = np.column_stack([gx.ravel(), gy.ravel()])[ok]
            if len(cand) == 0:
                continue
            dedge = shapely.distance(shapely.boundary(g), shapely.points(cand))
            got = []
            for j in np.argsort(-dedge):
                if all(np.hypot(*(cand[j] - q)) >= 7000 for q in got):
                    got.append(cand[j])
                if len(got) == 3:
                    break
            for q in got:
                labels.append((q[0], q[1])); keep.append((q[0] - lw / 2, q[1] - lh / 2, q[0] + lw / 2, q[1] + lh / 2))
        names, dropped = U.strip_names(osm, (xlim[0], ylim[0], xlim[1], ylim[1]), m, keep_clear=keep)
        # the A-15 label: beside the line where it crosses the view, clear of the bar and of the outside labels
        seg = a15t.intersection(shapely.box(xlim[0] + 60 * m, ylim[0] + 60 * m, xlim[1] - 60 * m, ylim[1] - 60 * m))
        longest = max((g for g in shapely.get_parts(seg) if g.geom_type == "LineString"), key=lambda g: g.length)
        for fq in (0.15, 0.3, 0.5, 0.7, 0.85):
            lp = longest.interpolate(fq, normalized=True)
            lbox = shapely.box(lp.x, lp.y - 14 * m, lp.x + 80 * m, lp.y + 14 * m)
            if not any(lbox.intersects(shapely.box(*k_)) for k_ in keep):
                break
        cover = A.dot_cover(c, alive, xlim, ylim, CLOSE_RADIUS)
        layer = A.dot_layer(cover, 1.0)

        def under(ax, xl, yl):
            ps = [pp for pp in (U._patch(g) for g in parts) if pp is not None]
            if ps:
                ax.add_collection(PatchCollection(ps, facecolor=OUTSIDE_TINT, edgecolor=OUTSIDE_HATCH, hatch="///", linewidth=0.0, zorder=1.05))
            U.draw_map(ax, osm, xl, yl, alpha=1.0)

        def extra(ax, fig):
            U.draw_names(ax, names, avoid=[bar_box], m=m)
            for cx, cy in labels:
                ax.text(cx, cy, OUTSIDE_LABEL, fontsize=17 * 72 / DPI, color="#6b5a2a", ha="center", va="center", style="italic", zorder=7,
                        bbox=dict(facecolor=OUTSIDE_TINT, edgecolor="#b9a878", linewidth=0.6, pad=3.0))

        f = OUT / f"close2_{tag}_18km_2025.png"
        draw_frame(c, 2025, n, xlim, ylim, [R1.SCALE_TEXT, f"the view is {CLOSE_W/1000:g} km wide"], layer, f, R1.CREDIT_MAP, wide=False,
                   underlay=under, extra=extra, a15_label=(lp.x + 14 * m, lp.y, "left"))
        pools = {p: int((inview & (c.pool == p)).sum()) for p in "MRLC"}
        view_area = CLOSE_W * h
        rows.append(dict(file=f.name, fraction_of_the_path=f_, centre_lat=round(p_ll.y, 5), centre_lon=round(p_ll.x, 5), width_km=CLOSE_W / 1000,
                         height_km=round(h / 1000, 2), metres_a_pixel=round(m, 2), dots_in_view=int(inview.sum()), montreal_M=pools["M"],
                         rest_of_island_R=pools["R"], laval_L=pools["L"], ring_C=pools["C"],
                         outside_the_82_land_pct_of_view=round(100 * outside.area / view_area, 1), outside_labels=len(labels),
                         map_pixels_covered_pct=round(100 * float((cover >= 0.5).mean()), 1), street_names=len(names), names_dropped=len(dropped)))
        files.append(f.name)
        print("  " + "; ".join(f"{k}: {v}" for k, v in rows[-1].items()) + f" ({time.time()-t:.0f} s)")
    pd.DataFrame(rows).to_csv(HERE / "stills_r2_close_views_check.csv", index=False)
    R1.OUT = OUT
    R1.sheet(files, 1, "contact_sheet_close_five.png", "The pan, end of 2025, 18 km wide: start, 1/4, 1/2, 3/4, end (proposals)")


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    only = next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--only=")), "all")
    c = load()
    if only in ("all", "wide"):
        wide_stills(c)
    if only in ("all", "close"):
        close_stills(c)
    print(f"run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
