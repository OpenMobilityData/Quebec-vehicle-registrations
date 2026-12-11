#!/usr/bin/env python
"""Builder S, round three: the first LOW-RESOLUTION ENGLISH RENDER of the region video (a review pass).
region/PROTOCOL_region_video.md, section 11 (every setting and text). Timeline FROZEN: 3,075 frames at 30 fps in
the eleven parts (180, 1905, 89, 60, 180, 60, 181, 30, 180, 90, 120) of laval/video/build_video_A3.py, whose
machinery is copied here (markers, pulse, cards, camera, sequence); the frame is round two's
(render_region_stills_r2.py: the tall map box, no label paragraphs).

Run: python region/video/build_video_region.py [--keep-frames] [--test]
"""
import copy
import shutil
import subprocess
import sys
import time
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_region_stills_r2 as R2      # sets the tall map box; brings R1 (texts), A (helpers), U (the detailed map)
R1, A, U = R2.R1, R2.A, R2.U

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import FancyArrowPatch, Rectangle

CACHE = R1.CACHE
MASTER = "--master" in sys.argv          # the 1920 x 1080 master: the same frames written without the reduction
FRAMES = CACHE / ("region_master_frames" if MASTER else "region_lowres_frames")
OUTDIR = Path("VLR_OUT/region")   # placeholder VLR_OUT: the folder of outputs (stills, frames, videos)
MP4 = OUTDIR / ("region_A_master_v1.mp4" if MASTER else "region_A_lowres_v1.mp4")
RAID_COPY = Path("VLR_VIDEO_ARCHIVE/region_A_master_v1.mp4")   # placeholder VLR_VIDEO_ARCHIVE: the archive folder that receives a copy of the master
W, H, DPI, MAP = A.W, A.H, A.DPI, A.MAP
MAP_TOP, MAP_BOTTOM = R2.MAP_TOP, R2.MAP_BOTTOM
INK, GREY, DOT_COLOUR, RUST, TEAL, A15_COLOUR = R2.INK, R2.GREY, R2.DOT_COLOUR, R2.RUST, R2.TEAL, R2.A15_COLOUR
FPS, PER_YEAR = 30, 15
YEARS = list(range(1899, 2026))
N_YEAR = PER_YEAR * len(YEARS)
N_OPEN, N_CLOSE = 180, 120
FIRST_HOLD, END_HOLD, ZOOM, CLOSE_HOLD, PAN, PAN_HOLD, LAST_HOLD = 90, 60, 180, 60, 181, 30, 90
FROZEN = (180, 1905, 89, 60, 180, 60, 181, 30, 180, 90, 120)
WORKERS = 4
FLOOR, N_LOW, N_HIGH = 0.03, 20_000, 2_577_078
RADIUS = 1.0
WF = 18_000.0
MAP_FROM_M, BUILDINGS_FROM_M, NAMES_FROM_M = 60_000.0, 24_000.0, 30_000.0     # the detailed map, its buildings and its names fade in below these widths
OPEN_TITLE = "Cars in Greater Montréal, 1899–2025"
OPEN_SUB = "One dot for every motor vehicle registered in the 82 municipalities\nof the Communauté métropolitaine de Montréal"
OPEN_TITLE_PX, OPEN_SUB_PX = 82, 44
CLOSE_TEXT = ("The number shown is a published count where one was found. Outside the island of Montréal and Laval the "
              "municipalities themselves are counted only from 2011: earlier figures are estimates from counts of larger "
              "areas (counties, regions) or interpolations. An interpolated value is a model, not a count and never a "
              "forecast. Each dot's position is an illustration: dots are placed at random near today's buildings and do "
              "not show where a vehicle is kept, driven or parked. Historical events are shown for orientation only.")
CLOSE_SOURCES = ("Sources: Québec, Annuaire statistique; Dominion Bureau of Statistics; Régie de l'assurance "
                 "automobile du Québec; SAAQ. Buildings: Ville de Montréal and Québec (ministère des Affaires municipales et "
                 "de l'Habitation), assessment rolls. Map: © OpenStreetMap contributors.")
SIGNATURE = "OpenMobilityData MTL"
CAPTION = R1.CAPTION
CAPTION_1899 = "automobile reported in the streets of Montréal"
CAPTION_EARLY = "automobiles in the 82 municipalities of the Communauté métropolitaine de Montréal"    # to 1906, before registration (builder's wording, after the earlier videos' « automobiles on the island ... »)
FIRST = ("November 21, 1899: the first automobile reported in the streets of Montréal "
         "(La Patrie, November 22, 1899)")
ST = dict(cc=("published count", DOT_COLOUR, "s"),
          ce=("the two islands: published count; the rest: estimate from published counts of a larger area", TEAL, "l"),
          ci=("the two islands: published count; the rest: interpolated value", RUST, "d"),
          ie=("the two islands: interpolated value; the rest: estimate from published counts of a larger area", RUST, "d"),
          ii=("interpolated value (no count found in the sources read)", RUST, "d"))
OFFICE = " (licences counted by issuing office)"
MARKERS = [(1906, 1906, "Québec begins registering motor vehicles"), (1908, 1908, "Ford Model T"),
           (1912, 1912, "Sinking of the Titanic"), (1914, 1918, "First World War"), (1917, 1917, "Russian Revolution"),
           (1918, 1918, "Spanish flu"), (1924, 1924, "Montréal Forum opens"), (1929, 1929, "Stock market crash"),
           (1930, 1930, "Jacques-Cartier Bridge opens"), (1931, 1931, "Montréal Botanical Garden"),
           (1939, 1945, "Second World War"), (1952, 1952, "Television arrives in Montréal"), (1955, 1955, "Richard Riot"),
           (1959, 1959, "Last streetcars in Montréal"), (1962, 1962, "Champlain Bridge opens"),
           (1966, 1966, "Montréal métro opens"), (1967, 1967, "Expo 67"), (1969, 1969, "First crewed Moon landing"),
           (1973, 1973, "Oil crisis"), (1976, 1976, "Montréal Olympics"), (1980, 1980, "Québec referendum"),
           (1987, 1987, "Montréal Protocol signed"), (1993, 1993, "Canadiens win the Stanley Cup"),
           (1995, 1995, "Québec referendum"), (1998, 1998, "Ice storm"), (2001, 2001, "September 11 attacks"),
           (2002, 2002, "Municipal mergers"), (2006, 2006, "Demergers"), (2009, 2009, "BIXI launched"),
           (2012, 2012, "Student protests"), (2015, 2020, "Turcot interchange rebuilt"), (2020, 2020, "COVID-19 pandemic"),
           (2023, 2023, "REM opens")]
assert len(MARKERS) == 33          # the posted video's list (laval/video/build_video_A3.py), copied
MARKER_FADE, MARKER_MAX, MARKER_PX, MARKER_PITCH, MARKER_LINE_PX = 0.6, 3, 30, 42, 30
MARKER_X, MARKER_Y0 = 28, MAP_BOTTOM - 126          # as before: 126 px above the bottom of the map box, at the left
MARKER_SLIDE, MARKER_LATE_FADE = 5 / 15, 4 / 15
FIRST_Y = MAP_BOTTOM - 90                            # the first automobile's line, as before 90 px above the bottom
PULSE_FRAMES, PULSE_A, PULSE_FULL_TO, PULSE_END, FIRST_DOT = 8, 4.0, 1911.0, 1915.0, 1899.888
_g = {}


def ease(u):
    return u * u * (3 - 2 * u)


def opacity_for(n):
    f = float(np.clip(np.log(max(n or 1, 1) / N_LOW) / np.log(N_HIGH / N_LOW), 0.0, 1.0))
    return FLOOR ** f


def marker_windows():
    rows = []
    for first, last, name in sorted(MARKERS):
        years = str(first) if last == first else f"{first}–{last}"
        rows.append([years, name, float(first), float(max(last, first + 3) + 1)])
    for i, r in enumerate(rows):
        active = [q for q in rows[:i] if q[3] + MARKER_FADE > r[2]]
        while len(active) >= MARKER_MAX:
            oldest = min(active, key=lambda q: q[2])
            oldest[3] = r[2] - MARKER_FADE
            active.remove(oldest)
    return rows


def markers_at(t):
    wins = _g.setdefault("wins", marker_windows())
    rows = []
    for years, name, start, end in wins:
        beside = any(s2 < start and e2 + MARKER_FADE > start for _, _, s2, e2 in wins)
        fin = (np.clip((t - start - MARKER_SLIDE) / MARKER_LATE_FADE, 0, 1) if beside else np.clip((t - start) / MARKER_FADE, 0, 1))
        a = float(fin * np.clip((end + MARKER_FADE - t) / MARKER_FADE, 0, 1))
        u = float(np.clip((t - start) / MARKER_SLIDE, 0, 1))
        rows.append((start, years, name, a, u * u * (3 - 2 * u)))
    res = []
    for start, years, name, a, _ in sorted(rows, reverse=True):
        if a > 0.02:
            res.append((years, name, a, sum(push for s2, _, _, _, push in rows if s2 > start)))
    assert len(res) <= MARKER_MAX and all(r[3] <= MARKER_MAX - 1 + 1e-9 for r in res), (t, res)
    for i_, r1 in enumerate(res):
        for r2 in res[i_ + 1:]:
            if r1[2] > 0.05 and r2[2] > 0.05:
                assert abs(r1[3] - r2[3]) * MARKER_PITCH >= MARKER_LINE_PX, f"marker lines overlap at {t}"
    return res


def pulse_factors(birth, t, first_k=None):
    k = np.floor(t * PER_YEAR + 1e-6) - np.ceil(birth * PER_YEAR - 1e-6)
    is_first = np.abs(birth - FIRST_DOT) < 1e-9
    k = np.where(is_first, PULSE_FRAMES if first_k is None else first_k, k)
    k = np.clip(k, 0, PULSE_FRAMES)
    amp = np.where(birth < PULSE_FULL_TO, PULSE_A, 1 + (PULSE_A - 1) * np.clip((PULSE_END - birth) / (PULSE_END - PULSE_FULL_TO), 0, 1))
    e = 1 - (1 - k / PULSE_FRAMES) ** 2
    return 1 + (amp - 1) * (1 - e)


def plan_years(vals):
    T = {y: int(v) for y, v in zip(YEARS, vals)}
    T[1898] = 0
    out = []
    for y in YEARS:
        for i in range(PER_YEAR):
            f = (i + 1) / PER_YEAR
            t = y + f
            n = (1 if t >= FIRST_DOT else None) if y == 1899 else int(round(T[y - 1] + f * (T[y] - T[y - 1])))
            out.append((y, t, n))
    return out


def status_table(T):
    """The status line by year (protocol section 11): the two islands taken together by the two-island video's
    5 % rule (laval/two_islands_values_by_year.csv, status_shown: a count only where it reads « published count »),
    the rest = the ring's status in region/values/region_values_by_year.csv."""
    two = pd.read_csv(R1.REC / "laval" / "two_islands_values_by_year.csv").set_index("year")
    out = {}
    for y in YEARS:
        i = "c" if two.status_shown[y] == "published count" else "i"
        r = {"count": "c", "estimate from published counts of a larger area": "e", "interpolated or scaled (a model)": "i"}[T.ring_status[y]]
        key = i + r
        assert key in ST, (y, key)
        txt, col, code = ST[key]
        out[y] = (txt + (OFFICE if y in (1955, 1956) else ""), col, code, key)
    return out


def camera(c0, w_full, path_t):
    """(part, centre x, centre y, width, fraction of the pan) for every drawn frame after the end of 2025."""
    cb, cp = np.asarray(path_t.coords[0]), np.asarray(path_t.coords[-1])
    cam = []
    for j in range(ZOOM):
        s = ease((j + 1) / ZOOM)
        cam.append(("zoom in", *(c0 + s * (cb - c0)), float(np.exp(np.log(w_full) + s * (np.log(WF) - np.log(w_full)))), 0.0))
    cam.append(("close hold", cb[0], cb[1], WF, 0.0))
    for j in range(PAN):
        s = ease((j + 1) / PAN)
        p = path_t.interpolate(s, normalized=True)
        cam.append(("pan", p.x, p.y, WF, s))
    for j in range(ZOOM):
        s = ease((j + 1) / ZOOM)
        w = w_full if j == ZOOM - 1 else float(np.exp(np.log(WF) + s * (np.log(w_full) - np.log(WF))))
        cam.append(("zoom out", *(cp + s * (c0 - cp)), w, 1.0))
    return cam


def view_of(cen, w):
    h = w / R2.ASPECT
    return (cen[0] - w / 2, cen[0] + w / 2), (cen[1] - h / 2, cen[1] + h / 2)


def _init():
    import contextlib, io
    c = R2.load()
    T = c.T
    assert int(T.total.max()) == N_HIGH
    xlim, ylim, m = R2.full_view(c)
    c0 = np.array([(xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2])
    w_full = xlim[1] - xlim[0]
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        path = R2.motorway_path(c)
    path_t = R1.turned(path, c.centre)
    cam = camera(c0, w_full, path_t)
    alive25 = (c.birth <= 2026.0) & (c.death > 2026.0)
    assert int(alive25.sum()) == int(T.total[2025])
    # the detailed map: boxes of the pan's views and of the views up to BUILDINGS_FROM_M wide at both ends
    boxes = []
    for part, cx, cy, w, s in cam:
        if w <= BUILDINGS_FROM_M + 1:
            xl, yl = view_of((cx, cy), w)
            cr = R1.unrot(np.array([[xl[0], yl[0]], [xl[1], yl[0]], [xl[1], yl[1]], [xl[0], yl[1]]]), c.centre)
            boxes.append((cr[:, 0].min() - 300, cr[:, 1].min() - 300, cr[:, 0].max() + 300, cr[:, 1].max() + 300))
    osm = R1.load_osm(c, boxes[::4] + [boxes[-1]])
    wa = gpd.read_parquet(CACHE / "osm_region_water_all_32188.parquet")
    need = shapely.union_all([shapely.box(*b) for b in boxes[::4]]).buffer(25_000)
    water_u = R1.turned(shapely.union_all(wa.geometry.values[wa.intersects(need).to_numpy()]), c.centre)
    # the strip the close views cover (zoom frames narrower than NAMES_FROM_M, the hold, the pan)
    vs = [view_of((cx, cy), w) for part, cx, cy, w, s in cam if w <= NAMES_FROM_M + 1]
    strip = (min(v[0][0] for v in vs), min(v[1][0] for v in vs), max(v[0][1] for v in vs), max(v[1][1] for v in vs))
    mclose = WF / MAP["width"]
    # land outside the 82 in that strip, and its labels placed ONCE in map coordinates
    outside = shapely.box(*strip).difference(c.outline).difference(water_u)
    parts = [g for g in shapely.get_parts(outside) if g.geom_type == "Polygon" and g.area > 0]
    lw, lh = 0.60 * 17 * len(R2.OUTSIDE_LABEL) * mclose, 1.7 * 17 * mclose
    road = shapely.buffer(c.a15, 300.0)
    out_labels, keep = [], []
    for g in sorted(parts, key=lambda g: -g.area):
        if g.area < 3 * lw * lh:
            continue
        shapely.prepare(g)
        gb = g.bounds
        gx, gy = np.meshgrid(np.arange(gb[0] + lw / 2, gb[2] - lw / 2, lw / 4), np.arange(gb[1] + lh, gb[3] - lh, lh))
        if gx.size == 0:
            continue
        bx = shapely.box(gx.ravel() - lw / 2 - 40, gy.ravel() - lh / 2 - 40, gx.ravel() + lw / 2 + 40, gy.ravel() + lh / 2 + 40)
        ok = shapely.contains(g, bx) & ~shapely.intersects(bx, road)
        cand = np.column_stack([gx.ravel(), gy.ravel()])[ok]
        if len(cand) == 0:
            continue
        dedge = shapely.distance(shapely.boundary(g), shapely.points(cand))
        got = []
        for j in np.argsort(-dedge):
            if all(np.hypot(*(cand[j] - q)) >= 7000 for q in got + [np.array(q_) for q_ in out_labels]):
                got.append(cand[j])
            if len(got) == 6:
                break
        for q in got:
            out_labels.append((q[0], q[1])); keep.append((q[0] - lw / 2, q[1] - lh / 2, q[0] + lw / 2, q[1] + lh / 2))
    # « A-15 » labels along the path (the first is the wide frame's, at Mirabel's limit)
    a15_labels = [np.asarray(path_t.interpolate(f, normalized=True).coords[0]) for f in (0.0, 0.2, 0.4, 0.6, 0.8, 0.97)]
    for q in a15_labels[1:]:
        keep.append((q[0] + 10 * mclose, q[1] - 14 * mclose, q[0] + 90 * mclose, q[1] + 14 * mclose))
    names, dropped = U.strip_names(osm, strip, mclose, keep_clear=keep)
    U.BUILDINGS_BELOW_M = 1e9
    _g.update(c=c, view=(xlim, ylim, m), c0=c0, w_full=w_full, cam=cam, plan=plan_years(c.vals), alive25=alive25, osm=osm,
              water_u=water_u, names=names, dropped=dropped, out_labels=out_labels, a15_labels=a15_labels, lw=lw, lh=lh,
              status=status_table(T), path_log=buf.getvalue(), outside=outside,
              out_parts=parts)
    return c


def land_patches(c, m):
    tol = max(t_ for t_ in (3.1, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0) if t_ <= max(3.1, min(40.0, m / 3)))
    if tol not in c._land_cache:
        c._land_cache[tol] = ([A.geom_patch(g, c.centre) for g in c.land.geometry.simplify(tol).values],
                              R1.lines_of(shapely.boundary(c.outline.simplify(tol))))
    return c._land_cache[tol]


def draw_frame(year, n, t_mark, xlim, ylim, layer, out, wide_a, map_a, right2, credit, first=False, ring_xy=None, markers=(),
               half=True, names_a=0.0, bld_a=0.0):
    """One frame. wide_a: 1 on the wide frame; map_a: the detailed map's opacity (0 on the wide frame)."""
    c = _g["c"]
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
    patches, outl = land_patches(c, m)
    ax.add_collection(PatchCollection([copy.copy(p) for p in patches], facecolor="#eeeeee", edgecolor="#a6a6a6",
                                      linewidth=0.45 + 0.15 * (1 - wide_a), zorder=1))
    view = shapely.box(xlim[0], ylim[0], xlim[1], ylim[1])
    bar = A.nice_bar(xlim[1] - xlim[0])
    hpx = MAP["height"]
    bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - (hpx - 16) * m, xlim[0] + 1894 * m, ylim[1] - (hpx - 66) * m)
    if map_a > 0.004:
        ps = [pp for pp in (U._patch(g) for g in _g["out_parts"] if g.intersects(view)) if pp is not None]
        if ps:
            ax.add_collection(PatchCollection(ps, facecolor=R2.OUTSIDE_TINT, edgecolor=R2.OUTSIDE_HATCH, hatch="///", linewidth=0.0,
                                              alpha=map_a, zorder=1.05))
        old = U.BUILDINGS_BELOW_M
        if bld_a <= 0.004:                      # no building drawn yet: leave them out of the polygons in view
            osm = _g.setdefault("osm_nob", SimpleNamespace(lines=_g["osm"].lines, lb=_g["osm"].lb, patches=_g["osm"].patches,
                                                           polys=_g["osm"].polys[_g["osm"].polys.kind != "building"],
                                                           pb=_g["osm"].pb[(_g["osm"].polys.kind != "building").to_numpy()]))
            # the patches cache is keyed by position in polys: a separate cache for the reduced table
            if "patches_nob" not in _g:
                _g["patches_nob"] = {}
                osm.patches = _g["patches_nob"]
            U.draw_map(ax, osm, xlim, ylim, alpha=map_a)
        else:
            draw_map_b(ax, _g["osm"], xlim, ylim, map_a, bld_a)
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    ax.add_collection(LineCollection(outl, colors="#6a6a6a", linewidths=0.9 + 0.4 * map_a, zorder=2))
    if map_a > 0.004:
        ax.add_collection(LineCollection(R1.lines_of(c.a15), colors=A15_COLOUR, linewidths=2.6, alpha=0.85 * map_a, zorder=2.5, capstyle="round"))
    ax.imshow(layer, extent=(xlim[0], xlim[1], ylim[0], ylim[1]), interpolation="nearest", zorder=3, aspect="auto")
    ax.set_xlim(xlim); ax.set_ylim(ylim)
    if map_a < 0.996:
        ax.add_collection(LineCollection(R1.lines_of(c.a15.simplify(m / 2)), colors=A15_COLOUR, linewidths=1.1, alpha=1 - map_a, zorder=4))
    for i, q in enumerate(_g["a15_labels"]):
        al = 1.0 if i == 0 else map_a
        if al > 0.02 and xlim[0] < q[0] < xlim[1] and ylim[0] < q[1] < ylim[1]:
            if i == 0:
                bx_ = shapely.box(q[0] - 70 * m, q[1] - 14 * m, q[0], q[1] + 14 * m)
                kw = dict(x=q[0] - 9 * m, ha="right")
            else:
                bx_ = shapely.box(q[0], q[1] - 14 * m, q[0] + 90 * m, q[1] + 14 * m)
                kw = dict(x=q[0] + 14 * m, ha="left")
            if not bx_.intersects(bar_box):
                ax.text(y=q[1], s="A-15", fontsize=16 * 72 / DPI, color=A15_COLOUR, va="center", weight="bold", zorder=7, alpha=al,
                        clip_on=True, path_effects=[patheffects.withStroke(linewidth=3, foreground="white", alpha=al)], **kw)
    if names_a > 0.01:
        U.draw_names(ax, _g["names"], alpha=names_a, avoid=[bar_box], m=m)
        lw, lh = _g["lw"] * m / (WF / MAP["width"]), _g["lh"] * m / (WF / MAP["width"])
        for cx, cy in _g["out_labels"]:
            bx_ = shapely.box(cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2)
            if view.intersects(bx_) and not bx_.intersects(bar_box):
                ax.text(cx, cy, R2.OUTSIDE_LABEL, fontsize=17 * 72 / DPI, color="#6b5a2a", ha="center", va="center", style="italic",
                        zorder=7, alpha=names_a, clip_on=True, gid="mapname",
                        bbox=dict(facecolor=R2.OUTSIDE_TINT, edgecolor="#b9a878", linewidth=0.6, pad=3.0, alpha=names_a))
    if ring_xy is not None:
        ax.scatter([ring_xy[0]], [ring_xy[1]], s=(26 * 72 / DPI) ** 2, facecolors="none", edgecolors=DOT_COLOUR, linewidths=1.0, zorder=3)
    th = np.radians(A.ROT_DEG)
    if wide_a < 0.999:
        px0, py0, pw, ph = 1880 - bar / m - 14, hpx - 66, bar / m + 28, 50
        ax.add_patch(Rectangle((xlim[0] + px0 * m, ylim[1] - (py0 + ph) * m), pw * m, ph * m, facecolor="white", edgecolor="none", zorder=7.5))
    sx, sy = xlim[0] + (1880 - bar / m) * m, ylim[1] - (hpx - 30) * m
    ax.plot([sx, sx + bar], [sy, sy], color=GREY, lw=1.6, solid_capstyle="butt", zorder=8)
    ax.text(sx + bar / 2, sy + 9 * m, f"{bar/1000:g} km" if bar >= 1000 else f"{bar:g} m", fontsize=15 * 72 / DPI, color=GREY,
            ha="center", va="bottom", bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=1.5), zorder=8)
    hx, hy, hl = 1610.0, 128.0, 30.0             # the north arrow: moved right of the longest status line
    fig.add_artist(FancyArrowPatch((hx / W, 1 - hy / H), ((hx + hl * np.sin(th)) / W, 1 - (hy - hl * np.cos(th)) / H),
                                   transform=fig.transFigure, arrowstyle="-|>", mutation_scale=11, color=GREY, lw=1.4))
    fig.text((hx + (hl + 13) * np.sin(th)) / W, 1 - (hy - (hl + 13) * np.cos(th)) / H, "N", fontsize=15 * 72 / DPI, color=GREY, ha="center", va="center")
    r = fig.canvas.get_renderer()
    put(28, 14, str(year), 96, weight="bold")
    code = "d"
    if n is not None:
        if "field" not in _g:
            t_ = fig.text(0, 0, "8,888,888", fontsize=54 * 72 / DPI, weight="bold")
            _g["field"] = t_.get_window_extent(r).width
            t_.remove()
        put(322 + _g["field"], 22, f"{n:,}", 54, weight="bold", ha="right")
        put(322 + _g["field"] + 16, 52, CAPTION_1899 if year == 1899 else CAPTION_EARLY if year <= 1906 else CAPTION, 21)
        stxt, scol, code, _ = _g["status"][year]
        st_ = put(324, 92, stxt, 22, color=scol)
        size = 22.0
        while st_.get_window_extent(r).x1 > 1580 and size > 15:      # the longest wordings: a smaller type, never under 15 px
            size -= 0.5
            st_.set_fontsize(size * 72 / DPI)
    put(W - 28, 16, R1.SCALE_TEXT, 20, ha="right", weight="bold")
    put(W - 28, 96, right2, 18, ha="right", color=GREY)
    # markers and the first automobile's line: figure texts over the map box's clean left third
    mk = []
    if markers and "marker_sizes" not in _g:
        # the free width at the left of the three marker rows: from x = 28 to 14 px short of the territory's outline;
        # a line too long for it at 30 px is set in a smaller type (the same on every frame), never under 22 px
        to_px0 = lambda g: shapely.transform(g, lambda xy: np.column_stack([(xy[:, 0] - xlim[0]) / m, MAP_TOP + (ylim[1] - xy[:, 1]) / m]))
        _g["outline_px"] = to_px0(c.outline.simplify(30))
        band = _g["outline_px"].intersection(shapely.box(0, MARKER_Y0 - 6, W, MARKER_Y0 + 2 * MARKER_PITCH + 44))
        free = shapely.bounds(band)[0] - 14 - MARKER_X
        sizes = {}
        for first_, last_, name_ in MARKERS:
            yrs = str(first_) if last_ == first_ else f"{first_}–{last_}"
            sz = float(MARKER_PX)
            while True:                               # measured at the size itself (widths do not scale exactly)
                ta = fig.text(0, 0, yrs, fontsize=sz * 72 / DPI, weight="bold"); tb = fig.text(0, 0, name_, fontsize=sz * 72 / DPI)
                wd = ta.get_window_extent(r).width + 16 * sz / MARKER_PX + tb.get_window_extent(r).width
                ta.remove(); tb.remove()
                if wd <= free - 4 or sz <= 15:
                    break
                sz -= 0.5
            sizes[(yrs, name_)] = sz
            assert sizes[(yrs, name_)] >= 22, (yrs, name_, sizes[(yrs, name_)], free)
        _g["marker_sizes"], _g["marker_free"] = sizes, free
    for years, name, a, slot in markers:
        px_ = _g["marker_sizes"][(years, name)]
        y_px = MARKER_Y0 + slot * MARKER_PITCH + (MARKER_PX - px_) * 0.5
        t1 = fig.text(MARKER_X / W, 1 - y_px / H, years, fontsize=px_ * 72 / DPI, weight="bold", color="#333333", va="top", ha="left", alpha=a)
        t2 = fig.text((t1.get_window_extent(r).x1 + 16 * px_ / MARKER_PX) / W, 1 - y_px / H, name, fontsize=px_ * 72 / DPI, color="#333333", va="top", ha="left", alpha=a)
        mk += [t1, t2]
    if first:
        mk.append(A.wrap(fig, FIRST, 28, FIRST_Y, 620, 22, color=INK))
    # strip
    sax = fig.add_axes([112 / W, 1 - 1012 / H, (W - 142) / W, 112 / H])
    seg = {"s": [], "l": [], "d": []}
    cds = _g["codes"]
    for i in range(len(c.yrs) - 1):
        a_, b_ = cds[i], cds[i + 1]
        seg["d" if "d" in (a_, b_) else "l" if "l" in (a_, b_) else "s"].append([(c.yrs[i], c.vals[i]), (c.yrs[i + 1], c.vals[i + 1])])
    sax.add_collection(LineCollection(seg["s"], colors=DOT_COLOUR, linewidths=2.0))
    sax.add_collection(LineCollection(seg["l"], colors=TEAL, linewidths=1.6, linestyles=(0, (7, 2.5))))
    sax.add_collection(LineCollection(seg["d"], colors=RUST, linewidths=1.4, linestyles=(0, (2, 2))))
    iso = [i for i in range(len(c.yrs)) if cds[i] == "s"]
    sax.plot(c.yrs[iso], c.vals[iso], ".", ms=3.5, color=DOT_COLOUR)
    mx, mv = t_mark, (n or 0)
    sax.plot([mx, mx], [0, mv], color=INK, lw=1.0)
    sax.plot([mx], [mv], "o", ms=9, mfc="white", mec=INK, mew=1.8, zorder=5)
    sax.set_xlim(1897, 2027); sax.set_ylim(0, R1.STRIP_YMAX)
    sax.set_xticks(range(1900, 2021, 10))
    sax.set_yticks([0, 1_000_000, 2_000_000]); sax.set_yticklabels(["0", "1,000,000", "2,000,000"])
    sax.tick_params(labelsize=15 * 72 / DPI, colors=GREY, length=3)
    for sp_ in ("top", "right"):
        sax.spines[sp_].set_visible(False)
    for sp_ in ("left", "bottom"):
        sax.spines[sp_].set_color("#999999")
    leg = [sax.text(1900, R1.STRIP_YMAX * (0.97 - 0.21 * i), txt, fontsize=15 * 72 / DPI, color=col, va="top") for i, (txt, col) in enumerate(R1.LEGEND)]
    sg_ = put(28, 1050, SIGNATURE, 16, weight="bold")
    s1_ = put(W - 28, 1040, R1.SOURCE, 15, ha="right", color=GREY)
    s2_ = put(W - 28, 1059, credit, 15, ha="right", color=GREY)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    assert min(s1_.get_window_extent(r).x0, s2_.get_window_extent(r).x0) >= sg_.get_window_extent(r).x1 + 12
    allt = [(a_.get_text()[:30], a_.get_window_extent(r)) for a_ in figtexts + leg + list(sax.get_xticklabels()) + list(sax.get_yticklabels()) if a_.get_text()]
    for n1, e1 in allt:
        top, bot = H - e1.y1, H - e1.y0
        assert bot <= MAP_TOP + 1 or top >= MAP_BOTTOM - 1, ("a text overlaps the map box", year, n1)
        assert e1.x0 >= 0 and e1.x1 <= W and e1.y0 >= 0 and e1.y1 <= H, ("a text leaves the frame", year, n1)
        assert not (e1.x1 > hx - 12 and e1.x0 < hx + 50 and 80 < bot and top < 132), ("a text on the north arrow", year, n1)
    for i_, (n1, e1) in enumerate(allt):
        for n2, e2 in allt[i_ + 1:]:
            assert e1.x1 + 4 <= e2.x0 or e2.x1 + 4 <= e1.x0 or e1.y1 <= e2.y0 or e2.y1 <= e1.y0, ("texts overlap", year, n1, n2)
    # markers and the first line: inside the map box, inside the frame, clear of the territory's outline and of one another
    if mk:
        to_px = lambda g: shapely.transform(g, lambda xy: np.column_stack([(xy[:, 0] - xlim[0]) / m, MAP_TOP + (ylim[1] - xy[:, 1]) / m]))
        if "outline_px" not in _g:
            _g["outline_px"] = to_px(c.outline.simplify(30))
        for a_ in mk:
            e = a_.get_window_extent(r)
            bx_ = shapely.box(e.x0, H - e.y1, e.x1, H - e.y0)
            assert e.x0 >= 0 and e.x1 <= W and H - e.y1 >= MAP_TOP and H - e.y0 <= MAP_BOTTOM, ("a marker leaves the map box", a_.get_text()[:30])
            assert not bx_.intersects(_g["outline_px"]), ("a marker covers the territory", year, a_.get_text()[:30], bx_.bounds, a_.get_fontsize() * DPI / 72, _g.get("marker_free"))
            assert a_.get_fontsize() * DPI / 72 >= 15 - 1e-6
    for a_ in fig.findobj(matplotlib.text.Text):
        if a_.get_text().strip() and a_.get_visible() and a_.get_gid() != "mapname":
            assert a_.get_fontsize() * DPI / 72 >= 15 - 1e-6, a_.get_text()[:40]
    if half and not MASTER:
        from PIL import Image
        im = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
        assert im.size == (W, H)
        im.resize((W // 2, H // 2), Image.LANCZOS).save(out)
    else:
        fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)


def draw_map_b(ax, osm, xlim, ylim, alpha, bld_a):
    """underlay.draw_map with the buildings at their own opacity (they fade in below BUILDINGS_FROM_M)."""
    old = U.BUILDINGS_BELOW_M
    w = xlim[1] - xlim[0]
    # draw_map gives buildings alpha x clip(log(B / w) / log 2, 0, 1): choose B so that this equals bld_a
    U.BUILDINGS_BELOW_M = w * 2.0 ** float(np.clip(bld_a / max(alpha, 1e-6), 0.0, 1.0))
    try:
        U.draw_map(ax, osm, xlim, ylim, alpha=alpha)
    finally:
        U.BUILDINGS_BELOW_M = old


def draw_year(y, t, n, out, half=True, first_k=None):
    c = _g["c"]
    xlim, ylim, m = _g["view"]
    alive = (c.birth <= t) & (c.death > t)
    fac = None
    if t <= PULSE_END + 1e-9 and alive.any():
        fac = pulse_factors(c.birth[alive], t, first_k)
    if fac is not None and (fac > 1.0005).any():
        assert opacity_for(n) == 1.0
        idx = np.flatnonzero(alive)
        rad = np.round(RADIUS * fac / 0.05) * 0.05
        cover = np.zeros((MAP["height"], MAP["width"]), dtype=np.float32)
        for r_ in np.unique(rad):
            m_ = np.zeros(len(alive), dtype=bool)
            m_[idx[rad == r_]] = True
            cover += A.dot_cover(c, m_, xlim, ylim, float(r_))
        layer = A.dot_layer(cover, 1.0, edge="linear")
    else:
        layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, RADIUS), opacity_for(n), edge="linear")
    due = markers_at(t)
    assert not (due and y == 1899)
    ring = c.dxy[np.flatnonzero(alive)[0]] if (y == 1899 and alive.any()) else None
    draw_frame(y, n, t - 1, xlim, ylim, layer, out, 1.0, 0.0, f"the view is {(xlim[1]-xlim[0])/1000:.0f} km wide", R1.CREDIT,
               first=(y == 1899 and n is not None), ring_xy=ring, markers=due, half=half)
    return alive


def draw_tail(k, out, half=True):
    c = _g["c"]
    part, cx, cy, w, s = _g["cam"][k]
    w_full = _g["w_full"]
    xlim, ylim = view_of((cx, cy), w)
    alive = _g["alive25"]
    n = int(c.T.total[2025])
    narrow = w < w_full - 1e-6
    zt = float(np.clip(np.log(w_full / w) / np.log(w_full / WF), 0.0, 1.0))
    a = opacity_for(n) + zt * (1.0 - opacity_for(n))
    layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, RADIUS), a, edge="linear")
    fade = lambda w0: float(np.clip(np.log(w0 / w) / np.log(w0 / WF), 0.0, 1.0)) if w < w0 else 0.0
    map_a, bld_a, names_a = fade(MAP_FROM_M), fade(BUILDINGS_FROM_M), fade(NAMES_FROM_M)
    wt = f"{w/1000:.0f}" if w >= 20_000 else f"{w/1000:.1f}".rstrip("0").rstrip(".")
    draw_frame(2025, n, 2025, xlim, ylim, layer, out, 0.0 if narrow else 1.0, map_a, f"the view is {wt} km wide",
               R1.CREDIT_MAP if map_a > 0.004 else R1.CREDIT, markers=() if narrow else markers_at(2026.0), half=half,
               names_a=names_a, bld_a=bld_a)
    inview = alive & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
    return part, w, int(inview.sum()), a


def _winit():
    c = _init()
    _g["codes"] = [_g["status"][y][2] for y in YEARS]


def _frame(key):
    c = _g["c"]
    kind, k = key
    if kind == "h":
        kf = next(i for i, p in enumerate(_g["plan"]) if p[2] is not None)
        draw_year(*_g["plan"][kf], FRAMES / f"h_{k:05d}.png", first_k=k)
        return key, None
    if kind == "y":
        y, t, n = _g["plan"][k]
        fk = 0 if (n is not None and _g["plan"][k - 1][2] is None) else None
        alive = draw_year(y, t, n, FRAMES / f"y_{k:05d}.png", first_k=fk)
        if (k + 1) % PER_YEAR == 0:
            T = int(c.T.total[y])
            assert int(alive.sum()) == T == n, (y, int(alive.sum()), T, n)
            return key, (y, T, int(alive.sum()))
        return key, None
    return key, draw_tail(k, FRAMES / f"t_{k:05d}.png")


def _text_layer(items):
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.patch.set_alpha(0.0)
    r = fig.canvas.get_renderer()
    boxes = []
    for text, x, y, size, weight, colour, halo, width, ha in items:
        assert size >= 15
        if width:
            t = A.wrap(fig, text, x, y, width, size, color=colour, weight=weight)
        else:
            t = fig.text(x / W, 1 - y / H, text, fontsize=size * 72 / DPI, weight=weight, color=colour, ha=ha, va="top",
                         multialignment="center", linespacing=1.3)
        if halo:
            t.set_path_effects([patheffects.withStroke(linewidth=halo, foreground="white", alpha=0.92)])
        e = t.get_window_extent(r)
        assert e.x0 >= 0 and e.y0 >= 0 and e.x1 <= W and e.y1 <= H, ("card text outside the picture", text[:40], e)
        assert " ".join(t.get_text().split()) == " ".join(text.split())
        boxes.append((e.x0, H - e.y1, e.x1, H - e.y0))
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba()).astype(np.float32) / 255.0
    plt.close(fig)
    return rgba, boxes


def _over(base, layer, alpha):
    a = layer[..., 3:4] * alpha
    return base * (1 - a) + layer[..., :3] * a


def _save(arr, out):
    from PIL import Image
    im = Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGB")
    (im if MASTER else im.resize((W // 2, H // 2), Image.LANCZOS)).save(out)


def make_opening():
    from PIL import Image
    y, t, n = _g["plan"][0]
    assert n is None and not markers_at(t)
    tmp = FRAMES / "open_first.png"
    draw_year(y, t, n, tmp, half=False)
    full = np.asarray(Image.open(tmp).convert("RGB")).astype(np.float32) / 255.0
    tmp.unlink()
    bare = np.ones_like(full)
    bare[MAP_TOP:MAP_BOTTOM] = full[MAP_TOP:MAP_BOTTOM]
    cx = W / 2
    title, b1 = _text_layer([(OPEN_TITLE, cx, 345, OPEN_TITLE_PX, "bold", INK, 16, None, "center")])
    sub, b2 = _text_layer([(OPEN_SUB, cx, 490, OPEN_SUB_PX, "normal", INK, 10, None, "center")])
    assert b1[0][3] <= b2[0][1] and b1[0][1] >= MAP_TOP and b2[0][3] <= MAP_BOTTOM, "the title block is not inside the map box"
    assert min(b1[0][0], b2[0][0]) >= 60 and max(b1[0][2], b2[0][2]) <= W - 60
    for f in range(N_OPEN):
        if f < 135:
            base, a1 = bare, 1.0
            a2 = 0.0 if f < 75 else min(1.0, (f - 74) / 15)
        else:
            g = (f - 134) / 45
            base = bare * (1 - g) + full * g
            a1 = a2 = max(0.0, 1 - (f - 134) / 25)
        _save(_over(_over(base, title, a1), sub, a2), FRAMES / f"f_{f:05d}.png")
    last = np.asarray(Image.open(FRAMES / f"f_{N_OPEN - 1:05d}.png").convert("RGB")).astype(int)
    first_year = np.asarray(Image.open(FRAMES / "y_00000.png").convert("RGB")).astype(int)
    diff = int(np.abs(last - first_year).max())
    assert diff <= 2, diff
    print(f"opening: {N_OPEN} frames; title « {OPEN_TITLE} » {OPEN_TITLE_PX} px bold at full opacity from frame 0 (x {b1[0][0]:.0f}-{b1[0][2]:.0f}, "
          f"y {b1[0][1]:.0f}-{b1[0][3]:.0f}); second line in two lines, {OPEN_SUB_PX} px, frames 75-134 (x {b2[0][0]:.0f}-{b2[0][2]:.0f}, y {b2[0][1]:.0f}-"
          f"{b2[0][3]:.0f}); the frame's furniture fades in over frames 135-179; frame 179 against the first year frame: largest pixel difference {diff} of 255")


def make_closing(start):
    x, wdt = 190, W - 380
    probe, bx = _text_layer([(CLOSE_TEXT, x, 100, 30, "normal", INK, 0, wdt, "left"), (CLOSE_SOURCES, x, 500, 24, "normal", GREY, 0, wdt, "left"),
                             (SIGNATURE, x, 800, 30, "bold", INK, 0, None, "left")])
    h = [b[3] - b[1] for b in bx]
    gap = 54
    y0 = (H - (sum(h) + 2 * gap)) / 2
    layer, bx = _text_layer([(CLOSE_TEXT, x, y0, 30, "normal", INK, 0, wdt, "left"), (CLOSE_SOURCES, x, y0 + h[0] + gap, 24, "normal", GREY, 0, wdt, "left"),
                             (SIGNATURE, x, y0 + h[0] + gap + h[1] + gap, 30, "bold", INK, 0, None, "left")])
    assert bx[0][3] <= bx[1][1] and bx[1][3] <= bx[2][1]
    white = np.ones((H, W, 3), dtype=np.float32)
    for f in range(N_CLOSE):
        _save(_over(white, layer, min(1.0, (f + 1) / 10)), FRAMES / f"f_{start + f:05d}.png")
    print(f"closing: {N_CLOSE} frames; text {len(CLOSE_TEXT.split())} words (30 px), sources {len(CLOSE_SOURCES.split())} words (24 px), signature; "
          f"block from y {bx[0][1]:.0f} to {bx[2][3]:.0f} px of 1080")


def main():
    t0 = time.time()
    test = "--test" in sys.argv
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    c = _init()
    _g["codes"] = [_g["status"][y][2] for y in YEARS]
    print(_g["path_log"].strip())
    xlim, ylim, m = _g["view"]
    print(f"wide frame: map box {MAP['width']} x {MAP['height']} px, {m:.1f} m a pixel, view {(xlim[1]-xlim[0])/1000:.1f} km wide; opacity floor {FLOOR} "
          f"at {N_HIGH:,}; opacity at the end of 1930 {opacity_for(int(c.T.total[1930])):.3f}, 1958 {opacity_for(int(c.T.total[1958])):.3f}, "
          f"1975 {opacity_for(int(c.T.total[1975])):.3f}, 2000 {opacity_for(int(c.T.total[2000])):.3f}, 2025 {opacity_for(N_HIGH):.3f}; dot radius {RADIUS} px")
    # the status wording by year, in ranges
    st = _g["status"]
    runs, y0 = [], YEARS[0]
    for y in YEARS[1:] + [None]:
        if y is None or st[y][0] != st[y0][0]:
            runs.append((y0, (y or 2026) - 1, st[y0][0])); y0 = y
    pd.DataFrame([dict(year=y, wording=st[y][0], islands_and_rest=st[y][3], strip_line={"s": "solid", "l": "long dashes", "d": "short dashes"}[st[y][2]])
                  for y in YEARS]).to_csv(HERE / "status_wording_by_year.csv", index=False)
    print("status line by year:")
    for a_, b_, txt in runs:
        print(f"  {a_}" + (f"–{b_}" if b_ != a_ else "") + f": {txt}")
    print(f"detailed map: {len(_g['osm'].lines):,} lines; " + ", ".join(f"{k} {v:,}" for k, v in _g["osm"].polys.kind.value_counts().items()) +
          f"; street-name labels placed once {len(_g['names'])} (not placed {len(_g['dropped'])}); « outside the territory » labels {len(_g['out_labels'])}; "
          f"outside land in the strip {_g['outside'].area/1e6:.0f} km2")
    tmp_ = FRAMES / "probe_marker.png"
    draw_year(1907, 1907.5, 100, tmp_)
    tmp_.unlink()
    small = {k_: v_ for k_, v_ in _g["marker_sizes"].items() if v_ < MARKER_PX}
    print(f"markers: 33, at x {MARKER_X}, rows from y {MARKER_Y0} (pitch {MARKER_PITCH} px), on the map box's empty left side; free width there "
          f"{_g['marker_free']:.0f} px; lines set under {MARKER_PX} px to fit: " + ("; ".join(f"{k_[0]} {k_[1]} {v_:g} px" for k_, v_ in small.items()) or "none"))
    plan, cam = _g["plan"], _g["cam"]
    k_first = next(k for k, p in enumerate(plan) if p[2] is not None)
    assert len(plan) == N_YEAR and len(cam) == ZOOM + 1 + PAN + ZOOM == 542
    assert abs(cam[-1][3] - _g["w_full"]) < 1e-6 and np.allclose(cam[-1][1:3], _g["c0"])
    keys = [("y", k) for k in range(N_YEAR)] + [("h", j) for j in range(1, PULSE_FRAMES + 1)] + [("t", k) for k in range(len(cam))]
    if test:
        want = {("y", 0), ("y", k_first), ("h", 8), ("y", 31 * 15 + 7), ("y", 57 * 15 + 14), ("y", 125 * 15 + 14), ("y", N_YEAR - 1), ("t", 60), ("t", 120), ("t", 150),
                ("t", 180), ("t", 270), ("t", 361), ("t", 380), ("t", 420), ("y", 16 * 15), ("y", 20 * 15 + 3)}
        keys = [k_ for k_ in keys if k_ in want]
    ctx = get_context("spawn")
    t1 = time.time()
    res = []
    with ctx.Pool(WORKERS, initializer=_winit) as pool:
        # the heavy close frames are spread among the processes by an interleaved order
        for i, r_ in enumerate(pool.imap_unordered(_frame, keys, chunksize=4)):
            res.append(r_)
            if (i + 1) % 400 == 0:
                print(f"  {i+1} of {len(keys)} frames drawn, {time.time()-t1:.0f} s", flush=True)
    t_render = time.time() - t1
    print(f"{len(res)} frames drawn in {t_render:.0f} s ({t_render/len(res):.2f} s a frame, {WORKERS} processes)")
    if test:
        print("test frames in", FRAMES)
        return 0
    ends = sorted(v for (kind, k), v in res if kind == "y" and v is not None)
    assert [e[0] for e in ends] == YEARS and all(e[1] == e[2] == int(c.T.total[e[0]]) for e in ends)
    print("ASSERT OK: at each of the 127 year ends, living dots drawn = the number shown = the table's total")
    tail = {k: v for (kind, k), v in res if kind == "t"}
    assert tail[ZOOM][3] == 1.0 and all(tail[k][3] == 1.0 for k in range(ZOOM, ZOOM + 1 + PAN)) and abs(tail[541][3] - opacity_for(N_HIGH)) < 1e-12
    assert tail[541][2] == int(c.T.total[2025])
    print(f"ASSERT OK: opacity 1 on the close hold and the pan; the zoom out returns to the wide frame's width, opacity and all {tail[541][2]:,} dots; "
          f"dots in view: close hold {tail[ZOOM][2]:,}, pan quarter {tail[ZOOM + 1 + 45][2]:,}, middle {tail[ZOOM + 1 + 90][2]:,}, three quarters "
          f"{tail[ZOOM + 1 + 135][2]:,}, end {tail[ZOOM + PAN][2]:,}")
    seq = [FRAMES / f"y_{k:05d}.png" for k in range(k_first + 1)]
    hold = [FRAMES / f"h_{j:05d}.png" for j in range(1, PULSE_FRAMES + 1)] + [FRAMES / f"h_{PULSE_FRAMES:05d}.png"] * (FIRST_HOLD - 1 - PULSE_FRAMES)
    assert len(hold) == 89
    seq += hold
    seq += [FRAMES / f"y_{k:05d}.png" for k in range(k_first + 1, N_YEAR)]
    seq += [FRAMES / f"y_{N_YEAR - 1:05d}.png"] * END_HOLD
    t_ = lambda k: FRAMES / f"t_{k:05d}.png"
    seq += [t_(k) for k in range(ZOOM)]
    seq += [t_(ZOOM)] * CLOSE_HOLD
    seq += [t_(ZOOM + 1 + k) for k in range(PAN)]
    seq += [t_(ZOOM + PAN)] * PAN_HOLD
    seq += [t_(ZOOM + 1 + PAN + k) for k in range(ZOOM)]
    seq += [t_(len(cam) - 1)] * LAST_HOLD
    parts = [("opening", N_OPEN), ("years 1899-2025, 15 frames a year", N_YEAR), ("added hold on the first automobile", FIRST_HOLD - 1),
             ("hold, end of 2025", END_HOLD), ("zoom in", ZOOM), ("hold on the pan's first view", CLOSE_HOLD), ("pan", PAN),
             ("hold after the pan", PAN_HOLD), ("zoom out", ZOOM), ("last hold", LAST_HOLD), ("closing card", N_CLOSE)]
    n_total = sum(n for _, n in parts)
    assert tuple(n for _, n in parts) == FROZEN and n_total == 3075
    assert len(seq) == n_total - N_OPEN - N_CLOSE
    for i, src in enumerate(seq):
        shutil.copyfile(src, FRAMES / f"f_{N_OPEN + i:05d}.png")
    print(f"ASSERT OK: the eleven parts are the frozen ones {FROZEN} = {n_total} frames = {n_total/FPS:.2f} s")
    acc, idx = 0, {}
    for name, n in parts:
        idx[name] = acc
        acc += n
    idx["years with the hold"] = N_OPEN
    idx["hold, end of 2025"] = N_OPEN + N_YEAR + FIRST_HOLD - 1
    a2 = idx["hold, end of 2025"]
    starts = {"hold, end of 2025": a2, "zoom in": a2 + 60, "close hold": a2 + 240, "pan": a2 + 300, "pan hold": a2 + 481, "zoom out": a2 + 511,
              "last hold": a2 + 691, "closing": a2 + 781}
    assert starts["closing"] + N_CLOSE == n_total
    yframe = lambda k: N_OPEN + k + (FIRST_HOLD - 1 if k > k_first else 0)
    print("start frames: opening 0; years 180; first automobile's dot at frame " + str(N_OPEN + k_first) + f" (held to {N_OPEN + k_first + FIRST_HOLD - 1}); " +
          "; ".join(f"{k} {v}" for k, v in starts.items()))
    make_opening()
    make_closing(N_OPEN + len(seq))
    assert len(list(FRAMES.glob("f_*.png"))) == n_total
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    for crf in ((16,) if MASTER else (18, 20, 22, 24, 26, 28)):
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FRAMES / "f_%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", str(crf), "-preset", "slow" if MASTER else "medium", "-an", "-movflags", "+faststart", str(MP4)], check=True)
        mib = MP4.stat().st_size / 2 ** 20
        print(f"encoded at crf {crf}, preset {'slow' if MASTER else 'medium'}: {mib:.1f} MiB" + ("" if (mib < 30 or MASTER) else " (not under 30 MiB)"))
        if mib < 30:
            break
    pr = subprocess.run([shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                         "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames:format=duration,size", "-of", "default=nw=1", str(MP4)],
                        check=True, capture_output=True, text=True).stdout
    print("ffprobe:", " ".join(pr.split()))
    info = dict(line.split("=") for line in pr.split())
    assert (info["width"], info["height"]) == (("1920", "1080") if MASTER else ("960", "540")) and int(info["nb_read_frames"]) == n_total and abs(float(info["duration"]) - 102.5) < 0.05
    assert MASTER or int(info["size"]) < 30 * 2 ** 20
    if MASTER:
        import hashlib
        shutil.copyfile(MP4, RAID_COPY)
        h1, h2 = (hashlib.sha256(open(q, "rb").read()).hexdigest() for q in (MP4, RAID_COPY))
        assert h1 == h2
        print(f"copy on the Pegasus: {RAID_COPY}; sha256 of both {h1}")
    # the frames asked for, copied from the frame files (the pictures that were encoded)
    fr = OUTDIR / ("round4_frames_png_source" if MASTER else "round3_frames")
    fr.mkdir(exist_ok=True)
    pick = [("00_frame0_title", 0), ("01_first_automobile_hold", N_OPEN + k_first + 45)]
    pick += [(f"{i+2:02d}_{y}_mid_year", yframe((y - 1899) * 15 + 7)) for i, y in enumerate((1930, 1945, 1956, 1958, 1975, 1990, 2005, 2024))]
    pick += [("10_hold_end_2025", a2 + 30), ("11_zoom_in_middle", a2 + 60 + 90), ("12_pan_start", a2 + 240 + 30), ("13_pan_quarter", a2 + 300 + 45),
             ("14_pan_middle", a2 + 300 + 90), ("15_pan_three_quarters", a2 + 300 + 135), ("16_pan_end", a2 + 481 + 15), ("17_zoom_out_middle", a2 + 511 + 90),
             ("18_closing_card", n_total - 30)]
    rows = []
    for name, f in pick:
        shutil.copyfile(FRAMES / f"f_{f:05d}.png", fr / f"{name}_f{f:05d}.png")
        rows.append(dict(still=f"{name}_f{f:05d}.png", frame=f, seconds=round(f / FPS, 2)))
    pd.DataFrame(rows).to_csv(HERE / "round3_extracted_frames.csv", index=False)
    print("extracted: " + "; ".join(f"{r['still']} ({r['seconds']} s)" for r in rows))
    if "--keep-frames" not in sys.argv:
        shutil.rmtree(FRAMES)
        print("frames deleted")
    print(f"run time {time.time()-t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
