"""The frame of the video: the map of the island turned 34 degrees clockwise, the dots, the header (year, number,
status), the label, the strip with the whole series, the base lines. `draw_frame` draws one 1920 x 1080 picture
and asserts that every text is drawn, inside the picture and at 15 px or more. Used by build_video_A3.py.

The video is an illustration; an interpolated value is a model, not a count and never a forecast.
One dot = one vehicle in every frame; the dots are composited as a picture at one opacity a (a pixel covered by n
dots has opacity 1 - (1 - a)^n).

Needs: the dots file written by place_dots_v12.py, the land layer (built here on first use from the municipal
limits less OpenStreetMap water and cached), the table of the value shown each year, tables/dots_by_year_check.csv.
See scripts/paths.py for the locations."""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
import shapely
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths

HERE = Path(__file__).resolve().parent
CACHE = paths.CACHE
DOTS = paths.DOTS
LAND = paths.LAND
LIMADMIN = paths.LIMADMIN
PBF = paths.OSM

W, H, DPI = 1920, 1080, 100
ROT_DEG = 34.0
WATER_MIN_M2 = 20_000      # OSM water bodies smaller than this are not cut out of the land
DOT_COLOUR = "#1b3a6b"
DOT_PX = 3.2               # dot diameter in pixels, the same at every scale
INK = "#222222"
GREY = "#555555"

LABEL_1 = ("Illustration. Each dot is placed at random near the island's buildings (today's), in proportion to "
           "registrations by postal area in 2024 and a modelled rate by census area; a registration places a vehicle "
           "at its owner's address, not where it is driven or parked; business vehicles are registered at a head "
           "office or a branch; where a postal area has more registrations than its households account for, the "
           "excess is placed on non-residential buildings.")
LABEL_2 = ("Between published counts the number is an interpolation (a model), not a count. The counts are of "
           "several kinds and are not one series. Before 2011 the dots are shared between the municipality of "
           "Montréal and the other municipalities by today's dwellings and the relation of 2011 (a model).")
SIGNATURE = "OpenMobilityData MTL"
LABEL_2_SIZE = 17          # px
STATUS_SIZE = 22           # px, the status line of the header
RIGHT_SIZE = 18            # px, the second line at the right of the header (the width of the view)
NUMBER_CHECK = False       # assert that the header's number has the same digits as the English format gives (set for French)
HEADER_CHECK = False       # assert that no two texts of the header overlap, nor any the north arrow (set for French)
# language: the English texts and number format by default; build_video_A3.py --lang=fr
# replaces these (and the module's other text constants) with the French ones
TXT = dict(published="published count at year end: {kind}",
           sum_rows="sum of published rows at year end: registrations by owner's place",
           caption_1899="automobile reported in the streets of Montréal",
           caption_early="automobiles on the island of Montréal (interpolated value)",
           caption="motor vehicles registered on the island of Montréal",
           legend_solid="solid: published count", legend_dashed="dashed: interpolated value",
           yticks=["0", "500,000", "1,000,000"])
KINDS = {}                 # kind of count as written in the record -> as drawn (empty: as written)
WRAP_SPLIT = None          # None: split on any white space; " ": on plain spaces only (keeps no-break spaces)


def fmt_int(n):
    return f"{n:,}"


LABEL_1_SIZE = 16.25       # px: the largest quarter-pixel size at which the first paragraph keeps two lines
SOURCE = ("Sources: Québec, Annuaire statistique; Dominion Bureau of Statistics; Régie de l'assurance automobile; "
          "SAAQ.")
CREDIT = ("Base: Ville de Montréal open data (assessment roll, municipal limits); shoreline © OpenStreetMap "
          "contributors.")
PUBLISHED, INTERPOLATED = "published count", "interpolated value (a model)"     # the status column of the table
MODEL = "interpolated value (no count found in the sources read)"
NO_COUNT = "no count found in the sources read"
FIRST = ("November 21, 1899: the first automobile reported in the streets of Montréal "
         "(La Patrie, November 22, 1899)")




def build_land():
    """Land = municipal polygons less OSM water; one row per municipality (the 19 boroughs dissolved)."""
    if LAND.exists():
        return gpd.read_parquet(LAND)
    t = time.time()
    lim = pyogrio.read_dataframe(paths.need(LIMADMIN)).to_crs(32188)
    assert len(lim) == 34
    lim["muni"] = np.where(lim.TYPE == "Arrondissement", "Montréal", lim.NOM)
    mun = lim.dissolve("muni").reset_index()[["muni", "geometry"]]
    assert len(mun) == 16
    b = lim.to_crs(4326).total_bounds
    wat = pyogrio.read_dataframe(paths.need(PBF), layer="multipolygons",
                                 bbox=(b[0] - 0.02, b[1] - 0.02, b[2] + 0.02, b[3] + 0.02),
                                 where="\"natural\"='water'", columns=["natural"]).to_crs(32188)
    wat["geometry"] = shapely.make_valid(wat.geometry.values)
    wat = wat[wat.area >= WATER_MIN_M2]
    water = shapely.union_all(wat.geometry.values)
    mun["geometry"] = [shapely.make_valid(g).difference(water) for g in mun.geometry.values]
    mun["land_km2"] = mun.area / 1e6
    mun.to_parquet(LAND)
    print(f"land built from limadmin less {len(wat)} OSM water bodies in {time.time()-t:.0f} s")
    return mun


def rot(xy, c):
    """Turn the map ROT_DEG clockwise about c."""
    th = np.radians(ROT_DEG)
    d = xy - c
    return np.column_stack([d[:, 0] * np.cos(th) + d[:, 1] * np.sin(th),
                            -d[:, 0] * np.sin(th) + d[:, 1] * np.cos(th)])


def geom_patch(geom, c, **kw):
    verts, codes = [], []
    polys = [p for p in shapely.get_parts(geom) if p.geom_type == "Polygon"]
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            xy = rot(np.asarray(ring.coords)[:, :2], c)
            verts.append(xy)
            codes.append(np.r_[MPath.MOVETO, np.full(len(xy) - 2, MPath.LINETO), MPath.CLOSEPOLY])
    return PathPatch(MPath(np.vstack(verts), np.concatenate(codes)), **kw)


_WRAPPED = {}


def save_fig(fig, out, half=False):
    """Save at 1920 x 1080, or (half) the same picture reduced to 960 x 540. The reduction is done on the drawn
    picture: saving at a lower dpi would lay the text out again, wider, and run it off the frame."""
    if not half:
        fig.savefig(out, dpi=DPI, facecolor="white")
        return
    from PIL import Image
    fig.canvas.draw()
    im = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    assert im.size == (W, H)
    im.resize((W // 2, H // 2), Image.LANCZOS).save(out)


def wrap(fig, text, x, y, width_px, size, **kw):
    """Greedy word wrap to a pixel width; returns the Text artist."""
    r = fig.canvas.get_renderer()
    t = fig.text(x / W, 1 - y / H, "", fontsize=size * 72 / DPI, va="top", ha="left", linespacing=1.3, **kw)
    key = (text, width_px, size, kw.get("weight"))
    if key in _WRAPPED:                      # the same text at the same width breaks at the same places
        t.set_text(_WRAPPED[key])
        return t
    lines, cur = [], ""
    for w in text.split(WRAP_SPLIT):
        trial = (cur + " " + w).strip()
        t.set_text(trial)
        if t.get_window_extent(r).width > width_px and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    _WRAPPED[key] = "\n".join(lines)
    t.set_text(_WRAPPED[key])
    return t


MAP = dict(left=0, top=132, width=W, height=640)      # the map box, pixels from the top-left
ASPECT = MAP["width"] / MAP["height"]


def status_of(iv, year):
    """The status line: « published count: kind », « sum of published rows: ... » (1932-1938) or the model's."""
    if iv.status[year] == PUBLISHED:
        kind = iv.kind_of_count[year]
        assert isinstance(kind, str)
        if 1932 <= year <= 1938:
            return TXT["sum_rows"], True
        return TXT["published"].format(kind=KINDS.get(kind, kind)), True
    assert iv.status[year].startswith(INTERPOLATED)
    if 1900 <= year <= 1906:         # the caption of these years already says « (interpolated value) »
        return NO_COUNT, False
    return MODEL, False


def caption_of(year):
    if year == 1899:
        return TXT["caption_1899"]
    if year <= 1906:
        return TXT["caption_early"]
    return TXT["caption"]


def nice_bar(width_m):
    """The largest of 1, 2, 5 x 10^n metres not above 15 % of the view's width."""
    best = 1.0
    for e in range(0, 6):
        for m in (1, 2, 5):
            if m * 10 ** e <= 0.15 * width_m:
                best = m * 10 ** e
    return best


A_SCALE_TEXT = "one dot = one vehicle; dots overlap where there are many"
A_RADIUS = 1.0                      # every dot a disc of radius 1.0 px at 1080p (whole-island view)
_KERNELS = {}


def disc_kernel(radius):
    """The share of each pixel covered by a disc of that radius centred on the middle pixel (8 x 8 samples)."""
    key = round(float(radius), 3)
    if key not in _KERNELS:
        h = int(np.ceil(key + 0.5))
        g = (np.arange((2 * h + 1) * 8) + 0.5) / 8 - (h + 0.5)
        xx, yy = np.meshgrid(g, g)
        inside = (xx ** 2 + yy ** 2 <= key ** 2).astype(np.float32)
        _KERNELS[key] = inside.reshape(2 * h + 1, 8, 2 * h + 1, 8).mean(axis=(1, 3))
    return _KERNELS[key]


def dot_cover(c, mask, xlim, ylim, radius):
    """For each pixel of the 1920 x 640 map box, the number of dots covering it (a dot = a disc of the given
    radius in pixels; a dot's position is shared among the four nearest pixels, so nothing jumps in a zoom)."""
    w_px, h_px = MAP["width"], MAP["height"]
    m = (xlim[1] - xlim[0]) / w_px
    fx = (c.dxy[mask, 0] - xlim[0]) / m - 0.5
    fy = (ylim[1] - c.dxy[mask, 1]) / m - 0.5
    ix = np.floor(fx).astype(np.int64); iy = np.floor(fy).astype(np.int64)
    tx = fx - ix; ty = fy - iy
    img = np.zeros(w_px * h_px)
    for dx, dy, wgt in ((0, 0, (1 - tx) * (1 - ty)), (1, 0, tx * (1 - ty)), (0, 1, (1 - tx) * ty), (1, 1, tx * ty)):
        jx = ix + dx; jy = iy + dy
        ok = (jx >= 0) & (jx < w_px) & (jy >= 0) & (jy < h_px)
        img += np.bincount(jy[ok] * w_px + jx[ok], weights=wgt[ok], minlength=w_px * h_px)
    return ndimage.convolve(img.reshape(h_px, w_px).astype(np.float32), disc_kernel(radius), mode="constant")


def dot_layer(n, a, edge=None):
    """The dots as a picture: the dots' colour, opacity 1 - (1 - a)^n where n dots cover the pixel.
    edge="linear": where less than one whole dot covers the pixel the opacity is n x a,
    so that the picture at a = 1 is the coverage itself and nothing jumps as a reaches 1."""
    from matplotlib.colors import to_rgb
    rgba = np.empty(n.shape + (4,), dtype=np.float32)
    rgba[..., :3] = to_rgb(DOT_COLOUR)
    if a >= 1.0:
        rgba[..., 3] = np.clip(n, 0.0, 1.0)             # a = 1: the coverage itself
    elif edge == "linear":
        rgba[..., 3] = np.where(n < 1.0, n * a, 1.0 - np.power(1.0 - a, np.maximum(n, 1.0)))
    else:
        rgba[..., 3] = 1.0 - np.power(1.0 - a, n)
    return rgba




class Ctx:
    pass


def load_common():
    c = Ctx()
    c.iv = pd.read_csv(paths.VALUES, keep_default_na=False).set_index("year")
    assert c.iv.index.max() == 2025 and len(c.iv) == 127, "the years 1899 to 2025, nothing after"
    c.chk = pd.read_csv(paths.TABLES / "dots_by_year_check.csv").set_index("year")
    dots = pd.read_parquet(paths.need(DOTS, "the dots file, written by place_dots_v12.py"))
    c.land = build_land()
    c.land_km2 = float(c.land.land_km2.sum())
    c.allland = shapely.union_all(c.land.geometry.values)
    c.centre = np.array(shapely.get_coordinates(c.allland.centroid)[0])
    rb = rot(shapely.get_coordinates(c.allland), c.centre)
    c.bounds = (rb[:, 0].min(), rb[:, 1].min(), rb[:, 0].max(), rb[:, 1].max())
    c.dxy = rot(dots[["x", "y"]].to_numpy(dtype=np.float64), c.centre)
    c.birth = dots.birth.to_numpy(); c.death = dots.death.to_numpy()
    c.sp = dots.stack_pos.to_numpy(); c.pm = (dots.pool == "M").to_numpy()
    c.counted = c.iv.status.eq(PUBLISHED).to_numpy()
    c.yrs = c.iv.index.to_numpy(); c.vals = c.iv.value.to_numpy()
    c._land_cache = {}
    return c


def alive_at(c, year):
    t = year + 1.0                                      # December 31 of the year
    alive = (c.birth <= t) & (c.death > t)
    T = int(c.iv.value[year])
    assert int(alive.sum()) == T == int(c.chk.total_target[year]), (year, int(alive.sum()), T)
    return alive, T


def draw_frame(c, year, draw, xlim, ylim, right_lines, dot_px, out, ring=False, extra=None, extra_musts=(),
               backing=False, video=None, layer=None, streets=None, credit=None, style=None, underlay=None):
    """video (set by build_video_A3.py): a dict with number (the number shown, or None for no number yet), marker
    (x, value of the strip's marker), rgba (one colour row per drawn dot), emph (the scale line in bold
    rust), first (show the La Patrie line), half (save the 1920 x 1080 picture reduced to 960 x 540).
    style "v3" (the video's layout): the scale line on the top row, the north arrow in the header (not on
    the map), a white ground under the scale bar only.
    layer: the dots as an RGBA picture of the map box (dot_layer), drawn in place of single markers; streets:
    (list of lines in turned metres, opacity), drawn under the dots; credit: the base line if not CREDIT.
    One 1920 x 1080 frame. draw: mask of the dots drawn; xlim, ylim: the view in turned metres;
    right_lines: the scale lines of the header (the first in bold); extra(ax, fig, put_map): overlays.
    Asserts that every label string is drawn, inside the picture and at 15 px or more, then saves."""
    assert 1899 <= year <= 2025, "no year after 2025"
    T = int(c.iv.value[year])
    v = video or {}
    if "number" in v:
        T = v["number"]
    if NUMBER_CHECK and T is not None:      # the number drawn has the digits of the English frame's number
        assert "".join(ch for ch in fmt_int(T) if ch.isdigit()) == "".join(ch for ch in f"{T:,}" if ch.isdigit()) == str(T)
    m_per_px = (xlim[1] - xlim[0]) / MAP["width"]
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor="white")
    required = []

    def put(x, y, text, size, req=True, **kw):
        kw.setdefault("color", INK)
        kw.setdefault("va", "top")
        a = fig.text(x / W, 1 - y / H, text, fontsize=size * 72 / DPI, **kw)
        if req:
            required.append(text)
        return a

    # --- map
    ax = fig.add_axes([MAP["left"] / W, 1 - (MAP["top"] + MAP["height"]) / H, MAP["width"] / W, MAP["height"] / H])
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect("equal"); ax.axis("off")
    tol = round(min(12.0, m_per_px / 3), 1)
    if tol not in c._land_cache:
        c._land_cache[tol] = [geom_patch(g, c.centre) for g in c.land.geometry.simplify(tol).values]
    import copy
    ax.add_collection(PatchCollection([copy.copy(p) for p in c._land_cache[tol]],
                                      facecolor="#eeeeee", edgecolor="#9a9a9a", linewidth=0.6, zorder=1))
    credit = credit or CREDIT
    if underlay is not None:         # a picture or a map drawn over the land and under the dots: underlay(ax, xlim, ylim)
        underlay(ax, xlim, ylim)
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    if streets is not None and streets[1] > 0.004 and len(streets[0]):
        ax.add_collection(LineCollection(streets[0], colors="#888888", linewidths=0.72, alpha=streets[1], zorder=2))
    if layer is not None:
        ax.imshow(layer, extent=(xlim[0], xlim[1], ylim[0], ylim[1]), interpolation="nearest", zorder=3,
                  aspect="auto")
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    else:
        ax.scatter(c.dxy[draw, 0], c.dxy[draw, 1], s=(dot_px * 72 / DPI) ** 2,
                   **(dict(c=v["rgba"]) if "rgba" in v else dict(c=DOT_COLOUR, alpha=0.75)), linewidths=0, zorder=3)
    if ring:                                             # a ring so that the one dot can be found
        ax.scatter(c.dxy[draw, 0], c.dxy[draw, 1], s=(26 * 72 / DPI) ** 2, facecolors="none",
                   edgecolors=DOT_COLOUR, linewidths=1.0, zorder=3)
    th = np.radians(ROT_DEG)
    if backing:      # zoomed frames: a white ground under the north arrow and the scale bar
        from matplotlib.patches import Rectangle
        for (px0, py0, pw, ph) in (*(() if style == "v3" else ((1806, 44, 96, 96),)), (1880 - nice_bar(xlim[1] - xlim[0]) / m_per_px - 14, 574, nice_bar(xlim[1] - xlim[0]) / m_per_px + 28, 50)):
            ax.add_patch(Rectangle((xlim[0] + px0 * m_per_px, ylim[1] - (py0 + ph) * m_per_px), pw * m_per_px,
                                   ph * m_per_px, facecolor="white", edgecolor="none", alpha=1.0, zorder=3.5))
    ax_px = lambda px, py: (xlim[0] + px * m_per_px, ylim[1] - py * m_per_px)
    bx, by = ax_px(1830, 120)
    L = 46 * m_per_px
    if style == "v3":                # the north arrow in the header, between the status line and the width line
        from matplotlib.patches import FancyArrowPatch
        hx, hy, hl = 1215.0, 128.0, 30.0
        fig.add_artist(FancyArrowPatch((hx / W, 1 - hy / H), ((hx + hl * np.sin(th)) / W, 1 - (hy - hl * np.cos(th)) / H),
                                       transform=fig.transFigure, arrowstyle="-|>", mutation_scale=11, color=GREY,
                                       lw=1.4))
        fig.text((hx + (hl + 13) * np.sin(th)) / W, 1 - (hy - (hl + 13) * np.cos(th)) / H, "N",
                 fontsize=15 * 72 / DPI, color=GREY, ha="center", va="center")
    else:
        ax.annotate("", xy=(bx + L * np.sin(th), by + L * np.cos(th)), xytext=(bx, by),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.4), zorder=4)
        ax.text(bx + (L + 14 * m_per_px) * np.sin(th), by + (L + 14 * m_per_px) * np.cos(th), "N",
                fontsize=15 * 72 / DPI, color=GREY, ha="center", va="center", zorder=4)
    bar = nice_bar(xlim[1] - xlim[0])
    sx, sy = ax_px(1880 - bar / m_per_px, 610)
    ax.plot([sx, sx + bar], [sy, sy], color=GREY, lw=1.6, solid_capstyle="butt", zorder=4)
    bar_text = f"{bar/1000:g} km" if bar >= 1000 else f"{bar:g} m"
    ax.text(sx + bar / 2, sy + 9 * m_per_px, bar_text, fontsize=15 * 72 / DPI, color=GREY, ha="center", va="bottom",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=1.5), zorder=4)

    # --- header
    put(28, 14, str(year), 96, weight="bold")
    r = fig.canvas.get_renderer()
    caption = caption_of(year)
    if video is None:
        a = put(322, 22, fmt_int(T), 54, weight="bold")
        put(a.get_window_extent(r).x1 + 16, 48, caption, 24)
    elif T is not None:      # video: the number right-aligned in a field of fixed width, the caption fixed
        if "field" not in c.__dict__:
            t_ = fig.text(0, 0, fmt_int(8888888), fontsize=54 * 72 / DPI, weight="bold")
            c.field = t_.get_window_extent(r).width
            t_.remove()
        put(322 + c.field, 22, fmt_int(T), 54, weight="bold", ha="right")
        put(322 + c.field + 16, 48, caption, 24)
    status, is_count = status_of(c.iv, year)
    if v.get("no_status"):           # video, 1899 before November 21: nothing is shown yet
        status = None
    else:
        put(324, 92, status, STATUS_SIZE, color="#1b3a6b" if is_count else "#9a3412")
    if style == "v3":                # the long scale line on the top row, above the caption
        put(W - 28, 20, right_lines[0], 20, ha="right", weight="bold")
    elif len(right_lines[0]) > 30:   # a long scale line goes on the row under the caption, where there is room
        put(W - 28, 96, right_lines[0], 20, ha="right", weight="bold")
    else:
        put(W - 28, 26, right_lines[0], 26, ha="right", weight="bold", color="#9a3412" if v.get("emph") else INK)
    for i, line in enumerate(right_lines[1:]):
        put(W - 28, 96 + 26 * i, line, RIGHT_SIZE, ha="right", color=GREY)   # under the caption's row: the video's caption runs long
    musts = [str(year), *([fmt_int(T), caption] if T is not None else []), *([status] if status else []), *right_lines, LABEL_1, LABEL_2, SIGNATURE, SOURCE, credit,
             *extra_musts]

    def put_map(px, py, text, size, width_px, **kw):
        """Wrapped text inside the map box, on a white ground (px, py from the top-left of the picture)."""
        t = wrap(fig, text, px, py, width_px, size, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=3),
                 **kw)
        required.append(text)
        return t

    if year == 1899 and v.get("first", True):
        put_map(28, 682, FIRST, 22, 620, color=INK)       # in the water south-west of the island
        musts.append(FIRST)
    if extra is not None:
        extra(ax, fig, put_map)

    # --- the label
    t1 = wrap(fig, LABEL_1, 28, 778, W - 56, LABEL_1_SIZE, color=INK)
    y2 = H - t1.get_window_extent(fig.canvas.get_renderer()).y0 + 7
    t2 = wrap(fig, LABEL_2, 28, y2, W - 56, LABEL_2_SIZE, color=INK)
    assert H - t2.get_window_extent(fig.canvas.get_renderer()).y0 <= 886, "the label runs into the strip"
    required += [LABEL_1, LABEL_2]

    # --- strip: the whole series, counts solid, the model's years dashed
    sax = fig.add_axes([112 / W, 1 - 1012 / H, (W - 142) / W, 118 / H])
    solid, dashed = [], []
    for i in range(len(c.yrs) - 1):
        seg = [(c.yrs[i], c.vals[i]), (c.yrs[i + 1], c.vals[i + 1])]
        (solid if c.counted[i] and c.counted[i + 1] else dashed).append(seg)
    sax.add_collection(LineCollection(solid, colors=DOT_COLOUR, linewidths=2.0))
    sax.add_collection(LineCollection(dashed, colors="#9a3412", linewidths=1.4, linestyles=(0, (3, 2))))
    iso = [i for i in range(len(c.yrs)) if c.counted[i]]
    sax.plot(c.yrs[iso], c.vals[iso], ".", ms=3.5, color=DOT_COLOUR)
    mx, mv = v.get("marker", (year, T))
    sax.plot([mx, mx], [0, mv], color=INK, lw=1.0)      # the marker's line stops at the value: it never
    sax.plot([mx], [mv], "o", ms=9, mfc="white", mec=INK, mew=1.8, zorder=5)   # reaches the legend above
    sax.set_xlim(1897, 2027); sax.set_ylim(0, 1_100_000)
    sax.set_xticks(range(1900, 2021, 10))
    sax.set_yticks([0, 500_000, 1_000_000]); sax.set_yticklabels(TXT["yticks"])
    sax.tick_params(labelsize=15 * 72 / DPI, colors=GREY, length=3)
    for sp_ in ("top", "right"):
        sax.spines[sp_].set_visible(False)
    for sp_ in ("left", "bottom"):
        sax.spines[sp_].set_color("#999999")
    # legend: upper left, where the series is under 100,000 until the 1940s (the marker stays far below it)
    sax.text(1900, 1_080_000, TXT["legend_solid"], fontsize=15 * 72 / DPI, color=DOT_COLOUR, va="top")
    sax.text(1900, 870_000, TXT["legend_dashed"], fontsize=15 * 72 / DPI, color="#9a3412", va="top")
    assert c.vals[c.yrs <= 1926].max() < 600_000

    # --- signature and sources
    put(28, 1050, SIGNATURE, 16, weight="bold")
    put(W - 28, 1040, SOURCE, 15, ha="right", color=GREY)
    put(W - 28, 1059, credit, 15, ha="right", color=GREY)

    # --- build check: every label string is drawn, visible, inside the picture, >= 15 px
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    texts = [a for a in fig.findobj(matplotlib.text.Text) if a.get_text().strip() and a.get_visible()]
    drawn = " | ".join(" ".join(a.get_text().split()) for a in texts)
    assert "no split" not in drawn
    for mtxt in musts + required:
        assert " ".join(mtxt.split()) in drawn, f"{year}: label not drawn: {mtxt[:60]}"
    if HEADER_CHECK:
        hd = [a for a in texts if a.get_gid() != "mapname" and H - a.get_window_extent(r).y1 < MAP["top"]
              and a.get_window_extent(r).y0 > H - MAP["top"] - 2]
        boxes = [(a.get_text()[:30], a.get_window_extent(r)) for a in hd if a.get_text() != "N"]
        for i_, (n1, e1) in enumerate(boxes):
            assert not (style == "v3" and e1.x1 > 1203 and e1.x0 < 1262 and H - e1.y0 > 84), (year, "header text on the north arrow", n1)
            for n2, e2 in boxes[i_ + 1:]:
                assert e1.x1 + 6 <= e2.x0 or e2.x1 + 6 <= e1.x0 or e1.y1 <= e2.y0 or e2.y1 <= e1.y0, (year, "header texts overlap", n1, n2)
    for a in texts:
        if a.get_gid() == "mapname":      # a street name of the map: drawn in map coordinates, clipped by the map box
            continue
        e = a.get_window_extent(r)
        assert e.x0 >= 0 and e.y0 >= 0 and e.x1 <= W and e.y1 <= H, (year, a.get_text()[:40], e)
        assert a.get_fontsize() * DPI / 72 >= 15 - 1e-6, (year, a.get_text()[:40])
    save_fig(fig, out, v.get("half", False))
    plt.close(fig)
    return status, len(set(musts + required))


def full_view(c):
    """Version A: the whole island, centred, as large as the map box allows (at most 1,560 px across)."""
    x0, y0, x1, y1 = c.bounds
    m_per_px = max((x1 - x0) / 1560, (y1 - y0) / (MAP["height"] - 16))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ((cx - MAP["width"] / 2 * m_per_px, cx + MAP["width"] / 2 * m_per_px),
            (cy - MAP["height"] / 2 * m_per_px, cy + MAP["height"] / 2 * m_per_px), m_per_px)
