#!/usr/bin/env python
"""Builder C, phase 1: STILLS of the enhanced region video with the dots coloured by fuel class
(region/PROTOCOL_region_video_enhanced.md, sections 4 and 12; the classes from assign_classes.py). Proposals for the
owner; no video is rendered.

The frame is the POSTED video's own code, imported and not changed: build_video_region.draw_frame (header, strip,
markers, scale bar, north arrow, detailed OpenStreetMap underlay in the close view), set up as the posted draw_year
(wide) and draw_tail / builder P's stills (close). What is new, and only this:
  - the dot layer: per pixel, the coverage of each class (A.dot_cover, the posted kernel) n_other, n_hybrid, n_bev;
    colour = the mean of the class colours weighted by their coverage (the RULED mixing; plain sRGB values of the hex
    colours); opacity = the posted rule on the total coverage n (A.dot_layer's formula: 1 - (1 - a)^n, linear under
    one dot, a = the posted opacity for the number shown; a = 1 in the close view), so it is independent of drawing
    order; with every dot « other » the layer equals the posted one to floating-point rounding (asserted);
  - a small legend (three swatches and their labels) at the top left of the map box, added just before saving
    (after the posted frame's own checks, as builder P's stills; its own checks here).
Colours (ruled, provisional): other #1b3a6b (the posted navy), hybrid #f47230, bev #00b894.
Stills: the wide view at the ends of 2011, 2016, 2020, 2025 (data time t = Y + 1, the year's last frame, as the posted
draw_year); the close view centred on avenue du Parc at rue Sherbrooke (builder P's corner 4, the shared vertex of the
two streets), end of 2025, 3.399 km wide (the island's close view and builder P's city views), dots of radius 2.0 px at
opacity 1, the detailed underlay with buildings and street names; a VARIANT of the close view with the road followed
emphasized in the posted orange, as ruled for the pan (section 13, point 3), to show it beside the hybrid orange;
deuteranopia and protanopia simulations (Machado, Oliveira and Fernandes 2009, severity 1.0, on linear RGB) of the
2025 wide still and the close view; a contact sheet.

Run: python region/enhanced/colour/stills_colour.py
"""
import sys
sys.dont_write_bytecode = True
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parents[1] / "video"                      # region/video (read only)
sys.path.insert(0, str(VIDEO))

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
import matplotlib.pyplot as _plt
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.patches import Ellipse, Rectangle

import build_video_region as bv            # the posted video's frame code
R2, R1, A, U = bv.R2, bv.R1, bv.A, bv.U

OUT = Path("VLR_OUT/region_enhanced/colour")   # placeholder VLR_OUT: the folder of outputs (stills)
CACHE = bv.CACHE                                       # cache/region
EVENTS = CACHE.parent / "region_enhanced" / "classes" / "dot_class_events.parquet"
CLS = ["other", "hybrid", "bev"]
COLOURS = {"other": "#1b3a6b", "hybrid": "#f47230", "bev": "#00b894"}
LABELS = {"other": "gasoline, diesel and other", "hybrid": "hybrid (incl. plug-in)", "bev": "battery-electric"}
WIDE_YEARS = [2011, 2016, 2020, 2025]
CLOSE_W, CLOSE_R = 3_399.0, 2.0
PARC_SHERBROOKE = (45.50836, -73.57128)                # builder P's corner 4 (path_corners.csv), the shared vertex of the two streets
LEG_X, LEG_Y, LEG_PX, LEG_PITCH, LEG_SW = 28, R2.MAP_TOP + 14, 18, 28, 16
# Machado, Oliveira and Fernandes (2009), severity 1.0, for linear RGB
MACHADO = {"deuteranopia": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
           "protanopia": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]])}
assert bv.DOT_COLOUR.lower() == COLOURS["other"] and not bv.MASTER
LOG = []


def say(s=""):
    print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    assert cond, msg
    say(f"ASSERT OK: {msg}")


class HookFig(Figure):
    hook = None

    def savefig(self, *a, **k):
        if HookFig.hook is not None:
            HookFig.hook(self)
        return super().savefig(*a, **k)


bv.plt = SimpleNamespace(figure=lambda *a, **k: _plt.figure(*a, FigureClass=HookFig, **k), close=_plt.close)


def class_at(n_rows, er, et, ec, T):
    """The class code of every row at data time T: the class of its last event with t <= T, else « other »."""
    sel = et <= T
    r_, c_ = er[sel], ec[sel]
    last = np.r_[r_[1:] != r_[:-1], True] if len(r_) else np.zeros(0, bool)
    state = np.zeros(n_rows, dtype=np.int8)
    state[r_[last]] = c_[last]
    return state


def colour_layer(covers, a, edge="linear"):
    """covers: the three coverage arrays (other, hybrid, bev). The ruled mixing."""
    n = covers[0] + covers[1] + covers[2]
    rgba = np.empty(n.shape + (4,), dtype=np.float32)
    rgb = np.zeros(n.shape + (3,), dtype=np.float64)
    for cv, k in zip(covers, CLS):
        rgb += cv[..., None].astype(np.float64) * np.array(to_rgb(COLOURS[k]))
    pos = n > 0
    rgba[..., :3] = to_rgb(COLOURS["other"])
    rgba[pos, :3] = (rgb[pos] / n[pos, None]).astype(np.float32)
    rgba[..., 3] = A.dot_layer(n, a, edge=edge)[..., 3]          # the posted opacity of the total coverage
    return rgba


def legend_hook(where_box=True):
    """Three swatches and their labels at the top left of the map box (figure pixels)."""
    placed = {}

    def hook(fig):
        r = fig.canvas.get_renderer()
        texts = []
        for i, k in enumerate(CLS):
            yc = LEG_Y + LEG_PITCH * i + LEG_PITCH / 2
            fig.add_artist(Ellipse(((LEG_X + LEG_SW / 2) / bv.W, 1 - yc / bv.H), LEG_SW / bv.W, LEG_SW / bv.H, transform=fig.transFigure,
                                   facecolor=COLOURS[k], edgecolor="none", zorder=20))
            t = fig.text((LEG_X + LEG_SW + 10) / bv.W, 1 - yc / bv.H, LABELS[k], fontsize=LEG_PX * 72 / bv.DPI, color=bv.INK, va="center",
                         ha="left", zorder=21)
            texts.append(t)
        fig.canvas.draw()
        ext = [t.get_window_extent(r) for t in texts]
        x1 = max(e.x1 for e in ext)
        box = (LEG_X - 10, LEG_Y - 6, x1 + 12, LEG_Y + 3 * LEG_PITCH + 6)       # pixels from the top left
        if where_box:
            fig.add_artist(Rectangle((box[0] / bv.W, 1 - box[3] / bv.H), (box[2] - box[0]) / bv.W, (box[3] - box[1]) / bv.H,
                                     transform=fig.transFigure, facecolor="white", edgecolor="#bbbbbb", linewidth=0.6, alpha=0.88, zorder=19))
        # checks: inside the map box; no other text of the frame overlaps the legend's box
        assert box[1] >= R2.MAP_TOP and box[3] <= R2.MAP_BOTTOM and box[0] >= 0 and box[2] <= bv.W, box
        for t in fig.findobj(matplotlib.text.Text):
            if t in texts or not t.get_text().strip() or not t.get_visible():
                continue
            e = t.get_window_extent(r)
            top, bot = bv.H - e.y1, bv.H - e.y0
            if e.width == 0 or e.x1 < 0 or e.x0 > bv.W or bot < 0 or top > bv.H:
                continue
            assert e.x1 <= box[0] or e.x0 >= box[2] or bot <= box[1] or top >= box[3], ("a text under the legend", t.get_text()[:30])
        for t in texts:
            assert t.get_fontsize() * bv.DPI / 72 >= 15 - 1e-6
        placed["box"] = box
    return hook, placed


def simulate(png, kind, out):
    from PIL import Image
    im = np.asarray(Image.open(png).convert("RGB")).astype(np.float64) / 255.0
    lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)
    sim = np.clip(lin @ MACHADO[kind].T, 0.0, 1.0)
    srgb = np.where(sim <= 0.0031308, 12.92 * sim, 1.055 * np.power(sim, 1 / 2.4) - 0.055)
    Image.fromarray(np.clip(srgb * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGB").save(out)


def simulate_hex(h, kind):
    c = np.array(to_rgb(h))
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    sim = np.clip(MACHADO[kind] @ lin, 0, 1)
    s = np.where(sim <= 0.0031308, 12.92 * sim, 1.055 * np.power(sim, 1 / 2.4) - 0.055)
    return "#" + "".join(f"{int(round(v * 255)):02x}" for v in s)


def pixel_stats(covers, layer):
    n = covers[0] + covers[1] + covers[2]
    carry = n >= 1.0
    share = np.where(n > 0, (covers[1] + covers[2]) / np.where(n > 0, n, 1), 0)
    return dict(pixels_carrying_a_dot=int(carry.sum()),
                pct_of_those_with_hybrid_or_bev_share_ge_10=round(100 * float((share[carry] >= 0.10).mean()), 2) if carry.any() else 0.0,
                pct_of_those_with_hybrid_or_bev_share_ge_50=round(100 * float((share[carry] >= 0.50).mean()), 2) if carry.any() else 0.0,
                largest_hybrid_or_bev_share_on_a_dot_carrying_pixel=round(float(share[carry].max()), 3) if carry.any() else 0.0,
                median_opacity_dot_carrying=round(float(np.median(layer[..., 3][carry])), 3) if carry.any() else 0.0)


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    c = R2.load()
    N = len(c.birth)
    T = c.T
    E = pd.read_parquet(EVENTS)
    er, et = E.row.to_numpy(), E.t.to_numpy()
    ec = E.cls.cat.codes.to_numpy().astype(np.int8)
    ok(list(E.cls.cat.categories) == CLS and (np.diff(er) >= 0).all(), f"events read: {len(E):,} (sorted by row)")
    bv._g.update(c=c, status=bv.status_table(T))
    bv._g["codes"] = [bv._g["status"][y][2] for y in bv.YEARS]
    xl, yl, m_w = R2.full_view(c)
    ps = gpd.GeoSeries(gpd.points_from_xy([R2.START[1]], [R2.START[0]]), crs=4326).to_crs(32188).iloc[0]
    start_t = A.rot(np.array([[ps.x, ps.y]]), c.centre)[0]      # the posted A-15 label's place (the pan's start, pinned)
    rows, files = [], []

    # ---------------- wide stills
    bv._g.update(out_parts=[], out_labels=[], names=[], a15_labels=[start_t])
    for Y in WIDE_YEARS:
        t1 = time.time()
        t = Y + 1.0
        alive = (c.birth <= t) & (c.death > t)
        n = int(T.total[Y])
        assert int(alive.sum()) == n
        st = class_at(N, er, et, ec, t)
        covers = [A.dot_cover(c, alive & (st == q), xl, yl, bv.RADIUS) for q in range(3)]
        a = bv.opacity_for(n)
        layer = colour_layer(covers, a)
        if Y == WIDE_YEARS[0]:
            # the mixing with every dot « other » gives the posted layer (to floating-point rounding)
            ref = A.dot_layer(A.dot_cover(c, alive, xl, yl, bv.RADIUS), a, edge="linear")
            allo = colour_layer([covers[0] + covers[1] + covers[2], np.zeros_like(covers[0]), np.zeros_like(covers[0])], a)
            dcol, dop = float(np.abs(allo[..., :3] - ref[..., :3]).max()), float(np.abs(allo[..., 3] - ref[..., 3]).max())
            ok(dcol < 1e-6 and dop < 1e-5, f"with every dot « other » the mixed layer equals the posted A.dot_layer (largest difference: colour "
               f"{dcol:.1e}, opacity {dop:.1e}, on a 0-1 scale: floating-point sums of the three class covers)")
        hook, placed = legend_hook(where_box=False)
        HookFig.hook = hook
        out = OUT / f"wide_{Y}_end.png"
        bv.draw_frame(Y, n, t - 1, xl, yl, layer, out, 1.0, 0.0, f"the view is {(xl[1]-xl[0])/1000:.0f} km wide", R1.CREDIT,
                      markers=bv.markers_at(t), half=False)
        HookFig.hook = None
        cnt = np.bincount(st[alive], minlength=3)
        ps_ = pixel_stats(covers, layer)
        rows.append(dict(still=out.name, view="wide", year_end=Y, data_time=t, width_km=round((xl[1] - xl[0]) / 1000, 1), radius_px=bv.RADIUS,
                         opacity=round(a, 4), dots_in_view=int(alive.sum()), other=int(cnt[0]), hybrid=int(cnt[1]), bev=int(cnt[2]),
                         hybrid_or_bev_pct=round(100 * (cnt[1] + cnt[2]) / cnt.sum(), 3), **ps_, legend_box_px=placed["box"]))
        files.append(out.name)
        say(f"   {out.name}: {n:,} dots (other {cnt[0]:,}, hybrid {cnt[1]:,}, bev {cnt[2]:,}; {rows[-1]['hybrid_or_bev_pct']} % not navy); "
            f"opacity {a:.4f}; dot-carrying pixels {ps_['pixels_carrying_a_dot']:,}, of which {ps_['pct_of_those_with_hybrid_or_bev_share_ge_10']} % "
            f"with a hybrid-or-bev share >= 10 % and {ps_['pct_of_those_with_hybrid_or_bev_share_ge_50']} % >= 50 % ({time.time()-t1:.0f} s)")

    # ---------------- close view(s), end of 2025
    t = 2026.0
    alive = (c.birth <= t) & (c.death > t)
    n = int(T.total[2025])
    st = class_at(N, er, et, ec, t)
    p = gpd.GeoSeries(gpd.points_from_xy([PARC_SHERBROOKE[1]], [PARC_SHERBROOKE[0]]), crs=4326).to_crs(32188).iloc[0]
    ct = A.rot(np.array([[p.x, p.y]]), c.centre)[0]
    xlim, ylim = bv.view_of(ct, CLOSE_W)
    m = CLOSE_W / R2.MAP["width"]
    cr = R1.unrot(np.array([[xlim[0], ylim[0]], [xlim[1], ylim[0]], [xlim[1], ylim[1]], [xlim[0], ylim[1]]]), c.centre)
    box_real = (cr[:, 0].min() - 300, cr[:, 1].min() - 300, cr[:, 0].max() + 300, cr[:, 1].max() + 300)
    t1 = time.time()
    osm = R1.load_osm(c, [box_real])
    wa = gpd.read_parquet(CACHE / "osm_region_water_all_32188.parquet")
    wg = np.array([R1.turned(g_, c.centre) for g_ in wa.geometry.values[wa.intersects(shapely.box(*box_real)).to_numpy()]], dtype=object)
    water_t = SimpleNamespace(geoms=wg, tree=shapely.STRtree(wg))
    parts, outside = R2.outside_patches(c, xlim, ylim, water_t)
    say(f"   close view: detailed map {len(osm.lines):,} lines, " + ", ".join(f"{k} {v:,}" for k, v in osm.polys.kind.value_counts().items())
        + f"; land outside the 82 in view {outside.area/1e6 if not outside.is_empty else 0:.3f} km2 ({time.time()-t1:.0f} s)")
    bv._g["osm"] = osm
    U.BUILDINGS_BELOW_M = 1e9
    bar = A.nice_bar(CLOSE_W)
    bar_box = (xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - (R2.MAP["height"] - 16) * m, xlim[0] + 1894 * m, ylim[1] - (R2.MAP["height"] - 66) * m)
    # the legend's ground (pixels -> turned metres), kept clear of street names; its width measured on a probe figure
    fig = _plt.figure(figsize=(bv.W / bv.DPI, bv.H / bv.DPI), dpi=bv.DPI)
    rr = fig.canvas.get_renderer()
    lw_px = max(fig.text(0, 0, LABELS[k], fontsize=LEG_PX * 72 / bv.DPI).get_window_extent(rr).width for k in CLS)
    _plt.close(fig)
    lx1 = LEG_X + LEG_SW + 10 + lw_px + 12 + 8
    leg_box = (xlim[0] + (LEG_X - 18) * m, ylim[1] - (LEG_Y + 3 * LEG_PITCH + 14 - R2.MAP_TOP) * m, xlim[0] + lx1 * m, ylim[1] - (LEG_Y - 14 - R2.MAP_TOP) * m)
    names, dropped = U.strip_names(osm, (xlim[0], ylim[0], xlim[1], ylim[1]), m, keep_clear=[bar_box, leg_box])
    covers = [A.dot_cover(c, alive & (st == q), xlim, ylim, CLOSE_R) for q in range(3)]
    layer = colour_layer(covers, 1.0)
    inview = alive & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
    cnt = np.bincount(st[inview], minlength=3)
    pools = {q: int((inview & (c.pool == q)).sum()) for q in "MRLC"}
    a15_posted = c.a15
    legs = gpd.read_parquet(CACHE.parent / "region_enhanced" / "legs_ways_32188.parquet")
    city_t = shapely.transform(shapely.union_all(legs.geometry.values[1:]), lambda q: A.rot(q, c.centre))
    for tag, road in (("", a15_posted), ("_variant_road_followed_in_orange", shapely.union_all([a15_posted, city_t]))):
        c.a15 = road
        bv._g.update(out_parts=parts, out_labels=[], names=names, a15_labels=[start_t], lw=0.0, lh=0.0)
        hook, placed = legend_hook(where_box=True)
        HookFig.hook = hook
        out = OUT / f"close_parc_sherbrooke_2025_end{tag}.png"
        bv.draw_frame(2025, n, 2025, xlim, ylim, layer, out, 0.0, 1.0, "the view is 3.4 km wide", R1.CREDIT_MAP, markers=(), half=False,
                      names_a=1.0, bld_a=1.0)
        HookFig.hook = None
        ps_ = pixel_stats(covers, layer)
        rows.append(dict(still=out.name, view="close" + (" (variant: legs 2-5 and the A-15 emphasized in the posted orange)" if tag else ""),
                         year_end=2025, data_time=t, width_km=CLOSE_W / 1000, radius_px=CLOSE_R, opacity=1.0, dots_in_view=int(inview.sum()),
                         other=int(cnt[0]), hybrid=int(cnt[1]), bev=int(cnt[2]), hybrid_or_bev_pct=round(100 * (cnt[1] + cnt[2]) / cnt.sum(), 3),
                         **ps_, legend_box_px=placed["box"], montreal_M=pools["M"], rest_of_island_R=pools["R"], street_names=len(names),
                         names_dropped=len(dropped)))
        files.append(out.name)
        say(f"   {out.name}: {int(inview.sum()):,} dots in view (other {cnt[0]:,}, hybrid {cnt[1]:,}, bev {cnt[2]:,}; M {pools['M']:,}, R {pools['R']:,}); "
            f"{len(names)} street names ({len(dropped)} not placed)")
    c.a15 = a15_posted

    # ---------------- colour-vision simulations
    sims = []
    for src in ("wide_2025_end.png", "close_parc_sherbrooke_2025_end.png"):
        for kind in ("deuteranopia", "protanopia"):
            out = OUT / src.replace(".png", f"_{kind}.png")
            simulate(OUT / src, kind, out)
            sims.append(out.name)
    for kind in MACHADO:
        say(f"   {kind} (Machado et al. 2009, severity 1.0): " + ", ".join(f"{k} {COLOURS[k]} -> {simulate_hex(COLOURS[k], kind)}" for k in CLS))
    pd.DataFrame(rows).to_csv(HERE / "stills_colour_check.csv", index=False)
    sheet(files + sims, OUT / "contact_sheet_colour.png",
          "Enhanced region video, fuel colours (proposals): wide 2011, 2016, 2020, 2025; close view Parc / Sherbrooke 2025 (and a variant); colour-vision simulations")
    say(f"   written: {OUT}")
    (HERE / "stills_colour_log.txt").write_text("\n".join(LOG) + "\n")
    print(f"run time {time.time()-t0:.0f} s")


def sheet(files, out, title):
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(OUT / f).convert("RGB") for f in files]
    tw, th, cols, lab = 960, 540, 2, 34
    nrow = int(np.ceil(len(ims) / cols))
    sh = Image.new("RGB", (cols * tw, nrow * (th + lab) + 44), "white")
    d = ImageDraw.Draw(sh)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    except Exception:
        font = ImageFont.load_default()
    d.text((12, 8), title, fill="black", font=font)
    for i, (im, f) in enumerate(zip(ims, files)):
        x, y = (i % cols) * tw, 44 + (i // cols) * (th + lab)
        sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 12, y + 4), f, fill="black", font=font)
    sh.save(out)


if __name__ == "__main__":
    sys.exit(main())
