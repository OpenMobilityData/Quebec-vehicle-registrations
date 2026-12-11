#!/usr/bin/env python
"""Builder S, step 3: STILLS of the region video (region/PROTOCOL_region_video.md, section 5). PROPOSALS for the
owner to choose from; nothing here is final and NO video is rendered.

The frame follows laval/video/render_stills.py (the two-island video) so that it reads as the same family: header
(year, number, caption, status line), the map box of 1920 x 640 turned 34 degrees clockwise about the centroid of
the island's land (the earlier videos' turn, so turned coordinates are theirs), the label, the strip with the
curve, signature and sources. New here: four pools of dots, the 82 municipalities' land and outline, Autoroute 15
north of Autoroute 40, three statuses and three line styles in the strip.

Wide stills W: one fixed view holding the 82; year ends 1930, 1958, 1975, 2000, 2024; opacity by the earlier rule's
form (1 up to 20,000 vehicles, falling with the logarithm of the number to a FLOOR at the largest total of the
record, 2,577,078) with the floor at 0.12 and at 0.06; dot radius 1.0 px as in the earlier wide views; and one pair
at 2024 with a radius of 0.6 px.
Close stills: end of 2025, dots opaque, radius by the earlier rule (at most 2.0 px), the detailed map of
laval/video/underlay.py under them; centred on Autoroute 15 at Mirabel's limit with Saint-Jérôme and at its
junction with Autoroute 40; 18 km and 9 km wide.

Run: python region/video/render_region_stills.py [--only=wide|close|sheets]
"""
import copy
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REG = HERE.parent
REC = REG.parent
sys.path.insert(0, str(REC / "laval" / "video"))   # the two-island video's modules render_stills and underlay (published, in their ported form, in ../video-cars-in-montreal-and-laval-1899-2025/scripts/)

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import FancyArrowPatch, Rectangle

import render_stills as A          # the two-island module: helpers only (rot, geom_patch, wrap, dot_cover, dot_layer ...)
import underlay as U               # the detailed map of the close view

CACHE0 = Path("VLR_CACHE")  # placeholder VLR_CACHE: the working folder of layers, dots, classes and exits files (coordinates; never in the repository)
CACHE = CACHE0 / "region"
OUT = Path("VLR_OUT/region")   # placeholder VLR_OUT: the folder of outputs (stills, frames, videos)
W, H, DPI, MAP = A.W, A.H, A.DPI, A.MAP
INK, GREY, DOT_COLOUR = A.INK, A.GREY, A.DOT_COLOUR
RUST, TEAL = "#9a3412", "#0f6b6b"
A15_COLOUR = "#d9480f"

N_LOW, N_HIGH = 20_000, 2_577_078
WIDE_YEARS = [1930, 1958, 1975, 2000, 2024]
FLOORS = [0.12, 0.06]
SMALL_RADIUS = 0.6
EXTRA_FLOOR = 0.02
STRIP_YMAX = 2_850_000
CAPTION = "motor vehicles registered in the 82 municipalities of the Communauté métropolitaine de Montréal"
STATUS = {"published count": ("published count", DOT_COLOUR),
          "estimate from published counts of a larger area": ("estimate from published counts of a larger area", TEAL),
          "interpolated value": ("interpolated value (no count found in the sources read)", RUST)}
SCALE_TEXT = "one dot = one vehicle; dots overlap where there are many"
# PROPOSED texts (builder S; not ruled): the two-island label with the region's facts
LABEL_1 = ("Illustration. Each dot is placed at random near the region's buildings (today's), in proportion to "
           "registrations in 2024 (by postal area on the island of Montréal and in Laval, by municipality elsewhere) and "
           "a modelled rate by census area; a registration places a vehicle at its owner's address, not where it is "
           "driven or parked; business vehicles are registered at a head office or a branch.")
LABEL_2 = ("Between published counts the number is an interpolation (a model), not a count. The counts are of several "
           "kinds and are not one series. Outside the island of Montréal and Laval the municipalities themselves are "
           "counted only from 2011: before that their part is an estimate from published counts of a larger area "
           "(counties, regions), or interpolated.")
SIGNATURE = "OpenMobilityData MTL"
SOURCE = A.SOURCE
CREDIT = ("Buildings: Ville de Montréal and Québec (ministère des Affaires municipales et de l'Habitation), assessment "
          "rolls. Base: Ville de Montréal, Statistics Canada; shoreline © OpenStreetMap contributors.")
CREDIT_MAP = CREDIT.replace("shoreline ©", "shoreline and map data ©")
assert "map data © OpenStreetMap contributors" in CREDIT_MAP
LEGEND = [("solid: published count", DOT_COLOUR), ("long dashes: estimate from published counts of a larger area", TEAL),
          ("short dashes: interpolated value, in whole or in part", RUST)]
CLOSE = [("mirabel", "Autoroute 15 at Mirabel's limit with Saint-Jérôme", 45.75333, -74.01504),
         ("a40", "Autoroute 15 at its junction with Autoroute 40", 45.5258, -73.6522)]
CLOSE_WIDTHS = [18_000.0, 9_000.0]


def opacity_for(n, floor):
    f = float(np.clip(np.log(max(n or 1, 1) / N_LOW) / np.log(N_HIGH / N_LOW), 0.0, 1.0))
    return floor ** f


def unrot(xy, c):
    th = np.radians(A.ROT_DEG)
    return np.column_stack([xy[:, 0] * np.cos(th) - xy[:, 1] * np.sin(th),
                            xy[:, 0] * np.sin(th) + xy[:, 1] * np.cos(th)]) + c


def turned(g, centre):
    return shapely.transform(g, lambda xy: A.rot(xy, centre))


def load():
    c = SimpleNamespace()
    T = pd.read_csv(REG / "values" / "region_values_by_year.csv").set_index("year")
    assert list(T.index) == list(range(1899, 2026)) and int(T.total.max()) == N_HIGH
    assert set(T.status_shown) == set(STATUS)
    c.T = T
    c.chk = pd.read_csv(HERE / "dots_by_year_check_region.csv").set_index("year")
    assert (c.chk.living_total == T.total).all()
    dots = pd.read_parquet(CACHE / "dots_region.parquet")
    island = gpd.read_parquet(CACHE0 / "land_32188.parquet")[["muni", "geometry"]]
    laval = gpd.read_parquet(CACHE0 / "two_islands" / "land_laval_32188.parquet")[["muni", "geometry"]]
    ring = gpd.read_parquet(CACHE / "land_ring_32188.parquet")[["muni", "geometry"]]
    assert len(island) == 16 and len(laval) == 1 and len(ring) == 65
    c.land = pd.concat([island, laval, ring], ignore_index=True)
    c.centre = np.array(shapely.get_coordinates(shapely.union_all(island.geometry.values).centroid)[0])
    csd = gpd.read_parquet(CACHE / "csd_82_32188.parquet")
    c.outline = turned(shapely.union_all(csd.geometry.values), c.centre)
    rb = shapely.bounds(c.outline)
    c.bounds = tuple(rb)
    c.dxy = A.rot(dots[["x", "y"]].to_numpy(dtype=np.float64), c.centre)
    c.birth = dots.birth.to_numpy(); c.death = dots.death.to_numpy()
    c.pool = dots.pool.astype(str).to_numpy()
    a15 = gpd.read_parquet(CACHE / "a15_32188.parquet")
    c.a15 = turned(shapely.line_merge(shapely.union_all(a15.geometry.values)), c.centre)
    c.yrs = T.index.to_numpy(); c.vals = T.total.to_numpy(); c.st = T.status_shown.to_numpy()
    c._land_cache = {}
    return c


def alive_at(c, year):
    t = year + 1.0
    alive = (c.birth <= t) & (c.death > t)
    n = int(c.T.total[year])
    assert int(alive.sum()) == n == int(c.chk.living_total[year]), (year, int(alive.sum()), n)
    return alive, n


def full_view(c):
    """One fixed view holding the outline of the 82 with a small margin (at least 12 px on every side)."""
    x0, y0, x1, y1 = c.bounds
    m = max((x1 - x0) / (MAP["width"] - 24), (y1 - y0) / (MAP["height"] - 24))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ((cx - MAP["width"] / 2 * m, cx + MAP["width"] / 2 * m), (cy - MAP["height"] / 2 * m, cy + MAP["height"] / 2 * m), m)


def lines_of(geom):
    return [np.asarray(p.coords)[:, :2] for p in shapely.get_parts(geom) if p.geom_type == "LineString"]


def draw_frame(c, year, n_shown, xlim, ylim, right_lines, layer, out, credit, wide, underlay=None, extra=None):
    """One 1920 x 1080 still. Returns the list of texts drawn (checked: inside the picture, 15 px or more, header
    texts clear of one another and of the north arrow, sources clear of the signature, label clear of the strip)."""
    m = (xlim[1] - xlim[0]) / MAP["width"]
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor="white")

    def put(x, y, text, size, **kw):
        kw.setdefault("color", INK); kw.setdefault("va", "top")
        return fig.text(x / W, 1 - y / H, text, fontsize=size * 72 / DPI, **kw)

    ax = fig.add_axes([MAP["left"] / W, 1 - (MAP["top"] + MAP["height"]) / H, MAP["width"] / W, MAP["height"] / H])
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect("equal"); ax.axis("off")
    tol = round(min(40.0, m / 3), 1)
    if tol not in c._land_cache:
        c._land_cache[tol] = [A.geom_patch(g, c.centre) for g in c.land.geometry.simplify(tol).values]
    ax.add_collection(PatchCollection([copy.copy(p) for p in c._land_cache[tol]], facecolor="#eeeeee",
                                      edgecolor="#a6a6a6", linewidth=0.45 if wide else 0.6, zorder=1))
    if underlay is not None:
        underlay(ax, xlim, ylim)
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    # the outline of the 82 (the union of the census polygons; it runs in the water where a limit does)
    ax.add_collection(LineCollection(lines_of(shapely.boundary(c.outline.simplify(tol))) or [], colors="#6a6a6a",
                                     linewidths=0.9, zorder=2))
    ax.imshow(layer, extent=(xlim[0], xlim[1], ylim[0], ylim[1]), interpolation="nearest", zorder=3, aspect="auto")
    ax.set_xlim(xlim); ax.set_ylim(ylim)
    if wide:      # Autoroute 15 north of Autoroute 40: a thin line over the dots, and its label
        ax.add_collection(LineCollection(lines_of(c.a15.simplify(m / 2)), colors=A15_COLOUR, linewidths=1.1, zorder=4))
        lx, ly = A.rot(np.array([c.a15_label]), c.centre)[0]
        ax.text(lx - 9 * m, ly, "A-15", fontsize=16 * 72 / DPI, color=A15_COLOUR, ha="right", va="center", weight="bold",
                zorder=5, path_effects=[patheffects.withStroke(linewidth=3, foreground="white")])
    th = np.radians(A.ROT_DEG)
    bar = A.nice_bar(xlim[1] - xlim[0])
    ax_px = lambda px, py: (xlim[0] + px * m, ylim[1] - py * m)
    if not wide:  # a white ground under the scale bar
        px0, py0, pw, ph = 1880 - bar / m - 14, 574, bar / m + 28, 50
        ax.add_patch(Rectangle((xlim[0] + px0 * m, ylim[1] - (py0 + ph) * m), pw * m, ph * m, facecolor="white",
                               edgecolor="none", zorder=5.5))
    sx, sy = ax_px(1880 - bar / m, 610)
    ax.plot([sx, sx + bar], [sy, sy], color=GREY, lw=1.6, solid_capstyle="butt", zorder=6)
    bar_text = f"{bar/1000:g} km" if bar >= 1000 else f"{bar:g} m"
    ax.text(sx + bar / 2, sy + 9 * m, bar_text, fontsize=15 * 72 / DPI, color=GREY, ha="center", va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=1.5), zorder=6)
    hx, hy, hl = 1215.0, 128.0, 30.0          # the north arrow in the header (the earlier videos' third form)
    fig.add_artist(FancyArrowPatch((hx / W, 1 - hy / H), ((hx + hl * np.sin(th)) / W, 1 - (hy - hl * np.cos(th)) / H),
                                   transform=fig.transFigure, arrowstyle="-|>", mutation_scale=11, color=GREY, lw=1.4))
    fig.text((hx + (hl + 13) * np.sin(th)) / W, 1 - (hy - (hl + 13) * np.cos(th)) / H, "N", fontsize=15 * 72 / DPI,
             color=GREY, ha="center", va="center")

    # --- header
    r = fig.canvas.get_renderer()
    head = [put(28, 14, str(year), 96, weight="bold")]
    a = put(322, 22, f"{n_shown:,}", 54, weight="bold"); head.append(a)
    head.append(put(a.get_window_extent(r).x1 + 16, 52, CAPTION, 21))
    stxt, scol = STATUS[c.T.status_shown[year]]
    head.append(put(324, 92, stxt, 22, color=scol))
    head.append(put(W - 28, 16, right_lines[0], 20, ha="right", weight="bold"))
    for i, line in enumerate(right_lines[1:]):
        head.append(put(W - 28, 96 + 26 * i, line, 18, ha="right", color=GREY))
    if extra is not None:
        extra(ax, fig)

    # --- label
    t1 = A.wrap(fig, LABEL_1, 28, 778, W - 56, 16.25, color=INK)
    y2 = H - t1.get_window_extent(fig.canvas.get_renderer()).y0 + 7
    t2 = A.wrap(fig, LABEL_2, 28, y2, W - 56, 17, color=INK)
    assert H - t2.get_window_extent(fig.canvas.get_renderer()).y0 <= 886, "the label runs into the strip"

    # --- strip: three line styles
    sax = fig.add_axes([112 / W, 1 - 1012 / H, (W - 142) / W, 118 / H])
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
    sax.set_xlim(1897, 2027); sax.set_ylim(0, STRIP_YMAX)
    sax.set_xticks(range(1900, 2021, 10))
    sax.set_yticks([0, 1_000_000, 2_000_000]); sax.set_yticklabels(["0", "1,000,000", "2,000,000"])
    sax.tick_params(labelsize=15 * 72 / DPI, colors=GREY, length=3)
    for sp_ in ("top", "right"):
        sax.spines[sp_].set_visible(False)
    for sp_ in ("left", "bottom"):
        sax.spines[sp_].set_color("#999999")
    for i, (txt, col) in enumerate(LEGEND):          # upper left, where the curve is low until the 1950s
        sax.text(1900, STRIP_YMAX * (0.99 - 0.20 * i), txt, fontsize=15 * 72 / DPI, color=col, va="top")
    assert c.vals[c.yrs <= 1962].max() < STRIP_YMAX * 0.36, "the curve reaches the legend"

    sg_ = put(28, 1050, SIGNATURE, 16, weight="bold")
    s1_ = put(W - 28, 1040, SOURCE, 15, ha="right", color=GREY)
    s2_ = put(W - 28, 1059, credit, 15, ha="right", color=GREY)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    assert min(s1_.get_window_extent(r).x0, s2_.get_window_extent(r).x0) >= sg_.get_window_extent(r).x1 + 12, \
        ("the sources lines reach the signature", s2_.get_window_extent(r).x0, sg_.get_window_extent(r).x1)
    boxes = [(a_.get_text()[:30], a_.get_window_extent(r)) for a_ in head]
    for i_, (n1, e1) in enumerate(boxes):
        assert not (e1.x1 > 1203 and e1.x0 < 1262 and H - e1.y0 > 84), ("header text on the north arrow", n1)
        for n2, e2 in boxes[i_ + 1:]:
            assert e1.x1 + 6 <= e2.x0 or e2.x1 + 6 <= e1.x0 or e1.y1 <= e2.y0 or e2.y1 <= e1.y0, ("header texts overlap", n1, n2)
    texts = [a_ for a_ in fig.findobj(matplotlib.text.Text) if a_.get_text().strip() and a_.get_visible()]
    for a_ in texts:
        if a_.get_gid() == "mapname":
            continue
        e = a_.get_window_extent(r)
        assert e.x0 >= 0 and e.y0 >= 0 and e.x1 <= W and e.y1 <= H, (year, a_.get_text()[:40], e)
        assert a_.get_fontsize() * DPI / 72 >= 15 - 1e-6, (year, a_.get_text()[:40])
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    return [a_.get_text() for a_ in texts]


def wide_stills(c):
    xlim, ylim, m = full_view(c)
    x0, y0, x1, y1 = c.bounds
    width_km = (xlim[1] - xlim[0]) / 1000
    print(f"frame W: {m:.1f} m a pixel; the view {width_km:.1f} km x {(ylim[1]-ylim[0])/1000:.1f} km; the 82's outline "
          f"{(x1-x0)/m:.0f} x {(y1-y0)/m:.0f} px in the map box of {MAP['width']} x {MAP['height']}; scale bar {A.nice_bar(xlim[1]-xlim[0])/1000:g} km")
    right = [SCALE_TEXT, f"the view is {width_km:.0f} km wide"]
    # the label of Autoroute 15: at the motorway's point nearest Mirabel's limit with Saint-Jérôme (real coordinates)
    p = gpd.GeoSeries(gpd.points_from_xy([-74.01504], [45.75333]), crs=4326).to_crs(32188).iloc[0]
    c.a15_label = np.array([p.x, p.y])
    land_px = None
    rows = []
    jobs = [(y, fl, A.A_RADIUS) for y in WIDE_YEARS for fl in FLOORS] + [(2024, fl, SMALL_RADIUS) for fl in FLOORS]
    # EXTRA, builder S's own (not asked): a much lower floor, at which the median dot-carrying pixel of 2024 is about half opaque
    jobs += [(2024, EXTRA_FLOOR, A.A_RADIUS), (2024, EXTRA_FLOOR, SMALL_RADIUS), (1975, EXTRA_FLOOR, A.A_RADIUS)]
    for year, fl, rad in jobs:
        alive, n = alive_at(c, year)
        cover = A.dot_cover(c, alive, xlim, ylim, rad)
        a = opacity_for(n, fl)
        layer = A.dot_layer(cover, a, edge="linear")
        tag = f"W_{year}_floor{fl:.2f}" + ("" if rad == A.A_RADIUS else f"_radius{rad:.1f}")
        f = OUT / f"{tag}.png"
        draw_frame(c, year, n, xlim, ylim, right, layer, f, CREDIT, wide=True)
        if land_px is None:
            import matplotlib.path as mp
            yy, xx = np.mgrid[0:MAP["height"], 0:MAP["width"]]
            cx = xlim[0] + (xx.ravel() + 0.5) * m; cy = ylim[1] - (yy.ravel() + 0.5) * m
            real = unrot(np.column_stack([cx, cy]), c.centre)
            allland = shapely.union_all(c.land.geometry.simplify(20).values); shapely.prepare(allland)
            land_px = shapely.contains_xy(allland, real[:, 0], real[:, 1]).reshape(MAP["height"], MAP["width"])
        op = layer[..., 3]
        carry = cover >= 1.0
        rows.append(dict(file=f.name, year=year, number=n, floor=fl, radius_px=rad, opacity=round(a, 4),
                         status=c.T.status_shown[year], land_pixels=int(land_px.sum()),
                         land_pixels_with_any_dot_pct=round(100 * float((cover[land_px] > 0.05).mean()), 1),
                         land_pixels_opacity_above_050_pct=round(100 * float((op[land_px] > 0.5).mean()), 1),
                         land_pixels_opacity_above_095_pct=round(100 * float((op[land_px] > 0.95).mean()), 1),
                         dot_pixels_above_095_pct=round(100 * float((op[carry] > 0.95).mean()), 1) if carry.any() else 0.0,
                         dots_on_a_pixel_median=round(float(np.median(cover[carry])), 1) if carry.any() else 0.0,
                         dots_on_a_pixel_max=round(float(cover.max()), 0)))
        print("  " + "; ".join(f"{k}: {v}" for k, v in rows[-1].items()))
    pd.DataFrame(rows).to_csv(HERE / "stills_wide_opacity_check.csv", index=False)
    return [r["file"] for r in rows]


def load_osm(c, boxes):
    """The detailed map for the close views: roads, railways, parks and water from the earlier videos' caches (a box
    of 80 km about their close view: both views here lie inside it, asserted), buildings from the box of the 82."""
    ln = gpd.read_parquet(U.OSM_WIDE_LINES)
    po = gpd.read_parquet(U.OSM_WIDE_POLYS)
    bd = gpd.read_parquet(CACHE / "osm_box_buildings_all_32188.parquet")
    need = shapely.union_all([shapely.box(*b) for b in boxes])
    lb = ln.total_bounds
    for b in boxes:
        assert lb[0] <= b[0] and lb[1] <= b[1] and lb[2] >= b[2] and lb[3] >= b[3], "a close view runs out of the cached roads"
    ln = ln[ln.intersects(need)]
    po = po[po.intersects(need)]
    bb = shapely.bounds(bd.geometry.values)
    keep = np.zeros(len(bd), dtype=bool)
    for b in boxes:
        keep |= (bb[:, 2] >= b[0]) & (bb[:, 0] <= b[2]) & (bb[:, 3] >= b[1]) & (bb[:, 1] <= b[3])
    bd = bd[keep].assign(kind="building")[["kind", "geometry"]]
    po = pd.concat([po[["kind", "geometry"]], bd], ignore_index=True)
    ln = ln.assign(geometry=[turned(g, c.centre) for g in ln.geometry.values]).reset_index(drop=True)
    po = po.assign(geometry=[turned(g, c.centre) for g in po.geometry.values]).reset_index(drop=True)
    return SimpleNamespace(lines=ln, polys=po, lb=shapely.bounds(ln.geometry.values), pb=shapely.bounds(po.geometry.values), patches={})


def close_stills(c, radii=(None,)):
    w_full = full_view(c)[0][1] - full_view(c)[0][0]
    alive, n = alive_at(c, 2025)
    cen = gpd.GeoSeries(gpd.points_from_xy([q[3] for q in CLOSE], [q[2] for q in CLOSE]), crs=4326).to_crs(32188)
    cens = A.rot(np.array([[p.x, p.y] for p in cen]), c.centre)
    views, boxes = [], []
    for (tag, name, lat, lon), ct in zip(CLOSE, cens):
        for w in CLOSE_WIDTHS:
            h = w / A.ASPECT
            xlim, ylim = (ct[0] - w / 2, ct[0] + w / 2), (ct[1] - h / 2, ct[1] + h / 2)
            views.append((tag, name, w, xlim, ylim))
            corners = unrot(np.array([[xlim[0], ylim[0]], [xlim[1], ylim[0]], [xlim[1], ylim[1]], [xlim[0], ylim[1]]]), c.centre)
            boxes.append((corners[:, 0].min() - 300, corners[:, 1].min() - 300, corners[:, 0].max() + 300, corners[:, 1].max() + 300))
    t = time.time()
    osm = load_osm(c, boxes)
    print(f"detailed map: {len(osm.lines):,} road and railway lines, polygons " +
          ", ".join(f"{k} {v:,}" for k, v in osm.polys.kind.value_counts().items()) + f" ({time.time()-t:.0f} s)")
    U.BUILDINGS_BELOW_M = 1e9          # buildings drawn at every width here (the video draws them only under 12 km)
    rows = []
    for tag, name, w, xlim, ylim in views:
        m = w / MAP["width"]
        inview = alive & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
        strip = (xlim[0], ylim[0], xlim[1], ylim[1])
        bar = A.nice_bar(w)
        bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - 624 * m, xlim[0] + 1894 * m, ylim[1] - 574 * m)
        names, dropped = U.strip_names(osm, strip, m, keep_clear=[bar_box.bounds])
        for rad_o in radii:
            rad = float(min(2.0, A.A_RADIUS * np.sqrt(w_full / w))) if rad_o is None else rad_o
            cover = A.dot_cover(c, alive, xlim, ylim, rad)
            layer = A.dot_layer(cover, 1.0)
            tagf = f"close_{tag}_{w/1000:g}km_2025" + ("" if rad_o is None else f"_radius{rad:.1f}")
            f = OUT / f"{tagf}.png"
            right = [SCALE_TEXT, f"the view is {w/1000:g} km wide"]
            t = time.time()

            def extra(ax, fig):
                U.draw_names(ax, names, avoid=[bar_box], m=m)

            draw_frame(c, 2025, n, xlim, ylim, right, layer, f, CREDIT_MAP, wide=False,
                       underlay=lambda ax, xl, yl: U.draw_map(ax, osm, xl, yl, alpha=1.0), extra=extra)
            pools = {p: int((inview & (c.pool == p)).sum()) for p in "MRLC"}
            rows.append(dict(file=f.name, centre=name, width_km=w / 1000, metres_a_pixel=round(m, 2), radius_px=round(rad, 2),
                             dots_in_view=int(inview.sum()), island=pools["M"] + pools["R"], laval=pools["L"], ring=pools["C"],
                             map_pixels_covered_pct=round(100 * float((cover >= 0.5).mean()), 1),
                             street_names_drawn=len(names), names_dropped=len(dropped)))
            print("  " + "; ".join(f"{k}: {v}" for k, v in rows[-1].items()) + f" ({time.time()-t:.0f} s)")
    return rows


def sheet(files, cols, out, title):
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(OUT / f).convert("RGB") for f in files]
    tw, th_ = 960, 540
    rows = int(np.ceil(len(ims) / cols))
    lab = 34
    sh = Image.new("RGB", (cols * tw, rows * (th_ + lab) + 44), "white")
    d = ImageDraw.Draw(sh)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except Exception:
        font = ImageFont.load_default()
    d.text((12, 8), title, fill="black", font=font)
    for i, (im, f) in enumerate(zip(ims, files)):
        x, y = (i % cols) * tw, 44 + (i // cols) * (th_ + lab)
        sh.paste(im.resize((tw, th_), Image.LANCZOS), (x, y + lab))
        d.text((x + 12, y + 4), f, fill="black", font=font)
    sh.save(OUT / out)
    print(f"contact sheet {out}: {sh.size[0]} x {sh.size[1]}, {len(files)} stills")


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    only = next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--only=")), "all")
    c = load()
    print(f"dots read: {len(c.birth):,} rows; turn {A.ROT_DEG:g} degrees clockwise about the centroid of the island's land")
    if only in ("all", "wide"):
        wide_stills(c)
    if only in ("all", "close"):
        rows = close_stills(c)
        if "--alt-radius" in sys.argv:
            rows += close_stills(c, radii=(1.0,))
        pd.DataFrame(rows).to_csv(HERE / ("stills_close_views_check.csv"), index=False)
    if only in ("all", "sheets", "wide", "close"):
        wf = [f"W_{y}_floor{fl:.2f}.png" for fl in FLOORS for y in WIDE_YEARS]
        if all((OUT / f).exists() for f in wf):
            sheet(wf, 5, "contact_sheet_wide_ten.png", "Frame W: top row floor 0.12, bottom row floor 0.06 (proposals; nothing final)")
        cf = [f"close_{tag}_{w/1000:g}km_2025.png" for tag, *_ in CLOSE for w in CLOSE_WIDTHS]
        if all((OUT / f).exists() for f in cf):
            sheet(cf, 2, "contact_sheet_close_four.png", "Close views, end of 2025: left 18 km, right 9 km (proposals; nothing final)")
    print(f"run time {time.time()-t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
