#!/usr/bin/env python
"""Builder P: stills of the enhanced region video's path (called by build_path.py; not run on its own).

The frames are drawn by the POSTED video's own code, imported and not changed: build_video_region.draw_frame (header,
strip, markers, scale bar, north arrow, the detailed OpenStreetMap underlay, land outside the 82 tinted and hatched),
with the dots of dots_region_r2.parquet living at the end of 2025 (birth <= 2026 < death), opaque, in the posted navy.
What differs from the posted close views, stated in P_report.md: the road followed is emphasized on every leg (the
posted views emphasized the A-15, the road they followed); the street names are placed for each still's own view (the
video placed them once for the whole strip at one scale); the dots' radius grows with the square root of the zoom from
the posted close view (1.0 px at 18 km), at most 2.0 px (the island video's close view). The whole-territory still is
the posted last-hold frame with the camera path drawn over it and its legs numbered (drawn after the posted frame's
own checks, through a figure class that adds them just before saving).
"""
import sys
sys.dont_write_bytecode = True
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parents[1] / "video"                          # region/video (read only)
sys.path.insert(0, str(VIDEO))

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
import matplotlib.pyplot as _plt
from matplotlib import patheffects
from matplotlib.figure import Figure

import build_video_region as bv            # the posted video's frame code
R2, R1, A, U = bv.R2, bv.R1, bv.A, bv.U

OUT = Path("VLR_OUT/region_enhanced/path")   # placeholder VLR_OUT: the folder of outputs (stills)
CLOSE_REF_W, CLOSE_REF_R, R_MAX = 18_000.0, 1.0, 2.0


class HookFig(Figure):
    hook = None

    def savefig(self, *a, **k):
        if HookFig.hook is not None:
            HookFig.hook(self)
        return super().savefig(*a, **k)


bv.plt = SimpleNamespace(figure=lambda *a, **k: _plt.figure(*a, FigureClass=HookFig, **k), close=_plt.close)


def radius_for(w):
    return float(min(R_MAX, CLOSE_REF_R * np.sqrt(CLOSE_REF_W / w)))


def width_text(w):
    return f"{w/1000:.0f}" if w >= 20_000 else f"{w/1000:.1f}".rstrip("0").rstrip(".")


def render(st, say, ok):
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    c = R2.load()
    ok(np.allclose(c.centre, st["centre"]), "stills: the turn's centre is the posted video's (the centroid of the island's land)")
    xl, yl, m_w = R2.full_view(c)
    ok(abs((xl[1] - xl[0]) - st["w_full"]) < 1e-6 and np.allclose(A.rot(np.array([st["c0"]]), c.centre)[0], [(xl[0] + xl[1]) / 2, (yl[0] + yl[1]) / 2]),
       "stills: the whole-territory view equals the posted one (render_region_stills_r2.full_view)")
    alive = (c.birth <= 2026.0) & (c.death > 2026.0)
    n = int(c.T.total[2025])
    ok(int(alive.sum()) == n == 2_577_078, f"stills: {n:,} dots living at the end of 2025 = the table's total")
    legs_ways = gpd.read_parquet(bv.CACHE.parent / "region_enhanced" / "legs_ways_32188.parquet")
    a15_t = c.a15                                  # the posted emphasis: the A-15 north of the A-40 (cache/region/a15_32188.parquet)
    city_t = shapely.transform(shapely.union_all(legs_ways.geometry.values[1:]), lambda q: A.rot(q, c.centre))
    road_t = shapely.union_all([a15_t, city_t])
    c.a15 = road_t                                 # the road followed, emphasized: the posted A-15 + legs 2-5 cut to the legs
    path_t = shapely.transform(st["path"], lambda q: A.rot(q, c.centre))
    start_t = np.asarray(path_t.coords[0])
    bv._g.update(c=c, status=bv.status_table(c.T))
    bv._g["codes"] = [bv._g["status"][y][2] for y in bv.YEARS]
    U.BUILDINGS_BELOW_M = 1e9
    cp = st["cp"]
    pan0, N, tj, sc, sj = st["pan0"], st["N"], st["tj"], st["sc"], st["sj"]
    near = lambda s: pan0 + int(np.argmin(np.abs(sj - s)))
    views = [("b1_pan_first_frame", "the pan's first frame (Mirabel's limit with Saint-Jérôme)", pan0),
             ("b2_a15_midpoint", "the A-15 leg's midpoint", near(st["bounds"][1] / 2)),
             ("b3_narrowing_end_a40", "the end of the narrowing, at the A-15/A-40 junction", pan0 + int(np.argmin(np.abs(tj - sc["tc"][1])))),
             ("b4_decarie_at_sherbrooke", "the Autoroute Décarie at rue Sherbrooke", pan0 + int(np.argmin(np.abs(tj - sc["tc"][3])))),
             ("b5_sherbrooke_at_parc", "rue Sherbrooke at avenue du Parc", pan0 + int(np.argmin(np.abs(tj - sc["tc"][4])))),
             ("b6_pan_last_frame", "the pan's last frame (avenue du Parc at rue Jean-Talon Ouest)", pan0 + N - 1)]
    specs = []
    for tag, label, f in views:
        r = cp.iloc[f]
        assert int(r.frame) == f
        ct = A.rot(np.array([[r.cx, r.cy]]), c.centre)[0]
        xlim, ylim = bv.view_of(ct, float(r.width_m))
        specs.append((tag, label, f, xlim, ylim, float(r.width_m)))
    boxes = []
    for *_, xlim, ylim, w in specs:
        cr = R1.unrot(np.array([[xlim[0], ylim[0]], [xlim[1], ylim[0]], [xlim[1], ylim[1]], [xlim[0], ylim[1]]]), c.centre)
        boxes.append((cr[:, 0].min() - 300, cr[:, 1].min() - 300, cr[:, 0].max() + 300, cr[:, 1].max() + 300))
    t = time.time()
    osm = R1.load_osm(c, boxes)
    wa = gpd.read_parquet(bv.CACHE / "osm_region_water_all_32188.parquet")
    need = shapely.union_all([shapely.box(*b) for b in boxes])
    wg = np.array([R1.turned(g_, c.centre) for g_ in wa.geometry.values[wa.intersects(need).to_numpy()]], dtype=object)
    water_t = SimpleNamespace(geoms=wg, tree=shapely.STRtree(wg))
    say(f"stills: detailed map for the six views: {len(osm.lines):,} lines, " + ", ".join(f"{k} {v:,}" for k, v in osm.polys.kind.value_counts().items())
        + f" ({time.time()-t:.0f} s)")
    bv._g["osm"] = osm
    lw_ref = 0.60 * 17 * len(R2.OUTSIDE_LABEL) * (bv.WF / R2.MAP["width"])
    lh_ref = 1.7 * 17 * (bv.WF / R2.MAP["width"])
    rows, files = [], []
    HookFig.hook = None
    for tag, label, f, xlim, ylim, w in specs:
        t = time.time()
        m = w / R2.MAP["width"]
        bar = A.nice_bar(w)
        bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - (R2.MAP["height"] - 16) * m, xlim[0] + 1894 * m, ylim[1] - (R2.MAP["height"] - 66) * m)
        parts, outside = R2.outside_patches(c, xlim, ylim, water_t)
        lw, lh = 0.60 * 17 * len(R2.OUTSIDE_LABEL) * m, 1.7 * 17 * m
        labels, keep = [], [bar_box.bounds]
        vb = shapely.box(xlim[0], ylim[0], xlim[1], ylim[1])
        road = shapely.buffer(road_t.intersection(vb), 300.0)
        for g_ in sorted(parts, key=lambda g_: -g_.area):        # as render_region_stills_r2.close_stills
            if g_.area < 3 * lw * lh:
                continue
            shapely.prepare(g_)
            gb = g_.bounds
            gx, gy = np.meshgrid(np.arange(gb[0] + lw / 2, gb[2] - lw / 2, lw / 4), np.arange(gb[1] + lh, gb[3] - lh, lh))
            if gx.size == 0:
                continue
            bx = shapely.box(gx.ravel() - lw / 2 - 40, gy.ravel() - lh / 2 - 40, gx.ravel() + lw / 2 + 40, gy.ravel() + lh / 2 + 40)
            okk = shapely.contains(g_, bx) & ~shapely.intersects(bx, road) & ~shapely.intersects(bx, bar_box)
            cand = np.column_stack([gx.ravel(), gy.ravel()])[okk]
            if len(cand) == 0:
                continue
            dedge = shapely.distance(shapely.boundary(g_), shapely.points(cand))
            got = []
            for j in np.argsort(-dedge):
                if all(np.hypot(*(cand[j] - q)) >= 7000 * w / bv.WF for q in got):
                    got.append(cand[j])
                if len(got) == 3:
                    break
            for q in got:
                labels.append((q[0], q[1])); keep.append((q[0] - lw / 2, q[1] - lh / 2, q[0] + lw / 2, q[1] + lh / 2))
        a15_labels = [start_t]
        seg = a15_t.intersection(shapely.box(xlim[0] + 60 * m, ylim[0] + 60 * m, xlim[1] - 60 * m, ylim[1] - 60 * m))
        pieces = [g_ for g_ in shapely.get_parts(seg) if g_.geom_type == "LineString" and g_.length > 0]
        if pieces and np.hypot(*(start_t - [(xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2])) > 0.2 * w:
            longest = max(pieces, key=lambda g_: g_.length)
            for fq in (0.5, 0.3, 0.7, 0.15, 0.85):
                lp = longest.interpolate(fq, normalized=True)
                lbox = shapely.box(lp.x, lp.y - 14 * m, lp.x + 90 * m, lp.y + 14 * m)
                if not any(lbox.intersects(shapely.box(*k_)) for k_ in keep):
                    a15_labels.append(np.array([lp.x, lp.y])); keep.append(lbox.bounds)
                    break
        names, dropped = U.strip_names(osm, (xlim[0], ylim[0], xlim[1], ylim[1]), m, keep_clear=keep)
        bv._g.update(out_parts=parts, out_labels=labels, lw=lw_ref, lh=lh_ref, names=names, a15_labels=a15_labels)
        rad = radius_for(w)
        layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, rad), 1.0, edge="linear")
        out = OUT / f"{tag}.png"
        bv.draw_frame(2025, n, 2025, xlim, ylim, layer, out, 0.0, 1.0, f"the view is {width_text(w)} km wide", R1.CREDIT_MAP,
                      markers=(), half=False, names_a=1.0, bld_a=1.0)
        inview = alive & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
        pools = {p: int((inview & (c.pool == p)).sum()) for p in "MRLC"}
        r = cp.iloc[f]
        rows.append(dict(still=out.name, what=label, camera_plan_frame=f, pan_frame=f - pan0, leg=r.leg, lat=round(r.lat, 5), lon=round(r.lon, 5),
                         width_km=round(w / 1000, 3), metres_a_pixel=round(m, 2), dot_radius_px=round(rad, 2), dots_in_view=int(inview.sum()),
                         montreal_M=pools["M"], rest_of_island_R=pools["R"], laval_L=pools["L"], ring_C=pools["C"],
                         outside_82_pct_of_view=round(100 * outside.area / (w * (ylim[1] - ylim[0])), 1) if not outside.is_empty else 0.0,
                         street_names=len(names), names_dropped=len(dropped)))
        files.append(out.name)
        say(f"   still {out.name}: {label}; frame {f} (pan frame {f-pan0}); {w/1000:.3f} km wide, dots radius {rad:.2f} px; "
            f"{int(inview.sum()):,} dots in view (M {pools['M']:,}, R {pools['R']:,}, L {pools['L']:,}, C {pools['C']:,}); "
            f"{len(names)} street names ({len(dropped)} not placed) ({time.time()-t:.0f} s)")

    # (a) the whole-territory frame as posted (the last hold), the path drawn and the legs numbered
    xlim, ylim, m = xl, yl, m_w
    bv._g.update(out_parts=[], out_labels=[], names=[], a15_labels=[start_t])
    layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, bv.RADIUS), bv.opacity_for(n), edge="linear")
    xy = np.asarray(path_t.coords)
    bnd = st["bounds"]
    s_all = np.r_[0.0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    mids = {k: np.array([np.interp((bnd[k - 1] + bnd[k]) / 2, s_all, xy[:, 0]), np.interp((bnd[k - 1] + bnd[k]) / 2, s_all, xy[:, 1])]) for k in range(1, 6)}
    corners_t = [np.array([np.interp(bnd[k], s_all, xy[:, 0]), np.interp(bnd[k], s_all, xy[:, 1])]) for k in range(1, 5)]
    px = lambda q: np.array([(q[0] - xlim[0]) / m, R2.MAP_TOP + (ylim[1] - q[1]) / m])
    # label places (pixels of the frame), chosen by eye on the first render: leg 1 left of the A-15, legs 2-5 fanned out
    OFF = {1: (-70, 0), 2: (-68, -36), 3: (-70, 44), 4: (44, 56), 5: (76, -12)}
    LEGEND = ["The pan of the enhanced video (proposed path):",
              "1  Autoroute 15, southbound: view 6.8 km wide, 2.5 km/s",
              "2  Autoroute 40, westbound",
              "3  Autoroute Décarie, southbound",
              "4  rue Sherbrooke, eastbound",
              "5  avenue du Parc, northbound (to rue Jean-Talon)",
              "2 to 5: view 3.4 km wide, 1.25 km/s",
              f"{st['path'].length/1000:.1f} km; {N} frames ({N/30:.1f} s) at 30 a second"]
    placed = {}

    def hook(fig):
        ax = fig.axes[0]
        ax.plot(xy[:, 0], xy[:, 1], color=R2.A15_COLOUR, lw=2.2, zorder=5, solid_capstyle="round",
                path_effects=[patheffects.withStroke(linewidth=4.0, foreground="white")])
        for q in corners_t:
            ax.plot([q[0]], [q[1]], "o", ms=4.5, mfc="white", mec=bv.INK, mew=1.0, zorder=5.5)
        for k in range(1, 6):
            p = px(mids[k]); dx, dy = OFF[k]
            lp = p + np.array([dx, dy])
            lab = np.array([xlim[0] + lp[0] * m, ylim[1] - (lp[1] - R2.MAP_TOP) * m])
            ax.plot([mids[k][0], lab[0]], [mids[k][1], lab[1]], color=bv.INK, lw=0.9, zorder=5.6)
            ax.text(lab[0], lab[1], str(k), fontsize=17 * 72 / bv.DPI, weight="bold", color=bv.INK, ha="center", va="center", zorder=6,
                    bbox=dict(boxstyle="circle,pad=0.28", facecolor="white", edgecolor=R2.A15_COLOUR, linewidth=1.6))
            placed[k] = lp
        y = R2.MAP_TOP + 14
        for i, line in enumerate(LEGEND):
            fig.text(24 / bv.W, 1 - y / bv.H, line, fontsize=(17 if i else 18) * 72 / bv.DPI, color=bv.INK, va="top", ha="left",
                     weight="bold" if i == 0 else "normal",
                     path_effects=[patheffects.withStroke(linewidth=3, foreground="white")])
            y += 25
    HookFig.hook = hook
    outa = OUT / "a_whole_territory_path.png"
    bv.draw_frame(2025, n, 2025, xlim, ylim, layer, outa, 1.0, 0.0, f"the view is {(xlim[1]-xlim[0])/1000:.0f} km wide", R1.CREDIT,
                  markers=bv.markers_at(2026.0), half=False)
    HookFig.hook = None
    say(f"   still {outa.name}: the whole-territory frame as posted (end of 2025, opacity {bv.opacity_for(n):.3f}, radius {bv.RADIUS} px, "
        f"{(xlim[1]-xlim[0])/1000:.0f} km wide) with the camera path and its legs numbered; label places in pixels "
        + ", ".join(f"{k} ({v[0]:.0f}, {v[1]:.0f})" for k, v in placed.items()))
    pd.DataFrame(rows).to_csv(HERE / "stills_close_views.csv", index=False)
    sheet([outa.name] + files, OUT / "c_contact_sheet_seven.png",
          "Enhanced region video, the pan's path: (a) the whole territory; (b1-b6) six close views, end of 2025 (proposals)")
    say(f"stills: done in {time.time()-t0:.0f} s; {OUT}")


def sheet(files, out, title):
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(OUT / f).convert("RGB") for f in files]
    tw, th = 960, 540
    cols = 2
    rows = int(np.ceil(len(ims) / cols))
    lab = 34
    sh = Image.new("RGB", (cols * tw, rows * (th + lab) + 44), "white")
    d = ImageDraw.Draw(sh)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except Exception:
        font = ImageFont.load_default()
    d.text((12, 8), title, fill="black", font=font)
    for i, (im, f) in enumerate(zip(ims, files)):
        x, y = (i % cols) * tw, 44 + (i // cols) * (th + lab)
        sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 12, y + 4), f, fill="black", font=font)
    sh.save(out)
